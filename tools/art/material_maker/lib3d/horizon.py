"""Horizon maps: how high the relief rises around every texel, in 8 directions, so that the shader
knows which points the sun reaches (the relief casts its own shadow) without marching to the light.

Same encoding as tools/relief/bake_ground_relief.py: direction k is k * 45 degrees from +u towards +v
(image right, then image down); the byte holds sqrt(tangent / 2)."""
import numpy as np
from PIL import Image

STEPS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
SIZE = 512
REACH = 72   # texels a stone can throw its shadow: 14 % of the tile


def horizons(height, tile_m, depth_m):
    """height 0..1, square and periodic -> two RGBA images, directions 0-3 and 4-7."""
    px = height.shape[0]
    metres = np.pad((height * depth_m).astype(np.float32), REACH, mode="wrap")
    centre = metres[REACH:-REACH, REACH:-REACH]
    out = np.zeros((px, px, 8), np.float32)
    near = [k for k in range(1, REACH + 1) if k < 20 or k % 2 == 0]
    for n, (a, b) in enumerate(STEPS):
        step = tile_m / px * float(np.hypot(a, b))
        for k in near:
            if k * max(abs(a), abs(b)) > REACH:
                break
            y, x = REACH + b * k, REACH + a * k
            np.maximum(out[..., n], (metres[y:y + px, x:x + px] - centre) / (step * k), out=out[..., n])
    data = np.round(np.sqrt(np.clip(out / 2.0, 0, 1)) * 255).astype(np.uint8)
    return Image.fromarray(data[..., :4], "RGBA"), Image.fromarray(data[..., 4:], "RGBA")


def write(base, tile_m, depth_m):
    """<base>_albedo_height.webp -> <base>_shade_low.webp and <base>_shade_high.webp"""
    picture = Image.open(base + "_albedo_height.webp").getchannel("A").resize((SIZE, SIZE), Image.BOX)
    height = np.asarray(picture, np.float32) / 255
    for img, name in zip(horizons(height, tile_m, depth_m), ("low", "high")):
        path = "%s_shade_%s.webp" % (base, name)
        img.save(path, quality=88, alpha_quality=90, method=4, exact=True)
        with open(path + ".import", "w", encoding="utf-8") as f:
            f.write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n'
                    '[params]\n\ncompress/mode=2\ncompress/high_quality=true\n'
                    'compress/normal_map=2\nmipmaps/generate=true\ndetect_3d/compress_to=0\n')


if __name__ == "__main__":  # rewrites the maps of the whole library, or of the materials named
    import json
    import os
    import sys
    from concurrent.futures import ProcessPoolExecutor
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../assets/art/environments/library3d")
    names = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json"))
    sizes = [json.load(open(os.path.join(folder, n + ".json"), encoding="utf-8")) for n in names]
    with ProcessPoolExecutor() as pool:
        list(pool.map(write, [os.path.join(folder, n) for n in names],
                      [s["tile_m"] for s in sizes], [s["depth_m"] for s in sizes]))
    print(len(names), "materials")
