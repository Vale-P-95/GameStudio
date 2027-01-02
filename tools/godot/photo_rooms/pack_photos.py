#!/usr/bin/env python3
"""Turns the raw pictures of photo_rooms.gd into the two files of a RoomPhoto.

Usage: pack_photos.py RAW_FOLDER OUT_NAME FAR [PAINT_SIDE] [LIGHT_SIDE]
Writes OUT_NAME_foto.png (sRGB, distance in the alpha) and OUT_NAME_foto_luce.hdr, both with one
slice under the other, as Godot imports a Texture2DArray.
Where nothing was drawn (the openings) the nearest colour is spread, or the small levels of the
texture would bleed black on the edges.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

LIGHTS = 9
SAME = 0.1  # metres


def read(path: Path) -> np.ndarray:
    flat = np.fromfile(path, np.float16).astype(np.float32)
    side = int((flat.size // 4) ** 0.5)
    return flat.reshape(side, side, 4)[..., :3]


def shrink(image: np.ndarray, weight: np.ndarray, side: int) -> tuple[np.ndarray, np.ndarray]:
    """Mean of the drawn pixels only."""
    step = image.shape[0] // side
    cut = (side, step, side, step)
    total = weight.reshape(cut).sum((1, 3))
    summed = (image * weight[..., None]).reshape(*cut, 3).sum((1, 3))
    return summed / np.maximum(total, 1e-6)[..., None], (total > 0).astype(np.float32)


def spread(image: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """Fills the holes from a pyramid of smaller and smaller means."""
    if weight.min() > 0 or image.shape[0] == 1:
        return image
    half, drawn = shrink(image, weight, image.shape[0] // 2)
    filled = spread(half, drawn).repeat(2, 0).repeat(2, 1)
    return np.where(weight[..., None] > 0, image, filled)


def srgb(linear: np.ndarray) -> np.ndarray:
    linear = np.clip(linear, 0, 1)
    return np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def write_hdr(path: Path, image: np.ndarray) -> None:
    most = image.max(-1)
    mantissa, exponent = np.frexp(most)
    scale = np.where(most > 1e-9, mantissa * 256.0 / np.maximum(most, 1e-9), 0)
    rgbe = np.zeros((*most.shape, 4), np.uint8)
    rgbe[..., :3] = np.clip(image * scale[..., None], 0, 255)
    rgbe[..., 3] = np.where(most > 1e-9, exponent + 128, 0)
    high, wide = most.shape
    with open(path, "wb") as out:
        out.write(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n")
        out.write(f"-Y {high} +X {wide}\n".encode())
        out.write(rgbe.tobytes())


def main() -> None:
    raw, name, far = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    paint_side = int(sys.argv[4]) if len(sys.argv) > 4 else 512
    light_side = int(sys.argv[5]) if len(sys.argv) > 5 else 128
    paints, lights = [], []
    for path in sorted(raw.glob("*_paint.raw")):
        shot = path.name[:2]
        distance = read(raw / f"{shot}_distance.raw")[..., 0]
        drawn = (distance > 0).astype(np.float32)
        step = distance.shape[0] // paint_side
        # One of the distances, not their mean: between a near and a far thing there is nothing.
        deep = np.where(distance > 0, distance, far)[step // 2 :: step, step // 2 :: step]
        # And only the colours found there, or a net would be painted on the wall behind it.
        same = np.abs(distance - deep.repeat(step, 0).repeat(step, 1)) < SAME
        paint, held = shrink(read(path), drawn * same, paint_side)
        colour = srgb(spread(paint, held))
        deep = deep / far
        layer = np.concatenate([colour, np.clip(deep, 0, 1)[..., None]], -1)
        paints.append((layer * 255 + 0.5).astype(np.uint8))
        for which in range(LIGHTS):
            light = read(raw / f"{shot}_light{which}.raw")
            step = distance.shape[0] // light.shape[0]
            seen = drawn[step // 2 :: step, step // 2 :: step]
            light, held = shrink(light, seen, light_side)
            lights.append(spread(light, held))
    Image.fromarray(np.concatenate(paints)).save(f"{name}_foto.png", optimize=True)
    write_hdr(Path(f"{name}_foto_luce.hdr"), np.concatenate(lights))
    print(f"{name}: {len(paints)} pictures, {len(lights)} layers of light")


if __name__ == "__main__":
    main()
