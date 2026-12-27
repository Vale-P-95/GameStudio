"""Rocks of the Eight Vales, after the plate eight-vales-1-rocce-terreni: blue-grey slate split in
leaning leaves, the same rock broken in heavy blocks, slides of rubble, way stones, river cobbles
and the dry wall of the rice terraces (src/levels/eight_vales/rice_banks.gd).

Usage: python make_vales_rocks.py <out_dir> <name> [--seed N] [--kind slate|blocks|scree|stone|cobble|
drystone|boulder]
slate, blocks and scree keep the size, levels of detail and vertex colour data of make_cliff.py
(CliffDressing, storybook_cliff.gdshader). stone and cobble take the place of rock_field_a/b in a
scatter: two levels, a grey tint of about 0.66 in the vertex colour for storybook_stone.gdshader.
drystone has the same tint and three levels.
boulder makes one of the big stones of the streams (vale_rock_walls/boulder_<seed>.glb, seeds 0-5,
GorgeWalls): the box and the triangles of the one it replaces, the vertex colours of
gorge_rock.gdshader; the engine makes its lighter levels on import.
"""

import argparse
import sys
from pathlib import Path

import bpy
import bmesh  # it exists only once bpy is loaded
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import make_cliff as cliff  # noqa: E402

STEP = 0.055  # side of the squares a face is sculpted on (m)


def cells(rng, across, along, wide, tall):
    """The broken pieces of a face: which piece each point is in, how far it is from the nearest
    joint (m) and where the middle of its piece lies. Pieces differ much in size."""
    low_a, low_b = across.min() - wide, along.min() - tall
    span_a, span_b = np.ptp(across) + 2 * wide, np.ptp(along) + 2 * tall
    count = int(span_a * span_b / (wide * tall)) + 2
    at = np.column_stack([low_a + rng.random(count) * span_a, low_b + rng.random(count) * span_b])
    grow = rng.uniform(0.0, 0.55, count)
    a, b = across.ravel(), along.ravel()
    far = np.empty((count, a.size), np.float32)
    for i in range(count):
        # Straight-sided pieces: a mix of the round and of the squared distance.
        da, db = np.abs(a - at[i, 0]) / wide, np.abs(b - at[i, 1]) / tall
        far[i] = 0.55 * np.hypot(da, db) + 0.45 * np.maximum(da, db) - grow[i]
    order = np.partition(far, 1, axis=0)
    piece = far.argmin(0).reshape(across.shape)
    gap = ((order[1] - order[0]) * min(wide, tall) * 0.5).reshape(across.shape)
    return piece, gap, at


def broken(rng, x, z, tilt, wide, tall, stand, shingle):
    """Relief, tone, joints and a random number per piece of one layer of broken pieces.
    `tilt`: lean of the pieces (radians); `shingle`: how much each one rises to one side, as the
    leaves of slate that lie one on the other."""
    bend, fine = cliff.waves(rng, 0.9), cliff.waves(rng, 3.6)
    across = x * np.cos(tilt) + z * np.sin(tilt) + 0.16 * bend(x, z) + 0.035 * fine(x, z)
    along = -x * np.sin(tilt) + z * np.cos(tilt) + 0.16 * bend(z, x + 5) + 0.035 * fine(z, x)
    piece, gap, at = cells(rng, across, along, wide, tall)
    count = len(at)
    out = rng.uniform(-stand, stand, count)[piece]
    out += rng.normal(shingle, 0.10, count)[piece] * (across - at[piece, 0])
    out += rng.normal(0.0, 0.07, count)[piece] * (along - at[piece, 1])
    return out, rng.random(count)[piece], gap, rng.random(count)[piece]


def sculpted(seed, blocky):
    """A face of the vale. Slate: long leaning leaves that lie one on the other. Blocky: the same
    rock broken across in heavy blocks, stepping back, with ledges that hold turf."""
    rng = np.random.default_rng(seed)
    half = cliff.WIDTH / 2
    x, z = np.meshgrid(np.arange(-half, half + STEP / 2, STEP),
                       np.arange(cliff.FOOT, 5.0 + STEP / 2, STEP))
    if blocky:
        shape = broken(rng, x, z, rng.uniform(-0.20, -0.08), 1.75, 1.05, 0.42, 0.06)
        flakes = broken(rng, x, z, rng.uniform(0.15, 0.3), 0.75, 0.42, 0.10, 0.05)
    else:
        lean = rng.uniform(0.42, 0.58)
        shape = broken(rng, x, z, lean, 0.95, 3.4, 0.30, 0.26)
        flakes = broken(rng, x, z, lean + 0.06, 0.42, 1.5, 0.07, 0.16)
    out, tone, gap, number = shape
    thin, thin_tone, thin_gap, thin_number = flakes
    # Half of the big pieces are whole, the others are splintered.
    split = cliff.smooth(0.42, 0.58, number)
    out = out + thin * split
    joint = np.maximum(1 - cliff.smooth(0.0, 0.085, gap),
                       (1 - cliff.smooth(0.0, 0.045, thin_gap)) * split * 0.6)
    chips = cliff.waves(rng, 7.0)(x, z) * (1 - cliff.smooth(0.05, 0.35, gap))
    out += 0.05 * chips - 0.20 * joint
    out += 0.75 * cliff.waves(rng, 0.55)(x, z * 0.5) + 0.03 * cliff.waves(rng, 4.0)(x, z)
    out -= (0.30 if blocky else 0.20) * np.maximum(z, 0)
    if blocky:
        # Two ledges, each at its own height along the wall.
        for level in (rng.uniform(0.8, 1.6), rng.uniform(2.6, 3.4)):
            line = level + 0.55 * cliff.waves(rng, 0.8)(x, x * 0) + (tone - 0.5) * 0.7
            out -= rng.uniform(0.35, 0.6) * cliff.smooth(line - 0.05, line + 0.12, z)
    for axis in (0, 1):  # a step between two pieces takes two squares, or its edge is a saw
        out = 0.5 * out + 0.25 * (np.roll(out, 1, axis) + np.roll(out, -1, axis))
    out -= 2.2 * cliff.smooth(0.72, 1.0, np.abs(x) / half)
    crest = 0.45 * cliff.waves(rng, 1.3)(x, x * 0) + (tone - 0.5) * 0.4
    height = z + crest * cliff.smooth(2.6, 5.0, z)
    points = np.stack([x, -out, np.maximum(height, cliff.FOOT)], axis=-1)
    colour = np.stack([tone * 0.65 + thin_tone * 0.35, joint, thin_number], axis=-1)
    # The top runs back into the hill as broken ground, not as a smooth sheet.
    ways = np.array([0.12, 0.3, 0.55, 0.85, 1.2, 1.6, 2.1, 2.6, 3.0])
    deep, row = np.meshgrid(ways, x[0], indexing="ij")
    rough, rough_tone, rough_gap, rough_number = broken(rng, row, deep, 0.4, 0.9, 0.7, 0.14, 0.0)
    back = np.repeat(points[-1:], len(ways), axis=0)
    back[..., 1] += deep
    back[..., 2] += rough * cliff.smooth(0.0, 0.5, deep) - 0.14 * deep
    paint = np.stack([rough_tone, 1 - cliff.smooth(0.0, 0.06, rough_gap), rough_number], axis=-1)
    points, colour = np.concatenate([points, back]), np.concatenate([colour, paint])
    rows, cols = points.shape[:2]
    index = np.arange(rows * cols).reshape(rows, cols)
    quads = np.stack([index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]], -1)
    return points.reshape(-1, 3), quads.reshape(-1, 4), colour.reshape(-1, 3)


def shard(rng, size, flat, detail):
    """An angular stone: the hull of a few points on a squared ball, with worn edges. `size` is
    its three half sides, `flat` how plate-like, `detail` 0-2 how finely its faces are worn."""
    corners = np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
    corners *= rng.uniform(0.55, 1.0, (8, 3))
    knocks = rng.uniform(-0.75, 0.75, (6, 3))
    knocks[np.arange(6), np.arange(6) % 3] = np.where(np.arange(6) < 3, 1, -1)
    points = np.concatenate([corners, knocks]) * [1.0, rng.uniform(0.6, 0.95), flat] * size
    form = bmesh.new()
    for point in points:
        form.verts.new(point)
    hull = bmesh.ops.convex_hull(form, input=form.verts)
    loose = {v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(form, geom=list(loose), context="VERTS")
    bmesh.ops.dissolve_limit(form, angle_limit=0.22, verts=form.verts, edges=form.edges)
    if detail:
        bmesh.ops.bevel(form, geom=form.edges[:], offset=size * 0.05, segments=1,
                        affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(form, faces=form.faces)
    if detail > 1:
        bmesh.ops.subdivide_edges(form, edges=form.edges[:], cuts=2, use_grid_fill=True)
        bmesh.ops.triangulate(form, faces=form.faces)
    form.verts.index_update()
    points = np.array([v.co[:] for v in form.verts])
    faces = np.array([[v.index for v in f.verts] for f in form.faces])
    form.free()
    groove = np.zeros(len(points))
    if detail > 1:
        # One crack across, and the leaves of the slate seen on the sides.
        way = rng.normal(0, 1, 3) * [1, 1, 0.3]
        way /= np.linalg.norm(way)
        wander = cliff.waves(rng, 2.0 / size)
        off = np.abs(points @ way + 0.10 * size * wander(points[:, 2], points[:, 0])) / size
        groove = 1 - cliff.smooth(0.0, 0.07, off)
        leaf = cliff.waves(rng, 9.0 / size)(points[:, 2] * 1.6, points[:, 0] * 0.15)
        points = points * (1 + 0.022 * leaf - 0.06 * groove)[:, None]
    colour = np.stack([np.full(len(points), rng.random()), groove * 0.8,
                       np.full(len(points), rng.random())], -1)
    return points, faces, colour


def joined(parts):
    """One piece from many: points, faces and colours."""
    points, faces, colours, count = [], [], [], 0
    for p, f, c in parts:
        points.append(p)
        faces.append(f + count)
        colours.append(c)
        count += len(p)
    return np.concatenate(points), np.concatenate(faces), np.concatenate(colours)


def turned(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def tipped(points, tip, turn):
    c, s = np.cos(tip), np.sin(tip)
    return turned(points @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), turn)


def rubble(seed, level):
    """A slide of slate as it falls: slabs that lean on the wall, blocks in the middle, gravel that
    ran further out at the foot (-Y)."""
    rng = np.random.default_rng(seed)
    parts = []
    for i in range(6):
        p, f, c = shard(rng, rng.uniform(0.5, 0.85), rng.uniform(0.22, 0.34), 2 if level == 0 else 1)
        p = tipped(p, rng.uniform(0.25, 0.8), rng.uniform(-0.7, 0.7))
        parts.append((p + [-1.6 + i * 0.68 + rng.uniform(-0.2, 0.2), rng.uniform(0.35, 1.0),
                           rng.uniform(0.12, 0.42)], f, c))
    for i in range(84):
        share = i / 84
        size = 0.40 * (1 - share) ** 1.7 + 0.07
        if (level == 2 and size < 0.17) or (level == 1 and size < 0.10):
            continue
        p, f, c = shard(rng, size, rng.uniform(0.35, 0.7), 1 if level == 0 and size > 0.12 else 0)
        p = tipped(p, rng.uniform(-0.4, 0.4), rng.uniform(0, 6.28))
        far = -0.75 + (0.9 + 1.5 * share) * rng.random() ** 0.8
        lift = 0.34 * cliff.smooth(0.9, -0.75, far)
        parts.append((p + [np.clip(rng.normal(0, 1.0), -2.1, 2.1), -far, lift + size * 0.15], f, c))
    return joined(parts)


def fitted(points, low, high):
    """Stretched to the box of the piece it takes the place of."""
    a, b = points.min(0), points.max(0)
    return (points - a) / (b - a) * (np.array(high) - low) + low


def tint(data):
    """Tint of about 0.66, bluer or warmer from stone to stone, darker in the cracks (the scatter
    shader multiplies its paint by it)."""
    grey = (0.54 + 0.26 * data[:, 2]) * (1 - 0.45 * data[:, 1])
    warm = np.where(data[:, 0] > 0.7, 0.10, -0.03)
    return grey[:, None] * np.stack([1 + warm, 1 + warm * 0.35, 1 - warm], -1)


def way_stone(seed):
    """A block of slate that frost split from the rock, its splinters beside it: the size of
    rock_field_a."""
    rng = np.random.default_rng(seed)
    p, f, c = shard(rng, 0.78, 0.72, 2)
    parts = [(tipped(p, 0.22, 0.4) + [0, 0, 0.26], f, c)]
    for size, x, y in ((0.40, 0.62, -0.34), (0.30, -0.66, 0.30), (0.17, 0.25, -0.62),
                       (0.13, -0.42, -0.52), (0.10, 0.86, 0.22)):
        p, f, c = shard(rng, size, 0.5, 1)
        parts.append((tipped(p, rng.uniform(-0.3, 0.3), rng.uniform(0, 6)) + [x, y, size * 0.2], f, c))
    points, faces, data = joined(parts)
    return fitted(points, [-0.93, -0.71, -0.1], [0.99, 0.7, 0.82]), faces, tint(data)


def cobbles(seed):
    """Stones a river rolled round, lying side by side in many sizes: the size of rock_field_a."""
    rng = np.random.default_rng(seed)
    laid, parts = [], []
    for want in [0.40, 0.31, 0.27, 0.23] + [0.17] * 5 + [0.11] * 8:
        for _ in range(200):
            size = want * rng.uniform(0.85, 1.15)
            x, y = rng.uniform(-0.8, 0.8), rng.uniform(-0.58, 0.58)
            if (x / 0.95) ** 2 + (y / 0.72) ** 2 > 1:
                continue
            if all(np.hypot(x - a, y - b) > 0.86 * (size + r) for a, b, r in laid):
                break
        else:
            continue
        laid.append((x, y, size))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3 if size > 0.2 else 2, radius=1.0)
        ball = bpy.context.object
        points = np.array([v.co[:] for v in ball.data.vertices])
        faces = np.array([p.vertices[:] for p in ball.data.polygons])
        bpy.data.objects.remove(ball)
        lump = cliff.waves(rng, 1.5)
        points *= (1 + 0.13 * lump(points[:, 0] + points[:, 2], points[:, 1]))[:, None]
        points *= np.array([1.0, rng.uniform(0.62, 0.9), rng.uniform(0.42, 0.62)]) * size
        points = tipped(points, rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28)) + [x, y, size * 0.2]
        data = np.repeat([[rng.random(), 0.0, rng.random()]], len(points), 0)
        parts.append((points, faces, tint(data)))
    points, faces, colours = joined(parts)
    return fitted(points, [-0.93, -0.72, -0.1], [0.99, 0.72, 0.42]), faces, colours


WALL = (1.24, 1.30, 0.30)  # a piece of terrace wall: length, height and how far its foot stands out


def drystone(seed, level):
    """A piece of the dry wall that holds a rice terrace: courses of fitted stones that lean on the
    earth, flat capstones on top. It looks along -Y, its foot at the origin."""
    rng = np.random.default_rng(seed)
    length, tall, foot = WALL
    sway = cliff.waves(rng, 2.6)
    parts, top = [], tall

    def lay(at, wide, low, high, out):
        middle = (low + high) / 2
        box = np.array([[a, b, c] for c in (0, 1) for b in (0, 1) for a in (0, 1)], float)
        box = (box - [0.5, 0, 0.5]) * [wide - 0.004, 0.22, high - low - 0.004]
        # No stone is a brick: its corners are worn, one side is lower, it lies a little askew.
        box *= 1 - rng.uniform(0.0, 0.03 if level == 2 else 0.10, (8, 3)) * [1, 0, 1]
        box[:, 1] += rng.uniform(0, 0.03, 8)
        skew = rng.normal(0, 0.06)
        box[:, 2] += box[:, 0] * skew
        course = 0.030 * sway(at + wide / 2, middle * 2)
        lean = foot * (tall - middle) / tall
        box += [at + wide / 2, -lean - out, middle + course]
        parts.append(built(box, rng, level))

    while top > 0.0:
        cap = top == tall
        thick = rng.uniform(0.09, 0.13) if cap else rng.choice([rng.uniform(0.08, 0.13),
                                                                 rng.uniform(0.17, 0.29)])
        at = -length / 2 - rng.uniform(0.0, 0.10)
        while at < length / 2 - 0.04:
            wide = rng.uniform(0.30, 0.62) if cap else rng.uniform(0.11, 0.24) + 0.30 * rng.random() ** 2
            out = rng.uniform(0.0, 0.06) + (0.05 if cap else 0.0)
            if thick > 0.16 and rng.random() < 0.40:  # two thin stones beside a thick one
                cut = top - thick * rng.uniform(0.35, 0.65)
                lay(at, wide, top - thick, cut, out)
                lay(at, wide * rng.uniform(0.8, 1.0), cut, top, rng.uniform(0.0, 0.06))
            else:
                lay(at, wide, top - thick, top, out)
            at += wide
        top -= thick
    points, faces, data = joined(parts)
    return points, faces, tint(data)


def built(box, rng, level):
    """One stone of a wall from its eight corners; what the earth hides is left out."""
    sides = [(0, 1, 5, 4), (4, 5, 7, 6), (2, 0, 4, 6), (1, 3, 7, 5), (0, 2, 3, 1)]
    if level == 2:
        sides = sides[:2]
    form = bmesh.new()
    corners = [form.verts.new(p) for p in box]
    for side in sides:
        form.faces.new([corners[i] for i in side])
    if level == 0:
        front = [e for e in form.edges if not e.is_boundary]
        bmesh.ops.bevel(form, geom=front, offset=0.017, segments=1, affect="EDGES",
                        clamp_overlap=True)
    bmesh.ops.triangulate(form, faces=form.faces)
    form.verts.index_update()
    points = np.array([v.co[:] for v in form.verts])
    faces = np.array([[v.index for v in f.verts] for f in form.faces])
    form.free()
    data = np.repeat([[rng.random(), 0.0, rng.random()]], len(points), 0)
    return points, faces, data


# Box (x, up, z) and triangles of the boulders in the game: collisions and places follow them.
BOULDERS = [
    ((-1.217, -0.715, -0.688), (1.136, 0.491, 0.767), 3520),
    ((-1.085, -0.521, -0.644), (1.054, 0.699, 0.536), 2852),
    ((-1.132, -0.678, -1.012), (0.862, 0.687, 1.048), 3976),
    ((-1.067, -0.517, -0.825), (0.896, 0.651, 0.598), 2916),
    ((-1.137, -0.702, -0.855), (0.861, 0.727, 1.021), 3892),
    ((-0.939, -0.748, -0.705), (0.825, 0.771, 0.769), 2984),
]


def unit(ways):
    return ways / np.linalg.norm(ways, axis=-1, keepdims=True)


def boulder(seed):
    """A big stone frost has split along the grain of the slate: a few leaning slabs, each broken off
    at its own height by flat planes, with open clefts between them, chipped edges and a mat of moss
    where rain and leaves stay, on what looks up."""
    rng = np.random.default_rng(900 + seed)
    low, high, _ = BOULDERS[seed]
    low, high = np.array([low[0], -high[2], low[1]]), np.array([high[0], -low[2], high[1]])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1.0)
    ball = bpy.context.object
    ways = unit(np.array([v.co[:] for v in ball.data.vertices]))
    faces = np.array([p.vertices[:] for p in ball.data.polygons])
    bpy.data.objects.remove(ball)
    # The grain: nearly upright leaves, cut across by one or two joints.
    turn = rng.uniform(0, 3.14)
    grain = unit(np.array([np.cos(turn), np.sin(turn), rng.uniform(0.25, 0.5)]))
    cross = unit(np.array([-np.sin(turn), np.cos(turn), rng.uniform(-0.35, 0.35)]))
    leaves = np.sort(rng.uniform(-0.12, 0.12, 2) + rng.choice([-1, 1]) * np.array([-0.16, 0.44]))
    joints = rng.uniform(-0.45, 0.45, len(leaves) + 1)
    bend, chip = cliff.waves(rng, 1.6), cliff.waves(rng, 9.0)
    grit = cliff.waves(rng, 21.0)
    # Every block is broken off by planes of its own, close to those of the whole stone.
    sides = unit(np.concatenate([
        rng.normal(size=(9, 3)) * [1, 1, 0.45], [[0, 0, 1], [0.35, 0.1, 1], [-0.2, 0.4, -1]]]))
    sides[:6, :2] = np.column_stack([np.cos(np.arange(6) * 1.047 + turn),
                                     np.sin(np.arange(6) * 1.047 + turn)])
    sides = unit(sides)
    reach = rng.uniform(0.70, 0.86, len(sides))
    blocks = 2 * (len(leaves) + 1)
    own = np.stack([unit(sides + rng.normal(0, 0.075, sides.shape)) for _ in range(blocks)])
    off = reach + rng.normal(0, 0.040, (blocks, len(sides)))

    def cut(points):
        """Which block a point is in and how far it is from the nearest cleft."""
        a = points @ grain + 0.05 * bend(points[:, 2], points[:, 0])
        b = points @ cross + 0.05 * bend(points[:, 0], points[:, 2] + 4)
        leaf = np.searchsorted(leaves, a)
        cleft = np.abs(a[:, None] - leaves).min(1)
        joint = np.abs(b - joints[leaf])
        return leaf * 2 + (b > joints[leaf]), cleft, joint

    def field(points):
        block, cleft, joint = cut(points)
        away = off[block] - np.einsum("nsk,nk->ns", own[block], points)
        first = np.partition(away, 1, axis=1)
        edge = first[:, 1] - first[:, 0]
        flank = points[:, 0] * 0.7 + points[:, 1] * 0.7
        worn = 0.5 + 0.5 * chip(flank, points[:, 2])
        # The river and the rain have taken the corners off.
        round_off = 0.95 - np.linalg.norm(points, axis=1)
        value = np.minimum(first[:, 0], round_off)
        value -= (0.012 + 0.055 * worn) * (1 - cliff.smooth(0.0, 0.13, edge))
        value -= 0.095 * (1 - cliff.smooth(0.0, 0.050, cleft))
        value -= 0.050 * (1 - cliff.smooth(0.0, 0.035, joint))
        return value + 0.010 * chip(points[:, 2], flank) + 0.004 * grit(flank, points[:, 2] * 2)

    inside, outside = np.full(len(ways), 0.05), np.full(len(ways), 1.8)
    for _ in range(16):
        middle = (inside + outside) / 2
        solid = field(ways * middle[:, None]) > 0
        inside, outside = np.where(solid, middle, inside), np.where(solid, outside, middle)
    points = ways * inside[:, None]
    block, cleft, joint = cut(points)
    a, b, c = (points[faces[:, i]] for i in range(3))
    flat = np.cross(b - a, c - a)
    normal = np.zeros_like(points)
    for i in range(3):
        np.add.at(normal, faces[:, i], flat)
    normal = unit(normal)
    tone = 0.25 + 0.55 * rng.random(blocks)[block]
    groove = np.maximum(1 - cliff.smooth(0.0, 0.07, cleft),
                        0.8 * (1 - cliff.smooth(0.0, 0.05, joint)))
    # Moss holds on the tops and creeps along the clefts; the steep faces stay bare.
    patchy = cliff.waves(rng, 3.2)(points[:, 0], points[:, 1])
    moss = cliff.smooth(0.55, 0.98, normal[:, 2] + 0.22 * patchy) * 0.9
    moss = np.maximum(moss, 0.55 * groove * cliff.smooth(0.0, 0.5, normal[:, 2]))
    points = points + normal * (0.030 * moss * (1 + 0.6 * grit(points[:, 0], points[:, 1])))[:, None]
    return fitted(points, low, high), faces, np.stack([tone, groove * 0.9, moss], -1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--kind", default="slate", choices=(
        "slate", "blocks", "scree", "stone", "cobble", "drystone", "boulder"))
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # Triangles of each level, close to those of the pieces replaced.
    budgets = {"slate": (8600, 2600, 640), "blocks": (8600, 2600, 640), "scree": (6000, 1800, 420),
               "stone": (2600, 320), "cobble": (2200, 320),
               "drystone": (2200, 520, 130), "boulder": (BOULDERS[args.seed % 6][2],)}[args.kind]
    for level, budget in enumerate(budgets):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = args.name if args.kind == "boulder" else f"{args.name}_LOD{level}"
        if args.kind in ("scree", "drystone"):
            made = (rubble if args.kind == "scree" else drystone)(args.seed, level)
        elif args.kind in ("slate", "blocks"):
            made = sculpted(args.seed, args.kind == "blocks")
        elif args.kind == "boulder":
            made = boulder(args.seed)
        else:
            made = (way_stone if args.kind == "stone" else cobbles)(args.seed)
        item = cliff.add_mesh(name, *made)
        item.data.calc_loop_triangles()
        if budget < len(item.data.loop_triangles):
            thin = item.modifiers.new("thin", "DECIMATE")
            thin.ratio = budget / len(item.data.loop_triangles)
            bpy.ops.object.modifier_apply(modifier=thin.name)
        soft = {"cobble": 1.2, "slate": 0.45, "blocks": 0.45, "drystone": 1.2}
        bpy.ops.object.shade_smooth_by_angle(angle=soft.get(args.kind, 0.6))
        if args.kind in ("drystone", "boulder"):  # flat faces and round edges, not cushions
            item.modifiers.new("flat", "WEIGHTED_NORMAL").keep_sharp = True
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        item.data.calc_loop_triangles()
        print("made", name, len(item.data.loop_triangles), "tris")


if __name__ == "__main__":
    main()
