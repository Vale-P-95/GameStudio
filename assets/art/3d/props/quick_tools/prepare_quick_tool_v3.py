"""Oggetto rapido v3: dalla pipeline Higgsfield (Hunyuan 3D v3 + tools/creature_pipeline) al GLB di gioco.

Uso:
  blender -b --python prepare_quick_tool_v3.py -- <in.glb> <out.glb> --size 0.29

Stesse convenzioni di v1 e v2: oggetto centrato sull'origine (il centro del pugno di Wren, presa della mano libera
di EquipmentRig) e lato maggiore lungo --size metri. Tiene la sola LOD0, con le texture cotte della pipeline.
"""
import argparse
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--size", type=float, required=True)
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.src)
for o in list(bpy.data.objects):
    if o.type != "MESH" or "LOD" in o.name:
        bpy.data.objects.remove(o)
obj = bpy.data.objects[0]
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
pts = [v.co for v in obj.data.vertices]
mn = Vector([min(p[i] for p in pts) for i in range(3)])
mx = Vector([max(p[i] for p in pts) for i in range(3)])
s = args.size / max(mx - mn)
obj.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-(mn + mx) / 2))
obj.data.update()
obj.name = "Tool"
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_apply=True)
print("RESULT", args.out, round(s, 4))
