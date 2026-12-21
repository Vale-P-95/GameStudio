"""Accessorio v3: dalla pipeline Higgsfield (Hunyuan 3D v3.1 + tools/creature_pipeline) al GLB di gioco.

Uso:
  blender -b --python prepare_accessory_v3.py -- <in.glb> <out.glb> --height 0.19 --top 0.268,0.0105,0.063 [--yaw 0]

Serve a sostituire un accessorio esistente senza toccare il suo .tres: il nuovo modello prende l'altezza --height e
il centro della sua faccia superiore va nel punto --top (coordinate Blender, Z in alto), lo stesso del modello vecchio.
Cosi' l'osso e l'offset di Accessory restano validi. --yaw ruota attorno a Z (gradi) prima di posizionare.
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
ap.add_argument("--height", type=float, required=True)
ap.add_argument("--top", required=True, help="x,y,z del centro della faccia superiore")
ap.add_argument("--yaw", type=float, default=0.0)
ap.add_argument("--name", default="Accessory")
args = ap.parse_args(argv)
top = Vector([float(c) for c in args.top.split(",")])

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
pts = [v.co for v in obj.data.vertices]
mn = Vector([min(p[i] for p in pts) for i in range(3)])
mx = Vector([max(p[i] for p in pts) for i in range(3)])
s = args.height / (mx.z - mn.z)
anchor = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z))
obj.data.transform(Matrix.Translation(top) @ Matrix.Scale(s, 4) @ Matrix.Translation(-anchor))
obj.data.update()
obj.name = args.name
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_apply=True)
print("RESULT", args.out, "scala", round(s, 4))
