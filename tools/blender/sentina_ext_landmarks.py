"""Porto e cortile di Wyrmcrest (tavole 329 e 330): solo pezzi che funzionano davvero.

Uso:  python tools/blender/sentina_ext_landmarks.py [uscita] [nomi...]
Scrive out_crane_gate, out_harbour, out_stair_tower, out_yard_works, out_flower_arcade (.glb) e i file di zona
src/levels/sentina/data/exterior/{porto,cortile}.json con pose, luci, cadute d'acqua e collisioni.
Coordinate come in Godot (x, su, z), metri, lago a y = 0, Wren alta 1,70 m.

Porto (locale: origine sotto l'arco, +z verso il lago): la barca entra a remi nella darsena, la gru a
bandiera ruota sul ritto e la posa sulle selle dello scalo in secca; la fune va dal tamburo delle due
ruote alla puleggia sul ritto, a quella in punta e al bozzello. A piedi si entra dalla scala di destra,
lontano dal carico, e dal ponte coperto si passa nel cortile.
Cortile: la rampa A serve ballatoio e porta del mastio, la rampa B il cammino di ronda e la vedetta;
non si incrociano mai. La pioggia: cisterna, grondaia, aironi, canaletta, fontana, scarico nel lago.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_model
from sentina_model import Matrix, Vector
from sentina_castle import arch, turn, wall
import sentina_exterior as ext
from sentina_exterior import Piece, UP, ivy_fall, lantern, moss_clump, pile, planks, slab, stone
from sentina_exterior_layout import GATE, GATE_TURN, YARD, turned

import bmesh

ZONES = os.path.join(ext.ROOT, "src/levels/sentina/data/exterior")
sentina_model.TILE.update({"brick": 2.4, "slate": 4.0, "copper": 2.0, "stone_warm": 4.0, "oak_silver": 4.0, "glass_violet": 1.0,
                           "petal_white": 1.0, "petal_blue": 1.0})
DARK, OAK = "wood_salt_scuro", "wood_salt"
QUAY = 0.9
FLOOR = 9.2  # piano della casa della gru e del cortile
# Porto.
DRUM_X, DRUM_R = 6.1, 2.3
BASIN = (-2.0, 3.4, 13.0)  # x0, x1, bocca
LEFT, RIGHT = -9.2, 10.6
POST = Vector((0.0, 0.0, 4.0))
REACH, TIP_Y, POST_TOP = 5.0, 12.7, 13.6
SWING = math.radians(15)  # la bandiera ora sta sulla darsena; lo scalo è a -75 gradi
CRADLE = (POST.x - REACH * math.sin(math.radians(75)), POST.z + REACH * math.cos(math.radians(75)))
AXLE = Vector((0.0, FLOOR + 2.15, 0.7))
WHEEL_R = 1.95
# Cortile.
TOWER = (-9.5, -1.2)
R_IN, R_OUT = 1.45, 3.35
HALF_RISE = 2.7
FLAT = math.radians(15)
RANGE_X, RANGE_Z = (-17.3, -14.9), 11.0
TIER = (YARD + 2.7, YARD + 5.4)
LOOKOUT = YARD + 8.1
FOUNTAIN = (-6.6, 6.9)


# --------------------------------------------------------------------------- attrezzi
def tube(m, centre, rings, surface, sides=28, faceted=False, spin=0.0):
    """Superficie di rivoluzione con le UV svolte: rings = [(quota, raggio), ...] dal basso."""
    index, tile = m.slot(surface), sentina_model.TILE[surface]
    c = Vector((centre[0], 0, centre[1]))
    wide = max(rad for _, rad in rings)
    rows, run, previous = [], 0.0, None
    for y, rad in rings:
        if previous:
            run += math.hypot(y - previous[0], rad - previous[1])
        previous = (y, rad)
        row = []
        for i in range(sides + 1):
            a = spin + math.tau * i / sides
            co = c + Vector((math.sin(a) * rad, y, math.cos(a) * rad))
            row.append((m.mesh.verts.new(co) if i < sides else row[0][0], (a * wide / tile, run / tile)))
        rows.append(row)
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            corners = (low[i], low[i + 1], high[i + 1], high[i])
            face = m.mesh.faces.new([v for v, _ in corners])
            face.material_index = index
            face.smooth = not faceted
            for loop, (_, uv) in zip(face.loops, corners):
                loop[m.uv].uv = uv
            if faceted:
                for edge in face.edges:
                    edge.smooth = False


def prism(m, points, low, high, surface, bevel=0.02):
    """Un blocco a pianta libera (x, z) fra due quote."""
    piece = bmesh.new()
    rows = [[piece.verts.new((x, y, z)) for x, z in points] for y in (low, high)]
    count = len(points)
    piece.faces.new(rows[0])
    piece.faces.new(rows[1][::-1])
    for i in range(count):
        k = (i + 1) % count
        piece.faces.new((rows[0][i], rows[1][i], rows[1][k], rows[0][k]))
    bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
    m.add(piece, Vector(), Matrix.Identity(3), surface, 0, bevel)


def sector(centre, r0, r1, a0, a1, n=1):
    """Pianta di uno spicchio d'anello, angoli da +x verso +z."""
    outer = [(centre[0] + math.cos(a0 + (a1 - a0) * i / n) * r1, centre[1] + math.sin(a0 + (a1 - a0) * i / n) * r1)
             for i in range(n + 1)]
    inner = [(centre[0] + math.cos(a0 + (a1 - a0) * i / n) * r0, centre[1] + math.sin(a0 + (a1 - a0) * i / n) * r0)
             for i in range(n + 1)]
    return outer + inner[::-1]


def course_stones(m, a, b, low, high, surface_mossy=0.2, thick=0.5):
    """Un paramento di conci senza coronamento, faccia a destra di chi va da a a b."""
    a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
    along = (b - a).normalized()
    out = along.cross(UP)
    basis = Matrix((along, UP, out)).transposed()
    length = (b - a).length
    rows = max(round((high - low) / 0.48), 1)
    tall = (high - low) / rows
    for row in range(rows):
        s = -0.5 if row % 2 else 0.0
        while s < length:
            w = m.random.uniform(0.8, 1.35)
            left, right = max(s, 0.0), min(s + w, length)
            s += w
            if right - left > 0.12:
                y = low + (row + 0.5) * tall
                stone(m, (right - left - 0.02, tall - 0.02, thick), a + along * (left + right) / 2 - out * thick / 2 + UP * y,
                      basis, y < 0.6 or m.random.random() < surface_mossy, back=False)


def paving(m, x0, x1, z0, z1, y, hole=None):
    """Selciato a lastre."""
    r = m.random
    z = z0
    while z < z1 - 0.05:
        deep = min(r.uniform(0.75, 1.2), z1 - z)
        x = x0
        while x < x1 - 0.05:
            wide = min(r.uniform(0.8, 1.6), x1 - x)
            if not (hole and hole(x + wide / 2, z + deep / 2)):
                slab(m, wide - 0.04, deep - 0.04, (x + wide / 2, y - 0.15 + r.uniform(-0.012, 0.012), z + deep / 2),
                     r.random() < 0.22)
            x += wide
        z += deep


def rail(m, points, posts=True, high=1.0, surface=OAK):
    """Parapetto di legno lungo una spezzata di punti a terra."""
    points = [Vector(p) for p in points]
    for a, b in zip(points, points[1:]):
        n = max(round((b - a).length / 1.4), 1)
        for y, w in ((high, 0.11), (high * 0.5, 0.08)):
            m.beam(a + UP * y, b + UP * y, w, w, surface)
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            m.beam(p, p + UP * (high + 0.06), 0.12, 0.12, DARK)


def panel(m, a, b, high=1.0):
    """Parapetto intagliato: corrimano e nastri intrecciati (dettaglio della tavola 329)."""
    a, b = Vector(a), Vector(b)
    flat = b - a
    n = max(round(flat.length / 0.62), 1)
    for y, w in ((0.08, 0.13), (high, 0.15)):
        m.beam(a + UP * y, b + UP * y, w, w, "oak_silver")
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        if i % 3 == 0 or i == n:
            m.beam(p, p + UP * (high + 0.12), 0.13, 0.13, DARK)
        if i == n:
            break
        q = a.lerp(b, (i + 1) / n)
        for side in (0.0, math.pi):
            strand = [p.lerp(q, 0.5 + 0.3 * math.sin(side + math.tau * k / 8)) + UP * (0.14 + (high - 0.2) * k / 8)
                      for k in range(9)]
            for u, v in zip(strand, strand[1:]):
                m.beam(u, v + (v - u) * 0.12, 0.075, 0.06, "oak_silver", 0.012)


def interlace(m, a, b, normal, high, surface="oak_silver", pitch=0.5, thick=0.05):
    """Un nastro intrecciato in rilievo da a a b, alto `high`, su una faccia di normale `normal`."""
    a, b, n = Vector(a), Vector(b), Vector(normal).normalized()
    along = (b - a).normalized()
    across = n.cross(along)
    turns = max(round((b - a).length / pitch), 1)
    steps = turns * 6
    for side in (0.0, math.pi):
        points = [a.lerp(b, k / steps) + across * math.sin(side + math.tau * turns * k / steps) * high * 0.4 +
                  n * (0.012 * math.cos(side / 2 + math.pi * turns * k / steps)) for k in range(steps + 1)]
        for u, v in zip(points, points[1:]):
            m.beam(u, v + (v - u) * 0.15, thick, thick, surface, 0.0)
    for s in (-0.5, 0.5):
        m.beam(a + across * s * high, b + across * s * high, thick, thick, surface, 0.0)


def strap(m, at, size, axis="z"):
    """Reggetta di ferro coi chiodi ribattuti sulla faccia davanti."""
    at = Vector(at)
    m.box(size, at, "iron_worn_nero", bevel=0.012)
    for dx in (-0.3, 0.3):
        for dy in (-0.25, 0.25):
            p = at + Vector((dx * size[0], dy * size[1], size[2] / 2))
            m.cylinder(0.028, 0.03, p, "iron_worn_ruggine", "z", 6, bevel=0.0)


def carved_bracket(m, x, foot, head, wide=0.26):
    """Mensola curva di quercia: arco, testa a rotoli, pennacchio pieno col ricciolo sui due fianchi."""
    (y0, z0), (y1, z1) = foot, head
    points = []
    for k in range(8):
        t = k / 7
        y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * (y0 + (y1 - y0) * 0.72) + t * t * y1
        z = (1 - t) ** 2 * z0 + 2 * t * (1 - t) * (z0 + (z1 - z0) * 0.08) + t * t * z1
        points.append(Vector((x, y, z)))
    for a, b in zip(points, points[1:]):
        m.beam(a, b + (b - a) * 0.12, wide, 0.27, DARK)
        rise = y1 - (a.y + b.y) / 2
        if rise > 0.12:
            m.box((wide * 0.5, rise, abs(b.z - a.z) + 0.02), (x, y1 - rise / 2, (a.z + b.z) / 2), DARK, bevel=0.0)
    for k, rad in enumerate((0.17, 0.14, 0.11)):
        m.cylinder(rad, wide + 0.1 - k * 0.02, (x, y1 - 0.02 - k * 0.2, z1 + 0.12 - k * 0.1), DARK, "x", 12, bevel=0.02)
        for s in (-1, 1):
            m.ring(rad * 0.55, 0.022, (x + s * (wide / 2 + 0.05 - k * 0.01), y1 - 0.02 - k * 0.2, z1 + 0.12 - k * 0.1),
                   "oak_silver", "x", 10, 4)
    reach = z1 - z0
    for s in (-1, 1):
        for dz, dy, rad in ((0.62, 0.2, 0.15), (0.38, 0.27, 0.2), (0.16, 0.42, 0.13)):
            m.ring(rad, 0.024, (x + s * (wide * 0.25 + 0.015), y1 - dy, z0 + reach * dz), "oak_silver", "x", 12, 4)
    middle = points[3]
    strap(m, middle, (wide + 0.05, 0.2, 0.34))


def plank_door(m, at, angle, width=1.5, spring=1.6):
    arch(m, at, width, spring, 0.7, angle, 0.34, "plank")


def slate_roof(m, x0, x1, z0, z1, eave, ridge, over=0.45, along="z"):
    """Due falde d'ardesia con spessore, colmo di rame e capriate in vista."""
    def p(across, y, run):
        return Vector((across, y, run)) if along == "z" else Vector((run, y, across))

    a0, a1, b0, b1 = (x0, x1, z0, z1) if along == "z" else (z0, z1, x0, x1)
    mid, half = (a0 + a1) / 2, (a1 - a0) / 2
    slope = (ridge - eave) / half
    for side in (-1, 1):
        low, high = p(mid + side * (half + over), eave - slope * over, 0), p(mid, ridge, 0)
        run = p(0, 0, 1)
        fall = (low - high).normalized()
        up = run.cross(fall)
        if up.y < 0:
            up = -up
        basis = Matrix((run, fall, run.cross(fall))).transposed()
        size = (b1 - b0 + over * 2, (low - high).length, 0.14)
        m.box(size, (low + high) / 2 + p(0, 0, (b0 + b1) / 2) + up * 0.07, "slate", basis, bevel=0.03)
        for end in (b0 - over + 0.08, b1 + over - 0.08):
            m.beam(low + p(0, 0, end) - up * 0.1, high + p(0, 0, end) - up * 0.1, 0.16, 0.26, DARK)
    m.beam(p(mid, ridge + 0.12, b0 - over), p(mid, ridge + 0.12, b1 + over), 0.24, 0.2, "copper")


# --------------------------------------------------------------------------- porto
def tip_of(swing):
    return POST + Vector((math.sin(swing) * REACH, TIP_Y, math.cos(swing) * REACH))


def sheave(m, at, facing, radius=0.32):
    """Puleggia col suo asse: il disco sta nel piano della fune."""
    basis = turn(facing)
    at = Vector(at)
    for k in range(12):
        a, b = math.tau * k / 12, math.tau * (k + 1) / 12
        m.beam(at + basis @ Vector((0, math.cos(a), math.sin(a))) * radius,
               at + basis @ Vector((0, math.cos(b), math.sin(b))) * radius, 0.13, 0.1, OAK, 0.015)
    m.box((0.1, radius * 1.5, radius * 1.5), at, OAK, basis, bevel=0.02)
    m.beam(at - basis @ Vector((0.17, 0, 0)), at + basis @ Vector((0.17, 0, 0)), 0.09, 0.09, "iron_worn_nero")


def crane_gate():
    """La porta d'acqua fra due torri di mattoni e, sopra, la casa della gru con le due ruote."""
    m = Piece(330)
    r = m.random
    for side in (-1, 1):
        c = (side * DRUM_X, 0.0)
        # Zoccolo di conci, canna di mattoni, beccatelli, tetto d'ardesia.
        for row in range(7):
            count = 15
            for i in range(count):
                a = math.tau * (i + 0.5 * (row % 2)) / count
                rad = DRUM_R + 0.32 - row * 0.05
                stone(m, (math.tau * rad / count - 0.02, 0.48, 0.6),
                      (c[0] + math.sin(a) * (rad - 0.3), -0.95 + row * 0.5, math.cos(a) * (rad - 0.3)), turn(a),
                      row < 4 or r.random() < 0.2, back=False)
        tube(m, c, [(2.3, DRUM_R), (11.4, DRUM_R - 0.06)], "brick", 32)
        for y in (6.0, 9.1):
            tube(m, c, [(y, DRUM_R), (y + 0.05, DRUM_R + 0.1), (y + 0.27, DRUM_R + 0.1), (y + 0.32, DRUM_R - 0.05)],
                 "ashlar", 32)
        for i in range(18):
            a = math.tau * i / 18
            for k in range(2):
                stone(m, (0.3, 0.3, 0.3 + 0.22 * k), (c[0] + math.sin(a) * (DRUM_R + 0.05 + 0.1 * k), 11.0 + 0.3 * k,
                                                       math.cos(a) * (DRUM_R + 0.05 + 0.1 * k)), turn(a))
        tube(m, c, [(11.45, DRUM_R - 0.1), (11.46, DRUM_R + 0.36), (11.7, DRUM_R + 0.4), (11.71, DRUM_R + 0.1)],
             "ashlar_moss", 32)
        tube(m, c, [(11.7, DRUM_R + 0.12), (13.0, DRUM_R + 0.12)], "brick", 32)
        tube(m, c, [(12.98, DRUM_R - 0.1), (12.75, DRUM_R + 0.58), (12.85, DRUM_R + 0.61), (14.4, 1.75),
                    (17.6, 0.55), (18.9, 0.06)], "slate", 24)
        m.cylinder(0.12, 0.5, (c[0], 18.9, 0), "copper", "y", 8, 0.5)
        m.cylinder(0.04, 1.2, (c[0], 19.6, 0), "iron_worn_nero", "y", 6)
        for a, y in ((side * 0.35, 7.4), (side * 1.3, 4.6), (side * 0.8, 10.0)):
            out = Vector((math.sin(a), 0, math.cos(a)))
            ext.window(m, Vector((c[0], y, 0)) + out * (DRUM_R + 0.02), a, y > 9, 0.34, 0.85, False)
        # Una porta a livello di banchina: a sinistra il deposito delle funi, a destra il guardiano.
        a = side * 0.62
        out = Vector((math.sin(a), 0, math.cos(a)))
        plank_door(m, Vector((c[0], QUAY, 0)) + out * (DRUM_R + 0.12), a, 1.25, 1.6)
        for _ in range(9):
            a = r.uniform(-1.6, 1.6) + (math.pi if r.random() < 0.3 else 0)
            out = Vector((math.sin(a), 0, math.cos(a)))
            ivy_fall(m, Vector((c[0], r.uniform(3.5, 9.0), 0)) + out * (DRUM_R + 0.06), out, r.uniform(0.9, 3.0), 0.8)
    # La fronte fra le torri: arco d'acqua a luce piena, saracinesca alzata.
    front = 1.2
    for x0, x1 in ((-4.1, -1.75), (1.75, 4.1)):
        course_stones(m, (x0, front), (x1, front), -1.0, 8.6, 0.15, 0.9)
    course_stones(m, (-1.75, front), (1.75, front), 4.6, 8.6, 0.1, 0.9)
    arch(m, (0, -0.6, front - 0.25), 3.5, 2.9, 1.0, 0.0, 0.5)
    for i in range(9):
        x = -1.6 + i * 0.4
        top = 2.3 + math.sqrt(max(1.75 ** 2 - x * x, 0.0))
        if top > 3.0:
            m.beam((x, 2.85, front - 0.6), (x, top, front - 0.6), 0.1, 0.1, "iron_worn_nero")
            m.cylinder(0.02, 0.22, (x, 2.76, front - 0.6), "iron_worn_nero", "y", 6, 3.0, 0.0)
    m.beam((-1.6, 3.2, front - 0.55), (1.6, 3.2, front - 0.55), 0.1, 0.1, "iron_worn_nero")
    # La cala coperta: l'acqua entra, un marciapiede da un lato, volta a travi.
    for x, a, b in ((-2.9, (-2.6, 0.7), (-2.6, -4.2)), (2.9, (2.6, -4.2), (2.6, 0.7))):
        course_stones(m, a, b, -1.0, 5.0, 0.3)
    course_stones(m, (-2.6, -4.2), (2.6, -4.2), -1.0, 5.0, 0.3)
    m.box((1.0, 0.3, 4.6), (2.1, QUAY - 0.15, -1.9), "ashlar_moss")
    plank_door(m, (1.9, QUAY, -4.05), 0.0, 1.0, 1.5)
    m.box((5.4, 0.2, 5.0), (0, 5.0, -1.8), DARK, bevel=0.0)
    for z in (-3.6, -2.2, -0.8):
        m.beam((-2.6, 4.75, z), (2.6, 4.75, z), 0.28, 0.3, DARK)
        for side in (-1, 1):
            m.beam((side * 2.55, 3.3, z), (side * 1.5, 4.7, z), 0.2, 0.22, DARK)
    lantern(m, (-2.5, 2.6, -2.2), math.pi / 2)
    # Il corpo dietro, fino al piano della casa.
    course_stones(m, (3.2, -4.3), (-3.2, -4.3), 0.0, 8.8, 0.3, 0.6)
    for side in (-1, 1):
        a, b = ((3.2, -1.6), (3.2, -4.3)) if side > 0 else ((-3.2, -4.3), (-3.2, -1.6))
        course_stones(m, a, b, 0.0, 8.8, 0.3, 0.6)
    crane_house(m)
    crane_jib(m, front)
    rear_bridge(m)
    return m


def crane_house(m):
    """La casa di quercia: pavimento a sbalzo su mensoloni, ruote al centro, corsie ai lati."""
    r = m.random
    w, z0, z1, top = 2.95, -4.3, 2.9, FLOOR + 4.5
    for x in (-2.7, -1.35, 0.0, 1.35, 2.7):
        m.beam((x, FLOOR - 0.32, z0), (x, FLOOR - 0.32, z1 + 0.25), 0.26, 0.34, DARK)
        if x:
            carved_bracket(m, x, (6.45, 1.2), (FLOOR - 0.55, z1 - 0.05))
            m.box((0.34, 0.5, 0.4), (x, 6.3, 1.25), "ashlar", bevel=0.05)
    z = z0
    while z < z1:
        d = r.uniform(0.3, 0.42)
        # Sotto le ruote il pavimento si ferma: la fossa lascia il giro ai cerchioni.
        if abs(z + d / 2 - AXLE.z) < 0.75:
            for x0, x1 in ((-w, -1.85), (-0.55, 0.55), (1.85, w)):
                m.box((x1 - x0, 0.12, d - 0.03), ((x0 + x1) / 2, FLOOR - 0.06, z + d / 2), OAK, bevel=0.015)
        else:
            m.box((w * 2, 0.12, d - 0.03), (0, FLOOR - 0.06, z + d / 2), OAK, bevel=0.015)
        z += d
    # Telaio: ritti, correnti, saettoni; il davanti resta aperto davanti alle ruote.
    for x in (-w, w):
        for z in (z0, -2.0, 0.3, z1):
            m.beam((x, FLOOR - 0.2, z), (x, top, z), 0.28, 0.28, DARK)
        for y in (FLOOR + 0.05, FLOOR + 1.15, top - 0.1):
            m.beam((x, y, z0), (x, y, z1), 0.22, 0.22, DARK)
        for a, b in ((z0, -2.0), (-2.0, 0.3)):
            m.box((0.1, 1.0, b - a), (x, FLOOR + 0.6, (a + b) / 2), DARK, bevel=0.0)
            m.box((0.1, 3.2, b - a), (x, FLOOR + 2.8, (a + b) / 2), "oak_silver", bevel=0.0)
            m.beam((x + math.copysign(0.09, x), FLOOR + 1.2, a), (x + math.copysign(0.09, x), top - 0.2, b), 0.16, 0.1, DARK)
        ext.window(m, (x + math.copysign(0.08, x), FLOOR + 2.6, -3.15), math.copysign(math.pi / 2, x), True, 0.6, 0.9, False)
    for y in (FLOOR + 0.05, top - 0.1):
        for z in (z0, z1):
            m.beam((-w, y, z), (w, y, z), 0.26, 0.26, DARK)
    rail(m, ((-w, FLOOR, z1), (w, FLOOR, z1)))
    for side in (-1, 1):
        m.beam((side * w, top - 1.3, z1), (side * (w - 1.2), top - 0.15, z1), 0.18, 0.2, DARK)
        # Il dietro, con la porta sul pianerottolo.
        m.box((w - 0.95 + (0.8 if side > 0 else -0.8) * 0.5, 4.4, 0.12),
              (side * (w + 0.95) / 2 + 0.2, FLOOR + 2.2, z0), "oak_silver", bevel=0.0)
    m.box((2.2, 2.0, 0.12), (-0.4, FLOOR + 3.4, z0), "oak_silver", bevel=0.0)
    for x in (-1.2, 0.4):
        m.beam((x, FLOOR, z0 - 0.02), (x, FLOOR + 2.45, z0 - 0.02), 0.2, 0.26, DARK)
    m.beam((-1.35, FLOOR + 2.5, z0 - 0.02), (0.55, FLOOR + 2.5, z0 - 0.02), 0.22, 0.28, DARK)
    # Timpano e tetto.
    ridge = top + 3.3
    for z, out in ((z0, -1), (z1, 1)):
        quad = [Vector((-w, top, z)), Vector((w, top, z)), Vector((0, ridge - 0.1, z))]
        m.card((quad[0], quad[1], quad[2], quad[2].lerp(quad[0], 0.02)), "oak_silver", ((0, 0), (1.5, 0), (0.75, 0.8), (0.74, 0.79)))
        m.card((quad[1], quad[0], quad[2], quad[2].lerp(quad[1], 0.02)), "oak_silver", ((0, 0), (1.5, 0), (0.75, 0.8), (0.74, 0.79)))
        for x in (-1.5, 0.0, 1.5):
            m.beam((x, top, z + out * 0.08), (x, top + 3.2 * (1 - abs(x) / w), z + out * 0.08), 0.18, 0.14, DARK)
    slate_roof(m, -w, w, z0, z1, top, ridge, 0.6)
    carve_front(m, w, z1, top, ridge)
    # Le due ruote: chi cammina entra dal fianco aperto, un gradino sopra la corsia.
    ends = []
    for side in (-1, 1):
        inner, outer = side * 0.65, side * 1.75
        for x in (inner, outer):
            for i in range(20):
                a, b = math.tau * i / 20, math.tau * (i + 1) / 20
                m.beam(AXLE + Vector((x, math.cos(a) * WHEEL_R, math.sin(a) * WHEEL_R)),
                       AXLE + Vector((x, math.cos(b) * WHEEL_R, math.sin(b) * WHEEL_R)), 0.12, 0.24, DARK)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            m.beam(AXLE + Vector((inner, 0, 0)), AXLE + Vector((inner, math.cos(a), math.sin(a) * 1.0)) +
                   Vector((0, math.cos(a), math.sin(a))) * (WHEEL_R - 1.05), 0.11, 0.13, OAK)
        for i in range(4):  # sul fianco aperto solo quattro razze: resta il varco per entrare
            a = math.tau * (i + 0.5) / 4
            m.beam(AXLE + Vector((outer, 0, 0)), AXLE + Vector((outer, math.cos(a) * 1.9, math.sin(a) * 1.9)), 0.11,
                   0.13, OAK)
        for i in range(40):
            a = math.tau * i / 40
            m.box((1.1, 0.07, 0.24), AXLE + Vector(((inner + outer) / 2, math.cos(a) * (WHEEL_R - 0.04),
                                                    math.sin(a) * (WHEEL_R - 0.04))), OAK,
                  Matrix.Rotation(a, 3, "X"), bevel=0.012)
        m.box((0.5, 0.16, 0.9), (side * 2.1, FLOOR + 0.08, AXLE.z), OAK, bevel=0.02)
        for dz in (-0.55, 0.55):
            m.beam((side * 2.35, FLOOR, AXLE.z + dz), (side * 2.35, FLOOR + 2.5, AXLE.z + dz), 0.18, 0.22, DARK)
        m.beam((side * 2.35, AXLE.y - 0.12, AXLE.z - 0.6), (side * 2.35, AXLE.y - 0.12, AXLE.z + 0.6), 0.2, 0.2, DARK)
        ends.append(side * 2.45)
    m.beam(AXLE + Vector((ends[0], 0, 0)), AXLE + Vector((ends[1], 0, 0)), 0.2, 0.2, "iron_worn_nero", 0.03)
    m.cylinder(0.36, 1.1, AXLE, DARK, "x", 16)
    for k in range(9):
        m.ring(0.4, 0.05, AXLE + Vector((-0.4 + k * 0.1, 0, 0)), "rope", "x", 14, 5)
    lantern(m, (-2.75, FLOOR + 2.2, -1.0), math.pi / 2)
    lantern(m, (2.75, FLOOR + 2.2, -1.0), -math.pi / 2)


def carve_front(m, w, z1, top, ridge):
    """Gli intagli della tavola 330 e lo sporto del capomastro, che da lì vede il carico e chiama le ruote."""
    face = z1 + 0.3
    m.box((w * 2 + 0.3, 0.52, 0.09), (0, FLOOR - 0.34, face), DARK, bevel=0.02)
    interlace(m, (-w - 0.05, FLOOR - 0.34, face + 0.055), (w + 0.05, FLOOR - 0.34, face + 0.055), (0, 0, 1), 0.36)
    for x in (-w, w):
        for y in (FLOOR + 0.62, top - 0.55):
            strap(m, (x, y, z1), (0.33, 0.24, 0.33))
    # I cantinelloni del timpano, coi nastri, e il pendaglio al colmo.
    slope = (ridge - top) / w
    for z, n in ((z1 + 0.6, 1), (-4.3 - 0.6, -1)):
        for s in (-1, 1):
            low = Vector((s * (w + 0.5), top - slope * 0.5 - 0.12, z))
            high = Vector((s * 0.12, ridge - slope * 0.12 - 0.12, z))
            m.beam(low, high, 0.1, 0.42, DARK, 0.02)
            interlace(m, low + Vector((0, 0, n * 0.065)), high + Vector((0, 0, n * 0.065)), (0, 0, n), 0.3, pitch=0.46)
        m.cylinder(0.1, 1.1, (0, ridge - 0.25, z + n * 0.05), DARK, "y", 8, 0.7)
        m.cylinder(0.14, 0.2, (0, ridge - 0.85, z + n * 0.05), DARK, "y", 8, 0.4)
    low, high, half, front = top + 0.85, top + 2.05, 0.85, z1 + 0.86
    middle = (z1 + front) / 2
    m.box((half * 2 + 0.16, 0.12, front - z1 + 0.1), (0, low, middle), DARK, bevel=0.02)
    for s in (-1, 1):
        carved_bracket(m, s * 0.68, (low - 0.85, z1 + 0.05), (low - 0.1, front - 0.16), 0.16)
        for z in (z1 + 0.08, front):
            m.beam((s * half, low, z), (s * half, high, z), 0.13, 0.13, DARK)
        m.box((0.07, 0.46, front - z1), (s * half, low + 0.26, middle), DARK, bevel=0.0)
        m.box((0.05, 0.7, front - z1 - 0.1), (s * half, low + 0.84, middle), "glow", bevel=0.0)
        m.beam((s * (half + 0.03), low + 0.5, middle), (s * (half + 0.03), high, middle), 0.05, 0.05, DARK)
    m.box((half * 2, 0.46, 0.07), (0, low + 0.26, front), DARK, bevel=0.0)
    interlace(m, (-half + 0.08, low + 0.27, front + 0.05), (half - 0.08, low + 0.27, front + 0.05), (0, 0, 1), 0.3, pitch=0.4)
    m.box((half * 2, 0.7, 0.05), (0, low + 0.84, front - 0.02), "glow", bevel=0.0)
    for y in (low + 0.5, high):
        m.beam((-half, y, front), (half, y, front), 0.12, 0.12, DARK)
    for x in (-0.28, 0.28):
        m.beam((x, low + 0.5, front), (x, high, front), 0.09, 0.09, DARK)
    for cx in (-0.56, 0.0, 0.56):
        for spin in (-1, 1):
            for k in (-0.5, 0.5):
                c = Vector((cx, low + 0.85 + k * 0.32, front + 0.02))
                m.beam(c + Vector((-0.23, -0.19 * spin, 0)), c + Vector((0.23, 0.19 * spin, 0)), 0.022, 0.03,
                       "iron_worn_nero", 0.0)
    slate_roof(m, -half, half, z1 + 0.3, front, high + 0.05, high + 0.72, 0.2)


def crane_jib(m, front):
    """Il ritto girevole, la bandiera, la fune continua fino alla braca, la barca sopra l'acqua."""
    foot, head = 6.9, POST_TOP
    top = FLOOR + 4.5
    # Ralla in basso su mensola puntellata al muro; collare in alto fra due travi della casa.
    for x in (-0.45, 0.45):
        m.beam((x, foot - 0.25, front - 0.5), (x, foot - 0.25, POST.z + 0.45), 0.3, 0.36, DARK)
        m.beam((x, 4.9, front), (x, foot - 0.4, POST.z), 0.28, 0.32, DARK)
        m.box((0.4, 0.5, 0.35), (x, 4.75, front + 0.08), "ashlar", bevel=0.05)
        m.beam((x, top - 0.12, 0.3), (x, top - 0.12, POST.z + 0.5), 0.26, 0.32, DARK)
    for y in (foot - 0.25, top - 0.12):
        m.beam((-0.62, y, POST.z + 0.42), (0.62, y, POST.z + 0.42), 0.24, 0.24, DARK)
        m.beam((-0.62, y, POST.z - 0.42), (0.62, y, POST.z - 0.42), 0.24, 0.24, DARK)
        m.ring(0.32, 0.06, (POST.x, y + 0.2, POST.z), "iron_worn_nero", "y", 16, 6)
    m.cylinder(0.27, head - foot + 0.6, (POST.x, (head + foot) / 2, POST.z), DARK, "y", 12)
    for y in (foot + 0.8, 9.0, 11.2):
        m.cylinder(0.31, 0.12, (POST.x, y, POST.z), "iron_worn_nero", "y", 12, bevel=0.02)
    d = Vector((math.sin(SWING), 0, math.cos(SWING)))
    side = d.cross(UP)
    tip = tip_of(SWING)
    base = POST + UP * 9.1
    for s in (-0.17, 0.17):
        m.beam(base + side * s, tip + side * s + d * 0.35, 0.16, 0.3, DARK)
    m.beam(POST + UP * 11.3, base.lerp(tip, 0.55), 0.2, 0.22, DARK)
    for t in (0.3, 0.6, 0.85):
        m.box((0.56, 0.36, 0.1), base.lerp(tip, t), "iron_worn_nero", turn(SWING), bevel=0.02)
    pin = POST + UP * (head + 0.42)
    for s in (-0.14, 0.14):
        m.beam(pin + side * s - UP * 0.5, pin + side * s + UP * 0.12, 0.08, 0.3, "iron_worn_nero")
        m.beam(pin + side * s * 1.6, tip + side * s * 1.6 + UP * 0.1, 0.045, 0.045, "iron_worn_nero", 0.0)
    sheave(m, pin, SWING)
    sheave(m, tip, SWING)
    # La fune: tamburo, asse del ritto (così girando non si accorcia), punta, bozzello.
    path = [AXLE + Vector((0, 0.42, 0.1)), pin + UP * 0.32, tip + UP * 0.32 + d * 0.05]
    for a, b in zip(path, path[1:]):
        m.beam(a, b, 0.09, 0.09, "rope", 0.0)
    hook = Vector((tip.x + d.x * 0.32, 6.6, tip.z + d.z * 0.32))
    m.beam(tip + d * 0.32, hook + UP * 0.3, 0.09, 0.09, "rope", 0.0)
    m.box((0.2, 0.5, 0.34), hook + UP * 0.15, DARK, turn(SWING), bevel=0.05)
    m.ring(0.15, 0.045, hook - UP * 0.28, "iron_worn_nero", "x", 12, 6)
    # Braca a quattro capi e due cinghie sotto la chiglia.
    boat = boat_pose()
    for dz in (-1.35, 1.35):
        low = []
        for sx in (-1, 1):
            rim = Vector((boat.x + sx * 0.86, boat.y + 0.48, boat.z + dz))
            m.beam(hook - UP * 0.4, rim, 0.065, 0.065, "rope", 0.0)
            bilge = Vector((boat.x + sx * 0.62, boat.y - 0.26, boat.z + dz))
            m.beam(rim, bilge, 0.16, 0.04, "rope", 0.0)
            low.append(bilge)
        m.beam(low[0], low[1], 0.16, 0.04, "rope", 0.0)


def boat_pose():
    tip = tip_of(SWING)
    return Vector((tip.x + math.sin(SWING) * 0.32, 2.6, tip.z + math.cos(SWING) * 0.32))


STAIR_1 = (Vector((9.55, QUAY, 3.2)), Vector((9.55, 4.96, -3.2)))
STAIR_2 = (Vector((8.4, 4.96, -5.4)), Vector((1.0, FLOOR, -5.4)))
BRIDGE_END = -10.7


def flight(m, a, b, width, base):
    """Una rampa di pietra piena: gradoni e paramenti fino a `base`."""
    count = round((b.y - a.y) / 0.18)
    run = Vector((b.x - a.x, 0, b.z - a.z))
    along = run.normalized()
    side = along.cross(UP)
    basis = Matrix((side, UP, -along)).transposed()
    tread = run.length / count
    for i in range(count):
        at = a + along * tread * (i + 0.5)
        y = a.y + (b.y - a.y) * (i + 1) / count
        stone(m, (width, 0.34, tread * 1.12), (at.x, y - 0.17, at.z), basis, m.random.random() < 0.25)
        for s in (-1, 1):
            low, k = y - 0.3, 0
            while low > base:
                p = Vector((at.x, low - 0.24, at.z)) + side * s * (width / 2 - 0.2)
                if (i + k) % 2 == 0:
                    stone(m, (tread * 2.02, 0.47, 0.42), p + along * tread * 0.5, turn(math.atan2(side.x * s, side.z * s)),
                          low < 1.4 or m.random.random() < 0.2, back=False)
                low -= 0.48
                k += 1


def rear_bridge(m):
    """L'ingresso a piedi: due rampe di pietra, il pianerottolo, il ponte coperto fino alle mura."""
    flight(m, *STAIR_1, 1.8, -1.0)
    flight(m, *STAIR_2, 1.8, 2.0)
    r = m.random
    # Pianerottolo d'angolo.
    course_stones(m, (8.65, -3.2), (10.45, -3.2), -1.0, 4.7)
    course_stones(m, (10.45, -3.2), (10.45, -6.3), -1.0, 4.7)
    course_stones(m, (10.45, -6.3), (8.4, -6.3), -1.0, 4.7)
    course_stones(m, (8.4, -4.5), (8.65, -3.2), -1.0, 4.7)
    paving(m, 8.4, 10.45, -6.3, -3.2, 4.96)
    # Pianerottolo alto dietro la casa.
    course_stones(m, (1.0, -6.3), (-1.7, -6.3), 1.0, FLOOR - 0.3)
    course_stones(m, (-1.7, -6.3), (-1.7, -4.3), 1.0, FLOOR - 0.3)
    paving(m, -1.7, 1.0, -6.3, -4.35, FLOOR)
    for points in (((10.35, QUAY, 3.2), (10.35, 4.96, -3.2), (10.35, 4.96, -6.2), (8.4, 4.96, -6.2), (1.0, FLOOR, -6.2)),
                   ((8.75, QUAY, 3.2), (8.75, 4.96, -3.2)), ((8.4, 4.96, -4.6), (3.3, 7.88, -4.6)),
                   ((-1.6, FLOOR, -6.2), (-1.6, FLOOR, -4.5))):
        rail(m, points, surface=DARK)
    # Il ponte coperto: tre travi, tavolato, ritti, tetto d'ardesia; saettoni dalle due spalle.
    x0, x1, z0, z1 = -1.5, 0.7, BRIDGE_END, -6.3
    planks(m, x0, x1, z0, z1, FLOOR)
    for x in (x0 + 0.1, x1 - 0.1):
        panel(m, (x, FLOOR, z0), (x, FLOOR, z1))
        for z in (z0 + 0.1, (z0 + z1) / 2, z1 - 0.1):
            m.beam((x, FLOOR - 0.3, z), (x, FLOOR + 2.5, z), 0.17, 0.17, DARK)
        m.beam((x, FLOOR + 2.5, z0), (x, FLOOR + 2.5, z1), 0.18, 0.2, DARK)
        m.beam((x, FLOOR - 2.2, z1), (x, FLOOR - 0.35, z1 - 1.7), 0.18, 0.2, DARK)
        m.beam((x, FLOOR - 2.2, z0), (x, FLOOR - 0.35, z0 + 1.7), 0.18, 0.2, DARK)
    for z in (z0 + 0.1, (z0 + z1) / 2, z1 - 0.1):
        m.beam((x0, FLOOR + 2.5, z), (x1, FLOOR + 2.5, z), 0.16, 0.16, DARK)
    slate_roof(m, x0, x1, z0, z1, FLOOR + 2.55, FLOOR + 3.7, 0.4)
    lantern(m, (x0 + 0.25, FLOOR + 1.9, -8.4), math.pi / 2)


def harbour():
    """Le banchine: darsena, scalo in secca con le selle, gradoni sul lago, fanale, scala dal ponte."""
    m = Piece(331)
    r = m.random
    bx0, bx1, mouth = BASIN
    drum = lambda x, z: math.hypot(abs(x) - DRUM_X, z) < DRUM_R + 0.1
    drain = lambda x, z: abs(z - 8.6) < 0.0
    paving(m, LEFT, bx0 - 0.5, 1.4, mouth - 0.45, QUAY, drum)
    paving(m, bx1 + 0.5, RIGHT, 1.4, mouth - 1.45, QUAY, drum)
    # Cordoli e muri di sponda, dentro la darsena e sul lago.
    for a, b in (((bx0, mouth), (bx0, 1.2)), ((bx1, 1.2), (bx1, mouth - 1.0)), ((LEFT, 0.0), (LEFT, mouth)),
                 ((RIGHT, mouth - 1.0), (RIGHT, 0.0)), ((bx1, mouth - 1.0), (RIGHT, mouth - 1.0)),
                 ((LEFT, mouth), (-7.4, mouth)), ((-3.0, mouth), (bx0, mouth))):
        course_stones(m, a, b, -1.2, QUAY - 0.3, 0.5)
        va, vb = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
        out = (vb - va).normalized().cross(UP)
        n = max(round((vb - va).length / 1.1), 1)
        basis = Matrix(((vb - va).normalized(), UP, out)).transposed()
        for i in range(n):
            p = vb.lerp(va, (i + 0.5) / n) - out * 0.2
            stone(m, ((vb - va).length / n - 0.02, 0.34, 0.6), (p.x, QUAY - 0.15, p.z), basis, r.random() < 0.3)
    # Gradoni che scendono nel lago, di lato: si carica a mano, si risale dall'acqua.
    for k in range(9):
        y, z = QUAY - 0.2 * (k + 1), mouth + 0.36 * k
        spread = 0.16 * k
        x = -7.4 - spread
        while x < -3.0 + spread - 0.1:
            w = min(r.uniform(0.9, 1.4), -3.0 + spread - x)
            stone(m, (w - 0.02, 0.42, 0.75), (x + w / 2, y - 0.21, z + 0.2), None, k > 2 or r.random() < 0.3)
            x += w
    # Bitte e anelli.
    for x, z in ((bx0 - 0.45, 11.8), (bx1 + 0.45, 10.4), (bx1 + 0.45, 6.6), (6.0, mouth - 1.4), (RIGHT - 0.45, 6.2)):
        m.cylinder(0.19, 0.6, (x, QUAY + 0.3, z), "iron_worn_nero", "y", 12, 0.82)
        m.cylinder(0.27, 0.13, (x, QUAY + 0.62, z), "iron_worn_nero", "y", 12)
        for k in range(3):
            m.ring(0.2, 0.04, (x, QUAY + 0.14 + k * 0.08, z), "rope", "y", 12, 5)
    for z in (3.6, 8.6):
        m.ring(0.17, 0.035, (bx1 - 0.03, 0.45, z), "iron_worn_nero", "x", 12, 5)
    # Lo scalo in secca, proprio sotto l'arco della bandiera: tre selle sagomate e i puntelli.
    cx, cz = CRADLE
    for dz in (-1.5, 0.0, 1.5):
        m.beam((cx - 1.15, QUAY + 0.14, cz + dz), (cx + 1.15, QUAY + 0.14, cz + dz), 0.3, 0.28, DARK)
        m.box((0.5, 0.26, 0.3), (cx, QUAY + 0.4, cz + dz), OAK, bevel=0.03)
        for s in (-1, 1):
            m.beam((cx + s * 0.3, QUAY + 0.42, cz + dz), (cx + s * 1.02, QUAY + 1.05, cz + dz), 0.26, 0.16, OAK)
            m.beam((cx + s * 1.02, QUAY + 0.2, cz + dz), (cx + s * 1.02, QUAY + 1.12, cz + dz), 0.16, 0.18, DARK)
            m.beam((cx + s * 0.35, QUAY + 0.6, cz + dz), (cx + s * 1.0, QUAY + 1.17, cz + dz), 0.28, 0.05, "rope", 0.01)
    for s in (-0.75, 0.75):
        m.beam((cx + s, QUAY + 0.02, cz - 2.0), (cx + s, QUAY + 0.02, cz + 2.0), 0.2, 0.12, DARK)
    # Canaletta: l'acqua che cola dallo scafo torna in darsena.
    for s in (-0.17, 0.17):
        m.box((bx0 - cx - 0.2, 0.09, 0.1), ((bx0 + cx) / 2, QUAY + 0.02, cz + 0.75 + s), "ashlar_moss", bevel=0.02)
    m.box((bx0 - cx - 0.2, 0.02, 0.24), ((bx0 + cx) / 2, QUAY + 0.012, cz + 0.75), "pool", bevel=0.0)
    # Il lavoro del calafato: rastrelliera di fasciame, caldaia della pece, cavalletto con l'asse.
    for z in (3.9, 5.5):
        for x in (-8.2, -7.0):
            m.beam((x, QUAY, z), (x, QUAY + 1.5, z), 0.13, 0.13, DARK)
        for y in (0.45, 1.0):
            m.beam((-8.3, QUAY + y, z), (-6.9, QUAY + y, z), 0.1, 0.12, DARK)
    for y in (0.45, 1.0):
        for k in range(5):
            m.box((0.22, 0.06, 3.0 + r.uniform(-0.3, 0.5)), (-8.05 + k * 0.25, QUAY + y + 0.09 + 0.06 * (k % 2), 4.7),
                  "oak_silver", turn(r.uniform(-0.03, 0.03)), bevel=0.012)
    pot = Vector((-7.5, QUAY, 7.6))
    for k in range(9):
        a = math.tau * k / 9
        stone(m, (0.34, 0.3, 0.3), pot + Vector((math.sin(a) * 0.52, 0.12, math.cos(a) * 0.52)), turn(a))
    tube(m, (pot.x, pot.z), [(QUAY + 0.3, 0.12), (QUAY + 0.42, 0.36), (QUAY + 0.75, 0.42), (QUAY + 0.95, 0.36),
                             (QUAY + 0.98, 0.42), (QUAY + 0.94, 0.33), (QUAY + 0.8, 0.02)], "iron_worn_nero", 18)
    m.box((0.5, 0.08, 0.5), pot + UP * 0.1, "glow", bevel=0.0)
    for z in (8.7, 10.2):
        for s in (-1, 1):
            m.beam((-4.9 + s * 0.35, QUAY, z), (-4.9, QUAY + 0.8, z), 0.09, 0.1, OAK)
        m.beam((-5.35, QUAY + 0.82, z), (-4.45, QUAY + 0.82, z), 0.12, 0.12, OAK)
    m.box((0.26, 0.06, 2.7), (-4.9, QUAY + 0.91, 9.4), "oak_silver", turn(0.05), bevel=0.012)
    beacon(m, (9.1, 10.0))
    # La scala che porta alla banchina dal ponte del castello.
    return m


def beacon(m, c):
    """Il fanale d'imbocco: torretta ottagona con scala a pioli esterna e lume dietro la grata."""
    tube(m, c, [(QUAY, 1.3), (QUAY + 0.5, 1.28), (QUAY + 0.52, 1.05), (QUAY + 5.6, 0.86)], "stone_warm", 8, True, math.pi / 8)
    tube(m, c, [(6.4, 0.85), (6.65, 1.25), (6.85, 1.28), (6.86, 0.1)], "ashlar", 8, True, math.pi / 8)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        b = math.tau * (i + 1.5) / 8
        p, q = (Vector((c[0] + math.sin(t) * 0.95, 6.86, c[1] + math.cos(t) * 0.95)) for t in (a, b))
        m.beam(p, p + UP * 1.7, 0.12, 0.12, DARK)
        if i != 4:
            m.beam(p + UP * 0.1, q + UP * 1.6, 0.05, 0.05, "iron_worn_nero", 0.0)
            m.beam(p + UP * 1.6, q + UP * 0.1, 0.05, 0.05, "iron_worn_nero", 0.0)
    m.cylinder(0.3, 0.9, (c[0], 7.45, c[1]), "glow", "y", 10)
    tube(m, c, [(8.6, 0.8), (8.4, 1.45), (8.5, 1.48), (9.2, 0.85), (11.0, 0.1), (11.3, 0.02)], "slate", 8, True, math.pi / 8)
    m.cylinder(0.05, 0.9, (c[0], 11.5, c[1]), "copper", "y", 6)
    # Pioli sul lato di terra fino al ballatoio.
    for s in (-0.24, 0.24):
        m.beam((c[0] + s, QUAY, c[1] - 1.5), (c[0] + s, 7.7, c[1] - 1.22), 0.08, 0.08, DARK)
    for k in range(17):
        y = QUAY + 0.3 + k * 0.35
        m.beam((c[0] - 0.24, y, c[1] - 1.5 + 0.041 * (y - QUAY)), (c[0] + 0.24, y, c[1] - 1.5 + 0.041 * (y - QUAY)), 0.05,
               0.05, OAK, 0.0)


LINK = (Vector((2.6, 4.38, 36.05)), Vector((7.1, QUAY, 36.05)))


def causeway_stair():
    """Dal ponte del castello alla banchina: la rampa di pietra, in coordinate del mondo."""
    m = Piece(332)
    flight(m, LINK[1], LINK[0], 1.9, -1.2)
    rail(m, (LINK[0] + Vector((0.3, 0, 0.85)), LINK[1] + Vector((0, 0, 0.85))), surface=DARK)
    rail(m, (LINK[0] + Vector((0.3, 0, -0.85)), LINK[1] + Vector((0, 0, -0.85))), surface=DARK)
    return m


# --------------------------------------------------------------------------- cortile
def climb(half_turns):
    """Quota sopra il cortile dopo un numero di mezzi giri: piano ai pianerottoli, gradini in mezzo."""
    whole = math.floor(half_turns + 1e-9)
    part = (half_turns - whole) * math.pi
    t = min(max((part - FLAT) / (math.pi - 2 * FLAT), 0.0), 1.0)
    return HALF_RISE * (whole + t)


def on_tower(angle, radius, y):
    return Vector((TOWER[0] + math.cos(angle) * radius, y, TOWER[1] + math.sin(angle) * radius))


# (angolo di partenza, mezzi giri, sbocchi: numero di mezzo giro dove il parapetto si apre)
FLIGHTS = {"A": (0.0, 2, (1, 2)), "B": (math.pi, 3, (2,))}


def stair_tower():
    """La torre a due rampe intrecciate attorno a un vuoto: otto pilastri, lanterna di quercia, ardesia."""
    m = Piece(329)
    piers = [math.tau * (i + 0.5) / 8 for i in range(8)]
    for k, rad in enumerate((4.7, 4.3)):
        prism(m, sector(TOWER, 0.05, rad, 0, math.tau * 0.9999, 32), YARD - 0.1, YARD + 0.05 + 0.02 * k, "stone_warm", 0.0)
    eave = LOOKOUT + 3.3
    for a in piers:
        c = on_tower(a, R_OUT + 0.3, 0)
        tube(m, (c.x, c.z), [(YARD, 0.42), (YARD + 0.35, 0.42), (YARD + 0.5, 0.29), (LOOKOUT - 0.4, 0.25),
                             (LOOKOUT - 0.2, 0.36), (LOOKOUT + 0.05, 0.38)], "stone_warm", 8, True, math.pi / 8)
        for y in (YARD + 2.7, YARD + 5.4):
            tube(m, (c.x, c.z), [(y - 0.2, 0.26), (y - 0.08, 0.36), (y + 0.08, 0.36), (y + 0.2, 0.26)], "ashlar", 8, True)
        m.beam((c.x, LOOKOUT, c.z), (c.x, eave, c.z), 0.26, 0.26, "oak_silver")
        c = on_tower(a, R_IN - 0.2, 0)
        tube(m, (c.x, c.z), [(YARD, 0.24), (YARD + 0.3, 0.16), (LOOKOUT, 0.14)], "stone_warm", 8, True)
    for start, halves, gates in FLIGHTS.values():
        step = math.radians(10)
        first = 0
        count = round(halves * math.pi / step)
        extra = round(FLAT / step + 0.5)
        heights = []
        for i in range(1, count + (extra if halves else 0)):
            t0 = i * step - step / 2
            up = min(climb((t0 + step * 0.4) / math.pi), HALF_RISE * halves)
            y = YARD + up
            if up < 0.02:
                continue
            a = start + t0
            prism(m, sector(TOWER, R_IN, R_OUT, a - step / 2 - 0.012, a + step / 2 + 0.012), y - 0.3, y, "stone_warm", 0.018)
            prism(m, sector(TOWER, R_OUT - 0.05, R_OUT + 0.17, a - step / 2 - 0.005, a + step / 2 + 0.005), y - 0.5, y + 0.1,
                  "ashlar", 0.02)
            heights.append((a, t0, y))
        # Balaustre: fuori aperte agli sbocchi, dentro continue.
        for (a, t, y), (b, u, z) in zip(heights, heights[1:]):
            mid = (t + u) / 2 / math.pi
            opening = any(abs(mid - g) * math.pi < FLAT + 0.02 for g in gates)
            for rad, skip in ((R_OUT + 0.05, opening), (R_IN + 0.05, False)):
                if skip:
                    continue
                p, q = on_tower(a, rad, y), on_tower(b, rad, z)
                m.beam(p + UP * 1.0, q + UP * 1.0 + (q - p) * 0.08, 0.2, 0.15, "stone_warm", 0.03)
                for s in ((0.0, 0.5) if rad > 2 else (0.0,)):
                    c = p.lerp(q, s)
                    tube(m, (c.x, c.z), [(c.y + 0.02, 0.08), (c.y + 0.3, 0.05), (c.y + 0.48, 0.085), (c.y + 0.66, 0.05),
                                         (c.y + 0.95, 0.08)], "stone_warm", 6)
        # In cima la rampa finisce: parapetto di traverso dove non c'è altro piano.
        if gates[-1] == halves:
            a, _, y = heights[-1]
            for s in range(5):
                p = on_tower(a + step / 2, R_IN + 0.1 + (R_OUT - R_IN - 0.1) * s / 4, y)
                m.beam(p, p + UP * 1.0, 0.12, 0.12, "stone_warm")
            m.beam(on_tower(a + step / 2, R_IN, y + 1.0), on_tower(a + step / 2, R_OUT, y + 1.0), 0.2, 0.15, "stone_warm")
    # La vedetta: mezzo anello di tavole dove sbocca la rampa B, sopra lo spazio lasciato libero.
    # B arriva a est; il piano copre il mezzo giro seguente e la rampa ha tutta l'altezza sopra di sé.
    a0, a1 = FLAT, math.pi - 0.05
    prism(m, sector(TOWER, R_IN - 0.1, R_OUT + 0.55, a0, a1, 18), LOOKOUT - 0.28, LOOKOUT, "oak_silver", 0.0)
    ring = [a0 + (a1 - a0) * i / 12 for i in range(13)]
    for p, q in zip(ring, ring[1:]):
        for rad in (R_OUT + 0.45, R_IN):
            panel(m, on_tower(p, rad, LOOKOUT), on_tower(q, rad, LOOKOUT), 1.0)
    panel(m, on_tower(a1, R_IN, LOOKOUT), on_tower(a1, R_OUT + 0.45, LOOKOUT))
    # Lanterna: architrave, archetti, tetto a dodici falde col colmo di rame.
    for p, q in zip(piers, piers[1:] + piers[:1]):
        a, b = on_tower(p, R_OUT + 0.3, eave), on_tower(q, R_OUT + 0.3, eave)
        m.beam(a, b, 0.24, 0.34, "oak_silver")
        points = [a.lerp(b, k / 8) - UP * (0.2 + 1.25 * abs(k / 4 - 1) ** 1.7) for k in range(9)]
        for u, v in zip(points, points[1:]):
            m.beam(u, v + (v - u) * 0.1, 0.14, 0.16, "oak_silver", 0.02)
    tops = ((eave - 0.15, R_OUT + 1.35), (eave + 0.35, R_OUT + 0.55), (eave + 1.6, 2.5), (eave + 3.4, 1.35), (eave + 5.4, 0.12))
    tube(m, TOWER, ((eave + 0.1, 0.3), (eave - 0.25, R_OUT + 1.3)) + tops, "slate", 12, True)
    for i in range(12):
        a = math.tau * i / 12
        line = [Vector((TOWER[0] + math.sin(a) * rad, y + 0.03, TOWER[1] + math.cos(a) * rad)) for y, rad in tops]
        for u, v in zip(line, line[1:]):
            m.beam(u, v, 0.12, 0.1, "copper", 0.02)
        m.beam(line[0], line[0] + Vector((math.sin(a) * 0.3, 0.35, math.cos(a) * 0.3)), 0.09, 0.09, "copper", 0.02)
    m.cylinder(0.2, 0.7, (TOWER[0], eave + 5.7, TOWER[1]), "copper", "y", 10, 0.3)
    # I due ponti a ovest (ballatoio e ronda) e quello a est, sul pianerottolo della porta del mastio.
    west, edge = TOWER[0] - R_OUT + 0.15, RANGE_X[1] - 0.05
    for y in TIER:
        foot_bridge(m, west, edge, y)
    foot_bridge(m, TOWER[0] + R_OUT - 0.15, -3.55, TIER[1])
    keep_porch(m)
    return m


def foot_bridge(m, xa, xb, y, width=1.75):
    """Ponticello di pietra ad arco ribassato, coi parapetti."""
    z = TOWER[1]
    lo, hi = min(xa, xb), max(xa, xb)
    n = 6
    for i in range(n):
        x0, x1 = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        mid = ((x0 + x1) / 2 - (lo + hi) / 2) / ((hi - lo) / 2)
        m.box((x1 - x0 + 0.01, 0.3 + 0.55 * mid * mid, width), ((x0 + x1) / 2, y - (0.3 + 0.55 * mid * mid) / 2, z),
              "stone_warm", bevel=0.02)
    for s in (-1, 1):
        p = z + s * (width / 2 - 0.09)
        m.beam((lo + 0.1, y + 1.0, p), (hi - 0.1, y + 1.0, p), 0.2, 0.15, "stone_warm")
        for k in range(max(int((hi - lo) / 0.3), 3)):
            x = lo + 0.2 + (hi - lo - 0.4) * k / max(int((hi - lo) / 0.3) - 1, 2)
            tube(m, (x, p), [(y, 0.08), (y + 0.3, 0.05), (y + 0.48, 0.085), (y + 0.66, 0.05), (y + 0.95, 0.08)],
                 "stone_warm", 6)


def keep_frame():
    basis = turn(ext.LEAN)
    return Vector((ext.KEEP[0], 0, ext.KEEP[1])), basis


def keep_porch(m):
    """La porta del mastio, al primo piano: pianerottolo su mensole e tettoia."""
    c, basis = keep_frame()

    def p(x, y, z):
        return c + basis @ Vector((x, y, z))

    y, wall_z = TIER[1], ext.HALF_D + 0.55
    m.box((2.8, 0.25, 2.6), p(-2.0, y - 0.125, wall_z + 1.3), "stone_warm", basis, bevel=0.04)
    # Posa sugli archi fioriti (flower_arcade); lo sbalzo a sinistra va con due saette al loro primo pilastro.
    for z in (wall_z + 0.95, wall_z + 2.15):
        m.beam(p(-3.35, y - 0.38, z), p(-1.9, y - 0.38, z), 0.24, 0.26, DARK)
        m.beam(p(-2.12, y - 1.75, z), p(-3.2, y - 0.45, z), 0.22, 0.24, DARK)
        m.box((0.3, 0.3, 0.36), p(-2.3, y - 1.85, z), "stone_warm", basis, bevel=0.05)
    plank_door(m, p(-2.0, y, wall_z + 0.25), ext.LEAN, 1.4, 1.7)
    panel(m, p(-0.65, y, wall_z + 0.1), p(-0.65, y, wall_z + 2.5))
    panel(m, p(-0.65, y, wall_z + 2.5), p(-1.75, y, wall_z + 2.5))
    lantern(m, p(-0.85, y + 1.9, wall_z + 0.2), ext.LEAN)


def yard_works():
    """Il lato ovest: ballatoi, grondaia con gli aironi, canaletta, fontana, orto pensile."""
    m = Piece(333)
    r = m.random
    x0, x1 = RANGE_X
    z = TOWER[1]
    posts = [-RANGE_Z + i * 2 * RANGE_Z / 8 for i in range(9)]
    roof_low, roof_high = TIER[1] + 2.75, TIER[1] + 3.75
    for pz in posts:
        # Pilastrini di pietra a terra, ritti di quercia sopra.
        tube(m, (x1 - 0.15, pz), [(YARD, 0.36), (YARD + 0.3, 0.36), (YARD + 0.45, 0.25), (TIER[0] - 0.75, 0.23),
                                  (TIER[0] - 0.55, 0.36), (TIER[0] - 0.4, 0.36)], "stone_warm", 8, True, math.pi / 8)
        m.beam((x1 - 0.15, TIER[0] - 0.4, pz), (x1 - 0.15, roof_low, pz), 0.22, 0.22, "oak_silver")
        for y in TIER:
            m.beam((x0, y - 0.24, pz), (x1 + 0.15, y - 0.24, pz), 0.22, 0.26, DARK)
        m.beam((x0, roof_high, pz), (x1 + 0.35, roof_low - 0.05, pz), 0.16, 0.2, DARK)
        for y in (TIER[1] - 0.4, roof_low):
            for s in (-1, 1):
                if abs(pz + s * 0.9) < RANGE_Z:
                    m.beam((x1 - 0.15, y - 0.95, pz), (x1 - 0.15, y - 0.05, pz + s * 0.85), 0.13, 0.15, "oak_silver")
    for y in TIER:
        planks(m, x0, x1, -RANGE_Z, RANGE_Z, y)
        for a, b in ((-RANGE_Z, z - 0.9), (z + 0.9, RANGE_Z)):
            panel(m, (x1 - 0.15, y, a), (x1 - 0.15, y, b))
        for s in (-1, 1):
            if y == TIER[1]:
                panel(m, (x0 + 0.1, y, s * (RANGE_Z - 0.05)), (x1 - 0.15, y, s * (RANGE_Z - 0.05)))
    m.beam((x1 - 0.15, roof_low, -RANGE_Z - 0.2), (x1 - 0.15, roof_low, RANGE_Z + 0.2), 0.22, 0.24, DARK)
    # Le porte alle due torri d'angolo, in fondo al primo ballatoio.
    for s in (-1, 1):
        plank_door(m, (-16.2, TIER[0], s * (RANGE_Z + 0.25)), 0.0 if s < 0 else math.pi, 1.2, 1.55)
        wide = Vector((-16.1, TIER[0] + 1.25, s * (RANGE_Z + 0.4)))
        for x in (-17.0, -15.2):
            m.box((0.55, 2.55, 0.3), (x, wide.y, wide.z), "ashlar", bevel=0.03)
        m.box((2.4, 0.3, 0.35), (-16.1, TIER[0] + 2.55, wide.z), "ashlar", bevel=0.04)
    # La falda d'ardesia verso il cortile e la grondaia di rame.
    low, high = Vector((x1 + 0.55, roof_low - 0.15, 0)), Vector((x0 - 0.2, roof_high + 0.05, 0))
    fall = (low - high).normalized()
    along = Vector((0, 0, 1))
    basis = Matrix((along, fall, along.cross(fall))).transposed()
    m.box((2 * RANGE_Z + 0.9, (low - high).length, 0.13), (low + high) / 2 + UP * 0.1, "slate", basis, bevel=0.03)
    gutter = Vector((x1 + 0.68, roof_low - 0.28, 0))
    for off, y, size in ((-0.13, 0.05, (0.04, 0.2, 1)), (0.13, 0.05, (0.04, 0.2, 1)), (0.0, -0.05, (0.28, 0.04, 1))):
        m.box((size[0], size[1], 2 * RANGE_Z + 0.9), gutter + Vector((off, y, 0)), "copper", bevel=0.008)
    # La cisterna in cima al ballatoio: raccoglie la falda delle mura e tiene viva la grondaia.
    tank = Vector((-16.1, TIER[1], RANGE_Z - 1.4))
    tube(m, (tank.x, tank.z), [(tank.y, 0.95), (tank.y + 2.3, 0.9), (tank.y + 2.31, 0.8), (tank.y + 2.1, 0.8)], "oak_silver", 18)
    tube(m, (tank.x, tank.z), [(tank.y + 2.1, 0.8), (tank.y + 2.11, 0.01)], "pool", 18)
    for y in (0.3, 1.1, 1.9):
        m.ring(0.95, 0.035, tank + UP * y, "iron_worn_nero", "y", 24, 5)
    m.beam(tank + Vector((0.85, 2.15, 0)), Vector((gutter.x, gutter.y + 0.12, tank.z)), 0.12, 0.12, "copper")
    for hz in HERONS:
        heron(m, Vector((gutter.x + 0.1, gutter.y, hz)))
    # Canaletta lungo il ballatoio, poi cunetta verso la fontana e dalla fontana alla grata del muro.
    cx = CHANNEL
    for s in (-0.42, 0.42):
        n = 16
        for i in range(n):
            pz = -9.6 + (i + 0.5) * 19.2 / n
            if COVERED[0] < pz < COVERED[1]:
                continue
            stone(m, (0.22, 0.42, 19.2 / n - 0.02), (cx + s, YARD + 0.17, pz), None, r.random() < 0.5)
    for pz in (-9.6, 9.6):
        stone(m, (1.06, 0.42, 0.22), (cx, YARD + 0.17, pz), None, True)
    for a, b in ((-9.5, COVERED[0]), (COVERED[1], 9.5)):
        m.box((0.66, 0.05, b - a), (cx, YARD + 0.24, (a + b) / 2), "pool", bevel=0.0)
    # Davanti alla rampa B la canaletta passa sotto lastroni a filo: si attraversa senza inciampo.
    for i in range(4):
        w = (COVERED[1] - COVERED[0]) / 4
        stone(m, (1.1, 0.26, w - 0.03), (cx, YARD - 0.06, COVERED[0] + (i + 0.5) * w), None, i == 2)
    for pz in COVERED:
        stone(m, (1.06, 0.4, 0.2), (cx, YARD + 0.16, pz), None, True)
    fx, fz = FOUNTAIN
    runnel(m, (cx + 0.5, fz), (fx - 2.0, fz))
    runnel(m, (fx, fz + 2.0), (fx, 12.15))
    m.box((0.9, 0.9, 0.12), (fx, YARD + 0.42, 12.26), "ashlar_moss", bevel=0.05)
    m.box((0.6, 0.55, 0.06), (fx, YARD + 0.36, 12.18), "dark", bevel=0.0)
    for k in range(5):
        m.beam((fx - 0.26 + k * 0.13, YARD + 0.1, 12.13), (fx - 0.26 + k * 0.13, YARD + 0.62, 12.13), 0.035, 0.035,
               "iron_worn_nero", 0.0)
    # La fontana: due gradoni, vasca, troppopieno verso lo scarico.
    tube(m, FOUNTAIN, [(YARD, 2.0), (YARD + 0.2, 2.0), (YARD + 0.21, 1.62), (YARD + 0.4, 1.62), (YARD + 0.41, 1.32),
                       (YARD + 0.95, 1.4), (YARD + 1.05, 1.44), (YARD + 1.06, 1.16), (YARD + 0.7, 1.12)], "stone_warm", 24, True)
    tube(m, FOUNTAIN, [(YARD + 0.86, 1.15), (YARD + 0.861, 0.01)], "pool", 24)
    tube(m, FOUNTAIN, [(YARD + 0.6, 0.24), (YARD + 1.3, 0.16), (YARD + 1.45, 0.45), (YARD + 1.55, 0.5), (YARD + 1.5, 0.1)],
         "stone_warm", 12)
    tube(m, FOUNTAIN, [(YARD + 1.52, 0.36), (YARD + 1.521, 0.004)], "pool", 12)
    for a in (0.0, math.pi / 2, math.pi, -math.pi / 2):
        d = Vector((math.sin(a), 0, math.cos(a)))
        c = Vector((fx, 0, fz))
        m.beam(c + d * 0.46 + UP * (YARD + 1.5), c + d * 0.62 + UP * (YARD + 0.88), 0.05, 0.05, "water", 0.0)
    m.box((0.3, 0.16, 0.5), (fx, YARD + 0.92, fz + 1.4), "copper", bevel=0.02)
    m.beam((fx, YARD + 0.9, fz + 1.62), (fx, YARD + 0.1, fz + 1.98), 0.14, 0.05, "water", 0.0)
    hanging_garden(m)
    return m


HERONS = (-8.0, 3.6, 7.6)
CHANNEL = RANGE_X[1] + 1.75
COVERED = (-3.6, 1.2)


def runnel(m, a, b):
    a, b = Vector((a[0], YARD, a[1])), Vector((b[0], YARD, b[1]))
    along = (b - a).normalized()
    side = along.cross(UP)
    basis = Matrix((side, UP, -along)).transposed()
    n = max(round((b - a).length / 0.8), 1)
    for i in range(n):
        p = a.lerp(b, (i + 0.5) / n)
        for s in (-0.2, 0.2):
            stone(m, (0.16, 0.16, (b - a).length / n - 0.02), p + side * s + UP * 0.06, basis, m.random.random() < 0.4)
    m.box((0.26, 0.03, (b - a).length), a.lerp(b, 0.5) + UP * 0.1, "pool", basis, bevel=0.0)


def heron(m, at, basis=None):
    """Il doccione di rame: airone col collo teso, l'acqua esce dal becco lontano dal muro."""
    turned_by = basis or Matrix.Identity(3)
    bones = [((-0.35, -0.02, 0), 0.1), ((0.0, 0.05, 0), 0.2), ((0.32, 0.1, 0), 0.22), ((0.6, 0.18, 0), 0.13),
             ((0.76, 0.4, 0), 0.085), ((0.84, 0.62, 0), 0.075), ((1.0, 0.7, 0), 0.1), ((1.14, 0.62, 0), 0.075)]
    pts = [(at + turned_by @ Vector(p), rad) for p, rad in bones]
    rings = []
    for i, (p, rad) in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        n = turned_by @ Vector((0, 0, 1))
        u = n.cross(d)
        rings.append([p + (u * math.cos(-math.tau * k / 10) + n * math.sin(-math.tau * k / 10)) * rad for k in range(10)])
    m.poly([ring[::-1] for ring in rings], "copper")
    beak = at + turned_by @ Vector((1.18, 0.6, 0))
    for y in (0.035, -0.035):
        m.beam(beak + UP * y, beak + turned_by @ Vector((0.42, -0.2 + y * 0.6, 0)), 0.05, 0.045, "copper", 0.012)
    m.beam(at + turned_by @ Vector((0.98, 0.78, 0)), at + turned_by @ Vector((0.6, 0.86, 0)), 0.03, 0.03, "copper", 0.0)
    for s in (-1, 1):
        for k in range(4):
            m.beam(at + turned_by @ Vector((0.42 - k * 0.1, 0.16 - k * 0.02, s * 0.19)), at + turned_by @ Vector((-0.32 - k * 0.06, 0.12 - k * 0.09, s * 0.17)),
                   0.12, 0.03, "copper", 0.01)
    m.beam(at + turned_by @ Vector((-0.2, -0.45, 0)), at + turned_by @ Vector((0.35, -0.08, 0)), 0.08, 0.1, "iron_worn_nero")


GARDEN = (-13.0, -4.6)


ARCADE = (-2.0, 5.2, 6.75)  # x0, x1, faccia: nel riferimento del mastio, davanti alla sua porta
ARCADE_POOL = (4.2, 8.62)


def flower_bed(m, x0, x1, y, z, deep, spill=0.5):
    """Verde fitto e fiori bianchi e azzurri in una vasca lunga da x0 a x1; `spill` quanto trabocca."""
    r = m.random
    m.box((x1 - x0, 0.06, deep), ((x0 + x1) / 2, y - 0.03, z), "moss", bevel=0.0)
    x = x0 + 0.08
    while x < x1 - 0.04:
        for _ in range(3):
            ext.leaf_card(m, (x + r.uniform(-0.1, 0.1), y + r.uniform(0.1, 0.24), z + r.uniform(-0.3, 0.3) * deep),
                          (r.uniform(-0.7, 0.7), r.uniform(0.2, 0.7), 1), r.uniform(0.34, 0.6))
        petal = "petal_white" if math.sin(x * 2.3 + y * 1.7) > -0.1 else "petal_blue"
        for _ in range(4):
            root = Vector((x + r.uniform(-0.12, 0.12), y, z + r.uniform(-0.35, 0.4) * deep))
            tip = root + Vector((r.uniform(-0.12, 0.12), r.uniform(0.26, 0.52), r.uniform(0.0, 0.2)))
            m.beam(root, tip, 0.016, 0.016, "leaf", 0.0)
            for _ in range(2):
                m.cylinder(r.uniform(0.03, 0.05), 0.03, tip + Vector((r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.03), 0.02)),
                           petal, "z", 5, 0.45, 0.0)
        if r.random() < spill:
            ivy_fall(m, (x, y + 0.02, z + deep / 2 + 0.1), (0, 0, 1), r.uniform(0.4, 1.0), 0.45)
        x += r.uniform(0.2, 0.3)


def trough(m, x0, x1, y, z, deep, high=0.42):
    """Vasca di pietra col bordo a toro."""
    m.box((x1 - x0, high, deep), ((x0 + x1) / 2, y + high / 2, z), "stone_warm", bevel=0.03)
    m.box((x1 - x0 + 0.08, 0.09, 0.12), ((x0 + x1) / 2, y + high - 0.02, z + deep / 2), "stone_warm", bevel=0.035)
    for s, x in ((-1, x0), (1, x1)):
        m.box((0.1, 0.09, deep), (x, y + high - 0.02, z), "stone_warm", bevel=0.03)


def flower_arcade():
    """Gli archi fioriti della tavola 329. Tengono la rupe e reggono il pianerottolo del mastio; dietro il
    primo arco c'è il ripostiglio del giardiniere. La gronda del mastio riempie la vasca in alto, l'airone
    versa il di più nella vasca a terra, dove si attingono gli annaffiatoi. Origine: centro del mastio, YARD."""
    m = Piece(3290)
    r = m.random
    x0, x1, face = ARCADE
    bays, tall, deep = 4, 2.5, 0.8
    bay = (x1 - x0) / bays
    pier, mid = 0.44, face - deep / 2
    half = (bay - pier) / 2
    for tier in range(2):
        y = tier * tall
        spring = 1.28
        course_stones(m, (x0, face - deep - 0.15), (x1, face - deep - 0.15), y, y + tall, 0.35, 0.3)
        for i in range(bays + 1):
            x = x0 + i * bay
            for k in range(3):
                stone(m, (pier + (0.05 if k % 2 else 0.0), spring / 3 - 0.015, deep), (x, y + (k + 0.5) * spring / 3, mid),
                      None, tier == 0 and k == 0)
            m.box((pier + 0.16, 0.13, deep + 0.14), (x, y + spring + 0.05, mid), "stone_warm", bevel=0.03)
        for i in range(bays):
            c = Vector((x0 + (i + 0.5) * bay, y + spring + 0.1, mid))
            for k in range(9):
                a = math.pi * (k + 0.5) / 9
                key = k == 4
                rad = half + 0.12
                m.box((math.pi * rad / 9 * 0.96, 0.24 + 0.06 * key, deep + 0.05 + 0.07 * key),
                      c + Vector((-math.cos(a) * rad, math.sin(a) * rad, 0)), "stone_warm",
                      Matrix.Rotation(a - math.pi / 2, 3, "Z").inverted(), bevel=0.025)
            # I pennacchi fino alla cornice.
            crown = y + tall - 0.14
            for k in range(8):
                u, v = (-bay / 2 + bay * j / 8 for j in (k, k + 1))
                near = min(abs(u), abs(v))
                low = c.y + math.sqrt(max((half + 0.2) ** 2 - near * near, 0.0)) if near < half + 0.2 else c.y
                if crown - low > 0.03:
                    m.box((v - u, crown - low, deep - 0.06), (c.x + (u + v) / 2, (crown + low) / 2, mid), "ashlar", bevel=0.0)
        m.box((x1 - x0 + pier + 0.12, 0.16, deep + 0.3), ((x0 + x1) / 2, y + tall - 0.07, mid + 0.05), "stone_warm", bevel=0.04)
    top = 2 * tall
    m.box((x1 - x0, top - 0.1, 0.1), ((x0 + x1) / 2, top / 2, face - deep - 0.6), "dark", bevel=0.0)
    m.box((x1 - x0 + pier, 0.16, face - 4.2), ((x0 + x1) / 2, top - 0.08, (face + 4.2) / 2), "ashlar", bevel=0.02)
    # A terra: la porta del ripostiglio e tre aiuole; sopra: vasche su mensole; in cima la vasca lunga.
    door = x0 + 0.5 * bay
    m.box((half * 2, 2.1, 0.12), (door, 1.05, face - deep), "dark", bevel=0.0)
    for k in range(5):
        x = door - half + (k + 0.5) * half * 2 / 5
        high = 1.38 + math.sqrt(max(half * half - (x - door) ** 2, 0.0))
        m.box((half * 2 / 5 - 0.02, high, 0.09), (x, high / 2, face - deep + 0.12), DARK, bevel=0.012)
    for y in (0.4, 1.25):
        m.box((half * 1.9, 0.1, 0.04), (door, y, face - deep + 0.19), "iron_worn_nero", bevel=0.01)
    m.ring(0.07, 0.016, (door + half * 0.6, 0.95, face - deep + 0.22), "iron_worn_nero", "z", 10, 5)
    for i in range(bays):
        c = x0 + (i + 0.5) * bay
        if i:
            trough(m, c - half + 0.02, c + half - 0.02, 0.0, face - 0.1, 0.75)
            flower_bed(m, c - half + 0.08, c + half - 0.08, 0.42, face - 0.1, 0.62, 0.3)
        for s in (-0.5, 0.5):
            m.box((0.2, 0.3, 0.42), (c + s * half, tall - 0.22, face + 0.22), "stone_warm", bevel=0.05)
        trough(m, c - half - 0.1, c + half + 0.1, tall, face + 0.12, 0.62)
        flower_bed(m, c - half, c + half, tall + 0.42, face + 0.12, 0.5, 0.6)
    trough(m, 0.0, x1 + 0.1, top, face - 0.15, 0.7, 0.5)
    flower_bed(m, 0.1, ARCADE_POOL[0] - 0.5, top + 0.5, face - 0.15, 0.58, 0.8)
    m.box((x1 - ARCADE_POOL[0] + 0.3, 0.04, 0.56), ((x1 + ARCADE_POOL[0] - 0.3) / 2, top + 0.47, face - 0.15), "pool", bevel=0.0)
    # Il pluviale di rame dalla gronda del mastio alla vasca.
    pipe = x1 - 0.35
    m.cylinder(0.075, 6.5, (pipe, top + 4.4, 4.45), "copper", "y", 8, bevel=0.0)
    m.beam((pipe, top + 1.2, 4.45), (pipe, top + 0.62, face - 0.3), 0.13, 0.13, "copper")
    for y in (2.2, 4.4, 6.6):
        m.box((0.24, 0.07, 0.2), (pipe, top + y, 4.45), "iron_worn_nero", bevel=0.01)
    px, pz = ARCADE_POOL
    heron(m, Vector((px, top + 0.62, face + 0.1)), Matrix.Rotation(-math.pi / 2, 3, "Y"))
    tube(m, (px, pz), [(0.0, 0.86), (0.12, 0.86), (0.13, 0.7), (0.62, 0.74), (0.72, 0.78), (0.73, 0.58), (0.4, 0.56)],
         "stone_warm", 16, True)
    tube(m, (px, pz), [(0.6, 0.58), (0.601, 0.01)], "pool", 16)
    # Il troppopieno finisce nella grata; due annaffiatoi di rame aspettano sul bordo.
    m.box((0.2, 0.08, 0.3), (px + 0.8, 0.6, pz), "stone_warm", bevel=0.02)
    m.box((0.5, 0.05, 0.5), (px + 1.15, 0.03, pz), "dark", bevel=0.0)
    for k in range(5):
        m.box((0.05, 0.04, 0.52), (px + 0.95 + k * 0.1, 0.07, pz), "iron_worn_nero", bevel=0.0)
    for dx, dz in ((-0.95, -0.55), (-1.15, -0.2)):
        at = Vector((px + dx, 0.0, pz + dz))
        tube(m, (at.x, at.z), [(0.02, 0.13), (0.3, 0.12), (0.31, 0.1), (0.1, 0.09)], "copper", 12)
        m.beam(at + Vector((0.1, 0.08, 0)), at + Vector((0.32, 0.34, 0.04)), 0.035, 0.035, "copper", 0.0)
        m.ring(0.11, 0.014, at + Vector((-0.04, 0.32, 0)), "copper", "z", 10, 4)
    for x, z, length in ((x0 + 0.02, face + 0.1, 3.4), (x1 - 0.02, face + 0.1, 2.2), (x0 + bay, face + 0.05, 1.6),
                         (x0 + 3 * bay, face + 0.05, 1.8)):
        ivy_fall(m, (x, top - 0.1, z), (0, 0, 1), length, 0.62)
    lantern(m, (x0 + bay, 1.9, face + 0.06), 0.0)
    return m


def hanging_garden(m):
    """L'orto pensile sul muro nord: tre file di vasche a gradoni su archetti, con la scaletta."""
    r = m.random
    x0, x1 = GARDEN
    back = -12.25
    for k in range(3):
        high = YARD + 0.75 + 0.85 * (2 - k)
        z0, z1 = back + 0.95 * k, back + 0.95 * (k + 1)
        xs = x0 + 1.5
        course_stones(m, (xs, z1), (x1, z1), YARD, high - 0.28, 0.35, 0.3)
        n = 7
        for i in range(n):
            w = (x1 - xs) / n
            stone(m, (w - 0.02, 0.4, 0.2), (xs + (i + 0.5) * w, high - 0.08, z1 - 0.02), None, r.random() < 0.4)
        m.box((x1 - xs, 0.1, 0.9), ((xs + x1) / 2, high - 0.05, (z0 + z1) / 2), "moss", bevel=0.0)
        x = xs + 0.25
        while x < x1 - 0.2:
            zc = (z0 + z1) / 2 + r.uniform(-0.15, 0.15)
            kind = r.random()
            if kind < 0.45:
                for _ in range(3):
                    ext.leaf_card(m, (x + r.uniform(-0.15, 0.15), high + 0.22, zc), (r.uniform(-0.6, 0.6), 0.5, 1), r.uniform(0.45, 0.75))
            elif kind < 0.8:
                for _ in range(9):
                    a = r.uniform(0, math.tau)
                    tip = Vector((x + math.sin(a) * 0.16, high + r.uniform(0.35, 0.65), zc + math.cos(a) * 0.16))
                    m.beam((x, high - 0.05, zc), tip, 0.035, 0.02, "leaf", 0.0)
                    if r.random() < 0.5:
                        m.box((0.07, 0.07, 0.07), tip, "glass_violet" if r.random() < 0.5 else "cream", bevel=0.02)
            else:
                moss_clump(m, (x, high + 0.12, zc), 0.34)
            if r.random() < 0.35:
                ivy_fall(m, (x, high + 0.05, z1 + 0.12), (0, 0, 1), r.uniform(0.5, 1.1), 0.6)
            x += r.uniform(0.35, 0.6)
    flight(m, Vector((x0 + 0.7, YARD, -8.7)), Vector((x0 + 0.7, YARD + 2.2, -12.0)), 1.3, YARD)


# --------------------------------------------------------------------------- pose e collisioni
class Zone:
    """Le voci di un file di zona; ogni punto può essere dato nel riferimento della porta d'acqua."""

    def __init__(self, origin=(0.0, 0.0), yaw=0.0):
        self.origin, self.yaw = origin, yaw
        self.data = {"models": [], "solids": [], "lamps": [], "falls": [], "views": {}}

    def at(self, x, z):
        return turned(self.origin, self.yaw, x, z) if self.yaw else (round(x + self.origin[0], 2), round(z + self.origin[1], 2))

    def put(self, name, x=0.0, y=0.0, z=0.0, yaw=0.0, size=1.0):
        wx, wz = self.at(x, z)
        self.data["models"].append([name, wx, round(y, 2), wz, round(yaw + self.yaw, 1), size])

    def box(self, x0, x1, y0, y1, z0, z1, yaw=0.0):
        wx, wz = self.at((x0 + x1) / 2, (z0 + z1) / 2)
        self.data["solids"].append([wx, round((y0 + y1) / 2, 3), wz, round(x1 - x0, 3), round(y1 - y0, 3),
                                    round(z1 - z0, 3), round(yaw + self.yaw, 2), 0.0])

    def ramp(self, a, b, width, thick=0.3, up=0.0):
        """Un piano inclinato largo `width`, con la faccia alta sulla retta da a a b."""
        a, b = Vector(a), Vector(b)
        run = b - a
        flat = math.hypot(run.x, run.z)
        yaw, pitch = math.atan2(run.x, run.z), -math.atan2(run.y, flat)
        normal = Vector((-run.x * run.y / flat, flat, -run.z * run.y / flat)).normalized() if flat else UP
        mid = (a + b) / 2 - normal * thick / 2 + UP * up
        wx, wz = self.at(mid.x, mid.z)
        self.data["solids"].append([wx, round(mid.y, 3), wz, round(width, 3), round(thick, 3), round(run.length, 3),
                                    round(math.degrees(yaw) + self.yaw, 2), round(math.degrees(pitch), 2)])

    def fence(self, a, b, high=1.1, thick=0.16):
        self.ramp(Vector(a) + UP * high, Vector(b) + UP * high, thick, high)

    def lamp(self, x, y, z, energy, reach):
        wx, wz = self.at(x, z)
        self.data["lamps"].append([wx, round(y, 2), wz, energy, reach])

    def write(self, name):
        path = os.path.join(ZONES, name + ".json")
        with open(path, "w", encoding="utf-8") as out:
            text = json.dumps({k: v for k, v in self.data.items() if v}, separators=(", ", ": "))
            out.write(text.replace("], [", "],\n[") + "\n")
        print("zona", path, len(self.data["solids"]), "collisioni")


def harbour_zone():
    zone = Zone(GATE, GATE_TURN)
    zone.put("out_crane_gate")
    zone.put("out_harbour")
    boat = boat_pose()
    zone.put("out_rowboat", boat.x, boat.y, boat.z)
    zone.put("out_barge", RIGHT + 1.7, 0.18, 6.8)
    bx0, bx1, mouth = BASIN
    zone.box(LEFT, bx0, -1.5, QUAY, 0.0, mouth)
    zone.box(bx1, RIGHT, -1.5, QUAY, 0.0, mouth - 1.0)
    zone.ramp((-5.2, QUAY, mouth), (-5.2, -1.0, mouth + 3.3), 4.6)
    for side in (-1, 1):
        for yaw in (0.0, 45.0):
            zone.box(side * DRUM_X - 1.75, side * DRUM_X + 1.75, -1.0, 13.0, -1.75, 1.75, yaw)
    zone.box(-4.1, -1.75, -1.0, 8.8, 0.3, 1.2)
    zone.box(1.75, 4.1, -1.0, 8.8, 0.3, 1.2)
    zone.box(-1.75, 1.75, 4.0, 8.8, 0.3, 1.2)
    zone.box(-3.2, 3.2, -1.0, 8.8, -4.6, -4.2)
    zone.box(-3.0, 3.0, FLOOR - 0.3, FLOOR, -4.5, 2.9)
    zone.box(-1.7, 1.0, FLOOR - 0.3, FLOOR, -6.3, -4.5)
    for x in (-3.0, 3.0):
        zone.box(x - 0.12, x + 0.12, FLOOR, FLOOR + 4.4, -4.3, 2.9)
    zone.box(-3.0, 3.0, FLOOR, FLOOR + 1.1, 2.85, 3.0)
    zone.box(-3.0, -1.2, FLOOR, FLOOR + 4.4, -4.4, -4.2)
    zone.box(0.4, 3.0, FLOOR, FLOOR + 4.4, -4.4, -4.2)
    for side in (-1, 1):
        zone.box(side * 1.2 - 0.55, side * 1.2 + 0.55, FLOOR, FLOOR + 4.1, AXLE.z - 1.8, AXLE.z + 1.8)
    zone.box(-0.55, 0.55, FLOOR, FLOOR + 2.6, AXLE.z - 0.4, AXLE.z + 0.4)
    # Rampe, pianerottoli, ponte coperto.
    zone.ramp(STAIR_1[0] + Vector((0, 0, 0.2)), STAIR_1[1], 1.8)
    zone.box(8.4, 10.45, 2.0, 4.96, -6.3, -3.2)
    zone.ramp(STAIR_2[0] + Vector((0.2, 0, 0)), STAIR_2[1], 1.8)
    zone.box(-1.5, 0.7, FLOOR - 0.3, FLOOR, BRIDGE_END - 1.2, -6.2)
    for a, b in (((10.4, QUAY, 3.2), (10.4, 4.96, -3.2)), ((10.4, 4.96, -3.2), (10.4, 4.96, -6.3)),
                 ((10.4, 4.96, -6.25), (8.4, 4.96, -6.25)), ((8.4, 4.96, -6.25), (1.0, FLOOR, -6.25)),
                 ((8.7, QUAY, 3.2), (8.7, 4.96, -3.2)), ((8.4, 4.96, -4.55), (3.2, 7.9, -4.55)),
                 ((-1.65, FLOOR, -6.3), (-1.65, FLOOR, -4.4)), ((1.0, FLOOR, -6.25), (0.65, FLOOR, -6.25)),
                 ((-1.4, FLOOR, -6.3), (-1.4, FLOOR, BRIDGE_END)), ((0.6, FLOOR, -6.3), (0.6, FLOOR, BRIDGE_END))):
        zone.fence(a, b)
    zone.box(9.1 - 1.1, 9.1 + 1.1, QUAY, 6.5, 8.9, 11.1)
    cx, cz = CRADLE
    zone.box(cx - 1.1, cx + 1.1, QUAY, QUAY + 1.1, cz - 1.7, cz + 1.7)
    zone.box(-8.4, -6.8, QUAY, QUAY + 1.5, 3.2, 6.2)
    zone.box(-5.3, -4.5, QUAY, QUAY + 0.9, 8.1, 10.7)
    zone.box(-8.0, -7.0, QUAY, QUAY + 1.0, 7.1, 8.1)
    for x, y, z, energy, reach in ((-2.0, 2.6, -2.2, 1.6, 7.0), (0.0, FLOOR + 2.6, -2.4, 0.9, 7.0), (9.1, 7.5, 10.0, 1.8, 11.0),
                                   (-1.0, FLOOR + 1.9, -8.4, 1.0, 5.0), (-7.5, QUAY + 0.5, 7.6, 1.0, 4.0)):
        zone.lamp(x, y, z, energy, reach)
    zone.data["views"].update({
        "tavola_330": [[18.5, 5.0, 53.0], [14.6, 8.4, 25.5], 56],
        "scalo": [[9.0, 2.7, 39.5], [13.0, 3.0, 28.0], 60],
        "casa_gru": [[15.2, 10.9, 20.6], [13.6, 10.9, 25.0], 75],
        "scala_porto": [[28.5, 5.0, 33.0], [20.0, 6.0, 19.0], 60],
    })
    # La scala dal ponte sta già in coordinate del mondo.
    zone.data["models"].append(["out_causeway_stair", 0, 0, 0, 0, 1])
    world = Zone()
    world.ramp(LINK[0], LINK[1], 1.9)
    for s in (-0.9, 0.9):
        world.fence(LINK[0] + Vector((0.3, 0, s)), LINK[1] + Vector((0, 0, s)))
    zone.data["solids"] += world.data["solids"]
    zone.write("porto")


def yard_zone():
    zone = Zone()
    for name in ("out_stair_tower", "out_yard_works"):
        zone.put(name)
    # Piano e mura del cortile, col varco del ponte coperto a sud e quello del corpo di guardia.
    zone.box(-17.4, 17.4, YARD - 0.5, YARD, -12.4, 12.8)
    gap = POSTERN
    for x0, x1 in ((-18.7, -2.4), (2.4, gap - 0.75), (gap + 0.75, 18.7)):
        zone.box(x0, x1, YARD - 0.5, YARD + 6.6, 12.3, 13.7)
    zone.box(-2.4, 2.4, YARD - 0.5, YARD + 6.6, 13.4, 13.7)
    zone.box(gap - 0.75, gap + 0.75, YARD + 2.6, YARD + 6.6, 12.3, 13.7)
    zone.box(gap - 0.8, gap + 0.8, YARD - 0.4, YARD, 12.2, 14.0)
    zone.box(-18.7, 18.7, YARD - 0.5, YARD + 6.6, -13.7, -12.3)
    for x in (-18.0, 18.0):
        zone.box(x - 0.7, x + 0.7, YARD - 0.5, YARD + 6.6, -13.0, 13.0)
    # Lo sperone col mastio.
    c, _ = keep_frame()
    yaw = math.degrees(ext.LEAN)
    zone.box(c.x - 5.4, c.x + 5.4, YARD, YARD + 4.4, c.z - 5.0, c.z + 5.0, yaw)
    zone.box(c.x - 4.65, c.x + 4.65, YARD, YARD + 22, c.z - 4.25, c.z + 4.25, yaw)
    # Gli archi fioriti sotto la porta del mastio, con la vasca dell'airone.
    zone.put("out_flower_arcade", c.x, YARD, c.z, yaw)
    x0, x1, face = ARCADE
    frame = turn(ext.LEAN)
    for a, b, low, high, tall in ((x0 - 0.25, x1 + 0.25, 4.5, face + 0.3, 5.0), (0.0, x1 + 0.1, face - 0.5, face + 0.2, 5.5),
                                  (ARCADE_POOL[0] - 0.7, ARCADE_POOL[0] + 0.7, ARCADE_POOL[1] - 0.7, ARCADE_POOL[1] + 0.7, 0.75)):
        at = c + frame @ Vector(((a + b) / 2, 0, (low + high) / 2))
        w, d = (b - a) / 2, (high - low) / 2
        zone.box(at.x - w, at.x + w, YARD, YARD + tall, at.z - d, at.z + d, yaw)
    beak = c + frame @ Vector((ARCADE_POOL[0], 0, face + 1.32))
    zone.data["falls"].append([round(beak.x, 2), round(YARD + 6.0, 2), round(beak.z, 2), round(yaw, 1), 0.16, 5.4])
    glow = c + frame @ Vector((x0 + 1.8, 0, face + 0.6))
    zone.lamp(glow.x, YARD + 1.7, glow.z, 0.9, 5.0)
    # La torre: ogni rampa a tratti di venti gradi, parapetti dentro e fuori.
    span = math.radians(15)
    for start, halves, gates in FLIGHTS.values():
        t = FLAT
        end = halves * math.pi + FLAT
        top = HALF_RISE * halves
        while t < end - 0.01:
            u = min(t + span, end)
            ya, yb = (YARD + min(climb(v / math.pi), top) for v in (t, u))
            mid = (R_IN + R_OUT) / 2
            a, b = on_tower(start + t, mid, ya), on_tower(start + u, mid, yb)
            over = (b - a) * 0.07
            zone.ramp(a - over, b + over, R_OUT - R_IN + 0.1, 0.2)
            level = (t + u) / 2 / math.pi
            opening = any(abs(level - g) * math.pi < FLAT for g in gates)
            for rad, skip in ((R_OUT + 0.06, opening), (R_IN - 0.06, False)):
                if not skip:
                    zone.fence(on_tower(start + t, rad, ya), on_tower(start + u, rad, yb))
            t = u
        if gates[-1] == halves:
            zone.fence(on_tower(start + end, R_IN, YARD + top), on_tower(start + end, R_OUT, YARD + top))
    for i in range(12):
        a, b = (FLAT + (math.pi - 0.05 - FLAT) * k / 12 for k in (i, i + 1))
        mid = (R_IN + R_OUT + 0.45) / 2
        pa, pb = on_tower(a, mid, LOOKOUT), on_tower(b, mid, LOOKOUT)
        over = (pb - pa) * 0.12
        zone.ramp(pa - over, pb + over, R_OUT - R_IN + 0.6, 0.2)
        zone.fence(on_tower(a, R_OUT + 0.45, LOOKOUT), on_tower(b, R_OUT + 0.45, LOOKOUT))
        zone.fence(on_tower(a, R_IN - 0.05, LOOKOUT), on_tower(b, R_IN - 0.05, LOOKOUT))
    zone.fence(on_tower(math.pi - 0.05, R_IN, LOOKOUT), on_tower(math.pi - 0.05, R_OUT + 0.45, LOOKOUT))
    for k in range(8):
        p = on_tower(math.tau * (k + 0.5) / 8, R_OUT + 0.3, 0)
        zone.box(p.x - 0.28, p.x + 0.28, YARD, LOOKOUT, p.z - 0.28, p.z + 0.28)
    # Ponti, ballatoi, pianerottolo del mastio.
    z, x0, x1 = TOWER[1], *RANGE_X
    for y in TIER:
        zone.box(x0, x1, y - 0.3, y, -RANGE_Z, RANGE_Z)
        zone.box(x1 - 0.1, TOWER[0] - R_OUT + 0.3, y - 0.3, y, z - 0.88, z + 0.88)
        for s in (-0.85, 0.85):
            zone.fence((x1 - 0.1, y, z + s), (TOWER[0] - R_OUT - 0.05, y, z + s))
        for a, b in ((-RANGE_Z, z - 0.9), (z + 0.9, RANGE_Z)):
            zone.fence((x1 - 0.15, y, a), (x1 - 0.15, y, b))
        for s in (-1, 1):
            zone.box(x0, x1, y, y + 2.2, s * RANGE_Z - 0.1, s * RANGE_Z + 0.1)
    zone.box(TOWER[0] + R_OUT - 0.3, -3.4, TIER[1] - 0.3, TIER[1], z - 0.88, z + 0.88)
    for s in (-0.85, 0.85):
        zone.fence((TOWER[0] + R_OUT + 0.05, TIER[1], z + s), (-3.6, TIER[1], z + s))
    porch = c + turn(ext.LEAN) @ Vector((-2.0, 0, ext.HALF_D + 1.85))
    zone.box(porch.x - 1.4, porch.x + 1.4, TIER[1] - 0.3, TIER[1], porch.z - 1.3, porch.z + 1.3, yaw)
    basis = turn(ext.LEAN)
    q = lambda x, dz: c + basis @ Vector((x, 0, ext.HALF_D + 0.55 + dz)) + UP * TIER[1]
    zone.fence(q(-0.65, 0.0), q(-0.65, 2.5))
    zone.fence(q(-0.65, 2.5), q(-1.75, 2.5))
    for pz in [-RANGE_Z + i * 2 * RANGE_Z / 8 for i in range(9)]:
        zone.box(x1 - 0.4, x1 + 0.1, YARD, TIER[0], pz - 0.25, pz + 0.25)
    for a, b in ((-9.7, COVERED[0] - 0.1), (COVERED[1] + 0.1, 9.7)):
        zone.box(CHANNEL - 0.5, CHANNEL + 0.5, YARD, YARD + 0.38, a, b)
    fx, fz = FOUNTAIN
    for a in (0.0, 45.0):
        zone.box(fx - 1.1, fx + 1.1, YARD, YARD + 1.05, fz - 1.1, fz + 1.1, a)
    zone.box(GARDEN[0] + 1.4, GARDEN[1], YARD, YARD + 1.1, -12.3, -9.35)
    zone.box(-16.1 - 0.9, -16.1 + 0.9, TIER[1], TIER[1] + 2.3, RANGE_Z - 2.3, RANGE_Z - 0.5)
    # Gli aironi versano nella canaletta.
    for hz in HERONS:
        zone.data["falls"].append([round(CHANNEL + 0.02, 2), round(TIER[1] + 2.85, 2), hz, 90, 0.16,
                                   round(TIER[1] + 2.85 - YARD - 0.28, 2)])
    for x, y, lz, energy, reach in ((-16.4, TIER[0] + 1.9, 6.0, 1.0, 6.0), (-16.4, TIER[0] + 1.9, -7.0, 1.0, 6.0),
                                    (TOWER[0], LOOKOUT + 1.8, TOWER[1], 1.2, 8.0), (porch.x, TIER[1] + 1.9, porch.z, 1.0, 5.0)):
        zone.lamp(x, y, lz, energy, reach)
    zone.data["views"].update({
        "tavola_329": [[1.5, 17.5, 12.0], [-10.5, 13.6, -2.0], 68],
        "cortile_terra": [[0.5, 11.0, 10.6], [-10.5, 13.0, -1.5], 72],
        "scala_dentro": [[-9.5, 10.6, -1.2], [-9.4, 18.0, -1.1], 80],
        "archi_fioriti": [[-6.8, 11.2, 8.6], [1.0, 12.0, -0.4], 62],
        "intagli_gru": [[9.5, 5.4, 34.5], [13.2, 10.6, 25.5], 58],
        "ballatoio": [[-16.1, 13.5, 9.0], [-15.6, 13.1, -4.0], 70],
    })
    zone.write("cortile")


POSTERN = turned(GATE, GATE_TURN, -0.4, BRIDGE_END)[0]
MODELS = {"out_crane_gate": crane_gate, "out_harbour": harbour, "out_causeway_stair": causeway_stair,
          "out_stair_tower": stair_tower, "out_yard_works": yard_works,
          "out_flower_arcade": flower_arcade}

if __name__ == "__main__":
    wanted = sys.argv[2:] or list(MODELS) + ["zone"]
    for name in wanted:
        if name == "zone":
            harbour_zone()
            yard_zone()
        else:
            MODELS[name]().export(name)
