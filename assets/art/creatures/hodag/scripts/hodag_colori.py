"""Denti, bocca, corna e spine dell'Hodag colorati secondo la geometria: le pieghe concave separano ogni dente e ogni spina dal corpo, quindi il
colore segue la forma e non le pennellate della base. Uso: hodag_colori.py glb in.png out.png"""
import sys, numpy as np, cv2, trimesh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); m = t.mesh; P = t.P; c = im[t.yy, t.xx]; o = c.copy(); rng = np.random.default_rng(2)
u, inv = np.unique(np.asarray(m.vertices).round(5), axis=0, return_inverse=True); g = trimesh.Trimesh(u, inv.ravel()[m.faces], process=False); a, b = g.face_adjacency.T
ok = g.face_adjacency_convex | (np.degrees(g.face_adjacency_angles) <= 8); nc, l = connected_components(coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), (len(g.faces),) * 2), directed=False); n = np.bincount(l); C = g.triangles_center; grande = n.argmax(); L = l[t.F]
cen = np.array([np.bincount(l, C[:, k]) / n for k in range(3)]).T; lo = np.full((nc, 3), 9e9); hi = -lo; np.minimum.at(lo, l, C); np.maximum.at(hi, l, C)
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda x, y, k: x * (1 - k[:, None]) + np.asarray(y, np.float32) * k[:, None]; lum = c.mean(1)
grana = cv2.GaussianBlur(rng.normal(size=im.shape[:2]).astype(np.float32), (0, 0), 2.5); grana = (grana / grana.std())[t.yy, t.xx]
ax, y, z = np.abs(cen).T[0], cen[:, 1], cen[:, 2]
den = np.nonzero((n >= 25) & (ax < .215) & (y > .955) & (y < 1.135) & (z > 2.62) & (np.arange(nc) != grande))[0]; print("denti", len(den))
bocca = (np.abs(P[:, 0]) < .26) & (P[:, 1] > .92) & (P[:, 1] < 1.20) & (P[:, 2] > 2.45); T = np.isin(L, den); td = cKDTree(P[T][::7]); I = np.nonzero(bocca & ~T)[0]; d = np.full(len(P), 9.); d[I] = td.query(P[I], workers=2)[0]
# pelle del muso al posto di denti e gengive dipinti sulle labbra
muso = (np.abs(P[:, 0]) < .3) & (P[:, 2] > 2.55) & (P[:, 1] > .85) & (P[:, 1] < 1.25) & (L == grande); rif = np.median(c[muso & (d > .12)], 0); print("pelle", rif)
J = np.nonzero(muso & (P[:, 1] > .90) & (P[:, 1] < 1.21))[0]; q = c[J]; sat = q.max(1) - q.min(1); err = np.abs(q - rif).max(1); k = st(14, 30, np.maximum(err, sat - 12)) * st(.16, .11, d[J]) * np.where((d[J] > .07) & (sat < 26), st(-14, -4, q.mean(1) - rif.mean()), 1)      # le narici restano scure; k = np.maximum(k, st(.075, .045, d[J])); o[J] = mix(q, rif * (1 + .035 * grana[J])[:, None], k)
s = np.nonzero(bocca & (L == grande))[0]; k = st(.018, .004, d[s]) * .55; o[s] = mix(o[s], [34, 32, 62], k)                               # gengiva appena scura alla radice
s = np.nonzero(bocca & ~T & (L != grande) & (n[L] < 120))[0]; o[s] = mix(np.tile(np.float32(rif * .93), (len(s), 1)), [26, 26, 58], st(.075, .055, d[s])) * (1 + .05 * grana[s])[:, None]        # fondo della bocca
for i in den:
    s = L == i; h = (P[s, 1] - lo[i, 1]) / (hi[i, 1] - lo[i, 1] + 1e-6); o[s] = mix(np.tile(np.float32([176, 214, 230]), (s.sum(), 1)), [84, 132, 172], st(.45, 0, h) * .75) * (1 + .025 * grana[s])[:, None]
# spine del dorso e corna: avorio pulito, punta bruna sulle lunghe; niente schegge chiare sul pelo attorno
sp = [i for i in np.nonzero((n >= 55) & (n < 2000) & (np.arange(nc) != grande))[0] if i not in set(den) and cen[i, 1] > .75 and not (cen[i, 2] > 2.2 and cen[i, 1] < 1.29) and np.median(lum[L == i]) > 88 and abs(cen[i, 0]) < .6]; print("spine", len(sp))
for i in sp:
    s = np.nonzero(L == i)[0]; p = P[s]; V = C[l == i]; bc = V.mean(0); f = np.isin(l, [grande]); e = V - bc; dirz = np.linalg.svd(e[:: max(1, len(e) // 400)], full_matrices=False)[2][0]; h = e @ dirz; r0 = np.linalg.norm(e[h < np.quantile(h, .2)] - e[h < np.quantile(h, .2)].mean(0), axis=1).mean(); r1 = np.linalg.norm(e[h > np.quantile(h, .8)] - e[h > np.quantile(h, .8)].mean(0), axis=1).mean()
    if r1 > r0: dirz = -dirz; h = -h
    x = ((p - bc) @ dirz - h.min()) / (np.ptp(h) + 1e-6); lungo = np.ptp(h); base = mix(np.tile(np.float32([150, 182, 204]), (len(s), 1)), [70, 92, 112], st(.22, 0, x) * .6); base = mix(base, [44, 60, 86], st(.55, .98, x) * (.85 if lungo > .22 else .35))
    q = c[s]; dett = np.clip((lum[s] - np.median(lum[s])) / 120, -.16, .12); o[s] = base * (1 + dett + .02 * grana[s])[:, None]
S = np.isin(L, sp); ts = cKDTree(P[S][::9]); I = np.nonzero((L == grande) & (P[:, 1] > .9) & (lum > 100))[0]; ds = ts.query(P[I], workers=2)[0]; q = c[I]; sat = q.max(1) - q.min(1); I = I[(ds < .06) & (sat < 62) & ~bocca[I]]
buio = np.nonzero((L == grande) & (P[:, 1] > .9) & (lum < 88))[0][::25]; vic = np.median(c[buio][cKDTree(P[buio]).query(P[I], 25, workers=2)[1]], 1); o[I] = mix(o[I], vic, st(100, 118, lum[I])); print("schegge", len(I))
im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
