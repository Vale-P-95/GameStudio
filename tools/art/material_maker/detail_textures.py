"""Grey detail textures (mid grey = unchanged) for the terrain detail overlay.

Each is the fine detail of its layer's painting: the luminance of one seamless painting tile
(2048 px of the Material Maker export, which is 2x2 paintings) minus its low frequencies
(periodic Gaussian, so it stays seamless), normalised around 0.5. The shader multiplies the
albedo by mix(1, 2 * detail, strength) near the camera, so the painting gets sharper strokes
up close without 8K textures (see quality_options.gd and the README).

Usage: python tools/art/material_maker/detail_textures.py <mm_export_dir> <out_dir> [names]
"""
import os
import sys

import numpy as np
from PIL import Image

SIGMA = 10.0  # px: keeps strokes smaller than about 60 px (3 cm at 2.5 m per tile)
CONTRAST = 4.0  # standard deviations mapped to the full 0..1 range


def detail(albedo_path):
    lum = np.asarray(Image.open(albedo_path).convert("L"))
    tile = lum[: lum.shape[0] // 2, : lum.shape[1] // 2].astype(np.float32)
    size = tile.shape[0]
    f = np.fft.fftfreq(size)
    gauss = np.exp(-2.0 * (np.pi * SIGMA) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    high = tile - np.real(np.fft.ifft2(np.fft.fft2(tile) * gauss))
    out = np.clip(0.5 + high / (np.std(high) * CONTRAST), 0.0, 1.0)
    return Image.fromarray((out * 255).astype(np.uint8))


def main(argv):
    src, out = argv[1], argv[2]
    names = argv[3:] or ["marsh", "hill", "mud", "humus", "needles", "cedar"]
    os.makedirs(out, exist_ok=True)
    for name in names:
        path = os.path.join(src, "terrain_%s_painted_albedo.png" % name)
        detail(path).save(os.path.join(out, "terrain_%s_detail.png" % name))
        print(name)


if __name__ == "__main__":
    main(sys.argv)
