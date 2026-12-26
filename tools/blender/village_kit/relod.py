"""Ricava il modello leggero (LOD1) di un edificio da quello ricco, e toglie dal ricco le facce che nessuno puo' vedere.

Uso:  python tools/blender/village_kit/relod.py <cartella del pezzo> [...]        (servono numpy, scipy, embreex; non serve Blender)

Perche': build.py costruisce ogni livello da capo, con meno pietre e meno assi. Nel LOD1 le pietre stanno quindi in altri
punti, e al cambio di livello il muro si ridisegna sotto gli occhi. Qui ogni pietra resta dov'e': si accorcia un lato per volta,
sempre quello che cambia meno l'immagine, finche' i triangoli sono quelli del LOD1 che c'era. I vertici rimasti sono vertici del
modello ricco, con il loro colore e la loro texture.

Quanto si vede una faccia lo dicono i raggi: nessuno che esca per almeno ROOM metri = faccia nascosta, si toglie; pochi = fianco
in fondo a una fuga, si semplifica per primo.
"""

import heapq
import json
import math
import os
import struct
import sys
from multiprocessing import Pool

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOM = 1.0  # m liberi davanti a una faccia perche' qualcuno possa guardarla: vale anche per chi e' dentro l'edificio
RAYS = 48
RAYS_LAST = 200  # per le facce che sembrano nascoste: prima di toglierle si guarda meglio
BACKING = 0.04  # m2: le facce nascoste piu' grandi restano nel LOD1, chiudono le fughe quando i fianchi se ne vanno
LEAST_SEEN = 0.06
SHADE, COLOUR, LOST = 1.0, 1.2, 5.0  # peso della luce che cambia, del colore che cambia, della superficie che sparisce
WORTH = 0.05  # il modello ricco si riscrive solo se ne sparisce almeno questa parte
GRASS = 3.0  # l'erba e' fina e chiara contro il muro: si toglie piu' tardi
KEEP = 0.97  # triangoli del LOD1 nuovo rispetto al vecchio
MARK = "relod"  # nei dati del LOD1: triangoli chiesti la prima volta, cosi' rifarlo non lo assottiglia

TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
SHAPES = {"POSITION": "VEC3", "NORMAL": "VEC3", "TEXCOORD_0": "VEC2", "COLOR_0": "VEC4"}


def read(path):
    """Il JSON del .glb e la lista (materiale, triangoli, attributi)."""
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    info = json.loads(data[20 : 20 + size])
    body = data[28 + size :]

    def values(index):
        a = info["accessors"][index]
        view = info["bufferViews"][a["bufferView"]]
        kind, width = TYPES[a["componentType"]], WIDTH[a["type"]]
        assert view.get("byteStride", width * np.dtype(kind).itemsize) == width * np.dtype(kind).itemsize
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(body, kind, a["count"] * width, start).reshape(-1, width)

    parts = []
    for mesh in info["meshes"]:
        for p in mesh["primitives"]:
            assert set(p["attributes"]) == set(SHAPES), f"{path}: attributi {set(p['attributes'])}"
            parts.append((p["material"], values(p["indices"]).reshape(-1, 3).astype(np.int64), {k: values(i) for k, i in p["attributes"].items()}))
    return info, parts


def write(path, info, parts, extras=None):
    info = json.loads(json.dumps(info))
    info["accessors"], info["bufferViews"], body, primitives = [], [], bytearray(), []

    def put(a, kind, target, bounds=False):
        body.extend(b"\0" * (-len(body) % 4))
        info["bufferViews"].append({"buffer": 0, "byteOffset": len(body), "byteLength": a.nbytes, "target": target})
        body.extend(a.tobytes())
        entry = {"bufferView": len(info["bufferViews"]) - 1, "componentType": {"f": 5126, "H": 5123, "I": 5125}[a.dtype.char], "count": a.size // WIDTH[kind], "type": kind}
        if kind == "VEC4":
            entry["normalized"] = True
        if bounds:
            entry.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        info["accessors"].append(entry)
        return len(info["accessors"]) - 1

    for material, t, a in parts:
        if len(t):
            where = {k: put(a[k].astype(np.uint16 if k == "COLOR_0" else np.float32), kind, 34962, k == "POSITION") for k, kind in SHAPES.items()}
            index = put(t.astype(np.uint16 if len(a["POSITION"]) < 65535 else np.uint32).ravel(), "SCALAR", 34963)
            primitives.append({"attributes": where, "indices": index, "material": material})
    name = os.path.basename(path)[:-4]
    info["meshes"] = [{"name": name, "primitives": primitives, **({"extras": extras} if extras else {})}]
    info["nodes"][0]["name"] = name
    body.extend(b"\0" * (-len(body) % 4))
    info["buffers"] = [{"byteLength": len(body)}]
    text = json.dumps(info, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as out:
        out.write(b"glTF" + struct.pack("<III", 2, 28 + len(text) + len(body), len(text)) + b"JSON" + text + struct.pack("<I", len(body)) + b"BIN\0" + body)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1), 1e-12)[..., None]


def cross(corners):
    return np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])


def how_seen(corners):
    """Per ogni triangolo: se si vede da qualche parte, e quanto (0-1) dal lato piu' aperto."""
    scene = rtcore_scene.EmbreeScene()
    TriangleMesh(scene, corners.astype(np.float32))
    n = cross(corners)
    solid = np.linalg.norm(n, axis=1) > 1e-10
    n = unit(n)
    middle = corners.mean(1)
    points = [middle] + [middle + (corners[:, i] - middle) * 0.86 for i in range(3)]
    seen = np.zeros(len(corners), bool)
    free, tried = np.zeros((2, len(corners))), np.zeros((2, len(corners)))
    for rays, count in ((RAYS, True), (RAYS_LAST, False)):
        i = np.arange(rays)
        z = 1 - (2 * i + 1) / rays
        ring = np.sqrt(1 - z * z)
        for p, point in enumerate(points):
            for d in np.stack([ring * np.cos(2.39996 * i), ring * np.sin(2.39996 * i), z], 1):
                k = np.flatnonzero(solid if count and p == 0 else solid & ~seen)
                slope = n[k] @ d
                k, slope = k[abs(slope) > 0.04], slope[abs(slope) > 0.04]
                if not len(k):
                    continue
                start = point[k] + n[k] * (0.0012 * np.sign(slope))[:, None]
                far = scene.run(start.astype(np.float32), np.broadcast_to(d, start.shape).astype(np.float32), query="DISTANCE") >= ROOM
                seen[k[far]] = True
                if count and p == 0:
                    side = (slope < 0).astype(int)
                    tried[side, k] += abs(slope)
                    free[side, k] += abs(slope) * far
    return seen, (free / np.maximum(tried, 1e-6)).max(0)


def _plane(a, b, c):
    ux, uy, uz, vx, vy, vz = b[0] - a[0], b[1] - a[1], b[2] - a[2], c[0] - a[0], c[1] - a[1], c[2] - a[2]
    x, y, z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    size = math.sqrt(x * x + y * y + z * z)
    return (x / size, y / size, z / size, size / 2) if size > 1e-12 else (0.0, 0.0, 0.0, 0.0)


def shorten(job):
    """Un'isola (una pietra, un'asse): porta un vertice su un vicino, dal lato che si nota meno. Si ferma dopo `most` mosse, o a
    isola finita se e' None. Rende il costo e le facce tolte di ogni mossa, poi le facce rimaste, le loro uv e da dove vengono."""
    place, tint, faces, uvs, shown, most = job
    faces, uvs = [list(f) for f in faces], [list(u) for u in uvs]
    at = [set() for _ in place]
    for i, f in enumerate(faces):
        for v in f:
            at[v].add(i)
    planes = [_plane(*(place[v] for v in f)) for f in faces]
    debt, version, heap, story, worst = [0.0] * len(place), [0] * len(place), [], [], 0.0

    def price(u, v):
        both = at[u] & at[v]
        if not both:
            return None
        moves = {uvs[i][faces[i].index(u)]: uvs[i][faces[i].index(v)] for i in both}
        colour = sum(abs(a - b) for a, b in zip(tint[u], tint[v])) / 9
        cost = lost = 0.0
        for i in at[u]:
            old = planes[i]
            if i in both:
                lost += old[3] * shown[i]
                continue
            k = faces[i].index(u)
            if uvs[i][k] not in moves:
                return None
            corners = [place[w] for w in faces[i]]
            corners[k] = place[v]
            new = _plane(*corners)
            turn = old[0] * new[0] + old[1] * new[1] + old[2] * new[2]
            if new[3] and turn < 0.25 and old[3] > 1e-9:
                return None
            shade = math.sqrt(max(0.0, 1 - turn * turn)) if turn > 0 else 1.0
            cost += max(old[3], new[3]) * shown[i] * (SHADE * shade + COLOUR * colour)
            lost += (old[3] - new[3]) * shown[i]
        return cost + LOST * (lost if lost > 0 else -lost * 0.3), moves

    def around(u):
        return {w for i in at[u] for w in faces[i]} - {u}

    def offer(u, v):
        found = price(u, v)
        if found:
            heapq.heappush(heap, (found[0] + debt[u], u, v, version[u], version[v]))

    for u in range(len(place)):
        for v in sorted(around(u)):
            offer(u, v)
    while heap and (most is None or len(story) < most):
        cost, u, v, vu, vv = heapq.heappop(heap)
        if version[u] != vu or version[v] != vv:
            continue
        found = price(u, v)
        if not found:
            continue
        both = at[u] & at[v]
        for i in both:
            for w in faces[i]:
                at[w].discard(i)
        for i in at[u]:
            k = faces[i].index(u)
            faces[i][k], uvs[i][k] = v, found[1][uvs[i][k]]
            planes[i] = _plane(*(place[w] for w in faces[i]))
            at[v].add(i)
        at[u] = set()
        version[u] += 1
        debt[v] += cost
        worst = max(worst, cost)
        story.append((worst, len(both)))
        ring = {v} | around(v)
        for w in ring:
            version[w] += 1
        for w in sorted(ring):
            for x in sorted(around(w)):
                offer(w, x)
                if x not in ring:
                    offer(x, w)
    left = [i for i, f in enumerate(faces) if all(i in at[w] for w in f)]
    return story, [faces[i] for i in left], [uvs[i] for i in left], left


def simplify(place, tint, faces, uvs, shown, late, goal, pool):
    """Rende (facce, uv, faccia d'origine): circa `goal` triangoli, tolti dove si nota meno in tutto il pezzo."""
    links = np.concatenate([faces[:, :2], faces[:, 1:]])
    label = connected_components(coo_matrix((np.ones(len(links)), links.T), shape=(len(place),) * 2), directed=False)[1][faces[:, 0]]
    order = np.argsort(label, kind="stable")
    jobs, homes = [], []
    for group in np.split(order, np.flatnonzero(np.diff(label[order])) + 1):
        used, local = np.unique(faces[group], return_inverse=True)
        corners = [[tuple(q) for q in f] for f in np.round(uvs[group], 5).tolist()]
        jobs.append((place[used].tolist(), tint[used].tolist(), local.reshape(-1, 3).tolist(), corners, shown[group].tolist()))
        homes.append((group, used))
    stories = [[(c * late[g[0]], k) for c, k in s[0]] for s, (g, _) in zip(pool.map(shorten, [(*j, None) for j in jobs], chunksize=64), homes)]
    moves = np.array(sorted(m for s in stories for m in s))
    limit = moves[min(len(moves) - 1, np.searchsorted(np.cumsum(moves[:, 1]), max(0, len(faces) - goal))), 0]
    done = pool.map(shorten, [(*j, sum(c < limit for c, _ in s)) for j, s in zip(jobs, stories)], chunksize=64)
    kept = [(used[np.array(f)], np.array(u), group[np.array(l)]) for (_, f, u, l), (group, used) in zip(done, homes) if f]
    return [np.concatenate(x) for x in zip(*kept)]


def lighter(info, parts, seen, shown, goal, pool):
    """Le parti del LOD1."""
    corners = np.concatenate([a["POSITION"][t] for _, t, a in parts]).astype(float)
    wanted = seen | (np.linalg.norm(cross(corners), axis=1) / 2 > BACKING)
    place, tint, faces, uvs, soft, kind, shows, late, start, base = [], [], [], [], [], [], [], [], 0, 0
    for material, t, a in parts:
        mine = slice(start, start + len(t))
        start += len(t)
        key = np.concatenate([np.round(a["POSITION"] * 2e4).astype(np.int64), a["COLOR_0"][:, :3].astype(np.int64) // 4], 1)
        _, first, weld = np.unique(key, axis=0, return_index=True, return_inverse=True)
        w = weld.ravel()[t]
        ok = wanted[mine] & (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])
        flat = unit(cross(corners[mine][ok]))
        place.append(a["POSITION"][first])
        tint.append(a["COLOR_0"][first])
        faces.append(w[ok] + base)
        uvs.append(a["TEXCOORD_0"][t[ok]])
        soft.append(np.einsum("fck,fk->fc", a["NORMAL"][t[ok]], flat).min(1) < 0.9995)
        kind.append(np.full(ok.sum(), material))
        shows.append(np.clip(shown[mine][ok], LEAST_SEEN, 1))
        late.append(np.full(ok.sum(), GRASS if "Grass" in info["materials"][material]["name"] else 1.0))
        base += len(first)
    place, tint, faces, uvs, soft, kind, shows, late = map(np.concatenate, (place, tint, faces, uvs, soft, kind, shows, late))
    place = place.astype(float)
    f, u, origin = simplify(place, tint[:, :3] / 65535.0, faces, uvs, shows, late, goal, pool)
    soft, kind = soft[origin], kind[origin]
    weight = cross(place[f])
    normal = np.repeat(unit(weight)[:, None], 3, 1)
    mean = np.zeros_like(place)
    for c in range(3):
        np.add.at(mean, f[soft, c], weight[soft])
    normal[soft] = unit(mean[f[soft]])
    made = []
    for material, _, _ in parts:
        m = kind == material
        rows = np.concatenate([place[f[m]].reshape(-1, 3), normal[m].reshape(-1, 3), u[m].reshape(-1, 2), tint[f[m]].reshape(-1, 4)], 1)
        if len(rows):
            _, first, back = np.unique(np.round(rows * ([1e4] * 3 + [1e3] * 3 + [1e5] * 2 + [1] * 4)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
            r = rows[first]
            made.append((material, back.reshape(-1, 3), {"POSITION": r[:, :3], "NORMAL": r[:, 3:6], "TEXCOORD_0": r[:, 6:8], "COLOR_0": r[:, 8:]}))
    return made


def lean(parts, seen):
    """Le stesse parti senza le facce nascoste: ogni vertice rimasto e' identico a prima."""
    made, start = [], 0
    for material, t, a in parts:
        t, start = t[seen[start : start + len(t)]], start + len(t)
        used, back = np.unique(t, return_inverse=True)
        made.append((material, back.reshape(-1, 3), {k: v[used] for k, v in a.items()}))
    return made


def relod(folder, pool):
    name = os.path.basename(os.path.normpath(folder))
    rich, light = f"{folder}/{name}.glb", f"{folder}/{name}_LOD1.glb"
    info, parts = read(rich)
    before, old = read(light)
    count = lambda parts: sum(len(t) for _, t, _ in parts)
    goal = before["meshes"][0].get("extras", {}).get(MARK) or int(count(old) * KEEP)
    seen, shown = how_seen(np.concatenate([a["POSITION"][t] for _, t, a in parts]).astype(float))
    made, slim = lighter(info, parts, seen, shown, goal, pool), lean(parts, seen)
    write(light, info, made, {MARK: goal})
    if count(slim) < count(parts) * (1 - WORTH):
        write(rich, info, slim)
    else:
        slim = parts
    print(f"{name}: ricco {count(parts)} -> {count(slim)}, leggero {count(old)} -> {count(made)} triangoli", flush=True)


if __name__ == "__main__":
    with Pool() as workers:
        for piece in sys.argv[1:]:
            relod(piece, workers)
