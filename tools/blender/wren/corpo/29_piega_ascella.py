"""Piega dietro l'ascella della giacca: a braccio alzato la mappa normale, nata per il braccio basso, la rendeva nera.

La mappa si spiana solo lungo la piega (circa 5 x 10 x 12 cm per lato); colore e forma non cambiano.
Uso: python3 29_piega_ascella.py rig.blend W_normale_prima.png W_normale_dopo.png"""

import sys

import bpy
import cv2
import numpy as np

CENTRO, RAGGI = (0.172, 0.100, 1.315), (0.025, 0.050, 0.062)

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
me = bpy.data.objects["w_giacca"].data
uv = np.array([d.uv for d in me.uv_layers.active.data])
nor = cv2.imread(sys.argv[2]).astype("f4")
N = nor.shape[0]
zona = np.zeros((N, N), "u1")
for p in me.polygons:
    c = p.center
    if sum(((v - m) / r) ** 2 for v, m, r in zip((abs(c.x), c.y, c.z), CENTRO, RAGGI)) < 1:
        q = (uv[list(p.loop_indices)] * (1, -1) + (0, 1)) * N
        cv2.fillConvexPoly(zona, np.round(q).astype("i4"), 1)
w = cv2.GaussianBlur(cv2.dilate(zona, np.ones((9, 9))).astype("f4"), (0, 0), 3)[..., None]
print("texel spianati", int((w > 0.5).sum()), "su", N * N)
cv2.imwrite(sys.argv[3], np.clip(nor * (1 - w) + np.array((255, 128, 128)) * w, 0, 255).astype("u1"))
