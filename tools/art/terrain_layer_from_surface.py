"""Uno strato di terreno per Terrain3D da un materiale di superficie già dipinto.

Terrain3D vuole l'altezza nell'alfa del colore e la ruvidità nell'alfa della normale: qui
l'altezza viene dalla luminosità (le fughe scure stanno in basso), a parità di misura.
Uso: python3 tools/art/terrain_layer_from_surface.py hp_paving 0.82
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

SURFACES = "assets/art/environments/materials/surfaces/surface_%s_%s.png"
TERRAIN = "assets/art/environments/terrain/terrain_%s_%s.png"


def main(name, roughness):
    albedo = Image.open(SURFACES % (name, "albedo")).convert("RGB")
    grey = np.asarray(albedo.convert("L").filter(ImageFilter.GaussianBlur(4)), np.float32)
    low, high = np.percentile(grey, (3, 90))
    height = np.clip((grey - low) / (high - low), 0, 1) * 255
    albedo.putalpha(Image.fromarray(height.astype(np.uint8)))
    albedo.save(TERRAIN % (name, "albedo"))
    normal = Image.open(SURFACES % (name, "normal")).convert("RGB")
    normal.putalpha(round(roughness * 255))
    normal.save(TERRAIN % (name, "normal"))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))
