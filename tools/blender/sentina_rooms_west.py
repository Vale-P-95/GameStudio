"""L'ala ovest della Sentina (approdo, scala bagnata, dormitorio, rampa, salita e sala grande):
architettura e arredi su misura delle stanze, dalle tavole 305, 306, 307, 314 e 324.

Uso:  python tools/blender/sentina_rooms_west.py [uscita] [nomi...]
Coordinate come in Godot, metri; il fronte guarda verso +z. I materiali sono quelli di SentinaProps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector
from sentina_castle import arch, lantern

OAK, DARK, IRON, RUST = "wood_salt", "wood_salt_scuro", "iron_worn_nero", "iron_worn_ruggine"
MOSS = "wood_salt_muschio"


def rope(m, a, b, sag=0.14, thick=0.05, parts=6):
    a, b = Vector(a), Vector(b)
    points = [a.lerp(b, k / parts) - Vector((0, sag * 4 * (k / parts) * (1 - k / parts), 0))
              for k in range(parts + 1)]
    for p, q in zip(points, points[1:]):
        m.beam(p, q + (q - p) * 0.08, thick, thick, "rope", bevel=thick * 0.3)


def path(m, points, width, depth, surface, bevel=0.03):
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        m.beam(a, b + (b - a) * 0.05, width, depth, surface, bevel=bevel)


def candle(m, x, y, z, high=0.22):
    m.cylinder(0.035, high, (x, y + high / 2, z), "plaster", "y", 8, bevel=0.008)
    m.cylinder(0.026, 0.09, (x, y + high + 0.045, z), "glow", "y", 6, 0.1, 0.0)


def mug(m, x, y, z, surface=IRON):
    m.cylinder(0.065, 0.15, (x, y + 0.075, z), surface, "y", 9, 1.1, 0.01)
    m.ring(0.045, 0.012, (x + 0.085, y + 0.075, z), surface, "z", 8, 4)


def pot(m, x, y, z, r=0.2):
    m.cylinder(r * 0.75, r * 0.6, (x, y + r * 0.3, z), IRON, "y", 12, 1.35, 0.02)
    m.cylinder(r * 1.01, r * 0.6, (x, y + r * 0.9, z), IRON, "y", 12, 0.82, 0.02)
    m.ring(r * 0.88, 0.022, (x, y + r * 1.22, z), RUST, "y", 14, 5)
    m.beam((x + 0.02, y + r, z), (x + r * 1.5, y + r * 2.1, z), 0.03, 0.03, OAK, bevel=0.006)


# ---------------------------------------------------------------- dormitorio

HALF_Z, SPRING, CROWN = 3.2, 3.0, 3.9


def vault_points(x, inset=0.0, parts=14):
    rise = CROWN - SPRING
    radius = (HALF_Z ** 2 + rise ** 2) / (2 * rise)
    top = math.asin(HALF_Z / radius)
    out = []
    for k in range(parts + 1):
        a = -top + 2 * top * k / parts
        out.append(Vector((x, CROWN - radius + (radius - inset) * math.cos(a), (radius - inset) * math.sin(a))))
    return out


def vault_rib(m, x):
    path(m, vault_points(x, 0.12), 0.24, 0.24, DARK, bevel=0.04)
    for side in (-1.0, 1.0):
        z = side * (HALF_Z - 0.09)
        m.box((0.22, SPRING - 0.1, 0.16), (x, (SPRING - 0.1) / 2, z), DARK, bevel=0.03)
        m.box((0.34, 0.2, 0.28), (x, 0.1, side * (HALF_Z - 0.14)), "ashlar_moss", bevel=0.05)
        m.box((0.36, 0.14, 0.4), (x, SPRING - 0.1, side * (HALF_Z - 0.2)), OAK, bevel=0.035)
        curve = [(x, SPRING - 0.85, z), (x, SPRING - 0.5, side * (HALF_Z - 0.24)),
                 (x, SPRING - 0.25, side * (HALF_Z - 0.55))]
        path(m, curve, 0.14, 0.15, OAK)
        for y in (SPRING - 1.0, 1.3):
            m.box((0.26, 0.08, 0.2), (x, y, z), IRON, bevel=0.012)


def vault(end=False):
    """Una campata di 3 m della volta a botte: conci, costolone di rovere, travetti e mensola."""
    m = Model(3401 + int(end))
    vault_rib(m, -1.5)
    if end:
        vault_rib(m, 1.5)
    arc = vault_points(0.0, -0.04, 10)
    for i, (a, b) in enumerate(zip(arc, arc[1:])):
        cuts = [-1.5] + [-1.5 + 0.75 * k + (0.375 if i % 2 else 0.75) for k in range(4)] + [1.5]
        for left, right in zip(cuts, cuts[1:]):
            if 0.1 < right - left and right <= 1.5:
                off = Vector(((left + right) / 2, 0, 0))
                m.beam(a + off, b + off, right - left - 0.025, 0.08, "ashlar_moss", bevel=0.018)
    parts = vault_points(0.0, 0.06, 6)
    for p in parts[1:-1]:
        m.box((3.0, 0.13, 0.13), (0, p.y, p.z), OAK, bevel=0.025)
    for side in (-1.0, 1.0):
        m.box((3.0, 0.09, 0.42), (0, SPRING - 0.02, side * (HALF_Z - 0.2)), DARK, bevel=0.02)
        for x in (-0.85, 0.15, 0.95):
            high = m.random.uniform(0.18, 0.3)
            m.cylinder(0.1, high, (x, SPRING + 0.02 + high / 2, side * (HALF_Z - 0.2)),
                       m.random.choice((OAK, "plaster", RUST)), "y", 9, 0.7, 0.02)
    return m


def hang_lantern():
    """Lanterna appesa alla catena; l'origine è il gancio in alto."""
    m = Model(3403)
    for k in range(5):
        m.ring(0.055, 0.014, (0, -0.06 - k * 0.09, 0), IRON, "z" if k % 2 else "x", 8, 4)
    lantern(m, (0, -0.37, -0.45))
    m.cylinder(0.2, 0.1, (0, -0.39, 0), IRON, "y", 8, 0.3, 0.01)
    return m


def fire_bowl():
    """Il fuoco dei turni: la coppa di ferro sul suo cordolo di pietra."""
    m = Model(3404)
    for i in range(11):
        a = math.tau * i / 11
        m.box((0.36, 0.2, 0.3), (math.sin(a) * 0.62, 0.1, math.cos(a) * 0.62),
              "ashlar_moss" if i % 3 == 0 else "ashlar", Matrix.Rotation(a, 3, "Y"), bevel=0.06)
    m.cylinder(0.42, 0.26, (0, 0.33, 0), "ashlar", "y", 12, bevel=0.05)
    m.cylinder(0.32, 0.22, (0, 0.57, 0), IRON, "y", 14, 1.9, 0.03)
    m.ring(0.62, 0.04, (0, 0.69, 0), RUST, "y", 20, 6)
    for k in range(7):
        a = math.tau * k / 7
        m.beam((math.sin(a) * 0.45, 0.66, math.cos(a) * 0.45), (-math.sin(a) * 0.12, 0.84, -math.cos(a) * 0.12),
               0.09, 0.09, DARK, bevel=0.03)
    for k in range(12):
        x, z = m.random.uniform(-0.25, 0.25), m.random.uniform(-0.25, 0.25)
        high = m.random.uniform(0.2, 0.55) * (1.0 - math.hypot(x, z))
        m.cylinder(0.08, 0.05 + high * 0.08, (x, 0.75, z), "glow", "y", 6, 0.7, 0.0)  # le braci: la fiamma è HearthFire
    return m


def stool():
    m = Model(3405)
    m.cylinder(0.25, 0.09, (0, 0.5, 0), OAK, "y", 12, bevel=0.025)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((math.sin(a) * 0.24, 0.0, math.cos(a) * 0.24), (math.sin(a) * 0.13, 0.47, math.cos(a) * 0.13),
               0.08, 0.08, DARK, bevel=0.02)
    return m


def book_stand():
    """Il registro dei turni aperto sul suo tavolino, con la candela."""
    m = Model(3406)
    m.box((0.8, 0.09, 0.55), (0, 0.62, 0), OAK, bevel=0.025)
    for x in (-0.3, 0.3):
        for z in (-0.18, 0.18):
            m.beam((x * 1.15, 0, z * 1.15), (x, 0.6, z), 0.08, 0.08, DARK, bevel=0.015)
    for side in (-1.0, 1.0):
        basis = Matrix.Rotation(-side * 0.12, 3, "Z")
        m.box((0.27, 0.05, 0.38), (side * 0.14 - 0.08, 0.7, 0), "plaster", basis, bevel=0.012)
        for k in range(5):
            m.box((0.19, 0.008, 0.02), (side * 0.14 - 0.08, 0.732, -0.13 + k * 0.065), DARK, basis, bevel=0.0)
    m.box((0.6, 0.02, 0.43), (-0.08, 0.675, 0), "cloth_rust", bevel=0.008)
    candle(m, 0.3, 0.665, -0.12)
    return m


def long_table():
    """La tavolata dei turni: paiolo, scodelle, boccali, pane e tovagliolo, con le due panche."""
    m = Model(3407)
    for i in range(4):
        m.box((3.6, 0.1, 0.23), (0, 0.84, -0.36 + i * 0.24), OAK if i % 2 else DARK, bevel=0.022)
    for x in (-1.45, 0.0, 1.45):
        for side in (-1.0, 1.0):
            m.beam((x, 0.0, side * 0.45), (x, 0.8, side * 0.18), 0.14, 0.11, DARK)
        m.box((0.15, 0.11, 0.85), (x, 0.74, 0), OAK)
    m.box((3.1, 0.12, 0.09), (0, 0.35, 0), OAK)
    for z in (-0.74, 0.74):
        m.box((3.3, 0.09, 0.32), (0, 0.48, z), OAK, bevel=0.025)
        for x in (-1.35, 0.0, 1.35):
            m.box((0.12, 0.44, 0.27), (x, 0.22, z), DARK, bevel=0.02)
    pot(m, -0.95, 0.89, 0.02, 0.23)
    for x, z in ((-0.35, 0.24), (0.05, -0.2), (0.6, 0.18), (1.15, -0.18), (1.45, 0.16), (-1.5, -0.2)):
        m.cylinder(0.085, 0.08, (x, 0.93, z), "plaster", "y", 12, 1.5, 0.01)
        m.ring(0.12, 0.014, (x, 0.97, z), RUST, "y", 12, 4)
        m.box((0.03, 0.02, 0.22), (x + 0.18, 0.9, z), DARK, bevel=0.004)
    for x, z in ((-0.15, -0.26), (0.35, -0.05), (0.85, -0.27), (-0.55, -0.24), (1.6, -0.1)):
        mug(m, x, 0.89, z, IRON if x < 0.5 else OAK)
    for x, z, a in ((0.3, 0.27, 0.3), (0.92, 0.24, -0.5)):
        m.box((0.3, 0.14, 0.17), (x, 0.96, z), "thatch", Matrix.Rotation(a, 3, "Y"), bevel=0.065)
    m.box((0.45, 0.018, 0.34), (-0.6, 0.9, 0.27), "plaster", Matrix.Rotation(0.3, 3, "Y"), bevel=0.006)
    m.box((0.3, 0.3, 0.016), (-0.6, 0.77, 0.485), "plaster", bevel=0.005)
    return m


def boots():
    """Tre paia di stivali messi ad asciugare, uno caduto."""
    m = Model(3408)
    for i, (x, z, a) in enumerate(((-0.45, 0.0, 0.2), (-0.23, 0.02, 0.05), (0.08, 0.1, -0.35), (0.28, 0.04, -0.2),
                                   (0.55, -0.02, 0.4))):
        basis = Matrix.Rotation(a, 3, "Y")
        leather = DARK if i < 2 else OAK
        m.box((0.14, 0.3, 0.16), (x, 0.24, z), leather, basis, bevel=0.05)
        m.box((0.17, 0.07, 0.19), (x, 0.39, z), "cloth_rust" if i > 3 else leather, basis, bevel=0.025)
        m.box((0.16, 0.13, 0.29), Vector((x, 0.09, z)) + basis @ Vector((0, 0, 0.07)), leather, basis, bevel=0.055)
        m.box((0.175, 0.035, 0.31), Vector((x, 0.018, z)) + basis @ Vector((0, 0, 0.07)), IRON, basis, bevel=0.012)
    m.box((0.15, 0.15, 0.34), (0.5, 0.08, 0.34), DARK, Matrix.Rotation(1.2, 3, "Y"), bevel=0.06)
    return m


def chest():
    m = Model(3409)
    m.box((0.95, 0.38, 0.5), (0, 0.22, 0), DARK, bevel=0.035)
    m.cylinder(0.25, 0.95, (0, 0.41, 0), OAK, "x", 12, bevel=0.025)
    for x in (-0.33, 0.33):
        m.box((0.09, 0.42, 0.53), (x, 0.23, 0), IRON, bevel=0.012)
        m.ring(0.255, 0.022, (x, 0.41, 0), IRON, "x", 14, 4)
    m.box((0.12, 0.15, 0.06), (0, 0.37, 0.26), RUST, bevel=0.012)
    return m


def peg_cloak():
    """Un piolo con il mantello bagnato e la sacca."""
    m = Model(3410)
    m.box((0.95, 0.13, 0.08), (0, 1.85, 0.05), OAK, bevel=0.025)
    for x in (-0.22, 0.25):
        m.cylinder(0.035, 0.18, (x, 1.84, 0.14), DARK, "z", 8)
    m.box((0.2, 0.2, 0.16), (-0.22, 1.76, 0.17), "cloth_sage", bevel=0.08)
    for row in range(8):
        wide = 0.24 + row * 0.042
        for fold in (-1.0, 0.0, 1.0):
            m.box((wide * 0.4, 0.19, 0.075), (-0.22 + fold * wide * 0.33, 1.66 - row * 0.165,
                  0.13 + 0.04 * (fold == 0)), "cloth_sage", bevel=0.03, jitter=0.09)
    m.box((0.3, 0.34, 0.16), (0.25, 1.4, 0.14), "cloth_rust", bevel=0.075)
    m.box((0.31, 0.1, 0.18), (0.25, 1.56, 0.14), DARK, bevel=0.03)
    rope(m, (0.14, 1.56, 0.16), (0.25, 1.84, 0.14), 0.0, 0.025, 2)
    rope(m, (0.36, 1.56, 0.16), (0.25, 1.84, 0.14), 0.0, 0.025, 2)
    return m


def arched_pane(m, width, spring, pane, ring=0.3, depth=0.22):
    """Il vano ad arco: ghiera di conci e fondo del colore dato."""
    arch(m, (0, 0, 0.0), width, spring, depth, 0.0, ring)
    half = width / 2
    strips = 7
    for i in range(strips):
        x = -half + (i + 0.5) * width / strips
        high = spring + math.sqrt(max(half * half - x * x, 0.0))
        m.box((width / strips + 0.01, high, 0.03), (x, high / 2, 0.0), pane, bevel=0.0)
    m.box((width + ring * 2 + 0.1, 0.13, depth + 0.16), (0, -0.06, 0.04), "ashlar", bevel=0.04)


def niche():
    """La feritoia ad arco del dormitorio, con le erbe appese."""
    m = Model(3411)
    arched_pane(m, 0.75, 0.55, "rock", 0.24)
    for x in (-0.12, 0.12):
        m.box((0.035, 0.9, 0.035), (x, 0.45, 0.05), IRON, bevel=0.0)
    m.box((0.75, 0.035, 0.035), (0, 0.45, 0.06), IRON, bevel=0.0)
    rope(m, (-0.36, 0.75, 0.14), (0.36, 0.75, 0.14), 0.05, 0.02)
    for x in (-0.22, 0.02, 0.24):
        for k in range(4):
            m.box((0.03, 0.24, 0.02), (x + (k - 1.5) * 0.028, 0.6, 0.15), "turf",
                  Matrix.Rotation((k - 1.5) * 0.2, 3, "Z"), bevel=0.006)
    return m


def rug():
    """Passatoia a righe, piatta."""
    m = Model(3412)
    looks = ("cloth_sage", "cloth_rust", "cloth_sage", "cloth_sage", "cloth_rust", "cloth_sage")
    for i, look in enumerate(looks):
        m.box((2.6, 0.016, 0.21), (0, 0.008, -0.525 + i * 0.21), look, bevel=0.005)
    for side in (-1.0, 1.0):
        for k in range(14):
            m.box((0.14, 0.012, 0.035), (side * 1.36, 0.006, -0.6 + k * 0.092), "rope", bevel=0.0)
    return m


# ---------------------------------------------------------------- scala, rampa, salita

def ivy():
    """Tralci d'edera che ricadono dall'alto del muro; l'origine è in cima, sul muro."""
    m = Model(3420)
    r = m.random
    for s in range(9):
        x = -0.85 + s * 0.21 + r.uniform(-0.05, 0.05)
        length = r.uniform(0.5, 1.8)
        y, z = 0.0, 0.05
        while y > -length:
            step = 0.16
            m.beam((x, y, z), (x + r.uniform(-0.03, 0.03), y - step, z), 0.02, 0.02, MOSS, bevel=0.0)
            for side in (-1.0, 1.0):
                if r.random() < 0.75:
                    m.box((0.11, 0.09, 0.025), (x + side * 0.07, y - r.random() * step, z + 0.02),
                          "leaf" if r.random() < 0.7 else "turf",
                          Matrix.Rotation(side * 0.6 + r.uniform(-0.3, 0.3), 3, "Z"), bevel=0.022)
            y -= step
    for k in range(9):
        m.box((r.uniform(0.2, 0.36), 0.11, 0.14), (-0.85 + k * 0.21, r.uniform(-0.05, 0.03), 0.06), "turf", bevel=0.05)
    return m


BANDS = (("wood_salt_muschio", 0.0, 0.16), ("cloth_rust", 0.55, 0.3), ("rock", 1.3, 0.34),
         ("cloth_sage", 1.95, 0.14), ("wood_salt_muschio", 2.7, 0.12), ("rock", 3.35, 0.18))


def tide_wall(seed, length, floor, levels, top, direction=1.0):
    """Le righe delle piene e le tacche dei turni su un muro lungo `length`.

    `floor(x)` è la quota del pavimento sotto il punto x del muro (già nello spazio del modello).
    """
    m = Model(seed)
    r = m.random
    half = length / 2
    step = 0.5
    for base in levels:
        for look, dy, high in BANDS:
            y = base + dy
            if y > top:
                continue
            x = -half
            while x < half - 0.01:
                wide = min(step, half - x)
                if y - high / 2 > floor(x + wide / 2) + 0.05 and r.random() < 0.96:
                    m.box((wide + 0.01, high * r.uniform(0.75, 1.1), 0.008),
                          (x + wide / 2, y + r.uniform(-0.025, 0.025), 0.004), look, bevel=0.0)
                x += wide
    y = min(floor(-half), floor(half)) + 0.5
    row = 0
    while y < top:
        x = -half + 0.12 + (0.2 if row % 2 else 0.0)
        while x < half - 0.35:
            if y - 0.15 > floor(x + 0.09) + 0.3 and y - floor(x) < 4.6 and r.random() < 0.72:
                for k in range(4 if r.random() < 0.85 else r.randint(1, 3)):
                    m.box((0.019, r.uniform(0.15, 0.18), 0.012), (x + k * 0.05, y + r.uniform(-0.01, 0.01), 0.016),
                          "plaster", Matrix.Rotation(r.uniform(-0.09, 0.09), 3, "Z"), bevel=0.0)
                if r.random() < 0.7:
                    m.beam((x - 0.028, y - 0.05, 0.027), (x + 0.18, y + 0.05, 0.027), 0.016, 0.01, "plaster", bevel=0.0)
            x += 0.36
        y += 0.36
        row += 1
    # Qualche concio sporgente con il muschio, a rompere il piano.
    for _ in range(int(length * 1.6)):
        x = r.uniform(-half + 0.3, half - 0.3)
        y = floor(x) + r.uniform(0.0, 4.2)
        m.box((r.uniform(0.25, 0.55), r.uniform(0.09, 0.16), 0.07), (x, y, 0.03),
              "turf" if r.random() < 0.25 else "ashlar_moss", bevel=0.03)
    return m


def scala_floor(x):
    return 4.2 - 0.3 * x


def scala_tally_north():
    return tide_wall(3421, 12.0, scala_floor, (2.9, 6.9), 10.4)


def scala_tally_south():
    return tide_wall(3422, 12.0, lambda x: scala_floor(-x), (2.9, 6.9), 10.4)


def rampa_tide_north():
    return tide_wall(3423, 8.0, lambda x: 1.2 - 0.3 * x, (0.5, 4.4), 5.6)


def rampa_tide_south():
    return tide_wall(3424, 8.0, lambda x: 1.2 + 0.3 * x, (0.5, 4.4), 5.6)


def rail(m, points, sag=0.16):
    """Paletti di rovere cerchiati e corda molle da un capo all'altro (tavola 306)."""
    for p in points:
        x, y, z = p
        m.cylinder(0.085, 1.1, (x, y + 0.45, z), DARK, "y", 9, 0.85, 0.02)
        m.cylinder(0.1, 0.1, (x, y + 1.04, z), OAK, "y", 9, 0.6, 0.02)
        m.cylinder(0.098, 0.09, (x, y + 0.16, z), IRON, "y", 9, bevel=0.01)
        for k in range(3):
            m.ring(0.092, 0.022, (x, y + 0.82 + k * 0.042, z), "rope", "y", 10, 4)
    for a, b in zip(points, points[1:]):
        rope(m, (a[0], a[1] + 0.87, a[2]), (b[0], b[1] + 0.87, b[2]), sag)


def rail_scala():
    m = Model(3425)
    for z in (-1.58, 1.58):
        rail(m, [(x, scala_floor(x), z) for x in (-5.6, -3.4, -1.2, 1.0, 3.2, 5.5)])
    return m


def rail_rampa():
    m = Model(3426)
    for z in (-1.58, 1.58):
        rail(m, [(x, 1.2 - 0.3 * x, z) for x in (-3.6, -1.2, 1.2, 3.6)])
    return m


def rail_salita():
    """Lungo z: il pavimento sale verso -z, da 2,4 (z=+6) a 8 (z=-6)."""
    m = Model(3427)
    for x in (-1.58, 1.58):
        rail(m, [(x, 5.2 - z * 5.6 / 12.0, z) for z in (5.6, 3.4, 1.2, -1.0, -3.2, -5.4)], 0.1)
    return m


def timber_frame():
    """Il portale di travi a metà rampa: montanti, saette curve e catena alta."""
    m = Model(3428)
    for side in (-1.0, 1.0):
        x = side * 1.61
        m.box((0.2, 6.3, 0.3), (x, 3.15, 0), DARK, bevel=0.04)
        curve = [(x, 4.3, 0), (side * 1.42, 5.0, 0), (side * 1.0, 5.55, 0), (side * 0.3, 5.85, 0)]
        path(m, curve, 0.2, 0.22, DARK, bevel=0.035)
        for y in (3.3, 4.6):
            m.box((0.26, 0.1, 0.36), (x, y, 0), IRON, bevel=0.015)
    m.box((3.4, 0.3, 0.34), (0, 6.02, 0), OAK, bevel=0.05)
    for x in (-1.1, -0.37, 0.37, 1.1):
        m.cylinder(0.05, 0.05, (x, 6.02, 0.19), IRON, "z", 8, bevel=0.008)
    return m


def flume():
    """La gora di legno che corre alta sul muro, su mensole, con l'acqua dentro; l'origine sul muro."""
    m = Model(3429)
    m.box((3.0, 0.09, 0.42), (0, 0.0, 0.25), DARK, bevel=0.015)
    for z in (0.07, 0.44):
        m.box((3.0, 0.3, 0.08), (0, 0.13, z), MOSS, bevel=0.02)
    m.box((2.98, 0.02, 0.29), (0, 0.19, 0.255), "water", bevel=0.0)
    for x in (-1.0, 1.0):
        m.box((0.14, 0.7, 0.09), (x, -0.36, 0.05), OAK, bevel=0.02)
        m.beam((x, -0.66, 0.08), (x, -0.06, 0.44), 0.1, 0.1, OAK)
        for z in (0.06, 0.45):
            m.box((0.08, 0.36, 0.11), (x, 0.13, z), IRON, bevel=0.012)
    return m


def stair_arch():
    """L'arco della salita al camino: piedritti, ghiera di conci ribassata e centina di rovere."""
    m = Model(3430)
    for side in (-1.0, 1.0):
        for row in range(9):
            wide = 0.3 if row % 2 else 0.22
            m.box((wide, 0.5, 0.42), (side * (1.71 - wide / 2), -0.75 + row * 0.52, 0),
                  "ashlar_moss" if row < 3 else "ashlar", bevel=0.05, jitter=0.02)
        m.box((0.34, 0.16, 0.5), (side * 1.55, 3.62, 0), OAK, bevel=0.04)
    count = 11
    pts = []
    for i in range(count + 1):
        a = math.pi * i / count
        pts.append(Vector((-math.cos(a) * 1.6, 3.7 + math.sin(a) * 1.05, 0)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m.beam(a, b, 0.46 if i == count // 2 else 0.36, 0.42, "ashlar", bevel=0.05)
    path(m, [p + Vector((0, -0.22, 0)) for p in pts[1:-1]], 0.13, 0.2, DARK, bevel=0.025)
    return m


def candle_niche():
    m = Model(3431)
    m.box((0.5, 0.09, 0.24), (0, 0.0, 0.11), "ashlar", bevel=0.03)
    m.beam((0, -0.3, 0.02), (0, -0.04, 0.18), 0.16, 0.12, "ashlar", bevel=0.03)
    candle(m, -0.12, 0.045, 0.12, 0.26)
    candle(m, 0.04, 0.045, 0.1, 0.17)
    candle(m, 0.15, 0.045, 0.15, 0.1)
    for x in (-0.14, 0.02, 0.17):
        m.box((0.05, m.random.uniform(0.08, 0.2), 0.02), (x, -0.08, 0.235), "plaster", bevel=0.012)
    return m


def wall_chain():
    """Catena appesa con il gancio; l'origine è in alto."""
    m = Model(3432)
    m.box((0.2, 0.2, 0.06), (0, 0, 0.03), IRON, bevel=0.015)
    for k in range(16):
        m.ring(0.085, 0.024, (0, -0.08 - k * 0.135, 0.13), IRON, "z" if k % 2 else "x", 9, 4)
    path(m, [(0, -2.22, 0.13), (0, -2.45, 0.13), (0.12, -2.52, 0.13), (0.18, -2.4, 0.13)], 0.045, 0.045, RUST, 0.012)
    return m


# ---------------------------------------------------------------- sala grande

HALL_HALF, EAVE, RIDGE = 5.7, 4.4, 7.35


def roof_y(x):
    return RIDGE - (RIDGE - EAVE) * abs(x) / HALL_HALF


def gable_truss():
    """La capriata ripida della sala grande: montanti, centine curve, puntoni, catena alta e monaco."""
    m = Model(3440)
    for side in (-1.0, 1.0):
        x = side * (HALL_HALF - 0.14)
        m.box((0.28, EAVE, 0.3), (x, EAVE / 2, 0), DARK, bevel=0.045)
        m.box((0.46, 0.4, 0.5), (side * (HALL_HALF - 0.2), 0.2, 0), "ashlar_moss", bevel=0.08)
        m.beam((side * HALL_HALF, EAVE - 0.05, 0), (0, RIDGE - 0.1, 0), 0.3, 0.26, DARK, bevel=0.04)
        curve = [(x, 3.0, 0), (side * 5.2, 4.1, 0), (side * 4.3, 5.05, 0), (side * 3.0, 5.6, 0), (side * 1.4, 5.85, 0)]
        path(m, curve, 0.24, 0.22, OAK, bevel=0.04)
        m.beam((side * 4.3, 5.05, 0), (side * 3.75, roof_y(3.75) - 0.15, 0), 0.14, 0.16, DARK)
        m.beam((side * 0.1, 6.0, 0), (side * 1.35, roof_y(1.35) - 0.15, 0), 0.14, 0.16, DARK)
        for y in (1.2, 3.0):
            m.box((0.34, 0.1, 0.36), (x, y, 0), IRON, bevel=0.015)
    m.box((4.4, 0.28, 0.24), (0, 5.95, 0), DARK, bevel=0.045)
    m.box((0.26, 1.4, 0.24), (0, 6.55, 0), OAK, bevel=0.045)
    for x in (-1.6, 0.0, 1.6):
        m.cylinder(0.06, 0.05, (x, 5.95, 0.14), IRON, "z", 8, bevel=0.01)
    return m


def hall_roof():
    """La copertura vista da sotto: corsi di paglia, travetti e arcarecci per 9,4 m."""
    m = Model(3441)
    for side in (-1.0, 1.0):
        courses = 6
        for k in range(courses):
            a, b = HALL_HALF * (1 - k / courses), HALL_HALF * (1 - (k + 1.12) / courses)
            lift = 0.14 + 0.025 * (k % 2)
            m.beam((side * a, roof_y(a) + lift, 0), (side * max(b, 0.0), roof_y(max(b, 0.0)) + lift, 0),
                   9.4, 0.09, "thatch", bevel=0.04)
        for x in (1.9, 3.8, 5.55):
            m.box((0.18, 0.2, 9.4), (side * x, roof_y(x), 0), DARK, bevel=0.035)
        for i in range(9):
            z = -4.4 + i * 1.1
            m.beam((side * HALL_HALF, roof_y(HALL_HALF) + 0.08, z), (side * 0.05, roof_y(0.05) + 0.08, z),
                   0.1, 0.1, OAK, bevel=0.015)
    m.box((0.24, 0.26, 9.4), (0, RIDGE, 0), DARK, bevel=0.045)
    for z in (-3.0, 0.4, 3.2):
        x = m.random.uniform(2.0, 4.0) * m.random.choice((-1.0, 1.0))
        for k in range(7):
            m.box((0.05, 0.4, 0.04), (x + (k - 3) * 0.04, roof_y(x) - 0.4, z), "turf",
                  Matrix.Rotation((k - 3) * 0.14, 3, "Z"), bevel=0.012)
        rope(m, (x, roof_y(x), z), (x, roof_y(x) - 0.24, z), 0.0, 0.025, 1)
    return m


def window():
    """La bifora piombata: vano ad arco, vetro violaceo, rombi di piombo e candela sul davanzale."""
    m = Model(3442)
    arched_pane(m, 1.3, 1.3, "rock", 0.34, 0.3)
    half, spring = 0.65, 1.3

    def top(x):
        return spring + math.sqrt(max(half * half - x * x, 0.0))

    for slope in (1.6, -1.6):
        for k in range(-9, 14):
            start = k * 0.27
            pts = []
            for i in range(27):
                x = -half + i * 0.05
                y = start + slope * x
                if 0.02 < y < top(x) - 0.02:
                    pts.append((x, y, 0.035))
            if len(pts) > 1:
                m.beam(pts[0], pts[-1], 0.026, 0.02, IRON, bevel=0.0)
    m.box((0.08, 1.9, 0.08), (0, 0.95, 0.06), IRON, bevel=0.015)
    for y in (0.02, 1.3):
        m.box((1.3, 0.06, 0.07), (0, y, 0.06), IRON, bevel=0.012)
    candle(m, 0.45, 0.0, 0.2, 0.2)
    candle(m, 0.57, 0.0, 0.18, 0.12)
    return m


def gallery():
    """Il ballatoio di quercia sopra il trono; l'origine a terra contro il muro, fronte +z."""
    m = Model(3443)
    length, deep, high = 9.3, 1.45, 3.35
    boards = int(length / 0.3)
    for i in range(boards):
        x = -length / 2 + (i + 0.5) * length / boards
        m.box((length / boards - 0.02, 0.08, deep), (x, high, deep / 2), OAK if i % 3 else DARK, bevel=0.012)
    m.box((length, 0.26, 0.18), (0, high - 0.1, deep - 0.05), DARK, bevel=0.04)
    for x in (-4.5, -2.2, 2.2, 4.5):
        m.box((0.24, high, 0.14), (x, high / 2, 0.07), DARK, bevel=0.035)
        path(m, [(x, high - 1.25, 0.14), (x, high - 0.7, 0.3), (x, high - 0.35, 0.7), (x, high - 0.18, deep - 0.1)],
             0.18, 0.18, OAK, bevel=0.035)
    for x in (-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.5):
        m.box((0.16, 1.05, 0.16), (x, high + 0.52, deep - 0.06), DARK, bevel=0.03)
        m.cylinder(0.1, 0.14, (x, high + 1.1, deep - 0.06), OAK, "y", 8, 0.45, 0.02)
    for i in range(36):
        x = -4.4 + i * 0.25
        m.box((0.07, 0.8, 0.05), (x, high + 0.44, deep - 0.06), OAK, bevel=0.012)
    m.box((length, 0.12, 0.14), (0, high + 0.9, deep - 0.06), OAK, bevel=0.035)
    for x in (-3.7, -2.9, 3.4):
        m.box((0.7, 0.4, 0.45), (x, high + 0.24, 0.35), DARK, bevel=0.05)
        m.box((0.75, 0.1, 0.5), (x, high + 0.46, 0.35), IRON, bevel=0.03)
    for x, z in ((-1.9, 0.3), (2.6, 0.35), (4.1, 0.4)):
        m.cylinder(0.22, 0.55, (x, high + 0.31, z), OAK, "y", 10, 0.85, 0.02)
        m.ring(0.225, 0.018, (x, high + 0.43, z), IRON, "y", 12, 4)
    for x in (-3.0, 0.0, 3.0):
        candle(m, x, high + 0.96, deep - 0.06, 0.16)
    return m


def throne():
    """Il seggio del casato sulla sua pedana a due gradini, con il tappeto e il serpente."""
    m = Model(3444)
    for k, (deep, wide, y) in enumerate(((2.2, 4.2, 0.045), (1.8, 3.4, 0.125))):
        for i in range(int(wide / 0.55)):
            step = wide / int(wide / 0.55)
            m.box((step - 0.015, 0.09, deep), (-wide / 2 + (i + 0.5) * step, y, deep / 2), "ashlar", bevel=0.025)
    for i, look in enumerate(("cloth_sage", "cloth_rust", "cloth_rust", "cloth_sage")):
        m.box((0.34, 0.015, 1.9), (-0.51 + i * 0.34, 0.177, 1.0), look, bevel=0.004)
    z, base = 0.62, 0.185
    for x in (-0.46, 0.46):
        m.box((0.15, 1.05, 0.15), (x, base + 0.52, z + 0.32), DARK, bevel=0.035)
        m.box((0.17, 2.45, 0.17), (x, base + 1.22, z - 0.32), DARK, bevel=0.04)
        m.cylinder(0.12, 0.26, (x, base + 2.56, z - 0.32), OAK, "y", 8, 0.05, 0.02)
        m.box((0.16, 0.11, 0.82), (x, base + 1.02, z), OAK, bevel=0.035)
        m.cylinder(0.09, 0.12, (x, base + 1.08, z + 0.4), RUST, "y", 10, 0.7, 0.02)
    m.box((0.92, 0.14, 0.78), (0, base + 0.58, z), DARK, bevel=0.03)
    m.box((0.76, 0.12, 0.66), (0, base + 0.7, z + 0.03), "cloth_rust", bevel=0.055)
    m.box((0.82, 1.45, 0.09), (0, base + 1.4, z - 0.33), OAK, bevel=0.02)
    m.box((0.5, 1.0, 0.04), (0, base + 1.35, z - 0.27), "cloth_sage", bevel=0.015)
    for side in (-1.0, 1.0):
        m.beam((side * 0.44, base + 2.05, z - 0.32), (0, base + 2.62, z - 0.32), 0.16, 0.12, DARK, bevel=0.035)
    m.ring(0.17, 0.035, (0, base + 2.2, z - 0.27), RUST, "z", 16, 5)
    pts = [(math.sin(k / 12 * math.tau) * 0.11, base + 1.75 - k / 12 * 0.75, z - 0.235) for k in range(13)]
    path(m, pts, 0.055, 0.035, "thatch", 0.012)
    m.box((0.6, 0.11, 0.3), (0, base + 0.06, z + 0.62), OAK, bevel=0.03)
    return m


def carpet():
    """Il grande tappeto sotto la tavola: bordo ruggine, campo salvia e rombi."""
    m = Model(3445)
    m.box((5.4, 0.012, 3.2), (0, 0.006, 0), "cloth_rust", bevel=0.004)
    m.box((4.8, 0.012, 2.65), (0, 0.011, 0), "rope", bevel=0.003)
    m.box((4.6, 0.012, 2.45), (0, 0.016, 0), "cloth_sage", bevel=0.003)
    for x in (-1.6, 0.0, 1.6):
        m.box((0.8, 0.01, 0.8), (x, 0.024, 0), "cloth_rust", Matrix.Rotation(math.pi / 4, 3, "Y"), bevel=0.003)
        m.box((0.36, 0.01, 0.36), (x, 0.031, 0), "rope", Matrix.Rotation(math.pi / 4, 3, "Y"), bevel=0.002)
    for side in (-1.0, 1.0):
        for k in range(30):
            m.box((0.17, 0.01, 0.04), (side * 2.77, 0.005, -1.55 + k * 0.107), "rope", bevel=0.0)
    return m


def table_setting():
    """Il candelabro, le brocche e i boccali sulla tavola della sala; l'origine è il piano."""
    m = Model(3446)
    m.box((3.9, 0.012, 0.5), (0, 0.006, 0), "cloth_rust", bevel=0.004)
    m.cylinder(0.17, 0.05, (0, 0.04, 0), RUST, "y", 12, 0.7)
    m.cylinder(0.035, 0.34, (0, 0.22, 0), RUST, "y", 8, bevel=0.008)
    candle(m, 0, 0.38, 0, 0.24)
    for side in (-1.0, 1.0):
        path(m, [(0, 0.22, 0), (side * 0.18, 0.2, 0), (side * 0.27, 0.32, 0)], 0.035, 0.035, RUST, 0.008)
        m.cylinder(0.055, 0.035, (side * 0.27, 0.33, 0), RUST, "y", 10)
        candle(m, side * 0.27, 0.34, 0, 0.17)
    for x, z in ((-0.85, 0.12), (1.2, -0.15)):
        m.cylinder(0.1, 0.2, (x, 0.11, z), IRON, "y", 12, 1.25, 0.02)
        m.cylinder(0.125, 0.14, (x, 0.28, z), IRON, "y", 12, 0.55, 0.02)
        m.ring(0.09, 0.018, (x + 0.15, 0.22, z), IRON, "z", 10, 5)
    for x, z in ((-1.55, -0.2), (-0.5, -0.25), (0.6, 0.26), (1.65, 0.2)):
        mug(m, x, 0.012, z)
    for x in (-1.25, 0.8):
        m.cylinder(0.22, 0.03, (x, 0.025, 0.14), "plaster", "y", 14)
        m.box((0.24, 0.1, 0.14), (x, 0.09, 0.14), "thatch", bevel=0.045)
    return m


def sconce():
    m = Model(3447)
    m.box((0.12, 0.34, 0.05), (0, 0, 0.025), IRON, bevel=0.012)
    path(m, [(0, -0.08, 0.04), (0, -0.14, 0.16), (0, -0.04, 0.22)], 0.035, 0.035, IRON, 0.008)
    m.cylinder(0.08, 0.035, (0, -0.02, 0.22), IRON, "y", 10)
    candle(m, 0, 0.0, 0.22, 0.2)
    return m


def log_pile():
    m = Model(3448)
    for row, count in enumerate((5, 4, 3)):
        for i in range(count):
            x = (i - (count - 1) / 2) * 0.2
            m.cylinder(0.1, 0.7 + m.random.uniform(-0.08, 0.08), (x, 0.1 + row * 0.17, m.random.uniform(-0.04, 0.04)),
                       DARK if (i + row) % 2 else OAK, "z", 9, bevel=0.015)
    for x in (-0.56, 0.56):
        m.box((0.09, 0.6, 0.6), (x, 0.3, 0), IRON, bevel=0.02)
    return m


def cauldron():
    m = Model(3449)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((math.sin(a) * 0.3, 0, math.cos(a) * 0.3), (math.sin(a) * 0.2, 0.24, math.cos(a) * 0.2), 0.055, 0.055, IRON)
    pot(m, 0, 0.18, 0, 0.32)
    for k, x in enumerate((0.48, 0.56, 0.64)):
        m.beam((x, 0.02, 0.05 * k), (x - 0.06, 1.15, -0.18), 0.03, 0.03, IRON, bevel=0.006)
        m.ring(0.05, 0.012, (x - 0.062, 1.19, -0.19), IRON, "z", 10, 4)
    return m


# ---------------------------------------------------------------- approdo

def bollard():
    """La bitta dell'approdo: palo cerchiato, corda avvolta e cima a terra."""
    m = Model(3460)
    m.cylinder(0.19, 0.85, (0, 0.42, 0), DARK, "y", 10, 0.9, 0.03)
    m.cylinder(0.22, 0.09, (0, 0.89, 0), OAK, "y", 10, 0.75, 0.025)
    m.ring(0.195, 0.022, (0, 0.72, 0), IRON, "y", 14, 5)
    for k in range(4):
        m.ring(0.215, 0.04, (0, 0.26 + k * 0.07, 0), "rope", "y", 16, 5)
    path(m, [(0.2, 0.28, 0.05), (0.42, 0.05, 0.16), (0.7, 0.045, 0.05), (0.85, 0.045, -0.22)], 0.07, 0.07, "rope", 0.02)
    return m


def sacks():
    m = Model(3461)
    for x, y, z, tall, look in ((-0.25, 0.0, 0.0, 0.6, "plaster"), (0.28, 0.0, 0.05, 0.52, "cloth_rust"),
                                (0.02, 0.45, 0.0, 0.36, "plaster")):
        m.box((0.5, tall, 0.42), (x, y + tall / 2, z), look, Matrix.Rotation(m.random.uniform(-0.3, 0.3), 3, "Y"),
              bevel=0.15)
        m.box((0.16, 0.13, 0.14), (x + 0.03, y + tall + 0.02, z), look, bevel=0.05)
        m.ring(0.085, 0.022, (x + 0.03, y + tall - 0.015, z), "rope", "y", 10, 4)
    return m


def oar_rack():
    """I remi e la pertica sul muro; l'origine a terra contro il muro."""
    m = Model(3462)
    for y in (0.75, 1.75):
        m.box((1.5, 0.13, 0.09), (0, y, 0.05), OAK, bevel=0.025)
        for x in (-0.5, -0.1, 0.3):
            m.cylinder(0.03, 0.2, (x + 0.13, y, 0.16), DARK, "z", 8)
    for x, look in ((-0.5, OAK), (-0.1, DARK), (0.3, OAK)):
        m.beam((x, 0.55, 0.15), (x, 2.45, 0.15), 0.06, 0.06, look, bevel=0.015)
        m.box((0.2, 0.62, 0.04), (x, 0.34, 0.15), look, bevel=0.018)
        m.box((0.16, 0.07, 0.07), (x, 2.47, 0.15), look, bevel=0.02)
    m.beam((0.62, 0.02, 0.2), (0.62, 2.7, 0.12), 0.05, 0.05, DARK, bevel=0.012)
    path(m, [(0.62, 2.7, 0.12), (0.64, 2.86, 0.12), (0.78, 2.86, 0.12), (0.8, 2.72, 0.12)], 0.04, 0.04, RUST, 0.01)
    return m


def net():
    """La rete stesa ad asciugare con i galleggianti; l'origine in alto sul muro."""
    m = Model(3463)

    def at(u, v):
        return (-1.2 + u * 2.4, -v * 1.5 - 0.3 * math.sin(u * math.pi) * v, 0.07 + 0.06 * math.sin(u * 9) * v)

    for i in range(13):
        path(m, [at(i / 12, k / 5) for k in range(6)], 0.016, 0.016, "rope", 0.0)
    for k in range(9):
        path(m, [at(i / 12, k / 8) for i in range(13)], 0.016, 0.016, "rope", 0.0)
    m.cylinder(0.045, 2.6, (0, 0.02, 0.07), DARK, "x", 8)
    for i in range(7):
        x, y, z = at(i / 6, 1.0)
        m.cylinder(0.075, 0.1, (x, y, z), "cloth_rust" if i % 2 else OAK, "y", 9, 0.8, 0.025)
    return m


def reeds():
    m = Model(3464)
    r = m.random
    for i in range(22):
        x, z = r.uniform(-0.45, 0.45), r.uniform(-0.2, 0.2)
        high = r.uniform(0.5, 1.4)
        lean = Vector((r.uniform(-0.2, 0.2), 0, r.uniform(-0.1, 0.1)))
        tip = Vector((x, high, z)) + lean
        m.beam((x, 0, z), tip, 0.035, 0.012, "leaf" if i % 3 else "turf", bevel=0.0)
        if i % 5 == 0:
            m.cylinder(0.035, 0.18, tip, "cloth_rust", "y", 8, bevel=0.015)
    for k in range(5):
        m.box((r.uniform(0.2, 0.4), 0.09, r.uniform(0.18, 0.3)), (r.uniform(-0.4, 0.4), 0.03, r.uniform(-0.15, 0.15)),
              "turf", bevel=0.04)
    return m


def eave_beams():
    """Le travi del tetto dell'approdo: due catene con mensole e i travetti; larghe 7,4 m in z."""
    m = Model(3465)
    for x in (-2.6, 0.4, 3.4):
        m.box((0.26, 0.3, 7.4), (x, 3.78, 0), DARK, bevel=0.045)
        for side in (-1.0, 1.0):
            m.box((0.2, 3.7, 0.16), (x, 1.85, side * 3.62), DARK, bevel=0.035)
            path(m, [(x, 2.75, side * 3.55), (x, 3.3, side * 3.3), (x, 3.62, side * 2.75)], 0.18, 0.18, OAK)
    for z in (-2.8, -1.4, 0.0, 1.4, 2.8):
        m.box((8.6, 0.13, 0.15), (0.3, 3.96, z), OAK, bevel=0.025)
    return m


ALL = {
    "west_vault": vault, "west_vault_end": lambda: vault(True), "west_hang_lantern": hang_lantern,
    "west_fire_bowl": fire_bowl, "west_stool": stool, "west_book_stand": book_stand, "west_long_table": long_table,
    "west_boots": boots, "west_chest": chest, "west_peg_cloak": peg_cloak, "west_niche": niche, "west_rug": rug,
    "west_ivy": ivy, "west_tally_north": scala_tally_north, "west_tally_south": scala_tally_south,
    "west_tide_north": rampa_tide_north, "west_tide_south": rampa_tide_south, "west_rail_scala": rail_scala,
    "west_rail_rampa": rail_rampa, "west_rail_salita": rail_salita, "west_timber_frame": timber_frame,
    "west_flume": flume, "west_stair_arch": stair_arch, "west_candle_niche": candle_niche, "west_chain": wall_chain,
    "west_gable_truss": gable_truss, "west_hall_roof": hall_roof, "west_window": window, "west_gallery": gallery,
    "west_throne": throne, "west_carpet": carpet, "west_table_setting": table_setting, "west_sconce": sconce,
    "west_log_pile": log_pile, "west_cauldron": cauldron, "west_bollard": bollard, "west_sacks": sacks,
    "west_oar_rack": oar_rack, "west_net": net, "west_reeds": reeds, "west_eave_beams": eave_beams,
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
