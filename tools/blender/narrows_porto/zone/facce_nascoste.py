"""Toglie da un modello le facce che non si vedono da nessun punto: dentro i giunti, dietro i conci, sotto il lastrico.

Da piu' punti di ogni faccia partono raggi verso fuori: se nessuno esce all'aperto, da fuori nessuno puo' vedere la faccia. Non cambia la
forma, e le normali restano quelle di prima, quindi nemmeno la luce. Le facce di `due_facce` (alghe, tele) restano e non coprono le altre.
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
_albero, _facce = None, None


def _emisfero(n):
    """Direzioni sparse in modo uniforme attorno a +z, le piu' dritte per prime."""
    i = np.arange(n) + 0.5
    z, a = 1 - i / n * 0.97, i * math.pi * (3 - math.sqrt(5))
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


VERSI = _emisfero(RAGGI)


def _viste(quali):
    fuori = []
    for i in quali:
        q, n = _facce[i]
        t = np.cross(n, (1, 0, 0) if abs(n[0]) < 0.8 else (0, 1, 0))
        t /= np.linalg.norm(t)
        versi = [Vector(v) for v in VERSI @ np.stack([t, np.cross(n, t), n])]
        centro = q.mean(0)
        punti = [Vector(p) for p in np.r_[[centro], centro + (q - centro) * 0.88] + n * STACCO]
        fuori.append(any(_albero.ray_cast(p, v, LONTANO)[0] is None for v in versi for p in punti))
    return fuori


def togli(oggetti, due_facce=(), altri=()):
    """Accorcia ogni maglia alle facce che si vedono; `altri` coprono e basta. Ritorna quante facce aveva e quante ne restano, per nome."""
    global _albero, _facce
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
            giri.append([base + k for k in giro])
            if o in oggetti:
                _facce.append((v[giro], np.array(p.normal)))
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
