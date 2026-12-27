"""Cedar Deep: i pezzi d'acqua della tavola concept 103 posati lungo il Cedar Run.

Ogni pezzo ha una stazione (z sul corso, che cresce verso valle); x, z, y e yaw si ricavano dalla stessa curva
di `brook.gd` e dal terreno. Un pezzo che invade un sentiero, il cantiere o la segheria viene scartato e detto.

yaw: il fronte del modulo (-Y in Blender, +Z in Godot) guarda a valle per i pezzi in alveo, l'acqua per quelli in riva.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Ingombri in Blender (x0, x1, y0, y1), m.
BOXES = {
    "log_weir": (-4.4, 4.4, -1.4, 2.7),
    "ford_stones": (-2.0, 2.0, -3.8, 3.8),
    "arch_footbridge": (-4.0, 4.0, -1.7, 1.6),
    "root_pool": (-3.6, 3.7, -3.5, 4.8),
    "fall_cleft": (-4.4, 4.4, -2.2, 3.4),
    "bank_edge": (-2.2, 2.2, -1.2, 1.3),
}
# in alveo: (pezzo, z, giro in piu' rispetto alla corrente)
CHANNEL = [
    # i gradoni (stream_steps) restano fuori: gen_stream.py fa salti di pietra veri, e i cedri sul torrente restano in piedi
    ("ford_stones", -56.0, 90.0),       # asse Y di traverso alla corrente
    ("arch_footbridge", 392.0, 0.0),    # asse X di traverso: porta all'inizio della pista del mapinguari
]
# fra le radici di un cedro gigante gia' in piedi: (pezzo, fusto, verso della polla, distanza dal fusto)
# la cascata (fall_cleft) resta fuori: nella gola i due cedri e la lama sembrano un oggetto posato davanti alla parete
ROOTS = [
    ("root_pool", (102.84, 356.58), 0.0, 5.3),      # ripiano quasi piano (0,4 m di dislivello), lo scarico guarda il torrente
]
BASIN = 2.6                             # raggio spianato sotto la vasca
# sponde modulari: (z del primo, lato, quanti), una ogni 4 m di corrente
# sponde modulari (bank_edge) fuori: nel gioco sembravano oggetti posati e pesavano sulle viste d'acqua
BANKS = []
BANK_OFFSET = 2.5                       # asse del modulo dal filo: il terreno sale di 0,8 m fra 2,2 e 3,2 m
BANK_LIFT = 0.25                        # ciglio della scarpata a filo della sponda
BRIDGE_LIFT = 0.45                      # le teste della passerella poggiano sopra la sponda, non dentro
BROOK_DEPTH = 0.22                      # come brook.gd
# La chiusa sta a monte della segheria: tiene il bacino alla quota del canale di legno che versa sulla ruota.
# chiusa -> paratoia -> vasca d'angolo -> cinque moduli di canale -> vasca -> forest_log_flume -> ruota -> torrente.
WEIR_Z = 164.0
POND = 32.98                            # pelo del bacino: 0,8 m sopra la base della chiusa
POND_HEAD = 2.0                         # il fondo resta alto fino a questa distanza a monte della chiusa
INTAKE = (2.0, 1.5)                     # bocca della paratoia nel bacino, nel piano della chiusa (x a est, y a monte)
GATE_LENGTH = 2.4
GATE_BED = 32.76                        # fondo del canale alla presa: 0,2 m d'acqua
FLUME_END = (73.0, 198.0)               # testa del canale della segheria (gen_sawmill: 52 + 12,45 + 8)
FLUME_BED = 32.30
LEAT_LENGTH = 7.75                      # cedar_leat.py
LEAT_COUNT = 5
# scoli dei pezzi in riva fino al torrente: (pezzo, bocca nel piano del pezzo, larghezza, fondo sotto la base del pezzo)
RILLS = (("root_pool", (1.85, -2.1), 0.4, 0.3),)
# da dove parte l'acqua dentro il pezzo: (punto, quota del pelo sulla base, tratto piano, fine del salto)
HEADS = {"root_pool": ((1.4, -1.54), 0.30, 0.62, 1.2)}
FULL = ((-28.0, 390.0, 70.0), (44.0, 215.0, 55.0))  # cantiere e segheria, come gen_props


def _points(stream):
    return stream["pts"] if isinstance(stream, dict) else stream


def _curve(points, step=0.4):
    """La curva di brook.gd: Bezier con maniglie (successivo - precedente) / 6."""
    out = []
    last = len(points) - 1
    for i in range(last):
        a, b = points[i], points[i + 1]
        before, after = points[max(i - 1, 0)], points[min(i + 2, last)]
        c1 = [a[k] + (b[k] - before[k]) / 6.0 for k in (0, 1)]
        c2 = [b[k] - (after[k] - a[k]) / 6.0 for k in (0, 1)]
        n = int(math.dist(a, b) / step) + 1
        for j in range(n):
            t = j / n
            u = 1.0 - t
            out.append(tuple(u ** 3 * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * b[k] for k in (0, 1)))
    out.append(tuple(points[-1]))
    return out


def _station(course, z):
    """Punto della corrente alla quota z e direzione verso valle."""
    i = min(range(len(course)), key=lambda j: abs(course[j][1] - z))
    a, b = course[max(i - 4, 0)], course[min(i + 4, len(course) - 1)]
    n = math.dist(a, b)
    return course[i], ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def _height(h, x, z):
    half = h.shape[0] // 2
    i, j = z + half, x + half
    i0, j0 = int(i), int(j)
    a, b = i - i0, j - j0
    return float((h[i0, j0] * (1 - b) + h[i0, j0 + 1] * b) * (1 - a) + (h[i0 + 1, j0] * (1 - b) + h[i0 + 1, j0 + 1] * b) * a)


def _world(x, z, yaw, bx, by):
    """Punto (x, y) di Blender del modulo portato nel mondo (x, z) di Godot."""
    a = math.radians(yaw)
    return x + bx * math.cos(a) - by * math.sin(a), z - bx * math.sin(a) - by * math.cos(a)


def _grid(x, z, yaw, box, n=9):
    x0, x1, y0, y1 = box
    return [_world(x, z, yaw, x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * j / (n - 1)) for i in range(n) for j in range(n)]


def _segment(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1.0)))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


def _paths():
    """Sentieri dell'ultimo layout; i ponti di corda passano alti e non contano."""
    with open(os.path.join(HERE, "cedar_deep_layout.json"), encoding="utf-8") as f:
        paths = json.load(f)["paths"]
    return [(k, v["pts"], 1.9 if v["kind"] in ("road", "return") else 1.3) for k, v in paths.items() if v["kind"] != "rope"]


def _blocked(kind, x, z, yaw, paths):
    if any(math.hypot(x - fx, z - fz) < far for fx, fz, far in FULL):
        return "cantiere o segheria"
    spots = _grid(x, z, yaw, BOXES[kind])
    for name, pts, half in paths:
        if any(_segment(p, a, b) < half + 0.5 for p in spots for a, b in zip(pts, pts[1:])):
            return "sentiero " + name
    return None


def _yaw(dx, dz):
    return math.degrees(math.atan2(dx, dz))


def _shore(h, course):
    """Pezzi fra le radici: tipo -> (x, z, y, yaw), la base sulla quota piu' bassa della vasca."""
    out = {}
    for kind, (x, z), yaw, offset in ROOTS:
        px, pz = _world(x, z, yaw, 0.0, -offset)
        front = (BOXES[kind][0] * 0.6, BOXES[kind][1] * 0.6, BOXES[kind][2], 0.6)     # la vasca: li' non deve galleggiare
        out[kind] = (px, pz, min(_height(h, *p) for p in _grid(px, pz, yaw, front, 5)), yaw)
    return out


def _leat(course):
    """Chiusa, presa, vasche e moduli del canale: righe (tipo, x, z, y, yaw) e la linea del canale [(x, z, fondo)]."""
    (x, z), (dx, dz) = _station(course, WEIR_Z)
    yaw = _yaw(dx, dz)
    mouth = _world(x, z, yaw, *INTAKE)
    corner = _world(x, z, yaw, INTAKE[0] + GATE_LENGTH + 0.55, INTAKE[1])
    rows = [("log_weir", x, z, POND - 0.8, yaw), ("leat_gate", *mouth, GATE_BED, yaw)]
    long = math.dist(corner, FLUME_END)
    ux, uz = (corner[0] - FLUME_END[0]) / long, (corner[1] - FLUME_END[1]) / long     # +X del modulo guarda a monte
    turn = math.degrees(math.atan2(-uz, ux))
    rows += [("leat_box", *corner, GATE_BED - 0.02, turn), ("leat_box", *FLUME_END, FLUME_BED, 0.0)]
    start, pitch = 0.5, (long - 1.0 - LEAT_LENGTH) / (LEAT_COUNT - 1)
    for i in range(LEAT_COUNT):
        run = start + pitch * i
        y = FLUME_BED + 0.02 + (GATE_BED - FLUME_BED - 0.11) * run / (long - 1.0 - LEAT_LENGTH + start)
        rows.append(("mill_leat", FLUME_END[0] + ux * run, FLUME_END[1] + uz * run, y, turn))
    return rows, [(*mouth, GATE_BED), (*corner, GATE_BED), (*FLUME_END, FLUME_BED)]


def rills(h, stream):
    """Corsi degli scoli, dalla bocca del pezzo al filo del torrente: [{pts, width_m}] per Brook."""
    course = _curve(_points(stream))
    out = []
    for kind, spot, width, _ in RILLS:
        x, z, base, yaw = _shore(h, course)[kind]
        a = _world(x, z, yaw, *spot)
        i = min(range(len(course)), key=lambda j: math.dist(course[j], a))
        (bx, bz), (dx, dz) = _station(course, course[i][1] + 1.5)      # entra un poco a valle, come ogni affluente
        ex, ez = bx + (a[0] - bx) * 0.12, bz + (a[1] - bz) * 0.12
        # esce diritto dalla soglia e gira piano verso il torrente: una curva sola, senza gomiti
        out_x, out_z = _world(x, z, yaw, *(q * 1.75 for q in spot))
        push = math.dist(a, (ex, ez)) * 0.9 / math.dist(a, (out_x, out_z))
        ux, uz = (out_x - a[0]) * push, (out_z - a[1]) * push
        vx, vz = (bx - a[0]) * 0.8, (bz - a[1]) * 0.8
        pts = []
        for i in range(8):
            t = i / 7
            p, q, r, s = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, 3 * t**2 - 2 * t**3, t**3 - t**2
            pts.append([a[0] * p + ux * q + ex * r + vx * s, a[1] * p + uz * q + ez * r + vz * s])
        inside, over, flat, drop = HEADS[kind]
        head = dict(at=[round(q, 2) for q in _world(x, z, yaw, *inside)], y=round((_BASES.get(kind) or (0, 0, base))[2] + over, 2), flat=flat, drop=drop)
        out.append(dict(piece="forest_" + kind, pts=[[round(q, 2) for q in p] for p in pts], width_m=width, head=head, basin=[round(x, 2), round(z, 2), 3.2]))
    return out


def wet(h, stream):
    """Dischi senza piante lungo gli scoli: [x, z, raggio, 1]; il quarto valore lascia in piedi i cedri vicini (ScatterHistory)."""
    out = []
    for rill in rills(h, stream):
        for a, b in zip(rill["pts"], rill["pts"][1:]):
            n = max(int(math.dist(a, b)), 1)
            out += [[round(a[k] + (b[k] - a[k]) * i / n, 2) for k in (0, 1)] + [1.2, 1] for i in range(n)]
    return out


def _along(X, Z, pts):
    """Distanza da una spezzata e frazione 0..1 percorsa nel punto piu' vicino."""
    total = sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:]))
    best, share, run = np.full(X.shape, 1e9), np.zeros(X.shape), 0.0
    for a, b in zip(pts, pts[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        long = math.hypot(dx, dz)
        t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / long ** 2, 0, 1)
        d = np.hypot(X - a[0] - dx * t, Z - a[1] - dz * t)
        share = np.where(d < best, (run + long * t) / total, share)
        best = np.minimum(best, d)
        run += long
    return best, share


_BASES = {}     # quote dei pezzi in riva, prese prima di scavare gli scoli


def shape(X, Z, h, stream):
    """Bacino della chiusa, trincea della presa e solchi degli scoli."""
    course = _curve(_points(stream))
    _BASES.clear()
    _BASES.update(_shore(h, course))
    out = h.astype(np.float64)
    rows, line = _leat(course)
    _, wx, wz, base, yaw = rows[0]
    a = math.radians(yaw)
    east = (X - wx) * math.cos(a) - (Z - wz) * math.sin(a)
    up = -(X - wx) * math.sin(a) - (Z - wz) * math.cos(a)
    # bacino: il fondo tiene la quota fino alla chiusa, le sponde restano sopra il pelo
    held = (up > 0.3) & (up < 9.0) & (np.abs(east) < 3.0)
    out = np.where(held, np.maximum(out, POND - BROOK_DEPTH), out)
    bank = (up > -0.8) & (up < 6.0) & (np.abs(east) >= 3.0) & (np.abs(east) < 6.0)
    out = np.where(bank, np.maximum(out, POND + 0.35 - np.maximum(np.abs(east) - 4.5, 0.0) * 0.3), out)
    # a valle il salto: il letto riparte dalla base della chiusa
    foot = (up <= 0.3) & (up > -3.0) & (np.abs(east) < 2.6)
    out = np.where(foot, np.minimum(out, base), out)
    # la presa: il canale passa in trincea dove il pendio e' piu' alto del suo fondo
    d, _ = _along(X, Z, line[1:])
    k = line[1]
    d = np.minimum(d, np.hypot(X - k[0], Z - k[1]))
    out = np.where((d < 7.0) & (np.abs(east) >= 3.0), np.minimum(out, GATE_BED - 0.45 + np.maximum(d - 1.2, 0.0) * 0.55), out)
    # la vasca: il terreno piu' alto entrerebbe nell'acqua
    for x, z, y, _ in _BASES.values():
        d = np.hypot(X - x, Z - z)
        out = np.where(d < BASIN + 2.0, np.minimum(out, y - 0.02 + np.maximum(d - BASIN, 0.0) * 0.6), out)
    # scoli: un solco che scende sempre fino al pelo del torrente
    for rill, (kind, _, _, under) in zip(rills(h, stream), RILLS):
        pts = rill["pts"]
        d, share = _along(X, Z, pts)
        steps = [_BASES[kind][2] - under]
        for i in range(1, 41):
            at = i / 40 * (len(pts) - 1)
            j = min(int(at), len(pts) - 2)
            p = [pts[j][q] + (pts[j + 1][q] - pts[j][q]) * (at - j) for q in (0, 1)]
            steps.append(min(steps[-1], _height(h, *p) - 0.35))
        bed = np.interp(share, np.linspace(0, 1, 41), steps)
        near = d < 3.0
        out = np.where(near, np.minimum(out, bed + np.maximum(d - 0.7, 0.0) * 0.8), out)
    return out.astype(h.dtype)


def place(h, stream):
    """Oggetti d'acqua nel formato di gen_props. `stream` e' il corso intero: layout["river"] (o i suoi punti);
    layout["stream"] si ferma alla gola e non basta per le stazioni a valle e a monte."""
    points = _points(stream)
    if points[0][1] > min(row[1] for row in CHANNEL) or points[-1][1] < max(row[1] for row in CHANNEL):
        raise ValueError("gen_water: serve il corso intero (layout['river']), non solo il tratto in gola")
    course, paths, out = _curve(points), _paths(), []

    def put(kind, x, z, y, yaw):
        why = _blocked(kind, x, z, yaw, paths)
        if why:
            print("senza posto:", kind, (round(x, 1), round(z, 1)), why)
            return
        out.append(dict(k="forest_" + kind, x=round(x, 2), z=round(z, 2), y=round(y, 2), yaw=round(yaw, 1), zone="water"))

    for kind, station, turn in CHANNEL:
        (x, z), (dx, dz) = _station(course, station)
        yaw = math.degrees(math.atan2(dx, dz)) + turn
        y = _height(h, x, z)
        if kind == "arch_footbridge":
            y += BRIDGE_LIFT
        put(kind, x, z, y, yaw)

    for kind, (x, z, y, yaw) in (_BASES or _shore(h, course)).items():
        put(kind, x, z, y, yaw)

    # la chiusa e il canale hanno il loro posto fisso: il sentiero del basajaun passa sotto, fra due cavalletti
    for kind, x, z, y, yaw in _leat(course)[0]:
        out.append(dict(k="forest_" + kind, x=round(x, 2), z=round(z, 2), y=round(y, 2), yaw=round(yaw, 1), zone="water"))

    for station, side, count in BANKS:
        for i in range(count):
            # la stazione avanza di 4 m lungo la corrente, non di 4 m di z
            start = min(range(len(course)), key=lambda j: abs(course[j][1] - station))
            done, j = 0.0, start
            while done < 4.0 * i and j < len(course) - 1:
                done += math.dist(course[j], course[j + 1])
                j += 1
            (x, z), (dx, dz) = _station(course, course[j][1])
            px, pz = x + dz * side * BANK_OFFSET, z - dx * side * BANK_OFFSET
            put("bank_edge", px, pz, _height(h, x, z) + BANK_LIFT, math.degrees(math.atan2(x - px, z - pz)))
    return out
