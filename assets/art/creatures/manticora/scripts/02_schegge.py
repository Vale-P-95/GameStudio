"""Manticora: toglie dal volto le schegge nate dal bake (pieghe dove il triangolo semplificato pesca un'altra superficie).

Per ogni texel del volto cerca il punto più vicino della base Higgsfield originale: se il colore cotto è lontano da quello,
rimette il colore della base. Nessun colore inventato.

Uso: python 02_schegge.py manticora.glb manticora_base.glb T_in.png T_out.png [--soglia 38]
"""
import argparse

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
for n in ("glb", "base", "tex", "out"):
    ap.add_argument(n)
ap.add_argument("--soglia", type=float, default=38); ap.add_argument("--punti", type=int, default=5_000_000)
a = ap.parse_args()
g = max(trimesh.load(a.glb).geometry.values(), key=lambda m: len(m.faces))
b = trimesh.load(a.base).to_geometry()
b.vertices = (b.vertices - b.bounds.mean(0)) * (g.extents[1] / b.extents[1]) + g.bounds.mean(0)
print("scarto tra i riquadri (m)", np.abs(b.bounds - g.bounds).max().round(4))
lo, hi = np.array([-.24, 1.22, g.bounds[1][2] - .42]), np.array([.24, 1.75, g.bounds[1][2] + .01])   # solo il volto
im = np.asarray(Image.open(a.tex).convert("RGB")).copy(); H, W = im.shape[:2]


def dentro(t):
    c = t.mean(1)
    return ((c > lo) & (c < hi)).all(1)


tb, ub = b.vertices[b.faces], b.visual.uv[b.faces]
k = dentro(tb); tb, ub = tb[k], ub[k]
ar = np.linalg.norm(np.cross(tb[:, 1] - tb[:, 0], tb[:, 2] - tb[:, 0]), axis=1)
rng = np.random.default_rng(7); f = rng.choice(len(tb), a.punti, p=ar / ar.sum())
r = rng.random((a.punti, 2)); s = np.sqrt(r[:, :1]); w = np.c_[1 - s, s * (1 - r[:, 1:]), s * r[:, 1:]][..., None]
P0, uv0 = (tb[f] * w).sum(1), (ub[f] * w).sum(1)
Tb = np.asarray(b.visual.material.baseColorTexture.convert("RGB")); hb, wb = Tb.shape[:2]
C0 = Tb[np.clip(((1 - uv0[:, 1]) * hb).astype(int), 0, hb - 1), np.clip((uv0[:, 0] * wb).astype(int), 0, wb - 1)]
tree = cKDTree(P0)

tl, ul = g.vertices[g.faces], g.visual.uv[g.faces]
k = dentro(tl); Y, X, P = [], [], []
for t, q in zip(tl[k], ul[k]):
    p = np.c_[q[:, 0] * W - .5, (1 - q[:, 1]) * H - .5]
    x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
    yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
    M = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    c = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
    c = np.array([1 - c.sum(0), c[0], c[1]]); z = (c > -.12).all(0)
    Y.append(yy.ravel()[z]); X.append(xx.ravel()[z]); P.append((c.T @ t)[z])
Y, X, P = map(np.concatenate, (Y, X, P))
d, j = tree.query(P, k=5, workers=-1)
rif = np.median(C0[j].astype(np.float32), axis=1)
delta = np.abs(im[Y, X].astype(np.float32) - rif).max(1)
m = (delta > a.soglia) & (d[:, 0] < .004)
im[Y[m], X[m]] = rif[m]
# quattro pieghe (sopracciglio, radice del naso, narice, sotto il naso) dove la base stessa ha texel mescolati:
# si toglie il puntinato con la mediana locale, solo in questi pochi millimetri
n = 0
for x, z, rag, kk in ((-.0290, 1.5530, .013, 700), (-.0185, 1.5250, .013, 700), (-.0510, 1.3570, .024, 3500), (-.0290, 1.3180, .016, 700)):
    q = np.nonzero((np.hypot(P[:, 0] - x, P[:, 1] - z) < rag) & (P[:, 2] > g.bounds[1][2] - .30))[0]
    _, j = tree.query(P[q], k=kk, workers=-1)
    med = np.median(C0[j].astype(np.float32), axis=1)
    cur = im[Y[q], X[q]].astype(np.float32)
    fuori = np.clip((np.abs(cur - med).max(1) - 14) / 14, 0, 1)[:, None]
    im[Y[q], X[q]] = np.round(cur * (1 - fuori) + med * fuori); n += int((fuori > .5).sum())
print("texel levigati nelle pieghe", n)
Image.fromarray(im).save(a.out)
print("texel del volto", len(Y), "riportati alla base", int(m.sum()))
