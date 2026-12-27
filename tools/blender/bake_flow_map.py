"""Bakes the flow maps of the rivers, read by storybook_water.gdshader.

Run with Blender 5.3 (or the bpy module):
    blender -b -P tools/blender/bake_flow_map.py
    python tools/blender/bake_flow_map.py

The map lies along the ribbon of src/levels/dressing/brook.gd: x across the river, y downstream.
Red and green are the velocity across and downstream (0.5 = still, 0 and 1 = -2 and +2 times
the current), blue is how much foam rides there. The current is fast in the middle, slow at
the banks, pushed to the outside of the bends and parted by submerged boulders, which leave
foam on their upstream face and in their wake. A river with stones of its own lists them in a
file: the foam rides where the player sees a stone.
"""

import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "art" / "textures" / "water"
PIXELS_ACROSS = 64
PIXELS_PER_METRE = 4.0
MAX_ROWS = 4096
# name: (layout file, key path to the points, width in metres, boulders per 100 m)
RIVERS = {
    "cedar_run": ("cedar_deep/data/cedar_deep_layout.json", ["river"], 4.6, 0.0),
    "hill_brook": ("hollow_plains/data/hollow_plains_layout.json", ["brooks", 0], 0.95, 14.0),
}

# Stones laid in a river: [model, x, y, z, yaw, size] rows, half a metre or so of radius at 1.
STONES = {
    "cedar_run": [
        "cedar_deep/data/cedar_deep_%sboulders.json" % part for part in ("", "sawmill_", "stream_")
    ]
}
STONE_RADIUS = 0.75
STONE_TALL = 0.7  # Half height of those boulders at size 1.
BROOK_DEPTH = 0.22  # Brook.DEPTH: how far the water stands over the bed.
HEIGHTS = {"cedar_run": "cedar_deep/data/cedar_deep_height.r16"}
HEIGHT_LOW, HEIGHT_TOP = -4.0, 180.0


def laid_stones(name, line, width):
    """Across, downstream (m) and radius of the stones that break the surface of the water."""
    if name not in STONES:
        return []
    ground = np.fromfile(ROOT / "src" / "levels" / HEIGHTS[name], dtype="<u2")
    side = int(round(len(ground) ** 0.5))
    ground = ground.reshape(side, side) / 65535.0 * (HEIGHT_TOP - HEIGHT_LOW) + HEIGHT_LOW
    rows = []
    for part in STONES[name]:
        rows += json.loads((ROOT / "src" / "levels" / part).read_text(encoding="utf-8"))["boulders"]
    steps = np.diff(line, axis=0)
    reach = np.concatenate([[0.0], np.cumsum(np.linalg.norm(steps, axis=1))])
    found = []
    for _, x, y, z, _, size in rows:
        away = np.array([x, z]) - line
        i = min(int(np.argmin((away**2).sum(axis=1))), len(steps) - 1)
        bed = ground[int(round(line[i][1])) + side // 2, int(round(line[i][0])) + side // 2]
        if y + STONE_TALL * size < bed + BROOK_DEPTH + 0.04:
            continue  # Under the surface: foam around nothing would make no sense.
        way = steps[i] / max(np.linalg.norm(steps[i]), 1e-6)
        # Brook's `across` is the course turned by Godot's Vector2.orthogonal: (y, -x).
        cu = float(away[i][0] * way[1] - away[i][1] * way[0])
        if abs(cu) < width * 0.47:
            found.append((cu, float(reach[i]), size * STONE_RADIUS))
    return found


def course(points):
    """The same Catmull-Rom line as Brook.setup, as a dense polyline."""
    pts = np.array(points, dtype=float)
    line = []
    for i in range(len(pts) - 1):
        before, a, b, after = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        c1 = a + (b - before) / 6.0
        c2 = b - (after - a) / 6.0
        t = np.linspace(0.0, 1.0, 64, endpoint=False)[:, None]
        s = 1.0 - t
        line.append(s**3 * a + 3 * s**2 * t * c1 + 3 * s * t**2 * c2 + t**3 * b)
    line.append(pts[-1:])
    return np.concatenate(line)


def bends(line, along):
    """Signed curvature (1/m) of the course at each distance of `along`."""
    steps = np.linalg.norm(np.diff(line, axis=0), axis=1)
    reach = np.concatenate([[0.0], np.cumsum(steps)])
    heading = np.unwrap(np.arctan2(np.diff(line[:, 1]), np.diff(line[:, 0])))
    turned = np.interp(along + 3.0, reach[:-1], heading) - np.interp(
        along - 3.0, reach[:-1], heading
    )
    return turned / 6.0


def bake(name, points, width, boulder_rate):
    line = course(points)
    length = float(np.linalg.norm(np.diff(line, axis=0), axis=1).sum())
    rows = min(int(length * PIXELS_PER_METRE), MAX_ROWS)
    v = (np.arange(rows) + 0.5) / rows * length
    u = ((np.arange(PIXELS_ACROSS) + 0.5) / PIXELS_ACROSS - 0.5) * width
    uu, vv = np.meshgrid(u, v)
    bank = np.abs(uu) / (width * 0.5)
    # Positive curvature turns towards +u (Brook's `across`), so the outside is -u.
    bend = np.clip(bends(line, v) * width * 2.5, -0.6, 0.6)[:, None]
    speed = (1.0 - 0.65 * bank**2) * (1.0 - bend * uu / (width * 0.5))
    across = np.zeros_like(uu)
    down = speed.copy()
    foam = np.clip((bank - 0.72) / 0.28, 0.0, 1.0) * 0.65 + np.clip(-bend * uu / width, 0.0, 0.4)

    dice = random.Random(name)
    stones = laid_stones(name, line, width)
    for _ in range(int(length * boulder_rate / 100.0)):
        cu = dice.uniform(-0.38, 0.38) * width
        cv = dice.uniform(0.0, length)
        stones.append((cu, cv, dice.uniform(0.07, 0.15) * width))
    for cu, cv, r in stones:
        near = slice(*np.searchsorted(v, [cv - r * 8.0, cv + r * 22.0]))
        du = uu[near] - cu
        dv = vv[near] - cv
        d2 = np.maximum(du**2 + dv**2, r**2)
        # Potential flow round a cylinder.
        down[near] -= speed[near] * r**2 * (dv**2 - du**2) / d2**2
        across[near] -= speed[near] * r**2 * 2.0 * du * dv / d2**2
        inside = du**2 + dv**2 < r**2
        down[near][inside] *= 0.15
        bow = np.exp(-(((np.sqrt(du**2 + dv**2) - r * 1.15) / (r * 0.35)) ** 2)) * (dv < r * 0.5)
        wake = np.exp(-np.maximum(dv, 0.0) / (r * 5.0)) * (dv > 0.0)
        wake = wake * np.exp(-((du / (r * (0.8 + np.maximum(dv, 0.0) / (r * 9.0)))) ** 2))
        foam[near] = np.maximum(foam[near], np.maximum(bow, wake))

    rgba = np.ones((rows, PIXELS_ACROSS, 4), dtype=np.float32)
    rgba[..., 0] = np.clip(across / 4.0 + 0.5, 0.0, 1.0)
    rgba[..., 1] = np.clip(down / 4.0 + 0.5, 0.0, 1.0)
    rgba[..., 2] = np.clip(foam, 0.0, 1.0)

    image = bpy.data.images.new(name, PIXELS_ACROSS, rows, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    # Blender counts rows from the bottom: the spring is the first row of the file.
    image.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).ravel())
    OUT.mkdir(parents=True, exist_ok=True)
    image.filepath_raw = str(OUT / f"flow_{name}.png")
    image.file_format = "PNG"
    image.save()
    print(f"{name}: {length:.0f} m, {PIXELS_ACROSS}x{rows}")


def main():
    wanted = [a for a in sys.argv[1:] if a in RIVERS] or list(RIVERS)
    for name in wanted:
        layout, keys, width, rate = RIVERS[name]
        data = json.loads((ROOT / "src" / "levels" / layout).read_text(encoding="utf-8"))
        for key in keys:
            data = data[key]
        bake(name, data["pts"], width, rate)


main()
