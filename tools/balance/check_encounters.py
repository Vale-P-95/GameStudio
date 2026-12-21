#!/usr/bin/env python3
"""Checks the creature encounters in design/mechanics/data/incontri-slice.json.

Prints observations, not verdicts, against the rules of
design/mechanics/meccaniche-di-gioco.md and incontri-e-bestiario.md:
every page line has at least two routes, every attack has a tell and a
punish window, dodge-only attacks are readable, phases descend, an ambiguous
creature has two real outcomes, and the tale actions shorten a fight enough.
With --strict it exits 1 when something is off.

Usage: python3 tools/balance/check_encounters.py [--strict] [path/to/incontri.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[2] / "design/mechanics/data/incontri-slice.json"
CATEGORIES = {"appearance", "place", "habit", "fear_respect", "tale"}
ROUTES = {"observe", "deduce", "fight", "listen"}
MIN_RED_WINDUP = 0.6  # dodge-only attacks need a longer tell
MIN_RECOVERY = 0.6  # punish window
MIN_WHITE_WINDUP = 0.4


def check_lines(enc: dict, notes: set[str]) -> list[str]:
    out = []
    for ln in enc.get("lines", []):
        where = f"{enc['id']}.{ln['id']}"
        if ln["category"] not in CATEGORIES:
            out.append(f"{where}: categoria sconosciuta {ln['category']}")
        if len(ln["routes"]) < 2:
            out.append(f"{where}: una sola via per scriverla (la regola ne chiede almeno due)")
        for r in ln["routes"]:
            if r["type"] not in ROUTES:
                out.append(f"{where}: via sconosciuta {r['type']}")
            if r["type"] == "deduce":
                for n in r["notes"]:
                    if n not in notes:
                        out.append(f"{where}: la deduzione usa l'appunto {n}, che nessuna osservazione produce")
        if not ln["reveals"]:
            out.append(f"{where}: la riga non rivela niente di utile")
    return out


def check_attacks(enc: dict) -> list[str]:
    out = []
    ids = {a["id"] for a in enc.get("attacks", [])}
    for a in enc.get("attacks", []):
        where = f"{enc['id']}.{a['id']}"
        if not a.get("tell"):
            out.append(f"{where}: nessun segnale")
        if a["parryable"] and a["windup"] < MIN_WHITE_WINDUP:
            out.append(f"{where}: preparazione {a['windup']} s, troppo corta anche per una parata")
        if not a["parryable"] and a["windup"] < MIN_RED_WINDUP:
            out.append(f"{where}: attacco da schivare con preparazione {a['windup']} s (minimo {MIN_RED_WINDUP})")
        if a["recovery"] < MIN_RECOVERY:
            out.append(f"{where}: finestra di punizione {a['recovery']} s (minimo {MIN_RECOVERY})")
    for ph in enc.get("phases", []):
        for aid in ph["attacks"]:
            if aid not in ids:
                out.append(f"{enc['id']} fase {ph['id']}: attacco {aid} non definito")
    enters = [ph["enter_at"] for ph in enc.get("phases", [])]
    if enters != sorted(enters, reverse=True) or (enters and enters[0] != 1.0):
        out.append(f"{enc['id']}: soglie di fase non decrescenti da 1.0: {enters}")
    for a in enc.get("attacks", []):
        used = [ph["id"] for ph in enc.get("phases", []) if a["id"] in ph["attacks"]]
        if used and min(used) < a["min_phase"]:
            out.append(f"{enc['id']}.{a['id']}: usato in fase {min(used)} ma min_phase {a['min_phase']}")
    return out


def check_outcomes(enc: dict) -> list[str]:
    out = []
    real = [o for o in enc["outcomes"] if o.get("facts")]
    if enc["disposition"] == "ambiguous" and len(real) < 2:
        out.append(f"{enc['id']}: creatura ambigua con meno di due esiti veri (I-54)")
    for ta in enc.get("tale_actions", []):
        if not ta.get("signpost"):
            out.append(f"{enc['id']}.{ta['id']}: azione del racconto senza indizio")
    return out


def simulate(cat: dict) -> list[str]:
    """Minutes to bring Resolve to zero, with and without tale actions."""
    out = []
    sim = cat["simulation"]
    t = sim["targets"]
    print("\nTempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)")
    for key, uses in sim["tale_uses"].items():
        cid = key.split("_")[0]
        enc = next(e for e in cat["encounters"] if e["id"] == cid)
        dps = sim["effective_dps"][cid]
        base = enc["resolve"] / dps
        by_id = {ta["id"]: ta for ta in enc["tale_actions"]}
        removed = sum(-by_id[a]["resolve_pct"] / 100 * enc["resolve"] * n for a, n in uses.items())
        stun = sim["stun_bonus_s"].get(cid, 0.0)
        rest = max(enc["resolve"] - removed - stun * sim.get("stun_dps", dps), 0.0)  # during a stun hits count double
        tale = rest / dps
        saved = 100 * (1 - tale / base)
        print(f"  {key:15}: senza racconto {base/60:4.1f} min, con racconto {tale/60:4.1f} min, risparmio {saved:3.0f}%")
        if saved < t["tale_saves_min_pct"]:
            out.append(f"{key}: il racconto fa risparmiare solo {saved:.0f}% (minimo {t['tale_saves_min_pct']}%)")
        lo, hi = t["boss_minutes"] if enc.get("boss") else t["minor_minutes"]
        if not (lo <= base / 60 <= hi):
            out.append(f"{key}: {base/60:.1f} min senza racconto, fuori da {lo}-{hi}")
    print("  kappa (inchino): Resolve a zero con un gesto, circa 0,1 min")
    return out


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cat = json.loads((Path(args[0]) if args else DEFAULT).read_text(encoding="utf-8"))
    issues: list[str] = []
    for enc in cat["encounters"]:
        notes = {r["clue"] for ln in enc.get("lines", []) for r in ln["routes"] if r["type"] == "observe"}
        issues += check_lines(enc, notes) + check_attacks(enc) + check_outcomes(enc)
        print(f"{enc['id']:11} via {enc['way']:5} righe {len(enc.get('lines', []))} attacchi {len(enc.get('attacks', []))} "
              f"azioni del racconto {len(enc.get('tale_actions', []))} esiti {len(enc['outcomes'])}")
    issues += simulate(cat)
    print("\nOsservazioni:" if issues else "\nNessuna osservazione: tutte le regole rispettate.")
    for i in issues:
        print("  - " + i)
    return 1 if ("--strict" in sys.argv and issues) else 0


if __name__ == "__main__":
    sys.exit(main())
