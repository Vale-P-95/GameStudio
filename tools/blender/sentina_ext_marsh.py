"""I dintorni di Wyrmcrest (tavole 322, 323): la sponda lontana, il borgo dei barcaioli su palafitte,
i salici nodosi, i tronchi morti, canne, ninfee, barche, pontili, nasse e il sentiero che arriva al ponte.

Uso:  python tools/blender/sentina_ext_marsh.py [uscita] [nomi...]
Scrive i modelli out_marsh_*.glb e src/levels/sentina/data/exterior/marsh.json, che
SentinaExterior aggiunge alla disposizione. Coordinate di Godot (x, su, z), acqua a y = 0.
I pezzi grossi (case, pontili, barche) sono quelli di Stillmere, con i loro livelli di dettaglio.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sentina_model
from sentina_model import Matrix, Vector
from sentina_exterior import UP, Piece, crooked, leaf_card, limb, moss_clump
from sentina_castle import turn

import bmesh
from mathutils import noise

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
LAYOUT = os.path.join(ROOT, "src/levels/sentina/data/exterior/marsh.json")
if len(sys.argv) < 2:
    sentina_model.OUT = os.path.join(ROOT, "assets/art/3d/environments/sentina")

# Fette della carta del salice con un solo tralcio: (u0, u1, v in fondo).
WISPS = ((0.0, 0.17, 0.16), (0.81, 0.99, 0.09), (0.49, 0.67, 0.05), (0.16, 0.33, 0.33))


# --------------------------------------------------------------------------- salici e tronchi
def wisp(m, top, length, width, sway=0.25, segments=3):
    """Un tralcio sottile di salice, con la sua fetta della carta."""
    r = m.random
    a = r.uniform(0, math.pi)
    side = Vector((math.cos(a), 0, math.sin(a))) * width / 2
    drift = Vector((r.uniform(-1, 1), 0, r.uniform(-1, 1))) * sway
    u0, u1, low = r.choice(WISPS)
    top = Vector(top)
    previous = top
    for k in range(1, segments + 1):
        t, s = k / segments, (k - 1) / segments
        point = top - UP * (length * t) + drift * (t * t * length * 0.4)
        va, vb = 1 - (1 - low) * t, 1 - (1 - low) * s
        m.card((point - side, point + side, previous + side, previous - side), "willow",
               ((u0, va), (u1, va), (u1, vb), (u0, vb)))
        previous = point


def roots(m, foot, tall, count, sides):
    """Radici a ginocchio che affondano nel fango."""
    r = m.random
    for i in range(count):
        a = math.tau * i / count + r.uniform(-0.35, 0.35)
        out = Vector((math.cos(a), 0, math.sin(a)))
        far = tall * r.uniform(0.16, 0.3)
        limb(m, [foot + UP * tall * r.uniform(0.12, 0.2), foot + out * far * 0.4 + UP * tall * 0.07,
                 foot + out * far * 0.7 + UP * r.uniform(0.1, 0.5), foot + out * far - UP * 1.2],
             tall * r.uniform(0.032, 0.045), 0.05, "bark_dead", sides)


def braid(m, tall, height, strands, sides, lean, steps):
    """Il tronco nodoso: più fusti attorcigliati uno sull'altro. Ritorna l'asse."""
    r = m.random
    axis, p = [], Vector((0, -0.9, 0))
    for k in range(steps + 1):
        t = k / steps
        bend = Vector((math.sin(t * 4.2 + 1.0) * 0.45, 0, math.sin(t * 3.1) * 0.35)) * tall * 0.05
        axis.append(p + Vector((lean[0] * t * t, (height + 0.9) * t, lean[1] * t * t)) + bend)
    twist = r.uniform(2.2, 3.4) * r.choice((-1, 1))
    for s in range(strands):
        start = math.tau * s / strands
        path = []
        for k, c in enumerate(axis):
            t = k / steps
            a = start + twist * t
            off = tall * 0.052 * (1.25 - 0.75 * t) + noise.noise(Vector((k * 1.9, s * 3.1, 0))) * tall * 0.018
            path.append(c + Vector((math.cos(a), 0, math.sin(a))) * off)
        limb(m, path, tall * 0.056 * r.uniform(0.85, 1.15), tall * 0.022, "bark_dead", sides)
    return axis


def knots(m, axis, tall, count):
    """Nodi e moncherini sul tronco."""
    r = m.random
    for _ in range(count):
        k = r.randint(1, len(axis) - 2)
        a = r.uniform(0, math.tau)
        out = Vector((math.cos(a), r.uniform(-0.1, 0.6), math.sin(a))).normalized()
        foot = axis[k] + out * tall * 0.05
        limb(m, [foot, foot + out * tall * 0.05, foot + (out + UP * 0.7) * tall * 0.065],
             tall * 0.028, tall * 0.006, "bark_dead", 5)


def willow(seed, tall, tufts, strands=3, sides=7, steps=8):
    """Salice delle tavole: fusto attorcigliato, branche a gomito, tralci radi che lasciano vedere il legno."""
    m = Piece(seed)
    r = m.random
    lean = (r.uniform(-0.14, 0.14) * tall, r.uniform(-0.14, 0.14) * tall)
    axis = braid(m, tall, tall * 0.6, strands, sides, lean, steps)
    roots(m, Vector((0, 0, 0)), tall, 7 if sides > 5 else 4, max(sides - 2, 4))
    knots(m, axis, tall, 7 if sides > 5 else 2)
    tips = []
    arms = 6
    for i in range(arms):
        a = math.tau * i / arms + r.uniform(-0.35, 0.35)
        out = Vector((math.cos(a), 0, math.sin(a)))
        side = Vector((-out.z, 0, out.x))
        start = axis[-1 - (i % 3)]
        reach = tall * r.uniform(0.24, 0.42)
        rise = tall * (r.uniform(0.18, 0.34) if i % 3 else r.uniform(0.32, 0.42))
        path = [start,
                start + out * reach * 0.25 + UP * rise * 0.75 + side * r.uniform(-0.8, 0.8),
                start + out * reach * 0.55 + UP * rise + side * r.uniform(-0.6, 0.6),
                start + out * reach * 0.82 + UP * rise * r.uniform(0.8, 1.05),
                start + out * reach + UP * rise * r.uniform(0.45, 0.7) + side * r.uniform(-0.5, 0.5)]
        limb(m, path, tall * 0.038, tall * 0.006, "bark_dead", max(sides - 1, 4))
        tips += [path[-1], path[-2], path[-2].lerp(path[-3], 0.5), path[-1].lerp(path[-2], 0.5)]
        for k in (1, 2):
            b = a + r.uniform(0.7, 1.5) * r.choice((-1, 1))
            twig = crooked(m, path[k], (math.cos(b), 0.7, math.sin(b)), tall * 0.17, 3, 0.45, 0.2)
            limb(m, twig, tall * 0.012, 0.02, "bark_dead", 4)
            tips.append(twig[-1])
    r.shuffle(tips)
    for tip in tips[:tufts]:
        for k in range(9 if sides > 5 else 4):
            at = tip + Vector((r.uniform(-0.55, 0.55), r.uniform(-0.1, 0.4), r.uniform(-0.55, 0.55)))
            length = min(r.uniform(tall * 0.1, tall * 0.36), at.y - 0.3)
            if length > 0.5:
                wisp(m, at, length, r.uniform(0.34, 0.55) if sides > 5 else r.uniform(0.6, 0.95),
                     segments=3 if sides > 5 else 2)
    for _ in range(12 if sides > 5 else 3):
        k = r.randint(0, steps - 2)
        a = r.uniform(0, math.tau)
        out = Vector((math.cos(a), 0, math.sin(a)))
        leaf_card(m, axis[k] + out * tall * 0.1 + UP * r.uniform(0.2, 0.9), out, r.uniform(0.5, 1.1))
    return m


def snag(seed, tall):
    """Il tronco morto delle tavole: attorcigliato, spezzato in cima, rami ad artiglio e barbe."""
    m = Piece(seed)
    r = m.random
    lean = (r.uniform(-0.2, 0.2) * tall, r.uniform(-0.2, 0.2) * tall)
    axis = braid(m, tall, tall * 0.68, 3, 6, lean, 8)
    roots(m, Vector((0, 0, 0)), tall, 6, 5)
    knots(m, axis, tall, 5)
    top = axis[-1]
    # La cima spezzata in schegge.
    for i in range(4):
        a = math.tau * i / 4 + r.uniform(-0.5, 0.5)
        out = Vector((math.cos(a), 0, math.sin(a)))
        points = [top - UP * 0.4, top + out * tall * 0.05 + UP * tall * r.uniform(0.08, 0.16),
                  top + out * tall * r.uniform(0.05, 0.13) + UP * tall * r.uniform(0.18, 0.34)]
        limb(m, points, tall * 0.026, 0.01, "bark_dead", 5)
    for i in range(4):
        a = math.tau * i / 4 + r.uniform(-0.5, 0.5)
        k = r.randint(4, 7)
        arm = crooked(m, axis[k], (math.cos(a), 0.5, math.sin(a)), tall * r.uniform(0.28, 0.45), 5, 0.55)
        limb(m, arm, tall * 0.028, 0.015, "bark_dead", 5)
        for j in (2, 4):
            b = a + r.choice((-1.6, 1.6))
            claw = crooked(m, arm[j], (math.cos(b), 0.8, math.sin(b)), tall * 0.13, 3, 0.6)
            limb(m, claw, tall * 0.008, 0.006, "bark_dead", 3)
        for p in arm[2:4]:
            wisp(m, p, r.uniform(0.6, 1.8), r.uniform(0.22, 0.34), 0.15, 2)
    return m


# --------------------------------------------------------------------------- terra
def tuft(m, at, size):
    r = m.random
    at = Vector(at)
    for k in range(2):
        a = r.uniform(0, math.pi)
        side = Vector((math.cos(a), 0, math.sin(a))) * size * 0.45
        m.card((at - side, at + side, at + side + UP * size, at - side + UP * size), "cattail")


def rock(m, at, size, surface="crag_grey"):
    piece = bmesh.new()
    bmesh.ops.create_icosphere(piece, subdivisions=1, radius=1.0)
    r = m.random
    for v in piece.verts:
        v.co *= r.uniform(0.65, 1.35)
    bmesh.ops.scale(piece, vec=(size, size * r.uniform(0.45, 0.75), size * r.uniform(0.6, 1.1)), verts=piece.verts)
    sentina_model.TILE.setdefault("crag_grey", 6.0)
    m.add(piece, Vector(at), Matrix.Rotation(r.uniform(0, 6.3), 3, "Y"), surface, 0, 0.0)


def strip(m, a, b, surface, tile=3.0):
    """Una fascia di quadrilateri tra due spezzate."""
    for i in range(len(a) - 1):
        corners = (a[i], a[i + 1], b[i + 1], b[i])
        m.card(corners, surface, [(c.x / tile, (c.z + c.y) / tile) for c in corners])


def bank(seed, length, depth, high):
    """Un lembo di sponda: dosso muschioso, riva di fango, ciuffi, sassi e un tronco caduto."""
    m = Piece(seed)
    r = m.random
    n = 14
    lines = [[] for _ in range(7)]
    # (quota relativa del fondo, quota): dalla riva di dietro a quella davanti.
    profile = ((-1.0, -0.9), (-0.82, 0.18), (-0.45, 0.75), (0.0, 1.0), (0.42, 0.7), (0.8, 0.16), (1.0, -0.9))
    for i in range(n + 1):
        t = i / n
        x = -length / 2 + length * t
        fat = max(math.sin(math.pi * (0.04 + 0.92 * t)), 0.0) ** 0.55
        wob = 1.0 + noise.noise(Vector((i * 0.71, seed, 0.3))) * 0.6
        for j, (f, h) in enumerate(profile):
            lift = noise.noise(Vector((i * 0.9, j * 1.3, seed))) * 0.45
            y = h if h < 0 else h * high * (0.65 + lift) * fat + 0.06
            lines[j].append(Vector((x + r.uniform(-0.6, 0.6), y, f * depth / 2 * fat * wob)))
    for j in range(6):
        strip(m, lines[j + 1], lines[j], "straw_dark" if j in (0, 5) else "moss")
    for end in (0, n):
        m.card([lines[j][end] for j in range(7)][::(1 if end else -1)], "straw_dark",
               [(j * 0.3, 0) for j in range(7)])

    def top(x, z):
        i = min(max(int((x / length + 0.5) * n), 0), n)
        near = min(range(1, 6), key=lambda j: abs(lines[j][i].z - z))
        return Vector((x, lines[near][i].y - 0.05, lines[near][i].z))

    for _ in range(int(length * 1.5)):
        tuft(m, top(r.uniform(-0.46, 0.46) * length, r.uniform(-0.4, 0.4) * depth), r.uniform(0.6, 1.5))
    for _ in range(int(length * 0.3)):
        p = top(r.uniform(-0.45, 0.45) * length, r.choice((-1, 1)) * r.uniform(0.36, 0.48) * depth)
        rock(m, p, r.uniform(0.3, 1.1))
    for _ in range(int(length * 0.25)):
        moss_clump(m, top(r.uniform(-0.45, 0.45) * length, r.uniform(-0.3, 0.3) * depth), r.uniform(0.7, 1.8))
    a = top(-length * 0.2, depth * 0.1) + UP * 0.25
    b = a + Vector((length * 0.16, -0.1, depth * 0.3))
    limb(m, [a, a.lerp(b, 0.5) + UP * 0.2, b], 0.34, 0.2, "bark_dead", 6)
    for _ in range(3):
        p = top(r.uniform(-0.4, 0.4) * length, r.uniform(-0.3, 0.3) * depth)
        limb(m, crooked(m, p - UP * 0.2, (r.uniform(-0.3, 0.3), 1, 0), r.uniform(1.2, 3.0), 4, 0.35),
             0.22, 0.03, "bark_dead", 5)
    return m


# --------------------------------------------------------------------------- sentiero
PATH_START, PATH_END = 58.0, 96.0


def path_at(z):
    """Centro, quota e mezza larghezza del sentiero alla distanza z."""
    t = (z - PATH_START) / (PATH_END - PATH_START)
    return 5.0 * math.sin(t * math.pi * 1.5) * min(t * 3, 1.0), 0.84 - 0.2 * min(t * 2, 1.0), 3.4 - 1.5 * min(t * 2.5, 1.0)


def path():
    """L'arrivo al ponte: un argine che serpeggia dalla sponda, lastre sconnesse, paletti e funi."""
    m = Piece(58)
    r = m.random
    n = 40
    zs = [PATH_START - 0.2 + (PATH_END - PATH_START + 0.2) * i / n for i in range(n + 1)]
    lines = [[] for _ in range(6)]
    for i, z in enumerate(zs):
        x, y, half = path_at(z)
        j = noise.noise(Vector((i * 0.6, 0.5, 0)))
        for k, (off, h) in enumerate(((-half - 1.5 - j, -0.9), (-half - 0.55 - j * 0.5, 0.12), (-half, y),
                                      (half, y), (half + 0.55 + j * 0.5, 0.12), (half + 1.5 + j, -0.9))):
            lines[k].append(Vector((x + off, h, z)))
    for k, surface in enumerate(("straw_dark", "moss", "turf", "moss", "straw_dark")):
        strip(m, lines[k], lines[k + 1], surface)
    # Le lastre: fitte e larghe verso il ponte, poi rade nel fango.
    z = PATH_START
    while z < PATH_END - 1:
        x, y, half = path_at(z)
        t = (z - PATH_START) / (PATH_END - PATH_START)
        at = -half + 0.25
        while at < half - 0.5:
            wide = r.uniform(0.6, 1.3)
            if r.random() > t * 1.1 and at + wide < half:
                m.box((wide - 0.08, 0.14, r.uniform(0.6, 0.95)), (x + at + wide / 2, y - 0.02 + r.uniform(0, 0.03), z),
                      "ashlar_moss" if r.random() < 0.5 else "ashlar", turn(r.uniform(-0.15, 0.15)), bevel=0.04,
                      jitter=0.05)
            at += wide
        z += 0.95
    for side in (-1, 1):
        previous = None
        z = PATH_START + 1.0 + (side + 1) * 0.6
        while z < PATH_END - 4:
            x, y, half = path_at(z)
            foot = Vector((x + side * (half + 0.12), y - 0.5, z))
            high = r.uniform(1.15, 1.6)
            top = foot + Vector((r.uniform(-0.12, 0.12), high, r.uniform(-0.12, 0.12)))
            m.beam(foot, top, 0.2, 0.2, "wood_salt_scuro", 0.03)
            m.ring(0.12, 0.035, top - UP * 0.18, "rope", "y", 8, 4)
            if previous is not None and z < 74:
                mid = previous.lerp(top, 0.5) - UP * 0.45
                m.beam(previous - UP * 0.18, mid, 0.05, 0.05, "rope", 0.0)
                m.beam(mid, top - UP * 0.18, 0.05, 0.05, "rope", 0.0)
            previous = top
            z += 3.2
    for _ in range(230):
        z = r.uniform(PATH_START + 0.5, PATH_END - 1)
        x, y, half = path_at(z)
        side = r.choice((-1, 1))
        off = r.uniform(half - 0.15, half + 1.0)
        tuft(m, (x + side * off, y - 0.1 if off < half else y - 0.5, z), r.uniform(0.35, 1.0))
    for _ in range(40):
        z = r.uniform(PATH_START + 0.5, PATH_END - 1)
        x, y, half = path_at(z)
        rock(m, (x + r.choice((-1, 1)) * (half + r.uniform(0.2, 0.9)), r.uniform(0.05, 0.3), z), r.uniform(0.2, 0.6))
    return m


# --------------------------------------------------------------------------- acqua
def stakes(seed=81):
    """Una fila di pali storti con una fune e stracci di rete (lunga 9 m)."""
    m = Piece(seed)
    r = m.random
    previous = None
    for i in range(8):
        foot = Vector((-4.5 + i * 1.28 + r.uniform(-0.2, 0.2), -0.9, r.uniform(-0.25, 0.25)))
        top = foot + Vector((r.uniform(-0.25, 0.25), r.uniform(1.5, 2.4), r.uniform(-0.25, 0.25)))
        limb(m, [foot, foot.lerp(top, 0.5), top], 0.12, 0.07, "wood_salt_scuro", 6)
        if previous is not None and i % 4 != 3:
            mid = previous.lerp(top, 0.5) - UP * 0.35
            m.beam(previous, mid, 0.04, 0.04, "rope", 0.0)
            m.beam(mid, top, 0.04, 0.04, "rope", 0.0)
            if i % 3 == 1:
                for k in range(5):
                    a, b = previous.lerp(top, k / 4) - UP * 0.2, previous.lerp(top, (k + 1) / 5) - UP * 1.1
                    m.beam(a, b, 0.018, 0.018, "rope", 0.0)
        previous = top
        moss_clump(m, (foot.x, 0.03, foot.z), r.uniform(0.12, 0.25))
    return m


def weir():
    """La peschiera: due ali di graticcio a imbuto e la nassa di vimini in punta."""
    m = Piece(83)
    r = m.random
    for side in (-1, 1):
        rows = []
        for i in range(10):
            t = i / 9
            at = Vector((side * (4.2 - 3.7 * t), 0.0, -3.0 + 5.0 * t))
            high = r.uniform(0.7, 1.15)
            m.beam(at - UP * 0.9, at + UP * high + Vector((r.uniform(-0.1, 0.1), 0, r.uniform(-0.1, 0.1))),
                   0.1, 0.1, "wood_salt_scuro", 0.0)
            rows.append(at)
        for i in range(9):
            for k, h in enumerate((0.08, 0.28, 0.48)):
                weave = Vector((0, 0, 0.07 if (i + k) % 2 else -0.07))
                m.beam(rows[i] + UP * h - weave, rows[i + 1] + UP * h + weave, 0.05, 0.08, "rope", 0.0)
    # La nassa: cerchi decrescenti e stecche.
    mouths = ((2.1, 0.55), (2.6, 0.5), (3.2, 0.42), (3.8, 0.3), (4.3, 0.12))
    for z, rad in mouths:
        m.ring(rad, 0.035, (0, 0.14, z), "rope", "z", 10, 4)
    for i in range(10):
        a = math.tau * i / 10
        for (za, ra), (zb, rb) in zip(mouths, mouths[1:]):
            m.beam((math.cos(a) * ra, 0.14 + math.sin(a) * ra, za), (math.cos(a) * rb, 0.14 + math.sin(a) * rb, zb),
                   0.035, 0.035, "wood_salt", 0.0)
    for x, z in ((-0.9, 3.0), (0.9, 3.5)):
        limb(m, [(x, -0.9, z), (x * 0.95, 0.4, z), (x * 0.9, 1.3, z)], 0.09, 0.06, "wood_salt_scuro", 6)
    return m


def lilies():
    """Una chiazza di ninfee con qualche fiore (si ripete a decine)."""
    m = Piece(85)
    r = m.random
    placed = []
    while len(placed) < 17:
        x, z, size = r.gauss(0, 0.9), r.gauss(0, 0.8), r.uniform(0.16, 0.42)
        if any((x - a) ** 2 + (z - b) ** 2 < (size + c) ** 2 * 0.8 for a, b, c in placed):
            continue
        placed.append((x, z, size))
        spin, y = r.uniform(0, math.tau), r.uniform(0.015, 0.045)
        surface = "moss" if len(placed) % 3 else "banner_sage"
        rim = [Vector((x + math.cos(spin + k * 0.8) * size, y, z + math.sin(spin + k * 0.8) * size))
               for k in range(8)]
        centre = Vector((x, y + 0.01, z))
        for a, b in zip(rim, rim[1:]):
            m.card((centre, b, a), surface, ((0.5, 0.5), (b.x, b.z), (a.x, a.z)))
    for x, z, size in placed[::6]:
        heart = Vector((x, 0.06, z))
        for k in range(7):
            a = math.tau * k / 7
            out = Vector((math.cos(a), 0, math.sin(a)))
            side = Vector((-out.z, 0, out.x)) * 0.05
            m.card((heart, heart + out * 0.11 + side + UP * 0.05, heart + out * 0.19 + UP * 0.11,
                    heart + out * 0.11 - side + UP * 0.05), "cream")
        m.box((0.07, 0.07, 0.07), heart + UP * 0.05, "cream", bevel=0.0)
    return m


MODELS = {
    "out_marsh_willow_a": lambda: willow(12, 13.0, 30),
    "out_marsh_willow_b": lambda: willow(29, 10.5, 26),
    "out_marsh_willow_far": lambda: willow(41, 11.0, 18, 2, 5, 5),
    "out_marsh_snag_a": lambda: snag(7, 11.0),
    "out_marsh_snag_b": lambda: snag(19, 8.0),
    "out_marsh_bank_a": lambda: bank(5, 44.0, 18.0, 1.35),
    "out_marsh_bank_b": lambda: bank(9, 30.0, 13.0, 1.0),
    "out_marsh_path": path,
    "out_marsh_stakes": stakes,
    "out_marsh_weir": weir,
    "out_marsh_lilies": lilies,
}


# --------------------------------------------------------------------------- disposizione
def yaw_to(x, z, tx=0.0, tz=0.0):
    """Gradi per girare il fronte (+z) di un pezzo posato in (x, z) verso (tx, tz)."""
    return math.degrees(math.atan2(tx - x, tz - z))


def layout():
    r = random.Random(3223)
    data = {key: [] for key in ("models", "marsh", "reeds", "lamps", "solids", "smoke")}

    def row(key, name, x, y, z, yaw, size):
        data[key].append([name, round(x, 2), round(y, 2), round(z, 2), round(yaw % 360, 1), round(size, 3)])

    def put(name, x, y, z, yaw=0.0, size=1.0):
        row("models", "out_marsh_" + name, x, y, z, yaw, size)

    def kit(name, x, z, yaw=0.0, size=1.0, y=0.0):
        row("marsh", "marsh_" + name, x, y, z, yaw, size)

    def reed(x, z, spread, count, size, y=0.0):
        for _ in range(count):
            px, pz = x + r.gauss(0, spread), z + r.gauss(0, spread)
            cx, _, half = path_at(min(max(pz, PATH_START), PATH_END))
            if (abs(px) < 3.4 and 14 < pz < 58) or (55 < pz < 97 and abs(px - cx) < half + 0.9) \
                    or (-25 < px < 29 and -19 < pz < 34):
                continue
            data["reeds"].append([round(px, 2), y, round(pz, 2), round(r.uniform(0, 360)),
                                  round(size * r.uniform(0.7, 1.3), 2)])

    # La sponda lontana: un anello di lembi con canali in mezzo, poi un secondo più velato.
    for ring, count, size, offset in ((100.0, 17, 1.0, 0.0), (142.0, 15, 1.5, 0.5)):
        for i in range(count):
            a = math.tau * (i + offset) / count
            rad = ring + (r.uniform(-7, 7) if i else 0.0)
            x, z = math.sin(a) * rad, math.cos(a) * rad
            put("bank_%s" % "ab"[(i % 3) == 2], x, 0.0, z, math.degrees(a) + 180 + (r.uniform(-12, 12) if i else 0),
                size * r.uniform(0.9, 1.15))
            if ring < 120:
                for _ in range(2):
                    b = a + r.uniform(-0.13, 0.13)
                    d = rad + r.uniform(-1, 5)
                    name = r.choice(("willow_far", "willow_far", "snag_b"))
                    if abs(math.sin(b) * d) > 7 or math.cos(b) < 0:
                        put(name, math.sin(b) * d, 0.4, math.cos(b) * d, r.uniform(0, 360), r.uniform(0.75, 1.15))
                for _ in range(4):
                    b = a + r.uniform(-0.17, 0.17)
                    reed(math.sin(b) * (rad - 9.5), math.cos(b) * (rad - 9.5), 1.6, 11, 1.2)
    # Lembi più vicini che chiudono le vedute ai lati.
    for x, z, size in ((-88.0, 34.0, 1.0), (-84.0, 8.0, 0.8), (74.0, 46.0, 0.9), (82.0, -30.0, 1.0),
                       (-34.0, -78.0, 0.8), (26.0, 84.0, 0.7), (-28.0, 82.0, 0.75)):
        put("bank_b", x, 0.0, z, yaw_to(x, z), size)
        reed(x * 0.93, z * 0.93, 3.5, 30, 1.15)

    # Il sentiero che arriva al ponte.
    put("path", 0, 0, 0)
    z = PATH_START
    while z < PATH_END - 0.1:
        step = min(4.0, PATH_END - z)
        (xa, ya, ha), (xb, yb, _) = path_at(z), path_at(z + step)
        heading = math.degrees(math.atan2(xb - xa, step))
        data["solids"].append([round(v, 3) for v in ((xa + xb) / 2, (ya + yb) / 2 - 0.3, z + step / 2,
                                                     ha * 2, 0.6, math.hypot(step, xb - xa) + 0.25, heading, 0.0)])
        z += step
    for z, side in ((66.0, -1), (80.0, 1), (92.0, -1)):
        x, y, half = path_at(z)
        kit("lamp_post", x + side * (half + 0.7), z, yaw_to(x + side * half, z, x, z), 1.0, y - 0.2)
        data["lamps"].append([round(x + side * (half + 0.3), 2), 3.0, z, 1.1, 7.0])
    for name, z, off, yaw, size in (("marker_stakes", 70.0, 5.5, 20, 1.1), ("heron_totem", 84.0, -3.6, 160, 1.0),
                                    ("stone_cairn", 93.0, 3.2, 200, 1.0), ("old_posts", 76.0, -7.0, 60, 1.0)):
        kit(name, path_at(z)[0] + off, z, yaw, size)
    for z in range(60, 96, 4):
        for side in (-1, 1):
            x, _, half = path_at(z)
            reed(x + side * (half + 3.4), z, 0.8, 4, 0.65)

    # Il borgo dei barcaioli sulla sponda di ponente, con le porte verso la rocca.
    houses = (("house_small", -68.0, 50.0, 1.0), ("stilt_hut", -75.0, 40.0, 0.95), ("house_gable", -68.0, 29.0, 1.0),
              ("smokehouse", -77.0, 17.0, 0.95), ("house_small", -76.0, -5.0, 0.9), ("stilt_hut", -63.0, 60.0, 0.85),
              ("house_two", -82.0, 52.0, 0.95))
    for name, x, z, size in houses:
        yaw = yaw_to(x, z) + r.uniform(-14, 14)
        kit(name, x, z, yaw, size)
        a = math.radians(yaw)
        data["lamps"].append([round(x + math.sin(a) * 4.4, 2), 3.4, round(z + math.cos(a) * 4.4, 2), 0.9, 7.0])
        reed(x - 3.0, z + 5.0, 1.2, 9, 1.0)
    for i in (0, 2, 3):
        name, x, z, size = houses[i]
        data["smoke"].append([x, round(7.9 * size + (2.8 if name == "smokehouse" else 0.0), 2), z])
    # Passerelle tra le case e pontili verso l'acqua aperta.
    for (_, xa, za, _), (_, xb, zb, _) in zip(houses[:4], houses[1:5]):
        dx, dz = xb - xa, zb - za
        pieces = max(int((math.hypot(dx, dz) - 4.0) / 4.0), 1)
        for k in range(pieces):
            t = (k + 1) / (pieces + 1)
            kit("boardwalk_4", xa + dx * t - 1.0, za + dz * t, math.degrees(math.atan2(dx, dz)) + r.uniform(-6, 6))
    for x, z, reach in ((-62.0, 31.0, 2), (-62.0, 21.0, 2)):
        yaw = yaw_to(x, z, -20.0, z - 6.0)
        a = math.radians(yaw)
        for k in range(reach):
            kit("pier_4", x + math.sin(a) * 4.0 * k, z + math.cos(a) * 4.0 * k, yaw)
        kit("pier_end", x + math.sin(a) * 4.0 * reach, z + math.cos(a) * 4.0 * reach, yaw)
    for name, x, z, yaw in (("boat_skiff", -52.0, 34.5, 75), ("boat_fisher", -49.0, 27.0, 110),
                            ("reed_boat", -50.0, 19.0, 85), ("boat_skiff", -46.0, 10.0, 130),
                            ("boat_raft", -46.0, 58.0, 20), ("eel_rack", -61.0, 34.5, 100),
                            ("net_frame", -66.0, 16.5, 100), ("fish_traps", -54.0, 24.0, 40),
                            ("fish_traps", -57.0, 17.5, 130), ("mooring_cluster", -53.0, 31.0, 0)):
        kit(name, x, z, yaw)

    # Barche alla deriva, nasse, peschiere e file di pali.
    for name, x, z, yaw, size in (("boat_skiff", -33.0, 26.0, 33, 1.0), ("reed_boat", 40.0, 8.0, 140, 1.0),
                                  ("boat_skiff", 24.0, -40.0, 72, 1.0), ("boat_fisher", 36.0, 62.0, 250, 1.0),
                                  ("boat_raft", -30.0, -42.0, 10, 0.9)):
        kit(name, x, z, yaw, size)
    for x, z, yaw in ((-42.0, 12.0, 70), (37.0, 40.0, 220), (-16.0, 72.0, 160), (44.0, -30.0, 300)):
        put("weir", x, 0.0, z, yaw)
    for x, z, yaw, size in ((-30.0, 47.0, 25, 1.0), (37.0, 50.0, 118, 1.0), (-48.0, -8.0, 80, 1.15),
                            (48.0, -2.0, 100, 1.0), (-13.0, 78.0, 70, 0.9), (16.0, 72.0, 115, 1.0),
                            (14.0, -46.0, 5, 1.2), (-55.0, 62.0, 140, 1.0)):
        put("stakes", x, 0.0, z, yaw, size)
        reed(x, z + 2.0, 1.4, 8, 0.9)

    # I salici nodosi e i tronchi morti: quinte vicine alla rocca e lungo l'arrivo.
    for name, x, z, size in (
            ("willow_a", -35.0, 24.0, 1.0), ("snag_a", -26.5, -6.0, 1.05), ("willow_b", -35.0, 47.0, 1.05),
            ("willow_a", -18.0, 66.0, 0.85), ("snag_b", -10.0, 63.0, 0.8), ("willow_b", 13.0, 76.0, 1.0),
            ("snag_a", 23.0, 66.0, 0.85), ("willow_a", 41.0, 19.0, 1.05), ("snag_a", 31.0, 6.0, 1.1),
            ("willow_b", 30.0, -19.0, 1.1), ("willow_a", -38.0, -36.0, 1.1), ("snag_b", -16.0, -33.0, 1.3),
            ("willow_b", 8.0, -42.0, 1.15), ("willow_a", -20.0, 93.0, 0.9), ("willow_b", 12.0, 95.0, 0.95),
            ("snag_b", -62.0, 70.0, 1.2), ("willow_a", -80.0, 63.0, 1.0), ("willow_b", -83.0, 27.0, 1.1)):
        put(name, x, 0.0, z, r.uniform(0, 360), size)
        reed(x + r.uniform(-2, 2), z + r.uniform(-2, 2), 1.7, 14, 0.95)
    # Ninfee a chiazze nell'acqua ferma.
    spots = 0
    while spots < 70:
        a, rad = r.uniform(0, math.tau), r.uniform(22, 70)
        x, z = math.sin(a) * rad, math.cos(a) * rad + 6
        cx, _, half = path_at(min(max(z, PATH_START), PATH_END))
        if (-27 < x < 29 and -20 < z < 36) or (z > 46 and abs(x - cx) < half + 3.5) or (-86 < x < -56 and 0 < z < 64):
            continue
        put("lilies", x, 0.0, z, r.uniform(0, 360), r.uniform(0.7, 1.5))
        spots += 1
    return data


def write():
    os.makedirs(os.path.dirname(LAYOUT), exist_ok=True)
    with open(LAYOUT, "w", encoding="utf-8") as out:
        text = json.dumps(layout(), separators=(", ", ": "))
        out.write(text.replace("]], ", "]],\n").replace("], [", "],\n[") + "\n")
    print("layout", LAYOUT)


if __name__ == "__main__":
    wanted = sys.argv[2:] or list(MODELS) + ["layout"]
    for name in wanted:
        if name == "layout":
            write()
        else:
            MODELS[name]().export(name)
