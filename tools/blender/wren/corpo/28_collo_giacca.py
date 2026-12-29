"""Le facce chiare e grigie dell'orlo della giacca attorno al collo diventano cuoio.

python3 28_collo_giacca.py rig.blend W_colore.png uscita.png

Le viste approvate non mostrano l'interno del bavero: li' la texture aveva preso il grigio del fondo e sembrava strappata.
"""

import sys

import bpy
import cv2
import numpy as np

rig, entrata, uscita = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=rig)
T = cv2.imread(entrata)[..., ::-1]
S = T.shape[0]


def triangoli(o, scelta):
    uv = o.data.uv_layers[0].data
    for p in o.data.polygons:
        if scelta(p.center):
            u = np.array([uv[i].uv for i in p.loop_indices])
            yield np.c_[u[:, 0] * S, (1 - u[:, 1]) * S].round().astype(np.int32)


collo = np.zeros((S, S), np.uint8)
altri = np.zeros((S, S), np.uint8)
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("w_") or o.name[-3:] in ("_l1", "_l2"):
        continue
    if o.name.startswith(("w_borsa", "w_pendente")):  # hanno texture proprie
        continue
    giacca = o.name == "w_giacca"
    vicino = lambda c: c.z > 1.43 and abs(c.x) < 0.135  # noqa: E731
    for t in triangoli(o, lambda c: giacca and vicino(c)):
        cv2.fillPoly(collo, [t], 1)
    for t in triangoli(o, lambda c: not (giacca and vicino(c))):
        cv2.fillPoly(altri, [t], 1)
collo = (cv2.dilate(collo, np.ones((9, 9), np.uint8)) > 0) & (altri == 0)

f = T[collo].astype(np.float32)
luce = f.mean(1)
caldo = (f[:, 0] - f[:, 2]) / np.maximum(luce, 1)  # il cuoio sta intorno a 0,7, il grigio sotto 0,3
cuoio = (caldo > 0.55) & (luce > 60)
tinta = np.median(f[cuoio] / luce[cuoio, None], axis=0)
media = np.median(luce[cuoio])
peso = np.clip((0.50 - caldo) / 0.18, 0, 1) * np.clip((luce - 55) / 35, 0, 1)
# la trama resta, la chiarezza torna a quella del cuoio
nuova = tinta * (media * 0.85 + (luce - np.median(luce[peso > 0.5])) * 0.35)[:, None]
T = T.copy()
T[collo] = np.clip(f + (nuova - f) * peso[:, None], 0, 255).astype(np.uint8)
print("texel del collo", len(f), "corretti", int((peso > 0.5).sum()), "tinta", tinta.round(2), "luce", media)
cv2.imwrite(uscita, T[..., ::-1])
