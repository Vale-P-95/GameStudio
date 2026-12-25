"""Cells of a creature whose skin was painted from seeds (squame.py of the Tarantasio): the very cells of the paint.

creatura.py game_folder skin.png normal.jpeg out.celle      (game_folder: tarantasio.glb and tarantasio_rigged.glb)
The seeds come back exactly, because the painter draws them from a fixed random seed on the same mesh.
Where nothing is painted (spines, claws, fin) nothing grows: the paint itself is the mask. The head is left out.
"""
import sys

import cv2
import numpy as np
import trimesh
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree

from comune import CONTROLS, Surface, bilinear, control_directions, edges_of, load_rgb, primitive, read_glb, smoother, unit, weld, write_cells

HEAD_END, FULL_FROM = 0.245, 0.33  # shares of the length from the snout: no cells before, full height after
FAINTEST = 0.10  # least darkness of the painted border against the middle of the cell
FLATTEST = 0.55  # least agreement of the normals under a cell
DEEPEST, DEEPEST_BELLY = 0.36, 0.2  # farthest skin from the plane of a cell, in sizes: past it the cell wraps a spine
BELLY_LIFT = 0.4  # the bestiary wants the belly soft
SMOOTH_NORMALS = 8
PATCH, PATCHES_ACROSS = 32, 64  # side of the little pictures and how many in a row

game, skin, relief, out = sys.argv[1:5]
tree, accessor = read_glb(game + "/tarantasio_rigged.glb")
a, tris = primitive(tree, accessor, "M_Tarantasio")
places, normals, uvs = a["POSITION"].astype(float), a["NORMAL"].astype(float), a["TEXCOORD_0"].astype(float)
source = max(trimesh.load(game + "/tarantasio.glb", process=False).geometry.values(), key=lambda g: len(g.faces))
print("rigged and still meshes agree within", np.abs(np.asarray(source.vertices) - places).max())
low, high = places[:, 2].min(), places[:, 2].max()


def along_body(p):
    return (high - p[:, 2]) / (high - low)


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

# ---------------------------------------------------------------- outlines: the borders between seeds, as painted
surface = Surface(places, normals, uvs, tris)
inside = surface.weights(tri, seeds)
n = unit(surface.at(smooth_normals, tri, inside))
z = surface.at(ways, tri, inside)
z = unit(z - n * (z * n).sum(1, keepdims=True))
x = np.cross(n, z)
near = cKDTree(seeds)
_, others = near.query(seeds, 25, workers=-1)
between = seeds[others[:, 1:]] - seeds[:, None]
d = control_directions()
rays = d[None, :, :1] * x[:, None] + d[None, :, 1:] * z[:, None]
reach = np.einsum("nkc,njc->nkj", rays, between)
r = np.where(reach > 1e-6, (between**2).sum(2)[:, None] / (2 * np.maximum(reach, 1e-6)), 9.0).min(2)
r = np.minimum(r, size[:, None] * 0.95)
width = length = size

# ---------------------------------------------------------------- the skin under each outline
paint_side = load_rgb(skin).shape[0]
N = len(seeds)
facing = np.repeat(n, CONTROLS, 0)
rim = (seeds[:, None] + rays * r[..., None]).reshape(-1, 3)
rt, rw, rd = surface.near(rim, facing)
found = surface.at(places, rt, rw).reshape(N, CONTROLS, 3)
heights = np.einsum("nkc,nc->nk", found - seeds[:, None], n) / size[:, None]
agree = np.einsum("nkc,nc->nk", surface.at(normals, rt, rw).reshape(N, CONTROLS, 3), n).min(1)
own = surface.island[tri][:, None]
rim_same = surface.island[rt].reshape(N, CONTROLS) == own
inner = (seeds[:, None] + rays * r[..., None] * 0.6).reshape(-1, 3)
it, iw, _ = surface.near(inner, facing)
inner_same = surface.island[it].reshape(N, CONTROLS) == own
uv0 = surface.at(uvs, tri, inside)
rim_uv, inner_uv = surface.at(uvs, rt, rw).reshape(N, CONTROLS, 2), surface.at(uvs, it, iw).reshape(N, CONTROLS, 2)
# One flat frame of uv for each cell, fitted on the points of its own island.
q = np.concatenate([d[None] * r[..., None], d[None] * r[..., None] * 0.6], 1)
to = np.concatenate([rim_uv, inner_uv], 1) - uv0[:, None]
weight = np.concatenate([rim_same, inner_same], 1).astype(float)
gram = np.einsum("nk,nka,nkb->nab", weight, q, q) + np.eye(2) * 1e-7
frame = np.linalg.solve(gram, np.einsum("nk,nka,nkb->nab", weight, q, to))
error = np.linalg.norm(np.einsum("nka,nab->nkb", q, frame) - to, axis=2) * weight
error = error.max(1) / np.maximum(np.linalg.norm(frame, axis=(1, 2)) * size, 1e-9)
print("cells over an island border", (~rim_same).any(1).sum(), "frame error", np.percentile(error, [50, 80, 95]).round(3), "islands", len(np.unique(surface.island)))
texels = np.linalg.norm(frame, axis=2).mean(1) * size * paint_side
print("texels of the skin across a cell", np.percentile(texels, [10, 50, 90]).round(1))
# Four cells in five meet a seam or a strong bend of the uv, so all of them get their own picture.
seam = np.ones(N, bool)

# ---------------------------------------------------------------- mask
paint = load_rgb(skin).astype(np.float32)
light = paint.mean(2)
light_of = lambda uv: bilinear(light, uv.reshape(-1, 2)).reshape(N, CONTROLS)
contrast = 1 - np.median(light_of(rim_uv), 1) / np.maximum(np.median(light_of(inner_uv), 1), 1)
f = along_body(seeds)
head, bare, bent = f < HEAD_END, contrast < FAINTEST, (agree < FLATTEST) | (np.abs(heights).max(1) > np.where(belly, DEEPEST_BELLY, DEEPEST))
keep = ~(head | bare | bent)
print("left out: head", head.sum(), "no painted border", (bare & ~head).sum(), "too bent", (bent & ~bare & ~head).sum(), "kept", keep.sum())
print("on a seam of the uv", (seam & keep).sum(), "belly", (belly & keep).sum())
ramp = np.clip((f - HEAD_END) / (FULL_FROM - HEAD_END), 0, 1)
lift = (0.15 + 0.85 * ramp * ramp * (3 - 2 * ramp)) * np.where(belly, BELLY_LIFT, 1.0)
# A small picture for each cell, taken from the skin through the right triangles: no seam, no stretch.
cut = np.flatnonzero(seam & keep)
extent = (r[cut] / size[cut, None] * 2).max(1) * PATCH / (PATCH - 3)
grid = (np.arange(PATCH) + 0.5) / PATCH * 2 - 1
gx, gz = np.meshgrid(grid, grid)
flat_q = np.stack([gx.ravel(), gz.ravel()], 1)
spot = flat_q[None] * (extent * size[cut] * 0.5)[:, None, None]
where = (seeds[cut, None] + spot[..., :1] * x[cut, None] + spot[..., 1:] * z[cut, None]).reshape(-1, 3)
pt, pw, _ = surface.near(where, np.repeat(n[cut], PATCH * PATCH, 0), 6)
puv = surface.at(uvs, pt, pw)
colour = bilinear(paint, puv)
bump = bilinear(load_rgb(relief).astype(np.float32), puv) / 127.5 - 1
e1, e2 = (places[tris[:, k]] - places[tris[:, 0]] for k in (1, 2))
u1, u2 = (uvs[tris[:, k]] - uvs[tris[:, 0]] for k in (1, 2))
turn = np.where(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0] < 0, -1.0, 1.0)[:, None]
across_u = unit((e1 * u2[:, 1:] - e2 * u1[:, 1:]) * turn)[pt]
up_v = unit((e1 * u2[:, :1] - e2 * u1[:, :1]) * turn)[pt]  # against v: the green of the map
lean = across_u * bump[:, :1] + up_v * bump[:, 1:2]
mine = np.repeat(np.arange(len(cut)), PATCH * PATCH)
local = np.stack([(lean * x[cut][mine]).sum(1), -(lean * z[cut][mine]).sum(1), np.maximum(bump[:, 2], 0.05)], 1)
rows = int(np.ceil(len(cut) / PATCHES_ACROSS))


def sheet(values):
    v = np.zeros((rows * PATCHES_ACROSS, PATCH, PATCH, 3), np.float32)
    v[: len(cut)] = values.reshape(len(cut), PATCH, PATCH, 3)
    v = v.reshape(rows, PATCHES_ACROSS, PATCH, PATCH, 3).transpose(0, 2, 1, 3, 4)
    return v.reshape(rows * PATCH, PATCHES_ACROSS * PATCH, 3).clip(0, 255).astype(np.uint8)[..., ::-1]


base = out.rsplit(".", 1)[0]
cv2.imwrite(base + "_toppe_colore.png", sheet(colour))
cv2.imwrite(base + "_toppe_normali.png", sheet((unit(local) + 1) * 127.5))
half = size[:, None] * 0.5
uv_across, uv_along = frame[:, 0] * half, frame[:, 1] * half
order = np.arange(len(cut))
whole = np.array([PATCHES_ACROSS, rows], float)
uv0[cut] = (np.stack([order % PATCHES_ACROSS, order // PATCHES_ACROSS], 1) + 0.5) / whole
uv_across[cut] = np.stack([0.5 / extent / whole[0], 0 * extent], 1)
uv_along[cut] = np.stack([0 * extent, 0.5 / extent / whole[1]], 1)
cells = {
    "tri": tri, "inside": inside, "along_edges": edges_of(places, tris, tri, z), "size": np.stack([length, width], 1), "lift": lift,
    "uv": uv0, "uv_across": uv_across, "uv_along": uv_along, "raised": np.zeros(N), "radii": r / half,
    "heights": np.clip(heights, -0.6, 0.6), "seam": seam * 2.0,
}
cells = {k: v[keep] for k, v in cells.items()}
mesh = {"places": places, "normals": smooth_normals, "tris": tris, "bones": a["JOINTS_0"], "weights": a["WEIGHTS_0"]}
write_cells(out, mesh, cells, {"kind": "scale", "radius_mean": float((r / half)[keep].mean())})
