# PROTOTYPE - NOT FOR PRODUCTION
"""Cells of a surface covered with a repeating painted texture (a roof of cedar shakes): found in the picture.

tetto.py model.glb material albedo.jpg normal.jpg out.celle
The painted borders split the picture in cells; every cell is planted wherever the uv repeats it on the mesh.
"""
import sys
from collections import defaultdict

import cv2
import numpy as np
from scipy import ndimage

from comune import CONTROLS, MOST_RADIUS, Surface, control_directions, edges_of, load_rgb, primitive, read_glb, unit, write_cells

SIDE = 1024
BORDER_SLOPE = 0.42  # painted slope that marks a border
TIP_SLOPE = 0.25
CORE = 9  # pixels from every line where a cell starts to be flooded: low, or a stained board is lost to its neighbour
JOIN_BELOW = 0.48  # pieces are one board when the line between them is fainter
FULLEST = 0.5  # part of its box that a board fills, at least
SHADE = 0.5  # brightness over its surroundings under which it is a gap
THINNEST = 31  # pixels
SMALLEST = 1400  # pixels
LARGEST = np.array([155, 185])  # pixels across and along
UP = 0.4  # faces that look up at least this much are roof, the rest is lining
ROOM_BELOW = 0.05  # farthest skin still counted as the same roof (m)

model, material, albedo, relief, out = sys.argv[1:6]


# ---------------------------------------------------------------- the cells in the picture
def around(im):
    """The picture with half of itself repeated on each side: borders go on across the edge."""
    im = np.concatenate([im[SIDE // 2 :], im, im[: SIDE // 2]], 0)
    return np.concatenate([im[:, SIDE // 2 :], im, im[:, : SIDE // 2]], 1)


def shrink(path):
    return cv2.resize(load_rgb(path), (SIDE, SIDE), interpolation=cv2.INTER_AREA).astype(np.float32)


paint, bump = around(shrink(albedo)), around(shrink(relief)) / 127.5 - 1
red = paint[..., 0]
bright = red / np.maximum(cv2.GaussianBlur(red, (0, 0), 28), 1)
slope = np.hypot(bump[..., 0], bump[..., 1])
# The lower edges are long and nearly level: averaged along their length they stand out where the paint is faint.
tips = np.abs(cv2.blur(bump[..., 1], (31, 1))) > TIP_SLOPE
line = cv2.morphologyEx(((slope > BORDER_SLOPE) | (bright < BORDER_SLOPE) | tips).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7)))
_, core = cv2.connectedComponents((cv2.GaussianBlur(cv2.distanceTransform(1 - line, cv2.DIST_L2, 5), (0, 0), 2) > CORE).astype(np.uint8))
cost = cv2.GaussianBlur((255 * np.clip(slope * 0.8 + (1 - np.clip(bright, 0, 1)) * 0.9, 0, 1)).astype(np.uint8), (0, 0), 1.5)


def drop_gaps(label):
    """Some cores lay in the painted gaps and flooded their network: dark, long or thin shapes, no boards."""
    label = np.maximum(label, 0)
    next_name = label.max() + 1
    for k, found in enumerate(ndimage.find_objects(label), 1):
        if found is None:
            continue
        mine = label[found] == k
        ys, xs = np.nonzero(mine)
        tall, wide = np.ptp(np.percentile(ys, [3, 97])), np.ptp(np.percentile(xs, [3, 97]))
        if wide > LARGEST[0] or tall > LARGEST[1] or len(xs) < FULLEST * tall * wide or np.median(bright[found][mine]) < SHADE:
            label[found][mine] = 0
            # A board that leaked in the gap beside it comes back once the thin parts are gone.
            whole = np.pad(mine.astype(np.uint8), 40)
            thick = cv2.morphologyEx(whole, cv2.MORPH_OPEN, np.ones((THINNEST, THINNEST)))[40:-40, 40:-40]
            _, pieces, stats, _ = cv2.connectedComponentsWithStats(thick)
            for p in range(1, len(stats)):
                if stats[p, 4] >= SMALLEST and stats[p, 2] <= LARGEST[0] and stats[p, 3] <= LARGEST[1]:
                    label[found][pieces == p] = next_name
                    next_name += 1
    return label


label = cv2.watershed(cv2.merge([cost] * 3), core.astype(np.int32))
label = np.where(label == -1, -1, drop_gaps(label))
strength = cv2.GaussianBlur(np.maximum(slope, 1.1 * (1 - np.clip(bright / 0.62, 0, 1))), (0, 0), 1.2)
shared = defaultdict(list)
for y, x in zip(*(k + 2 for k in np.nonzero(label[2:-2, 2:-2] == -1))):
    near = set(label[y - 1 : y + 2, x - 1 : x + 2].ravel()) - {-1, 0}
    if len(near) == 2:
        shared[tuple(sorted(near))].append(strength[y - 1 : y + 2, x - 1 : x + 2].max())
parent = list(range(int(label.max()) + 1))


def root(i):
    while parent[i] != i:
        i = parent[i]
    return i


box = {}
for i, found in enumerate(ndimage.find_objects(np.maximum(label, 0)), 1):
    ys, xs = found or (slice(0, 0), slice(0, 0))
    box[i] = np.array([xs.start, ys.start, -xs.stop, -ys.stop])
for (a, b), values in sorted(shared.items(), key=lambda one: np.median(one[1])):
    a, b = root(a), root(b)
    tall = min(-box[a][3] - box[a][1], -box[b][3] - box[b][1])
    if a == b or len(values) < 0.45 * tall or np.median(values) >= JOIN_BELOW:
        continue
    both = np.minimum(box[a], box[b])
    if (-both[2:] - both[:2] <= LARGEST).all():  # a board, not two rows in one
        parent[a], box[b] = b, both
label = np.where(label > 0, np.array([root(i) for i in range(len(parent))])[np.maximum(label, 0)], 0)
label = drop_gaps(label)
# The lines, and what is left of the gaps, go to the board next to them.
for _ in range(6):
    grown = cv2.dilate(label.astype(np.float32), np.ones((3, 3))).astype(np.int32)
    label = np.where(label == 0, grown, label)

tile = []  # middle, half size (uv), mask number
for k in np.unique(label[SIDE // 2 : -SIDE // 2, SIDE // 2 : -SIDE // 2]):
    ys, xs = np.nonzero(label == k)
    if len(xs) < SMALLEST:
        continue
    x0, x1, y0, y1 = np.percentile(xs, 2), np.percentile(xs, 98), np.percentile(ys, 2), np.percentile(ys, 98)
    middle = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    if (middle < SIDE // 2).any() or (middle >= SIDE * 3 // 2).any() or label[int(middle[1]), int(middle[0])] != k:
        continue
    tile.append((middle, np.array([x1 - x0, y1 - y0]) / 2, k))
if len(sys.argv) > 6:  # a picture to look at the cells
    view = paint.copy()
    view[cv2.morphologyEx(label.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0] = (0, 255, 255)
    for middle, half, _ in tile:
        cv2.rectangle(view, tuple(map(int, middle - half)), tuple(map(int, middle + half)), (255, 255, 255), 2)
    cv2.imwrite(sys.argv[6], view[SIDE // 2 - 100 : -SIDE // 2 + 100, SIDE // 2 - 100 : -SIDE // 2 + 100, ::-1])
print("cells in the picture", len(tile), "mean size (px)", np.mean([t[1] * 2 for t in tile], 0).round(1))

# ---------------------------------------------------------------- where the uv repeats them
tree, accessor = read_glb(model)
a, tris = primitive(tree, accessor, material)
places, normals, uvs = a["POSITION"].astype(float), a["NORMAL"].astype(float), a["TEXCOORD_0"].astype(float)
c = places[tris]
face = unit(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]))
roof = tris[face[:, 1] > UP]
face = face[face[:, 1] > UP]
surface = Surface(places, normals, uvs, roof, 600_000)
planted = []
for t, corners in enumerate(roof):
    uv = uvs[corners] * SIDE + SIDE // 2
    m = np.linalg.inv(np.stack([uv[1] - uv[0], uv[2] - uv[0]], 1))
    for number, (middle, _, _) in enumerate(tile):
        low, high = np.ceil((uv.min(0) - middle) / SIDE), np.floor((uv.max(0) - middle) / SIDE)
        for i in range(int(low[0]), int(high[0]) + 1):
            for j in range(int(low[1]), int(high[1]) + 1):
                b = m @ (middle + np.array([i, j]) * SIDE - uv[0])
                if b.min() >= 0 and b.sum() <= 1:
                    planted.append((t, 1 - b.sum(), b[0], b[1], number, i, j))
planted = np.array(planted)
tri, inside, number, turn = planted[:, 0].astype(int), planted[:, 1:4], planted[:, 4].astype(int), planted[:, 5:7]
seeds = surface.at(places, tri, inside)
# Where a row of the roof goes under the next, the same cell is there twice: the upper one stays.
order = np.lexsort((-np.einsum("ij,ij->i", seeds, face[tri]),))
first, keep = {}, []
for k in order:
    name = (number[k], *turn[k])
    twin = [q for q in first.get(name, []) if np.linalg.norm(seeds[q] - seeds[k]) < 0.15]
    if not twin:
        first.setdefault(name, []).append(k)
        keep.append(k)
keep = np.sort(keep)
tri, inside, number, turn, seeds = tri[keep], inside[keep], number[keep], turn[keep], seeds[keep]
print("planted", len(planted), "after the doubles", len(keep))

# ---------------------------------------------------------------- frames and outlines
e1, e2 = places[roof[tri, 1]] - places[roof[tri, 0]], places[roof[tri, 2]] - places[roof[tri, 0]]
u1, u2 = uvs[roof[tri, 1]] - uvs[roof[tri, 0]], uvs[roof[tri, 2]] - uvs[roof[tri, 0]]
det = u1[:, :1] * u2[:, 1:] - u1[:, 1:] * u2[:, :1]
by_u, by_v = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / det, (e2 * u1[:, :1] - e1 * u2[:, :1]) / det
n = face[tri]
z = unit(by_v)  # the painted tips point down the picture
print("tips point down the slope", (z[:, 1] < 0).mean().round(3))
x = np.cross(n, z)
halves = np.array([t[1] for t in tile])[number] / SIDE
width = 2 * halves[:, 0] * np.linalg.norm(by_u, axis=1)
length = 2 * halves[:, 1] * np.linalg.norm(by_v, axis=1)
hand = np.sign((x * by_u).sum(1))
d = control_directions()
N = len(seeds)
steps = np.linspace(0.3, 1.6, 66)
middles = np.array([t[0] for t in tile])[number]
names = np.array([t[2] for t in tile])[number]
q = d[None, :, None] * steps[None, None, :, None]
px = middles[:, None, None] + q * np.stack([halves[:, 0] * hand, halves[:, 1]], 1)[:, None, None] * SIDE
px = np.clip(px.round().astype(int), 0, 2 * SIDE - 1)
own = label[px[..., 1], px[..., 0]] == names[:, None, None]
r = steps[np.maximum(own.cumprod(2).sum(2) - 1, 0)]
# The roof ends before some cells do: they are sawn off there.
scale = np.stack([width, length], 1) * 0.5


def rim(radii):
    p = d[None] * radii[..., None] * scale[:, None]
    return seeds[:, None] + p[..., :1] * x[:, None] + p[..., 1:] * z[:, None]


for share in np.linspace(1, 0.1, 19):
    _, _, off = surface.near(rim(r).reshape(-1, 3), np.repeat(n, CONTROLS, 0), 6)
    r = np.where(off.reshape(N, CONTROLS) > ROOM_BELOW, r * 0.92, r)
rt, rw, _ = surface.near(rim(r).reshape(-1, 3), np.repeat(n, CONTROLS, 0), 6)
size = np.sqrt(width * length)
heights = np.einsum("nkc,nc->nk", surface.at(places, rt, rw).reshape(N, CONTROLS, 3) - seeds[:, None], n) / size[:, None]
# A board is flat: it leans on the steps of the roof beneath it.
q = d[None] * r[..., None]
design = np.concatenate([q, np.ones((N, CONTROLS, 1))], 2)
plane = np.linalg.solve(np.einsum("nka,nkb->nab", design, design) + np.eye(3) * 1e-6, np.einsum("nka,nk->na", design, heights)[..., None])[..., 0]
bearing = np.einsum("nka,na->nk", design, plane)
lifted = np.clip(np.percentile(np.concatenate([heights - bearing, -plane[:, 2:]], 1), 80, 1), 0, 0.08)
heights, raised = bearing + lifted[:, None], plane[:, 2] + lifted
print("steps under the boards (sizes)", np.percentile(np.abs(heights - bearing).max(1), [50, 90]).round(3), "raised", np.percentile(raised, [10, 50, 90]).round(3))
big = r.mean(1) > 0.45
print("sawn to nearly nothing", (~big).sum(), "size (m)", np.median(length).round(3), np.median(width).round(3))
uv0 = surface.at(uvs, tri, inside)
rng = np.random.default_rng(4)
cells = {
    "tri": tri, "inside": inside, "along_edges": edges_of(places, roof, tri, z), "size": np.stack([length, width], 1),
    "lift": rng.uniform(0.75, 1.3, N), "uv": uv0, "uv_across": np.stack([halves[:, 0] * hand, 0 * hand], 1),
    "uv_along": np.stack([0 * hand, halves[:, 1]], 1), "raised": raised, "radii": np.minimum(r, MOST_RADIUS),
    "heights": np.clip(heights, -0.9, 0.9), "seam": surface.at(a["COLOR_0"].astype(float), tri, inside)[:, 0],
}
cells = {k: v[big] for k, v in cells.items()}
write_cells(out, {"places": places, "normals": normals, "tris": roof}, cells, {"kind": "shake"})
