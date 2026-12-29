"""La sagoma leggera di una stanza: la vedono solo le luci, che ne disegnano l'ombra al posto della maglia vera.

    python ombra_stanza.py STANZA.blend USCITA.glb

Il fuoco ridisegna la sua ombra a ogni fotogramma, sei volte: 400 mila triangoli lì non si vedono e si pagano.
Si snellisce ogni materiale per conto suo, e si misura di quanto la sagoma si scosta dalla maglia vera.
"""
import sys

import bpy
import bmesh  # noqa: I001  dopo bpy, che lo porta con sé
import numpy as np
from mathutils.bvhtree import BVHTree

RESTA = {"corda": 0.22, "panno": 0.20, "coccio": 0.18, "ferro": 0.25, "pesce": 0.15, "vernice": 1.0, "pietra": 1.0}  # quota dei triangoli
RESTO = 0.32
POCHI = 500  # sotto queste facce non conviene togliere nulla
SOTTO = ("assi",)  # il pavimento sta sotto a tutto: non fa ombra su niente
NIENTE = ("RimessaStruttura",)  # qui i muri e il pavimento hanno già la sagoma del porto (Ombra_Rimessa)
SCARTO = 0.006  # oltre questi metri fra sagoma e maglia si vedrebbero macchie sulle superfici


def sagoma(o):
    pezzi = []
    for i, m in enumerate(o.data.materials):
        nome = m.name.split(".")[0]
        if nome in SOTTO:
            continue
        nuovo = o.data.copy()
        nuovo.materials.clear()
        c = bpy.data.objects.new(f"{o.name}_{nome}", nuovo)
        bpy.context.scene.collection.objects.link(c)
        quali = np.empty(len(o.data.polygons), int)
        o.data.polygons.foreach_get("material_index", quali)
        b = bmesh.new()
        b.from_mesh(nuovo)
        b.faces.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[f for f, q in zip(b.faces, quali) if q != i], context="FACES")
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        b.to_mesh(nuovo)
        b.free()
        if not nuovo.polygons:
            continue
        vera = BVHTree.FromPolygons([v.co for v in nuovo.vertices], [p.vertices for p in nuovo.polygons])
        d = c.modifiers.new("d", "DECIMATE")
        d.ratio = RESTA.get(nome, RESTO) if len(nuovo.polygons) > POCHI else 1.0
        fatto = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        c.modifiers.clear()
        c.data = fatto
        fuori = np.array([vera.find_nearest(p.center)[3] for p in fatto.polygons])
        lati = sum(len(p.vertices) - 2 for p in fatto.polygons)
        p99 = np.percentile(fuori, 99)
        print(f"{c.name:26s} {lati:6d} triangoli  scarto 99% {p99 * 1000:.1f} mm", "<<<" if p99 > SCARTO else "", flush=True)
        pezzi.append(c)
    return pezzi


if __name__ == "__main__":
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    vere = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(("Fuori", "sonde")) and not o.name.endswith(NIENTE)]
    pezzi = [c for o in vere for c in sagoma(o)]
    bpy.ops.object.select_all(action="DESELECT")
    for c in pezzi:
        c.select_set(True)
    bpy.context.view_layer.objects.active = pezzi[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = "Ombra"
    m = bpy.data.materials.new("ombra")
    m.use_backface_culling = False
    o.data.materials.clear()
    o.data.materials.append(m)
    for strato in list(o.data.uv_layers):
        o.data.uv_layers.remove(strato)
    for tinta in list(o.data.color_attributes):
        o.data.color_attributes.remove(tinta)
    for f in o.data.polygons:
        f.use_smooth = True
        f.material_index = 0
    o.data.validate()
    print("Ombra", sum(len(f.vertices) - 2 for f in o.data.polygons), "triangoli")
    bpy.ops.export_scene.gltf(filepath=sys.argv[2], export_format="GLB", export_yup=True, use_selection=True, export_normals=False)
