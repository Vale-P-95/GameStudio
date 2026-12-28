#!/usr/bin/env python3
"""Registro delle richieste: controlla docs/richieste/registro.yaml e ne genera le pagine leggibili.

Uso:
    python3 tools/registro/registro.py controlla [--base origin/main]
    python3 tools/registro/registro.py genera [--html pagina.html] [--mappa mappa.html]

"controlla" esce con 1 se una riga è incompleta, se il README non corrisponde al registro o,
con --base, se una riga presente in quel ramo è stata cancellata.
"fatto" lo dichiara chi ha lavorato e serve una prova; "verificato" lo dà solo Valerio.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REGISTRO = ROOT / "docs/richieste/registro.yaml"
README = ROOT / "docs/richieste/README.md"
PAGINA = "https://claude.ai/artifact/G9RAg2FoVa8LJRdseCoo9P"
MAPPA = "https://claude.ai/artifact/UVRgPtNcTmV3uTomhgJ76S"
TECNICHE = "https://claude.ai/artifact/EvPdyprey74ucHTNUNdhjf"
MODELLO = Path(__file__).with_name("pagina.html")
PIANO = ROOT / "docs/richieste/piano.yaml"
MODELLO_MAPPA = Path(__file__).with_name("mappa.html")

STATI = {
    "in_corso": "In corso",
    "fatto": "Fatto, da verificare",
    "chiesto": "Chiesto, da approvare",
    "approvato": "Approvato, da iniziare",
    "proposto": "Proposto da Claude",
    "verificato": "Verificato da Valerio",
    "annullato": "Annullato",
}
OBBLIGATORI = ("id", "titolo", "origine", "data", "fonte", "fatto_quando", "stato", "corsia")
CAMPI = {*OBBLIGATORI, "richiesta", "in_gergo", "fasi", "pr", "prove", "note", "approvazione", "verifica"}
CODICE = re.compile(r"^(R-\d{3}|O-\d{2})$")
DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def leggi(testo: str) -> list[dict]:
    """Legge le voci dal testo YAML."""
    return (yaml.safe_load(testo) or {}).get("voci") or []


def _firma_di_valerio(voce: dict, campo: str) -> list[str]:
    firma = voce.get(campo)
    if not isinstance(firma, dict):
        return [f"manca '{campo}' con da, data e messaggio"]
    errori = []
    if firma.get("da") != "Valerio":
        errori.append(f"'{campo}.da' deve essere Valerio")
    if not DATA.match(str(firma.get("data", ""))):
        errori.append(f"'{campo}.data' deve essere AAAA-MM-GG")
    if not firma.get("messaggio"):
        errori.append(f"manca '{campo}.messaggio', il link alle sue parole")
    return errori


def errori_voce(voce: dict) -> list[str]:
    """Restituisce i problemi di una singola voce."""
    errori = [f"manca '{c}'" for c in OBBLIGATORI if not voce.get(c)]
    errori += [f"campo sconosciuto '{c}'" for c in voce if c not in CAMPI]
    codice, stato = str(voce.get("id", "")), voce.get("stato")
    if not CODICE.match(codice):
        errori.append("codice non valido: R-000 per le richieste, O-00 per le proposte")
    if not DATA.match(str(voce.get("data", ""))):
        errori.append("'data' deve essere AAAA-MM-GG")
    if codice.startswith("R-") and not voce.get("richiesta"):
        errori.append("manca 'richiesta', le parole di Valerio")
    if stato not in STATI:
        errori.append(f"stato '{stato}' non previsto")
    if codice.startswith("O-") and stato in ("approvato", "in_corso", "fatto", "verificato"):
        errori += _firma_di_valerio(voce, "approvazione")
    if stato == "approvato" and codice.startswith("R-"):
        errori += _firma_di_valerio(voce, "approvazione")
    if stato in ("fatto", "verificato") and not voce.get("prove"):
        errori.append(f"stato '{stato}' senza prove")
    if stato == "verificato":
        errori += _firma_di_valerio(voce, "verifica")
    if stato == "annullato" and not voce.get("note"):
        errori.append("annullato senza motivo in 'note'")
    return errori


def controlla(voci: list[dict], vecchie: list[dict] | None = None) -> list[str]:
    """Restituisce tutti i problemi del registro."""
    errori = [f"{v.get('id', '?')}: {e}" for v in voci for e in errori_voce(v)]
    conteggio = Counter(v.get("id") for v in voci)
    errori += [f"{c}: codice ripetuto" for c, n in conteggio.items() if n > 1]
    errori += [f"{v['id']}: riga cancellata, usa 'annullato'" for v in vecchie or [] if v["id"] not in conteggio]
    return errori


def _prove(voce: dict) -> str:
    pezzi = [f"[PR {n}](https://github.com/Vale-P-95/GameStudio/pull/{n})" for n in voce.get("pr") or []]
    for i, p in enumerate(voce.get("prove") or [], 1):
        pezzi.append(f"[prova {i}]({p if p.startswith('http') else '../../' + p})")
    return ", ".join(pezzi)


def pagina_md(voci: list[dict]) -> str:
    """Genera il README del registro, raggruppato per stato."""
    righe = [
        "# Registro delle richieste",
        "",
        "<!-- Pagina generata: modifica registro.yaml, poi `python3 tools/registro/registro.py genera`. -->",
        "",
        "Cosa ha chiesto Valerio, a che punto è e con quale prova. **Fatto** lo dichiara chi ha lavorato, "
        "con una prova. **Verificato** lo dà solo Valerio. Le righe non si cancellano mai.",
        "",
        f"Per cercare e filtrare c'è la [pagina del registro]({PAGINA}): chi aggiorna il registro ripubblica lì "
        "il file scritto da `genera --html`.",
        "",
        f"Per orientarsi fra fasi, cancelli e obiettivi c'è la [mappa cliccabile del piano]({MAPPA}): si ripubblica "
        "allo stesso modo con `genera --mappa`; fasi e corsie stanno in `piano.yaml`.",
        "",
        "Le PR elencate sono il lavoro collegato, non la prova che la richiesta sia chiusa.",
        "",
    ]
    for stato, nome in STATI.items():
        gruppo = [v for v in voci if v["stato"] == stato]
        if not gruppo:
            continue
        righe += [f"## {nome} ({len(gruppo)})", "", "| Codice | Cosa | Fatto quando | Collegamenti |", "| --- | --- | --- | --- |"]
        for v in gruppo:
            cosa = f"[{v['titolo']}]({v['fonte']})" + (f"<br>{v['note']}" if v.get("note") else "")
            celle = [v["id"], cosa, "<br>".join(v["fatto_quando"]), _prove(v)]
            righe.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in celle) + " |")
        righe.append("")
    return "\n".join(righe)


def pagina_html(voci: list[dict]) -> str:
    """Genera la pagina da pubblicare: stesso contenuto, con le parole di Valerio e i filtri."""

    def e(testo: object) -> str:
        return html.escape(str(testo))

    schede = []
    for stato in STATI:
        for v in (x for x in voci if x["stato"] == stato):
            link = [f'<a href="https://github.com/Vale-P-95/GameStudio/pull/{n}">PR {n}</a>' for n in v.get("pr") or []]
            for i, p in enumerate(v.get("prove") or [], 1):
                url = p if p.startswith("https://") else f"https://github.com/Vale-P-95/GameStudio/blob/main/{p}"
                link.append(f'<a href="{e(url)}">Prova {i}</a>')
            parole = f"<blockquote>{e(v['richiesta'])}</blockquote>" if v.get("richiesta") else ""
            gergo = f"<p>Nel settore: {e(v['in_gergo'])}</p>" if v.get("in_gergo") else ""
            note = f"<p>{e(v['note'])}</p>" if v.get("note") else ""
            condizioni = "".join(f"<li>{e(c)}</li>" for c in v["fatto_quando"])
            schede.append(
                f'<details data-s="{stato}"><summary><b>{v["id"]}</b><span>{e(v["titolo"])}</span>'
                f'<i class="{stato}">{STATI[stato]}</i></summary><div>{parole}{gergo}'
                f"<h3>Fatto quando</h3><ul>{condizioni}</ul>{note}"
                f'<p>Corsia: {e(v["corsia"])}. Chiesto il {e(v["data"])}. '
                f'<a href="{e(v["fonte"])}">Messaggio</a>{"".join(", " + x for x in link)}</p></div></details>'
            )
    conteggi = Counter(v["stato"] for v in voci)
    filtri = "".join(
        f'<button id="f-{s}" data-f="{s}" aria-pressed="false"><b>{conteggi[s]}</b>{n}</button>'
        for s, n in STATI.items()
        if conteggi[s]
    )
    modello = MODELLO.read_text(encoding="utf-8")
    return modello.replace("{{FILTRI}}", filtri).replace("{{MAPPA}}", MAPPA).replace("{{SCHEDE}}", "\n".join(schede))


def errori_piano(voci: list[dict], piano: dict) -> list[str]:
    """Controlla che ogni voce del registro trovi posto nella mappa del piano."""
    corsie = {c["nome"] for c in piano["corsie"]}
    fasi = range(len(piano["fasi"]))
    errori = [f"{v['id']}: corsia '{v['corsia']}' assente da piano.yaml" for v in voci if v.get("corsia") not in corsie]
    errori += [f"{v['id']}: fasi mancanti o non previste" for v in voci if not v.get("fasi") or set(v["fasi"]) - set(fasi)]
    if piano["adesso"]["fase"] not in fasi:
        errori.append("piano.yaml: 'adesso.fase' non prevista")
    note = set(piano.get("tavole") or {})
    rami = [f.get(ramo, {}) for f in piano["fasi"] for ramo in ("ambiente", "wren")]
    passi = [p for r in rami for p in r.get("passi", []) if isinstance(p, dict)]
    citate = {p["tavole"] for p in passi if p.get("tavole")}
    citate |= set(re.findall(r"\[\[([\w-]+)\|", piano["adesso"].get("testo", "")))
    citate |= {t for elenco in (piano.get("tavole_voci") or {}).values() for t in elenco}
    errori += [f"piano.yaml: raccolta di tavole '{t}' non prevista" for t in sorted(citate - note)]
    errori += [f"piano.yaml: tavole_voci cita {c}, assente" for c in piano.get("tavole_voci") or {} if c not in {v["id"] for v in voci}]
    return errori


def pagina_mappa(voci: list[dict], piano: dict) -> str:
    """Genera la mappa cliccabile: le fasi da piano.yaml, gli obiettivi dal registro."""
    campi = ("id", "titolo", "richiesta", "fatto_quando", "corsia", "fasi", "note", "fonte")
    schede = [
        {**{c: v.get(c) for c in campi}, "stato": STATI[v["stato"]], "pr": v.get("pr") or []}
        for v in voci
        if v["stato"] != "annullato"
    ]
    dati = json.dumps({**piano, "voci": schede}, ensure_ascii=False).replace("<", "\\u003c")
    return MODELLO_MAPPA.read_text(encoding="utf-8").replace("{{REGISTRO}}", PAGINA).replace("{{TECNICHE}}", TECNICHE).replace("{{DATI}}", dati)


def main() -> int:
    """Punto d'ingresso da riga di comando."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    comandi = parser.add_subparsers(dest="comando", required=True)
    c = comandi.add_parser("controlla")
    c.add_argument("--base", help="ramo con cui confrontare, per trovare righe cancellate")
    g = comandi.add_parser("genera")
    g.add_argument("--html", type=Path, help="scrive anche la pagina da pubblicare")
    g.add_argument("--mappa", type=Path, help="scrive anche la mappa cliccabile del piano")
    args = parser.parse_args()

    voci = leggi(REGISTRO.read_text(encoding="utf-8"))
    vecchie = None
    if getattr(args, "base", None):
        percorso = REGISTRO.relative_to(ROOT).as_posix()
        # Un ramo sbagliato deve fermare il controllo; un registro che lì non c'è ancora no.
        subprocess.run(["git", "rev-parse", "--verify", "--quiet", args.base], cwd=ROOT, check=True, capture_output=True)
        git = subprocess.run(["git", "show", f"{args.base}:{percorso}"], cwd=ROOT, capture_output=True, text=True)
        vecchie = leggi(git.stdout) if git.returncode == 0 else None
    piano = yaml.safe_load(PIANO.read_text(encoding="utf-8"))
    errori = controlla(voci, vecchie) or errori_piano(voci, piano)
    if not errori and args.comando == "controlla":
        if not README.exists() or README.read_text(encoding="utf-8") != pagina_md(voci):
            errori = ["README.md non aggiornato: esegui 'python3 tools/registro/registro.py genera'"]
    if errori:
        print("\n".join(errori), file=sys.stderr)
        return 1
    if args.comando == "genera":
        README.write_text(pagina_md(voci), encoding="utf-8")
        if args.html:
            args.html.write_text(pagina_html(voci), encoding="utf-8")
        if args.mappa:
            args.mappa.write_text(pagina_mappa(voci, piano), encoding="utf-8")
    print(f"Registro a posto: {len(voci)} voci.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
