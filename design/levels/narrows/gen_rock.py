"""Pareti scolpite dei Narrows: i gradoni del porto, le due rupi dello stretto, la costa a sud e la riva sopravvento
(concept `09-narrows-porto.jpg`).

Uso:  python3 gen_rock.py [luogo ...]        (dopo gen_layout.py; richiede numpy, scipy, scikit-image)
Scrive assets/art/3d/environments/narrows/narrows_rock_walls/ e src/levels/narrows/data/narrows_boulders.json.
"""
import sys

import numpy as np

import gen_strait as g
from gen_harbour import HOMES, dense
from gen_strait import H_MAX, H_MIN, HALF, N, SEED
from gen_layout import HERE, PATHS, at

sys.path.append(str(HERE.parent))
import rock_sculpt as rock  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/narrows/narrows_rock_walls"
DATA = HERE.parents[2] / "src/levels/narrows/data/narrows_boulders.json"
ROCKS = 6


def places():
    """Luoghi da scolpire e che cosa lasciare libero in ognuno."""
    lines = lambda *names: [PATHS[k]["pts"] for k in names]
    stairs = [*g.STAIRS]
    return dict(
        harbour=dict(box=(28.0, 88.0, -102.0, 70.0), out=(0.5, 2.0), ramps=[*stairs, g.BRIDGE], paths=lines("harbour_stairs", "headland", "north_beach", "north_walk", "quay_north")),
        lee=dict(box=(12.0, 66.0, -250.0, -98.0), out=(0.6, 2.8), ramps=[], paths=lines("north_walk")),
        south=dict(box=(38.0, 128.0, 66.0, 250.0), out=(0.5, 2.4), ramps=[], paths=lines("south_road")),
        windward=dict(box=(-104.0, -30.0, -96.0, 116.0), out=(0.5, 2.2), ramps=stairs, paths=lines("windward")),
        west=dict(box=(-66.0, -14.0, -250.0, -92.0), out=(0.6, 2.8), ramps=[], paths=lines("windward")),
    )


def boulders(land):
    """Massi ai piedi della rupe e sul suo ciglio; i sentieri restano liberi."""
    rng = np.random.default_rng(SEED)
    walks = np.vstack([dense([tuple(p) for p in v["pts"]]) for v in PATHS.values()])
    foot = np.vstack([dense(g.EAST_CLIFF), dense(g.WEST_CLIFF)])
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
            if any(np.hypot(spot[0] - a, spot[1] - b) < (size + c) * 0.8 for a, b, c in [*taken, *((x, z, 6) for _, x, z, _, _ in HOMES)]):
                continue
            taken.append((*spot, size))
            out.append([int(rng.integers(ROCKS)), round(float(spot[0]), 2), round(at(land, *spot) + size * 0.16, 2), round(float(spot[1]), 2), round(rng.uniform(0, 360), 1), round(size, 2)])
            done += 1
    return out


def main():
    raw = np.fromfile(HERE / "narrows_height.r16", "<u2").reshape(N, N)
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or [*places(), "boulders"]
    for name, place in places().items():
        if name in wanted:
            for old in OUT.glob(f"walls_{name}_*.glb"):
                old.unlink()
            print("ok:", name, rock.sculpt(name, place, land, HALF, OUT, SEED), "triangoli")
    if "boulders" in wanted:
        rng = np.random.default_rng(SEED)
        for n in range(ROCKS):
            rock.write_glb(OUT / f"boulder_{n}.glb", *rock.boulder(rng))
        spots = boulders(land)
        rock.write_boulders(DATA, "gen_rock.py", spots)
        print("ok:", len(spots), "massi")


if __name__ == "__main__":
    main()
