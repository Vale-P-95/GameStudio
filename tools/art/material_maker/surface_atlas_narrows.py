"""Building atlas of the Narrows harbour (concept 09), composed from the shared painted surfaces.

Same method and layout as surface_atlas.py, so every kit piece wears it without a new UV. The kit
tints the walls, painted boards and roof slates with vertex colours, so those regions stay near
neutral here: the coral of the lime and the grey-blue of the slates come mostly from the models.
    python tools/art/material_maker/surface_atlas_narrows.py
reads the village atlas and the surfaces, and overwrites narrows_kit_{albedo,relief}.png.
(It replaces the narrows branch of land_atlas.py, which must not be run over these files.)
"""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from land_atlas import mossy, rescale
from surface_atlas import Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone

ROOT = Path(__file__).resolve().parents[3]
ENVIRONMENTS = ROOT / "assets/art/3d/environments"
SOURCE = ENVIRONMENTS / "hollow_plains/hp_village_kit"
SURFACES = ROOT / "assets/art/environments/materials/surfaces"
OUT = ENVIRONMENTS / "narrows/narrows_kit"

TIMBER = (126, 95, 71)  # salt-worn warm timber
STONE = (188, 170, 142)  # pale warm stone
THATCH = (174, 144, 100)  # reed greyed by salt
TURF = (132, 134, 82)
MOSS = (104, 116, 52)
# Cool cast of the stone row the kit tints: slate roofs turn blue-grey, pale walls stay near neutral.
SLATE_CAST = np.array((0.96, 0.99, 1.05), np.float32)


def flag_faces(colour, count):
    """Squares (top, left, side) lying inside the biggest flagstones of the paving, clear of joints."""
    step = 4
    small = colour[::step, ::step]
    red, green = small[..., 0], small[..., 1]
    stone = (small.mean(-1) > 0.55) & (green < red * 1.01)
    stone = ndi.binary_opening(stone, iterations=2)
    stone[[0, -1]] = stone[:, [0, -1]] = False  # no square may leave the picture
    labels, total = ndi.label(stone)
    depth = ndi.distance_transform_cdt(stone, metric="chessboard")
    peaks = ndi.maximum_position(depth, labels, range(1, total + 1))
    faces = sorted(((int(depth[p]), p) for p in peaks), reverse=True)[:count]
    return [((y - d + 1) * step, (x - d + 1) * step, (2 * d - 1) * step) for d, (y, x) in faces]


def crop(array, face, scale, size):
    """One face cut from a surface layer `scale` times smaller than the albedo, resized."""
    top, left, side = (v // scale for v in face)
    part = array[top : top + side, left : left + side]
    zoom = (size / part.shape[0], size / part.shape[1], 1)
    return ndi.zoom(part, zoom, order=1, mode="nearest", grid_mode=True)


def main():
    albedo = np.asarray(Image.open(SOURCE / "hp_village_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(SOURCE / "hp_village_kit_relief.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    village = albedo.copy()

    def put(y0, x0, colour, bumps, height=None):
        h, w = colour.shape[:2]
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        bh, bw = h // factor, w // factor
        normal[y0 // factor : y0 // factor + bh, x0 // factor : x0 // factor + bw] = bumps
        if height is not None:
            carve(normal, y0, x0, height.astype(np.float32), factor, 1.0)

    def old(y0, x0, h, w):
        return village[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255

    # Beams (salt-worn timber) and painted boards (tinted by the kit, so kept neutral and bright).
    timber = Surface(SURFACES, "wood_salt").at(4096, 3072, factor)
    paint = Surface(SURFACES, "paint_peeled").at(4096, 2560, factor, turned=True)
    timber_colour = rescale(timber[0], TIMBER)
    calm = paint[0] + (paint[0].mean(-1, keepdims=True) - paint[0]) * 0.55
    calm = calm.mean() + (calm - calm.mean()) * 0.75
    paint_colour = calm * (old(512, 0, 512, 4096).mean() / calm.mean())
    for colour, bumps, rows, picks, salted in (
        (timber_colour, timber[1], (0, 256), (1, 6), True),
        (paint_colour, paint[1], (512, 768), (2, 7), False),
    ):
        first = joint_offset(colour, 256)
        for y0, pick in zip(rows, picks):
            top = first + pick * 256
            part = wrapped(colour, top, 0, 256, 4096)
            if salted:  # bleached by the sea, in long soft runs
                rng = np.random.default_rng(20 + y0)
                bleach = smooth(0.2, 1.0, band(rng, 256, 4096, 420, 60))
                part = tone(part, (178, 160, 136), bleach * 0.3)
            slopes = wrapped(bumps, top // factor, 0, 256 // factor, 4096 // factor)
            put(y0, 0, part, slopes)

    # Stones: each cell is one flagstone face. The second row is tinted by the kit and is also
    # what the roof slates sample: it keeps its brightness and takes the grain and hues of slate.
    flag = Surface(SURFACES, "flag_coast").at(4096, 4096, factor)
    faces = flag_faces(flag[0], 16)
    slate = Surface(SURFACES, "sea_slate").at(1024, 1024, factor)[0]
    # the slates' own blues and violets, without the moss that grows on them
    stony = (slate[..., 1] < slate[..., 2]).astype(np.float32)[..., None]
    hues = ndi.gaussian_filter(slate * stony, (14, 14, 0), mode="wrap")
    hues = hues / np.maximum(ndi.gaussian_filter(stony, (14, 14, 0), mode="wrap"), 1e-3)
    hues = hues / hues.mean(-1, keepdims=True)
    hues = 1 + (hues - hues.reshape(-1, 3).mean(0)) * 0.3
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(300 + k)
        colour = crop(flag[0], faces[k], 1, 512)
        bumps = crop(flag[1], faces[k], factor, 512 // factor)
        if k < 8:
            colour = rescale(colour, STONE)
        else:
            light = colour.mean(-1, keepdims=True)
            light = 1 + (light / light.mean() - 1) * 0.8
            streak = band(rng, 512, 512, 4, 110) * 0.7 + band(rng, 512, 512, 2, 40) * 0.3
            top, left = rng.integers(0, 512, 2)
            colour = light * (1 + streak * 0.1)[..., None] * wrapped(hues, top, left, 512, 512)
            colour = colour * SLATE_CAST * (old(y0, x0, 512, 512).mean() / colour.mean())
        height = None
        if k % 4 == 1:
            colour, height = mossy(rng, colour, np.zeros((512, 512)), 0.85, MOSS)
        put(y0, x0, colour, bumps, height)

    # Lime walls: the coral plaster drained of its pink (the kit paints it), with its fallen
    # patches turned to the warm rubble underneath, salt bloom and damp at the foot.
    coral = Surface(SURFACES, "coral_plaster").at(1024, 1024, factor)
    colour = np.tile(coral[0], (1, 2, 1))
    bumps = np.tile(coral[1], (1, 2, 1))
    fallen = smooth(0.05, 0.11, (colour[..., 1] - colour[..., 2]) / np.maximum(colour[..., 0], 0.05))
    light = colour.mean(-1)
    sound_light = float((light * (1 - fallen)).sum() / (1 - fallen).sum())
    chroma = colour / np.maximum(light[..., None], 0.05)
    chroma = chroma / chroma[fallen < 0.5].mean(0)
    before = old(2048, 0, 1024, 2048)
    base = before.mean((0, 1)) * np.array((0.99, 0.985, 0.985), np.float32)
    # the part of the zone that the kit reuses for hanging cloth must stay clean
    rows, cols = np.mgrid[0:1024, 0:2048]
    cloth = ((cols > 70) & (cols < 915) & (rows > 195) & (rows < 830)).astype(np.float32)
    sound = 1 - ndi.gaussian_filter(cloth, 40)
    mottle = 1 + (light / sound_light - 1) * (0.25 + 0.35 * sound)
    wall = base * mottle[..., None] * (1 + (chroma - chroma.mean((0, 1))) * 0.07)
    under = np.array((0.76, 0.65, 0.50), np.float32) * (light / light[fallen > 0.5].mean())[..., None]
    fallen = fallen * sound
    wall = wall + (under - wall) * fallen[..., None]
    bumps[..., :2] *= 1 - ndi.zoom(1 - sound, 1 / factor, order=1)[..., None] * 0.8
    rng = np.random.default_rng(7)
    y = rows.astype(np.float32) / 1024
    damp = smooth(0.76, 1.02, y + band(rng, 1024, 2048, 90, 40) * 0.13)
    wall = tone(wall, (120, 120, 108), damp * 0.4)
    bloom = smooth(0.3, 1.0, band(rng, 1024, 2048, 46, 70)) * smooth(0.55, 0.85, y)
    wall = tone(wall, (236, 232, 220), bloom * 0.35)
    put(2048, 0, wall, bumps)

    # Reed roof (worn by the marsh and mountain pieces while in the Narrows), greyed by salt.
    reed = Surface(SURFACES, "hp_thatch").at(2048, 2048, factor)  # half a tile, straws twice as big
    reed = [layer[: layer.shape[0] // 2, : layer.shape[1] // 2] for layer in reed]
    colour = np.tile(rescale(reed[0], THATCH), (1, 2, 1))
    rng = np.random.default_rng(11)
    grey = smooth(0.2, 0.9, band(rng, 1024, 2048, 130, 90))
    colour = tone(colour, (140, 134, 122), grey * 0.35)
    put(3072, 0, colour, np.tile(reed[1], (1, 2, 1)))

    # Cut ends of the piles: partly silvered.
    for x0 in (2048, 2560):
        part = old(3072, x0, 512, 512)
        silver = part.mean(-1, keepdims=True) * np.array((0.96, 0.9, 0.8), np.float32)
        part = part + (silver - part) * 0.4
        albedo[3072:3584, x0 : x0 + 512] = (np.clip(part, 0, 1) * 255 + 0.5).astype(np.uint8)

    # Turf: the olive green of the coast.
    part = rescale(old(2048, 2048, 1024, 2048), TURF)
    albedo[2048:3072, 2048:4096] = (np.clip(part, 0, 1) * 255 + 0.5).astype(np.uint8)

    lx, ly, side = LIT_CELL
    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    Image.fromarray(albedo).save(OUT / "narrows_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(OUT / "narrows_kit_relief.png")


if __name__ == "__main__":
    main()
