#!/usr/bin/env python3
"""Cerca oggetti sospesi, sepolti, duplicati e compenetrati nella geometria scritta da dump.gd.

Uso: analyze.py <cartella_del_dump>...   (scrive findings.json in ogni cartella e
stampa un riepilogo). Le soglie sono in cima al file, le eccezioni volute in
eccezioni.json accanto allo script.
"""

import json
import re
import sys
from collections import defaultdict
from fnmatch import fnmatch
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

TOUCH = 0.09  # due superfici più vicine di così si toccano (m)
FLOAT_GAP = 0.12  # aria sotto un gruppo senza appoggi (m)
BASE_GAP = 0.35  # aria sotto un lato della base (m)
BASE_SHARE = 0.3  # quota della base in aria per segnalarlo
BURIED = 0.02  # quanto può sporgere un oggetto "sepolto del tutto" (m)
DEEP_SHARE = 0.75  # quota dell'altezza sotto terra per "affondato"
DUP = 0.06  # stesso modello entro questa distanza (m)
INSIDE_SHARE = 0.55  # quota del più piccolo dentro il più grande
SPACING = 0.05
ROOM_GAP = 0.025  # stanze: aria sotto un oggetto (m)
ROOM_SUNK = (
    0.07  # stanze: piano d'appoggio dentro l'oggetto (m); i tappeti sono spessi 6 cm
)
ROOM_DUP = 0.02  # stanze: i libri impilati distano 5 cm
# Nelle stanze si scartano solo gli effetti, per percorso: i nomi dei file contengono l'id della
# stanza (ev_water_mill, marsh_smoke_hall) e le lampade hanno superfici "glow".
ROOM_SKIP_PATH = re.compile(r"^(Hearth|Shafts|Dust)")

# Non sono oggetti solidi: non si controllano e non reggono nulla.
SKIP = re.compile(
    r"(_line(?![a-z])|line\.gdshader|outline|(?<![a-z])ink_|mist|glow|aurora|halo|shaft|cloud|"
    r"(?<![a-z])rain|spray|foam|ripple|smoke\.gdshader|flame|fire\.gdshader|light_pool|wet_street|puddle|"
    r"window_light|horizon|far_spire|mesa(?![a-z])|sky(?!_gallery)|waterfall|leaf_drift|marsh_light|mote(?![a-z]))",
    re.IGNORECASE,
)
SKIP_PATH = re.compile(r"^(Hearth|Shafts|Dust)")

# Non sono oggetti solidi: non si controllano e non reggono nulla.
SKIP = re.compile(
    r"(_line|line\.gdshader|outline|ink_|mist|glow|aurora|halo|shaft|cloud|rain|spray|foam|"
    r"ripple|smoke|flame|fire\.gdshader|light_pool|wet_street|puddle|snow_track|window_light|"
    r"horizon|far_spire|mesa|sky|waterfall|leaf_drift|marsh_light|fairy|mote)",
    re.IGNORECASE,
)
# Anche ciò che vola o si muove da sé, e i modelli con scheletro (letti in posa di riposo).
SKIP_PATH = re.compile(
    r"(Horizon|Spires|Aurora|Mist|Cloud|Rain|Smoke|VillageLights|LanternGlow|FairyRing|"
    r"Skeleton3D|CreaturePlaceholders|SasabonsamBough)"
)
# Fanno da suolo: reggono gli oggetti ma non si controllano.
WATER = re.compile(
    r"(water|sea\.gdshader|brook\.gdshader|TideFlats|SnowTracks)", re.IGNORECASE
)
GRASS = re.compile(
    r"((?<!house)grass|meadow|blade|clover|daisy|moss_patch|litter|pebble)",
    re.IGNORECASE,
)
VEGETATION = re.compile(
    r"(tree|bush|fern|reed|alder|willow|pine|spruce|cedar|birch|oak|maple|bamboo|shrub|flower|"
    r"plant|root|log|stump|ivy|vine|lily|sedge|cattail|mushroom|leaf|herb|crop|wheat|rice|"
    r"storybook_bark|storybook_leaves|undergrowth|iris|poppies|thistle|wild_bank|broom|thorn|thicket|scrub|heath|hedge|moss|tuft|sapling|snag|columns|giants|branch|shoots)",
    re.IGNORECASE,
)
ROCK = re.compile(
    r"(rock|boulder|stones|cliff|outcrop|scree|menhir|floe_|icicle)", re.IGNORECASE
)
# Muratura a moduli: i pezzi si incastrano e il lastricato entra nel terreno di proposito.
MASONRY = re.compile(r"(retain|stair|cobbles|paving|flags_|boardwalk)", re.IGNORECASE)
BUILDING = re.compile(
    r"(house|cottage|barn|mill|hall|tower|cabin|hut|home|inn_|shed|granary|keep|chapel)",
    re.IGNORECASE,
)


class Level:
    def __init__(self, folder: Path):
        self.folder = folder
        data = json.loads((folder / "scene.json").read_text())
        self.land = data["land"]
        blob = (folder / "mesh.bin").read_bytes()
        self.meshes = []
        for info in data["meshes"]:
            voff, vn = info["v"]
            foff, fn = info["f"]
            v = (
                np.frombuffer(blob, "<f4", vn * 3, voff)
                .reshape(-1, 3)
                .astype(np.float64)
            )
            f = np.frombuffer(blob, "<i4", fn, foff).reshape(-1, 3)
            self.meshes.append((v, f, info))
        self.water = data.get("water")
        self.ground = None
        if "ground" in data:
            g = data["ground"]
            h = np.frombuffer((folder / "ground.bin").read_bytes(), "<f4").reshape(
                g["side"], -1
            )
            self.ground = (h, g["size"], g["step"])
        self.items = []
        for raw in data["items"]:
            self._add(raw)

    def height(self, x, z):
        """Quota del terreno (interpolata); -inf dove non c'è."""
        if self.ground is None:
            return np.full(np.shape(x), -np.inf)
        h, size, step = self.ground
        fx = np.clip((np.asarray(x) + size / 2) / step, 0, h.shape[1] - 1.001)
        fz = np.clip((np.asarray(z) + size / 2) / step, 0, h.shape[0] - 1.001)
        i, j = fx.astype(int), fz.astype(int)
        tx, tz = fx - i, fz - j
        out = (h[j, i] * (1 - tx) + h[j, i + 1] * tx) * (1 - tz) + (
            h[j + 1, i] * (1 - tx) + h[j + 1, i + 1] * tx
        ) * tz
        return np.where(np.isfinite(out), out, -np.inf)

    def _add(self, raw):
        v, _f, info = self.meshes[raw["m"]]
        shaders = [
            m.split("|")[0]
            for m in info["materials"]
            if m.split("|")[0].endswith(".gdshader")
        ]
        label = " ".join([info["path"], info["name"], *shaders, raw.get("rule", "")])
        path = raw["p"]
        room = self.ground is None
        if room:
            if ROOM_SKIP_PATH.search(path) or info["clear"]:
                return
        elif SKIP.search(label) or SKIP_PATH.search(path) or info["clear"]:
            return
        water = not room and bool(WATER.search(label) or WATER.search(path))
        if not room and not water and (GRASS.search(label) or GRASS.search(path)):
            return
        t = np.array(raw["t"]).reshape(3, 4)
        w = v @ t[:, :3].T + t[:, 3]
        lo, hi = w.min(0), w.max(0)
        if self.ground is not None:
            half = self.ground[1] / 2
            c = (lo + hi) / 2
            if abs(c[0]) > half or abs(c[2]) > half:
                return
        source = info["path"].split("::")[0]
        name = raw.get("rule") or (
            Path(source).stem
            if source.endswith((".glb", ".mesh", ".res", ".obj"))
            else ""
        )
        if not name:
            name = (
                re.sub(r"@\w+@\d+", "", path.split("/")[-1]) or info["name"] or "mesh"
            )
            name = re.sub(r"_-?\d+_-?\d+$", "", name)
            if name in ("mesh", "") or re.fullmatch(
                r"(MultiMeshInstance3D|MeshInstance3D)\d*", name
            ):
                name = "/".join(
                    re.sub(r"@\w+@\d+", "@", q) for q in path.split("/")[-3:]
                )
        self.items.append(
            {
                "m": raw["m"],
                "t": t,
                "w": w,
                "lo": lo,
                "hi": hi,
                "p": path,
                "name": name,
                "label": " ".join([label, path, *info["materials"]]),
                "water": water,
                "i": raw.get("i"),
            }
        )

    def samples(self, item, lo, hi, spacing=SPACING, cap=30000):
        """Punti sulla superficie dell'oggetto dentro la scatola lo..hi."""
        f = self.meshes[item["m"]][1]
        w = item["w"]
        tri = w[f]
        keep = np.all(tri.max(1) >= lo, 1) & np.all(tri.min(1) <= hi, 1)
        tri = tri[keep]
        if not len(tri):
            return np.empty((0, 3))
        a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        # solo la parte del triangolo vicina alla scatola conta: quelli grandi si campionano fitti
        size = np.minimum(area, np.prod(np.sort(np.maximum(hi - lo, spacing))[1:]) * 8)
        n = np.ceil(area / spacing**2).astype(int)
        big = area > size
        n[big] = np.minimum(n[big], 40000)
        total = n.sum()
        if total > cap * 4:
            n = np.maximum(1, (n * (cap * 4 / total)).astype(int))
        index = np.repeat(np.arange(len(tri)), n)
        rng = np.random.default_rng(1)
        u, v = rng.random(len(index)), rng.random(len(index))
        over = u + v > 1
        u[over], v[over] = 1 - u[over], 1 - v[over]
        points = a[index] + (b - a)[index] * u[:, None] + (c - a)[index] * v[:, None]
        points = np.vstack([points, tri.reshape(-1, 3)])
        points = points[np.all(points >= lo, 1) & np.all(points <= hi, 1)]
        if len(points) > cap:
            points = points[rng.choice(len(points), cap, replace=False)]
        return points


class Grid:
    """Indice delle scatole per trovare i vicini."""

    def __init__(self, items, cell=4.0):
        self.cell, self.items = cell, items
        self.cells = defaultdict(list)
        self.wide = []
        for k, item in enumerate(items):
            keys = self._keys(item["lo"], item["hi"])
            if keys is None:
                self.wide.append(k)
                continue
            for key in keys:
                self.cells[key].append(k)

    def _keys(self, lo, hi):
        x0, x1 = int(lo[0] // self.cell), int(hi[0] // self.cell)
        z0, z1 = int(lo[2] // self.cell), int(hi[2] // self.cell)
        if (x1 - x0 + 1) * (z1 - z0 + 1) > 400:
            return None
        return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]

    def near(self, k, margin=TOUCH):
        item = self.items[k]
        lo, hi = item["lo"] - margin, item["hi"] + margin
        keys = self._keys(lo, hi)
        found = set(self.wide)
        if keys is None:
            found.update(range(len(self.items)))
        else:
            for key in keys:
                found.update(self.cells.get(key, ()))
        found.discard(k)
        return [
            j
            for j in found
            if np.all(self.items[j]["hi"] >= lo) and np.all(self.items[j]["lo"] <= hi)
        ]


def touches(level, a, b):
    lo = np.maximum(a["lo"], b["lo"]) - TOUCH
    hi = np.minimum(a["hi"], b["hi"]) + TOUCH
    if np.any(lo > hi):
        return False
    pa = level.samples(a, lo, hi)
    pb = level.samples(b, lo, hi)
    if not len(pa) or not len(pb):
        return False
    if len(pa) > len(pb):
        pa, pb = pb, pa
    d, _ = cKDTree(pb).query(pa, distance_upper_bound=TOUCH)
    return bool(np.isfinite(d).any())


def air_below(level, item):
    """Distanza minima fra l'oggetto e il terreno (negativa: entra nel terreno)."""
    w = item["w"]
    return float((w[:, 1] - level.height(w[:, 0], w[:, 2])).min())


def find_floating(level, grid):
    items = level.items
    room = level.ground is None
    grounded = np.zeros(len(items), bool)
    gap = np.zeros(len(items))
    for k, item in enumerate(items):
        if item["water"]:
            grounded[k] = True
            continue
        if room:
            grounded[k] = item["p"].startswith(("Model", "Collision"))
            gap[k] = item["lo"][1]
        else:
            gap[k] = air_below(level, item)
            if gap[k] > TOUCH:  # triangoli grandi: conta anche l'interno
                p = level.samples(item, item["lo"], item["hi"], 0.25, 4000)
                if len(p):
                    gap[k] = min(
                        gap[k], float((p[:, 1] - level.height(p[:, 0], p[:, 2])).min())
                    )
            grounded[k] = gap[k] <= TOUCH
        if (
            level.water is not None
            and item["lo"][1] - 0.15 <= level.water <= item["hi"][1] + 0.1
        ):
            grounded[k] = True
    loose = [k for k in range(len(items)) if not grounded[k]]
    near = {k: grid.near(k) for k in loose}
    cache = {}

    def linked(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            cache[key] = touches(level, items[a], items[b])
        return cache[key]

    # Si parte da chi poggia a terra e si risale per contatto.
    queue = [k for k in loose if any(grounded[j] and linked(k, j) for j in near[k])]
    for k in queue:
        grounded[k] = True
    while queue:
        j = queue.pop()
        _lo, _hi = items[j]["lo"] - TOUCH, items[j]["hi"] + TOUCH
        for k in loose:
            if not grounded[k] and j in near[k] and linked(k, j):
                grounded[k] = True
                queue.append(k)
    rest = [k for k in loose if not grounded[k]]
    left = set(rest)
    clusters = []
    while left:
        group = [left.pop()]
        for k in group:
            for j in near[k]:
                if j in left and linked(k, j):
                    left.remove(j)
                    group.append(j)
        clusters.append(group)
    out = []
    for group in clusters:
        lowest = min(group, key=lambda k: gap[k])
        if not np.isfinite(gap[lowest]) or gap[lowest] < FLOAT_GAP:
            continue
        out.append(
            finding(
                level,
                "sospeso",
                [items[k] for k in group],
                aria=round(float(gap[lowest]), 2),
            )
        )
    return out, grounded


def finding(level, kind, items, **extra):
    lo = np.min([i["lo"] for i in items], 0)
    hi = np.max([i["hi"] for i in items], 0)
    names = sorted({i["name"] for i in items})
    main = max(items, key=lambda i: float(np.prod(i["hi"] - i["lo"] + 0.05)))
    return {
        "level": level.land,
        "type": kind,
        "name": main["name"],
        "names": names[:6],
        "count": len(items),
        "path": main["p"],
        "i": main["i"],
        "pos": [round(float(v), 2) for v in (lo + hi) / 2],
        "size": [round(float(v), 2) for v in hi - lo],
        **extra,
    }


def find_ground_faults(level, grid, grounded):
    out = []
    if level.ground is None:
        return out
    for k, item in enumerate(level.items):
        if item["water"]:
            continue
        w = item["w"]
        g = level.height(w[:, 0], w[:, 2])
        if not np.isfinite(g).all() or w[:, 1].max() < -0.1 and level.water is None:
            continue
        above = w[:, 1] - g
        height = item["hi"][1] - item["lo"][1]
        if above.max() < 0.005 and height > 0.15:
            out.append(
                finding(level, "sepolto", [item], sotto=round(float(-above.max()), 2))
            )
            continue
        share = float(np.clip(-above.min() / max(height, 0.01), 0, 1))
        if (
            share > DEEP_SHARE
            and height > 0.5
            and above.max() < 0.25
            and not (ROCK.search(item["label"]) or MASONRY.search(item["name"]))
        ):
            out.append(finding(level, "affondato", [item], quota=round(share, 2)))
            continue
        # base scoperta: poggia da un lato e resta in aria dall'altro
        if not grounded[k] or "_roots_" in item["name"]:
            continue
        band = w[:, 1] <= item["lo"][1] + min(0.08, height * 0.1 + 0.01)
        base = w[band]
        if len(base) < 3 or np.ptp(base[:, [0, 2]], 0).max() < 0.4:
            continue
        air = base[:, 1] - level.height(base[:, 0], base[:, 2])
        high = base[air > BASE_GAP]
        if len(high) < len(base) * BASE_SHARE:
            continue
        others = [level.items[j] for j in grid.near(k, 0.15)]
        if level.water is not None and item["lo"][1] <= level.water + 0.2:
            continue
        lo, hi = high.min(0) - 0.15, high.max(0) + 0.15
        support = [level.samples(o, lo, hi, 0.08, 4000) for o in others]
        support = [s for s in support if len(s)]
        if support:
            d, _ = cKDTree(np.vstack(support)).query(high, distance_upper_bound=0.15)
            if np.isfinite(d).mean() > 0.25:
                continue
        out.append(
            finding(
                level,
                "base_in_aria",
                [item],
                aria=round(float(np.percentile(air, 90)), 2),
            )
        )
    return out


def find_duplicates(level):
    out = []
    by_mesh = defaultdict(list)
    for item in level.items:
        if not item["water"]:
            by_mesh[item["m"]].append(item)
    for group in by_mesh.values():
        if len(group) < 2:
            continue
        points = np.array([(i["lo"] + i["hi"]) / 2 for i in group])
        for a, b in sorted(
            cKDTree(points).query_pairs(DUP if level.ground is not None else ROOM_DUP)
        ):
            if np.abs(group[a]["t"] - group[b]["t"]).max() < 0.08:
                out.append(
                    finding(
                        level, "duplicato", [group[a], group[b]], altro=group[b]["p"]
                    )
                )
    return out


def unit_of(item):
    """I pezzi di uno stesso modello o edificio si sovrappongono per costruzione."""
    parts = item["p"].split("/")
    if item["i"] is not None:
        return (item["p"], item["i"])
    return "/".join(parts[:2])


def find_overlaps(level, grid):
    out = []
    seen = set()
    for k, a in enumerate(level.items):
        size = a["hi"] - a["lo"]
        if a["water"] or size.max() < 0.25 or size.max() > 12:
            continue
        _v, _, _ = level.meshes[a["m"]]
        for j in grid.near(k, 0.0):
            b = level.items[j]
            if b["water"] or unit_of(a) == unit_of(b):
                continue
            if MASONRY.search(a["name"]) and MASONRY.search(b["name"]):
                continue
            if (b["hi"] - b["lo"]).max() > 12 or re.search(
                r"(RockWalls|ValeProps)", b["p"]
            ):
                continue
            va, vb = np.prod(size + 0.02), np.prod(b["hi"] - b["lo"] + 0.02)
            if va > vb or (va == vb and k > j):
                continue
            # natura contro natura è voluta; natura dentro un edificio ha il suo controllo
            if level.ground is not None:
                if any(
                    VEGETATION.search(x["name"])
                    or ROCK.search(x["name"])
                    or "storybook_" in x["label"]
                    and ("_bark" in x["label"] or "_leaves" in x["label"])
                    for x in (a, b)
                ):
                    continue
            # la scatola del guscio della stanza contiene tutto: vedi find_room_faults
            elif a["p"].startswith("Model") or b["p"].startswith("Model"):
                continue
            over = np.maximum(
                0, np.minimum(a["hi"], b["hi"]) - np.maximum(a["lo"], b["lo"])
            )
            if np.prod(over + 0.001) < 0.4 * va:
                continue
            p = level.samples(a, a["lo"], a["hi"], 0.1, 1500)
            if not len(p):
                continue
            # dentro la scatola orientata (nello spazio del modello) del più grande
            t = b["t"]
            local = (p - t[:, 3]) @ np.linalg.inv(t[:, :3]).T
            bv = level.meshes[b["m"]][0]
            lo, hi = bv.min(0), bv.max(0)
            pad = (hi - lo) * 0.08
            share = float(np.all((local > lo + pad) & (local < hi - pad), 1).mean())
            if share < INSIDE_SHARE or (k, j) in seen:
                continue
            seen.add((j, k))
            out.append(
                finding(
                    level,
                    "compenetrato",
                    [a],
                    dentro=b["name"],
                    altro=b["p"],
                    quota=round(share, 2),
                )
            )
    return out


def hits_below(points, tri):
    """Per ogni punto, le quote dei triangoli sulla sua verticale (nan dove non passano)."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (
        a[:, 2] - c[:, 2]
    )
    ok = np.abs(d) > 1e-10
    a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    x = points[:, 0, None] - c[:, 0]
    z = points[:, 2, None] - c[:, 2]
    u = ((b[:, 2] - c[:, 2]) * x + (c[:, 0] - b[:, 0]) * z) / d
    v = ((c[:, 2] - a[:, 2]) * x + (a[:, 0] - c[:, 0]) * z) / d
    inside = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1 + 1e-4)
    y = u * a[:, 1] + v * b[:, 1] + (1 - u - v) * c[:, 1]
    return np.where(inside, y, np.nan)


def find_room_faults(level):
    """Stanze: oggetti senza niente sotto la base, o attraversati da un piano d'appoggio."""
    out = []
    if level.ground is not None:
        return out
    triangles = [item["w"][level.meshes[item["m"]][1]] for item in level.items]
    bounds = [(t.min(1), t.max(1)) for t in triangles]
    units = defaultdict(list)
    for k, item in enumerate(level.items):
        if item["p"].startswith("Props"):
            units["/".join(item["p"].split("/")[:2])].append(k)
    for unit, members in units.items():
        lo = np.min([level.items[k]["lo"] for k in members], 0)
        hi = np.max([level.items[k]["hi"] for k in members], 0)
        near = []
        for k, item in enumerate(level.items):
            if (
                k in members
                or np.any(item["lo"] > hi + 0.05)
                or item["hi"][0] < lo[0] - 0.05
                or item["hi"][2] < lo[2] - 0.05
            ):
                continue
            tlo, thi = bounds[k]
            keep = (
                (thi[:, 0] >= lo[0])
                & (tlo[:, 0] <= hi[0])
                & (thi[:, 2] >= lo[2])
                & (tlo[:, 2] <= hi[2])
                & (tlo[:, 1] <= hi[1] + 0.05)
            )
            near.append(triangles[k][keep])
        tri = np.vstack(near) if near else np.empty((0, 3, 3))
        own = np.vstack(
            [level.samples(level.items[k], lo, hi, 0.01, 6000) for k in members]
        )
        if not len(own):
            continue
        base = own[own[:, 1] <= lo[1] + 0.015]
        base = base[:: max(1, len(base) // 150)]
        y = hits_below(base, tri) if len(tri) else np.full((len(base), 1), np.nan)
        under = np.where(y <= base[:, 1, None] + 0.02, y, -np.inf)
        under = np.where(np.isnan(under), -np.inf, under).max(1, initial=-np.inf)
        gap = base[:, 1] - under
        share = float((gap <= ROOM_GAP).mean())
        items = [level.items[k] for k in members]
        if share == 0.0:
            # appeso o fissato al muro: qualcosa lo tocca di fianco o da sopra
            side = own[own[:, 1] >= lo[1] + (hi[1] - lo[1]) * 0.3]
            held = False
            if len(tri) and len(side):
                cloud = np.vstack(
                    [
                        level.samples(level.items[k], lo - 0.05, hi + 0.05, 0.01, 30000)
                        for k in range(len(level.items))
                        if k not in members
                        and np.all(level.items[k]["lo"] <= hi + 0.05)
                        and np.all(level.items[k]["hi"] >= lo - 0.05)
                    ]
                    or [np.empty((0, 3))]
                )
                if len(cloud):
                    d, _ = cKDTree(cloud).query(side, distance_upper_bound=0.025)
                    held = bool(np.isfinite(d).any())
                    # un gancio o un chiodo entra nella parte alta dell'oggetto: è appeso
                    top = lo + (hi - lo) * np.array([0.25, 0.6, 0.0])
                    end = hi - (hi - lo) * np.array([0.25, -0.02, 0.0])
                    if np.all((cloud > top) & (cloud < end), 1).any():
                        continue
            out.append(
                finding(
                    level,
                    "senza_appoggio",
                    items,
                    aria=round(float(min(gap.min(), 99)), 3),
                    tocca=held,
                    unit=unit,
                )
            )
            continue
        # un piano orizzontale che passa dentro l'oggetto, sopra la sua base
        core = own[
            np.all(
                np.abs(own[:, [0, 2]] - (lo + hi)[[0, 2]] / 2)
                <= (hi - lo)[[0, 2]] * 0.3,
                1,
            )
        ]
        core = core[:: max(1, len(core) // 150)]
        if not len(core) or not len(tri):
            continue
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        flat = tri[
            np.abs(normal[:, 1])
            > 0.9 * np.maximum(np.linalg.norm(normal, axis=1), 1e-12)
        ]
        if not len(flat):
            continue
        y = hits_below(core, flat)
        cut = np.where(
            (y > lo[1] + ROOM_SUNK) & (y < lo[1] + (hi[1] - lo[1]) * 0.6), y, -np.inf
        )
        cut = np.where(np.isnan(cut), -np.inf, cut).max(1, initial=-np.inf)
        if (cut > -np.inf).mean() > 0.6:
            out.append(
                finding(
                    level,
                    "affondato",
                    items,
                    quota=round(float(np.median(cut[cut > -np.inf]) - lo[1]), 3),
                    unit=unit,
                )
            )
    return out


def find_trees_in_buildings(level, grid):
    """Rami, cespugli e rocce che entrano dentro i muri di un edificio."""
    houses = defaultdict(list)
    if level.ground is None:
        return []
    for k, item in enumerate(level.items):
        parts = item["p"].split("/")
        for n, part in enumerate(parts[:-1]):
            if BUILDING.search(part):
                houses["/".join(parts[: n + 1])].append(k)
                break
    out = []
    for house, members in houses.items():
        lo = np.min([level.items[k]["lo"] for k in members], 0)
        hi = np.max([level.items[k]["hi"] for k in members], 0)
        if np.min(hi - lo) < 2.0 or np.max(hi - lo) > 30:
            continue
        # il cuore dell'edificio: lontano da gronde e muri, sotto il colmo
        pad = (hi - lo) * np.array([0.22, 0.0, 0.22])
        core_lo, core_hi = lo + pad, hi - pad - np.array([0, (hi - lo)[1] * 0.25, 0])
        centre = (lo + hi) / 2
        floor = float(level.height(centre[0], centre[2]))
        core_lo[1] = max(lo[1] + 0.3, floor + 0.6)
        own = {id(level.items[k]) for k in members}
        for other in level.items:
            if id(other) in own:
                continue
            if not (VEGETATION.search(other["name"]) or ROCK.search(other["name"])):
                continue
            if (other["hi"] - other["lo"]).max() < 0.6:
                continue
            if np.any(other["hi"] < core_lo) or np.any(other["lo"] > core_hi):
                continue
            p = level.samples(other, core_lo, core_hi, 0.15, 500)
            if len(p) > 15:
                out.append(
                    finding(
                        level,
                        "natura_in_edificio",
                        [other],
                        dentro=house.split("/")[-1],
                    )
                )
    return out


def allowed(f, rules):
    for r in rules:
        if all(fnmatch(str(f.get(k, "")), v) for k, v in r.items() if k != "perche"):
            return True
    return False


ORDER = [
    "sospeso",
    "senza_appoggio",
    "duplicato",
    "natura_in_edificio",
    "compenetrato",
    "sepolto",
    "affondato",
    "base_in_aria",
]


def run(folder: Path, rules):
    level = Level(folder)
    grid = Grid(level.items)
    found, grounded = find_floating(level, grid)
    found += find_ground_faults(level, grid, grounded)
    found += find_room_faults(level)
    found += find_duplicates(level)
    found += find_overlaps(level, grid)
    found += find_trees_in_buildings(level, grid)
    found = [f for f in found if not allowed(f, rules)]
    (folder / "findings.json").write_text(json.dumps(found, indent=1))
    summary = defaultdict(list)
    for f in found:
        summary[(f["type"], f["name"], f.get("dentro", ""))].append(f)
    print(f"== {level.land}: {len(level.items)} oggetti, {len(found)} segnalazioni")
    for (kind, name, inside), group in sorted(
        summary.items(), key=lambda s: (ORDER.index(s[0][0]), -len(s[1]))
    ):
        worst = max(group, key=lambda f: f.get("aria", f.get("quota", 0)))
        extra = {k: worst[k] for k in ("aria", "sotto", "quota") if k in worst}
        print(
            f"  {kind:13} {name}{' in ' + inside if inside else ''} x{len(group)}  {worst['pos']} {worst['size']} {extra}"
        )


if __name__ == "__main__":
    where = Path(__file__).with_name("eccezioni.json")
    exceptions = json.loads(where.read_text()) if where.exists() else []
    for arg in sys.argv[1:]:
        run(Path(arg), exceptions)
