"""Accessorio v3: dalla pipeline Higgsfield (Hunyuan 3D v3.1 + tools/creature_pipeline) al GLB di gioco.

Uso:
  blender -b --python prepare_accessory_v3.py -- <in.glb> <out.glb> --height 0.19 --top 0.268,0.0105,0.063 [--yaw 0]
  blender -b --python prepare_accessory_v3.py -- <in.glb> <out.glb> --length 0.45 --center 0,0.2,0.4 --roll 35

Serve a sostituire un accessorio esistente senza toccare il suo .tres: il nuovo modello prende l'altezza --height e
il centro della sua faccia superiore va nel punto --top (coordinate Blender, Z in alto), lo stesso del modello vecchio.
Cosi' l'osso e l'offset di Accessory restano validi. --yaw ruota attorno a Z (gradi) prima di posizionare.
Per un accessorio nuovo: --length (lato maggiore in metri) e --center (centro del riquadro), con --roll attorno a Y
(gradi, per portarlo in diagonale sulla schiena). Coordinate nello spazio del corpo di Wren (guarda -Y, sinistra +X)
meno la testa dell'osso: per DEF-hips (0, 0.0366, 0.74), come in build_accessories.py.
Tiene la sola LOD0, con le texture 4K cotte dalla pipeline.
"""
import argparse
import math
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--height", type=float)
ap.add_argument("--top", help="x,y,z del centro della faccia superiore")
ap.add_argument("--length", type=float, help="lato maggiore, al posto di --height")
ap.add_argument("--center", help="x,y,z del centro del riquadro, al posto di --top")
ap.add_argument("--yaw", type=float, default=0.0)
ap.add_argument("--roll", type=float, default=0.0)
ap.add_argument("--name", default="Accessory")
ap.add_argument("--cut-below", type=float, default=0.0,
                help="toglie i vertici sotto questa frazione dell'altezza (es. il laccio che pende da un cappello)")
ap.add_argument("--drop-cord", help="z,raggio: toglie il laccio color canapa sotto z ed entro raggio dall'asse (dopo il posizionamento)")
args = ap.parse_args(argv)
def vec(text):
    return Vector([float(c) for c in text.split(",")])



bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.src)
for o in list(bpy.data.objects):
    if o.type != "MESH" or "LOD" in o.name:
        bpy.data.objects.remove(o)
obj = bpy.data.objects[0]
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.data.transform(Matrix.Rotation(math.radians(args.yaw), 4, "Z"))
if args.cut_below > 0:
    import bmesh
    zs = [v.co.z for v in obj.data.vertices]
    limit = min(zs) + (max(zs) - min(zs)) * args.cut_below
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < limit], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
pts = [v.co for v in obj.data.vertices]
mn = Vector([min(p[i] for p in pts) for i in range(3)])
mx = Vector([max(p[i] for p in pts) for i in range(3)])
if args.length:
    s = args.length / max(mx - mn)
    obj.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-(mn + mx) / 2))
    obj.data.transform(Matrix.Translation(vec(args.center)) @ Matrix.Rotation(math.radians(args.roll), 4, "Y"))
else:
    s = args.height / (mx.z - mn.z)
    anchor = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z))
    obj.data.transform(Matrix.Translation(vec(args.top)) @ Matrix.Scale(s, 4) @ Matrix.Translation(-anchor))
if args.drop_cord:
    import bmesh
    import numpy as np
    zmax, rmax = (float(c) for c in args.drop_cord.split(","))
    mat = obj.data.materials[0]
    socket = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    node = socket.links[0].from_node
    while node.type != "TEX_IMAGE":  # un nodo Mix se il GLB ha un fattore di colore
        node = next(link.from_node for i in node.inputs for link in i.links)
    image = node.image
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    axis = vec(args.top or args.center)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uvl = bm.loops.layers.uv.active
    cord = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > zmax or (c.xy - axis.xy).length > rmax:
            continue
        u = sum((lp[uvl].uv for lp in f.loops), Vector((0, 0))) / len(f.loops)
        r, _, b, _ = px[int(u.y * h) % h, int(u.x * w) % w]
        if r > b * 1.05:
            cord.append(f)
    bmesh.ops.delete(bm, geom=cord, context="FACES")
    print("laccio: facce tolte", len(cord))
    bm.to_mesh(obj.data)
    bm.free()
obj.data.update()
obj.name = args.name
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_apply=True)
print("RESULT", args.out, "scala", round(s, 4))
