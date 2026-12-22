"""Aigamuxa: occhi modellati sui piedi e interno della bocca.

Occhi: la base ha due bulbi avorio lisci sotto le palpebre dei piedi. Una calotta con lo stesso centro e raggio +2,5% li copre e
porta sclera, iride, pupilla e riflesso. Bocca: la base è aperta da guancia a guancia, quindi di profilo si vedeva lo sfondo
tra i denti; un volume scuro color gola chiude la vista. La texture della pelle non viene toccata.

Uso: blender -b --python-exit-code 1 --python 02_occhi_e_bocca.py -- aigamuxa_t.glb aigamuxa.glb T_Aigamuxa_Occhi.png
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

IN, OUT, TEX = sys.argv[sys.argv.index("--") + 1:][:3]
# centro (x, y, z in metri, Blender: -Y davanti) e raggio dei bulbi, dal fit sui triangoli avorio (errore medio 0,3 mm)
BULBI = {"R": ((-.2457, .0615, .1214), .0805), "L": ((.2434, .0651, .1113), .0884)}
APERTURA = math.radians(62)
T = 1024

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))

v, u = np.mgrid[0:T, 0:T]
u, v = (u + .5) / T * 2 - 1, (v + .5) / T * 2 - 1
r, ang = np.hypot(u, v), np.arctan2(v, u)
scl = np.array([.93, .87, .74]) * (1 - .30 * np.clip((r - .30) / .55, 0, 1))[..., None]
vene = np.clip(np.sin(ang * 23 + 1.5 * np.sin(r * 5 + ang)) - .93, 0, 1)[..., None] / .07 * np.clip((r - .48) / .3, 0, 1)[..., None]
img = scl * (1 - .5 * vene) + np.array([.72, .28, .20]) * .5 * vene
RI = .42                                                           # raggio dell'iride rispetto alla calotta
q = r / RI
fibre = .5 + .5 * np.sin(ang * 41 + 5 * np.sin(ang * 6)) * np.clip(q * 1.4, 0, 1)
t = np.clip(.95 - .62 * q + .25 * (fibre - .5) - .25 * v / RI * .6, 0, 1)[..., None]
iride = np.array([.66, .27, .04]) * (1 - t) + np.array([.97, .62, .16]) * t
bordo = np.clip((q - .80) / .16, 0, 1)[..., None]
iride = iride * (1 - bordo) + np.array([.17, .07, .03]) * bordo
pup = np.clip((.40 - q) / .035 + .5, 0, 1)[..., None]
iride = iride * (1 - pup) + np.array([.03, .02, .02]) * pup
m = np.clip((1 - q) / .04 + .5, 0, 1)[..., None]
img = img * (1 - m) + iride * m
for cx, cy, rr, k in ((-.13, .15, .075, 1), (.13, -.13, .03, .6)):
    rif = np.clip((rr - np.hypot(u - cx, v - cy)) / .012 + .5, 0, 1)[..., None] * k
    img = img * (1 - rif) + np.array([1, .97, .9]) * rif
ombra = np.clip((v - .22) / .5, 0, 1)[..., None]                  # ombra della palpebra superiore
img = img * (1 - .45 * ombra)
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new("T_Aigamuxa_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.filepath_raw = os.path.abspath(TEX)
im.file_format = "PNG"
im.save()


def materiale(nome, rough, colore=None, immagine=None):
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    if immagine:
        n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = immagine
        mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*colore, 1)
    return mat


def oggetto(nome, verts, facce, uvs, mat):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(verts, [], facce)
    lay = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        lay.data[l.index].uv = uvs[l.vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = corpo
    o.matrix_parent_inverse = corpo.matrix_world.inverted()
    return o


occhi = materiale("M_Aigamuxa_Occhi", .22, immagine=im)
for lato, (c, rag) in BULBI.items():
    s = -1 if lato == "R" else 1
    d = Vector((s * .10, -.84, .54)).normalized()                  # guarda avanti, sopra le dita
    destra = Vector((0, 0, 1)).cross(d).normalized()
    su = d.cross(destra).normalized()
    R = rag * 1.025
    vs, uv, fs = [Vector(c) + d * R], [(.5, .5)], []
    A, S = 14, 48
    for i in range(1, A + 1):
        th = APERTURA * i / A
        for k in range(S):
            a = 2 * math.pi * k / S
            e = destra * math.cos(a) + su * math.sin(a)
            vs.append(Vector(c) + (d * math.cos(th) + e * math.sin(th)) * R)
            w = .5 * math.sin(th) / math.sin(APERTURA)
            uv.append((.5 + w * math.cos(a), .5 + w * math.sin(a)))
    ix = lambda i, k: 1 + (i - 1) * S + k % S
    fs += [(0, ix(1, k), ix(1, k + 1)) for k in range(S)]
    fs += [(ix(i, k), ix(i + 1, k), ix(i + 1, k + 1), ix(i, k + 1)) for i in range(1, A) for k in range(S)]
    oggetto(f"aigamuxa_Occhio_{lato}", vs, fs, uv, occhi)

gola = materiale("M_Aigamuxa_Bocca", .75, colore=(.035, .008, .007))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=1)
b = bpy.context.object
b.data.transform(Matrix.LocRotScale(Vector((0, -.228, 1.515)), None, Vector((.088, .078, .072))))
b.name = b.data.name = "aigamuxa_Bocca"
b.data.materials.clear()
b.data.materials.append(gola)
for p in b.data.polygons:
    p.use_smooth = True
b.parent = corpo
b.matrix_parent_inverse = corpo.matrix_world.inverted()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", [o.name for o in bpy.data.objects])
