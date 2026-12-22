"""Nue: occhi e zanne modellati a parte.

Occhi: sfere con lo stesso centro dei bulbi ambra della base (fit sui triangoli, errore medio 0,15 mm) e raggio +10%.
Zanne: nelle viste date al generatore sono state tolte, perché due viste diverse le facevano uscire doppie. Qui due zanne grandi
scendono dagli angoli della bocca e due piccole salgono dal labbro inferiore, come nella tavola. Il punto di attacco si trova con
un raggio dal davanti sulla pelle.

Uso: blender -b --python-exit-code 1 --python 02_occhi_e_zanne.py -- nue_t.glb nue.glb T_Nue_Occhi.png
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

IN, OUT, TEX = sys.argv[sys.argv.index("--") + 1:][:3]
BULBI = {"R": ((-.0387, -.5822, .8061), .0275), "L": ((.0778, -.5818, .8073), .0276)}
MEZZO = .0195                                                      # il volto è centrato qui, non su x = 0
# x dal centro, z (altezza) dell'attacco, x e z della punta, raggio alla base
ZANNE = {"Grande": (.0800, .6530, .0930, .5880, .0100), "Piccola": (.0610, .6390, .0540, .6720, .0062)}
T = 1024

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
mw = corpo.matrix_world
bvh = BVHTree.FromPolygons([mw @ v.co for v in corpo.data.vertices], [p.vertices[:] for p in corpo.data.polygons])

v, u = np.mgrid[0:T, 0:T]
u, v = (u + .5) / T * 2 - 1, (v + .5) / T * 2 - 1
r, ang = np.hypot(u, v), np.arctan2(v, u)
fibre = .5 + .5 * np.sin(ang * 43 + 5 * np.sin(ang * 6)) * np.clip(r * 1.5, 0, 1)
t = np.clip(1.0 - .75 * r + .22 * (fibre - .5) - .18 * v, 0, 1)[..., None]
img = np.array([.74, .33, .05]) * (1 - t) + np.array([1.0, .74, .22]) * t
bordo = np.clip((r - .80) / .14, 0, 1)[..., None]
img = img * (1 - bordo) + np.array([.15, .06, .04]) * bordo
alone = np.clip((.40 - r) / .12, 0, 1)[..., None]
img = img * (1 - .5 * alone) + np.array([.45, .16, .03]) * .5 * alone
pup = np.clip((.25 - r) / .02 + .5, 0, 1)[..., None]
img = img * (1 - pup) + np.array([.03, .02, .02]) * pup
for cx, cy, rr, k in ((-.20, .24, .10, 1), (.20, -.22, .04, .55)):
    rif = np.clip((rr - np.hypot(u - cx, v - cy)) / .015 + .5, 0, 1)[..., None] * k
    img = img * (1 - rif) + np.array([1, .97, .9]) * rif
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new("T_Nue_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.filepath_raw = os.path.abspath(TEX)
im.file_format = "PNG"
im.save()


def materiale(nome, rough, immagine=None):
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    if immagine:
        n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = immagine
        mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])
    return mat


def aggiungi(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    mondo = o.matrix_world.copy()
    o.parent = corpo
    o.matrix_parent_inverse = mw.inverted()
    o.matrix_world = mondo


occhi = materiale("M_Nue_Occhi", .22, im)
for lato, (c, rag) in BULBI.items():
    s = -1 if lato == "R" else 1
    d = Vector((s * .12, -1, -.02)).normalized()
    destra = Vector((0, 0, 1)).cross(d).normalized()
    su = d.cross(destra).normalized()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=rag * 1.10, location=c)
    o = bpy.context.object
    o.name = o.data.name = f"nue_Occhio_{lato}"
    uv = o.data.uv_layers[0].data
    for l in o.data.loops:
        n = o.data.vertices[l.vertex_index].co.normalized()
        k = Vector((n.dot(destra), n.dot(su)))
        if n.dot(d) < 0:
            k = k.normalized() if k.length > 1e-6 else Vector((1, 0))
        k *= .98
        uv[l.index].uv = (.5 + .5 * k.x, .5 + .5 * k.y)
    aggiungi(o, occhi)

# palpebra superiore: un guscio sopra l'occhio, inclinato verso il naso, per lo sguardo severo della tavola
A = 128
g = np.linspace(0, 1, A)[:, None, None]
col = np.array([.27, .11, .11]) * (1 - np.clip(g / .22, 0, 1)) + np.array([.63, .39, .41]) * np.clip(g / .22, 0, 1)
px = np.ones((A, 32, 4), np.float32)
px[..., :3] = col * (1 - .35 * np.clip((g - .45) / .4, 0, 1))
pa = bpy.data.images.new("T_Nue_Occhi_Palpebre", 32, A)
pa.pixels.foreach_set(px.ravel())
pa.pack()
pelle_mat = materiale("M_Nue_Palpebre", .6, pa)
TAGLIO, INCL = .30, math.radians(24)
for lato, (c, rag) in BULBI.items():
    s = -1 if lato == "R" else 1
    asse = Vector((-s * math.sin(INCL), 0, math.cos(INCL)))        # il lato verso il naso scende di più
    e1 = Vector((0, -1, 0)); e2 = asse.cross(e1).normalized()
    vs, uvs, fs = [], [], []
    N, S = 12, 40
    for i in range(N + 1):
        h = TAGLIO + (1 - TAGLIO) * i / N
        for k in range(S + 1):
            w = 2 * math.pi * k / S
            rr = math.sqrt(max(1 - h * h, 0))
            R = rag * (1.10 + .085)
            vs.append(Vector(c) + (asse * h + (e1 * math.cos(w) + e2 * math.sin(w)) * rr) * R)
            uvs.append((k / S, .02 + .96 * i / N))
    # bordo con spessore: rientra fino a toccare l'occhio
    base = len(vs)
    for k in range(S + 1):
        w = 2 * math.pi * k / S
        rr = math.sqrt(1 - (TAGLIO - .02) ** 2)
        vs.append(Vector(c) + (asse * (TAGLIO - .02) + (e1 * math.cos(w) + e2 * math.sin(w)) * rr) * rag * 1.095)
        uvs.append((k / S, .005))
    for i in range(N):
        for k in range(S):
            j = i * (S + 1) + k
            fs.append((j, j + 1, j + S + 2, j + S + 1))
    fs += [(base + k, base + k + 1, k + 1, k) for k in range(S)]
    me = bpy.data.meshes.new(f"nue_Occhio_Palpebra_{lato}")
    me.from_pydata(vs, [], fs)
    lay = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        lay.data[l.index].uv = uvs[l.vertex_index]
    if sum(p.normal.dot(p.center - Vector(c)) for p in me.polygons) < 0:
        me.flip_normals()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    aggiungi(o, pelle_mat)

# avorio: sfumatura dall'attacco alla punta
A = 256
g = np.linspace(0, 1, A)[:, None, None]
col = np.array([.56, .36, .20]) * (1 - np.clip(g / .22, 0, 1)) + np.array([.90, .80, .58]) * np.clip(g / .22, 0, 1)
col = col * (1 - np.clip((g - .5) / .5, 0, 1)) + np.array([.97, .92, .78]) * np.clip((g - .5) / .5, 0, 1)
righe = 1 + .035 * np.sin(np.linspace(0, 2 * math.pi, 64) * 9)[None, :, None] * (1 - g)
px = np.ones((A, 64, 4), np.float32)
px[..., :3] = col * righe
za = bpy.data.images.new("T_Nue_Occhi_Zanne", 64, A)
za.pixels.foreach_set(px.ravel())
za.pack()
avorio = materiale("M_Nue_Zanne", .35, za)


def pelle(x, z):
    h = bvh.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))[0]
    return h.y


for nome, (x0, z0, x1, z1, rag) in ZANNE.items():
    for s in (-1, 1):
        a = Vector((MEZZO + s * x0, 0, z0)); b = Vector((MEZZO + s * x1, 0, z1))
        a.y = pelle(a.x, a.z) + rag * .55
        fuori = min(pelle(a.x + (b.x - a.x) * q, a.z + (b.z - a.z) * q) for q in (.3, .5, .7, .9))
        m = (a + b) / 2; m.y = min(a.y, fuori) - rag * .9
        b.y = min(pelle(b.x, b.z) if abs(b.x - MEZZO) < .10 else m.y, m.y + rag * 1.6) - rag * .3
        N, S = 18, 20
        vs, uvs, fs = [], [], []
        for i in range(N + 1):
            q = i / N
            p = a * (1 - q) ** 2 + m * 2 * q * (1 - q) + b * q * q
            tg = ((m - a) * (1 - q) + (b - m) * q).normalized()
            e1 = tg.cross(Vector((0, 1, 0))).normalized(); e2 = tg.cross(e1)
            R = rag * (1 - q ** 1.7) * (1 - .06 * math.sin(math.pi * q)) + .0004
            for k in range(S + 1):
                w = 2 * math.pi * k / S
                vs.append(p + (e1 * math.cos(w) + e2 * math.sin(w)) * R)
                uvs.append((k / S, .02 + .96 * q))
        for i in range(N):
            for k in range(S):
                j = i * (S + 1) + k
                fs.append((j, j + 1, j + S + 2, j + S + 1))
        me = bpy.data.meshes.new(f"nue_Zanna_{nome}_{'R' if s < 0 else 'L'}")
        me.from_pydata(vs, [], fs)
        lay = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            lay.data[l.index].uv = uvs[l.vertex_index]
        o = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        if sum(p.normal.dot(p.center - a.lerp(b, .5)) for p in me.polygons) < 0:
            me.flip_normals()
        aggiungi(o, avorio)
# la pipeline misura 1,40 m fino in cima alla nuvola; la scheda chiede 1,1 m al garrese, quindi tutto cresce di 1,35
oggetti = [o for o in bpy.data.objects if o.type == "MESH"]
mondi = {o.name: o.matrix_world.copy() for o in oggetti}
for o in oggetti:
    o.data.transform(Matrix.Scale(1.35, 4) @ mondi[o.name])
for o in oggetti:
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", [o.name for o in bpy.data.objects])
