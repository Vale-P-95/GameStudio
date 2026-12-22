"""Toglie i tasselli: isole UV piccole con un tono diverso da quello intorno prendono la media dei vicini nello spazio 3D, tenendo la loro grana.
Uso: tasselli.py glb in.png out.png [scarto minimo] [y minima]"""
import sys, os, numpy as np, cv2; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); m = t.mesh; F = m.faces; soglia = float(sys.argv[4]) if len(sys.argv) > 4 else 9; alt = m.bounds[1][1] - m.bounds[0][1]
e = np.sort(F[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); f = np.repeat(np.arange(len(F)), 3); s = np.lexsort(e.T); e, f = e[s], f[s]; q = (e[1:] == e[:-1]).all(1); nc, l = connected_components(coo_matrix((np.ones(q.sum()), (f[1:][q], f[:-1][q])), (len(F),) * 2), directed=False)
L = l[t.F]; n = np.bincount(L, minlength=nc); c = im[t.yy, t.xx]; P = t.P; o = c.copy(); T = cKDTree(P[::9]); Lr = L[::9]; cr = c[::9]; fatti = 0; piccole = np.nonzero((n > 25) & (n < 9000))[0]; ordine = np.argsort(L, kind="stable"); ini = np.r_[0, np.cumsum(n)]
for i in piccole:
    J = ordine[ini[i]:ini[i + 1]]; ce = P[J].mean(0); r = np.linalg.norm(P[J] - ce, axis=1).max() + .006 * alt
    if r > .05 * alt: continue
    k = np.array(T.query_ball_point(ce, r)); k = k[Lr[k] != i] if len(k) else k
    if len(k) < 30: continue
    v = cr[k]; mv = np.median(v, 0); d = c[J].mean(0) - mv
    if v.mean(1).std() < 16 and soglia < np.abs(d).max() < 90: o[J] = c[J] - d; fatti += 1
print("isole", nc, "piccole", len(piccole), "corrette", fatti); im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
