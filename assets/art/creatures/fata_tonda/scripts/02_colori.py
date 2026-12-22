"""Fata tonda: petali, foglie, cappello di ninfea e muschio dalla tavola, maschera degli occhi. Volto, orecchie e mani restano della base.

Uso: python 02_colori.py corpo.glb BC_in.png N_in.png cartella_render cartella_viste cartella_uscita
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[5] / "tools/creature_pipeline"))
from tavola import Tavola, liscio  # noqa: E402

glb, bc, nn, rend, viste, usc = sys.argv[1:7]
usc = Path(usc)
tv = Tavola(glb, bc, {v: (f"{rend}/fata_tonda_{v}.png", f"{viste}/fata_tonda_{v}.png") for v in ("fronte", "retro", "sinistra", "destra")})
x, y, z = tv.P.T
N, C0 = tv.t.N, tv.C0

occhi = (C0.min(1) > 232) & (y > 0.775) & (y < 0.835) & (z > 0) & (np.abs(x) < 0.07)
m = np.zeros(tv.im.shape[:2], np.uint8)
m[tv.t.yy, tv.t.xx] = occhi * 255
cv2.imwrite(str(usc / "mask.png"), tv.t.riempi(m))
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[tv.t.yy, tv.t.xx] > 0

pelle = (C0.min(1) > 100) & (C0.max(1) - C0.min(1) < 80)
q = np.zeros(tv.im.shape[:2], np.float32)
q[tv.t.yy, tv.t.xx] = pelle & (y > 0.66)
q = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((41, 41))), np.ones((9, 9))), (0, 0), 3)[tv.t.yy, tv.t.xx]
volto = np.maximum(q * (y > 0.66), liscio(y, 0.69, 0.71) * (1 - liscio(y, 0.86, 0.87)) * (np.abs(x) < 0.125) * (z > 0.02))
mani = (np.abs(x) > 0.19) & (y < 0.44) & pelle
crocchie = liscio(np.abs(x), 0.115, 0.135) * (z < 0.03)
testa = liscio(y, 0.69, 0.71) * (1 - 0.55 * crocchie * (1 - liscio(y, 0.855, 0.87)))   # cappello e capelli della base sono già finiti
tv.dipingi((1 - np.maximum(volto, testa)) * ~mani * np.where(pelle, 0.4, 1.0))
tv.tinta(1.0)
tv.giunta(0.912, (y > 0.86) & (C0[:, 1] > C0[:, 2] + 20))

# riga bruna che la base ha dipinto lungo la mascella: torna pelle, col colore della pelle vicina
zona = (y > 0.665) & (y < 0.805) & (z > 0.022) & (z < 0.100) & (np.abs(x) > 0.055) & (C0[:, 1] < C0[:, 2] + 40)
zona |= (y > 0.665) & (y < 0.73) & (np.abs(x) > 0.055) & (C0[:, 1] < C0[:, 2] + 40)
D = tv.C
rosso, luce = D[:, 0] - D[:, 1], D.mean(1)
mr, ml = np.median(rosso[zona]), np.median(luce[zona])
buona = zona & (np.abs(rosso - mr) < 6) & (luce > ml - 12)
A = np.stack([np.ones_like(y), y, z, np.abs(x), y * y, z * z], 1)
stima = A @ np.linalg.lstsq(A[buona], D[buona], rcond=None)[0]
q = np.zeros(tv.im.shape[:2], np.float32)
q[tv.t.yy, tv.t.xx] = zona * np.maximum(liscio(rosso, mr + 6, mr + 13) * (1 - liscio(z, 0.072, 0.086)), liscio(stima.mean(1) - luce, 12, 24))
bordo = (1 - liscio(z, 0.080, 0.098)) * (1 - liscio(y, 0.785, 0.803)) * liscio(np.abs(x), 0.055, 0.066)
q = cv2.GaussianBlur(cv2.dilate(q, np.ones((15, 15))), (0, 0), 5)[tv.t.yy, tv.t.xx] * np.where(y < 0.73, np.maximum(bordo, liscio(0.73 - y, 0, 0.012) * liscio(np.abs(x), 0.055, 0.066)), bordo)
mascella = q
tv.C = D * (1 - q[:, None]) + stima * q[:, None]
print("mascella", mr, ml, np.percentile(rosso[zona], [5, 25, 75, 95]), int(buona.sum()), round(float(q.sum())))
sorriso = liscio(np.abs(x), 0.042, 0.056) * liscio(y, 0.690, 0.712) * (1 - liscio(y, 0.750, 0.768)) * liscio(z, 0.045, 0.065)
tv.leviga(sorriso, 0.012)
tv.C[sotto_occhio] = [62, 60, 42]
tv.salva(usc / "bc.png")
tv.rilievo(nn, str(usc / "n.png"), 2.0)
n = cv2.imread(str(usc / "n.png")).astype(np.float32)
filo = 1 - liscio(np.abs(y - 0.912), 0.0012, 0.0030)                 # resto della giunta sul cappello
v, q = n[tv.t.yy, tv.t.xx], np.maximum.reduce([mascella, filo * (z > -0.2), 0.75 * sorriso])[:, None]
n[tv.t.yy, tv.t.xx] = v * (1 - q) + np.array([255, 128, 128]) * q
cv2.imwrite(str(usc / "n.png"), n.astype(np.uint8))
print("RESULT texel", len(x), "occhi", int(occhi.sum()), "copertura", round(float(tv.k.mean()), 3))
