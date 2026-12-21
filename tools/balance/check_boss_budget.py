#!/usr/bin/env python3
"""Stamina and damage budget of the boss fights (design/mechanics/boss-non-letali.md).

Reads design/mechanics/data/bilancio-combattimento.json, the encounter files it
names and the weapon catalogue, and prints observations, not verdicts:
  - every boss attack takes at most a set share of Wren's Ink and needs at
    least N hits to make Wren fade (fights are never decided by one mistake);
  - how much Resolve a punish window is worth with the reference weapon, and
    how far the encounter's effective_dps sits from that theoretical rate;
  - the longest chain of attacks in each phase, simulated on Wren's stamina,
    once defending only and once punishing every window;
  - how many minutes each Bestiary line saves, by removing the tale actions
    it signposts.
With --strict it exits 1 when something is off.

Usage: python3 tools/balance/check_boss_budget.py [--strict]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_weapons as cw  # noqa: E402

DATA = ROOT / "design/mechanics/data/bilancio-combattimento.json"


def build(cat: dict, land: int, family: str) -> dict:
    fam = next(f for f in cat["families"] if f["id"] == family)
    grafts = sorted([g for g in cat["grafts"] if g["land"] <= land and "needs_outcome" not in g],
                    key=lambda g: -g["pct"].get("damage", 0))[: min(3, land)]
    st = cw.weapon_stats(cat, fam, land, grafts)
    haft = cw.best(cat, family, "haft", land)
    g = cat["grades"]["expected_grade_by_land"][land - 1] - 1
    stamina = fam["base_stamina_cost"] * haft["weight"] * cat["grades"]["haft_weight"][g] * (1 + st["pct"].get("stamina", 0) / 100)
    return dict(dmg=st["dmg"], speed=st["speed"], stamina=stamina, cycle=fam["light_cycle_s"] / st["speed"])


def coat_taken(cat: dict, land: int, att: dict) -> int:
    """Damage taken with the coat grade expected in this land and the best lining for this attack."""
    coat = cat.get("coat")
    if not coat or not att["damage"]:
        return att["damage"]
    grade = coat["expected_grade_by_land"][land - 1]
    red = next(g["damage_reduction_pct"] for g in coat["grades"] if g["grade"] == grade)
    resist = max([v["effect"].get("resist_pct", 0) for v in coat["variants"]
                  if v["land"] <= land and att["id"] in v["effect"].get("applies_to", [])] or [0])
    return round(att["damage"] * (1 - red / 100) * (1 - resist / 100))


def punish(att: dict, p: dict, ref: dict, w: dict, per_hit: float) -> tuple[float, int, bool, float]:
    """Best Resolve in one punish window: light hits, or one heavy if it fits better."""
    window = att["recovery"] - p["reaction_s"]
    lights = max(0, int(window // w["cycle"]))
    light_val = lights * per_hit * ref["light"]["damage"]
    heavy_fits = window >= ref["heavy"]["time_s"]
    heavy_val = per_hit * ref["heavy"]["damage"] if heavy_fits else 0.0
    if heavy_val > light_val:
        return heavy_val, 1, True, w["stamina"] * ref["heavy"]["stamina"]
    return light_val, lights, False, lights * w["stamina"] * ref["light"]["stamina"]


def chains(phase_attacks: list[str], by_id: dict) -> list[str]:
    """Longest chain of attacks inside a phase, following each move's 'next'."""
    best: list[str] = []

    def walk(path: list[str]) -> None:
        nonlocal best
        if len(path) > len(best):
            best = list(path)
        if len(path) >= 5:
            return
        for n in by_id[path[-1]]["next"]:
            if n in phase_attacks and n not in path:
                walk(path + [n])

    for a in phase_attacks:
        walk([a])
    return best


def simulate_stamina(chain: list[str], by_id: dict, p: dict, idle: float, punish_cost: dict | None) -> float:
    s = p["max_stamina"] * p["start_stamina_pct"] / 100
    low = s
    for aid in chain:
        a = by_id[aid]
        cost = p["dodge_cost"] if not a["parryable"] else p["parry_cost"]
        s -= cost
        low = min(low, s)
        if punish_cost:
            s -= punish_cost[aid]
            low = min(low, s)
        rest = a["active"] + a["recovery"] + idle - p["stamina_regen_delay"]
        s = min(p["max_stamina"], s + max(rest, 0) * p["stamina_regen"])
    return low


def line_savings(enc: dict, sim: dict, key: str) -> list[tuple[str, float]]:
    dps = sim["effective_dps"][enc["id"]]
    uses = sim["tale_uses"][key]
    by_id = {t["id"]: t for t in enc["tale_actions"]}
    stun_dps = sim.get("stun_dps", dps)

    def minutes(active: dict) -> float:
        removed = sum(-by_id[a]["resolve_pct"] / 100 * enc["resolve"] * n for a, n in active.items())
        stun = sum(by_id[a].get("stun_s", 0) * n for a, n in active.items())
        return max(enc["resolve"] - removed - stun * stun_dps, 0) / dps / 60

    full = minutes(uses)
    out = [("tutte le righe", full)]
    for ln in enc["lines"]:
        keep = {a: n for a, n in uses.items() if not re.search(rf"\b{ln['id']}\b", by_id[a]["signpost"])}
        out.append((ln["id"], minutes(keep) - full))
    out.append(("nessuna riga", enc["resolve"] / dps / 60))
    return out


def main() -> int:
    cfg = json.loads(DATA.read_text(encoding="utf-8"))
    cat = cw.load(cw.DEFAULT)
    p, ref, t = cfg["player"], cfg["reference"], cfg["targets"]
    K = cat["creatures"]["K"]
    issues: list[str] = []
    for boss in cfg["bosses"]:
        data = json.loads((ROOT / boss["file"]).read_text(encoding="utf-8"))
        enc = next(e for e in data["encounters"] if e["id"] == boss["id"])
        sim = data["simulation"]
        by_id = {a["id"]: a for a in enc["attacks"]}
        w = build(cat, boss["land"], ref["family"])
        per_hit = w["dmg"] * K / (K + enc["defense"])
        print(f"\n== {enc['id']} (terra {boss['land']}, Resolve {enc['resolve']}, difesa {enc['defense']}): "
              f"{ref['family']} {w['dmg']:.1f} danno, {per_hit:.1f} Resolve a colpo leggero, {w['stamina']:.1f} stamina")
        grade = cat["coat"]["expected_grade_by_land"][boss["land"] - 1] if cat.get("coat") else 1
        print(f"(mantello: grado {grade} atteso nella terra, con la fodera migliore per ogni mossa)")
        print(f"{'mossa':16}{'tipo':8}{'Ink %':>7}{'colpi':>7}{'mant.%':>8}{'colpi':>7}{'difesa':>9}{'punizione':>16}{'Resolve':>9}{'stam.':>7}")
        cost = {}
        for a in enc["attacks"]:
            pct = 100 * a["damage"] / p["max_health"]
            to_fade = -(-p["max_health"] // a["damage"]) if a["damage"] else 0
            val, n, heavy, st = punish(a, p, ref, w, per_hit)
            cost[a["id"]] = st
            defence = p["parry_cost"] if a["parryable"] else p["dodge_cost"]
            kind = "parata" if a["parryable"] else "schiva"
            pun = f"{n} {'pesante' if heavy else 'leggeri'}" if n else "nessuna"
            taken = coat_taken(cat, boss["land"], a)
            fade_coat = -(-p["max_health"] // taken) if taken else 0
            print(f"{a['id']:16}{kind:8}{pct:7.0f}{to_fade:7}{taken:8}{fade_coat:7}{defence:9}{pun:>16}{val:9.1f}{st:7.1f}")
            if pct > t["max_hit_pct_of_health"]:
                issues.append(f"{enc['id']}.{a['id']}: toglie il {pct:.0f}% dell'Ink (massimo {t['max_hit_pct_of_health']}%)")
            if a["damage"] and to_fade < t["min_hits_to_fade"]:
                issues.append(f"{enc['id']}.{a['id']}: Wren sbiadisce in {to_fade} colpi (minimo {t['min_hits_to_fade']})")
        print("\nfase  Resolve/s teorici  catena più lunga (stamina minima: solo difesa / punendo tutto)")
        rates: list[float] = []
        for ph in enc["phases"]:
            atts = [by_id[x] for x in ph["attacks"]]
            if not atts:
                continue
            rate = sum(punish(a, p, ref, w, per_hit)[0] for a in atts) / sum(
                a["windup"] + a["active"] + a["recovery"] + boss["idle_between_attacks_s"] for a in atts)
            rates.append(rate)
            ch = chains(ph["attacks"], by_id)
            d_only = simulate_stamina(ch, by_id, p, boss["idle_between_attacks_s"], None)
            full = simulate_stamina(ch, by_id, p, boss["idle_between_attacks_s"], cost)
            print(f"{ph['id']:4}  {rate:17.2f}  {' > '.join(ch)} ({d_only:.0f} / {full:.0f})")
            if d_only < t["defence_only_stamina_floor"]:
                issues.append(f"{enc['id']} fase {ph['id']}: solo difendendo la stamina scende a {d_only:.0f}")
        theo = sum(rates) / len(rates) * boss.get("exposed_fraction", 1.0)
        eff = sim["effective_dps"][enc["id"]]
        lo, hi = t["effective_over_theoretical"]
        print(f"\nBoss raggiungibile il {boss.get('exposed_fraction', 1.0):.0%} del tempo: teorico {theo:.2f} Resolve/s, "
              f"{enc['resolve'] / theo / 60:.1f} min con punizioni perfette")
        print(f"Resolve/s nello scontro vero {eff} = {eff / theo:.0%} del teorico")
        if not (lo <= eff / theo <= hi):
            issues.append(f"{enc['id']}: effective_dps {eff} è il {eff / theo:.0%} del teorico (atteso {lo:.0%}-{hi:.0%})")
        key = next(k for k in sim["tale_uses"] if k == enc["id"] or k.startswith(enc["id"] + "_"))
        print("\nMinuti risparmiati da ogni riga (togliendo le azioni del racconto che indica)")
        for name, m in line_savings(enc, sim, key):
            label = "minuti" if name in ("tutte le righe", "nessuna riga") else "in più senza"
            print(f"  {name:20} {m:5.1f} {label}")
    print("\nOsservazioni:" if issues else "\nNessuna osservazione: tutte le regole rispettate.")
    for i in issues:
        print("  - " + i)
    return 1 if ("--strict" in sys.argv and issues) else 0


if __name__ == "__main__":
    sys.exit(main())
