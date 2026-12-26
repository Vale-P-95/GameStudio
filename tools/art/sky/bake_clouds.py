"""Bakes the cloud belts of the sky: clouds with a real volume, lit from three sides, laid on a strip
that goes once around half of the sky.

    python3 bake_clouds.py <belt> <out.png> [--draft]

Each cloud is a heap of puffs (big ones, with smaller ones budding from them) carved by noise in
a grid. Light is walked through the grid from the right, from the left and from the side of the
viewer; the strip keeps the three in R, G and B and the cover in A, so the sky shader can light the
same cloud from any place of the sun with one look at the picture.
"""
import argparse
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

SPAN = 180.0            # degrees of bearing covered by the strip: it repeats twice around
TOP = 45.0              # degrees above the horizon at its upper edge
WIDTH, HEIGHT = 4096, 1024
MARGIN = 0.19           # how far from a puff the noise can still find cloud
CELLS = 128             # side of the grids of noise
LIGHTS = {"right": (0.80, 0.55, -0.25), "left": (-0.80, 0.55, -0.25), "front": (0.0, 0.55, -0.83)}


def _noise_grids():
    """Two periodic grids: round cells (1 in the middle of a puff) and a soft fractal noise."""
    rng = np.random.default_rng(77)
    axis = (np.arange(CELLS) + 0.5) / CELLS
    puffs = np.zeros((CELLS,) * 3, np.float32)
    grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1).reshape(-1, 3)
    for count, weight in ((4, 0.55), (8, 0.3), (16, 0.15)):
        seeds = (np.stack(np.meshgrid(*[np.arange(count)] * 3, indexing="ij"), -1).reshape(-1, 3)
                 + rng.random((count ** 3, 3))) / count
        near = cKDTree(seeds % 1.0, boxsize=1.0).query(grid, workers=1)[0] * count
        puffs += weight * np.clip(1.0 - near, 0, 1).reshape(puffs.shape).astype(np.float32)
    soft = np.zeros_like(puffs)
    for count, weight in ((4, 0.5), (8, 0.27), (16, 0.15), (32, 0.08)):
        soft += weight * ndimage.zoom(rng.random((count,) * 3).astype(np.float32), CELLS // count,
                                      order=3, mode="grid-wrap", grid_mode=True)
    return puffs, soft


def _look(grid, x, y, z, often):
    """Reads a periodic grid, blending between its points."""
    at = [np.asarray(c, np.float32) * often * CELLS for c in (x, y, z)]
    shape = np.broadcast_shapes(*[a.shape for a in at])
    return ndimage.map_coordinates(grid, [np.broadcast_to(a, shape) for a in at], order=1,
                                   mode="grid-wrap", output=np.float32)


def _puffs(rng, spec):
    """Centres and radii: a row of big puffs, tallest near the middle, then two rounds of buds."""
    half = spec["wide"]
    count = spec.get("cores", 9)
    out = []
    peak = rng.uniform(-0.35, 0.35) * half
    for i in range(count):
        x = half * (2 * (i + rng.uniform(0.2, 0.8)) / count - 1) * 0.86
        # The two ends thin out instead of stopping like a wall.
        end = min(1.0, (1.0 - abs(x) / half) * 3.2 + 0.12)
        tall = max(0.16 * end, math.exp(-((x - peak) / (half * spec.get("slope", 0.55))) ** 2) * rng.uniform(0.75, 1.0))
        r = min(0.30, (0.10 + 0.06 * end) + 0.20 * tall) * spec.get("fat", 1.0) * (0.55 + 0.45 * end)
        for step in np.arange(r * 0.55, max(tall - r, r * 0.56), r * 0.85):
            out.append((x + rng.normal(0, 0.05), step, rng.normal(0, 0.16), r * rng.uniform(0.8, 1.1) * (1.08 - 0.35 * step)))
    for share, buds in ((0.52, 9), (0.48, 7)):
        parents = out[-900:] if share > 0.5 else [p for p in out if p[3] < 0.2]
        young = []
        for x, y, z, r in parents:
            for _ in range(buds):
                way = rng.normal(0, 1, 3)
                way[1] = abs(way[1]) * 0.9 - 0.25
                way /= np.linalg.norm(way)
                small = r * share * rng.uniform(0.65, 1.15)
                young.append((x + way[0] * r * 0.92, y + way[1] * r * 0.92, z + way[2] * r * 0.92, small))
        out += young
    return np.array([p for p in out if p[1] > -0.03], np.float32)


def bake_cloud(job):
    """One cloud seen from afar: an image [rows, columns, (right, left, front, cover)]."""
    spec, tall_px = job
    rng = np.random.default_rng(spec["seed"])
    cell = 1.0 / min(max(tall_px * 0.62, 60), spec.get("grid", 215))
    half = spec["wide"] + 0.60
    # Never more than about forty million cells, whatever the size: the workers share the memory.
    cell = max(cell, (1.55 * 2 * half * 1.7 / 1.4 / 4.0e7) ** (1 / 3))
    xs = np.arange(-half, half, cell, dtype=np.float32)
    ys = np.arange(-0.10, 1.45, cell, dtype=np.float32)
    zs = np.arange(-0.85, 0.85, cell * 1.4, dtype=np.float32)
    body = np.full((len(ys), len(xs), len(zs)), -0.5, np.float32)
    for x, y, z, r in _puffs(rng, spec):
        box = []
        for axis, c in ((ys, y), (xs, x), (zs, z)):
            box.append(slice(max(int(np.searchsorted(axis, c - r - MARGIN)), 0), int(np.searchsorted(axis, c + r + MARGIN))))
        if any(b.stop <= b.start for b in box):
            continue
        away = np.sqrt((ys[box[0]][:, None, None] - y) ** 2 + (xs[box[1]][None, :, None] - x) ** 2
                       + (zs[box[2]][None, None, :] - z) ** 2)
        part = body[box[0], box[1], box[2]]
        np.maximum(part, r - away, out=part)
    X, Y, Z = xs[None, :, None], ys[:, None, None], zs[None, None, :]
    near = body > -MARGIN
    where = np.nonzero(near)
    px, py, pz = xs[where[1]] + spec["seed"] * 0.37, ys[where[0]], zs[where[2]] + spec["seed"] * 0.11
    puffs, soft = GRIDS
    carve = (_look(puffs, px, py, pz, 0.9) - 0.42) * 0.17 + (_look(puffs, px, py, pz, 2.6) - 0.42) * 0.07
    carve += (_look(soft, px, py, pz, 1.4) - 0.5) * 0.16 * spec.get("ragged", 1.0)
    # The base is nearly flat, a little torn.
    floor = (py - 0.02 - spec.get("torn", 0.16) * (_look(soft, px, py * 0, pz, 0.7) - 0.5) - 0.08 * (_look(puffs, px, py, pz, 2.2) - 0.4)) * 0.8
    value = np.minimum(body[where] + carve, floor)
    rho = np.zeros_like(body)
    rho[where] = np.clip(value / spec.get("edge", 0.045), 0, 1) * spec.get("dense", 26.0)
    del body, near
    faces = [_shine(rho, way, (ys[1] - ys[0], xs[1] - xs[0], zs[1] - zs[0])) for way in LIGHTS.values()]
    step = zs[1] - zs[0]
    # From the viewer (low z) into the cloud.
    before = np.cumsum(rho, axis=2) - rho
    seen = np.exp(-before * step) * (1.0 - np.exp(-rho * step))
    cover = seen.sum(2)
    out = np.stack([(seen * f).sum(2) / np.maximum(cover, 1e-4) for f in faces] + [cover], -1)
    out = out[::-1]
    # To the size it has in the sky.
    size = tall_px / (1.0 / cell)
    lit = ndimage.zoom(out * np.concatenate([np.repeat(cover[::-1][..., None], 3, -1), np.ones_like(cover)[..., None]], -1),
                       (size, size * spec.get("stretch", 1.0), 1), order=1)
    return spec, _weather(lit.astype(np.float32), spec, tall_px), int(round(0.10 * tall_px))


def _weather(image, spec, tall_px):
    """Fine torn edges, and for a windy land the heads dragged downwind into tails."""
    puffs, soft = GRIDS
    room = int(max(tall_px, 40.0) * 3.2 * spec.get("sweep", 0.0))
    image = np.pad(image, ((0, 0), (room, room), (0, 0)))
    rows, cols = image.shape[:2]
    y, x = np.mgrid[0:rows, 0:cols].astype(np.float32)
    seed = spec["seed"] * 0.173
    size = max(tall_px, 40.0)
    grain = _look(soft, x / 260.0, y / 260.0, np.float32(seed), 1.0) - 0.5
    fine = _look(puffs, x / 150.0, y / 150.0, np.float32(seed), 1.0) - 0.4
    dx, dy = (grain * 0.05 + fine * 0.025) * size, (fine * 0.05) * size
    sweep = spec.get("sweep", 0.0)
    if sweep:
        up = np.clip((rows - y) / size, 0, 1.4)
        streak = _look(soft, x / (size * 6.0), y / (size * 0.55), np.float32(seed + 0.3), 1.0) - 0.5
        dx = dx - sweep * size * (up ** 1.6 * 0.8 + streak * 0.5)
    at = [np.clip(y + dy, 0, rows - 1), x + dx]
    out = np.stack([ndimage.map_coordinates(image[..., c], at, order=1, mode="constant") for c in range(4)], -1)
    if sweep:
        # Tails: what the wind pulls off, longer where the streaks let it.
        reach = int(size * 1.6 * sweep)
        tail = out.copy()
        fall = np.float32(math.exp(-2.2 / reach))
        for c in range(1, cols):
            tail[:, c] = np.maximum(tail[:, c], tail[:, c - 1] * fall)
        thin = _look(soft, x / (size * 9.0), y / (size * 0.34), np.float32(seed + 0.7), 1.0)
        keep = np.clip((tail[..., 3] - (1.0 - thin) * 1.35 + 0.10) * 3.0, 0, 1)[..., None]
        blown = tail / np.maximum(tail[..., 3:], 1e-4) * keep
        # Only the bare sky takes the tail: it goes behind what the cloud already covers.
        out = out + blown * (1.0 - np.clip(out[..., 3:], 0, 1))
    return out


def _shine(rho, way, cell):
    """Light that reaches every cell from `way` (x, y, z), walking slice after slice."""
    way = np.array([way[1], way[0], way[2]])            # axes of the grid: y, x, z
    way = way / np.linalg.norm(way)
    main = int(np.argmax(np.abs(way / np.array(cell))[1:])) + 1
    others = [a for a in range(3) if a != main]
    count = rho.shape[main]
    order = range(count - 1, -1, -1) if way[main] > 0 else range(count)
    length = cell[main] / abs(way[main])
    shift = [-way[a] * length / cell[a] for a in others]
    thick = np.zeros([rho.shape[a] for a in others], np.float32)
    out = np.empty_like(rho)
    index = [slice(None)] * 3
    last = np.zeros_like(thick)
    for i in order:
        index[main] = i
        here = rho[tuple(index)]
        thick = ndimage.shift(thick + last * length, shift, order=1, mode="constant", prefilter=False)
        last = here
        out[tuple(index)] = thick
    # Three bounces inside the cloud, each reaching deeper and paler.
    return 0.60 * np.exp(-0.75 * out) + 0.26 * np.exp(-0.16 * out) + 0.14 * np.exp(-0.035 * out)


def lay(strip, cloud, foot, bearing, climb, scale):
    """Sets a cloud on the strip, over what is already there."""
    rows, cols = cloud.shape[:2]
    left = int(bearing / SPAN * strip.shape[1]) - cols // 2
    bottom = strip.shape[0] - int(climb * scale) + foot
    top = bottom - rows
    a, b = max(top, 0), min(bottom, strip.shape[0])
    if a >= b:
        return
    columns = np.arange(left, left + cols) % strip.shape[1]
    part = cloud[a - top:b - top]
    under = strip[a:b][:, columns]
    strip[a:b, columns] = part + under * (1.0 - part[..., 3:])


def belt(name, scale):
    """The clouds of a belt, far ones first: spec, bearing, climb of the base, height (degrees)."""
    rng = np.random.default_rng({"cumuli": 5, "swept": 8, "veils": 13, "storm": 21}[name])
    out = []
    if name == "cumuli":
        # Along the horizon small far heaps, in groups; then a few towers; then loose clouds above.
        for i in range(20):
            if rng.random() < 0.25:
                continue
            tall = rng.uniform(1.6, 5.0)
            out.append((dict(wide=rng.uniform(1.0, 2.6), cores=int(rng.integers(5, 12)), slope=rng.uniform(0.35, 0.9)), (i + rng.uniform(0, 0.9)) * SPAN / 20, rng.uniform(-0.5, 0.9), tall))
        for bearing, tall, wide, slope in ((12, 19, 1.0, 0.42), (31, 9, 1.7, 0.6), (74, 13, 1.5, 0.5), (92, 23, 0.9, 0.5), (112, 10, 1.9, 0.8), (150, 15, 1.25, 0.45)):
            out.append((dict(wide=wide, cores=11, slope=slope, sweep=0.12), bearing, rng.uniform(0.3, 1.6), tall))
        for bearing, climb, tall, wide in ((48, 13, 5.5, 2.0), (60, 20, 3.2, 1.6), (128, 16, 7.0, 1.7), (168, 21, 5.0, 2.1), (5, 24, 3.4, 1.8), (146, 25, 2.6, 1.6)):
            out.append((dict(wide=wide, cores=8, slope=0.7, ragged=1.6, sweep=0.35, torn=0.3), bearing, climb, tall))
    elif name == "swept":
        for i in range(16):
            if rng.random() < 0.3:
                continue
            out.append((dict(wide=rng.uniform(1.4, 3.4), cores=8, slope=0.8, sweep=0.3), (i + rng.uniform(0, 0.9)) * SPAN / 16, rng.uniform(-0.3, 1.2), rng.uniform(1.2, 3.2)))
        for bearing, climb, tall, wide in ((22, 3, 7, 1.9), (66, 2, 12, 1.3), (118, 4, 6.5, 2.2), (155, 2, 9.5, 1.5), (40, 13, 5.5, 2.6), (92, 11, 5, 2.4),
                                           (140, 15, 7.5, 2.3), (176, 12, 5, 2.5), (8, 21, 6, 2.8), (70, 19, 5, 2.6), (112, 22, 5.5, 2.7), (160, 22, 4.5, 2.6)):
            out.append((dict(wide=wide, cores=9, slope=0.55, ragged=1.5, sweep=0.95, torn=0.34), bearing, climb, tall))
    elif name == "veils":
        # Long low banks, one over the other: thin ones near the horizon, broad ones above.
        for climb, tall, count in ((0.0, 1.0, 8), (1.8, 1.5, 7), (4.4, 2.3, 6), (8.4, 3.4, 5), (14.0, 4.4, 4), (21.0, 5.0, 2)):
            for i in range(count):
                out.append((dict(wide=rng.uniform(1.5, 2.6), cores=int(rng.integers(8, 13)), slope=rng.uniform(0.5, 0.9), ragged=1.6, torn=0.34, sweep=0.35, dense=11.0, edge=0.08,
                                 stretch=rng.uniform(2.0, 3.4)),
                            (i + rng.uniform(0, 0.9)) * SPAN / count, climb * rng.uniform(0.85, 1.15), tall * rng.uniform(0.6, 1.25)))
    elif name == "storm":
        for climb, tall, count in ((0.0, 6, 9), (3.5, 10, 7), (10, 13, 6), (18, 12, 6), (27, 14, 5)):
            for i in range(count):
                out.append((dict(wide=rng.uniform(1.7, 2.8), cores=12, slope=rng.uniform(0.6, 1.0), fat=1.1, ragged=1.7, torn=0.4, sweep=0.35, dense=22.0),
                            (i + rng.uniform(0, 0.9)) * SPAN / count, climb * rng.uniform(0.8, 1.2), tall * rng.uniform(0.75, 1.2)))
    return [(dict(spec, seed=int(rng.integers(1, 999))), a, b, c) for spec, a, b, c in out]


GRIDS = _noise_grids()


def halved(image):
    """The picture as the card would make its first mipmap."""
    v = np.asarray(image).astype(np.float32)
    mean = (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4
    return Image.fromarray((mean + 0.5).astype(np.uint8), "RGBA")


def main():
    ask = argparse.ArgumentParser(description=__doc__)
    ask.add_argument("belt")
    ask.add_argument("out")
    ask.add_argument("--draft", action="store_true")
    ask.add_argument("--soft", action="store_true", help="half size, for a land with belt_soft over 1")
    args = ask.parse_args()
    share = 4 if args.draft else 1
    width, height = WIDTH // share, HEIGHT // share
    scale = height / TOP
    clouds = belt(args.belt, scale)
    strip = np.zeros((height, width, 4), np.float32)
    with ProcessPoolExecutor(3) as pool:
        baked = pool.map(bake_cloud, [(c[0], c[3] * scale) for c in clouds])
        for (spec, bearing, climb, tall), (_, image, foot) in zip(clouds, baked):
            lay(strip, image, foot, bearing, climb, scale)
    cover = np.clip(strip[..., 3:], 0, 1)
    light = strip[..., :3] / np.maximum(cover, 1e-3)
    # Outside the clouds the light of the nearest one goes on: no dark rim when the picture shrinks.
    void = cover[..., 0] < 0.02
    if void.any():
        rows, cols = ndimage.distance_transform_edt(void, return_distances=False, return_indices=True)
        light = light[rows, cols]
    done = (np.clip(np.concatenate([light, cover], -1), 0, 1) * 255 + 0.5).astype(np.uint8)
    image = Image.fromarray(done, "RGBA")
    if args.soft:
        image = halved(image)
    image.save(args.out)


if __name__ == "__main__":
    main()
