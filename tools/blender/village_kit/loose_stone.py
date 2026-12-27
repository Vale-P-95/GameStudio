"""Da' una superficie propria alle lastre e ai massi sciolti di un pezzo del kit, che nell'atlante portavano quella dei muri.

Uso:  python tools/blender/village_kit/loose_stone.py [pezzo ...]        (serve numpy; non serve Blender; senza nomi, tutti)

Perche': le fasce di pietra dell'atlante di una terra sono disegnate per i muri. A Eight Vales sono file di sassi: su una lastra
sola ogni gradino pareva un muretto, e sui massi scuri l'azzurro usciva blu notte. Li' le facce di pietra passano a un materiale
con un nome suo (SLABS), che nel gioco prende una roccia di library3d presa da tre lati, senza UV (kit_library.gd).
A Scrivenhold il disegno e' giusto, una pietra sola con i colpi di scalpello, ma stirato sui gradini lunghi e sottili pareva
legno: li' si ritagliano solo le UV (`recut`), ogni lastra con il suo pezzo di pietra a misura uguale nei due versi.
Forme, colori dei vertici e livelli non cambiano: i modelli si possono rifare con build.py e relod.py e poi ripassare da qui.
Su un pezzo gia' passato non fa niente.
"""

import json
import os
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import relod

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "art", "3d", "environments")
KIT = "M_HP_HouseKit"
SLABS = {"eight_vales": "M_HP_ValeSlab"}
PIECES = {
    "eight_vales": [
        "mountain_stairs", "mountain_stairs_curve", "mountain_stairs_curve_m", "mountain_paving_a", "mountain_paving_b",
        "mountain_path_landing", "mountain_path_steps", "mountain_ford_stone", "mountain_mossy_steps",
        "mountain_undergrowth_a", "mountain_undergrowth_b", "mountain_wild_bank", "mountain_pool_shore",
        "mountain_gorge_rock_a", "mountain_gorge_rock_b", "mountain_standing_stone", "mountain_ribbon_cairns",
        "mountain_rock_blooms", "mountain_stump_fern", "mountain_stump_sapling", "mountain_road_flags_a",
        "mountain_road_flags_b", "mountain_road_flags_up_a", "mountain_road_flags_up_b",
    ],
    "scrivenhold": [
        "hold_grand_stairs", "hold_plaza_stairs", "hold_stair_block_160", "hold_stair_block_320",
        "hold_paving_a", "hold_paving_b", "hold_paving_grey",
    ],
}
# Terra fra una lastra e l'altra e sulle sponde: era chiara come un'asse nuova. Resta il suo bruno, in ombra come in fondo a una fuga.
FILLED = ("mountain_stairs", "mountain_stairs_curve", "mountain_stairs_curve_m")
EARTH_SHADE = (0.20, 0.24, 0.22)
# Le lastre chiare restano come sono; il resto era dipinto scurissimo per la pietra chiara del vecchio atlante.
PALE = (*FILLED, "mountain_paving_a", "mountain_paving_b")
LIFT = 1.9
RISER_SHADE = 0.55  # le facce in piedi dei gradini: da lontano la scala si legge a righe, non come una colata di roccia
MARK = "recut"  # nei dati del pezzo gia' ritagliato
# Ritaglio delle UV: dove sta la pietra nell'atlante (u, v, larghezza, altezza) per fascia, con un margine per le mipmap.
CUTS = {2: (0.01, 0.255, 0.98, 0.115), 3: (0.01, 0.38, 0.98, 0.115), 4: (0.01, 0.51, 0.46, 0.23), 5: (0.01, 0.51, 0.46, 0.23)}
GRAIN = 0.30  # atlante per metro: un colpo di scalpello e' lungo sei o sette centimetri
STRETCHED = 1.5  # quanto un verso puo' essere piu' lungo dell'altro prima di sembrare vene di legno


def zone(uv):
    """Fascia dell'atlante di ogni punto: 2 e 3 pietra, 4 e 5 intonaco (solo la meta' sinistra), -1 altro."""
    row = np.floor(uv[:, 1] * 8).astype(int)
    stone = (row == 2) | (row == 3)
    plaster = ((row == 4) | (row == 5)) & (uv[:, 0] < 0.5)
    return np.where(stone | plaster, row, -1)


def grey(tint, vivid):
    """Le foglie cadute stanno sull'intonaco con un colore vivo: quelle non sono pietra."""
    rgb = tint[:, :3].astype(float)
    return rgb.max(1) - rgb.min(1) < vivid * rgb.max(1)


def mossy(tint):
    """Il muschio e' dipinto sulla pietra con un verde pieno: resta com'era."""
    r, g, b = tint[:, :3].astype(float).T
    return (g > 1.15 * r) & (g > 1.3 * b)


def compact(t, a):
    used, back = np.unique(t, return_inverse=True)
    return back.reshape(-1, 3), {k: v[used] for k, v in a.items()}


def split(path, land, piece):
    info, parts = relod.read(path)
    names = [m["name"] for m in info["materials"]]
    if SLABS[land] in names:
        return None
    kit = names.index(KIT)
    slab = json.loads(json.dumps(info["materials"][kit]))
    slab["name"] = SLABS[land]
    info["materials"].append(slab)
    made, moved, total = [], 0, 0
    for material, t, a in parts:
        if material != kit:
            made.append((material, t, a))
            continue
        where = zone(a["TEXCOORD_0"][t].mean(1))
        where[(where >= 4) & ~grey(a["COLOR_0"][t].mean(1), 0.75 if piece in FILLED else 0.65)] = -1
        if piece not in PALE:
            where[mossy(a["COLOR_0"][t].mean(1))] = -1
        if piece in FILLED:
            earth = np.unique(t[where >= 4])
            shade = a["COLOR_0"].copy()
            shade[earth, :3] = shade[earth, :3] * EARTH_SHADE
            a = {**a, "COLOR_0": shade}
        made.append((kit, *compact(t[where < 0], a)))
        own = compact(t[where >= 0], a)
        if piece in FILLED:
            standing = own[1]["NORMAL"][:, 1] < 0.3
            own[1]["COLOR_0"][standing, :3] = own[1]["COLOR_0"][standing, :3] * RISER_SHADE
        if piece not in PALE:
            own[1]["COLOR_0"][:, :3] = np.minimum(own[1]["COLOR_0"][:, :3] * LIFT, 65535)
        made.append((len(names), *own))
        moved += int((where >= 0).sum())
        total += len(t)
    relod.write(path, info, made, info["meshes"][0].get("extras"))
    return moved, total


def slabs_of(t, p):
    """Lastra (gruppo di triangoli che si toccano) di ogni triangolo."""
    same = np.unique(p.round(3), axis=0, return_inverse=True)[1].ravel()[t]
    ends = np.r_[same[:, :2], same[:, 1:]]
    count = same.max() + 1
    return connected_components(coo_matrix((np.ones(len(ends)), (ends[:, 0], ends[:, 1])), (count, count)), False)[1][same[:, 0]]


def sides(t, a):
    """Per ogni lato di ogni lastra: (triangoli, asse che guarda, fascia, centro della lastra)."""
    p = a["POSITION"]
    slab, facing = slabs_of(t, p), abs(relod.cross(p[t])).argmax(1)
    row = zone(a["TEXCOORD_0"][t].mean(1))
    for k in np.unique(slab):
        middle = p[t[slab == k]].reshape(-1, 3).mean(0)
        for axis in range(3):
            some = (slab == k) & (facing == axis) & (row >= 0)
            if some.any():
                yield np.flatnonzero(some), axis, int(np.bincount(row[some]).argmax()), middle


def stretch(p, uv):
    """Quanto il disegno e' piu' lungo in un verso che nell'altro, in media sulle facce (pesata sull'area)."""
    e1, e2, f1, f2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    length = np.maximum(np.linalg.norm(e1, axis=1), 1e-6)
    x = e1 / length[:, None]
    along = (e2 * x).sum(1)
    high = np.linalg.norm(e2 - along[:, None] * x, axis=1)
    good = high > 1e-4
    if not good.any():
        return 1.0
    du = f1[good] / length[good, None]
    dv = (f2[good] - along[good, None] * du) / high[good, None]
    size = np.linalg.svd(np.stack([du, dv], 2), compute_uv=False)
    return float(np.average(size[:, 0] / np.maximum(size[:, 1], 1e-6), weights=length[good] * high[good]))


def frames(t, a):
    """I ritagli del modello ricco: ogni livello usa questi, cosi' al cambio il disegno non si muove."""
    chance, made = np.random.default_rng(7), []
    for some, axis, row, middle in sides(t, a):
        p = a["POSITION"][t[some]]
        if stretch(p, a["TEXCOORD_0"][t[some]]) < STRETCHED:
            continue
        flat = [i for i in range(3) if i != axis]
        low, size = p.reshape(-1, 3).min(0)[flat], np.ptp(p.reshape(-1, 3), 0)[flat]
        if size[1] > size[0]:
            flat, low, size = flat[::-1], low[::-1], size[::-1]
        u, v, wide, tall = CUTS[row]
        grain = min(GRAIN, wide / max(size[0], 1e-3), tall / max(size[1], 1e-3))
        start = np.array([u, v]) + chance.random(2) * np.maximum(np.array([wide, tall]) - size * grain, 0.0)
        made.append((axis, row, middle, flat, low, grain, start))
    return made


def recut(path, cuts):
    """Rifa' le UV delle lastre stirate con i ritagli `cuts` (None = li fa da questo modello). Rende i ritagli."""
    info, parts = relod.read(path)
    extras = info["meshes"][0].get("extras", {})
    if MARK in extras:
        return cuts, 0
    kit = [m["name"] for m in info["materials"]].index(KIT)
    made, moved = [], 0
    for material, t, a in parts:
        if material != kit:
            made.append((material, t, a))
            continue
        cuts = frames(t, a) if cuts is None else cuts
        jobs = []
        for some, axis, row, middle in sides(t, a):
            near = [c for c in cuts if c[0] == axis and c[1] == row and np.linalg.norm(c[2] - middle) < 0.25]
            if near:
                jobs.append((some, min(near, key=lambda c: np.linalg.norm(c[2] - middle))))
        t = t.copy()
        extra = {k: [v] for k, v in a.items()}
        count = len(a["POSITION"])
        for some, (_, row, _, flat, low, grain, start) in jobs:
            used, back = np.unique(t[some], return_inverse=True)
            u, v, wide, tall = CUTS[row]
            uv = start + (a["POSITION"][used][:, flat] - low) * grain
            for k in a:
                extra[k].append(a[k][used] if k != "TEXCOORD_0" else np.clip(uv, (u, v), (u + wide, v + tall)).astype(np.float32))
            t[some] = back.reshape(-1, 3) + count
            count += len(used)
            moved += len(some)
        made.append((material, *compact(t, {k: np.concatenate(v) for k, v in extra.items()})))
    if moved:
        relod.write(path, info, made, {**extras, MARK: moved})
    return cuts, moved


def main(chosen):
    for land, pieces in PIECES.items():
        for piece in pieces:
            if chosen and piece not in chosen:
                continue
            cuts = None
            for level in ("", "_LOD1", "_LOD2"):
                path = os.path.normpath(os.path.join(ROOT, land, piece, piece + level + ".glb"))
                if not os.path.exists(path):
                    continue
                if land in SLABS:
                    print(piece + level, split(path, land, piece) or "gia' fatto")
                else:
                    cuts, moved = recut(path, cuts)
                    print(piece + level, (len(cuts), moved) if moved else "gia' fatto")


if __name__ == "__main__":
    main(sys.argv[1:])
