"""Da' una texture alle facce di w_farsetto_sotto rimaste senza: avevano le UV chiuse in un punto e dall'apertura
della giacca, sotto il colletto, si vedeva una toppa liscia. Prendono la maglia dal davanti del farsetto (UV, metri, strato).

Uso: python3 64_farsetto_uv.py ingresso.blend uscita.blend
"""

import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

AMPIO = 0.11  # metri di maglia buona sul davanti, dal centro verso il fianco
ALTO = (1.12, 1.28)  # quote fra cui la maglia del davanti ha le coste dritte

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sotto, davanti = (bpy.data.objects[n].data for n in ("w_farsetto_sotto", "w_farsetto"))
davanti.calc_loop_triangles()
tri = [(tuple(t.vertices), tuple(t.loops)) for t in davanti.loop_triangles]
albero = BVHTree.FromPolygons([v.co for v in davanti.vertices], [t[0] for t in tri])
E = [Vector(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]


def onda(x, a, b):
    """Ripiega x fra a e b, avanti e indietro, senza salti."""
    p = (x - a) / (b - a) % 2.0
    return a + (b - a) * (p if p <= 1 else 2 - p)


def preso(x, z):
    p, _, i, _ = albero.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
    if p is None:
        return None
    vs, ls = tri[i]
    w = barycentric_transform(p, *[davanti.vertices[j].co for j in vs], *E)
    return {n: sum((davanti.uv_layers[n].data[k].uv * q for k, q in zip(ls, w)), Vector((0, 0))) for n in ("UV", "metri")}, ls[0]


def colore(me, ciclo):
    s = me.color_attributes["strato"]
    return s.data[ciclo if s.domain == "CORNER" else me.loops[ciclo].vertex_index]


def area(p, n="UV"):
    q = [sotto.uv_layers[n].data[i].uv for i in p.loop_indices]
    return 0.5 * abs(sum(q[i - 1].cross(q[i]) for i in range(len(q))))


rotte = [p for p in sotto.polygons if area(p) * 4096**2 < 0.5 * p.area * 1e6 * 0.02]
def densita(q, mq):
    """Pixel per millimetro quadrato (su 4096) di un poligono con le UV q."""
    return 0.5 * abs(sum(q[i - 1].cross(q[i]) for i in range(len(q)))) * 4096**2 / (mq * 1e6)


buona = np.median([densita([davanti.uv_layers["UV"].data[i].uv for i in p.loop_indices], p.area) for p in davanti.polygons if p.area > 1e-6])
# spostamenti da provare finche' la faccia cade tutta dentro la stessa isola, con la densita' giusta
PASSI = [(a * 0.012, b * 0.02) for a in range(-4, 5) for b in range(-4, 5)]
PASSI.sort(key=lambda q: q[0] ** 2 + q[1] ** 2)
fatte = 0
for p in rotte:
    c = p.center
    s0 = abs(c.x) + 0.7 * (c.y + 0.05)
    meglio = None
    for dx, dz in PASSI:
        bx, bz = onda(s0 + dx, -0.02, AMPIO - 0.03), onda(c.z + dz, *ALTO)
        dati = []
        for i in p.loop_indices:
            v = sotto.vertices[sotto.loops[i].vertex_index].co
            dati.append((i, preso(-(bx + abs(v.x) + 0.7 * (v.y + 0.05) - s0), bz + v.z - c.z)))
        if any(q is None for _, q in dati):
            continue
        r = abs(np.log(max(densita([q[0]["UV"] for _, q in dati], p.area), 1e-6) / buona))
        if meglio is None or r < meglio[0] - 0.3:
            meglio = (r, dati)
        if r < 0.7:
            break
    if meglio is None:
        continue
    for i, q in meglio[1]:
        for n in ("UV", "metri"):
            sotto.uv_layers[n].data[i].uv = q[0][n]
        colore(sotto, i).color = colore(davanti, meglio[1][0][1][1]).color
    fatte += 1
rapporto = np.array([area(p) * 4096**2 / (p.area * 1e6) for p in rotte])
print(f"farsetto_sotto: {len(rotte)} facce senza texture, {fatte} sistemate, pixel per mm2 (davanti {buona:.1f}) {np.percentile(rapporto, [1, 50, 99]).round(1)}")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
