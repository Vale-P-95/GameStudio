"""Floe, secondo giro sulla tavola 10 (`10-floe-costa.jpg`): il campo raccolto. Lo chiama gen_layout.py per ultimo, dopo campo.py.

Nella tavola si contano le cose: quattro tende grandi ad arco, la sala di costole di tre quarti, la casa di zolle bassa accanto al fuoco,
due stenditoi, una slitta; il resto e' neve pulita fino alla riva e alla rupe. Quindi qui:
- le case si stringono attorno al fuoco e le tende crescono a misura di porta;
- ogni lavoro ha un posto solo: pelli davanti alla casa di zolle, cucina e tavolo dietro di lei verso la bottega, kayak e taglio del ghiaccio
  al riparo della tenda di chi li fa, legna e dispensa accanto alla ghiacciaia;
- il vecchio campo a nord sulla banchisa sale sul ripiano dell'orlo, dietro lo sperone: dal campo non si vede piu' una fila di tende.
Telecamera: occhio (-4.4; 8.8 dal suolo; 65), verso (-4.4; 13.1; 5), fov 50. I giri della gente sono in floe_people.json.
"""
import math

import numpy as np

# ---- case: (pezzo, posto di prima) -> posto, rotazione, scala. I cumuli attorno e la luce della porta seguono la casa
HOMES = [
    (("tent_a", -13.0, 31.0), (-12.0, 28.0, 58.0, 1.18)),
    (("tent_b", -16.44, 18.68), (-18.4, 17.0, 50.0, 1.18)),
    (("tent_a", -14.2, 11.0), (-14.0, 6.0, 36.0, 1.2)),
    (("tent_b", -8.61, 4.6), (-9.4, -2.5, 34.0, 1.2)),
    (("bone_hall", -0.87, 21.0), (-2.2, 16.4, 32.0, 1.2)),
    (("sod_house", 13.6, 27.0), (9.4, 27.8, -38.0, 1.2)),
    (("hull_shed", 21.58, 16.28), (24.9, 15.9, -67.8, 1.0)),
    # il campo a nord: quattro tende attorno a un fuoco, sul ripiano dell'orlo
    (("tent_b", -25.0, -33.0), (12.0, -34.6, 143.0, 1.0)),
    (("tent_a", -16.0, -40.5), (18.8, -36.2, 196.0, 1.0)),
    (("tent_a", -30.5, -46.0), (24.6, -41.0, 265.0, 1.0)),
    (("tent_b", -19.5, -52.5), (22.6, -47.4, 317.0, 1.0)),
]
GONE_HOMES = [("tent_b", -2.85, 9.24), ("tent_a", -10.8, -31.0)]          # la quinta tenda dietro la sala e la quinta del campo a nord
DOOR = dict(tent_a=2.7, tent_b=2.7, bone_hall=5.5, sod_house=2.9, hull_shed=1.0)      # dalla casa alla luce della porta (m del modello)
FIRE = (-1.5, 33.8)
MOVE = [  # pezzo, x e z di prima -> x, z, rotazione
    (("fire_ring", 2.14, 35.0), (*FIRE, 0)),
    # due stenditoi soli, uno per lato del fuoco
    (("fish_rack", -6.12, 36.28), (-6.3, 34.8, 52)), (("fish_rack", 5.0, 28.9), (1.6, 30.6, -67)),
    (("travel_sled", 0.2, 43.4), (0.9, 41.4, 186)), (("log_bundle", -9.5, 35.8), (0.2, 38.2, 20)), (("bone_bundle", -6.6, 34.2), (18.4, 26.0, -30)),
    (("supplies", -12.82, 21.72), (-15.4, 23.8, 200)), (("supplies", -10.24, 8.92), (-19.9, 20.4, 320)), (("sled", -10.63, 35.79), (-9.4, 18.2, -46)),
    (("hide_lantern", 1.9, 28.2), (2.7, 22.8, 13)), (("drum", 6.6, 23.5), (-5.0, 25.0, 20)),
    # le pelli davanti alla casa di zolle: staccionata, telaio, cavalletto (floe_people.json)
    (("pelt_rail", 1.52, 2.89), (7.5, 34.9, -12)), (("hide_rack", -10.42, 24.28), (9.1, 37.2, 20)), (("ice_lantern", 2.85, 39.56), (6.1, 33.0, 208.6)),
    # la cucina: calderone, stufa e tavolo, fra la casa di zolle e la bottega
    (("cook_tripod", -2.56, 38.0), (12.3, 36.6, 90)), (("buckets", -3.9, 40.6), (11.0, 39.2, 60)), (("stove", 4.81, 32.73), (12.9, 32.6, 250)),
    (("low_table", 8.6, 39.9), (9.9, 41.6, 270)), (("log_seat", 10.0, 41.9), (8.7, 41.8, 85)), (("stool", 8.6, 41.9), (10.1, 43.2, 20)),
    # legna e dispensa fra la casa di zolle e la ghiacciaia
    (("log_pile", 19.3, 28.0), (15.4, 28.6, 95)), (("larder", -6.41, 31.92), (20.4, 27.6, -8)), (("sacks", 17.6, 24.6), (17.4, 30.6, None)),
    # accanto alla sala: lance, arpioni e legna, tre mucchi
    (("spear_rack", 6.3, 17.7), (11.6, 16.0, 103)), (("harpoon_stand", 6.85, 20.05), (8.8, 16.9, 103)), (("log_pile", 6.3, 14.2), (12.2, 12.6, 110)),
    (("harpoon_stand", 15.56, 13.24), (19.4, 20.9, -60)), (("brazier", 7.82, 24.2), (17.2, 22.6, 0)),
    # il cantiere dei kayak al riparo della seconda tenda
    (("kayak", -20.48, 25.52), (-18.3, 12.4, 150)), (("windbreak_300", -20.74, 13.08), (-21.7, 13.08, 96)), (("windbreak_300", -20.99, 10.68), (-21.95, 10.68, 96)),
    (("gear_rack", -22.1, 11.9), (28.8, 11.2, 10)), (("log_bundle", -19.3, 14.9), (-21.2, 16.0, 60)),
    (("net_rail", 9.82, 62.41), (-22.5, 25.4, 75)),                       # le reti si rammendano ai piedi del pontile
    (("snowshoes", -6.6, 13.6), (-12.8, 9.7, 10)),
    # l'ingresso: il braciere grande segna l'arrivo dalla strada del ghiaccio
    (("great_brazier", 2.81, 31.81), (13.6, 54.4, 349.9)),
    # campo a nord
    (("fire_ring", -23.5, -42.5), (17.2, -41.6, 40)), (("fish_rack", -27.5, -39.0), (14.2, -38.2, 60)), (("hide_rack", -30.6, -39.4), (22.1, -37.4, 20)),
    (("harpoon_stand", -16.6, -36.4), (15.7, -35.6, 200)), (("log_pile", -28.4, -50.6), (21.4, -43.6, 30)), (("sled", -13.4, -47.4), (18.4, -46.6, 40)),
    (("supplies", -29.6, -40.8), (26.0, -44.4, 220)), (("low_table", -16.51, -34.34), (14.0, -42.0, 60)), (("stool", -17.54, -35.09), (13.2, -41.2, 0)),
    (("stool", -17.45, -33.45), (14.8, -43.0, 0)), (("ice_lantern", -14.67, -45.63), (20.6, -39.6, 0)), (("sled_chest", -8.38, -35.58), (15.6, -33.4, 10)),
]
REMOVE = [("brazier", -2.68, 31.8), ("fish_rack", -8.4, 39.5), ("kayak", 14.7, 10.04), ("supplies", 13.0, 1.6), ("stool", 7.6, 38.6), ("sled", 12.63, 14.68), ("supplies", -13.5, -36.0), ("sacks", -14.92, -29.42), ("buckets", -12.11, -41.71), ("pack_sled", -28.6, -35.92),
          ("backpack", -34.18, -51.68), ("ice_niche", -23.77, -36.8), ("oil_lamp", -26.87, -43.62), ("drying_stand", -14.18, -51.03), ("drying_stand", -10.75, 18.8),
          ("small_tent", -13.55, -24.05), ("cape_rack", -15.16, -16.08), ("patch_screen", -18.39, -28.4), ("flag_marker", -16.97, -17.66), ("leanto", -10.09, -58.0),
          ("snow_rock_a", 1.7, 50.8), ("snow_rock_b", 0.1, 51.6), ("ice_plate_a", -1.6, 52.6)]
# primo piano a ponente della strada, come nella tavola: due affioramenti bruni, massi con l'erba secca, blocchi di ghiaccio
ADD = [("outcrop_a", 1.7, 52.0, 78, 1.0), ("outcrop_b", 1.9, 46.6, 250, 0.9), ("boulders_grass", -0.9, 48.4, 20, 0.7), ("ice_blocks", -1.4, 44.8, 25, 0.8),
       ("fire_seats_a", -4.0, 35.2, 119, 1.0), ("fire_seats_b", 1.4, 35.7, 237, 1.0), ("fire_seats_a", -1.9, 30.6, 7, 0.9),     # attorno al fuoco: il lato basso guarda la brace
       ("snow_drift", 9.0, 33.0, 0, 0.5)]                                 # il cumulo che il legnaiolo spala davanti alla casa di zolle
CLEAN = [(-36, -62, 2.5, 26)]                                            # x0, z0, x1, z1: neve pulita fra campo, riva e rupe
LITTER = ("floe", "wood", "flora", "ruins")
WOLF = [[-0.6, 56.0], [-2.3, 50.2], [-3.8, 46.1], [-5.8, 42.1], [-7.9, 38.4], [-9.2, 33.6]]      # le orme che portano al campo

PATHS = dict(
    camp_walk=[(3.86, 43.0), (3.7, 37.0), (4.3, 32.6), (3.9, 28.0), (4.9, 22.8), (7.0, 15.0), (7.3, 7.8), (5.4, 0.3), (0.0, -0.6), (-5.2, -1.6), (-4.0, -3.5)],
    hull_walk=[(5.5, 20.6), (14.0, 18.6), (22.8, 16.9)],
    cave_walk=[(7.15, 12.0), (18, 6), (24, -1), (24, -9)],
    north_shelf=[(-5.2, 30.0), (-9.0, 22.8), (-12.5, 17.0), (-11.0, 10.0), (-11.1, 3.2), (-14.5, 0.0), (-17, -4)],                   # poi come prima
    jetty_walk=[(-5.2, 30.6), (-8.2, 32.6), (-12.5, 32.4), (-17.0, 28.4), (-21.0, 22.4), (-23.6, 19.6)],                            # poi il pontile
)
WARM, LANTERN = "#FFB060", "#FFB45C"
LAMPS = [(((2.14, 35.0)), FIRE), ((7.82, 24.2), (17.2, 22.6)), ((-2.68, 31.8), None), ((0.17, 9.94), None), ((-13.52, -32.48), None), ((2.85, 39.56), (6.1, 33.0)), ((1.9, 28.2), (2.7, 22.8)),
         ((-23.5, -42.5), (17.2, -41.6))]                               # le luci sciolte: vale anche per fuochi e fumi
DOORS = [(0.79, 28.09), (11.24, 29.72), (-9.92, 30.68), (-14.24, 20.87), (-12.2, 13.37), (-6.49, 6.86), (-23.34, -35.62), (-18.72, -41.99), (-27.6, -44.9), (-20.72, -49.65), (20.65, 16.66)]
PADS = [(12.0, -34.6, 3.6), (18.8, -36.2, 3.6), (24.6, -41.0, 3.6), (22.6, -47.4, 3.6), (17.2, -41.6, 3.4), (14.0, -38.4, 2.4)]          # il campo a nord sta in piano


def near(a, b, reach=0.4):
    return math.hypot(a[0] - b[0], a[1] - b[1]) < reach


def carve(X, Z, h):
    """Spiana la neve sotto le tende del campo a nord."""
    from rupe import ss
    out = h.copy()
    for x, z, r in PADS:
        d = np.hypot(X - x, Z - z)
        level = float(h[d < r * 0.7].mean())
        k = ss(r + 2.6, r, d)
        out = out * (1 - k) + level * k
    return out.astype(np.float32)


def turned(p, old, new):
    """Un punto fermo rispetto alla casa di prima (x, z, giro, scala), portato con lei nel posto nuovo."""
    a, b, k = math.radians(old[2]), math.radians(new[2]), new[3] / old[3]
    dx, dz = p[0] - old[0], p[1] - old[1]
    u, v = (dx * math.cos(a) - dz * math.sin(a)) * k, (dx * math.sin(a) + dz * math.cos(a)) * k
    return round(new[0] + u * math.cos(b) + v * math.sin(b), 2), round(new[1] - u * math.sin(b) + v * math.cos(b), 2)


def beaten(pts, r):
    return [[round(a[0] + (b[0] - a[0]) * i / n, 2), round(a[1] + (b[1] - a[1]) * i / n, 2), r] for a, b in zip(pts, pts[1:]) for n in [max(1, round(math.dist(a, b) / 1.6))] for i in range(n + 1)]


def dress(data, h):
    from crevasse import height
    items = data["objects"]

    def take(kind, x, z):
        found = [o for o in items if o["k"] == "floe_" + kind and near((o["x"], o["z"]), (x, z), 0.35)]
        if not found:
            raise SystemExit(f"tavola: {kind} vicino a ({x}, {z}) non c'e'")
        return found[0]

    def settle(o):
        if "y" in o:
            o["y"] = round(height(h, o["x"], o["z"]) + 0.02, 2)

    homes = [(take(*key), new) for key, new in HOMES]
    gone = [take(*key) for key in GONE_HOMES]
    moved = [(take(*key), new) for key, new in MOVE]
    for spot in REMOVE:
        items.remove(take(*spot))
    # i cumuli seguono la casa piu' vicina; davanti alla porta niente neve
    drifts = [o for o in items if o["k"] == "floe_snow_drift" and o["zone"] == "home"]
    olds = [(o["x"], o["z"], o["yaw"], o.get("s", 1.0)) for o, _ in homes]
    doors = []
    for (o, new) in homes:
        a, d = math.radians(new[2]), DOOR[o["k"][5:]] * new[3]
        doors.append((round(new[0] + math.sin(a) * d, 2), round(new[1] + math.cos(a) * d, 2)))
    for d in drifts:
        spot = [(math.hypot(d["x"] - o["x"], d["z"] - o["z"]), i) for i, (o, _) in enumerate(homes)] + [(math.hypot(d["x"] - o["x"], d["z"] - o["z"]), -1) for o in gone]
        away, i = min(spot)
        if away > 7.4:
            continue
        if i < 0:
            items.remove(d)
            continue
        d["x"], d["z"] = turned((d["x"], d["z"]), olds[i], homes[i][1])
        settle(d)
        if near((d["x"], d["z"]), doors[i], 2.6):
            items.remove(d)
    for o in gone:
        items.remove(o)
    for o, (x, z, yaw, s) in homes:
        o.update(x=x, z=z, yaw=yaw, s=s)
        settle(o)
    for o, (x, z, yaw) in moved:
        o.update(x=x, z=z)
        if yaw is not None:
            o["yaw"] = float(yaw)
        settle(o)
    for kind, x, z, yaw, s in ADD:
        items.append(dict(k="floe_" + kind, x=x, z=z, yaw=float(yaw), zone="camp", y=round(height(h, x, z) - 0.05 * s, 2), s=s))

    # neve pulita: via sassi, lastre e cespugli sparsi fra il campo, la riva e la rupe, e quel che finirebbe sotto le case
    def litter(o):
        if o["zone"] not in LITTER:
            return False
        if any(x0 < o["x"] < x1 and z0 < o["z"] < z1 for x0, z0, x1, z1 in CLEAN):
            return True
        return any(near((o["x"], o["z"]), new[:2], 4.6) for _, new in homes) or any(near((o["x"], o["z"]), new[:2], 1.8) for _, new in moved)

    before = len(items)
    data["objects"] = items = [o for o in items if not litter(o)]
    print("tavola: tolti", before - len(items), "pezzi sparsi")

    # luci, fuochi e fumi
    for key in ("lamps", "fires", "smokes"):
        kept = []
        for q in data[key]:
            to = [new for old, new in LAMPS if near(q, old, 0.15)]
            if to and to[0] is None:
                continue
            if to:
                q[:2] = to[0]
            kept.append(q)
        data[key] = kept
    for lamp in data["lamps"]:
        for old, new in zip(DOORS, (doors[i] for i in (4, 5, 0, 1, 2, 3, 7, 8, 9, 10, 6))):
            if near(lamp, old, 0.1):
                lamp[:2] = new
    move_fire = {(4.74, 32.85): (12.8, 32.6), (2.81, 31.81): (13.6, 54.4)}
    for q in data["fires"]:
        if near(q, FIRE, 0.1):
            q[3] = 1.5                                                    # il falo' e' la cosa piu' calda della tavola
        for old, new in move_fire.items():
            if near(q, old, 0.1):
                q[:2] = new
    hall, sod = HOMES[4][1], HOMES[5][1]
    for q in data["smokes"]:
        if near(q, (-0.87, 22.04), 0.1):
            q[:3] = [round(hall[0] + 0.5, 2), round(hall[1] + 0.8, 2), 4.7]
        elif near(q, (13.6, 26.6), 0.1):
            q[:3] = [sod[0], round(sod[1] - 0.4, 2), 3.0]
        elif near(q, (-13.0, 31.0), 0.1):
            q[:3] = [*HOMES[0][1][:2], 4.1]
        elif near(q, (-16.0, -40.5), 0.1):
            q[:3] = [*HOMES[8][1][:2], 3.3]

    _roads(data, h, doors)


def _roads(data, h, doors):
    """Sentieri, orme e neve battuta attorno alle case nuove."""
    from crevasse import height
    from rupe import walk
    paths = data["paths"]
    for key, pts in PATHS.items():
        old = paths[key]["pts"]
        rest = dict(north_shelf=lambda: old[3:], jetty_walk=lambda: old[5:]).get(key, lambda: [])()
        paths[key]["pts"] = [list(p) for p in pts] + [list(p) for p in rest]
        paths[key]["length_m"] = walk(h, paths[key]["pts"])[0]
    for leg in data["critical_path"]:
        if str(leg["leg"]) == "3":
            leg["pts"] = [list(p) for key in ("camp_walk", "bluff_stairs", "rim") for p in paths[key]["pts"]]
            leg["length_m"] = walk(h, leg["pts"])[0]
    data["critical_path_total_m"] = sum(leg["length_m"] for leg in data["critical_path"])

    camp = lambda p: -21.5 < p[0] < 15 and -14 < p[1] < 41
    shift = lambda pts, off: [[round(x + off, 2), z] for x, z in pts]
    tracks = [t for t in data["tracks"] if t["kind"] != "boots" or not any(camp(p) for p in t["pts"][1:]) or t["pts"][0][1] > 80]
    for t in tracks:                                                      # dalla strada del ghiaccio al fuoco
        if t["kind"] == "boots" and t["pts"][0][1] > 80:
            t["pts"][-1] = [round(t["pts"][-1][0] - 0.6, 2), 37.4]
        if t["kind"] == "sled" and near(t["pts"][-1], (1.9, 44.6), 0.1):
            t["pts"][-2:] = [[4.4, 49.0], [3.9, 43.2]]
        if t["kind"] == "boots" and near(t["pts"][-1], (-22.8, 4.6), 0.1):
            t["pts"] = [[-24.6, 16.6], [-24.5, 13.8], [-24.4, 6.4], [-23.4, 4.8]]
    hall, sod, first, second, third, fourth = (doors[i] for i in (4, 5, 0, 1, 2, 3))
    walk_in = [[3.3, 37.4], [3.9, 32.6], [3.5, 28.0], [4.5, 22.8], [6.6, 15.0], [6.9, 7.8], [5.0, 0.4], [0.0, -0.4], [-3.4, -1.6]]
    lines = [walk_in, shift(walk_in, 0.75), [[0.2, 31.6], [0.6, 26.4], list(hall)], [[0.8, 31.8], [1.3, 26.6], [hall[0] + 0.7, hall[1] + 0.2]],
             [list(sod), [4.6, 32.4], [1.2, 34.0]], [[-3.8, 32.4], [-6.6, 30.6], list(first)], [[-3.9, 31.2], [-9.0, 24.2], [-12.6, 20.2], list(second)],
             [[-3.6, 30.4], [-8.4, 22.6], [-12.4, 16.6], list(third)], [[-11.0, 10.4], [-10.0, 5.0], list(fourth)], [[7.6, 11.8], [18.0, 5.6], [24.0, -2.0]], [[6.0, 20.4], [14.0, 18.2], [22.4, 16.6]],
             [[-24.6, 18.9], [-21.0, 22.8], [-17.0, 28.8], [-12.4, 32.9], [-7.4, 32.8], [-3.9, 33.0]], [[-24.8, 19.5], [-21.6, 22.8], [-17.6, 29.0], [-12.8, 33.5], [-7.4, 33.4]],
             [[-22.6, 3.6], [-18.6, 2.6], [-15.0, 1.2], [-12.0, 3.0]], [[4.6, 41.4], [8.0, 38.9], [11.2, 37.6]], [[11.8, 34.4], [13.8, 31.8], [18.6, 31.4]],
             [[-15.5, -5.0], [-19.0, -14.0], [-22.0, -22.0], [-20.6, -36.0]]]
    data["tracks"] = tracks + [dict(kind="boots", pts=p) for p in lines] + [dict(kind="wolf", pts=WOLF)]

    old_home = [(2.14, 35.0), (-0.87, 21.0), (13.6, 27.0), (-13.0, 31.0), (-16.44, 18.68), (-14.2, 11.0), (-8.61, 4.6), (-2.85, 9.24), (-25.0, -33.0), (-16.0, -40.5), (-30.5, -46.0), (-10.8, -31.0), (-23.5, -42.5),
                (21.58, 16.28), (13.9, 37.0)]
    keep = [t for t in data["trodden"] if not any(near(t, p, 0.1) for p in old_home) and not (camp(t) and t[2] < 3 and t[1] > 5)]
    keep += [[*FIRE, 5.0], [12.4, 37.4, 5.0], [8.4, 37.4, 3.0], [17.2, -41.6, 6.0], [-18.6, 11.6, 3.0]] + [[*d, 2.2] for d in doors]
    for line, r in ((walk_in, 1.5), (lines[2], 1.2), (lines[4], 1.2), (lines[11], 1.2), (lines[14], 1.5), (lines[7], 1.1), (lines[15], 1.4)):
        keep += beaten(line, r)
    data["trodden"] = keep
    for p in data["pois"]:
        if p["id"] == "I04":
            p.update(x=3.3, z=24.2, y=round(height(h, 3.3, 24.2), 2))    # davanti alla sala, lontano da chi lavora

