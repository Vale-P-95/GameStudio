"""Scrivenhold: quote delle terrazze e posto di ogni pezzo (viale, canale, piazza della Cancelleria, mercato, giardino, mura).

Misure in metri: X est, Z sud, quota Y. Nel kit la fronte di un pezzo guarda verso +Z con yaw 0, +X con yaw 90, -X con yaw -90.
Il viale sale verso nord su cinque terrazze; il mercato sta a est, su due piani; il giardino dell'orologio ricongiunge i due percorsi.
"""
import math
import random

XW, XE = -15.0, 13.0                    # facciate del viale
XS = 1.5                                # asse della scalea e della Cancelleria
XC = -9.5                               # asse del canale (luce 3,6 m)
BACK = 18.2                             # retro della fila est del viale
#           quota, sud, nord
TERRACES = [(0.0, 88, 56), (1.6, 56, 32), (4.8, 32, 8), (8.0, 8, -16), (12.8, -16, -84)]
SQUARE = (-21.5, 24.5, -48.5)           # piazza della Cancelleria: facciate ovest, est, nord
WALLS = (-52.0, 88.0, -86.0, 93.5)      # mura: ovest, est, nord, sud
COURT, GARDEN = 1.6, 5.2                # corte alta del mercato, giardino dell'orologio
PLAZA = (35.0, 57.0, 60.0, 84.0)        # piazza bassa del mercato: x0, x1, z0, z1 (quota 0)
ENTRY = (73.0, 79.0)                    # varco dal vicolo al mercato (z)
CAMP = (34.0, 196.0)                    # campo fuori le mura
PALAZZI = ("hold_palazzo_800_a", "hold_palazzo_800_b", "hold_palazzo_800_c")


def terrace(z):
    """Quota della terrazza del viale a cui appartiene la riga z."""
    return next((y for y, _, north in TERRACES if z >= north), TERRACES[-1][0])


def level(x, z):
    """Quota della citta' in un punto dentro le mura (senza il canale)."""
    if z > 90:
        return 0.0
    if x < BACK or z < -10:
        return terrace(z)
    if z >= 39.2 and x >= 25.6:
        if PLAZA[0] <= x <= PLAZA[1] and PLAZA[2] <= z:
            return 0.0
        if ENTRY[0] <= z and x < PLAZA[0]:
            return 0.0
        return COURT if x < 70 or z > 45 else GARDEN
    if x < 25.6:                                                            # vicolo dietro il viale: sale dal varco al giardino
        t = min(1.0, max(0.0, (66 - z) / 42.0))
        return round(4.8 * t * t * (3 - 2 * t), 3)
    t = min(1.0, max(0.0, (x - 25.6) / 6.0))
    return 4.8 + (GARDEN - 4.8) * t if z >= 2.8 else 8.0


def canal(x, z):
    return abs(x - XC) <= 1.6 and -16 < z <= 91


class Placer:
    def __init__(self):
        self.items, self.rng = [], random.Random(1213)

    def put(self, kind, x, z, yaw=0.0, y=None, s=None, zone="city"):
        item = dict(k=kind, x=round(x, 2), z=round(z, 2), yaw=round(yaw, 1), zone=zone, y=round(level(x, z) if y is None else y, 3))
        if s:
            item["s"] = round(s, 2)
        self.items.append(item)

    def row(self, kinds, x, zs, yaw, y=None):
        """Fila di palazzi lungo Z, mai due uguali accanto."""
        for i, z in enumerate(zs):
            self.put(kinds[i % len(kinds)], x, z, yaw, terrace(z) if y is None else y)


def avenue(p):
    a, b, c = PALAZZI
    west = [84, 76, 68, 60, 52, 44, 36, 28, 20, 12, 4, -4, -12]
    p.row((b, a, c), XW - 2.6, west, 90)
    for i, z in enumerate(west):
        p.put("hold_palazzo_800_arch" if z in (76, 12) else (a, c, b)[i % 3], XE + 2.6, z, -90, terrace(z))
    p.row((c, a, b), XW - 9.4, west, -90)                                    # schiena contro schiena: tetti e vicolo a ovest
    for z in (76, 52, 28):
        p.put("hold_sky_gallery", XW, z - 4, 90, terrace(z))
    for (low, south, north), (high, _, _) in zip(TERRACES, TERRACES[1:]):
        step = round(high - low, 1)
        tag = {1.6: "160", 3.2: "300", 4.8: "480"}[step]
        wall = "hold_rampart_" + tag
        pier = {1.6: "hold_rampart_pier_160", 3.2: "hold_rampart_pier", 4.8: "hold_rampart_pier_480"}[step]
        lamp = wall if step == 1.6 else wall + "_b"
        p.put(lamp, -13.5, north, 0, low)
        if step == 4.8:
            p.put("hold_canal_mouth", XC, north, 0, low)
        else:
            p.put("hold_lock_" + ("160" if step == 1.6 else "320"), XC, north, 0, low)
        p.put(wall, -5.58, north, 0, low)
        p.put(pier, -3.52, north, 0, low)
        p.put(pier, 6.52, north, 0, low)
        p.put(wall, 8.5, north, 0, low)
        p.put(lamp, 11.5, north, 0, low)
        flights = round(step / 1.6)
        for f in range(flights):
            foot = north + 3.35 + 5.2 * (flights - 1 - f)
            p.put("hold_grand_stairs", XS, foot, 0, low + 1.6 * f)
            if f:
                p.put("hold_stair_block_" + ("160" if f == 1 else "320"), XS, foot + 1.6, 0, low)
    for y, south, north in TERRACES[:-1]:
        for z in range(south - 2, north, -4):
            bridge = z in (70, 42, 18, -6)
            p.put("hold_canal_400_bridge" if bridge else "hold_canal_400", XC, z, 0, y)
            p.put("hold_paving_grey", -13.7, z, p.rng.choice((0, 90, 180, 270)), y - 0.02)
            for x in (-5.6, 9.0, 11.2):                                     # marciapiedi di lastre, carreggiata di cubetti
                p.put("hold_paving_grey", x, z, p.rng.choice((0, 90, 180, 270)), y - 0.02 - (0.03 if x == 11.2 else 0))
            for x in (-1.6, 2.4):
                p.put(p.rng.choice(("hold_cobbles_400", "hold_cobbles_400_b")), x + 0.6, z, p.rng.choice((0, 180)), y)
            p.put("hold_cobbles_400", 5.0, z, 180, y - 0.012)
            p.put("hold_kerb_400", -3.2, z, 0, y)
            p.put("hold_kerb_400", 7.0, z, 180, y)
    p.put("hold_canal_mouth", XC, 88, 180, 0)
    # lampioni ai due lati della scalea, bacheche ai piedi, siepi a palla, paletti lungo il canale
    lamps = []
    for z in (84, 73.4, 66, 58.6, 50, 43, 27, 19, 3.5, -1, -21, -30, -39):
        for x in (-4.7, 7.7):
            p.put("hold_street_lamp", x, z, 90 if x < 0 else -90)
            lamps.append((x, z))
    for z in (62.5, 22, -3):
        p.put("hold_notice_board", -5.3, z, 25)
        p.put("hold_notice_board", 9.4, z, -25)
    for z in (80, 57.4, 47.5, 33.4, 24, 9.4, 0.5, -14.5):
        p.put("hold_topiary_a", -13.0 if z in (57.4, 33.4, 9.4, -14.5) else -5.6, z, p.rng.uniform(0, 360), s=p.rng.uniform(1.0, 1.25))
        p.put("hold_topiary_a", 11.6, z, p.rng.uniform(0, 360), s=p.rng.uniform(1.0, 1.25))
    p.put("hold_handcart", 10.9, 68, 200)
    p.put("crate_empty", 11.5, 41, 30)
    p.put("barrel", 11.7, 42, 0)
    return lamps


def square(p):
    west, east, north = SQUARE
    a, b, c = PALAZZI
    p.put("hold_chancellery", XS, -52.0, 0)
    for x, k in ((XS - 11, b), (XS + 11, b), (XS - 19, a), (XS + 19, c)):
        p.put(k, x, -51.4, 0)
    for i, z in enumerate((-20, -28, -36, -44)):
        p.put((c, a, b)[i % 3], west - 2.6, z, 90)
        p.put((a, b, c)[i % 3], east + 2.6, z, -90)
    for x in (-32, -24, 26, 34):                                             # tetti dietro la Cancelleria
        p.put(p.rng.choice(PALAZZI), x, -64, 0)
    for x in (-14.5, -6.5, 1.5, 9.5, 17.5):
        p.put(p.rng.choice(PALAZZI), x, -72, 0)
    for z in range(-19, -48, -4):
        for x in range(-20, 25, 4):
            middle = -15 < x < 17
            p.put(p.rng.choice(("hold_cobbles_400", "hold_cobbles_400_b")) if middle else "hold_paving_grey", x + 0.5, z, p.rng.choice((0, 180)), 12.8 if middle else 12.78)
    for x in (-11.5, 14.5):
        for z in (-22, -40):
            p.put("hold_topiary_b", x, z, 0, s=1.25)
        p.put("hold_bollards", x, -31, 90)
    p.put("hold_topiary_a", -6.4, -41.6, 0, s=1.3)
    p.put("hold_topiary_a", 9.4, -41.6, 0, s=1.3)
    lamps = [(x, z) for x in (-16.5, 19.5) for z in (-21, -31, -41)]
    for x, z in lamps:
        p.put("hold_street_lamp", x, z, 90 if x < 0 else -90)
    return lamps


def market(p):
    x0, x1, z0, z1 = PLAZA
    put, turn = p.put, p.rng.uniform
    # nord: case d'angolo, casa a graticcio, terrazze che si aprono sul giardino, portici
    put("hold_corner_house", 30.4, 41.0, 0, COURT)
    put("hold_terrace_400_stair", 36.3, 41.6, 0, COURT)
    put("hold_stairs_360", 36.3, 50.9, 0, COURT)
    put("hold_timber_house", 41.4, 42.1, 0, COURT)
    put("hold_terrace_400", 46.3, 41.6, 0, COURT)
    put("hold_terrace_400_stair", 50.3, 41.6, 0, COURT)
    put("hold_stairs_360", 50.3, 50.9, 0, COURT)
    put("hold_wing_400_shop", 54.3, 41.6, 0, COURT)
    put("hold_wing_400_dormer", 58.3, 41.6, 0, COURT)
    put("hold_corner_house", 63.6, 41.0, 0, COURT)
    # ovest ed est: ali su portico
    for i, z in enumerate((47, 51, 55, 59, 63, 67, 71)):
        put(("hold_wing_400_a", "hold_wing_400_gate", "hold_wing_400_dormer", "hold_wing_400_shop")[i % 4], 28.0, z, 90, COURT)
    put("hold_wing_end", 28.0, 73, -90, COURT)
    for i, z in enumerate((81.6, 85.6)):
        put(("hold_wing_400_shop", "hold_wing_400_a")[i], 28.0, z, 90, 0.0)
    put("hold_wing_end", 28.0, 79.6, 90, 0.0)
    for i, z in enumerate((47, 51, 55, 59, 63, 67, 71, 75, 79, 83)):
        put(("hold_wing_400_dormer", "hold_wing_400_a", "hold_wing_400_a", "hold_wing_400_shop", "hold_wing_400_a", "hold_wing_400_gate")[i % 6], 64.0, z, -90, COURT)
    # sud: fila bassa contro le mura
    for i, x in enumerate((33, 37, 41, 45, 49, 53, 57)):
        put(("hold_wing_400_a", "hold_wing_400_shop", "hold_wing_400_dormer", "hold_wing_400_a", "hold_wing_400_gate")[i % 5], x, 86.4, 180, 0.0)
    put("hold_corner_house", 62.6, 87.0, 180, COURT)
    put("hold_clock_tower", 45.4, 36.4, 0, GARDEN)
    # muri della piazza bassa, scale, vasi d'angolo
    for x in (37.0, 44.9, 47.9, 55.9):
        put("hold_plaza_wall_300_b" if x == 47.9 else "hold_plaza_wall_300", x, z0, 0, 0.0)
    for x in (41.0, 52.0):
        put("hold_plaza_stairs", x, z0 + 2.9, 0, 0.0)
        put("hold_plaza_pillar", x - 2.35, z0 - 0.1, 0, 0.0)
        put("hold_plaza_pillar", x + 2.35, z0 - 0.1, 0, 0.0)
    for i, z in enumerate((61.5, 64.5, 67.5, 70.5)):
        put("hold_plaza_wall_300_b" if i == 2 else "hold_plaza_wall_300", x0, z, 90, 0.0)
    put("hold_plaza_pillar", x0, 72.6, 90, 0.0)
    put("hold_plaza_wall_300", 33.3, 73.0, 0, 0.0)
    put("hold_plaza_wall_300", 31.8, 73.02, 0, 0.0)
    for z in (61.5, 64.5, 67.0, 74.6, 77.0, 80.0, 82.6):
        put("hold_plaza_wall_300_b" if z in (77.0,) else "hold_plaza_wall_300", x1, z, -90, 0.0)
    put("hold_plaza_stairs", x1 - 2.9, 70.8, -90, 0.0)
    for z in (68.45, 73.15):
        put("hold_plaza_pillar", x1 + 0.1, z, -90, 0.0)
    for c in ((x0, z0), (x1, z0)):
        put("hold_plaza_pillar", c[0], c[1], 0, 0.0)
    # il mercato
    put("hold_fountain", 46.0, 71.0, 0, 0.0)
    stalls = (("bread", 38.6, 66.8, 90), ("greens", 38.4, 81.4, 60), ("bread", 44.4, 79.8, 160), ("greens", 40.4, 76.4, 100), ("books", 52.0, 79.6, 205), ("cloth", 53.6, 66.4, -70), ("cloth", 46.6, 63.0, 0))
    for k, x, z, yaw in stalls:
        put("hold_stall_" + k, x, z, yaw, 0.0)
    put("hold_stall_greens", 45.0, 48.2, 0, COURT)
    put("hold_stall_books", 60.2, 50.6, -90, COURT)
    put("well_roofed", 34.0, 56.4, 20, COURT)
    for x, z, yaw, y in ((49.6, 64.6, 40, 0.0), (55.2, 76.4, 70, 0.0), (60.6, 65.2, 90, COURT), (31.6, 65.4, 80, COURT)):
        put("hold_handcart", x, z, yaw, y)
    for x, z, y in ((36.4, 62.0, 0), (55.6, 61.6, 0), (36.0, 58.4, COURT), (44.4, 58.0, COURT), (48.2, 58.2, COURT), (56.4, 58.2, COURT), (32.0, 70.8, COURT), (32.2, 60.4, COURT), (59.8, 66.0, COURT), (59.8, 78.4, COURT),
                    (60.4, 54.4, COURT), (39.4, 48.6, COURT), (53.2, 47.6, COURT), (56.0, 82.6, 0), (36.2, 80.0, 0)):
        put(p.rng.choice(("hold_topiary_a", "hold_topiary_b", "hold_topiary_a")), x, z, turn(0, 360), y, turn(0.85, 1.15))
    for k, x, z, y in (("barrel", 37.0, 64.4, 0), ("crate_apples", 36.9, 65.5, 0), ("basket", 40.2, 82.8, 0), ("sack_pile", 42.6, 81.6, 0), ("crate_empty", 54.4, 81.0, 0), ("barrel", 55.6, 80.2, 0), ("barrel_water", 50.0, 81.4, 0),
                       ("crate_apples", 38.6, 78.4, 0), ("sack_pile", 55.8, 64.2, 0), ("bench", 42.0, 57.4, COURT), ("bench", 55.0, 57.4, COURT), ("barrel", 57.0, 45.4, COURT), ("crate_empty", 47.8, 47.4, COURT), ("trough_stone", 60.0, 71.4, COURT)):
        put(k, x, z, turn(0, 360), y)
    for x in range(31, 62, 4):
        for z in range(46, 60, 4):
            put(p.rng.choice(("hold_paving_a", "hold_paving_b")), x + 0.6, z, p.rng.choice((0, 90, 180, 270)), COURT - 0.02)
    for z in range(62, 72, 4):
        put("hold_paving_a", 32.8, z, 90, COURT - 0.02)
    for z in range(62, 86, 4):
        put("hold_paving_b", 59.4, z, 90, COURT - 0.02)
    for x in range(35, 57, 4):
        for z in range(62, 84, 4):
            put(p.rng.choice(("hold_paving_a", "hold_paving_b")), x + 2.0, z, p.rng.choice((0, 90, 180, 270)), -0.02)
    for x in range(20, 36, 4):
        put("hold_paving_b", x + 0.4, 76, p.rng.choice((0, 180)), -0.02)
    lamps = [(37.2, 73.4), (54.6, 73.8), (43.7, 55.2), (59.8, 59.2), (33.0, 48.0)]
    for x, z in lamps:
        put("hold_street_lamp", x, z, 0, 0.0 if z > 72 else COURT)
    return lamps


def garden(p):
    """Il giardino dell'orologio, 5,2 m: siepi in fila, aiuole, panche, e le case che lo chiudono."""
    a, b, c = PALAZZI
    for i, x in enumerate((30, 38, 46, 54, 62)):
        p.put((a, c, b)[i % 3], x, 5.4, 0, GARDEN)
    for x in (20.0, 23.0):                                                   # il salto verso le case alte, in cima al vicolo
        p.put("hold_rampart_300", x, 3.0, 0, 4.8)
    for i, z in enumerate((13, 21, 29)):
        p.put((b, a, c)[i % 3], 68.6, z, -90, GARDEN)
    p.put("hold_fountain", 45.4, 21.0, 0, GARDEN)
    for x in (30.5, 35.5, 40.0, 50.8, 55.3, 60.0):
        for z in (15.0, 27.0):
            p.put("hold_topiary_b" if x in (35.5, 55.3) else "hold_topiary_a", x, z, p.rng.uniform(0, 360), GARDEN, p.rng.uniform(1.05, 1.3))
    for x, z, yaw in ((39.0, 18.6, 90), (40.6, 17.0, 140), (51.8, 18.6, -90), (51.8, 23.4, -90)):
        p.put("bench", x, z, yaw, GARDEN)
    for x, z in ((33.0, 34.6), (61.0, 33.6)):
        p.put("tree_green", x, z, p.rng.uniform(0, 360), GARDEN, 0.55, "garden")
    p.put("hold_notice_board", 27.0, 19.4, 60)
    for z in range(10, 38, 4):
        for x in (43.4, 47.4):
            p.put("hold_paving_a", x, z, 90, GARDEN - 0.02)
    for x in (*range(20, 42, 4), 51.4, 55.4, 59.4):
        p.put("hold_paving_b", x + (0.4 if x < 42 else 0), 12.0 if x < 30 else 21.0, 0)
    lamps = [(42.0, 14.0), (49.0, 28.0), (28.8, 21.8), (37.6, 34.8), (58.4, 18.0), (21.6, 34.0), (24.4, 53.0)]
    for x, z in lamps:
        p.put("hold_street_lamp", x, z, 0)
    return lamps


def outer(p):
    """Mura, porta coi due basamenti, file di case fuori dal percorso (tetti visti dall'alto)."""
    west, east, north, south = WALLS
    p.put("hold_city_gate", XS, south, 0, 0.0)
    for x in (-7.0, 10.0):
        p.put("hold_guardian_plinth", x, south + 7.2, 0, 0.0)
    for x in range(-48, -10, 8):
        p.put("hold_city_wall_800", x + 2.9, south, 0, 0.0)
    for x in range(16, 88, 8):
        p.put("hold_city_wall_800", x, south, 0, 0.0)
    for z in range(88, -86, -8):
        p.put("hold_city_wall_800", west, z, -90, terrace(z))
        p.put("hold_city_wall_800", east, z, 90, terrace(z))
    for x in range(-48, 88, 8):
        p.put("hold_city_wall_800", x, north, 180, 12.8)
    for x, z in ((west, south), (east, south), (west, north), (east, north), (west, 8), (east, 8), (50, south)):
        p.put("hold_wall_tower", x, z, 0, terrace(min(z, 92)) if z < south else 0.0)
    a, b, c = PALAZZI
    p.row((a, b, c), -39.0, range(84, -70, -8), 90)
    p.row((b, c, a), 76.0, range(84, -70, -8), 90)
    for x, z in ((38, -8), (46, -8), (54, -8), (62, -8), (42, -28), (50, -28), (58, -28), (42, -48), (50, -48), (58, -48)):
        p.put(p.rng.choice(PALAZZI), x, z, 0 if z != -28 else 180, level(x, z))


def camp(p, ground):
    """Il campo di chi e' arrivato a piedi dalle terre: fuochi, carretti, ceste. Le persone le mette la trama."""
    x, z = CAMP
    p.put("forest_fire_ring", x, z, 0, ground(x, z), zone="camp")
    for k, dx, dz, yaw in (("cart", -6.4, -6.0, 30), ("cart", 5.8, 5.2, -40), ("handcart", 6.8, -2.4, 100), ("bench", -2.6, 1.2, 70), ("bench", 2.4, 1.8, -60), ("basket", -3.4, -2.2, 0), ("sack_pile", -5.0, -1.6, 20),
                           ("barrel_water", 4.8, -4.4, 0), ("crate_apples", -7.6, 1.0, 10), ("hay_bale", 7.4, 1.6, 40), ("hay_bale_b", 8.6, 2.8, 10), ("signpost", -13.0, -7.0, 20)):
        p.put(k, x + dx, z + dz, yaw, ground(x + dx, z + dz), zone="camp")


def objects(ground, free):
    """Tutti i pezzi e le luci. ground(x, z) = quota del terreno, free(x, z) = punto di campagna libero."""
    p = Placer()
    lamps = avenue(p) + square(p) + market(p) + garden(p)
    outer(p)
    camp(p, ground)
    trees, tries = [], 0
    while len(trees) < 90 and tries < 9000:
        tries += 1
        x, z = p.rng.uniform(-235, 235), p.rng.uniform(-235, 235)
        if free(x, z) and all(math.hypot(x - a, z - b) > 11 for a, b in trees):
            trees.append((x, z))
            p.put(p.rng.choice(("tree_green", "tree_green", "tree_gold")), x, z, p.rng.uniform(0, 360), ground(x, z), p.rng.uniform(0.7, 1.1), "fields")
    ends(p)
    for o in p.items:                                                        # i sassi sporgono 8 cm: affondati, il piede non entra nella pietra
        if o["k"].startswith(("hold_paving", "hold_cobbles", "hold_kerb")):
            o["y"] = round(o["y"] - 0.015, 3)
    return p.items, lamps


def ends(p):
    """Testate di pietra dove una fila di palazzi finisce in vista."""
    rows = [o for o in p.items if o["k"].startswith("hold_palazzo_800")]
    for o in rows:
        turn = math.radians(o["yaw"])
        dx, dz = math.cos(turn), -math.sin(turn)                             # +X del pezzo
        for sg in (1, -1):
            near = [q for q in p.items if q is not o and "hold_" in q["k"] and any(s in q["k"] for s in ("palazzo", "chancellery", "city_wall")) and
                    math.hypot(q["x"] - o["x"] - sg * dx * 7, q["z"] - o["z"] - sg * dz * 7) < 4.6]
            if not near:
                p.put("hold_palazzo_end", o["x"] + sg * dx * 4, o["z"] + sg * dz * 4, o["yaw"] + (0 if sg > 0 else 180), o["y"])


def occluders(items):
    """Scatole piene dentro le case: [centro, misure, yaw]. Nell'androne la scatola parte da sopra la volta."""
    size = {"hold_palazzo_800": (7.9, 13.5, 4.4, 0), "hold_palazzo_800_arch": (7.9, 9.6, 4.4, 3.9), "hold_chancellery": (13.4, 14, 7.0, 0), "hold_city_wall": (8, 7, 2.2, 0), "hold_wing_400": (4, 2.8, 3.6, 3.5), "hold_corner_house": (6, 7.5, 5.4, 0)}
    out = []
    for o in items:
        key = next((k for k in sorted(size, key=len, reverse=True) if o["k"].startswith(k)), None)
        if key:
            w, h, d, up = size[key]
            out.append([[o["x"], round(o["y"] + up + h / 2, 2), o["z"]], [w, h, d], o["yaw"]])
    return out


def falls():
    """Acqua che trabocca dalle chiuse: x, z, quota alta, quota bassa, larghezza."""
    out = []
    for (low, _, north), (high, _, _) in zip(TERRACES[:3], TERRACES[1:4]):
        out.append(dict(x=XC, z=north + 0.24, top=round(high - 1.2, 2), foot=round(low - 1.3, 2), width=1.3))
    return out


def water():
    """Un velo d'acqua per ogni tratto di canale, 1,27 m sotto la strada."""
    return [dict(x=XC, y=round(y - 1.27, 2), width=3.7, south=south + (2.6 if south == 88 else 0.0), north=north - (2.6 if north == -16 else 0.0)) for y, south, north in TERRACES[:-1]]


def decks():
    """Lastre invisibili: [larghezza, punto, punto...]. Orli delle terrazze, bordi del canale, terrazze del mercato verso il giardino."""
    out = []
    for (_, _, z), (high, _, _) in zip(TERRACES, TERRACES[1:]):
        for x, width in ((-13.4, 3.4), (3.0, 20.2)):
            out.append([width, [x, high, z - 0.2], [x, high, z - 2.6]])
    for y, south, north in TERRACES[:-1]:
        out.append([1.3, [XC + 2.45, y, south - 0.2], [XC + 2.45, y, north + 0.2]])
        out.append([1.3, [XC - 2.45, y, south - 0.2], [XC - 2.45, y, north + 0.2]])
    for x in (36.3, 46.3, 50.3):
        out.append([4.0, [x, GARDEN, 39.6], [x, GARDEN, 36.8]])
    x0, x1, z0, z1 = PLAZA
    out.append([22.0, [(x0 + x1) / 2, COURT, z0 - 0.2], [(x0 + x1) / 2, COURT, z0 - 2.4]])
    out.append([2.2, [x0 - 1.3, COURT, z0], [x0 - 1.3, COURT, ENTRY[0] - 0.2]])
    out.append([2.2, [x1 + 1.3, COURT, z0], [x1 + 1.3, COURT, z1]])
    out.append([4.8, [32.8, COURT, 70.6], [32.8, COURT, ENTRY[0] - 0.2]])
    return out
