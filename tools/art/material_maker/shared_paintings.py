"""Turns the raw Muse paintings of the shared materials into seamless ones (painted/surface_*_muse.png).

A minimum-error cut joins the edges (grade.seam), after taking out any slow tone drift; rope,
planks and city wall are first cropped to whole courses. The city wall is then laid again from
the painted blocks, 16 courses on 4096 px, so it is periodic by construction.

Usage: python -I tools/art/material_maker/shared_paintings.py <folder with the raw <name>.png>
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade  # noqa: E402

PAINTED = os.path.join(HERE, "..", "..", "..", "assets", "art", "environments", "materials", "painted")
NAMES = ["wood_salt", "rope", "leather", "iron_worn", "bronze", "paint_peeled", "canvas_patched",
         "rock_sea", "rock_mountain", "rock_sandstone", "ice_glacier", "bone", "rush_weave"]


def courses(a):
    """Crops to whole courses: the two cut rows sit on the darkest joints."""
    lum = a.mean(axis=(1, 2))
    h, edge = len(lum), len(lum) // 5
    top = int(np.argmin(lum[:edge]))
    bottom = h - edge + int(np.argmin(lum[h - edge:]))
    return np.array(Image.fromarray(a[top:bottom]).resize((h, h), Image.LANCZOS))


def seamless(a, name):
    if name in ("rope", "wood_salt"):
        a = courses(a)
    f = a.astype(np.float32)
    if name in ("bronze", "leather", "ice_glacier"):
        small = Image.fromarray(a).resize((8, 8), Image.BOX).resize(a.shape[1::-1], Image.BICUBIC)
        low = np.array(small).astype(np.float32)
        f = np.clip(f * (f.mean(axis=(0, 1)) / np.maximum(low, 1.0)), 0, 255)
    return np.clip(grade.seam(f) + 0.5, 0, 255).astype(np.uint8)


def joints(profile, step):
    """Dark local minima of a brightness profile, at least `step` apart."""
    limit, found = np.percentile(profile, 50) * 0.82, []
    for i in np.argsort(profile):
        if profile[i] > limit:
            break
        if all(abs(i - j) >= step for j in found):
            found.append(int(i))
    return sorted(found)


def masonry(a, size=4096, count=16, seed=7):
    """A periodic wall from the blocks of one painting of ashlar."""
    lum = a.mean(axis=2)
    rows = joints(np.percentile(lum, 70, axis=1), 150)
    blocks = []
    for top, bottom in zip(rows, rows[1:]):
        cols = joints(np.percentile(lum[top + 15:bottom - 15], 70, axis=0), 180)
        blocks += [Image.fromarray(a[top:bottom, x:y]) for x, y in zip(cols, cols[1:]) if 230 <= y - x <= 560]
    rng = np.random.default_rng(seed)
    height = size // count
    out = np.zeros((size, size, 3), np.uint8)
    deck = list(rng.permutation(len(blocks)))
    for course in range(count):
        widths, picks = [], []
        while sum(widths) < size - 160:
            deck = deck or list(rng.permutation(len(blocks)))
            block = blocks[deck.pop()]
            picks.append(block)
            widths.append(block.width * height / block.height)
        widths = np.array(widths) * (size / sum(widths))
        edges = np.round(np.concatenate([[0], np.cumsum(widths)])).astype(int)
        row = np.concatenate([np.array(b.resize((edges[i + 1] - edges[i], height), Image.LANCZOS))
                              for i, b in enumerate(picks)], axis=1)
        shift = (course % 2) * int(widths[0] // 2) + int(rng.integers(0, 60))
        out[course * height:(course + 1) * height] = np.roll(row, shift, axis=1)
    return out


def main(raw):
    for name in NAMES + ["stone_city"]:
        a = np.array(Image.open(os.path.join(raw, name + ".png")).convert("RGB"))
        out = masonry(a) if name == "stone_city" else seamless(a, name)
        Image.fromarray(out).save(os.path.join(PAINTED, "surface_%s_muse.png" % name))
        print(name)


if __name__ == "__main__":
    main(sys.argv[1])
