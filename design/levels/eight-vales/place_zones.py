"""Zone nuove delle tavole di estensione (24/12): posti composti a mano, una zona alla volta.
Scrive zones_placed.json (letto da gen_layout.py) e stampa le voci di catalogo."""
import json
import math
from pathlib import Path

import numpy as np

from place_props import glb_size

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "src/levels/eight_vales/data"

# nome, x, z, yaw (0 = fronte verso +z), distanza di vista
# Il mercato sta sulle due rive del ruscello a valle della gola (centro circa x 2, 0, -3 per z 210, 220, 232).
MARKET = [
    # Riva ovest, fronte a est verso l'acqua, con la passerella davanti.
    ("stilt_stall", -10.0, 211.0, 90, 160), ("stilt_hut", -12.0, 220.5, 90, 160), ("stilt_deck", -13.5, 230.0, 90, 160),
    # Riva est, fronte a ovest.
    ("food_stall", 12.5, 211.5, -90, 130), ("stilt_stall", 10.5, 221.0, -90, 160), ("fabric_shop", 8.0, 230.5, -90, 130),
    ("basket_shop", 8.5, 240.0, -90, 130),
] + [("boardwalk", x, z, yaw, 90) for x, z, yaw in ((-3.0, 207.5, -12), (-4.0, 211.5, -14), (-5.2, 215.4, -15), (-6.4, 219.3, -15), (-7.4, 223.2, -12), (-8.0, 227.2, -6), (-8.2, 231.2, 0))] + [
    ("lantern_pole", -0.5, 204.0, 0, 90), ("lantern_pole", -8.6, 236.0, 180, 90),
    ("lotus_pond", 18.5, 217.0, 0, 90), ("lotus_pond", 17.0, 234.0, 140, 90),
]
# Il tamburo delle sorti alla sosta del viandante (V03), visibile solo da vicino.
REST = [("lot_drum", 22.6, 132.2, -90, 40)]
# Poderi della bassa valle: casa, cucina del te', orti, tintori, frutteto (mappa corretta del 24/12).
FARM = [
    ("farm_cottage", 17, 191, -90, 130), ("tea_kitchen", 18, 180, -90, 130), ("bread_oven", 16, 201, -90, 130),
    ("nook_mill", 19, 170, -90, 130), ("dye_vats", -11, 196, 90, 100), ("dye_rack", -12, 202, 90, 100),
    ("tea_bed", -10, 174, 90, 90), ("tea_bed", -10, 178, 90, 90), ("tea_bed", -10, 182, 90, 90), ("tea_basket", -7, 186, 30, 70),
    ("mulberry_tree", -13, 190, 0, 140), ("mulberry", 24, 196, 40, 140), ("orchard_tree", 23, 171, 0, 140), ("orchard_tree", 25, 186, 120, 140),
    ("rice_paddy", -8, 167, 0, 90), ("golden_rice", -12, 167, 0, 90), ("golden_rice", 12, 163, 60, 90),
    ("plow", 11, 197, 25, 60), ("thresher", 12, 186, -70, 60), ("tea_roaster", 12, 178, -90, 60), ("silk_reel", -7, 192, 90, 60),
    ("indigo_vat", -7, 199, 0, 60), ("rice_seedlings", -5, 170, 15, 60), ("sickle", 13, 192, 40, 45),
    ("chrysanthemums", 13, 182, -90, 60), ("fern_clump", 22, 176, 0, 60), ("wisteria_pergola", 14, 174, -90, 100),
]
# Eremo sul crinale dei pini: tempietto, campana, angoli di studio e di sosta, muri di giardino.
HERMIT = [
    ("cliff_shrine", 16, -82, -90, 140), ("bell_pavilion", -8, -68, 90, 140), ("wall_moongate", 6, -84, -55, 100),
    ("wall_balustrade", 21, -76, -90, 90), ("wall_balustrade", 21, -86, -90, 90), ("wall_shrine", 3, -88, -55, 70),
    ("wall_lattice", 17, -90, -90, 90), ("wall_bamboo", -6, -78, 90, 70), ("wall_stairs", 16, -96, -90, 90),
    ("mossy_steps", -10, -100, 40, 70), ("log_gong", 17, -68, -100, 80), ("lantern_pole", 7, -72, -55, 90), ("tea_roaster", 13, -74, -90, 60),
]
# HERMIT resta fuori finche' non si apre una radura tra i pini (prossimo passo).
ZONES = {"mercato": MARKET, "sosta": REST, "poderi": FARM}
# Le zone composte a mano restano dove sono; le altre si assestano sul posto libero e in piano piu' vicino.
SNAP = ("poderi",)


def spots():
    """Funzione che cerca il posto libero e piano piu' vicino al punto voluto."""
    layout = json.loads((DATA / "eight_vales_layout.json").read_text())
    size_m = layout["terrain"]["size_m"]
    low, high = layout["terrain"]["height_range"]
    raw = np.fromfile(DATA / "eight_vales_height.r16", dtype="<u2")
    side = int(math.isqrt(raw.size))
    heights = low + raw.reshape(side, side) / 65535.0 * (high - low)

    def ground(x, z):
        i = int(round((x + size_m / 2) * (side - 1) / size_m))
        k = int(round((z + size_m / 2) * (side - 1) / size_m))
        return heights[min(max(k, 0), side - 1), min(max(i, 0), side - 1)]

    road = [(a, b) for path in layout["paths"].values() for a, b in zip(path["pts"], path["pts"][1:])]
    mine = {f"mountain_{name}" for zone in ZONES.values() for name, *_ in zone}
    taken = [(t["x"], t["z"], 1.8 if any(s in t["k"] for s in ("bamboo", "maple", "pine")) else 0.6) for t in layout["objects"] if t["k"] not in mine and -130 < t["z"] < 250]

    def clear(x, z, a, b):
        ax, az, bx, bz = a[0], a[-1], b[0], b[-1]
        along = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / max((bx - ax) ** 2 + (bz - az) ** 2, 1e-6)))
        return math.hypot(x - ax - along * (bx - ax), z - az - along * (bz - az))

    def find(name, x0, z0):
        span = glb_size(name)
        radius = 0.4 * max(span[0], span[2])
        for ring in np.arange(0.0, 14.0, 0.5):
            for turn in np.linspace(0, 2 * math.pi, max(int(ring * 8), 1), endpoint=False):
                x, z = x0 + ring * math.cos(turn), z0 + ring * math.sin(turn)
                around = [ground(x + dx * radius, z + dz * radius) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
                if max(around) - min(around) > 0.7:
                    continue
                if any(clear(x, z, a, b) < radius + 1.2 for a, b in road):
                    continue
                if any(math.hypot(x - tx, z - tz) < radius + tr for tx, tz, tr in taken):
                    continue
                taken.append((x, z, radius * 0.9))
                return round(float(x), 2), round(float(z), 2)
        return None

    return find


def main():
    out, kinds, find = [], {}, spots()
    for zone, things in ZONES.items():
        for name, x, z, yaw, seen in things:
            key = f"mountain_{name}"
            if zone in SNAP:
                found = find(name, x, z)
                if not found:
                    print("# senza posto", name, x, z)
                    continue
                x, z = found
            out.append({"k": key, "x": x, "z": z, "yaw": float(yaw), "zone": "vale"})
            kinds[key] = {"kit": key, "shape": "", "size": glb_size(name), "collide": "kit", "visible_to": seen, "shadow": True}
    (HERE / "zones_placed.json").write_text(json.dumps(out, indent=1) + "\n")
    for key, line in sorted(kinds.items()):
        print(json.dumps(key) + ": " + json.dumps(line))


if __name__ == "__main__":
    main()
