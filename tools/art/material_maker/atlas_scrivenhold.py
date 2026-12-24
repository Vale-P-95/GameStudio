"""Building atlas of Scrivenhold: dressed city stone, blue-shuttered paint, slate and walnut.

Same layout as the village atlas, so every kit piece wears it without a new UV. The city builds
its ashlar block by block, and every block face reads the plaster region of the atlas: there goes
the paint of the stones of surface_stone_city (the source of the city limestone too), with no
joints, since the joints are geometry. Grey squares are the slates and paving slabs, the painted
strip is kept neutral for the kit tints (blue shutters, brown doors), the beams are dark walnut.
    python tools/art/material_maker/atlas_scrivenhold.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir>
writes <out_dir>/scrivenhold_kit_albedo.png and scrivenhold_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from land_atlas import rescale
from surface_atlas import LANDS, Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone, veins

LANDS["scrivenhold"] = {
    "timber": ("wood_salt", (102, 74, 55)),
    "paint": "paint_peeled",
    "stone": "stone_city",
}
## How much of the painted contrast stays: the concepts paint smooth, calm surfaces.
STONE_CONTRAST = 0.55
TIMBER_CONTRAST = 0.45
## Window of one block face of surface_stone_city, inside its joints (pixels).
FACE = (176, 288)


def block_faces(surface):
    """Corners of the windows of the stone tile that hold no joint."""
    light = np.asarray(surface.albedo.convert("L"), np.float32)
    joint = light < ndi.uniform_filter(light, 301, mode="wrap") * 0.78
    total = np.zeros((light.shape[0] + 1, light.shape[1] + 1), np.int64)
    total[1:, 1:] = joint.cumsum(0).cumsum(1)
    h, w = FACE
    inside = total[h:, w:] - total[:-h, w:] - total[h:, :-w] + total[:-h, :-w]
    rows, cols = np.nonzero(inside[::8, ::8] <= h * w * 0.004)
    return np.stack([rows, cols], 1) * 8


def quilt(rng, surface, faces, height, width, factor):
    """A joint-free field of paint and relief, sewn from block faces. Returns the light (mean 1)
    and the slopes; the blend keeps the contrast of the painting."""
    light = np.asarray(surface.albedo.convert("L"), np.float32) / 255
    slopes = np.asarray(surface.normal, np.float32)[..., :2] / 127.5 - 1
    h, w = FACE
    window = np.outer(np.hanning(h + 2)[1:-1], np.hanning(w + 2)[1:-1]).astype(np.float32)
    paint = np.zeros((height + 2 * h, width + 2 * w), np.float32)
    bumps = np.zeros((height + 2 * h, width + 2 * w, 2), np.float32)
    weight = np.zeros_like(paint)
    power = np.zeros_like(paint)
    for y in range(0, height + h // 2, h // 2):
        for x in range(0, width + w // 2, w // 2):
            top, left = faces[rng.integers(len(faces))]
            part = light[top : top + h, left : left + w]
            paint[y : y + h, x : x + w] += (part / part.mean() - 1) * window
            bumps[y : y + h, x : x + w] += slopes[top : top + h, left : left + w] * window[..., None]
            weight[y : y + h, x : x + w] += window
            power[y : y + h, x : x + w] += window**2
    cut = (slice(h // 2, h // 2 + height), slice(w // 2, w // 2 + width))
    keep = np.sqrt(np.maximum(power[cut], 1e-6))
    paint = 1 + paint[cut] / keep
    bumps = bumps[cut] / np.maximum(weight[cut], 1e-6)[..., None]
    small = bumps.reshape(height // factor, factor, width // factor, factor, 2).mean((1, 3))
    # the finest grain of the painted normal glitters under a low sun: the kit shader has its own
    small = ndi.gaussian_filter(small, (1.6, 1.6, 0))
    up = np.sqrt(np.clip(1 - (small**2).sum(-1), 0.04, 1))
    return paint, np.dstack([small, up])


def dressed(rng, light):
    """Chisel grain, pits, a few fissures and pale rubbed spots over the painted light."""
    h, w = light.shape
    pits = smooth(0.62, 0.9, band(rng, h, w, 9, 7))
    crack = veins(rng, h, w, 210, 0.14) * smooth(0.35, 0.75, band(rng, h, w, 260, 200))
    broad = band(rng, h, w, 260, 170)
    # the painted drips would turn into long stripes on the tall party walls: calm them
    drips = ndi.gaussian_filter(light, (24, 1.5)) - ndi.gaussian_filter(light, (24, 24))
    light = 1 + (light - drips * 0.8 - 1) * STONE_CONTRAST
    colour = light * (1 + broad * 0.07 - pits * 0.07 - crack * 0.25)
    height = -pits * 1.4 - crack * 2.6
    colour = np.repeat(colour[..., None], 3, 2)
    # stones of one quarry are never one grey: cool blooms and warm stains
    cool = smooth(0.15, 0.9, band(rng, h, w, 200, 150))
    warm = smooth(0.35, 0.95, band(rng, h, w, 150, 120))
    colour = colour * (1 + (np.array((0.96, 0.98, 1.035), np.float32) - 1) * cool[..., None])
    colour = colour * (1 + (np.array((1.045, 1.0, 0.93), np.float32) - 1) * warm[..., None])
    return colour, height


def main(source, surfaces, out_dir):
    spec = LANDS["scrivenhold"]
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

    # Beams and doors in dark walnut; painted boards neutral, as bright as before for the tints.
    name, mean = spec["timber"]
    timber = Surface(surfaces, name).at(4096, 3072, factor)
    paint = Surface(surfaces, spec["paint"]).at(4096, 2560, factor, turned=True)
    grey = paint[0].mean(-1, keepdims=True)
    # doors and shutters are kept in good order here: the peeled spots barely show
    calm = 1 + np.clip(grey / grey.mean() - 1, -0.3, 0.12) * 0.2
    paint_colour = calm * old(512, 0, 512, 4096).mean((0, 1))
    wood = rescale(timber[0], mean)
    wood = wood.mean((0, 1)) + (wood - wood.mean((0, 1))) * TIMBER_CONTRAST
    for colour, bumps, rows, picks in (
        (wood, timber[1] * 0.5, (0, 256), (1, 6)),
        (paint_colour, paint[1] * 0.3, (512, 768), (2, 7)),
    ):
        first = joint_offset(colour, 256)
        for y0, pick in zip(rows, picks):
            top = first + pick * 256
            put(
                y0,
                0,
                wrapped(colour, top, 0, 256, 4096),
                wrapped(bumps, top // factor, 0, 256 // factor, 4096 // factor),
            )

    stone = Surface(surfaces, spec["stone"])
    faces = block_faces(stone)

    # Square stones, cut from the same paint: the first eight are slabs in the old warm colour,
    # the other eight are the slates and grey slabs that the kit tints, with a harder cleave.
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(300 + k)
        before = old(y0, x0, 512, 512)
        light, bumps = quilt(rng, stone, faces, 512, 512, factor)
        colour, height = dressed(rng, light)
        if k < 8:
            colour = colour * before.mean((0, 1))
        else:
            cleave = band(rng, 512, 512, 150, 14)
            colour = colour.mean(-1, keepdims=True) * (1 + cleave * 0.09)[..., None]
            colour = colour / colour.mean() * before.mean() * np.array((0.98, 1.0, 1.02))
            height = height + cleave * 2.2
        put(y0, x0, colour, bumps * 0.55, height)

    # Block faces of the city walls (the plaster region).
    rng = np.random.default_rng(23)
    light, bumps = quilt(rng, stone, faces, 1024, 2048, factor)
    # the gable and party walls stretch this region seven times upwards: keep its finest
    # strokes soft, or they turn into stripes there
    light = ndi.gaussian_filter(light, (0.0, 2.5))
    light = 1 + (light - 1) * 0.85
    colour, height = dressed(rng, light)
    level = old(2048, 0, 1024, 2048).mean()
    colour = colour * level * np.array((0.975, 0.99, 1.025), np.float32)
    # rain keeps a few dark runs on the stone, as on the concept of the chancellery
    runs = smooth(0.45, 1.0, band(rng, 1024, 2048, 16, 190)) * smooth(
        0.1, 0.8, band(rng, 1024, 2048, 220, 180)
    )
    colour = tone(colour, (112, 114, 126), runs * 0.12)
    height = ndi.gaussian_filter(height, 4)
    put(2048, 0, colour, bumps * 0.6, height * 0.6)

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/scrivenhold_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/scrivenhold_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
