"""Leprecauno: ritocchi sulla texture cotta, senza toccare il volto né la geometria (i triangoli piegati li distende prima pieghe.py).

- petto, grembiule, martello e scarpa: monete, cuciture e fibbia vengono dalla vista di fronte della tavola, in registro;
- piede destro: calza a coste color ocra, con cucitura sulla punta e rattoppo scuro sul tallone, come nella tavola;
- cappello: lo stemma inventato dalla base, che sembrava una sigla, diventa una moneta liscia; spariscono due giunte orizzontali.

Uso: python 02_colori.py leprecauno.glb BC_in.png N_in.png rend_fronte.png vista_fronte.png BC_out.png N_out.png maschera_occhi.png
(rend_fronte: base vista di fronte, ortografica, solo colore, 2048 px con la figura alta 1800)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import map_coordinates

qui = Path(__file__).resolve()
for p in (qui.parents[5] / "tools/creature_pipeline" if len(qui.parents) > 5 else qui.parent, Path("/home/user/GameStudio/tools/creature_pipeline")):
    sys.path.append(str(p))
from texel import Texel, in_registro, liscio  # noqa: E402

glb, fin, fnin, rend, vista, fout, fnout, fmask = sys.argv[1:9]
im = cv2.imread(fin)[..., ::-1].astype(np.float32)
nm = cv2.imread(fnin).astype(np.float32)
t = Texel(glb, im.shape[0])
H = t.mesh.bounds[1, 1]
P, N, C = t.P / H, t.N, im[t.yy, t.xx]
Nc = nm[t.yy, t.xx]
x, y, z = P.T
PIATTA = np.array([255.0, 128, 128])

# occhi: la base li ha in bianco pieno; la maschera serve a occhi_da_maschera.py
occhi = (C.min(1) > 225) & (y > 0.74) & (y < 0.86) & (z > 0) & (np.abs(x) < 0.12)
m = np.zeros(im.shape[:2], np.uint8)
m[t.yy, t.xx] = occhi * 255
cv2.imwrite(fmask, t.riempi(m))
# il bianco che spunterebbe tra occhio modellato e palpebra diventa ombra di palpebra
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[t.yy, t.xx] > 0
C[sotto_occhio] = [112, 62, 46]

# --- petto, grembiule e scarpa dalla tavola ---
V = in_registro(rend, vista)
px, py = 1023.5 + (x - (t.mesh.bounds[0, 0] + t.mesh.bounds[1, 0]) / 2 / H) * 1800, 1023.5 - (y - 0.5) * 1800
V = np.stack([map_coordinates(V[..., i], [py, px], order=1, mode="nearest") for i in range(3)], 1)
visto = t.davanti(P[:, :2], z)
petto = (1 - liscio(np.abs(x), 0.100, 0.112)) * liscio(y, 0.236, 0.242) * (1 - liscio(y, 0.628, 0.636))
scarpa = ((x > 0.02) & (x < 0.17) & (y < 0.118)) * liscio(z, 0.050, 0.062)
k = np.maximum(petto, scarpa) * visto * liscio(N[:, 2], 0.10, 0.35) * (np.abs(V - 140).max(1) > 14)
C = C * (1 - k[:, None]) + V * k[:, None]
print("texel dalla tavola", round(float(k.mean()), 3))

# --- piede destro in calza ---
gamba = (x < -0.01) & (y > 0.125) & (y < 0.165) & (C[:, 0] > C[:, 2] + 40)
calza = np.median(C[gamba], 0)
piede = (x < -0.01) & (y < 0.14)
w = (1 - liscio(y, 0.103, 0.118)) * piede
giu = piede & (y < 0.06)
z1, z0 = np.percentile(z[giu], 99.8), np.percentile(z[giu], 0.2)
xc = np.median(x[giu])
print("calza", calza.round(), "piede z", z0.round(3), z1.round(3), "x", xc.round(3))
# coste per il lungo sul piede e in verticale sulla caviglia; nella piega tra le due si spengono
sul_piede = np.sin(np.arctan2(x - xc, y - 0.018) * 34) * (1 - liscio(y, 0.056, 0.070))
alla_caviglia = np.sin(np.arctan2(x - xc, z - z0 - 0.036) * 34) * liscio(y, 0.074, 0.090)
coste = sul_piede + alla_caviglia
ombra = 1 - 0.30 * liscio(-N[:, 1], 0.0, 0.9) - 0.10 * liscio(0.03 - y, 0, 0.03)
nuovo = calza[None] * (1 + 0.07 * coste[:, None]) * ombra[:, None]
FILO, TOPPA = np.array([48.0, 26, 14]), np.array([104.0, 76, 46])


def cucitura(col, dist, lungo, passo=0.0085):
    """Linea sottile più punti di traverso, a `dist` dal bordo e in posizione `lungo`."""
    linea = 1 - liscio(np.abs(dist), 0.0006, 0.0013)
    punto = (1 - liscio(np.abs((lungo / passo) % 1 - 0.5), 0.07, 0.12)) * (1 - liscio(np.abs(dist), 0.0036, 0.0046))
    k = np.maximum(linea * 0.8, punto)[:, None]
    return col * (1 - k) + FILO * k


# tallone: rattoppo tondo; punta: cucitura di traverso
rt = np.sqrt(((z - z0) / 0.042) ** 2 + ((y - 0.004) / 0.052) ** 2)
kt = (1 - liscio(rt, 0.985, 1.015))[:, None]
nuovo = nuovo * (1 - kt) + TOPPA * ombra[:, None] * kt
nuovo = cucitura(nuovo, (rt - 1) * 0.045, np.arctan2(y, z - z0) * 0.045 + x)
dp = z - (z1 - 0.30 * (z1 - z0) + 0.35 * (x - xc))
punta = liscio(dp, -0.001, 0.001)[:, None]
nuovo = nuovo * (1 - punta) + calza * 0.94 * ombra[:, None] * punta
nuovo = cucitura(nuovo, dp, np.where(np.abs(N[:, 1]) > 0.5, x, y))
C = C * (1 - w[:, None]) + nuovo * w[:, None]
Nc = Nc * (1 - w[:, None]) + PIATTA * w[:, None]

# --- moneta sul cappello ---
r = np.hypot(x / 0.0290, (y - 0.9715) / 0.0225)
su_moneta = (N[:, 2] > 0.2) & (z > 0)
k = ((1 - liscio(r, 1.03, 1.06)) * su_moneta)[:, None]
anello = np.maximum(liscio(r, 0.68, 0.72) * (1 - liscio(r, 0.76, 0.80)), liscio(r, 0.95, 1.0))
oro = np.array([168.0, 122, 50]) * (1.12 - 0.22 * r - 0.42 * anello)[:, None]
C = C * (1 - k) + oro * k
Nc = Nc * (1 - k) + PIATTA * k

# --- giunta orizzontale sul cuoio del cappello: sotto è più chiara di pochi toni ---
GIUNTA = 0.9135
cuoio = (C.max(1) < 95) & (y > 0.86) & (N[:, 2] > -0.2)
sopra, sotto = cuoio & (np.abs(y - GIUNTA - 0.005) < 0.002), cuoio & (np.abs(y - GIUNTA + 0.005) < 0.002)
salto = np.median(C[sopra], 0) - np.median(C[sotto], 0)
q = np.exp(-(y - GIUNTA).clip(0) / 0.02) / (1 + np.exp(((GIUNTA - y) / 0.0006).clip(-50, 50))) * cuoio
C = C - q[:, None] * salto
print("salto della giunta", salto.round(1))
# seconda giunta, sulla falda: un gradino di pochi toni e un filo nella mappa delle normali
FILO_Y = 0.9238
falda = cuoio & (np.abs(x) > 0.05)
for lato in (-1, 1):
    for fr in (1, -1):
        s = falda & (x * lato > 0) & (N[:, 2] * fr > 0)
        su, giu_ = s & (np.abs(y - FILO_Y - 0.003) < 0.0015), s & (np.abs(y - FILO_Y + 0.003) < 0.0015)
        if min(su.sum(), giu_.sum()) > 50:
            salto = np.median(C[su], 0) - np.median(C[giu_], 0)
            q = np.exp(-(y - FILO_Y).clip(0) / 0.03) / (1 + np.exp(((FILO_Y - y) / 0.0008).clip(-50, 50))) * s
            C = C - q[:, None] * salto
            print("giunta della falda", lato, fr, salto.round(1))
k = (cuoio * (1 - liscio(np.abs(y - FILO_Y), 0.004, 0.010)))[:, None]
Nc = Nc * (1 - k) + PIATTA * k

im[t.yy, t.xx] = C.clip(0, 255)
nm[t.yy, t.xx] = Nc
cv2.imwrite(fnout, nm.clip(0, 255).astype(np.uint8))
cv2.imwrite(fout, t.riempi(im)[..., ::-1].astype(np.uint8))
print("RESULT texel", len(t.yy), "copertura", round(t.coperto.mean(), 3))
