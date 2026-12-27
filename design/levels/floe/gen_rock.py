"""Pareti scolpite della costa di Floe: la rupe del campo con grotta e scala, il costone verso nord e quello a sud est
(concept `10-floe-costa.jpg`). La neve prende il posto del muschio: la colora lo shader.

Uso:  python3 gen_rock.py [luogo ...]        (dopo gen_layout.py; richiede numpy, scipy, scikit-image)
Scrive assets/art/3d/environments/floe/floe_rock_walls/ e src/levels/floe/data/floe_boulders.json.
"""
import sys

import numpy as np

import crevasse
import rupe
import gen_coast as coast
from gen_camp import dense
from gen_coast import H_MAX, H_MIN, HALF, N, SEED
from gen_layout import HERE, PATHS, at, build

sys.path.append(str(HERE.parent))
import rock_sculpt as rock  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/floe/floe_rock_walls"
DATA = HERE.parents[2] / "src/levels/floe/data/floe_boulders.json"
ROCKS = 6


def places():
    """Luoghi da scolpire e che cosa lasciare libero in ognuno."""
    lines = lambda *names: [PATHS[k]["pts"] for k in names]
    ramps = [[tuple(p) for p in line] for line in (coast.SOUTH_RAMP, coast.NORTH_RAMP)]
    cave = [(coast.CAVE[0], coast.CAVE[1] - 6.4, 9.0, 9.6)]
    return dict(
        camp=dict(box=(-20.0, 104.0, -34.0, 86.0), out=(0.5, 2.6), ramps=[*coast.STAIRS], falls=cave, paths=lines("bluff_stairs", "rim", "cave_walk")),
        north=dict(box=(-62.0, 44.0, -222.0, -22.0), out=(0.5, 2.4), ramps=ramps, paths=lines("rim", "north_ramp")),
        south=dict(box=(38.0, 110.0, 74.0, 236.0), out=(0.5, 2.4), ramps=ramps, paths=lines("south_ramp")),
    )


def boulders(land):
    """Massi ai piedi della rupe e sul suo ciglio; i sentieri restano liberi."""
    rng = np.random.default_rng(SEED)
    walks = np.vstack([dense([tuple(p) for p in v["pts"]]) for v in PATHS.values()])
    foot = dense(coast.BLUFF)
    out, taken = [], []
    for count, reach, sizes in ((210, (0.6, 5.5), (0.22, 1.3)), (90, (5.5, 14.0), (0.2, 0.8))):
        done = tries = 0
        while done < count and tries < 9000:
            tries += 1
            spot = foot[rng.integers(len(foot))] + rng.uniform(-reach[1], reach[1], 2)
            size = float(sizes[0] + (sizes[1] - sizes[0]) * rng.random() ** 2.0)
            if not reach[0] < np.hypot(*(foot - spot).T).min() < reach[1] or np.abs(spot).max() > 245:
                continue
            i, j = int(round(spot[1])) + HALF, int(round(spot[0])) + HALF
            here = land[i - 1:i + 2, j - 1:j + 2]
            if np.ptp(here) > 1.6 or np.hypot(*(walks - spot).T).min() < size + 1.4:
                continue
            if any(np.hypot(spot[0] - a, spot[1] - b) < (size + c) * 0.8 for a, b, c in [*taken, (*coast.CAVE, 12), (4, -10, 7)]):
                continue
            taken.append((*spot, size))
            out.append([int(rng.integers(ROCKS)), round(float(spot[0]), 2), round(at(land, *spot) + size * 0.16, 2), round(float(spot[1]), 2), round(rng.uniform(0, 360), 1), round(size, 2)])
            done += 1
    return [m for m in out if crevasse.width(m[1], m[3]) > m[5] * 0.8 and not rupe.covered(m[1], m[3])]      # nessuno in bilico sul crepaccio


def main():
    raw = np.round((build()[0] - H_MIN) / (H_MAX - H_MIN) * 65535)              # il terreno senza il crepaccio: la rupe non cambia
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or [*places(), "boulders"]
    for name, place in places().items():
        if name in wanted:
            for old in OUT.glob(f"walls_{name}_*.glb"):
                old.unlink()
            print("ok:", name, rock.sculpt(name, place, land, HALF, OUT, SEED), "triangoli")
            print("  tolti sotto lo sperone:", sum(rupe.trim(tile) for tile in sorted(OUT.glob(f"walls_{name}_*.glb"))))
    if "boulders" in wanted:
        rng = np.random.default_rng(SEED)
        for n in range(ROCKS):
            rock.write_glb(OUT / f"boulder_{n}.glb", *rock.boulder(rng))
        spots = boulders(land)
        rock.write_boulders(DATA, "gen_rock.py", spots)
        print("ok:", len(spots), "massi")


if __name__ == "__main__":
    main()
