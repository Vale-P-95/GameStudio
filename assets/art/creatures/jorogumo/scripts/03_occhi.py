"""Jorōgumo: gli otto occhi neri e lucidi del ragno, modellati a parte.

I due grandi stanno nelle orbite della base; i sei piccoli si appoggiano al capo con un raggio dal davanti, tre per lato.
Le coordinate sono nelle unità della base e si riportano sul modello finito con i limiti del corpo. Il volto della donna ha gli
occhi chiusi: palpebre e ciglia sono già nella base.

Uso: blender -b --python-exit-code 1 --python 03_occhi.py -- jorogumo_t.glb jorogumo.glb [segmenti=32]
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

arg = sys.argv[sys.argv.index("--") + 1:]
IN, OUT, SEG = arg[0], arg[1], int(arg[2]) if len(arg) > 2 else 32
ALTA = .46641808                                                   # altezza della base: il modello finito è alto 1,75 m
OCCHI = [("Grande", .0256, .1620, .0152), ("Alto", .0095, .1845, .0050), ("Lato", .0430, .1800, .0056), ("Basso", .0475, .1600, .0042)]
T = 512

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
mw = corpo.matrix_world
P = [mw @ v.co for v in corpo.data.vertices]
bvh = BVHTree.FromPolygons(P, [p.vertices[:] for p in corpo.data.polygons])
z0 = min(p.z for p in P)
k = (max(p.z for p in P) - z0) / ALTA

# occhio di ragno: nero bluastro, alone più chiaro in basso e due riflessi, letto da davanti
v, u = np.mgrid[0:T, 0:T]
u, v = (u + .5) / T * 2 - 1, (v + .5) / T * 2 - 1
r = np.hypot(u, v)
img = np.array([.022, .022, .035]) + np.clip((r - .35) / .6, 0, 1)[..., None] * np.clip(.35 - v, 0, 1)[..., None] * np.array([.10, .13, .24])
bordo = np.clip((r - .86) / .1, 0, 1)[..., None]
img = img * (1 - bordo) + np.array([.05, .035, .04]) * bordo
for cx, cy, rr, q in ((-.30, .36, .17, 1), (.32, -.34, .07, .45)):
    rif = np.clip((rr - np.hypot(u - cx, (v - cy) * 1.15)) / .03 + .5, 0, 1)[..., None] * q
    img = img * (1 - rif) + np.array([.93, .95, 1]) * rif
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new("T_Jorogumo_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.pack()
mat = bpy.data.materials.new("M_Jorogumo_Occhi")
mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Roughness"].default_value = .12
n = mat.node_tree.nodes.new("ShaderNodeTexImage")
n.image = im
mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])

for nome, x, z, rag in OCCHI:
    for s in (-1, 1):
        o0 = Vector((s * x * k, -3, z0 + z * k))
        pos, nor, _, _ = bvh.ray_cast(o0, Vector((0, 1, 0)))
        R = rag * k
        # normale media attorno al punto, per non seguire una singola faccia
        nor = sum((bvh.ray_cast(o0 + Vector((a * R * .6, 0, c * R * .6)), Vector((0, 1, 0)))[1] for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))), nor).normalized()
        c = pos - nor * R * (.55 if nome == "Grande" else .30)
        d = (nor * .5 + Vector((0, -1, .1)) * .5).normalized()
        destra = Vector((0, 0, 1)).cross(d).normalized()
        su = d.cross(destra).normalized()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=SEG, ring_count=SEG * 5 // 8, radius=R, location=c)
        o = bpy.context.object
        o.name = o.data.name = f"jorogumo_Occhio_{nome}_{'R' if s < 0 else 'L'}"
        uv = o.data.uv_layers[0].data
        for l in o.data.loops:
            m = o.data.vertices[l.vertex_index].co.normalized()
            q = Vector((m.dot(destra), m.dot(su)))
            if m.dot(d) < 0:
                q = q.normalized() if q.length > 1e-6 else Vector((1, 0))
            uv[l.index].uv = (.5 + .49 * q.x, .5 + .49 * q.y)
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = True
        mondo = o.matrix_world.copy()
        o.parent = corpo
        o.matrix_parent_inverse = mw.inverted()
        o.matrix_world = mondo
        print("occhio", o.name, [round(q, 3) for q in c], round(R, 4))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", len(bpy.data.objects))
