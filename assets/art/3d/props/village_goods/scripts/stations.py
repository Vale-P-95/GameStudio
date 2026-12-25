"""Places of work in the villages. The worker stands on the +Z side; the heights are those of the gestures."""

import math

import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

from carried import DARK, OAK, OLD, PINE, TWINE, _carrot, _leaves, _rough_block
from shapes import TAU, Solid, curve, hue, loop

BRASS = "#DDB054"


def _pebbles(s: Solid, at, reach, count, size=0.05, colour="#CFC3AE"):
    for k in range(s.n(count, 3)):
        a = TAU * k / s.n(count, 3) + s.rng.uniform(-0.3, 0.3)
        g = size * s.rng.uniform(0.7, 1.4)
        s.blob((at[0] + math.cos(a) * reach, g * 0.25, at[1] + math.sin(a) * reach), (g * 1.3, g * 0.8, g), "stone", colour, 7, 4, 0.35)


def cutting_block(s: Solid):
    """Old stump with an iron hoop and a thick maple board pegged on it."""
    seed = s.rng.uniform(0, 9)
    root = lambda a, t: 1 + (0.32 * max(0, math.sin(a * 3 + 1)) + 0.10) * max(0, 1 - t / 0.35) ** 2 + 0.045 * math.sin(a * 7 + seed)
    sides, levels = s.n(30, 10), [0, 0.06, 0.16, 0.32, 0.62, 0.94, 1.0][:: 1 if s.near(1) else 2]
    rows, tall = [], 0.775
    for t in levels:
        rows.append([(math.cos(a) * 0.235 * root(a, t) * (0.965 if t == 1 else 1), t * tall, math.sin(a) * 0.215 * root(a, t) * (0.965 if t == 1 else 1))
                     for a in np.linspace(0, TAU, sides, endpoint=False)])
    vs = [1 - abs(1 - 2 * j / sides) for j in range(sides + 1)]
    s.grid(rows, "bark", [t * 0.8 for t in levels], [min(v, 0.9999) for v in vs], s.shade("#F4E4D4"), window=(0, 0, 1, 1), caps=("ring_b", "ring_a"))
    s.lathe([(0.236, 0.60), (0.252, 0.60), (0.252, 0.645), (0.236, 0.645), (0.236, 0.60)], "iron", 26, "#FFFFFF", 4, deep=0.92, wobble=0.02)
    for x in (-0.16, 0.0, 0.16):
        s.board((x, 0.818, -0.185), (x + 0.003, 0.818, 0.185), 0.158, 0.064, colour="#F3D6AC", rings=3, worn=0.010)
    for z in (-0.13, 0.13):
        s.board((-0.236, 0.792, z), (0.236, 0.792, z), 0.05, 0.022, "board", colour=OAK, rings=1)
    if s.near(1):  # knife cuts across the board
        for _ in range(s.n(13)):
            x, z, a = s.rng.uniform(-0.15, 0.13), s.rng.uniform(-0.10, 0.12), s.rng.uniform(-0.5, 0.5)
            w = s.rng.uniform(0.03, 0.06)
            s.tube([(x - w * math.cos(a), 0.8502, z - w * math.sin(a)), (x + w * math.cos(a), 0.8502, z + w * math.sin(a))], 0.0013, "plain", 3, "#8A5F38", 0.4, None)
    _carrot(s, (-0.19, 0.868, -0.12), 0.17, 68, 0)
    for k in range(5 if s.near(1) else 0):
        with s.at(-0.185 + k * 0.026, 0.852 + 0.002 * k, -0.065 + 0.012 * math.sin(k * 2), roll=8 * math.sin(k * 3)):
            s.tube([(0, 0, 0), (0, 0.006, 0)], 0.018 - 0.0012 * k, "plain", 8, "#F59A45", 0.4, "plain")
    with s.at(0.175, 0.872, -0.115, yaw=30, pitch=-90):  # half a leek
        s.tube([(0, -0.09, 0), (0, -0.02, 0), (0, 0.05, 0)], [0.019, 0.017, 0.020], "plain", 8, "#EAF0CC", 0.4, "plain")
        _leaves(s, (0, 0.045, 0), 4, 0.085, "#86A85A", 0.030, 0.45)


def _trestle(s: Solid, z_wide, tall, x, spread, thick=0.05, colour=OAK, cell="board"):
    """One pair of splayed legs under a cross piece along Z, at `x`; `spread`: lean along X."""
    s.board((x, tall - thick / 2, -z_wide / 2), (x, tall - thick / 2, z_wide / 2), thick * 1.5, thick, cell, colour=colour, rings=1)
    for z in (-1, 1):
        s.board((x + spread, 0, z * (z_wide / 2 + 0.035)), (x, tall - thick * 0.6, z * (z_wide / 2 - 0.05)), thick * 1.1, thick * 0.95, cell, up=(1, 0, 0), colour=colour, rings=1)
    s.board((x + spread * 0.62, tall * 0.36, -z_wide / 2 + 0.005), (x + spread * 0.62, tall * 0.36, z_wide / 2 - 0.005), thick * 0.95, thick * 0.6, cell, up=(1, 0, 0), colour=colour, rings=1)


def wash_tub(s: Solid):
    """Coopered tub on two trestles joined by a rail: rim at 0.80, water at 0.72."""
    base = 0.50
    for x, lean in ((-0.20, -0.09), (0.20, 0.09)):
        _trestle(s, 0.50, base, x, lean)
    s.board((-0.27, 0.19, 0), (0.27, 0.19, 0), 0.055, 0.032, "board", up=(0, 0, 1), colour=OAK, rings=1)
    staves = s.n(22, 10)
    for k in range(staves):  # one board after the other, not quite alike
        a0, a1 = TAU * k / staves, TAU * (k + 1) / staves
        lift, push = s.rng.uniform(-0.006, 0.006), s.rng.uniform(-0.002, 0.003)
        ring = []
        for y, r in ((0, 0.292), (0.30 + lift, 0.345)):
            ring.append([(math.cos(a) * q, base + y, math.sin(a) * q) for a, q in
                         ((a0 + 0.012, r + push), (a1 - 0.012, r + push), (a1 - 0.012, r - 0.024), (a0 + 0.012, r - 0.024))])
        s.grid(ring, "wood", [0.1, 0.42], [0.05, 0.75, 0.9, 0.25, 0.05], s.shade("#C9A077", 0.13), caps=("ring_a", "ring_a"))
    for y, r in ((0.055, 0.303), (0.225, 0.333)):
        s.lathe([(r - 0.004, base + y - 0.016), (r + 0.005, base + y - 0.016), (r + 0.008, base + y + 0.016), (r, base + y + 0.016), (r - 0.004, base + y - 0.016)], "iron", 22, "#FFFFFF", 4)
    s.lathe([(0, base + 0.03), (0.29, base + 0.03), (0.322, base + 0.222), (0.2, base + 0.224), (0, base + 0.222)], "water", 22, "#FFFFFF", 1)
    if s.near(1):  # suds
        for k in range(s.n(11)):
            a, r, g = s.rng.uniform(0.2, 2.6) + math.pi * (k % 3 == 0), s.rng.uniform(0.17, 0.27), s.rng.uniform(0.035, 0.075)
            s.blob((math.cos(a) * r, base + 0.226, -math.sin(a) * r * 0.9), (g, g * 0.5, g * 0.85), "plain", "#FFFDF2", 7, 4, 0.15)
    # Ribbed washing board leaning on the far rim.
    with s.at(-0.13, base + 0.105, -0.13, pitch=-24, yaw=10):
        for x in (-0.095, 0.095):
            s.board((x, -0.03, 0), (x, 0.40, 0), 0.032, 0.022, up=(0, 0, 1), colour=PINE, rings=1)
        s.board((-0.082, 0.345, 0), (0.082, 0.345, 0), 0.085, 0.016, up=(0, 0, 1), colour=PINE, rings=1)
        s.board((-0.082, 0.14, 0), (0.082, 0.14, 0), 0.31, 0.010, up=(0, 0, 1), colour=OAK, rings=0)
        for k in range(s.n(8, 3)):
            y = 0.02 + 0.27 * k / (s.n(8, 3) - 1)
            s.tube([(-0.08, y, 0.007), (0.08, y, 0.007)], 0.011, "wood", 5, PINE, 0.6, None)
    m, k = s.n(13, 6), s.n(8, 4)  # wet cloth over the right rim
    path = curve([(0.13, base + 0.215, 0.02), (0.24, base + 0.245, 0.04), (0.335, base + 0.316, 0.05), (0.372, base + 0.24, 0.05), (0.376, base + 0.06, 0.05), (0.374, base - 0.10, 0.045)], m)
    rows = [[path[i] + np.array([0.010 * math.sin(j * 2.1 + i * 0.4) * min(1, i / m * 1.5), 0.012 * math.sin(j * 1.3) * (i / m), (j / (k - 1) - 0.5) * (0.24 - 0.05 * (i / m))]) for j in range(k)] for i in range(m)]
    s.sheet(rows, 0.008, "linen", "#C86A52", (0.35, 0.8))


def hide_beam(s: Solid):
    """Tanner's beam: a smooth half log from 1.10, at the worker's belly, down to 0.70, a hide over it."""
    high, low = np.array([0, 1.10, 0.52]), np.array([0, 0.70, -0.62])
    along = (low - high) / np.linalg.norm(low - high)
    up = np.array([0, -along[2], along[1]])
    up = up if up[1] > 0 else -up
    sides = s.n(12, 6)
    angles = np.linspace(-0.18, math.pi + 0.18, sides)
    line = [high + (low - high) * t for t in np.linspace(0, 1, s.n(6, 3))]
    r = 0.165
    arch = lambda q, k: [q - up * r * k + np.array([math.cos(a) * r * k, 0, 0]) + up * math.sin(a) * r * k for a in angles] + [q - up * r * k * 1.0]
    rows = [arch(q, 1 + 0.02 * math.sin(i * 2)) for i, q in enumerate(line)]
    s.grid(rows, "wood", list(np.linspace(0.05, 0.95, len(rows))), [*(0.05 + 0.9 * j / (sides - 1) for j in range(sides)), 0.5, 0.05], s.shade("#D9B488"), window=(0, 0.325, 1, 0.72), caps=("ring_a", "ring_b"))
    for q, spread, back in ((high + along * 0.16, 0.20, 0.10), (low - along * 0.18, 0.17, -0.07)):
        top = q - up * r * 0.95
        for x in (-1, 1):
            s.board((x * (0.10 + spread), 0, top[2] + back), (x * 0.075, top[1] + 0.03, top[2]), 0.062, 0.055, "board", up=(0, 0, 1), colour=OAK, rings=2)
        y = top[1] * 0.38
        g = 0.10 + spread - (0.025 + spread) * y / top[1]
        s.board((-g - 0.05, y, top[2] + back * 0.62 + 0.03), (g + 0.05, y, top[2] + back * 0.62 + 0.03), 0.055, 0.035, "board", up=(0, 0, 1), colour=OAK, rings=1)
    m, k = s.n(17, 8), s.n(15, 8)  # the hide, uneven outline, hangs on both sides
    rows, shades = [], []
    for i in range(m):
        t = i / (m - 1)
        q = high + along * (-0.01 + 1.06 * t)
        reach = 0.44 + 0.06 * math.sin(t * 7) - 0.13 * max(0, t - 0.8) / 0.2 - 0.08 * max(0, 0.15 - t) / 0.15
        line, tone = [], []
        for j in range(k):
            g = (j / (k - 1) - 0.5) * 2
            run = g * reach
            bow = r + 0.012
            quarter = bow * math.pi / 2 * 0.92
            if abs(run) < quarter:
                a = run / bow
                p = q - up * r + np.array([math.sin(a) * bow, 0, 0]) + up * math.cos(a) * bow
            else:
                a = quarter / bow
                over = abs(run) - quarter
                p = q - up * r + np.array([math.copysign(math.sin(a) * bow, g), 0, 0]) + up * math.cos(a) * bow
                p = p + np.array([math.copysign(0.012 * math.sin(i * 1.3 + j), g), -over * (1 + 0.08 * math.sin(i * 2.2)), 0])
            line.append(p)
            tone.append(0.86 + 0.14 * math.cos(g * 2.6) + 0.05 * math.sin(i * 1.9 + j))
        rows.append(line)
        shades.append(np.clip(tone, 0, 1))
    s.sheet(rows, 0.010, "hide", "#F3DCC2", (0.9, 0.62), shades)
    if s.near(1):  # scraped hair on the ground
        for k in range(s.n(9)):
            a = s.rng.uniform(0, TAU)
            s.blob((s.rng.uniform(-0.3, 0.3), 0.008, s.rng.uniform(-0.55, 0.0)), (0.09, 0.03, 0.05), "fur", "#B99B78", 6, 4, 0.4)


def _hung_cloth(s: Solid, x, wide, front, back, colour, rope_y, stripes=None):
    """Cloth folded over the rope at `x`; `front` and `back` are how far it hangs."""
    m, k = s.n(20, 9), s.n(13, 6)
    rows, seed = [], s.rng.uniform(0, 9)
    for i in range(m):
        t = i / (m - 1) * (front + back)
        line = []
        for j in range(k):
            g = j / (k - 1)
            y0 = rope_y(x + (g - 0.5) * wide) + 0.012
            down, side = (back - t, -1) if t < back else (t - back, 1)
            fold = 0.030 * math.sin(g * 15 + seed) + 0.012 * math.sin(g * 31 + seed * 2)
            open_ = min(1, down / 0.30)
            z = side * 0.013 * min(1, down / 0.03) + fold * open_ * (0.7 if side < 0 else 1) + side * 0.03 * open_
            line.append((x + (g - 0.5) * wide * (1 - 0.05 * open_), y0 - down - 0.012 * math.sin(g * math.pi) * open_, z))
        rows.append(line)
    shades = [[1 - 0.10 * (0.5 - 0.5 * math.sin(j / (k - 1) * 15 + seed))for j in range(k)] for _ in range(m)]
    s.sheet(rows, 0.006, "linen", colour, (0.6, 0.9), shades)
    if stripes and s.near(1):
        for drop in (0.06, 0.10):
            i = min(m - 1, round((back + front - drop) / (front + back) * (m - 1)))
            path = np.array(rows[i]) + [0, 0, 0.0045]
            s.tube(path, 0.009, "linen", 4, stripes, 0.8, None, flat=0.35, up=(0, 0, 1))
    return rows


def clothes_line(s: Solid):
    """Two forked poles 3 m apart, rope at 1.65 in the middle, a sheet and a shirt with wooden pegs."""
    rope_y = lambda x: 1.65 + 0.085 * (x / 1.5) ** 2
    for x in (-1, 1):
        s.tube(curve([(x * 1.60, -0.05, 0.01), (x * 1.565, 0.6, -0.008), (x * 1.53, 1.25, 0.008), (x * 1.5, 1.68, 0)], s.n(7, 3)), [0.050, 0.043, 0.038, 0.034], "bark", 9, "#F1DDC8", 1.8, "ring_a", wobble=0.12)
        for z in (-1, 1):
            s.tube([(x * 1.503, 1.64, 0), (x * 1.495, 1.74, z * 0.045), (x * 1.49, 1.86, z * 0.075)], [0.030, 0.024, 0.020], "bark", 7, "#F1DDC8", 1.0, "ring_b")
        with s.at(x * 1.60, 0, 0):
            _pebbles(s, (0, 0), 0.105, 7, 0.095)
        s.rope(curve([(x * 1.5, 1.73, 0), (x * 1.68, 1.1, 0.12), (x * 1.98, 0.06, 0.28)], s.n(5, 3)), 0.007)  # guy rope
        s.tube([(x * 1.95, -0.06, 0.25), (x * 2.005, 0.12, 0.30)], [0.012, 0.018], "wood", 6, OAK, 0.6, "ring_a")
        for k in range(3 if s.near(0) else 1):
            s.rope(loop((x * 1.499, 1.700 + k * 0.014, 0), 0.040, 0.040, s.n(10, 6)), 0.0075)
    s.rope([(x, rope_y(x), 0) for x in np.linspace(-1.5, 1.5, s.n(15, 7))], 0.0085, sides=6)
    _hung_cloth(s, -0.56, 1.05, 0.86, 0.62, "#F1E6CF", rope_y, "#9C4F3C")
    _hung_cloth(s, 0.68, 0.74, 0.62, 0.55, "#7D9AAE", rope_y, "#E9D9B0")
    pegs = (-1.03, -0.72, -0.40, -0.09, 0.36, 0.68, 1.00)
    for x in pegs if s.near(1) else ():
        for z in (-1, 1):
            s.board((x + 0.004 * z, rope_y(x) - 0.045, z * 0.024), (x, rope_y(x) + 0.040, z * 0.010), 0.013, 0.010, up=(0, 0, 1), colour=PINE, rings=0)


def fish_rack_low(s: Solid):
    """Two crossed frames and three rails; split fish tied by the tail, two by two."""
    for x in (-1, 1):
        for z in (-1, 1):
            s.tube(curve([(x * 0.90, -0.04, z * 0.42), (x * 0.87, 0.75, z * 0.19 + 0.01), (x * 0.86, 1.60, -z * 0.055)], s.n(6, 3)), [0.036, 0.031, 0.025], "bark", 8, "#F1DDC8", 1.8, "ring_a", wobble=0.12)
        s.tube([(x * 0.885, 0.52, -0.30), (x * 0.885, 0.52, 0.30)], 0.022, "bark", 7, "#F1DDC8", 1.0, "ring_b", wobble=0.08)
        for y in (1.40, 1.425) if s.near(0) else (1.41,):
            s.rope(loop((x * 0.862, y, 0), 0.045, 0.050, s.n(10, 6)), 0.0085)
    rails = ((1.47, 0.0), (0.98, -0.175), (0.98, 0.175))
    for y, z in rails:
        s.tube(curve([(-0.99, y + 0.006, z), (0, y - 0.012, z), (0.99, y + 0.004, z)], s.n(5, 3)), [0.021, 0.019, 0.017], "wood", 7, "#CDA67C", 1.7, "ring_a", wobble=0.08)
    s.tube([(-0.89, 0.50, 0.0), (0.89, 0.54, 0.0)], 0.020, "wood", 7, "#CDA67C", 1.7, "ring_b")
    kinds = ((1.47, 0.0, 5, 0), (0.98, 0.175, 5, 1), (0.98, -0.175, 4, 0))
    for y, z, count, kind in kinds:
        if s.level == 2:
            count = max(3, count - 1)
        for k in range(count):
            x = (k - (count - 1) / 2) * 1.42 / count + s.rng.uniform(-0.03, 0.03)
            for side in (-1, 1):
                size = s.rng.uniform(0.34, 0.40)
                with s.at(x + side * 0.018, y - size * 0.5 - 0.035, z + side * 0.036, yaw=90 * side + s.rng.uniform(-22, 22), roll=-90 + side * 4):
                    s.fish(size, kind if s.rng.random() < 0.8 else 1 - kind, s.rng.uniform(-0.3, 0.3), 0.75, "#F6E3C4")
            if s.near(1):
                s.rope(loop((x, y - 0.012, z), 0.022, 0.034, s.n(7, 5), "x"), 0.0055)


def work_trestle(s: Solid):
    """Two low sawhorses under a squared beam: its back is at 0.55, a cut begun, chips on the ground."""
    for x in (-0.62, 0.62):
        s.board((x, 0.325, -0.36), (x, 0.325, 0.36), 0.105, 0.085, "board", colour=OAK, rings=2)
        for z in (-1, 1):
            for lean in (-1, 1):
                s.board((x + lean * 0.17, 0, z * 0.33), (x + lean * 0.030, 0.315, z * 0.25), 0.055, 0.045, "board", up=(1, 0, 0), colour=OAK, rings=1)
            s.board((x - 0.115, 0.14, z * 0.298), (x + 0.115, 0.14, z * 0.298), 0.048, 0.026, "board", up=(0, 0, 1), colour=OLD, rings=1)
        for z in (-0.125, 0.125):  # wedges that hold the beam
            s.board((x - 0.035, 0.385, z), (x + 0.035, 0.385, z), 0.045, 0.040, colour=PINE, rings=0)
    # Beam: squared for two thirds, still round with bark at the end.
    sides, count = s.n(16, 8), s.n(11, 5)
    tall = 0.0915
    square = lambda a: 1 / max(abs(math.cos(a)), abs(math.sin(a)))
    rows = []
    for t in np.linspace(0, 1, count):
        x = -1.05 + 2.10 * t
        k = min(1, max(0, (0.70 - t) / 0.06))
        ring = []
        for j in range(sides):
            a = TAU * j / sides + TAU / sides / 2
            r = tall * (min(square(a), 1.31) * k + 1.17 * (1 - k)) * (1 + 0.012 * noise.noise(Vector((t * 14, a, 3))))
            ring.append((x, 0.4585 + math.sin(a) * r, math.cos(a) * r))
        rows.append(ring)
    cut = next(i for i, t in enumerate(np.linspace(0, 1, count)) if t > 0.66)
    vs = [min(0.9999, 1 - abs(1 - 2 * j / sides)) for j in range(sides + 1)]
    us = [t * 0.98 for t in np.linspace(0, 1, count)]
    s.grid(rows[:cut + 1], "wood", us[:cut + 1], vs, s.shade("#F2D2A2"), window=(0, 0.567, 1, 0.883), caps=("ring_a", "ring_a"))
    s.grid(rows[cut:], "bark", us[cut:], vs, s.shade("#F4E4D4"), window=(0, 0, 1, 1), caps=("ring_a", "ring_b"))
    if s.near(1):
        for x in (-0.15, 0.02, 0.19):  # adze notches and the line of charcoal
            s.board((x - 0.035, 0.551, -0.06), (x + 0.03, 0.5505, 0.07), 0.05, 0.004, colour="#FFF0CF", rings=0)
        s.tube([(-1.0, 0.5505, 0.045), (0.30, 0.5505, 0.048)], 0.002, "plain", 3, "#4A3526", 1.4, None)
        for _ in range(s.n(30)):  # chips
            x, z = s.rng.uniform(-0.75, 0.6), s.rng.uniform(-0.05, 0.42)
            a, g = s.rng.uniform(0, TAU), s.rng.uniform(0.022, 0.05)
            s.board((x - g * math.cos(a), 0.006, z - g * math.sin(a)), (x + g * math.cos(a), 0.012 + g * 0.35 * s.rng.random(), z + g * math.sin(a)), 0.030, 0.005, colour="#FFE6BC", rings=0)


def stone_block(s: Solid):
    """Limestone on two sleepers: rough below, above it the mason is freeing a round font (top at 0.95)."""
    for x in (-0.20, 0.20):
        s.board((x, 0.055, -0.34), (x, 0.055, 0.34), 0.13, 0.11, "board", colour=OAK, rings=2, worn=0.012)
    with s.at(0, 0.108):
        _rough_block(s, 0.62, 0.42, 0.54, "stone", "#EFDDBB", 0.034, 5)
    # Stepped shoulders still square, then the turned part.
    with s.at(0, 0.52, yaw=4):
        _rough_block(s, 0.53, 0.115, 0.47, "stone", "#F5E6C8", 0.024, 4)
    profile = [(0, 0.60), (0.215, 0.62), (0.205, 0.665), (0.165, 0.70), (0.150, 0.735), (0.165, 0.765), (0.205, 0.80), (0.232, 0.845), (0.240, 0.890), (0.243, 0.935), (0.232, 0.950), (0.182, 0.950), (0.150, 0.918), (0, 0.905)]
    s.lathe(profile, "stone", 26, "#FFF1D8", 2, wobble=0.012)
    for k in range(s.n(14, 7)):  # leaves carved around the cup: the last ones are still to do
        a = TAU * k / s.n(14, 7) + 0.2
        if 2.2 < a < 3.9:
            continue
        out, side = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        rows = [[out * (r + d) + side * w * q + [0, y, 0] for q, d in ((-1, 0), (0, 0.016), (1, 0))] for y, r, w in
                ((0.775, 0.172, 0.018), (0.812, 0.210, 0.040), (0.852, 0.232, 0.036), (0.888, 0.240, 0.004))]
        s.sheet(rows, 0.012, "stone", "#FFF6E2", (0.15, 0.15))
    if s.near(1):
        for k in range(s.n(22)):  # splinters on the ledges and on the ground
            a = s.rng.uniform(0, TAU)
            high = k % 4 == 0
            r, g = (0.27, 0.030) if high else (s.rng.uniform(0.40, 0.58), s.rng.uniform(0.025, 0.07))
            s.blob((math.cos(a) * r * 0.95, (0.637 if high else 0.0) + g * 0.22, math.sin(a) * r * 0.86), (g * 1.4, g * 0.6, g), "stone", "#F1E2C4", 5, 4, 0.5)


def writing_stand(s: Solid):
    """Standing desk: the slope faces the writer (+Z), its middle is at 0.95; ledger, ink and quill."""
    for x in (-1, 1):
        s.board((x * 0.19, 0.028, -0.21), (x * 0.19, 0.028, 0.21), 0.062, 0.056, "board", colour=DARK, rings=2, worn=0.012)
        s.board((x * 0.19, 0.045, 0), (x * 0.19, 0.86, -0.01), 0.075, 0.045, "board", up=(1, 0, 0), colour=OAK, rings=3)
        for z in (-1, 1):
            s.board((x * 0.19, 0.055, z * 0.155), (x * 0.19, 0.21, z * 0.02), 0.035, 0.032, "board", up=(1, 0, 0), colour=OAK, rings=0)
    s.board((-0.20, 0.30, 0), (0.20, 0.30, 0), 0.075, 0.032, "board", up=(0, 0, 1), colour=OAK, rings=1)
    s.board((-0.215, 0.545, -0.005), (0.215, 0.545, -0.005), 0.24, 0.024, colour="#C79A6C", rings=2)
    for x, tall, deep, colour in ((-0.13, 0.036, 0.17, "#8A3B2C"), (-0.125, 0.030, 0.16, "#5C6B48")):
        with s.at(x, 0.558 + (0.036 if colour == "#5C6B48" else 0), -0.01, yaw=5 if tall < 0.034 else -3):
            s.slab(0.13, tall, deep, "pages", "cover", colour, "#F1E0BC", worn=0.003)
    for k in range(s.n(4, 2)):  # rolled papers on the shelf
        with s.at(0.045 + k * 0.034 - (0.05 if k == 3 else 0), 0.575 + (0.027 if k == 3 else 0), 0):
            s.tube([(0, 0, -0.105 + 0.01 * k), (0, 0, 0.10 + 0.008 * k)], 0.0165, "linen", 8, "#F2E3C0", 0.5, "pages")
    with s.at(0, 0.945, 0, pitch=17):
        for z, w in ((-0.135, 0.128), (0.0, 0.134), (0.135, 0.128)):
            s.board((-0.31, -0.016, z), (0.31, -0.016, z), w, 0.026, colour="#C79A6C", rings=3)
        for x in (-0.19, 0.19):
            s.board((x, -0.045, -0.18), (x, -0.045, 0.18), 0.045, 0.035, "board", colour=OAK, rings=0)
        s.board((-0.31, 0.006, 0.205), (0.31, 0.006, 0.205), 0.050, 0.018, up=(0, 0, 1), colour=OAK, rings=2)
        s.board((-0.31, 0.002, -0.205), (0.31, 0.002, -0.205), 0.042, 0.016, up=(0, 0, 1), colour=OAK, rings=1)
        with s.at(-0.03, -0.002, 0.03):  # open book: two swollen halves
            s.slab(0.40, 0.010, 0.285, "leather", "leather", "#7E4630", worn=0.003)
            for way in (-1, 1):
                m, k = 3, s.n(7, 4)
                rows = [[(way * (0.004 + 0.183 * q), 0.012 + 0.030 * math.sin(min(1, q * 1.25 + 0.10) * math.pi) ** 0.7 * (1 - 0.45 * q), z) for q in np.linspace(0, 1, k)] for z in (-0.130, 0, 0.130)]
                s.sheet(rows, 0.012, "linen", "#FBF0D2", (0.35, 0.4))
                for line in range(s.n(9, 0) if s.near(0) else 0):  # written lines, no letters
                    if way == 1 and line > 5:
                        continue
                    z = -0.100 + line * 0.024
                    end = 0.90 if line % 4 != 3 else 0.55
                    path = [(way * (0.004 + 0.183 * q), 0.0188 + 0.030 * math.sin(min(1, q * 1.25 + 0.10) * math.pi) ** 0.7 * (1 - 0.45 * q), z) for q in np.linspace(0.16, end, 4)]
                    s.tube(path, 0.0022, "plain", 3, "#4A3226", 0.5, None, flat=0.4)
            s.tube([(0.02, 0.040, -0.12), (0.03, 0.044, 0.02), (0.035, 0.030, 0.150), (0.036, 0.008, 0.185)], 0.005, "linen", 4, "#A8342A", 0.5, None, flat=0.3)
        with s.at(0.245, -0.003, -0.12, pitch=-17):  # ink
            s.lathe([(0, 0), (0.030, 0), (0.034, 0.012), (0.030, 0.030), (0.016, 0.040), (0.019, 0.050), (0.013, 0.050), (0.012, 0.040), (0, 0.040)], "clay", 11, "#5B7489", 1, tints=["#FFFFFF"] * 7 + ["#221812"] * 2)
            quill = curve([(0.004, 0.035, 0.002), (0.018, 0.105, -0.012), (0.045, 0.170, -0.030), (0.085, 0.225, -0.045)], s.n(7, 4))
            s.tube(quill, [0.0022, 0.0024, 0.0014], "plain", 4, "#EBDDBE", 0.4, "round")
            rows = [[p + np.array([-w * 0.75, w * 0.5, 0.0]), p + np.array([0, 0.0015, 0.0015]), p + np.array([w * 1.0, -w * 0.55, 0.006])]
                    for p, w in zip(curve(quill[len(quill) // 3:], 6), (0.003, 0.014, 0.018, 0.017, 0.013, 0.002))]
            s.sheet(rows, 0.002, "plain", "#F4EFE2", (0.3, 0.5), [[1, 0.8, 0.94]] * 6)


def brazier(s: Solid):
    """Iron bowl on three legs, rim at 0.50: embers under a crust of ash and new charcoal."""
    s.lathe([(0, 0.300), (0.105, 0.305), (0.185, 0.350), (0.232, 0.425), (0.250, 0.490), (0.268, 0.494), (0.268, 0.504), (0.240, 0.504), (0.215, 0.430), (0, 0.415)], "iron", 24, "#FFFFFF", 4, wobble=0.015)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        out = np.array([math.cos(a), 0, math.sin(a)])
        path = curve([out * 0.262 + [0, 0.485, 0], out * 0.275 + [0, 0.36, 0], out * 0.215 + [0, 0.20, 0], out * 0.245 + [0, 0.06, 0], out * 0.300 + [0, 0.012, 0]], s.n(9, 4))
        s.tube(path, [0.014, 0.017, 0.015, 0.017, 0.022], "iron", 7, "#FFFFFF", 0.6, "iron")
        s.blob(out * 0.268 + [0, 0.470, 0], (0.030, 0.030, 0.030), "metal", "#B98A4A", 7, 4, 0.05)
    s.tube(loop((0, 0.165, 0), 0.218, 0.218, s.n(22, 9)), 0.0085, "iron", 6, "#FFFFFF", 0.6, None)
    for x in (-1, 1):  # ring handles
        with s.at(x * 0.272, 0.445, 0):
            s.tube(loop((x * 0.012, -0.028, 0), 0.034, 0.034, s.n(13, 7), "x"), 0.006, "iron", 5, "#FFFFFF", 0.4, None)
    s.lathe([(0, 0.40), (0.222, 0.44), (0.17, 0.475), (0.09, 0.500), (0, 0.508)], "coals", 18, "#FFFFFF", 2, wobble=0.10)
    for k in range(s.n(26, 9)):
        r = 0.195 * math.sqrt((k + 0.5) / s.n(26, 9))
        a = k * 2.4
        g = s.rng.uniform(0.045, 0.072)
        lit = k % 3 != 0
        s.blob((math.cos(a) * r, 0.512 - 0.9 * r * r + 0.004 * (k % 3), math.sin(a) * r), (g * 1.25, g * 0.8, g), "coals" if lit else "stone",
               "#FFFFFF" if lit else s.rng.choice(("#5A4E48", "#A79C90", "#3F3733")), 6, 4, 0.45, spread=0.04)
    if s.near(1):
        for x, z, a in ((-0.05, 0.03, 0.5), (0.06, -0.04, 2.2)):  # half burnt sticks
            w = np.array([math.cos(a) * 0.12, 0.012, math.sin(a) * 0.12])
            c = np.array([x, 0.545, z])
            s.tube([c - w, c, c + w], [0.015, 0.017, 0.014], "bark", 7, "#6B5A50", 0.6, ("coals", "ring_a"), wobble=0.15)


def loom_frame(s: Solid):
    """Upright loom 1.60 high, leaning a little: cloth begun at the top, warp pulled down by clay weights."""
    half, lean = 0.60, 0.16
    z_at = lambda y: -lean * (y / 1.60) + 0.06
    for x in (-1, 1):
        s.board((x * half, 0.0, z_at(0)), (x * half, 1.60, z_at(1.6)), 0.085, 0.060, "board", up=(1, 0, 0), colour=OAK, rings=4, worn=0.010)
        s.board((x * half, 0.0, -0.42), (x * half, 1.05, z_at(1.05) - 0.02), 0.058, 0.045, "board", up=(1, 0, 0), colour=OAK, rings=2)
        s.board((x * half, 0.030, -0.46), (x * half, 0.030, 0.17), 0.075, 0.055, "board", colour=DARK, rings=2, worn=0.012)
        s.tube([(x * half, 0.78, z_at(0.78) + 0.02), (x * half, 0.785, z_at(0.78) + 0.150)], [0.016, 0.013], "wood", 7, PINE, 0.5, "ring_a")
        for k in range(3 if s.near(0) else 1):
            with s.at(x * half, 1.505 + 0.016 * k, z_at(1.52), pitch=-6):
                s.rope(loop((0, 0, 0.015), 0.055, 0.075, s.n(11, 6)), 0.008)
    s.tube([(-half - 0.12, 1.53, z_at(1.53) + 0.05), (half + 0.12, 1.53, z_at(1.53) + 0.05)], 0.036, "wood", 11, "#CDA67C", 1.5, "ring_a", wobble=0.03)
    s.board((-half, 0.30, z_at(0.30)), (half, 0.30, z_at(0.30)), 0.075, 0.036, "board", up=(0, 0, 1), colour=OAK, rings=2)
    s.tube([(-half - 0.05, 0.80, z_at(0.78) + 0.115), (half + 0.05, 0.80, z_at(0.78) + 0.115)], 0.016, "wood", 8, PINE, 1.5, "ring_b")
    wide, edge = 0.94, 0.985  # width of the cloth, height the weaving has reached
    face = lambda y: z_at(1.53) + 0.088 - (1.53 - y) * 0.012
    m, k = s.n(9, 4), s.n(13, 6)
    rows = []
    for i in range(m):
        t = i / (m - 1)
        y = 1.545 + (edge - 1.545) * t
        rows.append([((j / (k - 1) - 0.5) * wide * (1 - 0.035 * math.sin(t * math.pi)), y - (0.010 * math.sin(j * 1.7) if t == 1 else 0), face(y) + 0.005 * math.sin(j * 1.1 + t * 4)) for j in range(k)])
    s.sheet(rows, 0.009, "weave", "#F7E9D4", (0.99, 0.62))
    count = s.n(30, 10)
    for j in range(count):  # warp, two sheds
        x = ((j + 0.5) / count - 0.5) * wide * 0.96
        shed = 0.055 if j % 2 else -0.006
        low = 0.265 + 0.018 * math.sin(j // 3 * 2.1)
        s.tube([(x, edge + 0.03, face(edge)), (x, 0.80, face(0.8) + shed), (x, low, face(0.3) - 0.02 + shed * 0.4)], 0.0026 if s.near(0) else 0.004, "plain", 3, "#F3E6C8", 1.0, None)
    groups = s.n(10, 5)
    for j in range(groups):  # weights, each with its bunch of threads
        x = ((j + 0.5) / groups - 0.5) * wide * 0.96
        z = face(0.3) - 0.012 + (0.022 if j % 2 else -0.012)
        y = 0.205 + 0.018 * math.sin(j * 2.1)
        with s.at(x, y, z, yaw=78 + s.rng.uniform(-16, 16)):
            s.lathe([(0.013, -0.018), (0.040, -0.018), (0.046, 0), (0.040, 0.018), (0.013, 0.018), (0.013, -0.018)], "clay", 11, "#F0D6C2", 1) if s.level == 2 else s.tube(loop((0, 0, 0), 0.030, 0.030, s.n(11, 6), "z"), 0.017, "clay", 7, "#F0D6C2", 0.4, None)
        s.rope([(x, y + 0.022, z), (x, y + 0.075, z), (x, y + 0.105, z)], 0.005)
    # Batten ready under the cloth, and a basket-less detail: two balls of wool on the sill.
    s.board((-0.30, edge - 0.055, face(edge) + 0.026), (0.24, edge - 0.045, face(edge) + 0.026), 0.045, 0.010, up=(0, 0, 1), colour="#C08A54", rings=1, worn=0.004)
    for x, colour in ((0.40, "#B5533C"), (0.475, "#D9A441"), (0.44, "#4F7480")):
        y = 0.060 if colour != "#4F7480" else 0.125
        with s.at(x, y, 0.17 if y < 0.1 else 0.165, roll=30, yaw=40):
            s.blob((0, 0, 0), (0.105, 0.100, 0.105), "rope", colour, 9, 6, 0.04, yaw=0)


def rope_post(s: Solid):
    """Mooring or bell post 1.15 high with the rope hitched at 1.00 and its tail hanging to the ground."""
    line = curve([(0.012, -0.10, 0), (-0.008, 0.35, 0.008), (0.006, 0.8, -0.006), (0, 1.13, 0)], s.n(8, 4))
    s.tube(line, [0.090, 0.082, 0.078, 0.074, 0.076], "bark", 13, "#EFDCC8", 1.4, "ring_a", wobble=0.10, section=lambda a: 1 + 0.03 * math.sin(a * 5))
    s.lathe([(0, 1.125), (0.086, 1.125), (0.092, 1.140), (0.070, 1.165), (0, 1.178)], "wood", 13, "#C79A6C", 1, wobble=0.03)
    _pebbles(s, (0, 0), 0.135, 9, 0.105)
    turns, steps = 5, s.n(70, 26)
    coil = []
    for t in np.linspace(0, 1, steps):
        a = TAU * turns * t + 0.8
        r = 0.094 + 0.004 * math.sin(a * 0.5)
        coil.append((math.cos(a) * r, 0.945 + 0.115 * t + 0.004 * math.sin(a * 1.3), math.sin(a) * r))
    s.rope(coil, 0.0135, sides=6)
    a = TAU * turns + 0.8
    end = np.array(coil[-1])
    s.rope(curve([end, (0.045, 1.045, 0.118), (-0.012, 0.985, 0.128), (-0.020, 0.930, 0.120), (0.004, 0.905, 0.118)], s.n(9, 5)), 0.0135, sides=6)  # hitch over the turns
    s.rope(curve([(0.0, 0.915, 0.112), (0.030, 0.70, 0.135), (0.012, 0.42, 0.130), (0.05, 0.16, 0.165), (0.12, 0.030, 0.235), (0.215, 0.016, 0.215)], s.n(16, 7)), 0.0135, sides=6)
    with s.at(0.285, 0, 0.12):  # slack coiled on the ground
        ring = []
        for t in np.linspace(0, 1, s.n(44, 16)):
            q = TAU * 2.7 * t + 1.9
            ring.append((math.cos(q) * (0.125 - 0.022 * t), 0.014 + 0.050 * t, math.sin(q) * (0.105 - 0.018 * t)))
        s.rope(ring, 0.0135, sides=6)
    with s.at(0, 0.62, 0):  # a cleat to hang tools
        s.tube([(-0.07, 0.0, 0.02), (-0.135, 0.030, 0.045), (-0.165, 0.065, 0.055)], [0.017, 0.015, 0.012], "wood", 7, PINE, 0.5, "ring_a")


# --- low stool, bread, scales

def _stain(s: Solid, since: int, tone):
    """Multiplies the colours of what was built after `since` by `tone(point)`: mud, grease, wear."""
    for i in range(since, len(s.verts)):
        s.cols[i] = np.clip(s.cols[i] * tone(s.verts[i]), 0, 1)


def _mud(point):
    """Damp earth on the feet of the furniture, gone by 14 cm."""
    k = max(0.0, 1 - point[1] / 0.14)
    return 1 - k * np.array([0.34, 0.40, 0.46])


def _resting(s: Solid):
    """Height of what is built so far under a point: whatever lies on it really touches it.
    Over the gap between two planks it is the height of the nearer one."""
    tree = BVHTree.FromPolygons([Vector(v) for v in s.verts], s.faces)

    def height(x, z):
        hits = [tree.ray_cast(Vector((x, 3.0, z + g)), Vector((0, -1, 0)))[0] for g in (0, -0.006, 0.006, -0.012, 0.012)]
        found = [q.y for q in hits if q is not None]
        return next(y for y in found if y > max(found) - 0.012)
    return height


def _heap(s: Solid, top, at, wide, deep, tall, colour, cell="plain", rings=4, sides=18, ragged=0.16, peak=1.3, fade=("#F3E2C2",)):
    """Loose powder on the uneven surface `top`: ragged rim, `peak` above 1 gives a pointed mound.
    `fade`: colours of the last rings, so that a thin dust melts into the wood."""
    seed, rows = s.rng.uniform(0, 99), []
    for q in np.linspace(0, 1, rings + 1):
        ring = []
        for j in range(sides):
            a = TAU * j / sides
            r = q * (1 + ragged * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, seed))) * 1.6)
            x, z = at[0] + math.cos(a) * r * wide / 2, at[1] + math.sin(a) * r * deep / 2
            lift = tall * (1 - q) ** peak * (1 + 0.25 * noise.noise(Vector((x * 40, z * 40, seed))) * (q > 0))
            ring.append((x, top(x, z) + lift + (0.0012 if q < 1 else -0.0015), z))
        rows.append(ring)
    low = min(p[1] for p in rows[-1]) - 0.002
    rows.append([(at[0], low, at[1])] * sides)
    tones = np.array([s.shade(colour, 0.03)] * (rings + 1 - len(fade)) + [hue(c) for c in (*fade, fade[-1])])
    s.grid(rows, cell, [*np.linspace(0.05, 0.9, rings + 1), 0.95], [j * 2 / sides for j in range(sides + 1)], tones, window=(0, 0, 1, 1))


def _bag(s: Solid, at, wide, tall, colour, filling):
    """Open sack, its mouth rolled outwards, full to the brim."""
    r = wide / 2
    profile = [(0, 0), (r * 0.84, 0), (r * 1.02, tall * 0.22), (r * 0.96, tall * 0.62), (r * 0.80, tall * 0.86),
               (r * 0.96, tall * 0.88), (r * 0.98, tall * 0.96), (r * 0.84, tall), (r * 0.72, tall * 0.94), (0, tall * 0.92)]
    tints = ["#C9B79C", "#DCCBB0", *["#FFFFFF"] * 8]
    with s.at(*at, yaw=s.rng.uniform(0, 90)):
        s.lathe(profile, "sack", 11, colour, 2, deep=0.9, wobble=0.14, tints=tints)
        s.lathe([(0, tall * 0.90), (r * 0.80, tall * 0.97), (r * 0.50, tall * 1.09), (0, tall * 1.15)], "plain", 12, filling, 1, deep=0.9, wobble=0.10, spread=0.03)


def _pegged(s: Solid, points, out):
    """Wooden pegs that lock the joints, a little proud; `out` is the way they look."""
    for p in points:
        p, way = np.array(p, float), np.array(out, float)
        s.tube([p - way * 0.004, p + way * 0.0035], [0.0085, 0.0070], "wood", 6, DARK, 0.4, "ring_b", up=(0.3, 1, 0.2))


def _nail(s: Solid, at, out):
    """Hammered head of a wrought nail."""
    at, out = np.array(at, float), np.array(out, float)
    s.tube([at - out * 0.003, at + out * 0.0035], [0.0085, 0.0055], "metal", 6, "#77706A", 0.3, "metal", up=(0.3, 1, 0.2))


def stool_low(s: Solid):
    """Three legged stool: seat of two joined planks, dished by use at 0.34; wedged legs, tenoned rungs."""
    # Seat: polar rings, the grain runs straight across it (two rows of the wood cell with their joint).
    profile = [(0, 0.3340), (0.045, 0.3344), (0.092, 0.3368), (0.128, 0.3405), (0.150, 0.3425), (0.163, 0.3405), (0.170, 0.3335),
               (0.170, 0.3130), (0.163, 0.3045), (0.090, 0.3035), (0, 0.3035)]
    sides, seed, verts, cols = 28, s.rng.uniform(0, 9), [], []
    wood, worn = s.shade("#E2B485", 0.03), hue("#FFEBCB")
    run = [0.0]
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        run.append(run[-1] + math.hypot(r1 - r0, y1 - y0) * (1 if len(run) < 8 else -1))
    for k, (r, y) in enumerate(profile):
        for j in range(sides):
            a = TAU * j / sides
            q = r * (1 + 0.010 * math.sin(a * 2 + seed) + 0.006 * math.sin(a * 5 + seed * 2))
            nick = 0.004 * max(0, math.sin(a * 3 + seed * 3)) ** 12 if k in (5, 6) else 0
            verts.append((math.cos(a) * (q - nick), y - nick, math.sin(a) * (q - nick)))
            soft = max(0, 1 - ((r / 0.125) ** 2)) if k < 6 else 0
            rim = 0.90 if k in (4, 5) else 0.84 if k > 7 else 1.0
            cols.append(wood * rim * (1 - soft) + wood * worn * 1.22 * soft)
    place = lambda k, j: s._uv("wood", (0.10, 0.567, 0.36, 0.883), 0.5 + math.cos(TAU * j / sides) * run[k] / 0.40, 0.5 + math.sin(TAU * j / sides) * run[k] / 0.40)
    faces, uvs = [], []
    for k in range(len(profile) - 1):
        for j in range(sides):
            corners = [(k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j)]
            corners = corners[:1] + corners[2:] if k == 0 else corners[:3] if k == len(profile) - 2 else corners
            faces.append([(a * sides + b % sides) if profile[a][0] else a * sides for a, b in corners])
            uvs.append([place(a, b) for a, b in corners])
    s.part(verts, faces, uvs, cols)
    for x in (-0.115, 0.108):  # iron staples over the joint, driven in after it opened
        s.tube([(x, 0.334, -0.019), (x, 0.3412, -0.017), (x + 0.002, 0.3412, 0.017), (x + 0.002, 0.334, 0.019)], 0.0030, "metal", 5, "#8D8881", 0.3, None)
    since = len(s.verts)
    feet, heads = [], []
    for k in range(3):
        a = TAU * (k / 3) + math.pi / 6  # two legs in front, one behind
        out = np.array([math.cos(a), 0, math.sin(a)])
        foot, head = out * 0.158, out * 0.098 + [0, 0.318, 0]
        feet.append(foot)
        heads.append(head)
        way = head - foot
        line = [foot + way * t for t in (0, 0.03, 0.22, 0.40, 0.62, 0.86, 1.0)]
        s.tube(line, np.array([0.0165, 0.0185, 0.0195, 0.0225, 0.0205, 0.0165, 0.0150]), "wood", 9, OAK, 1.1, "ring_a", wobble=0.05)
        with s.at(*(out * 0.0985), yaw=-math.degrees(a)):  # tenon through the seat, with its wedge
            s.tube([(0, 0.325, 0), (0, 0.3385, 0), (0, 0.3402, 0)], np.array([0.0150, 0.0150, 0.0136]), "wood", 9, "#F0CB98", 0.5, "ring_b")
            s.board((0, 0.3395, -0.0125), (0, 0.3395, 0.0125), 0.0042, 0.0044, colour="#8E6844", rings=0, worn=0.001)
    for k, (tall, low) in enumerate(((0.100, 0.100), (0.134, 0.134), (0.168, 0.168))):  # rungs at three heights: the mortises do not meet
        ends = [feet[q] + (heads[q] - feet[q]) * h / 0.318 for q, h in ((k, tall), ((k + 1) % 3, low))]
        way = ends[1] - ends[0]
        way /= np.linalg.norm(way)
        a, b = ends[0] - way * 0.029, ends[1] + way * 0.029
        stops, thick = (0, 0.012, 0.21, 0.24, 0.5, 0.76, 0.79, 0.988, 1), np.array([0.0072, 0.0086, 0.0086, 0.0118, 0.0136, 0.0118, 0.0086, 0.0086, 0.0072])
        mark = len(s.verts)
        s.tube([a + (b - a) * t for t in stops], thick, "wood", 8, "#D6A673", 0.9, "ring_b", wobble=0.03)
        if k == 0:  # the front one, where the heels rest
            middle = (a + b) / 2
            _stain(s, mark, lambda p: 1 + 0.45 * max(0, 1 - (np.linalg.norm(np.array(p) - middle) / 0.09)) * (p[1] > middle[1]))
    # Cracked leg bound with twine.
    way = heads[1] - feet[1]
    for k in range(4):
        q = feet[1] + way * (0.665 + 0.030 * k)
        s.rope(loop(q, 0.0212 - 0.0006 * k, 0.0212 - 0.0006 * k, 9, tilt=0.002), 0.0042, TWINE, 4)
    s.rope(curve([feet[1] + way * 0.70 + [-0.016, 0, 0.016], feet[1] + way * 0.64 + [-0.021, 0, 0.022], feet[1] + way * 0.56 + [-0.019, 0, 0.024]], 4), 0.0034, TWINE, 4)
    _stain(s, since, _mud)


def _dough(s: Solid, top, at, wide, tall, deep, yaw):
    """Dough being worked: flat below, swollen side, the marks of the knuckles in front, the far edge folded over."""
    profile = [(0, 0), (0.84, 0), (0.97, 0.12), (1.0, 0.32), (0.95, 0.56), (0.83, 0.78), (0.66, 0.92), (0.46, 0.98), (0.24, 1.0), (0, 1.0)]
    sides, seed = 30, s.rng.uniform(0, 99)
    knuckles = [(-0.40 + 0.27 * k, 0.50 - 0.05 * (k - 1.5) ** 2) for k in range(4)]
    rows = []
    for r, y in profile:
        ring = []
        for j in range(sides):
            a = TAU * j / sides
            q = r * (1 + 0.10 * noise.noise(Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, seed + y))))
            x, z = math.cos(a) * q, math.sin(a) * q
            dent = sum(math.exp(-(((x - u) / 0.095) ** 2 + ((z - v) / 0.15) ** 2)) for u, v in knuckles) if y > 0.5 else 0
            ring.append((x * wide / 2, y * tall * (1 - 0.10 * z) - dent * tall * 0.27, z * deep / 2))
        rows.append(ring)
    with s.at(at[0], top(*at) - 0.001, at[1], yaw=yaw):
        s.grid(rows, "plain", list(np.linspace(0.05, 0.95, len(rows))), [j * 2 / sides for j in range(sides + 1)],
               np.array([hue(c) for c in ("#D9BC8A", "#D9BC8A", "#E6CB9A", "#EFD9AC", "#F4E1B8", *["#F8E8C4"] * 5)]), window=(0, 0, 1, 1))
        # The far side folded over the top: a second, flatter swelling that sinks into the first.
        s.blob((0.004, tall * 0.80, -deep * 0.17), (wide * 0.74, tall * 0.66, deep * 0.52), "plain", "#F8E8C4", 16, 8, 0.12, yaw=-6, pitch=-11, spread=0.02)


def kneading_table(s: Solid):
    """Baker's table: thick board at 0.78 with an upstand on three sides, dough, flour and pin; dough trough below."""
    since = len(s.verts)
    leg = lambda x, z, y: np.array([x * (0.585 - 0.030 * y / 0.73), y, z * (0.268 - 0.018 * y / 0.73)])
    for x in (-1, 1):
        for z in (-1, 1):
            s.board(leg(x, z, 0), leg(x, z, 0.735), 0.068, 0.064, "board", up=(1, 0, 0), colour=OAK, rings=2, worn=0.010)
        s.board((x * 0.580, 0.150, -0.325), (x * 0.580, 0.150, 0.325), 0.062, 0.034, "board", up=(1, 0, 0), colour=OAK, rings=1, worn=0.007)  # through the legs
        for z in (-1, 1):  # wedge behind the tenon
            s.board((x * 0.580, 0.112, z * 0.3075), (x * 0.580, 0.192, z * 0.3075), 0.013, 0.015, up=(0, 0, 1), colour=PINE, rings=0)
        s.board((x * 0.557, 0.675, -0.225), (x * 0.557, 0.675, 0.225), 0.092, 0.030, "board", up=(1, 0, 0), colour=OAK, rings=1)
    for z in (-1, 1):
        s.board((-0.53, 0.675, z * 0.252), (0.53, 0.675, z * 0.252), 0.092, 0.030, "board", up=(0, 0, 1), colour=OAK, rings=2)
    _pegged(s, [(x * 0.560 + g, 0.675 + h, 0.2870) for x in (-1, 1) for g, h in ((-0.013, 0.022), (0.013, -0.022))], (0, 0, 1))
    _stain(s, since, _mud)
    # Working board: three thick planks, the front edge rounded by aprons and forearms.
    planks = len(s.verts)
    for z, w, colour in ((-0.206, 0.196, "#E9C594"), (0.003, 0.216, "#F1D1A2"), (0.2185, 0.210, "#EDCA9A")):
        s.board((-0.629, 0.7525, z), (0.629, 0.7525, z), w, 0.055, colour=colour, rings=3, worn=0.013 if z > 0.2 else 0.006, metres=1.3)
    _stain(s, planks, lambda p: 1 + 0.10 * max(0, 1 - abs(p[0]) / 0.5) * (p[1] > 0.77))
    top = _resting(s)
    s.board((-0.650, 0.772, -0.314), (0.650, 0.772, -0.314), 0.128, 0.022, "wood", up=(0, 0, 1), colour="#D9AC78", rings=2, worn=0.007)
    for x in (-1, 1):
        s.board((x * 0.639, 0.772, -0.302), (x * 0.639, 0.760, 0.322), 0.122, 0.022, "wood", up=(1, 0, 0), colour="#D9AC78", rings=2, worn=0.009)
        for z, y in ((-0.20, 0.752), (0.02, 0.746), (0.235, 0.744)):  # nails, each with its own angle
            _nail(s, (x * 0.649, y, z), (x, 0, 0))
    for x in (-0.60, -0.21, 0.18, 0.59):
        _nail(s, (x, 0.754, -0.324), (0, 0, -1))
    for x, z, a in ((0.44, 0.17, 0.3), (0.47, 0.19, 0.42), (-0.40, 0.24, -0.2), (-0.36, 0.20, 1.2), (0.30, 0.25, -0.15)):  # cuts of the scraper
        w = np.array([math.cos(a), 0, math.sin(a)]) * 0.045
        q = np.array([x, 0, z])
        s.tube([(p[0], top(p[0], p[2]) + 0.0003, p[2]) for p in (q - w, q + w)], 0.0014, "plain", 3, "#A67C50", 0.4, None)
    # Flour thrown on the board, a handful still in a heap, the dough and the pin.
    _heap(s, top, (-0.085, 0.045), 0.74, 0.43, 0.0022, "#F6EAD0", rings=5, sides=22, ragged=0.26, peak=0.5, fade=("#EAD0A6", "#D9AC76", "#C08A52"))
    _heap(s, top, (-0.455, -0.115), 0.185, 0.165, 0.050, "#FFFBF0", rings=5, sides=16, ragged=0.16, peak=1.25, fade=("#F6E9CF", "#D9B07C"))
    for x, z, w in ((-0.33, -0.20, 0.050), (-0.51, 0.03, 0.045), (0.345, 0.11, 0.060), (-0.47, 0.10, 0.028)):
        _heap(s, top, (x, z), w, w * 0.7, 0.004, "#F8EED8", rings=2, sides=8, ragged=0.3, fade=("#D2A06A",))
    _dough(s, top, (-0.10, 0.035), 0.315, 0.092, 0.255, 8)
    with s.at(0.205, top(0.205, -0.13) + 0.030, -0.13):  # the next piece, already round
        s.blob((0, 0, 0), (0.118, 0.066, 0.112), "plain", "#F6E4BD", 14, 7, 0.10, tints=["#D9BC8A", "#EAD2A2", "#FFF6DE", "#FFFFFF"], spread=0.03)
    pin = [(-0.235, 0.0075), (-0.231, 0.0125), (-0.205, 0.0145), (-0.172, 0.0105), (-0.162, 0.0110), (-0.160, 0.0225), (-0.154, 0.0258), (-0.05, 0.0268)]
    pin += [(-x, r) for x, r in pin[::-1]]
    a = math.radians(-24)
    way = np.array([math.cos(a), 0, math.sin(a)])
    seat = max(top(*(np.array([0.385, 0.10]) + way[[0, 2]] * t)) for t in (-0.13, 0, 0.13)) + 0.0262
    mark = len(s.verts)
    s.tube([np.array([0.385, seat, 0.10]) + way * x for x, _ in pin], np.array([r for _, r in pin]), "wood", 12, "#DDAA74", 0.9, "ring_a")
    _stain(s, mark, lambda p: 1 + 0.40 * (abs(np.dot(np.array(p) - [0.385, 0, 0.10], way)) < 0.10))
    # Below: two planks on the rails, the dough trough under its cloth, a sack of flour.
    for z in (-0.112, 0.112):
        s.board((-0.625, 0.1905, z), (0.625, 0.1905, z), 0.212, 0.019, "wood", colour="#C99C6C", rings=2)
    with s.at(-0.165, 0.200, 0.0, yaw=1.5):
        s.board((-0.300, 0.011, 0), (0.300, 0.011, 0), 0.235, 0.020, "wood", colour="#D9AC78", rings=1)
        for z in (-1, 1):
            s.board((-0.350, 0.108, z * 0.144), (0.350, 0.108, z * 0.144), 0.205, 0.019, "wood", up=(0, -0.24, z), colour="#D9AC78", rings=2)
        for x in (-1, 1):
            s.board((x * 0.305, 0.104, -0.140), (x * 0.305, 0.104, 0.140), 0.180, 0.020, "wood", up=(x, -0.20, 0), colour="#CFA06C", rings=0)
            s.tube([(x * 0.335, 0.150, -0.153), (x * 0.337, 0.152, 0), (x * 0.335, 0.150, 0.153)], 0.011, "wood", 7, OAK, 0.6, None)
        m, k = 10, 10
        rows = []
        for i in range(m):
            t = i / (m - 1)
            line = []
            for j in range(k):
                g = (j / (k - 1) - 0.5) * 2
                z = -0.185 + 0.37 * min(1, t / 0.74)
                drop = max(0, t - 0.74) / 0.26
                swell = 0.050 * max(0, 1 - (z / 0.17) ** 2) * max(0, 1 - abs(g) ** 3) + 0.009 * math.sin(g * 6 + i * 0.6)
                fold = 0.009 * math.sin(g * 11) * drop
                line.append((g * (0.268 - 0.018 * drop), 0.217 + swell - drop * (0.105 + 0.014 * math.sin(g * 4 + 1)), z + 0.004 + fold - 0.012 * drop))
            rows.append(line)
        s.sheet(rows, 0.006, "linen", "#E9DDC2", (0.75, 0.6), [[1 - 0.10 * (0.5 - 0.5 * math.sin(j * 1.8)) * (i > 6) for j in range(k)] for i in range(m)])
    _bag(s, (0.385, 0.199, 0.005), 0.215, 0.275, "#D9C08E", "#FFFBF0")


def _chain(s: Solid, start, end, links, wire=0.0019):
    """Long links, each at right angles with the next and really through it."""
    start, end = np.array(start, float), np.array(end, float)
    step = (end - start) / links
    pitch = np.linalg.norm(step)
    way = step / pitch
    side = np.cross(way, (0.31, 0.2, 0.93))
    side /= np.linalg.norm(side)
    over = np.cross(way, side)
    for k in range(links):
        middle, flat = start + step * (k + 0.5), side if k % 2 else over
        ring = [middle + way * math.cos(a) * (pitch / 2 + wire * 1.1) + flat * math.sin(a) * pitch * 0.23 for a in np.linspace(0, TAU, 7)]
        s.tube(ring, wire, "metal", 3, BRASS, 0.3, None, up=tuple(np.cross(way, flat)), spread=0.05)


def _weight(s: Solid, at, wide, marks, yaw=0.0):
    """Stone weight turned like a small cheese; the notches on top tell its value."""
    r, tall = wide / 2, wide * 0.72
    with s.at(*at, yaw=yaw):
        s.lathe([(0, 0), (r * 0.84, 0), (r, tall * 0.18), (r * 0.98, tall * 0.74), (r * 0.80, tall), (0, tall * 1.02)], "stone", 12, "#F3E4C8", 1, wobble=0.015,
                tints=["#E0D2BC", "#E0D2BC", "#F2E8D6", "#FFFFFF", "#FFF9EC", "#FFFFFF"], share=0.6)
        for k in range(marks):
            x = (k - (marks - 1) / 2) * r * 0.27
            s.tube([(x, tall * 1.012, -r * 0.36), (x, tall * 1.012, r * 0.36)], r * 0.055, "plain", 3, "#8C6E50", 0.4, None)


def scale_table(s: Solid):
    """Merchant's counter at 0.80 with a brass balance: the beam sits with its knife edge in the fork of the column."""
    since = len(s.verts)
    for x in (-1, 1):
        for z in (-1, 1):
            s.board((x * 0.415, 0, z * 0.245), (x * 0.405, 0.762, z * 0.235), 0.058, 0.056, "board", up=(1, 0, 0), colour=OAK, rings=2, worn=0.009)
        s.board((x * 0.412, 0.170, -0.285), (x * 0.412, 0.170, 0.285), 0.055, 0.030, "board", up=(1, 0, 0), colour=OAK, rings=1)
        s.board((x * 0.407, 0.700, -0.215), (x * 0.407, 0.700, 0.215), 0.115, 0.026, "board", up=(1, 0, 0), colour=OAK, rings=1)
    s.board((-0.385, 0.700, -0.240), (0.385, 0.700, -0.240), 0.115, 0.026, "board", up=(0, 0, 1), colour=OAK, rings=1)
    # Front: two rails and the money drawer, not quite closed.
    for y, w in ((0.749, 0.032), (0.648, 0.024)):
        s.board((-0.385, y, 0.240), (0.385, y, 0.240), w, 0.030, "board", up=(0, 0, 1), colour=OAK, rings=1)
    for x in (-1, 1):
        s.board((x * 0.300, 0.698, 0.238), (x * 0.385, 0.698, 0.238), 0.080, 0.026, "board", up=(0, 0, 1), colour=OAK, rings=0)
        s.board((x * 0.283, 0.696, 0.05), (x * 0.283, 0.696, 0.258), 0.066, 0.012, "wood", up=(1, 0, 0), colour=PINE, rings=0)
    s.board((-0.294, 0.698, 0.264), (0.294, 0.698, 0.264), 0.073, 0.020, "wood", up=(0, 0, 1), colour="#D8A974", rings=1, worn=0.007)
    with s.at(0, 0.703, 0.2745, pitch=90):
        s.lathe([(0, -0.002), (0.020, -0.002), (0.017, 0.0035), (0, 0.005)], "metal", 10, "#77706A", 1)
    s.tube(loop((0, 0.684, 0.2815), 0.019, 0.019, 11, "z"), 0.0036, "metal", 4, "#77706A", 0.3, None)
    _pegged(s, [(x * 0.406 + g, 0.700 + h, 0.2665) for x in (-1, 1) for g, h in ((-0.010, 0.030), (0.010, -0.030))], (0, 0, 1))
    _stain(s, since, _mud)
    # Counter: planks between two cleats that keep them flat.
    planks = len(s.verts)
    for z, w, colour in ((-0.206, 0.186, "#D2A170"), (-0.008, 0.206, "#C89566"), (0.198, 0.200, "#D6A776")):
        s.board((-0.4222, 0.779, z), (0.4222, 0.779, z), w, 0.042, colour=colour, rings=2, worn=0.011 if z > 0.1 else 0.005, metres=1.2)
    for x in (-1, 1):
        s.board((x * 0.448, 0.778, -0.300), (x * 0.448, 0.778, 0.300), 0.054, 0.045, "wood", colour="#B98556", rings=2, worn=0.010)
        for z in (-0.20, 0.0, 0.20):
            s.tube([(x * 0.448, 0.795, z), (x * 0.448, 0.8018, z)], [0.0085, 0.0075], "wood", 6, DARK, 0.4, "ring_b")
    _stain(s, planks, lambda p: 1 + 0.16 * max(0, 1 - abs(p[0]) / 0.4) * (p[2] > 0.1) * (p[1] > 0.785))  # paler where goods slide across
    for z in (-0.105, 0.105):
        s.board((-0.430, 0.2065, z), (0.430, 0.2065, z), 0.196, 0.018, "wood", colour="#BC8E60", rings=2)
    top = _resting(s)

    # Balance.
    cx, cz, edge, tilt = -0.070, -0.075, 1.225, -3.2
    base = max(top(cx + u, cz + v) for u in (-0.08, 0, 0.08) for v in (-0.05, 0, 0.05))
    with s.at(cx, base - 0.002, cz):
        s.slab(0.225, 0.026, 0.165, "wood", "wood", "#A87650", worn=0.007, top_window=(0.1, 0.325, 0.4, 0.483))
        rise = edge - 0.066 - base
        s.lathe([(0, 0.024), (0.063, 0.024), (0.066, 0.032), (0.058, 0.039), (0.030, 0.046), (0.017, 0.062), (0.0125, 0.105), (0.0190, 0.118), (0.0190, 0.126), (0.0120, 0.138),
                 (0.0100, rise - 0.050), (0.0165, rise - 0.036), (0.0165, rise - 0.028), (0.0125, rise - 0.014), (0.0195, rise), (0.0195, rise + 0.009), (0, rise + 0.010)],
                "metal", 10, BRASS, 1, spread=0.03, tints=["#FFFFFF", "#D9CDB8", "#FFFFFF", "#FFFFFF", "#C9B99C", "#E6DAC4", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#D9CDB8", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#C9B99C", "#FFFFFF", "#FFFFFF", "#FFFFFF"])
    with s.at(cx, edge, cz):
        for z in (-1, 1):  # fork: each cheek ends in a notch, the knife lies in it
            s.board((0, -0.062, z * 0.0135), (0, -0.0005, z * 0.0135), 0.024, 0.0070, "metal", up=(0, 0, 1), colour=BRASS, rings=0, worn=0.0015)
            for x in (-1, 1):
                s.board((x * 0.0085, -0.006, z * 0.0135), (x * 0.0120, 0.016, z * 0.0135), 0.0070, 0.0098, "metal", up=(0, 0, 1), colour=BRASS, rings=0, worn=0.0015)
    arm, drop = 0.205, 0.004
    with s.at(cx, edge, cz, roll=tilt):  # everything here turns about the knife edge
        s.tube([(0, 0.0072, -0.0215), (0, 0.0072, 0.0215)], 0.0072, "metal", 3, "#9C968E", 0.3, "metal", up=(1, 0, 0))
        half = [(0.0, 0.016, 0.0072), (0.022, 0.0165, 0.0066), (0.080, 0.0145, 0.0046), (0.150, 0.0100, 0.0036), (0.194, 0.0085, 0.0034), (0.206, 0.0105, 0.0052), (0.217, 0.0165, 0.0034), (0.219, 0.0235, 0.0024)]
        line = [(-x, y, r) for x, y, r in half[:0:-1]] + half
        s.tube([(x, y, 0) for x, y, _ in line], np.array([r for *_, r in line]), "metal", 8, BRASS, 0.5, "metal", flat=1.55, spread=0.03)
        s.tube([(0, 0.022, 0), (0, 0.045, 0), (0, 0.105, 0)], np.array([0.0045, 0.0030, 0.0012]), "metal", 5, BRASS, 0.3, "metal", up=(1, 0, 0))
        s.blob((0, 0.058, 0), (0.016, 0.016, 0.007), "metal", BRASS, 8, 4, 0, yaw=0)
    c, d = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    pans = []
    for way in (-1, 1):
        x, y = cx + way * arm * c - drop * d, edge + way * arm * d + drop * c
        s.tube(loop((x, y - 0.0065, cz), 0.0115, 0.0145, 8, "x"), 0.0022, "metal", 3, BRASS, 0.3, None)  # stirrup over the beam
        hub = np.array([x, y - 0.0275, cz])
        s.blob(hub + [0, 0.004, 0], (0.013, 0.016, 0.013), "metal", BRASS, 5, 4, 0, yaw=0)
        dish = y - 0.262
        for k in range(3):
            a = TAU * k / 3 + (0.35 if way < 0 else -0.15) + math.pi / 2
            rim = np.array([x + math.cos(a) * 0.0895, dish + 0.0275, cz + math.sin(a) * 0.0895])
            _chain(s, hub + [math.cos(a) * 0.004, 0, math.sin(a) * 0.004], rim, 5)
        s.lathe([(0, 0), (0.045, 0.002), (0.078, 0.0155), (0.0955, 0.0295), (0.0935, 0.0325), (0.076, 0.0205), (0.043, 0.0080), (0, 0.0058)], "metal", 16, BRASS, 2,
                centre=(x, dish, cz), wobble=0.010, spread=0.03, tints=["#D9CDB8"] * 3 + ["#FFFFFF"] * 3 + ["#EADFC8", "#D9CDB8"])
        pans.append((x, dish, cz))
    x, y, z = pans[0]  # dried plums against a stone weight
    for k in range(7):
        a, r = k * 2.4 + 0.5, (0.0, 0.034, 0.040, 0.036, 0.042, 0.038, 0.018)[k]
        g = s.rng.uniform(0.031, 0.037)
        s.blob((x + math.cos(a) * r, y + 0.006 + g * 0.36 + (0.004 if r > 0.03 else 0) + (0.020 if k > 5 else 0), z + math.sin(a) * r), (g * 1.12, g * 0.78, g), "plain", s.rng.choice(("#9A5068", "#85465F", "#AE6070")), 6, 4, 0.14, roll=s.rng.uniform(-15, 15))
    x, y, z = pans[1]
    _weight(s, (x - 0.004, y + 0.0060, z + 0.004), 0.062, 4, 25)
    # Tray of the set: five beds, one empty because that weight is on the pan.
    tx, tz = 0.205, 0.165
    bed = max(top(tx + u, tz + v) for u in (-0.17, 0, 0.17) for v in (-0.04, 0.04))
    with s.at(tx, bed - 0.001, tz, yaw=-5):
        s.board((-0.175, 0.0075, 0), (0.175, 0.0075, 0), 0.105, 0.013, "wood", colour="#A87650", rings=2)
        for v in (-1, 1):
            s.board((-0.182, 0.015, v * 0.0565), (0.182, 0.015, v * 0.0565), 0.030, 0.010, "wood", up=(0, 0, 1), colour="#8F6242", rings=1, worn=0.003)
            s.board((v * 0.179, 0.015, -0.052), (v * 0.179, 0.015, 0.052), 0.030, 0.010, "wood", up=(1, 0, 0), colour="#8F6242", rings=0, worn=0.003)
        at = -0.132
        for wide, marks in ((0.074, 5), (0.062, 4), (0.052, 3), (0.043, 2), (0.034, 1)):
            if marks == 4:  # the bare bed, darker
                s.lathe([(0, 0.0110), (0.034, 0.0110), (0.032, 0.0174), (0.0275, 0.0160), (0, 0.0160)], "wood", 14, "#7A5237", 1)
            else:
                _weight(s, (at, 0.0148, 0), wide, marks, s.rng.uniform(-14, 14))
            at += wide / 2 + 0.013 + {5: 0.031, 4: 0.026, 3: 0.0215, 2: 0.017, 1: 0}[marks]
    # Goods waiting under the counter.
    _bag(s, (-0.215, 0.2145, 0.0), 0.225, 0.270, "#D9C08E", "#FFE09A")
    _bag(s, (0.045, 0.2145, 0.015), 0.180, 0.205, "#C7A98A", "#9A5068")


# name: (recipe, height of the work)
STATIONS = {
    "cutting_block": (cutting_block, 0.85), "wash_tub": (wash_tub, 0.80), "hide_beam": (hide_beam, 1.10),
    "clothes_line": (clothes_line, 1.65), "fish_rack_low": (fish_rack_low, 1.47), "work_trestle": (work_trestle, 0.55),
    "stone_block": (stone_block, 0.95), "writing_stand": (writing_stand, 0.95), "brazier": (brazier, 0.50),
    "loom_frame": (loom_frame, 0.98), "rope_post": (rope_post, 1.0),
    "stool_low": (stool_low, 0.34), "kneading_table": (kneading_table, 0.78), "scale_table": (scale_table, 0.80),
}
