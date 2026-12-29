#!/usr/bin/env python3
"""Quanto tremano le ombre: conta i punti che vanno avanti e indietro da un fotogramma all'altro.

    python3 tools/misure/tremolio.py <cartella di harbour_shadows>

Un'ombra che si sposta cambia un punto in un verso solo; una che trema lo cambia e lo ricambia.
Per ogni vista e modo di muoversi scrive, su mille punti, quanti invertono verso con salti oltre
SOGLIA; "di ombre" è ciò che resta tolta la stessa scena senza ombre del sole.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SOGLIA = 12
SENZA = "ombre del sole"


def inversioni(cartella):
    """Media su tutti i terzetti di fotogrammi, per mille punti."""
    file = sorted(cartella.glob("*.png"))
    pila = np.stack([np.asarray(Image.open(f), dtype=np.int16) for f in file])
    passi = np.diff(pila, axis=0)
    prima, dopo = passi[:-1], passi[1:]
    verso = (np.minimum(np.abs(prima), np.abs(dopo)) > SOGLIA) & (prima * dopo < 0)
    return 1000.0 * float(verso.mean())


def main(radice):
    righe = []
    for vista in sorted((Path(radice) / "moto").iterdir()):
        for moto in ("sole", "passo"):
            valori = {modo.name: inversioni(modo / moto) for modo in vista.iterdir()}
            for modo, valore in valori.items():
                righe.append(
                    {
                        "vista": vista.name,
                        "moto": moto,
                        "modo": modo,
                        "per_mille": round(valore, 3),
                        "di_ombre": round(valore - valori[SENZA], 3),
                    }
                )
                print(
                    f"{vista.name[:28]:28} {moto:5} {modo:36} {valore:8.3f} {valore - valori[SENZA]:8.3f}"
                )
    (Path(radice) / "tremolio.json").write_text(
        json.dumps(righe, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
