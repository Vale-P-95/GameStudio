"""Taotie: resa del bronzo più vicina alla tavola, sulla texture cotta.

La base aveva il bronzo più spento e piatto della tavola (saturazione mediana 0,39 contro 0,46; decimo percentile più chiaro 0,62
contro 0,78) e un verderame troppo steso. Qui si alzano contrasto e saturazione del bronzo e si smorza il verde. I bulbi in tinta
ambra piatta diventano bronzo scuro: restano dietro gli occhi modellati e non devono spuntare lungo le palpebre.

Uso: python 02_colori.py taotie.glb BC_in.png BC_out.png MASCHERA_OCCHI.png
"""
import sys

import cv2
import numpy as np
import trimesh

glb, fin, fout, fmask = sys.argv[1:5]
im = cv2.imread(fin)
hsv = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2HSV)
H, S, V = cv2.split(hsv)
ambra = ((H > 25) & (H < 55) & (S > .60) & (V > .45)).astype(np.uint8)
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
c = g.vertices[g.faces].mean(1) * .9044114 / g.bounds[1, 1]          # unita' della base; glTF: y in alto, z davanti
orbite = np.min([np.hypot((c[:, 0] - x) / .068, (c[:, 1] - .425) / .057) for x in (-.166, .164)], 0) < 1
orbite &= (c[:, 2] > .1) & (g.face_normals[:, 2] > 0)
zona = np.zeros(H.shape, np.uint8)                                 # solo i due bulbi, non i riflessi del metallo
q = np.stack([g.visual.uv[..., 0] * H.shape[1] - .5, (1 - g.visual.uv[..., 1]) * H.shape[0] - .5], -1)[g.faces[orbite]]
cv2.fillPoly(zona, list(np.round(q).astype(np.int32)), 1)
zona = cv2.dilate(zona, np.ones((7, 7)))
ambra &= zona
cv2.imwrite(fmask, ambra * 255)
bordo = cv2.GaussianBlur((cv2.dilate(ambra, np.ones((7, 7))) & zona).astype(np.float32), (0, 0), 2)

passo = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
verde = passo(H, 70, 130) * passo(230 - H, 0, 30) * passo(S, .08, .2)
chiaro = passo(S, .28, .18) * passo(V, .5, .65)                    # denti e gengive chiare: invariati
V2 = np.where(V > .42, .42 + (V - .42) * 1.50, .42 - (.42 - V) * 1.18).clip(0, .97)
V = V + (V2 - V) * (1 - chiaro)
S = S * (1 + (.22 * (1 - verde) - .22 * verde) * (1 - chiaro))
out = cv2.cvtColor(cv2.merge([H, S.clip(0, 1), V.astype(np.float32)]).astype(np.float32), cv2.COLOR_HSV2BGR) * 255
caldo = np.array([38., 66, 100])
out += (caldo - out) * (.28 * verde)[..., None]                    # parte del verde torna bronzo
giallo = bordo * passo(H, 22, 32) * passo(75 - H, 0, 10) * passo(S, .45, .6)
out += (np.array([14., 28, 48]) - out) * np.maximum(giallo, cv2.dilate(ambra, np.ones((5, 5))))[..., None]
# giunta tra maschera e crosta (z = -0,067 m): il verderame passa da un pezzo all'altro, a macchie, e il taglio non si legge
tri = g.vertices[g.faces]
vicini = (np.abs(tri[:, :, 2] + .067).min(1) < .13)
w = np.zeros(H.shape, np.float32)
qq = np.stack([g.visual.uv[..., 0] * H.shape[1] - .5, (1 - g.visual.uv[..., 1]) * H.shape[0] - .5], -1)[g.faces]
for f in np.nonzero(vicini)[0]:
    p = qq[f]
    x0, y0 = np.maximum(np.floor(p.min(0) - 2), 0).astype(int)
    x1, y1 = np.ceil(p.max(0) + 2).astype(int)
    d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
    if abs(d) < 1e-6:
        continue
    X, Y = np.arange(x0, x1 + 1) - p[0, 0], (np.arange(y0, y1 + 1) - p[0, 1])[:, None]
    b1 = (X * (p[2, 1] - p[0, 1]) - Y * (p[2, 0] - p[0, 0])) / d
    b2 = (Y * (p[1, 0] - p[0, 0]) - X * (p[1, 1] - p[0, 1])) / d
    k = np.minimum(np.minimum(1 - b1 - b2, b1), b2) * np.sqrt(abs(d)) > -2.5
    P = tri[f, 0] + b1[..., None] * (tri[f, 1] - tri[f, 0]) + b2[..., None] * (tri[f, 2] - tri[f, 0])
    macchie = .5 + .25 * np.sin(P[..., 1] * 23 + 3 * np.sin(P[..., 0] * 9)) + .25 * np.sin(P[..., 1] * 51 + P[..., 2] * 37 + 1.7)
    z = np.abs(P[..., 2] + .067 + .03 * (macchie - .5))
    s = w[y0:y1 + 1, x0:x1 + 1]
    a, b = s.shape
    s[k[:a, :b]] = (np.exp(-(z / .055) ** 2) * (.55 + .35 * macchie))[:a, :b][k[:a, :b]]
lum = out.max(2, keepdims=True)
fondo = cv2.GaussianBlur(lum, (0, 0), 25)[..., None]
patina = np.array([84., 98, 82]) * np.clip(lum / np.maximum(fondo, 20), .6, 1.15)
out += (patina - out) * w[..., None]
# spazio vuoto tra le isole: il colore più vicino al posto del nero, che nei LOD ridotti affiorava a puntini
pieno = np.zeros(H.shape, np.uint8)
cv2.fillPoly(pieno, list(np.round(qq).astype(np.int32)), 1)
pieno = cv2.dilate(pieno, np.ones((5, 5)))
_, idx = cv2.distanceTransformWithLabels(1 - pieno, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
a, b = np.nonzero(pieno)
vic = np.zeros(idx.max() + 1, int)
vic[idx[a, b]] = np.arange(len(a))
out = out[a[vic[idx]], b[vic[idx]]]
cv2.imwrite(fout, out.clip(0, 255).astype(np.uint8))
print("RESULT texel dei bulbi", int(ambra.sum()))
