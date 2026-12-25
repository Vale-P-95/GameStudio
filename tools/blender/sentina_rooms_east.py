"""Le stanze est della Sentina (tavole 302, 303, 308-312, 314-316): ballatoi della sala della ruota,
volte, scudi ridipinti, pozzo del kappa e rocce della Gola, in Blender e senza crediti (D-055).

Uso:  python tools/blender/sentina_rooms_east.py [uscita] [nomi...]
Coordinate come in Godot (x, su, z), metri. L'origine è a terra, sul filo del muro (fronte +z)
per i pezzi a parete. I materiali sono solo nomi, vestiti nel gioco da SentinaProps.
Tutto è solo scena: gli ingombri stanno in src/levels/sentina/data/dressing/east.json.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector
from sentina_castle import arch, lantern, turn

import bmesh
from mathutils import noise

OAK, DARK, MOSS = "wood_salt", "wood_salt_scuro", "wood_salt_muschio"
IRON, RUST = "iron_worn_nero", "iron_worn_ruggine"


# --------------------------------------------------------------------------------------- pezzi

def snake(m, points, thick, surface):
    """Serpente che si assottiglia dalla testa alla coda, con occhio e lingua."""
    last = len(points) - 1
    for k in range(last):
        wide = thick * (1.0 - 0.7 * k / last)
        a, b = Vector(points[k]), Vector(points[k + 1])
        m.beam(a, b + (b - a) * 0.3, wide, wide * 0.55, surface, bevel=0.0)
    head, neck = Vector(points[0]), Vector(points[1])
    ahead = (head - neck).normalized()
    m.beam(head - ahead * thick * 0.2, head + ahead * thick * 1.3, thick * 1.55, thick * 0.75, surface,
           bevel=thick * 0.3)
    eye = head + ahead * thick * 0.55 + Vector((0, 0, thick * 0.42))
    m.box((thick * 0.32, thick * 0.32, thick * 0.2), eye, IRON, bevel=0.0)
    m.beam(head + ahead * thick * 1.3, head + ahead * thick * 2.0, thick * 0.18, thick * 0.12,
           "cloth_rust", bevel=0.0)


def tally(m, x, y, z, groups, rows):
    """Tacche di gesso a mazzi di cinque direttamente sulla pietra."""
    r = m.random
    for row in range(rows):
        for g in range(groups - (r.randrange(3) if row == rows - 1 else 0)):
            gx, gy = x + g * 0.34, y - row * 0.28
            for k in range(4):
                m.box((0.022, 0.18 + r.uniform(-0.02, 0.02), 0.012), (gx + k * 0.055, gy, z), "plaster",
                      bevel=0.0)
            m.beam((gx - 0.04, gy - 0.05, z + 0.01), (gx + 0.21, gy + 0.05, z + 0.01), 0.018, 0.01,
                   "plaster", bevel=0.0)


def drape(m, x, y, z, length, spread=0.14):
    """Un ciuffo di rampicante che pende, a foglie."""
    r = m.random
    for k in range(int(length / 0.17)):
        x += r.uniform(-0.05, 0.05)
        for side in (-1.0, 1.0):
            spin = Matrix.Rotation(r.uniform(-0.8, 0.8), 3, "Z") @ Matrix.Rotation(r.uniform(-0.5, 0.5), 3, "X")
            size = spread * (1.0 - 0.45 * k * 0.17 / length)
            m.box((size, size * 0.7, 0.02), (x + side * size * 0.45, y - k * 0.17, z), "leaf", spin,
                  bevel=0.0)


def cushion(m, at, wide, deep=0.12):
    """Zolla di muschio sul bordo."""
    r = m.random
    for _ in range(int(wide / 0.11) + 1):
        m.box((r.uniform(0.1, 0.22), r.uniform(0.05, 0.11), r.uniform(deep * 0.7, deep * 1.3)),
              (at[0] + r.uniform(-wide / 2, wide / 2), at[1], at[2] + r.uniform(-0.04, 0.04)), "turf",
              bevel=0.03)


def curve(m, points, wide, deep, surface, bevel=0.03):
    for a, b in zip(points, points[1:]):
        m.beam(a, Vector(b) + (Vector(b) - Vector(a)) * 0.08, wide, deep, surface, bevel=bevel)


def rope(m, a, b, sag=0.08, thick=0.045, steps=3):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / steps) - Vector((0, sag * 4 * (i / steps) * (1 - i / steps), 0))
           for i in range(steps + 1)]
    curve(m, pts, thick, thick, "rope", 0.0)


def pennant(m, at, w=0.95, h=2.3):
    """Stendardo verde a coda di rondine con il serpente chiaro."""
    at = Vector(at)
    m.beam(at + Vector((-w / 2 - 0.15, 0, 0.08)), at + Vector((w / 2 + 0.15, 0, 0.08)), 0.08, 0.08, IRON)
    cols, rows = 6, 6
    for i in range(cols):
        x = -w / 2 + (i + 0.5) * w / cols
        length = h * (0.82 + 0.18 * abs(x) / (w / 2))
        for j in range(rows):
            y = -(j + 0.5) * length / rows
            wave = math.sin(x * 6.0 + y * 2.2) * 0.04 + 0.1
            m.box((w / cols * 1.05, length / rows * 1.06, 0.025), at + Vector((x, y, wave)), "cloth_sage",
                  bevel=0.0)
    body = [at + Vector((math.sin(k / 16 * math.tau) * w * 0.2, -h * (0.16 + 0.48 * k / 16),
                         0.19)) for k in range(17)]
    snake(m, body, w * 0.085, "plaster")


def arch_door(m, x, y, z, width=1.3, spring=1.45):
    """Porta di quercia ad arco nella sua ghiera, con gradino."""
    arch(m, (x, y, z), width, spring, 0.34, 0.0, 0.34, "plank")
    m.box((width + 0.9, 0.14, 0.55), (x, y + 0.07, z + 0.1), "ashlar_moss", bevel=0.04)
    m.ring(0.09, 0.022, (x + width * 0.22, y + spring * 0.72, z + 0.12), IRON, "z", 10, 4)


def lamp_at(m, x, y, z=0.02):
    m.box((0.14, 0.26, 0.05), (x, y, z), IRON, bevel=0.0)
    lantern(m, (x, y + 0.04, z))


# --------------------------------------------------------------------------- sala della ruota

def gallery(kind):
    """Una campata di 4,8 m dei due ordini di ballatoi: mensole, tavolato, balaustra, lesene, costolone."""
    m = Model(3020 + kind)
    half, deep = 2.4, 1.35
    r = m.random
    for tier, floor in enumerate((5.4, 10.2)):
        for i in range(12):
            x = -half + 0.2 + i * 0.4
            m.box((0.38, 0.1, deep + r.uniform(-0.06, 0.05)), (x, floor - 0.05, deep / 2), OAK if i % 4 else MOSS,
                  bevel=0.015)
        m.box((half * 2, 0.22, 0.18), (0, floor - 0.2, deep - 0.1), DARK, bevel=0.03)
        m.box((half * 2, 0.18, 0.14), (0, floor - 0.19, 0.1), DARK, bevel=0.02)
        for x in (-half + 0.14, 0.14):
            curve(m, [(x, floor - 1.35, 0.08), (x, floor - 0.95, 0.22), (x, floor - 0.55, 0.62),
                      (x, floor - 0.24, deep - 0.18)], 0.2, 0.2, DARK)
            m.box((0.4, 0.24, 0.4), (x, floor - 1.42, 0.14), "ashlar_moss", bevel=0.07)
        for k, x in enumerate((-half, -0.8, 0.8)):
            m.box((0.15, 1.05, 0.15), (x + 0.08, floor + 0.52, deep - 0.09), DARK, bevel=0.025)
            m.box((0.2, 0.09, 0.2), (x + 0.08, floor + 1.09, deep - 0.09), OAK, bevel=0.025)
            end = (-0.8, 0.8, half)[k]
            rope(m, (x + 0.08, floor + 0.96, deep - 0.09), (end + 0.08, floor + 0.96, deep - 0.09), 0.1, 0.07, 4)
            rope(m, (x + 0.08, floor + 0.52, deep - 0.09), (end + 0.08, floor + 0.52, deep - 0.09), 0.07)
        m.ring(0.1, 0.03, (-0.8, floor + 0.85, deep - 0.09), "rope", "y", 10, 4)
        cushion(m, (r.uniform(-1.6, 1.6), floor - 0.11, deep - 0.02), 0.9)
        for _ in range(3):
            drape(m, r.uniform(-2.2, 2.2), floor - 0.28, deep - 0.02, r.uniform(0.35, 1.25))
    # Lesena a conci fra le campate, poi il costolone che sale alla cupola.
    for low, high in ((5.4, 9.0), (10.2, 14.0)):
        rows = 6
        step = (high - low) / rows
        for row in range(rows):
            m.box((0.5 if row % 2 else 0.6, step - 0.02, 0.34), (-half + 0.1, low + (row + 0.5) * step, 0.12),
                  "ashlar_moss" if row < 2 else "ashlar", bevel=0.05)
        m.box((0.85, 0.22, 0.5), (-half + 0.1, high + 0.1, 0.18), "ashlar", bevel=0.07)
    rib = [(-half + 0.1, 14.1, 0.16), (-half + 0.1, 15.5, 0.45), (-half + 0.1, 16.7, 1.4),
           (-half + 0.1, 17.4, 2.8), (-half + 0.1, 17.75, 4.4)]
    curve(m, rib, 0.45, 0.36, "ashlar_moss", 0.06)
    curve(m, [(p[0] + 0.34, p[1] - 0.06, p[2]) for p in rib], 0.2, 0.22, DARK)
    # Arco cieco fra una lesena e l'altra, sopra il secondo ordine.
    curve(m, [(-half + 0.3, 12.9, 0.12), (-1.55, 13.75, 0.12), (0, 14.15, 0.12), (1.55, 13.75, 0.12),
              (half - 0.1, 12.9, 0.12)], 0.34, 0.3, "ashlar", 0.05)
    for _ in range(5):
        drape(m, r.uniform(-2.2, 2.2), r.uniform(13.2, 14.0), 0.3, r.uniform(0.6, 1.6), 0.18)
    if kind == 0:
        arch_door(m, 0.4, 5.4, 0.14)
        lamp_at(m, -1.15, 7.2)
        lamp_at(m, 1.95, 7.2)
        pennant(m, (0.2, 13.0, 0.08))
    elif kind == 1:
        tally(m, -1.9, 8.3, 0.02, 11, 4)
        arch_door(m, -0.4, 10.2, 0.14, 1.15, 1.3)
        lamp_at(m, 1.2, 12.0)
        for x in (1.0, 1.65):
            m.cylinder(0.26, 0.62, (x, 5.71, 0.42), DARK, "y", 10, 1.0, 0.03)
            for y in (5.55, 5.9):
                m.ring(0.27, 0.018, (x, y, 0.42), IRON, "y", 12, 4)
    else:
        pennant(m, (0.0, 8.7, 0.08))
        tally(m, -1.9, 12.5, 0.02, 11, 3)
        lamp_at(m, -1.5, 7.0)
        for x, y, s in ((-1.5, 10.55, 0.7), (-0.75, 10.45, 0.5), (-1.45, 11.15, 0.45)):
            m.box((s, s, s), (x, y, 0.5), OAK, turn(r.uniform(-0.3, 0.3)), bevel=0.04)
    return m


def wheel_door():
    """La porta ad arco del piano terra, con la sua lanterna."""
    m = Model(3025)
    arch_door(m, 0, 0, 0.16, 1.4, 1.55)
    lamp_at(m, 1.35, 2.3)
    for x, y in ((-1.0, 2.2), (0.55, 2.75), (-0.35, 2.85)):
        drape(m, x, y, 0.36, 0.7)
    cushion(m, (-1.0, 0.16, 0.34), 0.5)
    return m


def tally_wall():
    """Un tratto di muro segnato dai turni, con la linea scura delle piene e il muschio."""
    m = Model(3026)
    tally(m, -1.5, 3.3, 0.02, 10, 4)
    r = m.random
    for _ in range(26):
        x = r.uniform(-1.8, 1.8)
        cushion(m, (x, 2.02 + r.uniform(-0.06, 0.1), 0.03), 0.3, 0.07)
    for _ in range(4):
        drape(m, r.uniform(-1.7, 1.7), r.uniform(3.6, 4.4), 0.08, r.uniform(0.5, 1.5))
    return m


def pulley():
    """Corda con carrucola e gancio che cala dall'alto (origine al soffitto); arriva a -12 m."""
    m = Model(3027)
    m.box((0.5, 0.2, 0.5), (0, -0.1, 0), DARK, bevel=0.04)
    rope(m, (0, -0.2, 0), (0, -5.6, 0), 0.0, 0.055, 1)
    m.cylinder(0.32, 0.14, (0, -6.0, 0), OAK, "z", 12, bevel=0.03)
    for z in (-0.11, 0.11):
        m.box((0.16, 0.9, 0.05), (0, -5.95, z), IRON, bevel=0.015)
    for x in (-0.3, 0.3):
        rope(m, (x, -6.0, 0), (x * 0.6, -11.2, 0), 0.0, 0.05, 1)
    for k in range(5):
        m.ring(0.1, 0.028, (0, -11.3 - k * 0.15, 0), IRON, "z" if k % 2 else "x", 8, 4)
    m.ring(0.17, 0.04, (0.05, -12.2, 0), RUST, "z", 10, 4)
    return m


def skylight():
    """La grata tonda del soffitto con la sua ghiera e le gocce (origine sul soffitto)."""
    m = Model(3028)
    m.cylinder(2.1, 0.06, (0, -0.05, 0), "plaster", "y", 32, bevel=0.0)
    for i in range(-5, 6):
        x = i * 0.37
        reach = math.sqrt(max(2.1 ** 2 - x * x, 0.0))
        for a, b, surf in (((x, -0.14, -reach), (x, -0.14, reach), IRON), ((-reach, -0.19, x), (reach, -0.19, x), IRON)):
            m.beam(a, b, 0.07, 0.07, surf, bevel=0.0)
    for i in range(24):
        a = math.tau * i / 24
        m.box((0.56, 0.5, 0.45), (math.sin(a) * 2.3, -0.25, math.cos(a) * 2.3),
              "ashlar_moss" if i % 3 == 0 else "ashlar", turn(a), bevel=0.07)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        drape(m, math.sin(a) * 2.05, -0.5, math.cos(a) * 2.05, m.random.uniform(0.6, 2.0), 0.18)
    return m


def dome_ring():
    """Le travi della volta attorno alla grata: un anello e otto raggi (origine sul soffitto)."""
    m = Model(3029)
    pts = [(math.sin(math.tau * i / 16) * 5.0, -0.22, math.cos(math.tau * i / 16) * 5.0) for i in range(17)]
    curve(m, pts, 0.36, 0.4, DARK, 0.05)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        out = Vector((math.sin(a), 0, math.cos(a)))
        curve(m, [out * 2.55 + Vector((0, -0.18, 0)), out * 5.0 + Vector((0, -0.3, 0)),
                  out * 8.0 + Vector((0, -0.22, 0)), out * 11.0 + Vector((0, -0.45, 0))], 0.34, 0.34, DARK, 0.04)
    return m


def hoist():
    """Il montacarichi a carrucole col contrappeso di pietra (tavola 315)."""
    m = Model(3030)
    m.box((2.4, 0.16, 1.6), (0, 0.08, 0), OAK, bevel=0.03)
    for x in (-1.1, 1.1):
        m.box((0.2, 3.6, 0.2), (x, 1.8, -0.55), DARK, bevel=0.04)
        m.beam((x, 2.9, -0.55), (x * 0.5, 3.45, -0.55), 0.14, 0.14, DARK)
        rope(m, (x, 0.5, -0.45), (x, 0.9, -0.45), 0.0, 0.3, 1)
    m.box((2.7, 0.24, 0.28), (0, 3.6, -0.55), DARK, bevel=0.05)
    for x in (-0.55, 0.55):
        m.ring(0.22, 0.05, (x, 3.2, -0.4), RUST, "z", 14, 5)
        m.cylinder(0.18, 0.08, (x, 3.2, -0.4), OAK, "z", 10)
        rope(m, (x - 0.22, 3.2, -0.4), (x - 0.22, 1.0, -0.4), 0.0, 0.04, 1)
        rope(m, (x + 0.22, 3.2, -0.4), (x + 0.22, 1.7, -0.4), 0.0, 0.04, 1)
    m.box((0.75, 0.7, 0.7), (-0.75, 0.55, -0.1), "ashlar", bevel=0.1)
    rope(m, (-0.75, 0.9, -0.1), (-0.77, 3.2, -0.4), 0.0, 0.04, 1)
    m.box((0.45, 0.5, 0.45), (0.77, 1.45, -0.4), "ashlar_moss", bevel=0.12)
    for y in (0.45, 0.75):
        m.beam((-0.2, y, 0.72), (1.15, y, 0.72), 0.07, 0.07, OAK)
    for x in (-0.2, 0.48, 1.15):
        m.box((0.1, 0.75, 0.1), (x, 0.48, 0.72), DARK, bevel=0.02)
    return m


# ----------------------------------------------------------------------- galleria delle chiuse

def vault_rib():
    """Arco di volta della galleria delle chiuse: conci e trave, imposta a 5,2 m, luce 13,4 m."""
    m = Model(3081)
    half, spring, rise, n = 6.7, 5.2, 2.5, 18
    pts = [(-math.cos(math.pi * i / n) * half, spring + math.sin(math.pi * i / n) * rise, 0) for i in range(n + 1)]
    curve(m, pts, 0.55, 0.5, "ashlar", 0.07)
    curve(m, [(p[0] * 0.95, p[1] - 0.32, 0) for p in pts], 0.24, 0.32, DARK, 0.035)
    for side in (-1.0, 1.0):
        m.box((0.6, 0.35, 0.8), (side * (half - 0.05), spring - 0.1, 0), "ashlar_moss", bevel=0.09)
        rows = 9
        for row in range(rows):
            m.box((0.34 if row % 2 else 0.44, spring / rows - 0.03, 0.62 if row % 2 else 0.75),
                  (side * (half - 0.02), (row + 0.5) * (spring - 0.3) / rows, 0),
                  "ashlar_moss" if row < 4 else "ashlar", bevel=0.05)
        curve(m, [(side * (half - 0.1), 3.9, 0), (side * (half - 0.6), 5.0, 0), (side * (half - 1.6), 6.1, 0)],
              0.2, 0.22, DARK)
    r = m.random
    for _ in range(12):
        k = r.randrange(2, n - 2)
        drape(m, pts[k][0], pts[k][1] - 0.45, r.uniform(-0.2, 0.2), r.uniform(0.3, 0.9 if 6 < k < 12 else 1.6), 0.16)
    for x in (-3.3, 3.3):
        for k in range(14):
            m.ring(0.085, 0.022, (x, 7.05 - k * 0.13, 0), IRON, "z" if k % 2 else "x", 8, 4)
        m.ring(0.14, 0.035, (x, 5.1, 0), RUST, "z", 10, 4)
    return m


def pit_arch():
    """Porta ad arco bassa sulla parete della vasca (si vede solo ad acqua bassa)."""
    m = Model(3082)
    arch(m, (0, 0, 0.16), 1.35, 1.25, 0.34, 0.0, 0.34, "plank")
    cushion(m, (-0.6, 2.0, 0.34), 0.7)
    cushion(m, (0.7, 0.1, 0.4), 0.6, 0.2)
    for x in (-0.85, 0.2, 0.95):
        drape(m, x, 2.25, 0.36, m.random.uniform(0.5, 1.3))
    return m


def spout():
    """Lo scarico di pietra con la sua cascatella, sul bordo della vasca (origine al bordo)."""
    m = Model(3083)
    m.box((0.7, 0.5, 0.25), (0, -0.3, 0.12), "ashlar_moss", bevel=0.07)
    m.box((0.34, 0.1, 0.55), (0, -0.3, 0.4), "ashlar", bevel=0.03)
    for x in (-0.19, 0.19):
        m.box((0.08, 0.2, 0.55), (x, -0.22, 0.4), "ashlar", bevel=0.03)
    pts = [(0, -0.24, 0.62), (0, -0.34, 0.74), (0, -0.7, 0.84), (0, -1.4, 0.9), (0, -2.38, 0.93)]
    curve(m, pts, 0.24, 0.05, "water", 0.0)
    for x in (-0.1, 0.09):
        curve(m, [(x, p[1] - 0.05, p[2] + 0.02) for p in pts], 0.05, 0.03, "water", 0.0)
    for k in range(7):
        m.ring(0.16 + k * 0.05, 0.012, (m.random.uniform(-0.1, 0.1), -2.38 + k * 0.002, 0.95), "plaster", "y", 10, 3)
    return m


def pit_floor():
    """Il fondo della vasca: pietre da guado muschiate, fango, una barca sfasciata (tavola 308)."""
    m = Model(3084)
    r = m.random
    for x, z in ((-4.3, -2.5), (-3.2, -1.7), (-2.3, -2.6), (-1.2, -1.9), (-0.2, -2.8), (-3.6, 0.2), (-2.6, 1.1)):
        m.cylinder(r.uniform(0.36, 0.46), 0.34, (x, 0.17, z), "ashlar_moss", "y", 8, 0.85, 0.05)
        cushion(m, (x + 0.1, 0.35, z - 0.1), 0.3, 0.25)
    for i in range(7):
        x = -0.75 + i * 0.25
        m.box((0.22, 0.06, 0.85 - abs(i - 3) * 0.08), (2.6 + x, 0.14 + i * 0.025, -2.0 + x * 0.35), MOSS,
              turn(0.35), bevel=0.012)
    for side in (-0.48, 0.48):
        m.beam((1.6, 0.18, -2.35 + side), (3.7, 0.34, -1.6 + side), 0.1, 0.28, DARK)
    m.beam((3.0, 0.02, -0.6), (4.4, 0.1, 0.1), 0.09, 0.07, DARK)
    for _ in range(70):
        x, z = r.uniform(-5.0, 5.0), r.uniform(-4.2, 2.2)
        s = r.uniform(0.08, 0.3)
        m.box((s, s * 0.45, s * r.uniform(0.6, 1.3)), (x, s * 0.12, z), "turf" if r.random() < 0.35 else "rock",
              turn(r.uniform(0, 3.1)), bevel=0.03)
    return m


def balcony_rail():
    """La balaustra del ballatoio sulla vasca, con le mensole sotto (lunga 4,8 m lungo x)."""
    m = Model(3085)
    for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
        m.box((0.15, 1.0, 0.15), (x, 0.5, 0), DARK, bevel=0.025)
        m.box((0.2, 0.09, 0.2), (x, 1.03, 0), OAK, bevel=0.025)
        if i < 3:
            rope(m, (x, 0.92, 0), (x + 1.6, 0.92, 0), 0.1, 0.07, 4)
            rope(m, (x, 0.5, 0), (x + 1.6, 0.5, 0), 0.07)
    m.box((5.0, 0.2, 0.18), (0, -0.4, -0.02), DARK, bevel=0.03)
    for x in (-2.2, 0.0, 2.2):
        m.box((0.2, 3.0, 0.2), (x, -1.72, -0.02), DARK, bevel=0.035)
        curve(m, [(x, -1.5, -0.05), (x, -0.8, -0.35), (x, -0.35, -1.0)], 0.16, 0.16, DARK)
    lantern(m, (-2.4, 0.95, -0.42))
    return m


def hall_door():
    """Porta ad arco del ballatoio con due lanterne (tavola 308)."""
    m = Model(3086)
    arch_door(m, 0, 0, 0.16, 1.4, 1.5)
    for x in (-1.35, 1.35):
        lamp_at(m, x, 1.95)
    drape(m, -1.0, 2.5, 0.36, 0.9)
    drape(m, 0.7, 2.75, 0.36, 0.6)
    return m


def wall_green():
    """Banner del casato con edera e catene appese: per i muri alti (origine all'asta)."""
    m = Model(3087)
    pennant(m, (0, 0, 0), 1.0, 2.6)
    r = m.random
    for x in (-1.5, -1.1, 1.2, 1.6):
        drape(m, x, r.uniform(0.3, 1.1), 0.1, r.uniform(1.0, 2.8), 0.18)
    cushion(m, (-1.3, 0.7, 0.05), 0.9)
    cushion(m, (1.4, 0.3, 0.05), 0.7)
    return m


# ------------------------------------------------------------------------------ pozzo del kappa

def well_corner():
    """Un quarto di parete tonda del pozzo: conci, lesene, cornice e rampicanti (centro nell'origine)."""
    m = Model(3091)
    radius, high = 3.5, 8.6
    r = m.random
    rows = 14
    for row in range(rows):
        count = 6
        for i in range(count):
            a0 = max((i - 0.5 * (row % 2)) / count, 0.0) * math.pi / 2
            a1 = min((i + 1 - 0.5 * (row % 2)) / count, 1.0) * math.pi / 2
            if row % 2 and i == count - 1:
                a1 = math.pi / 2
            a = (a0 + a1) / 2
            at = (math.sin(a) * (radius + 0.25), (row + 0.5) * high / rows, math.cos(a) * (radius + 0.25))
            m.box(((a1 - a0) * radius - 0.03, high / rows - 0.03, 0.5), at,
                  "ashlar_moss" if r.random() < (0.7 if row < 4 else 0.16) else "ashlar", turn(a), bevel=0.05)
    for a in (0.03, math.pi / 4, math.pi / 2 - 0.03):
        out = Vector((math.sin(a), 0, math.cos(a)))
        for row in range(8):
            p = out * (radius - 0.04)
            m.box((0.42 if row % 2 else 0.54, 0.6, 0.22), (p.x, 0.32 + row * 0.62, p.z), "ashlar", turn(a), bevel=0.05)
        m.box((0.75, 0.28, 0.45), tuple(out * (radius - 0.1) + Vector((0, 5.15, 0))), "ashlar_moss", turn(a), bevel=0.08)
        curve(m, [out * (radius - 0.15) + Vector((0, 5.3, 0)), out * (radius - 0.5) + Vector((0, 6.6, 0)),
                  out * (radius - 1.2) + Vector((0, 7.7, 0)), out * (radius - 2.2) + Vector((0, 8.4, 0))],
              0.3, 0.34, "ashlar_moss", 0.06)
    for i in range(16):
        a = r.uniform(0.05, math.pi / 2 - 0.05)
        out = Vector((math.sin(a), 0, math.cos(a))) * (radius - 0.06)
        y, length = r.uniform(3.6, 8.3), r.uniform(0.5, 2.2)
        x, z = out.x, out.z
        for k in range(int(length / 0.18)):
            s = 0.17 * (1 - 0.4 * k * 0.18 / length)
            for side in (-1, 1):
                off = turn(a) @ Vector((side * s * 0.45, 0, 0))
                m.box((s, s * 0.7, 0.02), (x + off.x, y - k * 0.18, z + off.z), "leaf",
                      turn(a) @ Matrix.Rotation(r.uniform(-0.8, 0.8), 3, "Z"), bevel=0.0)
    return m


def well_ring():
    """Il tamburo sotto il lucernario: un anello di conci con l'edera che cala (origine a terra)."""
    m = Model(3092)
    radius = 4.6
    for row, y in enumerate((7.75, 8.25)):
        count = 40
        for i in range(count):
            a = math.tau * (i + 0.5 * row) / count
            m.box((math.tau * radius / count - 0.03, 0.46, 0.42), (math.sin(a) * radius, y, math.cos(a) * radius),
                  "ashlar_moss" if i % 4 == 0 else "ashlar", turn(a), bevel=0.05)
    for i in range(14):
        a = math.tau * (i + 0.3) / 14
        drape(m, math.sin(a) * radius, 7.6, math.cos(a) * radius, m.random.uniform(0.6, 2.6), 0.17)
    return m


def chain_hook():
    """La catena col gancio che pende dal soffitto del pozzo (origine al soffitto, lunga 5 m)."""
    m = Model(3093)
    m.ring(0.2, 0.05, (0, -0.15, 0), IRON, "z", 10, 4)
    for k in range(32):
        m.ring(0.1, 0.028, (0, -0.35 - k * 0.14, 0), IRON if k % 5 else RUST, "z" if k % 2 else "x", 8, 4)
    curve(m, [(0, -4.8, 0), (0, -5.05, 0), (0.12, -5.2, 0), (0.27, -5.14, 0), (0.3, -4.95, 0)], 0.07, 0.07, RUST, 0.01)
    return m


def big_grate():
    """La grande grata di ferro arrugginito nella nicchia ad arco (tavola 309)."""
    m = Model(3094)
    arch(m, (0, 0, 0.2), 3.5, 2.4, 0.45, 0.0, 0.55)
    m.box((3.5, 3.4, 0.05), (0, 1.7, 0.03), "dark", bevel=0.0)
    for i in range(9):
        x = -1.6 + i * 0.4
        m.box((0.09, 3.0, 0.09), (x, 1.55, 0.36), RUST if i % 3 else IRON, bevel=0.012)
    for j in range(7):
        y = 0.25 + j * 0.46
        m.box((3.45, 0.09, 0.07), (0, y, 0.43), IRON if j % 3 else RUST, bevel=0.012)
        for i in range(9):
            m.cylinder(0.045, 0.04, (-1.6 + i * 0.4, y, 0.49), RUST, "z", 6, bevel=0.0)
    for x in (-1.75, 1.75):
        m.box((0.18, 3.2, 0.14), (x, 1.6, 0.42), RUST, bevel=0.025)
    m.box((3.7, 0.2, 0.16), (0, 3.15, 0.42), RUST, bevel=0.03)
    r = m.random
    for _ in range(9):
        cushion(m, (r.uniform(-1.6, 1.6), r.choice((0.08, 3.28)), 0.46), 0.4)
    for x in (-2.3, -0.9, 1.1, 2.35):
        drape(m, x, r.uniform(3.6, 4.4), 0.45, r.uniform(0.7, 1.8), 0.18)
    return m


def pool_rim():
    """Il bacino tondo del kappa: acqua scura sul fondo e cordolo di pietra muschiata."""
    m = Model(3095)
    radius = 3.1
    m.cylinder(radius, 0.02, (0, 0.012, 0), "pool", "y", 40, bevel=0.0)
    for i in range(30):
        a = math.tau * (i + 0.5) / 30
        m.box((math.tau * radius / 30 - 0.03, 0.14, 0.5), (math.sin(a) * radius, 0.07, math.cos(a) * radius),
              "ashlar_moss" if i % 3 == 0 else "ashlar", turn(a), bevel=0.045)
    r = m.random
    for _ in range(14):
        a, d = r.uniform(0, math.tau), r.uniform(0.6, radius - 0.5)
        m.cylinder(r.uniform(0.09, 0.2), 0.012, (math.sin(a) * d, 0.03, math.cos(a) * d), "leaf", "y", 7, bevel=0.0)
    for _ in range(12):
        a = r.uniform(0, math.tau)
        cushion(m, (math.sin(a) * (radius + 0.2), 0.13, math.cos(a) * (radius + 0.2)), 0.25, 0.2)
    return m


# ------------------------------------------------------------------------------- sala di sotto

SHIELD_OUTLINE = [(-0.46, 0.62), (-0.24, 0.72), (0.0, 0.76), (0.24, 0.72), (0.46, 0.62)]


def _half(y):
    """Mezza larghezza dello scudo a mandorla alla quota y."""
    if y >= 0.2:
        return 0.46
    return max(0.46 * math.sqrt(max(1.0 - ((0.2 - y) / 0.98) ** 1.8, 0.0)), 0.02)


def _field(m, surface, low=-0.74, high=0.62, z=0.06, inset=0.0):
    step = (high - low) / 10
    for i in range(10):
        y = low + (i + 0.5) * step
        half = _half(y) - inset
        if half > 0.02:
            m.box((half * 2, step * 1.03, 0.045), (0, y, z), surface, bevel=0.0)


def shield(stage):
    """Uno scudo del casato nelle cinque fasi di ridipintura (tavola 310)."""
    m = Model(3100 + stage)
    r = m.random
    # Assi di fondo a mandorla e cerchio di ferro.
    for i in range(6):
        x = -0.385 + i * 0.154
        bottom = 0.2 - 0.98 * max(1.0 - (abs(x) / 0.46) ** 2, 0.0) ** (1 / 1.8)
        top = 0.74 - abs(x) * 0.28
        m.box((0.148, top - bottom, 0.06), (x, (top + bottom) / 2, 0.03), DARK if stage == 1 else OAK, bevel=0.012)
    rim = list(SHIELD_OUTLINE)
    rim += [(_half(y), y) for y in (0.2, -0.1, -0.35, -0.56)] + [(0.0, -0.79)]
    rim += [(-_half(y), y) for y in (-0.56, -0.35, -0.1, 0.2)] + [rim[0]]
    for a, b in zip(rim, rim[1:]):
        m.beam((a[0], a[1], 0.09), (b[0], b[1], 0.09), 0.055, 0.055, RUST if stage < 3 else IRON, bevel=0.01)
        m.box((0.04, 0.04, 0.03), (a[0], a[1], 0.125), IRON, bevel=0.0)
    curve_s = lambda cx, cy, w, h, n=14: [(cx + math.sin(k / n * math.tau * 1.15) * w, cy - h * k / n, 0.11)
                                          for k in range(n + 1)]
    if stage == 1:  # la palude com'era: acqua, canne, il serpente e la barca
        _field(m, "pool", -0.6, 0.3, 0.05, 0.06)
        for _ in range(14):
            x, y = r.uniform(-0.3, 0.3), r.uniform(0.2, 0.45)
            m.box((0.025, r.uniform(0.15, 0.35), 0.01), (x, y, 0.08), "leaf",
                  Matrix.Rotation(r.uniform(-0.2, 0.2), 3, "Z"), bevel=0.0)
        snake(m, curve_s(-0.1, 0.22, 0.17, 0.68), 0.08, "cloth_sage")
        m.box((0.26, 0.05, 0.02), (0.2, -0.12, 0.1), OAK, bevel=0.01)
        m.box((0.07, 0.17, 0.02), (0.2, -0.01, 0.1), DARK, bevel=0.01)
    elif stage in (2, 3):  # il cavaliere, a metà (2) e intero (3)
        _field(m, "pool", -0.6, 0.55, 0.06, 0.06)
        _field(m, "leaf", -0.68, -0.3, 0.075, 0.08)
        for k in range(9):  # il filare sull'altra riva e gli spruzzi
            x = -0.32 + k * 0.08
            m.box((0.07, r.uniform(0.1, 0.24), 0.012), (x, 0.36, 0.09), "leaf", bevel=0.015)
            m.box((0.05, 0.018, 0.012), (x + r.uniform(-0.03, 0.03), r.uniform(-0.3, -0.24), 0.12), "plaster", bevel=0.0)
        m.box((0.44, 0.22, 0.02), (0.0, 0.02, 0.1), "wood_salt", bevel=0.05)
        m.beam((0.16, 0.06, 0.11), (0.3, 0.27, 0.11), 0.1, 0.02, OAK)
        m.box((0.16, 0.09, 0.02), (0.31, 0.29, 0.115), OAK, bevel=0.03)
        for x in (-0.18, -0.08, 0.1, 0.18):
            m.beam((x, -0.06, 0.1), (x + 0.05, -0.3, 0.1), 0.035, 0.015, OAK, bevel=0.0)
        m.box((0.18, 0.24, 0.025), (-0.02, 0.24, 0.115), "cloth_sage", bevel=0.04)
        m.cylinder(0.07, 0.03, (0.0, 0.43, 0.12), IRON, "z", 10, bevel=0.01)
        m.beam((-0.3, 0.45, 0.14), (0.3, -0.42, 0.14), 0.02, 0.02, IRON, bevel=0.0)
        snake(m, [(0.24, -0.33, 0.13), (0.1, -0.43, 0.13), (-0.08, -0.38, 0.13), (-0.2, -0.48, 0.13),
                  (-0.08, -0.6, 0.13)], 0.06, "cloth_sage")
        if stage == 2:  # la vernice nuova raschiata: restano il legno e la figura col lume
            for _ in range(20):
                y = r.uniform(-0.5, 0.55)
                x = r.uniform(-_half(y) + 0.08, -0.04)
                m.box((r.uniform(0.07, 0.17), r.uniform(0.08, 0.2), 0.015), (x, y, 0.145), OAK, bevel=0.0)
            m.box((0.1, 0.24, 0.02), (-0.22, -0.16, 0.165), "plaster", bevel=0.03)
            m.cylinder(0.045, 0.02, (-0.22, 0.01, 0.165), "thatch", "z", 8, bevel=0.0)
            m.box((0.05, 0.07, 0.02), (-0.13, -0.06, 0.17), "glow", bevel=0.0)
    elif stage == 4:  # il capostipite in piedi con la testa del serpente
        _field(m, "thatch", -0.62, 0.55, 0.06, 0.06)
        _field(m, "leaf", -0.7, -0.34, 0.075, 0.08)
        for x in (-0.07, 0.07):
            m.box((0.08, 0.34, 0.02), (x, -0.36, 0.1), IRON, bevel=0.015)
        m.box((0.26, 0.34, 0.025), (0, -0.05, 0.11), "cloth_sage", bevel=0.05)
        m.box((0.34, 0.45, 0.015), (0.04, -0.1, 0.09), "cloth_sage", Matrix.Rotation(0.14, 3, "Z"), bevel=0.04)
        m.cylinder(0.075, 0.03, (0, 0.21, 0.12), "plaster", "z", 10, bevel=0.01)
        m.beam((-0.25, 0.55, 0.12), (-0.22, -0.55, 0.12), 0.025, 0.02, IRON, bevel=0.0)
        snake(m, [(0.14, 0.47, 0.12), (-0.01, 0.53, 0.12), (-0.1, 0.45, 0.12), (-0.06, 0.34, 0.12)], 0.07,
              "cloth_sage")
    else:  # lo stemma finito: campo verde, testa di serpente trafitta
        _field(m, "cloth_sage", -0.62, 0.56, 0.065, 0.07)
        snake(m, [(0.19, 0.25, 0.115), (0.0, 0.33, 0.115), (-0.17, 0.2, 0.115), (-0.14, -0.02, 0.115),
                  (0.02, -0.14, 0.115), (0.1, -0.3, 0.115), (0.0, -0.44, 0.115)], 0.12, "leaf")
        m.beam((0, 0.62, 0.15), (0, -0.62, 0.15), 0.04, 0.03, IRON, bevel=0.005)
        m.box((0.11, 0.11, 0.02), (0, 0.63, 0.15), IRON, Matrix.Rotation(math.pi / 4, 3, "Z"), bevel=0.0)
        m.box((0.09, 0.035, 0.05), (0, 0.14, 0.15), "thatch", bevel=0.0)
    if stage < 3:
        for _ in range(9):
            y = r.choice((r.uniform(-0.7, -0.3), r.uniform(0.3, 0.6)))
            cushion(m, (r.choice((-1, 1)) * (_half(y) - 0.05), y, 0.12), 0.09, 0.03)
    return m


def shield_rail():
    """La rastrelliera a muro degli scudi: due correnti, mensole, pioli e un ripiano (4 m)."""
    m = Model(3110)
    for y in (2.15, 0.85):
        m.box((4.1, 0.13, 0.1), (0, y, 0.06), DARK, bevel=0.025)
    for x in (-2.0, 0.0, 2.0):
        m.box((0.16, 2.6, 0.12), (x, 1.3, 0.07), DARK, bevel=0.03)
        m.box((0.22, 0.2, 0.3), (x, 0.1, 0.15), "ashlar_moss", bevel=0.05)
    m.box((4.1, 0.08, 0.34), (0, 0.56, 0.18), MOSS, bevel=0.02)
    for x in (-1.5, -0.5, 0.5, 1.5):
        m.cylinder(0.035, 0.16, (x, 2.2, 0.17), OAK, "z", 7)
    for x in (-1.7, -0.6, 1.25):
        cushion(m, (x, 2.23, 0.1), 0.45)
        drape(m, x + 0.2, 2.1, 0.15, m.random.uniform(0.4, 1.0))
    for x in (-1.2, 0.9):
        m.cylinder(0.11, 0.2, (x, 0.7, 0.2), RUST, "y", 9, 0.8, 0.02)
    return m


def jar(m, x, y, z, size=1.0, fill="cloth_sage"):
    m.cylinder(0.11 * size, 0.22 * size, (x, y + 0.11 * size, z), fill, "y", 9, 0.95, 0.02)
    m.cylinder(0.07 * size, 0.06 * size, (x, y + 0.25 * size, z), "plaster", "y", 9, 1.0, 0.01)
    m.cylinder(0.085 * size, 0.045 * size, (x, y + 0.3 * size, z), OAK, "y", 9, bevel=0.01)


def paint_bench():
    """Il banco del pittore: barattoli, pennelli, tavolozza, scudo scrostato, stracci, sgabello."""
    m = Model(3111)
    for i in range(3):
        m.box((2.3, 0.09, 0.3), (0, 0.9, -0.31 + i * 0.31), DARK if i != 1 else MOSS, bevel=0.02)
    for x in (-0.95, 0.95):
        for z in (-0.3, 0.3):
            m.beam((x * 1.08, 0.0, z * 1.2), (x, 0.86, z), 0.11, 0.11, OAK)
        m.box((0.08, 0.08, 0.66), (x, 0.3, 0), OAK)
    m.box((2.0, 0.07, 0.5), (0, 0.33, 0), OAK)
    for x, size in ((-1.0, 1.3), (-0.76, 1.0), (-0.55, 1.15)):
        jar(m, x, 0.945, -0.22, size, "cloth_sage" if x != -0.55 else "cloth_rust")
    for x, z, s in ((-0.7, 0.05, 1.5), (-0.25, -0.1, 1.2), (0.3, 0.12, 1.4), (0.65, -0.1, 1.0)):
        jar(m, x, 0.37, z, s)
    m.cylinder(0.2, 0.03, (-0.68, 0.96, 0.18), OAK, "y", 14, bevel=0.008)
    for dx, dz, s in ((-0.08, 0.04, "cloth_sage"), (0.05, 0.08, "leaf"), (0.09, -0.04, "cloth_rust"), (-0.03, -0.08, "plaster")):
        m.cylinder(0.045, 0.02, (-0.68 + dx, 0.982, 0.18 + dz), s, "y", 8, 0.7, 0.0)
    for k in range(5):
        a = (-0.35 + k * 0.075, 0.96, 0.3 - k * 0.02)
        b = (a[0] + 0.3, 0.97, a[2] - 0.22)
        m.beam(a, b, 0.022, 0.022, OAK, bevel=0.0)
        m.beam(b, (b[0] + 0.07, 0.97, b[2] - 0.05), 0.04, 0.03, "thatch", bevel=0.008)
    m.box((0.66, 0.05, 0.46), (0.42, 0.97, -0.04), "cloth_sage", turn(0.18), bevel=0.01)
    for _ in range(9):
        m.box((m.random.uniform(0.06, 0.14), 0.008, m.random.uniform(0.05, 0.1)),
              (0.42 + m.random.uniform(-0.25, 0.25), 1.0, m.random.uniform(-0.2, 0.15)), OAK,
              turn(m.random.uniform(0, 3)), bevel=0.0)
    snake(m, [(0.65, 1.005, -0.05), (0.5, 1.005, -0.14), (0.35, 1.005, 0.0), (0.2, 1.005, -0.08)], 0.04, "leaf")
    m.beam((0.75, 1.0, 0.25), (0.98, 1.0, 0.1), 0.05, 0.05, OAK)
    m.box((0.2, 0.012, 0.09), (0.66, 0.99, 0.3), IRON, turn(0.55), bevel=0.0)
    m.cylinder(0.11, 0.12, (0.96, 1.01, -0.22), DARK, "y", 10, 0.85)
    for k in range(5):
        m.beam((0.96, 1.05, -0.22), (0.96 + (k - 2) * 0.05, 1.3, -0.22 + (k % 2) * 0.04), 0.018, 0.018, OAK, bevel=0.0)
    for k in range(5):
        m.box((0.13, 0.04, 0.32), (-0.12 + k * 0.1, 0.96 + math.sin(k * 2) * 0.012, -0.27), "plaster", bevel=0.018)
    m.box((0.45, 0.4, 0.04), (0.85, 0.72, 0.47), "cloth_sage", bevel=0.015)
    # Uno scudo appoggiato e lo sgabello.
    m.cylinder(0.36, 0.06, (-0.1, 1.28, -0.42), OAK, "z", 16, bevel=0.012)
    m.ring(0.36, 0.03, (-0.1, 1.28, -0.39), IRON, "z", 18, 5)
    snake(m, [(0.04, 1.44, -0.37), (-0.18, 1.42, -0.37), (-0.24, 1.3, -0.37), (-0.02, 1.2, -0.37), (-0.14, 1.06, -0.37)],
          0.07, "cloth_sage")
    m.cylinder(0.24, 0.08, (1.5, 0.55, 0.25), OAK, "y", 14, bevel=0.02)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((1.5 + math.sin(a) * 0.22, 0, 0.25 + math.cos(a) * 0.22),
               (1.5 + math.sin(a) * 0.1, 0.52, 0.25 + math.cos(a) * 0.1), 0.07, 0.07, DARK)
    return m


def banner_rack():
    """La rastrelliera degli stendardi arrotolati."""
    m = Model(3112)
    for x in (-1.1, 1.1):
        m.box((0.12, 1.1, 0.12), (x, 0.55, 0.45), DARK, bevel=0.025)
        m.box((0.1, 0.1, 0.55), (x, 0.3, 0.22), DARK)
    for y, z in ((0.95, 0.45), (0.3, 0.45)):
        m.box((2.35, 0.1, 0.09), (0, y, z), OAK)
    r = m.random
    for i in range(6):
        x = -0.9 + i * 0.36
        a, b = Vector((x + r.uniform(-0.05, 0.05), 0.32, 0.36)), Vector((x + r.uniform(-0.1, 0.1), 1.95 + r.uniform(-0.2, 0.2), 0.12))
        m.beam(a, b, 0.19, 0.19, "cloth_sage", bevel=0.07)
        m.beam(a - (b - a) * 0.1, a, 0.06, 0.06, DARK)
        m.beam(b, b + (b - a) * 0.1, 0.06, 0.06, DARK)
        for t in (0.3, 0.75):
            p = a.lerp(b, t)
            m.ring(0.11, 0.018, p, "rope", "y", 10, 4)
        if i % 2 == 0:
            snake(m, [a.lerp(b, 0.62 - k * 0.07) + Vector((math.sin(k * 1.9) * 0.05, 0, 0.1)) for k in range(6)], 0.03,
                  "plaster")
    return m


def cold_hearth():
    """Il camino spento e franato della sala di sotto, con la cappa e lo stendardo (tavola 303)."""
    m = Model(3113)
    m.box((3.2, 0.2, 1.1), (0, 0.1, 0.55), "ashlar_moss", bevel=0.06)
    for x in (-1.25, 1.25):
        for row in range(5):
            m.box((0.5 if row % 2 else 0.62, 0.34, 0.85), (x, 0.37 + row * 0.35, 0.45), "ashlar", bevel=0.07)
        curve(m, [(x * 0.85, 1.4, 0.8), (x * 0.82, 1.75, 0.95), (x * 0.8, 1.9, 1.05)], 0.22, 0.22, "ashlar", 0.05)
    m.box((3.4, 0.26, 1.15), (0, 2.1, 0.55), DARK, bevel=0.06)
    for row in range(7):
        wide = 2.9 - row * 0.2
        m.box((wide, 0.27, 0.75 - row * 0.045), (0, 2.36 + row * 0.265, 0.4 - row * 0.02),
              "ashlar_moss" if row > 4 else "ashlar", bevel=0.06)
    m.box((2.0, 1.75, 0.08), (0, 1.05, 0.05), "dark", bevel=0.0)
    r = m.random
    for _ in range(38):
        x, z = r.uniform(-0.95, 0.95), r.uniform(0.15, 1.0)
        s = r.uniform(0.12, 0.34) * (1.1 - abs(x) * 0.5)
        m.box((s, s * 0.7, s), (x, 0.2 + s * 0.3 + max(0, 0.35 - abs(x) * 0.4) * r.random(), z),
              "rock" if r.random() < 0.8 else "turf", turn(r.uniform(0, 3)), bevel=0.04)
    for a, b in (((-0.9, 0.3, 0.9), (0.4, 0.75, 0.3)), ((-0.2, 0.3, 1.0), (0.9, 0.55, 0.45))):
        m.beam(a, b, 0.17, 0.17, DARK, bevel=0.05)
    m.cylinder(0.19, 0.28, (0.75, 0.36, 0.98), IRON, "y", 10, 1.15, 0.05)
    for x in (-1.3, -1.0, 0.9, 1.35):
        jar(m, x, 2.23, 0.9, r.uniform(0.7, 1.0), "cloth_rust" if x > 0 else "cloth_sage")
    for x, y in ((-1.5, 2.0), (-0.7, 1.95), (1.0, 1.98)):
        drape(m, x, y, 1.15, r.uniform(0.3, 0.8))
    for i in range(5):
        for j in range(6):
            x, y = -0.36 + i * 0.18, 3.75 - j * 0.2 + (0.0 if i in (0, 4) else 0.0)
            m.box((0.19, 0.21 - (0.08 if j == 5 and i == 2 else 0), 0.025), (x, y, 0.82 + math.sin(x * 7 + y * 3) * 0.02),
                  "cloth_sage", bevel=0.0)
    snake(m, [(math.sin(k / 12 * math.tau) * 0.17, 3.65 - k * 0.075, 0.87) for k in range(13)], 0.07, "plaster")
    return m


def arch_window():
    """Finestra ad arco con la luce pallida di fuori (origine al davanzale)."""
    m = Model(3114)
    arch(m, (0, 0, 0.14), 0.75, 0.9, 0.3, 0.0, 0.25)
    m.box((0.75, 0.9, 0.03), (0, 0.45, 0.03), "plaster", bevel=0.0)
    m.cylinder(0.375, 0.03, (0, 0.9, 0.028), "plaster", "z", 20, bevel=0.0)
    m.box((0.05, 1.27, 0.06), (0, 0.63, 0.09), IRON, bevel=0.0)
    for y in (0.3, 0.62, 0.94):
        m.box((0.75, 0.04, 0.06), (0, y, 0.09), IRON, bevel=0.0)
    m.box((1.2, 0.14, 0.36), (0, -0.08, 0.18), "ashlar_moss", bevel=0.05)
    cushion(m, (-0.3, 0.02, 0.28), 0.4)
    drape(m, 0.5, -0.05, 0.36, 0.8)
    return m


def timber_vault():
    """Capriata curva della sala di sotto: saette ad arco fino in chiave (luce 10 m, alta 3,9)."""
    m = Model(3115)
    half, spring, crown, n = 4.55, 1.5, 3.74, 14
    pts = [(-math.cos(math.pi * i / n) * half,
            spring + (math.sin(math.pi * i / n) ** 0.55) * (crown - spring) if 0 < i < n else spring, 0)
           for i in range(n + 1)]
    curve(m, pts, 0.24, 0.26, DARK, 0.04)
    m.box((9.3, 0.18, 0.2), (0, 3.9, 0), DARK, bevel=0.03)
    for i in (2, 4, 7, 10, 12):
        m.beam(pts[i], (pts[i][0] * 0.9, 3.9, 0), 0.13, 0.13, DARK)
    for side in (-1.0, 1.0):
        m.box((0.24, spring + 0.15, 0.3), (side * half, (spring + 0.15) / 2, 0), DARK, bevel=0.045)
        m.box((0.5, 0.2, 0.55), (side * (half - 0.04), spring + 0.05, 0), "ashlar", bevel=0.06)
        m.box((0.46, 0.3, 0.5), (side * half, 0.15, 0), "ashlar_moss", bevel=0.08)
        cushion(m, (side * (half - 0.2), spring + 0.18, 0), 0.3, 0.25)
    for i in (3, 5, 9, 11):
        drape(m, pts[i][0], pts[i][1] - 0.12, 0.0, 0.35, 0.1)
    return m


# --------------------------------------------------------------------------- volte della febbre

def pier():
    """Pilone massiccio delle volte, con base, capitello, muschio e lanterna."""
    m = Model(3116)
    m.box((1.15, 0.45, 0.95), (0, 0.22, 0.42), "ashlar_moss", bevel=0.1)
    for row in range(4):
        m.box((0.85 if row % 2 else 0.98, 0.45, 0.72 if row % 2 else 0.8), (0, 0.68 + row * 0.46, 0.38),
              "ashlar_moss" if row < 2 else "ashlar", bevel=0.08)
    m.box((1.25, 0.26, 1.0), (0, 2.46, 0.44), "ashlar", bevel=0.09)
    lamp_at(m, 0.0, 2.0, 0.8)
    for x in (-0.45, 0.35):
        drape(m, x, 2.35, 0.95, m.random.uniform(0.6, 1.4))
        cushion(m, (x, 0.48, 0.85), 0.35, 0.2)
    return m


def round_arch():
    """L'arco a tutto sesto ribassato che scavalca la volta da un pilone all'altro (luce 8 m)."""
    m = Model(3117)
    half, spring, rise, n = 3.5, 2.5, 1.3, 15
    pts = [(-math.cos(math.pi * i / n) * half,
            spring + (math.sin(math.pi * i / n) ** 0.7) * rise if 0 < i < n else spring, 0) for i in range(n + 1)]
    curve(m, pts, 0.7, 0.42, "ashlar", 0.08)
    curve(m, [(p[0], p[1] + 0.27, 0) for p in pts[1:-1]], 0.82, 0.16, "ashlar_moss", 0.04)
    r = m.random
    for _ in range(10):
        k = r.randrange(1, n)
        drape(m, pts[k][0], pts[k][1] - 0.2, r.uniform(-0.25, 0.25), r.uniform(0.25, 0.55 if 4 < k < 11 else 1.1), 0.12)
    return m


def walkway():
    """Passerella di assi fradicie con i pali di bordo (4 m lungo x, origine sul fondo)."""
    m = Model(3118)
    r = m.random
    for z in (-1.15, 1.15):
        m.box((4.0, 0.08, 0.22), (0, 0.05, z), DARK, bevel=0.02)
    for i in range(12):
        x = -2.0 + (i + 0.5) / 3
        m.box((0.3, 0.06, 2.8 + r.uniform(-0.25, 0.15)), (x, 0.1 + r.uniform(-0.008, 0.008), r.uniform(-0.06, 0.06)),
              OAK if i % 4 else MOSS, turn(r.uniform(-0.025, 0.025)), bevel=0.015)
        for z in (-1.15, 1.15):
            m.box((0.05, 0.02, 0.05), (x, 0.14, z), IRON, bevel=0.0)
    for x, z in ((-1.8, 1.52), (0.4, -1.52), (1.85, 1.5)):
        high = r.uniform(0.55, 0.8)
        m.cylinder(0.1, high, (x, high / 2, z), DARK, "y", 8, 0.85, 0.02)
        m.ring(0.11, 0.022, (x, high - 0.16, z), "rope", "y", 10, 4)
    return m


def fish_bones():
    """La lisca di un grande pesce con le costole e la testa (tavola 311)."""
    m = Model(3119)
    spine = [(-2.0 + i * 0.22, 0.55 + math.sin(i / 17 * math.pi) * 0.22, math.sin(i * 0.33) * 0.14) for i in range(18)]
    for i, p in enumerate(spine):
        m.cylinder(0.085 - abs(i - 8) * 0.003, 0.13, p, "plaster", "x", 8, bevel=0.015)
        if 1 < i < 16:
            size = math.sin(i / 17 * math.pi)
            m.beam(p, (p[0] - 0.05, p[1] + 0.22 + 0.2 * size, p[2]), 0.05, 0.035, "plaster", bevel=0.01)
            for side in (-1.0, 1.0):
                curve(m, [p, (p[0] + 0.05, p[1] - 0.06, p[2] + side * 0.42 * size),
                          (p[0] + 0.16, p[1] - 0.4 * size, p[2] + side * 0.55 * size),
                          (p[0] + 0.26, 0.04, p[2] + side * 0.4 * size)], 0.06, 0.05, "plaster", 0.01)
    head = Vector(spine[0])
    m.box((0.62, 0.34, 0.5), tuple(head + Vector((-0.32, -0.02, 0))), "plaster", Matrix.Rotation(0.12, 3, "Z"), bevel=0.14)
    for side in (-1.0, 1.0):
        m.beam(tuple(head + Vector((-0.2, -0.16, side * 0.2))), tuple(head + Vector((-0.95, -0.42, side * 0.12))),
               0.09, 0.08, "plaster")
        m.box((0.16, 0.14, 0.04), tuple(head + Vector((-0.4, 0.05, side * 0.26))), "dark", bevel=0.02)
        for k in range(4):
            m.beam(tuple(head + Vector((-0.45 - k * 0.12, -0.18 - k * 0.055, side * 0.19))),
                   tuple(head + Vector((-0.46 - k * 0.12, -0.04 - k * 0.055, side * 0.19))), 0.035, 0.035, "plaster", 0.0)
    for side in (-1.0, 1.0):
        m.beam(spine[-1], (2.45, 0.55 + side * 0.42, 0.05), 0.06, 0.035, "plaster")
    for _ in range(12):
        cushion(m, (m.random.uniform(-2.4, 2.2), 0.04, m.random.uniform(-0.6, 0.6)), 0.3, 0.3)
    return m


def fish_trap():
    """Nassa di vimini a botte con l'imbuto e le legature."""
    m = Model(3120)
    for x, rad in ((-0.55, 0.24), (-0.28, 0.33), (0.05, 0.35), (0.35, 0.32), (0.55, 0.25)):
        m.ring(rad, 0.022, (x, 0.37, 0), "rope" if abs(x) > 0.5 else "thatch", "x", 14, 4)
    for i in range(14):
        a = math.tau * i / 14
        curve(m, [(x, 0.37 + math.sin(a) * rad, math.cos(a) * rad)
                  for x, rad in ((-0.55, 0.24), (-0.28, 0.33), (0.05, 0.35), (0.35, 0.32), (0.55, 0.25))],
              0.026, 0.026, "thatch", 0.0)
        m.beam((-0.55, 0.37 + math.sin(a) * 0.23, math.cos(a) * 0.23), (-0.25, 0.37 + math.sin(a) * 0.09, math.cos(a) * 0.09),
               0.018, 0.018, "thatch", bevel=0.0)
    m.ring(0.1, 0.02, (-0.25, 0.37, 0), "rope", "x", 10, 4)
    m.ring(0.13, 0.025, (0.66, 0.37, 0), "rope", "z", 10, 4)
    return m


def reeds():
    """Un cespo di canne secche e verdi con le tife."""
    m = Model(3121)
    r = m.random
    for i in range(34):
        x, z = r.gauss(0, 0.22), r.gauss(0, 0.16)
        high = r.uniform(0.5, 1.5)
        lean = Vector((r.uniform(-0.3, 0.3), 0, r.uniform(-0.2, 0.2)))
        top = Vector((x, high, z)) + lean
        m.beam((x, 0, z), top, 0.028, 0.02, "thatch" if i % 3 else "leaf", bevel=0.0)
        if i % 6 == 0:
            m.beam(top, top + Vector((lean.x * 0.1, 0.2, lean.z * 0.1)), 0.07, 0.07, DARK, bevel=0.025)
    for _ in range(8):
        cushion(m, (r.uniform(-0.35, 0.35), 0.06, r.uniform(-0.3, 0.3)), 0.25, 0.25)
    return m


def reed_brazier():
    """Il braciere a cesta di ferro pieno di canne che bruciano (tavola 311)."""
    m = Model(3122)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((math.sin(a) * 0.4, 0, math.cos(a) * 0.4), (math.sin(a) * 0.24, 0.55, math.cos(a) * 0.24), 0.07, 0.07, IRON)
    for y, rad in ((0.55, 0.3), (0.8, 0.32), (1.05, 0.36)):
        m.ring(rad, 0.03, (0, y, 0), IRON if y != 0.8 else RUST, "y", 16, 5)
    for i in range(12):
        a = math.tau * i / 12
        m.beam((math.sin(a) * 0.29, 0.5, math.cos(a) * 0.29), (math.sin(a) * 0.37, 1.1, math.cos(a) * 0.37), 0.04, 0.04, IRON,
               bevel=0.0)
    m.cylinder(0.27, 0.12, (0, 0.62, 0), RUST, "y", 12)
    r = m.random
    for _ in range(30):
        x, z = r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2)
        m.beam((x * 0.5, 0.68, z * 0.5), (x * 2.2, r.uniform(1.25, 1.62), z * 2.2), 0.022, 0.022, "thatch", bevel=0.0)
    for _ in range(7):
        x, z = r.uniform(-0.14, 0.14), r.uniform(-0.14, 0.14)
        high = r.uniform(0.2, 0.46)
        m.cylinder(0.07, 0.04 + high * 0.1, (x, 0.97, z), "glow", "y", 5, 0.7, 0.0)  # le braci: la fiamma è HearthFire
    return m


def old_barrel():
    """Botte fradicia rovesciata su un fianco, col muschio."""
    m = Model(3123)
    for x, a, b in ((-0.26, 0.34, 0.43), (0.26, 0.43, 0.34)):
        m.cylinder(a, 0.52, (x, 0.34, 0), MOSS, "x", 14, b / a, 0.02)
    for x, rad in ((-0.45, 0.37), (-0.18, 0.415), (0.18, 0.415), (0.45, 0.37)):
        m.ring(rad, 0.024, (x, 0.34, 0), RUST, "x", 16, 5)
    m.cylinder(0.27, 0.03, (0.535, 0.34, 0), "dark", "x", 14, bevel=0.0)
    m.ring(0.3, 0.035, (0.53, 0.34, 0), MOSS, "x", 14, 4)
    for _ in range(9):
        cushion(m, (m.random.uniform(-0.4, 0.4), 0.73, 0), 0.2, 0.25)
    return m


# ------------------------------------------------------------------------------------- la Gola

def boulder(m, at, size, mossy=False, surface="rock"):
    """Masso sfaccettato: icosfera deformata, schiacciata alle misure richieste."""
    piece = bmesh.new()
    bmesh.ops.create_icosphere(piece, subdivisions=2, radius=0.5)
    seed = m.random.uniform(0, 50)
    for v in piece.verts:
        n = noise.noise(v.co * 2.3 + Vector((seed, seed * 0.7, 0)))
        k = 1.0 + n * 0.55
        # Verso il cubo, per blocchi squadrati come nella tavola.
        cube = v.co / max(max(abs(c) for c in v.co), 1e-6) * 0.5
        v.co = v.co.lerp(cube, 0.6) * k
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    spin = turn(m.random.uniform(-0.18, 0.18)) @ Matrix.Rotation(m.random.uniform(-0.1, 0.1), 3, "Z")
    piece.normal_update()
    m.add(piece, Vector(at), spin, surface, 0, 0.0, "turf" if mossy else None)


def crag_wall(seed, high=11.4, wide=4.0, low=0.0, ledge=True):
    """Un tratto di parete di roccia: strati di massi, cenge, radici, edera e una lanterna."""
    m = Model(seed)
    r = m.random
    y = low
    while y < high - 0.3:
        tall = r.uniform(1.0, 1.7)
        x = -wide / 2
        while x < wide / 2 - 0.2:
            span = min(r.uniform(1.1, 2.1), wide / 2 - x)
            deep = r.uniform(0.35, 0.75) if y < 3.0 else r.uniform(0.45, 1.3)
            # In alto la pietra è grigioverde di muschio; il viola resta nelle ombre in basso.
            green = y > 2.0 and r.random() < 0.55
            boulder(m, (x + span / 2, min(y + tall / 2, high - tall / 2), deep * 0.12),
                    (span * 1.12, tall * 1.16, deep), r.random() < 0.4, "ashlar_moss" if green else "rock")
            x += span
        y += tall
    if ledge and low < 4.0:
        ledge_y = r.uniform(4.3, 6.0)
        for x in (-1.2, 0.3, 1.4):
            boulder(m, (x, ledge_y + r.uniform(-0.15, 0.15), 0.6), (1.6, 0.55, 1.5), True)
        lamp_at(m, 0.3, ledge_y + 0.8, 0.55)
        for x in (-1.3, 1.3):
            drape(m, x, ledge_y - 0.2, 1.3, r.uniform(0.7, 1.8), 0.2)
    for _ in range(2):
        x = r.uniform(-wide / 2 + 0.4, wide / 2 - 0.4)
        top = r.uniform(max(low + 2.5, 4.0), high - 0.2)
        pts = [(x, top, 0.55)]
        for k in range(1, 7):
            x += r.uniform(-0.25, 0.25)
            pts.append((x, top - k * min(0.65, (top - low - 0.2) / 6), 0.52 - k * 0.025))
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            m.beam(a, b, 0.2 - k * 0.026, 0.16 - k * 0.02, DARK, bevel=0.03)
    for _ in range(8):
        drape(m, r.uniform(-wide / 2, wide / 2), r.uniform(low + 2.0, high), r.uniform(0.55, 0.75),
              r.uniform(0.5, 1.7), 0.19)
    return m


def gola_winch():
    """L'argano a leva con ingranaggi accanto alla leva della grande chiusa (tavola 312)."""
    m = Model(3130)
    m.box((1.5, 0.16, 1.2), (0, 0.08, 0), DARK, bevel=0.035)
    for z in (-0.36, 0.36):
        m.beam((-0.55, 0.15, z), (-0.05, 1.0, z), 0.18, 0.14, OAK)
        m.beam((0.55, 0.15, z), (0.05, 1.0, z), 0.18, 0.14, OAK)
        m.box((0.45, 0.3, 0.14), (0, 0.9, z), DARK, bevel=0.06)
    m.cylinder(0.12, 1.1, (0, 0.92, 0), IRON, "z", 10)
    m.cylinder(0.22, 0.45, (0, 0.92, 0), OAK, "z", 12)
    for k in range(6):
        m.ring(0.24, 0.028, (0, 0.92, -0.2 + k * 0.08), "rope", "z", 14, 4)
    for z, rad in ((0.55, 0.42), (-0.55, 0.3)):
        m.cylinder(rad, 0.1, (0, 0.92, z), RUST, "z", 18, bevel=0.015)
        for k in range(14):
            a = math.tau * k / 14
            m.box((0.11, 0.1, 0.1), (math.cos(a) * (rad + 0.04), 0.92 + math.sin(a) * (rad + 0.04), z), IRON,
                  Matrix.Rotation(a, 3, "Z"), bevel=0.012)
        m.cylinder(0.11, 0.16, (0, 0.92, z), IRON, "z", 10)
    m.beam((0, 0.95, 0.68), (-0.6, 1.9, 0.68), 0.13, 0.13, OAK, bevel=0.035)
    m.cylinder(0.11, 0.18, (-0.62, 1.93, 0.68), DARK, "z", 10, bevel=0.05)
    m.ring(0.1, 0.03, (-0.45, 1.66, 0.68), "rope", "y", 10, 4)
    return m


def mooring():
    """Bitta di legno con la corda avvolta, il cappello di ferro e un pezzo di catena."""
    m = Model(3131)
    m.box((0.55, 0.12, 0.55), (0, 0.06, 0), "ashlar_moss", bevel=0.04)
    m.cylinder(0.17, 0.8, (0, 0.5, 0), DARK, "y", 10, 0.9, 0.03)
    m.cylinder(0.23, 0.12, (0, 0.95, 0), IRON, "y", 10, bevel=0.035)
    for k in range(4):
        m.ring(0.19, 0.038, (0, 0.42 + k * 0.075, 0), "rope", "y", 14, 5)
    for k in range(5):
        m.ring(0.07, 0.02, (0.2 + k * 0.1, 0.16 - min(k, 2) * 0.01, 0.06), IRON, "y" if k % 2 else "z", 8, 4)
    return m


def pile():
    """Tre pali d'ormeggio legati, piantati sul fondo della Gola (alti 3,6 m)."""
    m = Model(3132)
    for x, z, high in ((-0.22, 0.0, 3.6), (0.2, 0.14, 3.1), (0.1, -0.22, 2.6)):
        m.cylinder(0.17, high, (x, high / 2, z), MOSS, "y", 9, 0.88, 0.035)
    for y in (2.05, 2.2, 2.35):
        m.ring(0.4, 0.035, (0.0, y, -0.02), "rope", "y", 16, 5)
    for y in (0.5, 1.1, 1.7):
        cushion(m, (0, y, 0.3), 0.4, 0.15)
    return m


ALL = {
    "east_gallery_a": lambda: gallery(0), "east_gallery_b": lambda: gallery(1), "east_gallery_c": lambda: gallery(2),
    "east_wheel_door": wheel_door, "east_tally_wall": tally_wall, "east_pulley": pulley,
    "east_skylight": skylight, "east_dome": dome_ring, "east_hoist": hoist,
    "east_vault_rib": vault_rib, "east_pit_arch": pit_arch, "east_spout": spout, "east_pit_floor": pit_floor,
    "east_balcony_rail": balcony_rail, "east_hall_door": hall_door, "east_wall_green": wall_green,
    "east_well_corner": well_corner, "east_well_ring": well_ring, "east_chain_hook": chain_hook,
    "east_big_grate": big_grate, "east_pool_rim": pool_rim,
    "east_shield_1": lambda: shield(1), "east_shield_2": lambda: shield(2), "east_shield_3": lambda: shield(3),
    "east_shield_4": lambda: shield(4), "east_shield_5": lambda: shield(5),
    "east_shield_rail": shield_rail, "east_paint_bench": paint_bench, "east_banner_rack": banner_rack,
    "east_cold_hearth": cold_hearth, "east_window": arch_window, "east_timber_vault": timber_vault,
    "east_pier": pier, "east_round_arch": round_arch, "east_walkway": walkway, "east_fish_bones": fish_bones,
    "east_fish_trap": fish_trap, "east_reeds": reeds, "east_reed_brazier": reed_brazier,
    "east_old_barrel": old_barrel,
    "east_crag_a": lambda: crag_wall(3121), "east_crag_b": lambda: crag_wall(3133),
    "east_crag_c": lambda: crag_wall(3147, ledge=False), "east_crag_top": lambda: crag_wall(3150, low=3.9, ledge=False),
    "east_winch": gola_winch, "east_mooring": mooring, "east_pile": pile,
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
