"""Fata tonda: liscia la cresta che la base aveva lasciato lungo la mascella e la piega del sorriso e distende i triangoli piegati.

Uso: python 01_mascella.py entrata.glb uscita.glb
"""
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[5] / "tools/creature_pipeline"))
from pieghe import Glb  # noqa: E402
from texel import liscio  # noqa: E402

g = Glb(sys.argv[1])
H = np.ptp(g.v[:, 1])
x, y, z = ((g.v - [(g.v[:, 0].max() + g.v[:, 0].min()) / 2, g.v[:, 1].min(), (g.v[:, 2].max() + g.v[:, 2].min()) / 2]) / H).T
peso = liscio(np.abs(x), 0.055, 0.070) * liscio(y, 0.680, 0.695) * (1 - liscio(y, 0.775, 0.790)) * liscio(z, 0.026, 0.036) * (1 - liscio(z, 0.085, 0.100))
g.liscia(peso, giri=60, mu=-0.2)
# piega del sorriso: tra guancia e mento la base aveva creste fitte che facevano un'ombra sgranata
sorriso = liscio(np.abs(x), 0.040, 0.056) * liscio(y, 0.690, 0.712) * (1 - liscio(y, 0.752, 0.772)) * liscio(z, 0.040, 0.060)
g.liscia(sorriso, giri=70, mu=-0.35)
print("RESULT vertici", int((peso > 0).sum()), "facce piegate", g.distendi(), "spostati", g.salva(sys.argv[2]))
