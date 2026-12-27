"""Reads the relief library (<name>_albedo_height.webp, <name>_normal_rough.webp, <name>.json) and
writes the lighter copies the prototypes load at run time into ../materiali (not in git):
  <name>_col.png     colour, 2048
  <name>_h.png       height, 8 bit grey, 1024 (area average, so the mean height is kept)
  <name>_nr.png      normal +Y, roughness in alpha, 2048
  <name>.json        tile_m, depth_m
Usage: python3 prepara_materiali.py <library folder> [name...]"""
import json
import os
import shutil
import sys

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "materiali")


def main(src, names):
    os.makedirs(OUT, exist_ok=True)
    names = names or [f[:-5] for f in sorted(os.listdir(src)) if f.endswith(".json")]
    for name in names:
        rgba = Image.open(f"{src}/{name}_albedo_height.webp").convert("RGBA")
        r, g, b, height = rgba.split()
        Image.merge("RGB", (r, g, b)).resize((2048, 2048), Image.BOX).save(f"{OUT}/{name}_col.png", compress_level=1)
        height.resize((1024, 1024), Image.BOX).save(f"{OUT}/{name}_h.png")
        normal = Image.open(f"{src}/{name}_normal_rough.webp").convert("RGBA")
        normal.resize((2048, 2048), Image.BOX).save(f"{OUT}/{name}_nr.png", compress_level=1)
        shutil.copy(f"{src}/{name}.json", f"{OUT}/{name}.json")
        print(name, json.load(open(f"{OUT}/{name}.json"))["depth_m"], height.getextrema())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
