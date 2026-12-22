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
    apiary=(-4.26, -4.28, 4.26, 0.79), barn=(-4.55, -2.62, 4.55, 2.71), dovecote=(-1.9, -1.9, 1.9, 1.9),
    elders_hall=(-4.52, -2.82, 4.52, 4.85), granary=(-2.8, -2.0, 2.8, 2.52), house_a=(-3.71, -2.62, 3.71, 2.72),
    house_aframe=(-2.55, -2.7, 2.55, 3.0), house_b=(-3.55, -2.62, 3.55, 2.71), house_bridge=(-4.35, -1.6, 4.35, 1.6),
    house_courtyard=(-3.7, -3.6, 3.7, 3.5), house_hill=(-4.2, -2.4, 4.2, 1.85), house_long=(-4.55, -2.62, 4.71, 2.72),
    house_stepped=(-3.4, -3.2, 3.35, 2.6), house_thatch=(-3.55, -2.62, 3.71, 2.72), house_tower=(-2.1, -2.1, 3.0, 2.24),
    house_twin=(-2.3, -2.3, 4.9, 2.3), house_wavy=(-4.3, -2.55, 4.3, 2.05), inn=(-3.6, -2.85, 4.82, 3.73),
    market_hall=(-3.18, -3.18, 3.18, 3.18), castle_keep=(-7.4, -7.4, 8.4, 8.2), ruined_tower=(-2.45, -2.45, 2.45, 2.45), shop_bakery=(-2.6, -2.55, 3.75, 2.95),
    shop_cartwright=(-3.57, -2.27, 3.57, 2.27), shop_dyer=(-2.05, -2.05, 2.8, 3.2), shop_herbalist=(-2.2, -2.2, 3.4, 2.2),
    shop_potter=(-3.35, -1.95, 3.9, 3.3), shop_smithy=(-3.85, -2.15, 3.1, 2.15), washhouse=(-3.3, -2.2, 3.3, 2.2),
    windmill_stone=(-3.0, -3.0, 3.0, 3.0), windmill_wood=(-1.6, -4.66, 1.6, 1.8), house_ruin=(-3.12, -2.12, 3.12, 2.12),
    stables=(-5.3, -2.0, 5.5, 2.9), cooperage=(-4.5, -3.6, 5.3, 4.65), bell_tower=(-1.95, -3.05, 3.15, 2.9), joinery=(-4.75, -2.45, 4.75, 3.5),
    tithe_barn=(-6.4, -3.4, 8.8, 5.45), remembrance_house=(-2.9, -2.9, 2.9, 3.1), poultry_yard=(-3.15, -1.66, 3.76, 3.05), gatehouse=(-7.0, -2.15, 7.55, 2.15),
)
for _k in "abcdef":                         # case a schiera: larghezza esatta, fianchi piatti
    FOOT.update({"row_house_%dx%d_%s" % (w, f, _k): (-w / 2, -2.5, w / 2, 2.5) for w in (4, 6) for f in (1, 2)})
LIVED = (-300, 80)
GATE = (-221.0, 162.3)
EMPTY = (-60, 300)
HILL = borgo.HILL

# strade dentro i luoghi: i tracciati di gen_layout.PATHS finiscono qui
SQUARE_JUNCTION = (-303, 79.4)
EAST_LANE = [SQUARE_JUNCTION, (-291, 79.8), (-277.5, 79.6), (-271.5, 90), (-260, 101)]
WEST_LANE = [SQUARE_JUNCTION, (-311, 78.6), (-319.5, 78), (-328, 77), (-337, 75.5), (-343, 71.5), (-348.6, 70.2), (-368, 69)]

# gradoni sopra il suolo spianato: poligono e dislivello (m). Il bordo lo tengono i muri di contenimento
TERRACES = [
    dict(id="hall_terrace", poly=[(-304, 52), (-287.9, 52), (-287.9, 66), (-304, 66)], rise=1.0),
    dict(id="yard_ledge", poly=[(-350, 55), (-325, 55), (-325, 66), (-350, 66)], rise=1.0),
]

# pavimentazioni: lastre (stone) dove il villaggio e' vivo o l'aia e' lastricata; le altre superfici restano terra battuta
PAVED = [
    dict(poly=[(-318, 66.5), (-287, 66.5), (-287, 78), (-279, 78), (-279, 82.6), (-287, 82.6), (-287, 85.4), (-318, 85.4)], layer="stone"),
    dict(poly=[(-323, 75.8), (-317, 75.8), (-317, 80.2), (-323, 80.2)], layer="stone"),
    dict(poly=[(-347, 66), (-327.5, 66), (-322, 74), (-322, 82.2), (-347, 82.2)], layer="stone"),
    dict(poly=[(EMPTY[0] + 9.4 * math.sin(i * math.pi / 8), EMPTY[1] + 9.4 * math.cos(i * math.pi / 8)) for i in range(16)], layer="gravel"),
]


def around(c, deg, r):
    a = math.radians(deg)
    return round(c[0] + r * math.sin(a), 2), round(c[1] + r * math.cos(a), 2)


FLOOR_GAP = 36                                          # l'aia ha un cordolo con due varchi opposti: 36 e 216 gradi
SUNKEN_LANE = [(-34, 385), (-44, 350), (-50, 328), (-54, 315), around(EMPTY, FLOOR_GAP, 11), around(EMPTY, FLOOR_GAP, 5), EMPTY]
FARM_WEST = [EMPTY, around(EMPTY, FLOOR_GAP + 180, 5), around(EMPTY, FLOOR_GAP + 180, 10.6), (-73, 291.4), (-95, 281), (-118, 268)]
KEEP = dict(borgo.KEEP, c=borgo.world(borgo.KEEP["at"]))     # il rialzo del mastio, dietro il cortile
HILL_LANE = [(-350, -280), (-364, -304)] + [borgo.world(p) for p in borgo.LANE]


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
    s.house("house_bridge", -319.5, 78, yaw=90)
    s.house("shop_dyer", -321, 71, yaw=90)
    s.house("shop_bakery", -320.6, 86.3, yaw=90)
    s.house("row_house_6x2_c", -312, 63.4)
    s.house("row_house_4x2_d", -307, 63.4)
    s.house("elders_hall", -299, 58.9, cellar=True)
    s.house("bell_tower", -292.1, 60.8)
    s.house("shop_herbalist", -285.3, 62.6)
    s.house("inn", -284, 72.4, yaw=-90, cellar=True)
    s.house("row_house_4x2_e", -284.2, 84.8, yaw=-90)
    s.house("row_house_6x2_b", -290, 87.5, yaw=180)
    s.house("house_long", -297.8, 87.6, yaw=180)
    s.house("house_thatch", -306.4, 87.6, yaw=180)
    s.house("row_house_6x2_a", -313.3, 87.5, yaw=180)
    s.house("market_hall", -295.6, 74.2)
    s.put("stairs_wide", -299, 66.95)
    for x in (-303.0, -295.0, -292.4, -289.4):
        s.put("wall_retain_120_straight", x, 66.95)
    for i in range(6):
        s.put("portico_bay_goods" if i in (1, 4) else "portico_bay", -288.6 - 3 * i, 83.7, 180)
    s.put("portico_end", -305.1, 83.7, 180)
    s.put("village_oak", -307.6, 71.2, 20, 2.4, 0.72)      # la quercia sta dietro il pozzo, alta come i tetti due volte
    s.put("ring_bench", -307.6, 71.2)
    s.put("well", -303.4, 75.4, 30, 1.6)
    for k, x, z, yaw in [("stall_cloth", -290.1, 76.2, -90), ("stall_vegetables", -290.1, 72.0, -90), ("stall_pottery", -288.9, 68.9, -40), ("stall_vegetables", -314.6, 72.2, 100),
                         ("stall_cloth", -311.2, 82.6, 180), ("stall_pottery", -301.8, 70.2, 14)]:
        s.put(k, x, z, yaw, 1.4)
    s.put("cart", -315, 82.4, 110, 1.6)
    # il cuore della piazza: banco, carretto e merci attorno al pozzo (concept)
    for k, x, z, yaw in [("handcart", -296.6, 82.0, 90), ("big_jar", -291.6, 82.2, 0), ("bucket", -302.2, 76.4, 0), ("bucket", -304.6, 76.6, 30), ("basket_logs", -301.6, 74.6, 20),
                         ("barrel", -290.8, 82.0, 0), ("cask", -289.6, 77.6, 60), ("crate_apples", -294.7, 82.2, -14), ("basket_straw", -298.4, 82.2, 0), ("sack_pile", -300.2, 76.6, 20),
                         ("barrel_water", -309.9, 81.4, 0), ("crate_apples", -312.6, 81.2, 24), ("basket_wool", -309.6, 81.6, 0), ("bench", -304.0, 81.6, 180), ("big_jar", -306.6, 81.9, 0),
                         ("pot", -307.4, 81.7, 0), ("pot", -305.8, 82.0, 0), ("spinning_wheel", -314.4, 77.2, 80), ("cask_table", -290.6, 74.2, 0), ("stool", -291.6, 74.0, 0), ("stool", -290.4, 75.0, 0),
                         ("crate_apples", -302.9, 71.6, 12), ("crate_apples", -302.3, 71.0, -25), ("basket_wool", -306.3, 72.0, 0), ("sack_pile", -302.2, 69.6, 50), ("pot", -303.6, 76.1, 0),
                         ("crate_empty", -299.9, 75.4, 30), ("basket_straw", -300.4, 73.6, 0), ("stool", -305.6, 71.9, 0), ("trestle", -307.2, 76.3, 15), ("skein_rack", -312.4, 75.4, 30)]:
        s.put(k, x, z, yaw, 0.4)
    s.put("clothesline_10", -303.6, 71.0, 12, up=4.4)
    for x, z, yaw, k in [(-287.3, 80, 90, "clothesline_6"), (-315.9, 67.4, 37, "clothesline_6"), (-285.6, 67.2, -64, "clothesline_6"), (-317.4, 82, 100, "clothesline_6")]:
        s.put(k, x, z, yaw, up=3.5)
    s.put("cellar_hatch", -300.5, 55.0, 180)

    # Cortile dei mestieri, 24 x 15 m: si entra sotto la casa-ponte, si esce a ovest dall'arco
    s.house("shop_smithy", -334, 83.7, yaw=180)
    s.house("row_house_4x2_f", -341.3, 84.2, yaw=180)
    s.house("shop_cartwright", -347.8, 80.6, yaw=90)
    s.house("shop_potter", -345.4, 59.6)
    s.house("house_tower", -339.0, 60.6, cellar=True)     # la torre dal tetto blu, sopra il muro del cortile
    s.house("joinery", -330.4, 60.2)
    s.house("row_house_4x1_a", -327.4, 85.6, yaw=180)
    # la strada dell'ovest: scuderia e bottaio fanno da ingresso al cortile
    s.house("stables", -358.5, 62)
    s.house("cooperage", -360.6, 77.4, yaw=180)
    s.put("arch_gate", -348.6, 70.2, 90)
    s.put("stairs_wide", -335.4, 66.95)
    for x in (-345.4, -342.4, -339.4, -331.4, -328.4):
        s.put("wall_retain_120_straight", x, 66.95)
    s.put("wall_retain_120_end", -325.6, 66.95)
    s.put("lean_to", -324.4, 81.6, -90)
    s.put("tree_green", -329.6, 71.2, 0, 1.8, 0.3)          # alberello nel suo anello di pietra
    s.put("ring_bench", -329.6, 71.2)
    s.put("trough", -328.6, 80.6, 75, 1.0)
    s.put("cart", -335.2, 72.2, 58, 1.8)
    s.house("windmill_wood", -369.5, 92, look=(-340, 76))   # le pale spuntano sopra il carradore
    for k, x, z, yaw in [("anvil", -331.2, 79.6, 20), ("grindstone", -337.6, 80.2, -10), ("coal_bin", -338.8, 81.0, 0), ("smith_bench", -326.6, 81.8, 90), ("barrel_water", -325.4, 80.4, 0),
                         ("wheel_stand", -343.6, 74.6, 90), ("lumber_rack", -341.2, 69.0, 0), ("spoke_barrel", -339.0, 69.2, 0), ("shaving_horse", -332.6, 69.0, 25), ("crate_empty", -327.4, 73.4, 15),
                         ("basket_straw", -326.8, 72.6, 0), ("bench", -329.8, 74.4, 5), ("wheelbarrow_clay", -341.6, 66.0, 30), ("clay_rack", -347.0, 67.8, 60), ("basket_logs", -333.4, 81.0, 0),
                         ("bucket", -329.8, 79.6, 0), ("pot_iron", -332.9, 79.9, 0), ("trestle", -340.0, 74.0, 70), ("big_jar", -343.6, 67.6, 0)]:
        s.put(k, x, z, yaw, 0.4)
    s.put("cart_unfinished", -344.2, 78.2, 100, 1.4)
    for x, z, yaw in [(-342.5, 68, 5), (-338.8, 68, 0), (-346, 75.2, 95)]:
        s.put("woodpile", x, z, yaw, 1.0)
    s.put("stall_pottery", -344.6, 68.7, 0, 1.4)
    s.put("stall_cloth", -325.9, 70.4, -110, 1.4)
    for x, z in [(-331.6, 80.2), (-332.3, 80.8), (-329.4, 67.8), (-328.6, 68.3), (-340.6, 68), (-337.2, 64.4), (-336.6, 63.6)]:
        s.put("barrel", x, z, x * 7, 0.4)
    s.wall([(-324.6, 66.6), (-323.4, 72)])
    s.wall([(-348.4, 66.6), (-348.4, 55)])
    s.put("clothesline_6", -342, 67.4, 0, up=3.4)

    # Vicolo est: case ai due lati, la piazza si scopre solo dopo la curva
    s.house("house_a", -268.6, 80.6, look=(-272, 90))
    s.house("house_b", -254.6, 92, look=(-262, 99))
    s.house("barn", -274.6, 100, look=(-269, 92))
    s.house("house_thatch", -264.4, 109.6, look=(-257.5, 104))
    s.house("house_wavy", -239.6, 97.6, look=(-240, 107))
    s.house("house_long", -259.4, 123.4, look=(-251, 117))
    s.house("washhouse", -233, 121, look=(-232, 112))
    s.house("granary", -225, 138, look=(-236, 137))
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
                      (-347, 92, 8), (-341, 92.6, 8), (-334, 92, 8), (-315, 54, 0), (-309.5, 50, 0), (-283, 56, -20), (-262, 116, 40)]:
        s.put("garden_plot", x, z, yaw, 1.6)
    for x, z, size in [(-314.5, 99, 0.8), (-287, 101, 0.85), (-353, 91, 0.9), (-327, 92, 0.8), (-318.6, 57, 0.95), (-303, 48.5, 0.8), (-284, 50, 0.9),
                       (-258, 82, 0.8), (-250, 108.5, 0.9), (-281, 100, 0.7), (-266, 128, 0.9)]:
        s.put("tree_green" if size > 0.8 else "tree_gold", x, z, x * 13, 2.2, round(size * 0.62, 2))
    s.put("pen", -372, 88, 12, 6.0)
    s.put("pen", -290, 124, -6, 6.0)
    s.put("trough", -372, 80.5, 12, 1.0)
    for x, z in [(-376, 60), (-300, 124), (-281, 120)]:
        s.put("haystack", x, z, x * 5, 1.4)


def empty_village(pl, near_road):
    """Quattordici case (il cartello con le tacche le conta), tutte con le porte aperte."""
    s = Site(pl, "empty_village", near_road, open=True, still=True)
    c = EMPTY
    for k, deg, r in [("house_hill", 58, 15.2), ("tithe_barn", 107, 19.4), ("house_twin", 169, 15.4),
                      ("house_courtyard", 200, 16.6), ("house_wavy", 276, 14.6), ("house_long", 317, 15.4)]:
        s.house(k, *around(c, deg, r), look=c, **({"cellar": True} if k == "tithe_barn" else {}))
    s.house("granary", *around(c, 124, 34), look=c)
    s.house("poultry_yard", -84, 311.5, yaw=90)
    # la via incassata: tre case per lato, la quarta coppia e' lo sbocco sull'aia
    for k, d, side in [("house_b", 17, -1), ("house_thatch", 18, 1), ("house_a", 28, -1), ("house_aframe", 28, 1), ("house_stepped", 39, -1)]:
        x, z, ux, uz = along(LANE_UP, 100, d)[0]
        s.house(k, x + side * uz * 7.4, z - side * ux * 7.4, look=(x, z))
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
        s.put("washing_line", x, z, yaw)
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
