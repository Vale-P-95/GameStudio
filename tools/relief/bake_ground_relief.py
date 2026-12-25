"""Bakes what GroundRelief (src/rendering/ground_relief.gd) needs from the ground textures of a land.

For every texture, in the order of the Terrain3D assets: the horizon of the height in 8 directions
(which way the relief shades itself) and a small copy of the height for the CPU. Writes, in <out>:
  <land>_relief_low.png, _high.png   columns of 512 px slices, imported as Texture2DArray in BC7
  <land>_relief_probe.png            column of 256 px heights, imported as Image
  <land>_relief.tres                 the GroundReliefLayers resource

Usage: python3 tools/relief/bake_ground_relief.py <land>.json <out folder>
<land>.json: {"land": "hollow_plains", "layers": [{"albedo_height": "path.webp", "normal_rough":
"path.webp", "tile_m": 2.2, "depth_m": 0.04, "rest": 60, "swell": 0.0, "joints": 1}, ...]}
  depth_m 0 keeps a texture flat; rest = percentile of the height that sits on the smooth ground.
A height stored the wrong way up (joints white) stops the bake: the normal map tells.
Needs numpy, scipy, numba, Pillow."""
import json
import os
import sys

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter

WORK, SLICE, PROBE = 1024, 512, 256
STEPS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))


def clean(q, slack=1.0, rounds=24):
    """Removes the 8 bit stairs of `q` (0..255): the smoothest surface within `slack` levels."""
    q = q.astype(np.float32)
    h = q.copy()
    for _ in range(rounds):
        h = np.clip(gaussian_filter(h, 1.2, mode="wrap"), q - slack, q + slack)
    return h / 255.0


@njit(parallel=True, cache=True)
def _sweep(h, a, b, step):
    """Horizon along the periodic lines of step (a, b): an upper convex hull, one pass per texel."""
    n = h.shape[0]
    out = np.zeros_like(h)
    for start in prange(n):
        line = np.int64(start)
        xs = np.empty(2 * n, np.int64)
        hs = np.empty(2 * n, np.float32)
        top = 0
        for i in range(2 * n - 1, -1, -1):
            x = (a * i) % n if a != 0 else line
            y = (b * i + (line if a != 0 else 0)) % n
            v = h[y, x]
            while top >= 2 and (hs[top - 2] - v) * (xs[top - 1] - i) >= (hs[top - 1] - v) * (xs[top - 2] - i):
                top -= 1
            if i < n and top > 0:
                out[y, x] = max(0.0, (hs[top - 1] - v) / (step * (xs[top - 1] - i)))
            xs[top] = i
            hs[top] = v
            top += 1
    return out


def horizons(metres, tile_m):
    """Tangents (8, n, n) of the horizon of a square periodic height in metres."""
    n = metres.shape[0]
    metres = np.ascontiguousarray(metres.astype(np.float32))
    return np.stack([_sweep(metres, a, b, tile_m / n * float(np.hypot(a, b))) for a, b in STEPS])


def encode(tangents, size):
    """sqrt(t / 2) as bytes (n, n, 8), averaged down to `size`."""
    u = np.sqrt(np.clip(tangents / 2.0, 0.0, 1.0))
    k = u.shape[1] // size
    u = u.reshape(8, size, k, size, k).mean((2, 4))
    return np.round(np.moveaxis(u, 0, -1) * 255).astype(np.uint8)


def agreement(h, normal):
    """> 0 when the height rises where the normal map (+Y) says so; < 0 when it holds a depth."""
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
    gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    n = normal[..., :2].astype(np.float32) - 127.5
    return float(np.corrcoef(np.r_[-gx.ravel(), gy.ravel()], np.r_[n[..., 0].ravel(), n[..., 1].ravel()])[0, 1])


def bake(layer):
    """(low, high, probe, rest) of one texture."""
    picture = Image.open(layer["albedo_height"]).convert("RGBA").getchannel("A")
    raw = np.asarray(picture.resize((WORK, WORK), Image.BOX))
    if "normal_rough" in layer and layer["depth_m"] > 0:
        normal = np.asarray(Image.open(layer["normal_rough"]).convert("RGB").resize((WORK, WORK), Image.BOX))
        agree = agreement(raw.astype(np.float32), normal)
        if agree < -0.2:
            sys.exit(f"{layer['albedo_height']}: height upside down (agreement {agree:+.2f})")
    height = clean(raw)
    angles = encode(horizons(height * layer["depth_m"], layer["tile_m"]), SLICE)
    probe = np.asarray(picture.resize((PROBE, PROBE), Image.BOX))
    return angles[..., :4], angles[..., 4:], probe, float(np.percentile(height, layer.get("rest", 50)))


ARRAY_IMPORT = """[remap]

importer="2d_array_texture"
type="CompressedTexture2DArray"

[params]

compress/mode=2
compress/high_quality=true
compress/channel_pack=0
mipmaps/generate=true
slices/horizontal=1
slices/vertical={count}
"""
IMAGE_IMPORT = """[remap]

importer="image"
type="Image"
"""


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    layers = spec["layers"]
    baked = [bake(layer) for layer in layers]
    base = f"{out}/{spec['land']}_relief"
    for k, name in enumerate(("low", "high", "probe")):
        path = f"{base}_{name}.png"
        Image.fromarray(np.concatenate([b[k] for b in baked]), "L" if k == 2 else "RGBA").save(path)
        if not os.path.exists(path + ".import"):
            open(path + ".import", "w").write(IMAGE_IMPORT if k == 2 else ARRAY_IMPORT.format(count=len(layers)))
    inside = "res://" + os.path.relpath(base, spec.get("project", ".")).replace(os.sep, "/")
    row = lambda values: "PackedFloat32Array(" + ", ".join(f"{v:.4g}" for v in values) + ")"
    open(base + ".tres", "w").write(f"""[gd_resource type="Resource" script_class="GroundReliefLayers" load_steps=5 format=3]

[ext_resource type="Script" path="res://src/rendering/ground_relief_layers.gd" id="1"]
[ext_resource type="CompressedTexture2DArray" path="{inside}_low.png" id="2"]
[ext_resource type="CompressedTexture2DArray" path="{inside}_high.png" id="3"]
[ext_resource type="Image" path="{inside}_probe.png" id="4"]

[resource]
script = ExtResource("1")
depth = {row(x["depth_m"] for x in layers)}
level = {row(b[3] for b in baked)}
swell = {row(x.get("swell", 1.0) for x in layers)}
joints = {row(x.get("joints", 0) for x in layers)}
low = ExtResource("2")
high = ExtResource("3")
probes = ExtResource("4")
""")
    memory = len(layers) * 2 * SLICE * SLICE * 4 / 3 / 1048576
    print(f"{spec['land']}: {len(layers)} textures, {memory:.1f} MB of video memory")


if __name__ == "__main__":
    main()
