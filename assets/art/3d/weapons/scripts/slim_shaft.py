"""Assottiglia il manico di un'arma intera fino a una misura che il pugno di Wren chiude davvero.

Uso:
  blender -b --python slim_shaft.py -- <in.glb> <out.glb> --shaft 0.044 [--until 1.05] [--fade 0.18] [--head 1.0]

Il pugno di Wren si chiude attorno a circa 4,5 cm; le aste image-to-3D escono da 6 a 13 cm e la mano finiva dentro.
Lungo il manico (dal fondo fino a --until, in metri dalla presa) ogni anello si stringe attorno all'asse:
cio' che sta nel manico si scala, cio' che sporge (ganci, corde) si avvicina senza cambiare forma. Tra --until e
--until + --fade la misura torna a --head (1 = testa invariata). Lunghezza, UV e texture non cambiano.
"""
import argparse
import sys

import bpy
import numpy as np
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--shaft", type=float, required=True)
ap.add_argument("--until", type=float, required=True)
ap.add_argument("--fade", type=float, default=0.18)
ap.add_argument("--head", type=float, default=1.0)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.src)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
P = np.concatenate([np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) for o in meshes])
levels = np.arange(P[:, 2].min(), P[:, 2].max() + 0.02, 0.02)
radius = np.full(len(levels), np.nan)
for i, h in enumerate(levels):
    ring = P[np.abs(P[:, 2] - h) < 0.03][:, :2]
    if len(ring) >= 8:  # la mediana ignora ganci e corde che sporgono da un lato
        radius[i] = np.median(np.linalg.norm(ring, axis=1))
shaft = levels < args.until
typical = np.nanmedian(radius[shaft])
keep = args.shaft / 2 / typical
print("SHAFT", args.src.split("/")[-1], "diametro", round(2 * typical * 1000), "mm -> fattore", round(keep, 3))
t = np.clip((P[:, 2] - args.until) / args.fade, 0, 1)
factor = keep + (args.head - keep) * t * t * (3 - 2 * t)
r = np.linalg.norm(P[:, :2], axis=1)
edge = typical * 1.25
shrunk = np.where(r <= edge, r * factor, r - edge * (1 - factor))
P[:, :2] *= (shrunk / np.maximum(r, 1e-6))[:, None]
at = 0
for o in meshes:
    inverse = o.matrix_world.inverted()
    n = len(o.data.vertices)
    for v, p in zip(o.data.vertices, P[at:at + n]):
        v.co = inverse @ Vector(p)
    at += n
    if o.data.has_custom_normals:  # le normali vecchie seguivano la sezione larga
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
        o.select_set(False)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=0.9)
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", export_image_format="AUTO", export_animations=False)
