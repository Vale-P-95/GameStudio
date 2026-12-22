"""Porta la base 3D della testa sulle proporzioni del concept H (22/12/2026).

Uso:
  blender -b --python shape_head.py -- <base_hunyuan.glb> <testa.glb>

La base (job adcf1ea4) e la tavola da cui nasce (tavola_multivista_testa.jpg) hanno la stessa scala. LANDMARKS
elenca gli stessi punti sulle due immagini di fronte, DEPTH quelli di profilo: la differenza guida una deformazione
liscia (funzioni di base radiale) che sposta geometria e texture insieme, senza bordi e senza ridipingere.
Coordinate in pixel del confronto affiancato, 966 per vista.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
VIEW, SIZE = 966.0, 1.1448
CENTRE = np.array([0.007, 0.0235, 0.530])

# (x, z) sulla base -> (x, z) sulla tavola
LANDMARKS = [
    # occhio destro: angoli, palpebre, iride
    ((332, 509), (327, 478)), ((424, 517), (420, 491)), ((378, 484), (374, 443)), ((380, 534), (375, 506)),
    ((367, 509), (351, 476)), ((411, 509), (410, 476)),
    # occhio sinistro
    ((534, 517), (543, 488)), ((624, 505), (637, 476)), ((574, 483), (585, 442)), ((576, 533), (587, 503)),
    ((548, 508), (550, 474)), ((592, 508), (610, 474)),
    # sopracciglia
    ((310, 463), (303, 434)), ((375, 428), (370, 392)), ((440, 438), (431, 397)),
    ((514, 438), (519, 393)), ((580, 430), (590, 386)), ((648, 465), (659, 425)),
    # naso
    ((480, 615), (482, 580)), ((439, 630), (453, 593)), ((522, 630), (513, 593)), ((480, 650), (482, 614)),
    ((478, 560), (482, 525)),
    # bocca: angoli, labbro sopra, taglio, labbro sotto
    ((416, 682), (415, 656)), ((544, 681), (556, 651)), ((480, 679), (484, 662)), ((480, 690), (484, 667)),
    ((480, 712), (484, 677)),
    # contorno del viso
    ((479, 781), (483, 772)), ((400, 755), (386, 752)), ((560, 755), (582, 752)),
    ((300, 640), (289, 630)), ((660, 640), (691, 630)), ((330, 600), (330, 580)), ((630, 600), (640, 580)),
    # frangia e riga
    ((390, 415), (390, 375)), ((452, 428), (466, 388)), ((554, 300), (580, 265)), ((620, 420), (655, 384)),
    ((310, 400), (290, 375)),
]
# (y, z) di profilo sulla base -> spostamento in y verso davanti, in pixel
DEPTH = [((139, 619), 0), ((189, 675), -2), ((237, 735), 20), ((194, 440), 0), ((262, 509), 0)]
# punti fermi: chioma, orecchie, collo
STILL = [(60, 300), (850, 340), (120, 480), (820, 500), (200, 170), (480, 80), (700, 150), (240, 640), (690, 650),
         (365, 800), (600, 800), (310, 888), (650, 888), (480, 928), (480, 860)]
EARS = [((200, 475), (228, 460)), ((236, 610), (262, 602)), ((762, 475), (757, 458)), ((735, 612), (722, 600))]


def world(x, z):
    k = SIZE / VIEW
    return CENTRE[0] + (x - VIEW / 2) * k, CENTRE[2] - (z - VIEW / 2) * k


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obj = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos"))
for o in [o for o in bpy.data.objects if o is not obj]:
    bpy.data.objects.remove(o)
obj.data.transform(obj.matrix_world)
obj.matrix_world.identity()
me = obj.data
P = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("co", P)
P = P.reshape(-1, 3)
bvh = BVHTree.FromPolygons([tuple(p) for p in P], [p.vertices[:] for p in me.polygons])


def front(x, z):
    hit = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0]
    return hit.y if hit else 0.0


src_pts, move = [], []


def add(a, b, dy=0.0, y=None):
    ax, az = world(*a)
    bx, bz = world(*b)
    src_pts.append((ax, front(ax, az) if y is None else y, az))
    move.append((bx - ax, dy, bz - az))


for a, b in LANDMARKS + EARS:
    add(a, b)
for a in STILL:
    add(a, a)
# avanzamento di naso, labbra e mento, sul piano di mezzo
k = SIZE / VIEW
for (py, pz), forward in DEPTH:
    y, z = CENTRE[1] + (py - VIEW / 2) * k, CENTRE[2] - (pz - VIEW / 2) * k
    near = min(range(len(LANDMARKS)), key=lambda i: abs(src_pts[i][2] - z) * 2 + abs(src_pts[i][0] - CENTRE[0]))
    move[near] = (move[near][0], -forward * k, move[near][2])
# la nuca e la calotta non si muovono
for x in (-0.3, 0.0, 0.3):
    for z in (0.35, 0.55, 0.75, 0.95):
        src_pts.append((x, 0.30, z))
        move.append((0, 0, 0))
A, M = np.array(src_pts), np.array(move)


def kernel(d):
    return d  # biarmonica in tre dimensioni: la deformazione piu' liscia che passa per i punti


n = len(A)
K = kernel(np.linalg.norm(A[:, None] - A[None], axis=2)) - np.eye(n) * 0.004
B = np.hstack([np.ones((n, 1)), A])
L = np.block([[K, B], [B.T, np.zeros((4, 4))]])
coef = np.linalg.solve(L, np.vstack([M, np.zeros((4, 3))]))
out = P.copy()
for i in range(0, len(P), 20000):
    q = P[i:i + 20000]
    d = kernel(np.linalg.norm(q[:, None] - A[None], axis=2))
    shift = d @ coef[:n] + np.hstack([np.ones((len(q), 1)), q]) @ coef[n:]
    # dietro le orecchie la deformazione si spegne: li' la tavola non chiede nulla
    fade = np.clip((0.22 - q[:, 1]) / 0.20, 0, 1)
    out[i:i + 20000] = q + shift * (fade * fade * (3 - 2 * fade))[:, None]
# ciuffi sulla nuca che nel concept non ci sono (la base li ha messi troppo indietro): rientrano nella chioma.
# La chioma e' il raggio mediano per direzione, sfumato; cio' che sporge oltre si riduce a un decimo
pz, py = VIEW / 2 - (out[:, 2] - CENTRE[2]) / k, (out[:, 1] - CENTRE[1]) / k + VIEW / 2
hub = np.array([CENTRE[0], 0.10, 0.70])
crown = (py > 425) & (pz < 260)
v = out[crown] - hub
r = np.linalg.norm(v, axis=1)
v /= r[:, None]
grid = [(a, b) for a in np.arange(-np.pi, np.pi, 0.14) for b in np.arange(-0.2, 1.571, 0.14)]
knots = np.array([(np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)) for a, b in grid])
level = []
outer = r > 0.24
for q in knots:
    near = outer & (v @ q > np.cos(0.24))
    level.append(np.percentile(r[near], 60) if near.sum() > 50 else np.nan)
level = np.array(level)
knots, level = knots[np.isfinite(level)], level[np.isfinite(level)]
scalp = np.empty(len(v))
for i in range(0, len(v), 20000):
    g = np.exp((v[i:i + 20000] @ knots.T - 1) / 0.02)
    scalp[i:i + 20000] = g @ level / g.sum(1)
limit = scalp + 0.006
over = np.maximum(r - limit, 0)
ease = np.clip((py[crown] - 425) / 45, 0, 1) * np.clip((260 - pz[crown]) / 60, 0, 1)
out[crown] = hub + v * (r - over * 0.96 * ease)[:, None]
print("SHAPE ciuffi rientrati", int((over > 0.02).sum()))
# lisciatura locale: i ciuffi rientrati si fondono nella chioma
E = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", E)
E = E.reshape(-1, 2)
# il glTF raddoppia i vertici sulle cuciture della texture: si lavora sui punti saldati, altrimenti si aprono strappi
_, weld = np.unique(np.round(P, 6), axis=0, return_inverse=True)
weld = weld.ravel()
E = weld[E]
E = np.unique(np.sort(E[E[:, 0] != E[:, 1]], axis=1), axis=0)
pick = np.empty(weld.max() + 1, int)
pick[weld] = np.arange(len(weld))


def melt(weight, rounds):
    weight, pts = weight[pick], out[pick]
    a, b = E[weight[E].max(1) > 0].T
    count = np.bincount(np.r_[a, b], minlength=len(pts)).astype(float)
    use = np.nonzero((weight > 0) & (count > 0))[0]
    for _ in range(rounds):
        total = np.stack([np.bincount(np.r_[a, b], np.r_[pts[b, i], pts[a, i]], len(pts)) for i in range(3)], 1)
        pts[use] += (total[use] / count[use, None] - pts[use]) * weight[use, None]
    out[:] = pts[weld]


w = np.zeros(len(out))
w[np.nonzero(crown)[0]] = np.clip((over - 0.004) / 0.008, 0, 1) * ease * 0.9
melt(w, 150)
me.vertices.foreach_set("co", out.ravel())
me.update()
# le normali della base non valgono piu' dopo la deformazione: si ricalcolano sui punti saldati, senza cuciture
tri = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", tri)
tri = weld[tri.reshape(-1, 3)]
q = out[pick]
area = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
smooth = np.stack([np.bincount(tri.ravel(), np.repeat(area[:, i], 3), len(q)) for i in range(3)], 1)
smooth /= np.maximum(np.linalg.norm(smooth, axis=1), 1e-12)[:, None]
me.normals_split_custom_set_from_vertices(smooth[weld])
me.update()
print("SHAPE punti", n, "spostamento massimo", np.linalg.norm(out - P, axis=1).max().round(3))
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
