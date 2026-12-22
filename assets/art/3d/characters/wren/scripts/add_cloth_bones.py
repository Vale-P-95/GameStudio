"""Ossa delle stoffe nei vestiti di Wren: falde, corda, fusciacca, sciarpa (22/12/2026).

Uso:
  blender -b --python add_cloth_bones.py -- <outfit.glb> <out.glb> <look>

Da eseguire dopo fix_coat_weights.py, mount_head.py e fix_hands.py, prima di fix_strain_weights.py; poi tools/blender/pad_textures.py non serve
(le texture non cambiano). Le molle le aggiunge il gioco (cloth_rig.gd): qui ci sono solo ossa e pesi.

CLOTH-root sta su DEF-hips. Le falde hanno sei catene di due ossa, +Y verso l'orlo: CLOTH-1 davanti sinistra,
2 fianco sinistro, 3 dietro sinistra, 4 dietro destra, 5 fianco destro, 6 davanti destra. CLOTH-7 e' il pezzo che pende:
corda (water), fusciacca (narrows), capo della sciarpa (cold, su DEF-spine.003).
Le falde continuano a seguire in parte la gamba che coprono: la quota delle catene cresce dalla vita all'orlo fino a
SHARE, cosi' il ginocchio non buca la stoffa nemmeno senza molle.
"""
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst, look = sys.argv[sys.argv.index("--") + 1:][:3]
COATS = ("default", "cold", "fever", "water", "scriven")
SHARE, TOP, GAP = 0.6, 0.94, 0.008
INSET = {"default": 0.014}.get(look, 0.008)  # quanto rientra la fodera: default ha triangoli piu' grandi
ANGLES = np.radians([28, 88, 148, 212, 272, 332])  # 0 = davanti, cresce verso sinistra (+X)
# pezzo che pende: osso padre, scatola (x, y, z), tinta (minimo e massimo di (r-b)/r, rosso minimo), quota massima
HANGING = {
    "narrows": ("CLOTH-root", ((0.08, 0.24), (-0.30, 0.12), (0.60, 0.925)), (0.70, 1.0, 0.35), 1.0),
    "water": ("CLOTH-root", ((0.02, 0.165), (-0.30, -0.09), (0.75, 0.975)), (0.30, 0.66, 0.30), 0.9),
    "cold": ("DEF-spine.003", ((0.045, 0.165), (-0.30, -0.08), (1.14, 1.33)), (-0.2, 0.5, 0.05), 0.8),
}

SCRAPS = {"water": (-0.063, -0.082, 1.545)}  # avanzi del taglio dei capelli sotto il cappello, coperti dal viso

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("WrenOutfit"))
me = body.data
names = [g.name for g in body.vertex_groups]
mw = np.array(body.matrix_world)
raw = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
_, first, weld = np.unique(np.round(raw / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
weld = weld.ravel()
P = raw[first]
W = np.zeros((len(P), len(names)))
for v in me.vertices:
    for g in v.groups:
        W[weld[v.index], g.group] = max(W[weld[v.index], g.group], g.weight)
W /= np.maximum(W.sum(1), 1e-6)[:, None]
faces = [[int(weld[i]) for i in p.vertices] for p in me.polygons]
E = np.array(sorted({(min(a, b), max(a, b)) for f in faces for a, b in zip(f, f[1:] + f[:1]) if a != b}))
E = np.concatenate([E, E[:, ::-1]])


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def soften(table, inside, rounds):
    """Sfuma lungo la superficie, fermo fuori da inside."""
    pairs = E[inside[E[:, 0]]]
    count = np.maximum(np.bincount(pairs[:, 0], minlength=len(P)), 1)[:, None]
    for _ in range(rounds):
        mean = np.stack([np.bincount(pairs[:, 0], table[pairs[:, 1], c], len(P)) for c in range(table.shape[1])], 1) / count
        table = np.where(inside[:, None], (table + mean) / 2, table)
    return table


def joint(name):
    return np.array((rig.matrix_world @ rig.data.bones[name].head_local)[:])


axis = {s: [joint(f"DEF-{b}.{s}") for b in ("thigh", "shin", "foot")] for s in "LR"}
bvh = BVHTree.FromPolygons([tuple(p) for p in P], faces)


def outside_leg(point):
    """Vero se tra il punto e l'asse della gamba c'e' la superficie della gamba: e' stoffa, non pantalone."""
    hip, knee, ankle = axis["L" if point[0] > 0 else "R"]
    z = min(point[2], hip[2] - 0.02)
    a, b = (hip, knee) if z > knee[2] else (knee, ankle)
    c = a + (b - a) * np.clip((a[2] - z) / (a[2] - b[2]), 0, 1)
    d = np.array([point[0] - c[0], point[1] - c[1], 0.0])
    r = np.linalg.norm(d)
    if r < 0.02:
        return False
    hit, _, _, dist = bvh.ray_cast(Vector((c[0], c[1], z)), Vector(d / r), r + 0.002)
    return hit is not None and r - dist > GAP


chains = {}  # nome: (padre, tre punti)
extra = {}  # osso: pesi per vertice
keep = np.ones(len(P))
group = {n: i for i, n in enumerate(names)}
if look in COATS:
    legs = [group[n] for n in ("DEF-hips", "DEF-thigh.L", "DEF-thigh.R", "DEF-shin.L", "DEF-shin.R", "DEF-spine.001")]
    # borse e tasche stanno rigide sul bacino e restano fuori; dietro, tra una borsa e l'altra, c'e' solo la falda
    behind = (P[:, 1] > 0.02) & (P[:, 0] > -0.14) & (P[:, 0] < 0.15)
    band = np.nonzero((W[:, legs].sum(1) > 0.98) & (P[:, 2] < TOP) & (P[:, 2] > 0.25) & (behind | (W[:, group["DEF-hips"]] < 0.97)))[0]
    coat = np.zeros(len(P), bool)
    coat[[i for i in band if outside_leg(P[i])]] = True
    # le fasce degli stivali sporgono come una falda: resta solo cio' che arriva fino alla vita
    label = np.where(coat, np.arange(len(P)), -1)
    inner = E[coat[E[:, 0]] & coat[E[:, 1]]]
    while True:
        lower = label.copy()
        np.minimum.at(lower, inner[:, 0], label[inner[:, 1]])
        if (lower == label).all():
            break
        label = lower
    height = np.full(len(P), -1.0)
    np.maximum.at(height, label[coat], P[coat, 2])
    coat &= height[label] > 0.72
    hem = np.percentile(P[coat, 2], 2)
    drop = np.clip((TOP - P[:, 2]) / (TOP - hem), 0, 1)
    turn = np.arctan2(P[:, 0], -P[:, 1]) % (2 * np.pi)
    # fodera e stoffa sono a pochi millimetri con triangoli diversi: piegandosi la fodera spuntava fuori. Va piu' dentro
    normal = np.zeros((len(P), 3))
    for f in faces:
        normal[f] += np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    out = np.stack([np.sin(turn), -np.cos(turn), np.zeros(len(P))], 1)
    lining = (((normal * out).sum(1) < -0.3) & coat).astype(float)
    inset = soften(lining[:, None], coat, 2)[:, 0] * lining * INSET * ramp(drop, 0.0, 0.15) * (1 - 0.6 * ramp(drop, 0.9, 1.0))
    move = (-out * inset[:, None])[weld] @ np.linalg.inv(mw[:3, :3]).T
    for v in me.vertices:
        if inset[weld[v.index]] > 0:
            v.co = v.co + Vector(move[v.index])
    print("CLOTH", look, "fodera", int(lining.sum()))
    share = np.zeros((len(P), 6))
    for n in range(5):  # davanti le due falde sono separate: nessuna sfumatura tra 6 e 1
        k = (turn >= ANGLES[n]) & (turn < ANGLES[n + 1])
        t = ramp(turn[k], ANGLES[n], ANGLES[n + 1])
        share[k, n], share[k, n + 1] = 1 - t, t
    share[turn < ANGLES[0], 0] = 1
    share[turn >= ANGLES[5], 5] = 1
    pull = SHARE * ramp(drop, 0.0, 0.95) * coat
    low = ramp(drop, 0.40, 0.66)
    table = np.concatenate([share * (pull * (1 - low))[:, None], share * (pull * low)[:, None]], 1)
    table = soften(table, coat, 10)
    # la fodera prende i pesi, anche delle gambe, dal punto della stoffa che ha davanti: si piegano insieme
    outer = [f for f in faces if coat[f].all() and not lining[f].any()]
    skin = BVHTree.FromPolygons([tuple(p) for p in P], outer)
    for i in np.nonzero(lining)[0]:
        hit, _, face, gap = skin.find_nearest(Vector(P[i]))
        if hit is None or gap > 0.03:
            continue
        v = np.array(outer[face])
        near = np.linalg.lstsq(np.vstack([P[v].T, np.ones(3)]), np.array([*hit, 1.0]), rcond=None)[0].clip(0)
        near /= near.sum()
        W[i], table[i] = near @ W[v], near @ table[v]
    for n in range(6):
        way = np.abs((turn - ANGLES[n] + np.pi) % (2 * np.pi) - np.pi) < 0.35
        points = []
        for z in (TOP, (TOP + hem) / 2, hem):
            ring = coat & way & (np.abs(P[:, 2] - min(z, P[coat, 2].max() - 0.02)) < 0.035)
            near = P[ring] if ring.sum() > 3 else P[coat & way]
            reach = np.percentile(np.hypot(near[:, 0], near[:, 1]), 70)
            points.append(np.array([np.sin(ANGLES[n]) * reach, -np.cos(ANGLES[n]) * reach, z]))
        chains[f"CLOTH-{n + 1}"] = ("CLOTH-root", points)
        extra[f"CLOTH-{n + 1}.1"], extra[f"CLOTH-{n + 1}.2"] = table[:, n], table[:, 6 + n]
    keep -= table.sum(1)
    print("CLOTH", look, "falde", int(coat.sum()), "orlo", round(float(hem), 3))

if look in HANGING:
    parent, box, (low_tint, high_tint, red), most = HANGING[look]
    shader = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    image = shader.inputs["Base Color"].links[0].from_node.image
    wide, high = image.size
    flat = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(flat)
    flat = flat.reshape(high, wide, 4)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) % 1
    corner = weld[np.array([l.vertex_index for l in me.loops])]
    seen = flat[(uv[:, 1] * high).astype(int) % high, (uv[:, 0] * wide).astype(int) % wide, :3]
    color = np.stack([np.bincount(corner, seen[:, c], len(P)) for c in range(3)], 1) / np.maximum(np.bincount(corner, minlength=len(P)), 1)[:, None]
    tint = (color[:, 0] - color[:, 2]) / np.maximum(color[:, 0], 0.02)
    inside = np.all([(P[:, c] > box[c][0]) & (P[:, c] < box[c][1]) for c in range(3)], 0)
    piece = inside & (tint > low_tint) & (tint < high_tint) & (color[:, 0] > red)
    mask = soften(piece[:, None].astype(float), inside, 4)[:, 0]
    piece = inside & (mask > 0.45)
    if look == "cold":  # il cappotto sotto la sciarpa ha una tinta vicina: conta anche quanto sporge
        front = np.full(len(P), np.inf)
        for i in np.nonzero(inside)[0]:
            around = inside & (np.abs(P[:, 0] - P[i, 0]) < 0.012) & (np.abs(P[:, 2] - P[i, 2]) < 0.012)
            front[i] = P[around, 1].min()
        piece &= P[:, 1] < front + 0.022
    top, end = P[piece, 2].max(), np.percentile(P[piece, 2], 1)
    drop = np.clip((top - P[:, 2]) / (top - end), 0, 1)
    pull = soften((most * ramp(drop, 0.05, 0.45) * piece)[:, None], inside, 3)[:, 0] * piece
    low = ramp(drop, 0.40, 0.66)
    extra["CLOTH-7.1"], extra["CLOTH-7.2"] = pull * (1 - low), pull * low
    for bone in list(extra):  # il pezzo non segue anche le falde
        if not bone.startswith("CLOTH-7"):
            extra[bone] = extra[bone] * (1 - pull)
    keep = keep * (1 - pull)
    chains["CLOTH-7"] = (parent, [np.array([*np.median(P[piece & (np.abs(P[:, 2] - z) < 0.05)][:, :2], 0), z]) for z in (top, (top + end) / 2, end)])
    print("CLOTH", look, "pezzo", int(piece.sum()), "da", round(float(top), 3), "a", round(float(end), 3))

if not chains:
    raise SystemExit(f"{look}: nessuna stoffa da legare")

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones, inv = rig.data.edit_bones, rig.matrix_world.inverted()
if any(parent == "CLOTH-root" for parent, _ in chains.values()):
    hips = bones["DEF-hips"]
    root = bones.new("CLOTH-root")
    root.head, root.tail, root.roll = hips.head, hips.head + (hips.tail - hips.head).normalized() * 0.05, hips.roll
    root.parent = hips
for name, (parent, points) in chains.items():
    up = bones[parent]
    for n in (0, 1):
        bone = bones.new(f"{name}.{n + 1}")
        bone.head, bone.tail = inv @ Vector(points[n]), inv @ Vector(points[n + 1])
        out = Vector((points[n][0], points[n][1], 0)).normalized()
        bone.align_roll(inv.to_3x3() @ out)  # +Z verso l'esterno: la stessa rotazione muove allo stesso modo ogni catena
        bone.parent, bone.use_connect, bone.use_deform = up, False, True
        up = bone
bpy.ops.object.mode_set(mode="OBJECT")

full = np.concatenate([W * keep[:, None]] + [w[:, None] for w in extra.values()], 1)
labels = names + list(extra)
touched = np.stack(list(extra.values()), 1).sum(1) > 1e-4
# otto ossa al massimo; si toglie il nono peso a tutti, cosi' un osso che esce non lascia un salto tra due vertici
full = np.maximum(full - np.sort(full, 1)[:, -9][:, None], 0)
order = np.argsort(-full, axis=1)[:, :8]
kept = np.take_along_axis(full, order, 1)
print("CLOTH", look, "pesi persi nel taglio a 8 ossa: media", round(float((1 - kept.sum(1))[touched].mean()), 3), "massimo", round(float((1 - kept.sum(1))[touched].max()), 3))
for label in extra:
    body.vertex_groups.new(name=label)
index = [int(i) for i in np.nonzero(touched[weld])[0]]
for g in body.vertex_groups:
    g.remove(index)
for i in index:
    j = weld[i]
    total = kept[j].sum()
    for c, x in zip(order[j], kept[j]):
        if x > 1e-4:
            body.vertex_groups[labels[c]].add([i], float(x / total), "REPLACE")
# via i triangoli ad area zero delle basi image-to-3D (i vertici coincidono: non resta nessun buco) e le schegge isolate
bm = bmesh.new()
bm.from_mesh(me)
if look in SCRAPS:
    home = np.arange(len(P))
    while True:
        lower = home.copy()
        np.minimum.at(lower, E[:, 0], home[E[:, 1]])
        if (lower == home).all():
            break
        home = lower
    size = np.bincount(home, minlength=len(P))[home]
    crumb = (size < 40) & (np.abs(P - SCRAPS[look]).max(1) < 0.02)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(crumb[weld])[0]], context="VERTS")
    print("CLOTH", look, "avanzi tolti", int(crumb.sum()))
flat_faces = [f for f in bm.faces if f.calc_area() < 1e-10]
bmesh.ops.delete(bm, geom=flat_faces, context="FACES")
print("CLOTH", look, "triangoli ad area zero tolti", len(flat_faces))
bm.to_mesh(me)
bm.free()
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_skins=True, export_animations=False,
                          export_image_format="AUTO", export_tangents=False, export_influence_nb=8)
