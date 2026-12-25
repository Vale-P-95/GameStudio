"""PROTOTYPE - NOT FOR PRODUCTION
Numbers behind the horizon maps: (1) hull against brute force, (2) 8 directions + 8 bit + penumbra
against a march with the true azimuth, (3) shadow through the mip levels.
Usage: python3 luce/verifica.py [name...]"""
import json
import os
import sys

import numpy as np
from scipy.ndimage import map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../comune")
from orizzonte import DIR, STEPS, clean, height_of, horizons  # noqa: E402

SOFT = 0.03


def brute(h, tile_m):
    n = len(h)
    c = tile_m / n
    out = np.zeros((8, n, n))
    for k, (a, b) in enumerate(STEPS):
        for d in range(1, n + 1):
            rise = np.roll(h, (-b * d, -a * d), (0, 1)) - h
            out[k] = np.maximum(out[k], rise / (d * c * np.hypot(a, b)))
    return out


def march(h, tile_m, azimuth):
    """True horizon tangent towards `azimuth`, half a texel at a time, bilinear."""
    n = len(h)
    c = tile_m / n
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    out = np.zeros_like(h)
    top = h.max()
    d = 1.0
    while d < n / 2 and np.any((top - h) / (d * c) > out):
        s = map_coordinates(h, [y + d * np.sin(azimuth), x + d * np.cos(azimuth)], order=1, mode="grid-wrap")
        out = np.maximum(out, (s - h) / (d * c))
        d += 0.5 if d < 40 else 1.0
    return out


def sun(t, elevation, soft=SOFT):
    d = (np.sin(elevation) - t * np.cos(elevation)) / np.sqrt(1 + t * t)
    x = np.clip((d + soft) / (2 * soft), 0, 1)
    return x * x * (3 - 2 * x)


def lookup(t8, azimuth):
    a = azimuth / (np.pi / 4) % 8
    k = int(a)
    return t8[k] * (1 - a + k) + t8[(k + 1) % 8] * (a - k)


def pool(x, f):
    return x.reshape(x.shape[0] // f, f, -1, f).mean((1, 3))


names = sys.argv[1:] or ["cliff_sandstone", "drystone_wall", "river_cobbles", "mossy_flagstones"]
azimuths = np.radians([10, 67.5, 160, 235, 337])
elevations = np.radians([15, 30, 45])
for name in names:
    data = json.load(open(f"{DIR}/{name}.json"))
    q = height_of(name)[0]
    full = clean(q).astype(np.float64) * data["depth_m"]
    part = full[::8, ::8]
    gap = np.abs(horizons(part, data["tile_m"]) - brute(part, data["tile_m"])).max()
    print(f"{name}: hull - brute force, largest gap of the tangent {gap:.1e}")
    h = pool(full, 2).astype(np.float32)
    t8 = np.round(np.sqrt(np.clip(horizons(h, data["tile_m"]) / 2, 0, 1)) * 255) / 255
    true_t = [march(h, data["tile_m"], a) for a in azimuths]
    for e in elevations:
        truth = [sun(t, e) for t in true_t]
        mine = [sun(lookup(2 * t8 ** 2, a), e) for a in azimuths]
        line = f"  sun {np.degrees(e):2.0f}: shade {1 - np.mean(truth):.3f}  mean error {np.mean(np.abs(np.array(mine) - truth)):.4f}"
        for lod in (1, 3, 5, 7):
            f = 2 ** lod
            # The shader reads mips of u = sqrt(t/2) averaged by the engine.
            mip = [2 * pool(c, f) ** 2 for c in t8]
            want = np.array([pool(v, f) for v in truth])
            errs = []
            for s in (0.03, SOFT + 0.1625 * min(lod, 8) * np.sqrt(np.mean(mip, 0))):
                got = np.array([sun(lookup(mip, a), e, s) for a in azimuths])
                errs.append(f"{np.mean(np.abs(got - want)):.2f}({np.mean(got) - np.mean(want):+.2f})")
            line += f" | mip{lod} {errs[0]} > {errs[1]}"
        print(line, flush=True)
