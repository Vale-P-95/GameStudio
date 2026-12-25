"""La rocca di Wyrmcrest, la porta dell'approdo e il camino della sala grande (tavole 305, 314, 321,
323, 324), in Blender e senza crediti (D-055).

Uso:  python tools/blender/sentina_castle.py [uscita] [nomi...]
Scrive castle, water_gate e hearth in GLB. Coordinate come in Godot (x, su, z), fronte verso +z,
metri; i materiali sono solo nomi, vestiti nel gioco da SentinaProps.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector

import bmesh
from mathutils import noise

UP = Vector((0, 1, 0))


def turn(a):
    """Base ruotata di `a` radianti attorno alla verticale: x lungo il muro, z verso fuori."""
    return Matrix.Rotation(a, 3, "Y")


def stone(m, size, at, basis=None, mossy=False, rnd=None):
    m.box(size, at, "ashlar_moss" if mossy else "ashlar", basis, bevel=0.05, jitter=0.02)


def wall(m, a, b, base, height, thick=1.4, course=0.62, block=1.35, crenel=True, hole=None):
    """Muro di conci dal punto a al punto b (x, z), faccia esterna a destra di chi va da a a b."""
    a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
    run = b - a
    along = run.normalized()
    out = along.cross(UP)
    basis = Matrix((along, UP, out)).transposed()
    r = m.random
    rows = int(height / course)
    for row in range(rows):
        y = base + (row + 0.5) * course
        s = -0.5 * block if row % 2 else 0.0
        while s < run.length:
            width = block * r.uniform(0.75, 1.25)
            left, right = max(s, 0.0), min(s + width, run.length)
            s += width
            if right - left < 0.15:
                continue
            mid = (left + right) / 2
            if hole and hole[0] < mid < hole[1] and y < base + hole[2]:
                continue
            mossy = r.random() < (0.55 if row < 3 else 0.12)
            at = a + along * mid + out * r.uniform(-0.04, 0.05) + UP * y
            stone(m, (right - left - 0.025, course - 0.025, thick), at, basis, mossy)
    top = base + rows * course
    m.box((run.length + 0.3, 0.22, thick + 0.35), a + run / 2 + UP * (top + 0.11), "ashlar_moss",
          basis, bevel=0.06)
    if crenel:
        count = max(int(run.length / 2.0), 1)
        for i in range(count):
            at = a + along * ((i + 0.5) * run.length / count) + out * (thick / 2 - 0.2) + UP * (top + 0.75)
            stone(m, (run.length / count * 0.58, 1.06, 0.55), at, basis, r.random() < 0.3)
    return top


def tower(m, centre, base, height, radius, cone=False):
    """Torretta tonda a corsi di conci, merlata o col cono di paglia."""
    cx, cz = centre
    course = 0.62
    rows = int(height / course)
    count = max(int(math.tau * radius / 1.1), 8)
    for row in range(rows):
        flare = 1.0 + max(0.0, 1.0 - row / 4.0) * 0.18
        for i in range(count):
            a = math.tau * (i + 0.5 * (row % 2)) / count
            r = radius * flare
            at = Vector((cx + math.sin(a) * (r - 0.3), base + (row + 0.5) * course, cz + math.cos(a) * (r - 0.3)))
            stone(m, (math.tau * r / count * 0.97, course - 0.025, 0.6), at, turn(a),
                  m.random.random() < (0.5 if row < 3 else 0.12))
    top = base + rows * course
    m.cylinder(radius + 0.3, 0.26, (cx, top + 0.13, cz), "ashlar_moss", "y", count, bevel=0.06)
    if cone:
        for i, (low, high, rad) in enumerate(((0.0, 1.5, 1.55), (1.0, 2.6, 1.2), (2.1, 3.9, 0.8))):
            m.cylinder(radius * rad, high - low, (cx, top + 0.2 + (low + high) / 2, cz), "thatch", "y",
                       18, taper=0.45 if i < 2 else 0.08, bevel=0.08)
        m.cylinder(0.08, 1.0, (cx, top + 4.4, cz), "iron_worn_nero", "y", 6)
    else:
        for i in range(0, count, 2):
            a = math.tau * i / count
            at = Vector((cx + math.sin(a) * (radius - 0.05), top + 0.75, cz + math.cos(a) * (radius - 0.05)))
            stone(m, (math.tau * radius / count * 0.95, 0.95, 0.45), at, turn(a))


def thatch_roof(m, centre, width, depth, eave, ridge, angle=0.0, over=0.9):
    """Tetto di paglia a due falde con gronda, a file sovrapposte dal bordo sfrangiato; colmo lungo z locale."""
    basis = turn(angle)
    c = Vector(centre)
    r = m.random
    half = width / 2 + over
    rise = ridge - eave
    slope = math.hypot(half, rise)
    rows = max(int(slope / 0.55), 4)
    tilt = math.atan2(rise, half)
    for side in (-1.0, 1.0):
        lean = basis @ Matrix.Rotation(-side * tilt, 3, "Z")
        for row in range(rows):
            t = (row + 0.5) / rows
            x = side * half * (1.0 - t)
            y = eave + rise * t + 0.12
            length = depth + 2 * over * 0.8
            pieces = max(int(length / 1.1), 2)
            for i in range(pieces):
                z = -length / 2 + (i + 0.5) * length / pieces
                jit = r.uniform(-0.07, 0.07)
                at = c + basis @ Vector((x + jit * side, y + jit, z))
                m.box((slope / rows * 1.55, 0.22 + r.uniform(0, 0.08), length / pieces * 1.04), at, "thatch",
                      lean, bevel=0.09, jitter=0.04)
    m.box((0.6, 0.35, depth + 2 * over * 0.85), c + Vector((0, ridge + 0.22, 0)), "thatch", basis, bevel=0.15)
    # Timpani a graticcio sotto le due falde.
    for end in (-1.0, 1.0):
        z = end * (depth / 2 - 0.12)
        steps = 6
        for k in range(steps):
            y0 = eave + rise * k / steps
            span = (width / 2 + 0.1) * (1.0 - (k + 0.5) / steps) * 2
            m.box((span, rise / steps + 0.02, 0.22), c + basis @ Vector((0, y0 + rise / steps / 2, z)),
                  "plaster", basis, bevel=0.0)
        face = z + end * 0.16
        for sx in (-1.0, 1.0):
            m.beam(c + basis @ Vector((sx * half, eave - 0.05, z + end * over * 0.7)),
                   c + basis @ Vector((0, ridge + 0.1, z + end * over * 0.7)), 0.22, 0.3, "wood_salt_scuro")
            m.beam(c + basis @ Vector((sx * width * 0.22, eave, face)),
                   c + basis @ Vector((0, eave + rise * 0.55, face)), 0.14, 0.16, "wood_salt_scuro")
        m.beam(c + basis @ Vector((-width / 2, eave, face)), c + basis @ Vector((width / 2, eave, face)),
               0.22, 0.2, "wood_salt_scuro")
        m.beam(c + basis @ Vector((0, eave, face)), c + basis @ Vector((0, ridge, face)), 0.18, 0.18,
               "wood_salt_scuro")


def window(m, at, angle=0.0, lit=True, w=0.8, h=1.2):
    """Finestra incassata con telaio, piombature e davanzale."""
    basis = turn(angle)
    at = Vector(at)
    m.box((w, h, 0.08), at, "glow" if lit else "dark", basis, bevel=0.0)
    for x in (-w / 2, 0.0, w / 2):
        m.box((0.07 if x == 0.0 else 0.14, h + 0.14, 0.16), at + basis @ Vector((x, 0, 0.04)),
              "wood_salt_scuro", basis, bevel=0.015)
    for y in (-h / 2, 0.08, h / 2):
        m.box((w + 0.16, 0.07 if y == 0.08 else 0.14, 0.18), at + basis @ Vector((0, y, 0.05)),
              "wood_salt_scuro", basis, bevel=0.015)
    m.box((w + 0.45, 0.14, 0.35), at + basis @ Vector((0, -h / 2 - 0.13, 0.12)), "ashlar_moss", basis)


def arch(m, centre, width, spring, depth, angle=0.0, ring=0.55, door=None):
    """Arco di conci a tutto sesto con gli stipiti; `door`: "plank" o "grille" (saracinesca)."""
    basis = turn(angle)
    c = Vector(centre)
    half = width / 2
    for side in (-1.0, 1.0):
        rows = int(spring / 0.55)
        for row in range(rows):
            wide = ring * (1.25 if row % 2 else 1.0)
            at = c + basis @ Vector((side * (half + wide / 2), (row + 0.5) * spring / rows, 0))
            stone(m, (wide, spring / rows - 0.02, depth), at, basis, row < 2)
    count = max(int(math.pi * half / 0.55), 7) | 1
    for i in range(count):
        a = math.pi * (i + 0.5) / count
        r = half + ring / 2
        at = c + basis @ Vector((-math.cos(a) * r, spring + math.sin(a) * r, 0))
        tip = basis @ Matrix.Rotation(a - math.pi / 2, 3, "Z").inverted()
        deep = depth + (0.12 if i == count // 2 else 0.0)
        stone(m, (math.pi * r / count * 0.93, ring * (1.25 if i == count // 2 else 1.0), deep), at, tip, False)
    if door == "plank":
        planks = max(int(width / 0.3), 4)
        for i in range(planks):
            x = -half + (i + 0.5) * width / planks
            height = spring + math.sqrt(max(half * half - x * x, 0.0))
            m.box((width / planks - 0.02, height, 0.16), c + basis @ Vector((x, height / 2, -depth * 0.2)),
                  "wood_salt_scuro", basis, bevel=0.015)
        for y in (spring * 0.28, spring * 0.82):
            m.box((width * 0.96, 0.16, 0.06), c + basis @ Vector((0, y, -depth * 0.2 + 0.11)),
                  "iron_worn_nero", basis, bevel=0.012)
            for i in range(planks):
                x = -half + (i + 0.5) * width / planks
                m.cylinder(0.045, 0.06, c + basis @ Vector((x, y, -depth * 0.2 + 0.16)), "iron_worn_ruggine",
                           "z", 6, bevel=0.008)
    elif door == "grille":
        bars = max(int(width / 0.42), 5)
        for i in range(bars + 1):
            x = -half + i * width / bars
            height = spring + math.sqrt(max(half * half - x * x, 0.0))
            low = spring * 0.72
            if height > low:
                m.beam(c + basis @ Vector((x, low, 0)), c + basis @ Vector((x, height, 0)), 0.11, 0.11,
                       "iron_worn_nero", bevel=0.015)
                m.cylinder(0.09, 0.3, c + basis @ Vector((x, low - 0.14, 0)), "iron_worn_ruggine", "y", 6,
                           taper=2.2, bevel=0.008)
        y = spring * 0.72
        while y < spring + half:
            span = half if y <= spring else math.sqrt(max(half * half - (y - spring) ** 2, 0.0))
            m.beam(c + basis @ Vector((-span, y + 0.1, 0.02)), c + basis @ Vector((span, y + 0.1, 0.02)),
                   0.11, 0.11, "iron_worn_nero", bevel=0.015)
            y += 0.45


def serpent(m, points, thick):
    """Il serpente del casato: un corpo continuo che si assottiglia, con la testa e l'occhio."""
    last = len(points) - 1
    for k in range(last):
        wide = thick * (1.0 - 0.72 * k / last)
        a, b = Vector(points[k]), Vector(points[k + 1])
        m.beam(a, b + (b - a) * 0.35, wide, wide * 0.6, "thatch", bevel=wide * 0.25)
    head, neck = Vector(points[0]), Vector(points[1])
    ahead = (head - neck).normalized()
    m.beam(head - ahead * thick * 0.3, head + ahead * thick * 1.5, thick * 1.5, thick * 0.8, "thatch",
           bevel=thick * 0.35)
    m.box((thick * 0.3, thick * 0.3, thick * 0.3), head + ahead * thick * 0.6 + Vector((0, 0, thick * 0.45)),
          "iron_worn_nero", bevel=0.01)


def banner(m, at, angle=0.0, w=1.3, h=3.6):
    """Stendardo verde salvia a coda di rondine, con il serpente del casato e l'asta."""
    basis = turn(angle)
    at = Vector(at)
    m.cylinder(0.07, w + 0.4, at + basis @ Vector((0, 0, 0.16)), "iron_worn_nero", "x" if angle == 0 else "x", 8)
    cols, rows = 8, 14
    r = m.random
    for i in range(cols):
        x = -w / 2 + (i + 0.5) * w / cols
        length = h * (1.0 - 0.14 * (1.0 - abs(x) / (w / 2))) * r.uniform(0.97, 1.0)
        for j in range(rows):
            y = -(j + 0.5) * length / rows
            wave = math.sin(x * 5.2 + y * 1.6) * 0.07 + 0.16
            m.box((w / cols * 1.04, length / rows * 1.05, 0.035), at + basis @ Vector((x, y, wave)),
                  "cloth_sage", basis, bevel=0.0)
    body = []
    for k in range(27):
        t = k / 26
        x = math.sin(t * math.tau) * w * 0.22
        y = -h * (0.18 + 0.5 * t)
        body.append(at + basis @ Vector((x, y, math.sin(x * 5.2 + y * 1.6) * 0.07 + 0.23)))
    serpent(m, body, w * 0.1)


def lantern(m, at, angle=0.0):
    basis = turn(angle)
    at = Vector(at)
    m.beam(at, at + basis @ Vector((0, 0.1, 0.45)), 0.06, 0.08, "iron_worn_nero", bevel=0.01)
    body = at + basis @ Vector((0, -0.28, 0.45))
    m.box((0.24, 0.36, 0.24), body, "glow", basis, bevel=0.02)
    for y, s in ((0.22, 0.36), (-0.21, 0.3)):
        m.box((s, 0.07, s), body + Vector((0, y, 0)), "iron_worn_nero", basis, bevel=0.015)
    for x in (-0.125, 0.125):
        for z in (-0.125, 0.125):
            m.box((0.035, 0.38, 0.035), body + basis @ Vector((x, 0, z)), "iron_worn_nero", basis, bevel=0.0)


def crag(m, rx, rz, top, seed=7):
    """Lo sperone di roccia sull'acqua: anelli sfaccettati da sotto il pelo dell'acqua alla spianata."""
    piece = bmesh.new()
    sides, levels = 72, 16
    rings = []
    for j in range(levels + 1):
        t = j / levels
        y = -3.0 + (top + 3.0) * t
        grow = 1.38 - 0.36 * t ** 0.6
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            # Pianta a rettangolo arrotondato, più facile da murare di un'ellisse.
            sx, sz = math.cos(a), math.sin(a)
            k = (abs(sx) ** 4 + abs(sz) ** 4) ** -0.25
            p = Vector((sx * k * rx, y, sz * k * rz))
            n = noise.fractal(Vector((p.x * 0.09 + seed, p.y * 0.05, p.z * 0.09)), 0.9, 2.0, 5)
            rib = noise.noise(Vector((i * 0.55, seed, j * 0.12)))
            push = 1.0 if j == levels else grow + n * 0.13 + rib * 0.07 * (1 - t)
            ring.append(piece.verts.new((p.x * push, p.y + (0 if j == levels else n * 0.9), p.z * push)))
        rings.append(ring)
    for j in range(levels):
        for i in range(sides):
            quad = (rings[j][i], rings[j + 1][i], rings[j + 1][(i + 1) % sides], rings[j][(i + 1) % sides])
            piece.faces.new(quad[:3])
            piece.faces.new((quad[0], quad[2], quad[3]))
    piece.faces.new(rings[-1])
    piece.normal_update()
    m.add(piece, Vector(), Matrix.Identity(3), "rock", 0, 0.0, "turf")


def moss_drapes(m, a, b, top, count, long=2.6):
    """Ciuffi di rampicanti che pendono da un bordo."""
    a, b = Vector((a[0], top, a[1])), Vector((b[0], top, b[1]))
    out = (b - a).normalized().cross(UP)
    r = m.random
    for _ in range(count):
        at = a.lerp(b, r.random()) + out * 0.82
        length = r.uniform(0.5, long)
        steps = int(length / 0.16)
        x = 0.0
        for k in range(steps):
            x += r.uniform(-0.07, 0.07)
            leaf = at + (b - a).normalized() * x - UP * (k * 0.16)
            for side in (-1, 1):
                spin = Matrix.Rotation(r.uniform(-0.8, 0.8), 3, "Z") @ Matrix.Rotation(r.uniform(-0.6, 0.6), 3, "X")
                size = 0.2 * (1.0 - 0.5 * k / steps)
                m.box((size, size * 0.7, 0.03), leaf + (b - a).normalized() * side * size * 0.5, "leaf", spin, bevel=0.0)


def steps(m, start, end, width, count):
    a, b = Vector(start), Vector(end)
    run = b - a
    flat = Vector((run.x, 0, run.z)).normalized()
    basis = Matrix((flat.cross(UP) * -1, UP, flat)).transposed()
    tread = Vector((run.x, 0, run.z)).length / count
    for i in range(count):
        at = a + flat * (tread * (i + 0.5)) + UP * (run.y * (i + 1) / count - 0.12)
        stone(m, (width, 0.24 + max(run.y / count, 0), tread * 1.08), at, basis, i % 3 == 0)


def castle():
    """La rocca intera (tavola 323): sperone, cinta merlata, mastio storto, corpo di guardia, attracco."""
    m = Model(323)
    top = 9.0
    crag(m, 20.0, 15.0, top)
    x0, x1, z0, z1 = -18.5, 18.5, -13.5, 13.5
    wall(m, (x0, z1), (-4.6, z1), top, 5.6)
    wall(m, (4.6, z1), (x1, z1), top, 5.6)
    wall(m, (x1, z1), (x1, z0), top, 5.6)
    wall(m, (x1, z0), (x0, z0), top, 6.2)
    wall(m, (x0, z0), (x0, z1), top, 5.6)
    for a, b, n in (((x0, z1), (-4.6, z1), 14), ((4.6, z1), (x1, z1), 14), ((x1, z1), (x1, z0), 18),
                    ((x1, z0), (x0, z0), 30), ((x0, z0), (x0, z1), 18)):
        moss_drapes(m, a, b, top + 5.6, n)
        moss_drapes(m, a, b, top + 0.3, n // 2, 4.0)
    for (x, z), tall, cone in (((x0, z1), 8.6, False), ((x1, z1), 9.2, False), ((x0, z0), 9.8, False),
                               ((x1, z0), 10.4, True)):
        tower(m, (x, z), top - 1.5, tall, 2.5, cone)
        window(m, (x, top + tall - 3.6, z + 2.55), 0.0, False, 0.5, 0.8)
    # La spianata lastricata.
    m.box((x1 - x0 - 0.5, 0.3, z1 - z0 - 0.5), (0, top + 0.05, 0), "ashlar_moss", bevel=0.0)
    # Il mastio, appena storto.
    lean = 0.09
    c = Vector((-3.0, top, -5.0))
    half_w, half_d, high = 5.4, 4.6, 16.8
    basis = turn(lean)
    corners = [c + basis @ Vector((sx * half_w, 0, sz * half_d)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        roof = wall(m, (a.x, a.z), (b.x, b.z), top, high - 3.4, thick=0.9, crenel=False)
    storey = c + Vector((0, roof - top + 0.22, 0))
    m.box((half_w * 2 + 1.0, 3.0, half_d * 2 + 1.0), storey + Vector((0, 1.5, 0)), "plaster", basis, bevel=0.02)
    for sz, face in ((1, half_d + 0.56), (-1, -half_d - 0.56)):
        for y in (0.1, 2.9):
            m.box((half_w * 2 + 1.1, 0.3, 0.2), storey + basis @ Vector((0, y, face)), "wood_salt_scuro", basis)
        for i in range(6):
            x = -half_w - 0.4 + i * (half_w * 2 + 0.8) / 5
            m.box((0.26, 3.0, 0.18), storey + basis @ Vector((x, 1.5, face)), "wood_salt_scuro", basis)
            if i < 5:
                nx = -half_w - 0.4 + (i + 1) * (half_w * 2 + 0.8) / 5
                if i in (1, 3):
                    window(m, storey + basis @ Vector(((x + nx) / 2, 1.55, face)), lean + (0 if sz > 0 else math.pi), True, 0.9, 1.3)
                else:
                    m.beam(storey + basis @ Vector((x, 0.2, face)), storey + basis @ Vector((nx, 2.8, face)),
                           0.16, 0.14, "wood_salt_scuro")
    for sx, face in ((1, half_w + 0.56), (-1, -half_w - 0.56)):
        side = basis @ turn(math.pi / 2)
        for i in range(5):
            z = -half_d - 0.4 + i * (half_d * 2 + 0.8) / 4
            m.box((0.18, 3.0, 0.26), storey + basis @ Vector((face, 1.5, z)), "wood_salt_scuro", basis)
        window(m, storey + basis @ Vector((face, 1.55, 0.05)), lean + sx * math.pi / 2, True, 0.9, 1.3)
    thatch_roof(m, storey + Vector((0, 0, 0)), half_w * 2 + 1.0, half_d * 2 + 1.0, 3.0, 8.4, lean, 1.3)
    for x, y in ((-2.2, 4.0), (1.8, 4.0), (-0.2, 7.4)):
        window(m, c + basis @ Vector((x, y, half_d + 0.5)), lean, y > 5, 0.7, 1.1)
    chimney = c + basis @ Vector((3.2, high - 3.4 + 4.6, -1.5))
    m.box((1.2, 5.0, 1.2), chimney + Vector((0, 1.0, 0)), "ashlar", basis, bevel=0.08)
    m.box((1.5, 0.3, 1.5), chimney + Vector((0, 3.55, 0)), "ashlar_moss", basis)
    # La scala della torre secondaria sul fianco del mastio.
    tower(m, (4.0, -7.0), top, 14.0, 2.2, True)
    # Il corpo di guardia col grande arco, lo stemma e il tetto di paglia.
    gz = z1 + 1.2
    for a, b in (((-4.6, gz), (4.6, gz)),):
        wall(m, a, b, top, 6.4, thick=1.4, crenel=False, hole=(2.6, 6.6, 4.9))
    for sx in (-4.6, 4.6):
        wall(m, (sx, gz - 3.6) if sx > 0 else (sx, gz), (sx, gz) if sx > 0 else (sx, gz - 3.6), top, 6.4,
             thick=1.0, crenel=False)
    arch(m, (0, top, gz + 0.35), 3.4, 2.9, 1.2, door="plank")
    m.box((3.8, 0.55, 0.3), (0, top + 5.55, gz + 0.75), "ashlar_moss", bevel=0.08)
    crest = Vector((0, top + 5.55, gz + 0.95))
    serpent(m, [crest + Vector(((k / 30 - 0.5) * 1.7, math.sin(k / 30 * math.tau * 1.5) * 0.17, 0.05))
                for k in range(31)], 0.15)
    thatch_roof(m, (0, top + 6.2, gz - 1.6), 10.0, 4.6, 0.0, 3.8, 0.0, 0.8)
    for x in (-3.4, 3.4):
        banner(m, (x, top + 5.3, gz + 0.75), 0.0, 1.3, 4.2)
        lantern(m, (x * 0.66, top + 3.3, gz + 0.7))
    # La strada selciata con il ponte ad arco.
    for i in range(34):
        z = gz + 0.8 + i * 0.75
        t = i / 33
        y = top - (top - 0.4) * min(t * 1.25, 1.0)
        m.box((4.4, 0.45, 0.8), (0, y - 0.25, z), "ashlar_moss" if i % 4 == 0 else "ashlar", bevel=0.07, jitter=0.03)
        for x in (-2.35, 2.35):
            stone(m, (0.5, 0.6, 0.78), (x, y + 0.15, z), None, i % 3 == 0)
        # Il corpo del ponte, pieno, con tre luci ad arco per l'acqua.
        if y > 0.8 and i % 9 not in (4, 5, 6):
            m.box((4.3, y + 2.0, 0.76), (0, (y - 2.4) / 2, z), "ashlar_moss" if i % 9 in (3, 7) else "ashlar",
                  bevel=0.06)
        elif y > 3.0:
            m.box((4.3, y - 2.0, 0.76), (0, (y + 1.4) / 2, z), "ashlar", bevel=0.06)
    for x in (-13.8, -9.4, 9.4, 13.8):
        for k in range(5):
            stone(m, (1.1, 1.05, 1.5 - k * 0.26), (x, top + 0.5 + k * 1.02, z1 + 0.75 - k * 0.13), None, k < 2)
    # La porta d'acqua sul fianco est: arco, scala, pontile e due chiatte.
    east = x1 + 5.4
    arch(m, (east, 0.6, 2.0), 2.8, 2.2, 1.6, math.pi / 2, door="plank")
    m.box((3.0, 4.6, 6.0), (east - 1.6, 2.6, 2.0), "ashlar_moss", bevel=0.2)
    steps(m, (east + 0.6, 0.6, 7.5), (x1 + 2.0, top, -6.0), 1.8, 28)
    for i in range(30):
        z = -5.0 + i * 0.5
        m.box((3.4, 0.14, 0.46), (east + 2.2, 0.55, z), "wood_salt", bevel=0.02, jitter=0.03)
    for z in (-5.0, -1.5, 2.0, 5.5, 9.0):
        for x in (east + 0.7, east + 3.9):
            m.cylinder(0.2, 3.0, (x, -0.4, z), "wood_salt_scuro", "y", 9, 0.9)
            m.ring(0.23, 0.05, (x, 0.75, z), "rope", "y", 12, 5)
    for x, z in ((east + 6.0, -1.0), (east + 5.4, 7.0)):
        for i in range(12):
            u = i / 11
            wide = 1.9 * math.sin(math.pi * (0.12 + 0.76 * u)) ** 0.7
            zz = z - 3.0 + 6.0 * u
            m.box((wide, 0.12, 0.56), (x, 0.18, zz), "wood_salt_scuro", bevel=0.02)
            for side in (-1, 1):
                m.box((0.14, 0.55, 0.6), (x + side * wide / 2, 0.42, zz), "wood_salt", bevel=0.03)
    # Gli scarichi del lago sul retro (tavola 321): canali di legno e l'acqua che cade.
    for x in (-7.0, 6.0):
        z = z0 - 0.9
        for dx in (-0.55, 0.55):
            m.box((0.14, 0.6, 3.0), (x + dx, top + 1.0, z - 0.6), "wood_salt_scuro", bevel=0.03)
            m.beam((x + dx, top - 1.4, z + 0.2), (x + dx, top + 0.7, z - 1.6), 0.2, 0.2, "wood_salt_scuro")
        m.box((1.2, 0.14, 3.0), (x, top + 0.75, z - 0.6), "wood_salt", bevel=0.02)
        for k in range(26):
            t = k / 25
            fall = Vector((x, top + 0.85 - (top + 0.8) * t * t, z - 2.1 - 4.6 * t))
            m.box((0.9 + 0.5 * t, 0.8, 0.14), fall, "water", Matrix.Rotation(-0.35 - 0.5 * t, 3, "X"), bevel=0.05, jitter=0.1)
    # Feritoie e finestre lungo la cinta.
    for x in (-13.0, -8.5, 9.0, 13.5):
        window(m, (x, top + 3.0, z1 + 0.75), 0.0, x in (-8.5, 9.0), 0.55, 0.9)
    for x in (-12.0, 0.0, 12.0):
        banner(m, (x, top + 4.8, z0 - 0.9), math.pi, 1.2, 3.0)
    return m


def water_gate():
    """La porta dell'approdo (tavola 305): arco, saracinesca sollevata, pontile, bitte e catena."""
    m = Model(305)
    arch(m, (0, 0, 0), 3.8, 2.3, 1.1, 0.0, 0.6, "grille")
    for side in (-1.0, 1.0):
        wall(m, (side * 3.15 - 0.7, -0.1), (side * 3.15 + 0.7, -0.1), 0.0, 3.8, thick=0.6, block=0.7, crenel=False)
        lantern(m, (side * 2.8, 2.6, 0.45))
    moss_drapes(m, (-3.7, -0.2), (3.7, -0.2), 4.1, 20, 1.8)
    for i in range(16):
        m.box((5.6, 0.1, 0.34), (0, 0.05, 0.7 + i * 0.36), "wood_salt", bevel=0.015, jitter=0.03)
    for x in (-2.9, 2.9):
        for z in (0.9, 3.4, 6.0):
            m.cylinder(0.16, 0.9, (x, 0.4, z), "wood_salt_scuro", "y", 9, 0.9)
            for k in range(3):
                m.ring(0.18, 0.035, (x, 0.45 + k * 0.08, z), "rope", "y", 14, 6)
        for k in range(20):
            z = 0.9 + k * 0.26
            sag = math.sin(math.pi * ((z - 0.9) % 2.55) / 2.55) * 0.18
            m.ring(0.08, 0.022, (x, 0.72 - sag, z), "iron_worn_nero", "x" if k % 2 else "y", 8, 4)
    return m


def hearth():
    """Il camino della sala grande (tavola 324): la cappa di pietra, il fuoco, il tavolo e le panche."""
    m = Model(324)
    arch(m, (0, 0, 0.7), 2.8, 1.5, 1.3, 0.0, 0.6)
    for side in (-1.0, 1.0):
        for row in range(5):
            stone(m, (1.0, 0.52, 1.3), (side * 2.35, 0.27 + row * 0.54, 0.7), None, row == 0)
    m.box((5.9, 0.35, 1.7), (0, 3.2, 0.8), "ashlar_moss", bevel=0.09)
    for row in range(6):
        t = row / 6
        width, deep = 5.2 - 2.8 * t, 1.5 - 0.7 * t
        x = -width / 2
        while x < width / 2 - 0.05:
            size = min(m.random.uniform(0.6, 1.1), width / 2 - x)
            stone(m, (size - 0.02, 0.5, deep), (x + size / 2, 3.62 + row * 0.52, deep / 2), None, m.random.random() < 0.15)
            x += size
    m.box((2.8, 2.9, 0.1), (0, 1.45, 0.08), "dark", bevel=0.0)
    for k in range(5):
        a = -0.6 + k * 0.3
        m.cylinder(0.11, 1.2, (a, 0.18 + 0.05 * (k % 2), 0.75), "wood_salt_scuro", "z", 8)
    for k in range(13):
        at = (m.random.uniform(-0.55, 0.55), 0.0, 0.75 + m.random.uniform(-0.25, 0.25))
        high = (0.75 - abs(at[0])) * m.random.uniform(0.7, 1.2)
        m.cylinder(0.12, 0.07 + high * 0.06, (at[0], 0.3, at[2]), "glow", "y", 6, 0.7)  # le braci: la fiamma è HearthFire
    for side in (-1.0, 1.0):
        banner(m, (side * 3.9, 3.9, 0.05), 0.0, 1.1, 2.9)
        lantern(m, (side * 3.0, 2.3, 0.2))
    m.box((4.2, 0.14, 1.2), (0, 0.95, 4.2), "wood_salt_scuro", bevel=0.03)
    for x in (-1.7, 1.7):
        m.box((0.18, 0.9, 1.0), (x, 0.45, 4.2), "wood_salt", bevel=0.03)
    for z in (3.2, 5.2):
        m.box((3.8, 0.1, 0.4), (0, 0.52, z), "wood_salt", bevel=0.025)
        for x in (-1.6, 1.6):
            m.box((0.14, 0.48, 0.34), (x, 0.24, z), "wood_salt_scuro", bevel=0.02)
    for x, z in ((-1.3, 4.0), (0.2, 4.45), (1.4, 4.05)):
        m.cylinder(0.11, 0.22, (x, 1.13, z), "iron_worn_nero", "y", 10, 0.85)
        m.cylinder(0.24, 0.04, (x + 0.4, 1.04, z), "plaster", "y", 14)
    return m


ALL = {"castle": castle, "water_gate": water_gate, "hearth": hearth}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
