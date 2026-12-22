"""Occhi modellati a parte per creature con due occhi frontali, letti dal bianco che la base lascia dentro le palpebre.

La vista di fronte caricata sul generatore ha gli occhi in tinta piatta: la base ne conserva la forma esatta tra le palpebre.
Una maschera sulla UV (bianco = occhio) dice dove sono; una griglia di raggi dal davanti ne ricava il contorno e una calotta
liscia lo riempie, sporgendo poco al centro e affondando sotto le palpebre al bordo. Iride, pupilla, bordo, ombra della palpebra
e riflessi sono nella texture dell'occhio, non sul volto.

Uso: blender -b --python-exit-code 1 --python occhi_da_maschera.py -- corpo.glb uscita.glb maschera.png occhi.json [passi=44]

occhi.json (misure in frazioni dell'altezza della creatura, colori sRGB 0-1):
    nome, finestra [zmin, zmax, xmax], sporge, iride (raggio in mezze altezze dell'occhio), pupilla [largo, alto],
    centro [x verso l'esterno, z], colori {chiaro, scuro, bordo, bianco, pupilla}, texture (lato in pixel, facoltativo)
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, label, map_coordinates

arg = sys.argv[sys.argv.index("--") + 1:]
IN, OUT, MASK, CONF = arg[:4]
PASSI = int(arg[4]) if len(arg) > 4 else 44
conf = json.load(open(CONF, encoding="utf-8"))
NOME = conf["nome"]
G = 200                                                              # raggi per lato, per ogni occhio

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
mw = corpo.matrix_world
me = corpo.data
P = [mw @ v.co for v in me.vertices]
bvh = BVHTree.FromPolygons(P, [p.vertices[:] for p in me.polygons])
zmin = min(p.z for p in P)
H = max(p.z for p in P) - zmin
xm = (max(p.x for p in P) + min(p.x for p in P)) / 2
uvl = me.uv_layers[0].data
foto = bpy.data.images.load(os.path.abspath(MASK))
foto.colorspace_settings.name = "Non-Color"
W, A = foto.size
tex = np.empty(W * A * foto.channels, np.float32)
foto.pixels.foreach_get(tex)
tex = tex.reshape(A, W, -1)[..., 0]


def colpo(x, z):
    """Profondità della superficie e valore della maschera sotto un raggio dal davanti (x e z in frazioni dell'altezza)."""
    pos, _, f, _ = bvh.ray_cast(Vector((xm + x * H, -9, zmin + z * H)), Vector((0, 1, 0)))
    if pos is None:
        return np.nan, 0
    p = me.polygons[f]
    a, b, c = (P[i] for i in p.vertices)
    w = np.linalg.lstsq(np.array([b - a, c - a]).T, np.array(pos - a), rcond=None)[0]
    t = np.array([uvl[i].uv for i in p.loop_indices])
    u, v = t[0] * (1 - w.sum()) + t[1] * w[0] + t[2] * w[1]
    return pos.y / H, tex[int(np.clip(v * A, 0, A - 1)), int(np.clip(u * W, 0, W - 1))]


def griglia(xs, zs):
    r = np.array([[colpo(x, z) for x in xs] for z in zs])
    return r[..., 0], r[..., 1] > .5


# --- texture dell'occhio, vista da davanti: coordinate in mezze altezze dell'occhio, finestra [-2, 2] ---
T = conf.get("texture", 1024)
LARGO = 2.0
v, u = np.mgrid[0:T, 0:T]
u, v = ((u + .5) / T * 2 - 1) * LARGO, ((v + .5) / T * 2 - 1) * LARGO
col = {n: np.array(c, float) for n, c in conf["colori"].items()}
IR, (PX, PZ) = conf["iride"], conf["pupilla"]
r, ang = np.hypot(u, v), np.arctan2(v, u)
sfuma = 2.5 * LARGO / T
passaggio = lambda d: np.clip(d / sfuma + .5, 0, 1)[..., None]
fibre = .5 + .5 * np.sin(ang * 43 + 4 * np.sin(ang * 7)) * np.clip(r / IR * 1.3, 0, 1)
t = np.clip(.62 - .55 * v / IR - .18 * (r / IR) + .22 * (fibre - .5), 0, 1)[..., None]       # più chiara in basso
iride = col["scuro"] * (1 - t) + col["chiaro"] * t
anello = np.exp(-((r - IR) / (.11 * IR)) ** 2)[..., None]
iride = iride * (1 - .8 * anello) + col["bordo"] * .8 * anello
bianco = col["bianco"] * (1 - .16 * np.clip(np.abs(u) / 1.5, 0, 1) ** 2)[..., None]
q = passaggio(IR - r)
img = bianco * (1 - q) + iride * q
q = passaggio((1 - np.hypot(u / PX, v / PZ)) * min(PX, PZ))
img = img * (1 - q) + col["pupilla"] * q
img = img * (1 - .42 * np.clip((v - .30) / .75, 0, 1) ** 1.2)[..., None]                       # ombra della palpebra alta
for cx, cz, rr, f in ((-.34 * IR, .40 * IR, .20 * IR, 1), (.36 * IR, -.42 * IR, .09 * IR, .7)):
    q = passaggio(rr - np.hypot(u - cx, v - cz)) * f
    img = img * (1 - q) + np.array([1, .99, .95]) * q
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new(f"T_{NOME.capitalize()}_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.pack()
mat = bpy.data.materials.new(f"M_{NOME.capitalize()}_Occhi")
mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Roughness"].default_value = .18
n = mat.node_tree.nodes.new("ShaderNodeTexImage")
n.image = im
mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])

basso, alto, lato_x = conf["finestra"]
SP = conf["sporge"]
for nome, segno in (("R", -1), ("L", 1)):
    # prima passata larga per trovare il centro, seconda stretta sul solo occhio
    xs, zs = np.linspace(.004, lato_x, 90) * segno, np.linspace(basso, alto, 90)
    _, dove = griglia(xs, zs)
    lab, quanti = label(dove)
    if not quanti:
        raise SystemExit(f"occhio {nome} non trovato: controlla maschera e finestra")
    i, j = np.nonzero(lab == np.bincount(lab.ravel())[1:].argmax() + 1)
    cx, cz = xs[j].mean(), zs[i].mean()
    semi = max(np.ptp(xs[j]), np.ptp(zs[i])) * .68
    prof, occhio = griglia(cx + np.linspace(-semi, semi, G), cz + np.linspace(-semi, semi, G))
    lab, _ = label(occhio)
    occhio = lab == np.bincount(lab.ravel())[1:].argmax() + 1
    occhio = binary_fill_holes(binary_closing(occhio, iterations=3))
    ii, jj = np.nonzero(occhio)
    mi, mj, passo = ii.mean(), jj.mean(), 2 * semi / (G - 1)
    mezza = np.ptp(ii) / 2 * passo
    ci, cj = (ii.max() + ii.min()) / 2 + conf["centro"][1] * mezza / passo, (jj.max() + jj.min()) / 2 + segno * conf["centro"][0] * mezza / passo

    def base(a, c):
        return np.stack([np.ones_like(a), a, c, a * a, a * c, c * c], -1)

    co = np.linalg.lstsq(base((ii - mi) * passo, (jj - mj) * passo), prof[ii, jj], rcond=None)[0]
    largo = binary_dilation(occhio, iterations=3)
    ANG, N = PASSI * 2, max(PASSI // 3, 5)
    th = np.linspace(0, 2 * np.pi, ANG, endpoint=False)
    raggi = np.empty(ANG)
    q = np.arange(0, G)
    for a, w in enumerate(th):
        dentro = map_coordinates(largo.astype(float), [mi + np.sin(w) * q, mj + np.cos(w) * q], order=1) > .5
        raggi[a] = G if dentro.all() else np.argmin(dentro)
    raggi = np.convolve(np.r_[raggi[-2:], raggi, raggi[:2]], np.ones(5) / 5, "valid")
    vs, uvs, fs = [], [], []
    for f, a in [(0, 0)] + [((c / N) ** .85, a) for c in range(1, N + 1) for a in range(ANG)]:
        pi, pj = mi + np.sin(th[a]) * raggi[a] * f, mj + np.cos(th[a]) * raggi[a] * f
        y = float(base(np.array((pi - mi) * passo), np.array((pj - mj) * passo)) @ co)
        y -= SP * (1 - f ** 4) - SP * max(0, (f - .88) / .12)
        x, z = cx - semi + pj * passo, cz - semi + pi * passo
        vs.append(Vector((xm + x * H, y * H, zmin + z * H)))
        uvs.append((.5 + .5 * (pj - cj) * passo / mezza / LARGO, .5 + .5 * (pi - ci) * passo / mezza / LARGO))
    for a in range(ANG):
        fs.append((0, 1 + a, 1 + (a + 1) % ANG))
        for c in range(N - 1):
            q0, q1 = 1 + c * ANG, 1 + (c + 1) * ANG
            fs.append((q0 + a, q1 + a, q1 + (a + 1) % ANG, q0 + (a + 1) % ANG))
    m = bpy.data.meshes.new(f"{NOME}_Occhio_{nome}")
    m.from_pydata(vs, [], fs)
    lay = m.uv_layers.new(name="UVMap")
    for lo in m.loops:
        lay.data[lo.index].uv = np.clip(uvs[lo.vertex_index], .002, .998)
    if sum(p.normal.y for p in m.polygons) > 0:
        m.flip_normals()
    m.materials.append(mat)
    for p in m.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(m.name, m)
    bpy.context.scene.collection.objects.link(o)
    o.parent = corpo
    o.matrix_parent_inverse = mw.inverted()
    print("occhio", nome, "centro", round(cx, 4), round(cz, 4), "largo", round(np.ptp(jj) * passo, 4), "alto", round(2 * mezza, 4))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", len(bpy.data.objects))
