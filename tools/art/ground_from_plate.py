"""Ground layers for Terrain3D sewn from the swatches of an approved plate, so the ground of the game is the
painting itself. No credits, no Material Maker.

Each swatch (about 500 x 300 px) is sewn into a square that repeats without a seam (image quilting, Efros and
Freeman 2001: patches chosen for how well they overlap, joined along the cheapest cut, wrapping at the borders),
its light is evened out, and height, normal and roughness are read from the painted light and shade.

Usage: python3 tools/art/ground_from_plate.py <plate.jpg> <recipes.json> <out dir> [name ...]
Writes <name>_albedo_height.webp and <name>_normal_rough.webp (OpenGL normal), as the library3d materials.
Recipe: {"box": [x0, y0, x1, y1] in plate pixels, "patch": px, "relief": strength, "rough": 0-1,
"tint": [r, g, b] multipliers, "seed": n, "tile_m": metres of one repeat in the game}. A layer the plate does
not show is brought along with {"from": "library3d or terrain name", "tile_m": metres, "tint": optional}: Terrain3D wants every
layer of a land in one size. The game reads the out dir through src/levels/ground_plates.gd.
Needs numpy, scipy and Pillow.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.signal import fftconvolve

NATIVE = 1024
SIZE = 2048
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def even_light(rgb, sigma):
    """Takes out the broad light of the painting, which would show as a pattern once repeated."""
    broad = nd.gaussian_filter(rgb, (sigma, sigma, 0), mode="reflect")
    return np.clip(rgb - (broad - rgb.mean((0, 1))) * 0.8, 0, 255)


def cheapest_cut(cost):
    """Column of the cheapest top-to-bottom cut through `cost`, for every row."""
    total = cost.copy()
    for y in range(1, len(cost)):
        before = np.pad(total[y - 1], 1, constant_values=np.inf)
        total[y] += np.minimum(np.minimum(before[:-2], before[1:-1]), before[2:])
    cut = np.empty(len(cost), int)
    cut[-1] = total[-1].argmin()
    for y in range(len(cost) - 2, -1, -1):
        low = max(cut[y + 1] - 1, 0)
        cut[y] = low + total[y, low:cut[y + 1] + 2].argmin()
    return cut


def sew(source, patch, rng):
    """A NATIVE x NATIVE picture that repeats, made of patches of `source`."""
    lap = patch // 3
    count = round(NATIVE / (patch - lap))
    starts = np.round(np.arange(count) * NATIVE / count).astype(int)
    canvas = np.zeros((NATIVE, NATIVE, 3), np.float32)
    done = np.zeros((NATIVE, NATIVE), bool)
    src = source.astype(np.float32)
    rows, cols = src.shape[0] - patch + 1, src.shape[1] - patch + 1
    used = np.zeros((rows, cols), np.float32)
    for y0 in starts:
        for x0 in starts:
            grid = np.ix_((y0 + np.arange(patch)) % NATIVE, (x0 + np.arange(patch)) % NATIVE)
            old, mask = canvas[grid], done[grid]
            score = np.zeros((rows, cols), np.float32)
            if mask.any():
                m = mask.astype(np.float32)
                for c in range(3):
                    score += fftconvolve(src[..., c] ** 2, m[::-1, ::-1], "valid")
                    score -= 2 * fftconvolve(src[..., c], (old[..., c] * m)[::-1, ::-1], "valid")
                    score += (old[..., c] ** 2 * m).sum()
                score = np.maximum(score, 0) / m.sum()
            score = score + used * (np.median(score) + 1)
            best = score.min()
            ys, xs = np.nonzero(score <= best * 1.12 + 1e-3)
            pick = rng.integers(len(ys))
            sy, sx = ys[pick], xs[pick]
            far = np.hypot(*np.mgrid[-sy:rows - sy, -sx:cols - sx])
            used += np.exp(-(far / (patch * 0.35)) ** 2)
            new = src[sy:sy + patch, sx:sx + patch]
            take = np.ones((patch, patch), bool)
            gap = ((new - old) ** 2).sum(-1)
            at = np.arange(patch)
            # A side is cut only where something lies under it already.
            if mask[patch // 2, :lap].all():
                take &= at[None] > cheapest_cut(gap[:, :lap])[:, None]
            if mask[patch // 2, -lap:].all():
                take &= at[None, ::-1] > cheapest_cut(gap[:, ::-1][:, :lap])[:, None]
            if mask[:lap, patch // 2].all():
                take &= (at[None] > cheapest_cut(gap.T[:, :lap])[:, None]).T
            if mask[-lap:, patch // 2].all():
                take &= (at[None, ::-1] > cheapest_cut(gap[::-1].T[:, :lap])[:, None]).T
            take |= ~mask
            soft = np.where(mask, nd.gaussian_filter(take.astype(np.float32), 1.0), 1.0)[..., None]
            canvas[grid] = old * (1 - soft) + new * soft
            done[grid] = True
    return canvas


def finish(rgb, recipe):
    """Albedo with height and normal with roughness, at SIZE."""
    wide = np.pad(rgb, ((16, 16), (16, 16), (0, 0)), mode="wrap").clip(0, 255).astype(np.uint8)
    scale = SIZE // NATIVE
    big = Image.fromarray(wide).resize((wide.shape[1] * scale,) * 2, Image.LANCZOS)
    big = np.asarray(big, np.float32)[16 * scale:-16 * scale, 16 * scale:-16 * scale]
    # The enlarged strokes get their edge back.
    big = big + recipe.get("sharpen", 0.7) * (big - nd.gaussian_filter(big, (2.2, 2.2, 0), mode="wrap"))
    big = np.clip(big * np.array(recipe.get("tint", [1, 1, 1]), np.float32), 0, 255)
    light = big @ LUMA
    height = 0.65 * nd.gaussian_filter(light, 3.0, mode="wrap")
    height += 0.35 * nd.gaussian_filter(light, 9.0, mode="wrap")
    low, high = np.percentile(height, (1, 99))
    height = np.clip((height - low) / (high - low), 0, 1)
    bump = float(recipe.get("relief", 1.0)) * 7.0
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * bump
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * bump
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    rough = np.clip(float(recipe.get("rough", 0.9)) + 0.08 * (0.5 - height), 0, 1)
    pack = lambda a, b: np.dstack([a, b * 255]).round().clip(0, 255).astype(np.uint8)  # noqa: E731
    return pack(big, height), pack((normal * 0.5 + 0.5) * 255, rough)


# Older terrain layers whose height is upside down: their stones are holes, against their own normal.
SUNKEN = {"mud", "slate", "terrace"}


def bring_along(name, tint):
    """A ready ground at SIZE, its colour times `tint`, from the material library or else from the older terrain layers; its
    height and roughness stay in the alpha."""
    folder = Path(__file__).resolve().parents[2] / "assets/art/environments"
    pair = [folder / "library3d" / f"{name}_{kind}.webp" for kind in ("albedo_height", "normal_rough")]
    if not pair[0].exists():
        pair = [folder / "terrain" / f"terrain_{name}_{kind}.png" for kind in ("albedo", "normal")]
    for path in pair:
        with Image.open(path) as picture:
            whole = picture.convert("RGBA")
            # One channel at a time: Pillow blackens the colour where the alpha, here the height, is zero.
            if whole.width != SIZE:
                whole = Image.merge("RGBA", [c.resize((SIZE, SIZE), Image.LANCZOS) for c in whole.split()])
            whole = np.array(whole)
            if path == pair[0] and path.parent.name == "terrain" and name in SUNKEN:
                whole[..., 3] = 255 - whole[..., 3]
        if path == pair[0]:
            whole[..., :3] = np.clip(whole[..., :3] * np.array(tint, np.float32), 0, 255)
        yield whole


def make(plate_path, name, recipe, out):
    """Writes the two pictures of one layer."""
    if "from" in recipe:
        albedo, normal = bring_along(recipe["from"], recipe.get("tint", [1, 1, 1]))
    else:
        x0, y0, x1, y1 = recipe["box"]
        with Image.open(plate_path) as plate:
            swatch = np.asarray(plate.convert("RGB").crop((x0, y0, x1, y1)), np.float32)
        source = even_light(swatch, recipe.get("even", 60))
        sewn = sew(source, int(recipe["patch"]), np.random.default_rng(recipe.get("seed", 1)))
        albedo, normal = finish(sewn, recipe)
    Image.fromarray(albedo).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
    Image.fromarray(normal).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)


def main():
    recipes = json.loads(Path(sys.argv[2]).read_text())
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[4:] or list(recipes)
    with ProcessPoolExecutor() as pool:
        for job in [pool.submit(make, sys.argv[1], name, recipes[name], out) for name in names]:
            job.result()
    metres = {name: recipe["tile_m"] for name, recipe in recipes.items()}
    (out / "ground.json").write_text(json.dumps(metres, indent=2) + "\n")


if __name__ == "__main__":
    main()
