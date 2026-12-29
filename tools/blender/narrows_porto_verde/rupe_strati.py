"""Una rupe intera a strati inclinati, scolpita su un volume grigio.

I banchi, le fratture verticali e le cenge si calcolano dal posto nel mondo, quindi continuano da un pezzo all'altro e girano
gli spigoli. `scolpisci` riceve la pelle fitta del volume e la restituisce rotta in blocchi; `spezza` la divide in tratti,
con le stesse normali ai bordi, perche' il motore alleggerisca da solo quelli lontani.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils.kdtree import KDTree

PENDENZA = (0.16, -0.10)  # quanto salgono gli strati andando verso est e verso il mare; lo shader usa gli stessi numeri
_caso = np.random.default_rng(7)


def rumore(p, s, seme=0):
    """Rumore di valore, liscio, da -1 a 1; `p` (n, 2 o 3) in metri, `s` quante volte al metro."""
    p = np.asarray(p, float)
    if p.shape[-1] == 2:
        p = np.c_[p, np.zeros(len(p))]
    q = p * s + 1000 + seme * 17.3
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    tot = 0
    for k in range(8):
        d = np.array([k & 1, k >> 1 & 1, k >> 2])
        a = i + d
        h = (a[:, 0] * 374761393 + a[:, 1] * 668265263 + a[:, 2] * 1274126177 + seme * 9176) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        h = ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1
        tot = tot + h * np.prod(np.where(d, f, 1 - f), 1)
    return tot


def frattale(p, s, seme=0, n=4):
    return sum(rumore(p, s * 2.03 ** k, seme + k) / 2 ** k for k in range(n))


def sfuma(t, a, b):
    t = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _confini(spessori, da, a):
    q, giro = [da], 0
    while q[-1] < a:
        q.append(q[-1] + spessori(giro))
        giro += 1
    return np.array(q)


# banchi grossi e sfoglie sottili che si alternano; ogni quattro o cinque metri un gradino vero
BANCHI = _confini(lambda i: _caso.choice((0.35, 0.5, 0.75, 1.1, 1.6)) * _caso.uniform(0.85, 1.15) if i % 3 else _caso.uniform(0.16, 0.4), -30.0, 60.0)
GRADINI = _confini(lambda i: _caso.uniform(2.8, 6.4), -30.0, 60.0)


def _sorte(*chiavi):
    """Da 0 a 1, sempre lo stesso per lo stesso blocco."""
    h = np.zeros(len(chiavi[0]), np.int64)
    for i, k in enumerate(chiavi):
        h = (h ^ (np.asarray(k, np.int64) * (73856093, 19349663, 83492791, 50331653)[i])) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def _strato(quota, confini):
    """Quale strato, e quanto dista il suo bordo (m)."""
    i = np.clip(np.searchsorted(confini, quota) - 1, 0, len(confini) - 2)
    return i, np.minimum(quota - confini[i], confini[i + 1] - quota)


def rilievo(p, n, rumore, frattale):
    """In ogni punto `p` della faccia di normale `n`: quanto esce la forma grande (m), quanto i blocchi, quanto e' fessura (0-1)."""
    quota = p[:, 1] + PENDENZA[0] * p[:, 0] + PENDENZA[1] * p[:, 2] + 0.45 * rumore(p, 0.07, 3) + 0.10 * rumore(p, 0.45, 5)
    banco, d_banco = _strato(quota, BANCHI)
    gradino, d_gradino = _strato(quota, GRADINI)
    sottile = (BANCHI[banco + 1] - BANCHI[banco]) < 0.45
    # le fratture seguono due direzioni quasi ad angolo retto e scendono dritte per tutto il gradino
    a = math.radians(11)
    lungo = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), p[:, 2] * math.cos(a) - p[:, 0] * math.sin(a))
    lungo = lungo + 1.9 * rumore(p * (1, 0.15, 1), 0.11, 13) + 0.55 * rumore(p * (1, 0.35, 1), 0.28, 11) - 0.12 * quota
    sfalsa = _sorte(gradino, gradino * 3) * 7.0
    grande = (lungo + sfalsa) / 3.4
    c_grande = np.floor(grande)
    d_grande = (0.5 - np.abs(grande - c_grande - 0.5)) * 3.4
    piccola = (lungo + sfalsa + _sorte(banco, banco * 5) * 1.1) / 1.45
    c_piccola = np.floor(piccola)
    d_piccola = (0.5 - np.abs(piccola - c_piccola - 0.5)) * 1.45
    massiccio = np.where(_sorte(gradino, gradino * 7 + 2) > 0.6, 0.5, 1.0)  # qui la roccia e' intera, la' e' tutta a blocchi
    forma = np.where(gradino % 2, 0.55, -0.45) + 0.4 * (_sorte(gradino, gradino + 9) - 0.5) + 1.0 * rumore(p, 0.075, 31)  # cenge e pance
    forma += 1.6 * (_sorte(gradino, c_grande) - 0.5)  # pilastri fra due fratture
    fuori = np.where(sottile, 0.16, 0.50) * massiccio * (_sorte(banco, c_piccola, gradino) - 0.5) - 0.22 * sottile
    fuori -= 0.9 * (_sorte(banco, c_piccola, gradino + 40) < 0.07 * massiccio)  # un blocco caduto lascia la nicchia
    fuori += 0.20 * frattale(p, 0.5, 41, 3)
    lamine = np.c_[quota * 2.6, lungo * 0.22, np.zeros(len(p))]
    fuori += 0.10 * rumore(lamine, 1.0, 43)  # le lamine dentro ogni banco
    aperta = np.where(_sorte(gradino, np.round(grande) + 99) > 0.45, 1.0, 0.2)  # non tutte si vedono: niente scacchiera
    ritta = aperta * np.exp(-((d_grande / 0.24) ** 2)) + np.exp(-((d_piccola / 0.09) ** 2)) * 0.35 * massiccio * ~sottile  # le fratture verticali comandano
    fessura = np.exp(-((d_banco / 0.08) ** 2)) * 0.45 + ritta + np.exp(-((d_gradino / 0.10) ** 2)) * 0.5
    fessura = np.clip(fessura, 0, 1)
    return forma, fuori - 0.30 * fessura - 0.45 * np.clip(ritta, 0, 1), fessura


def spalla(p, n, spinta, rumore, larga=3.2):
    """Dove la parete diventa cima: la spinta della parete accompagna il bordo, che si arrotonda e si rompe.

    Restituisce la spinta per ogni punto e di quanto scende."""
    parete = np.abs(n[:, 1]) < 0.5
    alto = parete & (n[:, 1] > -0.2)
    albero = KDTree(int(alto.sum()))
    indici = np.flatnonzero(alto)
    for i in indici:
        albero.insert(p[i], int(i))
    albero.balance()
    spinta, giu = spinta.copy(), np.zeros(len(p))
    morso = np.clip(0.55 + 0.9 * rumore(p, 0.21, 71) + 0.35 * rumore(p, 0.7, 73), 0.1, 1.6)
    for i in np.flatnonzero(n[:, 1] >= 0.5):
        _, j, d = albero.find(p[i])
        k = max(1 - d / larga, 0.0) ** 2
        spinta[i] = spinta[j] * k
        giu[i] = 1.5 * morso[i] * k
    return spinta, giu


def rimaglia(me, passo):
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", passo
    fatto = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return fatto


def riduci(me, quanti):
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = min(1.0, quanti / max(sum(len(q.vertices) - 2 for q in me.polygons), 1))
    fatto = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return fatto


def leggi(me):
    """Punti e normali in coordinate di Godot."""
    v, n = np.empty(len(me.vertices) * 3), np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    me.vertex_normals.foreach_get("vector", n)
    v, n = v.reshape(-1, 3), n.reshape(-1, 3)
    return np.c_[v[:, 0], v[:, 2], -v[:, 1]], np.c_[n[:, 0], n[:, 2], -n[:, 1]]


def togli(me, via):
    """Leva le facce il cui centro (Godot) soddisfa `via`: quelle che nessuno puo' vedere."""
    c = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("center", c)
    c = c.reshape(-1, 3)
    b = bmesh.new()
    b.from_mesh(me)
    b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(via(np.c_[c[:, 0], c[:, 2], -c[:, 1]]))], context="FACES")
    b.to_mesh(me)
    b.free()


def spezza(me, nome, passo, spigolo=38.0):
    """Tratti larghi `passo` metri, ognuno una maglia, con spigoli vivi e normali continue da un tratto all'altro."""
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(spigolo))
    normali = np.empty(len(me.loops) * 3)
    me.corner_normals.foreach_get("vector", normali)
    normali = normali.reshape(-1, 3)
    p, _ = leggi(me)
    colori = np.empty(len(me.vertices) * 4)
    me.color_attributes["Color"].data.foreach_get("color", colori)
    colori = colori.reshape(-1, 4)
    centri = np.array([p[list(q.vertices)].mean(0) for q in me.polygons])
    dove = np.floor(centri[:, [0, 2]] / passo).astype(int)
    pezzi = []
    for k, cella in enumerate(np.unique(dove, axis=0)):
        facce = [me.polygons[i] for i in np.flatnonzero((dove == cella).all(1))]
        usati = np.unique([v for q in facce for v in q.vertices])
        nuovo = {int(v): i for i, v in enumerate(usati)}
        m = bpy.data.meshes.new(f"{nome}_{k}")
        m.from_pydata([me.vertices[int(v)].co for v in usati], [], [[nuovo[v] for v in q.vertices] for q in facce])
        m.polygons.foreach_set("use_smooth", [True] * len(facce))
        m.uv_layers.new(name="UVMap")
        m.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", colori[usati].astype(np.float32).ravel())
        m.normals_split_custom_set(normali[[i for q in facce for i in q.loop_indices]].tolist())
        pezzi.append(m)
    return pezzi
