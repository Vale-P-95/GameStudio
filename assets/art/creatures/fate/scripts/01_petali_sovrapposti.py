"""Fate: allontana i triangoli quasi complanari (meno di 1 mm) che la QA segnala come z-fighting tra i petali.

Usa lo stesso criterio di blender-asset-qa: a ogni giro il triangolo che sta sotto scende di un quarto di millimetro.

Uso: blender -b _work/fate_mat.blend --python-exit-code 1 --python 01_petali_sovrapposti.py -- CARTELLA_DELLE_SKILL
(poi si riprende la pipeline dal passo 7)
"""
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

skill = Path(sys.argv[sys.argv.index("--") + 1])
sys.path[:0] = [str(skill / "blender-asset-qa/scripts"), str(skill / "blender-core/scripts")]
from qa_check import _point_in_tri  # noqa: E402

EPS = 0.001
o = bpy.data.objects["fate"]
me = o.data


def coppie():
    v = [o.matrix_world @ q.co for q in me.vertices]
    t = [tuple(p.vertices) for p in me.polygons]
    n = [(v[b] - v[a]).cross(v[c] - v[a]).normalized() for a, b, c in t]
    bvh = BVHTree.FromPolygons(v, t)
    trovate = set()
    for i, (a, b, c) in enumerate(t):
        a, b, c = v[a], v[b], v[c]
        m = (a + b + c) / 3
        for p in (m, m.lerp(a, 0.6), m.lerp(b, 0.6), m.lerp(c, 0.6)):
            for _, _, j, _ in bvh.find_nearest_range(p, EPS):
                if j == i or set(t[i]) & set(t[j]) or n[i].dot(n[j]) < 0.999:
                    continue
                q, r, s = (v[k] for k in t[j])
                if _point_in_tri(p - n[j] * n[j].dot(p - q), q, r, s, n[j]):
                    trovate.add((min(i, j), max(i, j)))
    return v, t, n, trovate


inversa = o.matrix_world.inverted().to_3x3()
for giro in range(12):
    v, t, n, trovate = coppie()
    print("giro", giro, "coppie", len(trovate))
    if not trovate:
        break
    for i, j in trovate:
        sotto = i if n[i].dot(v[t[i][0]] - v[t[j][0]]) < 0 else j
        for k in t[sotto]:
            me.vertices[k].co -= inversa @ n[i] * EPS / 4
me.update()
bpy.ops.wm.save_mainfile()
