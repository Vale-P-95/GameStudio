"""Manticora: narice e sopracciglio destro prendono il colore dal lato sinistro del volto, che nella base è pulito.

Per ogni texel nelle due zone si legge il colore cotto nel punto specchiato e si sfuma il bordo su pochi millimetri.

Uso: python 04_narice.py manticora.glb BC_in.png BC_out.png
"""
import sys

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

ZONE = ((-.052, 1.348, .030, 88), (-.030, 1.546, .017, 0))      # x, y (altezza), raggio in metri, luce minima della sorgente
glb, fin, fout = sys.argv[1:4]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
im = np.asarray(Image.open(fin).convert("RGB")).copy()
H, W = im.shape[:2]
t3, uv = g.vertices[g.faces], g.visual.uv[g.faces]
c = t3.mean(1)
sel = (np.abs(c[:, 0]) < .12) & (c[:, 1] > 1.28) & (c[:, 1] < 1.60) & (c[:, 2] > g.bounds[1][2] - .30)
Y, X, P, N, D = [], [], [], [], []
for t, q, nn in zip(t3[sel], uv[sel], g.face_normals[sel]):
    p = np.c_[q[:, 0] * W - .5, (1 - q[:, 1]) * H - .5]
    x0, y0 = np.floor(p.min(0) - 2).astype(int); x1, y1 = np.ceil(p.max(0) + 2).astype(int)
    yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
    M = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
    b = np.array([1 - b.sum(0), b[0], b[1]]); k = (b > -.15).all(0)
    Y.append(yy.ravel()[k]); X.append(xx.ravel()[k]); P.append((b.T @ t)[k]); N.append(np.repeat(nn[None], k.sum(), 0)); D.append(b.min(0)[k])
Y, X, P, N, D = map(np.concatenate, (Y, X, P, N, D))
# nella narice due superfici condividono gli stessi texel: vince quella più avanti, che è la pelle in vista
vista = (N[:, 2] > .1) & (N[:, 1] > -.35)
o = np.argsort(-np.where(vista & (D > -.03), 10 + P[:, 2], D), kind="stable"); _, u = np.unique(Y[o].astype(np.int64) * W + X[o], return_index=True); o = o[u]
Y, X, P, N = Y[o], X[o], P[o], N[o]
luce = im[Y, X] @ np.array([.3, .59, .11])
S = np.array([-1, 1, 1])
for x, y, rag, minimo in ZONE:
    # la soglia di luce evita che l'interno scuro della narice finisca sul dorso
    sorg = (P[:, 0] > 0) & (luce > minimo) & (N[:, 2] > 0)
    tree = cKDTree(np.c_[P[sorg], N[sorg] * .03]); C0 = im[Y[sorg], X[sorg]].astype(np.float32)
    r = np.hypot(P[:, 0] - x, P[:, 1] - y)
    q = np.nonzero((r < rag) & (N[:, 2] > .1) & (N[:, 1] > -.35))[0]
    d, j = tree.query(np.c_[P[q] * S, N[q] * S * .03], k=80, workers=-1)
    nuovo = np.median(C0[j], axis=1)
    f = np.clip((rag - r[q]) / (rag * .4), 0, 1)[:, None]
    im[Y[q], X[q]] = np.round(im[Y[q], X[q]] * (1 - f) + nuovo * f)
    print("zona", x, y, "texel", len(q), "distanza dal lato specchiato (mm)", (np.median(d[:, 0]) * 1000).round(1))
Image.fromarray(im).save(fout, compress_level=1)
