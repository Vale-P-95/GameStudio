"""Jorōgumo: ritocchi sulla texture cotta, senza toccare la geometria.

- zampe: i passaggi sfumati tra giallo e blu, lasciati dalla base nei punti non visti, diventano bande nette;
- retro dell'addome: la base lo aveva lasciato tutto blu; bande gialle e macchia rossa vengono dalla vista di retro;
- anche dove c'era la coppia di zampe tolta: colore uniforme con la corazza;
- volto: la riga bianca tra le labbra diventa rosso scuro; la cucitura della base all'altezza del naso sparisce da colore e normali,
  e la pelle resta liscia come porcellana.

Uso: python 02_colori.py jorogumo.glb retro.png BC_in.png N_in.png BC_out.png N_out.png
"""
import sys

import cv2
import numpy as np
import trimesh
from scipy.ndimage import map_coordinates

glb, fretro, fin, fnin, fout, fnout = sys.argv[1:7]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
im = cv2.imread(fin)[..., ::-1].astype(np.float32)
H, W = im.shape[:2]
t3, uv, vn = g.vertices[g.faces], g.visual.uv[g.faces], g.vertex_normals[g.faces]

# posizione 3D e normale di ogni texel (glTF: y in alto, z davanti)
POS, NOR = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32)
OK = np.full((H, W), -9, np.float32)
q = np.stack([uv[..., 0] * W - .5, (1 - uv[..., 1]) * H - .5], -1)
for f in range(len(t3)):
    p = q[f]
    x0, y0 = np.maximum(np.floor(p.min(0) - 3), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(p.max(0) + 3), (W - 1, H - 1)).astype(int)
    d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
    if abs(d) < 1e-9:
        continue
    X, Y = np.arange(x0, x1 + 1) - p[0, 0], (np.arange(y0, y1 + 1) - p[0, 1])[:, None]
    b1 = (X * (p[2, 1] - p[0, 1]) - Y * (p[2, 0] - p[0, 0])) / d
    b2 = (Y * (p[1, 0] - p[0, 0]) - X * (p[1, 1] - p[0, 1])) / d
    b0 = 1 - b1 - b2
    # distanza approssimata dal triangolo in pixel: fuori dal bordo vale come margine
    lato = np.sqrt(max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[0]), np.linalg.norm(p[2] - p[1])) + 1e-6)
    m = np.minimum(np.minimum(b0, b1), b2) * abs(d) / max(lato ** 2, 1e-6)
    s = np.s_[y0:y1 + 1, x0:x1 + 1]
    k = (m > -3) & (np.minimum(m, 0) > OK[s])
    if not k.any():
        continue
    B = np.stack([b0, b1, b2], -1)[k]
    OK[s][k] = np.minimum(m, 0)[k]
    POS[s][k], NOR[s][k] = B @ t3[f], B @ vn[f]
yy, xx = np.nonzero(OK > -9)
P, N, C = POS[yy, xx], NOR[yy, xx], im[yy, xx]
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
liscio = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))[:, None]

# --- bande nette sulle zampe ---
GIALLO, BLU = np.array([222., 164, 32]), np.array([46., 66, 100])
L = GIALLO - BLU
t = ((C - BLU) @ L) / (L @ L)
resto = np.linalg.norm(C - BLU - t[:, None] * L, axis=1)
volto = (np.abs(P[:, 0]) < .27) & (P[:, 1] > .74) & (P[:, 2] > -.05)
zampe = (np.hypot(P[:, 0], P[:, 2]) > .20) & ~volto & (P[:, 1] < 1.0) & (resto < 75)
nuovo = C + (liscio(t, .40, .58) - np.clip(t, 0, 1)[:, None]) * L
C = np.where(zampe[:, None] & (t > .04)[:, None], nuovo, C)

# --- retro dell'addome dalla vista di retro (figura alta 1000 px, centrata in 2048) ---
r = cv2.imread(fretro)[..., ::-1].astype(np.float32)
fondo = np.median(r[:60].reshape(-1, 3), 0)
sag = (np.abs(r - fondo).max(2) > 30).astype(np.uint8)
sag = cv2.morphologyEx(sag, cv2.MORPH_CLOSE, np.ones((9, 9)))
dentro = cv2.erode(sag, np.ones((15, 15)))
_, idx = cv2.distanceTransformWithLabels(1 - dentro, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
a, b = np.nonzero(dentro)
vic = np.zeros(idx.max() + 1, int)
vic[idx[a, b]] = np.arange(len(a))
vista = r[a[vic[idx]], b[vic[idx]]]
alt = g.bounds[1, 1]
px, py = 1024 - P[:, 0] * 1000 / alt, 1524 - P[:, 1] * 1000 / alt
V = np.stack([map_coordinates(vista[..., i], [py, px], order=1, mode="nearest") for i in range(3)], 1)
addome = (P[:, 1] > .74) & (np.abs(P[:, 0]) < .42) & (P[:, 2] < .16) & (P[:, 2] > -.75) & (P[:, 1] < 1.60)
chiaro = C.min(1) > 120                                             # mai sulla pelle del volto
w = liscio(-N[:, 2], .10, .32) * (addome & ~chiaro)[:, None] * liscio(P[:, 1], .74, .80)
C = C * (1 - w) + V * w

# --- anche senza zampa ---
for s in (1, -1):
    d = np.linalg.norm(P - np.array([s * .118, .115, .079]) * alt / .4664, axis=1)
    k = (1 - liscio(d, .10, .15)) * (t < .35)[:, None]
    C = C * (1 - k) + np.array([42., 50, 76]) * k

# --- labbra ---
e = (P[:, 0] / .044) ** 2 + ((P[:, 1] - .884) / .020) ** 2
riga = (1 - liscio(e, 1.0, 1.5)) * liscio(C[:, 1], 40, 85) * ((N[:, 2] > 0) & (P[:, 2] > .1))[:, None]
C = C * (1 - riga) + np.array([92., 10, 16]) * riga
# --- giunta orizzontale sulla pelle, all'altezza del naso: sotto e' piu' grigia di pochi toni ---
pelle = (C.min(1) > 130) & (np.abs(P[:, 0]) < .22) & (P[:, 2] > 0)
GIUNTA = .969
sopra, sotto = pelle & (np.abs(P[:, 1] - GIUNTA - .008) < .005), pelle & (np.abs(P[:, 1] - GIUNTA + .008) < .005)
fr = N[:, 2] > .3
salto = np.median(C[sopra & fr], 0) - np.median(C[sotto & fr], 0)
q = np.exp(-(GIUNTA - P[:, 1]).clip(0) / .09) * (1 / (1 + np.exp(((P[:, 1] - GIUNTA) / .0012).clip(-50, 50)))) * pelle
C = C + q[:, None] * salto
print("salto della giunta", salto.round(1))
nm = cv2.imread(fnin).astype(np.float32)
m = np.zeros((H, W), np.float32)
riga_n = pelle & (np.abs(P[:, 1] - GIUNTA) < .0075)
m[yy, xx] = pelle & ~riga_n
m = cv2.erode(m, np.ones((5, 5)))
somma = cv2.GaussianBlur(m, (0, 0), 9)
media = cv2.GaussianBlur(nm * m[..., None], (0, 0), 9) / np.maximum(somma, 1e-3)[..., None]
media = np.where(somma[..., None] > .02, media, np.array([255., 128, 128]))
peso = .9 * m
peso[yy[riga_n], xx[riga_n]] = 1
nm += (media - nm) * peso[..., None]
cv2.imwrite(fnout, nm.clip(0, 255).astype(np.uint8))
im[yy, xx] = C.clip(0, 255)
# spazio vuoto tra le isole: il colore più vicino al posto del nero, che nei LOD ridotti affiorava a puntini
_, idx = cv2.distanceTransformWithLabels((OK <= -9).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
a, b = np.nonzero(OK > -9)
vic = np.zeros(idx.max() + 1, int)
vic[idx[a, b]] = np.arange(len(a))
im = im[a[vic[idx]], b[vic[idx]]]
cv2.imwrite(fout, im[..., ::-1].astype(np.uint8))
print("RESULT texel", len(yy), "copertura", round(len(yy) / H / W, 3))
