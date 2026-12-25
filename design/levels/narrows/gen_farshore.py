"""Narrows, riva ovest: case su palafitte, pontile di assi e saline (tavole di estensione, PR 660).

Si aggancia in gen_layout.py: `shape` spiana la piana delle saline, `apply` posa pezzi, sentiero, luoghi e luci.
I modelli stanno in tools/blender/village_kit/coast_farshore.py; punti di raccolta e misure in narrows_farshore*.json.
"""
import math

import numpy as np

from gen_strait import HALF, SEA

FLAT = 10.36                                        # piana asciutta, a filo delle assi del pontile
FLATS = [(-67.0, -30.0, -52.0, 3.0), (-56.0, -42.0, -50.3, -28.0)]       # x0, z0, x1, z1
#       pezzo, x, z (fronte e scala verso ovest)
HOUSES = [("coast_stilt_house_a", -48.2, -10.5), ("coast_stilt_house_b", -48.2, -21.5), ("coast_stilt_house_a", -45.2, -38.5)]
WALK = [(-55.0, z) for z in (-2.0, -6.0, -10.0, -14.0, -18.0, -22.0, -26.0)] + [(-51.8, z) for z in (-34.0, -38.0)]     # moduli da 4 m
PANS = [("coast_salt_pans_a", -59.6, -11.0), ("coast_salt_pans_b", -59.6, -18.0), ("coast_salt_pans_a", -59.6, -25.0),
        ("coast_salt_pans_b", -64.3, -9.0), ("coast_salt_pans_a", -64.3, -16.0)]
PROPS = [("coast_salt_mats", -58.6, -3.0, 20), ("coast_awning", -63.5, -1.0, 90), ("coast_sea_chest", -63.0, -2.8, 70), ("coast_jar_cluster", -60.8, 0.6, 0),
         ("basket", -57.6, -21.6, 0), ("barrel", -57.2, -7.4, 40), ("sack_pile", -62.0, -3.4, 10),
         ("marsh_net_rack", -59.0, 3.6, 80), ("coast_drying_rack", -53.0, -14.8, 90), ("marsh_fish_traps", -57.6, -30.4, 30),
         ("marsh_lamp_post", -57.0, -0.4, 90), ("marsh_lamp_post", -57.0, -29.0, 90), ("marsh_mooring_post", -51.0, -3.0, 0)]
PATH = [(-53.6, 22.5), (-51.2, 17.0), (-51.6, 13.0), (-54.0, 8.0), (-55.0, 0.0), (-55.0, -27.0), (-52.4, -31.0), (-51.8, -36.0), (-51.8, -40.0)]
# angoli e flora dalle tavole di dettaglio (x, z, verso; None = posati a terra, SEA = a pelo d'acqua)
CORNERS = [("coast_far_winch", -63.2, -22.8, 90, None), ("coast_far_restnook", -50.0, -44.5, 90, None), ("coast_far_laundry", -53.8, -44.6, 90, None),
           ("coast_far_landing", -47.6, -2.0, 90, SEA), ("coast_rowboat_teal", -45.0, -0.4, 0, SEA - 0.2)]
FLORA = [("samphire", -56.6, -5.4, 20), ("samphire", -56.4, -3.2, 130), ("samphire", -60.4, -32.8, 250), ("samphire", -57.0, -33.0, 80),
         ("marram", -59.0, 1.6, 0), ("marram", -61.0, 4.6, 90), ("marram", -53.2, -28.8, 40), ("marram", -46.0, -47.4, 170), ("marram", -56.6, -37.0, 10),
         ("barnacles", -47.0, -16.0, 30), ("barnacles", -46.2, -30.6, 200), ("mossrock", -52.6, -49.4, 60), ("mossrock", -66.4, 3.0, 300),
         ("fernrock", -66.4, -3.8, 90), ("herbbed", -53.0, -46.8, 90), ("lemonpot", -53.2, -40.6, 0), ("bougain", -57.2, 3.4, 90),
         ("ivybeam", -56.6, -40.0, 90), ("rosemary", -61.4, 2.4, 0), ("rosemary", -53.4, -36.6, 120)]
DRY = [[-68.0, -31.0, -56.0, 1.0]]                  # la bassa marea non bagna le saline
PAN_AREA = (-67.0, -29.0, -57.0, -3.0)
CLEAR = (-68.0, -43.0, -42.0, 5.0)                   # dentro non restano scogli e merci sparse


def shape(X, Z, h):
    """Spiana la piana fra rupe e riva: asciutta, senza pozze; la rupe non si taglia."""
    for x0, z0, x1, z1 in FLATS:
        edge = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Z - z0, z1 - Z))
        w = np.clip(edge / 2.0 + 0.5, 0, 1) * np.clip((11.7 - h) / 0.5, 0, 1) * np.clip((h - 9.2) / 0.4, 0, 1)
        h = h * (1 - w) + FLAT * w
    return h.astype(np.float32)


def apply(objects, ground):
    """Aggiunge la riva ovest agli oggetti; restituisce (oggetti, luoghi, lanterne)."""
    x0, z0, x1, z1 = CLEAR
    px0, pz0, px1, pz1 = PAN_AREA                   # niente alghe e coralli del porto dentro le vasche asciutte
    keep = [o for o in objects if not (o["zone"] in ("shore", "reef") and x0 < o["x"] < x1 and z0 < o["z"] < z1)
            and not (o["zone"] == "plants" and px0 < o["x"] < px1 and pz0 < o["z"] < pz1)]

    def put(kind, x, z, yaw, y=None, zone="farshore"):
        keep.append(dict(k=kind, x=x, z=z, yaw=float(yaw), zone=zone, y=round(float(ground(x, z) if y is None else y), 2)))

    lamps = []
    for kind, x, z in HOUSES:
        put(kind, x, z, -90, SEA)
        lamps.append([x - 1.6, z, round(SEA + 2.4 + 2.0 - ground(x - 1.6, z), 2), "#FFB058", 2.6, 9.0])
    for x, z in WALK:
        put("marsh_pier_4", x, z, 0, SEA - 0.14)
    for kind, x, z in PANS:
        put(kind, x, z, 90)
    for kind, x, z, yaw in PROPS:
        put(kind, x, z, yaw)
        if kind == "marsh_lamp_post":
            a = math.radians(yaw)                   # la lanterna pende dal braccio, a 0,55 m dal palo e 2,12 m da terra
            lamps.append([round(x + 0.55 * math.sin(a), 2), round(z + 0.55 * math.cos(a), 2), 2.12, "#FFB058", 2.2, 8.0])
    for kind, x, z, yaw, y in CORNERS:
        put(kind, x, z, yaw, y)
    for kind, x, z, yaw in FLORA:
        put("coast_far_" + kind, x, z, yaw)
    lamps += [[-50.0, -44.5, 2.4, "#FFB058", 1.8, 6.0], [-47.6, -2.0, round(SEA + 2.2 - ground(-47.6, -2.0), 2), "#FFB058", 2.0, 7.0]]
    pois = [dict(id="N15", name="Salt Pans", zone="Windward Shore", phase="L", kind="vista", x=-56.6, z=-13.0, r=5, quests=[], dialogue=[], lore=[],
                 note="Le saline della riva di Dorric: il sale per il pesce"),
            dict(id="N16", name="Stilt Houses", zone="Windward Shore", phase="L", kind="rest", x=-55.0, z=-22.0, r=4, quests=[], dialogue=[], lore=[],
                 note="Riposo sul pontile fra le case sull'acqua, di fronte al porto")]
    return keep, [dict(p, y=round(ground(p["x"], p["z"]), 2)) for p in pois], lamps
