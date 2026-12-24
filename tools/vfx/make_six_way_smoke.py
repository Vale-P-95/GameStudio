"""Paints the two sheets of SixWaySmoke (src/vfx/six_way_smoke.gd) from a small volume of smoke.

One puff is grown, rolled and torn apart in a box of numbers, 64 moments of its life. For each
moment the light of six lamps (right, left, top, bottom, front, back) is carried through the
smoke and looked at from the front. What comes out is stored as

  six_way_smoke_a.png   R = lit from the right, G = from above, B = from the front, A = opacity
  six_way_smoke_b.png   R = lit from the left, G = from below, B = from behind

both 8 x 8 cells, read by Godot as a stack of 64 slices (Texture3D), so that the card blends
between two moments by itself. Light values are linear, not colours.

  python3 tools/vfx/make_six_way_smoke.py                 # writes the two sheets
  python3 tools/vfx/make_six_way_smoke.py --check         # only measures the ones on disk

Needs numpy and Pillow. Same seed, same picture. About three minutes on two cores.
"""

import argparse
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

GRID = 8
FRAMES = GRID * GRID
SEED = 11
LOBES = 18
NOISE_SIDE = 96
OUT = Path(__file__).resolve().parents[2] / "assets/art/textures/vfx"
NAMES = ("six_way_smoke_a.png", "six_way_smoke_b.png")

_noise: dict[str, np.ndarray] = {}


def smoothstep(low: float, high: float, x):
    t = np.clip((x - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def cell_noise(rng: np.random.Generator, cells: int) -> np.ndarray:
    """Round bumps that tile: 1 in the middle of a bump, 0 in the creases between them."""
    points = rng.random((cells, cells, cells, 3))
    axis = (np.arange(NOISE_SIDE) + 0.5) * cells / NOISE_SIDE
    where = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    home = np.floor(where).astype(int)
    nearest = np.full(where.shape[:3], 9.0)
    for step in np.ndindex(3, 3, 3):
        cell = home + np.array(step) - 1
        wrapped = cell % cells
        spot = cell + points[wrapped[..., 0], wrapped[..., 1], wrapped[..., 2]]
        nearest = np.minimum(nearest, ((spot - where) ** 2).sum(-1))
    return np.clip(1.0 - nearest, 0.0, 1.0).astype(np.float32)


def look_up(volume: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Reads a tiling volume at `p` (one unit = one tile), blended between its cells."""
    p = p * NOISE_SIDE
    base = np.floor(p).astype(np.int32)
    part = (p - base).astype(np.float32)
    total = np.zeros(p.shape[:-1], np.float32)
    for corner in np.ndindex(2, 2, 2):
        weight = np.ones(p.shape[:-1], np.float32)
        index = []
        for axis in range(3):
            share = part[..., axis]
            weight *= share if corner[axis] else 1.0 - share
            index.append((base[..., axis] + corner[axis]) % NOISE_SIDE)
        total += weight * volume[index[0], index[1], index[2]]
    return total


def prepare() -> None:
    rng = np.random.default_rng(SEED)
    _noise["big"] = cell_noise(rng, 4)
    _noise["mid"] = cell_noise(rng, 8)
    _noise["small"] = cell_noise(rng, 16)
    # Lobes of the puff: directions spread evenly over a ball, a little shaken.
    turn = np.arange(LOBES) * math.pi * (3.0 - math.sqrt(5.0))
    height = 1.0 - 2.0 * (np.arange(LOBES) + 0.5) / LOBES
    ring = np.sqrt(1.0 - height**2)
    ways = np.stack([ring * np.cos(turn), height, ring * np.sin(turn)], -1)
    ways += rng.normal(0.0, 0.17, ways.shape)
    _noise["ways"] = ways * rng.uniform(0.7, 1.1, (LOBES, 1))
    _noise["sizes"] = rng.uniform(0.2, 0.38, LOBES)


def density(life: float, side: int) -> np.ndarray:
    """Smoke in the box at `life` (0 to 1), axes x right, y up, z toward the eye."""
    axis = ((np.arange(side) + 0.5) / side * 2.0 - 1.0).astype(np.float32)
    p = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    spread = 0.38 + 0.15 * life**0.7
    grown = 1.0 + 0.06 * life
    # Every lobe turns about its own spot: that is the rolling of the billows.
    shell = np.full(p.shape[:3], 9.0, np.float32)
    for way, size in zip(_noise["ways"], _noise["sizes"]):
        spot = way * spread * np.array([1.0, 0.95, 0.9])
        gap = np.sqrt(((p - spot) ** 2).sum(-1)) - size * grown
        # A soft union, so that lobes melt into one another.
        near = np.clip(0.5 + 0.5 * (shell - gap) / 0.05, 0.0, 1.0)
        shell = shell * (1.0 - near) + gap * near - 0.05 * near * (1.0 - near)
    # The bumps ride outward with the smoke and roll: from below the middle, over the top.
    radius = np.sqrt((p**2).sum(-1, keepdims=True)) + 1e-4
    q = p * (1.0 - 0.34 * life / (radius + 0.35))
    roll = 0.9 * life * (1.0 - np.clip(radius[..., 0], 0.0, 1.0) * 0.6)
    turn_c, turn_s = np.cos(roll), np.sin(roll)
    q = np.stack(
        [q[..., 0] * turn_c - q[..., 1] * turn_s, q[..., 0] * turn_s + q[..., 1] * turn_c, q[..., 2]],
        -1,
    )
    big = look_up(_noise["big"], q * 0.5 + np.array([0.0, -0.10 * life, 0.05 * life]))
    mid = look_up(_noise["mid"], q * 0.5 + np.array([0.3, -0.16 * life, 0.10 * life]))
    small = look_up(_noise["small"], q * 0.55 + np.array([0.7, -0.24 * life, 0.18 * life]))
    bumps = 0.6 * big + 0.28 * mid + 0.12 * small
    skin = shell - 0.42 * (bumps - 0.56)
    # With age the skin softens and the creases open into holes.
    tear = float(smoothstep(0.3, 1.0, life))
    skin += tear * 2.2 * np.maximum(0.76 - 0.45 * big - 0.38 * mid - 0.17 * small, 0.0)
    smoke = 1.0 - smoothstep(-0.07 - 0.2 * life, 0.02 + 0.04 * life, skin)
    # Nothing reaches the edge of the card.
    reach = np.sqrt(p[..., 0] ** 2 + p[..., 1] ** 2)
    return smoke * (1.0 - smoothstep(0.86, 0.98, reach)) * (1.0 - smoothstep(0.86, 0.98, abs(p[..., 2])))


def let_through(depth: np.ndarray) -> np.ndarray:
    """Light left after `depth` of smoke; the slow terms stand for light that bounced inside."""
    return 0.62 * np.exp(-depth) + 0.27 * np.exp(-0.32 * depth) + 0.11 * np.exp(-0.08 * depth)


def blur(picture: np.ndarray, sigma: float) -> np.ndarray:
    span = np.arange(-int(sigma * 3), int(sigma * 3) + 1)
    kernel = np.exp(-(span**2) / (2.0 * sigma**2))
    kernel /= kernel.sum()
    for axis in (0, 1):
        picture = np.apply_along_axis(np.convolve, axis, picture, kernel, "same")
    return picture


def frame(job: tuple[int, int, int]) -> tuple[np.ndarray, np.ndarray]:
    index, side, cell = job
    life = index / (FRAMES - 1)
    smoke = density(life, side)
    step = 2.0 / side
    # Old smoke is thinner: it covers less and lets more light through.
    thick = 15.0 - 10.5 * float(smoothstep(0.1, 1.0, life))
    matter = smoke * thick * step
    lights = []
    for axis, sign in ((0, 1), (1, 1), (2, 1), (0, -1), (1, -1), (2, -1)):
        ahead = np.flip(matter, axis) if sign > 0 else matter
        crossed = np.cumsum(ahead, axis) - 0.5 * ahead
        crossed = np.flip(crossed, axis) if sign > 0 else crossed
        # From behind the light goes further, or only a wire of it would show around the puff.
        lights.append(let_through(crossed * (0.4 if (axis, sign) == (2, -1) else 0.8)))
    # From the eye inward.
    seen = np.flip(matter, 2)
    before = np.cumsum(seen, 2) - seen
    weight = np.exp(-before) * (1.0 - np.exp(-seen))
    cover = weight.sum(2)
    picture = np.stack([(weight * np.flip(one, 2)).sum(2) for one in lights], -1)
    # Light from the eye would paint a flat disc: keep the creases that the side lamps find.
    sides = picture[..., [0, 1, 3, 4]].mean(-1) / (cover + 1e-6)
    picture[..., 2] *= 0.35 + 0.65 * smoothstep(0.15, 0.62, sides)
    # Average down to the cell, then turn x-right, y-up into rows from the top.
    ratio = side // cell
    cover = cover.reshape(cell, ratio, cell, ratio).mean((1, 3))
    picture = picture.reshape(cell, ratio, cell, ratio, 6).mean((1, 3))
    # A puff in a column has others behind it: its bright rim must melt inward, not draw a wire.
    wide = blur(picture[..., 5], 0.06 * cell) / (blur(cover, 0.06 * cell) + 1e-6) * cover
    picture[..., 5] = 0.3 * picture[..., 5] + 0.7 * wide
    # Under the empty pixels goes the light of their neighbours, or the rim would darken.
    filled = np.zeros_like(picture)
    known = np.zeros_like(cover)
    for sigma in (0.0, 1.5, 4.0, 12.0):
        near = cover if sigma == 0.0 else blur(cover, sigma)
        light = picture if sigma == 0.0 else np.stack([blur(picture[..., i], sigma) for i in range(6)], -1)
        trust = np.clip(near * 24.0, 0.0, 1.0) * (1.0 - known)
        filled += light / (near[..., None] + 1e-6) * trust[..., None]
        known += trust
    filled += (picture.sum((0, 1)) / cover.sum()) * (1.0 - known[..., None])
    upright = lambda one: np.flip(np.swapaxes(one, 0, 1), 0)
    return upright(filled), upright(cover)


def report(sheet_a: np.ndarray, sheet_b: np.ndarray) -> None:
    """Prints what can be wrong with a sheet: seams, jumps between moments, wasted card."""
    cell = sheet_a.shape[0] // GRID
    cells = lambda s: s.reshape(GRID, cell, GRID, cell, -1).swapaxes(1, 2).reshape(FRAMES, cell, cell, -1)
    a, b = cells(sheet_a) / 255.0, cells(sheet_b) / 255.0
    cover = a[..., 3]
    border = max(cover[:, 0].max(), cover[:, -1].max(), cover[:, :, 0].max(), cover[:, :, -1].max())
    steps = np.abs(np.diff(cover, axis=0)).mean((1, 2)) / cover.mean((1, 2))[:-1]
    print(f"opacity on the border of the cells: {border:.3f}")
    print(f"change between two moments: mean {steps.mean():.3f}, worst {steps.max():.3f}")
    print(f"card covered (opacity over 0.02): {(cover > 0.02).mean():.2f}")
    for name, light in zip(("right", "top", "front"), a[..., :3].transpose(3, 0, 1, 2)):
        print(f"{name}: mean {(light * cover).sum() / cover.sum():.2f}, brightest {light[cover > 0.3].max():.2f}")
    for name, light in zip(("left", "bottom", "back"), b[..., :3].transpose(3, 0, 1, 2)):
        print(f"{name}: mean {(light * cover).sum() / cover.sum():.2f}, brightest {light[cover > 0.3].max():.2f}")


def main() -> None:
    words = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    words.add_argument("--cell", type=int, default=128, help="side of one moment, in pixels")
    words.add_argument("--volume", type=int, default=128, help="side of the box, a multiple of --cell")
    words.add_argument("--workers", type=int, default=2)
    words.add_argument("--out", type=Path, default=OUT)
    words.add_argument("--only", type=int, nargs="*", help="draw only these moments, for a quick look")
    words.add_argument("--check", action="store_true", help="only measure the sheets on disk")
    asked = words.parse_args()
    if not asked.check:
        moments = asked.only if asked.only else range(FRAMES)
        jobs = [(index, asked.volume, asked.cell) for index in moments]
        with Pool(asked.workers, prepare) as pool:
            drawn = pool.map(frame, jobs, 1)
        a = np.zeros((GRID * asked.cell, GRID * asked.cell, 4))
        b = np.zeros((GRID * asked.cell, GRID * asked.cell, 3))
        for (index, _, cell), (light, cover) in zip(jobs, drawn):
            row, column = divmod(index, GRID)
            spot = np.s_[row * cell : (row + 1) * cell, column * cell : (column + 1) * cell]
            a[spot] = np.dstack([light[..., :3], cover])
            b[spot] = light[..., 3:]
        asked.out.mkdir(parents=True, exist_ok=True)
        for name, sheet in zip(NAMES, (a, b)):
            whole = np.round(np.clip(sheet, 0.0, 1.0) * 255.0).astype(np.uint8)
            Image.fromarray(whole).save(asked.out / name, optimize=True)
    report(*[np.asarray(Image.open(asked.out / name), float) for name in NAMES])


if __name__ == "__main__":
    main()
