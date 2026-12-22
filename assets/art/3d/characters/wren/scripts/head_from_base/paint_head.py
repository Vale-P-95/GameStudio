"""Colori del concept H sulla testa: pelle, capelli, iridi e lentiggini, senza bordi (22/12/2026).

Uso:
  blender -b --python paint_head.py -- <testa di shape_head.glb> <testa.glb>

Non si proietta il concept (REGOLE §3.10). La tinta cambia solo il rapporto tra i canali, con pesi continui nello
spazio colore; i valori vengono dal confronto zona per zona con la tavola (cols nel README). Le lentiggini sono
punti sfumati fissati nello spazio, su naso e guance come nel concept.
"""
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst, cams = sys.argv[sys.argv.index("--") + 1:][:3]
VIEW, SIZE = 966.0, 1.1448
CENTRE = np.array([0.007, 0.0235, 0.530])
MOUTH_X, MOUTH = 0.010, 0.086  # centro e mezza larghezza della bocca nella tavola

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obj = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos"))
me = obj.data
mat = me.materials[0]
images = [n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
rough = next(i for i in images if "rough" in i.name)
img = next(i for i in images if "rough" not in i.name and "normal" not in i.name)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def read(image):
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def write(image, px):
    image.pixels.foreach_set(px.ravel())
    image.update()
    image.pack()


px = read(img)
H, W = px.shape[:2]
c = px[..., :3]
luma = c @ np.array([0.3, 0.59, 0.11], np.float32)
rg = c[..., 0] / np.maximum(c[..., 1], 0.02)
gb = c[..., 1] / np.maximum(c[..., 2], 0.02)


def tint(weight, new_rg, new_gb, gain=1.0):
    g = luma * gain / (0.3 * new_rg + 0.59 + 0.11 / new_gb)
    goal = np.stack([g * new_rg, g, g / new_gb], -1)
    px[..., :3] = np.clip(px[..., :3] + (goal - px[..., :3]) * weight[..., None], 0, 1)


# pelle: dal rosa chiaro della base alla pesca calda del concept; il rossore resta, un poco piu' leggero
skin = step(0.28, 0.40, luma) * step(1.10, 1.18, rg) * (1 - step(2.4, 3.0, rg)) * step(0.98, 1.04, gb)
skin *= 1 - step(1.7, 2.1, gb)
skin = skin.astype(np.float32)
# un decimo piu' scura della tavola: li' la luce e' gia' dipinta, nel gioco la aggiunge il sole
tint(skin, 1.43 + (rg - 1.35) * 0.62, 1.27 + (gb - 1.21) * 0.6, 0.86)
# capelli: dal prugna della base al bruno #3A2618, con le ciocche piu' leggibili
hair = ((1 - step(0.24, 0.32, luma)) * step(0.05, 0.09, luma)).astype(np.float32)
low = np.clip(luma / 0.165, 0.3, 2.2)
tint(hair, np.full_like(rg, 1.66), np.full_like(gb, 1.42), 0.94 * low ** 0.55)

co = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3) @ np.array(obj.matrix_world)[:3, :3].T + np.array(obj.matrix_world)[:3, 3]
uv = np.empty(len(me.loops) * 2)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
tri = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", tri)
tri = tri.reshape(-1, 3)
cen = co[tri].mean(1)
nor = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-12)[:, None]
k = SIZE / VIEW
fx, fz = (cen[:, 0] - CENTRE[0]) / k + VIEW / 2, VIEW / 2 - (cen[:, 2] - CENTRE[2]) / k
facing = (nor[:, 1] < -0.05) & (cen[:, 1] < 0.05)

# lentiggini: fitte sotto gli occhi e sul dorso del naso, rade intorno, di misura irregolare
rng = np.random.default_rng(11)
dots = []
while len(dots) < 190:
    x, z = rng.uniform(305, 665), rng.uniform(498, 606)
    side = abs(x - 483)
    cheek = np.exp(-((side - 108) / 42) ** 2) * np.exp(-((z - 548) / 24) ** 2)
    nose = 0.55 * np.exp(-(side / 30) ** 2) * np.exp(-((z - 525) / 26) ** 2)
    if rng.random() < max(cheek, nose, 0.05) and all((x - d[0]) ** 2 + (z - d[1]) ** 2 > 3.4 ** 2 for d in dots):
        big = rng.random() < 0.16
        dots.append((x, z, rng.uniform(1.7, 2.5) if big else rng.uniform(0.9, 1.6), rng.uniform(0.28, 0.66)))
bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(t) for t in tri])
fixed = []
for x, z, r, s in dots:
    hit = bvh.ray_cast(Vector((CENTRE[0] + (x - VIEW / 2) * k, -2, CENTRE[2] - (z - VIEW / 2) * k)), Vector((0, 1, 0)))[0]
    fixed.append((*hit, r * k, s))
dots = np.array(fixed)

seen = np.zeros((H, W), bool)
eye = np.zeros((H, W), bool)


def texels(face):
    t = uv[face * 3:face * 3 + 3] * (W, H)
    x0, y0 = np.maximum(np.floor(t.min(0) - 1).astype(int), 0)
    x1, y1 = np.ceil(t.max(0) + 1).astype(int)
    X, Y = np.meshgrid(np.arange(x0, min(x1, W)), np.arange(y0, min(y1, H)))
    d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
    if abs(d) < 1e-9:
        return None
    a = ((t[1, 1] - t[2, 1]) * (X + .5 - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y + .5 - t[2, 1])) / d
    b = ((t[2, 1] - t[0, 1]) * (X + .5 - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y + .5 - t[2, 1])) / d
    pad = 1.0 / np.sqrt(abs(d))
    m = (a > -pad) & (b > -pad) & (1 - a - b > -pad)
    q = co[tri[face]]
    P = a[m][:, None] * q[0] + b[m][:, None] * q[1] + (1 - a - b)[m][:, None] * q[2]
    return X[m], Y[m], P


for cx in (374, 587):
    for f in np.nonzero(facing & (np.abs(fx - cx) < 60) & (np.abs(fz - 475) < 42))[0]:
        got = texels(f)
        if got:
            eye[got[1], got[0]] = True
# iride: dall'ambra chiara al bruno caldo, piu' chiaro in basso come nella tavola
iris = (step(2.4, 4.0, gb) * step(0.10, 0.2, luma) * eye)[..., None].astype(np.float32)
px[..., :3] = px[..., :3] * (1 - iris) + np.clip(c * (0.76, 0.68, 1.0) + (0, 0, 0.055), 0, 1) * iris

# difetti della base sul viso: trattini scuri attorno a sopracciglia e ciglia, aloni grigi sotto le ciocche
face_px = np.zeros((H, W), bool)
for f in np.nonzero(facing & (fx > 285) & (fx < 690) & (fz > 330) & (fz < 700))[0]:
    if (398 < fx[f] < 446 or 504 < fx[f] < 548) and 378 < fz[f] < 446:  # punte pettinate delle sopracciglia
        continue
    got = texels(f)
    if got:
        face_px[got[1], got[0]] = True


def slide(a, r, pick):
    for axis in (0, 1):
        a = pick.reduce([np.roll(a, s, axis) for s in range(-r, r + 1)])
    return a


now = px[..., :3]
closed = np.stack([slide(slide(now[..., i], 5, np.maximum), 5, np.minimum) for i in range(3)], -1)
cl = closed @ np.array([0.3, 0.59, 0.11], np.float32)
thin = step(0.03, 0.09, cl - now @ np.array([0.3, 0.59, 0.11], np.float32)) * (cl > 0.34) * face_px * ~eye
thin = slide(thin.astype(np.float32), 1, np.maximum) * face_px
px[..., :3] += (closed - now) * thin[..., None]
luma = px[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
gb_now = px[..., 1] / np.maximum(px[..., 2], 0.02)
grey = (step(0.25, 0.31, luma) * (1 - step(1.12, 1.20, gb_now)) * face_px * ~eye).astype(np.float32)
tint(grey, np.full_like(rg, 1.43), np.full_like(gb, 1.31), 1.05)
print("PAINT difetti: trattini", int((thin > .3).sum()), "aloni", int((grey > .3).sum()))

# sopracciglia e ciglia: le forme ricalcate dal concept, nella vista di fronte misurata (camere.json)
rig = json.load(open(cams))
S, cam = rig["scale"], rig["views"][0]


def view(P):
    t, e = cam["yaw"], cam["pitch"]
    right = np.array([np.cos(t), np.sin(t), 0])
    up = np.array([-np.sin(t) * np.sin(e), np.cos(t) * np.sin(e), np.cos(e)])
    return np.stack([cam["cx"] + S * (P @ right), cam["cy"] - S * (P @ up)], -1)


def signed(poly, q):
    poly = np.array(poly, float)
    best, odd = np.full(len(q), 1e9), np.zeros(len(q), bool)
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        t = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(q - a - t[:, None] * (b - a), axis=1))
        odd ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (
            q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(odd, -best, best)


def curve(points, n=80):
    """Catmull-Rom sui punti ricalcati."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n // (len(p) - 3), endpoint=False)[:, None]
        out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t ** 2
                          + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.vstack(out + [p[-2:-1]])


centre_view = view(cen)
# facce della fronte (non le ciocche davanti): vicine alla superficie media attorno a ogni sopracciglio
BROW_SKIN = np.zeros(len(tri), bool)
for n_ in ("sop_sx", "sop_dx"):
    at = np.nonzero((cen[:, 1] < -0.05) & (signed(rig[n_], centre_view) < 26))[0]
    x_, y_, z_ = cen[at].T
    T_ = np.stack([np.ones_like(x_), x_, z_, x_ * x_, x_ * z_, z_ * z_], 1)
    keep_ = np.ones(len(at), bool)
    for _ in range(8):
        fit_ = np.linalg.lstsq(T_[keep_], y_[keep_], rcond=None)[0]
        keep_ = np.abs(T_ @ fit_ - y_) < 0.010
    BROW_SKIN[at[np.abs(T_ @ fit_ - y_) < 0.016]] = True
# colore della pelle senza sopracciglia e ciglia: media dei texel di pelle per caselle della vista, poi riempita
grid_sum, grid_n = np.zeros((125, 125, 3)), np.zeros((125, 125))
near_face = np.nonzero((facing | BROW_SKIN) & (centre_view[:, 0] > 215) & (centre_view[:, 0] < 670) & (centre_view[:, 1] > 420) & (centre_view[:, 1] < 770))[0]
patches = {}
for f in near_face:
    got = texels(f)
    if not got:
        continue
    X, Y, P = got
    q = view(P)
    patches[f] = (X, Y, q)
    ok = (skin[Y, X] > 0.9) & (luma[Y, X] > 0.42)
    i, j = (q[ok] // 8).astype(int).T
    np.add.at(grid_sum, (j, i), px[Y[ok], X[ok], :3])
    np.add.at(grid_n, (j, i), 1)
solid = grid_n > 12
fill = np.where(solid[..., None], grid_sum / np.maximum(grid_n, 1)[..., None], 0)
base = solid.astype(float)
for _ in range(200):  # riempimento morbido delle caselle vuote
    nb = sum(np.roll(fill * base[..., None], s_, a_) for a_ in (0, 1) for s_ in (1, -1))
    nn = sum(np.roll(base, s_, a_) for a_ in (0, 1) for s_ in (1, -1))
    empty = ~solid & (nn > 0)
    fill[empty] = nb[empty] / nn[empty][:, None]
    base[empty] = 1


def skin_at(q):
    g = np.clip(q / 8 - 0.5, 0, 123.99)
    i, j = np.floor(g).astype(int).T
    a, b = (g - np.floor(g)).T[..., None]
    return (fill[j, i] * (1 - a) * (1 - b) + fill[j, i + 1] * a * (1 - b) + fill[j + 1, i] * (1 - a) * b
            + fill[j + 1, i + 1] * a * b)


smooth = {n_: curve(rig[n_] + rig[n_][:1], 68) for n_ in ("sop_sx", "sop_dx")}
lash = {n_: curve(rig[n_]) for n_ in ("ciglia_sx", "ciglia_dx")}
drawn = 0
# le facce a filo (area nulla nella texture) si coprono dai loro vertici, altrimenti restano righe scure
for f in np.nonzero(BROW_SKIN)[0]:
    for i in range(3):
        u_, v_ = (uv[f * 3 + i] * (W, H)).astype(int)
        px[max(v_ - 2, 0):v_ + 3, max(u_ - 2, 0):u_ + 3, :3] = skin_at(view(co[tri[f, i]][None]))[0]
for f, (X, Y, q) in patches.items():
    old = px[Y, X, :3].copy()
    dark_old = 1 - step(0.30, 0.44, old @ np.array([0.3, 0.59, 0.11], np.float32))
    for n_, poly in smooth.items():
        if np.hypot(*(q.mean(0) - poly.mean(0))) > 130:
            continue
        if not BROW_SKIN[f]:
            continue
        d = signed(poly, q)
        # sotto il vecchio rilievo torna la pelle
        off = d < 30
        if off.any():
            veil = np.maximum(1 - step(12, 24, d), dark_old * (1 - step(24, 30, d)))
            px[Y, X, :3] += (skin_at(q) - px[Y, X, :3]) * veil[:, None]
            along = q @ np.array([0.94, 0.34 if n_ == "sop_sx" else -0.34])
            hair_ = 0.5 + 0.5 * np.sin((q[:, 1] * 0.9 - (q[:, 0] - 540) * (0.55 if n_ == "sop_sx" else -0.55)) * 1.7 + np.sin(along * 0.31) * 2.2)
            tone = np.array([0.262, 0.165, 0.130]) * (0.94 + 0.10 * hair_[:, None])
            m = 1 - step(-1.9, 1.5, d + (hair_ - 0.5) * 0.25)
            px[Y, X, :3] += (tone - px[Y, X, :3]) * (0.96 * m)[:, None]
            drawn += int((m > 0.5).sum())
    for n_, line in lash.items():
        if np.hypot(*(q.mean(0) - line.mean(0))) > 80:
            continue
        gap = np.linalg.norm(q[:, None] - line[None], axis=2)
        at = gap.argmin(1)
        d = gap.min(1)
        s_ = at / (len(line) - 1)
        outer = s_ if n_ == "ciglia_sx" else 1 - s_
        half = 0.5 + 1.9 * np.sin(np.pi * np.clip(s_, 0.02, 0.98)) ** 0.6 + 0.5 * outer
        above = (q[:, 1] < line[at, 1]) | (d < 3)
        # la fascia nera della base si riduce al filo del concept: sopra torna la palpebra
        back = dark_old * above * (1 - step(15, 24, d))
        px[Y, X, :3] += (skin_at(q) * 0.93 - px[Y, X, :3]) * back[:, None]
        m = 1 - step(half - 0.7, half + 0.9, d)
        px[Y, X, :3] += (np.array([0.105, 0.058, 0.045]) - px[Y, X, :3]) * m[:, None]
# il naso rimodellato: sotto, i texel dei vecchi buchi diventano pelle, poi si dipingono le due narici
base_tone = np.median(np.array([skin_at(np.array([[x_, y_]], float))[0] for x_ in (380, 470) for y_ in (730, 735)]), 0) * (0.97, 0.85, 0.80)
nose_px, before = 0, px[..., :3].copy()


def nose_tone(P, old):
    """Colore assoluto per punto: facce vicine che si dividono un texel scrivono lo stesso valore."""
    keep_ = np.exp(-((P[:, 0] / np.interp(P[:, 2], [0.41, 0.47], [0.064, 0.036])) ** 2 + ((P[:, 2] - 0.390) / np.where(P[:, 2] > 0.390, 0.066, 0.032)) ** 2) ** 1.3)[:, None]
    tone_ = old * (1 - keep_) + base_tone * keep_
    for side_ in (-1, 1):
        d_ = (P - (0.0255 * side_, -0.338, 0.3845)) / (0.0105, 0.026, 0.0066)
        hole = 0.88 * np.exp(-(d_ ** 2).sum(1) ** 1.6)[:, None]
        tone_ = tone_ * (1 - hole) + np.array([0.33, 0.13, 0.095]) * hole
    return tone_, keep_[:, 0]


for f in np.nonzero((cen[:, 1] < -0.24) & (np.abs(cen[:, 0]) < 0.085) & (cen[:, 2] > 0.350) & (cen[:, 2] < 0.505))[0]:
    got = texels(f)
    if got:
        X, Y, P = got
    else:  # facce a filo nella texture
        P = co[tri[f]]
        X, Y = np.clip((uv[f * 3:f * 3 + 3] * (W, H)).astype(int), 0, W - 1).T
    px[Y, X, :3], k_ = nose_tone(P, before[Y, X])
    skin[Y, X] = np.maximum(skin[Y, X], k_)
    nose_px += len(P)
del before
print("PAINT naso texel", nose_px)
# dorso e punta del naso piu' rossi, come nella tavola; i bordi delle facce si sovrappongono: un solo passaggio per texel
blush, shine = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
for f, (X, Y, q) in patches.items():
    red = np.exp(-((q[:, 0] - 420) / 54) ** 2 - ((q[:, 1] - 675) / 58) ** 2) + 0.6 * np.exp(
        -((q[:, 0] - 412) / 28) ** 2 - ((q[:, 1] - 592) / 26) ** 2)
    blush[Y, X] = np.clip(red, 0, 1) * skin[Y, X]
    shine[Y, X] = np.exp(-((q[:, 0] - 412) / 24) ** 2 - ((q[:, 1] - 668) / 24) ** 2)
px[..., :3] *= 1 - blush[..., None] * np.array([0.0, 0.15, 0.19], np.float32)
print("PAINT sopracciglia ridisegnate", drawn)
# sotto gli occhi la base ha dipinto le pieghe: torna la pelle, con un'ombra calda e larga come nella tavola
for f, (X, Y, q) in patches.items():
    for (u_, v_), half_ in zip(rig["iris"], (62, 72)):
        d_ = ((q[:, 0] - u_) / half_) ** 2 + ((q[:, 1] - v_ - 44) / 26) ** 2
        if not len(d_) or d_.min() > 1.3:
            continue
        w_ = (1 - step(0.55, 1.2, d_)) * (q[:, 1] > v_ + 26) * (~eye[Y, X])
        warm = np.exp(-((q[:, 1] - v_ - 43) / 8.0) ** 2) * np.clip(1 - ((q[:, 0] - u_) / half_) ** 2, 0, 1)
        goal = skin_at(np.stack([q[:, 0], np.maximum(q[:, 1], v_ + 62)], -1)) * (1 - warm[:, None] * np.array([0.05, 0.17, 0.20]))
        px[Y, X, :3] += (goal - px[Y, X, :3]) * w_[:, None]
# taglio della bocca: una linea scura continua come nella tavola; la base ci lasciava un filo di pelle chiara
lip = (np.abs(cen[:, 0]) < 0.115) & (cen[:, 1] < -0.24) & (cen[:, 2] > 0.285) & (cen[:, 2] < 0.345)
under = lip & (nor[:, 2] < -0.55)
bins = np.linspace(-0.10, 0.10, 21)
heights = [np.median(cen[under & (np.abs(cen[:, 0] - b_) < 0.008), 2]) if (under & (np.abs(cen[:, 0] - b_) < 0.008)).sum() > 3 else np.nan for b_ in bins]
heights = np.array(heights)
known = np.isfinite(heights)
print("PAINT taglio della bocca", np.c_[bins, heights][known].round(3).tolist())
SEAM = np.polyfit(bins[known], heights[known], 4)
line = np.zeros((H, W), np.float32)
for f in np.nonzero(lip)[0]:
    got = texels(f)
    if got:
        X, Y, P = got
        off = P[:, 2] - np.polyval(SEAM, P[:, 0])
        ends = np.clip((MOUTH - np.abs(P[:, 0] - MOUTH_X)) / 0.015, 0, 1)
        line[Y, X] = np.maximum(line[Y, X], np.exp(-(off / (0.0016 + 0.0014 * ends)) ** 2) * ends ** 0.5)
px[..., :3] = px[..., :3] * (1 - 0.9 * line[..., None]) + np.array([0.36, 0.14, 0.10], np.float32) * 0.9 * line[..., None]
# orecchie: la base ha un rosso quasi puro nella conca, che in ombra diventa una macchia
ears = np.zeros((H, W), np.float32)
for f in np.nonzero((np.abs(cen[:, 0]) > 0.29) & (np.abs(cen[:, 2] - 0.46) < 0.14) & (np.abs(cen[:, 1] + 0.02) < 0.15))[0]:
    got = texels(f)
    if got:
        side = np.abs(got[2] - (0, -0.02, 0.46)) - (0.29, 0, 0)
        ears[got[1], got[0]] = np.clip(side[:, 0] / 0.05, 0, 1) * np.clip((0.13 - side[:, 2]) / 0.04, 0, 1) * np.clip((0.14 - side[:, 1]) / 0.04, 0, 1)
where = ears > 0
ear = px[where][:, :3]
reddish = np.clip((ear[:, 0] - 0.26) / 0.10, 0, 1) * ears[where]  # i capelli scuri restano come sono
for channel, floor in ((1, 0.60), (2, 0.46)):
    lack = np.maximum(floor * ear[:, 0] - ear[:, channel], 0) * reddish
    ear[:, channel] += 0.85 * lack
px[where, :3] = ear
print("PAINT orecchie", len(ear))

painted = 0
box = facing & (fx > 290) & (fx < 680) & (fz > 480) & (fz < 625)
for f in np.nonzero(box)[0]:
    q = co[tri[f]]
    d = dots[((dots[:, :3] > q.min(0) - 0.008) & (dots[:, :3] < q.max(0) + 0.008)).all(1)]
    if not len(d):
        continue
    got = texels(f)
    if not got:
        continue
    X, Y, P = got
    new = ~seen[Y, X]
    X, Y, P = X[new], Y[new], P[new]
    seen[Y, X] = True
    dark = np.zeros(len(P))
    for x, y, z, r, s in d:
        dark = np.maximum(dark, s * np.exp(-(((P - (x, y, z)) ** 2).sum(1) / r ** 2) ** 1.4))
    dark *= skin[Y, X] * ~eye[Y, X]
    px[Y, X, :3] *= 1 - dark[:, None] * np.array([0.17, 0.40, 0.46])
    painted += int((dark > 0.1).sum())
# collo: la base ci ha dipinto graffi e pieghe; sotto la mascella torna un tono che cambia solo girando attorno
NECK_Y = 0.058
turn_ = np.arctan2(cen[:, 1] - NECK_Y, cen[:, 0])
throat = {}
for f in np.nonzero(cen[:, 2] < 0.19)[0]:
    got = texels(f)
    if got:
        throat[f] = got
sample = [(turn_[f], np.median(px[Y, X, :3], 0)) for f, (X, Y, P) in throat.items() if cen[f, 2] > 0.05 and np.median(skin[Y, X]) > 0.9]
angle_, tone_ = np.array([a for a, _ in sample]), np.array([t for _, t in sample])
grid_a = np.linspace(-np.pi, np.pi, 37)
ring_ = np.array([np.median(tone_[np.abs((angle_ - a + np.pi) % (2 * np.pi) - np.pi) < 0.35], 0) for a in grid_a])
for _ in range(6):
    ring_[:-1] = (np.roll(ring_[:-1], 1, 0) + 2 * ring_[:-1] + np.roll(ring_[:-1], -1, 0)) / 4
    ring_[-1] = ring_[0]
neck_w = np.zeros((H, W), np.float32)
before = px[..., :3].copy()
for f, (X, Y, P) in throat.items():
    a = np.arctan2(P[:, 1] - NECK_Y, P[:, 0])
    goal = np.stack([np.interp(a, grid_a, ring_[:, i]) for i in range(3)], 1)
    w_ = (1 - step(0.13, 0.18, P[:, 2])) * (px[Y, X, 0] > 0.30)
    px[Y, X, :3] = before[Y, X] + (goal - before[Y, X]) * w_[:, None]
    neck_w[Y, X] = w_
del before
print("PAINT collo", len(throat), ring_.min(0).round(2), ring_.max(0).round(2))
# la base arriva con il riflesso raddoppiato (specularColorFactor 2), che Godot ignora: in Blender ingrigiva i capelli
next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular Tint"].default_value = (1, 1, 1, 1)
write(img, px)

# la mappa di rilievo porta ancora le vecchie sopracciglia e le pieghe della palpebra: li' torna liscia
bump = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "normal" in n.image.name)
nm = read(bump)
if nm.shape != px.shape:
    raise SystemExit("la mappa di rilievo ha una misura diversa dal colore: %s" % (nm.shape,))
flat_n = neck_w.copy()
for f, (X, Y, q) in patches.items():
    w_ = np.zeros(len(q))
    for n_, poly in smooth.items():
        if BROW_SKIN[f]:
            w_ = np.maximum(w_, 1 - step(26, 34, signed(poly, q)))
    for line in lash.values():
        if np.hypot(*(q.mean(0) - line.mean(0))) < 90:
            w_ = np.maximum(w_, 1 - step(20, 30, np.linalg.norm(q[:, None] - line[None], axis=2).min(1)))
    for (u_, v_), half_ in zip(rig["iris"], (74, 82)):  # pieghe sotto l'occhio
        w_ = np.maximum(w_, 1 - step(0.8, 1.15, ((q[:, 0] - u_) / half_) ** 2 + ((q[:, 1] - v_ - 42) / 34) ** 2))
    nose_ = ((q[:, 0] - 422) / 75) ** 2 + ((q[:, 1] - 690) / 60) ** 2
    w_ = np.maximum(w_, 1 - step(0.7, 1.2, nose_))
    flat_n[Y, X] = np.maximum(flat_n[Y, X], w_)
for f in np.nonzero(BROW_SKIN)[0]:
    for i in range(3):
        u_, v_ = (uv[f * 3 + i] * (W, H)).astype(int)
        flat_n[max(v_ - 2, 0):v_ + 3, max(u_ - 2, 0):u_ + 3] = 1
nm[..., :3] += (np.array([0.5, 0.5, 1.0], np.float32) - nm[..., :3]) * flat_n[..., None]
write(bump, nm)
print("PAINT rilievo spianato", int((flat_n > 0.5).sum()))

# le basi Hunyuan sono lucide come plastica: pavimento di rugosita' ovunque, gli occhi hanno il loro materiale
mr = read(rough)
mr[..., 1] = np.maximum(mr[..., 1], 0.66)
# la punta del naso e' il solo punto lucido del viso, come nella tavola
mr[..., 1] -= 0.20 * shine
write(rough, mr)
print("PAINT texel di lentiggini", painted, "iride", int((iris > 0.5).sum()), "pelle", round(float((skin > .5).mean()), 2),
      "capelli", round(float((hair > .5).mean()), 2))
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
