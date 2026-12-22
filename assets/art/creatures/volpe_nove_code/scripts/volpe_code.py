"""Code della volpe: toglie le righe ruggine sbavate dal corpo sui bordi delle code, con il colore del pelo vicino. Uso: volpe_code.py glb in.png out.png"""
import sys, numpy as np, cv2; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); P = t.P; c = im[t.yy, t.xx]
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
I = np.nonzero((P[:, 1] > .575) & (P[:, 2] < -.34) | (np.abs(P[:, 0]) > .155) & (P[:, 1] > .40) & (P[:, 2] < -.30) | (P[:, 1] > .60) & (P[:, 2] < -.30) | (P[:, 1] > .53) & (P[:, 2] < -.43))[0]; p, q = P[I], c[I]; b, g, r = q.T; sat = (r - b) / (r + 1); hue = (g - b) / (r - b + 1e-3)   # oro ~.6, ruggine ~.3
m = st(.08, .16, sat) * st(.50, .40, hue); print("code", len(I), "ruggine", (m > .5).mean())
B = np.nonzero(m < .02)[0]; B = B[np.random.default_rng(0).permutation(len(B))[:60000]]; tr = cKDTree(p[B]); J = np.nonzero(m > 0)[0]; _, k = tr.query(p[J], 60, workers=2); vic = np.median(q[B][k], 1)
o = q.copy(); mj = m[J, None]; o[J] = q[J] * (1 - mj) + (vic + (q[J] - q[J].mean()) * .04) * mj; c2 = c.copy(); c2[I] = o; im[t.yy, t.xx] = c2; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
