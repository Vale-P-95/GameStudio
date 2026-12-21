#!/usr/bin/env python3
"""Primi piani del volto dalle viste di una tavola multivista, da guardare PRIMA di generare la base 3D.

Uso:
    python face_clear_check.py viste/<id>/front.png viste/<id>/left.png viste/<id>/back.png viste/<id>/right.png \
        --out production/qa/evidence/creature-pipeline/<id>/volto_viste.jpg [--head 0.2] [--size 640]

Perché: le ciocche sottili che nella tavola pendono davanti a fronte, occhi o guance diventano nella base Hunyuan dei
nastri di geometria staccati dal viso, e la proiezione del concept li colora come la pelle che hanno davanti. Visti
dall'alto o di lato, come li inquadra la camera di gioco, sembrano un velo trasparente sul volto (basajaun e homo
salvadego, 21/12/2026). Il rimedio sta a monte: una tavola con volto e fronte liberi (guida prompt §7). Questo script
ingrandisce la testa di ogni vista e le affianca, così il controllo si fa a occhio in pochi secondi.

Per ogni vista trova la sagoma sul fondo (colore stimato dagli angoli), prende la fascia alta alta `--head` volte la
figura e la ingrandisce a `--size` px di lato. Emette osservazioni, non verdetti: altezza della testa in pixel nella
tavola (sotto 250 px il volto è piccolo e i dettagli si inventano) e quota di pixel della fascia vicini al fondo dentro
il riquadro della testa (buchi o ciocche staccate che lasciano vedere il fondo).
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw


def background_color(a):
    k = max(4, min(a.shape[:2]) // 40)
    c = np.concatenate([a[:k, :k].reshape(-1, 3), a[:k, -k:].reshape(-1, 3),
                        a[-k:, :k].reshape(-1, 3), a[-k:, -k:].reshape(-1, 3)])
    return np.median(c, axis=0)


def head_crop(path, head, thr):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    bg = background_color(a)
    fg = np.abs(a - bg).sum(-1) > thr
    ys, xs = np.nonzero(fg)
    if len(ys) == 0:
        return None, {}
    y0, y1 = ys.min(), ys.max()
    hh = max(1, int((y1 - y0) * head))
    band = fg[y0:y0 + hh]
    bx = np.nonzero(band.any(0))[0]
    x0, x1 = bx.min(), bx.max()
    side = max(hh, x1 - x0)
    cx = (x0 + x1) // 2
    box = (max(0, cx - side // 2), y0, min(a.shape[1], cx + side // 2), min(a.shape[0], y0 + side))
    sub = fg[box[1]:box[3], box[0]:box[2]]
    obs = {"testa_px": int(hh), "fondo_nel_riquadro": round(1 - float(sub.mean()), 3)}
    return Image.open(path).convert("RGB").crop(box), obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("views", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--head", type=float, default=0.2, help="frazione alta della figura da ingrandire")
    ap.add_argument("--size", type=int, default=640)
    ap.add_argument("--thr", type=int, default=40, help="distanza dal fondo per la sagoma (somma RGB)")
    a = ap.parse_args()
    tiles, missing = [], []
    for p in a.views:
        im, obs = head_crop(p, a.head, a.thr)
        name = os.path.splitext(os.path.basename(p))[0]
        if im is None:
            print(f"{name}: NON VALUTATA, nessuna sagoma trovata sul fondo")
            missing.append(name)
            continue
        print(f"{name}: {obs}" + ("  (volto piccolo nella tavola)" if obs["testa_px"] < 250 else ""))
        t = im.resize((a.size, a.size), Image.LANCZOS)
        ImageDraw.Draw(t).text((8, 8), name, fill=(255, 255, 255))
        tiles.append(t)
    if not tiles:
        print("NON VALUTATO: nessuna vista leggibile, nessuna immagine scritta")
        raise SystemExit(2)
    sheet = Image.new("RGB", (a.size * len(tiles), a.size), (30, 30, 30))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * a.size, 0))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=90)
    print("scritto", a.out)
    if missing:
        print("viste non valutate:", ", ".join(missing))
        raise SystemExit(2)


if __name__ == "__main__":
    main()
