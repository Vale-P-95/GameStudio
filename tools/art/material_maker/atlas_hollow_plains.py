"""Building atlas of Hollow Plains, composed from the shared painted surfaces.

Same layout as the village atlas, so every village piece wears it without a new UV: warm timber,
grained boards as pale as before under the kit colours, one painted field stone per square, lime
with the mottling of the plaster surface and golden thatch with twice as many bundles.
    python tools/art/material_maker/atlas_hollow_plains.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir>
writes <out_dir>/hollow_plains_kit_albedo.png and hollow_plains_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from land_atlas import mossy, rescale
from surface_atlas import LANDS, Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone

# Mean colours taken from the Hollow Plains concepts: honey timber, cream and ochre stone,
# golden straw.
LANDS["hollow_plains"] = {
    "timber": ("hp_timber", (146, 106, 72)),
    "grain": "hp_wood_light",
    "stone": "hp_fieldstone",
    "warm": (190, 170, 140),
    "pale": (198, 188, 170),
    "lime": "hp_plaster",
    "thatch": ("hp_thatch", (190, 141, 74)),
    "moss": (100, 106, 44),
}


# A wall is never one colour: honey, grey, rose and pale stones side by side.
HUES = np.array(
    (
        (0.0, 0.0, 0.0),
        (0.06, 0.0, -0.08),
        (-0.1, -0.08, -0.03),
        (0.04, -0.04, -0.07),
        (0.07, 0.07, 0.05),
        (-0.06, -0.06, -0.07),
        (-0.03, 0.01, 0.02),
    ),
    np.float32,
)


def stones(surface, count):
    """Boxes (y0, x0, y1, x1) of the roundest large stones of a fieldstone painting."""
    light = np.asarray(surface.albedo.convert("L").resize((1024, 1024)), np.float32)
    joint = light < ndi.uniform_filter(light, 61) - 24
    face = ndi.binary_opening(~joint, iterations=3)
    labels, _ = ndi.label(face)
    found = []
    for index, (rows, cols) in enumerate(ndi.find_objects(labels), 1):
        h, w = rows.stop - rows.start, cols.stop - cols.start
        fill = float((labels[rows, cols] == index).mean())
        if fill > 0.68 and 0.55 < h / w < 1.5:
            found.append((h * w * fill, (rows.start, cols.start, rows.stop, cols.stop)))
    found.sort(reverse=True)
    print(f"{len(found)} stones found")
    return [box for _, box in found[:count]]


def straws(rng, width, height, count):
    """Masks of loose straws and of the shadow under them; they wrap around both edges."""
    lit = Image.new("L", (width, height), 0)
    pen = ImageDraw.Draw(lit)
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        length, lean = rng.uniform(28, 96), rng.normal(0, 0.16)
        end = (x + length * np.sin(lean), y + length * np.cos(lean))
        shade, thick = int(rng.uniform(90, 255)), int(rng.integers(2, 5))
        for dx in (-width, 0, width):
            for dy in (-height, 0, height):
                line = [(x + dx, y + dy), (end[0] + dx, end[1] + dy)]
                pen.line(line, fill=shade, width=thick)
    lit = np.asarray(lit, np.float32) / 255
    shadow = np.roll(lit, (3, 4), (0, 1))
    return lit, np.clip(shadow - lit, 0, 1)


def main(source, surfaces, out_dir):
    spec = LANDS["hollow_plains"]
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

    # Beams: one plank of the warm timber for each strip of 256 rows.
    name, mean = spec["timber"]
    colour, bumps = Surface(surfaces, name).at(4096, 2048, factor)
    colour = rescale(colour, mean)
    start = joint_offset(colour, 256)
    for n, pick in enumerate((1, 4)):
        top = start + pick * 256
        put(
            n * 256,
            0,
            wrapped(colour, top, 0, 256, 4096),
            wrapped(bumps, top // factor, 0, 256 // factor, 4096 // factor),
        )

    # Painted boards: the kit brings their colours (doors, shutters, plank walls), so they stay
    # as pale as they were and only take the grain and the knots of a painted plank.
    grain, bumps = Surface(surfaces, spec["grain"]).at(4096, 2048, factor)
    light = grain.mean(-1)
    start = joint_offset(grain, 256)
    for n, pick in enumerate((2, 5)):
        top, y0 = start + pick * 256, 512 + n * 256
        mottle = wrapped(light, top, 0, 256, 4096) / light.mean() - 1
        colour = old(y0, 0, 256, 4096) * (1 + mottle * 0.55)[..., None]
        put(y0, 0, colour, wrapped(bumps, top // factor, 0, 256 // factor, 4096 // factor))

    # Stones: each square is one face, a whole painted field stone with its bevel and chips.
    stone = Surface(surfaces, spec["stone"])
    boxes = stones(stone, 16)
    grit = Surface(surfaces, "rock_sandstone").at(2048, 2048, factor)
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(100 + k)
        scale = stone.albedo.width / 1024
        top, left, bottom, right = (int(v * scale) for v in boxes[k % len(boxes)])
        inset_y, inset_x = (bottom - top) // 11, (right - left) // 11
        box = (left + inset_x, top + inset_y, right - inset_x, bottom - inset_y)
        cut = stone.albedo.crop(box).resize((512, 512), Image.Resampling.LANCZOS)
        colour = np.asarray(cut, np.float32) / 255
        cut = stone.normal.crop(box).resize((512 // factor,) * 2, Image.Resampling.LANCZOS)
        bumps = np.asarray(cut, np.float32) / 127.5 - 1
        # a fine grain under the brush, so the face still reads with the hand on it
        a, b = (int(v) for v in rng.integers(0, 1500, 2))
        fine = grit[0][a : a + 512, b : b + 512].mean(-1)
        fine = fine - ndi.gaussian_filter(fine, 9)
        colour = colour * (1 + fine * 0.5)[..., None]
        colour = colour.mean((0, 1)) + (colour - colour.mean((0, 1))) * 0.86
        colour = rescale(colour, spec["warm" if k < 8 else "pale"])
        colour = colour * (1 + HUES[(k * 5) % len(HUES)])
        # the hairline cracks and specks of the village square stay on the new face
        lines = old(y0, x0, 512, 512).mean(-1)
        lines = lines - ndi.gaussian_filter(lines, 7)
        colour = colour * (1 + lines * 0.9)[..., None]
        chips = smooth(0.72, 0.95, band(rng, 512, 512, 5, 4))
        broad = band(rng, 512, 512, 150, 110)
        colour = colour * (1 - chips * 0.16 + broad * 0.06)[..., None]
        height = fine * 6.0 - chips * 2.0
        if k % 3 == 2:  # pale lichen, as on the boulders of the concept sheet
            lichen = smooth(0.7, 0.95, band(rng, 512, 512, 26, 22) + band(rng, 512, 512, 5, 5) * 0.4)
            colour = tone(colour, (222, 218, 186), lichen * 0.65)
            height = height + lichen * 1.0
        if k % 4 == 1:
            colour, moss = mossy(rng, colour, np.zeros((512, 512)), 0.98, spec["moss"])
            height = height + moss * 0.8
        put(y0, x0, colour, bumps, height)

    # Lime walls: the painted village wall keeps its flakes and its clean cloth patch, and takes
    # the mottling and the trowel of the plaster surface. The hue stays in the vertex colours.
    plaster = Surface(surfaces, spec["lime"]).at(1024, 1024, factor)
    light = np.tile(plaster[0].mean(-1), (1, 2))
    mottle = light / light.mean() - 1
    colour = old(2048, 0, 1024, 2048) * (1 + mottle * 0.7)[..., None]
    colour = colour * np.array((1.0, 0.975, 0.925), np.float32)
    rng = np.random.default_rng(7)
    y = np.mgrid[0:1024, 0:2048][0] / 1024
    dust = smooth(0.74, 1.0, y + band(rng, 1024, 2048, 90, 40) * 0.12)
    colour = tone(colour, (176, 138, 92), dust * 0.35)
    bumps = normal[2048 // factor : 3072 // factor, 0 : 2048 // factor].copy()
    bumps[..., :2] += np.tile(plaster[1][..., :2], (1, 2, 1)) * 0.7
    put(2048, 0, colour, bumps)

    # Thatch: the painted bundles of the village, gone deeper gold, with single straws laid
    # over them one by one, each with its shadow, so the roof still reads from under the eaves.
    name, mean = spec["thatch"]
    # half the size of the village bundles: twice as many, still painted straw by straw
    reed = Surface(surfaces, name).at(2048, 2048, factor)
    colour = rescale(reed[0][:1024], mean)
    colour = np.clip(0.55 + (colour - 0.55) * 1.15, 0, 1)
    bumps = reed[1][: 1024 // factor]
    rng = np.random.default_rng(11)
    lit, shadow = straws(rng, 2048, 1024, 700)
    colour = colour * (1 - shadow * 0.3)[..., None]
    colour = tone(colour, (244, 214, 138), lit * 0.5)
    grey = smooth(0.3, 0.9, band(rng, 1024, 2048, 140, 90))
    colour = tone(colour, (138, 116, 90), grey * 0.22)
    put(3072, 0, colour, bumps, lit * 3.5 - shadow * 1.5)

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/hollow_plains_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/hollow_plains_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
