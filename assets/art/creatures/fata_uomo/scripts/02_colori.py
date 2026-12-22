"""Fata uomo: nervature delle foglie, fascia di petalo e legacci dalla tavola, maschera degli occhi. Volto, capelli e mani restano della base.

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
# il profilo destro della tavola non ha il petalo sul fianco: su quel lato valgono fronte e retro
tv = Tavola(glb, bc, {v: (f"{rend}/fata_uomo_{v}.png", f"{viste}/fata_uomo_{v}.png") for v in ("fronte", "retro", "sinistra")})
x, y, z = tv.P.T
N, C0 = tv.t.N, tv.C0

occhi = (C0.min(1) > 232) & (y > 0.79) & (y < 0.85) & (z > 0) & (np.abs(x) < 0.05)
m = np.zeros(tv.im.shape[:2], np.uint8)
m[tv.t.yy, tv.t.xx] = occhi * 255
cv2.imwrite(str(usc / "mask.png"), tv.t.riempi(m))
sotto_occhio = cv2.dilate(m, np.ones((7, 7), np.uint8))[tv.t.yy, tv.t.xx] > 0

# viola colato dalla fascia sulla spalla destra: torna verde foglia
viola = (C0[:, 2] > C0[:, 1] + 8) & (x < -0.035) & (y > 0.66) & (y < 0.80)
verde = np.median(C0[(C0[:, 1] > C0[:, 2] + 25) & (y > 0.6) & (y < 0.75)], 0)
q = np.zeros(tv.im.shape[:2], np.float32)
q[tv.t.yy, tv.t.xx] = viola
q = cv2.GaussianBlur(cv2.dilate(q, np.ones((13, 13))), (0, 0), 4)[tv.t.yy, tv.t.xx][:, None]
q *= ((x < -0.030) & (y > 0.64))[:, None]
base = C0 * (1 - q) + verde * (C0.mean(1, keepdims=True) / verde.mean()).clip(0.7, 1.15) * q
tv.C = tv.C0 = base

testa = liscio(y, 0.725, 0.740) * (np.abs(x) < 0.13)
mani = (np.abs(x) > 0.165) & (y < 0.445)
pelle = (C0.min(1) > 105) & (C0.max(1) - C0.min(1) < 75)              # sulla pelle solo un velo: i legacci hanno già il loro disegno
tv.dipingi((1 - testa) * ~mani * np.where(pelle, 0.35, 1.0))
tv.tinta(1.0)
chioma = (y > 0.80) & (C0.min(1) < 95) & (C0[:, 1] > C0[:, 2] + 8) & ~((np.abs(x) < 0.056) & (y < 0.857) & (z > 0.06))
tv.giunta(0.9055, chioma)
# le punte brune tornano verde carice, e dietro i ciuffi troppo scuri si aprono un poco
q = np.zeros(tv.im.shape[:2], np.float32)
q[tv.t.yy, tv.t.xx] = chioma * liscio(tv.C[:, 0] - tv.C[:, 1], -4, 5) * liscio(y, 0.84, 0.88)
q = cv2.GaussianBlur(q, (0, 0), 4)[tv.t.yy, tv.t.xx][:, None]
verdi = tv.C[:, 1] - tv.C[:, 0]
carice = np.median(tv.C[chioma & (verdi > np.percentile(verdi[chioma], 65))], 0)
print("carice", carice.round())
tv.C = tv.C * (1 - q) + carice * (tv.C.mean(1, keepdims=True) / carice.mean()) * q
velo = np.zeros(tv.im.shape[:2], np.float32)
velo[tv.t.yy, tv.t.xx] = chioma
velo = cv2.GaussianBlur(velo, (0, 0), 6)[tv.t.yy, tv.t.xx] * liscio(y, 0.855, 0.885)
tv.C *= (1 + 0.28 * velo * (1 - liscio(tv.C.mean(1), 60, 105)))[:, None]
for _ in range(2):
    tv.giunta_vicina(0.9055, chioma)
tv.C[sotto_occhio] = [58, 48, 30]
tv.salva(usc / "bc.png")
tv.rilievo(nn, str(usc / "n.png"), 2.0)
print("RESULT texel", len(x), "occhi", int(occhi.sum()), "viola", int(viola.sum()), "copertura", round(float(tv.k.mean()), 3))
