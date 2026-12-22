"""Bordo liscio per denti, corna e spine colorati per facce: la linea fra avorio e pelle non segue piu' i triangoli ma la loro media locale.
Uso: bordi_avorio.py glb in.png out.png raggio luce_avorio "x0,x1,y0,y1,z0,z1" (riquadro in metri, y in alto, z davanti)"""
import sys, os, numpy as np, cv2; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
G, IN, OUT, R, LU = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]); b = [float(v) for v in sys.argv[6].split(",")]
im = cv2.imread(IN).astype(np.float32); t = Texel(G, im.shape[0]); P = t.P; I = np.nonzero(np.all([(P[:, k] > b[2 * k]) & (P[:, k] < b[2 * k + 1]) for k in range(3)], 0))[0]; p = P[I]; c = im[t.yy[I], t.xx[I]]; N = t.N[I]
A = c.mean(1) > LU; s = np.arange(0, len(I), 5); T = cKDTree(p[s]); d = cKDTree(p[A][::5]).query(p, distance_upper_bound=2.5 * R, workers=-1)[0]; e = cKDTree(p[~A][::5]).query(p, distance_upper_bound=2.5 * R, workers=-1)[0]; Z = np.nonzero(np.isfinite(d) & np.isfinite(e))[0]; print("bordo", len(Z), "di", len(I))
q, k = T.query(p[Z], k=60, distance_upper_bound=2 * R, workers=-1); ok = np.isfinite(q); k = np.where(ok, k, 0); w = np.exp(-(np.where(ok, q, 9) / R) ** 2) * ok * np.clip((N[Z][:, None] * N[s][k]).sum(-1) + .3, 0, 1); a = A[s][k]; cs = c[s][k]
f = (w * a).sum(1) / np.maximum(w.sum(1), 1e-9); f = np.clip((f - .42) / .16, 0, 1); f = f * f * (3 - 2 * f)
def media(m, altro): v = w * m; S = v.sum(1); r = (cs * v[..., None]).sum(1) / np.maximum(S, 1e-9)[:, None]; return np.where(S[:, None] > 1e-4, r, altro)
o = c[Z]; chiaro = np.where(A[Z][:, None], o, media(a, o)); scuro = np.where(~A[Z][:, None], o, media(~a, o)); c[Z] = scuro * (1 - f[:, None]) + chiaro * f[:, None]
im[t.yy[I], t.xx[I]] = c; cv2.imwrite(OUT, t.riempi(im).clip(0, 255).astype(np.uint8))
