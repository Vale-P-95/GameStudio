#!/usr/bin/env python3
"""Works out where the sun of The Narrows never reaches, hour by hour (SunShadeMap).

    godot --headless --path . res://tools/pipelines/sun_shade/walls.tscn -- <folder>
    python3 tools/pipelines/sun_shade/bake.py <folder>

It needs numpy and embreex (pip install numpy embreex). To be run again when the cliff, a house or
the path of the sun change: tests/integration/levels/test_sun_shade.gd says when.
"""

import base64
import json
import math
import multiprocessing
import sys
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
LIGHTS = ROOT / "src/levels/narrows_porto/data/porto_luci.json"
OUT = ROOT / "src/levels/narrows_porto/data/sun_shade.tres"
# As in day_night_cycle.gd.
SUNRISE, SUNSET = 6.0, 19.0
LOWEST = math.sin(math.radians(1.0))
STRETCH = 0.125  # hours
LOOKS = 3  # ways of the sun looked at in a stretch, the two ends included
CORNER, END, SIDE = (-62.0, -74.0), (96.0, 28.0), 2.0
GROUND, TOP, STEP = -4.0, 44.0, 0.5
FINE = 0.5  # m between the points looked at in a square
GRID = 0.25  # m between the rays
# The shade is taken in by this much (m): soft edges, wind in the leaves, gaps between rays.
MARGIN = 0.5
# Who leans on a wall is behind it from here on (m).
BEHIND = 0.05


def sun_ways(path: dict, hours: np.ndarray) -> np.ndarray:
    """DayNightCycle.sun_over()."""
    place, season = math.radians(path["latitude"]), math.radians(path["tilt"])
    half_day = math.acos(max(-1.0, min(1.0, -math.tan(place) * math.tan(season))))
    turn = (np.clip((hours - SUNRISE) / (SUNSET - SUNRISE), 0, 1) * 2 - 1) * half_day
    up = math.sin(place) * math.sin(season) + math.cos(place) * math.cos(season) * np.cos(turn)
    south = math.sin(place) * math.cos(season) * np.cos(turn) - math.cos(place) * math.sin(season)
    ways = np.stack([-math.cos(season) * np.sin(turn), np.maximum(up, LOWEST), south], axis=-1)
    return ways / np.linalg.norm(ways, axis=-1, keepdims=True)


def moon_way(moon: dict) -> np.ndarray:
    """DayNightCycle.moon_direction()."""
    azimuth, height = math.radians(moon["azimuth"]), math.radians(moon["elevation"])
    flat = np.array([math.sin(azimuth), 0.0, -math.cos(azimuth)])
    return flat * math.cos(height) + np.array([0.0, math.sin(height), 0.0])


def shrink(depth: np.ndarray, by: int) -> np.ndarray:
    """The least of each point and its neighbours within `by`."""
    for axis in (0, 1):
        least = depth
        for shift in range(1, by + 1):
            for way in (-shift, shift):
                moved = np.roll(depth, way, axis)
                edge = [slice(None)] * 2
                edge[axis] = slice(0, shift) if way > 0 else slice(-shift, None)
                moved[tuple(edge)] = -np.inf
                least = np.minimum(least, moved)
        depth = least
    return depth


def scene_towards(way: np.ndarray):
    """The triangles that the sun at `way` draws in its shadow: not those seen from behind."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene

    scene = EmbreeScene()
    TriangleMesh(scene, FACES[BOTH_SIDES | (FRONTS @ way > 0)])
    return scene


def shade(way: np.ndarray) -> np.ndarray:
    """Which points, [x, z, height], have a wall between them and the light at `way`."""
    scene = scene_towards(way)
    across = np.cross([0.0, 1.0, 0.0], way)
    across /= np.linalg.norm(across)
    over = np.cross(way, across)
    u, v = WALLS @ across, WALLS @ over
    far = (WALLS @ way).max() + 1.0
    u0, v0 = u.min() - 1.0, v.min() - 1.0
    wide, tall = int((u.max() + 1.0 - u0) / GRID) + 1, int((v.max() + 1.0 - v0) / GRID) + 1
    us, vs = np.meshgrid(u0 + np.arange(wide) * GRID, v0 + np.arange(tall) * GRID, indexing="ij")
    start = us.reshape(-1, 1) * across + vs.reshape(-1, 1) * over + far * way
    away = np.broadcast_to(-way, start.shape).astype(np.float32)
    met = scene.run(start.astype(np.float32), away, query="DISTANCE").reshape(wide, tall)
    # Nearest to the light: how far along `way` the first wall stands.
    wall = np.where(met < 1e6, far - met, -np.inf)
    wall = shrink(wall, math.ceil(MARGIN / GRID))
    x = CORNER[0] + np.arange(round((END[0] - CORNER[0]) / FINE) + 1) * FINE
    z = CORNER[1] + np.arange(round((END[1] - CORNER[1]) / FINE) + 1) * FINE
    y = GROUND + np.arange(round((TOP - GROUND) / STEP) + 1) * STEP
    column = np.rint((x[:, None] * across[0] + z[None] * across[2] - u0) / GRID).astype(int)
    row = x[:, None, None] * over[0] + z[None, :, None] * over[2] + y * over[1]
    row = np.rint((row - v0) / GRID).astype(int)
    here = x[:, None, None] * way[0] + z[None, :, None] * way[2] + y * way[1]
    column = np.broadcast_to(column[:, :, None], row.shape)
    inside = (column >= 0) & (column < wide) & (row >= 0) & (row < tall)
    found = wall[np.clip(column, 0, wide - 1), np.clip(row, 0, tall - 1)]
    return inside & (found > here + BEHIND)


def squares(points: np.ndarray) -> np.ndarray:
    """Which steps of each square are in the shade, [row, column, step]."""
    each = round(SIDE / FINE)
    columns, rows = (points.shape[0] - 1) // each, (points.shape[1] - 1) // each
    whole = np.ones((rows, columns, points.shape[2] - 1), bool)
    for i in range(each + 1):
        for j in range(each + 1):
            part = points[i : i + columns * each : each, j : j + rows * each : each]
            part = part[:, :, :-1] & part[:, :, 1:]
            whole &= part.transpose(1, 0, 2)
    return whole


def stretch(ways: np.ndarray) -> np.ndarray:
    points = shade(ways[0])
    for way in ways[1:]:
        points &= shade(way)
    return np.packbits(squares(points), axis=-1, bitorder="little")


def prepare(folder: str) -> None:
    global FACES, FRONTS, BOTH_SIDES, WALLS
    FACES = np.fromfile(Path(folder) / "walls.bin", np.float32).reshape(-1, 3, 3)
    BOTH_SIDES = np.fromfile(Path(folder) / "sides.bin", np.uint8).astype(bool)
    WALLS = FACES.reshape(-1, 3).astype(float)
    # In Godot the front is the side from which the corners run clockwise.
    FRONTS = np.cross(FACES[:, 2] - FACES[:, 0], FACES[:, 1] - FACES[:, 0])


def main() -> None:
    folder = sys.argv[1]
    cycle = json.loads(LIGHTS.read_text())["day_cycle"]
    hours = np.arange(SUNRISE, SUNSET + 1e-6, STRETCH)
    looked = [
        sun_ways(cycle["sun_path"], np.linspace(a, b, LOOKS)) for a, b in zip(hours, hours[1:])
    ]
    looked.append(moon_way(cycle["moon"])[None])
    with multiprocessing.Pool(3, prepare, (folder,)) as pool:
        made = np.stack(pool.map(stretch, looked, chunksize=1))
    names = json.loads((Path(folder) / "walls.json").read_text())
    triangles = (Path(folder) / "walls.bin").stat().st_size // 36
    ends = [f"{value:.7g}" for ways in looked for way in (ways[0], ways[-1]) for value in way]
    packed = base64.b64encode(zlib.compress(made.tobytes(), 9)).decode()
    quoted = ", ".join(json.dumps(name) for name in names)
    OUT.write_text(
        '[gd_resource type="Resource" script_class="SunShadeMap" format=4]\n\n'
        '[ext_resource type="Script" path="res://src/levels/narrows_porto/sun_shade_map.gd"'
        ' id="1_map"]\n\n'
        '[resource]\nscript = ExtResource("1_map")\n'
        f"corner = Vector2({CORNER[0]}, {CORNER[1]})\nside = {SIDE}\n"
        f"columns = {made.shape[2]}\nrows = {made.shape[1]}\n"
        f"ground = {GROUND}\nstep = {STEP}\nsteps = {made.shape[3] * 8}\n"
        f"ways = PackedVector3Array({', '.join(ends)})\n"
        f"walls = PackedStringArray({quoted})\n"
        f"wall_triangles = {triangles}\n"
        f'packed = PackedByteArray("{packed}")\n'
    )
    share = np.unpackbits(made, axis=-1).mean(axis=(1, 2, 3))
    print(f"{len(names)} walls, {triangles} triangles, {OUT.stat().st_size // 1024} KB")
    print("in the shade:", " ".join(f"{s:.2f}" for s in share))


if __name__ == "__main__":
    main()
