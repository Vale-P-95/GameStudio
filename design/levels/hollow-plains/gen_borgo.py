"""Il borgo sotto la rovina: sei quote sul fianco ripido della collina, case incastrate nei terrazzamenti.

Si disegna in coordinate locali (u, v): u verso destra per chi sale, v verso valle, origine al centro
della collina. Le quote sono metri sotto la corte della rovina. Concept: hollow-plains-insieme-borgo-sotto-rovina.jpg
(richiesta di Valerio del 22/12/2026: stesso dettaglio e stessa resa del concept).
"""
import math

HILL = (-430, -380)
AXIS = 44.0                                             # direzione della discesa (0 = sud, 90 = est)
APIARY = (7.8, 20.4, 7.5)                               # orto rotondo delle arnie: centro e raggio
# il mastio sta in cima a un masso ripido, in fondo a destra: dalla salita domina tutto (tavola)
KEEP = dict(at=(15.6, -27.5), flat=12.4, foot=22.5, rise=7.5, spur=15.0)


def ring(c, r, a0, a1, n):
    """Punti di un arco; angolo 0 = verso valle, positivo verso destra."""
    return [(c[0] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# dal più basso al più alto: il successivo copre il precedente
SHELVES = [
    dict(id="foot", level=-11.9, poly=[(-33, 38), (-34, 45), (-28, 54), (-8, 58), (8, 58), (20, 55), (27, 48), (10, 46), (-3, 41), (-7, 37.5), (-20, 38)]),
    dict(id="bank", level=-7.3, poly=[(3.0, 31.0), (0.9, 34.6), (-1.4, 38.4), (-2.6, 41.8), (-1.4, 45.6), (3, 48.4), (10, 49), (20, 46), (24, 38), (22, 31), (16, 29.5), (6, 30.8)]),
    dict(id="apron", level=-6.9, poly=ring(APIARY[:2], APIARY[2] + 1.6, -95, 130, 13)),
    dict(id="garden", level=-8.4, poly=[(-29.5, 25), (-30, 34), (-29, 41), (-25.5, 44.6), (-21, 43.0), (-15.4, 38.2), (-10.2, 34.0), (-7.8, 32.5), (-5.6, 31.6), (-5.0, 24.5)]),
    dict(id="upper", level=-4.1, poly=[(-22.5, 8), (-26, 17), (-27.2, 21.4), (-23.5, 24.4), (-14.5, 23.6), (-8, 23), (-5.0, 23.2), (-3.9, 21.0), (-3.0, 17.5), (0, 15.5), (0, 8)]),
    dict(id="apiary", level=-5.1, poly=ring(APIARY[:2], APIARY[2], 0, 337.5, 15)),
    dict(id="dove", level=-1.5, poly=[(-17, 1.5), (-20.2, 6.6), (-10, 7.1), (-2.0, 7.4), (0.4, 9.8), (4.4, 10.4), (7, 8.6), (6, 4), (0, 2)]),
    dict(id="court", level=1.7, poly=[(-7, -8), (-8.5, -4), (0, -2.6), (8, -2.4), (6.4, 3.4), (20.6, 4.2), (24, 0), (25, -10), (28, -26), (25, -38), (8, -39), (2.6, -28), (2.6, -20)]),
]
# sentieri in pendenza: punti (u, v, quota) e mezza larghezza
RAMPS = [
    dict(half=1.6, pts=[(0.0, 30.2, -7.3), (-0.7, 26.4, -6.4), (-1.9, 21, -4.95), (-1.7, 16.6, -4.1), (2.2, 13.1, -2.3), (8.4, 9.2, -0.6), (11.6, 5.6, 1.2), (12.8, 2.6, 1.7)]),
    dict(half=1.4, pts=[(18.4, -7.0, 4.85), (16.2, -9.4, 5.75), (15.8, -13.0, 7.6), (15.6, -15.6, 9.0)]),
    dict(half=2.6, pts=[(-4.2, 36.6, -10.5), (-5.0, 37.9, -10.55), (-7.2, 41.6, -11.9)]),
    dict(half=1.0, pts=[(-4.3, 21.6, -4.7), (-4.2, 23.2, -5.8), (-4.1, 25, -7.1), (-3.9, 28.6, -8.5), (-4.9, 32.2, -9.1), (-8.3, 35.2, -10.2), (-13.4, 38.9, -11.4), (-18.0, 43.8, -11.9)]),
]
# le due spalle del ponticello
SHOULDERS = [dict(half=1.0, pts=[(-9.0, 32.2, -8.4), (-6.4, 31.9, -8.3), (-5.2, 31.0, -8.1)]), dict(half=0.7, pts=[(-1.0, 28.3, -6.95), (-2.7, 29.2, -8.1)])]
# scale: (u, v) del bordo da cui scendono, direzione di discesa in gradi locali, quota in cima
STAIR_RISE, STAIR_RUN = 3.25, 7.8                       # stairs_worn_curve: gradoni ad arco, larghi 4,5 m
CREST_SIZE = 1.35                                       # le mura di cresta si toccano: rotte, ma continue come nel concept
STAIRS = [((0.0, 30.6), -34.0, -7.3), ((15.6, -7.0), -14.0, 4.85)]
LANE = [(12, 72), (8, 60), (1.4, 53.0), (-4.6, 47.0), (-6.4, 41.6), (-4.3, 37.0), (0.0, 30.6), (-0.7, 26.4), (-1.9, 21), (-1.7, 16.6), (2.2, 13.1), (8.4, 9.2), (11.6, 5.6), (12.8, 2.6), (13.6, -0.4),
        (15.6, -7.0), (16.2, -9.4), (15.8, -13.0), (15.6, -14.6)]
LANE_TO_ARCH = 15                                      # fin qui e' il sentiero della mappa; oltre, la salita al mastio
BROOK = [(-4.3, 21.5), (-4.2, 23.2), (-4.1, 25), (-3.9, 28.6), (-4.9, 32.2), (-8.3, 35.2), (-13.4, 38.9), (-18.0, 43.8), (-22.5, 49), (-28.5, 56), (-36, 72)]
# muri di contenimento: (altezza del modulo, scala, quota del ripiano che reggono, spezzata percorsa con la valle a destra di chi guarda dall'alto)
WALLS = [
    (250, 1.05, -1.5, [(-20.2, 6.6), (-10, 7.1), (-2.0, 7.4)]),
    (250, 1.75, -4.1, [(-27.2, 21.4), (-23.5, 24.4), (-14.5, 23.6), (-8, 23), (-5.0, 23.2)]),
    (250, 1.0, -6.9, [(-2.5, 23.4), (-2.7, 27.0)]),
    (250, 1.05, -4.7, ring(APIARY[:2], APIARY[2], -104, 104, 11)),
    (250, 1.35, -8.4, [(-29, 41), (-25.5, 44.6), (-21, 43.0), (-15.4, 38.2), (-10.2, 34.0), (-7.9, 32.7)]),
    (250, 1.7, -7.3, [(3.0, 31.0), (0.9, 34.6), (-1.4, 38.4), (-2.6, 41.8), (-1.4, 45.6), (3, 48.4), (10, 49), (20, 46)]),
]
# orti a filari davanti alle case nella collina: (u, v, gradi, scala, specie); i primi si vedono dalla scala
GARDENS = [(-15.4, 35.2, 4, 1.0, ""), (-19.9, 35.6, -3, 1.0, "_beans"), (-18.0, 38.4, 3, 1.0, "_squash"), (-22.4, 38.9, -4, 0.95, "_herbs"), (-21.4, 41.4, 3, 0.9, "")]
# mura di cresta: dal mastio scendono ai due lati e chiudono il borgo (u, v)
CRESTS = [
    [(4.6, -19.5), (-1.0, -14.0), (-6.6, -8.2), (-12.0, -2.8), (-16.8, 3.2), (-20.9, 9.6), (-24.4, 16.4), (-27.4, 23.4)],
    [(20.4, 2.8), (18.9, 8.8), (17.4, 14.8)],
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


def outside(line, out):
    """La spezzata spostata di `out` metri verso valle, con gli angoli raccordati: i moduli non lasciano varchi."""
    normal = []
    for a, b in zip(line[:-1], line[1:]):
        deg = math.radians(facing_right(a, b))
        normal.append((math.sin(deg), math.cos(deg)))
    moved = []
    for i, p in enumerate(line):
        n, m = normal[max(i - 1, 0)], normal[min(i, len(normal) - 1)]
        k = out / max(1 + n[0] * m[0] + n[1] * m[1], 0.5)
        moved.append((p[0] + (n[0] + m[0]) * k, p[1] + (n[1] + m[1]) * k))
    return moved


def retaining(s, rng):
    """I muri dei ripiani: si aprono alle scale, al sentiero e al ruscello, qualche pietra è già caduta."""
    for tall, size, level, line in WALLS:
        line = outside(line, 0.3 + 0.8 * max(size - 1.0, 0.0))       # il muro alto sta piu' in fuori: la terra che regge fa scarpa
        for a, b in zip(line[:-1], line[1:]):
            du, dv = b[0] - a[0], b[1] - a[1]
            deg = facing_right(a, b)
            nu, nv = math.sin(math.radians(deg)), math.cos(math.radians(deg))
            count = max(1, round(math.hypot(du, dv) / (2.9 * size)))
            for i in range(count):
                t = (i + 0.5) / count
                p = (a[0] + du * t, a[1] + dv * t)
                if on_stairs(p) or near(p, BROOK) < 1.0:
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
            tall = ("cbbbaba", "ba", "a")[n][i]
            deg = facing_right(b, a)                                     # i moduli salgono verso il mastio
            p = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            s.put("castle_crest_" + tall, *world(p), turn(deg), 3.0, CREST_SIZE, span=round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2, 2))


def place(s, rng):
    def put(k, u, v, deg=0.0, r=0.0, size=1.0, **extra):
        s.put(k, *world((u, v)), turn(deg), r, size, **extra)

    def house(k, u, v, deg, **extra):
        s.house(k, *world((u, v)), yaw=turn(deg), **extra)

    house("castle_keep", *KEEP["at"], -46, s=1.12, cellar=True)   # lo spigolo crollato guarda la salita
    put("castle_arch_great", 12.6, 3.0, -8, 0.0, 1.3)
    crests(s)
    house("house_hill", -20.8, 28.0, 3, s=1.15)
    house("house_wavy", -9.8, 27.8, 9, s=0.95)
    house("house_stepped", -15.8, 16.2, -6, s=1.15)
    house("house_aframe", -6.5, 12.6, -18, s=1.3)
    house("dovecote", 3.4, 6.2, 0)
    house("apiary", APIARY[0] + 1.2, APIARY[1] - 1.0, -8, s=1.15)        # la cupola di paglia si legge dalla scala
    for deg in (-96, -74, -52, 58, 82):                            # arnie sfuse sul bordo dell'orto rotondo
        a = math.radians(deg)
        put("beehive_skep", APIARY[0] + 5.7 * math.sin(a), APIARY[1] + 5.7 * math.cos(a), deg, 0.7, 1.4)
    retaining(s, rng)
    put("stairs_wide", -5.7, 39.2, -30, 1.0, shelf=-10.6)          # gli ultimi gradini, larghi, sul prato della via
    for edge, deg, level in STAIRS:
        a, half = math.radians(deg), STAIR_RUN / 2 - 1.2
        put("stairs_worn_curve_m", edge[0] + half * math.sin(a), edge[1] + half * math.cos(a), deg, 2.6, shelf=level)
    # orto davanti alle case nella collina, orto delle arnie, panni, legna, steccato fra sentiero e ruscello
    for u, v, deg, size, kind in GARDENS + [(6.6, 24.0, -14, 0.75, "_herbs")]:
        put("garden_plot" + kind, u, v, deg, 1.5, size)
    put("clothesline_6", -14.4, 33.0, 4, up=2.05)
    # la sorgente ai piedi del cortile: da qui bevono le case, il troppo pieno e' il ruscello
    put("spring_trough", -4.7, 20.9, 10)
    put("footbridge_low", -4.3, 30.4, 37, 0.0, 0.85, y=34.85)                  # dal sentiero alle case nella collina
    for k, u, v, deg in [("woodpile_b", -14.6, 29.6, 0), ("woodpile", 0.6, 9.4, 200), ("woodpile_b", -26.8, 31.0, 80), ("woodpile", 7.0, 6.6, 60), ("well", -13.0, 21.4, 0),
                         ("barrel_water", -14.4, 31.0, 0), ("barrel", -13.2, 31.0, 0), ("bench", -17.4, 32.6, 0), ("table_set", -20.6, 19.6, 20), ("stool", -21.6, 18.6, 27), ("stool", -20.0, 20.8, 52), ("big_jar", -15.6, 20.2, 0),
                         ("pot", -11.6, 18.4, 0), ("pot", -11.0, 19.0, 0), ("pot", -22.6, 32.4, 0), ("cart", 16.6, 54.0, 70),
                         ("signpost", 11.8, 58, 20), ("basket", -17.6, 33.8, 0), ("basket_logs", -12.4, 31.6, -7), ("spades", -23.6, 34.6, 0), ("crate_empty", -13.6, 19.8, -8),
                         ("rocking_chair", -7.4, 31.0, -8), ("bench", 5.2, 17.6, 60), ("bucket", -12.0, 22.2, 0), ("bucket", -6.4, 21.4, 6)]:
        put(k, u, v, deg, 0.6)
    put("fence_post", -21.8, 46.4, 12, 0.6, 2.6)                    # il palo storto che segna il guado, in primo piano
    for u, v, deg in [(-3.1, 23.2, 92), (-2.4, 26.2, 92)]:
        put("fence_a" if rng.random() < 0.5 else "fence_b", u, v, deg, 0.0, 1.35)
    put("fence_b", -4.0, 34.0, 56, 0.0, 1.2, pitch=22)               # il parapetto della scala, inclinato come i gradini
    for u, v, k, size in [(-24.6, 37.6, "thorn_tree", 2.2), (17.0, 38.0, "tree_gold", 0.8), (28, 60, "walnut_tree", 0.8)]:
        put(k, u, v, u * 13, 2.2, size)
    for i, (a, b) in enumerate(zip(BROOK[:-1], BROOK[1:])):      # sassi sulle sponde e nel letto
        du, dv = b[0] - a[0], b[1] - a[1]
        n = math.hypot(du, dv)
        for j in range(max(2, round(n / 2.8))):
            t, side = rng.random(), rng.choice((-1, 1)) * rng.uniform(0.75, 1.5)
            p = (a[0] + du * t - side * dv / n, a[1] + dv * t + side * du / n)
            if near(p, LANE) > 1.9 and not on_stairs(p) and math.hypot(p[0] + 4.9, p[1] - 30.8) > 3.0:
                put("field_rocks" if (i + j) % 4 else "rubble", *p, rng.uniform(0, 360), 0.0, rng.uniform(0.22, 0.6))


def worn(rng):
    """Erba bassa e terra calpestata: (x, z, raggio, forza 0-1) attorno agli orti, davanti alle porte e a chiazze."""
    spots = [(u, v, 2.7, 0.75) for u, v, *_ in GARDENS]
    spots += [(u, v, 2.4, 0.6) for u, v in ((-20.6, 32.6), (-9.2, 32.0), (-15.0, 21.4), (-8.0, 18.0), (4.4, 10.6))]
    spots += [(-13.0, 33.0, 3.0, 0.35), (-12.6, 20.6, 3.0, 0.4)]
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
    front = lambda m: 32 < m[1] < 50 and m[0] < 4                # il primo piano della salita: qui il viola e' piu' fitto
    lane = pieces(LANE[:LANE_TO_ARCH], lambda m: near(m, BROOK) > 1.4)
    lane += pieces(LANE[:LANE_TO_ARCH], lambda m: near(m, BROOK) > 1.4 and front(m))
    return dict(
        wall_foot=[s for w in walls for s in pieces(w, free)],
        crest_foot=[s for c in CRESTS for s in pieces(c, free)],
        brook=pieces(BROOK, lambda m: near(m, LANE) > 1.4),
        brook_bed=[[list(world(p)), list(world(q))] for p, q in zip(BROOK[:-1], BROOK[1:])],
        lane=lane)
