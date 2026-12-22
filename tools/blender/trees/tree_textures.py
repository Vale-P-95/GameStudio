"""Painted textures of the trees: a 2x2 atlas of leaf sprays and a tileable bark.

Usage: python tree_textures.py <species> <out_dir>
The look follows the Hollow Plains concepts (assets/art/concept/environments/): each leaf has a
light side, a shaded side, a midrib and a thin sepia edge, so the ink line of the art direction
is drawn on the leaf instead of around a solid crown. Everything is seeded.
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

SPECIES = {
    "oak": {
        "leaf": "lobed", "leaf_len": 0.128, "leaf_wide": 0.6, "twigs": 8, "per_twig": 16,
        "shade": (74, 78, 58), "mid": (122, 122, 70), "light": (176, 160, 88), "glow": (214, 190, 116),
        "bark": [(70, 52, 48), (112, 84, 66), (150, 116, 86), (188, 152, 112)], "bark_ridges": 9,
    },
    # Bushes: many small leaves, pale enough to be tinted green, gold or heather by the level.
    "shrub": {
        "leaf": "round", "leaf_len": 0.074, "leaf_wide": 0.46, "twigs": 9, "per_twig": 30,
        "shade": (70, 78, 62), "mid": (116, 124, 78), "light": (172, 168, 100), "glow": (212, 200, 134),
        "bark": [(70, 52, 48), (112, 84, 66), (150, 116, 86), (188, 152, 112)], "bark_ridges": 9,
    },
    "alder": {
        "leaf": "round", "leaf_len": 0.115, "leaf_wide": 0.8, "twigs": 8, "per_twig": 15,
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


def leaf_outline(kind, length, wide, steps=22):
    """Half widths along a leaf that lies on +x from 0 to `length`."""
    half = []
    for i in range(steps + 1):
        t = i / steps
        if kind == "lobed":
            body = math.sin(math.pi * min(1.0, t * 0.94 + 0.05)) ** 0.8 * (0.62 + 0.5 * t)
            width = body * (0.80 + 0.26 * math.cos(t * math.tau * 3.4 + 2.6))
        elif kind == "round":
            width = math.sin(math.pi * t ** 0.85) ** 0.62
        else:
            width = math.sin(math.pi * min(1.0, t + 0.08)) ** 0.5
        half.append((t * length, max(0.0, width) * length * wide * 0.5))
    return half


def draw_leaf(draw, spec, at, angle, length, tone, rng):
    kind = spec["leaf"]
    outline = leaf_outline(kind, length, spec["leaf_wide"])
    cos, sin = math.cos(angle), math.sin(angle)
    curl = rng.uniform(-0.25, 0.25) / max(length, 1)

    def place(x, y):
        y += curl * x * x
        return (at[0] + x * cos - y * sin, at[1] + x * sin + y * cos)

    upper = [place(x, w) for x, w in outline]
    lower = [place(x, -w) for x, w in outline]
    ramp = [spec["shade"], spec["mid"], spec["light"], spec["glow"]]
    pos = min(max(tone, 0.0), 0.999) * 3
    base = lerp(ramp[int(pos)], ramp[int(pos) + 1], pos % 1)
    dark = lerp(base, spec["shade"], 0.38)
    # The half that looks at the sky (smaller y in the picture) is the light one.
    sunny, shady = (lower, upper) if cos >= 0 else (upper, lower)
    rib = [place(x, 0) for x, _ in outline]
    draw.polygon(sunny + rib[::-1], fill=base + (255,))
    draw.polygon(shady + rib[::-1], fill=dark + (255,))
    edge = lerp(INK, spec["shade"], 0.35) + (255,)
    if kind == "needle":
        return
    draw.line(upper + lower[::-1] + upper[:1], fill=edge, width=max(2, int(length * 0.022)))
    draw.line(rib[: int(len(rib) * 0.86)], fill=lerp(dark, INK, 0.3) + (255,), width=max(1, int(length * 0.016)))


def draw_spray(spec, rng, size):
    """One spray: twigs leave the bottom centre and carry leaves, back ones first and darker."""
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    root = (size * 0.5, size * 0.97)
    leaves = []
    twigs = spec["twigs"]
    for i in range(twigs):
        side = (i + 0.5) / twigs * 2 - 1
        angle = -math.pi / 2 + side * 0.98 + rng.normal(0, 0.06)
        reach = size * (0.82 - 0.36 * abs(side) ** 1.5) * rng.uniform(0.86, 1.0)
        bend = side * 0.3 + rng.normal(0, 0.14)
        points = []
        x, y = root
        steps = 18
        for s in range(steps + 1):
            points.append((x, y))
            a = angle + bend * (s / steps) ** 1.5
            x += math.cos(a) * reach / steps
            y += math.sin(a) * reach / steps
        for a, b, s in zip(points, points[1:], range(steps)):
            draw.line([a, b], fill=lerp(INK, spec["bark"][1], 0.45) + (255,),
                      width=max(2, int(size * 0.011 * (1 - s / steps * 0.75))))
        count = spec["per_twig"]
        for k in range(count):
            t = 0.22 + 0.78 * (k + rng.uniform(0, 0.6)) / count
            idx = min(steps - 1, int(t * steps))
            p, q = points[idx], points[idx + 1]
            along = math.atan2(q[1] - p[1], q[0] - p[0])
            flip = 1 if k % 2 else -1
            spread = rng.uniform(0.45, 1.1) if spec["leaf"] != "needle" else rng.uniform(0.35, 0.75)
            tip = k >= count - 1
            leaf_angle = along + (0 if tip else flip * spread)
            length = size * spec["leaf_len"] * rng.uniform(0.72, 1.15)
            height = 1 - p[1] / size
            tone = 0.12 + 0.72 * height + rng.normal(0, 0.13) - 0.12 * abs(side)
            depth = rng.random() + 0.5 * height
            leaves.append((depth, p, leaf_angle, length, tone * (0.55 + 0.45 * min(1, depth))))
    leaves.sort(key=lambda item: item[0])
    for _, p, angle, length, tone in leaves:
        draw_leaf(draw, spec, p, angle, length, tone, rng)
    return image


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
            draw_leaf(draw, spec, rest[0], rest[1], rest[2], rest[3], rng)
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
    atlas = Image.new("RGBA", (ATLAS, ATLAS), (0, 0, 0, 0))
    for i in range(4):
        rng = np.random.default_rng(100 + i)
        draw_cell = draw_bough if spec["leaf"] == "needle" else draw_spray
        spray = draw_cell(spec, rng, CELL * SUPER).resize((CELL, CELL), Image.LANCZOS)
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
