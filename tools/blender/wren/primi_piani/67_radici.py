"""Assottiglia la radice delle ciocche che nascono allo scoperto (dietro le orecchie, tempie, nuca): larghe e tagliate
nette sembravano toppe nere e piatte sulla pelle. Dove la chioma copre la radice non cambia niente.

Uso: python3 67_radici.py ingresso.blend uscita.blend luce_per_vertice.npy
"""

import sys

import bpy  # isort: skip  (va prima di bmesh)
import bmesh
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SCOPERTA = 0.10  # luce del cielo sulla radice, 0-1: sopra, la radice si vede
LARGA = 0.0022  # metri: le ciocche gia' sottili restano cosi'
DIETRO = ((0.066, 0.090), (0.004, 0.028), (1.675, 1.700))  # |x|, y, z: la pelle nuda dietro il padiglione
TOPPA = 0.0038  # metri: una ciocca che nasce qui e parte cosi' larga e' una toppa, si toglie
LUNGA = 0.22  # quota della ciocca, dalla radice, su cui si allarga

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
me = bpy.data.objects["wren_capelli"].data
n = len(me.vertices)
luce = np.load(sys.argv[3]).mean(1)
P = np.array([v.co for v in me.vertices])
E = np.array([e.vertices for e in me.edges])
quante, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)))
v = np.zeros(n)
v[[c.vertex_index for c in me.loops]] = [d.uv[1] for d in me.uv_layers["UV"].data]
ordine = np.argsort(lab, kind="stable")
tagli = np.searchsorted(lab[ordine], np.arange(quante + 1))
fatte = 0
via = []
for i in range(quante):
    vs = ordine[tagli[i] : tagli[i + 1]]
    cima = v[vs].max()
    radice = vs[v[vs] > cima - 2e-5]
    vicino = vs[v[vs] > cima - 0.17]
    largo = np.linalg.norm(P[radice].max(0) - P[radice].min(0))
    nasce = P[radice].mean(0) * (np.sign(P[radice].mean(0)[0]), 1, 1)
    if cima > 0.9 and largo > TOPPA and all(a < q < b for q, (a, b) in zip(nasce, DIETRO)):
        via += vs.tolist()
        continue
    if cima < 0.9 or largo < LARGA or luce[vicino].max() < SCOPERTA:
        continue
    for q in np.unique(v[vs].round(5)):
        s = (cima - q) / LUNGA
        if s >= 1:
            continue
        giro = vs[np.abs(v[vs] - q) < 2e-5]
        centro = P[giro].mean(0)
        P[giro] = centro + (P[giro] - centro) * (0.12 + 0.88 * s**0.8)
    fatte += 1
me.vertices.foreach_set("co", P.astype("f4").ravel())
b = bmesh.new()
b.from_mesh(me)
b.verts.ensure_lookup_table()
bmesh.ops.delete(b, geom=[b.verts[i] for i in via], context="VERTS")
b.to_mesh(me)
b.free()
me.update()
print(f"radici: {fatte} ciocche assottigliate su {quante}, tolti {len(via)} vertici di toppe")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
