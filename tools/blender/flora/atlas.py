"""Painted pieces of the flora atlases: single leaves, petals, husks, whips and stems.

Every piece lives in a rectangle of one 2048 px atlas and is painted like the leaves of the trees
(tools/blender/trees/tree_textures.py): a light half, a shaded half, veins and a thin sepia edge.
Units inside a piece go from 0 to 1, x to the right and y UP (the root of a leaf is at the bottom).
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trees"))
from tree_textures import ATLAS, INK, dilate, lerp  # noqa: E402

SUPER = 3


def rgb(text):
    return tuple(int(text[i : i + 2], 16) for i in (1, 3, 5))


class Piece:
    """A canvas for one rectangle of the atlas, drawn SUPER times larger."""

    def __init__(self, width, height):
        self.w, self.h = width * SUPER, height * SUPER
        self.image = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)

    def at(self, x, y):
        return (x * self.w, (1.0 - y) * self.h)

    def shape(self, points, colour, edge=None, width=2.2):
        pts = [self.at(*p) for p in points]
        self.draw.polygon(pts, fill=colour + (255,))
        if edge:
            self.draw.line(pts + pts[:1], fill=edge + (255,), width=int(width * SUPER), joint="curve")

    def line(self, points, colour, width):
        self.draw.line([self.at(*p) for p in points], fill=colour + (255,), width=max(1, int(width * SUPER)), joint="curve")

    def disc(self, x, y, radius, colour, edge=None):
        cx, cy = self.at(x, y)
        r = radius * self.w
        self.draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour + (255,),
                          outline=edge + (255,) if edge else None, width=SUPER)


def own_tone(colour, at, much=1.0):
    """The colour of one leaf among many: it leans to blue or to yellow and is a little lighter or
    darker. It comes from the place `at`, so no other leaf moves when it changes."""
    own = np.random.default_rng([int(at[0] * 4096) + 9999, int(at[1] * 4096) + 9999])
    lean, value = float(np.clip(own.normal(0, 0.6), -1, 1)) * much, 1 + own.normal(0, 0.13) * much
    way = (0.80, 0.95, 1.12) if lean < 0 else (1.38, 1.14, 0.74)
    return tuple(int(max(0, min(255, c * value * (1 + (w - 1) * abs(lean))))) for c, w in zip(colour, way))


def edge_of(colour):
    return lerp(colour, INK, 0.62)


def blade(piece, root, angle, length, wide, colour, curl=0.0, peak=0.42, veins=True, width=2.0, steps=20):
    """A pointed leaf from `root` along `angle` (radians, 0 = right, pi/2 = up), in units of the
    piece width. `peak` is where it is widest."""
    ux, uy = math.cos(angle), math.sin(angle)
    aspect = piece.w / piece.h
    mid, left, right = [], [], []
    for i in range(steps + 1):
        t = i / steps
        body = math.sin(math.pi * t ** (math.log(0.5) / math.log(peak))) ** 0.72
        bend = curl * t * t * length
        x = ux * t * length - uy * bend
        y = uy * t * length + ux * bend
        half = body * wide * length * 0.5
        mid.append((root[0] + x, root[1] + y * aspect))
        left.append((root[0] + x - uy * half, root[1] + (y + ux * half) * aspect))
        right.append((root[0] + x + uy * half, root[1] + (y - ux * half) * aspect))
    dark = lerp(colour, (30, 44, 50), 0.26)
    piece.shape(left + mid[::-1], lerp(colour, (255, 244, 196), 0.14))
    piece.shape(right + mid[::-1], dark)
    piece.line(left + right[::-1] + left[:1], edge_of(colour), width)
    if veins:
        rib = lerp(colour, (240, 232, 190), 0.45)
        piece.line(mid[: int(steps * 0.85)], rib, width * 0.7)
        for i in range(4, steps - 3, 3):
            for side in (left, right):
                a, b = mid[i], side[min(steps, i + 3)]
                piece.line([a, (a[0] + (b[0] - a[0]) * 0.72, a[1] + (b[1] - a[1]) * 0.72)],
                           lerp(dark, rib, 0.45), width * 0.4)


def willow_whip(piece, rng, front, back, lanterns=False):
    """A hanging whip: a twig from the top with narrow leaves, silver on their backs."""
    pts = []
    sway = rng.uniform(0.6, 1.4)
    for i in range(31):
        t = i / 30
        pts.append((0.5 + 0.09 * math.sin(t * math.pi * sway + 0.4) * t, 1.0 - 0.96 * t))
    piece.line(pts, lerp(INK, (120, 112, 80), 0.55), 3.4)
    count = 34
    for k in range(count):
        t = (k + rng.uniform(0, 0.5)) / count
        x, y = pts[min(29, int(t * 30))]
        side = 1 if k % 2 else -1
        angle = -math.pi / 2 + side * rng.uniform(0.28, 0.85)
        silver = rng.random() < 0.36
        colour = lerp(back if silver else front, (210, 205, 140), rng.uniform(0, 0.22))
        length = rng.uniform(0.34, 0.50) * (1.0 - 0.25 * t)
        blade(piece, (x, y), angle, length, 0.19, colour, curl=side * rng.uniform(0.02, 0.14), width=1.6)


def round_leaf(piece, colour, vein, rng, notch=0.5, lobes=11, wave=0.035, reach=0.47):
    """A kidney leaf seen from above, the stalk enters from the bottom notch."""
    centre = (0.5, 0.5)
    pts = []
    for i in range(121):
        a = -math.pi / 2 + math.tau * i / 120
        away = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
        r = reach * (1 - notch * math.exp(-((away / 0.34) ** 2)))
        r *= 1 + wave * math.sin(a * lobes) + rng.uniform(-0.006, 0.006)
        pts.append((centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r))
    piece.shape(pts, colour, edge_of(colour), 3.0)
    heart = (0.5, 0.36)
    for i in range(3, 120, 6):
        shade = pts[i : i + 4]
        piece.shape([heart] + shade, lerp(colour, (30, 50, 44), 0.12 if i % 12 == 3 else 0.0))
    for i in range(9):
        end = pts[int(8 + 104 * i / 8)]
        bend = (heart[0] + (end[0] - heart[0]) * 0.5, heart[1] + (end[1] - heart[1]) * 0.5 + 0.035)
        tip = (heart[0] + (end[0] - heart[0]) * 0.93, heart[1] + (end[1] - heart[1]) * 0.93)
        piece.line([heart, bend, tip], vein, 4.0)
        for t in (0.45, 0.72):
            at = (bend[0] + (tip[0] - bend[0]) * t, bend[1] + (tip[1] - bend[1]) * t)
            for side in (-1, 1):
                dx, dy = tip[0] - bend[0], tip[1] - bend[1]
                piece.line([at, (at[0] + dx * 0.28 - side * dy * 0.42, at[1] + dy * 0.28 + side * dx * 0.42)],
                           lerp(vein, colour, 0.35), 1.8)
    piece.line(pts, edge_of(colour), 3.0)


def arrow_leaf(piece, colour):
    outline = [(0.5, 0.99), (0.62, 0.80), (0.74, 0.62), (0.80, 0.46), (0.93, 0.16), (0.98, 0.01),
               (0.72, 0.17), (0.56, 0.34), (0.5, 0.37), (0.44, 0.34), (0.28, 0.17), (0.02, 0.01),
               (0.07, 0.16), (0.20, 0.46), (0.26, 0.62), (0.38, 0.80)]
    piece.shape(outline, colour)
    dark = lerp(colour, (30, 44, 50), 0.22)
    piece.shape([(0.5, 0.99), (0.5, 0.37), (0.56, 0.34), (0.72, 0.17), (0.98, 0.01), (0.80, 0.46), (0.62, 0.80)], dark)
    rib = lerp(colour, (236, 236, 190), 0.55)
    heart = (0.5, 0.40)
    piece.line([(0.5, 0.37), (0.5, 0.93)], rib, 4.5)
    for end in [(0.93, 0.07), (0.07, 0.07)]:
        piece.line([heart, ((heart[0] + end[0]) / 2, 0.27), end], rib, 3.4)
    for y, x in [(0.46, 0.73), (0.56, 0.68), (0.66, 0.63)]:
        piece.line([(0.5, y - 0.06), (x, y + 0.08), (0.5 + (x - 0.5) * 0.45, 0.90)], lerp(rib, colour, 0.3), 1.8)
        piece.line([(0.5, y - 0.06), (1 - x, y + 0.08), (0.5 - (x - 0.5) * 0.45, 0.90)], lerp(rib, colour, 0.3), 1.8)
    piece.line(outline + outline[:1], edge_of(colour), 3.0)


def petal(piece, colour, base, blush=None, notch=0.0, veins=0):
    """A petal that leaves the bottom centre and fills the piece."""
    pts = []
    for i in range(41):
        t = i / 40
        a = math.pi * (1 - t)
        x = 0.5 + 0.47 * math.cos(a) * (1.0 if 0.0 < t < 1.0 else 0.4)
        y = 0.03 + 0.94 * math.sin(a) ** 0.55
        y -= notch * math.exp(-(((t - 0.5) / 0.07) ** 2))
        pts.append((x, y))
    pts = [(0.44, 0.02)] + pts[1:-1] + [(0.56, 0.02)]
    piece.shape(pts, colour)
    piece.shape([(0.44, 0.02), (0.56, 0.02), (0.72, 0.34), (0.5, 0.52), (0.28, 0.34)], lerp(colour, base, 0.55))
    if blush:
        piece.shape([(0.47, 0.02), (0.53, 0.02), (0.58, 0.40), (0.5, 0.60), (0.42, 0.40)], blush)
    for i in range(veins):
        x = 0.5 + (i - (veins - 1) / 2) * 0.13
        piece.line([(0.5, 0.04), (0.5 + (x - 0.5) * 0.7, 0.45), (x, 0.80 - abs(x - 0.5) * 0.5)],
                   lerp(colour, INK, 0.28), 1.6)
    piece.line(pts + pts[:1], edge_of(colour), 2.6)


def husk(piece, colour):
    """Seed lantern unrolled: a paper husk with ribs, darker between them."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], colour)
    for i in range(6):
        x = i / 6
        piece.shape([(x + 0.05, 0), (x + 0.085, 0.5), (x + 0.05, 1), (x + 0.015, 0.5)],
                    lerp(colour, (255, 232, 160), 0.45))
        piece.line([(x + 0.13, 0.02), (x + 0.14, 0.5), (x + 0.13, 0.98)], lerp(colour, INK, 0.45), 2.6)
        for y in np.linspace(0.14, 0.86, 7):
            piece.line([(x + 0.13, y), (x + 0.07, y + 0.05)], lerp(colour, INK, 0.25), 1.2)
    piece.shape([(0, 0), (1, 0), (1, 0.07), (0, 0.07)], lerp(colour, (100, 60, 30), 0.45))
    piece.shape([(0, 0.93), (1, 0.93), (1, 1), (0, 1)], lerp(colour, (110, 80, 40), 0.35))


def stem(piece, colour, rng, notches=0):
    """A solid bark of a stalk: long strokes of a few close tones."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], colour)
    for _ in range(46):
        x, y = rng.uniform(0, 1), rng.uniform(-0.2, 1)
        tone = lerp(colour, (240, 228, 170) if rng.random() < 0.5 else (50, 40, 30), rng.uniform(0.12, 0.34))
        piece.line([(x, y), (x + rng.uniform(-0.03, 0.03), y + rng.uniform(0.1, 0.4))], tone, 2.4)
    for i in range(notches):
        y = (i + 0.5) / notches
        piece.line([(0, y), (1, y + 0.012)], lerp(colour, INK, 0.5), 3.0)


def sprig(piece, rng, leaf_colours, twig):
    """A sprig of small leaves that grows up from the bottom centre (bog myrtle, pollard rods)."""
    piece.line([(0.5, 0.0), (0.52, 0.34), (0.49, 0.68)], twig, 4.0)
    for k in range(34):
        t = (k + rng.uniform(0, 0.6)) / 34
        y = 0.05 + 0.62 * t
        side = 1 if k % 2 else -1
        angle = math.pi / 2 - side * rng.uniform(0.30, 1.0) * (1 - 0.4 * t)
        colour = leaf_colours[rng.integers(0, len(leaf_colours))]
        blade(piece, (0.5 + 0.015 * math.sin(t * 7), y), angle, rng.uniform(0.32, 0.42), 0.28, colour,
              curl=rng.uniform(-0.08, 0.08), peak=0.6, veins=k % 3 == 0, width=1.8)


def catkin(piece, rng, colour):
    piece.line([(0.5, 0.0), (0.5, 0.95)], lerp(INK, colour, 0.4), 4.0)
    for k in range(30):
        y = 0.18 + 0.80 * k / 30
        x = 0.5 + (0.16 if k % 2 else -0.16) * (1 - 0.6 * k / 30)
        piece.disc(x, y, 0.17 * (1 - 0.5 * k / 30), lerp(colour, (220, 170, 90), rng.uniform(0, 0.5)), edge_of(colour))


def crowfoot_mat(piece, rng, greens):
    """Finely cut floating leaves seen from above, denser in the middle."""
    spots = []
    for _ in range(330):
        a, r = rng.uniform(0, math.tau), 0.38 * rng.random() ** 0.62
        r *= 1 + 0.16 * math.sin(a * 5 + 1.3) + 0.08 * math.sin(a * 11)
        spots.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r))
    for x, y in spots:
        colour = greens[rng.integers(0, len(greens))]
        turn = rng.uniform(0, math.tau)
        for k in range(5):
            blade(piece, (x, y), turn + (k - 2) * 0.62, rng.uniform(0.038, 0.062), 0.44, colour,
                  peak=0.68, veins=False, width=1.0, steps=8)


def flower_white(piece, petals=5):
    white, shade = rgb("#F4F0DC"), rgb("#C9D0C4")
    for k in range(petals):
        a = math.tau * k / petals + 0.3
        pts = [(0.5, 0.5)]
        for i in range(13):
            d = a + (i / 12 - 0.5) * math.tau / petals * 1.1
            r = 0.46 * (1 - 0.18 * abs(i / 12 - 0.5) * 2)
            pts.append((0.5 + math.cos(d) * r, 0.5 + math.sin(d) * r))
        piece.shape(pts, white, rgb("#8A7A58"), 2.0)
        piece.line([(0.5, 0.5), (0.5 + math.cos(a) * 0.3, 0.5 + math.sin(a) * 0.3)], shade, 2.0)
    piece.disc(0.5, 0.5, 0.14, rgb("#E9B52E"), rgb("#7A5A20"))


def build(layout, size=ATLAS):
    """`layout`: name -> ((x, y, w, h) in pixels from the top left, painter(piece, rng))."""
    atlas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for index, (name, ((x, y, w, h), paint)) in enumerate(layout.items()):
        piece = Piece(w, h)
        paint(piece, np.random.default_rng(300 + index))
        # A margin of one texel keeps the neighbours out of the mipmaps.
        small = piece.image.resize((w, h), Image.LANCZOS)
        atlas.paste(small, (x, y))
    return Image.fromarray(dilate(np.asarray(atlas)))
