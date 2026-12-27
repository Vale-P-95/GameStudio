"""La sala grande della Sentina (tavole 324 e 305): finestre piombate viola, ballatoio, seggio, tavolata,
capriata di testa, camino vestito, credenze e angolo dei segugi.

Uso:  python tools/blender/sentina_sala_grande.py [uscita] [nomi...]
Coordinate come in Godot, metri; il fronte guarda verso +z. I materiali sono quelli di SentinaProps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_model
from sentina_model import Matrix, Vector
from sentina_castle import serpent
from sentina_rooms_west import candle, mug, path, pot, rope

sentina_model.TILE.update({"glass_violet": 1.0})

OAK, DARK, IRON, RUST = "wood_salt", "wood_salt_scuro", "iron_worn_nero", "iron_worn_ruggine"
GLASS = "glass_violet"
DECK = 2.95  # quota del ballatoio sopra il pavimento della sala


class Model(sentina_model.Model):
    """I pezzi minuti restano a spigolo vivo: lo smusso non si vede e costa triangoli."""

    def box(self, size, at, surface, basis=None, bevel=0.03, jitter=0.0):
        super().box(size, at, surface, basis, bevel if min(size) >= 0.075 else 0.0, jitter)

    def cylinder(self, radius, length, at, surface, axis="x", sides=16, taper=1.0, bevel=0.02):
        small = radius < 0.075
        super().cylinder(radius, length, at, surface, axis, min(sides, 8) if small else sides, taper,
                         0.0 if small else bevel)

    def ring(self, radius, thick, at, surface, axis="x", segments=12, sides=6):
        super().ring(radius, thick, at, surface, axis, min(segments, 18), 4 if thick < 0.04 else sides)


def turned(a, axis="Y"):
    return Matrix.Rotation(a, 3, axis)


def jug(m, x, y, z, s=1.0, surface=IRON):
    """Brocca panciuta con collo, labbro e manico."""
    m.cylinder(0.085 * s, 0.05 * s, (x, y + 0.025 * s, z), surface, "y", 12, 1.3, 0.008)
    m.cylinder(0.11 * s, 0.14 * s, (x, y + 0.12 * s, z), surface, "y", 12, 1.15, 0.015)
    m.cylinder(0.127 * s, 0.09 * s, (x, y + 0.235 * s, z), surface, "y", 12, 0.5, 0.012)
    m.cylinder(0.06 * s, 0.09 * s, (x, y + 0.325 * s, z), surface, "y", 10, 1.25, 0.006)
    path(m, [(x + 0.07 * s, y + 0.34 * s, z), (x + 0.17 * s, y + 0.3 * s, z),
             (x + 0.17 * s, y + 0.19 * s, z), (x + 0.11 * s, y + 0.13 * s, z)], 0.026 * s, 0.026 * s, surface, 0.005)


def plate(m, x, y, z, r=0.14):
    m.cylinder(r * 0.7, 0.025, (x, y + 0.012, z), "plaster", "y", 14, 1.4, 0.005)
    m.ring(r * 0.92, 0.01, (x, y + 0.027, z), RUST, "y", 16, 4)


def bread(m, x, y, z, a=0.0):
    m.box((0.27, 0.11, 0.16), (x, y + 0.055, z), "thatch", turned(a), bevel=0.05)
    for k in (-0.06, 0.02, 0.09):
        m.box((0.018, 0.012, 0.13), Vector((x, y + 0.11, z)) + turned(a) @ Vector((k, 0, 0)), DARK,
              turned(a + 0.3), bevel=0.0)


# ---------------------------------------------------------------- finestre

def leaded(m, half, spring, pitch=0.27, z=0.05):
    """Il piombo a rombi dentro il vano ad arco."""
    def top(x):
        return spring + math.sqrt(max(half * half - x * x, 0.0))

    for slope in (1.55, -1.55):
        k = -12
        while k < 18:
            pts = []
            steps = 40
            for i in range(steps + 1):
                x = -half + i * 2 * half / steps
                y = k * pitch + slope * x
                if 0.01 < y < top(x) - 0.01:
                    pts.append((x, y, z))
            if len(pts) > 1:
                m.beam(pts[0], pts[-1], 0.017, 0.016, IRON, bevel=0.0)
            k += 1


def opening(m, width, spring, ring, lattice=0.27, mullion=True):
    """Vano strombato ad arco: vetro viola, piombi, stipiti a conci alterni e ghiera di conci."""
    half = width / 2
    strips = 12
    for i in range(strips):
        x = -half + (i + 0.5) * width / strips
        high = spring + math.sqrt(max(half * half - x * x, 0.0))
        m.box((width / strips + 0.004, high, 0.02), (x, high / 2, 0.02), GLASS, bevel=0.0)
    leaded(m, half, spring, lattice)
    rows = max(int(spring / 0.27), 2)
    for side in (-1.0, 1.0):
        for row in range(rows):
            wide = ring + (0.09 if row % 2 else -0.02)
            m.box((wide, spring / rows - 0.012, 0.22), (side * (half + wide / 2), (row + 0.5) * spring / rows, 0.11),
                  "ashlar_moss" if (row == 0 or (row == 1 and side < 0)) else "ashlar", bevel=0.035, jitter=0.02)
    count = 11
    for i in range(count):
        a = math.pi * (i + 0.5) / count
        key = i == count // 2
        radius = half + ring / 2 + (0.03 if key else 0.0)
        at = (-math.cos(a) * radius, spring + math.sin(a) * radius, 0.11)
        m.box((math.pi * (half + ring / 2) / count - 0.014, ring + (0.07 if key else 0.0), 0.24 if key else 0.22),
              at, "ashlar_moss" if i in (2, 8) else "ashlar", turned(a - math.pi / 2, "Z").inverted(), bevel=0.03)
    # Telaio di rovere attorno al vetro.
    arc = [(-math.cos(math.pi * k / 12) * (half - 0.025), spring + math.sin(math.pi * k / 12) * (half - 0.025), 0.07)
           for k in range(13)]
    path(m, [(-half + 0.025, 0, 0.07)] + arc + [(half - 0.025, 0, 0.07)], 0.06, 0.07, DARK, 0.01)
    if mullion:
        m.box((0.075, spring + half - 0.04, 0.075), (0, (spring + half) / 2, 0.075), DARK, bevel=0.012)
    m.box((width, 0.06, 0.07), (0, spring, 0.07), DARK, bevel=0.01)


def sill(m, width, candles=True):
    m.box((width, 0.14, 0.42), (0, -0.07, 0.17), "ashlar", bevel=0.04)
    m.box((width - 0.2, 0.1, 0.2), (0, -0.19, 0.08), "ashlar_moss", bevel=0.035)
    if candles:
        x = width / 2 - 0.34
        candle(m, x, 0.0, 0.26, 0.2)
        candle(m, x + 0.1, 0.0, 0.29, 0.11)
        m.cylinder(0.08, 0.015, (x + 0.04, 0.008, 0.27), RUST, "y", 10)
        m.box((0.3, 0.035, 0.18), (-width / 2 + 0.32, 0.015, 0.28), "turf", bevel=0.015)


def window():
    """La grande finestra piombata della sala; l'origine sul davanzale, contro il muro."""
    m = Model(5101)
    opening(m, 1.3, 1.35, 0.26)
    sill(m, 1.9)
    return m


def window_low():
    """La finestra bassa sotto il ballatoio, ai lati del seggio."""
    m = Model(5104)
    opening(m, 1.1, 0.75, 0.24, 0.24)
    sill(m, 1.65)
    return m


def window_upper():
    """La finestrella sopra il ballatoio."""
    m = Model(5102)
    opening(m, 0.62, 0.5, 0.15, 0.2, False)
    sill(m, 1.0, False)
    candle(m, 0.36, 0.0, 0.2, 0.14)
    return m


def gable_window():
    """La bifora alta sul muro di testa, sopra la porta."""
    m = Model(5103)
    opening(m, 1.7, 1.15, 0.26, 0.29)
    for side in (-1.0, 1.0):
        arc = [(side * (0.42 - math.cos(math.pi * k / 8) * 0.4), 1.0 + math.sin(math.pi * k / 8) * 0.45, 0.1)
               for k in range(9)]
        path(m, arc, 0.07, 0.07, DARK, 0.01)
    m.ring(0.2, 0.035, (0, 1.68, 0.1), DARK, "z", 18, 5)
    sill(m, 2.3, False)
    return m


# ---------------------------------------------------------------- legname dei muri

def brace(m, x0, y0, x1, y1, z=0.12, wide=0.16):
    """Saetta curva da (x0, y0) sul montante a (x1, y1) sotto la trave."""
    pts = []
    for k in range(7):
        t = k / 6 * math.pi / 2
        pts.append((x0 + (x1 - x0) * (1 - math.cos(t)), y0 + (y1 - y0) * math.sin(t), z))
    path(m, pts, wide, wide, OAK, 0.025)
    m.cylinder(0.028, 0.04, (pts[3][0], pts[3][1], z + wide / 2 + 0.01), IRON, "z", 6, bevel=0.005)


def wall_timber():
    """Il legname del muro est (9,4 m): trave di banchina, saette ad arco sulle finestre, travetti."""
    m = Model(5110)
    plate_y = 4.22
    m.box((9.3, 0.24, 0.22), (0, plate_y, 0.11), DARK, bevel=0.035)
    m.box((9.3, 0.07, 0.28), (0, plate_y + 0.15, 0.13), OAK, bevel=0.02)
    for post in (-4.55, -2.4, 1.4, 4.4):
        for side in (-1.0, 1.0):
            end = post + side * 1.05
            if abs(end) < 4.66:
                brace(m, post, 3.05, end, plate_y - 0.14)
        m.box((0.34, 0.16, 0.34), (post, 2.98, 0.16), OAK, bevel=0.04)
    for i in range(16):
        x = -4.45 + i * 0.593
        m.box((0.11, 0.1, 0.1), (x, plate_y - 0.17, 0.2), OAK, bevel=0.02)
    for x in (-3.5, -0.5, 2.9):
        for k in range(5):
            m.box((0.04, 0.32, 0.03), (x + 0.62 + (k - 2) * 0.035, plate_y - 0.34, 0.27), "turf" if k % 2 else "leaf",
                  turned((k - 2) * 0.17, "Z"), bevel=0.01)
        rope(m, (x + 0.62, plate_y - 0.1, 0.24), (x + 0.62, plate_y - 0.22, 0.27), 0.0, 0.02, 1)
    return m


def plinth(seed, length):
    """Zoccolo di conci ai piedi del muro, con muschio e ciuffi."""
    m = Model(seed)
    r = m.random
    x = -length / 2
    while x < length / 2 - 0.05:
        wide = min(r.uniform(0.45, 0.8), length / 2 - x)
        high = r.uniform(0.2, 0.28)
        m.box((wide - 0.02, high, 0.13), (x + wide / 2, high / 2, 0.06),
              "ashlar_moss" if r.random() < 0.6 else "ashlar", bevel=0.035)
        if r.random() < 0.45:
            m.box((wide * 0.6, 0.035, 0.11), (x + wide / 2, high + 0.005, 0.08), "turf", bevel=0.015)
        if r.random() < 0.3:
            for k in range(4):
                m.box((0.025, r.uniform(0.09, 0.18), 0.012), (x + 0.1 + k * 0.04, 0.07, 0.15 + 0.012 * k), "leaf",
                      turned((k - 1.5) * 0.3, "Z"), bevel=0.0)
        x += wide
    return m


def gable_frame():
    """Il timpano di legno sopra la porta: catena, monaci, saette e correnti."""
    m = Model(5115)
    m.box((11.2, 0.28, 0.2), (0, 3.34, 0.1), DARK, bevel=0.04)
    for x in (-1.45, 1.45):
        m.box((0.24, 3.2, 0.16), (x, 5.08, 0.08), DARK, bevel=0.035)
    for x in (-3.9, 3.9):
        m.box((0.2, 2.0, 0.14), (x, 4.5, 0.07), DARK, bevel=0.03)
    for side in (-1.0, 1.0):
        brace(m, side * 1.57, 3.5, side * 3.75, 5.25, 0.1, 0.18)
        brace(m, side * 5.45, 3.5, side * 4.05, 4.5, 0.1, 0.16)
        m.box((0.3, 0.2, 0.28), (side * 2.6, 3.12, 0.14), OAK, bevel=0.04)
        m.beam((side * 2.6, 2.75, 0.05), (side * 2.6, 3.1, 0.24), 0.14, 0.13, OAK)
    m.box((2.66, 0.2, 0.15), (0, 6.3, 0.08), OAK, bevel=0.03)
    for i in range(20):
        m.cylinder(0.035, 0.05, (-5.2 + i * 0.55, 3.34, 0.22), IRON, "z", 6, bevel=0.006)
    return m


def pennon():
    """Vessillo stretto a due punte con il serpente; l'origine in cima, sul muro."""
    m = Model(5116)
    w, h = 0.66, 1.3
    m.cylinder(0.03, w + 0.24, (0, 0, 0.1), DARK, "x", 8)
    for side in (-1.0, 1.0):
        m.cylinder(0.05, 0.05, (side * (w / 2 + 0.13), 0, 0.1), RUST, "x", 8)
    cols = 8
    for i in range(cols):
        x = -w / 2 + (i + 0.5) * w / cols
        long = h * (0.8 + 0.2 * (abs(x) / (w / 2)))
        for j in range(5):
            y = -(j + 0.5) * long / 5
            m.box((w / cols + 0.004, long / 5 + 0.006, 0.02), (x, y, 0.09 + 0.02 * math.sin(i * 1.3 + j * 0.6)),
                  "cloth_sage", bevel=0.0)
        m.box((w / cols + 0.004, 0.035, 0.024), (x, -long + 0.02, 0.095 + 0.02 * math.sin(i * 1.3 + 2.4)), "rope",
              bevel=0.0)
    serpent(m, [Vector((math.sin(k / 14 * math.tau) * 0.13, -0.2 - k / 14 * 0.68, 0.14)) for k in range(15)], 0.062)
    return m


# ---------------------------------------------------------------- ballatoio e seggio

def gallery():
    """Il ballatoio di quercia sopra il seggio; l'origine a terra contro il muro, fronte +z."""
    m = Model(5120)
    length, deep = 9.3, 1.4
    boards = 30
    for i in range(boards):
        x = -length / 2 + (i + 0.5) * length / boards
        m.box((length / boards - 0.016, 0.07, deep), (x, DECK, deep / 2), OAK if i % 3 else DARK, bevel=0.01)
    m.box((length, 0.24, 0.17), (0, DECK - 0.11, deep - 0.06), DARK, bevel=0.035)
    m.box((length, 0.06, 0.21), (0, DECK - 0.25, deep - 0.06), OAK, bevel=0.018)
    for i in range(14):
        x = -4.45 + i * 0.685
        m.box((0.14, 0.15, deep), (x, DECK - 0.13, deep / 2), DARK, bevel=0.02)
    for x in (-4.45, -1.55, 1.55, 4.45):
        m.box((0.24, DECK - 0.2, 0.16), (x, (DECK - 0.2) / 2, 0.08), DARK, bevel=0.03)
        m.box((0.36, 0.22, 0.28), (x, 0.11, 0.14), "ashlar_moss", bevel=0.06)
        m.box((0.32, 0.12, 0.26), (x, DECK - 1.08, 0.13), OAK, bevel=0.035)
        path(m, [(x, DECK - 1.02, 0.15), (x, DECK - 0.66, 0.26), (x, DECK - 0.4, 0.56), (x, DECK - 0.3, 0.95),
                 (x, DECK - 0.27, deep - 0.1)], 0.16, 0.16, OAK, bevel=0.03)
        for y in (0.7, 1.55):
            m.box((0.28, 0.06, 0.19), (x, y, 0.08), IRON, bevel=0.01)
    for side, x in ((1.0, -4.45), (-1.0, -1.55), (1.0, -1.55), (-1.0, 1.55), (1.0, 1.55), (-1.0, 4.45)):
        brace(m, x, DECK - 0.95, x + side * 0.8, DECK - 0.27, 0.1, 0.13)
    for x in (-4.55, -3.05, -1.55, 0.0, 1.55, 3.05, 4.55):
        m.box((0.14, 1.02, 0.14), (x, DECK + 0.51, deep - 0.08), DARK, bevel=0.028)
        m.cylinder(0.085, 0.1, (x, DECK + 1.07, deep - 0.08), OAK, "y", 8, 0.55, 0.015)
    for i in range(33):
        x = -4.4 + i * 0.275
        m.box((0.055, 0.74, 0.045), (x, DECK + 0.45, deep - 0.08), OAK, bevel=0.01)
        m.box((0.085, 0.13, 0.06), (x, DECK + 0.45, deep - 0.08), OAK, bevel=0.025)
    for y in (0.1, 0.87):
        m.box((length, 0.09 if y > 0.5 else 0.06, 0.12), (0, DECK + y, deep - 0.08), OAK, bevel=0.025)
    for x, w in ((-3.8, 0.7), (-2.9, 0.55), (3.6, 0.72)):
        m.box((w, 0.34, 0.42), (x, DECK + 0.2, 0.34), DARK, bevel=0.03)
        m.cylinder(0.21, w, (x, DECK + 0.36, 0.34), OAK, "x", 10, bevel=0.02)
        for s in (-0.3, 0.3):
            m.ring(0.215, 0.018, (x + s * w, DECK + 0.36, 0.34), IRON, "x", 12, 4)
    for x in (-2.0, 2.5, 4.2):
        m.cylinder(0.2, 0.26, (x, DECK + 0.16, 0.34), OAK, "y", 12, 1.12, 0.012)
        m.cylinder(0.224, 0.26, (x, DECK + 0.42, 0.34), OAK, "y", 12, 0.89, 0.012)
        for y in (0.1, 0.48):
            m.ring(0.215, 0.015, (x, DECK + y, 0.34), IRON, "y", 14, 4)
    for x in (-3.05, -1.55, 1.55, 3.05):
        m.cylinder(0.06, 0.025, (x, DECK + 1.14, deep - 0.08), RUST, "y", 10)
        candle(m, x, DECK + 1.15, deep - 0.08, 0.13)
    return m


def throne():
    """Il seggio del casato su una pedana bassa a due gradini (poco profonda, per lasciare il passo)."""
    m = Model(5121)
    for deep, wide, y in ((1.5, 4.2, 0.045), (1.18, 3.5, 0.125)):
        count = int(wide / 0.52)
        step = wide / count
        for i in range(count):
            m.box((step - 0.014, 0.09, deep), (-wide / 2 + (i + 0.5) * step, y, deep / 2), "ashlar", bevel=0.022)
    for i, look in enumerate(("cloth_rust", "cloth_sage", "cloth_sage", "cloth_rust")):
        m.box((0.36, 0.012, 1.14), (-0.54 + i * 0.36, 0.176, 0.6), look, bevel=0.003)
    for side in (-1.0, 1.0):
        m.box((0.05, 0.014, 1.14), (side * 0.7, 0.178, 0.6), "rope", bevel=0.002)
    z, base = 0.55, 0.18
    for x in (-0.46, 0.46):
        m.box((0.14, 1.04, 0.14), (x, base + 0.52, z + 0.3), DARK, bevel=0.03)
        m.box((0.16, 2.3, 0.16), (x, base + 1.15, z - 0.3), DARK, bevel=0.035)
        for y in (2.34, 2.42):
            m.cylinder(0.095, 0.06, (x, base + y, z - 0.3), OAK, "y", 8, 0.8, 0.012)
        m.cylinder(0.075, 0.22, (x, base + 2.56, z - 0.3), OAK, "y", 8, 0.06, 0.012)
        m.box((0.16, 0.1, 0.72), (x, base + 1.0, z + 0.02), OAK, bevel=0.03)
        m.box((0.18, 0.13, 0.16), (x, base + 1.03, z + 0.4), RUST, bevel=0.045)
        for dz in (-0.07, 0.1):
            m.box((0.05, 0.34, 0.05), (x, base + 0.8, z + dz), OAK, bevel=0.012)
        for y in (0.14, 0.5, 0.9):
            m.box((0.17, 0.045, 0.17), (x, base + y, z + 0.3), OAK, bevel=0.01)
    m.box((0.94, 0.13, 0.76), (0, base + 0.57, z), DARK, bevel=0.028)
    m.box((0.76, 0.11, 0.64), (0, base + 0.68, z + 0.03), "cloth_rust", bevel=0.05)
    m.box((0.8, 0.14, 0.05), (0, base + 0.42, z + 0.33), OAK, bevel=0.015)
    m.box((0.82, 1.42, 0.08), (0, base + 1.38, z - 0.32), OAK, bevel=0.018)
    m.box((0.54, 1.02, 0.04), (0, base + 1.34, z - 0.265), "cloth_sage", bevel=0.012)
    for x in (-0.3, 0.3):
        m.box((0.045, 1.14, 0.05), (x, base + 1.34, z - 0.26), DARK, bevel=0.01)
    for side in (-1.0, 1.0):
        arc = [(side * 0.45, base + 2.05, z - 0.3), (side * 0.34, base + 2.3, z - 0.3),
               (side * 0.18, base + 2.47, z - 0.3), (0, base + 2.66, z - 0.3)]
        path(m, arc, 0.13, 0.11, DARK, bevel=0.028)
        m.beam((side * 0.38, base + 2.06, z - 0.3), (0, base + 2.4, z - 0.3), 0.07, 0.06, OAK, bevel=0.012)
    m.cylinder(0.06, 0.16, (0, base + 2.76, z - 0.3), RUST, "y", 8, 0.1, 0.01)
    m.ring(0.13, 0.028, (0, base + 2.14, z - 0.25), RUST, "z", 16, 5)
    serpent(m, [Vector((math.sin(k / 18 * math.tau) * 0.14, base + 1.76 - k / 18 * 0.8, z - 0.225))
                for k in range(19)], 0.07)
    for i in range(9):
        m.cylinder(0.018, 0.03, (-0.32 + i * 0.08, base + 0.42, z + 0.37), IRON, "z", 6, bevel=0.003)
    m.box((0.62, 0.1, 0.28), (0, base + 0.1, z + 0.6), OAK, bevel=0.028)
    m.box((0.52, 0.06, 0.22), (0, base + 0.17, z + 0.6), "cloth_sage", bevel=0.028)
    for x in (-0.25, 0.25):
        m.box((0.07, 0.07, 0.24), (x, base + 0.035, z + 0.6), DARK, bevel=0.014)
    # La spalliera resta sotto il ballatoio.
    for v in m.mesh.verts:
        if v.co.y > 1.2:
            v.co.y = 1.2 + (v.co.y - 1.2) * 0.8
    return m


def candelabrum():
    """Il candelabro di ferro alto, a tre piedi e cinque fiamme."""
    m = Model(5122)
    for i in range(3):
        a = math.tau * i / 3 + 0.3
        path(m, [(math.sin(a) * 0.24, 0.015, math.cos(a) * 0.24), (math.sin(a) * 0.12, 0.08, math.cos(a) * 0.12),
                 (0, 0.24, 0)], 0.035, 0.035, IRON, 0.006)
    m.cylinder(0.026, 1.2, (0, 0.82, 0), IRON, "y", 8, bevel=0.006)
    for y in (0.4, 0.95, 1.38):
        m.ring(0.035, 0.014, (0, y, 0), RUST, "y", 10, 4)
    for x, y in ((-0.26, 1.42), (-0.14, 1.5), (0.0, 1.58), (0.14, 1.5), (0.26, 1.42)):
        if x:
            path(m, [(0, y - 0.24, 0), (x * 0.75, y - 0.16, 0), (x, y - 0.02, 0)], 0.022, 0.022, IRON, 0.004)
        m.cylinder(0.042, 0.025, (x, y, 0), IRON, "y", 10, bevel=0.004)
        candle(m, x, y, 0, 0.13)
    return m


def stool_dais():
    """Lo sgabello basso col cuscino ai lati del seggio."""
    m = Model(5123)
    for x in (-0.19, 0.19):
        for z in (-0.14, 0.14):
            m.beam((x * 1.18, 0, z * 1.18), (x, 0.4, z), 0.065, 0.065, DARK, bevel=0.014)
    m.box((0.52, 0.08, 0.42), (0, 0.42, 0), OAK, bevel=0.025)
    m.box((0.44, 0.08, 0.34), (0, 0.49, 0), "cloth_rust", bevel=0.035)
    for z in (-0.15, 0.15):
        m.box((0.38, 0.05, 0.04), (0, 0.18, z), OAK, bevel=0.01)
    return m


# ---------------------------------------------------------------- tavolata

def table_dress():
    """La veste della tavola e delle panche del camino (stessi ingombri): assi, cavalletti, traverse."""
    m = Model(5130)
    for i in range(5):
        z = -0.52 + i * 0.26
        m.box((4.26, 0.17, 0.248), (m.random.uniform(-0.02, 0.02), 0.96, z), OAK if i % 2 else DARK, bevel=0.022)
    for x in (-2.15, 2.15):
        m.box((0.11, 0.19, 1.32), (x, 0.96, 0), DARK, bevel=0.028)
        for z in (-0.45, 0.0, 0.45):
            m.cylinder(0.026, 0.025, (x * 1.028, 0.96, z), IRON, "x", 8, bevel=0.004)
    for x in (-1.7, 1.7):
        m.box((0.34, 0.12, 1.16), (x, 0.06, 0), DARK, bevel=0.035)
        m.box((0.3, 0.1, 1.1), (x, 0.83, 0), OAK, bevel=0.025)
        for side in (-1.0, 1.0):
            path(m, [(x, 0.12, side * 0.54), (x, 0.3, side * 0.34), (x, 0.55, side * 0.3), (x, 0.8, side * 0.5)],
                 0.24, 0.11, OAK, bevel=0.025)
        inner = x - math.copysign(0.55, x)
        m.beam((x, 0.38, 0), (inner, 0.83, 0), 0.11, 0.12, OAK)
        m.box((0.07, 0.09, 0.09), (x + math.copysign(0.18, x), 0.36, 0), OAK, bevel=0.015)
    m.box((3.5, 0.13, 0.12), (0, 0.36, 0), DARK, bevel=0.028)
    for z in (-1.0, 1.0):
        for k, dz in enumerate((-0.115, 0.115)):
            m.box((3.94, 0.12, 0.222), (0, 0.525, z + dz), OAK if k else DARK, bevel=0.024)
        for x in (-1.6, 1.6):
            m.box((0.19, 0.09, 0.46), (x, 0.045, z), DARK, bevel=0.022)
            for side in (-1.0, 1.0):
                m.beam((x, 0.05, z + side * 0.19), (x, 0.48, z + side * 0.07), 0.17, 0.08, DARK)
        m.box((3.3, 0.085, 0.07), (0, 0.24, z), OAK, bevel=0.018)
    return m


def table_setting():
    """Candelabro, brocche, boccali, piatti, pane e tovaglia di lino; l'origine è il piano."""
    m = Model(5131)
    y = 0.01
    for k in range(13):
        x = -1.68 + k * 0.28
        m.box((0.284, 0.012, 0.56), (x, 0.006, 0), "cloth_rust" if k in (0, 12) else "plaster", bevel=0.002)
    for side in (-1.0, 1.0):
        m.box((3.6, 0.014, 0.04), (0, 0.007, side * 0.23), "cloth_sage", bevel=0.002)
    # Candelabro centrale a cinque bracci.
    m.cylinder(0.19, 0.05, (0, y + 0.025, 0), RUST, "y", 14, 0.65, 0.012)
    m.cylinder(0.038, 0.36, (0, y + 0.22, 0), RUST, "y", 8, bevel=0.008)
    m.ring(0.05, 0.02, (0, y + 0.17, 0), RUST, "y", 12, 5)
    candle(m, 0, y + 0.4, 0, 0.26)
    for x, z, high in ((-0.3, 0.0, 0.33), (0.3, 0.0, 0.33), (0.0, -0.21, 0.29), (0.0, 0.21, 0.29)):
        path(m, [(0, y + 0.2, 0), (x * 0.7, y + 0.18, z * 0.7), (x, y + high, z)], 0.032, 0.032, RUST, 0.007)
        m.cylinder(0.055, 0.03, (x, y + high + 0.01, z), RUST, "y", 10)
        candle(m, x, y + high + 0.02, z, 0.15)
    jug(m, -1.3, y, -0.2, 1.15)
    jug(m, 1.4, y, -0.15, 1.05)
    jug(m, -0.62, y, 0.14, 0.95, RUST)
    m.cylinder(0.125, 0.25, (0.2, y + 0.125, 0.26), OAK, "y", 12, 0.92, 0.012)
    for h in (0.05, 0.2):
        m.ring(0.123, 0.012, (0.2, y + h, 0.26), IRON, "y", 14, 4)
    for x, z in ((-1.75, 0.3), (-0.9, -0.34), (0.62, -0.32), (1.0, 0.35), (1.82, -0.22)):
        mug(m, x, y, z, IRON if x < 0 else OAK)
    for x, z in ((-1.45, 0.33), (-0.45, -0.34), (0.62, 0.34), (1.5, 0.32), (1.0, -0.33)):
        plate(m, x, y, z)
        m.box((0.03, 0.012, 0.22), (x + 0.2, y + 0.006, z), IRON, turned(m.random.uniform(-0.3, 0.3)), bevel=0.002)
    bread(m, -0.45, y + 0.02, -0.34, 0.4)
    bread(m, 1.5, y + 0.02, 0.32, -0.3)
    bread(m, -1.0, y, 0.3, 1.1)
    for k in range(9):
        m.box((0.07, 0.065, 0.07), (0.66 + m.random.uniform(-0.09, 0.09), y + 0.06, 0.34 + m.random.uniform(-0.08, 0.08)),
              "cloth_rust" if k % 3 else "turf", turned(k), bevel=0.028)
    for side in (-1.0, 1.0):  # il registro aperto
        m.box((0.2, 0.03, 0.27), (-1.92 + side * 0.1, y + 0.02, -0.05), "plaster", turned(side * 0.08, "Z"),
              bevel=0.008)
        for k in range(5):
            m.box((0.14, 0.004, 0.012), (-1.92 + side * 0.1, y + 0.037, -0.14 + k * 0.045), DARK, bevel=0.0)
    return m


# ---------------------------------------------------------------- camino

def iron_door(m, x0, width, z):
    """Lo sportello di ferro ad arco del camino, spalancato contro lo stipite."""
    half = width / 2
    cx, spring = x0 + half, 2.05
    strips = 8
    for i in range(strips):
        x = -half + (i + 0.5) * width / strips
        high = spring + 0.75 * math.sqrt(max(half * half - x * x, 0.0)) - 0.12
        m.box((width / strips - 0.008, high, 0.07), (cx + x, 0.12 + high / 2, z), IRON, bevel=0.012)
    arc = [(cx - math.cos(math.pi * k / 10) * half, spring + math.sin(math.pi * k / 10) * half * 0.75, z + 0.045)
           for k in range(11)]
    path(m, [(x0, 0.12, z + 0.045)] + arc + [(x0 + width, 0.12, z + 0.045), (x0, 0.12, z + 0.045)],
         0.07, 0.04, RUST, 0.01)
    for y in (0.55, 1.85):
        m.box((width * 0.82, 0.11, 0.03), (x0 + width * 0.41, y, z + 0.055), RUST, bevel=0.01)
        m.cylinder(0.05, 0.24, (x0 - 0.02, y, z + 0.02), IRON, "y", 8, bevel=0.01)
        for k in range(5):
            m.cylinder(0.026, 0.03, (x0 + 0.12 + k * 0.2, y, z + 0.075), IRON, "z", 6, bevel=0.005)
    for i in range(8):
        for y in (0.2, 1.2, 2.2):
            m.cylinder(0.022, 0.025, (x0 + 0.09 + i * (width - 0.18) / 7, y, z + 0.05), RUST, "z", 6, bevel=0.004)
    m.cylinder(0.08, 0.05, (cx + 0.2, 1.42, z + 0.06), RUST, "z", 10, 0.7, 0.01)
    m.ring(0.14, 0.022, (cx + 0.2, 1.24, z + 0.1), IRON, "z", 18, 6)


def hearth_dress():
    """Attorno al camino della sala: sportello, architrave di rovere, gradino, paiolo, attizzatoi,
    erbe, stemma sulla cappa. Origine e orientamento del modello `hearth`."""
    m = Model(5140)
    r = m.random
    iron_door(m, 1.5, 1.28, 1.44)
    m.box((6.1, 0.32, 0.22), (0, 3.18, 1.72), OAK, bevel=0.05)
    m.box((6.2, 0.08, 0.34), (0, 3.38, 1.7), DARK, bevel=0.025)
    for x in (-2.65, -1.75, 1.75, 2.65):
        path(m, [(x, 2.55, 1.4), (x, 2.75, 1.52), (x, 3.0, 1.72)], 0.22, 0.2, OAK, bevel=0.035)
        m.box((0.28, 0.12, 0.14), (x, 2.5, 1.41), "ashlar", bevel=0.035)
    for x in (-2.95, -1.0, 1.0, 2.95):
        m.box((0.1, 0.34, 0.025), (x, 3.18, 1.845), IRON, bevel=0.006)
    for x, high in ((-2.6, 0.24), (-2.45, 0.15), (2.3, 0.2), (2.55, 0.27)):
        candle(m, x, 3.42, 1.72, high)
    jug(m, -1.7, 3.42, 1.7, 1.1, RUST)
    mug(m, -1.35, 3.42, 1.72)
    plate(m, 1.55, 3.42, 1.7, 0.18)
    # Stemma di pietra sulla cappa.
    m.cylinder(0.56, 0.1, (0, 4.72, 1.4), "ashlar", "z", 20, bevel=0.03)
    m.ring(0.5, 0.05, (0, 4.72, 1.46), "ashlar_moss", "z", 28, 6)
    serpent(m, [Vector((math.sin(k / 18 * math.tau) * 0.19, 5.06 - k / 18 * 0.66, 1.49)) for k in range(19)], 0.085)
    # Gradino di lastre davanti al fuoco.
    for i in range(7):
        x = -1.8 + i * 0.6
        m.box((0.58, 0.05, r.uniform(0.44, 0.5)), (x, 0.025, 1.62), "ashlar_moss" if i in (0, 5) else "ashlar",
              bevel=0.016)
    # Alare e paiolo appeso al braccio girevole.
    m.cylinder(0.035, 2.2, (-1.3, 1.1, 1.0), IRON, "y", 8, bevel=0.008)
    path(m, [(-1.3, 2.05, 1.0), (-0.45, 2.05, 1.25)], 0.045, 0.045, IRON, 0.008)
    path(m, [(-1.3, 1.6, 1.0), (-0.75, 2.04, 1.15)], 0.03, 0.03, IRON, 0.006)
    for k in range(5):
        m.ring(0.035, 0.009, (-0.55, 1.98 - k * 0.062, 1.22), IRON, "z" if k % 2 else "x", 8, 4)
    pot(m, -0.55, 1.22, 1.22, 0.23)
    for x in (-0.75, 0.75):
        m.box((0.07, 0.4, 0.07), (x, 0.2, 1.22), IRON, bevel=0.012)
        m.box((0.07, 0.06, 0.6), (x, 0.09, 1.0), IRON, bevel=0.012)
        m.ring(0.065, 0.018, (x, 0.45, 1.22), RUST, "z", 10, 5)
    # Attizzatoi nella loro rastrelliera, accanto al pilastro di sinistra.
    m.box((0.52, 0.06, 0.24), (-3.2, 0.03, 0.55), IRON, bevel=0.012)
    m.box((0.52, 0.045, 0.05), (-3.2, 0.86, 0.55), IRON, bevel=0.008)
    for x in (-3.45, -2.95):
        m.box((0.04, 0.9, 0.04), (x, 0.45, 0.55), IRON, bevel=0.006)
    for i, x in enumerate((-3.34, -3.2, -3.06)):
        m.beam((x, 0.07, 0.62), (x, 1.14, 0.55), 0.026, 0.026, IRON, bevel=0.005)
        m.ring(0.042, 0.01, (x, 1.19, 0.55), RUST, "z", 10, 4)
        if i == 0:
            m.box((0.17, 0.2, 0.025), (x, 0.18, 0.65), IRON, bevel=0.01)
        elif i == 1:
            path(m, [(x, 0.12, 0.62), (x + 0.09, 0.09, 0.68)], 0.025, 0.025, IRON, 0.005)
        else:
            for dx in (-0.06, 0.06):
                m.beam((x, 0.34, 0.6), (x + dx, 0.07, 0.66), 0.02, 0.02, IRON, bevel=0.004)
    # Mazzi di erbe all'architrave.
    for x in (-2.15, -0.9, 0.95):
        rope(m, (x, 3.02, 1.83), (x, 2.88, 1.85), 0.0, 0.018, 1)
        for k in range(7):
            m.box((0.035, 0.34, 0.025), (x + (k - 3) * 0.033, 2.72, 1.85), ("turf", "leaf", "thatch")[k % 3],
                  turned((k - 3) * 0.13, "Z"), bevel=0.008)
    # Muschio sulla cappa, a chiazze che colano dalle fughe.
    for _ in range(17):
        row = r.randint(0, 5)
        t = row / 6
        width, deep = 5.2 - 2.8 * t, 1.5 - 0.7 * t
        x = r.uniform(-width / 2 + 0.3, width / 2 - 0.3)
        y = 3.38 + row * 0.52
        if abs(x) < 0.75 and 3.9 < y < 5.4:
            continue
        for k in range(5):
            high = r.uniform(0.03, 0.13)
            m.box((r.uniform(0.06, 0.13), high, 0.02), (x + (k - 2) * 0.07, y + 0.04 - high / 2, deep + 0.022),
                  "turf", bevel=0.0)
    return m


# ---------------------------------------------------------------- arredi

def cabinet(m, width, high, doors):
    m.box((width, high - 0.2, 0.5), (0, 0.12 + (high - 0.2) / 2, 0), DARK, bevel=0.025)
    m.box((width + 0.16, 0.09, 0.62), (0, high - 0.04, 0.02), OAK, bevel=0.028)
    m.box((width + 0.08, 0.08, 0.56), (0, 0.16, 0.01), OAK, bevel=0.022)
    for x in (-width / 2 + 0.06, width / 2 - 0.06):
        for z in (-0.2, 0.2):
            m.box((0.11, 0.14, 0.11), (x, 0.07, z), OAK, bevel=0.022)
    each = (width - 0.12) / doors
    for i in range(doors):
        x = -width / 2 + 0.06 + (i + 0.5) * each
        m.box((each - 0.05, high - 0.42, 0.035), (x, high / 2, 0.258), OAK, bevel=0.012)
        m.box((each - 0.2, high - 0.6, 0.025), (x, high / 2, 0.28), DARK, bevel=0.01)
        side = 1.0 if i % 2 == 0 else -1.0
        m.ring(0.05, 0.012, (x + side * (each / 2 - 0.11), high / 2, 0.31), IRON, "z", 12, 5)
        for y in (0.3, high - 0.3):
            m.box((0.17, 0.035, 0.018), (x - side * (each / 2 - 0.11), y, 0.29), IRON, bevel=0.005)


def sideboard():
    """La credenza lunga con i piatti in piedi, la brocca e la candela."""
    m = Model(5150)
    cabinet(m, 1.7, 0.95, 3)
    m.box((1.6, 0.06, 0.06), (0, 1.18, -0.22), OAK, bevel=0.015)
    for x in (-0.5, -0.1, 0.3):
        m.cylinder(0.16, 0.035, (x, 1.16, -0.22), "plaster", "z", 16, bevel=0.01)
        m.ring(0.12, 0.012, (x, 1.16, -0.19), RUST, "z", 16, 4)
    jug(m, 0.62, 0.99, 0.02, 1.2)
    mug(m, -0.66, 0.99, 0.08, OAK)
    mug(m, -0.48, 0.99, 0.14)
    bread(m, 0.1, 0.99, 0.08, 0.2)
    m.cylinder(0.07, 0.02, (-0.22, 1.0, 0.1), RUST, "y", 10)
    candle(m, -0.22, 1.0, 0.1, 0.18)
    return m


def cupboard():
    """La madia corta con la lanterna, i vasi e il panno."""
    m = Model(5151)
    cabinet(m, 1.1, 0.9, 2)
    for x, s in ((-0.32, 1.0), (-0.08, 0.75)):
        m.cylinder(0.11 * s, 0.2 * s, (x, 0.95 + 0.1 * s, -0.05), RUST, "y", 12, 1.1, 0.02)
        m.cylinder(0.12 * s, 0.09 * s, (x, 0.95 + 0.245 * s, -0.05), RUST, "y", 12, 0.6, 0.015)
    m.box((0.18, 0.24, 0.18), (0.3, 1.08, -0.02), "glow", bevel=0.015)
    for y in (0.945, 1.22):
        m.box((0.24, 0.045, 0.24), (0.3, y, -0.02), IRON, bevel=0.012)
    for x in (0.2, 0.4):
        for z in (-0.12, 0.08):
            m.box((0.025, 0.27, 0.025), (x, 1.08, z), IRON, bevel=0.0)
    m.ring(0.06, 0.012, (0.3, 1.31, -0.02), IRON, "z", 12, 4)
    m.box((0.34, 0.012, 0.3), (-0.22, 0.95, 0.14), "cloth_sage", turned(0.15), bevel=0.003)
    m.box((0.32, 0.24, 0.012), (-0.22, 0.84, 0.335), "cloth_sage", turned(0.05, "Z"), bevel=0.003)
    return m


def side_table():
    """Il tavolino sotto la finestra con candela, scodella e libro."""
    m = Model(5152)
    m.box((0.9, 0.08, 0.46), (0, 0.74, 0), OAK, bevel=0.024)
    for x in (-0.36, 0.36):
        for z in (-0.16, 0.16):
            m.beam((x * 1.08, 0, z * 1.08), (x, 0.72, z), 0.075, 0.075, DARK, bevel=0.015)
        m.box((0.05, 0.06, 0.34), (x, 0.22, 0), OAK, bevel=0.012)
    m.box((0.72, 0.05, 0.06), (0, 0.22, 0), OAK, bevel=0.012)
    m.box((0.76, 0.1, 0.03), (0, 0.66, 0.19), DARK, bevel=0.008)
    m.cylinder(0.08, 0.02, (-0.24, 0.79, 0), RUST, "y", 10)
    candle(m, -0.24, 0.79, 0, 0.24)
    plate(m, 0.05, 0.78, 0.03, 0.11)
    m.box((0.22, 0.07, 0.3), (0.3, 0.815, -0.02), "cloth_rust", turned(0.4), bevel=0.012)
    m.box((0.2, 0.045, 0.28), (0.3, 0.815, -0.01), "plaster", turned(0.4), bevel=0.004)
    return m


def hound_bed():
    """La cesta di vimini del segugio col suo giaciglio."""
    m = Model(5160)
    r = m.random
    m.cylinder(0.4, 0.05, (0, 0.025, 0), DARK, "y", 16, bevel=0.01)
    for k in range(4):
        m.ring(0.41 + 0.012 * k, 0.028, (0, 0.05 + k * 0.05, 0), "thatch" if k % 2 else "rope", "y", 22, 5)
    for i in range(18):
        a = math.tau * i / 18
        m.cylinder(0.018, 0.24, (math.sin(a) * 0.43, 0.12, math.cos(a) * 0.43), OAK, "y", 6, bevel=0.0)
    m.cylinder(0.37, 0.1, (0, 0.11, 0), "cloth_rust", "y", 16, 0.9, 0.04)
    m.box((0.42, 0.045, 0.3), (-0.06, 0.18, 0.04), "cloth_sage", turned(0.5), bevel=0.02)
    m.cylinder(0.028, 0.24, (0.14, 0.2, -0.14), "plaster", "x", 8, bevel=0.006)
    for x in (0.02, 0.26):
        for z in (-0.17, -0.11):
            m.box((0.055, 0.055, 0.055), (x, 0.2, z), "plaster", turned(r.random()), bevel=0.022)
    return m


def straw():
    """Paglia sparsa e la ciotola dell'acqua."""
    m = Model(5161)
    r = m.random
    for _ in range(150):
        a, d = r.uniform(0, math.tau), math.sqrt(r.random())
        x, z = math.sin(a) * d * 0.68, math.cos(a) * d * 0.95
        m.box((r.uniform(0.16, 0.32), 0.008, 0.016), (x, 0.008 + r.random() * 0.03, z), "thatch",
              turned(r.uniform(0, math.pi)), bevel=0.0)
    m.cylinder(0.14, 0.09, (0.5, 0.05, -0.1), IRON, "y", 14, 1.25, 0.012)
    m.cylinder(0.14, 0.01, (0.5, 0.098, -0.1), "water", "y", 14, bevel=0.0)
    m.cylinder(0.1, 0.06, (0.55, 0.035, 0.5), OAK, "y", 12, 1.2, 0.01)
    return m


def litter():
    """Foglie, giunchi e sassolini sul pavimento, verso i muri (piatti, si calpestano)."""
    m = Model(5162)
    r = m.random
    for _ in range(170):
        side = r.choice((-1.0, 1.0))
        if r.random() < 0.6:
            x, z = side * r.uniform(4.6, 5.25), r.uniform(-4.3, 4.3)
        else:
            x, z = r.uniform(-5.2, 5.2), side * r.uniform(3.6, 4.3)
        if side > 0 and abs(x) < 2.2:
            continue
        if r.random() < 0.55:
            m.box((r.uniform(0.05, 0.1), 0.006, r.uniform(0.03, 0.06)), (x, 0.006, z),
                  r.choice(("leaf", "turf", "thatch")), turned(r.uniform(0, math.pi)), bevel=0.0)
        else:
            m.box((r.uniform(0.14, 0.26), 0.006, 0.012), (x, 0.005, z), "thatch", turned(r.uniform(0, math.pi)),
                  bevel=0.0)
    return m


ALL = {
    "sala_window": window, "sala_window_low": window_low, "sala_window_upper": window_upper, "sala_gable_window": gable_window,
    "sala_wall_timber": wall_timber, "sala_plinth_long": lambda: plinth(5111, 4.6),
    "sala_plinth_short": lambda: plinth(5112, 2.6), "sala_gable_frame": gable_frame, "sala_pennon": pennon,
    "sala_gallery": gallery, "sala_throne": throne, "sala_candelabrum": candelabrum,
    "sala_stool_dais": stool_dais, "sala_table_dress": table_dress, "sala_table_setting": table_setting,
    "sala_hearth_dress": hearth_dress, "sala_sideboard": sideboard, "sala_cupboard": cupboard,
    "sala_side_table": side_table, "sala_hound_bed": hound_bed, "sala_straw": straw, "sala_litter": litter,
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
