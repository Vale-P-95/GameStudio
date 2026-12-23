"""Scheletro dello squonk: quello dei quattro zampe più occhi, palpebre, sopracciglia, orecchie, mento e pancia molle.

blender -b squonk_corpo.blend -P rig_squonk.py -- squonk_rig.toml occhi.json uscita.blend
"""

import os, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)

import json, math, os, sys, tomllib
import bpy, numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1 :]
sys.path.insert(0, os.path.join(REPO, "tools", "creature_pipeline", "blender"))
import rig_quadruped as rq

cfg = tomllib.load(open(A[0], "rb"))
occhi = json.load(open(A[1]))
ob = bpy.data.objects["Squonk"]
V = np.array([v.co[:] for v in ob.data.vertices])
arm, rep = rq.build(cfg, ob, V)
bpy.context.view_layer.objects.active = arm
rep["bind"] = {k: str(v)[:300] for k, v in rq.bind(arm, ob, "auto").items()}
print("LEGS", rep["legs"])
print("BIND", rep["bind"])
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones


def osso(n, h, t, par):
    b = eb.new(n)
    b.head, b.tail = Vector(h), Vector(t)
    b.parent = eb[par]
    z = Vector((1, 0, 0)).cross((b.tail - b.head).normalized())
    if z.length > 1e-4:
        b.align_roll(z)


for S, s in (("L", 1), ("R", -1)):
    C = Vector(occhi[S]["C"])
    g = Vector(occhi[S]["gaze"])
    osso("eye." + S, C, C + g * 0.02, "head")
    osso("lid_up." + S, C, C + Vector((0, -0.016, 0.008)), "head")
    osso("lid_low." + S, C, C + Vector((0, -0.016, -0.008)), "head")
    osso("brow." + S, (0.030 * s, -0.150, 0.150), (0.030 * s, -0.192, 0.156), "head")
    osso("ear_01." + S, (0.052 * s, -0.146, 0.172), (0.069 * s, -0.150, 0.153), "head")
    osso("ear_02." + S, (0.069 * s, -0.150, 0.153), (0.081 * s, -0.144, 0.126), "ear_01." + S)
osso("chin", (0, -0.150, 0.092), (0, -0.205, 0.078), "head")
osso("belly", (0, 0.010, 0.125), (0, 0.010, 0.045), "spine_02")
bpy.ops.object.mode_set(mode="OBJECT")
idx = [b.name for b in arm.data.bones]
k = {n: i for i, n in enumerate(idx)}
g = {gr.index: k.get(gr.name, -1) for gr in ob.vertex_groups}
W = np.zeros((len(V), len(idx)))
for v in ob.data.vertices:
    for q in v.groups:
        if g[q.group] >= 0:
            W[v.index, g[q.group]] = q.weight
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
x, y, z = V.T
ax = np.abs(x)


def dai(n, m):
    global W
    W *= (1 - m)[:, None]
    W[:, k[n]] += m


# la testa e' rigida davanti alle pieghe del collo
te = st(-0.120, -0.150, y)
W *= (1 - te)[:, None]
W[:, k["head"]] += te
for S, s in (("L", 1), ("R", -1)):
    lato = st(-0.002, 0.002, x * s)
    # sopracciglio: il cuscino sopra l'occhio
    dai(
        "brow." + S,
        0.95
        * st(0.006, 0.016, x * s)
        * st(0.060, 0.046, x * s)
        * st(0.1405, 0.149, z + (ax - 0.031) * 0.34)
        * st(0.178, 0.160, z)
        * st(-0.150, -0.172, y),
    )
    # orecchio: fuori dal cranio, piu' libero verso la punta
    gs = np.interp(z, [0.120, 0.130, 0.140, 0.150, 0.158, 0.166, 0.174], [0.066, 0.064, 0.058, 0.058, 0.054, 0.052, 0.052])
    e = st(0, 0.006, x * s - gs) * st(-0.172, -0.162, y) * st(-0.116, -0.126, y) * st(0.118, 0.123, z) * st(0.182, 0.172, z)
    dai("ear_01." + S, e)
    dai("ear_02." + S, e * st(0.158, 0.142, z))
dai("chin", 0.9 * st(0.0985, 0.090, z + 6 * np.maximum(ax - 0.0, 0) ** 2) * st(-0.165, -0.195, y) * st(0.046, 0.030, ax))
dai(
    "belly",
    0.85
    * st(0.100, 0.055, z)
    * st(-0.115, -0.06, y)
    * st(0.125, 0.075, y)
    * (1 - W[:, [i for i, n in enumerate(idx) if n.startswith(("front_", "hind_"))]].sum(1)),
)
# la coscia comincia alla sua piega: davanti il fianco segue la schiena
co_ = [i for i, n in enumerate(idx) if n.startswith("hind_")]
piega = st(-0.017, 0.017, y - np.interp(z, [0.03, 0.05, 0.10, 0.15], [0.010, 0.018, 0.038, 0.045]))[:, None]
tolto = (W[:, co_] * (1 - piega)).sum(1)
W[:, co_] *= piega
W[:, k["spine_02"]] += tolto
# fianchi: i pesi automatici saltano da un osso all'altro fra vertici vicini e la pelle si strappa; li si diffonde sulla maglia
E_ = np.array([e.vertices[:] for e in ob.data.edges])
fi = st(-0.115, -0.085, y) * st(0.150, 0.115, y) * st(0.022, 0.040, z)
for _ in range(30):
    S_, n_ = np.zeros_like(W), np.zeros(len(W))
    for a_, b_ in ((0, 1), (1, 0)):
        np.add.at(S_, E_[:, a_], W[E_[:, b_]])
        np.add.at(n_, E_[:, a_], 1)
    W += 0.6 * fi[:, None] * (S_ / n_.clip(1)[:, None] - W)
W[W < 0.004] = 0
W = np.maximum(W - np.sort(W, 1)[:, -5][:, None], 0)  # al piu' quattro ossa, tolte con continuita': niente strappi
W /= W.sum(1, keepdims=True)


def scrivi(o, Q):
    o.vertex_groups.clear()
    for i, n in enumerate(idx):
        J = np.nonzero(Q[:, i])[0]
        if not len(J):
            continue
        gr = o.vertex_groups.new(name=n)
        for val in np.unique(np.round(Q[J, i], 3)):
            gr.add(J[np.round(Q[J, i], 3) == val].tolist(), float(val), "REPLACE")


scrivi(ob, W)
from scipy.spatial import cKDTree

tr = cKDTree(V)
for o in [o for o in bpy.data.objects if o.type == "MESH" and o is not ob]:
    P = np.array([v.co[:] for v in o.data.vertices])
    Q = np.zeros((len(P), len(idx)))
    S = o.name[-1]
    if o.name.startswith("Eye"):
        Q[:, k["eye." + S]] = 1
    elif o.name.startswith("Lid_Up"):
        Q[:, k["lid_up." + S]] = 1
    elif o.name.startswith("Lid_Low"):
        Q[:, k["lid_low." + S]] = 1
    elif o.name.startswith("Hairs"):
        n = 50
        for i in range(0, len(P), n):
            Q[i : i + n] = W[tr.query(P[i])[1]]
    else:
        Q[:] = W[tr.query(P)[1]]
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    scrivi(o, Q)
print("OSSA", len(idx), "max infl", int((W > 0).sum(1).max()), {n: int((W[:, k[n]] > 0.3).sum()) for n in idx})
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[2]))
