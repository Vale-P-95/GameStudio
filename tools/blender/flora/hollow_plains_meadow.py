"""Wildflowers of the Hollow Plains: ten species that say what the ground is like (wheat edge, dry
bank, roadside, stream, wet grass, shade, stony soil, abandoned house). Atlas and three levels each.

The atlas is cut from the two sheets of parts painted for the plate of the species
(assets/art/concept/environments/hollow-plains-fiori-*.jpg), so petals and leaves are the ones of the
plate; the plants are built around them like the others of tools/blender/flora.

Usage: python tools/blender/flora/hollow_plains_meadow.py [name,name...]
       then python tools/blender/flora/relevel.py tree_<name> for the lighter levels
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
from hollow_plains import around, ball, bend, card, leaf, stalk  # noqa: E402
from make_tree import UP, side_axes, unit  # noqa: E402
from parts import export  # noqa: E402
from tree_textures import dilate  # noqa: E402

ROOT = HERE.parents[2]
OUT = ROOT / "assets/art/3d/environments/trees"
SHEETS = ROOT / "assets/art/concept/environments"
SIZE = 2048
WHITE = 232  # from here up a pixel of a sheet is paper
GOLDEN = 2.39996

# Parts of the sheets, left to right and top to bottom: name and size in the atlas (px).
PARTS = {
    "hollow-plains-fiori-2-parti.jpg": [
        ("poppy", 384, 384), ("poppy_petal", 448, 320), ("poppy_leaf", 192, 448), ("poppy_bud", 128, 256),
        ("yarrow", 384, 384), ("yarrow_leaf", 192, 448), ("sage", 192, 576), ("sage_leaf", 256, 384),
        ("chicory", 384, 384), ("chicory_leaf", 128, 448), ("hollyhock", 384, 384), ("hollyhock_leaf", 384, 384),
        ("hollyhock_bud", 160, 256), ("sage_whorl", 384, 224), ("stem", 64, 256)],
    "hollow-plains-fiori-3-parti.jpg": [
        ("rust", 320, 288), ("rust_ray", 128, 384), ("rust_heart", 192, 192), ("rust_leaf", 160, 448),
        ("rust_bud", 160, 256), ("loose", 192, 576), ("loose_cluster", 256, 224), ("loose_leaf", 128, 448),
        ("butter", 352, 352), ("butter_leaf", 320, 320), ("bell", 384, 384), ("bell_leaf", 256, 320),
        ("thyme_head", 192, 192), ("thyme_sprig", 192, 384), ("thyme_mat", 448, 448)],
}
ROUND = ("poppy", "yarrow", "chicory", "hollyhock", "butter", "rust_heart", "thyme_head")


# --- atlas ---------------------------------------------------------------------------------

def pack():
    """Shelves, the tallest parts first: name -> ((x, y, w, h), None), as the builders read it."""
    layout, x, y, shelf = {}, 0, 0, 0
    for name, w, h in sorted((p for sheet in PARTS.values() for p in sheet), key=lambda p: (-p[2], p[0])):
        if x + w > SIZE:
            x, y, shelf = 0, y + shelf, 0
        shelf = max(shelf, h)
        assert y + h <= SIZE, f"atlas full: {name}"
        layout[name] = ((x, y, w, h), None)
        x += w
    return layout


LAYOUT = pack()


def cut(plate, name, middle):
    """The part whose middle is nearest to `middle`: paper outside it, and the holes between its
    leaves, become clear."""
    rgb = np.asarray(plate).astype(float)
    ink = ndimage.binary_opening(rgb.min(2) < WHITE)
    blobs, _ = ndimage.label(ndimage.binary_dilation(ink, iterations=6))
    near = np.hypot(*(np.indices(blobs.shape) - np.reshape(middle, (2, 1, 1)))) < plate.height / 14
    mine = np.bincount(blobs[near & (blobs > 0)]).argmax()
    solid = ndimage.binary_erosion(ink & (blobs == mine))
    # A highlight inside a petal is not a hole: only paper that shows between leaves is large.
    holes, n = ndimage.label(~solid)
    sizes = np.bincount(holes.ravel())
    solid |= (sizes < 14)[holes]
    rows, cols = np.where(solid)
    y0, y1, x0, x1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    if name in ROUND:  # centred square: the middle of the flower is the middle of the disc
        half = max(y1 - y0, x1 - x0) // 2 + 1
        cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
        y0, y1, x0, x1 = cy - half, cy + half, cx - half, cx + half
    # The rim of a cut is half paper: it takes the colour of the ink next to it.
    sure = ndimage.binary_erosion(solid)
    where = ndimage.distance_transform_edt(~sure, return_distances=False, return_indices=True)
    out = np.dstack([rgb[where[0], where[1]], solid * 255.0]).astype(np.uint8)
    return Image.fromarray(out).crop((x0, y0, x1, y1))


def atlas():
    sheet = np.zeros((SIZE, SIZE, 4), np.uint8)
    for file, names in PARTS.items():
        plate = Image.open(SHEETS / file).convert("RGB")
        for i, (name, _, _) in enumerate(names):
            middle = ((i // 5 + 0.5) * plate.height / 3, (i % 5 + 0.5) * plate.width / 5)
            part = cut(plate, name, middle)
            (x, y, w, h), _ = LAYOUT[name]
            # Colour and outline are resized apart: no paper comes back into the rim.
            small = part.convert("RGB").resize((w - 4, h - 4), Image.LANCZOS)
            small.putalpha(part.getchannel("A").resize((w - 4, h - 4), Image.BOX))
            sheet[y + 2:y + h - 2, x + 2:x + w - 2] = np.asarray(small)
    return Image.fromarray(dilate(sheet))


# --- pieces of a plant ---------------------------------------------------------------------

def bowl(plant, piece, centre, axis, turn, radius, cup, tone, wave=0.0, fine=(3, 11)):
    """A round flower: the painted front on a cupped disc with a wavy rim."""
    rings, sectors = ((fine[0], fine[1]), (2, 8), (1, 6))[plant.level]
    plant.disc(piece, centre, axis, turn, radius, cup, rings, sectors, tone, wave if plant.level < 2 else 0.0, share=0.6)


def stem(plant, path, r0, r1, tone=0.5):
    """A green stem that thins out; far away it is a triangle of the same width."""
    if plant.level:
        path = path[::2] if plant.level == 1 and len(path) > 3 else [path[0], path[-1]]
    stalk(plant, "stem", path, r0, r1, (5, 3, 3)[plant.level], tone, share=0.6)


def at(path, t):
    """The point of a path at `t` (0-1) and the way it goes there."""
    k = min(len(path) - 2, int(t * (len(path) - 1)))
    f = t * (len(path) - 1) - k
    return path[k] + (path[k + 1] - path[k]) * f, unit(path[k + 1] - path[k])


def spire(plant, piece, path, width, sides, turn, tone):
    """A spike of flowers: the painted spire on blades crossed along its stem."""
    for i in range(sides):
        side = around(turn + math.pi * i / sides)
        steps = (4, 2, 1)[plant.level]
        points = [at(path, t)[0] for t in np.linspace(0, 0.9999, steps + 1)]
        plant.strip(piece, points, [width] * (steps + 1), side, tone, share=0.6, normal=np.cross(side, UP), openness=0.9)


def bud(plant, piece, foot, way, length, width, turn, tone):
    """A closed bud: two crossed pictures of it, three from near."""
    way = unit(way)
    a, b = side_axes(way)
    for i in range((3, 2, 1)[plant.level]):
        ang = turn + math.pi * i / (3, 2, 1)[plant.level]
        side = a * math.cos(ang) + b * math.sin(ang)
        plant.strip(piece, [foot, foot + way * length], [width, width], side, tone, share=0.6,
                    normal=np.cross(side, way), openness=0.8)


# --- the ten species -----------------------------------------------------------------------

def poppy(plant, _):
    """Wheat edges: orange-red bowls on hairy stems, nodding buds, a rosette of lobed leaves."""
    rng = np.random.default_rng(101)
    level = plant.level
    heads = [(0.02, 0.03, 0.62, 0.066), (-0.17, -0.03, 0.51, 0.064), (0.17, -0.02, 0.53, 0.066), (-0.02, -0.14, 0.42, 0.062),
             (0.10, 0.16, 0.46, 0.056), (-0.13, 0.15, 0.57, 0.052)]
    for i, (x, y, z, r) in enumerate(heads):
        top = np.array([x, y, z])
        foot = around(i * GOLDEN) * 0.03
        axis = unit(UP + np.array([x * 2.6, y * 2.6 - 0.35, 0]))
        stem(plant, bend(foot, top - axis * 0.01, np.array([x, y, 0]) * -0.28, 5), 0.0050, 0.0036)
        cup = r * (0.75, 0.42, 0.62, 0.35, 0.8, 0.95)[i]
        # Two pairs of petals: the outer bowl is wider and flatter than the inner one.
        if level == 0:
            a, b = side_axes(axis)
            for k in range(4):
                ang = math.pi / 2 * k + i
                out = a * math.cos(ang) + b * math.sin(ang)
                plant.petal("poppy_petal", top - axis * 0.004, out, axis, r * 1.06, r * 2.1, 0.25 + cup / r * 0.35, cup / r * 0.35,
                            rng.random(), segments=3)
        bowl(plant, "poppy", top, axis, i * 1.3, r * (0.80, 1.0, 1.05)[level], cup * 0.8, rng.random(), 0.10)
    for i, (x, y, z) in enumerate([(-0.25, 0.04, 0.33), (0.25, 0.06, 0.38), (0.04, 0.22, 0.30)][:(3, 3, 1)[level]]):
        top = np.array([x, y, z])
        path = [around(i * 2.1) * 0.02, np.array([x * 0.45, y * 0.45, z * 0.72]), np.array([x * 0.80, y * 0.8, z * 1.10]),
                np.array([x, y, z * 1.06]), top]
        stem(plant, path, 0.0045, 0.0034)
        bud(plant, "poppy_bud", top + UP * 0.008, -UP + np.array([x, y, 0]) * 0.6, 0.062, 0.034, i, rng.random())
    for i in range((15, 9, 5)[level]):
        way = around(i * GOLDEN)
        length = rng.uniform(0.20, 0.31)
        leaf(plant, "poppy_leaf", way * 0.01 + UP * 0.004, way, length, length * (0.42, 0.46, 0.60)[level], rng.uniform(0.55, 1.25), 0.75,
             (4, 2, 1)[level], rng.random(), fold=(0.012, 0, 0)[level], share=0.4)


def yarrow(plant, _):
    """Dry banks: flat plates of cream-gold florets on stiff stems, feathery leaves."""
    rng = np.random.default_rng(102)
    level = plant.level
    for i, (x, y, z, r) in enumerate([(0.0, 0.0, 0.70, 0.105), (-0.18, 0.04, 0.58, 0.085), (0.20, -0.02, 0.55, 0.088),
                                      (0.05, -0.17, 0.46, 0.070), (-0.08, 0.18, 0.62, 0.075)]):
        top = np.array([x, y, z])
        path = bend(around(i * GOLDEN) * 0.03, top - UP * r * 0.75, np.array([x, y, 0]) * -0.12, 4)
        stem(plant, path, 0.0055, 0.0040)
        hub = path[-1]
        # A plate is five or six small ones that nearly touch, at slightly different heights.
        spots = [(0.0, 0.0, 0.56)] + [(math.cos(math.tau * k / 5 + i), math.sin(math.tau * k / 5 + i), 0.50) for k in range(5)]
        if level == 2:
            spots = [(0.0, 0.0, 1.12)]
        for k, (u, v, size) in enumerate(spots):
            out = np.array([u, v, 0.0])
            place = top + out * r * 0.66 + UP * (0.010 * (1 - abs(u) - abs(v)) + rng.uniform(-0.006, 0.006))
            if level < 2:
                plant.strip("stem", [hub, hub + (place - hub) * 0.5 - UP * r * 0.08, place - UP * 0.006][::(1, 2)[level]],
                            [0.006, 0.005, 0.004][::(1, 2)[level]], np.cross(UP, out + around(i) * 0.01), 0.5, normal=unit(out + UP))
            bowl(plant, "yarrow", place, unit(UP + out * 0.22), rng.uniform(0, 6), r * size, -r * size * 0.42, rng.random(), 0.0, (2, 9))
        for k in range((6, 3, 1)[level]):
            where, _ = at(path, 0.15 + 0.12 * k)
            way = around(k * GOLDEN + i)
            length = 0.15 - 0.012 * k
            leaf(plant, "yarrow_leaf", where, way, length, length * 0.42, 0.8, 0.5, (2, 1, 1)[level], rng.random())
    for i in range((14, 8, 4)[level]):
        way = around(i * GOLDEN + 0.6)
        length = rng.uniform(0.18, 0.27)
        leaf(plant, "yarrow_leaf", way * 0.02, way, length, length * (0.44, 0.5, 0.7)[level], rng.uniform(0.6, 1.4), 0.7,
             (3, 2, 1)[level], rng.random(), share=0.4)


def sage(plant, _):
    """Sunny slopes: many upright violet spikes over wrinkled leaves."""
    rng = np.random.default_rng(103)
    level = plant.level
    spikes = [(0.0, 0.0, 0.70), (-0.12, 0.03, 0.60), (0.12, -0.02, 0.62), (0.05, 0.12, 0.64), (-0.07, -0.11, 0.52),
              (0.20, 0.07, 0.50), (-0.21, -0.03, 0.47), (0.09, -0.15, 0.44), (-0.14, 0.15, 0.55)]
    for i, (x, y, z) in enumerate(spikes):
        path = bend(np.array([x, y, 0]) * 0.25, np.array([x, y, z]), np.array([x, y, 0]) * -0.10, 6)
        low = 0.36 if i % 3 else 0.30
        stem(plant, [at(path, t)[0] for t in np.linspace(0, low + 0.1, 4)], 0.0050, 0.0042)
        spike = [at(path, t)[0] for t in np.linspace(low, 0.9999, 5)]
        spire(plant, "sage", spike, 0.066 * (1.0, 1.05, 1.25)[level], (3, 2, 1)[level], i, rng.random())
        if level == 0:  # the open lips stand out all round, most of them low
            for k in range(4):
                where, way = at(spike, 0.06 + 0.17 * k)
                card(plant, "sage_whorl", where, unit(way * 0.8 + around(k * 2.2 + i) * 0.7), k + i, 0.072 - 0.007 * k, rng.random(), tall=0.045)
        for k in range((2, 1, 0)[level]):
            where, _ = at(path, 0.12 + 0.13 * k)
            for side in (0, math.pi):
                leaf(plant, "sage_leaf", where, around(side + k * 1.57 + i), 0.10, 0.055, 0.5, 0.6, (2, 1, 1)[level], rng.random())
    for i in range((22, 12, 6)[level]):
        way = around(i * GOLDEN)
        length = rng.uniform(0.13, 0.20)
        leaf(plant, "sage_leaf", way * rng.uniform(0.02, 0.12) + UP * 0.01, way, length, length * (0.62, 0.68, 0.9)[level],
             rng.uniform(0.4, 1.1), 0.7, (3, 2, 1)[level], rng.random(), fold=(0.012, 0, 0)[level], share=0.4)


def chicory(plant, _):
    """Roadsides: wiry zigzag branches with sky-blue stars that sit on them."""
    rng = np.random.default_rng(104)
    level = plant.level
    for i, (x, y, z) in enumerate([(0.02, 0.0, 1.00), (-0.24, 0.05, 0.84), (0.25, -0.05, 0.88), (0.06, 0.22, 0.76), (-0.06, -0.20, 0.70)]):
        foot, top = around(i * GOLDEN) * 0.03, np.array([x, y, z])
        path = [foot + (top - foot) * t + around(i + k * math.pi) * (0.018 if 0 < k < 6 else 0) for k, t in enumerate(np.linspace(0, 1, 7))]
        stem(plant, path, 0.0058, 0.0028)
        for k in range(5):
            t = 0.38 + 0.13 * k
            where, _ = at(path, t)
            way = around(k * GOLDEN + i * 1.1)
            reach = 0.17 * (1.25 - t) + 0.03
            tip = where + way * reach + UP * reach * 1.15
            if level < 2 or k % 2 == 0:
                stem(plant, [where, tip], 0.0034, 0.0022)
            face = unit(way + UP * 0.75 + np.array([0, -0.45, 0]))
            if k % 5 != 3:
                bowl(plant, "chicory", tip, face, rng.uniform(0, 6), 0.042 * rng.uniform(0.9, 1.1) * (1, 1, 1.12)[level], 0.010, rng.random(), 0.0, (2, 10))
            elif level < 2:
                bud(plant, "rust_leaf", tip, way + UP, 0.035, 0.013, k, rng.random())
            if level == 0:
                leaf(plant, "chicory_leaf", where, way, 0.075, 0.018, 0.8, 0.5, 1, rng.random())
                face = unit(-way + UP * 0.4 + np.array([0, -0.3, 0]))
                if k in (1, 2):
                    bowl(plant, "chicory", where + face * 0.012, face, rng.uniform(0, 6), 0.038, 0.009, rng.random(), 0.0, (2, 10))
        for k in range((4, 2, 1)[level]):
            where, _ = at(path, 0.10 + 0.08 * k)
            leaf(plant, "chicory_leaf", where, around(k * GOLDEN + i), 0.17 - 0.02 * k, 0.044 * (1, 1.2, 1.6)[level], 1.0, 0.6,
                 (3, 2, 1)[level], rng.random())
    for i in range((12, 7, 4)[level]):
        way = around(i * GOLDEN)
        length = rng.uniform(0.17, 0.26)
        leaf(plant, "chicory_leaf", way * 0.015, way, length, length * (0.27, 0.32, 0.45)[level], rng.uniform(0.3, 1.0), 0.6,
             (3, 2, 1)[level], rng.random(), share=0.4)


def hollyhock(plant, _):
    """By the doors nobody opens: tall stems with ruffled cups, buds at the top, broad leaves."""
    rng = np.random.default_rng(105)
    level = plant.level
    for i, (x, y, z) in enumerate([(-0.10, 0.02, 1.90), (0.18, -0.03, 1.62), (0.03, 0.17, 1.38)]):
        foot, top = np.array([x, y, 0]) * 0.45, np.array([x * 1.5, y * 1.5, z])
        path = bend(foot, top, around(i * 2.2) * 0.05, 8)
        stem(plant, path, 0.0135, 0.0055)
        blooms = (9, 8, 6)[i]
        for k in range(blooms):
            t = 0.36 + 0.42 * k / blooms
            where, _ = at(path, t)
            way = unit(around(k * GOLDEN + i) + np.array([0, -0.35, 0]))
            r = (0.082 - 0.030 * k / blooms) * rng.uniform(0.94, 1.08)
            face = unit(way + UP * 0.30)
            heart = where + way * (0.035 + r * 0.25)
            bowl(plant, "hollyhock", heart, face, rng.uniform(0, 6), r * (1, 1.02, 1.1)[level], r * 0.42, rng.random(), 0.13, (3, 12))
            if level == 0:
                bowl(plant, "hollyhock", heart + face * 0.010, face, rng.uniform(0, 6), r * 0.70, r * 0.50, rng.random(), 0.16, (2, 10))
                bud(plant, "hollyhock_bud", where, face, 0.05, 0.035, k, 0.3)
        for k in range((9, 6, 3)[level]):
            where, _ = at(path, 0.79 + 0.21 * k / (9, 6, 3)[level])
            way = around(k * GOLDEN)
            size = 0.062 - 0.0036 * k * (1, 1.5, 3)[level]
            bud(plant, "hollyhock_bud", where, way * 0.75 + UP, size * (1, 1, 1.3)[level], size * 0.68, k, rng.random())
        for k in range((7, 5, 3)[level]):
            t = 0.05 + 0.055 * k * (1, 1.4, 2.2)[level]
            where, _ = at(path, t)
            way = around(k * GOLDEN + i * 1.9 + 0.8)
            size = 0.24 * (1.12 - t * 1.6)
            tip = where + way * size * 0.55 + UP * size * 0.35
            if level < 2:
                stem(plant, [where, tip], 0.0050, 0.0036)
            leaf(plant, "hollyhock_leaf", tip - way * size * 0.10, way, size, size * 1.05, 0.25, 0.65, (3, 2, 1)[level], rng.random(),
                 fold=(0.022, 0, 0)[level], share=0.5, twist=rng.uniform(-0.3, 0.3))


def rust_daisy(plant, _):
    """Sandy, stony ground: a low mound of grey leaves under golden rays with a rust heart."""
    rng = np.random.default_rng(106)
    level = plant.level
    for i in range(11):
        way = around(i * GOLDEN)
        far = 0.20 * math.sqrt((i + 0.4) / 11)
        z = 0.44 - far * 0.75 + rng.uniform(-0.03, 0.03)
        top = way * far + UP * z
        axis = unit(UP * 1.1 + way * far * 3.0 + np.array([0, -0.35, 0]))
        stem(plant, bend(way * 0.03, top - axis * 0.012, way * -0.03, 4), 0.0042, 0.0032)
        if i in (6, 9):
            if level < 2:
                bud(plant, "rust_bud", top - axis * 0.02, axis, 0.050, 0.036, i, rng.random())
            continue
        r = 0.049 * rng.uniform(0.92, 1.10)
        if level < 2:
            a, b = side_axes(axis)
            rays = (15, 9)[level]
            for k in range(rays):
                ang = math.tau * k / rays + rng.uniform(-0.06, 0.06)
                out = a * math.cos(ang) + b * math.sin(ang)
                plant.petal("rust_ray", top + out * r * 0.20, out, axis, r * 0.86 * rng.uniform(0.9, 1.08), r * (0.44, 0.72)[level],
                            0.16, rng.uniform(-0.62, -0.38), rng.random(), segments=(2, 1)[level])
            bowl(plant, "rust_heart", top + axis * 0.013, axis, 0, r * 0.38, -0.016, rng.random(), 0.0, (3, 9))
        else:
            bowl(plant, "rust", top, axis, math.pi, r * 1.1, -0.006, rng.random())
    for i in range((46, 24, 11)[level]):
        way = around(i * GOLDEN)
        far = 0.13 * math.sqrt((i + 0.5) / (46, 24, 11)[level])
        length = rng.uniform(0.10, 0.17)
        leaf(plant, "rust_leaf", way * far + UP * rng.uniform(0.0, 0.10), way, length, length * (0.34, 0.42, 0.62)[level],
             rng.uniform(0.7, 1.7), 0.5, (2, 1, 1)[level], rng.random(), share=0.5)


def loosestrife(plant, _):
    """Stream banks: a sheaf of slender magenta spires, seen from afar where there is water."""
    rng = np.random.default_rng(107)
    level = plant.level
    for i in range(10):
        way = around(i * GOLDEN)
        far = 0.24 * math.sqrt(i / 10)
        z = 1.34 - far * 1.7 + rng.uniform(-0.10, 0.06)
        path = bend(way * far * 0.35, way * far + UP * z, way * -0.03, 6)
        low = rng.uniform(0.46, 0.54)
        stem(plant, [at(path, t)[0] for t in np.linspace(0, low + 0.08, 4)], 0.0064, 0.0050)
        spike = [at(path, t)[0] for t in np.linspace(low, 0.9999, 5)]
        spire(plant, "loose", spike, 0.082 * (1, 1.05, 1.25)[level], (3, 2, 1)[level], i, rng.random())
        for k in range((9, 0, 0)[level]):  # open flowers break the outline of the spire
            where, _ = at(spike, 0.03 + 0.065 * k)
            out = around(k * GOLDEN + i)
            card(plant, "loose_cluster", where + out * 0.022, unit(out + UP * 0.35), rng.uniform(-0.5, 0.5), 0.060 - 0.003 * k, rng.random())
        for k in range((6, 4, 1)[level]):
            where, _ = at(path, 0.10 + 0.07 * k * (1, 1.5, 2)[level])
            for side in (0, math.pi):
                leaf(plant, "loose_leaf", where, around(side + k * 1.57 + i), 0.155 - 0.012 * k, 0.034 * (1, 1.2, 2.0)[level], 0.8, 0.6,
                     (2, 1, 1)[level], rng.random())


def buttercup(plant, _):
    """Wet grass: a low spreading clump of glossy yellow cups."""
    rng = np.random.default_rng(108)
    level = plant.level
    for i in range(12):
        way = around(i * GOLDEN + 0.4)
        far = 0.24 * math.sqrt((i + 0.3) / 12)
        top = way * far + UP * (0.35 - far * 0.55 + rng.uniform(-0.04, 0.03))
        axis = unit(UP + way * far * 2.2 + np.array([0, -0.3, 0]))
        stem(plant, bend(way * far * 0.4, top, way * -0.02, 4), 0.0034, 0.0026)
        if i in (7, 10):
            if level < 2:
                ball(plant, "butter", top, 0.011, (3, 2)[level], (6, 4)[level], 0.4)
            continue
        r = 0.033 * rng.uniform(0.92, 1.12)
        bowl(plant, "butter", top, axis, rng.uniform(0, 6), r * (1, 1.02, 1.12)[level], r * rng.uniform(0.40, 0.75), rng.random(), 0.06, (3, 10))
    for i in range((30, 17, 8)[level]):
        way = around(i * GOLDEN)
        far = 0.20 * math.sqrt((i + 0.5) / (30, 17, 8)[level])
        size = rng.uniform(0.09, 0.14)
        root = way * far * 0.7
        lift = rng.uniform(0.02, 0.14)
        if level == 0:
            stem(plant, [root * 0.6, root + UP * lift], 0.0024, 0.0020)
        leaf(plant, "butter_leaf", root + UP * lift, way, size, size * (1.0, 1.05, 1.25)[level], rng.uniform(0.2, 0.7), 0.6,
             (2, 1, 1)[level], rng.random(), fold=(0.010, 0, 0)[level], share=0.5, twist=rng.uniform(-0.3, 0.3))


def bell(plant, mouth_way, top, length, tone):
    """A hanging bell: the painted one on a real bell, its front and its back."""
    way = unit(mouth_way)
    a, b = side_axes(way)
    sides = (10, 7, 5)[plant.level]
    # (how far down the picture, half width of the bell there as a share of its length)
    rows = [(0.02, 0.03), (0.22, 0.11), (0.34, 0.24), (0.62, 0.30), (0.82, 0.37), (0.98, 0.50)]
    rows = (rows, [rows[1], rows[2], rows[4], rows[5]], [rows[1], rows[2], rows[5]])[plant.level]
    points, normals, uvs = [], [], []
    for down, half in rows:
        row, nrow, urow = [], [], []
        for j in range(sides + 1):
            ang = math.tau * j / sides
            out = a * math.cos(ang) + b * math.sin(ang)
            row.append(top + way * length * down + out * length * half)
            nrow.append(unit(out - way * 0.25))
            urow.append((0.5 + 0.92 * half * math.cos(ang), 1.0 - down))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid("bell", points, normals, uvs, tone, 0.65, openness=0.95)


def bellflower(plant, _):
    """The shade of oaks: arching stems with lilac bells all on one side."""
    rng = np.random.default_rng(109)
    level = plant.level
    for i, (ang, z, reach) in enumerate([(0.3, 0.78, 0.36), (2.5, 0.72, 0.34), (4.3, 0.62, 0.30), (5.4, 0.50, 0.24)]):
        way = around(ang)
        foot = way * 0.03
        path = [foot + way * reach * (t ** 2.2) + UP * z * math.sin(math.pi / 2 * min(1.0, t * 1.18)) ** 0.9 - UP * z * 0.16 * max(0, t - 0.75) * 4 * t
                for t in np.linspace(0, 1, 9)]
        stem(plant, path if level < 2 else path[::4], 0.0052, 0.0026)
        for k in range(7):
            t = 0.52 + 0.075 * k
            where, _ = at(path, min(0.999, t))
            out = unit(way + np.cross(UP, way) * (0.9 if k % 2 else -0.9))
            hang = where + out * 0.020 - UP * 0.006
            if level == 0:
                stem(plant, [where, hang], 0.0020, 0.0018)
            size = 0.078 - 0.0065 * k
            bell(plant, -UP + out * 0.30, hang, size * (1, 1, 1.1)[level], rng.random())
        for k in range((5, 3, 1)[level]):
            where, _ = at(path, 0.06 + 0.09 * k)
            size = 0.11 - 0.012 * k
            leaf(plant, "bell_leaf", where, around(k * GOLDEN + i), size, size * 0.85, 0.5, 0.7, (2, 1, 1)[level], rng.random())
    for i in range((14, 8, 5)[level]):
        way = around(i * GOLDEN + 1)
        size = rng.uniform(0.11, 0.16)
        leaf(plant, "bell_leaf", way * 0.03 + UP * rng.uniform(0.01, 0.06), way, size, size * (0.85, 0.9, 1.1)[level], rng.uniform(0.3, 0.9), 0.6,
             (2, 2, 1)[level], rng.random(), fold=(0.010, 0, 0)[level], share=0.5)


def thyme(plant, _):
    """Bare rock and thin soil: a cushion of tiny leaves covered in pink heads."""
    rng = np.random.default_rng(110)
    level = plant.level

    def rise(x, y):
        r = math.hypot(x / 0.36, y / 0.29)
        return 0.105 * max(0.0, 1 - r * r) * (1 + 0.25 * math.sin(x * 21 + 1) * math.cos(y * 17))

    count = (34, 19, 9)[level]
    for i in range(count):
        way = around(i * GOLDEN)
        far = math.sqrt((i + 0.4) / count)
        x, y = way[0] * 0.33 * far, way[1] * 0.26 * far
        size = rng.uniform(0.13, 0.18) * (1, 1.25, 1.75)[level]
        root = np.array([x, y, max(0.0, rise(x, y) - 0.035)]) - way * size * 0.3
        leaf(plant, "thyme_mat" if i % 3 else "thyme_sprig", root, way, size, size * (1.0 if i % 3 else 0.55), rng.uniform(0.25, 0.8) + 0.5 * (1 - far),
             0.45, (2, 1, 1)[level], rng.random(), share=0.15, twist=rng.uniform(-0.5, 0.5))
    count = (62, 40, 20)[level]
    for i in range(count):
        way = around(i * GOLDEN + 0.9)
        far = math.sqrt((i + 0.5) / count)
        x, y = way[0] * 0.33 * far, way[1] * 0.265 * far
        where = np.array([x, y, rise(x, y) + rng.uniform(0.028, 0.055)])
        r = rng.uniform(0.024, 0.034) * (1, 1.2, 1.6)[level]
        bowl(plant, "thyme_head", where, unit(UP + way * far * 0.9), rng.uniform(0, 6), r, -r * 0.7, rng.random(), 0.0, (2, 7))


PLANTS = {
    "poppy_field_a": (poppy, 0.65),
    "yarrow_gold_a": (yarrow, 0.72),
    "sage_meadow_a": (sage, 0.70),
    "chicory_a": (chicory, 1.05),
    "hollyhock_a": (hollyhock, 1.95),
    "daisy_rust_a": (rust_daisy, 0.48),
    "loosestrife_a": (loosestrife, 1.35),
    "buttercup_a": (buttercup, 0.38),
    "bellflower_shade_a": (bellflower, 0.80),
    "thyme_creeping_a": (thyme, 0.16),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    atlas().save(OUT / "textures/tree_hollow_plains_meadow_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
