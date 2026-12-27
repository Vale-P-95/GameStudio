"""Pareti scolpite dei Narrows: i gradoni del porto, le due rupi dello stretto, la costa a sud e la riva sopravvento
(concept `09-narrows-porto.jpg`).

Uso:  python3 gen_rock.py [luogo ...] [boulders] [cave]        (dopo gen_layout.py; richiede numpy, scipy, scikit-image)
Scrive assets/art/3d/environments/narrows/narrows_rock_walls/ e src/levels/narrows/data/narrows_boulders.json.
"""
import math
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

import gen_porto as porto
import gen_strait as g
import gen_terraces as terraces
from gen_harbour import HOMES, dense
from gen_strait import H_MAX, H_MIN, HALF, N, SEED
from gen_layout import HERE, PATHS, at

sys.path.append(str(HERE.parent))
import rock_sculpt as rock  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/narrows/narrows_rock_walls"
DATA = HERE.parents[2] / "src/levels/narrows/data/narrows_boulders.json"
YARD = (39.9, 50.2, 48.1, 58.7)                       # lastricato dell'argano (coast_winch_terrace)
ROCKS = 6
# la grotta di Scilla: bocca nella rupe est sopra g.CAVE (asse z), soglia, mezza larghezza, imposta e freccia dell'arco (m)
MOUTH = dict(z=g.CAVE[1], floor=22.0, wide=5.6, spring=26.6, rise=6.8)
CAVE_STEP = 0.2
BROAD = dict(cell=3.7, chips=1.5, step=(1.9, 4.2), lip=0.95, shelf=0.75)      # lastroni e cenge d'erba della tavola 09
LIGHTER = dict(harbour=0.42)                    # parte dei triangoli che resta: il porto nuovo ha piu' pareti di quello di prima


def places():
    """Luoghi da scolpire e che cosa lasciare libero in ognuno."""
    lines = lambda *names: [PATHS[k]["pts"] for k in names]
    stairs = [*porto.STAIRS, *terraces.STAIRS]
    return dict(
        harbour=dict(box=(28.0, 88.0, -102.0, 70.0), out=(0.5, 2.0), broad=BROAD, falls=[(33.2, 1.2, 1.6, 2.6, 8.0, 14.0)], ramps=[*stairs, *porto.BRIDGES], paths=lines("harbour_stairs", "headland", "north_beach", "north_walk", "quay_north", "pink_house", "hut_lane", "spur_bridge", "sail_terrace")),
        lee=dict(box=(12.0, 66.0, -250.0, -98.0), out=(0.6, 2.8), ramps=[], paths=lines("north_walk"),
                 falls=[(29.0, MOUTH["z"], 6.5, 6.6, 21.0, 33.5)]),      # dentro la grotta la parete resta a filo
        south=dict(box=(38.0, 128.0, 66.0, 250.0), out=(0.5, 2.4), ramps=[], paths=lines("south_road")),
        windward=dict(box=(-104.0, -30.0, -96.0, 116.0), out=(0.5, 2.2), ramps=stairs, paths=lines("windward")),
        west=dict(box=(-66.0, -14.0, -250.0, -92.0), out=(0.6, 2.8), ramps=[], paths=lines("windward")),
        terraces=dict(box=(88.0, 156.0, -50.0, 34.0), out=(0.5, 1.8), ramps=stairs, paths=lines(*terraces.PATHS)),
    )


def lighter(name, sculpt, keep):
    """Scolpisce con `sculpt` e tiene la parte `keep` dei triangoli: le facce quasi piane si fondono, normali e colori restano
    quelli del vertice piu' vicino. Si alleggerisce la parete intera, poi si taglia nei tratti: niente fessure fra l'uno e l'altro."""
    import bpy

    tiles, write = [], rock.write_glb
    rock.write_glb = lambda path, *mesh: tiles.append((path, *mesh))
    try:
        sculpt()
    finally:
        rock.write_glb = write
    starts = np.cumsum([0, *[len(t[1]) for t in tiles]])
    pos, nrm, col = (np.concatenate([t[k] for t in tiles]) for k in (1, 2, 3))
    faces = np.concatenate([np.asarray(t[4]).reshape(-1, 3) + a for t, a in zip(tiles, starts)])
    _, first, same = np.unique(np.round(pos, 4), axis=0, return_index=True, return_inverse=True)
    pos, nrm, col, faces = pos[first], nrm[first], col[first], same.reshape(-1)[faces]
    # facce schiacciate o doppie mandano Decimate in un giro senza fine
    faces = faces[(np.diff(np.sort(faces, 1), axis=1) > 0).all(1)]
    area = np.linalg.norm(np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]]), axis=1)
    faces = faces[area > 1e-6]
    faces = faces[np.sort(np.unique(np.sort(faces, 1), axis=0, return_index=True)[1])]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pos.tolist(), [], faces.tolist())
    mesh.validate()
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.modifiers.new("lighter", "DECIMATE").ratio = keep
    out = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out.calc_loop_triangles()
    spots, tris = np.empty(len(out.vertices) * 3, np.float32), np.empty(len(out.loop_triangles) * 3, np.int32)
    out.vertices.foreach_get("co", spots)
    out.loop_triangles.foreach_get("vertices", tris)
    spots, tris = spots.reshape(-1, 3), tris.reshape(-1, 3)
    near = cKDTree(pos).query(spots, workers=-1)[1]
    row = np.floor((spots[tris].mean(1)[:, 2] - places()[name]["box"][2]) / rock.TILE).astype(int)
    for n in np.unique(row):
        ids, inverse = np.unique(tris[row == n], return_inverse=True)
        write(OUT / f"walls_{name}_{n}.glb", spots[ids], nrm[near[ids]], col[near[ids]], inverse.reshape(-1))
    return len(tris)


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


def cave(land):
    """La grotta di Scilla: un contrafforte spaccato a lastre che sporge dalla rupe, con arco irregolare, mensola, denti di
    roccia e il fondo che sfuma nel nero (canale A del colore: 1 alla luce, 0 nel buio)."""
    rng = np.random.default_rng(SEED + 7)
    zc, floor, wide, spring, rise = (MOUTH[k] for k in ("z", "floor", "wide", "spring", "rise"))
    xs, ys, zs = np.arange(18.5, 36.0, CAVE_STEP), np.arange(15.0, 40.5, CAVE_STEP), np.arange(zc - 12.5, zc + 12.5, CAVE_STEP)
    x, y, z = (a.astype(np.float32) for a in np.meshgrid(xs, ys, zs, indexing="ij"))
    yy, zz = y[0], z[0]
    dz = zz - zc
    # la x della rupe a ogni quota e z
    fx = np.arange(14.0, 48.0, 0.1)
    gx, gz = np.meshgrid(fx, zs, indexing="ij")
    hs = np.maximum.accumulate(nd.map_coordinates(land, [gz + HALF, gx + HALF], order=1), axis=0)
    surf = np.stack([np.interp(ys, hs[:, k] + 1e-4 * np.arange(len(fx)), fx) for k in range(len(zs))], 1).astype(np.float32)
    surf = nd.gaussian_filter(surf, 2.0)

    def soft(scale, amp):
        return rock.noise((len(ys), len(zs), 1), (scale, scale, 1), rng)[..., 0] * amp

    pts = np.stack([(zz + soft(9, 0.5)).ravel(), (yy * 0.55 + soft(9, 0.5)).ravel()], 1)      # lastre alte e strette
    slab, edge, count = rock.cells(pts, (zc - 13, zc + 13, 8, 23), 2.0, rng)
    slab, edge = slab.reshape(yy.shape), edge.reshape(yy.shape)
    out = rng.uniform(-0.8, 0.9, count).astype(np.float32)[slab]
    split = 1 - rock.smoothstep(0.04, 0.36, edge)
    chip, edge2, chips = rock.cells(pts * [1.0, 1.4], (zc - 13, zc + 13, 11, 33), 0.9, rng)
    out += rng.uniform(-0.18, 0.28, chips).astype(np.float32)[chip.reshape(yy.shape)] - split * 0.55

    # la bocca: piedritti storti e arco spezzato
    jag = soft(8, 0.75) + soft(3, 0.22)
    lean = dz - 0.09 * (yy - spring)
    arch = wide * (1 - np.hypot(lean / wide, np.maximum(yy - spring, 0) / rise))
    mouth = np.minimum(arch + jag, yy - floor)
    env = 1 - np.hypot(dz / 11.0, (yy - 28.0) / 11.5) + soft(10, 0.09)
    face = 23.4 + 0.34 * (yy - 27.0) - out
    brow = np.exp(-((yy - (spring + rise + 1.3) + 0.04 * dz * dz) / 1.3) ** 2)                     # il ciglio sporge sopra l'arco
    face -= 1.6 * brow
    face -= 0.9 * np.exp(-((np.abs(dz) - wide - 1.4) / 1.1) ** 2)                                # due spalle ai lati
    grow = rock.smoothstep(0.0, 0.42, env)
    front = surf + 0.6 - np.maximum(surf + 0.6 - face, 0) * grow
    back = surf - 0.5
    body = np.minimum(np.minimum(x - front[None], surf[None] + 1.4 - x), env[None] * 9.0)
    grain = rock.noise(x.shape, (4, 7, 4), rng) * 0.11
    body += grain
    body = np.minimum(body, -np.minimum(mouth[None] + grain * 2, back[None] - x + 0.8 * grain))

    # la mensola: labbro frastagliato che sporge oltre la bocca, pancia rastremata
    lip = 20.6 + np.abs(dz) ** 2 * 0.07 + rock.noise(x.shape, (30, 30, 6), rng) * 0.55
    under = floor - 1.0 - np.clip(x - 20.6, 0, 6) * 0.55 + 0.05 * dz[None] ** 2
    ledge = np.minimum.reduce([x - lip, surf[None] + 0.6 - x, np.broadcast_to(6.6 - np.abs(dz), x.shape), floor + grain - y, y - under + grain * 3])
    field = np.maximum(body, ledge)

    # denti di roccia: (scarto in z, lunghezza, raggio, arretramento)
    fangs = np.zeros(x.shape, bool)

    def fang(cz, root, length, radius, cx, down):
        nonlocal field
        t = (root - y) * down / length
        d = radius * np.clip(1 - t, 0, 1) ** 0.85 - np.hypot(x - cx - 0.25 * t * t, z - cz)
        d = np.minimum.reduce([d, (t + 0.45) * length, (1 - t) * length]) + grain * 0.35
        fangs[:] |= (d > field) & (d > -0.3) & (t > 0.05)
        field = np.maximum(field, d)

    for off, length, radius, deep in ((-4.3, 2.0, 0.62, 0.7), (-3.0, 3.1, 0.66, 0.9), (-1.9, 1.3, 0.42, 0.5), (-0.6, 2.3, 0.55, 1.2),
                                      (0.8, 3.5, 0.72, 0.8), (2.0, 1.5, 0.45, 0.6), (3.1, 2.7, 0.62, 1.1), (4.4, 1.6, 0.5, 0.7)):
        root = spring + rise * math.sqrt(max(1 - (off / wide) ** 2, 0)) + 0.6
        cx = float(23.4 + 0.34 * (root - 27.0) - 0.6 + deep)
        fang(zc + off, root, length + 0.6, radius, cx, 1.0)
    for off, length, radius in ((-5.2, 2.2, 0.62), (-4.0, 1.2, 0.42), (4.1, 1.5, 0.48), (5.3, 2.4, 0.66)):     # quelli che salgono dalla soglia
        fang(zc + off, floor - 0.2, length, radius, float(np.interp(zc + off, zs, np.full(len(zs), 21.9))), -1.0)

    field = nd.gaussian_filter(field.astype(np.float32), 0.6)
    pos, faces, _, _ = marching_cubes(field, 0.0)
    grad = np.stack([nd.map_coordinates(a, pos.T, order=1) for a in np.gradient(field)], 1)
    nrm = -grad / np.maximum(np.linalg.norm(grad, axis=1, keepdims=True), 1e-6)
    world = pos * CAVE_STEP + [xs[0], ys[0], zs[0]]
    flat = pos[:, [1, 2]].T

    def on(plane):
        return nd.map_coordinates(plane, flat, order=1)

    wx, wy, wz = world.T
    seen = wx < on(surf) + 0.9                                                  # quel che sta sotto il terreno non serve
    faces = faces[seen[faces].any(1)]
    tooth = nd.map_coordinates(fangs.astype(np.float32), pos.T, order=1)
    tone = (rng.uniform(0.2, 0.75, count)[slab].astype(np.float32))
    tone = np.clip(on(tone) + 0.45 * tooth, 0, 1)
    crack = np.clip(on(split.astype(np.float32)) * (1 - tooth), 0, 1)
    # colature d'acqua: righe verticali sotto la soglia, sotto il ciglio e lungo le spalle
    drip = rock.noise((len(zs), len(ys), 1), (3, 45, 1), rng)[..., 0].T.astype(np.float32)
    wet = rock.smoothstep(0.1, 0.9, on(drip)) * rock.smoothstep(spring + rise + 3.0, floor - 0.5, wy) * (1 - tooth)
    moss = np.clip(rock.smoothstep(0.55, 0.9, nrm[:, 1]) * 0.55 + wet * rock.smoothstep(floor + 0.5, floor - 2.5, wy) * 0.5, 0, 1) * (1 - tooth)
    # il buio: cresce entrando nella bocca
    inner = rock.smoothstep(-0.9, 0.2, on(mouth.astype(np.float32)))
    deep = rock.smoothstep(0.0, 2.6, wx - (23.4 + 0.34 * (wy - 27.0)))
    light = (1 - inner * deep * (1 - 0.6 * tooth)) * (1 - 0.55 * wet)
    light *= 1 - 0.55 * np.exp(-((on(mouth.astype(np.float32)) + 0.7) / 0.5) ** 2) * (wy > floor + 0.5) * 0.6
    colour = np.stack([tone, crack, moss, light], 1).clip(0, 1) * 255

    a, b, c = (world[faces[:, i]] for i in range(3))
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), nrm[faces[:, 0]]) < 0
    faces[flip] = faces[flip][:, ::-1]
    ids, inverse = np.unique(faces, return_inverse=True)
    rock.write_glb(OUT / "scylla_cave.glb", world[ids], nrm[ids], colour[ids], inverse.reshape(-1))
    return len(faces)


def main():
    raw = np.fromfile(HERE / "narrows_height.r16", "<u2").reshape(N, N)
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or [*places(), "boulders", "cave"]
    for name, place in places().items():
        if name in wanted:
            for old in OUT.glob(f"walls_{name}_*.glb"):
                old.unlink()
            sculpt = lambda: rock.sculpt(name, place, land, HALF, OUT, SEED)
            print("ok:", name, lighter(name, sculpt, LIGHTER[name]) if name in LIGHTER else sculpt(), "triangoli")
    if "cave" in wanted:
        print("ok: grotta di Scilla", cave(land), "triangoli")
    if "boulders" in wanted:
        rng = np.random.default_rng(SEED)
        for n in range(ROCKS):
            rock.write_glb(OUT / f"boulder_{n}.glb", *rock.boulder(rng))
        bare = (porto.SANDY, YARD)
        spots = [b for b in boulders(land) if not any(x0 < b[1] < x1 and z0 < b[3] < z1 for x0, z0, x1, z1 in bare)]      # si tolgono dopo la semina, cosi' gli altri restano dove sono
        rock.write_boulders(DATA, "gen_rock.py", spots)
        print("ok:", len(spots), "massi")


if __name__ == "__main__":
    main()
