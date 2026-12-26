"""Cedar Deep: il villaggio dei boscaioli al Timber Yard, dal concept `02-cedar-boscaioli.jpg` (approvato da
Valerio, 22/12/2026).

La pianta segue l'inquadratura della tavola: `u` verso destra e `v` in profondita' dal punto di vista, che sta
sulla strada d'ingresso a sud. Tre quote: cortile (0), terrazza di roccia e passerelle basse (+5), case sugli
alberi (+14). Le differenze sono quelle dei moduli: scala 2,5 m, chiocciole 6 e 9 m, scivolo 6 m. I due cedri del
villaggio sono piu' grossi degli altri (GROWN): anelli, scale e case tonde `forest_great_*` hanno il foro per quel tronco.
Misure in metri; le quote sono relative al cortile.
"""
import math

import numpy as np

from gen_gorge import ROOT_FILL, ROOT_SLOPE, _segment, yaw_along, yaw_climb

VIEW = (-27.0, 416.0)       # punto del terreno sotto l'occhio della tavola


def world(p):
    """Da (u, v) della tavola a (x, z) della mappa."""
    return (round(VIEW[0] + p[0], 2), round(VIEW[1] - p[1], 2))


def facing(du, dv):
    """Rotazione di un modulo che guarda verso (du, dv)."""
    return round(math.degrees(math.atan2(du, -dv)), 1)


ROAD_DROP, ROAD_HALF = 0.35, 1.7
ROAD = [world(p) for p in [(-14, -14), (-6, -9), (-1.5, -3.5), (-1.6, 3), (-4.4, 9), (-5.4, 14.5), (-4.2, 21), (-2.4, 27), (-1.8, 33), (-3.4, 39), (-10, 46),
                           (-22, 54), (-39, 66)]]
HUB = 5                     # punto di ROAD al centro del cortile
NORTH = 10                  # dove la strada lascia il villaggio verso l'anello del leshy
# Dosso della strada all'arrivo: da li' si vede tutto il villaggio, come nella tavola. (u, v), altezza, raggio.
HUMP, HUMP_RISE, HUMP_REACH = (-4.0, -8.5), 1.9, 7.5
# Lo sperone a sinistra porta la casa alta sopra la strada; la parete gira attorno alla rimessa e alla dispensa.
TERRACE = [world(p) for p in [(2.2, 27.2), (9.7, 26.6), (9.9, 22.4), (12.4, 20.6), (12.6, 16.0), (15.4, 13.6), (22, 12.2), (33, 12.4), (43, 20), (44, 40),
                              (32, 52), (15.5, 53.5), (8.0, 51.0), (6.0, 45.6), (2.0, 43.2), (2.2, 36.5)]]
TERRACE_RISE = 5.0
TREE_RISE = 16.5
GROWN = 1.35                # i due cedri del villaggio e i giganti dello sfondo
RING_REACH = 6.65           # dal centro del tronco grosso al varco della passerella
FAR_REACH = 5.6             # lo stesso per il cedro C, di grossezza normale
BRIDGE = 18.0
LOW_BRIDGE = 10.3           # dal cedro allo sperone
HIGH_BRIDGE = 16.4          # fra i due cedri, dietro la casa alta


def beyond(p, way, metres):
    """Punto a `metres` da `p` nella direzione `way` (u, v)."""
    n = math.hypot(*way)
    return (p[0] + way[0] / n * metres, p[1] + way[1] / n * metres)


LOW_WAY, HIGH_WAY = (0.9375, -0.348), (0.970, 0.242)
CEDAR_A = (-12.5, 33.5)
CEDAR_B = beyond(CEDAR_A, HIGH_WAY, HIGH_BRIDGE + 2 * RING_REACH)          # sulla terrazza, oltre il ponte alto
CEDAR_C = beyond(CEDAR_A, LOW_WAY, -BRIDGE - RING_REACH - FAR_REACH)       # nel bosco, oltre il ponte basso
CEDARS = [world(p) for p in (CEDAR_A, CEDAR_B, CEDAR_C)]
CEDAR_PAD = 6.5
CEDAR_YAW = (0, 320, 0)       # radici girate dove non restano sospese ne' chiudono la strada
# Cedri giganti che chiudono il cielo dietro il villaggio, come nella tavola: (u, v), scala, giro.
BACK_CEDARS = [((35.0, 60.0), 1.4, 210), ((47.0, 49.8), 1.25, 60), ((2.5, 84.0), 1.5, 65), ((18.0, 88.0), 1.45, 65),
               ((44.3, 72.0), 1.5, 90), ((-33.9, 79.4), 1.45, 110), ((-43.1, 88.9), 1.5, 205), ((-48.8, 57.9), 1.3, 120), ((-8.2, 103.4), 1.6, 220),
               ((54.0, 65.0), 1.45, 40), ((-60.0, 62.3), 1.4, 135)]
# Profondita' del bosco dietro il villaggio: tronchi in fila nella foschia e masse azzurrine di sottobosco fra l'uno e l'altro, come
# nella tavola. Stanno nei varchi che si vedono dalla strada d'ingresso, fuori da sentieri, ponti e case: modulo, (u, v), scala, giro.
BOSCO_TRONCHI = [("cedar_back_giant", (0.8, 69.5), 0.95, 80), ("cedar_back_giant", (55.6, 79.3), 1.4, 10), ("cedar_back_giant", (-53.0, 95.0), 1.4, 190),
                 ("cedar_back_column", (-12.6, 59.8), 1.35, 20), ("cedar_back_column", (-12.7, 80.1), 1.5, 200), ("cedar_back_column", (4.6, 54.8), 1.3, 140),
                 ("cedar_back_column", (30.6, 47.5), 1.4, 60), ("cedar_back_column", (33.5, 40.0), 1.3, 300), ("cedar_back_column", (40.6, 47.0), 1.5, 10),
                 ("cedar_back_column", (-27.6, 47.5), 1.35, 70), ("cedar_back_column", (-35.0, 53.3), 1.5, 190)]
# Il resto del giro, da est a ovest passando per sud: senza questi cedri chi si volta nel cortile vede cielo aperto invece del bosco.
BOSCO_GIRO = [("cedar_back_giant", (68.2, 53.2), 1.4, 0), ("cedar_back_giant", (66.8, 30.6), 1.5, 77), ("cedar_back_giant", (61.7, 11.7), 1.35, 154),
              ("cedar_back_giant", (65.5, -9.0), 1.45, 231), ("cedar_back_giant", (50.5, -22.5), 1.3, 308), ("cedar_back_giant", (37.9, -37.4), 1.5, 25),
              ("cedar_back_giant", (20.2, -45.4), 1.35, 102), ("cedar_back_giant", (0.7, -57.0), 1.5, 179), ("cedar_back_giant", (-36.5, -36.5), 1.3, 256),
              ("cedar_back_giant", (-61.8, -31.9), 1.5, 333), ("cedar_back_giant", (-56.8, -4.6), 1.35, 50), ("cedar_back_giant", (-54.9, 14.0), 1.45, 127),
              ("cedar_back_giant", (-62.3, 32.8), 1.4, 204),
              ("cedar_back_column", (59.7, 24.1), 1.5, 358), ("cedar_back_column", (50.2, -1.5), 1.3, 152), ("cedar_back_column", (37.4, -24.1), 1.45, 306),
              ("cedar_back_column", (12.8, -32.9), 1.5, 100), ("cedar_back_column", (-11.5, -29.1), 1.3, 254), ("cedar_back_column", (-42.1, -9.6), 1.45, 48),
              ("cedar_back_column", (-43.9, 14.8), 1.5, 202), ("cedar_back_column", (-49.2, 27.0), 1.35, 279)]
BOSCO_MACCHIE = [("maple_back", (-10.8, 57.5), 0.62, 0), ("maple_back", (-3.4, 64.0), 0.72, 70), ("maple_back", (2.7, 56.9), 0.62, 140),
                 ("maple_back", (26.8, 46.5), 0.95, 30), ("maple_back", (30.0, 36.5), 0.85, 100), ("maple_back", (35.5, 44.0), 1.1, 170),
                 ("maple_back", (-23.4, 45.0), 0.75, 50), ("maple_back", (-32.5, 50.5), 0.8, 190),
                 ("treefern_back", (-2.8, 56.2), 1.35, 0), ("treefern_back", (-11.8, 53.5), 1.5, 60), ("treefern_back", (-0.6, 64.5), 1.6, 120)]
BOSCO_PIEDE = dict(cedar_back_giant=5.0, cedar_back_column=1.8, maple_back=1.6, treefern_back=1.0)       # raggio sgombro attorno al fusto, a scala 1
FAR_CEDAR, FAR_RISE = (-9.0, 70.0), 10.0        # la vedetta nella nebbia, nel varco tra il cedro e la casa alta
RING_HOUSE_OUT = 7.6        # l'asse del tronco sta 7,6 m dietro la casa tonda
SLIDE = ((14.0, 20.2), (6.2, 11.1))         # dalla terrazza al cortile
STAIR = ((1.4, 24.4), (9.4, 24.4))         # due moduli da 2,5 m

# Case, attrezzi e cose del villaggio: modulo, (u, v), rotazione, quota relativa.
THINGS = [
    ("forest_loggers_house", (-13.0, 20.5), facing(0.3, -0.95), 0), ("forest_loggers_house", (0.4, 50.6), facing(-0.2, -0.98), 0),
    ("forest_tool_shed", (3.4, 18.0), facing(-0.12, -0.99), 0), ("forest_cliff_house", (16.8, 11.0), facing(-0.3, -0.95), 0),
    ("forest_great_house", (7.8, 31.9), facing(-0.55, -0.83), 5), ("forest_gallery_house", (19.4, 23.4), facing(-0.25, -0.97), 5),
    ("forest_great_trestle", (-0.9, 10.9), -28, 0), ("forest_crane", (10.4, 12.4), facing(-0.6, -0.8), 0),
    ("forest_log_giant", (-9.6, 6.2), -30, 0), ("forest_log_giant", (-11.2, 10.2), -28, 0),
    ("forest_great_pile", (-18.4, 9.2), 20, 0), ("forest_small_pile", (4.7, 9.7), -30, 0), ("forest_log_pile", (-24.5, 8.0), 50, 0),
    ("forest_stump_axe", (-5.0, 1.6), 20, 0), ("forest_stump_axe", (-9.6, 13.9), 200, 0), ("forest_stump_axe", (13.8, 1.6), 110, 0),
    ("forest_fire_ring", (3.4, 4.8), 25, 0),
    ("handcart", (9.0, 9.2), 215, 0), ("lumber_rack", (8.7, 19.5), facing(-0.8, -0.6), 0), ("grindstone", (-1.2, 14.4), 30, 0),
    ("spoke_barrel", (0.2, 26.6), 0, 0), ("barrel", (-0.4, 25.8), 40, 0), ("forest_barrel_stack", (12.6, 7.9), 25, 0), ("barrel", (13.6, 4.0), 0, 0), ("barrel_water", (-7.6, 16.9), 0, 0),
    ("woodpile", (-20.6, 21.4), 20, 0), ("woodpile", (-6.0, 48.0), 60, 0), 
    ("trestle", (3.0, 11.9), 15, 0), ("trestle", (4.5, 12.5), 25, 0), ("stool", (-8.0, 15.3), 0, 0), ("bucket", (-8.2, 16.3), 0, 0),
    ("bench", (-11.2, 14.5), facing(0.3, -0.95), 0), ("crate_empty", (12.4, 6.0), 20, 0), ("crate_apples", (13.2, 6.2), 55, 0),
    ("packs", (14.6, 17.6), 10, 5), ("barrel", (14.0, 18.6), 0, 5), ("cask_table", (11.8, 24.6), 30, 5), ("bench", (11.4, 26.2), 60, 5),
    ("lumber_rack", (-19.6, 23.4), facing(-0.95, -0.3), 0),
    ("grindstone", (-8.2, 19.0), 70, 0), ("pot_iron", (6.0, 3.2), 0, 0),
    ("stool", (6.4, 6.2), 0, 0), ("wheelbarrow_clay", (-2.4, 15.8), 120, 0), ("barrel", (8.6, 17.4), 0, 0),
    ("cask", (9.4, 17.9), 40, 0), ("coal_bin", (7.9, 16.2), 0, 0), ("spades", (0.6, 28.0), 90, 0), ("cart", (-9.6, 25.6), 24, 0),
    ("mushroom_logs", (-19.4, 15.4), 15, 0), ("drying_pole", (-18.6, 27.4), 20, 0), ("bench", (20.6, 18.0), facing(-0.25, -0.97), 5),
    ("skein_rack", (24.0, 17.2), facing(-0.25, -0.97), 5), ("crate_apples", (16.2, 18.6), 15, 5), ("pot_iron", (12.6, 22.8), 0, 5),
    ("stool", (12.4, 23.6), 0, 5), ("forest_lantern_post", (-7.2, 11.8), 30, 0), ("forest_lantern_post", (0.6, 30.4), -20, 0),
    ("forest_lantern_post", (10.4, 26.0), 10, 3.75), ("forest_lantern_post", (1.4, -2.0), 60, 0), ("forest_lantern_post", (13.4, 17.6), 0, 5),
    # primo piano: attrezzi e legna attorno alla strada e al fuoco
    ("forest_tool_cart", (7.6, 4.2), -58, 0), ("forest_axe_barrel", (14.4, -0.8), 15, 0), ("forest_hauling_ropes", (6.4, -0.6), 200, 0),
    ("forest_plank_offcuts", (5.4, 14.4), 12, 0), ("forest_axe_barrel", (0.2, 16.4), 120, 0), ("forest_hauling_ropes", (-4.0, 1.4), 70, 0), 
    ("woodpile", (0.0, 21.8), 165, 0), 
    ("woodpile", (26.2, 20.6), 80, 5), ("spoke_barrel", (13.2, 25.2), 0, 5),
]
# Parapetto di tronchi sul ciglio: da, a (il vuoto sta a destra di chi va dal primo punto al secondo). Restano aperti ponte, scala e scivolo.
EDGE_RAILS = [((4.8, 27.3), (8.8, 27.0)), ((13.0, 16.9), (15.6, 14.1)), ((15.6, 14.1), (19.4, 13.1)), ((19.4, 13.1), (23.4, 12.6)),
              ((23.4, 12.6), (27.4, 12.6))]
# Lanterne legate ai tronchi: cedro, verso (u, v), quota sopra il cortile, distanza dal centro a cui sta la corteccia.
TRUNK_LANTERNS = [(CEDAR_A, (0.75, -0.66), 8.2, 4.4), (CEDAR_B, (-0.3, -0.95), 11.6, 4.35), (CEDAR_A, (0.98, 0.2), 1.6, 5.4)]
# Fuochi e lanterne: (u, v), altezza sul terreno, poi scala della fiamma oppure colore, energia e raggio.
FIRES = [((3.4, 4.8), 0.12, 0.75)]
LAMPS = [((-11.4, 15.8), 2.3, "#FFB45A", 2.4, 8.0), ((2.8, 14.9), 2.4, "#FFA94E", 2.6, 8.5), ((7.4, 29.2), 2.6, "#FFB45A", 2.4, 8.0),
         ((18.2, 18.8), 2.4, "#FFB45A", 2.6, 9.0), ((-0.4, 46.0), 2.3, "#FFB45A", 2.2, 8.0), ((15.0, 6.9), 2.2, "#FFB45A", 1.8, 7.0)]
LAMPS += [(beyond(cedar, way, bark + 0.8), up - 0.28 - (TERRACE_RISE if cedar is CEDAR_B else -1.0), "#FFB45A", 2.4, 8.5) for cedar, way, up, bark in TRUNK_LANTERNS]
LAMPS += [((FAR_CEDAR[0] + 5.4, FAR_CEDAR[1] - 4.5), FAR_RISE + 2.4, "#FFA94E", 4.5, 14.0), ((FAR_CEDAR[0], FAR_CEDAR[1] - 7.0), FAR_RISE + 1.3, "#FFB45A", 2.0, 8.0)]
# Le lanterne sotto la gronda delle due case tonde e sui balconi della casa alta: nella tavola le assi sono dorate anche in ombra.
LAMPS += [((-11.1, 22.2), 17.6, "#FFB45A", 6.5, 12.0), ((20.4, 33.2), 12.6, "#FFB45A", 6.5, 12.0), ((7.1, 25.6), 8.2, "#FFB45A", 5.5, 11.0)]
LAMPS += [(p, 1.9, "#FFB45A", 2.2, 7.5) for kind, p, _, _ in THINGS if kind == "forest_lantern_post"]
# Mezze misure dei muri, per il verde ai loro piedi (il davanti resta libero).
FOOT = dict(forest_loggers_house=(4.6, 3.9), forest_tool_shed=(3.8, 2.5), forest_great_house=(4.4, 4.0), forest_gallery_house=(5.6, 3.8))


# Terra battuta e segatura attorno a chi lavora: (u, v), raggio pieno, sfumatura. Il resto del cortile e' muschio e aghi.
EARTH = [((3.4, 4.8), 2.2, 2.2), ((-10.8, 17.2), 1.2, 2.0), ((3.0, 15.4), 1.8, 1.8), ((6.4, 10.0), 0.8, 1.8), ((11.4, 6.6), 0.8, 1.8), ((17.8, 18.4), 1.4, 2.0),
         ((10.4, 26.0), 1.0, 1.8), ((0.4, 24.4), 0.9, 1.6), ((7.0, 28.6), 1.0, 1.6), ((12.2, 19.0), 0.8, 1.6)]
SAWDUST = [((-0.3, 10.2), 2.1, 1.2), ((0.6, 7.8), 1.3, 1.2), ((2.6, 9.0), 1.0, 1.2), ((-1.6, 8.2), 0.8, 1.1), ((-5.4, 1.8), 0.5, 1.2), ((-9.6, 14.1), 0.4, 1.2), ((13.8, 1.8), 0.4, 1.2), ((3.7, 12.2), 0.5, 1.2)]
# Fumo dei comignoli: casa, punto della canna nel modulo (x, alto, z), larghezza dello sbuffo.
CHIMNEYS = dict(forest_loggers_house=(-2.08, 5.2, -0.55, 0.6))


def paint():
    """Macchie dipinte nel terreno [x, z, raggio, sfumatura]. Solchi e pozze della strada li disegna la vernice del terreno
    lungo `lines()["yard_road"]` (TerrainQuality.YARD_PAINT)."""
    return dict(earth=[[*world(p), core, soft] for p, core, soft in EARTH], sawdust=[[*world(p), core, soft] for p, core, soft in SAWDUST])


def smokes():
    """Comignoli accesi [x, z, altezza sul terreno, larghezza]: il fuoco da campo ha gia' il fumo suo."""
    out = []
    for kind, p, yaw, _ in THINGS:
        if kind in CHIMNEYS:
            (lx, up, lz, size), a, (x, z) = CHIMNEYS[kind], math.radians(yaw), world(p)
            out.append([round(x + lx * math.cos(a) + lz * math.sin(a), 2), round(z - lx * math.sin(a) + lz * math.cos(a), 2), up, size])
    return out


def lines():
    """Linee lungo cui cresce il verde: retro e fianchi delle case, piede della terrazza, strada."""
    feet = []
    for kind, p, yaw, _ in THINGS:
        if kind in FOOT:
            (hx, hz), a, (x, z) = FOOT[kind], math.radians(yaw), world(p)
            feet.append([[round(x + lx * math.cos(a) + lz * math.sin(a), 2), round(z - lx * math.sin(a) + lz * math.cos(a), 2)]
                         for lx, lz in ((hx, hz), (hx, -hz), (-hx, -hz), (-hx, hz))])
    front = [world(p) for p in [(6.2, 45.2), (2.0, 43.2), (2.2, 36.5), (2.2, 27.8)]], TERRACE[2:7]
    return dict(house_foot=feet, terrace_foot=[[list(p) for p in line] for line in front], yard_road=[[list(p) for p in ROAD[:NORTH + 1]]])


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
    for a, b in zip(ROAD[:-3], ROAD[1:-2]):
        d, _ = _segment(X, Z, a, b)
        h = np.minimum(h, yard - ROAD_DROP + np.maximum(d - ROAD_HALF, 0.0) * 0.3)                         # prima della terrazza: lo sperone le sta accanto e non va scavato
    h = np.maximum(h, h * (1 - t) + top * t)
    h = np.where(edge > 0, top, h)
    for (x, z), level in zip(CEDARS, (-1.0, TERRACE_RISE, -1.0)):
        d = np.hypot(X - x, Z - z)
        w = np.clip((CEDAR_PAD + 3.0 - d) / 3.0, 0, 1)
        h = np.where(edge * (1 if level > 0 else -1) > 0.5, h * (1 - w) + (yard + level) * w, h)
    top_end, foot_end = world(SLIDE[0]), world(SLIDE[1])
    d, t = _segment(X, Z, top_end, foot_end)
    h = np.where((d < 1.5) & (t > 0.03), np.minimum(h, top + 1.0 - 6.0 * t - 0.8), h)
    h = np.where((d < 1.5) & (t > 0.75), np.maximum(h, yard - 0.3), h)
    away = np.hypot(X - world(HUMP)[0], Z - world(HUMP)[1]) / HUMP_REACH
    h = h + HUMP_RISE * np.exp(-away ** 2 * 1.4)
    for p, size, _ in BACK_CEDARS + [t[1:] for t in BOSCO_TRONCHI + BOSCO_GIRO if t[0] == "cedar_back_giant"]:  # un po' di terra sotto le radici dei giganti, mai fino alle strade
        away = np.hypot(X - world(p)[0], Z - world(p)[1])
        mound = h.flat[np.argmin(away)] - ROOT_SLOPE * np.maximum(away - 5.0 * size, 0.0)
        h = np.where((away < 8.5 * size) & (mound - h < ROOT_FILL), np.maximum(h, mound), h)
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

    low, high = yaw_along((0, 0), (LOW_WAY[0], -LOW_WAY[1])), yaw_along((0, 0), (HIGH_WAY[0], -HIGH_WAY[1]))
    for (x, z), size, turn in zip(CEDARS, (GROWN, GROWN, 1.0), CEDAR_YAW):
        out.append(dict(k="giant_cedar", x=x, z=z, yaw=turn, zone="yard", s=size))
    for p, size, turn in BACK_CEDARS:
        out.append(dict(k="cedar_back_giant", x=world(p)[0], z=world(p)[1], yaw=turn, zone="yard", s=size))
    put("forest_rope_bridge_10", beyond(CEDAR_A, LOW_WAY, RING_REACH + LOW_BRIDGE / 2), TERRACE_RISE, low)
    put("forest_rope_bridge_18", beyond(CEDAR_A, LOW_WAY, -RING_REACH - BRIDGE / 2), TERRACE_RISE, low)
    put("forest_rope_bridge_16", beyond(CEDAR_A, HIGH_WAY, RING_REACH + HIGH_BRIDGE / 2), TREE_RISE, high)
    put("forest_trunk_ring_hatch", CEDAR_C, 5.0, low + 180)                 # la chiocciola arriva al varco opposto al ponte
    put("forest_spiral_stair", CEDAR_C, -1.0, low + 180)
    put("forest_great_ring_hatch", CEDAR_A, TERRACE_RISE, low)
    put("forest_great_spiral_6", CEDAR_A, -1.0, low)
    # La scala arriva al ponte; le due case si girano verso il cortile, una a sinistra e una a destra, come nella tavola.
    for cedar, turn, ring, at in ((CEDAR_A, high, "forest_great_ring_west", 234), (CEDAR_B, high + 180, "forest_great_ring_east", 148)):
        angle = math.radians(turn + at)
        way = (math.cos(angle), math.sin(angle))
        put(ring, cedar, TREE_RISE, turn)
        put("forest_great_spiral_11", cedar, TERRACE_RISE, turn)
        put("forest_great_ring_house", beyond(cedar, way, RING_HOUSE_OUT), TREE_RISE, facing(*way))
    for kind, p, yaw, rise in THINGS:
        put(kind, p, rise, yaw, not kind.startswith("forest_"))
    out.append(dict(k="giant_cedar", x=world(FAR_CEDAR)[0], z=world(FAR_CEDAR)[1], yaw=85, zone="yard"))
    put("forest_far_lookout", FAR_CEDAR, FAR_RISE, facing(0.13, -0.99))
    for cedar, way, up, bark in TRUNK_LANTERNS:
        put("forest_trunk_lantern", beyond(cedar, way, bark), up, facing(*way))
    for a, b in EDGE_RAILS:                                          # moduli da 4 m, stretti quanto basta; un palo chiude la fila
        du, dv = b[0] - a[0], b[1] - a[1]
        put("forest_edge_rail_4", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), TERRACE_RISE, facing(dv, -du))
        if b not in [first for first, _ in EDGE_RAILS]:
            put("forest_edge_post", b, TERRACE_RISE, facing(dv, -du))
    top, foot = world(SLIDE[0]), world(SLIDE[1])
    put("forest_log_slide", SLIDE[1], TERRACE_RISE + 1.0 - 6.0, yaw_climb(foot, top))
    for i in range(2):
        put("forest_root_stairs", (STAIR[0][0] + 4.0 * i, STAIR[0][1]), 2.5 * i, yaw_climb(world(STAIR[0]), world(STAIR[1])))
    for kind, p, size, turn in BOSCO_TRONCHI + BOSCO_GIRO + BOSCO_MACCHIE:
        out.append(dict(k=kind, x=world(p)[0], z=world(p)[1], yaw=turn, zone="yard", s=size))
    return out


def decks(yard):
    """Superfici calpestabili sopra il terreno: ponti di corda e scala di radici."""
    out = []
    for start, way, rise, span in ((CEDAR_A, LOW_WAY, TERRACE_RISE, RING_REACH + LOW_BRIDGE), (CEDAR_C, LOW_WAY, TERRACE_RISE, FAR_REACH + BRIDGE),
                                   (CEDAR_A, HIGH_WAY, TREE_RISE, RING_REACH + HIGH_BRIDGE)):
        level = round(yard + rise, 2)
        out.append([*world(start), level, *world(beyond(start, way, span)), level, 0.9])
    out.append([*world(STAIR[0]), yard, *world(STAIR[1]), round(yard + TERRACE_RISE, 2), 1.4])
    return out


def lights():
    """Fuochi [x, z, altezza, scala] e lanterne [x, z, altezza, colore, energia, raggio] per il layout."""
    fires = [[*world(p), up, size] for p, up, size in FIRES]
    return fires, [[*world(p), *rest] for p, *rest in LAMPS]


def rooms():
    """Piazzole (x, z, raggio) senza alberi ne' cespugli."""
    out = [(*world(p), 6 if "house" in kind or "shed" in kind else 3) for kind, p, _, _ in THINGS if kind.startswith("forest_")]
    out += [(x, z, 7) for x, z in (*CEDARS, world(FAR_CEDAR), *[world(p) for p, _, _ in BACK_CEDARS])] + [(*world(p), 4) for p in (*STAIR, *SLIDE)]
    # quarto valore: il bosco seminato si scosta dai fusti nuovi, gli alberi al bordo restano
    out += [(*world(p), round(BOSCO_PIEDE[kind] * size, 1), 1) for kind, p, size, _ in BOSCO_TRONCHI + BOSCO_GIRO + BOSCO_MACCHIE]
    return out + [(*world(p), 7) for p in [(0, 4), (0, 12), (-2, 20), (7, 9), (9, 3), (8, 28), (18, 18), (20, 44), (-3, -5), (-10, 3), (0, 46), (-1, 34)]]
