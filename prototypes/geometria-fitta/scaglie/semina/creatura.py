# PROTOTYPE - NOT FOR PRODUCTION
"""Scales of a creature whose skin was painted from seeds (squame.py of the Tarantasio).

creatura.py game_folder skin.png normal.jpeg out.celle      (game_folder: tarantasio.glb and tarantasio_rigged.glb)
The painter's seeds come back exactly (fixed random seed, same mesh), so its lines can be taken out of the paint.
On them, a new sowing: small scales in staggered rows along the body, belly plates as painted.
Where nothing is painted (spines, claws, fin) nothing grows: the paint itself is the mask. The head is left out.
"""
import sys

import cv2
import numpy as np
import trimesh
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from comune import CONTROLS, Surface, bilinear, control_directions, edges_of, load_rgb, primitive, read_glb, smoother, unit, weld, write_cells

HEAD_END, FULL_FROM = 0.165, 0.235  # shares of the length from the snout: no cells before, full height after
FAINTEST = 0.10  # least darkness of the painted border against the middle of the cell
FLATTEST = 0.55  # least agreement of the normals under a cell
DEEPEST, DEEPEST_BELLY = 0.36, 0.2  # farthest skin from the plane of a cell, in sizes: past it the cell wraps a spine
BELLY_LIFT = 0.4  # the bestiary wants the belly soft
SMOOTH_NORMALS = 8
PATCH, PATCHES_ACROSS = 24, 128  # side of the little pictures and how many in a row
# The new sowing. Length over the painted size, and length over width, on the back and on the flank.
LENGTH_BACK, LENGTH_FLANK = 0.95, 0.75
ASPECT_BACK, ASPECT_FLANK = 1.4, 1.6
FILL = 0.62  # area of a scale over length x width
LOZENGE = 3.5  # 2 = round cells, more = lozenges in rows
ROUNDS, SMOOTH_SIZES = 40, 30
AT_ONCE_CELLS = 1000  # pictures made together: keeps the memory low
MOST_OUT = 1.7  # farthest border, in half sizes
CORNER = 1.06  # a corner stands out of its two neighbours by this at most
COVER_SIDES, COVER_ROOT, COVER_TIP = 1.22, 1.12, 1.42  # at least ElementSpec.cover: the pictures reach that far
LINE_FADES, RELIEF_FADES = (0.03, 0.18), (0.17, 0.27)  # distance from the border, in sizes of the cell, where each is whole and gone
HEAL = 2.2  # reach of the paint that closes over the painted borders, in pixels of a picture

game, skin, relief, out = sys.argv[1:5]
tree, accessor = read_glb(game + "/tarantasio_rigged.glb")
a, tris = primitive(tree, accessor, "M_Tarantasio")
a_bones, a_weights = a["JOINTS_0"], a["WEIGHTS_0"]
places, normals, uvs = a["POSITION"].astype(float), a["NORMAL"].astype(float), a["TEXCOORD_0"].astype(float)
source = max(trimesh.load(game + "/tarantasio.glb", process=False).geometry.values(), key=lambda g: len(g.faces))
print("rigged and still meshes agree within", np.abs(np.asarray(source.vertices) - places).max())
low, high = places[:, 2].min(), places[:, 2].max()


def along_body(p):
    return (high - p[:, 2]) / (high - low)


def off_head(p):
    """0 on the head, 1 on the body: scales start low and as wide as the painted cells, then take their shape. Legs are body."""
    t = np.clip((along_body(p) - HEAD_END) / (FULL_FROM - HEAD_END), 0, 1)
    limb = (np.abs(p[:, 0]) > 0.95) & (p[:, 1] < 1.7)
    return np.maximum(t * t * (3 - 2 * t), limb)


# ---------------------------------------------------------------- the painter's seeds (copied from squame.py)
def painted_size(p):
    f = along_body(p)
    s = np.interp(f, [0, 0.05, 0.12, 0.19, 0.26, 0.40, 0.70, 0.90, 1], [0.05, 0.065, 0.085, 0.11, 0.15, 0.18, 0.18, 0.12, 0.08])
    leg = (np.abs(p[:, 0]) > 1.05) & (f > 0.25) & (f < 0.65)
    return np.where(leg, np.interp(p[:, 1], [0, 0.35, 0.9, 1.8], [0.055, 0.075, 0.11, 0.15]), s)


pts, fi = trimesh.sample.sample_surface(source, 900_000, seed=5)
fn = source.face_normals[fi]
belly = (fn[:, 1] < -0.45) & (np.abs(pts[:, 0]) < 1.15) & (along_body(pts) > 0.09)
s = painted_size(pts)
row, column = np.round(pts[:, 2] / 0.34), np.round(pts[:, 0] / 0.52)
grid = (np.abs(pts[:, 2] / 0.34 - row) < 0.06) & (np.abs(pts[:, 0] / 0.52 - column) < 0.06)
keep = np.where(belly, grid, True)
pts, s, belly, fi = pts[keep], np.where(belly, 0.40, s)[keep], belly[keep], fi[keep]
boxes, chosen, CELL = {}, [], 0.2
for k in range(len(pts)):
    p, r = pts[k], s[k] * (0.75 if belly[k] else 0.82)
    b, n = tuple((p // CELL).astype(int)), int(np.ceil(r / CELL))
    if any(
        (p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2 < r * r
        for i in range(b[0] - n, b[0] + n + 1)
        for j in range(b[1] - n, b[1] + n + 1)
        for l in range(b[2] - n, b[2] + n + 1)
        for x, y, z in boxes.get((i, j, l), ())
    ):
        continue
    boxes.setdefault(b, []).append(tuple(p))
    chosen.append(k)
seeds, size, belly, tri = pts[chosen], s[chosen], belly[chosen], fi[chosen]
print("seeds", len(seeds))

# ---------------------------------------------------------------- direction: away from the snout, over the skin
points, same = weld(places)
flat = same[tris]
mean = smoother(flat, len(points))
e = np.concatenate([flat[:, [0, 1]], flat[:, [1, 2]], flat[:, [2, 0]]])
far = dijkstra(coo_matrix((np.linalg.norm(points[e[:, 0]] - points[e[:, 1]], axis=1), e.T), (len(points),) * 2), False, np.flatnonzero(along_body(points) < 0.03), min_only=True)
far[~np.isfinite(far)] = 0
for _ in range(30):
    far = 0.5 * far + 0.5 * (mean @ far)
way = np.zeros((len(points), 3))
c, f = points[flat], far[flat]
face = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
double = np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-12)
slope = sum(f[:, [k]] * np.cross(face / double, c[:, (k + 2) % 3] - c[:, (k + 1) % 3]) for k in range(3)) / double
for k in range(3):
    np.add.at(way, flat[:, k], slope * double)
round_normal = np.zeros((len(points), 3))
np.add.at(round_normal, same, normals)
round_normal = unit(round_normal)
for _ in range(SMOOTH_NORMALS):
    round_normal = unit(round_normal + mean @ round_normal)
way = unit(way - round_normal * (way * round_normal).sum(1, keepdims=True))
for _ in range(20):
    way = unit(way + mean @ way)
smooth_normals, ways = round_normal[same], way[same]

# ---------------------------------------------------------------- the painted cells: where paint has borders, where it is bare
surface = Surface(places, normals, uvs, tris)
paint = load_rgb(skin).astype(np.float32)
light = paint.mean(2)[..., None]
d = control_directions()


def frames_of(t, p):
    w = surface.weights(t, p)
    n = unit(surface.at(smooth_normals, t, w))
    z = surface.at(ways, t, w)
    z = unit(z - n * (z * n).sum(1, keepdims=True))
    return w, n, np.cross(n, z), z


def light_at(p, facing):
    t, w, _ = surface.near(p, facing)
    return bilinear(light, surface.at(uvs, t, w))[:, 0]


old, old_size, old_belly, old_tri = seeds, size, belly, tri
old_tree = cKDTree(old)
_, on, ox, oz = frames_of(old_tri, old)
_, others = old_tree.query(old, 25, workers=-1)
between = old[others[:, 1:]] - old[:, None]
rays = d[None, :, :1] * ox[:, None] + d[None, :, 1:] * oz[:, None]
reach = np.einsum("nkc,njc->nkj", rays, between)
r = np.where(reach > 1e-6, (between**2).sum(2)[:, None] / (2 * np.maximum(reach, 1e-6)), 9.0).min(2)
r = np.minimum(r, old_size[:, None] * 0.95)
sides = np.repeat(on, CONTROLS, 0)
rim_light, inner_light = (np.median(light_at((old[:, None] + rays * r[..., None] * k).reshape(-1, 3), sides).reshape(-1, CONTROLS), 1) for k in (1.0, 0.6))
old_bare = 1 - rim_light / np.maximum(inner_light, 1) < FAINTEST
# The painter gave each cell its own lightness: found again as the cell against its neighbours.
same_side = np.einsum("njc,nc->nj", on[others[:, 1:9]], on) > 0.6
around = (inner_light[others[:, 1:9]] * same_side).sum(1) / np.maximum(same_side.sum(1), 1)
own_light = inner_light / np.maximum(around, 1)
own_light = np.where((np.abs(own_light - 1) < 0.17) & (same_side.sum(1) > 3) & ~old_bare, own_light, 1.0)


def painted_lines(p):
    """How much (0..1) of the painter's dark line and of his relief a point has, and the lightness given to its cell."""
    q, k = old_tree.query(p, 2, workers=-1)
    a, b = old[k[:, 0]], old[k[:, 1]]
    border = (q[:, 1] ** 2 - q[:, 0] ** 2) / (2 * np.linalg.norm(b - a, axis=1) + 1e-6) / old_size[k[:, 0]]
    line, relief = (np.clip((end - border) / (end - full), 0, 1) for full, end in (LINE_FADES, RELIEF_FADES))
    painted = ~old_bare[k[:, 0]]
    return line * line * (3 - 2 * line) * painted, relief * relief * (3 - 2 * relief) * painted, own_light[k[:, 0]]


def heal(values, good):
    """Pictures where what is not `good` (0..1) is filled by the good paint around it."""
    blur = lambda v: gaussian_filter(v, (0, HEAL, HEAL, 0), mode="nearest", truncate=3)
    good = good[..., None] + 1e-4
    return values * good + blur(values * good) / blur(good) * (1 - good)


# ---------------------------------------------------------------- the new sowing: rows of scales, smaller on the flank
def scale_size(p, n):
    """Length and width of a scale: the painted size shrunk, most on the flank, growing again towards belly and back."""
    f = along_body(p)
    trunk = np.interp(f, [0.24, 0.34, 0.62, 0.80], [0.3, 1.0, 1.0, 0.4]) * np.interp(np.abs(p[:, 0]), [0.9, 1.3], [1.0, 0.75])
    upright = np.interp(n[:, 1], [-0.55, -0.15, 0.35, 0.85], [0.0, 1.0, 1.0, 0.0])
    flank = trunk * upright
    length = painted_size(p) * (LENGTH_BACK + (LENGTH_FLANK - LENGTH_BACK) * flank)
    aspect = ASPECT_BACK + (ASPECT_FLANK - ASPECT_BACK) * flank
    body = off_head(p)
    length = painted_size(p) * (1 - body) + length * body
    return np.stack([length, length / (1 - body + aspect * body)], 1)


point_size = scale_size(points, round_normal)
for _ in range(SMOOTH_SIZES):
    point_size = 0.5 * point_size + 0.5 * (mean @ point_size)
rng = np.random.default_rng(11)
corners = places[tris]
area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1) / 2
ground = surface.points
ground_tri = surface.tri
gw, gn, gx, gz = frames_of(ground_tri, ground)
ground_size = surface.at(point_size[same], ground_tri, gw)
_, nearest_old = old_tree.query(ground, 1, workers=-1)
fixed = old_belly | ((along_body(old) < HEAD_END - 0.02) & (off_head(old) < 0.5))
free = ~fixed[nearest_old]
wanted = 1 / (ground_size.prod(1) * FILL)
count = int(area.sum() / len(ground) * wanted[free].sum())
picked = rng.choice(np.flatnonzero(free), count, False, wanted[free] / wanted[free].sum())
fixed_at = np.flatnonzero(fixed)
print("new scales sown", count, "kept as painted", len(fixed_at))


def norm(a, c, power):
    """Distance in half sizes. With a high power along the diagonals the cells become lozenges in staggered rows."""
    u, v = np.abs(a + c) * 0.7071, np.abs(a - c) * 0.7071
    return (u**power + v**power) ** (1 / power)


def gather(at):
    """Seeds of this round: the free ones on the ground samples `at`, then the fixed ones."""
    p = np.concatenate([ground[at], old[fixed_at]])
    s = np.concatenate([ground_size[at], np.repeat(old_size[fixed_at, None], 2, 1)])
    x, z = np.concatenate([gx[at], ox[fixed_at]]), np.concatenate([gz[at], oz[fixed_at]])
    n = np.concatenate([gn[at], on[fixed_at]])
    power = np.concatenate([np.full(len(at), LOZENGE), np.full(len(fixed_at), 2.0)])
    return p, s, x, z, n, power


def owners(p, q, qn, s, x, z, n, power, tries=14):
    """The seed each point `q` belongs to, with its place in the frame of that seed (half sizes)."""
    _, k = cKDTree(p).query(q, tries, workers=-1)
    way = q[:, None] - p[k]
    a = np.einsum("ijk,ijk->ij", way, z[k]) / (s[k, 0] * 0.5)
    c = np.einsum("ijk,ijk->ij", way, x[k]) / (s[k, 1] * 0.5)
    far = norm(a, c, power[k]) + 9.0 * (np.einsum("ijk,ik->ij", n[k], qn) < 0.0)
    best = far.argmin(1)
    row = np.arange(len(q))
    return k[row, best], a[row, best], c[row, best]


few = rng.permutation(np.flatnonzero(free))[:420_000]
near_free = cKDTree(ground[free])
free_at = np.flatnonzero(free)
for turn_ in range(ROUNDS):
    p, s, x, z, n, power = gather(picked)
    who, a, c = owners(p, ground[few], gn[few], s, x, z, n, power, 10)
    w = wanted[few] ** 2
    total = np.maximum(np.bincount(who, w, len(p)), 1e-9)
    move = []
    for q in ((a + c) * 0.7071, (a - c) * 0.7071):
        middle = np.bincount(who, w * q, len(p)) / total
        off = q - middle[who]
        # One step of Newton towards the point with the least sum of fourth powers.
        middle += np.clip(np.bincount(who, w * off**3, len(p)) / np.maximum(3 * np.bincount(who, w * off**2, len(p)), 1e-9), -0.3, 0.3)
        move.append(middle)
    da, dc = (move[0] + move[1]) * 0.7071, (move[0] - move[1]) * 0.7071
    goal = p + z * (da * s[:, 0] * 0.5)[:, None] + x * (dc * s[:, 1] * 0.5)[:, None]
    _, k = near_free.query(goal[: len(picked)], workers=-1)
    picked = free_at[k]
seeds, both, x, z, n, power = gather(np.unique(picked))
new = len(np.unique(picked))
tri = np.concatenate([ground_tri[np.unique(picked)], old_tri[fixed_at]])
N = len(seeds)
belly = np.concatenate([np.zeros(new, bool), old_belly[fixed_at]])
size = np.sqrt(both.prod(1))
length, width = both[:, 0], both[:, 1]
inside = surface.weights(tri, seeds)

# ---------------------------------------------------------------- outlines: where a neighbour comes nearer
_, others = cKDTree(seeds).query(seeds, 25, workers=-1)
STEPS = np.linspace(0.05, MOST_OUT, 40)
r = np.zeros((N, CONTROLS))
for start in range(0, N, 1000):
    i = np.arange(start, min(start + 1000, N))
    o = others[i, 1:]
    flat_at = d[:, None] * STEPS[None, :, None]  # ray, step, (across, along) in half sizes
    p = seeds[i, None, None] + flat_at[None, ..., :1] * (x[i] * width[i, None] / 2)[:, None, None] + flat_at[None, ..., 1:] * (z[i] * length[i, None] / 2)[:, None, None]
    mine = norm(flat_at[..., 1], flat_at[..., 0], power[i, None, None])
    best = np.full(mine.shape, 9.0)
    for j in range(o.shape[1]):
        way = p - seeds[o[:, j], None, None]
        a = np.einsum("nrsc,nc->nrs", way, z[o[:, j]]) / (length[o[:, j]] * 0.5)[:, None, None]
        c = np.einsum("nrsc,nc->nrs", way, x[o[:, j]]) / (width[o[:, j]] * 0.5)[:, None, None]
        best = np.minimum(best, norm(a, c, power[o[:, j], None, None]))
    gap = best - mine
    out_at = np.where(gap.min(2) < 0, (gap < 0).argmax(2), len(STEPS) - 1)
    g1 = np.take_along_axis(gap, out_at[..., None], 2)[..., 0]
    g0 = np.take_along_axis(gap, np.maximum(out_at - 1, 0)[..., None], 2)[..., 0]
    part = np.where((g1 < 0) & (g0 > 0), g0 / np.maximum(g0 - g1, 1e-6), 1.0)
    r[i] = STEPS[np.maximum(out_at - 1, 0)] + part * (STEPS[1] - STEPS[0])
sharp = r.copy()
for _ in range(2):  # no corner stands out of its neighbours: a scale is round
    r = np.minimum(r, CORNER * 0.5 * (np.roll(r, 1, 1) + np.roll(r, -1, 1)))
print("corners cut on", ((sharp - r).max(1) > 0.05).sum(), "of", N, "| radius median", np.median(r).round(2), "| size cm", (np.percentile(length[:new], [5, 50, 95]) * 100).round(1), (np.median(width[:new]) * 100).round(1))
half2 = np.stack([width, length], 1) * 0.5
out_rim = d[None] * r[..., None]  # half sizes

# ---------------------------------------------------------------- the skin under each outline
sides = np.repeat(n, CONTROLS, 0)
rim = (seeds[:, None] + (out_rim[..., :1] * half2[:, None, :1]) * x[:, None] + (out_rim[..., 1:] * half2[:, None, 1:]) * z[:, None]).reshape(-1, 3)
rt, rw, _ = surface.near(rim, sides)
found = surface.at(places, rt, rw).reshape(N, CONTROLS, 3)
heights = np.einsum("nkc,nc->nk", found - seeds[:, None], n) / size[:, None]
agree = np.einsum("nkc,nc->nk", surface.at(normals, rt, rw).reshape(N, CONTROLS, 3), n).min(1)

# The skin under a scale as a quadric (least squares on the rim): from it the normals bend as the skin does.
rx, rz = (out_rim[..., k] * half2[:, None, k] / size[:, None] for k in (0, 1))
terms = np.stack([rx * rx, rx * rz, rz * rz, rx, rz], 2)
square_of = np.einsum("nki,nkj->nij", terms, terms) + np.eye(5) * 1e-5
bend = np.linalg.solve(square_of, np.einsum("nki,nk->ni", terms, heights)[..., None])[..., 0]
lean_x = 2 * bend[:, :1] * rx + bend[:, 1:2] * rz + bend[:, 3:4]
lean_z = 2 * bend[:, 2:3] * rz + bend[:, 1:2] * rx + bend[:, 4:]
skin_normal = unit(surface.at(normals, rt, rw).reshape(N, CONTROLS, 3))
off = lambda v: np.percentile(np.degrees(np.arccos(np.clip((v * skin_normal).sum(2), -1, 1))), [50, 90]).round(1)
print("normals at the rim against the skin, degrees: flat", off(np.repeat(n[:, None], CONTROLS, 1)), "bent", off(unit(n[:, None] - lean_x[..., None] * x[:, None] - lean_z[..., None] * z[:, None])))

# ---------------------------------------------------------------- mask
f = along_body(seeds)
_, k = old_tree.query(seeds, 1, workers=-1)
limb = (np.abs(seeds[:, 0]) > 0.95) & (seeds[:, 1] < 1.7)
head, bare, bent = (f < HEAD_END) & ~limb, old_bare[k], (agree < FLATTEST) | (np.abs(heights).max(1) > np.where(belly, DEEPEST_BELLY, DEEPEST))
keep = ~(head | bare | bent)
print("left out: head", head.sum(), "no painted border", (bare & ~head).sum(), "too bent", (bent & ~bare & ~head).sum(), "kept", keep.sum(), "belly", (belly & keep).sum())
lift = (0.15 + 0.85 * off_head(seeds)) * np.where(belly, BELLY_LIFT, 1.0)

# ---------------------------------------------------------------- a small picture for each scale, as far as its tip covers
cut = np.flatnonzero(keep)
covered = out_rim[cut].copy()
covered[..., 0] *= COVER_SIDES
covered[..., 1] *= np.where(covered[..., 1] > 0, COVER_TIP, COVER_ROOT)
extent = np.abs(covered).max((1, 2)) * PATCH / (PATCH - 2)
grid = (np.arange(PATCH) + 0.5) / PATCH * 2 - 1
u_, v_ = np.meshgrid(grid, grid)
bump_map = load_rgb(relief)
corner = lambda values, k, t: values[tris[t, k]] - values[tris[t, 0]]


def pictures(i):
    """Colour and normals of the scales `i`, taken from the skin through the right triangles, without the painted lines."""
    spot = np.stack([u_.ravel(), v_.ravel()], 1)[None] * extent[i, None, None] * half2[cut[i], None]
    where = (seeds[cut[i], None] + spot[..., :1] * x[cut[i], None] + spot[..., 1:] * z[cut[i], None]).reshape(-1, 3)
    pt, pw, _ = surface.near(where, np.repeat(n[cut[i]], PATCH * PATCH, 0), 6)
    puv = surface.at(uvs, pt, pw)
    line_here, border, tone = painted_lines(surface.at(places, pt, pw))
    # On the belly the scales are the painted plates: their borders are where they should be.
    plate = np.repeat(belly[cut[i]], PATCH * PATCH)
    line_here, border, tone = np.where(plate, 0.0, line_here), np.where(plate, 0.0, border), np.where(plate, 1.0, tone)
    square = lambda v: v.reshape(len(i), PATCH, PATCH, -1)
    painted = bilinear(paint, puv)
    colour = heal(square(painted / tone[:, None]), square(1 - line_here)[..., 0]).reshape(-1, 3)
    line = painted.sum(1) / np.maximum(colour.sum(1), 1)
    bump = bilinear(bump_map, puv) / 127.5 - 1
    e1, e2, u1, u2 = corner(places, 1, pt), corner(places, 2, pt), corner(uvs, 1, pt), corner(uvs, 2, pt)
    turn = np.where(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0] < 0, -1.0, 1.0)[:, None]
    across_u = unit((e1 * u2[:, 1:] - e2 * u1[:, 1:]) * turn)
    up_v = unit((e1 * u2[:, :1] - e2 * u1[:, :1]) * turn)  # against v: the green of the map
    lean = across_u * bump[:, :1] + up_v * bump[:, 1:2]
    mine = np.repeat(cut[i], PATCH * PATCH)
    local = np.stack([(lean * x[mine]).sum(1), -(lean * z[mine]).sum(1), np.maximum(bump[:, 2], 0.05)], 1)
    # Alpha of the colour: what the skin has on top (half = nothing). Alpha of the normals: relief of the painted borders.
    both = np.concatenate([colour, line[:, None] * 127.5, (unit(local) + 1) * 127.5, border[:, None] * 255], 1)
    return both.clip(0, 255).round().astype(np.uint8).reshape(-1, PATCH, PATCH, 8)


rows = int(np.ceil(len(cut) / PATCHES_ACROSS))


def sheet(v):
    v = v.reshape(rows, PATCHES_ACROSS, PATCH, PATCH, 4).transpose(0, 2, 1, 3, 4)
    return v.reshape(rows * PATCH, PATCHES_ACROSS * PATCH, 4)[..., [2, 1, 0, 3]]


small = np.zeros((rows * PATCHES_ACROSS, PATCH, PATCH, 8), np.uint8)
for start in range(0, len(cut), AT_ONCE_CELLS):
    i = np.arange(start, min(start + AT_ONCE_CELLS, len(cut)))
    small[i] = pictures(i)
base = out.rsplit(".", 1)[0]
cv2.imwrite(base + "_toppe_colore.png", sheet(small[..., :4]))
cv2.imwrite(base + "_toppe_normali.png", sheet(small[..., 4:]))
order = np.arange(len(cut))
whole = np.array([PATCHES_ACROSS, rows], float)
uv0, uv_across, uv_along = np.zeros((3, N, 2))
uv0[cut] = (np.stack([order % PATCHES_ACROSS, order // PATCHES_ACROSS], 1) + 0.5) / whole
uv_across[cut, 0] = 0.5 / extent / whole[0]
uv_along[cut, 1] = 0.5 / extent / whole[1]
farthest = np.linalg.norm(covered * half2[cut, None], axis=2).max(1) / length[cut]
cells = {
    "tri": tri, "inside": inside, "along_edges": edges_of(places, tris, tri, z), "size": both, "lift": lift,
    "uv": uv0, "uv_across": uv_across, "uv_along": uv_along, "raised": np.zeros(N), "radii": r,
    "heights": np.clip(heights, -0.6, 0.6), "seam": np.full(N, 2.0), "bend": bend,
}
cells = {k: v[keep] for k, v in cells.items()}
mesh = {"places": places, "normals": smooth_normals, "tris": tris, "bones": a_bones, "weights": a_weights}
write_cells(out, mesh, cells, {"kind": "scale", "reach": float(farthest.max())})
