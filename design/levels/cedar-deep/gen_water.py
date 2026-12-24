"""Cedar Deep: i pezzi d'acqua della tavola concept 103 posati lungo il Cedar Run.

Ogni pezzo ha una stazione (z sul corso, che cresce verso valle); x, z, y e yaw si ricavano dalla stessa curva
di `brook.gd` e dal terreno. Un pezzo che invade un sentiero, il cantiere o la segheria viene scartato e detto.

yaw: il fronte del modulo (-Y in Blender, +Z in Godot) guarda a valle per i pezzi in alveo, l'acqua per quelli in riva.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# Ingombri in Blender (x0, x1, y0, y1), m.
BOXES = {
    "stream_steps": (-4.0, 4.0, -5.8, 4.8),
    "log_weir": (-4.4, 4.4, -1.4, 2.7),
    "ford_stones": (-2.0, 2.0, -3.8, 3.8),
    "arch_footbridge": (-4.0, 4.0, -1.7, 1.6),
    "root_pool": (-3.6, 3.7, -3.5, 4.8),
    "fall_cleft": (-4.4, 4.4, -2.2, 3.4),
    "bank_edge": (-2.2, 2.2, -1.2, 1.3),
}
# in alveo: (pezzo, z, giro in piu' rispetto alla corrente)
CHANNEL = [
    ("stream_steps", -105.0, 0.0),      # il letto scende di circa 1,4 m in 9 m, sotto il ritorno del patto
    ("ford_stones", -56.0, 90.0),       # asse Y di traverso alla corrente
    ("log_weir", 356.0, 0.0),           # tratto piano a valle della segheria
    ("arch_footbridge", 392.0, 0.0),    # asse X di traverso: porta all'inizio della pista del mapinguari
]
# in riva: (pezzo, z, lato, distanza dal filo dell'acqua); lato +1 = a destra guardando a monte (est dove scorre a sud)
# cascata e polla (fall_cleft, root_pool) restano fuori: senza un piano d'acqua loro non si leggono.
SHORE = []
# sponde modulari: (z del primo, lato, quanti), una ogni 4 m di corrente
# sponde modulari (bank_edge) fuori: nel gioco sembravano oggetti posati e pesavano sulle viste d'acqua
BANKS = []
BANK_OFFSET = 2.5                       # asse del modulo dal filo: il terreno sale di 0,8 m fra 2,2 e 3,2 m
BANK_LIFT = 0.25                        # ciglio della scarpata a filo della sponda
BRIDGE_LIFT = 0.45                      # le teste della passerella poggiano sopra la sponda, non dentro
BROOK_DEPTH = 0.22                      # come brook.gd
FULL = ((-28.0, 390.0, 70.0), (44.0, 215.0, 55.0))  # cantiere e segheria, come gen_props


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


def place(h, stream):
    """Oggetti d'acqua nel formato di gen_props. `stream` e' il corso intero: layout["river"] (o i suoi punti);
    layout["stream"] si ferma alla gola e non basta per le stazioni a valle e a monte."""
    points = stream["pts"] if isinstance(stream, dict) else stream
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
        if kind == "stream_steps":      # i quattro piani d'acqua (0,1 0,5 0,9 1,3) seguono il pelo del torrente
            gaps = []
            for i in range(24):
                by = -4.6 + 9.2 * i / 23
                level = _height(h, *_world(x, z, yaw, 0.0, by)) + BROOK_DEPTH
                gaps.append(level - (0.1 + 0.4 * min(3, int((by + 4.8) / 2.4))))
            gaps.sort()
            y = (gaps[11] + gaps[12]) / 2
        if kind == "arch_footbridge":
            y += BRIDGE_LIFT
        put(kind, x, z, y, yaw)

    for kind, station, side, offset in SHORE:
        (x, z), (dx, dz) = _station(course, station)
        px, pz = x + dz * side * offset, z - dx * side * offset
        yaw = math.degrees(math.atan2(x - px, z - pz))
        front = (BOXES[kind][0] * 0.6, BOXES[kind][1] * 0.6, BOXES[kind][2], 0.6)     # la vasca: li' non deve galleggiare
        put(kind, px, pz, min(_height(h, *p) for p in _grid(px, pz, yaw, front, 5)), yaw)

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
