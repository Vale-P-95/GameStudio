"""Legge squonk.glb e ne salva vertici, facce, UV e texture nella cartella di lavoro."""

import os, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)
W = sys.argv[-1]  # cartella di lavoro
GLB = os.path.join(REPO, "assets/art/creatures/squonk/squonk.glb")
import bpy, numpy as np
from collections import Counter

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
o = [o for o in bpy.data.objects if o.type == "MESH"][0]
me = o.data
V = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", V)
V = V.reshape(-1, 3)
M = np.array(o.matrix_world)
V = V @ M[:3, :3].T + M[:3, 3]
F = np.empty(len(me.loops), np.int32)
me.loops.foreach_get("vertex_index", F)
F = F.reshape(-1, 3)
UV = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers[0].data.foreach_get("uv", UV)
UV = UV.reshape(-1, 3, 2)
for im in bpy.data.images:
    print(im.name, im.size[:])
    if "BC" in im.name:
        px = np.empty(4096 * 4096 * 4, np.float32)
        im.pixels.foreach_get(px)
        B = px.reshape(4096, 4096, 4)[..., :3]
    im.filepath_raw = f"{W}/{im.name[:14]}.png"
    im.file_format = "PNG"
    im.save()
np.savez(W + "/base.npz", V=V, F=F, UV=UV)
