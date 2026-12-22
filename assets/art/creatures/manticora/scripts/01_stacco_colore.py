"""Manticora: sfuma lo stacco di colore orizzontale che la texture della base ha all'altezza degli occhi.

Non dipinge e non proietta nulla: misura la differenza di tinta tra i texel subito sopra e subito sotto la quota dello
stacco, punto per punto lungo il volto, e la distribuisce in modo graduale nei centimetri vicini. Pupille, palpebre,
rughe e sopracciglia (dettaglio fine) restano quelle della base.

Uso: python 01_stacco_colore.py manticora.glb T_Manticora_BC.png uscita.png [--z 1.522] [--raggio 0.05]
"""
import argparse

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument("glb"); ap.add_argument("tex"); ap.add_argument("out")
ap.add_argument("--z", type=float, default=1.522); ap.add_argument("--raggio", type=float, default=.05)
a = ap.parse_args()
g = max(trimesh.load(a.glb).geometry.values(), key=lambda m: len(m.faces))
im = np.asarray(Image.open(a.tex).convert("RGB")).astype(np.float32)
H, W = im.shape[:2]
tri, uv = g.vertices[g.faces], g.visual.uv[g.faces]
quota = tri[..., 1]
sel = (quota.max(1) > a.z - a.raggio - .01) & (quota.min(1) < a.z + a.raggio + .01) & (tri[..., 2].mean(1) > g.bounds[1][2] * .45)
Y, X, P = [], [], []
for t, q in zip(tri[sel], uv[sel]):                         # posizione 3D di ogni texel della fascia
    p = np.c_[q[:, 0] * W - .5, (1 - q[:, 1]) * H - .5]
    x0, y0 = np.floor(p.min(0) - 1).astype(int); x1, y1 = np.ceil(p.max(0) + 1).astype(int)
    yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
    M = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
    b = np.array([1 - b.sum(0), b[0], b[1]])
    k = (b > -.12).all(0)
    Y.append(yy.ravel()[k]); X.append(xx.ravel()[k]); P.append((b.T @ t)[k])
Y, X, P = np.concatenate(Y), np.concatenate(X), np.concatenate(P)
_, i = np.unique(Y * W + X, return_index=True)
Y, X, P = Y[i], X[i], P[i]
C = im[Y, X]; dz = P[:, 1] - a.z
su, giu = (dz > .0012) & (dz < .005), (dz < -.0012) & (dz > -.005)
S = .009


def media(m, q):
    t = cKDTree(P[m][:, [0, 2]])
    d, j = t.query(q, k=min(160, m.sum()))
    w = np.exp(-.5 * (d / S) ** 2) + 1e-9
    return (C[m][j] * w[..., None]).sum(1) / w.sum(1)[:, None]


passi = np.unique(np.round(P[:, [0, 2]] / .002), axis=0) * .002
diff = media(giu, passi) - media(su, passi)
_, j = cKDTree(passi).query(P[:, [0, 2]])
peso = np.clip(1 - np.abs(dz) / a.raggio, 0, 1); peso = peso * peso * (3 - 2 * peso)
corr = diff[j] * .5 * peso[:, None] * np.where(dz > 0, 1, -1)[:, None]
C = C + corr
filo = np.abs(dz) < .0016                                   # la riga sottile: media dei texel vicini sopra e sotto
for lato, segno in ((dz > .0016) & (dz < .004), 1), ((dz < -.0016) & (dz > -.004), -1):
    d, j = cKDTree(P[lato]).query(P[filo] + np.array([0, segno * .0024, 0]), k=6)
    m = C[lato][j].mean(1)
    k = .5 + segno * dz[filo] / .0032
    tot = m * k[:, None] if segno == 1 else tot + m * k[:, None]
C[filo] = tot
im[Y, X] = np.clip(C, 0, 255)
Image.fromarray(np.round(im).astype(np.uint8)).save(a.out)
print("texel corretti", len(Y), "stacco medio prima", np.abs(diff).mean().round(1), "su 255")
