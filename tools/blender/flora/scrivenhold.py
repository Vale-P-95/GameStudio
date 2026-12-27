"""Flora of Scrivenhold from plate 220: tiered lantern linden, night iris, wall ivy, star jasmine,
red geranium, clipped cypress, snapdragons and daisies of the paving cracks, drain mushrooms and
white water lily. Atlas and three levels of detail each. Planters, walls and irons are props and
are not built here.

Origins: ground, except ivy_wall (foot of the wall, the wall is the plane y = 0 and the ivy faces
-y in Blender, +z in Godot), jasmine (soil of the window box, shoots hang below) and waterlily
(water surface).

Usage: python tools/blender/flora/scrivenhold.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_northcoast as lush  # noqa: E402
from atlas import own_tone, rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import export  # noqa: E402
from tree_textures import lerp  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"

NAVY, TEAL, BLUE = rgb("#24455C"), rgb("#2F5A66"), rgb("#2C4E72")
SILVER = rgb("#74897C")
CREAM, DARK = (255, 244, 196), (14, 24, 40)


# --- painters ------------------------------------------------------------------------------

def mirrored(half):
    return half + [(1.0 - x, y) for x, y in reversed(half)]


def heart(piece, colour, centre=(0.5, 0.5), size=0.94, turn=0.0, veins=True, width=2.6):
    """A heart leaf, pointed tip up (before `turn`), stalk at the notch."""
    half = [(0.5, 0.17), (0.60, 0.07), (0.74, 0.04), (0.87, 0.11), (0.95, 0.26), (0.95, 0.43),
            (0.87, 0.59), (0.73, 0.72), (0.60, 0.84), (0.53, 0.95), (0.5, 0.995)]
    c, s = math.cos(turn), math.sin(turn)

    def place(p):
        x, y = (p[0] - 0.5) * size, (p[1] - 0.5) * size
        return (centre[0] + x * c - y * s, centre[1] + x * s + y * c)

    right = [place(p) for p in half]
    left = [place((1 - x, y)) for x, y in half]
    mid = [place((0.5, y)) for y in (0.17, 0.4, 0.62, 0.82, 0.995)]
    piece.shape(right + mid[::-1], lerp(colour, DARK, 0.22))
    piece.shape(left + mid[::-1], lerp(colour, (170, 214, 214), 0.10))
    edge = lerp(colour, DARK, 0.62)
    piece.line(right + left[::-1], edge, width)
    if veins:
        rib = lerp(colour, (168, 200, 188), 0.42)
        piece.line([place((0.5, 0.0)), place((0.5, 0.88))], rib, width * 0.9)
        for y, x, up in [(0.19, 0.82, 0.30), (0.34, 0.86, 0.55), (0.52, 0.76, 0.71)]:
            for side in (1, -1):
                piece.line([place((0.5, y)), place((0.5 + side * (x - 0.5) * 0.55, (y + up) / 2 + 0.02)),
                            place((0.5 + side * (x - 0.5), up))], lerp(rib, colour, 0.25), width * 0.55)


def linden_spray(piece, rng, silver=0.08):
    """A dense rounded spray of hanging heart leaves."""
    spots = []
    for i in range(30):
        r = 0.36 * math.sqrt((i + 0.5) / 30)
        a = i * 2.39996
        spots.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r, a, r))
    for x, y, a, r in sorted(spots, key=lambda s: -s[1]):
        colour = SILVER if rng.random() < silver else [NAVY, TEAL, BLUE, TEAL][rng.integers(0, 4)]
        colour = lerp(colour, (90, 140, 140), rng.uniform(0, 0.16))
        turn = math.pi + (x - 0.5) * 1.5 + rng.uniform(-0.5, 0.5)
        heart(piece, colour, (x, y), rng.uniform(0.24, 0.31), turn, width=1.8)


def mat(piece, rng, base, leaves, shape, count, size):
    """An opaque wall of small leaves: the dark inside of a crown."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for _ in range(count):
        colour = lerp(leaves[rng.integers(0, len(leaves))], DARK, rng.uniform(0.0, 0.35))
        x, y = rng.uniform(0, 1), rng.uniform(0, 1)
        if shape == "heart":
            heart(piece, colour, (x, y), size * rng.uniform(0.8, 1.2), math.pi + rng.uniform(-0.8, 0.8),
                  veins=False, width=1.4)
        else:
            paint.blade(piece, (x, y), math.pi / 2 + rng.uniform(-0.5, 0.5), size * rng.uniform(0.7, 1.3), 0.3,
                        colour, veins=False, width=1.0, steps=8)


def bell(piece):
    """Bell flower unrolled: olive calyx on top, honey petals, a pale heart of light."""
    rows = 24
    stops = [(0.0, rgb("#FFF0B4")), (0.35, rgb("#FFE79A")), (0.7, rgb("#F4BE55")), (1.0, rgb("#C98C38"))]
    for i in range(rows):
        t = i / rows
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                colour = lerp(ca, cb, (t - a) / (b - a))
        piece.shape([(0, t), (1, t), (1, t + 1.0 / rows + 0.01), (0, t + 1.0 / rows + 0.01)], colour)
    for i in range(6):
        x = i / 6
        piece.line([(x, 0.02), (x + 0.012, 0.5), (x, 0.9)], rgb("#B5782E"), 2.4)
        piece.line([(x + 0.083, 0.06), (x + 0.083, 0.55)], rgb("#FFFAD8"), 6.0)
    for i in range(12):
        x = i / 12
        piece.shape([(x, 1.0), (x + 0.04, 0.80 - 0.06 * (i % 2)), (x + 0.085, 1.0)], rgb("#6E7440"), None)
    piece.shape([(0, 0.93), (1, 0.93), (1, 1), (0, 1)], rgb("#5A5E34"))


def ivy_leaf(piece, colour, centre=(0.5, 0.5), size=0.96, turn=0.0, width=2.4):
    half = [(0.5, 0.20), (0.66, 0.08), (0.82, 0.14), (0.77, 0.34), (0.99, 0.54), (0.74, 0.60),
            (0.64, 0.70), (0.5, 0.99)]
    c, s = math.cos(turn), math.sin(turn)

    def place(p):
        x, y = (p[0] - 0.5) * size, (p[1] - 0.5) * size
        return (centre[0] + x * c - y * s, centre[1] + x * s + y * c)

    outline = [place(p) for p in mirrored(half)]
    piece.shape(outline, colour)
    piece.shape([place(p) for p in half] + [place((0.5, 0.5))], lerp(colour, DARK, 0.2))
    piece.line(outline + outline[:1], lerp(colour, DARK, 0.6), width)
    rib = lerp(colour, (170, 206, 196), 0.45)
    for end in [(0.5, 0.9), (0.90, 0.54), (0.10, 0.54), (0.76, 0.18), (0.24, 0.18)]:
        piece.line([place((0.5, 0.34)), place(end)], rib, width * 0.6)


def ivy_spray(piece, rng):
    for i in range(44):
        r = 0.39 * math.sqrt((i + 0.5) / 44)
        a = i * 2.39996
        x, y = 0.5 + math.cos(a) * r * 1.05, 0.5 + math.sin(a) * r * 0.95
        colour = [TEAL, BLUE, rgb("#2A6068"), rgb("#356A70"), NAVY][rng.integers(0, 5)]
        ivy_leaf(piece, colour, (x, y), rng.uniform(0.17, 0.23), math.pi + rng.uniform(-0.9, 0.9), width=1.6)


def cypress_spray(piece, rng):
    """Flat scaled fronds that point up."""
    green = [rgb("#1F5258"), rgb("#2B6664"), rgb("#1A4450"), rgb("#3A766A")]
    piece.line([(0.5, 0.0), (0.5, 0.9)], rgb("#3A3428"), 4.0)
    for k in range(17):
        t = k / 17
        side = 1 if k % 2 else -1
        x, y = 0.5, 0.03 + 0.72 * t
        angle = math.pi / 2 - side * (0.62 - 0.25 * t)
        ux, uy = math.cos(angle), math.sin(angle)
        length = 0.66 * (1 - 0.45 * t)
        aspect = piece.w / piece.h
        for j in range(7):
            s = j / 7
            at = (x + ux * length * s, y + uy * length * s * aspect)
            for twig in (-0.6, 0.0, 0.6):
                paint.blade(piece, at, angle + twig, 0.17 * (1.1 - s * 0.5), 0.38,
                            green[rng.integers(0, 4)], veins=False, width=1.0, peak=0.6, steps=7)
    for j in range(8):
        paint.blade(piece, (0.5, 0.70 + 0.025 * j), math.pi / 2 + (j % 3 - 1) * 0.35, 0.3, 0.3, green[1],
                    veins=False, width=1.0, steps=8)


def star(piece, centre, radius, turn=0.0, width=1.6):
    """Star jasmine: five narrow twisted petals."""
    cx, cy = centre
    aspect = piece.w / piece.h
    for k in range(5):
        a = turn + math.tau * k / 5
        pts = []
        for d, r in [(-0.55, 0.22), (-0.30, 0.75), (0.02, 1.0), (0.30, 0.82), (0.55, 0.22)]:
            pts.append((cx + math.cos(a + d * 0.9) * radius * r, cy + math.sin(a + d * 0.9) * radius * r * aspect))
        piece.shape([(cx, cy)] + pts, rgb("#FBF7E6"), rgb("#9C8C66"), width)
    piece.disc(cx, cy, radius * 0.18, rgb("#E2C24A"), rgb("#7A6A2A"))


def jasmine_spray(piece, rng):
    greens = [rgb("#3E6A38"), rgb("#4E7E3C"), rgb("#2F5636"), rgb("#628E42")]
    for i in range(34):
        r = 0.34 * math.sqrt((i + 0.5) / 34)
        a = i * 2.39996
        paint.blade(piece, (0.5 + math.cos(a) * r * 0.6, 0.5 + math.sin(a) * r * 0.6), a + rng.uniform(-0.5, 0.5),
                    rng.uniform(0.17, 0.25), 0.52, greens[rng.integers(0, 4)], width=1.4, steps=10)
    for i in range(11):
        r = 0.33 * math.sqrt((i + 0.4) / 11)
        a = i * 2.39996 + 1
        star(piece, (0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r), rng.uniform(0.08, 0.105), rng.uniform(0, 6))


def geranium_leaf(piece, rng):
    paint.round_leaf(piece, rgb("#4A7236"), rgb("#8FAA5E"), rng, notch=0.55, lobes=15, wave=0.03)
    ring = [(0.5 + 0.27 * math.cos(a), 0.52 + 0.25 * math.sin(a)) for a in np.linspace(-0.9, math.pi + 0.9, 40)]
    piece.line(ring, rgb("#33502C"), 9.0)


def floret(piece, centre, radius, colour, turn):
    for k in range(5):
        a = turn + math.tau * k / 5
        x, y = centre[0] + math.cos(a) * radius * 0.55, centre[1] + math.sin(a) * radius * 0.55
        piece.disc(x, y, radius * 0.52, colour, lerp(colour, (50, 6, 14), 0.6))
    piece.disc(centre[0], centre[1], radius * 0.2, rgb("#E9B24A"), rgb("#6A1410"))


def geranium_head(piece, rng):
    reds = [rgb("#C4161C"), rgb("#D9231E"), rgb("#A80F1E"), rgb("#E63A24")]
    for i in range(24):
        r = 0.36 * math.sqrt((i + 0.5) / 24)
        a = i * 2.39996
        floret(piece, (0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r), rng.uniform(0.12, 0.15),
               reds[rng.integers(0, 4)], rng.uniform(0, 6))


def iris_petal(piece, beard):
    paint.petal(piece, rgb("#232356"), rgb("#10102C"), veins=7)
    piece.line([(0.5, 0.45), (0.34, 0.72), (0.3, 0.84)], rgb("#3C3C86"), 3.0)
    piece.line([(0.5, 0.45), (0.66, 0.72), (0.7, 0.84)], rgb("#3C3C86"), 3.0)
    if beard:
        for i in range(-3, 4):
            piece.line([(0.5, 0.05), (0.5 + i * 0.055, 0.30), (0.5 + i * 0.09, 0.42 - abs(i) * 0.02)],
                       rgb("#D8CFA0"), 1.8)
        piece.shape([(0.46, 0.03), (0.54, 0.03), (0.55, 0.25), (0.5, 0.40), (0.45, 0.25)], rgb("#E9B728"))


def spike(piece, rng, colour, pale):
    """A flower spike: open florets below, closed buds at the tip."""
    piece.line([(0.5, 0.0), (0.5, 0.94)], rgb("#56713A"), 5.0)
    for k in range(9):
        side = 1 if k % 2 else -1
        paint.blade(piece, (0.5, 0.02 + 0.028 * k), math.pi / 2 - side * rng.uniform(0.5, 1.1),
                    rng.uniform(0.45, 0.7), 0.22, rgb("#587C3C"), width=1.4, steps=10)
    count = 46
    for k in range(count):
        t = k / count
        y = 0.27 + 0.70 * t
        x = 0.5 + (-1, 0, 1)[k % 3] * 0.24 * (1 - 0.8 * t) + rng.uniform(-0.04, 0.04)
        size = 0.20 * (1 - 0.68 * t)
        tone = lerp(colour, pale, rng.uniform(0, 0.55))
        edge = lerp(colour, (40, 24, 40), 0.55)
        piece.disc(x, y, size * 0.8, tone, edge)
        piece.disc(x - size * 0.35, y - 0.004, size * 0.48, lerp(tone, pale, 0.4), edge)
        piece.disc(x + size * 0.35, y - 0.006, size * 0.48, tone, edge)


def daisy(piece):
    for k in range(17):
        a = math.tau * k / 17
        pts = [(0.5 + math.cos(a + d) * r, 0.5 + math.sin(a + d) * r)
               for d, r in [(-0.12, 0.14), (-0.13, 0.42), (0.0, 0.48), (0.13, 0.42), (0.12, 0.14)]]
        piece.shape(pts, rgb("#F8F5E6"), rgb("#98906E"), 1.6)
    piece.disc(0.5, 0.5, 0.17, rgb("#E8B022"), rgb("#8A5E12"))
    piece.disc(0.47, 0.54, 0.07, rgb("#F6D458"))


def cap_top(piece, rng):
    piece.disc(0.5, 0.5, 0.5, rgb("#E4D2AE"), rgb("#8A6E4C"))
    for r, colour in [(0.40, "#D9C29A"), (0.28, "#CDB286"), (0.15, "#BC9C70")]:
        piece.disc(0.5, 0.5, r, rgb(colour))
    for i in range(70):
        a = math.tau * i / 70 + rng.uniform(-0.03, 0.03)
        inner = rng.uniform(0.12, 0.3)
        piece.line([(0.5 + math.cos(a) * inner, 0.5 + math.sin(a) * inner),
                    (0.5 + math.cos(a) * 0.49, 0.5 + math.sin(a) * 0.49)], rgb("#B29670" if i % 2 else "#F1E4C6"), 1.6)


def gills(piece, rng):
    piece.disc(0.5, 0.5, 0.5, rgb("#CDB690"), rgb("#7A6042"))
    for i in range(64):
        a = math.tau * i / 64
        piece.line([(0.5 + math.cos(a) * 0.1, 0.5 + math.sin(a) * 0.1),
                    (0.5 + math.cos(a) * 0.49, 0.5 + math.sin(a) * 0.49)], rgb("#8E7350" if i % 2 else "#F0E2C2"), 2.2)


def lily_pad(piece, rng):
    pts = []
    for i in range(81):
        a = -math.pi / 2 + 0.16 + (math.tau - 0.32) * i / 80
        r = 0.48 * (1 + 0.012 * math.sin(a * 9))
        pts.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r))
    pts = [(0.5, 0.48)] + pts
    piece.shape(pts, rgb("#557A34"), rgb("#2C421E"), 4.0)
    for i in range(14):
        end = pts[1 + int(80 * (i + 0.5) / 14)]
        piece.line([(0.5, 0.48), (0.5 + (end[0] - 0.5) * 0.9, 0.48 + (end[1] - 0.48) * 0.9)], rgb("#8CA852"), 2.4)
    piece.line([(0.5 + (x - 0.5) * 0.92, 0.5 + (y - 0.5) * 0.92) for x, y in pts[1:]], rgb("#7C9A48"), 3.0)


# --- finer paint for the same regions --------------------------------------------------------

def fine_linden_spray(piece, rng, silver=0.08):
    """Hanging heart leaves in three depths: cool and dark behind, lit in front, a ragged rim."""
    places = list(lush.spots(38, 0.37))
    for k, (x, y, a, r) in enumerate(sorted(places, key=lambda q: -q[1] + rng.uniform(-0.12, 0.12))):
        front = k / len(places)
        colour = SILVER if rng.random() < silver else [NAVY, TEAL, BLUE, TEAL][rng.integers(0, 4)]
        colour = lerp(lerp(colour, DARK, 0.30 * (1 - front)), (104, 156, 150), 0.22 * front * rng.random())
        colour = own_tone(colour, (x, y))
        size = rng.uniform(0.21, 0.30)
        angle = -math.pi / 2 + (x - 0.5) * 1.7 + rng.uniform(-0.5, 0.5)
        root = (x - math.cos(angle) * size * 0.45, y - math.sin(angle) * size * 0.45)
        lush.leaf(piece, lush.HEART, root, angle, size, colour, curl=rng.uniform(-0.12, 0.12), width=1.5, steps=12,
                  veins=4, lit=-1 if rng.random() < 0.7 else 1)


def fine_heart(piece, rng, colour):
    piece.line([(0.5, 0.0), (0.51, 0.06), (0.5, 0.14)], lerp(colour, (150, 130, 110), 0.5), 5.0)
    lush.leaf(piece, lush.HEART, (0.5, 0.03), math.pi / 2, 0.955, colour, curl=0.05, width=2.4, steps=22, veins=6)


def fine_mat(piece, rng, base, leaves, half, count, size):
    """The inside of a crown: leaves in the dark, a few catch the light."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for k in range(count):
        front = k / count
        colour = lerp(leaves[rng.integers(0, len(leaves))], DARK, 0.42 * (1 - front) + rng.uniform(0, 0.10))
        angle = (-math.pi / 2 if half is lush.HEART else math.pi / 2) + rng.uniform(-0.6, 0.6)
        lush.leaf(piece, half, (rng.uniform(-0.05, 1.05), rng.uniform(-0.05, 1.05)), angle, size * rng.uniform(0.8, 1.25),
                  colour, width=1.2, steps=8, veins=3 if half is lush.HEART else 0)


def fine_ivy_leaf(piece, rng, colour):
    piece.line([(0.5, 0.0), (0.49, 0.08), (0.5, 0.18)], lerp(colour, (150, 110, 90), 0.5), 5.0)
    lush.leaf(piece, lush.IVY, (0.5, 0.02), math.pi / 2, 0.965, colour, width=2.2, steps=26, veins=0)
    pale = lerp(colour, (206, 226, 200), 0.50)
    for end in [(0.93, 0.50), (0.07, 0.50), (0.76, 0.13), (0.24, 0.13)]:
        bow = (0.5 + (end[0] - 0.5) * 0.5, 0.22 + (end[1] - 0.22) * 0.42)
        piece.line([(0.5, 0.20), bow, (0.5 + (end[0] - 0.5) * 0.88, 0.22 + (end[1] - 0.22) * 0.88)], pale, 2.2)
    for y in (0.40, 0.55, 0.68):
        for side in (-1, 1):
            piece.line([(0.5, y), (0.5 + side * 0.10, y + 0.09)], lerp(pale, colour, 0.35), 1.3)


def fine_ivy_spray(piece, rng):
    """Ivy leaves that hang like shingles, big in front and small and dark behind."""
    tones = [TEAL, BLUE, rgb("#2A6068"), rgb("#356A70"), NAVY]
    places = list(lush.spots(40, 0.40))
    for k, (x, y, a, r) in enumerate(sorted(places, key=lambda q: -q[1] + rng.uniform(-0.15, 0.15))):
        front = k / len(places)
        colour = lerp(tones[rng.integers(0, 5)], DARK, 0.34 * (1 - front))
        size = rng.uniform(0.17, 0.25) * (1.0 - 0.25 * r / 0.4)
        angle = -math.pi / 2 + (x - 0.5) * 1.6 + rng.uniform(-0.6, 0.6)
        root = (x - math.cos(angle) * size * 0.45, y - math.sin(angle) * size * 0.45)
        lush.leaf(piece, lush.IVY, root, angle, size, colour, width=1.4, steps=16, veins=2, lit=-1)


def fine_cypress(piece, rng):
    """A flame of scaly twigs: every twig a row of small overlapping scales, light at its tip."""
    green = [rgb("#1F5258"), rgb("#2B6664"), rgb("#1A4450"), rgb("#3A766A")]
    aspect = piece.w / piece.h
    piece.line([(0.5, 0.0), (0.5, 0.5)], rgb("#3A3428"), 4.0)
    twigs = [(0.02 + 0.66 * k / 24, 1 if k % 2 else -1, 0.70 * (1 - 0.40 * k / 24)) for k in range(24)]
    twigs.append((0.60, 0, 0.72))
    for y, side, length in twigs:
        angle = math.pi / 2 - side * rng.uniform(0.34, 0.86)
        bend = side * 0.55
        colour = green[rng.integers(0, 4)]
        x0, y0 = 0.5, y
        many = 12
        for j in range(many):
            s = j / many
            way = angle + bend * s
            x1, y1 = x0 + math.cos(way) * length / many, y0 + math.sin(way) * length / many * aspect
            tone = lerp(lerp(colour, DARK, 0.30 * (1 - s)), (130, 190, 150), 0.42 * s * s)
            for off in (0.55, -0.55, 0.0):
                lush.leaf(piece, lush.lance(0.46, 0.5), (x0, y0), way + off, 0.145 * (1.15 - 0.55 * s), tone,
                          width=0.9, steps=5, veins=0, rib=0.1)
            x0, y0 = x1, y1


def fine_jasmine_spray(piece, rng):
    greens = [rgb("#3E6A38"), rgb("#4E7E3C"), rgb("#2F5636"), rgb("#628E42")]
    for k, (x, y, a, r) in enumerate(reversed(list(lush.spots(36, 0.30)))):
        colour = lerp(greens[rng.integers(0, 4)], (24, 44, 40), 0.30 * (1 - k / 30))
        lush.leaf(piece, lush.lance(0.46, 0.42), (0.5 + (x - 0.5) * 0.75 - math.cos(a) * 0.05, 0.5 + (y - 0.5) * 0.75 - math.sin(a) * 0.05), a + rng.uniform(-0.5, 0.5),
                  rng.uniform(0.20, 0.29), colour, curl=rng.uniform(-0.25, 0.25), width=1.4, steps=10, veins=3, gloss=0.22)
    for x, y, a, r in lush.spots(9, 0.31):
        # A rosy bud beside each star.
        lush.leaf(piece, lush.lance(0.28, 0.7), (x, y), a + 1.1, 0.12, rgb("#E9C9C0"), width=1.2, steps=6, veins=0)
        fine_star(piece, (x, y), rng.uniform(0.095, 0.125), rng.uniform(0, 6), 1.3)


def fine_star(piece, centre, radius, turn, width):
    """Star jasmine: five narrow petals turned like the arms of a mill, cool at the heart."""
    for k in range(5):
        lush.leaf(piece, [(0.03, 0.0), (0.05, 0.25), (0.13, 0.55), (0.17, 0.75), (0.11, 0.92), (0.0, 1.0)], centre,
                  turn + math.tau * k / 5, radius, rgb("#F6F1DE"), curl=0.22, width=width, steps=10, veins=0, depth=0.55,
                  rib=0.0)
    piece.disc(centre[0], centre[1], radius * 0.17, rgb("#E2C24A"), rgb("#7A6A2A"))


LAYOUT = {
    "lin_a": ((0, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_linden_spray(p, r, 0.05), lambda p, r: linden_spray(p, r, 0.05))),
    "lin_b": ((512, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_linden_spray(p, r, 0.22), lambda p, r: linden_spray(p, r, 0.22))),
    "lin_core": ((1024, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_mat(p, r, rgb("#152A3A"), [NAVY, TEAL, BLUE], lush.HEART, 330, 0.13),
        lambda p, r: mat(p, r, rgb("#152A3A"), [NAVY, TEAL, BLUE], "heart", 260, 0.13))),
    "heart": ((1536, 0, 256, 256), lush.same_mean(
        lambda p, r: fine_heart(p, r, TEAL), lambda p, r: heart(p, TEAL))),
    "heart_silver": ((1792, 0, 256, 256), lush.same_mean(
        lambda p, r: fine_heart(p, r, SILVER), lambda p, r: heart(p, SILVER))),
    "bell": ((1536, 256, 256, 256), lambda p, r: bell(p)),
    "heart_blue": ((1792, 256, 256, 256), lush.same_mean(
        lambda p, r: fine_heart(p, r, BLUE), lambda p, r: heart(p, BLUE))),
    "ivy_spray": ((0, 512, 512, 512), lush.same_mean(fine_ivy_spray, ivy_spray)),
    "ivy_leaf": ((512, 512, 256, 256), lush.same_mean(
        lambda p, r: fine_ivy_leaf(p, r, TEAL), lambda p, r: ivy_leaf(p, TEAL))),
    "ivy_leaf_b": ((768, 512, 256, 256), lush.same_mean(
        lambda p, r: fine_ivy_leaf(p, r, rgb("#2A5474")), lambda p, r: ivy_leaf(p, rgb("#2A5474")))),
    "jas_leaf": ((512, 768, 256, 256), lush.same_mean(
        lambda p, r: lush.leaf(p, lush.lance(0.52, 0.42), (0.5, 0.01), math.pi / 2, 0.97, rgb("#47763A"), curl=0.08,
                               width=2.2, steps=22, veins=6, gloss=0.25),
        lambda p, r: paint.blade(p, (0.5, 0.0), math.pi / 2, 0.98, 0.6, rgb("#47763A"), width=2.4))),
    "jas_star": ((768, 768, 256, 256), lush.same_mean(
        lambda p, r: fine_star(p, (0.5, 0.5), 0.49, 0.3, 2.2), lambda p, r: star(p, (0.5, 0.5), 0.49, 0.3, 2.4))),
    "cyp": ((1024, 512, 256, 512), lush.same_mean(fine_cypress, cypress_spray)),
    "cyp_core": ((1280, 512, 256, 512), lush.same_mean(
        lambda p, r: fine_mat(p, r, rgb("#143A42"), [rgb("#1F5258"), rgb("#2B6664"), rgb("#3A766A")],
                              lush.lance(0.32, 0.5), 700, 0.2),
        lambda p, r: mat(p, r, rgb("#143A42"), [rgb("#1F5258"), rgb("#2B6664"), rgb("#3A766A")], "blade", 420, 0.2))),
    "jas_spray": ((1536, 512, 512, 512), lush.same_mean(fine_jasmine_spray, jasmine_spray)),
    "ger_leaf": ((0, 1024, 384, 384), geranium_leaf),
    "ger_head": ((384, 1024, 384, 384), geranium_head),
    "ger_petal": ((768, 1024, 128, 128), lambda p, r: paint.petal(p, rgb("#D0181C"), rgb("#7E0A14"), veins=3)),
    "iris_blade": ((896, 1024, 128, 768), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 5.95, 0.14, rgb("#355668"), peak=0.34, width=2.4, steps=40)),
    "iris_fall": ((1024, 1024, 256, 384), lambda p, r: iris_petal(p, True)),
    "iris_up": ((1280, 1024, 192, 320), lambda p, r: iris_petal(p, False)),
    "spike_purple": ((1472, 1024, 192, 768), lambda p, r: spike(p, r, rgb("#6A4AA6"), rgb("#B7A0E0"))),
    "spike_gold": ((1664, 1024, 192, 768), lambda p, r: spike(p, r, rgb("#D9861E"), rgb("#FFD46A"))),
    "spike_white": ((1856, 1024, 192, 768), lambda p, r: spike(p, r, rgb("#DCD6BC"), rgb("#FFFBEA"))),
    "daisy": ((0, 1408, 256, 256), lambda p, r: daisy(p)),
    "weed": ((256, 1408, 256, 384), lambda p, r: paint.sprig(
        p, r, [rgb("#55783A"), rgb("#6C8C42"), rgb("#47683A")], rgb("#5A6A34"))),
    "lily_pad": ((512, 1408, 384, 384), lily_pad),
    "lily_petal": ((1024, 1408, 128, 256), lambda p, r: paint.petal(p, rgb("#F8F3E2"), rgb("#E8D48A"), veins=3)),
    "cap": ((1152, 1408, 320, 320), cap_top),
    "gills": ((0, 1792, 256, 256), gills),
    "shroom_stem": ((256, 1792, 128, 256), lambda p, r: paint.stem(p, rgb("#E0D0AC"), r)),
    "stem_green": ((384, 1792, 128, 256), lambda p, r: paint.stem(p, rgb("#56713A"), r)),
    "stem_dark": ((512, 1792, 128, 256), lambda p, r: paint.stem(p, rgb("#2E4A50"), r)),
    "stem_brown": ((640, 1792, 128, 256), lambda p, r: paint.stem(p, rgb("#4E3A2A"), r)),
}


# --- geometry ------------------------------------------------------------------------------

# Outlines the rebuilt plants must keep (Blender axes, metres): low and high corner.
IVY_BOX = ((-1.706, -0.265, -0.05), (1.634, 0.076, 3.037))
JAS_BOX = ((-0.748, -0.379, -0.911), (0.763, 0.295, 0.482))
CYP_BOX = ((-0.402, -0.421, 0.443), (0.416, 0.403, 3.409))
IVY_FAR = 0.565


def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def card(plant, piece, root, along, side, length, width, normal, tone, share, openness, bend=0.0, rows=1):
    """A card from `root` along `along`, with one common normal; `bend` lifts its middle
    (metres, needs rows=2) along `normal`."""
    along, normal = unit(along), unit(normal)
    side = unit(side - along * np.dot(side, along))
    points, uvs = [], []
    for i in range(rows + 1):
        t = i / rows
        p = root + along * length * t + normal * bend * math.sin(math.pi * t)
        points.append([p - side * width / 2, p + side * width / 2])
        uvs.append([(0, t), (1, t)])
    plant.grid(piece, points, [[normal, normal]] * (rows + 1), uvs, tone, share, openness)


def facing(plant, piece, centre, normal, turn, size, tone, share, openness, bend=0.0, rows=1):
    """A square card centred on `centre` that faces `normal`; `turn` spins it."""
    a, b = side_axes(unit(normal))
    along = a * math.cos(turn) + b * math.sin(turn)
    card(plant, piece, centre - along * size / 2, along, np.cross(normal, along), size, size, normal, tone, share,
         openness, bend, rows)


def lathe(plant, piece, centre, axis, profile, sectors, tone, openness, share, wave=0.0, planar=False):
    """A surface of revolution: `profile` is (height along axis, radius) from the rim or foot."""
    axis = unit(axis)
    a, b = side_axes(axis)
    widest = max(r for _, r in profile)
    points, normals, uvs = [], [], []
    for i, (h, r) in enumerate(profile):
        dh = profile[min(i + 1, len(profile) - 1)][0] - profile[max(i - 1, 0)][0]
        dr = profile[min(i + 1, len(profile) - 1)][1] - profile[max(i - 1, 0)][1]
        row, nrow, urow = [], [], []
        for j in range(sectors + 1):
            ang = math.tau * j / sectors
            out = a * math.cos(ang) + b * math.sin(ang)
            lift = wave * math.sin(ang * 4 + tone * 9) * r / widest
            row.append(centre + axis * (h + lift) + out * r)
            sign = 1.0 if dh >= 0 else -1.0
            nrow.append(unit(out * dh * sign - axis * dr * sign + axis * 1e-4))
            if planar:
                k = 0.495 * r / widest
                urow.append((0.5 + k * math.cos(ang), 0.5 + k * math.sin(ang)))
            else:
                urow.append((j / sectors, i / (len(profile) - 1)))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def sphere_dirs(count, turn=0.0):
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        r = math.sqrt(1 - z * z)
        a = i * 2.39996 + turn
        yield np.array([r * math.cos(a), r * math.sin(a), z])


# --- tiered lantern linden -----------------------------------------------------------------

#        centre height, half width, half height above, half height below
TIERS = [(2.22, 1.68, 0.82, 0.52), (4.12, 1.60, 0.82, 0.50), (6.20, 1.62, 1.14, 0.58)]


def on_tier(tier, d, scale=1.0):
    """A point of the tier's dome and its outward normal; flat below, rounded and wide above."""
    z, wide, high, low = tier
    ring = math.hypot(d[0], d[1])
    flat = min(1.0, ring ** 0.72) / max(ring, 1e-6)
    tall = high if d[2] >= 0 else low
    rise = math.copysign(abs(d[2]) ** 0.8, d[2])
    p = np.array([d[0] * flat * wide, d[1] * flat * wide, rise * tall]) * scale
    n = unit(np.array([p[0] / wide ** 2, p[1] / wide ** 2, p[2] / tall ** 2]))
    return p + UP * z, n


def linden(plant, _):
    rng = np.random.default_rng(220)
    level = plant.level
    h = plant.height
    trunk = np.array([(0, 0, -0.15), (0.0, 0, 0.3), (0.03, 0.01, 1.0), (0.0, 0.0, 1.9), (-0.02, 0.0, 2.9),
                      (0.01, -0.01, 4.0), (0.0, 0.0, 5.2), (0.0, 0.0, 6.3)])
    radii = np.array([0.24, 0.20, 0.17, 0.16, 0.135, 0.11, 0.085, 0.04])
    tube(plant.bark, {"p": trunk, "r": radii, "trunk": True}, (12, 8, 5)[level], 1 + level, h, None)
    for index, tier in enumerate(TIERS):
        z, wide, high, low = tier
        fork = np.array([0.0, 0.0, z - low - 0.38])
        limbs = (8, 6, 3)[level]
        for i in range(limbs):
            a = math.tau * i / limbs + index * 0.6
            end = around(a) * wide * 0.68 + UP * (z - 0.05)
            pts, r = reach_for(rng, fork, UP + around(a) * 0.55, end, 0.07, 0.018, 0.14, 6)
            tube(plant.bark, {"p": pts, "r": r}, (5, 3, 3)[level], 1 + level, h, None)
            if level == 0:
                side = unit(around(a + 1.3) + UP * 0.3)
                pts2, r2 = reach_for(rng, pts[3], side, pts[3] + side * 0.6, r[3] * 0.6, 0.01, 0.2, 3)
                tube(plant.bark, {"p": pts2, "r": r2}, 3, 1, h, None)
        # The dark heart of the tier.
        sectors, rows = ((20, 8), (12, 5), (9, 4))[level]
        shrink = (0.76, 0.78, 0.82)[level]
        profile = []
        for k in range(rows + 1):
            lat = -math.pi / 2 + math.pi * k / rows
            tall = high if lat >= 0 else low
            profile.append((math.sin(lat) * tall * shrink, max(0.01, math.cos(lat) ** 0.7 * wide * shrink)))
        lathe(plant, "lin_core", UP * z, UP, profile, sectors, 0.55, 0.52, 0.3)
        # Sprays over the dome.
        count, size = ((150, 0.60), (120, 0.70), (42, 0.98))[level]
        for d in sphere_dirs(count, index * 1.7):
            p, n = on_tier(tier, d, rng.uniform(0.80, 0.94))
            # The shoulder leans to the sky by steps: a belt of middle tones between the lit top and
            # the dark flank.
            normal = unit(n + rng.normal(0, 0.30, 3) + UP * 0.55 * math.exp(-(((d[2] - 0.05) / 0.38) ** 2)))
            openness = 0.56 + 0.34 * max(0.0, d[2]) + (0.08 if d[2] > -0.3 else -0.08)
            pale = d[2] < -0.2 and rng.random() < 0.6 or -0.2 <= d[2] < 0.25 and math.sin(d[0] * 91.0) > 0
            facing(plant, "lin_b" if pale else "lin_a", p, normal,
                   rng.uniform(0, math.tau), size * rng.uniform(0.85, 1.15), rng.random(), 0.45,
                   min(1.0, openness), bend=0.07 if level == 0 else 0.0, rows=2 if level == 0 else 1)
        # Single heart leaves that break the silhouette, tips hanging down and out.
        count = (305, 200, 0)[level]
        for d in (sphere_dirs(count, index) if count else []):
            p, n = on_tier(tier, d, rng.uniform(0.93, 1.02))
            normal = unit(n + rng.normal(0, 0.35, 3))
            down = unit(-UP + around(math.atan2(d[1], d[0])) * (0.8 if abs(d[2]) < 0.8 else 1.6))
            along = unit(down - normal * np.dot(down, normal))
            size = rng.uniform(0.17, 0.25) * (1.0, 1.35)[min(level, 1)]
            kind = ["heart", "heart", "heart_blue", "heart"][rng.integers(0, 4)]
            if rng.random() < (0.22 if d[2] < -0.1 else 0.03):
                kind = "heart_silver"
            lush.blade3d(plant, kind, p - along * size * 0.4, along, normal, size, size, rng.random(), 0.6,
                         0.72 + 0.28 * max(0.0, d[2]), steps=2 if level == 0 else 1, sag=0.16 if level == 0 else 0.0)
        # Leaves of the skirt: they hang over the rim and the belly, where the walker looks up. They
        # draw from their own generator, so the wood of the next tier stays where it was.
        hang = np.random.default_rng(1220 + index)
        for i in range((250, 100, 0)[level]):
            a = i * 2.39996 + index
            low_ = hang.uniform(-0.75, 0.42)
            ring = math.sqrt(1 - low_ * low_)
            p, n = on_tier(tier, np.array([math.cos(a) * ring, math.sin(a) * ring, low_]), hang.uniform(0.90, 1.0))
            normal = unit(around(a) + UP * hang.uniform(0.15, 1.15) + hang.normal(0, 0.18, 3))
            along = unit(-UP + around(a) * hang.uniform(0.2, 0.9))
            size = hang.uniform(0.16, 0.23) * (1.0, 1.45)[min(level, 1)]
            kind = "heart_silver" if i % 4 == 1 and -0.45 < low_ < 0.30 else "heart_blue" if i % 3 == 0 else "heart"
            lush.blade3d(plant, kind, p - along * size * 0.3, along, normal, size, size,
                         hang.random(), 0.6, hang.uniform(0.74, 0.98), steps=2 if level == 0 else 1,
                         sag=0.16 if level == 0 else 0.0)
        # Lantern bells on threads under the rim and the belly.
        count = (38, 24, 13)[level]
        brng = np.random.default_rng(900 + index)
        for i in range(38):
            a = i * 2.39996
            far = wide * (0.95 if i % 3 else 0.62) * brng.uniform(0.9, 1.04)
            under = z - low * math.sqrt(max(0.0, 1 - (far / (wide * 1.1)) ** 2)) * 0.9
            thread = brng.uniform(0.04, 0.30)
            tone = brng.random()
            if i >= count:
                continue
            top = around(a) * far + UP * (under - thread)
            size = (1.0, 1.15, 1.6)[level] * brng.uniform(0.85, 1.15)
            tall, r = 0.19 * size, 0.072 * size
            if level == 0:
                plant.stalk("stem_brown", [top + UP * (thread + 0.12), top], [0.006, 0.005], 3, tone, share=0.6)
                lathe(plant, "bell", top - UP * tall, UP,
                      [(0.0, r * 1.12), (tall * 0.22, r * 0.86), (tall * 0.55, r * 0.92), (tall * 0.84, r * 0.70),
                       (tall, r * 0.16)], 7, tone, 1.0, 0.55, wave=r * 0.14)
                for k in range(2):
                    card(plant, "bell", top - UP * tall * 0.8, -UP, around(a + k * 1.57), tall * 0.55, 0.014,
                         around(a + k * 1.57 + 1.57), tone, 0.7, 1.0)
            else:
                if level == 1:
                    card(plant, "stem_brown", top, UP, around(a + 1.57), thread + 0.12, 0.012, around(a), tone, 0.5, 0.6)
                    lathe(plant, "bell", top - UP * tall, UP, [(0.0, r * 1.1), (tall * 0.55, r * 0.95),
                                                             (tall, r * 0.15)], 5, tone, 1.0, 0.55)
                else:
                    lathe(plant, "bell", top - UP * tall, UP, [(0.0, r * 1.1), (tall, r * 0.2)], 4, tone, 1.0, 0.55)
    # The new leaves stay inside the old outline.
    lush.clamp(plant.leaves, *LINDEN_BOX)


LINDEN_BOX = ((-1.94, -1.94, 1.0), (1.88, 1.87, 7.50))


# --- night iris ----------------------------------------------------------------------------

def iris(plant, _):
    rng = np.random.default_rng(221)
    level = plant.level
    count, steps = ((44, 6), (24, 3), (9, 2))[level]
    for i in range(44):
        a = i * 2.39996
        way = around(a + rng.uniform(-0.4, 0.4))
        base = around(a) * 0.20 * math.sqrt((i + 0.5) / 44)
        length = rng.uniform(0.45, 0.80)
        lean, droop = rng.uniform(0.10, 0.52), rng.uniform(0.0, 0.35)
        tone = rng.random()
        if i >= count:
            continue
        path = [base + way * length * (lean * t + droop * 0.5 * t ** 3) + UP * length * (t - droop * 0.45 * t ** 3)
                for t in np.linspace(0, 1, steps + 1)]
        wide = 0.055 * (1.0, 1.25, 2.2)[level]
        plant.strip("iris_blade", path, [wide] * (steps + 1), np.cross(UP, way) + way * rng.uniform(-0.3, 0.3), tone,
                    share=0.7, fold=0.010 if level == 0 else 0.0, normal=unit(way + UP))
    for k, (a, far, high, bud) in enumerate([(1.6, 0.03, 1.20, False), (3.5, 0.17, 0.86, False),
                                             (0.3, 0.16, 1.00, True), (5.4, 0.13, 0.90, True)]):
        way = around(a)
        top = way * far + UP * high
        path = [way * 0.03 + (top - way * 0.03) * t + way * 0.02 * math.sin(math.pi * t) for t in np.linspace(0, 1, 4)]
        plant.stalk("stem_dark", path, [0.012, 0.011, 0.010, 0.009], (5, 3, 3)[level], 0.5, share=0.7)
        if bud:
            tall = 0.17
            lathe(plant, "iris_up", top, UP + way * 0.1,
                  [(0.0, 0.010), (tall * 0.3, 0.030), (tall * 0.62, 0.024), (tall, 0.002)], (7, 5, 4)[level], 0.5,
                  0.85, 0.7)
            continue
        turn = a * 2.1 + 0.5
        seg = (5, 3, 1)[level]
        for j in range(3):
            out = around(turn + j * 2.094)
            plant.petal("iris_fall", top, out, UP, 0.15, 0.135, 0.75, -1.65, 0.3 + 0.2 * j, segments=seg)
            inner = around(turn + j * 2.094 + 1.047)
            plant.petal("iris_up", top + UP * 0.012, inner, UP, 0.085, 0.11, 2.5, -1.25, 0.6, segments=seg)
        if level == 0:
            for j in range(3):
                out = around(turn + j * 2.094)
                plant.petal("iris_up", top + UP * 0.02, out, UP, 0.06, 0.045, 1.3, -0.6, 0.8, segments=2)


# --- wall ivy ------------------------------------------------------------------------------

IVY_COURSES = (0.22, 0.84, 1.44, 2.04, 2.66)
# Shoots that trail from a course: x, course, length, half width, drift. The longest touch the
# course below, most end over bare stone.
IVY_TRAILS = [(-1.02, 4, 0.34, 0.055, 0.05), (-0.63, 4, 0.60, 0.060, -0.09), (-0.05, 4, 0.24, 0.070, 0.04),
              (0.41, 4, 0.44, 0.050, 0.10), (0.88, 4, 0.26, 0.065, -0.05), (-0.82, 3, 0.24, 0.070, 0.06),
              (-0.28, 3, 0.46, 0.055, 0.10), (0.17, 3, 0.62, 0.060, -0.07), (0.72, 3, 0.30, 0.060, 0.07),
              (1.02, 3, 0.52, 0.050, -0.06), (-1.00, 2, 0.58, 0.060, 0.08), (-0.44, 2, 0.28, 0.065, -0.05),
              (0.36, 2, 0.38, 0.055, 0.08), (0.80, 2, 0.22, 0.070, 0.04), (-0.70, 1, 0.30, 0.065, 0.05),
              (-0.08, 1, 0.50, 0.055, -0.08), (0.55, 1, 0.34, 0.060, 0.07), (0.98, 1, 0.46, 0.050, -0.05)]


def ivy_course(k, x):
    """Height of a trained course: it sags and climbs between its ties, each in its own way."""
    return IVY_COURSES[k] + 0.060 * math.sin(x * 2.1 + k * 2.3) + 0.032 * math.sin(x * 5.7 + k * 1.3)


def ivy_cover(p):
    """How thick the ivy stands at (x, z) on the 2.9 x 2.9 m wall, as on the plate: five courses,
    round, swelling and thinning, ragged below; the two old stems at the ends; the trails."""
    x, z = p
    thick = 0.0
    for k in range(5):
        away = z - ivy_course(k, x)
        swell = 1 + 0.32 * math.sin(x * 3.7 + k * 1.9) + 0.16 * math.sin(x * 9.1 + k * 4.0)
        ragged = 1 + 0.55 * math.sin(x * 12.7 + k * 2.7) * math.sin(x * 4.9 + k)
        wide = 0.088 * swell if away > 0 else 0.108 * swell * ragged
        thick = max(thick, math.exp(-((away / wide) ** 2)))
    for x0, wide, wave in ((-1.33, 0.13, 0.0), (1.33, 0.10, 1.7)):
        across = x - x0 - 0.05 * math.sin(z * 2.7 + wave)
        thick = max(thick, math.exp(-((across / (wide * (1 + 0.35 * math.sin(z * 6.3 + wave)))) ** 2)))
    for x0, k, long, wide, drift in IVY_TRAILS:
        down = (ivy_course(k, x0) - z) / long
        if 0 < down < 1.0:
            across = x - x0 - drift * math.sin(down * 2.6)
            thick = max(thick, 0.95 * math.exp(-((across / (wide * (1.2 - 0.65 * down))) ** 2)))
    return thick


def ivy(plant, _):
    rng = np.random.default_rng(2220)
    level = plant.level
    front = np.array([0.0, -1.0, 0.0])
    if level < 2:
        many = (12, 5)[level]
        for k in range(5):
            path = [np.array([x, -0.02, ivy_course(k, x) - 0.02]) for x in np.linspace(-1.34, 1.32, many)]
            plant.stalk("stem_brown", path, [0.013] * many, 3, 0.5, share=0.05)
        for x0, wave in ((-1.33, 0.0), (1.33, 1.7)):
            path = [np.array([x0 + 0.05 * math.sin(z * 2.7 + wave), -0.025, z]) for z in np.linspace(0, 2.75, (9, 4)[level])]
            plant.stalk("stem_brown", path, np.linspace(0.035, 0.012, len(path)), 3, 0.5, share=0.05)
        # Thin bare stems that wander over the stone from one course to the next.
        for i, (x0, k, lean) in enumerate([(-0.92, 0, 0.26), (-0.18, 0, -0.20), (0.74, 0, 0.18), (-0.56, 1, 0.30),
                                           (0.30, 1, -0.24), (1.04, 1, -0.16), (-0.98, 2, 0.22), (0.02, 2, 0.28),
                                           (0.92, 2, -0.30), (-0.30, 3, -0.26), (0.58, 3, 0.24)]):
            low, high = ivy_course(k, x0), ivy_course(k + 1, x0 + lean)
            path = [np.array([x0 + lean * t + 0.05 * math.sin(t * 7 + i), -0.014, low + (high - low) * t])
                    for t in np.linspace(0, 1, (6, 3)[level])]
            plant.stalk("stem_brown", path, np.linspace(0.009, 0.005, len(path)), 3, 0.7, share=0.05)

    def anywhere(r):
        return r.uniform(-1.52, 1.52), r.uniform(0.03, 2.98)

    def relief(p):
        """Thickness and the way the mass faces: lit above, cool under its belly."""
        e, here = 0.05, ivy_cover(p)
        slope = np.array([ivy_cover((p[0] + e, p[1])) - ivy_cover((p[0] - e, p[1])),
                          ivy_cover((p[0], p[1] + e)) - ivy_cover((p[0], p[1] - e))]) / (2 * e)
        return here, unit(front - np.array([slope[0], 0, slope[1]]) * 0.055 + UP * 0.12)

    def lay(piece, p, normal, spin, size, tone, openness, steps=1):
        """A card hung from its top edge, tips down like the tiles of a roof."""
        along = unit(-UP + np.array([math.sin(spin), 0, 0]))
        along = unit(along - normal * np.dot(along, normal))
        if piece == "ivy_spray":
            card(plant, piece, p + along * size * 0.5, -along, np.cross(normal, -along), size, size, normal, tone, 0.18,
                 openness)
        else:
            lush.blade3d(plant, piece, p - along * size * 0.45, along, normal, size, size, tone, 0.3, openness, steps,
                         0.16 if steps == 2 else 0.0)

    # The body: painted sprays, hung evenly.
    count, size = ((330, 0.25), (250, 0.29), (0, 0.0))[level]
    places = [(x, z, size) for x, z in lush.scatter(rng, count, anywhere, lambda p: max(0.0, ivy_cover(p) - 0.20) ** 0.6,
                                                    (9, 30, 60)[level])]
    if level == 2:
        # So few cards are laid along the courses, or the courses break up.
        for k in range(5):
            for i in range(10):
                x = -1.24 + 2.48 * i / 9 + 0.06 * math.sin(i * 5.1 + k)
                places.append((x, ivy_course(k, x) - 0.045 - 0.025 * math.sin(i * 2.7 + k * 1.9), IVY_FAR))
        places += [(x0, 0.30 + 0.60 * i, IVY_FAR * 0.95) for x0 in (-1.33, 1.33) for i in range(5)]
        places += [(x0 + drift * 0.6, ivy_course(k, x0) - long * 0.62, IVY_FAR * 0.75)
                   for x0, k, long, _, drift in IVY_TRAILS if long > 0.43]
    for x, z, size in places:
        here, normal = relief((x, z))
        if level == 2:
            # One card spans the whole roundness of a course: it faces as the course does on average.
            here, normal = max(here, 0.85), unit(front + UP * 0.30)
        p = np.array([x, -0.03 - 0.10 * here - rng.uniform(0, 0.03), z])
        lay("ivy_spray", p, unit(normal + np.array([rng.normal(0, 0.18), 0, rng.normal(0, 0.12)])), rng.uniform(-0.6, 0.6),
            size * (rng.uniform(0.8, 1.15) if level < 2 else rng.uniform(0.92, 1.06)) * (0.75 + 0.25 * here), rng.random(),
            0.40 + 0.42 * here)
    # Leaves one by one over it; those of the edges stand on the bare stone.
    count = (850, 190, 0)[level]
    for i, (x, z) in enumerate(lush.scatter(rng, count, anywhere, lambda p: max(0.0, ivy_cover(p) - 0.12) ** 0.7)):
        here, normal = relief((x, z))
        size = rng.uniform(0.095, 0.160) * (1.0, 1.45)[min(level, 1)] * (0.62 + 0.38 * here)
        p = np.array([x, -0.045 - 0.155 * here - rng.uniform(0, 0.03), z])
        lay("ivy_leaf" if rng.random() < 0.65 else "ivy_leaf_b", p,
            unit(normal + UP * rng.uniform(0, 0.45) + np.array([rng.normal(0, 0.32), 0, 0])), rng.uniform(-0.75, 0.75), size,
            rng.random(), 0.62 + 0.38 * here, steps=2 if level == 0 and i % 3 == 0 else 1)
    # Young tips that feel their way over the stone, leaves smaller and smaller.
    for i in range(9 if level == 0 else 0):
        at = np.array([-1.05 + 0.27 * i, -0.022, ivy_course(i % 5, -1.05 + 0.27 * i)])
        way = (1 if i % 2 else -1) * rng.uniform(0.10, 0.24)
        path = [at + np.array([way * t + 0.03 * math.sin(t * 9), 0, 0.36 * t]) for t in np.linspace(0, 1, 4)]
        plant.stalk("stem_brown", path, np.linspace(0.007, 0.003, 4), 3, 0.5, share=0.1)
        for j in range(5):
            t = 0.35 + 0.65 * j / 4
            p = at + np.array([way * t + (0.03 if j % 2 else -0.03), -0.015, 0.36 * t])
            lay("ivy_leaf", p, unit(front + UP * 0.3), rng.uniform(-1.2, 1.2), 0.095 * (1.25 - 0.6 * t), rng.random(), 0.95)
    lush.clamp(plant.leaves, IVY_BOX[0], IVY_BOX[1])


# --- star jasmine --------------------------------------------------------------------------

JAS_DROP = 0.95
JAS_LEAVES = (13, 8, 3)


def jasmine(plant, _):
    """Built JAS_DROP above ground (so the wind reads the heights), then lowered."""
    rng = np.random.default_rng(223)
    level = plant.level
    base = UP * JAS_DROP
    front = np.array([0.0, -1.0, 0.0])
    count, size = ((95, 0.29), (48, 0.375), (16, 0.68))[level]
    for i in range(count):
        x = -0.56 + 1.12 * ((i * 0.618034) % 1.0)
        y = rng.uniform(-0.20, 0.12)
        z = rng.uniform(0.02, 0.28) * (1 - 0.3 * abs(x))
        normal = unit(UP * rng.uniform(0.3, 1.0) + front * rng.uniform(0.2, 1.0) + around(rng.uniform(0, 6.3)) * 0.4)
        facing(plant, "jas_spray", base + np.array([x, y, z]), normal, rng.uniform(0, math.tau),
               size * rng.uniform(0.8, 1.15), rng.random(), 0.4, rng.uniform(0.7, 0.95),
               bend=0.035 if level == 0 else 0.0, rows=2 if level == 0 else 1)
    trails = [(-0.74, 0.90), (-0.52, 0.38), (-0.24, 0.24), (0.06, 0.32), (0.34, 0.55), (0.55, 0.30), (0.70, 0.68),
              (-0.66, 0.55), (0.78, 0.40)]
    for k, (x, drop) in enumerate(trails):
        steps = (8, 5, 3)[level]
        sway = rng.uniform(-0.12, 0.12)
        path = [base + np.array([x * 0.78 * (1 + 0.1 * t) + sway * math.sin(t * 4), -0.06 - 0.24 * math.sin(t * 2.2),
                                 0.14 * (1 - t) ** 2 + 0.05 * math.sin(math.pi * t) - drop * t ** 1.4])
                for t in np.linspace(0, 1, steps + 1)]
        if level < 2:
            plant.stalk("stem_green", path, np.linspace(0.008, 0.003, steps + 1), 3, 0.5, share=0.8)
        else:
            # One leafy ribbon joins the far clumps of a trail.
            plant.strip("jas_leaf", path, [0.11, 0.10, 0.08, 0.03], np.array([1.0, 0, 0]), 0.4, share=0.8,
                        normal=front)
        for j in range(JAS_LEAVES[level]):
            t = (j + rng.uniform(0.1, 0.8)) / JAS_LEAVES[level]
            seg = min(steps - 1, int(t * steps))
            at = path[seg] + (path[seg + 1] - path[seg]) * (t * steps - seg)
            normal = unit(front + UP * 0.5 + around(rng.uniform(0, 6.3)) * 0.5)
            if level == 2:
                facing(plant, "jas_spray", at, normal, rng.uniform(0, 6.3), 0.2, rng.random(), 0.8, 0.9)
                continue
            taper = 1.15 - 0.55 * t
            for side in (-1, 1) if level == 0 else (1 if j % 2 else -1,):
                along = unit(np.array([side * 1.0, rng.uniform(-0.6, 0.1), rng.uniform(-1.0, 0.1)]))
                length = rng.uniform(0.088, 0.125) * (1.0, 1.7)[level] * taper
                lush.blade3d(plant, "jas_leaf", at, along, unit(normal + UP * 0.3), length, length * 0.95, rng.random(), 0.8,
                             rng.uniform(0.75, 1.0), steps=2 if level == 0 else 1, sag=0.2 if level == 0 else 0.0)
            if j % 2 == 1:
                # Stars in twos and threes, off the stem and at their own heights.
                for q in range(1 + (j // 2) % 2 if level == 0 else 1):
                    off = np.array([rng.uniform(-0.05, 0.05), -rng.uniform(0.025, 0.06), rng.uniform(-0.03, 0.03)])
                    facing(plant, "jas_star", at + off, front + UP * rng.uniform(0.0, 0.7) + around(rng.uniform(0, 6.3)) * 0.4,
                           rng.uniform(0, 6.3), rng.uniform(0.065, 0.085) * (1.0, 1.5)[level], rng.random(), 0.8, 1.0)
    # Glossy leaves that break the outline of the mound and close its foot over the sill.
    for i in range((78, 34, 0)[level]):
        x = -0.62 + 1.24 * ((i * 0.618034 + 0.3) % 1.0)
        low = i % 3 == 0
        p = base + np.array([x, rng.uniform(-0.26, -0.10) if low else rng.uniform(-0.22, 0.12),
                             rng.uniform(-0.04, 0.08) if low else rng.uniform(0.14, 0.30) * (1 - 0.3 * abs(x))])
        along = unit(np.array([x * 1.2 + rng.normal(0, 0.5), rng.uniform(-1.0, 0.1), -0.5 if low else rng.uniform(0.1, 1.0)]))
        length = rng.uniform(0.10, 0.145) * (1.0, 1.25)[level]
        lush.blade3d(plant, "jas_leaf", p, along, front * 0.7 + UP + along * 0.1, length, length * 0.9, rng.random(), 0.45,
                     rng.uniform(0.6, 0.95), steps=2 if level == 0 else 1, sag=0.2 if level == 0 else 0.0)
    # Stars that stand out of the mound, as single blooms.
    for i in range((110, 34, 0)[level]):
        x = -0.6 + 1.2 * ((i * 0.381966 + 0.1) % 1.0)
        p = base + np.array([x, rng.uniform(-0.30, 0.02), rng.uniform(0.06, 0.36) * (1 - 0.3 * abs(x))])
        normal = unit(front * rng.uniform(0.3, 1.0) + UP * rng.uniform(0.3, 1.0) + around(rng.uniform(0, 6.3)) * 0.4)
        facing(plant, "jas_star", p, normal, rng.uniform(0, math.tau), rng.uniform(0.055, 0.08) * (1.0, 1.4)[min(level, 1)],
               0.5, 0.5, 1.0)
    plant.leaves.v = [v - base for v in plant.leaves.v]
    lush.clamp(plant.leaves, JAS_BOX[0], JAS_BOX[1])


# --- red geranium --------------------------------------------------------------------------

def geranium(plant, _):
    rng = np.random.default_rng(224)
    level = plant.level
    count = (58, 28, 12)[level]
    for i in range(58):
        a = i * 2.39996
        spread = math.sqrt((i + 0.5) / 58)
        at = around(a) * 0.23 * spread + UP * (0.27 * (1 - spread ** 2) + 0.06 + rng.uniform(-0.02, 0.04))
        size = rng.uniform(0.050, 0.075) * (1.0, 1.3, 1.85)[level]
        axis = unit(UP + around(a) * spread * 0.9 + around(rng.uniform(0, 6.3)) * 0.25)
        tone = rng.random()
        if i >= count:
            continue
        plant.disc("ger_leaf", at, axis, a, size, size * 0.2, 1, (10, 8, 5)[level], tone, wave=0.06)
        if level == 0 and i % 3 == 0:
            plant.stalk("stem_green", [around(a) * 0.02, at * 0.55 + UP * 0.02, at], [0.006, 0.005, 0.004], 3, 0.5)
    heads = [(0.0, 0.02, 0.55), (1.2, 0.17, 0.49), (3.3, 0.18, 0.46), (5.1, 0.21, 0.40), (2.3, 0.22, 0.37),
             (4.3, 0.12, 0.52), (0.6, 0.26, 0.33)]
    for k, (a, far, high) in enumerate(heads):
        top = around(a) * far + UP * high
        plant.stalk("stem_green", [around(a) * far * 0.3 + UP * 0.05, around(a) * far * 0.75 + UP * high * 0.6, top],
                    [0.007, 0.006, 0.005], 3, 0.5)
        r = 0.072 - 0.002 * k
        tone = 0.35 + 0.09 * k
        for j, d in enumerate(sphere_dirs((15, 7, 0)[level] * 2, k) if level < 2 else []):
            if d[2] < -0.15:
                continue
            n = unit(d + UP * 0.45)
            facing(plant, "ger_head", top + d * r * 0.72, n, j * 1.3, r * (0.95, 1.3)[level], tone, 0.55,
                   0.8 + 0.2 * max(0.0, d[2]))
        if level == 2:
            for n in (UP, around(a) + UP * 0.3, around(a + 1.57) + UP * 0.3):
                facing(plant, "ger_head", top, n, k, r * 2.1, tone, 0.55, 0.95)
    for k in range(3 if level == 0 else 0):
        a = k * 2.2 + 0.9
        top = around(a) * 0.14 + UP * 0.53
        plant.stalk("stem_green", [around(a) * 0.05 + UP * 0.1, top], [0.005, 0.004], 3, 0.5)
        for j in range(5):
            plant.petal("ger_petal", top, around(j * 1.26), UP, 0.022, 0.014, 2.2, -0.9, 0.6, segments=1)


# --- clipped cypress -----------------------------------------------------------------------

CYP = [(0.55, 0.14), (0.72, 0.32), (1.2, 0.41), (1.9, 0.40), (2.6, 0.33), (3.2, 0.22), (3.7, 0.10), (4.05, 0.01)]


def cyp_radius(z):
    return float(np.interp(z, [p[0] for p in CYP], [p[1] for p in CYP]))


def cypress(plant, _):
    rng = np.random.default_rng(225)
    level = plant.level
    tube(plant.bark, {"p": np.array([(0, 0, -0.1), (0, 0, 0.2), (0.0, 0, 0.5), (0, 0, 0.9)]),
                      "r": np.array([0.13, 0.095, 0.085, 0.07])}, (9, 6, 4)[level], 1, plant.height, None)
    sectors = (12, 9, 6)[level]
    zs = (np.linspace(0.62, 3.95, 9), np.linspace(0.62, 3.95, 6), np.linspace(0.62, 3.95, 5))[level]
    shrink = (0.74, 0.78, 0.82)[level]
    lathe(plant, "cyp_core", np.zeros(3), UP, [(float(z), max(0.01, cyp_radius(z) * shrink)) for z in zs], sectors,
          0.4, 0.45, 0.25)
    # Flames: tufts that climb the cone, each with its own lit crest and dark flanks.
    flames, sprays, length = ((58, 12, 0.42), (40, 11, 0.50), (26, 4, 0.86))[level]
    for i in range(flames):
        t = (i + 0.5) / flames
        z0 = 0.50 + 3.15 * t ** 0.92
        a0 = i * 2.39996
        tall = rng.uniform(0.62, 0.90) * (1.0 - 0.35 * t)
        tint, lean = rng.random(), rng.uniform(-0.12, 0.12)
        half = 2.15 / math.sqrt(flames) * (1.25, 1.2, 1.3)[level]
        for j in range(sprays):
            s = (j + 0.5) / sprays
            across = (j * 0.618034 + 0.31 * i) % 1.0 * 2 - 1
            width = half * (1 - 0.72 * s)
            z = z0 + tall * s * 0.62
            a = a0 + across * width * min(1.6, 0.36 / max(0.12, cyp_radius(z))) + lean * s
            crest = (1 - across * across) * (0.35 + 0.65 * s)
            out = around(a)
            size = length * rng.uniform(0.85, 1.15) * (1.0 - 0.25 * t)
            root = out * cyp_radius(z) * (0.70 + 0.16 * crest) + UP * z
            tip = around(a - across * 0.10) * cyp_radius(z + size * 0.6) * (0.97 + 0.20 * crest) + UP * (z + size)
            along = unit(tip - root)
            side = unit(np.cross(UP, out) + out * across * 0.55)
            normal = unit(around(a + across * 0.5) + UP * (0.15 + 0.55 * s))
            card(plant, "cyp", root, along, side, size, size * 0.52, normal, 0.7 * tint + 0.3 * rng.random(), 0.4,
                 0.36 + 0.64 * crest, bend=0.03 if level == 0 else 0.0, rows=2 if level == 0 else 1)
    for k in range((5, 3, 2)[level]):
        a = k * math.pi / (5, 3, 2)[level]
        card(plant, "cyp", UP * 3.64, UP, around(a), 0.64, 0.26, around(a + 1.57), 0.6, 0.6, 1.0)
    for mesh in (plant.bark, plant.leaves):
        mesh.v = [v * np.array([0.85, 0.85, 0.8]) for v in mesh.v]
    lush.clamp(plant.leaves, CYP_BOX[0], CYP_BOX[1])


# --- snapdragons of the cracks -------------------------------------------------------------

def tuft(plant, rng, centre, count, length, wide):
    for i in range(count):
        a = i * 2.39996
        lean = unit(UP * rng.uniform(0.35, 1.1) + around(a))
        ln = length * rng.uniform(0.7, 1.25)
        root = centre + around(a) * rng.uniform(0.0, 0.07)
        card(plant, "weed", root, lean, np.cross(UP, around(a)), ln, ln * wide, unit(UP + around(a) * 0.3),
             rng.random(), 0.5, rng.uniform(0.65, 0.95), bend=0.015 if plant.level == 0 else 0.0,
             rows=2 if plant.level == 0 else 1)


def bloom(plant, at, a, size, tone):
    normal = unit(UP + around(a) * 0.5)
    facing(plant, "daisy", at, normal, a, size, tone, 0.6, 1.0)


def snapdragons(plant, _):
    rng = np.random.default_rng(226)
    level = plant.level
    spikes = [(0.0, 0.02, 0.88, "purple"), (1.4, 0.19, 0.74, "gold"), (2.9, 0.22, 0.62, "white"),
              (4.3, 0.17, 0.78, "purple"), (5.5, 0.27, 0.52, "gold"), (0.8, 0.30, 0.46, "white"),
              (2.1, 0.11, 0.69, "white"), (3.6, 0.31, 0.40, "purple"), (4.9, 0.08, 0.58, "gold")]
    for k, (a, far, high, colour) in enumerate(spikes):
        foot = around(a) * far * 0.8
        along = unit(UP + around(a) * 0.16)
        tone = rng.random()
        cards = (3, 2, 1)[level]
        for c in range(cards):
            turn = c * math.pi / cards + a
            card(plant, f"spike_{colour}", foot, along, around(turn), high, high * 0.24 * (1.0, 1.0, 1.3)[level],
                 unit(around(turn + 1.57) + UP * 0.7), tone, 0.7, 0.95, rows=(3, 2, 1)[level])
        # Florets in the round on the near-ground level.
        for j in range((34, 9, 0)[level]):
            many = (34, 9)[level]
            t = 0.34 + 0.57 * j / many
            ang = j * 2.39996 + k
            at = foot + along * high * t
            piece = {"purple": "spike_purple", "gold": "spike_gold", "white": "spike_white"}[colour]
            x, y, w, h = LAYOUT[piece][0]
            r = 0.038 * (1 - 0.6 * j / many) * (1.0, 1.4)[level]
            n = unit(around(ang) + UP * 0.5)
            a_, b_ = side_axes(n)
            centre = at + around(ang) * r
            pts = [[centre + a_ * r * (u - 0.5) * 1.3 + b_ * r * (v - 0.5) * 1.3 for u in (0, 1)] for v in (0, 1)]
            # One floret of the painted spike.
            plant.grid(piece, pts, [[n, n], [n, n]], [[(0.3, t), (0.7, t)], [(0.3, t + 0.09), (0.7, t + 0.09)]],
                       tone, 0.7, 1.0)
    tuft(plant, rng, np.zeros(3), (75, 36, 12)[level], 0.26 * (1.0, 1.15, 1.4)[level], 0.55)
    for i in range((9, 5, 2)[level]):
        a = i * 2.39996 + 0.4
        at = around(a) * rng.uniform(0.25, 0.44) + UP * rng.uniform(0.09, 0.20)
        if level == 0:
            plant.stalk("stem_green", [at * np.array([0.7, 0.7, 0.0]), at], [0.004, 0.003], 3, 0.5)
        bloom(plant, at, a, rng.uniform(0.07, 0.095) * (1.0, 1.1, 1.4)[level], rng.random())


def daisies(plant, _):
    rng = np.random.default_rng(227)
    level = plant.level
    for centre, n in [(np.zeros(3), 1.0), (np.array([0.24, 0.12, 0.0]), 0.6), (np.array([-0.17, -0.19, 0.0]), 0.55)]:
        tuft(plant, rng, centre, int((60, 24, 7)[level] * n), 0.13 * n ** 0.3 * (1.0, 1.15, 1.4)[level], 0.62)
        for i in range(max(1, int((22, 10, 4)[level] * n))):
            a = i * 2.39996
            at = centre + around(a) * 0.12 * n * math.sqrt((i + 0.4) / 22) + UP * rng.uniform(0.09, 0.22) * n ** 0.4
            if level == 0:
                plant.stalk("stem_green", [centre + around(a) * 0.02, at], [0.0035, 0.0028], 3, 0.5)
            bloom(plant, at, a, rng.uniform(0.055, 0.075) * (1.0, 1.15, 1.6)[level], rng.random())


# --- drain mushrooms -----------------------------------------------------------------------

def mushrooms(plant, _):
    rng = np.random.default_rng(228)
    level = plant.level
    #          foot x, y, height, cap radius, lean x, y
    for k, (x, y, high, r, lx, ly) in enumerate([
            (0.02, 0.05, 0.46, 0.165, 0.02, 0.03), (-0.10, 0.0, 0.30, 0.135, -0.12, -0.02),
            (0.11, -0.03, 0.25, 0.10, 0.09, -0.05), (0.01, -0.10, 0.17, 0.085, 0.0, -0.06),
            (-0.16, -0.10, 0.10, 0.052, -0.06, -0.04), (0.18, -0.12, 0.08, 0.045, 0.05, -0.03),
            (0.08, -0.17, 0.06, 0.035, 0.02, -0.03)]):
        if level == 2 and k > 3:
            break
        foot = np.array([x, y, 0.0])
        top = foot + np.array([lx, ly, high])
        path = [foot - UP * 0.02, foot + np.array([lx * 0.2, ly * 0.2, high * 0.45]), top - UP * r * 0.15]
        plant.stalk("shroom_stem", path, [r * 0.24, r * 0.17, r * 0.14], (7, 5, 3)[level], rng.random(), share=0.0)
        axis = unit(UP + np.array([lx, ly, 0]) * 1.6)
        sectors = (16, 9, 6)[level]
        tone = rng.uniform(0.3, 0.8)
        dome = [(-0.20 * r, r), (0.08 * r, r * 0.88), (0.34 * r, r * 0.58), (0.48 * r, r * 0.28), (0.52 * r, 0.004)]
        under = [(-0.20 * r, r), (-0.04 * r, r * 0.55), (0.02 * r, r * 0.12)]
        if level == 2:
            dome = [dome[0], dome[2], dome[4]]
            under = [under[0], under[2]]
        lathe(plant, "cap", top, axis, dome, sectors, tone, 0.95, 0.0, wave=r * 0.06, planar=True)
        lathe(plant, "gills", top, axis, under, sectors, tone, 0.6, 0.0, wave=r * 0.06, planar=True)


# --- white water lily ----------------------------------------------------------------------

def waterlily(plant, _):
    rng = np.random.default_rng(229)
    level = plant.level
    pads = [(0.0, 0.0, 0.34), (-0.52, 0.10, 0.19), (0.30, -0.45, 0.15), (0.55, 0.28, 0.13), (-0.28, -0.42, 0.11),
            (-0.35, 0.48, 0.14), (0.18, 0.55, 0.09), (0.68, -0.16, 0.08), (-0.66, -0.26, 0.09), (-0.05, -0.68, 0.07),
            (0.48, 0.58, 0.06), (-0.72, 0.40, 0.07)]
    for i, (x, y, r) in enumerate(pads):
        if level == 2 and i > 6:
            break
        plant.disc("lily_pad", np.array([x, y, 0.006 + 0.0012 * i]), UP, rng.uniform(0, 6.3), r, 0.004, 1,
                   (18, 11, 7)[level], rng.random(), share=0.0)
    heart_ = np.array([0.05, -0.03, 0.035])
    rings = [(13, 0.225, 0.080, 0.28, 0.20), (12, 0.190, 0.072, 0.75, 0.15), (10, 0.145, 0.062, 1.5, 0.0),
             (7, 0.100, 0.046, 2.6, -0.4)]
    for k, (n, length, width, rise, curl) in enumerate(rings):
        if level == 2 and k % 2:
            continue
        n = n if level < 2 else 7
        for j in range(n):
            out = around(math.tau * j / n + k * 0.31)
            plant.petal("lily_petal", heart_ + UP * 0.006 * k, out, UP, length, width * (1.0, 1.05, 1.4)[level], rise,
                        curl, 0.45 + 0.05 * k, segments=(3, 2, 1)[level], share=0.0)
    for j in range((14, 7, 0)[level]):
        out = around(j * 2.39996)
        card(plant, "bell", heart_ + out * 0.012, unit(UP + out * 0.35),
             np.cross(UP, out), 0.055, 0.012, out, 0.6, 0.0, 1.0)


PLANTS = {
    "linden_lantern_a": (linden, 7.4),
    "iris_night_a": (iris, 1.3),
    "ivy_wall_a": (ivy, 3.4),
    "jasmine_a": (jasmine, JAS_DROP + 0.4),
    "geranium_a": (geranium, 0.62),
    "cypress_a": (cypress, 3.8),
    "snapdragon_a": (snapdragons, 0.9),
    "daisy_a": (daisies, 0.3),
    "mushroom_a": (mushrooms, 0.5),
    "waterlily_a": (waterlily, 0.25),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    paint.build(LAYOUT).save(OUT / "textures/tree_scrivenhold_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
