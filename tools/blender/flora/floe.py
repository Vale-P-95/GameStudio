"""Flora of the Floe from plate 218: frost pine, catkin birch, purple saxifrage, mountain avens,
snow poppy, ice bells, cowberry, coral lichen and frostweed. Atlas and three levels of detail each.

The ice block that holds the frostweed on the plate is a prop, not part of the plant.

Usage: python tools/blender/flora/floe.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_northcoast as lush  # noqa: E402
from atlas import INK, lerp, rgb  # noqa: E402
from limb_joint import Joints  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import export  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"


# --- painters ------------------------------------------------------------------------------

def needles(piece, rng, frosted):
    """A tuft of blunt needles on a short twig that grows up from the bottom centre."""
    piece.line([(0.5, 0.0), (0.5, 0.30), (0.52, 0.52)], rgb("#2E2A33"), 13.0)
    dark = [rgb("#1F3F55"), rgb("#2A5267"), rgb("#35657A"), rgb("#24485C")]
    # Layers from back to front: the low side needles first, the crown of the tuft last.
    for layer, count in enumerate((34, 34, 30)):
        for k in range(count):
            t = (k + rng.uniform(0, 1)) / count
            side = 1 if k % 2 else -1
            y = 0.06 + 0.50 * t
            angle = math.pi / 2 - side * rng.uniform(0.15, 1.55 - 0.9 * t)
            length = rng.uniform(0.30, 0.44)
            colour = dark[rng.integers(0, 4)]
            if layer == 2:
                colour = lerp(colour, rgb("#5C93A0"), rng.uniform(0.1, 0.6))
            if frosted and t > 0.22 and layer > 0:
                colour = lerp(rgb("#86D6BC"), rgb("#E4FFE6"), rng.uniform(0.2, 1.0) * (0.4 + 0.3 * layer))
            paint.blade(piece, (0.5 + 0.02 * side, y), angle, length, 0.135, colour, curl=side * rng.uniform(-0.02, 0.09),
                        peak=0.62, veins=False, width=1.4, steps=10)


def icicle(piece):
    outline = [(0.10, 0.99), (0.92, 0.99), (0.74, 0.80), (0.68, 0.55), (0.76, 0.42), (0.62, 0.28), (0.52, 0.02),
               (0.42, 0.30), (0.34, 0.52), (0.24, 0.70)]
    piece.shape(outline, rgb("#A8D8EC"))
    piece.shape([(0.28, 0.97), (0.52, 0.97), (0.50, 0.45), (0.40, 0.52)], rgb("#E8FAFF"))
    piece.shape([(0.70, 0.95), (0.62, 0.56), (0.70, 0.43), (0.52, 0.06), (0.56, 0.50)], rgb("#6FAAD0"))
    piece.line(outline + outline[:1], rgb("#5A88AA"), 2.0)


def birch_bark(piece, rng):
    """White-grey bark with a blue shaded flank and dark lenticels."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#C3C9D2"))
    for x0, x1, colour in [(0.0, 0.16, "#8F9BB4"), (0.16, 0.30, "#A9B3C4"), (0.52, 0.76, "#E6E1D8"),
                           (0.86, 1.0, "#7F8AA6")]:
        piece.shape([(x0, 0), (x1, 0), (x1, 1), (x0, 1)], rgb(colour))
    for _ in range(70):
        x, y = rng.uniform(-0.1, 0.95), rng.uniform(0, 1)
        w, h = rng.uniform(0.08, 0.42), rng.uniform(0.004, 0.016)
        piece.shape([(x, y), (x + w * 0.5, y + h), (x + w, y), (x + w * 0.5, y - h * 0.6)],
                    lerp(rgb("#3D3A48"), rgb("#8A8290"), rng.uniform(0, 0.6)))


def serrate_leaf(piece):
    pts = [(0.5, 0.10)]
    for side in (1, -1):
        steps = range(1, 24) if side == 1 else range(23, 0, -1)
        for i in range(1, 24) if side == 1 else steps:
            t = i / 24
            w = 0.40 * math.sin(math.pi * t ** 0.75) ** 0.8 * (1.0 if i % 2 else 0.90)
            pts.append((0.5 + side * w, 0.12 + 0.86 * t))
        if side == 1:
            pts.append((0.5, 0.99))
    piece.shape(pts, rgb("#7E9C68"))
    piece.shape([(0.5, 0.12), (0.86, 0.40), (0.76, 0.68), (0.5, 0.97)], rgb("#647F58"))
    piece.line(pts + pts[:1], rgb("#44583A"), 2.4)
    piece.line([(0.5, 0.0), (0.5, 0.92)], rgb("#C4D098"), 3.4)
    for y in (0.24, 0.38, 0.52, 0.66):
        for side in (-1, 1):
            piece.line([(0.5, y), (0.5 + side * 0.30, y + 0.17)], rgb("#C4D098"), 1.6)


def catkin(piece, rng):
    piece.line([(0.5, 1.0), (0.5, 0.05)], rgb("#5A2C22"), 8.0)
    for k in range(17):
        y = 0.90 - 0.84 * k / 16
        swell = 1.0 - 0.35 * abs(k - 7) / 10
        for side in (-1, 1):
            cx = 0.5 + side * 0.17 * swell
            r = 0.21 * swell
            colour = lerp(rgb("#8E3426"), rgb("#C9713F"), rng.uniform(0, 0.7))
            piece.shape([(cx - r, y), (cx, y + 0.04), (cx + r, y), (cx, y - 0.04)], colour, rgb("#4A1E18"), 1.6)


def bud(piece):
    pts = [(0.5, 0.02), (0.78, 0.30), (0.74, 0.66), (0.5, 0.98), (0.26, 0.66), (0.22, 0.30)]
    piece.shape(pts, rgb("#8A9448"), rgb("#553426"), 2.4)
    piece.shape([(0.5, 0.02), (0.78, 0.30), (0.74, 0.66), (0.5, 0.98), (0.52, 0.5)], rgb("#A85A40"))


def five_flower(piece, colour, pale):
    """The purple saxifrage flower of the detail circle: five round petals, a pale throat."""
    for k in range(5):
        a = math.tau * k / 5 + math.pi / 2
        pts = [(0.5, 0.5)]
        for i in range(17):
            d = a + (i / 16 - 0.5) * 1.34
            r = 0.47 * (1 - 0.30 * abs(i / 8 - 1) ** 3)
            pts.append((0.5 + math.cos(d) * r, 0.5 + math.sin(d) * r))
        piece.shape(pts, colour, rgb("#3C2466"), 2.6)
        for off in (-0.16, 0.0, 0.16):
            piece.line([(0.5, 0.5), (0.5 + math.cos(a + off) * 0.34, 0.5 + math.sin(a + off) * 0.34)],
                       lerp(colour, pale, 0.75 if off == 0 else 0.4), 2.2)
    piece.disc(0.5, 0.5, 0.15, pale)
    piece.disc(0.5, 0.5, 0.075, rgb("#C8CE5A"), rgb("#7A8030"))
    for k in range(9):
        a = math.tau * k / 9
        piece.disc(0.5 + math.cos(a) * 0.13, 0.5 + math.sin(a) * 0.13, 0.026, rgb("#F0C838"), rgb("#8A6418"))


def rosette(piece, rng):
    """A succulent rosette seen from above."""
    for ring, (n, length, colour) in enumerate([(9, 0.48, "#3E6E66"), (8, 0.38, "#4F8468"), (6, 0.28, "#6A9C60"),
                                                (4, 0.17, "#9CBC66")]):
        for k in range(n):
            a = math.tau * k / n + ring * 0.4 + rng.uniform(-0.08, 0.08)
            paint.blade(piece, (0.5, 0.5), a, length, 0.56, lerp(rgb(colour), rgb("#3A5C80"), rng.uniform(0, 0.3)),
                        peak=0.66, veins=False, width=2.0, steps=12)


def rosette_column(piece, rng):
    """A shoot packed with fat little leaves, seen from the side."""
    for k in range(26):
        t = k / 26
        side = 1 if k % 2 else -1
        a = math.pi / 2 - side * rng.uniform(0.5, 1.25)
        colour = lerp(rgb("#3C6660"), rgb("#8FAE5C"), t * rng.uniform(0.6, 1.0))
        paint.blade(piece, (0.5, 0.04 + 0.80 * t), a, rng.uniform(0.38, 0.50), 0.55, colour, peak=0.65, veins=False,
                    width=1.8, steps=10)


def daisy(piece, rng):
    for k in range(7):
        a = math.tau * k / 7 + 0.2
        paint.blade(piece, (0.5, 0.5), a, 0.48, 0.60, rgb("#F4F2E6"), peak=0.66, veins=False, width=2.0)
        piece.line([(0.5, 0.5), (0.5 + math.cos(a) * 0.34, 0.5 + math.sin(a) * 0.34)], rgb("#C4CEC4"), 2.0)
    stamens(piece, rng)


def stamens(piece, rng):
    piece.disc(0.5, 0.5, 0.15, rgb("#D9A422"))
    for k in range(46):
        a, r = k * 2.39996, 0.19 * math.sqrt((k + 0.5) / 46)
        piece.disc(0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r, 0.022,
                   lerp(rgb("#F8D440"), rgb("#E09A20"), rng.uniform(0, 1)), rgb("#8A6A18"))
    piece.disc(0.5, 0.5, 0.055, rgb("#A8BC4A"), rgb("#60702A"))


def lobed_leaf(piece, colour, lobes, depth):
    """A deeply cut leaf: stalk at the bottom, `lobes` pointed teeth on each side."""
    def width(t, i):
        body = math.sin(math.pi * min(1.0, t) ** 1.25) ** 0.7
        tooth = 1.0 - depth * abs(math.sin(math.pi * t * lobes)) ** 0.6
        return 0.47 * body * tooth + 0.025

    ts = np.linspace(0.03, 0.97, 61)
    right = [(0.5 + width(t, 0), 0.08 + 0.86 * t + 0.05 * (width(t, 0) - 0.15)) for t in ts]
    left = [(1 - x, y) for x, y in right]
    pts = [(0.5, 0.02)] + right + [(0.5, 0.995)] + left[::-1]
    piece.shape(pts, colour)
    piece.shape([(0.5, 0.02)] + right + [(0.5, 0.995)], lerp(colour, (28, 46, 52), 0.22))
    piece.line(pts + pts[:1], paint.edge_of(colour), 2.6)
    rib = lerp(colour, (220, 228, 170), 0.5)
    piece.line([(0.5, 0.0), (0.5, 0.92)], rib, 4.0)
    for i in range(lobes):
        t = (i + 0.5) / lobes
        for side in (-1, 1):
            y = 0.08 + 0.86 * t
            piece.line([(0.5, y - 0.09), (0.5 + side * width(t, 0) * 0.8, y + 0.03)], lerp(rib, colour, 0.3), 1.8)


def poppy_petal(piece, rng):
    """A broad fan petal, crinkled, pale yellow with a deeper heart."""
    pts = [(0.44, 0.02)]
    for i in range(33):
        t = i / 32
        a = math.pi * (0.93 - 0.86 * t)
        wave = 1 + 0.035 * math.sin(t * 29) + rng.uniform(-0.012, 0.012)
        pts.append((0.5 + math.cos(a) * 0.55 * wave * 0.92, 0.10 + math.sin(a) * 0.86 * wave))
    pts.append((0.56, 0.02))
    piece.shape(pts, rgb("#F8E69A"))
    piece.shape([(0.46, 0.04), (0.20, 0.42), (0.34, 0.56), (0.5, 0.45), (0.66, 0.56), (0.80, 0.42), (0.54, 0.04)],
                rgb("#EFD267"))
    for k in range(13):
        x = 0.14 + 0.72 * k / 12
        piece.line([(0.5, 0.05), (0.5 + (x - 0.5) * 0.6, 0.46), (x, 0.82 - abs(x - 0.5) * 0.45)],
                   rgb("#DCBC62") if k % 2 else rgb("#FFF6C8"), 2.2)
    piece.line(pts + pts[:1], rgb("#A8843A"), 2.4)


def poppy_bud(piece, rng):
    pts = [(0.5 + 0.44 * math.cos(a), 0.5 + 0.48 * math.sin(a)) for a in np.linspace(0, math.tau, 40)]
    piece.shape(pts, rgb("#8A9A48"), rgb("#4E5226"), 2.4)
    piece.shape([(0.5, 0.97), (0.80, 0.70), (0.85, 0.40), (0.6, 0.06), (0.62, 0.5)], rgb("#6E7E3A"))
    for _ in range(90):
        x, y = rng.uniform(0.2, 0.8), rng.uniform(0.12, 0.88)
        piece.line([(x, y), (x + 0.02, y + 0.06)], rgb("#6A4A2E"), 1.0)


def hairy_stem(piece, rng):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#80924C"))
    piece.shape([(0.55, 0), (0.8, 0), (0.8, 1), (0.55, 1)], rgb("#96A65C"))
    for _ in range(130):
        x, y = rng.uniform(0, 1), rng.uniform(0, 1)
        piece.line([(x, y), (x + rng.uniform(-0.12, 0.12), y + 0.008)],
                   rgb("#D8DCB0") if rng.random() < 0.5 else rgb("#5A5A30"), 1.4)


def glass(piece, rng):
    """The ice of a bell, unrolled: rim at the bottom, shoulder at the top."""
    for i in range(40):
        y0, y1 = i / 40, (i + 1) / 40
        colour = lerp(rgb("#C9EEF8"), rgb("#6FB4DC"), math.sin(y0 * math.pi) ** 1.5 * 0.8 + 0.2 * y0)
        piece.shape([(0, y0), (1, y0), (1, y1), (0, y1)], colour)
    for i in range(5):
        x = (i + 0.5) / 5
        piece.shape([(x - 0.012, 0.0), (x + 0.012, 0.0), (x + 0.006, 0.95), (x - 0.006, 0.95)], rgb("#D8F6FF"))
        piece.shape([(x - 0.085, 0.18), (x - 0.050, 0.30), (x - 0.045, 0.74), (x - 0.080, 0.62)], rgb("#F4FDFF"))
        piece.shape([(x + 0.055, 0.10), (x + 0.09, 0.22), (x + 0.075, 0.55), (x + 0.05, 0.40)], rgb("#5598C8"))
    for _ in range(46):
        piece.disc(rng.uniform(0.03, 0.97), rng.uniform(0.08, 0.9), rng.uniform(0.006, 0.02), rgb("#E6FAFF"))
    piece.shape([(0, 0), (1, 0), (1, 0.055), (0, 0.055)], rgb("#EAFBFF"))


def solid_stem(piece, colour, light, rng):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], colour)
    piece.shape([(0.55, 0), (0.78, 0), (0.78, 1), (0.55, 1)], lerp(colour, light, 0.5))
    for _ in range(36):
        x, y = rng.uniform(0, 1), rng.uniform(-0.1, 1)
        piece.line([(x, y), (x, y + rng.uniform(0.05, 0.2))], lerp(colour, light, rng.uniform(0, 0.7)), 2.0)


def oval_leaf(piece, colour):
    pts = [(0.5 + 0.46 * math.sin(a) * (1 - 0.10 * math.cos(a)), 0.53 - 0.44 * math.cos(a))
           for a in np.linspace(0, math.tau, 48)]
    piece.shape(pts, lerp(colour, (255, 240, 180), 0.10))
    piece.shape([p for p in pts if p[0] >= 0.5] + [(0.5, 0.10)], lerp(colour, (30, 40, 50), 0.22))
    piece.line(pts + pts[:1], paint.edge_of(colour), 3.4)
    piece.line([(0.5, 0.0), (0.5, 0.88)], lerp(colour, (240, 232, 170), 0.55), 3.4)
    piece.shape([(0.22, 0.52), (0.30, 0.74), (0.40, 0.82), (0.32, 0.64)], lerp(colour, (255, 255, 235), 0.45))


def cow_sprig(piece, rng):
    """A dense shoot of small oval leaves, green turning red, for the body of the mound."""
    piece.line([(0.5, 0.0), (0.51, 0.4), (0.5, 0.72)], rgb("#6A3624"), 8.0)
    colours = ["#4E7A34", "#65903A", "#3C6A38", "#80953A", "#3F7230", "#5A8434", "#B0502A"]
    for k in range(30):
        t = k / 30
        side = 1 if k % 2 else -1
        a = math.pi / 2 - side * rng.uniform(0.35, 1.35) * (1 - 0.6 * t)
        paint.blade(piece, (0.5, 0.06 + 0.64 * t), a, rng.uniform(0.24, 0.33), 0.60,
                    rgb(colours[rng.integers(0, len(colours))]), peak=0.62, veins=k % 3 == 0, width=2.2, steps=12)


def berry(piece):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#B8301F"))
    for i in range(10):
        colour = lerp(rgb("#9C261E"), rgb("#D24A2A"), i / 9)
        piece.shape([(0, i / 10), (1, i / 10), (1, (i + 1) / 10), (0, (i + 1) / 10)], colour)
    for x in (0.22, 0.72):
        piece.disc(x, 0.72, 0.075, rgb("#FFD8B8"))
    piece.shape([(0, 0.94), (1, 0.94), (1, 1), (0, 1)], rgb("#5A2018"))


def pink_bell(piece):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#F4E4E4"))
    piece.shape([(0, 0), (1, 0), (1, 0.34), (0, 0.34)], rgb("#E49AAC"))
    piece.shape([(0, 0.88), (1, 0.88), (1, 1), (0, 1)], rgb("#B8606A"))
    for i in range(5):
        piece.line([(i / 5 + 0.1, 0.02), (i / 5 + 0.1, 0.9)], rgb("#C87C8C"), 2.6)
    piece.shape([(0, 0), (1, 0), (1, 0.07), (0, 0.07)], rgb("#FBF2F0"))


def coral(piece, rng):
    """The pale lichen: mottled ice-white with small blue-grey pores."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#C2DCDC"))
    piece.shape([(0.45, 0), (0.85, 0), (0.85, 1), (0.45, 1)], rgb("#DCEBE4"))
    piece.shape([(0, 0), (0.18, 0), (0.18, 1), (0, 1)], rgb("#9CC0CE"))
    for _ in range(230):
        x, y = rng.uniform(0, 1), rng.uniform(0, 1)
        colour = [rgb("#8FB2BC"), rgb("#EEF6EE"), rgb("#A8C4B8"), rgb("#F6FAF4")][rng.integers(0, 4)]
        piece.disc(x, y, rng.uniform(0.012, 0.045), colour)


def whorl_shoot(piece, rng):
    """A water-weed shoot: whorls of narrow leaves up a thin stem, a bud of paddles on top."""
    piece.line([(0.5, 0.0), (0.53, 0.45), (0.5, 0.92)], rgb("#47702C"), 6.0)
    greens = [rgb("#4C7E2E"), rgb("#649234"), rgb("#38682E")]
    for k in range(11):
        y = 0.05 + 0.075 * k
        for side in (-1, 1):
            for a in (0.05, 0.55):
                angle = (a if side > 0 else math.pi - a) + rng.uniform(-0.15, 0.15)
                paint.blade(piece, (0.5, y), angle, rng.uniform(0.30, 0.46), 0.20, greens[rng.integers(0, 3)],
                            curl=side * 0.12, peak=0.6, veins=False, width=1.4, steps=8)
    for k in range(7):
        a = math.pi / 2 + (k - 3) * 0.42
        paint.blade(piece, (0.5, 0.87), a, 0.30, 0.46, rgb("#8CB23C"), peak=0.68, veins=False, width=1.8)


def fine_needles(piece, rng, frosted):
    """A brush of thin needles that all lean forward: crowded and dark where they leave the shoot,
    they part towards the tips, so the sky opens between them and the rim is never a leaf edge."""
    piece.line([(0.5, 0.0), (0.505, 0.20), (0.5, 0.42)], rgb("#2E2A33"), 9.0)
    dark = [rgb("#1F3F55"), rgb("#2A5267"), rgb("#35657A"), rgb("#24485C")]
    half = [(0.018, 0.0), (0.026, 0.25), (0.027, 0.55), (0.020, 0.85), (0.0, 1.0)]
    for layer, (count, reach) in enumerate(((54, 0.80), (50, 1.0), (44, 1.0))):
        for k in range(count):
            t = ((k * 0.618034 + layer * 0.37) % 1.0)
            side = 1 if k % 2 else -1
            lean = (1.22 - 1.08 * t ** 0.9) * rng.uniform(0.72, 1.12)
            length = rng.uniform(0.36, 0.56) * reach * (1.0 - 0.16 * t) * (1.0 - 0.16 * math.sin(min(lean, 1.57)))
            colour = lerp(dark[rng.integers(0, 4)], (12, 24, 44), (0.50, 0.18, 0.0)[layer])
            if layer == 2:
                colour = lerp(colour, rgb("#8CC0C4"), rng.uniform(0.15, 0.55))
            if frosted and layer > 0 and t > 0.08:
                colour = lerp(rgb("#5FB89E"), rgb("#E4FFE6"), rng.uniform(0.1, 1.0) * (0.35 + 0.3 * layer))
            lush.leaf(piece, half, (0.5, 0.02 + 0.44 * t), math.pi / 2 - side * lean, length, colour,
                      curl=side * rng.uniform(-0.10, 0.34), width=0.8, steps=8, veins=0, rib=0.1, depth=1.0, rim=0.2, base=0.62)


def fine_oval_leaf(piece, rng, colour):
    piece.line([(0.5, 0.0), (0.5, 0.10)], lerp(colour, (120, 60, 40), 0.6), 5.0)
    lush.leaf(piece, lush.lance(0.68, 0.52, 0.62), (0.5, 0.05), math.pi / 2, 1.24, colour, curl=0.03, width=2.4, steps=22,
              veins=5, gloss=0.42, rib=0.5)


def fine_cow_sprig(piece, rng):
    """A shoot of cowberry: ovals in whorls, waxy, the young ones on top, a few gone red."""
    piece.line([(0.5, 0.0), (0.51, 0.4), (0.5, 0.72)], rgb("#6A3624"), 6.0)
    colours = ["#4E7A34", "#65903A", "#3C6A38", "#80953A", "#3F7230", "#5A8434", "#B0502A", "#C2622E"]
    for whorl in range(7):
        y = 0.06 + 0.58 * whorl / 6
        many = 6 if whorl < 6 else 5
        for k in range(many):
            fan = (k + 0.5) / many * 2 - 1
            order = -abs(fan)
            angle = math.pi / 2 - fan * (1.75 - 0.85 * whorl / 6) + rng.uniform(-0.12, 0.12)
            colour = rgb(colours[rng.integers(0, len(colours))])
            colour = lerp(colour, (30, 46, 40), 0.30 * (1 - whorl / 6) * (1 + order))
            lush.leaf(piece, lush.lance(0.62, 0.55, 0.65), (0.5, y), angle, rng.uniform(0.23, 0.31) * (1 - 0.12 * whorl / 6),
                      colour, curl=rng.uniform(-0.1, 0.1), width=1.8, steps=12, veins=3, gloss=0.30)


def cow_tuft(piece, rng):
    """The same shoot from above: two whorls of ovals round a bud, dark under, waxy on top."""
    colours = ["#4E7A34", "#65903A", "#3C6A38", "#80953A", "#5A8434", "#B0502A", "#C2622E", "#4E7A34"]
    for whorl, (many, length, start) in enumerate([(9, 0.48, 0.0), (7, 0.36, 0.4), (4, 0.21, 0.9)]):
        for k in range(many):
            colour = lerp(rgb(colours[rng.integers(0, len(colours))]), (30, 46, 40), (0.36, 0.12, 0.0)[whorl])
            lush.leaf(piece, lush.lance(0.60, 0.60, 0.65), (0.5, 0.5), start + math.tau * k / many + rng.uniform(-0.12, 0.12),
                      length * rng.uniform(0.90, 1.0), colour, width=2.0, steps=14, veins=4, gloss=0.30)


LAYOUT = {
    "needle_a": ((0, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_needles(p, r, False), lambda p, r: needles(p, r, False), 0.92)),
    "needle_b": ((512, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_needles(p, r, False), lambda p, r: needles(p, r, False), 0.92)),
    "needle_tip": ((1024, 0, 512, 512), lush.same_mean(
        lambda p, r: fine_needles(p, r, True), lambda p, r: needles(p, r, True), 0.92)),
    "birch_bark": ((1536, 0, 256, 1024), birch_bark),
    "coral": ((1792, 0, 256, 512), coral),
    "icicle": ((1792, 512, 128, 384), lambda p, r: icicle(p)),
    "catkin": ((1920, 512, 128, 384), catkin),
    "glass": ((0, 512, 384, 384), glass),
    "shoot": ((384, 512, 384, 768), whorl_shoot),
    "cow_sprig": ((768, 512, 512, 512), lush.same_mean(fine_cow_sprig, cow_sprig)),
    "poppy_petal": ((1280, 512, 256, 256), poppy_petal),
    "poppy_leaf": ((1280, 768, 256, 384), lambda p, r: lobed_leaf(p, rgb("#6E8C62"), 4, 0.58)),
    "twig": ((0, 896, 128, 512), lambda p, r: solid_stem(p, rgb("#6E4C46"), rgb("#B09088"), r)),
    "stem_dark": ((128, 896, 128, 512), lambda p, r: solid_stem(p, rgb("#2C3448"), rgb("#6A7C90"), r)),
    "stem_green": ((256, 896, 128, 512), hairy_stem),
    "birch_leaf": ((768, 1024, 256, 256), lambda p, r: serrate_leaf(p)),
    "bud": ((1024, 1024, 128, 128), lambda p, r: bud(p)),
    "sax_flower": ((1024, 1152, 256, 256), lambda p, r: five_flower(p, rgb("#7E48B8"), rgb("#E4D4F4"))),
    "rosette": ((0, 1408, 256, 256), rosette),
    "column": ((0, 1664, 256, 384), rosette_column),
    "daisy": ((256, 1408, 384, 384), daisy),
    "stamens": ((256, 1792, 192, 192), stamens),
    "avens_leaf": ((640, 1408, 384, 512), lambda p, r: lobed_leaf(p, rgb("#4E7446"), 4, 0.66)),
    "cow_leaf": ((1024, 1408, 192, 256), lush.same_mean(
        lambda p, r: fine_oval_leaf(p, r, rgb("#4C7C30")), lambda p, r: oval_leaf(p, rgb("#4C7C30")))),
    "cow_red": ((1216, 1408, 192, 256), lush.same_mean(
        lambda p, r: fine_oval_leaf(p, r, rgb("#B44626")), lambda p, r: oval_leaf(p, rgb("#B44626")))),
    "berry": ((1408, 1408, 128, 128), lambda p, r: berry(p)),
    "pink_bell": ((1536, 1408, 128, 192), lambda p, r: pink_bell(p)),
    "poppy_bud": ((1664, 1408, 128, 192), poppy_bud),
    "dark_leaf": ((1792, 1408, 128, 512), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 3.95, 0.21, rgb("#384C66"), peak=0.62, width=2.4, steps=30)),
    "vine": ((1920, 1408, 128, 512), lambda p, r: solid_stem(p, rgb("#8A4426"), rgb("#D08450"), r)),
    # Added after the others, in a free corner: no region moves.
    "cow_tuft": ((1600, 1024, 384, 384), cow_tuft),
}


# --- shared geometry -----------------------------------------------------------------------

def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def card(plant, piece, centre, axis, size, turn, tone, cup=0.0, cells=1, share=0.4, openness=0.95):
    """A square card facing `axis`, the top of the painted piece towards `turn`, cupped by `cup`."""
    axis = unit(axis)
    a, b = side_axes(axis)
    up = a * math.cos(turn) + b * math.sin(turn)
    right = np.cross(up, axis)
    points, normals, uvs = [], [], []
    for i in range(cells + 1):
        row, nrow, urow = [], [], []
        for j in range(cells + 1):
            u, v = j / cells, i / cells
            x, y = u - 0.5, v - 0.5
            row.append(centre + (right * x + up * y) * size + axis * cup * 2.0 * (x * x + y * y))
            nrow.append(unit(axis - (right * x + up * y) * cup * 6.0 / max(size, 1e-6)))
            urow.append((u, v))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def revolve(plant, piece, top, axis, profile, sides, tone, share=0.4, scallop=0.0, turn=0.0, lobes=5, openness=0.9):
    """A body of revolution that hangs from `top` along -`axis`; `profile` = [(depth, radius)].
    The last row is the rim: `scallop` pulls its points down and out."""
    axis = unit(axis)
    a, b = side_axes(axis)
    deepest = max(d for d, _ in profile) or 1.0
    points, normals, uvs = [], [], []
    for i, (depth, radius) in enumerate(profile):
        near = max(0.0, 1.0 - (len(profile) - 1 - i) / 1.6)
        row, nrow, urow = [], [], []
        for j in range(sides + 1):
            ang = math.tau * j / sides
            wave = math.cos(ang * lobes + turn) * scallop * near
            out = a * math.cos(ang) + b * math.sin(ang)
            row.append(top - axis * (depth + wave * 0.8 * deepest) + out * radius * (1 + wave))
            nrow.append(unit(out + axis * (0.45 - depth / deepest)))
            urow.append((j / sides, 1.0 - depth / deepest))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def smooth(points, steps):
    """Catmull-Rom through `points`, resampled to `steps` segments."""
    p = [np.asarray(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    n = len(p) - 3
    out = []
    for k in range(steps + 1):
        s = k / steps * n
        i = min(int(s), n - 1)
        t = s - i
        p0, p1, p2, p3 = p[i : i + 4]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out


def leaf(plant, piece, root, way, length, width, rise, droop, tone, steps=2, fold=0.0, share=0.5, roll=0.0):
    """A leaf from `root` towards `way` (horizontal) that climbs and then droops."""
    path = [root + way * length * t + UP * length * (rise * t - droop * t * t) for t in np.linspace(0, 1, steps + 1)]
    side = unit(np.cross(UP, way)) + UP * roll
    plant.strip(piece, path, [width] * (steps + 1), side, tone, share, fold=fold, normal=unit(UP + way * 0.3))


COW_FAR = 14


# --- frost pine ----------------------------------------------------------------------------

# Read off the plate, in pixels of its tree (foot at x 470, y 1150; 0.0085 m a pixel).
TRUNK = [(462, 1175, 0.56), (420, 1085, 0.44), (350, 965, 0.37), (300, 845, 0.33), (285, 725, 0.29), (312, 610, 0.25),
         (358, 505, 0.22), (398, 415, 0.19), (445, 345, 0.16), (520, 278, 0.13), (605, 228, 0.10), (680, 190, 0.07),
         (740, 105, 0.035)]
# (x, y, radius) in the same pixels and the depth in metres (negative = towards the viewer).
PADS = [
    (752, 100, 62, 0.0), (712, 165, 72, -0.2), (800, 170, 45, 0.2), (590, 195, 60, 0.3), (690, 252, 68, -0.1),
    (478, 235, 52, 0.2), (562, 285, 50, -0.4),
    (392, 310, 76, 0.1), (545, 362, 72, -0.2), (472, 355, 48, 0.8),
    (272, 420, 80, 0.0), (352, 452, 55, -0.6),
    (500, 490, 88, -0.3), (582, 478, 55, 0.2), (405, 495, 55, 0.9),
    (285, 565, 85, -0.5), (172, 592, 75, 0.1), (228, 525, 50, 0.5),
    (122, 742, 75, 0.0), (222, 722, 80, -0.3), (300, 742, 60, 0.7),
    (432, 728, 100, -0.8), (542, 752, 85, -0.3), (610, 775, 45, 0.1),
    (512, 910, 90, -0.4), (622, 922, 75, 0.0), (695, 935, 58, 0.3), (430, 868, 60, 0.8),
    (170, 932, 85, 0.1), (262, 952, 80, -0.5), (118, 942, 48, 0.3), (335, 962, 52, 0.4),
    (385, 630, 72, 1.0), (300, 830, 70, 1.3), (500, 615, 58, -0.2), (420, 420, 60, -0.8), (550, 850, 62, 1.1),
]


def pine_at(x, y, depth=0.0):
    return np.array([(x - 462) * 0.0085, depth, (1150 - y) * 0.0085])


def pine(plant, _):
    rng = np.random.default_rng(7)
    level = plant.level
    trunk = np.array([pine_at(x, y, 0.12 * math.sin(i * 1.3)) for i, (x, y, _) in enumerate(TRUNK)])
    radii = np.array([r for _, _, r in TRUNK])
    fine = 24 if level == 0 else 12
    line = np.array(smooth(trunk, fine))
    thick = np.interp(np.linspace(0, 1, fine + 1), np.linspace(0, 1, len(radii)), radii)
    wood = [{"p": line, "r": thick, "trunk": True}]
    # Heavy roots that grip the ground: they start inside the trunk, so the bark is one skin.
    for i in range(6 if level < 2 else 4):
        way = around(math.tau * i / 6 + 0.35)
        far = rng.uniform(0.85, 1.45)
        core = np.array([np.interp(0.55, line[:, 2], line[:, 0]), np.interp(0.55, line[:, 2], line[:, 1]), 0.55])
        path = np.array([core, core * [1, 1, 0] + way * far * 0.38 + UP * 0.32,
                         core * [1, 1, 0] * 0.6 + way * far * 0.8 + UP * 0.10, way * far * 1.15 - UP * 0.2])
        wood.append({"p": path, "r": np.array([0.22, 0.20, 0.14, 0.06])})
    joints = Joints(wood, float(thick[0])) if level == 0 else None
    for limb in wood:
        trunk = limb.get("trunk", False)
        sides = (18, 10, 5)[level] if trunk else (12, 5, 3)[level]
        tube(plant.bark, limb, sides, (1, 1, 3)[level] if trunk else 1, plant.height, None,
             times=1 if trunk or level else 4, joints=joints)
    keep = (1.0, 0.8, 0.22)[level]
    grow = (1.0, 1.15, 1.9)[level]
    for index, (x, y, r, depth) in enumerate(PADS):
        centre = pine_at(x, y, depth)
        radius = r * 0.0085 * 1.08
        # The branch leaves the trunk a little below the pad.
        below = [k for k in range(len(line)) if line[k][2] < centre[2] - 0.15] or [1]
        k = min(below, key=lambda q: np.linalg.norm(line[q] - centre) + 0.3 * (centre[2] - line[q][2]))
        end = centre - UP * radius * 0.22
        out = (end - line[k]) * np.array([1, 1, 0])
        points, br = reach_for(rng, line[k], unit(out) + UP * 0.25, end, min(0.13, thick[k] * 0.6), 0.025, 0.12, 6)
        if level < 2 or index % 2 == 0:
            tube(plant.bark, {"p": points, "r": br}, (7, 4, 3)[level], (1, 2, 3)[level], plant.height, None)
        if level == 0:
            for q in (2, 4):
                spur = around(rng.uniform(0, math.tau))
                tip = points[q] + spur * radius * 0.7 + UP * 0.15
                twig, wr = reach_for(rng, points[q], spur + UP * 0.3, tip, br[q] * 0.6, 0.012, 0.2, 3)
                tube(plant.bark, {"p": twig, "r": wr}, 3, 1, plant.height, None)
        count = max(10, int(49 * radius ** 1.6 + 6))
        # One flank of each pad carries the mint new growth.
        lit = math.pi * (0.15 if centre[0] > line[k][0] else 0.85) + (index % 3 - 1) * 0.5
        for i in range(count):
            angle = i * 2.39996 + index
            spread = math.sqrt((i + 0.5) / count)
            order, tone = (i * 0.618034 + index * 0.29) % 1.0, rng.random()
            jitter = rng.normal(0, 1, 3)
            length = rng.uniform(0.46, 0.64)
            roll = rng.uniform(-1.2, 1.2)
            if order >= keep:
                continue
            flat = around(angle)
            dome = 1 - spread ** 2
            base = centre + flat * radius * spread * 0.55 + UP * radius * (0.34 * dome - 0.12) + jitter * 0.05
            way = unit(flat * (0.35 + 0.8 * spread) + UP * (0.15 + 0.85 * dome + 0.12 * jitter[2])
                       + np.array([0, 0, 0.0]))
            if i % 6 == 5:
                way = unit(flat - UP * 0.25)
            length = min(length, radius * 1.25) * grow
            side0 = unit(np.cross(UP, way) + flat * 0.01)
            face = unit(np.cross(way, side0))
            side = side0 * math.cos(roll) + face * math.sin(roll)
            # Mint new growth on the crown of the pad and on its outer side.
            frosted = spread > 0.55 and math.cos(angle - lit) > 0.45 and i % 6 != 5
            piece = "needle_tip" if frosted else ("needle_a" if i % 2 else "needle_b")
            steps = (2, 1, 1)[level]
            path = [base + way * length * t - UP * 0.07 * length * t * t for t in np.linspace(0, 1, steps + 1)]
            points2, normals, uvs = [], [], []
            cols = 3 if level == 0 else 2
            for s, p in enumerate(path):
                row, nrow, urow = [], [], []
                for j in range(cols):
                    u = j / (cols - 1)
                    lift = 0.07 * length * (1 - abs(u - 0.5) * 2) if level == 0 else 0.0
                    q = p + side * length * 0.92 * (u - 0.5) + UP * lift
                    n = unit((q - centre) / np.array([radius, radius, radius * 0.55]) + UP * 0.45)
                    row.append(q)
                    nrow.append(n)
                    urow.append((u, s / steps))
                points2.append(row)
                normals.append(nrow)
                uvs.append(urow)
            openness = float(np.clip(0.30 + 0.45 * spread + 0.35 * max(0.0, way[2]) + (0.25 if frosted else 0.0), 0, 1))
            plant.grid(piece, points2, normals, uvs, tone, 0.45, openness)
        # Shorter tufts out of the heart of the pad close the star its long ones leave. They have
        # their own generator: the wood and the first tufts stay where they were.
        more = np.random.default_rng(1700 + index)
        for i in range(int((0.9 + 1.0 * radius) * (6, 5, 0)[level])):
            angle = i * 2.39996 + index * 1.3 + 0.8
            spread = (0.25, 0.62, 0.85)[i % 3]
            flat = around(angle)
            lift = 0.42 * (1 - spread ** 2) + (0.16 if i % 3 else 0.05)
            base = centre + flat * radius * spread * 0.62 + UP * radius * lift
            way = unit(flat * (0.55 + 0.5 * spread) + UP * more.uniform(0.25, 0.85))
            length = min(more.uniform(0.36, 0.48), radius) * (1.0, 1.2, 1.0)[level]
            roll = more.uniform(-0.9, 0.9)
            side0 = unit(np.cross(UP, way) + flat * 0.01)
            side = side0 * math.cos(roll) + unit(np.cross(way, side0)) * math.sin(roll)
            normal = unit(flat * spread + UP * (1.1 - 0.5 * spread))
            frosted = spread > 0.55 and math.cos(angle - lit) > 0.45
            steps = (2, 1, 1)[level]
            path = [base + way * length * t - UP * 0.10 * length * t * t for t in np.linspace(0, 1, steps + 1)]
            plant.strip("needle_tip" if frosted else ("needle_a" if i % 2 else "needle_b"), path, [length * 0.92] * (steps + 1),
                        side, more.random(), 0.45, fold=0.07 * length if level == 0 else 0.0, normal=normal,
                        openness=0.55 + 0.35 * spread)
        # Icicles under the rim of the pads.
        for i in range(2 if r > 66 else 1):
            angle = math.pi * (1.25 + 0.5 * i) + rng.uniform(-0.7, 0.7) + (math.pi if index % 3 == 0 else 0)
            at = centre + around(angle) * radius * rng.uniform(0.6, 0.95) - UP * radius * rng.uniform(0.08, 0.22)
            long = rng.uniform(0.28, 0.62)
            if level == 2 and (i or index % 3):
                continue
            path = [at + UP * 0.04, at - UP * long]
            a = around(angle + math.pi / 2)
            for side in (a, around(angle)) if level == 0 else (a,):
                plant.strip("icicle", path, [long * 0.30 * grow ** 0.5] * 2, side, 0.6, share=0.45,
                            normal=unit(around(angle) + UP * 0.4), openness=1.0)


# --- catkin birch --------------------------------------------------------------------------

# Pixels of the birch on the plate (foot at x 265, y 640; 0.0054 m a pixel): (x, y, depth).
STEMS = [
    ([(205, 655, 0), (165, 560, -0.05), (112, 470, -0.1), (130, 380, -0.1), (188, 290, -0.05), (200, 195, 0),
      (250, 130, 0.05), (262, 75, 0.1)], 0.095),
    ([(250, 655, 0.1), (250, 540, 0.15), (235, 450, 0.2), (175, 405, 0.25), (105, 335, 0.3), (78, 255, 0.35),
      (35, 215, 0.4)], 0.085),
    ([(290, 655, -0.05), (300, 545, -0.1), (345, 470, -0.2), (420, 470, -0.3), (475, 500, -0.35), (512, 488, -0.4)], 0.07),
    ([(275, 650, 0.15), (290, 520, 0.3), (285, 420, 0.4), (330, 330, 0.45), (380, 240, 0.5), (385, 150, 0.5),
      (420, 90, 0.55), (500, 25, 0.6)], 0.07),
    ([(188, 290, -0.05), (262, 272, -0.2), (330, 292, -0.35), (400, 270, -0.45), (455, 225, -0.5), (470, 150, -0.5)], 0.035),
    ([(200, 195, 0), (160, 115, -0.2), (100, 140, -0.35), (60, 210, -0.45)], 0.024),
    ([(250, 130, 0.05), (330, 110, -0.15), (365, 55, -0.25), (362, 15, -0.3)], 0.022),
    ([(105, 335, 0.3), (95, 420, 0.1), (60, 470, -0.05), (20, 480, -0.15)], 0.022),
    ([(130, 380, -0.1), (60, 340, -0.2), (22, 300, -0.3)], 0.02),
    ([(345, 470, -0.2), (385, 400, -0.25), (440, 380, -0.3), (495, 340, -0.35), (520, 300, -0.4)], 0.032),
    ([(420, 470, -0.3), (470, 440, -0.15), (512, 395, -0.05), (505, 355, 0)], 0.02),
    ([(380, 240, 0.5), (445, 190, 0.3), (490, 90, 0.25), (520, 70, 0.2)], 0.022),
    ([(285, 420, 0.4), (215, 345, 0.55), (205, 250, 0.6), (135, 190, 0.7)], 0.025),
    ([(235, 450, 0.2), (245, 370, -0.1), (290, 340, -0.3), (268, 300, -0.4)], 0.02),
    ([(170, 560, -0.05), (110, 540, 0.0), (80, 500, 0.05), (45, 440, 0.1)], 0.02),
]
CATKINS = [(135, 180), (258, 70), (272, 78), (415, 230), (432, 215), (470, 165), (487, 178), (410, 265), (128, 318),
           (265, 340), (312, 300), (515, 375), (524, 392), (398, 455), (40, 462), (26, 470), (478, 525), (494, 540),
           (168, 130), (352, 215)]
BIRCH_LEAVES = [(372, 122), (462, 126), (490, 132), (328, 362), (397, 366), (348, 408), (215, 498), (356, 510),
                (272, 327), (225, 492), (505, 492), (90, 345)]


def birch(plant, _):
    rng = np.random.default_rng(17)
    level = plant.level

    def at(x, y, d):
        return np.array([(x - 265) * 0.0054, d, (640 - y) * 0.0054])

    tips, lines = [], []
    for n, (course, radius) in enumerate(STEMS):
        pts = [at(*p) for p in course]
        big = radius > 0.05
        steps = (len(pts) - 1) * (2 if level == 0 and big else 1)
        if level == 2:
            steps = 4 if big else 2
        line = smooth(pts, steps)
        thick = list(np.linspace(radius, radius * 0.28 if big else 0.008, steps + 1))
        lines.append(smooth(pts, 20))
        tips.append(pts[-1])
        if level == 2 and not big and n % 2 == 0:
            continue
        sides = (8 if big else 4, 5 if big else 3, 3)[level]
        plant.stalk("birch_bark" if radius > 0.028 else "twig", line, thick, sides, rng.random(), share=0.3)
    every = np.array([p for line in lines for p in line])
    # Short side twigs, each with a bud at its end.
    for n, line in enumerate(lines):
        for k in (7, 11, 15, 18):
            root = line[k]
            along = unit(line[k + 1] - line[k])
            way = unit(along * 0.6 + around(rng.uniform(0, math.tau)) * 0.8 + UP * rng.uniform(0.1, 0.8))
            end = root + way * rng.uniform(0.14, 0.34)
            tone = rng.random()
            if level == 2 or (level == 1 and k in (7, 15, 18)):
                continue
            mid = (root + end) * 0.5 + UP * 0.03
            plant.stalk("twig", [root, mid, end], [0.011, 0.008, 0.005], 3, tone, share=0.45)
            if level == 0:
                card(plant, "bud", end + way * 0.02, unit(np.cross(way, UP) + UP * 0.2), 0.055, math.pi / 2, tone)
    for tip in tips:
        if level < 2:
            card(plant, "bud", tip + UP * 0.025, np.array([0, -1.0, 0.2]), 0.075, math.pi / 2, 0.5)
    for i, (x, y) in enumerate(CATKINS):
        probe = np.array([(x - 265) * 0.0054, 0.0, (640 - y + 12) * 0.0054])
        root = every[np.argmin(np.linalg.norm((every - probe)[:, [0, 2]], axis=1))]
        top = np.array([probe[0], root[1], (640 - y) * 0.0054])
        long, tone = rng.uniform(0.23, 0.34), rng.random()
        if level == 2 and i % 2:
            continue
        if level == 0:
            plant.stalk("twig", [root, (root + top) * 0.5 + UP * 0.04, top], [0.007, 0.005, 0.004], 3, tone, share=0.6)
        steps = (3, 2, 1)[level]
        swing = around(rng.uniform(0, math.tau)) * 0.035
        path = [top - UP * long * t + swing * t * t for t in np.linspace(0, 1, steps + 1)]
        for k, side in enumerate((np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))):
            if k and level == 2:
                continue
            plant.strip("catkin", path, [(0.085, 0.09, 0.13)[level]] * (steps + 1), side, tone, share=0.8,
                        normal=np.array([0.3, -1.0, 0.3]), openness=0.95)
    for i, (x, y) in enumerate(BIRCH_LEAVES):
        probe = np.array([(x - 265) * 0.0054, 0.0, (640 - y) * 0.0054])
        root = every[np.argmin(np.linalg.norm((every - probe)[:, [0, 2]], axis=1))]
        place = np.array([probe[0], root[1] - 0.02, probe[2]])
        tone = rng.random()
        if level == 2 and i % 3:
            continue
        for j in range(2 if level == 0 else 1):
            axis = unit(np.array([rng.uniform(-0.5, 0.5), -1.0, rng.uniform(-0.1, 0.6)]))
            shift = around(rng.uniform(0, 6.3)) * 0.05 * j + UP * 0.04 * j
            card(plant, "birch_leaf", place + shift, axis, 0.11 * (1.0, 1.15, 1.6)[level], rng.uniform(0, 6.3), tone,
                 share=0.8)


# --- purple saxifrage ----------------------------------------------------------------------

def saxifrage(plant, _):
    rng = np.random.default_rng(23)
    level = plant.level
    wide, high = np.array([0.46, 0.38]), 0.30

    def dome(i, n, low=0.0):
        angle = i * 2.39996
        s = math.sqrt((i + 0.5) / n)
        lump = 1 + 0.10 * math.sin(angle * 3 + s * 7)
        p = np.array([math.cos(angle) * wide[0] * s * lump, math.sin(angle) * wide[1] * s * lump,
                      max(0.015, high * math.sqrt(max(0.0, 1 - s * s * 0.94)) * lump - low)])
        normal = unit(np.array([p[0] / wide[0] ** 2, p[1] / wide[1] ** 2, (p[2] + 0.04) / high ** 2]))
        return p, normal

    # Core of the cushion, so that no gap shows the ground through it.
    rings, sectors = ((3, 16), (2, 10), (1, 8))[level]
    points, normals, uvs = [], [], []
    for i in range(rings + 1):
        s = i / rings
        row, nrow, urow = [], [], []
        for j in range(sectors + 1):
            a = math.tau * j / sectors
            z = high * 0.72 * math.cos(s * math.pi / 2)
            row.append(np.array([math.cos(a) * wide[0] * 0.66 * s, math.sin(a) * wide[1] * 0.66 * s, z]))
            nrow.append(unit(np.array([math.cos(a) * s, math.sin(a) * s, 1 - 0.6 * s])))
            urow.append((0.5 + 0.22 * s * math.cos(a), 0.5 + 0.22 * s * math.sin(a)))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid("rosette", points, normals, uvs, 0.3, 0.05, 0.35)
    # A skirt of rosettes that face outwards and reach the ground.
    for i in range((48, 24, 22)[level]):
        n = (48, 24, 22)[level]
        angle = math.tau * i / n + rng.uniform(-0.1, 0.1)
        low = 0.035 + 0.075 * (i % 2)
        far = 0.98 - 0.10 * (i % 2)
        p = np.array([math.cos(angle) * wide[0] * far, math.sin(angle) * wide[1] * far, low])
        size = rng.uniform(0.10, 0.13) * (1.0, 1.4, 1.9)[level]
        card(plant, "rosette", p, around(angle) + UP * rng.uniform(0.2, 0.8), size, rng.uniform(0, 6.3), rng.random(),
             cup=size * 0.18, share=0.1, openness=0.55)
    n = (125, 56, 30)[level]
    for i in range(n):
        p, normal = dome(i, n, 0.012)
        size = rng.uniform(0.085, 0.115) * (1.0, 1.35, 2.3)[level]
        card(plant, "rosette", p, normal, size, rng.uniform(0, 6.3), rng.random(), cup=size * 0.18,
             cells=2 if level == 0 else 1, share=0.15, openness=0.55 + 0.4 * p[2] / high)
    # Leafy shoots that break the outline.
    for i in range((34, 14, 6)[level]):
        angle = i * 2.39996 + 0.7
        s = rng.uniform(0.55, 1.0)
        foot = np.array([math.cos(angle) * wide[0] * s, math.sin(angle) * wide[1] * s,
                         high * math.sqrt(1 - s * s * 0.94) - 0.04])
        way = unit(around(angle) * s + UP * rng.uniform(0.6, 1.4))
        long = rng.uniform(0.09, 0.15) * (1.0, 1.1, 1.4)[level]
        path = [foot, foot + way * long]
        side = unit(np.cross(UP, way))
        tone = rng.random()
        for k in range(2 if level == 0 else 1):
            plant.strip("column", path, [long * 0.62] * 2, side if not k else np.cross(side, way), tone, share=0.5,
                        normal=unit(around(angle) + UP * 0.6))
    n = (56, 30, 11)[level]
    for i in range(n):
        p, normal = dome((i * 1.0), n)
        normal = unit(normal + np.array([0, -0.25, 0.25]) + rng.normal(0, 0.18, 3))
        size = rng.uniform(0.062, 0.080) * (1.0, 1.2, 1.9)[level]
        card(plant, "sax_flower", p + normal * 0.032 + rng.normal(0, 0.012, 3), normal, size, rng.uniform(0, 6.3),
             rng.random(), cup=size * 0.2, cells=2 if level == 0 else 1, share=0.3, openness=1.0)


# --- mountain avens ------------------------------------------------------------------------

def avens(plant, _):
    rng = np.random.default_rng(29)
    level = plant.level
    for i in range(34):
        angle = i * 2.39996
        way = around(angle)
        inner = i / 34
        root = way * 0.03 + UP * (0.015 + 0.05 * inner)
        length = rng.uniform(0.17, 0.27) * (1.0 - 0.25 * inner)
        rise, droop = rng.uniform(0.25, 0.6) + 0.7 * inner, rng.uniform(0.25, 0.55)
        tone, roll = rng.random(), rng.uniform(-0.35, 0.35)
        if i >= (34, 20, 9)[level]:
            continue
        if level == 0:
            plant.stalk("stem_green", [way * 0.01, root + way * 0.03 + UP * 0.02], [0.006, 0.004], 3, tone, share=0.2)
        leaf(plant, "avens_leaf", root + way * 0.025, way, length, length * 0.66 * (1.0, 1.15, 1.7)[level], rise,
             droop, tone, steps=(3, 2, 1)[level], fold=length * 0.07 if level == 0 else 0.0, roll=roll)
    blooms = [(np.array([-0.08, -0.03, 0.36]), np.array([-0.15, -0.75, 0.66]), 0.090),
              (np.array([0.13, 0.04, 0.40]), np.array([0.35, -0.35, 0.86]), 0.068)]
    for k, (top, axis, radius) in enumerate(blooms):
        axis = unit(axis)
        foot = np.array([0.02 * (k * 2 - 1), 0.0, 0.02])
        path = smooth([foot, foot + (top - foot) * 0.5 + np.array([0.04 * (k * 2 - 1), 0.02, 0.03]),
                       top - axis * 0.02], (6, 3, 2)[level])
        plant.stalk("stem_green", path, np.linspace(0.009, 0.006, len(path)), (6, 4, 3)[level], 0.5, share=0.6)
        card(plant, "daisy", top, axis, radius * 2 * (1.0, 1.04, 1.2)[level], math.pi / 2 + k, 0.5,
             cup=radius * 0.20, cells=(4, 2, 1)[level], share=0.7, openness=1.0)
        if level < 2:
            card(plant, "stamens", top + axis * 0.012, axis, radius * 0.72, 0.0, 0.5, share=0.7, openness=1.0)
            a, b = side_axes(axis)
            for j in range(5):
                ang = math.tau * j / 5 + 0.3
                card(plant, "cow_leaf", top - axis * 0.012 + (a * math.cos(ang) + b * math.sin(ang)) * radius * 0.3,
                     axis, radius * 0.6, ang - math.pi / 2, 0.4, share=0.7)
    # The closed bud and two thin runners.
    bud_at = np.array([0.24, -0.02, 0.25])
    path = smooth([np.array([0.03, 0, 0.03]), np.array([0.13, -0.01, 0.17]), bud_at], (5, 3, 2)[level])
    plant.stalk("stem_green", path, np.linspace(0.007, 0.005, len(path)), (5, 3, 3)[level], 0.4, share=0.6)
    revolve(plant, "poppy_bud", bud_at + UP * 0.045, UP + np.array([0.4, 0, 0]),
            [(0.0, 0.003), (0.018, 0.020), (0.038, 0.022), (0.052, 0.008)], (7, 5, 4)[level], 0.5)
    if level == 0:
        for s in (-1, 1):
            path = smooth([np.array([0, 0, 0.04]), np.array([0.09 * s, -0.08, 0.15]), np.array([0.17 * s, -0.11, 0.17]),
                           np.array([0.23 * s, -0.12, 0.13])], 6)
            plant.stalk("twig", path, np.linspace(0.004, 0.0015, 7), 3, 0.5, share=0.7)


# --- snow poppy ----------------------------------------------------------------------------

def poppy_flower(plant, top, axis, radius, open_, turn, tone):
    """Four broad petals in a bowl, a second ring of two inside."""
    level = plant.level
    a, b = side_axes(unit(axis))
    axis = unit(axis)
    rings = [(4, 1.0, 0.0, 0.0), (3, 0.82, 0.8, 0.010)] if level < 2 else [(4, 1.1, 0.0, 0.0)]
    for n, scale, shift, lift in rings:
        for j in range(n):
            ang = math.tau * j / n + turn + shift
            out = a * math.cos(ang) + b * math.sin(ang)
            side = np.cross(axis, out)
            steps = (3, 2, 1)[level]
            path = [top + axis * lift + out * radius * scale * math.sin(t * 1.45 * open_)
                    + axis * radius * scale * (t * (1.25 - open_) + 0.28 * t * t) for t in np.linspace(0, 1, steps + 1)]
            widths = [radius * scale * w for w in np.interp(np.linspace(0, 1, steps + 1), [0, 0.45, 1], [0.35, 1.45, 1.75])]
            cols = (5, 3, 2)[level]
            points, normals, uvs = [], [], []
            for i, p in enumerate(path):
                row, nrow, urow = [], [], []
                for c in range(cols):
                    u = c / (cols - 1)
                    bend = (abs(u - 0.5) * 2) ** 2
                    wave = 0.04 * radius * math.sin(u * 17 + j) * (i / steps)
                    row.append(p + side * widths[i] * (u - 0.5) + axis * (bend * 0.16 * radius + wave))
                    nrow.append(unit(axis - out * 0.45 + side * (0.5 - u) * 0.5))
                    urow.append((u, i / steps))
                points.append(row)
                normals.append(nrow)
                uvs.append(urow)
            plant.grid("poppy_petal", points, normals, uvs, tone + 0.05 * j, 0.75, 1.0)


def poppy(plant, _):
    rng = np.random.default_rng(37)
    level = plant.level
    for i in range(26):
        angle = i * 2.39996
        way = around(angle)
        inner = i / 26
        length = rng.uniform(0.14, 0.26) * (1.0 - 0.2 * inner)
        rise, droop = rng.uniform(0.2, 0.55) + 0.8 * inner, rng.uniform(0.2, 0.5)
        tone, roll = rng.random(), rng.uniform(-0.4, 0.4)
        if i >= (26, 15, 7)[level]:
            continue
        leaf(plant, "poppy_leaf", way * 0.02 + UP * (0.01 + 0.04 * inner), way, length,
             length * 0.62 * (1.0, 1.2, 1.7)[level], rise, droop, tone, steps=(3, 2, 1)[level],
             fold=length * 0.08 if level == 0 else 0.0, roll=roll)

    def stem(course, r=0.0085):
        path = smooth([np.array(p) for p in course], (9, 5, 3)[level])
        plant.stalk("stem_green", path, np.linspace(r * 1.2, r * 0.8, len(path)) * (1.0, 1.1, 1.6)[level],
                    (6, 4, 3)[level], 0.5, share=0.75)
        if level == 0:
            # Bristles on the stalk.
            for k in range(1, len(path) - 1):
                for j in range(2):
                    out = around(rng.uniform(0, math.tau))
                    side = unit(np.cross(path[k + 1] - path[k], out))
                    plant.strip("stem_green", [path[k], path[k] + out * 0.022 + UP * 0.006], [0.0022, 0.0004], side,
                                0.9, share=0.75)
        return path

    stem([(0, 0, 0.01), (-0.02, 0, 0.26), (0.03, -0.02, 0.46), (0.08, -0.03, 0.585)])
    poppy_flower(plant, np.array([0.08, -0.03, 0.585]), np.array([0.05, -0.6, 0.8]), 0.095, 0.80, 0.4, 0.5)
    stem([(0.02, 0, 0.01), (0.05, 0.02, 0.24), (0.14, 0.02, 0.39), (0.24, 0.0, 0.44)])
    poppy_flower(plant, np.array([0.24, 0.0, 0.44]), np.array([0.9, -0.15, 0.45]), 0.088, 0.48, 0.2, 0.55)
    if level < 2:
        card(plant, "stamens", np.array([0.083, -0.045, 0.610]), np.array([0.05, -0.6, 0.8]), 0.065, 0.0, 0.5, share=0.75)
        revolve(plant, "poppy_bud", np.array([0.082, -0.05, 0.640]), np.array([0.05, -0.6, 0.8]),
                [(0.0, 0.004), (0.008, 0.014), (0.028, 0.012), (0.04, 0.004)], 6, 0.5, share=0.75)
    bud_profile = [(0.0, 0.006), (0.012, 0.027), (0.035, 0.037), (0.062, 0.030), (0.080, 0.008)]
    stem([(-0.01, 0, 0.01), (-0.08, 0.01, 0.22), (-0.11, 0.01, 0.37), (-0.165, 0.0, 0.43)], 0.007)
    revolve(plant, "poppy_bud", np.array([-0.195, 0.0, 0.475]), np.array([-0.5, 0, 0.8]), bud_profile,
            (8, 5, 4)[level], 0.5, share=0.75)
    stem([(-0.02, 0, 0.01), (-0.09, -0.02, 0.19), (-0.17, -0.02, 0.29), (-0.22, -0.02, 0.265), (-0.232, -0.02, 0.235)],
         0.0065)
    revolve(plant, "poppy_bud", np.array([-0.232, -0.02, 0.238]), np.array([0.05, 0, 1.0]), bud_profile,
            (8, 5, 4)[level], 0.45, share=0.75)
    if level < 2:
        # Yellow shows at the mouth of the nodding bud.
        card(plant, "poppy_petal", np.array([-0.232, -0.035, 0.160]), np.array([0, -1, 0]), 0.034, -math.pi / 2, 0.5)


# --- ice bells -----------------------------------------------------------------------------

def icebell(plant, _):
    rng = np.random.default_rng(43)
    level = plant.level
    for i in range(22):
        angle = i * 2.39996
        way = around(angle)
        length = rng.uniform(0.18, 0.42)
        rise, droop = rng.uniform(0.35, 1.4), rng.uniform(0.3, 0.9)
        tone, roll = rng.random(), rng.uniform(-0.5, 0.5)
        if i >= (22, 13, 7)[level]:
            continue
        leaf(plant, "dark_leaf", way * 0.02 + UP * 0.01, way, length * 0.8, length * 0.14 * (1.0, 1.25, 1.8)[level],
             rise, droop, tone, steps=(4, 2, 1)[level], fold=0.006 if level == 0 else 0.0, roll=roll)
    # (stem course, height of the bell, its radius)
    bells = [
        ([(0.01, 0, 0), (0.0, 0, 0.36), (0.05, -0.01, 0.70), (0.15, -0.02, 0.855), (0.25, -0.03, 0.825)], 0.245, 0.122),
        ([(0.03, -0.02, 0), (0.035, -0.05, 0.28), (0.07, -0.09, 0.47), (0.125, -0.13, 0.535), (0.19, -0.15, 0.49)], 0.215, 0.108),
        ([(-0.02, 0, 0), (-0.05, -0.02, 0.32), (-0.13, -0.04, 0.555), (-0.22, -0.05, 0.575), (-0.275, -0.05, 0.53)], 0.145, 0.070),
        ([(-0.005, 0.03, 0), (-0.01, 0.11, 0.42), (-0.01, 0.16, 0.66), (-0.07, 0.18, 0.775), (-0.13, 0.19, 0.74)], 0.175, 0.086),
    ]
    for k, (course, high, radius) in enumerate(bells):
        path = smooth([np.array(p) for p in course], (12, 6, 3)[level])
        plant.stalk("stem_dark", path, np.linspace(0.014, 0.006, len(path)) * (1.0, 1.15, 1.6)[level], (6, 4, 3)[level],
                    0.5, share=0.55)
        top = path[-1]
        away = unit((path[-1] - path[-2]) * np.array([1, 1, 0]) + np.array([1e-4, 0, 0]))
        axis = unit(UP - away * 0.18)
        profile = [(0.0, 0.10), (0.06, 0.46), (0.18, 0.72), (0.38, 0.80), (0.62, 0.82), (0.82, 0.92), (1.0, 1.18)]
        if level == 1:
            profile = [profile[0], profile[2], profile[4], profile[6]]
        if level == 2:
            profile = [profile[0], profile[3], profile[6]]
        profile = [(d * high, r * radius) for d, r in profile]
        revolve(plant, "glass", top, axis, profile, (20, 10, 5)[level], 0.5 + 0.1 * k, share=0.6,
                scallop=0.13 if level < 2 else 0.0, turn=k, openness=1.0)
        a, b = side_axes(axis)
        if level < 2:
            # Dark calyx that clasps the shoulder.
            for j in range(5):
                out = a * math.cos(j * math.tau / 5 + k) + b * math.sin(j * math.tau / 5 + k)
                pts = [top + axis * 0.012, top + out * radius * 0.45 - axis * high * 0.06,
                       top + out * radius * 0.78 - axis * high * 0.27]
                plant.strip("dark_leaf", pts, [radius * 0.22, radius * 0.34, radius * 0.03], np.cross(axis, out), 0.4,
                            share=0.6, normal=unit(out + axis))
        if level == 0:
            # The clapper of ice inside, and drops at the points of the rim.
            revolve(plant, "glass", top - axis * high * 0.25, axis,
                    [(0.0, 0.004), (high * 0.38, radius * 0.16), (high * 0.62, radius * 0.24), (high * 0.72, 0.004)],
                    7, 0.8, share=0.6)
            for j in range(5):
                ang = (math.tau * j - k) / 5
                out = a * math.cos(ang) + b * math.sin(ang)
                drop = top - axis * high * 1.08 + out * radius * 1.3
                long = high * (0.22 if j % 2 else 0.34)
                plant.strip("icicle", [drop + UP * 0.01, drop - UP * long], [long * 0.36] * 2,
                            np.cross(axis, out), 0.7, share=0.6, normal=out, openness=1.0)
        # Side thorns on the stalk.
        if level < 2:
            for q in (len(path) // 2, len(path) * 3 // 4):
                out = unit(np.array([math.cos(k * 2 + q), math.sin(k * 2 + q) * 0.4, 0.0]))
                thorn = [path[q], path[q] + out * 0.035 + UP * 0.035, path[q] + out * 0.045 + UP * 0.075]
                plant.stalk("stem_dark", thorn, [0.006, 0.004, 0.001], 3, 0.5, share=0.55)


# --- cowberry ------------------------------------------------------------------------------

def cowberry(plant, _):
    rng = np.random.default_rng(47)
    level = plant.level

    def body(x, y):
        """Height of the mound at (x, y)."""
        s = (x / 0.55) ** 2 + (y / 0.40) ** 2
        return 0.44 * math.sqrt(max(0.0, 1 - s)) * (1 + 0.14 * math.sin(x * 13 + y * 9)) + 0.03

    # Trailing woody stems; their ends carry the berries and the bells.
    runners = [
        [(0.05, 0, 0.10), (0.30, -0.14, 0.13), (0.45, -0.20, 0.045), (0.62, -0.20, 0.03), (0.74, -0.24, 0.07)],
        [(0, 0, 0.12), (-0.24, -0.22, 0.10), (-0.45, -0.34, 0.035), (-0.64, -0.36, 0.06)],
        [(0, 0, 0.14), (0.28, 0.02, 0.28), (0.55, -0.02, 0.30), (0.78, -0.03, 0.23)],
        [(0, 0, 0.14), (-0.30, -0.02, 0.27), (-0.55, -0.08, 0.20), (-0.68, -0.08, 0.26)],
        [(0, 0, 0.14), (-0.16, 0.06, 0.34), (-0.34, 0.02, 0.43), (-0.45, -0.02, 0.50)],
        [(0, 0, 0.14), (0.18, 0.10, 0.34), (0.32, 0.06, 0.43), (0.40, 0.02, 0.49)],
        [(0, 0, 0.10), (0.20, 0.26, 0.20), (0.44, 0.32, 0.16), (0.58, 0.36, 0.20)],
        [(0, 0, 0.10), (-0.22, 0.24, 0.22), (-0.42, 0.30, 0.14), (-0.55, 0.36, 0.14)],
    ]
    tips = []
    for k, course in enumerate(runners):
        path = smooth([np.array(p) for p in course], (8, 4, 2)[level])
        if level == 0 or k % (1 + level) == 0:
            plant.stalk("vine", path, np.linspace(0.015, 0.006, len(path)) * (1.0, 1.1, 1.7)[level], (4, 3, 3)[level],
                        rng.random(), share=0.15)
        tips.append(path[-1])
        fine = smooth([np.array(p) for p in course], 16)
        for q in range(5, 17):
            for m in range(2):
                way = around(rng.uniform(0, math.tau))
                length, tone = rng.uniform(0.070, 0.105), rng.random()
                rise = rng.uniform(0.0, 0.8)
                if level == 1 and (q * 2 + m) % 4 or level == 2 and (q * 2 + m) % 16:
                    continue
                red = rng.random() < (0.42 if q > 12 or k in (0, 1) else 0.16)
                leaf(plant, "cow_red" if red else "cow_leaf", fine[q] + UP * 0.008, way,
                     length * (1.0, 1.35, 2.2)[level], length * 0.68 * (1.0, 1.35, 2.2)[level], rise, 0.3, tone,
                     steps=1, share=0.4, roll=rng.uniform(-0.3, 0.3))
    # The heart of the mound: shoots of small leaves.
    for i in range((20, 12, 8)[level]):
        n = (20, 12, 8)[level]
        angle = i * 2.39996
        s = math.sqrt((i + 0.5) / n)
        x, y = math.cos(angle) * 0.50 * s, math.sin(angle) * 0.36 * s
        way = unit(around(angle) * (0.2 + 0.9 * s) + UP * rng.uniform(0.5, 1.1))
        length = rng.uniform(0.15, 0.22) * (1.0, 1.55, 2.1)[level]
        foot = np.array([x, y, body(x, y) - 0.12])
        side = unit(np.cross(UP, way) + rng.normal(0, 0.4, 3))
        tone = rng.random()
        path = [foot, foot + way * length * 0.55 + UP * 0.012, foot + way * length]
        plant.strip("cow_sprig", path if level == 0 else path[::2], [length * 0.85] * (3 if level == 0 else 2), side,
                    tone, share=0.45, normal=unit(around(angle) * s + UP))
    # A low fringe of shoots that closes the foot of the mound.
    for i in range((6, 4, 0)[level]):
        angle = math.tau * i / (6, 4, 0)[level] + rng.uniform(-0.15, 0.15)
        foot = np.array([math.cos(angle) * 0.34, math.sin(angle) * 0.25, 0.04])
        way = unit(around(angle) + UP * rng.uniform(0.15, 0.6))
        length = rng.uniform(0.18, 0.25) * (1.0, 1.3, 1.0)[level]
        path = [foot, foot + way * length * 0.55 + UP * 0.015, foot + way * length]
        plant.strip("cow_sprig", path if level == 0 else path[::2], [length * 0.85] * (3 if level == 0 else 2),
                    unit(np.cross(UP, way) + UP * rng.uniform(-0.4, 0.4)), rng.random(), share=0.3,
                    normal=unit(around(angle) * 0.5 + UP))
    # Whorls of leaves at the end of every shoot: the skin of the mound, leaf by leaf, over painted
    # tufts that close it; patches gone red with the frost, as on the plate.
    skin = np.random.default_rng(1047)
    many = (72, 44, COW_FAR)[level]
    for i in range(many):
        angle = i * 2.39996 + 0.9
        s = math.sqrt((i + 0.5) / many) * 1.20
        x, y = math.cos(angle) * 0.53 * s, math.sin(angle) * 0.385 * s
        z = max(0.055, body(x, y) - 0.01 + skin.uniform(-0.03, 0.03))
        axis = unit(np.array([x * 2.4, y * 3.2, 0.75]) + skin.normal(0, 0.16, 3))
        at = np.array([x, y, z])
        patch = math.sin(x * 7 + 1.0) + math.sin(y * 9 + x * 4)
        size = skin.uniform(0.155, 0.205) * (1.0, 1.23, 2.25)[level]
        card(plant, "cow_tuft", at, axis, size, skin.uniform(0, 6.3), skin.random(), cup=0.02 if level == 0 else 0.0,
             cells=1, share=0.4, openness=0.62 + 0.25 * s)
        if level == 0 or level == 1 and i % 2 == 0:
            a, b = side_axes(axis)
            turn = skin.uniform(0, 6.3)
            for j in range((4, 3)[level]):
                ang = turn + math.tau * j / (4, 3)[level]
                out = a * math.cos(ang) + b * math.sin(ang)
                long = skin.uniform(0.070, 0.105) * (1.0, 1.4)[level]
                red = skin.random() < (0.62 if patch > 0.5 else 0.14)
                lush.blade3d(plant, "cow_red" if red else "cow_leaf", at + axis * 0.012, unit(out + axis * skin.uniform(0.3, 1.0)),
                             axis, long, long * 0.72, skin.random(), 0.45, 0.95, steps=2 if level == 0 and j < 3 else 1,
                             sag=0.18 if level == 0 and j < 3 else 0.0)
    # Berries in clusters.
    clusters = [(-0.44, -0.10, 0.46, 2), (-0.16, -0.39, 0.27, 4), (0.22, -0.37, 0.36, 4), (0.53, -0.12, 0.35, 3),
                (-0.50, -0.36, 0.08, 2), (0.06, -0.24, 0.46, 2), (0.66, -0.23, 0.08, 1), (0.40, 0.24, 0.30, 2)]
    profile = [(0.0, 0.010), (0.010, 0.027), (0.030, 0.031), (0.048, 0.025), (0.057, 0.008)]
    for c, (x, y, z, n) in enumerate(clusters):
        for j in range(n):
            at = np.array([x, y, z]) + np.array([(j % 2) * 0.052 - 0.02, -0.015 * (j % 3), -0.036 * (j // 2)
                                                 + 0.012 * (j % 2)])
            if level == 2 and j > 0 or level == 1 and j > 2:
                continue
            prof = profile if level == 0 else [profile[0], profile[2], profile[4]]
            grow = (1.0, 1.05, 1.4)[level]
            revolve(plant, "berry", at + UP * 0.037 * grow, UP + np.array([0, 0.3, 0]),
                    [(d * grow * 1.22, r * grow * 1.22) for d, r in prof], (6, 4, 3)[level], rng.random(), share=0.4)
    # Pink-white bells at the tips of the runners.
    bell = [(0.0, 0.003), (0.010, 0.017), (0.033, 0.020), (0.048, 0.015), (0.056, 0.019)]
    for k, tip in enumerate(tips):
        for j in range((3, 2, 1)[level] if k < 6 else 1):
            at = tip + np.array([(j - 1) * 0.034, -0.012 * (j % 2), 0.035 - 0.012 * abs(j - 1)])
            if level == 2 and k % 2:
                continue
            prof = [bell[0], bell[2], bell[4]]
            grow = (1.0, 1.15, 1.6)[level]
            revolve(plant, "pink_bell", at, UP + np.array([0.3 * (1 - j), 0, 0]),
                    [(d * grow, r * grow) for d, r in prof], (5, 4, 3)[level], rng.random(), share=0.45,
                    scallop=0.10 if level == 0 else 0.0, turn=k)
    lush.clamp(plant.leaves, (-0.78, -0.517, 0.006), (0.854, 0.487, 0.626))


# --- coral lichen --------------------------------------------------------------------------

def lichen(plant, _):
    level = plant.level
    rng = np.random.default_rng(53)

    def branch(start, way, length, radius, depth):
        # Antlers stay in a fan: they spread along x far more than along y.
        way = unit(way)
        bend = np.array([rng.uniform(-0.35, 0.35), rng.uniform(-0.15, 0.15), rng.uniform(0.0, 0.4)])
        mid = start + way * length * 0.55 + bend * length * 0.25
        end = start + unit(way + bend * 0.7) * length
        sides = (5, 3, 3)[level]
        leafy = depth == 0
        tip_r = radius * (0.62 if leafy else 0.76)
        tone = rng.random()
        show = level < 2 or depth >= 1
        if show:
            fat = (1.0, 1.1, 1.15)[level]
            points = [start, mid, end] if level == 0 else [start, end]
            radii = [radius, (radius + tip_r) * 0.5, tip_r] if level == 0 else [radius, tip_r]
            if leafy and level < 2:
                points = points + [end + unit(end - mid) * tip_r * 1.6]
                radii = radii + [tip_r * 0.15]
            elif level == 2:
                radii = [radius, tip_r * 0.35]
            plant.stalk("coral", points, [r * fat for r in radii], sides, tone, share=0.2)
        if depth == 0:
            return
        along = unit(end - mid)
        turn = rng.uniform(0.55, 0.95)
        across = unit(np.cross(along, np.array([0, 1.0, 0])))
        for s in (-1, 1):
            child = along * 0.8 + across * s * turn + np.array([0, rng.uniform(-0.3, 0.3), 0.35])
            branch(end - along * 0.01, child, length * rng.uniform(0.66, 0.86), tip_r * 0.92, depth - 1)
        if depth >= 2 and (level == 0 or depth >= 3):
            child = across * rng.choice([-1.0, 1.0]) + UP * 0.6 + np.array([0, rng.uniform(-0.4, 0.4), 0])
            branch(mid, child, length * 0.5, tip_r * 0.75, 0)

    trunks = [(-0.26, -0.02, -0.75, 0.05, 2), (-0.12, -0.06, -0.30, -0.15, 3), (0.0, 0.05, 0.02, 0.05, 3),
              (0.13, -0.03, 0.35, -0.10, 3), (0.24, 0.04, 0.80, 0.08, 2), (-0.05, 0.13, -0.15, 0.45, 2),
              (0.08, -0.14, 0.15, -0.45, 2)]
    for x, y, lx, ly, depth in trunks:
        tall = (0.21, 0.29, 0.34)[depth - 1]
        branch(np.array([x, y, -0.02]), np.array([lx, ly, 1.0]), tall, 0.072 if depth == 3 else 0.056, depth)
    # The small dark shrublet that shelters at its foot.
    for i in range((40, 18, 6)[level]):
        side = 1 if i % 2 else -1
        root = np.array([side * rng.uniform(0.18, 0.36), rng.uniform(-0.22, 0.10), 0.0])
        way = unit(around(rng.uniform(0, 6.3)) * 0.6 + np.array([side * 0.5, -0.2, 0]))
        long = rng.uniform(0.10, 0.20) * (1.0, 1.1, 1.5)[level]
        end = root + way * long * 0.6 + UP * long
        plant.strip("column", [root, end], [long * 0.55] * 2, unit(np.cross(UP, way) + rng.normal(0, 0.3, 3)),
                    rng.random() * 0.4, share=0.4, normal=unit(way + UP))


# --- frostweed -----------------------------------------------------------------------------

def frostweed(plant, _):
    """The green water weed seen inside the ice on the plate."""
    rng = np.random.default_rng(59)
    level = plant.level
    courses = [
        [(0.0, 0, 0), (-0.14, 0.0, 0.12), (-0.24, -0.02, 0.34), (-0.27, -0.02, 0.66)],
        [(0.02, 0, 0), (0.18, -0.02, 0.07), (0.30, -0.03, 0.27), (0.29, -0.03, 0.55), (0.20, -0.02, 0.73)],
        [(0.0, 0.02, 0), (0.0, 0.10, 0.24), (-0.05, 0.12, 0.45), (-0.02, 0.12, 0.62)],
        [(-0.01, -0.02, 0), (-0.08, -0.11, 0.16), (-0.07, -0.14, 0.34)],
        [(0.02, -0.01, 0), (0.09, -0.08, 0.17), (0.12, -0.10, 0.39)],
        [(0.0, 0.0, 0), (0.12, 0.12, 0.16), (0.15, 0.15, 0.36)],
        [(-0.02, 0.0, 0), (-0.18, 0.10, 0.09), (-0.30, 0.12, 0.22)],
    ]
    for k, course in enumerate(courses):
        if level == 2 and k > 4:
            break
        path = smooth([np.array(p) for p in course], (10, 5, 3)[level])
        plant.stalk("stem_green", path, np.linspace(0.011, 0.004, len(path)) * (1.0, 1.2, 1.7)[level], (5, 3, 3)[level],
                    rng.random(), share=0.7)
        fine = smooth([np.array(p) for p in course], 30)
        total = sum(float(np.linalg.norm(fine[i + 1] - fine[i])) for i in range(30))
        n = max(2, int(total / (0.085, 0.14, 0.22)[level]))
        for i in range(n):
            q = 3 + int(24 * i / n)
            along = unit(fine[q + 3] - fine[q])
            a, b = side_axes(along)
            tone = rng.random()
            for j in range((3, 2, 2)[level]):
                ang = math.tau * j / (3, 2, 2)[level] + i * 1.1 + k
                way = unit(along * 0.9 + (a * math.cos(ang) + b * math.sin(ang)) * 0.75)
                long = rng.uniform(0.12, 0.17) * (1.0, 1.25, 1.7)[level]
                plant.strip("shoot", [fine[q], fine[q] + way * long], [long * 0.62] * 2,
                            unit(np.cross(way, a * math.sin(ang) - b * math.cos(ang))), tone, share=0.75,
                            normal=unit(way * 0.3 + UP))
        # The crown of paddle leaves at the tip.
        end, along = fine[-1], unit(fine[-1] - fine[-3])
        a, b = side_axes(along)
        for j in range((7, 5, 3)[level]):
            ang = math.tau * j / (7, 5, 3)[level] + k
            way = unit(along * (0.35 if j % 2 else 1.2) + (a * math.cos(ang) + b * math.sin(ang)) * 0.8)
            long = rng.uniform(0.075, 0.11) * (1.0, 1.2, 1.7)[level]
            path = [end, end + way * long * 0.6 + UP * 0.008, end + way * long]
            plant.strip("cow_leaf", path if level == 0 else path[::2], [long * 0.45] * (3 if level == 0 else 2),
                        np.cross(along, way), 0.85, share=0.8, normal=unit(UP + way * 0.2))


PLANTS = {
    "pine_frost_a": (pine, 10.6),
    "birch_catkin_a": (birch, 3.4),
    "saxifrage_a": (saxifrage, 0.38),
    "avens_a": (avens, 0.45),
    "poppy_snow_a": (poppy, 0.68),
    "icebell_a": (icebell, 0.88),
    "cowberry_a": (cowberry, 0.55),
    "lichen_coral_a": (lichen, 0.75),
    "frostweed_a": (frostweed, 0.8),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    paint.build(LAYOUT).save(OUT / "textures/tree_floe_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
