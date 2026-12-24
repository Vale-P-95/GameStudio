"""Building atlas of Cedar Deep, composed from the shared painted surfaces.

Same method and layout as surface_atlas.py: every forest_* kit piece wears it without a new UV.
Most of these pieces are coloured by their vertex colour (boards, shingles, stones, plaster), so
those regions stay near neutral and only carry the painted detail; the colours of the concepts
(red cedar, mossy grey stone, cream plaster) go where the kit does not tint much.
    python tools/art/material_maker/surface_atlas_cedar.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir>
writes <out_dir>/cedar_deep_kit_albedo.png and cedar_deep_kit_relief.png. It always starts from
the village atlas, so running it again gives the same files.
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from land_atlas import cedar_end, rescale
from surface_atlas import Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone

TIMBER = (150, 86, 52)
MOSS = (90, 110, 44)
TURF = (104, 116, 52)
# Warm cream over the neutral village plaster: the ochre of the concepts without dulling the
# cloth, brass and leaves that the kit also maps on this region.
CREAM = (0.97, 0.90, 0.75)


def stone_faces(surface, count, factor):
    """The largest painted stones of the surface, each as a 512 px face (colour, normals)."""
    albedo = np.asarray(surface.albedo, np.float32) / 255
    normal = surface.normal
    light = ndi.gaussian_filter(albedo.mean(-1), 3, mode="wrap")
    # a stone is what is neither dark joint nor green moss
    mossy_here = ndi.gaussian_filter(albedo[..., 1] - albedo[..., 2], 3, mode="wrap") > 0.08
    stones = ndi.binary_opening((light > 0.27) & ~mossy_here, iterations=8)
    labels, _ = ndi.label(stones)
    boxes = [b for b in ndi.find_objects(labels) if b is not None]
    boxes.sort(key=lambda b: -(b[0].stop - b[0].start) * (b[1].stop - b[1].start))
    faces = []
    for k in range(count):
        rows, cols = boxes[k % len(boxes)]
        grow_y, grow_x = (rows.stop - rows.start) // 8, (cols.stop - cols.start) // 8
        box = (
            max(cols.start - grow_x, 0),
            max(rows.start - grow_y, 0),
            min(cols.stop + grow_x, albedo.shape[1]),
            min(rows.stop + grow_y, albedo.shape[0]),
        )
        colour = surface.albedo.crop(box).resize((512, 512), Image.Resampling.LANCZOS)
        size = (512 // factor, 512 // factor)
        bumps = normal.crop(box).resize(size, Image.Resampling.LANCZOS)
        faces.append(
            (
                np.asarray(colour, np.float32) / 255,
                np.asarray(bumps, np.float32) / 127.5 - 1,
            )
        )
    return faces


def main(source, surfaces, out_dir):
    albedo = np.asarray(Image.open(f"{source}/hp_village_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(f"{source}/hp_village_kit_relief.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    village = albedo.copy()
    lx, ly, side = LIT_CELL
    lit_normal = normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor]
    lit_normal = lit_normal.copy()

    def put(y0, x0, colour, bumps=None, height=None):
        h, w = colour.shape[:2]
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        if bumps is not None:
            bh, bw = h // factor, w // factor
            normal[y0 // factor : y0 // factor + bh, x0 // factor : x0 // factor + bw] = bumps
        if height is not None:
            carve(normal, y0, x0, height.astype(np.float32), factor, 1.0)

    def old(y0, x0, h, w):
        return village[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255

    # Planks, one per strip of 256 rows: red cedar on the natural strips; on the painted strips
    # (shingles, log walls, doors, all tinted by the kit) the same grain, pale and warm.
    wood = Surface(surfaces, "wood_cedar").at(4096, 3072, factor, turned=True)
    grain = wood[0].mean(-1, keepdims=True)
    grain = 1 + (grain / grain.mean() - 1) * 0.8
    natural = rescale(wood[0], TIMBER)
    painted = grain * (old(512, 0, 512, 4096).mean() * np.array((1.03, 0.99, 0.93), np.float32))
    for colour, rows, picks in ((natural, (0, 256), (1, 6)), (painted, (512, 768), (3, 8))):
        first = joint_offset(wood[0], 256)
        for y0, pick in zip(rows, picks):
            top = first + pick * 256
            put(
                y0,
                0,
                wrapped(colour, top, 0, 256, 4096),
                wrapped(wood[1], top // factor, 0, 256 // factor, 4096 // factor),
            )

    # Stones: one painted stone per face. Top row keeps its moss and grey; the bottom row is
    # tinted by the kit (walls, chimneys, moss mats), so only half of it keeps a green cushion.
    faces = stone_faces(Surface(surfaces, "moss_stone"), 8, factor)
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        colour, bumps = faces[k % 8]
        if k >= 8:
            colour, bumps = colour[:, ::-1], bumps[:, ::-1] * np.array((-1, 1, 1), np.float32)
            green = smooth(0.04, 0.14, colour[..., 1] - colour[..., 2])[..., None]
            grey = colour.mean(-1, keepdims=True) * np.array((0.99, 1.0, 1.0), np.float32)
            level = old(y0, x0, 512, 512).mean() / grey.mean()
            # half the contrast: a dark tint would otherwise turn the painted light to chalk
            stone = (grey + (grey.mean() - grey) * 0.45) * level
            if k % 4 in (1, 2):
                stone = stone + (colour * 1.35 - stone) * (green * 0.85)
            colour = stone
        put(y0, x0, colour, bumps)

    # Plaster: the mottle of the painted surface in warm cream, moss creeping up from the foot.
    rng = np.random.default_rng(7)
    plaster = Surface(surfaces, "hp_plaster").at(1024, 1024, factor)
    colour = np.tile(plaster[0], (1, 2, 1))
    bumps = np.tile(plaster[1], (1, 2, 1))
    mottle = colour.mean(-1, keepdims=True) / colour.mean()
    broad = band(rng, 1024, 2048, 220, 160)[..., None]
    base = old(2048, 0, 1024, 2048).mean((0, 1)) * np.array(CREAM, np.float32)
    colour = base * (1 + (mottle - 1) * 0.9 + broad * 0.05)
    y = np.mgrid[0:1024, 0:2048][0] / 1024
    damp = smooth(0.72, 1.0, y + band(rng, 1024, 2048, 90, 40) * 0.12)
    colour = tone(colour, (150, 122, 82), damp * 0.4)
    moss = smooth(
        0.90, 1.06, y + band(rng, 1024, 2048, 60, 30) * 0.13 + band(rng, 1024, 2048, 7, 7) * 0.06
    )
    green = np.array(MOSS, np.float32) / 255 * (1 + band(rng, 1024, 2048, 4, 4) * 0.4)[..., None]
    colour = colour + (green - colour) * (moss * 0.8)[..., None]
    put(2048, 0, colour, bumps, moss * 3.0)

    # Turf: the green of the forest floor instead of the gold of the plains.
    put(2048, 2048, rescale(old(2048, 2048, 1024, 2048), TURF))

    # Thatch region: rows of red cedar shakes with moss, for any roof that maps it.
    shakes = Surface(surfaces, "cedar_shakes")
    shakes.albedo = Image.open(f"{surfaces}/surface_cedar_shakes_muschio_albedo.jpg").convert("RGB")
    colour, bumps = shakes.at(1024, 1024, factor)
    put(3072, 0, np.tile(colour, (1, 2, 1)), np.tile(bumps, (1, 2, 1)))

    # Cut ends of the logs: red heart, pale sapwood, bark and moss.
    for x0 in (2048, 2560):
        out, height = cedar_end(np.random.default_rng(3072 * 11 + x0 + 5), old(3072, x0, 512, 512))
        put(3072, x0, out, height=height)

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor] = lit_normal
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/cedar_deep_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/cedar_deep_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
