"""Sagoma della chioma sulle viste del concept H e punte mancanti (22/12/2026).

Uso:
  blender -b --python locks_head.py -- <testa di eyes_head.glb> <testa.glb> <camere.json>

La chioma resta quella della base di Hunyuan. Qui:
1. si deforma perche' il contorno combaci con le viste (ciuffo in cima piu' indietro, frangia e nuca piu' piene);
2. si spianano solo i nodi di capelli in cima dietro, che nel concept non ci sono, e li' si scolpiscono ciocche che
   scendono dalla rosa;
3. si aggiungono le punte che mancano: ciuffo e ricciolo in cima, tre ciocche al centro della nuca.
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
HUB = np.array([0.0, 0.03, 0.64])
VIEWS = rig["views"][:3]
# (punto della chioma, spostamento), unita' della base; i secondi misurati sui contorni sovrapposti
MOVES = [
    ((-0.17, -0.20, 1.02), (0.045, 0.035, 0.0)), ((-0.10, -0.20, 1.00), (0.035, 0.03, 0.0)),
    ((-0.35, -0.15, 0.90), (0.02, 0.0, 0.0)), ((-0.40, -0.05, 0.75), (0.015, 0.0, 0.0)),
    ((-0.30, 0.22, 0.90), (0.03, 0.0, 0.0)), ((0.30, 0.22, 0.90), (-0.02, 0.0, 0.0)),
    ((-0.20, -0.36, 0.72), (0.0, -0.045, 0.0)), ((0.05, -0.36, 0.78), (0.0, -0.035, 0.0)),
    ((0.0, 0.36, 0.88), (0.0, 0.030, 0.0)), ((0.0, 0.42, 0.65), (0.0, 0.022, 0.0)), ((0.0, 0.34, 0.40), (0.0, 0.02, 0.0)),
    ((0.0, 0.05, 1.00), (0.0, 0.0, 0.012)),
]
# centro del nodo, raggio
TUFT = ((0.07, -0.16, 1.01), 0.12)  # il ciuffo della base sta troppo avanti: rientra, e si rifa' dov'e' nel concept
KNOTS = [((0.02, 0.33, 0.84), 0.14), ((0.20, 0.27, 0.84), 0.14), ((-0.20, 0.25, 0.83), 0.13), ((-0.17, 0.17, 0.93), 0.17), ((0.10, 0.22, 0.93), 0.17), ((0.26, 0.12, 0.88), 0.13), ((-0.27, 0.16, 0.86), 0.12)]
# cima: (mezza larghezza, [(x di fronte, x a tre quarti, x di profilo, y)])
TOP = [
    (34, [(632, 678, 700, 230), (640, 672, 708, 170), (618, 645, 690, 118), (585, 602, 655, 85), (541, 552, 616, 64)]),
    (17, [(640, 680, 706, 215), (662, 702, 735, 174), (690, 730, 768, 158), (715, 758, 795, 166), (731, 784, 814, 180)]),
]
# nuca: nel concept le ciocche scendono a punta al centro: (mezza larghezza, [(x di schiena, y)]), posate sui capelli
NAPE = [
    (30, [(452, 690), (448, 740), (440, 790), (436, 838)]),
    (30, [(528, 690), (534, 740), (542, 790), (548, 838)]),
    (42, [(488, 660), (489, 730), (492, 800), (496, 868)]),
]
# dietro, le ciocche che di profilo scattano in fuori: (mezza larghezza, gradi da dietro, z radice, z punta, sporgenza)
FLIPS = [(50, 31, 0.93, 0.672, 0.072), (50, -33, 0.93, 0.672, 0.068), (46, 22, 0.76, 0.500, 0.055), (46, -25, 0.76, 0.500, 0.050)]
# di profilo il concept ha ciocche larghe che partono dalla riga e si sovrappongono: (vista, mezza larghezza, [(x, y)])
SIDE = [
    (2, 40, [(690, 150), (770, 235), (825, 330), (850, 430), (838, 520)]),
    (2, 48, [(560, 165), (650, 250), (715, 350), (755, 450), (770, 560)]),
    (2, 50, [(440, 180), (520, 250), (590, 330), (640, 420), (668, 512)]),
    (2, 46, [(330, 215), (365, 300), (430, 365), (510, 398), (592, 402)]),
    (2, 34, [(405, 425), (470, 455), (555, 475), (625, 515), (676, 566)]),
]
# nodo della base alla riga: prima si distende tutto attorno, poi la spina e il foro tornano a filo: (x, y, raggio)
# nella vista di tre quarti
PART = [(480, 178, 0.081), (438, 152, 0.055), (490, 193, 0.040)]
# la rosa dei capelli, da cui scendono le ciocche della sommita'
CROWN = np.array([0.12, 0.17, 0.96])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos")]
eyes = next(o for o in meshes if o.name.startswith("Wren_Eyes"))
head = next(o for o in meshes if o is not eyes)
me = head.data
V = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("co", V)
V = V.reshape(-1, 3) @ np.array(head.matrix_world)[:3, :3].T + np.array(head.matrix_world)[:3, 3]
corner = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", corner)
tri = corner.reshape(-1, 3)
uv = np.empty(len(me.loops) * 2)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image
           and "rough" not in n.image.name and "normal" not in n.image.name)
W, H = img.size
px = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(H, W, 4)
at = np.zeros((len(V), 2))
at[corner] = uv
tone = px[np.clip((at[:, 1] * H).astype(int), 0, H - 1), np.clip((at[:, 0] * W).astype(int), 0, W - 1), :3]
hair = (tone @ np.array([0.3, 0.59, 0.11]) < 0.30) & (V[:, 2] > 0.2)
# pupille e sopracciglia sono scure come i capelli: il viso resta fuori
hair &= ~((V[:, 1] < -0.08) & (np.abs(V[:, 0] - 0.01) < 0.27) & (V[:, 2] < 0.645))
_, weld = np.unique(np.round(V, 6), axis=0, return_inverse=True)
weld = weld.ravel()
pick = np.empty(weld.max() + 1, int)
pick[weld] = np.arange(len(weld))
E = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get("vertices", E)
E = weld[E.reshape(-1, 2)]
E = E[E[:, 0] != E[:, 1]]
a, b = E.T
count = np.maximum(np.bincount(np.r_[a, b], minlength=len(pick)), 1).astype(float)


def spread(x):
    """Media dei vicini sui vertici saldati."""
    return np.stack([np.bincount(np.r_[a, b], np.r_[x[b, i], x[a, i]], len(pick)) for i in range(x.shape[1])], 1) / count[:, None]


def ramp(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# 1. sagoma: campo morbido, sfumato verso la pelle perche' il viso non si muova
mask = hair[pick].astype(float)[:, None]
for _ in range(30):
    mask = np.minimum(spread(mask), hair[pick][:, None] * 1.0)
P = V[pick]
A, M = np.array([m[0] for m in MOVES]), np.array([m[1] for m in MOVES])
bell = lambda p: np.exp(-((p[:, None] - A[None]) ** 2).sum(2) / 0.15 ** 2)  # noqa: E731
P = P + bell(P) @ np.linalg.solve(bell(A) + np.eye(len(A)) * 0.05, M) * mask

# 2. nodi: la forma larga resta (molti giri di media), sparisce il rilievo stretto
v_ = VIEWS[1]
t_, e_ = v_["yaw"], v_["pitch"]
right_, ahead_ = np.array([np.cos(t_), np.sin(t_), 0]), np.array([-np.sin(t_), np.cos(t_), 0])
rise_ = np.array([0, 0, np.cos(e_)]) + ahead_ * np.sin(e_)


def touch(x, y):
    """Punto della chioma, com'e' ora, sotto un punto della vista di tre quarti."""
    start = right_ * (x - v_["cx"]) / S + rise_ * (v_["cy"] - y) / S - np.cross(rise_, right_) * 3
    return BVHTree.FromPolygons(P[weld].tolist(), tri.tolist()).ray_cast(Vector(start), Vector(np.cross(rise_, right_)))[0]


KNOTS.append((tuple(touch(*PART[0][:2])), PART[0][2]))
w = np.zeros(len(P))
for c, r in KNOTS:
    w = np.maximum(w, 1 - ramp(0.55, 1.0, np.linalg.norm(P - c, axis=1) / r))
w *= mask[:, 0]
for _ in range(260):
    P += (spread(P) - P) * w[:, None]


def comb(p):
    """Solchi fra le ciocche attorno alla rosa: 0 nel solco, 1 sul dorso; e l'angolo pettinato."""
    d = p - CROWN
    far = np.linalg.norm(d, axis=1)
    turn = np.arctan2(d[:, 0], d[:, 1]) + 1.3 * far + 0.10 * np.sin(far * 16)
    lobe = np.abs(np.sin(turn * 6.5 + 0.8 * np.sin(turn * 2 + 1)))
    return lobe ** 0.6, turn, far


ridge, _, far = comb(P)
lift = P - HUB
lift /= np.linalg.norm(lift, axis=1)[:, None]
P += lift * ((ridge - 0.45) * 0.013 * ramp(0.01, 0.08, far) * w)[:, None]
for _ in range(3):
    P += (spread(P) - P) * (w * 0.5)[:, None]
only = (1 - ramp(0.6, 1.0, np.linalg.norm(P - TUFT[0], axis=1) / TUFT[1])) * mask[:, 0]
for _ in range(1200):
    P += (spread(P) - P) * only[:, None]
w = np.maximum(w, only)
for x_, y_, reach_ in PART[1:]:  # la zona torna sulla curva della chioma che le sta attorno
    spot_ = np.array(touch(x_, y_))
    pole = spot_ - HUB
    pole /= np.linalg.norm(pole)
    ax = np.cross(pole, (0, 0, 1.0))
    ax /= np.linalg.norm(ax)
    ay = np.cross(pole, ax)
    d_ = P - spot_
    a_, b_, h_ = d_ @ ax, d_ @ ay, d_ @ pole
    r_ = np.hypot(a_, b_)
    T_ = np.stack([np.ones_like(a_), a_, b_, a_ * a_, a_ * b_, b_ * b_], 1)
    ring_ = (r_ > reach_ * 0.6) & (r_ < reach_ * 1.4) & (np.abs(h_) < 0.06)
    for _ in range(4):
        fit_ = np.linalg.lstsq(T_[ring_], h_[ring_], rcond=None)[0]
        ring_ &= np.abs(h_ - T_ @ fit_) < 0.012
    near_ = (r_ < reach_) & (np.abs(h_) < 0.09)
    miss_ = (h_ - T_ @ fit_) * near_
    P += pole * ((np.clip(miss_, -0.0015, 0.0015) - miss_) * (1 - ramp(0.55, 1.0, r_ / reach_)))[:, None]
    print("HAIR riga, vertici", int(near_.sum()), "scarto massimo", np.abs(miss_).max().round(3))
V2 = P[weld]
# il vecchio occhio della base rientra dietro al bulbo nuovo, altrimenti gli fa ombra e spunta ai bordi
em = eyes.data
ball = np.array([eyes.matrix_world @ v.co for v in em.vertices])
used = {}
for poly in em.polygons:
    for k in poly.edge_keys:
        used[k] = used.get(k, 0) + 1
edge = ball[sorted({i for k, c in used.items() if c == 1 for i in k})]
# la pelle sotto l'orlo della palpebra inferiore invece resta dov'e', altrimenti si apre una piega scura
cord = np.zeros(len(ball), bool)
for loop_, d_ in zip(em.loops, em.uv_layers.active.data):
    if d_.uv.y < 0.021 and d_.uv.x % 0.5 < 0.011:
        cord[loop_.vertex_index] = True
below = np.zeros(len(V2), bool)
for side in (-1, 1):
    c_ = ball[cord & (np.sign(ball[:, 0] - 0.007) == side)]
    c_ = c_[np.argsort(c_[:, 0])]
    lid_ = np.interp(V2[:, 0], c_[:, 0], np.convolve(np.pad(c_[:, 2], 8, mode="edge"), np.ones(17) / 17, "valid"), left=-9, right=-9)
    below |= V2[:, 2] < lid_
print("HAIR orlo", int(cord.sum()), "pelle sotto l'orlo", int((below & (V2[:, 1] < -0.1) & (V2[:, 2] > 0.47)).sum()))
for i in np.nonzero(~below & (V2[:, 1] < -0.1) & (np.abs(V2[:, 0]) < 0.25) & (V2[:, 2] > 0.47) & (V2[:, 2] < 0.64))[0]:
    near = np.linalg.norm(ball - V2[i], axis=1).min()
    if near < 0.006:
        rim_d = np.hypot(*(edge[:, [0, 2]] - V2[i, [0, 2]]).T).min()
        V2[i, 1] += 0.016 * ramp(0.002, 0.010, rim_d)
print("HAIR vertici dei nodi", int((w > 0.5).sum()), "spostamento massimo", np.linalg.norm(V2 - V, axis=1).max().round(3))
head.matrix_world.identity()
me.vertices.foreach_set("co", V2.ravel())
me.update()
area = np.cross(V2[tri[:, 1]] - V2[tri[:, 0]], V2[tri[:, 2]] - V2[tri[:, 0]])
nor = np.stack([np.bincount(weld[tri].ravel(), np.repeat(area[:, i], 3)) for i in range(3)], 1)
nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-12)[:, None]
me.normals_split_custom_set_from_vertices(nor[weld])

# sulla zona spianata il disegno e il rilievo dei nodi non valgono piu': fili pettinati dalla rosa in giu'
bump = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "normal" in n.image.name)
nm = np.empty(W * H * 4, np.float32)
bump.pixels.foreach_get(nm)
nm = nm.reshape(H, W, 4)
mean = np.median(tone[hair], 0)
soft = w[weld]
for f in np.nonzero(soft[tri].max(1) > 0.02)[0]:
    c = uv[f * 3:f * 3 + 3] * (W, H)
    x0, y0 = np.maximum(np.floor(c.min(0) - 2).astype(int), 0)
    x1, y1 = np.ceil(c.max(0) + 2).astype(int)
    X, Y = np.meshgrid(np.arange(x0, min(x1, W)), np.arange(y0, min(y1, H)))
    det = (c[1, 1] - c[2, 1]) * (c[0, 0] - c[2, 0]) + (c[2, 0] - c[1, 0]) * (c[0, 1] - c[2, 1])
    if abs(det) < 1e-9:
        continue
    k0 = ((c[1, 1] - c[2, 1]) * (X + .5 - c[2, 0]) + (c[2, 0] - c[1, 0]) * (Y + .5 - c[2, 1])) / det
    k1 = ((c[2, 1] - c[0, 1]) * (X + .5 - c[2, 0]) + (c[0, 0] - c[2, 0]) * (Y + .5 - c[2, 1])) / det
    pad = 1.5 / np.sqrt(abs(det))
    m = (k0 > -pad) & (k1 > -pad) & (1 - k0 - k1 > -pad)
    k = np.stack([k0[m], k1[m], 1 - k0[m] - k1[m]], -1)
    groove, turn_, far = comb(k @ V2[tri[f]])
    mix = np.clip(k @ soft[tri[f]] * 1.3, 0, 1)[:, None]
    fine = sum(g * np.sin(turn_ * n_ + n_ * 1.3 + 1.5 * np.sin(far * 9 + n_)) for n_, g in ((9, .35), (23, .30), (47, .22), (83, .16)))
    fine = fine * ramp(0.0, 0.05, far)
    X, Y = X[m], Y[m]
    px[Y, X, :3] += (mean * (0.70 + 0.38 * groove + 0.15 * fine)[:, None] - px[Y, X, :3]) * mix
    nm[Y, X, :3] += (np.array([0.5, 0.5, 1.0]) - nm[Y, X, :3]) * mix
# toppe di pelle dipinte sulle ciocche davanti alla tempia: diventano capelli
v0 = VIEWS[0]
seen_x = v0["cx"] + S * (V2[:, 0] * np.cos(v0["yaw"]) + V2[:, 1] * np.sin(v0["yaw"]))
patch = ~hair & (seen_x < 232) & (V2[:, 1] < -0.02) & (V2[:, 2] > 0.55) & (V2[:, 2] < 0.76)
print("HAIR vertici di pelle fra i capelli", int(patch.sum()))
for f in np.nonzero(patch[tri].any(1))[0]:
    c = uv[f * 3:f * 3 + 3] * (W, H)
    x0, y0 = np.maximum(np.floor(c.min(0) - 1).astype(int), 0)
    x1, y1 = np.ceil(c.max(0) + 2).astype(int)
    if (x1 - x0) * (y1 - y0) < 2500:
        part = px[y0:y1, x0:x1, :3]
        part[part @ np.array([0.3, 0.59, 0.11], np.float32) > 0.24] = mean
# il vecchio occhio dipinto resta dietro al bulbo: dove spunta al bordo dev'essere palpebra, non bianco azzurrino
v0 = VIEWS[0]
right_ = np.array([np.cos(v0["yaw"]), np.sin(v0["yaw"]), 0])
up_ = np.array([-np.sin(v0["yaw"]) * np.sin(v0["pitch"]), np.cos(v0["yaw"]) * np.sin(v0["pitch"]), np.cos(v0["pitch"])])
seen = np.stack([v0["cx"] + S * (V2 @ right_), v0["cy"] - S * (V2 @ up_)], -1)
rim = np.zeros(len(V2), bool)
for c in rig["iris"]:
    rim |= (((seen - c) / (82, 48)) ** 2).sum(1) < 1
rim &= V2[:, 1] < -0.1
for f in np.nonzero(rim[tri].any(1))[0]:
    c = uv[f * 3:f * 3 + 3] * (W, H)
    x0, y0 = np.maximum(np.floor(c.min(0) - 1).astype(int), 0)
    x1, y1 = np.ceil(c.max(0) + 2).astype(int)
    part = px[y0:y1, x0:x1, :3]
    cold = (part.max(-1) > 0.35) & (part.min(-1) > 0.70 * part.max(-1))
    part[cold] = (0.52, 0.32, 0.25)
rough = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "rough" in n.image.name)
mr = np.empty(rough.size[0] * rough.size[1] * 4, np.float32)
rough.pixels.foreach_get(mr)
mr = mr.reshape(rough.size[1], rough.size[0], 4)
if mr.shape == px.shape:  # capelli opachi: niente lampi bianchi sul dorso delle ciocche
    dark = px[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32) < 0.30
    mr[..., 1] = np.where(dark, np.clip(mr[..., 1], 0.68, 0.74), mr[..., 1])
for image, data in ((img, px), (bump, nm), (rough, mr)):
    image.pixels.foreach_set(data.ravel())
    image.pack()

# 3. punte
verts, faces, uvs = [], [], []


def lock(line, width, thick, root, across=None):
    """Ciocca piena: radice affondata nella chioma, dorso tondo, punta affilata."""
    n, m = len(line), 12
    T = np.gradient(line, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    out = line - HUB
    out -= (out * T).sum(1)[:, None] * T
    out /= np.linalg.norm(out, axis=1)[:, None]
    B = np.cross(T, out)
    if across is not None:  # la punta scatta in fuori: la larghezza resta orizzontale
        B = across
        out = np.cross(B, T)
    t = np.linspace(0, 1, n)
    wide = width / S * (root + (1 - root) * ramp(0, 0.45 if across is not None else 0.35, t)) * np.clip(1 - np.maximum(t - 0.3, 0) / 0.7, 0, 1) ** 0.8
    first = len(verts)
    for i in range(n):
        for j in range(m + 1):
            f = 2 * np.pi * j / m
            x, z = np.cos(f), np.sin(f)
            verts.append(tuple(line[i] + out[i] * wide[i] * thick * abs(z) ** 0.8 * (1 if z > 0 else -0.6) + B[i] * wide[i] * x))
            uvs.append((0.02 + 0.96 * (j / (m / 2) if j <= m / 2 else 2 - j / (m / 2)), 0.02 + 0.96 * t[i]))
    for i in range(n - 1):
        for j in range(m):
            q = first + i * (m + 1) + j
            faces.append((q, q + 1, q + m + 2, q + m + 1))


def spline(p, n):
    p = np.array(p, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    u = np.linspace(0, len(p) - 3 - 1e-6, n)
    i = u.astype(int) + 1
    t = (u - u.astype(int))[:, None]
    a_, b_, c_, e_ = p[i - 1], p[i], p[i + 1], p[i + 2]
    return 0.5 * (2 * b_ + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - e_) * t ** 2 + (3 * b_ - a_ - 3 * c_ + e_) * t ** 3)


eq = np.array([[np.cos(v["yaw"]), np.sin(v["yaw"])] for v in VIEWS])
for wide, pts in TOP:
    q = spline(pts, 20)
    xy = np.linalg.lstsq(eq, np.stack([(q[:, i] - v["cx"]) / S for i, v in enumerate(VIEWS)]), rcond=None)[0]
    lock(np.stack([xy[0], xy[1], (1096 - q[:, 3]) / S], -1), wide, 0.6, 0.95)

skin_of = BVHTree.FromPolygons(V2.tolist(), tri.tolist())
for wide, pts in NAPE:
    q = spline(pts, 24)
    x, z = (492 - q[:, 0]) / S, (1095 - q[:, 1]) / S
    y = np.array([skin_of.ray_cast(Vector((x[i], 1, z[i])), Vector((0, -1, 0)))[0].y for i in range(24)])
    for i in range(2, 24):  # sotto l'attaccatura la ciocca prosegue, non si attacca al collo
        y[i] = max(y[i], y[i - 1] - 0.0075)
    for _ in range(8):
        y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
    y += -0.022 * (1 - ramp(0.0, 0.45, np.linspace(0, 1, 24))) - 0.002
    lock(np.stack([x, y, z], -1), wide, 0.38, 0.4)

for which, wide, pts in SIDE:
    v2 = VIEWS[which]
    r2 = np.array([np.cos(v2["yaw"]), np.sin(v2["yaw"]), 0])
    u2 = np.array([0, 0, np.cos(v2["pitch"])]) + np.array([-np.sin(v2["yaw"]), np.cos(v2["yaw"]), 0]) * np.sin(v2["pitch"])
    into = np.cross(u2, r2)  # verso la testa
    q = spline(pts, 30)
    line_ = []
    for x_, y_ in q:
        o_ = r2 * (x_ - v2["cx"]) / S + u2 * (v2["cy"] - y_) / S - into * 3
        h_ = skin_of.ray_cast(Vector(o_), Vector(into))[0]
        line_.append(np.array(h_) if h_ is not None else (line_[-1] if line_ else o_ + into * 2.8))
    line_ = np.array(line_)
    for _ in range(10):
        line_[1:-1] = (line_[:-2] + 2 * line_[1:-1] + line_[2:]) / 4
    t = np.linspace(0, 1, 30)
    away = line_ - HUB
    away /= np.linalg.norm(away, axis=1)[:, None]
    line_ += away * (-0.022 * (1 - ramp(0.0, 0.40, t)) + 0.003 + 0.010 * ramp(0.8, 1.0, t))[:, None]
    lock(line_, wide, 0.30, 0.10)

for wide, turn, z0, z1, reach in FLIPS:
    t = np.linspace(0, 1, 30)
    f = np.radians(turn * (1 + 0.25 * t))
    z = z0 + (z1 - 0.010 - z0) * (1 - (1 - np.minimum(t / 0.90, 1)) ** 1.25) + 0.016 * ramp(0.80, 1.0, t)
    r = np.empty(30)
    for i in range(30):
        ray = Vector((np.sin(f[i]), np.cos(f[i]), 0))
        axis = Vector((0, HUB[1], z[i]))
        r[i] = (skin_of.ray_cast(axis + ray, -ray)[0] - axis).length
    wall = r.copy()
    r = np.maximum.accumulate(r[::-1])[::-1] * 0.5 + r * 0.5
    for _ in range(12):
        r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    r += -0.016 * (1 - ramp(0.0, 0.55, t)) + 0.001 + reach * ramp(0.45, 1.0, t) ** 1.4
    # la prima meta' resta affondata nella chioma: se no la ciocca si vede staccata, di tre quarti
    r = np.minimum(r, wall - 0.012 + 0.030 * ramp(0.30, 0.70, t) + ramp(0.55, 0.85, t))
    for _ in range(3):
        r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    lock(np.stack([np.sin(f) * r, HUB[1] + np.cos(f) * r, z], -1), wide, 0.26, 0.02,
         np.stack([np.cos(f), -np.sin(f), 0 * f], -1))

mesh = bpy.data.meshes.new("Wren_Locks")
mesh.from_pydata(verts, [], faces)
layer = mesh.uv_layers.new(name="UVMap")
loop = np.empty(len(mesh.loops), int)
mesh.loops.foreach_get("vertex_index", loop)
layer.data.foreach_set("uv", np.array(uvs)[loop].ravel())
mesh.shade_smooth()
u, v = np.meshgrid(np.linspace(-1, 1, 1024), np.linspace(0, 1, 2048))
line = sum(g * np.sin(np.pi * k * (u + 0.05 * np.sin(4 * v + 1)) + k + 1.2 * np.sin(2.7 * v + k))
           for k, g in ((4.5, .30), (8.5, .28), (15, .22), (27, .16)))
shade = 1 + 0.13 * line - 0.25 * np.clip((np.abs(u) - 0.75) / 0.25, 0, 1) ** 2
tex = np.ones((2048, 1024, 4), np.float32)
tex[..., :3] = np.clip(mean * shade[..., None], 0, 1)
image = bpy.data.images.new("T_Wren_Locks_BC", 1024, 2048)
image.pixels.foreach_set(tex.ravel())
image.pack()
mat = bpy.data.materials.new("Wren_Locks_Hair")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = image
mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.70
mesh.materials.append(mat)
locks = bpy.data.objects.new("Wren_Locks", mesh)
bpy.context.scene.collection.objects.link(locks)
print("HAIR punte", len(TOP) + len(NAPE) + len(FLIPS) + len(SIDE), "triangoli", len(faces) * 2, "tinta", (mean * 255).round())
bpy.ops.object.select_all(action="DESELECT")
for o in (head, eyes, locks):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
