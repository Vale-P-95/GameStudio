"""La baia davanti alle tende di Floe: nella tavola `10-floe-costa.jpg` il mare scuro arriva a pochi metri dal campo.

gen_layout.py la scava a oggetti gia' posati, prima del crepaccio: COAST in gen_coast.py resta com'e', cosi' il resto della
terra non si sposta. Qui si taglia la banchisa lungo BAY, si rifa' il bordo con gli stessi pezzi, si portano alla riva nuova
pontile, barche e attrezzi, e le lastre alla deriva dello stesso tratto entrano nella baia (nessun pezzo in piu').
"""
import functools
import math

import numpy as np

import gen_coast as coast
from gen_coast import HALF, SEA, SHELF

# riva nuova, da nord a sud, un punto a ogni pezzo del bordo (4 m): denti e rientri come nella tavola. Comincia e finisce sulla riva
# di prima nei punti piu' vicini a ENDS.
ENDS = ((-35.1, -9.8), (-17.2, 54.8))
SHIFT = (8.2, -10.4)                                                      # il pontile e chi ci lavora si spostano insieme
BAY = [(-31.4, -8.0), (-28.4, -5.3), (-27.3, -1.4), (-25.2, 2.0), (-26.0, 6.4), (-28.9, 10.3), (-28.69, 14.77), (-26.86, 18.4), (-25.75, 22.18), (-24.6, 26.2),
       (-21.6, 29.0), (-18.0, 31.2), (-16.3, 35.2), (-12.7, 37.6), (-10.6, 41.3), (-11.2, 45.4), (-9.8, 49.2), (-12.9, 52.2)]
BOX = (-40.0, -14.0, -6.0, 60.0)                                          # x0, z0, x1, z1: fuori di qui non cambia niente
DROP = [("floe_log_bundle", -14.9, 42.9)]                                 # la catasta della riva: di legna ce n'e' gia' accanto alle tende
SCATTERED = ("floe", "broken", "ridge", "flora", "wood", "ruins")         # pezzi sparsi: sull'acqua si tolgono. Gli altri si spostano

# attrezzi con un posto nuovo: (pezzo, x, z di prima) -> x, z, rotazione. Quelli con SHIFT seguono il pontile
WITH_JETTY = [("floe_log_bundle", -32.55, 25.72)]                         # ci sta appoggiata la canna del pescatore
MOVES = [
    (("floe_fishing_set", -31.0, 30.9), (-23.5, 21.7, 10)),                 # ai piedi del pontile
    (("floe_harpoon_float", -29.6, 31.9), (-22.5, 23.2, 15)),
    (("floe_fish_rack", -9.4, 43.6), (-8.3, 41.6, 38)),                     # gli stenditoi restano in fila, col vento del mare
    (("floe_fish_rack", -12.9, 46.4), (-9.4, 45.3, 38)),
    (("floe_ice_saw", -14.55, 50.9), (-12.5, 59.0, 13.9)),
    (("floe_umiak_upturned", -18.7, 40.0), (-24.3, 8.0, 84)),               # a impeciare sulla riva, a nord del pontile
    (("floe_gear_rack", -30.7, 17.6), (-22.1, 11.9, 95)),                   # al riparo del muro di neve
    (("floe_barrel_nook", -30.0, 22.2), (-22.3, 17.1, 80)),
    (("floe_ice_auger", -28.96, 13.36), (-23.0, 2.6, 232.7)),               # dove si tagliano i blocchi
    (("floe_log_bundle", -16.6, 36.4), (-9.5, 35.8, 80)),
    (("floe_kayak", -21.08, 33.72), (-20.48, 25.52, 60)),                   # in secca, col suo posto di lavoro
    (("floe_breathing_hole", -30.4, 4.0), (-23.8, -2.8, 40)),
    (("floe_hole_marker", -27.8, 4.0), (-21.4, -0.6, 159.8)),
]
# lastre nella baia: (tipo, x, z, rotazione, scala, inclinazione). Fitte sotto il bordo, acqua scura in mezzo; libero il canale delle barche
FLOES = [("a", -14.6, 48.4, 200, 1.05, 0), ("a", -14.7, 43.0, 20, 0.8, 0), ("b", -12.7, 41.2, 130, 0.55, 0),
         ("cracked", -20.2, 45.9, 35, 0.65, 0), ("b", -17.4, 41.4, 10, 0.8, 0), ("a", -18.4, 37.2, 300, 0.8, 0), ("b", -20.6, 33.4, 50, 0.55, 0), ("broken", -23.8, 41.0, 200, 0.65, 0),
         ("a", -23.4, 32.0, 145, 0.55, 9.0), ("cracked", -27.0, 34.4, 100, 0.65, 0), ("b", -26.9, 28.6, 20, 0.8, 0), ("big", -31.6, 40.4, 60, 0.65, 0),
         ("a", -31.0, 7.4, 280, 0.55, 8.0), ("b", -29.0, 3.8, 15, 0.8, 0), ("a", -29.8, -3.6, 130, 0.55, 0), ("b", -33.4, -5.4, 60, 0.55, 0), ("a", -32.6, 12.6, 95, 0.8, 0)]
RIM_PLATES = 18                                                          # accavallate sull'orlo e alla deriva: meno di prima, perche' adesso si vedono
DRIFTING = 33
WORK_ROOM = 1.0                                                          # quanto le lastre dell'orlo stanno lontane da chi passa


@functools.lru_cache(maxsize=1)
def line():
    """La riva di Floe con la baia al posto del tratto fra i due ENDS."""
    old = coast.coast_line()
    first, last = (int(np.argmin(np.hypot(*(old - p).T))) for p in ENDS)
    return np.vstack([old[:first + 1], np.array(BAY, float), old[last:]]), first, len(BAY) + first + 1


@functools.lru_cache(maxsize=1)
def shore_field():
    """Distanza con segno dalla riva nuova, positiva sul ghiaccio: la stessa misura di coast.shape()."""
    return coast.offset_mask([tuple(p) for p in line()[0]] + coast.COAST[-1:], [(400, 400), (400, -400)])


def shore(x, z):
    f = shore_field()
    i, j = np.clip(z + HALF, 0, f.shape[0] - 1.001), np.clip(x + HALF, 0, f.shape[1] - 1.001)
    a, b = int(i), int(j)
    s, t = i - a, j - b
    return float((f[a, b] * (1 - t) + f[a, b + 1] * t) * (1 - s) + (f[a + 1, b] * (1 - t) + f[a + 1, b + 1] * t) * s)


def inside(x, z):
    return BOX[0] < x < BOX[2] and BOX[1] < z < BOX[3]


def carve(X, Z, h):
    """Toglie la banchisa a ovest della riva nuova: bordo a picco e fondale con lo stesso profilo di coast.shape()."""
    f = shore_field()
    box = (X > BOX[0]) & (X < BOX[2]) & (Z > BOX[1]) & (Z < BOX[3])
    out = np.maximum(-f - 0.4, 0)
    deep = SHELF - np.minimum(3.2 * out, 3.6) - 0.10 * np.minimum(out, 60) + 0.25 * np.sin(X * 0.31) * np.cos(Z * 0.27) * np.minimum(out / 8, 1)
    flat = SHELF + 0.05 + (h - SHELF - 0.05) * coast.smoothstep(0.6, 3.2, f)          # la neve si spiana arrivando all'orlo
    return np.where(box & (f < -0.4), np.minimum(h, deep), np.where(box & (f < 3.2) & (f >= -0.4) & (h < SHELF + 2), flat, h)).astype(np.float32)


def at(h, x, z):
    i, j = np.clip(z + HALF, 0, h.shape[0] - 1.001), np.clip(x + HALF, 0, h.shape[1] - 1.001)
    a, b = int(i), int(j)
    s, t = i - a, j - b
    return float((h[a, b] * (1 - t) + h[a, b + 1] * t) * (1 - s) + (h[a + 1, b] * (1 - t) + h[a + 1, b + 1] * t) * s)


def moved(x, z):
    return round(x + SHIFT[0], 2), round(z + SHIFT[1], 2)


def _walks(data):
    """Dove si cammina: sentieri e orme."""
    lines = [p["pts"] for p in data["paths"].values()] + [t["pts"] for t in data["tracks"]]
    out = []
    for pts in lines:
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2])))
            out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    return np.array(out)


def _edge():
    """I pezzi del bordo lungo la riva nuova, come in gen_camp.objects: il pezzo guarda il mare e arriva a toccare il vicino."""
    pts, first, last = line()
    for i in range(first, last):
        a, b = pts[i], pts[i + 1]
        n = float(np.linalg.norm(b - a))
        item = dict(k="floe_shelf_edge_400_" + "ab"[i % 2], x=round(float((a[0] + b[0]) / 2), 2), z=round(float((a[1] + b[1]) / 2), 2), yaw=round(math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])) + 180, 1),
                    zone="edge", y=SHELF + 0.04)
        if n > 4.2:
            item["s"] = round((n + 0.1) / 4.0, 2)
        yield item


def _broken(count, walks, taken):
    """Lastre accavallate sull'orlo: meta' sul ghiaccio e meta' in acqua, mai dove si cammina."""
    rng = np.random.default_rng(coast.SEED + 21)
    pts, first, last = line()
    out, tries = [], 0
    while len(out) < count and tries < 4000:
        tries += 1
        i = int(rng.integers(first, last))
        p = pts[i] + (pts[i + 1] - pts[i]) * rng.random()
        x, z = (float(v) for v in p + rng.normal(0, 0.9, 2))
        s, away = float(rng.choice([0.5, 0.75, 1.0], p=[0.45, 0.35, 0.2])), shore(x, z)
        near_walk = float(np.hypot(*(walks - (x, z)).T).min())
        if near_walk < WORK_ROOM + 1.6 * s or any(math.hypot(x - a, z - b) < 1.3 * s + r for a, b, r in taken):
            continue
        wet = away < 0.3
        if not wet and away < 0.8 * s:                                     # ne' sospesa nel vuoto ne' tutta sulla neve
            continue
        taken.append((x, z, 1.1 * s))
        out.append(dict(k="floe_ice_plate_" + str(rng.choice(["a", "b"])), x=round(x, 2), z=round(z, 2), yaw=round(float(rng.uniform(0, 360)), 1), zone="broken", s=s,
                        y=round(SEA + 0.1 if wet else SHELF + 0.05 - 0.12 * s, 2), pitch=round(float(rng.uniform(3, 14) if wet else rng.uniform(3, 9)), 1)))
    return out


def _reach(item):
    """Mezzo ingombro a terra (m), stretto: quanto deve stare lontano dall'orlo."""
    big = dict(floe_fish_rack=1.6, floe_fish_frame=1.6, floe_sled=1.4, floe_ice_saw=1.2, floe_sled_chest=1.0, floe_stall=1.8, floe_windbreak_300=1.3, floe_pack_sled=1.4, floe_bridge=2.4)
    return big.get(item["k"], 0.7) * item.get("s", 1.0) + 0.4


def _inland(x, z, want):
    """Il posto piu' vicino a `want` metri dall'orlo, salendo la distanza dalla riva."""
    for _ in range(200):
        if shore(x, z) >= want:
            break
        g = (shore(x + 0.5, z) - shore(x - 0.5, z), shore(x, z + 0.5) - shore(x, z - 0.5))
        n = math.hypot(*g) or 1.0
        x, z = x + 0.15 * g[0] / n, z + 0.15 * g[1] / n
    return round(x, 2), round(z, 2)


def _take(items, kind, x, z):
    """Il pezzo di quel tipo piu' vicino al punto, entro 1,5 m; None se un altro tema l'ha gia' spostato o tolto."""
    near = [(math.hypot(o["x"] - x, o["z"] - z), i) for i, o in enumerate(items) if o["k"] == kind]
    if near and min(near)[0] <= 1.5:
        return items[min(near)[1]]
    print("baia: non c'e' piu'", kind, x, z)
    return None


def _paths(data):
    root = (-26.86, 18.4)
    turn = math.radians(-76.0)
    out = (math.sin(turn), math.cos(turn))
    deck = lambda along: [round(root[0] + out[0] * along, 2), round(root[1] + out[1] * along, 2)]
    walk = data["paths"]["jetty_walk"]
    walk["pts"] = [walk["pts"][0], [-12.4, 26.4], [-14.5, 24.3], [-17.9, 19.6], [-23.6, 19.6], deck(-1.5), deck(3), deck(9), deck(3), deck(-2.5)]
    walk["length_m"] = round(sum(math.dist(a, b) for a, b in zip(walk["pts"], walk["pts"][1:])))
    # orme: via quelle che finirebbero in acqua, e le nuove fra pontile, fuoco, kayak e taglio del ghiaccio
    kept = [t for t in data["tracks"] if t["kind"] != "boots" or not any(inside(*p) and shore(*p) < 0.8 for p in t["pts"])]
    print("baia: orme rifatte", len(data["tracks"]) - len(kept))
    boots = lambda *pts: dict(kind="boots", pts=[list(p) for p in pts])
    kept += [boots((-25.2, 18.6), (-21.0, 21.0), (-16.6, 23.1), (-10.4, 27.1), (-3.6, 30.2), (-0.5, 32.4)), boots((-24.8, 19.6), (-20.4, 22.0), (-16.2, 24.2), (-10.0, 28.3), (-4.0, 31.2), (-1.0, 33.2)),
             boots((-24.6, 17.4), (-26.4, 14.4), (-27.4, 12.6)), boots((-24.2, 16.6), (-23.4, 13.8), (-23.2, 6.4), (-22.8, 4.6)),
             boots((-22.6, 3.6), (-18.6, 3.2), (-15.4, 4.8), (-11.8, 7.6))]
    data["tracks"] = kept
    beaten = lambda pts, r: [[round(a[0] + (b[0] - a[0]) * i / n, 2), round(a[1] + (b[1] - a[1]) * i / n, 2), r] for a, b in zip(pts, pts[1:]) for n in [max(1, round(math.dist(a, b) / 1.7))] for i in range(n)]
    data["trodden"] = [t for t in data["trodden"] if not (inside(t[0], t[1]) and t[2] < 3 and (shore(t[0], t[1]) < 1.6 or (t[0] < -11 and 26 < t[1] < 30)))]
    data["trodden"] += beaten([(-25.4, 19.0), (-20.6, 21.6), (-16.2, 23.7), (-10.0, 28.0)], 1.8) + beaten([(-23.4, 17.0), (-23.3, 13.8), (-22.8, 5.4)], 1.3)
    ice = []
    for sheet in data["bare_ice"]:
        if inside(sheet[0], sheet[1]) and shore(sheet[0], sheet[1]) < 1.0:
            if sheet[1] > 30:
                continue
            sheet = [-23.8, -2.8, 2.6, 3.4]                                  # il ghiaccio scuro attorno al buco delle foche
        ice.append(sheet)
    data["bare_ice"] = ice


def dress(data, h):
    """Rimette a posto quello che la baia ha tolto da sotto i piedi: bordo, pontile, attrezzi, orme, lastre."""
    items = data["objects"]
    before = len(items)
    data["lines"]["coast"] = [[[round(float(v), 2) for v in p] for p in line()[0]]]
    _paths(data)
    done = set()
    for o in items:
        if o["zone"] == "jetty":
            o["x"], o["z"] = moved(o["x"], o["z"])
            done.add(id(o))
    for kind, x, z in WITH_JETTY:
        o = _take(items, kind, x, z)
        if o:
            o["x"], o["z"] = moved(o["x"], o["z"])
            done.add(id(o))
    for (kind, x, z), (nx, nz, yaw) in MOVES:
        o = _take([o for o in items if id(o) not in done], kind, x, z)
        if o:
            o.update(x=nx, z=nz, yaw=yaw)
            done.add(id(o))
    for spot in DROP:
        o = _take(items, *spot)
        if o:
            items.remove(o)
    # bordo vecchio e pezzi sparsi
    keep, edge, plates, drift = [], 0, 0, []
    placed = [o for o in items if id(o) in done]
    for o in items:
        x, z = o["x"], o["z"]
        if id(o) in done or o["zone"] == "edge" and not _old_stretch(x, z) or not inside(x, z) and o["zone"] != "drift":
            keep.append(o)
            continue
        away = shore(x, z)
        if o["zone"] == "edge":
            edge += 1
        elif o["zone"] == "broken" and _old_stretch(x, z, 4.0):
            plates += 1
        elif o["zone"] == "drift":
            (drift if -52 < x and -14 < z < 60 else keep).append(o)
        elif o["zone"] in SCATTERED and (away < 0.6 + 1.2 * o.get("s", 1.0) or any(math.hypot(x - p["x"], z - p["z"]) < (3.6 if "breathing" in p["k"] else 1.5) for p in placed)):
            pass
        else:
            if away < _reach(o):
                o["x"], o["z"] = _inland(x, z, _reach(o))
                print("baia: spinto dentro", o["k"], (x, z), "->", (o["x"], o["z"]))
            keep.append(o)
    walks = np.vstack([_walks(data), np.array(PLACES)])
    taken = [(o["x"], o["z"], 1.6) for o in keep if inside(o["x"], o["z"]) and o["zone"] not in ("edge", "drift")]
    keep += _edge()
    laid = _floes(drift, h)
    keep += _broken(min(plates, RIM_PLATES), walks, [*taken, *((o["x"], o["z"], 2.0 * o["s"]) for o in laid)])
    keep += laid
    data["objects"] = keep
    for spot in data["pois"]:
        if inside(spot["x"], spot["z"]) and shore(spot["x"], spot["z"]) < 1.5:
            spot["x"], spot["z"] = (-24.0, 0.6) if spot["id"] == "I12" else _inland(spot["x"], spot["z"], 2.0)
            spot["y"] = round(at(h, spot["x"], spot["z"]), 2)
            print("baia: luogo spostato", spot["id"], spot["x"], spot["z"])
    print("baia: bordo", edge, "->", len(list(_edge())), "pezzi; lastre dell'orlo", plates, "; alla deriva", len(drift), "->", len(laid), "; oggetti", before, "->", len(keep))


def _old_stretch(x, z, reach=2.6):
    """Vero vicino al tratto di riva sparito."""
    old = coast.coast_line()
    first, last = (int(np.argmin(np.hypot(*(old - p).T))) for p in ENDS)
    i = int(np.argmin(np.hypot(*((old[:-1] + old[1:]) / 2 - (x, z)).T)))
    return first <= i < last and np.hypot(*(old - (x, z)).T).min() < reach


def _floes(pool, h):
    """Le lastre alla deriva dello stesso tratto: quelle nel canale o addosso alle nuove se ne vanno, le piu' lontane dalla riva cedono il posto."""
    import extra_ice as ice
    sea = ice.Sea()
    sea.land = shore_field().repeat(2, 0).repeat(2, 1)[:1024, :1024] > 0
    root = (-26.86, 18.4)
    out = (math.sin(math.radians(-76)), math.cos(math.radians(-76)))
    spot = lambda along, side: (root[0] + out[0] * along + out[1] * side, root[1] + out[1] * along - out[0] * side)          # noqa: E731
    sea.used |= sea.stamp([spot(-4, -5), spot(-4, 5.4), spot(18, 5.4), spot(40, 9), spot(40, -4), spot(18, -4.5)])               # si esce in barca
    laid = []

    def lay(o):
        shape = ice.SHAPES[o["k"]]
        cut = sea.window(ice._turned(shape, o["x"], o["z"], o["yaw"], o["s"] * 1.05))
        box, foot = cut
        if (sea.used[box] & foot).sum() > 0.02 * foot.sum() or (sea.land[box] & foot).sum() > 0.14 * foot.sum():
            return False
        sea.used[box] |= foot
        laid.append(o)
        return True

    for kind, x, z, yaw, s, pitch in FLOES:
        o = dict(k="floe_ice_plate_" + kind, x=x, z=z, y=round(SEA + (0.12 if pitch else 0.03 * math.sin(x * 7 + z)), 2), yaw=yaw, zone="drift", s=s)
        if pitch:
            o["pitch"] = pitch
        if not lay(o):
            print("baia: lastra senza posto", kind, x, z)
    for o in sorted(pool, key=lambda o: -shore(o["x"], o["z"])):
        if len(laid) >= min(len(pool), DRIFTING):
            break
        lay(o)
    return laid


# dove lavora la gente alla riva (floe_people.json): qui niente lastre sull'orlo
PLACES = [(-25.17, 15.2), (-27.9, 15.1), (-27.9, 13.8), (-26.25, 14.0), (-26.8, 13.58), (-24.5, 4.62), (-22.2, 4.8), (-21.2, 4.48), (-20.6, 4.48), (-20.02, 26.68), (-19.03, 24.5), (-18.6, 26.7)]


if __name__ == "__main__":
    print(len(BAY), "punti, lati (m):", [round(math.dist(a, b), 1) for a, b in zip(BAY, BAY[1:])])
