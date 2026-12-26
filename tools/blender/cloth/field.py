"""Turns simulated cloths into the small looping fields that the shaders read.

Run: python field.py <folder with the .npz of simulate.py> <out folder>
Each field is the offset from the still cloth over width x height x time (24x24x96 for the sheet,
12x32x96 for the banner, 8 seconds), as raw half floats: across, up, out. The last 1.5 seconds are
blended into the first ones, so the loop has no seam. pack_fields.gd makes them Godot textures.
"""
import sys
from pathlib import Path

import numpy as np

LOOP, BLEND, STEP = 192, 36, 2          # frames at 24 a second: loop, crossfade, one kept every
GRIDS = {"sheet": (24, 24), "banner": (12, 32)}


def looped(moved):
    """The first LOOP frames, with what follows them blended into the beginning."""
    share = np.arange(BLEND) / BLEND
    share = (share * share * (3 - 2 * share))[:, None, None, None]
    loop = moved[:LOOP].copy()
    loop[:BLEND] = moved[LOOP:LOOP + BLEND] * (1 - share) + moved[:BLEND] * share
    return loop


def resampled(loop, wide, high):
    """The points of the simulation read on a grid of wide x high."""
    rows, columns = loop.shape[1:3]
    y, x = np.linspace(0, rows - 1, high), np.linspace(0, columns - 1, wide)
    y0, x0 = np.minimum(y.astype(int), rows - 2), np.minimum(x.astype(int), columns - 2)
    fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]

    def at(dy, dx):
        return loop[:, y0 + dy][:, :, x0 + dx]

    return (at(0, 0) * (1 - fx) + at(0, 1) * fx) * (1 - fy) + (at(1, 0) * (1 - fx) + at(1, 1) * fx) * fy


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for kind, (wide, high) in GRIDS.items():
        still = np.load(source / f"{kind}_calm.npz")["R"][-24:].mean(0)
        for wind in ("breeze", "gust"):
            data = np.load(source / f"{kind}_{wind}.npz")
            columns, rows = (int(n) for n in data["dims"][2:])
            moved = (data["R"] - still).reshape(-1, rows, columns, 3)
            field = resampled(looped(moved), wide, high)[::STEP]
            # Game axes: across, up, out of the cloth.
            field = np.stack([field[..., 0], field[..., 2], -field[..., 1], np.ones_like(field[..., 0])], -1)
            field.astype(np.float16).tofile(out / f"{kind}_{wind}.bin")
            print(kind, wind, "out of the plane", field[..., 2].min().round(2), field[..., 2].max().round(2))


if __name__ == "__main__":
    main()
