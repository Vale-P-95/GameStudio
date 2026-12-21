#!/usr/bin/env python3
"""Checks the weapon, item and economy catalog in design/mechanics/data/armi-oggetti.json.

Prints observations, not verdicts: reachability of every part, hits and seconds
to bring a creature's Resolve to zero per family and land, modifier caps and the
coin budget per land. With --strict it exits 1 when a number leaves its target
range, so CI can use it once the numbers settle.

Usage: python3 tools/balance/check_weapons.py [--strict] [path/to/catalog.json]
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[2] / "design/mechanics/data/armi-oggetti.json"
TYPE = {"slash": [2.0, 1.0, 0.5], "pierce": [1.0, 2.0, 1.0], "blunt": [0.5, 1.0, 2.0]}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def reachability(cat: dict) -> list[str]:
    """Every recipe-made part needs a recipe whose materials exist no later than the part."""
    issues = []
    mats = {m["id"]: m for m in cat["materials"]}
    items = cat["parts"] + cat["grafts"]
    for it in items:
        if it["source"] != "recipe":
            continue
        rec = cat["recipes"].get(it["id"])
        if rec is None:
            issues.append(f"{it['id']}: fonte 'recipe' ma nessuna ricetta")
            continue
        for mid in rec[0]:
            if mid not in mats:
                issues.append(f"{it['id']}: materiale sconosciuto {mid}")
            elif mats[mid]["land"] > it["land"]:
                issues.append(f"{it['id']} (terra {it['land']}): {mid} arriva solo dalla terra {mats[mid]['land']}")
        if it["id"] in rec[0]:
            issues.append(f"{it['id']}: la ricetta chiede se stessa")
    for rid in cat["recipes"]:
        if rid not in {i["id"] for i in items}:
            issues.append(f"ricetta orfana: {rid}")
    for fam in cat["families"]:
        for slot in ("head", "haft"):
            ok = [p for p in cat["parts"] if p["slot"] == slot and fam["id"] in p["families"] and p["land"] <= fam["land"]]
            if not ok:
                issues.append(f"{fam['id']}: nessun {slot} disponibile alla terra {fam['land']}")
    if not [p for p in cat["parts"] if p["slot"] == "binding" and p["land"] == 1]:
        issues.append("nessuna legatura nella terra 1")
    for c in cat["consumables"]:
        rec = c["recipe"]
        if isinstance(rec, dict):
            for mid in rec:
                if mid not in mats:
                    issues.append(f"consumabile {c['id']}: materiale sconosciuto {mid}")
                elif mats[mid]["land"] > c["land"]:
                    issues.append(f"consumabile {c['id']}: {mid} arriva dopo la terra {c['land']}")
    return issues


def rule_pct(cat: dict, tags: list[str]) -> dict[str, float]:
    """Tag rules: each rule counts once; a rule with a repeated tag needs it on two components."""
    out: dict[str, float] = {}
    for r in cat["tag_rules"]:
        a, b = r["tags"]
        hit = tags.count(a) >= 2 if a == b else (a in tags and b in tags)
        if hit:
            for k, v in r["pct"].items():
                out[k] = out.get(k, 0.0) + v
    return out


def capped(cat: dict, pct: dict[str, float]) -> dict[str, float]:
    caps = cat["caps"]
    res = dict(pct)
    for k in ("damage", "posture", "speed", "guard"):
        res[k] = min(res.get(k, 0.0), caps[k])
    res["stamina"] = max(caps["stamina_min"], min(res.get("stamina", 0.0), caps["stamina_max"]))
    return res


def best(cat: dict, fam: str, slot: str, land: int) -> dict | None:
    pool = [p for p in cat["parts"] if p["slot"] == slot and (not p["families"] or fam in p["families"]) and p["land"] <= land]
    if not pool:
        return None
    key = {"head": lambda p: p["damage"], "haft": lambda p: p["speed"], "binding": lambda p: p["posture"]}[slot]
    return max(pool, key=key)


def weapon_stats(cat: dict, fam: dict, land: int, grafts: list[dict]) -> dict:
    g = cat["grades"]["expected_grade_by_land"][land - 1] - 1
    head, haft, binding = best(cat, fam["id"], "head", land), best(cat, fam["id"], "haft", land), best(cat, fam["id"], "binding", land)
    tags = head["tags"] + haft["tags"] + binding["tags"] + [t for gr in grafts for t in gr["tags"]]
    pct: dict[str, float] = {}
    for gr in grafts:
        for k, v in gr["pct"].items():
            pct[k] = pct.get(k, 0.0) + v
    for k, v in rule_pct(cat, tags).items():
        pct[k] = pct.get(k, 0.0) + v
    pct = capped(cat, pct)
    dmg = head["damage"] * cat["grades"]["head_damage"][g] * (1 + pct["damage"] / 100)
    speed = haft["speed"] * (1 + pct["speed"] / 100)
    return dict(head=head, dmg=dmg, speed=speed, hit=head["hit"], pct=pct)


def combat_table(cat: dict) -> list[str]:
    issues = []
    cr = cat["creatures"]
    K = cr["K"]
    slo, shi = cr["targets"]["minor_seconds"]
    wlo, whi = cr["targets"]["warden_seconds"]
    grafts_by_land = lambda land: sorted([gr for gr in cat["grafts"] if gr["land"] <= land], key=lambda gr: -gr["pct"].get("damage", 0))[: min(3, land)]
    print("\nColpi leggeri per azzerare la Resolve (pelle coriacea, neutra), build migliore attesa per terra")
    print(f"{'famiglia':10}" + "".join(f"{'T'+str(i):>14}" for i in range(1, 8)))
    for fam in cat["families"]:
        row = f"{fam['id']:10}"
        for land in range(1, 8):
            if land < fam["land"]:
                row += f"{'-':>14}"
                continue
            st = weapon_stats(cat, fam, land, grafts_by_land(land))
            scale = K / (K + cr["minor"]["defense"][land - 1])
            per_hit = st["dmg"] * scale
            hits = cr["minor"]["resolve"][land - 1] / per_hit
            secs = hits * fam["light_cycle_s"] / st["speed"]
            whits = cr["warden"]["resolve"][land - 1] / (st["dmg"] * K / (K + cr["warden"]["defense"][land - 1]))
            wsecs = whits * fam["light_cycle_s"] / st["speed"]
            row += f"{hits:6.1f}c {secs:4.1f}s  "
            if not fam["ranged"]:
                if not (slo <= secs <= shi):
                    issues.append(f"{fam['id']} terra {land}: {secs:.1f} s su una creatura minore (obiettivo {slo}-{shi} s)")
                if not (wlo <= wsecs <= whi):
                    issues.append(f"{fam['id']} terra {land}: {wsecs:.0f} s su un Warden (obiettivo {wlo}-{whi} s)")
        print(row)
    print("(c = colpi, s = secondi di attacchi leggeri continui; gli obiettivi sono in secondi, per tutte le famiglie da mischia)")
    return issues


def caps_check(cat: dict) -> list[str]:
    """Worst case: three best grafts for a stat plus every rule that stat can trigger."""
    issues = []
    for stat in ("damage", "posture", "speed", "guard"):
        top = sorted((gr["pct"].get(stat, 0) for gr in cat["grafts"]), reverse=True)[:3]
        rules = sum(r["pct"].get(stat, 0) for r in cat["tag_rules"] if r["pct"].get(stat, 0) > 0)
        raw = sum(top) + rules
        print(f"tetto {stat:8}: massimo teorico +{raw:.0f}% (innesti {sum(top):.0f}, regole {rules:.0f}), tetto +{cat['caps'][stat]}%")
        if raw > cat["caps"][stat] * 2:
            issues.append(f"{stat}: il massimo teorico +{raw:.0f}% supera di molto il tetto, il tetto lavora troppo")
    return issues


def economy(cat: dict) -> list[str]:
    issues = []
    e = cat["economy"]
    f = e["faucets_per_land"]
    pr = cat.get("page_rewards")
    base = f["sell_materials"]["value_per_land"] + f["side_quests"]["value_per_land"] + f["found_purses"]["value_per_land"]
    if pr:
        m = pr["model"]
        n_pages = m["pages_per_land"]
        pages = n_pages * pr["catalogued"]["coins"]
        n_complete = round(n_pages * m["complete_share"])
        discount = min(n_complete, pr["complete"]["discount_max_pages"]) * pr["complete"]["artisan_discount_pct"] / 100
        free_items = pr["land_complete"]["free_major_items"]
        print(f"\nMonete per terra ({n_pages} pagine catalogate, {n_complete} complete: sconto {discount:.0%} dall'artigiano)")
    else:
        pages = 5 * f["page_pay"]["value"]
        discount, free_items = 0.0, 0
        print("\nMonete per terra (5 pagine catalogate per terra, paga per pagina SOSPESA)")
    lo, hi = e["artisan_major_items"]["price_range"]
    up = cat["grades"]["upgrade"]
    k = e.get("scale_per_land", 0.0)
    for land in range(1, 8):
        scale = 1 + k * (land - 1)
        income = round((base + pages) * scale)
        upgrades = sum(u["coins"] for i, u in enumerate(up) if u and u["min_land"] == land) * 3  # head, haft, binding
        travel = 10 * e["prices"]["boatman_travel"]
        spare = income - upgrades - travel
        price = (lo + hi) / 2 * scale
        major = spare / price
        with_pages = spare / (price * (1 - discount))
        line = f"  T{land}: entrate {income}, gradi {upgrades}, viaggi {travel}, resta {spare} = {major:.1f} oggetti maggiori"
        if pr:
            line += f", {with_pages:.1f} con lo sconto, {with_pages + free_items:.1f} a terra completa"
        print(line)
        if major >= 2.5:
            issues.append(f"terra {land}: si comprano quasi tutti gli oggetti maggiori, la scelta sparisce")
        if major < 0.5 and land > 1:
            issues.append(f"terra {land}: non resta nulla per gli oggetti maggiori")
        if pr and with_pages + free_items > e["artisan_major_items"]["per_land"][1]:
            issues.append(f"terra {land}: a terra completa si comprano più oggetti maggiori di quanti l'artigiano ne abbia")
    return issues


def coat_check(cat: dict) -> list[str]:
    """Bound coat: every grade and variant is craftable in its land, reductions grow, none passes the cap."""
    out = []
    coat = cat.get("coat")
    if not coat:
        return out
    mats = {m["id"]: m["land"] for m in cat["materials"]}
    print("\nMantello rilegato")
    prev = -1
    for g in coat["grades"]:
        print(f"  grado {g['grade']}: -{g['damage_reduction_pct']}% danno, dalla terra {g['min_land']}")
        if g["damage_reduction_pct"] <= prev:
            out.append(f"mantello grado {g['grade']}: la riduzione non cresce")
        prev = g["damage_reduction_pct"]
        for m in g["materials"]:
            if m not in mats or mats[m] > g["min_land"]:
                out.append(f"mantello grado {g['grade']}: materiale {m} non disponibile entro la terra {g['min_land']}")
    if prev > 25:
        out.append(f"mantello: riduzione massima {prev}% oltre il 25%")
    for v in coat["variants"]:
        print(f"  variante {v['id']:8} dalla terra {v['land']}: {v['text']}")
        for m in v["materials"]:
            if m not in mats or mats[m] > v["land"]:
                out.append(f"mantello {v['id']}: materiale {m} non disponibile entro la terra {v['land']}")
    return out


def _breakable_parts(enc: dict) -> int:
    parts = {pt["id"] for pt in enc.get("parts", []) if pt.get("breakable")}
    parts |= {r["part"] for ln in enc.get("lines", []) for r in ln["routes"] if r.get("part")}
    return len(parts)


def _matches(enc: dict, rule: str) -> bool:
    """True when the creature satisfies every comma term; '|' means either side."""
    for term in rule.split(","):
        ok = False
        for alt in term.split("|"):
            key, _, val = alt.partition("=") if "=" in alt else alt.partition(">=")
            if alt == "boss":
                ok = ok or bool(enc.get("boss"))
            elif alt.startswith("parts>="):
                ok = ok or _breakable_parts(enc) >= int(alt.split(">=")[1])
            elif ">=" in alt:
                k, v = alt.split(">=")
                ok = ok or enc.get(k, 0) >= float(v)
            elif key == "trait":
                ok = ok or val in enc.get("traits", [])
            else:
                ok = ok or str(enc.get(key)) == val
        if not ok:
            return False
    return True


def progression(cat: dict, root: Path) -> list[str]:
    """Bench reads the page: graft needs a written line or an outcome; family moves come with a page."""
    out = []
    prog = cat.get("progression")
    if not prog:
        return out
    encs = []
    for i, f in enumerate(prog["encounter_files"]):
        for enc in json.loads((root / f).read_text(encoding="utf-8"))["encounters"]:
            enc["_land"] = enc.get("land", i + 1)
            encs.append(enc)
    by_id = {e["id"]: e for e in encs}
    print("\nIl banco legge la pagina (innesti da creatura)")
    for g in cat["grafts"]:
        for key in ("needs_line", "needs_outcome"):
            if key not in g:
                continue
            cid, _, ref = g[key].partition(".")
            enc = by_id.get(cid)
            pool = [ln["id"] for ln in enc.get("lines", [])] if enc and key == "needs_line" else \
                   [o["id"] for o in enc.get("outcomes", [])] if enc else []
            state = "ok" if ref in pool else "MANCA"
            print(f"  {g['id']:24} {key:13} {g[key]:22} {state}")
            if ref not in pool:
                out.append(f"{g['id']}: {key} {g[key]} non esiste nei dati degli incontri")
        if g["source"] == "trace" and g["id"].split("_")[1] in by_id and "needs_line" not in g:
            out.append(f"{g['id']}: innesto da traccia di creatura senza needs_line")
    print("\nMossa speciale di famiglia: prima pagina completa che la sblocca")
    for f in cat["families"]:
        u = f.get("special_unlock", {})
        if u.get("from_start"):
            print(f"  {f['id']:9} dall'inizio")
            continue
        first = next((e for e in encs if _matches(e, u["rule"])), None)
        where = f"{first['id']} (terra {first['_land']})" if first else "nessuna creatura nei dati di oggi"
        print(f"  {f['id']:9} {u['rule']:24} {where}")
        if not first and f["land"] <= len(prog["encounter_files"]):
            out.append(f"{f['id']}: nessuna creatura della sua terra o prima sblocca la mossa speciale")
        elif first and first["_land"] > f["land"]:
            out.append(f"{f['id']}: la mossa arriva solo nella terra {first['_land']}, dopo la famiglia (terra {f['land']})")
    slots = prog["margin_slots_at_complete_pages"]
    print(f"\nSlot di margine a {', '.join(map(str, slots))} pagine complete (base 3)")
    return out


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    cat = load(Path(args[0]) if args else DEFAULT)
    print(f"Catalogo: {len(cat['families'])} famiglie, {len(cat['parts'])} pezzi, {len(cat['grafts'])} innesti, "
          f"{len(cat['tag_rules'])} regole di tag, {len(cat['consumables'])} consumabili")
    issues = reachability(cat)
    print("\nRaggiungibilità: " + ("tutto raggiungibile" if not issues else f"{len(issues)} problemi"))
    issues += combat_table(cat)
    print()
    issues += caps_check(cat)
    issues += economy(cat)
    issues += progression(cat, Path(__file__).resolve().parents[2])
    issues += coat_check(cat)
    print("\nOsservazioni fuori range:" if issues else "\nNessuna osservazione fuori range.")
    for i in issues:
        print("  - " + i)
    return 1 if (strict and issues) else 0


if __name__ == "__main__":
    sys.exit(main())
