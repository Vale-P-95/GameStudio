"""Svuota la conca del kappa: toglie l'acqua dipinta e mette al suo posto un catino vero, dove il gioco fa salire e scendere l'acqua.

    blender -b -P conca.py -- kappa_r.blend conca.json uscita.blend

Va eseguito dopo lo scheletro e prima di `clip_scrivi.py`. Il JSON (metri, assi di Blender) dice dove sta la conca:
centro, normale, semiassi e profondità. L'acqua non è nel file: la crea `src/gameplay/creatures/kappa/kappa_dish.gd` con gli stessi numeri.
"""
import json
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

entra, conf, esce = sys.argv[sys.argv.index("--") + 1 :]
C = json.load(open(conf))
bpy.ops.wm.open_mainfile(filepath=entra)
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
M = corpo.matrix_world
c, n = np.array(C["centro"], float), np.array(C["normale"], float)
n /= np.linalg.norm(n)
su = np.cross([1, 0, 0], n)
su /= np.linalg.norm(su)
su *= np.sign(su[2])
de = np.cross(su, n)
A, B = C["semiassi"]
mondo = lambda x, y, h: c + de * x + su * y + n * h

b = bmesh.new()
b.from_mesh(corpo.data)
b.transform(M)
albero = BVHTree.FromBMesh(b)
via = []
for f in b.faces:
    p = np.array([v.co[:] for v in f.verts]) - c
    if (np.hypot(p @ de / A, p @ su / B) < C["taglio"]).all() and (p @ n < C["alto_acqua"]).all() and (p @ n > -0.03).all() and np.array(f.normal[:]) @ n > 0.3:
        via.append(f)
print("CONCA facce tolte", len(via))
bmesh.ops.delete(b, geom=via, context="FACES")
b.transform(M.inverted())
norm = corpo.data.has_custom_normals
b.to_mesh(corpo.data)

# catino: il bordo ricalca la parete esistente un millimetro più su, il fondo è una scodella
GIRI, SPICCHI = 28, 96
rho = np.linspace(0, C["bordo"], GIRI)
th = np.arange(SPICCHI) * 2 * np.pi / SPICCHI
orlo = np.zeros(SPICCHI)
for i, t in enumerate(th):
    alt = []
    for r in (C["bordo"] - 0.05, C["bordo"] - 0.02, C["bordo"]):
        q = mondo(A * r * np.cos(t), B * r * np.sin(t), 0.03)
        hit = albero.ray_cast(Vector(q), Vector(-n), 0.05)[0]
        if hit is not None:
            alt.append((np.array(hit[:]) - c) @ n)
    orlo[i] = np.median(alt) if alt else np.nan
ok = ~np.isnan(orlo)
orlo = np.interp(th, th[ok], orlo[ok], period=2 * np.pi)
k = np.exp(-0.5 * (np.arange(-9, 10) / 4.0) ** 2)
orlo = np.convolve(np.r_[orlo[-9:], orlo, orlo[:9]], k / k.sum(), "valid") + 0.002
print("CONCA orlo mm", (orlo * 1000).round(1)[::12])
vert, facce, uv = [mondo(0, 0, -C["fondo"])], [], [(0.5, 0.5)]
for r in rho[1:]:
    s = (r / C["bordo"]) ** 2.4
    for i, t in enumerate(th):
        vert.append(mondo(A * r * np.cos(t), B * r * np.sin(t), -C["fondo"] * (1 - s) + orlo[i] * s))
        uv.append((0.5 + 0.48 * r / C["bordo"] * np.cos(t), 0.5 + 0.48 * r / C["bordo"] * np.sin(t)))
v = lambda g, i: 1 + (g - 1) * SPICCHI + i % SPICCHI
for i in range(SPICCHI):
    facce.append((0, v(1, i), v(1, i + 1)))
    for g in range(1, GIRI - 1):
        facce.append((v(g, i), v(g + 1, i), v(g + 1, i + 1), v(g, i + 1)))
me = bpy.data.meshes.new("kappa_Catino")
me.from_pydata([tuple(p) for p in vert], [], facce)
ob = bpy.data.objects.new("kappa_Catino", me)
bpy.context.scene.collection.objects.link(ob)
if np.array(me.polygons[0].normal[:]) @ n < 0:
    me.flip_normals()
me.shade_smooth()
ul = me.uv_layers.new(name="UVMap")
for l in me.loops:
    ul.data[l.index].uv = uv[l.vertex_index]

# terracotta smaltata, scura e bagnata, con l'anello di alghe a pelo d'acqua e il bordo del colore del cerchio
L = 1024
y, x = np.mgrid[0:L, 0:L] / L - 0.5
r = np.hypot(x, y) / 0.48
an = np.arctan2(y, x)
rng = np.random.default_rng(7)


def rumore(celle, giro=False):
    g = rng.random((celle + 1, celle + 1))
    u, w = ((an / 2 / np.pi + 0.5) * celle, r.clip(0, 1.05) / 1.06 * celle) if giro else ((x + 0.5) * celle, (y + 0.5) * celle)
    if giro:
        g[:, -1] = g[:, 0]
    i, k = np.floor(u).astype(int).clip(0, celle - 1), np.floor(w).astype(int).clip(0, celle - 1)
    fu, fw = u - i, w - k
    fu, fw = fu * fu * (3 - 2 * fu), fw * fw * (3 - 2 * fw)
    return (g[k, i] * (1 - fu) + g[k, i + 1] * fu) * (1 - fw) + (g[k + 1, i] * (1 - fu) + g[k + 1, i + 1] * fu) * fw


fbm = sum(rumore(6 * 2**q) / 2**q for q in range(6)) / 1.97
colature = rumore(60, True) * 0.6 + rumore(120, True) * 0.4
sf = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(((a - lo) / (hi - lo)).clip(0, 1))
mix = lambda a, b_, k_: a * (1 - k_[..., None]) + np.array(b_) * k_[..., None]
col = np.zeros((L, L, 3)) + np.array([0.175, 0.190, 0.130])
col = mix(col, [0.270, 0.270, 0.165], sf(fbm, 0.42, 0.75) * 0.8)
col = mix(col, [0.080, 0.105, 0.090], sf(1 - r, 0.35, 1.0) * 0.45)
col *= (0.96 + 0.04 * np.sin(r * 70 + fbm * 9))[..., None]                            # giri del tornio
col = mix(col, [0.235, 0.300, 0.085], sf(r + 0.10 * (fbm - 0.5), 0.80, 0.90) * (1 - sf(r, 0.93, 0.98)) * (0.35 + 0.65 * colature))
col = mix(col, [0.500, 0.370, 0.120], sf(r + 0.05 * (fbm - 0.5), 0.945, 0.985))
col *= (0.86 + 0.28 * fbm)[..., None]
im = bpy.data.images.new("T_Kappa_Catino", L, L)
im.pixels.foreach_set(np.dstack([col.clip(0, 1), np.ones((L, L))]).astype(np.float32).ravel())
im.pack()
mat = bpy.data.materials.new("M_Kappa_Catino")
mat.use_nodes = True
p = mat.node_tree.nodes["Principled BSDF"]
t = mat.node_tree.nodes.new("ShaderNodeTexImage")
t.image = im
mat.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.48
me.materials.append(mat)
ob.vertex_groups.new(name="head").add(range(len(me.vertices)), 1.0, "REPLACE")
ob.modifiers.new("Armature", "ARMATURE").object = arm
ob.parent = arm
bpy.ops.wm.save_as_mainfile(filepath=esce)
print("RESULT conca", len(me.vertices), "normali proprie", norm, corpo.data.has_custom_normals)
