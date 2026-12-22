"""Fate: ritocchi sulla texture cotta e varianti di colore per il gruppo. Il volto resta quello della base.

- corpetto, cintura e foglie sui fianchi: la base li aveva fatti di stoffa liscia; nervature e chiocciola vengono dalle viste di
  fronte e di retro della tavola, portate in registro con il flusso ottico;
- tinta: pelle un poco più calda e capelli più chiari, come nella tavola, con lo stesso guadagno ovunque;
- giunta orizzontale lasciata dalla base sugli avambracci: tolta;
- varianti: ninfea gialla e ninfea viola, solo colore (petali, capelli, foglie).

Uso: python 02_colori.py fate.glb BC_in.png rend_fronte.png rend_retro.png vista_fronte.png vista_retro.png cartella_uscita N_in.png
(rend_*: base vista di fronte e di retro, ortografica, solo colore, 2048 px con la figura alta 1800)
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

glb, fin, rf, rr, vf, vr, uscita = sys.argv[1:8]
uscita = Path(uscita)
im = cv2.imread(fin)[..., ::-1].astype(np.float32)
t = Texel(glb, im.shape[0])
b = t.mesh.bounds
H = b[1, 1] - b[0, 1]
P, N, C = (t.P - [(b[0, 0] + b[1, 0]) / 2, b[0, 1], (b[0, 2] + b[1, 2]) / 2]) / H, t.N, im[t.yy, t.xx]
x, y, z = P.T

# occhi: la base li ha in bianco pieno; la maschera serve a 03_occhi.py
occhi = (C.min(1) > 236) & (y > 0.70) & (y < 0.80) & (z > 0) & (np.abs(x) < 0.09)
m = np.zeros(im.shape[:2], np.uint8)
m[t.yy, t.xx] = occhi * 255
cv2.imwrite(str(uscita / "fate.mask.png"), t.riempi(m))
# il bianco che spunterebbe tra occhio modellato e palpebra diventa ombra di palpebra
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[t.yy, t.xx] > 0
C[sotto_occhio] = [66, 46, 32]

ciano = C[:, 1] - C[:, 2]
veste = ((ciano > 22) & (C.min(1) < 125)) | ((np.hypot(x - 0.055, (y - 0.535)) < 0.034) & (z > 0))
veste &= (np.abs(x) < 0.155) & (y > 0.40) & (y < 0.70)
maschera = np.zeros(im.shape[:2], np.float32)
maschera[t.yy, t.xx] = veste
maschera = cv2.GaussianBlur(cv2.morphologyEx(maschera, cv2.MORPH_CLOSE, np.ones((7, 7))), (0, 0), 2)[t.yy, t.xx]
for segno, rend, vista, tetto in ((1, rf, vf, 0.70), (-1, rr, vr, 0.60)):
    w = in_registro(rend, vista)
    px, py = 1023.5 + segno * x * 1800, 1023.5 - (y - 0.5) * 1800
    V = np.stack([map_coordinates(w[..., i], [py, px], order=1, mode="nearest") for i in range(3)], 1)
    fondo = np.abs(V - 140).max(1) < 14
    k = maschera * liscio(segno * N[:, 2], 0.18, 0.45) * ~fondo * (1 - liscio(y, tetto - 0.01, tetto)) * (segno * z > -0.03)
    C = C * (1 - k[:, None]) + V * k[:, None]
    print("vista", vista, "texel dalla tavola", round(float(k.mean()), 3))

# --- giunta sugli avambracci ---
GIUNTA = 0.5228
pelle = (C.min(1) > 90) & (np.abs(x) > 0.10) & (np.abs(x) < 0.26) & (y > 0.40) & (y < 0.62) & (ciano < 60) & (N[:, 1] > -2)
for lato in (-1, 1):
    q = pelle & (x * lato > 0)
    for fr in (1, -1):
        s = q & (N[:, 2] * fr > 0.3)
        su, giu = s & (np.abs(y - GIUNTA - 0.005) < 0.003), s & (np.abs(y - GIUNTA + 0.005) < 0.003)
        if su.sum() > 50 and giu.sum() > 50:
            salto = np.median(C[su], 0) - np.median(C[giu], 0)
            # sotto la giunta il colore risale al livello di sopra e sfuma in sei centesimi dell'altezza
            sotto = 1 / (1 + np.exp(((y - GIUNTA) / 0.0008).clip(-50, 50)))
            peso = q * liscio(N[:, 2] * fr, 0.0, 0.3) * sotto * np.exp(-(GIUNTA - y).clip(0) / 0.035)
            C = C + peso[:, None] * salto
            print("giunta", lato, fr, salto.round(1))

# --- tinta: pelle e petali chiari, capelli ---
chiaro = liscio(C.min(1), 95, 150)[:, None]
C = C * (1 - chiaro) + C * [0.99, 0.975, 0.94] * chiaro
testa = y > 0.70
bruno = (testa & (C[:, 0] > C[:, 1] + 14) & (C[:, 0] < 190)).astype(float)[:, None] * (1 - chiaro)
C = C * (1 - bruno) + C * [1.12, 1.09, 1.0] * bruno

# --- chignon: pelo di tifa al posto delle ciocche mozze (la geometria la liscia 01b_chignon.py) ---
NASTRO, ASSE = np.array([0.0071, 0.8824, -0.0322]), np.array([0.030, 0.766, -0.642])
sopra = (P - NASTRO) @ ASSE
ciuffo = np.zeros(im.shape[:2], np.uint8)
ciuffo[t.yy, t.xx] = (C.min(1) > 150) & (y > 0.94)
ciuffo = cv2.dilate(cv2.morphologyEx(ciuffo, cv2.MORPH_OPEN, np.ones((5, 5))), np.ones((9, 9)))[t.yy, t.xx] > 0
tifa = liscio(sopra, 0.010, 0.018) * (y > 0.83) * ~ciuffo * (C[:, 1] < C[:, 0])
q = P - NASTRO - sopra[:, None] * ASSE
u1 = np.cross(ASSE, [0, 0, 1.0])
u1 /= np.linalg.norm(u1)
giro = np.arctan2(q @ np.cross(ASSE, u1), q @ u1) / (2 * np.pi) + 0.5
caso = np.random.default_rng(7)
pelo = np.zeros(len(P))
for quanti, passi, forza in ((90, 5, 0.5), (220, 12, 0.7), (420, 26, 0.55)):
    tab = caso.normal(size=(passi, quanti))
    tab = np.hstack([tab, tab[:, :1]])
    pelo += forza * map_coordinates(tab, [(sopra / 0.15).clip(0, 1) * (passi - 1), giro * quanti], order=1, mode="nearest")
alto = liscio(sopra, 0.01, 0.13)[:, None]
base_pelo = np.array([98, 62, 36]) * (1 - alto) + np.array([134, 91, 55]) * alto
C = C * (1 - tifa[:, None]) + base_pelo * (1 + 0.15 * pelo[:, None].clip(-2.2, 2.2)) * tifa[:, None]
bruno = np.maximum(bruno, tifa[:, None])

# --- mappa delle normali: piatta sullo chignon ---
nm = cv2.imread(sys.argv[8])[..., ::-1].astype(np.float32)
v = nm[t.yy, t.xx]
nm[t.yy, t.xx] = v * (1 - tifa[:, None]) + np.array([128, 128, 255]) * tifa[:, None]
cv2.imwrite(str(uscita / "fate.n.png"), t.riempi(nm)[..., ::-1].astype(np.uint8))


def scrivi(col, nome):
    out = im.copy()
    out[t.yy, t.xx] = col.clip(0, 255)
    cv2.imwrite(str(uscita / nome), t.riempi(out)[..., ::-1].astype(np.uint8))


scrivi(C, "fate.bc.png")

# --- varianti ---
petalo = (y > 0.18) & (y < 0.52) & ~veste & ~((np.abs(x) > 0.17) & (y > 0.38))
rosa = petalo * np.clip((C[:, 0] - C[:, 1] - 4) / 60, 0, 1)
verde = (ciano > 22) & (C[:, 1] >= C[:, 0] - 4) & (C.min(1) < 140) & (y < 0.98)
luce = C.mean(1, keepdims=True) / 175
for nome, punta, capelli, foglie in (("gialla", [226, 176, 66], [1.28, 1.22, 1.02], [1.10, 1.02, 0.78]), ("viola", [150, 128, 190], [0.62, 0.60, 0.70], [0.82, 0.98, 1.12])):
    r = np.clip(rosa * 1.25, 0, 1)[:, None]
    D = C * (1 - r) + np.array(punta) * np.clip(luce, 0.35, 1.25) * r
    D = np.where(verde[:, None], D * foglie, D)
    D = D * (1 - bruno) + D * capelli * bruno
    scrivi(D, f"fate_{nome}.bc.png")
print("RESULT texel", len(t.yy), "copertura", round(t.coperto.mean(), 3), "occhi", int(occhi.sum()))
