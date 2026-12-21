"""Packs Material Maker exports into the two textures Terrain3D reads for each ground layer.

Terrain3D wants, per layer and at the same size for every layer of a land:
  terrain_<name>_albedo.png  RGB albedo, A height  (height blending between layers)
  terrain_<name>_normal.png  RGB normal (OpenGL, as Godot), A roughness
Material Maker's "Godot 4 Standard" export gives <name>_albedo, _normal, _heightmap and
_orm (occlusion, roughness, metallic); without a roughness input the roughness is flat.

Painted sources (painted_terrain.py, exported as terrain_<name>_painted_*) keep their big painted
drifts, which repeat every tile and read as a pattern from afar: --flatten F removes that share F
of the lowest frequencies (periodic Gaussian in the frequency domain, so the tile stays seamless).
The large-scale variation is left to the terrain (macro variation, mixing of layers).

Usage: python tools/art/material_maker/pack_terrain.py <mm_export_dir> <out_dir> [roughness] [--flatten F]
"""
import glob
import os
import sys

import numpy as np
from PIL import Image


def flatten_low_frequencies(rgb, amount, period_fraction=0.15):
    """Subtracts `amount` of the detail larger than `period_fraction` of the tile, keeping the mean."""
    size = rgb.shape[0]
    sigma = size * period_fraction / (2.0 * np.pi)  # removes periods longer than period_fraction
    f = np.fft.fftfreq(size)
    gauss = np.exp(-2.0 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    out = rgb.astype(np.float32)
    for c in range(3):
        low = np.real(np.fft.ifft2(np.fft.fft2(out[..., c]) * gauss))
        out[..., c] -= amount * (low - low.mean())
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def pack(prefix, out_dir, default_roughness, flatten=0.0):
    name = os.path.basename(prefix).replace("_painted", "")  # terrain_<layer>
    albedo = np.asarray(Image.open(prefix + "_albedo.png").convert("RGB"))
    if flatten > 0.0:
        albedo = flatten_low_frequencies(albedo, flatten)
    height = np.asarray(Image.open(prefix + "_heightmap.png").convert("L"))
    normal = np.asarray(Image.open(prefix + "_normal.png").convert("RGB"))
    if os.path.exists(prefix + "_orm.png"):
        rough = np.asarray(Image.open(prefix + "_orm.png").convert("RGB"))[..., 1]
    else:
        rough = np.full(height.shape, round(default_roughness * 255), dtype=np.uint8)
    Image.fromarray(np.dstack([albedo, height]), "RGBA").save(os.path.join(out_dir, name + "_albedo.png"))
    # Every layer must compress to the same format (Terrain3D builds one texture array):
    # an alpha of all 255 would make Godot pick DXT1 instead of DXT5 for that one layer.
    rough = np.minimum(rough, 250).astype(np.uint8)
    Image.fromarray(np.dstack([normal, rough]), "RGBA").save(os.path.join(out_dir, name + "_normal.png"))
    print(name, albedo.shape[1], "px")


def main(argv):
    flatten = 0.0
    if "--flatten" in argv:
        i = argv.index("--flatten")
        flatten = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    src, out = argv[1], argv[2]
    default_roughness = float(argv[3]) if len(argv) > 3 else 1.0
    os.makedirs(out, exist_ok=True)
    for albedo in sorted(glob.glob(os.path.join(src, "terrain_*_albedo.png"))):
        pack(albedo[: -len("_albedo.png")], out, default_roughness, flatten)


if __name__ == "__main__":
    main(sys.argv)
