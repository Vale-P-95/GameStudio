"""Orochi: il colletto rimasto dei colli vecchi diventa muschio, con lo stesso colore e la stessa grana del dorso. Uso: orochi_muschio.py corpo.glb BC.png curve.json out.png"""
import sys, os, json, numpy as np, cv2; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
CG, CT, CJ, OUT = sys.argv[1:5]; K = json.load(open(CJ))["colli"]; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
im = cv2.imread(CT).astype(np.float32); t = Texel(CG, im.shape[0]); P = np.c_[t.P[:, 0], -t.P[:, 2], t.P[:, 1]]; c = im[t.yy, t.xx]; w = np.zeros(len(P))
for e in K:
    A = np.array(e["ax"][0] if e["ax"] else e["J"], float); u = (np.array(e["ax"][1], float) if e["ax"] else np.array(e["intero"][4])) - A; u /= np.linalg.norm(u); q = P - A; a = q @ u; r = np.linalg.norm(q - a[:, None] * u, axis=1); w = np.maximum(w, st(-1.4, -.3, a) * st(3.6, 2.6, r) * (a < 3.2))
I = np.nonzero(w > .01)[0]; b, g, rr = c.T; M = np.nonzero((g - b > 45) & (g > 60) & (P[:, 2] > 8) & (w < .01))[0]; print("colletto", len(I), "muschio", len(M))
# stesso disegno del dorso: ogni punto del colletto legge il muschio di un punto traslato, a macchie coerenti
T = cKDTree(P[M][::3] * [1, 1, .35]); N = M[::3]; q = P[I].copy(); an = np.stack([q[:, 0] * .8, q[:, 1] * .8 + 3.0, np.full(len(I), 14.) + q[:, 2] * .4], 1) * [1, 1, .35]
d, k = T.query(an, k=3, workers=-1); col = c[N][k].mean(1); quota = st(9, 18, P[I, 2]); col *= (.86 + .22 * quota)[:, None] * np.array([1, 1, 1.0]); o = c.copy(); o[I] = c[I] * (1 - w[I, None]) + col * w[I, None]
im[t.yy, t.xx] = o; cv2.imwrite(OUT, t.riempi(im).clip(0, 255).astype(np.uint8))
