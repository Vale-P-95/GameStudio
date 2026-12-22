"""Separa i pesi di braccia e busto di un outfit di Wren gia' legato. Non toglie nessuna faccia.

Uso:
  blender -b --python fix_arm_weights.py -- <outfit.glb> <out.glb> [--blend 0.05]

Perche': rig_outfit_body.py trasferisce i pesi dal corpo di Wren per vicinanza. In posa A le mani
pendono vicino ai fianchi, quindi giacca e fianchi prendono pesi della mano, e maniche e mani
prendono pesi del busto; con le braccia alzate quelle zone si stirano in lembi.

Come: la mesh della base e' intera, maniche e giacca si toccano solo all'ascella e alla spalla.
Si parte da vertici sicuri (vicini alle ossa del braccio; vicini all'asse del corpo) e si misura la
distanza lungo la superficie: ogni vertice va al gruppo piu' vicino. Lontano dal confine il braccio
segue solo il braccio e il busto solo il busto; a cavallo del confine i pesi sfumano in --blend metri.

La versione del 22/12 mattina (PR 314) tagliava le facce che si stiravano: lasciava strappi sulle
maniche e sulla mano sinistra, quindi e' stata sostituita. Va eseguito sull'outfit senza tagli.
"""
import argparse
import heapq
import math
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--blend", type=float, default=0.05)
ap.add_argument("--hand", type=float, default=0.022, help="metri dalle ossa entro cui e' certo che sia la mano")
ap.add_argument("--bag-x", type=float, default=0.0,
                help="solo se la base fonde borsa e mano (look di base: 0.27): mezza larghezza entro cui sta la borsa")
ap.add_argument("--bag-gap", type=float, default=0.065, help="distanza minima della borsa dalle ossa della mano")
ap.add_argument("--top", type=float, default=1.12, help="quota (m) sopra cui restano i pesi originali")
args = ap.parse_args(argv)

ARM = ("upper_arm", "forearm", "hand", "f_", "thumb", "palm")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.inp)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
me = obj.data
mw = rig.matrix_world


def is_arm(name):
    return any(k in name for k in ARM)


def seg_dist(pts, pred):
    best = np.full(len(pts), 1e9)
    for b in rig.data.bones:
        if not (b.use_deform and pred(b.name)):
            continue
        p, q = np.array(mw @ b.head_local), np.array(mw @ b.tail_local)
        d = q - p
        t = np.clip((pts - p) @ d / max(d @ d, 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(pts - (p + t[:, None] * d), axis=1))
    return best


co = np.array([obj.matrix_world @ v.co for v in me.vertices])
# la base ha vertici doppi sulle cuciture UV: si uniscono solo per il calcolo
key = np.round(co / 1e-5).astype(np.int64)
_, first, weld = np.unique(key, axis=0, return_index=True, return_inverse=True)
weld = weld.ravel()
P = co[first]
da, db = seg_dist(P, is_arm), seg_dist(P, lambda n: not is_arm(n))
ax = np.abs(P[:, 0])
# sotto i 0,92 m solo la mano (la borsa le pende accanto); sopra anche le maniche larghe
low = P[:, 2] < 0.92
seed_a = (ax > 0.2) & np.where(low, da < args.hand, (da < 0.045) | ((da < 0.1) & (da < 0.45 * db)))
# borse e cinture: accanto alla mano ma fuori dal suo spessore, anche se la base le fonde con le dita
bag = (P[:, 2] < 1.0) & (ax < args.bag_x) & (da > args.bag_gap)
seed_a &= ~bag
seed_b = (ax < 0.13) | (P[:, 2] < 0.55) | bag
adj = [[] for _ in P]
for e in me.edges:
    i, j = weld[e.vertices[0]], weld[e.vertices[1]]
    if i != j:
        w = float(np.linalg.norm(P[i] - P[j]))
        adj[i].append((j, w))
        adj[j].append((i, w))


def geodesic(seeds):
    dist = np.full(len(P), np.inf)
    heap = [(0.0, int(i)) for i in np.nonzero(seeds)[0]]
    dist[seeds] = 0.0
    heapq.heapify(heap)
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j, w in adj[i]:
            if d + w < dist[j]:
                dist[j] = d + w
                heapq.heappush(heap, (d + w, j))
    return dist


ga, gb = geodesic(seed_a), geodesic(seed_b)
none = np.isinf(ga) & np.isinf(gb)
known = np.nonzero(~none)[0]
kd = KDTree(len(known))
for i in known:
    kd.insert(P[i], int(i))
kd.balance()
for i in np.nonzero(none)[0]:  # pezzi staccati senza semi: come la superficie piu' vicina
    j = kd.find(P[i])[1]
    ga[i], gb[i] = ga[j], gb[j]
ga, gb = np.minimum(ga, 10), np.minimum(gb, 10)
s = (gb - ga) / 2  # >0 lato braccio, metri dal confine
t = np.clip(s / args.blend * 0.5 + 0.5, 0, 1)
frac = t * t * (3 - 2 * t)

names = [g.name for g in obj.vertex_groups]
arm_col = np.array([is_arm(n) for n in names])
Wm = np.zeros((len(P), len(names)))
for v in me.vertices:
    for g in v.groups:
        Wm[weld[v.index], g.group] = max(Wm[weld[v.index], g.group], g.weight)

# dita: su alcune maniche il trasferimento ha dato al gomito i pesi del pollice, e nella corsa ne usciva
# una punta di stoffa. Un vertice lontano dalle ossa delle dita segue l'avambraccio della sua parte.
finger = np.array([any(k in n for k in ("f_", "thumb", "palm")) for n in names])
far = seg_dist(P, lambda n: any(k in n for k in ("f_", "thumb", "palm", "hand"))) > 0.05
for side, mask in (("L", P[:, 0] > 0), ("R", P[:, 0] <= 0)):
    sel = np.nonzero(far & mask)[0]
    Wm[sel, names.index("DEF-forearm." + side)] += Wm[np.ix_(sel, finger)].sum(1)
    Wm[np.ix_(sel, finger)] = 0
print("ARMFIX vertici con pesi di dita lontane", int(far.sum()))


def part(cols, need):
    """Pesi normalizzati delle sole colonne cols; dove mancano, quelli del vicino lungo la superficie."""
    M = Wm * cols
    tot = M.sum(1)
    ok = tot > 0.05
    M[ok] /= tot[ok][:, None]
    src = np.where(ok, np.arange(len(P)), -1)
    dist = np.where(ok, 0.0, np.inf)
    heap = [(0.0, int(i)) for i in np.nonzero(ok)[0]]
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j, w in adj[i]:
            if d + w < dist[j]:
                dist[j], src[j] = d + w, src[i]
                heapq.heappush(heap, (d + w, j))
    lost = np.nonzero((src < 0) & need)[0]
    good = np.nonzero(ok)[0]
    k2 = KDTree(len(good))
    for i in good:
        k2.insert(P[i], int(i))
    k2.balance()
    for i in lost:
        src[i] = k2.find(P[i])[1]
    src = np.where(src < 0, 0, src)
    return M[src]


A, B = part(arm_col, frac > 0), part(~arm_col, frac < 1)
new = A * frac[:, None] + B * (1 - frac[:, None])
# leviga dove i pesi presi dal vicino fanno scalini
touch = np.abs(new - Wm).sum(1) > 0.02
for _ in range(6):
    nxt = new.copy()
    for i in np.nonzero(touch)[0]:
        if adj[i]:
            nxt[i] = 0.5 * new[i] + 0.5 * np.mean([new[j] for j, _ in adj[i]], axis=0)
    new = nxt
# spalle: collo, mantella e giacca sono strati vicini che devono muoversi insieme, e li' i pesi
# trasferiti dal corpo erano giusti. La correzione sfuma tra --top e --top + 0,1 m.
k = np.clip((args.top + 0.1 - P[:, 2]) / 0.1, 0, 1)[:, None]
k = k * k * (3 - 2 * k)
new = new * k + Wm / np.maximum(Wm.sum(1), 1e-6)[:, None] * (1 - k)
order = np.argsort(-new, axis=1)[:, :4]
for g in obj.vertex_groups:
    g.remove(range(len(me.vertices)))
per = [[] for _ in names]
for v in range(len(me.vertices)):
    i = weld[v]
    tot = new[i, order[i]].sum()
    for c in order[i]:
        if new[i, c] > 1e-4:
            obj.vertex_groups[int(c)].add([v], float(new[i, c] / tot), "REPLACE")

# controllo: quante facce si stirano con le braccia alzate
rest = co
for rot in ((-150.0, 0.0), (-90.0, 0.0), (0.0, 70.0)):
    for side, sign in (("L", 1), ("R", -1)):
        pb = rig.pose.bones["DEF-upper_arm." + side]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (math.radians(rot[0]), 0.0, sign * math.radians(rot[1]))
    bpy.context.view_layer.update()
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    dm = ev.to_mesh()
    pos = np.array([obj.matrix_world @ v.co for v in dm.vertices])
    ev.to_mesh_clear()
    E = np.array([e.vertices[:] for e in me.edges])
    l0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
    l1 = np.linalg.norm(pos[E[:, 0]] - pos[E[:, 1]], axis=1)
    long_ = l1 > 3 * l0 + 0.02
    print("ARMFIX posa", rot, "spigoli stirati", int(long_.sum()), "max m", round(float((l1 - l0).max()), 3))
for side in "LR":
    rig.pose.bones["DEF-upper_arm." + side].rotation_euler = (0, 0, 0)
print("ARMFIX vertici cambiati", int(touch.sum()), "su", len(P), "braccio", int((s > 0).sum()))
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=args.out, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
