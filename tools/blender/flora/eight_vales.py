"""Flora of the Eight Vales from plate 214: the eight-branched golden fan tree, wall wisteria,
persimmon, hydrangea, red spider lily, trumpet gentian, white starwort, red plume grass, lotus,
cliff juniper and purple bellflower. Atlas and three levels of detail each.

The bark mesh is painted in game with the oak bark; the dark wood of the persimmon and the
stems of the small plants are painted in the atlas and live on the leaf mesh.

Usage: python tools/blender/flora/eight_vales.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_openland as lush  # noqa: E402
from atlas import rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import export  # noqa: E402
from tree_textures import INK, lerp  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"
ATLAS_NAME = "tree_eight_vales_flora_leaves.png"


# --- painters ------------------------------------------------------------------------------

def ginkgo(piece, root, angle, size, colour, vein_to=None):
    """One fan leaf: a short stalk, a wide scalloped fan with a notch and radiating veins.
    `size` is in units of the piece width."""
    aspect = piece.w / piece.h

    def place(a, r):
        return (root[0] + math.cos(a) * r, root[1] + math.sin(a) * r * aspect)

    heart = place(angle, size * 0.26)

    def fan(a, r):
        return (heart[0] + math.cos(a) * r, heart[1] + math.sin(a) * r * aspect)

    spread = 1.12
    rim = []
    for i in range(29):
        t = i / 28
        a = angle - spread + 2 * spread * t
        r = size * (0.70 + 0.07 * math.sin(t * math.pi) + 0.025 * math.sin(t * 43))
        r *= 1 - 0.24 * math.exp(-(((t - 0.5) / 0.055) ** 2))
        rim.append(fan(a, r))
    edge = lerp(colour, INK, 0.50)
    piece.line([root, heart], lerp(colour, INK, 0.35), 4.5)
    outline = [heart] + rim
    piece.shape(outline, lerp(colour, (255, 246, 180), 0.16))
    piece.shape([heart] + rim[14:], lerp(colour, vein_to or (40, 60, 60), 0.20))
    for k in range(11):
        t = (k + 0.5) / 11
        end = rim[int(t * 28)]
        tip = (heart[0] + (end[0] - heart[0]) * 0.92, heart[1] + (end[1] - heart[1]) * 0.92)
        piece.line([heart, tip], lerp(colour, INK, 0.22) if k % 2 else lerp(colour, (255, 244, 190), 0.4), 1.7)
    piece.line(outline + [heart], edge, 2.6)


def fan_cluster(piece, rng, colours, shade):
    """A spur of ginkgo leaves seen face on: rows of fans spread from the bottom centre."""
    piece.line([(0.5, 0.0), (0.5, 0.34)], rgb("#4E5560"), 9)
    for row, (count, reach, size, open_) in enumerate([(5, 0.21, 0.28, 1.2), (4, 0.12, 0.28, 0.95), (3, 0.02, 0.28, 0.75)]):
        for k in range(count):
            side = k / (count - 1) - 0.5
            angle = math.pi / 2 - side * 2 * open_ + rng.uniform(-0.15, 0.15)
            root = (0.5 + math.cos(angle) * reach, 0.14 + math.sin(angle) * reach)
            colour = colours[rng.integers(0, len(colours))]
            piece.line([(0.5, 0.14), root], rgb("#59604C"), 3.5)
            ginkgo(piece, root, angle, size * rng.uniform(0.9, 1.08), colour, shade)


def fallen_fan(piece):
    ginkgo(piece, (0.5, 0.04), math.pi / 2, 0.88, rgb("#EDB12E"), rgb("#B86E18"))


def raceme(piece, rng, deep, mid, light):
    """A hanging cluster of pea flowers, broad at the top and ending in small buds."""
    piece.line([(0.5, 1.0), (0.48, 0.55), (0.52, 0.06)], rgb("#6E7A3C"), 3.0)
    for k in range(150):
        t = (k / 150) ** 0.95
        y = 0.97 - 0.94 * t
        half = 0.40 * (1 - t) ** 0.6 + 0.05
        x = 0.5 + rng.uniform(-1, 1) * half
        r = (0.115 * (1 - 0.6 * t)) * rng.uniform(0.8, 1.15)
        colour = [deep, mid, mid, light][rng.integers(0, 4)]
        piece.disc(x, y, r, colour, lerp(colour, (30, 16, 70), 0.55))
        if k % 3 == 0:
            piece.disc(x + 0.02, y + 0.008, r * 0.45, lerp(light, (255, 240, 255), 0.45))


def pinnate(piece, rng, colour):
    """A compound leaf: pairs of leaflets along a rib."""
    piece.line([(0.5, 0.0), (0.5, 0.82)], rgb("#5C6A34"), 4)
    for i in range(5):
        y = 0.16 + 0.15 * i
        for side in (-1, 1):
            paint.blade(piece, (0.5, y), math.pi / 2 - side * 1.05, 0.46 - 0.03 * i, 0.34,
                        lerp(colour, (190, 200, 90), rng.uniform(0, 0.3)), curl=-side * 0.06, width=1.8)
    paint.blade(piece, (0.5, 0.80), math.pi / 2, 0.20, 0.34, colour, width=1.8)


def skin(piece, colour, rng, shine):
    """Skin of a round fruit: flat colour, darker foot, a soft shine."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], colour)
    for i in range(10):
        y = 0.30 - 0.03 * i
        piece.shape([(0, 0), (1, 0), (1, y), (0, y)], lerp(colour, (130, 30, 20), 0.05 * i))
    for i in range(4):
        piece.disc(0.30, 0.68, 0.14 - 0.03 * i, lerp(colour, shine, 0.22 * (i + 1)))
    for _ in range(90):
        piece.disc(rng.uniform(0, 1), rng.uniform(0.2, 0.9), 0.008, lerp(colour, (255, 214, 120), 0.4))


def calyx(piece):
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        paint.blade(piece, (0.5, 0.5), a, 0.49, 0.72, rgb("#6E7A32"), peak=0.55, veins=False)
    piece.disc(0.5, 0.5, 0.07, rgb("#5A4224"), INK)


def dark_bark(piece, rng):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#3E302C"))
    for _ in range(120):
        x, y = rng.uniform(0, 1), rng.uniform(-0.1, 1)
        tone = [rgb("#241A1C"), rgb("#54433A"), rgb("#6E5848"), rgb("#2E2426")][rng.integers(0, 4)]
        piece.line([(x, y), (x + rng.uniform(-0.08, 0.08), y + rng.uniform(0.03, 0.16))], tone, rng.uniform(2, 6))


def twigs(piece, rng):
    """A bare forked twig with a few buds, from the bottom centre."""
    colour = rgb("#372A28")

    def grow(x, y, angle, long, width, depth):
        end = (x + math.cos(angle) * long, y + math.sin(angle) * long * 0.75)
        knee = ((x + end[0]) / 2 + rng.uniform(-0.04, 0.04), (y + end[1]) / 2)
        piece.line([(x, y), knee, end], colour, width)
        if depth:
            for side in (-1, 1):
                grow(*(knee if side < 0 else end), angle + side * rng.uniform(0.35, 0.8), long * 0.66, width * 0.65,
                     depth - 1)
        else:
            piece.disc(end[0], end[1], 0.022, rgb("#5A4638"))

    grow(0.5, 0.0, math.pi / 2, 0.42, 9.0, 3)


def florets(piece, rng, deep, mid, light):
    """A dense round head of four-petalled flowers with a ragged edge."""
    spots = [(0.5, 0.5, 0.0)]
    for i in range(100):
        a, r = i * 2.39996, 0.42 * math.sqrt((i + 0.5) / 100)
        spots.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r, r))
    piece.disc(0.5, 0.5, 0.43, deep)
    order = rng.permutation(len(spots))
    for k in order:
        x, y, _ = spots[k]
        high = (y - x) * 0.9 + 0.5 + rng.uniform(-0.3, 0.3)
        colour = lerp(deep, mid, max(0, min(1, high * 2))) if high < 0.5 else lerp(mid, light, min(1, (high - 0.5) * 2))
        turn = rng.uniform(0, math.pi / 2)
        size = rng.uniform(0.060, 0.078)
        for p in range(4):
            a = turn + p * math.pi / 2
            pts = [(x, y)] + [(x + math.cos(a + d) * size * m, y + math.sin(a + d) * size * m)
                              for d, m in ((-0.65, 0.8), (-0.25, 1.1), (0.25, 1.1), (0.65, 0.8))]
            piece.shape(pts, colour, lerp(colour, (20, 30, 90), 0.55), 1.8)
        piece.disc(x, y, 0.011, lerp(light, (250, 244, 190), 0.6))


def tuft(piece, rng, deep, light):
    """A few florets that stand out of a hydrangea head."""
    for k, (x, y) in enumerate([(0.30, 0.32), (0.70, 0.30), (0.28, 0.70), (0.72, 0.70), (0.50, 0.50)]):
        colour = lerp(deep, light, rng.uniform(0.2, 1.0))
        turn = rng.uniform(0, math.pi / 2)
        for p in range(4):
            a = turn + p * math.pi / 2
            paint.blade(piece, (x, y), a, 0.23, 0.95, colour, peak=0.65, veins=False, width=1.0, steps=8)
        piece.disc(x, y, 0.04, rgb("#EDEBB8"))


def serrate(piece, colour, vein):
    """A broad toothed leaf, the stalk at the bottom."""
    left, right = [], []
    for i in range(41):
        t = i / 40
        half = 0.47 * math.sin(math.pi * min(1.0, t * 0.93 + 0.035)) ** 0.7 * (1.0 - 0.25 * t ** 3)
        half *= 1 + (0.055 if i % 3 == 0 else -0.015)
        if i == 40:
            half = 0.0
        y = 0.05 + 0.93 * t
        left.append((0.5 - half, y))
        right.append((0.5 + half, y))
    mid = [(0.5, y) for _, y in left]
    piece.shape(left + mid[::-1], lerp(colour, (220, 240, 150), 0.16))
    piece.shape(right + mid[::-1], lerp(colour, (20, 46, 50), 0.22))
    piece.line([(0.5, 0.0), (0.5, 0.92)], vein, 5)
    for i in range(6):
        y = 0.14 + 0.12 * i
        for side in (-1, 1):
            piece.line([(0.5, y), (0.5 + side * 0.20, y + 0.09), (0.5 + side * 0.34, y + 0.17 - 0.008 * i)], vein, 2.2)
    piece.line(left + right[::-1] + left[:1], lerp(colour, INK, 0.62), 3.0)


def stamens(piece, colour):
    """The long curved threads of a spider lily, from the bottom centre."""
    for k in range(7):
        side = k / 6 - 0.5
        pts = []
        for i in range(17):
            t = i / 16
            pts.append((0.5 + side * 0.94 * math.sin(t * math.pi * 0.55) ** 1.0,
                        0.02 + (0.78 - 0.5 * side * side) * t ** 0.8 + 0.20 * t ** 5))
        piece.line(pts, colour, 3.6)
        piece.disc(pts[-1][0], pts[-1][1], 0.022, lerp(colour, (255, 180, 90), 0.4))


def trumpet_skin(piece, deep, mid, throat, stripe):
    """Unrolled trumpet flower: five pointed lobes with a stripe each; bottom is the foot."""
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], deep)
    piece.shape([(0, 0.45), (1, 0.45), (1, 1), (0, 1)], mid)
    piece.shape([(0, 0), (1, 0), (1, 0.20), (0, 0.20)], throat)
    for k in range(5):
        x = (k + 0.5) / 5
        piece.shape([(x - 0.035, 0.0), (x + 0.035, 0.0), (x + 0.012, 0.95), (x - 0.012, 0.95)], stripe)
        for side in (-1, 1):
            piece.line([(x + side * 0.03, 0.15), (x + side * 0.07, 0.6), (x + side * 0.05, 0.9)],
                       lerp(mid, (190, 210, 255), 0.45), 1.8)
        piece.line([(x + 0.1, 0.0), (x + 0.1, 0.86)], lerp(deep, (10, 10, 50), 0.4), 2.4)


def star(piece):
    white = rgb("#F7F5E6")
    for k in range(6):
        a = math.tau * k / 6
        paint.blade(piece, (0.5, 0.5), a, 0.48, 0.48, white, peak=0.55, veins=False, width=1.8)
        piece.line([(0.5, 0.5), (0.5 + math.cos(a) * 0.34, 0.5 + math.sin(a) * 0.34)], rgb("#C3CB9E"), 2.4)
    for k in range(6):
        a = math.tau * k / 6 + 0.5
        piece.disc(0.5 + math.cos(a) * 0.10, 0.5 + math.sin(a) * 0.10, 0.035, rgb("#EBC23A"), rgb("#8A6420"))
    piece.disc(0.5, 0.5, 0.06, rgb("#B8C25A"))


def lotus_pad(piece, rng):
    colour, vein = rgb("#3F7E4C"), rgb("#98C27A")
    pts = []
    for i in range(121):
        a = -math.pi / 2 + math.tau * i / 120
        away = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
        r = 0.48 * (1 - 0.30 * math.exp(-((away / 0.12) ** 2))) * (1 + 0.012 * math.sin(a * 9))
        pts.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r))
    piece.shape(pts, colour)
    for i in range(14):
        piece.disc(0.5, 0.5, 0.40 - 0.022 * i, lerp(colour, rgb("#6FA65A"), i / 15))
    for k in range(17):
        a = -math.pi / 2 + math.tau * (k + 0.5) / 17
        bend = (0.5 + math.cos(a + 0.05) * 0.22, 0.5 + math.sin(a + 0.05) * 0.22)
        piece.line([(0.5, 0.5), bend, (0.5 + math.cos(a) * 0.43, 0.5 + math.sin(a) * 0.43)], vein, 2.8)
    piece.line(pts, rgb("#8AB86A"), 7)
    piece.line(pts, lerp(colour, INK, 0.6), 2.6)
    piece.disc(0.5, 0.5, 0.025, vein)
    for x, y, r in [(0.30, 0.62, 0.022), (0.66, 0.33, 0.030), (0.70, 0.40, 0.012), (0.36, 0.26, 0.014)]:
        piece.disc(x, y, r, rgb("#A9D6C4"), rgb("#2E5A44"))
        piece.disc(x - r * 0.3, y + r * 0.3, r * 0.3, rgb("#F2FAF0"))


def plume(piece, rng, deep, light):
    """A feathery seed plume that rises from the bottom centre and bows to the right."""
    spine = [(0.30 + 0.45 * t ** 2.2, 0.0 + 0.97 * t - 0.08 * t ** 4) for t in np.linspace(0, 1, 40)]
    piece.line(spine, lerp(deep, INK, 0.25), 3.5)
    for k in range(230):
        t = 0.22 + 0.76 * rng.random()
        x, y = spine[int(t * 39)]
        length = 0.28 * math.sin(math.pi * min(1.0, (t - 0.18) / 0.84)) ** 0.5 * rng.uniform(0.6, 1.15)
        side = 1 if k % 2 else -1
        end = (x + side * length * 0.55 + 0.10 * t, y + length * 0.42 - 0.07 * t * t)
        mid = ((x + end[0]) / 2, (y + end[1]) / 2 + 0.035)
        colour = lerp(deep, light, rng.random() ** 1.4)
        piece.line([(x, y), mid, end], colour, 3.6)


def juniper(piece, rng):
    """A spray of prickly juniper: upright twigs furred with short blue-green needles."""
    dark, mid, light = rgb("#1F4A47"), rgb("#33715C"), rgb("#6FA678")
    shoots = [(0.0, 0.92), (-0.55, 0.66), (0.55, 0.66), (-0.95, 0.48), (0.95, 0.48), (-0.28, 0.80), (0.28, 0.80)]
    for turn, reach in shoots:
        a = math.pi / 2 + turn * 0.9
        pts = []
        for i in range(11):
            t = i / 10
            pts.append((0.5 + math.cos(a) * reach * 0.46 * t * 1.1, 0.03 + math.sin(a) * reach * t + 0.06 * t * t))
        piece.line(pts, rgb("#5A4636"), 5)
        for k in range(46):
            t = 0.12 + 0.88 * (k + rng.uniform(0, 0.8)) / 46
            x, y = pts[min(10, int(t * 10 + 0.5))]
            side = 1 if k % 2 else -1
            heading = a - side * rng.uniform(0.35, 1.0)
            colour = lerp(dark, mid, rng.random()) if t < 0.55 else lerp(mid, light, rng.random() * t)
            paint.blade(piece, (x, y), heading, rng.uniform(0.11, 0.19) * (1.1 - 0.4 * t), 0.24, colour,
                        veins=False, width=0.8, steps=6, peak=0.3)


LAYOUT = {
    "fan_gold": ((0, 0, 512, 512), lambda p, r: fan_cluster(
        p, r, [rgb("#F6C22C"), rgb("#EFAE1E"), rgb("#FAD24A")], rgb("#C6761A"))),
    "fan_amber": ((512, 0, 512, 512), lambda p, r: fan_cluster(
        p, r, [rgb("#E9A51C"), rgb("#F4BE28"), rgb("#D89222")], rgb("#A85A18"))),
    "fan_green": ((1024, 0, 512, 512), lambda p, r: fan_cluster(
        p, r, [rgb("#3F9256"), rgb("#54A24E"), rgb("#2F8260")], rgb("#2A4E70"))),
    "fan_olive": ((1536, 0, 512, 512), lambda p, r: fan_cluster(
        p, r, [rgb("#6FA248"), rgb("#4C9050"), rgb("#97A83C")], rgb("#2E6256"))),
    "fan_blue": ((0, 512, 384, 384), lambda p, r: fan_cluster(
        p, r, [rgb("#5A62B0"), rgb("#47699A"), rgb("#6E62B4")], rgb("#38366E"))),
    "raceme_a": ((384, 512, 192, 640), lambda p, r: raceme(p, r, rgb("#4B2A96"), rgb("#7440C0"), rgb("#A77BE0"))),
    "raceme_b": ((576, 512, 192, 640), lambda p, r: raceme(p, r, rgb("#5C349E"), rgb("#8E54CC"), rgb("#C39BEA"))),
    "pinnate": ((768, 512, 384, 384), lambda p, r: pinnate(p, r, rgb("#5E8A38"))),
    "fruit": ((1152, 512, 256, 256), lambda p, r: skin(p, rgb("#DE5418"), r, rgb("#FFC070"))),
    "calyx": ((1408, 512, 192, 192), lambda p, r: calyx(p)),
    "small_sprig": ((1600, 512, 256, 256), lambda p, r: paint.sprig(
        p, np.random.default_rng(7), [rgb("#54783A"), rgb("#6E8A3C"), rgb("#8A8A3A")], rgb("#3E302C"))),
    "dark_bark": ((1856, 512, 128, 512), dark_bark),
    "stem_green": ((1984, 512, 64, 512), lambda p, r: paint.stem(p, rgb("#54803C"), r)),
    "fallen_fan": ((0, 896, 192, 192), lambda p, r: fallen_fan(p)),
    "lily_petal": ((192, 896, 96, 256), lambda p, r: paint.petal(p, rgb("#E2261C"), rgb("#9C1018"), veins=1)),
    "stamens": ((768, 896, 256, 256), lambda p, r: stamens(p, rgb("#D8301E"))),
    "star": ((1152, 768, 192, 192), lambda p, r: star(p)),
    "lotus_petal": ((1408, 768, 192, 320), lambda p, r: paint.petal(
        p, rgb("#F0A0B4"), rgb("#FBF0D4"), veins=5)),
    "gentian": ((1600, 768, 256, 320), lambda p, r: trumpet_skin(
        p, rgb("#1F2F8E"), rgb("#3A55C4"), rgb("#76844A"), rgb("#5A4A8E"))),
    "hyd_blue": ((0, 1152, 384, 384), lambda p, r: florets(p, r, rgb("#2B4A9E"), rgb("#3F6CC6"), rgb("#76A2E6"))),
    "hyd_sky": ((384, 1152, 384, 384), lambda p, r: florets(p, r, rgb("#4466B8"), rgb("#6E98DE"), rgb("#BAD4F4"))),
    "hyd_white": ((768, 1152, 384, 384), lambda p, r: florets(p, r, rgb("#A6BAD6"), rgb("#E2E8EC"), rgb("#FBF9EE"))),
    "hyd_leaf": ((1152, 1152, 320, 384), lambda p, r: serrate(p, rgb("#3C7A40"), rgb("#9CC070"))),
    "lotus_pad": ((1472, 1152, 384, 384), lotus_pad),
    "gold_dot": ((1856, 1152, 128, 128), lambda p, r: skin(p, rgb("#E9B82E"), r, rgb("#FFF0A0"))),
    "red_blade": ((0, 1536, 96, 512), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 5.25, 0.17, rgb("#CC5E4A"), peak=0.3, width=1.8, steps=30)),
    "olive_blade": ((1984, 1536, 64, 512), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 7.9, 0.11, rgb("#8E9448"), peak=0.3, width=1.8, steps=30)),
    "plume": ((96, 1536, 320, 512), lambda p, r: plume(p, r, rgb("#A8324E"), rgb("#E88A80"))),
    "plume_pale": ((416, 1536, 320, 512), lambda p, r: plume(p, r, rgb("#C25A5A"), rgb("#F4BC94"))),
    "lily_blade": ((736, 1536, 96, 512), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 5.25, 0.17, rgb("#3C7A42"), peak=0.4, width=2.0, steps=30)),
    "lance": ((832, 1536, 192, 384), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 1.96, 0.46, rgb("#4C7E40"), peak=0.4, width=2.6)),
    "juniper_a": ((1024, 1536, 384, 512), juniper),
    "juniper_b": ((1408, 1536, 384, 512), juniper),
    "twigs": ((1856, 1280, 192, 256), twigs),
    "tuft_blue": ((288, 896, 96, 96), lambda p, r: tuft(p, r, rgb("#3458B0"), rgb("#86AEE8"))),
    "tuft_white": ((288, 992, 96, 96), lambda p, r: tuft(p, r, rgb("#C4D0E2"), rgb("#FDFBF0"))),
    "bell": ((1792, 1536, 192, 256), lambda p, r: trumpet_skin(
        p, rgb("#4A2E9A"), rgb("#7450C8"), rgb("#8A74B8"), rgb("#A88AE0"))),
}


def repaint(name, new):
    """A finer picture in the same rectangle, with the mean colour of the one it replaces."""
    LAYOUT[name] = (LAYOUT[name][0], lush.like(LAYOUT[name][1], new))


for _name, _colours, _shade in (
        ("fan_gold", ["#F6C22C", "#EFAE1E", "#FAD24A"], "#B4622A"),
        ("fan_amber", ["#E9A51C", "#F4BE28", "#D89222"], "#9A4E24"),
        ("fan_green", ["#3F9256", "#54A24E", "#2F8260"], "#2A4468"),
        ("fan_olive", ["#6FA248", "#4C9050", "#97A83C"], "#2C5660"),
        ("fan_blue", ["#5A62B0", "#47699A", "#6E62B4"], "#38366E")):
    repaint(_name, lambda p, r, c=_colours, s=_shade: lush.fan_cluster(p, r, [rgb(x) for x in c], rgb(s)))
repaint("fallen_fan", lambda p, r: lush.fan(p, (0.5, 0.04), math.pi / 2, 0.90, rgb("#EDB12E"), rgb("#B86E18"), r, shadow=False))
repaint("raceme_a", lambda p, r: lush.raceme(p, r, rgb("#43248E"), rgb("#7440C0"), rgb("#BB98EC")))
repaint("raceme_b", lambda p, r: lush.raceme(p, r, rgb("#523096"), rgb("#8E54CC"), rgb("#D2B2F2")))
repaint("pinnate", lambda p, r: lush.pinnate(p, r, rgb("#5E8A38")))
repaint("juniper_a", lush.juniper)
repaint("juniper_b", lush.juniper)
repaint("hyd_blue", lambda p, r: lush.florets(p, r, rgb("#233F92"), rgb("#3F6CC6"), rgb("#8EB6F0")))
repaint("hyd_sky", lambda p, r: lush.florets(p, r, rgb("#3A5AAE"), rgb("#6E98DE"), rgb("#CDE2FA")))
repaint("hyd_white", lambda p, r: lush.florets(p, r, rgb("#8FA6CC"), rgb("#DDE5EC"), rgb("#FFFDF4")))
repaint("tuft_blue", lambda p, r: lush.tuft(p, r, rgb("#3458B0"), rgb("#86AEE8")))
repaint("tuft_white", lambda p, r: lush.tuft(p, r, rgb("#A9BBD8"), rgb("#FDFBF0")))
repaint("hyd_leaf", lambda p, r: lush.toothed(p, rgb("#3C7A40"), rgb("#9CC070")))
repaint("plume", lambda p, r: lush.plume(p, r, rgb("#962846"), rgb("#F0A094")))
repaint("plume_pale", lambda p, r: lush.plume(p, r, rgb("#B24E54"), rgb("#FBCBA6")))
repaint("small_sprig", lambda p, r: lush.small_sprig(p, r, [rgb("#54783A"), rgb("#6E8A3C"), rgb("#8A8A3A")], rgb("#3E302C")))
repaint("lance", lambda p, r: lush.leaf(p, (0.5, 0.0), math.pi / 2, 1.96, 0.46, rgb("#4C7E40"), peak=0.4, edge=2.0, veins=6,
                                        rows=22))


# Where the paint is, for the cards cut to it (lush.trimmed): (v, u from, u to).
TAIL = [(0.0, 0.31, 0.68), (0.5, 0.11, 0.91), (1.0, 0.01, 0.99)]
TAIL_SHORT = [(0.0, 0.25, 0.76), (1.0, 0.0, 1.0)]
TAIL_FAR = [(0.08, 0.31, 0.69), (0.99, 0.09, 0.90)]
PINNATE = [(0.03, 0.10, 0.84), (0.98, 0.22, 0.78)]
PINNATE_BENT = [(0.03, 0.18, 0.76), (0.35, 0.08, 0.87), (0.98, 0.24, 0.76)]
SPRIG = [(0.06, 0.09, 0.87), (0.97, 0.26, 0.77)]
PLUMES = [(0.12, 0.27, 0.34), (0.35, 0.25, 0.53), (0.55, 0.26, 0.70), (0.75, 0.35, 0.90), (0.98, 0.56, 0.90)]
BLADE = [(0.0, 0.10, 0.90), (0.35, 0.02, 0.98), (1.0, 0.34, 0.66)]


# --- geometry helpers ----------------------------------------------------------------------

def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def pick(level, a, b, c):
    return (a, b, c)[level]


def smooth(points, count):
    """Catmull-Rom through `points`, `count` segments in all."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for s in np.linspace(0, len(p) - 3, count + 1):
        i = min(int(s), len(p) - 4)
        t = s - i
        a, b, c, d = p[i : i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def wood(plant, points, r0, r1, sides, segments, trunk=False):
    """A round piece of the bark mesh that tapers from r0 to r1."""
    path = smooth(points, segments)
    radii = r0 + (r1 - r0) * np.linspace(0, 1, len(path)) ** 0.8
    tube(plant.bark, {"p": path, "r": radii, "trunk": trunk}, sides, 1, plant.height, None)
    return path


def dark(plant, points, r0, r1, sides, segments, share=0.25):
    path = smooth(points, segments)
    plant.stalk("dark_bark", path, np.linspace(r0, r1, len(path)), sides, 0.5, share=share)
    return path


def card(plant, piece, root, grow, side, length, width, tone, segments=1, bend=0.0, normal=None, openness=None,
         share=0.6):
    """A flat card from `root` along `grow`; `bend` drops (+) or lifts (-) its tip."""
    grow = unit(grow)
    path = [root + grow * length * t - UP * bend * length * t * t for t in np.linspace(0, 1, segments + 1)]
    plant.strip(piece, path, [width] * (segments + 1), side, tone, share,
                normal=UP if normal is None else normal, openness=openness)


def revolve(plant, piece, base, axis, profile, sides, tone, lobes=0, flare=0.0, openness=0.9, share=0.55):
    """A turned shape: `profile` is (distance along the axis, radius) from the foot to the mouth;
    the last ring can be cut into `lobes` points that reach `flare` metres further."""
    axis = unit(axis)
    a, b = side_axes(axis)
    points, normals, uvs = [], [], []
    for i, (h, r) in enumerate(profile):
        row, nrow, urow = [], [], []
        slope = profile[min(i + 1, len(profile) - 1)], profile[max(i - 1, 0)]
        dh, dr = slope[0][0] - slope[1][0], slope[0][1] - slope[1][1]
        for j in range(sides + 1):
            ang = math.tau * j / sides
            out = a * math.cos(ang) + b * math.sin(ang)
            extra = 0.0
            if lobes and i == len(profile) - 1:
                extra = flare * max(0.0, math.cos(ang * lobes))
            row.append(base + axis * (h + extra * 0.45) + out * (r + extra))
            nrow.append(unit(out * dh - axis * dr + UP * 1e-3))
            urow.append((j / sides, i / (len(profile) - 1)))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


# --- the golden fan tree -------------------------------------------------------------------

# Azimuth (deg), height where it leaves the trunk, reach of the fan's heart, its height, fan radius.
EIGHT = [
    (184, 2.7, 2.9, 4.2, 2.10),
    (4, 3.2, 2.9, 4.9, 2.05),
    (98, 3.9, 2.6, 5.6, 1.90),
    (278, 4.4, 2.6, 6.3, 1.90),
    (150, 5.1, 2.25, 7.3, 1.70),
    (332, 5.7, 2.25, 7.9, 1.70),
    (40, 6.6, 1.90, 9.1, 1.40),
    (222, 7.0, 0.55, 10.3, 1.40),
]


def fantree_clump(plant, rng, centre, radius, out, count, size, gold, lean=0.45):
    """A cushion of leaves on a bough: spurs that spring from its middle and close over the top,
    blue in the shade below."""
    golden = gold(centre)
    for i in range(count):
        high = 1.0 - 1.30 * (i + 0.5) / count
        ring = math.sqrt(max(0.0, 1.0 - high * high))
        d = around(i * 2.39996 + radius * 40) * ring + UP * high
        long = size * rng.uniform(0.82, 1.16)
        at = centre + d * np.array([1.0, 1.0, 0.62]) * (radius * rng.uniform(0.82, 1.08) - long * 0.62)
        grow = unit(d + UP * 0.30 + out * lean + rng.normal(0, 0.16, 3))
        lit = high + rng.uniform(-0.3, 0.3)
        if rng.random() < golden + 0.18 * high:
            piece = "fan_gold" if lit > 0.1 else "fan_amber"
        elif lit < -0.30 and rng.random() < 0.75:
            piece = "fan_blue"
        else:
            piece = "fan_green" if rng.random() < 0.68 else "fan_olive"
        card(plant, piece, at, grow, lush.sideways(rng, grow), long, long * 1.05,
             lush.cool(rng.random()) if piece == "fan_blue" else rng.random(),
             pick(plant.level, 2, 1, 1), bend=0.12, normal=unit(d + UP * (-0.25 if piece == "fan_blue" else 0.45)),
             openness=float(np.clip(0.60 + 0.34 * high, 0.18, 0.96)), share=0.55)


def fantree(plant, _):
    rng = np.random.default_rng(801)
    more = np.random.default_rng(1801)
    level = plant.level
    spine = [(0, 0, -0.3), (0.12, 0.02, 0.9), (-0.20, 0.08, 2.3), (0.22, -0.05, 3.8), (-0.14, 0, 5.2),
             (0.10, 0.05, 6.4), (-0.02, 0, 7.2)]
    trunk = wood(plant, spine, 0.78, 0.24, pick(level, 16, 9, 6), pick(level, 18, 9, 5), trunk=True)

    def on_trunk(z):
        return np.array([np.interp(z, trunk[:, 2], trunk[:, 0]), np.interp(z, trunk[:, 2], trunk[:, 1]), z])

    # Faceted roots that grip the stones.
    for i in range(pick(level, 8, 6, 4)):
        way = around(math.tau * i / pick(level, 8, 6, 4) + 0.3)
        far = rng.uniform(1.15, 1.7)
        wood(plant, [UP * rng.uniform(0.8, 1.35) + way * 0.34, way * 0.82 + UP * 0.32, way * far + UP * 0.02,
                     way * (far + 0.3) - UP * 0.22], 0.30, 0.05, pick(level, 7, 4, 3), pick(level, 6, 3, 2))
    for number, (azimuth, leave, reach, high, radius) in enumerate(EIGHT):
        out = around(math.radians(azimuth))
        side = np.cross(UP, out)
        start = on_trunk(leave)
        heart = out * reach + UP * high
        span = heart - start
        elbow = start + out * reach * 0.42 + UP * span[2] * 0.22 + side * rng.uniform(-0.2, 0.2)
        rise = start + out * reach * 0.76 + UP * span[2] * 0.62 + side * rng.uniform(-0.15, 0.15)
        thick = 0.30 - 0.016 * number
        bough = wood(plant, [start, elbow, rise, heart], thick, 0.09, pick(level, 9, 6, 4), pick(level, 9, 5, 3))
        tip = heart + out * radius * 0.55 + UP * radius * 0.62
        # The ribs of the fan.
        for k, angle in enumerate((-0.78, -0.27, 0.27, 0.78)):
            if level == 2:
                break
            way = out * math.cos(angle) + side * math.sin(angle)
            end = heart + way * radius * 0.52 + UP * radius * (0.38 - 0.10 * abs(angle))
            wood(plant, [rise + (heart - rise) * 0.6, heart + way * radius * 0.3 + UP * 0.02, end], 0.075, 0.012,
                 pick(level, 5, 3, 3), pick(level, 4, 2, 2))
        radius *= 1.18
        total = pick(level, 285, 215, 40)
        size = pick(level, 0.68, 0.78, 1.75)
        gold_from = (0.88, 0.85, 0.86, 0.80, 0.80, 0.68, 0.55, 0.32)[number]
        for i in range(total):
            # An even spread over the sector: angle from the axis of the fan, distance from its foot.
            far = math.sqrt((i + 0.5) / total)
            angle = (((i * 0.61803398875) % 1.0) - 0.5) * 2.05
            way = out * math.cos(angle) + side * math.sin(angle)
            foot = heart - out * radius * 0.45
            r = radius * (0.12 + 1.14 * far) * (1 - 0.10 * abs(angle) ** 2)
            dome = math.sin(math.pi * min(1.0, far * 0.9 + 0.05))
            layer = rng.uniform(-1.0, 1.0)
            at = foot + way * (r - size * 0.55) + UP * (radius * 0.68 * far ** 1.5 + 0.36 * dome * layer
                                                        - 0.15 * abs(angle) * far)
            at += rng.normal(0, 0.06, 3)
            gold = far + 0.08 * layer + rng.normal(0, 0.06) > gold_from
            if gold:
                piece = "fan_gold" if rng.random() < 0.6 else "fan_amber"
            else:
                piece = "fan_green" if rng.random() < 0.65 else "fan_olive"
            if layer < -0.55 and not gold and rng.random() < 0.6:
                piece = "fan_blue"
            upright = i % 2 == 0
            lift = rng.uniform(0.55, 1.2) if upright else rng.uniform(-0.05, 0.45)
            grow = unit(way + UP * lift + side * rng.uniform(-0.35, 0.35))
            across = unit(np.cross(UP, grow) + UP * rng.uniform(-0.45, 0.45))
            long = size * rng.uniform(0.85, 1.15)
            tone = rng.random()
            # The heart of the plate is hidden: its leaves dress the bough instead.
            if far < 0.88 and more.random() > pick(level, 0.24, 0.24, 0.36):
                continue
            card(plant, piece, at, grow, across, long, long * 1.05, tone, pick(level, 2, 1, 1),
                 bend=0.10 if not upright else 0.0, normal=unit(UP * 0.8 + way * 0.6 + UP * layer * 0.4),
                 openness=float(np.clip(0.55 + 0.35 * far + 0.2 * layer, 0.15, 1.0)), share=0.55)
        # A crest of gold at the very end of the branch.
        for i in range(pick(level, 14, 6, 2)):
            at = tip + rng.normal(0, 0.16, 3) - out * 0.3
            grow = unit(out * 0.7 + UP * rng.uniform(0.2, 1.0) + side * rng.uniform(-0.7, 0.7))
            card(plant, "fan_gold", at, grow, np.cross(UP, grow), size * 0.95, size, rng.random(), 1,
                 normal=unit(UP + out * 0.5), openness=1.0)
        # Cushions of leaves along the bough, from near the trunk to the plate.
        span_ = np.linalg.norm(heart - start)
        count = int(np.clip(round(span_ / 0.46), 4, 8))
        for i in range(count):
            t = 0.20 + 0.80 * (i + 0.5) / count
            at, way = lush.along(bough, t)
            turn = 1 if i % 2 else -1
            # The two low arms carry the broadest layers, the leader the narrowest.
            broad = (1.36, 1.36, 0.98, 0.95, 0.88, 0.88, 0.78, 0.74)[number]
            fat = broad * (0.74 + 0.30 * math.sin(math.pi * min(1.0, 0.18 + 0.72 * t))) * more.uniform(0.90, 1.10)
            at = at + UP * 0.30 * fat + unit(np.cross(UP, way)) * turn * 0.42 * fat
            fantree_clump(plant, more, at, fat, unit(way + out * 0.4), int(pick(level, 37, 17, 3) * (0.55 + 0.50 * broad)),
                          pick(level, 0.62, 0.83, 1.24), lambda c, k=t: float(np.clip((k - gold_from + 0.10) * 3.0, 0.0, 0.9)))
    # Spurs all round the leader, as old ginkgos have: the crown closes between the boughs.
    for i in range(10):
        z, turn = 4.0 + 3.5 * i / 9, i * 2.39996 + 0.9
        fantree_clump(plant, more, on_trunk(min(z, 7.2)) + around(turn) * 0.62, more.uniform(0.70, 0.88), around(turn),
                      pick(level, 21, 10, 2), pick(level, 0.58, 0.76, 1.20), lambda c, h=z: 0.75 if h > 6.5 else 0.06)
    # Fallen leaves on the stones.
    if level == 0:
        for i in range(26):
            way = around(i * 2.39996)
            at = way * rng.uniform(1.1, 2.9) + UP * rng.uniform(0.015, 0.05)
            grow = around(rng.uniform(0, 6.3))
            card(plant, "fallen_fan", at, grow, np.cross(UP, grow), 0.26, 0.26, rng.random(), 1, openness=0.95,
                 share=0.0)


# --- wall wisteria -------------------------------------------------------------------------

def wisteria(plant, _):
    rng = np.random.default_rng(802)
    level = plant.level
    spine = [(0.75, 0, -0.2), (0.45, 0, 0.25), (-0.30, 0.05, 0.75), (-0.42, 0, 1.45), (0.05, -0.05, 2.0),
             (0.40, 0, 2.6), (0.30, 0, 3.15)]
    wood(plant, spine, 0.36, 0.17, pick(level, 10, 6, 4), pick(level, 12, 6, 3), trunk=True)
    # A second stem twisted round the first.
    if level < 2:
        twist = [np.array(p) + around(i * 1.9) * 0.20 for i, p in enumerate(spine[:6])]
        wood(plant, twist, 0.13, 0.06, pick(level, 6, 4, 3), pick(level, 10, 5, 3))
    fork = np.array([0.30, 0, 3.1])
    crown = np.array([0.15, 0, 3.6])
    for i in range(8):
        way = around(math.tau * i / 8 + rng.uniform(-0.25, 0.25))
        reach = rng.uniform(1.5, 2.1)
        path = [fork - UP * 0.25 * (i % 3), crown + way * reach * 0.35 + UP * rng.uniform(0.35, 0.75),
                crown + way * reach * 0.75 + UP * rng.uniform(0.2, 0.55), crown + way * reach + UP * rng.uniform(-0.3, 0.0)]
        if level < 2 or i % 2 == 0:
            wood(plant, path, 0.11, 0.02, pick(level, 5, 3, 3), pick(level, 6, 3, 2))
    # The curtain: tails that leave the dome outwards and then hang, in locks of uneven length.
    more = np.random.default_rng(1802)
    locks = pick(level, 141, 40, 16)
    wide = pick(level, 0.227, 0.55, 0.947)
    steps = pick(level, 3, 2, 2)
    for i in range(locks * 3):
        # Three tails a lock: one long, two shorter at its sides.
        lock, part = divmod(i, 3)
        spread = ((lock + 0.5) / locks) ** pick(level, 0.50, 0.46, 0.33) * more.uniform(0.95, 1.03)
        angle = lock * 2.39996 + (part - 1) * 0.12 / (0.3 + spread) + 0.16 * math.sin(lock * 4.7)
        way = around(angle)
        r = (0.25 + 2.29 * spread) * more.uniform(0.92, 1.05)
        top = crown + way * r + UP * (0.90 - 0.95 * spread ** 2.2 + more.uniform(-0.16, 0.12))
        # From one metre to two and a half: a few long tails among many short ones.
        long = 0.82 + 0.42 * spread + 1.35 * ((lock * 0.7548777 + 0.31) % 1.0) ** 1.4 * min(1.0, spread)
        drop = min(top[2] - 0.42, long * ((0.76, 1.06, 0.58) if level < 2 else (0.80, 1.25, 1.05))[part] * more.uniform(0.88, 1.10))
        side = unit(np.cross(UP, way) + way * more.uniform(-1.0, 1.0) * pick(level, 0.8, 0.8, 3.0))
        rows_ = steps if part == 1 else 2
        out = 0.16 * more.uniform(0.5, 1.2) * (1.1 - 0.7 * spread)
        # From the tip up: the foot of the picture is the thin end of the tail.
        path = [top - UP * drop * t + way * out * math.sin(math.pi * min(1.0, t * 0.75)) for t in np.linspace(0, 1, rows_)]
        width = wide * more.uniform(0.72, 1.12) * (0.72 + 0.26 * drop)
        lush.trimmed(plant, "raceme_a" if more.random() < 0.72 - 0.25 * spread else "raceme_b", path[::-1], width, side,
                     lush.cool(more.random()), TAIL_FAR if level == 2 else TAIL if part == 1 else TAIL_SHORT, 0.9,
                     normal=unit(way * (0.62 + 0.38 * spread) + UP * (1.0 - 0.7 * spread)),
                     openness=float(np.clip(0.34 + 0.34 * spread + more.uniform(-0.12, 0.10), 0.2, 0.74)))
    # Leaves in small tufts at the ends of the shoots, not a lid over the flowers.
    tufts, each = pick(level, (66, 4), (13, 4), (6, 2))
    for i in range(tufts):
        way = around(i * 2.39996 + 1.0)
        spread = math.sqrt((i + 0.7) / tufts)
        at = crown + way * 2.36 * spread + UP * (0.93 - 1.04 * spread ** 2.2 + more.uniform(0.0, 0.16))
        turn = more.uniform(0, math.tau)
        for k in range(each):
            grow = unit(way * 0.75 + around(turn + k * math.tau / each) * 0.75 + UP * more.uniform(-0.35, 0.30))
            long = pick(level, 0.46, 0.74, 1.08) * more.uniform(0.80, 1.2)
            foot = at + more.normal(0, 0.04, 3)
            path = [foot + grow * long * t - UP * 0.42 * long * t * t for t in (0.0, 0.5, 1.0)]
            lush.trimmed(plant, "pinnate", path, long * 0.80, lush.sideways(more, grow, 0.4) if level == 0 else lush.upright(grow), more.random(),
                         PINNATE_BENT if level == 0 and k == 1 else PINNATE, 0.8, normal=unit(way * 0.8 + UP * 0.6), openness=0.55)


# --- persimmon -----------------------------------------------------------------------------

def persimmon(plant, _):
    rng = np.random.default_rng(803)
    level = plant.level
    trunk = [(0.55, 0, -0.2), (0.34, 0, 0.3), (0.02, 0.02, 0.75), (-0.20, 0, 1.3)]
    dark(plant, trunk, 0.30, 0.17, pick(level, 7, 5, 3), pick(level, 6, 3, 2), share=0.1)
    for i in range(pick(level, 5, 3, 3)):
        way = around(i * 1.26 + 0.2)
        dark(plant, [np.array([0.35, 0, 0.35]), np.array([0.4, 0, 0.06]) + way * 0.35,
                     np.array([0.45, 0, -0.08]) + way * 0.62], 0.13, 0.02, pick(level, 4, 3, 3), 2, share=0.0)
    fork = np.array([-0.2, 0, 1.28])
    limbs = [(-1.65, 0.25, 2.35), (-1.05, -0.55, 3.45), (-0.15, 0.35, 4.05), (0.65, -0.20, 3.80),
             (1.35, 0.30, 2.75), (0.25, -0.95, 2.70)]
    hooks, paths = [], []
    for i, end in enumerate(limbs):
        end = np.array(end, float)
        start = fork - UP * (0.35 if i in (0, 4) else 0.0)
        mid = [start + (end - start) * t + rng.normal(0, 0.15, 3) for t in (0.33, 0.66)]
        path = dark(plant, [start] + mid + [end], 0.135, 0.018, pick(level, 4, 3, 3), pick(level, 5, 3, 2), share=0.35)
        paths.append(path)
        hooks += [path[-1]]
    for i, path in enumerate(paths):
        for k in range(5):
            at = path[int((0.30 + 0.15 * k) * (len(path) - 1))]
            way = unit(around(rng.uniform(0, 6.3)) + UP * rng.uniform(0.1, 1.2))
            long = rng.uniform(0.45, 0.85)
            knee = at + way * long * 0.55 + rng.normal(0, 0.06, 3)
            end = knee + unit(way + UP * 0.9) * long * 0.45
            if level == 0 or (level == 1 and k % 2 == 0):
                dark(plant, [at, knee, end], 0.040, 0.008, 3, pick(level, 2, 1, 1), share=0.5)
            hooks += [knee, end]
    order = rng.permutation(len(hooks))
    count = pick(level, 26, 16, 9)
    used = []
    for k in order:
        at = hooks[k]
        if len(used) == count:
            break
        if at[2] < 1.6 or any(np.linalg.norm(at - u) < 0.34 for u in used):
            continue
        used.append(at)
        r = rng.uniform(0.115, 0.145) * pick(level, 1.0, 1.22, 1.65)
        foot = at - UP * (r * 1.75)
        rows = pick(level, [(0, 0.05), (0.10, 0.58), (0.32, 0.93), (0.62, 1.0), (0.88, 0.76), (0.96, 0.10)],
                    [(0, 0.05), (0.5, 1.0), (0.96, 0.08)], [(0, 0.05), (0.5, 1.0), (0.96, 0.08)])
        revolve(plant, "fruit", foot, UP, [(h * r * 1.75, w * r) for h, w in rows], pick(level, 8, 5, 3),
                rng.random(), openness=0.95, share=0.4)
        if level == 0:
            top = foot + UP * r * 1.70
            turn = around(rng.uniform(0, 6.3))
            card(plant, "calyx", top - turn * r * 0.75, turn, np.cross(UP, turn), r * 1.5, r * 1.5, 0.5, 1,
                 openness=1.0, share=0.4)
    for i in range(pick(level, 96, 0, 0)):
        at = hooks[rng.integers(0, len(hooks))] + rng.normal(0, 0.09, 3)
        grow = unit(around(rng.uniform(0, 6.3)) + UP * rng.uniform(0.0, 1.0))
        long = pick(level, 0.20, 0.28, 0.42) * rng.uniform(0.8, 1.2)
        card(plant, "small_sprig", at, grow, np.cross(UP, grow) + around(rng.uniform(0, 6.3)) * 0.4, long, long,
             rng.random(), 1, openness=0.95)
    for i in range(pick(level, 34, 0, 0)):
        at = hooks[rng.integers(0, len(hooks))]
        grow = unit(around(rng.uniform(0, 6.3)) * 0.8 + UP * rng.uniform(0.3, 1.4))
        long = rng.uniform(0.40, 0.65)
        card(plant, "twigs", at, grow, np.cross(UP, grow) + around(rng.uniform(0, 6.3)) * 0.5, long, long * 0.75, 0.5,
             1, openness=0.8)
    # Leaves in pairs and threes at the ends of the twigs and beside the fruit.
    more = np.random.default_rng(1803)
    # The far levels have few leaves: each takes the hook that is farthest from those already dressed.
    apart = [max(hooks, key=lambda h: h[2])]
    while level and len(apart) < len(hooks):
        apart.append(max(hooks, key=lambda h: min(np.linalg.norm(h - u) for u in apart)))
    for i in range(pick(level, 128, 84, 32)):
        at = hooks[(i * 7) % len(hooks)] if level == 0 else apart[i % len(apart)] + more.normal(0, 0.05, 3)
        grow = unit(around(i * 2.39996) + UP * more.uniform(-0.1, 1.1))
        long = pick(level, 0.235, 0.35, 0.552) * more.uniform(0.75, 1.2)
        side, face = lush.sideways(more, grow, 0.7), unit(grow + UP * 1.2)
        if level == 0:
            card(plant, "small_sprig", at, grow, side, long, long * 0.95, more.random(), 1, normal=face,
                 openness=more.uniform(0.55, 0.85))
        else:
            # Far off the leaves also stand for the bare twigs that are no longer there.
            lush.trimmed(plant, "small_sprig", [at, at + grow * long], long * 0.95, lush.upright(grow), more.random(), SPRIG,
                         normal=face, openness=more.uniform(0.55, 0.85))
    # Windfalls.
    if level == 0:
        for i in range(3):
            at = np.array([0.3, 0, 0]) + around(i * 2.4 + 0.5) * rng.uniform(0.7, 1.5)
            revolve(plant, "fruit", at, UP, [(0, 0.04), (0.04, 0.10), (0.12, 0.10), (0.16, 0.01)], pick(level, 6, 4, 3),
                    rng.random(), share=0.0)


# --- hydrangea -----------------------------------------------------------------------------

def hydrangea(plant, _):
    rng = np.random.default_rng(804)
    level = plant.level
    heart = np.array([0, 0, 0.55])
    heads = []
    # Dome positions: angle, elevation, colour.
    for i in range(19):
        high = 1 - (i + 0.5) / 19 * 0.96
        angle = i * 2.39996
        ring = math.sqrt(max(0.0, 1 - high * high))
        d = np.array([math.cos(angle) * ring, math.sin(angle) * ring, high])
        at = heart + d * np.array([0.88, 0.88, 0.95]) * rng.uniform(0.9, 1.05)
        colour = "hyd_white" if i in (0, 3, 4, 8, 13, 15) else ("hyd_sky" if i % 3 == 1 else "hyd_blue")
        heads.append((at, unit(d + UP * 0.35), rng.uniform(0.27, 0.35), colour, rng.random()))
    for i, (at, axis, r, colour, tone) in enumerate(heads):
        if level > 0 and i % 2 and i > pick(level, 0, 11, 6):
            continue
        if colour != "hyd_white":
            tone = lush.cool(tone)
        r *= pick(level, 1.0, 1.07, 1.25)
        sectors = pick(level, 11, 8, 5)
        lats = pick(level, [-0.5, 0.05, 0.6, 1.1, math.pi / 2], [-0.35, 0.55, math.pi / 2], [-0.2, 0.7, math.pi / 2])
        if level == 2:
            r *= 1.05
        # The painted head is laid over the ball like a cap: its top looks up, and the ragged edge of
        # flowers falls under the ball.
        b = UP - axis * axis[2]
        b = unit(b) if np.linalg.norm(b) > 0.15 else side_axes(axis)[1]
        a = np.cross(b, axis)
        full = math.pi / 2 - lats[0]
        points, normals, uvs = [], [], []
        for k, lat in enumerate(lats):
            row, nrow, urow = [], [], []
            paint_r = 0.475 * (math.pi / 2 - lat) / full
            for j in range(sectors + 1):
                lon = math.tau * j / sectors
                flat = a * math.cos(lon) + b * math.sin(lon)
                d = flat * math.cos(lat) + axis * math.sin(lat)
                bump = 1.0 + 0.045 * math.sin(lon * 3 + i) * math.cos(lat)
                row.append(at + d * r * bump)
                nrow.append(d)
                urow.append((0.5 + paint_r * math.cos(lon), 0.5 + paint_r * math.sin(lon)))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        plant.grid(colour, points, normals, uvs, tone, 0.4, openness=None)
        # Loose floret tufts break the outline of the ball.
        for j in range(pick(level, 10, 3, 0)):
            d = unit(axis * rng.uniform(0.0, 1.0) + (a * math.cos(j * 2.4) + b * math.sin(j * 2.4)))
            # A piece of the ragged rim of the same picture stands out of the ball.
            lean = np.cross(d, a * math.sin(j * 1.7) + b * math.cos(j * 1.7))
            grow = unit(d * 0.75 + lean * 0.8)
            across = unit(np.cross(grow, d))
            foot = at + d * r * 0.90 - grow * r * 0.16
            half, long = r * rng.uniform(0.40, 0.54), r * rng.uniform(0.44, 0.60)
            u = 0.5 + 0.10 * math.sin(j * 2.9)
            rows_ = [[foot - across * half, foot + across * half],
                     [foot - across * half + grow * long, foot + across * half + grow * long]]
            plant.grid(colour, rows_, [[d, d], [d, d]], [[(u - 0.24, 0.66), (u + 0.24, 0.66)], [(u - 0.24, 0.985), (u + 0.24, 0.985)]],
                       tone, 0.4, openness=0.45 + 0.5 * min(1.0, foot[2] / plant.height))
    total = pick(level, 120, 40, 12)
    more = np.random.default_rng(1804)
    for i in range(total):
        angle = i * 2.39996 + 0.7
        high = 0.85 - 1.0 * (i + 0.5) / total
        ring = math.sqrt(max(0.0, 1 - high * high))
        d = np.array([math.cos(angle) * ring, math.sin(angle) * ring, high])
        at = heart + d * np.array([0.78, 0.78, 0.78])
        at[2] = max(0.10, at[2])
        way = around(angle)
        grow = unit(way + UP * rng.uniform(-0.45, 0.35))
        long = pick(level, 0.42, 0.55, 0.80) * rng.uniform(0.8, 1.2)
        card(plant, "hyd_leaf", at, grow, np.cross(UP, grow) + UP * rng.uniform(-0.3, 0.3), long, long * 0.82,
             rng.random(), pick(level, 2, 1, 1), bend=0.3, normal=unit(way + UP), share=0.5)
        if level < 2 and i % 2 and d[2] > -0.15:
            # Young leaves in the seams between the heads, half hidden by them.
            grow = unit(way * 0.9 + d * 0.5 + UP * more.uniform(0.0, 0.6) + more.normal(0, 0.25, 3))
            long = pick(level, 0.30, 0.38, 0) * more.uniform(0.8, 1.2)
            card(plant, "hyd_leaf", heart + d * np.array([0.99, 0.99, 1.06]) - grow * long * 0.25, grow, lush.sideways(more, grow, 0.35),
                 long, long * 0.82, more.random(), pick(level, 2, 1, 1), bend=0.35, normal=unit(d + UP), openness=0.62, share=0.5)
        if level == 0 and i % 5 == 0:
            # Leaves that push out between the heads.
            out = heart + d * np.array([0.98, 0.98, 1.08])
            card(plant, "hyd_leaf", out, way + UP * 0.5, np.cross(UP, way), 0.34, 0.28, rng.random(), 2, bend=0.4,
                 normal=unit(d + UP), share=0.5)
    for i in range(pick(level, 7, 3, 0)):
        at = heads[i * 2][0]
        dark(plant, [around(i * 0.9) * 0.1, (at + heart * [1, 1, 0.6]) / 2, at], 0.03, 0.012, 3, 2)


# --- red spider lily -----------------------------------------------------------------------

def spiderlily(plant, _):
    rng = np.random.default_rng(805)
    level = plant.level
    total = pick(level, 30, 16, 8)
    for i in range(total):
        angle = i * 2.39996
        way = around(angle)
        base = way * rng.uniform(0.01, 0.10)
        long = rng.uniform(0.45, 0.80)
        droop = rng.uniform(0.25, 0.95)
        path = [base + way * long * (0.55 * t + 0.25 * droop * t * t) + UP * long * (1.05 * t - 0.75 * droop * t ** 2.4)
                for t in np.linspace(0, 1, pick(level, 6, 4, 3))]
        plant.strip("lily_blade", path, [pick(level, 0.062, 0.085, 0.14)] * len(path),
                    np.cross(UP, way) + way * rng.uniform(-0.25, 0.25), rng.random(), 0.7,
                    fold=0.012 if level == 0 else 0.0, normal=unit(way + UP))
    for h, (angle, far, high, scale) in enumerate([(0.3, 0.05, 1.10, 1.0), (3.4, 0.32, 0.88, 0.95),
                                                   (1.8, 0.30, 0.93, 1.0), (5.0, 0.18, 0.70, 0.75)]):
        way = around(angle)
        top = way * far + UP * high
        plant.stalk("stem_green", smooth([way * 0.03, way * far * 0.45 + UP * high * 0.55, top], pick(level, 4, 2, 2)),
                    [0.012] * pick(level, 5, 3, 3), pick(level, 5, 3, 3), 0.5, share=0.7)
        florets_ = pick(level, 7, 5, 4)
        for f in range(florets_):
            turn = math.tau * f / florets_ + h
            out = unit(around(turn) + UP * 0.12)
            a, b = side_axes(out)
            start = top + out * 0.035 * scale
            for p in range(pick(level, 5, 4, 2)):
                spin = math.tau * p / pick(level, 5, 4, 2) + 0.4
                d = unit(out * 0.8 + (a * math.cos(spin) + b * math.sin(spin)))
                # The petals run out and roll back on themselves.
                long = 0.14 * scale
                path = [top, start + d * long * 0.55 + UP * long * 0.28, start + d * long * 0.95 + UP * long * 0.12]
                if level == 0:
                    path.append(start + d * long * 0.82 - UP * long * 0.18)
                if level == 2:
                    path = [path[0], path[2]]
                wide = pick(level, 0.030, 0.040, 0.085) * scale
                plant.strip("lily_petal", path, [wide * 0.4] + [wide] * (len(path) - 2) + [wide * 0.55],
                            np.cross(d, UP), rng.random(), 0.7, normal=unit(UP + d), openness=0.95)
            if level < 2:
                grow = unit(out + UP * 0.45)
                for side in (np.cross(UP, grow), UP)[: pick(level, 2, 1, 1)]:
                    card(plant, "stamens", top, grow, side, 0.26 * scale, 0.22 * scale, rng.random(),
                         pick(level, 2, 1, 1), bend=-0.2, openness=1.0, share=0.7)


# --- trumpet gentian -----------------------------------------------------------------------

def leafy_stem(plant, rng, path, leaves, length, piece="lance"):
    for k in range(leaves):
        t = (k + 0.5) / leaves * (len(path) - 1)
        at = path[int(t)] + (path[min(int(t) + 1, len(path) - 1)] - path[int(t)]) * (t % 1)
        way = around(k * 2.39996 + rng.uniform(0, 1))
        grow = unit(way + UP * rng.uniform(0.15, 0.8))
        card(plant, piece, at, grow, np.cross(UP, grow), length * rng.uniform(0.8, 1.2), length * 0.42, rng.random(),
             pick(plant.level, 2, 1, 1), bend=0.3, normal=unit(way * 0.4 + UP), share=0.6)


def gentian(plant, _):
    rng = np.random.default_rng(806)
    level = plant.level
    flowers = [(0.2, 0.06, 0.82, 0.5), (2.6, 0.22, 0.70, 0.7), (4.4, 0.20, 0.60, 0.8), (1.3, 0.30, 0.50, 0.9),
               (5.6, 0.16, 0.74, 0.6), (3.5, 0.30, 0.38, 1.0), (0.9, 0.12, 0.45, 0.8)]
    for k, (angle, far, high, lean) in enumerate(flowers):
        way = around(angle)
        neck = way * far + UP * high
        path = smooth([way * 0.04, way * far * 0.5 + UP * high * 0.65, neck], pick(level, 4, 3, 2))
        plant.stalk("stem_green", path, [0.010] * len(path), 3, 0.4, share=0.6)
        axis = unit(UP + way * lean)
        rows = pick(level, [(0, 0.012), (0.05, 0.030), (0.12, 0.042), (0.165, 0.058), (0.185, 0.075)],
                    [(0, 0.012), (0.07, 0.036), (0.15, 0.052), (0.185, 0.080)], [(0, 0.015), (0.185, 0.095)])
        revolve(plant, "gentian", neck - axis * 0.01, axis, rows, pick(level, 10, 10, 5), rng.random(),
                lobes=5 if level < 2 else 0, flare=0.030)
        if level == 0:
            a, b = side_axes(axis)
            plant.stalk("gold_dot", [neck + axis * 0.05, neck + axis * 0.18], [0.005, 0.010], 3, 0.5)
            for j in range(3):
                d = a * math.cos(j * 2.1) + b * math.sin(j * 2.1)
                card(plant, "lance", neck - axis * 0.01, axis + d * 0.45, np.cross(axis, d), 0.085, 0.025, 0.4, 1,
                     normal=d)
        leafy_stem(plant, rng, path, pick(level, 8, 5, 3), pick(level, 0.14, 0.18, 0.26))
    for k in range(pick(level, 3, 2, 0)):
        way = around(k * 2.2 + 4.9)
        top = way * 0.22 + UP * (0.56 + 0.07 * k)
        plant.stalk("stem_green", [way * 0.04, way * 0.14 + UP * 0.35, top], [0.008] * 3, 3, 0.4)
        revolve(plant, "gentian", top, UP + way * 0.4, [(0, 0.01), (0.05, 0.027), (0.10, 0.017), (0.13, 0.002)],
                pick(level, 7, 5, 4), rng.random())
    for i in range(pick(level, 34, 16, 6)):
        way = around(i * 2.39996)
        at = way * rng.uniform(0.02, 0.28)
        grow = unit(way + UP * rng.uniform(0.2, 1.1))
        card(plant, "lance", at, grow, np.cross(UP, grow), rng.uniform(0.18, 0.30), pick(level, 0.085, 0.11, 0.18),
             rng.random(), pick(level, 2, 1, 1), bend=0.35, share=0.4)


# --- white starwort ------------------------------------------------------------------------

def starwort(plant, _):
    rng = np.random.default_rng(807)
    level = plant.level
    total = pick(level, 30, 18, 8)
    for i in range(30):
        angle = i * 2.39996
        spread = math.sqrt((i + 0.5) / 30)
        way = around(angle)
        top = way * 0.42 * spread + UP * (0.50 - 0.28 * spread ** 2 + rng.uniform(-0.07, 0.07))
        axis = unit(UP + way * spread * 0.9 + around(rng.uniform(0, 6.3)) * 0.2)
        size = rng.uniform(0.050, 0.068) * pick(level, 1.0, 1.2, 1.7)
        tone = rng.random()
        if i >= total:
            continue
        path = [way * 0.03, way * 0.25 * spread + UP * top[2] * 0.7, top]
        plant.stalk("stem_green", path, [0.006] * 3, 3, 0.5, share=0.6)
        plant.disc("star", top, axis, angle, size, size * 0.30, 1, pick(level, 12, 8, 6), tone, share=0.6)
        if level < 2:
            leafy_stem(plant, rng, np.array(path), pick(level, 3, 2, 1), 0.11)
    for i in range(pick(level, 46, 22, 9)):
        way = around(i * 2.39996 + 0.4)
        at = way * rng.uniform(0.04, 0.36) + UP * rng.uniform(0.0, 0.16)
        grow = unit(way + UP * rng.uniform(0.1, 1.1))
        card(plant, "lance", at, grow, np.cross(UP, grow), rng.uniform(0.13, 0.20), pick(level, 0.07, 0.10, 0.17),
             rng.random(), 1, bend=0.3, share=0.4)


# --- red plume grass -----------------------------------------------------------------------

def redgrass(plant, _):
    rng = np.random.default_rng(808)
    level = plant.level
    total = pick(level, 90, 54, 27)
    for i in range(total):
        angle = i * 2.39996
        way = around(angle)
        base = way * 0.24 * math.sqrt((i + 0.5) / total)
        long = rng.uniform(0.7, 1.35)
        lean, droop = rng.uniform(0.12, 0.55), rng.uniform(0.1, 0.85)
        path = [base + way * long * (lean * t + 0.45 * droop * t ** 2.5) + UP * long * (t - 0.55 * droop * t ** 2.6)
                for t in np.linspace(0, 1, pick(level, 6, 4, 2 if i % 3 else 3))]
        wide = pick(level, 0.038, 0.078, 0.145)
        piece, side = "olive_blade" if i % 4 == 3 else "red_blade", np.cross(UP, way) + way * rng.uniform(-0.5, 0.5)
        if level < 2:
            plant.strip(piece, path, [wide] * len(path), side, rng.random(), 0.8, normal=unit(way + UP))
        else:
            lush.trimmed(plant, piece, path, wide, side, rng.random(), BLADE if i % 3 == 0 else BLADE[::2], 0.8, normal=unit(way + UP))
    # The plumes stand in the same places at every level.
    rng.random(5 * (90 - total))
    count = pick(level, 17, 13, 14)
    for i in range(17):
        # The plumes all bow to the same side, as the wind has combed them.
        angle = i * 2.39996
        way = around(angle)
        base = way * rng.uniform(0.0, 0.18)
        high = rng.uniform(1.25, 1.90)
        blow = unit(np.array([-1.0 if i % 4 != 2 else 0.9, 0.15, 0]) + way * 0.55)
        head = base + blow * high * 0.20 + UP * high * 0.72
        tone = rng.random()
        if i >= count:
            continue
        if level == 2:
            lush.trimmed(plant, "red_blade", [base, head], 0.035, np.cross(UP, blow), tone, BLADE[::2], 0.7)
        else:
            plant.stalk("red_blade", [base, base + blow * high * 0.06 + UP * high * 0.42, head], [0.008, 0.006, 0.004], 3, tone, share=0.7)
        long = high * 0.46
        piece = "plume" if i % 3 else "plume_pale"
        grow = unit(blow * 0.55 + UP * 0.85)
        sides = (np.cross(UP, blow), unit(np.cross(grow, np.cross(UP, blow))))
        for k, side in enumerate(sides[: pick(level, 2, 1, 1)]):
            path = [head - grow * 0.12 + grow * long * t - UP * long * 0.34 * t * t + blow * long * 0.25 * t * t
                    for t in np.linspace(0, 1, pick(level, 5, 4, 3))]
            # The painted plume bows to +u: turn it so it bows with the wind.
            across = side if np.dot(np.cross(grow, side), np.cross(grow, blow - grow * np.dot(blow, grow))) >= 0 else side
            if k == 0:
                across = unit(np.cross(grow, across))
                if np.dot(across, blow - UP * 0.5) < 0:
                    across = -across
            lush.trimmed(plant, piece, path, long * pick(level, 0.52, 0.60, 0.68) * (1.0 if k == 0 else 0.55), across, tone,
                         pick(level, PLUMES, PLUMES[:1] + PLUMES[2:], PLUMES[::2]), 1.0, normal=unit(UP + way * 0.4), openness=0.9)


# --- lotus ---------------------------------------------------------------------------------

def lotus_flower(plant, rng, at, scale):
    level = plant.level
    rings = pick(level, [(9, 0.25, 0.45, 1.0), (8, 0.75, 0.40, 0.90), (6, 1.7, 0.0, 0.72)],
                 [(7, 0.3, 0.45, 1.0), (5, 1.3, 0.1, 0.8)], [(5, 0.6, 0.45, 1.0)])
    for ring, (count, rise, curl, size) in enumerate(rings):
        for j in range(count):
            out = around(math.tau * j / count + ring * 0.4)
            plant.petal("lotus_petal", at + UP * ring * 0.01, out, UP, 0.22 * scale * size, 0.14 * scale * size, rise,
                        curl, 0.3 + 0.2 * ring, segments=pick(level, 3, 2, 1), share=0.3)
    revolve(plant, "gold_dot", at + UP * 0.01, UP, [(0, 0.025 * scale), (0.07 * scale, 0.055 * scale),
                                                    (0.08 * scale, 0.004)], pick(level, 9, 6, 4), 0.5)


def lotus(plant, _):
    rng = np.random.default_rng(809)
    level = plant.level
    # x, y, height over the water, radius.
    pads = [(-0.15, 0.85, 0.34, 0.42), (0.85, 0.35, 0.22, 0.52), (0.25, -0.25, 0.012, 0.36), (-0.75, -0.05, 0.018, 0.34),
            (0.75, -0.55, 0.024, 0.38), (-0.20, -0.85, 0.030, 0.40), (-0.75, 0.65, 0.10, 0.26), (0.30, 0.45, 0.14, 0.30),
            (-0.65, -0.70, 0.008, 0.22), (0.20, -0.62, 0.036, 0.16), (1.05, -0.10, 0.042, 0.20)]
    for i, (x, y, z, r) in enumerate(pads):
        if level == 2 and i > 7:
            break
        at = np.array([x, y, z])
        axis = unit(UP + around(i * 2.1) * (0.16 if z > 0.05 else 0.0))
        plant.disc("lotus_pad", at, axis, i * 2.4, r, r * (0.12 if z > 0.05 else 0.02), pick(level, 2, 1, 1),
                   pick(level, 22, 12, 6), rng.random(), wave=0.05 if z > 0.05 else 0.0, share=0.0)
        if z > 0.05 and level < 2:
            plant.stalk("stem_green", [at * [0.9, 0.9, 0] - UP * 0.1, at - UP * 0.01], [0.016, 0.012],
                        pick(level, 5, 3, 3), 0.5, share=0.0)
    big = np.array([-0.45, -0.30, 0.20])
    plant.stalk("stem_green", [big * [1, 1, 0] - UP * 0.1, big], [0.02, 0.015], 4, 0.5, share=0.0)
    lotus_flower(plant, rng, big, 1.45)
    for k, (x, y, z, s) in enumerate([(0.15, 0.20, 0.62, 1.1), (-0.90, 0.35, 0.42, 0.85), (0.50, -0.30, 0.32, 1.0),
                                      (-0.05, -0.55, 0.22, 1.05)]):
        at = np.array([x, y, z])
        lean = around(k * 1.9) * 0.12
        plant.stalk("stem_green", [at * [0.9, 0.9, 0] - UP * 0.1, at * [0.97, 0.97, 0.55], at], [0.016, 0.013, 0.012],
                    pick(level, 5, 3, 3), 0.5, share=0.2)
        rows = pick(level, [(0, 0.025), (0.05, 0.080), (0.11, 0.085), (0.17, 0.052), (0.23, 0.002)],
                    [(0, 0.03), (0.08, 0.090), (0.23, 0.002)], [(0, 0.03), (0.09, 0.10), (0.23, 0.002)])
        revolve(plant, "lotus_petal", at, UP + lean, [(h * s, r * s) for h, r in rows], pick(level, 9, 6, 4),
                rng.random(), share=0.2)
        if level == 0:
            for j in range(4):
                out = around(j * math.pi / 2 + k)
                plant.petal("lotus_petal", at + out * 0.015, out, UP, 0.085 * s, 0.075 * s, 1.0, 1.1, 0.5,
                            segments=3, share=0.2)


# --- cliff juniper -------------------------------------------------------------------------

def juniper_cliff(plant, _):
    """Origin on the lip of a ledge: the crown stands on top, the trunk creeps over towards +x
    and hangs down the face."""
    level = plant.level
    # Little sway, and none lost below the origin.
    plant.sway = lambda z, share: float(min(0.45, 0.12 + abs(z) * 0.08) * share)
    spine = [(-0.75, 0, -0.55), (-0.55, 0, 0.0), (-0.05, 0.02, 0.45), (0.65, 0, 0.35), (1.15, -0.05, -0.35), (0.80, 0.05, -1.15),
             (1.20, 0, -1.95), (0.95, -0.08, -2.75), (1.30, 0, -3.50), (1.15, 0, -4.15)]
    more = np.random.default_rng(1810)
    creep = wood(plant, spine, 0.22, 0.035, pick(level, 9, 6, 4), pick(level, 24, 12, 7))
    wood(plant, [(0.0, 0, 0.42), (-0.15, 0.1, 1.0), (0.35, 0, 1.45), (0.85, -0.1, 1.55)], 0.14, 0.02,
         pick(level, 7, 4, 3), pick(level, 8, 4, 3))
    # Pads of needles: centre, radius, the point of the trunk that feeds them.
    pads = [((0.15, 0.0, 1.40), 0.85, (-0.1, 0.05, 0.9)), ((0.95, -0.25, 1.65), 0.62, (0.35, 0, 1.45)),
            ((-0.50, 0.30, 1.15), 0.55, (-0.1, 0.1, 1.0)), ((0.55, 0.45, 0.95), 0.50, (0.2, 0, 0.45)),
            ((1.60, -0.30, -0.55), 0.55, (1.15, -0.05, -0.35)), ((0.40, 0.40, -1.40), 0.52, (0.8, 0.05, -1.15)),
            ((1.70, 0.20, -2.20), 0.58, (1.2, 0, -1.95)), ((0.55, -0.35, -2.90), 0.50, (0.95, -0.08, -2.75)),
            ((1.70, -0.10, -3.45), 0.46, (1.3, 0, -3.5)), ((1.05, 0.10, -4.35), 0.55, (1.15, 0, -4.15))]
    for number, (centre, radius, feed) in enumerate(pads):
        centre, feed = np.array(centre, float), np.array(feed, float)
        radius *= 1.12
        if level < 2:
            wood(plant, [feed, (feed + centre) / 2 + UP * 0.08, centre], 0.06, 0.012, pick(level, 5, 3, 3), 3)
        # Every pad is a heap of round tufts, each a bunch of shoots from one point of a twig.
        tufts = max(2, int(round(radius * radius * pick(level, 19, 13, 5.2))))
        for k in range(tufts):
            spread = math.sqrt((k + 0.4) / tufts)
            way = around(k * 2.39996 + number)
            heart = centre + way * radius * 0.78 * spread + UP * (radius * 0.40 * (1 - spread ** 2) * more.uniform(0.4, 1.1) - 0.17)
            juniper_tuft(plant, more, heart, unit(way * spread + UP * 0.9), pick(level, 10, 5, 3), pick(level, 0.52, 0.67, 1.06),
                         0.40 + 0.25 * spread + 0.25 * (heart[2] - centre[2]) / radius)
    # Young shoots along the hanging trunk close the bare stretches between the pads.
    for k in range(pick(level, 16, 9, 4)):
        t = 0.30 + 0.67 * (k + 0.5) / pick(level, 16, 9, 4)
        at, way = lush.along(creep, t)
        out = unit(np.cross(way, UP) * (1 if k % 2 else -1) + around(k * 2.4) * 0.7)
        juniper_tuft(plant, more, at + out * 0.07, unit(out + UP * 0.7), pick(level, 7, 4, 2), pick(level, 0.42, 0.56, 0.95), 0.42)


def juniper_tuft(plant, rng, heart, axis, count, size, light):
    """Shoots that spring from `heart` around `axis` and turn up to the light."""
    for i in range(count):
        d = around(i * 2.39996 + rng.uniform(0, 0.8))
        open_ = math.sqrt((i + 0.3) / count)
        grow = unit(axis * (1.15 - 0.55 * open_) + d * 0.95 * open_ + UP * 0.35)
        long = size * rng.uniform(0.78, 1.18)
        card(plant, "juniper_a" if i % 2 else "juniper_b", heart + d * 0.05, grow,
             unit(np.cross(d + rng.normal(0, 0.35, 3), grow)), long, long * 0.80, rng.random(), 1,
             normal=unit(axis * 0.7 + d * open_ * 0.7 + UP * 0.5),
             openness=float(np.clip(light + 0.22 * grow[2] + rng.uniform(-0.1, 0.1), 0.1, 0.95)))


# --- purple bellflower ---------------------------------------------------------------------

def bellflower(plant, _):
    rng = np.random.default_rng(811)
    level = plant.level
    stems = pick(level, 5, 4, 3)
    for i in range(stems):
        way = around(math.tau * i / stems + rng.uniform(-0.3, 0.3))
        high, far = rng.uniform(0.68, 0.95), rng.uniform(0.40, 0.60)
        controls = [way * 0.03, way * far * 0.18 + UP * high * 0.70, way * far * 0.55 + UP * high,
                    way * far * 0.90 + UP * high * 0.90, way * far * 1.12 + UP * high * 0.66]
        path = smooth(controls, pick(level, 10, 6, 4))
        plant.stalk("stem_green", path, np.linspace(0.011, 0.004, len(path)), 3, 0.5, share=0.6)
        count = pick(level, 7, 6, 4)
        for k in range(count):
            t = 0.36 + 0.64 * (k + 0.5) / count
            s = t * (len(path) - 1)
            at = path[int(s)] + (path[min(int(s) + 1, len(path) - 1)] - path[int(s)]) * (s % 1)
            side = np.cross(UP, way) * (0.045 if k % 2 else -0.045)
            neck = at + side - UP * 0.035
            size = (1.15 - 0.45 * t) * pick(level, 1.0, 1.15, 1.5)
            rows = pick(level, [(0, 0.004), (0.022, 0.032), (0.065, 0.034), (0.095, 0.046)],
                        [(0, 0.004), (0.03, 0.033), (0.095, 0.046)], [(0, 0.01), (0.095, 0.050)])
            revolve(plant, "bell", neck, unit(-UP + side * 6 + way * 0.15), [(h * size, r * size) for h, r in rows],
                    pick(level, 7, 6, 4), rng.random(), lobes=5 if level == 0 else 0, flare=0.012)
            if level == 0:
                plant.stalk("stem_green", [at, neck + UP * 0.012, neck], [0.003] * 3, 3, 0.5)
        leafy_stem(plant, rng, path[: max(3, len(path) // 2)], pick(level, 6, 4, 2), pick(level, 0.17, 0.22, 0.32))
    for i in range(pick(level, 26, 12, 6)):
        way = around(i * 2.39996)
        grow = unit(way + UP * rng.uniform(0.3, 1.2))
        card(plant, "lance", way * rng.uniform(0.02, 0.16), grow, np.cross(UP, grow), rng.uniform(0.20, 0.32),
             pick(level, 0.10, 0.14, 0.22), rng.random(), pick(level, 2, 1, 1), bend=0.4, share=0.4)


PLANTS = {
    "fantree_a": (fantree, 11.0),
    "wisteria_a": (wisteria, 4.9),
    "persimmon_a": (persimmon, 4.3),
    "hydrangea_a": (hydrangea, 1.8),
    "spiderlily_a": (spiderlily, 1.2),
    "gentian_a": (gentian, 1.0),
    "starwort_a": (starwort, 0.6),
    "redgrass_a": (redgrass, 1.7),
    "lotus_a": (lotus, 0.7),
    "juniper_cliff_a": (juniper_cliff, 2.2),
    "bellflower_a": (bellflower, 1.0),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    paint.build(LAYOUT).save(OUT / "textures" / ATLAS_NAME, optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
