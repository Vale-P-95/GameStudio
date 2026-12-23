"""Chioma di muschio, felci sulle spalle e lichene sulla barba del leshy, in geometria (skill fedelta-riferimento, passo 7). Zero crediti.

Le ciocche partono dal cappuccio liscio della base e scendono seguendo la superficie, come nel concept `leshy_riferimento_higgsfield.jpg`. Niente davanti al
volto: il lichene comincia sotto la bocca. Tutto finisce in un solo oggetto, `leshy_Accessori`, con una texture sua (2048x2048: ciocche, foglia, lichene).

Uso: python ciocche.py <leshy.glb> <cartella texture nuove> <uscita.glb>
"""
import os
import sys

import bpy
import cv2
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

modello, tx, esce = sys.argv[1:4]
rng = np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(modello))
corpo = next(o for o in bpy.data.objects if o.type == "MESH" and o.name == "leshy")
for o in bpy.data.objects:                                           # via i vuoti dell'esportazione, la posa resta
    if o.type == "MESH":
        m = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = m
VC = np.array([corpo.matrix_world @ v.co for v in corpo.data.vertices])
bvh = BVHTree.FromPolygons([Vector(v) for v in VC], [tuple(p.vertices) for p in corpo.data.polygons])
VERTICI, FACCE, UVS, TAGLI = [], [], [], []                         # TAGLI: dove comincia ogni gruppo di pezzi (attributo `pezzo`)


def unita(v):
    return v / max(np.linalg.norm(v), 1e-9)


def tubo(linea, larghi, spessi, normali, zona, lati=6, giro=0.0):
    """Ciocca chiusa: sezione ovale lungo `linea`; zona = (u0, u1, v0, v1) nella texture, v lungo la ciocca."""
    n = len(linea)
    b0 = len(VERTICI)
    tan = np.gradient(linea, axis=0)
    for i in range(n):
        t = unita(tan[i])
        nn = unita(normali[i] - t * (normali[i] @ t))
        s = np.cross(t, nn)
        for k in range(lati + 1):                                    # il primo giro di vertici si ripete per la cucitura UV
            a = 2 * np.pi * k / lati + giro
            c, d = np.cos(a), np.sin(a)
            VERTICI.append(linea[i] + s * (c * larghi[i]) + nn * (d * spessi[i]))
            UVS.append((zona[0] + (zona[1] - zona[0]) * k / lati, zona[2] + (zona[3] - zona[2]) * i / (n - 1)))
    L = lati + 1
    for i in range(n - 1):
        for k in range(lati):
            p = b0 + i * L + k
            FACCE.append((p, p + L, p + L + 1, p + 1))
    for base, verso in ((b0, 1), (b0 + (n - 1) * L, -1)):
        g = [base + k for k in range(lati)]
        FACCE.append(tuple(g if verso > 0 else g[::-1]))


def scende(inizio, lungo, passi, alza, devia=0.0, onda=0.0, punta_fuori=0.0, giu=(0, 0, -1), libera=0.8):
    """Cammina sulla superficie verso il basso, a distanza `alza(t)`; dopo `libera` si stacca e si arriccia."""
    p = Vector(inizio)
    q, n, _, _ = bvh.find_nearest(p)
    linea, norme = [], []
    passo = lungo / passi
    fase = rng.uniform(0, 6.28)
    v = None
    n = np.array(n)
    for i in range(passi + 1):
        t = i / passi
        linea.append(np.array(q) + n * alza(t) + (np.array([0, 0, 0]) if v is None else np.cross(n, v) * onda * np.sin(fase + 7.5 * t) * t))
        norme.append(n.copy())
        g = np.array(giu, float)
        d = unita(g - n * (g @ n) + 1e-6)
        lato = np.cross(n, d)
        v = unita(d + lato * devia * (1 - 0.6 * t))
        q2, n2, _, _ = bvh.find_nearest(Vector(np.array(q) + v * passo + n * 0.01))
        n = unita(0.55 * n + 0.45 * np.array(n2))
        q = q2
    linea = np.array(linea)
    if punta_fuori:
        t = np.linspace(0, 1, passi + 1)
        k = ((t - libera) / (1 - libera)).clip(0, 1) ** 1.6
        linea += np.array(norme) * (k * punta_fuori)[:, None]
        linea += np.cross(np.array(norme), np.gradient(linea, axis=0) / passo) * (k * rng.uniform(-1, 1) * abs(punta_fuori))[:, None]
    return linea, np.array(norme)


def dal_raggio(az, z, cy=-0.02):
    """Punto della superficie visto da fuori: azimut 0 dietro, positivo verso la sua sinistra."""
    d = np.array([np.sin(az), np.cos(az), 0])
    q = bvh.ray_cast(Vector(np.array([0, cy, z]) + d * 1.2), Vector(-d))
    return None if q[0] is None else np.array(q[0])


# --- chioma: file sovrapposte dal basso verso l'alto, poi ciocche sottili sopra ---
file = [(1.70, 13, 1.05, 0.26, 0.033), (1.80, 15, 1.30, 0.30, 0.032), (1.90, 16, 1.55, 0.36, 0.031), (1.99, 16, 1.62, 0.42, 0.030), (2.07, 14, 1.62, 0.46, 0.029), (2.13, 11, 1.65, 0.46, 0.028)]
quante = 0
for r, (z, n, ampio, lungo, largo) in enumerate(file):
    for i in range(n):
        az = ampio * (2 * (i + 0.5 + 0.35 * rng.uniform(-1, 1)) / n - 1)
        p = dal_raggio(az, z + rng.uniform(-0.018, 0.018))
        if p is None or p[1] < (-0.085 if z > 2.04 else -0.055) and z > 1.95 or p[1] < -0.02 and z < 1.95:
            continue
        L = lungo * rng.uniform(0.8, 1.15) * (1 - 0.30 * max(0, abs(az) - 0.6))
        w = largo * rng.uniform(0.75, 1.2)
        s = rng.uniform(0.008, 0.0125)
        base = 0.0035 + 0.0022 * r
        linea, nor = scende(p, L, 13, lambda t, b=base: b * min(1, 0.25 + 3 * t) + 0.004 * np.sin(np.pi * t), rng.normal(0, 0.09) - 0.10 * np.sign(az) * max(0, abs(az) - 0.7), 0.008, rng.uniform(0.012, 0.045), libera=0.68)
        t = np.linspace(0, 1, 14)
        prof = np.interp(t, [0, 0.12, 0.45, 0.75, 1], [0.55, 0.9, 1.0, 0.72, 0.04])
        u = rng.integers(0, 6)
        tubo(linea, w * prof, s * prof ** 0.8, nor, (u / 8, (u + 1) / 8, 0.98, 0.02), 6)
        quante += 1
for i in range(74):                                                  # fili sottili, più mossi
    az, z = rng.uniform(-1.55, 1.55), rng.uniform(1.74, 2.13)
    p = dal_raggio(az, z)
    if p is None or p[1] < -0.03:
        continue
    L = rng.uniform(0.26, 0.5) * (1 - 0.30 * max(0, abs(az) - 0.6))
    linea, nor = scende(p, L, 14, lambda t: 0.014 + 0.010 * np.sin(np.pi * t), rng.normal(0, 0.16) - 0.12 * np.sign(az) * max(0, abs(az) - 0.7), 0.016, rng.uniform(0.02, 0.07), libera=0.6)
    t = np.linspace(0, 1, 15)
    w = rng.uniform(0.006, 0.0105)
    u = rng.integers(0, 6)
    tubo(linea, w * np.interp(t, [0, 0.2, 0.7, 1], [0.5, 1, 0.75, 0.05]), 0.62 * w * np.interp(t, [0, 0.2, 0.7, 1], [0.5, 1, 0.75, 0.05]), nor, (u / 8, (u + 0.5) / 8, 0.98, 0.02), 5)
    quante += 1

TAGLI.append(len(VERTICI))

# --- felci: fronde vere, pinna per pinna, ogni pinna un solido sottile ---
def fronda(radice, verso, su, lungo, largo, curva, coppie=13):
    verso, su = unita(np.asarray(verso, float)), unita(np.asarray(su, float))
    t = np.linspace(0, 1, 13)
    asse = np.array([radice + verso * lungo * (x - 0.12 * x * x) + su * lungo * (curva[0] * x - curva[1] * x * x) for x in t])
    r = 0.0032 * (1 - 0.8 * t)
    tubo(asse, r, r, np.repeat(su[None], len(t), 0), (0.76, 0.80, 0.98, 0.02), 4)
    tan = np.gradient(asse, axis=0)
    for i in range(coppie):
        x = 0.10 + 0.88 * i / (coppie - 1)
        c = np.array([np.interp(x, t, asse[:, k]) for k in range(3)])
        d = unita(np.array([np.interp(x, t, tan[:, k]) for k in range(3)]))
        nn = unita(su - d * (su @ d))
        lt = np.cross(d, nn)
        l_ = largo * np.interp(x, [0.1, 0.3, 0.6, 1.0], [0.55, 1.0, 0.8, 0.10]) * rng.uniform(0.9, 1.1)
        for s in (1, -1):
            v = unita(lt * s + d * 0.42 - nn * 0.10)
            p = np.array([c + v * l_ * k - nn * l_ * 0.22 * k * k for k in (0, 0.22, 0.55, 0.85, 1.0)])
            w = l_ * 0.155 * np.array([0.45, 1.0, 0.92, 0.5, 0.06])
            tubo(p, w, np.full(5, 0.0011), np.repeat(nn[None], 5, 0), (0.875, 0.995, 0.02, 0.48), 4)


gruppi = {1: [], -1: []}
for lato in (1, -1):                                                 # come nel concept: folte sulla sua sinistra, più rade a destra
    for i in range(9 if lato > 0 else 6):
        x = lato * rng.uniform(0.155, 0.235)
        y = rng.uniform(-0.03, 0.10)
        q = bvh.ray_cast(Vector((x, y, 2.4)), Vector((0, 0, -1)))
        while q[0] is not None and q[1].z < 0.35:
            q = bvh.ray_cast(q[0] - Vector((0, 0, 0.004)), Vector((0, 0, -1)))
        if q[0] is None or q[0].z < 1.5:
            continue
        n = np.array(q[1])
        a = rng.uniform(-0.6, 1.3)
        verso = np.array([lato * np.cos(a), np.sin(a) * 0.9, rng.uniform(0.35, 0.8)])
        fronda(np.array(q[0]) - n * 0.006, verso, unita(n + np.array([-0.2 * lato, 0, 0.5])), rng.uniform(0.13, 0.215) * (1.1 if lato > 0 else 0.9), rng.uniform(0.036, 0.05), (0.18, rng.uniform(0.35, 0.6)))
        gruppi[lato].append(np.array(q[0]))
TAGLI.append(len(VERTICI))
# muschio: cuscinetti di ciuffi corti attorno alle radici delle felci
for lato in (1, -1):
    for i in range(130 if lato > 0 else 90):
        c = gruppi[lato][rng.integers(len(gruppi[lato]))]
        p = c + rng.normal(0, 1, 3) * [0.028, 0.034, 0.012]
        q, n, _, _ = bvh.find_nearest(Vector(p))
        if q.z < 1.6 or abs(q.x) < 0.13:
            continue
        n = np.array(n)
        v = unita(n + rng.normal(0, 0.45, 3))
        l_, w = rng.uniform(0.012, 0.028), rng.uniform(0.0045, 0.008)
        l3 = np.array([np.array(q) - n * 0.004 + v * l_ * k + np.array([0, 0, -0.25 * l_ * k * k]) for k in (0, 0.4, 0.8, 1)])
        tubo(l3, w * np.array([1, 0.9, 0.5, 0.06]), w * np.array([1, 0.9, 0.5, 0.06]), np.repeat(np.cross(v, [0.3, 0.5, 0.8])[None], 4, 0), (0.80, 0.86, 0.02, 0.48), 4)

TAGLI.append(len(VERTICI))
# --- lichene: riccioli ramificati ai bordi e in fondo alla barba, mai sopra la bocca ---
def riccio(p, n, lungo, w, u, ramo=True):
    fuori = unita(np.array([p[0] * 5.5, -0.45, 0]) + 0.35 * n)
    d = unita(np.array([0, 0, -1.0]) + fuori * rng.uniform(0.10, 0.5))
    lato = np.cross(d, fuori)
    f, a = rng.uniform(0, 6.28), rng.uniform(0.004, 0.009)
    t = np.linspace(0, 1, 9)
    linea = np.array([p - n * 0.004 + d * lungo * x + lato * a * np.sin(f + 9 * x) * x ** 0.5 + fuori * (a * np.cos(f + 9 * x) * x ** 0.5 + 0.010 * x) for x in t])
    k = np.interp(t, [0, 0.3, 0.75, 1], [0.8, 1, 0.6, 0.08])
    tubo(linea, w * k, w * k * 0.7, np.repeat(fuori[None], 9, 0), (0.80 + 0.06 * u, 0.86 + 0.0 * u, 0.98, 0.52), 4)
    if ramo:
        for i in (3, 5):
            v = unita(d * 0.6 + lato * rng.choice([-1, 1]) + fuori * rng.uniform(-0.2, 0.5))
            l2 = np.array([linea[i] + v * lungo * 0.32 * x + np.array([0, 0, -0.10 * lungo * x * x]) for x in np.linspace(0, 1, 5)])
            k2 = np.array([1, 0.9, 0.7, 0.4, 0.06]) * 0.7
            tubo(l2, w * k2, w * k2 * 0.7, np.repeat(fuori[None], 5, 0), (0.80, 0.86, 0.98, 0.52), 4)


N = np.array([v.normal for v in corpo.data.vertices]) @ np.array(corpo.matrix_world.to_3x3()).T
zb = VC[:, 2]
barba = (VC[:, 1] < -0.13 - (zb - 1.45) * 0.1) & (VC[:, 0] > np.interp(zb, [1.45, 1.56, 1.65], [-0.045, -0.065, -0.095])) & (VC[:, 0] < np.interp(zb, [1.45, 1.56, 1.65, 1.75], [0.012, 0.02, 0.05, 0.10])) & (zb > 1.475) & (zb < 1.77)
cand = np.where(barba)[0]
presi = []
for i in rng.permutation(cand):
    p = VC[i]
    if N[i][1] > 0.35 or any(np.linalg.norm(p - q) < 0.0155 for q in presi):
        continue
    bordo = abs(N[i][0])
    if rng.random() > np.interp(p[2], [1.55, 1.66, 1.77], [1.0, 0.35, 0.03]) + 0.5 * bordo:
        continue
    presi.append(p)
    if len(presi) > 75:
        break
for p in presi:
    n = np.array(bvh.find_nearest(Vector(p))[1])
    k = np.interp(p[2], [1.5, 1.77], [1.0, 0.6])
    riccio(p, n, k * rng.uniform(0.045, 0.085), k * rng.uniform(0.0028, 0.0044), 0)

TAGLI.append(len(VERTICI))
# --- petto dietro la barba: la base lì non aveva superficie, e con il busto dritto si vedeva il vuoto ---
punti_ = []
for gx in np.linspace(-0.19, 0.19, 20):
    for gz in np.linspace(1.38, 1.80, 22):
        if gz > 1.44 and -0.13 < gx < 0.11:
            continue
        q = bvh.ray_cast(Vector((gx, -1, gz)), Vector((0, 1, 0)))
        if q[0] is not None and -0.20 < q[0].y < 0:
            punti_.append(tuple(q[0]))
punti_ = np.array(punti_)
base_ = lambda x, z: np.stack([np.ones_like(x), x, z, x * x, z * z, x * z], -1)
coef = np.linalg.lstsq(base_(punti_[:, 0], punti_[:, 2]), punti_[:, 1], rcond=None)[0]
for _ in range(4):                                                   # le ciocche davanti alla giacca non contano
    e = punti_[:, 1] - base_(punti_[:, 0], punti_[:, 2]) @ coef
    k = np.abs(e) < 0.018
    coef = np.linalg.lstsq(base_(punti_[k, 0], punti_[k, 2]), punti_[k, 1], rcond=None)[0]
# trama: la stessa del dorso, con le coordinate della carta più grande
co_uv = {}
for p in corpo.data.polygons:
    c = VC[list(p.vertices)].mean(0)
    if 0.17 < c[1] and abs(c[0]) < 0.12 and 1.36 < c[2] < 1.46:
        for li in p.loop_indices:
            co_uv[corpo.data.loops[li].vertex_index] = tuple(corpo.data.uv_layers.active.data[li].uv)
ki = np.array(list(co_uv))
qu = np.array([co_uv[i] for i in ki])
sel = np.linalg.norm(qu - np.median(qu, 0), axis=1) < 0.12
af = np.linalg.lstsq(np.c_[VC[ki[sel]][:, [0, 2]], np.ones(sel.sum())], qu[sel], rcond=None)[0]
PETTO = len(FACCE)
b0, gx, gz = len(VERTICI), np.linspace(-0.15, 0.10, 11), np.linspace(1.44, 1.80, 13)
for zz in gz:
    for xx in gx:
        y = float(base_(np.array(xx), np.array(zz)) @ coef) + 0.007
        for dx, dz in ((0, 0), (0.012, 0), (-0.012, 0), (0, 0.015), (0, -0.015)):  # dove la giacca c'è, il petto sta dietro
            q = bvh.ray_cast(Vector((xx + dx, -1, zz + dz)), Vector((0, 1, 0)))[0]
            if q is not None and y - 0.035 < q.y < 0.0:
                y = max(y, q.y + 0.010)
        VERTICI.append(np.array([xx, y, zz]))
        # la tela del dorso ripetuta a specchio, lontano da toppe e cucitura
        UVS.append(tuple(np.array([-0.15 + 0.125 - abs((xx + 0.15) % 0.25 - 0.125), 1.33 + 0.12 - abs((zz - 1.44) % 0.24 - 0.12), 1.0]) @ af))
for i in range(len(gz) - 1):
    for k in range(len(gx) - 1):
        if gz[i + 1] > np.interp(gx[k], [-0.15, -0.10, -0.06], [1.62, 1.70, 1.81]):
            continue
        p = b0 + i * len(gx) + k
        FACCE.append((p, p + 1, p + len(gx) + 1, p + len(gx)))

# --- mesh ---
me = bpy.data.meshes.new("leshy_Accessori")
me.from_pydata([tuple(v) for v in VERTICI], [], FACCE)
uv = me.uv_layers.new(name="UVMap")
idx = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", idx)
uv.data.foreach_set("uv", np.array(UVS)[idx].ravel())
me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
at = me.attributes.new("pezzo", "INT", "POINT")                       # 0 chioma, 1 felci, 2 muschio, 3 lichene, 4 petto
at.data.foreach_set("value", np.searchsorted(TAGLI, np.arange(len(VERTICI)), side="right"))
me.update()
acc = bpy.data.objects.new("leshy_Accessori", me)
bpy.context.scene.collection.objects.link(acc)
import bmesh

bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:PETTO])
bm.to_mesh(me)
bm.free()

# --- texture 2048x2048 (quadrata: la chiede texture_per_godot.py) ---
L, A = 2048, 2048
yy, xx = np.mgrid[0:A, 0:L].astype(np.float32)
u, v = xx / L, 1 - yy / A


def fili(seme, fitti, lungo):
    """Filamenti lungo v, di larghezza varia."""
    r = np.random.default_rng(seme).random((max(2, int(lungo)), fitti)).astype(np.float32)
    return cv2.resize(r, (L, A), interpolation=cv2.INTER_CUBIC).clip(0, 1)


f = 0.5 * fili(1, 300, 5) + 0.32 * fili(2, 760, 9) + 0.18 * fili(3, 1400, 30)
f = np.clip((f - 0.5) * 2.1 + 0.5, 0, 1)
tono = np.array([[70, 74, 36], [84, 86, 46], [62, 68, 40], [94, 92, 50], [74, 82, 38], [86, 80, 44], [80, 84, 44], [80, 84, 44]], np.float32)
col = tono[np.minimum((u * 8).astype(int), 7)]
punta = np.clip((0.42 - v) / 0.42, 0, 1)[..., None]
col = col * (0.50 + 0.95 * f)[..., None]
col = col * (1 - 0.40 * punta) + np.array([134, 132, 74], np.float32) * (0.55 + 0.7 * f)[..., None] * 0.40 * punta
col *= (0.62 + 0.38 * np.clip((1 - v) / 0.30, 0, 1))[..., None]        # radici in ombra
alt = f * 5.0
z = u >= 0.75                                                        # colonna destra: stelo, muschio, lichene, foglia
stelo = (u >= 0.75) & (u < 0.80)
col[stelo] = np.array([92, 74, 34], np.float32) * (0.75 + 0.5 * f[stelo])[:, None]
m = (u >= 0.80) & (u < 0.87) & (v < 0.5)
g = 0.5 * fili(4, 500, 120) + 0.5 * fili(5, 1200, 400)
col[m] = np.array([112, 118, 38], np.float32) * (0.55 + 0.45 * v[m] * 2 + 0.55 * (g[m] - 0.5))[:, None]
m = (u >= 0.80) & (u < 0.87) & (v >= 0.5)
col[m] = np.array([146, 152, 112], np.float32) * (0.72 + 0.28 * (1 - v[m]) * 2 + 0.45 * (g[m] - 0.5))[:, None]
m = u >= 0.87                                                        # pinna: nervatura al centro e venature oblique
uu, vv = np.abs((u - 0.875) / 0.12 * 2 % 1 - 0.5) * 2, v / 0.5
vena = np.exp(-(((uu - 0.0) / 0.10) ** 2)) + 0.45 * np.clip(np.cos(2 * np.pi * (vv * 13 - uu * 1.6)), 0, 1) ** 4
col[m] = (np.array([88, 112, 40], np.float32) * (0.72 + 0.35 * vv[m] + 0.30 * vena[m] + 0.25 * (g[m] - 0.5))[:, None])
col[m] += np.array([46, 20, -6], np.float32) * np.clip(vv[m] - 0.72, 0, 1)[:, None] * 2.2       # punte dorate
alt = np.where(z, 2.0 * g, alt)
alt = np.where(m, 2.5 * vena, alt)
gx, gy = cv2.Sobel(alt.astype(np.float32), cv2.CV_32F, 1, 0) / 8, cv2.Sobel(alt.astype(np.float32), cv2.CV_32F, 0, 1) / 8
nor = np.dstack([-gx * 1.5, gy * 1.5, np.ones_like(gx)])
nor /= np.linalg.norm(nor, axis=2, keepdims=True)
orm = np.dstack([170 + 85 * f, np.full_like(f, 226), np.zeros_like(f)])
from PIL import Image

for n_, im in (("BC", col), ("N", (nor + 1) * 127.5), ("ORM", orm)):
    Image.fromarray(im.round().clip(0, 255).astype(np.uint8)).save(f"{tx}/T_LeshyVerde_{n_}.png")


def materiale(nome, pre):
    mt = bpy.data.materials.new(nome)
    mt.use_nodes = True
    n, l = mt.node_tree.nodes, mt.node_tree.links
    p = n["Principled BSDF"]

    def imm(k, dati):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.abspath(f"{tx}/{pre}_{k}.png"))
        t.image.colorspace_settings.name = "Non-Color" if dati else "sRGB"
        t.image.pack()
        return t

    l.new(imm("BC", False).outputs[0], p.inputs["Base Color"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(imm("N", True).outputs[0], nm.inputs["Color"])
    l.new(nm.outputs[0], p.inputs["Normal"])
    s = n.new("ShaderNodeSeparateColor")
    l.new(imm("ORM", True).outputs[0], s.inputs[0])
    l.new(s.outputs["Green"], p.inputs["Roughness"])
    l.new(s.outputs["Blue"], p.inputs["Metallic"])
    g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    if not any(x.name == "Occlusion" for x in g.interface.items_tree):
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    q = n.new("ShaderNodeGroup")
    q.node_tree = g
    l.new(s.outputs["Red"], q.inputs["Occlusion"])
    mt.use_backface_culling = True
    return mt


me.materials.append(materiale("M_Leshy_Verde", "T_LeshyVerde"))
corpo.data.materials[0].name = "vecchio"
corpo.data.materials[0] = materiale("M_Leshy", "T_Leshy")
me.materials.append(corpo.data.materials[0])
me.polygons.foreach_set("material_index", (np.arange(len(me.polygons)) >= PETTO).astype(int))
for k in list(corpo.data.color_attributes):                          # il colore ai vertici era tutto bianco
    corpo.data.color_attributes.remove(k)
bpy.ops.object.select_all(action="DESELECT")
for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(esce).replace(".glb", ".blend"))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(esce), export_format="GLB", export_yup=True, export_tangents=False)
tri = sum(len(p.vertices) - 2 for p in me.polygons)
print("RESULT ciocche", quante, "ricci", len(presi), "triangoli aggiunti", tri, "vertici", len(me.vertices))
