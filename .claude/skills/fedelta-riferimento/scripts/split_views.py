#!/usr/bin/env python3
"""Ritaglia una tavola multivista Higgsfield in viste separate, pronte per l'image-to-3D e per la proiezione.

Uso:
    python split_views.py tavola.png --out cartella --names front,left,back,right [--margin 0.04] [--size 2048]

La tavola deve avere le figure affiancate da sinistra a destra su fondo uniforme (grigio o crema), separate da spazio
vuoto. Lo script stima il colore del fondo dagli angoli, trova le colonne vuote che separano le figure e per ogni figura
scrive:
  - <nome>.png      : RGB, figura centrata in un quadrato sul colore del fondo, bordo `margin` per lato (per Higgsfield)
  - <nome>_rgba.png : stessa inquadratura, alfa = sagoma (per project_reference.py)
  - views.json      : ordine, riquadro nella tavola, margine, rapporto larghezza/altezza della sagoma

Emette osservazioni (quante figure, proporzioni), non verdetti: se le figure trovate non sono quante i nomi, si ferma.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image


def background_color(a):
    h, w, _ = a.shape
    k = max(4, min(h, w) // 40)
    corners = np.concatenate([a[:k, :k].reshape(-1, 3), a[:k, -k:].reshape(-1, 3),
                              a[-k:, :k].reshape(-1, 3), a[-k:, -k:].reshape(-1, 3)])
    return np.median(corners, axis=0)


def foreground_mask(a, bg, thr):
    d = np.sqrt(((a.astype(np.int32) - bg.astype(np.int32)) ** 2).sum(axis=2))
    return d > thr


def segments(profile, min_gap, min_width):
    on = profile > 0
    segs, start, gap = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            gap = 0
            end = i
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                segs.append((start, end + 1))
                start, gap = None, 0
    if start is not None:
        segs.append((start, end + 1))
    return [s for s in segs if s[1] - s[0] >= min_width]


def dilate(m, n):
    for _ in range(n):
        p = np.pad(m, 1)
        out = np.zeros_like(m)
        for dy in range(3):
            for dx in range(3):
                out |= p[dy:dy + m.shape[0], dx:dx + m.shape[1]]
        m = out
    return m


def fill_holes(m, close_px):
    """Figura = tutto ciò che non è fondo collegato al bordo: le zone interne color fondo restano figura.
    Prima chiude i varchi stretti nel contorno (dilatazione di close_px), poi riporta il bordo alla misura vera."""
    from PIL import ImageDraw
    grown = dilate(m, close_px)
    im = Image.fromarray(np.where(grown, 0, 255).astype(np.uint8)).copy()
    w, h = im.size
    for seed in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if im.getpixel(seed) == 255:
            ImageDraw.floodfill(im, seed, 128, thresh=0)
    inside = np.asarray(im) != 128
    # riporta il bordo esterno alla misura vera: toglie la fascia aggiunta dalla dilatazione
    return inside & ~dilate(~inside, close_px)


def clean_mask(m):
    """Toglie il rumore isolato (granelli di compressione) con un'apertura 3x3 fatta a mano."""
    p = np.pad(m, 1)
    er = np.ones_like(m)
    for dy in range(3):
        for dx in range(3):
            er &= p[dy:dy + m.shape[0], dx:dx + m.shape[1]]
    p = np.pad(er, 1)
    di = np.zeros_like(m)
    for dy in range(3):
        for dx in range(3):
            di |= p[dy:dy + m.shape[0], dx:dx + m.shape[1]]
    return di


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tavola")
    ap.add_argument("--out", required=True)
    ap.add_argument("--names", default="front,left,back,right",
                    help="nomi delle figure da sinistra a destra: front, back, left, right, three_quarter")
    ap.add_argument("--margin", type=float, default=0.04, help="bordo vuoto per lato, frazione del lato del quadrato")
    ap.add_argument("--size", type=int, default=2048, help="lato del quadrato in uscita")
    ap.add_argument("--thr", type=float, default=28.0, help="distanza RGB dal fondo oltre cui un pixel è figura")
    ap.add_argument("--close", type=int, default=6, help="pixel di chiusura dei varchi nel contorno della sagoma")
    ap.add_argument("--erode", type=int, default=5,
                    help="pixel di cui stringere l'alfa (in uscita): il bordo antialias della figura porta il grigio del "
                         "fondo, che proiettato fa puntini chiari sui ciuffi di pelo. 0 = sagoma intera")
    ap.add_argument("--min-gap", type=float, default=0.01, help="spazio vuoto minimo tra figure, frazione della larghezza")
    a = ap.parse_args()

    names = [n.strip() for n in a.names.split(",") if n.strip()]
    img = Image.open(a.tavola).convert("RGB")
    arr = np.asarray(img)
    h, w, _ = arr.shape
    bg = background_color(arr)
    mask = fill_holes(clean_mask(foreground_mask(arr, bg, a.thr)), a.close)
    cols = segments(mask.sum(axis=0), max(2, int(w * a.min_gap)), max(4, w // 50))
    print(f"fondo RGB {bg.round().astype(int).tolist()}, figure trovate {len(cols)}, nomi {len(names)}")
    if len(cols) != len(names):
        print("Il numero di figure non coincide con i nomi: controlla la tavola o --thr/--min-gap.", file=sys.stderr)
        sys.exit(2)

    os.makedirs(a.out, exist_ok=True)
    info = {"source": os.path.abspath(a.tavola), "background_rgb": bg.round().astype(int).tolist(),
            "margin": a.margin, "size": a.size, "views": []}
    fill = tuple(int(c) for c in bg)
    for name, (x0, x1) in zip(names, cols):
        sub = mask[:, x0:x1]
        rows = np.where(sub.any(axis=1))[0]
        y0, y1 = int(rows[0]), int(rows[-1]) + 1
        cw, chh = x1 - x0, y1 - y0
        side = max(cw, chh) / (1 - 2 * a.margin)
        crop_rgb = img.crop((x0, y0, x1, y1))
        crop_a = Image.fromarray((sub[y0:y1] * 255).astype(np.uint8))
        sq = int(round(side))
        canvas = Image.new("RGB", (sq, sq), fill)
        alpha = Image.new("L", (sq, sq), 0)
        ox, oy = (sq - cw) // 2, (sq - chh) // 2
        canvas.paste(crop_rgb, (ox, oy))
        alpha.paste(crop_a, (ox, oy))
        canvas = canvas.resize((a.size, a.size), Image.LANCZOS)
        alpha = alpha.resize((a.size, a.size), Image.LANCZOS)
        canvas.save(os.path.join(a.out, f"{name}.png"))
        if a.erode > 0:
            from PIL import ImageFilter
            alpha = alpha.filter(ImageFilter.MinFilter(2 * a.erode + 1))
        rgba = canvas.copy()
        rgba.putalpha(alpha)
        rgba.save(os.path.join(a.out, f"{name}_rgba.png"))
        ratio = cw / chh
        info["views"].append({"name": name, "box": [int(x0), y0, int(x1), y1], "aspect_w_h": round(ratio, 4)})
        print(f"{name:14s} riquadro {x0},{y0}-{x1},{y1}  sagoma {cw}x{chh}  larghezza/altezza {ratio:.3f}")
    heights = [v["box"][3] - v["box"][1] for v in info["views"]]
    spread = (max(heights) - min(heights)) / max(heights)
    info["height_spread"] = round(spread, 4)
    print(f"differenza di altezza tra le figure: {spread * 100:.1f}% (le viste ortografiche dovrebbero avere la stessa altezza)")
    with open(os.path.join(a.out, "views.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)


if __name__ == "__main__":
    main()
