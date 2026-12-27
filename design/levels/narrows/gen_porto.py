"""Narrows: il porto ricomposto sulla tavola 09 (`assets/art/concept/environments/09-narrows-porto.jpg`, vista principale).

Una sola collina ripida invece di file di case: pescheria su un pontile che sporge nella spiaggia, affumicatoio e faro sulla banchina,
due case-barca a 19,1 m, casa delle reti a 22,35 m, casa rosa lunga a 28,85 m sotto uno sperone col pino e un ponte di corda.
Telecamera della tavola: occhio (11; 25,5; 56,3), verso (28,1; 20,7; 9,3), fov 46 verticale, formato 1,16.

La semina di scogli, merci e piante di `gen_harbour.py` dipende dal terreno: per non spostarla in tutta la terra si calcola ancora
sul porto di prima, poi questo file scava (`carve`) e rimette al loro posto i pezzi (`apply`).
"""
import math

import numpy as np

import gen_strait as g
import gen_terraces as terraces

Q, P1, P2, P3, SPUR_Y = g.QUAY, g.LEDGE, g.T2, g.T4, g.TOP + 8.6      # 12,6  19,1  22,35  28,85  40,7
# ripiani nell'ordine in cui si tagliano: rettangolo (x0, z0, x1, z1), quota, lastricato
FLOORS = [
    ((25.4, -11.5, 36.0, -0.5), Q, True),                               # il pontile della pescheria, che sporge dalla banchina
    ((34.4, -27.0, 45.6, -16.8), Q, True), ((34.4, -17.0, 36.8, 20.0), Q, True), ((34.4, 8.8, 45.6, 27.0), Q, True),
    ((38.2, -16.0, 43.8, -0.4), P1, False), ((36.8, -3.4, 39.6, -0.4), P1, False), ((39.4, -9.0, 48.0, 6.0), P1, False),   # le case-barca
    ((46.0, 5.9, 66.0, 18.6), P2, False), ((64.6, -1.0, 74.0, 18.0), P2, True), ((62.4, -20.0, 67.2, 1.0), P2, True),      # le reti e il vicolo dietro
    ((44.4, -11.0, 55.6, -2.7), P3, False), ((48.4, -6.0, 63.2, 5.0), P3, False),        # la casa rosa
    ((44.0, -36.0, 58.0, -25.6), g.T1, True),                           # le capanne a nord, dietro lo sperone
    ((55.2, -14.2, 57.8, -7.3), SPUR_Y, False),                         # la spalla dello sperone dove arriva il ponte
    ((70.0, -10.0, 72.6, -7.2), SPUR_Y, False),                         # testa della scala: il capo del ponte
    ((33.5, -0.8, 36.0, 3.2), Q, True),                                 # l'angolo fra banchina e pontile, dove si taglia corto
]
RISE_1, RUN_1 = P1 - Q, 12.4 * (P1 - Q) / 8.6                           # la scala grande del quartiere rosa, in proporzione
#          piede, testa (x, z, quota), pezzo
CLIMBS = [((38.0, 8.6, Q), (38.0, 8.6 - RUN_1, P1)), ((56.6, 14.6, P2), (56.6, 14.6 - RUN_1, P3)), ((84.8, -8.6, g.TOP), (72.4, -8.6, SPUR_Y))]
STEPS = [((46.8, -0.8, P1), (46.8, -0.8 + g.RUN, P2)), ((45.0, -17.8, Q), (45.0, -17.8 - g.RUN, g.T1))]
STAIRS = [*CLIMBS, *STEPS, *g.STAIRS[3:]]                               # le prime tre scale del porto vecchio non ci sono piu'
BRIDGES = [g.BRIDGE, ((70.4, -8.6, SPUR_Y), (57.2, -8.6, SPUR_Y))]
TIP = (48.4, -17.4)                                                     # dove sta il pino

PATHS = {                                                               # sentieri cambiati, gli altri restano quelli di gen_layout.py
    "quay_walk": dict(kind="trail", pts=[(28.4, 24), (27.8, 16), (28.6, 10.5), (35.4, 10.5)]),
    "quay_north": dict(kind="street", pts=[(35.5, 10.5), (35.5, 0.6), (35.2, -13), (35.6, -24)]),
    "quay_south": dict(kind="street", pts=[(35.4, 10.5), (35.7, 16), (35.7, 20), (36.2, 24)]),
    "harbour_stairs": dict(kind="street", pts=[(35.4, 10.5), (38.0, 9.6), (38.0, -1.8), (39.6, -0.8), (45.4, -0.6), (46.8, -1.3), (46.8, 7.2), (53.8, 7.2), (54.0, 15.4),
                                               (56.6, 16.4), (64.6, 17.2), (66.9, 14.0), (66.6, 0.0), (66.2, -4.0), (66.2, -12.6), (70.2, -13.0), (70.2, -46)]),
    "north_beach": dict(kind="trail", pts=[(35.2, -13.5), (29.6, -13.5), (28.4, -17), (29.6, -24.6), (28.4, -30), (29.6, -44), (29.6, -68), (32, -76), (38, -82), (50, -74), (54.6, -61)]),
    "pink_house": dict(kind="street", pts=[(56.6, 16.4), (56.6, 3.8), (51.0, 3.4)]),
    "hut_lane": dict(kind="street", pts=[(35.6, -17.6), (44.9, -17.2), (45.0, -26.8), (50.4, -28.0)]),
    "spur_bridge": dict(kind="trail", pts=[(86.4, -8.6), (56.9, -8.6), (56.0, -12.8), (51.0, -16.0)]),
    "sail_terrace": dict(kind="street", pts=[(70.2, -46.0), (77.0, -44.6), (84.0, -41.0), (84.6, -32.0), (84.6, -13.4), (86.4, -10.8), (86.4, -6.4), (84.8, -3.6), (85.6, 2.0), (84.6, 10.0), (87.0, 12.0)]),
}

#        pezzo, x e z di prima -> x, z, yaw, quota, scala
MOVED = [
    (("coast_fishmonger", 41.2, -20.4), (29.5, -5.4, 12, Q, 1.3)), (("coast_quay_house", 42.0, 13.6), (39.6, 14.2, -8, Q, 1.17)),
    (("coast_boat_cabin_a", 49.0, -14.6), (42.0, 2.4, 176, P1, 1.2)), (("coast_boat_cabin_b", 48.8, -23.8), (40.6, -13.0, 6, P1, 1.25)),
    (("coast_net_house", 56.6, 14.6), (49.0, 11.0, -16, P2, 1.2)), (("coast_house_pink", 64.2, -8.6), (48.8, -7.7, -72, P3, 1.2)),
    (("coast_house_pink_long", 64.6, -20.6), (56.0, -3.6, -10, P3, 1.25)),
    (("coast_loft_house", 63.0, 14.4), (62.2, 11.4, -90, P2, 1.2)),
    (("coast_gallery_houses", 77.4, -10.4), (70.9, 13.4, -90, P2, 1.0)),    # porta alle stanze del tamburo e del sale: una deve restare
]
GONE_HOMES = [("coast_loft_house", 55.4, -19.0), ("coast_gallery_houses", 50.3, 13.8), ("coast_boat_cabin_b", 70.4, 12.6), ("coast_shell_house", 70.3, -6.4)]      # sotto lo sperone o la scala del ponte; altre uguali restano sulle terrazze
REMOVE = [
    ("coast_catch", 54.4, 8.0), ("coast_drying_rack", 44.4, -12.2), ("coast_drying_rack", 53.6, 6.2), ("marsh_fish_traps", 29.8, 12.2),
    ("coast_jar_cluster", 45.4, 18.0), ("sack_pile", 43.6, -10.6), ("sack_pile", 64.4, 4.0), ("basket", 38.2, 6.0), ("basket", 41.0, 3.2), ("coast_catch", 38.1, -6.2), ("coast_catch", 48.0, -8.6), ("barrel_water", 37.4, 17.9),
    ("coast_lavender", 38.8, 0.71), ("coast_lavender", 41.08, -5.25), ("coast_lavender", 39.61, -11.0),
    *[("coast_terrace_parapet", 82.4, z) for z in (-9.6, -6.6)], ("coast_awning", 40.0, -24.2), ("coast_quay_300_b", 44.4, -27.5),
    ("marsh_mooring_post", 24.0, -17.6), ("marsh_mooring_post", 23.6, 29.4), ("marsh_fish_traps", 30.4, -5.6), ("coast_rowboat_teal", 25.4, -20.0), ("marsh_laundry", 59.4, -30.4), ("coast_catch", 36.9, -14.6),
]
MOVE = [  # pezzo, x e z di prima -> x, z, yaw (None = com'era)
    # il mercato del pesce, tutto insieme verso nord
    (("coast_fish_stall", 40.4, -14.6), (40.4, -22.2, None)), (("coast_clay_oven", 43.4, -16.8), (43.4, -24.4, None)),
     (("coast_shell_stall", 40.5, -2.0), (42.1, -3.1, None)), (("marsh_lamp_post", 35.2, 3.4), (34.5, 0.4, None)), (("marsh_lamp_post", 47.4, -9.6), (44.2, -2.0, None)),
    (("marsh_lamp_post", 57.4, 6.6), (51.6, 16.4, None)), (("coast_salt_trough", 40.4, 9.0), (38.45, 19.4, None)),
    (("coast_smack", 23.4, 15.0), (21.2, 18.2, 22)), (("coast_rowboat_teal", 27.0, 26.6), (31.0, 15.2, 62)), (("coast_rowboat", 24.8, 3.0), (21.6, 6.4, -30)),
    (("coast_rowboat", 12.6, 36.0), (27.0, 32.2, 128)), (("coast_rowboat", 30.6, -9.4), (29.8, 6.9, 60)), (("barrel", 37.6, -10.2), (32.6, -1.2, None)), (("barrel", 38.2, -10.9), (33.3, -1.6, None)),
    (("crate_empty", 38.4, -9.4), (25.9, -6.0, 20)), (("crate_empty", 37.2, 6.4), (36.2, 24.6, 12)), (("barrel", 51.6, -10.2), (53.6, 1.4, None)), (("coast_drying_rack", 37.4, 19.0), (44.5, 19.47, 180)),
    (("barrel_water", 50.8, 6.6), (52.9, 13.6, None)), (("bench", 66.6, -2.2), (51.0, 4.2, 0)),
]


BIGGER = {"coast_smack": 1.35}                                          # la barca in secca e' il primo piano della tavola
SANDY = (9.0, -40.0, 48.0, 52.0)                                         # niente massi: sabbia pulita sotto il porto, come nella tavola
BEACH = (12.0, 21.0, 35.5, 50.0)                                        # la conca davanti al faro, prima quasi tutta sott'acqua
CREEK = [(33.0, 26.5), (29.0, 29.5), (26.0, 33.5), (23.5, 37.0), (18.0, 39.0), (11.0, 38.0)]     # il rivolo che si vede dall'alto


def _line(points, step):
    """Punti fitti lungo una spezzata."""
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(points, points[1:]) for t in np.arange(0, 1, step / math.dist(a, b))]


def carve(X, Z, h, noise):
    """Alza la collina, taglia i ripiani e le rampe. `noise`: i tre rumori di gen_layout (grande, medio, fine)."""
    big, mid, fine = noise
    rough = 0.7 * mid + 0.5 * fine
    zone = ((X > 24) & (X < 83) & (Z > -37) & (Z < 21)) | ((X > 11) & (X < 36) & (Z > 20) & (Z < 51))
    out = h.copy()
    out = np.where((X > 74) & (X < 82) & (Z > -20.5) & (Z < 0.5), np.minimum(np.maximum(out, 24.6 + 1.0 * (X - 74)), 33), out)
    # dietro il pontile e la banchina il terreno resta basso: lo sperone e i ripiani si alzano da qui
    low = (X > 34) & (X < 62.5) & (Z > -20.6) & (Z < 19)
    out = np.where(low, np.minimum(out, np.where(X < 46, Q, 20.0)), out)
    for r, level, _ in FLOORS:                                          # ogni ripiano e' un masso dai fianchi ripidi
        away = np.maximum(-g.box(X, Z, r), 0)
        out = np.where(away < 6, np.maximum(out, level - 7.0 * np.maximum(away - 0.2 + 0.5 * rough, 0)), out) if level > Q else out
    # lo sperone: una mensa larga dietro la casa rosa, col ciglio alto a ponente, e una spalla dove arriva il ponte
    egg = lambda cx, cz, hx, hz, r: np.hypot(np.maximum(np.abs(X - cx) - hx, 0), np.maximum(np.abs(Z - cz) - hz, 0)) - r
    away = np.maximum(np.minimum(egg(54.0, -16.2, 5.0, 2.6, 2.8), egg(55.4, -12.0, 1.0, 3.0, 2.0)) + 0.5 * rough, 0)
    crest = SPUR_Y + 1.5 * g.smoothstep(57.0, 49.0, X) + 0.12 * fine
    out = np.where(Z > -24, np.maximum(out, crest - 9.0 * away), out)
    ramp = np.interp(X, [72.4, 84.8], [SPUR_Y, g.TOP]) - 0.3            # la lama di roccia che porta la scala del ponte: di taglio, per non chiudere la vista dalla terrazza
    away = np.maximum(np.abs(Z + 8.6) - 1.3, 0) + np.maximum(70.2 - X, 0)
    out = np.where((X > 68) & (X < 84.8) & (Z > -13) & (Z < -4), np.maximum(out, ramp - 8.0 * away), out)
    # la sabbia arriva sotto i gradini della banchina
    out = np.maximum(out, np.minimum(10.66 - 0.05 * np.maximum(30.6 - X, 0), 11.3 - 0.35 * np.hypot(np.maximum(np.abs(X - 30.0) - 1.5, 0), Z - 10.5)))
    # la spiaggia della tavola: sabbia bagnata dal faro alle ancore, con un rivolo che esce verso il mare
    creek = np.min([np.hypot(X - x, Z - z) for x, z in _line(CREEK, 0.5)], axis=0)
    sand = 10.14 + 0.022 * np.maximum(X - 19, 0) + 0.07 * mid + 0.04 * fine
    x0, z0, x1, z1 = BEACH
    w = g.smoothstep(0, 5, X - x0) * g.smoothstep(0, 3, x1 - X) * g.smoothstep(0, 4, Z - z0) * g.smoothstep(0, 5, z1 - Z)
    out = out * (1 - w) + np.maximum(out, sand) * w
    w = g.smoothstep(3.2, 1.4, creek + 0.6 * mid + 1.7 * g.smoothstep(26.0, 33.0, X))              # si assottiglia verso la banchina
    out = out * (1 - w) + np.minimum(out, 9.5) * w
    for r, level, _ in FLOORS:
        w = np.clip(g.box(X, Z, r) + 0.5, 0, 1)
        out = out * (1 - w) + (level + 0.02 * fine) * w
    (bx0, bz, by), (bx1, _, _) = BRIDGES[1]                             # il vuoto sotto il ponte
    w = np.clip(np.minimum(np.minimum(X - bx1 - 0.6, bx0 - 0.6 - X), 2.4 - np.abs(Z - bz)) + 0.5, 0, 1)
    out = out * (1 - w) + np.minimum(out, by - 3.0) * w
    out = g.ramps(X, Z, out, CLIMBS, half=1.1)
    out = g.ramps(X, Z, out, [*STEPS, g.STAIRS[3], g.STAIRS[4]])
    for x, z0, z1, y in ((46.8, 7.0, 9.0, P2), (45.0, -28.0, -25.6, g.T1), (46.8, -2.6, -1.0, P1), (70.2, -13.6, -11.2, P2)):       # in cima e ai piedi delle scale il piano e' pieno anche ai lati
        w = np.clip(np.minimum(3.0 - np.abs(X - x), np.minimum(Z - z0, z1 - Z)) + 1.0, 0, 1)
        out = out * (1 - w) + y * w
    return np.where(zone, out, h)


def quay():
    """Il filo della banchina e i tre lati del pontile: pezzo, x, z, yaw."""
    kinds = {2: "coast_quay_300_deck", 4: "coast_quay_300_steps", 12: "coast_quay_300_steps", 14: "coast_quay_300_deck"}
    out = [(kinds.get(i, "coast_quay_300_" + "ab"[i % 3 == 1]), 33.9, -25.5 + 3 * i, -90) for i in range(18) if i not in (5, 6, 7, 8)]
    out += [("coast_quay_300_" + "ab"[i % 2], 24.9, -10.5 + 3 * i, -90) for i in range(4)]
    # la scala della banchina ("b") non sta davanti alla porta del pescivendolo
    out += [("coast_quay_300_" + "ab"[side and (i + side) % 2], 26.4 + 3 * i, z, yaw) for side, (z, yaw) in enumerate(((0.0, 0), (-12.0, 180))) for i in range(3)]
    return out


def _local(old, new, x, z):
    """Un punto accanto a una casa, dopo che la casa si e' spostata. old, new: x, z, yaw, scala."""
    a, b = math.radians(old[2]), math.radians(new[2])
    dx, dz, k = x - old[0], z - old[1], new[3] / old[3]
    u, w = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
    return new[0] + k * (u * math.cos(b) + w * math.sin(b)), new[1] + k * (-u * math.sin(b) + w * math.cos(b))


def apply(objects, before, ground):
    """Sposta, toglie e aggiunge i pezzi del porto; cio' che resta segue il terreno nuovo."""
    def find(kind, x, z):
        d, i = min((math.hypot(o["x"] - x, o["z"] - z), i) for i, o in enumerate(objects) if o["k"] == kind)
        if d > 0.6:
            raise SystemExit(f"gen_porto: {kind} vicino a ({x}, {z}) non c'e'")
        return i

    done = set()
    for key, (x, z, yaw, y, s) in MOVED:
        o = objects[find(*key)]
        o.update(x=x, z=z, yaw=float(yaw), y=round(y, 2), s=s)
        done.add(id(o))
    for key in GONE_HOMES + REMOVE:
        objects.pop(find(*key))
    for key, (x, z, yaw) in MOVE:
        o = objects[find(*key)]
        sunk = o["y"] - before(o["x"], o["z"]) if "boat" in key[0] else 0.0
        afloat = "boat" in key[0] and before(o["x"], o["z"]) < 9.4      # chi galleggia resta sul pelo dell'acqua
        o.update(x=x, z=z, y=o["y"] if afloat else round(ground(x, z) + sunk, 2))
        if yaw is not None:
            o["yaw"] = float(yaw)
        if key[0] in BIGGER:
            o["s"] = BIGGER[key[0]]
        done.add(id(o))
    objects[:] = [o for o in objects if not (o["zone"] == "quay" and abs(o["x"] - 33.9) < 0.1) and not (o["zone"] == "stairs" and o["x"] in (44.6, 55.4, 62.4))]
    for o in objects:                                                   # chi stava posato sul terreno ci resta
        if id(o) in done or o["zone"] in ("home", "quay", "stairs", "bridge") or not (24 < o["x"] < 84 and -37 < o["z"] < 21 or 11 < o["x"] < 36 and 20 < o["z"] < 51):
            continue
        a, b = before(o["x"], o["z"]), ground(o["x"], o["z"])
        if abs(a - b) > 0.05:
            if abs(o["y"] - a) < 0.6 * o.get("s", 1) + 0.2:
                o["y"] = round(o["y"] + b - a, 2)
            print("   segue il terreno:", o["k"], o["x"], o["z"], round(a, 2), "->", round(b, 2))

    def put(kind, x, z, yaw, y, zone, s=1.0):
        o = dict(k=kind, x=round(x, 2), z=round(z, 2), yaw=float(yaw), zone=zone, y=round(float(y), 2))
        if s != 1.0:
            o["s"] = round(s, 3)
        objects.append(o)

    for kind, x, z, yaw in quay():
        put(kind, x, z, yaw, Q - 2.0, "quay")
    for foot, head in CLIMBS:                                           # le due del porto salgono 6,5 m, quella del ponte 8,6
        kind, rise = ("coast_harbour_climb", RISE_1) if head[2] - foot[2] < 7 else ("coast_lee_climb", 8.6)
        put(kind, foot[0], foot[1], round(math.degrees(math.atan2(foot[0] - head[0], foot[1] - head[1]))), foot[2], "stairs", (head[2] - foot[2]) / rise)
    for foot, head in STEPS:
        put("coast_stairs", foot[0], (foot[1] + head[1]) / 2, 0 if head[1] < foot[1] else 180, foot[2], "stairs")
    (x0, z, y), (x1, _, _) = BRIDGES[1]
    put("forest_rope_bridge_18", (x0 + x1) / 2, z, 0, y, "bridge", (x0 - x1) / 18)
    put("mountain_cliff_pine", *TIP, -100, ground(*TIP) - 0.1, "tree", 1.5)


def homes(old):
    """La tabella HOMES di gen_harbour.py dopo gli spostamenti (la leggono luci, radure e massi)."""
    moved = {key: new for key, new in MOVED}
    out = []
    for kind, x, z, yaw, y in old:
        if (kind, x, z) in GONE_HOMES:
            continue
        new = moved.get((kind, x, z))
        out.append((kind, *new[:4]) if new else (kind, x, z, yaw, y))
    return out


#        comignoli: x, z di prima, casa di prima; bocca del camino nel modello (x, z, quota)
CHIMNEYS = [((42.8, 10.6), ("coast_quay_house", 42.0, 13.6), (-2.05, 0.55, 5.0)),
            ((50.6, -13.8), ("coast_boat_cabin_a", 49.0, -14.6), (0.75, -0.52, 5.15)), ((63.8, -9.4), ("coast_house_pink", 64.2, -8.6), (0.95, -0.75, 5.85)),
            ((63.0, -22.2), ("coast_house_pink_long", 64.6, -20.6), (-1.7, -0.45, 5.15))]


def lights(rows, objects, ground):
    """Lampioni e fumi seguono i pezzi spostati."""
    for key, (x, z, _) in MOVE:
        if key[0] == "marsh_lamp_post":
            for lamp in rows["lamps"]:
                if abs(lamp[0] - key[1]) < 0.05 and abs(lamp[1] - key[2]) < 0.05:
                    lamp[:2] = [x, z]
    moved = {key: new for key, new in MOVED}
    rows["smokes"][:] = [s for s in rows["smokes"] if min(math.hypot(s[0] - 70.9, s[1] + 5.4), math.hypot(s[0] - 50.0, s[1] - 10.2)) > 0.1]      # i comignoli delle case tolte
    for (x, z), home, (mx, mz, up) in CHIMNEYS:
        new = moved[home]
        nx, nz = _local((0, 0, 0, 1), (new[0], new[1], new[2], new[4]), mx, mz)
        for smoke in rows["smokes"]:
            if abs(smoke[0] - x) < 0.05 and abs(smoke[1] - z) < 0.05:
                smoke[:3] = [round(nx, 2), round(nz, 2), round(new[3] + up * new[4] - ground(nx, nz), 2)]


# niente pini ne' cespugli alti sulla collina e sul ciglio che la chiude: nella tavola sopra le case c'e' il cielo
CLEAR = [(52, -2, 9), (60, 0, 7), (54, -16, 9), (42, -4, 9), (40, -13, 6), (52, 12, 8), (62, 14, 7), (80, -14, 8)]
