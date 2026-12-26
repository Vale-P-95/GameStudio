"""Gives real relief to the building atlas of a land (kit_surface.gdshader, kit_relief.gdshaderinc).

Every wall, roof and beam of a land wears one 4096 atlas. Its old relief was a 2048 slope map,
nearly flat on plaster and dressed stone, so the buildings read as coloured paper from close by.
Here each zone of the atlas gets a height of its own: either a new surface made with Material
Maker (atlas_faces.py), graded to the colour the zone already had, or the height
hidden in the old slopes and in the paint of the zone. Slope, height and hollows come out of the
same height field, so light, parallax and shadow agree.

    python tools/art/material_maker/atlas_volume.py <land> <dir of the faces>|- [--sheet out.jpg]

Reads and writes assets/art/3d/environments/<land>/<land>_kit/: `_albedo.png` (kept in place) and
`_volume.webp` (rg slope, b height, a sky seen by the hollows). What goes in each zone is in
tools/art/material_maker/atlas_volume/<land>.json; the original paint is taken from `_base` files
in the faces folder when they exist, so the script can run again on its own output: they are the `_kit_albedo.png` and `_kit_relief.png`
of commit 97005ee1 (`git show 97005ee1:<path> | git lfs smudge > <land>_base_albedo.png`).
The faces come from `lib3d/family_*face*.py` and `family_plaster_*.py` through build.py --master.
"""

import argparse
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SIZE = 4096
# name: (x, y, width, height, depth in pixels): the same depths as kit_zone() in the shader
ZONES = {
    "timber": (0, 0, 4096, 512, 13.0),
    "paint": (0, 512, 4096, 512, 13.0),
    "stone_warm": (0, 1024, 4096, 512, 26.0),
    "stone_cold": (0, 1536, 4096, 512, 26.0),
    "plaster": (0, 2048, 2048, 1024, 16.0),
    "turf": (2048, 2048, 2048, 1024, 26.0),
    "roof": (0, 3072, 2048, 1024, 40.0),
}
# share of that depth used by the zones that keep their old paint
REACH = {"timber": 0.8, "paint": 0.8, "turf": 0.6}
# blur (pixels) of the paint read as height: straw and blades are not sand
SOFT = {"turf": 2.0, "roof": 1.6}
CELL = 512
CELL_DEPTH = 9.0
# the second atlas of the plains: fences, dry stone and hay
HOUSE = "hollow_plains_house"
SMALL = [(x, 3072) for x in range(2048, 4096, CELL)] + [(2048, 3584)]
LUMA = np.array((0.299, 0.587, 0.114), np.float32)
# the lit glass between four stones: nothing of the stone may touch it
GLASS = (slice(1536 - 48, 1536 + 48), slice(2048 - 48, 2048 + 48))


def spread(field, low=1.0, high=99.0):
    """Stretches a field to 0..1, a few extremes apart."""
    a, b = np.percentile(field[::4, ::4], (low, high))
    return np.clip((field - a) / max(b - a, 1e-6), 0, 1)


def heal(slope):
    """Height whose slopes are `slope` (h, w, 2: right and down), by least squares."""
    h, w = slope.shape[:2]
    # mirrored, so the borders do not have to meet
    gx = np.block([[slope[..., 0], -slope[:, ::-1, 0]], [slope[::-1, :, 0], -slope[::-1, ::-1, 0]]])
    gy = np.block([[slope[..., 1], slope[:, ::-1, 1]], [-slope[::-1, :, 1], -slope[::-1, ::-1, 1]]])
    fx = np.fft.rfftfreq(2 * w)[None, :] * 2j * np.pi
    fy = np.fft.fftfreq(2 * h)[:, None] * 2j * np.pi
    power = np.abs(fx) ** 2 + np.abs(fy) ** 2
    power[0, 0] = 1
    field = (np.fft.rfft2(gx) * np.conj(fx) + np.fft.rfft2(gy) * np.conj(fy)) / power
    return np.fft.irfft2(field, s=(2 * h, 2 * w))[:h, :w].astype(np.float32)


def old_height(colour, slope, paint, soft):
    """Height of a zone that keeps its paint: its old slopes, plus what the painter drew dark."""
    form = heal(slope)
    form = form - ndi.gaussian_filter(form, 90, mode="nearest")
    light = colour @ LUMA
    dark = light - ndi.gaussian_filter(light, 40, mode="nearest")
    dark = ndi.gaussian_filter(dark, soft)
    return spread(spread(form) * (1 - paint) + spread(dark, 0.5, 96) * paint, 0.3, 99.7)


def shape(height, depth):
    """Slope (as a normal map, y towards the top of the picture) and sky of a height field."""
    deep = height * depth
    gx = ndi.sobel(deep, 1, mode="nearest") / 8
    gy = ndi.sobel(deep, 0, mode="nearest") / 8
    n = np.sqrt(gx * gx + gy * gy + 1)
    sky = np.ones_like(height)
    for radius, weight in ((4, 0.9), (14, 1.0), (40, 0.8)):
        around = ndi.gaussian_filter(deep, radius, mode="nearest")
        sky *= 1 - np.clip((around - deep) / (radius * 0.55 + 4), 0, 0.6) * weight
    return np.stack([-gx / n * 0.5 + 0.5, gy / n * 0.5 + 0.5, height, sky], -1)


def read_face(folder, name):
    """A Material Maker face: colour and height, both 0..1."""
    both = Image.open(os.path.join(folder, name + "_albedo_height.webp"))
    data = np.asarray(both.convert("RGBA"), np.float32) / 255
    return data[..., :3], data[..., 3]


def cut(field, width, height, scale, start):
    """A width x height piece of a tileable field, `scale` pixels of the atlas for each of its."""
    size = field.shape[0]
    side = int(round(size * scale))
    big = Image.fromarray(np.uint8(np.clip(field, 0, 1) * 255 + 0.5))
    if side != size:
        big = big.resize((side, side), Image.LANCZOS)
    big = np.asarray(big, np.float32) / 255
    rows = (np.arange(height) + int(start[1] * side)) % side
    cols = (np.arange(width) + int(start[0] * side)) % side
    return big[rows][:, cols]


def grade(colour, target, keep):
    """Gives `colour` the mean of `target`; `keep` is how much of its own hue changes survive."""
    light = colour @ LUMA
    hue = colour / np.maximum(light[..., None], 1e-3)
    mean = hue.reshape(-1, 3).mean(0)
    goal = target.reshape(-1, 3).mean(0)
    goal_light = float(goal @ LUMA)
    out = light[..., None] / float(light.mean()) * goal_light
    out = out * (goal / goal_light) * (1 + (hue / mean - 1) * keep)
    return out * (goal_light / max(float((np.clip(out, 0, 1) @ LUMA).mean()), 1e-3))


def build(land, faces):
    folder = os.path.join(ROOT, "assets/art/3d/environments", land, land + "_kit")
    base = os.path.join(folder, land + "_kit_")
    if land == HOUSE:
        base = os.path.join(ROOT, "assets/art/3d/environments/hollow_plains", land, land + "_")
    with open(os.path.join(HERE, "atlas_volume", land + ".json"), encoding="utf-8") as file:
        plan = json.load(file)
    old = os.path.join(faces, land + "_base_%s.png")
    colour = Image.open(old % "albedo" if os.path.exists(old % "albedo") else base + "albedo.png")
    colour = np.asarray(colour.convert("RGB"), np.float32) / 255
    slope = Image.open(old % "relief" if os.path.exists(old % "relief") else base + "relief.png")
    slope = slope.convert("RGB").resize((SIZE, SIZE), Image.BICUBIC)
    slope = np.asarray(slope, np.float32)[..., :2] / 127.5 - 1
    slope = np.stack([-slope[..., 0], slope[..., 1]], -1)
    out = colour.copy()
    volume = np.zeros((SIZE, SIZE, 4), np.float32)
    volume[...] = (0.5, 0.5, 1.0, 1.0)
    zones = dict(ZONES)
    for i, (x, y) in enumerate(SMALL):
        zones["cell_%d" % i] = (x, y, CELL, CELL, CELL_DEPTH)
    for name, (x, y, w, h, depth) in zones.items():
        here = (slice(y, y + h), slice(x, x + w))
        want = plan.get(name, {})
        if "face" in want:
            face, height = read_face(faces, want["face"])
            scale = want.get("scale", 1.0)
            start = want.get("start", (0.0, 0.0))
            piece = np.stack([cut(face[..., k], w, h, scale, start) for k in range(3)], -1)
            height = cut(height, w, h, scale, start)
            goal = np.array(want["rgb"], np.float32)[None, None] / 255 if "rgb" in want else colour[here]
            piece = grade(piece, goal, want.get("hue", 0.8))
            # the slow stains of the old paint stay: they are the look of the land
            stain = ndi.gaussian_filter(colour[here], (60, 60, 0), mode="nearest")
            stain = stain / np.maximum(stain.reshape(-1, 3).mean(0), 1e-3)
            piece = piece * (1 + (stain - 1) * want.get("stain", 0.6))
            piece = piece * want.get("value", 1.0)
            # painted strokes softer than the carved ones: the light draws the rest
            calm = ndi.gaussian_filter(piece, (24, 24, 0), mode="nearest")
            piece = calm + (piece - calm) * want.get("contrast", 1.0)
        else:
            piece = colour[here]
            height = old_height(piece, slope[here], want.get("paint", 0.45), SOFT.get(name, 0.8))
        height = 1 - (1 - height) * want.get("reach", REACH.get(name, 1.0))
        made = shape(height, depth)
        # the hollows are painted a little too, warm like the sepia of the line
        crease = (1 - made[..., 3:]) * want.get("crease", 0.35)
        before = float((np.clip(piece, 0, 1) @ LUMA).mean())
        piece = piece * (1 - crease * np.array((0.85, 0.95, 1.0), np.float32))
        # seen from afar the zone keeps the tone it had
        piece *= before / max(float((np.clip(piece, 0, 1) @ LUMA).mean()), 1e-3)
        out[here] = piece
        volume[here] = made
    out[GLASS] = colour[GLASS]
    volume[GLASS] = (0.5, 0.5, 1.0, 1.0)
    return np.uint8(np.clip(out, 0, 1) * 255 + 0.5), np.uint8(np.clip(volume, 0, 1) * 255 + 0.5), base


def sheet(colour, volume, path):
    """Colour lit from the top left, a quarter of the size, next to the height."""
    n = volume[..., :2].astype(np.float32) / 127.5 - 1
    up = np.sqrt(np.clip(1 - (n**2).sum(-1), 0, 1))
    lit = np.clip(n[..., 0] * -0.5 + n[..., 1] * 0.5 + up * 0.7, 0, 1.3)
    lit = lit * (volume[..., 3] / 255.0)
    shown = np.uint8(np.clip(colour * lit[..., None] * 1.25, 0, 255))
    pair = np.concatenate([shown, np.repeat(volume[..., 2:3], 3, -1)], 1)
    Image.fromarray(pair).resize((2400, 1200), Image.LANCZOS).save(path, quality=88)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("land")
    parser.add_argument("faces")
    parser.add_argument("--sheet")
    parser.add_argument("--out", help="write here instead of in the repository")
    args = parser.parse_args()
    colour, volume, base = build(args.land, args.faces)
    if args.out:
        base = os.path.join(args.out, os.path.basename(base))
    Image.fromarray(colour).save(base + "albedo.png")
    # exact: a lossy file would shift the colour of the texels under a low alpha
    Image.fromarray(volume).save(base + "volume.webp", quality=95, exact=True, method=4)
    if args.sheet:
        sheet(colour, volume, args.sheet)


if __name__ == "__main__":
    main()
