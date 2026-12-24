"""Uno strato di terreno per Terrain3D da un dipinto di Muse, senza Material Maker: taglia il dipinto perche' si ripeta,
corregge la tinta, lo ripete 2 x 2 (4096 px) e ne ricava altezza (luminosita') e normale. Usato per la neve del Floe.

Uso: python3 tools/art/ground_from_painting.py [snow seaice trodsnow frostcliff]
Legge materials/painted/terrain_<nome>_muse.png, scrive terrain/terrain_<nome>_{albedo,normal}.png.
"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "material_maker"))
from grade import LUMA, load, saturation, seam, toward  # noqa: E402
from pack_terrain import flatten_low_frequencies  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2] / "assets/art/environments"
SIZE = 2048
# nome: (tinta media, saturazione, contrasto, forza della normale, ruvidita')
RECIPES = {
    "snow": ("#CBDCE9", 0.50, 1.0, 5.0, 0.86),
    "seaice": ("#86BBD3", 0.62, 0.85, 3.0, 0.42),
    "frostcliff": ("#7A7480", 0.80, 1.05, 5.0, 0.88),
    "trodsnow": ("#B4C8D9", 0.55, 1.0, 6.0, 0.90),
}


def finish(name):
    colour, vivid, contrast, bump, rough = RECIPES[name]
    rgb = seam(load(ROOT / f"materials/painted/terrain_{name}_muse.png"))
    rgb = np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS), np.float32)
    rgb = flatten_low_frequencies(rgb, 0.7).astype(np.float32)
    rgb = saturation(rgb, vivid)
    rgb = rgb.mean((0, 1)) + (rgb - rgb.mean((0, 1))) * contrast
    rgb = np.clip(toward(rgb, [int(colour[i:i + 2], 16) for i in (1, 3, 5)]), 0, 255)
    light = nd.gaussian_filter(rgb @ LUMA, 2.0, mode="wrap")
    low, high = np.percentile(light, (2, 98))
    height = np.clip((light - low) / (high - low), 0, 1)
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * bump
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * bump
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    for kind, body, alpha in (("albedo", rgb, height * 255), ("normal", normal * 127.5 + 127.5, np.full_like(height, rough * 255))):
        tile = np.dstack([body, alpha]).round().astype(np.uint8)
        Image.fromarray(np.tile(tile, (2, 2, 1)), "RGBA").save(ROOT / f"terrain/terrain_{name}_{kind}.png")
    print("ok:", name)


if __name__ == "__main__":
    for wanted in sys.argv[1:] or RECIPES:
        finish(wanted)
