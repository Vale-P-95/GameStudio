"""PROTOTYPE - NOT FOR PRODUCTION
Horizon maps of the relief: for every texel, how high the relief rises in 8 directions.
Reads ../materiali/<name>_h.png + <name>.json, writes <name>_or0.png (k 0..3) and _or1.png (k 4..7),
linear RGBA. Part of the library stores DEPTH instead of height (joints white): the normal map tells,
and those are turned over here. Direction k = k*45 degrees in image space (u right, v down); value = sqrt(t / 2) with
t = tangent of the horizon, metres over metres, at full depth.
Usage: python3 orizzonte.py [name...]   (no name: every material)
       from orizzonte import clean, horizons   (numpy arrays, for tests)"""
import json
import os
import sys
import time

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "materiali")
STEPS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))


def clean(q, slack=1.0, rounds=24):
    """Removes the 8 bit stairs of `q` (0..255): the smoothest surface within `slack` levels."""
    q = q.astype(np.float32)
    h = q.copy()
    for _ in range(rounds):
        h = np.clip(gaussian_filter(h, 1.2, mode="wrap"), q - slack, q + slack)
    return h / 255.0


@njit(parallel=True, cache=True)
def _sweep(h, a, b, step):
    """Upper convex hull along the periodic lines with step (a, b): O(1) amortised per texel."""
    n = h.shape[0]
    out = np.zeros_like(h)
    for start in prange(n):
        line = np.int64(start)
        xs = np.empty(2 * n, np.int64)
        hs = np.empty(2 * n, np.float32)
        top = 0
        for i in range(2 * n - 1, -1, -1):
            x = (a * i) % n if a != 0 else line
            y = (b * i + (line if a != 0 else 0)) % n
            v = h[y, x]
            while top >= 2 and (hs[top - 2] - v) * (xs[top - 1] - i) >= (hs[top - 1] - v) * (xs[top - 2] - i):
                top -= 1
            if i < n and top > 0:
                out[y, x] = max(0.0, (hs[top - 1] - v) / (step * (xs[top - 1] - i)))
            xs[top] = i
            hs[top] = v
            top += 1
    return out


def horizons(metres, tile_m):
    """Tangents (8, n, n) of a square periodic height map in metres."""
    n = metres.shape[0]
    metres = np.ascontiguousarray(metres.astype(np.float32))
    return np.stack([_sweep(metres, a, b, tile_m / n * float(np.hypot(a, b))) for a, b in STEPS])


def height_of(name):
    """8 bit height (255 = towards the viewer) and whether the file held depth instead."""
    q = np.asarray(Image.open(f"{DIR}/{name}_h.png").convert("L"))
    normal = Image.open(f"{DIR}/{name}_nr.png").resize(q.shape[::-1], Image.BOX)
    red = np.asarray(normal.getchannel(0), np.float32) - 127.5
    green = np.asarray(normal.getchannel(1), np.float32) - 127.5
    h = q.astype(np.float32)
    agree = -np.sum((np.roll(h, -1, 1) - np.roll(h, 1, 1)) * red) + np.sum((np.roll(h, -1, 0) - np.roll(h, 1, 0)) * green)
    return (255 - q, True) if agree < 0 else (q, False)


def main(names):
    for name in names or [f[:-6] for f in sorted(os.listdir(DIR)) if f.endswith("_h.png")]:
        start = time.time()
        data = json.load(open(f"{DIR}/{name}.json"))
        q, turned = height_of(name)
        t = horizons(clean(q) * data["depth_m"], data["tile_m"])
        u = np.round(np.sqrt(np.clip(t / 2.0, 0, 1)) * 255).astype(np.uint8)
        for part in (0, 1):
            Image.fromarray(np.moveaxis(u[part * 4:part * 4 + 4], 0, -1), "RGBA").save(
                f"{DIR}/{name}_or{part}.png", compress_level=4)
        print(f"{name}: sky {np.mean(1 / (1 + t * t)):.3f}, over 2: {np.mean(t > 2):.4f}, "
              f"median tangent {np.median(t):.2f}, {time.time() - start:.1f} s{'  <- _h.png holds depth, turned over' if turned else ''}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
