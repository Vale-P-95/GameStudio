"""Luoghi d'insieme di Hollow Plains: Piazza e Cortile (Villaggio Abitato), Fattoria (Villaggio Vuoto), Borgo.

Modulo di gen_layout.py. Ogni luogo segue la sua tavola in assets/art/concept/environments/hollow-plains-insieme-*.jpg:
facciate vicine che chiudono lo spazio, dislivelli tenuti da muri, orti e alberi dietro, un punto di riferimento.
Coordinate del mondo in metri (X est, Z sud); yaw = direzione del fronte (0 = sud, 90 = est). Gli edifici sono i pezzi
del kit Blender; FOOT viene dalle loro scatole di collisione.
"""
import math
import random

import gen_borgo as borgo

# ingombro dei muri di ogni edificio: x0, z0, x1, z1 (m, fronte +Z)
FOOT = dict(
    apiary=(-4.26, -4.28, 4.26, 1.15), barn=(-4.55, -2.62, 4.55, 2.71), dovecote=(-1.9, -1.9, 1.9, 1.9),
    elders_hall=(-4.52, -2.82, 4.52, 4.85), granary=(-2.8, -2.0, 2.8, 2.52), house_a=(-3.71, -2.62, 3.71, 2.72),
    house_aframe=(-2.55, -2.7, 2.55, 3.0), house_b=(-3.55, -2.62, 3.55, 2.71), house_bridge=(-4.35, -1.6, 4.35, 1.6),
    house_courtyard=(-3.7, -3.6, 3.7, 3.5), house_hill=(-4.2, -2.4, 4.2, 1.85), house_long=(-4.55, -2.62, 4.71, 2.72),
    house_stepped=(-3.4, -3.2, 3.35, 2.6), house_thatch=(-3.55, -2.62, 3.71, 2.72), house_tower=(-2.1, -2.1, 3.0, 2.24),
    house_twin=(-2.3, -2.3, 4.9, 2.3), house_wavy=(-4.3, -2.55, 4.3, 2.05), house_burrow=(-4.1, -2.0, 4.4, 2.1), inn=(-3.6, -2.85, 4.82, 3.73),
    market_hall=(-3.18, -3.18, 3.18, 3.18), castle_keep=(-7.4, -7.4, 8.4, 8.2), ruined_tower=(-2.45, -2.45, 2.45, 2.45), shop_bakery=(-2.6, -2.55, 3.75, 2.95),
    shop_cartwright=(-3.57, -2.27, 3.57, 2.27), shop_dyer=(-2.05, -2.05, 2.8, 3.2), shop_herbalist=(-2.2, -2.2, 3.4, 2.2),
    shop_potter=(-3.35, -1.95, 3.9, 3.3), shop_smithy=(-3.85, -2.15, 3.1, 2.15), washhouse=(-3.3, -2.2, 3.3, 2.2),
    windmill_stone=(-3.0, -3.0, 3.0, 3.0), windmill_wood=(-1.6, -4.66, 1.6, 1.8), house_ruin=(-3.12, -2.12, 3.12, 2.12),
    stables=(-5.3, -2.0, 5.5, 2.9), cooperage=(-4.5, -3.6, 5.3, 4.65), bell_tower=(-1.95, -3.05, 3.15, 2.9), joinery=(-4.75, -2.45, 4.75, 3.5),
    tithe_barn=(-6.4, -3.4, 8.8, 5.45), remembrance_house=(-2.9, -2.9, 2.9, 3.1), poultry_yard=(-3.15, -1.66, 3.76, 3.05), gatehouse=(-7.0, -2.15, 7.55, 2.15),
)
for _k in "abcdef":                         # case a schiera: larghezza esatta, fianchi piatti
    FOOT.update({"row_house_%dx%d_%s" % (w, f, _k): (-w / 2, -2.5, w / 2, 2.5) for w in (4, 6) for f in (1, 2)})
# case in cui si entra: più grandi, perché dentro Wren abbia spazio per camminare (stessa scala del guscio in
# tools/blender/hollow_plains_interior_space.py); la facciata resta sul filo della strada
ROOMY = dict(house_hill=1.3, house_twin=1.3, house_courtyard=1.3, house_wavy=1.3, house_aframe=1.4, house_stepped=1.4)
LIVED = (-300, 80)
GATE = (-221.0, 162.3)
EMPTY = (-60, 300)
HILL = borgo.HILL

# strade dentro i luoghi: i tracciati di gen_layout.PATHS finiscono qui
SQUARE_JUNCTION = (-303, 78.4)
EAST_LANE = [SQUARE_JUNCTION, (-291, 78.4), (-277.5, 79.4), (-271.5, 90), (-260, 101)]
WEST_LANE = [SQUARE_JUNCTION, (-311, 78.6), (-319.5, 78), (-327, 77), (-334, 73), (-340, 70.4), (-348.6, 69.2), (-368, 69)]

# gradoni sopra il suolo spianato: poligono e dislivello (m). Il bordo lo tengono i muri di contenimento
TERRACES = [
    dict(id="hall_terrace", poly=[(-300.6, 52), (-285.4, 52), (-285.4, 66), (-300.6, 66)], rise=1.0),
    dict(id="yard_ledge", poly=[(-353, 55), (-324, 55), (-324, 66), (-353, 66)], rise=1.0),
]

# pavimentazioni: lastre (stone) dove il villaggio e' vivo o l'aia e' lastricata; le altre superfici restano terra battuta
PAVED = [
    dict(poly=[(-318, 66.5), (-287, 66.5), (-287, 76.6), (-279, 77), (-279, 82.0), (-287, 82.0), (-287, 85.4), (-318, 85.4)], layer="stone"),
    dict(poly=[(-323, 75.8), (-317, 75.8), (-317, 80.2), (-323, 80.2)], layer="stone"),
    dict(poly=[(-347, 66), (-327.5, 66), (-322, 74), (-322, 82.2), (-347, 82.2)], layer="stone"),
    dict(poly=[(EMPTY[0] + 9.4 * math.sin(i * math.pi / 8), EMPTY[1] + 9.4 * math.cos(i * math.pi / 8)) for i in range(16)], layer="gravel"),
]


# luci calde: x, z, altezza dal suolo, colore, energia, raggio (m)
LAMPS = [
    (-319.5, 78.0, 2.2, "#FFB45E", 1.0, 5.0),                                             # lampione sotto la casa-ponte
    (-303.5, 73.0, 2.9, "#FFB45E", 2.2, 8.0), (-304.0, 82.6, 2.5, "#FFB45E", 1.6, 6.0),    # mercato coperto, portico
    (-292.0, 82.6, 2.5, "#FFB45E", 1.6, 6.0), (-320.0, 76.4, 2.8, "#FFB45E", 1.8, 6.0),    # portico, casa-ponte
]


# fuochi accesi (fiamma, braci, fumo e luce che trema): x, z, altezza dal suolo, scala
FIRES = [(-333.57, 84.59, 1.15, 0.8)]                                                      # il braciere della fucina


def ruts(pts, half=0.75, step=0.5, radius=0.28, strength=0.55):
    """Solchi delle ruote dei carri: due file di chiazze di terra ai lati dell'asse di una strada lastricata."""
    return [[round(x + side * uz * half, 2), round(z - side * ux * half, 2), radius, strength]
            for x, z, ux, uz in along(pts, step) for side in (-1, 1)]


def around(c, deg, r):
    a = math.radians(deg)
    return round(c[0] + r * math.sin(a), 2), round(c[1] + r * math.cos(a), 2)


FLOOR_GAP = 36                                          # l'aia ha un cordolo con due varchi opposti: 36 e 216 gradi
SUNKEN_LANE = [(-34, 385), (-44, 350), (-50, 328), (-54, 315), around(EMPTY, FLOOR_GAP, 11), around(EMPTY, FLOOR_GAP, 5), EMPTY]
FARM_WEST = [EMPTY, around(EMPTY, FLOOR_GAP + 180, 5), around(EMPTY, FLOOR_GAP + 180, 10.6), (-73, 291.4), (-95, 281), (-118, 268)]
KEEP = dict(borgo.KEEP, c=borgo.world(borgo.KEEP["at"]))     # il rialzo del mastio, dietro il cortile
HILL_LANE = [(-350, -280), (-364, -304)] + [borgo.world(p) for p in borgo.LANE[:borgo.LANE_TO_ARCH]]


SUNKEN = dict(pts=SUNKEN_LANE[:3], drop=0.7, half=2.4, bank=2.6)
LANE_UP = [(-57, 311), (-50, 328), (-44, 350), (-34, 385)]     # la stessa via, dall'aia verso l'esterno


def facing(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def along(pts, step, start=0.0):
    """Punti ogni `step` metri lungo una spezzata: x, z, direzione unitaria."""
    out, want, done = [], start, 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        while want <= done + length:
            out.append((a[0] + ux * (want - done), a[1] + uz * (want - done), ux, uz))
            want += step
        done += length
    return out


class Site:
    """Posa di un luogo: edifici con ingombro vero, muri a moduli, arredi."""

    def __init__(self, pl, zone, near_road, **common):
        self.pl, self.zone, self.near_road, self.common = pl, zone, near_road, common

    def house(self, k, x, z, look=None, yaw=0.0, s=1.0, **extra):
        yaw = facing(x, z, *look) if look else yaw
        x0, z0, x1, z1 = (v * s for v in FOOT[k])
        self.pl.put(k, x, z, yaw, max(math.hypot(x0, z0), math.hypot(x1, z1)), self.zone, s)
        self.pl.items[-1].update({**self.common, **extra})

    def put(self, k, x, z, yaw=0.0, r=0.0, s=1.0, **extra):
        self.pl.put(k, x, z, yaw, r, self.zone, s)
        self.pl.items[-1].update(extra)

    def wall(self, pts, kinds=("drystone_a", "drystone_b", "wall_low_straight"), road=2.6, broken=0.0, clear=0.4, faces=0):
        """Muro a moduli di 3 m lungo una spezzata; si apre alle strade e si ferma contro gli edifici."""
        for a, b in zip(pts[:-1], pts[1:]):
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, round(length / 3.0))
            yaw = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + faces
            for i in range(n):
                t = (i + 0.5) / n
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                if self.near_road(x, z) < road + 0.7 or self.inside(x, z, clear):
                    continue
                k = kinds[self.pl.rng.randrange(len(kinds))]
                if self.pl.rng.random() < broken:
                    k = "drystone_broken"
                self.put(k, x, z, yaw)

    def inside(self, x, z, margin):
        return any(gap(i, x, z) < margin for i in self.pl.items if i["k"] in FOOT)


def local(item, x, z):
    a = math.radians(item["yaw"])
    dx, dz = x - item["x"], z - item["z"]
    return dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)


def gap(item, x, z):
    """Distanza di un punto dai muri di un edificio (0 = dentro)."""
    s = item.get("s", 1.0)
    x0, z0, x1, z1 = (v * s for v in FOOT[item["k"]])
    lx, lz = local(item, x, z)
    return math.hypot(max(x0 - lx, 0, lx - x1), max(z0 - lz, 0, lz - z1))


def corners(item):
    s, a = item.get("s", 1.0), math.radians(item["yaw"])
    x0, z0, x1, z1 = (v * s for v in FOOT[item["k"]])
    return [(item["x"] + x * math.cos(a) + z * math.sin(a), item["z"] - x * math.sin(a) + z * math.cos(a))
            for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


# comignoli accesi: bocca della canna nel modulo (x, alto, z), misurata sui modelli. Fumano solo i luoghi abitati:
# nel Villaggio Vuoto i camini sono spenti
CHIMNEYS = dict(
    house_courtyard=(2.6, 5.0, -2.6), house_hill=(2.6, 4.45, -0.2), house_stepped=(-1.2, 7.5, -2.4), house_wavy=(3.0, 4.75, -1.0), house_burrow=(-1.9, 4.5, -0.9), inn=(-3.6, 9.8, -0.2),
    row_house_4x1_a=(1.2, 6.0, -0.8), row_house_4x2_d=(-1.2, 8.3, -0.8), row_house_4x2_f=(-1.2, 8.3, -0.8), row_house_6x2_a=(2.4, 8.3, -0.8),
    row_house_6x2_c=(2.4, 8.3, -0.8), shop_bakery=(1.2, 6.1, -0.8), shop_herbalist=(-1.6, 6.0, -0.8), shop_smithy=(-3.0, 7.5, 0.2),
)
SMOKE_WIDTH = dict(shop_smithy=0.8, shop_bakery=0.7, inn=0.7)


def smokes(items):
    """Comignoli accesi dei luoghi abitati: [x, z, altezza dal suolo, larghezza dello sbuffo]."""
    out = []
    for i in items:
        if i["k"] in CHIMNEYS and i["zone"] in ("lived_village", "nw_hill"):
            (lx, up, lz), s, a = CHIMNEYS[i["k"]], i.get("s", 1.0), math.radians(i["yaw"])
            x, z = i["x"] + (lx * math.cos(a) + lz * math.sin(a)) * s, i["z"] + (lz * math.cos(a) - lx * math.sin(a)) * s
            out.append([round(x, 2), round(z, 2), round(up * s, 2), SMOKE_WIDTH.get(i["k"], 0.5)])
    return out


def house_feet(items, near_road):
    """Piede dei muri di ogni edificio, dietro e sui fianchi (il davanti resta libero), a tratti di circa 1,2 m.
    Si saltano i tratti su una strada o dentro un altro edificio. Il lato esterno e' il +1 dello scatter."""
    houses, out = [i for i in items if i["k"] in FOOT and i["k"] not in ("house_bridge", "gatehouse")], []
    for house in houses:
        others = [i for i in houses if i is not house and math.hypot(i["x"] - house["x"], i["z"] - house["z"]) < 25]
        c = corners(house)
        for p, q in ((c[2], c[1]), (c[1], c[0]), (c[0], c[3])):
            n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / 1.2))
            for i in range(n):
                a, b = [(p[0] + (q[0] - p[0]) * t / n, p[1] + (q[1] - p[1]) * t / n) for t in (i, i + 1)]
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if near_road(*m) > 2.6 and all(gap(o, *m) > 0.9 for o in others):
                    out.append([[round(v, 2) for v in a], [round(v, 2) for v in b]])
    return out


def overlap(a, b):
    """Compenetrazione di due ingombri (m); negativa se sono staccati."""
    best = 1e9
    for deg in (a["yaw"], a["yaw"] + 90, b["yaw"], b["yaw"] + 90):
        ux, uz = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        pa, pb = ([p[0] * ux + p[1] * uz for p in corners(i)] for i in (a, b))
        best = min(best, min(max(pa), max(pb)) - max(min(pa), min(pb)))
    return best


def check(items, near_road):
    """Problemi della pianta: edifici compenetrati o sopra una strada."""
    houses, out = [i for i in items if i["k"] in FOOT], []
    for n, a in enumerate(houses):
        for b in houses[n + 1:]:
            if math.hypot(a["x"] - b["x"], a["z"] - b["z"]) < 25 and overlap(a, b) > 0.15:
                out.append("%s (%.0f, %.0f) entra in %s di %.1f m" % (a["k"], a["x"], a["z"], b["k"], overlap(a, b)))
        if a["k"] in ("house_bridge", "gatehouse"):         # la strada ci passa sotto
            continue
        ring = [(p[0] + (q[0] - p[0]) * t / 6, p[1] + (q[1] - p[1]) * t / 6)
                for p, q in zip(corners(a), corners(a)[1:] + corners(a)[:1]) for t in range(6)]
        near = min(near_road(*p) for p in ring)
        if near < 1.9:
            out.append("%s (%.0f, %.0f) a %.1f m dall'asse della strada" % (a["k"], a["x"], a["z"], near))
    return out


# merci e attrezzi contro le facciate, per tipo di edificio: grandi (contro il muro) e piccoli (davanti)
HOME = (["bench", "barrel_water", "big_jar", "grain_bin", "rocking_chair", "spinning_wheel", "laundry_cart"], ["bucket", "basket_logs", "crate_apples", "crate_empty", "basket_straw", "stool"])
GOODS = dict(
    shop_bakery=(["sack_pile", "bench", "barrel_water", "grain_bin"], ["crate_apples", "basket_straw", "basket_logs", "crate_empty"]),
    shop_smithy=(["coal_bin", "anvil", "grindstone", "spoke_barrel", "barrel_water"], ["bucket", "pot_iron", "crate_empty"]),
    shop_cartwright=(["wheel_stand", "lumber_rack", "shaving_horse", "spoke_barrel"], ["trestle", "crate_empty", "bucket"]),
    joinery=(["lumber_rack", "joiner_bench", "wheel_stand", "shaving_horse"], ["trestle", "crate_empty", "basket_logs"]),
    shop_dyer=(["dye_tub_indigo", "dye_tub_madder", "drying_pole", "skein_rack"], ["basket_wool", "bucket", "basket_wool"]),
    shop_potter=(["clay_rack", "big_jar", "wheelbarrow_clay", "buried_jar"], ["bucket", "crate_empty", "pot"]),
    shop_herbalist=(["mushroom_logs", "big_jar", "bench"], ["basket_straw", "pot", "crate_empty"]),
    inn=(["cask", "cask_table", "bench", "cask"], ["stool", "stool", "crate_apples"]),
    cooperage=(["cask", "barrel_ramp", "spoke_barrel", "cask"], ["crate_empty", "bucket"]),
    stables=(["sack_pile", "barrel_water", "handcart"], ["spades", "basket_straw", "bucket"]),
    barn=(["sack_pile", "handcart", "grain_bin"], ["spades", "basket_straw", "crate_empty"]),
    tithe_barn=(["sack_pile", "sack_pile", "handcart", "grain_bin"], ["spades", "basket_straw", "crate_apples"]),
    granary=(["sack_pile", "grain_bin"], ["basket_straw", "bucket"]),
)
NO_GOODS = {"elders_hall", "market_hall", "house_bridge", "gatehouse", "windmill_stone", "windmill_wood", "castle_keep", "bell_tower", "remembrance_house", "apiary", "dovecote", "washhouse", "poultry_yard"}


def doorsteps(item, kind):
    """Il punto un metro davanti a ogni anta di un edificio (x, z nel mondo)."""
    out, s, a = [], item.get("s", 1.0), math.radians(item["yaw"])
    for d in kind.get("doors", []):
        yaw = math.radians(d["yaw"])
        x = (d["at"][0] + d["width"] / 2 * math.cos(yaw) + math.sin(yaw)) * s
        z = (d["at"][2] - d["width"] / 2 * math.sin(yaw) + math.cos(yaw)) * s
        out.append((item["x"] + x * math.cos(a) + z * math.sin(a), item["z"] - x * math.sin(a) + z * math.cos(a)))
    return out


def dress_fronts(pl, zone, near_road, doors, density=1.0):
    """Merci e attrezzi contro la facciata e i fianchi di ogni casa: mai davanti a una porta, sulla strada o dentro un'altra cosa."""
    s, rng = Site(pl, zone, near_road), random.Random(zone)
    solid = [i for i in pl.items if i["zone"] == zone and not i["k"].startswith("garden_plot")]
    taken = [(i["x"], i["z"]) for i in solid if i["k"] not in FOOT]
    entries = [e for i in solid for e in doors(i)]
    for house in [i for i in solid if i["k"] in FOOT and i["k"] not in NO_GOODS]:
        big, small = GOODS.get(house["k"], HOME)
        x0, z0, x1, z1 = FOOT[house["k"]]
        a = math.radians(house["yaw"])
        spots = [(x, z1 + 0.55, 0) for x in (x0 + 0.8, x0 + 1.9, x1 - 1.9, x1 - 0.8)] + [(x1 + 0.55, z, 90) for z in (z1 - 0.8, (z0 + z1) / 2)] \
            + [(x0 - 0.55, z, -90) for z in (z1 - 0.8, (z0 + z1) / 2)]
        for lx, lz, turn in spots:
            for k, out in ((rng.choice(big), 0.0), (rng.choice(small), 0.95)):
                along_wall = rng.uniform(-0.25, 0.25) + (0.35 if out else 0.0)
                px, pz = (lx + along_wall, lz + out) if turn == 0 else (lx + math.copysign(out, turn), lz + along_wall)
                x, z = house["x"] + px * math.cos(a) + pz * math.sin(a), house["z"] - px * math.sin(a) + pz * math.cos(a)
                if rng.random() > density or near_road(x, z) < 1.7 or s.inside(x, z, 0.35):
                    continue
                if any(math.hypot(x - d[0], z - d[1]) < 1.7 for d in entries) or any(math.hypot(x - t[0], z - t[1]) < 0.85 for t in taken):
                    continue
                s.put(k, x, z, house["yaw"] + turn + rng.uniform(-9, 9))
                taken.append((x, z))


def vary_gardens(pl):
    """Ogni orto ha la sua coltura, la sua misura e la sua storta: mai due uguali di fila."""
    rng, last = random.Random(19), ""
    for i in pl.items:
        if i["k"] == "garden_plot":
            last = rng.choice([k for k in ("garden_plot", "garden_plot_beans", "garden_plot_squash", "garden_plot_herbs") if k != last])
            i.update(k=last, s=round(i.get("s", 1.0) * rng.uniform(0.8, 1.15), 2), yaw=round(i["yaw"] + rng.uniform(-9, 9), 1))


def lived_village(pl, near_road):
    s = Site(pl, "lived_village", near_road)
    # Piazza del mercato: 30 x 16 m, due ingressi soli (la casa-ponte a ovest, il vicolo curvo a est)
    s.house("house_bridge", -319.5, 78, yaw=90, s=1.25)
    s.house("shop_dyer", -321.8, 69.95, yaw=90, s=1.25)
    s.house("shop_bakery", -321.3, 88.2, yaw=90, s=1.25)
    s.house("row_house_6x2_c", -312.5, 63.4)
    s.house("row_house_4x2_d", -307.5, 63.4)
    s.house("row_house_4x1_c", -303.3, 63.4)
    s.house("elders_hall", -296, 58.2, cellar=True, s=1.15)        # in cima alla scalinata, sullo sfondo della piazza
    s.house("bell_tower", -288.3, 60.1, s=1.25)
    s.house("shop_herbalist", -281.4, 62.9, s=1.25)
    s.house("inn", -283.2, 70.9, yaw=-90, cellar=True, s=1.2)
    s.house("row_house_4x2_e", -284.2, 84.8, yaw=-90)
    s.house("row_house_6x2_b", -290, 87.5, yaw=180)
    s.house("house_long", -297.8, 87.6, yaw=180)
    s.house("house_thatch", -306.4, 87.6, yaw=180)
    s.house("row_house_6x2_a", -313.3, 87.5, yaw=180)
    s.house("market_hall", -303.5, 73.0)
    s.put("stairs_wide", -296.4, 66.95)
    for x in (-291.9, -288.9):
        s.put("wall_retain_120_straight", x, 66.95)
    for i in range(6):
        s.put("portico_bay_goods" if i in (1, 4) else "portico_bay", -288.6 - 3 * i, 83.7, 180)
    s.put("portico_end", -305.1, 83.7, 180)
    s.put("village_oak", -309.8, 69.4, 20, 2.4, 0.72)      # dietro il mercato, alta due volte i tetti
    s.put("ring_bench", -309.8, 69.4)
    s.put("well_roofed", -296.3, 74.9, 30, 1.6)
    for k, x, z, yaw in [("stall_vegetables", -296.4, 80.4, 215), ("stall_cloth", -289.4, 76.0, -90), ("stall_vegetables", -289.4, 71.6, -90), ("stall_pottery", -290.6, 68.9, -20),
                         ("stall_vegetables", -314.8, 73.4, 100), ("stall_cloth", -311.2, 81.9, 180)]:
        s.put(k, x, z, yaw, 1.4)
    s.put("cart", -313.9, 81.5, 172, 1.6)
    # primo piano a destra del portico, attorno al pozzo e sotto la tettoia del mercato (concept)
    for k, x, z, yaw in [("handcart", -299.0, 80.4, 118), ("crate_apples", -299.9, 80.9, -14), ("basket_logs", -299.6, 82.4, 20), ("sack_pile", -294.7, 81.8, 20), ("barrel_water", -294.4, 80.8, 0),
                         ("basket_straw", -298.0, 82.9, 0), ("crate_apples", -297.2, 82.7, 24), ("big_jar", -302.6, 82.6, 0), ("pot", -303.2, 82.4, 0), ("pot", -302.2, 82.2, 0),
                         ("bucket", -295.0, 75.8, 0), ("bucket", -297.6, 75.6, 30), ("crate_empty", -294.9, 74.0, 30), ("basket_straw", -297.7, 73.6, 0),
                         ("crate_apples", -300.0, 74.6, 80), ("crate_apples", -300.0, 73.4, 95), ("basket_wool", -300.0, 72.2, 0), ("sack_pile", -300.2, 70.6, 50), ("barrel_water", -300.1, 75.8, 0),
                         ("bench", -304.4, 76.6, 0), ("basket_straw", -302.6, 76.7, 0), ("crate_apples", -306.8, 76.4, 12), ("cask", -307.3, 75.4, 60), ("sack_pile", -307.2, 73.8, 90),
                         ("barrel_water", -309.9, 81.4, 0), ("crate_apples", -312.6, 81.2, 24), ("basket_wool", -309.6, 81.6, 0), ("big_jar", -306.6, 81.9, 0), ("pot", -305.8, 82.0, 0),
                         ("spinning_wheel", -314.4, 77.0, 80), ("skein_rack", -313.4, 70.4, 60), ("dye_tub_indigo", -315.9, 67.4, 0), ("dye_tub_madder", -315.2, 65.8, 40), ("stool", -311.6, 72.2, 0), ("stool", -308.4, 71.8, 0), ("trestle", -312.6, 75.2, 15),
                         ("cask_table", -290.4, 74.0, 0), ("stool", -291.4, 73.8, 0), ("stool", -290.2, 74.8, 0), ("barrel_water", -290.8, 82.0, 0), ("cask", -289.4, 77.9, 60)]:
        s.put(k, x, z, yaw, 0.4)
    for x, z, yaw in [(-299.6, 67.0, 5), (-293.4, 67.7, 0)]:                       # vasi ai piedi della scalinata
        s.put("big_jar", x, z, yaw)
    s.put("clothesline_10", -308.0, 66.6, 4, up=4.6)
    s.put("clothesline_6", -292.4, 69.6, -20, up=3.6)
    for x, z, yaw, k in [(-287.3, 80, 90, "clothesline_6"), (-315.9, 67.4, 37, "clothesline_6"), (-285.6, 67.2, -64, "clothesline_6"), (-317.4, 82, 100, "clothesline_6")]:
        s.put(k, x, z, yaw, up=3.5)
    s.put("elders_hatch", -297.5, 54.0, 180)

    # Cortile dei mestieri, 24 x 15 m (concept): si entra sotto la casa-ponte; la fucina guarda l'ingresso, la tettoia del
    # carradore chiude il fondo col mulino alle spalle, torre e vasaio stanno sul gradone; l'uscita a ovest resta di lato
    s.house("shop_smithy", -333.9, 83.2, yaw=116, s=1.25)
    s.house("shop_cartwright", -341.4, 77.8, yaw=80, s=1.25)
    s.house("house_thatch", -340.4, 88.2, yaw=180)
    s.house("row_house_4x2_f", -347.6, 82.6, yaw=-90)      # la porta guarda la strada dell'ovest
    s.house("row_house_4x1_a", -326.6, 86.6, yaw=180)
    s.house("shop_potter", -329.2, 59.2, s=1.3)
    s.house("house_tower", -338.2, 60.8, cellar=True, s=1.35)     # la torre dal tetto blu, sopra il muro del cortile
    s.house("joinery", -347.6, 59.6)
    s.house("windmill_wood", -353.2, 77.0, look=(-320, 77), s=1.5)   # le pale spuntano sopra il carradore
    # la strada dell'ovest: scuderia e bottaio fanno da ingresso al cortile
    s.house("stables", -360.5, 61.4)
    s.house("cooperage", -368.6, 79.0, yaw=180, s=1.3)
    s.put("arch_gate", -348.6, 69.2, 90)
    s.put("stairs_wide", -334.4, 66.95)
    for x in (-345.4, -342.4, -339.4, -330.4, -327.4):
        s.put("wall_retain_120_straight", x, 66.95)
    s.put("wall_retain_120_end", -326.2, 66.95)
    s.put("tree_green", -327.8, 71.0, 0, 1.8, 0.27)         # alberello nel suo anello di pietra
    s.put("ring_bench", -327.8, 71.0, s=0.8)
    s.put("cart", -334.6, 77.4, 58, 1.8)
    s.put("trough_stone", -327.8, 80.3, 50, 1.2)
    for k, x, z, yaw in [("anvil", -328.8, 81.6, 20), ("smith_bench", -322.8, 83.4, -90), ("barrel_water", -322.8, 81.6, 0), ("barrel_water", -323.0, 80.4, 0), ("grindstone", -328.4, 83.8, 50),
                         ("coal_bin", -336.6, 81.6, 30), ("basket_logs", -329.2, 85.0, 0), ("bucket", -329.8, 79.0, 0), ("pot_iron", -330.6, 79.4, 0), ("spoke_barrel", -335.2, 79.0, 0),
                         ("wheel_stand", -337.0, 74.0, 80), ("shaving_horse", -337.6, 79.4, 60), ("trestle", -336.6, 76.0, 70), ("lumber_rack", -344.6, 71.8, 170), ("crate_empty", -325.0, 73.0, 15),
                         ("basket_straw", -325.4, 71.8, 0), ("bench", -327.6, 73.6, 5), ("crate_apples", -330.6, 69.4, 30), ("wheelbarrow_clay", -325.8, 65.0, 30), ("clay_rack", -323.4, 62.6, -80),
                         ("big_jar", -331.6, 65.2, 0), ("big_jar", -330.6, 65.4, 0), ("pot", -329.8, 65.6, 0), ("pot", -326.8, 65.6, 0)]:
        s.put(k, x, z, yaw, 0.4)
    s.put("cart_unfinished", -352.0, 72.8, 100, 1.4)
    for x, z, yaw in [(-342.4, 68.2, 5), (-338.8, 68.2, 0), (-337.4, 83.6, 40)]:
        s.put("woodpile", x, z, yaw, 1.0)
    for x, z in [(-331.4, 68.0), (-332.0, 68.4), (-341.0, 65.0), (-341.6, 64.2), (-345.6, 73.4)]:
        s.put("barrel_water", x, z, x * 7, 0.4)
    plaster = ("garden_wall_250", "garden_wall_250_b", "garden_wall_250_c", "garden_wall_250_b")
    for line in ([(-323.6, 66.6), (-323.6, 72)], [(-353.0, 54.4), (-324.0, 54.4)], [(-353.6, 66.4), (-353.6, 55)], [(-347.9, 72.6), (-343.4, 74.4)]):
        s.wall(line, kinds=plaster, clear=1.2)
    for x, z in [(-323.6, 54.4), (-353.6, 54.4), (-353.6, 66.6), (-348.4, 72.4)]:
        s.put("garden_wall_pillar", x, z, 0)
    s.put("clothesline_6", -342, 67.4, 0, up=3.4)

    # Vicolo est: case ai due lati, la piazza si scopre solo dopo la curva
    s.house("house_a", -268.6, 80.6, look=(-272, 90))
    s.house("house_b", -254.6, 92, look=(-262, 99))
    s.house("barn", -274.6, 100, look=(-269, 92))
    s.house("house_thatch", -264.4, 109.6, look=(-257.5, 104))
    s.house("house_wavy", -239.6, 97.0, look=(-240, 107), s=1.3)
    s.house("house_long", -259.4, 123.4, look=(-251, 117))
    s.house("washhouse", -233, 121, look=(-232, 112))
    s.house("granary", -225, 138, look=(-236, 137), up=-0.2)  # il terreno scende: la scala deve toccarlo
    s.house("windmill_stone", -271, 44, look=(-290, 66))

    # La porta del villaggio sulla strada che arriva dal Villaggio Vuoto, la casa del ricordo su quella del Pascolo
    s.house("gatehouse", *GATE, yaw=31.4, open=True)
    s.wall([(-228.4, 166.8), (-238, 157), (-247, 138)], broken=0.1)
    s.wall([(-213.6, 157.8), (-211, 144), (-214, 128), (-222, 116)], broken=0.1)
    s.house("remembrance_house", -206, 106.5)

    # Orti e muri dietro le facciate: dal fuori il villaggio e' una cosa sola
    s.wall([(-327, 54), (-320, 47), (-306, 44), (-290, 44), (-279, 50), (-274, 62), (-262, 74), (-248, 84)], broken=0.12)
    s.wall([(-318, 91), (-316, 102), (-300, 107), (-286, 106), (-280, 97)], broken=0.12)
    s.wall([(-356, 83), (-359, 93), (-348, 99), (-334, 97), (-324, 90)], broken=0.12)
    s.wall([(-247, 138), (-262, 134), (-271, 122), (-272, 112)], broken=0.12)
    for x, z, yaw in [(-311, 95, 0), (-305.5, 95.5, 4), (-299, 96, -3), (-292, 95.6, 2), (-310, 99.4, 0), (-303, 100, 0), (-296, 100.4, 0),
                      (-349, 93.4, 8), (-341, 94.4, 8), (-334, 92, 8), (-315, 54, 0), (-309.5, 50, 0), (-283, 56, -20), (-262, 116, 40)]:
        s.put("garden_plot", x, z, yaw, 1.6)
    for x, z, size in [(-314.5, 99, 0.8), (-287, 101, 0.85), (-355, 90, 0.9), (-327, 92, 0.8), (-318.6, 57, 0.95), (-303, 48.5, 0.8), (-284, 50, 0.9),
                       (-258, 82, 0.8), (-250, 108.5, 0.9), (-281, 100, 0.7), (-266, 128, 0.9)]:
        s.put("tree_green" if size > 0.8 else "tree_gold", x, z, x * 13, 2.2, round(size * 0.62, 2))
    s.put("pen", -372, 88, 12, 6.0)
    s.put("pen", -290, 124, -6, 6.0)
    s.put("trough", -361.5, 84.5, 12, 1.0)
    for x, z in [(-376, 60), (-300, 124), (-281, 120)]:
        s.put("haystack", x, z, x * 5, 1.4)


def empty_village(pl, near_road):
    """Quattordici case (il cartello con le tacche le conta), tutte con le porte aperte."""
    s = Site(pl, "empty_village", near_road, open=True, still=True)
    c = EMPTY
    for k, deg, r in [("house_hill", 55, 16.3), ("tithe_barn", 107, 19.4), ("house_twin", 168, 16.1),
                      ("house_courtyard", 202, 18.1), ("house_wavy", 273, 15.2), ("house_long", 317, 15.4)]:
        s.house(k, *around(c, deg, r), look=c, s=ROOMY.get(k, 1.0), **({"cellar": True} if k == "tithe_barn" else {}))
    s.house("granary", *around(c, 124, 34), look=c)
    s.house("poultry_yard", -84, 311.5, yaw=90)
    # la via incassata: tre case per lato, la quarta coppia e' lo sbocco sull'aia
    for k, d, side in [("house_b", 17, -1), ("house_thatch", 18, 1), ("house_a", 28, -1), ("house_aframe", 28, 1), ("house_stepped", 39, -1)]:
        x, z, ux, uz = along(LANE_UP, 100, d)[0]
        out = 7.4 + 3.0 * (ROOMY.get(k, 1.0) - 1.0)
        s.house(k, x + side * uz * out, z - side * ux * out, look=(x, z), s=ROOMY.get(k, 1.0))
    s.house("house_a", -96, 326, look=(-88, 318))        # la casa del telaio
    s.house("house_b", -91.5, 291.5, look=(-94, 281.5))
    s.house("house_thatch", -100.5, 270, look=(-97, 280))
    s.put("loom", -89.5, 320.0, 70, 1.6)
    s.house("windmill_wood", 24, 226, look=(-20, 262))

    s.put("threshing_floor", *c, FLOOR_GAP)
    s.put("well", -50.6, 292.6, 20, 1.6)
    s.put("table_set", -56.4, 298.2, 70, 2.0, up=0.08)
    s.put("table_set", -63.2, 302.8, 82, 2.0, up=0.08)
    s.put("cart", -50.2, 304.8, 130, 1.8)
    for x, z, yaw in [(-68.6, 306, 40), (-30, 337, 15)]:
        s.put("clothesline_6", x, z, yaw)
    s.put("clothesline_10", -51.4, 326.6, 15, up=2.9)
    s.put("lean_to", -73.4, 322.4, 0)
    s.put("gate_wood", -104.6, 330.6, 60)
    s.put("walnut_tree", -67.5, 324, 60, 2.4, 1.3)
    for i in (-1, 1):
        for x, z, ux, uz in along(LANE_UP, 3.0, 19.5):
            wx, wz = x + i * uz * 4.2, z - i * ux * 4.2
            doorway = any(math.hypot(wx - d["x"], wz - d["z"]) < 5.4 for d in pl.items if d["k"] in FOOT)
            if not doorway:
                s.put("drystone_a" if pl.rng.random() < 0.6 else "drystone_b", wx, wz, -math.degrees(math.atan2(uz, ux)))
    ring = [around(c, 4 + i * 12, 22 + 1.0 * math.sin(i * 1.7)) for i in range(31) if not (i * 12 < 44 or i * 12 > 330)]
    s.wall(ring, broken=0.1)
    s.wall([ring[-1], (-74, 326), (-72, 340), (-66, 352)], broken=0.1)
    s.wall([(-36, 334), ring[0]], broken=0.1)
    s.wall([(-104, 334), (-92, 338), (-82, 332), (-80, 322)], broken=0.15)
    s.wall([(-24, 336), (-20, 352), (-20, 372)], broken=0.15)
    s.wall([(-66, 352), (-60, 372)], broken=0.15)
    for x, z, yaw in [(-69, 332, 10), (-69, 336, 10), (-28, 345, 15), (-25, 361, 15), (-60, 366, 10), (-99, 332.5, 40), (-86, 328, 40), (-81, 276, 0)]:
        s.put("garden_plot", x, z, yaw, 1.6)
    for x, z, size in [(-28, 330, 0.9), (-64, 348, 0.8), (-104, 318, 0.95), (-82, 298, 0.8), (-34, 284, 0.9), (-60, 270, 0.95), (-108, 262, 0.8), (-55, 383, 0.9)]:
        s.put("tree_gold" if size < 0.9 else "tree_green", x, z, x * 11, 2.2, size)
    for x, z in [(-22, 305), (-24, 296), (-38, 276), (-46, 270), (-84, 266)]:
        s.put("haystack", x, z, x * 5, 1.4)
    s.put("pen", -24, 318, 10, 6.0)
    for x, z in [(-48, 299), (-57.5, 291), (-69, 303), (-49.5, 309)]:
        s.put("basket", x, z, 0, 0.3)


def hill_hamlet(pl, near_road):
    borgo.place(Site(pl, "nw_hill", near_road), random.Random(7))
