"""La porta dell'approdo dall'interno (tavola 305, metà sinistra): pareti di roccia muschiosa, grande
arco sulla scala, vegetazione e acqua che gocciola sulla saracinesca, salice, barca e pali marci.

Uso:  python tools/blender/sentina_approdo.py [uscita] [nomi...]
Coordinate come in Godot, metri; il fronte guarda verso +z. I materiali sono quelli di SentinaProps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_model
from sentina_model import Model, Matrix, Vector
from sentina_exterior import Piece, column, crooked, hanging, ivy_fall, leaf_card, limb, moss_clump

import bmesh

sentina_model.TILE.update({"rock_grey": 6.0, "glass_violet": 1.0})
UP = Vector((0, 1, 0))
DARK, MOSS = "wood_salt_scuro", "wood_salt_muschio"
HALF_X = 4.7  # mezza lunghezza delle pareti lunghe (x -47.7..-38.3)


def boulder(m, at, size, surface="rock_grey", cap="moss", turn=None):
    """Un masso sfaccettato col muschio sopra."""
    r = m.random
    piece = bmesh.new()
    bmesh.ops.create_icosphere(piece, subdivisions=2, radius=0.5)
    for v in piece.verts:
        v.co *= r.uniform(0.78, 1.22)
    bmesh.ops.scale(piece, vec=size, verts=piece.verts)
    basis = Matrix.Rotation(r.uniform(-0.35, 0.35) if turn is None else turn, 3, "Y")
    m.add(piece, Vector(at), basis, surface, 1, 0.0, cap)


def rope_wrap(m, at, radius, turns=4):
    for k in range(turns):
        m.ring(radius, 0.03, Vector(at) + UP * k * 0.055, "rope", "y", 14, 5)


def pile(m, at, high, radius, lean=(0.0, 0.0), rope=True):
    """Un palo marcio: fusto storto, testa slabbrata, muschio al piede e in cima."""
    r = m.random
    base = Vector(at)
    top = base + Vector((lean[0], high, lean[1]))
    limb(m, [base - UP * 0.05, base.lerp(top, 0.5) + Vector((r.uniform(-0.03, 0.03), 0, 0)), top], radius,
         radius * 0.82, r.choice((DARK, MOSS)), 9)
    for k in range(4):
        a = math.tau * k / 4 + r.uniform(-0.5, 0.5)
        p = top + Vector((math.cos(a), 0, math.sin(a))) * radius * 0.45
        m.beam(p - UP * 0.05, p + UP * r.uniform(0.04, 0.14), radius * 0.35, radius * 0.25, DARK, bevel=0.01)
    moss_clump(m, top + UP * 0.02, radius * 0.95)
    moss_clump(m, base + UP * 0.03, radius * 1.6)
    if rope:
        rope_wrap(m, base.lerp(top, 0.55), radius * 1.02)


def coil(m, at, radius=0.24):
    for k in range(3):
        m.ring(radius - k * 0.04, 0.032, Vector(at) + UP * (0.03 + k * 0.045), "rope", "y", 18, 5)


def rope_run(m, a, b, sag=0.2, parts=8):
    a, b = Vector(a), Vector(b)
    points = [a.lerp(b, k / parts) - UP * sag * 4 * (k / parts) * (1 - k / parts) for k in range(parts + 1)]
    for p, q in zip(points, points[1:]):
        m.beam(p, q + (q - p) * 0.08, 0.045, 0.045, "rope", bevel=0.012)


def rocks(seed, gap=None):
    """Una parete lunga di roccia; l'origine a terra contro il muro, al centro. `gap` = (x0, x1):
    la fenditura da cui entra la nebbia violetta della palude."""
    m = Piece(seed)
    r = m.random
    x = -HALF_X + 0.25
    i = 0
    while x < HALF_X - 0.2:
        wide = r.uniform(0.38, 0.62)
        inside = gap and gap[0] - 0.25 < x < gap[1] + 0.25
        high = r.uniform(0.35, 0.75) if inside else r.uniform(2.3, 4.0)
        column(m, (x, -0.02 + r.uniform(-0.04, 0.08)), wide, r.uniform(0.2, 0.34), -0.1, high,
               surface="rock_grey" if i % 3 else "crag_grey", sides=8, seed=seed + i)
        x += wide * 1.35
        i += 1
    # Massi al piede e cenge a mezza altezza: rompono la riga del pavimento e del soffitto.
    for _ in range(24):
        x = r.uniform(-HALF_X + 0.3, HALF_X - 0.3)
        s = r.uniform(0.25, 0.6)
        boulder(m, (x, s * 0.16, r.uniform(0.12, 0.3)), (s * 1.3, s * 0.75, s * 0.8))
    for _ in range(46):
        x = r.uniform(-HALF_X + 0.3, HALF_X - 0.3)
        y = r.uniform(0.9, 3.9)
        if gap and gap[0] - 0.3 < x < gap[1] + 0.3 and y < 3.3:
            continue
        s = r.uniform(0.4, 0.95)
        boulder(m, (x, y, r.uniform(0.0, 0.14)), (s * 1.4, s * 0.62, s * 0.55),
                "rock_grey" if r.random() < 0.65 else "ashlar_moss")
    # La volta di roccia che morde il soffitto.
    for k in range(17):
        x = -HALF_X + 0.3 + k * (HALF_X * 2 - 0.6) / 16
        boulder(m, (x, 3.92 + r.uniform(-0.1, 0.05), 0.2), (0.9, r.uniform(0.45, 0.75), r.uniform(0.6, 0.95)),
                "crag_grey", None)
    for _ in range(12):
        x = r.uniform(-HALF_X + 0.4, HALF_X - 0.4)
        if gap and gap[0] - 0.2 < x < gap[1] + 0.2:
            continue
        ivy_fall(m, (x, r.uniform(2.6, 3.8), r.uniform(0.36, 0.46)), (0, 0, 1), r.uniform(0.5, 1.7),
                 r.uniform(0.35, 0.65))
    for _ in range(55):
        x = r.uniform(-HALF_X + 0.3, HALF_X - 0.3)
        moss_clump(m, (x, r.uniform(0.4, 3.7), r.uniform(0.22, 0.34)), r.uniform(0.1, 0.24))
    if gap:
        a, b = gap
        mid, wide = (a + b) / 2, b - a
        m.box((wide + 0.5, 3.2, 0.03), (mid, 2.0, 0.02), "glass_violet", bevel=0.0)
        for k in range(5):
            at = (a + wide * (k + 0.5) / 5 + r.uniform(-0.1, 0.1), 0.3, 0.04)
            limb(m, crooked(m, at, (r.uniform(-0.3, 0.3), 1, 0), r.uniform(1.4, 2.8), 5, 0.25), 0.05, 0.01,
                 "bark_dead", 4)
        for k in range(10):
            m.card(((a + k * wide / 10 - 0.25, 0.4, 0.09), (a + k * wide / 10 + 0.35, 0.4, 0.09),
                    (a + k * wide / 10 + 0.35, 1.3 + 0.3 * (k % 3), 0.09),
                    (a + k * wide / 10 - 0.25, 1.3 + 0.3 * (k % 3), 0.09)), "cattail")
        for k in range(12):
            hanging(m, (a - 0.2 + r.random() * (wide + 0.4), r.uniform(3.4, 3.9), r.uniform(0.2, 0.4)),
                    r.uniform(1.0, 2.4), r.uniform(0.35, 0.55), angle=r.uniform(-0.3, 0.3), sway=0.05)
        for side in (a - 0.12, b + 0.12):
            for k in range(6):
                boulder(m, (side + r.uniform(-0.12, 0.12), 0.3 + k * 0.58, 0.14), (0.5, 0.75, 0.5))
    return m


def gate():
    """Il vestito della saracinesca (stessa posa di water_gate): la galleria buia dietro le sbarre,
    il secondo giro di conci muschiosi, le barbe d'edera e l'acqua che gocciola dalle punte."""
    m = Piece(3501)
    r = m.random
    # La galleria: fondo buio e ghiere che si allontanano.
    m.box((3.8, 4.0, 0.02), (0, 2.0, -0.085), "dark", bevel=0.0)
    for n, (half, spring, look) in enumerate(((1.55, 1.9, "ashlar_moss"), (1.05, 1.45, "rock_grey"))):
        z = -0.06 + n * 0.012
        if n:
            m.box((half * 2.9, spring + 1.5, 0.004), (0, (spring + 1.5) / 2, z - 0.012), "dark", bevel=0.0)
        for side in (-1.0, 1.0):
            for k in range(int(spring / 0.42)):
                m.box((0.3 - n * 0.08, 0.39, 0.03), (side * half, 0.22 + k * 0.42, z), look, bevel=0.01,
                      jitter=0.08)
        for k in range(11):
            a = math.pi * (k + 0.5) / 11
            m.box((half * 0.27, 0.27 - n * 0.07, 0.03),
                  (-math.cos(a) * half, spring + math.sin(a) * half, z), look,
                  Matrix.Rotation(a - math.pi / 2, 3, "Z").inverted(), bevel=0.01, jitter=0.06)
    m.box((0.14, 0.2, 0.02), (0.55, 1.35, -0.02), "glow", bevel=0.01)
    m.box((0.22, 0.05, 0.05), (0.55, 1.49, -0.01), "iron_worn_nero", bevel=0.008)
    m.box((1.9, 0.02, 0.5), (0, 0.115, 0.25), "pool", bevel=0.0)
    # Conci grandi e irregolari attorno all'arco, schiacciati sotto il soffitto.
    for k in range(13):
        a = math.pi * (k + 0.5) / 13
        at = (-math.cos(a) * 2.75, min(2.3 + math.sin(a) * 2.75, 3.82), 0.42)
        basis = Matrix.Rotation(a - math.pi / 2, 3, "Z").inverted()
        m.box((0.62, r.uniform(0.42, 0.55), r.uniform(0.3, 0.45)), at,
              "ashlar_moss" if k % 4 else "rock_grey", basis, bevel=0.09, jitter=0.1)
    for side in (-1.0, 1.0):
        for k in range(5):
            m.box((r.uniform(0.5, 0.75), 0.44, 0.45), (side * 2.78, 0.23 + k * 0.47, 0.34),
                  "ashlar_moss" if k % 2 else "ashlar", bevel=0.09, jitter=0.08)
        # Contrafforti di roccia fino agli angoli della stanza.
        for k in range(7):
            boulder(m, (side * (3.45 + r.uniform(-0.12, 0.1)), 0.25 + k * 0.6, 0.35),
                    (0.75, 0.82, r.uniform(0.55, 0.85)))
        for k in range(5):
            ivy_fall(m, (side * r.uniform(2.2, 3.55), r.uniform(2.8, 3.95), 0.82), (0, 0, 1),
                     r.uniform(1.0, 2.6), r.uniform(0.6, 0.95))
    # Barbe di muschio sul colmo dell'arco.
    for k in range(17):
        x = -2.3 + k * 4.6 / 16
        y = min(2.3 + math.sqrt(max(2.5 ** 2 - x * x, 0.1)), 3.9)
        moss_clump(m, (x, y, 0.64), r.uniform(0.18, 0.3))
        if abs(x) > 0.7 and k % 2:
            ivy_fall(m, (x, y, 0.7), (0, 0, 1), r.uniform(0.35, 0.9), 0.55)
        else:
            leaf_card(m, (x, y - 0.12, 0.66), (0, 0, 1), r.uniform(0.35, 0.55))
    # Fili d'acqua e gocce dalle punte; due veli più larghi ai lati.
    for k in range(10):
        x = -1.9 + k * 3.8 / 9
        top = 1.3
        low = r.uniform(0.15, 0.85)
        m.box((0.016, top - low, 0.012), (x, (top + low) / 2, 0.03), "water", bevel=0.0)
        for j in range(2):
            m.box((0.03, 0.07, 0.03), (x, low - 0.14 - j * r.uniform(0.15, 0.25), 0.03), "water", bevel=0.012)
    for x in (-1.45, 1.2):
        for k in range(4):
            high = r.uniform(0.7, 1.3)
            m.box((0.014, high, 0.008), (x + k * 0.09, 0.1 + high / 2, 0.0), "water", bevel=0.0)
        for k in range(7):
            moss_clump(m, (x + r.uniform(-0.1, 0.5), 0.12, r.uniform(0.0, 0.2)), 0.09)
    return m


def stair_arch():
    """Il grande arco di pietra muschiosa che incornicia la scala; l'origine a terra, fronte verso
    la stanza."""
    m = Piece(3502)
    r = m.random
    half, spring = 2.03, 1.35
    for side in (-1.0, 1.0):
        for k in range(3):
            wide = 0.78 if k % 2 else 0.64
            m.box((wide, 0.43, 0.46), (side * (half + wide / 2), 0.23 + k * 0.45, 0.14),
                  "ashlar_moss" if k != 1 else "ashlar", bevel=0.09, jitter=0.04)
        m.box((0.9, 0.16, 0.6), (side * (half + 0.4), spring + 0.03, 0.18), "ashlar_moss", bevel=0.05)
    count = 13
    for i in range(count):
        a = math.pi * (i + 0.5) / count
        radius = half + 0.33
        tall = 0.78 if i == count // 2 else r.uniform(0.6, 0.68)
        m.box((math.pi * radius / count * 0.95, tall, 0.46 if i != count // 2 else 0.6),
              (-math.cos(a) * radius, spring + 0.08 + math.sin(a) * radius, 0.14),
              "ashlar_moss" if i % 3 else "ashlar", Matrix.Rotation(a - math.pi / 2, 3, "Z").inverted(),
              bevel=0.08, jitter=0.03)
    # Timpani pieni fino al soffitto e fianchi di roccia fino agli angoli.
    for side in (-1.0, 1.0):
        for x, y, w, h in ((2.45, 2.75, 0.9, 0.55), (2.6, 2.2, 0.75, 0.55), (2.1, 3.3, 1.0, 0.55),
                           (2.9, 3.35, 0.8, 0.6), (1.2, 3.82, 1.0, 0.36), (3.0, 2.8, 0.7, 0.55),
                           (3.0, 1.7, 0.6, 0.5)):
            m.box((w, h, 0.26), (side * x, y, 0.04), "ashlar_moss", bevel=0.07, jitter=0.05)
        for k in range(7):
            boulder(m, (side * (3.3 + r.uniform(-0.1, 0.15)), 0.22 + k * 0.6, 0.12),
                    (0.85, 0.8, r.uniform(0.5, 0.75)))
        for k in range(6):
            ivy_fall(m, (side * r.uniform(2.15, 3.5), r.uniform(2.6, 3.9), 0.45), (0, 0, 1),
                     r.uniform(0.8, 2.6), r.uniform(0.55, 0.9))
        # La lanterna a braccio sul piedritto, come nella tavola.
        x = side * 2.5
        m.box((0.1, 0.5, 0.05), (x, 2.1, 0.42), "iron_worn_nero", bevel=0.01)
        m.beam((x, 2.28, 0.42), (x, 2.3, 0.8), 0.05, 0.05, "iron_worn_nero", bevel=0.01)
        m.beam((x, 1.92, 0.42), (x, 2.27, 0.72), 0.035, 0.035, "iron_worn_nero", bevel=0.006)
        m.box((0.2, 0.3, 0.2), (x, 2.0, 0.78), "glow", bevel=0.02)
        for y in (2.19, 1.82):
            m.box((0.3, 0.07, 0.3), (x, y, 0.78), "iron_worn_nero", bevel=0.02)
        for dx in (-0.11, 0.11):
            for dz in (-0.11, 0.11):
                m.box((0.03, 0.34, 0.03), (x + dx, 2.0, 0.78 + dz), "iron_worn_nero", bevel=0.0)
    for k in range(19):
        a = math.pi * (k + 0.5) / 19
        at = (-math.cos(a) * (half + 0.62), spring + math.sin(a) * (half + 0.62), 0.36)
        moss_clump(m, at, r.uniform(0.14, 0.27))
        if k % 2:
            leaf_card(m, (at[0], at[1] - 0.1, 0.4), (0, 0, 1), r.uniform(0.35, 0.6))
    for x in (-1.1, -0.55, 0.7, 1.35):
        y = spring + math.sqrt(half * half - x * x) + 0.1
        m.box((0.012, 0.3, 0.012), (x, y - 0.2, 0.36), "water", bevel=0.0)
        m.box((0.03, 0.07, 0.03), (x, y - 0.55, 0.36), "water", bevel=0.012)
    return m


def water():
    """L'acqua nera ai lati del pontile, ninfee, muschio e foglie sul lastricato; l'origine al centro
    della stanza, a filo del pavimento."""
    m = Piece(3503)
    r = m.random
    # Canali: (x0, x1, lato, bordo interno).
    runs = [(-4.7, 1.45, -1, 2.84), (-4.7, 1.45, 1, 2.84), (1.45, 4.65, 1, 2.2), (1.45, 4.65, -1, 2.95)]
    for x0, x1, side, inner in runs:
        m.box((x1 - x0, 0.02, 3.7 - inner), ((x0 + x1) / 2, 0.004, side * (3.7 + inner) / 2), "pool", bevel=0.0)
        # Il cordolo di pietre bagnate (il pontile copre il primo tratto).
        x = max(x0, 1.45)
        while x < x1 - 0.2:
            wide = r.uniform(0.35, 0.6)
            m.box((wide - 0.03, 0.1, 0.2), (x + wide / 2, 0.035, side * (inner - 0.06)),
                  "ashlar_moss", bevel=0.035, jitter=0.1)
            x += wide
        for _ in range(int((x1 - x0) * 3)):
            at = (r.uniform(x0 + 0.15, x1 - 0.15), 0.02, side * r.uniform(inner + 0.1, 3.4))
            size = r.uniform(0.06, 0.14)
            m.cylinder(size, 0.008, at, r.choice(("moss", "leaf", "moss")), "y", 9, bevel=0.0)
    # Muschio nelle fughe e foglie, fitti ai bordi e radi sul passaggio.
    for _ in range(240):
        x = r.uniform(1.4, 4.6)
        z = r.choice((-1, 1)) * (abs(r.gauss(0, 1.0)) * -0.8 + 2.9)
        m.box((r.uniform(0.04, 0.16), 0.006, r.uniform(0.03, 0.1)), (x, 0.004 + r.random() * 0.004, z),
              r.choice(("moss", "moss", "leaf", "turf")), Matrix.Rotation(r.uniform(0, 3.1), 3, "Y"), bevel=0.0)
    return m


def punt():
    """La barca a fondo piatto legata al suo palo; l'origine sul fondo, lunga 2,9 m in x."""
    m = Model(3504)
    half_l, half_w = 1.45, 0.48

    def side_points(side, y, spread):
        return [Vector((x, y + (0.16 if abs(x) > 1.2 else 0.0), side * w * spread))
                for x, w in ((-half_l, 0.2), (-1.0, 0.42), (-0.35, half_w), (0.35, half_w), (1.0, 0.4), (half_l, 0.1))]

    for side in (-1.0, 1.0):
        for k, (y, spread, look) in enumerate(((0.1, 0.82, DARK), (0.23, 0.94, "wood_salt"), (0.36, 1.03, DARK))):
            points = side_points(side, y, spread)
            for a, b in zip(points, points[1:]):
                m.beam(a, b + (b - a) * 0.05, 0.05, 0.15, look, bevel=0.012)
        points = side_points(side, 0.45, 1.07)
        for a, b in zip(points, points[1:]):
            m.beam(a, b + (b - a) * 0.05, 0.09, 0.06, MOSS, bevel=0.018)
        for x in (-0.7, 0.0, 0.7):
            m.beam((x, 0.06, side * 0.34), (x, 0.44, side * 0.49), 0.05, 0.05, DARK, bevel=0.01)
    for z, long in ((-0.24, 2.4), (-0.08, 2.7), (0.08, 2.7), (0.24, 2.4)):
        m.box((long, 0.05, 0.15), (0, 0.06, z), "wood_salt", bevel=0.012)
    for x, w in ((-half_l, 0.4), (half_l, 0.2)):
        m.box((0.09, 0.45, w), (x, 0.38, 0), DARK, bevel=0.025)
    for x, w in ((-0.55, 0.96), (0.55, 0.95)):
        m.box((0.24, 0.05, w), (x, 0.32, 0), "wood_salt", bevel=0.015)
    # Il remo posato di traverso, la corda in fondo e la sagola a prua.
    m.beam((-1.05, 0.42, -0.2), (1.15, 0.52, 0.18), 0.05, 0.05, "wood_salt", bevel=0.012)
    m.beam((-1.45, 0.4, -0.27), (-1.0, 0.42, -0.19), 0.17, 0.03, "wood_salt", bevel=0.01)
    coil(m, (0.95, 0.08, 0.0), 0.2)
    m.ring(0.07, 0.015, (-1.5, 0.45, 0.0), "iron_worn_ruggine", "x", 10, 4)
    return m


def piles():
    """Tre pali marci di altezze diverse con le cime."""
    m = Piece(3505)
    pile(m, (-0.3, 0, -0.05), 1.15, 0.13, (-0.08, 0.02))
    pile(m, (0.12, 0, 0.08), 0.75, 0.11, (0.1, -0.04))
    pile(m, (0.45, 0, -0.08), 0.42, 0.1, (0.04, 0.06), False)
    rope_run(m, (-0.34, 0.75, -0.03), (0.17, 0.5, 0.06), 0.18)
    coil(m, (0.0, 0.0, -0.12), 0.18)
    return m


def reeds():
    """Un ciuffo di tife dipinte; l'origine a terra."""
    m = Piece(3506)
    for k in range(6):
        a = math.pi * k / 6 + 0.2
        at = Vector((math.sin(k * 2.4) * 0.3, -0.02, math.cos(k * 2.4) * 0.12))
        side = Vector((math.cos(a), 0, math.sin(a) * 0.45)) * 0.38
        high = 1.55 - 0.2 * (k % 3)
        m.card((at - side, at + side, at + side + UP * high, at - side + UP * high), "cattail")
    for k in range(6):
        moss_clump(m, (math.sin(k * 1.9) * 0.4, 0.02, math.cos(k * 1.9) * 0.18), 0.14)
    return m


def willow():
    """Un ramo di salice che entra dall'alto del muro; l'origine in alto contro il muro, fronte +z."""
    m = Piece(3507)
    r = m.random
    tips = []
    for x, reach, run in ((-0.5, 0.42, -0.9), (0.2, 0.55, 0.8), (0.5, 0.3, 1.3)):
        points = [Vector((x, 0.0, -0.1)), Vector((x + run * 0.3, -0.05, reach * 0.55)),
                  Vector((x + run * 0.65, -0.18, reach * 0.85)), Vector((x + run, -0.4, reach))]
        limb(m, points, 0.085, 0.015, "bark_dead", 7)
        tips += points[1:]
        for p in points[1:]:
            twig = crooked(m, p, (r.uniform(-1, 1), 0.1, r.uniform(-0.2, 0.6)), 0.5, 3, 0.3, 0.3)
            limb(m, twig, 0.02, 0.006, "bark_dead", 4)
            tips += twig[1:]
    for i in range(17):
        tip = tips[r.randrange(len(tips))]
        at = tip + Vector((r.uniform(-0.18, 0.18), r.uniform(0.0, 0.1), r.uniform(-0.15, 0.15)))
        hanging(m, at, r.uniform(0.45, 1.3), r.uniform(0.22, 0.34), sway=0.09)
    for p in tips[1::4]:
        leaf_card(m, p, (0, 0, 1), r.uniform(0.25, 0.4))
    return m


ALL = {
    "approdo_rocks_north": lambda: rocks(3510), "approdo_rocks_south": lambda: rocks(3520, (-0.7, 1.1)),
    "approdo_gate": gate, "approdo_stair_arch": stair_arch, "approdo_water": water, "approdo_punt": punt,
    "approdo_piles": piles, "approdo_reeds": reeds, "approdo_willow": willow,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/art/3d/environments/sentina"
    for name in (sys.argv[2:] or ALL):
        # Model.export e non Piece.export: qui i nomi dei materiali restano quelli scritti.
        Model.export(ALL[name](), name)
