"""Bocca del mapinguari: la fessura della base è un solco chiuso a 20 cm. Qui diventa una gola vera, con carne e una lingua.

Il fondo del solco si spinge indietro fino a metà busto, i texel nuovi passano dalla carne del bordo al buio, e una lingua lunga
nasce dal fondo e scende dietro i denti. Le ossa delle labbra e della lingua stanno in `examples/mapinguari/mapinguari_rig.json`.

blender -b -P gola.py -- mapinguari.glb uscita.blend
"""

import os
import sys

import bpy
import numpy as np

SRC, OUT = sys.argv[sys.argv.index("--") + 1 :]
ALTO, BASSO = 3.30, 2.03  # da dove a dove corre la bocca
LABBRO, SOLCO = 0.735, 0.63  # sporgenza (avanti) a cui comincia l'interno e quella del fondo della base
DIETRO = 0.12  # dove arriva la gola nel punto più profondo


def liscio(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(SRC))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
me = corpo.data
M = np.array(corpo.matrix_world)
co = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("co", co)
P = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
x, av, z = P[:, 0], -P[:, 1], P[:, 2]
quota = np.clip((z - BASSO) / (ALTO - BASSO), 0, 1)
pancia = np.sin(np.pi * quota) ** 0.6  # profonda al centro, zero agli angoli
largo = 0.035 + 0.075 * pancia
dentro = (np.abs(x) < largo) & (av > 0.42) & (av < LABBRO) & (z > BASSO) & (z < ALTO)

# i denti sono isole o sporgenze che arrivano al labbro: il loro colore è chiaro, restano dove sono
nodo = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
while nodo.type != "TEX_IMAGE":
    nodo = next(q.links[0].from_node for q in nodo.inputs if q.is_linked)
tex = nodo.image
L = tex.size[0]
px = np.empty(L * L * 4, np.float32)
tex.pixels.foreach_get(px)
px = px.reshape(L, L, 4)
uv = np.empty(len(me.loops) * 2)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
lv = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", lv)
ij = np.clip((uv * L).astype(int), 0, L - 1)
chiaro = np.zeros(len(P))
np.maximum.at(chiaro, lv, px[ij[:, 1], ij[:, 0], :3].mean(1))
dente = chiaro > 0.30
quanto = liscio(LABBRO - av, 0.0, LABBRO - SOLCO) * dentro * ~dente
# levigatura sulla superficie, così la parete della gola scende morbida
_, di = np.unique(np.round(P, 5), axis=0, return_inverse=True)
di = di.ravel()
e = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", e)
e = di[e.reshape(-1, 2)]
n = di.max() + 1
grado = np.bincount(e.ravel(), minlength=n).clip(1)
w = np.zeros(n)
np.maximum.at(w, di, quanto)
fermo = np.zeros(n, bool)
fermo[di[dente | ~dentro]] = True
for _ in range(3):
    s = np.bincount(e[:, 0], w[e[:, 1]], n) + np.bincount(e[:, 1], w[e[:, 0]], n)
    w = np.where(fermo, 0, 0.5 * w + 0.5 * s / grado)
quanto = w[di]
fondo = SOLCO - (SOLCO - DIETRO) * pancia
nuovo = av + (np.minimum(av, fondo) - av) * quanto
P2 = P.copy()
P2[:, 1] = -nuovo
P2[:, 0] = x * (1 + 0.25 * quanto * pancia)  # si allarga dietro i denti
print("GOLA vertici", int((quanto > 0.02).sum()), "denti", int((dente & dentro).sum()), "fondo", round(float(nuovo[quanto > 0.5].min()), 3))
Mi = np.linalg.inv(M)
me.vertices.foreach_set("co", (P2 @ Mi[:3, :3].T + Mi[:3, 3]).ravel())
me.update()

# carne: bordo rosso scuro bagnato, poi pieghe, poi buio
ft = np.empty(len(me.polygons) * 3, int)
me.polygons.foreach_get("vertices", ft)
ft = ft.reshape(-1, 3)
ls = np.empty(len(me.polygons), int)
me.polygons.foreach_get("loop_start", ls)
tocca = np.where(quanto[ft].max(1) > 0.02)[0]
rng = np.random.default_rng(4)
for f in tocca:
    q = uv[ls[f] : ls[f] + 3] * L - 0.5
    v3 = ft[f]
    x0, y0 = np.maximum(np.floor(q.min(0) - 2), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(q.max(0) + 2), L - 1).astype(int)
    d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
    if abs(d) < 1e-9:
        continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) - q[0, 0], np.arange(y0, y1 + 1) - q[0, 1])
    b1 = (X * (q[2, 1] - q[0, 1]) - Y * (q[2, 0] - q[0, 0])) / d
    b2 = (Y * (q[1, 0] - q[0, 0]) - X * (q[1, 1] - q[0, 1])) / d
    b0 = 1 - b1 - b2
    k = np.minimum(np.minimum(b0, b1), b2) > -0.08
    B = np.stack([b0, b1, b2], -1)[k]
    g = B @ quanto[v3]
    a, h = B @ nuovo[v3], B @ z[v3]
    pieghe = 0.80 + 0.20 * np.sin(h * 95 + 3 * np.sin(h * 23) + a * 30)
    buio = liscio(a, 0.20, 0.66)[:, None]
    carne = np.array([0.36, 0.085, 0.075]) * buio + np.array([0.030, 0.008, 0.010]) * (1 - buio)
    m = liscio(g, 0.02, 0.35)[:, None]
    zona = px[y0 : y1 + 1, x0 : x1 + 1, :3]
    zona[k] = zona[k] * (1 - m) + carne * pieghe[:, None] * m
tex.pixels.foreach_set(px.ravel())
tex.update()
tex.pack()

# --- lingua: nasce in fondo, esce fra i denti di mezzo, si assottiglia e si piega in punta ---
ASSE = np.array([[0.14, 2.86], [0.32, 2.84], [0.48, 2.74], [0.60, 2.58], [0.665, 2.40], [0.70, 2.24], [0.745, 2.12]])  # avanti, alto
N, GIRO = 44, 20
t = np.linspace(0, 1, N)
s = np.linspace(0, 1, len(ASSE))
c = np.stack([np.interp(t, s, ASSE[:, 0]), np.interp(t, s, ASSE[:, 1])], 1)
for _ in range(12):
    c[1:-1] = 0.5 * c[1:-1] + 0.25 * (c[:-2] + c[2:])
tg = np.gradient(c, axis=0)
tg /= np.linalg.norm(tg, axis=1, keepdims=True)
su = np.stack([-tg[:, 1], tg[:, 0]], 1)  # dorso della lingua, verso l'esterno
su *= np.sign((su @ np.array([1.0, 0.35])))[:, None]
la = 0.082 * (1 - 0.30 * t) * np.sqrt(np.clip(1 - ((t - 0.80).clip(0) / 0.2) ** 2, 0, 1))
sp = 0.036 * (1 - 0.45 * t) * np.sqrt(np.clip(1 - ((t - 0.80).clip(0) / 0.2) ** 2, 0, 1))
vv, uvv = [], []
for i in range(N):
    for j in range(GIRO + 1):
        th = 2 * np.pi * j / GIRO
        lx, ly = np.cos(th) * la[i], np.sin(th) * sp[i]
        ly -= 0.35 * sp[i] * np.exp(-((lx / (0.25 * la[i] + 1e-6)) ** 2)) * (np.sin(th) > 0)  # solco in mezzo
        p = c[i] + su[i] * ly
        vv.append((lx, -p[0], p[1]))
        uvv.append((j / GIRO, t[i]))
ff = [(i * (GIRO + 1) + j, i * (GIRO + 1) + j + 1, (i + 1) * (GIRO + 1) + j + 1, (i + 1) * (GIRO + 1) + j) for i in range(N - 1) for j in range(GIRO)]
ml = bpy.data.meshes.new("mapinguari_Accessori")
ml.from_pydata(vv, [], [q for f in ff for q in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])
ml.uv_layers.new(name="UVMap")
lv = np.empty(len(ml.loops), int)
ml.loops.foreach_get("vertex_index", lv)
ml.uv_layers.active.data.foreach_set("uv", np.array(uvv)[lv].ravel())
ob = bpy.data.objects.new("mapinguari_Accessori", ml)
bpy.context.scene.collection.objects.link(ob)
ml.shade_smooth()
import bmesh

bm = bmesh.new()
bm.from_mesh(ml)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(ml)
bm.free()
K = 1024
yy, xx = np.mgrid[0:K, 0:K] / K
dorso = np.sin(2 * np.pi * xx).clip(0)
pap = np.sin(xx * 2 * np.pi * 60 + 2 * np.sin(yy * 140)) * np.sin(yy * 2 * np.pi * 90 + 1.5 * np.sin(xx * 110))
base = np.array([0.50, 0.135, 0.125])[None, None] * (0.55 + 0.45 * liscio(yy, 0.05, 0.75))[..., None]
base = base * (1 + 0.16 * (pap * dorso)[..., None]) * (1 - 0.35 * np.exp(-(((xx - 0.25) / 0.012) ** 2)))[..., None]
macchia = sum(np.exp(-(((xx - a) ** 2) / 0.0006 + ((yy - b) ** 2) / 0.0018)) for a, b in rng.random((26, 2)) * [0.5, 1])
base = base * (1 - 0.35 * np.clip(macchia, 0, 1)[..., None] * np.array([0.6, 1.0, 0.9]))
im = bpy.data.images.new("T_Mapinguari_Lingua_BC", K, K)
im.pixels.foreach_set(np.dstack([base.clip(0, 1), np.ones((K, K))]).astype(np.float32).ravel())
im.pack()
mt = bpy.data.materials.new("M_Mapinguari_Lingua")
mt.use_nodes = True
nt = mt.node_tree
bs = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
im_n = nt.nodes.new("ShaderNodeTexImage")
im_n.image = im
nt.links.new(im_n.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.22
ml.materials.append(mt)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT))
