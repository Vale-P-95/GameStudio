"""Building atlas of the Floe (concept 10-floe-costa): same layout as the village atlas.

The kit pieces of the Floe paint hides, snow, bone and canvas on the lime region of the atlas and
tint it with their vertex colours, so that region must stay pale and even: soft creases of leather,
no peeled plaster. Wood is sea-bleached driftwood, bare stone is blue slate without moss. The
regions no Floe piece reads (thatch, turf, small cells) stay as in the village atlas. Rock, ice,
bone and wood with materials of their own do not read this atlas.
    python tools/art/material_maker/atlas_floe.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir>
writes <out_dir>/floe_kit_albedo.png and floe_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image

from surface_atlas import LANDS, Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone

# Mean colours taken from concept 10: warm driftwood, blue slate, pale hide and snow.
LANDS["floe"] = {
    "timber": ("wood_salt", (122, 90, 68)),
    "stone": ("rock_mountain", (112, 122, 146)),
    "hide": "leather",
    "rime": (226, 236, 246),
}
# Rows of the leather tile (0..1) between two of its seams: the hides bring their own stitches.
SEAMLESS_LEATHER = (0.137, 0.357)


def light_of(colour):
    return colour.mean(-1, keepdims=True)


def main(source, surfaces, out_dir):
    spec = LANDS["floe"]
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

    # Beams (own colour) and the strip the kit tints: the same driftwood, one plank per strip.
    name, mean = spec["timber"]
    wood = Surface(surfaces, name).at(4096, 3072, factor)
    light = light_of(wood[0]) / wood[0].mean()
    first = joint_offset(wood[0], 256)
    warm = np.array(mean, np.float32) / 255 * (1 + (light - 1) * 1.1)
    tinted = light_of(old(512, 0, 512, 4096)).mean() * (1 + (light - 1) * 0.9)
    tinted = tinted * np.array((1.02, 1.0, 0.96), np.float32)
    rng = np.random.default_rng(3)
    for colour, rows, picks in ((warm, (0, 256), (1, 6)), (tinted, (512, 768), (3, 8))):
        for y0, pick in zip(rows, picks):
            top = first + pick * 256
            part = wrapped(colour, top, 0, 256, 4096)
            bleach = smooth(0.35, 1.3, band(rng, 256, 4096, 260, 40))
            part = tone(part, (188, 190, 196), bleach * 0.22)
            put(y0, 0, part, wrapped(wood[1], top // factor, 0, 256 // factor, 4096 // factor))

    # Stones: blue slate faces, one per cell, without the moss of the other lands.
    name, mean = spec["stone"]
    rock = Surface(surfaces, name).at(4096, 4096, factor)
    slate = np.array(mean, np.float32) / 255
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(300 + k)
        top, left = (int(v) * factor for v in rng.integers(0, 4096 // factor, 2))
        part = light_of(wrapped(rock[0], top, left, 512, 512))
        bumps = wrapped(rock[1], top // factor, left // factor, 512 // factor, 512 // factor)
        # The first three tinted cells also dress the whale skull: soft faces, or bone reads as rock.
        soft = 0.2 if 8 <= k <= 10 else 0.65
        part = 1 + (part / part.mean() - 1) * soft
        if 8 <= k <= 10:
            bumps = bumps * np.array((0.2, 0.2, 1.0), np.float32)
        if k < 8:
            colour = slate * part
        else:  # tinted by the kit: cool, as bright as before
            bright = light_of(old(y0, x0, 512, 512)).mean()
            # These three stay a neutral warm grey, so the bone tint of the skull stays bone.
            hue = (1.01, 1.0, 0.96) if k <= 10 else (0.93, 0.99, 1.1)
            colour = np.array(hue, np.float32) * bright * part
        rime = smooth(1.0, 1.5, band(rng, 512, 512, 70, 40) + band(rng, 512, 512, 6, 6) * 0.5)
        colour = tone(colour, spec["rime"], rime * (0.1 if 8 <= k <= 10 else 0.25))
        put(y0, x0, colour, bumps)

    # Hides, snow, bone and canvas share this region: pale, with soft creases and brush marks.
    hide = Surface(surfaces, spec["hide"])
    top, bottom = (int(v * hide.albedo.height) for v in SEAMLESS_LEATHER)
    cut = (0, top, hide.albedo.width, bottom)
    crop = hide.albedo.crop(cut).resize((2048, 1024), Image.Resampling.LANCZOS)
    mottle = light_of(np.asarray(crop, np.float32) / 255)
    mottle = mottle / mottle.mean() - 1
    bumps = hide.normal.crop(cut).resize((2048 // factor, 1024 // factor), Image.Resampling.LANCZOS)
    bumps = np.asarray(bumps, np.float32) / 127.5 - 1
    bumps = bumps * np.array((0.45, 0.45, 1.0), np.float32)
    rng = np.random.default_rng(7)
    broad = band(rng, 1024, 2048, 190, 130)
    strokes = band(rng, 1024, 2048, 9, 70)
    folds = band(rng, 1024, 2048, 55, 190) + band(rng, 1024, 2048, 24, 70) * 0.4
    before = old(2048, 0, 1024, 2048).reshape(-1, 3)
    pale = np.percentile(light_of(before), 75)
    value = 1 + mottle * 0.5 + broad[..., None] * 0.05 + strokes[..., None] * 0.008
    colour = pale * value * np.array((1.0, 1.0, 1.005), np.float32)
    colour = tone(colour, (188, 196, 214), smooth(0.2, 1.4, -folds) * 0.3)
    put(2048, 0, colour, bumps, folds * 0.9)

    # Cut ends: old rings gone silver with salt.
    for x0 in (2048, 2560):
        part = old(3072, x0, 512, 512)
        silver = light_of(part) * np.array((0.93, 0.92, 0.9), np.float32)
        part = part + (silver - part) * 0.6
        albedo[3072:3584, x0 : x0 + 512] = (np.clip(part, 0, 1) * 255 + 0.5).astype(np.uint8)

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/floe_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/floe_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
