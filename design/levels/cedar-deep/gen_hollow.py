"""La conca nascosta sotto il vecchio campo dei boscaioli (tavola 115 del 23/12): bacino d'erba ai piedi di una parete,
cascata che scende dalla Cutters' Spring (C06c), pozza, ruscello che se ne va fra le radici, e il dosso con la grotta
sotto il cedro. Modella il terreno per gen_layout.py e da' a gen_gorge_rock.py la forma del dosso.

L'acqua: nasce alla sorgente C06c, corre in un solco fino al ciglio, cade nella pozza, esce dal lato sud e dopo una
quarantina di metri entra sotto le radici di un cedro.
"""
import math

import numpy as np

BASIN = dict(c=(-40.0, 166.0), rx=12.0, rz=10.4, floor=33.80)
LIP = dict(x=(-50.5, -33.0), z=155.6, y=43.0)               # ciglio della parete: il terreno dietro sale almeno a questa quota
SPRING = (-40.0, 150.0)
SPRING_R, SPRING_FLOOR = 1.7, 0.45
BROOK = [(-40.1, 151.4), (-40.6, 153.2), (-40.5, 155.3)]    # dalla sorgente al ciglio
POOL = dict(c=(-40.4, 160.4), rx=4.9, rz=3.5, deep=0.95, water=33.52)
DRAIN = [(-38.2, 163.6), (-37.2, 166.6), (-38.6, 171.5), (-40.2, 178.0), (-39.4, 185.0), (-36.0, 191.5), (-32.6, 196.8)]
BED = 0.35                                                  # profondita' di un solco (Brook.DEPTH)

# dosso della grotta, in coordinate proprie: x verso est, y verso nord, quota 0 = suolo della conca. Le stesse
# formule stanno in tools/blender/village_kit/late_cedar_hollow.py, che ci posa sopra le radici.
GROTTO = dict(at=(-28.6, 158.6), y=34.0)
MOUND = dict(y=6.6, rx=6.0, ry=7.4, top=8.0)
STEP_UP = 0.55                                              # la stanza sta tre gradini sopra la conca


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mound(x, y):
    """Altezza del dosso: fianchi ripidi, cima tonda; dietro resta alto e si appoggia al pendio."""
    side = np.abs(x) / (MOUND["rx"] + 0.5 * np.sin(y * 0.7) + 0.35 * np.sin(y * 1.9 + 1.0))
    front = np.maximum(MOUND["y"] - y, 0) / (MOUND["ry"] + 0.45 * np.sin(x * 0.9 + 0.6))
    rho = np.sqrt(side**2 + front**2)
    return MOUND["top"] * np.sqrt(np.clip(1 - np.clip(rho, 0, 1) ** 3.0, 0, 1))


def cave_axis(y):
    """La grotta piega verso est: dalla soglia non se ne vede il fondo."""
    return 0.9 * smoothstep(1.5, 8.0, y)


def cave_half(y):
    """Mezza larghezza: bocca stretta, poi la stanza."""
    return 1.70 + 1.35 * smoothstep(1.8, 4.6, y) - 3.05 * smoothstep(7.6, 9.4, y) ** 1.5


def cave_top(y):
    return 3.15 + 0.55 * smoothstep(1.5, 5.0, y) - 1.6 * smoothstep(7.2, 9.4, y)


def cave_floor(y):
    return STEP_UP * smoothstep(0.7, 2.7, y)


def in_cave(x, y, z):
    """Vero dove la grotta e' vuota (x, y, z proprie, z verso l'alto)."""
    half = np.maximum(cave_half(y), 0.01)
    across = np.abs(x - cave_axis(y)) / half
    up = np.maximum(z, 0) / np.maximum(cave_top(y), 0.01)
    return (y > -4.0) & (y < 9.3) & (across**2.3 + up**2.3 < 1)


def _along(X, Z, pts):
    """Distanza dalla spezzata e frazione percorsa."""
    best, share = np.full(X.shape, 1e9), np.zeros(X.shape)
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    run = 0.0
    for a, b in zip(pts, pts[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        size = math.hypot(dx, dz)
        t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / size**2, 0, 1)
        d = np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz)
        near = d < best
        best, share = np.where(near, d, best), np.where(near, (run + t * size) / total, share)
        run += size
    return best, share


def _groove(X, Z, h, pts, first, last, wide):
    """Solco che scende sempre: dal fondo `first` alla prima estremita' fino a `last` (None: segue il terreno)."""
    from gen_water import _height
    line, n = [], 40
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    for i in range(n + 1):
        go = total * i / n
        for a, b in zip(pts, pts[1:]):
            size = math.dist(a, b)
            if go <= size + 1e-6:
                break
            go -= size
        p = [a[k] + (b[k] - a[k]) * min(1.0, go / size) for k in (0, 1)]
        want = first + (last - first) * i / n if last is not None else _height(h, *p) - BED
        line.append(min(first, want) if not line else min(line[-1] - 0.004, want))
    d, share = _along(X, Z, pts)
    bed = np.interp(share, np.linspace(0, 1, n + 1), line)
    cut = bed + np.maximum(d - wide, 0) * 0.75
    return np.where(d < wide + 2.5, np.minimum(h, cut), h)


def shape(X, Z, h):
    """Parete, conca, pozza, solchi e suolo della grotta. Non tocca nulla oltre una ventina di metri dal centro, tranne lo scolo."""
    out = h.astype(np.float64)
    # il ciglio: dove il pendio e' troppo basso per una cascata il terreno sale fin li'
    rise = smoothstep(LIP["x"][0] - 5, LIP["x"][0] + 1, X) * smoothstep(LIP["x"][1] + 7, LIP["x"][1] - 1, X)
    rise = rise * smoothstep(145.0, 151.0, Z) * smoothstep(LIP["z"] + 1.2, LIP["z"], Z)
    lip = LIP["y"] + 0.35 * np.sin(X * 0.8) + 0.25 * np.sin(X * 1.9 + 1.0)
    out = out + rise * np.maximum(lip - out, 0)
    # il bacino: fondo quasi piano, bordo ripido un metro e mezzo; dove il terreno e' gia' piu' basso resta com'e'
    c = BASIN["c"]
    turn = np.arctan2(Z - c[1], X - c[0])
    edge = np.hypot((X - c[0]) / BASIN["rx"], (Z - c[1]) / BASIN["rz"]) / (1 + 0.035 * np.sin(5 * turn + 0.6) + 0.02 * np.sin(9 * turn))
    inside = smoothstep(1.06, 0.93, edge)
    floor = BASIN["floor"] - 0.03 * np.maximum(Z - 162.0, 0) + 0.06 * np.sin(X * 0.7) * np.sin(Z * 0.6)
    out = out + inside * (np.minimum(out, floor) - out)
    # davanti alla grotta e dentro: suolo a gradini, largo un metro piu' della roccia
    gx, gz = GROTTO["at"]
    x, y = X - gx, -(Z - gz)
    room = np.maximum(cave_half(np.clip(y, 0, 9.0)), 1.4) + 0.9
    path = smoothstep(room + 0.9, room, np.abs(x - cave_axis(y))) * smoothstep(10.6, 9.9, y) * smoothstep(-5.5, -3.0, y)
    out = out + path * (GROTTO["y"] + cave_floor(y) - out)
    # la pozza e la conca della sorgente
    p = POOL
    d = np.hypot((X - p["c"][0]) / p["rx"], (Z - p["c"][1]) / p["rz"])
    out = np.minimum(out, np.where(d < 1.25, p["water"] + 0.10 - p["deep"] * np.clip(1.08 - d, 0, 1) ** 0.7, 1e9))
    s = np.hypot(X - SPRING[0], Z - SPRING[1])
    here = float(out[int(SPRING[1]) + out.shape[0] // 2, int(SPRING[0]) + out.shape[0] // 2])
    flat = smoothstep(SPRING_R + 3.0, SPRING_R + 0.6, s)
    out = out * (1 - flat) + here * flat
    out = np.minimum(out, np.where(s < SPRING_R + 0.4, here - SPRING_FLOOR * smoothstep(SPRING_R + 0.4, SPRING_R - 0.5, s), 1e9))
    out = _groove(X, Z, out, BROOK, here - BED, LIP["y"] - 0.55, 0.75)
    out = _groove(X, Z, out, DRAIN, p["water"] - 0.22, None, 0.55)
    return out.astype(h.dtype)


def water(h):
    """Ruscelli, cascate e specchi d'acqua per il layout: (rills, falls, springs)."""
    from gen_water import _height
    lip_x, lip_z = BROOK[-1]
    spring_y = _height(h, SPRING[0] + 2.6, SPRING[1] - 2.0) - 0.12
    lip_y = LIP["y"] - 0.55 + 0.22
    drop = round(lip_y - POOL["water"], 2)
    pool = POOL["c"]
    rills = [dict(piece="hollow_head", pts=[list(q) for q in BROOK], width_m=1.5, head=dict(at=[SPRING[0], SPRING[1] + 0.9], y=round(spring_y, 2), flat=0.5, drop=1.4),
                  basin=[*SPRING, 2.4]),
             dict(piece="hollow_drain", pts=[list(q) for q in DRAIN], width_m=1.0, head=dict(at=[pool[0] + 1.6, pool[1] + 2.5], y=POOL["water"], flat=1.0, drop=2.2),
                  basin=[*pool, 5.4])]
    falls = [[lip_x, round(lip_y, 2), round(lip_z + 0.35, 2), 0.0, 2.3, drop],
             [-44.6, 41.9, 156.5, 6.0, 0.30, round(41.9 - 33.9, 2)], [-37.2, 41.4, 156.4, -5.0, 0.26, round(41.4 - 33.8, 2)]]
    springs = [[*SPRING[:1], round(spring_y, 2), SPRING[1], SPRING_R], [pool[0], POOL["water"], pool[1], 4.6]]
    return rills, falls, springs


def rock_place(paths):
    """Il luogo per rock_sculpt.sculpt: parete della conca, con il dosso aggiunto e la grotta scavata."""
    gx, gz = GROTTO["at"]

    def skin(gx_, gz_, h):
        x, y = gx_ - gx, -(gz_ - gz)
        m = GROTTO["y"] + mound(x, y)
        return np.where((y > MOUND["y"] + 7.0) | (mound(x, y) <= 0), h, np.maximum(h, m))

    def solid(body, xs, ys, zs):
        X, Y, Z = np.meshgrid(xs - gx, ys - GROTTO["y"], -(zs - gz), indexing="ij")
        return body & ~in_cave(X, Z, Y)

    def dressed(gx_, gz_):
        x, y = gx_ - gx, -(gz_ - gz)
        return (mound(x, y) > 0.05) & (y < MOUND["y"] + 4.0)

    def shade(x, y, z):
        deep, off, up = -(z - gz), np.abs(x - gx - cave_axis(-(z - gz))), y - GROTTO["y"]
        return 0.95 * smoothstep(0.2, 4.0, deep) * smoothstep(4.6, 3.6, off) * smoothstep(5.0, 4.2, up) * (deep < 11.0)

    return dict(box=(-60.0, -16.0, 136.0, 184.0), out=(0.30, 1.05), paths=[], ramps=[], skin=skin, solid=solid, dressed=dressed, shade=shade,
                falls=[(BROOK[-1][0], 156.6, 0.75, 1.6)])
