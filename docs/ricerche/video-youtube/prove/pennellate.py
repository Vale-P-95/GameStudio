"""Prova: aspetto "a pennello" sui materiali di library3d, in due modi.

Kuwahara toglie la grana del colore e lascia chiazze piatte dai bordi netti. Le sfaccettature dividono il
rilievo in tocchi allungati con la normale quasi costante. Non tocca la libreria: scrive solo la tavola.
Uso (dalla radice del repo):  python3 docs/ricerche/video-youtube/prove/pennellate.py uscita.jpg nome [nome ...]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from spigoli_dipinti import LIBRARY, lit

SIDE = 2048


def box(a, r):
    """Media su un quadrato di lato r + 1 che comincia nel punto, con i bordi ripetuti."""
    for axis in (0, 1):
        n = a.shape[axis]
        wrapped = np.concatenate([a, a.take(range(r + 1), axis)], axis)
        total = np.cumsum(wrapped, axis, np.float64)
        zero = np.zeros_like(total.take([0], axis))
        total = np.concatenate([zero, total], axis)
        a = ((total.take(range(r + 1, n + r + 1), axis) - total.take(range(n), axis)) / (r + 1)).astype(np.float32)
    return a


def kuwahara(rgb, r=6):
    lum = rgb @ np.array([0.3, 0.6, 0.1], np.float32)
    mean, sq, col = box(lum, r), box(lum * lum, r), box(rgb, r)
    var = sq - mean * mean
    shifts = [(0, 0), (r, 0), (0, r), (r, r)]
    best = np.argmin(np.stack([np.roll(var, s, (0, 1)) for s in shifts]), 0)
    cols = np.stack([np.roll(col, s, (0, 1)) for s in shifts])
    return np.take_along_axis(cols, best[None, ..., None], 0)[0]


def facets(normal, cells=(56, 28), mix=0.5, seed=5):
    """Celle di Voronoi allungate in orizzontale e ripetibili: ognuna prende la normale del suo centro."""
    rng = np.random.default_rng(seed)
    rows, cols = cells
    jitter = rng.random((rows, cols, 2), np.float32)
    y, x = np.mgrid[0:SIDE, 0:SIDE].astype(np.float32)
    warp = np.sin(x * 2 * np.pi * 23 / SIDE + 2 * np.sin(y * 2 * np.pi * 17 / SIDE))
    gy = (y + warp * 7) / SIDE * rows
    gx = (x + warp.T * 11) / SIDE * cols
    iy, ix = np.floor(gy).astype(np.int32), np.floor(gx).astype(np.int32)
    best = np.full(x.shape, 1e9, np.float32)
    cy, cx = np.zeros_like(best), np.zeros_like(best)
    ident = np.zeros(x.shape, np.int32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            j, i = (iy + dy) % rows, (ix + dx) % cols
            py = iy + dy + jitter[j, i, 0]
            px = ix + dx + jitter[j, i, 1]
            d = np.abs(gy - py) + np.abs(gx - px)
            near = d < best
            best[near], cy[near], cx[near], ident[near] = d[near], py[near], px[near], (j * cols + i)[near]
    sy = (cy / rows * SIDE).astype(np.int32) % SIDE
    sx = (cx / cols * SIDE).astype(np.int32) % SIDE
    tilt = rng.normal(0, 0.16, (rows * cols, 3)).astype(np.float32)
    tilt[:, 2] = 0
    stroke = normal[sy, sx] + tilt[ident]
    out = normal + (stroke - normal) * mix
    return out / np.linalg.norm(out, axis=2, keepdims=True)


def row(name, cell=560):
    load = lambda kind: Image.open("%s/%s_%s.webp" % (LIBRARY, name, kind)).convert("RGBA").resize((SIDE, SIDE))
    albedo = np.asarray(load("albedo_height"), np.float32)[..., :3] / 255
    normal = np.asarray(load("normal_rough"), np.float32)[..., :3] / 127.5 - 1
    soft = kuwahara(albedo)
    cut = facets(normal)
    views = [lit(albedo, normal), lit(soft, normal), lit(albedo, cut), lit(soft, cut)]
    out = Image.new("RGB", (cell * 4 + 24, cell * 2 + 32), (30, 28, 26))
    for i, img in enumerate(views):
        out.paste(img.crop((0, 0, SIDE // 4, SIDE // 4)).resize((cell, cell), Image.LANCZOS), (i * (cell + 8), 24))
        out.paste(img.resize((cell, cell), Image.LANCZOS), (i * (cell + 8), cell + 32))
    ImageDraw.Draw(out).text((6, 6), name + " | oggi | Kuwahara | sfaccettature | entrambi (sopra da vicino)", fill=(240, 230, 210))
    return out


if __name__ == "__main__":
    rows = [row(n) for n in sys.argv[2:]]
    sheet = Image.new("RGB", (rows[0].width, sum(r.height + 8 for r in rows)), (30, 28, 26))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * (r.height + 8)))
    sheet.thumbnail((1700, 6000))
    sheet.save(sys.argv[1], quality=84)
