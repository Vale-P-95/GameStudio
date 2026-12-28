"""Fianco delle braghe: dove nella tavola c'era la mano la stoffa era liscia e a chiazze quadrate.

Il colore largo viene spianato e la saia si disegna nello spazio della gamba (giro e quota), con passo e verso misurati sul resto della
stoffa: niente cuciture tra le isole UV. Copiare la trama da un altro punto della gamba lasciava un mosaico. Uso: python3 22_braghe_fianco.py rig.blend cartella_texture/ (sovrascrive W_colore.png e W_normale.png)."""

import sys

import bpy
import cv2
import numpy as np
from scipy.ndimage import map_coordinates

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
d = sys.argv[2]
me = bpy.data.objects["w_braghe"].data
me.calc_loop_triangles()
N = 4096
V = np.array([v.co for v in me.vertices])
T = np.array([t.vertices for t in me.loop_triangles])
L = np.array([t.loops for t in me.loop_triangles])
uv = np.array([q.uv for q in me.uv_layers.active.data]) * (1, -1) + (0, 1)
pos = np.zeros((N, N, 3), "f4")
c = np.zeros((N, N), bool)
for t, l in zip(T, L):
    if not .30 < V[t, 2].mean() < .98 or np.abs(V[t, 0]).max() < .09:
        continue
    q = uv[l] * N - .5
    a, b = np.floor(q.min(0)).astype(int) - 1, np.ceil(q.max(0)).astype(int) + 2
    a, b = a.clip(0, N), b.clip(0, N)
    X, Y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]))
    E = np.array([q[1] - q[0], q[2] - q[0]]).T
    if abs(np.linalg.det(E)) < 1e-9 or X.size == 0:
        continue
    w = np.linalg.solve(E, np.stack([X.ravel() - q[0, 0], Y.ravel() - q[0, 1]]))
    s = (w[0] > -.03) & (w[1] > -.03) & (w.sum(0) < 1.03)
    pos[Y.ravel()[s], X.ravel()[s]] = V[t[0]] + w[0, s, None] * (V[t[1]] - V[t[0]]) + w[1, s, None] * (V[t[2]] - V[t[0]])
    c[Y.ravel()[s], X.ravel()[s]] = True
col = cv2.imread(d + "W_colore.png").astype("f4")
nor = cv2.imread(d + "W_normale.png").astype("f4")


def largo(a, m, r):
    """sfocatura che guarda solo dentro le isole"""
    m = m.astype("f4")
    return cv2.GaussianBlur(a * m[..., None], (0, 0), r) / np.maximum(cv2.GaussianBlur(m, (0, 0), r), 1e-3)[..., None]


g = col.mean(2)
fine = np.sqrt(cv2.GaussianBlur((g - cv2.GaussianBlur(g, (0, 0), 2)) ** 2, (0, 0), 9))
zona = c & (pos[..., 2] > .62) & (pos[..., 2] < .955) & (np.abs(pos[..., 0]) > .10)
trama = c & (pos[..., 2] > .40) & (pos[..., 2] < .66)
soglia = np.median(fine[trama]) * .62
W = np.clip((soglia * 1.25 - fine) / (soglia * .5), 0, 1) * zona
W = cv2.GaussianBlur(cv2.dilate(W.astype("f4"), np.ones((25, 25))), (0, 0), 8) * c
yy, xx = np.where(W > .01)
print("zona", zona.sum(), "liscia", (W > .5).sum(), "trama", soglia)
p = pos[yy, xx]
giro = np.arctan2(p[:, 1] - .02, p[:, 0] - np.sign(p[:, 0]) * .10) * .092
rng = np.random.default_rng(5)
onda = cv2.GaussianBlur(rng.normal(0, 1, (512, 512)).astype("f4"), (0, 0), 5)
onda /= onda.std()
filo = cv2.GaussianBlur(rng.normal(0, 1, (2048, 2048)).astype("f4"), (0, 0), 1.1)
filo /= filo.std()


def campo(a, passo):
    u, v = (giro / passo).astype("f4") % a.shape[1], (p[:, 2] / passo).astype("f4") % a.shape[0]
    return map_coordinates(a, [v, u], order=1, mode="grid-wrap")


PASSO = .0036
fase = (giro - p[:, 2]) / np.sqrt(2) / PASSO + campo(onda, .0016) * .10
saia = np.zeros((N, N), "f4")
saia[yy, xx] = np.sin(2 * np.pi * fase) * (.75 + .25 * campo(onda, .0009)) + campo(filo, .0004) * .25
dx, dy = cv2.Sobel(saia, 5, 1, 0, ksize=3) / 8, cv2.Sobel(saia, 5, 0, 1, ksize=3) / 8
w = W[yy, xx][:, None]
piano = largo(col, c & (W < .3), 60)
lc = largo(col, c, 5)
nc = largo(nor, c, 14)
col[yy, xx] = col[yy, xx] * (1 - w) + (piano[yy, xx] * .75 + largo(col, c, 40)[yy, xx] * .25 + saia[yy, xx][:, None] * 3.4) * w
rilievo = np.stack([0 * dx, dy, -dx], 2)[yy, xx] * 34
nor[yy, xx] = nor[yy, xx] * (1 - w) + (nc[yy, xx] + rilievo) * w
fuori = cv2.dilate(c.astype("u1"), np.ones((9, 9))).astype(bool) & ~c
for a in (col, nor):
    b = largo(a, c, 2)
    vicino = fuori & (cv2.GaussianBlur((W > .3).astype("f4"), (0, 0), 6) > .02)
    a[vicino] = b[vicino]
cv2.imwrite(d + "W_colore.png", col.clip(0, 255).astype("u1"))
cv2.imwrite(d + "W_normale.png", nor.clip(0, 255).astype("u1"))
