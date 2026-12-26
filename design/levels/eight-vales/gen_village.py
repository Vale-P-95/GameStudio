"""Eight Vales, il borgo della valle piu' bassa sul pendio, dal concept `06-eight-vales-borgo.jpg` (approvato da
Valerio, 22/12/2026).

`u` verso destra e `v` in profondita' da chi arriva dalle risaie. Dieci ripiani in 29 m di salita, retti da muri
a secco in moduli da 3 m e uniti da scale da 3,25 m; a destra il vuoto sulle nuvole, a sinistra la rupe e il
ruscello che muove il mulino. Le quote sono relative alla piazza del forno.
"""
import math

import numpy as np

from gen_vale import STAIR_RISE, climb, curve, facing, line_field, ramps, segment, shelf, smoothstep

ORIGIN, BASE = (10.0, 0.0), 76.0
R = STAIR_RISE
SHOP = -2.05                                # il ripiano della bottega: un gradone sopra il sentiero


def w(p):
    """Da (u, v) del borgo a (x, z) della mappa."""
    return (round(ORIGIN[0] + p[0], 2), round(ORIGIN[1] - p[1], 2))


# ripiani dal piu' basso al piu' alto: quota, poligono, lati con il muro (indici dei vertici di partenza) e file di muri.
# Disposizione ricavata dalla tavola 06 con la telecamera risolta (villaggio visto da (8, 87, 31)): terrazze strette, una
# casa sopra l'altra, gradinata diagonale al centro col parapetto che divide la piazza del forno dalla bottega in basso.
SHELVES = [
    dict(id="shop", y=SHOP, poly=[(3.9, -3.6), (7.2, -6.6), (10.2, -7.4), (16.2, -5.0), (18.2, 0.0), (17.6, 5.5), (16.4, 8.4), (8.6, 6.8), (4.2, 0.8)], walls=(0, 1, 2, 3), rows=1),
    dict(id="oven", y=0.0, poly=[(-10.9, 0.6), (-8.5, -2.9), (-2.4, 0.7), (-0.1, -3.2), (3.4, -1.2), (8.2, 6.2), (8.2, 9.0), (-10.8, 11.0), (-11.2, 3.6)], walls=(0, 1, 3, 4), rows=1, brook=0.8),
    dict(id="jar", y=0.2, poly=[(-23, -1.2), (-18.6, -4.0), (-14.9, -3.0), (-14.6, 1.8), (-15.0, 8), (-19, 10), (-25, 9)], walls=(0, 1, 2), rows=1, brook=1.2),
    dict(id="mill", y=4.6, poly=[(-18.8, 11.0), (-13.6, 9.4), (-10.2, 11.0), (-10.0, 19), (-18.8, 19.6)], walls=(0, 1), rows=2),
    dict(id="lane", y=R, poly=[(-9.2, 10.6), (-5.4, 9.9), (-2.2, 7.4), (4.6, 9.3), (8.3, 6.4), (12.4, 8.2), (17.4, 7.0), (19.6, 10.8), (19.4, 18.0), (-9.2, 18.6)], walls=(0, 1, 2, 4, 5, 6), rows=(1, 1, 1, 2, 2, 2)),
    dict(id="tea", y=3 * R, poly=[(-11.8, 18.2), (-7.2, 14.9), (1.2, 17.0), (3.4, 20.2), (3.5, 29.4), (8.9, 29.4), (8.9, 27.0), (15.4, 27.0), (14.8, 31.9), (-4.4, 31.9), (-4.4, 35.0), (-12.2, 35.0)], walls=(0, 1, 2, 3), rows=2),
    dict(id="gate", y=3 * R, poly=[(8.9, 19.6), (11.8, 17.2), (18.0, 16.4), (20.4, 20.2), (19.0, 27.8), (8.9, 27.8)], walls=(0, 1, 2, 5), rows=2),
    dict(id="pavilion", y=5 * R, poly=[(3.2, 35.2), (15.8, 35.2), (18.0, 39.0), (17.2, 48.0), (3.2, 48.0)], walls=(0, 1), rows=2),
    dict(id="high", y=6 * R, poly=[(-13.6, 35.2), (3.4, 35.2), (3.4, 42.6), (6.9, 42.8), (6.9, 45.2), (3.4, 48.0), (-14.6, 48.0)], walls=(0, 1), rows=(3, 1)),
    dict(id="elder", y=8 * R, poly=[(-19.6, 48.5), (0, 48.5), (12.2, 48.5), (13.2, 53), (12, 59), (3, 62.6), (-19, 62.6)], walls=(0, 1, 2), rows=2),
]
# scale: piede e testa (u, v, quota). Come nella tavola una sola salita: entra in basso a sinistra, taglia la piazza e sale in diagonale
# fino al vicolo, poi piega sotto il ponte coperto fra le due terrazze alte; da li' si va e viene lungo i muri
STAIRS = [((-8.0, -5.4, -R), (-1.3, -1.4, 0.0)), ((1.5, 1.6, 0.0), (6.4, 7.7, R)), ((8.6, 13.2, R), (6.2, 20.6, 2 * R)), ((6.2, 21.8, 2 * R), (6.2, 29.6, 3 * R)),
          ((-4.0, 33.2, 3 * R), (3.8, 33.2, 4 * R)), ((5.0, 33.2, 4 * R), (12.8, 33.2, 5 * R)), ((5.3, 35.7, 5 * R), (5.3, 43.5, 6 * R)), ((-9.4, 47.3, 6 * R), (-1.6, 47.3, 7 * R)), ((-0.4, 47.3, 7 * R), (7.4, 47.3, 8 * R))]
# gradoni della bottega: mountain_path_steps, dal sentiero al ripiano (piede, testa)
SHOP_STEPS = ((5.0, -8.5, SHOP - 1.2), (6.6, -5.3, SHOP))
# fianchi di pietra delle rampe: indice della scala, quota ai piedi e lato, a destra (1) o a sinistra (-1) di chi sale
FLANKS = [(0, -R, 1), (1, SHOP, 1), (4, 3 * R, 1), (5, 3 * R, 1), (6, 5 * R, 1), (7, 6 * R, 1), (8, 6 * R, 1)]
# soglie fra una scala e l'altra: [0:5] uniscono due rampe, le altre raccordano le scale ai ripiani
LINKS = [[(6.4, 7.7, R), (8.0, 10.0, R), (8.6, 13.2, R)], [(6.2, 20.6, 2 * R), (6.2, 21.8, 2 * R)], [(6.2, 29.6, 3 * R), (4.6, 30.8, 3 * R), (-5.6, 30.9, 3 * R), (-6.2, 32.4, 3 * R), (-4.0, 33.2, 3 * R)], [(3.8, 33.2, 4 * R), (5.0, 33.2, 4 * R)], [(-1.6, 47.3, 7 * R), (-0.4, 47.3, 7 * R)],
         [(-1.5, -9.5, -R - 0.1), (-6.0, -9.2, -R), (-9.3, -7.2, -R), (-8.0, -5.4, -R)], [(-1.5, -9.5, -R - 0.1), (-0.2, -7.4, -R - 0.1), (1.2, -6.7, -R - 0.05), (3.0, -7.3, -R - 0.03), (3.5, -9.2, SHOP - 1.22), (4.5, -9.5, SHOP - 1.22), (5.0, -8.5, SHOP - 1.2)],
         [(12.8, 33.2, 5 * R), (14.4, 33.8, 5 * R), (14.0, 35.9, 5 * R), (6.4, 35.9, 5 * R), (5.3, 35.7, 5 * R)], [(5.3, 43.5, 6 * R), (4.6, 44.6, 6 * R), (-9.6, 44.7, 6 * R), (-10.9, 45.6, 6 * R), (-9.4, 47.3, 6 * R)], [(7.4, 47.3, 8 * R), (9.4, 47.4, 8 * R), (8.6, 49.8, 8 * R), (-1.6, 50.0, 8 * R)]]
LANDING_WALL = [((9.2, 45.5), 8 * R), ((11.8, 46.4), 8 * R)]
NARROW = (1, 3, 4)                             # soglie fra due rampe lungo un muro: la terra non sporge
# strada del borgo, da una rampa all'altra
STREET = [(-1.5, -9.5), (-6.0, -9.2), (-9.3, -7.2), STAIRS[0][0], STAIRS[0][1], STAIRS[1][0], STAIRS[1][1], (8.0, 10.0), STAIRS[2][0], STAIRS[2][1], STAIRS[3][0], STAIRS[3][1], (4.6, 30.8), (-5.6, 30.9), (-6.2, 32.4),
          STAIRS[4][0], STAIRS[4][1], STAIRS[5][0], STAIRS[5][1], (14.4, 33.8), (14.0, 35.9), (6.4, 35.9), STAIRS[6][0], STAIRS[6][1], (4.6, 44.6), (-9.6, 44.7), (-10.9, 45.6), STAIRS[7][0], STAIRS[7][1], STAIRS[8][0], STAIRS[8][1], (9.4, 47.4), (8.6, 49.8), (-1.6, 50.0)]
SHOP_LANE = [(-1.5, -9.5), (-0.2, -7.4), (1.2, -6.7), (3.0, -7.3), (3.5, -9.2), (4.5, -9.5), SHOP_STEPS[0], SHOP_STEPS[1], (8.4, -4.9)]   # gira attorno al banco delle armi (2, -10.2)
# ruscello, dalla rupe al torrente delle risaie: (u, v, quota del letto)
BROOK = [(-19.6, 38.0, 20.0), (-17.6, 28.6, 17.6), (-16.0, 22.8, 15.4), (-15.0, 20.5, 5.2), (-13.0, 9.0, 2.8), (-12.7, 7.2, -0.5), (-12.6, 5.2, -1.0), (-12.5, 0.4, -1.7), (-12.4, -2.2, -4.2)]
BROOK_HALF = 1.0
ARC = ((-12.5, -0.6), 0.12)
# sentieri oltre le case: cresta dei pini, belvedere e ritorno breve alle risaie
RIDGE = [(-1.6, 50.0, 8 * R), (4.8, 50.6, 8 * R), (5.4, 54, 8 * R), (5.2, 60, 8 * R), (-1.0, 66, 27.8), (-10, 78, 31.4), (-20, 92, 34.6), (-16, 106, 36.4), (-6, 116, 37.4), (8, 121, 38.0), (17, 126, 38.5)]
WEST = [(-17.4, 58, 8 * R), (-30, 63, 22.2), (-40, 62, 19.2), (-47, 55, 16.2), (-48.5, 44, 13.0), (-42, 31, 8.6), (-50, 18, 3.8), (-40, 9, 0.2), (-30, 5, -0.6), (-19, 6, 0.2)]
# ciglio del borgo sul vuoto delle nuvole, (v, u): davanti si allarga sul terrazzo del vasaio
RIM = [(-12, 40), (-6, 32), (-2, 21), (6, 19.0), (14, 19.6), (24, 19.0), (40, 18.4), (54, 14.5), (64, 14), (80, 24)]


def level_at(id):
    return -R if id == "path" else next(s["y"] for s in SHELVES if s["id"] == id)


def size_of(kind, at=None):
    """Scala di una casa del borgo."""
    return SIZES.get(kind, HOUSE_SIZE)


HOUSE_SIZE = 1.0
# le masse della tavola: in basso case piccole, al centro la casa da te', in alto il padiglione
SIZES = dict(mountain_bakery=1.05, mountain_teahouse=1.42, mountain_gatehouse=1.15, mountain_house_balcony=1.15, mountain_pavilion=1.38)
# tutte girate di tre quarti: chi arriva vede sempre lo spigolo, e ogni casa copre un pezzo di quella dietro
HOUSES = [("mountain_bakery", (-5.9, 4.8), facing(0.66, -0.75), "oven"), ("mountain_corner_shop", (10.4, -0.2), facing(-0.84, -0.54), "shop"),
          ("mountain_house_green", (-1.7, 12.7), facing(0.64, -0.77), "lane"), ("mountain_house_red", (14.4, 13.5), facing(0.3, -0.95), "lane"),
          ("mountain_water_mill", (-14.8, 15.0), facing(0.62, -0.78), "mill"), ("mountain_teahouse", (-4.8, 23.6), facing(0.68, -0.73), "tea"),
          ("mountain_gatehouse", (13.0, 22.2), facing(0.35, -0.94), "gate"), ("mountain_house_balcony", (-2.4, 40.8), facing(-0.5, -0.87), "high"),
          ("mountain_pavilion", (13.3, 40.9), facing(-0.25, -0.97), "pavilion"), ("mountain_tea_shop", (-11.8, 55.6), facing(0.4, -0.92), "elder"),
          ("mountain_house_red", (-0.6, 55.2), facing(0.3, -0.95), "elder")]
# cose della vita di ogni giorno: oggetto, (u, v), rotazione, ripiano
THINGS = [
    ("barrel_water", (-2.42, 7.65), 20.9, "oven"), ("crate_apples", (-1.7, 6.78), 40.9, "oven"), ("woodpile", (0.9, 6.9), 0, "oven"), ("bench", (0.7, 4.4), -80, "oven"),
    ("basket", (-1.16, 5.85), 20.9, "oven"), ("pot", (-9.7, 2.0), 0, "oven"), ("crate_empty", (12.98, -3.16), -22.3, "shop"), ("crate_apples", (11.74, -3.95), -47.3, "shop"),
    ("barrel", (5.19, -1.55), -32.3, "shop"), ("barrel_water", (5.55, -2.34), -32.3, "shop"), ("table_set", (10.47, -5.16), -7.3, "shop"), ("big_jar", (15.7, 3.7), 0, "shop"),
    ("big_jar", (15.6, 2.5), 0, "shop"), ("eight_vales_wine_vat", (-16.6, 7.2), 0.0, "jar"), ("eight_vales_wine_vat", (-17.2, -1.0), 40, "jar"), ("big_jar", (-17.3, 3.7), 0.0, "jar"),
    ("garden_plot_herbs", (-21.0, 2.9), 10.0, "jar"), ("barrel", (2.44, 13.5), 25.2, "lane"), ("pot", (2.77, 12.59), 25.2, "lane"), ("bench", (11.1, 15.9), 0, "lane"),
    ("big_jar", (12.8, 16.3), 0, "lane"), ("crate_empty", (17.4, 10.2), 0, "lane"), ("table_set", (-10.97, 27.02), 64.4, "tea"), ("pot", (1.4, 28.6), 0, "tea"), ("pot", (-6.6, 15.99), 34.4, "tea"),
    ("big_jar", (-9.85, 18.87), 34.4, "tea"), ("bench", (2.4, 27.6), 90, "tea"), ("woodpile", (-10.6, 30.4), 90, "tea"), ("eight_vales_stone_lantern", (-7.4, 33.9), 0.0, "tea"),
    ("mountain_banners", (18.65, 22.16), 17.9, "gate"), ("pot", (12.98, 18.17), 31.9, "gate"), ("bench", (10.44, 25.2), 211.9, "gate"), ("eight_vales_stone_lantern", (9.48, 36.76), 0.0, "pavilion"),
    ("garden_plot_beans", (-10.2, 40.8), 90, "high"), ("well", (-9.25, 41.58), -35.7, "high"), ("big_jar", (-8.22, 39.97), -35.7, "high"), ("barrel_water", (-8.9, 42.2), 0, "high"),
    ("woodpile", (-12.6, 40.6), 90.0, "high"), ("eight_vales_wine_vat", (-1.5, 58.8), 0.0, "elder"), ("eight_vales_wine_vat", (-1.9, 60.8), 0.0, "elder"), ("bench", (1.3, 52.5), -20, "elder"),
    ("garden_plot_herbs", (-17.31, 53.14), 0.0, "elder"), ("garden_plot_squash", (-1.62, 59.09), 23.2, "elder"), ("eight_vales_stone_lantern", (-3.9, 51.5), 0.0, "elder"),
    ("eight_vales_stone_lantern", (9.8, 50.2), 0, "elder"),
]
# correzioni di posa (oggetti dentro muri, gradini o terreno): (oggetto, posto in THINGS) -> (u, v, quota da BASE).
# Si applicano dopo, cosi' THINGS resta com'e' per calpestio e cespugli.
NUDGES = {}
# pochi alberi, ai lati: aceri contro la rupe e in basso a destra, pini storti sui cigli. Nessuna chioma davanti alle case.
GREEN = [("mountain_maple_a", (-21.4, 9.4), 1.15), ("mountain_maple_a", (-16.6, 31.4), 1.1), ("mountain_maple_b", (18.6, -3.6), 1.2), ("mountain_maple_a", (-18.0, 61.0), 1.1),
         ("mountain_maple_b", (4.0, 14.8), 0.85), ("mountain_cliff_pine", (17.6, 30.4), 1.2), ("mountain_cliff_pine", (8.4, 53.4), 1.2), ("mountain_cliff_pine", (-12.4, 36.6), 1.5), ("mountain_cliff_pine", (-10.6, 34.0), 1.2),
         ("mountain_bamboo_a", (-24.0, 15.0), 0.95), ("mountain_bamboo_c", (-6.0, 65.0), 1.0)]
PAVED = [("path", [(-3.4, -8.6), (-7.6, -8.2)]), ("oven", [(-0.6, 0.8), (1.6, -1.0), (0.2, 4.6)]), ("shop", [(8.4, -4.9), (12.6, -4.6)]), ("lane", [(8.4, 10.4), (11.6, 10.4), (2.2, 10.2), (2.4, 13.6)]),
         ("tea", [(0.8, 19.4), (4.6, 30.6), (0.6, 30.6), (-4.2, 30.8)]), ("gate", [(11.4, 19.0), (16.0, 18.4)]), ("pavilion", [(13.6, 36.4), (9.4, 36.2), (15.2, 37.4)]), ("high", [(3.2, 44.4), (-1.6, 44.4), (-6.2, 44.4)]), ("elder", [(-1.6, 50.2), (-5.6, 50.8), (3.6, 50.2)])]
# lastricato dipinto sul terreno, largo (u, v, raggio): sui ripiani domina la pietra e l'erba resta ai bordi
FLOORS = [(-2.0, -6.6, 1.8), (1.2, -5.8, 1.8), (-6.4, -8.4, 2.6), (-2.6, -9.0, 2.4), (-6.8, 0.2, 2.4), (-1.0, 1.4, 3.2), (3.4, 1.6, 2.6), (0.4, 5.6, 3.0), (10.2, -3.6, 3.6), (13.6, -0.6, 3.2), (6.8, -1.2, 1.8), (-1.0, 10.0, 2.2), (4.6, 12.6, 3.6), (11.6, 11.6, 3.0), (17.4, 11.0, 2.6),
          (-6.2, 17.6, 2.8), (-0.4, 19.4, 3.0), (-9.6, 21.0, 2.2), (1.0, 26.0, 2.6), (-3.0, 30.6, 2.0), (12.0, 19.6, 2.8), (17.2, 19.6, 2.8), (13.0, 26.0, 3.0), (10.0, 37.4, 3.0), (-3.4, 37.4, 2.6), (0.4, 43.8, 2.6), (-7.0, 43.4, 2.6), (-1.0, 51.4, 2.6), (6.4, 51.4, 2.6),
          # roccia nuda e non prato sulle sponde ripide del ruscello e dietro il padiglione
          (-9.4, 9.0, 1.7), (-9.2, 11.4, 1.6), (-10.0, 6.4, 1.2), (-15.6, 8.6, 1.8), (-15.4, 5.6, 1.6), (-15.8, 11.4, 1.6), (6.0, 41.6, 2.4), (6.8, 45.0, 2.2), (9.6, 46.4, 1.6)]
FIRES = []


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
    ramp = BASE + curve(V, [(-14, -R - 0.4), (-1.5, -2.6), (8.5, 0.4), (16, 3.6), (26, 9.4), (40, 17.4), (52, 24.4), (62, 26.0), (78, 34.0), (100, 39.0)], 4)
    rupe = np.maximum(-U - curve(V, [(0, 24), (10, 21), (20, 17.5), (30, 15.5), (40, 16), (49, 20.5), (70, 21), (90, 29)], 6), 0.0)          # la rupe a sinistra
    cliff = 2.4 * np.minimum(rupe, 7) + 0.7 * np.maximum(rupe - 7, 0) + 2.2 * mid * np.clip(rupe / 5, 0, 1)
    void = np.maximum(U - curve(V, RIM, 5) - 1.5 * mid, 0.0)                                                       # il ciglio a destra, sulle nuvole
    drop = np.maximum(drop, (2.8 * np.minimum(void, 13) + 1.1 * np.clip(void - 13, 0, 40) + 0.25 * np.clip(void - 53, 0, 200)) * (0.9 + 0.3 * mid))
    area = smoothstep(-16, -4, V) * smoothstep(118, 92, V) * smoothstep(-64, -36, U)
    h = h * (1 - area) + (ramp + cliff * smoothstep(2, 14, V) - drop) * area
    for spec in SHELVES:
        edge = inside(X, Z, [w(p) for p in spec["poly"]])
        top = BASE + spec["y"]
        soft = np.clip(1.0 + (edge + 0.2) / 5.0, 0, 1)                      # dietro si raccorda, davanti c'e' il muro
        h = np.where((edge < 0) & (h > top), np.minimum(h, top - edge * 2.2 + 0.12 * edge ** 2), h)
        h = np.where(edge > 0.75, top, h)
    for i, line in enumerate(LINKS):
        d, y = line_field(X, Z, lift(line))
        k = np.clip((1.9 if i in NARROW else 2.7) - d, 0, 1)             # fra due rampe lungo un muro la terra non sporge
        h = h * (1 - k) + y * k
    for line in (RIDGE[1:], WEST):                                                              # il primo tratto e' il ripiano, con la casa di sotto a ridosso
        h = shelf(X, Z, h, lift(line), 1.4, 1.5, 1.3, 10.0)
    beside_wall = {i for i, _, _ in FLANKS}
    h = ramps(X, Z, h, [tuple(lift(s)) for i, s in enumerate(STAIRS) if i not in beside_wall] + [tuple(lift(SHOP_STEPS))], 1.7)
    h = ramps(X, Z, h, [tuple(lift(STAIRS[i])) for i in sorted(beside_wall)], 0.9)                 # la terra resta dietro il fianco di pietra
    d, y = line_field(X, Z, lift(BROOK))
    return np.where(d < 4.5, np.minimum(h, y + 1.7 * np.maximum(d - BROOK_HALF, 0.0)), h)


def restore(X, Z, h):
    """Rimette in quota i ripiani che lo scavo del torrente ha abbassato: la sorgente e' a pochi metri dalla piazza del forno."""
    brook = line_field(X, Z, lift(BROOK))[0]
    for spec in SHELVES:
        edge = inside(X, Z, [w(p) for p in spec["poly"]])
        h = np.where((edge > 0.75) & (brook > 2.0), np.maximum(h, BASE + spec["y"]), h)
    return h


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
        put(kind, p, yaw, level_at(id), size_of(kind, p))
    for a, b in STAIRS:
        put("mountain_stairs", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), climb(a, b), a[2])
    for kind, p, yaw, id in THINGS:
        y = level_at(id)
        if (kind, p) in NUDGES:
            u, v, y = NUDGES[kind, p]
            p = (u, v)
        put(kind, p, yaw, y)
    put("mountain_path_steps", SHOP_STEPS[0], climb(*SHOP_STEPS), SHOP_STEPS[0][2])
    for kind, p, s in GREEN:
        put(kind, p, 0 if "pine" in kind else rng.uniform(0, 360), None, s)
    for id, spots in PAVED:
        for i, p in enumerate(spots):
            put("mountain_paving_" + "ab"[i % 2], p, 90 * int(rng.integers(4)) + rng.uniform(-6, 6), level_at(id) - 0.03)
    # ponte coperto fra casa da te' e torretta, sopra la scala
    put("mountain_covered_bridge", (6.2, 21.2), 0, 3 * R)
    put("mountain_bridge_pillar", (9.9, 21.2), 90, 3 * R)
    put("mountain_bridge_arc", ARC[0], 0, ARC[1])
    # muri a secco dei ripiani
    for spec in SHELVES:
        poly = spec["poly"]
        turn = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))                # verso del poligono: il muro guarda sempre in fuori
        for side, i in enumerate(spec["walls"]):
            rows = spec["rows"] if isinstance(spec["rows"], int) else spec["rows"][side]
            a, b = poly[i], poly[(i + 1) % len(poly)]
            size = math.hypot(b[0] - a[0], b[1] - a[1])
            du, dv = (b[0] - a[0]) / size, (b[1] - a[1]) / size
            nu, nv = dv, -du
            if turn < 0:
                nu, nv = -nu, -nv
            n = max(1, math.ceil(size / 3.1 - 0.15))
            for row in range(rows):
                for j in range(n):
                    t = 0.5 if n == 1 else (1.2 + (size - 2.4) * j / (n - 1)) / size                       # gli spigoli restano chiusi
                    p = (a[0] + (b[0] - a[0]) * t + nu * (0.1 + 0.3 * row), a[1] + (b[1] - a[1]) * t + nv * (0.1 + 0.3 * row))
                    if any(stair_gap(p, s, 1.7 if abs((s[1][0] - s[0][0]) * dv - (s[1][1] - s[0][1]) * du) < 1.0 else 2.5) for s in STAIRS) or stair_gap(p, SHOP_STEPS, 2.4) or brook_gap(p, spec.get("brook", 2.3)):
                        continue
                    put("mountain_retain_300_" + rng.choice(("straight", "b", "c")), p, facing(nu, nv) + rng.uniform(-1.5, 1.5), spec["y"] - 3.0 * (row + 1) + 0.02)
                    if row == 0 and spec["id"] != "mill" and lane_gap(p) and min(math.dist(p, q) for q in (ARC[0], (2.8, 21.2), (9.6, 21.2))) > 2.8:                   # sponda bassa coperta di muschio sul ciglio
                        q = (a[0] + (b[0] - a[0]) * t + nu * 0.05, a[1] + (b[1] - a[1]) * t + nv * 0.05)
                        put("mountain_retain_120_" + rng.choice(("straight", "b")), q, facing(nu, nv) + rng.uniform(-2, 2), spec["y"] - 1.04)
    # fianchi in pietra delle rampe: ogni modulo segue i gradini e sporge di mezzo metro, un parapetto di pietra
    for i, base, side in FLANKS:
        a, b = STAIRS[i]
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        du, dv = (b[0] - a[0]) / size, (b[1] - a[1]) / size
        nu, nv = dv * side, -du * side
        n = round(size / 2.6)
        for j in range(n):
            t = (j + 0.5) / n
            top = a[2] + (b[2] - a[2]) * t + 0.1
            if top - base < 0.9:                                                             # al piede il modulo sporgerebbe sulla strada
                continue
            for row in range(max(1, math.ceil((top - base - 0.4) / 3.0))):
                off = 1.8 + 0.25 * row
                put("mountain_retain_300_" + rng.choice(("straight", "b", "c")), (a[0] + (b[0] - a[0]) * t + nu * off, a[1] + (b[1] - a[1]) * t + nv * off), facing(nu, nv) + rng.uniform(-1.5, 1.5), top - 3.0 * (row + 1))
    for i in (0, 1):                                                                         # iris sul ciglio di terra delle prime due rampe
        a, b = STAIRS[i]
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        for t in (0.2, 0.42, 0.63, 0.84):
            put("mountain_irises", (a[0] + (b[0] - a[0]) * t + (b[1] - a[1]) / size * 2.2, a[1] + (b[1] - a[1]) * t - (b[0] - a[0]) / size * 2.2), rng.uniform(0, 360), a[2] + (b[2] - a[2]) * t - 0.25, 0.9)
    for i, base in ((3, 3 * R), (4, 6 * R)):
        a, b = LINKS[i][0], LINKS[i][-1]
        for row in range(math.ceil((a[2] - base - 0.3) / 3.0)):
            put("mountain_retain_300_b", ((a[0] + b[0]) / 2, a[1] - 1.86 - 0.25 * row), facing(0, -1), a[2] + 0.06 - 3.0 * (row + 1))
    for p, base in LANDING_WALL:                                                             # sotto il pianerottolo in cima all'ultima scala
        for row in range(2):
            put("mountain_retain_300_" + "bc"[row], (p[0], p[1] - 0.25 * row), facing(0, -1), base - 3.0 * (row + 1) + 0.02)
    walled = [spec for spec in SHELVES if spec["walls"]]
    for _ in range(90):
        spec = walled[rng.integers(len(walled))]
        i = int(rng.choice(spec["walls"]))
        a, b = spec["poly"][i], spec["poly"][(i + 1) % len(spec["poly"])]
        t, off = rng.random(), rng.uniform(-1.7, -1.0) if rng.random() < 0.5 else rng.uniform(1.2, 2.2)
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        nu, nv = (b[1] - a[1]) / size, -(b[0] - a[0]) / size
        p = (a[0] + (b[0] - a[0]) * t + nu * off, a[1] + (b[1] - a[1]) * t + nv * off)
        if not any(stair_gap(p, s) for s in STAIRS) and not brook_gap(p):
            put(rng.choice(("mountain_irises", "mountain_undergrowth_a", "mountain_undergrowth_b")), p, rng.uniform(0, 360), None, rng.uniform(0.6, 1.0))
    # cespugli, erbe alte e fiori sui ripiani: niente prato nudo fra le case
    street = [q for s in STAIRS for q in s] + STREET
    placed = tries = 0
    while placed < 36 and tries < 20000:
        tries += 1
        spec = SHELVES[rng.integers(len(SHELVES))]
        us, vs = zip(*spec["poly"])
        p = (rng.uniform(min(us), max(us)), rng.uniform(min(vs), max(vs)))
        if inside(np.array([p[0]]), np.array([p[1]]), list(spec["poly"]))[0] < 0.9 or brook_gap(p) or any(stair_gap(p, s, 2.8) for s in STAIRS):
            continue
        if min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in street) < 3.2 or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 5.2 * size_of(k, q) for k, q, _, _ in HOUSES):
            continue
        if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.7 for _, q, _, _ in THINGS) or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.5 for _, spots in PAVED for q in spots):
            continue
        placed += 1
        kind, low, high = (("mountain_undergrowth_b", 0.5, 1.0), ("mountain_undergrowth_a", 0.5, 0.9), ("mountain_irises", 0.8, 1.2), ("mountain_maple_b", 0.6, 1.0))[int(rng.choice(4, p=(0.52, 0.24, 0.24, 0.0)))]
        if kind == "mountain_maple_b" and math.dist(p, (17.9, 19.3)) < 5:                      # davanti ai panni niente alberelli
            continue
        put(kind, p, rng.uniform(0, 360), None, rng.uniform(low, high))
    return out


def lane_gap(p, reach=2.4):
    """Vero se nessun sentiero scavalca qui il ciglio del ripiano."""
    ways = [SHOP_LANE, STREET, RIDGE, WEST]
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
PUDDLES = [(0.6, 0.0, 1.5, 0.8, 20), (-3.0, 0.4, 1.1, 0.6, -35), (8.4, 10.8, 1.4, 0.7, 60), (3.4, 14.6, 1.2, 0.6, 10), (-1.0, 30.4, 1.2, 0.6, 80), (10.6, 36.2, 1.4, 0.7, 15), (9.6, -3.4, 1.1, 0.6, 40)]


def beside(p, yaw, side, front):
    """Punto della mappa accanto a un modulo posato in `p` e girato di `yaw` gradi."""
    x, z = w(p)
    a = math.radians(yaw)
    return round(x + side * math.cos(a) + front * math.sin(a), 2), round(z - side * math.sin(a) + front * math.cos(a), 2)


def lights():
    """Lampade alle porte, fumo dei camini e ristagni, nel formato di VillageLights."""
    lamps, smokes = [], []
    for kind, p, yaw, _ in HOUSES:
        size = size_of(kind, p)
        side, up, front, colour, energy, reach = DOOR_LIGHT[kind]
        lamps.append([*beside(p, yaw, side * size, front * size), round(up * size, 2), colour, energy, reach])
        if kind in CHIMNEYS:
            side, front, up, wide = CHIMNEYS[kind]
            smokes.append([*beside(p, yaw, side * size, front * size), round(up * size, 2), wide])
    return dict(lamps=lamps, smokes=smokes, fires=[], puddles=[[*w(p[:2]), *p[2:]] for p in PUDDLES])
