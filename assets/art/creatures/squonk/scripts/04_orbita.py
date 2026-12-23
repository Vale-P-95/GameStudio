"""Toglie le lacrime solide e svuota l'orbita: V nuovo, maschere di ridipintura."""

import os, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)
W = sys.argv[-1]  # cartella di lavoro
GLB = os.path.join(REPO, "assets/art/creatures/squonk/squonk.glb")

import bpy, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

z = np.load(W + "/base.npz")
V, F = z["V"].astype(float), z["F"]
P = V[F].mean(1)
N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
t = BVHTree.FromPolygons(V.tolist(), F.tolist())


def hits(p, d, L):
    out = []
    o = Vector(p) + Vector(d) * 2e-5
    go = 0
    while go < L:
        h, n, i, dist = t.ray_cast(o, Vector(d), L - go)
        if h is None:
            break
        go += dist + 2e-5
        out.append((go, h, N[i], i))
        o = h + Vector(d) * 2e-5
    return out


R = []
newV = V.copy()
strand = np.zeros(len(V), bool)
for s in (1, -1):
    a = np.radians(20) * s
    d = np.array([-np.sin(a), np.cos(a), 0])  # verso dentro la guancia
    ax = V[:, 0] * s
    I = np.nonzero((ax > 0.028) & (ax < 0.052) & (V[:, 2] > 0.074) & (V[:, 2] < 0.1285) & (V[:, 1] < -0.12))[0]
    for i in I:
        fr = [h for h in hits(V[i], d, 0.028) if h[2] @ d < -0.05]
        if fr:
            strand[i] = True
            h = fr[-1]
            newV[i] = np.array(h[1]) + d * 0.0008
    print("filo", s, strand[I].sum(), "z", V[I][strand[I]][:, 2].min(), V[I][strand[I]][:, 2].max())
np.savez(W + "/v1.npz", V=newV, strand=strand)
import cv2
import scipy.sparse as sp

_, w = np.unique(np.round(V, 5), axis=0, return_inverse=True)
w = w.ravel()
n = w.max() + 1
G = w[F]
first = np.zeros(n, int)
first[w] = np.arange(len(V))
Q = newV[first]
S = np.zeros(n, bool)
S[w] = strand
tutti = strand[F].all(1)
keep = ~tutti
E = np.concatenate([G[keep][:, [0, 1]], G[keep][:, [1, 2]], G[keep][:, [2, 0]]])
A = sp.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr()
A.data[:] = 1
D = np.asarray(A.sum(1)).ravel().clip(1)
Q[S] += 0
st_ = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
ax = np.abs(Q[:, 0])
# borsa sotto l'occhio liscia, senza il gradino della lacrima
m = st_(0.029, 0.034, ax) * st_(0.049, 0.045, ax) * st_(0.1125, 0.117, Q[:, 2]) * st_(0.1295, 0.1268, Q[:, 2]) * (Q[:, 1] < -0.13)
for k in range(60):
    Q = Q + (0.6 * m)[:, None] * (A @ Q / D[:, None] - Q)
poly = np.array(
    [
        (17.5, 139),
        (18.2, 146),
        (21, 147.2),
        (27, 144.8),
        (33, 141.3),
        (39, 137.8),
        (44, 134.9),
        (43.4, 131),
        (40.4, 128.4),
        (36, 127.2),
        (31, 127.8),
        (26, 129.3),
        (21, 132.8),
    ],
    np.float32,
)
rim = (
    np.array(
        [
            (16.8, 137.5),
            (17.2, 146.5),
            (20.5, 149),
            (27, 146.4),
            (33, 143.1),
            (39, 139.8),
            (45, 136),
            (45.2, 130.5),
            (41, 126.6),
            (36, 125.6),
            (30.5, 126.4),
            (25, 128),
            (20, 131.8),
        ]
    )
    * 1e-3
)
t2 = BVHTree.FromPolygons(V.tolist(), F.tolist())
eyes = []
fr = np.array(
    [
        t2.ray_cast(Vector((s * x, -0.4, zz)), Vector((0, 1, 0)))[1][1] * 0 + t2.ray_cast(Vector((s * x, -0.4, zz)), Vector((0, 1, 0)))[0][1]
        for s in (1, -1)
        for x, zz in rim
    ]
).reshape(2, -1)
print("ORLO", (fr * 1000).round(1))
yy = fr.mean(0)
X = np.c_[rim[:, 0], yy, rim[:, 1]]
from scipy.optimize import least_squares

az = np.radians(28)
fwd = np.array([np.sin(az), -np.cos(az), 0.0])
Rb = 0.0172
f = lambda c: np.linalg.norm(X - c, axis=1) - (Rb + 0.0006)
r = least_squares(f, X.mean(0) - fwd * 0.012, loss="soft_l1", f_scale=0.001)
c = r.x
print("BULBO", c.round(4), "scarto mm", (r.fun * 1000).round(2) if 0 else (f(c) * 1000).round(2))
# svuota l'orbita: tutto cio' che dentro il taglio sta davanti al bulbo arretra
u = np.c_[np.abs(Q[:, 0]), Q[:, 2]] * 1000
dd = np.array([cv2.pointPolygonTest(poly, (float(a), float(b)), True) for a, b in u])
vis = Q[:, 1] < -0.12
k = (dd > -0.3) & vis
for i in np.nonzero(k)[0]:
    cc = c * np.array([np.sign(Q[i, 0]), 1, 1])
    q = Q[i] - cc
    l = np.linalg.norm(q)
    goal = Rb - 0.0045 * st_(-0.3, 1.6, dd[i]) - 0.0002
    if l > goal:
        Q[i] = cc + q / l * goal
print("orbita", k.sum())
np.savez(W + "/v2.npz", V=Q[w], keep=keep, c=c, Rb=Rb, strand=strand, rim=X)
