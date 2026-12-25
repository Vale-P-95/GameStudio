"""Il dormitorio dei turni della Sentina (tavole 307 e 316): letti a castello con le coperte diverse,
mantelli, stivali, stufa, tavolata, fuoco, lanterne, fili da stendere, mensole. Zero crediti.

Uso:  python tools/blender/sentina_dormitorio.py [uscita] [nomi...]
Origine a terra (o sul muro / al gancio per i pezzi appesi), fronte verso +z, metri, coordinate come
in Godot. I materiali sono solo nomi, vestiti in gioco da SentinaProps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_model
from sentina_model import Model, Matrix, Vector
import bmesh

for extra in ("cream", "glass_violet", "daylight", "moss", "banner_sage"):
    sentina_model.TILE.setdefault(extra, 2.0)

OAK, DARK, MOSS = "wood_salt", "wood_salt_scuro", "wood_salt_muschio"
IRON, RUST = "iron_worn_nero", "iron_worn_ruggine"
SAGE, OCHRE, LINEN, CREAM = "cloth_sage", "cloth_rust", "plaster", "cream"
ID = Matrix.Identity(3)


def yaw(a):
    return Matrix.Rotation(a, 3, "Y")


# ---------------------------------------------------------------- forme

def loft(m, rings, surface, at=(0, 0, 0), basis=None, cap=True):
    """Superficie chiusa che passa per anelli di punti (tutti con lo stesso numero di vertici)."""
    piece = bmesh.new()
    rows = [[piece.verts.new(p) for p in ring] for ring in rings]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            piece.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if cap:
        piece.faces.new(rows[0])
        piece.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
    m.add(piece, Vector(at), basis or ID, surface, 1, 0.0)


def oval(y, rx, rz, sides=10, cx=0.0, cz=0.0, fold=0.0, phase=0.0, waves=5):
    out = []
    for j in range(sides):
        a = math.tau * j / sides
        k = 1.0 + fold * math.sin(a * waves + phase)
        out.append(Vector((cx + math.cos(a) * rx * k, y, cz + math.sin(a) * rz * k)))
    return out


def lathe(m, profile, surface, at, sides=12):
    """Vaso, scodella o coppa: `profile` è una lista di (raggio, quota)."""
    loft(m, [oval(y, r, r, sides) for r, y in profile], surface, at)


def sheet(m, fn, nu, nv, thick, surface, at=(0, 0, 0), basis=None):
    """Un telo con il suo spessore: fn(u, v) con u, v in [0, 1]."""
    piece = bmesh.new()
    pts = [[fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    norms = []
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            du = pts[min(i + 1, nu)][j] - pts[max(i - 1, 0)][j]
            dv = pts[i][min(j + 1, nv)] - pts[i][max(j - 1, 0)]
            n = du.cross(dv)
            row.append(n.normalized() if n.length > 1e-6 else Vector((0, 1, 0)))
        norms.append(row)
    top = [[piece.verts.new(pts[i][j] + norms[i][j] * thick / 2) for j in range(nv + 1)] for i in range(nu + 1)]
    low = [[piece.verts.new(pts[i][j] - norms[i][j] * thick / 2) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            piece.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            piece.faces.new((low[i][j], low[i][j + 1], low[i + 1][j + 1], low[i + 1][j]))
    for i in range(nu):
        for j, flip in ((0, False), (nv, True)):
            quad = (top[i][j], low[i][j], low[i + 1][j], top[i + 1][j])
            piece.faces.new(quad[::-1] if flip else quad)
    for j in range(nv):
        for i, flip in ((0, True), (nu, False)):
            quad = (top[i][j], low[i][j], low[i][j + 1], top[i][j + 1])
            piece.faces.new(quad[::-1] if flip else quad)
    bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
    m.add(piece, Vector(at), basis or ID, surface, 0, 0.0)


def rope(m, a, b, sag=0.1, thick=0.022, parts=6):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, k / parts) - Vector((0, sag * 4 * (k / parts) * (1 - k / parts), 0)) for k in range(parts + 1)]
    for p, q in zip(pts, pts[1:]):
        m.beam(p, q + (q - p) * 0.06, thick, thick, "rope", bevel=0.0)


def serpent_button(m, at, r=0.055):
    """Il bottone d'argento con il serpente a S (dettaglio della tavola 307), rivolto a +z."""
    x, y, z = at
    m.cylinder(r, 0.018, (x, y, z), IRON, "z", 12, 0.85, 0.004)
    m.ring(r * 0.86, r * 0.1, (x, y, z + 0.01), CREAM, "z", 12, 4)
    pts = []
    for k in range(9):
        t = k / 8
        pts.append(Vector((x + math.sin(t * math.tau) * r * 0.36, y + r * (0.55 - 1.1 * t), z + 0.014)))
    for p, q in zip(pts, pts[1:]):
        m.beam(p, q + (q - p) * 0.3, r * 0.17, 0.008, CREAM, bevel=0.0)
    m.box((r * 0.3, r * 0.2, 0.01), pts[0] + Vector((r * 0.14, 0, 0)), CREAM, bevel=0.0)


def flame(m, x, y, z, r, h):
    loft(m, [oval(0, r * 0.6, r * 0.6, 6), oval(h * 0.25, r, r, 6), oval(h * 0.65, r * 0.55, r * 0.55, 6, 0.02),
             oval(h, r * 0.04, r * 0.04, 6, -0.01)], "glow", (x, y, z))


def candle(m, x, y, z, high=0.16):
    m.cylinder(0.028, high, (x, y + high / 2, z), CREAM, "y", 7, bevel=0.0)
    flame(m, x, y + high, z, 0.018, 0.07)


def mug(m, x, y, z, surface=IRON):
    lathe(m, [(0.05, 0.0), (0.062, 0.02), (0.062, 0.13), (0.07, 0.14), (0.052, 0.14), (0.048, 0.1)], surface,
          (x, y, z), 9)
    m.ring(0.038, 0.011, (x + 0.075, y + 0.07, z), surface, "z", 8, 4)


def bowl(m, x, y, z, surface=OAK, r=0.11, food=None):
    lathe(m, [(r * 0.45, 0.0), (r * 0.85, 0.025), (r, 0.075), (r * 0.9, 0.082), (r * 0.72, 0.038)], surface,
          (x, y, z), 11)
    if food:
        m.cylinder(r * 0.72, 0.012, (x, y + 0.046, z), food, "y", 9, bevel=0.0)


def pot(m, x, y, z, r=0.2, ladle=True):
    lathe(m, [(r * 0.55, 0.0), (r * 0.95, r * 0.3), (r * 1.05, r * 0.75), (r * 0.82, r * 1.15),
              (r * 0.95, r * 1.3), (r * 0.8, r * 1.3), (r * 0.74, r * 1.12)], IRON, (x, y, z), 14)
    m.ring(r * 0.9, 0.016, (x, y + r * 1.31, z), RUST, "y", 16, 4)
    for s in (-1.0, 1.0):
        m.ring(r * 0.22, 0.016, (x + s * r * 1.02, y + r * 0.95, z), IRON, "z", 8, 4)
    m.cylinder(r * 0.74, 0.015, (x, y + r * 1.13, z), "dark", "y", 12, bevel=0.0)
    if ladle:
        m.beam((x + r * 0.2, y + r, z), (x + r * 1.25, y + r * 2.15, z + 0.04), 0.028, 0.028, IRON, bevel=0.0)


def jar(m, x, y, z, surface, h=0.22, r=0.08):
    lathe(m, [(r * 0.7, 0.0), (r, h * 0.25), (r * 0.95, h * 0.62), (r * 0.5, h * 0.82), (r * 0.62, h)], surface,
          (x, y, z), 9)
    m.cylinder(r * 0.55, 0.035, (x, y + h + 0.012, z), OAK, "y", 8, bevel=0.0)


def folded(m, x, y, z, w, d, surface, layers=3, angle=0.0):
    for i in range(layers):
        m.box((w * (1 - 0.04 * i), 0.052, d * (1 - 0.05 * i)), (x, y + 0.028 + i * 0.053, z), surface,
              yaw(angle + 0.05 * (i % 2)), bevel=0.022)


def roll(m, x, y, z, long, r, surface, angle=0.0):
    """Coperta arrotolata e legata, asse lungo x prima di ruotare."""
    basis = yaw(angle)
    rings = []
    for k, scale in ((0, 0.82), (0.06, 1.0), (0.5, 0.95), (0.94, 1.0), (1.0, 0.82)):
        cx = -long / 2 + long * k
        rings.append([Vector((cx, math.sin(math.tau * j / 10) * r * scale, math.cos(math.tau * j / 10) * r * scale))
                      for j in range(10)])
    loft(m, rings, surface, (x, y + r, z), basis)
    for s in (-0.28, 0.28):
        m.ring(r * 1.0, 0.012, Vector((x, y + r, z)) + basis @ Vector((long * s, 0, 0)), "rope", "x", 10, 4)


def boot(m, x, y, z, angle=0.0, surface=DARK, fallen=False):
    """Uno stivale alto con il risvolto e la suola."""
    basis = yaw(angle)
    if surface == OAK:
        surface = MOSS
    if fallen:
        basis = basis @ Matrix.Rotation(1.5, 3, "Z")
        y += 0.075
    at = (x, y, z)
    loft(m, [oval(0.025, 0.07, 0.135, 10, 0, 0.055), oval(0.08, 0.072, 0.13, 10, 0, 0.05),
             oval(0.13, 0.068, 0.085, 10, 0, 0.012), oval(0.24, 0.064, 0.07, 10),
             oval(0.36, 0.077, 0.084, 10), oval(0.375, 0.074, 0.08, 10)], surface, at, basis)
    loft(m, [oval(0.0, 0.078, 0.145, 10, 0, 0.055), oval(0.028, 0.078, 0.145, 10, 0, 0.055)], IRON, at, basis)
    loft(m, [oval(0.33, 0.084, 0.092, 10), oval(0.382, 0.088, 0.096, 10)], RUST if surface == DARK else DARK, at, basis)


def pair(m, x, y, z, angle=0.0, surface=DARK):
    side = yaw(angle) @ Vector((0.095, 0, 0))
    boot(m, x - side.x, y, z - side.z, angle + 0.1, surface)
    boot(m, x + side.x, y, z + side.z, angle - 0.12, surface)


def cloak(m, x, top, z, surface, long=1.15, phase=0.0, button=True):
    """Mantello bagnato appeso: cappuccio, pieghe che si allargano, cintura e bottone."""
    rings = []
    for t, rx, rz, fold in ((0.0, 0.06, 0.05, 0.0), (0.1, 0.17, 0.075, 0.05), (0.22, 0.2, 0.09, 0.09),
                            (0.45, 0.19, 0.085, 0.16), (0.72, 0.25, 0.1, 0.2), (1.0, 0.29, 0.105, 0.24)):
        rings.append(oval(top - t * long, rx, rz, 24, 0, 0, fold, phase + t, 6))
    loft(m, rings, surface, (x, 0, z))
    loft(m, [oval(top + 0.03, 0.03, 0.03, 10, 0, -0.01), oval(top - 0.08, 0.13, 0.09, 10, 0, 0.015),
             oval(top - 0.25, 0.14, 0.095, 10, 0, 0.035), oval(top - 0.4, 0.02, 0.02, 10, 0, 0.1)],
         surface, (x, 0, z))
    m.ring(0.19, 0.016, (x, top - 0.55 * long, z), "rope", "y", 16, 4) if button else None
    for s in (-1.0, 1.0):
        m.beam((x + s * 0.11, top - 0.22, z + 0.085), (x + s * 0.21, top - long * 0.68, z + 0.085), 0.07, 0.05,
               surface, bevel=0.015)
    if button:
        serpent_button(m, (x + 0.01, top - 0.34, z + 0.14), 0.038)


def satchel(m, x, top, z, surface=DARK, size=0.17):
    loft(m, [oval(top - 0.24, 0.05, 0.035, 10), oval(top - 0.3, size * 0.8, size * 0.45, 10),
             oval(top - 0.44, size, size * 0.55, 10), oval(top - 0.54, size * 0.7, size * 0.4, 10)],
         surface, (x, 0, z))
    for s in (-1.0, 1.0):
        rope(m, (x + s * 0.05, top - 0.25, z), (x, top, z - 0.02), 0.0, 0.018, 1)
    m.ring(0.055, 0.012, (x, top - 0.26, z), "rope", "y", 10, 4)


# ---------------------------------------------------------------- letti

def bunk(variant):
    """Letto a castello, 2,3 x 1,0 x 2,06: tre modi di rifarlo."""
    m = Model(3070 + variant)
    r = m.random
    for x in (-1.08, 1.08):
        for z in (-0.46, 0.46):
            m.box((0.12, 2.0, 0.12), (x, 1.0, z), DARK, bevel=0.022)
            m.cylinder(0.075, 0.09, (x, 2.04, z), OAK, "y", 8, 0.55, 0.012)
            for y in (0.4, 1.34):
                m.cylinder(0.02, 0.025, (x, y, z + (0.065 if z > 0 else -0.065)), IRON, "z", 6, bevel=0.0)
        for y in (0.72, 1.68):
            m.box((0.06, 0.09, 0.86), (x, y, 0), OAK, bevel=0.012)
    for level, y in enumerate((0.34, 1.28)):
        for z in (-0.46, 0.46):
            m.box((2.16, 0.15, 0.07), (0, y, z), OAK, bevel=0.018)
        for x in (-1.08, 1.08):
            m.box((0.07, 0.15, 0.86), (x, y, 0), OAK, bevel=0.015)
        m.box((2.04, 0.04, 0.86), (0, y - 0.03, 0), DARK, bevel=0.0)
        # Pagliericcio e cuscino.
        m.box((2.02, 0.15, 0.84), (0, y + 0.12, 0), CREAM if (variant + level) % 2 else LINEN, bevel=0.065)
        head = -1.0 if (variant + level) % 3 else 1.0
        m.box((0.4, 0.13, 0.62), (head * 0.76, y + 0.25, r.uniform(-0.04, 0.04)), LINEN, yaw(r.uniform(-0.1, 0.1)),
              bevel=0.062)
    # Coperte: una per piano, diverse per letto.
    plans = (((SAGE,), (OCHRE, SAGE, LINEN, OCHRE)), ((OCHRE, LINEN, SAGE, SAGE), (SAGE,)), ((LINEN,), (OCHRE,)))
    for level, y in enumerate((0.34, 1.28)):
        patches = plans[variant][level]
        head = -1.0 if (variant + level) % 3 else 1.0
        start, end = -head * 1.0, head * 0.46
        phase = r.uniform(0, 6)
        hang = r.uniform(0.2, 0.36)
        count = len(patches)

        def drape(u, v, a, b, phase=phase, y=y, hang=hang):
            x = a + (b - a) * u
            wrinkle = 0.018 * math.sin(x * 9 + phase) + 0.012 * math.sin(x * 4 + v * 9)
            if v < 0.55:
                z = -0.41 + 0.86 * v / 0.55
                return Vector((x, y + 0.225 + wrinkle * (0.3 + v), z))
            t = (v - 0.55) / 0.45
            drop = hang * (1.0 + 0.25 * math.sin(x * 5 + phase)) * t
            return Vector((x, y + 0.22 - drop + wrinkle, 0.465 + 0.04 * math.sin(x * 14 + phase) * t + 0.02 * t))

        for k, look in enumerate(patches):
            a = start + (end - start) * k / count
            b = start + (end - start) * (k + 1) / count
            a, b = min(a, b), max(a, b)
            sheet(m, lambda u, v, a=a, b=b: drape(u, v, a, b), max(10 // count, 3), 7, 0.035, look)
            if count > 1 and k:
                for s in range(6):
                    m.box((0.05, 0.008, 0.012), (a, y + 0.262, -0.36 + s * 0.15), CREAM, bevel=0.0)
        # Risvolto di lenzuolo dal lato del cuscino.
        fold_x = end if head > 0 else end
        sheet(m, lambda u, v: Vector((fold_x - 0.09 + 0.18 * u, y + 0.265 + 0.012 * math.sin(v * 9),
                                      -0.41 + 0.87 * v)), 2, 6, 0.04, LINEN)
    if variant == 0:
        roll(m, 0.45, 1.52, -0.05, 0.6, 0.11, OCHRE, 1.57)
        serpent_button(m, (-0.3, 0.44, 0.515))
    elif variant == 1:
        # Un panno buttato sul bordo alto, con il bottone.
        sheet(m, lambda u, v: Vector((-0.75 + 0.62 * u + 0.05 * v, 1.55 - 0.72 * v * (0.75 + 0.25 * u),
                                      0.52 + 0.05 * math.sin(u * 11) * v)), 7, 6, 0.03, SAGE)
        serpent_button(m, (-0.44, 1.27, 0.57), 0.065)
        folded(m, 0.6, 0.57, 0.0, 0.42, 0.55, OCHRE, 3)
    else:
        roll(m, -0.55, 0.58, 0.0, 0.62, 0.12, SAGE, 1.57)
        sheet(m, lambda u, v: Vector((0.3 + 0.45 * u, 1.55 - 0.95 * v, 0.53 + 0.035 * math.sin(u * 8 + v * 3))),
              6, 7, 0.03, OCHRE)
        for k in range(9):
            m.box((0.014, 0.11, 0.012), (0.31 + k * 0.054, 0.56, 0.53 + 0.035 * math.sin(k * 1.0 + 3)), "rope",
                  bevel=0.0)
    # Scaletta.
    lx = (0.55, 0.88) if variant != 2 else (-0.88, -0.55)
    for x in lx:
        m.beam((x, 0.0, 0.64), (x, 1.5, 0.53), 0.055, 0.055, OAK, bevel=0.012)
    for i in range(5):
        m.beam((lx[0], 0.24 + i * 0.27, 0.622 - i * 0.02), (lx[1], 0.24 + i * 0.27, 0.622 - i * 0.02), 0.045, 0.035,
               OAK, bevel=0.0)
    # Sotto il letto: stivali o cassa.
    if variant == 0:
        m.box((0.5, 0.18, 0.46), (-0.45, 0.1, 0.02), MOSS, yaw(-0.08), bevel=0.025)
        m.box((0.08, 0.2, 0.48), (-0.45, 0.1, 0.02), IRON, yaw(-0.08), bevel=0.0)
        m.box((0.62, 0.22, 0.5), (0.0 + 0.25, 0.12, -0.05), DARK, bevel=0.025)
    elif variant == 1:
        m.box((0.7, 0.24, 0.55), (-0.45, 0.13, 0.0), OAK, yaw(0.06), bevel=0.025)
        for x in (-0.68, -0.22):
            m.box((0.06, 0.26, 0.57), (x, 0.13, 0.0), IRON, yaw(0.06), bevel=0.0)
        roll(m, 0.45, 0.0, 0.1, 0.55, 0.1, OCHRE, 0.15)
    else:
        satchel(m, 0.55, 0.62, 0.05, OCHRE, 0.2)
        m.box((0.55, 0.2, 0.5), (0.0, 0.11, -0.1), MOSS, bevel=0.02)
    # Uno straccio o una bisaccia su un montante.
    satchel(m, -1.08 if variant != 2 else 1.08, 1.95, 0.57, DARK if variant else SAGE, 0.13)
    return m


# ---------------------------------------------------------------- stufa, tavola, fuoco

def stove():
    """La stufa di ghisa panciuta sul gradino di pietra, con bollitore, tubo e stivali ad asciugare."""
    m = Model(3081)
    r = m.random
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        for j, z in enumerate((-0.25, 0.25)):
            m.box((0.54, 0.14, 0.49), (x, 0.07, z), "ashlar_moss" if (i + j) % 3 == 0 else "ashlar", bevel=0.045,
                  jitter=0.02)
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        m.beam((math.sin(a) * 0.38, 0.14, math.cos(a) * 0.38 - 0.08), (math.sin(a) * 0.27, 0.36,
               math.cos(a) * 0.27 - 0.08), 0.085, 0.085, IRON, bevel=0.025)
    lathe(m, [(0.28, 0.32), (0.34, 0.37), (0.3, 0.42), (0.34, 0.52), (0.35, 0.85), (0.3, 0.98), (0.37, 1.0),
              (0.37, 1.07), (0.2, 1.1)], IRON, (0, 0, -0.08), 16)
    for y, rad in ((0.47, 0.345), (0.93, 0.33)):
        m.ring(rad, 0.022, (0, y, -0.08), RUST, "y", 18, 4)
    for k in range(10):
        a = math.tau * k / 10
        m.cylinder(0.018, 0.03, (math.sin(a) * 0.35, 0.47, math.cos(a) * 0.35 - 0.08), IRON, "y", 6, bevel=0.0)
    # Sportello ad arco con la grata e il fuoco dietro.
    m.box((0.32, 0.24, 0.06), (0, 0.66, 0.26), "glow", bevel=0.0)
    m.cylinder(0.16, 0.05, (0, 0.78, 0.255), "glow", "z", 14, bevel=0.0)
    m.ring(0.165, 0.025, (0, 0.78, 0.29), IRON, "z", 16, 4)
    for x in (-0.165, -0.055, 0.055, 0.165):
        m.box((0.028, 0.34 if abs(x) < 0.1 else 0.25, 0.035), (x, 0.71 if abs(x) < 0.1 else 0.66, 0.31), IRON,
              bevel=0.0)
    for y in (0.53, 0.66, 0.79):
        m.box((0.36, 0.028, 0.035), (0, y, 0.31), IRON, bevel=0.0)
    m.box((0.28, 0.06, 0.12), (0, 0.45, 0.28), RUST, bevel=0.015)
    # Bollitore.
    lathe(m, [(0.1, 0.0), (0.15, 0.05), (0.14, 0.13), (0.07, 0.18), (0.03, 0.2), (0.035, 0.23)], IRON,
          (0.13, 1.1, -0.0), 11)
    m.beam((0.24, 1.17, 0.0), (0.37, 1.28, 0.0), 0.035, 0.035, IRON, bevel=0.0)
    m.ring(0.12, 0.012, (0.13, 1.24, 0.0), RUST, "z", 12, 4)
    # Tubo fino in alto, poi nel muro.
    m.cylinder(0.1, 2.4, (-0.08, 2.25, -0.2), IRON, "y", 11, bevel=0.01)
    for y in (1.25, 2.0, 2.75, 3.4):
        m.ring(0.107, 0.022, (-0.08, y, -0.2), RUST, "y", 12, 4)
    m.cylinder(0.11, 0.36, (-0.08, 3.45, -0.35), IRON, "z", 11, bevel=0.02)
    pair(m, 0.54, 0.14, 0.22, -0.35)
    pair(m, -0.52, 0.14, 0.24, 0.4, OAK)
    pair(m, 0.45, 0.0, 0.66, 0.2, OAK)
    boot(m, -0.42, 0.0, 0.68, -0.5)
    boot(m, -0.12, 0.0, 0.7, 1.9, fallen=True)
    for k in range(4):
        m.box((0.09, 0.09, 0.36), (-0.52 + k * 0.09, 0.19 + 0.06 * (k % 2), -0.34), DARK, yaw(r.uniform(-0.15, 0.15)),
              bevel=0.035)
    # Calzettoni stesi sul gradino.
    for x, look in ((-0.12, SAGE), (0.08, OCHRE)):
        sheet(m, lambda u, v, x=x: Vector((x + 0.12 * u, 0.155 - 0.13 * max(v - 0.65, 0) / 0.35,
                                           0.22 + 0.34 * min(v, 0.8))), 2, 5, 0.02, look)
    return m


def table():
    """La tavolata con le panche: paiolo, scodelle, boccali, pane, coltello, canovaccio."""
    m = Model(3082)
    r = m.random
    for i in range(4):
        m.box((3.3, 0.09, 0.215), (r.uniform(-0.03, 0.03), 0.84, -0.33 + i * 0.22), OAK if i % 2 else DARK,
              bevel=0.02)
    for x in (-1.3, 1.3):
        for side in (-1.0, 1.0):
            m.beam((x, 0.0, side * 0.46), (x, 0.8, side * 0.16), 0.12, 0.1, DARK, bevel=0.02)
        m.box((0.13, 0.1, 0.8), (x, 0.74, 0), OAK, bevel=0.02)
        m.box((0.1, 0.09, 0.66), (x, 0.3, 0), OAK, bevel=0.018)
        m.beam((x, 0.34, 0), (x * 0.45, 0.78, 0), 0.08, 0.08, OAK, bevel=0.015)
    m.box((2.75, 0.11, 0.08), (0, 0.3, 0), OAK, bevel=0.018)
    for z in (-0.68, 0.68):
        m.box((2.9, 0.08, 0.29), (0, 0.46, z), OAK, bevel=0.022)
        for x in (-1.2, 1.2):
            for side in (-1.0, 1.0):
                m.beam((x + side * 0.14, 0.0, z), (x + side * 0.05, 0.43, z), 0.075, 0.075, DARK, bevel=0.015)
        m.box((2.4, 0.07, 0.05), (0, 0.22, z), DARK, bevel=0.012)
    top = 0.885
    pot(m, -0.95, top, 0.0, 0.22)
    for i, (x, z) in enumerate(((-0.42, 0.22), (-0.18, -0.24), (0.3, 0.2), (0.62, -0.18), (1.05, 0.2), (1.4, -0.14),
                                (-1.45, 0.24), (0.1, -0.02))):
        bowl(m, x, top, z, (OAK, CREAM, DARK)[i % 3], 0.105 if i != 7 else 0.15, ("thatch", None, OCHRE)[i % 3])
        if i < 6:
            m.beam((x + 0.14, top + 0.012, z - 0.1), (x + 0.2, top + 0.012, z + 0.1), 0.025, 0.014, OAK, bevel=0.0)
            m.box((0.05, 0.014, 0.065), (x + 0.205, top + 0.012, z + 0.11), OAK, bevel=0.0)
    for x, z in ((-0.6, -0.26), (0.48, 0.02), (0.86, -0.02), (1.55, 0.14), (-1.5, -0.2)):
        mug(m, x, top, z, IRON if x < 0.6 else OAK)
    for x, z, a in ((0.34, -0.2, 0.4), (0.78, 0.22, -0.5)):
        loft(m, [oval(0, 0.1, 0.06, 10), oval(0.04, 0.14, 0.085, 10), oval(0.095, 0.11, 0.065, 10),
                 oval(0.12, 0.04, 0.02, 10)], "thatch", (x, top, z), yaw(a))
    jar(m, 1.22, top, -0.22, RUST, 0.26, 0.09)
    sheet(m, lambda u, v: Vector((-0.7 + 0.42 * u + 0.05 * v,
                                  0.897 - 0.3 * max(v - 0.5, 0) / 0.5 + 0.008 * math.sin(u * 14),
                                  0.14 + 0.31 * min(v / 0.5, 1) + 0.03 * max(v - 0.5, 0))), 5, 6, 0.014, LINEN)
    candle(m, 1.5, top, -0.24, 0.13)
    return m


def fire():
    """Il fuoco dei turni: coppa di bronzo sul basamento di pietra, con il paiolo sul treppiede."""
    m = Model(3083)
    r = m.random
    for i in range(11):
        a = math.tau * i / 11
        m.box((0.36, 0.17, 0.26), (math.sin(a) * 0.56, 0.085, math.cos(a) * 0.56),
              "ashlar_moss" if i % 3 == 0 else "ashlar", yaw(a), bevel=0.05, jitter=0.03)
    lathe(m, [(0.52, 0.0), (0.52, 0.2), (0.4, 0.3), (0.34, 0.34)], "ashlar", (0, 0, 0), 14)
    lathe(m, [(0.2, 0.32), (0.24, 0.42), (0.5, 0.54), (0.62, 0.66), (0.65, 0.7), (0.57, 0.71), (0.44, 0.62)],
          RUST, (0, 0, 0), 20)
    m.ring(0.63, 0.028, (0, 0.7, 0), IRON, "y", 24, 4)
    for k in range(12):
        a = math.tau * k / 12
        m.cylinder(0.022, 0.03, (math.sin(a) * 0.58, 0.63, math.cos(a) * 0.58), IRON, "y", 6, bevel=0.0)
    m.cylinder(0.5, 0.06, (0, 0.65, 0), "dark", "y", 16, bevel=0.0)
    for k in range(22):
        a, d = r.uniform(0, math.tau), r.uniform(0.05, 0.45)
        m.box((0.09, 0.06, 0.08), (math.sin(a) * d, 0.69, math.cos(a) * d), "glow" if k % 3 == 0 else "dark",
              yaw(r.uniform(0, 3)), bevel=0.025)
    for k in range(6):
        a = math.tau * k / 6 + 0.2
        m.beam((math.sin(a) * 0.44, 0.71, math.cos(a) * 0.44), (-math.sin(a) * 0.08, 0.86, -math.cos(a) * 0.08),
               0.085, 0.085, DARK, bevel=0.03)
    for k in range(13):
        a, d = r.uniform(0, math.tau), r.uniform(0.0, 0.27)
        wide, high = r.uniform(0.045, 0.085), r.uniform(0.2, 0.55)
        # Solo le braci: la fiamma è HearthFire.
        m.cylinder(wide, 0.03 + high * 0.08, (math.sin(a) * d, 0.73, math.cos(a) * d), "glow", "y", 6, 0.7)
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        m.beam((math.sin(a) * 0.82, 0.0, math.cos(a) * 0.82), (0, 1.92, 0), 0.04, 0.04, IRON, bevel=0.0)
    for k in range(5):
        m.ring(0.032, 0.008, (0, 1.82 - k * 0.055, 0), IRON, "z" if k % 2 else "x", 8, 4)
    pot(m, 0, 1.3, 0, 0.17, False)
    m.ring(0.155, 0.011, (0, 1.53, 0), IRON, "z", 14, 4)
    return m


def stool():
    m = Model(3084)
    m.box((0.62, 0.07, 0.42), (0, 0.4, 0), OAK, bevel=0.02)
    for x in (-0.23, 0.23):
        for z in (-0.13, 0.13):
            m.beam((x * 1.15, 0, z * 1.2), (x, 0.38, z), 0.07, 0.07, DARK, bevel=0.015)
        m.box((0.05, 0.05, 0.3), (x, 0.17, 0), DARK, bevel=0.0)
    m.box((0.56, 0.11, 0.38), (0, 0.48, 0), SAGE, bevel=0.05)
    for x in (-0.14, 0.14):
        m.box((0.035, 0.015, 0.39), (x, 0.535, 0), OCHRE, bevel=0.0)
    return m


def round_stool():
    m = Model(3085)
    lathe(m, [(0.2, 0.46), (0.24, 0.48), (0.24, 0.54), (0.21, 0.56)], OAK, (0, 0, 0), 14)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((math.sin(a) * 0.23, 0.0, math.cos(a) * 0.23), (math.sin(a) * 0.12, 0.47, math.cos(a) * 0.12),
               0.07, 0.07, DARK, bevel=0.018)
    m.ring(0.16, 0.018, (0, 0.2, 0), DARK, "y", 12, 4)
    return m


def book_stand():
    """Il registro dei turni aperto, con la penna, la candela e la scatola dei gessi."""
    m = Model(3086)
    m.box((0.85, 0.08, 0.55), (0, 0.6, 0), OAK, bevel=0.022)
    for x in (-0.32, 0.32):
        for z in (-0.19, 0.19):
            m.beam((x * 1.15, 0, z * 1.15), (x, 0.58, z), 0.075, 0.075, DARK, bevel=0.015)
        m.box((0.05, 0.06, 0.4), (x, 0.24, 0), DARK, bevel=0.0)
    m.box((0.62, 0.025, 0.44), (-0.07, 0.655, 0), OCHRE, yaw(0.08), bevel=0.008)
    for side in (-1.0, 1.0):
        sheet(m, lambda u, v: Vector((-0.07 + side * 0.28 * u, 0.685 + 0.05 * math.sin(u * math.pi * 0.8),
                                      -0.19 + 0.38 * v)), 4, 1, 0.022, CREAM)
        for k in range(5):
            m.box((0.17, 0.006, 0.012), (-0.07 + side * 0.14, 0.748, -0.13 + k * 0.062), DARK, bevel=0.0)
    m.beam((0.08, 0.76, 0.1), (0.3, 0.86, -0.06), 0.012, 0.012, LINEN, bevel=0.0)
    lathe(m, [(0.05, 0.0), (0.06, 0.04), (0.03, 0.07)], "dark", (0.27, 0.64, 0.15), 9)
    candle(m, 0.34, 0.64, -0.16, 0.18)
    m.cylinder(0.075, 0.05, (-0.34, 0.665, 0.17), RUST, "y", 12, bevel=0.0)
    for k in range(4):
        m.box((0.13, 0.022, 0.022), (-0.34, 0.7, 0.14 + k * 0.022), CREAM, yaw(0.3 * k), bevel=0.0)
    return m


# ---------------------------------------------------------------- muro

def cloaks():
    """Rastrelliera di 1,7 m con tre mantelli diversi e una bisaccia; origine a terra sul muro."""
    m = Model(3087)
    m.box((1.75, 0.13, 0.07), (0, 1.88, 0.045), OAK, bevel=0.022)
    for x in (-0.86, 0.86):
        m.box((0.09, 0.2, 0.11), (x, 1.88, 0.06), DARK, bevel=0.025)
    for x in (-0.62, -0.12, 0.38, 0.7):
        m.cylinder(0.028, 0.2, (x, 1.87, 0.16), DARK, "z", 8, 0.8, 0.0)
    cloak(m, -0.6, 1.88, 0.18, OCHRE, 1.3, 0.3)
    cloak(m, -0.08, 1.86, 0.17, SAGE, 1.18, 2.1)
    cloak(m, 0.4, 1.89, 0.18, MOSS, 1.25, 4.0, False)
    satchel(m, 0.72, 1.86, 0.2, OCHRE, 0.16)
    m.box((1.4, 0.05, 0.3), (0, 0.22, 0.2), OAK, bevel=0.015)
    for x in (-0.65, 0.65):
        m.box((0.07, 0.22, 0.3), (x, 0.11, 0.2), DARK, bevel=0.012)
    pair(m, -0.35, 0.245, 0.2, 0.1)
    pair(m, 0.3, 0.245, 0.2, -0.15, OAK)
    return m


def wall_bags():
    """Pioli con bisacce, mazzi d'erbe e una matassa di corda."""
    m = Model(3088)
    m.box((1.2, 0.09, 0.06), (0, 0.0, 0.04), OAK, bevel=0.018)
    for x in (-0.48, -0.1, 0.22, 0.5):
        m.cylinder(0.022, 0.15, (x, 0.0, 0.12), DARK, "z", 7, bevel=0.0)
    satchel(m, -0.48, 0.0, 0.16, OAK, 0.15)
    satchel(m, 0.22, 0.0, 0.15, SAGE, 0.12)
    for x in (-0.14, -0.04):
        rope(m, (x, 0.0, 0.14), (x, -0.18, 0.14), 0.0, 0.012, 1)
        for k in range(8):
            a = (k - 3.5) * 0.11
            m.beam((x, -0.16, 0.14), (x + math.sin(a) * 0.3, -0.16 - math.cos(a) * 0.3, 0.14 + 0.02 * (k % 2)),
                   0.022, 0.012, "thatch" if x < -0.1 else "turf", bevel=0.0)
    for k in range(4):
        m.ring(0.15 - 0.006 * k, 0.018, (0.5, -0.17 - 0.008 * k, 0.11 + 0.02 * k), "rope", "z", 16, 4)
    return m


def shelf():
    """Due assi su mensole: vasi, scodelle, coperte piegate, scatole, una candela."""
    m = Model(3089)
    for y in (0.0, 0.46):
        m.box((1.35, 0.05, 0.3), (0, y, 0.16), OAK, bevel=0.012)
        for x in (-0.55, 0.55):
            m.box((0.05, 0.2, 0.06), (x, y - 0.11, 0.035), DARK, bevel=0.0)
            m.beam((x, y - 0.2, 0.05), (x, y - 0.035, 0.27), 0.045, 0.045, DARK, bevel=0.0)
    jar(m, -0.52, 0.025, 0.16, RUST, 0.26, 0.1)
    jar(m, -0.3, 0.025, 0.18, OCHRE, 0.18, 0.07)
    folded(m, 0.1, 0.025, 0.16, 0.42, 0.25, SAGE, 3)
    bowl(m, 0.5, 0.025, 0.16, OAK, 0.11)
    bowl(m, 0.5, 0.085, 0.16, CREAM, 0.1)
    m.box((0.3, 0.17, 0.22), (-0.45, 0.57, 0.15), DARK, bevel=0.018)
    m.box((0.32, 0.035, 0.24), (-0.45, 0.66, 0.15), IRON, bevel=0.0)
    mug(m, -0.14, 0.485, 0.17, IRON)
    jar(m, 0.1, 0.485, 0.15, SAGE, 0.2, 0.065)
    roll(m, 0.42, 0.485, 0.16, 0.36, 0.085, OCHRE)
    candle(m, 0.65, 0.485, 0.2, 0.1)
    return m


def window():
    """Finestra ad arco nella pietra, vetro viola piombato; l'origine è sul davanzale."""
    m = Model(3090)
    half, spring = 0.33, 0.3
    loft_pts = [Vector((-half, 0, 0)), Vector((half, 0, 0))]
    loft_pts += [Vector((math.cos(math.pi * k / 10) * half, spring + math.sin(math.pi * k / 10) * half, 0))
                 for k in range(11)]
    loft(m, [[p + Vector((0, 0, z)) for p in loft_pts] for z in (0.0, 0.03)], "glass_violet")
    for side in (-1.0, 1.0):
        for k in range(2):
            m.box((0.15 + 0.05 * k, 0.17, 0.2), (side * (half + 0.075 + 0.025 * k), 0.075 + k * 0.175, 0.08), "ashlar",
                  bevel=0.035)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        rad = half + 0.09
        m.box((0.18, 0.18, 0.22), (-math.cos(a) * rad, spring + math.sin(a) * rad, 0.08),
              "ashlar_moss" if i % 3 == 1 else "ashlar", Matrix.Rotation(-(a - math.pi / 2), 3, "Z"), bevel=0.035)
    m.box((1.0, 0.1, 0.32), (0, -0.055, 0.14), "ashlar", bevel=0.03)
    for x in (-0.11, 0.11):
        m.box((0.024, 0.6, 0.024), (x, 0.3, 0.05), IRON, bevel=0.0)
    for y in (0.17, 0.38):
        m.box((0.66, 0.022, 0.024), (0, y, 0.055), IRON, bevel=0.0)
    jar(m, -0.26, 0.0, 0.22, RUST, 0.15, 0.06)
    for k in range(7):
        a = (k - 3) * 0.24
        m.beam((0.24, 0.07, 0.22), (0.24 + math.sin(a) * 0.17, 0.07 + math.cos(a) * 0.17, 0.22), 0.025, 0.012,
               "leaf", bevel=0.0)
    lathe(m, [(0.045, 0.0), (0.065, 0.09)], DARK, (0.24, 0.0, 0.22), 9)
    return m


def banner():
    """Drappo verde salvia a coda di rondine con l'emblema del serpente; origine all'asta."""
    m = Model(3091)
    m.cylinder(0.028, 0.72, (0, 0, 0.09), IRON, "x", 8, bevel=0.0)
    for x in (-0.37, 0.37):
        m.box((0.06, 0.06, 0.06), (x, 0, 0.09), RUST, bevel=0.015)
        rope(m, (x * 0.9, 0.0, 0.09), (0.0, 0.2, 0.02), 0.0, 0.015, 1)

    def cloth(u, v):
        x = -0.29 + 0.58 * u
        drop = 1.05 - 0.2 * max(0.0, 1.0 - abs(u - 0.5) * 2.0)
        return Vector((x, -v * drop, 0.09 + 0.025 * math.sin(u * 7 + v * 3) * v + 0.02 * (v > 0)))

    sheet(m, cloth, 8, 7, 0.022, "banner_sage")
    pts = [Vector((math.sin(k / 14 * math.tau) * 0.1, -0.18 - k / 14 * 0.45, 0.14)) for k in range(15)]
    for p, q in zip(pts, pts[1:]):
        m.beam(p, q + (q - p) * 0.3, 0.045, 0.012, CREAM, bevel=0.0)
    m.box((0.09, 0.055, 0.015), pts[0] + Vector((0.03, 0, 0)), CREAM, bevel=0.012)
    for s in (-1.0, 1.0):
        m.beam((s * 0.02, -0.66, 0.14), (s * 0.17, -0.42, 0.14), 0.028, 0.01, CREAM, bevel=0.0)
    return m


def clothesline():
    """Filo teso di 2,6 m con camicia, calzoni, calzettoni e panni; origine al centro del filo."""
    m = Model(3092)
    r = m.random

    def line(x):
        return -0.11 * (1 - (x / 1.3) ** 2)

    for x in (-1.3, 1.3):
        m.ring(0.04, 0.012, (x, 0, 0), IRON, "x", 8, 4)
    rope(m, (-1.3, 0, 0), (1.3, 0, 0), 0.11, 0.018, 10)

    def hang(a, b, drop, look, ragged=0.04):
        phase = r.uniform(0, 6)
        sheet(m, lambda u, v: Vector((a + (b - a) * u * (1.0 - 0.06 * v), line(a + (b - a) * u) - v *
                                      (drop + ragged * math.sin(u * 9 + phase)),
                                      0.035 * math.sin(u * 8 + phase) * v)), 6, 4, 0.018, look)
        for x in (a + 0.03, b - 0.03):
            m.box((0.025, 0.075, 0.035), (x, line(x), 0), OAK, bevel=0.0)

    # Camicia con le maniche.
    hang(-1.08, -0.62, 0.52, LINEN)
    for x, s in ((-1.08, -1.0), (-0.62, 1.0)):
        m.beam((x, line(x) - 0.06, 0), (x + s * 0.1, line(x) - 0.42, 0.02), 0.09, 0.03, LINEN, bevel=0.012)
    hang(-0.44, -0.04, 0.34, SAGE)
    for x in (0.12, 0.28):
        m.box((0.09, 0.3, 0.03), (x, line(x) - 0.16, 0), OCHRE, yaw(0.2), bevel=0.012)
        m.box((0.13, 0.08, 0.03), (x + 0.025, line(x) - 0.33, 0), OCHRE, bevel=0.012)
    # Calzoni.
    hang(0.46, 0.88, 0.24, MOSS, 0.0)
    for x in (0.55, 0.79):
        m.box((0.17, 0.42, 0.028), (x, line(x) - 0.42, 0.0), MOSS, bevel=0.01)
    hang(0.98, 1.22, 0.4, OCHRE)
    return m


def hang_lantern():
    """Lanterna esagonale a catena (tavola 316); l'origine è il gancio."""
    m = Model(3093)
    for k in range(7):
        m.ring(0.04, 0.01, (0, -0.04 - k * 0.064, 0), IRON, "z" if k % 2 else "x", 8, 4)
    y = -0.48
    lathe(m, [(0.025, 0.02), (0.05, -0.01), (0.17, -0.1), (0.15, -0.12)], IRON, (0, y, 0), 6)
    m.cylinder(0.095, 0.24, (0, y - 0.25, 0), "glow", "y", 6, bevel=0.0)
    for k in range(6):
        a = math.tau * k / 6
        px, pz = math.cos(a) * 0.125, math.sin(a) * 0.125
        m.box((0.022, 0.29, 0.022), (px, y - 0.26, pz), IRON, yaw(-a), bevel=0.0)
        qx, qz = math.cos(a + math.tau / 6) * 0.125, math.sin(a + math.tau / 6) * 0.125
        for yy in (-0.14, -0.3, -0.39):
            m.beam((px, y + yy, pz), (qx, y + yy, qz), 0.018, 0.018, IRON, bevel=0.0)
    lathe(m, [(0.145, -0.4), (0.15, -0.43), (0.08, -0.45), (0.03, -0.49)], IRON, (0, y, 0), 6)
    return m


# ---------------------------------------------------------------- terra

def trunk():
    """Cassa dei turni con sopra un boccale, un panno piegato e una candela."""
    m = Model(3094)
    m.box((0.72, 0.38, 0.48), (0, 0.2, 0), OAK, bevel=0.025)
    for y in (0.05, 0.36):
        m.box((0.76, 0.07, 0.52), (0, y, 0), DARK, bevel=0.012)
    for x in (-0.28, 0.28):
        m.box((0.07, 0.4, 0.53), (x, 0.205, 0), IRON, bevel=0.0)
    m.box((0.1, 0.11, 0.04), (0, 0.28, 0.265), RUST, bevel=0.01)
    folded(m, -0.12, 0.4, 0.0, 0.34, 0.3, LINEN, 2, 0.2)
    mug(m, 0.22, 0.4, 0.06)
    candle(m, 0.2, 0.4, -0.14, 0.09)
    return m


def bench():
    """Panchetta accanto alla stufa con il panno steso e un catino."""
    m = Model(3095)
    m.box((1.1, 0.08, 0.36), (0, 0.45, 0), OAK, bevel=0.022)
    for x in (-0.42, 0.42):
        for z in (-0.11, 0.11):
            m.beam((x * 1.12, 0, z * 1.3), (x, 0.42, z), 0.07, 0.07, DARK, bevel=0.015)
    m.box((0.9, 0.06, 0.05), (0, 0.2, 0), DARK, bevel=0.0)
    sheet(m, lambda u, v: Vector((-0.4 + 0.34 * u, 0.505 - 0.34 * max(v - 0.55, 0) / 0.45,
                                  -0.17 + 0.38 * min(v / 0.55, 1) + 0.02 * math.sin(u * 10) * (v > 0.55))),
          5, 6, 0.022, LINEN)
    bowl(m, 0.25, 0.49, 0.0, RUST, 0.19, "water")
    return m


def boots():
    """Stivali ad asciugare sul pavimento."""
    m = Model(3096)
    pair(m, -0.3, 0.0, 0.0, 0.2)
    pair(m, 0.18, 0.0, 0.08, -0.35, OAK)
    boot(m, 0.45, 0.0, -0.08, 0.8, fallen=True)
    return m


def toy_boat():
    """La barchetta di legno di qualcuno."""
    m = Model(3097)
    loft(m, [oval(0.0, 0.14, 0.04, 12), oval(0.05, 0.22, 0.085, 12), oval(0.1, 0.26, 0.1, 12),
             oval(0.11, 0.23, 0.082, 12), oval(0.065, 0.2, 0.06, 12)], OAK, (0, 0, 0))
    m.cylinder(0.011, 0.3, (0.02, 0.21, 0), DARK, "y", 6, bevel=0.0)
    sheet(m, lambda u, v: Vector((0.035 + 0.14 * u * (1 - v), 0.14 + 0.2 * v, 0.02 * math.sin(u * 3))), 3, 3, 0.008,
          CREAM)
    return m


def rug(variant):
    """Passatoia logora con bordo, righe, toppe e frange."""
    m = Model(3098 + variant)
    r = m.random
    a, b = (SAGE, MOSS) if variant == 0 else (MOSS, OCHRE)
    m.box((2.7, 0.012, 1.35), (0, 0.006, 0), a, bevel=0.0)
    for z in (-0.56, 0.56):
        m.box((2.62, 0.015, 0.14), (0, 0.009, z), b, bevel=0.0)
        m.box((2.62, 0.017, 0.028), (0, 0.01, z * 0.76), OCHRE if variant == 0 else SAGE, bevel=0.0)
    for x in (-1.2, 1.2):
        m.box((0.13, 0.018, 0.96), (x, 0.01, 0), b, bevel=0.0)
    for k in range(5):
        x = -0.8 + k * 0.4
        m.box((0.2, 0.019, 0.2), (x, 0.011, 0), b, yaw(math.pi / 4), bevel=0.0)
    for _ in range(3):
        m.box((r.uniform(0.2, 0.4), 0.022, r.uniform(0.18, 0.3)), (r.uniform(-1.0, 1.0), 0.012, r.uniform(-0.3, 0.3)),
              DARK if variant else MOSS, yaw(r.uniform(-0.3, 0.3)), bevel=0.0)
    for side in (-1.0, 1.0):
        for k in range(17):
            m.box((0.12, 0.008, 0.022), (side * 1.4, 0.005, -0.64 + k * 0.08), "rope", yaw(r.uniform(-0.2, 0.2)),
                  bevel=0.0)
    return m


ALL = {
    "dormitorio_bunk_a": lambda: bunk(0), "dormitorio_bunk_b": lambda: bunk(1), "dormitorio_bunk_c": lambda: bunk(2),
    "dormitorio_stove": stove, "dormitorio_table": table, "dormitorio_fire": fire, "dormitorio_stool": stool,
    "dormitorio_round_stool": round_stool, "dormitorio_book_stand": book_stand, "dormitorio_cloaks": cloaks,
    "dormitorio_wall_bags": wall_bags, "dormitorio_shelf": shelf, "dormitorio_window": window,
    "dormitorio_banner": banner, "dormitorio_clothesline": clothesline, "dormitorio_lantern": hang_lantern,
    "dormitorio_trunk": trunk, "dormitorio_bench": bench, "dormitorio_boots": boots, "dormitorio_toy_boat": toy_boat,
    "dormitorio_rug_a": lambda: rug(0), "dormitorio_rug_b": lambda: rug(1),
}

if __name__ == "__main__":
    for name in (sys.argv[2:] or ALL):
        ALL[name]().export(name)
