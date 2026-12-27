"""Le Volte della febbre e la Gola (tavole 311 e 312), in Blender e senza crediti (D-055).

Uso:  python tools/blender/sentina_gola.py [uscita] [nomi...]
Coordinate come in Godot (x, su, z), metri. I materiali sono solo nomi, vestiti nel gioco da
SentinaProps. Tutto è solo scena: le posizioni stanno in data/dressing/volte.json e gola.json.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import TILE, Model, Matrix, Vector
from sentina_rooms_east import DARK, IRON, OAK, RUST, arch_door, curve, cushion, drape, lamp_at, turn

from mathutils import noise

TILE.update({"rock_grey": 6.0, "crag_deep": 6.0, "moss": 3.0, "shaft": 1.0, "daylight": 1.0,
             "ashlar_cool": 4.0, "cream": 1.0, "banner_sage": 1.0})


def sheet(m, rows, toward, pick, tile=2.4, skip=None):
    """Una superficie continua sulla griglia `rows` di punti, con le facce rivolte verso `toward`
    (funzione del centro) e il materiale dato da `pick` (centro, normale). UV in metri."""
    verts = [[m.mesh.verts.new(p) for p in row] for row in rows]
    along = [0.0]
    for i in range(1, len(rows)):
        along.append(along[-1] + (rows[i][len(rows[i]) // 2] - rows[i - 1][len(rows[i]) // 2]).length)
    across = [[0.0] for _ in rows]
    for i, row in enumerate(rows):
        for j in range(1, len(row)):
            across[i].append(across[i][-1] + (row[j] - row[j - 1]).length)
    for i in range(len(rows) - 1):
        for j in range(len(rows[i]) - 1):
            keys = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            pts = [rows[a][b] for a, b in keys]
            centre = sum(pts, Vector()) / 4
            if skip and skip(centre):
                continue
            normal = (pts[2] - pts[0]).cross(pts[3] - pts[1])
            if normal.length < 1e-7:
                continue
            normal.normalize()
            if normal.dot(toward(centre)) < 0:
                keys.reverse()
                normal.negate()
            face = m.mesh.faces.new([verts[a][b] for a, b in keys])
            face.material_index = m.slot(pick(centre, normal))
            face.smooth = True
            for loop, (a, b) in zip(face.loops, keys):
                loop[m.uv].uv = (across[a][b] / tile, along[a] / tile)


def beam_of_light(m, top, low, wide_top, wide_low):
    """Un raggio di luce: un tronco di cono aperto di fasce sottili, col materiale "shaft"."""
    top, low = Vector(top), Vector(low)
    n = 14
    rows = [[centre + Vector((math.cos(math.tau * i / n) * radius, 0, math.sin(math.tau * i / n) * radius))
             for i in range(n + 1)] for centre, radius in ((top, wide_top), (low, wide_low))]
    mid = (top + low) / 2
    sheet(m, rows, lambda c: Vector((c.x - mid.x, 0, c.z - mid.z)), lambda c, nn: "shaft")


def chain(m, x, y, z, length, hook=True):
    for k in range(int(length / 0.2)):
        m.ring(0.125, 0.032, (x, y - k * 0.2, z), IRON if k % 4 else RUST, "z" if k % 2 else "x", 7, 3)
    if hook:
        m.ring(0.14, 0.035, (x, y - length - 0.1, z), RUST, "z", 10, 4)


# ------------------------------------------------------------------------------- le volte

HALF_Z = 3.7  # dal centro della stanza al filo del muro
SPRING, RISE = 2.55, 1.42  # imposta e freccia sopra il pavimento; la chiave sfiora il soffitto a 4 m


def _f(t):
    """Lo stesso profilo ribassato degli arconi."""
    return max(1.0 - t * t, 0.0) ** 0.35


def _steps(half, n):
    """Punti da -half a half, più fitti verso le imposte."""
    return [math.sin((i / n - 0.5) * math.pi) * half for i in range(n + 1)]


def _vault_y(x, z, half_x):
    return SPRING + RISE * max(_f(z / HALF_Z), _f(x / half_x))


def vault(long, oculus=None, seed=1):
    """Una campata di volta a crociera in conci, lunga `long` lungo x (origine a terra, al centro)."""
    m = Model(3200 + seed)
    r = m.random
    half = long / 2
    xs, zs = _steps(half, 22), _steps(HALF_Z, 20)
    rows = [[Vector((x, _vault_y(x, z, half), z)) for z in zs] for x in xs]

    def pick(c, n):
        return "ashlar_moss"

    skip = None
    if oculus:
        skip = lambda c: math.hypot(c.x - oculus[0], c.z - oculus[1]) < 2.05
    sheet(m, rows, lambda c: Vector((0, -1, 0)), pick, 2.6, skip)
    # Costoloni di conci sulle due diagonali e gli archivolti contro i muri.
    def open_at(p):
        return bool(oculus) and math.hypot(p[0] - oculus[0], p[2] - oculus[1]) < 2.45

    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        pts = [(sx * half * t, _vault_y(half * t, HALF_Z * t, half) - 0.04, sz * HALF_Z * t)
               for t in (0.985, 0.95, 0.88, 0.76, 0.62, 0.46, 0.3, 0.15, 0.0)]
        for a, b in zip(pts, pts[1:]):
            if not open_at(a) and not open_at(b):
                curve(m, [a, b], 0.22, 0.2, "ashlar_moss", 0.045)
    if not oculus:
        m.cylinder(0.3, 0.16, (0, SPRING + RISE - 0.1, 0), "ashlar_moss", "y", 10, bevel=0.05)
    for sz in (-1.0, 1.0):
        pts = [(x, SPRING + RISE * _f(x / half) - 0.06, sz * (HALF_Z - 0.12)) for x in _steps(half, 16)]
        curve(m, pts, 0.36, 0.34, "ashlar_moss", 0.06)
    # Stillicidio di muschio, radici e catene lungo le reni della volta (la mezzeria resta libera).
    for _ in range(20):
        x, z = r.uniform(-half + 0.3, half - 0.3), r.choice((-1, 1)) * r.uniform(1.6, 3.4)
        y = _vault_y(x, z, half) - 0.06
        if not open_at((x, y, z)):
            drape(m, x, y, z, r.uniform(0.2, 0.75), 0.13)
    for _ in range(9):
        x, z = r.uniform(-half + 0.3, half - 0.3), r.choice((-1, 1)) * r.uniform(2.0, 3.4)
        y = _vault_y(x, z, half) - 0.02
        if not open_at((x, y, z)):
            top = Vector((x, y, z))
            curve(m, [top, top + Vector((r.uniform(-0.1, 0.1), -0.35, 0)),
                      top + Vector((r.uniform(-0.2, 0.2), -r.uniform(0.6, 1.1), 0))], 0.04, 0.04, DARK, 0.0)
    for x, z in ((-half * 0.55, -2.6), (half * 0.6, 2.7)):
        chain(m, x, _vault_y(x, z, half), z, r.uniform(0.7, 1.3))
    return m


def vault_end():
    """La striscia di botte fra l'ultimo arcone e il muro di testa (0,7 m)."""
    m = Model(3205)
    zs = _steps(HALF_Z, 20)
    rows = [[Vector((x, SPRING + RISE * _f(z / HALF_Z), z)) for z in zs] for x in (-0.35, 0.35)]
    sheet(m, rows, lambda c: Vector((0, -1, 0)), lambda c, n: "ashlar_moss", 2.6)
    return m


def transverse_arch():
    """L'arcone di conci fra due campate, da un pilone all'altro (lungo x del modello)."""
    m = Model(3206)
    r = m.random
    n = 19
    pts = []
    for i in range(n + 1):
        x = -math.cos(math.pi * i / n) * HALF_Z
        pts.append(Vector((x, SPRING + RISE * _f(x / HALF_Z), 0)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a).normalized()
        inward = Vector((d.y, -d.x, 0))
        key = i == n // 2
        lift = inward * (0.1 if not key else 0.16)
        m.beam(a + lift + d * 0.015, b + lift - d * 0.015, 0.8 if i % 2 else 0.7, 0.4 if not key else 0.56,
               "ashlar" if i % 5 == 2 else "ashlar_moss", bevel=0.055)
    for i in (2, 3, 5, 7, 12, 14, 16, 17):
        side = r.choice((-0.42, 0.42))
        low = 0.7 if 5 <= i <= 13 else 1.3
        drape(m, pts[i].x, pts[i].y - 0.25, side, r.uniform(0.3, low), 0.14)
    for i in (3, 16):
        cushion(m, (pts[i].x, pts[i].y + 0.0, 0.34), 0.5, 0.16)
    return m


def recess():
    """Arco cieco sul muro: tre ghiere una dentro l'altra, sempre più scure, che fingono altre
    campate oltre la nebbia, con le due lanterne (fronte +z)."""
    m = Model(3207)
    r = m.random
    for depth, (half, spring, rise, surf) in enumerate(((1.75, 1.7, 1.25, "ashlar"), (1.25, 1.5, 0.95, "ashlar_moss"),
                                                        (0.8, 1.3, 0.7, "ashlar_moss"))):
        z = 0.34 - depth * 0.11
        pts = [(-half, 0.0, z), (-half, spring * 0.5, z)]
        pts += [(-math.cos(math.pi * i / 12) * half, spring + _f(math.cos(math.pi * i / 12)) * rise, z)
                for i in range(13)]
        pts += [(half, spring * 0.5, z), (half, 0.0, z)]
        curve(m, pts, 0.34 - depth * 0.07, 0.3 - depth * 0.08, surf, 0.05)
    # Il buio in fondo, sagomato ad arco.
    xs = _steps(0.8, 8)
    rows = [[Vector((x, 0.0, 0.04)) for x in xs], [Vector((x, 1.3 + 0.7 * _f(x / 0.8), 0.04)) for x in xs]]
    sheet(m, rows, lambda c: Vector((0, 0, 1)), lambda c, n: "dark")
    for x in (-2.2, 2.2):
        lamp_at(m, x, 2.0, 0.05)
    for x in (-1.6, -0.5, 1.1, 1.75):
        drape(m, x, r.uniform(2.4, 3.0), 0.5, r.uniform(0.5, 1.6), 0.15)
    for x in (-1.5, 0.2, 1.4):
        cushion(m, (x, 0.1, 0.45), 0.7, 0.25)
    return m


def light_beam():
    """I raggi che scendono dalla grata (origine sul soffitto, lunghi 4 m)."""
    m = Model(3208)
    beam_of_light(m, (0, -0.2, 0), (0.5, -3.9, 0.1), 1.2, 2.0)
    beam_of_light(m, (0.3, -0.2, -0.2), (0.7, -3.9, 0.0), 0.5, 1.0)
    return m


# -------------------------------------------------------------------------------- la Gola

TALL = 11.4  # dal fondo (-2.4) al soffitto (9)
WIDE = 4.0


def _rock(x, y, seed):
    """Sporgenza della parete: colonne fratturate, strati e grana."""
    p = Vector((x * 0.75 + seed, y * 0.3, seed * 0.37))
    cells = noise.voronoi(p, distance_metric="DISTANCE", exponent=2.5)[0]
    block = min(cells[1] - cells[0], 0.45) * 1.25
    big = noise.fractal(Vector((x * 0.42 + seed * 3, y * 0.36, 0.5)), 1.0, 2.0, 3) * 0.42
    band = (y / 1.55 + noise.noise(Vector((x * 0.5 + seed, y * 0.2, 2.0))) * 0.7) % 1.0
    ledge = 0.24 * band ** 2
    grain = noise.noise(Vector((x * 2.6 + seed, y * 2.2, 1.0))) * 0.1
    return block + big + ledge + grain - 0.1


def _depth(x, y, seed):
    """Profondità della parete, uguale ai due bordi per ogni variante: i pezzi si accostano."""
    k = min(max((abs(x) - 1.0) / 1.0, 0.0), 1.0)
    d = 0.38 + _rock(x, y, seed) * (1 - k) + _rock(2.0, y, 11.0) * k
    low = 0.55 if y < 3.6 else 1.25  # in basso resta aderente al muro
    return min(max(d, 0.06), low)


def _wall_pick(seed):
    def pick(c, n):
        if n.y > 0.45:
            return "moss"
        if c.y < 1.6 + noise.noise(Vector((c.x + seed, c.y, 0))) * 1.4:
            return "crag_deep"
        if noise.noise(Vector((c.x * 0.7 + seed, c.y * 0.45, 4.0))) > 0.38:
            return "ashlar_moss"
        return "rock_grey"
    return pick


def _face(m, seed, left=-2.05, right=2.05, low=-0.1, high=TALL, nx=14, ny=40):
    rows = []
    for j in range(ny + 1):
        y = low + (high - low) * j / ny
        row = []
        for i in range(nx + 1):
            x = left + (right - left) * i / nx
            jig = noise.noise(Vector((x * 1.7 + seed, y * 1.7, 7.0))) * 0.07 if 0 < i < nx else 0.0
            row.append(Vector((x, y + jig * 2.0, _depth(x, y, seed))))
        rows.append(row)
    sheet(m, rows, lambda c: Vector((0, 0, 1)), _wall_pick(seed), 4.0)


def _roots(m, seed, count, low=4.0):
    r = m.random
    for _ in range(count):
        x = r.uniform(-1.6, 1.6)
        y = r.uniform(max(low + 2.0, 6.0), 11.0)
        pts = [Vector((x, y, _depth(x, y, seed) + 0.02))]
        for k in range(1, 8):
            x = min(max(x + r.uniform(-0.28, 0.28), -1.9), 1.9)
            y2 = max(y - k * r.uniform(0.4, 0.6), low)
            pts.append(Vector((x, y2, _depth(x, y2, seed) + 0.04)))
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            thick = 0.16 * (1 - k / 8)
            m.beam(a, b + (b - a) * 0.08, thick, thick * 0.8, DARK, bevel=0.0)


def _green(m, seed, drapes, tufts, low=3.0):
    r = m.random
    for _ in range(drapes):
        x, y = r.uniform(-1.8, 1.8), r.uniform(low + 1.5, TALL - 0.4)
        drape(m, x, y, _depth(x, y, seed) + 0.1, r.uniform(0.4, 1.5), 0.18)
    for _ in range(tufts):
        x, y = r.uniform(-1.6, 1.6), r.choice((r.uniform(2.3, 2.7), r.uniform(low, 9.0)))
        cushion(m, (x, y, _depth(x, y, seed)), 0.6, 0.22)


def gola_wall(seed, roots=2, pilaster=False):
    """Un pannello di parete di roccia viva, 4 m per 11,4, con radici, muschio ed edera."""
    m = Model(3300 + seed)
    _face(m, seed)
    _roots(m, seed, roots)
    _green(m, seed, 7, 3)
    if pilaster:  # il resto di una lesena scolpita, divorata dalla roccia
        for row in range(9):
            y = 2.6 + row * 0.62
            m.box((1.0 if row % 2 else 1.15, 0.6, 0.45), (0.0, y, _depth(0.0, y, seed) - 0.08),
                  "ashlar_moss" if row % 3 else "ashlar", bevel=0.08)
        for y, w in ((2.2, 1.6), (8.3, 1.55)):
            m.box((w, 0.34, 0.8), (0.0, y, _depth(0.0, y, seed)), "ashlar_moss", bevel=0.1)
        cushion(m, (0, 8.55, _depth(0.0, 8.5, seed) + 0.2), 1.3, 0.3)
    return m


def _ledge(m, seed, y, left, right):
    """Una cengia sporgente di roccia col muschio sopra."""
    xs = [left + (right - left) * i / 10 for i in range(11)]
    lip = [0.95 + noise.noise(Vector((x * 1.9 + seed, y, 0))) * 0.4 for x in xs]
    back = [Vector((x, y + 0.05, 0.1)) for x in xs]
    front = [Vector((x, y + noise.noise(Vector((x * 2.0, seed, 0))) * 0.12, z)) for x, z in zip(xs, lip)]
    under = [Vector((x, p.y - 0.4, p.z - 0.18)) for x, p in zip(xs, front)]
    root = [Vector((x, y - 1.3, 0.2)) for x in xs]
    sheet(m, [back, front], lambda c: Vector((0, 1, 0)), lambda c, n: "moss", 4.0)
    sheet(m, [front, under, root], lambda c: Vector((0, -0.4, 1)), lambda c, n: "rock_grey", 4.0)
    for side, i in ((-1, 0), (1, 10)):
        sheet(m, [[back[i], front[i]], [root[i], under[i]]], lambda c: Vector((side, 0, 0)),
              lambda c, n: "rock_grey", 4.0)


def gola_wall_lamp():
    """Parete con la cengia, la nicchia scura e la lanterna calda (a 5,6 m dal fondo)."""
    seed = 5
    m = Model(3305)
    _face(m, seed)
    _ledge(m, seed, 5.0, -1.7, 1.5)
    arch_z = _depth(0.3, 6.0, seed)
    pts = [(-0.55, 5.0, arch_z)]
    pts += [(0.3 - math.cos(math.pi * i / 8) * 0.85, 6.4 + math.sin(math.pi * i / 8) * 0.7, arch_z) for i in range(9)]
    pts += [(1.15, 5.0, arch_z)]
    curve(m, pts, 0.34, 0.4, "ashlar_moss", 0.07)
    m.box((1.5, 1.9, 0.05), (0.3, 5.95, arch_z - 0.15), "dark", bevel=0.0)
    lamp_at(m, 0.3, 6.2, arch_z)
    for x in (-1.4, -0.6, 1.2):
        drape(m, x, 4.9, 1.0, m.random.uniform(0.7, 1.8), 0.18)
    _roots(m, seed, 1)
    _green(m, seed, 6, 3)
    return m


def gola_wall_door():
    """Il pannello sopra il passaggio dalle volte: roccia da 3,8 m in su, con l'arco di conci."""
    seed = 8
    m = Model(3308)
    _face(m, seed, low=3.7, ny=28)
    for side in (-1.0, 1.0):
        for row in range(7):
            m.box((0.55 if row % 2 else 0.7, 0.52, 0.55), (side * 2.25, 0.27 + row * 0.53, 0.2),
                  "ashlar_moss" if row < 3 else "ashlar", bevel=0.09)
    pts = [(-math.cos(math.pi * i / 12) * 2.25, 3.7 + math.sin(math.pi * i / 12) * 0.75, 0.55) for i in range(13)]
    curve(m, pts, 0.55, 0.5, "ashlar", 0.09)
    for x in (-2.55, 2.55):
        lamp_at(m, x, 2.9, 0.45)
    _roots(m, seed, 2, 4.6)
    _green(m, seed, 6, 2, 3.6)
    return m


def waterfall():
    """Una cascata che esce da una fessura (8,6 m sopra il fondo) e si rompe sull'acqua."""
    m = Model(3310)
    r = m.random
    top = 8.6
    for k, (x0, wide, out) in enumerate(((0.0, 1.1, 1.3), (-0.42, 0.45, 1.36), (0.46, 0.5, 1.24))):
        rows = []
        for j in range(19):
            t = j / 18
            y = top * (1 - t) - 0.05
            z = 0.7 + (out - 0.7) * min(t * 5, 1.0) + 0.35 * t * t
            x = x0 * (0.7 + t * 0.6) + noise.noise(Vector((t * 4, k * 3.1, 0))) * 0.16
            # I bordi si sfrangiano, ognuno per conto suo.
            left = wide * (0.6 + 0.8 * t) / 2 * (1 + 0.6 * noise.noise(Vector((t * 9, k * 5.3, 1.0))))
            right = wide * (0.6 + 0.8 * t) / 2 * (1 + 0.6 * noise.noise(Vector((t * 9, k * 5.3, 6.0))))
            rows.append([Vector((x - left, y, z)), Vector((x, y, z + 0.1)), Vector((x + right, y, z))])
        sheet(m, rows, lambda c: Vector((0, 0, 1)), lambda c, n: "water", 2.0)
    # Spruzzi che saltano dal punto d'urto.
    for _ in range(30):
        s = r.uniform(0.03, 0.09)
        m.box((s, s * 1.8, s), (r.gauss(0, 0.5), 0.12 + abs(r.gauss(0, 0.35)), r.uniform(1.4, 2.1)), "cream",
              turn(r.uniform(0, 3.0)), bevel=0.0)
    m.box((1.5, 0.35, 0.9), (0, top + 0.1, 0.55), "rock_grey", bevel=0.14)
    for x in (-0.75, 0.75):
        m.box((0.45, 0.9, 0.8), (x, top + 0.2, 0.55), "rock_grey", bevel=0.18)
        drape(m, x, top + 0.2, 1.05, r.uniform(1.0, 2.0), 0.2)
    cushion(m, (0, top + 0.34, 0.7), 1.2, 0.5)
    # Spuma sul pelo dell'acqua bassa e massi bagnati ai piedi.
    for k in range(6):
        m.ring(0.3 + k * 0.17, 0.022, (r.uniform(-0.15, 0.15), 0.13 + k * 0.002, 1.75), "cream", "y", 16, 3)
    for x, z, s in ((-1.1, 0.8, 0.8), (1.0, 0.9, 0.65), (0.2, 0.55, 0.9)):
        m.box((s, s * 0.6, s * 0.8), (x, s * 0.25, z), "rock_grey", turn(r.uniform(-0.6, 0.6)), bevel=s * 0.2)
        cushion(m, (x, s * 0.56, z), s * 0.7, 0.35)
    return m


def roof():
    """La volta di roccia della Gola, con la fenditura da cui entra la luce (origine sul soffitto,
    al centro: 12 per 30 m)."""
    m = Model(3320)

    def height(x, z):
        side = (abs(x) / 5.8) ** 3 * 1.7
        lump = abs(noise.fractal(Vector((x * 0.45, z * 0.33, 3.0)), 1.0, 2.0, 3)) * 0.85
        return -0.12 - side - lump

    def crack(c):
        mid = noise.noise(Vector((c.z * 0.25, 0, 9.0))) * 1.6
        half = 1.25 * max(1.0 - ((c.z - 2.0) / 9.0) ** 2, 0.0)
        return abs(c.x - mid) < half

    rows = [[Vector((-5.9 + 11.8 * i / 22, height(-5.9 + 11.8 * i / 22, z), z)) for i in range(23)]
            for z in [-15.0 + 30.0 * j / 42 for j in range(43)]]

    def pick(c, n):
        return "moss" if noise.noise(c * 0.55) > 0.33 else "rock_grey"

    sheet(m, rows, lambda c: Vector((0, -1, 0)), pick, 4.0, crack)
    sheet(m, [[Vector((-3.0, -0.04, z)), Vector((3.0, -0.04, z))] for z in (-7.5, 11.5)],
          lambda c: Vector((0, -1, 0)), lambda c, n: "daylight")
    r = m.random
    # Massi sul labbro della fenditura.
    for k in range(22):
        z = -6.9 + k * 0.84
        mid = noise.noise(Vector((z * 0.25, 0, 9.0))) * 1.6
        half = 1.25 * max(1.0 - ((z - 2.0) / 9.0) ** 2, 0.0)
        for side in (-1, 1):
            x = mid + side * (half + 0.18)
            m.box((r.uniform(0.45, 0.8), r.uniform(0.3, 0.6), r.uniform(0.85, 1.15)), (x, height(x, z) - 0.03, z),
                  "rock_grey", turn(r.uniform(-0.7, 0.7)), bevel=0.14)
    for _ in range(20):
        x, z = r.choice((-1, 1)) * r.uniform(1.4, 5.4), r.uniform(-14.0, 14.0)
        y = height(x, z) + 0.15
        if r.random() < 0.55:
            high = r.uniform(0.5, 1.5)
            m.cylinder(r.uniform(0.16, 0.34), high, (x, y - high / 2, z), "rock_grey", "y", 7, 3.5, 0.0)
        else:
            drape(m, x, y - 0.2, z, r.uniform(0.8, 2.4), 0.22)
    for z, x in ((-4.0, 0.6), (1.5, -0.3), (6.5, 0.4)):
        beam_of_light(m, (x, -0.3, z), (x - 1.4, -7.5, z + 0.7), 0.4, 1.2)
    return m


def portcullis():
    """La saracinesca di ferro che incornicia la grande chiusa: montanti chiodati, arco, inferriata
    alta, catene e argani (origine sul fondo, fronte +z). Sotto i 6,6 m il vano resta libero."""
    m = Model(3330)
    r = m.random
    half = 4.45
    for side in (-1.0, 1.0):
        x = side * half
        m.box((0.75, 8.6, 0.3), (x, 4.3, 0.1), IRON, bevel=0.05)
        for k in range(14):
            for off in (-0.17, 0.17):
                m.box((0.09, 0.09, 0.07), (x + off, 0.3 + k * 0.61, 0.29), RUST, bevel=0.0)
        for y in (0.9, 3.4, 6.7, 8.5):
            m.box((0.9, 0.42, 0.42), (x, y, 0.12), RUST, bevel=0.06)
        m.beam((x, 4.6, 0.12), (side * 2.6, 6.7, 0.12), 0.2, 0.16, IRON, bevel=0.03)
        # Argano a ingranaggi ai piedi del montante.
        m.cylinder(0.5, 1.0, (side * 5.05, 3.3, 0.75), IRON, "x", 10, bevel=0.0)
        for dx, rad in ((-0.45, 0.72), (0.45, 0.6)):
            cx = side * 5.05 + dx
            m.cylinder(rad, 0.12, (cx, 3.3, 0.75), RUST, "x", 14, bevel=0.0)
            for k in range(14):
                a = math.tau * k / 14
                m.box((0.11, 0.13, 0.13), (cx, 3.3 + math.sin(a) * (rad + 0.05), 0.75 + math.cos(a) * (rad + 0.05)),
                      IRON, Matrix.Rotation(-a, 3, "X"), bevel=0.0)
        chain(m, side * 5.05, 7.0, 0.75, 3.0, False)
        for _ in range(4):
            drape(m, side * r.uniform(4.6, 5.5), r.uniform(8.0, 10.6), 0.9, r.uniform(1.0, 2.4), 0.2)
    for y, h in ((6.7, 0.42), (8.5, 0.3)):
        m.box((half * 2 + 0.6, h, 0.34), (0, y, 0.14), RUST, bevel=0.06)
        for i in range(18):
            m.box((0.11, 0.11, 0.08), (-4.5 + i * 0.53, y, 0.34), RUST, bevel=0.0)
    arc = [(-math.cos(math.pi * i / 16) * half, 8.5 + math.sin(math.pi * i / 16) * 2.3, 0.14) for i in range(17)]
    curve(m, arc, 0.65, 0.4, RUST, 0.06)
    for p in arc[1:-1]:
        m.cylinder(0.075, 0.08, (p[0], p[1], 0.35), RUST, "z", 6, bevel=0.0)
    for i in range(1, 12):
        x = -half + i * half * 2 / 12
        top = 8.5 + math.sqrt(1 - (x / half) ** 2) * 2.3
        m.box((0.2, top - 6.7, 0.16), (x, (top + 6.7) / 2, 0.08), IRON, bevel=0.015)
        m.cylinder(0.11, 0.34, (x, 6.3, 0.08), RUST, "y", 4, taper=4.0, bevel=0.0)
    for a, b in (((-4.2, 8.4), (0, 7.4)), ((0, 7.4), (4.2, 8.4))):
        for k in range(16):
            t = k / 16
            m.ring(0.17, 0.042, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.42), RUST,
                   "z" if k % 2 else "y", 7, 3)
    # Fili d'acqua che colano dalla traversa e dagli angoli.
    for x in (-4.0, -2.9, 3.1, 4.05):
        wide = r.uniform(0.05, 0.13)
        sheet(m, [[Vector((x - wide, y, 0.36)), Vector((x + wide, y, 0.36))] for y in (6.5, 4.0, 0.1)],
              lambda c: Vector((0, 0, 1)), lambda c, n: "water")
    return m


def paving():
    """Il molo lastricato come nella tavola: lastre bagnate, cordoli e fianchi di conci fino al fondo
    (origine al centro del molo, sul piano di calpestio: 6 per 16 m)."""
    m = Model(3340)
    r = m.random
    # Il letto di malta: copre l'assito del blocco fra una lastra e l'altra.
    m.box((5.9, 0.012, 15.9), (0, 0.006, 0), "ashlar_moss", bevel=0.0)
    z = -8.0
    while z < 8.0 - 0.3:
        deep = min(r.uniform(1.0, 1.6), 8.0 - z)
        x = -2.65
        while x < 2.65 - 0.2:
            wide = min(r.uniform(1.0, 2.1), 2.65 - x)
            m.box((wide - 0.04, 0.05, deep - 0.04), (x + wide / 2, 0.01 + r.uniform(-0.004, 0.006), z + deep / 2),
                  "ashlar_moss" if r.random() < 0.2 else "ashlar_cool", bevel=0.015)
            x += wide
        z += deep
    for side in (-1.0, 1.0):
        for i in range(16):
            m.box((0.45, 0.16, 0.96), (side * 2.86, -0.01, -7.5 + i), "ashlar_moss" if i % 3 == 0 else "ashlar",
                  bevel=0.04)
        for row in range(4):
            for i in range(7):
                lo, hi = max(-8.0, -8.0 + i * 2.8 - (row % 2) * 1.4), min(8.0, -5.2 + i * 2.8 - (row % 2) * 1.4)
                if hi - lo > 0.1:
                    m.box((0.22, 0.58, hi - lo - 0.04), (side * 2.98, -0.38 - row * 0.6, (lo + hi) / 2),
                          "ashlar_moss" if row > 0 else "ashlar", bevel=0.0)
        for _ in range(3):
            cushion(m, (side * r.uniform(2.75, 2.95), 0.06, r.uniform(-7.8, 7.8)), 0.35, 0.2)
        for _ in range(5):
            drape(m, side * 3.14, -0.05, r.uniform(-7.6, 7.6), r.uniform(0.3, 1.2), 0.16)
    return m


ALL = {
    "volte_vault_a": lambda: vault(7.9, seed=1),
    "volte_vault_b": lambda: vault(8.6, oculus=(-0.1, 0.4), seed=2),
    "volte_vault_c": lambda: vault(7.8, seed=3),
    "volte_vault_end": vault_end, "volte_arch": transverse_arch, "volte_recess": recess,
    "volte_light": light_beam,
    "gola_wall_a": lambda: gola_wall(1, roots=3),
    "gola_wall_c": lambda: gola_wall(3, roots=1, pilaster=True), "gola_wall_lamp": gola_wall_lamp,
    "gola_wall_door": gola_wall_door, "gola_waterfall": waterfall, "gola_roof": roof,
    "gola_portcullis": portcullis, "gola_paving": paving,
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
