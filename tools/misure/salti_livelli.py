#!/usr/bin/env python3
"""Quanto si vedono i cambi di modello camminando (tools/godot/harbour_levels.gd, film=).

    python3 tools/misure/salti_livelli.py <cartella>

`fermo` tiene sempre i modelli vicini. Per ogni altro modo si guarda quanto cambia, da un fotogramma
al successivo, la differenza da `fermo`: il passo e la luce sono gli stessi, resta il solo cambio di
modello. Un salto e' un fotogramma in cui molti punti cambiano insieme oltre SOGLIA.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SOGLIA = 16  # su 255


def leggi(cartella):
    for file in sorted(cartella.glob("*.png")):
        yield np.asarray(Image.open(file).convert("RGB"), dtype=np.int16)


def salti(radice, modo):
    """Per ogni fotogramma: per mille punti quanti cambiano oltre SOGLIA."""
    prima = None
    fatti = []
    for vera, tenuta in zip(leggi(radice / modo), leggi(radice / "fermo")):
        ora = vera - tenuta
        if prima is not None:
            fatti.append(1000.0 * float((np.abs(ora - prima).max(axis=2) > SOGLIA).mean()))
        prima = ora
    return fatti


def main(radice):
    radice = Path(radice)
    detti = {}
    for cartella in sorted(p for p in radice.iterdir() if p.is_dir() and p.name != "fermo"):
        fatti = np.array(salti(radice, cartella.name))
        detti[cartella.name] = {
            "peggiore": round(float(fatti.max()), 2),
            "al_fotogramma": int(fatti.argmax()) + 1,
            "medio": round(float(fatti.mean()), 3),
            "mediano": round(float(np.median(fatti)), 3),
            "tutti": [round(float(f), 2) for f in fatti],
        }
        d = detti[cartella.name]
        print(
            f"{radice.name:28} {cartella.name:10} peggiore {d['peggiore']:7.2f} per mille"
            f" (fotogramma {d['al_fotogramma']}), medio {d['medio']:.2f}"
        )
    (radice / "salti.json").write_text(json.dumps(detti, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
