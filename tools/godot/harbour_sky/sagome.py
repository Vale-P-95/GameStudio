"""Le sagome dell'edificio sono le stesse con ogni tempo, e si leggono?

    python3 tools/godot/harbour_sky/sagome.py CARTELLA/LUOGO [x0,y0,x1,y1]

Vuole le immagini di harbour_sky.tscn rese con le modifiche {"sagome": true}: accanto a ogni
`0000.jpg` c'e' `sagome.png`, la distanza di ogni punto senza luce. Dice due cose:

- forma: quanti punti cambiano distanza rispetto al primo tempo (deve essere zero: e' lo stesso modello);
- lettura: dove la facciata gira e diventa l'interno dell'arco, di quanto la facciata e' piu' chiara.
  Se le due parti hanno lo stesso tono lo spigolo davanti sparisce e l'occhio segue quello dietro:
  un arco tondo sembra a punta. Il riquadro, in parti dell'immagine da 0 a 1, sceglie dove guardare.

Esce con 1 se una forma cambia o se in un tempo lo stacco e' sotto la soglia.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

SIDE = 3  # punti dallo spigolo a cui si legge il chiaro
FACING = 150  # livelli su 255: oltre questo una superficie guarda da quella parte
NEAR = 8  # livelli di distanza (circa il 25%) oltre i quali non e' piu' lo stesso muro
STEP = 0.02  # stacco di chiaro (da 0 a 1) sotto il quale lo spigolo non si legge


def grey(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"), dtype=np.int16)


def box(shape: tuple, said: str) -> tuple:
    x0, y0, x1, y1 = (float(v) for v in said.split(","))
    return slice(int(y0 * shape[0]), int(y1 * shape[0])), slice(int(x0 * shape[1]), int(x1 * shape[1]))


def step(light: np.ndarray, shape: np.ndarray) -> float:
    """Di quanto la facciata (blu) e' piu' chiara dell'interno degli archi (verde) allo spigolo."""
    found = []
    for form, tone in ((shape.astype(np.int16), light), (shape.astype(np.int16).transpose(1, 0, 2), light.T)):
        one, two = form[:, : -2 * SIDE], form[:, 2 * SIDE :]
        same = np.abs(one[..., 0] - two[..., 0]) <= NEAR
        change = tone[:, : -2 * SIDE] - tone[:, 2 * SIDE :]
        for front, inner, sign in ((one, two, 1), (two, one, -1)):
            edge = same & (front[..., 2] >= FACING) & (inner[..., 2] < FACING // 2) & (inner[..., 0] > 0)
            found.append(sign * change[edge])
    found = np.concatenate(found)
    return float(found.mean()) / 255 if found.size else 0.0


def main() -> int:
    place = Path(sys.argv[1])
    where = sys.argv[2] if len(sys.argv) > 2 else "0,0,1,1"
    first, read = None, {}
    moved = False
    for shape in sorted(place.glob("*/sagome.png")):
        form = np.asarray(Image.open(shape).convert("RGB"))
        far = form[..., 0].astype(np.int16)
        first = far if first is None else first
        part = box(far.shape, where)
        changed = int((np.abs(far - first) > 1)[part].sum())
        moved |= changed > 0
        name = shape.parent.name
        read[name] = step(grey(shape.with_name("0000.jpg"))[part], form[part])
        print(f"{name:22} punti spostati {changed:6}   stacco allo spigolo {read[name]:+.3f}")
    if not read:
        print("Nessuna sagoma: rendere con le modifiche {\"sagome\": true}")
        return 1
    weak = [name for name, found in read.items() if found < STEP]
    print("Forma:", "CAMBIA" if moved else "uguale con ogni tempo", "| spigoli che non si leggono:", ", ".join(weak) or "nessun tempo")
    return int(moved or bool(weak))


if __name__ == "__main__":
    sys.exit(main())
