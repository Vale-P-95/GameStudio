"""Rilievo del sottobosco di Cedar Deep: dossi, buche e sentieri incassati (concept cedar-deep.jpg).

Sotto i cedri il terreno di un bosco vecchio non e mai liscio: i ceppi marciti lasciano cumuli
rotondi, gli alberi caduti una buca con il suo dosso accanto, i passi scavano il sentiero tra due
sponde. `shape` aggiunge questo rilievo alla quota finale e lascia com'erano i posti dove si cammina,
si combatte o poggiano oggetti di misura (sentieri, luoghi, gola, villaggio, arene).
"""
import numpy as np

SEED = 20261223
# Ogni famiglia: (passo della griglia, raggio min, max, altezza min, max, quota di celle piene) in m.
FAMILIES = [
    (24.0, 6.5, 12.0, 0.9, 2.4, 0.66),      # cumuli dei cedri caduti da secoli
    (8.0, 2.6, 5.8, 0.4, 1.35, 0.85),       # ceppi marciti, zolle rovesciate
]
PIT_SHARE = 0.36             # quota di buche invece dei dossi
PIT_DEPTH = 0.62             # profondita di una buca rispetto al dosso della stessa misura
SWELL = 0.75                 # onde lunghe tra i dossi (m)
BANK_RISE = 0.85             # sponda del sentiero (m)
BANK = (3.2, 5.4, 11.0)      # distanza dall'asse dove la sponda parte, culmina e finisce (m)
PATH_CLEAR = (2.6, 6.0)      # dall'asse del sentiero: fermo, poi rilievo pieno (m)
RAGGED = 1.9                 # quanto il ciglio del sentiero entra ed esce (m), mai sul battuto
STEEP = (0.75, 1.15)         # sui pendii gia ripidi il rilievo si spegne

# Anello del leshy: il giro dei boscaioli e i punti che devono restare leggibili.
WOODCUTTERS = [(-196, 246), (-191.5, 246.4), (-186, 247.6), (-177, 260.5), (-166.5, 270.5), (-163, 284)]
STILL = [(-190, 250, 5.0), (-295, 250, 5.0), (-131, 330, 3.0), (-243, 316, 3.0), (-83, 262, 2.5),
         (-243, 184, 2.5), (-131, 170, 2.5)]


WALK_ROOM = 2.2              # nessun albero e nessuna radice a meno di tanto dal loro passo (m)


def walked():
    """Dischi liberi [x, z, raggio] lungo il passo dei boscaioli."""
    out = []
    for (x0, z0), (x1, z1) in zip(WOODCUTTERS[:-1], WOODCUTTERS[1:]):
        n = int(np.hypot(x1 - x0, z1 - z0) // 3) + 1
        out += [[round(x0 + (x1 - x0) * i / n, 1), round(z0 + (z1 - z0) * i / n, 1), WALK_ROOM] for i in range(n)]
    return out + [[*WOODCUTTERS[-1], WALK_ROOM]]


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mounds(n, crowd):
    """Dossi e buche sparsi su n x n metri: ognuno e una calotta un po' ovale. `crowd` (0-1) dice
    dove sono fitti: il bosco alterna tratti mossi e tratti calmi."""
    rng = np.random.default_rng(SEED)
    out = np.zeros((n, n), dtype=np.float32)
    for step, r_low, r_high, low, high, share in FAMILIES:
        for row in range(int(n / step)):
            for col in range(int(n / step)):
                x, z = (np.array([col, row]) + rng.random(2)) * step
                size, chance = rng.random() ** 1.4, rng.random()
                radius = r_low + size * (r_high - r_low)
                rise = low + size * rng.uniform(0.55, 1.0) * (high - low)
                long, turn = rng.uniform(1.0, 1.7), rng.uniform(0, np.pi)
                if rng.random() < PIT_SHARE:
                    rise *= -PIT_DEPTH
                if chance > share * (0.35 + 1.1 * crowd[min(int(z), n - 1), min(int(x), n - 1)]):
                    continue
                reach = int(radius * long) + 1
                c0, c1 = max(0, int(x) - reach), min(n, int(x) + reach + 2)
                r0, r1 = max(0, int(z) - reach), min(n, int(z) + reach + 2)
                dx, dz = np.meshgrid(np.arange(c0, c1) - x, np.arange(r0, r1) - z)
                u = (dx * np.cos(turn) + dz * np.sin(turn)) / (radius * long)
                v = (dz * np.cos(turn) - dx * np.sin(turn)) / radius
                cap = np.clip(1 - u * u - v * v, 0, 1)
                here = out[r0:r1, c0:c1]
                # Un dosso sopra un altro lo allarga, non raddoppia l'altezza.
                out[r0:r1, c0:c1] = here + rise * cap * cap * (1.6 - 0.6 * cap) * (1 - 0.5 * np.minimum(np.abs(here), 1.0))
    return out


def shape(X, Z, h, swell, broad, to_path, keep):
    """Aggiunge il rilievo a `h`. `swell` (onde di 20 m) e `broad` (di 60 m) sono rumori morbidi in -1..1, `to_path` la distanza dal
    sentiero piu vicino (m), `keep` la quota di rilievo ammessa (0-1) in ogni punto."""
    gz, gx = np.gradient(h)
    free = keep * (1 - _smooth(*STEEP, np.hypot(gx, gz)))
    for x, z, r in STILL:
        free = free * _smooth(r, r + 5.0, np.hypot(X - x, Z - z))
    walk = np.full(h.shape, 1e9, dtype=np.float32)
    for (x0, z0), (x1, z1) in zip(WOODCUTTERS[:-1], WOODCUTTERS[1:]):
        dx, dz = x1 - x0, z1 - z0
        t = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz), 0, 1)
        walk = np.minimum(walk, np.hypot(X - x0 - t * dx, Z - z0 - t * dz))
    free = free * _smooth(1.6, 4.5, walk)
    crowd = np.clip(0.5 + 1.5 * broad, 0, 1)
    edge = to_path - RAGGED * np.clip(1.6 * swell, 0, 1) * _smooth(PATH_CLEAR[0], PATH_CLEAR[0] + 1.5, to_path)
    floor = (mounds(h.shape[0], crowd) + SWELL * swell) * _smooth(*PATH_CLEAR, edge)
    # La sponda non e un argine: va e viene con le onde lunghe.
    bank = _smooth(BANK[0], BANK[1], edge) * (1 - _smooth(BANK[1], BANK[2], edge))
    floor += BANK_RISE * bank * np.clip(0.45 + 1.8 * swell + 0.9 * broad, 0.0, 1.6)
    return (h + free * floor).astype(np.float32)
