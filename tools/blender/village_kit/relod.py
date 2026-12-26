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
import pop_check
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SHEETS = 10  # fogli di spalle che un raggio attraversa al massimo
ROOM = 1.0  # m liberi davanti a una faccia perche' qualcuno possa guardarla: vale anche per chi e' dentro l'edificio
RAYS = 48
RAYS_LAST = 100  # per le facce che sembrano nascoste: prima di toglierle si guarda meglio
BACKING = 0.04  # m2: le facce nascoste piu' grandi restano nel LOD1, chiudono le fughe quando i fianchi se ne vanno
LEAST_SEEN = 0.06
SHADE, COLOUR, LOST = 1.0, 1.2, 5.0  # peso della luce che cambia, del colore che cambia, della superficie che sparisce
WORTH = 0.05  # il modello ricco si riscrive solo se ne sparisce almeno questa parte
RISE = 1.0  # quanto pesa una faccia coperta che sale
OVER = 0.03  # m: di tanto sbuca del tutto
WHOLE = 8.0  # una scandola, un'asse o un vetro restano rettangoli interi finche' si puo': mezzi, il tetto sembra una sega
GRASS = 3.0  # l'erba e' fina e chiara contro il muro: si toglie piu' tardi
GREENS = (2.0, 5.0)  # lo stesso per le foglie d'edera e il muschio: si provano tutti e due
GREENEST = 15.0  # e poi questo, se resta solo il verde da sistemare
LEAF, PALM, FRUIT = 0.9, 0.25, 0.4  # m: fin dove un'isola puo' essere una foglia, un filo, un ciuffo
ONE_WAY, THIN, LIVELY = 0.7, 0.012, 0.45  # quanto guarda da una parte sola; volume diviso superficie^1,5; saturazione
AROUND, STANDS_OUT = 1.5, 8.0  # m; peso del contrasto con cio' che sta intorno
CLUMP = 0.5  # m: le foglie sparite le coprono quelle dello stesso ciuffo
GROW = 2.0  # e non crescono oltre
ODD = 0.05  # m: tra le foglie di un mucchietto ne resta una di misura normale, anche se sta un poco fuori dal mezzo
GATHER = 3  # di quanti tagli, tra i migliori, si prova anche a rifare le foglie a mucchietti
SPIKE = 8  # triangoli: fin qui un'isola puo' essere un filo o una foglia, da ridurre a uno solo
TUFTY = 0.8  # se cosi' i triangoli scendono sotto questa parte il pezzo e' fatto di fili, e si prova anche questa strada
GROW_FAR = 4.0  # nei pezzi quasi tutti di foglie, da lontano, si prova anche con foglie piu' grandi: la chioma resta piena
HEAVY = 6_000_000  # byte: da qui in su un pezzo usa tutti i processori
FAR = 30.0  # m: oltre, i particolari fini si confondono
CALM = 4.0  # sotto le soglie, ma se tutte e quattro le misure sono vicine al limite si concedono altri triangoli
CALM_NEAR = 1.5  # il primo cambio avviene vicino, e poche copie lo mostrano: qui si chiede di piu'
FINE = 0.5  # sotto questo un cambio non si nota: il file non si tocca
BETTER = 0.85  # il file si riscrive solo se il cambio si nota almeno questo tanto meno
ROOMS = (1.0, 1.0, 1.25, 1.6, 2.0, 2.3, 3.0, 4.0)  # triangoli rispetto al modello di prima: se il cambio si nota ancora se ne concedono di piu'
EXTRA, SMALL = 8000, 1000  # non oltre tanti triangoli in piu'; e piu' del doppio solo a chi ne aveva meno di `SMALL`
CRUMBS = 2  # quante volte piu' isole fa il colore: da qui in su una roccia e' dipinta faccia per faccia
TINY = (150, 300, 600, 1200, 2400, 3400, 4800)  # chi aveva pochissimi triangoli prova anche con tanti cosi'
FEW, EXTRA_FEW = 3, 10000  # i pezzi in poche copie possono averne di piu'
LANDMARKS = {"castle_keep": 26000, "forest_log_giant": 6000, "mountain_bamboo_a": 2200, "mountain_bamboo_b": 2200, "mountain_bamboo_c": 3500, "cave_cliff": 26000, "marsh_bell_tower": 16000}  # si vedono da tutta la terra e ci si cammina intorno
# Ciuffi e cespugli a centinaia: quanti triangoli in piu' servono perche' da lontano non cambino, oltre il tetto delle copie.
TUFTS = {"mountain_undergrowth_a": 1000, "mountain_undergrowth_b": 1300, "feather_grass_a": 800, "feather_grass_b": 400, "wheat_clump_a": 1800, "wheat_clump_b": 1800, "sage_bush": 1500, "red_bush": 900, "orchard_fruit": 4000}
LANDMARKS |= TUFTS
NEAR_ONES = 8  # delle copie della terra, una su tante sta abbastanza vicina da mostrare il primo modello leggero
EXTRA_ALL = 160000  # e non oltre tanti contando tutte le copie della terra: di solito ne sta in vista un terzo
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
            assert set(SHAPES) - {"TEXCOORD_0"} <= set(p["attributes"]) <= set(SHAPES), f"attributi {set(p['attributes'])}"
            a = {k: values(i) for k, i in p["attributes"].items()}
            a.setdefault("TEXCOORD_0", np.zeros((len(a["POSITION"]), 2), np.float32))
            if a["COLOR_0"].dtype == np.uint8:
                a["COLOR_0"] = a["COLOR_0"].astype(np.uint16) * 257
            parts.append((p["material"], values(p["indices"]).reshape(-1, 3).astype(np.int64), a))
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


def free_way(scene, start, d, normal, both):
    """Quali raggi vanno lontano. Un foglio a una sola faccia girato di spalle a chi guarda (il raggio va verso di lui) non
    si disegna: il raggio lo attraversa. Senza questo il dritto di teli e corde, che ha appena dietro un foglio gemello, sembra coperto."""
    start, left, far, live = start.copy(), np.full(len(start), ROOM), np.zeros(len(start), bool), np.arange(len(start))
    for _ in range(SHEETS):
        hit = scene.run(start[live].astype(np.float32), np.broadcast_to(d, (len(live), 3)).astype(np.float32), output=1)
        face, way = hit["primID"], hit["tfar"].astype(float) + 0.0002
        out = (face < 0) | (way >= left[live])
        far[live[out]] = True
        on = ~out
        on[on] = (normal[face[on]] @ d < 0) & ~both[face[on]]
        live, way = live[on], way[on]
        if not len(live):
            break
        start[live] += d * way[:, None]
        left[live] -= way
    return far


def how_seen(corners, both):
    """Per ogni triangolo: se si vede da qualche parte, e quanto (0-1). Dove `both` e' falso il rovescio non si disegna e non conta."""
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
                ok = (abs(slope) > 0.04) & ((slope > 0) | both[k])
                k, slope = k[ok], slope[ok]
                if not len(k):
                    continue
                start = point[k] + n[k] * (0.0012 * np.sign(slope))[:, None]
                far = free_way(scene, start, d, n, both)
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
    """Un'isola (una pietra, un'asse): porta un vertice su un vicino, dal lato che si nota meno, fino a isola finita. Rende ogni
    mossa: costo, facce tolte, vertice che si sposta e quello su cui va."""
    place, tint, faces, uvs, shown, whole = job
    alive = len(faces)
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
        moves = {uvs[i][faces[i].index(u)]: uvs[i][faces[i].index(v)] for i in sorted(both)}
        colour = sum(abs(a - b) for a, b in zip(tint[u], tint[v])) / 9
        cost = lost = 0.0
        step = [b - a for a, b in zip(place[u], place[v])]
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
            # Una faccia coperta che si alza (il sottotetto curvo che si appiattisce) sbuca da cio' che la copre.
            rise = old[0] * step[0] + old[1] * step[1] + old[2] * step[2]
            if rise > 0.002 and shown[i] < 1:
                cost += old[3] * (1 - shown[i]) * RISE * min(1.0, rise / OVER)
            lost += (old[3] - new[3]) * shown[i]
        # Un bordo che si sposta apre una fessura da una parte e copre qualcosa dall'altra: si paga tutta la superficie che spazza.
        swept = 0.0
        for w in rim(u):
            if w != v:
                swept += _plane(place[u], place[w], place[v])[3] * max(shown[i] for i in at[u] & at[w])
        cost += LOST * max(swept, lost, -lost * 0.3)
        return cost * (WHOLE if whole and alive <= 2 else 1), moves

    def rim(u):
        """I vicini di u lungo un bordo aperto."""
        count = {}
        for i in at[u]:
            for w in faces[i]:
                count[w] = count.get(w, 0) + 1
        return [w for w, n in count.items() if n == 1 and w != u]

    def around(u):
        return {w for i in at[u] for w in faces[i]} - {u}

    def offer(u, v):
        found = price(u, v)
        if found:
            heapq.heappush(heap, (found[0] + debt[u], u, v, version[u], version[v]))

    for u in range(len(place)):
        for v in sorted(around(u)):
            offer(u, v)
    while heap:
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
        story.append((worst, len(both), u, v))
        alive -= len(both)
        ring = {v} | around(v)
        for w in ring:
            version[w] += 1
        for w in sorted(ring):
            for x in sorted(around(w)):
                offer(w, x)
                if x not in ring:
                    offer(x, w)
    # O intera o sparita: le ultime mosse di una scandola valgono come una sola.
    if whole and story:
        left, last = len(faces), story[-1][0]
        for k, (_, gone, u, v) in enumerate(story):
            left -= gone
            if left < 2:
                story[k] = (last, gone, u, v)
    return story


def replay(faces, uvs, moves):
    """Rifa' le prime mosse di `shorten` su un'isola. Rende le facce rimaste, le loro uv e da dove vengono."""
    faces, uvs = {i: list(f) for i, f in enumerate(faces)}, [list(u) for u in uvs]
    at = {}
    for i, f in faces.items():
        for w in f:
            at.setdefault(w, set()).add(i)
    for _, _, u, v in moves:
        both = at[u] & at[v]
        new = {uvs[i][faces[i].index(u)]: uvs[i][faces[i].index(v)] for i in sorted(both)}
        for i in both:
            for w in faces.pop(i):
                at[w].discard(i)
        for i in at.pop(u):
            k = faces[i].index(u)
            faces[i][k], uvs[i][k] = v, new[uvs[i][k]]
            at[v].add(i)
    return list(faces.values()), [uvs[i] for i in faces], list(faces)


def islands(faces, points):
    """Il numero dell'isola (una pietra, una foglia) di ogni faccia, da zero senza buchi."""
    links = np.concatenate([faces[:, :2], faces[:, 1:]])
    label = connected_components(coo_matrix((np.ones(len(links)), links.T), shape=(points,) * 2), directed=False)[1][faces[:, 0]]
    return np.unique(label, return_inverse=True)[1].ravel()


def leaves(place, tint, faces, label):
    """Le isole piccole fatte di una sfoglia: foglie, fili d'erba, ciuffi di muschio, petali. Guardano da una parte sola, o hanno
    dritto e rovescio senza niente in mezzo; quelle piu' grandi di un palmo devono anche avere un colore vivo (le scaglie di
    pietra no). Anche i frutti e i fiori, piccoli e di colore vivo, contano come foglie."""
    count = label.max() + 1
    low, high = np.full((count, 3), np.inf), np.full((count, 3), -np.inf)
    for c in range(3):
        np.minimum.at(low, label, place[faces[:, c]])
        np.maximum.at(high, label, place[faces[:, c]])
    size = np.linalg.norm(high - low, axis=1)
    corners = place[faces] - ((low + high) / 2)[label][:, None]
    n = cross(corners) / 2
    area = np.maximum(np.bincount(label, np.linalg.norm(n, axis=1), count), 1e-12)
    facing = np.linalg.norm(np.stack([np.bincount(label, n[:, k], count) for k in range(3)], 1), axis=1) / area
    volume = abs(np.bincount(label, np.einsum("ij,ij->i", corners[:, 0], n) / 3, count))
    colour = np.stack([np.bincount(label, tint[faces].mean(1)[:, k], count) for k in range(3)], 1)
    lively = 1 - colour.min(1) / np.maximum(colour.max(1), 1e-9) > LIVELY
    sheet = (facing > ONE_WAY) | (volume < THIN * area**1.5)
    return (size < LEAF) & sheet & (lively | (size < PALM)) | (size < FRUIT) & lively


def keep_cover(place, tint, faces, shown, label, leaf, f, origin, most=GROW):
    """Le foglie rimaste con pochi triangoli si allargano, e cambiano appena tinta, quanto basta perche' coprano la stessa
    superficie con lo stesso colore: da lontano il cespuglio resta uguale. Quelle sparite le coprono le vicine dello stesso ciuffo."""
    place, tint = place.copy(), tint.copy()
    count = label.max() + 1
    area = lambda t: np.linalg.norm(cross(place[t]), axis=1) / 2
    was, now = area(faces) * shown, area(f) * shown[origin]
    mine, left = label, label[origin]
    middle = np.stack([np.bincount(mine, place[faces].mean(1)[:, k] * was, count) for k in range(3)], 1) / np.maximum(np.bincount(mine, was, count), 1e-12)[:, None]
    cell = np.unique(np.floor(middle / CLUMP).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    a, b = np.bincount(mine, was, count) * leaf, np.bincount(left, now, count) * leaf
    alive = b > 0
    lost = np.bincount(cell, a * ~alive)[cell] / np.maximum(np.bincount(cell, a * alive)[cell], 1e-12)
    grow = np.where(alive, np.clip(np.sqrt(a * (1 + lost) / np.maximum(b, 1e-12)), 1.0, most), 1.0)
    colour = lambda t, w, who: np.stack([np.bincount(who, tint[t].mean(1)[:, k] * w, count) for k in range(3)], 1) / np.maximum(np.bincount(who, w, count), 1e-12)[:, None]
    shift = np.where((alive & leaf)[:, None], np.clip(colour(faces, was, mine) / np.maximum(colour(f, now, left), 1.0), 0.6, 1.6), 1.0)
    owner = np.full(len(place), -1)
    owner[f] = left[:, None]
    v = np.flatnonzero(owner >= 0)
    o = owner[v]
    place[v] = middle[o] + (place[v] - middle[o]) * grow[o, None]
    tint[v, :3] = np.clip(tint[v, :3] * shift[o], 0, 65535)
    return place, tint


def weld(a, t):
    """I vertici con lo stesso posto e lo stesso colore contano per uno: (primo di ognuno, numero di ogni vertice, falso). Le rocce
    dipinte faccia per faccia cosi' andrebbero in briciole, che poi spariscono una a una e bucano la parete: li' conta solo il
    posto, e il colore resta agli angoli di ogni faccia (vero)."""
    place = np.round(a["POSITION"] * 2e4).astype(np.int64)
    found = []
    for key in (np.concatenate([place, a["COLOR_0"][:, :3].astype(np.int64) // 4], 1), place):
        _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        found.append((first, back.ravel(), islands(back.ravel()[t], len(first)).max() + 1))
    crumbs = found[0][2] > CRUMBS * found[1][2] and len(t) > 6 * found[1][2]
    return *found[int(crumbs)][:2], crumbs


def stand_out(corners, colours, label):
    """Quanto ogni isola spicca su cio' che ha intorno: una finestra nel muro, un frutto tra le foglie si tolgono per ultimi."""
    count = label.max() + 1
    area = np.linalg.norm(cross(corners), axis=1) + 1e-12
    whole = np.bincount(label, area, count)
    mean = lambda x, who, w, n: np.stack([np.bincount(who, x[:, k] * w, n) for k in range(3)], 1) / np.maximum(np.bincount(who, w, n), 1e-12)[:, None]
    own, middle = mean(colours, label, area, count), mean(corners.mean(1), label, area, count)
    cell = np.unique(np.floor(middle / AROUND).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    near = mean(own, cell, whole, cell.max() + 1)[cell]
    return (1 + STANDS_OUT * abs(own - near).max(1))[label]


class Cutter:
    """Un modello ricco pronto da alleggerire: l'ordine in cui togliere i lati si calcola una volta, poi si taglia dove si vuole."""

    def __init__(self, info, parts, seen, shown, colours, pool):
        self.materials = [m for m, _, _ in parts]
        corners = np.concatenate([a["POSITION"][t] for _, t, a in parts]).astype(float)
        wanted = seen | (np.linalg.norm(cross(corners), axis=1) / 2 > BACKING)
        rows, start, base = [], 0, 0
        for material, t, a in parts:
            mine = slice(start, start + len(t))
            start += len(t)
            first, back, crumbs = weld(a, t)
            w = back[t]
            ok = wanted[mine] & (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])
            flat = unit(cross(corners[mine][ok]))
            soft = np.einsum("fck,fk->fc", a["NORMAL"][t[ok]], flat).min(1) < 0.9995
            late = np.full(ok.sum(), GRASS if "Grass" in info["materials"][material]["name"] else 1.0)
            tint = a["COLOR_0"].astype(float)
            if crumbs:
                tint = np.stack([np.bincount(back, tint[:, k], len(first)) for k in range(tint.shape[1])], 1) / np.bincount(back, minlength=len(first))[:, None]
            else:
                tint = tint[first]
            rows.append((a["COLOR_0"][t[ok]].astype(float), np.full(ok.sum(), crumbs), a["POSITION"][first].astype(float), tint, w[ok] + base, a["TEXCOORD_0"][t[ok]], soft, np.full(ok.sum(), material), np.clip(shown[mine][ok], LEAST_SEEN, 1), late, colours[mine][ok]))
            base += len(first)
        self.painted, self.crumbs, self.place, self.tint, self.faces, self.uvs, self.soft, self.kind, self.shown, self.late, colours = map(np.concatenate, zip(*rows))
        self.label = islands(self.faces, len(self.place))
        self.leaf = leaves(self.place, self.tint[:, :3], self.faces, self.label)
        self.plain = self.late
        self.late = self.late * stand_out(self.place[self.faces], colours, self.label)
        self.jobs, self.homes = [], []
        order = np.argsort(self.label, kind="stable")
        for group in np.split(order, np.flatnonzero(np.diff(self.label[order])) + 1):
            used, local = np.unique(self.faces[group], return_inverse=True)
            corners = [[tuple(q) for q in f] for f in np.round(self.uvs[group], 5).tolist()]
            self.jobs.append((self.place[used].tolist(), (self.tint[used, :3] / 65535).tolist(), local.reshape(-1, 3).tolist(), corners, self.shown[group].tolist(), not self.leaf[self.label[group[0]]]))
            self.homes.append((group, used))
        self.stories = pool.map(shorten, self.jobs, chunksize=64)

    def cut(self, goal, green, picky=True, most=GROW):
        """Le parti di un modello di circa `goal` triangoli, tolti dove si nota meno in tutto il pezzo. `green` = quanto piu'
        tardi si tolgono le foglie rispetto alle pietre. Senza `picky` cio' che spicca non ha la precedenza: molto lontano un
        listello di finestra non si vede, una fessura tra le pietre si'."""
        late = self.late if picky else self.plain
        late = np.where(self.leaf[self.label], np.maximum(late, green), late)
        stories = [[(m[0] * late[g[0]], m[1]) for m in s] for s, (g, _) in zip(self.stories, self.homes)]
        moves = np.array(sorted(m for s in stories for m in s) or [(0.0, 0)])
        limit = moves[min(len(moves) - 1, np.searchsorted(np.cumsum(moves[:, 1]), max(0, len(self.faces) - goal))), 0]
        done = [replay(j[2], j[3], all_[: sum(c < limit for c, _ in s)]) for j, all_, s in zip(self.jobs, self.stories, stories)]
        kept = [(used[np.array(f)], np.array(u), group[np.array(l)]) for (f, u, l), (group, used) in zip(done, self.homes) if f]
        f, u, origin = [np.concatenate(x) for x in zip(*kept)]
        place, tint = keep_cover(self.place, self.tint, self.faces, self.shown, self.label, self.leaf, f, origin, most)
        soft, kind = self.soft[origin], self.kind[origin]
        weight = cross(place[f])
        normal = np.repeat(unit(weight)[:, None], 3, 1)
        mean = np.zeros_like(place)
        for c in range(3):
            np.add.at(mean, f[soft, c], weight[soft])
        normal[soft] = unit(mean[f[soft]])
        made = []
        for material in self.materials:
            m = kind == material
            colour = np.where(self.crumbs[origin[m]][:, None, None], self.painted[origin[m]], tint[f[m]])
            rows = np.concatenate([place[f[m]].reshape(-1, 3), normal[m].reshape(-1, 3), u[m].reshape(-1, 2), colour.reshape(-1, 4)], 1)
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


def spikes(info, parts, rooted):
    """Gli stessi pezzi, ma ogni filo d'erba e ogni foglia (isola piccola e piatta) diventa un triangolo solo: stesso posto,
    stessa punta, stessa superficie, stesso colore medio. Cosi' un ciuffo si alleggerisce senza perdere fili. Con `rooted` tiene
    il piede e la cima del filo (meglio per l'erba), senza tiene il centro della superficie (meglio per le foglie)."""
    out = []
    for material, t, a in parts:
        place = a["POSITION"].astype(float)
        _, same = np.unique(np.round(place, 4), axis=0, return_inverse=True)
        same = same.ravel()
        pairs = np.concatenate([same[t[:, [0, 1]]], same[t[:, [1, 2]]]])
        label = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (same.max() + 1,) * 2), directed=False)[1][same[t[:, 0]]]
        order = np.argsort(label, kind="stable")
        groups = np.split(order, np.flatnonzero(np.diff(label[order])) + 1)
        both = info["materials"][material].get("doubleSided", False)
        flat = cross(place[t])
        kept, made = [], []
        for faces in groups:
            sides = [faces]
            if not 1 < len(faces) <= SPIKE:
                kept.append(faces)
                continue
            if not both:  # il rovescio e' fatto di altre facce: un triangolo per parte
                front = flat[faces] @ flat[faces][np.argmax(np.linalg.norm(flat[faces], axis=1))] > 0
                sides = [faces[front], faces[~front]]
            for side in sides:
                if len(side):
                    made.append(_spike(place, a, t[side], flat[side], rooted))
        made = [m for m in made if m is not None]
        rest = t[np.concatenate(kept)] if kept else t[:0]
        used, back = np.unique(rest, return_inverse=True)
        more = {k: np.concatenate([a[k][used], *(m[k] for m in made)]).astype(a[k].dtype) for k in SHAPES}
        new = len(used) + np.arange(len(made) * 3).reshape(-1, 3)
        out.append((material, np.concatenate([back.reshape(-1, 3), new]).astype(np.int64), more))
    return out



def _alone(place, t):
    """Quali triangoli non ne toccano altri: i fili e le foglie gia' ridotti a uno solo."""
    _, same = np.unique(np.round(place, 4), axis=0, return_inverse=True)
    label = islands(same.ravel()[t], same.max() + 1)
    return np.bincount(label)[label] == 1


def gather(info, fine, made):
    """Le parti di `made` con le foglie rifatte: quelle di `fine` (una per triangolo) si dividono in tanti mucchietti vicini
    quante sono le foglie di `made`, e di ogni mucchietto resta quella in mezzo, con la superficie e il colore di tutte.
    Togliere le foglie che si vedono meno, invece, sfoltisce la chioma a zone. None se il pezzo non ha foglie cosi'."""
    source, out, any_ = {m: (t, a) for m, t, a in fine}, [], False
    for material, t, a in made:
        few = _alone(a["POSITION"], t)
        full, b = source[material]
        full = full[_alone(b["POSITION"], full)]
        # Con una faccia sola il dritto e il rovescio sono foglie diverse, e un mucchietto le mescolerebbe.
        if not info["materials"][material].get("doubleSided", False) or not 1 < few.sum() < len(full):
            out.append((material, t, a))
            continue
        any_ = True
        spots, paint = b["POSITION"][full].astype(float), b["COLOR_0"][full].astype(float)
        middle, area = spots.mean(1), np.linalg.norm(cross(spots), axis=1) / 2
        heaps = [(-len(full), 0, np.arange(len(full)))]
        while len(heaps) < few.sum():  # si divide a meta' il mucchio piu' numeroso, lungo il suo lato piu' lungo
            _, _, heap = heapq.heappop(heaps)
            heap = heap[np.argsort(middle[heap][:, np.argmax(np.ptp(middle[heap], axis=0))], kind="stable")]
            for half in (heap[: len(heap) // 2], heap[len(heap) // 2 :]):
                heapq.heappush(heaps, (-len(half), int(half[0]), half))
        picked = []
        for _, _, heap in heaps:
            share = area[heap] / max(area[heap].sum(), 1e-12)
            usual = max(np.median(area[heap]), 1e-12)
            one = heap[np.argmin(np.linalg.norm(middle[heap] - share @ middle[heap], axis=1) + abs(area[heap] / usual - 1) * ODD)]
            spots[one] = middle[one] + (spots[one] - middle[one]) * math.sqrt(area[heap].sum() / max(area[one], 1e-12))
            paint[one, :, :3] *= (share @ paint[heap].mean(1))[:3] / np.maximum(paint[one].mean(0)[:3], 1e-6)
            picked.append(one)
        used, back = np.unique(t[~few], return_inverse=True)
        leaf = {k: b[k][full[picked]].reshape(-1, b[k].shape[-1]) for k in SHAPES}
        leaf["POSITION"] = spots[picked].reshape(-1, 3)
        leaf["COLOR_0"] = np.clip(paint[picked].reshape(-1, 4), 0, 65535)
        faces = np.concatenate([back.reshape(-1, 3), len(used) + np.arange(len(picked) * 3).reshape(-1, 3)]).astype(np.int64)
        out.append((material, faces, {k: np.concatenate([a[k][used], leaf[k]]) for k in SHAPES}))
    return out if any_ else None


def _spike(place, a, t, flat, rooted):
    size = np.linalg.norm(flat, axis=1) / 2
    if size.sum() < 1e-10:
        return None
    way = unit(flat.sum(0) if np.linalg.norm(flat.sum(0)) > 0.2 * size.sum() else flat[np.argmax(size)])
    corners = np.unique(t)
    middle = (place[t].mean(1) * size[:, None]).sum(0) / size.sum()
    away = place[corners] - middle
    away -= np.outer(away @ way, way)
    long = np.linalg.svd(away, full_matrices=False)[2][0]
    long = unit(long - way * (long @ way))
    along = away @ long
    if along.max() < -along.min():  # la punta e' dalla parte piu' lontana dal centro della superficie
        long, along = -long, -along
    length = along.max() - along.min()
    # Due sfoglie incrociate (una spiga) da ogni lato si coprono in parte: un triangolo con la superficie di tutte e due sembra piu' grosso.
    folded = max(np.linalg.norm(flat.sum(0)) / 2 / size.sum(), 0.5)
    wide = np.cross(way, long) * size.sum() * folded / length
    down, up = (along.min(), along.max()) if rooted else (-length / 3, length * 2 / 3)
    spots = np.stack([middle + long * down - wide, middle + long * down + wide, middle + long * up])
    if np.cross(spots[1] - spots[0], spots[2] - spots[0]) @ way < 0:
        spots = spots[[1, 0, 2]]
    # Colore, luce e punto della texture cambiano lungo il filo come prima: il piano che passa meglio per i valori di partenza.
    ends = t.ravel()
    weight = np.repeat(size, 3)[:, None] ** 0.5
    flatten = lambda spots: np.concatenate([(spots - middle) @ np.stack([long, np.cross(way, long)], 1), np.ones((len(spots), 1))], 1)
    solved = np.linalg.pinv(flatten(place[ends]) * weight, rcond=1e-4)

    def spread(k):
        was = a[k][ends].astype(float)
        return np.clip(flatten(spots) @ (solved @ (was * weight)), was.min(0), was.max(0))

    return {"POSITION": spots, **{k: spread(k) for k in SHAPES if k != "POSITION"}}


def lighten(source, target, away, copies, pool, slim, grown=1.0, calm=CALM):
    """Riscrive `target` come versione leggera di `source`, con i triangoli che aveva. Prova piu' strade e tiene quella che da
    `away` metri si nota meno; se nessuna migliora davvero il file resta com'e'. Rende quante volte e' cresciuto; `grown` =
    quante volte e' cresciuto `source`: chi viene da un modello piu' ricco puo' crescere altrettanto di piu'."""
    info, parts = read(source)
    before, old = read(target)
    count = lambda parts: sum(len(t) for _, t, _ in parts)
    goal = before["meshes"][0].get("extras", {}).get(MARK) or count(old)
    near, trial = pop_check.model(source), f"{target[:-4]}.prova.glb"
    first = best = pop_check.compare(near, pop_check.model(target), away)
    kept = cutter = None
    if pop_check.weight(first) < FINE:
        print(f"{os.path.basename(target)}: va gia' bene", flush=True)
        return 1.0
    both = np.concatenate([np.full(len(t), info["materials"][m].get("doubleSided", False)) for m, t, _ in parts])
    seen, shown = how_seen(np.concatenate([a["POSITION"][t] for _, t, a in parts]).astype(float), both)
    piece = os.path.basename(os.path.dirname(target))
    spiked = [spikes(info, parts, rooted) for rooted in (True, False)]
    if count(spiked[0]) > count(parts) * TUFTY:
        spiked = []
    thin = [None] * len(spiked)
    extra = LANDMARKS.get(piece, EXTRA_FEW if copies <= FEW else min(EXTRA, EXTRA_ALL / copies))
    rooms = {*(m * grown for m in ROOMS), *(n / goal for n in TINY)}
    for step, more in enumerate((*ROOMS, *sorted(m for m in rooms if m > ROOMS[-1]))):
        if (more - 1) * goal > extra or (more > 2.3 * grown and goal > SMALL and piece not in LANDMARKS):
            break
        greens = (GREENEST,) if step == 1 else (*GREENS, GREENEST) if step > 1 else GREENS
        if step == 1 and best["mosso"] > pop_check.MOVED:
            continue
        if seen.sum() <= goal * more:
            tries = [lean(parts, seen)]
        else:
            cutter = cutter or Cutter(info, parts, seen, shown, near[2].mean(1)[:, :3] ** (1 / 2.2), pool)
            greens = greens if cutter.leaf.any() else greens[:1]
            tries = [cutter.cut(int(goal * more), g) for g in greens]
            tries += [cutter.cut(int(goal * more), g, False) for g in greens if away >= FAR]
            if away >= FAR and cutter.leaf[cutter.label].mean() > 0.5:
                tries += [cutter.cut(int(goal * more), GREENEST, True, GROW_FAR)]
        for i, fine in enumerate(spiked):
            if count(fine) <= goal * more:
                tries.append(fine)
                continue
            if thin[i] is None:
                write(trial, info, fine)
                corners = np.concatenate([a["POSITION"][t] for _, t, a in fine]).astype(float)
                faced = np.concatenate([np.full(len(t), info["materials"][m].get("doubleSided", False)) for m, t, _ in fine])
                thin[i] = Cutter(info, fine, *how_seen(corners, faced), pop_check.model(trial)[2].mean(1)[:, :3] ** (1 / 2.2), pool)
            tries += [thin[i].cut(int(goal * more), g, whole) for g in greens for whole in (True, False)]
            if away >= FAR:
                tries.append(thin[i].cut(int(goal * more), GREENEST, True, GROW_FAR))
        rows, cuts = [], len(tries)
        for made in tries:  # l'elenco si allunga mentre lo si scorre
            write(trial, info, made, {MARK: goal})
            row = pop_check.compare(near, pop_check.model(trial), away)
            rows.append(pop_check.weight(row))
            if len(rows) == len(tries) == cuts and away >= FAR:
                finest = [tries[i] for i in np.argsort(rows)[:GATHER]]
                tries += [g for g in (gather(info, fine, cut) for fine in spiked or [parts] for cut in finest) if g]
            if pop_check.weight(row) < pop_check.weight(best) * (BETTER if made is tries[0] else 1):
                best, kept = row, made
        # Il modello di prima, se si nota e nessun taglio lo batte, non basta che stia sotto le soglie: si prova con altri triangoli.
        enough = not pop_check.to_redo(best) and pop_check.weight(best) < (calm if kept is not None else 1)
        if enough or seen.sum() <= goal * more:
            break
    if kept is not None:
        write(target, info, kept, {MARK: goal})
    if os.path.exists(trial):
        os.remove(trial)
    if slim and count(lean(parts, seen)) < count(parts) * (1 - WORTH):
        write(source, info, lean(parts, seen))
    tell = pop_check.tell
    print(f"{os.path.basename(target)}: {tell(first)} -> {tell(best)}{' DA RIFARE' if pop_check.to_redo(best) else ''}, triangoli {count(old)} -> {count(kept or old)}", flush=True)
    return max(1.0, count(kept or old) / goal)


class Alone:
    """Un Pool di uno: per i pezzi piccoli conviene farne uno per processore."""

    @staticmethod
    def map(work, jobs, chunksize=1):
        return [work(j) for j in jobs]


def relod(job, pool=Alone):
    folder, steps, copies, slim = job
    path = f"{folder}/{os.path.basename(os.path.normpath(folder))}"
    try:
        grown = 1.0
        for i, away in enumerate(steps):
            grown = lighten(f"{path}{('', '_LOD1')[i]}.glb", f"{path}_LOD{i + 1}.glb", away, copies if i else copies / NEAR_ONES, pool, slim and i == 0, grown, CALM if i else CALM_NEAR)
    except (AssertionError, FileNotFoundError, IndexError, json.JSONDecodeError) as error:
        print(f"{folder}: saltato ({error!r})", flush=True)


if __name__ == "__main__":
    asked, copies = pop_check.catalogue()
    pieces = [p.rstrip("/") for p in sys.argv[1:] if p != "--slim"]
    jobs = [(p, asked.get(os.path.basename(p), pop_check.usual(p)), copies.get(os.path.basename(p), 1), "--slim" in sys.argv) for p in pieces]
    heavy = lambda job: os.path.getsize(f"{job[0]}/{os.path.basename(job[0])}.glb") > HEAVY
    with Pool() as workers:
        for _ in workers.imap_unordered(relod, [j for j in jobs if not heavy(j)]):
            pass
        for job in jobs:
            if heavy(job):
                relod(job, workers)
