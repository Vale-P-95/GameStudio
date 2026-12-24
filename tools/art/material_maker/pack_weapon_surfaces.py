"""Packs the Material Maker exports of weapon_materials.py for weapon_part.gdshader.

Usage: python tools/art/material_maker/pack_weapon_surfaces.py <export_dir> <surfaces_dir>

weapon_<name>_{albedo,orm,heightmap,normal}.png becomes srf_<name>_detail.webp (R tone, G
roughness, B height, white = raised) and srf_<name>_normal.webp (OpenGL)."""
import glob
import os
import sys

from PIL import Image, ImageOps


def main(src, dst):
    for path in sorted(glob.glob(os.path.join(src, "weapon_*_albedo.png"))):
        base = path[: -len("albedo.png")]
        name = os.path.basename(base)[len("weapon_"):-1]
        tone = Image.open(path).convert("RGB").getchannel("R")
        rough = Image.open(base + "orm.png").convert("RGB").getchannel("G")
        # Material Maker writes depth, so white is the bottom.
        high = ImageOps.invert(Image.open(base + "heightmap.png").convert("L"))
        out = os.path.join(dst, "srf_%s_" % name)
        Image.merge("RGB", (tone, rough, high)).save(out + "detail.webp", quality=93, method=4)
        normal = Image.open(base + "normal.png").convert("RGB")
        normal.save(out + "normal.webp", quality=95, method=4)
        print("PACKED", name, tone.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
