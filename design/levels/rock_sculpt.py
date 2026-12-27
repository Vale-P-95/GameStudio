"""Pareti di roccia scolpite sopra una heightmap: lastre verticali che sporgono e si spezzano in mensole, fessure, orlo di
zolla sospeso, piu' i massi della stessa roccia. Lo usano i generatori delle terre (cedar-deep/gen_gorge_rock.py,
eight-vales/gen_rock.py), che dicono dove scolpire e che cosa lasciare libero. Richiede numpy, scipy e scikit-image.

Colore dei vertici: R = tinta della lastra, G = fessure, B = muschio.
"""
import json
import math
import struct

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

ROCK_STEP = 0.085                # lato della maglia di un masso (m)
STEP = 0.26                      # lato della maglia (m)
TILE = 24.0                      # lunghezza di un tratto lungo Z (m)
STEEP = 1.1                      # pendenza da cui il terreno e' parete
FREE_STAIR, FREE_SLIDE = 1.8, 1.5      # metri senza roccia sporgente ai lati di scala e scivolo
SLABS = dict(cell=1.9, crack=0.75)                     # lastre grandi: lato, sporgenza, profondita' delle fessure
CHIPS = dict(cell=0.8, out=(-0.10, 0.38), crack=0.24)     # scaglie
CORRIDOR = 1.25                  # mezza larghezza libera dei sentieri (m)
CRUST = 0.26                     # spessore della roccia accanto a scala e scivolo (m)
SINK = 0.10                      # dove la roccia finisce scende sotto il terreno: nessun bordo tagliato
LIP = 0.55                       # sporgenza della zolla sul ciglio
TURF = 0.55                      # quanto la zolla di una cengia copre la roccia sotto (m)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(shape, scale, rng):
    """Rumore morbido 3D con lati `scale` in celle, ampiezza circa 1."""
    grid = rng.standard_normal([int(n / s) + 4 for n, s in zip(shape, scale)]).astype(np.float32)
    out = nd.zoom(grid, [n / (g - 3) for n, g in zip(shape, grid.shape)], order=1)[:shape[0], :shape[1], :shape[2]]
    return nd.gaussian_filter(out, 1.5)


def cells(points, box, side, rng):
    """Celle irregolari in pianta: indice della cella e distanza dal bordo per ogni punto."""
    X0, X1, Z0, Z1 = box
    nx, nz = int((X1 - X0) / side) + 5, int((Z1 - Z0) / side) + 5
    gx, gz = np.meshgrid(np.arange(nx), np.arange(nz), indexing="ij")
    seeds = np.stack([gx.ravel(), gz.ravel()], 1) + rng.uniform(-0.42, 0.42, (nx * nz, 2))
    seeds = seeds * side + [X0 - 2 * side, Z0 - 2 * side]
    near, index = cKDTree(seeds).query(points, k=2, workers=-1)
    return index[:, 0], near[:, 1] - near[:, 0], len(seeds)


def blocks(points, side, tall, rng):
    """Massi irregolari nello spazio, alti `tall` volte il lato: indice, distanza dal bordo e numero dei massi."""
    q = points / [side, side * tall, side]
    low = np.floor(q.min(0)) - 2
    size = (np.ceil(q.max(0)) - low).astype(int) + 3
    grid = np.stack(np.meshgrid(*(np.arange(n) for n in size), indexing="ij"), -1).reshape(-1, 3) + low
    near, index = cKDTree(grid + rng.uniform(-0.40, 0.40, grid.shape)).query(q, k=2, workers=-1)
    return index[:, 0], (near[:, 1] - near[:, 0]) * side, len(grid)


def write_glb(path, pos, nrm, col, idx):
    """GLB minimo: posizioni, normali, colori e triangoli."""
    parts = [pos.astype("<f4").tobytes(), nrm.astype("<f4").tobytes(), col.astype(np.uint8).tobytes(), idx.astype("<u4").tobytes()]
    views, at = [], 0
    for data, target in zip(parts, (34962, 34962, 34962, 34963)):
        views.append(dict(buffer=0, byteOffset=at, byteLength=len(data), target=target))
        at += len(data)
    accessors = [dict(bufferView=0, componentType=5126, count=len(pos), type="VEC3", min=pos.min(0).tolist(), max=pos.max(0).tolist()),
                 dict(bufferView=1, componentType=5126, count=len(pos), type="VEC3"),
                 dict(bufferView=2, componentType=5121, normalized=True, count=len(pos), type="VEC4"),
                 dict(bufferView=3, componentType=5125, count=idx.size, type="SCALAR")]
    doc = dict(asset=dict(version="2.0", generator="rock_sculpt.py"), scene=0, scenes=[dict(nodes=[0])],
               nodes=[dict(mesh=0, name=path.stem)], buffers=[dict(byteLength=at)], bufferViews=views, accessors=accessors,
               meshes=[dict(name=path.stem, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2), indices=3)])])
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    body = b"".join(parts)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(body)) + struct.pack("<II", len(text), 0x4E4F534A) + text
                     + struct.pack("<II", len(body), 0x004E4942) + body)


def boulder(rng):
    """Masso smussato di raggio circa 1 m: facce piane, scaglie, muschio sopra."""
    axis = np.arange(-1.7, 1.7, ROCK_STEP)
    p = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    q = p / rng.uniform([0.85, 0.6, 0.75], [1.35, 0.95, 1.1])
    field = 1.0 - np.linalg.norm(q, axis=-1)
    for _ in range(11):                                                     # tagli piani: spigoli da roccia spaccata
        way = rng.normal(size=3)
        way /= np.linalg.norm(way)
        field = np.minimum(field, rng.uniform(0.62, 0.88) - q @ way)
    rough = noise(field.shape, (7, 7, 7), rng) * 0.05 + noise(field.shape, (3, 5, 3), rng) * 0.018
    dip = nd.gaussian_filter(field, 0.9) + rough
    field = nd.gaussian_filter(dip, 0.5).astype(np.float32)
    pos, faces, _, _ = marching_cubes(field, 0.0)
    grad = np.stack([nd.map_coordinates(g, pos.T, order=1) for g in np.gradient(field)], 1)
    nrm = -grad / np.maximum(np.linalg.norm(grad, axis=1, keepdims=True), 1e-6)
    cavity = smoothstep(0.004, 0.05, nd.map_coordinates(nd.gaussian_filter(field, 3.0), pos.T, order=1)) * 0.5
    tone = 0.45 + 0.35 * nd.map_coordinates(noise(field.shape, (14, 14, 14), rng), pos.T, order=1)
    moss = smoothstep(0.25, 0.85, nrm[:, 1]) * 0.85
    a, b, c = (pos[faces[:, i]] for i in range(3))
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), nrm[faces[:, 0]]) < 0
    faces[flip] = faces[flip][:, ::-1]
    return pos * ROCK_STEP + axis[0], nrm, np.stack([tone, cavity, moss, np.ones_like(tone)], 1).clip(0, 1) * 255, faces


def segment(X, Z, a, b):
    """Distanza dal segmento e posizione 0..1 lungo di esso."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz), t


def dense(points, step=1.0):
    """Punti lungo la linea spezzata, uno ogni `step` metri."""
    out = []
    for (x0, z0), (x1, z1) in zip(points[:-1], points[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return np.array(out + [points[-1]], dtype=np.float32)


def sculpt(name, place, land, half, out_dir, seed):
    """Scolpisce le pareti di un luogo e scrive i suoi tratti `walls_<name>_<n>.glb`; restituisce i triangoli.

    `land` e' la heightmap in metri, `half` meta' del suo lato. `place`: box (x0, x1, z0, z1); out, sporgenza delle
    lastre (min, max); paths, sentieri da lasciare liberi; ramps, liste di punti [x, z, quota] di scale; slides,
    scivoli (testa, piede, quota in testa, dislivello); falls, salti d'acqua (x, z, mezza larghezza, mezza profondita'
    e, facoltative, le due quote fra cui vale: serve anche alle grotte); round, facoltativo, al posto delle lastre
    verticali massi arrotondati: dict(side, tall, bulge, chips), lato, altezza su lato, pancia (m) e lato delle scaglie;
    broad, facoltativo, lastroni larghi rotti a cenge d'erba: dict(cell, chips, step, lip, shelf), lato del lastrone e
    delle scaglie, altezze (min, max) fra una cengia e l'altra, sporgenza della zolla sul ciglio e delle cenge (m).
    Un dosso con una grotta, che la heightmap non puo' dire: skin(gx, gz, h) = quota della pelle, solid(pieno, xs, ys, zs) =
    il pieno senza la grotta, dressed(gx, gz) = dove c'e' roccia anche se in piano,
    shade(x, y, z) = ombra dipinta, da 0 a 1.
    """
    rng = np.random.default_rng(seed)
    box = place["box"]
    X0, X1, Z0, Z1 = box
    xs, zs = np.arange(X0, X1, STEP), np.arange(Z0, Z1, STEP)
    gx, gz = np.meshgrid(xs, zs, indexing="ij")
    h = nd.map_coordinates(land, [gz + half, gx + half], order=1).astype(np.float32)
    ground = h
    if "skin" in place:                                                        # un dosso aggiunto al terreno (vedi `solid` e `dressed`)
        h = place["skin"](gx, gz, h).astype(np.float32)
    slope = np.hypot(*np.gradient(nd.gaussian_filter(h, 1.0), STEP))
    steep = slope > STEEP
    if "dressed" in place:
        steep = steep | place["dressed"](gx, gz)
    wall = nd.gaussian_filter(nd.binary_dilation(steep, iterations=3).astype(np.float32), 2.0)
    wall *= smoothstep(Z0, Z0 + 6, gz) * smoothstep(Z1, Z1 - 6, gz) * smoothstep(X0, X0 + 6, gx) * smoothstep(X1, X1 - 6, gx)
    rim = nd.gaussian_filter(nd.maximum_filter(h, int(9 / STEP)), 4.0)
    used = wall > 0.05
    ys = np.arange(h[used].min() - 1.5, h[used].max() + 2.0, STEP)

    solid = ys[None, :, None] < h[:, None, :]
    if "solid" in place:                                                       # una grotta: la forma non sta piu' in una heightmap
        solid = place["solid"](solid, xs, ys, zs) | (ys[None, :, None] < ground[:, None, :])
    far = 4.0 / STEP
    sdf = np.clip(nd.distance_transform_edt(solid), 0, far) - np.clip(nd.distance_transform_edt(~solid), 0, far)
    sdf = nd.gaussian_filter(sdf.astype(np.float32), 1.0) * STEP
    up = np.abs(np.gradient(nd.gaussian_filter(sdf, 1.5), STEP, axis=1))
    band = np.where((np.abs(sdf) < 3.0) & (wall[:, None, :] > 0.005))
    x, y, z = xs[band[0]], ys[band[1]], zs[band[2]]
    here, top = wall[band[0], band[2]], rim[band[0], band[2]]
    tight = np.full(len(x), 9.0, np.float32)
    # accanto ai gradini e allo scivolo solo una crosta sottile: sotto la rampa invece la parete sporge
    for a, b in (pair for ramp in place["ramps"] for pair in zip(ramp, ramp[1:])):
        off, t = segment(x, z, a[:2], b[:2])
        above = y - (a[2] + (b[2] - a[2]) * t)
        over = smoothstep(-0.9, -0.3, above) * smoothstep(3.6, 2.6, above)
        tight = np.minimum(tight, 9.0 - (9.0 - CRUST) * over * smoothstep(FREE_STAIR + 0.7, FREE_STAIR - 0.2, off))
    for high, low, start, drop in place.get("slides", ()):
        off, t = segment(x, z, high, low)
        above = y - (start - drop * t)
        over = smoothstep(-1.6, -0.9, above) * smoothstep(2.6, 1.6, above)
        tight = np.minimum(tight, 9.0 - (9.0 - 2 * CRUST) * over * smoothstep(FREE_SLIDE + 1.0, FREE_SLIDE - 0.3, off))
    for at, front, wide, deep, *height in place.get("falls", ()):              # dietro l'acqua la parete resta a filo
        over = smoothstep(wide + 0.8, wide, np.abs(x - at)) * smoothstep(deep + 0.8, deep, np.abs(z - front))
        if height:                                                             # solo fra due quote (bocca di una grotta)
            over = over * smoothstep(height[0] - 1.5, height[0], y) * smoothstep(height[1] + 1.5, height[1], y)
        tight = np.minimum(tight, 9.0 - (9.0 - 0.06) * over)
    upright = 1 - smoothstep(0.45, 0.9, up[band])

    # corridoio di chi cammina: niente roccia sopra i sentieri, fino all'altezza della testa
    for line in place["paths"]:
        spots = dense([tuple(p) for p in line], 0.5)
        off, near = cKDTree(spots).query(np.stack([x, z], 1), workers=-1)
        floor = nd.map_coordinates(land, (spots[near][:, ::-1] + half).T, order=1)
        above = y - floor
        over = smoothstep(-0.6, 0.1, above) * smoothstep(3.4, 2.6, above)
        tight = np.minimum(tight, 9.0 - 9.0 * over * smoothstep(CORRIDOR + 0.6, CORRIDOR, off))

    # la pianta delle lastre si piega con la quota: fessure quasi verticali, mai dritte
    bend = noise((len(xs), len(ys), len(zs)), (15, 28, 15), rng)[band]
    fine = noise((len(xs), len(ys), len(zs)), (3, 5, 3), rng)[band]
    warped = np.stack([x + bend * 1.1 + (y - top) * 0.10, z + np.roll(bend, 977) * 0.4 + bend * 0.7], 1)
    push = np.zeros(len(x), np.float32)
    crack = np.zeros(len(x), np.float32)
    shape = place.get("round")
    broad = place.get("broad")
    turf = np.zeros(len(x), np.float32)
    if broad:                                                                    # contrafforti larghi, ognuno rotto in due o tre cenge
        slab, edge, count = cells(warped, box, broad["cell"], rng)
        side = broad["cell"]
        reach = rng.uniform(*place["out"], count)
        push += 0.45 * reach[slab]
        push -= 0.55 * (1 - np.sqrt(np.clip(edge / (side * 0.5), 0, 1)))        # il lastrone ha il petto tondo
        below = (top - y) + 0.35 * bend + rng.uniform(-0.10, 0.10, count)[slab] * (x + z - np.round((x + z) / 6) * 6)
        level = np.zeros(count)
        for n in range(3):                                                       # ogni cengia spinge fuori la roccia che le sta sotto
            level = level + rng.uniform(*broad["step"], count)
            grow = rng.uniform(0.35, 1.0, count) * broad["shelf"]
            under = below - level[slab]
            push += grow[slab] * smoothstep(-0.12, 0.30, under)
            ledge = np.exp(-(np.maximum(under - 0.25, 0) / TURF) ** 2) * smoothstep(-0.30, 0.0, under)
            turf = np.maximum(turf, ledge)
            push += 0.22 * ledge                                                 # la zolla fa da grondaia
        split = 1 - smoothstep(0.05, 0.60, edge)
        push -= split * 0.95 * (1 - 0.6 * turf)
        crack = np.maximum(crack, split * (1 - 0.7 * turf))
        # facce minori dentro il lastrone: lunghe e verticali, poi spaccate di traverso
        chip, edge, chips = cells(warped + (y // 4.1)[:, None] * 0.41, box, broad["chips"], rng)
        push += rng.uniform(-0.22, 0.42, chips)[chip] * (1 - turf)
        split = 1 - smoothstep(0.02, 0.26, edge)
        push -= split * 0.26 * (1 - turf)
        crack = np.maximum(crack, split * 0.7 * (1 - turf))
    elif shape:                                                                    # massi con la pancia, spaccati anche di traverso
        spots = np.stack([warped[:, 0], y + fine * 0.10, warped[:, 1]], 1)
        slab, edge, count = blocks(spots, shape["side"], shape["tall"], rng)
        push += rng.uniform(*place["out"], count)[slab] - shape["bulge"] * (1 - np.sqrt(np.clip(edge / (shape["side"] * 0.55), 0, 1)))
        crack = np.maximum(crack, 1 - smoothstep(0.05, 0.42, edge))
        chip, edge, chips = blocks(spots, shape["chips"], shape["tall"], rng)
        push += rng.uniform(-0.06, 0.16, chips)[chip] - 0.10 * (1 - smoothstep(0.0, 0.16, edge))
        crack = np.maximum(crack, 0.45 * (1 - smoothstep(0.02, 0.14, edge)))
    else:
        slab, edge, count = cells(warped, box, SLABS["cell"], rng)
        ends = rng.uniform(1.0, 15.0, count)[slab]                                   # la lastra si spezza a questa quota sotto il ciglio
        reach = rng.uniform(*place["out"], count)[slab]
        tilt = rng.uniform(-0.25, 0.25, count)[slab] * (x + z - np.round((x + z) / 4) * 4)
        broken = smoothstep(-0.25, 0.25, (top - y) - ends - tilt)
        push += reach * (0.30 + 0.70 * broken)
        split = 1 - smoothstep(0.04, 0.38, edge)
        push -= split * SLABS["crack"]
        crack = np.maximum(crack, split)
        chip, edge, chips = cells(np.stack([warped[:, 0], warped[:, 1]], 1) + (y // 2.6)[:, None] * 0.37, box, CHIPS["cell"], rng)
        push += rng.uniform(*CHIPS["out"], chips)[chip]
        split = 1 - smoothstep(0.02, 0.20, edge)
        push -= split * CHIPS["crack"]
        crack = np.maximum(crack, split * 0.6)
    push = np.maximum(push + fine * 0.10, (0.28 if shape else 0.34) + fine * 0.04)
    lip = np.exp(-((top - y - 0.45) / (0.8 if broad else 0.55)) ** 2)
    push = push * (1 - 0.75 * lip) + lip * ((broad["lip"] if broad else LIP) + 0.30 * bend)
    field = sdf.copy()
    push = np.minimum(push, tight)
    field[band] += push * here * upright
    field -= SINK
    field = nd.gaussian_filter(field, 0.45)

    pos, faces, _, _ = marching_cubes(field, 0.0)
    cell = np.clip(np.round(pos).astype(int), 0, np.array(field.shape) - 1)
    out = nd.map_coordinates(sdf, pos.T, order=1) < 0.08                          # davanti al terreno, non dentro
    if "solid" in place:                                                       # volta e cima del dosso: in piano, ma il terreno non c'e'
        out |= ys[0] + pos[:, 1] * STEP > nd.map_coordinates(ground, pos[:, [0, 2]].T, order=1) + 0.35
    inside = nd.map_coordinates(wall, pos[:, [0, 2]].T, order=1) > 0.02
    keep = (out & inside)[faces].any(1) & inside[faces].all(1)
    faces = faces[keep]
    grad = np.stack([nd.map_coordinates(g, pos.T, order=1) for g in np.gradient(field)], 1)
    nrm = -grad / np.maximum(np.linalg.norm(grad, axis=1, keepdims=True), 1e-6)
    maps = np.zeros((3, *field.shape), np.float32)
    maps[0][band] = rng.random(count)[slab] * 0.7 + rng.random(chips)[chip] * 0.3
    maps[1][band] = crack * here
    maps[2][band] = np.clip(0.5 + 0.5 * bend, 0, 1) * smoothstep(9.0, 0.0, top - y) * 0.75 + lip
    if shape:                                                                    # zolla folta sul ciglio, che cola fra i massi
        maps[2][band] = lip * 1.2 + smoothstep(2.6, 0.2, top - y) * np.clip(0.35 + 0.8 * bend, 0, 1) * 1.1
    if broad:                                                                    # l'erba cola dal ciglio e dalle cenge a lingue disuguali
        hang = smoothstep(0.9 + 1.8 * np.clip(0.5 + bend, 0, 1), 0.1, top - y)
        maps[2][band] = np.maximum(lip, hang) * 1.4 + turf * np.clip(0.9 + 0.8 * bend, 0.2, 1) * 1.4
    tone, cavity, damp = (nd.map_coordinates(m, pos.T, order=1) for m in maps)
    hollow = nd.gaussian_filter(field, 2.5) - field
    cavity = np.clip(cavity * 0.8 + smoothstep(0.05, 0.45, nd.map_coordinates(hollow, pos.T, order=1) * -1) * 0.0
                     + smoothstep(0.05, 0.40, nd.map_coordinates(nd.gaussian_filter(field, 2.5), pos.T, order=1)) * 0.6, 0, 1)
    moss = np.clip(damp * 0.55 + smoothstep(0.35, 0.8, nrm[:, 1]) * 0.9, 0, 1)
    world = np.stack([X0 + pos[:, 0] * STEP, ys[0] + pos[:, 1] * STEP, Z0 + pos[:, 2] * STEP], 1)
    if "shade" in place:                                                       # dentro la grotta la roccia sta in ombra
        cavity = np.maximum(cavity, place["shade"](world[:, 0], world[:, 1], world[:, 2]))
    colour = np.stack([tone, cavity, moss, np.ones_like(tone)], 1).clip(0, 1) * 255

    a, b, c = (world[faces[:, i]] for i in range(3))
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), nrm[faces[:, 0]]) < 0
    faces[flip] = faces[flip][:, ::-1]
    centre = world[faces].mean(1)[:, 2]
    total = 0
    for n in range(math.ceil((Z1 - Z0) / TILE)):
        part = faces[(centre >= Z0 + n * TILE) & (centre < Z0 + (n + 1) * TILE)]
        if len(part) < 50:
            continue
        ids, inverse = np.unique(part, return_inverse=True)
        write_glb(out_dir / f"walls_{name}_{n}.glb", world[ids], nrm[ids], colour[ids], inverse.reshape(-1))
        total += len(part)
    return total


def write_boulders(path, source, spots):
    """Elenco dei massi: [modello, x, y, z, giro in gradi, misura]."""
    rows = ",\n  ".join(json.dumps(s) for s in spots)
    path.write_text('{\n "source": "' + source + ': [modello, x, y, z, giro in gradi, misura]",\n "boulders": [\n  ' + rows + "\n ]\n}\n")
