"""Cedar Deep: il villaggio dei boscaioli al Timber Yard, dal concept `02-cedar-boscaioli.jpg` (approvato da
Valerio, 22/12/2026).

La pianta segue l'inquadratura della tavola: `u` verso destra e `v` in profondita' dal punto di vista, che sta
sulla strada d'ingresso a sud. Tre quote: cortile (0), terrazza di roccia e passerelle basse (+5), case sugli
alberi (+11). Le differenze sono quelle dei moduli: scala 2,5 m, chiocciola e scivolo 6 m, ponte di corda 18 m.
Misure in metri; le quote sono relative al cortile.
"""
import math

import numpy as np

from gen_gorge import _segment, yaw_along, yaw_climb

VIEW = (-27.0, 416.0)       # punto del terreno sotto l'occhio della tavola


def world(p):
    """Da (u, v) della tavola a (x, z) della mappa."""
    return (round(VIEW[0] + p[0], 2), round(VIEW[1] - p[1], 2))


def facing(du, dv):
    """Rotazione di un modulo che guarda verso (du, dv)."""
    return round(math.degrees(math.atan2(du, -dv)), 1)


ROAD_DROP, ROAD_HALF = 0.35, 1.7
ROAD = [world(p) for p in [(-11, -12), (-4, -5), (-4, 6), (-3.5, 14), (-3, 22), (-2, 30), (-3.5, 38), (-10, 46), (-22, 54), (-39, 66)]]
HUB = 4                     # punto di ROAD al centro del cortile
TERRACE = [world(p) for p in [(10.6, 29.5), (11, 24), (13, 20), (17, 17.8), (25, 15.6), (35, 14.6), (43, 22), (44, 40), (32, 52), (15, 50), (10.6, 42)]]
TERRACE_RISE = 5.0
TREE_RISE = 11.0
RING_REACH = 5.6            # dal centro del tronco al varco della passerella
BRIDGE = 18.0


def beyond(p, way, metres):
    """Punto a `metres` da `p` nella direzione `way` (u, v)."""
    n = math.hypot(*way)
    return (p[0] + way[0] / n * metres, p[1] + way[1] / n * metres)


LOW_WAY, HIGH_WAY = (0.985, -0.17), (0.965, 0.26)
CEDAR_A = (-12.5, 33.5)
CEDAR_B = beyond(CEDAR_A, HIGH_WAY, BRIDGE + 2 * RING_REACH)        # sulla terrazza, oltre il ponte alto
CEDAR_C = beyond(CEDAR_A, LOW_WAY, -BRIDGE - 2 * RING_REACH)        # nel bosco, oltre il ponte basso
CEDARS = [world(p) for p in (CEDAR_A, CEDAR_B, CEDAR_C)]
CEDAR_PAD = 5.5
RING_HOUSE_OUT = 5.7        # l'asse del tronco sta 5,7 m dietro la casa tonda
SLIDE = ((14.2, 20.6), (6.4, 11.5))         # dalla terrazza al cortile
STAIR = ((3.2, 33.0), (11.2, 33.0))         # due moduli da 2,5 m

# Case, attrezzi e cose del villaggio: modulo, (u, v), rotazione, quota relativa.
THINGS = [
    ("forest_loggers_house", (-11.4, 19.6), facing(0.3, -0.95), 0), ("forest_loggers_house", (2.0, 48.5), facing(-0.55, -0.83), 0),
    ("forest_tool_shed", (5.4, 22.6), facing(-0.25, -0.97), 0), ("forest_cliff_house", (22.4, 12.6), facing(-0.27, -0.96), 0),
    ("forest_bell_house", (17.0, 31.5), facing(-0.6, -0.8), 5), ("forest_gallery_house", (29.0, 23.2), facing(-0.25, -0.97), 5),
    ("forest_saw_trestle", (1.4, 12.2), -28, 0), ("forest_crane", (12.6, 13.6), facing(-0.6, -0.8), 0),
    ("forest_log_giant", (-12.6, 7.4), -30, 0), ("forest_log_giant", (-13.6, 10.4), -24, 0),
    ("forest_log_pile", (-19.5, 14.5), 35, 0), ("forest_log_pile", (-24.5, 9.5), 50, 0),
    ("forest_stump_axe", (-7.6, 7.2), 20, 0), ("forest_stump_axe", (-8.0, 13.0), 200, 0), ("forest_stump_axe", (17.6, 3.0), 110, 0),
    ("forest_fire_ring", (6.0, 5.2), 25, 0),
    ("handcart", (11.0, 8.4), 215, 0), ("lumber_rack", (11.0, 17.2), facing(-0.8, -0.6), 0), ("grindstone", (0.4, 19.6), 30, 0),
    ("spoke_barrel", (1.0, 25.6), 0, 0), ("barrel", (0.2, 24.7), 40, 0), ("cask", (15.4, 9.4), 80, 0), ("barrel", (16.4, 8.6), 10, 0),
    ("spoke_barrel", (17.2, 9.8), 60, 0), ("barrel", (16.6, 5.0), 0, 0), ("barrel_water", (-6.0, 16.0), 0, 0),
    ("woodpile", (-19.0, 20.6), 20, 0), ("woodpile", (-6.5, 47.0), 60, 0), ("basket_logs", (-4.6, 9.6), 0, 0), ("basket_logs", (3.4, 9.0), 40, 0),
    ("trestle", (4.2, 16.6), 15, 0), ("trestle", (5.8, 17.0), 25, 0), ("stool", (-6.4, 14.4), 0, 0), ("bucket", (-6.6, 15.4), 0, 0),
    ("bench", (-9.6, 13.6), facing(0.3, -0.95), 0), ("crate_empty", (18.8, 7.6), 20, 0), ("crate_apples", (19.6, 7.9), 55, 0),
    ("packs", (23.8, 17.2), 10, 5), ("barrel", (22.6, 18.4), 0, 5), ("cask_table", (18.4, 21.4), 30, 5), ("bench", (17.0, 22.6), 60, 5),
    ("basket_logs", (8.4, 8.8), 20, 0), ("basket_logs", (-10.2, 5.2), 70, 0), ("lumber_rack", (-17.6, 22.6), facing(-0.95, -0.3), 0),
    ("grindstone", (-5.2, 18.4), 70, 0), ("trestle", (-1.6, 9.6), 80, 0), ("bucket", (3.6, 3.4), 0, 0), ("pot_iron", (8.6, 3.6), 0, 0),
    ("stool", (8.8, 6.6), 0, 0), ("sack_pile", (17.8, 12.4), 40, 0), ("wheelbarrow_clay", (-1.2, 18.0), 120, 0), ("barrel", (10.2, 21.0), 0, 0),
    ("cask", (9.6, 19.8), 40, 0), ("coal_bin", (9.4, 26.4), 0, 0), ("spades", (1.4, 27.4), 90, 0), ("cart", (-7.6, 27.6), 24, 0),
    ("mushroom_logs", (-17.6, 16.0), 15, 0), ("drying_pole", (-17.0, 26.8), 20, 0), ("bench", (30.2, 18.4), facing(-0.25, -0.97), 5),
    ("skein_rack", (33.2, 17.9), facing(-0.25, -0.97), 5), ("crate_apples", (26.0, 18.2), 15, 5), ("pot_iron", (20.6, 22.4), 0, 5),
    ("stool", (18.0, 20.4), 0, 5), ("forest_lantern_post", (-6.4, 11.2), 30, 0), ("forest_lantern_post", (3.0, 29.8), -20, 0),
    ("forest_lantern_post", (12.6, 23.4), 10, 3.75), ("forest_lantern_post", (-6.2, 1.6), 60, 0), ("forest_lantern_post", (22.6, 17.4), 0, 5),
    # primo piano: attrezzi e legna attorno alla strada e al fuoco
    ("spoke_barrel", (8.6, 6.9), 15, 0), ("barrel", (9.3, 7.5), 80, 0), ("trestle", (-1.4, 6.4), 65, 0), ("forest_stump_axe", (1.2, 6.6), 250, 0),
    ("basket_logs", (-0.6, 8.0), 130, 0), ("woodpile", (3.2, 21.4), 165, 0), ("spades", (-6.4, 6.0), 40, 0), ("bucket", (2.4, 7.2), 0, 0),
    ("woodpile", (36.5, 21.5), 80, 5), ("spoke_barrel", (21.4, 27.0), 0, 5),
]
# Fuochi e lanterne: (u, v), altezza sul terreno, poi scala della fiamma oppure colore, energia e raggio.
FIRES = [((6.0, 5.2), 0.12, 0.75)]
LAMPS = [((-9.8, 14.9), 2.3, "#FFB45A", 2.4, 8.0), ((4.6, 19.4), 2.4, "#FFA94E", 2.6, 8.5), ((14.6, 26.8), 2.6, "#FFB45A", 2.4, 8.0),
         ((27.6, 18.4), 2.4, "#FFB45A", 2.6, 9.0), ((-0.6, 44.0), 2.3, "#FFB45A", 2.2, 8.0), ((21.4, 8.6), 2.2, "#FFB45A", 1.8, 7.0)]
LAMPS += [(p, 1.9, "#FFB45A", 2.2, 7.5) for kind, p, _, _ in THINGS if kind == "forest_lantern_post"]
# Mezze misure dei muri, per il verde ai loro piedi (il davanti resta libero).
FOOT = dict(forest_loggers_house=(4.6, 3.9), forest_tool_shed=(3.8, 2.5), forest_bell_house=(3.7, 3.6), forest_gallery_house=(5.6, 3.8))


# Terra battuta e segatura attorno a chi lavora: (u, v), raggio pieno, sfumatura. Il resto del cortile e' muschio e aghi.
EARTH = [((6.0, 5.2), 2.2, 2.2), ((-9.0, 16.4), 1.2, 2.0), ((4.8, 20.2), 1.8, 2.2), ((7.0, 10.5), 1.4, 2.4), ((14.0, 8.0), 1.0, 2.6), ((27.0, 18.2), 1.4, 2.0),
         ((12.8, 26.4), 1.0, 1.8), ((2.0, 32.8), 0.9, 1.6)]
SAWDUST = [((1.4, 11.8), 1.7, 2.0), ((-7.6, 7.6), 0.4, 1.6), ((-8.0, 13.2), 0.3, 1.4), ((-9.4, 7.2), 0.5, 1.8), ((10.4, 7.4), 0.3, 1.4)]
# Fumo dei comignoli: casa, punto della canna nel modulo (x, alto, z), larghezza dello sbuffo.
CHIMNEYS = dict(forest_loggers_house=(-2.08, 5.2, -0.55, 0.6))
PUDDLES = 11                # pozze nei solchi, dal primo tratto di strada in poi
RUT = 0.75                  # dal centro della strada a ognuno dei due solchi


def paint():
    """Macchie dipinte nel terreno [x, z, raggio, sfumatura] e i due solchi dei carri."""
    def ruts(side):
        pts = []
        for (x0, z0), (x1, z1) in zip(ROAD[:-2], ROAD[1:-1]):
            n = math.hypot(x1 - x0, z1 - z0)
            for i in range(0, int(n), 2):
                wander = 0.25 * math.sin((z0 + i) * 0.7) + RUT * side
                pts.append([round(x0 + (x1 - x0) * i / n - (z1 - z0) / n * wander, 2), round(z0 + (z1 - z0) * i / n + (x1 - x0) / n * wander, 2)])
        return pts
    return dict(earth=[[*world(p), core, soft] for p, core, soft in EARTH], sawdust=[[*world(p), core, soft] for p, core, soft in SAWDUST],
                ruts=[ruts(-1), ruts(1)])


def smokes():
    """Comignoli accesi [x, z, altezza sul terreno, larghezza] e fumo del fuoco da campo."""
    out = [[*world(FIRES[0][0]), 1.5, 0.45]]
    for kind, p, yaw, _ in THINGS:
        if kind in CHIMNEYS:
            (lx, up, lz, size), a, (x, z) = CHIMNEYS[kind], math.radians(yaw), world(p)
            out.append([round(x + lx * math.cos(a) + lz * math.sin(a), 2), round(z - lx * math.sin(a) + lz * math.cos(a), 2), up, size])
    return out


def puddles():
    """Pozze [x, z, lunghezza, larghezza, rotazione] nei due solchi, lunghe nel verso della strada."""
    rng, out, ruts = np.random.default_rng(12), [], paint()["ruts"]
    for i in range(PUDDLES):
        rut = ruts[i % 2]
        k = 1 + int(i * (len(rut) * 0.55) / PUDDLES)
        (x0, z0), (x1, z1) = rut[k], rut[k + 1]
        out.append([round((x0 + x1) / 2, 2), round((z0 + z1) / 2, 2), round(float(rng.uniform(1.5, 3.4)), 2), round(float(rng.uniform(0.7, 1.25)), 2),
                    yaw_along((x0, z0), (x1, z1))])
    return out


def lines():
    """Linee lungo cui cresce il verde: retro e fianchi delle case, piede della terrazza, strada."""
    feet = []
    for kind, p, yaw, _ in THINGS:
        if kind in FOOT:
            (hx, hz), a, (x, z) = FOOT[kind], math.radians(yaw), world(p)
            feet.append([[round(x + lx * math.cos(a) + lz * math.sin(a), 2), round(z - lx * math.sin(a) + lz * math.cos(a), 2)]
                         for lx, lz in ((hx, hz), (hx, -hz), (-hx, -hz), (-hx, hz))])
    front = [world(p) for p in [(10.6, 42), (10.6, 35.6)]], TERRACE[:6]
    return dict(house_foot=feet, terrace_foot=[[list(p) for p in line] for line in front], yard_road=[[list(p) for p in ROAD[:8]]])


def polygon_distance(X, Z, points):
    """Distanza con segno dal bordo di un poligono: positiva dentro."""
    inside = np.zeros(X.shape, dtype=bool)
    away = np.full(X.shape, 1e9, dtype=np.float32)
    for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]):
        away = np.minimum(away, _segment(X, Z, (x0, z0), (x1, z1))[0])
        crosses = (z0 > Z) != (z1 > Z)
        inside ^= crosses & (X < (x1 - x0) * (Z - z0) / ((z1 - z0) or 1e-9) + x0)
    return np.where(inside, away, -away)


def shape(X, Z, h, yard):
    """Cortile piano, terrazza con parete di roccia sui lati che si vedono, strada incassata; `yard` e' la quota del cortile."""
    U, V = X - VIEW[0], VIEW[1] - Z
    edge = polygon_distance(X, Z, TERRACE)
    rock = 0.35 * np.sin(V * 0.9) + 0.25 * np.sin(U * 1.7 + 1.0)
    front = np.maximum(np.clip((17 - U) / 4.0, 0, 1), np.clip((25 - V) / 4.0, 0, 1) * np.clip((40 - U) / 4.0, 0, 1))
    run = 1.1 * front + 12.0 * (1 - front)                          # parete davanti, pendio dolce dietro
    t = np.clip((edge + run - rock * front * 0.5) / run, 0, 1)
    top = yard + TERRACE_RISE
    h = np.maximum(h, h * (1 - t) + top * t)
    h = np.where(edge > 0, top, h)
    for a, b in zip(ROAD[:-3], ROAD[1:-2]):
        d, _ = _segment(X, Z, a, b)
        h = np.minimum(h, yard - ROAD_DROP + np.maximum(d - ROAD_HALF, 0.0) * 0.3)
    for (x, z), level in zip(CEDARS, (-1.0, TERRACE_RISE, -1.0)):
        d = np.hypot(X - x, Z - z)
        w = np.clip((CEDAR_PAD + 3.0 - d) / 3.0, 0, 1)
        h = np.where(edge * (1 if level > 0 else -1) > 0.5, h * (1 - w) + (yard + level) * w, h)
    top_end, foot_end = world(SLIDE[0]), world(SLIDE[1])
    d, t = _segment(X, Z, top_end, foot_end)
    h = np.where((d < 1.5) & (t > 0.03), np.minimum(h, top + 1.0 - 6.0 * t - 0.8), h)
    h = np.where((d < 1.5) & (t > 0.75), np.maximum(h, yard - 0.3), h)
    d, t = _segment(X, Z, world(STAIR[0]), world(STAIR[1]))
    w = np.clip(2.2 - d, 0, 1)
    return (h * (1 - w) + (yard + TERRACE_RISE * t - 0.25 * (t < 0.98)) * w).astype(np.float32)


def objects(yard):
    """Moduli del villaggio per il layout."""
    out = []

    def put(kind, p, rise, yaw, on_ground=False):
        x, z = world(p)
        item = dict(k=kind, x=x, z=z, yaw=round(yaw, 1), zone="yard")
        if not on_ground:
            item["y"] = round(yard + rise, 2)
        if kind == "drying_pole":  # il modello ha l'origine in cima
            item["y"] = 11.9
        out.append(item)

    def middle(p, way):
        return beyond(p, way, RING_REACH + BRIDGE / 2)

    low, high = yaw_along((0, 0), (LOW_WAY[0], -LOW_WAY[1])), yaw_along((0, 0), (HIGH_WAY[0], -HIGH_WAY[1]))
    for x, z in CEDARS:
        out.append(dict(k="giant_cedar", x=x, z=z, yaw=0, zone="yard"))
    put("forest_rope_bridge_18", middle(CEDAR_A, LOW_WAY), TERRACE_RISE, low)
    put("forest_rope_bridge_18", middle(CEDAR_C, LOW_WAY), TERRACE_RISE, low)
    put("forest_rope_bridge_18", middle(CEDAR_A, HIGH_WAY), TREE_RISE, high)
    # chiocciole: arrivano al varco di sinistra (+180), dove il ponte non parte
    for cedar, foot, turn in ((CEDAR_A, -1.0, low), (CEDAR_C, -1.0, low), (CEDAR_A, TERRACE_RISE, high), (CEDAR_B, TERRACE_RISE, high + 180)):
        put("forest_trunk_ring_hatch", cedar, foot + 6.0, turn + 180)
        put("forest_spiral_stair", cedar, foot, turn + 180)
    left, right = (-HIGH_WAY[0], -HIGH_WAY[1]), HIGH_WAY
    put("forest_ring_house", beyond(CEDAR_A, left, RING_HOUSE_OUT), TREE_RISE, facing(*left))
    put("forest_ring_house", beyond(CEDAR_B, right, RING_HOUSE_OUT), TREE_RISE, facing(*right))
    for kind, p, yaw, rise in THINGS:
        put(kind, p, rise, yaw, not kind.startswith("forest_"))
    top, foot = world(SLIDE[0]), world(SLIDE[1])
    put("forest_log_slide", SLIDE[1], TERRACE_RISE + 1.0 - 6.0, yaw_climb(foot, top))
    for i in range(2):
        put("forest_root_stairs", (STAIR[0][0] + 4.0 * i, STAIR[0][1]), 2.5 * i, yaw_climb(world(STAIR[0]), world(STAIR[1])))
    return out


def decks(yard):
    """Superfici calpestabili sopra il terreno: ponti di corda e scala di radici."""
    out = []
    for start, way, rise in ((CEDAR_A, LOW_WAY, TERRACE_RISE), (CEDAR_C, LOW_WAY, TERRACE_RISE), (CEDAR_A, HIGH_WAY, TREE_RISE)):
        level = round(yard + rise, 2)
        out.append([*world(start), level, *world(beyond(start, way, RING_REACH + BRIDGE)), level, 0.9])
    out.append([*world(STAIR[0]), yard, *world(STAIR[1]), round(yard + TERRACE_RISE, 2), 1.4])
    return out


def lights():
    """Fuochi [x, z, altezza, scala] e lanterne [x, z, altezza, colore, energia, raggio] per il layout."""
    fires = [[*world(p), up, size] for p, up, size in FIRES]
    return fires, [[*world(p), *rest] for p, *rest in LAMPS]


def rooms():
    """Piazzole (x, z, raggio) senza alberi ne' cespugli."""
    out = [(*world(p), 6 if "house" in kind or "shed" in kind else 3) for kind, p, _, _ in THINGS if kind.startswith("forest_")]
    out += [(x, z, 7) for x, z in CEDARS] + [(*world(p), 4) for p in (*STAIR, *SLIDE)]
    return out + [(*world(p), 7) for p in [(0, 4), (2, 12), (1, 20), (8, 10), (12, 4), (17, 25), (24, 18), (20, 44)]]
