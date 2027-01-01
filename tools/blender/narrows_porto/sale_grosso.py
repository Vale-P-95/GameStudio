"""La texture del sale grosso: cristalli di 3-7 mm, ognuno con la sua faccia girata a caso. Una ripetizione copre 35 cm.

    python3 sale_grosso.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

LATO, CRISTALLI = 1024, 5200
USCITA = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_porto/interni"
caso = np.random.default_rng(7)
semi = caso.random((CRISTALLI, 2))
Y, X = np.mgrid[0:LATO, 0:LATO] / LATO
(vicino, secondo), chi = (lambda r: (np.moveaxis(r[0], -1, 0), r[1][..., 0]))(cKDTree(semi, boxsize=1).query(np.stack([X, Y], -1), k=2))
d = np.stack([X, Y], -1) - semi[chi]
d -= np.round(d)
pende, alto = caso.normal(0, 0.55, (CRISTALLI, 2)), caso.random(CRISTALLI) ** 1.4
fessura = np.clip((secondo - vicino) * LATO / 3.2, 0, 1)  # il buio fra un cristallo e l'altro
onde = gaussian_filter(caso.normal(size=(LATO, LATO)), 42, mode="wrap")
onde /= onde.std()
n = np.stack([pende[chi, 0] + d[..., 0] * 26, pende[chi, 1] + d[..., 1] * 26, np.ones((LATO, LATO))], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n[..., 1] *= -1
grigio = (0.80 + 0.19 * alto[chi]) * (0.72 + 0.28 * fessura) + 0.025 * onde
umido = np.clip(onde - 0.6, 0, 1)[..., None] * 0.10  # dove ha preso acqua
colore = grigio[..., None] * np.array([0.985, 0.985, 0.975]) * (1 - umido * (0.6, 0.8, 1.2))
orm = np.stack([0.55 + 0.45 * fessura * (0.6 + 0.4 * alto[chi]), 0.22 + 0.5 * caso.random(CRISTALLI)[chi], np.zeros((LATO, LATO))], -1)
for nome, q in (("colore", colore), ("normali", n * 0.5 + 0.5), ("orm", orm)):
    Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype("u1")).resize((512, 512), Image.LANCZOS).save(USCITA / f"sale_grosso_{nome}.webp", quality=92, method=6)
