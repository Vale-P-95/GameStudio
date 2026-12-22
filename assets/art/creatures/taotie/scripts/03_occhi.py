"""Taotie: occhi d'ambra modellati a parte, dentro le orbite a mandorla della base.

La forma dell'orbita si legge dalla maschera scritta da 02_colori.py (i bulbi della base erano in tinta ambra piatta): un reticolo di raggi dal davanti trova
la mandorla, una calotta liscia la riempie sporgendo di pochi millimetri e affonda sotto le palpebre di bronzo lungo il bordo.

Uso: blender -b --python-exit-code 1 --python 03_occhi.py -- taotie_t.glb taotie.glb MASCHERA_OCCHI.png [passi=44]
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, distance_transform_edt, label, map_coordinates

arg = sys.argv[sys.argv.index("--") + 1:]
IN, OUT, MASK, PASSI = arg[0], arg[1], arg[2], int(arg[3]) if len(arg) > 3 else 44
ALTA = .9044114                                                    # altezza della base: il modello finito è alto 1,60 m
CENTRI = {"R": (-.166, .425), "L": (.164, .425)}                   # x e altezza dei bulbi nelle unità della base
SEMI = .085                                                        # mezza finestra di ricerca
SPORGE = .004
G = 170

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
mw = corpo.matrix_world
me = corpo.data
P = [mw @ v.co for v in me.vertices]
bvh = BVHTree.FromPolygons(P, [p.vertices[:] for p in me.polygons])
z0 = min(p.z for p in P)
k = (max(p.z for p in P) - z0) / ALTA
uvl = me.uv_layers[0].data
bc = bpy.data.images.load(os.path.abspath(MASK))
W, H = bc.size
tex = np.empty(W * H * bc.channels, np.float32)
bc.pixels.foreach_get(tex)
tex = tex.reshape(H, W, -1)[..., 0]


def colpo(x, z):
    pos, _, f, _ = bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    if pos is None:
        return np.nan, 0
    p = me.polygons[f]
    a, b, c = (P[i] for i in p.vertices)
    A = np.array([b - a, c - a]).T
    w = np.linalg.lstsq(A, np.array(pos - a), rcond=None)[0]
    t = np.array([uvl[l].uv for l in p.loop_indices])
    u, v = t[0] * (1 - w.sum()) + t[1] * w[0] + t[2] * w[1]
    return pos.y, tex[int(np.clip(v * H, 0, H - 1)), int(np.clip(u * W, 0, W - 1))]


# texture: iride d'ambra incandescente, pupilla tonda, bordo scuro, riflessi
T = 1024
v, u = np.mgrid[0:T, 0:T]
u, v = (u + .5) / T * 2 - 1, (v + .5) / T * 2 - 1                  # l'occhio intero sta in [-1, 1]; iride di raggio IR
IR, PU = .60, .21
r, ang = np.hypot(u, v), np.arctan2(v, u)
fibre = .5 + .5 * np.sin(ang * 47 + 5 * np.sin(ang * 7)) * np.clip(r / IR * 1.4, 0, 1)
t = np.clip(1.05 - .8 * r / IR + .30 * (fibre - .5) - .22 * v, 0, 1)[..., None]
iride = np.array([.72, .27, .03]) * (1 - t) + np.array([1.0, .78, .20]) * t
bianco = np.array([.80, .60, .30]) * (1 - .55 * np.clip((r - IR) / .5, 0, 1))[..., None] * (1 - .25 * np.clip(v / .5, 0, 1))[..., None]
q = np.clip((r - IR) / .015 + .5, 0, 1)[..., None]
img = iride * (1 - q) + bianco * q
anello = np.exp(-((r - IR) / .045) ** 2)[..., None]
img = img * (1 - .85 * anello) + np.array([.17, .06, .02]) * .85 * anello
alone = np.clip((PU + .10 - r) / .10, 0, 1)[..., None]
img = img * (1 - .55 * alone) + np.array([.40, .12, .02]) * .55 * alone
q = np.clip((PU - r) / .012 + .5, 0, 1)[..., None]
img = img * (1 - q) + np.array([.03, .015, .012]) * q
for cx, cy, rr, f in ((-.17, .20, .085, 1), (.20, -.20, .035, .55)):
    q = np.clip((rr - np.hypot(u - cx, v - cy)) / .012 + .5, 0, 1)[..., None] * f
    img = img * (1 - q) + np.array([1, .97, .88]) * q
px = np.ones((T, T, 4), np.float32)
px[..., :3] = img
im = bpy.data.images.new("T_Taotie_Occhi", T, T)
im.pixels.foreach_set(px.ravel())
im.pack()
mat = bpy.data.materials.new("M_Taotie_Occhi")
mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Roughness"].default_value = .18
n = mat.node_tree.nodes.new("ShaderNodeTexImage")
n.image = im
mat.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])

for lato, (cx, cz) in CENTRI.items():
    xs = (cx + np.linspace(-SEMI, SEMI, G)) * k
    zs = z0 + (cz + np.linspace(-SEMI, SEMI, G)) * k
    prof, col = np.empty((G, G)), np.empty((G, G))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            prof[i, j], col[i, j] = colpo(x, z)
    ambra = col > .5
    lab, _ = label(ambra)
    ambra = lab == np.bincount(lab.ravel())[1:].argmax() + 1
    ambra = binary_fill_holes(binary_closing(ambra, iterations=4))
    ii, jj = np.nonzero(ambra)
    mi, mj = ii.mean(), jj.mean()
    # superficie quadratica liscia dentro la mandorla
    base = lambda a, c: np.stack([np.ones_like(a), a, c, a * a, a * c, c * c], -1)
    passo = 2 * SEMI / (G - 1)
    co = np.linalg.lstsq(base((ii - mi) * passo, (jj - mj) * passo), prof[ii, jj], rcond=None)[0]
    largo = binary_dilation(ambra, iterations=4)
    dist = distance_transform_edt(largo) * passo
    # bordo in coordinate polari: anelli concentrici fino alla mandorla allargata
    ANG = PASSI * 2
    th = np.linspace(0, 2 * np.pi, ANG, endpoint=False)
    raggi = np.empty(ANG)
    for a, w in enumerate(th):
        q = np.arange(0, G)
        dentro = map_coordinates(largo.astype(float), [mi + np.sin(w) * q, mj + np.cos(w) * q], order=1) > .5
        raggi[a] = np.argmin(dentro) if not dentro.all() else G
    raggi = np.convolve(np.r_[raggi[-3:], raggi, raggi[:3]], np.ones(7) / 7, "valid")
    semiz = np.ptp(ii) / 2 * passo                                 # mezza altezza della mandorla: misura dell'occhio
    N = PASSI // 2
    vs, uvs, fs = [], [], []

    def punto(f, a):
        pi, pj = mi + np.sin(th[a]) * raggi[a] * f, mj + np.cos(th[a]) * raggi[a] * f
        y = float(base(np.array((pi - mi) * passo), np.array((pj - mj) * passo)) @ co)
        y -= SPORGE * k * (1 - f ** 4) - .0035 * k * max(0, (f - .88) / .12)
        x, z = cx + -SEMI + pj * passo, cz - SEMI + pi * passo
        e = 1.12 * semiz
        return Vector((x * k, y, z0 + z * k)), (.5 + .5 * np.clip((pj - mj) * passo / e / 1.6, -1, 1) * 1.6, .5 + .5 * (pi - mi) * passo / e)

    p, t_ = punto(0, 0)
    vs.append(p); uvs.append(t_)
    for i in range(1, N + 1):
        for a in range(ANG):
            p, t_ = punto((i / N) ** .85, a)
            vs.append(p); uvs.append(t_)
    for a in range(ANG):
        fs.append((0, 1 + a, 1 + (a + 1) % ANG))
        for i in range(N - 1):
            q, s = 1 + i * ANG, 1 + (i + 1) * ANG
            fs.append((q + a, s + a, s + (a + 1) % ANG, q + (a + 1) % ANG))
    m = bpy.data.meshes.new(f"taotie_Occhio_{lato}")
    m.from_pydata(vs, [], fs)
    lay = m.uv_layers.new(name="UVMap")
    for l in m.loops:
        lay.data[l.index].uv = np.clip(uvs[l.vertex_index], .002, .998)
    if sum(p.normal.y for p in m.polygons) > 0:
        m.flip_normals()
    m.materials.append(mat)
    for p in m.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(m.name, m)
    bpy.context.scene.collection.objects.link(o)
    o.parent = corpo
    o.matrix_parent_inverse = mw.inverted()
    print("occhio", lato, "pixel", int(ambra.sum()), "mandorla", round(np.ptp(jj) * passo * k, 3), "x", round(np.ptp(ii) * passo * k, 3), "m")
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", len(bpy.data.objects))
