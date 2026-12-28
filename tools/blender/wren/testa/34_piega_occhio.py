"""34_piega_occhio.py: toglie la piega dipinta sotto l'occhio sinistro.

Uso: 34_piega_occhio.py personaggio.blend T_colore.png f_normale.png uscita_colore.png uscita_normale.png

La forma è pulita: la piega sta solo nella texture della base. Per ogni texel della zona si prende lo stesso
punto del viso dall'altro lato (x specchiata) e lo si fonde con un passaggio morbido, dopo averne pareggiato il tono.
"""
import sys

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

CENTRO = (0.0275, 1.5822)  # x e z della piega nel corpo, metri
RAGGI = (0.0150, 0.0058)
SFUMA = 0.55  # quota del raggio in cui la maschera scende a zero

blend, f_colore, f_normale, esce_colore, esce_normale = sys.argv[1:6]
bpy.ops.wm.open_mainfile(filepath=blend)
testa = bpy.data.objects["wren_testa"]
me = testa.data
me.calc_loop_triangles()
base = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices
co = np.array([v.co for v in base])
uv = np.zeros(len(me.loops) * 2)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
tri = np.array([t.vertices for t in me.loop_triangles])
loop = np.array([t.loops for t in me.loop_triangles])

colore = np.asarray(Image.open(f_colore).convert("RGB")).astype(np.float32)
normale = np.asarray(Image.open(f_normale).convert("RGB")).astype(np.float32)
N = colore.shape[0]


def texel(lato, margine):
    """Texel (riga, colonna) e punto 3D della zona, sul lato +1 o -1."""
    cx, cz = CENTRO
    m = co[tri].mean(1)
    dentro = (np.abs(m[:, 0] * lato - cx) < RAGGI[0] * margine) & (np.abs(m[:, 2] - cz) < RAGGI[1] * margine)
    dentro &= m[:, 1] < np.percentile(m[dentro, 1], 90) + 0.004
    righe, punti = [], []
    for t in np.nonzero(dentro)[0]:
        p = uv[loop[t]] * [N, -N] + [0, N] - 0.5
        a, b = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1
        gx, gy = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]))
        d = np.stack([p[1] - p[0], p[2] - p[0]], 1)
        if abs(np.linalg.det(d)) < 1e-9:
            continue
        w = np.linalg.solve(d, np.stack([gx.ravel() - p[0, 0], gy.ravel() - p[0, 1]]))
        bar = np.stack([1 - w.sum(0), w[0], w[1]], 1)
        ok = (bar > -0.02).all(1)
        righe.append(np.stack([gy.ravel()[ok], gx.ravel()[ok]], 1))
        punti.append(bar[ok] @ co[tri[t]])
    return np.concatenate(righe), np.concatenate(punti)


qui, p_qui = texel(1, 1.3)
la, p_la = texel(-1, 1.6)
albero = cKDTree(p_la * [-1, 1, 1])
dist, vicini = albero.query(p_qui, k=4)
peso = 1 / (dist + 1e-6)
peso /= peso.sum(1, keepdims=True)
print("texel", len(qui), "distanza dallo specchio, mm: mediana", np.median(dist[:, 0]) * 1000)
fonte = (la[vicini] * peso[..., None]).sum(1)
r = np.hypot((p_qui[:, 0] - CENTRO[0]) / RAGGI[0], (p_qui[:, 2] - CENTRO[1]) / RAGGI[1])
m = np.clip((1 - r) / SFUMA, 0, 1)
m = m * m * (3 - 2 * m)


def fondi(img, specchia_x):
    preso = np.stack([map_coordinates(img[..., k], fonte.T, order=1) for k in range(3)], 1)
    if specchia_x:
        preso[:, 0] = 255 - preso[:, 0]
        delta = 0
    else:  # tono pareggiato sul bordo della zona, dove la piega non arriva
        bordo = (r > 0.85) & (r < 1.15)
        delta = np.median(img[qui[bordo, 0], qui[bordo, 1]], 0) - np.median(preso[bordo], 0)
        print("scarto di tono tolto", delta.round(1))
    out = img.copy()
    out[qui[:, 0], qui[:, 1]] = img[qui[:, 0], qui[:, 1]] * (1 - m[:, None]) + (preso + delta) * m[:, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


fondi(colore, False).save(esce_colore, compress_level=1)
fondi(normale, True).save(esce_normale, compress_level=1)
