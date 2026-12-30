#!/usr/bin/env python3
"""Misura luce e colori di una o piu' immagini, per confrontare tavola e gioco.

Uso: python3 tools/art/misura_luce.py tavola.png gioco.png [--taglio x0,y0,x1,y1]
Il taglio e' in frazioni (0-1) e vale per tutte le immagini. Le immagini vanno
confrontate solo con la stessa inquadratura. Lo script misura, non giudica.
"""
import argparse

import numpy as np
from PIL import Image


def misura(percorso, taglio):
    im = Image.open(percorso).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = taglio
    im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).resize((320, 180))
    a = np.asarray(im, float) / 255
    luce = a @ [0.2126, 0.7152, 0.0722]
    massimo, minimo = a.max(2), a.min(2)
    saturazione = np.where(massimo > 0, (massimo - minimo) / np.maximum(massimo, 1e-6), 0)
    ridotta = im.quantize(7, method=0)
    tinte = ridotta.getpalette()
    colori = sorted(ridotta.getcolors(), reverse=True)
    p5, p95 = np.percentile(luce, [5, 95])
    print(percorso)
    print(f"  luminosita' mediana {np.median(luce):.2f}, ombre (p5) {p5:.2f}, luci (p95) {p95:.2f}")
    print(f"  neri chiusi {(luce < 0.05).mean():.1%}, bianchi bruciati {(luce > 0.95).mean():.1%}")
    print(f"  saturazione media {saturazione.mean():.2f}")
    print("  colori " + ", ".join(
        "#%02X%02X%02X %d%%" % (*tinte[i * 3:i * 3 + 3], n / 576) for n, i in colori))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("immagini", nargs="+")
    p.add_argument("--taglio", default="0,0,1,1")
    args = p.parse_args()
    for immagine in args.immagini:
        misura(immagine, [float(v) for v in args.taglio.split(",")])
