"""Eight Vales, la valle piu' bassa: gola di bambu', risaie, torrente e montagna (concept `04-eight-vales-bambu.jpg`,
`06-eight-vales-borgo.jpg`, approvati da Valerio il 22/12/2026).

La gola si disegna come nella tavola: `u` verso destra e `v` in profondita' da chi sta sul guado; le quote sono
quelle del mondo. Le rampe nascono dai moduli: gradone 1,2 m in 3,6, scala 3,25 m in 7,8, ponte vermiglio 14 m.
"""
import math

import numpy as np
from skimage.measure import find_contours

N, HALF = 512, 256
H_MIN, H_MAX = 0.0, 260.0
SEED = 808
POOL_Y, SHELF_Y, TOP_Y, BRIDGE_Y = 40.0, 47.8, 66.0, 53.2
STEP_RISE, STEP_RUN = 1.2, 3.6              # mountain_path_steps
STAIR_RISE, STAIR_RUN = 3.25, 7.8           # mountain_stairs

LOWER_FALL = dict(u=-2.0, lip=30.0, top=SHELF_Y, foot=POOL_Y, width=5.4, throw=2.2)
UPPER_FALL = dict(u=-2.0, lip=52.0, top=TOP_Y - 0.5, foot=SHELF_Y, width=4.6, throw=3.0)
POOL = dict(c=(-2.0, 14.5), a=12.5, b=13.5)
BRIDGE_SIZE = 1.35                          # il ponte vermiglio domina la gola: 19 m, come nella tavola
BRIDGE = ((-11.45, 38.0), (7.45, 38.0))


def g(p):
    """Da (u, v) della gola a (x, z) della mappa."""
    return (round(p[0], 2), round(150.0 - p[1], 2))


def facing(du, dv):
    """Rotazione di un modulo che guarda verso (du, dv)."""
    return round(math.degrees(math.atan2(du, -dv)), 1)


def climb(foot, top):
    """Rotazione di una scala che sale da `foot` a `top`, punti (u, v): il modulo sale verso -Z."""
    return round(math.degrees(math.atan2(-(top[0] - foot[0]), top[1] - foot[1])), 1)


# Il passaggio, dal guado al pianoro: (u, v, quota) di ogni piede e di ogni testa
STEPS = [(11.4, 3.6, 40.7), (15.2, 17.5, 45.5)]                         # quattro gradoni in fila
LEDGE = [(15.2, 17.5, 45.5), (14.4, 20.4, 45.9), (10.0, 22.0, 46.5)]
STAIRS = [((9.8, 22.6, 46.5), (11.2, 30.27, 49.75)), ((11.3, 31.5, 49.8), (9.6, 39.11, 53.05)),     # a destra, fino al ponte
          ((-13.4, 40.6, 53.3), (-14.4, 48.33, 56.55)), ((-14.5, 49.9, 56.6), (-14.1, 57.69, 59.85)),   # a sinistra, nel taglio di roccia
          ((-13.2, 64.6, 61.0), (-12.6, 72.38, 64.25))]
LINKS = [[(11.2, 30.27, 49.75), (11.3, 31.5, 49.8)], [(9.6, 39.11, 53.05), (7.7, 40.2, 53.15), (7.45, 38.0, 53.2)],
         [(-11.45, 38.0, 53.2), (-12.6, 38.8, 53.2), (-13.4, 40.6, 53.3)], [(-14.4, 48.33, 56.55), (-14.5, 49.9, 56.6)],
         [(-14.1, 57.69, 59.85), (-13.2, 64.6, 61.0)], [(-12.6, 72.38, 64.25), (-12.0, 84.0, 66.6)]]
SHELTER = ((21.0, 19.0), 45.5, 4.4)
ROAD_IN = [(-46, -103), (-36, -78), (-27, -48), (-20, -24), (-13.6, -6), (-9.4, 2.4)]
FORD = [(-7.4, 2.8), (-5.2, 2.2), (-2.9, 2.9), (-0.6, 2.1), (1.7, 2.8), (4.0, 2.3), (6.2, 3.0), (8.4, 2.7)]
OUTFLOW = [(-1.0, 1.0), (-3, -18), (6, -48), (-4, -78), (0, -103)]
# torrente del pianoro, in coordinate della mappa, da sotto il borgo alla cascata alta: (x, z, quota del letto)
RIVER = [(-2.2, 2.4, 71.6), (-6, 14, 70.0), (-2, 26, 69.0), (1.5, 38, 68.2), (-4, 52, 67.2), (1, 66, 66.4), (0.5, 82, 65.6), (-2, 98, 65.2)]
RIVER_HALF = 2.4
VALE_PATH = [(-12, 66), (-14, 56), (-12, 46), (-6.5, 40.0), (-3.6, 38.86), (6, 36.2), (10.5, 28), (10.0, 18), (8.5, 9.5)]
VALE_BRIDGE = ((1.3, 37.5), 15.5, 1.5)       # centro, rotazione, misura: scavalca il torrente da riva a riva
GROVE = 250                                 # ciuffi di bambu' e aceri sui versanti della gola
EDGE = [(256, 90), (170, 74), (130, 62), (90, 52), (55, 45), (25, 38), (0, 34), (-14, 34.5), (-30, 36), (-44, 35), (-60, 30), (-78, 20), (-95, 22), (-125, 36), (-142, 16), (-162, 4), (-184, 30), (-206, 90), (-256, 100)]   # ciglio a est: (z, x)
# prato e boschi ai lati: quota per z, da nord a sud
SIDE = [(-256, 92), (-215, 95), (-180, 108), (-150, 118), (-110, 116), (-80, 101), (-40, 90), (-10, 78), (8, 73), (40, 69.5), (65, 67.5), (100, 68), (125, 65), (150, 57), (175, 50), (205, 47), (256, 45)]
WEST = [(-256, 60), (-90, 34), (-40, 30), (0, 52), (60, 66), (110, 44), (160, 56), (256, 80)]     # dove comincia il versante: (z, -x)
RICE = dict(box=(-62.0, -10.0, -4.0, 62.0), step=0.9)       # ventaglio di risaie a ovest del torrente


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def segment(X, Z, a, b):
    """Distanza dal segmento e posizione 0..1 lungo di esso."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz), t


def curve(at, points, soft=9):
    """Valore di una spezzata (posizione, valore) in `at`, con gli spigoli arrotondati su circa `soft` metri."""
    axis = np.arange(-300.0, 301.0)
    points = sorted(points)
    line = np.interp(axis, *zip(*points))
    kernel = np.hanning(2 * soft + 3)[1:-1]
    line = np.convolve(np.pad(line, soft, mode="edge"), kernel / kernel.sum(), mode="valid")
    return np.interp(at, axis, line).astype(np.float32)


def line_field(X, Z, line):
    """Distanza da una spezzata [x, z, quota] e quota nel punto piu' vicino."""
    away, level = np.full(X.shape, 1e9, np.float32), np.zeros(X.shape, np.float32)
    for a, b in zip(line, line[1:]):
        d, t = segment(X, Z, a, b)
        near = d < away
        away, level = np.where(near, d, away), np.where(near, a[2] + (b[2] - a[2]) * t, level)
    return away, level


def shelf(X, Z, h, line, half, up=3.0, down=3.0, reach=9.0):
    """Un sentiero piano largo 2 x `half`: ai lati il terreno risale o scende al massimo di `up` e `down` per metro."""
    away, level = line_field(X, Z, line)
    out = np.maximum(away - half, 0.0)
    return np.where(away < reach, np.clip(h, level - down * out, level + up * out), h)


def rise(out, slope):
    """Sponda che parte dolce e si fa ripida: non taglia i monti lontani."""
    out = np.maximum(out, 0.0)
    return slope * out + 0.02 * out ** 2


def ramps(X, Z, h, stairs, half=1.9, sunk=0.32):
    """Il terreno sotto le scale: una rampa appena piu' bassa dei gradini."""
    for a, b in stairs:
        d, t = segment(X, Z, a, b)
        level = a[2] + (b[2] - a[2]) * t - sunk * np.clip(np.minimum(t, 1 - t) * 12, 0.45, 1)
        w = np.clip(half + 1.0 - d, 0, 1)
        h = h * (1 - w) + level * w
    return h


def to_map(points):
    return [(*g(p[:2]), p[2]) for p in points]


def land(X, Z, noise):
    """La montagna prima di gola e borgo: pianoro al centro, versante a ovest, vuoto sulle nuvole a est."""
    big, mid, fine = noise
    side = curve(Z, SIDE)
    west = -curve(Z, WEST) + 7 * mid + 9 * big
    beyond = np.maximum(west - X, 0.0)
    h = side + 74 * (1 - np.exp(-beyond / 70.0)) + 12 * mid * np.clip(beyond / 30, 0, 1) + 30 * big * np.clip(beyond / 60, 0, 1)
    void = np.maximum(X - curve(Z, EDGE) - 3.0 * mid, 0.0)
    drop = 2.6 * np.minimum(void, 14) + 1.1 * np.clip(void - 14, 0, 40) + 0.25 * np.clip(void - 54, 0, 200)
    drop *= 0.9 + 0.3 * mid
    return h - drop + 1.2 * mid + 0.3 * fine, drop


def rice_slope(X, Z):
    """Pendio di partenza delle risaie: scende sempre verso sud, cosi' ogni quota ha una sola curva."""
    return 66.4 + 0.075 * (62 - Z) + 0.10 * np.maximum(-14 - X, 0) + 0.7 * np.sin(X * 0.11 + 0.6) + 0.5 * np.sin(Z * 0.13)


def rice(X, Z, h):
    """Risaie a gradoni: campi piani con argini curvi che seguono il pendio. Restituisce anche la maschera dei campi."""
    x0, x1, z0, z1 = RICE["box"]
    inside = smoothstep(x0, x0 + 9, X) * smoothstep(x1, x1 - 4, X) * smoothstep(z0, z0 + 8, Z) * smoothstep(z1, z1 - 8, Z)
    step = RICE["step"]
    slope = rice_slope(X, Z) / step
    part = slope - np.floor(slope)
    bank = np.clip((part - 0.90) / 0.10, 0, 1)
    lip = np.where(part > 0.5, part - 1, part)
    rim = np.exp(-((lip - 0.03) / 0.05) ** 2) * 0.24                       # argine sul ciglio di valle di ogni campo
    field = np.floor(slope) * step + bank * step + rim
    flat = (inside > 0.5) & (part > 0.08) & (part < 0.91)
    return h * (1 - inside) + field * inside, flat


def carve(X, Z, h, noise):
    """Scava pozza, gola, due salti d'acqua, sentieri e torrente."""
    big, mid, fine = noise
    U, V = X, 150.0 - Z
    # pianoro: torrente che scende dal borgo alla cascata alta
    away, bed = line_field(X, Z, RIVER)
    h = np.where(Z < 100, np.minimum(h, bed + 1.0 + rise(away - RIVER_HALF - 1.2, 0.5)), h)
    h = np.where((Z < 99) & (away < RIVER_HALF + 1.2), np.minimum(h, bed + 1.0 * np.clip(away - RIVER_HALF + 0.6, 0, 1.8) / 1.8), h)
    # gola: fondo a quote diverse, pareti ripide, a sud si apre in una valletta
    centre = np.interp(V, (-106, -60, -10, 0, 27, 34, 60), (0, 0, -2, -2, -2, -2, -2))
    half = np.interp(V, (-106, -50, -12, 2, 14, 24, 29, 33, 47, 51.5), (34, 30, 19, 16.5, 16, 13.5, 9.6, 9.2, 9.0, 5.2))
    floor = np.interp(V, (-106, -40, -4, 2, 28.6, 30.0, 50.6, 52.0), (35, 38.6, 40.6, 40.7, 40.9, 48.6, 48.9, 67.5))
    wall = np.interp(V, (-60, -8, 6, 20, 27, 60), (0.55, 0.8, 1.35, 2.1, 3.3, 3.3))
    rock = 0.9 * np.sin(V * 0.42 + 1.0) + 0.6 * np.sin(V * 0.93 + U * 0.2) + 1.6 * mid
    out = np.maximum(np.abs(U - centre) - half + rock, 0.0)
    cut = floor + wall * out + 1.4 * mid * np.clip(out / 5, 0, 1)
    h = np.where(V < 52.5, np.minimum(h, cut), h)
    # terrazza dei bambu' a sinistra della pozza
    d = np.hypot((U + 21.5) / 8.0, (V - 9.0) / 12.0)
    h = np.where(V < 30, h * (1 - smoothstep(1.35, 0.85, d)) + (43.0 + 0.8 * mid) * smoothstep(1.35, 0.85, d), h)
    # pozza e canale d'uscita
    a = np.arctan2(V - POOL["c"][1], U - POOL["c"][0])
    e = np.hypot((U - POOL["c"][0]) / POOL["a"], (V - POOL["c"][1]) / POOL["b"]) + 0.05 * np.sin(3 * a + 1) + 0.035 * np.sin(5 * a)
    basin = np.where(e < 1.0, POOL_Y - 0.25 - 3.4 * (1 - e ** 2), POOL_Y - 0.25 + 5.2 * (e - 1.0))
    h = np.where(e < 1.22, np.minimum(h, basin), h)
    line = [(*g(p), y) for p, y in zip(OUTFLOW, (39.5, 38.4, 37.0, 35.8, 34.6))]
    away, bed = line_field(X, Z, line)
    h = np.where(V < 2.5, np.minimum(h, bed + rise(away - 2.2, 0.5)), h)
    bar, _ = segment(X, Z, g(FORD[0]), g(FORD[-1]))
    h = np.where(bar < 1.6, np.maximum(h, POOL_Y - 0.55), h)                 # secca sotto le pietre del guado
    # ripiano fra i due salti
    away = np.abs(U - centre)
    h = np.where((V > 30.6) & (V < 50.4) & (away < 6.0), np.minimum(h, SHELF_Y - 0.35 + 0.9 * np.maximum(away - 2.6, 0.0)), h)
    lip = np.where((V > 29.6) & (V < 31.2) & (away < 2.7), SHELF_Y - 0.25, h)
    h = np.where((V > 51.4) & (V < 54) & (away < 2.3), TOP_Y - 0.75, lip)
    # passaggio: strada d'ingresso, gradoni, cengia, ponte, taglio a sinistra
    inn = [(*g(p), y) for p, y in zip(ROAD_IN, (46.5, 45, 43.6, 42.4, 41.2, 40.6))]
    h = shelf(X, Z, h, inn, 1.8, 0.7, 0.7, 12)
    (cx, cy), level, r = SHELTER
    h = shelf(X, Z, h, [(*g((cx - 0.5, cy)), level), (*g((cx + 0.5, cy)), level)], r, 1.6, 2.4, r + 9)
    h = shelf(X, Z, h, to_map([(15.2, 17.5, 45.5), (17.5, 18.6, 45.5)]), 1.8, 1.6, 2.6, 7)
    walk = [to_map(s) for s in [STEPS, LEDGE] + [list(s) for s in STAIRS] + LINKS]
    for line in walk:
        h = shelf(X, Z, h, line, 1.75, 3.2, 3.0, 8.0)
    for line in walk:                                                       # di nuovo: un tratto non deve sporcare quello accanto
        d, y = line_field(X, Z, line)
        w = np.clip(2.6 - d, 0, 1)
        h = h * (1 - w) + y * w
    for end, side in zip(BRIDGE, (-1, 1)):                                   # testate del ponte
        x, z = g(end)
        d, _ = segment(X, Z, (x + side * 0.6, z), (x + side * 4.0, z))
        w = np.clip(3.2 - d, 0, 1)
        h = h * (1 - w) + BRIDGE_Y * w
    h = ramps(X, Z, h, [tuple(to_map(s)) for s in STAIRS])
    d, t = segment(X, Z, *to_map(STEPS))
    w = np.clip(2.6 - d, 0, 1)
    h = h * (1 - w) + (STEPS[0][2] + (STEPS[1][2] - STEPS[0][2]) * t - 0.25) * w
    return h


def vale(X, Z, h):
    """Sentiero del pianoro fino ai piedi del borgo."""
    ground = lambda p: float(h[int(round(p[1])) + HALF, int(round(p[0])) + HALF])
    line = [(*p, max(ground(p), 66.4)) for p in VALE_PATH]
    line[0], line[-1] = (*VALE_PATH[0], 66.6), (*VALE_PATH[-1], 72.6)
    for i in (4, 5):
        line[i] = (*VALE_PATH[i], 69.9)                                      # testate del ponticello
    line[3], line[6], line[7] = (*VALE_PATH[3], 69.4), (*VALE_PATH[6], 70.8), (*VALE_PATH[7], 71.8)
    away, _ = line_field(X, Z, RIVER)
    return np.where(away > RIVER_HALF + 0.2, shelf(X, Z, h, line, 1.3, 0.6, 0.6, 8.0), h), line


def objects():
    """Moduli della gola e del pianoro: [modulo, x, z, quota o None (a terra), rotazione, scala]."""
    out = []

    def put(kind, p, yaw=0.0, y=None, s=1.0, zone="gorge"):
        x, z = p
        item = dict(k=kind, x=round(x, 2), z=round(z, 2), yaw=round(yaw, 1), zone=zone)
        if y is not None:
            item["y"] = round(y, 2)
        if s != 1.0:
            item["s"] = round(s, 2)
        out.append(item)

    rng = np.random.default_rng(SEED)
    (u0, v0, y0), (u1, v1, y1) = STEPS
    for i in range(4):
        t = i / 4
        put("mountain_path_steps", g((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t)), climb((u0, v0), (u1, v1)), y0 + STEP_RISE * i)
    for a, b in STAIRS:
        put("mountain_stairs", g(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)), climb(a, b), a[2])
    for p, y in ((FORD[-1], 0), (((13.0, 1.4)), 0)):
        put("mountain_path_landing", g(p) if p != FORD[-1] else g((11.2, 2.2)), rng.uniform(-20, 20), 40.62)
    for p, y, yaw in (((15.4, 19.0), 45.45, 20), ((18.0, 19.2), 45.45, 95), ((11.6, 21.6), 46.3, 70), ((8.4, 39.0), 53.1, 80), ((-11.8, 38.4), 53.1, 85),
                      ((-13.8, 61.2), 60.35, 5), ((-12.4, 74.6), 64.6, 0), ((-12.2, 78.8), 65.5, 6)):
        put("mountain_path_landing", g(p), yaw, y)
    mid_u = (BRIDGE[0][0] + BRIDGE[1][0]) / 2
    put("mountain_red_bridge", g((mid_u, BRIDGE[0][1])), 0, BRIDGE_Y, BRIDGE_SIZE)
    for u, turn in ((BRIDGE[0][0] + 2.3, 0), (BRIDGE[1][0] - 2.3, 180)):
        put("mountain_bridge_pier", g((u, BRIDGE[0][1])), turn, BRIDGE_Y - 0.25, BRIDGE_SIZE)
    (cu, cv), level, _ = SHELTER
    put("mountain_rest_shelter", g((cu, cv)), facing(-0.8, -0.6), level)
    put("mountain_moss_lantern", g((12.0, 12.6)), 30, None)
    put("mountain_moss_lantern", g((-11.6, 41.4)), 200, None)
    put("mountain_moss_lantern", g((6.6, 40.2)), 120, None)
    for i, (u, v) in enumerate(FORD):
        put("mountain_ford_stone", g((u, v)), 47 * i, POOL_Y - 0.02, 1.0 if i % 3 else 1.25)
    # canneto: pareti fitte dietro il riparo e a sinistra della pozza, macchie sui cigli
    for u, v, kind, s in ((-19.5, 5.5, "a", 1.0), (-22.5, 11.0, "c", 1.05), (-24.5, 4.0, "a", 1.1), (-19.0, 13.5, "a", 0.95), (-26.5, 15.0, "c", 1.0), (-22.0, 18.0, "a", 0.9),
                          (-17.6, 1.0, "b", 1.0), (-27.0, -3.0, "c", 1.0), (-20.5, -3.4, "a", 0.9),
                          (25.0, 14.0, "c", 1.0), (27.0, 20.0, "c", 1.1), (24.6, 25.4, "a", 1.0), (20.0, 26.4, "a", 0.95), (30.5, 25.0, "a", 1.1), (31.0, 14.0, "c", 1.0),
                          (17.6, 30.5, "a", 0.9), (22.0, 32.5, "c", 1.0), (28.0, 33.0, "c", 1.05), (17.8, 37.0, "b", 1.0), (25.0, 40.0, "c", 1.0), (32.0, 40.5, "a", 1.1),
                          (19.0, 44.0, "a", 0.95), (24.0, 48.5, "c", 1.0), (24.5, 6.0, "a", 0.95), (21.5, 0.0, "b", 1.0), (29.0, 5.5, "c", 1.0), (33.0, -2.0, "c", 1.0),
                          (-22.5, 34.0, "a", 1.0), (-26.0, 40.0, "c", 1.0), (-21.0, 45.0, "a", 0.9), (-29.0, 30.0, "c", 1.0), (-24.0, 27.0, "a", 1.0), (-27.0, 50.0, "c", 1.05),
                          (-21.5, 55.0, "a", 1.0), (-24.0, 62.0, "c", 1.0), (12.0, 56.0, "a", 0.9), (17.0, 60.0, "c", 1.0), (24.0, 57.0, "a", 1.0)):
        put("mountain_bamboo_" + kind, g((u, v)), rng.uniform(0, 360), None, s)
    for u, v, kind, s in ((-13.8, 25.4, "a", 1.0), (-15.2, 33.5, "a", 1.15), (-18.6, 22.5, "a", 1.2), (-16.4, 15.8, "b", 1.3), (-8.4, 45.5, "b", 1.3), (16.6, 24.6, "a", 0.95), (24.4, 22.0, "a", 1.05), (17.0, 14.0, "b", 1.2),
                          (14.2, 34.4, "b", 1.2), (15.5, 41.8, "a", 1.1), (5.0, 45.0, "b", 1.2), (-9.4, 56.0, "a", 0.95), (7.0, 58.0, "a", 1.0), (20.0, 9.0, "b", 1.4), (-14.8, -2.5, "b", 1.2), (18.4, -6.0, "a", 1.0), (-24, -14, "a", 1.1)):
        put("mountain_maple_" + kind, g((u, v)), rng.uniform(0, 360), None, s)
    for u, v, yaw, s in ((-15.8, 29.5, 12, 1.25), (12.6, 44.5, 200, 1.25), (-7.2, 54.6, -20, 1.0), (4.4, 55.0, 190, 1.0), (15.4, 27.5, 170, 1.0)):
        put("mountain_cliff_pine", g((u, v)), yaw, None, s)
    # riva della pozza, un modulo ogni quattro metri con l'acqua davanti
    for i in range(20):
        a = 2 * math.pi * i / 20
        u, v = POOL["c"][0] + (POOL["a"] + 0.25) * math.cos(a), POOL["c"][1] + (POOL["b"] + 0.2) * math.sin(a)
        if v < 4.0 or v > 26.5:
            continue
        put("mountain_pool_shore", g((u, v)), facing(-math.cos(a), -math.sin(a)), POOL_Y - 0.12)
        u, v = POOL["c"][0] + (POOL["a"] + 2.0) * math.cos(a), POOL["c"][1] + (POOL["b"] + 1.7) * math.sin(a)
        kind = ("mountain_wild_bank", "mountain_gorge_rock_a", "mountain_wild_bank", "mountain_gorge_rock_b")[i % 4]
        put(kind, g((u, v)), facing(-math.cos(a), -math.sin(a)), None)
    for u, v, kind, s in ((-14.6, 0.4, "a", 0.8), (-12.6, 4.6, "b", 1.0), (9.6, 12.6, "a", 1.1), (12.4, 10.4, "b", 1.2), (18.8, 12.4, "a", 1.2), (18.2, 5.6, "a", 1.15), (9.6, 0.2, "b", 1.0), (14.6, -1.8, "a", 1.0),
                          (-6.4, 27.6, "b", 1.1), (3.0, 27.2, "a", 0.8), (-7.8, 32.4, "b", 1.0), (4.2, 33.4, "b", 1.0), (-6.6, 48.2, "a", 0.8), (3.2, 47.4, "b", 1.1), (-0.4, 43.0, "b", 0.6), (-3.6, 35.4, "b", 0.6),
                          (13.4, 24.4, "b", 1.0), (17.6, 21.8, "b", 1.0), (24.0, 17.0, "b", 1.0), (-16.0, 8.4, "a", 1.0), (-14.6, -5.0, "b", 1.1)):
        put("mountain_gorge_rock_" + kind, g((u, v)), rng.uniform(0, 360), None, s)
    for u, v, s in ((-7.2, -0.8, 1.3), (-12.8, 0.6, 1.2), (-8.6, -1.6, 1.1), (-11.8, 6.2, 1.1), (-10.8, 24.2, 1.2), (-9.4, 25.6, 1.0), (10.4, 8.2, 1.1), (11.0, 9.6, 1.2), (9.6, 19.4, 1.0), (22.6, 14.6, 1.1), (18.4, 15.0, 1.0),
                    (17.4, 10.6, 1.0), (6.2, 24.8, 1.0), (-15.0, 11.0, 1.1), (13.2, 16.6, 0.9), (-6.6, 33.6, 0.9), (7.0, 41.4, 0.9)):
        put("mountain_irises", g((u, v)), rng.uniform(0, 360), None, s)
    bank = np.random.default_rng(34)
    for i in range(34):                                                       # iris in mazzi sulla riva, piu' fitti davanti
        a = math.radians(bank.choice((205, 235, 265, 300, 330, 20)) + bank.uniform(-9, 9))
        u, v = POOL["c"][0] + (POOL["a"] + bank.uniform(0.7, 2.1)) * math.cos(a), POOL["c"][1] + (POOL["b"] + bank.uniform(0.7, 2.1)) * math.sin(a)
        if min(math.hypot(u - q[0], v - q[1]) for q in FORD) > 2.2:
            put("mountain_irises", g((u, v)), bank.uniform(0, 360), None, bank.uniform(0.9, 1.4))
    for _ in range(64):
        v = rng.uniform(-14, 62)
        u = rng.choice((-1, 1)) * rng.uniform(13, 32) - 1
        put("mountain_undergrowth_" + rng.choice(("a", "b")), g((u, v)), rng.uniform(0, 360), None, rng.uniform(0.8, 1.15))
    # canneto fitto sui due versanti: chiude la gola di verde fino al cielo, con qualche acero acceso in mezzo
    walks = [p[:2] for line in (*STAIRS, *LINKS, STEPS, LEDGE, ROAD_IN) for a, b in zip(line, line[1:]) for p in np.linspace(a[:2], b[:2], 9)]
    taken = [(o["x"], 150.0 - o["z"]) for o in out if any(t in o["k"] for t in ("bamboo", "maple", "pine", "shelter"))]
    grove = tries = 0
    while grove < GROVE and tries < 60000:
        tries += 1
        side = rng.choice((-1, 1))
        reach = 14.5 + 38.0 * rng.random() ** 1.5                           # piu' fitto accanto alla gola
        u, v = side * reach - (3 if side < 0 else 0), rng.uniform(-40, 76)
        if min(math.hypot(u - a, v - b) for a, b in walks) < 3.6 or min(math.hypot(u - a, v - b) for a, b in taken) < 2.5:
            continue
        taken.append((u, v))
        grove += 1
        tall = 1.0 + 0.55 * smoothstep(15.0, 30.0, abs(u))                  # dietro le canne salgono: un anfiteatro verde
        if grove % 8 == 0:
            put("mountain_maple_a", g((u, v)), rng.uniform(0, 360), None, rng.uniform(1.0, 1.5))
        else:
            put("mountain_bamboo_" + rng.choice(("a", "c", "c")), g((u, v)), rng.uniform(0, 360), None, tall * rng.uniform(0.9, 1.15))
    # pianoro: ponticello, lanterne lungo la via, rive del torrente
    (x, z), turn, size = VALE_BRIDGE
    put("mountain_bridge_arc", (x, z), turn, 69.85, size, "vale")
    for x, z, yaw in ((-10.6, 64.0, 60), (-14.6, 47.0, 0), (10.8, 34.6, 40), (12.2, 21.0, -30), (31.0, 44.0, 90)):
        put("mountain_moss_lantern", (x, z), yaw, None, 1.0, "vale")
    for (xa, za, _), (xb, zb, _) in zip(RIVER, RIVER[1:]):
        n = math.hypot(xb - xa, zb - za)
        for i in range(int(n / 3.4)):
            t = (i + 0.5) * 3.4 / n
            for side in (-1, 1):
                x, z = xa + (xb - xa) * t - side * (zb - za) / n * 3.4, za + (zb - za) * t + side * (xb - xa) / n * 3.4
                if abs(z - 38.5) < 3.2 or rng.random() < 0.2:
                    continue
                kind = rng.choice(("mountain_wild_bank", "mountain_wild_bank", "mountain_gorge_rock_b", "mountain_irises"))
                put(kind, (x, z), math.degrees(math.atan2((zb - za) / n * side, -(xb - xa) / n * side)) + rng.uniform(-15, 15), None, rng.uniform(0.7, 1.05), "vale")
    for x, z, kind, s in ((20, 78, "maple_a", 1.1), (14, 58, "maple_a", 1.0), (28, 62, "cliff_pine", 1.3), (-18, 72, "maple_a", 1.0), (30, 30, "maple_a", 1.1), (22, 44, "maple_b", 1.4), (-66, 40, "maple_a", 1.2), (-64, 14, "maple_a", 1.0),
                          (33, 48, "cliff_pine", 1.4), (16, 72, "gorge_rock_a", 1.2), (26, 52, "gorge_rock_a", 1.0), (24, 24, "gorge_rock_b", 1.3)):
        put("mountain_" + kind, (x, z), rng.uniform(0, 360) if "pine" not in kind else 180, None, s, "vale")
    # prato davanti al borgo: boschetti, orti, massi e cespugli al posto dell'erba nuda
    ways = [*VALE_PATH, (8.4, 8.2), (14.0, 4.6), (18.5, -1.0)]
    stream = [(x, z) for x, z, _ in RIVER]
    meadow, tries = [], 0
    while len(meadow) < 92 and tries < 20000:
        tries += 1
        x, z = rng.uniform(4, 40), rng.uniform(3, 88)
        if min(segment(np.array([x]), np.array([z]), a, b)[0][0] for line in (ways, stream) for a, b in zip(line, line[1:])) < 3.6:
            continue
        if any(math.hypot(x - a, z - b) < 2.6 for a, b in meadow) or math.hypot(x - 31, z - 42) < 4.0 or (x > 30 and abs(z - 40) < 11):   # la vista di Cloud Edge resta aperta
            continue
        meadow.append((x, z))
        kind, low, high = (("undergrowth_b", 0.7, 1.2), ("undergrowth_a", 0.6, 1.0), ("maple_b", 0.8, 1.4), ("maple_a", 0.8, 1.2), ("bamboo_c", 0.8, 1.1), ("bamboo_a", 0.8, 1.1), ("gorge_rock_b", 0.6, 1.2),
                           ("irises", 0.9, 1.3), ("wild_bank", 0.7, 1.0))[int(rng.choice(9, p=(0.27, 0.12, 0.09, 0.08, 0.10, 0.07, 0.09, 0.09, 0.09)))]
        put("mountain_" + kind, (x, z), rng.uniform(0, 360), None, rng.uniform(low, high), "vale")
    put("mountain_banners", (32.0, 40.0), 80, None, 1.0, "vale")
    put("bench", (30.0, 42.0), 90, None, 1.0, "vale")
    # Il masso della riva est a (11.8, 130.8) sporgeva nel vuoto con tre sassi sospesi.
    return [o for o in out if not (o["k"] == "mountain_gorge_rock_a" and math.dist((o["x"], o["z"]), (11.8, 130.8)) < 0.5)]


def rice_curves(want, flat, inner=0.0, space=1.2, shortest=3.0):
    """Curve di livello delle risaie alla quota `want` (in gradoni), dove il campo e' piano; la valle sta a destra."""
    x0, x1, z0, z1 = RICE["box"]
    cell = 0.5
    X, Z = np.meshgrid(np.arange(x0, x1 + cell, cell), np.arange(z0, z1 + cell, cell))
    slope = rice_slope(X, Z) / RICE["step"]
    out = []
    for curve in find_contours(slope, want):
        pts = [(x0 + b * cell, z0 + a * cell) for a, b in curve]
        thin, run = [pts[0]], []
        for p in pts[1:]:
            if math.dist(p, thin[-1]) >= space:
                thin.append(p)
        for p in thin + [None]:
            if p is not None:
                e = 0.2
                up = np.array([rice_slope(p[0] + e, p[1]) - rice_slope(p[0] - e, p[1]), rice_slope(p[0], p[1] + e) - rice_slope(p[0], p[1] - e)])
                up = up / max(float(np.hypot(*up)), 1e-6)
                q = (p[0] + up[0] * inner, p[1] + up[1] * inner)
                if flat[int(round(q[1])) + HALF, int(round(q[0])) + HALF]:
                    run.append((p, up))
                    continue
            if len(run) > 2 and sum(math.dist(a[0], b[0]) for a, b in zip(run, run[1:])) >= shortest:
                (a, up), (b, _) = run[0], run[1]
                if (b[0] - a[0]) * -up[1] + (b[1] - a[1]) * up[0] < 0:     # giu' = (-dz, dx) del verso
                    run.reverse()
                out.append([[round(q[0], 2), round(q[1], 2)] for q, _ in run])
            run = []
    return out


def rice_levels():
    x0, x1, z0, z1 = RICE["box"]
    X, Z = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1))
    slope = rice_slope(X, Z) / RICE["step"]
    return range(int(slope.min()), int(slope.max()) + 1)


def rice_rows(flat, rows=9):
    """File di riso, spezzate [[x, z], ...] che seguono la curva di ogni argine dentro i campi piani."""
    return [c for level in rice_levels() for k in range(rows) for c in rice_curves(level + 0.15 + 0.66 * k / (rows - 1), flat)]


def rice_lips(flat):
    """Ciglio di valle di ogni campo, per gli argini di terra."""
    return [c for level in rice_levels() for c in rice_curves(level + 0.01, flat, 1.3)]

