"""Il borgo sotto la rovina: sei quote sul fianco ripido della collina, case incastrate nei terrazzamenti.

Si disegna in coordinate locali (u, v): u verso destra per chi sale, v verso valle, origine al centro
della collina. Le quote sono metri sotto la corte della rovina. Concept: hollow-plains-insieme-borgo-sotto-rovina.jpg
(richiesta di Valerio del 22/12/2026: stesso dettaglio e stessa resa del concept).
"""
import math

HILL = (-430, -380)
AXIS = 44.0                                             # direzione della discesa (0 = sud, 90 = est)
APIARY = (17.6, 23.4, 8.2)                              # orto rotondo delle arnie: centro e raggio
KEEP = dict(at=(3.0, -14.0), flat=8.6, foot=18.0, rise=4.6)


def ring(c, r, a0, a1, n):
    """Punti di un arco; angolo 0 = verso valle, positivo verso destra."""
    return [(c[0] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# dal più basso al più alto: il successivo copre il precedente
SHELVES = [
    dict(id="foot", level=-10.9, poly=[(-35, 32), (-34, 44), (-28, 54), (-8, 58), (8, 58), (20, 57), (33, 53), (33, 40), (20, 38), (9, 41), (6, 36), (-1, 32), (-20, 34)]),
    dict(id="bank", level=-7.6, poly=[(11, 34), (11.6, 40), (10, 47), (12.4, 51), (20, 52), (30, 48), (31, 38), (24, 34)]),
    dict(id="apron", level=-5.3, poly=ring(APIARY[:2], APIARY[2] + 2.3, -130, 130, 13)),
    dict(id="garden", level=-8.4, poly=[(-33, 26), (-32, 34), (-27, 40.5), (-14, 43), (-4, 41.5), (-1.2, 36), (-1.2, 26.5)]),
    dict(id="upper", level=-4.6, poly=[(-29, 12), (-30, 22), (-26, 26), (-16, 25.2), (-9, 24.5), (-2, 25.5), (1, 26), (4, 31.6), (10.4, 31.6), (9, 24), (7, 14), (-2, 11.5)]),
    dict(id="apiary", level=-3.0, poly=ring(APIARY[:2], APIARY[2], 0, 337.5, 15)),
    dict(id="dove", level=-2.2, poly=[(-23, 5.5), (-23, 10), (-12, 11), (0, 11.5), (7, 11.5), (9, 8), (8, 5)]),
    dict(id="court", level=0.0, poly=[(-21, -20), (-21, 3), (-8, 4), (8, 3.5), (12, 5), (22, 4), (24, -4), (22, -20)]),
]
# sentieri in pendenza: punti (u, v, quota) e mezza larghezza
RAMPS = [
    dict(half=1.7, pts=[(7.6, 30.6, -4.6), (5.6, 26, -4.5), (5.8, 19.5, -4.0), (9.3, 13.5, -2.6), (13.8, 8.2, -1.0), (15.4, 3, 0.0)]),
    dict(half=2.0, pts=[(2.4, 25.6, -4.7), (3.3, 28.6, -7.4), (1.9, 31.6, -8.2), (0.9, 34.4, -8.9), (2.5, 37.6, -9.9), (0.4, 42.6, -10.8)]),
]
# scale: (u, v) del bordo da cui scendono, direzione di discesa in gradi locali, quota in cima
STAIR_RISE, STAIR_RUN = 3.25, 7.8                       # stairs_worn_curve: gradoni ad arco, larghi 4,5 m
CREST_SIZE = 1.35                                       # le mura di cresta si toccano: rotte, ma continue come nel concept
STAIRS = [((7.6, 31.4), 2.0, -4.6), ((7.9, 40.4), -24.0, -7.85)]
LANE = [(12, 72), (8, 60), (4.5, 48.4), (6.3, 43.4), (7.9, 40.2), (7.8, 38.6), (7.6, 31.0), (5.6, 26), (5.8, 19.5), (9.3, 13.5), (13.8, 8.2), (15.4, 3), (14.0, -1.5)]
BROOK = [(-0.6, 13), (1.6, 18), (1.2, 21.5), (2.4, 25.6), (3.3, 28.6), (1.9, 31.6), (0.9, 34.4), (2.5, 37.6), (0.4, 42.6), (-4.6, 45.6), (-11, 47.4), (-19, 50.5), (-28, 58), (-36, 72)]
# muri di contenimento: (altezza del modulo, scala, quota del ripiano che reggono, spezzata percorsa con la valle a destra di chi guarda dall'alto)
WALLS = [
    (250, 1.0, -2.2, [(-23, 10), (-12, 11), (0, 11.5), (7, 11.5)]),
    (250, 1.5, -4.6, [(-30, 22), (-26, 26), (-16, 25.2), (-9, 24.5), (-2, 25.5), (1, 26)]),
    (250, 1.0, -3.0, ring(APIARY[:2], APIARY[2], -112, 124, 12)),
    (250, 1.0, -5.3, ring(APIARY[:2], APIARY[2] + 2.9, -78, 96, 9)),
    (250, 1.0, -8.4, [(-32, 34), (-27, 40.5), (-14, 43), (-4, 41.5), (-1.2, 36), (-1.2, 28)]),
    (250, 1.3, -7.6, [(11, 34), (11.6, 40), (10, 47), (12.4, 51), (20, 52), (30, 48)]),
]
# orti a filari sul ripiano delle case nella collina: (u, v, gradi, scala, specie); i primi si vedono dalla scala
GARDENS = [(-5.4, 37.4, 4, 1.0, ""), (-10.2, 38.8, -3, 1.0, "_squash"), (-15.2, 39.2, 3, 1.0, "_beans"), (-20.0, 38.2, -4, 0.95, "_herbs"), (-24.8, 36.8, 3, 1.0, "")]
# mura di cresta: dal mastio scendono ai due lati e chiudono il borgo (u, v)
CRESTS = [
    [(-7, -13), (-12.5, -8), (-17.5, -2.5), (-22, 3.5), (-26, 10), (-30, 16.5), (-33.5, 23.5), (-36.5, 30.5)],
    [(22, 5), (26.5, 10), (29.5, 16.5), (31, 23.5)],
    [(8.6, -7.6), (9.2, -1.6), (9.0, 4.4)],                # dal mastio al grande arco, che resta aperto sul cielo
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


def on_stairs(p, aside=3.0):
    for edge, deg, _level in STAIRS:
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        du, dv = p[0] - edge[0], p[1] - edge[1]
        if abs(du * c - dv * s) < aside and -1.5 < du * s + dv * c < STAIR_RUN - 0.6:
            return True
    return False


def facing_right(a, b):
    """Angolo locale della faccia di un muro che va da `a` a `b`, con la valle a destra."""
    return math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))


def retaining(s, rng):
    """I muri dei ripiani: si aprono alle scale, al sentiero e al ruscello, qualche pietra è già caduta."""
    for tall, size, level, line in WALLS:
        for a, b in zip(line[:-1], line[1:]):
            du, dv = b[0] - a[0], b[1] - a[1]
            deg = facing_right(a, b)
            nu, nv = math.sin(math.radians(deg)), math.cos(math.radians(deg))
            count = max(1, round(math.hypot(du, dv) / (2.9 * size)))
            for i in range(count):
                t = (i + 0.5) / count
                p = (a[0] + du * t + nu * 0.3, a[1] + dv * t + nv * 0.3)
                if on_stairs(p) or near(p, BROOK) < 1.3:
                    continue
                kind = rng.choice(("straight", "b", "b", "c", "c", "bulge"))
                s.put("wall_retain_%d_%s" % (tall, kind), *world(p), turn(deg + rng.uniform(-2, 2)), 0.0, size, shelf=level)
            if rng.random() < 0.6:
                p = (b[0] + nu * 1.7, b[1] + nv * 1.7)
                if not on_stairs(p) and near(p, BROOK) > 1.6 and near(p, LANE) > 2.6:
                    s.put("rubble", *world(p), rng.uniform(0, 360), 0.8, rng.uniform(0.4, 0.7))


def crests(s):
    """Mura rotte che scendono dal mastio: più alte vicino alla torre, sempre più basse verso valle."""
    for n, line in enumerate(CRESTS):
        for i, (a, b) in enumerate(zip(line[:-1], line[1:])):
            tall = "ccbbaba"[i] if n == 0 else "bba"[i]
            deg = facing_right(b, a)                                     # i moduli salgono verso il mastio
            p = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            s.put("castle_crest_" + tall, *world(p), turn(deg), 3.0, CREST_SIZE, span=round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2, 2))


def place(s, rng):
    def put(k, u, v, deg=0.0, r=0.0, size=1.0, **extra):
        s.put(k, *world((u, v)), turn(deg), r, size, **extra)

    def house(k, u, v, deg, **extra):
        s.house(k, *world((u, v)), yaw=turn(deg), **extra)

    house("castle_keep", *KEEP["at"], -30, cellar=True)           # lo spigolo crollato guarda la salita
    put("castle_arch_great", 15.0, 4.6, 14)
    crests(s)
    house("house_hill", -21.8, 29.4, 2, s=1.3)        # interni piu' ampi (Valerio, 23/12/2026)
    house("house_wavy", -7.4, 28.9, -4, s=1.3)
    house("house_stepped", -17.4, 17.6, -8, s=1.4)
    house("house_aframe", -5.6, 15.8, 8, s=1.4)
    house("dovecote", 4.4, 7.4, 0)
    house("apiary", APIARY[0] + 0.6, APIARY[1] - 1.4, -26, s=1.25)       # la cupola di paglia si legge dalla scala
    for deg in (-62, -40, -18, 6, 30):                             # arnie sfuse sul bordo dell'orto rotondo
        a = math.radians(deg)
        put("beehive_skep", APIARY[0] + 6.6 * math.sin(a), APIARY[1] + 6.6 * math.cos(a), deg, 0.7, 1.15)
    retaining(s, rng)
    for edge, deg, level in STAIRS:
        a, half = math.radians(deg), STAIR_RUN / 2 - 1.2
        put("stairs_worn_curve_m", edge[0] + half * math.sin(a), edge[1] + half * math.cos(a), deg, 2.6, shelf=level)
    # orto davanti alle case nella collina, orto delle arnie, panni, legna, steccato fra scala e ruscello
    for u, v, deg, size, kind in [GARDENS[0], GARDENS[1], GARDENS[2], GARDENS[3], GARDENS[4],
                                  (14.6, 27.4, -20, 0.8, "_herbs"), (19.4, 28.4, 10, 0.75, "")]:
        put("garden_plot" + kind, u, v, deg, 1.5, size)
    put("clothesline_6", -13.6, 34.2, 4)
    put("clothesline_6", -10.8, 19.8, 60)
    for k, u, v, deg in [("woodpile", -13.6, 30.4, 0), ("woodpile", -1.6, 13.8, 0), ("woodpile", -26.4, 31.4, 80), ("woodpile", 8.2, 9.4, 70), ("well", -12.2, 22.6, 0),
                         ("barrel_water", -14.6, 32.6, 0), ("barrel", -2.6, 32.2, 0), ("bench", -18.0, 34.0, 0), ("table_set", -23.6, 20.2, 20), ("big_jar", -21.6, 22.0, 0),
                         ("pot", -13.2, 21.4, 0), ("pot", -2.2, 20.2, 0), ("pot", -10.4, 33.2, 0), ("pot", -22.8, 34.0, 0), ("handcart", -28.4, 36.4, 70), ("cart", 16.6, 57.0, 70),
                         ("signpost", 11.8, 58, 20), ("fence_post", -3.6, 46.8, 12), ("basket", -17.6, 36.2, 0), ("spades", -25.2, 34.2, 0), ("wheelbarrow_clay", 22.6, 25.6, 30), ("crate_apples", -9.2, 21.0, 20),
                         ("rocking_chair", -4.6, 33.0, -8), ("stone_table", 13.0, 22.4, 0), ("bench", 12.6, 25.0, 60), ("basket_straw", 16.4, 19.6, 0), ("bucket", -11.4, 23.6, 0)]:
        put(k, u, v, deg, 0.6)
    for u, v, deg in [(2.7, 45.0, 66), (4.5, 37.6, 88), (4.4, 34.4, 88), (3.7, 27.8, 70), (3.8, 23.4, 92), (4.0, 20.2, 88)]:
        put("fence_a" if rng.random() < 0.5 else "fence_b", u, v, deg)
    for u, v, k, size in [(-9.6, 44.6, "thorn_tree", 1.7), (-33.0, 46.0, "thorn_tree", 1.3), (26.4, 41.0, "tree_gold", 0.8), (-29.4, 19.0, "tree_green", 0.55), (25, 0, "tree_gold", 0.6), (-27, 0, "tree_gold", 0.8),
                          (34, 32, "tree_green", 0.9), (28, 60, "walnut_tree", 0.8)]:
        put(k, u, v, u * 13, 2.2, size)
    for i, (a, b) in enumerate(zip(BROOK[:-1], BROOK[1:])):      # sassi sulle sponde e nel letto
        du, dv = b[0] - a[0], b[1] - a[1]
        n = math.hypot(du, dv)
        for j in range(max(2, round(n / 1.6))):
            t, side = rng.random(), rng.choice((-1, 1)) * rng.uniform(0.75, 1.5)
            p = (a[0] + du * t - side * dv / n, a[1] + dv * t + side * du / n)
            if near(p, LANE) > 1.9 and not on_stairs(p):
                put("field_rocks" if (i + j) % 4 else "rubble", *p, rng.uniform(0, 360), 0.0, rng.uniform(0.22, 0.6))


def worn(rng):
    """Erba bassa e terra calpestata: (x, z, raggio, forza 0-1) attorno agli orti, davanti alle porte e a chiazze."""
    spots = [(u, v, 2.7, 0.75) for u, v, *_ in GARDENS]
    spots += [(u, v, 2.4, 0.6) for u, v in ((-21.8, 34.2), (-7.4, 33.4), (-17.4, 23.4), (-5.6, 22.2), (4.4, 10.8))]
    spots += [(-13.6, 34.4, 3.4, 0.35), (-12.6, 21.6, 3.2, 0.4)]
    for _ in range(46):                                           # chiazze basse sparse sui ripiani e sul pendio
        spots.append((rng.uniform(-34, 34), rng.uniform(-6, 62), rng.uniform(1.4, 3.6), rng.uniform(0.16, 0.42)))
    return [[*world((u, v)), round(r, 1), round(f, 2)] for u, v, r, f in spots]


def greens():
    """Verde piu' fresco dove c'e' acqua o ombra: (spezzata nel mondo, raggio, colore, peso)."""
    line = lambda pts: [world(p) for p in pts]
    out = [(line(BROOK), 4.6, (0.46, 0.88, 0.44), 0.95)]
    out += [(line(w), 2.8, (0.56, 0.90, 0.54), 0.8) for _, _, _, w in WALLS]
    out += [(line(c), 3.4, (0.60, 0.90, 0.58), 0.75) for c in CRESTS]
    out += [(line([(u, v), (u + 0.1, v)]), 4.2, (0.58, 0.92, 0.52), 0.8) for u, v, *_ in GARDENS]
    return out


def green_lines(blocked):
    """Linee del verde per lo scatter: piede e ciglio dei muri, sponde, bordi del sentiero e delle case.
    `blocked(x, z)` dice dove c'e' un edificio: i tratti occupati si saltano."""
    def pieces(line, keep):
        out = []
        for a, b in zip(line[:-1], line[1:]):
            n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.2))
            for i in range(n):
                p, q = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (i, i + 1)]
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                if keep(m) and not blocked(*world(m)):
                    out.append([list(world(p)), list(world(q))])
        return out

    free = lambda m: near(m, LANE) > 2.3 and near(m, BROOK) > 1.6 and not on_stairs(m, 2.8)
    walls = [line for _, _, _, line in WALLS]
    return dict(
        wall_foot=[s for w in walls for s in pieces(w, free)],
        crest_foot=[s for c in CRESTS for s in pieces(c, free)],
        brook=pieces(BROOK, lambda m: near(m, LANE) > 1.4),
        brook_bed=[[list(world(p)), list(world(q))] for p, q in zip(BROOK[:-1], BROOK[1:])],
        lane=pieces(LANE, lambda m: near(m, BROOK) > 1.4))
