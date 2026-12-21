#!/usr/bin/env python3
"""Rigenera design/bestiary/indice-visivo.md.

Per ogni creatura di bestiario.md controlla: terra (schede di dettaglio),
concept 2D (assets/art/concept/creatures/<slug>/), modello 3D
(assets/art/creatures/<slug>/), immagini nella scheda del bestiario e
prompt pronti in prompt-produzione/ o in assets/ai-generated/prompts/. Uso, dalla radice del repo:
    python3 design/bestiary/strumenti/genera_indice.py
"""
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BEST = ROOT / "design/bestiary"
ALIAS = {"Yamata no Orochi": "orochi", "Homo salvadego": "homo-salvadego", "Volpe a nove code": "volpe-nove-code"}
TERRE = {
    "stillmere": "Stillmere", "cedar-deep": "Cedar Deep", "hollow-plains": "Hollow Plains",
    "eight-vales": "Eight Vales", "narrows": "Narrows", "floe": "Floe", "scrivenhold": "Scrivenhold",
}


def slug(name: str) -> str:
    if name in ALIAS:
        return ALIAS[name]
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main() -> None:
    text = (BEST / "bestiario.md").read_text(encoding="utf-8")
    creature, env, cur, imgs = [], None, None, set()
    for line in text.splitlines():
        if line.startswith("## "):
            env = line[3:].strip()
        elif line.startswith("### "):
            cur = line[4:].strip()
            creature.append((env, cur))
        elif line.startswith("**Immagini") and cur:
            imgs.add(cur)
    schede = {}
    for f in sorted((BEST / "schede-dettaglio").glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("### "):
                name = re.sub(r"\s*\(.*$", "", line[4:]).strip()
                schede[name] = f.stem
    files = list((BEST / "prompt-produzione").glob("*.md")) + list((ROOT / "assets/ai-generated/prompts").glob("creature-*.md"))
    prompts = "\n".join(p.read_text(encoding="utf-8") for p in files)
    rows, tot = [], {"scheda": 0, "concept": 0, "3d": 0, "img": 0, "prompt": 0}
    for env_name, name in creature:
        s = slug(name)
        scheda = schede.get(name, "")
        concept = (ROOT / "assets/art/concept/creatures" / s).is_dir()
        model = any((ROOT / "assets/art/creatures" / v).is_dir() for v in (s, s.replace("-", "_")))
        prompt = re.search(rf"^## {re.escape(s)}-ref", prompts, re.M | re.I) is not None
        flags = [bool(scheda), concept, model, name in imgs, prompt]
        for k, v in zip(tot, flags):
            tot[k] += v
        terra = TERRE.get(scheda, "senza terra")
        cells = [f"[{scheda}](schede-dettaglio/{scheda}.md)" if scheda else "no"] + ["sì" if v else "" for v in flags[1:]]
        rows.append(f"| {name} | {env_name} | {terra} | " + " | ".join(cells) + " |")
    n = len(creature)
    out = [
        "# Indice visivo del bestiario",
        "",
        "File generato da `strumenti/genera_indice.py`: non modificarlo a mano, rilancia lo script dopo ogni nuova scheda, concept, modello o immagine.",
        "",
        f"Creature: {n} · schede di dettaglio: {tot['scheda']} · prompt pronti: {tot['prompt']} · concept 2D: {tot['concept']} · modelli 3D: {tot['3d']} · immagini nel bestiario: {tot['img']}.",
        "",
        "Le immagini nel bestiario valgono sia per `bestiario.md` sia per il documento Claude, che si aggiornano insieme. La terra viene dal file della scheda di dettaglio.",
        "",
        "| Creatura | Ambiente | Terra | Scheda | Prompt pronti | Concept 2D | Modello 3D | Immagini |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    # riordina le colonne: prompt prima di concept
    for r in rows:
        c = r.split(" | ")
        c[4], c[5], c[6], c[7] = c[7].rstrip(" |"), c[4], c[5], c[6] + " |"
        out.append(" | ".join(c))
    (BEST / "indice-visivo.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{n} creature, {tot}")


if __name__ == "__main__":
    main()
