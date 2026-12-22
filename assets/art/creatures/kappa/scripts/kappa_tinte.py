"""Kappa: via le macchie fuori materiale lasciate dalla base: verde sulle placche del guscio (il muschio resta), azzurro su braccia e gambe, verde acceso sotto la coda.
Uso: kappa_tinte.py glb in.png out.png"""
import sys, os, numpy as np, cv2, trimesh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); m = t.mesh; P = t.P; c = im[t.yy, t.xx]; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
u, inv = np.unique(np.asarray(m.vertices).round(5), axis=0, return_inverse=True); g = trimesh.Trimesh(u, inv.ravel()[m.faces], process=False); a, b = g.face_adjacency.T
ok = g.face_adjacency_convex | (np.degrees(g.face_adjacency_angles) <= 14); nc, l = connected_components(coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), (len(g.faces),) * 2), directed=False); L = l[t.F]; ar = np.bincount(l, g.area_faces, minlength=nc)
pelle = l[np.argmin(np.linalg.norm(g.triangles_center - [0, .70, .80], axis=1))]; B, G, R = c.T; lum = c.mean(1)
bruno = np.isin(L, np.unique(L[(P[:, 2] < .1) & (R > G * 1.25) & (lum > 25)][::50])); cont = np.bincount(L, minlength=nc); qb = np.bincount(L, (R > G * 1.12).astype(float), minlength=nc) / np.maximum(cont, 1)
sopra = (P[:, 1] > .30) & (P[:, 2] < .22); guscio = (L != pelle) & sopra & (ar[L] > .008) & (qb[L] > .30) & (np.hypot(P[:, 0], 0) > -1); [print(i, ar[i].round(3), qb[i].round(2), P[L == i].mean(0).round(2)) for i in np.unique(L[guscio])]; print("guscio", guscio.sum(), "bruno medio", qb[np.unique(L[guscio])][:12].round(2))
muschio = st(26, 40, G - B) * st(55, 72, G); f = guscio * st(-2, 12, G - R) * (1 - muschio)                       # verde spento sulle placche -> bruno alla stessa luce
n = lum[:, None] * np.float32([.70, .98, 1.32]); o = c * (1 - f[:, None]) + n * f[:, None]
az = ~((L != pelle) & sopra) * st(-16, 2, B - G) * (P[:, 1] < .80) * (lum > 18); v = lum[:, None] * np.float32([.86, 1.22, .92]); o = o * (1 - az[:, None]) + v * az[:, None]
ac = (~guscio) * st(26, 46, G - np.maximum(R, B)) * st(85, 110, lum) * (P[:, 2] < -.1); v = lum[:, None] * np.float32([.78, 1.14, .92]) * .85; o = o * (1 - ac[:, None]) + v * ac[:, None]; print("verde", (f > .5).sum(), "azzurro", (az > .5).sum(), "acceso", (ac > .5).sum())
im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
