"""Eight Vales, il borgo della valle piu' bassa sul pendio, dal concept `06-eight-vales-borgo.jpg` (approvato da
Valerio, 22/12/2026).

`u` verso destra e `v` in profondita' da chi arriva dalle risaie. Sette ripiani in 26 m di salita, retti da muri
a secco in moduli da 3 m e uniti da scale da 3,25 m; a destra il vuoto sulle nuvole, a sinistra la rupe e il
ruscello che muove il mulino. Le quote sono relative alla piazza del forno.
"""
import math

import numpy as np

from gen_vale import STAIR_RISE, climb, curve, facing, line_field, ramps, segment, shelf, smoothstep

ORIGIN, BASE = (10.0, 0.0), 76.0
R = STAIR_RISE


def w(p):
    """Da (u, v) del borgo a (x, z) della mappa."""
    return (round(ORIGIN[0] + p[0], 2), round(ORIGIN[1] - p[1], 2))


# ripiani dal piu' basso al piu' alto: quota, poligono, lati con il muro (indici dei vertici di partenza) e file di muri
SHELVES = [
    dict(id="shop", y=-R, poly=[(6.5, -1.5), (20, -0.5), (22, 5), (21, 13), (8, 14.5), (6.5, 8)], walls=(0, 1, 2), rows=2),
    dict(id="oven", y=0.0, poly=[(-8.4, 0.4), (4.6, 0.4), (5.4, 6), (5.4, 15), (4, 18), (-9.6, 18), (-10.2, 9)], walls=(0, 1, 2), rows=1),
    dict(id="jar", y=0.2, poly=[(-23, 2), (-15.4, 2.6), (-15.0, 11), (-20, 13.5), (-25, 11)], walls=(0, 1), rows=1),
    dict(id="lane", y=R, poly=[(-5.6, 17.4), (1.2, 17.4), (8.2, 16.2), (22, 15.2), (23.4, 21), (22.4, 28.5), (8, 29), (-5.6, 28.5)], walls=(0, 2, 3, 4), rows=1),
    dict(id="mill", y=2.4, poly=[(-20.4, 18.8), (-11.8, 18.8), (-11.4, 27.4), (-20.4, 28)], walls=(0,), rows=1),
    dict(id="tea", y=3 * R, poly=[(-13.0, 30.2), (2.4, 30.2), (3.0, 37), (3.0, 41.4), (9.4, 42.2), (9.4, 46.6), (-15.4, 46.6), (-14.6, 38)], walls=(0, 1, 2), rows=2),
    dict(id="gate", y=3 * R, poly=[(13.8, 30.6), (22.6, 30.2), (24.4, 36), (22.6, 42), (14.0, 42)], walls=(0, 1, 2, 4), rows=2),
    dict(id="high", y=5 * R, poly=[(-13.4, 48.0), (4, 48.0), (19, 47.4), (21, 53), (18.4, 60.6), (10.4, 60.8), (3.8, 63.9), (-15.2, 63.9), (-19.4, 60), (-19.4, 44.0), (-15.0, 44.0)], walls=(0, 1, 2, 3), rows=2),
    dict(id="elder", y=7 * R, poly=[(-28, 64.2), (2.6, 64.2), (3.4, 61.4), (9.6, 61.4), (10.4, 68), (4, 78), (-27, 78)], walls=(0, 1, 2, 3, 4), rows=3),
]
# scale: piede e testa (u, v, quota)
STAIRS = [((-1.6, -8.2, -R), (-1.6, -0.4, 0.0)), ((2.2, 9.6, 0.0), (4.6, 17.02, R)), ((6.4, 27.6, R), (6.0, 35.39, 2 * R)), ((6.0, 36.6, 2 * R), (5.8, 44.4, 3 * R)),
          ((2.6, 46.6, 3 * R), (-5.2, 46.6, 4 * R)), ((-6.4, 46.6, 4 * R), (-14.2, 46.6, 5 * R)), ((-13.6, 62.5, 5 * R), (-5.8, 62.5, 6 * R)), ((-4.6, 62.5, 6 * R), (3.2, 62.5, 7 * R)),
          ((8.6, 8.6, -R), (8.6, 16.4, 0.0))]
STAIRS.pop()                                                                # la bottega si raggiunge dal piede della prima scala
LINKS = [[(6.0, 35.39, 2 * R), (6.0, 36.6, 2 * R)], [(-5.2, 46.6, 4 * R), (-6.4, 46.6, 4 * R)], [(-5.8, 62.5, 6 * R), (-4.6, 62.5, 6 * R)],
         [(-1.6, -9.5, -R - 0.1), (-1.6, -8.2, -R)], [(-1.6, -9.3, -R), (4.0, -4.6, -R), (8.5, 1.0, -R)], [(5.8, 44.4, 3 * R), (4.0, 45.0, 3 * R)], [(-14.2, 46.6, 5 * R), (-15.7, 46.9, 5 * R), (-15.4, 50.0, 5 * R)], [(3.2, 62.5, 7 * R), (5.2, 62.9, 7 * R), (4.6, 66.4, 7 * R)]]
# ruscello, dalla rupe al torrente delle risaie: (u, v, quota del letto)
BROOK = [(-22.0, 46.0, 14.5), (-20.0, 36.0, 12.6), (-17.6, 31.2, 11.2), (-16.6, 28.9, 3.0), (-14.6, 17.4, 0.6), (-12.8, 14.0, -0.5), (-12.7, 6.5, -1.0), (-12.2, 1.0, -1.7), (-10.8, -1.4, -4.2)]
BROOK_HALF = 1.0
ARC = ((-12.7, 8.0), 0.12)
# sentieri oltre le case: cresta dei pini, belvedere e ritorno breve alle risaie
RIDGE = [(4.6, 66.4, 7 * R), (-1.0, 71.0, 7 * R), (-6, 79, 7 * R), (-15, 88, 23.8), (-24, 96, 25.4), (-20, 108, 29.5), (-6, 116, 33.5), (8, 121, 36.8), (17, 126, 38.5)]
WEST = [(-24, 72, 7 * R), (-38, 74, 19.6), (-44, 60, 14.0), (-40, 44, 9.0), (-46, 28, 4.6), (-40, 12, 0.6), (-30, 6, -0.6), (-19, 7, 0.2)]


def level_at(id):
    return next(s["y"] for s in SHELVES if s["id"] == id)


HOUSE_SIZE = 1.18                           # case grandi sui ripiani, come nella tavola: poco prato fra una e l'altra
HOUSES = [("mountain_bakery", (-4.4, 12.6), facing(0.35, -0.94), "oven"), ("mountain_corner_shop", (14.2, 7.0), facing(-0.42, -0.9), "shop"),
          ("mountain_house_green", (-1.4, 23.6), facing(0.25, -0.97), "lane"), ("mountain_house_red", (16.2, 22.8), facing(-0.4, -0.92), "lane"),
          ("mountain_water_mill", (-16.4, 23.4), facing(0.25, -0.97), "mill"), ("mountain_teahouse", (-6.0, 35.6), facing(0.15, -0.99), "tea"),
          ("mountain_gatehouse", (18.4, 35.8), facing(-0.2, -0.98), "gate"), ("mountain_house_balcony", (-3.6, 54.6), facing(0.1, -0.99), "high"),
          ("mountain_pavilion", (12.0, 53.6), facing(-0.35, -0.94), "high"), ("mountain_tea_shop", (-14.0, 71.2), facing(0.5, -0.87), "elder"),
          ("mountain_house_red", (6.0, 56.2), facing(0.0, -1.0), "high")]
# cose della vita di ogni giorno: oggetto, (u, v), rotazione, ripiano
THINGS = [
    ("barrel_water", (0.2, 10.6), 0, "oven"), ("crate_apples", (-1.0, 9.0), 20, "oven"), ("sack_pile", (-8.4, 9.4), 60, "oven"), ("woodpile", (-8.6, 13.2), 90, "oven"), ("big_jar", (3.2, 7.6), 0, "oven"),
    ("bench", (3.6, 4.2), -80, "oven"), ("basket", (-2.6, 8.4), 0, "oven"), ("spoke_barrel", (0.8, 11.8), 0, "oven"), ("pot", (-7.4, 7.4), 0, "oven"), ("pot", (-7.9, 6.7), 0, "oven"),
    ("crate_empty", (18.6, 6.4), 10, "shop"), ("crate_apples", (18.4, 4.4), -15, "shop"), ("barrel", (9.6, 6.0), 0, "shop"), ("barrel_water", (9.0, 7.0), 0, "shop"), ("basket_straw", (11.0, 1.8), 0, "shop"),
    ("table_set", (16.6, 1.6), 25, "shop"), ("big_jar", (19.6, 9.4), 0, "shop"), ("big_jar", (20.2, 8.4), 0, "shop"), ("packs", (8.4, 10.6), 40, "shop"), ("handcart", (12.6, 0.9), 70, "shop"),
    ("eight_vales_wine_vat", (-16.6, 9.8), 0, "jar"), ("eight_vales_wine_vat", (-19.4, 11.2), 40, "jar"), ("big_jar", (-16.4, 3.6), 0, "jar"), ("garden_plot_herbs", (-21.0, 4.0), 10, "jar"),
    ("barrel", (2.4, 21.4), 0, "lane"), ("pot", (2.6, 20.2), 0, "lane"), ("bench", (4.2, 25.2), -90, "lane"), ("basket", (12.0, 20.6), 0, "lane"), ("woodpile", (20.8, 25.4), 90, "lane"), ("crate_empty", (20.6, 19.2), 0, "lane"),
    ("spades", (12.2, 24.8), 40, "lane"), ("big_jar", (10.4, 26.8), 0, "lane"), ("pot", (11.4, 27.0), 0, "lane"), ("wheelbarrow_clay", (9.8, 18.6), 60, "lane"),
    ("sack_pile", (-12.8, 20.6), 0, "mill"), ("sack_pile", (-12.6, 22.4), 80, "mill"), ("barrel", (-12.8, 25.6), 0, "mill"),
    ("table_set", (0.4, 32.8), 0, "tea"), ("table_set", (-11.2, 32.6), 30, "tea"), ("pot", (-1.8, 31.4), 0, "tea"), ("pot", (-9.0, 31.4), 0, "tea"), ("big_jar", (-12.0, 36.6), 0, "tea"), ("bench", (-3.2, 43.6), 180, "tea"),
    ("barrel", (-9.6, 42.0), 0, "tea"), ("woodpile", (-12.6, 41.0), 90, "tea"), ("eight_vales_stone_lantern", (7.6, 43.4), 0, "tea"),
    ("mountain_banners", (21.4, 32.4), 70, "gate"), ("pot", (15.4, 32.2), 0, "gate"), ("pot", (16.2, 31.8), 0, "gate"), ("bench", (16.0, 40.4), 180, "gate"),
    ("table_set", (4.6, 51.6), 0, "high"), ("bench", (-9.4, 60.2), 180, "high"), ("mountain_banners", (17.6, 57.0), 60, "high"), ("garden_plot", (-14.6, 54.4), 90, "high"), ("garden_plot_beans", (-6.4, 59.6), 0, "high"),
    ("well", (-9.4, 51.4), 0, "high"), ("big_jar", (-17.4, 49.6), 0, "high"), ("barrel_water", (-7.8, 57.8), 0, "high"), ("woodpile", (-18.0, 58.0), 90, "high"), ("eight_vales_stone_lantern", (18.8, 50.4), 0, "high"),
    ("eight_vales_wine_vat", (-6.4, 73.8), 0, "elder"), ("eight_vales_wine_vat", (-8.0, 76.0), 0, "elder"), ("bench", (-5.0, 66.4), -20, "elder"), ("garden_plot_herbs", (-22.6, 67.4), 0, "elder"), ("garden_plot_squash", (3.4, 73.6), 0, "elder"),
    ("eight_vales_stone_lantern", (-10.6, 65.6), 0, "elder"), ("eight_vales_stone_lantern", (7.6, 66.0), 0, "elder"),
]
GREEN = [("mountain_maple_a", (-22.0, 14.6), 1.15), ("mountain_maple_a", (24.6, 14.0), 1.0), ("mountain_maple_b", (-9.2, 28.8), 1.3), ("mountain_maple_a", (-22.5, 40.0), 1.2), ("mountain_maple_a", (8.4, 74.6), 1.1),
         ("mountain_maple_b", (9.4, 45.8), 1.1), ("mountain_maple_a", (-25.4, 76.0), 1.1), ("mountain_maple_b", (21.6, 27.0), 1.2), ("mountain_cliff_pine", (23.0, 40.6), 1.2), ("mountain_cliff_pine", (21.6, 11.8), 1.15),
         ("mountain_cliff_pine", (20.6, 58.4), 1.3), ("mountain_bamboo_b", (-7.6, 27.0), 0.9), ("mountain_bamboo_a", (-24.0, 20.0), 0.95), ("mountain_bamboo_a", (12.8, 71.5), 1.0), ("mountain_bamboo_c", (0.6, 81.0), 1.0),
         ("mountain_bamboo_b", (22.4, 45.6), 0.9)]
PAVED = [("oven", [(-1.6, 1.8), (2.0, 2.2), (-1.6, 5.4), (2.2, 6.4), (-5.4, 5.6), (-8.0, 7.6)]), ("shop", [(8.6, 1.6), (12.4, 1.8), (9.2, 4.6)]), ("lane", [(5.0, 18.8), (6.4, 22.2), (6.4, 25.8), (10.0, 20.4), (2.0, 19.0)]),
         ("tea", [(-0.8, 44.2), (3.0, 44.0), (-4.8, 44.0), (-6.0, 31.0), (0.6, 40.2), (-2.4, 31.6)]), ("gate", [(16.6, 32.0), (20.0, 32.2)]), ("high", [(-15.6, 47.0), (-15.2, 50.8), (-3.4, 50.4), (0.6, 50.4), (8.0, 50.2), (4.4, 50.4), (-11.8, 50.6), (-12.8, 59.6)]),
         ("elder", [(4.6, 65.4), (2.0, 67.0), (-1.2, 67.4), (-5.4, 68.6)])]
FIRES = []
LANTERNS = [(-1.0, 3.6, 0, "#FFB45A"), (6.6, 4.6, 0, "#FFB45A")]


def inside(X, Z, points):
    """Distanza con segno dal bordo di un poligono: positiva dentro."""
    within, away = np.zeros(X.shape, bool), np.full(X.shape, 1e9, np.float32)
    for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]):
        away = np.minimum(away, segment(X, Z, (x0, z0), (x1, z1))[0])
        within ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / ((z1 - z0) or 1e-9) + x0)
    return np.where(within, away, -away)


def lift(points):
    return [(*w(p[:2]), BASE + p[2]) for p in points]


def shape(X, Z, h, mid, drop):
    """Pendio, ripiani, scale, ruscello e sentieri del borgo."""
    U, V = X - ORIGIN[0], ORIGIN[1] - Z
    ramp = BASE + curve(V, [(-14, -R - 0.4), (0, -2.4), (16, 0.6), (30, 3.4), (48, 9.6), (62, 15.6), (78, 22.4), (100, 25.5)], 5)
    rupe = np.maximum(-U - curve(V, [(0, 24), (14, 23), (30, 19), (48, 20), (70, 21), (90, 29)], 6), 0.0)          # la rupe a sinistra
    cliff = 2.4 * np.minimum(rupe, 7) + 0.7 * np.maximum(rupe - 7, 0) + 2.2 * mid * np.clip(rupe / 5, 0, 1)
    area = smoothstep(-16, -4, V) * smoothstep(118, 92, V) * smoothstep(-64, -36, U)
    h = h * (1 - area) + (ramp + cliff * smoothstep(2, 14, V) - drop) * area
    for spec in SHELVES:
        edge = inside(X, Z, [w(p) for p in spec["poly"]])
        top = BASE + spec["y"]
        soft = np.clip(1.0 + (edge + 0.2) / 5.0, 0, 1)                      # dietro si raccorda, davanti c'e' il muro
        h = np.where((edge < 0) & (h > top), np.minimum(h, top - edge * 2.2 + 0.12 * edge ** 2), h)
        h = np.where(edge > 0.75, top, h)
    for line in LINKS:
        d, y = line_field(X, Z, lift(line))
        k = np.clip(2.7 - d, 0, 1)
        h = h * (1 - k) + y * k
    for line in (RIDGE, WEST):
        h = shelf(X, Z, h, lift(line), 1.4, 1.5, 1.3, 10.0)
    h = ramps(X, Z, h, [tuple(lift(s)) for s in STAIRS], 1.7)
    d, y = line_field(X, Z, lift(BROOK))
    return np.where(d < 4.5, np.minimum(h, y + 1.7 * np.maximum(d - BROOK_HALF, 0.0)), h)


def objects():
    out = []

    def put(kind, p, yaw=0.0, y=None, s=1.0):
        x, z = w(p)
        item = dict(k=kind, x=x, z=z, yaw=round(yaw, 1), zone="village")
        if y is not None:
            item["y"] = round(BASE + y, 2)
        if s != 1.0:
            item["s"] = round(s, 2)
        out.append(item)

    rng = np.random.default_rng(606)
    for kind, p, yaw, id in HOUSES:
        put(kind, p, yaw, level_at(id), HOUSE_SIZE)
    for a, b in STAIRS:
        put("mountain_stairs", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), climb(a, b), a[2])
    for kind, p, yaw, id in THINGS:
        put(kind, p, yaw, level_at(id))
    x, z, yaw = 18.6, 17.6, 6
    put("clothesline_6", (x, z), yaw, level_at("lane") + 2.05)
    for side in (-2.96, 2.96):
        put("fence_post", (x + side * math.cos(math.radians(yaw)), z + side * math.sin(math.radians(yaw))), yaw, level_at("lane"), 1.75)
    for kind, p, s in GREEN:
        put(kind, p, 0 if "pine" in kind else rng.uniform(0, 360), None, s)
    for id, spots in PAVED:
        for i, p in enumerate(spots):
            put("mountain_paving_" + "ab"[i % 2], p, 90 * int(rng.integers(4)) + rng.uniform(-6, 6), level_at(id) + 0.02)
    # ponte coperto fra casa da te' e torretta, sopra la scala
    for u in (5.4, 11.4):
        put("mountain_covered_bridge", (u, 35.6), 0, 3 * R)
    for u in (2.8, 14.0):
        put("mountain_bridge_pillar", (u, 35.6), 90, 3 * R)
    put("mountain_bridge_arc", ARC[0], 0, ARC[1])
    # muri a secco dei ripiani
    for spec in SHELVES:
        poly = spec["poly"]
        middle = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
        for i in spec["walls"]:
            a, b = poly[i], poly[(i + 1) % len(poly)]
            size = math.hypot(b[0] - a[0], b[1] - a[1])
            du, dv = (b[0] - a[0]) / size, (b[1] - a[1]) / size
            nu, nv = dv, -du
            if (a[0] - middle[0]) * nu + (a[1] - middle[1]) * nv < 0:
                nu, nv = -nu, -nv
            n = max(1, round(size / 2.95))
            for row in range(spec["rows"]):
                for j in range(n):
                    t = (j + 0.5) / n
                    p = (a[0] + (b[0] - a[0]) * t + nu * (0.1 + 0.3 * row), a[1] + (b[1] - a[1]) * t + nv * (0.1 + 0.3 * row))
                    if any(stair_gap(p, s) for s in STAIRS) or brook_gap(p):
                        continue
                    put("mountain_retain_300_" + rng.choice(("straight", "b", "c")), p, facing(nu, nv) + rng.uniform(-1.5, 1.5), spec["y"] - 3.0 * (row + 1) + 0.02)
                    if row == 0 and spec["id"] != "mill" and lane_gap(p):                   # sponda bassa coperta di muschio sul ciglio
                        q = (a[0] + (b[0] - a[0]) * t + nu * 0.05, a[1] + (b[1] - a[1]) * t + nv * 0.05)
                        put("mountain_retain_120_" + rng.choice(("straight", "b")), q, facing(nu, nv) + rng.uniform(-2, 2), spec["y"] - 1.04)
    # muretti lungo la prima scala e il ciglio, fiori ai piedi dei muri
    for p, way in (((-4.6, -1.4), (0, -1)), ((-4.8, -4.4), (-1, 0)), ((1.6, -4.4), (1, 0))):
        put("mountain_retain_120_b", p, facing(*way), -R + 0.6)
    for _ in range(170):
        spec = SHELVES[rng.integers(len(SHELVES))]
        i = int(rng.choice(spec["walls"]))
        a, b = spec["poly"][i], spec["poly"][(i + 1) % len(spec["poly"])]
        t, off = rng.random(), rng.uniform(-1.7, -1.0) if rng.random() < 0.5 else rng.uniform(1.2, 2.2)
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        nu, nv = (b[1] - a[1]) / size, -(b[0] - a[0]) / size
        p = (a[0] + (b[0] - a[0]) * t + nu * off, a[1] + (b[1] - a[1]) * t + nv * off)
        if not any(stair_gap(p, s) for s in STAIRS) and not brook_gap(p):
            put(rng.choice(("mountain_irises", "mountain_undergrowth_a", "mountain_undergrowth_b")), p, rng.uniform(0, 360), None, rng.uniform(0.6, 1.0))
    # cespugli, erbe alte e fiori sui ripiani: niente prato nudo fra le case
    street = [q for s in STAIRS for q in s] + [(0.4, 5.0), (6.4, 22.0), (4.0, 45.0), (-15.4, 50.0), (-13.4, 58.0), (6.0, 18.0), (6.4, 26.0)]
    placed = tries = 0
    while placed < 110 and tries < 20000:
        tries += 1
        spec = SHELVES[rng.integers(len(SHELVES))]
        us, vs = zip(*spec["poly"])
        p = (rng.uniform(min(us), max(us)), rng.uniform(min(vs), max(vs)))
        if inside(np.array([p[0]]), np.array([p[1]]), list(spec["poly"]))[0] < 0.9 or brook_gap(p) or any(stair_gap(p, s, 2.8) for s in STAIRS):
            continue
        if min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in street) < 3.2 or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 5.4 for _, q, _, _ in HOUSES):
            continue
        if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.7 for _, q, _, _ in THINGS) or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.5 for _, spots in PAVED for q in spots):
            continue
        placed += 1
        kind, low, high = (("mountain_undergrowth_b", 0.5, 1.0), ("mountain_undergrowth_a", 0.5, 0.9), ("mountain_irises", 0.8, 1.2), ("mountain_maple_b", 0.6, 1.0))[int(rng.choice(4, p=(0.5, 0.2, 0.2, 0.1)))]
        put(kind, p, rng.uniform(0, 360), None, rng.uniform(low, high))
    return out


def lane_gap(p, reach=2.4):
    """Vero se nessun sentiero scavalca qui il ciglio del ripiano."""
    ways = [[(-1.6, -9.3), (4.0, -4.6), (8.5, 1.0), (10.0, 3.0)], RIDGE, WEST]
    return all(segment(np.array([p[0]]), np.array([p[1]]), a[:2], b[:2])[0][0] > reach for line in ways for a, b in zip(line, line[1:]))


def stair_gap(p, stair, half=2.5):
    a, b = stair
    size = math.hypot(b[0] - a[0], b[1] - a[1])
    du, dv = (b[0] - a[0]) / size, (b[1] - a[1]) / size
    along, off = (p[0] - a[0]) * du + (p[1] - a[1]) * dv, abs((p[0] - a[0]) * dv - (p[1] - a[1]) * du)
    return off < half and -0.6 < along < size + 1.2


def brook_gap(p, reach=2.3):
    for a, b in zip(BROOK, BROOK[1:]):
        dx, dv = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dv) / (dx * dx + dv * dv)))
        if math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dv) < reach:
            return True
    return False


# luce di ogni casa: punto davanti alla porta (di lato, altezza, in fuori) e colore; camini accesi: (di lato, in dietro, altezza, larghezza)
DOOR_LIGHT = dict(mountain_bakery=(0.6, 1.5, 3.9, "#FF9A48", 2.6, 9.0), mountain_corner_shop=(0.2, 2.3, 3.9, "#FFB060", 1.5, 7.5), mountain_house_green=(1.4, 2.4, 3.7, "#FF6A3C", 1.4, 6.5),
                  mountain_house_red=(0.6, 2.3, 3.2, "#FFB060", 1.3, 6.5), mountain_water_mill=(0.2, 4.4, 3.8, "#FFB868", 1.4, 7.0), mountain_teahouse=(1.8, 2.6, 4.5, "#FF6A3C", 2.0, 9.0),
                  mountain_gatehouse=(0.8, 2.6, 3.0, "#FFB060", 1.2, 6.0), mountain_house_balcony=(0.4, 2.5, 3.3, "#FFB868", 1.4, 7.0), mountain_pavilion=(0.4, 2.8, 3.5, "#FFC478", 1.9, 8.0),
                  mountain_tea_shop=(1.2, 3.0, 4.9, "#FF7A44", 2.0, 9.0))
CHIMNEYS = dict(mountain_bakery=(1.1, -0.4, 5.0, 0.62), mountain_corner_shop=(-1.2, -0.3, 5.3, 0.42), mountain_teahouse=(-1.4, -0.4, 8.2, 0.5), mountain_house_balcony=(1.6, -0.3, 7.0, 0.42),
                mountain_tea_shop=(-1.6, -0.6, 9.4, 0.5))
# ristagni sul lastricato dopo la pioggia: u, v, lunghezza, larghezza, rotazione
PUDDLES = [(-0.6, 4.6, 1.5, 0.8, 20), (2.4, 7.4, 1.1, 0.6, -35), (5.0, 21.6, 1.4, 0.7, 60), (11.0, 21.0, 1.2, 0.6, 10), (3.8, 45.4, 1.2, 0.6, 80), (2.0, 51.0, 1.4, 0.7, 15), (7.0, 3.0, 1.1, 0.6, 40)]


def beside(p, yaw, side, front):
    """Punto della mappa accanto a un modulo posato in `p` e girato di `yaw` gradi."""
    x, z = w(p)
    a = math.radians(yaw)
    return round(x + side * math.cos(a) + front * math.sin(a), 2), round(z - side * math.sin(a) + front * math.cos(a), 2)


def lights():
    """Lampade alle porte, fumo dei camini e ristagni, nel formato di VillageLights."""
    lamps, smokes = [], []
    for kind, p, yaw, _ in HOUSES:
        side, up, front, colour, energy, reach = DOOR_LIGHT[kind]
        lamps.append([*beside(p, yaw, side * HOUSE_SIZE, front * HOUSE_SIZE), round(up * HOUSE_SIZE, 2), colour, energy, reach])
        if kind in CHIMNEYS:
            side, front, up, wide = CHIMNEYS[kind]
            smokes.append([*beside(p, yaw, side * HOUSE_SIZE, front * HOUSE_SIZE), round(up * HOUSE_SIZE, 2), wide])
    return dict(lamps=lamps, smokes=smokes, fires=[], puddles=[[*w(p[:2]), *p[2:]] for p in PUDDLES])
