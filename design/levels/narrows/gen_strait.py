"""Narrows: due rive, stretto, banco di sabbia e fondale (concept `09-narrows-porto.jpg`, approvato da Valerio il 22/12/2026).

Quote in metri, il mare sta a SEA. A est la riva sottovento col porto a gradoni, a ovest quella sopravvento; a nord lo stretto
fra le due rupi (caverna di Scilla e gorgo), in mezzo il banco che con la bassa marea unisce le rive.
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
H_MIN, H_MAX = -6.0, 90.0
SEED = 909
SEA = 10.0
QUAY, T1, LEDGE, T2, T3, T4, TOP = 12.6, 15.85, 19.1, 22.35, 25.6, 28.85, 32.1      # ogni salto e' una scala del kit: 3,25 m
RISE, RUN = 3.25, 7.8

# rive, da sud a nord (x, z)
EAST_SHORE = [(72, 256), (58, 212), (45, 172), (34, 132), (24, 100), (14, 74), (16, 50), (15, 28), (18, 6), (21, -14), (23, -32), (25, -50), (25, -80), (22, -112), (17, -148), (20, -190), (34, -256)]
WEST_SHORE = [(-74, 256), (-66, 204), (-58, 162), (-50, 122), (-40, 92), (-37, 64), (-45, 38), (-51, 10), (-49, -20), (-39, -52), (-29, -90), (-21, -128), (-19, -160), (-23, -200), (-32, -256)]
# piede delle rupi
EAST_CLIFF = [(122, 256), (104, 214), (88, 176), (76, 140), (64, 108), (55, 78), (50, 54), (47, 34), (45, 22), (45, -2), (45, -36), (37, -46), (36, -62), (39, -82), (31, -112), (24, -148), (27, -190), (42, -256)]
WEST_CLIFF = [(-122, 256), (-106, 204), (-94, 162), (-86, 122), (-80, 92), (-78, 64), (-80, 36), (-79, 8), (-70, -18), (-54, -50), (-39, -90), (-29, -128), (-26, -160), (-30, -200), (-42, -256)]
# gradoni del porto: poligono (x0, z0, x1, z1) e quota
FLOORS = [((34.4, -27, 47, 27), QUAY), ((45, -36, 58, 1), T1), ((42.7, -9, 46, -3.6), T1), ((52, 0, 66, 18), LEDGE), ((58, -32, 74, 1), T2), ((65, -1, 74, 18), T2), ((59.4, 11.6, 74, 18), T2 - .2), ((67.4, -30, 73, -21), T3), ((67.4, -43, 73, -33), T4),
          ((46.4, 6, 52.2, 22), T1), ((74, -20, 81, -1), T3)]           # due ripiani solo da vedere: case fitte sulla rupe (concept 09)
WEST_FLOORS = [((-71, 6, -58, 46), 13.0), ((-86, -4, -73, 34), 16.25)]
#          piede, testa (x, z, quota)
STAIRS = [((44.6, 4.6, QUAY), (44.6, 4.6 - RUN, T1)), ((55.4, -5.4, T1), (55.4, -5.4 + RUN, LEDGE)), ((62.4, 8.4, LEDGE), (62.4, 8.4 - RUN, T2)),
          ((70.2, -13.4, T2), (70.2, -13.4 - RUN, T3)), ((70.2, -25.6, T3), (70.2, -25.6 - RUN, T4)), ((70.2, -37.4, T4), (70.2, -37.4 - RUN, TOP)), ((-65.4, 20, 13.0), (-65.4 - RUN, 20, 16.25))]
# sentieri in quota, tagliati nel pendio: (x, z, quota)
HEADLAND = [(70.2, -45.6, TOP), (69.6, -50, TOP + .1), (66, -55, 32.4), (63.5, -58, 32.6)]
BRIDGE = ((63.5, -58, 32.6), (45.5, -58, 32.6))             # ponte di corda verso lo sperone del pino
SPUR = (42.4, -58.0)
RAVINE = [(54.6, -50, 20.0), (54.6, -60, 17.0), (50, -74, 13.0), (38, -82, 11.2), (30.5, -72, 10.4)]
NORTH_WALK = [(69.6, -50, TOP + .1), (72, -66, 33.4), (66, -92, 35.0), (55, -120, 37.0), (45, -148, 38.4), (48, -186, 37.6), (58, -220, 36.6), (70, -246, 36.0)]
SOUTH_ROAD = [(104, 248, 16.4), (92, 222, 15.8), (78, 196, 14.6), (66, 170, 13.4), (56, 142, 12.4), (46, 114, 11.7), (36, 86, 11.3), (28, 62, 11.1), (26, 44, 11.1)]
WEST_WALK = [(-84, -1, 16.4), (-88, -14, 18.6), (-84, -32, 21.8), (-72, -56, 25.0), (-58, -84, 27.6), (-46, -112, 29.4), (-40, -142, 30.2)]
BAR = [(12, 66, 10.55), (0, 62, 10.05), (-12, 60, 10.75), (-24, 62, 10.1), (-40, 66, 10.6)]    # il banco: due guadi di pochi centimetri
CHANNEL = [(10, 38, 8.8), (17, 40, 9.1), (23, 37, 9.3), (28, 40, 9.4), (33, 46, 9.6)]                      # il rivo che resta in secca davanti al porto
CAVE = (19.5, -150.0)                                       # Scilla, in alto sulla rupe est
WHIRL = (-11.0, -150.0)
HUT = (6.0, 122.0)                                          # capanna degli Unbound, sull'acqua


def curve(line, step=2.0, wobble=1.6, seed=0):
    """Spezzata smussata e un poco irregolare."""
    pts = np.array(line, float)
    for _ in range(3):
        pts = np.vstack([pts[:1], np.stack([pts[:-1] * .75 + pts[1:] * .25, pts[:-1] * .25 + pts[1:] * .75], 1).reshape(-1, 2), pts[-1:]])
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    at = np.arange(0, run[-1], step)
    out = np.stack([np.interp(at, run, pts[:, k]) for k in (0, 1)], 1)
    way = np.gradient(out, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    noise = nd.gaussian_filter1d(np.random.default_rng(SEED + seed).normal(0, 1, len(out)), 3.0) * 4.4
    return out + np.stack([-way[:, 1], way[:, 0]], 1) * np.clip(noise * wobble, -wobble * 1.6, wobble * 1.6)[:, None]


def inside(line, close, soft=1.2):
    """Distanza con segno dalla spezzata chiusa sui bordi `close`: positiva dentro."""
    big = 4
    im = Image.new("1", (N * big, N * big))
    ImageDraw.Draw(im).polygon([((x + HALF) * big, (z + HALF) * big) for x, z in [*line, *close]], fill=1)
    mask = np.asarray(im)
    away = (nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask)) / big
    return nd.gaussian_filter(away.astype(np.float32), soft)[big // 2::big, big // 2::big]


def box(X, Z, r):
    """Distanza dal bordo di un rettangolo, positiva dentro."""
    x0, z0, x1, z1 = r
    return np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Z - z0, z1 - Z))


def rows():
    """Righe usate anche da scena e vegetazione."""
    return dict(east=curve(EAST_SHORE, seed=1), west=curve(WEST_SHORE, seed=2), east_cliff=curve(EAST_CLIFF, wobble=.9, seed=3), west_cliff=curve(WEST_CLIFF, wobble=1.4, seed=4))


def bank(X, Z, shore, cliff, noise, tall, calm):
    """Una riva: spiaggia che sale piano, rupe a gradoni, prato mosso in cima."""
    big, mid, fine = noise
    beach = SEA + 0.05 + 0.034 * np.clip(shore, 0, 40) + 0.05 * np.clip(shore - 14, 0, 26) + 0.10 * mid * smoothstep(1, 8, shore)
    beach = np.where(shore < 0, SEA - np.minimum(0.16 * -shore, 1.0) - np.clip((-shore - 5) * 0.55, 0, 9.0) + 0.4 * mid * smoothstep(4, 14, -shore), beach)
    d = np.maximum(cliff + (1.8 * mid + 1.2 * big) * calm, 0)
    crown = tall + (5.0 * big + 2.6 * mid) * calm
    steps = 0.42 * np.clip(d * 4.2, 0, crown) + 0.58 * np.clip((d - 3.2 - 1.5 * mid) * 4.2, 0, crown)       # due balze con una cengia
    hills = 0.10 * np.maximum(d - 9, 0) + (6.0 * np.clip(big + .4, 0, 2) + 2.6 * np.clip(mid, 0, 2)) * smoothstep(14, 60, d) + 0.25 * fine * smoothstep(5, 12, d)
    return beach + np.where(d > 0, steps + hills, 0), d


def shape(X, Z, noise):
    big, mid, fine = noise
    line = rows()
    es, ws = inside([tuple(p) for p in line["east"]] + EAST_SHORE[-1:], [(400, -400), (400, 400)]), inside([tuple(p) for p in line["west"]] + WEST_SHORE[-1:], [(-400, -400), (-400, 400)])
    ec, wc = inside([tuple(p) for p in line["east_cliff"]] + EAST_CLIFF[-1:], [(400, -400), (400, 400)]), inside([tuple(p) for p in line["west_cliff"]] + WEST_CLIFF[-1:], [(-400, -400), (-400, 400)])
    harbour = 0.3 + 0.7 * smoothstep(34, 60, np.hypot((X - 58) * 0.9, (Z + 8) * 0.75))
    tall_e = 21.0 + 10.0 * smoothstep(-34, -14, Z) * smoothstep(120, 62, Z) + 5.0 * smoothstep(-60, -130, Z) - 6.0 * smoothstep(60, 170, Z)
    tall_w = 13.0 + 9.0 * smoothstep(-20, -120, Z) - 1.0 * smoothstep(60, 170, Z)
    east, de = bank(X, Z, es, ec, noise, tall_e, harbour)
    west, dw = bank(X, Z, ws, wc, noise, tall_w, 0.3 + 0.7 * smoothstep(20, 46, np.hypot(X + 74, (Z - 18) * .8)))
    h = np.maximum(east, west)
    # davanti ai gradoni la rupe non sale mai sopra il piano che le sta dietro: dal mare si vedono tutte le case
    top = np.interp(X, [44, 47, 51, 57, 60, 66, 73.5, 78, 82], [QUAY, 15.2, 18.6, 21.4, 23.0, 24.0, 25.5, 36, 48]) + 0.5 * mid
    top += 6.5 * np.maximum(Z - np.interp(X, [44, 54], [29, 20.5]) + 1.2 * mid, 0) + np.where(X < 66, 3.0 * np.maximum(-30 - Z, 0), 3.6 * np.maximum(-26 - Z, 0))
    h = np.where((X > 40) & (Z > -46) & (Z < 44), np.minimum(h, top), h)
    # il porto: i gradoni tagliano la rupe, ognuno col suo salto verticale
    for floors in (FLOORS, WEST_FLOORS):
        for r, level in floors:
            w = np.clip(box(X, Z, r) + 0.5, 0, 1)
            h = h * (1 - w) + (level + 0.02 * fine) * w
    for path, half, up, down in ((HEADLAND, 1.8, 2.6, 2.6), (NORTH_WALK, 1.9, 1.6, 2.2), (SOUTH_ROAD, 2.4, 0.9, 0.3), (WEST_WALK, 1.6, 1.5, 1.7)):
        away, level = line_field(X, Z, path)
        out = np.maximum(away - half, 0)
        h = np.where(away < 13, np.clip(h, level - down * out, level + up * out), h)
    # lo sperone del pino: un pilastro staccato, dall'altra parte del ponte
    d = np.hypot((X - SPUR[0]) * 1.0, (Z - SPUR[1]) * 0.72) + 0.9 * mid
    h = np.where(d < 13, np.maximum(h, np.clip(32.5 - np.maximum(d - 5.2, 0) * 8.5, SEA + .4, 32.5)), h)
    away, level = line_field(X, Z, RAVINE)                                 # la gola sotto il ponte, che scende alla spiaggia
    h = np.minimum(h, level + 3.2 * np.maximum(away - 1.6, 0))
    w = np.clip(2.4 - away, 0, 1)
    h = h * (1 - w) + level * w
    (bx0, bz, by), (bx1, _, _) = BRIDGE                                     # il vuoto sotto il ponte, da un capo all'altro
    w = np.clip(np.minimum(np.minimum(X - bx1 - 0.6, bx0 - 0.6 - X), 2.4 - np.abs(Z - bz)) + 0.5, 0, 1)
    h = h * (1 - w) + np.minimum(h, by - 2.4) * w
    w = np.clip(np.minimum(Z - 4, 47 - Z) / 3, 0, 1) * (X > -58) * (X < -46)     # la sabbia sale fino ai pali della banchina a ovest
    h = np.maximum(h, h * (1 - w) + (11.04 - 0.11 * np.maximum(X + 54.2, 0)) * w)
    w = np.clip((29 - np.abs(Z)) / 3, 0, 1) * (X > 20) * (X < 35)
    h = np.maximum(h, h * (1 - w) + (SEA + 0.66 - 0.075 * np.maximum(30.6 - X, 0)) * w)
    # banco di sabbia, rivo di marea, pozze
    away, level = line_field(X, Z, BAR)
    w = bar = smoothstep(17, 7, away + 2.2 * mid)
    h = np.where(h < level, h * (1 - w) + level * w, h)
    away, level = line_field(X, Z, CHANNEL)
    h = np.minimum(h, level + 0.42 * np.maximum(away - 1.9 - 0.8 * fine, 0))
    beach = (np.minimum(ec, 0) < -1.5) & (wc < -1.5) & (h > SEA) & (h < SEA + 1.5)
    beach &= (np.abs(Z + 1.5) > 5) | (X < 25)                              # asciutto ai piedi delle due scale di banchina
    beach &= (np.abs(Z - 22.5) > 5) | (X > -49) | (X < -60)
    pool = smoothstep(0.07, 0.30, 0.45 * mid + 0.75 * fine)
    # conche dal bordo morbido: uno scalino netto su celle di 1 m si vede a quadretti
    dip = np.where(beach, np.minimum(pool * 0.8, h - SEA + 0.22) * (pool > 0), 0)
    h = h - nd.gaussian_filter(dip, 1.3) * (h > SEA) * (1 - bar)      # il banco resta asciutto
    h = ramps(X, Z, h, STAIRS)
    return h, dict(es=es, ws=ws, ec=de, wc=dw)


def facing(a, b):
    """Rotazione di un pezzo in `a` che guarda (+Z) verso `b`."""
    return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
