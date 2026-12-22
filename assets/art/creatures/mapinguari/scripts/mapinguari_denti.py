"""Mapinguari: ogni dente della bocca verticale ha un colore d'avorio continuo, scuro alla radice. I denti si riconoscono dalla forma (isole chiuse da
pieghe concave dentro la bocca), non dalle pennellate della base, che li lasciavano a schegge. Uso: mapinguari_denti.py glb in.png out.png"""
import sys, os, numpy as np, cv2, trimesh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); m = t.mesh; P = t.P; c = im[t.yy, t.xx]; o = c.copy(); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
u, inv = np.unique(np.asarray(m.vertices).round(5), axis=0, return_inverse=True); g = trimesh.Trimesh(u, inv.ravel()[m.faces], process=False); a, b = g.face_adjacency.T
fatti = np.zeros(len(P), bool); prese = []
sicuri = []
for soglia in (14, 8, 5):                                                                    # pieghe via via piu' dolci per i denti rimasti attaccati al labbro
    ok = g.face_adjacency_convex | (np.degrees(g.face_adjacency_angles) <= soglia); nc, l = connected_components(coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), (len(g.faces),) * 2), directed=False); L = l[t.F]
    ar = np.bincount(l, g.area_faces, minlength=nc); ce = np.stack([np.bincount(l, g.area_faces * g.triangles_center[:, k], minlength=nc) for k in range(3)], 1) / ar[:, None]
    for i in np.nonzero((ar > .004) & (ar < .022) & (np.abs(ce[:, 0]) < .11) & (ce[:, 1] > 1.6) & (ce[:, 1] < 3.3) & (ce[:, 2] > .2))[0]:
        if any(np.linalg.norm(ce[i] - q) < .05 and q[0] * ce[i, 0] > 0 for q in prese): continue
        J = np.nonzero(L == i)[0]; Q = P[J]
        if soglia < 14 and not (any(np.linalg.norm(ce[i] * [-1, 1, 1] - q) < .035 for q in sicuri) and np.ptp(Q[:, 1]) < .16): continue      # sotto i 14 gradi solo il gemello di un dente gia' trovato
        if len(J) < 400: continue
        ex = np.abs(Q[:, 0]).max() - np.abs(Q[:, 0]).min()
        if ex < .025: continue
        prese.append(ce[i]); r = (np.abs(Q[:, 0]) - np.quantile(np.abs(Q[:, 0]), .03)) / (np.quantile(np.abs(Q[:, 0]), .97) - np.quantile(np.abs(Q[:, 0]), .03)); r = np.clip(r, 0, 1)   # 0 = punta, verso il centro; 1 = radice nel labbro
        T = np.array([[142, 190, 214], [118, 166, 196], [70, 104, 140], [34, 46, 74]], np.float32); col = np.stack([np.interp(r, [0, .45, .8, 1], T[:, k]) for k in range(3)], 1); y = (Q[:, 1] - Q[:, 1].mean()) / (np.ptp(Q[:, 1]) + 1e-6); lu = c[J].mean(1)
        col *= (1 + .10 * y)[:, None]; o[J] = col; fatti[J] = True
        if soglia == 14: sicuri.append(ce[i])
print("denti", len(prese), [tuple(q.round(2)[:2]) for q in sorted(prese, key=lambda q: -q[1])])
# schegge d'avorio finite sul palato accanto ai denti: tornano scure
bocca = (np.abs(P[:, 0]) < .13) & (P[:, 1] > 2.0) & (P[:, 1] < 3.25) & ~fatti & (P[:, 2] > .3); d = cKDTree(P[fatti][::7]).query(P[bocca], distance_upper_bound=.05)[0]; K = np.nonzero(bocca)[0][np.isfinite(d)]; v = c[K]; caldo = st(14, 34, v[:, 2] - v[:, 0]) * st(50, 80, v[:, 2]) * (np.abs(P[K, 0]) < .115); o[K] = v * (1 - caldo[:, None]) + np.array([22, 20, 38]) * caldo[:, None]; print("schegge", caldo.sum())
im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
