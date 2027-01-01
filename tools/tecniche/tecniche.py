#!/usr/bin/env python3
"""Schede delle tecniche: indice in docs/TECNICHE.md e pagina da leggere.

    python3 tools/tecniche/tecniche.py genera                  rifà l'indice
    python3 tools/tecniche/tecniche.py genera --html CARTELLA  rifà anche la pagina con le immagini (serve Pillow)
    python3 tools/tecniche/tecniche.py controlla               schede complete, collegamenti buoni, indice allineato

Le schede si scrivono in docs/tecniche/<argomento>.md; l'indice non si tocca a mano.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import io
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
SCHEDE = RADICE / "docs" / "tecniche"
INDICE = RADICE / "docs" / "TECNICHE.md"
GITHUB = "https://github.com/Vale-P-95/GameStudio"
# Ordine in cui si leggono gli argomenti: prima ciò che si vede, poi come si lavora.
ARGOMENTI = [
    "pioggia", "acqua", "vento", "cielo", "luce", "nebbia", "superfici", "piante", "wren", "animazioni",
    "fisica", "fluidita", "telecamera", "edifici", "blender", "suono", "strumenti",
]
STATI = ["in gioco", "nel porto di prova", "in prova", "spenta", "strumento in uso", "solo studiata", "scartata"]
OBBLIGATORI = ["Che cosa fa", "Stato", "Dove sta", "Costo", "Fonte"]
INIZIO, FINE = "<!-- indice:inizio (generato da tools/tecniche/tecniche.py) -->", "<!-- indice:fine -->"
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


def ancora(titolo: str) -> str:
    """L'ancora che GitHub dà a un titolo."""
    return re.sub(r"[^\w\- ]", "", titolo.lower().strip()).replace(" ", "-")


def leggi(testo: str, argomento: str) -> tuple[str, list[dict]]:
    """Titolo dell'argomento e schede: ogni scheda ha titolo, ancora, stato e campi in ordine."""
    nome, schede = argomento, []
    for riga in testo.split("\n"):
        if riga.startswith("# "):
            nome = riga[2:].strip()
        elif riga.startswith("### "):
            titolo = riga[4:].strip()
            schede.append({"titolo": titolo, "ancora": ancora(titolo), "argomento": argomento, "campi": []})
        elif schede:
            campo = re.match(r"^- \*\*(.+?):\*\* ?(.*)$", riga)
            if campo:
                schede[-1]["campi"].append([campo.group(1), campo.group(2)])
            elif schede[-1]["campi"]:
                schede[-1]["campi"][-1][1] += "\n" + riga
    for scheda in schede:
        scheda["campi"] = [(nome_campo, valore.strip()) for nome_campo, valore in scheda["campi"]]
        scheda["stato"] = next((s for s in STATI if valore_di(scheda, "Stato").startswith(s)), "")
    return nome, schede


def valore_di(scheda: dict, campo: str) -> str:
    return next((valore for nome, valore in scheda["campi"] if nome == campo), "")


def tutte(cartella: Path = SCHEDE) -> list[tuple[str, str, list[dict]]]:
    """(argomento, titolo, schede) nell'ordine di lettura."""
    return [(a, *leggi((cartella / f"{a}.md").read_text(encoding="utf-8"), a)) for a in ARGOMENTI]


def errori(argomenti: list[tuple[str, str, list[dict]]]) -> list[str]:
    """Che cosa manca o è sbagliato nelle schede."""
    trovati, viste = [], {}
    for argomento, _, schede in argomenti:
        for scheda in schede:
            chi = f"{argomento}.md, «{scheda['titolo']}»"
            if scheda["ancora"] in viste:
                trovati.append(f"{chi}: titolo già usato in {viste[scheda['ancora']]}.md")
            viste[scheda["ancora"]] = argomento
            for campo in OBBLIGATORI:
                if not valore_di(scheda, campo):
                    trovati.append(f"{chi}: manca «{campo}»")
            if not scheda["stato"]:
                trovati.append(f"{chi}: lo stato deve iniziare con uno di: {', '.join(STATI)}")
    for argomento, _, schede in argomenti:
        for scheda in schede:
            for _, dove in LINK.findall("\n".join(v for _, v in scheda["campi"])):
                pagina, _, nome = dove.partition("#")
                if nome and (not pagina or pagina.removesuffix(".md") in ARGOMENTI):
                    if viste.get(nome) != (pagina.removesuffix(".md") or argomento):
                        trovati.append(f"{argomento}.md, «{scheda['titolo']}»: la scheda {dove} non esiste")
    return trovati


def file_mancanti(argomenti: list[tuple[str, str, list[dict]]]) -> list[str]:
    """File citati che qui non ci sono: di solito arrivano con una PR ancora aperta."""
    mancano = set()
    for _, _, schede in argomenti:
        for scheda in schede:
            for _, dove in LINK.findall("\n".join(v for _, v in scheda["campi"])):
                percorso = dove.partition("#")[0]
                if percorso and "://" not in percorso and not (SCHEDE / percorso).exists():
                    mancano.add(percorso.replace("../../", ""))
    return sorted(mancano)


def indice_md(argomenti: list[tuple[str, str, list[dict]]]) -> str:
    righe = [INIZIO, "", "| Argomento | Schede | In gioco | Nel porto di prova |", "|---|---|---|---|"]
    for argomento, nome, schede in argomenti:
        conta = [sum(s["stato"] == stato for s in schede) or "" for stato in STATI[:2]]
        righe.append(f"| [{nome}](#{ancora(nome)}) | {len(schede)} | {conta[0]} | {conta[1]} |")
    for argomento, nome, schede in argomenti:
        righe += ["", f"### {nome}", "", f"Schede complete: [tecniche/{argomento}.md](tecniche/{argomento}.md)", "",
                  "| Tecnica | Stato | Che cosa fa |", "|---|---|---|"]
        for s in schede:
            righe.append(
                f"| <a id=\"{s['ancora']}\"></a>[{s['titolo']}](tecniche/{argomento}.md#{s['ancora']}) "
                f"| {s['stato']} | {valore_di(s, 'Che cosa fa').replace('|', '/')} |"
            )
    righe += ["", "## Verdetti sull'alleggerimento", "",
              "Dalle schede con il campo **Verdetto**. Perché, come funziona e prove sono nella scheda.", "",
              "| Tecnica | Stato | Verdetto |", "|---|---|---|"]
    for argomento, _, schede in argomenti:
        for s in schede:
            verdetto = valore_di(s, "Verdetto")
            if verdetto:
                breve = verdetto.split("**")[1] if verdetto.startswith("**") else verdetto.split("\n")[0]
                righe.append(f"| [{s['titolo']}](tecniche/{argomento}.md#{s['ancora']}) | {s['stato']} "
                             f"| {breve.rstrip('.:,')} |")
    righe += ["", "## Scartate", "", "Non rifarle senza un motivo nuovo: il perché è nella scheda.", ""]
    for argomento, _, schede in argomenti:
        for s in schede:
            dove = f"tecniche/{argomento}.md#{s['ancora']}"
            if s["stato"] == "scartata":
                righe.append(f"- [{s['titolo']}]({dove})")
            for campo, valore in s["campi"]:
                if campo.startswith("Provato: ") and valore.startswith(("scartat", "messa da parte")):
                    righe.append(f"- {campo[9:]}: in [{s['titolo']}]({dove})")
    return "\n".join([*righe, "", FINE])


def con_indice(testo: str, nuovo: str) -> str:
    prima, _, resto = testo.partition(INIZIO)
    return prima + nuovo + resto.partition(FINE)[2]


# --- pagina da leggere ---

def _in_riga(testo: str, argomento: str) -> str:
    """Markdown di una riga in HTML: codice, grassetto, corsivo, collegamenti e numeri di PR."""
    pezzi = []

    def tieni(codice: str) -> str:
        pezzi.append(codice)
        return f"\0{len(pezzi) - 1}\0"

    def collega(trovato: re.Match) -> str:
        parole, dove = trovato.group(1), trovato.group(2)
        testo_link = html.escape(parole).replace("`", "")
        percorso, _, nome = dove.partition("#")
        if "://" in dove:
            return tieni(f'<a href="{html.escape(dove)}">{testo_link}</a>')
        if nome and (not percorso or percorso.removesuffix(".md") in ARGOMENTI):
            return tieni(f'<a href="#{html.escape(nome)}">{testo_link}</a>')
        vero = (SCHEDE / percorso).resolve()
        if vero.exists() and RADICE in vero.parents:
            tipo = "tree" if vero.is_dir() else "blob"
            return tieni(f'<a href="{GITHUB}/{tipo}/main/{vero.relative_to(RADICE)}">{testo_link}</a>')
        return tieni(testo_link)

    testo = LINK.sub(collega, testo)
    testo = re.sub(r"`([^`]+)`", lambda m: tieni(f"<code>{html.escape(m.group(1))}</code>"), testo)
    testo = html.escape(testo, quote=False)
    testo = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", testo)
    testo = re.sub(r"(?<!\w)\*([^*\s][^*]*?)\*(?!\w)", r"<em>\1</em>", testo)
    testo = re.sub(r"\bPR (\d{2,4})\b", rf'<a href="{GITHUB}/pull/\1">PR \1</a>', testo)
    while "\0" in testo:
        testo = re.sub("\0(\\d+)\0", lambda m: pezzi[int(m.group(1))], testo)
    return testo


def _blocco(testo: str, argomento: str) -> str:
    """Un campo su più righe: paragrafi, elenchi, tabelle e blocchi di codice."""
    uscita, elenco, tabella, codice = [], [], [], None

    def chiudi() -> None:
        if elenco:
            uscita.append("<ul>" + "".join(f"<li>{x}</li>" for x in elenco) + "</ul>")
            elenco.clear()
        if tabella:
            celle = [[_in_riga(c.strip(), argomento) for c in r.strip().strip("|").split("|")] for r in tabella if "---" not in r]
            testa = "".join(f"<th>{c}</th>" for c in celle[0])
            corpo = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in celle[1:])
            uscita.append(f'<div class="tab"><table><tr>{testa}</tr>{corpo}</table></div>')
            tabella.clear()

    for riga in testo.split("\n"):
        spoglia = riga.strip()
        if spoglia.startswith("```"):
            chiudi()
            if codice is None:
                codice = []
            else:
                uscita.append(f"<pre>{html.escape(chr(10).join(codice))}</pre>")
                codice = None
        elif codice is not None:
            codice.append(riga)
        elif spoglia.startswith("|"):
            if elenco:
                chiudi()
            tabella.append(spoglia)
        elif re.match(r"^(- |\* |\d+\. )", spoglia):
            if tabella:
                chiudi()
            elenco.append(_in_riga(re.sub(r"^(- |\* |\d+\. )", "", spoglia), argomento))
        elif not spoglia:
            chiudi()
        elif elenco:
            elenco[-1] += " " + _in_riga(spoglia, argomento)
        else:
            chiudi()
            uscita.append(f"<p>{_in_riga(spoglia, argomento)}</p>")
    chiudi()
    return "".join(uscita)


def immagine_di(scheda: dict) -> Path | None:
    """Il file dell'immagine di confronto, se la scheda ne ha una."""
    valore = valore_di(scheda, "Immagine")
    trovato = LINK.search(valore)
    if trovato:
        return SCHEDE / trovato.group(2)
    condivisa = re.search(r"`(/[^`]+\.(?:jpg|png|webp))`", valore)
    return Path(condivisa.group(1)) if condivisa else None


def _leggibile(file: Path) -> bool:
    """Falso se il file manca o se è solo il segnaposto di Git LFS."""
    return file.is_file() and not file.read_bytes()[:40].startswith(b"version https://git-lfs")


def nome_foto(scheda: dict) -> str:
    """Nome corto e stabile della copia leggera."""
    return hashlib.md5(scheda["ancora"].encode()).hexdigest()[:6] + ".jpg"


def pagina_html(argomenti: list[tuple[str, str, list[dict]]], miniature: dict[str, str]) -> str:
    """La pagina intera. `miniature`: ancora della scheda e miniatura in base64."""
    blocchi, conta = [], {s: 0 for s in STATI}
    for argomento, nome, schede in argomenti:
        righe = []
        for s in schede:
            conta[s["stato"]] += 1
            foto = ""
            if s["ancora"] in miniature:
                titolo = html.escape(s["titolo"], quote=True)
                foto = (f'<button class="foto" data-i="{nome_foto(s)}" aria-label="Apri l\'immagine: {titolo}">'
                        f'<img src="data:image/jpeg;base64,{miniature[s["ancora"]]}" alt="" width="160" height="90"></button>')
            principali = "".join(
                f"<dt>{campo}</dt><dd>{_blocco(valore_di(s, campo), argomento)}</dd>"
                for campo in ["Stato", "Costo", "Dove sta", "Fonte"]
            )
            altri = "".join(
                f"<dt>{_in_riga(campo, argomento)}</dt><dd>{_blocco(valore, argomento)}</dd>"
                for campo, valore in s["campi"] if campo not in [*OBBLIGATORI, "Immagine"]
            )
            altri = f"<h4>Per chi ci lavora</h4><dl>{altri}</dl>" if altri else ""
            righe.append(
                f'<article id="{s["ancora"]}" data-s="{s["stato"]}">{foto}<details><summary><h3>{_in_riga(s["titolo"], argomento)}</h3>'
                f'<p>{_in_riga(valore_di(s, "Che cosa fa"), argomento)}</p><i data-s="{s["stato"]}">{s["stato"]}</i></summary>'
                f"<dl>{principali}</dl>{altri}</details></article>"
            )
        blocchi.append(f'<section id="{argomento}"><h2>{html.escape(nome)}</h2>{"".join(righe)}</section>')
    indice = "".join(f'<li><a href="#{a}">{html.escape(n)}</a> {len(s)}</li>' for a, n, s in argomenti)
    filtri = "".join(f'<button data-f="{s}" aria-pressed="false"><b>{n}</b>{s}</button>' for s, n in conta.items())
    modello = (Path(__file__).parent / "pagina.html").read_text(encoding="utf-8")
    return modello.replace("{{INDICE}}", indice).replace("{{FILTRI}}", filtri).replace("{{SCHEDE}}", "".join(blocchi))


def scrivi_pagina(argomenti: list[tuple[str, str, list[dict]]], cartella: Path, altre: list[Path]) -> int:
    """Pagina e copie leggere delle immagini. `altre`: radici in cui cercare quelle che qui mancano."""
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    miniature = {}
    (cartella / "img").mkdir(parents=True, exist_ok=True)
    for _, _, schede in argomenti:
        for scheda in schede:
            file = immagine_di(scheda)
            if file is None:
                continue
            if not _leggibile(file) and RADICE in file.resolve().parents:
                relativo = file.resolve().relative_to(RADICE)
                file = next((r / relativo for r in altre if _leggibile(r / relativo)), file)
            if not _leggibile(file):
                print(f"immagine non trovata: {file}", file=sys.stderr)
                continue
            foto = Image.open(file).convert("RGB")
            piccola = foto.copy()
            foto.thumbnail((2400, 2400))
            foto.save(cartella / "img" / nome_foto(scheda), quality=80, progressive=True)
            lato = max(320 / piccola.width, 180 / piccola.height)
            piccola = piccola.resize((round(piccola.width * lato), round(piccola.height * lato)))
            memoria = io.BytesIO()
            piccola.crop((0, 0, 320, 180)).save(memoria, "JPEG", quality=72)
            miniature[scheda["ancora"]] = base64.b64encode(memoria.getvalue()).decode()
    (cartella / "index.html").write_text(pagina_html(argomenti, miniature), encoding="utf-8")
    return len(miniature)


def main() -> int:
    scelta = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    scelta.add_argument("azione", choices=["genera", "controlla"])
    scelta.add_argument("--html", type=Path, help="cartella in cui scrivere la pagina")
    scelta.add_argument("--altre", type=Path, nargs="*", default=[], help="altre copie del repo con le immagini che qui mancano")
    argomenti_riga = scelta.parse_args()
    argomenti = tutte()
    problemi = errori(argomenti)
    testo = INDICE.read_text(encoding="utf-8")
    nuovo = con_indice(testo, indice_md(argomenti))
    if argomenti_riga.azione == "genera":
        INDICE.write_text(nuovo, encoding="utf-8")
        if argomenti_riga.html:
            print(f"pagina con {scrivi_pagina(argomenti, argomenti_riga.html, argomenti_riga.altre)} immagini")
    elif nuovo != testo:
        problemi.append("indice non allineato: lancia python3 tools/tecniche/tecniche.py genera")
    for problema in problemi:
        print(problema)
    mancano = file_mancanti(argomenti)
    if mancano:
        print(f"{len(mancano)} file citati non sono ancora qui (PR aperte):", ", ".join(mancano[:80]))
    print(f"{sum(len(s) for _, _, s in argomenti)} schede, {len(problemi)} errori")
    return 1 if problemi else 0


if __name__ == "__main__":
    sys.exit(main())
