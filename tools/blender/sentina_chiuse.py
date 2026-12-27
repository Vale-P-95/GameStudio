"""La galleria delle chiuse e il pozzo del kappa (tavole 308, 309, 315): volte, argani, paratoie,
ingranaggi, cordoli, cupola col lucernario e dettagli dell'acqua. Solo scena, in Blender (D-055).

Uso:  python tools/blender/sentina_chiuse.py [uscita] [nomi...]
Coordinate come in Godot (x, su, z), metri. I pezzi a parete hanno l'origine sul filo del muro
(fronte +z); volte, cordoli e vasca hanno l'origine indicata nella loro descrizione.
Ingombri e posizioni stanno in src/levels/sentina/data/dressing/{chiuse,kappa}.json.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector, TILE
from sentina_castle import turn
from sentina_rooms_east import curve, drape, rope, lamp_at

import bmesh

OAK, DARK, MOSS = "wood_salt", "wood_salt_scuro", "wood_salt_muschio"
IRON, RUST = "iron_worn_nero", "iron_worn_ruggine"
TILE.update(daylight=1.0, shaft=1.0)  # le stesse parole di LOOKS in sentina_props.gd


# --------------------------------------------------------------------------------------- pezzi

def cushion(m, at, wide, deep=0.12):
    """Zolla di muschio senza smussi: stessa forma di quella delle stanze est, un quarto dei triangoli."""
    r = m.random
    for _ in range(int(wide / 0.11) + 1):
        m.box((r.uniform(0.1, 0.22), r.uniform(0.05, 0.11), r.uniform(deep * 0.7, deep * 1.3)),
              (at[0] + r.uniform(-wide / 2, wide / 2), at[1], at[2] + r.uniform(-0.04, 0.04)), "turf",
              turn(r.uniform(-0.6, 0.6)), bevel=0.0)


def roll(a):
    """Rotazione nel piano della parete (attorno a z)."""
    return Matrix.Rotation(a, 3, "Z")


def chain(m, a, b, size=0.075, surface=IRON):
    """Catena a maglie alternate da `a` a `b`."""
    a, b = Vector(a), Vector(b)
    count = max(int((b - a).length / (size * 1.55)), 1)
    for k in range(count):
        m.ring(size, size * 0.27, a.lerp(b, (k + 0.5) / count), surface, "z" if k % 2 else "x", 6, 3)


def spoked(m, at, radius, spokes=8, rim=OAK, teeth=0, knobs=False):
    """Ruota a raggi nel piano xy: cerchione a settori, cerchio di ferro, mozzo, denti o caviglie."""
    at = Vector(at)
    sides = max(int(radius * 18), 9)
    for i in range(sides):
        a = math.tau * (i + 0.5) / sides
        m.box((math.tau * radius / sides * 1.04, radius * 0.17, 0.11),
              at + Vector((math.cos(a) * radius, math.sin(a) * radius, 0)), rim, roll(a + math.pi / 2), bevel=0.0)
    m.ring(radius * 1.09, 0.022, at + Vector((0, 0, 0.02)), IRON, "z", sides, 3)
    for i in range(spokes):
        a = math.tau * i / spokes
        out = Vector((math.cos(a), math.sin(a), 0))
        m.beam(at + out * 0.08, at + out * radius, radius * 0.11, 0.07, rim, bevel=0.0)
        if knobs:
            m.beam(at + out * radius * 1.05, at + out * radius * 1.32, 0.06, 0.06, DARK, bevel=0.015)
    for i in range(teeth):
        a = math.tau * i / teeth
        m.box((radius * 0.16, math.tau * radius / teeth * 0.45, 0.09),
              at + Vector((math.cos(a) * radius * 1.17, math.sin(a) * radius * 1.17, 0)), IRON, roll(a), bevel=0.0)
    m.cylinder(radius * 0.22, 0.2, at + Vector((0, 0, 0.02)), RUST, "z", 12)
    m.cylinder(radius * 0.09, 0.3, at + Vector((0, 0, 0.02)), IRON, "z", 8)


def pulley_block(m, at, radius=0.18):
    at = Vector(at)
    m.cylinder(radius, 0.09, at, OAK, "z", 12, bevel=0.015)
    m.ring(radius, 0.03, at, RUST, "z", 12, 4)
    for z in (-0.07, 0.07):
        m.box((0.09, radius * 2.3, 0.035), at + Vector((0, radius * 0.35, z)), IRON, bevel=0.008)


def rivet_band(m, x, y, z, wide, count=6):
    m.box((wide, 0.13, 0.05), (x, y, z), IRON, bevel=0.012)
    for i in range(count):
        m.cylinder(0.032, 0.04, (x - wide / 2 + (i + 0.5) * wide / count, y, z + 0.035), RUST, "z", 6, bevel=0.0)


def shell(m, rows, surface):
    """Superficie a griglia a una faccia: `rows` = file di punti, la faccia guarda (du x dv)."""
    piece = bmesh.new()
    verts = [[piece.verts.new(p) for p in row] for row in rows]
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            quad = (verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1])
            if len({tuple(round(c, 4) for c in v.co) for v in quad}) == 4:
                piece.faces.new(quad)
    piece.normal_update()
    m.add(piece, Vector(), Matrix.Identity(3), surface, 0, 0.0)


# ----------------------------------------------------------------------- galleria delle chiuse

SPRING, RISE, HALF, LONG = 5.2, 2.75, 6.7, 7.7


def chiuse_point(a, off=0.0):
    """Punto della volta a botte (asse x): a = 0 sul muro nord, pi sul muro sud."""
    return (SPRING + math.sin(a) * (RISE - off), -math.cos(a) * (HALF - off))


def chiuse_vault():
    """La volta a botte di pietra lungo x con arcarecci, assito in chiave e cornici d'imposta
    (origine a terra al centro della sala)."""
    m = Model(3501)
    n, cols = 24, 10
    rows = []
    for i in range(cols + 1):
        x = -LONG + 2 * LONG * i / cols
        rows.append([Vector((x, *chiuse_point(math.pi * j / n))) for j in range(n + 1)])
    shell(m, rows, "ashlar_moss")
    for deg in (24, 52, 90, 128, 156):
        y, z = chiuse_point(math.radians(deg), 0.12)
        m.box((2 * LONG, 0.2, 0.2), (0, y, z), DARK, bevel=0.035)
    r = m.random
    # Assito scuro in chiave, fra i costoloni.
    for k in range(34):
        x = -LONG + 0.23 + k * 0.45
        for deg in (78, 90, 102):
            y, z = chiuse_point(math.radians(deg), 0.04)
            tilt = Matrix.Rotation(math.radians(90 - deg) * 0.45, 3, "X")
            if r.random() > 0.08:
                m.box((0.4, 0.06, 1.34), (x, y, z), OAK if r.random() < 0.3 else DARK, tilt, bevel=0.0)
    for side, a in ((-1, 0.0), (1, math.pi)):
        for k in range(20):
            x = -LONG + 0.385 + k * 0.77
            m.box((0.74, 0.24, 0.3), (x, SPRING - 0.05, side * (HALF - 0.08)),
                  "ashlar" if k % 3 else "ashlar_moss", bevel=0.05)
            if r.random() < 0.55:
                cushion(m, (x, SPRING + 0.1, side * (HALF - 0.2)), 0.5, 0.15)
        for _ in range(16):
            drape(m, r.uniform(-7.4, 7.4), SPRING - 0.15, side * (HALF - 0.26), r.uniform(0.3, 1.3), 0.17)
    return m


def chiuse_lunette():
    """Arco cieco di conci sul muro lungo, dentro una campata (larghezza 2,9 m)."""
    m = Model(3502)
    half, spring, rise, n = 1.45, 3.7, 1.25, 11
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        at = (-math.cos(a) * half, spring + math.sin(a) * rise, 0.08)
        lean = math.atan2(half * math.cos(a) * 1.0, rise * math.sin(a) + 1e-6)
        m.box((0.47, 0.3, 0.2), at, "ashlar_moss" if i % 4 == 0 else "ashlar", roll(-lean), bevel=0.05)
    for x in (-half, half):
        m.box((0.42, 0.24, 0.26), (x, spring - 0.14, 0.09), "ashlar", bevel=0.06)
        cushion(m, (x, spring + 0.0, 0.16), 0.35)
        drape(m, x * 0.92, spring - 0.25, 0.2, m.random.uniform(0.7, 2.2), 0.17)
    return m


def chiuse_winch():
    """L'argano di una paratoia dietro il volantino (tavole 308 e 315): telaio di quercia, grande ruota
    a caviglie, ingranaggi, tamburo, catene che salgono alle carrucole. Profondo 0,34 m."""
    m = Model(3503)
    for x in (-0.95, 0.95):
        m.box((0.18, 3.5, 0.2), (x, 1.75, 0.1), DARK, bevel=0.035)
        m.box((0.3, 0.2, 0.3), (x, 0.1, 0.15), "ashlar_moss", bevel=0.05)
        for y in (0.45, 1.75, 3.2):
            rivet_band(m, x, y, 0.2, 0.22, 2)
        m.beam((x, 2.95, 0.1), (x * 0.55, 3.4, 0.1), 0.12, 0.14, OAK)
    for y in (0.55, 1.75, 3.5):
        m.box((2.3, 0.2, 0.18), (0, y, 0.09), OAK if y < 3 else DARK, bevel=0.035)
    spoked(m, (-0.22, 2.3, 0.22), 0.6, 8, OAK, knobs=True)
    spoked(m, (0.56, 1.95, 0.17), 0.25, 6, RUST, teeth=12)
    spoked(m, (0.5, 2.62, 0.17), 0.2, 5, IRON, teeth=10)
    m.cylinder(0.13, 1.7, (0, 1.15, 0.18), OAK, "x", 12)
    for k in range(9):
        m.ring(0.145, 0.028, (-0.4 + k * 0.075, 1.15, 0.18), "rope", "x", 12, 4)
    for x in (-0.72, 0.72):
        m.ring(0.16, 0.035, (x, 1.15, 0.18), IRON, "x", 12, 4)
    for x in (-0.62, 0.62):
        chain(m, (x, 1.25, 0.28), (x, 4.15, 0.16))
        pulley_block(m, (x, 4.3, 0.15), 0.2)
        chain(m, (x, 4.5, 0.12), (x * 0.45, 5.0, 0.08), 0.065, RUST)
    m.box((1.25, 0.18, 0.16), (0, 4.65, 0.08), DARK, bevel=0.035)
    # Fermo a dente e leva.
    m.beam((0.93, 1.45, 0.26), (0.55, 1.72, 0.26), 0.07, 0.05, IRON)
    m.beam((0.93, 1.45, 0.28), (1.12, 2.05, 0.28), 0.06, 0.06, RUST)
    m.cylinder(0.055, 0.14, (1.12, 2.08, 0.28), DARK, "z", 8)
    cushion(m, (-0.6, 3.63, 0.12), 0.8)
    cushion(m, (0.7, 0.66, 0.14), 0.4)
    drape(m, 1.02, 3.45, 0.24, 0.7)
    return m


def level_plate(level):
    """La targa di livello sopra l'argano: una, due o tre onde."""
    m = Model(3503 + level)
    m.box((0.8, 0.62, 0.07), (0, 0, 0.035), DARK, bevel=0.025)
    for x in (-0.42, 0.42):
        m.box((0.08, 0.7, 0.09), (x, 0, 0.045), IRON, bevel=0.012)
    for k in range(level):
        y = (k - (level - 1) / 2) * 0.17
        pts = [(-0.28 + i * 0.07, y + math.sin(i * math.pi / 2) * 0.035, 0.08) for i in range(9)]
        curve(m, pts, 0.04, 0.025, "plaster", 0.0)
    return m


def chiuse_gears():
    """Il treno di ingranaggi a parete (largo 3,4 m, profondo 0,34 m) con albero e catene."""
    m = Model(3508)
    for x in (-1.65, 1.65):
        m.box((0.2, 4.0, 0.14), (x, 2.0, 0.07), DARK, bevel=0.03)
    for y in (0.7, 2.35, 3.95):
        m.box((3.5, 0.18, 0.1), (0, y, 0.05), DARK, bevel=0.025)
    spoked(m, (-0.7, 1.55, 0.2), 0.72, 8, OAK, teeth=22)
    spoked(m, (0.55, 2.3, 0.2), 0.52, 6, RUST, teeth=17)
    spoked(m, (0.95, 1.2, 0.2), 0.34, 5, IRON, teeth=12)
    spoked(m, (-0.2, 3.2, 0.2), 0.36, 6, IRON, teeth=13)
    spoked(m, (1.05, 3.35, 0.19), 0.24, 5, RUST, teeth=9)
    m.cylinder(0.07, 3.4, (0, 3.75, 0.18), RUST, "x", 10)
    for x in (-1.3, -0.45, 0.45, 1.3):
        m.ring(0.1, 0.04, (x, 3.75, 0.18), IRON, "x", 10, 5)
    for x in (-1.42, 1.38):
        chain(m, (x, 3.65, 0.2), (x, 0.95, 0.2))
        m.box((0.3, 0.5, 0.26), (x, 0.65, 0.17), "ashlar_moss", bevel=0.09)
        m.ring(0.09, 0.025, (x, 0.96, 0.17), IRON, "z", 8, 4)
    cushion(m, (-1.0, 4.08, 0.08), 1.2)
    drape(m, -1.6, 3.9, 0.18, 1.1)
    drape(m, 1.7, 4.0, 0.18, 1.7)
    return m


def chiuse_gate():
    """La paratoia di legno sotto il ballatoio, con il volante, le catene e l'acqua che filtra (tavola 315)."""
    m = Model(3509)
    for x in (-1.02, 1.02):
        m.box((0.26, 2.75, 0.32), (x, 1.375, 0.16), DARK, bevel=0.045)
        m.box((0.42, 0.36, 0.42), (x, 0.18, 0.2), "ashlar_moss", bevel=0.08)
    m.box((2.5, 0.28, 0.34), (0, 2.68, 0.17), DARK, bevel=0.05)
    m.box((1.8, 0.5, 0.04), (0, 0.25, 0.03), "dark", bevel=0.0)
    for i in range(7):
        x = -0.78 + i * 0.26
        m.box((0.245, 1.6, 0.12), (x, 1.2, 0.12), MOSS if i % 3 == 0 else OAK, bevel=0.018)
    for y in (0.55, 1.1, 1.85):
        rivet_band(m, 0, y, 0.2, 1.8, 8)
    spoked(m, (0, 1.45, 0.34), 0.42, 6, RUST)
    for x in (-0.66, 0.66):
        chain(m, (x, 1.95, 0.23), (x, 2.5, 0.23), 0.07)
        pulley_block(m, (x, 2.42, 0.36), 0.12)
        curve(m, [(x * 0.6, 0.42, 0.19), (x * 0.62, 0.2, 0.34), (x * 0.66, 0.02, 0.4)], 0.09, 0.025, "water", 0.0)
    for k in range(5):
        m.ring(0.18 + k * 0.09, 0.012, (m.random.uniform(-0.3, 0.3), 0.012 + k * 0.002, 0.5), "plaster", "y", 12, 3)
    cushion(m, (-0.7, 2.84, 0.22), 0.8, 0.22)
    cushion(m, (0.6, 0.06, 0.3), 0.7, 0.2)
    return m


def chiuse_coping():
    """Il cordolo della vasca (11 x 10 m, origine al centro a filo del pavimento), aperto sulla rampa,
    con muschio e rampicanti che scendono nella vasca."""
    m = Model(3510)
    r = m.random
    hx, hz = 5.5, 5.0
    edges = (((-hx, -hz), (hx, -hz), (0, 1)), ((hx, -hz), (hx, hz), (-1, 0)),
             ((hx, hz), (-hx, hz), (0, -1)), ((-hx, hz), (-hx, -hz), (1, 0)))
    for a, b, inward in edges:
        a, b, inn = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])), Vector((inward[0], 0, inward[1]))
        run = (b - a).length
        along = (b - a) / run
        count = int(run / 0.72)
        for i in range(count):
            p = a + along * ((i + 0.5) * run / count)
            if p.x < -hx + 0.1 and 2.9 < p.z:
                continue                                                 # la rampa (z 15..17)
            wide, deep = run / count - 0.025, 0.5
            size = (wide, 0.24, deep) if abs(along.x) > 0.5 else (deep, 0.24, wide)
            m.box(size, p - inn * 0.17 + Vector((0, -0.095, 0)), "ashlar_moss" if i % 3 == 0 else "ashlar",
                  bevel=0.03)
            face = p + inn * 0.06
            if r.random() < 0.6:
                for _ in range(3):
                    m.box((r.uniform(0.08, 0.2), r.uniform(0.06, 0.22), r.uniform(0.05, 0.1)),
                          face + along * r.uniform(-0.3, 0.3) + Vector((0, -0.24, 0)), "turf", bevel=0.0)
            if r.random() < 0.3:
                for k in range(int(r.uniform(3, 10))):
                    s = 0.14 - k * 0.007
                    size = (s, s * 0.8, 0.02) if abs(along.x) > 0.5 else (0.02, s * 0.8, s)
                    m.box(size, face + along * (r.uniform(-0.09, 0.09)) + Vector((0, -0.34 - k * 0.14, 0)),
                          "leaf", bevel=0.0)
    return m


def chiuse_pit_iron():
    """Sul muro della vasca (origine al bordo): anello d'ormeggio, catena, staffe e linea delle piene."""
    m = Model(3511)
    for x in (-0.7, 0.7):
        m.box((0.22, 0.22, 0.04), (x, -0.55, 0.02), IRON, bevel=0.01)
        m.ring(0.15, 0.033, (x, -0.66, 0.075), RUST, "z", 12, 5)
    chain(m, (-0.7, -0.8, 0.08), (-0.7, -2.0, 0.08), 0.065, RUST)
    for k in range(5):
        y = -0.6 - k * 0.38
        m.box((0.42, 0.045, 0.045), (0.05, y, 0.1), IRON, bevel=0.008)
        for x in (-0.14, 0.24):
            m.box((0.045, 0.045, 0.1), (x, y, 0.05), IRON, bevel=0.0)
    r = m.random
    for _ in range(16):
        m.box((r.uniform(0.15, 0.4), r.uniform(0.04, 0.09), 0.035), (r.uniform(-1.2, 1.2), -1.05 + r.uniform(-0.08, 0.08), 0.015),
              "turf", bevel=0.01)
    return m


def chiuse_gauge():
    """L'asta delle piene nella vasca (origine al bordo): tacche e le targhe di BASSA e MEDIA."""
    m = Model(3512)
    m.box((0.24, 2.42, 0.06), (0, -1.19, 0.035), DARK, bevel=0.015)
    for k in range(20):
        m.box((0.16 if k % 5 == 0 else 0.09, 0.022, 0.012), (0, -2.3 + k * 0.115, 0.07), "plaster", bevel=0.0)
    for y, bars in ((-2.25, 1), (-0.1, 2)):
        m.box((0.3, 0.14, 0.02), (0, y, 0.08), "cloth_rust", bevel=0.0)
        for k in range(bars):
            m.box((0.025, 0.09, 0.012), ((k - (bars - 1) / 2) * 0.06, y, 0.095), "plaster", bevel=0.0)
    return m


def chiuse_gauge_high():
    """La stessa asta sul pilastro, fino al segno dell'acqua ALTA (2 m)."""
    m = Model(3513)
    m.box((0.22, 2.4, 0.05), (0, 1.2, 0.03), DARK, bevel=0.015)
    for k in range(20):
        m.box((0.15 if k % 5 == 0 else 0.08, 0.02, 0.012), (0, 0.1 + k * 0.115, 0.062), "plaster", bevel=0.0)
    m.box((0.32, 0.14, 0.02), (0, 2.0, 0.072), "cloth_rust", bevel=0.0)
    for k in range(3):
        m.box((0.025, 0.09, 0.012), ((k - 1) * 0.06, 2.0, 0.087), "plaster", bevel=0.0)
    for y in (0.15, 1.2, 2.3):
        rivet_band(m, 0, y, 0.055, 0.28, 2)
    return m


def chiuse_weights():
    """Il contrappeso a carrucole sul muro sud (profondo 0,4 m)."""
    m = Model(3514)
    for x in (-0.6, 0.6):
        m.box((0.16, 4.5, 0.14), (x, 2.25, 0.07), DARK, bevel=0.03)
        m.beam((x, 3.9, 0.1), (x * 0.4, 4.4, 0.1), 0.1, 0.1, OAK)
    m.box((1.6, 0.22, 0.2), (0, 4.55, 0.1), DARK, bevel=0.04)
    for x, low in ((-0.3, 1.0), (0.3, 2.1)):
        pulley_block(m, (x, 4.2, 0.22), 0.2)
        rope(m, (x - 0.18, 4.2, 0.22), (x - 0.18, low + 0.62, 0.22), 0.0, 0.045, 1)
        rope(m, (x + 0.18, 4.2, 0.22), (x + 0.2, 0.7, 0.2), 0.0, 0.045, 1)
        m.box((0.44, 0.56, 0.3), (x - 0.18, low + 0.3, 0.23), "ashlar_moss", bevel=0.1)
        rivet_band(m, x - 0.18, low + 0.3, 0.39, 0.46, 3)
        m.ring(0.09, 0.025, (x - 0.18, low + 0.66, 0.23), IRON, "z", 8, 4)
    m.cylinder(0.11, 1.1, (0, 0.7, 0.2), OAK, "x", 10)
    for k in range(7):
        m.ring(0.125, 0.026, (-0.25 + k * 0.08, 0.7, 0.2), "rope", "x", 12, 4)
    drape(m, -0.7, 4.45, 0.2, 1.4)
    return m


# ------------------------------------------------------------------------------ pozzo del kappa

WELL, OCULUS_R, DRUM_Y, DROP = 6.72, 4.62, 7.6, 1.7


def dome_y(d):
    return DRUM_Y - DROP * min((d - OCULUS_R) / (WELL - OCULUS_R), 1.0) ** 2


def kappa_dome():
    """La volta tonda che scende dal tamburo del lucernario ai quattro muri, con dodici costoloni,
    due cerchiature e l'edera (origine a terra sotto il lucernario)."""
    m = Model(3520)
    n, steps = 48, 7
    rows = []
    for i in range(n + 1):
        a = math.tau * i / n
        s, c = math.sin(a), math.cos(a)
        edge = WELL / max(abs(s), abs(c))
        dist = [OCULUS_R + (edge - OCULUS_R) * j / steps for j in range(steps + 1)]
        rows.append([Vector((s * d, dome_y(d), c * d)) for d in dist])
    shell(m, rows, "ashlar")
    r = m.random
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        out = Vector((math.sin(a), 0, math.cos(a)))
        edge = WELL / max(abs(out.x), abs(out.z))
        pts = [out * d + Vector((0, dome_y(d) - 0.08, 0))
               for d in (OCULUS_R + (edge - 0.1 - OCULUS_R) * j / 6 for j in range(7))]
        curve(m, pts, 0.36, 0.3, "ashlar_moss", 0.05)
        foot = pts[-1]
        m.box((0.55, 0.3, 0.45), (foot.x, foot.y - 0.14, foot.z), "ashlar", turn(a), bevel=0.08)
        cushion(m, (foot.x * 0.97, foot.y + 0.02, foot.z * 0.97), 0.3, 0.2)
    ring = [Vector((math.sin(math.tau * i / 24) * 5.55, dome_y(5.55) - 0.05, math.cos(math.tau * i / 24) * 5.55))
            for i in range(25)]
    curve(m, ring, 0.2, 0.18, DARK, 0.03)
    for i in range(20):
        a, d = r.uniform(0, math.tau), r.uniform(4.75, 6.1)
        drape(m, math.sin(a) * d, dome_y(d) - 0.08, math.cos(a) * d, r.uniform(0.3, 1.0 if d > 5.6 else 1.9), 0.17)
    return m


def kappa_arch():
    """La grande arcata a parete con lesene, capitelli e doppia ghiera (luce 5,4 m, profonda 0,32 m)."""
    m = Model(3521)
    half, spring, rise, n = 2.75, 3.6, 2.0, 17
    r = m.random
    for side in (-1.0, 1.0):
        for row in range(7):
            m.box((0.42 if row % 2 else 0.52, 0.49, 0.26), (side * half, 0.26 + row * 0.5, 0.12),
                  "ashlar_moss" if row < 2 else "ashlar", bevel=0.05)
        m.box((0.72, 0.26, 0.34), (side * half, spring - 0.02, 0.16), "ashlar", bevel=0.07)
        m.box((0.68, 0.22, 0.36), (side * half, 0.11, 0.17), "ashlar_moss", bevel=0.06)
        cushion(m, (side * half, spring + 0.14, 0.2), 0.6, 0.2)
        drape(m, side * (half - 0.1), spring - 0.2, 0.3, r.uniform(0.8, 2.4), 0.17)
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        lean = math.atan2(half * math.cos(a), rise * math.sin(a) + 1e-6)
        at = (-math.cos(a) * half, spring + math.sin(a) * rise, 0.13)
        m.box((math.pi * 2.45 / n * 0.95, 0.4, 0.28 if i != n // 2 else 0.36), at,
              "ashlar_moss" if r.random() < 0.3 else "ashlar", roll(-lean), bevel=0.055)
    curve(m, [(-math.cos(math.pi * i / 16) * (half - 0.3), spring + math.sin(math.pi * i / 16) * (rise - 0.28), 0.07)
              for i in range(17)], 0.17, 0.14, "ashlar_moss", 0.03)
    for _ in range(7):
        a = r.uniform(0.3, math.pi - 0.3)
        drape(m, -math.cos(a) * half, spring + math.sin(a) * rise - 0.25, 0.3, r.uniform(0.3, 1.2), 0.16)
    return m


def kappa_niche():
    """Nicchia cieca ad arco con porticina di quercia e lanterna (larga 1,5 m, profonda 0,3 m)."""
    m = Model(3522)
    half, spring = 0.55, 1.35
    m.box((2 * half, spring, 0.06), (0, spring / 2, 0.035), DARK, bevel=0.0)
    for i in range(5):
        x = -half + 0.11 + i * 0.22
        high = math.sqrt(max(half * half - x * x, 0.02))
        m.box((0.2, spring + high, 0.06), (x, (spring + high) / 2, 0.06), DARK, bevel=0.012)
    for y in (0.35, 1.15):
        rivet_band(m, 0, y, 0.1, 1.05, 5)
    m.ring(0.08, 0.02, (0.22, 0.85, 0.14), IRON, "z", 10, 4)
    for side in (-1.0, 1.0):
        for row in range(3):
            m.box((0.24 if row % 2 else 0.3, 0.43, 0.24), (side * (half + 0.13), 0.23 + row * 0.45, 0.11),
                  "ashlar", bevel=0.05)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        m.box((0.24, 0.3, 0.24), (-math.cos(a) * (half + 0.14), spring + math.sin(a) * (half + 0.14), 0.11),
              "ashlar_moss" if i % 3 == 0 else "ashlar", roll(a - math.pi / 2), bevel=0.05)
    m.box((1.6, 0.12, 0.34), (0, 0.06, 0.16), "ashlar_moss", bevel=0.035)
    lamp_at(m, 0.98, 1.85)
    drape(m, -0.75, 2.2, 0.26, 1.1)
    cushion(m, (-0.3, 2.12, 0.18), 0.6)
    return m


def kappa_ledge_face():
    """Il fronte della cengia (lungo 10,8 m, alto 3,2): cordolo, mensole, scarichi a grata, muschio."""
    m = Model(3523)
    r = m.random
    # La cengia del graybox vestita di pietra: fronte e lastricato.
    m.box((13.4, 3.2, 0.012), (-1.55, 1.6, 0.004), "ashlar_moss", bevel=0.0)
    m.box((13.4, 0.016, 2.2), (-1.55, 3.206, -1.11), "ashlar", bevel=0.0)
    for i in range(15):
        x = -5.4 + 0.36 + i * 0.72
        m.box((0.7, 0.22, 0.34), (x, 3.09, 0.06), "ashlar_moss" if i % 3 == 0 else "ashlar", bevel=0.045)
        m.box((0.7, 0.3, 0.2), (x, 0.15, 0.1), "ashlar_moss", bevel=0.0)
        if i % 3 == 1:
            m.box((0.24, 0.34, 0.24), (x, 2.82, 0.1), "ashlar", bevel=0.07)
        if r.random() < 0.7:
            drape(m, x + r.uniform(-0.2, 0.2), 2.92, 0.2, r.uniform(0.3, 1.9), 0.17)
        cushion(m, (x, 0.32, 0.12), 0.6, 0.15)
    for x in (-3.2, 2.4):
        for i in range(9):
            a = math.pi * (i + 0.5) / 9
            m.box((0.24, 0.26, 0.18), (x - math.cos(a) * 0.55, 1.0 + math.sin(a) * 0.55, 0.08), "ashlar",
                  roll(a - math.pi / 2), bevel=0.04)
        m.box((0.9, 1.1, 0.03), (x, 0.9, 0.012), "dark", bevel=0.0)
        for k in range(5):
            m.box((0.045, 1.15, 0.045), (x - 0.32 + k * 0.16, 0.9, 0.07), RUST, bevel=0.008)
        m.box((0.9, 0.05, 0.04), (x, 1.0, 0.1), IRON, bevel=0.008)
        curve(m, [(x, 0.42, 0.1), (x, 0.3, 0.24), (x, 0.02, 0.3)], 0.22, 0.03, "water", 0.0)
    return m


def kappa_curb():
    """Il secondo gradino di lastre attorno al bacino, con ciuffi d'erba (origine al centro del bacino)."""
    m = Model(3524)
    r = m.random
    for i in range(34):
        a = math.tau * i / 34
        m.box((0.64, 0.055, r.uniform(0.34, 0.46)), (math.sin(a) * 3.62, 0.025, math.cos(a) * 3.62),
              "ashlar_moss" if r.random() < 0.3 else "ashlar", turn(a), bevel=0.018)
    for _ in range(20):
        a = r.uniform(0, math.tau)
        at = Vector((math.sin(a) * r.uniform(3.35, 3.95), 0.05, math.cos(a) * r.uniform(3.35, 3.95)))
        for k in range(4):
            tip = at + Vector((r.uniform(-0.09, 0.09), r.uniform(0.07, 0.17), r.uniform(-0.09, 0.09)))
            m.beam(at, tip, 0.028, 0.012, "leaf", bevel=0.0)
    return m


def kappa_pool_life():
    """Nel bacino: ninfee, bucce di cetriolo arricciate, la ruota sommersa e i sassi (tavola 309)."""
    m = Model(3525)
    r = m.random
    for i in range(16):
        a, d = r.uniform(0, math.tau), r.uniform(1.3, 2.75)
        x, z, s = math.sin(a) * d, math.cos(a) * d, r.uniform(0.09, 0.2)
        m.cylinder(s, 0.012, (x, 0.045, z), "leaf" if i % 3 else "turf", "y", 9, bevel=0.0)
        if i % 6 == 0:
            for k in range(5):
                petal = Matrix.Rotation(math.tau * k / 5, 3, "Y")
                m.box((0.05, 0.02, 0.11), Vector((x, 0.075, z)) + petal @ Vector((0, 0, 0.05)), "plaster",
                      petal, bevel=0.008)
    for x, z, a in ((-0.9, 0.7, 0.3), (0.4, 1.4, 2.0), (1.5, -0.3, 4.1), (-1.7, -0.9, 5.0)):
        pts = [(x + math.cos(a + k * 0.55) * (0.2 - k * 0.016), 0.07, z + math.sin(a + k * 0.55) * (0.2 - k * 0.016))
               for k in range(9)]
        curve(m, pts, 0.07, 0.03, "turf", 0.008)
    # La ruota affondata, appena sopra il fondo scuro.
    for i in range(20):
        a = math.tau * (i + 0.5) / 20
        m.box((0.3, 0.02, 0.14), (-0.7 + math.sin(a) * 0.9, 0.032, -1.1 + math.cos(a) * 0.9), RUST, turn(a), bevel=0.0)
    for i in range(6):
        a = math.tau * i / 6
        m.beam((-0.7, 0.032, -1.1), (-0.7 + math.sin(a) * 0.9, 0.032, -1.1 + math.cos(a) * 0.9), 0.08, 0.02, RUST, bevel=0.0)
    m.cylinder(0.16, 0.03, (-0.7, 0.045, -1.1), IRON, "y", 10, bevel=0.0)
    for _ in range(14):
        a, d = r.uniform(0, math.tau), r.uniform(2.3, 2.8)
        m.box((r.uniform(0.15, 0.34), r.uniform(0.07, 0.15), r.uniform(0.15, 0.3)),
              (math.sin(a) * d, 0.04, math.cos(a) * d), "rock", turn(a), bevel=0.04)
    return m


def kappa_light():
    """La luce dal lucernario: il disco di cielo sopra la grata e le lame che scendono (origine sul soffitto)."""
    m = Model(3526)
    m.cylinder(2.04, 0.012, (0, -0.095, 0), "daylight", "y", 32, bevel=0.0)
    r = m.random
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        d = r.uniform(0.35, 1.35)
        top = Vector((math.sin(a) * d, -0.3, math.cos(a) * d))
        foot = top * 1.55 + Vector((-0.5, 0, 0.3))
        foot.y = -8.6
        side = Vector((1.0, 0, 0.25 + 0.1 * i)).normalized()
        wide, spread = r.uniform(0.09, 0.2), r.uniform(0.28, 0.55)
        for flip in (1.0, -1.0):
            rows = [[top - side * wide * flip, foot - side * spread * flip],
                    [top + side * wide * flip, foot + side * spread * flip]]
            shell(m, rows, "shaft")
    return m


def kappa_grate_winch():
    """L'argano della grande grata, a parete (largo 1,3 m, profondo 0,34 m)."""
    m = Model(3527)
    for x in (-0.55, 0.55):
        m.box((0.15, 2.0, 0.18), (x, 1.0, 0.09), DARK, bevel=0.03)
        m.box((0.28, 0.2, 0.3), (x, 0.1, 0.15), "ashlar_moss", bevel=0.05)
    for y in (0.6, 1.9):
        m.box((1.4, 0.18, 0.14), (0, y, 0.07), OAK, bevel=0.03)
    spoked(m, (0, 1.25, 0.2), 0.45, 6, OAK, knobs=True)
    spoked(m, (0.36, 0.72, 0.17), 0.2, 5, RUST, teeth=10)
    chain(m, (-0.3, 1.3, 0.3), (-0.3, 3.2, 0.14), 0.065, RUST)
    pulley_block(m, (-0.3, 3.38, 0.14), 0.16)
    m.box((0.5, 0.14, 0.14), (-0.3, 3.68, 0.07), DARK, bevel=0.03)
    chain(m, (-0.14, 3.4, 0.14), (0.62, 3.95, 0.1), 0.065, RUST)
    cushion(m, (0.3, 2.0, 0.12), 0.6)
    drape(m, 0.62, 1.85, 0.22, 0.8)
    return m


def kappa_offering():
    """La cesta di cetrioli per il kappa, con la stuoia."""
    m = Model(3528)
    m.box((0.9, 0.025, 0.65), (0, 0.013, 0), "thatch", bevel=0.008)
    m.cylinder(0.22, 0.24, (0, 0.14, 0), OAK, "y", 12, 1.3, 0.02)
    for y, rad in ((0.07, 0.235), (0.2, 0.275), (0.265, 0.29)):
        m.ring(rad, 0.02, (0, y, 0), "rope", "y", 16, 4)
    r = m.random
    for k in range(7):
        a = r.uniform(0, math.pi)
        at = Vector((r.uniform(-0.11, 0.11), 0.28 + k * 0.012, r.uniform(-0.11, 0.11)))
        along = Vector((math.cos(a), 0.1, math.sin(a))) * 0.14
        m.beam(at - along, at + along, 0.075, 0.075, "turf" if k % 2 else "leaf", bevel=0.028)
    for x in (0.34, 0.42):
        m.beam((x, 0.06, -0.16), (x - 0.08, 0.06, 0.12), 0.07, 0.07, "turf", bevel=0.026)
    return m


ALL = {
    "chiuse_vault": chiuse_vault, "chiuse_lunette": chiuse_lunette, "chiuse_winch": chiuse_winch,
    "chiuse_level_1": lambda: level_plate(1), "chiuse_level_2": lambda: level_plate(2),
    "chiuse_level_3": lambda: level_plate(3),
    "chiuse_gears": chiuse_gears, "chiuse_gate": chiuse_gate, "chiuse_coping": chiuse_coping,
    "chiuse_pit_iron": chiuse_pit_iron, "chiuse_gauge": chiuse_gauge, "chiuse_gauge_high": chiuse_gauge_high,
    "chiuse_weights": chiuse_weights,
    "kappa_dome": kappa_dome, "kappa_arch": kappa_arch, "kappa_niche": kappa_niche,
    "kappa_ledge_face": kappa_ledge_face, "kappa_curb": kappa_curb, "kappa_pool_life": kappa_pool_life,
    "kappa_light": kappa_light, "kappa_grate_winch": kappa_grate_winch, "kappa_offering": kappa_offering,
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
