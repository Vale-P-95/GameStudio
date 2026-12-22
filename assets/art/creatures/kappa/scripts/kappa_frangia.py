"""Kappa: la frangia e la pelle sotto si separano per forma, non per colore. Le ciocche sono isole chiuse da pieghe concave; quello che la base aveva
dipinto di capelli sulla pelle (puntini e sbavature scure) o di pelle sulle ciocche torna del materiale giusto. Uso: kappa_frangia.py glb in.png occhi.json out.png"""
import sys, os, json, numpy as np, cv2, trimesh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); m = t.mesh; P = t.P; x, y, z = P.T; c = im[t.yy, t.xx]; o = c.copy(); lum = c.mean(1)
st = lambda a, b, q: (lambda k: k * k * (3 - 2 * k))(np.clip((q - a) / (b - a), 0, 1))
u, inv = np.unique(np.asarray(m.vertices).round(5), axis=0, return_inverse=True); g = trimesh.Trimesh(u, inv.ravel()[m.faces], process=False); a, b = g.face_adjacency.T
ok = g.face_adjacency_convex | (np.degrees(g.face_adjacency_angles) <= 14); nc, l = connected_components(coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), (len(g.faces),) * 2), directed=False)
ar = np.bincount(l, g.area_faces, minlength=nc); ce = np.stack([np.bincount(l, g.area_faces * g.triangles_center[:, k], minlength=nc) for k in range(3)], 1) / ar[:, None]; L = l[t.F]
idf = lambda p: l[np.argmin(np.linalg.norm(g.triangles_center - p, axis=1))]
pelle = l[np.argmin(np.linalg.norm(g.triangles_center - [0, .70, .80], axis=1))]; piatto = np.argmax(ar * (np.arange(nc) != pelle) * (ce[:, 1] > .7) * (ce[:, 2] > .2)); print("pelle", pelle, ar[pelle], "piatto", piatto, ar[piatto])
bordo = .872 + .35 * (.70 - z)                                                               # orlo inferiore del piatto, inclinato in avanti
cioc = np.isin(L, np.nonzero((ar < .02) & (ar > .0006) & (ce[:, 1] > .74) & (ce[:, 2] > .22))[0]) & (y > .66); base = (L == piatto) * st(.006, -.010, y - bordo) * st(.25, .30, z)
B = np.nonzero(base > 0)[0]; dc = cKDTree(P[cioc & (np.abs(x) < .27)][::7]).query(P[B], distance_upper_bound=.06)[0]; base[B] *= st(.045, .022, np.where(np.isfinite(dc), dc, .06)) * st(.30, .27, np.abs(x[B]) + .25 * np.clip(.42 - z[B], 0, 1))   # solo tra le ciocche: il guscio dietro non si tocca
h = np.maximum(cioc * st(.035, .012, y - bordo), base)
cap = np.median(c[cioc & (lum < 50)], 0); fili = 1 + .06 * np.sin(x * 330 + 5 * np.sin(y * 45)) * st(0, .4, h); col = cap * (np.clip(lum, 20, 58) / cap.mean())[:, None] ** .55 * fili[:, None]
o = o * (1 - h[:, None]) + col * h[:, None]; print("capelli", (h > .5).sum(), cap)
# pelle: dove e' sporca di scuro vicino alle ciocche prende il colore medio della pelle pulita intorno, con un'ombra morbida alla radice
C = np.nonzero(cioc | (base > .5))[0]; zona = (L == pelle) & (z > .3) & (y > .66); I = np.nonzero(zona)[0]; d = cKDTree(P[C][::5]).query(P[I], distance_upper_bound=.09)[0]; d = np.where(np.isfinite(d), d, .09)
fuori = np.ones(len(I))
for e in json.load(open(sys.argv[3]))["occhi"]:
    q = P[I]; r = np.hypot((q[:, 0] - e["c"][0]) / (e["a"] * 1.18), (q[:, 1] - e["c"][1]) / (max(e["su"], e["giu"]) * 1.18)); fuori *= st(.95, 1.1, r)
v = c[I]; verde = (v[:, 1] - v[:, 2] > 6) & (v[:, 1] > v[:, 0]) & (v.mean(1) > 78); buoni = verde & (d > .012) & (fuori > .9); T = cKDTree(P[I][buoni][::40]); dd, k = T.query(P[I], k=48, workers=-1); w = np.exp(-(dd / (dd[:, 11:12] + .012)) ** 2); med = (v[buoni][::40][k] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
giallo = v[:, 2] > v[:, 1] * 1.05
becco = cKDTree(P[I][giallo & (v.mean(1) > 85) & (P[I][:, 1] < .80)][::20]).query(P[I], distance_upper_bound=.03)[0]; sp = st(.075, .045, d) * fuori * st(.012, .024, np.where(np.isfinite(becco), becco, .03)) * np.maximum(st(.93, .80, v.mean(1) / med.mean(1)), st(.03, .012, d))
omb = .62 + .38 * st(0, .035, d); det = np.clip(v.mean(1) / med.mean(1), .9, 1.1)
o[I] = v * (1 - sp[:, None]) + med * (omb * det ** .5)[:, None] * sp[:, None]; print("pelle rifatta", (sp > .5).sum(), "campioni", buoni.sum())
im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[4], t.riempi(im).clip(0, 255).astype(np.uint8))
