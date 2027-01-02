#!/usr/bin/env python3
"""Quanto si vedono i cambi di modello (tools/godot/harbour_levels.gd, salti=).

    python3 tools/misure/salti_livelli.py <cartella del posto>

La telecamera e' ferma e si avvicinano i confini, come se ci si allontanasse: due fotogrammi di fila
differiscono solo per il cambio di modello. Per ogni modo dice quanti punti dello schermo, su mille,
cambiano oltre SOGLIA nel fotogramma peggiore e in tutto il tratto.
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


def salti(cartella):
    """Per ogni fotogramma: per mille punti quanti cambiano oltre SOGLIA rispetto a quello prima."""
    prima = None
    fatti = []
    for ora in leggi(cartella):
        if prima is not None:
            fatti.append(1000.0 * float((np.abs(ora - prima).max(axis=2) > SOGLIA).mean()))
        prima = ora
    return fatti


def main(radice):
    radice = Path(radice)
    detti = {}
    for cartella in sorted(p for p in radice.iterdir() if p.is_dir()):
        fatti = np.array(salti(cartella))
        detti[cartella.name] = {
            "peggiore": round(float(fatti.max()), 2),
            "al_fotogramma": int(fatti.argmax()) + 1,
            "medio": round(float(fatti.mean()), 3),
            "fotogrammi_oltre_1": int((fatti > 1.0).sum()),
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
