"""Posti degli oggetti delle tavole 142-149: per ognuno un punto di partenza, poi il posto libero e in piano piu' vicino.

Uso:  python3 place_props.py   (scrive props_placed.json, che gen_layout.py aggiunge agli oggetti)
Evita sentieri, moduli, risaie, acqua e gli altri oggetti; il fronte guarda il sentiero piu' vicino.
"""
import json
import math
import pathlib
import struct

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[2] / "src/levels/eight_vales/data"
ASSETS = HERE.parents[2] / "assets/art/3d/environments/eight_vales"

# (pezzo, x, z di partenza)
WISHED = [
    ("market_stall", 12.0, -1.0), ("steamer_oven", 4.0, -3.0), ("rice_sacks", 1.0, -11.0), ("tea_tray", 9.0, -26.0),
    ("parasol", 19.0, 5.0), ("blue_awning", 24.0, 6.0), ("sash_rolls", 17.0, 7.0), ("noodle_rack", 24.0, -13.0),
    ("glazed_jars", 14.0, -16.0), ("water_yoke", 2.0, -20.0), ("red_chest", 24.0, -29.0), ("straw_cape", 12.0, -44.0),
    ("coal_brazier", 14.0, -38.0), ("incense_burner", 4.0, -50.0), ("gong_stand", 14.0, -56.0), ("tablet_rack", 2.0, -56.0),
    ("wishing_tree", 27.0, 40.0), ("slate_lantern", 5.0, 14.0), ("standing_stone", -16.0, 52.0), ("ribbon_cairns", 14.0, 30.0),
    ("chime_post", -9.0, 44.0), ("flag_pole", 28.0, 44.0), ("torch_post", -16.0, 70.0), ("torch_post", -10.0, 86.0),
    ("flag_pole", 14.0, -68.0), ("ribbon_cairns", -4.0, -86.0), ("standing_stone", -14.0, -100.0), ("chime_post", 8.0, -112.0),
    ("flag_pole", 22.0, -122.0), ("bell_post", 30.0, -122.0), ("bowl_shelf", -30.0, -66.0), ("haul_sled", -36.0, -48.0),
    ("tool_block", -34.0, -28.0), ("pack_frame", 18.0, 128.0), ("coal_brazier", 24.0, 134.0), ("torch_post", -40.0, -20.0),
]
SOFT = ("paving", "irises", "undergrowth", "wild_bank", "pool_shore", "path_", "stairs", "retain", "ford")


def glb_size(name):
    path = ASSETS / f"mountain_{name}" / f"mountain_{name}.glb"
    blob = path.read_bytes()
    head = json.loads(blob[20:20 + struct.unpack("<I", blob[12:16])[0]])
    lo, hi = [1e9] * 3, [-1e9] * 3
    for mesh in head["meshes"]:
        for prim in mesh["primitives"]:
            spot = head["accessors"][prim["attributes"]["POSITION"]]
            lo = [min(a, b) for a, b in zip(lo, spot["min"])]
            hi = [max(a, b) for a, b in zip(hi, spot["max"])]
    return [round(b - a, 1) for a, b in zip(lo, hi)]


def away(point, a, b):
    a, b, p = np.array(a, float), np.array(b, float), np.array(point, float)
    t = 0.0 if (b - a) @ (b - a) == 0 else np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    near = a + (b - a) * t
    return float(np.linalg.norm(p - near)), near


def main():
    layout = json.loads((DATA / "eight_vales_layout.json").read_text())
    kinds = json.loads((DATA / "eight_vales_objects.json").read_text())["kinds"]
    size_m = layout["terrain"]["size_m"]
    low, high = layout["terrain"]["height_range"]
    raw = np.fromfile(DATA / "eight_vales_height.r16", dtype="<u2")
    side = int(math.isqrt(raw.size))
    heights = low + raw.reshape(side, side) / 65535.0 * (high - low)

    def ground(x, z):
        i = int(round((x + size_m / 2) * (side - 1) / size_m))
        k = int(round((z + size_m / 2) * (side - 1) / size_m))
        return heights[min(max(k, 0), side - 1), min(max(i, 0), side - 1)]

    def segments(lines):
        for line in lines:
            points = [(p[0], p[-1]) for p in line]
            yield from zip(points, points[1:])

    paths = list(segments(p["pts"] for p in layout["paths"].values()))
    wet = list(segments(layout["lines"]["river"] + layout["lines"]["brook"] + layout["lines"]["rice_rows"]))
    taken = []
    for thing in layout["objects"]:
        if thing["k"].startswith(tuple(f"mountain_{n}" for n, _, _ in WISHED)) or any(s in thing["k"] for s in SOFT):
            continue
        span = kinds.get(thing["k"], {}).get("size", [1.0, 1.0, 1.0])
        radius = 0.9 if any(s in thing["k"] for s in ("bamboo", "maple", "pine")) else 0.45 * max(span[0], span[2]) * thing.get("s", 1.0)
        taken.append((thing["x"], thing["z"], radius))

    out, missing = [], []
    for name, x0, z0 in WISHED:
        span = glb_size(name)
        radius = 0.42 * max(span[0], span[2])
        found = None
        for ring in np.arange(0.0, 14.0, 0.6):
            for turn in np.linspace(0, 2 * math.pi, max(int(ring * 8), 1), endpoint=False):
                x, z = x0 + ring * math.cos(turn), z0 + ring * math.sin(turn)
                around = [ground(x + dx * radius, z + dz * radius) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
                if max(around) - min(around) > (0.3 if ring < 7.0 else 0.55):
                    continue
                if any(away((x, z), a, b)[0] < radius + 1.4 for a, b in paths):
                    continue
                if any(away((x, z), a, b)[0] < radius + 0.8 for a, b in wet):
                    continue
                if any(math.hypot(x - tx, z - tz) < radius + tr + 0.3 for tx, tz, tr in taken):
                    continue
                found = (x, z)
                break
            if found:
                break
        if not found:
            missing.append((name, x0, z0))
            continue
        x, z = found
        _, near = min((away((x, z), a, b) for a, b in paths), key=lambda r: r[0])
        yaw = math.degrees(math.atan2(near[0] - x, near[1] - z))
        zone = "village" if -60 < z < 12 else "gorge" if z > 76 else "vale"
        out.append({"k": f"mountain_{name}", "x": round(x, 2), "z": round(z, 2), "yaw": round(yaw, 1), "zone": zone})
        taken.append((x, z, radius))
    (HERE / "props_placed.json").write_text(json.dumps(out, indent=1) + "\n")
    for name in sorted({n for n, _, _ in WISHED}):
        key = f"mountain_{name}"
        span = glb_size(name)
        kinds_line = {"kit": key, "shape": "", "size": span, "collide": "kit", "visible_to": 420 if max(span) > 3.0 else 160, "shadow": True}
        print(json.dumps(key) + ": " + json.dumps(kinds_line))
    print("posti", len(out), "senza posto", missing)


if __name__ == "__main__":
    main()
