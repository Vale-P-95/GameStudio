"""Gli arredi e il kit di architettura della Sentina (tavole 307, 314 e 316), in Blender e senza
crediti (D-055).

Uso:  python tools/blender/sentina_furnishings.py [uscita] [nomi...]
Ogni pezzo ha l'origine a terra (o sul muro, per quelli appesi) e il fronte verso +z; coordinate
come in Godot, metri. I materiali sono solo nomi, vestiti nel gioco da SentinaProps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector
from sentina_castle import arch, banner, lantern, serpent, stone, turn

OAK, DARK, IRON, RUST = "wood_salt", "wood_salt_scuro", "iron_worn_nero", "iron_worn_ruggine"


def post(m, x, z, high, side=0.12, surface=DARK):
    m.box((side, high, side), (x, high / 2, z), surface, bevel=0.025)


def blanket(m, y, length, surface):
    """Coperta a pieghe: strisce con un'onda leggera che ricadono sul bordo."""
    for i in range(10):
        x = -length / 2 + (i + 0.5) * length / 10
        wave = 0.025 * math.sin(i * 1.9) + m.random.uniform(-0.008, 0.008)
        m.box((length / 10 * 1.08, 0.07, 0.9), (x, y + wave, 0.0), surface, bevel=0.025)
        m.box((length / 10 * 1.08, 0.24, 0.05), (x, y - 0.11 + wave, 0.47), surface, bevel=0.018)


def bunk():
    """Letto a castello del dormitorio dei turni: due pagliericci, coperte rattoppate e scaletta."""
    m = Model(307)
    for x in (-1.05, 1.05):
        for z in (-0.47, 0.47):
            post(m, x, z, 2.0)
            m.cylinder(0.08, 0.1, (x, 2.04, z), OAK, "y", 8, 0.6)
    for y, cover in ((0.38, "cloth_sage"), (1.34, "cloth_rust")):
        for z in (-0.47, 0.47):
            m.box((2.2, 0.16, 0.07), (0, y, z), OAK, bevel=0.02)
        for x in (-1.05, 1.05):
            m.box((0.07, 0.16, 0.94), (x, y, 0), OAK, bevel=0.02)
            m.box((0.05, 0.1, 0.94), (x, y + 0.28, 0), DARK, bevel=0.015)
        m.box((2.0, 0.16, 0.86), (0, y + 0.13, 0), "plaster", bevel=0.06)
        m.box((0.42, 0.13, 0.66), (-0.74, y + 0.27, 0), "plaster", bevel=0.055)
        blanket(m, y + 0.24, 1.35, cover)
    for x in (0.62, 0.95):
        m.beam((x, 0.0, 0.62), (x, 1.5, 0.52), 0.06, 0.06, OAK)
    for i in range(5):
        m.beam((0.62, 0.25 + i * 0.28, 0.605 - i * 0.019), (0.95, 0.25 + i * 0.28, 0.605 - i * 0.019),
               0.05, 0.04, OAK, bevel=0.01)
    return m


def table():
    """Tavolo dei turni con le due panche, il paiolo e le scodelle."""
    m = Model(316)
    for i in range(4):
        m.box((2.6, 0.09, 0.24), (0, 0.86, -0.37 + i * 0.245), DARK, bevel=0.02)
    for x in (-1.05, 1.05):
        for side in (-1.0, 1.0):
            m.beam((x, 0.0, side * 0.42), (x, 0.84, side * 0.2), 0.13, 0.1, OAK)
        m.box((0.12, 0.1, 0.8), (x, 0.55, 0), OAK)
    m.box((2.2, 0.1, 0.08), (0, 0.4, 0), OAK)
    for z in (-0.85, 0.85):
        m.box((2.4, 0.08, 0.32), (0, 0.5, z), OAK, bevel=0.025)
        for x in (-0.95, 0.95):
            m.box((0.12, 0.46, 0.28), (x, 0.23, z), DARK)
    m.cylinder(0.22, 0.26, (-0.6, 1.04, 0.05), IRON, "y", 12, 1.15, 0.05)
    m.ring(0.25, 0.025, (-0.6, 1.16, 0.05), IRON, "y", 14)
    for x, z in ((0.0, 0.2), (0.45, -0.22), (0.85, 0.18)):
        m.cylinder(0.1, 0.07, (x, 0.94, z), "plaster", "y", 12, 1.35)
        m.box((0.03, 0.02, 0.24), (x + 0.2, 0.915, z), OAK, bevel=0.005)
    return m


def stove():
    """La stufa di ghisa con il tubo, lo sportello acceso e gli stivali ad asciugare."""
    m = Model(317)
    m.box((1.5, 0.12, 1.1), (0, 0.06, 0), "ashlar", bevel=0.04)
    for x in (-0.28, 0.28):
        for z in (-0.22, 0.22):
            m.beam((x * 1.25, 0.12, z * 1.25), (x, 0.36, z), 0.08, 0.08, IRON)
    m.cylinder(0.4, 0.7, (0, 0.7, 0), IRON, "y", 12, 0.92, 0.04)
    for y in (0.37, 1.05):
        m.cylinder(0.45, 0.07, (0, y, 0), RUST, "y", 12, bevel=0.02)
    m.box((0.3, 0.24, 0.05), (0, 0.66, 0.4), RUST, bevel=0.015)
    for k in range(3):
        m.box((0.05, 0.16, 0.03), (-0.09 + k * 0.09, 0.66, 0.43), "glow", bevel=0.005)
    m.cylinder(0.11, 2.0, (0, 2.05, -0.1), IRON, "y", 10)
    for y in (1.6, 2.6):
        m.ring(0.12, 0.025, (0, y, -0.1), RUST, "y", 12)
    for x in (0.52, 0.68):
        m.box((0.13, 0.3, 0.14), (x, 0.3, 0.2), DARK, bevel=0.04)
        m.box((0.14, 0.11, 0.24), (x, 0.17, 0.26), DARK, bevel=0.04)
    return m


def coat_rack():
    """Attaccapanni a muro con i mantelli dei turni e una borsa."""
    m = Model(318)
    m.box((2.1, 0.14, 0.09), (0, 1.75, 0.05), OAK, bevel=0.025)
    for i, (x, cloth) in enumerate(((-0.65, "cloth_sage"), (0.0, "cloth_rust"), (0.65, "cloth_sage"))):
        m.cylinder(0.035, 0.18, (x, 1.75, 0.15), DARK, "z", 8)
        for row in range(7):
            wide = 0.2 + row * 0.055 - (0.06 if row == 6 else 0.0)
            for fold in (-1.0, 0.0, 1.0):
                m.box((wide * 0.4, 0.19, 0.07),
                      (x + fold * wide * 0.33, 1.66 - row * 0.165, 0.15 + 0.035 * (fold == 0)), cloth,
                      bevel=0.03, jitter=0.08)
    m.box((0.26, 0.3, 0.14), (0.98, 1.4, 0.13), DARK, bevel=0.06)
    m.beam((0.9, 1.52, 0.13), (0.98, 1.75, 0.08), 0.025, 0.025, "rope", bevel=0.005)
    return m


def barrel():
    """Botte cerchiata a doghe, panciuta."""
    m = Model(319)
    for k, (low, high, a, b) in enumerate(((0.0, 0.5, 0.34, 0.42), (0.5, 1.0, 0.42, 0.34))):
        m.cylinder(a, high - low, (0, (low + high) / 2, 0), OAK if k else DARK, "y", 14, b / a, 0.02)
    for y, r in ((0.09, 0.365), (0.33, 0.405), (0.68, 0.405), (0.92, 0.365)):
        m.ring(r, 0.022, (0, y, 0), IRON, "y", 16, 5)
    m.cylinder(0.3, 0.05, (0, 1.0, 0), DARK, "y", 14, bevel=0.01)
    return m


def crate():
    """Cassa inchiodata con le traverse."""
    m = Model(320)
    m.box((0.84, 0.74, 0.84), (0, 0.4, 0), OAK, bevel=0.02)
    for side in (-1.0, 1.0):
        for y in (0.07, 0.73):
            m.box((0.92, 0.11, 0.05), (0, y, side * 0.43), DARK, bevel=0.012)
            m.box((0.05, 0.11, 0.92), (side * 0.43, y, 0), DARK, bevel=0.012)
        for x in (-0.41, 0.41):
            m.box((0.11, 0.78, 0.05), (x, 0.4, side * 0.435), DARK, bevel=0.012)
        m.beam((-0.36, 0.1, side * 0.44), (0.36, 0.7, side * 0.44), 0.04, 0.09, DARK, bevel=0.01)
    return m


def rope_coil():
    m = Model(321)
    for k in range(5):
        m.ring(0.36 - 0.012 * k, 0.045, (0, 0.05 + 0.075 * k, 0), "rope", "y", 20, 6)
    m.beam((0.34, 0.06, 0.05), (0.7, 0.04, 0.3), 0.08, 0.07, "rope", bevel=0.025)
    return m


def bucket():
    m = Model(322)
    m.cylinder(0.2, 0.4, (0, 0.2, 0), DARK, "y", 12, 1.28, 0.02)
    for y, r in ((0.06, 0.215), (0.33, 0.252)):
        m.ring(r, 0.016, (0, y, 0), RUST, "y", 16, 5)
    m.ring(0.25, 0.014, (0, 0.42, 0), "rope", "z", 16, 5)
    return m


def brazier():
    """Braciere su treppiede, con le braci e le fiamme."""
    m = Model(323)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((math.sin(a) * 0.36, 0.0, math.cos(a) * 0.36), (math.sin(a) * 0.14, 1.0, math.cos(a) * 0.14),
               0.055, 0.055, IRON)
    m.ring(0.21, 0.022, (0, 0.45, 0), IRON, "y", 14)
    m.cylinder(0.2, 0.22, (0, 1.08, 0), RUST, "y", 14, 1.55, 0.03)
    m.ring(0.32, 0.03, (0, 1.2, 0), IRON, "y", 18)
    for k in range(9):
        at = (m.random.uniform(-0.16, 0.16), 0.0, m.random.uniform(-0.16, 0.16))
        high = m.random.uniform(0.14, 0.34)
        m.cylinder(0.07, 0.04 + high * 0.1, (at[0], 1.2, at[2]), "glow", "y", 6, 0.7)  # le braci: la fiamma è HearthFire
    return m


def wall_lantern():
    m = Model(324)
    m.box((0.14, 0.3, 0.05), (0, 0.0, 0.03), IRON, bevel=0.01)
    lantern(m, (0, 0.05, 0.0))
    return m


def shield():
    """Scudo ridipinto a muro: assi verdi, cerchio di ferro, umbone e serpente (tavola 310)."""
    m = Model(325)
    r = 0.52
    for i in range(7):
        x = -r + (i + 0.5) * 2 * r / 7
        high = 2 * math.sqrt(max(r * r - x * x, 0.02))
        m.box((2 * r / 7 - 0.008, high, 0.07), (x, 0, 0.05), "cloth_sage", bevel=0.012)
    m.ring(r, 0.04, (0, 0, 0.08), IRON, "z", 28, 6)
    serpent(m, [Vector((math.sin(k / 18 * math.tau) * 0.2, 0.34 - k / 18 * 0.68, 0.11)) for k in range(19)], 0.08)
    m.cylinder(0.11, 0.08, (0, 0, 0.13), RUST, "z", 12, 0.6, 0.02)
    return m


def hanging_banner():
    m = Model(326)
    banner(m, (0, 0, 0), 0.0, 1.2, 3.0)
    return m


def tally_board():
    """La lavagna dei turni: le tacche di gesso a gruppi di cinque."""
    m = Model(327)
    m.box((1.5, 0.95, 0.06), (0, 0, 0.04), DARK, bevel=0.015)
    for y in (-0.5, 0.5):
        m.box((1.62, 0.08, 0.09), (0, y, 0.05), OAK)
    for x in (-0.79, 0.79):
        m.box((0.08, 1.0, 0.09), (x, 0, 0.05), OAK)
    for row in range(3):
        for group in range(4 if row < 2 else 2):
            x, y = -0.58 + group * 0.36, 0.27 - row * 0.27
            for k in range(4):
                m.box((0.018, 0.17, 0.008), (x + k * 0.05, y, 0.075), "plaster", bevel=0.0)
            m.beam((x - 0.03, y - 0.05, 0.082), (x + 0.18, y + 0.05, 0.082), 0.015, 0.008, "plaster", bevel=0.0)
    m.beam((-0.55, 0.5, 0.05), (0, 0.78, 0.02), 0.02, 0.02, "rope", bevel=0.0)
    m.beam((0.55, 0.5, 0.05), (0, 0.78, 0.02), 0.02, 0.02, "rope", bevel=0.0)
    return m


def doorframe(width=4.0, high=3.4):
    """Il portale di una soglia: stipiti a conci, mensole e architrave di rovere."""
    m = Model(314)
    half = width / 2
    for side in (-1.0, 1.0):
        rows = int(high / 0.56)
        for row in range(rows):
            wide = 0.62 if row % 2 else 0.46
            stone(m, (wide, high / rows - 0.02, 0.85), (side * (half + wide / 2 - 0.14), (row + 0.5) * high / rows, 0),
                  None, row < 2)
        m.beam((side * (half - 0.14), high - 0.75, 0.0), (side * (half - 0.75), high - 0.05, 0.0), 0.7, 0.18, DARK)
    m.box((width + 1.1, 0.4, 0.9), (0, high + 0.19, 0), DARK, bevel=0.06)
    for x in (-half + 0.35, 0.0, half - 0.35):
        for side in (-1.0, 1.0):
            m.cylinder(0.06, 0.06, (x, high + 0.19, side * 0.47), IRON, "z", 8, bevel=0.01)
    return m


def truss(span, high):
    """La capriata di una campata: montanti, mensole, catena e saette (tavole 307 e 324).

    Lungo x per `span` metri, dal pavimento fino ad `high`; i montanti toccano i due muri.
    """
    m = Model(328 + int(span))
    half = span / 2
    for side in (-1.0, 1.0):
        x = side * (half - 0.14)
        m.box((0.28, high, 0.32), (x, high / 2, 0), DARK, bevel=0.045)
        m.box((0.5, 0.45, 0.6), (side * (half - 0.2), 0.22, 0), "ashlar_moss", bevel=0.08)
        # La saetta curva, a tre tratti.
        reach = min(span * 0.24, 2.2)
        curve = [(x, high - 1.9, 0), (x - side * reach * 0.22, high - 1.05, 0),
                 (x - side * reach * 0.58, high - 0.52, 0), (x - side * reach, high - 0.3, 0)]
        for a, b in zip(curve, curve[1:]):
            m.beam(a, b, 0.22, 0.2, DARK, bevel=0.035)
    m.box((span - 0.1, 0.32, 0.3), (0, high - 0.17, 0), DARK, bevel=0.045)
    return m


def pillar(high=4.0):
    m = Model(329)
    m.box((1.1, 0.35, 1.1), (0, 0.17, 0), "ashlar_moss", bevel=0.09)
    rows = int((high - 0.7) / 0.6)
    for row in range(rows):
        m.cylinder(0.42 if row % 2 else 0.45, (high - 0.7) / rows - 0.02, (0, 0.35 + (row + 0.5) * (high - 0.7) / rows, 0),
                   "ashlar_moss" if row < 1 else "ashlar", "y", 10, bevel=0.05)
    m.box((1.15, 0.35, 1.15), (0, high - 0.17, 0), "ashlar", bevel=0.09)
    return m


def grate():
    """La grata tonda del pozzo, sul suo cordolo di pietra."""
    m = Model(330)
    for i in range(20):
        a = math.tau * (i + 0.5) / 20
        stone(m, (0.56, 0.3, 0.5), (math.sin(a) * 1.75, 0.15, math.cos(a) * 1.75), turn(a), i % 3 == 0)
    for i in range(-4, 5):
        x = i * 0.34
        reach = math.sqrt(max(1.55 ** 2 - x * x, 0.0))
        m.beam((x, 0.1, -reach), (x, 0.1, reach), 0.07, 0.07, IRON)
        m.beam((-reach, 0.15, x), (reach, 0.15, x), 0.07, 0.07, RUST)
    return m


def trough():
    m = Model(331)
    m.box((2.4, 0.2, 0.9), (0, 0.2, 0), "ashlar_moss", bevel=0.06)
    for z in (-0.38, 0.38):
        m.box((2.4, 0.45, 0.16), (0, 0.5, z), "ashlar", bevel=0.06)
    for x in (-1.12, 1.12):
        m.box((0.16, 0.45, 0.62), (x, 0.5, 0), "ashlar", bevel=0.05)
    m.box((2.1, 0.03, 0.62), (0, 0.62, 0), "pool", bevel=0.0)
    return m


def steps_door():
    """La porta di quercia ad arco, chiusa: per i passaggi che non si aprono."""
    m = Model(332)
    arch(m, (0, 0, 0), 1.8, 1.7, 0.6, 0.0, 0.45, "plank")
    return m


def brake_pin():
    """Il perno del freno: il ceppo ferrato con il piolo di rovere, da spezzare con la pertica."""
    m = Model(333)
    m.box((0.8, 0.3, 0.8), (0, 0.15, 0), "ashlar", bevel=0.06)
    m.box((0.34, 0.9, 0.34), (0, 0.75, 0), DARK, bevel=0.05)
    m.beam((-0.55, 1.12, 0), (0.55, 1.34, 0), 0.16, 0.16, OAK, bevel=0.04)
    for y in (0.45, 1.0):
        m.box((0.4, 0.09, 0.4), (0, y, 0), IRON, bevel=0.015)
    m.ring(0.13, 0.03, (0, 1.45, 0), RUST, "z", 12)
    return m


def float_bucket():
    """Un secchio grande della catena, rovesciato a galla: ci si sale sopra."""
    m = Model(334)
    m.cylinder(0.82, 0.5, (0, 0.25, 0), DARK, "y", 14, 0.9, 0.03)
    for y, r in ((0.08, 0.83), (0.4, 0.77)):
        m.ring(r, 0.035, (0, y, 0), IRON, "y", 20, 5)
    for i in range(5):
        m.box((0.27, 0.06, 1.3 - abs(i - 2) * 0.18), (-0.56 + i * 0.28, 0.52, 0), OAK, bevel=0.015)
    return m


def great_sluice():
    """La grande chiusa della Gola: paratoia di rovere e ferro tra due pile, argano e catene."""
    m = Model(335)
    for side in (-1.0, 1.0):
        for row in range(14):
            stone(m, (1.3 if row % 2 else 1.1, 0.6, 1.4), (side * 5.0, 0.3 + row * 0.62, 0), None, row < 6)
    for i in range(20):
        m.box((0.43, 6.6, 0.3), (-4.18 + i * 0.44, 3.3, 0), DARK if i % 3 else OAK, bevel=0.02)
    for y in (0.6, 2.6, 4.6, 6.2):
        m.box((8.9, 0.28, 0.14), (0, y, 0.2), IRON, bevel=0.03)
        for i in range(22):
            m.cylinder(0.06, 0.08, (-4.2 + i * 0.4, y, 0.29), RUST, "z", 6, bevel=0.01)
    m.box((11.6, 0.6, 1.1), (0, 8.7, 0), DARK, bevel=0.09)
    m.cylinder(0.3, 9.0, (0, 7.9, 0.45), OAK, "x", 12, bevel=0.04)
    for x in (-3.4, 3.4):
        m.ring(1.0, 0.09, (x, 7.9, 0.75), IRON, "z", 24, 6)
        for k in range(6):
            a = math.tau * k / 6
            m.beam((x, 7.9, 0.75), (x + math.cos(a) * 1.0, 7.9 + math.sin(a) * 1.0, 0.75), 0.1, 0.1, OAK)
        for k in range(9):
            m.ring(0.13, 0.035, (x * 0.6, 7.6 - k * 0.22, 0.45), IRON, "z" if k % 2 else "x", 10, 5)
    serpent(m, [Vector((math.sin(k / 40 * math.tau * 2) * 0.55, 6.2 - k / 40 * 4.6, 0.36)) for k in range(41)], 0.3)
    return m


ALL = {
    "brake_pin": brake_pin, "float_bucket": float_bucket, "great_sluice": great_sluice,
    "bunk": bunk, "table": table, "stove": stove, "coat_rack": coat_rack, "barrel": barrel,
    "crate": crate, "rope_coil": rope_coil, "bucket": bucket, "brazier": brazier,
    "wall_lantern": wall_lantern, "shield": shield, "banner": hanging_banner,
    "tally_board": tally_board, "doorframe": doorframe, "pillar": pillar, "grate": grate,
    "trough": trough, "door": steps_door,
    "truss_7": lambda: truss(6.4, 4.0), "truss_volte": lambda: truss(7.4, 4.0),
    "truss_10": lambda: truss(9.4, 4.0), "truss_hall": lambda: truss(11.4, 7.5),
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
