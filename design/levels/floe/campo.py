"""Floe: il campo ricomposto sulla tavola 10 (`assets/art/concept/environments/10-floe-costa.jpg`), a pezzi gia' posati.

Dal punto di vista della tavola il primo piano e' neve aperta con le orme del lupo, poi stenditoi, fuoco e slitta grande; dietro, la sala
di costole piu' alta di tutto e la casa di zolle accanto. Quindi: la sala cresce, la casa di zolle si avvicina, e cio' che ingombrava il
primo piano va dove serve davvero: la vendita all'ingresso della strada del ghiaccio, le slitte da riparare davanti alla loro bottega.
gen_layout.py lo chiama per ultimo: il caso della terra non si sposta. Telecamera: occhio (-4.4; 8.8 dal suolo; 65), verso (-4.4; 13.1; 5), fov 50.
"""
import math

HALL = (-0.87, 21.0, 1.3)                               # sala di costole: posto e scala, come la ghiacciaia e l'avamposto
SOD = (-4.45, -0.4)                                      # di quanto si sposta la casa di zolle con cio' che le sta attorno
SOD_GROUP = (18.05, 27.4, 5.6)
REMOVE = [("supplies", 5.2, 25.2), ("supplies", -5.35, 41.8), ("supplies", 0.9, 55.6), ("sled", -1.9, 52.2), ("fish_rack", -9.4, 45.3), ("buckets", -11.47, 52.09),
          ("ice_lantern", -7.59, 50.2), ("ice_lantern", -5.75, 22.86), ("knives", -7.2, 46.2)]
MOVE = [  # pezzo, x e z di prima -> x, z, yaw
    # la vendita del pesce e delle pelli, all'ingresso del campo: la strada del ghiaccio le passa davanti
    (("stall", -7.76, 53.2), (12.4, 58.6, -84)), (("pelts", -2.3, 55.6), (12.6, 62.2, -60)), (("sled_chest", -9.85, 49.95), (15.0, 57.0, 200)),
    (("hide_lantern", -4.21, 60.02), (10.6, 56.2, 0)), (("pack_sled", -6.12, 59.82), (16.0, 60.6, 160)),
    # finimenti e palo stanno con la slitta da riparare
    (("rope_post", 2.9, 47.4), (8.6, 51.0, 10)), (("harness", 2.2, 45.9), (12.4, 50.6, 40)),
    # la slitta grande e' arrivata al fuoco e si scarica
    (("travel_sled", 0.8, 51.2), (0.2, 43.4, 104)),
    # gli stenditoi dove la gente appende davvero, il calderone dove la cuoca mescola
    (("fish_rack", -8.3, 41.6), (-8.4, 39.5, 0)), (("fish_rack", 9.88, 30.6), (5.0, 28.9, -20)), (("cook_tripod", -1.0, 41.5), (-2.56, 38.0, 90)),
    (("bone_bundle", -9.0, 47.4), (-6.6, 34.2, -30)),
    # attorno alla sala cresciuta
    (("drum", -2.33, 28.92), (6.6, 23.5, 20)), (("spear_rack", 4.35, 18.4), (6.3, 17.7, 103)),
    (("hide_lantern", -4.71, 25.79), (1.9, 28.2, 13)),
    # la catasta della casa di zolle resta contro il suo fianco
    (("log_pile", 12.8, 24.28), (19.3, 28.0, 95)), (("sacks", 13.46, 27.04), (17.6, 24.6, None)), (("drying_stand", 16.69, 22.4), (15.6, 20.9, None)),
]
# quinta di destra: uno scoglio che esce dal ghiaccio, con le sue lastre
ADD = [("snow_rock_a", 1.7, 50.8, 200, 1.0), ("snow_rock_b", 0.1, 51.6, 40, 1.0), ("ice_plate_a", -1.6, 52.6, 20, 0.5)]
TRACKS_GONE = [[-5.0, 59.6], [2.55, 38.93], [1.45, 38.87]]                 # slitta e piste verso il vecchio banco sulla riva (primo punto)
LAMP = {("ice_lantern", -7.59, 50.2): None, ("hide_lantern", -4.21, 60.02): (10.6, 56.2), ("ice_lantern", -5.75, 22.86): None, ("hide_lantern", -4.71, 25.79): (1.9, 28.2)}


def _near(a, b, reach=0.6):
    return math.hypot(a[0] - b[0], a[1] - b[1]) < reach


def _around_hall(x, z):
    """Un punto attorno alla sala, spinto in fuori quanto lei e' cresciuta."""
    return round(HALL[0] + (x - HALL[0]) * HALL[2], 2), round(HALL[1] + (z - HALL[1]) * HALL[2], 2)


def dress(data, h):
    from crevasse import height
    items = data["objects"]

    def take(kind, x, z):
        found = [o for o in items if o["k"] == "floe_" + kind and _near((o["x"], o["z"]), (x, z), 0.4)]
        if not found:
            raise SystemExit(f"campo: {kind} vicino a ({x}, {z}) non c'e'")
        return found[0]

    for spot in REMOVE:
        items.remove(take(*spot))
    moved = [(take(*key), new) for key, new in MOVE]
    done = {id(o) for o, _ in moved}
    for o in items:
        if id(o) in done or o["zone"] != "home":
            continue
        if _near((o["x"], o["z"]), SOD_GROUP, SOD_GROUP[2]):
            o.update(x=round(o["x"] + SOD[0], 2), z=round(o["z"] + SOD[1], 2))
        elif o["k"] == "floe_bone_hall" and _near((o["x"], o["z"]), HALL):
            o["s"] = HALL[2]
        elif "drift" in o["k"] and _near((o["x"], o["z"]), HALL, 6.6):
            o["x"], o["z"] = _around_hall(o["x"], o["z"])
        else:
            continue
        o["y"] = round(height(h, o["x"], o["z"]) + 0.03, 2) if "drift" not in o["k"] else round(height(h, o["x"], o["z"]), 2)
    for o, (x, z, yaw) in moved:
        o.update(x=x, z=z)
        if yaw is not None:
            o["yaw"] = float(yaw)
        if "y" in o:
            o["y"] = round(height(h, x, z), 2)
    for kind, x, z, yaw, s in ADD:
        items.append(dict(k="floe_" + kind, x=x, z=z, yaw=float(yaw), zone="camp", y=round(height(h, x, z) - 0.05 * s, 2), s=s))

    # le luci seguono i pezzi e le porte
    sod_door = (15.69, 30.12)
    lamps = []
    for lamp in data["lamps"]:
        gone = [new for (_, x, z), new in LAMP.items() if _near(lamp, (x, z), 0.2)]
        if gone:
            if gone[0] is None:
                continue
            lamp[:2] = gone[0]
        elif _near(lamp, sod_door, 0.2):
            lamp[:2] = [round(lamp[0] + SOD[0], 2), round(lamp[1] + SOD[1], 2)]
        elif _near(lamp, (0.41, 26.45), 0.2):
            lamp[:2] = _around_hall(*lamp[:2])
            lamp[2] = 2.0
        lamps.append(lamp)
    data["lamps"] = lamps
    for smoke in data["smokes"]:
        if _near(smoke, (18.05, 27.0)):
            smoke[:2] = [round(smoke[0] + SOD[0], 2), round(smoke[1] + SOD[1], 2)]
        elif _near(smoke, (-0.87, 21.8)):
            smoke[1:3] = [round(HALL[1] + 0.8 * HALL[2], 2), 5.0]

    # piste: niente via vai nel primo piano, solo il lupo; dal banco si va al fuoco per la strada
    data["tracks"] = [t for t in data["tracks"] if not any(_near(t["pts"][0], p, 0.1) for p in TRACKS_GONE)]
    for t in data["tracks"]:
        if t["kind"] == "sled" and _near(t["pts"][-1], (2.0, 53.6), 0.1):
            t["pts"][-1] = [4.0, 50.0]
            t["pts"].append([1.9, 44.6])
        if _near(t["pts"][-1], (15.01, 30.81), 0.1) or _near(t["pts"][-1], (15.79, 31.59), 0.1):       # la porta della casa di zolle
            t["pts"][-2:] = [[round(t["pts"][-1][0] - 4.4, 2), round(t["pts"][-1][1] - 0.6, 2)]]
    data["tracks"].append(dict(kind="boots", pts=[[7.4, 61.4], [9.2, 59.8], [10.6, 58.8]]))
    data["trodden"] = [t for t in data["trodden"] if not (-6.5 < t[0] < 2.2 and 41.0 < t[1] < 51.0)]
    for t in data["trodden"]:
        if _near(t, (18.05, 27.4), 0.2):
            t[:2] = [round(t[0] + SOD[0], 2), round(t[1] + SOD[1], 2)]
    data["trodden"].append([10.4, 58.8, 2.2])
