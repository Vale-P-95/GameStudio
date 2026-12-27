"""Rocks of the Hollow Plains, after the plate hollow-plains-1-rocce-terreni: beds of ochre and
rust sandstone, a face with a hollow under its lip, debris, broken outcrops, crusted blocks.

Usage: python make_strata.py <out_dir> <name> [--seed N]
           [--kind face|overhang|scree|pile|crust|block|crag|chip]
Every piece keeps the box of the one it stands for: the faces that of make_cliff.py, block, crust
and crag those of boulder_a, _b and _c, the pile the plan of boulder_b (it is taller). Faces and
debris carry the data channels of storybook_cliff.gdshader in the vertex colour (R tone, G
cavity, B bed); the loose rocks carry the tint that storybook_stone.gdshader multiplies by its
paint. A loose rock is sculpted as a field of distances (pieces of beds, split and chipped),
turned into a mesh and thinned.
"""

import argparse
import sys
from pathlib import Path

import bpy
import bmesh  # noqa: I001 - it exists only once bpy is loaded
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
import make_cliff as cliff  # noqa: E402

smooth = cliff.smooth
#: Triangles of each level of detail of a wall. The other kinds are built at their size.
TRIANGLES = {"face": (9000, 2650, 630), "overhang": (9800, 2880, 690)}
FRONT = 1.12      # how far a face may come out (m)
CREAM, OCHRE, RUST = 0.02, 0.42, 1.0
#: Tints of the scatter shader.
PALE, WARM, RED = np.array([0.82, 0.70, 0.50]), np.array([0.47, 0.28, 0.155]), np.array([0.29, 0.11, 0.055])
CRUST, CRUST_WORN = np.array([0.74, 0.19, 0.012]), np.array([0.86, 0.40, 0.08])


def broken(rng, near, far, low=-6.0, high=6.0):
    """A line of straight pieces between random points in -1..1: the plan of a broken edge."""
    knots = [low]
    while knots[-1] < high:
        knots.append(knots[-1] + rng.uniform(near, far))
    values = rng.uniform(-1, 1, len(knots))
    return lambda a: np.interp(a, knots, values)


def bed_list(rng):
    """Thickness, stand, tone and hardness of the beds, from the foot up. Massive beds of a
    metre, packets of thin plates and everything between, never in turn."""
    beds, level, last = [], cliff.FOOT, ""
    while level < 5.05:
        kind = str(rng.choice([k for k in ("massive", "middle", "plates", "soft") if k != last]))
        last = kind
        if kind == "massive":
            made = [(rng.uniform(0.85, 1.3), rng.uniform(0.25, 0.55), rng.choice([CREAM, OCHRE]))]
        elif kind == "middle":
            made = [(rng.uniform(0.28, 0.6), rng.uniform(0.0, 0.4), rng.choice([CREAM, OCHRE, RUST]))]
        elif kind == "plates":
            made = [(rng.uniform(0.08, 0.17), rng.uniform(-0.18, 0.34), rng.choice([CREAM, OCHRE, RUST]))
                    for _ in range(rng.integers(3, 6))]
        else:
            made = [(rng.uniform(0.18, 0.5), rng.uniform(-0.38, -0.12), RUST)]
        beds += made
        level += sum(bed[0] for bed in made)
    return beds


def borders(rng, beds, xs):
    """Heights of the bed planes at every x: beds swell, thin out and some end in a wedge."""
    thick = []
    for tall, *_ in beds:
        swell = 1 + 0.30 * cliff.waves(rng, 0.45)(xs, 0 * xs)
        if rng.random() < 0.4 and tall < 0.9:
            end, way = rng.uniform(-2.5, 2.5), rng.choice([-1, 1])
            swell = swell * (0.05 + 0.95 * smooth(-0.4, 2.4, (xs - end) * way))
        thick.append(np.maximum(tall * swell, 0.012))
    planes = np.concatenate([np.zeros((1, len(xs))), np.cumsum(thick, axis=0)])
    return cliff.FOOT + planes * (5.35 - cliff.FOOT) / planes[-1]


def hollow_beds(rng):
    """The beds of the overhang: thin broken ones where the recess is worn into them, three thick
    ones over it, which hold and make the lip."""
    def some(low, high, top, tones):
        made = []
        while low < top:
            made.append((rng.uniform(*high), rng.uniform(-0.1, 0.35), rng.choice(tones)))
            low += made[-1][0]
        return made
    beds = some(cliff.FOOT, (0.25, 0.7), 0.0, [CREAM, OCHRE])
    level = cliff.FOOT + sum(bed[0] for bed in beds)
    while level < 2.95:
        thin = rng.random() < 0.55
        for _ in range(rng.integers(2, 4) if thin else 1):
            tall = rng.uniform(0.07, 0.15) if thin else rng.uniform(0.24, 0.46)
            beds.append((tall, rng.uniform(-0.1, 0.3), rng.choice([CREAM, OCHRE, RUST])))
            level += tall
    beds += [(0.34, 0.2, OCHRE), (0.13, -0.1, RUST), (0.50, 0.4, CREAM), (0.10, 0.0, RUST), (0.36, 0.3, CREAM)]
    level += 1.43
    return beds + some(level, (0.09, 0.32), 5.05, [CREAM, OCHRE, RUST])


def hollow(rng, x, z, out, colour):
    """The first, smooth overhang; `recess` has taken its place in the faces. A thick round lip over a deep, shaded recess, steep on one side
    and open on the other. The floor of the recess comes forward as it goes down, like the ground
    that will lie in it."""
    roof = np.interp(x, [-2.9, -2.4, -1.9, -1.2, -0.2, 1.1, 2.2, 3.0, 3.6],
                     [0.0, 1.0, 2.15, 2.75, 3.15, 3.35, 3.15, 2.9, 2.5])
    roof = roof + 0.13 * broken(rng, 0.25, 0.8)(x)
    ragged = 0.22 * broken(rng, 0.2, 0.7)(z)
    within = smooth(-2.9, -2.1, x + ragged) * smooth(3.5, 2.7, x + ragged)
    # The roof climbs back in steps: the broken edges of the beds that make it.
    below, under = roof - z, 0
    for down, share in ((0.0, 0.36), (0.20, 0.24), (0.42, 0.22), (0.70, 0.18)):
        under = under + share * smooth(0.0, 0.07, below - down - 0.09 * broken(rng, 0.3, 1.1)(x))
    under = under * within
    deep = under * (1 - 0.62 * smooth(0.9, 3.4, roof - z))
    up = np.clip((z - roof) / 1.6, 0, 1)
    lip = np.where(z > roof, np.sqrt(np.clip(1 - (2 * up - 0.75) ** 2 / 1.5625, 0, 1)), 0)
    lip = lip * smooth(-3.2, -0.8, x) * smooth(3.9, 3.0, x)
    # The beds run on inside the recess, but worn smooth.
    out = out * (1 - 0.45 * under) - 2.05 * deep + 1.35 * lip
    colour[..., 0] = np.maximum(colour[..., 0], 0.85 * under)
    colour[..., 1] = np.maximum(colour[..., 1], 0.32 * under + 0.36 * smooth(0.45, 0.95, deep))
    return out


def recess(rng, x, z, planes, owner, out, colour):
    """The overhang of the plate: a thick broken lip over a deep recess. The beds run on inside:
    each of them ends at its own depth, so the roof climbs back in steps, the back wall is made
    of ledges, and the floor comes forward as it goes down, like the ground that will lie in it."""
    xs = x[0]
    for i in range(len(planes) - 1):
        rows = owner == i
        level, tall = (planes[i] + planes[i + 1]) / 2, (planes[i + 1] - planes[i]).mean()
        roof = np.interp(xs, [-2.9, -2.4, -1.9, -1.2, -0.2, 1.1, 2.2, 3.0, 3.6],
                         [0.6, 1.5, 2.2, 2.75, 3.1, 3.3, 3.1, 2.8, 2.3]) + 0.16 * broken(rng, 0.25, 0.8)(xs)
        below = roof - level
        # Pieces of the bed between its joints, each broken off at its own depth.
        joints = np.cumsum(rng.choice([0.35, 0.8, 1.6], 24, p=[0.3, 0.3, 0.4]) * rng.uniform(0.7, 1.5, 24)) - 5.2
        lean = rng.uniform(-0.8, 0.8) * (z[rows] - z[rows].mean(axis=0))  # no joint is upright
        line = xs + lean
        piece = np.searchsorted(joints, line)
        push, turn = rng.uniform(-0.26, 0.24, 25)[piece], rng.uniform(-0.22, 0.22, 25)[piece]
        middle = np.concatenate([[-5.3], (joints[1:] + joints[:-1]) / 2, [8]])[piece]
        seam = 1 - smooth(0.02, 0.09, np.abs(line[..., None] - joints).min(-1)) * rng.uniform(0.3, 1)
        left, right = -2.55 + rng.uniform(-0.28, 0.28), 3.05 + rng.uniform(-0.30, 0.25)
        within = smooth(left, left + 0.14, xs) * smooth(right, right - 0.30, xs)
        # Deep in the middle, less towards the jambs.
        bay = 0.66 + 0.34 * smooth(left, left + 0.7, xs) * smooth(right, right - 1.3, xs)
        deep = np.interp(below, [0, 0.12, 0.45, 0.9, 1.4, 1.9, 2.7, 3.6, 5.0],
                         [1.20, 1.60, 1.95, 2.30, 2.40, 2.15, 1.40, 0.70, 0.40])
        soft = 0.20 if tall < 0.16 else 0.0
        back = 0.80 - deep * bay - soft + push + turn * (xs - middle) - 0.09 * seam + 0.05 * broken(rng, 0.08, 0.3)(xs)
        inside = within * smooth(0.0, 0.05, below)
        # The lip: thick beds with pieces broken off their edge.
        over = smooth(-1.45, -1.25, below) * smooth(0.03, 0.0, below) * smooth(-3.1, -2.1, xs) * smooth(3.7, 3.0, xs)
        jut = 0.86 - 0.32 * smooth(-0.5, -1.4, below) - 1.4 * soft + 0.75 * np.minimum(push, 0.12) + 0.6 * turn * (xs - middle)
        jut = jut - 0.09 * seam + 0.09 * broken(rng, 0.10, 0.45)(xs)
        bite = smooth(0.55, 0.62, 0.5 + 0.5 * broken(rng, 0.3, 0.9)(xs)) * rng.uniform(0.10, 0.34)
        now = out[rows]
        # What the bed has of its own (worn edges, joints) stays, over its new line.
        own = np.clip(now - now.max(axis=0), -0.20, 0)
        now = now + (jut - bite + own - now) * over
        now = now + (back + own - now) * inside
        out[rows] = now
        dark = inside * (0.20 + 0.75 * smooth(0.85, 2.0, deep * bay + soft - push) + 0.22 * seam)
        colour[rows, :, 0] = np.maximum(colour[rows, :, 0], 0.55 * inside + 0.35 * inside * (piece % 3 == 0))
        colour[rows, :, 1] = np.maximum(colour[rows, :, 1] * (1 - 0.35 * inside), np.maximum(dark, 0.7 * seam * over))
    return out


def fallen(rng, points, colours, columns):
    """The blocks that broke off the lip, on the ledges of the floor of the recess at several
    heights: wherever the ground meets the wall, some of them lie on it."""
    front = points.reshape(-1, columns, 3)
    parts = [(points, None, colours)]
    spots = [(-1.7, 0.55, 0.40), (-0.75, 0.95, 0.56), (0.45, 0.70, 0.66), (1.65, 1.0, 0.50), (2.4, 0.5, 0.36),
             (-1.1, 1.45, 0.40), (0.25, 1.55, 0.48), (1.15, 1.5, 0.30), (-0.2, 0.25, 0.44), (1.9, 0.2, 0.52)]
    spots += [(rng.uniform(-2.1, 2.6), rng.uniform(0.15, 1.7), rng.uniform(0.07, 0.20)) for _ in range(26)]
    for x, z, size in spots:
        column = front[:, np.argmin(np.abs(front[0, :, 0] - x))]
        # The outermost rock under the block is the ledge that carries it.
        column = column[(column[:, 2] < z + 0.02) & (column[:, 2] > z - 0.45)]
        column = column[column[:, 1] < column[:, 1].min() + 0.07]
        ledge = column[np.argmax(column[:, 2])]
        if size > 0.25:
            block = split_block(rng, np.zeros(3), (size * 1.7, size * 1.25, size * rng.uniform(0.6, 1.0)),
                                corners=5, rough=1.0)
            p, f, _ = thinned(*carved([block], ([-size * 1.2] * 3, [size * 1.2] * 3), size / 14), 150)
            p = turned(p, rng.uniform(0, 6.28), rng.normal(0, 0.30))
        else:
            p, f = shard(rng, size, 0.6, 9)
        at = [x, ledge[1] + size * (0.55 if z < 1.2 else 0.85), ledge[2] + size * 0.20]
        dark = 0.10 + 0.45 * smooth(0.1, -0.8, p[:, 2] / size)
        tone = float(rng.choice([CREAM, OCHRE, OCHRE, RUST]))
        parts.append((p + at, f, np.stack([np.full(len(p), tone), dark, np.full(len(p), rng.random())], -1)))
    return parts


def facets(rng, x, z):
    """Broken planes: every patch of the wall leans its own way, as sandstone breaks."""
    count = 130
    seeds = np.stack([rng.uniform(-4.3, 4.3, count), rng.uniform(cliff.FOOT, 5.3, count)], -1)
    lift = rng.uniform(-0.10, 0.10, count)
    lean, tip = rng.uniform(-0.24, 0.24, (2, count))
    spot = np.stack([x, z], -1)
    near, mine = np.full(x.shape, np.inf), np.zeros(x.shape, int)
    for i, at in enumerate(seeds):
        far = np.hypot((spot[..., 0] - at[0]) * 0.75, (spot[..., 1] - at[1]) * 1.25)
        mine = np.where(far < near, i, mine)
        near = np.minimum(far, near)
    return lift[mine] + lean[mine] * (x - seeds[mine, 0]) + tip[mine] * (z - seeds[mine, 1])


def face(seed, over=False):
    """Vertices, faces and colours of a rock face at full detail."""
    rng = np.random.default_rng(seed)
    beds = hollow_beds(rng) if over else bed_list(rng)
    xs = np.arange(-cliff.WIDTH / 2, cliff.WIDTH / 2 + 0.03, 0.06)
    planes = borders(rng, beds, xs)
    big, middle, small = cliff.waves(rng, 0.55), cliff.waves(rng, 2.0), cliff.waves(rng, 7.0)
    rows_z, rows_out, rows_tone, rows_dark, rows_bed = [], [], [], [], []
    for i, (tall, stand, tone) in enumerate(beds):
        low, high = planes[i], planes[i + 1]
        count = max(4, int(tall / 0.05))
        ups = np.concatenate([[0.01], np.linspace(0.08, 0.92, count), [0.99]])
        edge, chips = broken(rng, 0.5, 2.2), broken(rng, 0.12, 0.45)
        plan = stand + 0.24 * edge(xs) + 0.05 * chips(xs)
        # Its own joints, far apart: the pieces between them stand at different depths.
        own = np.sort(rng.uniform(-4, 4, rng.integers(0, 3)))
        for at in own:
            plan = plan + rng.uniform(-0.28, 0.28) * smooth(-0.04, 0.04, xs - at)
        bed_id, laminae = rng.random(), rng.uniform(0.25, 0.8, 2)
        for up in ups:
            z = low + (high - low) * up
            near = np.minimum(up, 1 - up) * (high - low)
            worn = 0.17 * (1 - smooth(0, 0.14, near)) * np.maximum(0.15, 0.6 + 0.9 * chips(xs + 3))
            if tall > 0.55:  # a massive bed shows faint planes inside
                worn = worn + sum(0.05 * (1 - smooth(0, 0.05, np.abs(up - at) * tall)) for at in laminae)
            crack = sum((1 - smooth(0, 0.05, np.abs(xs - at - (up - 0.5) * tall * 0.4))) for at in own) \
                if len(own) else 0 * xs
            rows_z.append(z)
            rows_out.append(plan - worn - 0.16 * crack)
            rows_tone.append(np.full(len(xs), tone) + 0.10 * middle(xs, z))
            rows_dark.append(np.maximum(0.75 * (1 - smooth(0, 0.05, up * (high - low))), 0.8 * crack))
            rows_bed.append(np.full(len(xs), bed_id))
    z, out = np.array(rows_z), np.array(rows_out)
    x = np.tile(xs, (len(z), 1))
    colour = np.stack([rows_tone, rows_dark, rows_bed], -1)
    # Breaks that run aslant through many beds: one side stands forward of the other.
    for _ in range(6):
        at, slant = rng.uniform(-3.2, 3.2), rng.choice([-1, 1]) * rng.uniform(0.15, 0.75)
        mid, tall = rng.uniform(0, 4.5), rng.uniform(0.9, 2.2)
        wander = broken(rng, 0.25, 0.7)
        side = x - at - slant * (z - mid) - 0.14 * wander(z)
        reach = smooth(tall, tall * 0.7, np.abs(z - mid))
        fades = smooth(rng.uniform(1.4, 3.0), 0.2, np.abs(side))
        out += rng.choice([-1, 1]) * rng.uniform(0.18, 0.5) * reach * smooth(-0.04, 0.04, side) * fades
        crack = (1 - smooth(0, 0.07, np.abs(side))) * reach
        out -= 0.24 * crack
        colour[..., 1] = np.maximum(colour[..., 1], crack)
    # Notches: a piece of some beds has fallen out, between two slanting breaks.
    owner = np.concatenate([[i] * (max(4, int(b[0] / 0.05)) + 2) for i, b in enumerate(beds)])
    for _ in range(3):
        first = rng.integers(1, len(beds) - 2)
        gone = (owner >= first) & (owner <= first + rng.integers(0, 4))
        at, wide = rng.uniform(-2.8, 2.8), rng.uniform(0.5, 1.2)
        left = x - (at - wide / 2) - rng.uniform(-0.5, 0.5) * (z - z[gone].mean())
        right = (at + wide / 2) - x - rng.uniform(-0.5, 0.5) * (z - z[gone].mean())
        hole = smooth(-0.04, 0.05, np.minimum(left, right)) * gone[:, None]
        out -= hole * (rng.uniform(0.35, 0.75) + 0.25 * (x - at) * rng.choice([-1, 1]))
        colour[..., 1] = np.maximum(colour[..., 1], 0.30 * hole)
        colour[..., 0] = np.maximum(colour[..., 0], 0.7 * hole)
    out += facets(rng, x, z)
    out += 0.60 * big(x, z * 0.4) + 0.05 * middle(x, z) + 0.018 * small(x, z)
    out -= 0.16 * np.maximum(z, 0)                                # the wall leans back
    if over:
        out = recess(rng, x, z, planes, owner, out, colour)
    out -= 2.2 * smooth(0.72, 1.0, np.abs(x) / (cliff.WIDTH / 2))  # the ends turn into the hill
    out = np.where(out > FRONT - 0.3, FRONT - 0.3 * np.exp(-(out - FRONT + 0.3) / 0.3), out)
    # The cap has slumped a little: it sinks and leans out on one side of a break.
    way, at = rng.choice([-1, 1]), rng.uniform(-0.6, 0.8)
    slump = smooth(at - 0.06, at + 0.06, x * way) * smooth(3.7, 4.3, z)
    height = z - (0.16 + 0.05 * (x * way - at)) * slump + 0.14 * big(x * 0.8, z * 0.2) * smooth(0, 2, z + 1)
    points = np.stack([x, -out, height], axis=-1)
    points[-1, :, 1] = np.minimum(points[-1, :, 1], 2.75)
    top, paint = cap(rng, points[-1], colour[-1])
    points, colour = np.concatenate([points, top]), np.concatenate([colour, paint])
    faces, columns = sheet(*points.shape[:2]), points.shape[1]
    points, colour = points.reshape(-1, 3), np.clip(colour, 0, 1).reshape(-1, 3)
    if over:
        wall, *blocks = fallen(rng, points, colour, columns)
        return joined([(wall[0], halved(faces), wall[2]), *blocks])
    return points, faces, colour


def cap(rng, rim, tone):
    """The top, back into the hill: worn plates split by cracks, as in the pavement of the plate."""
    ways = np.linspace(0.08, 3.0, 26)
    seeds = np.stack([rng.uniform(-4.3, 4.3, 16), rng.uniform(-0.3, 3.3, 16)], -1)
    lift = rng.uniform(-0.09, 0.09, 16)
    lean = rng.uniform(-0.06, 0.06, 16)
    lines, paints = [], []
    for way in ways:
        spot = np.stack([rim[:, 0], np.full(len(rim), way)], -1)
        far = np.linalg.norm((spot[:, None] - seeds) * [0.8, 1.2], axis=-1)
        order = np.argsort(far, axis=1)
        mine = order[:, 0]
        gap = np.take_along_axis(far, order[:, 1:2], 1)[:, 0] - far.min(axis=1)
        crack = 1 - smooth(0.0, 0.10, gap)
        line = rim.copy()
        line[:, 1] += way
        line[:, 2] += -0.10 * way + (lift[mine] + lean[mine] * (rim[:, 0] - seeds[mine, 0])
                                     - 0.10 * crack) * smooth(0, 0.3, way)
        lines.append(line)
        paints.append(np.stack([0.5 * tone[:, 0] + 0.5 * (lift[mine] > 0.02), 0.85 * crack, tone[:, 2]], -1))
    return np.array(lines), np.array(paints)


def sheet(rows, cols, closed=False):
    """Quads of a grid of points; `closed`: the last column joins the first."""
    index = np.arange(rows * cols).reshape(rows, cols)
    if closed:
        index = np.concatenate([index, index[:, :1]], axis=1)
    return np.stack([index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]], -1).reshape(-1, 4)


def halved(quads):
    """Quads as triangles."""
    return np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])


def joined(parts):
    points, faces, colours, count = [], [], [], 0
    for p, f, c in parts:
        points.append(p)
        faces += (np.asarray(f) + count).tolist()
        colours.append(c)
        count += len(p)
    return np.concatenate(points), faces, np.concatenate(colours)


def turned(points, angle, tip=0.0):
    c, s, a, b = np.cos(angle), np.sin(angle), np.cos(tip), np.sin(tip)
    points = points @ np.array([[1, 0, 0], [0, a, b], [0, -b, a]])
    return points @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def split_block(rng, at, size, yaw=0.0, tip=0.0, dark=False, corners=6, rough=1.0, bites=0):
    """A piece of a bed as a distance field: parallel top and bottom, sides broken along uneven
    joints and split into laminae, corners knocked off, `bites` flakes broken out of its rims. Returns distance and height inside the
    piece (-0.5..0.5) for points of the world, with its reach."""
    wide, deep, thick = size
    ways = (np.arange(corners) + rng.uniform(-0.34, 0.34, corners)) * 2 * np.pi / corners
    stand = rng.uniform(0.80, 1.0, corners)
    lean = rng.uniform(-0.22, 0.22, corners)
    # Laminae: thin beds that stand out or have worn back.
    cuts = np.sort(rng.uniform(-0.42, 0.42, 1 + int(thick / 0.09)))
    steps = rng.uniform(-0.035, 0.02, len(cuts) + 1) * rough
    count = 20
    seeds = rng.uniform(-0.55, 0.55, (count, 3)) * [wide, deep, thick]
    lift = rng.uniform(-1, 1, count) * 0.013 * rough
    slant = rng.uniform(-1, 1, (count, 3)) * 0.17 * rough
    chips = []
    for _ in range(4):
        way, low = rng.uniform(0, 6.28), rng.uniform(0.3, 1.0)
        chips.append((np.array([np.cos(way), np.sin(way), low]) / np.hypot(1, low), rng.uniform(0.86, 1.02)))
    flake_way, flake_at = rng.uniform(0, 6.28), rng.uniform(-0.1, 0.3) * wide
    grain, reach = cliff.waves(rng, 26.0), min(wide, deep) / 2

    def field(world):
        p = turned(turned(world - at, -yaw), 0.0, -tip)
        flat, up = p[:, :2] / [wide / 2, deep / 2], p[:, 2] / thick
        side = np.max([(flat @ [np.cos(w), np.sin(w)] - far) * reach + tilt * p[:, 2]
                       for w, far, tilt in zip(ways, stand, lean)], axis=0)
        out = np.maximum(side, np.abs(p[:, 2]) - thick / 2)
        close = np.abs(out) < 0.11 * max(1.0, rough)  # the rest needs no detail
        p, flat, side = p[close], flat[close], side[close]
        near, mine = np.full(len(p), np.inf), np.zeros(len(p), int)
        for i, seed in enumerate(seeds):
            far = (((p - seed) * [1.0, 1.0, 2.2]) ** 2).sum(1)
            mine = np.where(far < near, i, mine)
            near = np.minimum(near, far)
        plane = lift[mine] + ((p - seeds[mine]) * slant[mine]).sum(1)
        side = side - steps[np.searchsorted(cuts, up[close])] - plane
        flake = 0.10 * thick * smooth(-0.01, 0.01, p[:, 0] * np.cos(flake_way)
                                      + p[:, 1] * np.sin(flake_way) - flake_at)
        top = p[:, 2] - thick / 2 + flake - 0.35 * plane
        chip = np.max([(np.column_stack([flat, 2 * up[close]]) @ way
                        - far * (np.hypot(way[0], way[1]) * 0.88 + way[2])) * min(reach, thick)
                       for way, far in chips], axis=0)
        fine = np.max([side, top, -p[:, 2] - thick / 2 + 0.2 * plane, chip], axis=0)
        out[close] = fine + 0.004 * grain(p[:, 0] + p[:, 2], p[:, 1] - p[:, 2])
        return out, up

    # A flake leaves a hollow with flat sides: a cube, turned at random, taken out of the rim.
    flakes = []
    for _ in range(bites):
        way, size = rng.uniform(0, 6.28), rng.uniform(0.35, 1.0) ** 2 * min(0.16, 0.55 * thick + 0.035)
        reachable = [far / np.cos(way - w) for w, far in zip(ways, stand) if np.cos(way - w) > 0.2]
        rim = np.array([np.cos(way) * wide / 2, np.sin(way) * deep / 2]) * min(reachable)
        axes, _ = np.linalg.qr(rng.normal(0, 1, (3, 3)))
        flakes.append((np.array([*rim, thick / 2 * rng.choice([1, 1, 1, -1])]), size, axes))
    chipless = field

    def bitten(world):
        out, up = chipless(world)
        p = turned(turned(world - at, -yaw), 0.0, -tip)
        for spot, size, axes in flakes:
            near = np.abs(p - spot).max(1) < 2 * size
            bite = size * 0.75 - np.abs((p[near] - spot) @ axes).max(1)
            out[near] = np.maximum(out[near], bite)
        return out, up
    if bites:
        field = bitten

    # From afar only the prism is left.
    nexts, rims = np.roll(ways, -1), np.roll(stand, -1)
    turn = np.sin(nexts - ways)
    ring = np.stack([(stand * np.sin(nexts) - rims * np.sin(ways)) / turn,
                     (rims * np.cos(ways) - stand * np.cos(nexts)) / turn], -1) * [wide / 2, deep / 2]
    ends = [np.column_stack([ring * grow, np.full(corners, up * thick)]) for up, grow in ((0.5, 0.97), (-0.5, 1.0))]
    prism = [turned(turned(end, 0.0, tip), yaw) + at for end in ends]
    return field, at, 0.62 * np.hypot(np.hypot(wide, deep), thick) + 0.05, dark, prism


def carved(blocks, box, voxel=0.0125):
    """The mesh of all the blocks together, as one field of distances."""
    low = np.array(box[0]) - 3 * voxel
    counts = np.ceil((np.array(box[1]) + 3 * voxel - low) / voxel).astype(int) + 1
    axes = [low[i] + np.arange(counts[i]) * voxel for i in range(3)]
    values = np.full(counts, 3 * voxel, np.float32)
    for field, at, reach, *_ in blocks:
        cut = tuple(slice(max(0, int((at[i] - reach - low[i]) / voxel)),
                          max(1, int((at[i] + reach - low[i]) / voxel) + 2)) for i in range(3))
        spots = np.stack(np.meshgrid(*[axes[i][cut[i]] for i in range(3)], indexing="ij"), -1)
        if spots.size:
            there = field(spots.reshape(-1, 3))[0].reshape(spots.shape[:3])
            values[cut] = np.minimum(values[cut], there)
    # The box of the piece is part of the field: the plan stays that of the boulder it replaces.
    spots = np.meshgrid(*axes, indexing="ij")
    for i in range(3):
        values = np.maximum(values, np.maximum(box[0][i] - spots[i], spots[i] - box[1][i]))
    return netted(values, low, voxel)


def netted(values, low, voxel):
    """The zero surface of a grid of distances (surface nets): one point in every cell that the
    surface crosses, one quad around every crossed edge."""
    size = np.array(values.shape) - 1
    corner = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    inside = values < 0
    count = sum(inside[i:size[0] + i, j:size[1] + j, k:size[2] + k].astype(int) for i, j, k in corner)
    cells = np.argwhere((count > 0) & (count < 8))
    index = np.full(size, -1)
    index[tuple(cells.T)] = np.arange(len(cells))
    total, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(corner[a] - corner[b]).sum() == 1:
                va, vb = (values[tuple((cells + corner[c]).T)] for c in (a, b))
                on = (va < 0) != (vb < 0)
                share = np.where(on, va / np.where(on, va - vb, 1), 0)[:, None]
                total += (corner[a] + share * (corner[b] - corner[a])) * on[:, None]
                hits += on
    points = (cells + total / hits[:, None]) * voxel + low
    quads = []
    for axis in range(3):
        u, v = np.eye(3, dtype=int)[(axis + 1) % 3], np.eye(3, dtype=int)[(axis + 2) % 3]
        here = np.moveaxis(inside, axis, 0)
        at = np.argwhere(here[:-1] != here[1:])
        at = np.insert(at[:, 1:], axis, at[:, 0], axis=1)
        at = at[((at > 0) & (at < size))[:, [(axis + 1) % 3, (axis + 2) % 3]].all(1)]
        ring = np.stack([index[tuple((at - x).T)] for x in (u + v, v, 0 * u, u)], -1)
        out = inside[tuple(at.T)]
        quads.append(np.where(out[:, None], ring, ring[:, ::-1]))
    return whole(points, np.concatenate(quads))


def whole(points, quads):
    """Without the crumbs that hang loose in the air."""
    group = np.arange(len(points))
    while True:
        low = group[quads].min(1)
        next_group = group.copy()
        np.minimum.at(next_group, quads, low[:, None])
        next_group = next_group[next_group]
        if (next_group == group).all():
            break
        group = next_group
    keep = np.bincount(group, minlength=len(points))[group] > 0.02 * len(points)
    index = np.cumsum(keep) - 1
    return points[keep], index[quads[keep[quads[:, 0]]]]


def thinned(points, faces, count):
    """The same shape in `count` triangles. The points are split along the sharp edges, so that
    every plane keeps its own tint; the last list is their normals."""
    item = cliff.add_mesh("thin", points, np.asarray(faces), np.zeros((len(points), 3)))
    for again in range(8):
        if again:  # where pieces touch the thinning stops early: weld what is close
            shape = bmesh.new()
            shape.from_mesh(item.data)
            bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=0.008 * again)
            shape.to_mesh(item.data)
            shape.free()
        item.data.calc_loop_triangles()
        share = count / len(item.data.loop_triangles)
        if share > 0.95:
            break
        thin = item.modifiers.new("thin", "DECIMATE")
        thin.ratio = share
        bpy.ops.object.modifier_apply(modifier=thin.name)
    bpy.ops.object.shade_smooth_by_angle(angle=0.50)
    mesh = item.data
    mesh.calc_loop_triangles()
    normal = np.array([n.vector[:] for n in mesh.corner_normals])
    owner = np.array([c.vertex_index for c in mesh.loops])
    place = np.array([v.co[:] for v in mesh.vertices])
    corners = np.array([t.loops[:] for t in mesh.loop_triangles])
    keys = np.column_stack([owner, normal.round(2)])
    _, first, same = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    bpy.data.objects.remove(item)
    return place[owner[first]], same.reshape(-1)[corners], normal[first]


def painted(points, normals, blocks):
    """Tint of every point: pale where it looks up, ochre on the broken sides with the bands of
    the beds, rust underneath and in the soft beds, dark where two pieces meet."""
    best, tint = np.full(len(points), np.inf), np.zeros((len(points), 3))
    open_air = np.full(len(points), np.inf)
    for field, _, _, dark, _ in blocks:
        away, up = field(points)
        side = RED * 1.25 if dark else WARM
        shade = smooth(0.30, -0.45, up)[:, None]
        bands = 0.92 + 0.22 * np.sin(up * 15 + 3 * up * up)[:, None]
        body = (side * (1 - shade) + (side * 0.45 + RED * 0.55) * shade) * bands
        light = smooth(0.40, 0.75, normals[:, 2])[:, None]
        body = body * (1 - light) + (PALE * (0.80 if dark else 1.0)) * light
        below = smooth(-0.25, -0.7, normals[:, 2])[:, None]
        body = body * (1 - below) + RED * 0.8 * below
        mine = away < best
        tint[mine], best = body[mine], np.minimum(best, away)
        open_air = np.minimum(open_air, field(points + normals * 0.07)[0])
    return tint * (0.45 + 0.55 * smooth(-0.01, 0.055, open_air))[:, None]


def prisms(blocks, box):
    """The blocks as plain prisms, for the level that is only seen from afar."""
    points, faces, normals = [], [], []
    for *_, (top, foot) in blocks:
        for i in range(len(top)):
            j = (i + 1) % len(top)
            way = np.cross(foot[j] - foot[i], top[i] - foot[i])
            faces += [[len(points) + k for k in tri] for tri in ((0, 1, 2), (0, 2, 3))]
            points += [foot[i], foot[j], top[j], top[i]]
            normals += [way / np.linalg.norm(way)] * 4
        for ring, sense in ((top, 1), (foot, -1)):
            faces += [[len(points) + k for k in (0, i, i + 1)[::sense]] for i in range(1, len(ring) - 1)]
            points += list(ring)
            normals += [np.array([0, 0, sense])] * len(ring)
    return np.clip(points, *box), np.array(faces), np.array(normals, float)


def lichen(rng, points, faces, centre, size, count, far=False, single=False):
    """One crust of orange lichen: a thin skin of its own that follows the rock, with a ragged
    edge no vertex colour could draw. `single`: one lobed patch, whole inside, that thins out and
    breaks up only along its margin, as in the plate."""
    tree = BVHTree.FromPolygons(points.tolist(), np.asarray(faces).tolist())
    patch, ragged, inner, gaps = (cliff.waves(rng, s) for s in (4.0, 27.0, 40.0, 21.0))
    step, half = 0.09 if far else 0.020, 1.5 * max(size)
    line = np.arange(-half, half, step)
    spots, index = [], {}
    level = tree.ray_cast(Vector((*centre, 3.0)), Vector((0, 0, -1)))[0].z
    for i, x in enumerate(line):
        for j, y in enumerate(line):
            hit, normal, _, _ = tree.ray_cast(Vector((centre[0] + x, centre[1] + y, 3.0)), Vector((0, 0, -1)))
            if hit is not None and normal.z > 0.4 and hit.z > level - 0.10:
                edge = 1 - np.hypot(x / size[0], y / size[1]) + 0.60 * patch(x, y) + 0.42 * ragged(x, y)
                if single:
                    turn = np.arctan2(y / size[1], x / size[0])
                    lobes = 0.20 * np.sin(2 * turn + 0.6) + 0.17 * np.sin(3 * turn + 2.1) + 0.12 * np.sin(5 * turn)
                    edge = 1 + lobes - np.hypot(x / size[0], y / size[1]) + 0.16 * patch(x, y)
                    # Crumbs and gaps only where it thins out.
                    loose = 1 - smooth(0.20, 0.62, edge)
                    edge += loose * (0.62 * ragged(x, y) - 0.55 * smooth(0.0, 0.6, gaps(x, y)) + rng.uniform(-0.22, 0.22) * (not far))
                else:
                    edge = min(edge, 1.35 - 2.4 * gaps(x, y)) + rng.uniform(-0.2, 0.2) * (not far)  # grainy, bare stone shows through
                index[i, j] = len(spots)
                spots.append([*hit, edge, x, y])
    spots, corners, tris = np.array(spots), [], []

    def cross(a, b):
        return a + (b - a) * a[3] / (a[3] - b[3])
    for (i, j), a in index.items():
        cell = [(i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if any(c not in index for c in cell):
            continue
        ring = spots[[a] + [index[c] for c in cell]]
        if np.ptp(ring[:, 2]) > (0.03 if single and not far else 0.16):
            continue
        for tri in (ring[[0, 1, 2]], ring[[0, 2, 3]]):
            kept = []
            for k in range(3):
                p, q = tri[k], tri[(k + 1) % 3]
                if p[3] > 0:
                    kept.append(p)
                if (p[3] > 0) != (q[3] > 0):
                    kept.append(cross(p, q))
            for k in range(1, len(kept) - 1):
                tris.append([len(corners), len(corners) + 1, len(corners) + 2])
                corners += [kept[0], kept[k], kept[k + 1]]
    corners = np.array(corners)
    _, first, same = np.unique(corners[:, :3].round(4), axis=0, return_index=True, return_inverse=True)
    corners, tris = corners[first], same.reshape(-1)[np.array(tris)]
    if single:  # slivers that the welding has closed would choke the thinning
        ring = np.sort(tris, axis=1)
        area = np.linalg.norm(np.cross(*(corners[tris[:, k], :3] - corners[tris[:, 0], :3] for k in (1, 2))), axis=1)
        good = (ring[:, 0] != ring[:, 1]) & (ring[:, 1] != ring[:, 2]) & (area > 1e-7)
        tris = tris[good]
        used, tris = np.unique(tris, return_inverse=True)
        corners, tris = corners[used], tris.reshape(-1, 3)
    edge, x, y = corners[:, 3], corners[:, 4], corners[:, 5]
    lifted = corners[:, :3] + np.column_stack([0 * x, 0 * x, 0.003 + 0.006 * smooth(0, 0.25, edge) * rng.uniform(0.2, 1.0, len(x))])
    p, f, _ = thinned(lifted, tris, len(tris) if far else count)
    near = np.argmin(((p[:, None, :2] - lifted[None, :, :2]) ** 2).sum(-1), axis=1)
    # Dark at the growing edge, worn thin and yellow in places.
    if single:  # thin and yellow along the margin, burnt orange in drifts inside
        thin = smooth(0.30, 0.04, edge[near])[:, None]
        burnt = smooth(-0.1, 0.5, patch(x[near] * 2 + 3, y[near] * 2))[:, None]
        light = smooth(-0.05, 0.35, 0.7 * gaps(x[near], y[near]) + 0.3 * inner(x[near], y[near]))[:, None] * 0.95
        tint = CRUST * (1.05 - 0.60 * burnt)
        tint = tint * (1 - light) + CRUST_WORN * light
        return p, f, tint * (1 - 0.75 * thin) + np.array([0.88, 0.52, 0.17]) * 0.75 * thin
    rim, worn = smooth(0.16, 0.0, edge[near]), smooth(0.10, 0.40, inner(x[near], y[near]))
    tint = CRUST * (1 - 0.50 * rim)[:, None]
    return p, f, tint * (1 - 0.8 * worn[:, None]) + CRUST_WORN * 0.8 * worn[:, None]


def shard(rng, size, flat=0.5, corners=11):
    """An angular chip: the hull of a few points on a flattened ball."""
    spots = rng.normal(0, 1, (corners, 3))
    spots = spots / np.abs(spots).max(1)[:, None] * [1.0, rng.uniform(0.5, 0.95), flat * rng.uniform(0.6, 1.2)]
    shape = bmesh.new()
    for spot in spots * size:
        shape.verts.new(spot)
    hull = bmesh.ops.convex_hull(shape, input=shape.verts)
    loose = list({g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    bmesh.ops.delete(shape, geom=loose, context="VERTS")
    bmesh.ops.triangulate(shape, faces=shape.faces)
    shape.verts.index_update()
    points = np.array([v.co[:] for v in shape.verts])
    faces = np.array([[v.index for v in f.verts] for f in shape.faces])
    shape.free()
    return turned(points, rng.uniform(0, 6.28), rng.normal(0, 0.25)), faces


def chips(rng, count, box, level):
    """What has flaked off lies close around the foot, on the ground."""
    middle, half = (np.array(box[0]) + box[1])[:2] / 2, (np.array(box[1]) - box[0])[:2] / 2
    for i in range(count):
        size, way = rng.uniform(0.025, 0.085) * (1.4 if i < 4 else 1.0), rng.uniform(0, 6.28)
        p, f = shard(rng, size, 0.55, 9 if level == 0 else 6)
        tone = [PALE, WARM, WARM, RED][rng.integers(0, 4)] * rng.uniform(0.8, 1.0)
        spot = middle + np.array([np.cos(way), np.sin(way)]) * (half - size) * rng.uniform(0.80, 1.0)
        yield p + [*spot, size * 0.15], f, np.tile(tone, (len(p), 1))


def alone(blocks, box, count, voxel):
    """The blocks one by one, each without what lies hidden inside the others: the thinning keeps
    the broken rims, and no triangle is spent where nobody looks."""
    meshes = []
    for i, one in enumerate(blocks):
        p, f = carved([one], box, voxel)
        f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
        hidden = np.zeros(len(p), bool)
        for j, (field, *_) in enumerate(blocks):
            if j != i:
                hidden |= field(p)[0] < -0.02
        f = f[~hidden[f].all(1)]
        used, f = np.unique(f, return_inverse=True)
        meshes.append((p[used], f.reshape(-1, 3)))
    total = sum(len(f) for _, f in meshes)
    return [thinned(p, f, count * len(f) / total) for p, f in meshes if len(f) > 20]


def ring(rng, count, box, level, blocks):
    """Chips that have flaked off all around: a low broken ring that leans on the foot of the
    piece, thicker where it lies in the lee, small ones on top of the larger."""
    middle, half = (np.array(box[0]) + box[1])[:2] / 2, (np.array(box[1]) - box[0])[:2] / 2
    thick = broken(rng, 0.35, 0.9)
    for i in range(count):
        size = rng.uniform(0.07, 0.105) if i < count * 0.14 else rng.uniform(0.026, 0.06)
        for _ in range(30):
            way = rng.uniform(0, 2 * np.pi)
            if rng.uniform(-1, 1) < 0.5 + thick(way):
                break
        ray = np.array([np.cos(way), np.sin(way)])
        edge = 1 / (np.abs(ray / half) ** 5).sum() ** 0.2  # a square with round corners
        # From the edge of the plan inwards, to the first stone met.
        for far in np.linspace(edge - size, 0.3, 26):
            foot = np.array([[*(middle + ray * far), 0.10]])
            if min(field(foot)[0][0] for field, *_ in blocks) < 0.3 * size:
                break
        far = max(far, edge - size - 0.16) if i % 5 else edge - size * rng.uniform(1, 1.5)
        far = min(far + rng.uniform(0, 0.09), edge - size)
        rise = 0.03 + 0.11 * smooth(edge - size, edge - size - 0.16, far)
        p, f = shard(rng, size, 0.55, 10 if level == 0 and size > 0.06 else 7)
        tone = [PALE * 0.95, PALE * 0.85, PALE * 0.7, WARM * 1.15, RED * 1.3][rng.integers(0, 5)] * rng.uniform(0.85, 1.0)
        shade = 0.62 + 0.38 * smooth(-0.6, 0.2, p[:, 2] / size)
        yield p + [*(middle + ray * far), rise + rng.uniform(-0.02, 0.03)], f, tone * shade[:, None]


def shaped(seed, level, plan):
    """A loose piece from its `plan`: box, blocks, lichen (centre, size), triangles, chips."""
    rng = np.random.default_rng(seed)
    box, blocks, crust, counts, crumbs, *ringed = plan(rng)
    crust_share = 0.25 if crust else 0.0
    bare = counts[level] * (1 - crust_share)
    if ringed and level < 2:
        p, f, n = joined(alone(blocks, box, bare, 0.0125 if level == 0 else 0.016))
    elif level == 0:
        p, f, n = thinned(*carved(blocks, box), bare)
    elif level == 1 or len(blocks) == 1:  # one by one: a thinned pile would melt together
        shares = [one[2] ** 2 for one in blocks]
        p, f, n = joined([thinned(*carved([one], box, 0.016), bare * share / sum(shares))
                          for one, share in zip(blocks, shares)])
    else:
        p, f, n = prisms(blocks, box)
    parts = [(p, f, painted(p, n, blocks))]
    if crust:
        parts.append(lichen(np.random.default_rng(seed + 7), p, f, *crust, counts[level] * crust_share, level == 2,
                            bool(ringed)))
    if ringed:
        parts += ring(np.random.default_rng(seed + 3), crumbs[level], box, level, blocks)
    elif level < 2:
        parts += chips(rng, crumbs[level], box, level)
    return joined(parts)


def pile(rng):
    """A bed that breaks up where it comes out of the ground: the lower ledge is still in place,
    the plates above have split off it and slid, one lies against the foot. Every rim is chipped
    and the chips lie around."""
    box = ((-0.97, -0.69, -0.14), (0.82, 0.53, 0.93))
    b = [split_block(rng, [-0.10, -0.03, -0.02], (1.50, 0.98, 0.26), 0.1, 0.04, corners=7, rough=1.5, bites=20),
         split_block(rng, [-0.18, 0.04, 0.155], (1.22, 0.86, 0.11), 0.5, 0.05, True, 7, 1.4, 14)]
    level, x, y = 0.205, -0.18, 0.05
    for wide, thick, dark in ((1.08, 0.19, False), (0.92, 0.14, True), (0.86, 0.18, False), (0.58, 0.14, False)):
        x, y = x + rng.uniform(-0.05, 0.08), y + rng.uniform(-0.06, 0.05)
        b.append(split_block(rng, [x, y, level + thick / 2], (wide, wide * rng.uniform(0.66, 0.85), thick),
                             rng.uniform(-0.8, 0.8), rng.uniform(-0.07, 0.07), dark, rng.integers(6, 9), 1.0, 9))
        level += thick * 0.95
    b.append(split_block(rng, [0.45, -0.33, 0.12], (0.58, 0.36, 0.13), 0.9, 0.55, False, 6, 1.0, 6))
    b.append(split_block(rng, [-0.68, -0.36, 0.05], (0.36, 0.28, 0.15), 0.4, 0.2, True, 5, 1.4, 6))
    return box, b, None, (6100, 2000, 0), (78, 32, 0), True


def crusted(rng):
    """The low pale outcrop of the plate: one thick bed, chiselled at the front, under one patch
    of crust that runs to its edge; what the frost took off its rims lies around it."""
    box = ((-0.97, -0.69, -0.14), (0.82, 0.53, 0.41))
    b = [split_block(rng, [-0.04, 0.00, 0.00], (1.46, 0.98, 0.30), 0.0, 0.03, True, 8, 1.6, 18),
         split_block(rng, [-0.01, 0.06, 0.225], (1.40, 0.86, 0.24), 0.2, 0.05, False, 9, 1.7, 30),
         split_block(rng, [-0.56, -0.28, 0.07], (0.56, 0.48, 0.32), 0.5, -0.12, False, 6, 1.6, 10),
         split_block(rng, [0.52, -0.40, 0.04], (0.40, 0.30, 0.20), 0.7, 0.25, False, 5, 1.4, 6)]
    return box, b, ((0.16, 0.12), (0.46, 0.21)), (6400, 1420, 270), (68, 28, 0), True


def block(rng):
    """A thick block of the pale bed on what is left of the rust one, split by a joint."""
    box = ((-0.76, -0.74, -0.24), (0.76, 0.73, 0.67))
    b = [split_block(rng, [0.0, 0.0, -0.08], (1.40, 1.32, 0.34), 0.3, 0.02, True, 7, 1.2),
         split_block(rng, [-0.14, 0.04, 0.28], (1.02, 1.16, 0.46), 0.1, 0.08, False, 6, 1.7),
         split_block(rng, [0.50, 0.08, 0.20], (0.42, 0.98, 0.34), 0.05, 0.10, False, 6, 1.5),
         split_block(rng, [-0.20, 0.14, 0.57], (0.80, 0.86, 0.14), 0.5, 0.08, False, 6, 1.2),
         split_block(rng, [0.30, -0.52, 0.02], (0.56, 0.36, 0.26), 0.4, 0.35, False, 5, 1.3)]
    return box, b, ((-0.16, 0.08), (0.36, 0.25)), (6500, 1900, 240), (22, 9)


def crag(rng):
    """A corner of the beds that still stands: a worn rust bed under a lip that juts out."""
    box = ((-0.84, -0.65, -0.34), (0.86, 0.68, 0.77))
    b = [split_block(rng, [0.02, 0.02, -0.14], (1.62, 1.26, 0.44), 0.0, 0.05, False, 7, 1.5),
         split_block(rng, [0.06, 0.08, 0.13], (1.30, 0.98, 0.15), 0.3, 0.05, True, 7),
         split_block(rng, [-0.05, 0.04, 0.34], (1.52, 1.12, 0.30), 0.15, 0.06, False, 7, 1.7),
         split_block(rng, [0.14, 0.12, 0.53], (1.06, 0.84, 0.10), 0.5, 0.06, True, 6),
         split_block(rng, [0.20, 0.10, 0.65], (1.02, 0.86, 0.17), 0.3, 0.07, False, 6, 1.3),
         split_block(rng, [-0.52, -0.46, 0.02], (0.52, 0.36, 0.30), 0.6, 0.3, False, 5, 1.3)]
    return box, b, ((0.20, 0.12), (0.40, 0.24)), (6500, 1900, 240), (18, 8)


def chip(rng):
    """A stone as big as a fist or a loaf: a split piece of one bed, too young for lichen."""
    box = ((-0.76, -0.62, -0.20), (0.76, 0.62, 0.50))
    b = [split_block(rng, [0, 0, 0.12], (1.40, 1.12, 0.62), 0.2, 0.12, False, 6, 2.4)]
    return box, b, None, (0, 900, 90), (0, 0)


def talus(down, across):
    """Height of the skirt of rubble, from its head at the wall (`down` 0) to its toe (1): it
    leans on the foot of the wall, then runs out thin over a ground that falls away."""
    y = 1.05 - 2.65 * down
    lift = np.interp(down, [0, 0.25, 0.5, 0.75, 1.0], [0.05, 0.085, 0.08, 0.02, -0.08])
    return 0.27 * y + lift - 0.16 * smooth(0.6, 1.0, np.abs(across))


def scree(seed, level):
    """What falls from the wall sorts itself: the big blocks roll to the bottom, the chips stay
    on top, against the rock. A wide low skirt of packed chips hides the joint of wall and ground
    and carries the loose stones. The tint is the data of the cliff shader: tone, cavity, bed."""
    rng = np.random.default_rng(seed)
    parts, kept = [], (360, 112, 27)[level]
    edge = broken(rng, 0.3, 0.8)

    # The skirt itself: a dark uneven floor, seen only between the stones.
    rows, cols = ((9, 18), (6, 11), (4, 8))[level]
    down, across = np.meshgrid(np.linspace(0, 1, rows), np.linspace(-1, 1, cols), indexing="ij")
    reach = 1.50 + 0.55 * smooth(0, 0.6, down)
    long = 0.86 + 0.10 * edge(across * 2)
    skin = np.stack([across * reach, 1.05 - 2.65 * down * long, talus(down * long, across)], -1)
    skin[..., 2] += rng.uniform(-0.025, 0.015, down.shape) - 0.06
    skin[-1, :, 2] -= 0.06
    skin[:, [0, -1], 2] -= 0.08
    skin[..., 2] = np.maximum(skin[..., 2], -0.51)
    paint = np.stack([rng.choice([CREAM, CREAM, OCHRE], down.shape), np.full(down.shape, (0.42, 0.34, 0.25)[level]),
                      rng.random(down.shape)], -1)
    parts.append((skin.reshape(-1, 3), halved(sheet(rows, cols)), paint.reshape(-1, 3)))

    for i in range(360):
        if i < 9:       # blocks of beds, at the toe
            size, down = 0.40 - 0.023 * i, rng.uniform(0.50, 0.80)
            across = np.clip((i * 0.618 % 1) * 1.9 - 0.95 + rng.uniform(-0.1, 0.1), -0.86, 0.86)
        elif i < 70:    # stones, from the middle down
            down, across = np.clip(rng.normal(0.55, 0.20), 0.08, 0.97), rng.uniform(-0.98, 0.98)
            size = 0.075 + 0.115 * down * rng.uniform(0.6, 1.1)
        else:           # chips, thick at the head
            down, across = np.clip(abs(rng.normal(0, 0.46)), 0.01, 1), rng.uniform(-1, 1)
            size = rng.uniform(0.035, 0.080) + 0.03 * down
        tone, one = float(rng.choice([CREAM, CREAM, OCHRE, RUST])), rng.integers(1 << 30)
        if i >= kept:
            continue
        own, big = np.random.default_rng(one), i < 9
        if big and level < 2:  # a block of a bed, with its laminae
            wide = size * 2
            thick = wide * own.uniform(0.26, 0.48)
            field = split_block(own, np.zeros(3), (wide, wide * own.uniform(0.6, 0.9), thick), corners=5,
                                rough=min(1.7, size * 5.5), bites=8)
            fine = carved([field], ([-wide * 0.6] * 3, [wide * 0.6] * 3), size / 16)
            p, f, _ = thinned(*fine, 235 if level == 0 else 66)
            seams = np.abs(np.sin(p[:, 2] / size * 9))
            dark = 0.40 * smooth(0.25, 0.0, seams) * (np.abs(p[:, 2]) < thick * 0.4)
            p, half = turned(p, own.uniform(0, 6.28), own.normal(0, 0.28)), thick / 2
        else:
            p, f = shard(own, size * (1.25 if level else 1.0), 0.62, 11 if level == 0 and i < 70 else 6)
            dark, half = 0 * p[:, 2], size * 0.4
        dark = np.maximum(dark, 0.5 * smooth(-0.1, -0.6, p[:, 2] / size))
        spot = np.array([across * (1.62 + 0.55 * smooth(0, 0.6, down)), 1.05 - 2.65 * down, talus(down, across)])
        spot[2] += half * (own.uniform(-0.55, -0.05) if big else own.uniform(0.0, 0.6))
        p = p + spot
        p += np.clip(p.mean(0), [-2.25, -1.60, -1], [2.25, 1.08, 1]) - p.mean(0)
        p = np.clip(p, [-2.32, -1.64, -0.52], [2.32, 1.14, 0.40])
        parts.append((p, f, np.stack([np.full(len(p), tone), dark, np.full(len(p), own.random())], -1)))
    return joined(parts)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    plans = {"pile": pile, "crust": crusted, "block": block, "crag": crag, "chip": chip}
    kinds = {"face": lambda s, _: face(s), "overhang": lambda s, _: face(s, True), "scree": scree}
    kinds |= {kind: lambda s, level, plan=plan: shaped(s, level, plan) for kind, plan in plans.items()}
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--kind", choices=tuple(kinds), default="face")
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for level in range(1 if args.kind == "chip" else 0, 3):  # a chip is never seen from near
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = f"{args.name}_LOD{level}"
        points, faces, colours = kinds[args.kind](args.seed, level)
        item = cliff.add_mesh(name, points, np.array(faces), np.clip(colours, 0, 1))
        item.data.validate()  # the thinning may leave the same triangle twice
        if args.kind in TRIANGLES:
            item.data.calc_loop_triangles()
            thin = item.modifiers.new("thin", "DECIMATE")
            thin.ratio = min(1.0, TRIANGLES[args.kind][level] / len(item.data.loop_triangles))
            bpy.ops.object.modifier_apply(modifier=thin.name)
        bpy.ops.object.shade_smooth_by_angle(angle=0.50)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        item.data.calc_loop_triangles()
        box = np.array([v.co[:] for v in item.data.vertices])
        print("##", name, len(item.data.loop_triangles), "tris", box.min(0).round(2), box.max(0).round(2))


if __name__ == "__main__":
    main()
