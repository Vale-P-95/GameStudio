"""Rifa' i modelli leggeri (LOD1 e LOD2) di un albero del kit con la chioma a rametti, partendo da quello ricco.

Uso:  python tools/blender/village_kit/respray.py assets/art/3d/environments/<terra>/<pezzo> [...]
      (servono numpy, scipy, embreex, pillow; non serve Blender)

Perche': relod.py taglia i triangoli e ricalcola le normali dalla faccia: sulle pietre va bene, ma una chioma a rametti
(materiale M_HP_Leaves_<atlante>, vedi spray_crown.py) diventa piatta. Qui il legno e gli oggetti si alleggeriscono con relod,
i rametti con relevel (carte intere, scelte sparse e allargate, normali e colori intatti). Giudica pop_check, sull'albero intero.
"""

import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.normpath(f"{HERE}/../flora")]
import pop_check  # noqa: E402
import relevel  # noqa: E402
import relod  # noqa: E402

WOOD = (1.0, 1.6, 2.5, 4.0)  # triangoli di legno e oggetti rispetto al modello di prima
LEAVES = (1.0, 1.25, 1.6, 2.2)  # e di rametti
EACH, GAINS = (2, 3, 4.5), (0.35, 0.7, 1.0)  # triangoli per rametto, e quanto le carte rimaste coprono per quelle tolte
EXTRA = 6000  # triangoli in piu' al massimo per livello


def lighten(source, target, away):
    info, parts = relod.read(source)
    before, old = relod.read(target)
    spray = lambda i, m: i["materials"][m]["name"].startswith(pop_check.SPRAYS)
    count = relevel.triangles
    leaves = next(p for p in parts if spray(info, p[0]))
    wood = [p for p in parts if p is not leaves]
    was = [count([p for p in old if spray(before, p[0]) == kind]) for kind in (False, True)]
    near, trial = pop_check.model(source), f"{target[:-4]}.prova.glb"

    def judged(made):
        relod.write(trial, info, made)
        return pop_check.compare(near, pop_check.model(trial), away)

    corners = np.concatenate([a["POSITION"][t] for _, t, a in parts]).astype(float)
    both = np.concatenate([np.full(len(t), info["materials"][m].get("doubleSided", False)) for m, t, _ in parts])
    seen, shown = relod.how_seen(corners, both)
    mine = np.concatenate([np.full(len(t), m == leaves[0]) for m, t, _ in parts])
    relod.write(trial, info, wood)
    colours = pop_check.load(trial)[2].mean(1)[:, :3] ** (1 / 2.2)
    cutter = relod.Cutter(info, wood, seen[~mine], shown[~mine], colours, relod.Alone)
    atlas = info["materials"][leaves[0]]["name"].removeprefix(pop_check.SPRAYS)
    cards = relevel.Cards(leaves, shown[mine], relevel.Paint(atlas))

    first = best = pop_check.compare(near, pop_check.model(target), away)
    kept = None
    limit = min(count(parts) * relevel.LIGHTER, sum(was) + EXTRA)
    # Prima i rametti, col legno intero; poi il legno piu' leggero che non si nota.
    crowns = []
    for more in LEAVES:
        for each in EACH:
            for gain in GAINS:
                made = cards.cut(int(was[1] * more), each, gain)
                crowns.append((pop_check.weight(judged([*wood, made])), len(made[1]), made))
        if min(crowns, key=lambda c: c[0])[0] < 1.0:
            break
    crown = min(crowns, key=lambda c: c[0])[2]
    for more in WOOD:
        for green in (*relod.GREENS, relod.GREENEST):
            made = [*cutter.cut(int(was[0] * more), green), crown]
            if count(made) > limit:
                continue
            row = judged(made)
            if pop_check.weight(row) < pop_check.weight(best) * (relod.BETTER if kept else 1):
                best, kept = row, made
        if kept and pop_check.weight(best) < 1.5:
            break
    os.remove(trial)
    if kept:
        relod.write(target, info, kept, {relod.MARK: before["meshes"][0].get("extras", {}).get(relod.MARK) or count(old)})
    tell = pop_check.tell
    return f"{os.path.basename(target)}: {tell(first)} -> {tell(best)}, triangoli {count(old)} -> {count(kept or old)}"


def respray(folder):
    name, steps = os.path.basename(folder), pop_check.catalogue()[0].get(os.path.basename(folder), pop_check.usual(folder))
    ends = [f"{folder}/{name}{end}.glb" for end in ("", "_LOD1", "_LOD2")]
    return "\n".join(lighten(ends[i], ends[i + 1], away) for i, away in enumerate(steps[:2]))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with Pool() as pool:
        for told in pool.imap_unordered(respray, [p.rstrip("/") for p in sys.argv[1:]]):
            print(told, flush=True)
