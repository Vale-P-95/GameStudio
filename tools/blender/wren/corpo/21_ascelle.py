"""Ascelle della giacca: il modello di partenza li' era nero (superficie mai vista dalla tavola). Ridipinge i texel scuri col cuoio vicino.

Uso: python3 21_ascelle.py rig.blend texture_prima/ texture_dopo/"""

import sys

import bpy
import cv2
import numpy as np

N = 4096
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
prima, dopo = sys.argv[2:4]
me = bpy.data.objects["w_giacca"].data
fodera = np.zeros(len(me.polygons), int)
me.attributes["fodera"].data.foreach_get("value", fodera)
uv = np.array([d.uv for d in me.uv_layers.active.data])
col, nor, orm = (cv2.imread(prima + n + ".png").astype("f4") for n in ("W_colore", "W_normale", "W_orm"))
zona, cuoio = np.zeros((N, N), "f4"), np.zeros((N, N), "u1")
for p in me.polygons:
    if fodera[p.index]:
        continue
    c = p.center
    q = np.round((np.array([uv[i] for i in p.loop_indices]) * (1, -1) + (0, 1)) * N).astype("i4")
    # distanza dal cavo dell'ascella, in un ellissoide
    d = np.sqrt(((abs(c.x) - .17) / .06) ** 2 + ((c.y - .055) / .10) ** 2 + ((c.z - 1.25) / .065) ** 2)
    w = np.clip((1.45 - d) / .35, 0, 1)
    if w > 0:
        cv2.fillConvexPoly(zona, q, float(w), cv2.LINE_8)
    cv2.fillConvexPoly(cuoio, q, 1, cv2.LINE_8)
zona = cv2.GaussianBlur(cv2.dilate(zona, np.ones((9, 9))), (0, 0), 3)
luce = cv2.GaussianBlur(col.mean(2), (0, 0), 2.5)
W = zona * np.clip((82 - luce) / 22, 0, 1)
W = cv2.GaussianBlur(cv2.dilate(W, np.ones((7, 7))), (0, 0), 2.5)[..., None]
buoni = (zona > .5) & (luce > 88) & (cuoio > 0)
tinta = np.median(col[buoni], 0)
print("zona", int((zona > .5).sum()), "ridipinti", int((W > .5).sum()), "cuoio", tinta[::-1])
r = np.random.default_rng(3)
grana = sum(a * cv2.resize(r.normal(0, 1, (N // k, N // k)).astype("f4"), (N, N), interpolation=cv2.INTER_CUBIC) for k, a in ((2, 3.), (8, 3.), (48, 4.)))
col = col * (1 - W) + (tinta * .93 + grana[..., None] * (.8, .95, 1.05)) * W
nor = nor * (1 - W) + (cv2.GaussianBlur(nor, (0, 0), 9) * .4 + np.array((255, 128, 128)) * .6) * W
orm = orm * (1 - W) + np.median(orm[buoni], 0) * W
for n, a in (("W_colore", col), ("W_normale", nor), ("W_orm", orm)):
    cv2.imwrite(dopo + n + ".png", np.clip(a, 0, 255).astype("u1"))
