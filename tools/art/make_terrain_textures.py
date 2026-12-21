"""Paints the tileable ground textures of the lands: flat colour with brush-stroke variation,
paper grain and a few darker/lighter blobs (design/art/stillmere-bibbia-visiva.md, sez. 4).
Noise is filtered in the Fourier domain, so every texture tiles. Needs numpy and Pillow.

Usage: python tools/art/make_terrain_textures.py <out_dir>
Writes terrain_<name>_albedo.png (RGBA, alpha = height 255) and terrain_<name>_normal.png (flat).
"""
import sys

import numpy as np
from PIL import Image

SIZE = 512
LAYERS = {
    "marsh": ("#7E8F5A", 0.10, "stroke"),
    "hill": ("#8A7B62", 0.09, "blob"),
    "mud": ("#5A4A38", 0.07, "blob"),
    "humus": ("#4A4034", 0.09, "blob"),
    "needles": ("#2F4A3A", 0.10, "stroke"),
    "cedar": ("#7A5A46", 0.08, "stroke"),
}


def noise(rng, sigma_x, sigma_y):
    """Periodic noise in [-1, 1], blurred by gaussians of the given widths (pixels)."""
    spectrum = np.fft.fft2(rng.standard_normal((SIZE, SIZE)))
    fx = np.fft.fftfreq(SIZE)[None, :]
    fy = np.fft.fftfreq(SIZE)[:, None]
    gauss = np.exp(-2 * (np.pi ** 2) * ((fx * sigma_x) ** 2 + (fy * sigma_y) ** 2))
    field = np.real(np.fft.ifft2(spectrum * gauss))
    return field / (np.abs(field).max() + 1e-9)


def paint(name, color, amount, kind):
    rng = np.random.default_rng(sum(map(ord, name)))
    base = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255.0
    if kind == "stroke":
        variation = 0.7 * noise(rng, 14, 2.0) + 0.3 * noise(rng, 4, 4)
    else:
        variation = 0.6 * noise(rng, 10, 10) + 0.4 * noise(rng, 3, 3)
    grain = 0.25 * noise(rng, 0.8, 0.8)
    shade = (variation * amount + grain * amount * 0.5)[..., None]
    warm = np.array([1.0, 0.98, 0.9], dtype=np.float32)
    cool = np.array([0.9, 0.95, 1.0], dtype=np.float32)
    tint = np.where(shade > 0, warm, cool)
    rgb = np.clip(base[None, None, :] * (1.0 + shade) * (0.85 * tint + 0.15), 0, 1)
    out = np.dstack([rgb, np.ones((SIZE, SIZE, 1), dtype=np.float32)])
    return (out * 255).astype(np.uint8)


def main(out):
    for name, (color, amount, kind) in LAYERS.items():
        Image.fromarray(paint(name, color, amount, kind), "RGBA").save(f"{out}/terrain_{name}_albedo.png")
        Image.fromarray(np.full((SIZE, SIZE, 4), (128, 128, 255, 255), dtype=np.uint8), "RGBA").save(
            f"{out}/terrain_{name}_normal.png")
        print(name)


if __name__ == "__main__":
    main(sys.argv[-1])
