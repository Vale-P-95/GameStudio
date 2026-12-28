"""Capelli di Wren: attaccatura con peluria corta, ciocche fini sopra le strisce larghe, capelli che scappano.

uso: 55_capelli_fini.py personaggio.blend uscita.blend

Le strisce approvate non cambiano. Le nuove le seguono: strette, prese dalle colonne rade dell'atlante. I pesi delle
ossa dei capelli si rifanno con corpo/26_capelli_ossa.py, che tratta ogni ciocca allo stesso modo.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
rng = np.random.default_rng(55)
o = bpy.data.objects["wren_capelli"]
me = o.data
n = len(me.vertices)
V = np.empty(n * 3, "f"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float)
E = np.empty(len(me.edges) * 2, "i"); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
_, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)))
lv = np.empty(len(me.loops), "i"); me.loops.foreach_get("vertex_index", lv)
u = np.empty(len(me.loops) * 2, "f"); me.uv_layers["UV"].data.foreach_get("uv", u)
UV = np.zeros((n, 2)); UV[lv] = u.reshape(-1, 2)
T = np.empty(n * 4, "f"); me.color_attributes["tinta"].data.foreach_get("color", T); T = T.reshape(-1, 4)
nl = np.array([c.vector for c in me.corner_normals]); N = np.zeros((n, 3)); N[lv] = nl
facce = [tuple(p.vertices) for p in me.polygons]
testa = bpy.data.objects["wren_testa"].data
tv = np.empty(len(testa.vertices) * 3, "f"); testa.vertices.foreach_get("co", tv)
pelle = BVHTree.FromPolygons([Vector(p) for p in tv.reshape(-1, 3)], [tuple(p.vertices) for p in testa.polygons])
CEN = np.array([0, -0.01, 1.70])


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


ciocche = []
ordine = np.argsort(lab, kind="stable")
for ix in np.split(ordine, np.cumsum(np.bincount(lab))[:-1]):
    righe = np.unique(UV[ix, 1].round(4))[::-1]
    if len(righe) < 5:
        continue
    q = [ix[np.abs(UV[ix, 1] - r) < 1e-4] for r in righe]
    c = np.array([V[a].mean(0) for a in q])
    lung = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    ciocche.append((c, np.array([N[a].mean(0) for a in q]), np.array([T[a, :3].mean(0) for a in q]), lung, righe[0]))
# le ciocche che escono dalla pelle scoperta della tempia partono a punta e del colore del capello, non nere e tagliate:
# conta il punto in cui la striscia esce dalla pelle, non la radice nascosta sotto
punte = 0
for ix in np.split(ordine, np.cumsum(np.bincount(lab))[:-1]):
    righe = np.unique(UV[ix, 1].round(4))[::-1]
    anelli = [ix[np.abs(UV[ix, 1] - r) < 1e-4] for r in righe]
    c = np.array([V[a].mean(0) for a in anelli])
    if len(c) < 4 or abs(c[0][0]) < 0.034 or c[0][1] > 0.005 or c[0][2] > 1.752:
        continue
    alto = []
    for q in c:
        co, no_p, _, _ = pelle.find_nearest(Vector(q))
        alto.append((q - np.array(co)) @ np.array(no_p))
    esce = next((i for i, h in enumerate(alto) if h > 0.0002), 0)
    if alto[esce] > 0.004:  # nasce gia' alta, sopra altre ciocche
        continue
    punte += 1
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    corsa = max(0.4 * (s[-1] - s[esce]), 0.010)
    chiara = np.percentile(T[ix, :3], 80, axis=0).clip(0.75, None)
    for i, a in enumerate(anelli):
        k = np.clip(1 - (s[i] - s[esce]) / corsa, 0, 1)
        V[a] = c[i] + (V[a] - c[i]) * (1 - 0.96 * k**1.3)
        T[a, :3] += (chiara - T[a, :3]) * k * 0.9
print("OK appuntite", punte)
print("OK ciocche", len(ciocche), "lunghezza media mm", round(np.mean([c[3] for c in ciocche]) * 1000))
COL = {"fine": (0.753, 0.8095), "rada": (0.816, 0.934), "sciolti": (0.942, 0.996)}
vv, ff, uu, nn, tt = [], [], [], [], []


def striscia(P, no, tinta, larga, tipo, punta=0.5, da_v=0.985, radice=1.0):
    """striscia piatta che segue i punti P"""
    a, b = COL[tipo]
    if rng.random() < 0.5:
        a, b = b, a
    m = len(P)
    t = unit(np.gradient(P, axis=0))
    lato = unit(np.cross(t, no))
    giro = rng.normal(0, 0.35)
    lato = lato * np.cos(giro) + np.cross(t, lato) * np.sin(giro)
    k = np.linspace(0, 1, m)
    w = larga / 2 * (1 - (1 - punta) * k**2) * (radice + (1 - radice) * np.clip(k * 2.5, 0, 1))
    i0 = len(vv)
    for i in range(m):
        for e, x in ((-1, a), (1, b)):
            vv.append(P[i] + lato[i] * w[i] * e)
            uu.append((x, da_v - (da_v - 0.055) * k[i]))
            nn.append(unit(no[i] + lato[i] * e * 0.35))
            tt.append((*np.clip(tinta[i], 0.05, 2.2), 1))
    ff.extend((i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(m - 1))


def campiona(c, no, ti, m, da=0.0, a=1.0):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s /= s[-1]
    x = np.linspace(da, a, m)
    return [np.stack([np.interp(x, s, q[:, j]) for j in range(3)], 1) for q in (c, no, ti)]


# 1. ciocche fini sopra le strisce esterne
esterne = [c for c in ciocche if np.linalg.norm(c[0][len(c[0]) // 2] - CEN) > 0.095 and c[3] > 0.03]
scelte = rng.permutation(len(esterne))
fini = 0
for j in range(900):
    c, no, ti, lung, _ = esterne[scelte[j % len(esterne)]]
    m = 9
    da = rng.uniform(0, 0.25)
    P, nq, tq = campiona(c, no, ti, m, da, 1.0)
    k = np.linspace(0, 1, m)[:, None]
    lato = unit(np.cross(unit(np.gradient(P, axis=0)), nq))
    onda = np.sin(k * rng.uniform(3, 7) + rng.uniform(0, 6.3)) * rng.uniform(0.0006, 0.0022)
    P = P + lato * (rng.normal(0, 0.0032) + onda * k) + unit(nq) * (0.0007 + rng.gamma(1.5, 0.0009) * (0.3 + k))
    P = P + unit(P - CEN) * rng.uniform(-0.001, 0.0035) * k**2
    scala = rng.uniform(0.9, 1.35)
    striscia(P, nq, tq * scala, rng.uniform(0.0022, 0.0045), rng.choice(["fine", "rada", "rada", "sciolti"]))
    fini += 1

# 2. attaccatura: peluria corta davanti alle prime ciocche, da tempia a tempia
fronte = []
for c, no, ti, lung, r0 in ciocche:
    p = c[0]
    co, no_p, _, d = pelle.find_nearest(Vector(p))
    if d < 0.006 and p[1] < 0.03 and 1.66 < p[2] < 1.78:
        fronte.append((p, unit(c[min(2, len(c) - 1)] - c[0]), ti))
R = np.array([f[0] for f in fronte])
az = np.degrees(np.arctan2(R[:, 0], -(R[:, 1] - 0.0)))
corta = 0
for g in np.arange(-108, 109, 1.0):
    q = np.where(np.abs(az - g) < 5)[0]
    if len(q) < 2:
        continue
    orlo = np.percentile(R[q, 2], 8)  # la radice piu' bassa in questa direzione
    vicine = q[R[q, 2] < orlo + 0.008]
    for _ in range(4 if abs(g) > 48 else 3):
        i = rng.choice(vicine)
        p, d, ti = fronte[i]
        p = p + np.array([rng.normal(0, 0.0025), 0, -abs(rng.normal(0, 0.0026)) + 0.0012])
        co, no_p, _, _ = pelle.find_nearest(Vector(p))
        x, no_p = np.array(co), np.array(no_p)
        if no_p @ (x - CEN) < 0:
            continue
        indietro = abs(g) > 48
        verso = np.array([0, 0.55, -0.55]) if indietro else np.array([np.sign(g + 3) * 0.35, 0.0, -0.4])
        d = unit(d * 0.55 + verso + rng.normal(0, 0.26, 3))
        lung = rng.uniform(0.007, 0.020) if rng.random() < 0.8 else rng.uniform(0.02, 0.034)
        m, P, nq = 5, [x - no_p * 0.0003], [no_p]
        for k in range(1, m):
            d = unit(d - (d @ no_p) * no_p * 0.9 + rng.normal(0, 0.10, 3))
            y = P[-1] + d * lung / (m - 1)
            co, nq_, _, _ = pelle.find_nearest(Vector(y))
            no_p = np.array(nq_)
            P.append(np.array(co) + no_p * (0.0005 + 0.0022 * (k / (m - 1)) ** 1.5 * rng.uniform(0.4, 1.5)))
            nq.append(no_p)
        striscia(np.array(P), np.array(nq), np.tile(np.maximum(ti.mean(0), 0.8) * 1.15, (m, 1)), rng.uniform(0.0014, 0.0028), "sciolti", 0.4, 0.60, 0.15)
        corta += 1

# 3. capelli che scappano dal profilo
fuga = 0
for j in rng.choice(len(esterne), 110, replace=False):
    c, no, ti, lung, _ = esterne[j]
    m = 9
    P, nq, tq = campiona(c, no, ti, m, 0.2, 1.0)
    k = np.linspace(0, 1, m)[:, None]
    P = P + unit(P - CEN) * k**1.6 * rng.uniform(0.004, 0.014) + rng.normal(0, 1, 3) * 0.004 * k**2
    striscia(P, nq, tq * 1.2, rng.uniform(0.0025, 0.0045), "sciolti")
    fuga += 1
vv, nn = np.array(vv), np.array(nn)
print("OK nuove: fini", fini, "attaccatura", corta, "in fuga", fuga, "triangoli in piu'", len(ff) * 2, "su", sum(len(f) - 2 for f in facce))

# mesh unita: vecchie strisce prima, nuove dopo
gruppi = [(g.name, [(v.index, w.weight) for v in me.vertices for w in v.groups if w.group == g.index]) for g in o.vertex_groups]
m2 = bpy.data.meshes.new("wren_capelli_2")
m2.from_pydata(np.vstack([V, vv]).tolist(), [], facce + [tuple(i + n for i in f) for f in ff])
ix = np.empty(len(m2.loops), "i"); m2.loops.foreach_get("vertex_index", ix)
m2.uv_layers.new(name="UV").data.foreach_set("uv", np.vstack([UV, uu])[ix].astype("f").ravel())
m2.color_attributes.new("tinta", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.vstack([T, tt]).astype("f").ravel())
m2.materials.append(me.materials[0])
m2.shade_smooth()
m2.normals_split_custom_set_from_vertices(unit(np.vstack([N, nn])).tolist())
o.data = m2
for nome, pesi in gruppi:
    g = o.vertex_groups.get(nome) or o.vertex_groups.new(name=nome)
    for i, w in pesi:
        g.add([i], w, "REPLACE")
g = o.vertex_groups.get("DEF-head") or o.vertex_groups.new(name="DEF-head")
g.add(list(range(n, n + len(vv))), 1.0, "REPLACE")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
