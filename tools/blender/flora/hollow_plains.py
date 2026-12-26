"""Flora of the Hollow Plains from plate 212: banner poplar, blossom almond, mullein, wild carrot,
plains sunflower, cornflower, globe thistle, wheat on cracked earth, tumbleweed and orange lichen
on a flat stone. Atlas and three levels of detail each.

The wind of the plains blows towards +X: the poplar streams that way.

Usage: python tools/blender/flora/hollow_plains.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_openland as lush  # noqa: E402
from atlas import INK, blade, edge_of, lerp, rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import export  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"
X = np.array([1.0, 0.0, 0.0])
Y = np.array([0.0, 1.0, 0.0])
CREAM = (255, 244, 196)
SHADE = (40, 44, 56)


# --- painters ------------------------------------------------------------------------------
# Units of a piece run from 0 to 1, y up. Round things are painted on square pieces.

def blob(piece, x, y, rx, ry, turn, colour, edge=None, wobble=0.0, rng=None, width=2.0, n=22):
    """A wobbly ellipse; radii in units of the piece width."""
    aspect = piece.w / piece.h
    pts = []
    for i in range(n):
        a = math.tau * i / n
        k = 1.0 + (rng.uniform(-wobble, wobble) if rng is not None else 0.0)
        u, v = math.cos(a) * rx * k, math.sin(a) * ry * k
        pts.append((x + u * math.cos(turn) - v * math.sin(turn), y + (u * math.sin(turn) + v * math.cos(turn)) * aspect))
    piece.shape(pts, colour, edge, width)


def coin_spray(piece, rng, colours, twig):
    """A streaming spray of the poplar's round leaves, the twig root at the bottom."""
    aspect = piece.w / piece.h
    spine = [(0.5 + 0.07 * math.sin(t * 4.2), 0.01 + 0.9 * t) for t in np.linspace(0, 1, 16)]
    piece.line(spine, twig, 4.0)
    for k in range(78):
        t = rng.random() ** 0.9
        x0, y0 = spine[min(15, int(t * 15))]
        reach = 0.40 * (1 - 0.6 * t) * (0.45 + 0.55 * min(1.0, t * 4))
        x = x0 + rng.uniform(-reach, reach)
        y = y0 + rng.uniform(-0.02, 0.07)
        r = rng.uniform(0.052, 0.095) * (1.1 - 0.45 * t)
        x, y = min(1 - r - 0.02, max(r + 0.02, x)), min(1 - r * aspect - 0.01, max(r * aspect, y))
        colour = colours[rng.integers(0, len(colours))]
        if k % 3 == 0:
            piece.line([(x0, y0), (x, y)], twig, 1.6)
        blob(piece, x, y, r, r * rng.uniform(0.78, 1.0), rng.uniform(0, 3.1), colour, edge_of(colour), width=1.3, n=12)
        blob(piece, x - r * 0.25, y + r * 0.3 * aspect, r * 0.52, r * 0.42, 0.6, lerp(colour, CREAM, 0.38), n=9)
        piece.line([(x, y - r * 0.7 * aspect), (x + r * 0.1, y + r * 0.4 * aspect)], lerp(colour, INK, 0.3), 1.1)


def almond_blossom(piece, rng):
    white, pink, deep = rgb("#FBF1EC"), rgb("#EFC3C6"), rgb("#C45C78")
    for k in range(5):
        a = math.tau * k / 5 + 0.35
        pts = [(0.5, 0.5)]
        for i in range(17):
            u = i / 16 - 0.5
            r = 0.47 * (1 - 0.55 * (2 * u) ** 4) - 0.035 * math.exp(-((u / 0.07) ** 2))
            d = a + u * math.tau / 5 * 1.22
            pts.append((0.5 + math.cos(d) * r, 0.5 + math.sin(d) * r))
        piece.shape(pts, white, rgb("#9A7468"), 2.4)
        piece.shape([(0.5, 0.5), (0.5 + math.cos(a - 0.3) * 0.22, 0.5 + math.sin(a - 0.3) * 0.22),
                     (0.5 + math.cos(a) * 0.30, 0.5 + math.sin(a) * 0.30),
                     (0.5 + math.cos(a + 0.3) * 0.22, 0.5 + math.sin(a + 0.3) * 0.22)], pink)
        piece.line([(0.5, 0.5), (0.5 + math.cos(a) * 0.36, 0.5 + math.sin(a) * 0.36)], lerp(pink, deep, 0.35), 1.6)
    piece.disc(0.5, 0.5, 0.085, deep)
    for k in range(13):
        a, r = math.tau * k / 13 + rng.uniform(-0.15, 0.15), rng.uniform(0.15, 0.25)
        end = (0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r)
        piece.line([(0.5, 0.5), end], deep, 1.6)
        piece.disc(*end, 0.020, rgb("#E2A53A"), rgb("#7A4A24"))


def almond_sprig(piece, rng):
    """A twig with narrow grey-green leaves, buds and two or three flowers."""
    aspect = piece.w / piece.h
    twig = rgb("#77604E")
    spine = [(0.5 + 0.05 * math.sin(t * 6), 0.01 + 0.82 * t) for t in np.linspace(0, 1, 12)]
    piece.line(spine, twig, 5.0)
    greens = [rgb("#7E8C5C"), rgb("#94A174"), rgb("#A9B296"), rgb("#6D7C4C")]
    for k in range(30):
        t = (k + rng.uniform(0, 0.7)) / 30
        x, y = spine[min(11, int(t * 11))]
        side = 1 if k % 2 else -1
        angle = math.pi / 2 - side * rng.uniform(0.35, 1.25) * (1 - 0.35 * t)
        colour = greens[rng.integers(0, 4)]
        blade(piece, (x, y), angle, rng.uniform(0.30, 0.43) * (1 - 0.2 * t), 0.23, colour,
              curl=rng.uniform(-0.1, 0.1), veins=k % 2 == 0, width=1.6)
    for k in range(10):
        x, y = spine[2 + k]
        x += rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.065, 0.11)
        if k % 3 == 2:
            blob(piece, x, y, r * 0.45, r * 0.65, rng.uniform(-0.6, 0.6), rgb("#E7A9B4"), rgb("#8C4A50"))
            continue
        for j in range(5):
            a = math.tau * j / 5 + k
            blob(piece, x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6 * aspect, r * 0.55, r * 0.48, a,
                 rgb("#FAEDEA"), rgb("#A88078"), width=1.3, n=12)
        piece.disc(x, y, r * 0.3, rgb("#C8647C"))


def felt_leaf(piece, rng, colour):
    """The broad woolly leaf of the mullein, pale midrib and net of veins."""
    pts_l, pts_r, mid = [], [], []
    for i in range(29):
        t = i / 28
        half = 0.45 * math.sin(math.pi * t ** 0.92) ** 0.7 * (1 + 0.035 * math.sin(t * 38)) + (0.05 if t < 0.1 else 0)
        half *= 1 - 0.99 * max(0.0, (t - 0.9) / 0.1)
        y = 0.015 + 0.97 * t
        mid.append((0.5, y))
        pts_l.append((0.5 - half, y))
        pts_r.append((0.5 + half, y))
    piece.shape(pts_l + mid[::-1], lerp(colour, CREAM, 0.14))
    piece.shape(pts_r + mid[::-1], lerp(colour, SHADE, 0.13))
    rib = rgb("#CDD0AC")
    for k in range(7):
        t = 0.10 + 0.11 * k
        i = int(t * 28)
        for side in (pts_l, pts_r):
            end = side[min(28, i + 5)]
            end = (0.5 + (end[0] - 0.5) * 0.86, end[1])
            bend = (0.5 + (end[0] - 0.5) * 0.5, mid[i][1] + (end[1] - mid[i][1]) * 0.35)
            piece.line([mid[i], bend, end], rib, 2.8)
            piece.line([bend, (end[0], bend[1] + 0.01)], lerp(rib, colour, 0.5), 1.4)
    piece.line(mid[:26], rib, 8.0)
    for _ in range(500):
        t, u = rng.random(), rng.uniform(-0.85, 0.85)
        half = 0.45 * math.sin(math.pi * t ** 0.92) ** 0.7
        x, y = 0.5 + u * half, 0.015 + 0.97 * t
        piece.line([(x, y), (x + 0.008, y + 0.006)], lerp(colour, (240, 242, 220), rng.uniform(0.2, 0.6)), 1.4)
    edge = pts_l + pts_r[::-1]
    piece.line(edge + edge[:1], edge_of(colour), 3.2)


def five_flower(piece, rng, colour, heart):
    for k in range(5):
        a = math.tau * k / 5 + math.pi / 2
        size = 0.25 if k else 0.22
        blob(piece, 0.5 + math.cos(a) * 0.22, 0.5 + math.sin(a) * 0.22, size, size * 0.92, a, colour,
             edge_of(colour), 0.04, rng, 3.0)
        blob(piece, 0.5 + math.cos(a) * 0.29, 0.5 + math.sin(a) * 0.29, 0.10, 0.08, a, lerp(colour, CREAM, 0.45))
    piece.disc(0.5, 0.5, 0.16, heart, edge_of(heart))
    for k in range(5):
        a = math.tau * k / 5
        piece.disc(0.5 + math.cos(a) * 0.09, 0.5 + math.sin(a) * 0.09, 0.035, rgb("#F7B62A"), rgb("#8A5418"))


def scales(piece, rng, base, tip, rows=8, cols=6):
    """Overlapping pointed scales (flower buds, involucres, the mullein spike)."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], lerp(base, INK, 0.2))
    for i in range(rows, -1, -1):
        y = i / rows - 0.06
        for j in range(-1, cols + 1):
            x = (j + 0.5 * (i % 2) + rng.uniform(-0.08, 0.08)) / cols
            colour = lerp(base, tip, rng.uniform(0, 0.8))
            h = 1.55 / rows
            pts = [(x - 0.55 / cols, y), (x, y - h * 0.2), (x + 0.55 / cols, y), (x + 0.3 / cols, y + h * 0.6),
                   (x, y + h), (x - 0.3 / cols, y + h * 0.6)]
            piece.shape(pts, colour, edge_of(colour), 2.0)
            piece.line([(x, y), (x, y + h * 0.7)], lerp(colour, CREAM, 0.35), 1.4)


def umbellet(piece, rng):
    """One small head of the wild carrot: fine rays and dozens of tiny white florets."""
    stalk = rgb("#8C9A62")
    spots = [(0.5, 0.5)]
    for ring, n, r in ((1, 6, 0.15), (2, 11, 0.29), (3, 16, 0.41)):
        for k in range(n):
            a = math.tau * k / n + ring * 0.4 + rng.uniform(-0.1, 0.1)
            d = r * rng.uniform(0.9, 1.06)
            spots.append((0.5 + math.cos(a) * d, 0.5 + math.sin(a) * d))
    for s in spots[::2]:
        piece.line([(0.5, 0.5), s], stalk, 2.2)
    for x, y in spots:
        white = lerp(rgb("#FAF7E8"), rgb("#E4E2C4"), rng.random())
        turn = rng.uniform(0, 1.3)
        for j in range(5):
            a = math.tau * j / 5 + turn
            blob(piece, x + math.cos(a) * 0.033, y + math.sin(a) * 0.033, 0.030, 0.025, a, white,
                 rgb("#8E8C68"), width=0.9, n=9)
        piece.disc(x, y, 0.016, rgb("#C9C27A"))


def feather_leaf(piece, rng, colour):
    """The finely cut, ferny leaf of the carrot."""
    aspect = piece.w / piece.h
    stalk = lerp(colour, (210, 214, 150), 0.3)
    piece.line([(0.5, 0.0), (0.5, 0.9)], stalk, 6.0)
    for k in range(6):
        y = 0.10 + 0.135 * k
        reach = 0.46 * (1 - 0.1 * k) * (0.75 if k == 0 else 1.0)
        for side in (-1, 1):
            angle = math.pi / 2 - side * (1.0 - 0.06 * k)
            end = (0.5 + math.cos(angle) * reach, y + math.sin(angle) * reach * aspect)
            piece.line([(0.5, y), end], stalk, 3.0)
            for m in range(5):
                t = 0.22 + 0.19 * m
                at = (0.5 + (end[0] - 0.5) * t, y + (end[1] - y) * t)
                for s2 in (-1, 1):
                    blade(piece, at, angle + s2 * 0.8, reach * 0.34 * (1 - 0.45 * t), 0.34, colour,
                          veins=False, width=1.1, steps=8)
            blade(piece, end, angle, 0.09, 0.34, colour, veins=False, width=1.1, steps=8)
    for s in (-0.55, 0.0, 0.55):
        blade(piece, (0.5, 0.86), math.pi / 2 + s, 0.17, 0.32, colour, veins=False, width=1.1, steps=8)


def sun_disc(piece, rng):
    """The seed head: a rust ring, a sunk dark centre, spirals of florets."""
    outer, ring, heart = rgb("#7E3414"), rgb("#C2601C"), rgb("#8A3A16")
    piece.disc(0.5, 0.5, 0.495, outer)
    piece.disc(0.5, 0.5, 0.40, ring)
    piece.disc(0.47, 0.54, 0.29, lerp(ring, rgb("#E58A24"), 0.6))
    piece.disc(0.5, 0.5, 0.19, heart)
    piece.disc(0.51, 0.49, 0.13, lerp(heart, INK, 0.35))
    for i in range(330):
        r = 0.485 * math.sqrt((i + 0.5) / 330)
        a = i * 2.39996
        x, y = 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r
        tone = rgb("#F2A32C") if 0.2 < r < 0.38 else rgb("#C4621E")
        piece.disc(x, y, 0.008 + 0.008 * r, lerp(tone, outer, rng.uniform(0, 0.5)), lerp(outer, INK, 0.3))


def ragged_ray(piece, rng, colour):
    """A cornflower floret: a thin tube that opens into a toothed trumpet."""
    pts = [(0.46, 0.01), (0.54, 0.01), (0.60, 0.40), (0.80, 0.62), (0.97, 0.90), (0.80, 0.82), (0.72, 0.99),
           (0.58, 0.82), (0.47, 0.98), (0.38, 0.80), (0.22, 0.96), (0.20, 0.78), (0.03, 0.86), (0.22, 0.60),
           (0.40, 0.40)]
    piece.shape(pts, colour, edge_of(colour), 3.0)
    piece.shape([(0.46, 0.02), (0.54, 0.02), (0.62, 0.55), (0.5, 0.42), (0.38, 0.55)], lerp(colour, rgb("#3A2A70"), 0.5))
    for x in (0.2, 0.47, 0.72):
        piece.line([(0.5, 0.2), (0.5 + (x - 0.5) * 0.4, 0.55), (x, 0.84)], lerp(colour, CREAM, 0.3), 2.0)


def cornflower_head(piece, rng):
    """The whole head seen from above, for the far level."""
    for ring, (n, reach, colour) in enumerate([(12, 0.48, rgb("#5560B4")), (8, 0.30, rgb("#4A4CA0")),
                                               (6, 0.17, rgb("#62328A"))]):
        for k in range(n):
            a = math.tau * k / n + ring * 0.3 + rng.uniform(-0.1, 0.1)
            pts = [(0.5, 0.5)]
            for da, r in ((-0.30, 0.78), (-0.20, 1.0), (-0.06, 0.82), (0.05, 0.98), (0.14, 0.82), (0.26, 0.97), (0.30, 0.74)):
                pts.append((0.5 + math.cos(a + da * 7 / n) * reach * r, 0.5 + math.sin(a + da * 7 / n) * reach * r))
            piece.shape(pts, colour, edge_of(colour), 1.6)


def narrow_leaf(piece, colour):
    blade(piece, (0.5, 0.01), math.pi / 2, 7.85, 0.11, colour, peak=0.45, width=2.4, steps=36, veins=False)
    piece.line([(0.5, 0.02), (0.5, 0.9)], lerp(colour, CREAM, 0.4), 2.6)


def thistle_ball(piece, rng):
    """Skin of the globe thistle, wrapped on the ball: packed starry florets."""
    deep, mid, light = rgb("#4E3282"), rgb("#7C54AC"), rgb("#B08AD4")
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], mid)
    for i in range(13):
        for j in range(17):
            x = (j + 0.5 * (i % 2) + rng.uniform(-0.2, 0.2)) / 16
            y = (i + rng.uniform(-0.2, 0.2)) / 12
            piece.disc(x, y, 0.036, deep)
            for k in range(5):
                a = math.tau * k / 5 + rng.uniform(-0.3, 0.3)
                piece.line([(x, y), (x + math.cos(a) * 0.036, y + math.sin(a) * 0.036)],
                           lerp(mid, light, rng.random()), 3.0)
            piece.disc(x, y, 0.009, light)


def spike_floret(piece, colour):
    """A floret that stands out of the ball: a narrow tube with a tiny star."""
    piece.shape([(0.28, 0.0), (0.72, 0.0), (0.60, 0.62), (0.95, 0.80), (0.64, 0.78), (0.5, 0.99), (0.36, 0.78),
                 (0.05, 0.80), (0.40, 0.62)], colour, edge_of(colour), 2.0)
    piece.line([(0.5, 0.05), (0.5, 0.82)], lerp(colour, CREAM, 0.4), 4.0)


def spiny_leaf(piece, colour):
    """A deeply cut silver leaf with a spine on every point."""
    half = [(0.06, 0.02), (0.14, 0.10), (0.46, 0.12), (0.22, 0.20), (0.11, 0.27), (0.30, 0.33), (0.49, 0.44),
            (0.22, 0.43), (0.10, 0.50), (0.26, 0.58), (0.42, 0.70), (0.18, 0.67), (0.08, 0.73), (0.18, 0.80),
            (0.28, 0.89), (0.09, 0.86), (0.0, 0.995)]
    right = [(0.5 + x, y) for x, y in half]
    left = [(0.5 - x, y) for x, y in half][::-1]
    piece.shape(right + [(0.5, 0.99), (0.5, 0.02)], lerp(colour, SHADE, 0.14))
    piece.shape([(0.5, 0.02), (0.5, 0.99)] + left, lerp(colour, CREAM, 0.14))
    piece.line(right + left + right[:1], edge_of(colour), 3.0)
    rib = rgb("#D6DECB")
    piece.line([(0.5, 0.01), (0.5, 0.92)], rib, 5.0)
    for x, y in [(0.46, 0.12), (0.49, 0.44), (0.42, 0.70), (0.28, 0.89)]:
        for s in (-1, 1):
            piece.line([(0.5, y - 0.09), (0.5 + s * x * 0.92, y - 0.005)], rib, 2.2)
            piece.line([(0.5 + s * x * 0.93, y - 0.002), (0.5 + s * x, y + 0.004)], rgb("#E8DFAE"), 3.0)


def wheat_grain(piece, colour):
    pts = [(0.5, 0.0), (0.78, 0.16), (0.93, 0.42), (0.84, 0.70), (0.62, 0.90), (0.5, 1.0), (0.36, 0.88),
           (0.14, 0.68), (0.08, 0.40), (0.24, 0.14)]
    piece.shape(pts, colour, edge_of(colour), 4.0)
    piece.shape([(0.5, 0.08), (0.74, 0.3), (0.76, 0.6), (0.52, 0.9)], lerp(colour, rgb("#9A6220"), 0.35))
    piece.shape([(0.42, 0.2), (0.26, 0.42), (0.30, 0.66), (0.44, 0.76)], lerp(colour, CREAM, 0.5))
    piece.line([(0.5, 0.06), (0.54, 0.5), (0.5, 0.94)], edge_of(colour), 3.0)


def awns(piece, rng, colour):
    for k in range(7):
        x = 0.5 + (k - 3) * 0.02
        end = (0.5 + (k - 3) * 0.145 + rng.uniform(-0.03, 0.03), rng.uniform(0.75, 0.99))
        piece.line([(x, 0.0), ((x + end[0]) / 2 - (k - 3) * 0.015, end[1] * 0.55), end], colour, 3.0)


def soil(piece, rng):
    """Dry earth with a web of cracks."""
    base = rgb("#8C6644")
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for _ in range(260):
        blob(piece, rng.random(), rng.random(), rng.uniform(0.01, 0.05), rng.uniform(0.008, 0.03), rng.uniform(0, 3),
             lerp(base, CREAM if rng.random() < 0.5 else SHADE, rng.uniform(0.08, 0.28)), rng=rng, wobble=0.3, n=8)
    for _ in range(11):
        p = np.array([rng.random(), rng.random()])
        way = rng.uniform(0, math.tau)
        pts = [tuple(p)]
        for _ in range(6):
            way += rng.uniform(-0.8, 0.8)
            p = p + 0.08 * np.array([math.cos(way), math.sin(way)])
            pts.append(tuple(p))
        piece.line(pts, lerp(base, INK, 0.75), 3.6)
        piece.line([(x + 0.008, y - 0.008) for x, y in pts], lerp(base, CREAM, 0.25), 1.8)


def twig_tangle(piece, rng):
    """A see-through knot of fine dry twigs."""
    tones = [rgb("#B8905E"), rgb("#D2B07E"), rgb("#96724C"), rgb("#C69C66")]
    for _ in range(46):
        a, r = rng.uniform(0, math.tau), 0.40 * math.sqrt(rng.random())
        p = np.array([0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r])
        way = a + math.pi / 2 + rng.uniform(-0.8, 0.8)
        pts = [tuple(p)]
        for _ in range(5):
            way += rng.uniform(-0.6, 0.6)
            p = p + 0.058 * np.array([math.cos(way), math.sin(way)])
            p = 0.5 + (p - 0.5) * min(1.0, 0.47 / max(1e-6, float(np.linalg.norm(p - 0.5))))
            pts.append(tuple(p))
        colour = tones[rng.integers(0, 4)]
        piece.line(pts, colour, rng.uniform(2.0, 4.0))
        side = way + rng.choice([-1.0, 1.0])
        mid = pts[3]
        piece.line([mid, (mid[0] + 0.06 * math.cos(side), mid[1] + 0.06 * math.sin(side))], colour, 1.8)


def stone(piece, rng):
    base = rgb("#98928A")
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for _ in range(300):
        blob(piece, rng.random(), rng.random(), rng.uniform(0.008, 0.06), rng.uniform(0.006, 0.025), rng.uniform(-0.4, 0.4),
             lerp(base, (230, 222, 200) if rng.random() < 0.5 else (66, 62, 70), rng.uniform(0.08, 0.3)),
             rng=rng, wobble=0.3, n=8)
    for y in (0.22, 0.55, 0.81):
        pts = [(x, y + rng.uniform(-0.04, 0.04)) for x in np.linspace(0, 1, 9)]
        piece.line(pts, lerp(base, INK, 0.5), 2.6)
    for _ in range(14):
        blob(piece, rng.random(), rng.random(), 0.02, 0.017, 0, rgb("#C9772C"), rng=rng, wobble=0.5, n=9)


def lichen_patch(piece, rng):
    """An orange crust seen from above, with a frilled rim and little cups."""
    base = rgb("#C8531A")
    for _ in range(150):
        a, r = rng.uniform(0, math.tau), 0.37 * rng.random() ** 0.6
        r *= 1 + 0.2 * math.sin(a * 3 + 1) + 0.1 * math.sin(a * 7)
        colour = lerp(base, rgb("#F59A26"), rng.random())
        blob(piece, 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r, rng.uniform(0.03, 0.065), rng.uniform(0.025, 0.05),
             a, colour, edge_of(colour), 0.3, rng, 1.6, 11)
    for _ in range(46):
        a, r = rng.uniform(0, math.tau), 0.3 * math.sqrt(rng.random())
        x, y = 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r
        piece.disc(x, y, 0.022, rgb("#F7AE38"), rgb("#8A3410"))
        piece.disc(x, y, 0.010, rgb("#A8400F"))


def lichen_skin(piece, rng):
    base = rgb("#D4601A")
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for _ in range(230):
        x, y, r = rng.random(), rng.random(), rng.uniform(0.02, 0.055)
        piece.disc(x, y, r, lerp(base, rgb("#F8A42C") if rng.random() < 0.6 else rgb("#8E2E0C"), rng.uniform(0.2, 0.8)),
                   rgb("#8A3410"))


def stem(colour, notches=0):
    return lambda p, r: paint.stem(p, rgb(colour), r, notches=notches)


LAYOUT = {
    "gold_a": ((0, 0, 384, 640), lambda p, r: coin_spray(
        p, r, [rgb("#E2AE38"), rgb("#EFC452"), rgb("#D2982C"), rgb("#F2CF6A")], rgb("#8A6A42"))),
    "gold_b": ((384, 0, 384, 640), lambda p, r: coin_spray(
        p, r, [rgb("#C99230"), rgb("#E0AE3C"), rgb("#B7862A"), rgb("#EBC258")], rgb("#8A6A42"))),
    "silver": ((768, 0, 384, 640), lambda p, r: coin_spray(
        p, r, [rgb("#B7BBAA"), rgb("#CDCFBE"), rgb("#9EA496"), rgb("#B9B4A6")], rgb("#7E7264"))),
    "almond": ((1152, 0, 384, 512), almond_sprig),
    "blossom": ((1536, 0, 256, 256), almond_blossom),
    "mull_flower": ((1792, 0, 256, 256), lambda p, r: five_flower(p, r, rgb("#F4C62C"), rgb("#D9821C"))),
    "umbellet": ((1536, 256, 384, 384), umbellet),
    "wine": ((1920, 256, 128, 128), lambda p, r: scales(p, r, rgb("#7A1C40"), rgb("#C03C68"), 5, 5)),
    "grain": ((1920, 384, 128, 192), lambda p, r: wheat_grain(p, rgb("#DFAE50"))),
    "mull_leaf": ((0, 640, 384, 768), lambda p, r: felt_leaf(p, r, rgb("#8F9C74"))),
    "carrot_leaf": ((384, 640, 512, 768), lambda p, r: feather_leaf(p, r, rgb("#698A45"))),
    "spiny": ((896, 640, 384, 768), lambda p, r: spiny_leaf(p, rgb("#8CA491"))),
    "sun_leaf": ((1280, 640, 384, 512), lambda p, r: felt_leaf(p, r, rgb("#78893A"))),
    "sun_disc": ((1664, 640, 384, 384), sun_disc),
    "sun_ray": ((1664, 1024, 128, 384), lambda p, r: paint.petal(p, rgb("#F3C23E"), rgb("#D2881C"), notch=0.03, veins=4)),
    "sun_ray_b": ((1792, 1024, 128, 384), lambda p, r: paint.petal(p, rgb("#DFA52C"), rgb("#B56E18"), veins=3)),
    "bud_scale": ((1920, 1024, 128, 256), lambda p, r: scales(p, r, rgb("#5F6E42"), rgb("#8A6A50"), 8, 5)),
    "spike": ((1536, 1664, 128, 256), lambda p, r: spike_floret(p, rgb("#8E64BC"))),
    "cf_ray": ((1280, 1152, 192, 256), lambda p, r: ragged_ray(p, r, rgb("#5560B4"))),
    "cf_core": ((1472, 1152, 128, 256), lambda p, r: ragged_ray(p, r, rgb("#62328A"))),
    "cf_head": ((1152, 512, 128, 128), cornflower_head),
    "cf_leaf": ((1600, 1152, 64, 512), lambda p, r: narrow_leaf(p, rgb("#7E9070"))),
    "awns": ((0, 1408, 192, 640), lambda p, r: awns(p, r, rgb("#C9973E"))),
    "straw_blade": ((192, 1408, 96, 640), lambda p, r: paint.blade(
        p, (0.5, 0.005), math.pi / 2, 6.55, 0.135, rgb("#CFA94C"), veins=True, peak=0.3, width=2.4, steps=36)),
    "straw_green": ((288, 1408, 96, 640), lambda p, r: paint.blade(
        p, (0.5, 0.005), math.pi / 2, 6.55, 0.135, rgb("#A29A48"), veins=True, peak=0.3, width=2.4, steps=36)),
    "mull_bud": ((384, 1408, 256, 512), lambda p, r: scales(p, r, rgb("#8E9462"), rgb("#C9BC5A"), 13, 7)),
    "soil": ((640, 1408, 384, 384), soil),
    "tangle": ((1024, 1408, 512, 512), twig_tangle),
    "lichen": ((1664, 1408, 384, 384), lichen_patch),
    "lichen_skin": ((1664, 1792, 256, 256), lichen_skin),
    "stone": ((640, 1792, 384, 256), stone),
    "thistle_skin": ((1920, 1792, 128, 256), thistle_ball),
    "stem_green": ((1024, 1920, 128, 128), stem("#7C8A46")),
    "stem_olive": ((1152, 1920, 128, 128), stem("#8E9468")),
    "stem_silver": ((1280, 1920, 128, 128), stem("#A9B8AC")),
    "stem_straw": ((1408, 1920, 128, 128), stem("#C9A458", 2)),
    "stem_twig": ((1536, 1920, 128, 128), stem("#B08A5C")),
}


def repaint(name, new, hue=True):
    """A finer picture in the same rectangle, with the mean colour of the one it replaces."""
    LAYOUT[name] = (LAYOUT[name][0], lush.like(LAYOUT[name][1], new, hue))


for _name, _colours, _shade in (
        ("gold_a", ["#E2AE38", "#EFC452", "#D2982C", "#F2CF6A"], "#8A5434"),
        ("gold_b", ["#C99230", "#E0AE3C", "#B7862A", "#EBC258"], "#744432"),
        ("silver", ["#B7BBAA", "#CDCFBE", "#9EA496", "#B9B4A6"], "#5E5A70")):
    repaint(_name, lambda p, r, c=_colours, s=_shade: lush.coin_spray(p, r, [rgb(x) for x in c], rgb("#8A6A42"), rgb(s)))
repaint("almond", lush.almond_sprig, hue=False)
# The thorn tree lives in what was free of the atlas: added last, so nothing else changes its seed.
THORN_GREENS = [rgb("#4F6A42"), rgb("#5E7848"), rgb("#415C40"), rgb("#768A50")]
LAYOUT["thorn_a"] = ((1280, 512, 256, 128), lambda p, r: lush.thorn_spray(p, r, THORN_GREENS, rgb("#1F3230"), rgb("#6A4E3A")))
LAYOUT["thorn_b"] = ((384, 1920, 256, 128), lambda p, r: lush.thorn_spray(p, r, THORN_GREENS, rgb("#22352C"), rgb("#6A4E3A")))
LAYOUT["thorn_twig"] = ((1536, 1408, 64, 256), lambda p, r: lush.thorn_twig(p, r, rgb("#7A5A42")))


# --- geometry ------------------------------------------------------------------------------

def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def limb(plant, points, radii, sides, trunk=False):
    tube(plant.bark, {"p": np.asarray(points), "r": np.asarray(radii), "trunk": trunk}, sides, 1 + plant.level,
         plant.height, None)


def card(plant, piece, centre, axis, turn, size, tone, share=0.6, openness=0.95, tall=None):
    """A flat square (or `size` x `tall`) facing `axis`."""
    axis = unit(axis)
    a, b = side_axes(axis)
    a, b = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    tall = tall or size
    rows = [[centre + a * size * (u - 0.5) + b * tall * (v - 0.5) for u in (0, 1)] for v in (0, 1)]
    n = unit(axis * 0.7 + UP * 0.4)
    plant.grid(piece, rows, [[n, n], [n, n]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], tone, share, openness)


def cup(plant, piece, centre, axis, turn, radius, depth, sectors, tone, share=0.6):
    """A shallow cone with a painted flower on it: one fan of `sectors` triangles."""
    axis = unit(axis)
    a, b = side_axes(axis)
    a, b = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    verts, norms, uvs = [centre], [axis], [plant.uv(piece, 0.5, 0.5)]
    for j in range(sectors):
        ang = math.tau * j / sectors
        flat = a * math.cos(ang) + b * math.sin(ang)
        # The polygon is drawn a little wide so it does not clip the painted rim.
        reach = min(1.0 / math.cos(math.pi / sectors), 1.2)
        verts.append(centre + flat * radius * reach + axis * depth)
        norms.append(unit(axis - flat * 0.3))
        uvs.append(plant.uv(piece, 0.5 + 0.5 * math.cos(ang) * min(1.0, reach), 0.5 + 0.5 * math.sin(ang) * min(1.0, reach)))
    cols = [(plant.sway(centre[2], share), 0.95, tone, 1.0)] * len(verts)
    faces = [(0, 1 + j, 1 + (j + 1) % sectors) for j in range(sectors)]
    plant.leaves.add(verts, norms, uvs, cols, faces)


def revolve(plant, piece, centre, axis, profile, sectors, tone, share=0.5, lumpy=0.0, rng=None, planar=False,
            squash=(1.0, 1.0), openness=0.9):
    """A solid of revolution: `profile` is a list of (radius, height) along `axis`. A wrapped
    texture, or `planar` for a painted disc seen along the axis."""
    axis = unit(axis)
    a, b = side_axes(axis)
    widest = max(r for r, _ in profile) or 1.0
    points, normals, uvs = [], [], []
    for i, (r, h) in enumerate(profile):
        r0, h0 = profile[max(0, i - 1)]
        r1, h1 = profile[min(len(profile) - 1, i + 1)]
        slope = unit(np.array([h1 - h0, -(r1 - r0), 0.0]))
        jitter = [1 + (rng.uniform(-lumpy, lumpy) if rng is not None else 0.0) for _ in range(sectors)]
        jitter.append(jitter[0])
        row, nrow, urow = [], [], []
        for j in range(sectors + 1):
            ang = math.tau * j / sectors
            out = a * math.cos(ang) * squash[0] + b * math.sin(ang) * squash[1]
            row.append(centre + out * r * jitter[j] + axis * h)
            nrow.append(unit(out * slope[0] + axis * slope[1] + axis * 1e-3))
            if planar:
                urow.append((0.5 + 0.49 * r / widest * math.cos(ang), 0.5 + 0.49 * r / widest * math.sin(ang)))
            else:
                urow.append((j / sectors, i / (len(profile) - 1)))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def ball(plant, piece, centre, radius, rings, sectors, tone, axis=UP, tall=1.0, share=0.5, lumpy=0.0, rng=None):
    profile = [(radius * math.cos(a), radius * tall * math.sin(a))
               for a in np.linspace(-math.pi / 2, math.pi / 2, rings + 1)]
    revolve(plant, piece, centre, axis, profile, sectors, tone, share, lumpy, rng)


def stalk(plant, piece, path, r0, r1, sides, tone, share=0.5):
    plant.stalk(piece, path, np.linspace(r0, r1, len(path)), sides, tone, share)


def bend(start, end, bow, steps):
    """A path from `start` to `end`, bowed by the vector `bow` in its middle."""
    return [start + (end - start) * t + bow * math.sin(math.pi * t) for t in np.linspace(0, 1, steps + 1)]


def leaf(plant, piece, root, way, length, width, rise, droop, steps, tone, fold=0.0, share=0.6, twist=0.0):
    """A leaf from `root` towards `way` (horizontal), climbing by `rise` and drooping."""
    path = [root + way * length * t + UP * length * (rise * t - droop * t * t) for t in np.linspace(0, 1, steps + 1)]
    side = np.cross(UP, way) + UP * twist
    plant.strip(piece, path, [width] * (steps + 1), side, tone, share, fold=fold, normal=unit(UP + way * 0.2))


# --- banner poplar -------------------------------------------------------------------------

def curve(p0, p1, p2, t):
    return p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t


def poplar(plant, _):
    rng = np.random.default_rng(212)
    level = plant.level
    # A trunk that leans into the wind low down and then is carried away by it.
    spine = [(-0.55, 0, -0.2), (-0.48, 0, 0.35), (-0.30, 0.02, 1.1), (-0.14, 0.03, 2.0), (-0.12, 0.0, 2.9),
             (-0.05, -0.03, 3.8), (0.15, -0.02, 4.7), (0.45, 0.0, 5.6), (0.90, 0.03, 6.5), (1.45, 0.03, 7.3),
             (2.10, 0.0, 7.95), (2.85, -0.02, 8.4)]
    trunk = np.array(spine, float)
    radii = np.array([0.48, 0.36, 0.295, 0.265, 0.245, 0.22, 0.185, 0.145, 0.108, 0.076, 0.048, 0.02])
    limb(plant, trunk, radii, (14, 8, 5)[level], trunk=True)
    if level < 2:
        for i in range(6):
            way = around(math.tau * i / 6 + 0.3)
            foot = np.array([-0.52, 0, 0])
            limb(plant, [foot + UP * 0.40 + way * 0.12, foot + UP * 0.12 + way * 0.38, foot + way * 0.62 - UP * 0.05,
                         foot + way * 0.82 - UP * 0.2], [0.17, 0.11, 0.06, 0.02], (7, 4)[level])

    def on_trunk(z):
        return np.array([np.interp(z, trunk[:, 2], trunk[:, i]) for i in range(3)])

    # Banners: (height on trunk, end x, end y, end z, spread, silver, sprays).
    banners = [
        (7.3, 7.6, 0.1, 9.05, 0.55, False, 105),
        (8.0, 5.4, -0.4, 9.45, 0.42, False, 52),
        (6.6, 6.9, -0.5, 8.05, 0.60, False, 100),
        (6.2, 6.2, 0.9, 7.55, 0.55, False, 70),
        (5.5, 5.6, -0.2, 6.55, 0.58, False, 92),
        (4.6, 4.7, 0.5, 5.55, 0.50, False, 70),
        (3.7, 2.9, -0.5, 4.35, 0.34, False, 34),
        (7.8, 5.8, 0.7, 8.75, 0.45, True, 46),
        (6.4, 6.0, -1.0, 7.0, 0.50, True, 52),
        (5.3, 4.9, 1.0, 5.85, 0.45, True, 44),
        (4.3, 4.4, -0.3, 4.55, 0.38, True, 36),
        (3.2, 2.7, 0.3, 3.45, 0.30, True, 26),
        (6.8, -1.1, -0.3, 8.0, 0.42, True, 34),
        (5.4, -1.45, 0.3, 6.2, 0.36, True, 28),
        (4.2, -1.3, -0.1, 4.8, 0.28, True, 16),
        (7.7, 4.0, 0.9, 9.5, 0.42, False, 40),
    ]
    keep, grow, steps = ((1.0, 1.0, 3), (0.74, 1.14, 2), (0.24, 1.9, 1))[level]
    for index, (z, ex, ey, ez, spread, silver, count) in enumerate(banners):
        start = on_trunk(z)
        end = np.array([ex, ey, ez])
        mid = start + (end - start) * 0.38 + UP * (0.75 if ex > 0 else 0.3) + Y * ey * 0.25
        if level < 2 or index % 2 == 0:
            bough = [curve(start, mid, end, t) + rng.normal(0, 0.04, 3) * (t > 0) for t in np.linspace(0, 0.82, 8)]
            limb(plant, bough, np.linspace(min(0.085, 0.02 + 0.012 * z), 0.008, 8), (7, 4, 3)[level])
        for k in range(4):
            t = 0.2 + 0.18 * k
            base = curve(start, mid, end, t)
            tip = curve(start, mid, end, min(1.0, t + 0.2)) + rng.normal(0, spread * 0.7, 3)
            twig = bend(base, tip, rng.normal(0, 0.1, 3), 3)
            if level == 0:
                limb(plant, twig, np.linspace(0.022, 0.005, 4), 3)
        count = int(count * 1.4)
        for i in range(count):
            t = 0.16 + 0.9 * ((i + rng.random()) / count)
            fat = spread * math.sin(math.pi * min(1.0, 0.12 + 0.82 * t)) ** 0.7
            noise = np.array([rng.normal(0, 0.2), rng.normal(0, 0.55), rng.normal(0, 0.42)]) * fat
            # Sprays gather in clumps along the bough, full above and shaded below.
            beat = math.sin((t * 4.4 + index * 0.37) * math.tau)
            t -= 0.030 * beat
            noise = noise * np.array([1.0, 1.0 + 0.24 * math.cos((t * 4.4 + index * 0.37) * math.tau),
                                      1.0 + 0.30 * math.cos((t * 4.4 + index * 0.37) * math.tau)])
            at = curve(start, mid, end, min(t, 1.0)) + noise + (end - mid) * max(0.0, t - 1.0)
            along = unit(2 * (1 - min(t, 1)) * (mid - start) + 2 * min(t, 1) * (end - mid))
            way = unit(along + X * 0.5 + rng.normal(0, 0.2, 3))
            length = rng.uniform(0.62, 0.95) * grow * (1.05 - 0.3 * t)
            turn, tone, order = rng.uniform(-1.3, 1.3), rng.random(), rng.random()
            piece = "silver" if silver or rng.random() < 0.07 else ("gold_b" if noise[2] < -0.05 else "gold_a")
            if order > keep:
                continue
            a, b = side_axes(way)
            # Sprays show their faces mostly to the sides, a few lie flat.
            side = unit(b * math.cos(turn) + a * math.sin(turn))
            droop = -UP * 0.10 * length
            path = [at + way * length * (s - 0.3) + droop * s * s for s in np.linspace(0, 1, steps + 1)]
            wide = length * (0.62 if silver else 0.72)
            plant.strip(piece, path, [wide] * (steps + 1), side, tone, share=0.95,
                        normal=unit(np.array([0, noise[1], noise[2] + 0.3])),
                        openness=float(np.clip(0.64 + noise[2] * 1.15 + 0.08 * t, 0.22, 0.98)))
    # Dry grass at the foot.
    for i in range((22, 8, 0)[level]):
        way = around(i * 2.39996)
        root = np.array([-0.52, 0, 0]) + way * rng.uniform(0.35, 0.8)
        leaf(plant, "straw_blade", root, unit(way + X * 0.6), rng.uniform(0.3, 0.55), 0.05, 1.3, 0.6, 2,
             rng.random(), share=1.0)


# --- blossom almond ------------------------------------------------------------------------

def almond(plant, _):
    rng = np.random.default_rng(12)
    level = plant.level
    fork = np.array([0.02, 0.0, 0.24])
    trunk = np.array([(0.30, -0.02, -0.08), (0.20, 0.03, 0.05), (0.04, -0.04, 0.12), (-0.04, 0.03, 0.20), fork])
    limb(plant, trunk, np.array([0.10, 0.078, 0.066, 0.062, 0.058]), (8, 6, 4)[level])
    if level == 0:
        for i in range(5):
            way = around(math.tau * i / 5 + 0.7)
            foot = np.array([0.24, 0, 0])
            limb(plant, [foot + UP * 0.08, foot + way * 0.2 + UP * 0.025, foot + way * 0.36 - UP * 0.04],
                 [0.045, 0.024, 0.008], 4)
    limbs = []
    for i in range(9):
        angle = math.tau * i / 9 + rng.uniform(-0.25, 0.25)
        reach = rng.uniform(0.72, 1.08) * (1.0 if i % 3 else 0.55)
        end = around(angle) * reach * np.array([1.12, 0.9, 1]) + UP * (rng.uniform(0.50, 0.68) + (0.20 if i % 3 == 0 else 0))
        points, radii = reach_for(rng, fork - UP * 0.03 * (i % 2), UP * 0.9 + around(angle) * 0.5, end,
                                  0.044, 0.008, 0.42, 5)
        if level < 2 or i % 2 == 0:
            limb(plant, points, radii, (5, 3, 3)[level])
        limbs += [points, points]
        side_end = points[2] + around(angle + rng.choice([-1.1, 1.1])) * rng.uniform(0.25, 0.4) + UP * 0.2
        twig = bend(points[2], side_end, UP * 0.06, 2)
        if level == 0:
            limb(plant, twig, [0.022, 0.012, 0.006], 3)
        limbs.append(twig)
    # Leafy shoots dress every limb from its elbow to the end, close enough to make one low dome;
    # they turn up to the light, so the wood shows from below only.
    more = np.random.default_rng(1012)
    count, size = ((228, 0.288), (98, 0.43), (26, 0.67))[level]
    for i in range(count):
        path = limbs[i % len(limbs)]
        k = ((i // len(limbs)) + more.uniform(0.0, 0.9)) / max(1, count // len(limbs))
        at, along = lush.along(path, 0.95 - 0.58 * min(1.0, k) ** 1.1)
        out = unit(at * np.array([1, 1, 0]) + more.normal(0, 0.45, 3) * np.array([1, 1, 0]))
        lift = more.uniform(0.0, 0.10)
        at = at + np.array([more.normal(0, 0.12), more.normal(0, 0.12), lift])
        way = unit(along * 0.35 + out * 0.75 + UP * more.uniform(0.1, 1.25))
        side = lush.sideways(more, way, 1.5)
        long = size * more.uniform(0.80, 1.15)
        path = [at + way * long * (s - 0.25) - UP * long * 0.12 * s * s for s in ((0, 0.5, 1.0) if level == 0 else (0, 1.0))]
        plant.strip("almond", path, [long * 0.75] * len(path), side, more.random(), share=0.75, normal=unit(out * 0.8 + UP * 1.2),
                    openness=float(np.clip(0.50 + 2.2 * lift + 0.25 * way[2], 0.3, 0.92)))
    # Open flowers in twos and threes on the lit side of the dome.
    bunches = (40, 13, 4)[level]
    for i in range(bunches):
        at, _along = lush.along(limbs[(i * 5) % len(limbs)], 1.0 - 0.60 * ((i * 0.618) % 1.0))
        heart = at + UP * more.uniform(0.06, 0.17) + more.normal(0, 0.05, 3)
        for k in range((3, 2, 1)[level]):
            axis = unit(heart * np.array([1, 1, 0]) * 0.7 + UP * 0.8 + around(k * 2.2 + i) * 0.55)
            cup(plant, "blossom", heart + around(k * 2.2 + i) * (0.05 if level < 2 else 0.0) + UP * 0.018 * k, axis, more.uniform(0, 6.3),
                more.uniform(0.038, 0.058) * (1.0, 1.4, 2.7)[level], 0.016, (5, 4, 4)[level], more.random(), share=0.75)
    # Fallen flowers and petals.
    for i in range((16, 6, 0)[level]):
        at = around(i * 2.39996) * rng.uniform(0.3, 1.05) + UP * rng.uniform(0.008, 0.02)
        card(plant, "blossom", at, unit(UP + around(i) * 0.15), i * 1.3, rng.uniform(0.045, 0.085), rng.random(), share=0.0)


# --- mullein -------------------------------------------------------------------------------

def mullein(plant, _):
    rng = np.random.default_rng(22)
    level = plant.level
    # The rosette of woolly leaves and the smaller ones up the stem.
    for i in range(15):
        angle = i * 2.39996
        way = around(angle)
        t = i / 15
        length = rng.uniform(0.52, 0.66) * (1.0 - 0.3 * t)
        rise, tone = 0.25 + 1.3 * t, rng.random()
        root = way * 0.03 + UP * (0.02 + 0.22 * t)
        if level == 2 and i % 2:
            continue
        leaf(plant, "mull_leaf", root, way, length, length * 0.46 * (1.3 if level == 2 else 1.0), rise,
             0.20 + 0.55 * t * t + (0.15 if i < 5 else 0), (6, 3, 2)[level], tone,
             fold=0.028 if level == 0 else 0.0, share=0.3)
    for i in range((8, 5, 0)[level]):
        way = around(i * 2.39996 + 1.0)
        length = 0.32 - 0.022 * i
        leaf(plant, "mull_leaf", UP * (0.36 + 0.055 * i), way, length, length * 0.42, 1.25, 0.45,
             (4, 2)[min(level, 1)], rng.random(), fold=0.014 if level == 0 else 0.0, share=0.4)
    spikes = [(np.zeros(3), np.array([0.01, 0.0, 1.55]), 0.56, 1.0),
              (UP * 0.45, np.array([-0.19, -0.05, 1.10]), 0.45, 0.75),
              (UP * 0.50, np.array([0.18, 0.07, 1.14]), 0.45, 0.72)]
    for k, (foot, top, bloom, big) in enumerate(spikes):
        bow = np.array([0.035 * (-1 if k == 1 else 1 if k == 2 else 0), 0, 0])
        path = bend(foot, top, bow, 8)
        stalk(plant, "stem_olive", path[:5] if level < 2 else [foot, path[4]], 0.030 * big, 0.022 * big, (6, 4, 3)[level], 0.5)

        def at_spike(t, path=path):
            f = t * 8
            i = min(7, int(f))
            return path[i] + (path[i + 1] - path[i]) * (f - i)

        # The spike itself: a tapering club of buds.
        low = 1.0 - bloom * 0.92 if k == 0 else 1.0 - bloom * 0.8
        n = (9, 5, 3)[level]
        points, normals, uvs = [], [], []
        sides = (8, 5, 3)[level]
        axis = unit(path[-1] - path[4])
        a, b = side_axes(axis)
        for i in range(n + 1):
            t = i / n
            centre = at_spike(low + (1 - low) * t)
            r = 0.050 * big * (1 - t ** 2.2 * 0.86) * (1.0 + (0.14 if i % 2 else -0.04))
            row, nrow, urow = [], [], []
            for j in range(sides + 1):
                out = a * math.cos(math.tau * j / sides + i) + b * math.sin(math.tau * j / sides + i)
                row.append(centre + out * r)
                nrow.append(out)
                urow.append((j / sides, t))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        plant.grid("mull_bud", points, normals, uvs, 0.5, 0.6)
        flowers = int((62, 26, 9)[level] * (1.0 if k == 0 else 0.5))
        for i in range(flowers):
            t = (i + 0.5) / flowers
            where = at_spike(low + (1 - low) * t * 0.74)
            way = around(i * 2.39996 + k)
            at = where + way * (0.058 - 0.018 * t) * big
            size = rng.uniform(0.058, 0.080) * (1 - 0.3 * t) * (1.0, 1.4, 2.3)[level]
            card(plant, "mull_flower", at, unit(way + UP * 0.25), rng.uniform(0, 6.3), size, rng.random(), share=0.6)
        if level == 0:
            for i in range(int(30 * big)):
                t = rng.uniform(0.1, 1.0)
                where = at_spike(low + (1 - low) * t)
                way = around(i * 2.39996 + 0.5)
                out = unit(way + UP * 0.8)
                plant.petal("mull_bud", where + way * 0.038 * big * (1 - 0.7 * t), out, UP, 0.045 * (1.1 - 0.5 * t),
                            0.026, 0.2, 0.4, rng.random(), segments=1)


# --- wild carrot ---------------------------------------------------------------------------

def carrot(plant, _):
    rng = np.random.default_rng(32)
    level = plant.level

    def umbel(centre, radius, rays, head, piece_tone):
        hub = centre - UP * radius * 0.55
        for i in range(rays):
            r = math.sqrt((i + 0.5) / rays)
            way = around(i * 2.39996)
            tip = centre + way * radius * r + UP * (radius * 0.20 * (1 - r * r) + rng.uniform(-0.012, 0.012))
            if level == 0:
                mid = hub + (tip - hub) * 0.55 - UP * radius * 0.10 + way * radius * 0.08
                plant.strip("stem_olive", [hub, mid, tip], [0.008, 0.007, 0.005], np.cross(UP, way), 0.5, share=0.7,
                            normal=unit(way + UP))
            elif level == 1 and i % 2 == 0:
                plant.strip("stem_olive", [hub, tip], [0.010, 0.008], np.cross(UP, way), 0.5, share=0.7, normal=UP)
            axis = unit(UP + way * r * 0.55)
            size = radius * head * rng.uniform(0.85, 1.15)
            cup(plant, "umbellet", tip, axis, rng.uniform(0, 6.3), size, size * 0.10, (6, 5, 4)[level],
                piece_tone + 0.3 * rng.random(), share=0.75)
        return hub

    top = np.array([0.0, 0.0, 1.10])
    main_hub = top - UP * 0.19
    stalk(plant, "stem_green", bend(np.zeros(3), main_hub, np.array([0.035, 0, 0]), (6, 3, 2)[level]), 0.018, 0.009,
          (6, 4, 3)[level], 0.4)
    if level < 2:
        umbel(top, 0.34, (34, 17)[level], (0.21, 0.30)[level], 0.5)
    else:
        cup(plant, "umbellet", top, UP, 0.0, 0.34, 0.02, 6, 0.6)
        cup(plant, "umbellet", top + UP * 0.02, unit(UP + Y * -0.5), 1.0, 0.24, 0.02, 5, 0.6)
    ball(plant, "wine", top + UP * 0.075, 0.028 * (1.0, 1.0, 1.5)[level], (4, 3, 2)[level], (7, 5, 4)[level], 0.5, tall=0.75)
    # Bracts under the big head.
    if level == 0:
        for i in range(9):
            way = around(math.tau * i / 9)
            plant.petal("carrot_leaf", main_hub, way, UP, 0.19, 0.055, -0.2, 0.7, 0.4, segments=3)
    for k, (start, centre, radius) in enumerate([
            (0.35, np.array([-0.34, 0.06, 0.93]), 0.15), (0.45, np.array([0.34, -0.08, 0.84]), 0.11)]):
        foot = np.array([0.02, 0, start])
        hub = centre - UP * radius * 0.55
        stalk(plant, "stem_green", bend(foot, hub, np.array([0.03 if k else -0.03, 0, -0.03]), (4, 2, 1)[level]),
              0.009, 0.006, (5, 3, 3)[level], 0.5)
        if k == 0:
            if level < 2:
                umbel(centre, radius, (13, 7)[level], (0.34, 0.5)[level], 0.4)
            else:
                cup(plant, "umbellet", centre, UP, 0.4, radius * 1.1, 0.02, 4, 0.5)
        else:
            # The closed seed nest.
            ball(plant, "mull_bud", centre - UP * 0.02, 0.05, (3, 2, 2)[level], (8, 5, 4)[level], 0.4, tall=0.8)
            for i in range((18, 8, 0)[level]):
                way = around(i * 2.39996)
                plant.petal("carrot_leaf", hub, way, UP, 0.075, 0.035, 1.5, -1.0, 0.5, segments=(3, 2)[min(level, 1)])
    # Ferny leaves.
    for i in range(14):
        angle = i * 2.39996
        way = around(angle)
        z = [0.0, 0.0, 0.02, 0.03, 0.05, 0.08, 0.12, 0.17, 0.22, 0.28, 0.36, 0.42, 0.50, 0.60][i]
        length = rng.uniform(0.34, 0.46) * (1.0 - 0.35 * z)
        rise, tone = rng.uniform(0.5, 1.1), rng.random()
        if level == 1 and i % 2 or level == 2 and i % 4 != 1:
            continue
        leaf(plant, "carrot_leaf", UP * z, way, length * (1.0, 1.1, 1.4)[level], length * 0.68, rise, 0.55,
             (3, 2, 1)[level], tone, fold=0.015 if level == 0 else 0.0, share=0.5)


# --- plains sunflower ----------------------------------------------------------------------

def seed_head(plant, centre, axis, head, tone, wilt=0.0):
    """The heart of a sunflower: a cushion with a dark ring of seeds and a paler rim of florets.
    Two bands of the painted disc are laid on it, the seeds twice as large as painted."""
    a, b = side_axes(axis)
    sectors = (16, 10, 6)[plant.level]
    high = head * (0.42 - 0.16 * wilt)
    seeds = [(0.002, 0.62, 0.0), (0.34, 0.82, 0.16), (0.62, 0.98, 0.28), (0.78, 0.90, 0.37)]
    rim = [(0.78, 0.90, 0.46), (0.93, 0.58, 0.66), (1.0, 0.0, 0.77)]
    if plant.level == 1:
        seeds, rim = [seeds[0], seeds[2], seeds[3]], [rim[0], rim[2]]
    if plant.level == 2:
        seeds, rim = [(0.002, 0.92, 0.0), (0.76, 0.86, 0.37)], [(0.76, 0.86, 0.46), rim[2]]
    for band in (seeds, rim):
        points, normals, uvs = [], [], []
        for r, h, paint_r in band:
            ring = [-math.tau * j / sectors for j in range(sectors + 1)]
            flat = [a * math.cos(t) + b * math.sin(t) for t in ring]
            points.append([centre + f * head * r + axis * high * h for f in flat])
            normals.append([unit(axis + f * (1.5 * r ** 4 - 0.25 * (r < 0.3))) for f in flat])
            uvs.append([(0.5 + 0.49 * paint_r * math.cos(t), 0.5 + 0.49 * paint_r * math.sin(t)) for t in ring])
        plant.grid("sun_disc", points, normals, uvs, tone, 0.5, openness=0.30 if band is seeds else 0.98)
    revolve(plant, "bud_scale", centre, axis, [(0.018, -head * 0.62), (head * 0.62, -head * 0.40), (head * 1.02, 0.0)],
            (12, 8, 5)[plant.level], 0.4)


def sun_petals(plant, rng, centre, axis, head, rows, wilt=0.0):
    """Rows of (count, piece, length, width, rise, curl, phase). Near petals are folded along the
    middle; the tips bend back, and curl over the face when they wilt."""
    a, b = side_axes(axis)
    for n, piece, length, width, rise, curl, phase in rows:
        for i in range(n):
            ang = math.tau * (i + phase) / n + rng.uniform(-0.07, 0.07)
            out = a * math.cos(ang) + b * math.sin(ang)
            reach = head * length * rng.uniform(0.84, 1.12)
            lift, turn = rise * rng.uniform(0.6, 1.4), curl * rng.uniform(0.6, 1.4)
            steps = (3, 2, 1)[plant.level]
            root = centre + out * head * 0.90 + axis * head * (0.05 if phase == 0 else -0.05)
            path = [root + out * reach * t + axis * reach * (lift * t - turn * t * t) + rng.normal(0, 0.05 * wilt, 3) * head * t
                    for t in np.linspace(0, 1, steps + 1)]
            side = unit(np.cross(out, axis) + axis * rng.uniform(-0.3, 0.3))
            plant.strip(piece, path, [head * width] * (steps + 1), side, rng.random(), share=0.6,
                        fold=(-head * 0.14, 0.0, 0.0)[plant.level], normal=unit(axis + out * 0.35), openness=0.92)


def heart_leaf(plant, root, way, length, rise, droop, tone, twist=0.0):
    """A heart shaped leaf on its stalk, folded into a V, its lobes wider than its point."""
    level = plant.level
    tip = root + way * length * 0.36 + UP * length * 0.30
    if level < 2:
        stalk(plant, "stem_green", [root, root + way * length * 0.15 + UP * length * 0.20, tip][::(1, 2)[level]], 0.010, 0.007, 3, 0.5)
    steps = (4, 3, 2)[level]
    t = np.linspace(0, 1, steps + 1)
    path = [tip - way * length * 0.10 + way * length * k + UP * length * (rise * k - droop * k * k) for k in t]
    widths = [length * (1.02 - 0.42 * k) for k in t]
    side = np.cross(UP, way) + UP * twist
    plant.strip("sun_leaf", path, widths, side, tone, 0.6, fold=(-length * 0.20, -length * 0.16, 0.0)[level], normal=unit(UP + way * 0.2))


def thick_stem(plant, path, r0, r1):
    stalk(plant, "stem_green", path if plant.level < 2 else [path[0], path[len(path) // 2], path[-1]], r0, r1, (6, 4, 3)[plant.level], 0.4)


def sun_leaves(plant, rng, spine, leaves, rise, droop):
    for i, (t, ang, length) in enumerate(leaves):
        if plant.level == 2 and i > 2:
            break
        k = t * (len(spine) - 1)
        low = min(int(k), len(spine) - 2)
        root = spine[low] + (spine[low + 1] - spine[low]) * (k - low)
        heart_leaf(plant, root, around(ang), length, rise * rng.uniform(0.8, 1.2), droop, rng.random(), rng.uniform(-0.25, 0.25))


SUN_ROWS = (
    [(12, "sun_ray", 1.62, 0.62, 0.30, 0.42, 0.0), (12, "sun_ray_b", 1.50, 0.62, 0.02, 0.30, 0.5)],
    [(11, "sun_ray", 1.62, 0.70, 0.30, 0.42, 0.0), (11, "sun_ray_b", 1.50, 0.70, 0.02, 0.30, 0.5)],
    [(11, "sun_ray", 1.60, 0.98, 0.10, 0.20, 0.0)],
)


def sunflower(plant, _):
    """In full bloom: one great head that faces the sun (-Y), a little nodding under its weight."""
    rng = np.random.default_rng(42)
    centre = np.array([0.03, -0.12, 1.30])
    axis = unit(np.array([0.06, -1.0, 0.36]))
    spine = [np.array(p) for p in ((0.05, 0.0, -0.05), (0.0, 0.02, 0.34), (-0.03, 0.04, 0.74), (0.0, 0.065, 1.10), (0.02, 0.035, 1.265))]
    spine.append(centre - axis * 0.075)
    thick_stem(plant, spine, 0.027, 0.019)
    seed_head(plant, centre, axis, 0.135, 0.5)
    sun_petals(plant, rng, centre, axis, 0.135, SUN_ROWS[plant.level])
    if plant.level == 0:
        sun_petals(plant, rng, centre - axis * 0.03, axis, 0.125, [(10, "sun_leaf", 0.62, 0.36, 0.0, 0.5, 0.25)])
    sun_leaves(plant, rng, spine, [(0.20, math.pi + 0.2, 0.34), (0.34, -0.3, 0.33), (0.47, math.pi - 0.5, 0.29),
                                   (0.13, 1.1, 0.27), (0.56, 0.6, 0.21)], 0.30, 0.75)


def sunflower_twin(plant, _):
    """Shorter, with a second head on a side branch, still half closed."""
    rng = np.random.default_rng(77)
    level = plant.level
    centre, axis = np.array([-0.07, -0.13, 1.06]), unit(np.array([-0.22, -1.0, 0.16]))
    spine = [np.array(p) for p in ((0.0, 0.0, -0.05), (0.03, 0.01, 0.30), (0.02, 0.03, 0.66), (-0.04, 0.05, 0.92), (-0.055, 0.0, 1.05))]
    spine.append(centre - axis * 0.07)
    thick_stem(plant, spine, 0.024, 0.017)
    seed_head(plant, centre, axis, 0.122, 0.3)
    rows = [(row[0] - (1 if level < 2 else 1), *row[1:]) for row in SUN_ROWS[level]]
    sun_petals(plant, rng, centre, axis, 0.122, rows)
    bud, look = np.array([0.24, -0.05, 0.86]), unit(np.array([0.5, -0.75, 0.62]))
    branch = [spine[2] - UP * 0.10, np.array([0.13, 0.02, 0.66]), bud - look * 0.045]
    stalk(plant, "stem_green", branch if level == 0 else branch[::2], 0.013, 0.011, (4, 3, 3)[level], 0.5)
    revolve(plant, "bud_scale", bud, look, [(0.014, -0.05), (0.062, -0.02), (0.060, 0.03), (0.030, 0.045)][::(1, 1, 2)[level]],
            (8, 6, 4)[level], 0.4)
    sun_petals(plant, rng, bud + look * 0.02, look, 0.055, [((9, 7, 4)[level], "sun_ray", 1.75, 0.95, 1.05, 0.25, 0.0)])
    sun_leaves(plant, rng, spine, [(0.17, 0.2, 0.32), (0.30, math.pi + 0.3, 0.32), (0.42, 2.0, 0.25), (0.50, -0.7, 0.23)], 0.34, 0.80)


def sunflower_spent(plant, _):
    """Past its season: the neck gives way, the heavy head looks at the ground, the petals that are
    left hang and curl, the leaves droop along the stem. Its rule tints it brown."""
    rng = np.random.default_rng(91)
    level = plant.level
    centre, axis = np.array([0.04, -0.27, 1.07]), unit(np.array([0.12, -0.72, -0.70]))
    spine = [np.array(p) for p in ((0.0, 0.03, -0.05), (-0.03, 0.03, 0.38), (0.0, 0.05, 0.80), (0.02, 0.02, 1.10), (0.03, -0.09, 1.235), (0.035, -0.19, 1.21))]
    spine.append(centre - axis * 0.075)
    thick_stem(plant, spine, 0.023, 0.016)
    seed_head(plant, centre, axis, 0.132, 0.2, wilt=1.0)
    rows = ([(10, "sun_ray_b", 1.15, 0.46, 0.55, 0.05, 0.0), (9, "sun_ray_b", 1.35, 0.50, -0.05, -0.55, 0.5)],
            [(9, "sun_ray_b", 1.15, 0.55, 0.55, 0.05, 0.0), (8, "sun_ray_b", 1.35, 0.55, -0.05, -0.55, 0.5)],
            [(10, "sun_ray_b", 1.25, 0.80, 0.30, -0.20, 0.0)])[level]
    sun_petals(plant, rng, centre, axis, 0.132, rows, wilt=1.0)
    sun_leaves(plant, rng, spine, [(0.16, 0.4, 0.27), (0.27, math.pi + 0.1, 0.29), (0.38, -0.8, 0.25), (0.47, 2.4, 0.21)], -0.25, 1.05)


# --- cornflower ----------------------------------------------------------------------------

def cornflower(plant, _):
    rng = np.random.default_rng(52)
    level = plant.level
    # (x, y, height, size); two clumps as on the plate.
    heads = [(-0.17, 0.02, 0.74, 1.15), (-0.33, -0.05, 0.56, 1.1), (-0.03, -0.07, 0.59, 1.0), (-0.20, -0.14, 0.41, 1.15),
             (-0.27, 0.11, 0.50, 0.9), (-0.08, 0.13, 0.64, 0.9), (0.19, -0.02, 0.43, 1.0), (0.30, -0.09, 0.36, 1.0),
             (0.40, 0.03, 0.42, 0.95), (0.15, -0.14, 0.23, 1.0), (0.44, -0.11, 0.25, 0.9), (0.05, -0.20, 0.09, 0.95),
             (0.27, 0.12, 0.30, 0.85)]
    buds = [(-0.45, 0.02, 0.40), (-0.42, -0.08, 0.20), (0.29, 0.02, 0.55), (0.49, -0.03, 0.14), (0.24, -0.13, 0.30)]
    for i, (x, y, z, size) in enumerate(heads):
        top = np.array([x, y, z])
        foot = np.array([-0.13 if x < 0.1 else 0.22, 0.0, -0.02]) + around(i * 2.4) * 0.05
        axis = unit(UP + np.array([x * 0.5, -0.55, 0]) + around(i * 2.39996) * 0.25)
        neck = top - axis * 0.05 * size
        bow = np.array([x - foot[0], y - foot[1], 0]) * 0.22
        if level < 2 or i % 2 == 0:
            stalk(plant, "stem_olive", bend(foot, neck, bow, (4, 1, 1)[level]), 0.007, 0.0045, 3, 0.5, share=0.7)
        if level == 2 and i > 9:
            continue
        a, b = side_axes(axis)
        if level < 2:
            sides = (6, 4)[level]
            profile = [(0.004, -0.058), (0.022, -0.038), (0.022, -0.018), (0.011, 0.002)]
            if level == 1:
                profile = [profile[0], profile[1], profile[3]]
            revolve(plant, "bud_scale", top, axis, [(r * size, h * size) for r, h in profile], sides, rng.random(), share=0.7)
        n = (11, 6, 0)[level]
        for j in range(n):
            ang = math.tau * j / n + i
            out = a * math.cos(ang) + b * math.sin(ang)
            plant.petal("cf_ray", top + out * 0.006, out, axis, 0.068 * size * rng.uniform(0.85, 1.12),
                        0.050 * size * (1.0, 1.4)[level], 0.55, -0.35, rng.random(), segments=1, share=0.7)
        for j in range((7, 0, 0)[level]):
            ang = math.tau * (j + 0.5) / 7 + i
            out = a * math.cos(ang) + b * math.sin(ang)
            plant.petal("cf_ray", top, out, axis, 0.044 * size, 0.036 * size, 0.85, -0.3, rng.random(), segments=1,
                        share=0.7)
        for j in range((6, 2, 0)[level]):
            ang = math.tau * j / 6 * (1, 3, 1)[level] + i + 0.5
            out = a * math.cos(ang) + b * math.sin(ang)
            plant.petal("cf_core", top, out, axis, 0.028 * size, 0.026 * size, 1.5, -0.3, 0.4, segments=1, share=0.7)
        if level == 2:
            cup(plant, "cf_head", top, unit(axis + np.array([0, -0.5, 0])), i, 0.072 * size, 0.012, 5, rng.random(),
                share=0.7)
    for i, (x, y, z) in enumerate(buds):
        top = np.array([x, y, z])
        foot = np.array([-0.13 if x < 0.1 else 0.22, 0.0, -0.02])
        if level == 2:
            break
        stalk(plant, "stem_olive", bend(foot, top, np.array([x - foot[0], y, 0]) * 0.25, (3, 2)[level]), 0.005, 0.004, 3, 0.5)
        ball(plant, "bud_scale", top + UP * 0.022, 0.018, (3, 2)[level], (6, 4)[level], rng.random(), tall=1.4, share=0.7)
        if level == 0:
            for j in range(3):
                out = around(j * 2.1 + i)
                plant.petal("cf_core", top + UP * 0.04, out, UP, 0.022, 0.018, 1.8, -0.5, 0.4, segments=1)
    for i in range((48, 11, 6)[level]):
        side = -0.14 if i % 5 < 3 else 0.23
        way = around(i * 2.39996)
        root = np.array([side, 0, 0]) + way * rng.uniform(0.02, 0.09) + UP * rng.uniform(0.0, 0.22)
        length = rng.uniform(0.15, 0.30)
        leaf(plant, "cf_leaf", root, way, length * 0.75, 0.028 * (1.0, 1.4, 2.6)[level], rng.uniform(1.0, 2.0), 0.6,
             (3, 2, 1)[level], rng.random())


# --- globe thistle -------------------------------------------------------------------------

def thistle(plant, _):
    rng = np.random.default_rng(62)
    level = plant.level
    heads = [(np.array([-0.27, 0.02, 0.86]), 0.090, np.array([-0.06, 0.0, 0])),
             (np.array([-0.01, 0.03, 1.08]), 0.105, np.array([0.02, 0.03, 0])),
             (np.array([0.27, -0.03, 0.89]), 0.090, np.array([0.08, -0.03, 0]))]
    for k, (top, radius, foot) in enumerate(heads):
        path = bend(foot, top - UP * radius * 0.8, np.array([(k - 1) * 0.025, 0, 0]), (5, 3, 2)[level])
        stalk(plant, "stem_silver", path, 0.017, 0.010, (6, 4, 3)[level], 0.5)
        ball(plant, "thistle_skin", top, radius * 0.92, (8, 5, 3)[level], (13, 8, 6)[level],
             rng.random(), share=0.7)
        n = (110, 34, 0)[level]
        for i in range(n):
            z = 1 - 2 * (i + 0.5) / n
            ring = math.sqrt(1 - z * z)
            d = np.array([math.cos(i * 2.39996) * ring, math.sin(i * 2.39996) * ring, z])
            if d[2] < -0.85:
                continue
            a, b = side_axes(d)
            turn = rng.uniform(0, 3.14)
            side = a * math.cos(turn) + b * math.sin(turn)
            length = radius * rng.uniform(0.34, 0.50)
            plant.strip("spike", [top + d * radius * 0.82, top + d * (radius * 0.86 + length)],
                        [radius * 0.17 * (1.0, 1.7)[level]] * 2, side, rng.random(), share=0.7,
                        normal=unit(np.cross(side, d)), openness=0.95)
        # Spiny collar and the small leaves of the stem.
        for i in range((7, 4, 0)[level]):
            way = around(math.tau * i / (7, 4, 1)[level] + k)
            plant.petal("spiny", top - UP * radius * 0.92, way, UP, radius * 0.95, radius * 0.45, -0.3, -0.2, 0.5,
                        segments=(2, 1)[min(level, 1)])
        for i in range((5, 2, 0)[level]):
            z = 0.22 + 0.11 * i
            f = z / top[2]
            at = foot + (top - foot) * f
            way = around(i * 2.39996 + k * 2)
            leaf(plant, "spiny", at, way, 0.17 - 0.012 * i, 0.09, 0.9, 0.7, (3, 2)[min(level, 1)], rng.random(),
                 fold=0.012 if level == 0 else 0.0, share=0.6)
    for i in range((15, 9, 5)[level]):
        way = around(i * 2.39996)
        length = rng.uniform(0.30, 0.44)
        leaf(plant, "spiny", way * 0.04 + UP * rng.uniform(0.0, 0.12), way, length, length * 0.52,
             rng.uniform(0.5, 1.2), 0.55, (5, 3, 2)[level], rng.random(), fold=0.020 if level == 0 else 0.0,
             share=0.4, twist=rng.uniform(-0.5, 0.5))


# --- wheat on cracked earth ----------------------------------------------------------------

def clod(plant, centre, size, turn, rng, sectors, tone, high):
    """A flat broken piece of crust."""
    profile = [(size * 0.92, -0.02), (size, high * 0.55), (size * 0.82, high), (0.001, high * 1.05)]
    if sectors < 5:
        profile = [profile[0], profile[2], profile[3]]
    revolve(plant, "soil", centre, UP, profile, sectors, tone, share=0.0, lumpy=0.24, rng=rng, openness=0.75,
            squash=(1.0 + 0.25 * math.sin(turn), 1.0 - 0.2 * math.sin(turn)))


def wheat(plant, _):
    rng = np.random.default_rng(72)
    level = plant.level
    # Loose clods round the foot, gaps between them for the cracks.
    spots = [(0.0, 0.0, 0.155)] + [(i * math.tau / 7, 0.255 + 0.025 * (i % 2), 0.125 - 0.012 * (i % 3)) for i in range(7)]
    spots += [(0.5, 0.45, 0.05), (2.9, 0.47, 0.04), (4.4, 0.43, 0.055)]
    for i, (ang, far, size) in enumerate(spots):
        if level == 2 and i not in (0, 2, 5):
            continue
        clod(plant, around(ang) * far, size * (1.2 if level == 2 else 1.0), ang * 2.3, rng, (8, 5, 4)[level],
             rng.random(), 0.05 if i == 0 else 0.038 - 0.006 * (i % 3))
    ears = [(-0.27, -0.02, 0.82), (-0.12, 0.05, 0.99), (0.03, -0.06, 0.90), (0.13, 0.04, 1.06), (0.27, -0.03, 0.91),
            (0.37, 0.05, 0.84), (-0.02, 0.14, 0.76)]
    for k, (x, y, z) in enumerate(ears):
        foot = around(k * 2.39996) * 0.06
        base = np.array([x, y, z])
        path = bend(foot, base, np.array([-x * 0.16, -y * 0.16, 0]), (4, 2, 1)[level])
        stalk(plant, "stem_straw", path, 0.0075, 0.005, 3, rng.random(), share=0.8)
        axis = unit(np.array([x * 0.75, y * 0.6, 0.8]))
        a, b = side_axes(axis)
        length = 0.22
        if level == 0:
            for i in range(14):
                t = i / 14
                s = 1 if i % 2 else -1
                out = unit(a * s + b * 0.45 * (1 if i % 4 < 2 else -1))
                at = base + axis * length * t + out * 0.010
                d = unit(axis + out * 0.42)
                size = 0.058 * (1 - 0.35 * abs(t - 0.4))
                side = unit(np.cross(d, out))
                # Each grain is a pointed, keeled scale.
                plant.strip("grain", [at, at + d * size * 0.55 + out * 0.009, at + d * size],
                            [0.012, 0.033, 0.004], side, rng.random(), share=0.85, normal=out, openness=0.9)
            plant.strip("grain", [base + axis * length * 0.95, base + axis * (length + 0.045)], [0.024, 0.010], a, 0.6,
                        share=0.85, normal=b, openness=0.9)
        else:
            for side in (a, b):
                plant.strip("grain", [base + axis * (length + 0.04) * t for t in ((0, 0.45, 1) if level == 1 else (0, 1))],
                            [0.040, 0.075, 0.026] if level == 1 else [0.075, 0.05], side, rng.random(), share=0.85)
        if level < 2:
            for side in (a, b) if level == 0 else (a,):
                plant.strip("awns", [base + axis * length * 0.45, base + axis * (length + 0.17)], [0.045, 0.14], side, 0.5,
                            share=0.95, normal=np.cross(axis, side))
    for i in range((44, 20, 8)[level]):
        angle = i * 2.39996
        way = around(angle)
        root = way * rng.uniform(0.0, 0.09) + UP * rng.uniform(0.0, 0.06)
        length = rng.uniform(0.38, 0.74)
        lean, droop = rng.uniform(0.15, 0.55), rng.uniform(0.0, 0.85)
        steps = (5, 3, 2)[level]
        path = [root + way * length * (lean * t + droop * 0.4 * t ** 3) + UP * length * (t - droop * 0.62 * t ** 3)
                for t in np.linspace(0, 1, steps + 1)]
        side = np.cross(UP, way) + way * rng.uniform(-0.5, 0.5)
        plant.strip("straw_green" if i % 4 == 0 else "straw_blade", path, [0.034 * (1.0, 1.35, 2.4)[level]] * (steps + 1),
                    side, rng.random(), share=0.85, normal=unit(way + UP))


# --- tumbleweed ----------------------------------------------------------------------------

def tumbleweed(plant, _):
    rng = np.random.default_rng(82)
    level = plant.level
    radius = 0.40
    centre = UP * 0.37

    def inside(d, r):
        p = centre + d * r * np.array([1.06, 1.06, 0.95])
        p[2] = max(0.008, p[2])
        return p

    arcs, steps, width = ((118, 7, 0.0085), (44, 5, 0.014), (13, 4, 0.024))[level]
    for i in range(arcs):
        axis = unit(rng.normal(0, 1, 3))
        a, b = side_axes(axis)
        start, span = rng.uniform(0, math.tau), rng.uniform(1.4, 3.1)
        lift = rng.uniform(-0.45, 0.45)
        r = radius * (rng.uniform(0.72, 1.04) if i % 5 else rng.uniform(0.3, 0.7))
        path = []
        for k in range(steps + 1):
            t = k / steps
            ang = start + span * t
            d = unit((a * math.cos(ang) + b * math.sin(ang)) * math.cos(lift) + axis * math.sin(lift)
                     + rng.normal(0, 0.09, 3))
            path.append(inside(d, r * (1 + rng.normal(0, 0.05) + 0.16 * t ** 4)))
        widths = [width * (1 - 0.6 * k / steps) for k in range(steps + 1)]
        along = unit(path[1] - path[0])
        plant.strip("stem_twig" if i % 3 else "stem_straw", path, widths, np.cross(along, unit(path[0] - centre)),
                    rng.random(), share=0.55, normal=unit(path[steps // 2] - centre), openness=0.5 + 0.5 * r / radius)
    cards, size = ((60, 0.27), (30, 0.36), (12, 0.52))[level]
    for i in range(cards):
        z = 1 - 2 * (i + 0.5) / cards
        ring = math.sqrt(1 - z * z)
        d = np.array([math.cos(i * 2.39996) * ring, math.sin(i * 2.39996) * ring, z])
        r = radius * (rng.uniform(0.65, 0.92) if i % 3 else rng.uniform(0.2, 0.5))
        at = inside(d, r)
        axis = unit(d + rng.normal(0, 0.35, 3))
        side = size * rng.uniform(0.85, 1.2)
        at[2] = max(at[2], side * 0.5 * math.sqrt(max(0.0, 1 - axis[2] ** 2)))
        card(plant, "tangle", at, axis, rng.uniform(0, 6.3), side, rng.random(), share=0.55, openness=0.45 + 0.5 * r / radius)
    for i in range((30, 10, 0)[level]):
        way = around(i * 2.39996)
        root = way * rng.uniform(0.05, 0.3) + UP * 0.02
        tip = root + way * rng.uniform(0.1, 0.25) - UP * 0.015
        plant.strip("stem_straw", [root, (root + tip) / 2 + UP * 0.02, tip], [0.008, 0.006, 0.002], np.cross(UP, way),
                    rng.random(), share=0.0)


# --- orange lichen on a flat stone ---------------------------------------------------------

def lichen(plant, _):
    rng = np.random.default_rng(92)
    level = plant.level
    sectors, rings = ((18, 4), (10, 3), (7, 2))[level]
    lumps = rng.uniform(-0.14, 0.14, 7)

    def outline(ang):
        return 1.0 + float(np.interp(ang % math.tau, np.linspace(0, math.tau, 8), np.append(lumps, lumps[0])))

    def top_at(x, y):
        return 0.105 + 0.035 * x + 0.012 * math.sin(x * 11 + y * 7)

    def point(ang, r, z=None):
        k = outline(ang) * r
        p = np.array([math.cos(ang) * 0.42 * k, math.sin(ang) * 0.30 * k, 0.0])
        p[2] = top_at(p[0], p[1]) if z is None else z
        return p

    def sheet(rows):
        points, normals, uvs = [], [], []
        for r, z, n_out, u_scale in rows:
            row, nrow, urow = [], [], []
            for j in range(sectors + 1):
                ang = math.tau * j / sectors
                p = point(ang, r, z)
                row.append(p)
                nrow.append(unit(around(ang) * n_out + UP * (1 - n_out)))
                urow.append((0.5 + p[0] * u_scale, 0.5 + p[1] * u_scale) if n_out < 0.5 else (j / sectors, p[2] * 5))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        plant.grid("stone", points, normals, uvs, 0.5, 0.0, openness=0.85)

    sheet([(0.95, -0.015, 0.9, 1.0), (1.04, 0.045, 0.95, 1.0), (0.98, None, 0.75, 1.0)])
    sheet([(r, None, 0.05, 1.05) for r in np.linspace(0.98, 0.001, rings)])
    # Crusts that lie on the stone.
    crusts = [(-0.22, -0.06, 0.22), (0.19, -0.13, 0.19), (0.27, 0.05, 0.15), (-0.06, 0.15, 0.17), (0.02, -0.17, 0.10),
              (-0.33, 0.06, 0.09)]
    for i, (x, y, size) in enumerate(crusts):
        if level == 2 and i > 2:
            break
        turn = rng.uniform(0, math.tau)
        a, b = around(turn), around(turn + math.pi / 2)
        n = (3, 2, 2)[level]
        rows = []
        for v in np.linspace(-0.5, 0.5, n):
            row = []
            for u in np.linspace(-0.5, 0.5, n):
                p = np.array([x, y, 0]) + a * size * u + b * size * v
                p[2] = top_at(p[0], p[1]) + 0.012 + 0.002 * i
                row.append(p)
            rows.append(row)
        plant.grid("lichen", rows, [[UP] * n] * n,
                   [[(u, v) for u in np.linspace(0, 1, n)] for v in np.linspace(0, 1, n)], rng.random(), 0.0, openness=0.95)
    # The fat rosette: a lumpy core wrapped in curled, frilled lobes.
    heart = np.array([0.07, 0.04, top_at(0.07, 0.04)])
    cores = [(np.array([0.0, 0.0, 0.035]), 0.095), (np.array([-0.08, -0.02, 0.01]), 0.062), (np.array([0.08, 0.02, 0.0]), 0.055)]
    for i, (at, r) in enumerate(cores):
        ball(plant, "lichen_skin", heart + at, r, (5, 3, 2)[level], (11, 7, 5)[level], rng.random(), tall=0.8,
             share=0.0, lumpy=0.17, rng=rng)
    for i in range((14, 6, 0)[level]):
        ang = i * 2.39996
        lift = 0.15 + 0.85 * (i / 14)
        d = unit(around(ang) * math.cos(lift) + UP * math.sin(lift))
        plant.disc("lichen", heart + UP * 0.03 + d * 0.085 * np.array([1.2, 1, 0.9]), d, rng.uniform(0, 6.3),
                   rng.uniform(0.030, 0.048), 0.014, (2, 1)[min(level, 1)], (10, 7)[min(level, 1)], rng.random(),
                   wave=0.25, share=0.0)
    # Crumbs and a few dry blades at the edge.
    for i in range((9, 4, 0)[level]):
        x, y = rng.uniform(-0.3, 0.33), rng.uniform(-0.2, 0.18)
        ball(plant, "lichen_skin", np.array([x, y, top_at(x, y) + 0.008]), rng.uniform(0.015, 0.028), (3, 2)[min(level, 1)],
             (6, 4)[min(level, 1)], rng.random(), tall=0.7, share=0.0, lumpy=0.25, rng=rng)
    for i in range((16, 6, 2)[level]):
        way = around(rng.uniform(-0.9, 0.9) + (0 if i % 3 else math.pi))
        root = way * 0.43 * np.array([1, 0.75, 1]) + around(i) * 0.04
        leaf(plant, "straw_blade", root, way, rng.uniform(0.13, 0.27), 0.022 * (1.0, 1.5, 2.5)[level], 1.4, 0.7,
             (3, 2, 1)[level], rng.random(), share=1.0)


# --- thorn tree ----------------------------------------------------------------------------

# The crown, as flat layers combed towards +X: centre, half width, half depth, half height, where
# the limb that carries it leaves the trunk (height).
THORN_PADS = [
    ((0.80, 0.05, 3.12), 0.74, 0.52, 0.18, 2.40),
    ((-0.26, -0.20, 2.90), 0.56, 0.46, 0.16, 2.25),
    ((1.38, -0.20, 2.60), 0.62, 0.46, 0.15, 2.10),
    ((0.36, 0.58, 2.62), 0.54, 0.44, 0.15, 2.00),
    ((-0.76, 0.16, 2.38), 0.50, 0.42, 0.14, 1.90),
    ((1.02, 0.42, 2.04), 0.52, 0.40, 0.13, 1.60),
    ((0.56, -0.64, 2.24), 0.46, 0.38, 0.13, 1.80),
    ((-0.52, -0.30, 1.66), 0.44, 0.38, 0.15, 1.05),
]
THORN_SPRAY = [(0.0, 0.34, 0.66), (0.30, 0.02, 0.98), (0.97, 0.20, 0.80)]
THORN_FLAT = [(0.0, 0.10, 0.90), (0.97, 0.12, 0.88)]


def thorn(plant, _):
    """The thorn of the plains: a slender trunk that writhes away from the wind, flat layers of small
    dark leaves with sky between them, spines on trunk, limbs and twigs."""
    rng = np.random.default_rng(3500)
    more = np.random.default_rng(3501)
    level = plant.level
    spine = lush.curve_through([(-0.10, 0, -0.22), (0.0, 0, 0.0), (0.12, 0.02, 0.38), (-0.04, 0.05, 0.80), (0.10, 0.0, 1.16),
                                (0.35, -0.05, 1.46), (0.38, -0.03, 1.74), (0.14, 0.04, 2.02), (0.16, 0.04, 2.32), (0.45, 0.04, 2.66)],
                               (30, 26, 24)[level])
    girth = np.interp(spine[:, 2], [-0.2, 0.4, 1.2, 2.0, 2.66], [0.165, 0.135, 0.108, 0.080, 0.042])
    limb(plant, spine, girth, (14, 9, 5)[level], trunk=True)

    def on_trunk(z):
        return np.array([np.interp(z, spine[:, 2], spine[:, i]) for i in range(3)])

    def tint(z):
        return (plant.sway(z, 0.25), 1.0, 0.5, 1.0)

    if level < 2:
        # Roots that hold on to the dry ground, inside the foot of the box.
        for i in range(5):
            way = around(math.tau * i / 5 + 0.5)
            limb(plant, [UP * 0.20 + way * 0.08, way * 0.21 + UP * 0.07, way * 0.36 + UP * 0.0, way * 0.50 - UP * 0.10],
                 [0.085, 0.060, 0.034, 0.012], (6, 4)[level])
    boughs = []
    for index, (centre, wide, deep, thick, leave) in enumerate(THORN_PADS):
        centre = np.array(centre)
        start = on_trunk(leave)
        flat = (centre - start) * np.array([1, 1, 0])
        elbow = start + flat * 0.46 + UP * (centre[2] - start[2]) * 0.16 + rng.normal(0, 0.05, 3)
        rise = start + flat * 0.74 + UP * (centre[2] - start[2]) * 0.66 + rng.normal(0, 0.05, 3)
        end = centre + unit(flat + X * 0.3) * wide * 0.35 - UP * thick * 0.3
        path = lush.curve_through([start, elbow, rise, end], (10, 8, 6)[level])
        limb(plant, path, np.linspace(0.062 if index < 5 else 0.050, 0.012, len(path)), (6, 4, 3)[level])
        boughs.append(path)
        if level == 0:
            for k in range(4):
                way = around(k * 1.7 + index)
                tip = centre + way * np.array([wide, deep, 0]) * 0.72
                root = path[6 + k % 3]
                limb(plant, bend(root, tip, UP * rng.uniform(-0.06, 0.05), 3), [0.017, 0.012, 0.008, 0.004], 3)
    # Spines of the wood.
    if level < 2:
        for i in range((74, 30)[level]):
            t = 0.10 + 0.86 * (i + 0.5) / (74, 30)[level]
            at, way = lush.along(spine, t)
            out = unit(np.cross(way, around(i * 2.39996)) + way * more.uniform(0.1, 0.5))
            grip = float(np.interp(at[2], spine[:, 2], girth))
            lush.spike(plant.bark, at + out * grip * 0.80, out, more.uniform(0.07, 0.16), 0.022, tint(at[2]))
        for index, path in enumerate(boughs):
            for i in range((13, 5)[level]):
                at, way = lush.along(path, 0.10 + 0.85 * (i + 0.5) / (13, 5)[level])
                out = unit(np.cross(way, around(i * 2.39996 + index)) + way * 0.3)
                lush.spike(plant.bark, at + out * 0.012, out, more.uniform(0.06, 0.14), 0.016, tint(at[2]))
    # The layers. Flat sprays close the floor and the rim; standing ones raise the uneven top.
    full = sum(p[1] * p[2] for p in THORN_PADS)
    total, long_, stand = ((720, 0.255, 0.50), (300, 0.350, 0.55), (88, 0.52, 0.60))[level]
    top = 3.44
    for index, (centre, wide, deep, thick, _leave) in enumerate(THORN_PADS):
        centre = np.array(centre)
        # Larger sprays reach farther: the layer draws in, so that the outline stays the same.
        wide, deep = wide * (1.0, 0.95, 0.88)[level], deep * (1.0, 0.94, 0.84)[level]
        count = max(4, int(round(total * wide * deep / full)))
        for i in range(count):
            spread = math.sqrt((i + 0.4) / count)
            way = around(i * 2.39996 + index)
            # The rim is lobed, never an oval.
            lobe = 1.0 + 0.16 * math.sin(3 * (i * 2.39996) + index * 1.9)
            ground = centre + way * np.array([wide, deep, 0]) * spread * lobe
            high = 1 - spread ** 2.4
            piece = "thorn_a" if more.random() < 0.55 else "thorn_b"
            long = long_ * more.uniform(0.80, 1.18)
            standing = (i * 0.618) % 1.0 < stand
            if standing:
                at = ground + UP * (thick * (0.95 * high * more.uniform(0.2, 1.0) - 0.55))
                grow = unit(UP + way * 0.55 * spread + X * 0.22 + more.normal(0, 0.14, 3))
                side = unit(np.cross(grow, around(more.uniform(0, math.tau))))
                lit = 0.38 + 0.50 * high * (at[2] - centre[2] + thick) / (2 * thick) + 0.22 * spread
            else:
                at = ground - way * long * 0.45 + UP * (thick * more.uniform(-0.75, 0.35))
                grow = unit(way + X * 0.35 + UP * more.uniform(-0.10, 0.45))
                side = lush.sideways(more, grow, 0.35)
                lit = 0.16 + 0.62 * spread
            long = min(long, (top - at[2]) / max(0.2, grow[2]) / 0.97) if grow[2] > 0.2 else long
            path = [at + grow * long * t - UP * long * (0.10 if standing else 0.22) * t * t for t in (0.0, 0.5, 1.0)]
            lush.trimmed(plant, piece, path, long * 2.0, side, more.random(), THORN_SPRAY if level == 0 else THORN_FLAT, 0.75,
                         normal=unit(way * spread * 0.8 + UP * 0.9), openness=float(np.clip(lit + more.uniform(-0.1, 0.1), 0.12, 0.93)))
        # Bare spiny twigs stand out of every layer, most of them down the wind.
        for i in range((8, 4, 1)[level]):
            way = unit(around(i * 2.39996 + index * 0.9) + X * 0.5)
            at = centre + way * np.array([wide, deep, 0]) * 0.72 + UP * thick * 0.2
            grow = unit(way + UP * more.uniform(0.35, 1.1))
            long = (0.40, 0.42, 0.50)[level] * more.uniform(0.8, 1.15)
            if grow[2] * long + at[2] > 3.5 or (index == 0 and i == 0):
                long = (3.5 - at[2]) / grow[2]
            lush.trimmed(plant, "thorn_twig", [at, at + grow * long], min((0.16, 0.17, 0.12)[level], long * 0.36), lush.upright(grow), 0.4,
                         [(0.0, 0.02, 0.98), (1.0, 0.10, 0.90)], 0.8, normal=unit(way + UP), openness=0.8)


PLANTS = {
    "poplar_banner_a": (poplar, 9.6),
    "almond_blossom_a": (almond, 1.15),
    "mullein_a": (mullein, 1.55),
    "carrot_umbel_a": (carrot, 1.2),
    "sunflower_plains_a": (sunflower, 1.45),
    "sunflower_plains_b": (sunflower_twin, 1.25),
    "sunflower_plains_c": (sunflower_spent, 1.3),
    "cornflower_a": (cornflower, 0.8),
    "thistle_globe_a": (thistle, 1.2),
    "wheat_cracked_a": (wheat, 1.25),
    "tumbleweed_a": (tumbleweed, 0.78),
    "lichen_stone_a": (lichen, 0.35),
    "thorn_a": (thorn, 3.5),
}

def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    taken = np.zeros((2048, 2048), np.uint8)
    for piece, ((x, y, w, h), _) in LAYOUT.items():
        assert x + w <= 2048 and y + h <= 2048 and not taken[y:y + h, x:x + w].any(), f"atlas overlap: {piece}"
        taken[y:y + h, x:x + w] = 1
    # The thorn pieces are laid on the finished atlas: the empty pixels round the others, filled with
    # the colour of the nearest leaf, stay as they were.
    late = ("thorn_a", "thorn_b", "thorn_twig")
    sheet, whole = paint.build({k: v for k, v in LAYOUT.items() if k not in late}), paint.build(LAYOUT)
    for name in late:
        x, y, w, h = LAYOUT[name][0]
        sheet.paste(whole.crop((x, y, x + w, y + h)), (x, y))
    sheet.save(OUT / "textures/tree_hollow_plains_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
