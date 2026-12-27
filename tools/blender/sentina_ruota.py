"""La sala della ruota di Wyrmcrest (tavole 302, 318, 320): ballatoi di pietra ad angoli curvi,
volta a costoloni con l'oculo a grata, canali d'acqua, catene, muschio e tacche dei turni.

Uso:  python tools/blender/sentina_ruota.py [uscita] [nomi...]
I modelli grandi sono in coordinate della stanza (x, su, z) e vanno messi in (0, 0, 0): vedi
src/levels/sentina/data/dressing/ruota.json. Tutto è solo scena: l'arena e la ruota restano libere.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import TILE, Model, Matrix, Vector
from sentina_castle import turn
from sentina_rooms_east import (DARK, IRON, MOSS, OAK, RUST, arch_door, curve, drape, lamp_at,
                                rope)

TILE["daylight"] = 2.0

# La stanza: filo interno dei muri, raggio degli angoli curvi, centro.
LOW, HIGH, ROUND, MID = 0.3, 23.7, 5.0, 12.0
DEEP = 1.35                      # sporgenza dei ballatoi
TIERS = (5.4, 10.2)              # piani di calpestio
SPRING, APEX, OCULUS = 14.2, 17.75, 2.2
CORNER_BASE = 5.1                # gli angoli curvi partono sopra la testa di chi sta sul balcone


# ------------------------------------------------------------------------------------- il giro

def _runs():
    """Il giro dei muri in senso orario: quattro tratti dritti e quattro angoli tondi."""
    a, b = LOW + ROUND, HIGH - ROUND
    return [
        ("line", (a, LOW), (b, LOW), (0, 1)), ("arc", (b, a), -math.pi / 2),
        ("line", (HIGH, a), (HIGH, b), (-1, 0)), ("arc", (b, b), 0.0),
        ("line", (b, HIGH), (a, HIGH), (0, -1)), ("arc", (a, b), math.pi / 2),
        ("line", (LOW, b), (LOW, a), (1, 0)), ("arc", (a, a), math.pi),
    ]


def point(run, t):
    """Punto sul filo del muro e normale verso la stanza, a frazione `t` del tratto."""
    if run[0] == "line":
        p, q = Vector((run[1][0], 0, run[1][1])), Vector((run[2][0], 0, run[2][1]))
        return p.lerp(q, t), Vector((run[3][0], 0, run[3][1]))
    a = run[2] + t * math.pi / 2
    out = Vector((math.cos(a), 0, math.sin(a)))
    return Vector((run[1][0], 0, run[1][1])) + out * ROUND, -out


def length(run):
    if run[0] == "line":
        return (Vector(run[2]) - Vector(run[1])).length
    return ROUND * math.pi / 2


def bays():
    """Le 20 campate: (tratto, t iniziale, t finale)."""
    for run in _runs():
        n = 3 if run[0] == "line" else 2
        for i in range(n):
            yield run, i / n, (i + 1) / n


def angle_of(normal):
    return math.atan2(normal.x, normal.z)


def place(m, at, angle, build):
    """Costruisce in coordinate locali (muro in z=0, fronte +z) e porta il pezzo al suo posto."""
    before = len(m.mesh.verts)
    build()
    move = Matrix.Translation(at) @ turn(angle).to_4x4()
    for v in list(m.mesh.verts)[before:]:
        v.co = move @ v.co


def face(m, corners, uvs, surface):
    """Un quadrilatero (o triangolo) con le sue UV; i vertici in senso antiorario visti dalla stanza."""
    new = m.mesh.faces.new([m.mesh.verts.new(c) for c in corners])
    new.material_index = m.slot(surface)
    new.smooth = True
    for loop, uv in zip(new.loops, uvs):
        loop[m.uv].uv = uv


def chain(m, a, b, sag=0.0, link=0.11, surface=IRON):
    """Catena di anelli da `a` a `b`, con la pancia `sag`."""
    a, b = Vector(a), Vector(b)
    n = max(int(((b - a).length + sag) / (link * 1.55)), 2)
    pts = [a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
    for i in range(n):
        run = pts[i + 1] - pts[i]
        along = run.normalized()
        side = along.cross(Vector((0, 0, 1)) if abs(along.z) < 0.9 else Vector((1, 0, 0))).normalized()
        if i % 2:
            side = along.cross(side)
        basis = Matrix((along * 1.35, side, along.cross(side))).transposed()
        before = len(m.mesh.verts)
        m.ring(link * 0.72, link * 0.2, (0, 0, 0), surface, "z", 6, 3)
        move = Matrix.Translation((pts[i] + pts[i + 1]) / 2) @ basis.to_4x4()
        for v in list(m.mesh.verts)[before:]:
            v.co = move @ v.co


def cushion(m, at, wide, deep=0.12):
    """Zolla di muschio, senza smussi (ce ne sono tante)."""
    r = m.random
    for _ in range(int(wide / 0.2) + 1):
        m.box((r.uniform(0.16, 0.3), r.uniform(0.05, 0.11), r.uniform(deep * 0.7, deep * 1.3)),
              (at[0] + r.uniform(-wide / 2, wide / 2), at[1], at[2] + r.uniform(-0.04, 0.04)), "turf",
              Matrix.Rotation(r.uniform(-0.4, 0.4), 3, "Z"), bevel=0.0)


def banner(m, x, y, z, w=1.0, h=2.3):
    """Lo stendardo verde delle chiuse: coda a punta, spiga chiara."""
    m.beam((x - w / 2 - 0.15, y, z + 0.08), (x + w / 2 + 0.15, y, z + 0.08), 0.07, 0.07, IRON, bevel=0.0)
    cols = 6
    for i in range(cols):
        a, b = x - w / 2 + i * w / cols, x - w / 2 + (i + 1) * w / cols
        ya = y - h * (1.0 - 0.18 * abs(a - x) / (w / 2))
        yb = y - h * (1.0 - 0.18 * abs(b - x) / (w / 2))
        za, zb = z + 0.1 + math.sin(a * 6) * 0.04, z + 0.1 + math.sin(b * 6) * 0.04
        face(m, [Vector((a, ya, za)), Vector((b, yb, zb)), Vector((b, y, zb)), Vector((a, y, za))],
             [(a / 2, ya / 2), (b / 2, yb / 2), (b / 2, y / 2), (a / 2, y / 2)], "cloth_sage")
    m.beam((x, y - h * 0.72, z + 0.17), (x, y - h * 0.2, z + 0.17), 0.05, 0.02, "plaster", bevel=0.0)
    for k in range(3):
        base = y - h * (0.6 - 0.13 * k)
        for s in (-1, 1):
            m.beam((x, base, z + 0.17), (x + s * w * 0.24, base + h * 0.11, z + 0.17), 0.07, 0.02,
                   "plaster", bevel=0.0)


def marks(m, x, y, groups, rows, z=0.015):
    """Tacche di gesso a mazzi di cinque, leggere (senza smussi) e scritte a mano: storte e rade."""
    r = m.random

    def stroke(a, b, wide):
        side = Vector((-(b[1] - a[1]), b[0] - a[0], 0)).normalized() * (wide / 2)
        p, q = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
        face(m, [p + side, p - side, q - side * 0.6, q + side * 0.6], [(0, 0), (0.01, 0), (0.01, 0.06), (0, 0.06)],
             "plaster")

    for row in range(rows):
        gx = x + r.uniform(-0.12, 0.18)
        for _ in range(groups - (r.randrange(3) if row == rows - 1 else r.randrange(2))):
            gy = y - row * 0.31 + r.uniform(-0.035, 0.035)
            count = 4 if r.random() < 0.85 else r.randrange(1, 4)
            lean = r.uniform(-0.02, 0.035)
            for k in range(count):
                gxx, high = gx + k * 0.05 + r.uniform(-0.008, 0.008), 0.17 + r.uniform(-0.035, 0.035)
                stroke((gxx, gy - high / 2), (gxx + lean, gy + high / 2), 0.012)
            if count == 4:
                stroke((gx - 0.04, gy - 0.05 + r.uniform(-0.02, 0.02)),
                       (gx + 0.19, gy + 0.045 + r.uniform(-0.02, 0.02)), 0.011)
            gx += r.uniform(0.29, 0.4)


def small_barrel(m, x, y, z):
    m.cylinder(0.25, 0.6, (x, y + 0.3, z), DARK, "y", 9, 1.0, 0.0)
    for h in (0.14, 0.46):
        m.ring(0.258, 0.016, (x, y + h, z), IRON, "y", 9, 3)


# ------------------------------------------------------------------------------------ ballatoi

def _walkway(m, run, t0, t1, floor):
    """Tavolato, travi di bordo e balaustra di corde di una campata, dritta o curva."""
    r = m.random
    span = length(run) * (t1 - t0)
    planks = max(int(span / 0.42), 4)
    for i in range(planks):
        a, na = point(run, t0 + (t1 - t0) * i / planks)
        b, nb = point(run, t0 + (t1 - t0) * (i + 0.94) / planks)
        deep = DEEP + r.uniform(-0.06, 0.05)
        top, bottom = Vector((0, floor, 0)), Vector((0, floor - 0.1, 0))
        ia, ib, oa, ob = a, b, a + na * deep, b + nb * deep
        surface = MOSS if i % 5 == 3 else OAK
        u = r.random()
        uv = [(0, u), (deep / 4, u), (deep / 4, u + 0.1), (0, u + 0.1)]
        face(m, [ia + bottom, oa + bottom, ob + bottom, ib + bottom][::-1], uv, surface)
        face(m, [ia + top, oa + top, ob + top, ib + top], uv, surface)
        face(m, [oa + bottom, ob + bottom, ob + top, oa + top][::-1], uv, surface)
    steps = 1 if run[0] == "line" else 4
    line = [point(run, t0 + (t1 - t0) * i / steps) for i in range(steps + 1)]
    for (a, na), (b, nb) in zip(line, line[1:]):
        for inset, high, wide, drop in ((DEEP - 0.1, 0.24, 0.18, 0.2), (0.12, 0.18, 0.14, 0.19)):
            m.beam(a + na * inset + Vector((0, floor - drop, 0)), b + nb * inset + Vector((0, floor - drop, 0)),
                   wide, high, DARK, bevel=0.0)
    posts = 3
    edge = [point(run, t0 + (t1 - t0) * i / posts) for i in range(posts + 1)]
    spots = [p + n * (DEEP - 0.09) for p, n in edge]
    for i in range(posts):
        a = spots[i]
        m.box((0.15, 1.08, 0.15), a + Vector((0, floor + 0.52, 0)), DARK, turn(angle_of(edge[i][1])), 0.0)
        m.box((0.2, 0.09, 0.2), a + Vector((0, floor + 1.09, 0)), OAK, turn(angle_of(edge[i][1])), 0.0)
        b = spots[i + 1]
        rope(m, a + Vector((0, floor + 0.96, 0)), b + Vector((0, floor + 0.96, 0)), 0.09, 0.065, 4)
        rope(m, a + Vector((0, floor + 0.52, 0)), b + Vector((0, floor + 0.52, 0)), 0.06, 0.045, 3)
    p, n = point(run, r.uniform(t0, t1))
    place(m, p, angle_of(n), lambda: drape(m, 0, floor - 0.28, DEEP + 0.02, r.uniform(0.35, 1.2), 0.17))
    if r.random() < 0.6:
        p, n = point(run, r.uniform(t0, t1))
        place(m, p, angle_of(n), lambda: cushion(m, (0, floor - 0.1, DEEP - 0.02), 0.8))


def _pilaster(m, run, t):
    """Lesena a conci, mensole di quercia sotto i ballatoi e capitello dove nasce il costolone."""
    p, n = point(run, t)
    line = run[0] == "line"

    def build():
        low = 4.5 if line else CORNER_BASE
        y, row = low, 0
        while y < SPRING - 0.3:
            high = min(0.62, SPRING - y)
            m.box((0.5 if row % 2 else 0.64, high - 0.025, 0.36), (0, y + high / 2, 0.1),
                  "ashlar_moss" if row % 5 < 2 else "ashlar", bevel=0.05)
            y += high
            row += 1
        m.box((0.9, 0.26, 0.55), (0, SPRING - 0.1, 0.2), "ashlar", bevel=0.07)
        for floor in TIERS:
            if not line and floor == TIERS[0]:
                continue
            curve(m, [(0, floor - 1.35, 0.3), (0, floor - 0.95, 0.42), (0, floor - 0.55, 0.78),
                      (0, floor - 0.24, DEEP - 0.14)], 0.2, 0.2, DARK, 0.0)
            m.box((0.42, 0.26, 0.45), (0, floor - 1.42, 0.2), "ashlar_moss", bevel=0.0)

    place(m, p, angle_of(n), build)


def _blind_arch(m, run, t0, t1):
    """Arco cieco di conci fra due lesene, sotto l'imposta della volta."""
    pts = []
    for i, y in enumerate((12.55, 13.3, 13.72, 13.85, 13.72, 13.3, 12.55)):
        p, n = point(run, t0 + (t1 - t0) * (0.05 + 0.9 * (0, 0.12, 0.3, 0.5, 0.7, 0.88, 1.0)[i]))
        pts.append(p + n * 0.14 + Vector((0, y, 0)))
    curve(m, pts, 0.3, 0.3, "ashlar", 0.0)


def _corner_wall(m, run):
    """Il muro tondo di conci sopra il balcone, con cornice e sottarco."""
    r = m.random
    y, row = CORNER_BASE, 0
    while y < SPRING - 0.05:
        high = min(0.66, SPRING - y)
        count = 6
        edges = [0.0] + [(i + (0.5 if row % 2 else 0.0) + r.uniform(-0.12, 0.12)) / count
                         for i in range(0 if row % 2 else 1, count)] + [1.0]
        for t0, t1 in zip(edges, edges[1:]):
            p, n = point(run, (t0 + t1) / 2)
            m.box((length(run) * (t1 - t0) - 0.025, high - 0.025, 0.3),
                  p - n * (0.12 + r.uniform(-0.03, 0.03)) + Vector((0, y + high / 2, 0)),
                  "ashlar_moss" if r.random() < (0.95 if row < 3 else 0.75) else "ashlar",
                  turn(angle_of(n)), 0.04)
        y += high
        row += 1
    steps = 9
    line = [point(run, i / steps) for i in range(steps + 1)]
    for (a, na), (b, nb) in zip(line, line[1:]):
        up = Vector((0, CORNER_BASE, 0))
        m.beam(a + na * 0.08 + up, b + nb * 0.08 + up, 0.4, 0.34, "ashlar_moss", bevel=0.05)
    # Il sottarco chiude l'angolo visto dal basso.
    cx, cz = run[1]
    corner = Vector((cx + ROUND * (1 if cx > MID else -1), CORNER_BASE, cz + ROUND * (1 if cz > MID else -1)))
    for (a, _), (b, _) in zip(line, line[1:]):
        tri = [corner, a + Vector((0, CORNER_BASE, 0)), b + Vector((0, CORNER_BASE, 0))]
        if (tri[1] - tri[0]).cross(tri[2] - tri[0]).y > 0:
            tri = tri[::-1]
        face(m, tri, [(v.x / 4, v.z / 4) for v in tri], "ashlar")


def _bay(m, run, t0, t1, kinds, extra):
    """Una campata coi due ordini: lesena all'inizio, arco cieco, ballatoi e ciò che ci sta sopra."""
    r = m.random
    _pilaster(m, run, t0)
    _blind_arch(m, run, t0, t1)
    for tier, floor in enumerate(TIERS):
        _walkway(m, run, t0, t1, floor)
        kind = kinds[tier]
        p, n = point(run, (t0 + t1) / 2)

        def build():
            if kind == 0:
                arch_door(m, 0, floor, 0.16, 1.25, 1.45 if tier == 0 else 1.3)
            elif kind == 1:
                marks(m, -1.4, floor + 2.75, 8, 5)
                small_barrel(m, 0.55, floor, 0.45)
                small_barrel(m, 1.12, floor, 0.4)
            elif kind == 2:
                banner(m, 0, floor + 3.0, 0.05, 0.95, 2.1)
                marks(m, -1.75, floor + 2.6, 3, 4)
                marks(m, 0.75, floor + 2.6, 3, 4)
            else:
                marks(m, -1.3, floor + 2.3, 8, 4)
                for x, y, s in ((-0.9, 0.32, 0.62), (-0.2, 0.25, 0.5), (-0.75, 0.86, 0.44)):
                    m.box((s, s, s), (x, floor + y, 0.48), OAK, turn(r.uniform(-0.3, 0.3)), bevel=0.0)
            drape(m, r.uniform(-1.5, 1.5), floor + r.uniform(2.8, 3.5), 0.06, r.uniform(0.5, 1.2), 0.2)

        place(m, p, angle_of(n), build)
    if extra:
        # Corda lunga col gancio e catena a festone sotto l'arco cieco.
        q, k = point(run, t0 + (t1 - t0) * 0.82)
        spot = q + k * (DEEP + 0.08)
        rope(m, spot + Vector((0, TIERS[1], 0)), spot + Vector((0, TIERS[1] - 3.6, 0)), 0.0, 0.05, 1)
        m.ring(0.13, 0.035, spot + Vector((0, TIERS[1] - 3.75, 0)), RUST, "z", 10, 4)
        a, na = point(run, t0)
        b, nb = point(run, t1)
        chain(m, a + na * 0.42 + Vector((0, 13.9, 0)), b + nb * 0.42 + Vector((0, 13.9, 0)), 0.85, 0.17)


# Contenuto dei due piani: 0 porta, 1 tacche e botti, 2 stendardo, 3 casse.
STRAIGHT = [((0, 2), False), ((1, 0), True), ((2, 3), False)]
CORNERS = [((3, 0), (2, 1)), ((0, 1), (1, 2))]
WIDTH = (HIGH - LOW - 2 * ROUND) / 3


def bay_module(i):
    """Campata dritta: origine a metà, sul filo del muro, fronte +z."""
    m = Model(3220 + i)
    kinds, extra = STRAIGHT[i]
    _bay(m, ("line", (-WIDTH / 2, 0), (WIDTH / 2, 0), (0, 1)), 0.0, 1.0, kinds, extra)
    return m


def corner_module(i):
    """L'angolo tondo di nord-est con i suoi due ballatoi; origine al centro della stanza."""
    m = Model(3230 + i)
    run = _runs()[1]
    for half, kinds in enumerate(CORNERS[i]):
        _bay(m, run, half / 2, (half + 1) / 2, kinds, half == i)
    _corner_wall(m, run)
    for v in m.mesh.verts:
        v.co -= Vector((MID, 0, MID))
    return m


def placements():
    """Le righe [modello, x, y, z, giro] di campate e angoli per ruota.json."""
    rows, straight = [], 0
    for run, t0, t1 in bays():
        if run[0] == "line":
            p, n = point(run, (t0 + t1) / 2)
            rows.append([f"ruota_bay_{'abc'[straight % 3]}", round(p.x, 3), 0, round(p.z, 3),
                         round(math.degrees(angle_of(n)), 1)])
            straight += 1
    for k, spin in enumerate((0, -90, 180, 90)):
        rows.append([f"ruota_corner_{'ab'[k % 2]}", 12, 0, 12, spin])
    return rows


# --------------------------------------------------------------------------------------- volta

def _vault_point(base, t):
    """Sulla volta: da `base` sul filo del muro (t=0) al bordo dell'oculo (t=1)."""
    out = Vector((base.x - MID, 0, base.z - MID))
    top = Vector((MID, 0, MID)) + out.normalized() * OCULUS
    flat = Vector((base.x, 0, base.z)).lerp(top, t)
    return flat + Vector((0, SPRING + (APEX - SPRING) * math.sin(t * math.pi / 2), 0))


def vault():
    """La volta che copre il soffitto piatto: vele di conci, costoloni, anelli di travi."""
    m = Model(3212)
    r = m.random
    rings = 9
    s = 0.0
    for run, t0, t1 in bays():
        span = length(run) * (t1 - t0)
        cells = 4
        bases = [point(run, t0 + (t1 - t0) * i / cells)[0] for i in range(cells + 1)]
        for i in range(cells):
            for j in range(rings):
                a, b = j / rings, (j + 1) / rings
                quad = [_vault_point(bases[i], a), _vault_point(bases[i], b),
                        _vault_point(bases[i + 1], b), _vault_point(bases[i + 1], a)]
                normal = (quad[1] - quad[0]).cross(quad[3] - quad[0])
                uv = [((s + span * i / cells) / 4, a * 3), ((s + span * i / cells) / 4, b * 3),
                      ((s + span * (i + 1) / cells) / 4, b * 3), ((s + span * (i + 1) / cells) / 4, a * 3)]
                if normal.y > 0:
                    quad, uv = quad[::-1], uv[::-1]
                face(m, quad, uv, "ashlar_moss")
        s += span
        # Costolone di pietra con il listello di quercia, sopra ogni lesena.
        base, n = point(run, t0)
        pts = [_vault_point(base, j / 8) - Vector((0, 0.16, 0)) + n * (0.1 * (1 - j / 8)) for j in range(9)]
        curve(m, pts, 0.42, 0.36, "ashlar", 0.05)
        curve(m, [p - Vector((0, 0.24, 0)) for p in pts], 0.16, 0.14, DARK, 0.0)
        # Muschio e radici che pendono dalle vele.
        if r.random() < 0.6:
            mid = point(run, (t0 + t1) / 2)[0]
            hang = _vault_point(mid, r.uniform(0.1, 0.45))
            drape(m, hang.x, hang.y - 0.05, hang.z, r.uniform(0.5, 1.4), 0.2)
    every = [(run, t0, t1) for run, t0, t1 in bays()]
    for t, wide in ((0.3, 0.3), (0.68, 0.24)):
        pts = []
        for run, t0, t1 in every:
            steps = 1 if run[0] == "line" else 3
            pts += [_vault_point(point(run, t0 + (t1 - t0) * i / steps)[0], t) - Vector((0, 0.14, 0))
                    for i in range(steps)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            m.beam(a, b, wide, wide, DARK, bevel=0.03)
    return m


def oculus():
    """La grata tonda al colmo della volta, con la luce del giorno sopra (origine a 17.98)."""
    m = Model(3213)
    m.cylinder(OCULUS + 0.1, 0.04, (0, -0.02, 0), "daylight", "y", 32, bevel=0.0)
    for i in range(-5, 6):
        x = i * 0.39
        reach = math.sqrt(max(OCULUS ** 2 - x * x, 0.0))
        m.beam((x, -0.16, -reach), (x, -0.16, reach), 0.08, 0.08, IRON, bevel=0.0)
        m.beam((-reach, -0.23, x), (reach, -0.23, x), 0.08, 0.08, IRON, bevel=0.0)
    for i in range(28):
        a = math.tau * i / 28
        for radius, y, high in ((OCULUS + 0.22, -0.3, 0.5), (OCULUS + 0.68, -0.36, 0.3)):
            m.box((math.tau * radius / 28 - 0.03, high, 0.46), (math.sin(a) * radius, y, math.cos(a) * radius),
                  "ashlar_moss" if i % 3 == 0 else "ashlar", turn(a), bevel=0.06)
    for i in range(12):
        a = math.tau * (i + 0.4) / 12
        drape(m, math.sin(a) * 2.15, -0.55, math.cos(a) * 2.15, m.random.uniform(0.5, 1.8), 0.19)
    return m


# ------------------------------------------------------------------------------- muri in basso

# (muro, posizione lungo il muro): cascatelle lontane da porte, tacche e passaggi.
WALLS = {  # nome: (punto a 0 lungo il muro, angolo, verso di x locale)
    "n": (Vector((0, 0, LOW)), 0.0), "s": (Vector((24, 0, HIGH)), math.pi),
    "w": (Vector((LOW, 0, 24)), math.pi / 2), "e": (Vector((HIGH, 0, 0)), -math.pi / 2),
}
SPOUTS = {"n": (4.5, 14.1), "s": (1.5, 22.6), "w": (2.2, 14.0, 21.8), "e": (2.3, 15.2)}  # x o z del mondo
# Tratti di canale (in x o z del mondo): interrotto sopra il balcone dell'angolo sud-est.
CHANNEL = {"n": [(0.3, 23.7)], "s": [(0.3, 20.4)], "w": [(0.3, 23.7)], "e": [(0.3, 19.2)]}
CHANNEL_Y = 4.15


def _local(side, along):
    """Da coordinata di mondo lungo il muro a x locale del muro."""
    return {"n": along, "s": 24 - along, "w": 24 - along, "e": along}[side]


def channels():
    """Il canale di pietra lungo i muri, le cascatelle, le grate di scolo e le catene."""
    m = Model(3214)
    r = m.random
    for side, (origin, angle) in WALLS.items():
        def build():
            for a, b in CHANNEL[side]:
                x0, x1 = sorted((_local(side, a), _local(side, b)))
                n = int((x1 - x0) / 1.2) + 1
                step = (x1 - x0) / n
                for i in range(n):
                    x = x0 + (i + 0.5) * step
                    mat = "ashlar_moss" if r.random() < 0.55 else "ashlar"
                    m.box((step - 0.025, 0.14, 0.55), (x, CHANNEL_Y, 0.27), mat, bevel=0.03)
                    m.box((step - 0.025, 0.24, 0.13), (x, CHANNEL_Y + 0.17, 0.49), mat, bevel=0.0)
                    if i % 2 == 0:
                        m.box((0.3, 0.34, 0.38), (x, CHANNEL_Y - 0.22, 0.19), "ashlar", bevel=0.0)
                    if r.random() < 0.45:
                        drape(m, x, CHANNEL_Y + 0.1, 0.59, r.uniform(0.3, 1.1))
                m.box((x1 - x0, 0.04, 0.34), ((x0 + x1) / 2, CHANNEL_Y + 0.17, 0.24), "water", bevel=0.0)
            for along in SPOUTS[side]:
                x = _local(side, along)
                m.box((0.42, 0.16, 0.34), (x, CHANNEL_Y + 0.12, 0.66), "ashlar", bevel=0.04)
                pts = [(x, CHANNEL_Y + 0.22, 0.7), (x, CHANNEL_Y + 0.06, 0.86), (x, 3.2, 0.92), (x, 0.08, 0.96)]
                curve(m, pts, 0.13, 0.03, "water", 0.0)
                for dx in (-0.09, 0.1):
                    curve(m, [(x + dx * (1 + k * 0.25), p[1] - 0.1 * k, p[2] + 0.02) for k, p in enumerate(pts)],
                          0.035, 0.015, "water", 0.0)
                for _ in range(10):
                    size = r.uniform(0.02, 0.05)
                    m.box((size, size, size), (x + r.uniform(-0.3, 0.3), r.uniform(0.08, 0.4),
                                               0.96 + r.uniform(-0.2, 0.2)), "water", bevel=0.0)
                for k in range(4):
                    m.ring(0.18 + k * 0.08, 0.012, (x, 0.05 + k * 0.001, 0.95), "plaster", "y", 12, 3)
                # Grata di scolo a filo del pavimento.
                m.box((1.3, 0.025, 0.8), (x, 0.012, 0.9), "dark", bevel=0.0)
                for k in range(7):
                    m.box((0.05, 0.03, 0.82), (x - 0.54 + k * 0.18, 0.03, 0.9), IRON, bevel=0.0)
                # Striscia verde dove l'acqua bagna il muro, e la catena accanto.
                for _ in range(6):
                    cushion(m, (x + r.uniform(-0.45, 0.45), r.uniform(0.25, 3.6), 0.02), 0.3, 0.05)
                cx = x + (0.7 if x < 12 else -0.7)
                m.box((0.3, 0.3, 0.08), (cx, 3.75, 0.05), IRON, bevel=0.02)
                chain(m, (cx, 3.7, 0.16), (cx, r.uniform(1.0, 1.6), 0.16), 0.0, 0.14)
                m.ring(0.16, 0.035, (cx, 0.92 + r.uniform(0.0, 0.1), 0.16), RUST, "z", 10, 4)

        place(m, origin, angle, build)
    return m


def tally_wall():
    """Un tratto di muro del piano terra segnato dai turni, con la linea verde delle piene."""
    m = Model(3216)
    r = m.random
    marks(m, -1.65, 3.3, 10, 5)
    for _ in range(14):
        cushion(m, (r.uniform(-1.7, 1.7), 1.6 + r.uniform(-0.07, 0.1), 0.02), 0.3, 0.05)
    for _ in range(3):
        drape(m, r.uniform(-1.7, 1.7), r.uniform(3.6, 4.0), 0.08, r.uniform(0.5, 1.5))
    return m


def lamp():
    """La lanterna a braccio dei ballatoi (con la sua luce)."""
    m = Model(3215)
    lamp_at(m, 0, 0)
    return m


ALL = {
    "ruota_bay_a": lambda: bay_module(0), "ruota_bay_b": lambda: bay_module(1),
    "ruota_bay_c": lambda: bay_module(2), "ruota_corner_a": lambda: corner_module(0),
    "ruota_corner_b": lambda: corner_module(1), "ruota_vault": vault, "ruota_oculus": oculus,
    "ruota_channels": channels, "ruota_tally": tally_wall, "ruota_lamp": lamp,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/art/3d/environments/sentina"
    import sentina_model
    sentina_model.OUT = out
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
