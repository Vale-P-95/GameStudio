"""Calm stone on the house atlas (dry walls, field rocks, boundary stones).

The painted normal of the sixteen stone squares was steep noise unrelated to the colour: faces
turned away from the light and the rocks read as leopard or zebra skin. This rebuilds the relief
of those squares only (hewn planes, lumps, fine grain, a few fissures) and lays the same height
lightly on the colour. Layout, sizes and every other zone stay as they are.

Usage: python tools/art/material_maker/house_stone_relief.py <dir with hp_house_kit_albedo.png
and hp_house_kit_normal.png>. Rewrites both in place, so run it once.
"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from village_surfaces import band, carve, facets, smooth, veins

SIDE = 512


def main(folder):
    albedo = np.asarray(Image.open(f"{folder}/hp_house_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(f"{folder}/hp_house_kit_normal.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * SIDE, (k % 8) * SIDE
        rng = np.random.default_rng(300 + k)
        hewn = facets(rng, SIDE, SIDE, (8, 6, 13, 10)[k % 4], 0.075)
        broad = band(rng, SIDE, SIDE, 150, 110)
        medium = band(rng, SIDE, SIDE, 40, 34)
        grain = band(rng, SIDE, SIDE, 3, 3)
        fissure = veins(rng, SIDE, SIDE, 230, 0.12) * smooth(0.3, 0.75, band(rng, SIDE, SIDE, 260, 200))
        height = hewn + broad * 3.0 + medium * 1.3 + grain * 0.3 - fissure * 3.0
        ledge = np.clip((hewn - ndi.gaussian_filter(hewn, 7)) / 1.6, -1, 1)
        speck = smooth(0.55, 0.9, band(rng, SIDE, SIDE, 5, 5))
        light = (1 + ledge * 0.07 + medium * 0.035 + grain * 0.045
                 - speck * 0.11 - fissure * 0.24)
        part = albedo[y0 : y0 + SIDE, x0 : x0 + SIDE].astype(np.float32) * light[..., None]
        albedo[y0 : y0 + SIDE, x0 : x0 + SIDE] = np.clip(part + 0.5, 0, 255).astype(np.uint8)
        carve(normal, y0, x0, height.astype(np.float32), factor, 0.0)
    Image.fromarray(albedo).save(f"{folder}/hp_house_kit_albedo.png")
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{folder}/hp_house_kit_normal.png")


if __name__ == "__main__":
    main(sys.argv[1])
