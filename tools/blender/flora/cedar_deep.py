"""Flora of the Cedar Deep from plate 210: shadow maple, tree fern, purple foxglove, cream lily,
heart-leaf vine on a broken trunk, dark wood-sorrel, dusky bilberry, rotten log with coral fungus
and cup mushrooms, seedlings around a fallen cone. Atlas and three levels of detail each.

Trunks and the log are in the "bark" surface (painted in game with the cedar bark); everything
else, stems included, is painted in the atlas of this file and sits on the "leaves" surface.

Usage: python tools/blender/flora/cedar_deep.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_wetwood as lush  # noqa: E402
from atlas import blade, edge_of, rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import export  # noqa: E402
from tree_textures import lerp  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"
GOLDEN = 2.39996


# --- painters ------------------------------------------------------------------------------

MAPLE_SIDE = [(8, 0.76), (13, 0.80), (17, 0.62), (27, 0.50), (34, 0.69), (41, 0.68), (48, 0.90), (56, 0.68),
              (66, 0.70), (69, 0.52), (81, 0.38), (92, 0.54), (105, 0.66), (112, 0.46), (130, 0.40), (152, 0.24),
              (176, 0.05)]


def maple_leaf(piece, at, angle, size, colour, vein, rng, width=1.6, detail=True):
    """A five-lobed leaf: `at` is where the stalk meets the blade, `size` its length to the top
    tip (piece widths), `angle` the direction of that tip (pi/2 = up)."""
    aspect = piece.w / piece.h

    def place(deg, r):
        a = angle - math.radians(deg)
        r *= size
        return (at[0] + math.cos(a) * r, at[1] + math.sin(a) * r * aspect)

    right = [place(0, 1.0)] + [place(d, r * rng.uniform(0.94, 1.06)) for d, r in MAPLE_SIDE]
    left = [place(0, 1.0)] + [place(-d, r * rng.uniform(0.94, 1.06)) for d, r in MAPLE_SIDE]
    heart = place(0, 0.0)
    dark = lerp(colour, (10, 22, 34), 0.24)
    piece.shape([heart] + left, colour)
    piece.shape([heart] + right, dark)
    outline = right + left[::-1]
    piece.line(outline + outline[:1], edge_of(colour), width)
    for deg, r in [(0, 0.86), (48, 0.74), (-48, 0.74), (105, 0.50), (-105, 0.50)]:
        piece.line([heart, place(deg * 0.92, r * 0.5), place(deg, r)], vein, width * (1.1 if deg == 0 else 0.8))
        if detail:
            for t in (0.4, 0.62):
                for s in (-1, 1):
                    piece.line([place(deg, r * t), place(deg + s * 14 / max(t, 0.4) * 0.6, r * (t + 0.2))],
                               lerp(vein, colour, 0.4), width * 0.45)


def maple_cluster(piece, rng, colours, vein, count=34):
    """A pad of maple leaves seen from above, ragged at the rim."""
    leaves = []
    for i in range(count):
        far = 0.34 * math.sqrt((i + 0.4) / count)
        a = i * GOLDEN + rng.uniform(-0.3, 0.3)
        leaves.append(((0.5 + math.cos(a) * far, 0.5 + math.sin(a) * far), a + rng.uniform(-0.6, 0.6)))
    # Rim first, so the heart of the cluster lies on top.
    for k, (at, a) in enumerate(leaves[::-1]):
        size = rng.uniform(0.13, 0.17)
        at = (at[0] - math.cos(a) * size * 0.25, at[1] - math.sin(a) * size * 0.25)
        colour = colours[int(rng.integers(0, len(colours)))]
        colour = lerp(colour, (12, 24, 30), 0.22 * (1 - k / count))
        maple_leaf(piece, at, a, size, colour, lerp(colour, vein, 0.6), rng, 1.5, detail=k > count // 2)


def maple_outline(at, angle, size, rng, aspect):
    pts = []
    for sign, side in ((-1, MAPLE_SIDE), (1, MAPLE_SIDE[::-1])):
        for d, r in side:
            r *= size * rng.uniform(0.95, 1.05)
            a = angle - sign * math.radians(d)
            pts.append((at[0] + math.cos(a) * r, at[1] + math.sin(a) * r * aspect))
        if sign < 0:
            pts = [(at[0] + math.cos(angle) * size, at[1] + math.sin(angle) * size * aspect)] + pts
    return pts


def fine_maple(piece, rng, at, angle, size, colour, vein, width, shadow=0.0):
    """A maple leaf whose lobes fold along their veins. Same outline as `maple_leaf`."""
    aspect = piece.w / piece.h
    ribs = [(at[0] + math.cos(angle + math.radians(d)) * r * size, at[1] + math.sin(angle + math.radians(d)) * r * size * aspect)
            for d, r in ((0, 0.95), (48, 0.84), (-48, 0.84), (107, 0.60), (-107, 0.60))]
    lush.lobed_leaf(piece, at, maple_outline(at, angle, size, rng, aspect), ribs, colour, vein, width, 6, shadow,
                    forks=2 if size > 0.2 else 1, relief=0.20)


def maple_pad(piece, rng, colours, vein, count=22):
    """A pad of large leaves, tips outwards, the ones of the rim under the ones of the heart."""
    for k in range(count - 1, -1, -1):
        far = min(0.40, 0.36 * math.sqrt((k + 0.35) / count) + rng.uniform(-0.05, 0.06))
        a = k * GOLDEN + rng.uniform(-0.25, 0.25)
        lean = a + rng.uniform(-0.55, 0.55)
        size = rng.uniform(0.165, 0.225)
        at = (0.5 + math.cos(a) * far - math.cos(lean) * size * 0.45, 0.5 + math.sin(a) * far - math.sin(lean) * size * 0.45)
        colour = lerp(colours[int(rng.integers(0, len(colours)))], lush.COOL, 0.38 * k / count + rng.uniform(0, 0.10))
        fine_maple(piece, rng, at, lean, size, colour, lerp(colour, vein, 0.55), 1.3, 0.34)


def fine_single(piece, rng, colour, vein, stalk):
    piece.line([(0.5, 0.01), (0.52, 0.14), (0.5, 0.32)], stalk, 6.0)
    fine_maple(piece, rng, (0.5, 0.31), math.pi / 2, 0.66, colour, vein, 2.6)


def tufts(piece, rng):
    """Moss: little stars of blades over a dark mat, lit on the side of the sun."""
    spots = []
    for _ in range(330):
        a, r = rng.uniform(0, math.tau), 0.43 * rng.random() ** 0.55
        r *= 1 + 0.10 * math.sin(a * 5 + 0.7)
        spots.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r))
    for x, y in spots:
        piece.disc(x, y, 0.030, lerp(rgb("#3E5426"), lush.COOL, 0.25))
    for x, y in sorted(spots, key=lambda p: -p[1]):
        light = min(1.0, max(0.0, 0.45 + (x - 0.5) * lush.LIGHT[0] * 1.1 + (y - 0.5) * lush.LIGHT[1] * 1.1
                             + rng.uniform(-0.22, 0.22)))
        colour = lerp(rgb("#4A6229"), rgb("#A6B050"), light)
        turn = rng.uniform(0, math.tau)
        for k in range(6):
            blade(piece, (x, y), turn + k * 1.05, rng.uniform(0.028, 0.044), 0.40, lerp(colour, (30, 44, 34), 0.10 * (k % 3)),
                  peak=0.40, veins=False, width=0.6, steps=6)


def fine_lance(piece, colour, veins=7):
    """The outline of `lance_leaf` with a modelled blade."""
    aspect = piece.w / piece.h
    lush.fine_leaf(piece, (0.5, 0.01), math.pi / 2, 0.97 / aspect, 0.94 * aspect, colour, peak=0.44, veins=veins, width=2.6,
                   steps=16, shadow=0.0)


def fine_heart(piece, rng, colour, vein):
    pts = []
    for i in range(72):
        t = i / 72 * math.tau
        y = 0.028 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        yy = 0.40 - y + 0.07 * max(0.0, 1 - abs(i / 72 * 60 - 30) / 7)
        pts.append((0.5 + 0.46 * math.sin(t) ** 3 * (1 + 0.012 * math.sin(i * 1.9)), min(0.99, yy * 0.98 + 0.02)))
    ends = [(0.5, 0.94), (0.82, 0.62), (0.18, 0.62), (0.92, 0.36), (0.08, 0.36), (0.74, 0.08), (0.26, 0.08)]
    lush.lobed_leaf(piece, (0.5, 0.20), pts, ends, colour, vein, 2.8, 8, forks=3, relief=0.22)


def single_maple(piece, rng, colour, vein, stalk):
    piece.line([(0.5, 0.01), (0.52, 0.14), (0.5, 0.32)], stalk, 6.0)
    maple_leaf(piece, (0.5, 0.31), math.pi / 2, 0.66, colour, vein, rng, 3.0)


def frond(piece, rng, colour, rachis, dry=False):
    """A whole tree-fern frond: rachis, pinnae and their pinnules."""
    aspect = piece.w / piece.h
    piece.line([(0.5, 0.0), (0.5, 0.97)], rachis, 6.0)
    pairs = 23
    for i in range(pairs):
        t = 0.07 + 0.90 * i / pairs
        long = 0.50 * math.sin(math.pi * min(1.0, 0.10 + t * 0.90) ** 0.85) ** 0.8 + 0.04
        for side in (-1, 1):
            angle = math.pi / 2 - side * (1.22 - 0.45 * t) + rng.uniform(-0.05, 0.05)
            tone = lerp(colour, (196, 206, 100), 0.30 * t + rng.uniform(0, 0.10))
            if side > 0:
                tone = lerp(tone, (16, 34, 30), 0.16)
            root = (0.5, t + (0.006 if side > 0 else 0))
            ux, uy = math.cos(angle), math.sin(angle)
            # The pinna: a narrow blade with teeth of pinnules along both sides.
            for k in range(8):
                s = k / 8.5
                base = (root[0] + ux * long * s, root[1] + uy * long * s * aspect)
                for q in (-1, 1):
                    blade(piece, base, angle + q * 0.85, long * 0.20 * (1 - 0.6 * s) + 0.012, 0.46, tone,
                          peak=0.35, veins=False, width=0.9, steps=8)
            blade(piece, root, angle, long, 0.085, tone, curl=side * 0.06, veins=False, width=0.9)
            piece.line([root, (root[0] + ux * long * 0.88, root[1] + uy * long * 0.88 * aspect)],
                       lerp(tone, (220, 210, 140), 0.4), 1.6)


def fibres(piece, rng, colour):
    """Hanging hair of the fern trunk: strands, ragged at the foot, clear between them."""
    for _ in range(120):
        x = rng.uniform(0.04, 0.96)
        top, foot = rng.uniform(0.8, 1.0), rng.uniform(0.0, 0.45)
        tone = lerp(colour, (230, 190, 120) if rng.random() < 0.45 else (40, 26, 20), rng.uniform(0.1, 0.55))
        piece.line([(x, top), (x + rng.uniform(-0.05, 0.05), (top + foot) / 2), (x + rng.uniform(-0.07, 0.07), foot)],
                   tone, rng.uniform(2.0, 4.5))


def lance_leaf(piece, rng, colour, rib, stripes=False, hairy=False):
    """A long leaf that fills its piece, root at the bottom."""
    aspect = piece.w / piece.h
    blade(piece, (0.5, 0.01), math.pi / 2, 0.97 / aspect, 0.94 * aspect, colour, peak=0.42, veins=False, width=3.0,
          steps=30)
    piece.line([(0.5, 0.02), (0.5, 0.90)], rib, 7.0 if stripes else 4.5)
    if stripes:
        for s in (-1, 1):
            for off in (0.14, 0.27):
                piece.line([(0.5, 0.05), (0.5 + s * off, 0.30), (0.5 + s * off * 0.9, 0.58), (0.5 + s * 0.02, 0.93)],
                           lerp(colour, rib, 0.55), 2.6)
    else:
        def half(y):
            # The outline of `blade` above, to keep the side veins inside it.
            return 0.456 * math.sin(math.pi * min(1.0, (y - 0.01) / 0.97) ** 0.8) ** 0.72

        for y in np.linspace(0.12, 0.70, 7):
            for s in (-1, 1):
                piece.line([(0.5, y), (0.5 + s * half(y + 0.08) * 0.55, y + 0.08),
                            (0.5 + s * half(y + 0.16) * 0.82, y + 0.16)],
                           lerp(colour, rib, 0.6), 2.0)
    if hairy:
        for _ in range(160):
            x, y = rng.uniform(0.25, 0.75), rng.uniform(0.15, 0.8)
            piece.disc(x, y, 0.008, lerp(colour, (200, 214, 150), 0.4))


def heart_leaf(piece, rng, colour, vein):
    pts = []
    for i in range(61):
        t = i / 60 * math.tau
        # Heart with its tip up and the lobes around the stalk at the bottom.
        x = 0.46 * math.sin(t) ** 3
        y = 0.028 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        yy = 0.40 - y
        if i in range(24, 37):
            yy += 0.07 * (1 - abs(i - 30) / 7)
        pts.append((0.5 + x, min(0.99, yy * 0.98 + 0.02)))
    piece.shape(pts, colour)
    heart = (0.5, 0.20)
    piece.shape([heart] + pts[:31], lerp(colour, (10, 26, 30), 0.22))
    for end in [(0.5, 0.88), (0.80, 0.62), (0.20, 0.62), (0.88, 0.34), (0.12, 0.34), (0.70, 0.10), (0.30, 0.10)]:
        mid = (heart[0] + (end[0] - heart[0]) * 0.35, heart[1] + (end[1] - heart[1]) * 0.62)
        piece.line([heart, mid, end], vein, 3.0)
    piece.line(pts + pts[:1], edge_of(colour), 3.4)


def sorrel_leaf(piece, rng):
    """Three heart-shaped leaflets around the stalk, dark with a wine heart."""
    for k in range(3):
        a = math.pi / 2 + k * math.tau / 3
        ux, uy = math.cos(a), math.sin(a)
        pts = [(0.5, 0.5)]
        for i in range(29):
            d = (i / 28 - 0.5) * 2
            r = 0.47 * (1 - 0.18 * math.exp(-((d / 0.17) ** 2))) * (1 - 0.34 * abs(d) ** 4)
            ang = a + d * 0.99
            pts.append((0.5 + math.cos(ang) * r, 0.5 + math.sin(ang) * r))
        colour = lerp(rgb("#1F3A27"), rgb("#3B5C30"), rng.uniform(0, 0.5))
        piece.shape(pts, colour)
        piece.shape(pts[:15], lerp(colour, (6, 18, 20), 0.3))
        piece.shape([(0.5, 0.5), (0.5 + math.cos(a + 0.5) * 0.19, 0.5 + math.sin(a + 0.5) * 0.19),
                     (0.5 + ux * 0.27, 0.5 + uy * 0.27),
                     (0.5 + math.cos(a - 0.5) * 0.19, 0.5 + math.sin(a - 0.5) * 0.19)], rgb("#3E2530"))
        piece.line([(0.5, 0.5), (0.5 + ux * 0.36, 0.5 + uy * 0.36)], rgb("#6F8448"), 2.4)
        for s in (-1, 1):
            for t in (0.14, 0.25):
                p = (0.5 + ux * t, 0.5 + uy * t)
                piece.line([p, (p[0] + math.cos(a + s * 0.7) * 0.15, p[1] + math.sin(a + s * 0.7) * 0.15)],
                           rgb("#4F6A3C"), 1.3)
        piece.line(pts + pts[:1], rgb("#8C9A58"), 2.2)


def sorrel_flower(piece):
    for k in range(5):
        a = math.tau * k / 5 + math.pi / 2
        pts = [(0.5, 0.5)]
        for i in range(13):
            d = a + (i / 12 - 0.5) * 1.32
            r = 0.47 * (1 - 0.22 * abs(i / 12 - 0.5) ** 2 * 4) - (0.035 if i == 6 else 0)
            pts.append((0.5 + math.cos(d) * r, 0.5 + math.sin(d) * r))
        piece.shape(pts, rgb("#F4ECE4"), rgb("#9A7488"), 2.0)
        for off in (-0.22, 0.0, 0.22):
            piece.line([(0.5, 0.5), (0.5 + math.cos(a + off) * 0.34, 0.5 + math.sin(a + off) * 0.34)],
                       rgb("#C69AB6"), 1.3)
    piece.disc(0.5, 0.5, 0.10, rgb("#E5C64E"), rgb("#8A6A28"))


def fox_bell(piece, rng):
    """The bell of a foxglove unrolled: throat at the top (v = 0 is the mouth, at the bottom)."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#7E4A9E"))
    piece.shape([(0, 0.55), (1, 0.55), (1, 1), (0, 1)], rgb("#653A8C"))
    piece.shape([(0, 0), (1, 0), (1, 0.34), (0, 0.34)], rgb("#9560B0"))
    for i in range(8):
        x = i / 8 + 0.06
        piece.line([(x, 0.05), (x, 0.9)], rgb("#56307C"), 2.0)
    for _ in range(34):
        x, y = rng.uniform(0.05, 0.95), rng.uniform(0.04, 0.34)
        piece.disc(x, y, 0.035, rgb("#EBDDF0"))
        piece.disc(x, y, 0.020, rgb("#46124E"))
    piece.shape([(0, 0), (1, 0), (1, 0.05), (0, 0.05)], rgb("#C8A2D6"))
    piece.shape([(0, 0.92), (1, 0.92), (1, 1), (0, 1)], rgb("#5C6E38"))


def lily_petal(piece):
    paint.petal(piece, rgb("#F4EFCB"), rgb("#B9BE68"), veins=3)
    piece.line([(0.5, 0.04), (0.5, 0.88)], rgb("#D8D48A"), 5.0)


def moss(piece, rng):
    for _ in range(520):
        a, r = rng.uniform(0, math.tau), 0.44 * rng.random() ** 0.55
        r *= 1 + 0.10 * math.sin(a * 5 + 0.7)
        x, y = 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r
        colour = lerp(rgb("#3E5426"), rgb("#93A142"), rng.random() ** 1.6)
        piece.disc(x, y, rng.uniform(0.016, 0.034), colour, edge_of(colour) if rng.random() < 0.3 else None)


def cup_cap(piece, rng):
    """A brown cup seen from above, ring on ring."""
    rings = [(0.49, "#D9A86A"), (0.455, "#8A4A28"), (0.38, "#6E2F1C"), (0.29, "#8C3D22"), (0.19, "#6A2618"),
             (0.09, "#4A1A12")]
    for r, colour in rings:
        piece.disc(0.5, 0.5, r, rgb(colour))
    for i in range(46):
        a = i / 46 * math.tau
        piece.line([(0.5 + math.cos(a) * 0.20, 0.5 + math.sin(a) * 0.20),
                    (0.5 + math.cos(a) * 0.44, 0.5 + math.sin(a) * 0.44)], rgb("#9C5530"), 1.3)


def gradient(piece, rng, low, high, streak=30):
    for i in range(32):
        colour = lerp(low, high, (i / 31) ** 0.9)
        piece.shape([(0, i / 32), (1, i / 32), (1, (i + 1) / 32), (0, (i + 1) / 32)], colour)
    for _ in range(streak):
        x, y = rng.uniform(0, 1), rng.uniform(0, 0.85)
        colour = lerp(lerp(low, high, y), (60, 30, 20), 0.22)
        piece.line([(x, y), (x, y + rng.uniform(0.05, 0.14))], colour, 2.0)


def wood(piece, rng):
    """Broken inner wood: long splinters, pale at the tips."""
    gradient(piece, rng, rgb("#8A4A2A"), rgb("#D29A62"), 0)
    for _ in range(90):
        x, y = rng.uniform(0, 1), rng.uniform(-0.2, 0.9)
        colour = rgb("#5A2E1C") if rng.random() < 0.55 else rgb("#E2B47A")
        piece.line([(x, y), (x + rng.uniform(-0.03, 0.03), y + rng.uniform(0.15, 0.5))], colour, rng.uniform(1.5, 4))


def stone(piece, rng):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#857A66"))
    for _ in range(140):
        colour = lerp(rgb("#5E5648"), rgb("#B0A488"), rng.random())
        piece.disc(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.015, 0.06), colour)


def solid(piece, colour, light):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], colour)
    piece.disc(0.32, 0.68, 0.17, lerp(colour, light, 0.45))
    piece.disc(0.30, 0.70, 0.08, light)


def cone_scale(piece, rng):
    pts = [(0.30, 0.0), (0.70, 0.0), (0.96, 0.55), (0.82, 0.90), (0.5, 0.99), (0.18, 0.90), (0.04, 0.55)]
    piece.shape(pts, rgb("#8E5A32"))
    piece.shape([(0.30, 0.0), (0.70, 0.0), (0.78, 0.42), (0.22, 0.42)], rgb("#4E2C1C"))
    piece.shape([(0.10, 0.62), (0.5, 0.74), (0.90, 0.62), (0.80, 0.90), (0.5, 0.98), (0.20, 0.90)], rgb("#B9844E"))
    for x in (0.3, 0.5, 0.7):
        piece.line([(0.5, 0.08), (x, 0.66)], rgb("#5E361F"), 2.0)
    piece.line(pts + pts[:1], rgb("#3A2014"), 4.0)


DARK = [rgb("#1C3527"), rgb("#25422B"), rgb("#2E4C30"), rgb("#1E3A33")]
MID = [rgb("#3F5C36"), rgb("#56703C"), rgb("#6E8448"), rgb("#4A6650")]
BILBERRY = [rgb("#2C4A34"), rgb("#35563A"), rgb("#28423A"), rgb("#3E5A38")]
GOLD = [rgb("#D8C462"), rgb("#E8D478"), rgb("#BDB455"), rgb("#9DA44C")]

LAYOUT = {
    "maple_d1": ((0, 0, 384, 384), lush.matched(
        lambda p, r: maple_pad(p, r, DARK, rgb("#7C9A58")),
        lambda p, r: maple_cluster(p, r, DARK, rgb("#7C9A58")))),
    "maple_d2": ((384, 0, 384, 384), lush.matched(
        lambda p, r: maple_pad(p, r, DARK[:3] + [rgb("#35502C")], rgb("#8AA45C"), 20),
        lambda p, r: maple_cluster(p, r, DARK[:3] + [rgb("#35502C")], rgb("#8AA45C"), 28))),
    "maple_mid": ((768, 0, 384, 384), lush.matched(
        lambda p, r: maple_pad(p, r, MID, rgb("#B8C27A")),
        lambda p, r: maple_cluster(p, r, MID, rgb("#B8C27A")))),
    "maple_g1": ((1152, 0, 384, 384), lush.matched(
        lambda p, r: maple_pad(p, r, GOLD, rgb("#F6E8A0")),
        lambda p, r: maple_cluster(p, r, GOLD, rgb("#F6E8A0")))),
    "maple_g2": ((1536, 0, 384, 384), lush.matched(
        lambda p, r: maple_pad(p, r, GOLD[1:] + [MID[2]], rgb("#F6E8A0"), 20),
        lambda p, r: maple_cluster(p, r, GOLD[1:] + [MID[2]], rgb("#F6E8A0"), 28))),
    "stem_green": ((1920, 0, 128, 384), lambda p, r: paint.stem(p, rgb("#6A8440"), r)),
    "leaf_dark": ((0, 384, 256, 256), lush.matched(
        lambda p, r: fine_single(p, r, rgb("#213826"), rgb("#5E7A44"), rgb("#7A3A24")),
        lambda p, r: single_maple(p, r, rgb("#213826"), rgb("#5E7A44"), rgb("#7A3A24")))),
    "leaf_gold": ((256, 384, 256, 256), lush.matched(
        lambda p, r: fine_single(p, r, rgb("#D5C264"), rgb("#F4E8A8"), rgb("#8A5A2C")),
        lambda p, r: single_maple(p, r, rgb("#D5C264"), rgb("#F4E8A8"), rgb("#8A5A2C")))),
    "leaf_pale": ((512, 384, 256, 256), lush.matched(
        lambda p, r: fine_single(p, r, rgb("#A9B07A"), rgb("#E0DCA8"), rgb("#A04A36")),
        lambda p, r: single_maple(p, r, rgb("#A9B07A"), rgb("#E0DCA8"), rgb("#A04A36")))),
    "leaf_dead": ((768, 384, 256, 256), lush.matched(
        lambda p, r: fine_single(p, r, rgb("#8C5436"), rgb("#C08A52"), rgb("#5A3020")),
        lambda p, r: single_maple(p, r, rgb("#8C5436"), rgb("#C08A52"), rgb("#5A3020")))),
    "heart": ((1024, 384, 320, 384), lush.matched(
        lambda p, r: fine_heart(p, r, rgb("#2F5A32"), rgb("#86A652")), lambda p, r: heart_leaf(p, r, rgb("#2F5A32"), rgb("#86A652")))),
    "heart_young": ((1344, 384, 192, 256), lush.matched(
        lambda p, r: fine_heart(p, r, rgb("#4E7A34"), rgb("#B4C266")), lambda p, r: heart_leaf(p, r, rgb("#4E7A34"), rgb("#B4C266")))),
    "sorrel": ((1536, 384, 256, 256), lambda p, r: sorrel_leaf(p, r)),
    "sorrel_flower": ((1792, 384, 192, 192), lambda p, r: sorrel_flower(p)),
    "frond": ((0, 640, 384, 896), lambda p, r: frond(p, r, rgb("#3F6630"), rgb("#6A5A2A"))),
    "frond_dark": ((384, 640, 256, 896), lambda p, r: frond(p, r, rgb("#2C4C2A"), rgb("#54401F"))),
    "fox_leaf": ((640, 640, 256, 512), lambda p, r: lance_leaf(p, r, rgb("#56783A"), rgb("#B4BE72"), hairy=True)),
    "lily_leaf": ((896, 768, 192, 512), lambda p, r: lance_leaf(p, r, rgb("#41682F"), rgb("#C9C878"), stripes=True)),
    "lily_petal": ((1088, 768, 192, 384), lambda p, r: lily_petal(p)),
    "fox_bell": ((1280, 768, 192, 256), lambda p, r: fox_bell(p, r)),
    "bil_leaf": ((1472, 640, 192, 256), lush.matched(
        lambda p, r: fine_lance(p, rgb("#2C4A34")), lambda p, r: lance_leaf(p, r, rgb("#2C4A34"), rgb("#769060")))),
    "seed_leaf": ((1664, 640, 192, 256), lush.matched(
        lambda p, r: fine_lance(p, rgb("#5C8436")), lambda p, r: lance_leaf(p, r, rgb("#5C8436"), rgb("#BCC870")))),
    "scale": ((1856, 640, 192, 192), lambda p, r: cone_scale(p, r)),
    "moss": ((1280, 1024, 384, 384), lush.matched(lambda p, r: tufts(p, r), lambda p, r: moss(p, r))),
    "cap": ((1664, 896, 256, 256), lambda p, r: cup_cap(p, r)),
    "cap_under": ((1920, 896, 128, 256), lambda p, r: gradient(p, r, rgb("#E2BE88"), rgb("#A06438"), 40)),
    "coral": ((1664, 1152, 128, 512), lambda p, r: gradient(p, r, rgb("#B2421E"), rgb("#FFD08A"), 24)),
    "wood": ((1792, 1152, 256, 384), lambda p, r: wood(p, r)),
    "stem_red": ((0, 1536, 128, 512), lambda p, r: paint.stem(p, rgb("#96402E"), r)),
    "stem_pink": ((128, 1536, 128, 512), lambda p, r: paint.stem(p, rgb("#B46A70"), r)),
    "stem_brown": ((256, 1536, 128, 512), lambda p, r: paint.stem(p, rgb("#6A4426"), r)),
    "stipe": ((384, 1536, 128, 512), lambda p, r: gradient(p, r, rgb("#C79460"), rgb("#EBCB98"), 36)),
    "stone": ((512, 1536, 256, 256), lambda p, r: stone(p, r)),
    "fibre": ((768, 1536, 384, 512), lambda p, r: fibres(p, r, rgb("#8A6230"))),
    "berry": ((1152, 1536, 128, 128), lambda p, r: solid(p, rgb("#27305A"), rgb("#8C9CC8"))),
    "anther": ((1280, 1536, 64, 64), lambda p, r: solid(p, rgb("#C9741E"), rgb("#F2C45A"))),
    "seed": ((1344, 1536, 128, 128), lambda p, r: solid(p, rgb("#4A2C1A"), rgb("#A8764A"))),
    # Pieces added in the free part of the atlas: the ones above keep their place.
    "bil_sprig_a": ((1152, 1664, 384, 384), lush.matched(
        lambda p, r: lush.sprig(p, r, BILBERRY, rgb("#6A3A30"), 25, (0.27, 0.35), 0.62, 0.44, (0.30, 1.55), 0.68, tip=rgb("#4A6A3E"), loose=0.35),
        lambda p, r: lance_leaf(p, r, rgb("#2C4A34"), rgb("#769060")))),
    "bil_sprig_b": ((1536, 1664, 384, 384), lush.matched(
        lambda p, r: lush.sprig(p, r, BILBERRY[::-1], rgb("#6A3A30"), 23, (0.28, 0.36), 0.60, 0.44, (0.40, 1.65), 0.66, loose=0.35,
                                droop=0.06), lambda p, r: lance_leaf(p, r, rgb("#2C4A34"), rgb("#769060")))),
}


# --- geometry helpers ----------------------------------------------------------------------

def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def card(plant, piece, centre, along, across, length, width, tone, normal, openness, share, fold=0.0, droop=0.0):
    """A leaf or cluster centred on `centre`: 4 tris, or 8 when folded."""
    path = [centre + along * length * (t - 0.5) - UP * droop * length * (2 * t - 1) ** 2 * (t > 0.5) for t in (0, 0.5, 1)]
    plant.strip(piece, path, [width] * 3, across, tone, share=share, fold=fold, normal=normal, openness=openness)


def leaf(plant, piece, root, out, length, width, lift, droop, tone, steps=3, fold=0.0, share=0.4, openness=None,
         normal=None):
    """A leaf that leaves `root` towards `out` (horizontal), climbing by `lift` and drooping."""
    path = [root + out * length * t + UP * length * (lift * t - droop * t * t) for t in np.linspace(0, 1, steps + 1)]
    side = np.cross(UP, out)
    plant.strip(piece, path, [width] * (steps + 1), side, tone, share=share, fold=fold,
                normal=UP if normal is None else normal, openness=openness)


def loft(plant, piece, rows, centres, tone, share=0.4, openness=None, vs=None):
    """A surface of rings (each closed: first point repeated) with normals out of `centres`."""
    normals = [[unit(p - c) for p in row] for row, c in zip(rows, centres)]
    n = len(rows)
    uvs = [[(j / (len(row) - 1), vs[i] if vs else i / (n - 1)) for j in range(len(row))] for i, row in enumerate(rows)]
    plant.grid(piece, rows, normals, uvs, tone, share, openness)


def blob(plant, piece, centre, radius, sides, rings, tone, scale=(1, 1, 1), axis=UP, share=0.3, openness=0.85,
         rough=0.0, rng=None):
    """A closed ball (berry, seed, stone, cone core), squashed by `scale` along the axis."""
    axis = unit(axis)
    a, b = side_axes(axis)
    rows, centres = [], []
    for i in range(rings + 1):
        lat = -math.pi / 2 + math.pi * i / rings
        row = []
        for j in range(sides):
            lon = math.tau * j / sides
            d = a * math.cos(lat) * math.cos(lon) * scale[0] + b * math.cos(lat) * math.sin(lon) * scale[1] \
                + axis * math.sin(lat) * scale[2]
            bump = 1 + (rng.uniform(-rough, rough) if rough and 0 < i < rings else 0)
            row.append(centre + d * radius * bump)
        row.append(row[0])
        rows.append(row)
        centres.append(centre)
    loft(plant, piece, rows, centres, tone, share, openness)


def cupped(plant, piece, centre, axis, turn, size, cup, cells, tone, share=0.0, openness=0.8):
    """A square sheet of `cells` x `cells` quads bent into a saucer (`cup` < 0: a dome). The alpha
    of the painting cuts its outline, at a fraction of the triangles of a polar disc."""
    axis = unit(axis)
    a, b = side_axes(axis)
    e1, e2 = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    points, normals, uvs = [], [], []
    for i in range(cells + 1):
        v = i / cells * 2 - 1
        row, nrow, urow = [], [], []
        for j in range(cells + 1):
            u = j / cells * 2 - 1
            flat = (e1 * u + e2 * v) * size
            row.append(centre + flat + axis * cup * (u * u + v * v - 0.7))
            nrow.append(unit(axis - (e1 * u + e2 * v) * (2 * cup / size) * 0.5))
            urow.append(((u + 1) / 2, (v + 1) / 2))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def moss_pad(plant, centre, axis, radius, tone, turn, openness=0.8):
    """A cushion of moss: a low dome that wears the painted mat."""
    cupped(plant, "moss", centre, axis, turn, radius * 1.05, -radius * 0.22, (3, 2, 1)[plant.level], tone,
           openness=openness)


def bark_tube(plant, points, radii, sides, trunk=False, skip=None):
    tube(plant.bark, {"p": np.asarray(points, float), "r": np.asarray(radii, float), "trunk": trunk},
         sides, (1 + plant.level) if skip is None else skip, plant.height, None)


# --- shadow maple --------------------------------------------------------------------------

# Masses of the crown from the plate: centre (x across the plate, y depth, z), radii, tint.
# tint 0 = shadow leaves, 1 = half lit, 2 = gold of the top.
TIERS = [
    ((1.7, 0.1, 11.15), (2.5, 2.3, 0.85), 2),
    ((-0.7, -0.5, 10.1), (1.9, 1.7, 0.65), 2),
    ((3.6, 0.5, 9.7), (1.9, 1.7, 0.65), 2),
    ((1.0, 1.9, 9.6), (1.9, 1.7, 0.65), 1),
    ((-1.9, 0.2, 7.85), (2.4, 2.1, 0.70), 0),
    ((3.9, -0.3, 7.65), (2.4, 2.1, 0.70), 0),
    ((0.9, 2.6, 7.7), (2.2, 1.9, 0.70), 1),
    ((1.6, -1.7, 8.5), (1.6, 1.4, 0.55), 0),
    ((-1.9, -0.6, 5.85), (2.0, 1.8, 0.62), 0),
    ((3.6, 0.7, 5.65), (2.2, 1.9, 0.65), 0),
    ((0.3, 2.5, 5.5), (1.7, 1.5, 0.55), 0),
    ((1.0, -2.3, 6.5), (1.4, 1.2, 0.50), 0),
    ((0.4, -0.3, 11.9), (1.3, 1.3, 0.55), 2),
]


def maple_fillers():
    """Dark clouds in the heart of the crown, around the bole and over the inner half of the limbs:
    the wood shows in windows and not from end to end."""
    bole = [(6.75, 0.30), (7.6, 0.40), (8.5, 0.55), (9.4, 1.10), (10.2, 1.55)]
    out = [(np.array([x, 0.05, z]) + np.array([math.cos(a), math.sin(a), 0]) * 0.95 + UP * 0.18 * math.sin(a * 3), 0.80)
           for i, (z, x) in enumerate(bole) for a in [i * 1.1 + k * math.tau / 3 for k in range(3)]]
    # A low ring that hangs in front of the fork, whatever side the eye comes from.
    out += [(np.array([1.1 + math.cos(a) * 1.25, 0.0 + math.sin(a) * 1.25, 5.75 + 0.25 * math.sin(a * 2)]), 0.80)
            for a in [0.5 + k * math.tau / 5 for k in range(5)]]
    return out


def maple_clouds(plant, crown, boughs):
    """The leaves: every tier is a ring of lumps around a higher one, and a lump is a ball of shingled
    pads, tips down. The light is that of the lumps, so the crown reads as thick clouds."""
    rng = np.random.default_rng(1012)
    level = plant.level
    pieces = [["maple_d1", "maple_d2"], ["maple_mid", "maple_d1", "maple_mid"], ["maple_g1", "maple_g2"]]
    lumps = []
    for index, (centre, radii_, tint) in enumerate(TIERS):
        centre, (rx, ry, rz) = np.array(centre, float), radii_
        if index == 12:
            # The top sits on the tier below it instead of floating over it.
            centre = centre + np.array([0.35, 0.10, -0.42])
        many = 3 if index == 12 else 6 if rx > 1.85 else 5
        if tint == 2:
            rx, ry = rx * 0.94, ry * 0.94
        size = np.array([rx, ry, rz])
        lumps.append((centre + UP * rz * 0.42, size * np.array([0.50, 0.50, 0.72]), tint, centre, size, index))
        for k in range(many):
            a = k * math.tau / many + index * 0.9 + rng.uniform(-0.2, 0.2)
            far = rng.uniform(0.60, 0.72)
            at = centre + np.array([math.cos(a) * rx, math.sin(a) * ry, 0]) * far + UP * rng.uniform(-0.28, 0.16) * rz
            lumps.append((at, size * np.array([0.42, 0.42, 0.80]) * rng.uniform(0.88, 1.10), tint, centre, size, index))
    for index, (centre, r) in enumerate(maple_fillers()):
        lumps.append((centre, np.array([r, r, r * 0.62]), 0 if centre[2] < 10 else 1, centre, np.array([r, r, r * 0.62]) * 1.6,
                      index + 20))
    for index, (points, high) in enumerate(boughs):
        # Dark sprays under the limbs and around the fork: from below they stand before the wood.
        if high < 9.0:
            for k in (2, 4):
                p = points[k] - UP * 0.16
                r = np.array([0.62, 0.62, 0.42])
                lumps.append((p, r, 0, p, r * 2.0, 60 + index))
    count, wide, bend = ((8, 0.95, 3), (5, 1.17, 3), (3, 1.435, 2))[level]
    for number, (at, r, tint, centre, size, index) in enumerate(lumps):
        for i in range(count if tint < 2 else count + 1) if index < 20 else range((5, 3, 2)[level] if index < 60 else (4, 2, 1)[level]):
            # Golden spiral from the top of the ball to a little under its waist.
            high = 1.0 - 1.42 * (i + 0.5) / ((count if tint < 2 else count + 1) if index < 20 else (5, 3, 2)[level] if index < 60 else (4, 2, 1)[level])
            a = i * GOLDEN + number * 1.7 + rng.uniform(-0.3, 0.3)
            if index >= 60:
                high = 0.30 - 0.80 * i / 3
            flat = math.sqrt(max(0.0, 1 - high * high))
            d = np.array([math.cos(a) * flat, math.sin(a) * flat, high])
            p = at + d * r * rng.uniform(0.86, 1.06)
            away = unit((p - centre) * np.array([1, 1, 0]) + around(a) * 0.35)
            n = unit(d / r * 0.55 + away * 0.25 + UP * 0.30)
            # The pad lies on the ball, its tip lifted a little off it.
            down = unit(away - n * np.dot(away, n) - UP * 0.12)
            across = unit(np.cross(n, down) + UP * rng.uniform(-0.25, 0.25))
            card_size = rng.uniform(0.84, 1.10) * wide
            piece = pieces[tint][int(rng.integers(0, len(pieces[tint])))]
            if tint == 0 and high > 0.15 and rng.random() < 0.75:
                piece = "maple_mid"
            if tint == 2 and high < -0.25:
                piece = "maple_mid"
            spread = min(1.0, float(np.linalg.norm((p - centre)[:2] / size[:2])))
            openness = 0.67 + 0.30 * max(0.0, high) + 0.30 * spread + (0.14 if tint == 2 else 0) - (0.22 if high < 0 else 0)                 - (0.22 if index >= 20 else 0)

            def mass(_, n=n, p=p, centre=centre, size=size):
                return unit(n * 0.7 + unit((p - centre) / size) * 0.35 + unit(p - crown) * 0.35)

            path = [p + down * card_size * (t - 0.5) - UP * 0.16 * card_size * max(0.0, 2 * t - 1) ** 2
                    + n * 0.05 * card_size * math.sin(math.pi * t) for t in np.linspace(0, 1, bend)]
            lush.ribbon(plant, piece, path, [card_size] * bend, across, rng.random(), mass, openness, share=0.75,
                        fold=0.07 if level == 0 else 0.0, twist=rng.uniform(-0.3, 0.3))
        # Large single leaves that break the edge of the lump.
        if level == 0 and index < 20:
            single = ("leaf_dark", "leaf_dark", "leaf_gold")[tint]
            for i in range(3):
                a = i * 2.09 + number + rng.uniform(-0.5, 0.5)
                d = around(a)
                p = at + d * r * rng.uniform(0.90, 1.04) + UP * rng.uniform(-0.7, -0.15) * r[2]
                along = unit(d - UP * rng.uniform(0.1, 0.8))
                card(plant, single if (i + number) % 5 else "leaf_pale", p, along, unit(np.cross(UP, d) + UP * rng.uniform(-0.3, 0.3)),
                     0.32, 0.32, rng.random(), unit(d * 0.6 + UP), 0.8, 0.75, droop=0.10)


def maple(plant, _):
    rng = np.random.default_rng(12)
    level = plant.level
    spine = np.array([(0, 0, -0.2), (0.02, 0, 0.5), (0.08, 0.02, 1.3), (0.28, 0.04, 2.3), (0.90, 0.02, 3.5),
                      (1.28, -0.02, 4.8), (0.98, -0.02, 6.2), (0.42, 0.04, 7.3), (0.40, 0.08, 8.3),
                      (1.10, 0.10, 9.3), (1.60, 0.10, 10.3), (1.72, 0.10, 11.1)])
    z = np.linspace(-0.2, 11.1, (34, 18, 9)[level])
    core = np.stack([np.interp(z, spine[:, 2], spine[:, 0]), np.interp(z, spine[:, 2], spine[:, 1]), z], 1)
    thick = np.interp(z, [-0.2, 0.6, 2.0, 4.8, 7.0, 9.0, 11.1], [0.88, 0.72, 0.55, 0.46, 0.35, 0.23, 0.05])
    bark_tube(plant, core, thick * (0.90 if level < 2 else 1.1), (14, 10, 6)[level], trunk=True, skip=1)
    # Strands that wind around the bole: the twist of the old trunk.
    if level < 2:
        for k in range(4):
            top = (0.86, 0.66, 0.97, 0.56)[k]
            n = int(len(z) * top)
            points, radii = [], []
            for i in range(n):
                t = i / (len(z) - 1)
                a = k * math.tau / 4 + t * 9.0
                out = thick[i] * (0.66 - 0.30 * max(0.0, (i / n) - 0.8) / 0.2)
                flare = 1 + 1.3 * math.exp(-max(z[i], 0) / 0.55)
                points.append(core[i] + around(a) * out * flare)
                radii.append(thick[i] * 0.45)
            bark_tube(plant, points, radii, (5, 4)[level], skip=1)
    # Roots that grip the ground.
    for i in range(9):
        way = around(math.tau * i / 9 + rng.uniform(-0.25, 0.25))
        far = rng.uniform(1.3, 2.5) * (1.0 if i % 3 else 1.1)
        bend = np.cross(UP, way) * rng.uniform(-0.35, 0.35)
        root = [way * 0.25 + UP * rng.uniform(0.8, 1.35), way * far * 0.32 + UP * 0.42 + bend * 0.3,
                way * far * 0.62 + UP * 0.17 + bend, way * far * 0.85 + UP * 0.07 + bend * 0.5,
                way * far - UP * 0.12]
        if level == 2 and i % 2:
            continue
        bark_tube(plant, root, [0.33, 0.25, 0.16, 0.10, 0.03], (6, 5, 3)[level], skip=1 + (level == 2))
    crown = np.array([1.2, 0.1, 8.2])
    boughs = []
    # Limbs: each tier has its own, leaving the bole well below it and reaching up and out.
    for index, (centre, radii_, tint) in enumerate(TIERS):
        centre = np.array(centre, float)
        zs = min(10.6, max(2.6, centre[2] - rng.uniform(1.3, 2.0)))
        start = np.array([np.interp(zs, spine[:, 2], spine[:, 0]), np.interp(zs, spine[:, 2], spine[:, 1]), zs])
        end = centre - UP * radii_[2] * 0.3
        flat = (end - start) * np.array([1, 1, 0])
        r0 = float(np.interp(zs, z, thick)) * 0.52
        points, lr = reach_for(rng, start, unit(unit(flat) + UP * 0.35), end, r0, 0.035, 0.16, 8)
        if level < 2 or index < 10:
            bark_tube(plant, points, lr, (7, 5, 3)[level], skip=(1, 2, 4)[level])
        boughs.append((points, centre[2]))
        # Forks that spread through the tier and show under it.
        if level < 2:
            for k in range((4, 2)[level]):
                a = k * GOLDEN + index
                tip = centre + np.array([math.cos(a) * radii_[0], math.sin(a) * radii_[1], 0]) * 0.68 \
                    + UP * rng.uniform(-0.1, 0.2)
                at = 4 + k % 3
                twig, tr = reach_for(rng, points[at], unit(points[at + 1] - points[at]), tip, lr[at] * 0.6, 0.012,
                                     0.22, 5)
                bark_tube(plant, twig, tr, (4, 3)[level], skip=(1, 2)[level])
    maple_clouds(plant, crown, boughs)
    # The foot of the tree: moss on the roots, ferns, fallen leaves.
    if level < 2:
        for i in range((16, 7)[level]):
            a = i * GOLDEN
            far = 0.6 + 1.3 * ((i * 0.37) % 1)
            moss_pad(plant, around(a) * far + UP * max(0.05, 0.42 - far * 0.18), UP + around(a) * 0.6,
                     rng.uniform(0.28, 0.55), rng.random(), a)
        for i in range((7, 4)[level]):
            base = around(i * math.tau / 7 + 0.9) * rng.uniform(1.4, 2.0)
            for k in range((5, 3)[level]):
                out = around(k * GOLDEN + i)
                leaf(plant, "frond", base, out, rng.uniform(0.45, 0.8), 0.26, 1.2, 0.85, rng.random(),
                     steps=(4, 2)[level], share=0.15, openness=0.6)
        for i in range((30, 12)[level]):
            a = rng.uniform(0, math.tau)
            at = around(a) * rng.uniform(1.1, 3.0) + UP * rng.uniform(0.012, 0.05)
            d = around(rng.uniform(0, 6.3))
            card(plant, ("leaf_dead", "leaf_pale", "leaf_dark")[i % 3], at, d, np.cross(UP, d), 0.30, 0.30,
                 rng.random(), UP, 0.8, 0.0)


# --- tree fern -----------------------------------------------------------------------------

def treefern(plant, _):
    rng = np.random.default_rng(22)
    level = plant.level
    trunk = np.array([(0, 0, -0.15), (0.0, 0, 0.35), (0.02, 0.0, 0.9), (0.05, 0.01, 1.5), (0.05, 0.01, 2.1),
                      (0.03, 0.0, 2.65)])
    bark_tube(plant, trunk, [0.24, 0.21, 0.18, 0.175, 0.19, 0.23], (16, 9, 5)[level], trunk=True, skip=1 + level)
    top = np.array([0.03, 0.0, 2.68])
    blob(plant, "stem_brown", top, 0.26, (10, 7, 5)[level], (6, 4, 3)[level], 0.5, scale=(1, 1, 1.25),
         rough=0.18, rng=rng)
    # The beard of old fibres down the trunk.
    for i in range((44, 20, 8)[level]):
        total = (44, 20, 8)[level]
        a = i * GOLDEN
        high = 1.0 + 1.75 * (i + 0.5) / total
        way = around(a)
        length = rng.uniform(0.6, 1.0)
        path = [way * 0.21 + UP * high, way * 0.24 + UP * (high - length * 0.5), way * 0.25 + UP * (high - length)]
        plant.strip("fibre", path, [(0.17, 0.27, 0.48)[level]] * 3, np.cross(UP, way), rng.random(), share=0.1,
                    normal=way, openness=0.7)
    crown = top + UP * 0.12
    total = (26, 17, 10)[level]
    for i in range(total):
        a = i * GOLDEN
        way = around(a + rng.uniform(-0.15, 0.15))
        rank = i / total
        # Young fronds stand up, the old ones hang.
        lift = 1.25 - 1.0 * rank + rng.uniform(-0.1, 0.1)
        droop = 0.95 - 0.10 * rank
        length = rng.uniform(2.1, 2.55) * (0.82 + 0.18 * min(1.0, rank * 2.5))
        steps = (9, 5, 3)[level]
        path = [crown + way * 0.10 + way * length * 0.93 * t + UP * length * (lift * t - droop * t * t)
                for t in np.linspace(0, 1, steps + 1)]
        wide = 0.74 * (1.0, 1.15, 1.45)[level]
        plant.strip("frond" if i % 3 else "frond_dark", path, [wide] * (steps + 1), np.cross(UP, way), rng.random(),
                    share=0.55, fold=0.10 if level == 0 else 0.0, normal=unit(UP + way * 0.25),
                    openness=0.9 - 0.45 * rank)
    # Fiddleheads that unroll in the heart of the crown.
    if level < 2:
        for k in range(4):
            way = around(k * 1.7 + 0.5)
            high = 0.55 + 0.12 * k
            pts = [crown, crown + way * 0.08 + UP * high * 0.6, crown + way * 0.14 + UP * high]
            centre = crown + way * 0.25 + UP * high
            turns = (14, 8)[level]
            for j in range(1, turns + 1):
                t = j / turns
                ang = math.pi - t * math.pi * 3.0
                r = 0.11 * (1 - 0.75 * t)
                pts.append(centre + way * math.cos(ang) * r + UP * math.sin(ang) * r)
            radii = np.linspace(0.035, 0.012, len(pts))
            plant.stalk("stem_green" if k % 2 else "stem_brown", pts, radii, (5, 3)[level], 0.5, share=0.55)
    # Moss skirt at the foot and young ferns around it.
    for i in range((8, 5, 3)[level]):
        a = i * GOLDEN
        moss_pad(plant, around(a) * 0.30 + UP * 0.12, UP * 0.7 + around(a), 0.28, rng.random(), a)
    for i in range((12, 6, 0)[level]):
        way = around(i * GOLDEN)
        leaf(plant, "frond_dark", way * 0.30, way, rng.uniform(0.3, 0.55), 0.18, 1.0, 0.8, rng.random(),
             steps=(3, 2)[level], share=0.15, openness=0.6)


# --- purple foxglove -----------------------------------------------------------------------

def bell(plant, root, way, length, radius, tone):
    """One hanging flower: out from the stem, then down, flaring to its mouth."""
    level = plant.level
    if level == 2:
        path = [root, root + way * length * 0.5 - UP * length * 0.25, root + way * length * 0.75 - UP * length * 0.9]
        plant.strip("fox_bell", path[::-1], [radius * 2.6, radius * 2.0, radius * 0.7], np.cross(UP, way), tone,
                    share=0.6, normal=unit(way + UP * 0.3), openness=0.85)
        return
    rows_t = [(0.0, 0.20), (0.22, 0.70), (0.62, 0.92), (1.0, 1.38)] if level == 0 else [(0.0, 0.25), (0.55, 0.9),
                                                                                         (1.0, 1.3)]
    sides = (6, 4)[level]
    rows, centres = [], []
    for t, r in rows_t:
        centre = root + way * length * (0.85 * t - 0.30 * t * t) - UP * length * 0.92 * t ** 1.5
        along = unit(way * (0.85 - 0.6 * t) - UP * 1.38 * max(t, 0.05) ** 0.5)
        a = unit(np.cross(along, np.cross(UP, way)))
        b = np.cross(along, a)
        row = [centre + (a * math.cos(math.tau * j / sides) + b * math.sin(math.tau * j / sides)) * radius * r
               for j in range(sides)]
        row.append(row[0])
        rows.append(row)
        centres.append(centre)
    loft(plant, "fox_bell", rows, centres, tone, 0.6, 0.88, vs=[1.0 - t for t, _ in rows_t])


def foxglove(plant, _):
    rng = np.random.default_rng(32)
    level = plant.level
    spikes = [(np.array([0.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]), 1.75, 19),
              (np.array([-0.05, 0.05, 0.0]), np.array([-0.34, 0.08, 1.0]), 1.25, 11),
              (np.array([0.05, -0.04, 0.0]), np.array([0.30, -0.10, 1.0]), 1.28, 12)]
    for s, (foot, lean, tall, count) in enumerate(spikes):
        lean = lean / lean[2]

        def on_stem(t, lean=lean, foot=foot, tall=tall):
            return foot + (lean * t ** 1.4 * np.array([1, 1, 0]) + UP * t) * tall

        steps = (6, 4, 2)[level]
        path = [on_stem(t) for t in np.linspace(0, 1, steps + 1)]
        plant.stalk("stem_green", path, np.linspace(0.019, 0.004, steps + 1) * (1, 1.2, 1.6)[level], (5, 3, 3)[level], 0.5)
        keep = (1, 2, 2)[level]
        for i in range(count):
            t = 0.42 + 0.46 * i / count
            a = i * GOLDEN + s * 2.0
            size = (1.0 - 0.45 * i / count) * (1.0, 1.05, 1.3)[level]
            tone = rng.random()
            if i % keep:
                continue
            way = around(a)
            root = on_stem(t)
            bell(plant, root + way * 0.028 + UP * 0.012, way, 0.135 * size * (1, 1.2, 1.2)[level], 0.037 * size * (1, 1.25, 1.2)[level], tone)
        # Buds up to the point of the spike.
        buds = (9, 4, 2)[level]
        for i in range(buds):
            t = 0.88 + 0.12 * i / buds
            a = i * GOLDEN
            at = on_stem(t) + around(a) * 0.028 * (1 - 0.7 * i / buds) - UP * 0.008
            size = 0.022 * (1 - 0.55 * i / buds) * (1, 1.3, 2.0)[level]
            blob(plant, "fox_bell" if i < buds * 0.45 else "stem_green", at, size, (4, 4, 3)[level], 2, rng.random(),
                 scale=(0.75, 0.75, 1.3), axis=unit(UP + around(a) * 0.6), share=0.6)
        # Small leaves up the stem.
        for i in range((4, 2, 0)[level]):
            t = 0.12 + 0.26 * i / 5
            way = around(i * GOLDEN + s)
            leaf(plant, "fox_leaf", on_stem(t), way, 0.24 - 0.02 * i, 0.085, 0.9, 0.55, rng.random(),
                 steps=(2, 1, 1)[level], openness=0.65)
    total = (14, 9, 6)[level]
    for i in range(total):
        way = around(i * GOLDEN)
        length = rng.uniform(0.38, 0.58) * (1.0 if i % 3 else 0.75)
        leaf(plant, "fox_leaf", way * 0.03 + UP * rng.uniform(0.02, 0.16), way, length,
             length * 0.34 * (1, 1.1, 1.4)[level], rng.uniform(0.55, 1.0), 0.75, rng.random(), steps=(4, 2, 1)[level],
             fold=0.02 if level == 0 else 0.0, share=0.3)
    for i in range((3, 1, 0)[level]):
        moss_pad(plant, around(i * 2.1) * 0.12 + UP * 0.02, UP, 0.17, rng.random(), i)


# --- cream lily ----------------------------------------------------------------------------

def lily_head(plant, top, axis, size, turn, rng):
    level = plant.level
    a, b = side_axes(axis)
    steps = (6, 3, 2)[level]
    for k in range(6):
        ang = turn + k * math.tau / 6
        out = a * math.cos(ang) + b * math.sin(ang)
        inner = k % 2
        length = size * (1.0 if inner else 1.08)
        path = [top + out * length * (0.92 * t) + axis * (length * (0.75 * t - 0.62 * t ** 3) + 0.006 * inner)
                for t in np.linspace(0, 1, steps + 1)]
        widths = [length * (0.12 + 0.34 * math.sin(math.pi * min(1.0, 0.1 + 0.9 * t) ** 0.9) ** 0.8)
                  * (1.1 if inner else 0.92) for t in np.linspace(0, 1, steps + 1)]
        plant.strip("lily_petal", path, widths, np.cross(axis, out), 0.45 + 0.1 * inner, share=0.6,
                    fold=0.018 if level == 0 else 0.0, normal=unit(axis - out * 0.3), openness=0.95)
    if level < 2:
        for k in range((6, 3)[level]):
            ang = turn + k * math.tau / (6, 3)[level] + 0.5
            out = a * math.cos(ang) + b * math.sin(ang)
            tip = top + out * size * 0.26 + axis * size * 0.72
            plant.stalk("stem_green", [top, top + out * size * 0.08 + axis * size * 0.45, tip], [0.004, 0.003, 0.003],
                        3, 0.8, share=0.6)
            blob(plant, "anther", tip, 0.012, 4, 2, 0.5, scale=(0.7, 0.7, 1.6), axis=out, share=0.6)


def lily(plant, _):
    rng = np.random.default_rng(42)
    level = plant.level
    spine = [np.array([0.0, 0.0, -0.02]), np.array([0.02, 0.0, 0.40]), np.array([0.0, 0.01, 0.82]),
             np.array([-0.02, 0.0, 1.18]), np.array([0.0, -0.04, 1.34])]
    plant.stalk("stem_green", spine, [0.022, 0.018, 0.015, 0.012, 0.012], (7, 4, 3)[level], 0.5)
    lily_head(plant, spine[-1], unit(np.array([0.05, -0.55, 0.83])), 0.24, 0.3, rng)
    # A closed bud on a short stalk under the flower.
    tip = np.array([0.13, 0.03, 1.22])
    plant.stalk("stem_green", [spine[2] + UP * 0.2, np.array([0.09, 0.02, 1.12]), tip], [0.008, 0.007, 0.006],
                (4, 3, 3)[level], 0.5)
    blob(plant, "lily_petal", tip + UP * 0.05, 0.028, (6, 5, 3)[level], (4, 3, 2)[level], 0.5, scale=(1, 1, 2.3),
         axis=unit(np.array([0.3, 0.05, 1])), share=0.6)
    total = (19, 13, 7)[level]
    for i in range(total):
        t = i / total
        high = 0.08 + 0.92 * t
        way = around(i * GOLDEN)
        root = np.array([np.interp(high, [p[2] for p in spine], [p[0] for p in spine]), 0.0, high])
        length = 0.42 * (1 - 0.45 * t) * rng.uniform(0.85, 1.1)
        leaf(plant, "lily_leaf", root, way, length, length * 0.27 * (1, 1.25, 1.7)[level], 0.95 - 0.1 * t, 0.62,
             rng.random(), steps=(6, 3, 2)[level], fold=0.016 if level == 0 else 0.0, share=0.5,
             openness=0.55 + 0.4 * t)
    for i in range((9, 5, 3)[level]):
        way = around(i * GOLDEN + 1)
        leaf(plant, "lily_leaf", way * 0.02, way, rng.uniform(0.25, 0.38), 0.09, 0.8, 0.75, rng.random(),
             steps=(3, 2, 1)[level], openness=0.55)
    for i in range((3, 2, 0)[level]):
        moss_pad(plant, around(i * 2.1 + 1) * 0.1 + UP * 0.015, UP, 0.15, rng.random(), i)


# --- heart-leaf vine on a broken trunk -----------------------------------------------------

def vine(plant, _):
    rng = np.random.default_rng(52)
    level = plant.level
    spine = np.array([(0, 0, -0.15), (0.0, 0, 0.35), (0.04, 0, 0.9), (0.07, 0.01, 1.5), (0.10, 0.02, 2.1),
                      (0.12, 0.02, 2.55)])
    radius = [0.31, 0.26, 0.23, 0.215, 0.20, 0.17]
    bark_tube(plant, spine, radius, (16, 9, 5)[level], trunk=True, skip=1 + (level == 2))
    top = spine[-1]
    # The broken top: splinters of pale wood, the tallest on one side.
    total = (16, 10, 6)[level]
    for i in range(total):
        a = i * math.tau / total + rng.uniform(-0.2, 0.2)
        way = around(a)
        tall = 0.16 + 0.55 * max(0.0, math.cos(a - 0.4)) ** 2 + rng.uniform(-0.06, 0.14)
        foot = top + way * 0.135 - UP * 0.22
        path = [foot, foot + UP * (0.22 + tall * 0.55) - way * 0.015, foot + UP * (0.22 + tall) - way * 0.05]
        wide = math.tau * 0.17 / total * 1.5
        plant.strip("wood", path, [wide, wide * 0.6, 0.006], np.cross(UP, way), rng.random(), share=0.0,
                    normal=way, openness=0.9)
    blob(plant, "wood", top - UP * 0.02, 0.165, (10, 8, 6)[level], 2, 0.4, scale=(1, 1, 0.3), share=0.0)

    def surface(z, a, off):
        r = float(np.interp(z, spine[:, 2], radius))
        c = np.array([np.interp(z, spine[:, 2], spine[:, 0]), np.interp(z, spine[:, 2], spine[:, 1]), z])
        return c + around(a) * (r + off)

    for k, (phase, turns, high) in enumerate([(0.0, 1.7, 2.45), (2.8, -1.3, 2.05), (4.4, 1.0, 1.35)]):
        steps = (22, 12, 6)[level]

        def on_vine(t, phase=phase, turns=turns, high=high):
            return surface(0.05 + high * t, phase + turns * math.tau * t, 0.028)

        path = [on_vine(t) for t in np.linspace(0, 1, steps + 1)]
        plant.stalk("stem_red", path, np.linspace(0.028, 0.008, steps + 1) * (1, 1.1, 1.4)[level], (4, 3, 3)[level],
                    0.5, share=0.1)
        leaves = (27, 20, 13)[k]
        for i in range(leaves):
            t = (i + rng.uniform(0.1, 0.9)) / leaves
            size = rng.uniform(0.30, 0.46) * (1.0 - 0.38 * t)
            spin = rng.uniform(-0.9, 0.9)
            tone = rng.random()
            if (level == 1 and i % 2) or (level == 2 and i % 5):
                continue
            at = on_vine(t)
            a = math.atan2(at[1], at[0]) + spin
            way = around(a)
            stalk_end = at + way * 0.10 + UP * 0.05
            if level == 0:
                plant.stalk("stem_red", [at, stalk_end], [0.007, 0.005], 3, 0.5,
                            share=0.15)
            size *= (1.0, 1.35, 2.0)[level]
            # The blade hangs, tip down, turned outwards.
            along = unit(way * 0.55 - UP * 0.85 + np.cross(UP, way) * rng.uniform(-0.45, 0.45))
            steps_l = (3, 2, 1)[level]
            path_l = [stalk_end + along * size * s + way * size * 0.20 * math.sin(math.pi * s) for s in
                      np.linspace(0, 1, steps_l + 1)]
            plant.strip("heart_young" if t > 0.72 else "heart", path_l, [size * 0.86] * (steps_l + 1),
                        np.cross(way, UP), tone, share=0.25, fold=0.022 if level == 0 else 0.0,
                        normal=unit(way + UP * 0.5), openness=0.55 + 0.4 * t)
    # Moss, stones and grass at the foot.
    for i in range((9, 5, 2)[level]):
        a = i * GOLDEN
        moss_pad(plant, around(a) * 0.40 + UP * 0.14, UP * 0.8 + around(a), rng.uniform(0.20, 0.32), rng.random(), a)
    for i in range((7, 4, 2)[level]):
        a = i * GOLDEN + 0.6
        size = rng.uniform(0.11, 0.20)
        blob(plant, "stone", around(a) * rng.uniform(0.45, 0.66) + UP * size * 0.35, size, (6, 5, 4)[level],
             (3, 2, 2)[level], rng.random(), scale=(1.2, 1.0, 0.65), share=0.0, rough=0.2, rng=rng, openness=0.8)
    for i in range((18, 7, 0)[level]):
        a = i * GOLDEN
        way = around(a)
        leaf(plant, "lily_leaf", way * rng.uniform(0.35, 0.65), way, rng.uniform(0.16, 0.30), 0.035, 1.5, 0.8,
             rng.random(), steps=2 if level == 0 else 1, share=0.3, openness=0.6)


# --- wood-sorrel ---------------------------------------------------------------------------

def sorrel(plant, _):
    rng = np.random.default_rng(62)
    level = plant.level
    total = 46
    keep = (46, 28, 30)[level]
    for i in range(total):
        a = i * GOLDEN
        spread = math.sqrt((i + 0.5) / total)
        at = around(a) * 0.50 * spread + UP * (0.06 + 0.20 * (1 - spread ** 2) + rng.uniform(-0.02, 0.04))
        size = rng.uniform(0.085, 0.12)
        axis = unit(UP + around(a) * spread * 0.55 + around(rng.uniform(0, 6.3)) * 0.18)
        turn, tone = rng.uniform(0, math.tau), rng.random()
        if (i * 7) % total >= keep:
            continue
        size *= (1.0, 1.15, 1.3)[level]
        # Three leaflets, each a little folded down from the stalk.
        cupped(plant, "sorrel", at, axis, turn, size, -size * 0.16, (3, 2, 1)[level], tone, share=0.15,
               openness=float(np.clip(0.45 + at[2] * 2, 0, 1)))
        if level == 0 or (level == 1 and i % 3 == 0):
            foot = around(a) * 0.07 * spread
            mid = foot + (at - foot) * 0.45 + UP * 0.07
            plant.stalk("stem_pink", [foot, mid, at - axis * 0.004], [0.006, 0.005, 0.004], 3, 0.5, share=0.15)
    flowers = [(0.3, 0.05, 0.43), (1.9, 0.17, 0.38), (3.2, 0.24, 0.33), (4.4, 0.12, 0.40), (5.5, 0.28, 0.30),
               (2.5, 0.36, 0.23), (0.9, 0.34, 0.27), (4.9, 0.42, 0.19)]
    for k, (a, far, high) in enumerate(flowers):
        if level == 2 and k > 5:
            break
        top = around(a) * far + UP * high
        axis = unit(UP + around(a) * 0.7 + around(k) * 0.2)
        if level < 2:
            plant.stalk("stem_pink", [around(a) * far * 0.2, around(a) * far * 0.75 + UP * high * 0.75, top],
                        [0.0055, 0.0045, 0.004], 3, 0.5, share=0.2)
        size = 0.052 * (1.0, 1.1, 1.3)[level]
        cupped(plant, "sorrel_flower", top, axis, k, size, size * 0.4, (2, 2, 1)[level], 0.5, share=0.2,
               openness=1.0)
    for i in range((4, 2, 0)[level]):
        moss_pad(plant, around(i * GOLDEN) * 0.22 + UP * 0.02, UP, 0.2, rng.random(), i)


# --- dusky bilberry ------------------------------------------------------------------------

def bilberry(plant, _):
    rng = np.random.default_rng(72)
    level = plant.level
    tips = []
    for i in range(17):
        a = i * GOLDEN
        spread = math.sqrt((i + 0.5) / 17)
        way = around(a)
        top = way * 0.54 * spread + UP * (rng.uniform(1.10, 1.32) - 0.55 * spread ** 1.6)
        points, radii = reach_for(rng, way * 0.10 - UP * 0.04, unit(UP * 1.3 + way * 0.5), top, 0.030, 0.006, 0.2, 5)
        tips.append((points, way))
        if level < 2 or i % 4 == 0:
            bark_tube(plant, points, radii, (3, 3, 3)[level], skip=(2, 3, 5)[level])
    # The stems stand in the shade of the leaves: openness 0 as inside a crown, and the tint of a foot.
    plant.bark.c = [(c[0], 0.0, c[2] * 0.12, c[3]) for c in plant.bark.c]
    more = np.random.default_rng(1072)

    def mass(p):
        return unit((p - UP * 0.42) * np.array([1, 1, 0.9]) + UP * 0.36)

    def spot(points, t):
        i = int(min(t, len(points) - 1.001))
        return points[i] + (points[i + 1] - points[i]) * (t - i)

    # The coat: sprays that lie on the dome of the bush, so the eye
    # meets the face of the leaves; a second, shorter row under the skirt hides the feet of the stems.
    count, grow, bend = ((70, 1.0, 4), (36, 1.255, 3), (36, 1.57, 2))[level]
    for i in range(count):
        high = 1.0 - 1.46 * (i + 0.5) / count
        a = i * GOLDEN
        flat = math.sqrt(1 - high * high)
        swell = 1 + 0.10 * math.sin(3 * a + 1.0) + more.uniform(-0.18, 0.02)
        d = np.array([math.cos(a) * flat * 0.60, math.sin(a) * flat * 0.62, high * 0.76])
        # The foot of the bush is narrower than its crown.
        d[:2] *= 1 + 0.42 * min(0.0, high)
        p = UP * 0.46 + d * swell
        n = unit(np.array([d[0], d[1], d[2] * 0.85]))
        length = more.uniform(0.24, 0.30) * grow
        away = unit(d * np.array([1, 1, 0]) + around(a * 3) * 0.12)
        # A shoot starts inside, on the stems, and comes out climbing: half its face looks at the eye
        # both in the middle of the bush and on its outline, where a card laid on the dome is a line.
        climb = unit(UP - n * n[2] + away * 0.35 * max(0.0, high) + np.cross(n, away) * more.uniform(-0.9, 0.9))
        # Turned to one side and the other of the dome by turns: a card laid flat on it would be a line
        # on the outline of the bush, one that stands off it a line in the middle.
        fall = unit(climb * 0.8 + n * more.uniform(0.15, 0.75))
        lean = (1 if i % 2 else -1) * more.uniform(0.35, 1.0)
        path = [p + fall * length * (t - 0.75) - UP * length * 0.12 * t * t for t in np.linspace(0, 1, bend)]
        lush.ribbon(plant, "bil_sprig_a" if i % 2 else "bil_sprig_b", path, [length] * bend,
                    np.cross(n, fall) * math.cos(lean) + n * math.sin(lean), more.random(), mass, (0.80, 0.84, 0.98)[level] + 0.24 * high + 0.12 * swell,
                    share=0.55, twist=more.uniform(-0.5, 0.5))
    # The heart: dark sprays that stand around the stems from the ground up and close the view to them.
    inner, skirt = (39, 21, 16)[level], (28, 15, 12)[level]
    for i in range(inner):
        a, high = i * GOLDEN + 0.8, (i - skirt + 0.5) / (inner - skirt)
        if i < skirt:
            # The first ones stand in two rings, at the foot and at half height, face outwards.
            a, high = i * math.tau / skirt + 0.3, 0.04 + 0.44 * (i % 2)
        way = around(a)
        far = 0.31 + 0.07 * (i % 2) if i < skirt else 0.25 + 0.31 * high + more.uniform(-0.03, 0.05)
        p = way * far + UP * (0.02 + 0.70 * high)
        length = more.uniform(0.26, 0.33) * grow
        fall = unit(UP + way * more.uniform(0.10, 0.35) + around(a + 1.57) * more.uniform(-0.7, 0.7) * (0.6 if i < skirt else 1.0))
        path = [p + fall * length * t + way * length * 0.16 * t * t for t in np.linspace(0, 1, bend)]
        lush.ribbon(plant, "bil_sprig_a" if i % 2 else "bil_sprig_b", path, [length * (1.18 if i < skirt else 1.0)] * bend,
                    np.cross(way, fall) + way * more.uniform(-0.4, 0.4) * (i >= skirt), more.random(), mass, 0.50 + 0.30 * high, share=0.55,
                    twist=more.uniform(-0.4, 0.4))
    # Every stem ends in a spray; the tallest wears a few more down to the dome.
    tallest = max(range(len(tips)), key=lambda k: tips[k][0][-1][2])
    for i, (points, way) in enumerate(tips):
        for k in range((2, 2, 1)[level] if i != tallest else (9, 6, 4)[level]):
            if level == 2 and i % 2 and i != tallest:
                continue
            at = spot(points, 5.0 - (0.40 if i != tallest else 0.24) * k) - UP * (0.08 if k == 0 else 0.04)
            out = unit(way * 0.7 + around(i * 1.1 + k * GOLDEN) * (0.4 if k == 0 else 2.0))
            length = more.uniform(0.21, 0.27) * (1.0, 1.15, 1.35)[level]
            path = [at + out * length * ((0.45 if k == 0 else 0.70) * s - 0.04) + UP * length * ((0.95 if k == 0 else 0.60) * s - 0.40 * s * s)
                    for s in np.linspace(0, 1, bend)]
            lush.ribbon(plant, "bil_sprig_a" if (i + k) % 2 else "bil_sprig_b", path, [length] * bend, np.cross(UP, out),
                        more.random(), mass, 0.85, share=0.55, twist=more.uniform(-0.4, 0.4))
    # Single leaves near the eye: they give the rim its depth.
    for i in range((16, 8, 0)[level]):
        points, way = tips[(i * 5) % 17]
        at = spot(points, more.uniform(2.2, 5.0))
        out = unit(way + around(more.uniform(0, 6.3)) * 0.9)
        length = more.uniform(0.13, 0.19) * (1.0, 1.25, 1.0)[level]
        root = at + out * more.uniform(0.02, 0.12)
        path = [root + out * length * s + UP * length * (0.55 * s - 0.65 * s * s) for s in (0, 0.5, 1)]
        lush.ribbon(plant, "bil_leaf", path, [length * 0.62] * 3, np.cross(UP, out), more.random(), mass,
                    0.45 + 0.35 * at[2], share=0.55, fold=0.012 if level == 0 else 0.0, twist=more.uniform(-0.6, 0.6))
    # Berries in bunches that hang under the sprays of the rim.
    for i in range((13, 11, 6)[level]):
        a = i * GOLDEN + 0.5
        high = 0.62 - 0.15 * (i * 5 % 7)
        flat = math.sqrt(1 - high * high)
        at = UP * 0.46 + np.array([math.cos(a) * flat * 0.56, math.sin(a) * flat * 0.58, high * 0.73]) * (1 + 0.4 * min(0.0, high))
        for j in range((3, 1, 1)[level]):
            off = around(j * 2.1 + i) * 0.036 - UP * 0.030 * j
            size = more.uniform(0.030, 0.037) * (1.0, 1.5, 1.7)[level]
            blob(plant, "berry", at + off, size, (6, 4, 4)[level], (3, 2, 2)[level], more.random(), share=0.55, openness=0.9)
    for i in range((3, 2, 0)[level]):
        moss_pad(plant, around(i * GOLDEN) * 0.30 + UP * 0.02, UP, 0.19, more.random(), i)


# --- rotten log with coral fungus and cup mushrooms ----------------------------------------

def coral(plant, rng, root, way, length, radius, depth, low):
    """A branch of coral fungus: two or three forks up to blunt pale tips."""
    level = plant.level
    end = root + way * length
    mid = root + way * length * 0.5 + around(rng.uniform(0, 6.3)) * length * 0.10
    high = low + (1 - low) / (depth + 1)
    sides = 3
    a, b = side_axes(unit(way))
    rows, centres = [], []
    spec = [(root, radius, low), (mid, radius * 0.82, (low + high) / 2), (end, radius * (0.66 if depth else 0.3), high)]
    if level or depth < 2:
        spec = [spec[0], spec[2]]
    for p, r, _ in spec:
        row = [p + (a * math.cos(math.tau * j / sides) + b * math.sin(math.tau * j / sides)) * r for j in range(sides)]
        row.append(row[0])
        rows.append(row)
        centres.append(p)
    loft(plant, "coral", rows, centres, 0.5, 0.15, 0.95, vs=[v for _, _, v in spec])
    if depth:
        forks = 3 if depth == 1 and level == 0 and rng.random() < 0.5 else 2
        spin = rng.uniform(0, math.tau)
        for k in range(forks):
            turn = spin + k * math.tau / forks
            d = unit(unit(way) + (a * math.cos(turn) + b * math.sin(turn)) * 0.62 + UP * 0.45)
            coral(plant, rng, end, d, length * rng.uniform(0.68, 0.9), radius * 0.66, depth - 1, high)


def mushroom(plant, foot, lean, tall, radius, tone):
    level = plant.level
    sides = (9, 6, 4)[level]
    axis = unit(UP + lean)
    top = foot + axis * tall
    a, b = side_axes(axis)

    def ring(centre, r):
        row = [centre + (a * math.cos(math.tau * j / sides) + b * math.sin(math.tau * j / sides)) * r
               for j in range(sides)]
        return row + [row[0]]

    stem = [(foot, radius * 0.30), (foot + axis * tall * 0.5, radius * 0.20), (top - axis * radius * 0.35,
            radius * 0.24)]
    loft(plant, "stipe", [ring(p, r) for p, r in stem], [p for p, _ in stem], tone, 0.05, 0.75)
    under = [(top - axis * radius * 0.35, radius * 0.24), (top - axis * radius * 0.08, radius * 0.72),
             (top + axis * radius * 0.20, radius)]
    loft(plant, "cap_under", [ring(p, r) for p, r in under], [p - axis * radius * 0.2 for p, _ in under], tone, 0.05,
         0.8)
    plant.disc("cap", top + axis * radius * 0.02, axis, tone * 6, radius, radius * 0.19, 1, sides, tone,
               share=0.05)


def rotlog(plant, _):
    rng = np.random.default_rng(82)
    level = plant.level
    spine = [np.array(p, float) for p in [(-1.20, 0.0, 0.20), (-0.65, 0.02, 0.30), (-0.05, 0.0, 0.41),
                                           (0.55, -0.02, 0.53), (1.10, 0.0, 0.65)]]
    radius = [0.34, 0.33, 0.30, 0.285, 0.26]
    sides = (20, 10, 6)[level]
    axis = unit(spine[-1] - spine[0])
    a, b = side_axes(axis)
    # Furrows run the length of the log: the radius depends on the angle, not on the ring.
    furrow = [1 + (0.09 if j % 2 else -0.05) + rng.uniform(-0.05, 0.05) for j in range(sides)]
    rows = []
    for i, (c, r) in enumerate(zip(spine, radius)):
        row = []
        for j in range(sides):
            ang = math.tau * j / sides
            jag = 0.0
            if i == 0:
                jag = rng.uniform(-0.14, 0.14)
            if i == len(spine) - 1:
                jag = rng.uniform(-0.14, 0.18)
            row.append(c + (a * math.cos(ang) + b * math.sin(ang)) * r * furrow[j] + axis * jag)
        rows.append(row + [row[0]])
    verts, norms, uvs, cols, faces = [], [], [], [], []
    run = 0.0
    for i, row in enumerate(rows):
        if i:
            run += np.linalg.norm(spine[i] - spine[i - 1])
        for j, p in enumerate(row):
            verts.append(p)
            norms.append(unit(p - spine[i] - axis * float(np.dot(p - spine[i], axis))))
            uvs.append((j / sides * 2, run / 1.6))
            cols.append((0.0, 1.0, float(np.clip(p[2] / 1.2, 0, 1)), 1.0))
    for i in range(len(rows) - 1):
        for j in range(sides):
            q = i * (sides + 1) + j
            faces.append((q, q + 1, q + sides + 2, q + sides + 1))
    plant.bark.add(verts, norms, uvs, cols, faces)
    # Broken ends: hollow rings of pale wood, and splinters.
    for i, sign in [(0, -1.0), (len(spine) - 1, 1.0)]:
        outer = rows[i]
        inner = [spine[i] + (p - spine[i]) * 0.55 - axis * sign * 0.06 for p in outer]
        heart = [spine[i] - axis * sign * 0.14] * len(outer)
        ends = [outer, inner, heart]
        face = axis * sign
        plant.grid("wood", ends, [[face] * len(outer)] * 3,
                   [[(j / sides, v) for j in range(sides + 1)] for v in (0.85, 0.35, 0.0)], 0.3, share=0.0,
                   openness=0.75)
        for k in range((8, 4, 1)[level]):
            ang = math.tau * k / (8, 4, 1)[level] + rng.uniform(-0.2, 0.2)
            out = a * math.cos(ang) + b * math.sin(ang)
            foot = spine[i] + out * radius[i] * 0.82 - face * 0.05
            tall = rng.uniform(0.12, 0.34) * (1.3 if sign > 0 and out[2] > 0 else 1.0)
            plant.strip("wood", [foot, foot + face * tall * 0.6, foot + face * tall + out * 0.03],
                        [0.11, 0.06, 0.005], np.cross(face, out), rng.random(), share=0.0, normal=out, openness=0.85)

    def on_log(x, ang, off=0.0):
        xs = [p[0] for p in spine]
        c = np.array([x, np.interp(x, xs, [p[1] for p in spine]), np.interp(x, xs, [p[2] for p in spine])])
        out = a * math.cos(ang) + b * math.sin(ang)
        return c + out * (np.interp(x, xs, radius) + off), out

    # Which angle of the ring looks up.
    up_at = math.atan2(float(np.dot(UP, b)), float(np.dot(UP, a)))
    side_y = 1.0 if math.cos(up_at + 1.4) * a[1] + math.sin(up_at + 1.4) * b[1] < 0 else -1.0
    for i in range((24, 12, 0)[level]):
        x = rng.uniform(-1.1, 1.05)
        ang = up_at + rng.normal(0, 0.7)
        at, out = on_log(x, ang, 0.04)
        moss_pad(plant, at, out, rng.uniform(0.09, 0.19) * (1.0, 1.15, 1.5)[level], rng.random(), rng.uniform(0, 6))
    # Long splits that show the red wood under the bark.
    for k in range((7, 3, 0)[level]):
        ang = up_at + side_y * (-1.6 + 0.47 * k) + rng.uniform(-0.1, 0.1)
        x0 = rng.uniform(-1.1, 0.2)
        x1 = x0 + rng.uniform(0.5, 0.95)
        path = [on_log(x, ang + 0.06 * math.sin(x * 7 + k), 0.028)[0] for x in np.linspace(x0, x1, 4)]
        out = on_log((x0 + x1) / 2, ang)[1]
        plant.strip("stem_brown", path, [0.006, 0.05, 0.035, 0.004], np.cross(out, axis), rng.random(), share=0.0,
                    normal=out, openness=0.6)
    # A stub of a broken bough.
    at, out = on_log(0.55, up_at - side_y * 0.5, -0.08)
    bark_tube(plant, [at, at + out * 0.18 + axis * 0.10, at + out * 0.30 + axis * 0.28],
              [0.09, 0.06, 0.012], (8, 5, 3)[level], skip=1)
    # The coral: a thick bush of forks on the low half.
    bushes = [(-0.72, 0.0), (-0.58, 0.28), (-0.86, -0.22), (-0.48, -0.20), (-0.68, -0.40), (-0.92, 0.22),
              (-0.60, 0.02), (-0.40, 0.10), (-0.80, 0.36)]
    count = (9, 7, 3)[level]
    for k, (x, turn) in enumerate(bushes[:count]):
        at, out = on_log(x, up_at + turn, -0.03)
        way = unit(UP * 1.4 + out * 0.5)
        coral(plant, rng, at, way, rng.uniform(0.16, 0.22) * (1.15 if k in (0, 6) else 0.95),
              0.040 * (1, 1.15, 1.7)[level], (2, 1, 1)[level], 0.0)
    # Cups on the flank and on the ground before the log.
    front = -1.0
    for k, (x, y, z, r, tall) in enumerate([(0.42, 0.50, 0.0, 0.17, 0.30), (0.72, 0.43, 0.02, 0.12, 0.40),
                                            (0.22, 0.56, 0.0, 0.11, 0.14), (0.93, 0.34, 0.22, 0.10, 0.28),
                                            (0.08, 0.46, 0.0, 0.075, 0.12), (-0.12, 0.50, 0.0, 0.055, 0.08),
                                            (0.62, 0.55, 0.0, 0.07, 0.10)]):
        if k >= (7, 5, 2)[level]:
            break
        mushroom(plant, np.array([x, front * y, z - 0.01]), np.array([rng.uniform(-0.2, 0.2), front * 0.25, 0]), tall,
                 r, rng.random())
    for i in range((10, 5, 0)[level]):
        x = rng.uniform(-1.2, 1.2)
        side = 1.0 if i % 2 else -1.0
        moss_pad(plant, np.array([x, side * rng.uniform(0.2, 0.42), 0.02]), UP, rng.uniform(0.12, 0.24), rng.random(),
                 i)


# --- seedlings, fallen cone and seeds ------------------------------------------------------

def cone(plant, rng, centre, axis, length, radius):
    level = plant.level
    axis = unit(axis)
    a, b = side_axes(axis)
    blob(plant, "seed", centre, radius * (0.72, 0.74, 0.78)[level], (10, 8, 6)[level], (6, 4, 3)[level], 0.4,
         scale=(1, 1, length / radius / 1.5), axis=axis, share=0.0)
    total = (80, 48, 24)[level]
    for i in range(total):
        t = (i + 0.5) / total
        ang = i * GOLDEN
        out = a * math.cos(ang) + b * math.sin(ang)
        r = radius * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.6 * (1 - 0.25 * t)
        root = centre + axis * length * (t - 0.5) + out * r * 0.62
        size = radius * (0.92 - 0.34 * t) * (1.0, 1.18, 1.55)[level]
        # Broad scales that lie one over the other and lift only at their lip.
        tip = root + out * size * 0.50 + axis * size * 0.72
        mid = root + out * size * 0.40 + axis * size * 0.16
        plant.strip("scale", [root, mid, tip] if level == 0 else [root, tip],
                    [size * 0.85, size * 1.05, size * 0.80] if level == 0 else [size * 0.9, size * 0.8],
                    np.cross(axis, out), rng.random(), share=0.0, normal=unit(out + axis * 0.3),
                    openness=float(0.55 + 0.45 * t))


def seedlings(plant, _):
    rng = np.random.default_rng(92)
    level = plant.level
    cone(plant, rng, np.array([-0.16, -0.10, 0.12]), np.array([1.0, 0.18, 0.20]), 0.42, 0.125)
    spots = [(-0.14, 0.14, 0.34, 2), (0.14, 0.04, 0.27, 2), (0.36, -0.08, 0.33, 3), (-0.40, 0.06, 0.16, 1),
             (0.02, 0.24, 0.20, 1), (0.47, 0.12, 0.17, 1), (0.28, 0.24, 0.22, 2), (-0.02, -0.28, 0.10, 1)]
    for k, (x, y, high, pairs) in enumerate(spots):
        if level == 2 and k > 4:
            break
        foot = np.array([x, y, 0.0])
        lean = around(k * GOLDEN) * 0.03
        top = foot + lean + UP * high
        plant.stalk("stem_red" if k % 3 == 0 else "stem_green", [foot, foot + lean * 0.3 + UP * high * 0.55, top],
                    [0.007, 0.0055, 0.004], (5, 3, 3)[level], 0.5, share=0.35)
        for j in range(pairs):
            at = foot + lean * (1 - 0.3 * j) + UP * high * (1 - 0.30 * j)
            turn = k * 1.3 + j * math.pi / 2
            for s in (0, math.pi):
                way = around(turn + s)
                length = 0.11 + 0.028 * j
                leaf(plant, "seed_leaf", at, way, length, length * 0.66, 0.80, 0.72, rng.random(),
                     steps=(4, 2, 1)[level], fold=0.01 if level == 0 else 0.0, share=0.4, openness=0.95 - 0.15 * j)
    # Low young leaves of the maple, fallen leaves, seeds and twigs.
    for i in range((48, 22, 7)[level]):
        a = i * GOLDEN
        far = 0.62 * math.sqrt((i + 0.5) / (48, 22, 7)[level])
        at = around(a) * far * np.array([1, 0.72, 1]) + UP * (0.012 + 0.05 * rng.random() * (i % 3 == 0))
        d = around(rng.uniform(0, 6.3))
        piece = ("leaf_dead", "leaf_dead", "leaf_dead", "leaf_dark", "leaf_pale")[i % 5]
        size = rng.uniform(0.09, 0.16) * (1.0, 1.45, 2.3)[level]
        card(plant, piece, at, d, np.cross(UP, d), size, size, rng.random(),
             UP, 0.75, 0.0, fold=0.026 if level == 0 else 0.0, droop=-0.10 - 0.05 * (i % 3))
    for i in range((24, 10, 3)[level]):
        a = rng.uniform(0, math.tau)
        at = around(a) * rng.uniform(0.15, 0.68) * np.array([1, 0.75, 1]) + UP * 0.012
        blob(plant, "seed", at, rng.uniform(0.014, 0.024) * (1.0, 1.2, 1.7)[level], (4, 4, 3)[level], 2, rng.random(),
             scale=(1.6, 0.9, 0.6), axis=UP, share=0.0)
    for i in range((9, 5, 0)[level]):
        at = around(i * GOLDEN) * rng.uniform(0.2, 0.55) + UP * 0.015
        d = around(rng.uniform(0, 6.3))
        plant.stalk("stem_brown", [at, at + d * 0.09 + UP * 0.015, at + d * 0.18], [0.008, 0.006, 0.003], 3, 0.5,
                    share=0.0)
    for i in range((9, 5, 3)[level]):
        a = i * GOLDEN
        moss_pad(plant, around(a) * 0.46 * math.sqrt((i + 0.5) / (9, 5, 3)[level]) * np.array([1, 0.75, 1])
                 + UP * 0.006, UP, rng.uniform(0.09, 0.15) * (1.0, 1.2, 1.7)[level], rng.random(), a)


PLANTS = {
    "maple_shadow_a": (maple, 12.6),
    "treefern_a": (treefern, 4.2),
    "foxglove_purple_a": (foxglove, 1.8),
    "lily_cream_a": (lily, 1.55),
    "vine_heartleaf_a": (vine, 3.2),
    "woodsorrel_a": (sorrel, 0.5),
    "bilberry_dusky_a": (bilberry, 1.4),
    "rotlog_coral_a": (rotlog, 1.2),
    "seedlings_cone_a": (seedlings, 0.45),
}


def check_layout():
    boxes = [(n, b) for n, (b, _) in LAYOUT.items()]
    for i, (name, (x, y, w, h)) in enumerate(boxes):
        assert x + w <= 2048 and y + h <= 2048, name
        for other, (x2, y2, w2, h2) in boxes[i + 1:]:
            assert x + w <= x2 or x2 + w2 <= x or y + h <= y2 or y2 + h2 <= y, (name, other)


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    check_layout()
    paint.build(LAYOUT).save(OUT / "textures/tree_cedar_deep_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
