"""Flora of the Narrows from plate 216: sail-leaf tree, silver bloom shrub, trumpet vine, sea holly,
sea-pink cushion, gold-star stonecrop, red glasswort, silver plume grass, bladder wrack and ribbon
weed. Atlas and three levels of detail each. Stems and trunks are painted in the atlas (the plate
wants pale and blue wood), so every surface is on the "leaves" mesh.

Usage: python tools/blender/flora/narrows.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_northcoast as lush  # noqa: E402
from atlas import blade, edge_of, lerp, rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, unit  # noqa: E402
from parts import export  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"
WARM, COOL = (255, 240, 188), (24, 40, 58)


# --- painters ------------------------------------------------------------------------------

def bez(a, b, c, t):
    return tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in range(2))


# A sail: hub corner A, far tip B, side corner C; the edges bow a little. The geometry uses the
# same curves, so the painted rim lies on the edge of the mesh.
SAIL_A, SAIL_B, SAIL_C = (0.95, 0.04), (0.76, 0.975), (0.035, 0.17)
SAIL_AB, SAIL_BC, SAIL_CA = (0.94, 0.54), (0.33, 0.50), (0.50, 0.045)


def sail(piece, rng, body, shade, glow, rim, veins):
    ab = [bez(SAIL_A, SAIL_AB, SAIL_B, t) for t in np.linspace(0, 1, 24)]
    bc = [bez(SAIL_B, SAIL_BC, SAIL_C, t) for t in np.linspace(0, 1, 24)]
    ca = [bez(SAIL_C, SAIL_CA, SAIL_A, t) for t in np.linspace(0, 1, 24)]
    piece.shape(ab + bc + ca, body)
    # Broad painted facets that fan out of the hub.
    for i in range(1, 23, 2):
        tone = lerp(body, shade if i % 4 == 1 else glow, rng.uniform(0.18, 0.75))
        piece.shape([SAIL_A, bc[i], bc[min(23, i + rng.integers(1, 3))]], tone)
    for i in range(veins):
        end = bez(SAIL_B, SAIL_BC, SAIL_C, (i + 0.5) / veins)
        tip = tuple(SAIL_A[k] + (end[k] - SAIL_A[k]) * rng.uniform(0.72, 0.95) for k in range(2))
        mid = ((SAIL_A[0] + tip[0]) / 2 + 0.02, (SAIL_A[1] + tip[1]) / 2 + 0.02)
        piece.line([SAIL_A, mid, tip], lerp(body, (214, 230, 196), rng.uniform(0.12, 0.34)), rng.uniform(1.0, 3.0))

    # The orange rim: wide along the tip side, a thin line elsewhere.
    def band(edge, wide):
        inner = []
        for i, p in enumerate(edge):
            w = wide * math.sin(math.pi * (0.08 + 0.84 * i / (len(edge) - 1))) ** 0.5
            d = (0.55 - p[0], 0.40 - p[1])
            n = math.hypot(*d)
            inner.append((p[0] + d[0] / n * w, p[1] + d[1] / n * w))
        piece.shape(edge + inner[::-1], rim)

    band(ab, 0.060)
    band(bc, 0.030)
    band(ca, 0.012)
    piece.line(ab + bc + ca + ab[:1], lerp(rim, (90, 40, 30), 0.55), 2.4)
    piece.line([SAIL_A, (0.82, 0.14), (0.66, 0.24)], lerp(body, (200, 190, 140), 0.55), 6.0)


def bark(piece, rng, base, light, dark, strokes=170):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], base)
    for k in range(strokes):
        x, y = rng.uniform(0, 1), rng.uniform(-0.25, 1)
        tone = lerp(base, light if k % 2 else dark, rng.uniform(0.25, 0.95))
        long = rng.uniform(0.12, 0.42)
        wide = rng.uniform(0.008, 0.05)
        bend = rng.uniform(-0.05, 0.05)
        piece.shape([(x, y), (x + wide + bend, y + long * 0.5), (x + bend * 0.3, y + long),
                     (x + bend, y + long * 0.5)], tone)
    for _ in range(14):
        x, y = rng.uniform(0.02, 0.98), rng.uniform(0, 0.75)
        piece.line([(x, y), (x + rng.uniform(-0.04, 0.04), y + 0.12), (x + rng.uniform(-0.04, 0.04), y + 0.25)],
                   lerp(dark, (60, 44, 40), 0.5), 1.8)


def gradient(piece, stops, rng, speck=0, streak=0, shine=False):
    """Fills the piece bottom to top through `stops` (y, colour); skins of plump parts."""
    for i in range(96):
        y = i / 95
        for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
            if y0 <= y <= y1:
                colour = lerp(c0, c1, (y - y0) / max(1e-6, y1 - y0))
        piece.shape([(0, i / 96), (1, i / 96), (1, (i + 1.3) / 96), (0, (i + 1.3) / 96)], colour)
        # A shaded and a lit flank, so the round form reads in the paint too.
        piece.line([(0.55, y), (0.92, y)], lerp(colour, COOL, 0.22), 2.0)
        piece.line([(0.13, y), (0.34, y)], lerp(colour, WARM, 0.20), 2.0)
    for _ in range(speck):
        piece.disc(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.008, 0.022), rgb("#D9E4C4"))
    for _ in range(streak):
        x, y = rng.uniform(0, 1), rng.uniform(0, 0.8)
        colour = stops[0][1] if y < 0.5 else stops[-1][1]
        piece.line([(x, y), (x + rng.uniform(-0.03, 0.03), y + rng.uniform(0.08, 0.3))],
                   lerp(colour, WARM if rng.random() < 0.5 else COOL, 0.3), 1.8)
    if shine:
        piece.line([(0.22, 0.45), (0.20, 0.62), (0.23, 0.78)], rgb("#D6EFD2"), 5.0)


def silver_petal(piece, rng):
    paint.petal(piece, rgb("#EEF1EC"), rgb("#9DB4C4"), veins=0)
    piece.shape([(0.5, 0.95), (0.76, 0.72), (0.66, 0.40), (0.52, 0.10), (0.62, 0.55)], rgb("#C4D3DA"))
    piece.shape([(0.34, 0.80), (0.24, 0.62), (0.40, 0.30), (0.40, 0.60)], rgb("#FFFFFF"))
    for i in range(7):
        x = 0.5 + (i - 3) * 0.10
        piece.line([(0.5, 0.05), (0.5 + (x - 0.5) * 0.8, 0.45), (x, 0.82 - abs(x - 0.5) * 0.4)], rgb("#A9BFCB"), 1.3)


def teal_leaf(piece, rng, colour, width=0.3):
    blade(piece, (0.5, 0.01), math.pi / 2, 0.97 * piece.h / piece.w, width * piece.w / piece.h * 2.9, colour,
          peak=0.5, width=2.6, steps=36)


def trumpet_face(piece, rng):
    red, orange = rgb("#DC4330"), rgb("#EE7032")
    pts = []
    for i in range(101):
        a = math.tau * i / 100
        r = 0.475 * (0.86 + 0.14 * abs(math.cos(a * 2.5)) ** 0.5)
        pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
    piece.shape(pts, red, rgb("#7E2420"), 3.0)
    for k in range(5):
        a = math.tau * k / 5
        for off, colour, wide in ((0.0, orange, 9.0), (0.26, lerp(red, orange, 0.6), 3.0), (-0.26, rgb("#B93028"), 3.0)):
            piece.line([(0.5, 0.5), (0.5 + 0.40 * math.cos(a + off), 0.5 + 0.40 * math.sin(a + off))], colour, wide)
    piece.disc(0.5, 0.5, 0.17, rgb("#B02A26"))
    piece.disc(0.5, 0.5, 0.11, rgb("#6E1A20"))
    for k in range(4):
        a = k * 1.7 + 0.5
        at = (0.5 + 0.10 * math.cos(a), 0.5 + 0.10 * math.sin(a))
        piece.line([(0.5, 0.5), at], rgb("#F2C86A"), 3.0)
        piece.disc(at[0], at[1], 0.022, rgb("#FFE59A"))


def heart_leaf(piece, rng, colour):
    half = [(0.5, 0.02), (0.60, 0.16), (0.76, 0.34), (0.93, 0.58), (0.93, 0.76), (0.82, 0.90), (0.66, 0.93),
            (0.55, 0.86), (0.5, 0.78)]
    outline = half + [(1 - x, y) for x, y in half[-2:0:-1]]
    piece.shape(outline, colour)
    piece.shape(half + [(0.5, 0.4)], lerp(colour, COOL, 0.24))
    rib = lerp(colour, (214, 240, 190), 0.5)
    piece.line([(0.5, 0.80), (0.5, 0.10)], rib, 5.0)
    for y, x, ey in [(0.70, 0.84, 0.70), (0.62, 0.82, 0.48), (0.48, 0.70, 0.30)]:
        for side in (1, -1):
            piece.line([(0.5, y + 0.06), (0.5 + side * (x - 0.5) * 0.6, y - 0.02), (0.5 + side * (x - 0.5), ey)],
                       lerp(rib, colour, 0.3), 2.4)
    piece.line(outline + outline[:1], edge_of(colour), 4.0)


def spiny_leaf(piece, rng, colour, rib, teeth):
    half = [(0.5, 0.0)]
    for i in range(teeth):
        t = (i + 1) / (teeth + 1)
        body = 0.47 * math.sin(math.pi * min(1.0, t * 0.9 + 0.08)) ** 0.6
        half.append((0.5 + body * 0.42, t - 0.055))
        half.append((0.5 + body, t + 0.045))
    half.append((0.56, 0.86))
    outline = half + [(0.5, 1.0)] + [(1 - x, y) for x, y in half[:0:-1]]
    piece.shape(outline, colour)
    piece.shape(half + [(0.5, 1.0)], lerp(colour, COOL, 0.22))
    piece.line([(0.5, 0.0), (0.5, 0.95)], rib, 5.0)
    for i in range(teeth):
        t = (i + 1) / (teeth + 1)
        for x, y in (half[2 + i * 2], (1 - half[2 + i * 2][0], half[2 + i * 2][1])):
            piece.line([(0.5, t - 0.10), (0.5 + (x - 0.5) * 0.93, y - 0.005)], lerp(rib, colour, 0.25), 2.4)
    piece.line(outline + outline[:1], lerp(rib, colour, 0.35), 3.0)


def thistle_head(piece, rng):
    piece.shape([(0, 0), (1, 0), (1, 1), (0, 1)], rgb("#31568A"))
    for row in range(11):
        for col in range(14):
            x, y = (col + 0.5 * (row % 2)) / 14, (row + 0.4) / 11
            colour = lerp(rgb("#4F86B4"), rgb("#8CC0C0"), rng.random() * (0.4 + 0.6 * y))
            piece.disc(x, y, 0.036, colour, rgb("#203860"))
            piece.line([(x, y), (x + 0.012, y + 0.04)], rgb("#C6E0DC"), 1.6)


def sea_pink(piece, rng, petal, heart):
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        pts = [(0.5, 0.5)]
        for i in range(17):
            d = a + (i / 16 - 0.5) * math.tau / 5 * 1.14
            r = 0.47 - 0.055 * math.exp(-(((i / 16 - 0.5) / 0.10) ** 2)) - 0.07 * abs(i / 16 - 0.5) ** 2 * 4
            pts.append((0.5 + math.cos(d) * r, 0.5 + math.sin(d) * r))
        piece.shape(pts, petal, rgb("#94506A"), 2.4)
        for off in (-0.2, 0.0, 0.2):
            piece.line([(0.5, 0.5), (0.5 + math.cos(a + off) * 0.32, 0.5 + math.sin(a + off) * 0.32)],
                       lerp(petal, heart, 0.45), 2.0)
    piece.disc(0.5, 0.5, 0.13, rgb("#F4EFD8"))
    piece.disc(0.5, 0.5, 0.075, rgb("#E9C04A"), rgb("#8A6420"))


def fleshy_sprig(piece, rng):
    greens = [rgb("#4E8A62"), rgb("#3F7A5C"), rgb("#66995E"), rgb("#2F6050")]
    for k in range(44):
        t = k / 44
        x, y = 0.5 + rng.uniform(-0.22, 0.22) * (0.4 + t), 0.04 + 0.66 * t
        angle = math.pi / 2 + rng.uniform(-1.3, 1.3) * (1 - 0.5 * t)
        blade(piece, (x, y), angle, rng.uniform(0.20, 0.30), 0.38, greens[rng.integers(0, 4)], peak=0.62,
              veins=False, width=2.2, steps=10)


def star_petal(piece, rng):
    pts = [(0.45, 0.02), (0.22, 0.34), (0.30, 0.66), (0.5, 0.99), (0.70, 0.66), (0.78, 0.34), (0.55, 0.02)]
    piece.shape(pts, rgb("#F6D23A"), rgb("#8E6616"), 3.0)
    piece.shape([(0.45, 0.02), (0.55, 0.02), (0.64, 0.36), (0.5, 0.55), (0.36, 0.36)], rgb("#E9801C"))
    piece.line([(0.5, 0.05), (0.5, 0.92)], rgb("#C99A1C"), 2.4)


def plume(piece, rng):
    spine = [(0.5 + 0.08 * math.sin(t * 2.6) * t, t * 0.95) for t in np.linspace(0, 1, 30)]
    for k in range(360):
        t = rng.uniform(0.04, 1.0)
        x, y = spine[int(t * 29)]
        side = 1 if k % 2 else -1
        reach = 0.42 * math.sin(math.pi * min(1.0, t * 0.88 + 0.08)) ** 0.8 * rng.uniform(0.45, 1.0)
        end = (min(0.99, max(0.01, x + side * reach)), min(0.995, y + rng.uniform(0.05, 0.14)))
        colour = lerp(rgb("#BFC3B4"), rgb("#F4F0E0") if rng.random() < 0.6 else rgb("#8E9A96"), rng.random())
        piece.line([(x, y), ((x + end[0]) / 2, y + (end[1] - y) * 0.62), end], colour, rng.uniform(1.6, 3.2))
    piece.shape([(p[0] - 0.035, p[1]) for p in spine[2:-2]] + [(p[0] + 0.035, p[1]) for p in spine[-3:1:-1]],
                rgb("#C9CCBC"))
    piece.line(spine, rgb("#84887A"), 2.6)


def long_blade(piece, rng, colour, stripes=2):
    piece_aspect = piece.h / piece.w
    blade(piece, (0.5, 0.0), math.pi / 2, 0.995 * piece_aspect, 0.93 / piece_aspect, colour, peak=0.34,
          veins=True, width=2.6, steps=60)
    for i in range(stripes):
        x = 0.5 + (i - (stripes - 1) / 2) * 0.22
        piece.line([(0.5, 0.02), (x, 0.3), (x, 0.55), (0.5, 0.93)], lerp(colour, (200, 228, 170), 0.35), 1.6)


def wrack_frond(piece, rng):
    olive = rgb("#6E6A30")
    left = [(0.5 - 0.40 - 0.07 * math.sin(t * 19), t) for t in np.linspace(0, 1, 30)]
    right = [(0.5 + 0.40 + 0.07 * math.sin(t * 17 + 2), t) for t in np.linspace(0, 1, 30)]
    piece.shape(left + right[::-1], olive, rgb("#35301A"), 4.0)
    piece.shape([(0.5, 0.0)] + right + [(0.5, 1.0)], lerp(olive, COOL, 0.22))
    piece.line([(0.5, 0.0), (0.47, 0.4), (0.52, 0.7), (0.5, 1.0)], rgb("#A49A4C"), 7.0)
    for _ in range(26):
        piece.disc(rng.uniform(0.2, 0.8), rng.uniform(0.05, 0.95), rng.uniform(0.018, 0.05), rgb("#9C9446"))


def fine_teal_leaf(piece, rng, colour):
    """A thick, glossy lance leaf: pale midrib, a cool half, the sky on its lit side."""
    lush.leaf(piece, lush.lance(0.355, 0.46, 0.85), (0.5, 0.01), math.pi / 2, 0.98 * piece.h / piece.w, colour, curl=0.03,
              width=2.4, steps=30, veins=8, gloss=0.20, rib=0.6)


def fine_heart_leaf(piece, rng, colour):
    """The heart leaf hangs: notch and stalk at the top of the piece, tip at the bottom."""
    piece.line([(0.5, 1.0), (0.51, 0.93), (0.5, 0.84)], lerp(colour, (190, 190, 120), 0.4), 5.0)
    lush.leaf(piece, lush.HEART, (0.5, 0.975), -math.pi / 2, 0.95, colour, curl=0.06, width=2.6, steps=22, veins=6, gloss=0.16)


def fine_silver_petal(piece, rng):
    """A broad petal like beaten silver: cool folds that run to the heart, a white rim."""
    half = [(0.05, 0.0), (0.10, 0.08), (0.18, 0.20), (0.27, 0.34), (0.34, 0.48), (0.385, 0.62), (0.39, 0.74), (0.355, 0.85),
            (0.28, 0.93), (0.18, 0.975), (0.08, 0.975), (0.0, 0.955)]
    lush.leaf(piece, half, (0.5, 0.02), math.pi / 2, 1.16, rgb("#DDE4E6"), width=2.2, steps=20, veins=0, depth=0.8, rim=0.22, rib=0.0)
    for k in range(-3, 4):
        x = k * 0.10
        top = 0.86 - 1.1 * x * x * 4
        tone = rgb("#A9BFCB") if k % 2 else rgb("#FBFCF8")
        piece.line([(0.5 + x * 0.15, 0.06), (0.5 + x * 0.8, 0.45), (0.5 + x * 1.05, top)], tone, 1.4 if k % 2 else 2.4)
    piece.shape([(0.44, 0.02), (0.56, 0.02), (0.60, 0.20), (0.5, 0.30), (0.40, 0.20)], rgb("#B9C9A8"))


def vine_spray(piece, rng):
    """Heart leaves that hang over one another, for the body of the trumpet vine."""
    tones = [rgb("#23806A"), rgb("#3A9266"), rgb("#1E6E62"), rgb("#2E8A68")]
    places = list(lush.spots(26, 0.36))
    for k, (x, y, a, r) in enumerate(sorted(places, key=lambda q: -q[1] + rng.uniform(-0.14, 0.14))):
        front = k / len(places)
        colour = lerp(tones[rng.integers(0, 4)], (18, 50, 60), 0.42 * (1 - front))
        size = rng.uniform(0.24, 0.33)
        angle = -math.pi / 2 + (x - 0.5) * 1.6 + rng.uniform(-0.5, 0.5)
        root = (x - math.cos(angle) * size * 0.45, y - math.sin(angle) * size * 0.45)
        lush.leaf(piece, lush.HEART, root, angle, size, colour, curl=rng.uniform(-0.12, 0.12), width=1.6, steps=12, veins=4)


def layout():
    """Shelf packing of the pieces into the 2048 atlas: name -> (rectangle, painter)."""
    leaf = paint.petal
    pieces = [
        ("sail_a", 544, 544, lambda p, r: sail(p, r, rgb("#1F6F72"), rgb("#16505E"), rgb("#3C9282"), rgb("#D9653C"), 11)),
        ("sail_b", 448, 448, lambda p, r: sail(p, r, rgb("#285F7E"), rgb("#55549A"), rgb("#2F8280"), rgb("#E4703E"), 9)),
        ("sail_back", 448, 448, lambda p, r: sail(p, r, rgb("#A9C2AE"), rgb("#8CAA9E"), rgb("#D2DDC4"), rgb("#D8623A"), 17)),
        ("sail_warm", 320, 320, lambda p, r: sail(p, r, rgb("#E26B42"), rgb("#B94A40"), rgb("#F49A5A"), rgb("#F0884A"), 9)),
        ("wood", 320, 768, lambda p, r: bark(p, r, rgb("#B5A68A"), rgb("#D9CBA4"), rgb("#857A74"), 120)),
        ("plume", 256, 768, plume),
        ("grass", 96, 768, lambda p, r: long_blade(p, r, rgb("#2F8674"))),
        ("ribbon", 128, 768, lambda p, r: long_blade(p, r, rgb("#1F7460"), 4)),
        ("ribbon_b", 128, 768, lambda p, r: long_blade(p, r, rgb("#4C7A3E"), 3)),
        ("teal_leaf", 192, 512, lush.same_mean(
            lambda p, r: fine_teal_leaf(p, r, rgb("#1F6466")), lambda p, r: teal_leaf(p, r, rgb("#1F6466")))),
        ("teal_leaf_b", 192, 512, lush.same_mean(
            lambda p, r: fine_teal_leaf(p, r, rgb("#2C7A66")), lambda p, r: teal_leaf(p, r, rgb("#2C7A66")))),
        ("silver_petal", 320, 384, lush.same_mean(fine_silver_petal, silver_petal)),
        ("holly", 320, 448, lambda p, r: spiny_leaf(p, r, rgb("#6F9478"), rgb("#D6DEC0"), 4)),
        ("bract", 160, 448, lambda p, r: spiny_leaf(p, r, rgb("#3D6590"), rgb("#B4CCDC"), 3)),
        ("trumpet", 320, 320, trumpet_face),
        ("corolla", 192, 384, lambda p, r: gradient(p, [(0, rgb("#C99A34")), (0.3, rgb("#EE8430")), (1, rgb("#DA4030"))], r, streak=60)),
        ("heart", 256, 256, lush.same_mean(
            lambda p, r: fine_heart_leaf(p, r, rgb("#23806A")), lambda p, r: heart_leaf(p, r, rgb("#23806A")))),
        ("heart_b", 256, 256, lush.same_mean(
            lambda p, r: fine_heart_leaf(p, r, rgb("#3A9266")), lambda p, r: heart_leaf(p, r, rgb("#3A9266")))),
        ("thistle", 320, 256, thistle_head),
        ("pink", 192, 192, lambda p, r: sea_pink(p, r, rgb("#EE93AC"), rgb("#C8507C"))),
        ("pink_pale", 192, 192, lambda p, r: sea_pink(p, r, rgb("#F8EDE4"), rgb("#DC90A0"))),
        ("cushion", 320, 320, fleshy_sprig),
        ("plump", 192, 256, lambda p, r: gradient(p, [(0, rgb("#2F6A5C")), (0.55, rgb("#4C9474")), (0.9, rgb("#8CB878")), (1, rgb("#C9A060"))], r, shine=True)),
        ("star", 96, 192, star_petal),
        ("orange", 64, 64, lambda p, r: gradient(p, [(0, rgb("#E9701C")), (1, rgb("#F0A020"))], r)),
        ("glass", 128, 512, lambda p, r: gradient(p, [(0, rgb("#2E6456")), (0.34, rgb("#3F8A66")), (0.55, rgb("#A8663C")), (0.7, rgb("#D6362E")), (1, rgb("#F0553C"))], r, speck=30)),
        ("glass_b", 128, 512, lambda p, r: gradient(p, [(0, rgb("#2A5A54")), (0.55, rgb("#4C8C62")), (0.78, rgb("#B4503A")), (1, rgb("#E0442E"))], r, speck=30)),
        ("frond", 160, 448, wrack_frond),
        ("bladder", 192, 192, lambda p, r: gradient(p, [(0, rgb("#4A4820")), (0.6, rgb("#878234")), (1, rgb("#B9AC54"))], r, speck=14, shine=False)),
        ("vine", 64, 384, lambda p, r: paint.stem(p, rgb("#3E7A4C"), r)),
        ("stem_green", 64, 384, lambda p, r: paint.stem(p, rgb("#6E9460"), r)),
        ("stem_blue", 64, 384, lambda p, r: paint.stem(p, rgb("#41608A"), r)),
        ("stem_dark", 96, 384, lambda p, r: bark(p, r, rgb("#354A58"), rgb("#6C8286"), rgb("#1E2A3A"), 60)),
        ("straw", 64, 384, lambda p, r: paint.stem(p, rgb("#9AA47A"), r, notches=5)),
        ("white", 128, 128, lambda p, r: leaf(p, rgb("#F2F3E8"), rgb("#B9C4A8"))),
    ]
    out, x, y, shelf = {}, 0, 0, 0
    for name, w, h, painter in sorted(pieces, key=lambda s: -s[2]):
        if x + w > 2048:
            x, y, shelf = 0, y + shelf, 0
        assert y + h <= 2048, f"atlas full at {name}"
        out[name] = ((x, y, w, h), painter)
        x, shelf = x + w, max(shelf, h)
    # In the free corner of the atlas, after the packed pieces: none of them moves.
    out["vine_spray"] = ((1512, 1544, 504, 496), vine_spray)
    return out


# --- shapes --------------------------------------------------------------------------------

def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def smooth(points, steps):
    """Catmull-Rom through `points`, resampled to `steps` segments."""
    p = [np.asarray(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for s in np.linspace(0, len(p) - 3, steps + 1):
        i = min(int(s), len(p) - 4)
        t = s - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def lathe(plant, piece, path, radii, sides, tone, share=0.5, openness=None, twist=0.0, flute=0.0, v_range=(0, 1),
          phase=0.0):
    """A round body along `path`, the piece laid once from its first to its last ring."""
    points, normals, uvs = [], [], []
    total = len(path) - 1
    a = None
    for i, p in enumerate(path):
        along = unit(path[min(i + 1, total)] - path[max(i - 1, 0)])
        a = side_axes(along)[0] if a is None else unit(a - along * np.dot(a, along))
        b = np.cross(along, a)
        row, nrow, urow = [], [], []
        for j in range(sides + 1):
            ang = math.tau * j / sides + twist * i / total + phase
            out = a * math.cos(ang) + b * math.sin(ang)
            r = radii[i] * (1 + flute * math.cos(3 * math.tau * j / sides) + flute * 0.5 * math.cos(5 * math.tau * j / sides + 1))
            row.append(p + out * r)
            nrow.append(out)
            urow.append((j / sides, v_range[0] + (v_range[1] - v_range[0]) * i / total))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def limb(plant, piece, points, radii, steps, sides, tone=0.5, share=0.15, twist=0.0, flute=0.0, tile=None,
         openness=0.9):
    """A trunk or branch through `points`; long ones repeat the piece in lengths of `tile` metres."""
    path = smooth(points, steps)
    r = np.interp(np.linspace(0, 1, steps + 1), np.linspace(0, 1, len(radii)), radii)
    length = sum(np.linalg.norm(path[i + 1] - path[i]) for i in range(steps))
    chunks = max(1, round(length / tile)) if tile else 1
    cuts = [round(steps * k / chunks) for k in range(chunks + 1)]
    for k, (i, j) in enumerate(zip(cuts, cuts[1:])):
        if j <= i:
            continue
        flip = (0, 1) if k % 2 == 0 else (1, 0)
        lathe(plant, piece, path[i:j + 1], r[i:j + 1], sides, tone, share, openness, twist * (j - i) / steps, flute,
              flip, phase=twist * i / steps)


def body(plant, piece, base, axis, length, radius, sides, rows, tone, share=0.3, shape="plump", openness=None,
         v_range=(0, 1)):
    """A closed plump part (succulent leaf, finger, bladder, flower head) from `base` along `axis`."""
    profiles = {
        "plump": ([0.0, 0.25, 0.62, 0.90, 1.0], [0.28, 0.70, 1.0, 0.72, 0.03]),
        "finger": ([0.0, 0.30, 0.62, 0.90, 1.0], [0.70, 1.0, 0.92, 0.70, 0.04]),
        "ball": ([0.0, 0.18, 0.55, 0.85, 1.0], [0.25, 0.86, 1.0, 0.70, 0.03]),
    }
    ts, rs = profiles[shape]
    if rows == 1:
        t = np.array([0.0, 0.6, 1.0])
    elif rows == 2:
        t = np.array([0.0, 0.35, 0.82, 1.0])
    else:
        t = np.linspace(0, 1, rows + 1)
    path = [base + axis * length * k for k in t]
    lathe(plant, piece, path, [radius * v for v in np.interp(t, ts, rs)], sides, tone, share, openness,
          v_range=v_range)


def card(plant, piece, centre, facing, size, tone, turn=0.0, share=0.4, openness=0.95):
    a, b = side_axes(facing)
    u = a * math.cos(turn) + b * math.sin(turn)
    v = np.cross(facing, u)
    rows = [[centre + u * size * (x - 0.5) + v * size * (y - 0.5) for x in (0, 1)] for y in (0, 1)]
    plant.grid(piece, rows, [[facing, facing]] * 2, [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], tone, share, openness)


def bend(start, along, droop, length, steps):
    """A shoot from `start` along `along` that sags by `droop` of its length."""
    along = unit(along)
    return [start + along * length * t - UP * length * droop * t * t for t in np.linspace(0, 1, steps + 1)]


# --- sail-leaf tree ------------------------------------------------------------------------

def plate_point(x, y, depth=0.0):
    """A point read on the crop of the tree (1372 px of the plate make 9.3 m)."""
    return np.array([(x - 400) / 147.0, depth, (1400 - y) / 147.0])


def sail_mesh(plant, piece, hub, tip, side, tone, cup, cuts, share=0.5):
    """A triangular leaf with corners `hub`, `tip`, `side`, mapped on the painted sail."""
    normal = unit(np.cross(tip - hub, side - hub))
    if normal[1] > 0:
        normal = -normal
    matrix = np.linalg.inv(np.array([[SAIL_B[0] - SAIL_A[0], SAIL_C[0] - SAIL_A[0]],
                                     [SAIL_B[1] - SAIL_A[1], SAIL_C[1] - SAIL_A[1]]]))

    def place(uv):
        s, t = matrix @ (np.array(uv) - SAIL_A)
        lift = cup * np.linalg.norm(tip - hub) * 4 * max(0.0, s + t) * max(0.0, 1.2 - s - t) * 0.6
        return hub + (tip - hub) * s + (side - hub) * t + normal * lift

    rows_n, cols_n = cuts
    points, normals, uvs = [], [], []
    for i in range(rows_n + 1):
        r = i / rows_n
        row, urow = [], []
        for j in range(cols_n + 1):
            # From the hub to the far edge, then fanned between the two side edges.
            c = j / cols_n
            far = np.array(bez(SAIL_B, SAIL_BC, SAIL_C, c))
            near = (1 - c) * np.array(bez(SAIL_A, SAIL_AB, SAIL_B, r)) + c * np.array(bez(SAIL_A, SAIL_CA[:], SAIL_C, r))
            straight = (1 - c) * (np.array(SAIL_A) + (np.array(SAIL_B) - SAIL_A) * r) \
                + c * (np.array(SAIL_A) + (np.array(SAIL_C) - SAIL_A) * r)
            fan = np.array(SAIL_A) + (far - SAIL_A) * r
            uv = fan + (near - straight) * (abs(2 * c - 1) ** 2)
            uv = np.clip(uv, 0.0, 1.0)
            row.append(place(uv))
            urow.append((float(uv[0]), float(uv[1])))
        points.append(row)
        uvs.append(urow)
    normals = [[unit(normal * 0.75 + UP * 0.45)] * (cols_n + 1)] * (rows_n + 1)
    plant.grid(piece, points, normals, uvs, tone, share, openness=0.65 + 0.35 * tone)


def sailtree(plant, _):
    rng = np.random.default_rng(216)
    level = plant.level
    sides = (22, 14, 7)[level]
    P = plate_point
    trunk = [P(410, 1420), P(395, 1300), P(455, 1205, -0.05), P(575, 1115, -0.2), P(645, 1030, -0.15), P(625, 940),
             P(530, 835, 0.2), P(440, 725, 0.25), P(395, 620, 0.1), P(405, 515), P(425, 440, -0.05), P(400, 375)]
    radii = [0.82, 0.58, 0.47, 0.45, 0.45, 0.40, 0.31, 0.27, 0.22, 0.18, 0.14, 0.10]
    wood = dict(tile=2.2, twist=2.6, flute=0.11)
    limb(plant, "wood", trunk, radii, (48, 26, 10)[level], sides, **wood)
    # Roots that grip the ground, and two strands that wind round the foot of the trunk.
    for k, (angle, far) in enumerate([(3.3, 1.7), (-1.9, 1.25), (-0.35, 1.6), (0.9, 1.2), (2.2, 1.1)]):
        way = around(angle)
        limb(plant, "wood", [P(400, 1260) + way * 0.15, way * 0.6 + UP * 0.38, way * far * 0.75 + UP * 0.1,
                             way * far - UP * 0.18], [0.30, 0.24, 0.13, 0.04], (14, 7, 2)[level], (10, 7, 4)[level],
             flute=0.1)
    if level < 2:
        for turn, lift in ((0.4, 0.0), (3.5, 0.5)):
            path = []
            for i, q in enumerate(smooth(trunk[1:8], 8)):
                path.append(q + around(turn + i * 0.62) * np.interp(i / 8, [0, 1], [0.42, 0.20]))
            limb(plant, "wood", path, [0.19, 0.17, 0.15, 0.10, 0.04], (32, 16)[level], (8, 5)[level], tile=2.0, twist=2.0)
    branches = [
        ([P(425, 725, 0.2), P(350, 735, 0.05), P(300, 690), P(275, 640)], [0.20, 0.14, 0.11, 0.07]),
        ([P(560, 865, 0.1), P(595, 820, -0.05), P(625, 765, -0.15), P(665, 715, -0.1)], [0.27, 0.20, 0.15, 0.08]),
        ([P(400, 610, 0.1), P(465, 565, 0.45), P(480, 505, 0.7), P(520, 455, 0.9)], [0.14, 0.10, 0.08, 0.05]),
        ([P(405, 470), P(355, 435, -0.2), P(345, 395, -0.35), P(330, 355, -0.4)], [0.10, 0.08, 0.06, 0.04]),
        ([P(260, 660), P(235, 625, -0.2), P(190, 605, -0.3)], [0.08, 0.05, 0.03]),
        ([P(655, 735, -0.1), P(720, 720, -0.3), P(760, 665, -0.35)], [0.09, 0.06, 0.03]),
    ]
    for points, r in branches:
        limb(plant, "wood", points, r, (14, 8, 3)[level], (10, 7, 4)[level], tile=1.6, twist=1.5, flute=0.08)

    # The sails of the plate: hub, then tips read on the crop with their depth and width.
    hubs = [
        (P(400, 375), [(440, 30, -0.3, 1.0), (378, 58, 0.5, 0.85), (200, 140, 0.2, 1.05), (575, 135, -0.8, 1.15),
                       (665, 200, 0.6, 0.9), (745, 312, -0.2, 0.8), (142, 310, -0.4, 0.85), (300, 100, 1.2, 0.8),
                       (235, 300, -1.0, 0.8), (600, 420, -1.1, 0.75)]),
        (P(275, 640), [(135, 366, 0.1, 0.9), (266, 384, -0.5, 1.0), (50, 452, -0.2, 0.9), (34, 645, -0.1, 0.8),
                       (362, 505, 0.4, 0.8), (148, 822, -0.5, 0.75), (288, 808, -0.2, 0.55), (100, 560, -0.9, 0.9),
                       (215, 440, 1.0, 0.8)]),
        (P(668, 712, -0.1), [(742, 355, 0.2, 1.0), (632, 425, -0.6, 1.1), (900, 480, 0.1, 0.9), (948, 705, -0.2, 0.75),
                             (926, 562, 0.5, 0.8), (810, 450, 0.9, 0.8), (515, 525, -0.3, 0.8), (738, 858, -0.2, 0.5),
                             (835, 680, -1.1, 0.85), (560, 690, -0.9, 0.55)]),
        (P(525, 455, 0.9), [(600, 250, 1.5, 0.8), (690, 340, 1.7, 0.7), (470, 210, 1.6, 0.8), (640, 470, 1.9, 0.6)]),
    ]
    cuts = ((5, 7), (4, 5), (2, 2))[level]
    count = 0

    def add(hub, tip, width, front):
        nonlocal count
        count += 1
        if level == 2 and count % 5 == 3:
            return
        along = tip - hub
        outward = unit(np.cross(UP, along) if abs(unit(along)[2]) < 0.98 else np.array([1.0, 0, 0]))
        side_dir = unit(np.cross(along, np.array([0.0, -1.0, 0.0]) + around(rng.uniform(0, 6.3)) * 0.55))
        # The broad corner hangs below the blade, as on the plate.
        if side_dir[2] > 0 or (abs(side_dir[2]) < 0.15 and np.dot(side_dir, outward) < 0):
            side_dir = -side_dir
        length = np.linalg.norm(along)
        root = hub + unit(along) * length * rng.uniform(0.10, 0.34)
        side = root + (tip - root) * 0.18 + side_dir * length * 0.43 * width * (1.0, 1.05, 1.18)[level]
        pick = rng.random()
        face = "sail_a" if pick < 0.55 else "sail_b" if pick < 0.83 else "sail_warm" if pick < 0.90 else "sail_back"
        if front == "warm":
            face = "sail_warm" if pick < 0.45 else "sail_b"
        tone = rng.random()
        cup = rng.uniform(-0.05, 0.08)
        normal = unit(np.cross(along, side_dir))
        if normal[1] > 0:
            normal = -normal
        sail_mesh(plant, face, root, tip, side, tone, cup, cuts)
        # A pale back a hair behind: the two faces of the leaf differ, as on the detail of the plate.
        if level < 2 and count % 2 == 0 and face != "sail_back":
            gap = -normal * 0.025
            sail_mesh(plant, "sail_back", root + gap, tip + gap, side + gap, tone, cup, ((4, 5), (3, 3))[level])
        if level == 0:
            lathe(plant, "wood", [hub, root + (tip - root) * 0.12], [0.05, 0.012], 4, 0.4, 0.4, 0.8)

    for h, (hub, tips) in enumerate(hubs):
        for x, y, depth, width in tips:
            add(hub, plate_point(x, y, hub[1] + depth), width, "front")
        # The back and flanks of each tuft, so that the crown is full from every side.
        for k in range((14, 12, 13, 7)[h]):
            angle = math.pi * (0.08 + 0.84 * (k + 0.5) / (14, 12, 13, 7)[h]) + rng.uniform(-0.25, 0.25)
            reach = rng.uniform(1.2, 2.1)
            high = (1.35, 0.55, -0.15)[k % 3] + rng.uniform(-0.25, 0.35)
            add(hub, hub + around(angle) * reach + UP * high * reach * 0.8, rng.uniform(0.75, 1.0),
                "warm" if k % 4 == 1 else "back")
    # Fallen sails standing in the ground.
    for i, (x, depth, size, lean) in enumerate([(-1.7, -0.7, 0.95, 0.5), (1.15, -0.65, 0.85, -0.3), (0.95, 0.5, 1.1, 0.2),
                                                (0.2, -1.2, 0.5, 0.9), (1.75, -0.2, 0.55, -0.7), (-0.6, 1.3, 0.7, 0.4)]):
        if level == 2 and i > 2:
            break
        foot = np.array([x, depth, 0.0])
        tip = foot + np.array([lean * size * 0.5, -0.1, size * 0.85])
        sail_mesh(plant, "sail_a" if i % 2 else "sail_b", foot - UP * 0.05 + np.array([0.3 * size, 0, 0]), tip,
                  foot - np.array([0.55 * size, 0.1, 0.02]), rng.random(), 0.03, ((4, 5), (2, 3), (1, 1))[level], 0.0)


# Outlines the rebuilt plants keep (Blender axes, metres): low and high corner.
SILVER_BOX = ((-1.114, -1.172, -0.09), (1.12, 1.169, 1.981))
VINE_BOX = ((-1.581, -0.885, -0.05), (1.555, 0.248, 3.101))
# The few leaves of the last level stand steeper: seen from the side they fill what many flat ones fill.
SILVER_FAR = 0.75
VINE_FAR = 38
# Hanging strands: x at the lip, height of the tip, drift (as the stems above), half width.
VINE_STRANDS = [(-0.15, 0.02, 0.16, 0.24), (0.22, 0.10, -0.12, 0.20), (-0.55, 1.05, -0.30, 0.22), (0.65, 1.25, 0.25, 0.22),
                (-1.15, 1.75, -0.15, 0.20), (0.05, 0.35, 0.05, 0.22), (-0.72, 0.92, 0.0, 0.18), (0.76, 1.18, 0.0, 0.18),
                (1.14, 1.88, 0.08, 0.20), (0.44, 0.66, 0.10, 0.17), (-0.38, 1.45, 0.0, 0.20)]


# --- silver bloom --------------------------------------------------------------------------

def silver_flower(plant, at, facing, size, tone, turn):
    level = plant.level
    a, b = side_axes(facing)
    for k in range(5):
        ang = turn + math.tau * k / 5
        out = a * math.cos(ang) + b * math.sin(ang)
        steps = (3, 1, 1)[level]
        path = [at + out * size * (0.04 + 0.48 * t) + facing * size * (0.34 * t - 0.16 * t * t)
                for t in np.linspace(0, 1, steps + 1)]
        wide = [size * w for w in np.interp(np.linspace(0, 1, steps + 1), [0, 0.6, 1], [0.14, 0.60, 0.30 if steps > 1 else 0.55])]
        plant.strip("silver_petal", path, wide, np.cross(facing, out), tone, share=0.7,
                    fold=-0.025 * size if level == 0 else 0.0, normal=unit(facing + out * -0.2), openness=1.0)
    if level == 0:
        for k in range(5):
            ang = turn + k * 1.26 + 0.4
            tip = at + facing * size * (0.30 + 0.03 * (k % 3)) + (a * math.cos(ang) + b * math.sin(ang)) * size * 0.11
            plant.stalk("white", [at, tip], [0.006, 0.004], 3, 0.6, share=0.7)
            card(plant, "orange" if k % 2 else "white", tip, unit(facing - UP * 0.2), 0.028, 0.7, share=0.7)


SILVER_FLOWERS = [(-0.30, -0.72, 0.92, 0.55), (0.52, -0.55, 1.18, 0.52), (-0.92, -0.15, 1.28, 0.40),
                  (-0.12, -0.20, 1.80, 0.42), (0.55, 0.35, 1.45, 0.40), (-0.45, 0.62, 1.35, 0.45),
                  (0.95, -0.02, 0.95, 0.36), (0.12, 0.85, 1.05, 0.42)]


def in_flower(root, along, length):
    """Does a leaf enter the bowl of an open flower, or the air in front of it?"""
    for x, y, z, size in SILVER_FLOWERS:
        facing = unit(np.array([x * 0.7, y - 0.1, 0.5]))
        for t in (0.15, 0.4, 0.6, 0.8, 1.0):
            away = root + along * length * t - UP * length * 0.12 * t * t - np.array([x, y, z])
            deep = float(np.dot(away, facing))
            wide = float(np.linalg.norm(away - facing * deep))
            if -0.10 * size + 0.36 * wide - 0.05 < deep < 1.1 * size and wide < 0.60 * size + 0.05:
                return True
    return False


def ruff(plant, rng, at, axis, count, long, k):
    """A whorl of leaves round `axis`: they rise, spread and bow, each its own size."""
    level = plant.level
    a, b = side_axes(axis)
    turn = rng.uniform(0, 6.3)
    for j in range(count):
        ang = turn + math.tau * j / count + rng.uniform(-0.25, 0.25)
        out = a * math.cos(ang) + b * math.sin(ang)
        length = long * rng.uniform(0.72, 1.12) * (1.0, 1.15, 1.45)[level]
        along = unit(out + axis * rng.uniform(0.25, 0.8) + UP * (0.0, 0.0, SILVER_FAR)[level])
        tone = rng.random()
        if in_flower(at, along, length):
            # It would pierce a flower: it folds back under it.
            along = unit(out - axis * 0.35)
            if in_flower(at, along, length):
                continue
        lush.blade3d(plant, "teal_leaf" if (j + k) % 3 else "teal_leaf_b", at, along, unit(axis + UP * 0.4), length,
                     length * 0.38 * (1.0, 1.6, 3.2)[level], tone, 0.7, None, steps=(2, 2, 1)[level],
                     sag=0.20 if level < 2 else 0.0)


def silverbloom(plant, _):
    rng = np.random.default_rng(32)
    fuller = np.random.default_rng(1032)
    level = plant.level
    tips = []
    for i in range(8):
        angle = i * 2.39996
        way = around(angle)
        far = 0.30 + 0.60 * ((i % 4) / 3.0)
        top = way * far + UP * (1.45 - 0.55 * far + rng.uniform(-0.1, 0.2))
        mid = way * far * 0.55 + UP * top[2] * 0.52 + around(angle + 1.6) * rng.uniform(-0.15, 0.15)
        limb(plant, "stem_dark", [way * 0.04 - UP * 0.05, mid, top], [0.062, 0.035, 0.014], (4, 3, 2)[level],
             (5, 4, 3)[level], share=0.3)
        side = mid + (around(angle + rng.choice([-1.1, 1.1])) * 0.35 + UP * 0.38)
        if level < 2:
            limb(plant, "stem_dark", [mid, (mid + side) / 2 + way * 0.08, side], [0.028, 0.012], (2, 2)[level], 3, share=0.4)
        tips += [(top, way), (side, way), (mid + (top - mid) * 0.55, way)]
    tips.append((UP * 1.55, np.array([0, -1.0, 0])))
    # Whorls of dark lanceolate leaves under every tip.
    for k, (tip, way) in enumerate(tips):
        n = (6, 3, 1)[level]
        turn, tones = rng.uniform(0, 6.3), rng.random(8)
        lengths = rng.uniform(0.34, 0.52, 8)
        for j in range(n):
            out = around(turn + math.tau * j / n)
            along = unit(out + UP * ((0.55 - 0.3 * (j % 2)) if level < 2 else 0.55 + SILVER_FAR) + way * 0.25)
            length = lengths[j] * (1.0, 1.15, 1.5)[level]
            if in_flower(tip - UP * 0.04, along, length):
                continue
            path = bend(tip - UP * 0.04, along, 0.22, length, (2, 2, 1)[level])
            wide = np.interp(np.linspace(0, 1, len(path)), [0, 0.5, 1], [0.155, 0.195, 0.155]) * (1.0, 1.55, 3.9)[level]
            plant.strip("teal_leaf" if (j + k) % 3 else "teal_leaf_b", path, wide, np.cross(UP, along), tones[j],
                        share=0.7, normal=unit(UP + out * 0.5))
    # Open flowers: placed as on the plate, broad face to the outside.
    for k, (x, y, z, size) in enumerate(SILVER_FLOWERS):
        at = np.array([x, y, z])
        facing = unit(np.array([x * 0.7, y - 0.1, 0.5]))
        silver_flower(plant, at, facing, size * (1.0, 1.10, 1.36)[level], rng.random(), k * 0.9)
        # A twig carries every flower from the nearest branch, with a ruff of leaves behind it.
        near = min((t for t, _ in tips), key=lambda t: np.linalg.norm(t - at) + 2.0 * max(0.0, t[2] - at[2]))
        if level < 2:
            limb(plant, "stem_dark", [near, (near + at) / 2 - facing * 0.10 - UP * 0.03, at - facing * 0.01], [0.014, 0.010],
                 (2, 1)[level], 3, share=0.6)
        ruff(plant, fuller, at - facing * size * 0.22, unit(facing * 0.2 + UP * 0.3), (5, 3, 1)[level], 0.33, k)
    # Low and inner whorls close the crown between the bare feet and the flowers.
    for k in range((12, 9, 5)[level]):
        angle = k * 2.39996 + 0.5
        far = 0.40 + 0.42 * ((k * 0.618034) % 1.0)
        at = around(angle) * far + UP * (0.62 + 0.50 * ((k * 0.381966 + 0.2) % 1.0) - 0.12 * far)
        root = around(angle) * far * 0.42 + UP * at[2] * 0.62
        if level == 0:
            limb(plant, "stem_dark", [root, (root + at) / 2 + UP * 0.03, at], [0.014, 0.008], 2, 3, share=0.4)
        ruff(plant, fuller, at, unit(around(angle) * 0.6 + UP * 0.6), (5, 3, 1)[level], 0.40, k + 20)
    for i in range(18):
        angle = i * 2.39996 + 0.7
        far = 0.2 + 0.85 * math.sqrt((i + 0.5) / 18)
        at = around(angle) * far + UP * (1.78 - 0.55 * far + rng.uniform(-0.2, 0.12))
        axis = unit(UP + around(angle) * far * 0.6)
        tone = rng.random()
        if i >= (16, 7, 4)[level]:
            continue
        body(plant, "silver_petal", at, axis, 0.18, 0.052, (5, 4, 3)[level], 1, tone, 0.7,
             openness=1.0, v_range=(0.25, 0.95))
        if level == 0:
            lathe(plant, "stem_green", [at - axis * 0.11, at + axis * 0.04], [0.009, 0.032], 4, tone, 0.7)
            ruff(plant, fuller, at - axis * 0.10, axis, 2, 0.24, i)
    lush.blade3d(plant, "teal_leaf", np.array([0.16, 0.80, 0.86]), np.array([0.1, 1.0, 0.12]), UP, 0.375, 0.15, 0.4, 0.7, None,
                 steps=(2, 2, 1)[level])
    # The bud on top of the crown, at every level: it gives the plant its height.
    body(plant, "silver_petal", np.array([0.10, 0.26, 1.78]), unit(np.array([0.1, 0.15, 1.0])), 0.205, 0.055, (5, 4, 3)[level], 1, 0.6,
         0.7, openness=1.0, v_range=(0.25, 0.95))
    lathe(plant, "stem_green", [np.array([0.06, 0.20, 1.42]), np.array([0.10, 0.26, 1.80])], [0.009, 0.030], (4, 3, 3)[level], 0.6, 0.7)
    lush.clamp(plant.leaves, *SILVER_BOX)


# --- trumpet vine --------------------------------------------------------------------------

def trumpet(plant, root, axis, size, tone, turn):
    level = plant.level
    sides = (8, 5, 4)[level]
    mouth = root + axis * size * 0.95
    if level < 2:
        rows = [0.0, 0.6, 1.0] if level == 0 else [0.0, 1.0]
        path = [root + (mouth - root) * t for t in rows]
        radii = np.interp(rows, [0, 0.42, 0.78, 1.0], [0.07, 0.14, 0.22, 0.36]) * size
        lathe(plant, "corolla", path, radii, sides, tone, 0.6, 0.95)
    a, b = side_axes(axis)
    a, b = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    heart = root + axis * size * 0.66
    ring = (8, 6, 5)[level]
    points, normals, uvs = [], [], []
    for r, deep in ((0.0, 0.0), (0.45, 0.82), (1.0, 1.0)):
        row, nrow, urow = [], [], []
        for j in range(ring + 1):
            ang = math.tau * j / ring
            flat = a * math.cos(ang) + b * math.sin(ang)
            row.append(heart + (mouth - heart) * deep + flat * r * size * 0.56 * (1.0, 1.0, 1.15)[level])
            nrow.append(unit(axis * 0.8 + UP * 0.4 - flat * 0.3 * r))
            urow.append((0.5 + 0.49 * r * math.cos(ang), 0.5 + 0.49 * r * math.sin(ang)))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid("trumpet", points, normals, uvs, tone, 0.6, openness=1.0)


def trumpetvine(plant, _):
    """Grows over a ledge 2.4 m high whose face is the plane y = 0; it spills towards -y."""
    rng = np.random.default_rng(33)
    level = plant.level

    def surface(x, z):
        return np.array([x, -0.10 - 0.30 * math.exp(-((z - 2.35) / 0.55) ** 2) - 0.10 * math.cos(x * 2.3), z])

    # Stems: along the lip, and cascades down the face to the ground.
    lip = [np.array([x, 0.05 - 0.1 * math.cos(x * 4), 2.38 + 0.05 * math.sin(x * 7)]) for x in np.linspace(-1.55, 1.55, 9)]
    limb(plant, "vine", lip, [0.015, 0.03, 0.015], (10, 6, 3)[level], 3, share=0.1)
    cascades = [(-0.15, 0.02, 0.16), (0.22, 0.10, -0.12), (-0.55, 1.05, -0.3), (0.65, 1.25, 0.25), (-1.15, 1.75, -0.15),
                (0.05, 0.35, 0.05)]
    for x, bottom, drift in cascades:
        points = [surface(x * 0.7, 2.4)] + [surface(x + drift * math.sin(t * 5), 2.4 - (2.4 - bottom) * t)
                                           for t in (0.3, 0.6, 0.85, 1.0)]
        limb(plant, "vine", points, [0.028, 0.022, 0.008], (6, 2, 1)[level], 3, share=0.4)

    # The body: the crown lies on the lip from end to end; from it strands of different length hang
    # along the stems, two of them down to the ground.
    def cover(p):
        x, z = p
        edge = 0.07 * math.sin(x * 5.3) + 0.05 * math.sin(x * 11 + 1)
        crown = math.exp(-(((z - 2.50 - edge) / (0.40 - 0.10 * abs(x))) ** 2)) * (1.0 if abs(x) < 1.42 else 0.0)
        thick = crown
        for x0, bottom, drift, wide in VINE_STRANDS:
            t = (2.40 - z) / (2.40 - bottom)
            if 0 <= t <= 1.04:
                # Broad where it leaves the lip, thin at the tip, never the same width twice.
                w = wide * (1.25 - 0.75 * t) * (1 + 0.22 * math.sin(z * 9 + x0 * 7))
                thick = max(thick, math.exp(-(((x - x0 - drift * math.sin(t * 5)) / w) ** 2)))
        return thick

    def anywhere(r):
        return r.uniform(-1.46, 1.46), r.uniform(0.08, 2.92)

    def relief(p, r, deep):
        """A point of the mass and the way it faces; the crown is a cushion that leans back."""
        x, z = p
        here = min(1.0, cover(p))
        at = surface(x, z) + np.array([0, -deep * (0.10 + 0.26 * here), 0])
        back = 0.0
        if z > 2.35:
            back = min(1.0, (z - 2.35) / 0.45)
            at[1] += back * r.uniform(0.05, 0.62)
        e = 0.05
        slope = np.array([cover((x + e, z)) - cover((x - e, z)), cover((x, z + e)) - cover((x, z - e))]) / (2 * e)
        normal = np.array([-0.16 * slope[0], -1.0 + 0.7 * back, -0.14 * slope[1] + 0.25 + 0.8 * back])
        return at, unit(normal), here

    fill = np.random.default_rng(1033)
    count, size = ((40, 0.46), (28, 0.50), (VINE_FAR, 0.635))[level]
    for p in lush.scatter(fill, count, anywhere, lambda q: max(0.0, cover(q) - 0.25) ** 0.5, 9 if level == 0 else 30):
        at, normal, here = relief(p, fill, 0.35)
        normal = unit(normal + fill.normal(0, 0.15, 3))
        down = unit(-UP + np.array([fill.uniform(-0.5, 0.5), 0, 0]))
        down = unit(down - normal * np.dot(down, normal))
        wide = size * fill.uniform(0.85, 1.15)
        side = np.cross(normal, -down)
        top = at + -down * wide * 0.5
        rows = [[top + down * wide * (1 - v) + side * wide * (u - 0.5) for u in (0, 1)] for v in (0, 1)]
        plant.grid("vine_spray", rows, [[normal] * 2] * 2, [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], fill.random(), 0.55,
                   (0.42 if level < 2 else 0.62) + 0.2 * here)
    # Heart leaves one by one, tips hanging out of the mass.
    count = (350, 135, 0)[level]
    for i, p in enumerate(lush.scatter(fill, count, anywhere, lambda q: max(0.0, cover(q) - 0.10) ** 0.7, 9 if level == 0 else 30)):
        at, normal, here = relief(p, fill, fill.uniform(0.55, 1.0))
        normal = unit(normal + UP * 0.25 + fill.normal(0, 0.26, 3))
        down = unit(np.array([fill.uniform(-0.8, 0.8), -0.25, -1.0]))
        wide = fill.uniform(0.145, 0.25) * (1.0, 1.32)[min(level, 1)] * (0.8 + 0.2 * here)
        lush.blade3d(plant, "heart" if i % 3 else "heart_b", at - down * wide * 0.4, down, normal, wide, wide, fill.random(),
                     0.6, 0.60 + 0.40 * here, steps=2 if level == 0 else 1, sag=0.18 if level == 0 else 0.0, flip=True)
    # Trumpets, where the plate has them: x, y, z, then where the mouth looks.
    flowers = [(-1.12, -0.30, 2.62, -0.8, -0.4, 0.5), (-0.68, -0.28, 2.92, -0.6, -0.3, 0.8), (-0.14, -0.20, 3.00, 0.0, -0.3, 1.0),
               (0.52, -0.24, 2.98, 0.4, -0.3, 0.9), (1.20, -0.35, 2.66, 0.6, -0.4, 0.7), (-0.20, -0.72, 2.62, -0.1, -1, 0.2),
               (0.40, -0.66, 2.66, 0.3, -1, 0.4), (0.16, -0.78, 2.38, 0.0, -1, 0.1), (1.05, -0.55, 2.10, 0.5, -1, 0.1),
               (-0.28, -0.74, 1.95, -0.1, -1, 0.05), (0.14, -0.80, 1.84, 0.1, -1, -0.1), (-0.62, -0.62, 1.70, -0.5, -1, 0.0),
               (0.70, -0.55, 1.36, 0.4, -1, 0.0), (-0.66, -0.52, 1.10, -0.8, -0.8, 0.0), (-0.22, -0.64, 0.90, -0.2, -1, 0.1)]
    for k, (x, y, z, dx, dy, dz) in enumerate(flowers):
        axis = unit(np.array([dx, dy, dz]))
        size = 0.27 * (1.0, 1.08, 1.3)[level]
        root = np.array([x, y, z]) - axis * size * 0.75
        if level == 2 and k in (1, 3, 5, 8, 10, 12):
            continue
        trumpet(plant, root, axis, size, rng.random(), k * 1.3)
        if level == 0:
            lathe(plant, "stem_green", [root - axis * 0.06, root + axis * 0.05], [0.01, 0.028], 3, 0.5, 0.6)
    # Buds and curling tendrils.
    for i in range((9, 4, 0)[level]):
        at = surface(rng.uniform(-1.4, 1.4) * (1 if i % 2 else 0.45), rng.uniform(2.3, 2.85) if i % 2 else rng.uniform(0.4, 2.2))
        at[1] -= 0.28
        axis = unit(np.array([at[0] * 0.5, -0.5, rng.uniform(0.2, 1.0)]))
        body(plant, "corolla", at, axis, 0.17, 0.035, 4, 1, rng.random(), 0.7)
    for i in range((6, 3, 0)[level]):
        side = -1 if i % 2 else 1
        start = surface(side * rng.uniform(0.3, 1.45), rng.uniform(2.3, 2.6) if i < 6 else rng.uniform(0.3, 1.6))
        start[1] -= 0.15
        way = np.array([side, 0.0, 0.0])
        path = [start]
        for k in range(1, (9, 6)[level] + 1):
            t = k / (9, 6)[level]
            curl = t * t * 7.5
            path.append(path[-1] + (way * math.cos(curl) + UP * math.sin(curl)) * 0.55 / (9, 6)[level] * (1 - 0.5 * t))
        plant.stalk("vine", path, np.linspace(0.011, 0.004, len(path)), 3, 0.7, share=0.8)
    lush.clamp(plant.leaves, *VINE_BOX)


# --- sea holly -----------------------------------------------------------------------------

def seaholly(plant, _):
    rng = np.random.default_rng(34)
    level = plant.level

    def spiny(piece, root, along, length, width, tone, droop, steps):
        path = bend(root, along, droop, length, steps)
        taper = np.interp(np.linspace(0, 1, steps + 1), [0, 0.45, 0.8, 1], [0.3, 1.0, 0.8, 0.35 if steps > 1 else 0.6])
        plant.strip(piece, path, taper * width, np.cross(UP, along), tone, share=0.5,
                    fold=width * 0.09 if level == 0 else 0.0, normal=UP)

    # Basal rosette of stiff, spiny, sage leaves.
    for i in range((19, 11, 4)[level]):
        angle = i * 2.39996
        way = around(angle)
        high = 0.55 - 0.4 * (i % 5) / 4
        spiny("holly", way * 0.05 + UP * (0.05 + 0.22 * (i % 3) / 2), way + UP * high,
              rng.uniform(0.34, 0.54) * (1.0, 1.05, 1.15)[level], rng.uniform(0.22, 0.30) * (1.0, 1.2, 1.5)[level],
              rng.random(), 0.28, (4, 2, 1)[level])
    heads = [(-0.42, -0.05, 0.92), (-0.14, 0.12, 1.02), (0.02, -0.08, 1.22), (0.20, -0.20, 0.82), (0.45, 0.05, 1.05),
             (-0.28, -0.22, 0.74), (0.12, 0.34, 0.90)]
    for k, (x, y, z) in enumerate(heads):
        top = np.array([x, y, z])
        foot = np.array([x * 0.12, y * 0.12, 0.0])
        knee = np.array([x * 0.42, y * 0.42, z * 0.55])
        limb(plant, "stem_blue", [foot, knee, top], [0.017, 0.012, 0.009], (5, 3, 2)[level], (5, 3, 3)[level], share=0.5)
        axis = unit(top - knee + UP * 0.4)
        size = 0.15 if k != 5 else 0.11
        body(plant, "thistle", top, axis, size, size * 0.42 * (1.0, 1.05, 1.2)[level], (10, 6, 4)[level], (3, 2, 1)[level],
             rng.random(), 0.7, "ball", openness=1.0)
        a, b = side_axes(axis)
        for ring, (n, rise, length) in enumerate([((9, 7, 4)[level], 0.05, 0.22), ((6, 0, 0)[level], 0.55, 0.15)]):
            for j in range(n):
                ang = math.tau * j / n + ring * 0.4 + k
                out = a * math.cos(ang) + b * math.sin(ang)
                spiny("bract", top + axis * 0.01 * ring, out + axis * rise, length * size / 0.15 * rng.uniform(0.85, 1.15),
                      0.070 * (1.0, 1.15, 1.6)[level], rng.random(), 0.12, (2, 1, 1)[level])
        # Smaller spiny leaves in pairs on the stem, and a side bud.
        for j in range((3, 2, 0)[level]):
            angle = k * 1.9 + j * math.pi + rng.uniform(-0.4, 0.4)
            spiny("bract" if j else "holly", knee + (top - knee) * (0.05 + 0.3 * j), around(angle) + UP * 0.45,
                  0.21 - 0.02 * j, 0.11 - 0.015 * j, rng.random(), 0.2, (2, 1)[level])
        if level == 0 and k % 2 == 0:
            bud = knee + np.array([0.14 * math.cos(k * 2.0), 0.14 * math.sin(k * 2.0), 0.22])
            plant.stalk("stem_blue", [knee, bud], [0.009, 0.007], 4, 0.5)
            body(plant, "thistle", bud, UP, 0.085, 0.036, 6, 2, rng.random(), 0.7, "ball")
            for j in range(6):
                spiny("bract", bud, around(j * 1.05) + UP * 0.3, 0.10, 0.035, rng.random(), 0.1, 1)


# --- sea-pink cushion ----------------------------------------------------------------------

def thrift(plant, _):
    rng = np.random.default_rng(35)
    level = plant.level
    wide, deep, high = 0.66, 0.56, 0.50

    def dome(i, n, low=0.04):
        z = 1 - (1 - low) * (i + 0.5) / n
        r = math.sqrt(max(0.0, 1 - z * z))
        ang = i * 2.39996
        d = np.array([r * math.cos(ang), r * math.sin(ang), z])
        lump = 1.0 + 0.09 * math.sin(ang * 3 + z * 7)
        return d * np.array([wide, deep, high]) * lump, unit(d / np.array([wide, deep, high]))

    # Under the flowers, a dense skin of small fleshy leaves.
    for layer, (n, shrink) in enumerate([((180, 130, 40)[level], 0.90), ((130, 70, 0)[level], 0.64)]):
        for i in range(n):
            at, out = dome(i, n)
            at = at * shrink
            along = unit(out + UP * 0.35 + rng.normal(0, 0.35, 3))
            size = rng.uniform(0.13, 0.19) * (1.0, 1.45, 2.3)[level]
            a, b = side_axes(out)
            turn = rng.uniform(0, 3.14)
            side = a * math.cos(turn) + b * math.sin(turn)
            path = [at - along * size * 0.35, at + along * size * 0.65]
            path[0][2] = max(0.0, path[0][2])
            plant.strip("cushion", path, [size, size], side, rng.random(), share=0.2, normal=unit(out + UP * 0.3),
                        openness=0.35 + 0.55 * min(1.0, at[2] / high + 0.3) - 0.2 * layer)
    n = (92, 70, 28)[level]
    for i in range(n):
        at, out = dome(i, n, 0.16)
        at = at * (0.99 + rng.uniform(-0.02, 0.06))
        facing = unit(out + np.array([0, 0, 0.35]) + rng.normal(0, 0.22, 3))
        size = rng.uniform(0.105, 0.14) * (1.0, 1.25, 1.75)[level]
        piece = "pink_pale" if rng.random() < 0.32 else "pink"
        if level == 0:
            plant.disc(piece, at, facing, rng.uniform(0, 6.3), size * 0.54, size * 0.12, 1, 9, rng.random(), share=0.3)
        else:
            card(plant, piece, at, facing, size, rng.random(), rng.uniform(0, 6.3), 0.3)


# --- gold-star stonecrop -------------------------------------------------------------------

def stonecrop(plant, _):
    rng = np.random.default_rng(36)
    level = plant.level
    # Rosettes of plump leaves: centre, radius, number of leaves. The high ones stand on short stems.
    rosettes = [(np.array([-0.24, -0.12, 0.20]), 0.30, 14), (np.array([0.06, 0.04, 0.46]), 0.24, 11),
                (np.array([0.36, -0.06, 0.24]), 0.21, 10), (np.array([-0.08, 0.30, 0.22]), 0.22, 9),
                (np.array([0.20, -0.30, 0.08]), 0.14, 6)]
    for k, (centre, radius, n) in enumerate(rosettes):
        axis = unit(UP + centre * np.array([1.1, 1.1, 0]) + np.array([0, -0.25, 0]))
        a, b = side_axes(axis)
        limb(plant, "stem_green", [np.array([centre[0] * 0.3, centre[1] * 0.3, 0.0]), centre], [0.03, 0.022],
             1 if level else 3, (5, 3, 3)[level], share=0.1)
        for i in range(n):
            t = i / n
            ang = i * 2.39996 + k
            out = a * math.cos(ang) + b * math.sin(ang)
            # Outer leaves lie open and sag, inner ones stand closed.
            tilt = 1.25 * t ** 1.1 - 0.05
            along = unit(out * (1 - 0.6 * tilt) + axis * (tilt + 0.05))
            length = radius * (1.0 - 0.45 * t) * rng.uniform(0.9, 1.1)
            tone = rng.random()
            if level == 1 and i % 3 == 2 or level == 2 and i % 3:
                continue
            body(plant, "plump", centre + out * 0.02 + axis * 0.04 * t, along, length * (1.0, 1.02, 1.12)[level],
                 length * 0.39 * (1.0, 1.1, 1.35)[level], (5, 4, 3)[level], (2, 1, 1)[level], tone, 0.15, openness=0.45 + 0.55 * t)
    # Flower stalks with yellow stars and buds.
    stalks = [((-0.05, 0.0), (-0.40, -0.05, 0.93)), ((0.08, 0.05), (0.18, 0.02, 1.08)), ((-0.20, -0.02), (-0.55, -0.12, 0.62))]
    for k, ((x, y), top) in enumerate(stalks):
        foot = np.array([x, y, 0.3])
        top = np.array(top)
        mid = (foot + top) / 2 + np.array([0.05 if k == 1 else -0.02, 0, 0.06])
        limb(plant, "stem_green", [foot, mid, top], [0.014, 0.009, 0.007], (4, 2, 1)[level], (4, 3, 3)[level], share=0.8)
        for j in range((3, 1, 0)[level]):
            at = smooth([foot, mid, top], 6)[j + 1]
            body(plant, "plump", at, unit(around(j * 2.2) + UP * 0.6), 0.07, 0.022, (4, 3)[level], 1, rng.random(), 0.7)
        for j in range(3 if k < 2 and level < 2 else 1):
            end = top + np.array([(j - 1) * 0.12 if k < 2 else 0, -0.03 * (j % 2), 0.05 - 0.05 * abs(j - 1)])
            plant.stalk("stem_green", [mid + (top - mid) * 0.75, end], [0.008, 0.006], 3, 0.5, share=0.85)
            facing = unit(np.array([(j - 1) * 0.4, -0.8, 0.55]))
            a, b = side_axes(facing)
            for m in range(5):
                out = a * math.cos(m * 1.2566 + j) + b * math.sin(m * 1.2566 + j)
                plant.petal("star", end, out, facing, 0.085 * (1.0, 1.1, 1.4)[level], 0.050 * (1.0, 1.2, 1.5)[level],
                            0.22, -0.05, 0.6, segments=1 if level else 2, share=0.85)
            if level == 0:
                body(plant, "orange", end, facing, 0.035, 0.017, 5, 1, 0.6, 0.85, "ball")
        for j in range((4, 2, 0)[level]):
            end = top + np.array([0.07 + 0.035 * j, 0.01 * j, 0.02 - 0.03 * j])
            if level == 0:
                plant.stalk("stem_green", [top, end], [0.005, 0.004], 3, 0.5, share=0.85)
            body(plant, "plump", end, unit(UP + around(j) * 0.3), 0.05, 0.022, (4, 3)[level], 1, 0.8, 0.85,
                 v_range=(0.65, 1.0))


# --- red glasswort -------------------------------------------------------------------------

def glasswort(plant, _):
    rng = np.random.default_rng(37)
    level = plant.level
    sides, rows = ((4, 4, 3)[level], (2, 1, 1)[level])
    clumps = [(np.array([-0.34, 0.02, 0.0]), 0.30, 0.42), (np.array([0.28, -0.02, 0.0]), 0.40, 0.58)]
    for k, (centre, radius, high) in enumerate(clumps):
        n = 21 if k == 0 else 30
        for i in range(n):
            ang = i * 2.39996
            spread = math.sqrt((i + 0.5) / n)
            way = around(ang)
            foot = centre + way * radius * spread * 0.75
            axis = unit(UP + way * spread * 0.55 + rng.normal(0, 0.09, 3))
            tall = high * (1.12 - 0.55 * spread) * rng.uniform(0.82, 1.12)
            thick = rng.uniform(0.030, 0.040)
            tone = rng.random()
            piece = "glass" if i % 3 else "glass_b"
            if level == 1 and i % 3 == 2 or level == 2 and i % 3:
                continue
            fat = (1.0, 1.25, 2.3)[level]
            # Two joints: a stubby base and the finger above it.
            if level == 0:
                body(plant, piece, foot, axis, tall * 0.48, thick * 1.05, sides, 1, tone, 0.2, "finger", v_range=(0.0, 0.42))
                tip_axis = unit(axis + UP * 0.35)
                body(plant, piece, foot + axis * tall * 0.44, tip_axis, tall * 0.60, thick * 1.1, sides, rows, tone, 0.45,
                     "finger", openness=0.95, v_range=(0.35, 1.0))
                if i % 2 == 0:
                    side = unit(axis * 0.5 + around(ang + 1.8))
                    body(plant, piece, foot + axis * tall * 0.3, unit(side + UP * 1.1), tall * 0.42, thick * 0.8, 4, 1,
                         tone, 0.3, "finger", v_range=(0.1, 0.85 if i % 4 else 1.0))
            else:
                body(plant, piece, foot, axis, tall, thick * fat, sides, rows, tone, 0.35, "finger")


# --- silver plume grass --------------------------------------------------------------------

def plumegrass(plant, _):
    rng = np.random.default_rng(38)
    level = plant.level
    steps = (7, 4, 2)[level]
    for i in range((130, 56, 17)[level]):
        ang = i * 2.39996
        way = around(ang + rng.uniform(-0.3, 0.3))
        base = around(ang) * 0.20 * math.sqrt(rng.random())
        length = rng.uniform(0.75, 1.45)
        lean, droop = rng.uniform(0.08, 0.55), rng.uniform(0.1, 0.75) ** 1.5
        path = [base + way * length * (lean * t + droop * 0.45 * t ** 3) + UP * length * (t - droop * 0.62 * t ** 3)
                for t in np.linspace(0, 1, steps + 1)]
        wide = rng.uniform(0.038, 0.058) * (1.0, 1.6, 3.0)[level]
        plant.strip("grass", path, [wide] * (steps + 1), np.cross(UP, way) + way * rng.uniform(-0.6, 0.6), rng.random(),
                    share=0.7, normal=unit(way + UP))
    for k, (ang, high, out) in enumerate([(3.4, 1.62, 0.30), (2.4, 1.92, 0.16), (1.2, 2.02, 0.06), (0.2, 1.90, 0.28),
                                          (-0.7, 1.72, 0.42), (4.4, 1.45, 0.20), (5.6, 1.58, 0.12)]):
        way = around(ang)
        foot = way * 0.05
        neck = way * out * 0.55 + UP * high * 0.70
        limb(plant, "straw", [foot, way * out * 0.22 + UP * high * 0.38, neck], [0.012, 0.009, 0.006], (5, 3, 2)[level], 3,
             share=0.6)
        steps_p = (5, 3, 2)[level]
        nod = unit(UP + way * (0.2 + out))
        path = [neck + nod * high * 0.34 * t + way * 0.22 * t * t - UP * 0.09 * t * t for t in np.linspace(0, 1, steps_p + 1)]
        side = unit(np.cross(UP, way))
        for j in range((3, 2, 1)[level]):
            turn = j * math.pi / (3, 2, 1)[level]
            across = side * math.cos(turn) + way * math.sin(turn)
            plant.strip("plume", path, [0.22 * (1.0, 1.05, 1.3)[level]] * len(path), across, rng.random(), share=0.95,
                        normal=unit(way + UP), openness=1.0)


# --- bladder wrack -------------------------------------------------------------------------

def bladderwrack(plant, _):
    rng = np.random.default_rng(39)
    level = plant.level

    def frond(start, along, length, width, depth, plane):
        along = unit(along)
        steps = (3, 2, 1)[level]
        drift = np.cross(plane, along)
        wobble = rng.uniform(-0.12, 0.12)
        path = [start + along * length * t + drift * wobble * length * math.sin(math.pi * t) for t in np.linspace(0, 1, steps + 1)]
        tone = rng.random()
        plant.strip("frond", path, [width * w for w in np.interp(np.linspace(0, 1, steps + 1), [0, 1], [0.85, 1.05])],
                    drift, tone, share=0.7, normal=unit(plane + UP * 0.2))
        end = path[-1]
        if depth > 0:
            for side in (-1, 1):
                frond(end - along * 0.015, along + drift * side * rng.uniform(0.45, 0.75) + UP * 0.25,
                      length * rng.uniform(0.75, 0.95), width * 0.9, depth - 1, plane)
        # Air bladders: in pairs along the frond, and swollen tips.
        for j in range((1 if depth == 1 else 0, 1 if depth == 1 else 0, 0)[level]):
            at = path[0] + (end - path[0]) * rng.uniform(0.5, 0.95)
            axis = unit(along + drift * (1 if j else -1) * 0.9 + plane * rng.uniform(-0.4, 0.4))
            body(plant, "bladder", at, axis, rng.uniform(0.055, 0.08), rng.uniform(0.022, 0.031), (5, 4)[level],
                 1, rng.random(), 0.7, "ball")
        if depth == 0:
            body(plant, "bladder", end - along * 0.02, unit(along + UP * 0.3), 0.075, 0.026 * (1.0, 1.15, 1.7)[level],
                 (5, 4, 3)[level], (2, 1, 1)[level], rng.random(), 0.8, "ball")

    for i, (x, y, high) in enumerate([(-0.05, 0.0, 0.25), (-0.28, 0.08, 0.20), (0.18, 0.10, 0.21), (-0.12, -0.16, 0.14),
                                      (0.10, -0.12, 0.15)]):
        base = np.array([x * 0.4, y * 0.4, 0.0])
        plane = unit(np.array([x * 1.5, -1.0 + y * 2, 0.0]))
        frond(base, np.array([x * 1.6, y * 1.6, 1.0]), high, 0.066 * (1.0, 1.15, 1.8)[level], 2 if i < 3 or level == 0 else 1,
              plane)


# --- ribbon weed ---------------------------------------------------------------------------

def ribbonweed(plant, _):
    """Long glossy ribbons lying over wet stones; the current combs them towards +x."""
    rng = np.random.default_rng(40)
    level = plant.level
    steps = (14, 7, 3)[level]
    for i in range(30):
        y = rng.uniform(-0.28, 0.28)
        start = np.array([rng.uniform(-0.40, -0.05), y * 0.45, 0.0])
        length = rng.uniform(0.75, 1.50)
        high = rng.uniform(0.14, 0.50)
        spread = y * rng.uniform(0.8, 2.0) + rng.uniform(-0.15, 0.15)
        phase, amp = rng.uniform(0, 6.3), rng.uniform(0.02, 0.10)
        tone = rng.random()
        width = rng.uniform(0.11, 0.175)
        if i >= (28, 17, 9)[level]:
            continue
        back = -1.0 if i % 9 == 4 else 1.0
        path = []
        for t in np.linspace(0, 1, steps + 1):
            z = high * math.sin(math.pi * min(1.0, t * 1.15) ** 0.75) * (1 - 0.25 * t) + 0.012 + 0.03 * t * math.sin(t * 9 + phase)
            path.append(start + np.array([back * length * t, spread * t + amp * math.sin(t * 7 + phase) * t, max(0.008, z)]))
        widths = [width * (1.0, 1.35, 2.0)[level]] * (steps + 1)
        twist = np.array([0.0, 1.0, 0.35 * math.sin(phase)])
        plant.strip("ribbon" if i % 4 else "ribbon_b", path, widths, twist, tone, share=0.5,
                    fold=0.022 if level == 0 else 0.0, openness=0.55 + 0.45 * tone)
    # A few short upright blades at the holdfast.
    for i in range((12, 6, 3)[level]):
        way = around(i * 2.39996)
        base = np.array([-0.3, 0.0, 0.0]) + way * 0.08
        path = bend(base, way * 0.4 + UP, 0.25, rng.uniform(0.18, 0.36), (4, 2, 1)[level])
        plant.strip("grass", path, [0.028 * (1.0, 1.5, 2.4)[level]] * len(path), np.cross(UP, way), rng.random(), share=0.6,
                    normal=unit(way + UP))


PLANTS = {
    "sailleaf_a": (sailtree, 9.3),
    "silverbloom_a": (silverbloom, 2.0),
    "trumpetvine_a": (trumpetvine, 3.1),
    "seaholly_a": (seaholly, 1.35),
    "thrift_a": (thrift, 0.6),
    "stonecrop_a": (stonecrop, 1.15),
    "glasswort_a": (glasswort, 0.65),
    "plumegrass_a": (plumegrass, 2.3),
    "bladderwrack_a": (bladderwrack, 0.75),
    "ribbonweed_a": (ribbonweed, 0.55),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    pieces = layout()
    paint.build(pieces).save(OUT / "textures/tree_narrows_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, pieces, height, build)


if __name__ == "__main__":
    main()
