"""PROTOTYPE - NOT FOR PRODUCTION
Correlates the pictures of `lastra.tscn -- axes`: horizon shadow against shadow map on real geometry,
with the right axes and with the three wrong ones. The right one must win everywhere."""
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "uscita", "luce")
WHAT = ["sun 0", "sun 70", "sun 160", "sun 250", "sun 20, uv 35", "sun 110, uv 200",
        "sun 200, uv 35, mirrored", "wall, sun 290, uv 100, mirrored"]


def load(name):
    image = np.asarray(Image.open(f"{OUT}/{name}.png").convert("L"), np.float32) / 255
    image = np.where(image <= 0.04045, image / 12.92, ((image + 0.055) / 1.055) ** 2.4)
    return gaussian_filter(np.minimum(image * 1.0, 1), 1.5)


rows = []
for i, what in enumerate(WHAT):
    truth = load(f"assi_{i}_vero")
    line = f"{what:34s} lit {truth.mean():.2f}"
    for signs in ("+1+1", "-1+1", "+1-1", "-1-1"):
        mine = load(f"assi_{i}_{signs}")
        line += f"  {signs} r {np.corrcoef(mine.ravel(), truth.ravel())[0, 1]:+.2f} err {np.abs(mine - truth).mean():.3f}"
    print(line)
    if i in (0, 4, 7):
        rows.append(np.hstack([load(f"assi_{i}_{s}") if s != "vero" else truth for s in ("vero", "+1+1", "-1-1")]))
Image.fromarray((np.vstack(rows) ** (1 / 2.2) * 255).astype(np.uint8)).save(f"{OUT}/assi_tavola.png")
