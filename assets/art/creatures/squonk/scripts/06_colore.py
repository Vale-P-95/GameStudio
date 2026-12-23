"""Ridipinge le zone toccate (lacrime bianche, parti mai cotte), scalda la pelle, disegna occhi e palpebre."""

import os, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)
W = sys.argv[-1]  # cartella di lavoro

import sys, json, numpy as np, cv2

sys.path.insert(0, os.path.join(REPO, "tools", "creature_pipeline"))
from texel import Texel, liscio
from scipy.spatial import cKDTree

n = 4096
rng = np.random.default_rng(7)
t = Texel(W + "/corpo.glb", n)
P = np.c_[t.P[:, 0], -t.P[:, 2], t.P[:, 1]]
N = np.c_[t.N[:, 0], -t.N[:, 2], t.N[:, 1]]  # assi di Blender
B = cv2.imread(W + "/T_Squonk_BC.png").astype(np.float32)
R = cv2.imread(W + "/T_Squonk_AO-T_.png").astype(np.float32)
Z = cv2.imread(W + "/T_Squonk_N.png").astype(np.float32)
c = B[t.yy, t.xx]
orm = R[t.yy, t.xx]
nor = Z[t.yy, t.xx]
print("ORM medi (b,g,r)", orm.mean(0), "texel", len(c))
ax = np.abs(P[:, 0])
lum = c.mean(1)
viso = P[:, 1] < -0.12
blu = (
    (c[:, 0] > c[:, 2] * 0.93)
    & (lum > 70)
    & viso
    & (ax > 0.012)
    & (ax < 0.056)
    & (P[:, 2] > 0.07)
    & (P[:, 2] < 0.142)
    & ((ax > 0.0285) | (np.hypot((ax - 0.031) / 0.0150, (P[:, 2] - 0.1375 + (ax - 0.031) * 0.34) / 0.0118) < 1.12))
)
u = np.c_[ax, P[:, 2]] * 1000
occhio = viso & (np.hypot((ax - 0.031) / 0.0150, (P[:, 2] - 0.1375 + (ax - 0.031) * 0.34) / 0.0118) < 1.08) & (P[:, 1] < -0.15)
orecchio = (ax > 0.045) & (P[:, 1] > -0.2) & (P[:, 1] < -0.08) & (P[:, 2] > 0.11) & (P[:, 2] < 0.2)
nero = orecchio & (lum < 48)
sat = (c.max(1) - c.min(1)) / c.max(1).clip(1)
grigi = viso & ~occhio & (sat < 0.13) & (P[:, 2] < 0.108) & (P[:, 2] > 0.085) & (ax < 0.034) & (lum < 150)


# dilata le maschere nello spazio 3D
def allarga(m, r):
    if not m.any():
        return m
    tr = cKDTree(P[m][::3])
    d, _ = tr.query(P, distance_upper_bound=r)
    return d < r


gg_ = allarga(grigi, 0.0005)
print("grigi", gg_.sum())
gb = allarga(blu, 0.0022) & (lum > 40) & ((ax > 0.0285) | (P[:, 2] < 0.12)) | blu
gn = allarga(nero, 0.0009)
ref = ax > 1
ref = gb | gn | gg_ | occhio
buoni = np.nonzero(~ref)[0]
buoni = buoni[rng.random(len(buoni)) < 0.25]
tr = cKDTree(P[buoni])


def cuci(m, k, rag, scuro):
    I = np.nonzero(m)[0]
    if not len(I):
        return
    for J in np.array_split(I, max(1, len(I) // 200000)):
        d, ix = tr.query(P[J], k=k, distance_upper_bound=rag)
        ok = np.isfinite(d)
        ix = np.where(ok, ix, 0)
        fac = np.clip((N[J][:, None] * N[buoni[ix]]).sum(-1), 0.05, 1)
        w = np.where(ok, fac / (d + 0.0012) ** 2, 0) + 1e-12
        w /= w.sum(1, keepdims=True)
        c[J] = (c[buoni[ix]] * w[..., None]).sum(1) * scuro
        orm[J] = (orm[buoni[ix]] * w[..., None]).sum(1)
        nor[J] = (255, 128, 128)


print("bianchi", gb.sum(), "neri", gn.sum())
cuci(gn, 24, 0.03, 0.62)
cuci(gg_, 40, 0.012, 0.8)
cuci(gb | occhio, 160, 0.022, 1.0)
# schegge chiare nelle pieghe del volto: texel molto piu' chiari dei vicini nello spazio 3D prendono la mediana dei vicini
Z_ = np.nonzero(viso & ~occhio)[0]
camp = Z_[rng.random(len(Z_)) < 0.12]
trk = cKDTree(P[camp])
lc = c[camp].mean(1)
tot = 0
for giro_ in range(2):
    lc = c[camp].mean(1)
    for J in np.array_split(Z_, max(1, len(Z_) // 300000)):
        ix = trk.query(P[J], k=48, distance_upper_bound=0.0045)[1]
        ix = np.where(ix < len(camp), ix, 0)
        md = np.median(lc[ix], 1)
        q_ = np.nonzero(c[J].mean(1) > md + 13)[0]
        c[J[q_]] = np.median(c[camp[ix[q_]]], axis=1)
        tot += len(q_)
print("schegge", tot)
# buchi neri nelle pieghe di fianchi e pancia: texel molto piu' scuri dei vicini, mai cotti dalla base
Z_ = np.nonzero(~viso & (P[:, 2] > 0.02) & (P[:, 1] < 0.13))[0]
camp = Z_[rng.random(len(Z_)) < 0.03]
trk = cKDTree(P[camp])
lc = c[camp].mean(1)
tot = 0
for J in np.array_split(Z_, max(1, len(Z_) // 300000)):
    ix = trk.query(P[J], k=40, distance_upper_bound=0.012)[1]
    ix = np.where(ix < len(camp), ix, 0)
    up = np.percentile(lc[ix], 65, axis=1)
    q_ = np.nonzero(c[J].mean(1) < up * 0.55)[0]
    c[J[q_]] = np.percentile(c[camp[ix[q_]]], 65, axis=1) * 0.72
    tot += len(q_)
print("buchi", tot)
# grana della pelle sulle toppe
g = cv2.GaussianBlur(rng.normal(size=(1024, 1024)).astype(np.float32), (0, 0), 2.2)
g /= g.std()
g2 = cv2.GaussianBlur(rng.normal(size=(1024, 1024)).astype(np.float32), (0, 0), 9)
g2 /= g2.std()
gr = (g * 2.4 + g2 * 2.6)[t.yy % 1024, t.xx % 1024]
m = gb | gn | occhio
c[m] += gr[m][:, None]
# orlo umido e arrossato attorno all'occhio, come nel concept
ell = np.hypot((ax - 0.031) / 0.0150, (P[:, 2] - 0.1375 + (ax - 0.031) * 0.34) / 0.0118)
ro = np.exp(-(((ell - 1.02) / 0.16) ** 2)) * liscio(P[:, 1], -0.135, -0.155)
c = c * (1 - 0.55 * ro[:, None]) + np.array([92, 84, 150]) * 0.55 * ro[:, None]
vi = np.exp(-(((ell - 1.5) / 0.35) ** 2)) * liscio(P[:, 1], -0.12, -0.145) * liscio(P[:, 2], 0.150, 0.124)
c *= 1 - 0.22 * vi[:, None] * np.array([0.8, 1.1, 0.95])
# rigagnolo: pelle lucida e appena piu' scura sotto la lacrima
x0 = 0.0365 + 0.0045 * np.sin((0.1268 - P[:, 2]) / 0.045 * 2.2)
bagn = np.exp(-(((ax - x0) / 0.0034) ** 2)) * liscio(P[:, 2], 0.078, 0.086) * liscio(P[:, 2], 0.13, 0.125) * viso
c *= 1 - 0.16 * bagn[:, None]
# resa verso il concept: piu' contrasto caldo sul dorso, rosa sotto le pieghe
hsv = cv2.cvtColor((c.clip(0, 255) / 255)[None].astype(np.float32), cv2.COLOR_BGR2HSV)[0]
basso = liscio(P[:, 2], 0.115, 0.05) * liscio(-N[:, 2], -0.35, 0.5)
hsv[:, 1] = np.clip(hsv[:, 1] * (1.12 + 0.25 * basso), 0, 1)
c = cv2.cvtColor(hsv[None], cv2.COLOR_HSV2BGR)[0] * 255
c *= np.array([0.86, 0.955, 1.06])
# conca dell'orecchio: la base la lascia quasi nera, e si vede quando alza il muso. Carne calda, piu' scura in fondo
lum = c.mean(1)
conca = orecchio * liscio(lum, 78, 34) * 0.8
fondo = 0.72 + 0.4 * liscio(lum, 12, 60)
c = c * (1 - conca[:, None]) + np.array([66, 74, 112]) * (fondo * conca)[:, None]
orm[:, 2] = np.maximum(orm[:, 2], 255 * 0.55 * (conca > 0.05))
print("conca", (conca > 0.05).sum())
print("media", c.mean(0))
# macchie d'oro (inchiostro d'oro del concept) sul dorso e sulle pieghe del collo
I = np.nonzero((N[:, 2] > 0.1) & (P[:, 2] > 0.12) & ~((P[:, 1] < -0.15) & (P[:, 2] < 0.17)))[0]
s = rng.choice(I, 70, replace=False)
trs = cKDTree(P[s])
d, k = trs.query(P)
ra = rng.uniform(0.0005, 0.0017, 70)[k] * (1 + 0.35 * np.sin(17 * np.arctan2(P[:, 0] - P[s][k][:, 0], P[:, 1] - P[s][k][:, 1]) / 6 + k))
go = liscio(d / ra, 1.1, 0.75) * 0.8
c = c * (1 - go[:, None]) + np.array([74, 158, 214]) * go[:, None]
rough = np.clip(orm[:, 1] / 255, 0, 1)
rough = 0.6 + 0.35 * rough
rough = rough * (1 - 0.7 * bagn) + 0.0 * bagn
rough = rough * (1 - 0.4 * go)
rough *= 1 - 0.35 * ro


# pelle a grani: rilievo fine nella normale e chiazze nel colore, meno sul volto
def grani(px, seme):
    r_ = np.random.default_rng(seed=seme)
    k = n // px
    j = r_.random((k, k, 2)).astype(np.float32)
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / px
    best = np.full((n, n), 9, np.float32)
    iy, ix = Y.astype(int), X.astype(int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            a_, b_ = iy + dy, ix + dx
            q_ = j[a_ % k, b_ % k]
            best = np.minimum(best, (a_ + q_[..., 0] - Y) ** 2 + (b_ + q_[..., 1] - X) ** 2)
    return 1 - np.sqrt(best)


H = cv2.GaussianBlur(grani(16, 1) * 0.7 + grani(8 * 5, 2) * 1.0, (0, 0), 1.6).astype(np.float32)
gx, gy = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3) / 8
zoc = P[:, 2] < 0.022
forza = (1 - 0.62 * liscio(P[:, 1], -0.13, -0.17)) * (~occhio) * (1 - 0.9 * zoc) * (1 - bagn)
k_ = 4.6 * forza
nn = nor[:, ::-1] / 127.5 - 1
nn[:, 0] -= gx[t.yy, t.xx] * k_
nn[:, 1] += gy[t.yy, t.xx] * k_
nn /= np.linalg.norm(nn, axis=1, keepdims=True)
nor = ((nn + 1) * 127.5)[:, ::-1]
c *= (1 + (H[t.yy, t.xx] - H.mean()) * 0.2 * forza)[:, None]
rough = np.clip(rough, 0, 1)
orm[:, 1] = rough * 255
orm[:, 0] = go * 140
for im, v, nm in ((B, c, "BC"), (R, orm, "ORM"), (Z, nor, "N")):
    im[t.yy, t.xx] = v.clip(0, 255)
    cv2.imwrite(W + f"/F_{nm}.png", t.riempi(im).clip(0, 255).round().astype(np.uint8))
# ---- occhi e palpebre
S = 1024
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
x = (xx + 0.5) / S * 2 - 1
y = 1 - (yy + 0.5) / S * 2
r = np.hypot(x, y)
a = np.arctan2(y, x)
L = lambda p, q, v: liscio(v, p, q)
th = r * 118
mix = lambda A, B_, k: A * (1 - k[..., None]) + np.asarray(B_, float) * k[..., None]
im = np.ones((S, S, 3)) * np.array([206, 206, 206.0])
im = mix(im, (168, 150, 150), L(48, 88, th) * 0.8)
# vene leggere
ven = np.zeros((S, S), np.float32)
for i in range(26):
    q = rng.uniform(0, 6.28)
    rr = 0.92
    for k in range(40):
        p0 = (int((rr * np.cos(q) + 1) * S / 2), int((1 - rr * np.sin(q)) * S / 2))
        q += rng.normal() * 0.03
        rr -= 0.013
        p1 = (int((rr * np.cos(q) + 1) * S / 2), int((1 - rr * np.sin(q)) * S / 2))
        cv2.line(ven, p0, p1, float(1 - k / 40), 1, cv2.LINE_AA)
im = mix(im, (120, 96, 190), cv2.GaussianBlur(ven, (0, 0), 1) * 0.45 * L(33, 50, th))
ri = 37.0
q = th / ri
f = np.sin(a * 61 + 3 * np.sin(a * 9)) * 0.5 + 0.5
f2 = np.sin(a * 23 + 2 * np.sin(a * 5) + 1) * 0.5 + 0.5
ir = np.array([26, 44, 72.0]) * (1 + 0.75 * (f * f2)[..., None] * L(0.45, 0.8, q)[..., None])
ir = ir * (1 + 0.75 * L(0.25, -0.9, y / (ri / 118))[..., None])
ir = mix(ir, (70, 120, 160), 0.45 * f * L(0.60, 0.74, q) * L(0.86, 0.74, q) * L(0.1, -0.7, y / (ri / 118)))
ir = mix(ir, (12, 16, 26), L(0.80, 0.99, q))
im = mix(im, ir, L(1.05, 0.97, q))
im = mix(im, (10, 8, 12), L(0.66, 0.58, q))
for hx, hy, hr, hk in ((-0.10, 0.155, 0.062, 1), (0.13, -0.02, 0.028, 0.8)):
    im = mix(im, (250, 252, 255), L(1.1, 0.85, np.hypot(x - hx, y - hy) / hr) * hk)
im *= (1 - 0.42 * L(-0.02, 0.3, y) * L(80, 40, th))[..., None]
h = np.zeros((S, S, 3))
lid = np.ones((S, S, 3)) * np.array([86, 84, 118.0])
gg = (g * 2 + g2 * 4)[:S, :S, None]
lid += gg
for half in (0, 1):
    v = np.clip(((1 - (yy + 0.5) / S) - 0.5 * (1 - half)) / 0.5, 0, 1) if half == 0 else np.clip((1 - (yy + 0.5) / S) / 0.5, 0, 1)
    M = (yy < S / 2) if half == 0 else (yy >= S / 2)
    b = lid.copy()
    b *= (1 - 0.35 * L(0.32, 0.10, v))[..., None]
    b = mix(b, (28, 22, 34), L(0.20, 0.12, v) * (0.95 if half == 0 else 0.4))
    for k in (0.3, 0.42, 0.56):
        b *= (1 - 0.16 * np.exp(-(((v - k - 0.02 * np.sin(x * 3.1 + k * 9)) / 0.012) ** 2)))[..., None]
    b = mix(b, (110, 104, 170), 0.5 * L(0.10, 0.04, v))
    h[M] = b[M]
cv2.imwrite(W + "/F_Eyes.png", np.hstack([im, h]).clip(0, 255).astype(np.uint8))
