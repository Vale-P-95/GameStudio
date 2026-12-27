# PROTOTYPE - NOT FOR PRODUCTION
"""Compares two folders of frames of the bench, or a folder with itself for the pops.

  confronta.py error <clusters> <dense>   every frame against the dense mesh
  confronta.py pops <clusters>            NNN_old.png against NNN.png: same view, detail of the frame before
  confronta.py leaks <clusters> <dense>   magenta seen where the dense mesh is solid (magenta=1 debug=1)
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

BLOCK = 8


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32)


def numbers(folder):
    return [json.loads(row) for row in (folder / "numbers.jsonl").read_text().splitlines()]


def blocks(gap):
    h, w = (side // BLOCK * BLOCK for side in gap.shape)
    return gap[:h, :w].reshape(h // BLOCK, BLOCK, w // BLOCK, BLOCK).mean((1, 3))


def line(name, a, b, extra=""):
    gap = np.abs(a - b).mean(2)
    mse = ((a - b) ** 2).mean()
    psnr = 99.0 if mse == 0 else 10 * np.log10(255**2 / mse)
    print(f"{name}  mean {gap.mean():6.3f}  psnr {psnr:5.1f}  over16 {(gap > 16).mean() * 100:5.2f}%  worst8x8 {blocks(gap).max():6.1f}  {extra}")
    return gap.mean(), blocks(gap).max()


def shrink(mask, times):
    for _ in range(times):
        mask = mask & np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1)
    return mask


what, first = sys.argv[1], pathlib.Path(sys.argv[2])
rows = numbers(first)
all_of = []
for row in rows:
    name = f"{row['frame']:03d}"
    mine = load(first / f"{name}.png")
    extra = f"{row['distance']:5.2f} m"
    if "camera" in row:
        extra += f"  tri {row['camera']['triangles']:>8} shadow {row['shadows']['triangles']:>7} lost {row['camera']['no_room']}+{row['shadows']['no_room']}"
    else:
        extra += f"  tri {row['triangles']}"
    if what == "error":
        all_of.append(line(name, mine, load(pathlib.Path(sys.argv[3]) / f"{name}.png"), extra))
    elif what == "pops":
        all_of.append(line(name, mine, load(first / f"{name}_old.png"), extra))
    else:
        truth = load(pathlib.Path(sys.argv[3]) / f"{name}.png")
        magenta = lambda image: (image[..., 0] > 100) & (image[..., 2] > 100) & (image[..., 1] < 100)
        solid = ~magenta(truth)
        tinted = (mine.max(2) - mine.min(2)) > 8
        print(name, extra, f" solid {solid.sum()}  leaks {(magenta(mine) & solid).sum()}  one pixel inside {(tinted & shrink(solid, 1)).sum()}  too much {(~magenta(mine) & ~solid).sum()}")
if all_of:
    values = np.array(all_of)
    print(f"mean of means {values[:, 0].mean():.3f}  max of means {values[:, 0].max():.3f}  worst block {values[:, 1].max():.1f}")
    if len(values) > 2:
        steps = np.abs(np.diff(values[:, 0]))
        print(f"frame to frame change of the mean: average {steps.mean():.4f}, largest {steps.max():.4f}")
