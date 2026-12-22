"""Layout UV con xatlas: poche isole grandi invece delle migliaia di schegge dello smart project sulle mesh decimate.

Le isole si cercano su una copia ammorbidita della mesh (il rumore delle normali non le spezza piu'); la geometria non cambia.
La testa puo' avere piu' texel (`--density`, stesso significato di face_uv.py). Serve `pip install xatlas` nel Python di Blender.

Uso: blender -b low.blend --python uv_xatlas.py -- <id> [--head-frac 0.2] [--head-axis z|y] [--density 1] [--res 4096] --save out.blend
"""
import argparse
import json
import sys

import bpy
import numpy as np
import xatlas
from scipy.sparse import coo_matrix, diags

ap = argparse.ArgumentParser()
ap.add_argument("id")
ap.add_argument("--head-frac", type=float, default=0.2)
ap.add_argument("--head-axis", default="z", choices=["z", "y"])
ap.add_argument("--density", type=float, default=1.0)
ap.add_argument("--res", type=int, default=4096)
ap.add_argument("--margin-px", type=int, default=8)
ap.add_argument("--save", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

ob = bpy.data.objects[a.id]
me = ob.data
assert all(len(p.vertices) == 3 for p in me.polygons), "serve una mesh triangolata"
P = np.array([ob.matrix_world @ v.co for v in me.vertices])
F = np.array([p.vertices[:] for p in me.polygons])
c = P[F].mean(1)
if a.head_axis == "z":
    testa = c[:, 2] > P[:, 2].max() - a.head_frac * np.ptp(P[:, 2])
else:
    testa = c[:, 1] < P[:, 1].min() + a.head_frac * np.ptp(P[:, 1])
if a.density <= 1:
    testa[:] = False

e = np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]]
e = np.r_[e, e[:, ::-1]]
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P),) * 2).tocsr()
A.data[:] = 1
L = diags(1 / np.maximum(A.sum(1).A1 if hasattr(A.sum(1), "A1") else np.asarray(A.sum(1)).ravel(), 1)) @ A
S = P.copy()
for _ in range(6):
    S = .5 * S + .5 * (L @ S)

at = xatlas.Atlas()
gruppi = []
for m, k in ((testa, np.sqrt(a.density)), (~testa, 1.0)):
    if m.any():
        idx, f = np.unique(F[m], return_inverse=True)
        at.add_mesh((S[idx] * k).astype(np.float32), f.reshape(-1, 3).astype(np.uint32))
        gruppi.append(np.nonzero(m)[0])
co, po = xatlas.ChartOptions(), xatlas.PackOptions()
co.max_cost, co.normal_deviation_weight, co.roundness_weight, co.straightness_weight = 6.0, 1.2, .01, 3.0
co.max_iterations = 2
po.resolution, po.padding, po.bilinear = a.res, a.margin_px, True
at.generate(co, po)
uv = np.zeros((len(F), 3, 2))
for g, i in zip(range(len(gruppi)), gruppi):
    _, f, t = at[g]
    uv[i] = t[f]
if max(at.width, at.height) != a.res:                                # xatlas arrotonda la tela: riporta nel quadrato
    uv *= np.array([at.width, at.height]) / max(at.width, at.height)
d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
piatte = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) < 1e-10      # facce senza area UV: un quarto di pixel basta alla QA
lungo = np.linalg.norm(d2[piatte], axis=1, keepdims=True)
lato = np.where(lungo > 1e-9, d2[piatte] / np.maximum(lungo, 1e-9), [1.0, 0.0])
uv[piatte, 1] += lato[:, ::-1] * [-1, 1] * .25 / a.res
uv[piatte, 2] += lato * .25 / a.res
for n in [l.name for l in me.uv_layers]:
    me.uv_layers.remove(me.uv_layers[n])
lay = me.uv_layers.new(name="UVMap")
lay.data.foreach_set("uv", uv.reshape(-1).astype(np.float32))
bpy.ops.wm.save_as_mainfile(filepath=a.save)
d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
area = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2
print("RESULT " + json.dumps({"isole": int(at.chart_count), "copertura": round(float(area), 3), "atlanti": int(at.atlas_count), "facce_senza_area": int(piatte.sum()), "tela": [at.width, at.height]}))
