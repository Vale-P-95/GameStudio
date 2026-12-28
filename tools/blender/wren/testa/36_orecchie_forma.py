"""36_orecchie_forma.py: accentua i rilievi delle orecchie (elice, antelice, conca, trago) senza cambiarne il contorno.

Uso: 36_orecchie_forma.py testa_prima.blend testa_dopo.blend [forza]

Il rilievo è la differenza fra la forma e la sua versione lisciata: si aumenta quella, con un passaggio morbido
verso la guancia. Lo stesso spostamento va su tutte le espressioni.
"""
import sys

import bpy
import numpy as np
import scipy.sparse as sp

prima, dopo = sys.argv[1:3]
FORZA = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
CENTRO, RAGGI = (0.047, 0.622), (0.078, 0.092)  # y e z dell'orecchio nella testa, unità della testa (359 mm)
PROFONDO = 0.150  # |x| oltre cui si lavora: la conca arriva fin qui
GIRI = 14  # pochi giri: si accentuano le pieghe, non la sagoma
TETTO = 1.3 / 359  # spostamento massimo, 1,3 mm

bpy.ops.wm.open_mainfile(filepath=prima)
me = bpy.data.objects["wren_testa"].data
base = np.array([v.co for v in me.shape_keys.key_blocks[0].data])
n = len(base)
lati = np.array([e.vertices for e in me.edges])
A = sp.coo_matrix((np.ones(2 * len(lati)), (np.r_[lati[:, 0], lati[:, 1]], np.r_[lati[:, 1], lati[:, 0]])), (n, n)).tocsr()
W = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A

r = np.hypot((base[:, 1] - CENTRO[0]) / RAGGI[0], (base[:, 2] - CENTRO[1]) / RAGGI[1])
peso = np.clip((1 - r) / 0.25, 0, 1) * np.clip((np.abs(base[:, 0]) - PROFONDO) / 0.02, 0, 1)
peso = (peso * peso * (3 - 2 * peso))[:, None]

pulita = base.copy()  # quattro giri leggeri tolgono le grinze lasciate dall'adattamento
for _ in range(4):
    pulita += peso * 0.35 * (W @ pulita - pulita)
liscia = pulita.copy()
for _ in range(GIRI):
    liscia += peso * 0.6 * (W @ liscia - liscia)
rilievo = pulita - liscia
spinta = FORZA * rilievo
misura = np.linalg.norm(spinta, axis=1, keepdims=True)
spinta *= TETTO * np.tanh(misura / TETTO) / np.maximum(misura, 1e-9)
mossa = pulita + peso * spinta - base
for _ in range(2):
    mossa = mossa * 0.6 + (W @ mossa) * 0.4
mossa *= peso > 0
print("vertici", int((peso > 0).sum()), "spostamento mm: mediana, massimo",
      np.percentile(np.linalg.norm(mossa[peso[:, 0] > 0.5], axis=1) * 359, [50, 100]).round(2))
for k in me.shape_keys.key_blocks:
    co = np.empty(n * 3, "f")
    k.data.foreach_get("co", co)
    k.data.foreach_set("co", (co.reshape(-1, 3) + mossa).astype("f").ravel())
me.vertices.foreach_set("co", (base + mossa).astype("f").ravel())
me.update()
bpy.ops.wm.save_as_mainfile(filepath=dopo)
