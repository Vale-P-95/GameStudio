"""Building atlas of one land, composed from the shared painted surfaces.

Same layout as the village atlas, so every kit piece wears it without a new UV. Each region takes
its colour and relief from a surface of assets/art/environments/materials/surfaces, so the walls,
beams, stones and roofs carry the painted detail of the concepts.
    python tools/art/material_maker/surface_atlas.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir> <stillmere>
writes <out_dir>/<land>_kit_albedo.png and <land>_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image

from land_atlas import mossy, rescale
from village_surfaces import LIT_CELL, band, carve, smooth, tone

# Mean colours taken from concept 05: warm wet timber, grey-green stone, reed roofs.
LANDS = {
    "stillmere": {
        "timber": ("wood_salt", (124, 88, 60)),
        "paint": "paint_peeled",
        "stone": ("hp_fieldstone", (146, 140, 124)),
        "lime": "hp_plaster",
        "thatch": ("hp_thatch", (176, 132, 80)),
        "moss": (92, 108, 48),
        "turf": (126, 134, 80),
    }
}


class Surface:
    """Colour (0..1) and unit normals of a shared surface at a chosen size."""

    def __init__(self, folder, name):
        self.albedo = Image.open(f"{folder}/surface_{name}_albedo.png").convert("RGB")
        self.normal = Image.open(f"{folder}/surface_{name}_normal.png").convert("RGB")

    def at(self, width, height, factor, turned=False):
        albedo, normal = self.albedo, self.normal
        if turned:  # planks that stand up in the tile must lie along the beam
            albedo = albedo.transpose(Image.Transpose.ROTATE_90)
            normal = normal.transpose(Image.Transpose.ROTATE_90)
        colour = albedo.resize((width, height), Image.Resampling.LANCZOS)
        colour = np.asarray(colour, np.float32) / 255
        size = (width // factor, height // factor)
        bumps = np.asarray(normal.resize(size, Image.Resampling.LANCZOS), np.float32)
        bumps = bumps / 127.5 - 1
        if turned:  # the slopes turn with the picture
            bumps = bumps[..., [1, 0, 2]] * np.array((-1, 1, 1), np.float32)
        return colour, bumps


def joint_offset(colour, period):
    """Row of the first gap between planks: the darkest phase of the period."""
    light = colour.mean(-1).mean(1)
    phases = [light[start::period].mean() for start in range(period)]
    return int(np.argmin(phases))


def wrapped(array, y0, x0, height, width):
    rows = np.arange(y0, y0 + height) % array.shape[0]
    cols = np.arange(x0, x0 + width) % array.shape[1]
    return array[rows[:, None], cols[None, :]]


def main(source, surfaces, out_dir, land):
    spec = LANDS[land]
    albedo = np.asarray(Image.open(f"{source}/hp_village_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(f"{source}/hp_village_kit_relief.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    village = albedo.copy()
    lx, ly, side = LIT_CELL

    def put(y0, x0, colour, bumps, height=None):
        h, w = colour.shape[:2]
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        bh, bw = h // factor, w // factor
        normal[y0 // factor : y0 // factor + bh, x0 // factor : x0 // factor + bw] = bumps
        if height is not None:
            carve(normal, y0, x0, height.astype(np.float32), factor, 1.0)

    def old(y0, x0, h, w):
        return village[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255

    # Beams and painted boards: one plank of the surface fills each strip of 256 rows.
    name, mean = spec["timber"]
    timber = Surface(surfaces, name).at(4096, 3072, factor)
    paint = Surface(surfaces, spec["paint"]).at(4096, 2560, factor, turned=True)
    timber_colour = rescale(timber[0], mean)
    # The painted boards keep the old brightness: the kit tints them with its own colours.
    # Their chips are calmed first, or every tint would turn them rust red.
    light = paint[0].mean(-1, keepdims=True)
    calm = 1 + np.clip(light / light.mean() - 1, -0.3, 0.12) * 0.35
    paint_colour = np.repeat(calm, 3, -1) * old(512, 0, 512, 4096).mean()
    for colour, bumps, rows, picks in (
        (timber_colour, timber[1], (0, 256), (1, 6)),
        (paint_colour, paint[1], (512, 768), (2, 7)),
    ):
        first = joint_offset(colour, 256)
        for y0, pick, shift in zip(rows, picks, (0, 1360)):
            top = first + pick * 256
            put(
                y0,
                0,
                wrapped(colour, top, shift, 256, 4096),
                wrapped(bumps, top // factor, shift // factor, 256 // factor, 4096 // factor),
            )

    # Stones: each cell is one rounded face of a painted field stone, mossy here and there.
    from atlas_hollow_plains import stones  # imports this module, so not at the top

    name, mean = spec["stone"]
    field = Surface(surfaces, name)
    boxes = stones(field, 16)
    scale = field.albedo.width / 1024
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(100 + k)
        top, left, bottom, right = (int(v * scale) for v in boxes[k % len(boxes)])
        inset_y, inset_x = (bottom - top) // 6, (right - left) // 6
        box = (left + inset_x, top + inset_y, right - inset_x, bottom - inset_y)
        cut = field.albedo.crop(box).resize((512, 512), Image.Resampling.LANCZOS)
        colour = np.asarray(cut, np.float32) / 255
        cut = field.normal.crop(box).resize((512 // factor,) * 2, Image.Resampling.LANCZOS)
        bumps = np.asarray(cut, np.float32) / 127.5 - 1
        colour = colour.mean((0, 1)) + (colour - colour.mean((0, 1))) * 0.55
        if k < 8:
            colour = rescale(colour, mean)
        else:  # tinted by the kit: neutral, as bright as before
            colour = colour.mean(-1, keepdims=True) * np.array((0.98, 1.0, 1.01), np.float32)
            colour = colour * (old(y0, x0, 512, 512).mean() / colour.mean())
        height = None
        if k % 4 == 1:
            colour, height = mossy(rng, colour, np.zeros((512, 512)), 0.95, spec["moss"])
        put(y0, x0, colour, bumps, height)

    # Daubed walls: the plaster surface, stained by the damp that climbs from the water.
    rng = np.random.default_rng(7)
    plaster = Surface(surfaces, spec["lime"]).at(1024, 1024, factor)
    colour = np.tile(plaster[0], (1, 2, 1))
    bumps = np.tile(plaster[1], (1, 2, 1))
    before = old(2048, 0, 1024, 2048)
    mottle = colour.mean(-1, keepdims=True) / colour.mean()
    broad = band(rng, 1024, 2048, 220, 160)[..., None]
    colour = before.mean((0, 1)) * (1 + (mottle - 1) * 0.9 + broad * 0.05)
    colour = colour * np.array((1.0, 0.97, 0.9))
    y = np.mgrid[0:1024, 0:2048][0] / 1024
    damp = smooth(0.62, 1.0, y + band(rng, 1024, 2048, 90, 40) * 0.14)
    colour = tone(colour, (116, 112, 84), damp * 0.6)
    moss = smooth(0.88, 1.05, y + band(rng, 1024, 2048, 60, 30) * 0.13 + band(rng, 1024, 2048, 7, 7) * 0.05)
    green = np.array(spec["moss"], np.float32) / 255 * (1 + band(rng, 1024, 2048, 4, 4) * 0.4)[..., None]
    colour = colour + (green - colour) * (moss * 0.85)[..., None]
    put(2048, 0, colour, bumps, moss * 3.0 + damp * 0.3)

    # Reed roof, weathered, with moss where the rain stays.
    name, mean = spec["thatch"]
    reed = Surface(surfaces, name).at(2048, 2048, factor)
    colour = rescale(reed[0][:1024], mean)
    bumps = reed[1][: 1024 // factor]
    rng = np.random.default_rng(11)
    grey = smooth(0.2, 0.9, band(rng, 1024, 2048, 130, 90))
    colour = tone(colour, (128, 118, 100), grey * 0.18)
    moss = smooth(0.95, 1.35, band(rng, 1024, 2048, 80, 50) + band(rng, 1024, 2048, 9, 14) * 0.6)
    colour = tone(colour, spec["moss"], moss * 0.45)
    put(3072, 0, colour, bumps, moss * 1.5)

    # Cut ends of the piles: the old rings, gone silver.
    for x0 in (2048, 2560):
        part = old(3072, x0, 512, 512)
        silver = part.mean(-1, keepdims=True) * np.array((0.95, 0.9, 0.8), np.float32)
        part = part + (silver - part) * 0.55
        albedo[3072:3584, x0 : x0 + 512] = (np.clip(part, 0, 1) * 255 + 0.5).astype(np.uint8)

    # Turf and moss cushions: the sage of the marsh instead of the gold of the plains.
    part = rescale(old(2048, 2048, 1024, 2048), spec["turf"])
    albedo[2048:3072, 2048:4096] = (np.clip(part, 0, 1) * 255 + 0.5).astype(np.uint8)

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/{land}_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/{land}_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:5])
