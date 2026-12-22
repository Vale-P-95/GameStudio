"""Leprecauno panciuto: disegno di stoffe, cuoio e legno dalla tavola, monete lisce, maschera degli occhi. Il volto resta quello della base.

Uso: python 02_colori.py corpo.glb BC_in.png N_in.png cartella_render cartella_viste cartella_uscita
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree

sys.path.append(str(Path(__file__).resolve().parents[5] / "tools/creature_pipeline"))
from tavola import Tavola, liscio  # noqa: E402

glb, bc, nn, rend, viste, usc = sys.argv[1:7]
usc = Path(usc)
tv = Tavola(glb, bc, {v: (f"{rend}/leprecauno_panciuto_{v}.png", f"{viste}/leprecauno_panciuto_{v}{'_g' * (v == 'fronte')}.png") for v in ("fronte", "retro", "sinistra", "destra")})
x, y, z = tv.P.T
N, C0 = tv.t.N, tv.C0

# occhi: la base li ha in bianco pieno
occhi = (C0.min(1) > 225) & (y > 0.75) & (y < 0.83) & (z > 0) & (np.abs(x) < 0.11)
m = np.zeros(tv.im.shape[:2], np.uint8)
m[tv.t.yy, tv.t.xx] = occhi * 255
cv2.imwrite(str(usc / "mask.png"), tv.t.riempi(m))
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[tv.t.yy, tv.t.xx] > 0

# volto, baffi e orecchie esclusi; il cappello sta sopra la falda
cappello = liscio(C0.max(1), 128, 112) * liscio(y, 0.80, 0.82)
testa = liscio(y, 0.625, 0.645) * liscio(z, -0.10, -0.08)
corpo = (1 - testa) + testa * cappello
corpo *= 1 - liscio(y, 0.60, 0.61) * (np.abs(x) > 0.12) * (z > -0.02) * (1 - cappello)            # punte dei baffi e orecchie
oro = (C0[:, 0] - C0[:, 2] > 85) & (C0[:, 0] > 120) & (z < 0.0) & (np.abs(x) > 0.10) & (y < 0.52) & (y > 0.30)
q = np.zeros(tv.im.shape[:2], np.uint8)
q[tv.t.yy, tv.t.xx] = oro
q = cv2.dilate(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((31, 31))), np.ones((9, 9)))
oro = (q[tv.t.yy, tv.t.xx] > 0) & (z < 0) & (y < 0.54) & (y > 0.28) & (C0[:, 0] - C0[:, 2] > 40)
corpo *= 1 - oro
# il profilo destro della tavola non ha la scarpa: sotto il ginocchio valgono solo fronte, retro e sinistra
V, k = tv.viste["destra"]
tv.viste["destra"] = V, k * liscio(y, 0.17, 0.20)
V, k = tv.viste["sinistra"]
tv.viste["sinistra"] = V, k * (x > 0)
tv.dipingi(corpo)
tv.tinta(np.where(oro, 0.0, 1 - 0.45 * testa * (1 - cappello)))
# i buchi del cappello, chiusi da 01_cappello.py, prendono il feltro che hanno a fianco
r = np.minimum(np.hypot(x + 0.0655, y - 0.951), np.hypot(x - 0.080, y - 0.962))
feltro = (y > 0.90) & (z > -0.05)
buco = (1 - liscio(r, 0.009, 0.014)) * feltro
k = buco > 0
da = feltro & (r > 0.014) & (r < 0.060)
vicino = cKDTree(tv.P[da]).query(tv.P[k] + [0.026, 0.004, 0])[1]
tv.C[k] = tv.C[k] * (1 - buco[k, None]) + tv.C[da][vicino] * buco[k, None]
tv.C[sotto_occhio] = [112, 62, 46]
tv.salva(usc / "bc.png")
tv.rilievo(nn, str(usc / "n.png"), 2.2)
n = cv2.imread(str(usc / "n.png")).astype(np.float32)
v = n[tv.t.yy, tv.t.xx]
n[tv.t.yy, tv.t.xx] = v * (1 - buco[:, None]) + np.array([255, 128, 128]) * buco[:, None]
cv2.imwrite(str(usc / "n.png"), n.astype(np.uint8))
print("RESULT texel", len(x), "occhi", int(occhi.sum()), "copertura", round(float(tv.k.mean()), 3))
