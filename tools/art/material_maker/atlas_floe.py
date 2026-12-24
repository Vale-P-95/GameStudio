"""Building atlas of the Floe (concept 10-floe-costa): same layout as the village atlas.

The kit pieces of the Floe paint hides, snow, bone, ice and canvas on the lime region of the atlas
and tint it with their vertex colours, so that region stays pale: soft pelts and short fur
(surface_hide, surface_fur) with the blue hollows of packed snow (surface_snow), and seams kept
faint because the snow heaps read the same texels. The thatch region, which no Floe piece reads,
holds the sewn hides alone at full strength, ready for when their UVs move there. Wood is
sea-bleached driftwood, bare stone is blue slate without moss; turf and small cells stay as in the
village atlas. Rock, ice, bone and wood with materials of their own do not read this atlas.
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
    "rime": (226, 236, 246),
}
# Strength of the hide painting on red, green and blue: seams shade cool, so snow stays clean.
HIDE_DEPTH = (0.62, 0.57, 0.48)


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
        soft = 0.2 if 8 <= k <= 10 else 0.25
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

    # Hides, snow, bone, ice and canvas share this region, 2 by 1 metres at about 1000 px a metre.
    def shared(name, tile):
        """Albedo and normals of a surface, `tile` px wide, repeated over the region."""
        painted, bumps = Surface(surfaces, name).at(tile, tile, factor)
        colour = wrapped(painted, 0, 0, 1024, 2048)
        return colour, wrapped(bumps, 0, 0, 1024 // factor, 2048 // factor)

    skins, skin_bumps = shared("hide", 2048)
    fur, fur_bumps = shared("fur", 1024)
    packed, packed_bumps = shared("snow", 2048)
    rng = np.random.default_rng(7)
    furred = smooth(-0.1, 0.9, band(rng, 1024, 2048, 260, 170) + band(rng, 1024, 2048, 40, 40) * 0.3)
    sewn = light_of(skins) / np.median(light_of(skins)) - 1
    hairs = light_of(fur)[..., 0]
    soft = np.asarray(
        Image.fromarray(hairs).resize((64, 32), Image.Resampling.BOX).resize((2048, 1024))
    )
    hairs = (hairs - soft)[..., None] / hairs.mean()
    before = old(2048, 0, 1024, 2048).reshape(-1, 3)
    pale = np.percentile(light_of(before), 75)
    pelt = light_of(shared("fur", 2048)[0])
    blotch = np.clip(pelt / pelt.mean() - 1, -0.4, 0.3)
    hollows = packed / np.percentile(packed, 80, axis=(0, 1)) - 1
    small = furred[::factor, ::factor][..., None]

    def sewn_skins(seams, fur_depth, drifts, relief):
        """Pale pelts: `seams` bounds the hide painting, `drifts` lays the blue hollows."""
        colour = pale * (1 + np.clip(sewn, *seams) * np.array(HIDE_DEPTH, np.float32))
        colour = colour * (1 + hairs * furred[..., None] * fur_depth) * (1 + blotch * 0.32)
        colour = colour * (1 + hollows * drifts)
        bumps = skin_bumps[..., :2] * relief + fur_bumps[..., :2] * small * 0.35
        bumps = bumps + packed_bumps[..., :2] * drifts
        bumps = np.concatenate((bumps, np.ones_like(small)), -1)
        return colour, bumps / np.linalg.norm(bumps, axis=-1, keepdims=True)

    # Shared by hides, snow, bone and ice: seams stay a whisper, or the snow heaps look sewn.
    put(2048, 0, *sewn_skins((-0.07, 0.07), 0.55, 0.55, 0.12))
    # No Floe piece reads the thatch region yet: it holds the hides alone, at full strength, for
    # the day the kit moves their UVs one region down (v + 0.25).
    put(3072, 0, *sewn_skins((-0.65, 0.45), 0.95, 0.0, 0.8))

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
