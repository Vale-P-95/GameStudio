"""Il crepaccio di marea di Floe, fra villaggio e piano alto (concept `floe-estensione-1-mappa.jpg`).

gen_layout.py lo scava per ultimo, a oggetti gia' posati: cosi' il resto della terra non si sposta. Toglie i pezzi sparsi
rimasti nel vuoto e posa lastre e cristalli lungo i due orli. Chi ci cade finisce nell'acqua gelata e torna sul ghiaccio
(`COLD_DEPTH` in floe_world.gd).
"""
import math

import numpy as np

import gen_coast as coast
from gen_coast import HALF, N, SEA, line_field, smoothstep

# crepaccio di marea fra villaggio e piano alto (concept `floe-estensione-1-mappa.jpg`): dove la banchisa che galleggia si
# stacca dalla terra. Tratti (x, z, mezza larghezza): in mezzo si passa, al campo del relitto e alla rampa sud
LINES = [[(37, 51, 0.2), (36.2, 60, 1.7), (39.4, 70, 2.4), (37.6, 80, 2.1), (40.6, 89, 1.6), (41, 97, 0.2)],
            [(47.5, 118, 0.2), (49, 124, 2.0), (49.5, 130, 1.8), (50, 136, 0.2)],
            [(57, 153, 0.2), (58.4, 160, 2.8), (51.5, 173, 2.6), (49.5, 187, 3.2), (55.5, 199, 2.6), (62, 211, 3.4), (69.5, 223, 2.8), (73, 236, 3.4), (79, 256, 3.0)]]
DEEP, BRIDGE = 5.0, 5.0        # fondo sotto il mare; mezza larghezza del ponte di neve
ZONE = "crevasse"
MOVABLE = ("floe", "broken", "ridge", "flora", "wood")   # zone di pezzi sparsi: gli altri li ha posati qualcuno
STEP = 3.2                                               # passo lungo l'orlo


def width_field(X, Z):
    """Distanza dall'asse del crepaccio meno la sua mezza larghezza: negativa dentro. La rampa sud lo interrompe."""
    out = np.full(np.shape(X), 1e9, np.float32)
    for line in LINES:
        away, half = line_field(X, Z, line)
        half = half + 0.45 * np.sin(Z * 0.9 + 0.6 * X) * smoothstep(0.6, 1.8, half)      # il ghiaccio si rompe a denti
        out = np.minimum(out, away - half)
    ramp = line_field(X, Z, coast.SOUTH_RAMP)[0]
    return np.maximum(out, BRIDGE - ramp)


def carve(X, Z, h):
    """Scava il crepaccio: pareti a picco fino all'acqua scura, orlo un poco rialzato dalla spinta del ghiaccio."""
    out = width_field(X, Z)
    h = h + 0.35 * np.exp(-((out - 1.8) / 1.1) ** 2) * (out > 0)
    return np.where(out < 0, np.minimum(h, SEA - DEEP * smoothstep(0.0, -1.2, out) - 0.6), h)


def width(x, z):
    return float(width_field(np.array([[x]], float), np.array([[z]], float))[0, 0])


def height(h, x, z):
    return float(h[min(max(round(z + HALF), 0), N - 1), min(max(round(x + HALF), 0), N - 1)])


def banks(h):
    """Lastre e cristalli spinti in su dalla pressione, qua e la' lungo i due orli: la parete di ghiaccio e' il terreno."""
    rng = np.random.default_rng(coast.SEED + 7)
    out = []
    put = lambda k, p, y, yaw, **more: out.append(dict(k=k, x=round(p[0], 2), z=round(p[1], 2), yaw=round(yaw % 360, 1), zone=ZONE, y=round(y, 2), **more))
    for line in LINES:
        run = np.concatenate([[0], np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(line, line[1:])])])
        at = np.arange(STEP / 2, run[-1], STEP)
        x, z, half = (np.interp(at, run, [p[k] for p in line]) for k in range(3))
        dx, dz = np.gradient(x), np.gradient(z)
        long = np.hypot(dx, dz)
        for side in (1, -1):
            for i in range(len(at)):
                way = (side * dx[i] / long[i], side * dz[i] / long[i])        # il vuoto sta alla destra di chi cammina
                nx, nz = way[1], -way[0]
                lip = lambda out_: (x[i] + nx * (half[i] + out_), z[i] + nz * (half[i] + out_))
                if half[i] < 0.9 or width(*lip(0.3)) > 0.9 or max(map(abs, lip(3.0))) > HALF - 1:
                    continue
                top = min(height(h, *lip(1.5)), height(h, *lip(2.8)))
                if rng.random() < 0.45:
                    s = float(rng.choice([0.5, 0.75, 1.0]))
                    put("floe_ice_plate_" + rng.choice(["a", "b"]), lip(rng.uniform(0.6, 1.6)), top - 0.15 * s, rng.uniform(0, 360), s=s, pitch=round(rng.uniform(12, 34), 1))
                if rng.random() < 0.3:
                    s = float(rng.choice([0.35, 0.5, 0.75]))
                    put("floe_ice_crystals_" + rng.choice(["a", "b"]), lip(rng.uniform(0.4, 1.2)), top - 0.15, rng.uniform(0, 360), s=s)
    return out


def dress(data, h):
    """Aggiunge il crepaccio al layout; dice quali oggetti posati a mano gli stanno troppo vicini."""
    kept = []
    for item in data["objects"]:
        near = width(item["x"], item["z"])
        if near < 0.6 + 1.2 * item.get("s", 1.0):
            if item.get("zone") in MOVABLE:
                continue
            print("vicino al crepaccio, da spostare:", item)
        kept.append(item)
    print("crepaccio: tolti", len(data["objects"]) - len(kept), "pezzi sparsi")
    data["objects"] = kept + banks(h)
    data["lines"]["crevasse"] = [[list(p[:2]) for p in line] for line in LINES]


def outlines(lip=1.8):
    """Contorno dei tratti con il loro orlo, per `bare` in floe_dressing.json: sul ghiaccio vivo non cresce niente."""
    out = []
    for line in LINES:
        way = np.gradient(np.array([p[:2] for p in line], float), axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        sides = [[[round(float(p[0] - s * w[1] * (p[2] + lip)), 1), round(float(p[1] + s * w[0] * (p[2] + lip)), 1)] for p, w in zip(line, way)] for s in (1, -1)]
        out.append(sides[0] + sides[1][::-1])
    return out


if __name__ == "__main__":
    print(outlines())
