"""Costa di Floe: banchisa, rupe, piano alto e fondale (concept `10-floe-costa.jpg`, approvato da Valerio il 22/12/2026).

Quote in metri sul mare, che sta a SEA. La banchisa sporge di 1,2 m come i pezzi `floe_shelf_edge_*`; la rupe e' alta
quanto la scala del kit (7,2 m). Le funzioni comuni alle terre (spezzate, rampe) vengono da eight-vales/gen_vale.py.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / "eight-vales"))
from gen_vale import line_field, ramps, smoothstep  # noqa: E402

N, HALF = 512, 256
H_MIN, H_MAX = 0.0, 160.0
SEED = 1010
SEA, SHELF, TOP = 10.0, 11.2, 18.5
EDGE_STEP = 4.0                                  # passo dei pezzi del bordo

# riva, da nord a sud (x, z): il mare sta a ovest
COAST = [(-150, -256), (-128, -222), (-92, -196), (-58, -178), (-44, -160), (-60, -138), (-52, -112), (-34, -92), (-40, -66), (-46, -44), (-36, -22), (-31, -4),
         (-38, 14), (-36, 32), (-24, 47), (-13, 60), (-15, 76), (-30, 92), (-42, 112), (-34, 136), (-22, 158), (-32, 184), (-54, 212), (-62, 256)]
# piede della rupe, da sud a nord e poi a ovest; il piano alto sta a est e a nord
BLUFF = [(96, 256), (78, 214), (60, 186), (66, 158), (58, 134), (47, 112), (50, 92), (44, 74), (47, 58), (40, 42), (40, 24), (39, 8), (37, -5), (13, -5.5), (10.6, -14), (10, -17.6), (-2, -17.6),
         (-7, -20), (-12, -28), (-9, -46), (2, -66), (6, -90), (-4, -112), (-18, -130), (-14, -152), (-22, -178), (-44, -206), (-68, -234), (-86, -256)]
CAVE, CAVE_SIZE = (24.0, -5.0), 1.6             # bocca della grotta, rivolta a sud, e ingrandimento del pezzo del kit
STAIRS = [((4.0, -5.2, SHELF + 0.1), (4.0, -17.2, SHELF + 7.3))]
# rampe di neve fra banchisa e piano alto: (x, z, quota)
SOUTH_RAMP = [(47, 146, SHELF + 0.2), (60, 142, 13.4), (74, 134, 16.2), (84, 122, 18.8)]
NORTH_RAMP = [(6, -140, 19.4), (-6, -146, 17.6), (-18, -156, 14.6), (-28, -166, 11.9), (-34, -174, SHELF + 0.2)]
# sentiero del piano alto: dalla testa della scala all'avamposto e al riparo di Calla
RIM_PATH = [(4, -18.4, 18.5), (3, -26, 18.7), (10, -40, 20.2), (24, -58, 22.6), (42, -72, 25.0), (46, -92, 26.6), (34, -112, 25.0), (18, -128, 21.8), (6, -140, 19.4)]
EAST_PATH = [(42, -72, 25.0), (62, -62, 26.0), (78, -40, 26.2), (90, -8, 25.2), (98, 30, 24.0), (98, 66, 22.6), (92, 98, 20.6), (84, 122, 18.8)]
LOOKOUT = (-3.5, -25.5)
OUTPOST, FAMILY, DEN = (84, -56), (108, 44), (52, -118)
JETTY_AT, JETTY_PARTS = (-34.0, 29.0), 3               # attacco cercato sulla riva, moduli da 3 m
RIDGES = [([(-76, 252), (70, 252), (96, 252)], 3.8), ([(-16, 178), (8, 172), (30, 178), (52, 172)], 3.6), ([(-26, 146), (-6, 140), (12, 146)], 3.0), ([(18, 124), (40, 118), (54, 124)], 2.6),
          ([(-28, 92), (6, 99), (30, 94), (46, 90)], 2.3), ([(-48, -116), (-37, -119), (-21, -117), (-12, -114)], 2.6)]   # creste di pressione, altezza


def snug(p):
    """Il campo stretto attorno al fuoco, come nella tavola: i posti sono disegnati larghi e qui si avvicinano."""
    x, z = p[:2]
    if not (-28 < x < 34 and 2 < z < 63):
        return tuple(p)
    return (round(3 + (x - 3) * 0.86, 2), round(3 + (z - 2) * 0.80, 2), *p[2:])


def coast_line():
    """La riva spezzata dal mare: punti ogni EDGE_STEP metri, con denti e insenature di qualche metro."""
    points = np.array(COAST, float)
    for _ in range(3):                                                    # taglio degli angoli
        points = np.vstack([points[:1], np.stack([points[:-1] * 0.75 + points[1:] * 0.25, points[:-1] * 0.25 + points[1:] * 0.75], 1).reshape(-1, 2), points[-1:]])
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    at = np.arange(0, run[-1], EDGE_STEP)
    line = np.stack([np.interp(at, run, points[:, k]) for k in (0, 1)], 1)
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    teeth = nd.gaussian_filter1d(np.random.default_rng(SEED).normal(0, 1, len(line)), 0.9)
    return line + np.stack([-way[:, 1], way[:, 0]], 1) * np.clip(teeth * 3.4, -3.6, 3.6)[:, None]


def jetty():
    """Attacco del pontile sulla riva, direzione verso il mare e rotazione dei pezzi."""
    line = coast_line()
    i = int(np.argmin(np.hypot(*(line - JETTY_AT).T)))
    way = line[min(i + 2, len(line) - 1)] - line[max(i - 2, 0)]
    way /= np.linalg.norm(way)
    out = np.array([-way[1], way[0]])
    return line[i], out, math.degrees(math.atan2(out[0], out[1]))


def offset_mask(line, close):
    """Distanza con segno da una spezzata chiusa sui bordi `close`: positiva dentro."""
    big = 4
    im = Image.new("1", (N * big, N * big))
    ImageDraw.Draw(im).polygon([((x + HALF) * big, (z + HALF) * big) for x, z in [*line, *close]], fill=1)
    inside = np.asarray(im)
    away = (nd.distance_transform_edt(inside) - nd.distance_transform_edt(~inside)) / big
    return nd.gaussian_filter(away.astype(np.float32), 2)[big // 2::big, big // 2::big]


def shape(X, Z, noise):
    big, mid, fine = noise
    shore = offset_mask([tuple(p) for p in coast_line()] + COAST[-1:], [(400, 400), (400, -400)])                  # positiva sulla banchisa
    bluff = offset_mask(BLUFF, [(-104, -400), (400, -400), (400, 400)])
    rough = 1.3 * mid + 0.4 * fine
    # banchisa: neve portata dal vento, piu' mossa lontano dal campo
    calm = smoothstep(46, 78, np.hypot(X + 2, Z - 28))
    h = SHELF + 0.05 + (0.10 + 0.34 * calm) * np.clip(mid + 0.5 * big, -0.6, 1.4) * smoothstep(1.0, 7.0, shore) + 0.05 * fine * calm
    # dune di vento, col dorso lungo sopravvento, e gradini di ghiaccio dove la banchisa si e' spaccata
    ways = np.minimum.reduce([line_field(X, Z, [(*p[:2], 0.0) for p in line])[0] for line in (NORTH_RAMP, SOUTH_RAMP)])
    open_ = calm * smoothstep(4, 16, ways) * smoothstep(2.5, 9.0, shore) * smoothstep(-1.0, -7.0, bluff)
    t = ((X * 0.82 + Z * 0.57) / 12.5 + 0.55 * mid + 1.1 * big) % 1.0
    dune = np.where(t < 0.7, smoothstep(0, 0.7, t), smoothstep(1.0, 0.7, t))
    h += open_ * 1.5 * dune * np.clip(0.55 + 0.9 * mid, 0.12, 1.2)
    h += open_ * 0.07 * np.sin((X * 0.82 + Z * 0.57) * 1.55 + 5 * mid + 2 * fine)
    crack = 1.1 * big + 0.45 * mid + 0.06 * fine
    h += open_ * (1.3 * smoothstep(0.0, 0.24, crack) + 1.1 * smoothstep(0.38, 0.62, crack) - 0.12 * smoothstep(-0.28, -0.36, crack))
    for line, tall in RIDGES:
        away, along = line_field(X, Z, [(*p, i) for i, p in enumerate(line)])
        gap = 1 - 0.9 * np.exp(-((along - 1.5) / 0.22) ** 2)                 # il varco da cui si passa
        h += tall * gap * np.exp(-(away / 4.6) ** 2) * (0.75 + 0.35 * mid)
    # fondale
    out = np.maximum(-shore - 0.4, 0)
    h = np.where(shore < -0.4, SHELF - np.minimum(3.2 * out, 3.6) - 0.10 * np.minimum(out, 60) + 0.5 * mid * np.minimum(out / 8, 1), h)
    # rupe e piano alto
    loose = smoothstep(16, 34, np.hypot(X - 14, Z + 12))                   # lontano da scala e grotta la rupe si muove
    d = np.maximum(bluff + (2.4 * mid + 1.6 * big + 0.8 * fine) * loose, 0)
    wall = np.minimum(d * 4.6, TOP - SHELF + loose * np.clip(3.2 * big + 2.2 * mid, -2.6, 4.5))
    hills = 0.055 * d + rough * smoothstep(4, 22, d) * 0.9 + (7.0 * np.clip(big + 0.35, 0, 2) + 4.2 * np.clip(mid + 0.1, 0, 2)) * smoothstep(22, 70, d)
    hills += 10.5 * np.exp(-((X - 25) ** 2 + (Z + 19) ** 2) / 210)          # il dosso sopra la grotta
    for start, sill, tall in ((20, 0.02, 4.2), (44, 0.30, 6.0)):            # gradoni di roccia del piano alto
        hills += tall * smoothstep(-0.05, 0.05, big + 0.4 * mid - sill) * smoothstep(start, start + 10, d)
    far = smoothstep(92, 190, d)
    peaks = far * (26 + 34 * np.clip(big + 0.5, 0, 2) + 12 * mid)
    h = np.where(d > 0, h * (1 - np.minimum(d, 1)) + np.minimum(d, 1) * SHELF + wall + hills + peaks, h)
    for line in (RIM_PATH, EAST_PATH):                                    # sul piano alto i pendii si raccordano al sentiero
        away, level = line_field(X, Z, line)
        near = np.where(d > 0, smoothstep(14, 2.2, away), 0)
        h = h * (1 - near) + level * near
    for line in (SOUTH_RAMP, NORTH_RAMP):                                 # le rampe tagliano la rupe e poggiano sulla banchisa
        away, level = line_field(X, Z, line)
        side = np.maximum(away - 2.6, 0)
        h = np.where(away < 14, np.clip(h, level - 1.6 * side, level + 1.3 * side), h)
    for (x, z), size, level in ((OUTPOST, 9, 26.0), (FAMILY, 9, 24.0), (LOOKOUT, 3.5, 18.8), (DEN, 6, 26.0)):
        w = np.where(d > 0, smoothstep(size + 9, size, np.hypot(X - x, Z - z)), 0)
        h = h * (1 - w) + (level + 0.06 * fine) * w
    # la grotta: il terreno le fa posto, la volta e' il pezzo del kit
    hole = (np.abs(X - CAVE[0]) < 5.2 * CAVE_SIZE) & (Z < CAVE[1] + 3) & (Z > CAVE[1] - 9.4 * CAVE_SIZE)
    h = np.where(hole, SHELF, h)
    under = (np.abs(X - STAIRS[0][0][0]) < 5) & (Z < -5) & (Z > -17.4)
    h = np.where(under, np.minimum(h, SHELF + 0.05), h)
    return h, shore, bluff


def facing(a, b):
    """Rotazione di un pezzo in `a` che guarda (+Z) verso `b`."""
    return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
