"""Slate, slabs, turf and mud of the Eight Vales. The plate shows them too small, or too large for its own
swatch, to be sewn: leaves of slate get torn, slabs lose their joints, the violet clumps of the turf repeat. Here
the slate and the slabs are painted again with the brush, the shapes and the colours measured on the plate, on a
square that repeats without a seam; the turf is sewn from the whole swatch with its violet clumps turned to deep
green; the mud keeps the relief of the one of the game, in the colours of the rice bank of the plate.

Usage: python3 tools/art/ground_plates/eight_vales_paint.py <plate.jpg> <eight_vales.json> <out dir> [layer ...]
Run it after ground_from_plate.py: it writes over the layers that have a "paint" in their recipe.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ground_from_plate as plates  # noqa: E402

SIZE = plates.SIZE


def rgb(code):
    return np.array([int(code[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


# Measured on the leaning cliff and on the fourth swatch of the plate.
SLATE = [("#7F909B", 5), ("#8A979A", 4), ("#73848F", 5), ("#647486", 4), ("#929A98", 2), ("#525D76", 1)]
SAND = rgb("#BFA98A")
INK = rgb("#262B40")
SLAB = [("#7E8E9A", 5), ("#87959C", 4), ("#738390", 4), ("#8F9A9A", 2)]
SLAB_SAND = rgb("#A79E92")
MOSS = (rgb("#4E6428"), rgb("#93A03C"))
MUD = ["#2E2A24", "#514639", "#6C624E", "#8A8066"]
DEEP_TURF = rgb("#4C7A30")


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def strokes(rng, fine, long=1.0, lean=0.0):
    """Noise that repeats, mean 0 and spread 1: `fine` waves in a side, drawn out `long` times along `lean`
    (radians from the vertical)."""
    f = np.fft.fftfreq(SIZE, 1 / SIZE)
    fx, fy = f[None, : SIZE // 2 + 1], f[:, None]
    ahead = fx * np.sin(lean) + fy * np.cos(lean)
    aside = fx * np.cos(lean) - fy * np.sin(lean)
    far = np.hypot(ahead * long, aside) / fine
    noise = np.fft.rfft2(rng.standard_normal((SIZE, SIZE)))
    out = np.fft.irfft2(noise * np.exp(-far ** 2) * far, (SIZE, SIZE))
    return ((out - out.mean()) / out.std()).astype(np.float32)


class Pieces:
    """The broken pieces of a face, `wide` x `tall` metres, that lean by `lean`: straight sides, sharp corners."""

    def __init__(self, rng, metres, wide, tall, lean, wander, joined=0.3):
        self.metres = metres
        self.turn = np.array([[np.cos(lean), -np.sin(lean)], [np.sin(lean), np.cos(lean)]])
        self.size = np.array([wide, tall])
        want = max(int(metres ** 2 / (wide * tall)), 4)
        # Seeds that keep their distance: no slivers.
        seeds = [rng.random(2) * metres]
        while len(seeds) < want:
            tries = rng.random((24, 2)) * metres
            gap = tries[:, None] - np.array(seeds)[None]
            gap = self.local(gap - metres * np.round(gap / metres))
            seeds.append(tries[np.hypot(gap[..., 0], gap[..., 1]).min(1).argmax()])
        self.count = want
        shifts = np.array([[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]) * metres
        self.seeds = (np.array(seeds)[None] + shifts[:, None]).reshape(-1, 2)
        tree = cKDTree(self.local(self.seeds))
        y, x = np.mgrid[0:SIZE, 0:SIZE] * metres / SIZE
        self.at = np.stack([x + wander[0], y + wander[1]], -1).reshape(-1, 2)
        # Some pieces are one with their neighbour: no two breaks are alike.
        group = np.arange(want)
        beside = tree.query(self.local(self.seeds[4 * want:5 * want]), k=2)[1][:, 1] % want
        for i in np.nonzero(rng.random(want) < joined)[0]:
            group[group == group[i]] = group[beside[i]]
        far, near = tree.query(self.local(self.at), k=6, workers=-1)
        other = group[near % want] != group[near[:, :1] % want]
        first = np.maximum(other.argmax(1), 1)
        second = np.clip(np.maximum(first + 1, 2), 2, 5)
        row = np.arange(len(far))
        far, near = (np.stack([v[:, 0], v[row, first], v[row, second]], 1) for v in (far, near))
        apart = np.linalg.norm(self.local(self.seeds[near[:, 0]] - self.seeds[near[:, 1]]), axis=1)
        self.gap = self.square((far[:, 1] ** 2 - far[:, 0] ** 2) / (2 * apart) * min(wide, tall))
        self.corner = self.square((far[:, 2] - far[:, 0]) * min(wide, tall))
        self.id = self.square(group[near[:, 0] % want])
        inside = self.local(self.at - self.seeds[near[:, 0]])
        self.aside, self.along = self.square(inside[:, 0]), self.square(inside[:, 1])

    def local(self, v):
        """Across and along the lean, in pieces."""
        return v @ self.turn.T / self.size

    @staticmethod
    def square(v):
        return v.reshape(SIZE, SIZE)

    def each(self, values):
        return np.asarray(values)[self.id].astype(np.float32)


def palette(rng, colours, count):
    share = np.array([w for _, w in colours], float)
    pick = rng.choice(len(colours), count, p=share / share.sum())
    return np.array([rgb(c) for c, _ in colours])[pick] + rng.normal(0, 5, (count, 1))


def leaves(rng, metres):
    """Leaves of slate one on the other: a lit and a shaded edge each, long strokes, splinters in some."""
    lean = 0.50
    wander = [0.022 * strokes(rng, 4) + 0.004 * strokes(rng, 40), 0.03 * strokes(rng, 4)]
    big = Pieces(rng, metres, 0.85, 2.3, lean, wander, 0.35)
    fine_wander = [w * 0.8 + 0.003 * strokes(rng, 50) for w in wander]
    small = Pieces(rng, metres, 0.32, 1.5, lean + 0.07, fine_wander)
    split = big.each(rng.random(big.count) < 0.6)
    brush = strokes(rng, 60, 9, lean)
    wash = strokes(rng, 9, 3.5, lean)
    hair = strokes(rng, 190, 14, lean)
    broad = strokes(rng, 4, 2.5, lean)
    paint = palette(rng, SLATE, big.count)[big.id]
    paint += split[..., None] * (palette(rng, SLATE, small.count)[small.id] - paint) * 0.55
    # The warm light lies on one end of some of the leaves.
    warm = big.each(rng.random(big.count) < 0.35) * smooth(-0.2, 1.4, broad)
    paint += (SAND - paint) * (warm * 0.62)[..., None]
    slope = big.aside * 0.9 + split * small.aside * 0.5
    light = 1.0 - 0.17 * np.clip(slope * 1.6, -1, 1) + 0.050 * wash + 0.045 * brush + 0.022 * hair
    # Lit rim on the raised side, violet shade of the neighbour on the other.
    rim = lambda p, w: smooth(w, 0.004, p.gap) * smooth(0.05, 0.25, -p.aside)  # noqa: E731
    shade = lambda p, w: smooth(w, 0.0, p.gap) * smooth(0.0, 0.25, p.aside)  # noqa: E731
    bright = np.clip(0.5 * rim(big, 0.055) + 0.3 * split * rim(small, 0.028), 0, 1) * smooth(-1.2, 0.6, brush + wash)
    dark = np.clip(0.60 * shade(big, 0.13) + 0.45 * split * shade(small, 0.06), 0, 1)
    worn = 0.55 + 0.45 * smooth(-1.0, 0.8, wash)
    crack = np.maximum(smooth(0.024, 0.006, big.gap), 0.75 * split * smooth(0.013, 0.003, small.gap)) * worn
    paint = paint * light[..., None]
    paint += (np.array([200, 190, 168], np.float32) - paint) * bright[..., None]
    paint += (rgb("#34385E") - paint) * dark[..., None]
    paint += (INK - paint) * (crack * 0.88)[..., None]
    height = 0.10 * -big.aside + big.each(rng.uniform(-0.04, 0.04, big.count))
    height += split * 0.03 * -small.aside + 0.0035 * brush + 0.004 * wash + 0.0012 * hair
    height -= 0.045 * smooth(0.05, 0.0, big.gap) + 0.02 * split * smooth(0.025, 0.0, small.gap)
    return paint, height, 0.88 + 0.03 * brush


def slabs(rng, metres):
    """Great slabs of slate with broken joints, sand trodden on them, moss where three joints meet."""
    lean = 0.35
    wander = [0.030 * strokes(rng, 6) + 0.006 * strokes(rng, 40), 0.030 * strokes(rng, 6) + 0.006 * strokes(rng, 40)]
    big = Pieces(rng, metres, 1.05, 0.95, lean, wander)
    # Cracks inside a slab: the joints of another breakage, only here and there.
    other = Pieces(rng, metres, 0.75, 1.25, 1.1, [w * 1.8 for w in wander])
    wash, brush = strokes(rng, 7, 2.2, 0.9), strokes(rng, 70, 6, 0.9)
    broad, hair = strokes(rng, 4, 2.5, 0.9), strokes(rng, 230, 4, 0.9)
    paint = palette(rng, SLAB, big.count)[big.id]
    paint += (SLAB_SAND - paint) * (0.62 * smooth(0.5, 1.7, broad + 0.35 * brush + 0.3 * wash))[..., None]
    lie = big.each(rng.normal(0, 0.05, big.count)) * big.aside + big.each(rng.normal(0, 0.05, big.count)) * big.along
    light = 1.0 + 0.035 * wash + 0.030 * brush + 0.018 * hair + 1.2 * lie
    width = 0.016 + 0.007 * wash
    joint = smooth(width + 0.012, width * 0.5, big.gap)
    thin = 0.7 * smooth(0.009, 0.002, other.gap) * smooth(0.3, 0.9, strokes(rng, 5)) * (1 - joint)
    rim = smooth(0.07, 0.03, big.gap) * (1 - joint) * smooth(0.0, 0.5, -big.aside - big.along) * smooth(-0.8, 0.8, brush)
    shade = smooth(0.09, 0.02, big.gap) * smooth(0.0, 0.5, big.aside + big.along) * 0.30
    paint = paint * (light * (1 - shade))[..., None]
    paint += (np.array([186, 184, 172], np.float32) - paint) * (rim * 0.45)[..., None]
    paint += (rgb("#39455A") - paint) * (np.maximum(joint * 0.85, thin * 0.7))[..., None]
    tuft = strokes(rng, 120)
    moss = smooth(0.16, 0.05, big.corner + 0.03 * tuft) * smooth(-0.3, 0.6, strokes(rng, 6))
    moss *= smooth(0.09, 0.035, big.gap + 0.01 * tuft)
    green = MOSS[0] + (MOSS[1] - MOSS[0]) * smooth(-1, 1.4, tuft)[..., None]
    paint += (green - paint) * (moss * 0.9)[..., None]
    height = lie * 0.25 + 0.0025 * wash + 0.0012 * brush + 0.0006 * hair
    height -= 0.030 * joint + 0.010 * thin - 0.018 * moss + 0.004 * smooth(0.06, 0.0, big.gap)
    return paint, height, 0.84 + 0.03 * brush


def pack(paint, height, rough, metres, relief, tint=(1, 1, 1)):
    """Albedo with height, OpenGL normal with roughness; `height` in metres. `tint` takes out the yellow of the
    sun of the vales, so that the stone in the light has the blue-grey of the plate."""
    paint = paint * np.array(tint, np.float32)
    step = 2 * metres / SIZE
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / step * relief
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / step * relief
    dx, dy = (d / np.maximum(1, np.hypot(dx, dy) / 1.6) for d in (dx, dy))
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    low, high = np.percentile(height, (1, 99))
    level = np.clip((height - low) / (high - low), 0, 1)
    stack = lambda a, b: np.dstack([a, b * 255]).round().clip(0, 255).astype(np.uint8)  # noqa: E731
    return stack(paint, level), stack((normal * 0.5 + 0.5) * 255, np.clip(rough, 0, 1))


def turf(plate, recipe):
    """The whole swatch, sewn: the violet clumps would come back at every step, so they are deep grass here."""
    swatch = np.asarray(plate.crop(recipe["box"]), np.float32)
    r, g, b = np.moveaxis(swatch, -1, 0)
    violet = nd.gaussian_filter(nd.binary_dilation(b > g * 0.95, iterations=3).astype(np.float32), 1.5)
    luma = swatch @ plates.LUMA
    deep = (luma / luma[violet > 0.5].mean())[..., None] * DEEP_TURF
    swatch += (deep - swatch) * violet[..., None]
    # Less acid: towards its own grey, a touch of straw.
    grey = (swatch @ plates.LUMA)[..., None]
    swatch = grey + (swatch - grey) * recipe.get("saturation", 0.8)
    source = plates.even_light(swatch, recipe.get("even", 40))
    sewn = plates.sew(source, int(recipe["patch"]), np.random.default_rng(recipe.get("seed", 1)))
    return plates.finish(sewn, recipe)


def mud(recipe):
    """The mud of the game with the colours of the rice bank of the plate."""
    albedo, normal = plates.bring_along("mud", (1, 1, 1))
    light = albedo[..., :3] @ plates.LUMA
    low, high = np.percentile(light, (2, 98))
    share = np.clip((light - low) / (high - low), 0, 1)
    stops = np.array([rgb(c) for c in MUD])
    at = np.linspace(0, 1, len(stops))
    paint = np.stack([np.interp(share, at, stops[:, c]) for c in range(3)], -1)
    return np.dstack([paint, albedo[..., 3]]).round().astype(np.uint8), normal


def main():
    recipes = json.loads(Path(sys.argv[2]).read_text())
    out = Path(sys.argv[3])
    with Image.open(sys.argv[1]) as file:
        plate = file.convert("RGB")
    for name in sys.argv[4:] or recipes:
        recipe = recipes[name]
        kind = recipe.get("paint")
        if kind is None:
            continue
        if kind == "turf":
            albedo, normal = turf(plate, recipe)
        elif kind == "mud":
            albedo, normal = mud(recipe)
        else:
            rng = np.random.default_rng(recipe["seed"])
            metres = recipe.get("painted_m", recipe["tile_m"])  # the leaves may be laid smaller than they are painted
            made = {"leaves": leaves, "slabs": slabs}[kind](rng, metres)
            albedo, normal = pack(*made, metres, recipe["relief"], recipe.get("tint", (1, 1, 1)))
        Image.fromarray(albedo).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
        Image.fromarray(normal).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)


if __name__ == "__main__":
    main()
