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
    # Tavole 137 e 138: alberelli e piante, fuori dalla gola.
    ("blossom_tree", 22.0, -34.0), ("blossom_tree", 22.0, 36.0), ("cloud_shrub", 6.0, -6.0), ("cloud_shrub", 2.0, -52.0),
    ("mound_shrub", -6.0, -4.0), ("mound_shrub", 26.0, -20.0), ("mound_shrub", -8.0, 44.0), ("mound_shrub", 16.0, -70.0),
    ("rock_blooms", 14.0, -6.0), ("rock_blooms", 4.0, -30.0), ("rock_blooms", -20.0, 56.0), ("plume_grass", -28.0, 4.0),
    ("plume_grass", 34.0, 24.0), ("plume_grass", -34.0, 66.0), ("plume_grass", 0.0, -90.0), ("stump_sapling", -24.0, 50.0),
    ("stump_fern", -22.0, -72.0), ("log_roots", -34.0, 40.0), ("log_arch", -30.0, 16.0), ("toadstools", -32.0, 44.0),
    ("toadstools", -24.0, -76.0),
    # Neve rimasta in cima al crinale (vedute 150-153).
    ("snow_patch", -10.0, -104.0), ("snow_patch", 2.0, -112.0), ("snow_patch", -2.0, -122.0), ("snow_patch", 12.0, -128.0), ("snow_patch", 26.0, -132.0), ("snow_patch", -14.0, -92.0),
]# Tavole 136 e 139-141: pezzi grandi, fuori dalla gola (che è al limite dei millisecondi).
LARGE = [
    ("ruin_tower", -30.0, 30.0), ("fallen_pieces", -24.0, 34.0), ("ruin_wall_tree", -38.0, 46.0), ("ruin_plinth", -24.0, 22.0),
    ("ruin_wall_tree", 34.0, -92.0), ("spring_basin", 30.0, 22.0), ("sluice_cascade", -62.0, 72.0), ("terrace_ledge", -58.0, -84.0),
    ("ledge_steps", -28.0, -96.0), ("crag_pinnacle", -48.0, -80.0), ("crag_pinnacle", 46.0, 60.0), ("crag_pinnacle", 34.0, -134.0),
    ("snow_boulder", -20.0, -124.0), ("snow_boulder", 24.0, -104.0), ("snow_boulder", -32.0, 62.0), ("snow_boulder", 40.0, 30.0),
    ("fallen_pieces", 20.0, -138.0),
]
# A cavallo di un sentiero, a mano: l'arco di roccia fa da porta della valle (passaggio di 2,6 m).
FIXED = [{"k": "mountain_crag_arch", "x": -13.0, "z": 61.0, "yaw": -168.7, "zone": "vale"}]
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


def edges(paths, ground, built):
    """Vedute 150-153: paletti con catena sulla strada d'arrivo, ringhiera rossa nel borgo, dove il fianco scende."""
    found = []
    for line, piece in (("road_in", "chain_post"), ("village_street", "red_rail"), ("west_return", "red_rail"), ("vale_path", "red_rail")):
        points = [np.array((p[0], p[-1]), float) for p in paths[line]["pts"]]
        walked = 0.0
        for a, b in zip(points, points[1:]):
            length = float(np.linalg.norm(b - a))
            along = (b - a) / max(length, 1e-6)
            side = np.array((-along[1], along[0]))
            step = walked
            while step < length:
                spot = a + along * step
                sides = [(ground(*spot) - ground(*(spot + side * s * 5.0)), s) for s in (1, -1) if abs(ground(*(spot + side * s * 2.1)) - ground(*spot)) < 0.4]
                drop, sign = max(sides, default=(0.0, 1))
                if drop > 1.0:
                    here = spot + side * sign * 2.1
                    ends = [here + along * d for d in (-1.55, 0.0, 1.55)]
                    ways = [((p["pts"][i][0], p["pts"][i][-1]), (p["pts"][i + 1][0], p["pts"][i + 1][-1])) for p in paths.values() for i in range(len(p["pts"]) - 1)]
                    clear = all(away(e, a0, b0)[0] > 1.7 for e in ends for a0, b0 in ways) and not any(math.hypot(here[0] - x, here[1] - z) < 4.5 for x, z in built)
                    if clear and not any(math.hypot(here[0] - o["x"], here[1] - o["z"]) < 2.9 for o in found):
                        yaw = math.degrees(math.atan2(-along[1], along[0]))
                        found.append({"k": f"mountain_{piece}", "x": round(float(here[0]), 2), "z": round(float(here[1]), 2), "yaw": round(yaw, 1), "zone": "village" if line == "village_street" else "vale"})
                step += 3.1
            walked = step - length
    return found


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
        if thing["k"].startswith(tuple(f"mountain_{n}" for n, _, _ in WISHED + LARGE) + ("mountain_red_rail", "mountain_chain_post", "mountain_snow_patch")) or any(s in thing["k"] for s in SOFT):
            continue
        span = kinds.get(thing["k"], {}).get("size", [1.0, 1.0, 1.0])
        radius = 0.9 if any(s in thing["k"] for s in ("bamboo", "maple", "pine")) else 0.45 * max(span[0], span[2]) * thing.get("s", 1.0)
        taken.append((thing["x"], thing["z"], radius))

    out, missing = [], []
    for index, (name, x0, z0) in enumerate(WISHED + LARGE):
        large = index >= len(WISHED)
        span = glb_size(name)
        radius = (0.5 if large else 0.42) * max(span[0], span[2])
        found = None
        for ring in np.arange(0.0, 45.0 if large else 14.0, 0.6):
            for turn in np.linspace(0, 2 * math.pi, max(int(ring * 8), 1), endpoint=False):
                x, z = x0 + ring * math.cos(turn), z0 + ring * math.sin(turn)
                around = [ground(x + dx * radius, z + dz * radius) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
                if max(around) - min(around) > (1.0 if large else 0.3 if ring < 7.0 else 0.55):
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
        if large and name in ("crag_pinnacle", "snow_boulder", "fallen_pieces"):
            yaw = (index * 137.5) % 360.0
        out.append({"k": f"mountain_{name}", "x": round(x, 2), "z": round(z, 2), "yaw": round(yaw, 1), "zone": zone})
        taken.append((x, z, radius))
    out += edges(layout["paths"], ground, [(o["x"], o["z"]) for o in layout["objects"] if any(w in o["k"] for w in ("stairs", "bridge", "gallery"))])
    (HERE / "props_placed.json").write_text(json.dumps(out + FIXED, indent=1) + "\n")
    for name in sorted({n for n, _, _ in WISHED + LARGE} | {"crag_arch", "red_rail", "chain_post", "snow_patch"}):
        key = f"mountain_{name}"
        span = glb_size(name)
        kinds_line = {"kit": key, "shape": "", "size": span, "collide": "kit", "visible_to": 140 if name in ("red_rail", "chain_post", "snow_patch") else 420 if max(span) > 3.0 else 95 if max(span) < 2.5 else 160, "shadow": True}
        print(json.dumps(key) + ": " + json.dumps(kinds_line))
    print("posti", len(out), "senza posto", missing)


if __name__ == "__main__":
    main()
