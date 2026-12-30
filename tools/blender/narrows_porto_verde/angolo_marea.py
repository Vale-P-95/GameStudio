"""L'angolo campione della riva: muro della banchina, scolo, tre massi veri, pozza e alghe posate una a una.

    python3 angolo_marea.py CARTELLA_SCANSIONI USCITA.glb

Le misure vengono da `pianta.py`, i conci da `pezzi_veri.py`. Ogni fronda parte da un punto vero della pietra, scende per
il suo peso e si appoggia: non attraversa il masso e non resta a mezz'aria. Tre livelli di dettaglio per alghe e patelle.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
for q in (QUI.parent / "narrows_porto",):
    if (q / "pezzi_veri.py").exists():
        sys.path.insert(0, str(q))
        break
import pianta  # noqa: E402
import pezzi_veri as pv  # noqa: E402

SCANSIONI, USCITA = Path(sys.argv[1]), sys.argv[2]
X0, X1, Y0 = 11.5, 24.5, -8.0
Z = pianta.BANCHINA
SCOLO = (16.5, 1.02)
caso = np.random.default_rng(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


def sfuma(t, a=0.0, b=1.0):
    t = min(max((t - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def linea(y):
    """Fin dove salgono le alghe brune: più in alto contro il muro in ombra, più in basso sui massi al sole."""
    return 0.92 + (0.52 - 0.92) * sfuma(-y, 0.15, 1.6)


def rumore(x, y, s, seme=0.0):
    return noise.noise(Vector((x * s, y * s, seme)))


def frattale(x, y, s, seme=0.0, n=4):
    return sum(rumore(x, y, s * 2 ** k, seme + 7 * k) / 2 ** k for k in range(n))


def metti(nome, me):
    o = bpy.data.objects.new(nome, me)
    S.collection.objects.link(o)
    return o


def materiale(nome):
    return bpy.data.materials.get(nome) or bpy.data.materials.new(nome)


# ------------------------------------------------------------------ muro, cordolo e scolo
c = pv.Cantiere(5)
pv.muro(c, X1 - X0, Z - 0.35 + 0.6, lambda p: p + (X0, -0.045, -0.6), spesso=0.22, pezzo=(0.7, 1.55), corso=(0.42, 0.62), giunta=0.009, sporge=0.030, tondo=0.026,
        passo=0.13, sporco=0, chiara=0.95, storto=0.02)
x = X0
while x < X1 - 0.05:
    w = min(c.a_caso(0.9, 1.5), X1 - x)
    if X1 - x - w < 0.5:
        w = X1 - x
    pv.blocco(c, "pietra", (w - 0.014, 0.9, 0.36), (x + 0.007, -0.07, Z - 0.344 - c.a_caso(0, 0.006)), 0.05, 0.13, 0.005, 0.012, pv.tinta_pietra(c, 0.98), dentro=0.3)
    x += w
# quattro conci sporgenti attorno alla bocca dello scolo; quello sotto fa da beccuccio
sx, sz = SCOLO
for lar, pro, alt, px, pz in ((0.13, 0.17, 0.26, -0.265, -0.13), (0.13, 0.16, 0.26, 0.135, -0.13), (0.56, 0.19, 0.15, -0.28, 0.135), (0.50, 0.30, 0.13, -0.25, -0.265)):
    pv.blocco(c, "pietra", (lar, pro + 0.1, alt - 0.008), (sx + px, -0.06 - pro, sz + pz), 0.022, 0.05, 0.004, 0.008, pv.tinta_pietra(c, 0.86), dentro=0.3)
muro = c.finisci("muro")
buio = pv.Cantiere(6)
pv.blocco(buio, "pietra", (0.27, 0.05, 0.27), (sx - 0.135, -0.125, sz - 0.135), 0.002, 1.0, 0, 0, (0.03, 0.03, 0.028))
scolo_buio = buio.finisci("scolo_buio")
scolo_buio.data.materials[0] = materiale("buio")

# ------------------------------------------------------------------ massi veri
MASSI = [  # scansione, x, y, quanto affonda, gradi, scala, inclinazione
    ("a", 18.55, -1.75, 0.42, 205, (1.12, 1.0, 1.02), (0, 4)),
    ("b", 21.05, -0.95, 0.10, 12, (1.55, 1.35, 1.45), (4, 0)),
    ("c", 20.15, -2.75, 0.20, 70, (1.35, 1.0, 1.25), (14, 8)),
    ("a", 15.05, -1.15, 0.26, 80, (0.42, 0.52, 0.42), (0, -6)),
    ("c", 13.2, -0.85, 0.16, 160, (0.95, 0.85, 0.95), (10, 0)),
    ("b", 23.1, -1.9, 0.12, 100, (1.2, 1.1, 1.3), (0, 8)),
    ("a", 23.6, -0.7, 0.35, 330, (0.55, 0.6, 0.6), (5, 0)),
]
NOMI = {"a": "namaqualand_boulder_04", "b": "namaqualand_boulder_05", "c": "namaqualand_boulder_06"}


def scansione(m, facce):
    prima = set(S.objects)
    bpy.ops.import_scene.gltf(filepath=str(SCANSIONI / NOMI[m] / (NOMI[m] + ".gltf")))
    nuovi = [o for o in S.objects if o not in prima]
    o = next(o for o in nuovi if o.type == "MESH")
    o.data.transform(o.matrix_world)
    o.parent, o.matrix_world = None, Matrix()
    # nel file ogni faccia ha i suoi punti: si saldano, altrimenti la riduzione apre crepe
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.to_mesh(o.data); b.free()
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = facce / len(o.data.polygons)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([a.co for a in me.vertices])
    me.transform(Matrix.Translation(-Vector(((v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2, v[:, 2].min()))))
    for a in list(me.attributes):
        if a.name.startswith("custom") or a.name == "Color":
            me.attributes.remove(a)
    me.materials.clear(); me.materials.append(materiale("masso_" + m))
    me.uv_layers[0].name = "UVMap"
    for p in me.polygons:
        p.use_smooth = True
    for q in nuovi:
        bpy.data.objects.remove(q)
    return me


FORME = {m: scansione(m, n) for m, n in (("a", 15000), ("b", 9000), ("c", 9000))}
massi = []
for i, (m, x, y, giu, gradi, scala, storto) in enumerate(MASSI):
    me = FORME[m].copy()
    me.transform(Matrix.Translation((x, y, -giu)) @ Matrix.Rotation(math.radians(gradi), 4, "Z") @ Matrix.Rotation(math.radians(storto[0]), 4, "X")
                 @ Matrix.Rotation(math.radians(storto[1]), 4, "Y") @ Matrix.Diagonal((*scala, 1)))
    if max(scala) < 0.7:
        o = metti("t", me); d = o.modifiers.new("d", "DECIMATE"); d.ratio = 0.35
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    massi.append(metti(f"masso_{i}_{m}", me))

# ------------------------------------------------------------------ terreno: sabbia, banco di roccia, pozze, rigagnolo
POZZE = [(18.25, -4.05, 1.30, 0.66, 0.20, 0.0), (21.35, -3.15, 0.60, 0.33, 0.12, 2.0), (15.0, -3.2, 0.62, 0.30, 0.13, 4.0)]
RIGAGNOLO = [(16.5, -0.42), (16.42, -1.0), (16.6, -1.7), (16.75, -2.5), (17.1, -3.2), (17.5, -3.8)]
punti_masso = [np.array([v.co for v in o.data.vertices]) for o in massi]
piede = np.concatenate([p[np.abs(p[:, 2]) < 0.06][:, :2] for p in punti_masso])
from scipy.spatial import cKDTree  # noqa: E402

vicino_masso = cKDTree(piede)


def dalla_linea(x, y, linea_):
    m = 9.0
    for (ax, ay), (bx, by) in zip(linea_[:-1], linea_[1:]):
        t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0), 1)
        m = min(m, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return m


def in_pozza(x, y, p):
    """1 al centro, 0 sull'orlo, negativo fuori."""
    a, b, ra, rb, _, seme = p
    ang = math.atan2((y - b) / rb, (x - a) / ra)
    orlo = 1 + 0.16 * math.sin(2 * ang + seme) + 0.10 * math.sin(3 * ang + 1.7 * seme) + 0.05 * math.sin(7 * ang + seme) + 0.10 * rumore(x, y, 3.1, seme)
    return 1 - math.hypot((x - a) / ra, (y - b) / rb) / orlo


def suolo(x, y):
    """Quota, quanta roccia (0-1), quanto bagnato (0-1)."""
    sabbia = 0.015 * frattale(x, y, 0.8, 3) - 0.012 * max(-y - 1.0, 0) + 0.010 * rumore(x * 0.35 + y * 0.12, y, 6.5, 5) * sfuma(rumore(x, y, 0.7, 8), -0.2, 0.4)
    confine = 16.55 + 0.55 * frattale(0.3, y, 0.7, 11, 3) + 0.9 * sfuma(-y, 4.2, 6.0) + 6.0 * sfuma(-y, 5.0, 7.0)
    dentro = sfuma(confine - x + 0.35 * frattale(x, y, 1.6, 21, 3), -0.10, 0.75) * sfuma(-y, 1.35, 2.3)
    u = x * 0.42 + y * 0.90 + 0.30 * frattale(x, y, 0.55, 31, 3)
    k = u * 1.55
    dente = (k - math.floor(k))
    gradino = (sfuma(dente, 0.0, 0.12) - dente) * 0.17  # strati inclinati: una faccia ripida e una dolce
    k2 = u * 5.2 + 0.6 * rumore(x, y, 1.1, 41)
    d2 = k2 - math.floor(k2)
    roccia = 0.13 + gradino + (sfuma(d2, 0, 0.25) - d2) * 0.030 + 0.085 * frattale(x, y, 0.62, 51, 3)
    h = sabbia * (1 - dentro) + max(roccia, sabbia - 0.03) * dentro
    d = vicino_masso.query((x, y))[0]
    h += (0.045 * math.exp(-(d / 0.22) ** 2) + 0.010 * rumore(x, y, 5, 71) * math.exp(-d / 0.4)) * (1 - dentro)
    h += 0.05 * math.exp(-((y + 0.05) / 0.28) ** 2) * (0.6 + rumore(x, 0, 1.3, 81))
    bagnato = 0.22 + 0.50 * dentro
    r = dalla_linea(x, y, RIGAGNOLO) + 0.05 * rumore(x, y, 4, 91)
    h -= 0.055 * math.exp(-(r / 0.13) ** 2)
    bagnato = max(bagnato, 0.93 * math.exp(-(r / (0.42 + 0.16 * rumore(x, y, 1.7, 93) + 0.10 * sfuma(-y, 1.0, 3.0))) ** 2))
    for p in POZZE:
        t = in_pozza(x, y, p)
        quota = 0.05 if p is POZZE[2] else -0.035
        h = h * (1 - sfuma(t, -0.75, -0.05)) + (quota + 0.022 * sfuma(-t, 0.0, 0.25) + (h - quota) * 0.18) * sfuma(t, -0.75, -0.05)
        if t > -0.02:
            h -= p[4] * sfuma(t, -0.02, 0.42) * (0.8 + 0.5 * rumore(x, y, 2.6, 101))
        bagnato = max(bagnato, 0.97 * sfuma(t + 0.12 * rumore(x, y, 2.3, 111), -0.95, -0.12))
    return h, dentro, bagnato, max(math.exp(-d / 0.30), math.exp(y / 0.40), 0.9 * sfuma(max(in_pozza(x, y, p) for p in POZZE), 0.0, 0.3)), sfuma(max(in_pozza(x, y, p) for p in POZZE), -0.08, 0.06)


passo = 0.055
nx, ny = int((X1 - X0) / passo) + 1, int(-Y0 / passo) + 1
xs, ys = np.linspace(X0, X1, nx), np.linspace(Y0, 0.0, ny)
griglia = np.array([(x, y, *suolo(x, y)) for y in ys for x in xs])
me = bpy.data.meshes.new("terreno")
f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
me.from_pydata(griglia[:, :3].tolist(), [], f)
me.uv_layers.new(name="UVMap").data.foreach_set("uv", griglia[[a.vertex_index for a in me.loops], :2].astype(np.float32).ravel())
me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[griglia[:, 3], griglia[:, 4], griglia[:, 5], 1 - griglia[:, 6] * 0.99].astype(np.float32).ravel())
for p in me.polygons:
    p.use_smooth = True
me.materials.append(materiale("terreno"))
terreno = metti("terreno", me)
for i, p in enumerate(POZZE):  # l'acqua sta 2 cm sotto l'orlo e finisce dentro la riva
    a, b, ra, rb, _, seme = p
    livello = (0.05 if i == 2 else -0.035) - 0.006
    bm = bmesh.new()
    n = 40
    giri = [[bm.verts.new((a + math.cos(t) * ra * 1.30 * k, b + math.sin(t) * rb * 1.30 * k, livello)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for k in (0.5, 1.0)]
    bm.faces.new(giri[0])
    for j in range(n):
        bm.faces.new((giri[0][j], giri[1][j], giri[1][(j + 1) % n], giri[0][(j + 1) % n]))
    me = bpy.data.meshes.new(f"pozza_{i}"); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        uv.data[l.index].uv = me.vertices[l.vertex_index].co.xy
    me.materials.append(materiale("pozza"))
    metti(f"pozza_{i}", me)

# ------------------------------------------------------------------ dove si appoggiano le cose
vert, tri, chi = [], [], []
for o in [muro, terreno] + massi:
    o.data.calc_loop_triangles()
    base = len(vert)
    vert += [o.matrix_world @ v.co for v in o.data.vertices]
    tri += [[i + base for i in t.vertices] for t in o.data.loop_triangles]
    chi += [o.name] * len(o.data.loop_triangles)
BVH = BVHTree.FromPolygons(vert, tri)


BAGNATA = [1.0]  # 1 = appena uscita dall'acqua, 0 = asciugata dal sole; vale per le fronde posate da qui in poi


class Foglie:
    """Raccoglie strisce di fronde con le loro coordinate sul foglio."""

    def __init__(self):
        self.v, self.f, self.uv, self.c, self.n = [], [], [], [], []

    def striscia(self, assi, larga, box, fase, tono, colonne=2, cresta=0.12, storta=0.0, riccio=0.0):
        """assi: elenco di (punto, normale, lato, t)."""
        base = len(self.v)
        for p, n, l, t in assi:
            for k in range(colonne + 1):
                s = k / colonne * 2 - 1
                w = larga * 0.5 * s
                a = storta * math.sin(t * 5 + fase * 6.28)
                lato = l * math.cos(a) + n * math.sin(a)
                self.v.append(p + lato * w + n * larga * (cresta * (1 - s * s) + riccio * s * math.sin(t * 11 + fase * 6.28 + s * 1.3)))
                self.n.append((n + lato * s * 0.35 + l.cross(n) * riccio * 2.2 * s * math.cos(t * 11 + fase * 6.28 + s * 1.3)).normalized())
                self.c.append((tono, t, fase, BAGNATA[0]))
                self.uv.append(((box[0] + (box[2] - box[0]) * k / colonne) / 4096, 1 - (box[1] + (box[3] - box[1]) * t) / 2048))
        for j in range(len(assi) - 1):
            for k in range(colonne):
                a = base + j * (colonne + 1) + k
                self.f.append((a, a + 1, a + colonne + 2, a + colonne + 1))

    def maglia(self, nome, mat):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        uv = np.array(self.uv, np.float32)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[[l.vertex_index for l in me.loops]].ravel())
        me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(self.c, np.float32).ravel())
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(materiale(mat))
        me.normals_split_custom_set_from_vertices([tuple(n) for n in self.n])
        return metti(nome, me)


GIU = Vector((0, 0, -1))


def cade(p, n, verso, lungo, passi, strato, rigida=0.35, vaga=0.10):
    """La fronda parte da p, va verso `verso`, poi il peso la tira giù e la pietra la ferma."""
    p, n, d = Vector(p), Vector(n), Vector(verso).normalized()
    ds = lungo / passi
    assi = []
    for i in range(passi + 1):
        t = i / passi
        lato = d.cross(n)
        lato = lato.normalized() if lato.length > 1e-4 else Vector((1, 0, 0))
        assi.append([p.copy(), n.copy(), lato, t])
        if i == passi:
            break
        g = 1 - rigida * (1 - t)
        d = (d * (1 - g * 0.55) + GIU * g * 0.55 + Vector(caso.normal(0, vaga, 3))).normalized()
        q = p + d * ds
        stacco = 0.004 + 0.011 * strato * (0.35 + 0.65 * math.sin(math.pi * min(t * 1.2 + 0.1, 1)))
        for _ in range(2):
            a, m, _, dist = BVH.find_nearest(q)
            fuori = (q - a).dot(m)
            if fuori < stacco:
                q = q + m * (stacco - fuori)
        if dist < 0.25:
            n = (n * 0.45 + m * 0.55).normalized()
        d = (q - p).normalized() if (q - p).length > 1e-5 else d
        p = q
    return assi


FUCO = [((i % 4) * 640 + 5, (i // 4) * 1024, (i % 4) * 640 + 635, (i // 4) * 1024 + 1020) for i in range(8)]
ULVA = [(2566 + (i % 2) * 384, (i // 2) * 1024, 2942 + (i % 2) * 384, (i // 2) * 1024 + 1020) for i in range(4)]
ROSSA = [(3338, i * 682 + 2, 4092, i * 682 + 678) for i in range(3)]
CELLA = 3.0  # le alghe stanno in pezzi larghi 3 m: ognuno cambia livello alla sua distanza
LIVELLI = [{} for _ in range(3)]
conta = {"fuco": 0, "ulva": 0, "rossa": 0}


def posa(assi, larga, box, fase, tono, tieni, cresta=0.12, storta=0.0, colonne=2, riccio=0.0):
    """Livello 0 intero; il livello 1 dimezza i tratti; il 2 tiene metà delle fronde, più larghe."""
    posto = int((assi[0][0].x - X0) // CELLA)
    dove = [l.setdefault(posto, Foglie()) for l in LIVELLI]
    dove[0].striscia(assi, larga, box, fase, tono, colonne, cresta, storta, riccio)
    dove[1].striscia(assi[::2] if len(assi) % 2 else assi[::2] + assi[-1:], larga, box, fase, tono, 1, cresta, storta, 0)
    if tieni:
        dove[2].striscia([assi[0], assi[len(assi) // 2], assi[-1]], larga * 1.35, box, fase, tono, 1, cresta, 0)


def ciuffo_fuco(p, n, quante, raggio, lungo, apri=0.7):
    p, n = Vector(p), Vector(n).normalized()
    giu = (GIU - n * GIU.dot(n))
    giu = giu.normalized() if giu.length > 0.2 else Vector((caso.normal(), caso.normal(), 0)).normalized()
    lato = giu.cross(n).normalized()
    for i in range(max(int(quante * 0.95), 4)):  # dallo stesso attacco si aprono da ogni parte, anche in su, poi ricadono
        q = p + lato * caso.normal(0, raggio * 1.1) + giu * caso.normal(0, raggio * 0.6)
        a, m, _, _ = BVH.find_nearest(q + n * 0.02)
        verso = giu * caso.uniform(-0.45, 0.8) + lato * caso.normal(0, apri * 1.5) + m * caso.uniform(0.35, 0.9)
        l = lungo * (0.34 + 1.05 * caso.random() ** 1.3)  # corte e lunghe nello stesso ciuffo: niente orlo pari
        assi = cade(a + m * 0.003, m, verso, l, 9, i / quante * 3.0 + caso.uniform(0, 0.8))
        posa(assi, l * caso.uniform(0.52, 0.66), FUCO[int(caso.integers(8))], caso.random(), caso.uniform(0.65, 1.25), i % 3 != 2, 0.10, 0.25, 3, 0.05)
        conta["fuco"] += 1


# 1. sul muro: una frangia continua ma disuguale sotto i balani, più rada attorno allo scolo
x = X0 + 0.1
while x < X1 - 0.1:
    folto = 0.45 + 1.3 * rumore(x, 0, 1.3, 5)
    if abs(x - sx) > 0.42 and folto > 0.30:
        z = linea(0) - 0.03 - 0.16 * caso.random() ** 1.5
        a, m, _, _ = BVH.find_nearest(Vector((x, -0.3, z)))
        ciuffo_fuco(a, m, int(6 + 8 * min(folto, 1.2)), 0.07, caso.uniform(0.26, 0.86), 0.55)
    if caso.random() < 0.40 and folto > 0.0:
        z = caso.uniform(0.20, 0.62)
        a, m, _, _ = BVH.find_nearest(Vector((x + 0.05, -0.3, z)))
        if abs(x - sx) > 0.3:
            ciuffo_fuco(a, m, 5, 0.07, caso.uniform(0.25, 0.4), 0.6)
    x += caso.uniform(0.10, 0.24)
# 2. sui massi: ciuffi grossi appesi sotto la linea, con pietra nuda in mezzo
for o in massi:
    me = o.data
    aree = np.array([p.area for p in me.polygons]); c_ = np.array([p.center for p in me.polygons]); n_ = np.array([p.normal for p in me.polygons])
    alto = np.array([linea(y) for y in c_[:, 1]])
    terra = np.array([suolo(a, b)[0] for a, b in c_[:, :2]]) if len(c_) < 1 else np.zeros(len(c_))
    buone = (c_[:, 2] > np.maximum(alto * 0.45, 0.10)) & (c_[:, 2] < alto - 0.02) & (n_[:, 2] < 0.93) & (n_[:, 2] > -0.35)
    if not buone.any():
        continue
    buone &= np.array([rumore(a + b, d, 1.5, 47) > -0.12 for a, b, d in c_])  # tratti di pietra nuda
    quanti = max(4, int(aree[buone].sum() * 13))
    presi = []
    for i in caso.choice(len(aree), 600, p=aree * buone / (aree * buone).sum()):
        if len(presi) >= quanti:
            break
        if all((c_[i] - p) @ (c_[i] - p) > 0.21 ** 2 for p in presi):
            presi.append(c_[i])
            BAGNATA[0] = caso.uniform(0.1, 0.5) if c_[i][2] > linea(c_[i][1]) - 0.12 and caso.random() < 0.45 else caso.uniform(0.85, 1.0)  # solo i ciuffi in cima asciugano
            ciuffo_fuco(c_[i], n_[i], int(caso.integers(11, 19)), 0.075, caso.uniform(0.24, 0.80) * (1.0 if me.polygons and len(me.polygons) > 6000 else 0.7))
BAGNATA[0] = 1.0
# 3. qualche fronda spiaggiata sul banco basso
for _ in range(170):
    x, y = caso.uniform(12.2, 17.2), caso.uniform(-6.2, -1.7)
    h, dentro, *_ = suolo(x, y)
    if dentro > 0.8 and all(in_pozza(x, y, p) < -0.1 for p in POZZE) and rumore(x, y, 0.8, 7) > -0.15:
        for _ in range(int(caso.integers(5, 10))):
            q = Vector((x + caso.normal(0, 0.05), y + caso.normal(0, 0.05), h + 0.004)); a = caso.normal(-1.1, 0.55)
            assi = cade(q, (0, 0, 1), (math.cos(a), math.sin(a), 0.12), (lun := caso.uniform(0.24, 0.40)), 8, caso.uniform(0, 2), 0.8)
            posa(assi, lun * 0.58, FUCO[int(caso.integers(8))], caso.random(), caso.uniform(0.7, 1.15), caso.random() < 0.6, 0.10, 0.25, 3, 0.05)
            conta["fuco"] += 1
# fronde stese sulla sabbia dove il mare le ha lasciate, ai piedi di muro e massi
for _ in range(900):
    x, y = caso.uniform(X0 + 0.3, X1 - 0.3), -caso.uniform(0.25, 4.6)
    h, dentro, *_ = suolo(x, y)
    d = min(vicino_masso.query((x, y))[0], -y)
    if dentro > 0.4 or not 0.08 < d < 0.75 or rumore(x, y, 0.9, 61) < 0.16 or dalla_linea(x, y, RIGAGNOLO) < 0.3 or any(in_pozza(x, y, p) > -0.35 for p in POZZE):
        continue
    verso = caso.normal(-1.3, 0.8)
    for _ in range(int(caso.integers(2, 6))):
        a = verso + caso.normal(0, 0.45)
        lun = caso.uniform(0.22, 0.46)
        q = Vector((x + caso.normal(0, 0.06), y + caso.normal(0, 0.06), h + 0.004))
        posa(cade(q, (0, 0, 1), (math.cos(a), math.sin(a), 0.03), lun, 8, caso.uniform(0, 0.7), 0.9), lun * 0.55, FUCO[int(caso.integers(8))], caso.random(), caso.uniform(0.7, 1.2), caso.random() < 0.6, 0.08, 0.25, 3, 0.05)
        conta["fuco"] += 1
# 4. ulva: solo dove scorre l'acqua dolce dello scolo, appesa sotto la bocca e distesa lungo il rigagnolo
for i in range(40):
    x, z = sx + caso.normal(0, 0.13), caso.uniform(0.16, 0.80)
    a, m, _, _ = BVH.find_nearest(Vector((x, -0.3, z)))
    l = caso.uniform(0.16, 0.32)
    posa(cade(a, m, (caso.normal(0, 0.12), -0.15, -1), l, 9, i / 46 * 1.8, 0.1, 0.05), l * 0.44, ULVA[int(caso.integers(4))], caso.random(), caso.uniform(0.7, 1.1), i % 3 != 2, 0.06, 0.15, 4, 0.06)
    conta["ulva"] += 1
lung = [math.dist(a, b) for a, b in zip(RIGAGNOLO[:-1], RIGAGNOLO[1:])]
for i in range(330):
    t = caso.random() ** 1.5 * sum(lung) * 0.92
    k = 0
    while t > lung[k]:
        t -= lung[k]; k += 1
    a, b = np.array(RIGAGNOLO[k]), np.array(RIGAGNOLO[k + 1])
    d = (b - a) / lung[k]
    q = a + d * t + np.array([-d[1], d[0]]) * caso.normal(0, 0.07 + 0.05 * (k == 0))
    h = suolo(*q)[0]
    ang = math.atan2(d[1], d[0]) + caso.normal(0, 0.15)  # la corrente le pettina
    l = caso.uniform(0.20, 0.44)
    posa(cade((*q, h + 0.003), (0, 0, 1), (math.cos(ang), math.sin(ang), 0.05), l, 8, caso.uniform(-0.30, 0.0), 0.95, 0.03), l * caso.uniform(0.20, 0.32),
         ULVA[int(caso.integers(4))], caso.random(), caso.uniform(0.65, 1.2), i % 3 != 2, 0.02, 0.05, 4, 0.035)
    conta["ulva"] += 1
# 5. alga rossa: orla le pozze, metà nell'acqua
for k, p in enumerate(POZZE):
    a, b, ra, rb, _, seme = p
    giro = caso.uniform(0, 0.2)
    while giro < 6.28:  # cespuglietti veri: tante lamine da un piede solo, aperte a raggiera
        if rumore(giro * 0.7, k * 5, 1.6, 15) > 0.02:
            r = next((r for r in np.arange(1.35, 0.4, -0.02) if in_pozza(a + math.cos(giro) * ra * r, b + math.sin(giro) * rb * r, p) > 0.03), 0.9) * caso.uniform(0.88, 1.02)
            cx, cy = a + math.cos(giro) * ra * r, b + math.sin(giro) * rb * r
            grande = caso.uniform(0.7, 1.35) * (0.8 if k else 1.0)
            for j in range(int(13 * grande)):
                ang, su = j * 2.4 + caso.normal(0, 0.7), caso.uniform(0.05, 1.8)
                x, y = cx + math.cos(ang) * 0.022, cy + math.sin(ang) * 0.022
                verso = Vector((math.cos(ang), math.sin(ang), su)).normalized()
                l = caso.uniform(0.060, 0.160) * grande
                lato = Vector((-math.sin(ang), math.cos(ang), 0)); lato.rotate(Matrix.Rotation(caso.normal(0, 0.5), 3, verso))
                n = lato.cross(verso).normalized()
                n = n if n.z > 0 else -n
                assi, q, d = [], Vector((x, y, suolo(x, y)[0] - 0.006)), verso.copy()
                for i in range(5):
                    assi.append([q.copy(), n.copy(), lato, i / 4])
                    d = (d + GIU * 0.20 + n * caso.normal(0, 0.24) + lato * caso.normal(0, 0.16)).normalized(); q = q + d * l / 4
                    q.z = max(q.z, suolo(q.x, q.y)[0] + 0.004)
                posa(assi, l * 1.05, ROSSA[int(caso.integers(3))], caso.random(), caso.uniform(0.55, 1.25), caso.random() < 0.6, 0.18, 0.2, 3, 0.09)
                conta["rossa"] += 1
        giro += caso.uniform(0.07, 0.15) / ((ra + rb) / 2)
for i, l in enumerate(LIVELLI):
    for posto, foglie in l.items():
        if foglie.f:
            foglie.maglia(f"alghe_l{i}_{posto}", "alghe")

# ------------------------------------------------------------------ patelle e ciottoli
gusci = [pv.Cantiere(9), pv.Cantiere(9)]
v, f, cc, vb, fb = [], [], [], 0, []
pp = []


def patella(p, n, r):
    n = Vector(n); a = n.orthogonal().normalized(); a.rotate(Matrix.Rotation(caso.uniform(0, 6.28), 3, n)); b = n.cross(a)
    base, tinta, m = len(v), np.array([0.17, 0.150, 0.115]) * caso.uniform(0.7, 1.25), 26
    f1 = caso.uniform(0, 6.28)
    for k, (rr, h) in enumerate(((1.0, 0.0), (0.72, 0.32), (0.36, 0.56))):
        for j in range(m):
            t = (j + 0.3 * math.sin(j * 5.1)) / m * 6.283
            costa = 1 + (0.035 if j % 2 else -0.03) * (1 - k * 0.3) + 0.05 * math.sin(2 * t + f1)
            v.append(Vector(p) + (a * math.cos(t) * 0.88 + b * math.sin(t)) * r * rr * costa + n * (r * h - 0.002) + a * r * 0.10 * k)
            cc.append(np.clip(tinta * (1.12 if j % 2 else 0.80) * (0.8 + 0.18 * k), 0, 1))
    v.append(Vector(p) + n * r * 0.66 + a * r * 0.24); cc.append(np.clip(tinta * 1.5, 0, 1))
    for k in range(2):
        for j in range(m):
            f.append((base + k * m + j, base + k * m + (j + 1) % m, base + (k + 1) * m + (j + 1) % m, base + (k + 1) * m + j))
    for j in range(m):
        f.append((base + 2 * m + j, base + 2 * m + (j + 1) % m, base + 3 * m))


n_pat = 0
for _ in range(5000):
    if n_pat >= 170:
        break
    if caso.random() < 0.55:
        x, y0 = caso.uniform(X0 + 0.2, X1 - 0.2), 0.0
        a, m, i, _ = BVH.find_nearest(Vector((x, -0.4, linea(0) + caso.normal(0.03, 0.07))))
    else:
        o = massi[int(caso.integers(len(massi)))]
        q = o.data.vertices[int(caso.integers(len(o.data.vertices)))].co
        a, m, i, _ = BVH.find_nearest(q)
        if abs(a.z - linea(a.y) - 0.02) > 0.09:
            continue
    if chi[i] == "terreno" or rumore(a.x + a.y, a.z, 1.7, 25) < 0.02 or abs(a.x - sx) < 0.35:
        continue
    patella(a, m, 0.012 + 0.016 * caso.random() ** 1.4)
    n_pat += 1


def conchiglia(p, n, r, cozza):
    """Mezza valva posata sulla sabbia: cardio chiaro a ventaglio di coste, oppure cozza blu nera, liscia e allungata."""
    n = Vector(n); a = n.orthogonal().normalized(); a.rotate(Matrix.Rotation(caso.uniform(0, 6.28), 3, n)); b = n.cross(a)
    base, m, giri = len(v), 26, 5
    tinta = np.array([0.030, 0.034, 0.055] if cozza else [(0.46, 0.38, 0.28), (0.50, 0.46, 0.40), (0.40, 0.27, 0.18)][int(caso.integers(3))]) * caso.uniform(0.7, 1.15)
    for i in range(giri + 1):
        q = i / giri
        for j in range(m):
            t = -1.25 + 2.5 * j / (m - 1)  # apertura del ventaglio dal becco
            orlo = (math.cos(t * 0.95) ** 0.45) * (1.0 if cozza else 1.0 + (0.03 if j % 2 else -0.03) * q)
            largo = 0.62 if cozza else 1.12
            x_, y_ = math.cos(t) * orlo * q * 2 - 1, math.sin(t) * orlo * q * largo
            z_ = (0.42 if cozza else 0.55) * math.sqrt(max(1 - q ** 2.4, 0)) * min(q * 2.6, 1) * math.cos(t * 0.8) + (0 if cozza else 0.02 * (j % 2) * q)
            v.append(Vector(p) + (a * x_ + b * y_ + n * z_) * r - n * 0.001)
            anelli = 0.82 + 0.18 * math.sin(q * 26 + r * 900)
            cc.append(np.clip(tinta * anelli * (1 if cozza else (1.10 if j % 2 else 0.82)), 0, 1))
    for i in range(giri):
        for j in range(m - 1):
            f.append((base + i * m + j, base + (i + 1) * m + j, base + (i + 1) * m + j + 1, base + i * m + j + 1))


n_con = 0
while n_con < 120:  # si raccolgono dove l'acqua le lascia: ai piedi delle pietre e sull'orlo delle pozze
    x, y = caso.uniform(X0 + 0.2, X1 - 0.2), -caso.uniform(0.15, 6.5)
    h, dentro, *_ = suolo(x, y)
    vicino = max(math.exp(-vicino_masso.query((x, y))[0] / 0.25), math.exp(y / 0.3), 0.8 * max(sfuma(in_pozza(x, y, p), -0.7, -0.1) * (in_pozza(x, y, p) < 0) for p in POZZE))
    if dentro > 0.3 or caso.random() > 0.04 + 0.8 * vicino * sfuma(rumore(x, y, 1.6, 121), -0.1, 0.4):
        continue
    n_ = Vector((suolo(x - 0.02, y)[0] - suolo(x + 0.02, y)[0], suolo(x, y - 0.02)[0] - suolo(x, y + 0.02)[0], 0.04)).normalized()
    conchiglia((x, y, h), (n_ + Vector((caso.normal(0, 0.12), caso.normal(0, 0.12), 0))).normalized(), caso.uniform(0.009, 0.019) * (1.25 if n_con % 3 == 0 else 1), n_con % 3 == 0)
    n_con += 1
me = bpy.data.meshes.new("patelle"); me.from_pydata([tuple(q) for q in v], [], f)
me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.array(cc), np.ones(len(cc))].astype(np.float32).ravel())
for p in me.polygons:
    p.use_smooth = True
me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([(v[l.vertex_index].x * 3, (v[l.vertex_index].z + v[l.vertex_index].y) * 3) for l in me.loops], np.float32).ravel())
me.materials.append(materiale("patella"))
metti("patelle", me)


def riduci(me, facce):
    o = metti("t", me.copy()); d = o.modifiers.new("d", "DECIMATE"); d.ratio = facce / len(me.polygons)
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    return m2


presi = []
for m in ("b", "c"):  # ciottoli: le stesse scansioni, piccole e arrotondate, raccolte ai piedi di muro e massi
    grezzo = riduci(FORME[m], 84)
    q0 = np.array([a.co for a in grezzo.vertices]); q0 -= (q0.max(0) + q0.min(0)) / 2; q0 /= np.abs(q0).max()
    fuori = q0 / np.linalg.norm(q0, axis=1)[:, None]
    q0 = q0 * 0.45 + fuori * np.array([1.0, 0.78, 0.52]) * 0.55 * 0.9
    ff = np.array([list(p.vertices) + [p.vertices[-1]] * (4 - len(p.vertices)) for p in grezzo.polygons])[:, :3]
    uvl = np.array([[u.uv[:] for u in (grezzo.uv_layers[0].data[k] for k in p.loop_indices)][:3] for p in grezzo.polygons])
    vv, fff, uu, col = [], [], [], []
    fatti = 0
    for _ in range(60000):
        if fatti >= 620:
            break
        x, y = caso.uniform(X0 + 0.1, X1 - 0.1), -0.10 - abs(caso.normal(0, 1.7))
        if y < -5.5:
            continue
        d = min(vicino_masso.query((x, y))[0], abs(y) * 0.8)
        h, dentro, *_ = suolo(x, y)
        if caso.random() > 0.95 * math.exp(-(d / 0.20)) * (0.35 + 0.9 * max(rumore(x, y, 1.1, 35) + 0.35, 0)) + 0.02 or any(-0.12 < in_pozza(x, y, p) for p in POZZE) or dalla_linea(x, y, RIGAGNOLO) < 0.18:
            if not any(in_pozza(x, y, p) > 0.3 for p in POZZE) or caso.random() > 0.5:
                continue
        g = 0.012 + 0.055 * caso.random() ** 2.6
        if any(math.hypot(x - q[0], y - q[1]) < (g + q[2]) * 0.95 for q in presi):  # niente ciottoli uno dentro l'altro
            continue
        presi.append((x, y, g))
        a, b, c1 = caso.uniform(0, 6.28), caso.normal(0, 0.25), g * caso.uniform(0.85, 1.2)
        R = np.array(Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(b, 3, "X"))
        fff.append(ff + sum(len(k) for k in vv))
        vv.append((q0 * np.array([c1, g, g])) @ R.T + (x, y, h + g * 0.22)); uu.append(uvl)
        t = np.array([(0.8, 0.8, 0.82), (1.1, 1.02, 0.92), (0.62, 0.62, 0.66), (1.25, 1.22, 1.15), (1.1, 0.86, 0.76)][int(caso.integers(5))]) * caso.uniform(0.8, 1.15)
        col.append(np.tile(t / 1.5, (len(q0), 1)))
        fatti += 1
    vv, fff, uu, col = map(np.concatenate, (vv, fff, uu, col))
    me = bpy.data.meshes.new("ciottoli_" + m); me.from_pydata(vv.tolist(), [], fff.tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uu.astype(np.float32).ravel())
    me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.clip(col, 0, 1), np.ones(len(col))].astype(np.float32).ravel())
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(materiale("ciottolo_" + m))
    metti("ciottoli_" + m, me)

# ------------------------------------------------------------------ il filo d'acqua dello scolo
bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
file_ = []
for j in range(19):
    t = j / 18
    y, z = -0.345 - 0.115 * math.sqrt(t), 0.905 + (0.0 - 0.905) * t ** 1.0 - 0.02
    w = 0.075 * (1 - 0.45 * t ** 0.6)
    file_.append([bm.verts.new((sx + s * w, y - 0.022 * (1 - s * s), z + 0.012 * (1 - abs(s)) * (1 - t))) for s in np.linspace(-1, 1, 7)])
for j in range(18):
    for k in range(6):
        g = bm.faces.new((file_[j][k], file_[j][k + 1], file_[j + 1][k + 1], file_[j + 1][k]))
        for l, (a, b) in zip(g.loops, ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k))):
            l[uv].uv = (b / 6, 1 - a / 18)
me = bpy.data.meshes.new("filo"); bm.to_mesh(me); bm.free(); me.materials.append(materiale("filo_acqua"))
metti("filo_acqua", me)

for o in S.objects:
    o.data.calc_loop_triangles()
print({o.name: len(o.data.loop_triangles) for o in S.objects}, conta, n_pat, "patelle", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(USCITA).with_suffix(".blend")))
bpy.ops.export_scene.gltf(filepath=USCITA, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
sys.path.insert(0, str(QUI))
import banco_sfumato  # noqa: E402

banco_sfumato.main(USCITA)  # la roccia si insabbia prima di arrivare alla spiaggia

# ------------------------------------------------------------------ piante nelle fughe del muro, sopra la fascia nera
xs, zs = np.arange(X0 + 0.15, X1 - 0.15, 0.02), np.arange(1.20, Z - 0.42, 0.015)
fondo_muro = np.array([[(BVH.ray_cast(Vector((x, -1.5, z)), Vector((0, 1, 0)))[0] or Vector((0, -9, 0))).y for x in xs] for z in zs])
vicini = np.array([[np.median(fondo_muro[max(j - 8, 0):j + 9, max(i - 8, 0):i + 9]) for i in range(len(xs))] for j in range(len(zs))])
fuga = [(j, i) for j, i in zip(*np.where(fondo_muro - vicini > 0.014))]
piantate = []


fondi = np.array([float((fondo_muro - vicini)[j, i]) for j, i in fuga])


def pianta_qui(specie, gruppi, distanza):
    """`gruppi`: (x, z, quante, largo). La terra sta nelle fughe piu' fonde: li' si cresce fitti, altrove il muro resta nudo."""
    for gx, gz, quante, largo in gruppi:
        d2 = np.array([((xs[i] - gx) / largo) ** 2 + ((zs[j] - gz) / (largo * 0.8)) ** 2 for j, i in fuga])
        peso = np.exp(-d2) * np.clip(fondi, 0, 0.05) ** 1.5 * np.array([zs[j] > 1.24 and not (abs(xs[i] - sx) < 0.3 and zs[j] < sz + 0.4) for j, i in fuga])
        fatte = 0
        for q in caso.choice(len(fuga), 500, p=peso / peso.sum()):
            if fatte >= quante:
                break
            j, i = fuga[q]
            x_, z_ = xs[i], zs[j]
            if any(math.hypot(x_ - p[1], z_ - p[2]) < distanza * (1 if p[0].split("_")[0] == specie else 0.7) for p in piantate):
                continue
            piana = all(fondo_muro[j, w] - vicini[j, w] > 0.008 for w in (max(i - 5, 0), min(i + 5, len(xs) - 1)))
            forma = "bac"[min(fatte, 2)] if caso.random() < 0.6 else "abc"[int(caso.integers(3))]  # la piu' vecchia e grande in mezzo, le giovani attorno
            if specie == "muschio" and not piana:  # le file lunghe solo nelle fughe orizzontali
                forma = "c"
            piantate.append((f"{specie}_{forma}", x_, z_, float(min(fondo_muro[j, i], vicini[j, i] + 0.012)), caso.uniform(0.75, 1.2), caso.normal(0, 0.30)))
            fatte += 1


# l'acqua dello scolo tiene umida la pietra attorno: felci, muschio e finocchio stanno li'; l'armeria vuole sole e terra asciutta
pianta_qui("felce", ((sx - 0.75, 1.42, 4, 0.40), (sx + 0.85, 1.40, 2, 0.25)), 0.17)
pianta_qui("finocchio", ((sx + 2.0, 2.0, 4, 0.55), (sx - 4.6, 1.85, 2, 0.30)), 0.24)
pianta_qui("armeria", ((sx + 2.7, 2.55, 6, 0.55), (sx - 1.9, 2.30, 3, 0.30), (sx + 7.2, 2.75, 2, 0.30)), 0.20)
pianta_qui("muschio", ((sx, 1.75, 13, 0.95), (sx + 2.4, 2.3, 6, 0.70), (sx - 2.2, 2.75, 5, 0.60)), 0.16)
giri = []
for nome, x_, z_, y_, scala, gira in piantate:  # da Blender (z in alto) a Godot (y in alto)
    co, se = math.cos(gira) * scala, math.sin(gira) * scala
    giri.append(f"Transform3D({co:.4f}, 0, {se:.4f}, 0, {scala:.4f}, 0, {-se:.4f}, 0, {co:.4f}, {x_:.3f}, {z_:.3f}, {-(y_ - 0.004):.3f})")
print("piante", [(p[0], round(p[1], 2), round(p[2], 2)) for p in piantate], flush=True)
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                                 '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                                 'script = ExtResource("1_planting")\n'
                                 "kinds = PackedStringArray(" + ", ".join(f'"{p[0]}"' for p in piantate) + ")\n"
                                 "places = Array[Transform3D]([" + ", ".join(giri) + "])\n")
