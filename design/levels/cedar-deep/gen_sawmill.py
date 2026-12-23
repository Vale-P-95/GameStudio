"""Cedar Deep: la segheria ad acqua sul Cedar Run, dalla tavola 36 (`assets/art/concept/world`, approvata).

La segheria sta sulla sponda ovest, con la ruota nel fiume (+X) e il fronte a sud (+Z); le capanne dei
boscaioli si aprono sul sentiero del ritorno. Ogni costruzione ha un piccolo piano proprio nel terreno.
"""
import math

import numpy as np

MILL = (52.0, 196.0)
FLOOR = 28.8        # pavimento della segheria: il fondo della ruota arriva nel letto del fiume
FACE_PATH = 90.0    # fronte verso est (+X), per le case a ovest del sentiero

STEP_Z = 205.2      # gradino del torrente sotto la ruota: a monte il letto resta alto, poi salta
STEP_BED = 25.7


def river_x(z):
    """Ascissa del filo del Cedar Run fra la ruota e il gradino."""
    return 64.2 + (z - 196.0) * 0.3


# modulo, (x, z), rotazione (0 = fronte a sud), raggio del piano (0 = segue il terreno)
HOMES = [
    ("forest_long_house", (19.0, 214.0), FACE_PATH, 7.5),
    ("forest_a_frame_hut", (21.0, 178.0), 62.0, 5.0),
    ("forest_root_hut", (13.0, 196.0), 100.0, 6.0),
    ("forest_stilt_hut", (48.0, 224.0), -68.0, 5.0),
]
PROPS = [
    ("forest_log_stack", (37.0, 213.0), 28.0), ("forest_log_stack", (41.0, 181.0), -72.0),
    ("forest_log_cradle", (27.0, 222.0), 105.0), ("forest_log_cradle", (33.0, 180.0), 64.0),
    ("forest_plank_stack", (46.0, 209.0), -15.0), ("forest_plank_stack", (25.0, 188.0), 96.0),
    ("forest_log_sled", (23.0, 204.0), 35.0), ("forest_saw_rack", (40.5, 206.5), 8.0),
    ("forest_stump_axe", (37.5, 203.0), 140.0), ("basket_logs", (43.5, 205.0), 20.0),
    ("forest_log_giant", (34.0, 170.0), -38.0), ("woodpile", (17.0, 205.0), 80.0),
    ("barrel", (44.0, 204.5), 0.0), ("trestle", (35.0, 207.0), 70.0), ("handcart", (30.0, 207.5), -110.0),
    ("forest_lantern_post", (35.0, 199.0), 20.0), ("forest_lantern_post", (27.0, 213.0), -40.0),
]
YARD = [(40.0, 196.0, 15.0), (44.0, 208.0, 8.0), (30.0, 205.0, 7.0), (21.0, 214.0, 8.0), (21.0, 178.0, 7.0),
        (14.0, 196.0, 8.0), (47.0, 223.0, 7.0), (37.0, 182.0, 6.0),
        (54.0, 214.0, 10.0), (58.0, 230.0, 9.0), (68.0, 186.0, 8.0), (73.0, 200.0, 11.0), (75.0, 215.0, 10.0),
        (46.0, 238.0, 8.0)]     # terra battuta e sponde aperte, senza alberi


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _height(h, x, z):
    half = h.shape[0] // 2
    return float(h[int(round(z)) + half, int(round(x)) + half])


def shape(X, Z, h):
    """Piani sotto la segheria (con il piazzale davanti) e sotto le capanne."""
    out = h.copy()
    # rettangolo della segheria: a est il piano finisce netto e sotto resta il muro di fondazione
    dx = np.maximum(np.maximum(37.0 - X, X - 58.5), 0)
    dz = np.maximum(np.maximum(189.5 - Z, Z - 208.0), 0)
    w = _smooth(7.0, 0.0, np.hypot(dx, dz)) * _smooth(60.5, 58.5, X)
    out = out * (1 - w) + FLOOR * w
    for _, (x, z), _, r in HOMES:
        level = _height(h, x, z)
        w = _smooth(r + 6.0, r * 0.85, np.hypot(X - x, Z - z))
        out = out * (1 - w) + level * w
    # il gradino della cascata, solo nel solco del torrente
    ramp = _smooth(197.0, 200.0, Z) * (Z <= STEP_Z) * _smooth(4.0, 2.6, np.abs(X - river_x(Z)))
    out = out + np.maximum(STEP_BED - out, 0) * ramp
    return out


def water(h):
    mx, mz = MILL
    z = STEP_Z - 0.2
    x = river_x(z)
    level = min(_height(h, x, z - 1.0), STEP_BED) + 0.24
    drop = level - (_height(h, x, z + 2.0) + 0.22)
    return dict(flume=[round(mx + 12.45, 2), FLOOR, round(mz + 2.0, 2)],
                cascades=[[round(x - 0.75, 2), round(level, 2), round(z, 2), 25.0, 1.25, round(drop, 2)],
                          [round(x + 0.85, 2), round(level - 0.06, 2), round(z + 0.45, 2), 6.0, 0.95, round(drop - 0.06, 2)]])


# modello di masso della gola, scostamento dal filo del torrente (x), z, affondamento, giro, misura
STONES = [(1, -2.4, 205.4, 0.1, 20, 0.95), (0, 2.5, 205.0, 0.2, 140, 1.05), (3, -1.3, 207.2, 0.25, 260, 0.6),
          (2, 1.6, 207.6, 0.2, 75, 0.7), (5, 0.2, 209.4, 0.3, 310, 0.45), (4, -2.9, 208.6, 0.2, 190, 0.8),
          (0, 2.8, 209.8, 0.3, 45, 0.55), (2, -2.6, 201.0, 0.2, 110, 0.7), (5, 2.7, 200.2, 0.2, 230, 0.6),
          (3, 0.15, 205.3, 0.15, 33, 0.55), (0, -1.9, 206.3, 0.2, 290, 0.45), (2, 1.9, 206.0, 0.25, 130, 0.4),
          (1, -2.8, 193.0, 0.3, 300, 0.55), (3, 2.6, 190.5, 0.2, 15, 0.8), (4, 3.0, 213.5, 0.2, 160, 0.65),
          (3, -2.5, 214.8, 0.25, 85, 0.5)]


def boulders(h):
    out = []
    for model, dx, z, sink, yaw, size in STONES:
        x = river_x(z) + dx
        out.append([model, round(x, 2), round(_height(h, x, z) + 0.45 * size - sink, 2), z, yaw, size])
    return out


def objects(h):
    out = []

    def put(kind, x, z, yaw, y=None):
        out.append(dict(k=kind, x=round(x, 2), z=round(z, 2), y=round(_height(h, x, z) if y is None else y, 2), yaw=yaw, zone="sawmill"))

    mx, mz = MILL
    put("forest_sawmill", mx, mz, 0.0, FLOOR)
    put("forest_log_flume", mx + 12.45, mz + 2.0, 0.0, FLOOR)
    put("forest_log_chute", mx - 5.0, mz - 6.3, -20.0, FLOOR)
    put("forest_mill_walkway", mx - 10.25, mz + 4.45, 0.0, FLOOR - 0.35)
    put("forest_mill_walkway", mx - 16.25, mz + 4.45, 0.0, FLOOR - 0.35)
    for kind, (x, z), yaw, _ in HOMES:
        put(kind, x, z, yaw)
    for kind, (x, z), yaw in PROPS:
        put(kind, x, z, yaw)
    return out


def rooms():
    return [list(spot) for spot in YARD]


def lamps():
    """Lanterne sotto il tetto della segheria: x, z, altezza dal suolo, colore, energia, raggio."""
    mx, mz = MILL
    return [[mx - 3.0, mz + 1.0, 3.2, "#FFB45A", 2.0, 8.0], [mx + 3.5, mz - 1.0, 3.0, "#FFA94E", 1.8, 7.0]]


def smokes():
    """Comignoli delle capanne: x, z, altezza sul terreno, larghezza."""
    out = []
    for kind, (x, z), yaw, _ in HOMES:
        if kind in ("forest_long_house", "forest_root_hut", "forest_stilt_hut"):
            a = math.radians(yaw)
            out.append([round(x - math.sin(a), 2), round(z - math.cos(a), 2), 5.0, 0.45])
    return out
