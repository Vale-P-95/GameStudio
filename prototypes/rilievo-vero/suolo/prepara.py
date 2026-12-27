"""PROTOTYPE - NOT FOR PRODUCTION
Heights the right way up for the ground materials, and the horizon maps that go with them, in
../uscita/suolo/dati. Part of the library stores depth instead of height: the normal map tells.
Usage: python3 suolo/prepara.py [name...]"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../comune")
from orizzonte import clean, horizons  # noqa: E402

SRC = HERE + "/../materiali"
OUT = HERE + "/../uscita/suolo/dati"
NAMES = ["straw_grass", "dirt_path", "river_cobbles", "ploughed_furrows", "granite_setts"]


def agreement(q, normal):
    """> 0 when the height rises where the normal map (+Y) says it does."""
    nx, ny = normal[..., 0] * 2.0 - 1.0, normal[..., 1] * 2.0 - 1.0
    gx = np.roll(q, -1, 1) - np.roll(q, 1, 1)
    gy = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    return np.corrcoef(np.r_[-gx.ravel(), gy.ravel()], np.r_[nx.ravel(), ny.ravel()])[0, 1]


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for name in names or NAMES:
        spec = json.load(open(f"{SRC}/{name}.json"))
        q = np.asarray(Image.open(f"{SRC}/{name}_h.png").convert("L"))
        nr = Image.open(f"{SRC}/{name}_nr.png").resize((len(q), len(q)), Image.BOX)
        r = agreement(q.astype(np.float32), np.asarray(nr, np.float32) / 255.0)
        if r < 0:
            q = 255 - q
        h = clean(q)
        Image.fromarray(np.round(h * 255).astype(np.uint8)).save(f"{OUT}/{name}_h.png")
        t = horizons(h * spec["depth_m"], spec["tile_m"])
        u = np.round(np.sqrt(np.clip(t / 2.0, 0, 1)) * 255).astype(np.uint8)
        for part in (0, 1):
            Image.fromarray(np.moveaxis(u[part * 4:part * 4 + 4], 0, -1), "RGBA").save(
                f"{OUT}/{name}_or{part}.png", compress_level=4)
        print(f"{name}: agreement {r:+.2f}{'  TURNED OVER' if r < 0 else ''}, mean {h.mean():.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
