"""Falde del cappotto che seguono la gamba che coprono (22/12/2026).

Uso:
  blender -b --python fix_coat_weights.py -- <outfit.glb> <out.glb>

Da eseguire dopo seal_collar.py. I pesi automatici mescolavano bacino, cosce e stinchi vertice per vertice:
nella corsa il ginocchio bucava la falda davanti e l'orlo si arricciava tra le gambe.

Come: ogni vertice tra ginocchio e vita che sta fuori dalla superficie della gamba prende i pesi della gamba
che ha sotto (cosi' non la puo' attraversare), un po' piu' legati al bacino dietro e ai lati, senza salti tra
destra e sinistra. Sotto il ginocchio solo una parte segue lo stinco: la stoffa scende senza piegarsi con lui.
Borsa, cintura e tasche rigide sul bacino non cambiano. Forma e texture non si toccano.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
TOP, GAP, SHIN = 0.90, 0.008, 0.25

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
me = obj.data
names = [g.name for g in obj.vertex_groups]
HIPS = names.index("DEF-hips")
THIGH = {s: names.index("DEF-thigh." + s) for s in "LR"}
CALF = {s: names.index("DEF-shin." + s) for s in "LR"}
mw = np.array(obj.matrix_world)
raw = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
_, first, w = np.unique(np.round(raw / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
w = w.ravel()
P = raw[first]
W = np.zeros((len(P), len(names)))
for v in me.vertices:
    for g in v.groups:
        W[w[v.index], g.group] = max(W[w[v.index], g.group], g.weight)
W /= np.maximum(W.sum(1), 1e-6)[:, None]
faces = [[int(w[i]) for i in p.vertices] for p in me.polygons]
bvh = BVHTree.FromPolygons([tuple(p) for p in P], faces)


def joint(name):
    return np.array((rig.matrix_world @ rig.data.bones[name].head_local)[:])


axis = {s: [joint(f"DEF-{b}.{s}") for b in ("thigh", "shin", "foot")] for s in "LR"}


def leg_centre(side, z):
    hip, knee, ankle = axis[side]
    a, b = (hip, knee) if z > knee[2] else (knee, ankle)
    k = np.clip((a[2] - z) / (a[2] - b[2]), 0, 1)
    return a + (b - a) * k


KNEE = axis["L"][1][2]


def leg_under(point, side):
    """Pesi (coscia, stinco) della gamba sotto il punto, e distanza del punto dalla sua superficie."""
    z = min(point[2], axis[side][0][2] - 0.02)
    c = leg_centre(side, z)
    d = np.array([point[0] - c[0], point[1] - c[1], 0.0])
    r = np.linalg.norm(d)
    if r < 0.02:
        return None
    hit, _, face, dist = bvh.ray_cast(Vector((c[0], c[1], z)), Vector(d / r), r + 0.002)
    if hit is None or r - dist < GAP:
        return None
    v = faces[face]
    k = 1 / (1e-4 + np.linalg.norm(P[v] - np.array(hit[:]), axis=1))
    m = (W[v] * k[:, None]).sum(0) / k.sum()
    return m[THIGH[side]] + m[CALF[side]], (point - c) / r


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


LEGS = [HIPS, *THIGH.values(), *CALF.values()]
legs_only = W[:, LEGS + [names.index("DEF-spine.001")]].sum(1) > 0.98
band = np.nonzero(legs_only & (P[:, 2] < TOP) & (P[:, 2] > 0.28) & (W[:, HIPS] < 0.97))[0]
target, coat = {}, []
for i in band:
    p = P[i]
    # davanti le due falde sono separate; dietro il pannello e' uno solo e passa da una gamba all'altra
    wide = 0.02 + 0.07 * ramp(p[1], -0.05, 0.08)
    left = ramp(p[0], -wide, wide)
    mix, got = np.zeros(len(names)), False
    for side, share in (("L", left), ("R", 1 - left)):
        if share < 1e-3:
            continue
        under = leg_under(p, side)
        if under is None:
            mix[HIPS] += share
            continue
        got = True
        leg, way = under
        follow = 0.72 + 0.28 * ramp(-way[1], -0.2, 0.5)
        leg *= follow
        calf = leg * SHIN * ramp(KNEE - p[2], -0.02, 0.15)
        mix[THIGH[side]] += share * (leg - calf)
        mix[CALF[side]] += share * calf
        mix[HIPS] += share * (1 - leg)
    # un vertice tra le due gambe conta solo se e' fuori da quella del suo lato
    if got and leg_under(p, "L" if p[0] > 0 else "R") is not None:
        target[int(i)] = mix / mix.sum()
        coat.append(int(i))
new = W.copy()
for i in coat:
    new[i] = target[i]
# sfumatura lungo la superficie: niente gradini tra vertici vicini
is_coat = np.zeros(len(P), bool)
is_coat[coat] = True
E = np.array(sorted({(min(a, b), max(a, b)) for f in faces for a, b in zip(f, f[1:] + f[:1]) if a != b}))
E = np.concatenate([E, E[:, ::-1]])
E = E[is_coat[E[:, 0]]]
for _ in range(14):
    total, count = np.zeros_like(new), np.zeros(len(P))
    np.add.at(total, E[:, 0], new[E[:, 1]])
    np.add.at(count, E[:, 0], 1)
    ok = is_coat & (count > 0)
    new[ok] = 0.5 * new[ok] + 0.5 * total[ok] / count[ok][:, None]
print("COAT vertici", len(coat), "su", len(band), "variazione media", np.abs(new[coat] - W[coat]).sum(1).mean().round(2))

changed = is_coat[w]
order = np.argsort(-new, axis=1)[:, :4]
idx = [int(i) for i in np.nonzero(changed)[0]]
for g in obj.vertex_groups:
    g.remove(idx)
for i in idx:
    j = w[i]
    tot = new[j, order[j]].sum()
    for c in order[j]:
        if new[j, c] > 1e-4:
            obj.vertex_groups[int(c)].add([i], float(new[j, c] / tot), "REPLACE")
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=dst, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
