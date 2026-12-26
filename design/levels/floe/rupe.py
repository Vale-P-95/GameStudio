"""Lo sperone della grotta di Floe (concept `10-floe-costa.jpg`): una sola massa di roccia bruna con la bocca di ghiaccio, la scala
che sale in diagonale dal campo e la vedetta in cima. Il modello e' `floe_rupe_spur` (tools/blender/village_kit/late_floe_rupe.py),
che legge da qui la forma: la stessa funzione da' la roccia, il terreno sotto e la zona da cui sparisce la vecchia parete.

gen_layout.py chiama carve() e dress() dopo il crepaccio, a oggetti gia' posati. Coordinate del livello, metri; solo numpy.
"""
import json
import math

import numpy as np

GROUND, LANDING, CREST = 11.2, 18.5, 29.9
WIDE = 1.35                                              # mezza larghezza utile della scala
# asse della scala: piede, pianerottolo sul sentiero dell'orlo, cima (35 gradi)
STAIRS = [(-4.0, -3.5, 11.25), (4.24, -9.76, LANDING), (6.15, -11.21, LANDING), (19.1, -21.06, CREST)]
CAVE, CAVE_WIDE, CAVE_HIGH, CAVE_DEEP = (24.0, -4.0), 8.3, 12.2, 13.5
# impronta: piede della roccia in senso orario dal piede della scala
FOOT = [(-5.2, -4.6), (-3.2, -2.2), (3.0, -3.6), (9.0, -3.2), (13.6, -1.6), (18, -2.6), (30, -2.6), (34.2, -1.8), (37.5, -5.5), (37.0, -23), (30, -27), (18, -28), (9.4, -26),
        (4.0, -23), (-3.2, -22), (-3.2, -17.4), (-1.6, -13.4)]
RIM = [(-2.2, -23), (-2.0, -16.8), (0.8, -13.0), (4.0, -10.6), (7.0, -12.9), (9.4, -15.6), (9.0, -23)]     # il ripiano su cui passa il sentiero dell'orlo
PEAK = [(9.6, -15.6), (12.0, -15.0), (20, -21), (20, -29), (10.6, -27), (8.6, -21)]                          # il dente di roccia dietro la scala
LOOKOUT = (24.6, -23.4)
TOP_WALK = [(19.1, -21.06), (21.4, -22.4), LOOKOUT]
RIM_JOIN = [(4.7, -13.6), (4.0, -20.8)]
TURN = [(5.2, -10.5), (3.9, -12.8), (4.0, -20.8)]             # chi cammina gira a meta' pianerottolo, fra i due capi del parapetto
CAMP = [(5.4, 0.3), (0.0, -0.6), (-5.2, -1.6)]              # dal campo al piede della scala, fra i massi e la fronte
PLACES = [("floe_great_brazier", (20.0, -23.6), 20, 1.35), ("floe_cairn", (25.0, -25.0), 30, 2.3), ("floe_banner_post", (30.2, -23.8), 8, 1.9)]
FLAME = 2.55                                             # altezza del fuoco nel braciere grande
ORIGIN = (24.0, GROUND, -5.0)                            # dove si posa il modello


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def outside(X, Z, poly):
    """Distanza con segno da un poligono: negativa dentro."""
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    best, inside = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / (dx * dx + dz * dz), 0, 1)
        best = np.minimum(best, np.hypot(X - ax - dx * t, Z - az - dz * t))
        inside ^= ((az > Z) != (bz > Z)) & (X < (bx - ax) * (Z - az) / ((bz - az) or 1e-9) + ax)
    return np.where(inside, -best, best)


def stair(X, Z):
    """Lungo la scala: quota dell'asse, distanza (positiva a destra di chi sale) e posizione in metri."""
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    best, high, side, along, run = np.full(X.shape, 1e9), np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape), 0.0
    for a, b in zip(STAIRS, STAIRS[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dz)
        t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / (n * n), 0, 1)
        off = np.hypot(X - a[0] - dx * t, Z - a[1] - dz * t)
        near = off < best
        sign = np.where(dx * (Z - a[1]) - dz * (X - a[0]) > 0, 1.0, -1.0)
        high, side, along = np.where(near, a[2] + (b[2] - a[2]) * t, high), np.where(near, off * sign, side), np.where(near, run + n * t, along)
        best = np.minimum(best, off)
        run += n
    return high, side, along


def top(X, Z):
    """Quota della roccia in ogni punto; sotto GROUND dove la roccia non c'e'."""
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    high, side, along = stair(X, Z)
    off = np.abs(side)
    foot = outside(X, Z, FOOT)
    # il dosso sopra la grotta: ciglio alto davanti, sale piano verso la vedetta
    dome = 26.2 + (CREST - 26.2) * ss(-4, -19, Z) - 0.85 * np.maximum(0, X - 32.5) - 0.10 * np.maximum(0, X - 27) + (0.55 * np.sin(X * 0.62 + 0.6) + 0.35 * np.sin(X * 1.37 + 2) - 0.7 * ss(22, 14, X)) * ss(-19, -9, Z)
    right = np.minimum(dome, high + 0.9 + 0.62 * np.maximum(0, off - 1.9))
    rock = np.where(side > 0, right, high - 0.35 - 1.05 * np.maximum(0, off - 1.9))
    rock = np.maximum(rock, np.where(outside(X, Z, RIM) < 6, LANDING - 0.02 - 3.4 * np.maximum(0, outside(X, Z, RIM)), -9))
    peak = np.minimum(29.3 - 0.8 * ss(14, 8, X), high + 0.8 + 1.9 * np.maximum(0, off - 1.8))
    rock = np.where(side < 0, np.maximum(rock, peak - 5.0 * np.maximum(0, outside(X, Z, PEAK))), rock)
    rock = np.where(np.hypot((X - 24.4) / 8.2, (Z + 24.4) / 4.6) < 1, np.maximum(rock, CREST - 0.1), rock)
    # la fronte: a picco, con lo zoccolo che si allarga
    rock = np.minimum(rock, GROUND - 0.4 + 6.5 * np.maximum(0, -foot - 0.25) + 1.1 * np.minimum(np.maximum(0, -foot), 1.2))
    lane = ss(WIDE + 0.75, WIDE + 0.15, off) * (foot < 3)
    return rock * (1 - lane) + (high - 0.30) * lane


def cave(X, Y, Z, grow=0.0):
    """Vuoto della grotta: negativo dentro (circa in metri)."""
    d = np.clip((CAVE[1] - Z) / CAVE_DEEP, 0, 1)
    k = 1 - 0.40 * d ** 1.35
    w, t = CAVE_WIDE * k + grow, CAVE_HIGH * k + grow
    q = (np.abs(X - CAVE[0]) / w) ** 2.2 + (np.maximum(0, Y - GROUND) / t) ** 2.2
    return np.maximum((q ** (1 / 2.2) - 1) * np.minimum(w, t), (CAVE[1] - CAVE_DEEP - grow) - Z)


def carve(X, Z, h):
    """Il terreno sotto lo sperone: ripiano dell'orlo e vedetta in superficie, il resto un metro dentro la roccia."""
    inside = ss(0.3, -1.0, outside(X, Z, FOOT))
    under = np.minimum(h, np.maximum(GROUND, top(X, Z) - 1.3))
    pit = (np.abs(X - CAVE[0]) < 8.6) & (Z < 0) & (Z > -18.6)
    under = np.where(X > 34, h, np.where(pit, GROUND, under))                      # a est il dosso si perde nel pendio
    out = h * (1 - inside) + under * inside
    rim = ss(0.2, -0.8, outside(X, Z, RIM))                                       # ripiano fra il pianerottolo e il vecchio ciglio
    out = np.where(rim > 0, np.maximum(out, GROUND) * (1 - rim) + (LANDING + 0.03) * rim, out)
    high, side, _ = stair(X, Z)                                                   # sotto la scala il terreno la segue: niente vuoti
    out = np.where((np.abs(side) < 1.3) & (outside(X, Z, FOOT) < -0.8), np.maximum(out, high - 0.9), out)
    deep = np.hypot((X - 24.6) / 8.2, (Z + 24.4) / 4.4)
    crest = ss(1.45, 0.96, deep) * ((Z < -19.4) | ~pit)
    out = np.where(Z < -19.4, np.maximum(out, h) * (1 - crest) + CREST * crest, out)
    out = np.where((np.abs(side) < 2.4) & (high > LANDING + 0.5), np.minimum(out, high - 0.6), out)   # la vedetta non buca gli ultimi gradini
    pool = np.hypot((X - 24) / 9.6, (Z - 0.8) / 5.6)                              # l'acqua chiara che esce dalla bocca
    return np.where(pool < 1.0, np.minimum(out, GROUND), out).astype(np.float32)


def covered(x, z):
    """Vero dove lo sperone prende il posto della vecchia parete scolpita."""
    return outside(x, z, FOOT) < 0.4


def shoulders(line):
    """Piede della rupe: la vecchia rientranza della scala lascia il posto alla fronte dello sperone."""
    a = next(i for i, p in enumerate(line) if abs(p[0] - 37) < 0.1 and abs(p[1] + 5) < 0.1)
    b = next(i for i, p in enumerate(line) if abs(p[0] + 2) < 0.1 and abs(p[1] + 17.6) < 0.1)
    return line[:a] + [[36.5, -3.5], [33.5, -1.6], [13.6, -1.4], [9, -3], [3, -3.4], [-5.2, -3.4], [-2.4, -13]] + line[b:]


def walk(h, pts):
    from gen_layout import walk as measured
    return measured(h, pts)


def dress(data, h):
    """Via la vecchia scala, il guscio della grotta e quel che resta sepolto; dentro lo sperone, la vedetta, i sentieri nuovi."""
    gone = ("floe_cliff_stairs", "floe_ice_cave")
    lookout = [("floe_brazier", -6.6, -21.6), ("floe_cairn", -3.5, -25.5), ("floe_banner_post", -1.0, -28.6)]
    near = lambda o, x, z, r: math.hypot(o["x"] - x, o["z"] - z) < r
    lanes = [STAIRS[0][:2], (-6.2, -1.6), (-1.0, 0.8)]
    keep = []
    for o in data["objects"]:
        if o["k"] in gone or any(o["k"] == k and near(o, x, z, 0.1) for k, x, z in lookout):
            continue
        reach = 0.5 + 0.8 * o.get("s", 1.0)
        if float(outside(o["x"], o["z"], FOOT)) < reach or any(near(o, *p, 1.9 + reach * 0.5) for p in lanes) or math.hypot((o["x"] - 24.6) / 10.5, (o["z"] + 24.4) / 6.5) < 1:
            continue
        if "crystals" in o["k"] and near(o, 24, 2, 15):                       # i cristalli della bocca li porta il modello
            continue
        keep.append(o)
    print("sperone: tolti", len(data["objects"]) - len(keep), "pezzi")
    put = lambda k, p, yaw, **more: dict(k=k, x=p[0], z=p[1], yaw=yaw, zone="rupe", **more)
    data["objects"] = keep + [put("floe_rupe_spur", (ORIGIN[0], ORIGIN[2]), 0, y=ORIGIN[1]), *(put(k, p, yaw, s=s) for k, p, yaw, s in PLACES)]
    data["decks"] = [d for d in data["decks"] if not (abs(d[1][0] - 4) < 0.1 and d[1][2] < 0) and d[0] != 9.6]
    old, fire = (-6.6, -21.6), PLACES[0][1]
    for key, at in (("lamps", FLAME + 0.4), ("fires", FLAME)):
        for q in data[key]:
            if math.hypot(q[0] - old[0], q[1] - old[1]) < 0.2:
                q[:3] = [*fire, at]
                if key == "lamps":
                    q[4:6] = [4.0, 22.0]
                else:
                    q[3] = 1.1
    data["trodden"] = [t for t in data["trodden"] if t[:2] not in ([4, -3], [-3.5, -25.5])] + [[-5.0, -2.4, 2.6], [*LOOKOUT, 4.0], [4.6, -14.0, 2.4]]
    data["bare_ice"] = [b for b in data["bare_ice"] if b[0] != 24]
    for lamp in data["lamps"]:                                                 # la grotta resta cobalto in fondo: luce piu' bassa e piu' fioca
        if lamp[0] == 24.0 and lamp[1] in (-13.0, -3.0):
            lamp[2:] = [1.6, "#3FC4F0", 3.0, 13.0] if lamp[1] < -10 else [1.8, "#4FD8F0", 1.6, 12.0]
    data["lines"]["bluff_foot"] = [shoulders([list(p) for p in line]) for line in data["lines"]["bluff_foot"]]
    paths, xy = data["paths"], lambda pts: [list(p[:2]) for p in pts]
    def path(name, pts, kind=None):
        paths[name] = dict(kind=kind or paths[name]["kind"], length_m=walk(h, pts)[0], pts=pts)
    camp = [p for p in paths["camp_walk"]["pts"] if p[1] > 6] + xy(CAMP) + [xy(STAIRS)[0]]
    path("camp_walk", camp)
    path("bluff_stairs", xy(STAIRS[:2]) + xy(TURN))
    path("lookout_stairs", xy(STAIRS[2:3]) + xy(TOP_WALK), "steps")
    path("cave_walk", paths["cave_walk"]["pts"])
    for leg in data["critical_path"]:
        if str(leg["leg"]) == "3":
            leg["pts"] = [list(p) for key in ("camp_walk", "bluff_stairs", "rim") for p in paths[key]["pts"]]
            size = walk(h, leg["pts"])[0]
            leg.update(length_m=size, steepest_deg=35)
    data["critical_path_total_m"] = sum(leg["length_m"] for leg in data["critical_path"])
    for p in data["pois"]:
        if p["id"] == "I07":
            p.update(x=LOOKOUT[0], z=LOOKOUT[1], y=round(float(h[round(LOOKOUT[1]) + 256, round(LOOKOUT[0]) + 256]), 2))
        if p["id"] == "I06":
            p["y"] = GROUND


def trim(path):
    """Toglie da un tratto di parete scolpita le facce che lo sperone ha preso (gen_rock.py, dopo sculpt)."""
    import struct
    import rock_sculpt as rock
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, body = json.loads(raw[20:20 + n]), raw[28 + n:]
    def read(i):
        a = doc["accessors"][i]
        kind = {5126: "<f4", 5121: np.uint8, 5125: "<u4"}[a["componentType"]]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(body, kind, a["count"] * {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]], v["byteOffset"]).reshape(a["count"], -1)
    pos, nrm, col, idx = (read(i) for i in range(4))
    faces = idx.reshape(-1, 3)
    mid = pos[faces].mean(1)
    left = faces[~covered(mid[:, 0], mid[:, 2])]
    if len(left) == len(faces):
        return 0
    ids, inverse = np.unique(left, return_inverse=True)
    rock.write_glb(path, pos[ids], nrm[ids], col[ids], inverse.reshape(-1))
    return len(faces) - len(left)
