"""Collo, colletti e cappucci continui sul taglio della testa innestata (22/12/2026).

Uso:
  blender -b --python seal_collar.py -- <outfit.glb> <out.glb>

Da eseguire per ultimo, dopo graft.py, fix_arm_weights.py e brow_colour.py.

Perche': graft.py taglia la base a mezzo collo e lega alla testa tutto cio' che sta sopra il piano della
mascella. Sopra quel piano ci sono pero' anche il bavero di pelliccia, i cappucci e le sciarpe: quando
Wren gira la testa la meta' alta del bavero la seguiva e quella bassa no, e in gioco si apriva uno
strappo. Inoltre alcune basi hanno isole UV staccate di 0,1-0,3 mm, che si leggono come puntini neri.

Come:
  1. i vertici di bordo a meno di --weld metri tra loro vanno nello stesso punto (UV e normali restano);
  2. per ogni punto del pezzo di testa si misura lungo la superficie la distanza dal taglio e quella
     dalla testa vera (viso e capelli). Il collo sfuma da busto a testa, il bavero resta con il busto
     perche' lungo la superficie la testa gli e' lontana;
  3. sul taglio i due lati prendono gli stessi pesi, sfumati nel busto in --blend metri.
Texture e forma non si toccano (REGOLE §3.10).
"""
import argparse
import heapq
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

ap = argparse.ArgumentParser()
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--weld", type=float, default=0.0004)
ap.add_argument("--blend", type=float, default=0.03)
ap.add_argument("--head-z", type=float, default=1.50, help="quota (m) sopra cui e' tutto testa, cappelli compresi")
ap.add_argument("--jaw-z", type=float, default=1.45, help="quota sopra cui e' testa entro --jaw-r dall'asse")
ap.add_argument("--jaw-r", type=float, default=0.09)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.inp)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
me = obj.data
head_mats = {i for i, m in enumerate(me.materials) if m.name.endswith(("_Head", "_Hair"))}
names = [g.name for g in obj.vertex_groups]
HEAD = names.index("DEF-head")


def tree(points):
    kd = KDTree(len(points))
    for i, p in enumerate(points):
        kd.insert(p, i)
    kd.balance()
    return kd


def weld_map(co):
    _, first, w = np.unique(np.round(co / 2e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    return first, w.ravel()


def boundary(w):
    """Vertici (indici saldati) dei lati con una sola faccia."""
    count = {}
    for p in me.polygons:
        vs = [int(w[i]) for i in p.vertices]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            if a != b:
                k = (min(a, b), max(a, b))
                count[k] = count.get(k, 0) + 1
    return np.array(sorted({v for k, c in count.items() if c == 1 for v in k}), int)


inv = np.array(obj.matrix_world.inverted())
mw = np.array(obj.matrix_world)
raw = np.array([v.co[:] for v in me.vertices])
co = raw @ mw[:3, :3].T + mw[:3, 3]

# 1. microfessure tra isole UV
first, w = weld_map(co)
edge = boundary(w)
before = len(edge)
pts = co[first[edge]]
kd = tree(pts)
root = np.arange(len(edge))
for i in range(len(edge)):
    if root[i] != i:
        continue
    for _, j, _ in kd.find_range(pts[i], args.weld):
        if j > i and root[j] == j:
            root[j] = i
target = {int(edge[i]): pts[root == root[i]].mean(0) for i in range(len(edge))}
for v in range(len(co)):
    if int(w[v]) in target:
        co[v] = target[int(w[v])]
first, w = weld_map(co)
print("SEAL microfessure: vertici di bordo", before, "->", len(boundary(w)))

# 2. pesi del pezzo di testa
P = co[first]
n = len(P)
in_head = np.zeros(n, bool)
in_body = np.zeros(n, bool)
adj = [set() for _ in range(n)]
for p in me.polygons:
    vs = [int(w[i]) for i in p.vertices]
    (in_head if p.material_index in head_mats else in_body)[vs] = True
    for a, b in zip(vs, vs[1:] + vs[:1]):
        if a != b:
            adj[a].add(b)
            adj[b].add(a)
W = np.zeros((n, len(names)))
for v in me.vertices:
    for g in v.groups:
        W[w[v.index], g.group] = max(W[w[v.index], g.group], g.weight)
W /= np.maximum(W.sum(1), 1e-6)[:, None]
bd = boundary(w)
neck = P[bd, 2] < args.jaw_z
hb, bb = bd[in_head[bd] & neck], bd[in_body[bd] & neck]
kd_b = tree(P[bb])
seam = np.array([i for i in hb if kd_b.find(P[i])[2] < 0.015], int)
bseam = P[bb]


def geodesic(seeds):
    dist = np.full(n, np.inf)
    dist[seeds] = 0.0
    heap = [(0.0, int(i)) for i in seeds]
    heapq.heapify(heap)
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j in adj[i]:
            if in_head[j]:
                e = d + float(np.linalg.norm(P[i] - P[j]))
                if e < dist[j]:
                    dist[j] = e
                    heapq.heappush(heap, (e, j))
    return dist


r = np.hypot(P[:, 0], P[:, 1] + 0.018)
sure = np.nonzero(in_head & ((P[:, 2] > args.head_z) | ((P[:, 2] > args.jaw_z) & (r < args.jaw_r))))[0]
ds, dh = geodesic(seam), geodesic(sure)
frac = np.where(np.isinf(dh), 0.0, np.where(np.isinf(ds), 1.0, ds / np.maximum(ds + dh, 1e-6)))
# isole staccate da entrambi: come il punto piu' vicino gia' risolto
lost = in_head & np.isinf(dh) & np.isinf(ds)
ok = np.nonzero(in_head & ~lost)[0]
kd_ok = tree(P[ok])
for i in np.nonzero(lost)[0]:
    frac[i] = frac[ok[kd_ok.find(P[i])[1]]]
frac = frac * frac * (3 - 2 * frac)

# campo comune dei pesi del busto sul taglio: media gaussiana dei soli vertici del busto
body = np.nonzero(in_body & (P[:, 2] > P[bb, 2].min() - 0.03) & (P[:, 2] < args.head_z))[0]
kd_body = tree(P[body])


def field(point, sigma=0.012):
    near = kd_body.find_n(point, 60)
    d = np.array([q[2] for q in near])
    k = np.exp(-0.5 * ((d - d.min()) / sigma) ** 2)
    return (W[body[[q[1] for q in near]]] * k[:, None]).sum(0) / k.sum()


new = W.copy()
for i in np.nonzero(in_head)[0]:
    f = frac[i]
    new[i] = 0.0
    if f < 1:
        new[i] = (1 - f) * field(P[i])
    new[i, HEAD] += f
# 3. il busto arriva sul taglio con gli stessi pesi
for i in np.nonzero(in_body & ~in_head)[0]:
    if P[i, 2] < P[bb, 2].min() - args.blend:
        continue
    d = kd_b.find(P[i])[2]
    k = max(0.0, 1 - d / args.blend)
    if k > 0:
        k = k * k * (3 - 2 * k)
        new[i] = (1 - k) * W[i] + k * field(P[i])
diff = [np.abs(new[i] - new[bb[kd_b.find(P[i])[1]]]).sum() / 2 for i in seam]
old = [np.abs(W[i] - W[bb[kd_b.find(P[i])[1]]]).sum() / 2 for i in seam]
print("SEAL salto di peso sul taglio p50/p95: prima", np.percentile(old, [50, 95]).round(2),
      "dopo", np.percentile(diff, [50, 95]).round(2), "vertici", len(seam))

order = np.argsort(-new, axis=1)[:, :4]
local = co @ inv[:3, :3].T + inv[:3, 3]
for g in obj.vertex_groups:
    g.remove(range(len(me.vertices)))
for v in me.vertices:
    v.co = local[v.index]
    i = w[v.index]
    tot = new[i, order[i]].sum()
    for c in order[i]:
        if new[i, c] > 1e-4:
            obj.vertex_groups[int(c)].add([v.index], float(new[i, c] / tot), "REPLACE")
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=args.out, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
