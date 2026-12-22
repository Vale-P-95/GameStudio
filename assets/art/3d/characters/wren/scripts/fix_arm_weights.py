"""Toglie i pesi delle braccia dai vertici del busto di un outfit di Wren gia' legato.

Uso:
  blender -b --python fix_arm_weights.py -- <outfit.glb> <out.glb> [--ratio 0.75]

Perche': rig_outfit_body.py trasferisce i pesi dal corpo di Wren piegato in posa A. Le mani
pendono vicino ai fianchi, quindi giacca e fianchi prendono pesi della mano e dell'avambraccio;
con le braccia sopra la testa (Ledge_Climb, Climb) quei vertici salgono e la giacca si stira
in lembi lunghi fino alla mano. Qui, per ogni vertice con pesi del braccio, si misura la
distanza dalle ossa del braccio e da quelle del corpo (in posa di riposo): se il vertice e'
piu' vicino al corpo (distanza braccio > ratio * distanza corpo), i pesi del braccio si
tolgono e il resto si normalizza; se non resta nulla, prende i pesi del vicino piu' prossimo
senza braccio.
"""
import argparse
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--ratio", type=float, default=0.75)
ap.add_argument("--bridge-stretch", type=float, default=3.0)
ap.add_argument("--bridge-top", type=float, default=1.25)
ap.add_argument("--scrap-frac", type=float, default=0.01)
args = ap.parse_args(argv)

ARM = ("upper_arm", "forearm", "hand", "f_", "thumb", "palm")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.inp)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
rig.data.pose_position = "REST"
mw = rig.matrix_world


def segs(pred):
    out = []
    for b in rig.data.bones:
        if b.use_deform and pred(b.name):
            out.append((np.array(mw @ b.head_local), np.array(mw @ b.tail_local)))
    return out


def is_arm(name):
    return any(k in name for k in ARM)


arm_segs = segs(is_arm)
body_segs = segs(lambda n: not is_arm(n))


def dist(p, ss):
    best = 1e9
    for a, b in ss:
        ab = b - a
        t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-9), 0.0, 1.0)
        best = min(best, float(np.linalg.norm(p - (a + t * ab))))
    return best


arm_idx = {g.index for g in obj.vertex_groups if is_arm(g.name)}
co = [obj.matrix_world @ v.co for v in obj.data.vertices]
fixed, orphan = 0, []
for v in obj.data.vertices:
    aw = [g for g in v.groups if g.group in arm_idx and g.weight > 0.0]
    if not aw:
        continue
    p = np.array(co[v.index])
    if dist(p, arm_segs) <= args.ratio * dist(p, body_segs):
        continue
    for g in aw:
        obj.vertex_groups[g.group].remove([v.index])
    rest = [g for g in v.groups if g.weight > 0.0]
    tot = sum(g.weight for g in rest)
    if tot <= 1e-6:
        orphan.append(v.index)
    else:
        for g in rest:
            g.weight /= tot
    fixed += 1

if orphan:
    ok = [v.index for v in obj.data.vertices if v.index not in set(orphan) and any(g.weight > 0 for g in v.groups)]
    kd = KDTree(len(ok))
    for i in ok:
        kd.insert(co[i], i)
    kd.balance()
    for i in orphan:
        _, j, _ = kd.find(co[i])
        for g in obj.data.vertices[j].groups:
            obj.vertex_groups[g.group].add([i], g.weight, "REPLACE")
print("ARMFIX vertices", fixed, "orphans", len(orphan), "of", len(obj.data.vertices))
# ponti: Hunyuan fonde la mano e l'avambraccio col fianco della giacca. Con le braccia alzate
# (in alto e in avanti) quelle facce si allungano di molte volte: sotto la spalla si tolgono.
import bmesh  # noqa: E402
import math  # noqa: E402

rig.data.pose_position = "POSE"
me = obj.data
rest = np.array([v.co[:] for v in me.vertices])
bad_faces = set()
for rot in ((-150.0, 0.0, 0.0), (-90.0, 0.0, 0.0), (0.0, 0.0, 70.0)):
    for side in ("L", "R"):
        pb = rig.pose.bones.get("DEF-upper_arm." + side)
        if pb:
            pb.rotation_mode = "XYZ"
            sign = 1.0 if side == "L" else -1.0
            pb.rotation_euler = (math.radians(rot[0]), 0.0, sign * math.radians(rot[2]))
    bpy.context.view_layer.update()
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    dm = ev.to_mesh()
    pos = np.array([v.co[:] for v in dm.vertices])
    ev.to_mesh_clear()
    for f in me.polygons:
        vs = list(f.vertices)
        if max(rest[i][2] for i in vs) > args.bridge_top:
            continue
        for a_, b_ in zip(vs, vs[1:] + vs[:1]):
            lr = np.linalg.norm(rest[a_] - rest[b_])
            if np.linalg.norm(pos[a_] - pos[b_]) > args.bridge_stretch * lr + 0.02:
                bad_faces.add(f.index)
                break
for pb in rig.pose.bones:
    pb.rotation_euler = (0.0, 0.0, 0.0)
    pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
edge_verts = {v.index for i in bad_faces for v in bm.faces[i].verts}
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad_faces], context="FACES")
# the cut leaves scraps of the fused hip that still follow the hand: drop the small pieces
# that touched a removed bridge (the base is not welded, so coincident verts join pieces)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
parent = list(range(len(bm.verts)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


kd2 = KDTree(len(bm.verts))
for v in bm.verts:
    kd2.insert(v.co, v.index)
kd2.balance()
for v in bm.verts:
    for _, j, _ in kd2.find_range(v.co, 1e-5):
        parent[find(v.index)] = find(j)
for f in bm.faces:
    r0 = find(f.verts[0].index)
    for v in f.verts[1:]:
        parent[find(v.index)] = r0
sizes = {}
for f in bm.faces:
    k = find(f.verts[0].index)
    sizes[k] = sizes.get(k, 0) + 1
touched = {find(v.index) for v in bm.verts if v.index in edge_verts}
limit = args.scrap_frac * len(bm.faces)
scraps = [f for f in bm.faces if find(f.verts[0].index) in touched and sizes[find(f.verts[0].index)] < limit]
bmesh.ops.delete(bm, geom=scraps, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(me)
bm.free()
print("ARMFIX bridge faces removed", len(bad_faces), "scrap faces", len(scraps))
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=args.out, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
