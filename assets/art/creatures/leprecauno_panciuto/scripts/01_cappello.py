"""Leprecauno panciuto: chiude i due buchi che la base aveva lasciato sul davanti del cappello e distende i triangoli piegati.

Uso: python 01_cappello.py entrata.glb uscita.glb
"""
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[5] / "tools/creature_pipeline"))
from pieghe import Glb  # noqa: E402

BUCHI = ((-0.0655, 0.951, 0.018), (0.080, 0.962, 0.006))             # x, altezza e raggio, in altezze della creatura
g = Glb(sys.argv[1])
H = np.ptp(g.v[:, 1])
p = g.v / H
xm = (p[:, 0].max() + p[:, 0].min()) / 2
r = np.min([np.hypot(p[:, 0] - xm - a, p[:, 1] - b) / raggio for a, b, raggio in BUCHI], 0)
dentro = (r < 1) & (p[:, 2] > 0)
g.liscia(dentro.astype(float), giri=400, mu=0)                       # la tasca si spiana sul bordo che la circonda
print("RESULT vertici dei buchi", int(dentro.sum()), "facce piegate", g.distendi(), "spostati", g.salva(sys.argv[2]))
