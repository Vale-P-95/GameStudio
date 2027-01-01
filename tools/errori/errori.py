#!/usr/bin/env python3
"""Registro degli errori: un file per errore in docs/errori/, indice generato.

Comandi:
    nuovo "titolo breve"   crea il file di un errore nuovo
    indice                 scrive docs/errori/INDICE.md (non si versiona)
    controlla              controlla nomi, identificativi e campi
    assorbi                trasforma in file le righe "| E-..." rimaste in docs/ERRORI.md

L'identificativo di un errore nuovo e' E-AAMMGG-parole: non c'e' un contatore da
contendersi. I numeri vecchi (E-01, E-02, ...) restano; quando due errori avevano
lo stesso numero, il secondo e' diventato E-nnb, il terzo E-nnc.
"""

import argparse
import datetime
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
CARTELLA = RADICE / "docs" / "errori"
REGISTRO = RADICE / "docs" / "ERRORI.md"
INDICE = CARTELLA / "INDICE.md"

CAMPI = [
    "Data",
    "Sessione",
    "Cosa è successo",
    "Causa",
    "Impatto",
    "Soluzione",
    "Regola nata",
    "Stato",
]
NUMERATO = re.compile(r"E-(\d+)([b-z]?)$")
DATATO = re.compile(r"E-(\d{6})-[a-z0-9]+(?:-[a-z0-9]+)*$")
RIGA = re.compile(r"^\|\s*\**(E-\d+)\**\s*\|")


def celle(riga: str) -> list[str]:
    """Divide una riga di tabella; una barra preceduta da \\ resta nel testo."""
    parti = re.split(r"(?<!\\)\|", riga.strip())[1:-1]
    return [p.strip().replace("\\|", "|") for p in parti]


def titolo_breve(testo: str, limite: int = 100) -> str:
    testo = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", testo).replace("*", "")
    if len(testo) <= limite:
        return testo
    return testo[:limite].rsplit(" ", 1)[0].rstrip(",;:(") + "…"


def approfondisci_collegamenti(testo: str) -> str:
    """I collegamenti erano relativi a docs/: ora il file sta in docs/errori/."""
    return re.sub(r"\]\((?!https?:|#|mailto:|/)([^)]+)\)", r"](../\1)", testo)


def scheda(ident: str, valori: list[str]) -> str:
    """Testo del file di un errore a partire dalle celle dopo l'identificativo."""
    valori = [approfondisci_collegamenti(v) for v in valori]
    cosa = valori[2] if len(valori) > 2 else valori[-1]
    righe = [f"# {ident}: {titolo_breve(cosa)}", ""]
    if len(valori) == len(CAMPI):
        coppie = list(zip(CAMPI, valori))
    else:
        # Riga vecchia con colonne mancanti: le prime cinque sono sicure.
        coppie = list(zip(CAMPI[:5], valori[:5]))
        coppie += [("Soluzione, regola, stato", v) for v in valori[5:]]
    for nome, valore in coppie:
        righe += [f"**{nome}:** {valore}", ""]
    return "\n".join(righe).rstrip() + "\n"


def leggi(percorso: Path) -> dict:
    testo = percorso.read_text(encoding="utf-8")
    prima = testo.split("\n", 1)[0]
    m = re.match(r"# (E-[\w-]+): (.*)$", prima)
    campi = dict(re.findall(r"^\*\*([^*]+):\*\* (.*)$", testo, re.M))
    return {
        "file": percorso.name,
        "id": m.group(1) if m else "",
        "titolo": m.group(2) if m else "",
        "campi": campi,
    }


def errori() -> list[dict]:
    voci = [leggi(p) for p in CARTELLA.glob("E-*.md")]
    return sorted(voci, key=lambda v: ordine(v["file"][:-3]))


def ordine(ident: str) -> tuple:
    m = NUMERATO.match(ident)
    if m:
        return (0, int(m.group(1)), m.group(2))
    return (1, 0, ident)


def gemelli(voci: list[dict]) -> dict:
    gruppi: dict[str, list[str]] = {}
    for v in voci:
        m = NUMERATO.match(v["id"])
        if m:
            gruppi.setdefault(m.group(1), []).append(v["id"])
    return {i: [x for x in g if x != i] for g in gruppi.values() if len(g) > 1 for i in g}


def cmd_indice(_args) -> int:
    voci = errori()
    doppi = gemelli(voci)
    righe = [
        "# Indice degli errori",
        "",
        "Generato da `python3 tools/errori/errori.py indice`: non si modifica e non si versiona.",
        "",
        "| ID | Data | Stato | Cosa è successo |",
        "| --- | --- | --- | --- |",
    ]
    for v in voci:
        nota = ""
        if v["id"] in doppi:
            nota = f" (stesso numero: {', '.join(doppi[v['id']])})"
        titolo = v["titolo"].replace("|", "\\|")
        righe.append(
            f"| [{v['id']}]({v['file']}) | {v['campi'].get('Data', '')} "
            f"| {v['campi'].get('Stato', '')} | {titolo}{nota} |"
        )
    INDICE.write_text("\n".join(righe) + "\n", encoding="utf-8")
    print(f"{len(voci)} errori in {INDICE.relative_to(RADICE)}")
    return 0


def problemi() -> list[str]:
    guai = []
    for v in errori():
        atteso = v["file"][:-3]
        if v["id"] != atteso:
            guai.append(f"{v['file']}: il titolo deve iniziare con '# {atteso}: '")
        if not (NUMERATO.match(atteso) or DATATO.match(atteso)):
            guai.append(f"{v['file']}: nome non valido (E-AAMMGG-parole.md)")
        if DATATO.match(atteso):
            for campo in CAMPI:
                if not v["campi"].get(campo):
                    guai.append(f"{v['file']}: manca il campo '{campo}'")
    if REGISTRO.exists():
        for riga in REGISTRO.read_text(encoding="utf-8").split("\n"):
            if RIGA.match(riga):
                ident = RIGA.match(riga).group(1)
                guai.append(
                    f"docs/ERRORI.md: {ident} e' ancora una riga di tabella "
                    "(python3 tools/errori/errori.py assorbi)"
                )
    return guai


def cmd_controlla(_args) -> int:
    guai = problemi()
    for g in guai:
        print(g, file=sys.stderr)
    print(f"{len(errori())} errori, {len(guai)} problemi")
    return 1 if guai else 0


def parole(titolo: str) -> str:
    piano = unicodedata.normalize("NFKD", titolo).encode("ascii", "ignore").decode()
    return "-".join(re.findall(r"[a-z0-9]+", piano.lower())[:5])


def cmd_nuovo(args) -> int:
    oggi = datetime.date.today()
    slug = parole(args.titolo)
    if not slug:
        print("serve un titolo con almeno una parola", file=sys.stderr)
        return 1
    ident = f"E-{oggi:%y%m%d}-{slug}"
    percorso = CARTELLA / f"{ident}.md"
    if percorso.exists():
        print(f"esiste gia': {percorso.relative_to(RADICE)}", file=sys.stderr)
        return 1
    righe = [f"# {ident}: {args.titolo}", ""]
    for campo in CAMPI:
        valore = {"Data": f"{oggi:%d/%m/%Y}", "Stato": "Aperto"}.get(campo, "")
        righe += [f"**{campo}:** {valore}", ""]
    CARTELLA.mkdir(parents=True, exist_ok=True)
    percorso.write_text("\n".join(righe).rstrip() + "\n", encoding="utf-8")
    print(percorso.relative_to(RADICE))
    return 0


def istante_di_nascita(righe: list[str]) -> list[int]:
    """Quando ogni riga e' entrata nel registro, dalla storia di git (0 se ignoto)."""
    chiavi = [tuple(celle(r)[:4]) for r in righe]
    nascita: dict[tuple, int] = {}
    storia = subprocess.run(
        ["git", "log", "--reverse", "-p", "-U0", "--format=@@T %at", "--", "docs/ERRORI.md"],
        cwd=RADICE,
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    quando = 0
    for linea in storia.split("\n"):
        if linea.startswith("@@T "):
            quando = int(linea[4:])
        elif linea.startswith("+|"):
            chiave = tuple(celle(linea[1:])[:4])
            nascita[chiave] = min(nascita.get(chiave, quando), quando)
    return [nascita.get(c, 0) for c in chiavi]


def cmd_assorbi(_args) -> int:
    linee = REGISTRO.read_text(encoding="utf-8").split("\n")
    posizioni = [i for i, r in enumerate(linee) if RIGA.match(r)]
    if not posizioni:
        print("nessuna riga da assorbire")
        return 0
    righe = [linee[i] for i in posizioni]
    nascite = istante_di_nascita(righe)
    CARTELLA.mkdir(parents=True, exist_ok=True)
    presi = {p.stem: p.read_text(encoding="utf-8") for p in CARTELLA.glob("E-*.md")}
    # Il numero semplice va all'errore scritto per primo: e' quello che i rimandi
    # piu' vecchi intendono.
    for i in sorted(range(len(righe)), key=lambda k: (nascite[k] or 2**62, k)):
        valori = celle(righe[i])
        numero = RIGA.match(righe[i]).group(1)
        for lettera in ["", *"bcdefghij"]:
            ident = numero + lettera
            testo = scheda(ident, valori[1:])
            if ident not in presi or presi[ident] == testo:
                presi[ident] = testo
                (CARTELLA / f"{ident}.md").write_text(testo, encoding="utf-8")
                break
        else:
            raise SystemExit(f"troppi errori con il numero {numero}")
    # Tolgo le righe, l'intestazione della tabella e i vuoti che restano.
    via = set(posizioni)
    for i, riga in enumerate(linee):
        if riga.startswith("| ID | Data | Sessione |"):
            via |= {i, i + 1}
    resto = "\n".join(r for i, r in enumerate(linee) if i not in via)
    REGISTRO.write_text(re.sub(r"\n{3,}", "\n\n", resto), encoding="utf-8")
    print(f"{len(righe)} righe trasformate in file")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="comando", required=True)
    n = sub.add_parser("nuovo")
    n.add_argument("titolo")
    n.set_defaults(fn=cmd_nuovo)
    for nome, fn in [
        ("indice", cmd_indice),
        ("controlla", cmd_controlla),
        ("assorbi", cmd_assorbi),
    ]:
        sub.add_parser(nome).set_defaults(fn=fn)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
