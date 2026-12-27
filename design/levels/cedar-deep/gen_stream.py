"""Cedar Deep: il letto del Cedar Run a pozze e salti, dalla tavola 103 (acqua, rive e guadi).

Fra un salto e l'altro l'acqua riposa in una pozza quasi piana; ogni salto ha una soglia di pietre che la fa
spumeggiare. All'uscita della gola, dove il letto scende di 5 m in 15, il salto e' una cascata vera con la sua
pozza. Le sponde hanno pietre e massi. Si scava soltanto: nessuna quota del letto sale sopra quella naturale.

Restano com'erano i tratti gia' costruiti: guado, gola, chiusa, segheria, passerella e i guadi dei sentieri.
"""
import math
import random

import numpy as np

import gen_water

SEED = 103
START, END = -172.0, 440.0
# tratti che hanno gia' il loro letto (z a monte, z a valle)
BUILT = [(-64.0, -48.0), (-34.0, 95.0), (150.0, 173.0), (189.0, 226.0), (383.0, 401.0)]
PATH_KEEP = 1.9             # il piano di un sentiero di fianco non si scava
PATH_CLEAR = 3.4            # un sentiero che guada il torrente trova il letto naturale
BED_HALF = 2.7              # mezza larghezza del letto piano
BANK_SLOPE = 0.62           # oltre 0,7 il terreno diventa roccia nuda e la riva sembra una cava
BANK_REACH = 9.5
CRAG_SLOPE = 0.85           # dove la riva resta piu' ripida di cosi' affiorano massi veri
STEP_RUN = 1.0              # il terreno ha un punto al metro: sotto non scende piu' in fretta
SMALLEST = 0.2
STEEP = 0.2                 # oltre questa pendenza le pozze si accorciano
FALL = dict(top=104.0, foot=114.0, width=2.5, notch=1.5)
LEVEL = gen_water.BROOK_DEPTH
RIPPLE = 0.015              # la pozza pende appena, o l'acqua sembra uno specchio
# modelli di masso di gen_gorge_rock: mezza altezza alla misura 1
TALL = {0: 0.75, 1: 0.80, 2: 0.66, 3: 0.66, 4: 0.94, 5: 0.68}


def _line(stream, step=0.5):
    """Il corso a passi regolari: x, z e direzione verso valle."""
    course = gen_water._curve(gen_water._points(stream))
    out, need = [course[0]], step
    for a, b in zip(course, course[1:]):
        long = math.dist(a, b)
        while need <= long:
            out.append((a[0] + (b[0] - a[0]) * need / long, a[1] + (b[1] - a[1]) * need / long))
            need += step
        need -= long
    pts = np.array(out)
    way = np.gradient(pts, axis=0)
    return pts, way / np.linalg.norm(way, axis=1)[:, None], step


def _near_path(x, z, paths):
    return min(gen_water._segment((x, z), a, b) for _, pts, _ in paths for a, b in zip(pts, pts[1:]))


def _nearest(x, z, paths, h):
    """Distanza dal sentiero piu' vicino e quota del suo piano in quel punto."""
    best = (1e9, 1e9)
    for _, pts, _ in paths:
        for a, b in zip(pts, pts[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = min(max(((x - a[0]) * dx + (z - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9), 0.0), 1.0)
            px, pz = a[0] + t * dx, a[1] + t * dz
            gap = math.dist((x, z), (px, pz))
            if gap < best[0]:
                best = (gap, gen_water._height(h, px, pz))
    return best


def _free(x, z, paths):
    return START < z < END and not any(a < z < b for a, b in BUILT) and _near_path(x, z, paths) > PATH_CLEAR


def plan(h, stream, paths):
    """Quota del letto lungo il corso e salti: [(indice della soglia, quota sopra, quota sotto)]."""
    rng = random.Random(SEED)
    pts, way, step = _line(stream)
    ground = np.array([gen_water._height(h, x, z) for x, z in pts])
    ground = np.minimum.accumulate(np.where(pts[:, 1] < START, 1e9, ground))
    bed, steps = ground.copy(), []
    free = [_free(x, z, paths) for x, z in pts]
    top = int(np.argmin(np.abs(pts[:, 1] - FALL["top"])))
    foot = int(np.argmin(np.abs(pts[:, 1] - FALL["foot"])))
    i, last = 0, len(pts) - 1
    while i < last:
        if not free[i]:
            i += 1
            continue
        slope = (ground[i] - ground[min(i + 20, last)]) / (step * 20)
        run = rng.uniform(4.5, 6.5) if slope > STEEP else rng.uniform(6.5, 11.0)
        j = min(i + int(run / step), last)
        if i < top <= j:
            j = top
        if i == top:
            j = foot
        blocked = next((k for k in range(i, j) if not free[k]), None)
        if blocked is not None:
            j = blocked
        drop = ground[i] - ground[j]
        ramp = int(STEP_RUN / step)
        if drop < SMALLEST or j - i < ramp + 4:
            i = max(j, i + 1)
            continue
        pool = ground[j] + RIPPLE * step * np.arange(j - i, -1, -1)
        bed[i:j + 1] = np.minimum(ground[i:j + 1], pool)
        for k in range(ramp):
            bed[i + k] = min(ground[i + k], ground[i] + (pool[k] - ground[i]) * k / ramp)
        steps.append((i, float(ground[i]), float(pool[ramp])))
        i = j
    return pts, way, np.minimum.accumulate(bed), steps, top


def shape(X, Z, h, stream):
    """Scava pozze e salti nel solco del torrente."""
    pts, _, bed, steps, _ = plan(h, stream, gen_water._paths())
    half = h.shape[0] // 2
    ground = np.array([gen_water._height(h, x, z) for x, z in pts])
    best, level = np.full(h.shape, 1e9), np.zeros(h.shape)
    for k in np.where(ground - bed > 0.01)[0]:
        x, z = pts[k]
        i, j = int(z) + half, int(x) + half
        box = np.s_[max(i - 10, 0):i + 12, max(j - 10, 0):j + 12]
        d = np.hypot(X[box] - x, Z[box] - z)
        near = d < best[box]
        best[box] = np.where(near, d, best[box])
        level[box] = np.where(near, bed[k], level[box])
    cut = level + np.maximum(best - BED_HALF, 0.0) * BANK_SLOPE
    cut = np.minimum(h, cut)
    # il ciglio di un sentiero che corre vicino resta intero: li' la sponda diventa una parete di massi
    aside = np.full(h.shape, 1e9)
    for name, line, _ in gen_water._paths():
        if min(math.dist(p, q) for p in pts[::8] for q in _dots(line)) < 14.0:
            aside = np.minimum(aside, gen_water._along(X, Z, line)[0])
    keep = np.clip(PATH_KEEP + 1.0 - aside, 0.0, 1.0)
    out = np.where(best < BANK_REACH, cut * (1 - keep) + h * keep, h)
    return out.astype(h.dtype), (pts, bed, steps)


def banks(stream):
    """Le rive libere, a tratti: qui crescono felci e muschio (regole brook_* dell'arredo)."""
    pts, _, _ = _line(stream, 2.0)
    out, run = [], []
    for x, z in pts:
        if START < z < END and not any(a < z < b for a, b in BUILT):
            run.append([round(float(x), 1), round(float(z), 1)])
        elif run:
            out.append(run)
            run = []
    return [line for line in [*out, run] if len(line) > 1]


def _dots(line):
    """Punti ogni paio di metri lungo una spezzata."""
    out = []
    for a, b in zip(line, line[1:]):
        n = max(int(math.dist(a, b) / 2), 1)
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out


def _stone(out, rng, model, x, top, z, size):
    """Masso con la cima alla quota `top`."""
    out.append([model, round(x, 2), round(top - TALL[model] * size, 2), round(z, 2), round(rng.uniform(0, 360), 1), round(size, 2)])


def dress(h_before, h, stream):
    """Pietre delle soglie e delle sponde, e la cascata: (massi, cascate)."""
    rng = random.Random(SEED + 1)
    paths = gen_water._paths()
    pts, way, _, steps, top = plan(h_before, stream, paths)
    out, falls = [], []

    def at(k, side, along=0.0):
        (x, z), (dx, dz) = pts[k], way[k]
        return x - dz * side + dx * along, z + dx * side + dz * along

    for k, high, low in steps:
        water = high + LEVEL
        if k == top:
            falls.append(_fall(out, rng, at, k, high, low, way[k], h, paths))
            continue
        _sill(out, rng, at, k, water, h)
        if low < high - 0.45:                                       # pietre nella schiuma, sotto i salti piu' alti
            for _ in range(2):
                x, z = at(min(k + 4, len(pts) - 1), rng.uniform(-1.8, 1.8), rng.uniform(-0.4, 0.8))
                _stone(out, rng, rng.choice((2, 3, 5)), x, low + LEVEL + rng.uniform(0.0, 0.18), z, rng.uniform(0.25, 0.42))
    for side in (-1, 1):                                            # sponde: gruppi fitti e tratti di terra nuda
        s, phase = 0.0, rng.uniform(0, 6.28)
        while s < len(pts) - 1:
            k = int(s)
            s += rng.uniform(1.5, 3.2)
            x, z = pts[k]
            if not START < z < END or any(a < z < b for a, b in BUILT if a != -34.0 and a != -64.0) or -34.0 < z < 95.0:
                continue
            thick = 0.62 + 0.38 * math.sin(k * 0.043 + phase) * math.cos(k * 0.017)
            if rng.random() > thick:
                continue
            size = rng.uniform(0.22, 0.5) if rng.random() < 0.82 else rng.uniform(0.6, 1.05)
            x, z = at(k, side * (2.15 + size * 0.7 + rng.uniform(-0.1, 0.5)))
            if _near_path(x, z, paths) < 1.9 + size:
                continue
            _stone(out, rng, rng.randrange(6), x, gen_water._height(h, x, z) + size * rng.uniform(0.35, 0.8), z, size)
    _crags(out, rng, h, pts, paths)
    _rill_stones(out, h, stream, paths)
    return _settle(out, h), falls


def _rill_stones(out, h, stream, paths):
    """Sassi sui due bordi dei rigagnoli: rompono il filo dell'acqua, che altrimenti e' un nastro."""
    rng = random.Random(SEED + 2)
    for rill in gen_water.rills(h, stream):
        for a, b in zip(rill["pts"], rill["pts"][1:]):
            long = math.dist(a, b)
            nx, nz = -(b[1] - a[1]) / long, (b[0] - a[0]) / long
            for side in (-1, 1):
                run = rng.uniform(0.0, 0.4)
                while run < long:
                    size = rng.choice((0.14, 0.18, 0.24, 0.34)) * rng.uniform(0.9, 1.15)
                    off = side * (rill["width_m"] * rng.uniform(0.5, 0.9) + size * 0.6)
                    x, z = a[0] + (b[0] - a[0]) * run / long + nx * off, a[1] + (b[1] - a[1]) * run / long + nz * off
                    if _near_path(x, z, paths) > 1.9 + size:
                        _stone(out, rng, rng.choice((1, 2, 3, 5)), x, gen_water._height(h, x, z) + size * rng.uniform(0.7, 1.1), z, size)
                    run += size * rng.uniform(1.5, 3.5)


def _settle(stones, h):
    """Toglie le pietre finite sottoterra e appoggia quelle sospese; la cascata e' una catasta e resta com'e'."""
    half, out = h.shape[0] // 2, []
    for stone in stones:
        model, x, y, z, _, size = stone
        if FALL["top"] - 3.0 < z < FALL["foot"] - 2.0:
            out.append(stone)
            continue
        ground = float(h[int(round(z)) + half, int(round(x)) + half])
        y = min(y, ground + TALL[model] * size)
        if y + TALL[model] * size > ground + 0.03:
            out.append([model, x, round(y, 2), *stone[3:]])
    return out


def _sill(out, rng, at, k, water, h):
    """La soglia di un salto: una bocca aperta dove passa la lama e, ai lati, pietre di misura molto diversa."""
    mouth, wide = rng.uniform(-1.0, 1.0), rng.uniform(0.55, 1.05)
    bow, skew = rng.uniform(-0.1, 0.5), rng.uniform(-0.22, 0.22)
    side = -2.7
    while side < 2.8:
        open_here = abs(side - mouth) < wide
        size = rng.uniform(0.32, 0.5) if open_here else rng.choice((0.34, 0.46, 0.6, 0.85)) * rng.uniform(0.9, 1.15)
        x, z = at(k, side, skew * side - bow * (side / 2.7) ** 2 + rng.uniform(-0.2, 0.2))
        model = rng.choice((1, 2, 3, 5)) if open_here else rng.randrange(6)
        crown = water - rng.uniform(0.1, 0.2) if open_here else water + size * rng.uniform(0.12, 0.6)
        reach = (crown - gen_water._height(h, x, z)) / (2 * TALL[model]) + 0.06            # fino al fondo, mai sospeso
        _stone(out, rng, model, x, crown, z, max(size, min(reach, 0.95)))
        side += size * rng.uniform(1.25, 1.75)


def _crags(out, rng, h, pts, paths):
    """Roccia che affiora dove la riva e' troppo ripida per tenere la terra."""
    half = h.shape[0] // 2
    slope = np.hypot(*np.gradient(h))
    taken = []
    for x0, z0 in pts[::3]:
        if not START < z0 < END or any(a < z0 < b for a, b in BUILT):
            continue
        for _ in range(6):
            x, z = x0 + rng.uniform(-9, 9), z0 + rng.uniform(-3, 3)
            away = float(np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - z)))
            size = rng.uniform(0.7, 1.35)
            if not 2.7 < away < 9.0 or slope[int(round(z)) + half, int(round(x)) + half] < CRAG_SLOPE:
                continue
            model = rng.choice((0, 1, 4))
            top = gen_water._height(h, x, z) + size * rng.uniform(0.25, 0.5)
            if _near_path(x, z, paths) < 1.9 + size:
                continue
            if any(math.dist((x, z), q) < 1.5 for q in taken):
                continue
            taken.append((x, z))
            _stone(out, rng, model, x, top, z, size)
    seated = []
    for _ in range(60000):                                          # massi che reggono il ciglio di un sentiero sopra l'acqua
        x0, z0 = pts[rng.randrange(len(pts))]
        x, z = x0 + rng.uniform(-6, 6), z0 + rng.uniform(-1, 1)
        if not START < z < END or any(a < z < b for a, b in BUILT):
            continue
        if slope[int(round(z)) + half, int(round(x)) + half] < 0.62 or np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - z)) < 2.4:
            continue
        size, floor = rng.uniform(0.5, 1.0), gen_water._height(h, x, z)
        gap, lip = _nearest(x, z, paths, h)
        top = min(floor + size * rng.uniform(0.08, 0.3), lip - 0.05)      # ben affondato, o sembra un fungo
        if not 0.7 + 0.6 * size < gap < 4.5 or top < floor + 0.04 or lip < floor + 0.4:
            continue
        if any(math.dist((x, z), (qx, qz)) < 0.55 * (size + other) for qx, qz, other in seated):
            continue
        seated.append((x, z, size))
        _stone(out, rng, rng.choice((0, 1, 4)), x, top, z, size)


def _fall(out, rng, at, k, high, low, way, h, paths):
    """La cascata: l'acqua passa fra due spalle di massi e cade nella pozza."""
    half = FALL["notch"]
    drop = high - low
    for side in (-1, 1):
        for layer in range(3):                                      # spalle: dal piede della pozza fin sopra il labbro
            level = low + drop * (layer + 1) / 3 + 0.35
            for along, out_by in ((0.1, 0.55), (1.3 - layer * 0.35, 1.5)):
                size = rng.uniform(0.95, 1.25)
                x, z = at(k, side * (half + out_by + size * 0.35), along)
                if _near_path(x, z, paths) > 1.6 + size:
                    _stone(out, rng, (0, 4, 1, 2)[(layer + int(along)) % 4], x, level + rng.uniform(-0.1, 0.25), z, size)
        for along in (3.2, 4.6, 6.0):                               # orlo della pozza
            size = rng.uniform(0.45, 0.8)
            x, z = at(k, side * (2.6 + size * 0.5), along)
            if _near_path(x, z, paths) > 1.6 + size:
                _stone(out, rng, rng.randrange(6), x, max(gen_water._height(h, x, z), low) + size * 0.55, z, size)
    for side in (-1.0, 0.0, 1.0):                                   # parete bagnata dietro la lama
        for layer in range(3):
            x, z = at(k, side + rng.uniform(-0.15, 0.15), 0.05)
            _stone(out, rng, (3, 5, 2)[layer], x, low + drop * (layer + 1) / 3 + 0.1, z, 0.85)
    for side, along in ((-0.9, 2.1), (1.1, 2.4), (0.2, 3.3)):       # massi su cui l'acqua si rompe
        x, z = at(k, side, along)
        _stone(out, rng, rng.choice((2, 3, 5)), x, low + LEVEL + rng.uniform(0.05, 0.25), z, rng.uniform(0.35, 0.55))
    x, z = at(k, 0.0, 0.35)
    return [round(x, 2), round(high + LEVEL, 2), round(z, 2), round(math.degrees(math.atan2(way[0], way[1])), 1), FALL["width"], round(drop, 2)]
