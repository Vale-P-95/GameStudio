"""Squame, colore e rilievo del Tarantasio, calcolati sulla forma del modello.

La base ha una buona scultura ma pelle grigia e quasi liscia. Qui ogni squama nasce da un seme posato sulla superficie: piccole sul muso,
medie su fianchi e zampe, piastre larghe e in fila sul ventre. Il confine fra due semi diventa solco nella normal map, ombra nel colore e
opacità nella roughness, quindi i tre canali combaciano e non ci sono cuciture fra le isole. Denti, barbigli e interno
della bocca si riconoscono dalla forma (spessore e chiusura della superficie) e prendono un colore proprio: della base resta solo il rilievo.

Uso: squame.py modello.glb BC.png N.png R.png cartella_uscita [lato]      (glTF: y in alto, +z muso)
"""
import os
import sys

import bpy  # noqa: F401  (serve a caricare mathutils)
import cv2
import numpy as np
import trimesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, *[".."] * 5, "tools", "creature_pipeline"))
from texel import Texel  # noqa: E402

GLB, BC, NM, RM, OUT = sys.argv[1:6]
LATO = int(sys.argv[6]) if len(sys.argv) > 6 else 0  # lato ridotto per le anteprime
rng = np.random.default_rng(7)


def st(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def rgb(h):
    return np.float32([int(h[i : i + 2], 16) for i in (0, 2, 4)])


def mix(a, b, k):
    return a * (1 - k[:, None]) + np.asarray(b, np.float32) * k[:, None]


def leggi(p):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if LATO:
        im = cv2.resize(im, (LATO, LATO), interpolation=cv2.INTER_AREA)
    return im[..., ::-1].astype(np.float32)


bc, nm, rm = leggi(BC), leggi(NM), leggi(RM)
t = Texel(GLB, bc.shape[0])
P, N, m = t.P.astype(np.float32), t.N.astype(np.float32), t.mesh
c = bc[t.yy, t.xx]
print("texel", len(P), "ingombro", np.ptp(m.vertices, 0).round(2))

# ---------------------------------------------------------------- forma: asse del corpo, spine sporgenti
V, inv = np.unique(np.asarray(m.vertices).round(4), axis=0, return_inverse=True)
F = inv.ravel()[m.faces]
F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
w = trimesh.Trimesh(V, F, process=False)
E = w.edges_unique
A = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V),) * 2)
A = A + A.T
L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
S = V.copy()
for _ in range(14):  # poche passate: restano solo le punte strette, non gli arti
    S = 0.5 * S + 0.5 * (L @ S)
sporge = ((V - S) * w.vertex_normals).sum(1)
for _ in range(2):
    sporge = 0.5 * sporge + 0.5 * (L @ sporge)
kv = cKDTree(V)
d, i = kv.query(P, k=3, workers=-1)
q = (1 / (d + 1e-3)).astype(np.float32)
q /= q.sum(1, keepdims=True)
vicini, peso = i, q
sp = (sporge.astype(np.float32)[i] * q).sum(1)
z = P[:, 2]
zmax, zmin = V[:, 2].max(), V[:, 2].min()
fr = (zmax - z) / (zmax - zmin)  # 0 muso, 1 punta della coda
print("sporgenza", np.percentile(sp, [1, 25, 50, 75, 95, 99]).round(3))

lum = c.mean(1)
testa = fr < 0.24

# ---------------------------------------------------------------- testa: denti, barbigli, interno della bocca
fv = (zmax - V[:, 2]) / (zmax - zmin)
nv = w.vertex_normals
bvh = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist())
spess, chiuso = np.ones(len(V)), np.zeros(len(V))
for k in np.flatnonzero(fv < 0.24):
    dentro, fuori = [], 0
    for j in range(7):
        giro = rng.normal(size=3) * (0.35 if j else 0)
        q = -nv[k] + giro
        colpo = bvh.ray_cast(Vector(V[k] - nv[k] * 0.002), Vector(q / np.linalg.norm(q)))[3]
        dentro.append(1.0 if colpo is None else min(colpo, 1.0))
        q = nv[k] + giro * 2
        colpo = bvh.ray_cast(Vector(V[k] + nv[k] * 0.004), Vector(q / np.linalg.norm(q)))[3]
        fuori += colpo is not None and colpo < 1.6
    spess[k], chiuso[k] = np.median(dentro), fuori / 7
spess = 0.5 * spess + 0.5 * (L @ spess)
chiuso = L @ (L @ chiuso)
sottile = spess < 0.19
e = E[sottile[E[:, 0]] & sottile[E[:, 1]]]
_, parte = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V),) * 2), False)
dente_v, barba_v = np.zeros(len(V)), np.zeros(len(V))
for q in np.unique(parte[sottile]):
    k = np.flatnonzero((parte == q) & sottile)
    alto, basso = V[k, 1].max(), V[k, 1].min()
    if len(k) < 20 or basso > 3.3 or fv[k].max() > 0.10:  # granelli, narici, creste; piu' indietro artigli e frange della gola
        continue
    (barba_v if alto - basso > 0.55 or alto < 1.8 else dente_v)[k] = 1
print("denti", int(dente_v.sum()), "barbigli", int(barba_v.sum()), "vertici")
narice_v = st(0.45, 0.75, chiuso) * (fv < 0.05) * (V[:, 1] > 3.3)
bocca_v = st(0.34, 0.56, chiuso) * (V[:, 1] < 3.3) * (fv < 0.23) * (np.abs(V[:, 0]) < 0.62) * (1 - barba_v)
# gola e creste delle gengive: guardano verso l'apertura e i raggi escono, ma sono bocca. L'esterno guarda in fuori o in giu'
fondo = (np.abs(V[:, 0]) < 0.50) & (V[:, 1] > 2.0) & (V[:, 1] < 3.2) & (fv > 0.018) & (fv < 0.2) & (barba_v == 0)
verso = np.maximum(-nv[:, 0] * np.sign(V[:, 0]), nv[:, 2] * (fv > 0.09))
bocca_v = np.maximum(bocca_v, fondo * st(0.05, 0.3, verso) * st(0.08, 0.2, chiuso))
bocca_v *= st(0.55, 0.25, nv[:, 0] * np.sign(V[:, 0]))  # le guance dietro i barbigli guardano in fuori: non sono bocca
# i fianchi della lingua guardano in fuori come le guance, ma sono chiusi fra le mandibole
lingua = (np.abs(V[:, 0]) < 0.42) & (V[:, 1] > 2.0) & (V[:, 1] < 3.2) & (fv > 0.018) & (fv < 0.2) & (barba_v == 0)
bocca_v = np.maximum(bocca_v, lingua * st(0.36, 0.55, chiuso))
punta_lingua = lingua & (np.abs(V[:, 0]) < 0.25) & (fv > 0.022) & (fv < 0.06) & (V[:, 1] > 2.04) & (V[:, 1] < 2.6)
bocca_v = np.maximum(bocca_v, punta_lingua * st(0.15, 0.30, chiuso))


def sui_texel(v):
    return (v.astype(np.float32)[vicini] * peso).sum(1)


def stesso_lato(v):
    """Come sui_texel, ma solo dai vertici che guardano dalla stessa parte: il barbiglio non sporca il labbro che sfiora."""
    p = peso * (np.einsum("ijk,ik->ij", nv[vicini].astype(np.float32), N) > 0.2) + 1e-6 * peso
    return (v.astype(np.float32)[vicini] * p).sum(1) / p.sum(1)


dente, barba = st(0.25, 0.50, sui_texel(dente_v)), st(0.15, 0.40, stesso_lato(L @ barba_v))
bocca = sui_texel(bocca_v) * (1 - dente)
# il labbro sotto i barbigli e' chiuso dal barbiglio che lo sfiora, ma non e' bocca
labbro = st(0.1, 0.35, N[:, 0] * np.sign(P[:, 0])) * st(0.36, 0.40, np.abs(P[:, 0])) * st(0.54, 0.51, np.abs(P[:, 0]))
labbro = labbro * st(1.95, 2.0, P[:, 1]) * st(2.62, 2.55, P[:, 1]) * st(0.10, 0.09, fr)
bocca = bocca * (1 - labbro)

# ---------------------------------------------------------------- semi delle squame
def misura(p):
    """Diametro in metri della squama in quel punto."""
    f = (zmax - p[:, 2]) / (zmax - zmin)
    s = np.interp(f, [0, 0.05, 0.12, 0.19, 0.26, 0.40, 0.70, 0.90, 1], [0.05, 0.065, 0.085, 0.11, 0.15, 0.18, 0.18, 0.12, 0.08])
    zampa = (np.abs(p[:, 0]) > 1.05) & (f > 0.25) & (f < 0.65)
    s = np.where(zampa, np.interp(p[:, 1], [0, 0.35, 0.9, 1.8], [0.055, 0.075, 0.11, 0.15]), s)
    return s


CAND = 900_000
pts, fi = trimesh.sample.sample_surface(m, CAND, seed=5)
nn = m.face_normals[fi]
ventre_c = (nn[:, 1] < -0.45) & (np.abs(pts[:, 0]) < 1.15) & ((zmax - pts[:, 2]) / (zmax - zmin) > 0.09)
s = misura(pts)
# piastre del ventre: file trasversali regolari
passo = 0.34
riga = np.round(pts[:, 2] / passo)
larg = 0.52
col = np.round(pts[:, 0] / larg)
su_griglia = (np.abs(pts[:, 2] / passo - riga) < 0.06) & (np.abs(pts[:, 0] / larg - col) < 0.06)
tieni = np.where(ventre_c, su_griglia, True)
pts, s, vc = pts[tieni], np.where(ventre_c, 0.40, s)[tieni], ventre_c[tieni]
griglia, semi, sm = {}, [], []
CELL = 0.2
for k in range(len(pts)):
    p, r = pts[k], s[k] * (0.82 if not vc[k] else 0.75)
    a = tuple((p // CELL).astype(int))
    n_ = int(np.ceil(r / CELL))
    if any(((p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - zz) ** 2) < r * r for ix in range(a[0] - n_, a[0] + n_ + 1) for iy in range(a[1] - n_, a[1] + n_ + 1)
           for iz in range(a[2] - n_, a[2] + n_ + 1) for x, y, zz in griglia.get((ix, iy, iz), ())):
        continue
    griglia.setdefault(a, []).append(tuple(p))
    semi.append(p)
    sm.append(s[k])
semi, sm = np.array(semi), np.array(sm)
print("squame", len(semi))
ks = cKDTree(semi)
d, i = ks.query(P, k=2, workers=-1)
taglia = sm[i[:, 0]]
bordo = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(semi[i[:, 1]] - semi[i[:, 0]], axis=1) + 1e-6) / taglia  # distanza dal confine
caso = rng.random(len(semi))[i[:, 0]]
cupola = 1 - np.clip(d[:, 0] / taglia, 0, 1) ** 2

# dove le squame non ci sono: bocca, denti, artigli, spine, barbigli, pinna
spina = st(0.030, 0.055, sp) * (P[:, 1] > 0.9 - 1.5 * np.clip(fr - 0.55, 0, 1))
artiglio = st(0.30, 0.18, P[:, 1]) * st(0.02, 0.035, sp) * (np.abs(P[:, 0]) > 0.9)
pinna = st(0.80, 0.86, fr) * st(0.55, 0.75, np.abs(N[:, 0])) * st(0.01, 0.0, np.abs(P[:, 0]) - 0.16)
liscio = np.clip(np.maximum.reduce([bocca, spina * 0.85, artiglio, barba, dente, pinna * 0.8]), 0, 1)
forza = 1 - liscio
rilievo = (0.72 * st(0.0, 0.17, bordo) + 0.28 * cupola) * taglia * 0.10 * forza

# ---------------------------------------------------------------- normal map
lato = bc.shape[0]
H, X = np.zeros((lato, lato), np.float32), np.zeros((lato, lato, 3), np.float32)
H[t.yy, t.xx], X[t.yy, t.xx] = rilievo, P
C = t.coperto.astype(np.float32)


def deriva(im, asse):
    a, b = np.roll(im, -1, asse), np.roll(im, 1, asse)
    ka, kb = np.roll(C, -1, asse), np.roll(C, 1, asse)
    if im.ndim == 3:
        ka, kb = ka[..., None], kb[..., None]
    qui = im
    a, b = np.where(ka > 0, a, qui), np.where(kb > 0, b, qui)
    return (a - b) / np.maximum(ka + kb, 1)


pu, pv = np.linalg.norm(deriva(X, 1), axis=2), np.linalg.norm(deriva(X, 0), axis=2)
su = np.clip(deriva(H, 1) / np.maximum(pu, 1e-4), -1.1, 1.1)[t.yy, t.xx]
sv = np.clip(-deriva(H, 0) / np.maximum(pv, 1e-4), -1.1, 1.1)[t.yy, t.xx]
print("metri per texel", np.median(pu[t.yy, t.xx]).round(5))
n0 = nm[t.yy, t.xx] / 127.5 - 1
# dove un'altra parte sfiora la pelle (barbigli, denti) la base ha normali sbagliate, anche rovesciate: si torna al piano
n0 = mix(np.tile(np.float32([0, 0, 1]), (len(n0), 1)), n0, st(0.80, 0.93, n0[:, 2]))
n0[:, 2] = np.maximum(n0[:, 2], 0.05)
n1 = np.stack([n0[:, 0] / n0[:, 2] - su, n0[:, 1] / n0[:, 2] - sv, np.ones(len(P))], 1)
n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
nm[t.yy, t.xx] = (n1 + 1) * 127.5

# ---------------------------------------------------------------- colore
def sfoca(val, sigma):
    a = np.zeros((lato, lato), np.float32)
    a[t.yy, t.xx] = val
    return (cv2.GaussianBlur(a, (0, 0), sigma) / np.maximum(cv2.GaussianBlur(C, (0, 0), sigma), 1e-3))[t.yy, t.xx]


def rumore(freq, seme):
    """Rumore morbido nello spazio, senza cuciture: somma di onde in direzioni a caso."""
    r = np.random.default_rng(seme)
    k = r.normal(size=(14, 3))
    k *= (freq * r.uniform(0.6, 1.5, 14) / np.linalg.norm(k, axis=1))[:, None]
    f = r.uniform(0, 6.28, 14)
    v = (np.sin(V @ k.T + f).sum(1) / 2.65).astype(np.float32)  # le onde sono larghe: bastano i vertici
    return (v[vicini] * peso).sum(1)


detta = np.clip(lum / np.maximum(sfoca(lum, 45), 1), 0.6, 1.45) ** 0.85
n1_, n2_, n3_ = rumore(2.2, 1), rumore(6.0, 2), rumore(1.1, 3)
# ventre: la parte bassa di gola, pancia e coda; il confine segue le squame e non una riga
quota = np.interp(fr, [0.0, 0.12, 0.20, 0.30, 0.45, 0.62, 0.80, 1.0], [1.45, 1.70, 1.80, 1.55, 1.15, 0.95, 0.60, 0.15]) * (V[:, 1].max() / 4.5)
arto = np.maximum(st(0.17, 0.19, fr) * st(0.33, 0.31, fr), st(0.42, 0.45, fr) * st(0.60, 0.57, fr))
tronco = 1 - arto * np.maximum(st(0.95, 1.25, np.abs(P[:, 0])), st(1.05, 0.80, P[:, 1]) * st(0.45, 0.65, np.abs(P[:, 0])))
ventre = np.clip(st(0.25, -0.25, P[:, 1] - quota + 0.55 * N[:, 1] + 0.10 * n1_ + 0.16 * (caso - 0.5)), 0, 1) * tronco
verde, bruno, scuro, ocra, ocra2 = rgb("62613F"), rgb("5E4D37"), rgb("39382A"), rgb("A38A55"), rgb("76623C")
dorso = mix(np.tile(verde, (len(P), 1)), bruno, st(-0.5, 1.2, n1_ + 0.5 * n3_) * 0.65)
dorso = mix(dorso, scuro, st(0.55, 0.98, N[:, 1]) * 0.45 * (fr > 0.05))
pancia = mix(np.tile(ocra, (len(P), 1)), ocra2, st(-0.3, 1.3, n1_ - n3_) * 0.6)
pelle = mix(dorso, pancia, ventre)
pelle = mix(pelle, rgb("7C7750"), testa * st(0.23, 0.15, fr) * 0.45 * (1 - ventre))  # la testa e' un poco piu' chiara del corpo
# macchie a sanguisuga sui fianchi e sul collo
for lat in (1, -1):
    r = np.random.default_rng(20 + lat)
    for _ in range(34):
        z0 = zmax - (zmax - zmin) * r.uniform(0.20, 0.86)
        f0 = (zmax - z0) / (zmax - zmin)
        y0 = np.interp(f0, [0.2, 0.35, 0.6, 0.86], [2.6, 2.35, 2.0, 1.2]) + r.normal(0, 0.33)
        a, b, g = r.uniform(0.13, 0.30), r.uniform(0.055, 0.10), r.uniform(-0.5, 0.5)
        dentro = np.flatnonzero((np.abs(P[:, 2] - z0) < 0.45) & (np.abs(P[:, 1] - y0) < 0.45) & (P[:, 0] * lat > 0.1))
        dz, dy = P[dentro, 2] - z0, P[dentro, 1] - y0
        u_, v_ = dy * np.cos(g) + dz * np.sin(g), -dy * np.sin(g) + dz * np.cos(g)
        k = st(1.15, 0.85, np.hypot(u_ / a, v_ / b)) * st(0.95, 0.8, np.abs(N[dentro, 1]))
        pelle[dentro] = mix(pelle[dentro], rgb("2A2B20"), k * 0.85)
nuovo = pelle * detta[:, None]
nuovo *= (0.90 + 0.22 * caso)[:, None] ** forza[:, None]
nuovo *= (1 - forza * (0.34 - 0.10 * ventre) * st(0.09, 0.0, bordo))[:, None]
nuovo *= (1 + forza * 0.12 * (cupola - 0.6))[:, None]
# spine di corno: bruno con la punta chiara
corno = mix(np.tile(rgb("6E5B42"), (len(P), 1)), rgb("B79E78"), st(0.055, 0.11, sp)) * detta[:, None]
nuovo = mix(nuovo, corno, spina * (1 - ventre) * (fr > 0.13))
nuovo = mix(nuovo, rgb("2B2620") * np.float32(1), artiglio * 0.8)
# alghe sul dorso
alga = st(0.75, 1.25, n1_ * 0.65 + n2_ * 0.5) * (0.35 + 0.65 * st(0.0, 0.12, bordo)) * st(0.35, 0.75, N[:, 1]) * (fr > 0.16) * (fr < 0.8) * (1 - spina)
nuovo = mix(nuovo, rgb("5E6F33") * (0.85 + 0.3 * caso[:, None]) * detta[:, None], alga * 0.6)
# il giallo della febbre: punta del muso, labbra davanti e barbigli; sfuma nella pelle seguendo le squame
piano = detta[:, None] ** 0.45
bordo_g = z + 0.10 * n2_ + 0.12 * (caso - 0.5)
giallo = np.where(P[:, 1] > 2.75, st(8.85, 9.45, bordo_g), st(9.05, 9.40, bordo_g)) * (fr < 0.1)
mostarda = mix(np.tile(rgb("B18625"), (len(P), 1)), rgb("7E6322"), st(0.2, 1.2, n2_))
nuovo = mix(nuovo, mostarda * piano * (1 - 0.22 * st(0.09, 0.0, bordo) * (1 - barba))[:, None], giallo * 0.88)
nuovo = mix(nuovo, rgb("241B10"), sui_texel(narice_v))
punta = st(2.4, 1.5, P[:, 1])[:, None]
nuovo = mix(nuovo, (rgb("BC8E26") * (1 - punta) + rgb("85621F") * punta) * piano, barba)
# bocca: gengive e gola scure in fondo, lingua piu' chiara; denti avorio con la radice ambrata
gola = mix(np.tile(rgb("7E3A34"), (len(P), 1)), rgb("3A1412"), st(0.03, 0.15, fr))
nuovo = mix(nuovo, gola * piano * (1 + 0.10 * n2_)[:, None], bocca)
nuovo = mix(nuovo, mix(np.tile(rgb("DED1AC"), (len(P), 1)), rgb("A98A55"), st(0.14, 0.21, sui_texel(spess))) * piano, dente)
bc[t.yy, t.xx] = nuovo

ruv = np.clip(0.52 + 0.20 * st(0.13, 0.0, bordo) * forza + 0.08 * (caso - 0.5) + 0.25 * alga - 0.22 * bocca - 0.16 * dente - 0.08 * barba + 0.05 * spina, 0.3, 0.95)
rm[t.yy, t.xx] = (ruv * 255)[:, None]

os.makedirs(OUT, exist_ok=True)
for nome, im in (("BC", bc), ("N", nm), ("R", rm)):
    cv2.imwrite(os.path.join(OUT, f"T_Tarantasio_{nome}.png"), t.riempi(im).clip(0, 255).astype(np.uint8)[..., ::-1])
print("RESULT ok")
