"""Il borgo sotto la rovina: ripiani irregolari a quote diverse, scalinata a zig-zag e ruscello.

Si disegna in coordinate locali (u, v): u verso destra per chi sale, v verso valle, origine al centro
della collina. Le quote sono metri sotto la corte della rovina. Concept: hollow-plains-insieme-borgo-sotto-rovina.jpg
"""
import math

HILL = (-430, -380)
AXIS = 44.0                                             # direzione della discesa (0 = sud, 90 = est)
APIARY = (24.0, 43.5, 9.6)                              # orto rotondo delle arnie: centro e raggio


def ring(c, r, a0, a1, n):
    """Punti di un arco; angolo 0 = verso valle, positivo verso destra."""
    return [(c[0] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# dal più basso al più alto: il successivo copre il precedente
SHELVES = [
    dict(id="foot", level=-7.5, poly=[(-44, 46), (-42, 63), (-22, 67), (0, 72), (17, 70), (22, 60), (12, 44), (-30, 44)]),
    dict(id="bank", level=-6.2, poly=[(9, 44), (12, 57), (22, 61), (35, 57), (39, 44), (34, 30), (14, 32)]),
    dict(id="lower", level=-5.0, poly=[(-41, 26), (-44, 42), (-39, 54), (-25, 57.5), (-13, 53.5), (-5, 56.5), (2, 55), (8, 50), (10, 36), (-30, 26)]),
    dict(id="apiary", level=-3.7, poly=ring(APIARY[:2], APIARY[2], 0, 337.5, 15)),
    dict(id="upper", level=-2.5, poly=[(-31, 14), (-35, 29), (-27, 39.5), (-15, 37.5), (-5, 41), (1, 45), (6.5, 42), (9.5, 36), (20, 34), (24, 22), (20, 8), (-20, 8)]),
    dict(id="court", level=0.0, poly=[(-24, 6), (-22, 20), (-10, 24.5), (0, 25.6), (9, 25), (16, 21.5), (23, 12), (23, -6), (-24, -6)]),
]
# scale: (u, v) del bordo da cui scendono, direzione di discesa in gradi locali, quota in cima
STAIRS = [((5, 52.5), 39.8, -5.0), ((-2, 43), -33.7, -2.5), ((5, 25.3), 4.0, 0.0)]
STEPS_FOOT = (12.6, 61.6)
LANE = [(18, 82), (15, 70), (12.4, 61.4), (8.9, 57.2), (5.0, 52.5), (2.6, 50.6), (-2.5, 49.6), (-5.4, 48.1), (-2, 43), (-0.4, 40.4), (3.2, 35.5),
        (5.4, 31.4), (5, 25.3), (4.6, 20), (0, 6)]
BROOK = [(-1.5, 19), (0.6, 24.6), (0.4, 28), (-3.2, 33), (-6.6, 37.5), (-8.0, 42), (-8.2, 46.5), (-5.6, 51.5), (-0.6, 54.0), (1.4, 58), (4.6, 63), (3, 70), (5, 80), (2, 96)]
# muri di contenimento: (altezza del modulo, quota del ripiano che reggono, spezzata percorsa con la valle a destra di chi guarda dall'alto)
WALLS = [
    (250, 0.0, [(-22, 20), (-10, 24.5), (0, 25.6), (9, 25), (16, 21.5), (23, 12)]),
    (250, -2.5, [(-35, 29), (-27, 39.5), (-15, 37.5), (-5, 41), (1, 45), (6.5, 42), (9.5, 36)]),
    (120, -2.5, [(9.5, 36), (20, 34)]),
    (250, -3.7, ring(APIARY[:2], APIARY[2], -42, 118, 9)),
    (120, -3.7, ring(APIARY[:2], APIARY[2], -96, -42, 3)),
    (250, -5.0, [(-44, 42), (-39, 54), (-25, 57.5), (-13, 53.5), (-5, 56.5), (2, 55), (8, 50)]),
    (120, -5.0, [(8, 50), (10, 40)]),
    (120, -6.2, [(9.6, 47), (12, 57), (22, 61), (35, 57)]),
]


def world(p):
    s, c = math.sin(math.radians(AXIS)), math.cos(math.radians(AXIS))
    return round(HILL[0] + p[0] * c + p[1] * s, 2), round(HILL[1] - p[0] * s + p[1] * c, 2)


def turn(deg):
    """Angolo locale (0 = verso valle, positivo verso destra) in imbardata del gioco."""
    return AXIS + deg


def near(p, line):
    best = 1e9
    for a, b in zip(line[:-1], line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz))
    return best


def on_stairs(p):
    for edge, deg, _level in STAIRS:
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        du, dv = p[0] - edge[0], p[1] - edge[1]
        if abs(du * c - dv * s) < 3.35 and -1.5 < du * s + dv * c < 7.0:
            return True
    return False


def retaining(s, rng):
    """I muri dei ripiani: si aprono alle scale e al ruscello, qualche modulo è già caduto."""
    for tall, level, line in WALLS:
        for a, b in zip(line[:-1], line[1:]):
            du, dv = b[0] - a[0], b[1] - a[1]
            length = math.hypot(du, dv)
            deg = math.degrees(math.atan2(-dv, du))             # la faccia guarda a valle
            nu, nv = math.sin(math.radians(deg)), math.cos(math.radians(deg))
            count = max(1, round(length / 2.9))
            for i in range(count):
                t = (i + 0.5) / count
                p = (a[0] + du * t + nu * 0.3, a[1] + dv * t + nv * 0.3)
                if on_stairs(p) or near(p, BROOK) < 1.5:
                    continue
                s.put("wall_retain_%d_straight" % tall, *world(p), turn(deg), shelf=level)
            if rng.random() < 0.5:
                p = (b[0] + nu * 2.6, b[1] + nv * 2.6)
                if not on_stairs(p) and near(p, BROOK) > 2.0 and near(p, LANE) > 2.4:
                    s.put("rubble", *world(p), rng.uniform(0, 360), 0.8, 0.7)


def place(s, rng, stream_kinds=("boulder", "field_rocks")):
    def put(k, u, v, deg=0.0, r=0.0, size=1.0, **extra):
        s.put(k, *world((u, v)), turn(deg), r, size, **extra)

    def house(k, u, v, deg, **extra):
        s.house(k, *world((u, v)), yaw=turn(deg), **extra)

    house("castle_keep", *(0.0, -11.0), -36, cellar=True)        # lo spigolo crollato guarda la salita
    put("castle_arch", 5, 23.0, 4)
    # mura della corte, poi il ramo che scende a sinistra lungo i ripiani
    for u, v, deg, k in [(-3.4, 23.2, -4, "arcade"), (-10.4, 21.8, -20, "broken"), (-17, 18.6, -30, "arcade"), (12.8, 21.2, 26, "broken"), (18.4, 16.4, 52, "arcade"),
                         (21.6, 9.6, 78, "broken"), (22.4, 2.6, 88, "arcade"), (-22.4, 13.0, -78, "broken"), (-23.2, 6, -88, "arcade"),
                         (-32.4, 20.5, -74, "arcade"), (-34, 27.4, -80, "broken"), (-41.6, 33.5, -80, "broken"), (-42.6, 40.6, -84, "arcade"), (-41.6, 47.6, -68, "broken")]:
        put("castle_wall_" + k, u, v, deg, 3.0)
    house("house_hill", -28.5, 44.0, 6)
    house("house_wavy", -15.6, 42.8, -8)
    house("house_stepped", -23.5, 30.5, -12)
    house("house_aframe", -11.2, 31.6, 10)
    house("dovecote", 14.5, 28.4, 0)
    house("apiary", APIARY[0] + 0.6, APIARY[1] - 2.6, -14)
    house("house_thatch", 28.5, 27.0, 62)
    retaining(s, rng)
    for edge, deg, level in STAIRS:
        a = math.radians(deg)
        put("stairs_ramp", edge[0] + 2.05 * math.sin(a), edge[1] + 2.05 * math.cos(a), deg, 2.6, shelf=level)
    # orto davanti alle case nella collina, panni, legna, steccato fra scala e ruscello
    for u, v, deg, size in [(-31, 51.4, 4, 1.0), (-27, 52.6, -7, 0.85), (-22.8, 51.6, 10, 1.05), (-34.6, 48.6, 20, 0.8), (21, 48.4, -30, 0.8), (26.4, 49.4, 12, 0.9)]:
        put("garden_plot", u, v, deg, 1.6, size)
    put("washing_line", -14.6, 49.4, 12)
    put("clothesline_6", -17.4, 27.2, -4)
    for k, u, v, deg in [("woodpile", -22.4, 41.8, 0), ("woodpile", -6.6, 29.4, 92), ("woodpile", 18.6, 26.8, 60), ("well", -2.7, 37.0, 0), ("barrel_water", -9.8, 46.4, 0),
                         ("bench", -31, 47.4, 0), ("table_set", -18.2, 33.8, 20), ("big_jar", -26.6, 34.4, 0), ("pot", -19.4, 34.6, 0), ("handcart", -10, 50.4, 70),
                         ("cart", 24.6, 66.0, 70), ("signpost", 18.4, 74, 20), ("basket", -24.8, 50, 0), ("spades", -20.2, 47.6, 0), ("wheelbarrow_clay", 28.4, 46.8, 30),
                         ("log_steps", 17.4, 36.2, 10), ("rocking_chair", -11.4, 46.6, -8), ("stone_table", 19.4, 43.6, 0)]:
        put(k, u, v, deg, 0.9)
    for u, v, deg in [(-1.6, 47.2, 62), (0.0, 56.2, -70), (3.4, 60.2, -56), (6.0, 64.2, -58)]:
        put("fence_a" if rng.random() < 0.5 else "fence_b", u, v, deg)
    for u, v, k, size in [(-38, 50.6, "tree_gold", 0.8), (17.6, 21.6, "tree_gold", 0.6), (33.6, 38, "tree_green", 0.9), (-27.4, 24.4, "tree_green", 0.7), (-9, 62.5, "thorn_tree", 1.5),
                          (30, 60, "walnut_tree", 0.8), (-3, 4, "tree_green", 0.7)]:
        put(k, u, v, u * 13, 2.2, size)
    for i, (a, b) in enumerate(zip(BROOK[:-1], BROOK[1:])):      # sassi sulle sponde
        for side in (-1, 1):
            t = rng.uniform(0.2, 0.8)
            du, dv = b[0] - a[0], b[1] - a[1]
            n = math.hypot(du, dv)
            p = (a[0] + du * t - side * dv / n * 1.25, a[1] + dv * t + side * du / n * 1.25)
            if near(p, LANE) > 2.0 and not on_stairs(p):
                put("field_rocks" if (i + side) % 3 else "rubble", *p, rng.uniform(0, 360), 0.0, rng.uniform(0.4, 0.75))
