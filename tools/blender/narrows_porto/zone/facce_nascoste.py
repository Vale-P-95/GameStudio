"""Toglie da un modello le facce che non si vedono da nessun punto: dentro i giunti, dietro i conci, sotto il lastrico.

Da piu' punti di ogni faccia partono raggi verso fuori: se nessuno esce all'aperto, da fuori nessuno puo' vedere la faccia. Non cambia la
forma, e le normali restano quelle di prima, quindi nemmeno la luce. Le facce grandi restano sempre: il fondo di malta dietro i conci e' un
rettangolo lungo un muro, si vede solo dai giunti e pochi raggi non li trovano. I raggi partono dai triangoli, non dai quadrilateri: una
faccia ondulata di tre centimetri farebbe ombra a se stessa, e nella pietra restava un buco. Le facce di `due_facce` (alghe, tele) restano e non coprono le altre.
"""
import math
import multiprocessing
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LONTANO = 40.0  # un raggio che arriva qui senza toccare niente e' uscito (m)
RAGGI = 20
STACCO = 0.004
GRANDE = 0.45  # una faccia con un lato cosi' lungo resta (m)
_albero, _facce, _fuori = None, None, LONTANO


def _emisfero(n):
    """Direzioni sparse in modo uniforme attorno a +z, le piu' dritte per prime."""
    i = np.arange(n) + 0.5
    z, a = 1 - i / n * 0.97, i * math.pi * (3 - math.sqrt(5))
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


VERSI = _emisfero(RAGGI)


def _vista(q):
    for tri in q[[(0, k, k + 1) for k in range(1, len(q) - 1)]]:
        n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        lungo = np.linalg.norm(n)
        if lungo < 1e-9:
            continue
        n /= lungo
        t = np.cross(n, (1, 0, 0) if abs(n[0]) < 0.8 else (0, 1, 0))
        t /= np.linalg.norm(t)
        versi = [Vector(v) for v in VERSI @ np.stack([t, np.cross(n, t), n])]
        centro = tri.mean(0)
        punti = [Vector(p) for p in np.r_[[centro], centro + (tri - centro) * 0.85] + n * STACCO]
        if any(_albero.ray_cast(p, v, _fuori)[0] is None for v in versi for p in punti):
            return True
    return False


def _viste(quali):
    return [_vista(_facce[i]) for i in quali]


def togli(oggetti, due_facce=(), altri=(), fuori=LONTANO):
    """Accorcia ogni maglia alle facce che si vedono; `altri` coprono e basta. Ritorna quante facce aveva e quante ne restano, per nome.

    `fuori`: quanta strada libera deve trovare un raggio (m). In una stanza nessun raggio esce all'aperto: li' va messa poco piu' di una fessura,
    altrimenti sparisce tutto quello che si vede da dentro."""
    global _albero, _facce, _fuori
    _fuori = fuori
    punti, giri, base, _facce, di_chi, conti = [], [], 0, [], [], {}
    for o in [*oggetti, *altri]:
        m = o.data
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        doppia = [s is not None and s.name in due_facce for s in m.materials]
        for p in m.polygons:
            if doppia[p.material_index]:
                continue
            giro = list(p.vertices)
            giri += [[base + giro[0], base + giro[k], base + giro[k + 1]] for k in range(1, len(giro) - 1)]
            q = v[giro]
            if o in oggetti and np.linalg.norm(q - np.roll(q, 1, 0), axis=1).max() < GRANDE:
                _facce.append(q)
                di_chi.append((o.name, p.index))
        punti.append(v)
        base += len(v)
    _albero = BVHTree.FromPolygons(np.concatenate(punti).tolist(), giri)
    n = os.cpu_count() or 1
    gruppi = np.array_split(np.random.default_rng(1).permutation(len(_facce)), n * 8)
    with multiprocessing.get_context("fork").Pool(n) as squadra:
        esiti = squadra.map(_viste, gruppi)
    via = {}
    for g, e in zip(gruppi, esiti):
        for i, vista in zip(g, e):
            if not vista:
                via.setdefault(di_chi[i][0], []).append(di_chi[i][1])
    for o in oggetti:
        conti[o.name] = (len(o.data.polygons), len(o.data.polygons) - len(via.get(o.name, ())))
        if o.name in via:
            _accorcia(o.data, np.array(via[o.name]))
    _albero = _facce = None
    return conti


def _accorcia(m, via):
    """Toglie le facce `via` e rimette agli angoli rimasti le normali che avevano."""
    import bmesh

    normali = np.array([tuple(c.vector) for c in m.corner_normals])
    tieni = np.ones(len(m.polygons), bool)
    tieni[via] = False
    angoli = np.concatenate([np.arange(p.loop_start, p.loop_start + p.loop_total) for p in m.polygons if tieni[p.index]])
    b = bmesh.new()
    b.from_mesh(m)
    b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.faces[i] for i in via], context="FACES")
    b.to_mesh(m)
    b.free()
    assert len(m.loops) == len(angoli)
    m.normals_split_custom_set(normali[angoli].tolist())
