"""Narrows, tema `lee`: il quartiere rosa sul pendio a est/sud-est del porto (tavole narrows-estensione-2 e -6, narrows-dettagli-3).

Quattro strade in piano seguono le curve di livello, ognuna sostenuta da un muro a valle; le case stanno sul lato a monte, col retro del podio
nel pendio. Dalla spiaggia dei negozi la scala grande (`coast_lee_climb`) porta alla prima strada, tre scale (`coast_lee_steps`) salgono di strada
in strada e l'ultima arriva in piano alla terrazza delle vele. Pezzi: tools/blender/village_kit/late_lee.py. Il terreno non si tocca:
le quote delle strade si ricavano dal terreno, cosi' piede e testa di ogni scala combaciano.
"""
import math

import numpy as np

WIDE, STEP_RUN, STEP_RISE = 3.5, 7.5, 4.4                    # larghezza della strada; corsa e salita della scala a scala 1
CLIMB_Z, CLIMB_RUN, CLIMB_RISE = 48.3, 12.4, 8.6             # scala grande, fra il negozio del pesce e l'argano
L1 = 19.6
SHIFT = 0.12                                                 # il lastricato resta di poco sopra il prato sul lato a monte
#        strada: z iniziale e finale, z della scala che sale alla strada dopo
ROADS = [(30.0, 58.4, 36.9), (26.0, 67.6, 55.4), (23.6, 69.4, 31.0), (21.4, 63.4, None)]
#        casa, z lungo la strada
HOMES = [[("altana", 32.2), ("long", 46.0), ("tall_b", 53.6)],
         [("tall", 29.6), ("corner", 36.6), ("altana", 44.2), ("shop", 49.95), ("tall_b", 59.6), ("shop", 64.6)],
         [("tall_b", 26.6), ("long", 40.2), ("tall", 47.5), ("corner", 54.6), ("shop", 62.4)],
         [("long_b", 26.2), ("altana", 36.6), ("tall", 42.4), ("corner", 49.4), ("shop", 56.8)]]
HALF_DEPTH = dict(tall=2.2, tall_b=2.2, long=2.1, long_b=2.1, corner=2.3, shop=2.0, altana=2.2)
GATES = [CLIMB_Z, 36.9, 55.4, 31.0]                 # dove una scala arriva sul ciglio: niente parapetto
WARM = "#FFB058"
CLEAR, LAMPS, SMOKES = [], [], []                            # li riempie objects(): dipendono dalle quote
# due attrezzi del cortile delle reti che stavano sul passo della scala grande
MOVE = [(("coast_wall_hangingbox", 46, 47.6), dict(x=47.0, z=52.6)), (("coast_tool_mallet", 44.4, 48.2), dict(x=45.4, z=51.0)), (("coast_tool_trap", 37, 48.6), dict(x=36.4, z=50.8))]


class Road:
    """Una strada in piano: il ciglio a monte segue la curva di livello `level`, addolcita."""

    def __init__(self, ground, level, z0, z1):
        self.level = level
        zs = np.arange(z0 - 3, z1 + 3.01, 0.5)
        xs = np.array([self.contour(ground, level - SHIFT, z) for z in zs])
        for _ in range(3):
            xs = np.convolve(np.pad(xs, 4, mode="edge"), np.ones(9) / 9, mode="valid")
        self.zs, self.xs, self.z0, self.z1 = zs, xs, z0, z1
        self.run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(zs)))])

    @staticmethod
    def contour(ground, level, z):
        x = 100.0
        while ground(x, z) > level and x > 50.5:
            x -= 0.1
        return x

    def at(self, z, down=0.0, along=0.0):
        """Punto a `down` metri a valle del ciglio a monte e la rotazione che guarda a valle."""
        s = float(np.interp(z, self.zs, self.run)) + along
        z = float(np.interp(s, self.run, self.zs))
        x = float(np.interp(z, self.zs, self.xs))
        dx = float(np.interp(z + 1.5, self.zs, self.xs) - np.interp(z - 1.5, self.zs, self.xs))
        n = math.hypot(dx, 3.0)
        nx, nz = -3.0 / n, dx / n
        return x + nx * down, z + nz * down, math.degrees(math.atan2(nx, nz))


def next_level(ground, road, z):
    """Quota della strada dopo: la scala in proporzione deve finire giusto sul suo ciglio a valle."""
    x0 = float(np.interp(z, road.zs, road.xs))
    for up in np.arange(3.2, 5.6, 0.02):
        if Road.contour(ground, road.level + up - SHIFT, z) - x0 - WIDE >= STEP_RUN / STEP_RISE * up:
            return road.level + float(up)
    raise SystemExit(f"extra_lee: a z = {z} il pendio non regge una scala")


def roads(ground):
    out = [Road(ground, L1, *ROADS[0][:2])]
    for (_, _, z), (z0, z1, _) in zip(ROADS, ROADS[1:]):
        out.append(Road(ground, next_level(ground, out[-1], z), z0, z1))
    return out


def objects(ground):
    out = []
    streets = roads(ground)

    def put(kind, x, z, yaw, y=None, s=1.0, zone="lee", **more):
        item = dict(k=kind, x=round(x, 2), z=round(z, 2), yaw=round(yaw, 1), zone=zone, y=round(float(ground(x, z) if y is None else y), 2), **more)
        if abs(s - 1) > 0.001:
            item["s"] = round(s, 3)
        out.append(item)

    def slope(kind, x, z, s=1.0, sink=0.05):
        """Posa un pezzo coricato sul pendio (aiuole, cespugli): il capo +X guarda a monte."""
        gx, gz = ground(x + 1, z) - ground(x - 1, z), ground(x, z + 1) - ground(x, z - 1)
        put(kind, x, z, math.degrees(math.atan2(-gz, gx)), ground(x, z) - sink, s, pitch=round(math.degrees(math.atan(math.hypot(gx, gz) / 2)), 1))

    # strade
    for i, road in enumerate(streets):
        a, b = (float(np.interp(z, road.zs, road.run)) for z in (road.z0, road.z1))
        mid = float(np.interp(GATES[i], road.zs, road.run))      # il varco sta giusto in cima alla scala, gli altri tratti si contano da li'
        for k in range(math.ceil((a + 1.6 - mid) / 4.25), math.floor((b - 1.6 - mid) / 4.25) + 1):
            z = float(np.interp(mid + 4.25 * k, road.run, road.zs))
            gate = k == 0
            x, z_, yaw = road.at(z, WIDE / 2)
            put("coast_lee_street" + ("_gate" if gate else ("", "_rope", "_rope")[k % 3]), x, z_, yaw, road.level + 0.012 * (k % 2), zone="lee_street")
            CLEAR.append((round(x, 1), round(z_, 1), 4.5))
    # scala grande e scale fra le strade
    x, z, yaw = streets[0].at(CLIMB_Z, WIDE + CLIMB_RUN - 0.12)
    put("coast_lee_climb", x, z, yaw, L1 - CLIMB_RISE, zone="lee_stairs")
    for road, up, (_, _, z) in zip(streets, streets[1:], ROADS):
        x0, z0, _ = road.at(z)
        x1, z1, _ = up.at(z, WIDE)
        s = (up.level - road.level) / STEP_RISE
        yaw = math.degrees(math.atan2(x0 - x1, z0 - z1))
        d = math.hypot(x1 - x0, z1 - z0)
        put("coast_lee_steps", x1 + (x0 - x1) / d * (STEP_RUN * s - 0.05), z1 + (z0 - z1) / d * (STEP_RUN * s - 0.05), yaw, road.level, s, zone="lee_stairs")
    # case: il fronte del podio sul ciglio a monte
    for i, (road, homes) in enumerate(zip(streets, HOMES)):
        for j, (kind, z) in enumerate(homes):
            x, z_, yaw = road.at(z, -(HALF_DEPTH[kind] + 0.20))
            put("coast_lee_" + kind, x, z_, yaw, road.level, zone="lee_home")
            CLEAR.append((round(x, 1), round(z_, 1), 6.0))
            lx, lz, _ = road.at(z, 1.0)
            LAMPS.append((round(lx, 2), round(lz, 2), round(road.level - float(ground(lx, lz)) + 2.6, 2), WARM, 2.4, 8.5))
    # vita di strada: strada, z, metri a valle del ciglio a monte, pezzo, rotazione in piu'
    for i, z, down, kind, turn in LIFE:
        x, z_, yaw = streets[i].at(z, down)
        put(kind, x, z_, yaw + turn, streets[i].level)
        if kind == "marsh_lamp_post":
            LAMPS.append((round(x, 2), round(z_, 2), round(streets[i].level - float(ground(x, z_)) + 2.3, 2), WARM, 2.2, 8.0))
    for x, z, s in PINES:
        put("mountain_cliff_pine", x, z, -140 + (x * 53) % 100, ground(x, z) - 0.1, s, zone="tree")
    for i, z, up, kind, s in GREEN:                          # orti e cespugli fra le case, coricati sul pendio
        x, z_, _ = streets[i].at(z, -up)
        slope(kind, x, z_, s)
    put("coast_yard_crates", 46.6, 55.2, 60)                 # cio' che l'argano ha appena tirato su
    for kind, x, z in (("coast_terrace_lemon", 107.9, -11.0), ("coast_terrace_thrift", 104.9, -11.2)):  # vasi attorno alla panca della vedetta
        put(kind, x, z, -90, 38.6)
    put("coast_fish_stall", 84.0, -25.0, 90, 32.1)           # in piazza: sui vicoli, larghi 3,3 m, chiudeva la scala di una casa
    for x in np.arange(33.6, 41.0, 2.9):                     # lastre dalla strada della costa al piede della scala grande
        put("coast_paving", float(x), CLIMB_Z + 0.3 * math.sin(x), 0.0, ground(float(x), CLIMB_Z))
    CLEAR.extend([(46.0, CLIMB_Z, 5.0), (56.0, 24.0, 4.0), (72.0, 72.0, 5.0)])
    return out


LIFE = [
    # prima strada
    (0, 38.9, 0.30, "marsh_lamp_post", 0), (0, 56.2, 0.35, "marsh_lamp_post", 0), (0, 31.4, 2.7, "bench", 180), (0, 44.6, 0.55, "barrel", 0), (0, 47.7, 0.6, "coast_catch", 90),
    (0, 56.4, 2.6, "crate_empty", 20), (0, 38.9, 0.9, "coast_jar_cluster", 0), (0, 35.0, 0.45, "coast_plant_lemon", 0),
    # seconda strada
    (1, 32.4, 0.35, "marsh_lamp_post", 0), (1, 56.9, 0.30, "marsh_lamp_post", 0), (1, 53.8, 0.35, "coast_plant_lemon", 0), (1, 47.5, 0.5, "sack_pile", 30), (2, 62.0, 1.7, "coast_alley_laundry", 90),
    (1, 62.0, 0.5, "coast_jar_cluster", 0), (1, 40.6, 0.45, "basket", 0), (1, 57.0, 2.7, "bench", 180),
    # terza strada
    (2, 29.3, 0.35, "marsh_lamp_post", 0), (2, 58.9, 0.35, "marsh_lamp_post", 0), (2, 32.7, 0.45, "coast_plant_lemon", 0), (2, 25.4, 2.2, "marsh_net_rack", 90), (3, 57.2, 2.6, "basket", 0),
    (2, 38.8, 0.6, "coast_catch", 90), (2, 44.9, 2.7, "bench", 180), (2, 60.9, 0.5, "barrel", 0), (2, 50.1, 0.4, "crate_empty", 15),
    # quarta strada, dalla terrazza delle vele
    (3, 22.6, 0.30, "marsh_lamp_post", 0), (3, 39.5, 0.35, "marsh_lamp_post", 0), (3, 53.8, 0.35, "marsh_lamp_post", 0), (3, 27.4, 0.6, "coast_sea_chest", 0), (3, 28.0, 0.5, "barrel", 0),
    # vicoli vissuti come nella tavola dettagli-3: reti e casse contro i muri, vasi alle porte, bucato teso dal muro al parapetto
    (0, 49.3, 0.6, "coast_yard_nets", 0), (0, 42.4, 0.5, "coast_alley_laundry", 90), (0, 34.0, 0.45, "coast_plant_rosemary", 0), (0, 53.4, 0.45, "coast_jar_cluster", 40),
    (1, 41.6, 0.6, "coast_yard_nets", 0), (1, 34.4, 0.65, "coast_yard_crates", 0), (1, 44.4, 0.5, "coast_alley_laundry", 90), (1, 38.4, 0.45, "coast_jar_cluster", 0), (1, 46.0, 0.45, "coast_plant_rosemary", 0),
    (1, 35.2, 3.05, "coast_plant_thrift", 0), (1, 43.0, 3.05, "coast_plant_thrift", 0), (1, 59.4, 0.6, "coast_yard_nets", 0), (1, 64.4, 0.5, "coast_alley_laundry", 90),
    (2, 67.4, 0.6, "coast_yard_nets", 0), (2, 53.6, 0.65, "coast_yard_crates", 0), (2, 42.6, 0.5, "coast_alley_laundry", 90), (2, 36.4, 0.45, "coast_jar_cluster", 0), (2, 41.4, 0.45, "coast_plant_rosemary", 0),
    (2, 56.4, 0.45, "coast_plant_lemon", 0), (2, 52.0, 3.05, "coast_plant_thrift", 0), (2, 40.0, 3.05, "coast_plant_thrift", 0),
    (3, 47.6, 0.6, "coast_yard_nets", 0), (3, 42.0, 0.5, "coast_alley_laundry", 90), (3, 35.6, 0.65, "coast_yard_crates", 0), (3, 51.2, 0.45, "coast_plant_rosemary", 0),
    (3, 60.0, 1.8, "coast_drying_rack", 0), (3, 45.0, 0.45, "coast_plant_lemon", 0), (3, 24.8, 2.75, "bench", 180),
]
GREEN = [
    (0, 40.4, 2.4, "coast_plant_vegbed", 1.0), (0, 40.2, 5.0, "coast_plant_bougainvillea", 0.9), (0, 56.4, 2.2, "coast_plant_rosemary", 1.2), (0, 49.6, 6.4, "coast_plant_thrift", 1.3),
    (0, 34.0, 6.2, "coast_plant_rosemary", 1.2), (0, 44.0, 6.6, "coast_plant_rosemary", 1.1), (0, 58.0, 6.0, "coast_plant_thrift", 1.3), (0, 53.0, 6.5, "coast_lavender", 1.3),
    (1, 56.8, 6.0, "coast_plant_rosemary", 1.2), (1, 47.4, 3.0, "coast_plant_rosemary", 1.2), (1, 33.0, 5.8, "coast_plant_thrift", 1.3), (1, 41.0, 6.2, "coast_plant_rosemary", 1.2), (1, 60.0, 6.0, "coast_lavender", 1.3),
    (1, 45.0, 6.2, "coast_lavender", 1.2), (1, 57.6, 3.0, "coast_plant_thrift", 1.2),
    (2, 34.8, 2.4, "coast_plant_vegbed", 1.0), (2, 34.4, 5.0, "coast_plant_bougainvillea", 0.9), (2, 50.8, 5.8, "coast_plant_rosemary", 1.2), (2, 44.6, 5.6, "coast_plant_thrift", 1.3), (2, 58.6, 5.6, "coast_plant_rosemary", 1.2),
    (3, 32.8, 2.4, "coast_plant_vegbed", 1.0), (3, 32.6, 5.0, "coast_plant_bougainvillea", 0.9), (3, 39.4, 3.4, "coast_plant_rosemary", 1.2), (3, 53.6, 3.4, "coast_plant_thrift", 1.3),
]
# ciuffi di pini fra le case e ai margini: x, z, scala
PINES = [(54.6, 26.0, 1.2), (56.4, 24.2, 0.9), (58.6, 65.4, 1.3), (61.8, 70.0, 1.0), (72.6, 71.6, 1.2), (74.4, 70.4, 0.9), (70.4, 24.0, 1.0), (82.0, 70.2, 1.2), (92.0, 62.6, 1.3), (94.0, 60.6, 1.0),
         (95.6, 31.6, 1.1), (97.4, 46.0, 1.3), (96.4, 40.0, 0.9)]
