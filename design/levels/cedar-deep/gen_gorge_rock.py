"""Pareti scolpite della gola del Cedar Run e della terrazza dei boscaioli (concept `01-cedar-ponti.jpg`, `02-cedar-boscaioli.jpg`): lastre di roccia verticali che sporgono e
si spezzano in mensole, fessure, orlo di zolla sospeso. Seguono la heightmap del livello, quindi scala, ponti e
sentieri restano liberi: se cambia `gen_gorge.py`, basta rilanciare.

Uso:  python3 gen_gorge_rock.py [yard|hollow]   (dopo gen_layout.py; richiede numpy, scipy, scikit-image)
Con `yard` rifa' solo la rupe del villaggio, con `hollow` la conca della tavola 115 e la sua grotta, e lascia com'e' la gola coi suoi massi.
Scrive anche i massi (boulder_<n>.glb) e dove stanno (cedar_deep_boulders.json). Scrive assets/art/3d/environments/cedar_deep/cedar_rock_walls/walls_<luogo>_<n>.glb, un tratto ogni TILE metri,
in coordinate del livello. Colore dei vertici: R = tinta della lastra, G = fessure, B = muschio.
"""
import json
import math
import pathlib
import sys

import numpy as np

import gen_gorge as gorge
import gen_hollow
import gen_village as village
from gen_layout import H_MAX, H_MIN, HALF, N

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
import rock_sculpt as rock  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/cedar_deep/cedar_rock_walls"
DATA = HERE.parents[2] / "src/levels/cedar_deep/data/cedar_deep_boulders.json"
SEED = 1941
ROUND = dict(side=2.3, tall=1.35, bulge=0.80, chips=0.95)      # la rupe della casa grande: massi arrotondati, come nella tavola
ROCKS = 6                        # modelli di masso


def ground(land, x, z):
    """Quota del terreno fra i campioni (bilineare)."""
    fx, fz = np.clip(x + HALF, 0, N - 1.001), np.clip(z + HALF, 0, N - 1.001)
    j, i = fx.astype(int), fz.astype(int)
    tx, tz = fx - j, fz - i
    return (land[i, j] * (1 - tx) + land[i, j + 1] * tx) * (1 - tz) + (land[i + 1, j] * (1 - tx) + land[i + 1, j + 1] * tx) * tz


def unbury(land, spots, models):
    """Sul pendio la quota minima attorno al centro seppellisce il masso: se ne esce meno del 15% della sua
    altezza, lo si alza finche' ne esce il 45%. Non tocca il generatore di numeri casuali."""
    for spot in spots:
        model, x, y, z, turn, size = spot
        v = models[model] * size
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        out = (y + v[:, 1] - ground(land, x + c * v[:, 0] + s * v[:, 2], z - s * v[:, 0] + c * v[:, 2])).max()
        tall = np.ptp(v[:, 1])
        if out < 0.15 * tall:
            spot[2] = round(float(y + 0.45 * tall - out), 2)
    return spots


def boulders(land, layout):
    """Massi nel torrente, sulle rive e sui cigli: [modello, x, y, z, giro, misura]. Il sentiero di ritorno resta libero."""
    rng = np.random.default_rng(SEED + 1)
    lines = {k: rock.dense([tuple(p) for p in layout["paths"][k]["pts"]]) for k in ("pact_return", "camp_to_watch", "log_bridge")}
    course = rock.dense(gorge.COURSE)
    out, taken = [], []
    for count, reach, sizes in ((95, (0.3, 6.5), (0.3, 1.35)), (60, (13.0, 30.0), (0.35, 1.5)), (230, (2.0, 7.5), (0.12, 0.42))):
        done = tries = 0
        while done < count and tries < 9000:
            tries += 1
            at = course[rng.integers(len(course))] + rng.uniform(-reach[1], reach[1], 2)
            x, z = float(at[0]), float(at[1])
            size = float(sizes[0] + (sizes[1] - sizes[0]) * rng.random() ** 2.2)
            away = np.hypot(*(course - at).T).min()
            if not reach[0] < away < reach[1] or not -30 < z < 96:
                continue
            i, j = int(round(z)) + HALF, int(round(x)) + HALF
            here = land[i - 1:i + 2, j - 1:j + 2]
            if here.max() - here.min() > 1.5 or any(np.hypot(*(line - at).T).min() < size + (1.0 if size > 0.42 else 0.35) for line in lines.values()):
                continue
            if any(math.hypot(x - a, z - b) < (size + c) * 0.8 for a, b, c in taken):
                continue
            taken.append((x, z, size))
            out.append([int(rng.integers(ROCKS)), round(x, 2), round(float(here.min()) + size * 0.22, 2), round(z, 2), round(rng.uniform(0, 360), 1), round(size, 2)])
            done += 1
    return out


def places(info, paths):
    """Luoghi da vestire: riquadro (x0, x1, z0, z1), sporgenza delle lastre; rampe, scivolo e sentieri da lasciare liberi."""
    yard = info["yard_y"]
    corners = [village.world(p) for p in ((-6.0, 3.0), (50.0, 58.0))]
    (xa, za), (xb, zb) = corners
    return dict(
        gorge=dict(box=(-52.0, 50.0, -40.0, 104.0), out=(0.55, 2.1),
                   paths=[paths[k]["pts"] for k in ("pact_return", "camp_to_watch")], ramps=[info["stair"]],
                   slides=[(*gorge.SLIDE, info["landing_y"], gorge.SLIDE_DROP)]),
        # il riquadro sfuma negli ultimi 6 m: deve superare la terrazza di altrettanto
        yard=dict(box=(min(xa, xb), max(xa, xb), min(za, zb), max(za, zb)), out=(0.75, 1.15), round=ROUND, paths=[paths["pact_return"]["pts"]],
                  ramps=[[[*village.world(village.STAIR[0]), yard], [*village.world(village.STAIR[1]), yard + village.TERRACE_RISE]]],
                  slides=[(village.world(village.SLIDE[0]), village.world(village.SLIDE[1]), yard + village.TERRACE_RISE + 1.0, 6.0)]),
        hollow=gen_hollow.rock_place(paths))


def main():
    raw = np.fromfile(HERE / "cedar_deep_height.r16", "<u2").reshape(N, N)
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    layout = json.loads((HERE / "cedar_deep_layout.json").read_text())
    info = layout["gorge"]
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    for old in OUT.glob(f"walls_{only}_*.glb" if only else "*.glb"):
        old.unlink()
    for name, place in places(info, layout["paths"]).items():
        if only in ("", name):
            print("ok:", name, rock.sculpt(name, place, land, HALF, OUT, SEED), "triangoli")
    if only:
        return
    rng = np.random.default_rng(SEED)
    models = []
    for n in range(ROCKS):
        shape = rock.boulder(rng)
        rock.write_glb(OUT / f"boulder_{n}.glb", *shape)
        models.append(shape[0])
    spots = unbury(land, boulders(land, layout), models)
    rock.write_boulders(DATA, "gen_gorge_rock.py", spots)
    print("ok:", len(spots), "massi")


if __name__ == "__main__":
    main()
