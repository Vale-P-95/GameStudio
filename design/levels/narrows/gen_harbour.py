"""Narrows: case, banchina, barche e merci delle due rive, scogli e luci. I pezzi stanno in tools/blender/village_kit/coast.py."""
import math

import numpy as np

import gen_strait as g
import gen_terraces as terraces
from gen_strait import HALF, QUAY, SEA, SEED

FRONT = 33.9                                                            # filo della banchina
#        pezzo, x, z, yaw, quota
HOMES = [("coast_fishmonger", 41.2, -20.4, -90, QUAY), ("coast_quay_house", 42.0, 13.6, -90, QUAY), ("coast_tide_tower", 40.8, 23.0, -90, QUAY),
         ("coast_boat_cabin_a", 49.0, -14.6, -90, g.T1), ("coast_boat_cabin_b", 48.8, -23.8, -82, g.T1), ("coast_net_house", 56.6, 14.6, -90, g.LEDGE),
         ("coast_house_pink", 64.2, -8.6, -90, g.T2), ("coast_house_pink_long", 64.6, -20.6, -90, g.T2), ("coast_boat_cabin_b", 70.4, 12.6, -100, g.T2), ("coast_house_pink", 70.8, 3.6, -90, g.T2), ("coast_boat_cabin_a", 49.4, -32.0, -68, g.T1),
         # case fitte sulla rupe (concept 09): in fondo al primo gradone, sui due ripiani nuovi e in alto
         ("coast_loft_house", 55.4, -19.0, -90, g.T1), ("coast_shell_house", 55.4, -32.4, -90, g.T1), ("coast_gallery_houses", 50.3, 13.8, -90, g.T1),
         ("coast_loft_house", 63.0, 14.4, -90, g.T2 - .2), ("coast_shell_house", 70.3, -6.4, -90, g.T2), ("coast_gallery_houses", 77.4, -10.4, -90, g.T3),
         ("coast_quay_house_teal", -66.8, 36.0, 90, 13.0), ("coast_boat_cabin_teal", -66.6, 11.4, 90, 13.0),
         ("coast_house_teal", -81.0, 7.4, 90, 16.25), ("coast_house_teal_long", -80.6, 26.6, 90, 16.25)]
ROOM = dict(coast_fishmonger=5.4, coast_tide_tower=4.6)
ROOM_LAND = dict(coast_wreck=5.5, coast_strata=2.4, coast_poolslab=2.4, coast_paving=1.8, coast_ropefence=1.8, coast_fallen_light=3.8, coast_ruin_arch=3.0, coast_windpine=2.0,
                 coast_shop_ropes=3.6, coast_shop_fish=3.6, coast_shop_sails=3.6, coast_shop_charts=3.6, coast_yard_winch=2.8, coast_yard_crates=2.6, coast_yard_nets=2.6, coast_alley_stoop=2.8)
# le case un poco piu' grandi, come nel concept: presenza dal mare e stanze ampie per Wren
HOME_SCALE = 1.2
SCALE = dict(coast_tide_tower=1.12)
BOATS = [("coast_smack", 23.4, 15.0, 24), ("coast_rowboat_teal", 27.0, 26.6, 118), ("coast_rowboat", 24.8, 3.0, -36), ("coast_rowboat", 30.6, -9.4, 70), ("coast_rowboat_teal", 25.4, -20.0, 152),
         ("coast_rowboat", 25.0, 52.0, 30), ("coast_smack", -48.6, 12.0, 200), ("coast_rowboat_teal", -50.0, 26.0, 60), ("coast_rowboat_teal", -47.0, 44.0, 140), ("coast_rowboat", -52.0, -6.0, 20)]
AFLOAT = [("coast_rowboat", 12.6, 36.0, 70), ("coast_smack", 4.0, 14.0, 80), ("coast_rowboat_teal", -34.0, 4.0, 100), ("coast_smack", -26.0, -24.0, 262), ("coast_rowboat", 11.4, 118.4, 20)]
CATCH = [("coast_catch", 36.9, -14.6, -90, QUAY), ("coast_catch", 38.1, -6.2, -90, QUAY), ("coast_catch", 48.0, -8.6, 0, g.T1), ("coast_catch", 54.4, 8.0, -90, g.LEDGE), ("coast_catch", 60.8, -27.6, -90, g.T2), ("coast_catch", -61.4, 30.0, 90, 13.0),
         ("coast_catch", -77.6, 14.0, 90, 16.25), ("coast_catch", 49.4, 21.0, -90, g.T1)]
# reti, pesce ad asciugare, nasse, panni e lampioni: pezzo, x, z, yaw
YARD = [("coast_drying_rack", 44.4, -12.2, 90), ("coast_drying_rack", 37.4, 19.0, 90), ("marsh_net_rack", 63.0, -30.0, 60), ("marsh_laundry", 65.0, -28.4, 90),
        ("coast_drying_rack", 53.6, 6.2, 90), ("marsh_net_rack", 29.6, 19.4, 70), ("marsh_fish_traps", 30.4, -5.6, 20), ("marsh_fish_traps", 29.8, 12.2, 80), ("marsh_net_rack", 27.6, -24.6, 110),
        ("marsh_laundry", 59.4, -30.4, 0), ("marsh_net_rack", -54.4, 34.0, 80), ("coast_drying_rack", -61.2, 40.8, 90), ("marsh_laundry", -76.2, 29.6, 90), ("marsh_fish_traps", -53.6, 15.4, 40),
        ("marsh_lamp_post", 35.2, 3.4, -90), ("marsh_lamp_post", 35.2, -21.0, -90), ("marsh_lamp_post", 35.2, 16.6, -90), ("marsh_lamp_post", 47.4, -9.6, -90), ("marsh_lamp_post", 60.0, -31.0, -90), ("marsh_lamp_post", 57.4, 6.6, -90),
        ("marsh_lamp_post", -58.8, 17.6, 90), ("marsh_lamp_post", -74.6, 23.4, 90), ("marsh_mooring_post", 20.6, 12.4, 0), ("marsh_mooring_post", 24.0, -17.6, 40), ("marsh_mooring_post", 23.6, 29.4, 80), ("marsh_mooring_post", -46.0, 24.0, 0),
        # oggetti di scena delle tavole 160-167: il mercato del pesce sulla banchina e quello sopravvento
        ("coast_fish_stall", 40.4, -14.6, -90), ("coast_shell_stall", 40.5, -2.0, -90), ("coast_clay_oven", 43.4, -16.8, -60), ("coast_salt_mats", 38.0, 22.4, 30), ("coast_jar_cluster", 45.4, 18.0, -40),
        ("coast_signal_post", 37.0, 25.2, 0), ("coast_brazier", 41.4, -8.0, 0), ("coast_sea_chest", 37.6, -19.4, -80), ("coast_awning", 40.0, -24.2, -90),
        ("coast_fish_stall", -62.6, 33.4, 90), ("coast_shell_stall", -63.0, 14.4, 70), ("coast_awning", -70.0, 27.0, 90), ("coast_brazier", -61.6, 19.0, 0), ("coast_sea_chest", -72.4, 23.2, 60),
        ("coast_jar_cluster", -60.0, 27.6, 0), ("coast_salt_mats", -64.6, 24.4, -20),
        # macchine della PR 665: la vasca del sale accanto al porto
        ("coast_salt_trough", 40.4, 9.0, -90)]
GOODS = [("barrel", 37.6, -10.2), ("barrel", 38.2, -10.9), ("crate_empty", 38.4, -9.4), ("sack_pile", 43.6, -10.6), ("barrel_water", 37.4, 17.9), ("crate_empty", 37.2, 6.4), ("basket", 38.2, 6.0), ("barrel", 51.6, -10.2), ("basket", 51.8, -27.0),
         ("crate_empty", 46.4, -35.0), ("barrel", 46.9, 21.3), ("basket", 59.2, -25.4), ("barrel_water", 50.8, 6.6), ("bench", 66.6, -2.2), ("sack_pile", 64.4, 4.0), ("barrel", -62.0, 41.6), ("crate_empty", -61.6, 15.6), ("basket", -61.4, 7.6),
         ("bench", -77.2, 20.4), ("barrel", -77.6, 1.4), ("crate_apples", -78.0, 31.6), ("sack_pile", -71.8, 28.0), ("barrel", 9.0, 119.4), ("basket", 41.0, 3.2)]
# paesaggio delle tavole 154-159 (coast_land.py): relitto, ancore, faro caduto, arco, legni e pini piegati dal vento. pezzo, x, z, yaw, affondo, scala
LAND = [("coast_wreck", 17.0, 45.0, 40, -0.3, 1.0), ("coast_fallen_light", -49.5, -27.0, 62, 0.4, 1.1), ("coast_ruin_arch", -40.0, 50.0, 100, 0.0, 1.15), ("coast_anchors", 21.5, 33.0, -35, 0.1, 1.0), ("coast_anchors", -50.5, 61.0, 130, 0.15, 0.85),
        ("coast_driftlog", -45.0, 74.0, 40, 0.05, 1.0), ("coast_driftlog", 27.0, 84.0, -65, 0.05, 1.2), ("coast_driftlog", -20.0, 56.5, 8, 0.1, 0.9), ("coast_driftlog", 22.0, -50.0, 100, 0.05, 1.0), ("coast_driftlog", -50.0, -18.0, -20, 0.08, 1.15),
        ("coast_driftroot", -52.0, 90.0, 0, 0.1, 1.0), ("coast_driftroot", 20.0, 71.0, 150, 0.15, 0.8), ("coast_driftroot", -55.0, -34.0, 70, 0.1, 1.2),
        ("coast_stump", -62.0, 108.0, 20, 0.08, 1.0), ("coast_stump", 40.0, 70.0, 200, 0.08, 0.9), ("coast_stump", -68.0, 57.0, 130, 0.08, 1.1),
        ("coast_windpine", -80.0, 60.0, 15, 0.1, 1.15), ("coast_windpine", -68.0, 92.0, -30, 0.1, 0.95), ("coast_windpine", 47.0, 66.0, 160, 0.1, 1.2), ("coast_windpine", 52.0, 104.0, 200, 0.1, 1.0), ("coast_windpine", -71.0, 130.0, 40, 0.1, 1.3)]

# tavole 154 e 159 (coast_rocks.py): sentiero con la corda e le lastre, rocce a strati, pozze e massi
LAND += [("coast_ropefence", 34.7, 89.6, -70, 0.0, 1.0),
         ("coast_ropefence", 35.9, 92.8, -70, 0.0, 1.0),
         ("coast_ropefence", 37.0, 96.0, -70, 0.0, 1.0),
         ("coast_ropefence", 38.2, 99.2, -70, 0.0, 1.0),
         ("coast_ropefence", 39.3, 102.4, -70, 0.0, 1.0),
         ("coast_ropefence", 40.5, 105.6, -70, 0.0, 1.0),
         ("coast_paving", 29.6, 66.7, -72, 0.0, 1.0),
         ("coast_paving", 30.6, 69.8, -72, 0.0, 1.0),
         ("coast_paving", 31.6, 72.8, -72, 0.0, 1.0),
         ("coast_paving", 34.0, 80.0, -72, 0.0, 1.0),
         ("coast_paving", 9.2, 65.1, 162, 0.0, 1.0),
         ("coast_paving", 6.1, 64.0, 162, 0.0, 1.0),
         ("coast_paving", -14.0, 60.3, -171, 0.0, 1.0),
         ("coast_paving", -17.1, 60.9, -171, 0.0, 1.0),
         ("coast_paving", -20.3, 61.4, -171, 0.0, 1.0),
         ("coast_strata", -54.0, 80.0, 30, 0.1, 1.2),
         ("coast_strata", 42.0, 96.0, 200, 0.1, 1.0),
         ("coast_strata", -46.0, -47.0, 110, 0.3, 1.35),
         ("coast_poolslab", -30.0, 66.8, 10, 0.2, 1.0),
         ("coast_poolslab", 23.0, 92.0, 75, 0.2, 1.1),
         ("coast_poolslab", -44.0, 96.0, 140, 0.12, 1.0),
         ("coast_boulders", -48.0, 67.0, 0, 0.1, 1.0),
         ("coast_boulders", 31.0, 54.0, 120, 0.1, 0.8),
         ("coast_boulders", -60.0, 120.0, 210, 0.1, 1.3),
         ("coast_boulders", 30.0, 100.0, 60, 0.1, 1.1),
         ("coast_shore_prows", 20.0, 55.0, -15, 0.12, 1.0)]

# tavole di dettaglio (PR 668): negozi, angoli, strumenti, muri e piante di porto e centro (tools/blender/village_kit/detail_*.py)
LAND += [("coast_shop_ropes", 42, 35, -90, 0.04, 1.0),
         ("coast_shop_fish", 42, 43.2, -90, 0.04, 1.0),
         ("coast_yard_winch", 42.6, 52.5, -90, 0.04, 1.0),
         ("coast_yard_crates", 38, 58, -70, 0.04, 1.0),
         ("coast_yard_nets", 45, 62.5, -90, 0.04, 1.0),
         ("coast_tool_buoypole", 36.6, 33, -90, 0.04, 1.0),
         ("coast_tool_anchor", 37.6, 30.4, -40, 0.04, 1.0),
         ("coast_tool_hook", 38.2, 35.2, -90, 0.04, 1.0),
         ("coast_tool_lantern", 38.6, 36.8, -90, 0.04, 1.0),
         ("coast_tool_rod", 38.2, 38.8, -90, 0.04, 1.0),
         ("coast_tool_fishbasket", 38.4, 42, -70, 0.04, 1.0),
         ("coast_tool_fid", 38.6, 43.6, -90, 0.04, 1.0),
         ("coast_tool_spyglass", 38.6, 45, -60, 0.04, 1.0),
         ("coast_tool_net", 38.2, 46.8, -90, 0.04, 1.0),
         ("coast_tool_trap", 37, 48.6, 20, 0.04, 1.0),
         ("coast_tool_harpoon", 46.2, 39, -90, 0.04, 1.0),
         ("coast_tool_oars", 36.4, 43, -90, 0.04, 1.0),
         ("coast_tool_tarpot", 36.8, 53, 0, 0.04, 1.0),
         ("coast_tool_pulley", 39.2, 55.2, 30, 0.04, 1.0),
         ("coast_tool_mallet", 44.4, 48.2, -90, 0.04, 1.0),
         ("coast_tool_saltrake", 43.6, 68.6, -120, 0.04, 1.0),
         ("coast_wall_ropefence", 35.8, 62, -90, 0.04, 1.0),
         ("coast_wall_quay", 39, 66.5, -90, 0.04, 1.0),
         ("coast_wall_stonestair", 39.5, 73, 0, 0.04, 1.0),
         ("coast_wall_rockstair", 45.5, 57.5, -90, 0.04, 1.0),
         ("coast_wall_hangingbox", 46, 47.6, -90, 0.04, 1.0),
         ("coast_wall_pierposts", 34.6, 56.5, 0, 0.04, 1.0),
         ("coast_wall_slateroof", 45.5, 72, -90, 0.04, 1.0),
         ("coast_plant_lemon", 45.8, 31.5, 0, 0.04, 1.0),
         ("coast_plant_rosemary", 46, 35, 0, 0.04, 1.0),
         ("coast_plant_thrift", 38.4, 31.8, 0, 0.04, 1.0),
         ("coast_shop_sails", -71, 49, 90, 0.04, 1.0),
         ("coast_shop_charts", -71.2, 57, 90, 0.04, 1.0),
         ("coast_wall_door", -66, 64, -90, 0.04, 1.0),
         ("coast_wall_porthole", -66, 67.6, -90, 0.04, 1.0),
         ("coast_wall_plaster", -72, 64, 90, 0.04, 1.0),
         ("coast_wall_plank", -72, 67.6, 90, 0.04, 1.0),
         ("coast_alley_stoop", -72.2, 72, 90, 0.04, 1.0),
         ("coast_alley_laundry", -69, 65.8, 0, 0.04, 1.0),
         ("coast_alley_ladder", -71.3, 68, 90, 0.04, 1.0),
         ("coast_wall_tileroof", -72, 77, 90, 0.04, 1.0),
         ("coast_paving", -69, 62, 90, 0.0, 1.0), ("coast_paving", -69, 65, 90, 0.0, 1.0), ("coast_paving", -69, 68, 90, 0.0, 1.0), ("coast_paving", -69, 71, 90, 0.0, 1.0),
         # il vicolo: volumi coperti dietro le facciate, cosi' sono case e non pannelli
         ("coast_wall_slateroof", -73.7, 64, 90, 0.04, 1.0),
         ("coast_wall_tileroof", -73.6, 67.7, 90, 0.04, 1.0),
         ("coast_wall_tileroof", -64.6, 64, -90, 0.04, 1.0),
         ("coast_wall_slateroof", -64.5, 67.7, -90, 0.04, 1.0),
         ("coast_plant_bougainvillea", -65.8, 60.4, -90, 0.04, 1.0),
         ("coast_plant_lemon", -70.6, 62, 90, 0.04, 1.0),
         ("coast_plant_vegbed", -76.5, 64, 0, 0.04, 1.0),
         ("coast_plant_ivybeam", -66.2, 71.6, -90, 0.04, 1.0),
         ("coast_plant_thrift", -66.2, 52, 0, 0.04, 1.0),
         ("coast_plant_rosemary", -66.6, 54, 0, 0.04, 1.0),
         ("coast_plant_thrift", -65.6, 73.6, 40, 0.04, 1.0),
         ("coast_plant_rosemary", -75.4, 59, 80, 0.04, 1.0),
         ("coast_tool_oars", -66.4, 46, 90, 0.04, 1.0),
         ("coast_tool_saltrake", -66.2, 57.5, 90, 0.04, 1.0)]


def dense(points, step=1.0):
    out = []
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return np.array([*out, points[-1][:2]], float)


def quay():
    """Moduli da 3 m del filo di banchina: riva, x, z, yaw, quota, pezzo."""
    out = []
    kind = lambda i, special: special.get(i, "coast_quay_300_" + "ab"[i % 3 == 1])
    for i in range(18):
        out.append((kind(i, {2: "coast_quay_300_deck", 8: "coast_quay_300_steps", 14: "coast_quay_300_deck"}), FRONT, -25.5 + 3 * i, -90, QUAY - 2.0))
    for i in range(13):
        out.append((kind(i, {5: "coast_quay_300_steps", 10: "coast_quay_300_deck"}), -57.6, 7.5 + 3 * i, 90, 11.0))
    for i in range(4):                                                      # i due fianchi della banchina
        out.append((kind(i, {}), FRONT + 1.5 + 3 * i, 27.5, 0, QUAY - 2.0))
        out.append((kind(i + 1, {}), FRONT + 1.5 + 3 * i, -27.5, 180, QUAY - 2.0))
    return out


def objects(ground, field, paths):
    """Tutti i pezzi posati. `ground` da' la quota, `field` le distanze da rive (es, ws) e rupi (ec, wc)."""
    rng = np.random.default_rng(SEED)
    out, taken = [], []
    walks = np.vstack([dense(p) for p in paths])

    def put(kind, x, z, yaw=0.0, y=None, s=1.0, pitch=None, zone="harbour"):
        o = dict(k=kind, x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1), zone=zone, y=round(float(ground(x, z) if y is None else y), 2))
        if s != 1.0:
            o["s"] = round(float(s), 2)
        if pitch:
            o["pitch"] = pitch
        out.append(o)

    at = lambda name, p: float(field[name][int(np.clip(p[1] + HALF, 0, 511)), int(np.clip(p[0] + HALF, 0, 511))])
    for kind, x, z, yaw, y in HOMES:
        grow = SCALE.get(kind, HOME_SCALE)
        put(kind, x, z, yaw, y, grow, zone="home")
        taken.append((x, z, ROOM.get(kind, 4.6) * grow))
    for kind, x, z, yaw, y in quay():
        put(kind, x, z, yaw, y, zone="quay")
        taken.append((x, z, 3.4))
    for foot, head in g.STAIRS[:6]:
        put("coast_stairs", foot[0], (foot[1] + head[1]) / 2, 180 if head[1] > foot[1] else 0, foot[2], zone="stairs")
        taken.append((foot[0], (foot[1] + head[1]) / 2, 5))
    put("coast_stairs", -65.4 - g.RUN / 2, 20, 90, 13.0, zone="stairs")
    for kind, x, z, yaw in BOATS:
        put(kind, x, z, yaw, ground(x, z) - 0.06, zone="boat")
        taken.append((x, z, 3.4))
    for kind, x, z, yaw in AFLOAT:
        put(kind, x, z, yaw, SEA - (0.42 if "smack" in kind else 0.24), zone="boat")
    for kind, x, z, yaw, y in CATCH:
        put(kind, x, z, yaw, y)
        taken.append((x, z, 1.8))
    for kind, x, z, yaw in YARD:
        put(kind, x, z, yaw)
        taken.append((x, z, 0.5 if "post" in kind else 2.0))
    for kind, x, z in GOODS:
        put(kind, x, z, rng.uniform(0, 360))
        taken.append((x, z, 0.8))
    # ponte di corda, pino dello sperone, capanna degli Unbound sull'acqua col suo pontile
    (x0, z0, y0), (x1, _, _) = g.BRIDGE
    put("forest_rope_bridge_18", (x0 + x1) / 2, z0, 0, y0, zone="bridge")
    put("mountain_cliff_pine", g.SPUR[0] - 3.4, g.SPUR[1] + 1.4, -100, g.BRIDGE[1][2] - 0.1, 1.5, zone="tree")
    for x, z, s in ((74.6, -48.4, 1.25), (58.6, -51.0, 1.0), (47.0, -33.4, 0.8), (76.4, -4.0, 1.3), (76.0, 15.0, 1.1), (50.4, 22.6, 0.9), (-88.0, 14.0, 1.2), (-74.4, 37.4, 1.0)):
        put("mountain_cliff_pine", x, z, rng.uniform(-140, -40), None, s, zone="tree")
        taken.append((x, z, 2.4))
    hx, hz = g.HUT
    put("marsh_stilt_hut", hx, hz, 90, SEA - 0.2, zone="hut")
    for x in (13, 17, 21, 25, 29):
        put("marsh_pier_4", x, hz, 90, SEA - 0.1, zone="hut")
    taken.append((hx, hz, 7))

    for kind, x, z, yaw, sunk, size in LAND:
        put(kind, x, z, yaw, ground(x, z) - sunk * size, size, zone="shore")
        taken.append((x, z, ROOM_LAND.get(kind, 1.4) * size))

    def scatter(kinds, count, room, sizes, test, path=1.6, zone="shore", sunk=0.1, area=250):
        done = tries = 0
        while done < count and tries < 12000:
            tries += 1
            p = rng.uniform(-area, area, 2)
            s = float(rng.uniform(*sizes))
            if not test(p) or np.hypot(*(walks - p).T).min() < room * s + path or any(math.hypot(p[0] - a, p[1] - b) < room * s + c for a, b, c in taken):
                continue
            put(str(rng.choice(kinds)), p[0], p[1], rng.uniform(0, 360), ground(*p) - sunk * s, s, zone=zone)
            taken.append((p[0], p[1], room * s * 0.8))
            done += 1

    sand = lambda p: (at("es", p) > 1 and at("ec", p) < -1.5) or (at("ws", p) > 1 and at("wc", p) < -1.5)
    near = lambda p: math.hypot(p[0] - 28, p[1] - 8) < 46 or math.hypot(p[0] + 52, p[1] - 22) < 34
    foot = lambda p: -7 < at("ec", p) < -1.6 or -7 < at("wc", p) < -1.6
    reef = lambda p: -9 < at("es", p) < -1.5 or -9 < at("ws", p) < -1.5
    scatter(["mountain_gorge_rock_a", "mountain_gorge_rock_b"], 150, 1.8, (0.5, 1.5), lambda p: sand(p) and foot(p), sunk=0.35)
    scatter(["mountain_gorge_rock_b"], 60, 1.2, (0.35, 0.8), lambda p: sand(p) and near(p), sunk=0.3)
    scatter(["mountain_gorge_rock_a", "mountain_gorge_rock_b"], 90, 2.0, (0.6, 1.7), reef, 0.0, "reef", 0.2)
    terraces.objects(put)
    scatter(["basket", "barrel", "crate_empty"], 34, 0.7, (0.9, 1.1), lambda p: sand(p) and near(p), 0.8, sunk=0.05)
    # piante di costa sulle due rive vicine al paese, alghe sulla battigia e anemoni nelle pozze
    coast = lambda p: abs(p[0]) < 90 and -75 < p[1] < 135
    dry = lambda p: coast(p) and 10.35 < ground(*p) < 14.5 and ((at("es", p) > 0 and at("ec", p) <= 0) or (at("ws", p) > 0 and at("wc", p) <= 0))
    tide = lambda p, a, b: coast(p) and a < ground(*p) < b
    scatter(["coast_thrift"], 70, 0.5, (0.7, 1.3), dry, 0.7, "plants", 0.03, 140)
    scatter(["coast_succulent"], 45, 0.5, (0.7, 1.3), dry, 0.7, "plants", 0.03, 140)
    scatter(["coast_lavender"], 55, 0.5, (0.8, 1.3), lambda p: dry(p) and ground(*p) > 11.2, 0.7, "plants", 0.03, 140)
    scatter(["coast_kelp"], 90, 0.5, (0.6, 1.4), lambda p: tide(p, 9.75, 10.45), 0.4, "plants", 0.02, 140)
    scatter(["coast_corals"], 36, 0.8, (0.7, 1.2), lambda p: tide(p, 9.7, 10.4), 0.8, "plants", 0.03, 140)
    scatter(["coast_anemones"], 40, 0.6, (0.7, 1.2), lambda p: tide(p, 9.55, 10.05), 0.6, "plants", 0.03, 140)
    return out


def lights():
    """Lanterne delle case, lampada del faro, fuoco sul banco di sabbia, fumi dei camini."""
    warm = "#FFB058"
    lamps = []
    for kind, x, z, yaw, y in HOMES:
        a = math.radians(yaw)
        lamps.append([round(x + 4.6 * math.sin(a), 2), round(z + 4.6 * math.cos(a), 2), 2.4, warm, 2.6, 9.0])
    lamps += [[x, z, 2.3, warm, 2.2, 8.0] for kind, x, z, _ in YARD if kind == "marsh_lamp_post"]
    lamps += [[40.8, 23.0, 8.6, "#FFD890", 7.0, 26.0], [-12, 60, 1.2, "#FF9A48", 3.4, 15.0], [g.HUT[0] + 3.6, g.HUT[1], 3.4, warm, 2.4, 9.0]]
    return dict(lamps=lamps, fires=[[-12, 60, 0.1, 1.0]],
                smokes=[[42.8, 10.6, 5.2, 0.5], [50.0, 10.2, 22.6, 0.45], [70.9, -5.4, 31.5, 0.4], [50.6, -13.8, 6.0, 0.4], [63.8, -9.4, 6.4, 0.5], [63.0, -22.2, 5.8, 0.45], [-66.0, 39.0, 5.2, 0.45], [-80.2, 6.6, 6.4, 0.5]])
