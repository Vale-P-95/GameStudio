"""Costa di Floe: campo dei cacciatori, creste di ghiaccio, scogli, lastre alla deriva e orizzonte."""
import math

import numpy as np

import gen_coast as coast
from gen_coast import HALF, SEA, SEED, SHELF, facing

FIRE = coast.snug((2.0, 42.0))
# case: (pezzo, posto, verso cui guarda la porta)
HOMES = [("floe_bone_hall", (-1.5, 24.5), (4.5, 52)), ("floe_sod_house", (20.5, 32.5), (8, 48)),
         ("floe_tent_a", (-15.6, 37.0), FIRE), ("floe_tent_b", (-19.6, 21.6), (-8, 34)), ("floe_tent_a", (-17.0, 12.0), (-6, 26)), ("floe_tent_b", (-10.5, 4.0), (0, 16)),
         ("floe_tent_b", (-25.0, -33.0), (-18, -44)), ("floe_tent_a", (-16.0, -40.5), (-26, -46)), ("floe_tent_a", (-30.5, -46.0), (-20, -42)), ("floe_tent_b", (-19.5, -52.5), (-24, -42)),
         ("floe_sod_house", coast.FAMILY, (98, 52)), ("floe_tent_a", (118, 56), (106, 56)),
         ("floe_hull_shed", (24.6, 18.6), (10, 25)), ("floe_sled_shop", (19.4, 54.6), (6, 48)), ("floe_ice_house", (31.0, 38.6), (20, 43)),
         ("floe_outpost", coast.OUTPOST, (82.5, -46)), ("floe_snowbank_den", coast.DEN, (43, -115.6)), ("floe_ice_house", (117.0, 45.4), (106, 49)),
         ("floe_tent_b", (30.8, 51.4), (22, 50)), ("floe_tent_a", (32.0, 27.4), (24, 30)), ("floe_tent_b", (-3.8, 9.8), (5, 12)), ("floe_tent_a", (-10.8, -31.0), (-20, -36))]
ROOM = dict(floe_bone_hall=6.0, floe_hull_shed=5.4, floe_outpost=5.6, floe_snowbank_den=5.0)              # ingombro (m)
PILED = dict(floe_bone_hall=5.0, floe_sod_house=4.2, floe_hull_shed=4.4, floe_ice_house=3.2, floe_outpost=4.6)   # distanza dei cumuli dal centro
GROWN = dict(floe_outpost=1.3, floe_ice_house=1.3)                                                       # case con la stanza dentro: a misura di Wren
THINGS = [("floe_fish_rack", (-7.6, 43.6), 78), ("floe_fish_rack", (11.0, 36.5), -34), ("floe_fish_rack", (-27.5, -39.0), 60), ("floe_fish_rack", (105, 36.6), 20),
          ("floe_sled", (10.5, 57.0), 24), ("floe_sled", (-11.0, 32.0), -38), ("floe_sled", (-13.4, -47.4), 80), ("floe_sled", (103, 60), 10), ("floe_sled", (70, -46), 130),
          ("floe_windbreak_300", (22.4, 46.2), 200), ("floe_windbreak_300", (19.2, 47.4), 200), ("floe_windbreak_corner", (25.6, 43.6), 180), ("floe_windbreak_300", (112, 32), 0), ("floe_windbreak_300", (109, 32), 0),
          ("floe_windbreak_300", (-24.6, 14.6), 96), ("floe_windbreak_300", (-24.9, 11.6), 96),
          ("floe_supplies", (10.4, 47.6), 60), ("floe_supplies", (-3.4, 49.2), 150), ("floe_supplies", (26.6, 35.4), -50), ("floe_supplies", (4.2, 30.5), 20), ("floe_supplies", (13.0, 1.6), 200),
          ("floe_supplies", (-23.4, 26.2), 30), ("floe_supplies", (-13.5, -36.0), 10), ("floe_supplies", (104, 50), 10), ("floe_supplies", (-7.0, 19.0), 100),
          ("floe_supplies", (-11.4, 39.4), 70), ("floe_supplies", (-15.4, 25.4), 200), ("floe_supplies", (-12.4, 9.4), 320), ("floe_supplies", (15.2, 38.0), 15), ("floe_supplies", (-0.6, 51.6), 95), ("floe_supplies", (5.6, 23.0), 80),
          ("floe_supplies", (-5.6, 7.6), 140), ("floe_supplies", (-29.6, -40.8), 220), ("floe_sled", (-12.4, 20.6), 100), ("floe_sled", (14.2, 16.6), 60), ("floe_fish_rack", (-10.6, 47.4), 20), ("floe_brazier", (-3.6, 38.0), 0),
          ("floe_brazier", (-6.6, -21.6), 0), ("floe_cairn", coast.LOOKOUT, 30), ("floe_banner_post", (-1.0, -28.6), 20), ("floe_cairn", (-1.5, 139), 80), ("floe_banner_post", (7.5, 147), 200),
          ("floe_cairn", (26, -56), 0), ("floe_cairn", (50, -88), 140), ("floe_banner_post", (76, -48), 300), ("floe_cairn", (92, 84), 60), ("floe_cairn", (-40, -182), 10), ("floe_brazier", (8.6, 28.5), 0),
          ("floe_cairn", (-86, -224), 40), 
          ("floe_drum", (-3.2, 34.4), 20), ("floe_harpoon_stand", (4.4, 32.4), 10), ("floe_log_pile", (12.6, 43.0), 70), ("floe_log_pile", (14.4, 28.6), 95), ("floe_hide_rack", (-12.6, 28.6), 60), ("floe_hide_rack", (15.4, 48.8), -30),
          ("floe_hide_rack", (4.8, 14.6), 15), ("floe_harpoon_stand", (17.6, 14.8), -60), ("floe_harpoon_stand", (-16.6, -36.4), 200), ("floe_hide_rack", (-30.6, -39.4), 70), ("floe_log_pile", (-28.4, -50.6), 30),
          ("floe_kayak", (16.6, 10.8), 24), ("floe_kayak", (-25.0, 40.4), 60), ("floe_sled", (24.4, 59.4), 40), ("floe_supplies", (15.4, 57.6), 40), ("floe_supplies", (33.2, 33.2), 80), ("floe_harpoon_stand", (105.8, 53.4), 40), ("floe_hide_rack", (112.4, 38.8), 15),
          ("floe_log_pile", (109.4, 52.6), 100), ("floe_breathing_hole", (-30.4, 4.0), 40), ("floe_fire_ring", FIRE, 0), ("floe_fire_ring", (-23.5, -42.5), 40), ("floe_fire_ring", (103, 47), 0)]
HOMES = [(kind, coast.snug(p), coast.snug(look)) for kind, p, look in HOMES]
THINGS = [(kind, p if p == FIRE else coast.snug(p), yaw) for kind, p, yaw in THINGS]
# grandi pezzi che riempiono i tratti fra un luogo e l'altro: scheletro di balena, archi di ghiaccio, stendardi di via
MARKS = [("floe_whale_bones", (-27.4, -84.0), 172, 1.0, 11), ("floe_ice_arch", (-33.0, -140.0), 0, 1.0, 6), ("floe_ice_arch", (15.0, 229.0), -4, 1.3, 8),
         ("floe_banner_post", (22.6, 205.0), 190, 1.0, 1.5), ("floe_banner_post", (23.4, 178.0), 170, 1.0, 1.5), ("floe_banner_post", (31.0, 118.0), 200, 1.0, 1.5), ("floe_banner_post", (16.6, 78.0), 180, 1.0, 1.5),
         ("floe_banner_post", (-10.4, -90.0), 20, 1.0, 1.5), ("floe_banner_post", (-55.4, -204.0), 40, 1.0, 1.5), ("floe_sled", (24.6, 187.0), 34, 1.0, 2.0), ("floe_supplies", (26.6, 184.6), 70, 1.0, 1.5),
         ("floe_breathing_hole", (-22.0, 104.0), 20, 1.0, 2.5), ("floe_windbreak_300", (-18.4, 106.4), 240, 1.0, 2.2), ("floe_harpoon_stand", (-19.8, 101.4), 120, 1.0, 1.5), ("floe_kayak", (-25.4, 98.4), 60, 1.0, 2.4)]
CRYSTALS = [("floe_ice_crystals_b", (-11.0, 72.0), 30, 1.25), ("floe_ice_crystals_a", (-13.6, 68.4), 80, 0.75), ("floe_ice_plate_a", (17.6, 69.0), 200, 0.75), ("floe_ice_crystals_b", (20.4, 66.4), 120, 1.0), ("floe_ice_crystals_b", (0.4, 77.0), 60, 0.75), ("floe_serac_b", (31.0, 72.0), 70, 0.7), ("floe_serac_a", (37.4, 60.6), 20, 0.6), ("floe_serac_b", (-22.0, 82.4), 130, 0.6),
            ("floe_ice_crystals_a", (37.6, 3.2), 30, 2.25), ("floe_ice_crystals_a", (34.6, 8.6), 110, 1.5), ("floe_ice_crystals_b", (33.0, 4.6), 10, 1.5), ("floe_ice_crystals_b", (14.4, 0.6), 200, 1.5),
            ("floe_ice_crystals_a", (11.6, -3.0), 160, 1.75), ("floe_ice_crystals_b", (17.4, 4.6), 80, 1.0), ("floe_ice_crystals_a", (30.8, 12.0), 60, 0.75), ("floe_ice_crystals_a", (19.4, -13.4), 20, 0.75), ("floe_ice_crystals_a", (29.0, -12.6), 190, 0.75)]
TRACKS = [(16, 84), (9, 72), (2, 63), (-5, 57), (-11.6, 55.4)]            # zampe di lupo, dal pendio al bordo del ghiaccio
SEA_TAKEN = []                                      # iceberg posati da objects(): (x, z, raggio), li legge extra_ice.py
TALL = ("floe_serac_a", "floe_rock_tor")          # pezzi larghi: su un pendio il lato a valle resterebbe sospeso
BARE_ICE = [[24, 2, 9.0, 5.0], [24, -11, 7.5, 3.0], [-30, 4, 3.0, 6.0], [-14, 62, 2.0, 5.0], [18, 132, 5, 6], [26, 112, 4, 6], [16, 200, 6, 9], [-34, -120, 5, 7], [-44, -172, 9, 9], [36, 86, 3, 5], [-26, -84, 4, 6], [-4, 72, 3, 6], [10, 66, 2, 5], [20, 78, 3, 6], [-18, 48, 2, 6]]   # x, z, raggio, sfumatura
TRODDEN = [[*FIRE, 6.5], *[[*p, 5.0] for _, p, _ in HOMES], [4, -3, 3.0], [-23.5, -42.5, 6.0], [*coast.LOOKOUT, 4.0], [*coast.OUTPOST, 7.0]]


# di ogni modello, nei suoi metri: la cima e i punti estremi del fondo (x, y, z), presi dalla mesh
_BASE = dict(
    floe_ice_arch=(6.12, [(6.76, -0.36, -0.0), (6.69, -0.36, 0.55), (6.49, -0.36, 1.05), (4.42, -0.4, 2.19), (-3.96, -0.41, 2.48), (-5.22, -0.39, 2.38), (-6.01, -0.37, 1.96), (-6.42, -0.36, 1.65), (-6.64, -0.36, 1.14), (-6.62, -0.36, -0.54), (-5.37, -0.38, -2.98), (5.21, -0.39, -2.36), (5.55, -0.38, -2.05), (7.57, -0.05, 0.94), (7.48, -0.05, 1.21), (4.68, -0.05, 2.72), (-6.25, -0.05, 2.45), (-6.79, -0.05, 2.12), (-7.42, -0.05, -0.79), (-7.37, -0.05, -1.02), (6.26, -0.05, -2.33), (7.29, -0.05, -1.23)]),
    floe_ice_crystals_a=(2.30, [(0.93, -0.19, -0.14), (0.91, -0.19, 0.28), (0.06, -0.28, 0.42), (-0.51, -0.28, 0.01), (-0.44, -0.28, -0.37), (0.1, -0.28, -0.61), (1.71, -0.04, 0.42), (1.64, -0.04, 0.57), (0.69, -0.04, 1.14), (-1.45, -0.04, 0.87), (-1.57, -0.04, 0.72), (-1.63, -0.04, -0.17), (-1.34, -0.04, -0.73), (-0.51, -0.04, -1.12), (0.98, -0.04, -1.13), (1.6, -0.04, -0.44)]),
    floe_ice_crystals_b=(0.72, [(0.64, -0.27, -0.19), (0.28, -0.3, 0.08), (-0.3, -0.29, 0.36), (-0.8, -0.31, 0.27), (1.73, -0.04, 0.29), (1.67, -0.04, 0.59), (0.75, -0.04, 1.12), (-1.32, -0.05, 1.04), (-1.43, -0.05, 0.98), (-1.68, -0.04, -0.11), (-1.41, -0.04, -0.82), (-0.6, -0.04, -1.2), (0.71, -0.04, -1.0), (1.52, -0.04, -0.46)]),
    floe_ice_plate_a=(0.63, [(1.62, -0.45, 0.03), (1.61, -0.42, 0.95), (0.99, -0.41, 1.25), (-0.34, -0.41, 1.4), (-0.88, -0.43, -1.12), (0.87, -0.41, -1.15), (2.68, -0.21, -0.38), (0.88, -0.23, 2.14), (0.77, -0.25, 2.2), (-2.25, -0.19, 1.34), (-2.53, -0.2, 1.22), (-2.59, -0.23, 0.79), (-2.51, -0.27, 0.56), (2.28, -0.24, -0.99), (2.64, -0.21, -0.81)]),
    floe_ice_plate_b=(0.24, [(1.29, -0.23, 1.34), (1.27, -0.23, 1.56), (-0.32, -0.24, 0.96), (-1.24, -0.23, 0.05), (-0.86, -0.22, -0.82), (1.23, -0.22, -0.59), (2.05, -0.2, -0.42), (-1.54, -0.16, 1.38), (-1.83, -0.17, 1.13), (-1.93, -0.16, 0.8), (-1.55, -0.14, -0.95), (0.38, -0.13, -1.35), (1.95, -0.2, -0.73)]),
    floe_snow_drift=(0.74, [(0.0, -0.12, -0.3), (2.3, -0.05, 0.26), (2.3, -0.05, 0.82), (2.14, -0.05, 0.89), (-2.3, -0.05, 0.6), (-2.3, -0.05, -0.52), (-1.31, -0.05, -1.01), (1.84, -0.02, -0.77), (2.3, -0.05, -0.3)]),
    floe_snow_hill=(3.13, [(7.0, -0.4, -0.0), (6.77, -0.4, 1.39), (6.04, -0.4, 2.78), (4.77, -0.4, 4.02), (2.65, -0.4, 5.09), (-0.0, -0.4, 5.5), (-2.65, -0.4, 5.09), (-4.77, -0.4, 4.02), (-6.04, -0.4, 2.78), (-6.77, -0.4, 1.39), (-7.0, -0.4, -0.0), (-6.77, -0.4, -1.39), (-6.04, -0.4, -2.78), (-4.77, -0.4, -4.02), (-2.65, -0.4, -5.09), (-0.0, -0.4, -5.5), (2.65, -0.4, -5.09), (4.77, -0.4, -4.02), (6.04, -0.4, -2.78), (6.77, -0.4, -1.39), (5.09, 0.4, 4.17), (2.16, -0.07, 5.34), (-5.31, -0.0, -4.02)]),
    floe_snow_rock_a=(2.40, [(1.75, -0.25, -0.0), (1.69, -0.25, 0.38), (1.49, -0.25, 0.76), (1.17, -0.25, 1.08), (0.65, -0.25, 1.35), (-0.0, -0.25, 1.45), (-0.65, -0.25, 1.35), (-1.17, -0.25, 1.08), (-1.49, -0.25, 0.76), (-1.69, -0.25, 0.38), (-1.75, -0.25, -0.0), (-1.69, -0.25, -0.38), (-1.49, -0.25, -0.76), (-1.17, -0.25, -1.08), (-0.65, -0.25, -1.35), (-0.0, -0.25, -1.45), (0.65, -0.25, -1.35), (1.17, -0.25, -1.08), (1.49, -0.25, -0.76), (1.69, -0.25, -0.38), (2.46, -0.06, 0.51), (1.99, 0.33, 1.23), (1.66, -0.06, 1.5), (-0.99, -0.06, 1.85), (-2.24, 0.41, 1.1), (-2.42, -0.06, -0.0), (-2.17, -0.06, -1.1), (-0.28, -0.06, -1.92), (0.6, -0.06, -2.03), (1.71, -0.06, -1.35)]),
    floe_snow_rock_b=(0.99, [(1.3, -0.25, -0.0), (1.27, -0.25, 0.21), (1.14, -0.25, 0.46), (0.92, -0.25, 0.67), (0.53, -0.25, 0.87), (-0.0, -0.25, 0.95), (-0.53, -0.25, 0.87), (-0.92, -0.25, 0.67), (-1.14, -0.25, 0.46), (-1.27, -0.25, 0.21), (-1.3, -0.25, -0.0), (-1.27, -0.25, -0.21), (-1.14, -0.25, -0.46), (-0.92, -0.25, -0.67), (-0.53, -0.25, -0.87), (-0.0, -0.25, -0.95), (1.03, -0.21, -0.74), (1.27, -0.25, -0.21), (2.1, -0.06, -0.28), (1.57, -0.06, 1.02), (1.41, -0.06, 1.18), (-0.69, -0.06, 1.26), (-1.69, -0.06, 0.84), (-2.13, -0.06, -0.04), (-2.13, -0.06, -0.26), (-0.98, -0.06, -1.35), (1.45, -0.06, -1.11), (2.06, -0.06, -0.49)]),
)


def seat(out, ground, walks):
    """Appoggia i pezzi a terra senza toglierne: segue il pendio, affonda quanto serve e, sull'orlo di un salto o
    del ghiaccio, sposta di pochi metri. Non usa il caso: il resto del livello non cambia."""
    rings = [(0.0, 0.0)] + [(r * math.cos(a), r * math.sin(a)) for r in np.arange(0.5, 12.1, 0.5) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    near_walk = lambda x, z: float(np.hypot(*(walks - (x, z)).T).min())
    homes = [(o["x"], o["z"]) for o in out if o["zone"] == "home" and o["k"] not in _BASE]
    for o in out:
        if o["k"] not in _BASE:
            continue
        tall, rim = _BASE[o["k"]]
        s, plate = o.get("s", 1.0), "plate" in o["k"]
        if plate and o["zone"] == "drift":
            continue
        local = np.array(rim) * s

        def shape(x, z, yaw, pitch):
            a, b = math.radians(yaw), math.radians(pitch)
            px = local[:, 0] * math.cos(b) - local[:, 1] * math.sin(b)
            py = local[:, 0] * math.sin(b) + local[:, 1] * math.cos(b)
            wx = x + px * math.cos(a) + local[:, 2] * math.sin(a)
            wz = z - px * math.sin(a) + local[:, 2] * math.cos(a)
            return py, np.array([ground(u, v) for u, v in zip(wx, wz)])

        def base_y(x, z):
            if o["zone"] in ("broken", "ridge") and o.get("pitch"):            # lastre: un poco dentro il ghiaccio
                return ground(x, z) - (0.1 if o["zone"] == "broken" else 0.12) * s
            return ground(x, z)

        y0 = o["y"] if "y" in o else ground(o["x"], o["z"])
        py, g = shape(o["x"], o["z"], o["yaw"], o.get("pitch", 0.0))
        if plate and y0 <= SEA + 0.11:
            if (y0 + tall * s > g + 0.05).any():                           # galleggia e si vede
                continue
        else:
            foot = py <= py.min() + 0.1                                     # il lato piu' basso: li' si vede il vuoto
            if (plate and y0 + py.min() <= SEA + 0.2) or ((y0 + py - g)[foot] > 0.3).mean() < 0.2:
                continue
        # il posto piu' vicino in cui sta bene: una lastra o tutta sul ghiaccio o tutta in acqua
        best = None
        for dx, dz in rings:
            x, z = o["x"] + dx, o["z"] + dz
            moved = math.hypot(dx, dz)
            if moved and max(abs(x), abs(z)) > max(HALF - 2, abs(o["x"]), abs(o["z"])):
                continue
            if moved and (near_walk(x, z) < min(near_walk(o["x"], o["z"]), 3.0) or any(math.hypot(x - a, z - b) < min(math.hypot(o["x"] - a, o["z"] - b), 4.0) for a, b in homes)):
                continue
            yaw, pitch = o["yaw"], o.get("pitch", 0.0)
            if not plate and "crystals" not in o["k"] and "arch" not in o["k"]:
                reach = 2.0 * s
                gx = (ground(x + reach, z) - ground(x - reach, z)) / (2 * reach)
                gz = (ground(x, z + reach) - ground(x, z - reach)) / (2 * reach)
                cap = 14.0 if "hill" in o["k"] else 28.0
                if o["zone"] != "home":
                    yaw = math.degrees(math.atan2(-gz, gx)) % 360           # il lato +X guarda a monte
                a = math.radians(yaw)
                pitch = max(-cap, min(cap, math.degrees(math.atan(gx * math.cos(a) - gz * math.sin(a)))))
            py, g = shape(x, z, yaw, pitch)
            if plate and (g <= SEA + 0.5).all():
                best = (x, z, yaw, pitch, SEA + 0.1)
                break
            if plate and (g <= SEA + 0.5).any() and not (y0 + py.min() <= SEA + 0.2):
                continue
            y = min(base_y(x, z), float((g - py).min()) + 0.3)
            seen = y + tall * s - ground(x, z)                              # quanto resta fuori
            if seen >= (0.08 if plate else 0.45 * tall * s):
                best = (x, z, yaw, pitch, y)
                break
        if best is None:
            print("seat: nessun posto per", o["k"], o["x"], o["z"])
            continue
        x, z, yaw, pitch, y = best
        o.update(x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1))
        if abs(pitch) >= 0.05:
            o["pitch"] = round(float(pitch), 1)
        else:
            o.pop("pitch", None)
        if "y" in o or y < ground(x, z) - 0.02:
            o["y"] = round(float(y), 2)


def dense(points, step=1.0):
    out = []
    for (x0, z0), (x1, z1) in zip(points[:-1], points[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return np.array(out + [points[-1]], dtype=np.float32)


def objects(ground, shore, bluff, paths):
    """Tutti i pezzi posati. `ground` da' la quota, `shore` e `bluff` le distanze da riva e rupe."""
    rng = np.random.default_rng(SEED)
    out, taken = [], []
    walks = np.vstack([dense([tuple(p[:2]) for p in line]) for line in paths])

    def put(kind, p, yaw, s=1.0, y=None, pitch=None, zone="floe"):
        o = dict(k=kind, x=round(float(p[0]), 2), z=round(float(p[1]), 2), yaw=round(float(yaw), 1), zone=zone)
        if s != 1.0:
            o["s"] = s
        if y is not None:
            o["y"] = round(float(y), 2)
        if pitch:
            o["pitch"] = round(float(pitch), 1)
        out.append(o)

    def keep(p, r):
        taken.append((p[0], p[1], r))

    def free(p, r, path=2.4):
        return np.hypot(*(walks - p).T).min() > r + path and all(math.hypot(p[0] - a, p[1] - b) > r + c for a, b, c in taken)

    at = lambda field, p: float(field[int(np.clip(p[1] + HALF, 0, 511)), int(np.clip(p[0] + HALF, 0, 511))])
    for kind, p, look in HOMES:
        put(kind, p, facing(p, look), GROWN.get(kind, 1.0), y=ground(*p) + 0.03, zone="home")
        keep(p, ROOM.get(kind, 4.4) * GROWN.get(kind, 1.0))
        if kind in ("floe_snowbank_den", "floe_sled_shop"):
            continue
        front, wide = math.radians(facing(p, look)), PILED.get(kind, 3.3) * GROWN.get(kind, 1.0)
        for turn in (75, 128, 180, 232, 285):                               # la neve si ammucchia contro i muri, mai davanti alla porta
            a = front + math.radians(turn + rng.uniform(-14, 14))
            q = (p[0] + wide * math.sin(a), p[1] + (wide + (0.9 if "hall" in kind else 0)) * math.cos(a))
            put("floe_snow_drift", q, math.degrees(a) + rng.uniform(-12, 12), float(rng.choice([0.75, 1.0])), zone="home")
    for kind, p, yaw in THINGS:
        put(kind, p, yaw, zone="camp")
        keep(p, 2.0)
    for kind, p, yaw, s in CRYSTALS:
        put(kind, p, yaw, s)
        keep(p, 1.6 * s)
    put("floe_ice_cave", coast.CAVE, 0, coast.CAVE_SIZE, y=SHELF)
    keep(coast.CAVE, 14)
    for kind, p, yaw, s, r in MARKS:
        put(kind, p, yaw, s, zone="mark")
        keep(p, r)
    (x, z, y), top = coast.STAIRS[0]
    put("floe_cliff_stairs", (x, z), 0, y=y)
    keep((x, z - 6), 8)
    # pontile e barche
    root, out_to, yaw = coast.jetty()
    spot = lambda along, side=0.0: (root[0] + out_to[0] * along + out_to[1] * side, root[1] + out_to[1] * along - out_to[0] * side)
    for i in range(coast.JETTY_PARTS):
        put("floe_jetty_300", spot(1.2 + 3 * i), yaw, y=SHELF, zone="jetty")
    put("floe_jetty_end", spot(1.2 + 3 * coast.JETTY_PARTS), yaw, y=SHELF, zone="jetty")
    put("floe_umiak", spot(6.2, 3.4), yaw + 90, y=SEA - 0.28, zone="jetty")
    put("floe_kayak", spot(8.4, -2.7), yaw + 84, y=SEA - 0.16, zone="jetty")
    for along in range(0, 18, 3):
        keep(spot(along), 5.0)
    # bordo della banchisa: il pezzo guarda il mare
    line = coast.coast_line()
    for i, (a, b) in enumerate(zip(line, line[1:])):
        d = (b - a) / np.linalg.norm(b - a)
        put("floe_shelf_edge_400_" + "ab"[i % 2], (a + b) / 2, math.degrees(math.atan2(d[1] * -1, d[0] * 1)) + 180, y=SHELF + 0.04, zone="edge")
    # il bordo si spezza: lastre accavallate, un po' sul ghiaccio e un po' in acqua, mai dove si cammina
    for p in dense(line, 1.7):
        q = p + rng.normal(0, 1.5, 2)
        s = float(rng.choice([0.5, 0.75, 1.0, 1.25], p=[0.35, 0.3, 0.22, 0.13]))
        if np.hypot(*(walks - q).T).min() < 2.6 + 1.6 * s or not free(q, 0.6 * s, 1.0):
            continue
        put("floe_ice_plate_" + rng.choice(["a", "b"]), q, rng.uniform(0, 360), s, y=ground(*q) - 0.1 * s if at(shore, q) > 0.4 else SEA + 0.1, pitch=rng.uniform(3, 14), zone="broken")
    # creste di pressione: lastre rizzate, cristalli, cumuli
    for ridge, tall in coast.RIDGES:
        spots = dense(ridge, 1.3)
        for p in spots:
            for _ in range(2):
                q = p + rng.normal(0, 1.7, 2)
                s = float(rng.choice([0.75, 1.0, 1.25, 1.5]))
                if np.hypot(*(walks - q).T).min() < 2.2 + 1.3 * s:
                    continue
                kind = rng.choice(["floe_ice_plate_a", "floe_ice_plate_b", "floe_ice_crystals_a", "floe_ice_crystals_b"], p=[0.46, 0.22, 0.16, 0.16])
                tilt = rng.uniform(10, 32) if "plate" in kind else 0
                put(kind, q, rng.uniform(0, 360), s, y=ground(*q) + (-0.12 * s if tilt else 0.0), pitch=tilt, zone="ridge")

    def scatter(kinds, count, room, sizes, test, path=2.4, zone="floe", level=None):
        done = tries = 0
        while done < count and tries < 9000:
            tries += 1
            p = rng.uniform(-250, 250, 2)
            s = float(rng.choice(sizes))
            if not test(p) or not free(p, room * s, path):
                continue
            y = level
            if kinds[0] in TALL:                                           # le torri affondano fino al punto piu' basso sotto di loro
                rim = [ground(p[0] + r * s * math.cos(t), p[1] + r * s * math.sin(t)) for r in (2.2, 4.4) for t in np.arange(0, 6.28, 0.52)]
                if max(rim) - min(rim) > 2.4 * s:
                    continue
                y = min(rim) + 0.05
            put(str(rng.choice(kinds)), p, rng.uniform(0, 360), s, y, zone=zone)
            keep(p, room * s * 0.8)
            done += 1

    low = lambda p: at(shore, p) > 3 and at(bluff, p) < -1.5
    high = lambda p: at(bluff, p) > 5
    scatter(["floe_snow_rock_a", "floe_snow_rock_b"], 84, 2.0, [0.75, 1.0, 1.25, 1.75], lambda p: at(shore, p) > 4 and -7 < at(bluff, p) < -1.5)
    scatter(["floe_ice_crystals_a", "floe_ice_crystals_b", "floe_ice_plate_a"], 60, 1.7, [0.5, 0.75, 1.0], lambda p: low(p) and at(shore, p) < 14)
    wild = lambda p: low(p) and math.hypot(p[0] - 2, p[1] - 28) > 46 and at(shore, p) > 6
    scatter(["floe_serac_a", "floe_serac_b"], 30, 4.4, [0.6, 0.8, 1.0, 1.25], wild, 2.0)
    scatter(["floe_rock_tor"], 34, 4.2, [0.6, 0.8, 1.0, 1.3], lambda p: 9 < at(bluff, p) < 95 and np.hypot(*(walks - p).T).min() < 30, 2.2)
    near = lambda p: low(p) and math.hypot(p[0] - 2, p[1] - 38) < 56                                   # attorno al campo la neve non resta vuota
    scatter(["floe_snow_drift"], 26, 1.7, [0.35, 0.5, 0.75], near, 1.4)
    scatter(["floe_ice_plate_a", "floe_ice_plate_b", "floe_ice_crystals_b", "floe_snow_rock_a", "floe_snow_rock_b"], 130, 1.5, [0.35, 0.5, 0.75], near)
    scatter(["floe_snow_drift"], 130, 2.2, [0.75, 1.0, 1.25, 1.5], low, 1.6)
    scatter(["floe_snow_rock_a", "floe_snow_rock_b"], 90, 2.4, [0.75, 1.0, 1.25, 1.5], lambda p: high(p) and at(bluff, p) < 110)
    scatter(["floe_snow_hill"], 9, 8.0, [1.0], lambda p: 16 < at(bluff, p) < 90, 5.0)
    scatter(["floe_snow_drift"], 110, 2.2, [1.0, 1.25, 1.5], lambda p: high(p) and at(bluff, p) < 90, 1.6)
    # lastre e iceberg sul mare
    sea = lambda near, far: lambda p: -far < at(shore, p) < -near
    scatter(["floe_ice_plate_a", "floe_ice_plate_b"], 110, 1.7, [0.75, 1.0, 1.5], sea(1.6, 6), 0, "drift", SEA)      # il bordo che si sfalda
    scatter(["floe_ice_plate_a", "floe_ice_plate_b"], 150, 2.6, [0.75, 1.0, 1.25, 1.5, 2.0], sea(2.5, 26), 0, "drift", SEA)
    scatter(["floe_ice_plate_a", "floe_ice_plate_b"], 130, 3.2, [1.0, 1.5, 2.0, 2.5], sea(26, 90), 0, "drift", SEA)
    scatter(["floe_iceberg_a", "floe_iceberg_b"], 12, 12.0, [0.75, 1.0, 1.25], sea(38, 170), 0, "berg", SEA)
    for i in range(26):                                                    # oltre il terreno: iceberg e montagne, da sud ovest a nord est
        turn = math.radians(150 + i * 235 / 25 + rng.uniform(-3, 3))
        away = rng.uniform(330, 620)
        p = (away * math.sin(turn), -away * -math.cos(turn))
        if p[0] < 60:
            put(str(rng.choice(["floe_iceberg_a", "floe_iceberg_b"])), p, rng.uniform(0, 360), float(rng.choice([1.5, 2.0, 2.5])), SEA, zone="berg")
    for i in range(17):
        turn = math.radians(178 + i * 205 / 16)
        away = 780 + 120 * (i % 3)
        put("floe_mountain_" + "ab"[i % 2], (away * math.sin(turn), away * math.cos(turn)), rng.uniform(0, 360), float(rng.choice([1.75, 2.25, 2.75])), SEA - 2, zone="far")
    seat(out, ground, walks)
    # Le lastre in mare le semina extra_ice.py (mosaico vicino a riva, rade al largo): qui restano solo quelle a terra.
    # Si tolgono in fondo perche' il caso di sopra non cambi e il resto della costa resti dov'e'.
    out[:] = [o for o in out if o["zone"] != "drift"]
    SEA_TAKEN[:] = [(o["x"], o["z"], (8.5 if o["k"].endswith("_a") else 6.5) * o.get("s", 1.0)) for o in out if o["zone"] == "berg"]
    return out


def lights():
    """Falo', fumi e luci del campo: [x, z, altezza, ...] come le vuole VillageLights."""
    warm = "#FF9A48"
    lamps = [[*FIRE, 1.3, warm, 3.4, 15.0], [-23.5, -42.5, 1.2, warm, 2.4, 11.0], [103, 47, 1.2, warm, 2.4, 11.0], [-6.6, -21.6, 2.0, warm, 2.6, 13.0], [*coast.snug((8.6, 28.5)), 2.0, warm, 1.6, 8.0], [*coast.snug((-3.6, 38.0)), 2.0, warm, 1.6, 8.0]]
    for kind, p, look in HOMES:
        out = {"floe_bone_hall": 5.6, "floe_sod_house": 3.6, "floe_hull_shed": 1.0, "floe_outpost": 4.2, "floe_snowbank_den": 0.0}.get(kind, 3.1)
        n = math.hypot(look[0] - p[0], look[1] - p[1])
        lamps.append([round(p[0] + (look[0] - p[0]) / n * out, 2), round(p[1] + (look[1] - p[1]) / n * out, 2), 1.5, "#FFB060", 1.2, 6.0])
    ice = "#4FD8F0"
    lamps += [[24.0, -13.0, 3.4, ice, 7.0, 17.0], [24.0, -3.0, 4.2, ice, 4.0, 18.0]]
    return dict(lamps=lamps, fires=[[*FIRE, 0.35, 1.0], [-23.5, -42.5, 0.35, 0.8], [103, 47, 0.35, 0.8], [-6.6, -21.6, 1.35, 0.5], [*coast.snug((8.6, 28.5)), 1.35, 0.45], [*coast.snug((-3.6, 38.0)), 1.35, 0.45]],
                smokes=[[*FIRE, 1.6, 0.55], [*coast.snug((-1.5, 25.5)), 3.9, 0.6], [*coast.snug((20.5, 32.0)), 2.5, 0.5], [*coast.snug((-15.6, 37.0)), 3.3, 0.34], [*coast.snug((31.0, 38.6)), 2.0, 0.2], [-16.0, -40.5, 3.3, 0.34], [108, 43.5, 2.5, 0.5]], puddles=[])


def tracks():
    """Strisce di orme: tipo e punti. Le disegna SnowTracks."""
    boots = lambda *pts: dict(kind="boots", pts=[list(p) for p in pts])

    def beaten(*pts, wide=0.55, people=2):
        """Via vai: piu' file di orme affiancate sulla stessa pista, larga `wide` da una parte e dall'altra."""
        out = []
        for i in range(people):
            off = wide * (2 * i / (people - 1) - 1)
            line = []
            for k, (x, z) in enumerate(pts):
                a, b = pts[max(k - 1, 0)], pts[min(k + 1, len(pts) - 1)]
                n = math.hypot(b[0] - a[0], b[1] - a[1])
                line.append((round(x - (b[1] - a[1]) / n * off, 2), round(z + (b[0] - a[0]) / n * off, 2)))
            out.append(boots(*line))
        return out

    # le piste seguono i giri della gente (floe_people.json) e girano attorno a case, tavoli e rastrelliere
    camp = [
        *beaten((14, 84), (8, 64), (5, 52), (4.2, 43.5), (4.0, 39.6), wide=0.8, people=3),              # dalla strada sul ghiaccio al fuoco
        *beaten((2.0, 38.9), (1.7, 44.0), (-2.2, 47.6), (-5.4, 50.2)),                                # fuoco, banco del pesce sulla riva
        *beaten((-1.4, 34.2), (-6.2, 34.2), (-9.9, 33.6)),                                            # fuoco, tenda a ovest
        *beaten((0.0, 32.4), (0.4, 29.6), (0.6, 27.6), wide=0.4),                                     # fuoco, porta della sala
        *beaten((5.0, 36.4), (9.2, 34.9), (13.2, 33.4), (15.4, 31.2)), boots((14.6, 32.6), (20.0, 33.0), (24.2, 33.4)),   # fuoco, casa di zolle, ghiacciaia
        *beaten((4.6, 41.2), (8.2, 43.9), (13.0, 44.4)), boots((12.4, 43.4), (14.6, 41.7), (21.6, 41.8), (24.0, 42.4)),   # bottega delle slitte, tenda a est
        *beaten((-35.0, 28.6), (-27.0, 27.4), (-17.0, 27.8), (-10.0, 28.9), (-3.6, 30.4), (-0.6, 32.8)),                # molo, fuoco
        boots((-26.0, 28.4), (-22.8, 32.0), (-20.6, 36.2), (-16.0, 42.6), (-12.4, 43.8)),                # molo, barche, stenditoi
        *beaten((7.6, 35.0), (7.5, 31.6), (9.8, 27.0), (10.0, 19.0), (9.0, 12.0), (4.0, -3.0), wide=0.45),               # fuoco, scala della rupe
        boots((9.4, 13.0), (12.0, 7.8), (18.0, 4.0), (24.0, -2.0)),                                    # grotta di ghiaccio
        boots((-14.8, 21.2), (-17.0, 27.4), (-19.2, 32.6)), *beaten((-12.4, 13.4), (-9.8, 16.2), (-8.0, 22.0), (-5.6, 28.0), (-3.6, 30.8), wide=0.4),  # tende a nord-ovest
        boots((10.2, 24.0), (14.9, 21.2), (18.4, 18.9)), boots((-12.2, 14.0), (-17.0, -4.0), (-22.0, -22.0), (-23.0, -36.0)), boots((-17.0, 27.0), (-29.0, 26.0)),
        dict(kind="sled", pts=[[27, 118], [23, 98], [15, 80], [8.6, 65], [4.6, 57], [2.0, 53.6]]),       # le slitte cariche vanno alla sosta
        dict(kind="sled", pts=[[8.9, 66], [10.4, 57.5], [11.6, 50.8]]),                                # quelle da riparare alla bottega
        dict(kind="sled", pts=[[-5.0, 59.6], [-1.0, 57.6], [3.6, 58.8], [7.8, 64.2]]),                 # il pesce parte dal banco
    ]
    return camp + [dict(kind="wolf", pts=[list(p) for p in TRACKS]), dict(kind="wolf", pts=[[-31, -30], [-35, -36], [-40, -40]]),
            dict(kind="sled", pts=[[98, 60], [97, 80], [92, 98], [84, 121]])]
