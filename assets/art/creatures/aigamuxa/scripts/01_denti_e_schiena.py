"""Aigamuxa: denti puliti e fasce a onde sulla schiena, dipinti nella texture cotta (la geometria non cambia).

Denti: la base Higgsfield ha zanne ben modellate, ma con macchie nere e riflessi dorati dipinti sopra. Ogni zanna è un'isola
di triangoli tra le due linee delle gengive; riceve una sfumatura dall'attaccatura (ocra bruna) alla punta (avorio).
Schiena: la base ha perso le fasce della tavola. Dalla vista di retro si prende solo il dettaglio (rapporto tra il disegno e la
sua versione sfocata) e lo si moltiplica sul colore cotto; il volto resta fuori.

Uso: python 01_denti_e_schiena.py aigamuxa.glb retro_rgba.png BC_in.png BC_out.png maschera_denti.png
"""
import sys

import cv2
import numpy as np
import trimesh
from scipy.ndimage import map_coordinates
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

glb, fretro, fin, fout, fmask = sys.argv[1:6]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
im = cv2.imread(fin)[..., ::-1].astype(np.float32)
H, W = im.shape[:2]
t3, uv = g.vertices[g.faces], g.visual.uv[g.faces]
c, fn, vn = t3.mean(1), g.face_normals, g.vertex_normals


def texel(sel):
    """Texel dei triangoli scelti: riga, colonna, triangolo, posizione 3D, normale morbida; sui bordi vince chi copre davvero il texel."""
    Y, X, F, P, D, N = [], [], [], [], [], []
    for f in np.nonzero(sel)[0]:
        p = np.c_[uv[f][:, 0] * W - .5, (1 - uv[f][:, 1]) * H - .5]
        x0, y0 = np.floor(p.min(0) - 2).astype(int)
        x1, y1 = np.ceil(p.max(0) + 2).astype(int)
        yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
        M = np.array([p[1] - p[0], p[2] - p[0]]).T
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
        b = np.array([1 - b.sum(0), b[0], b[1]])
        k = b.min(0) > -.35
        Y.append(yy.ravel()[k]); X.append(xx.ravel()[k]); F.append(np.full(k.sum(), f)); P.append((b.T @ t3[f])[k]); N.append((b.T @ vn[g.faces[f]])[k]); D.append(b.min(0)[k])
    Y, X, F, P, D, N = map(np.concatenate, (Y, X, F, P, D, N))
    o = np.argsort(-np.minimum(D, 0), kind="stable")
    _, u = np.unique(Y[o].astype(np.int64) * W + X[o], return_index=True)
    o = o[u]
    return Y[o], X[o], F[o], P[o], N[o]


# --- denti: linee delle gengive nella vista di fronte (pixel del foglio 1500x1500, poi metri) ---
def metri(l):
    l = np.array(l, float)
    return (l[:, 0] - 750) / 1500 * .342, 1.5105 + (750 - l[:, 1]) / 1500 * .342


SU = metri([(100, 330), (150, 350), (210, 385), (290, 425), (400, 440), (520, 490), (640, 515), (750, 535), (860, 510), (960, 480), (1100, 445), (1215, 415), (1290, 370), (1345, 345), (1400, 325)])
GIU = metri([(215, 560), (245, 640), (270, 760), (330, 920), (400, 1005), (470, 1055), (580, 1095), (700, 1115), (800, 1115), (920, 1090), (1030, 1055), (1110, 970), (1180, 860), (1230, 720), (1255, 640), (1285, 560)])
su = lambda x: np.interp(x, *SU)
giu = lambda x: np.interp(x, *GIU)
# confine tra le punte di sopra e quelle di sotto
MEZZO = metri([(200, 520), (260, 560), (300, 628), (345, 668), (395, 712), (500, 775), (560, 800), (632, 810), (740, 950), (770, 950), (865, 810), (940, 800), (1000, 770), (1100, 712), (1185, 636), (1250, 570), (1300, 520)])
mezzo = lambda x: np.interp(x, *MEZZO)
arco = .345 - 9 * c[:, 0] ** 2
bocca = (c[:, 1] < su(c[:, 0]) + .006) & (c[:, 1] > giu(c[:, 0]) - .006) & (np.abs(c[:, 0]) < .130) & (c[:, 2] > arco - .045 - .06 * (np.abs(c[:, 0]) > .1)) & (c[:, 2] < arco + np.where(np.abs(c[:, 0]) < .122, .06, .04)) & (c[:, 2] > .13)
_, inv = np.unique(g.vertices.round(5), axis=0, return_inverse=True)
fv = inv[g.faces]
ids = np.nonzero(bocca)[0]
A = csr_matrix((np.ones(len(ids) * 3), (np.repeat(np.arange(len(ids)), 3), fv[ids].ravel())), shape=(len(ids), inv.max() + 1))
sopra = c[ids, 1] > mezzo(c[ids, 0])
L = (A @ A.T).tocoo(); ok = sopra[L.row] == sopra[L.col]
n, lab = connected_components(csr_matrix((L.data[ok], (L.row[ok], L.col[ok])), shape=L.shape))
base = np.full(len(g.faces), np.nan); lungo = np.ones(len(g.faces)); verso = np.zeros(len(g.faces))
tenuti = 0
for k in range(n):
    f = ids[lab == k]
    p = t3[f].reshape(-1, 3)
    ds, dg = su(p[:, 0]) - p[:, 1], p[:, 1] - giu(p[:, 0])
    s = sopra[lab == k][0]
    d = ds if s else dg
    if len(f) < 25 or d.max() < .015:
        continue
    dc = np.abs(su(c[f, 0]) - c[f, 1]) if s else np.abs(c[f, 1] - giu(c[f, 0]))
    # zanne vicine possono toccarsi alla radice: la lunghezza si misura sulla colonna di ogni zanna
    base[f] = 1; lungo[f] = [max(dc[np.abs(c[f, 0] - x) < .009].max() + .002, .015) for x in c[f, 0]]; verso[f] = 1 if s else -1; tenuti += 1
print("zanne trovate:", tenuti, "triangoli:", int(np.isfinite(base).sum()))
Y, X, F, P, N = texel(np.isfinite(base))
d = np.where(verso[F] > 0, su(P[:, 0]) - P[:, 1], P[:, 1] - giu(P[:, 0]))
# alla radice conta la distanza vera: tra una zanna e l'altra resta gengiva
t = np.clip(np.minimum(d / lungo[F], d / .034), 0, 1)
scala = np.array([0, .10, .30, .65, 1.])
tinte = np.array([[132, 62, 52], [170, 116, 74], [212, 184, 130], [234, 218, 176], [244, 234, 204]], float)
col = np.stack([np.interp(t, scala, tinte[:, i]) for i in range(3)], 1)
venature = 1 + .045 * np.sin(P[:, 0] * 1500 + 2.2 * np.sin(P[:, 1] * 160)) * (1 - t)
dietro = np.clip(.80 + .30 * N[:, 2], .62, 1)
col *= (venature * dietro)[:, None]
f = (np.clip(d / .005, 0, 1) * np.clip((.128 - np.abs(P[:, 0])) / .005, 0, 1))[:, None]
im[Y, X] = im[Y, X] * (1 - f) + col * f
# resti di smalto giallo rimasti sopra la linea della gengiva
alone = (np.minimum(np.abs(c[:, 1] - su(c[:, 0])), np.abs(c[:, 1] - giu(c[:, 0]))) < .016) & (np.abs(c[:, 0]) < .13) & (c[:, 2] > arco - .03) & (c[:, 2] < arco + .03)
Yg, Xg, _, Pg, _ = texel(alone)
dg = np.maximum(giu(Pg[:, 0]) - Pg[:, 1], Pg[:, 1] - su(Pg[:, 0]))
v = im[Yg, Xg]
sporco = (dg > -.003) & (dg < .012) & ((v[:, 1] > .56 * v[:, 0]) | (v.max(1) < 60))
im[Yg[sporco], Xg[sporco]] = [140, 68, 60]
mask = np.zeros((H, W), np.uint8); mask[Y, X] = np.round(255 * f[:, 0])
cv2.imwrite(fmask, mask)

# --- schegge scure sottili sul muso, lasciate dal bake ---
muso = (c[:, 1] > 1.535) & (c[:, 1] < 1.75) & (np.abs(c[:, 0]) < .12) & (c[:, 2] > .22) & ~np.isfinite(base)
Ym, Xm, _, Pm, _ = texel(muso)
_, j = cKDTree(Pm).query(Pm, k=90, workers=-1)
vm = im[Ym, Xm]
medio = np.median(vm[j[:, ::3]], axis=1)
q = ((medio - vm).max(1) > 16) & (Pm[:, 1] > su(Pm[:, 0]) + .008)
im[Ym[q], Xm[q]] = medio[q]
print("texel del muso corretti:", int(q.sum()))

# --- macchia nera sul retro del braccio sinistro: colore dai texel puliti attorno, con normale simile ---
Yb, Xb, _, Pb, Nb = texel((c[:, 0] > .19) & (c[:, 0] < .42) & (c[:, 1] > 1.23) & (c[:, 1] < 1.45) & (c[:, 2] < .12))
buio = np.zeros((H, W), np.uint8); buio[Yb, Xb] = im[Yb, Xb].max(1) < 100
q = cv2.dilate(buio, np.ones((11, 11)))[Yb, Xb] > 0
buona = ~q & (im[Yb, Xb].max(1) > 150)
_, j = cKDTree(np.c_[Pb[buona], Nb[buona] * .02]).query(np.c_[Pb[q], Nb[q] * .02], k=600, workers=-1)
im[Yb[q], Xb[q]] = np.median(im[Yb[buona], Xb[buona]][j[:, ::15]], axis=1)
print("texel del braccio corretti:", int(q.sum()))

# --- strisce chiare sotto l'ascella sinistra, colore preso dai texel vicini ---
Yf, Xf, _, Pf, _ = texel((c[:, 0] > .10) & (c[:, 0] < .27) & (c[:, 1] > 1.10) & (c[:, 1] < 1.42) & (c[:, 2] < .08))
_, j = cKDTree(Pf).query(Pf, k=1200, workers=-1)
vf = im[Yf, Xf]
medio = np.median(vf[j[:, ::40]], axis=1)
q = (vf - medio).max(1) > 22
im[Yf[q], Xf[q]] = medio[q]

# --- fasce sulla schiena e sul retro degli arti ---
r = cv2.imread(fretro, cv2.IMREAD_UNCHANGED)
a = r[..., 3].astype(np.float32) / 255
ys, xs = np.nonzero(a > .5)
rgb = r[..., 2::-1].astype(np.float32)
m = cv2.erode((a > .5).astype(np.uint8), np.ones((9, 9))).astype(np.float32)
s = 31
num = cv2.GaussianBlur(rgb * m[..., None], (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)[..., None]
rapporto = np.where(m[..., None] > 0, rgb / np.maximum(num / np.maximum(den, 1e-3), 1), 1)
rapporto = np.clip(cv2.GaussianBlur(rapporto.astype(np.float32), (0, 0), 1.2), .55, 1.18)
lo, hi = g.bounds
k = (ys.max() - ys.min()) / (hi[1] - lo[1])
sel = (fn[:, 2] < -.25) & (c[:, 1] > .18) & (c[:, 1] < 1.56) & ~np.isfinite(base)
sel &= ~((c[:, 1] > 1.36) & (c[:, 2] > .02))
Y, X, F, P, N = texel(sel)
px = (xs.min() + xs.max()) / 2 - (P[:, 0] - (lo[0] + hi[0]) / 2) * k
py = ys.max() - (P[:, 1] - lo[1]) * k
q = np.stack([map_coordinates(rapporto[..., i], [py, px], order=1, mode="nearest") for i in range(3)], 1)
peso = np.clip((-N[:, 2] - .25) / .35, 0, 1) * np.clip((1.56 - P[:, 1]) / .05, 0, 1) * np.clip((P[:, 1] - .18) / .06, 0, 1)
im[Y, X] *= 1 + (q - 1) * peso[:, None] * 1.15

# --- ultimo resto della macchia: qui due superfici dividono gli stessi texel, conta solo quella in vista da dietro ---
Yb, Xb, _, Pb, _ = texel((c[:, 0] > .26) & (c[:, 0] < .42) & (c[:, 1] > 1.235) & (c[:, 1] < 1.42) & (c[:, 2] < -.17) & (fn[:, 2] < -.2))
v = im[Yb, Xb]
_, j = cKDTree(Pb).query(Pb, k=2500, workers=-1)
medio = np.percentile(v[j[:, ::50]], 62, axis=1)
buio = np.zeros((H, W), np.uint8); buio[Yb, Xb] = (medio - v).max(1) > 38
q = cv2.dilate(buio, np.ones((7, 7)))[Yb, Xb] > 0
im[Yb[q], Xb[q]] = medio[q]

# --- le parti chiare della base sono più rosate della tavola: si riportano all'oro sabbia, denti esclusi ---
# misura fronte tavola/base: rosso 0,98, verde 0,88, blu 0,70; le parti scure coincidono già
lum = im @ np.array([.3, .5, .2], np.float32)
f = (np.clip((lum - 110) / 90, 0, 1) * (1 - mask / 255.))[..., None].astype(np.float32)
im *= 1 - f * (1 - np.array([.985, .895, .72], np.float32))

cv2.imwrite(fout, np.clip(im, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
