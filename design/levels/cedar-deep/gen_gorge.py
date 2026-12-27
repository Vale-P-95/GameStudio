"""Cedar Deep: la gola del Cedar Run, dal concept `01-cedar-ponti.jpg` (approvato da Valerio, 22/12/2026).

Tre quote leggibili: fondo con torrente e sentiero di ritorno, sponde con il sentiero principale,
secondo passaggio in alto fra due cedri. Il letto del fiume scende sempre: la gola nasce dove il
rilievo lo sbarrava. Coordinate come in `gen_layout.py` (X est, Z sud), misure in metri.
"""
import math

import numpy as np

DEPTH = 3.4                 # incisione del letto fuori dalla gola
GORGE = (-32.0, 96.0)       # tratto in gola, coordinata Z del fiume
FLOOR = 6.0                 # mezza larghezza media del fondo
SWELL = 1.6                 # slarghi e strette
STREAM = 2.2                # mezza larghezza dell'acqua, incisa di STREAM_CUT
STREAM_CUT = 0.8
WALL = 4.0                  # metri di salita per metro (76 gradi)
BANK = 0.7                  # fuori dalla gola: sponde percorribili

# Asse del fiume in gola, con anse; `gen_layout.py` lo unisce al resto del corso.
COURSE = [(-45, -90), (-31, -52), (-27, -30), (-15, -16), (-14, 2), (-4, 16), (0, 32), (9, 46), (11, 60), (23, 72), (30, 92)]


def alongside(shares):
    """Punti sul fondo: (indice in COURSE, distanza dall'asse; negativa verso ovest)."""
    out = []
    for i, off in shares:
        (x0, z0), (x1, z1) = COURSE[i - 1], COURSE[i + 1]
        n = math.hypot(x1 - x0, z1 - z0)
        out.append((round(COURSE[i][0] + (z1 - z0) / n * off, 1), round(COURSE[i][1] - (x1 - x0) / n * off, 1)))
    return out


# Sentiero di ritorno sul fondo: guada verso est a meta' gola e passa sotto la scala.
RETURN_PATH = [*alongside([(2, -4.2), (3, -3.4), (4, -4.2)]), (-9, 12), (-1, 18), *alongside([(6, 3.6), (7, 2.9), (8, 3.2), (9, 4.0)])]
# Ponte di tronco (C07a): luce di 18 m da sponda a sponda, sul percorso critico.
LOG_BRIDGE = dict(a=(1.6, 52.4), b=(14.4, 39.6))
PAD = 2.6                   # raggio delle teste di sponda che reggono il ponte
# Ponte di corda: 20 m fra le passerelle ad anello di due cedri. Salite a chiocciola da 6 m: due a ovest, una a est.
ROPE_CEDARS = [(-16.4, 24.2), (8.4, 4.8)]
# Cedri che incorniciano la gola come nella tavola: accanto alla cengia, sopra la scala, sul fondo.
CEDARS = [(-4.3, 66.0), (33.8, 34.4), (37.0, 60.0), (27.0, -1.0), (-28.5, 40.0), (-16.0, 84.0), (1.0, 104.0)]
# Giro di ogni cedro: le radici del modello arrivano a 8,8 m e il taglio alla loro base (2,2 m sotto il piede) deve restare nel terreno.
CEDAR_TURN = {(-16.4, 24.2): 300, (8.4, 4.8): 30, (-4.3, 66.0): 40, (33.8, 34.4): 20, (37.0, 60.0): 115, (27.0, -1.0): 5, (-28.5, 40.0): 300, (-16.0, 84.0): 30,
              (1.0, 104.0): 65}
ROOT_SLOPE, ROOT_FILL = 0.28, 2.6      # pendenza del dosso sotto le radici, spessore massimo di terra riportata
RING_RISE = [12.0, 6.0]
# Sentiero sul ciglio ovest, dal campo dei boscaioli alla testa del ponte: la gola si apre subito a destra.
RIM_PATH = [(-24.0, 101.0), (3.0, 91.0), (11.6, 84.0), (11.0, 77.0), (7.0, 71.0), (2.6, 65.5), (0.8, 59.0), LOG_BRIDGE["a"]]
EAST_PATH = [LOG_BRIDGE["b"], (19.4, 34.2), (28.0, 22.0)]
EAST_RIM = [(16.6, 34.0), LOG_BRIDGE["b"], (17.2, 43.4)]
RAIL = 3.0                  # passo dei paletti del corrimano di corda
LANTERNS = [(-0.9, 53.4), (16.6, 38.0), (9.4, 79.0), (15.0, 47.6)]
CEDAR_PAD = 7.0
GATEHOUSE, GATEHOUSE_REACH = (26.0, 38.2), 4.5       # portineria ai piedi del cedro (33.8, 34.4), vedi gen_places.py
ROOTS, ROOT_FROM, ROOT_LENGTH = 9, 5.4, 9.0       # radici per cedro, distanza dall'asse, lunghezza del pezzo
# Scala nella parete est: due rampe da tre moduli (2,5 m di salita su 4 di pianta) e un pianerottolo.
STAIR_RISE = 15.0
STAIR = [(17.5, 43.0, 1.0), (22.9, 53.7, 0.5), (23.6, 55.2, 0.5), (19.2, 57.4, 0.5), (18.5, 55.9, 0.5), (13.1, 45.2, 0.0)]
RETURN_HALF = 1.8           # mezza larghezza libera del sentiero di ritorno
SHELF = 1.9                 # mezza larghezza piana del sentiero sul ciglio
OVER_GROUND = 0.05          # il ponte sta appena sopra le sponde: alla stessa quota chi cammina passa sotto il piano e cade
STAIR_WIDTH = 1.4           # mezza larghezza
UNDER_STEPS = 0.25          # il terreno sta sotto i gradini
# Scivolo dei tronchi: dal pianerottolo verso il fondo, 6 m di dislivello su 12.
SLIDE = [(23.2, 57.8), (24.8, 69.7)]
SLIDE_DROP = 6.0


def dense(points, step=1.0):
    """Punti lungo la linea spezzata, uno ogni `step` metri."""
    out = []
    for (x0, z0), (x1, z1) in zip(points[:-1], points[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return np.array(out + [points[-1]], dtype=np.float32)


def _segment(X, Z, a, b):
    """Distanza dal segmento e posizione 0..1 lungo di esso."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz), t


def bed_profile(h, line, half):
    """Quota del letto lungo il fiume: segue il terreno ma non risale mai, e nella gola scende regolare."""
    ground = np.array([h[int(round(z)) + half, int(round(x)) + half] for x, z in line]) - DEPTH
    bed = np.minimum.accumulate(ground)
    inside = np.where((line[:, 1] > GORGE[0]) & (line[:, 1] < GORGE[1]))[0]
    first, last = inside[0], inside[-1]
    bed[first:last + 1] = np.linspace(bed[first], min(bed[last], bed[first] - 5.0), last - first + 1)
    bed = np.minimum.accumulate(bed)
    kernel = np.ones(15) / 15
    return np.convolve(np.pad(bed, 7, mode="edge"), kernel, mode="valid")


def carve(X, Z, h, river, half):
    """Scava letto, gola, piazzole del ponte e scala. Restituisce il terreno e le quote utili al layout."""
    line = dense(river)
    bed = bed_profile(h, line, half)
    dist = np.full(X.shape, 1e9, dtype=np.float32)
    floor = np.zeros(X.shape, dtype=np.float32)
    gorge = np.zeros(X.shape, dtype=np.float32)
    for (x, z), level in zip(line, bed):
        i0, i1 = max(int(z) + half - 45, 0), min(int(z) + half + 46, h.shape[0])
        j0, j1 = max(int(x) + half - 45, 0), min(int(x) + half + 46, h.shape[1])
        box = np.s_[i0:i1, j0:j1]
        d = np.hypot(X[box] - x, Z[box] - z)
        near = d < dist[box]
        dist[box] = np.where(near, d, dist[box])
        floor[box] = np.where(near, level, floor[box])
        inside = np.clip(min(z - GORGE[0], GORGE[1] - z) / 14.0, 0.0, 1.0)
        gorge[box] = np.where(near, inside, gorge[box])

    def height_near(point):
        return float(h[int(round(point[1])) + half, int(round(point[0])) + half])

    def bed_near(point):
        return float(floor[int(round(point[1])) + half, int(round(point[0])) + half])

    def level_disc(h, point, level, radius, soft):
        away = np.hypot(X - point[0], Z - point[1])
        w = np.clip((radius + soft - away) / soft, 0, 1)
        w = w * w * (3 - 2 * w)
        return h * (1 - w) + level * w

    # sponde del ponte e piedi dei cedri: quote decise dai moduli, prima dello scavo
    foot = round(bed_near(STAIR[-1]) + STREAM_CUT, 2)
    rim = foot + STAIR_RISE
    for point in (LOG_BRIDGE["a"], LOG_BRIDGE["b"]):
        h = level_disc(h, point, rim, 6.0, 9.0)
    ring = round(height_near(ROPE_CEDARS[1]) + RING_RISE[1], 2)
    for point, rise in zip(ROPE_CEDARS, RING_RISE):
        h = level_disc(h, point, ring - rise, CEDAR_PAD, 5.0)

    slope = BANK + (WALL - BANK) * gorge
    rock = 0.55 * np.sin(X * 0.9 + Z * 0.35) + 0.45 * np.sin(Z * 0.7 - X * 0.3)      # parete mossa
    swell = SWELL * np.sin(Z * 0.16 + 0.8)                                            # slarghi e strette
    start = FLOOR * (0.7 + 0.3 * gorge) + (rock + swell) * gorge
    h = np.minimum(h, floor + STREAM_CUT + slope * np.maximum(dist - start, 0.0))
    h = np.where(dist < STREAM + 1.0, np.minimum(h, floor + STREAM_CUT * np.clip(dist - STREAM, 0, 1)), h)

    # sul fondo, largo almeno quanto serve al sentiero di ritorno
    for a, b in zip(RETURN_PATH, RETURN_PATH[1:]):
        d, t = _segment(X, Z, a, b)
        low = bed_near(a) + (bed_near(b) - bed_near(a)) * t + STREAM_CUT
        h = np.where(d < 7.0, np.minimum(h, low + WALL * np.maximum(d - RETURN_HALF, 0.0)), h)

    # teste di sponda che sporgono nella gola e reggono il ponte
    for point in (LOG_BRIDGE["a"], LOG_BRIDGE["b"]):
        away = np.hypot(X - point[0], Z - point[1])
        ledge = rim - 5.0 * np.maximum(away - PAD, 0.0) - 9.0 * np.maximum(4.0 - dist, 0.0)     # il sentiero passa sotto
        h = np.where(away < PAD + 4.0, np.maximum(h, ledge), h)

    # mensole dei sentieri sui cigli: pendenza regolare fra campo, ponte e bosco a est, piane per il passo di chi cammina
    for line, start, end in ((RIM_PATH, height_near(RIM_PATH[0]), rim), (EAST_PATH, rim, height_near(EAST_PATH[-1]))):
        path = dense(line, 0.5)
        along = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
        away, level, rim_at = (np.full(X.shape, v, dtype=np.float32) for v in (1e9, 0.0, 0.0))
        for (x, z), done in zip(path, along / along[-1]):
            d = np.hypot(X - x, Z - z)
            near = d < away
            done = np.clip(done * 1.1 - (0.1 if start == rim else 0.0), 0, 1)
            away, level = np.where(near, d, away), np.where(near, start + (end - start) * done, level)
            rim_at = np.where(near, dist[int(round(z)) + half, int(round(x)) + half], rim_at)
        out = np.maximum(away - SHELF, 0.0)
        void = np.clip((rim_at - dist) / 1.5 + 0.5, 0, 1)               # 1 verso la gola, 0 verso il bosco
        reach = SHELF + 6.0 + 8.0 * (1 - void)
        h = np.where(away < reach, np.clip(h, level - (0.35 + 8.65 * void) * out, level + 0.7 * out), h)

    # dosso di terra che le radici dei cedri trattengono: copre le loro punte; dove comincia la parete non arriva
    free = np.ones(X.shape, dtype=bool)
    for line in (RIM_PATH, EAST_PATH, RETURN_PATH):
        for a, b in zip(line, line[1:]):
            free &= _segment(X, Z, a, b)[0] > SHELF + 0.8
    for point in ROPE_CEDARS + CEDARS:
        away = np.hypot(X - point[0], Z - point[1])
        mound = height_near(point) - ROOT_SLOPE * np.maximum(away - 5.0, 0.0)
        h = np.where(free & (away < 13.0) & (mound - h < ROOT_FILL), np.maximum(h, mound), h)

    # scala: una rampa per tratto, a gradini nei modelli e liscia nel terreno
    levels = [round(foot + STAIR_RISE * share, 2) for _, _, share in STAIR]
    for i in range(len(STAIR) - 1):
        d, t = _segment(X, Z, STAIR[i][:2], STAIR[i + 1][:2])
        ramp = levels[i] + (levels[i + 1] - levels[i]) * t
        if levels[i] != levels[i + 1]:
            ramp = ramp - UNDER_STEPS
        w = np.clip(STAIR_WIDTH + 1.0 - d, 0, 1)
        h = h * (1 - w) + ramp * w
    # solco dello scivolo
    d, t = _segment(X, Z, *SLIDE)
    h = np.where((d < 1.8) & (t > 0.02), np.minimum(h, levels[2] - SLIDE_DROP * t - 0.7), h)
    info = dict(course=[list(p) for p in COURSE], rim_y=rim, floor_y=foot, stair=[[x, z, y] for (x, z, _), y in zip(STAIR, levels)],
                log_bridge=[list(LOG_BRIDGE["a"]), list(LOG_BRIDGE["b"])], ring_y=ring,
                rope_cedars=[[x, z, round(ring - rise, 2)] for (x, z), rise in zip(ROPE_CEDARS, RING_RISE)],
                slide=[list(p) for p in SLIDE], landing_y=levels[2])
    return h.astype(np.float32), info


def yaw_along(a, b):
    """Rotazione che porta l'asse X del modulo da `a` verso `b`."""
    return round(math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])), 1)


def yaw_climb(foot, top):
    """Rotazione di una scala: il modulo sale verso -Z."""
    return round(math.degrees(math.atan2(-(top[0] - foot[0]), -(top[1] - foot[1]))), 1)


def rim_points(h, half, path, side, reach=7.0):
    """Ciglio della gola accanto a `path`, dal lato `side` (+1 destra, -1 sinistra camminando): punti ogni metro."""
    def ground(x, z):
        i, j = z + half, x + half
        i0, j0 = int(i), int(j)
        a, b = i - i0, j - j0
        return float((h[i0, j0] * (1 - b) + h[i0, j0 + 1] * b) * (1 - a) + (h[i0 + 1, j0] * (1 - b) + h[i0 + 1, j0 + 1] * b) * a)

    out = []
    for (x0, z0), (x1, z1) in zip(path[:-1], path[1:]):
        n = math.hypot(x1 - x0, z1 - z0)
        out_x, out_z = -(z1 - z0) / n * side, (x1 - x0) / n * side
        for i in range(int(n)):
            x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
            away = 1.2
            while away < reach and ground(x + out_x * (away + 0.8), z + out_z * (away + 0.8)) > ground(x + out_x * away, z + out_z * away) - 0.8:
                away += 0.2
            if away < reach:
                px, pz = x + out_x * away, z + out_z * away
                out.append((px, pz, ground(px, pz), out_x, out_z))
    return out


def rim_lines(h, half):
    """I due cigli come linee, con la gola a destra di chi cammina."""
    return [[[round(p[0], 2), round(p[1], 2)] for p in rim_points(h, half, path, 1)] for path in (RIM_PATH[2:], EAST_RIM)]


def edge_dressing(points, zone, rails=True, roots_every=5):
    """Corrimano di corda e radici che pendono lungo un ciglio trovato da `rim_points`."""
    out = []
    posts = points[:1]
    for p in points[1:]:
        if math.hypot(p[0] - posts[-1][0], p[1] - posts[-1][1]) >= RAIL:
            posts.append(p)
    for a, b in zip(posts, posts[1:]) if rails else ():
        flat = math.hypot(b[0] - a[0], b[1] - a[1])
        if flat < RAIL * 1.7:
            out.append(dict(k="forest_rope_rail", x=round(a[0], 2), z=round(a[1], 2), y=round(a[2], 2), zone=zone, yaw=yaw_along(a, b),
                            pitch=round(math.degrees(math.atan2(b[2] - a[2], flat)), 1)))
    if rails and len(posts) > 1:
        out.append(dict(k="forest_rope_rail_end", x=round(posts[-1][0], 2), z=round(posts[-1][1], 2), y=round(posts[-1][2], 2), zone=zone,
                        yaw=yaw_along(posts[-2], posts[-1])))
    for p in points[2::roots_every]:
        out.append(dict(k="forest_ledge_roots", x=round(p[0] + p[3] * 0.35, 2), z=round(p[1] + p[4] * 0.35, 2), y=round(p[2] - 0.05, 2), zone=zone,
                        yaw=round(math.degrees(math.atan2(p[3], p[4])), 1)))
    return out


def cedar_roots(h, half):
    """Radici lunghe che escono dal piede dei cedri della gola, attraversano il sentiero e seguono il terreno."""
    rng = np.random.default_rng(66)
    out = []

    def ground(x, z):
        return float(h[int(round(z)) + half, int(round(x)) + half])

    for x, z in CEDARS + ROPE_CEDARS:
        turn = rng.uniform(0, 360)
        for i in range(ROOTS):
            angle = math.radians(turn + 360 / ROOTS * (i + rng.uniform(-0.3, 0.3)))
            size = round(float(rng.uniform(0.85, 1.55)), 2)
            wx, wz = math.cos(angle), math.sin(angle)
            a = (x + wx * ROOT_FROM, z + wz * ROOT_FROM)
            b = (a[0] + wx * ROOT_LENGTH * size, a[1] + wz * ROOT_LENGTH * size)
            ya, yb = ground(*a), ground(*b)
            rise = (yb - ya) / (ROOT_LENGTH * size)
            middle = ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if math.dist(a, GATEHOUSE) < GATEHOUSE_REACH:
                continue                                                # sotto il pavimento della portineria (gen_places.py)
            if abs(rise) > 0.55 or abs(middle - (ya + yb) / 2) > 0.8:
                continue                                                # finirebbe nel vuoto o sotto terra
            out.append(dict(k="cedar_root", x=round(a[0], 2), z=round(a[1], 2), y=round(ya - 0.05, 2), zone="gorge", s=size,
                            yaw=yaw_along(a, b), pitch=round(math.degrees(math.atan(rise)), 1)))
    return out


def objects(info, h, half):
    """Moduli della gola per il layout: ponti e anelli hanno quota 0 sul piano, scale e scivolo al piede."""
    out = []

    def put(kind, x, z, y, yaw):
        out.append(dict(k=kind, x=round(x, 2), z=round(z, 2), y=round(y, 2), yaw=yaw, zone="gorge"))

    a, b = LOG_BRIDGE["a"], LOG_BRIDGE["b"]
    put("forest_log_bridge", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, info["rim_y"] + OVER_GROUND, yaw_along(a, b))
    for x, z in ROPE_CEDARS + CEDARS:
        out.append(dict(k="giant_cedar", x=x, z=z, yaw=CEDAR_TURN.get((x, z), 0), zone="gorge"))
    out += cedar_roots(h, half)
    out += edge_dressing(rim_points(h, half, RIM_PATH[2:], 1), "gorge")
    out += edge_dressing(rim_points(h, half, EAST_RIM, 1), "gorge", rails=False, roots_every=4)
    for x, z in LANTERNS:
        out.append(dict(k="forest_lantern_post", x=x, z=z, yaw=20, zone="gorge"))
    west, east = ROPE_CEDARS
    along = yaw_along(west, east)
    put("forest_rope_bridge_20", (west[0] + east[0]) / 2, (west[1] + east[1]) / 2, info["ring_y"], along)
    for (x, z), rise in zip(ROPE_CEDARS, RING_RISE):
        put("forest_trunk_ring_hatch", x, z, info["ring_y"], along)
        for turn in range(int(rise / 6.0)):
            put("forest_spiral_stair", x, z, info["ring_y"] - rise + 6.0 * turn, along)
    for foot, top in ((STAIR[5], STAIR[4]), (STAIR[1], STAIR[0])):
        level = info["floor_y"] + STAIR_RISE * foot[2]
        n = math.hypot(top[0] - foot[0], top[1] - foot[1])
        for i in range(3):
            put("forest_root_stairs", foot[0] + (top[0] - foot[0]) / n * 4 * i, foot[1] + (top[1] - foot[1]) / n * 4 * i,
                level + 2.5 * i, yaw_climb(foot, top))
    put("forest_log_slide", *SLIDE[1], info["landing_y"] - SLIDE_DROP, yaw_climb(SLIDE[1], SLIDE[0]))
    return out


def decks(info):
    """Superfici calpestabili sopra il terreno: ponte di cedro, ponte di corda e rampe di radici."""
    a, b = LOG_BRIDGE["a"], LOG_BRIDGE["b"]
    west, east = ROPE_CEDARS
    out = [[*a, info["rim_y"], *b, info["rim_y"], 1.2], [*west, info["ring_y"], *east, info["ring_y"], 0.9]]
    for (x0, z0, y0), (x1, z1, y1) in zip(info["stair"], info["stair"][1:]):
        out.append([x0, z0, y0, x1, z1, y1, STAIR_WIDTH])
    return out


def lamps():
    """Luce delle lanterne [x, z, altezza, colore, energia, raggio]."""
    return [[x, z, 1.9, "#FFB45A", 2.2, 8.0] for x, z in LANTERNS]
