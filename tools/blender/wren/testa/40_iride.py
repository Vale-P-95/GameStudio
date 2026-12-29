"""40_iride.py: iride verso la tavola. Nocciola oliva, meta' bassa illuminata, pupilla piu' grande, ombra della palpebra sul bianco.

Uso: python3 40_iride.py f_occhio_t.png f_occhio_v.png
"""

import sys

import cv2
import numpy as np

e = cv2.imread(sys.argv[1]).astype("f4")[..., ::-1]
lato = e.shape[0]
y, x = np.mgrid[:lato, :lato]
q = np.hypot(x - lato / 2 + 0.5, y - lato / 2 + 0.5) / lato * 4  # 1 = bordo dell'iride
v = (lato / 2 - y) / lato * 2  # -1 in basso, 1 in alto
dentro = np.clip((1.02 - q) / 0.06, 0, 1)[..., None]
grigio = e.mean(-1, keepdims=True)
c = (grigio + (e - grigio) * 0.80) * np.array([0.86, 0.83, 0.72])  # nocciola oliva, meno arancio
# la luce attraversa l'iride e ne schiarisce la parte bassa
c *= (1 + 0.34 * np.exp(-(((q - 0.62) / 0.24) ** 2)) * np.clip(0.5 - v / 0.5, 0, 1))[..., None]
anello = np.clip((q - 0.80) / 0.2, 0, 1) * (q < 1)
c *= (1 + anello * 0.25)[..., None]
c *= np.clip((q - 0.31) / 0.06, 0.12, 1)[..., None]  # pupilla
o = e * (1 - dentro) + c * dentro
s = np.clip((v - 0.10) / 0.38, 0, 1)
s = s * s * (3 - 2 * s)
o *= 1 - s[..., None] * np.array([0.46, 0.52, 0.54])  # ombra della palpebra e delle ciglia
o *= 1 - ((1 - dentro[..., 0]) * 0.10)[..., None] * np.array([0.8, 1, 1.1])
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255)[..., ::-1].astype("u1"))
