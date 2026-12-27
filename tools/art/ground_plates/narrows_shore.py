"""The bare sand and the shingle of the Narrows. The plate paints them as one swatch of a few large cobbles on
sand: sewn as it is, stones get cut and the same shell comes back at every step. Here the stones are lifted off
the swatch, the sand is closed under them and sewn alone (`silt`), and the whole stones are laid again on that
sand, sorted as waves sort them, each turned and sized on its own (`shingle`).

Usage: python3 tools/art/ground_plates/narrows_shore.py <plate.jpg> <narrows.json> <out dir>
Run it after ground_from_plate.py: it writes over the `silt` and `shingle` made there.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ground_from_plate as plates  # noqa: E402

SIDE = plates.NATIVE
# The swatch is drawn from a low eye: stones get back the length they lose in depth.
STRETCH = 1.4
# Stones of the swatch, plate pixels: centre, half width, half height.
STONES = ((173, 1332, 39, 23), (294, 1424, 46, 27), (440, 1417, 36, 27), (418, 1454, 28, 21), (520, 1383, 29, 21),
          (550, 1328, 32, 17), (566, 1360, 29, 18), (584, 1454, 27, 15), (513, 1443, 24, 15), (601, 1380, 18, 12),
          (569, 1396, 23, 12), (490, 1329, 24, 16), (470, 1353, 27, 16), (367, 1345, 15, 8), (326, 1366, 13, 10),
          (409, 1390, 19, 10), (235, 1456, 32, 19), (137, 1478, 31, 22), (217, 1427, 26, 15), (141, 1385, 40, 32))
SHELLS = ((358, 1402, 18, 17), (387, 1428, 20, 15), (512, 1470, 23, 14), (300, 1341, 9, 7))


def sandy(rgb):
    r, g, b = (rgb[..., i] for i in range(3))
    return (r > 160) & (r < 234) & (r - g > 30) & (r - g < 64) & (r - b > 66) & (r - b < 130)


def closed_sand(rgb, rng):
    """The swatch without its stones: the sand around them flows in, with its grain."""
    keep = nd.binary_erosion(nd.binary_opening(sandy(rgb), iterations=2), iterations=2).astype(np.float32)
    fill, weight = np.zeros_like(rgb), np.zeros(rgb.shape[:2], np.float32)
    for sigma, trust in ((4, 1.0), (10, 0.05), (30, 0.001)):
        near = nd.gaussian_filter(keep, sigma)
        fill += trust * nd.gaussian_filter(rgb * keep[..., None], (sigma, sigma, 0))
        weight += trust * near
    fill /= weight[..., None] + 1e-9
    # Brush strokes along the wind, and the grain of the sand itself.
    strokes = nd.gaussian_filter(rng.normal(size=keep.shape), (1.6, 9))
    grain = nd.gaussian_filter(rng.normal(size=keep.shape), 0.7)
    fill += (strokes / strokes.std() * 5.0 + grain / grain.std() * 3.0)[..., None] * [1.0, 0.95, 0.8]
    soft = nd.gaussian_filter(keep, 1.5)[..., None]
    return rgb * soft + fill * (1 - soft)


def lifted(plate, spot):
    """One stone with its edge: colour and cover."""
    cx, cy, wide, tall = spot
    x0, y0, x1, y1 = cx - wide - 6, cy - tall - 6, cx + wide + 6, cy + tall + 6
    rgb = np.asarray(plate.crop((x0, y0, x1, y1)), np.float32)
    ys, xs = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
    away = np.hypot((xs - wide - 6) / wide, (ys - tall - 6) / tall)
    whole = nd.binary_fill_holes((away < 0.8) | ((away < 1.08) & ~sandy(rgb)))
    cover = nd.gaussian_filter(nd.binary_opening(whole, iterations=2).astype(np.float32), 0.8)
    picture = np.dstack([rgb, cover * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(picture).resize((rgb.shape[1], round(rgb.shape[0] * STRETCH)), Image.LANCZOS)


def lay(sand, stones, shells, rng):
    """Whole stones over the sand, wrapping at the borders: many small ones, few large, seldom a shell.
    Gives the picture and how far every pixel stands out of the sand, in pixels: a worn stone is a dome,
    whatever its colour (dark stones would read as holes, and the sand would cover them in the game)."""
    out = sand.copy()
    raised = np.zeros((SIDE, SIDE), np.float32)
    taken = np.zeros((SIDE, SIDE), bool)
    for size, count, room in ((0.72, 190, 0.90), (0.5, 620, 0.86), (0.32, 1700, 0.8), (0.18, 3000, 0.7)):
        for _ in range(count):
            shell = size < 1 and rng.random() < 0.09
            pick = (shells if shell else stones)[rng.integers(len(shells) if shell else len(stones))]
            by = size * rng.uniform(0.8, 1.2)
            item = pick.resize([max(4, round(side * by)) for side in pick.size], Image.LANCZOS)
            if rng.random() < 0.5:
                item = item.transpose(Image.FLIP_LEFT_RIGHT)
            item = np.asarray(item.rotate(rng.uniform(-28, 28), Image.BICUBIC, expand=True), np.float32)
            y, x = rng.integers(SIDE, size=2)
            grid = np.ix_((y + np.arange(item.shape[0])) % SIDE, (x + np.arange(item.shape[1])) % SIDE)
            solid = item[..., 3] > 128
            if solid.sum() == 0 or (taken[grid] & solid).sum() > (1 - room) * 0.35 * solid.sum():
                continue
            # A thin shade on the sand, under the stone and to its right.
            drop = 3 * by + 1
            shade = nd.shift(nd.gaussian_filter(item[..., 3], 2.0 * by + 0.6), (drop, drop), order=1) / 255
            out[grid] *= 1 - 0.42 * shade[..., None] * (~taken[grid])[..., None]
            cover = item[..., 3:] / 255
            paint = item[..., :3] * rng.uniform(0.88, 1.12) + rng.normal(0, 5, 3)
            # Wet stones are richer than the dry sand they lie on; the light of the game pales them.
            grey = paint.mean(-1, keepdims=True)
            paint = grey + (paint - grey) * 1.45
            out[grid] = out[grid] * (1 - cover) + paint * cover
            inside = nd.distance_transform_edt(np.pad(solid, 1))[1:-1, 1:-1]
            deep = 1 - inside / inside.max()
            raised[grid] = np.maximum(raised[grid], np.sqrt(1 - deep ** 2) * solid * inside.max() * 0.6)
            taken[grid] |= solid
    return out.clip(0, 255), raised


def stand_out(albedo, normal, raised):
    """Height and normal of the stones, in place of those read from the paint."""
    scale = plates.SIZE // SIDE
    high = nd.zoom(raised, scale, order=1, mode="grid-wrap", grid_mode=True) * scale
    high = nd.gaussian_filter(high, 2.0, mode="wrap")
    paint = normal[..., :3].astype(np.float32) / 127.5 - 1
    paint[..., 0] = paint[..., 0] * 0.5 - (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / 2
    paint[..., 1] = paint[..., 1] * 0.5 + (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / 2
    paint[..., 2] = 1
    paint /= np.linalg.norm(paint, axis=-1, keepdims=True)
    normal, albedo = normal.copy(), albedo.copy()
    normal[..., :3] = ((paint * 0.5 + 0.5) * 255).round()
    stones = np.clip(high / 6, 0, 1)
    albedo[..., 3] = (255 * (albedo[..., 3] / 255 * 0.3 * (1 - stones) + stones * (0.7 + 0.3 * high / high.max()))).round()
    # Sea-worn stones shine a little more than the sand around them.
    normal[..., 3] = (normal[..., 3] * (1 - 0.3 * stones)).round()
    return albedo, normal


def main():
    recipes = json.loads(Path(sys.argv[2]).read_text())
    out = Path(sys.argv[3])
    with Image.open(sys.argv[1]) as file:
        plate = file.convert("RGB")
    rng = np.random.default_rng(recipes["silt"]["seed"])
    swatch = np.asarray(plate.crop(recipes["silt"]["box"]), np.float32)
    sand = plates.even_light(closed_sand(swatch, rng), 60)
    sand = plates.sew(sand, int(recipes["silt"]["patch"]), rng)
    shingle, raised = lay(sand, [lifted(plate, s) for s in STONES], [lifted(plate, s) for s in SHELLS],
                          np.random.default_rng(recipes["shingle"]["seed"]))
    for name, picture in (("silt", sand), ("shingle", shingle)):
        albedo, normal = plates.finish(picture, recipes[name])
        if name == "shingle":
            albedo, normal = stand_out(albedo, normal, raised)
        Image.fromarray(albedo).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
        Image.fromarray(normal).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)


if __name__ == "__main__":
    main()
