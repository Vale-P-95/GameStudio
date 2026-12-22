"""Camazotz: le punte delle zanne tornano color avorio come nella tavola.

Nella base la metà bassa delle zanne è violacea. I texel scuri della zanna prendono il colore mediano dei texel avorio
più vicini della stessa zanna; le ombre leggere restano. Labbra e gengive non vengono toccate.

Uso: python 02_zanne.py camazotz.glb BC_in.png BC_out.png
"""
import sys

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

glb, fin, fout = sys.argv[1:4]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
im = np.asarray(Image.open(fin).convert("RGB")).copy()
H, W = im.shape[:2]
t3, uv = g.vertices[g.faces], g.visual.uv[g.faces]
c = t3.mean(1); ax = np.abs(c[:, 0])
# riquadro delle due zanne sotto il labbro (metri): x laterale, y altezza, z profondità
sel = (ax > .042) & (ax < .083) & (c[:, 1] > 1.565) & (c[:, 1] < 1.670) & (c[:, 2] > .366)
print("triangoli delle zanne", int(sel.sum()))
Y, X, P, D = [], [], [], []
for t, q in zip(t3[sel], uv[sel]):
    p = np.c_[q[:, 0] * W - .5, (1 - q[:, 1]) * H - .5]
    x0, y0 = np.floor(p.min(0) - 2).astype(int); x1, y1 = np.ceil(p.max(0) + 2).astype(int)
    yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
    M = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
    b = np.array([1 - b.sum(0), b[0], b[1]]); k = (b > -.12).all(0)
    Y.append(yy.ravel()[k]); X.append(xx.ravel()[k]); P.append((b.T @ t)[k]); D.append(b.min(0)[k])
Y, X, P, D = map(np.concatenate, (Y, X, P, D))
o = np.argsort(-D, kind="stable"); _, u = np.unique(Y[o].astype(np.int64) * W + X[o], return_index=True); o = o[u]
Y, X, P = Y[o], X[o], P[o]
C = im[Y, X].astype(np.float32)
avorio = (C[:, 0] > 150) & (C[:, 0] - C[:, 2] > 18) & (C[:, 1] > 125)
nuovo = C.copy()
for lato in (-1, 1):
    z = P[:, 0] * lato > 0
    s = np.nonzero(z & avorio)[0]
    _, j = cKDTree(P[s]).query(P[z], k=400, workers=-1)
    nuovo[z] = np.median(C[s][j], axis=1)
luce = C @ np.array([.3, .59, .11], np.float32); rif = nuovo @ np.array([.3, .59, .11], np.float32)
f = np.clip((rif - luce - 12) / 25, 0, 1)[:, None]
# verso il labbro la correzione sfuma
f *= np.clip((1.670 - P[:, 1]) / .008, 0, 1)[:, None]
nuovo = nuovo * np.clip(.90 + .10 * (P[:, 1:2] - 1.57) / .08, .90, 1)
im[Y, X] = np.round(C * (1 - f) + nuovo * f)
print("texel delle zanne", len(Y), "schiariti", int((f > .5).sum()))
Image.fromarray(im).save(fout, compress_level=1)
