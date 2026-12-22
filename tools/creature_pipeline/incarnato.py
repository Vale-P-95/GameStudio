"""Pelle del volto continua: via ombre dipinte, aloni attorno alle sopracciglia, chiazze alle tempie e occhiaie grigie.

Uso: python incarnato.py modello.glb BC.png volto.json uscita.png   (dopo `attaccatura.py`, stesso volto.json)
In più nel volto.json: "tratti": [[x, y, rx, ry, tipo], ...] con tipo "scuro" (sopracciglia, narici), "ciglia" o
"labbra", e "ciocche": altezza sopra la quale si puliscono anche i capelli (sopra le orecchie).

Il colore di fondo della pelle si stima dai texel buoni con una media larga nello spazio 3D, che conserva rossore e sfumature
ampie. Sulla pelle resta solo quel fondo con una grana leggera; dentro i tratti resta il disegno della base, dosato da quanto è
più scuro (o più rosso) del fondo, quindi senza bordo di maschera.
"""
import json
import os
import sys

import cv2
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texel import Texel; from attaccatura import ramp, skin_mask

SIGMA = .010


def field(p, lab, good, where):
    """Media gaussiana larga dei texel buoni, raccolti in celle di 2,5 mm."""
    q, inv = np.unique((p[good] / .0025).round().astype(int), axis=0, return_inverse=True)
    n = np.bincount(inv.ravel())
    centre = np.stack([np.bincount(inv.ravel(), p[good][:, k]) / n for k in range(3)], 1)
    value = np.stack([np.bincount(inv.ravel(), lab[good][:, k]) / n for k in range(3)], 1)
    keep = n > 6
    d, j = cKDTree(centre[keep]).query(where, 220, workers=4)
    w = np.exp(-(d / SIGMA) ** 2 / 2) + 1e-5 / (d + .002)
    return (value[keep][j] * w[..., None]).sum(1) / w.sum(1)[:, None]


def main():
    img = cv2.imread(sys.argv[2]).astype(np.float32)
    with open(sys.argv[3]) as fh:
        cfg = json.load(fh)
    t = Texel(sys.argv[1], img.shape[0])
    mask, depth = skin_mask(t, img, cfg)
    fx, fy, rx, ry = cfg["volto"]
    I = np.nonzero((t.P[:, 1] > cfg["sotto"] - .02) & (t.P[:, 1] < fy + 3 * ry) & (mask > .02))[0]
    p, k = t.P[I].astype(np.float64), mask[I]
    lab = cv2.cvtColor(img[t.yy[I], t.xx[I]][None] / 255, cv2.COLOR_BGR2LAB)[0].astype(np.float64)
    front = p[:, 2] > depth - .02
    inside = np.zeros((len(I), len(cfg["tratti"])))
    for n, (x, y, a, b, _) in enumerate(cfg["tratti"]):
        inside[:, n] = ramp(np.hypot((p[:, 0] - x) / a, (p[:, 1] - y) / b), 1.25, .9) * front
    good = (k > .98) & (inside.max(1) < .01) & (lab[:, 0] > 50)
    oval = np.hypot((p[:, 0] - fx) / rx, (p[:, 1] - fy) / ry) < 1.1
    # due passate: la prima trova il fondo, la seconda lascia fuori le chiazze che se ne staccano
    core = good & oval & front
    ref = np.median(lab[core], 0)
    good &= (lab[:, 0] > ref[0] - 5) & (lab[:, 0] < ref[0] + 14) & (lab[:, 1] > ref[1] - 5) & (lab[:, 2] > ref[2] - 6)
    base = field(p, lab, good, p)
    good &= np.linalg.norm(lab - base, axis=1) < 5
    base = field(p, lab, good, p)
    keep = np.zeros(len(I))
    for n, row in enumerate(cfg["tratti"]):
        if row[4] == "labbra":
            s = np.maximum(ramp(lab[:, 1] - base[:, 1], 3, 9), ramp(base[:, 0] - lab[:, 0], 8, 20))
        else:
            s = ramp(base[:, 0] - lab[:, 0], *((26, 44) if row[4] == "ciglia" else (14, 34)))
        keep = np.maximum(keep, inside[:, n] * s)
    grain = np.random.default_rng(0).normal(0, .7, len(I))
    base[:, 0] += grain
    w = (k * (1 - keep))[:, None]
    out = lab * (1 - w) + base * w
    print("pelle", int((k > .5).sum()), "texel buoni", int(good.sum()), "cambio medio dE",
          round(float(np.linalg.norm(out - lab, axis=1)[k > .5].mean()), 2))
    img[t.yy[I], t.xx[I]] = cv2.cvtColor(out.astype(np.float32)[None], cv2.COLOR_LAB2BGR)[0] * 255
    # resti di pelle sulle ciocche che incorniciano il viso: tono medio delle ciocche vicine
    H = np.nonzero((mask <= .02) & (t.P[:, 1] > cfg["ciocche"]) & (t.P[:, 2] > depth - .06)
                   & (np.hypot((t.P[:, 0] - fx) / rx, (t.P[:, 1] - fy) / ry) < 2.3))[0]
    p = t.P[H].astype(np.float64)
    lab = cv2.cvtColor(img[t.yy[H], t.xx[H]][None] / 255, cv2.COLOR_BGR2LAB)[0].astype(np.float64)
    ref = np.median(lab, 0)
    green = lab[:, 2] - 2.2 * lab[:, 1] > 6
    base = field(p, lab, ~green & (lab[:, 0] < ref[0] + 6) & (lab[:, 1] < ref[1] + 3), p)
    bad = np.maximum(ramp(lab[:, 0] - base[:, 0], 5, 11), ramp(lab[:, 1] - base[:, 1], 3, 6)) * ~green
    out = lab + (base - lab) * bad[:, None]
    print("ciocche ripulite", int((bad > .5).sum()))
    img[t.yy[H], t.xx[H]] = cv2.cvtColor(out.astype(np.float32)[None], cv2.COLOR_LAB2BGR)[0] * 255
    cv2.imwrite(sys.argv[4], t.riempi(img).clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    main()
