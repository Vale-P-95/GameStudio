"""Grey detail of the snow of the Floe near the camera: fine grain, soft wind ripples and single crystals.
The other lands share a detail of cobbles, which on snow reads as fish scales.

Usage: python3 tools/art/ground_plates/floe_snow_detail.py <out.png>
1024 x 1024, repeats without a seam. TerrainQuality multiplies the ground by twice its linear value, so the
linear mean is one half and the ground keeps its brightness. Needs numpy and Pillow.
"""

import sys

import numpy as np
from PIL import Image

SIZE = 1024


def noise(rng, low, high, stretch=1.0):
    """Tileable noise with waves between `low` and `high` per tile, longer along x by `stretch`."""
    fy, fx = np.meshgrid(np.fft.fftfreq(SIZE, 1 / SIZE), np.fft.fftfreq(SIZE, 1 / SIZE), indexing="ij")
    reach = np.hypot(fx * stretch, fy)
    band = np.exp(-((np.log(np.maximum(reach, 0.1)) - np.log(np.sqrt(low * high))) / np.log(high / low)) ** 2 * 3)
    out = np.fft.ifft2(np.fft.fft2(rng.normal(size=(SIZE, SIZE))) * band).real
    return (out - out.mean()) / out.std()


def main():
    rng = np.random.default_rng(12)
    ripples = noise(rng, 5, 18, 3.5)
    light = np.roll(ripples, 3, 0) - np.roll(ripples, -3, 0)
    fine = noise(rng, 22, 80, 2.6)
    lip = np.roll(fine, 1, 0) - np.roll(fine, -1, 0)
    grain = noise(rng, 90, 420)
    linear = 1 + 0.10 * light / light.std() + 0.07 * lip / lip.std() + 0.09 * grain
    linear += 0.35 * (noise(rng, 150, 400) > 3.1)  # single crystals that catch the sun
    linear = np.clip(linear, 0.45, 1.9)
    linear *= 0.5 / linear.mean()
    grey = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    Image.fromarray((np.clip(grey, 0, 1) * 255).round().astype(np.uint8), "L").save(sys.argv[1], optimize=True)


if __name__ == "__main__":
    main()
