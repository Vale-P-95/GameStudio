"""Painted textures of the trees: a 2x2 atlas of leaf sprays and a tileable bark.

Usage: python tree_textures.py <species> <out_dir>
The look follows the Hollow Plains concepts (assets/art/concept/environments/): each leaf has a
light half, a cool shaded half, a pale midrib with side veins, a lit rim and a thin sepia edge, so
the ink line of the art direction is drawn on the leaf instead of around a solid crown. A leaf
casts a soft shade on those behind it. Everything is seeded.

A spray is one twig with side shoots, not a fan: its foot is dressed too, so cards that start from
one place draw no star. The paint stays inside FRAME: make_tree.py cuts the empty corners off the
cards. The mean colour of each atlas is fixed (`mean`): the tints of the lands rely on it.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (74, 48, 33)
ATLAS = 2048
CELL = ATLAS // 2
SUPER = 2
# Half width of the painted part of a cell at its foot, at half height and at its top (shares of
# the cell). The cards of make_tree.py have this outline.
FRAME = (0.36, 0.49, 0.40)
# Where the light of the picture comes from (x to the right, y down).
LIGHT = np.array([-0.45, -0.89])

SPECIES = {
    "oak": {
        "leaf": "lobed", "leaf_len": 0.142, "leaf_wide": 0.62, "shoots": 14, "gap": 0.036,
        "mean": (102.1, 98.3, 61.8),
        "shade": (74, 78, 58), "mid": (122, 122, 70), "light": (176, 160, 88), "glow": (214, 190, 116),
        "bark": [(70, 52, 48), (112, 84, 66), (150, 116, 86), (188, 152, 112)], "bark_ridges": 9,
    },
    # Bushes: many small leaves, pale enough to be tinted green, gold or heather by the level.
    "shrub": {
        "leaf": "lance", "leaf_len": 0.100, "leaf_wide": 0.52, "shoots": 17, "gap": 0.0205,
        "mean": (98.9, 101.8, 69.0),
        "shade": (70, 78, 62), "mid": (116, 124, 78), "light": (172, 168, 100), "glow": (212, 200, 134),
        "bark": [(70, 52, 48), (112, 84, 66), (150, 116, 86), (188, 152, 112)], "bark_ridges": 9,
    },
    "alder": {
        "leaf": "round", "leaf_len": 0.122, "leaf_wide": 0.80, "shoots": 12, "gap": 0.044,
        "mean": (77.3, 100.3, 65.1),
        "shade": (48, 74, 56), "mid": (88, 118, 72), "light": (142, 160, 92), "glow": (186, 194, 118),
        "bark": [(58, 54, 52), (92, 84, 74), (128, 116, 98), (164, 150, 126)], "bark_ridges": 7,
        "wood": [(202, 168, 120), (128, 88, 60), (186, 128, 84)],
    },
    "cedar": {
        "leaf": "needle", "leaf_len": 0.062, "leaf_wide": 0.22, "twigs": 13, "per_twig": 26,
        "shade": (24, 50, 50), "mid": (38, 82, 62), "light": (78, 122, 74), "glow": (130, 160, 92),
        "bark": [(66, 32, 28), (112, 54, 40), (150, 78, 54), (184, 110, 78)], "bark_ridges": 12,
        "wood": [(224, 178, 122), (168, 104, 64), (206, 138, 90)],
    },
}


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def draw_needle(draw, spec, at, angle, length, tone, rng):
    """One flat needle: a light half and a dark one."""
    half = [(i / 22 * length, math.sin(math.pi * min(1.0, i / 22 + 0.08)) ** 0.5 * length * spec["leaf_wide"] * 0.5)
            for i in range(23)]
    cos, sin = math.cos(angle), math.sin(angle)
    curl = rng.uniform(-0.25, 0.25) / max(length, 1)

    def place(x, y):
        y += curl * x * x
        return (at[0] + x * cos - y * sin, at[1] + x * sin + y * cos)

    upper = [place(x, w) for x, w in half]
    lower = [place(x, -w) for x, w in half]
    ramp = [spec["shade"], spec["mid"], spec["light"], spec["glow"]]
    pos = min(max(tone, 0.0), 0.999) * 3
    base = lerp(ramp[int(pos)], ramp[int(pos) + 1], pos % 1)
    # The half that looks at the sky (smaller y in the picture) is the light one.
    sunny, shady = (lower, upper) if cos >= 0 else (upper, lower)
    rib = [place(x, 0) for x, _ in half]
    draw.polygon(sunny + rib[::-1], fill=base + (255,))
    draw.polygon(shady + rib[::-1], fill=lerp(base, spec["shade"], 0.38) + (255,))


def smooth(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def leaf_body(kind, x, y, turn):
    """A leaf 1 long on +x. Returns the distance to its edge (negative outside), 0 on the ribs and
    1 between them, and the distance to the nearest main rib. `turn` tells its two edges apart."""
    if kind == "palm":
        # Seven points around the end of the stalk, at 0.3 of the length.
        px, far = x - 0.30, np.hypot(x - 0.30, y)
        angle = np.abs(np.arctan2(y, px))
        ways, reach = np.radians([0, 40, 80, 124]), np.array([0.70, 0.62, 0.47, 0.27])
        edge = np.full(x.shape, -1.0)
        rib = np.full(x.shape, 9.0)
        for way, long in zip(ways, reach):
            along, off = far * np.cos(angle - way), np.abs(far * np.sin(angle - way))
            t = np.clip(along / long, 0, 1.2)
            wide = long * 0.212 * np.clip(1.12 - t, 0, 1) ** 0.72 * (0.62 + 1.05 * np.minimum(t, 0.42) / 0.42 * 0.5)
            wide = wide + 0.006 * np.cos(t * 34) * (t > 0.3) * (t < 0.95)
            edge = np.maximum(edge, np.where(along > -0.02, np.minimum(wide - off, long - along), -1.0))
            rib = np.minimum(rib, np.where((along > 0) & (along < long * 0.92), off, 9.0))
        stalk = np.where((x > 0) & (x < 0.32), 0.009 - np.abs(y), -1.0)
        return np.maximum(edge, stalk), np.clip(rib / 0.05, 0, 1), rib
    t = np.clip(x, 0, 1)
    if kind == "lobed":
        body = np.sin(math.pi * np.clip(t * 0.95 + 0.04, 0, 1)) ** 0.75 * (0.58 + 0.56 * t)
        wave = np.abs(np.sin(math.pi * (3.6 * t ** 0.92 + 0.12 + turn * np.where(y > 0, 0.16, 0.0)))) ** 0.75
        wide = body * (0.66 + 0.40 * wave)
    elif kind == "lance":
        wide = np.sin(math.pi * t ** 0.80) ** 0.85 * (1 - 0.18 * t)
    else:
        wide = np.sin(math.pi * np.clip(t, 0, 1) ** 0.86) ** 0.60 + 0.018 * np.sin(t * 74 + turn * 3)
    stalk = 0.016 / 0.40
    wide = np.where(t < 0.10, np.maximum(wide * smooth(0.05, 0.10, t), stalk), wide)
    return wide, None, np.abs(y)


# What a leaf of its own leans to, as factors: cool and young green, gold, and the bronze of a few old ones.
OWN_COOL, OWN_WARM = np.array([0.82, 0.97, 1.02], np.float32), np.array([1.20, 1.09, 0.72], np.float32)
OLD_RIM = np.array([1.42, 0.96, 0.62], np.float32)


def tissue(x, y, own):
    """The flesh of a leaf 1 long: soft blotches, and the net of small veins that cross from one
    side rib to the next. Around 0, for the lightness of the colour."""
    a, b, c = own.uniform(0, 6.28, 3)
    blotch = np.sin(x * 9.0 + a + 1.4 * np.sin(y * 13.0 + b)) * np.sin(y * 15.0 + c + 1.2 * np.sin(x * 7.0 + a))
    net = np.abs(np.sin(np.abs(y) * 88.0 + 1.3 * np.sin(x * 21.0 + b)))
    cross = np.abs(np.sin(x * 61.0 + 1.6 * np.sin(np.abs(y) * 30.0 + c)))
    return 0.10 * blotch - 0.085 * (net < 0.24) - 0.060 * (cross < 0.20)


def paint_leaf(canvas, spec, at, angle, length, tone, rng, young=0.0):
    """Paints one leaf over the canvas (premultiplied RGBA, 0..1) with its shade on those below.
    The leaf bends along its rib and is turned a little: one half shows less than the other."""
    size = canvas.shape[0]
    kind = spec["leaf"]
    cos, sin = math.cos(angle), math.sin(angle)
    curl, turn, aside = rng.normal(0, 0.20), rng.uniform(-1, 1), rng.uniform(-1, 1)
    curl = float(np.clip(curl, -0.42, 0.42))
    half = spec["leaf_wide"] * 0.5 * rng.uniform(0.86, 1.10)
    # The box of the leaf and of its shade.
    broad = 0.70 if kind == "palm" else half * 1.12
    corners = np.array([(x * cos - y * sin, x * sin + y * cos) for x in (-0.06, 0.45, 1.06)
                        for y in (-broad - max(0, -curl) * (x > 0.5) * 1.3, broad + max(0, curl) * (x > 0.5) * 1.3)])
    low, high = at + (corners.min(0) - 0.05) * length - 3, at + (corners.max(0) + 0.11) * length + 3
    (x0, y0), (x1, y1) = np.maximum(low, 0).astype(int), np.minimum(high, size).astype(int)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    # Width of the two halves of a leaf that is not seen from straight above.
    halves = (1 - 0.42 * max(0.0, aside), 1 + 0.42 * min(0.0, aside))

    def local(dx, dy):
        px, py = (xs - at[0] - dx) / length, (ys - at[1] - dy) / length
        x, y = px * cos + py * sin, -px * sin + py * cos
        y = y - curl * x * (x - 0.15) * 1.4
        return x, y / np.where(y > 0, halves[0], halves[1])

    def shape(x, y):
        if kind == "palm":
            edge, quilt, rib = leaf_body(kind, x, y, turn)
            return edge * length, quilt, rib
        wide, quilt, rib = leaf_body(kind, x, y, turn)
        wide = wide * half
        slope = np.abs(np.gradient(wide, axis=1)) + np.abs(np.gradient(wide, axis=0))
        edge = (wide - np.abs(y)) / np.sqrt(1 + np.minimum(slope * length, 3.0) ** 2)
        edge = np.minimum(edge, np.minimum(x + 0.004, 1.0 - x))
        return edge * length, quilt, rib

    part = canvas[y0:y1, x0:x1]
    # The shade falls away from the light, softer than the leaf.
    drop = -LIGHT * length * 0.075
    shade = smooth(-0.055 * length, 0.05 * length, shape(*local(*drop))[0])[..., None] * 0.40
    part[..., :3] *= 1 - shade * np.array([0.92, 0.94, 0.80], np.float32)

    x, y = local(0, 0)
    edge, quilt, rib = shape(x, y)
    # Its own colours come from its place, so the leaves stay where they are when these change.
    own = np.random.default_rng([int(at[0] * 16) + 9999, int(at[1] * 16) + 9999])
    lean, value, old = float(np.clip(own.normal(0, 0.62), -1, 1)), own.normal(0, 0.055), own.random() < 0.13
    alpha = np.clip(edge + 0.5, 0, 1)
    if quilt is None:
        # Side ribs leave the middle one and lean to the tip.
        spacing = {"lobed": 0.150, "lance": 0.165}.get(kind, 0.125)
        run = (x - np.abs(y) * (0.75 if kind != "lobed" else 0.55) - 0.10 + 0.04 * turn * np.sign(y)) / spacing
        near = np.abs(run - np.round(run)) * spacing
        inside = (x > 0.12) & (x < 0.95) & (np.abs(y) > 0.012)
        side_rib = np.where(inside, 1 - smooth(0.004, 0.013, near), 0.0)
        quilt = np.where(inside, smooth(0.0, 0.5, np.abs(run - np.round(run)) * 1.0), 0.3)
    else:
        side_rib = np.zeros(x.shape, np.float32)
    ramp = np.array([spec["shade"], spec["mid"], spec["light"], spec["glow"]], np.float32) / 255
    # From the foot of the leaf to its tip, and up on the part between the ribs.
    pos = tone + value + 0.22 * (np.clip(x, 0, 1) - 0.45) + 0.13 * (quilt - 0.5) + 0.20 * young
    normal_side = np.array([-sin, cos]) @ LIGHT
    lit = 0.5 + 0.5 * np.tanh(y * 60 * np.sign(normal_side)) * min(1.0, 0.35 + abs(normal_side))
    pos = pos + 0.10 * (lit - 0.5)
    pos = np.clip(pos, 0, 0.999) * 3
    low = pos.astype(int)
    colour = ramp[low] + (ramp[low + 1] - ramp[low]) * (pos - low)[..., None]
    # The half turned away from the light is cooler, not only darker.
    cool = np.array([0.70, 0.79, 0.86], np.float32)
    colour = colour * (cool + (1 - cool) * lit[..., None])
    if young:
        colour = colour * (1 - 0.35 * young) + ramp[3] * np.array([0.98, 1.06, 0.86], np.float32) * 0.35 * young
    colour = colour * (1 + (OWN_COOL - 1) * -lean if lean < 0 else 1 + (OWN_WARM - 1) * lean)
    colour = colour * (1 + tissue(x, y, own))[..., None]
    if old and kind != "palm":
        # Bronze that creeps in from the rim and the tip.
        creep = smooth(0.10 * length, 0.0, edge) * smooth(0.25, 0.95, x + 0.10 * np.sin(y * 40 + lean * 9))
        colour = colour * (1 + (OLD_RIM - 1) * (creep * 0.85)[..., None])
    # A soft shine along the half that turns to the light.
    shine = np.exp(-(((np.abs(y) - half * 0.42) / (half * 0.20)) ** 2)) * lit * np.sin(math.pi * np.clip(x, 0, 1))
    colour = colour * (1 + 0.20 * shine)[..., None]
    pale = np.clip(ramp[2] * 0.45 + colour * 0.75, 0, 1)
    ink = np.array(lerp(INK, spec["shade"], 0.35), np.float32) / 255
    main_rib = (1 - smooth(0.006, 0.017, rib)) * (x < 0.93) * (x > 0.02)
    colour += (colour * 0.60 - colour) * side_rib[..., None] * 0.85
    if kind != "palm":
        # The lit flank of every side rib, just behind its dark thread.
        after = np.abs(run - 0.13 - np.round(run - 0.13)) * spacing
        colour += (pale - colour) * (np.where(inside, 1 - smooth(0.003, 0.012, after), 0.0) * (0.25 + 0.75 * lit))[..., None] * 0.55
    colour += (pale - colour) * main_rib[..., None] * 0.80
    # Light caught by the rim on the side of the light, then the thin sepia edge.
    fine = max(2.0, length * 0.020)
    rim = smooth(fine * 0.9, fine * 1.5, edge) * (1 - smooth(fine * 2.0, fine * 3.6, edge)) * lit
    colour += (np.minimum(colour * 1.26 + 0.03, 1) - colour) * rim[..., None] * 0.80
    line = 1 - smooth(fine * 0.55, fine * 1.15, edge)
    colour += (ink - colour) * line[..., None] * 0.90
    part[:] = part * (1 - alpha[..., None]) + np.dstack([np.clip(colour, 0, 1), np.ones(x.shape, np.float32)]) * alpha[..., None]


def curve(start, angle, bend, length, steps=16):
    """Points of a shoot that turns by `bend` on its way."""
    points = [np.array(start, float)]
    for k in range(steps):
        turn = angle + bend * ((k + 0.5) / steps) ** 1.2
        points.append(points[-1] + np.array([math.cos(turn), math.sin(turn)]) * length / steps)
    return np.array(points)


def room(at, size, frame=FRAME):
    """How far inside the painted frame a point of the cell lies (pixels)."""
    t = 1 - at[1] / size
    half = np.interp(t, [0, 0.5, 1], frame) * size
    return min(half - abs(at[0] - size * 0.5), at[1] - size * 0.012, size * 0.988 - at[1])


# The four sprays of an atlas: height, width, lean of the axis, how much the shoots hang.
SHAPES = [(0.95, 1.00, 0.05, 0.16), (0.96, 0.84, -0.12, 0.05), (0.90, 1.02, 0.20, 0.46), (0.88, 1.04, -0.20, 0.30)]


def draw_spray(spec, rng, size, shape):
    """One spray: a twig that leaves the bottom centre, side shoots that get shorter to the tip,
    leaves of mixed size on all of them. Dark leaves lie behind, pale young ones at the ends."""
    tall, wide, lean, hang = shape
    foot = np.array([size * 0.5, size * 0.975])
    axis = curve(foot, -math.pi / 2 - lean * 0.5, lean * 1.5, size * (tall - 0.115), 24)
    shoots = [(axis, 1.0, 0)]
    count = spec["shoots"]
    for i in range(count):
        t = 0.03 + 0.86 * (i + rng.uniform(-0.25, 0.25)) / count
        t = min(max(t, 0.02), 0.95)
        side = 1 if i % 2 else -1
        spot = axis[int(t * 24)]
        reach = size * wide * (0.46 * (1 - t) ** 0.60 * min(1.0, 0.70 + 1.3 * t) + 0.05)
        # Long and short shoots: the outline breaks into single leaves.
        reach *= rng.uniform(0.60, 0.86) if i % 3 == 1 else rng.uniform(0.98, 1.20)
        out = -math.pi / 2 + side * (rng.uniform(0.92, 1.18) - 0.35 * t)
        shoots.append((curve(spot, out, side * (hang + rng.uniform(-0.35, 0.10)), reach), 0.55, side))
    leaves, gap = [], spec["gap"] * size
    for points, weight, side in shoots:
        long = np.linalg.norm(np.diff(points, axis=0), axis=1).sum()
        many = max(3, int(long / gap))
        for k in range(many + 1):
            t = (k + rng.uniform(-0.3, 0.3)) / many
            t = max(t, 0) ** 0.88
            t = 1.0 if k == many else min(max(t, 0.03), 0.97)
            at = np.array([np.interp(t, np.linspace(0, 1, len(points)), points[:, c]) for c in (0, 1)])
            ahead = points[min(len(points) - 1, int(t * (len(points) - 1)) + 1)] - points[int(min(t, 0.99) * (len(points) - 1))]
            along = math.atan2(ahead[1], ahead[0])
            flip = 1 if (k % 2) else -1
            angle = along + (rng.normal(0, 0.15) if k == many else flip * rng.uniform(0.45, 1.20))
            length = size * spec["leaf_len"] * rng.uniform(0.70, 1.12) * (1 - 0.22 * t ** 3)
            depth = rng.random()
            leaves.append((depth, at, angle, length, t if side else 0.4 + 0.6 * t))
    # A back layer of leaves in the shade, seen in the gaps.
    for _ in range(int(len(leaves) * 0.34)):
        points = shoots[int(rng.integers(0, len(shoots)))][0]
        at = points[int(rng.integers(1, max(2, int(len(points) * 0.62))))] + rng.normal(0, 0.030 * size, 2)
        leaves.append((rng.random() * 0.30 - 0.32, at, rng.uniform(-math.pi, math.pi) * 0.55 - math.pi / 2,
                       size * spec["leaf_len"] * rng.uniform(0.75, 1.0), 0.0))
    leaves.sort(key=lambda leaf: leaf[0])
    canvas = np.zeros((size, size, 4), np.float32)
    behind = sum(1 for leaf in leaves if leaf[0] < 0.12)
    for order, (depth, at, angle, length, end) in enumerate(leaves):
        if order == behind:
            draw_wood(canvas, spec, shoots, size)
        for _ in range(3):
            tip = at + np.array([math.cos(angle), math.sin(angle)]) * length
            if min(room(tip, size), room((at + tip) / 2, size) - length * 0.25) > 0:
                break
            length *= 0.80
        else:
            continue
        high = 1 - at[1] / size
        tone = 0.02 + 0.42 * min(max(depth, 0), 1) + 0.24 * high + 0.18 * end + rng.normal(0, 0.075)
        young = float(end > 0.86 and rng.random() < 0.55) * rng.uniform(0.4, 1.0)
        paint_leaf(canvas, spec, at, angle, length * (1 - 0.22 * young), max(tone, 0.0), rng, young)
    alpha = canvas[..., 3:]
    return np.dstack([canvas[..., :3] / np.maximum(alpha, 1e-3), alpha])


def draw_wood(canvas, spec, shoots, size):
    """The twigs, thin and darker than the leaves, with their light side."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for points, weight, _ in shoots:
        for k, (a, b) in enumerate(zip(points, points[1:])):
            width = max(2, int(size * 0.0085 * weight * (1 - 0.7 * k / len(points))))
            draw.line([tuple(a), tuple(b)], fill=lerp(INK, spec["shade"], 0.35) + (255,), width=width + 3)
            draw.line([tuple(a), tuple(b)], fill=lerp(spec["bark"][1], spec["mid"], 0.45) + (255,), width=width)
    paint = np.asarray(layer, np.float32) / 255
    canvas[:] = canvas * (1 - paint[..., 3:]) + np.dstack([paint[..., :3] * paint[..., 3:], paint[..., 3:]])


def spray_atlas(spec, seed=100):
    """The four sprays, with the mean colour the tints of the lands expect."""
    atlas = np.zeros((ATLAS, ATLAS, 4), np.float32)
    for i, shape in enumerate(SHAPES):
        spray = draw_spray(spec, np.random.default_rng(seed + i), CELL * SUPER, shape)
        # Averaged with their cover, so the edge of a leaf does not take the colour of the void.
        cover = spray[..., 3:]
        both = np.dstack([spray[..., :3] * cover, cover])
        both = both.reshape(CELL, SUPER, CELL, SUPER, 4).mean((1, 3))
        both[..., :3] /= np.maximum(both[..., 3:], 1e-3)
        y, x = i // 2 * CELL, i % 2 * CELL
        atlas[y:y + CELL, x:x + CELL] = both
    seen = atlas[..., 3] > 0.5
    goal = np.array(spec["mean"], np.float32) / 255
    for _ in range(4):
        atlas[..., :3] = np.clip(atlas[..., :3] * goal / atlas[seen][:, :3].mean(0), 0, 1)
    return Image.fromarray(dilate((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)))


def draw_bough(spec, rng, size):
    """One flat bough of a conifer seen from above: an axis with side twigs that get shorter
    towards the tip, thick with short needles, lighter at the ends."""
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lean = rng.uniform(-0.10, 0.10)
    top, foot = 0.05, 0.97

    def axis(t):
        return (size * (0.5 + lean * t * t), size * (foot + (top - foot) * t))

    twigs = [(1.0, 0.0, 0.10, 0.985)]
    pairs = spec["twigs"]
    for i in range(pairs * 2):
        t = 0.04 + 0.90 * (i + rng.uniform(-0.3, 0.3)) / (pairs * 2)
        side = 1 if i % 2 else -1
        reach = 0.47 * (1 - t) ** 0.62 * min(1.0, 0.62 + t * 2.2) * rng.uniform(0.82, 1.08) + 0.03
        twigs.append((side, rng.uniform(0.78, 1.08), reach, t))
    twigs.sort(key=lambda item: item[3] + rng.uniform(-0.05, 0.05))
    needles = []
    for order, (side, spread, reach, at) in enumerate(twigs):
        if spread == 0.0:
            points = [axis(k / 40) for k in range(41)]
        else:
            x, y = axis(at)
            angle = -math.pi / 2 + side * spread
            points, steps = [(x, y)], 16
            for k in range(steps):
                turn = angle - side * 0.42 * (k / steps) ** 1.3  # the twigs bend to the tip
                x += math.cos(turn) * reach * size / steps
                y += math.sin(turn) * reach * size / steps
                points.append((x, y))
        width = 0.010 if spread == 0.0 else 0.005
        for a, b in zip(points, points[1:]):
            needles.append((order - 0.5, "wood", a, b, width, 0))
        length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        count = int(length / size * spec["per_twig"] * 8) + 6
        for k in range(count):
            t = (k + rng.uniform(0, 1)) / count
            index = min(len(points) - 2, int(t * (len(points) - 1)))
            p, q = points[index], points[index + 1]
            part = t * (len(points) - 1) - index
            spot = (p[0] + (q[0] - p[0]) * part, p[1] + (q[1] - p[1]) * part)
            along = math.atan2(q[1] - p[1], q[0] - p[0])
            flip = 1 if k % 2 else -1
            angle = along + flip * rng.uniform(0.35, 0.95) * (1 - 0.6 * t ** 4)
            tone = 0.10 + 0.55 * t ** 1.5 + 0.18 * at + rng.normal(0, 0.10)
            needles.append((order, "needle", spot, angle,
                            size * spec["leaf_len"] * rng.uniform(0.7, 1.1) * (1 - 0.3 * t), tone))
    needles.sort(key=lambda item: item[0])
    for _, kind, *rest in needles:
        if kind == "wood":
            a, b, width, _ = rest
            draw.line([a, b], fill=lerp(INK, spec["bark"][1], 0.4) + (255,), width=max(2, int(size * width)))
        else:
            draw_needle(draw, spec, rest[0], rest[1], rest[2], rest[3], rng)
    return image


def dilate(rgba, passes=24):
    """Pushes the leaf colour under the transparent pixels, so mipmaps get no dark halo."""
    rgb = rgba[..., :3].astype(np.float32)
    known = (rgba[..., 3] > 8).astype(np.float32)
    small = Image.fromarray(rgba)
    base = np.zeros_like(rgb)
    weight = np.zeros(known.shape, np.float32)
    for radius in (3, 9, 27, 81):
        w = np.asarray(Image.fromarray((known * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(radius)), np.float32) / 255
        layers = [np.asarray(Image.fromarray((rgb[..., c] * known).astype(np.uint8)).filter(ImageFilter.BoxBlur(radius)), np.float32) for c in range(3)]
        fill = np.stack(layers, -1) / np.maximum(w, 1e-3)[..., None]
        take = (weight == 0) & (w > 0.02)
        base[take] = fill[take]
        weight[take] = 1
    base[weight == 0] = rgb[known > 0].mean(0)
    out = np.where(known[..., None] > 0, rgb, np.clip(base, 0, 255))
    return np.dstack([out.astype(np.uint8), rgba[..., 3]])


def leaf_atlas(name, spec):
    if spec["leaf"] != "needle":
        return spray_atlas(spec)
    atlas = Image.new("RGBA", (ATLAS, ATLAS), (0, 0, 0, 0))
    for i in range(4):
        rng = np.random.default_rng(100 + i)
        spray = draw_bough(spec, rng, CELL * SUPER).resize((CELL, CELL), Image.LANCZOS)
        atlas.paste(spray, ((i % 2) * CELL, (i // 2) * CELL))
    return Image.fromarray(dilate(np.asarray(atlas)))


def tile_noise(shape, cells, rng):
    """Smooth value noise that repeats on both sides. `cells` = (rows, columns)."""
    grid = rng.random(cells).astype(np.float32)
    ys = np.linspace(0, cells[0], shape[0], endpoint=False)
    xs = np.linspace(0, cells[1], shape[1], endpoint=False)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    y1, x1 = (y0 + 1) % cells[0], (x0 + 1) % cells[1]
    top = grid[np.ix_(y0, x0)] * (1 - fx) + grid[np.ix_(y0, x1)] * fx
    low = grid[np.ix_(y1, x0)] * (1 - fx) + grid[np.ix_(y1, x1)] * fx
    return top * (1 - fy) + low * fy


def bark(spec):
    """Long ridges that split and join, in four painted tones, with ink in the cracks."""
    rng = np.random.default_rng(7)
    h, w = 2048, 1024
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = (tile_noise((h, w), (3, 3), rng) - 0.5) * 0.13 + (tile_noise((h, w), (11, 7), rng) - 0.5) * 0.055
    u = xs / w + warp
    ridges = spec["bark_ridges"]
    saw = np.abs(((u * ridges) % 1.0) - 0.5) * 2
    split = np.abs((((u + 0.16 * (tile_noise((h, w), (7, 4), rng) - 0.5)) * ridges * 1.0 + 0.5) % 1.0) - 0.5) * 2
    height = 1 - np.maximum(saw ** 5, 0.85 * split ** 9)
    # Cross cracks cut the ridges into plates.
    plates = np.abs(((ys / h * 6 + 1.6 * (tile_noise((h, w), (6, ridges), rng))) % 1.0) - 0.5) * 2
    height *= 1 - 0.4 * np.clip((plates - 0.93) / 0.07, 0, 1)
    fibre = tile_noise((h, w), (24, 110), rng) * 0.6 + tile_noise((h, w), (60, 220), rng) * 0.4
    height = np.clip(height * (0.80 + 0.28 * fibre), 0, 1)
    wash = tile_noise((h, w), (4, 3), rng)
    light = np.clip(height * 0.78 + (fibre - 0.5) * 0.34 + (wash - 0.5) * 0.36, 0, 1)
    # Soft steps between the tones: brush marks, not a gradient.
    steps = light * 3
    whole = np.clip(np.floor(steps), 0, 2).astype(int)
    part = np.clip((steps - whole - 0.5) * 2.2 + 0.5, 0, 1)[..., None]
    tones = np.array(spec["bark"], np.float32)
    colour = tones[whole] * (1 - part) + tones[whole + 1] * part
    ink = np.clip((0.22 - height) / 0.20, 0, 1)[..., None] * 0.62
    colour = colour * (1 - ink) + np.array(INK, np.float32) * ink
    violet = np.clip(wash - 0.55, 0, 1)[..., None]
    colour = colour * (1 - violet * 0.5) + colour * np.array([0.90, 0.88, 1.12], np.float32) * violet * 0.5
    soft = np.asarray(Image.fromarray((height * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    dx = np.roll(soft, -1, 1) - np.roll(soft, 1, 1)
    dy = np.roll(soft, -1, 0) - np.roll(soft, 1, 0)
    normal = np.dstack([-dx * 7, dy * 7, np.ones_like(dx)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    return (Image.fromarray(np.clip(colour, 0, 255).astype(np.uint8)),
            Image.fromarray(((normal * 0.5 + 0.5) * 255).astype(np.uint8)))


def cut_face(spec):
    """Left half: a sawn face with its growth rings. Right half: the bands of a shelf fungus
    above, steel that brightens towards the edge of the blade below."""
    rng = np.random.default_rng(11)
    size = 1024
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32) / size - 0.5
    wobble = (tile_noise((size, size), (5, 5), rng) - 0.5) * 0.06 + (tile_noise((size, size), (13, 13), rng) - 0.5) * 0.02
    far = np.hypot(xs, ys) * 2 + wobble
    angle = np.arctan2(ys, xs)
    grain = tile_noise((size, size), (90, 90), rng)
    rings = np.abs(((far ** 0.85 * 13) % 1.0) - 0.5) * 2
    line = np.clip((rings - 0.62) / 0.38, 0, 1) * (0.55 + 0.45 * tile_noise((size, size), (9, 9), rng))
    pale, warm, heart = (np.array(c, np.float32) for c in spec["wood"])
    share = np.clip(1.15 - far * 1.25, 0, 1)[..., None]
    face = pale * (1 - share) + heart * share
    face = face * (1 - 0.55 * line[..., None]) + warm * 0.55 * line[..., None]
    # A few drying cracks run out from the heart.
    for way in rng.uniform(-math.pi, math.pi, 5):
        gap = np.abs(np.angle(np.exp(1j * (angle - way + (grain - 0.5) * 0.05)))) * far
        crack = np.clip(1 - gap / 0.010, 0, 1) * (far > 0.12) * (far < rng.uniform(0.55, 0.95))
        face = face * (1 - 0.6 * crack[..., None]) + np.array(INK, np.float32) * 0.6 * crack[..., None]
    face *= (0.93 + 0.14 * grain)[..., None]
    rim = np.clip((far - 0.90) / 0.06, 0, 1)[..., None]
    face = face * (1 - rim) + np.array(spec["bark"][1], np.float32) * rim
    u = np.linspace(0, 1, size, dtype=np.float32)[None] + (tile_noise((size, size), (4, 3), rng) - 0.5) * 0.10
    stops = [0.0, 0.35, 0.55, 0.78, 0.90, 1.0]
    bands = [(150, 66, 34), (196, 92, 42), (178, 78, 38), (224, 126, 58), (244, 196, 128), (250, 226, 178)]
    shelf = np.dstack([np.interp(u, stops, [b[k] for b in bands]) for k in range(3)]) * (0.93 + 0.14 * grain)[..., None]
    steel = np.dstack([np.interp(u, [0, 0.45, 0.78, 0.92, 1], c) for c in
                       ((62, 78, 104, 176, 226), (62, 80, 110, 180, 228), (66, 88, 120, 184, 224))])
    rust = np.clip(tile_noise((size, size), (6, 6), rng) * 2 - 1.05, 0, 1)[..., None] * 0.6
    steel = steel * (1 - rust) + np.array((122, 72, 46), np.float32) * rust
    shelf[size // 2:] = (steel * (0.90 + 0.2 * grain)[..., None])[size // 2:]
    both = np.concatenate([face, shelf], 1)
    return Image.fromarray(np.clip(both, 0, 255).astype(np.uint8))


def boards():
    """Four weathered boards, one over the other: grain, knots, cracks, nail rust at the ends and
    moss that creeps in from the edges."""
    rng = np.random.default_rng(23)
    size, row = 1024, 256
    out = np.zeros((size, size, 3), np.float32)
    moss_at = tile_noise((size, size), (9, 5), rng) * 0.65 + tile_noise((size, size), (40, 26), rng) * 0.35
    for board in range(4):
        ys, xs = np.mgrid[0:row, 0:size].astype(np.float32)
        ys /= row
        xs /= size
        bend = (tile_noise((row, size), (2, 5), rng) - 0.5) * 0.30
        lines = ys + bend
        for _ in range(2):
            kx, ky = rng.uniform(0.12, 0.88), rng.uniform(0.25, 0.75)
            near = np.exp(-(((xs - kx) * 9) ** 2 + ((ys - ky) * 3.2) ** 2) * 2.2)
            lines = lines + near * np.sign(ys - ky) * 0.16
        fibre = tile_noise((row, size), (64, 6), rng) * 0.6 + tile_noise((row, size), (110, 14), rng) * 0.4
        rings = np.abs(((lines * 8.5) % 1.0) - 0.5) * 2
        dark = np.clip((rings - 0.70) / 0.30, 0, 1) * 0.5
        base = np.array([(150, 124, 98), (132, 112, 92), (160, 132, 100), (124, 108, 94)][board], np.float32)
        face = base * (0.74 + 0.52 * fibre)[..., None]
        face = face * (1 - dark[..., None]) + np.array((84, 62, 48), np.float32) * dark[..., None]
        for _ in range(4):
            at, start, long = rng.uniform(0.1, 0.9), rng.choice([0.0, rng.uniform(0, 0.7)]), rng.uniform(0.15, 0.45)
            inside = np.clip((xs - start) / 0.01, 0, 1) * np.clip((start + long - xs) / (long * 0.7), 0, 1)
            crack = np.clip(1 - np.abs(lines - at) / 0.012, 0, 1) * inside
            face = face * (1 - 0.75 * crack[..., None]) + np.array(INK, np.float32) * 0.75 * crack[..., None]
        for x in (0.09, 0.91):
            for y in (0.28, 0.72):
                nail = np.hypot((xs - x) * 7.0, ys - y)
                stain = np.clip(1 - nail / 0.10, 0, 1)[..., None] * 0.5
                head = np.clip((0.028 - nail) / 0.006, 0, 1)[..., None]
                face = face * (1 - stain) + np.array((112, 62, 38), np.float32) * stain
                face = face * (1 - head) + np.array((58, 44, 40), np.float32) * head
        rim = np.minimum(np.minimum(ys, 1 - ys) * 2.4, np.minimum(xs, 1 - xs) * 7.0)
        face *= (0.62 + 0.38 * np.clip(rim / 0.12, 0, 1))[..., None]
        moss = np.clip((moss_at[board * row:(board + 1) * row] - 0.50 - 0.34 * np.clip(rim, 0, 1)
                        + (0.10 if board % 2 else -0.04)) * 7, 0, 1)[..., None]
        green = np.array((104, 116, 58), np.float32) * (0.62 + 0.76 * fibre)[..., None]
        out[board * row:(board + 1) * row] = face * (1 - 0.88 * moss) + green * 0.88 * moss
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def main():
    name, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if name == "boards":
        boards().save(out / "tree_boards_cut.png")
        return
    spec = SPECIES[name]
    leaf_atlas(name, spec).save(out / f"tree_{name}_leaves.png")
    colour, normal = bark(spec)
    colour.save(out / f"tree_{name}_bark.png")
    normal.save(out / f"tree_{name}_bark_normal.png")
    if "wood" in spec:
        cut_face(spec).save(out / f"tree_{name}_cut.png")


if __name__ == "__main__":
    main()
