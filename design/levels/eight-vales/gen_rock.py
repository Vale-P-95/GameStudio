"""Pareti scolpite delle Eight Vales: la gola di bambu' attorno a pozza, scale e cascate, il ciglio sul vuoto e la rupe
accanto al borgo (concept `04-eight-vales-bambu.jpg`, `06-eight-vales-borgo.jpg`).

Uso:  python3 gen_rock.py [luogo ...]        (dopo gen_layout.py; richiede numpy, scipy, scikit-image)
Scrive assets/art/3d/environments/eight_vales/vale_rock_walls/ e src/levels/eight_vales/data/eight_vales_boulders.json.
"""
import json
import math
import pathlib
import sys

import numpy as np

import gen_vale as vale
import gen_village as village
from gen_layout import HERE, PATHS, at
from gen_vale import H_MAX, H_MIN, HALF, N, g

sys.path.append(str(HERE.parent))
import rock_sculpt as rock  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/eight_vales/vale_rock_walls"
DATA = HERE.parents[2] / "src/levels/eight_vales/data/eight_vales_boulders.json"
SEED = 2208
ROCKS = 6
LEDGES = DATA.with_name("eight_vales_ledges.json")
# piante sulle cenge delle pareti: quante per luogo; ognuna con la sua quota
HANGING = dict(gorge=430, edge=150, crag=230)
KINDS = [("mountain_undergrowth_b", 0.45, 1.0), ("mountain_undergrowth_a", 0.35, 0.7), ("mountain_irises", 0.8, 1.2), ("mountain_maple_b", 0.6, 1.2), ("mountain_bamboo_b", 0.45, 0.8), ("mountain_cliff_pine", 0.5, 0.9)]
SHARE = [0.50, 0.16, 0.08, 0.12, 0.09, 0.05]


def places():
    """Luoghi da scolpire e che cosa lasciare libero in ognuno."""
    def lines(*names):
        return [PATHS[k]["pts"] for k in names]

    stairs = [vale.to_map(s) for s in vale.STAIRS]
    street = [village.lift(s) for s in village.STAIRS]
    falls = [(f["u"], g((0, f["lip"]))[1], f["width"] / 2, 2.2) for f in (vale.LOWER_FALL, vale.UPPER_FALL)]
    return dict(
        gorge=dict(box=(-36.0, 40.0, 84.0, 166.0), out=(0.5, 1.9), ramps=stairs + [vale.to_map(vale.STEPS)], falls=falls,
                   paths=lines("gorge_steps", "gorge_climb", "gorge_cut", "road_in")),
        edge=dict(box=(20.0, 66.0, -66.0, 62.0), out=(0.5, 1.9), ramps=street, paths=lines("village_street", "shop_lane")),
        crag=dict(box=(-52.0, -2.0, -100.0, 4.0), out=(0.5, 1.7), ramps=street, paths=lines("village_street", "west_return", "ridge")),
    )


def boulders(land):
    """Massi nei torrenti, attorno alla pozza e ai piedi delle pareti; i sentieri restano liberi."""
    rng = np.random.default_rng(SEED)
    walks = [rock.dense([tuple(p) for p in v["pts"]]) for v in PATHS.values()]
    river = rock.dense([(x, z) for x, z, _ in vale.RIVER])
    brook = rock.dense([village.w(p[:2]) for p in village.BROOK])
    out_flow = rock.dense([g(p) for p in vale.OUTFLOW])
    shelf = rock.dense([g((-2, v)) for v in (32, 49)])
    ring = rock.dense([g((vale.POOL["c"][0] + vale.POOL["a"] * math.cos(t), vale.POOL["c"][1] + vale.POOL["b"] * math.sin(t))) for t in np.linspace(0, 6.28, 40)])
    keep = [(o["x"], o["z"], 3.6) for o in village.objects() if any(k in o["k"] for k in ("house", "shop", "bakery", "mill", "pavilion"))]
    out, taken = [], []
    for line, count, reach, sizes in ((river, 130, (1.2, 5.5), (0.25, 1.1)), (brook, 60, (0.7, 3.4), (0.18, 0.7)), (out_flow, 110, (1.0, 9.0), (0.25, 1.4)), (shelf, 26, (1.6, 6.0), (0.25, 0.9)),
                                      (ring, 90, (-1.2, 5.0), (0.2, 1.15))):
        done = tries = 0
        while done < count and tries < 6000:
            tries += 1
            spot = line[rng.integers(len(line))] + rng.uniform(-reach[1], reach[1], 2)
            size = float(sizes[0] + (sizes[1] - sizes[0]) * rng.random() ** 2.0)
            away = np.hypot(*(line - spot).T).min()
            if not reach[0] < away < reach[1] or np.abs(spot).max() > 250:
                continue
            i, j = int(round(spot[1])) + HALF, int(round(spot[0])) + HALF
            here = land[i - 1:i + 2, j - 1:j + 2]
            if here.max() - here.min() > 2.2 or any(np.hypot(*(w - spot).T).min() < size + 1.0 for w in walks):
                continue
            if any(math.hypot(spot[0] - a, spot[1] - b) < (size + c) * 0.8 for a, b, c in taken + keep):
                continue
            taken.append((spot[0], spot[1], size))
            out.append([int(rng.integers(ROCKS)), round(float(spot[0]), 2), round(at(land, *spot) + size * 0.16, 2), round(float(spot[1]), 2), round(rng.uniform(0, 360), 1), round(size, 2)])
            done += 1
    # attorno al borgo ne resta uno su due: da vicino erano loro, con le ombre, il peso piu' grande
    return [b for i, b in enumerate(out) if i % 2 or not (abs(b[1]) < 30 and -45 < b[3] < 34)]


def triangles(path):
    """Vertici, normali e triangoli di una parete gia' scritta."""
    raw = path.read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    doc, body = json.loads(raw[20:20 + size]), raw[28 + size:]
    part = doc["meshes"][0]["primitives"][0]

    def read(index, kind, width):
        spec = doc["accessors"][index]
        start = doc["bufferViews"][spec["bufferView"]]["byteOffset"]
        return np.frombuffer(body, kind, spec["count"] * (width if spec["type"] == "VEC3" else 1), start).reshape(-1, width)

    kind = {5125: "<u4", 5123: "<u2"}[doc["accessors"][part["indices"]]["componentType"]]
    return read(part["attributes"]["POSITION"], "<f4", 3), read(part["indices"], kind, 3)


def ledges(land):
    """Felci, iris, cespugli e aceri nani dove la parete fa un gradino, lontano da sentieri e case."""
    rng = np.random.default_rng(SEED + 7)
    walks = [rock.dense([tuple(p) for p in v["pts"]]) for v in PATHS.values()]
    keep = [(o["x"], o["z"], 5.0) for o in village.objects() if any(k in o["k"] for k in ("house", "shop", "bakery", "mill", "pavilion", "stairs"))]
    out = []
    for name, wanted in HANGING.items():
        centres, ups, sizes = [], [], []
        for path in sorted(OUT.glob(f"walls_{name}_*.glb")):
            pos, idx = triangles(path)
            a, b, c = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]
            normal = np.cross(b - a, c - a)
            area = np.linalg.norm(normal, axis=1)
            centres.append((a + b + c) / 3)
            ups.append(normal[:, 1] / np.maximum(area, 1e-9))
            sizes.append(area)
        centres, ups, sizes = np.concatenate(centres), np.concatenate(ups), np.concatenate(sizes)
        if ups.mean() < 0:
            ups = -ups
        fit = (ups > 0.42) & (ups < 0.93)
        centres, sizes, ups = centres[fit], sizes[fit], ups[fit]
        taken = np.zeros((0, 3))
        for k in rng.choice(len(centres), size=min(len(centres), wanted * 14), replace=False, p=sizes / sizes.sum()):
            x, y, z = centres[k]
            if len(taken) >= wanted:
                break
            if y < at(land, x, z) - 0.6 or (len(taken) and np.linalg.norm(taken - centres[k], axis=1).min() < 1.7):
                continue
            if any(np.hypot(*(w - (x, z)).T).min() < 2.4 for w in walks) or any(math.hypot(x - a, z - b) < c for a, b, c in keep):
                continue
            taken = np.vstack([taken, centres[k]])
            kind, low, high = KINDS[int(rng.choice(len(KINDS), p=SHARE))]
            out.append(dict(k=kind, x=round(float(x), 2), y=round(float(y) - 0.12, 2), z=round(float(z), 2), yaw=int(rng.integers(360)), zone="ledge", s=round(rng.uniform(low, high), 2)))
    rows = ",\n".join("  " + json.dumps(o) for o in out)
    LEDGES.write_text('{"source": "gen_rock.py: piante sulle cenge delle pareti", "objects": [\n' + rows + "\n]}\n")
    return len(out)


def main():
    raw = np.fromfile(HERE / "eight_vales_height.r16", "<u2").reshape(N, N)
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or [*places(), "boulders", "ledges"]
    for name, place in places().items():
        if name in wanted:
            for old in OUT.glob(f"walls_{name}_*.glb"):
                old.unlink()
            print("ok:", name, rock.sculpt(name, place, land, HALF, OUT, SEED), "triangoli")
    if "boulders" in wanted:
        # i modelli boulder_0..5.glb vengono da tools/blender/rocks/make_vales_rocks.py --kind boulder
        spots = boulders(land)
        rock.write_boulders(DATA, "gen_rock.py", spots)
        print("ok:", len(spots), "massi")
    if "ledges" in wanted:
        print("ok:", ledges(land), "piante sulle cenge")


if __name__ == "__main__":
    main()
