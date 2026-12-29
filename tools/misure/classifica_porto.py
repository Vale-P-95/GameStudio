#!/usr/bin/env python3
"""Classifica dei costi del porto dai costi.json di harbour_cost e harbour_trials.

    python3 tools/misure/classifica_porto.py qhd/costi.json fhd/costi.json > classifica.md

Per ogni voce e risoluzione: millisecondi di scheda video che si risparmiano togliendola, quota sul
fotogramma intero della stessa vista, e la vista e la luce dove pesa di più. Se il file ha il
confronto delle immagini (harbour_trials), dice anche quanti punti cambiano: 0 vuol dire che in
quelle immagini ferme il lavoro tolto non si vedeva. Le quote non si sommano: le voci si
sovrappongono. "Utile o spreco", tecnica e guadagno atteso si aggiungono a mano dopo aver guardato
le immagini.
"""

import json
import sys
from collections import defaultdict

INTERO = "tutto acceso"
# Voci che non tolgono un elemento: rifanno il lavoro come prima, o cambiano la risoluzione.
A_PARTE = (
    "tre quarti dei pixel",
    "FSR 2 qualità (67%)",
    "fondale fuori dalle ombre",
    "posti in più per le ombre",
)


def voci(dati):
    """{voce: [(risparmio_ms, quota, luce, punto), ...]}, una riga per vista."""
    viste = defaultdict(lambda: defaultdict(list))
    for riga in dati["righe"]:
        viste[riga["luce"], riga["punto"]][riga["voce"]].append(riga["gpu_ms"])
    trovate = defaultdict(list)
    for (luce, punto), per_voce in viste.items():
        if INTERO not in per_voce:
            continue
        intero = sum(per_voce[INTERO]) / len(per_voce[INTERO])
        for voce, tempi in per_voce.items():
            if voce == INTERO or intero <= 0:
                continue
            risparmio = intero - sum(tempi) / len(tempi)
            trovate[voce].append((risparmio, risparmio / intero, luce, punto))
    return trovate


def interi(dati):
    """Fotogramma intero per luce: (ms medi di scheda video, fotogramma peggiore)."""
    per_luce = defaultdict(list)
    for riga in dati["righe"]:
        if riga["voce"] == INTERO:
            per_luce[riga["luce"]].append((riga["gpu_ms"], riga["peggiore_ms"]))
    return {
        luce: (sum(g for g, _ in righe) / len(righe), max(p for _, p in righe))
        for luce, righe in per_luce.items()
    }


def punti_cambiati(dati):
    peggio = {}
    for immagine in dati.get("immagini", []):
        voce = immagine["voce"]
        peggio[voce] = max(peggio.get(voce, 0), immagine["punti_diversi"])
    return peggio


def classifica(dati):
    righe = [f"## {dati['misura']}", "", dati.get("macchina", "")]
    if dati.get("errori"):
        righe.append(f"**Misura non valida:** {'; '.join(dati['errori'])}")
    righe += ["", "| Luce | Scheda video, media ms | Fotogramma peggiore ms |", "|---|---|---|"]
    righe += [f"| {luce} | {g:.2f} | {p:.2f} |" for luce, (g, p) in sorted(interi(dati).items())]
    righe += [
        "",
        "| Voce | Risparmio medio ms | Quota | Massimo ms | Dove pesa di più | Punti cambiati |",
        "|---|---|---|---|---|---|",
    ]
    cambiati = punti_cambiati(dati)
    if "controllo" in cambiati:
        righe.insert(
            -3, f"Punti diversi senza cambiare niente (controllo): {cambiati['controllo']}."
        )
    trovate = voci(dati)
    media = {v: sum(x[0] for x in viste) / len(viste) for v, viste in trovate.items()}
    for voce in sorted(trovate, key=lambda v: (v in A_PARTE, -media[v])):
        viste = trovate[voce]
        massimo, _, luce, punto = max(viste)
        quota = sum(x[1] for x in viste) / len(viste)
        nome = f"{voce} (a parte)" if voce in A_PARTE else voce
        righe.append(
            f"| {nome} | {media[voce]:.2f} | {quota:.0%} | {massimo:.2f} | {luce}, {punto} "
            f"| {cambiati.get(voce, 'non misurato')} |"
        )
    return "\n".join(righe)


def main(file):
    if not file:
        sys.exit(__doc__)
    tabelle = []
    for nome in file:
        with open(nome, encoding="utf-8") as f:
            tabelle.append(classifica(json.load(f)))
    print("# Classifica dei costi del porto\n\n" + "\n\n".join(tabelle))


if __name__ == "__main__":
    main(sys.argv[1:])
