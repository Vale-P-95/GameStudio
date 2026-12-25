"""La Scala bagnata (con la rampa alla ruota) e la salita al camino come un pozzo profondo e
bagnato (tavole 306 e 314): pianerottoli e nicchie sopra la testa, archi a più quote, veli d'acqua,
tubi, catene, tacche spente e irregolari, colature e muschio. Solo scena: niente collisioni.

Uso:  python tools/blender/sentina_scala.py [uscita] [nomi...]
Coordinate come in Godot, metri. Nei modelli di muro x corre lungo il muro, z esce dalla parete
(z = 0) e y è la quota di gioco: si posano a y = 0. Fino a QUOTA_TESTA sopra la rampa niente sporge
più di SPORGE_BASSO, così restano almeno 2,8 m liberi.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_model
from sentina_model import Model, Matrix, Vector
from sentina_rooms_west import path, rope

sentina_model.TILE.update({"moss": 3.0, "ivy": 1.0})

OAK, DARK, IRON, RUST = "wood_salt", "wood_salt_scuro", "iron_worn_nero", "iron_worn_ruggine"
STONE, MOSSY = "ashlar", "ashlar_moss"
QUOTA_TESTA = 2.6
SPORGE_BASSO = 0.2
# Righe delle piene: (superficie, quota relativa, altezza). Verde, ocra, viola, salvia.
BANDS = (("wood_salt_muschio", 0.0, 0.13), ("cloth_rust", 0.5, 0.22), ("rock", 1.25, 0.3),
         ("cloth_sage", 1.85, 0.11), ("wood_salt_muschio", 2.55, 0.1))


class Muro(Model):
    """Come Model, ma i pezzi sottili non si smussano: non si vede e costa triangoli."""

    def box(self, size, at, surface, basis=None, bevel=0.03, jitter=0.0):
        super().box(size, at, surface, basis, 0.0 if min(size) < 0.105 else bevel, jitter)


# ---------------------------------------------------------------- pelle del muro

def flat(m, points, z, surface):
    """Una macchia piatta appoggiata al muro: poligono nel piano xy, a distanza z."""
    index = m.slot(surface)
    verts = [m.mesh.verts.new((x, y, z)) for x, y in points]
    face = m.mesh.faces.new(verts)
    face.material_index = index
    tile = sentina_model.TILE[surface]
    for loop, (x, y) in zip(face.loops, points):
        loop[m.uv].uv = (x / tile, y / tile)


def blot(m, x, y, rx, ry, surface, z=0.006, parts=9):
    r = m.random
    pts = []
    for k in range(parts):
        a = math.tau * k / parts
        s = r.uniform(0.55, 1.15)
        pts.append((x + math.cos(a) * rx * s, y + math.sin(a) * ry * s))
    flat(m, pts, z, surface)


def streak(m, x, top, length, width, surface, z=0.007):
    """Colatura che scende e si assottiglia."""
    r = m.random
    parts = 5
    left, right = [], []
    for k in range(parts + 1):
        t = k / parts
        w = width * (1.0 - 0.8 * t) * r.uniform(0.7, 1.2) / 2
        cx = x + r.uniform(-0.03, 0.03)
        left.append((cx - w, top - length * t))
        right.append((cx + w, top - length * t))
    flat(m, left + right[::-1], z, surface)


def bands(m, x0, x1, floor, levels, top):
    """Righe delle piene rotte e sbiadite: tratti di lunghezza diversa, con vuoti."""
    r = m.random
    for base in levels:
        for i, (look, dy, high) in enumerate(BANDS):
            x = x0
            while x < x1 - 0.05:
                wide = min(r.uniform(0.3, 0.8), x1 - x)
                y = base + dy + math.sin(x * 0.9 + i) * 0.04 + r.uniform(-0.015, 0.015)
                h = high * r.uniform(0.55, 1.1)
                if y < top and y - h / 2 > floor(x + wide / 2) + 0.1 and r.random() < 0.78:
                    edge = lambda: r.uniform(-0.035, 0.035)
                    flat(m, [(x, y - h / 2 + edge()), (x + wide, y - h / 2 + edge()),
                             (x + wide, y + h / 2 + edge()), (x, y + h / 2 + edge())],
                         0.003 + 0.0002 * i, look)
                x += wide + (r.uniform(0.0, 0.3) if r.random() < 0.25 else 0.0)


def stroke(m, x, y, width, height, turn, surface, z=0.01):
    """Una tacca graffiata: un quadrilatero piatto storto."""
    c, s = math.cos(turn), math.sin(turn)
    corners = ((-width, -height), (width, -height), (width, height), (-width, height))
    flat(m, [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in corners], z, surface)


def tallies(m, x0, x1, floor, top, density=0.75, reach=5.2):
    """Tacche dei turni graffiate da mani diverse: grappoli storti, spenti, con molti vuoti."""
    r = m.random
    y = min(floor(x0), floor(x1)) + 0.7
    while y < top:
        x = x0 + r.uniform(0.05, 0.4)
        while x < x1 - 0.35:
            size = r.uniform(0.65, 1.05)
            yy = y + r.uniform(-0.09, 0.09)
            # I vuoti vengono a macchie, non a caso concio per concio.
            patch = math.sin(x * 1.7 + yy * 0.6) + math.sin(x * 0.55 - yy * 1.9)
            if (floor(x + 0.1) + 0.45 < yy < floor(x) + reach and patch > -0.45
                    and r.random() < density):
                look = "plaster" if r.random() < 0.2 else ("rope" if r.random() < 0.25 else STONE)
                tilt = r.uniform(-0.12, 0.12)
                count = 4 if r.random() < 0.65 else r.randint(1, 3)
                for k in range(count):
                    stroke(m, x + k * 0.045 * size, yy + tilt * k * 0.04 + r.uniform(-0.015, 0.015),
                           0.016 * size, r.uniform(0.12, 0.19) * size, tilt + r.uniform(-0.09, 0.09), look)
                if count == 4 and r.random() < 0.75:
                    # La quinta tacca, di traverso sulle altre quattro.
                    stroke(m, x + 0.07 * size, yy, 0.012 * size, 0.23 * size, -1.15, look, 0.012)
            x += r.uniform(0.27, 0.48)
        y += r.uniform(0.3, 0.42)


def grime(m, x0, x1, floor, top, amount=1.0):
    """Colature d'acqua e ruggine, macchie di muschio e conci sporgenti."""
    r = m.random
    length = x1 - x0
    for _ in range(int(length * 2.0 * amount)):
        x = r.uniform(x0 + 0.2, x1 - 0.2)
        y = r.uniform(floor(x) + 1.0, top)
        look = r.choice(("wood_salt_muschio", "wood_salt_muschio", "moss", "rock", RUST))
        streak(m, x, y, min(r.uniform(0.5, 2.2), y - floor(x) - 0.1), r.uniform(0.07, 0.24), look,
               0.005 + r.random() * 0.002)
    for _ in range(int(length * 1.8 * amount)):
        x = r.uniform(x0 + 0.3, x1 - 0.3)
        # Il muschio si raccoglie al piede del muro e sotto il soffitto.
        y = floor(x) + r.uniform(0.0, 0.5) if r.random() < 0.55 else top - r.uniform(0.0, 1.4)
        blot(m, x, y, r.uniform(0.12, 0.38), r.uniform(0.07, 0.2), "moss", 0.012 + r.random() * 0.004)
    for _ in range(int(length * 0.8)):
        x = r.uniform(x0 + 0.3, x1 - 0.3)
        y = r.uniform(floor(x) + 0.1, top)
        deep = 0.07 if y < floor(x) + QUOTA_TESTA else r.uniform(0.07, 0.14)
        m.box((r.uniform(0.3, 0.62), r.uniform(0.12, 0.26), deep), (x, y, deep / 2 - 0.02),
              MOSSY if r.random() < 0.45 else STONE, bevel=0.03, jitter=0.05)


def course(m, x0, x1, y, floor):
    """Il marcapiano: conci a filo che segnano un livello del pozzo."""
    x = x0
    while x < x1 - 0.1:
        wide = min(m.random.uniform(0.5, 0.95), x1 - x)
        if y > floor(x) + 0.4 and m.random.random() < 0.93:
            deep = 0.12 if y < floor(x) + QUOTA_TESTA else 0.19
            m.box((wide - 0.02, 0.17, deep), (x + wide / 2, y, deep / 2 - 0.01), MOSSY if m.random.random() < 0.4 else STONE,
                  bevel=0.035, jitter=0.04)
            if m.random.random() < 0.35:
                m.box((wide * 0.6, 0.05, deep), (x + wide / 2, y + 0.1, deep / 2), "moss", bevel=0.022)
        x += wide


# ---------------------------------------------------------------- architettura sopra la testa

def card(m, at, size, surface="ivy"):
    """Un ciuffo d'edera dipinto, appeso: cartoncino verticale con la cima in `at`."""
    index = m.slot(surface)
    x, y, z = at
    w, h = size
    pts = ((x - w / 2, y - h, z), (x + w / 2, y - h, z), (x + w / 2, y, z), (x - w / 2, y, z))
    face = m.mesh.faces.new([m.mesh.verts.new(p) for p in pts])
    face.material_index = index
    for loop, uv in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[m.uv].uv = uv


def lamp(m, x, y, z=0.14):
    """Lanterna piccola a muro: solo il vetro acceso, senza luce vera."""
    m.beam((x, y + 0.26, 0.0), (x, y + 0.24, z), 0.03, 0.04, IRON, bevel=0.0)
    m.box((0.11, 0.17, 0.11), (x, y + 0.08, z), "glow", bevel=0.015)
    for dy, s in ((0.19, 0.18), (-0.02, 0.15)):
        m.box((s, 0.035, s), (x, y + dy, z), IRON, bevel=0.008)
    for dx in (-0.062, 0.062):
        m.box((0.018, 0.19, 0.018), (x + dx, y + 0.085, z + 0.062), IRON, bevel=0.0)


def archway(m, x, y, width, spring, door=False, lit=False, depth=0.18):
    """Vano cieco ad arco con la soglia in y: conci, buio dietro, eventuale porta o lanterna."""
    half = width / 2
    ring = 0.2
    # Il buio del vano.
    pts = [(x - half, y), (x + half, y)]
    for k in range(9):
        a = math.pi * k / 8
        pts.append((x + math.cos(a) * half, y + spring + math.sin(a) * half))
    flat(m, pts, 0.022, "dark")
    for side in (-1.0, 1.0):
        rows = max(int(spring / 0.34), 1)
        for i in range(rows):
            wide = ring * (1.25 if i % 2 else 0.95)
            m.box((wide, spring / rows - 0.015, depth), (x + side * (half + wide / 2 - 0.02), y + (i + 0.5) * spring / rows,
                  depth / 2), MOSSY if i == 0 else STONE, bevel=0.035)
    count = 9
    for i in range(count):
        a = math.pi * (i + 0.5) / count
        radius = half + ring / 2 - 0.02
        deep = depth + (0.05 if i == count // 2 else 0.0)
        m.box((ring + (0.06 if i == count // 2 else 0.0), math.pi * radius / count - 0.012, deep),
              (x + math.cos(a) * radius, y + spring + math.sin(a) * radius, deep / 2),
              STONE if i % 3 else MOSSY, Matrix.Rotation(a, 3, "Z"), bevel=0.03)
    m.box((width + ring * 2 + 0.12, 0.11, depth + 0.07), (x, y - 0.05, (depth + 0.07) / 2), STONE, bevel=0.03)
    if door:
        planks = max(int(width / 0.19), 3)
        for i in range(planks):
            px = x - half + (i + 0.5) * width / planks
            high = spring + math.sqrt(max(half ** 2 - (px - x) ** 2, 0.0)) - 0.05
            m.box((width / planks - 0.012, high, 0.04), (px, y + high / 2, 0.045), DARK, bevel=0.008)
        for dy in (0.3, spring - 0.05):
            m.box((width - 0.06, 0.055, 0.025), (x, y + dy, 0.078), IRON, bevel=0.006)
        m.ring(0.06, 0.012, (x + half * 0.45, y + spring * 0.55, 0.095), RUST, "z", 8, 4)
    if lit:
        lamp(m, x + (half * 0.5 if door else 0.0), y + spring - 0.15, 0.16)
    blot(m, x - half - 0.1, y + spring + half, 0.25, 0.14, "moss", depth + 0.03)


def bracket(m, x, y, deep):
    """Saetta curva sotto un pianerottolo."""
    m.box((0.14, 0.72, 0.09), (x, y - 0.42, 0.045), DARK, bevel=0.022)
    path(m, [(x, y - 0.74, 0.08), (x, y - 0.4, deep * 0.3), (x, y - 0.2, deep * 0.78)], 0.1, 0.11, OAK, bevel=0.022)
    m.box((0.12, 0.1, deep), (x, y - 0.17, deep / 2), DARK, bevel=0.02)


def hanging_moss(m, x, y, z, width, length=0.7):
    r = m.random
    for _ in range(max(int(width * 2.4), 1)):
        card(m, (x + r.uniform(-width / 2, width / 2), y + 0.02, z + r.uniform(0.0, 0.035)),
             (r.uniform(0.3, 0.55), r.uniform(0.3, length)))


def landing(m, x0, x1, y, deep=0.78, rail=True):
    """Pianerottolo di lastre su mensole, con paletti, corda e muschio che pende dal ciglio."""
    r = m.random
    x = x0
    while x < x1 - 0.05:
        wide = min(r.uniform(0.45, 0.75), x1 - x)
        m.box((wide - 0.015, 0.16, deep + r.uniform(-0.04, 0.05)), (x + wide / 2, y - 0.08, deep / 2),
              MOSSY if r.random() < 0.5 else STONE, bevel=0.03)
        x += wide
    count = max(int((x1 - x0) / 1.1), 1)
    for i in range(count + 1):
        bracket(m, x0 + 0.15 + (x1 - x0 - 0.3) * i / count, y - 0.04, deep)
    for _ in range(int((x1 - x0) * 2)):
        m.box((r.uniform(0.15, 0.4), 0.035, r.uniform(0.07, 0.18)), (r.uniform(x0 + 0.2, x1 - 0.2), y + 0.008,
              deep - r.uniform(0.0, 0.16)), "moss", bevel=0.016)
    hanging_moss(m, (x0 + x1) / 2, y - 0.14, deep + 0.015, x1 - x0 - 0.2, 0.65)
    if rail:
        posts = max(int((x1 - x0) / 0.85), 1)
        tops = []
        for i in range(posts + 1):
            px = x0 + 0.09 + (x1 - x0 - 0.18) * i / posts
            m.cylinder(0.05, 0.72, (px, y + 0.34, deep - 0.09), DARK, "y", 7, 0.85, 0.01)
            m.ring(0.052, 0.014, (px, y + 0.6, deep - 0.09), "rope", "y", 7, 3)
            tops.append((px, y + 0.62, deep - 0.09))
        for a, b in zip(tops, tops[1:]):
            rope(m, a, b, 0.09, 0.03, 4)


def side_stair(m, x0, y0, x1, y1, deep=0.55):
    """Scaletta di pietra che sale lungo il muro, da un pianerottolo all'altro, col corrimano."""
    steps = max(int(abs(y1 - y0) / 0.17), 3)
    wide = (x1 - x0) / steps
    for i in range(steps):
        x = x0 + (i + 0.5) * wide
        y = y0 + (y1 - y0) * (i + 1) / steps
        m.box((abs(wide) + 0.03, 0.2, deep), (x, y - 0.1, deep / 2), STONE, bevel=0.022)
    path(m, [(x0, y0 - 0.32, deep * 0.5), (x1, y1 - 0.32, deep * 0.5)], 0.2, deep * 0.9, MOSSY, bevel=0.035)
    pts = []
    for i in range(4):
        t = i / 3
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        m.cylinder(0.035, 0.66, (x, y + 0.32, deep - 0.06), DARK, "y", 6, bevel=0.008)
        pts.append((x, y + 0.62, deep - 0.06))
    for a, b in zip(pts, pts[1:]):
        rope(m, a, b, 0.06, 0.025, 3)


def pipe(m, points, radius=0.075):
    """Tubo di ferro a gomiti, con flange e zanche al muro."""
    for i, (a, b) in enumerate(zip(points, points[1:])):
        a, b = Vector(a), Vector(b)
        run = b - a
        axis = max(range(3), key=lambda k: abs(run[k]))
        look = RUST if i % 2 else IRON
        if abs(run[axis]) > 0.985 * run.length:
            m.cylinder(radius, run.length, (a + b) / 2, look, "xyz"[axis], 9, bevel=0.0)
        else:
            m.beam(a, b, radius * 1.8, radius * 1.8, look, bevel=radius * 0.6)
        count = max(int(run.length / 1.3), 1)
        for k in range(count):
            p = a.lerp(b, (k + 0.5) / count)
            m.cylinder(radius * 1.35, 0.07, p, IRON, "xyz"[axis], 9, bevel=0.008)
    for p in points[1:-1]:
        m.box((radius * 2.5,) * 3, p, RUST, bevel=radius * 0.8)


def chain(m, x, top, length, z=0.13):
    m.box((0.16, 0.16, 0.05), (x, top, 0.025), IRON, bevel=0.012)
    m.beam((x, top, 0.02), (x, top, z), 0.05, 0.05, IRON, bevel=0.008)
    links = int(length / 0.115)
    for k in range(links):
        m.ring(0.07, 0.018, (x, top - 0.06 - k * 0.115, z), RUST if k % 5 == 0 else IRON, "z" if k % 2 else "x", 5, 3)
    end = top - 0.06 - links * 0.115
    path(m, [(x, end, z), (x, end - 0.18, z), (x + 0.1, end - 0.23, z), (x + 0.14, end - 0.13, z)],
         0.035, 0.035, RUST, 0.008)


def spout(m, x, y, deep=0.34):
    """Doccione di pietra da cui esce l'acqua."""
    m.box((0.5, 0.42, 0.1), (x, y + 0.06, 0.05), MOSSY, bevel=0.035)
    flat(m, [(x - 0.11, y - 0.02), (x + 0.11, y - 0.02), (x + 0.11, y + 0.19), (x - 0.11, y + 0.19)], 0.104, "dark")
    m.box((0.32, 0.07, deep), (x, y - 0.06, deep / 2), STONE, bevel=0.018)
    for side in (-1.0, 1.0):
        m.box((0.06, 0.1, deep), (x + side * 0.14, y, deep / 2), STONE, bevel=0.018)
    hanging_moss(m, x, y - 0.09, deep - 0.05, 0.3, 0.5)


def fall(m, x, top, bottom, width, z0, z1):
    """Velo d'acqua: fili di larghezza diversa che scendono incurvandosi da z0 (in alto) a z1."""
    r = m.random
    strands = max(int(width / 0.06), 3)
    parts = 6
    for s in range(strands):
        px = x - width / 2 + (s + 0.5) * width / strands + r.uniform(-0.012, 0.012)
        w = r.uniform(0.018, 0.052)
        low = bottom + (r.uniform(0.0, 0.5) if r.random() < 0.2 else 0.0)
        rows = []
        for k in range(parts + 1):
            t = k / parts
            y = top + (low - top) * t
            z = z0 + (z1 - z0) * min(t * 2.6, 1.0) ** 0.6 + r.uniform(-0.012, 0.012)
            half = w * (1.0 - 0.3 * t) / 2
            rows.append((m.mesh.verts.new((px - half, y, z)), m.mesh.verts.new((px + half, y, z))))
        index = m.slot("water")
        for a, b in zip(rows, rows[1:]):
            face = m.mesh.faces.new((a[0], b[0], b[1], a[1]))
            face.material_index = index
            for loop in face.loops:
                loop[m.uv].uv = (loop.vert.co.x / 2.0, loop.vert.co.y / 2.0)
    # Spruzzi dove batte.
    for _ in range(int(width * 24)):
        s = r.uniform(0.018, 0.045)
        m.box((s, s * r.uniform(0.6, 2.2), s), (x + r.uniform(-width * 0.75, width * 0.75),
              bottom + r.uniform(0.0, 0.22), z1 + r.uniform(-0.07, 0.07)), "water", bevel=0.0)


def puddle(m, x, y, z, rx, rz):
    m.box((rx * 2, 0.012, rz * 2), (x, y + 0.012, z), "water", bevel=0.005)


def basin(m, x, y, width, deep):
    """Vasca bassa sul pianerottolo, piena fino all'orlo."""
    m.box((width, 0.06, deep), (x, y + 0.03, deep / 2), STONE, bevel=0.015)
    for z in (0.05, deep - 0.05):
        m.box((width, 0.2, 0.09), (x, y + 0.1, z), MOSSY, bevel=0.025)
    for side in (-1.0, 1.0):
        m.box((0.09, 0.2, deep), (x + side * (width - 0.09) / 2, y + 0.1, deep / 2), STONE, bevel=0.025)
    puddle(m, x, y + 0.16, deep / 2, width / 2 - 0.08, deep / 2 - 0.09)


def bucket(m, x, y, z):
    m.cylinder(0.13, 0.27, (x, y + 0.135, z), OAK, "y", 10, 1.18, 0.012)
    for dy in (0.07, 0.21):
        m.ring(0.148, 0.011, (x, y + dy, z), IRON, "y", 10, 4)


def cloth(m, x, y, z, width, length):
    """Un sacco o un panno bagnato steso sul ciglio."""
    for i in range(4):
        w = width / 4
        m.box((w + 0.012, length * m.random.uniform(0.75, 1.05), 0.035),
              (x + (i - 1.5) * w, y - length / 2, z + 0.02 * (i % 2)), "cloth_rust", bevel=0.015)
    m.box((width, 0.045, 0.2), (x, y + 0.015, z - 0.08), "cloth_rust", bevel=0.02)


# ---------------------------------------------------------------- scala bagnata

def floor_north(x):
    return 4.2 - 0.3 * x


def floor_south(x):
    return 4.2 + 0.3 * x


def skin(m, x0, x1, floor, top, levels, density=0.6):
    bands(m, x0, x1, floor, levels, top)
    tallies(m, x0, x1, floor, top - 0.5, density)
    grime(m, x0, x1, floor, top)


def wall_north():
    """Muro nord (z = 9,8): x locale = x di gioco + 32; la rampa scende verso +x."""
    m = Muro(6101)
    skin(m, -5.95, 5.95, floor_north, 11.0, (2.75, 6.2, 8.9), 0.8)
    course(m, -6.0, -3.2, 8.9, floor_north)
    course(m, -2.8, 3.2, 8.15, floor_north)
    course(m, -6.0, 6.0, 10.55, floor_north)
    # La galleria alta dal lato dell'ingresso.
    landing(m, -5.95, -3.25, 9.05, 0.6)
    archway(m, -4.6, 9.05, 0.8, 0.75, door=False, lit=True)
    # Il vano alto a metà pozzo, più a fondo del resto.
    archway(m, -1.35, 8.25, 1.1, 0.9, lit=False, depth=0.24)
    for k in range(5):
        m.box((0.03, 1.25, 0.03), (-1.79 + k * 0.22, 8.9, 0.15), IRON, bevel=0.0)
    # Il pianerottolo del velo d'acqua, con la porta chiusa.
    landing(m, 0.45, 3.15, 6.55, 0.85)
    archway(m, 2.35, 6.55, 0.85, 0.95, door=True, lit=True)
    spout(m, 1.05, 10.0, 0.36)
    fall(m, 1.05, 9.95, 6.6, 0.42, 0.34, 0.56)
    puddle(m, 1.05, 6.55, 0.55, 0.45, 0.24)
    # L'acqua tracima e scende a filo del muro fino alla rampa.
    fall(m, 0.33, 6.45, 3.95, 0.24, 0.16, 0.05)
    streak(m, 1.0, 9.8, 3.1, 0.8, "wood_salt_muschio", 0.008)
    streak(m, 0.35, 6.4, 2.5, 0.55, "wood_salt_muschio", 0.0085)
    # Il pianerottolo basso sopra la porta verso il dormitorio.
    landing(m, 3.65, 5.9, 5.75, 0.7)
    archway(m, 4.7, 5.75, 0.85, 0.9, lit=False)
    bucket(m, 5.55, 5.75, 0.36)
    cloth(m, 4.0, 5.76, 0.72, 0.42, 0.6)
    archway(m, 4.85, 8.55, 0.65, 0.6, lit=True)
    # Tubi e catene.
    pipe(m, [(-6.0, 10.25, 0.14), (-2.55, 10.25, 0.14), (-2.55, 7.9, 0.14), (-2.3, 7.9, 0.14),
             (-2.3, 4.85, 0.11)])
    pipe(m, [(2.9, 10.3, 0.13), (3.9, 10.3, 0.13), (3.9, 7.6, 0.13), (6.0, 7.6, 0.13)], 0.065)
    chain(m, -0.35, 10.4, 2.4)
    chain(m, 3.62, 9.7, 2.6, 0.2)
    for x, y, w in ((-4.6, 10.55, 1.6), (-1.3, 10.6, 1.2), (2.2, 8.1, 0.9), (5.2, 10.5, 1.0)):
        hanging_moss(m, x, y, 0.22, w, 0.9)
    return m


def wall_south():
    """Muro sud (z = 13,2, voltato di 180): x locale = -(x di gioco + 32); la rampa sale verso +x."""
    m = Muro(6102)
    skin(m, -5.95, 5.95, floor_south, 11.0, (2.9, 6.35, 8.85), 0.75)
    course(m, -6.0, -3.6, 8.3, floor_south)
    course(m, -3.2, 0.9, 9.0, floor_south)
    course(m, -6.0, 6.0, 10.55, floor_south)
    # La scala di servizio che sale di pianerottolo in pianerottolo.
    landing(m, -5.95, -4.35, 5.5, 0.8)
    archway(m, -5.15, 5.5, 0.8, 0.95, door=True, lit=True)
    side_stair(m, -4.35, 5.5, -2.55, 6.65)
    landing(m, -2.55, -0.75, 6.65, 0.75)
    archway(m, -1.65, 6.65, 0.8, 0.9, lit=False)
    bucket(m, -2.3, 6.65, 0.4)
    side_stair(m, -0.75, 6.65, 1.25, 7.95)
    landing(m, 1.25, 2.75, 7.95, 0.65)
    archway(m, 2.05, 7.95, 0.75, 0.85, door=True, lit=False)
    # La galleria alta verso l'ingresso.
    landing(m, 3.25, 5.9, 9.15, 0.6)
    archway(m, 4.55, 9.15, 0.75, 0.7, lit=True)
    # Il secondo velo: dal doccione alto alla vasca del primo pianerottolo.
    spout(m, -4.75, 9.45, 0.32)
    fall(m, -4.75, 9.4, 5.72, 0.3, 0.3, 0.46)
    basin(m, -4.7, 5.5, 0.85, 0.72)
    fall(m, -4.45, 5.42, 3.0, 0.18, 0.82, 0.86)
    streak(m, -4.75, 9.2, 3.4, 0.7, "wood_salt_muschio", 0.008)
    pipe(m, [(-6.0, 9.9, 0.13), (-4.2, 9.9, 0.13), (-4.2, 9.35, 0.13), (-1.0, 9.35, 0.13),
             (-1.0, 10.25, 0.13), (6.0, 10.25, 0.13)], 0.065)
    pipe(m, [(0.35, 10.2, 0.13), (0.35, 8.4, 0.13), (0.55, 8.4, 0.13), (0.55, 4.45, 0.11)], 0.06)
    chain(m, -3.75, 8.2, 2.1)
    chain(m, -0.4, 10.1, 2.4, 0.2)
    chain(m, 3.45, 8.8, 1.7)
    for x, y, w in ((-5.0, 8.3, 1.2), (-1.7, 9.0, 1.4), (1.6, 10.55, 1.3), (4.6, 10.55, 1.4)):
        hanging_moss(m, x, y, 0.22, w, 0.9)
    return m


def end_east():
    """Il fondo del pozzo sopra la porta del dormitorio (x = -26,3, voltato di -90): ballatoio e archi."""
    m = Muro(6103)
    r = m.random
    for base in (6.75, 8.6):
        bands(m, -1.7, 1.7, lambda x: 5.6, (base,), 11.0)
    tallies(m, -1.7, 1.7, lambda x: 5.6, 10.2, 0.5)
    for _ in range(12):
        x = r.uniform(-1.55, 1.55)
        streak(m, x, r.uniform(8.0, 11.0), r.uniform(0.6, 2.2), r.uniform(0.08, 0.24),
               r.choice(("wood_salt_muschio", "moss", "rock")))
    course(m, -1.7, 1.7, 9.95, lambda x: 5.6)
    landing(m, -1.68, 1.68, 6.45, 0.62)
    for x in (-1.05, 1.05):
        archway(m, x, 6.45, 0.62, 1.05, lit=True, depth=0.2)
    hanging_moss(m, 0.0, 9.9, 0.2, 2.8, 0.8)
    for x in (-1.6, 1.6):
        m.box((0.2, 5.0, 0.14), (x, 8.5, 0.07), STONE, bevel=0.045)
        m.box((0.32, 0.2, 0.24), (x, 10.1, 0.12), MOSSY, bevel=0.05)
    return m


def high():
    """In alto, sopra tutto: travi longitudinali, travetti e un arco di conci a metà pozzo."""
    m = Muro(6104)
    for z in (-1.57, 1.57):
        m.box((12.0, 0.24, 0.2), (0, 10.78, z), DARK, bevel=0.035)
    for x in (-5.0, -1.6, 1.9, 5.2):
        m.box((0.18, 0.2, 3.4), (x, 10.9, 0), OAK, bevel=0.035)
    # L'arco trasversale.
    count = 13
    points = [Vector((0.35, 8.7 + math.sin(math.pi * i / count) * 1.85, -math.cos(math.pi * i / count) * 1.62))
              for i in range(count + 1)]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        m.beam(a, b + (b - a) * 0.04, 0.42, 0.34, STONE if i % 3 else MOSSY, bevel=0.05)
    for side in (-1.0, 1.0):
        m.box((0.55, 0.22, 0.34), (0.35, 8.62, side * 1.52), STONE, bevel=0.05)
        bracket_z = side * 1.62
        path(m, [(0.35, 7.8, bracket_z), (0.35, 8.25, side * 1.5), (0.35, 8.55, side * 1.42)], 0.24, 0.2, STONE, 0.04)
    for z in (-0.85, 0.3, 1.0):
        card(m, (0.35, 10.3 - abs(z) * 0.35, z), (0.5, m.random.uniform(0.5, 0.9)))
    return m


# ---------------------------------------------------------------- rampa alla ruota

def rampa_north():
    """x locale = x di gioco + 4; la gora corre a y 4,75 tra x -3,9 e 2,1."""
    m = Muro(6111)
    floor = lambda x: 1.2 - 0.3 * x
    skin(m, -3.95, 3.95, floor, 6.4, (0.55, 3.4), 0.6)
    archway(m, 3.0, 2.75, 0.75, 0.7, door=True, lit=False)
    archway(m, -2.8, 5.0 + 0.45, 0.55, 0.25)
    pipe(m, [(-4.0, 5.95, 0.13), (2.3, 5.95, 0.13), (2.3, 5.2, 0.13), (3.6, 5.2, 0.13), (3.6, 0.5, 0.11)], 0.065)
    # La gora trabocca in due veli sottili.
    for x in (-0.9, 1.75):
        fall(m, x, 4.72, floor(x) + 0.05, 0.2, 0.47, 0.13)
        puddle(m, x, floor(x), 0.16, 0.22, 0.12)
        streak(m, x, 4.6, 2.6, 0.5, "wood_salt_muschio", 0.008)
    hanging_moss(m, 0.4, 4.7, 0.5, 2.4, 0.6)
    return m


def rampa_south():
    """x locale = -(x di gioco + 4); la rampa sale verso +x."""
    m = Muro(6112)
    floor = lambda x: 1.2 + 0.3 * x
    skin(m, -3.95, 3.95, floor, 6.4, (0.55, 3.4), 0.55)
    landing(m, -3.9, -2.0, 3.55, 0.55)
    archway(m, -2.95, 3.55, 0.8, 0.95, door=True, lit=True)
    archway(m, 0.85, 4.55, 0.7, 0.65, lit=False)
    course(m, -1.6, 4.0, 5.75, floor)
    spout(m, -1.25, 5.3, 0.28)
    fall(m, -1.25, 5.25, floor(-1.25) + 0.05, 0.3, 0.26, 0.15)
    puddle(m, -1.25, floor(-1.25), 0.17, 0.26, 0.13)
    streak(m, -1.25, 5.1, 3.4, 0.65, "wood_salt_muschio", 0.008)
    pipe(m, [(-4.0, 6.05, 0.12), (1.9, 6.05, 0.12), (1.9, 3.9, 0.12), (4.0, 3.9, 0.12)], 0.06)
    chain(m, 1.45, 5.5, 1.2)
    hanging_moss(m, 2.6, 5.7, 0.22, 1.8, 0.7)
    return m


# ---------------------------------------------------------------- salita al camino

def floor_west(x):
    return 5.2 + x * 5.6 / 12.0


def floor_east(x):
    return 5.2 - x * 5.6 / 12.0


def salita_skin(m, floor):
    bands(m, -5.95, 5.95, floor, (3.6, 7.6), 11.9)
    tallies(m, -5.95, 5.95, floor, 11.4, 0.28, 4.0)
    grime(m, -5.95, 5.95, floor, 12.0, 0.8)


def salita_west():
    """Muro ovest (x = -18,7, voltato di 90): x locale = 2 - z di gioco; la scala sale verso +x."""
    m = Muro(6121)
    salita_skin(m, floor_west)
    landing(m, -5.9, -3.8, 7.1, 0.6)
    archway(m, -4.55, 7.1, 0.75, 0.95, door=True, lit=True)
    archway(m, -5.0, 4.85 + 0.0, 0.7, 0.8)
    spout(m, -5.45, 10.6, 0.3)
    fall(m, -5.45, 10.55, 7.14, 0.26, 0.28, 0.4)
    puddle(m, -5.45, 7.1, 0.38, 0.26, 0.17)
    streak(m, -5.45, 10.3, 3.2, 0.6, "wood_salt_muschio", 0.008)
    archway(m, -2.5, 8.55, 0.95, 0.85, lit=False, depth=0.22)
    for k in range(4):
        m.box((0.03, 1.2, 0.03), (-2.83 + k * 0.22, 9.15, 0.14), IRON, bevel=0.0)
    course(m, -6.0, -0.2, 10.15, floor_west)
    archway(m, 2.4, 10.1, 0.7, 0.6, lit=True)
    landing(m, 1.55, 3.3, 10.05, 0.45)
    pipe(m, [(-6.0, 11.35, 0.13), (-1.0, 11.35, 0.13), (-1.0, 9.6, 0.13), (-0.75, 9.6, 0.13),
             (-0.75, 5.0, 0.1)], 0.06)
    pipe(m, [(0.9, 11.4, 0.12), (6.0, 11.4, 0.12)], 0.06)
    chain(m, -1.6, 11.2, 2.1)
    for x, y, w in ((-4.6, 10.1, 1.0), (-2.0, 11.9, 1.6), (1.0, 11.9, 1.4), (4.6, 11.9, 1.2)):
        hanging_moss(m, x, y, 0.2, w, 0.8)
    return m


def salita_east():
    """Muro est (x = -15,3, voltato di -90): x locale = z di gioco - 2; la scala sale verso -x."""
    m = Muro(6122)
    salita_skin(m, floor_east)
    landing(m, 3.75, 5.9, 8.0, 0.6)
    archway(m, 4.8, 8.0, 0.85, 0.95, lit=False)
    bucket(m, 5.55, 8.0, 0.3)
    cloth(m, 4.2, 8.01, 0.62, 0.36, 0.5)
    landing(m, 0.45, 2.6, 9.35, 0.55)
    archway(m, 1.5, 9.35, 0.75, 0.8, door=True, lit=True)
    side_stair(m, 3.75, 8.0, 2.6, 9.35, 0.45)
    archway(m, 2.2, 6.3, 0.65, 0.55, lit=False)
    course(m, -6.0, 0.0, 11.05, floor_east)
    spout(m, 5.55, 11.0, 0.26)
    fall(m, 5.55, 10.95, 8.3, 0.2, 0.24, 0.42)
    puddle(m, 5.45, 8.0, 0.4, 0.22, 0.15)
    pipe(m, [(-6.0, 11.55, 0.12), (3.0, 11.55, 0.12), (3.0, 10.7, 0.12), (6.0, 10.7, 0.12)], 0.06)
    pipe(m, [(-1.05, 11.5, 0.11), (-1.05, 8.1, 0.1)], 0.055)
    chain(m, 3.0, 8.0 - 0.15, 1.5, 0.2)
    chain(m, -3.0, 11.8, 1.4)
    for x, y, w in ((4.8, 11.9, 1.6), (0.8, 11.9, 1.2), (-2.6, 11.0, 1.4)):
        hanging_moss(m, x, y, 0.2, w, 0.8)
    return m


PIECES = {
    "scala_wall_north": wall_north, "scala_wall_south": wall_south, "scala_end_east": end_east,
    "scala_high": high, "scala_rampa_north": rampa_north, "scala_rampa_south": rampa_south,
    "scala_salita_west": salita_west, "scala_salita_east": salita_east,
}

if __name__ == "__main__":
    for name in sys.argv[2:] or PIECES:
        PIECES[name]().export(name)
