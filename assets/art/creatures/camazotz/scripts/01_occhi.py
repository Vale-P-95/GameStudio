"""Camazotz: occhi separati, esattamente sui bulbi della base.

La base Higgsfield ha due bulbi ambra lisci e senza pupilla. Le sfere qui sotto vengono dal fit dei triangoli ambra
(errore medio 0,2 mm): stesso centro e raggio +5% (circa 2 mm), quindi coprono il bulbo e restano sotto le palpebre della base.
La texture del volto non viene toccata.

Uso: blender -b camazotz.blend --python-exit-code 1 --python 01_occhi.py -- camazotz_occhi.blend
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

SAVE = sys.argv[sys.argv.index("--") + 1]
# centro (x, y, z in metri, Blender: -Y davanti) e raggio di ogni bulbo
BULBI = {"R": ((-0.0916, -0.2170, 1.8002), 0.0416), "L": ((0.0898, -0.2166, 1.8003), 0.0430)}
SGUARDO = (0.62, -0.78, 0.0)      # tra il fronte e l'asse del bulbo: la pupilla si legge di fronte, di 3/4 e di lato
T = 1024

v, u = np.mgrid[0:T, 0:T]
u, v = (u + .5) / T * 2 - 1, (v + .5) / T * 2 - 1
r = np.hypot(u, v)
ang = np.arctan2(v, u)
fibre = .5 + .5 * np.sin(ang * 37 + 5 * np.sin(ang * 5)) * np.clip(r * 1.6, 0, 1)
chiaro, scuro = np.array([.93, .62, .16]), np.array([.62, .30, .05])
t = np.clip(.75 - .55 * r + .22 * (fibre - .5) - .12 * v, 0, 1)[..., None]
img = scuro * (1 - t) + chiaro * t
bordo = np.clip((r - .74) / .16, 0, 1)[..., None]
img = img * (1 - bordo) + np.array([.13, .06, .03]) * bordo
meta = .15 * np.clip(1 - (np.abs(v) / .62) ** 2, 0, 1)            # pupilla verticale a mandorla
pup = np.clip((meta - np.abs(u)) / .02 + .5, 0, 1)[..., None] * (np.abs(v) < .62)[..., None]
alone = np.clip((meta + .07 - np.abs(u)) / .07, 0, 1)[..., None] * (np.abs(v) < .66)[..., None]
img = img * (1 - .45 * alone)
img = img * (1 - pup) + np.array([.03, .02, .02]) * pup
rifl = np.clip((.11 - np.hypot(u + .24, v - .30)) / .02, 0, 1)[..., None]
img = img * (1 - rifl) + np.array([1, .97, .9]) * rifl
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new("T_Camazotz_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.filepath_raw = os.path.join(os.path.dirname(os.path.abspath(SAVE)), "T_Camazotz_Occhi.png")
im.file_format = "PNG"
im.save()

mat = bpy.data.materials.new("M_Camazotz_Occhi")
mat.use_nodes = True
nt = mat.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = im
bsdf = nt.nodes["Principled BSDF"]
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = .28

for lato, (c, rag) in BULBI.items():
    s = -1 if lato == "R" else 1
    d = Vector((s * SGUARDO[0], SGUARDO[1], SGUARDO[2])).normalized()
    destra = Vector((0, 0, 1)).cross(-d).normalized() * -1        # asse u visto da chi guarda l'occhio
    su = destra.cross(d).normalized()
    if su.z < 0:
        su, destra = -su, -destra
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=rag * 1.05, location=c)
    o = bpy.context.object
    o.name = o.data.name = f"camazotz_Occhio_{lato}"
    uv = o.data.uv_layers[0].data
    for l in o.data.loops:
        n = o.data.vertices[l.vertex_index].co.normalized()
        # proiezione sull'asse dello sguardo; dietro l'equatore si ferma sul bordo scuro
        k = Vector((n.dot(destra), n.dot(su)))
        if n.dot(d) < 0:
            k = k.normalized() if k.length > 1e-6 else Vector((1, 0))
        k *= .98
        uv[l.index].uv = (.5 + .5 * k.x, .5 + .5 * k.y)
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
print("RESULT {}")
