"""La roccia della secca: il banco dove e' arenata la nave, gli scogli intorno, pozze, alghe e sassi.

    python3 secca_rupe.py CARTELLA_GLB

Scrive secca_terra.glb. Forma e colori dalle due tavole approvate il 28/12/2026 (secca e dettaglio secca).

Il banco e' un'unica roccia a strati inclinati, spianata dal mare: da terra si vedono le testate degli strati, file di gradini bassi
con una faccia ripida e una dolce, tagliate da fratture. Verso il mare si rompe a cenge e scende sott'acqua. Nei punti bassi resta
l'acqua della marea. E' il terreno vero, non solo il disegno: i piedi seguono la roccia. Resta quasi piano sotto la nave e dove si passa.
Gli scogli sono gli stessi strati, piu' duri e piu' ritti. Seguono l'ingombro grigio, che resta a fermare Wren.
"""
import json
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
from scipy.spatial import ConvexHull
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import unary_union

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import orti  # noqa: E402
import rupe_strati as st  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402
from zone import SCOGLIO  # noqa: E402

RADICE = QUI.parents[3]
DATI = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
PIANO, MARE = 0.5, -0.3
BANCO = Polygon(SCOGLIO)
PONTILETTO = (-27.5, -24.0, -7.3, -4.7)
BANCHINA_DI_ROCCIA, LAME = "roccia_secca", "roccia_lame"  # il banco spianato dal mare e gli scogli a strati ritti
# Gli strati pendono verso il mare aperto: `GIU` e' la discesa sul piano, RITTI quanto stanno in piedi negli scogli (gradi).
GIU = np.array([0.42, 0.90]) / math.hypot(0.42, 0.90)
LUNGO = np.array([-GIU[1], GIU[0]])
RITTI = 56
# centro, mezzi assi, quanto e' fonda; lontane dalla nave e dai percorsi (lo controlla `posti_liberi`)
POZZE = ((-52.9, 12.2, 1.1, 1.5, 0.30), (-52.6, 25.6, 1.0, 1.3, 0.34), (-46.2, 1.8, 1.5, 1.0, 0.28), (-36.6, -8.6, 1.8, 1.1, 0.34), (-30.6, 12.6, 0.9, 1.3, 0.24), (-40.0, 36.0, 1.3, 0.9, 0.24))
caso = np.random.default_rng(118)


def ingombro(p):
    if "scatola" in p:
        x0, y0, z0, x1, y1, z1 = p["scatola"]
        return np.array([(x, -z, y) for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)])
    return cengia.blender(np.array(p["vertici"]).reshape(-1, 3))


def leggi_pianta():
    """Dove posa la nave, i percorsi, gli scogli grigi."""
    nave, scogli = [], []
    for p in DATI["pezzi"]:
        v = ingombro(p)
        c = v.mean(0)
        if "scoglio" in p["nome"]:
            scogli.append((p["nome"], v))
        elif -60 < c[0] < -27.9 and -14 < c[1] < 40.9 and p["nome"] != "Secca" and v[:, 2].min() < 1.0:
            nave.append(MultiPoint(v[v[:, 2] < v[:, 2].min() + 1.2][:, :2]).convex_hull)
    vie = []
    for p in DATI["percorsi"].values():
        q = [(a[0], -a[2]) for a in p["punti"] if a[1] < 0.6 or a[1] == 23.0 and a[0] < -48]
        q = [a for a in q if -57 < a[0] < -24 and -12 < a[1] < 42]
        if len(q) > 1:
            vie.append(LineString(q))
    return unary_union(nave), unary_union(vie), scogli


NAVE, VIE, SCOGLI = leggi_pianta()
LUOGHI = MultiPoint([(q["punto"][0], -q["punto"][2]) for q in DATI["luoghi"].values()])  # qui Wren compare: roccia spianata


def in_pozza(x, y, i):
    """1 al centro, 0 sull'orlo, negativo fuori."""
    a, b, ra, rb, _ = POZZE[i]
    ang = np.arctan2((y - b) / rb, (x - a) / ra)
    orlo = 1 + 0.17 * np.sin(2 * ang + i) + 0.11 * np.sin(3 * ang + 1.7 * i) + 0.06 * np.sin(7 * ang + i) + 0.14 * rumore(np.c_[x, y], 2.3, 60 + i)
    return 1 - np.hypot((x - a) / ra, (y - b) / rb) / orlo


def dente(k, ripida):
    """Da 0 a 1 in fretta, poi giu' piano: la testata di uno strato e il suo dorso."""
    d = k - np.floor(k)
    return sfuma(d, 0, ripida) - d


def dal_bordo(x, y):
    """Metri dentro il banco (negativi in mare), con il filo rotto in punte e insenature."""
    p = points(x, y)
    d = np.where(contains_xy(BANCO, x, y), 1, -1) * distance(BANCO.exterior, p)
    q = np.c_[x, y]
    u, v = q @ GIU, q @ LUNGO
    rotto = 0.85 * frattale(np.c_[u, v * 0.55], 0.30, 11, 3) + 0.45 * (st._sorte(np.floor(v / 1.7 + 0.25 * u), np.floor(u / 2.6)) - 0.5) * (1 - sfuma(d, 0.4, 1.2))  # blocchi caduti: solo sul filo
    x0, x1, y0, y1 = PONTILETTO
    al_pontile = (x > x0 - 2) & (y > y0 - 1.5) & (y < y1 + 1.5)
    d = d + np.where(al_pontile, 0.3 * rotto, rotto)
    return np.where(y > 39.5, np.maximum(d, 0.6 * sfuma(y, 39.5, 40.5) * (x > -52.5) * 3), d)


def suolo(x, y):
    """Quota della roccia, fessure (0-1), quanto e' bagnata (0-1)."""
    q = np.c_[x, y]
    sp = points(x, y)
    piega = 0.55 * frattale(q, 0.16, 31, 3) + 0.16 * frattale(q, 0.8, 33, 2)
    u, v = q @ GIU + piega, q @ LUNGO + 0.5 * rumore(q, 0.22, 35)
    banco = np.floor(u / 1.9)
    # le fratture tagliano gli strati di traverso e li sfalsano
    storta = v + 0.14 * frattale(q, 1.1, 36, 3)
    blocco = np.floor(storta / (1.6 + 1.9 * st._sorte(banco, banco * 3)) + 7 * st._sorte(banco, banco * 5))
    u = u + 0.15 * (st._sorte(banco, blocco) - 0.5)
    grosso, medio, fine = dente(u / 1.9, 0.045), dente(u / 0.62 + 0.3 * rumore(q, 0.5, 37), 0.13), dente(u / 0.17 + 0.5 * rumore(q, 0.9, 39), 0.3)
    forza = 0.45 + 0.75 * sfuma(frattale(q, 0.13, 41, 3), -0.35, 0.45)
    salto = forza * (0.24 * grosso + 0.065 * medio) + 0.011 * fine + 0.05 * (st._sorte(banco * 7, blocco) - 0.5) * forza
    salto = salto + 0.10 * frattale(q, 0.22, 43, 4)
    crepa = np.exp(-((rumore(np.c_[u * 0.25, v], 0.55, 47) / 0.035) ** 2)) * sfuma(rumore(q, 0.25, 49), -0.2, 0.3)
    fessura = np.clip(np.exp(-(((u / 1.9 - np.floor(u / 1.9)) / 0.045) ** 2)) * forza + 0.5 * np.exp(-(((u / 0.62) % 1 / 0.09) ** 2)) * forza + crepa, 0, 1)
    d = dal_bordo(x, y)
    vicino_nave, vicino_via = distance(NAVE, sp), distance(VIE, sp)
    calmo = np.minimum(0.16 + 0.84 * sfuma(vicino_nave, 0.3, 2.6), 0.42 + 0.58 * sfuma(vicino_via, 0.5, 2.0))
    calmo = np.minimum(calmo, 0.12 + 0.88 * sfuma(40.6 - y, 0, 3))
    calmo = np.minimum(calmo, 0.10 + 0.90 * sfuma(distance(LUOGHI, sp), 0.9, 2.6))
    h = PIANO - 0.035 + (salto + 0.012) * calmo - 0.055 * crepa * calmo
    h = h + 0.16 * np.exp(-(((d - 2.6) / 1.5) ** 2)) * (rumore(q, 0.35, 51) + 0.1) * calmo  # dossi verso il mare
    # il bordo: tre o quattro cenge, poi la parete sott'acqua
    giu = np.interp(d + 0.5 * salto, [-5, -2.6, -1.5, -0.9, -0.35, 0.1, 0.7, 1.7], [-5.5, -3.6, -2.2, -1.1, -0.45, -0.16, -0.05, 0])
    cenge = np.round(giu / 0.27 + 0.9 * rumore(q, 0.5, 53)) * 0.27
    h = h + np.where(giu < -0.03, 0.45 * giu + 0.55 * np.minimum(cenge, 0), giu)
    bagnata = np.clip(0.18 + 0.6 * sfuma(0.44 - h, 0, 0.3) + 0.55 * sfuma(frattale(q, 0.28, 57, 4), 0.1, 0.6) * sfuma(0.50 - h, 0, 0.12), 0, 1)
    for i, (_, _, _, _, fonda) in enumerate(POZZE):
        t = in_pozza(x, y, i)
        orlo = sfuma(t, -0.6, -0.03)
        livello = PIANO - 0.10
        h = h * (1 - orlo) + (livello + 0.035 * sfuma(-t, 0.0, 0.3) + (h - livello) * 0.25 * (t < 0.05)) * orlo
        h = h - fonda * sfuma(t, -0.02, 0.5) * (0.85 + 0.5 * rumore(q, 1.9, 55))
        bagnata = np.maximum(bagnata, 0.95 * sfuma(t, -0.5, -0.05))
    x0, x1, y0, y1 = PONTILETTO
    sotto = (1 - sfuma(np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)), 0.0, 0.35))
    h = np.where(x > x0 + 0.05, h + sotto * np.minimum(0, PIANO - 0.20 - 2.2 * sfuma(x, -25.9, -24.9) - h), h)  # il tavolato passa sopra
    return h, fessura, bagnata


def dipingi(p, fessura, bagnata, chiaro=1.0):
    """Roccia grigia e bruna; sale chiaro sui dorsi asciutti, umido nelle testate, verde dove l'acqua ristagna."""
    q = np.c_[p[:, 0], p[:, 2], -p[:, 1]]
    tono = (0.80 + 0.26 * frattale(q, 0.20, 71, 4) + 0.05 * rumore(q, 2.2, 73)) * (1 - 0.50 * fessura) * (1 - 0.50 * bagnata) * chiaro
    caldo = np.clip(0.5 + 0.9 * frattale(q, 0.11, 75, 3), 0, 1)[:, None]
    c = np.array([0.90, 0.95, 1.0]) * (1 - caldo) + np.array([1.06, 0.95, 0.80]) * caldo
    c = c * tono[:, None]
    sale = sfuma(frattale(q, 0.55, 77, 4), 0.12, 0.55) * (1 - bagnata) * sfuma(p[:, 2], 0.40, 0.56) * 0.35
    c = c * (1 - sale[:, None]) + np.array([1.10, 1.09, 1.05]) * sale[:, None]
    verde = sfuma(frattale(q, 0.6, 79, 3) + 0.55 * bagnata, 0.35, 0.85) * (0.25 + 0.75 * fessura) * sfuma(p[:, 2], 0.9, 0.3) * 0.55
    return np.clip(c * (1 - verde[:, None]) + np.array([0.52, 0.58, 0.24]) * verde[:, None], 0, 1)


def vesti(me, colore):
    me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[colore, np.ones(len(colore))].astype(np.float32).ravel())


def posa_a_tratti(me, nome, passo, materia, spigolo=28.0):
    for pezzo in st.spezza(me, nome, passo, spigolo):
        pezzo.materials.append(bpy.data.materials.get(materia) or bpy.data.materials.new(materia))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(pezzo.name, pezzo))
    print(nome, len(me.polygons), flush=True)


def banco(passo=0.07, quanti=165000):
    X, Y = np.meshgrid(np.arange(-60, -22.5, passo), np.arange(-16, 44.2, passo), indexing="ij")
    x, y = X.ravel(), Y.ravel()
    h, _, _ = suolo(x, y)
    n, m = X.shape
    i, j = (k.ravel() for k in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1)
    f = f[(h[f].max(1) > -2.6) & ~((y[f].min(1) > 41.4) & (x[f].min(1) > -47.9))]
    usati, g = np.unique(f, return_inverse=True)
    me = bpy.data.meshes.new("banco")
    me.vertices.add(len(usati))
    me.vertices.foreach_set("co", np.c_[x, y, h][usati].astype(np.float32).ravel())
    g = g.reshape(-1, 4)
    me.loops.add(g.size)
    me.loops.foreach_set("vertex_index", g.ravel().astype(np.int32))
    me.polygons.add(len(g))
    me.polygons.foreach_set("loop_start", np.arange(0, g.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me = st.riduci(me, quanti)
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    _, fessura, bagnata = suolo(v[:, 0], v[:, 1])
    vesti(me, dipingi(v, fessura, bagnata))
    posa_a_tratti(me, "secca_banco", 12.0, BANCHINA_DI_ROCCIA)


# ---------------------------------------------------------------- gli scogli

def lastra(bm, base, centro, a0, a1, b0, b1, s0, s1, g):
    """Uno strato: lungo la salita `a`, lungo la riga `b`, grosso da s0 a s1; la cima spezzata di sbieco."""
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    for v in b.verts:
        q = np.array([a0, b0, s0]) + (np.array(v.co) + 0.5) * (a1 - a0, b1 - b0, s1 - s0)
        v.co = centro + q @ base
    for _ in range(3):
        verso = Vector(np.array([1.0, g.uniform(-1.0, 1.0), g.uniform(-0.5, 0.5)]) @ base).normalized()
        angolo = Vector(centro + np.array([a1, g.choice((b0, b1)), g.choice((s0, s1))]) @ base)
        taglio = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=angolo - verso * g.uniform(0.10, 0.38) * min(b1 - b0, 1.8), plane_no=verso, clear_outer=True)
        bmesh.ops.contextual_create(b, geom=[e for e in taglio["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    me = bpy.data.meshes.new("t")
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def assi_strati(g, ritti):
    """Salita, riga e spessore degli strati: la stessa giacitura per tutti, storta di pochi gradi."""
    r, s = math.radians(ritti + g.uniform(-7, 7)), math.radians(g.uniform(-26, 26))
    giu = np.array([GIU[0] * math.cos(s) - GIU[1] * math.sin(s), GIU[0] * math.sin(s) + GIU[1] * math.cos(s), 0])
    su = giu * math.cos(r) + np.array([0, 0, math.sin(r)])
    riga = np.array([-giu[1], giu[0], 0])
    return np.stack([su, riga, np.cross(su, riga)])


def scoglio(i, v):
    """Un pacco di strati ritti dentro l'ingombro grigio: ognuno arriva dove arriva il grigio, chi piu' e chi meno."""
    g = np.random.default_rng(300 + i)
    guscio = ConvexHull(v)
    base, centro = assi_strati(g, RITTI), v.mean(0) * (1, 1, 0)
    r = np.ptp(v[:, 0]) / 2
    nuvola = g.uniform(v.min(0), v.max(0), (30000, 3))
    nuvola = nuvola[(nuvola @ guscio.equations[:, :3].T + guscio.equations[:, 3] < 0).all(1)]
    nuvola = np.r_[nuvola, nuvola[nuvola[:, 2] < -0.2] - (0, 0, 0.8)]
    q = (nuvola - centro) @ base.T
    bm = bmesh.new()
    nocciolo = v[guscio.vertices] * (0.80, 0.80, 0.62)  # il cuore intero sotto gli strati: niente fessure da parte a parte
    nocciolo += v.mean(0) * (0.20, 0.20, 0) - (0, 0, 0.1)
    vv = [bm.verts.new(k) for k in nocciolo]
    for k in ConvexHull(nocciolo).simplices:
        bm.faces.new([vv[t] for t in k])
    s, fine = q[:, 2].min(), q[:, 2].max()
    cresta, largo = g.uniform(-0.25, 0.45) * r, q[:, 1].mean() + g.uniform(-0.3, 0.3) * r  # dove sta la punta
    while s < fine:
        grosso = r * g.choice((0.10, 0.16, 0.24, 0.34)) * g.uniform(0.85, 1.15)
        qui = q[(q[:, 2] > s) & (q[:, 2] < s + grosso)]
        if len(qui) > 20:
            b0, b1 = np.quantile(qui[:, 1], (0.01, 0.99))
            tagli = np.r_[b0, np.sort(g.uniform(b0, b1, g.integers(0, 3) if b1 - b0 > 0.9 * r else 0)), b1]
            for c0, c1 in zip(tagli[:-1], tagli[1:]):
                mio = qui[(qui[:, 1] >= c0) & (qui[:, 1] <= c1)]
                if len(mio) < 12 or c1 - c0 < 0.15:
                    continue
                a0, a1 = np.quantile(mio[:, 0], (0.0, 0.97))
                via = math.hypot((s + grosso / 2 - cresta) / (1.25 * r), ((c0 + c1) / 2 - largo) / (1.5 * r))
                a1 = a0 + (a1 - a0) * max(1.08 - 0.46 * via - 0.13 * g.random() ** 1.5, 0.45)
                lastra(bm, base, centro, a0 - 0.4, a1, c0 - 0.02, c1 + 0.02, s - 0.03, s + grosso + 0.03, g)
        s += grosso
    passo = float(np.clip(r * 0.024, 0.032, 0.062))
    me = cengia.pelle(bm, passo)
    p, n = st.leggi(me)
    w = cengia.blender(p)
    loc = (w - centro) @ base.T
    nb = cengia.blender(n)
    storto = loc[:, 2] + 0.10 * rumore(w, 0.9, 81) + 0.025 * rumore(w, 3.0, 82)
    storto = storto + 0.16 * r ** 0.5 * rumore(np.c_[loc[:, 2], loc[:, 2] * 0, loc[:, 2] * 0], 1.3, 89)  # sfoglie grosse e sottili
    foglio = np.floor(storto / (0.11 * r ** 0.5))
    lame = dente(storto / (0.11 * r ** 0.5), 0.22) * (0.15 + 0.85 * st._sorte(foglio, foglio * 3) ** 1.5) * (0.35 + 0.65 * sfuma(frattale(w, 0.7, 90, 3), -0.3, 0.4))
    ritta = np.exp(-((rumore(np.c_[loc[:, 1] * 1.1, loc[:, 0] * 0.22, loc[:, 2] * 0.5], 0.9, 83) / 0.05) ** 2))
    lato = 1 - 0.75 * np.abs(nb @ base[2])  # sulle facce larghe le lame non si vedono
    tacca = st._sorte(np.floor(loc[:, 0] / 0.8 + 0.5 * rumore(w, 0.4, 86)), np.floor(loc[:, 1] / 0.55 + 0.4 * loc[:, 0]), np.floor(loc[:, 2] / 0.5)) - 0.5  # scaglie cadute dalle facce larghe
    spinta = 0.13 * tacca * (1 - lato) + 0.055 * r ** 0.5 * lame * lato - 0.07 * ritta * lato + 0.09 * frattale(w, 0.8, 84, 4) + 0.018 * frattale(w, 5.0, 85, 2)
    me.vertices.foreach_set("co", (w + nb * spinta[:, None]).ravel())
    fessura = np.clip(ritta * 0.8 + np.exp(-((storto / (0.11 * r ** 0.5) % 1) / 0.12) ** 2) * 0.55 * lato * st._sorte(foglio, foglio * 3), 0, 1)
    return rifinisci(me, f"secca_scoglio{i}", fessura, int(np.clip(2700 * r * r, 7500, 16000)))


def scalino(i, v):
    """Gli scogli su cui si sale: sagoma e cima del grigio entro tre centimetri, strati quasi piani sui fianchi."""
    bm = bmesh.new()
    vv = [bm.verts.new(q) for q in v]
    for f in ConvexHull(v).simplices:
        bm.faces.new([vv[k] for k in f])
    me = cengia.pelle(bm, 0.042)
    p, n = st.leggi(me)
    forma, fuori, fessura = st.rilievo(p * 1.6, n, rumore, frattale)
    w, nb = cengia.blender(p), cengia.blender(n)
    fianco = sfuma(1 - np.abs(nb[:, 2]), 0.25, 0.75)
    spinta = np.clip(0.30 * fuori + 0.10 * forma, -0.16, 0.055) * fianco + (0.016 * frattale(w, 2.2, 87, 3) - 0.014 - 0.02 * fessura) * (1 - fianco) + 0.012 * frattale(w, 5.0, 88, 2) * fianco
    me.vertices.foreach_set("co", (w + nb * spinta[:, None]).ravel())
    return rifinisci(me, f"secca_scalino{i}", fessura * (0.3 + 0.7 * fianco), 9000)


def rifinisci(me, nome, fessura, quanti):
    me.attributes.new("fessura", "FLOAT", "POINT").data.foreach_set("value", fessura.astype(np.float32))
    st.togli(me, lambda c: c[:, 1] < -2.4)
    m = st.riduci(me, quanti)
    m.validate()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    f = np.empty(len(v))
    m.attributes["fessura"].data.foreach_get("value", f)
    vesti(m, dipingi(v, f, 0.75 * sfuma(v[:, 2], 0.7, 0.0), 1.02) * (0.76, 0.86, 1.0))  # la roccia viva e' piu' bruna di quella del banco
    m.attributes.remove(m.attributes["fessura"])
    posa_a_tratti(m, nome, 1000.0, LAME, 42.0)


# ---------------------------------------------------------------- alghe

FUCO = [((i % 4) * 640 + 5, (i // 4) * 1024, (i % 4) * 640 + 635, (i // 4) * 1024 + 1020) for i in range(8)]  # sul foglio delle alghe della riva
PASSI, CELLA, TERRA = (8, 4, 2), 5.0, Vector((0, 0, -1))


def fronda(roccia, p, n, verso, lungo, strato):
    """Parte dall'attacco, si apre, poi il peso la tira giu' e la pietra la ferma. Nove punti con la loro normale."""
    d, punti = Vector(verso).normalized(), []
    for i in range(9):
        t = i / 8
        punti.append((p.copy(), n.copy(), d.cross(n).normalized()))
        cade = 0.36 + 0.19 * t
        d = (d * (1 - cade) + TERRA * cade + Vector(caso.normal(0, 0.10, 3))).normalized()
        q = p + d * lungo / 8
        a, m, _, lontano = roccia.find_nearest(q)
        stacco = 0.005 + 0.011 * strato * (0.35 + 0.65 * math.sin(math.pi * min(t * 1.2 + 0.1, 1)))
        fuori = (q - a).dot(m)
        if fuori < stacco:
            q += m * (stacco - fuori)
        if lontano < 0.25:
            n = (n * 0.45 + m * 0.55).normalized()
        d, p = (q - p).normalized(), q
    return punti


def alghe():
    """Ciuffi di fuco bruno e dorato, una frangia rotta sotto la linea dell'acqua alta: il banco tutto intorno e il piede degli scogli."""
    oggetti = [o for o in bpy.data.objects if o.name.startswith("secca_")]
    v, f = [], []
    for o in oggetti:
        k = len(v)
        v += [q.co[:] for q in o.data.vertices]
        f += [tuple(i + k for i in q.vertices) for q in o.data.polygons]
    roccia = BVHTree.FromPolygons(v, f)
    pv = np.array(v)
    tri = np.array([q[:3] for q in f])
    a, b, c = pv[tri[:, 0]], pv[tri[:, 1]], pv[tri[:, 2]]
    nn = np.cross(b - a, c - a)
    area = np.linalg.norm(nn, axis=1) / 2
    nn /= np.maximum(area * 2, 1e-9)[:, None]
    cc = (a + b + c) / 3
    folto = frattale(cc, 0.35, 91, 3)
    buone = (cc[:, 2] > MARE - 0.10) & (cc[:, 2] < 0.24 + 0.16 * folto) & (folto > -0.25) & (nn[:, 2] > -0.3)
    peso = area * buone
    presi, celle = np.zeros((0, 3)), [{}, {}, {}]
    for i in caso.choice(len(area), 14000, p=peso / peso.sum()):
        if len(presi) >= 850:
            break
        if len(presi) and ((presi - cc[i]) ** 2).sum(1).min() < 0.30 ** 2:
            continue
        presi = np.r_[presi, cc[i : i + 1]]
        n = Vector(nn[i])
        giu = TERRA - n * TERRA.dot(n)
        giu = giu.normalized() if giu.length > 0.2 else Vector((caso.normal(), caso.normal(), 0)).normalized()
        lato, grande = giu.cross(n).normalized(), caso.uniform(0.26, 0.62)
        cella = (int(cc[i][0] // CELLA), int(cc[i][1] // CELLA))
        umida = caso.uniform(0.15, 0.6) if cc[i][2] > 0.12 and caso.random() < 0.5 else caso.uniform(0.85, 1.0)
        quante = int(caso.integers(9, 15))
        for j in range(quante):
            q = Vector(cc[i]) + lato * caso.normal(0, 0.08) + giu * caso.normal(0, 0.05)
            q, m, _, _ = roccia.find_nearest(q)
            lungo = grande * (0.4 + 0.95 * caso.random() ** 1.3)
            linea = fronda(roccia, q + m * 0.003, m, giu * caso.uniform(-0.45, 0.8) + lato * caso.normal(0, 1.0) + m * caso.uniform(0.35, 0.9), lungo, j / quante * 3)
            foglio, fase, tono, larga = FUCO[int(caso.integers(8))], caso.random(), caso.uniform(0.65, 1.25), lungo * caso.uniform(0.52, 0.66)
            for livello, tratti in enumerate(PASSI):
                if livello == 2 and j % 2:
                    continue
                striscia(celle[livello].setdefault(cella, ([], [], [], [], [])), linea[:: 8 // tratti], larga * (1.45 if livello == 2 else 1), foglio, (tono, fase, umida), 2 if livello == 0 else 1)
    for livello, pezzi in enumerate(celle):
        tot = 0
        for k, (vv, ff, uv, col, nor) in enumerate(pezzi.values()):
            o = orti.maglia(f"alghe_l{livello}_{k}", vv, ff, "alghe", col, uv)
            o.data.normals_split_custom_set_from_vertices([tuple(q) for q in nor])
            tot += len(ff) * 2
        print("alghe", livello, len(presi), "ciuffi", tot, "triangoli", flush=True)


def striscia(dove, linea, larga, foglio, tinta, colonne):
    vv, ff, uv, col, nor = dove
    base, (tono, fase, umida) = len(vv), tinta
    for i, (p, n, l) in enumerate(linea):
        t = i / (len(linea) - 1)
        for k in range(colonne + 1):
            s = k / colonne * 2 - 1
            a = 0.25 * math.sin(t * 5 + fase * 6.28)
            lato = l * math.cos(a) + n * math.sin(a)
            vv.append(p + lato * larga * 0.5 * s + n * larga * 0.10 * (1 - s * s))
            nor.append((n + lato * s * 0.35).normalized())
            col.append((tono, t, fase, umida))
            uv.append(((foglio[0] + (foglio[2] - foglio[0]) * k / colonne) / 4096, 1 - (foglio[1] + (foglio[3] - foglio[1]) * t) / 2048))
    for j in range(len(linea) - 1):
        for k in range(colonne):
            a = base + j * (colonne + 1) + k
            ff.append((a, a + 1, a + colonne + 2, a + colonne + 1))


# ---------------------------------------------------------------- acqua e sassi

def acqua():
    """L'acqua della marea nelle pozze: un velo che finisce dentro la roccia."""
    for i, (a, b, ra, rb, _) in enumerate(POZZE):
        giro = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        v = [(a + math.cos(t) * ra * 1.3 * k, b + math.sin(t) * rb * 1.3 * k, PIANO - 0.115) for k in (0.5, 1.0) for t in giro]
        orti.maglia(f"pozza_{i}", v, [tuple(range(40))] + [(j, 40 + j, 40 + (j + 1) % 40, (j + 1) % 40) for j in range(40)], "pozza", None, np.array(v)[:, :2])


def quanta_sabbia(x, y):
    """Dove il mare la lascia: conche riparate, fondo delle pozze, fianco della nave verso il porto, pali del pontiletto. 0 dove batte l'onda."""
    sp, q = points(x, y), np.c_[x, y]
    macchia = frattale(q, 0.23, 91, 3) + 0.25 * rumore(q, 1.3, 92)
    d = dal_bordo(x, y)
    asse = NAVE.centroid
    lungo = np.array([math.sin(math.radians(9.8)), -math.cos(math.radians(9.8))])  # dalla poppa alla prua
    levante = sfuma((x - asse.x) * -lungo[1] + (y - asse.y) * lungo[0], -2.0, 3.0)  # il porto sta a levante: di la' l'onda non arriva
    riparo = sfuma(d, 1.2, 3.0) * (0.25 + 0.75 * levante)
    conche = sfuma(macchia, -0.12, 0.20) * riparo
    fianco = (1 - sfuma(distance(NAVE, sp), 0.8, 3.1)) * levante * sfuma(macchia, -0.45, 0.0)
    x0, _, y0, y1 = PONTILETTO
    pali = (1 - sfuma(np.hypot(np.maximum(np.maximum(x0 - 0.9 - x, x + 23.4), 0), np.maximum(np.maximum(y0 - 0.9 - y, y - y1 - 0.9), 0)) + 0.9 * macchia, 0.0, 0.9))
    m = np.maximum.reduce([conche, fianco, pali])
    m = m * sfuma(distance(LUOGHI, sp), 0.8, 1.8)  # dove Wren compare resta la roccia spianata
    for i in range(len(POZZE)):
        m = np.maximum(m * sfuma(-in_pozza(x, y, i), -0.1, 0.25), sfuma(in_pozza(x, y, i), 0.12, 0.4))
    return m, macchia


def sabbia(passo=0.07, rado=3):
    """Un velo liscio che riempie i bassi: la roccia ne esce da sola, e il bordo e' dove le due superfici si incrociano."""
    X, Y = np.meshgrid(np.arange(-58, -22.5, passo), np.arange(-14, 41.2, passo), indexing="ij")
    x, y = X.ravel(), Y.ravel()
    roccia = suolo(x, y)[0].reshape(X.shape)
    m, macchia = (k.reshape(X.shape) for k in quanta_sabbia(x, y))
    liscia = gaussian_filter(np.maximum(roccia, -2.4), 0.55 / passo)
    velo = liscia - 0.085 + 0.115 * m + 0.012 * macchia
    pozza = np.maximum.reduce([sfuma(in_pozza(x, y, i), 0.05, 0.3) for i in range(len(POZZE))]).reshape(X.shape)
    velo = velo * (1 - pozza) + (gaussian_filter(roccia, 0.16 / passo) - 0.015 + 0.06 * m + 0.05 * macchia) * pozza  # nelle pozze segue il fondo
    X, Y, velo, roccia, m, macchia = (k[::rado, ::rado] for k in (X, Y, velo, roccia, m, macchia))
    pozza = pozza[::rado, ::rado]
    n, k = X.shape
    i, j = (t.ravel() for t in np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"))
    f = np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], 1)
    sopra = (velo - roccia).ravel()
    f = f[(sopra[f].max(1) > -0.03) & (m.ravel()[f].max(1) > 0.12) & (velo.ravel()[f].max(1) > -2.3)]
    usati, f = np.unique(f, return_inverse=True)
    v = np.c_[X.ravel(), Y.ravel(), velo.ravel()][usati]
    spessa, chiazza = sopra[usati], macchia.ravel()[usati]
    umida = np.maximum(0.42 * pozza.ravel()[usati], np.clip(0.20 + 0.9 * sfuma(0.40 - v[:, 2], 0.0, 0.25) + 0.25 * sfuma(0.03 - spessa, 0, 0.03), 0, 0.95))
    ghiaia = np.clip(0.55 * sfuma(0.035 - spessa, 0, 0.04) + 0.35 * sfuma(chiazza, 0.2, 0.5), 0, 0.8)
    me = bpy.data.meshes.new("sabbia")
    me.from_pydata(v.tolist(), [], f.reshape(-1, 4).tolist())
    vesti(me, np.c_[0.30 * (1 - umida), umida, ghiaia])
    posa_a_tratti(me, "spiaggia_secca", 16.0, "spiaggia", 180.0)


def sassi():
    """Ciottoli e massi tondi dove l'onda li lascia: in fondo alle pozze, contro le testate, al piede degli scogli. Fuori dai passi."""
    tondi = {}
    for livello in (1, 2, 3):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=livello, radius=1)
        tondi[livello] = (np.array([q.co[:] for q in b.verts]), np.array([[q.index for q in f.verts] for f in b.faces]))
        b.free()
    vv, ff, cc, n = [], [], [], 0

    def metti(x, y, k):
        nonlocal n
        p, f = tondi[3 if k > 0.2 else 2 if k > 0.08 else 1]
        seme = int(caso.integers(1000))
        gira = np.array(Matrix.Rotation(caso.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(caso.uniform(-0.3, 0.3), 3, "X"))
        q = np.sign(p) * np.abs(p) ** caso.uniform(0.82, 1.0)
        q = q * (1 + 0.16 * rumore(p, 0.9, seme) + 0.05 * rumore(p, 2.4, seme + 1))[:, None] * (caso.uniform(0.85, 1.25), caso.uniform(0.7, 1.0), caso.uniform(0.55, 0.8)) * k
        h = float(suolo(np.array([x]), np.array([y]))[0][0])
        q = q @ gira.T + (x, y, h + 0.22 * k)
        tinta = np.array(((0.86, 0.88, 0.92), (1.0, 0.94, 0.86), (0.70, 0.74, 0.80), (0.92, 0.80, 0.70))[int(caso.integers(4))]) * caso.uniform(0.6, 0.95)
        vv.append(q)
        ff.append(f + n)
        cc.append(np.clip(tinta * (1 + 0.15 * rumore(q, 6, seme))[:, None] * (0.55 + 0.45 * sfuma(q[:, 2] - h, -0.02, 0.5 * k))[:, None], 0, 1))
        n += len(q)
    for a, b, ra, rb, _ in POZZE:
        for _ in range(38):
            t, r = caso.uniform(0, 6.28), caso.random() ** 0.5 * 0.9
            metti(a + math.cos(t) * ra * r, b + math.sin(t) * rb * r, 0.03 + 0.10 * caso.random() ** 2)
        for _ in range(3):
            t = caso.uniform(0, 6.28)
            metti(a + math.cos(t) * ra * 1.2, b + math.sin(t) * rb * 1.2, caso.uniform(0.14, 0.34))
    nidi = 0
    while nidi < 34:
        x, y = caso.uniform(-58, -25), caso.uniform(-14, 40)
        sp = points(x, y)
        d = dal_bordo(np.array([x]), np.array([y]))[0]
        if not 0.2 < d < 5 or distance(NAVE, sp) < 0.7 or distance(VIE, sp) < 1.4 or x > -28.8 and y < -2.5:
            continue
        nidi += 1
        for _ in range(int(caso.integers(4, 13))):
            metti(x + caso.normal(0, 0.35), y + caso.normal(0, 0.35), 0.04 + 0.32 * caso.random() ** 3.5)
    o = orti.maglia("ciottoli", np.concatenate(vv), np.concatenate(ff), BANCHINA_DI_ROCCIA, np.c_[np.concatenate(cc), np.ones(n)])
    print("ciottoli", len(vv), len(o.data.polygons), flush=True)


def posti_liberi():
    for i, (a, b, ra, rb, _) in enumerate(POZZE):
        cerchio = points(a, b).buffer(max(ra, rb))
        print("pozza", i, "nave %.1f" % distance(NAVE, cerchio), "via %.1f" % distance(VIE, cerchio), "bordo %.1f" % (distance(BANCO.exterior, cerchio) if BANCO.contains(cerchio) else -1),
              "scogli %.1f" % min(distance(MultiPoint(v[:, :2]).convex_hull, cerchio) for _, v in SCOGLI), flush=True)


def main(modelli):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    posti_liberi()
    banco()
    for i, (nome, v) in enumerate(SCOGLI):
        (scoglio if nome == "scoglio" else scalino)(i, v)
    alghe()
    acqua()
    sabbia()
    sassi()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.ops.export_scene.gltf(filepath=str(Path(modelli) / "secca_terra.glb"), **orti.FILE)


if __name__ == "__main__":
    main(sys.argv[1])
