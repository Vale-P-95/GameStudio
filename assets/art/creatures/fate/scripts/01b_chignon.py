"""Fate: chignon liscio come la mazza di tifa della tavola, e triangoli piegati distesi (segno scuro sotto la bocca).

La base aveva sullo chignon ciocche mozze in rilievo: con il contorno sembravano graffi. I vertici vanno sulla forma media dello
chignon stesso (raggio dal centro, sfumato su 14 gradi) e si distendono sulla sfera, così non restano pieghe. Il ciuffo chiaro e il nastro non cambiano.

Uso: python 01b_chignon.py fate.glb BC.png uscita.glb
"""

import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.sparse import coo_matrix

qui = Path(__file__).resolve()
for p in (qui.parents[5] / "tools/creature_pipeline" if len(qui.parents) > 5 else qui.parent, Path("/home/user/GameStudio/tools/creature_pipeline")):
    sys.path.append(str(p))
from pieghe import Glb  # noqa: E402
from texel import liscio  # noqa: E402

NASTRO, ASSE = np.array([0.0071, 0.8824, -0.0322]), np.array([0.030, 0.766, -0.642])

g = Glb(sys.argv[1])
a, b = g.originali.min(0), g.originali.max(0)
P = (g.v - [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]) / (b[1] - a[1])
im = cv2.imread(sys.argv[2])
uv = g.uv[g.primo]
C = im[(uv[:, 1] * im.shape[0]).astype(int).clip(0, im.shape[0] - 1), (uv[:, 0] * im.shape[1]).astype(int).clip(0, im.shape[1] - 1)]
sopra = (P - NASTRO) @ ASSE
ciuffo = ((C.min(1) > 125) & (P[:, 1] > 0.93)).astype(float)
for _ in range(3):
    ciuffo = np.maximum(ciuffo, (g.media @ ciuffo > 0).astype(float))
peso = liscio(sopra, 0.012, 0.02) * (sopra < 0.088) * (P[:, 1] > 0.83) * (1 - ciuffo)
prima, dopo = g.distendi()
P = (g.v - [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]) / (b[1] - a[1])
dentro = peso > 0
campione = np.nonzero((peso > 0.9) & (sopra > 0.02))[0]
centro = P[campione].mean(0)
dir_c = P[campione] - centro
r_c = np.linalg.norm(dir_c, axis=1)
dir_c /= r_c[:, None]


def unita(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def raggio(d):
    w = np.exp((d @ dir_c.T - 1) / np.radians(14) ** 2)
    return (w @ r_c) / w.sum(1)


# direzioni dal centro rilassate con il bordo fermo: la rete si stende sulla sfera senza pieghe
d, r0 = unita(P - centro), np.linalg.norm(P - centro, axis=1)
bordo = ~dentro & (g.media @ dentro.astype(float) > 0)
zona = np.nonzero(dentro | bordo)[0]
M = g.media[dentro]
for _ in range(3000):
    d[dentro] = unita(M @ d)
# poi le aree si pareggiano: ogni vertice va verso il baricentro dei suoi triangoli, pesato con l'area
q = np.nonzero(dentro[g.f].any(1))[0]
fq = g.f[q]
incidenza = coo_matrix((np.ones(3 * len(q)), (fq.T.ravel(), np.tile(np.arange(len(q)), 3))), shape=(len(P), len(q))).tocsr()[dentro]
for _ in range(1500):
    t = d[fq]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) + 1e-12
    d[dentro] = unita(d[dentro] + 0.5 * ((incidenza @ (area[:, None] * t.mean(1))) / (incidenza @ area)[:, None] - d[dentro]))
# scarto del bordo dalla forma media, che si spegne entrando nello chignon
scarto = np.zeros(len(P))
scarto[bordo] = r0[bordo] - raggio(d[bordo])
for _ in range(60):
    scarto[dentro] = 0.8 * (M @ scarto)
H = b[1] - a[1]
g.v[dentro] = (centro + d[dentro] * (raggio(d[dentro]) + scarto[dentro])[:, None]) * H + [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]
nf, _ = g.normali()
fuori = d[fq].sum(1)
storte = int((np.einsum("ij,ij->i", nf[q], fuori) < 0).sum())
chiuse = g.salda(dentro, 0.0006)  # le ciocche con un collo di tre vertici si riducono a un punto
print("RESULT chignon", int(dentro.sum()), "vertici; pieghe altrove", prima, "->", dopo, "; rovesci rimasti", storte, "; facce chiuse", chiuse, "; spostati", g.salva(sys.argv[3]))
