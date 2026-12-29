"""Quattro ossa per i capelli: fronte, lati, nuca. La radice resta ferma sulla testa, si muovono solo le punte.

python3 26_capelli_ossa.py rig.blend uscita.blend

Ogni ciocca segue una sola direzione, quella della sua punta, quindi non si torce.
"""

import sys

import bpy
import numpy as np
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

LATI = {"F": 0, "L": 90, "B": 180, "R": -90}  # gradi dal davanti (-Y) verso la sinistra di Wren (+X)
MASSIMO = 0.9

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scala = rig.data.get("scala_corpo", 1.0) / 1.05938
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for nome, gradi in LATI.items():
    b = rig.data.edit_bones.new(f"DEF-capelli.{nome}")
    a = np.radians(gradi)
    b.head = Vector((0, 0.0, 1.745)) * scala
    b.tail = b.head + Vector((np.sin(a) * 0.09, -np.cos(a) * 0.09, 0)) * scala
    b.roll = 0
    b.parent = rig.data.edit_bones["DEF-head"]
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("wren_capelli"):
        continue
    me, n = o.data, len(o.data.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    lati = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", lati)
    lati = lati.reshape(-1, 2)
    quante, ciocca = connected_components(coo_matrix((np.ones(len(lati)), (lati[:, 0], lati[:, 1])), (n, n)))
    vertice = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vertice)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers["UV"].data.foreach_get("uv", uv)
    v = np.zeros(n)
    v[vertice] = uv.reshape(-1, 2)[:, 1]
    lungo = (1 - v) / 0.95  # 0 alla radice, 1 alla punta
    pesi = {k: np.zeros(n) for k in LATI}
    ordine = np.argsort(ciocca, kind="stable")
    for i in np.split(ordine, np.cumsum(np.bincount(ciocca))[:-1]):
        punta, radice = co[i[lungo[i].argmax()]], co[i[lungo[i].argmin()]]
        quanto = np.clip(np.linalg.norm(punta - radice) / (0.085 * scala), 0.25, 1)
        az = np.degrees(np.arctan2(punta[0], -(punta[1] - 0.0)))
        t = np.clip(lungo[i], 0, 1)
        corsa = MASSIMO * quanto * t * t * (3 - 2 * t)
        for k, g in LATI.items():
            d = abs((az - g + 180) % 360 - 180)
            if d < 90:
                pesi[k][i] = corsa * np.cos(np.radians(d)) ** 2
    testa = o.vertex_groups["DEF-head"]
    gruppi = {k: o.vertex_groups.new(name=f"DEF-capelli.{k}") for k in LATI}
    resto = 1 - sum(pesi.values())
    for i in range(n):
        testa.add([i], float(resto[i]), "REPLACE")
        for k in LATI:
            if pesi[k][i] > 0.004:
                gruppi[k].add([i], float(pesi[k][i]), "REPLACE")
    print(o.name, "ciocche", quante, "peso medio alle punte", round(float((1 - resto)[lungo > 0.9].mean()), 2))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)
