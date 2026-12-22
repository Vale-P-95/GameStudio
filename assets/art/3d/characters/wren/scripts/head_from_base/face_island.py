"""Il viso in un pezzo unico di texture: sopracciglia e palpebre pulite anche da lontano (22/12/2026).

Uso:
  blender -b --python face_island.py -- <testa di lighten_head.glb> <testa.glb> <camere.json>

La base di Hunyuan divide la pelle del viso in migliaia di pezzetti di texture. Da vicino non si nota; da lontano
Godot legge versioni ridotte della texture, in cui i pezzetti vicini si mescolano, e le sopracciglia diventano
seghettate. Qui le facce della pelle viste di fronte ricevono una mappatura continua (la vista di fronte misurata,
camere.json) e una texture propria da 2048; sopracciglia e pelle sotto gli occhi si ridisegnano su quella.
"""
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst, cams = sys.argv[sys.argv.index("--") + 1:][:3]
RES = 2048
U0, V0, SIDE = 200.0, 415.0, 490.0  # riquadro del viso nella vista di fronte (1000 per lato)
rig = json.load(open(cams))
S, cam = rig["scale"], rig["views"][0]
t, e = cam["yaw"], cam["pitch"]
right = np.array([np.cos(t), np.sin(t), 0])
up = np.array([-np.sin(t) * np.sin(e), np.cos(t) * np.sin(e), np.cos(e)])
into = np.cross(up, right)
LUMA = np.array([0.3, 0.59, 0.11], np.float32)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos")]
head = next(o for o in meshes if o.data.materials[0].name.startswith("Wren_Head"))
me = head.data
co = np.array([head.matrix_world @ v.co for v in me.vertices])
tri = np.array([p.vertices[:] for p in me.polygons])
uv = np.empty(len(me.loops) * 2)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 3, 2)
nodes = me.materials[0].node_tree.nodes
images = [n.image for n in nodes if n.type == "TEX_IMAGE" and n.image]
img = next(i for i in images if "rough" not in i.name and "normal" not in i.name)
rough = next(i for i in images if "rough" in i.name)


def step(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def read(image):
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def view(p):
    return np.stack([cam["cx"] + S * (p @ right), cam["cy"] - S * (p @ up)], -1)


def signed(poly, q):
    poly = np.array(poly, float)
    best, odd = np.full(len(q), 1e9), np.zeros(len(q), bool)
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        k = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(q - a - k[:, None] * (b - a), axis=1))
        odd ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (
            q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(odd, -best, best)


def curve(points, n=136):
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        k = np.linspace(0, 1, n // (len(p) - 3), endpoint=False)[:, None]
        out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * k + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * k ** 2
                          + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * k ** 3))
    return np.vstack(out + [p[-2:-1]])


def fill(px, known):
    """Riempie i vuoti con le medie a piramide dei punti noti."""
    if known.all() or min(known.shape) < 2:
        return px
    w = known.astype(np.float32)[..., None]
    h2, w2 = known.shape[0] // 2, known.shape[1] // 2
    n = w.reshape(h2, 2, w2, 2, 1).sum((1, 3))
    small = (px * w).reshape(h2, 2, w2, 2, 3).sum((1, 3)) / np.maximum(n, 1)
    small = fill(small, n[..., 0] > 0)
    big = small.repeat(2, 0).repeat(2, 1)
    for axis in (0, 1):  # niente quadretti
        big = (np.roll(big, 1, axis) + 2 * big + np.roll(big, -1, axis)) / 4
    return np.where(known[..., None], px, big)


px, orm = read(img), read(rough)
H, W = px.shape[:2]
mid = co[tri].mean(1)
seen = view(mid)
nor = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-12)[:, None]
at = uv.mean(1)
tone = px[np.clip((at[:, 1] * H).astype(int), 0, H - 1), np.clip((at[:, 0] * W).astype(int), 0, W - 1), :3]
box = (seen[:, 0] > U0 + 4) & (seen[:, 0] < U0 + SIDE - 4) & (seen[:, 1] > V0 + 4) & (seen[:, 1] < V0 + SIDE - 4)
near_eye = np.zeros(len(tri), bool)
for u, v in rig["iris"]:
    near_eye |= ((seen[:, 0] - u) / 100) ** 2 + ((seen[:, 1] - v) / 52) ** 2 < 1
box &= (nor @ into < np.where(near_eye, -0.03, -0.22)) & (mid[:, 1] < -0.02)
skin = (tone @ LUMA > 0.34) & (tone[:, 0] > 1.12 * tone[:, 1])
brows = {n: curve(rig[n] + rig[n][:1]) for n in ("sop_sx", "sop_dx")}
for poly in brows.values():  # la fronte sotto le sopracciglia, senza le ciocche davanti
    near = np.nonzero(box & (signed(poly, seen) < 26))[0]
    x, y, z = mid[near].T
    T = np.stack([np.ones_like(x), x, z, x * x, x * z, z * z], 1)
    keep = np.ones(len(near), bool)
    for _ in range(8):
        fit = np.linalg.lstsq(T[keep], y[keep], rcond=None)[0]
        keep = np.abs(T @ fit - y) < 0.010
    skin[near] = np.abs(T @ fit - y) < 0.013
for u, v in rig["iris"]:  # palpebre, ciglia e il vecchio occhio dietro al bulbo
    skin |= ((seen[:, 0] - u) / 84) ** 2 + ((seen[:, 1] - v) / 46) ** 2 < 1
skin |= (np.abs(seen[:, 0] - 435) < 90) & (np.abs(seen[:, 1] - 740) < 75)  # narici e taglio della bocca
bvh = BVHTree.FromPolygons(co.tolist(), tri.tolist())
pick = np.zeros(len(tri), bool)
for f in np.nonzero(box & skin)[0]:
    hit, _, face, _ = bvh.ray_cast(Vector(mid[f] - into * 3), Vector(into))
    pick[f] = face == f or (hit is not None and np.linalg.norm(np.array(hit) - mid[f]) < 0.003)

# schegge fra le facce scelte (sottili, storte o appena coperte): entrano anche loro, o restano come trattini scuri
_, joint = np.unique(np.round(co, 6), axis=0, return_inverse=True)
joint = joint.ravel()[tri]
inside_ = (seen > (U0 + 4, V0 + 4)).all(1) & (seen < (U0 + SIDE - 4, V0 + SIDE - 4)).all(1) & (mid[:, 1] < -0.02)
added = np.zeros(len(tri), bool)
for _ in range(3):
    held = np.zeros(joint.max() + 1, bool)
    held[joint[pick].ravel()] = True
    more = inside_ & ~pick & held[joint].all(1)
    added |= more
    pick |= more
print("ISLAND schegge aggiunte", int(added.sum()))

# dalla vecchia mappatura alla nuova, faccia per faccia; dove due facce si coprono vince quella davanti
new_uv = np.stack([(view(co[tri])[..., 0] - U0) / SIDE, 1 - (view(co[tri])[..., 1] - V0) / SIDE], -1)
colour, gloss = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
depth = np.full((RES, RES), 1e9, np.float32)
sure = np.zeros((RES, RES), bool)
EDGE = 1.3  # texel della vecchia texture
for f in np.nonzero(pick)[0]:
    c = new_uv[f] * RES
    x0, y0 = np.maximum(np.floor(c.min(0) - 1).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(c.max(0) + 1).astype(int), RES)
    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    det = (c[1, 1] - c[2, 1]) * (c[0, 0] - c[2, 0]) + (c[2, 0] - c[1, 0]) * (c[0, 1] - c[2, 1])
    if abs(det) < 1e-9:
        continue
    a = ((c[1, 1] - c[2, 1]) * (X + .5 - c[2, 0]) + (c[2, 0] - c[1, 0]) * (Y + .5 - c[2, 1])) / det
    b = ((c[2, 1] - c[0, 1]) * (X + .5 - c[2, 0]) + (c[0, 0] - c[2, 0]) * (Y + .5 - c[2, 1])) / det
    m = (a > -0.02) & (b > -0.02) & (1 - a - b > -0.02)
    k = np.clip(np.stack([a[m], b[m], 1 - a[m] - b[m]], -1), 0, 1)
    X, Y = X[m], Y[m]
    far = k @ (co[tri[f]] @ into) + (0.05 if added[f] else 0)  # le schegge non dipingono sopra le altre
    front = far < depth[Y, X]
    X, Y, k = X[front], Y[front], k[front]
    depth[Y, X] = far[front]
    # sul bordo dei vecchi pezzetti la texture e' sporca: quei punti si segnano e si richiudono da attorno
    c0 = uv[f] * (W, H)
    area2 = abs((c0[1, 0] - c0[0, 0]) * (c0[2, 1] - c0[0, 1]) - (c0[2, 0] - c0[0, 0]) * (c0[1, 1] - c0[0, 1]))
    high = np.array([area2 / max(np.linalg.norm(c0[(n + 1) % 3] - c0[(n + 2) % 3]), 1e-6) for n in range(3)])
    sure[Y, X] = (k * high).min(1) > EDGE
    old = k @ c0 - 0.5
    i, j = np.floor(old).astype(int).T
    p, q = (old - np.floor(old)).T[..., None]
    i, j, i1, j1 = np.clip(i, 0, W - 1), np.clip(j, 0, H - 1), np.clip(i + 1, 0, W - 1), np.clip(j + 1, 0, H - 1)
    for out, source in ((colour, px), (gloss, orm)):
        out[Y, X] = (source[j, i, :3] * (1 - p) * (1 - q) + source[j, i1, :3] * p * (1 - q)
                     + source[j1, i, :3] * (1 - p) * q + source[j1, i1, :3] * p * q)
known = depth < 1e8
print("ISLAND bordi richiusi", round(float((known & ~sure).sum() / known.sum()), 2))
raw = fill(np.where(known[..., None], colour, 0), known)
colour = fill(np.where((known & sure)[..., None], colour, 0), known & sure)
gloss = fill(np.where((known & sure)[..., None], gloss, 0), known & sure)
print("ISLAND facce", int(pick.sum()), "texel", int(known.sum()))

grid = np.arange(RES) + .5
QU, QV = np.meshgrid(U0 + grid / RES * SIDE, V0 + (1 - grid / RES) * SIDE)
# ciglia, narici e bocca hanno tratti netti: li' un filtro mediano toglie le linee sottili e lascia i bordi del disegno
def middle(box_, r):
    y0, y1, x0, x1 = box_
    pad = raw[y0 - r:y1 + r, x0 - r:x1 + r]
    out = np.empty((y1 - y0, x1 - x0, 3), np.float32)
    for c in range(3):
        win = np.lib.stride_tricks.sliding_window_view(pad[..., c], (2 * r + 1, 2 * r + 1))
        for row in range(0, len(out), 32):
            part = win[row:row + 32]
            out[row:row + 32, :, c] = np.median(part.reshape(*part.shape[:2], -1), -1)
    return out


for u, v, a_, b_ in [(u, v, 86, 48) for u, v in rig["iris"]] + [(432, 702, 74, 18), (439, 781, 114, 32)]:
    ell = ((QU - u) / a_) ** 2 + ((QV - v) / b_) ** 2
    rows, columns = np.nonzero(ell.min(1) < 1)[0], np.nonzero(ell.min(0) < 1)[0]
    frame = (rows[0], rows[-1] + 1, columns[0], columns[-1] + 1)
    part = np.s_[frame[0]:frame[1], frame[2]:frame[3]]
    colour[part] += (middle(frame, 5) - colour[part]) * (1 - step(0.72, 1.0, ell[part]))[..., None]
# pelle pulita: si tolgono sopracciglia, pieghe sotto l'occhio e puntini isolati, poi si riempie da attorno
clear = np.zeros((RES, RES), bool)
dist = {}
for n, poly in brows.items():
    d = np.full((RES, RES), 99.0)
    zone = (QU > poly[:, 0].min() - 34) & (QU < poly[:, 0].max() + 34) & (QV > poly[:, 1].min() - 34) & (QV < poly[:, 1].max() + 34)
    d[zone] = signed(poly, np.stack([QU[zone], QV[zone]], -1))
    dist[n] = d
    clear |= d < 13
LID = (((264, 576), (286, 596), (313, 605), (345, 597), (361, 578)), ((493, 582), (510, 590), (545, 597), (583, 584), (601, 566)))
band = np.zeros((RES, RES))
warm = np.zeros((RES, RES))
for line in LID:
    x, y = np.array(line, float).T
    low = QV - np.polyval(np.polyfit(x, y, 4), np.clip(QU, x[0], x[-1]))
    side = np.minimum(QU - x[0], x[-1] - QU)
    in_ = step(-16, -4, side)
    band = np.maximum(band, in_ * step(-9, -7, low) * (1 - step(22, 34, low)))
    warm = np.maximum(warm, np.exp(-((low - 11) / 9.0) ** 2) * step(-6, 30, side))
clear |= band > 0
dark = colour @ LUMA < 0.36
calm = fill(np.where((known & ~clear & ~dark)[..., None], colour, 0), known & ~clear & ~dark)
for n in dist:
    w = (1 - step(9, 13, dist[n]))[..., None]
    colour += (calm - colour) * w
colour += (calm * (1 - warm[..., None] * np.array([0.05, 0.15, 0.17])) - colour) * band[..., None]
for n, d in dist.items():
    comb = 0.5 + 0.5 * np.sin((QV * 0.9 - (QU - 540) * (0.55 if n == "sop_sx" else -0.55)) * 1.7 + np.sin(QU * 0.29) * 2.2)
    paint = np.array([0.225, 0.135, 0.100]) * (0.92 + 0.14 * comb[..., None])
    m = (1 - step(-1.1, 1.1, d))[..., None]
    colour += (paint - colour) * m
# briciole scure ai bordi dei vecchi pezzetti: si chiudono, tranne dove il disegno e' scuro davvero
free = np.ones((RES, RES), bool)
for u, v in rig["iris"]:
    free &= ((QU - u) / 80) ** 2 + ((QV - v) / 44) ** 2 > 1
free &= ~((np.abs(QU - 432) < 90) & (QV > 690) & (QV < 806))
free &= ~((np.abs(QU - 430) < 200) & (QV > 598) & (QV < 705) & (step(-20, 0, 190 - np.abs(QU - 430)) > 0))
for d in dist.values():
    free &= d > 6
whole = fill(np.where(known[..., None], colour, 0).astype(np.float32), known)


def slide(a, r, reduce_):
    for axis in (0, 1):
        a = reduce_.reduce([np.roll(a, s, axis) for s in range(-r, r + 1)])
    return a


calm = whole
for _ in range(2):  # media larga: chi se ne stacca e' una briciola, le sfumature restano come sono
    calm = np.stack([slide(calm[..., i], 9, np.add) / 361 for i in range(3)], -1)
crumb = (np.abs((calm - whole) @ LUMA) > 0.022) & free
crumb = slide(crumb, 3, np.logical_or) & free
colour = np.where(crumb[..., None], fill(np.where(crumb[..., None], 0, whole).astype(np.float32), ~crumb), colour)
print("ISLAND briciole chiuse", int(crumb.sum()))
colour = fill(np.where(known[..., None], colour, 0).astype(np.float32), known)
gloss = fill(np.where(known[..., None], gloss, 0), known)


def picture(name, data):
    image = bpy.data.images.new(name, data.shape[1], data.shape[0])
    if "BC" not in name:
        image.colorspace_settings.name = "Non-Color"
    full = np.ones((*data.shape[:2], 4), np.float32)
    full[..., :3] = np.clip(data, 0, 1)
    image.pixels.foreach_set(full.ravel())
    image.pack()
    return image


mat = bpy.data.materials.new("Wren_Skin_Head")
mat.use_nodes = True
tree = mat.node_tree
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
base = tree.nodes.new("ShaderNodeTexImage")
base.image = picture("T_Wren_Skin_BC", colour)
tree.links.new(base.outputs[0], shader.inputs["Base Color"])
# rimbalzo caldo: la pelle rende un filo della propria tinta, cosi' in ombra non diventa grigia. E' poco apposta:
# di notte il viso non deve brillare (model_lab.py --night)
BOUNCE = 0.06
old_shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
for owner, source, target in ((tree, base, shader), (me.materials[0].node_tree, next(n for n in nodes if n.type == "TEX_IMAGE" and n.image is img), old_shader)):
    owner.links.new(source.outputs[0], target.inputs["Emission Color"])
    target.inputs["Emission Strength"].default_value = BOUNCE
for o in meshes:  # le ciocche aggiunte come il resto della chioma, o di notte si staccano
    if o.name.startswith("Wren_Locks"):
        tree_ = o.data.materials[0].node_tree
        own = next(n for n in tree_.nodes if n.type == "BSDF_PRINCIPLED")
        tree_.links.new(next(n for n in tree_.nodes if n.type == "TEX_IMAGE").outputs[0], own.inputs["Emission Color"])
        own.inputs["Emission Strength"].default_value = BOUNCE
half = gloss.reshape(RES // 2, 2, RES // 2, 2, 3).mean((1, 3))
half[..., 2] = 0
mr = tree.nodes.new("ShaderNodeTexImage")
mr.image = picture("T_Wren_Skin_MR", half)
split = tree.nodes.new("ShaderNodeSeparateColor")
tree.links.new(mr.outputs[0], split.inputs[0])
tree.links.new(split.outputs[1], shader.inputs["Roughness"])
tree.links.new(split.outputs[2], shader.inputs["Metallic"])
normals = np.empty(len(me.loops) * 3)
me.corner_normals.foreach_get("vector", normals)
normals = normals.reshape(-1, 3, 3)
flat_ = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
flat_[added] = 0
soft_n = np.stack([np.bincount(joint.ravel(), np.repeat(flat_[:, i], 3)) for i in range(3)], 1)
soft_n /= np.maximum(np.linalg.norm(soft_n, axis=1), 1e-12)[:, None]
wrong = pick[:, None] & ((normals * soft_n[joint]).sum(-1) < 0.80)
normals[wrong] = soft_n[joint][wrong]
print("ISLAND normali raddrizzate", int(wrong.sum()))
me.materials.append(mat)
slot = np.empty(len(me.polygons), np.int32)
me.polygons.foreach_get("material_index", slot)
slot[pick] = len(me.materials) - 1
me.polygons.foreach_set("material_index", slot)
uv[pick] = new_uv[pick]
me.uv_layers.active.data.foreach_set("uv", uv.ravel())
me.update()
me.normals_split_custom_set(normals.reshape(-1, 3).tolist())
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
