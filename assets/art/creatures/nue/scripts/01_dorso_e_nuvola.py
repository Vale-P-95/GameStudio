"""Nue: retro, coda e nuvola riportati alla tavola, lavorando solo sulla texture cotta.

- zampe posteriori e fianchi visti da dietro: la base li aveva lasciati bruni; il colore viene dalla vista di retro;
- coda: il ventre ocra a squame della vista di retro segue la linea della coda del modello;
- nuvola: da blu notte a nero inchiostro, tenendo i riflessi indaco;
- volto: solo ritocchi senza bordi (interno delle narici, schegge scure del bake, pelle rosa finita sotto il mento).

Uso: python 01_dorso_e_nuvola.py nue.glb retro_rgba.png BC_in.png BC_out.png
"""
import sys

import cv2
import numpy as np
import trimesh
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

glb, fretro, fin, fout = sys.argv[1:5]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
im = cv2.imread(fin)[..., ::-1].astype(np.float32)
H, W = im.shape[:2]
t3, uv = g.vertices[g.faces], g.visual.uv[g.faces]
c, fn, vn = t3.mean(1), g.face_normals, g.vertex_normals


def texel(sel):
    """Texel dei triangoli scelti: riga, colonna, posizione 3D, normale morbida; sui bordi vince chi copre davvero il texel."""
    Y, X, P, D, N = [], [], [], [], []
    for f in np.nonzero(sel)[0]:
        p = np.c_[uv[f][:, 0] * W - .5, (1 - uv[f][:, 1]) * H - .5]
        x0, y0 = np.floor(p.min(0) - 2).astype(int)
        x1, y1 = np.ceil(p.max(0) + 2).astype(int)
        yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
        M = np.array([p[1] - p[0], p[2] - p[0]]).T
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
        b = np.array([1 - b.sum(0), b[0], b[1]])
        k = b.min(0) > -.35
        Y.append(yy.ravel()[k]); X.append(xx.ravel()[k]); P.append((b.T @ t3[f])[k]); D.append(b.min(0)[k]); N.append((b.T @ vn[g.faces[f]])[k])
    Y, X, P, D, N = map(np.concatenate, (Y, X, P, D, N))
    o = np.argsort(-np.minimum(D, 0), kind="stable")
    _, u = np.unique(Y[o].astype(np.int64) * W + X[o], return_index=True)
    o = o[u]
    return Y[o], X[o], P[o], N[o]


# --- vista di retro della tavola ---
r = cv2.imread(fretro, cv2.IMREAD_UNCHANGED)
a = (r[..., 3] > 127).astype(np.uint8)
ys, xs = np.nonzero(a)
dentro = cv2.erode(a, np.ones((13, 13)))                            # il contorno disegnato resta fuori
_, idx = cv2.distanceTransformWithLabels(1 - dentro, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
yy, xx = np.nonzero(dentro)
vicino = np.zeros(idx.max() + 1, int); vicino[idx[yy, xx]] = np.arange(len(yy))
vista = r[..., 2::-1].astype(np.float32)[yy[vicino[idx]], xx[vicino[idx]]]
lo, hi = g.bounds
k = (ys.max() - ys.min()) / (hi[1] - lo[1])
piede = ys.max()
xp = xs[ys > piede - .12 * (piede - ys.min())]
cx = (xp.min() + xp.max()) / 2
# la groppa del modello è più larga di quella disegnata: la tavola si legge con x ridotta a 0,72
leggi = lambda px, py: np.stack([map_coordinates(vista[..., i], [py, px], order=1, mode="nearest") for i in range(3)], 1)

coda = (c[:, 2] < -.50) & (c[:, 1] > .42)
blu = im[np.clip(((1 - uv.mean(1)[:, 1]) * H).astype(int), 0, H - 1), np.clip((uv.mean(1)[:, 0] * W).astype(int), 0, W - 1)]
nuvola = (blu[:, 2] > blu[:, 0] * 1.18) & (c[:, 1] > .40)

# --- zampe posteriori e fianchi ---
sel = (fn[:, 2] < -.10) & (c[:, 1] < .86) & (c[:, 2] < -.05) & ~coda & ~nuvola
Y, X, P, N = texel(sel)
px, py = cx - P[:, 0] * k * .72, piede - (P[:, 1] - lo[1]) * k
q = leggi(px, py)
mezzo = np.abs(px - cx)                                             # al centro la tavola mostra la coda, non il dorso
libero = np.where(py < piede - .27 * (piede - ys.min()), np.clip((mezzo - 135) / 35, 0, 1), 1)
peso = np.clip((-N[:, 2] - .10) / .45, 0, 1) * np.clip((.86 - P[:, 1]) / .10, 0, 1) * libero
im[Y, X] = im[Y, X] * (1 - peso[:, None]) + q * peso[:, None]
# il centro del dorso, dietro la coda, resta della base ma alla luminosità dei fianchi
c0 = (1 - libero) * np.clip((-N[:, 2] - .10) / .45, 0, 1)
im[Y, X] *= 1 + .22 * c0[:, None]

# --- ventre della coda ---
Y, X, P, N = texel(coda & (fn[:, 2] < .05))
passi = np.arange(.42, hi[1], .02)
cent = np.array([[y, np.median(P[np.abs(P[:, 1] - y) < .015, 0])] for y in passi if (np.abs(P[:, 1] - y) < .015).sum() > 200])
asse = np.interp(P[:, 1], cent[:, 0], cent[:, 1])
testa = cent[-1, 0] - .13                                           # il capo del serpente resta quello della base
q = leggi(cx - (P[:, 0] - asse) * k * .62, piede - (P[:, 1] - lo[1]) * k)
peso = np.clip((-N[:, 2] - .35) / .3, 0, 1) * np.clip((testa - P[:, 1]) / .04, 0, 1) * np.clip((P[:, 1] - .50) / .05, 0, 1)
im[Y, X] = im[Y, X] * (1 - peso[:, None]) + q * peso[:, None]

# --- nuvola: nero inchiostro con riflessi indaco ---
Y, X, P, N = texel(nuvola)
v = im[Y, X]
f = np.clip((v[:, 2] / np.maximum(v[:, 0], 1) - 1.10) / .20, 0, 1)[:, None]
lum = (v @ np.array([.3, .5, .2]))[:, None]
nuovo = lum + (v - lum) * .72
nuovo = nuovo * np.array([.92, .88, .95]) * np.clip(.86 + lum / 260, 0, 1.08)
im[Y, X] = v * (1 - f) + nuovo * f

# --- volto: solo ritocchi senza bordi ---
Y, X, P, N = texel((c[:, 2] > .40) & (c[:, 1] > .50) & (c[:, 1] < .92) & (np.abs(c[:, 0] - .02) < .16) & ~nuvola)
v = im[Y, X].copy()
_, j = cKDTree(np.c_[P, N * .01]).query(np.c_[P, N * .01], k=90, workers=-1)
medio = np.median(v[j[:, ::3]], axis=1)
q = ((medio - v).max(1) > 26) & (P[:, 1] > .64) & (medio[:, 0] > 1.22 * medio[:, 1]) & (medio[:, 0] > 150)
v[q] = medio[q]
rosa = np.clip((v[:, 0] / np.maximum(v[:, 1], 1) - 1.10) / .10, 0, 1)
pelo = np.clip((.632 - P[:, 1]) / .012, 0, 1) * rosa
lum = (v @ np.array([.3, .5, .2]))[:, None]
v = v * (1 - pelo[:, None]) + (lum * np.array([1.09, 1.0, .91]) + 6) * pelo[:, None]
for nx, ny, ang in ((.0035, .7265, 42), (.0415, .7265, -42)):
    t = np.radians(ang)
    dx, dy = P[:, 0] - nx, P[:, 1] - ny
    u, w = dx * np.cos(t) + dy * np.sin(t), -dx * np.sin(t) + dy * np.cos(t)
    e = np.hypot(u / .0065, w / .0150)
    m = (np.clip((1.12 - e) / .3, 0, 1) * (P[:, 2] > .60))[:, None]
    v = v * (1 - m) + np.array([62, 26, 30]) * m
im[Y, X] = v
cv2.imwrite(fout, np.clip(im, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
