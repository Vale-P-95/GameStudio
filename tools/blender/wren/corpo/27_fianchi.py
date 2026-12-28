"""Fianchi della maglia: sotto la giacca il farsetto non aveva superficie, e quando i lembi si aprono si vedeva il vuoto.

python3 27_fianchi.py rig.blend uscita.blend

Tende una pezza tra il davanti e il retro della maglia, un filo piu' dentro, con la stessa lana a coste
(le UV sono quelle del davanti) e i pesi del punto di maglia piu' vicino. La unisce a w_farsetto_sotto.
Toglie anche la mensola nera della maglia all'altezza dell'orlo: usciva da sotto la giacca a ogni passo.
"""

import math
import sys

import bpy
import bmesh  # noqa: I001  (dopo bpy)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
k = rig.data.get("scala_corpo", 1.0) / 1.05938
CENTRO = Vector((0, 0.03, 0)) * k


MENSOLA = (1.062, 1.135)  # quote della mensola, a Wren 1,80 m


def togli_mensola(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    via = []
    for f in b.faces:
        c = f.calc_center_median() - CENTRO
        a = abs(math.degrees(math.atan2(c.x, -c.y)))
        if a > 38 and MENSOLA[0] * k < c.z < MENSOLA[1] * k:
            via.append(f)
    bmesh.ops.delete(b, geom=via, context="FACES")
    b.to_mesh(o.data)
    b.free()
    print(o.name, "facce della mensola tolte", len(via))


def albero(o):
    m = o.data
    return BVHTree.FromPolygons([v.co[:] for v in m.vertices], [p.vertices[:] for p in m.polygons])


def raggio(t, a, z):
    d = Vector((math.sin(a), -math.cos(a), 0))
    p, _, f, dist = t.ray_cast(CENTRO + Vector((0, 0, z)), d, 0.4)
    return (dist, f, p) if p else None


dav, sotto, giacca = (bpy.data.objects[n] for n in ("w_farsetto", "w_farsetto_sotto", "w_giacca"))
for n in ("w_farsetto", "w_farsetto_l1", "w_farsetto_l2"):
    if n in bpy.data.objects:
        togli_mensola(bpy.data.objects[n])
T = {o.name: albero(o) for o in (dav, sotto, giacca)}
uv_dav = dav.data.uv_layers.active.data


def maglia(a, z):
    h = [r for r in (raggio(T[dav.name], a, z), raggio(T[sotto.name], a, z)) if r]
    return max(h, key=lambda r: r[0]) if h else None


def lana(a, z, da=None):
    """UV del davanti a quell'angolo e quella quota. Con da=(a, z) prosegue il pezzo di stoffa che sta li'."""
    r = raggio(T[dav.name], *(da or (a, z)))
    if not r:
        return None, -1
    p = dav.data.polygons[r[1]]
    i = list(p.loop_indices)[:3]
    v = [dav.data.vertices[dav.data.loops[x].vertex_index].co for x in i]
    q = raggio(T[dav.name], a, z)[2] if da else r[2]
    return barycentric_transform(q, *v, *[Vector((*uv_dav[x].uv, 0)) for x in i]).to_2d(), r[1]


def pezza(lato, passo_a, passo_z):
    quote = np.arange(1.045, 1.485, passo_z) * k
    angoli = np.radians(np.append(np.arange(21, 180 - passo_a / 2, passo_a), 180))
    noti = np.radians(np.arange(6, 181, 3))
    # raggio della maglia: prima lungo il giro, poi, dove c'era la mensola, tra sotto e sopra
    campo = np.zeros((len(quote), len(angoli)))
    buona = [not MENSOLA[0] * k - 0.004 < z < MENSOLA[1] * k + 0.004 for z in quote]
    for i, z in enumerate(quote):
        r = [maglia(lato * a, z) for a in noti]
        campo[i] = np.interp(angoli, [a for a, h in zip(noti, r) if h], [h[0] for h in r if h])
    for j in range(len(angoli)):
        campo[:, j] = np.interp(quote, quote[buona], campo[buona, j])
    V, uv, F = [], [], []
    for i, z in enumerate(quote):
        for j, a in enumerate(angoli):
            d = campo[i, j] - (0.004 if a < math.radians(38) or not MENSOLA[0] * k < z < MENSOLA[1] * k else 0.0) * k
            if z <= MENSOLA[0] * k or a < math.radians(38):
                d -= 0.005 * k  # dietro la cintura
            g = raggio(T[giacca.name], lato * a, z)
            if g:
                d = min(d, g[0] - 0.012 * k)
            V.append(CENTRO + Vector((math.sin(lato * a) * d, -math.cos(a) * d, z)))
            # la lana del davanti, da una parte all'altra e ritorno: le coste restano verticali
            t = math.degrees(a) - 21
            t = abs((t + 14) % 56 - 28) - 14
            uv.append((math.radians(t), min(1.125 * k + abs(z - 1.125 * k), 1.36 * k)))  # sotto c'e' la fibbia
    n = len(angoli)
    for i in range(len(quote) - 1):
        for j in range(n - 1):
            if quote[i] > 1.17 * k and angoli[j] > math.radians(140):
                continue  # il retro c'e' gia'
            f = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]
            F.append(f if lato > 0 else f[::-1])
    return V, uv, F


for nome, passo_a, passo_z in (("w_farsetto_sotto", 4, 0.02), ("w_farsetto_sotto_l1", 8, 0.041)):
    meta = bpy.data.objects.get(nome)
    if meta is None:
        continue
    fonte = bpy.data.objects[nome.replace("_sotto", "")]
    for lato in (1, -1):
        V, uv, F = pezza(lato, passo_a, passo_z)
        me = bpy.data.meshes.new("fianco")
        me.from_pydata(V, [], F)
        me.shade_smooth()
        me.materials.append(meta.data.materials[0])
        u = me.uv_layers.new(name=meta.data.uv_layers.active.name)
        lunghe = 0
        for p in me.polygons:
            q = [uv[me.loops[i].vertex_index] for i in p.loop_indices]
            c = [lana(*x)[0] for x in q]
            if max((c[0] - x).length for x in c) > 0.03:  # a cavallo di due pezzi: si resta su uno
                c = [lana(*x, da=tuple(np.mean(q, 0)))[0] for x in q]
            lunghe += max((c[0] - x).length for x in c) > 0.06
            for i, x in zip(p.loop_indices, c):
                u.data[i].uv = x
        print(nome, "sinistra" if lato > 0 else "destra", len(F) * 2, "triangoli, UV strappate:", lunghe)
        o = bpy.data.objects.new("fianco", me)
        bpy.context.scene.collection.objects.link(o)
        nomi = {g.index: g.name for g in fonte.vertex_groups}
        kd = [(v.co, v.groups) for v in fonte.data.vertices]
        punti = np.array([c[:] for c, _ in kd])
        for i, v in enumerate(V):
            vicino = np.argsort(((punti - np.array(v)) ** 2).sum(1))[:4]
            for j in vicino:
                for g in kd[j][1]:
                    n_ = nomi[g.group]
                    vg = o.vertex_groups.get(n_) or o.vertex_groups.new(name=n_)
                    vg.add([i], g.weight / 4, "ADD")
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        meta.hide_set(False)
        meta.select_set(True)
        bpy.context.view_layer.objects.active = meta
        bpy.ops.object.join()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)
