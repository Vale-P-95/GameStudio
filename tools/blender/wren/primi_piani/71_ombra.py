"""Corpo leggero solo per le ombre delle lanterne: un pezzo unico, opaco, con lo stesso scheletro e gli stessi pesi.

Nasce dalle versioni lontane (`_l2`), fuse insieme e strette verso l'interno, cosi' non sporca Wren di ombre su se' stesso.
Le ciocche si assottigliano: li' la trasparenza non c'e' piu' e a larghezza piena la chioma farebbe un'ombra gonfia.

Uso: python3 71_ombra.py con_lod.blend uscita.blend
"""

import sys


import bpy  # prima di bmesh, che esiste solo dopo
import bmesh
import numpy as np

DENTRO = 0.002  # metri: quanto rientra la superficie
CIOCCA = 0.6  # larghezza tenuta dalle ciocche
FUORI = ("wren_occhio", "w_colletto_camicia")  # non cambiano la sagoma

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
pezzi = []
for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_l2") and not o.name.startswith(FUORI)]:
    n = o.copy()
    n.data = o.data.copy()
    n.name = "ombra_" + o.name
    bpy.context.scene.collection.objects.link(n)
    me = n.data
    if not o.name.startswith("wren_capelli"):  # senza saldare i bordi, rientrando si aprirebbero fessure di luce
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0003)
        bm.to_mesh(me)
        bm.free()
    P = np.array([v.co for v in me.vertices])
    if o.name.startswith("wren_capelli"):
        coppia = np.arange(len(P)) ^ 1  # ogni anello ha due vertici, uno dopo l'altro
        centro = (P + P[coppia]) / 2
        larghe = np.linalg.norm(P - P[coppia], axis=1)
        print(f"ciocche larghe in media {larghe.mean() * 1000:.1f} mm, massimo {larghe.max() * 1000:.1f}")
        P = centro + (P - centro) * CIOCCA
    else:
        P -= np.array([v.normal for v in me.vertices]) * DENTRO
    me.vertices.foreach_set("co", P.astype("f4").ravel())
    if me.shape_keys:
        n.shape_key_clear()
    for c in list(me.color_attributes):
        me.color_attributes.remove(c)
    for u in list(me.uv_layers):
        me.uv_layers.remove(u)
    me.materials.clear()
    pezzi.append(n)
bpy.ops.object.select_all(action="DESELECT")
for n in pezzi:
    n.hide_set(False)
    n.select_set(True)
bpy.context.view_layer.objects.active = pezzi[0]
bpy.ops.object.join()
ombra = bpy.context.view_layer.objects.active
ombra.name = ombra.data.name = "OmbraWren"
print("ombra:", sum(len(p.vertices) - 2 for p in ombra.data.polygons), "triangoli,", len(ombra.vertex_groups), "ossa,", [m.type for m in ombra.modifiers], ombra.parent.name)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
