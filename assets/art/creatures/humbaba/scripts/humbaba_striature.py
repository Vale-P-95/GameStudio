"""Ḫumbaba: toglie dalla pelle le righe gialle degli anelli di luce, rimaste dipinte dalla base (gli splendori veri sono oggetti a parte), e schiarisce
le ombre troppo chiuse del corpo. Uso: humbaba_striature.py glb in.png out.png"""
import sys, os, numpy as np, cv2; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); P = t.P; c = im[t.yy, t.xx]; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
for giro in range(3):                                                      # le righe larghe si consumano dai bordi
    lum = c.mean(1); viso = (P[:, 1] > 3.35) & (P[:, 2] > .35) & (np.abs(P[:, 0]) < .55); gonna = (P[:, 1] > 1.0) & (P[:, 1] < 2.25) & (np.abs(P[:, 0]) < .85); s = np.arange(0, len(P), 40); T = cKDTree(P[s]); med = np.empty_like(c)
    for a in range(0, len(P), 400000): d, k = T.query(P[a:a + 400000], k=60, distance_upper_bound=.16, workers=-1); k = np.where(np.isfinite(d), k, np.where(np.isfinite(d[:, :1]), k[:, :1], 0)); med[a:a + 400000] = np.quantile(c[s][k], .35, axis=1)
    ecc = (c[:, 2] - c[:, 0]) - (med[:, 2] - med[:, 0]); verde = c[:, 1] > c[:, 2] * .97
    r = np.where(gonna, st(30, 46, ecc) * st(20, 34, lum - med.mean(1)), st(18, 32, ecc) * st(9, 20, lum - med.mean(1))) * (c[:, 1] > c[:, 0] * 1.18) * ~viso * ~verde; r = np.maximum(r, st(30, 48, c[:, 2] - c[:, 1]) * (np.abs(P[:, 0] - .02) < .16) * (P[:, 1] > 1.35) * (P[:, 1] < 1.95) * (P[:, 2] > .1)); J = np.nonzero(r > .5)[0]; print("striature", len(J), "di", len(P))
    d = cKDTree(P[J][::3]).query(P, distance_upper_bound=.03, workers=-1)[0]; r = np.maximum(r, st(.028, .010, np.where(np.isfinite(d), d, 9)) * ~viso); buoni = np.nonzero((r < .02))[0][::25]; I = np.nonzero(r > .02)[0]
    q, k = cKDTree(P[buoni]).query(P[I], k=16, workers=-1); w = 1 / (q + .004); n = (c[buoni][k] * w[..., None]).sum(1) / w.sum(1, keepdims=True); o = c.copy(); g = np.clip(lum[I] / np.maximum(med[I].mean(1), 1), .9, 1.12)[:, None] ** .3; o[I] = c[I] * (1 - r[I, None]) + n * g * r[I, None]
    c = o
o = np.where(viso[:, None], o, 255 * (o / 255) ** .86); im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
