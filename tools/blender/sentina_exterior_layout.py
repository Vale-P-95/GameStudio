"""La disposizione degli esterni di Wyrmcrest: scrive data/sentina_exterior.json (solo ambiente).

Coordinate di Godot in metri, acqua a y = 0, rotazioni in gradi. Deterministica.
"""
import json
import math
import random

YARD = 9.2
# Impianto del mastio (vedi keep in sentina_exterior): centro e rotazione in radianti.
KEEP, LEAN = (2.0, -5.0), -0.5
GATE = (13.0, 20.6)
GATE_TURN = 12.0
# Zone d'acqua che restano sgombre da canne, ninfee e alberi: x0, x1, z0, z1.
CLEAR = ((-24.0, 24.0, -18.0, 20.0), (-3.6, 3.6, 15.0, 60.0), (8.0, 29.0, 18.0, 36.0), (-30.0, -20.0, -4.0, 8.0))


def free(x, z, pad=0.0):
    return not any(x0 - pad < x < x1 + pad and z0 - pad < z < z1 + pad for x0, x1, z0, z1 in CLEAR)


def turned(origin, yaw, x, z):
    """Un punto locale (x, z) di un modello posato in `origin` e girato di `yaw` gradi."""
    a = math.radians(yaw)
    return (round(origin[0] + math.cos(a) * x + math.sin(a) * z, 2),
            round(origin[1] - math.sin(a) * x + math.cos(a) * z, 2))


def presets():
    return {
        # Tavola 322, veduta grande: cielo coperto azzurro, foschia, luce morbida.
        "day": {"light_color": "#D9DEF0", "energy": 0.85, "rot": [-36, 34], "ambient_color": "#6D77A8",
                "ambient_energy": 0.62, "sky_top": "#536C92", "sky_horizon": "#97A9C6", "cloud_light": "#CBD4E4",
                "cloud_coverage": 0.66, "fog_color": "#8093B4", "fog_density": 0.0032, "mist_color": "#93A4C4",
                "mist": 0.34, "lamp": 1.2, "rain": False},
        # Tavola 323: l'alba color crema.
        "dawn": {"light_color": "#FFCB8A", "energy": 1.15, "rot": [-24, 40], "ambient_color": "#8D80A8",
                 "ambient_energy": 0.6, "sky_top": "#8FA2BC", "sky_horizon": "#E8CBA0", "cloud_light": "#F6DFBC",
                 "cloud_coverage": 0.6, "fog_color": "#C2AE98", "fog_density": 0.0026, "mist_color": "#D6C2A4",
                 "mist": 0.3, "lamp": 1.0, "rain": False},
        "night": {"light_color": "#8E9CE0", "energy": 0.45, "rot": [-34, -30], "ambient_color": "#4B4F96",
                  "ambient_energy": 0.9, "sky_top": "#141C48", "sky_horizon": "#333E78", "cloud_light": "#4A5590",
                  "cloud_coverage": 0.6, "fog_color": "#262D5C", "fog_density": 0.0050, "mist_color": "#39437A",
                  "mist": 0.35, "lamp": 2.4, "rain": False},
        "rain": {"light_color": "#B8C2D0", "energy": 0.55, "rot": [-48, 20], "ambient_color": "#6F7890",
                 "ambient_energy": 0.85, "sky_top": "#465166", "sky_horizon": "#78839A", "cloud_light": "#939CAE",
                 "cloud_coverage": 0.95, "fog_color": "#646F85", "fog_density": 0.0085, "mist_color": "#7E899E",
                 "mist": 0.5, "lamp": 1.8, "rain": True},
    }


def layout():
    r = random.Random(1323)
    data = {"presets": presets(), "preset": "day"}
    models = data["models"] = []
    marsh = data["marsh"] = []
    solids = data["solids"] = []
    lamps = data["lamps"] = []

    def put(name, x, y, z, yaw=0.0, size=1.0):
        models.append([name, round(x, 2), round(y, 2), round(z, 2), round(yaw, 1), round(size, 3)])

    def bog(piece, x, y, z, yaw=0.0, size=1.0):
        marsh.append([piece, round(x, 2), round(y, 2), round(z, 2), round(yaw, 1), round(size, 3)])

    def solid(x, y, z, w, h, d, yaw=0.0, pitch=0.0):
        solids.append([round(v, 3) for v in (x, y, z, w, h, d, yaw, pitch)])

    for name in ("out_crag", "out_castle", "out_gatehouse", "out_causeway"):
        put(name, 0, 0, 0)
    put("out_banner_post", -4.6, 0.4, 36.0, 8, 1.25)
    put("out_banner_post", 5.4, 0.3, 50.5, -20, 0.75)
    # La porta d'acqua, il molo e le barche.
    put("out_landing_gate", GATE[0], 0, GATE[1], GATE_TURN)
    put("out_dock", GATE[0], 0, GATE[1], GATE_TURN)
    put("out_barge", 24.3, 0.18, 27.5, -14)
    put("out_rowboat", 15.5, 0.12, 29.5, 72)
    put("out_rowboat", 25.5, 0.1, 17.0, 5, 0.85)
    for local, piece, up, yaw, size in (
            ((-2.7, 1.3), "barrel", 0.6, 10, 1.0), ((-2.0, 0.9), "crate", 0.6, 30, 1.0),
            ((-2.5, 2.2), "bucket", 0.6, 0, 1.0), ((2.6, 3.6), "rope_coil", 0.6, 80, 1.0),
            ((6.3, 8.6), "crate", 0.6, -15, 0.9), ((6.2, 9.6), "barrel", 0.6, 0, 0.85),
            ((4.3, 9.5), "rope_coil", 0.6, 200, 0.8), ((3.5, 10.45), "wall_lantern", 1.3, 0, 1.0),
            ((-3.4, 4.45), "wall_lantern", 1.45, 0, 1.0)):
        x, z = turned(GATE, GATE_TURN, *local)
        put(piece, x, up, z, yaw + GATE_TURN, size)
    for local in ((-2.45, 1.2), (2.45, 1.2)):
        x, z = turned(GATE, GATE_TURN, *local)
        lamps.append([x, 2.6, z, 1.6, 7.0])
    x, z = turned(GATE, GATE_TURN, -3.4, 5.0)
    lamps.append([x, 1.6, z, 0.8, 5.0])
    for local, size in (((0.1, 2.4), (7.0, 4.0)), ((5.3, 5.85), (3.4, 9.3))):
        x, z = turned(GATE, GATE_TURN, *local)
        solid(x, 0.45, z, size[0], 0.3, size[1], GATE_TURN)
    x, z = turned(GATE, GATE_TURN, 4.95, -1.8)
    solid(x, 3.25, z, 1.7, 0.3, 8.75, GATE_TURN + 10.8, 39.6)
    x, z = turned(GATE, GATE_TURN, 0.0, -0.5)
    solid(x, 3.0, z, 7.0, 6.0, 1.2, GATE_TURN)
    # Gli scarichi: due bocche di pietra davanti, due dietro, due canali di legno a est.
    falls = data["falls"] = []
    for x, y, z, yaw, size, water in ((6.2, 3.3, 18.6, 0, 1.0, True), (-6.6, 2.6, 18.2, -8, 0.8, True),
                                      (-6.0, 6.2, -17.4, 180, 1.1, True), (6.0, 6.2, -17.4, 180, 1.1, True)):
        put("out_stone_spout", x, y, z, yaw, size)
        if water:
            fx, fz = turned((x, z), yaw, 0.0, 0.45 * size)
            falls.append([fx, round(y + 0.05, 2), fz, yaw, round(1.15 * size, 2), round(y, 2)])
    for z, water in ((-5.5, True), (-9.0, False)):
        put("out_spout", 20.9, 8.0 if water else 9.4, z, 90)
        if water:
            falls.append([21.15, 8.12, z, 90, 1.3, 8.1])
    put("out_wheel_arch", -23.6, 0, 2.0, -90)
    lamps.append([-24.6, 1.6, 6.9, 1.2, 6.0])
    for x, y, z, yaw in ((-14.4, 3.9, 18.3, -4), (-12.2, 3.0, 18.35, 6), (20.9, 3.2, -10.5, 90),
                         (-21.6, 3.3, -6.0, -90)):
        put("out_mooring_ring", x, y, z, yaw)
    # Il cortile (tavola 323, vista dall'alto): pozzo, tettoie, legna, botti, panni.
    put("out_well", -5.5, YARD, 5.0, 20)
    solid(-5.5, YARD + 0.5, 5.0, 2.4, 1.2, 2.4)
    for x, z, yaw in ((-14.6, -5.5, 90), (-14.6, 4.5, 90), (14.4, -4.5, -90), (14.4, 5.5, -90)):
        put("out_stall", x, YARD, z, yaw)
        solid(x, YARD + 0.6, z, 2.4, 1.2, 4.2)
    for cx, cz, n in ((-15.0, -0.5, 6), (-12.0, -10.5, 8), (15.0, 0.8, 6), (11.5, 10.6, 5), (-9.0, 11.0, 5),
                      (-4.8, -9.8, 4), (10.0, -10.5, 6)):
        for _ in range(n):
            piece = r.choice(("barrel", "barrel", "crate", "crate", "bucket", "rope_coil"))
            put(piece, cx + r.uniform(-1.3, 1.3), YARD, cz + r.uniform(-1.0, 1.0), r.uniform(0, 360),
                r.uniform(0.85, 1.1))
    for piece, x, z, yaw, size in (("marsh_basket_stack", 9.5, 3.0, 20, 1.0), ("marsh_drying_line", -8.5, -7.0, 70, 1.1),
                                   ("marsh_cook_pot", 5.5, 5.5, 0, 1.0), ("marsh_fire_bowl", -2.5, 9.0, 0, 0.9),
                                   ("marsh_tool_rack", 9.0, -11.6, 0, 1.0), ("marsh_barrel_table", -9.5, 1.5, 40, 1.0),
                                   ("marsh_fish_rack", 8.0, 11.3, 180, 0.8), ("marsh_herb_stand", -15.5, 10.2, 90, 1.1)):
        bog(piece, x, YARD, z, yaw, size)
    for x, z in ((-2.5, 9.0), (-14.0, 4.5), (14.0, -4.5)):
        lamps.append([x, YARD + 1.6, z, 1.1, 7.0])
    for x in (-3.65, 3.65):
        lamps.append([x * 0.68, 12.3, 18.6, 1.5, 7.0])
    data["smoke"] = []
    base = YARD - 0.2 + 14.4
    for x, z, up in ((-3.4, -2.2, base + 4.6 + 5.6), (3.6, 2.2, base + 4.0 + 4.4)):
        a = LEAN
        data["smoke"].append([round(KEEP[0] + math.cos(a) * x + math.sin(a) * z, 2), round(up, 2),
                              round(KEEP[1] - math.sin(a) * x + math.cos(a) * z, 2)])
    # La salita: rampa, funi ai lati, slargo d'arrivo.
    z0, z1, y0, y1 = 17.6, 50.0, 9.05, 0.85
    pitch = math.degrees(math.atan2(y0 - y1, z1 - z0))
    length = math.hypot(z1 - z0, y0 - y1)
    mid_y, mid_z = (y0 + y1) / 2 - 0.3, (z0 + z1) / 2
    solid(0, mid_y, mid_z, 5.0, 0.6, length, 0, pitch)
    for side in (-1, 1):
        solid(side * 2.65, mid_y + 1.0, mid_z, 0.3, 1.4, length, 0, pitch)
    solid(0, y1 - 0.3, 54.0, 10.0, 0.6, 8.4)
    solid(0, y0 - 0.3, 15.0, 5.0, 0.6, 5.4)
    solid(0, 11.4, 17.0, 5.0, 4.8, 0.5)
    for side in (-1, 1):
        solid(side * 3.6, 12.0, 16.4, 3.0, 6.0, 1.8)
    for x, z, yaw in ((-4.2, 51.0, 20), (4.3, 56.0, -140)):
        bog("marsh_lamp_post", x, 0.85, z, yaw)
        lamps.append([x, 3.0, z, 1.2, 7.0])
    for piece, x, z, yaw in (("marsh_basket_stack", 3.4, 52.5, 60), ("marsh_chest", -3.6, 56.0, 130),
                             ("marsh_net_rack", -4.4, 54.0, 90)):
        bog(piece, x, 0.85, z, yaw, 0.8)
    # Alberi vicini: i salici e i tronchi contorti che incorniciano la rocca.
    for name, x, z, yaw, size in (
            ("out_dead_a", -27.0, 17.0, 30, 1.25), ("out_willow_a", -38.0, 30.0, 100, 1.1),
            ("out_willow_b", -30.0, -12.0, 210, 1.15), ("out_willow_a", -46.0, 4.0, 20, 1.3),
            ("out_willow_a", 36.0, -24.0, 280, 1.2), ("out_dead_b", 29.0, -8.0, 160, 1.35),
            ("out_willow_b", 39.0, 31.0, 40, 1.1), ("out_dead_b", 46.0, 48.0, 300, 0.9),
            ("out_willow_b", -20.0, 42.0, 70, 0.95), ("out_willow_a", -24.0, -30.0, 340, 1.15),
            ("out_willow_b", 22.0, -33.0, 190, 1.3), ("out_dead_a", -34.0, -46.0, 80, 1.1),
            ("out_willow_b", 46.0, -18.0, 120, 1.25), ("out_dead_b", -13.0, 33.0, 250, 0.6),
            ("out_willow_a", 14.0, 62.0, 10, 1.0), ("out_willow_b", -15.0, 64.0, 230, 1.1),
            ("out_dead_a", 38.0, 55.0, 50, 0.8), ("out_willow_a", -52.0, 46.0, 300, 1.2)):
        put(name, x, 0.0, z, yaw, size)
    # Isolotti e anello di salici lontani.
    for i in range(13):
        a = math.tau * i / 13 + r.uniform(-0.12, 0.12)
        rad = r.uniform(58, 76)
        x, z = math.sin(a) * rad, math.cos(a) * rad
        if abs(x) < 20 and z > 40:
            continue
        bog("marsh_islet_%s" % "ab"[i % 2], x, -0.9, z, r.uniform(0, 360), r.uniform(0.8, 1.15))
        for _ in range(3):
            put(r.choice(("out_willow_far", "out_willow_far", "out_willow_b", "out_dead_b")),
                x + r.uniform(-8, 8), 0.3, z + r.uniform(-8, 8), r.uniform(0, 360), r.uniform(0.9, 1.45))
    for i in range(34):
        a = r.uniform(0, math.tau)
        rad = r.uniform(46, 100)
        x, z = math.sin(a) * rad, math.cos(a) * rad
        if (abs(x) < 16 and z > 30) or (x > 18 and 25 < z < 75 and x < 45):
            continue
        put(r.choice(("out_willow_far", "out_willow_far", "out_dead_b")), x, -0.2, z, r.uniform(0, 360),
            r.uniform(0.8, 1.6))
    # La palude lontana: ontani a cerchi, sempre più alti e velati.
    data["trees"] = []
    for count, near, far in ((60, 92, 120), (70, 122, 165), (40, 170, 215)):
        for i in range(count):
            a = math.tau * (i + r.uniform(-0.4, 0.4)) / count
            rad = r.uniform(near, far)
            data["trees"].append([r.choice(("tree_alder_a", "tree_alder_b", "tree_alder_tall_a", "tree_alder_high_a",
                                            "tree_alder_lean_a")),
                                  round(math.sin(a) * rad, 1), -0.4, round(math.cos(a) * rad, 1),
                                  round(r.uniform(0, 360)), round(r.uniform(1.0, 1.9), 2)])
    # Tife a ciuffi attorno alla roccia, lungo la salita, sotto gli alberi.
    reeds = data["reeds"] = []

    def clump(x, z, spread, n, size, y=0.0):
        for _ in range(n):
            px, pz = x + r.gauss(0, spread), z + r.gauss(0, spread)
            if not (-25 < px < 25 and -19 < pz < 17.5) and not (abs(px) < 3.4 and 14 < pz < 58) \
                    and not (9 < px < 28 and 19 < pz < 34):
                reeds.append([round(px, 2), y, round(pz, 2), round(r.uniform(0, 360)),
                              round(size * r.uniform(0.7, 1.25), 2)])

    for x, z in ((-7, 21), (-12, 22), (-19, 19), (-5.5, 29), (-4.8, 38), (-5.5, 45), (5.0, 33), (5.6, 41),
                 (4.8, 20), (-24, 14), (-27, -6), (-22, -17), (24, -12), (26, 2), (28, 13), (8, 38),
                 (-8, 58), (8, 57), (31, 28), (-16, 30), (18, -22), (-8, -22), (12, 46)):
        clump(x, z, 1.5, 15, 1.0)
    for i in range(46):
        a = r.uniform(0, math.tau)
        rad = r.uniform(28, 68)
        clump(math.sin(a) * rad, math.cos(a) * rad, 2.0, 10, 1.15)
    for x, z in ((-28.0, 19.0), (34.0, 12.0), (-37.0, 33.0), (38.0, 33.0), (-19.0, 45.0), (10.0, -30.0)):
        bog("marsh_reed_bed", x, 0.0, z, r.uniform(0, 360), r.uniform(0.8, 1.0))
    # Ninfee, pali vecchi, ceppi, legni alla deriva.
    pads = 0
    while pads < 90:
        a, rad = r.uniform(0, math.tau), r.uniform(8, 62)
        x, z = math.sin(a) * rad, math.cos(a) * rad + 8
        if free(x, z, 1.5):
            bog("marsh_lily_pads", x, 0.03, z, r.uniform(0, 360), r.uniform(0.55, 1.15))
            pads += 1
    for piece, x, z, yaw, size in (
            ("marsh_old_posts", -9.0, 34.0, 20, 1.0), ("marsh_old_posts", 30.0, 22.0, 100, 1.1),
            ("marsh_mooring_post", 27.5, 33.0, 0, 1.0), ("marsh_mooring_post", 20.0, 33.5, 90, 0.9),
            ("marsh_mooring_post", 29.5, 25.0, 200, 1.1), ("marsh_marker_stakes", 9.0, 50.0, 10, 1.0),
            ("marsh_marker_stakes", -10.0, 47.0, 70, 1.0), ("marsh_snag", -18.0, 24.0, 0, 1.1),
            ("marsh_snag", 33.0, 50.0, 130, 1.2), ("marsh_snag", -33.0, -22.0, 60, 1.5),
            ("marsh_stump_hollow", -23.0, 27.0, 50, 1.0), ("marsh_wreck_a", -36.0, 16.0, 70, 0.8),
            ("marsh_mooring_cluster", -8.0, 56.0, 90, 0.8)):
        bog(piece, x, 0.0, z, yaw, size)
    data["mist"] = []
    for ring, count in ((34, 16), (55, 24), (82, 30), (112, 30)):
        for i in range(count):
            a = math.tau * (i + r.uniform(-0.3, 0.3)) / count
            x, z = math.sin(a) * ring, math.cos(a) * ring
            if not (abs(x) < 24 and z > 0 and ring < 70):
                data["mist"].append([round(x, 1), -0.4, round(z, 1)])
    # Vedute: le stesse delle tavole 322 e 323, poi i dettagli.
    data["views"] = {
        "tavola_322": [[24, 8.5, 56], [1.0, 13.5, 4], 55],
        "fronte": [[1, 13, 72], [0, 14.5, 0], 50],
        "lato_est": [[70, 17, 20], [0, 13, 0], 50],
        "retro": [[-8, 11, -68], [0, 14, 0], 50],
        "cortile": [[14, 50, 44], [0, 8, -1], 48],
        "porta": [[4.5, 11.0, 31], [0, 13.2, 16], 55],
        "molo": [[29, 5.5, 41], [13, 3.0, 21], 50],
        "ruota": [[-37, 4.0, 13], [-22, 2.5, 1], 55],
        "salita": [[1.0, 4.2, 58], [-0.5, 10, 20], 62],
        "scoglio": [[-20, 4.0, 31], [-10, 5.5, 14], 55],
    }
    data["spawn"] = [0.0, 1.2, 55.0]
    data["spawn_yaw_deg"] = 0.0
    return data


def write(path):
    with open(path, "w", encoding="utf-8") as out:
        text = json.dumps(layout(), separators=(", ", ": "))
        out.write(text.replace("]], ", "]],\n").replace("}, ", "},\n") + "\n")
    print("layout", path)
