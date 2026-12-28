"""Sopracciglia di Wren a peli veri: toglie il blocco dipinto dalla pelle e fa crescere peli radi con il verso della tavola A2.

uso: 50_sopracciglia.py personaggio.blend T_colore.png uscita.blend T_colore_nuova.png

All'attaccatura i peli salgono dritti, al centro quelli bassi salgono e quelli alti scendono verso la cresta, in coda vanno
verso la tempia. Sulla pelle resta solo una sfumatura, cosi' fra un pelo e l'altro si vede la pelle.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter
from scipy import ndimage

PER_LATO = 860
VELO = 0.30  # quanto resta del colore dei peli sulla pelle
entra, f_colore, esce, f_nuova = sys.argv[1:5]
bpy.ops.wm.open_mainfile(filepath=entra)
testa, vecchie = bpy.data.objects["wren_testa"], bpy.data.objects["wren_sopracciglia"]


def leggi(dati, n):
    c = np.empty(n * 3, "f")
    dati.foreach_get("co", c)
    return c.reshape(-1, 3).astype(float)


me = testa.data
me.calc_loop_triangles()
n = len(me.vertices)
chiavi = me.shape_keys.key_blocks
B = leggi(chiavi[0].data, n)
S = leggi(vecchie.data.vertices, len(vecchie.data.vertices)).reshape(-1, 7, 3)
radici = S[:, :2].mean(1)
tri = np.array([t.vertices for t in me.loop_triangles])
giri = np.array([t.loops for t in me.loop_triangles])
uv = np.empty(len(me.loops) * 2, "f")
me.uv_layers["UV"].data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
albero = BVHTree.FromPolygons([Vector(v) for v in B], tri.tolist())


def pelle(x, z):
    co, no, t, _ = albero.ray_cast(Vector((x, -0.3, z)), Vector((0, 1, 0)))
    return (np.array(co), np.array(no), t) if co is not None else None


# --- pelle: via il blocco dipinto ---
im = np.asarray(Image.open(f_colore).convert("RGB")).astype(np.float32)
L = im.shape[0]
grigio = ndimage.gaussian_filter(im.mean(2), 2)
seme = np.zeros((L, L), bool)
for p in S[:, 2:5].reshape(-1, 3):
    r = pelle(p[0], p[2])
    if r is None:
        continue
    a, b, c = B[tri[r[2]]]
    m = np.linalg.lstsq(np.stack([a, b, c], 1), r[0], rcond=None)[0]
    u = m @ uv[giri[r[2]]]
    seme[int((1 - u[1]) * L), int(u[0] * L)] = True
# ogni sopracciglio ha la sua isola scura, piu' stretta di 7 cm: il cuoio capelluto resta fuori
zona = ndimage.binary_dilation(seme, iterations=26)
scuro = zona & (grigio < 118)
buco = ndimage.binary_dilation(scuro, iterations=9)
buco = ndimage.binary_closing(buco, iterations=8)
livelli = [(im * ~buco[..., None], (~buco).astype(np.float32))]
while livelli[-1][0].shape[0] > 16:
    p, w = livelli[-1]
    h = p.shape[0] // 2
    livelli.append((p.reshape(h, 2, h, 2, 3).mean((1, 3)), w.reshape(h, 2, h, 2).mean((1, 3))))
f = livelli[-1][0] / np.maximum(livelli[-1][1], 1e-6)[..., None]
for p, w in livelli[-2::-1]:
    f = ndimage.zoom(f, (2, 2, 1), order=1)
    k = np.clip(w * 2, 0, 1)[..., None]
    f = f * (1 - k) + np.where(w[..., None] > 1e-3, p / np.maximum(w, 1e-3)[..., None], 0) * k
# grana presa dalla fronte li' accanto
dove = np.argwhere(buco)
y0, x0 = dove.min(0)
y1, x1 = dove.max(0) + 1
grana = im[y0:y1, x0 - 700 : x1 - 700]
grana = grana - ndimage.gaussian_filter(grana, (14, 14, 0))
f[y0:y1, x0:x1] += np.where(np.abs(grana) < 28, grana, 0) * 0.8
bordo = np.clip(ndimage.gaussian_filter(buco.astype(np.float32), 5) * 1.6 - 0.3, 0, 1)[..., None] * ndimage.binary_dilation(buco, iterations=8)[..., None]
velo = np.clip(ndimage.gaussian_filter(scuro.astype(np.float32), 13), 0, 1)[..., None] * VELO
nuova = im * (1 - bordo) + f * bordo * (1 - velo) + np.array([62, 46, 36]) * bordo * velo
Image.fromarray(np.clip(nuova, 0, 255).astype(np.uint8)).save(f_nuova, compress_level=3)
print("OK pelle", int(scuro.sum()), "pixel dipinti")

# --- peli ---
rng = np.random.default_rng(50)
vv, ff, legame = [], [], []
for lato in (1, -1):
    r = radici[radici[:, 0] * lato > 0]
    x = np.abs(r[:, 0])
    a, b = x.min(), x.max()
    t = (x - a) / (b - a)
    # riga di mezzo e altezza lette dalle sopracciglia approvate
    q = np.linspace(0, 1, 9)
    mezzo = np.array([np.median(r[np.abs(t - k) < 0.09][:, 2]) for k in q])
    alto = np.array([np.ptp(np.percentile(r[np.abs(t - k) < 0.09][:, 2], [6, 94])) for k in q]) / 2
    alto = np.maximum(ndimage.gaussian_filter1d(alto, 0.8), 0.0012) * 1.12
    fatti = 0
    while fatti < PER_LATO:
        s = rng.beta(1.05, 1.15) * 1.03 - 0.02
        v = np.clip(rng.normal(-0.02, 0.58), -1.45, 1.45)
        # attacco e coda radi, bordo irregolare: i ciuffi hanno densita' diversa, come nella tavola
        ciuffo = 0.5 + 0.5 * np.sin(s * 23 + 1.7 * np.sin(s * 9) + v * 2.1 + lato)
        tiene = min(1, 0.30 + s / 0.16) * min(1, 0.35 + (1.02 - s) / 0.22) * (1 - 0.65 * max(0, abs(v) - 0.55) / 0.9) * (0.62 + 0.38 * ciuffo)
        if rng.random() > tiene:
            continue
        c = np.interp(s, q, mezzo) + v * np.interp(s, q, alto) * (0.75 + 0.25 * min(s / 0.15, 1))
        # angolo: 90 = in su, 0 = verso la tempia
        cresta = np.interp(s, [0, 0.12, 0.3, 0.6, 1.0], [82, 60, 30, 8, -16])
        piega = np.interp(s, [0, 0.15, 0.4, 1.0], [6, 20, 34, 16]) * -v
        ang = np.radians(cresta + piega + rng.normal(0, 8 if s > 0.12 else 15))
        lungo = np.interp(s, [0, 0.12, 0.45, 0.8, 1], [5.2, 7.2, 8.6, 7.2, 5.0]) * rng.uniform(0.60, 1.12) / 1000
        curva = np.radians(rng.normal(-16, 9))
        P = np.array([lato * (a + s * (b - a)), c])
        riga = []
        for k in range(4):
            e = pelle(P[0], P[1])
            if e is None:
                break
            alza = (-0.0001, 0.00045, 0.00085, 0.00075)[k] * rng.uniform(0.7, 1.3)
            riga.append((e[0] + e[1] * alza, e[1], e[2]))
            P = P + np.array([lato * np.cos(ang), np.sin(ang)]) * lungo / 3
            ang += curva / 3
        if len(riga) < 4:
            continue
        fatti += 1
        i0 = len(vv)
        grosso = rng.uniform(0.6, 1.1) * (1 - 0.25 * min(abs(v), 1.2))
        for k, (p, no, tt) in enumerate(riga):
            u = riga[min(k + 1, 3)][0] - riga[max(k - 1, 0)][0]
            la = np.cross(u, no)
            la *= grosso * (0.000050, 0.000046, 0.000030, 0)[k] / max(np.linalg.norm(la), 1e-9)
            for g in (-1, 1) if k < 3 else (0,):
                vv.append(p + la * g)
                legame.append(tt)
        ff += [(i0, i0 + 1, i0 + 3, i0 + 2), (i0 + 2, i0 + 3, i0 + 5, i0 + 4), (i0 + 4, i0 + 5, i0 + 6)]
vv, legame = np.array(vv), np.array(legame)
m = bpy.data.meshes.new("wren_sopracciglia_2")
m.from_pydata(vv.tolist(), [], ff)
m.shade_smooth()
m.materials.append(vecchie.data.materials[0])
ix = np.empty(len(m.loops), "i")
m.loops.foreach_get("vertex_index", ix)
c7 = vv.reshape(-1, 7, 3)
mezza = np.zeros((len(c7), 7))
for k in range(3):
    mezza[:, 2 * k] = mezza[:, 2 * k + 1] = np.linalg.norm(c7[:, 2 * k] - c7[:, 2 * k + 1], axis=1) * 5000
lungo = np.tile([0, 0, 1 / 3, 1 / 3, 2 / 3, 2 / 3, 1.0], len(c7))
for nome, d in (("UV", np.stack([np.tile([0, 1, 0, 1, 0, 1, 0.5], len(c7)), lungo], 1)), ("larghezza", np.stack([mezza.ravel(), lungo], 1))):
    m.uv_layers.new(name=nome).data.foreach_set("uv", d[ix].astype("f").ravel())
espressioni = [k.name for k in vecchie.data.shape_keys.key_blocks]
vecchie.shape_key_clear()
vecchie.data = m
(vecchie.vertex_groups.get("DEF-head") or vecchie.vertex_groups.new(name="DEF-head")).add(list(range(len(vv))), 1.0, "REPLACE")
vecchie.shape_key_add(name="Basis")
# ogni pelo segue il triangolo di pelle su cui e' nato, in tutte le espressioni
c = B[tri[legame]]
w = np.stack([1 / np.maximum(np.linalg.norm(c[:, j] - vv, axis=1), 1e-6) for j in range(3)], 1)
w /= w.sum(1)[:, None]
for k in chiavi[1:]:
    d = ((leggi(k.data, n) - B)[tri[legame]] * w[..., None]).sum(1)
    if k.name in espressioni:
        kk = vecchie.shape_key_add(name=k.name)
        kk.data.foreach_set("co", (vv + d).astype("f").ravel())
        kk.value = 0
for x in bpy.data.images:
    if "T_colore" in x.filepath:
        x.filepath = f_nuova
        x.reload()
print("OK peli", len(vv) // 7, "triangoli", len(vv) // 7 * 5, "espressioni", len(espressioni) - 1)
bpy.ops.wm.save_as_mainfile(filepath=esce, compress=False)
