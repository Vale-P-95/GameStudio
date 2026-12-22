"""Leprecauno: il piede destro della base era una scarpa bassa; qui torna un piede in calza.

La base ha messo una scarpa anche al piede destro, mentre la tavola ne mostra una sola. La forma si leviga (tacco, suola e
linguetta spariscono) con un passaggio pesato: nullo sopra la caviglia, pieno sotto. Colore e maglia della calza si dipingono
dopo, in 02_colori.py. Le coordinate sono frazioni dell'altezza.

Uso: blender -b --python-exit-code 1 --python 01_piede_scalzo.py -- base.glb uscita.glb
"""
import os
import sys

import bpy
import numpy as np
from scipy.sparse import coo_matrix, diags

IN, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
o = max((x for x in bpy.data.objects if x.type == "MESH"), key=lambda x: len(x.data.polygons))
me, mw = o.data, np.array(o.matrix_world)
n = len(me.vertices)
co = np.empty(n * 3)
me.vertices.foreach_get("co", co)
P = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
z0 = P[:, 2].min()
H = P[:, 2].max() - z0
_, gruppo = np.unique(np.round(P / H, 6), axis=0, return_inverse=True)   # i vertici doppi delle cuciture UV si muovono insieme
gruppo = gruppo.ravel()
m = gruppo.max() + 1
Q = np.zeros((m, 3))
Q[gruppo] = P
e = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", e)
e = gruppo[e.reshape(-1, 2)]
e = e[e[:, 0] != e[:, 1]]
A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr()
A.data[:] = 1
A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
x, z = Q[:, 0] / H, (Q[:, 2] - z0) / H
peso = np.clip((.105 - z) / .035, 0, 1) * (x < -.01)
peso = (peso * peso * (3 - 2 * peso))[:, None]
sotto = peso[:, 0] > .5
alto, basso = Q[sotto].max(0), Q[sotto].min(0)
for i in range(700):
    # Taubin: due passi opposti, leviga senza sgonfiare il piede
    Q += .60 * peso * (A @ Q - Q)
    Q -= .605 * peso * (A @ Q - Q)
b2 = Q[sotto].min(0)
print("piede prima", (basso / H).round(3), "dopo", (b2 / H).round(3))
Q[:, 2] = np.where(sotto, np.maximum(Q[:, 2], z0), Q[:, 2])
P = Q[gruppo]
inv = np.linalg.inv(mw)
me.vertices.foreach_set("co", (P @ inv[:3, :3].T + inv[:3, 3]).ravel())
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.mesh.customdata_custom_splitnormals_clear()
for p in me.polygons:
    p.use_smooth = True
me.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO")
print("RESULT", int(sotto.sum()))
