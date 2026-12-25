"""PROTOTYPE - NOT FOR PRODUCTION
Turns ../materiali into the maps of the pixel march, in ../uscita/pixel/mappe (not in git):
  <name>_hc.bin     1024, RG half float with mips: R height stretched to 0..1, G sqrt(cone / CONE_MAX)
  <name>_or0/1.png  512, horizon tangents in the encoding of luce/relief_light.gdshaderinc
  <name>.json       tile_m, depth_m of the stretched height, whether the source was upside down
  atlas_*           four strips, to test the march inside a rectangle of an atlas
The normal map and the colour say where the stones are; the height of several materials says the
opposite, so the sign is measured against the normal map and turned over when it disagrees.
Usage: python3 prepara_mappe.py [name...]"""
import json
import os
import sys

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "materiali")
OUT = os.path.join(HERE, "..", "uscita", "pixel", "mappe")
CONE_MAX = 0.25  # tiles per unit of height; wider cones gain nothing at our depths
NAMES = ["drystone_wall", "mortared_fieldstone", "terracotta_tiles", "thatch_layered", "conifer_bark", "granite_setts"]


def load(name):
    h = np.asarray(Image.open(f"{SRC}/{name}_h.png").convert("L"), np.float32) / 255
    n = np.asarray(Image.open(f"{SRC}/{name}_nr.png").resize(h.shape[::-1], Image.BOX), np.float32) / 127.5 - 1
    dx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
    dy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    nz = np.maximum(n[..., 2], 0.05)
    agree = float(np.mean(dx * -n[..., 0] / nz + dy * n[..., 1] / nz))
    if agree < 0:
        h = 1 - h
    lo, hi = np.percentile(h, [0.2, 99.8])
    h = clean(h)
    m = json.load(open(f"{SRC}/{name}.json"))
    out = {"tile_m": m["tile_m"], "depth_m": round(m["depth_m"] * float(hi - lo), 4), "flipped": agree < 0}
    return np.clip((h - lo) / (hi - lo), 0, 1), out


@njit(parallel=True, cache=True)
def cones(h, cap):
    n = h.shape[0]
    out = np.empty((n, n), np.float32)
    for y in prange(n):
        for x in range(n):
            h0 = h[y, x]
            best = cap
            r = 1
            while r / n < best * (1 - h0):
                for k in range(-r, r + 1):
                    for dx, dy in ((k, -r), (k, r), (-r, k), (r, k)):
                        d = h[(y + dy) % n, (x + dx) % n] - h0
                        if d > 0:
                            c = np.sqrt(dx * dx + dy * dy) / n / d
                            if c < best:
                                best = c
                r += 1
            out[y, x] = best
    return out


@njit(parallel=True, cache=True)
def horizon(h, scale):
    n = h.shape[0]
    out = np.zeros((n, n, 8), np.float32)
    for y in prange(n):
        for k in range(8):
            a = k * np.pi / 4
            cx, cy = np.cos(a), np.sin(a)
            for x in range(n):
                best, r = 0.0, 1.0
                while r < n / 2:
                    # nothing further can rise above the horizon found so far
                    if (1 - h[y, x]) * scale / (r / n) <= best:
                        break
                    fx, fy = x + cx * r, y + cy * r
                    ix, iy = int(np.floor(fx)), int(np.floor(fy))
                    u, v = fx - ix, fy - iy
                    s = (h[iy % n, ix % n] * (1 - u) + h[iy % n, (ix + 1) % n] * u) * (1 - v) + (
                        h[(iy + 1) % n, ix % n] * (1 - u) + h[(iy + 1) % n, (ix + 1) % n] * u) * v
                    best = max(best, (s - h[y, x]) * scale / (r / n))
                    r += 1.0
                out[y, x, k] = best
    return out


def clean(h, slack=0.5 / 255, rounds=20):
    """Removes the stairs of 8 bits: the smoothest surface within half a level."""
    q = h.copy()
    for _ in range(rounds):
        h = np.clip(gaussian_filter(h, 1.2, mode="wrap"), q - slack, q + slack)
    return h


def mips(h, c):
    out = bytearray()
    while True:
        rg = np.stack([h, np.sqrt(np.minimum(c / CONE_MAX, 1))], -1)
        out += rg.astype(np.float16).tobytes()
        if h.shape[0] == 1:
            return bytes(out)
        a, b = h.shape[0] // 2, h.shape[1] // 2
        h = h.reshape(a, 2, b, 2).mean((1, 3))
        c = c.reshape(a, 2, b, 2).min((1, 3))


def horizon_images(h, meta):
    small = h.reshape(512, 2, 512, 2).mean((1, 3))
    t = horizon(small, meta["depth_m"] / meta["tile_m"])
    v = np.round(np.sqrt(np.clip(t / 2, 0, 1)) * 255).astype(np.uint8)
    return v[..., :4], v[..., 4:]


def atlas(done):
    """2048 wide, strips of 512: the whole width repeats, the height does not."""
    col = np.zeros((2048, 2048, 3), np.uint8)
    nr = np.zeros((2048, 2048, 4), np.uint8)
    h = np.zeros((2048, 2048), np.float32)
    ors = [np.zeros((1024, 1024, 4), np.uint8) for _ in range(2)]
    for i, name in enumerate(["mortared_fieldstone", "drystone_wall", "conifer_bark", "granite_setts"]):
        s = slice(i * 512, i * 512 + 512)
        half = slice(i * 256, i * 256 + 256)
        col[s] = np.tile(np.asarray(Image.open(f"{SRC}/{name}_col.png").convert("RGB").resize((512, 512), Image.BOX)), (1, 4, 1))
        nr[s] = np.tile(np.asarray(Image.open(f"{SRC}/{name}_nr.png").resize((512, 512), Image.BOX)), (1, 4, 1))
        h[s] = np.tile(done[name][0].reshape(512, 2, 512, 2).mean((1, 3)), (1, 4))
        for o in range(2):
            ors[o][half] = np.tile(np.asarray(Image.fromarray(done[name][2][o]).resize((256, 256), Image.BOX)), (1, 4, 1))
    Image.fromarray(col).save(f"{OUT}/atlas_col.png", compress_level=1)
    Image.fromarray(nr).save(f"{OUT}/atlas_nr.png", compress_level=1)
    for o in range(2):
        Image.fromarray(ors[o]).save(f"{OUT}/atlas_or{o}.png", compress_level=1)
    open(f"{OUT}/atlas_hc.bin", "wb").write(mips(h, np.zeros_like(h)))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    done = {}
    for name in sys.argv[1:] or NAMES:
        h, meta = load(name)
        c = cones(h, CONE_MAX)
        # Ban 2024: the bilinear filter needs the narrowest cone of the 3x3 neighbours
        c = np.min([np.roll(c, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
        open(f"{OUT}/{name}_hc.bin", "wb").write(mips(h, c))
        ors = horizon_images(h, meta)
        for o in range(2):
            Image.fromarray(ors[o]).save(f"{OUT}/{name}_or{o}.png", compress_level=1)
        json.dump(meta, open(f"{OUT}/{name}.json", "w"))
        done[name] = (h, meta, ors)
        print(name, meta, "cone median %.4f" % np.median(c), flush=True)
    if len(done) == len(NAMES):
        atlas(done)
