"""Bakes the clouds of the sky: a dozen of clouds with a real volume for each set, lit from three
sides and laid apart on one sheet. The game moves each on its own (cloud_drift.gd).

    python3 bake_clouds.py <set> <folder> [--draft] [--soft]

It writes clouds_<set>.png and clouds_<set>.json, where each cloud is on the sheet. A cloud is a heap
of puffs (big ones, with smaller ones budding from them) carved by noise in a grid. Light is walked
through the grid from the right, from the left and from the side of the viewer; the sheet keeps the
three in R, G and B and the cover in A, so the sky shader can light the same cloud from any place of
the sun with one look at the picture.
"""
import argparse
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

WIDTH, HEIGHT = 4096, 1024
GAP = 12                # empty pixels around each cloud, for the smaller mipmaps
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


def flock(name):
    """The clouds of a set, no two alike: spec and height in pixels before packing."""
    rng = np.random.default_rng({"cumuli": 5, "swept": 8, "veils": 13, "storm": 21}[name])
    out = []
    if name == "cumuli":
        for wide, slope, tall in ((0.95, 0.42, 470), (1.25, 0.6, 400), (0.85, 0.36, 430), (1.5, 0.75, 330)):
            out.append((dict(kind="tower", wide=wide, cores=11, slope=slope, sweep=0.12), tall))
        for wide, slope, tall in ((1.9, 0.8, 215), (1.6, 0.5, 235), (2.2, 0.95, 180), (1.3, 0.6, 210)):
            out.append((dict(kind="heap", wide=wide, cores=9, slope=slope, sweep=0.12), tall))
        for wide, torn, tall in ((2.1, 0.3, 150), (1.7, 0.42, 165), (2.5, 0.36, 130), (1.4, 0.5, 150)):
            out.append((dict(kind="wisp", wide=wide, cores=8, slope=0.7, ragged=1.7, sweep=0.35, torn=torn), tall))
    elif name == "swept":
        for wide, slope, tall in ((1.3, 0.5, 330), (1.9, 0.6, 250), (1.5, 0.45, 290)):
            out.append((dict(kind="tower", wide=wide, cores=9, slope=slope, ragged=1.5, sweep=0.8, torn=0.34), tall))
        for wide, slope, tall in ((2.2, 0.6, 200), (2.6, 0.8, 170), (1.8, 0.5, 210), (2.4, 0.9, 160)):
            out.append((dict(kind="heap", wide=wide, cores=9, slope=slope, ragged=1.5, sweep=0.95, torn=0.34), tall))
        for wide, torn, tall in ((2.8, 0.34, 120), (2.3, 0.45, 130), (3.0, 0.4, 105), (2.0, 0.5, 125)):
            out.append((dict(kind="wisp", wide=wide, cores=8, slope=0.7, ragged=1.8, sweep=1.0, torn=torn), tall))
    elif name == "veils":
        # Long low banks.
        for i in range(13):
            kind = ("tower", "heap", "wisp")[i % 3]
            out.append((dict(kind=kind, wide=rng.uniform(1.5, 2.6), cores=int(rng.integers(8, 13)),
                             slope=rng.uniform(0.5, 0.9), ragged=1.6, torn=rng.uniform(0.3, 0.45), sweep=0.35,
                             dense=11.0, edge=0.08, stretch=rng.uniform(1.8, 3.2)),
                        {"tower": 200, "heap": 150, "wisp": 105}[kind] * rng.uniform(0.85, 1.15)))
    elif name == "storm":
        for i in range(10):
            kind = ("tower", "heap", "tower", "heap", "wisp")[i % 5]
            out.append((dict(kind=kind, wide=rng.uniform(1.5, 2.6), cores=12, slope=rng.uniform(0.6, 1.0), fat=1.1,
                             ragged=1.7, torn=rng.uniform(0.35, 0.5), sweep=0.35, dense=22.0),
                        {"tower": 330, "heap": 250, "wisp": 170}[kind] * rng.uniform(0.9, 1.1)))
    return [(dict(spec, seed=int(rng.integers(1, 999))), tall) for spec, tall in out]


def trim(image, foot):
    """Only the rows and columns with some cloud, and how many rows lie under its base."""
    rows = np.nonzero(image[..., 3].max(1) > 0.01)[0]
    cols = np.nonzero(image[..., 3].max(0) > 0.01)[0]
    below = image.shape[0] - 1 - rows[-1]
    return image[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1], foot - below


def pack(sizes, width, height):
    """Where each picture goes on the sheet, row after row, or None when they do not fit."""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][0])
    spots, x, y, tall = [None] * len(sizes), GAP, GAP, 0
    for i in order:
        h, w = sizes[i]
        if x + w + GAP > width:
            x, y, tall = GAP, y + tall + GAP, 0
        if w + 2 * GAP > width or y + h + GAP > height:
            return None
        spots[i] = (x, y)
        x, tall = x + w + GAP, max(tall, h)
    return spots


GRIDS = _noise_grids()


def halved(image):
    """The picture as the card would make its first mipmap."""
    v = np.asarray(image).astype(np.float32)
    mean = (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4
    return Image.fromarray((mean + 0.5).astype(np.uint8), "RGBA")


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("set")
    ask.add_argument("folder")
    ask.add_argument("--draft", action="store_true", help="a quarter of the size")
    ask.add_argument("--soft", action="store_true", help="half size, for a land with soft clouds")
    args = ask.parse_args()
    share = 4 if args.draft else 1
    width, height = WIDTH // share, HEIGHT // share
    jobs = flock(args.set)
    with ProcessPoolExecutor(3) as pool:
        baked = [(spec, *trim(image, foot)) for spec, image, foot in
                 pool.map(bake_cloud, [(spec, tall / share) for spec, tall in jobs])]
    # The largest scale at which they all fit.
    for scale in np.arange(1.3, 0.3, -0.02):
        sizes = [(int(im.shape[0] * scale), int(im.shape[1] * scale)) for _, im, _ in baked]
        spots = pack(sizes, width, height)
        if spots:
            break
    print(f"{args.set}: {len(baked)} clouds, scale {scale:.2f}")
    sheet = np.zeros((height, width, 4), np.float32)
    listed = []
    for (spec, image, foot), (h, w), (x, y) in zip(baked, sizes, spots):
        small = ndimage.zoom(image, (h / image.shape[0], w / image.shape[1], 1), order=1)[:h, :w]
        sheet[y:y + small.shape[0], x:x + small.shape[1]] = small
        listed.append({"kind": spec["kind"], "rect": [round(v, 5) for v in (x / width, y / height, w / width, h / height)],
                       "aspect": round(w / h, 3), "foot": round(foot * scale / h, 3)})
    cover = np.clip(sheet[..., 3:], 0, 1)
    light = sheet[..., :3] / np.maximum(cover, 1e-3)
    # Outside the clouds the light of the nearest one goes on: no dark rim when the picture shrinks.
    void = cover[..., 0] < 0.02
    rows, cols = ndimage.distance_transform_edt(void, return_distances=False, return_indices=True)
    light = light[rows, cols]
    done = (np.clip(np.concatenate([light, cover], -1), 0, 1) * 255 + 0.5).astype(np.uint8)
    image = Image.fromarray(done, "RGBA")
    if args.soft:
        image = halved(image)
    name = os.path.join(args.folder, f"clouds_{args.set}" + ("_soft" if args.soft else ""))
    image.save(name + ".png")
    with open(name + ".json", "w", encoding="utf-8") as out:
        json.dump({"clouds": listed}, out, indent=1)
        out.write("\n")


if __name__ == "__main__":
    main()
