"""Seconda deformazione: porta il viso sui punti e sui contorni delle viste originali del concept H (22/12/2026).

Uso:
  blender -b --python match_concept.py -- <testa di shape_head.glb> <testa.glb> <camere.json>

shape_head.py usa la tavola multivista; qui il riferimento e' il concept approvato, in tre viste (fronte, tre quarti,
profilo) con angolo misurato (camere.json: scala, e per vista yaw, cx, cy, beccheggio). Per ogni punto le viste danno
insieme la posizione in tre dimensioni; per la mandibola si usa il contorno. Unita': 1000 per lato della vista.
"""
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst, cams = sys.argv[sys.argv.index("--") + 1:][:3]
rig = json.load(open(cams))
S = rig["scale"]
VIEWS = [(v["yaw"], v["cx"], v["cy"], v["pitch"]) for v in rig["views"]]
CENTRE = np.array([0.007, 0.0235, 0.530])
K = 1.1448 / 966
MARKS = {k: v for k, v in rig["marks"].items()}
# contorno della mandibola: (vista, lato dell'immagine, [(x, y)])
JAW = [
    (0, -1, [(258, 730), (285, 790), (325, 845), (375, 888)]),
    (0, 1, [(655, 770), (625, 815), (575, 858)]),
    (1, -1, [(180, 640), (181, 700), (195, 760), (225, 825), (262, 880)]),
    (2, -1, [(176, 480), (187, 525), (180, 600), (147, 650), (188, 830), (207, 868), (232, 905)]),
]
# spostamenti diretti in metri: orecchio destro piu' aderente, chioma destra meno larga
EXTRA = [((-0.29, 0.10, 0.52), (0.034, 0, 0)), ((-0.29, 0.10, 0.42), (0.026, 0, 0)), ((-0.42, -0.1, 0.75), (0.028, 0, 0)),
         ((-0.42, -0.1, 0.60), (0.028, 0, 0)), ((-0.36, -0.1, 0.88), (0.022, 0, 0)), ((0.29, 0.10, 0.52), (0, 0, 0)),
         ((0.27, 0.10, 0.40), (0, 0, 0)), ((0.40, 0.0, 0.75), (0, 0, 0))]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obj = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos"))
me = obj.data
V = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("co", V)
V = V.reshape(-1, 3) @ np.array(obj.matrix_world)[:3, :3].T + np.array(obj.matrix_world)[:3, 3]
bvh = BVHTree.FromPolygons([tuple(v) for v in V], [p.vertices[:] for p in me.polygons])


def axes(v):
    t, _, _, e = VIEWS[v]
    right = np.array([np.cos(t), np.sin(t), 0])
    ahead = np.array([-np.sin(t), np.cos(t), 0])
    return right, np.array([0, 0, np.cos(e)]) + ahead * np.sin(e)


def see(v, p):
    right, up = axes(v)
    return np.stack([VIEWS[v][1] + S * (p @ right), VIEWS[v][2] - S * (p @ up)], -1)


src_pts, move, soft = [], [], []
for name, (flat, *views) in MARKS.items():
    x, z = CENTRE[0] + (flat[0] - 483) * K, CENTRE[2] - (flat[1] - 483) * K
    hit = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0]
    if hit is None:  # punto sul bordo (mento): il vertice davanti piu' vicino in vista frontale
        near = np.nonzero(V[:, 1] < 0)[0]
        hit = V[near[np.argmin(np.hypot(V[near, 0] - x, V[near, 2] - z))]]
    p = np.array(hit)
    rows, goal = [], []
    for v, o in enumerate(views):
        if o:
            right, up = axes(v)
            d = np.array(o) - see(v, p)
            rows += [right * S, -up * S]
            goal += list(d)
    A, b = np.array(rows), np.array(goal)
    src_pts.append(p)
    move.append(np.linalg.solve(A.T @ A + np.eye(3) * 60.0 ** 2, A.T @ b))
    soft.append(0.004)
front = (V[:, 1] < -0.10) & (V[:, 2] < 0.72)
for v, side, pts in JAW:
    q = see(v, V)
    right, _ = axes(v)
    for x, y in pts:
        band = np.nonzero(front & (np.abs(q[:, 1] - y) < 3.5) & (V[:, 2] > 0.14))[0]
        k = band[np.argmax(q[band, 0] * side)]
        d = x - q[k, 0]
        print("CONTORNO vista", v, (x, y), "scarto", round(float(d), 1))
        if abs(d) < 60:
            src_pts.append(V[k])
            move.append(right * d / S)
            soft.append(0.02)
for at, by in EXTRA:
    src_pts.append(np.array(at))
    move.append(np.array(by, float))
    soft.append(0.01)
# fermi: collo in basso, nuca, sommita'
for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
    src_pts.append(np.array([0.007 + 0.13 * np.cos(a), 0.05 + 0.12 * np.sin(a), 0.08]))
    move.append(np.zeros(3))
    soft.append(0.004)
for x in (-0.3, 0, 0.3):
    for y, z in ((0.3, 0.3), (0.35, 0.6), (0.2, 0.9), (-0.1, 0.95)):
        src_pts.append(np.array([x, y, z]))
        move.append(np.zeros(3))
        soft.append(0.004)
A, M = np.array(src_pts), np.array(move)
n = len(A)
L = np.block([[np.linalg.norm(A[:, None] - A[None], axis=2) - np.diag(soft), np.c_[np.ones(n), A]],
              [np.c_[np.ones(n), A].T, np.zeros((4, 4))]])
coef = np.linalg.solve(L, np.vstack([M, np.zeros((4, 3))]))
out = V.copy()
for i in range(0, len(V), 20000):
    q = V[i:i + 20000]
    out[i:i + 20000] += np.linalg.norm(q[:, None] - A[None], axis=2) @ coef[:n] + np.c_[np.ones(len(q)), q] @ coef[n:]
_, weld = np.unique(np.round(V, 6), axis=0, return_inverse=True)
weld = weld.ravel()
pick = np.empty(weld.max() + 1, int)
pick[weld] = np.arange(len(weld))
E = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", E)
E = weld[E.reshape(-1, 2)]
E = np.unique(np.sort(E[E[:, 0] != E[:, 1]], axis=1), axis=0)


def melt(weight, rounds):
    """Distende la superficie dove weight > 0, come una membrana appesa ai bordi."""
    weight, pts = weight[pick], out[pick]
    a, b = E[weight[E].max(1) > 0].T
    count = np.bincount(np.r_[a, b], minlength=len(pts)).astype(float)
    use = np.nonzero((weight > 0) & (count > 0))[0]
    for _ in range(rounds):
        total = np.stack([np.bincount(np.r_[a, b], np.r_[pts[b, i], pts[a, i]], len(pts)) for i in range(3)], 1)
        pts[use] += (total[use] / count[use, None] - pts[use]) * weight[use, None]
    out[:] = pts[weld]


def inside(poly, q, grow):
    """Distanza con segno dal poligono (negativa dentro), poi peso 1 dentro e 0 oltre grow."""
    poly = np.array(poly, float)
    best, odd = np.full(len(q), 1e9), np.zeros(len(q), bool)
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        t = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(q - a - t[:, None] * (b - a), axis=1))
        odd ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (
            q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(odd, -best, best) < grow


# ritocco fine sulla vista di fronte: base del naso (ali piu' basse e tonde, non a punta) e bordo del labbro
FINE = [((379, 695), (378, 717)), ((466, 697), (462, 719)), ((421, 718), (413, 721)), ((362, 680), (364, 688)),
        ((478, 680), (478, 688)), ((405, 670), (405, 672)), ((440, 670), (440, 672)), ((424, 742), (424, 743)),
        ((372, 740), (372, 740)), ((476, 740), (476, 740)), ((410, 762), (414, 769)), ((445, 762), (446, 768)),
        ((434, 785), (434, 785)), ((340, 690), (340, 690)), ((505, 690), (505, 690)), ((420, 630), (420, 630))]
q = see(0, out)
a, b = np.array([f[0] for f in FINE], float), np.array([f[1] for f in FINE], float)
bell = lambda d: np.exp(-(d / 17.0) ** 2)  # noqa: E731
G = np.linalg.solve(bell(np.linalg.norm(a[:, None] - a[None], axis=2)) + np.eye(len(a)) * 0.02, b - a)
local = np.nonzero((out[:, 1] < -0.2) & (np.abs(q[:, 0] - 422) < 130) & (np.abs(q[:, 1] - 710) < 120))[0]
shift = bell(np.linalg.norm(q[local][:, None] - a[None], axis=2)) @ G
right, up = axes(0)
out[local] += shift[:, :1] * right / S - shift[:, 1:] * up / S

# le sopracciglia del concept sono piatte: il rilievo della base si distende nella fronte
flat = see(0, out)
face = (out[:, 1] < -0.12) & (np.abs(flat[:, 1] - 495) < 50)
for name in ("sop_sx", "sop_dx"):
    zone = np.nonzero(face)[0]
    zone = zone[inside(rig[name], flat[zone], 19)]
    # le ciocche della frangia stanno piu' avanti della fronte: si lasciano fuori
    x, z, y = out[zone].T[[0, 2, 1]]
    T = np.stack([np.ones_like(x), x, z, x * x, x * z, z * z], 1)
    keep = np.ones(len(zone), bool)
    for _ in range(6):
        fit = np.linalg.lstsq(T[keep], y[keep], rcond=None)[0]
        keep = np.abs(T @ fit - y) < 0.016
    w = np.zeros(len(out))
    w[zone[keep]] = 1.0
    melt(w, 900)
    print("MATCH sopracciglio disteso", name, int(keep.sum()), "di", len(zone))

# --- naso: la base di Hunyuan sotto e' un taglio piatto con due buchi. La zona si distende e si rimodella su punta
# tonda, due ali e setto, misurati sulle viste di fronte e di profilo del concept (unita' della testa)
NOSE = [((0.0, -0.356, 0.410), (0.0285, 0.0245, 0.0225)),      # punta
        ((0.0350, -0.321, 0.4060), (0.0180, 0.0225, 0.0245)), ((-0.0350, -0.321, 0.4060), (0.0180, 0.0225, 0.0245)),  # ali
        ((0.0, -0.334, 0.388), (0.015, 0.027, 0.014))]      # setto
CORE = np.array([0.0, -0.280, 0.415])
pts = out[pick]
area_ = ((pts[:, 0] / 0.070) ** 2 + ((pts[:, 2] - 0.404) / np.where(pts[:, 2] > 0.404, 0.092, 0.043)) ** 2 < 1) & (pts[:, 1] < -0.20)
use = np.nonzero(area_)[0]
local = np.full(len(pts), -1)
local[use] = np.arange(len(use))
ea, eb = E[area_[E].any(1)].T
# membrana tesa sul bordo della zona (gradiente coniugato sul laplaciano)
deg = np.bincount(np.r_[ea, eb], minlength=len(pts)).astype(float)[use]


def around(x):
    full = np.zeros((len(pts), 3))
    full[use] = x
    return np.stack([np.bincount(np.r_[ea, eb], np.r_[full[eb, i], full[ea, i]], len(pts)) for i in range(3)], 1)[use]


edge_ = pts.copy()
edge_[use] = 0
rhs = np.stack([np.bincount(np.r_[ea, eb], np.r_[edge_[eb, i], edge_[ea, i]], len(pts)) for i in range(3)], 1)[use]
x = pts[use].copy()
res = rhs - (deg[:, None] * x - around(x))
way = res.copy()
for _ in range(900):
    q_ = deg[:, None] * way - around(way)
    step_ = (res * res).sum(0) / np.maximum((way * q_).sum(0), 1e-30)
    x += way * step_
    new = res - q_ * step_
    if np.abs(new).max() < 1e-9:
        break
    way = new + way * (new * new).sum(0) / np.maximum((res * res).sum(0), 1e-30)
    res = new
# dorso: un'unica curva morbida dalla linea di profilo della base alla guancia, senza le vecchie ali ne' tacche
line_z = np.linspace(0.40, 0.50, 26)
crest = np.abs(pts[:, 0]) < 0.007
line_y = np.array([pts[crest & (np.abs(pts[:, 2] - z_) < 0.005) & (pts[:, 1] < -0.24), 1].min() for z_ in line_z])
line_y = np.convolve(np.pad(line_y, 3, mode="edge"), np.ones(7) / 7, "valid")
middle = np.abs(x[:, 0]) < 0.009
sheet_y = np.array([np.median(x[middle & (np.abs(x[:, 2] - z_) < 0.008), 1]) if (middle & (np.abs(x[:, 2] - z_) < 0.008)).any() else l_
                    for z_, l_ in zip(line_z, line_y)])
rise = np.interp(x[:, 2], line_z, np.minimum(line_y - sheet_y, 0)) * np.clip((x[:, 2] - 0.385) / 0.025, 0, 1)
half = np.interp(x[:, 2], [0.41, 0.45, 0.49], [0.030, 0.0275, 0.025])
x[:, 1] += rise * np.exp(-np.abs(x[:, 0] / half) ** 2.2)
top_ = np.clip((pts[use][:, 2] - 0.462) / 0.030, 0, 1)
top_ = (top_ * top_ * (3 - 2 * top_))[:, None]
x = x * (1 - top_) + pts[use] * top_
ray_ = x - CORE
reach = np.linalg.norm(ray_, axis=1)
ray_ /= reach[:, None]


def blob(p_):
    """Distanza approssimata dall'unione morbida degli ellissoidi (negativa dentro)."""
    d_ = []
    for c_, r_ in NOSE:
        k_ = (p_ - c_) / r_
        n0 = np.linalg.norm(k_, axis=1)
        d_.append(n0 * (n0 - 1) / np.maximum(np.linalg.norm(k_ / r_, axis=1), 1e-9))
    return -0.0095 * np.log(sum(np.exp(-np.array(v_) / 0.0095) for v_ in d_))


far_ = np.zeros(len(use))
for t_ in np.linspace(0.0, 0.12, 241):  # ultima uscita dagli ellissoidi lungo il raggio
    far_ = np.where(blob(CORE + ray_ * t_) < 0, t_, far_)
k_ = 0.0065
grown = np.where(far_ > 0, k_ * np.log(np.exp(reach / k_) + np.exp(far_ / k_)), reach)
x = CORE + ray_ * grown[:, None]
# narici: due conche a goccia, visibili di fronte come nella tavola
for side_ in (-1, 1):
    d_ = (x - (0.0255 * side_, -0.338, 0.3805)) / (0.0115, 0.017, 0.0075)
    x[:, 2] += 0.010 * np.exp(-(d_ ** 2).sum(1) ** 1.5)
    x[:, 1] += 0.005 * np.exp(-(d_ ** 2).sum(1) ** 1.5)
pts[use] = x
wide_ = np.exp(-((pts[:, 0] / 0.082) ** 2 + ((pts[:, 2] - 0.420) / 0.085) ** 2) ** 3) * (pts[:, 1] < -0.18)
for _ in range(9):
    total = np.stack([np.bincount(np.r_[E[:, 0], E[:, 1]], np.r_[pts[E[:, 1], i], pts[E[:, 0], i]], len(pts)) for i in range(3)], 1)
    n_all = np.maximum(np.bincount(E.ravel(), minlength=len(pts)), 1)[:, None]
    pts += (total / n_all - pts) * (0.5 * wide_)[:, None]
out = pts[weld]
print("MATCH naso rimodellato, vertici", len(use))
obj.matrix_world.identity()
me.vertices.foreach_set("co", out.ravel())
me.update()
corner = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", corner)
tri = corner.reshape(-1, 3)
area = np.cross(out[tri[:, 1]] - out[tri[:, 0]], out[tri[:, 2]] - out[tri[:, 0]])
nor = np.stack([np.bincount(weld[tri].ravel(), np.repeat(area[:, i], 3)) for i in range(3)], 1)
nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-12)[:, None]
me.normals_split_custom_set_from_vertices(nor[weld])
print("MATCH punti", n, "spostamento massimo", np.linalg.norm(out - V, axis=1).max().round(3))
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
