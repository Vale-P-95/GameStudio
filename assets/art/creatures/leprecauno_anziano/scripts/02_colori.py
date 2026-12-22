"""Leprecauno anziano: disegno di mantello, vimini e calze dalla tavola, maschera degli occhi. Volto, barba e mani restano della base.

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
tv = Tavola(glb, bc, {v: (f"{rend}/leprecauno_anziano_{v}.png", f"{viste}/leprecauno_anziano_{v}.png") for v in ("fronte", "retro", "sinistra", "destra")})
x, y, z = tv.P.T
N, C0 = tv.t.N, tv.C0

occhi = (C0.min(1) > 225) & (y > 0.76) & (y < 0.82) & (z > 0) & (np.abs(x) < 0.08)
m = np.zeros(tv.im.shape[:2], np.uint8)
m[tv.t.yy, tv.t.xx] = occhi * 255
cv2.imwrite(str(usc / "mask.png"), tv.t.riempi(m))
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[tv.t.yy, tv.t.xx] > 0


def morbida(v, r=2.0):
    q = np.zeros(tv.im.shape[:2], np.float32)
    q[tv.t.yy, tv.t.xx] = v
    return cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((9, 9))), np.ones((5, 5))), (0, 0), r)[tv.t.yy, tv.t.xx]


blu = C0[:, 2] > C0[:, 0] + 8
gerla = z < -0.13                                                    # cesto, telo e rotolo
gambe = y < 0.27
vita = (np.abs(x) < 0.12) & (y < 0.56) & (z > -0.02) & (C0.max(1) < 135)
corpo = morbida((blu | gerla | gambe | vita).astype(np.float32))
corpo *= 1 - ((np.abs(x) > 0.18) & (y < 0.46) & (C0[:, 0] > C0[:, 2] + 25))   # mani
scarpe_appese = (z < -0.10) & (y > 0.34) & (y < 0.475) & (np.abs(x) < 0.12) & (C0[:, 0] > C0[:, 2])
corpo *= 1 - (scarpe_appese | (gerla & (N[:, 2] > 0.2)))
# davanti il telo sta dietro il cappuccio: la vista di fronte lo mostra spezzato
V, k = tv.viste["fronte"]
tv.viste["fronte"] = V, k * ~gerla
# le viste di lato servono al cesto e alle maniche; davanti e dietro il mantello ha già la sua vista
for v, s in (("sinistra", 1), ("destra", -1)):
    V, k = tv.viste[v]
    ok = np.abs(V - tv.C0).mean(1) < 60                             # dove i colori non tornano il registro è sbagliato
    tv.viste[v] = V, k * ok
for v, (V, k) in tv.viste.items():                                  # niente mani, barba o bordi chiari finiti sul blu
    tv.viste[v] = V, k * ~(blu & (V[:, 0] > V[:, 2] + 12) & (V.max(1) > 95))
tv.dipingi(corpo)
tv.tinta(np.where(blu | gerla | gambe, 1.0, 0.5))
tv.C[sotto_occhio] = [104, 62, 44]
tv.salva(usc / "bc.png")
tv.rilievo(nn, str(usc / "n.png"), 2.2)
print("RESULT texel", len(x), "occhi", int(occhi.sum()), "copertura", round(float(tv.k.mean()), 3))
