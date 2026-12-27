"""La banchisa di Floe: lastre in mare e campo dei cacciatori (tavole 10-floe-costa, floe-estensione 2 e 4).

Le lastre si incastrano come un mosaico rotto vicino a riva e diradano verso il largo; il lato lungo segue la corrente, che corre
lungo la costa. Restano aperti il canale delle barche davanti al pontile, l'acqua sotto l'umiak del campo e qualche braccio scuro.
Il campo dei cacciatori poggia su `floe_sea_ice_camp`, stessa quota (+0,35 m) e stesso centro della lastra di prima.
"""
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import gen_camp as camp
import gen_coast as coast

SEA, SEED = coast.SEA, 1713
CX, CZ, TOP = -56.5, -62.0, SEA + 0.35                                    # il campo dei cacciatori: centro della lastra e quota del piano

REMOVE = [("floe_sea_ice_field", CX, CZ), ("floe_ice_crack", -56, -61), ("floe_ice_crack", -51.5, -63)] + [
    ("floe_sea_ice_c", x, z) for x, z in ((-68.5, -59), (-71.5, -63.5), (-60.5, -52.5), (-66.5, -69.5), (-49, -49.5), (-52, -76), (-66, -55))]

# contorni dei pezzi in pianta (x, z a rotazione zero): gli stessi di late_ice.py, con z = -y
SHAPES = {
    "floe_ice_plate_big": [(-7.0, 1.2), (-5.6, 3.9), (-1.8, 3.5), (0.6, 4.7), (4.9, 3.3), (6.9, -0.3), (5.2, -3.4), (1.6, -3.1), (-1.0, -4.5), (-5.0, -3.6)],
    "floe_ice_plate_mosaic": [(-6.9, 0.9), (-5.9, 4.1), (-2.2, 5.2), (2.0, 4.3), (5.6, 5.0), (7.0, 1.0), (5.9, -3.0), (2.4, -5.3), (-1.7, -4.3), (-5.6, -4.9)],
    "floe_ice_plate_cracked": [(-4.6, 1.0), (-3.0, 3.7), (0.8, 3.2), (3.4, 3.8), (4.7, 0.6), (3.6, -2.6), (0.6, -3.8), (-3.2, -2.9)],
    "floe_ice_plate_broken": [(-5.6, 0.6), (-4.0, 3.1), (0.0, 3.3), (5.4, 2.4), (6.5, -0.6), (4.4, -3.2), (-0.6, -3.2), (-4.2, -2.4)],
    "floe_ice_plate_a": [(-2.5, 0.1), (-1.5, 1.5), (0.3, 0.95), (2.4, 1.35), (1.75, -0.35), (0.5, -1.75), (-1.3, -0.95)],
    "floe_ice_plate_b": [(-2.3, 1.3), (1.2, 1.6), (2.6, -0.6), (0.2, -1.6), (-2.4, -1.1)],
}
CAMP = [(-14.4, 0.8), (-13.0, 5.8), (-10.6, 7.2), (-8.6, 11.2), (-3.4, 11.6), (-2.4, 9.0), (2.4, 9.0), (4.0, 10.9), (9.4, 10.4), (12.9, 6.6), (12.3, 2.7), (13.0, -2.2), (12.6, -6.4), (8.4, -10.6), (3.6, -10.8), (-0.6, -12.8), (-6.6, -11.6), (-10.6, -8.8), (-12.4, -4.4)]
# fasce dalla riva: (da, a, quota di mare coperta, pezzi grandi, scale, raggio in metri su cui si misura la quota)
BANDS = [(0, 13, 0.90, ("mosaic", "big", "cracked", "broken"), (0.65, 0.8, 0.9, 1.0, 1.1), 12), (13, 28, 0.50, ("big", "cracked", "mosaic", "broken"), (0.8, 0.95, 1.1, 1.2), 16),
         (28, 52, 0.22, ("big", "cracked", "broken"), (0.8, 1.0, 1.2), 26), (52, 100, 0.07, ("big", "cracked"), (0.8, 1.0, 1.25), 40)]
LEAN = 0.35                                                               # quota delle lastre di riva che si inclinano addosso al bordo

# reti, buchi, lenze e pelli del campo; la ringhiera avverte del ghiaccio fragile a sud: (pezzo, x, z, rotazione, scala)
GEAR = [("floe_net_rail", -48.6, -69.4, 118, 1.0), ("floe_ice_fishing", -64.9, -67.6, 215, 1.0), ("floe_ice_fishing", -57.4, -71.4, 100, 0.95),
        ("floe_hole_marker", -52.4, -68.6, 30, 0.9), ("floe_pelts", -58.9, -60.4, 20, 0.9), ("floe_rope_coils", -49.6, -57.2, 75, 1.0),
        ("floe_ice_rail", -57.2, -54.2, 90, 1.0), ("floe_rag_post", -66.4, -65.4, 60, 1.0), ("floe_rag_post", -49.6, -52.5, 140, 0.95)]


def _turned(shape, x, z, yaw, s):
    a = math.radians(yaw)
    return [(x + s * (px * math.cos(a) + pz * math.sin(a)), z + s * (-px * math.sin(a) + pz * math.cos(a))) for px, pz in shape]


class Sea:
    """Il mare a quadretti di mezzo metro: distanza dalla riva, posto occupato."""
    K, X0, Z0, W, H = 2, -256, -256, 512, 512

    def __init__(self):
        line = [tuple(p) for p in coast.coast_line()]
        land = self.stamp([*line, coast.COAST[-1], (400, 400), (400, -400)])
        self.land, self.line = land, np.array(line)
        self.shore = nd.distance_transform_edt(~land) / self.K
        self.used = np.zeros_like(land)

    def stamp(self, points):
        im = Image.new("1", (self.W * self.K, self.H * self.K))
        ImageDraw.Draw(im).polygon([((x - self.X0) * self.K, (z - self.Z0) * self.K) for x, z in points], fill=1)
        return np.asarray(im)

    def keep(self, x, z, r):
        self.used |= self.stamp([(x + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 6.283, 20, endpoint=False)])

    def window(self, points):
        """Ritaglio attorno al contorno: (riquadro, impronta)."""
        p = np.array(points)
        i0, j0 = int((p[:, 1].min() - self.Z0) * self.K) - 1, int((p[:, 0].min() - self.X0) * self.K) - 1
        i1, j1 = int((p[:, 1].max() - self.Z0) * self.K) + 2, int((p[:, 0].max() - self.X0) * self.K) + 2
        if i0 < 0 or j0 < 0 or i1 > self.H * self.K or j1 > self.W * self.K:
            return None
        im = Image.new("1", (j1 - j0, i1 - i0))
        ImageDraw.Draw(im).polygon([((x - self.X0) * self.K - j0, (z - self.Z0) * self.K - i0) for x, z in points], fill=1)
        return (slice(i0, i1), slice(j0, j1)), np.asarray(im)

    def current(self, x, z):
        """Rotazione che mette il lato lungo del pezzo (+X) lungo la costa piu' vicina."""
        i = int(np.argmin(np.hypot(*(self.line - (x, z)).T)))
        a, b = self.line[max(0, i - 6)], self.line[min(len(self.line) - 1, i + 6)]
        return math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))


def _reserve(sea):
    """Quello che in mare c'e' gia': il campo, il pontile col suo canale, gli iceberg, i pezzi posati a mano."""
    sea.used |= sea.stamp([(CX + x * 1.03, CZ + z * 1.03) for x, z in CAMP])
    sea.used |= sea.stamp([(CX - 2.4, CZ + 8.8), (CX + 2.4, CZ + 8.8), (CX + 2.4, CZ + 13.4), (CX - 2.4, CZ + 13.4)])        # il ghiaccio fragile
    sea.used |= sea.stamp([(-49, -65), (-36, -65), (-36, -59), (-49, -59)])                                                  # lo scivolo
    root, out, _ = coast.jetty()
    spot = lambda along, side: (root[0] + out[0] * along + out[1] * side, root[1] + out[1] * along - out[0] * side)          # noqa: E731
    sea.used |= sea.stamp([spot(-4, -6), spot(-4, 6), spot(20, 6), spot(95, 20), spot(95, 8), spot(20, -4)])                 # si esce in barca
    for x, z, r in camp.SEA_TAKEN:
        sea.keep(x, z, r)
    placed = json.loads((pathlib.Path(__file__).parent / "placed.json").read_text(encoding="utf-8"))
    for o in placed["add"]["objects"]:
        i, j = int((o["z"] + 256) * 2), int((o["x"] + 256) * 2)
        if o["zone"] != "camp_seal" and 0 <= i < 1024 and 0 <= j < 1024 and not sea.land[i, j]:
            sea.keep(o["x"], o["z"], 13.0 if "ship" in o["k"] else 7.0 if "stack" in o["k"] else 4.5)


def _drift(ground):
    rng = np.random.default_rng(SEED)
    sea, out = Sea(), []
    _reserve(sea)
    patchy = nd.gaussian_filter(rng.normal(0, 1, (128, 128)), 2.6)
    patchy = np.kron(patchy / patchy.std(), np.ones((8, 8)))               # chiazze di una ventina di metri: qui fitto, la' acqua aperta
    patchy = nd.gaussian_filter(patchy, 6)
    ice = np.zeros_like(sea.land)

    def lay(kind, x, z, yaw, s, near, gap, grip):
        points = _turned(SHAPES["floe_ice_plate_" + kind], x, z, yaw, s)
        cut = sea.window(_turned(SHAPES["floe_ice_plate_" + kind], x, z, yaw, s * gap))
        if cut is None:
            return False
        box, foot = cut
        size = foot.sum()
        if (sea.used[box] & foot).sum() > 0.01 * size or (sea.land[box] & foot).sum() > grip * size:
            return False
        # sul basso fondale la lastra si incaglia: niente ghiaccio dentro la neve della riva oltre la presa concessa
        if sum(ground(px, pz) > SEA + 0.25 for px, pz in points) > (0.34 if grip > 0.03 else 0) * len(points):
            return False
        item = dict(k="floe_ice_plate_" + kind, x=round(x, 2), z=round(z, 2), y=round(SEA + float(rng.uniform(-0.05, 0.05)), 2), yaw=round(yaw % 360, 1), zone="drift", s=s)
        if near and kind in ("a", "cracked", "big") and rng.uniform() < LEAN:
            # accavallata: un capo sul bordo o sulla vicina, l'altro sotto il pelo dell'acqua
            item["pitch"] = round(float(rng.uniform(3.0, 5.5) if kind != "a" else rng.uniform(6.0, 13.0)), 1)
            item["y"] = round(SEA + 0.12, 2)
        out.append(item)
        _, solid = sea.window(points)
        whole = sea.window(points)[0]
        sea.used[whole] |= solid
        ice[whole] |= solid
        return True

    water = ~sea.land
    for start, end, wanted, kinds, sizes, reach in BANDS:
        band = water & (sea.shore >= start) & (sea.shore < end)
        spots = np.argwhere(band)
        density = np.clip(wanted * (1 + (0.22 if start < 13 else 0.75) * patchy), 0.0, 0.92)
        near = start < 13
        for stage, (pool, tries, share) in enumerate(((kinds, 9000 if near else 2600, 0.90), (("a", "cracked") if near else ("a",), 5000 if near else 3200, 0.96), (("b", "a"), 6000 if near else 3200, 1.0))):
            for _ in range(tries):
                i, j = spots[rng.integers(len(spots))]
                box = (slice(max(0, i - reach * 2), i + reach * 2), slice(max(0, j - reach * 2), j + reach * 2))
                sea_here = water[box].sum()
                if sea.used[i, j] or ice[box].sum() + (0 if near else 120) > density[i, j] * share * sea_here:
                    continue
                x, z = sea.X0 + j / sea.K, sea.Z0 + i / sea.K
                kind = pool[min(len(pool) - 1, int(len(pool) * rng.uniform() ** 1.25))]
                turn = sea.current(x, z) + float(rng.normal(0, 13 if start < 28 else 24)) + (180 if rng.uniform() < 0.5 else 0)
                small = stage > 0 and kind != "cracked"
                s = float(rng.choice([0.55, 0.8, 1.05, 1.35] if small else sizes))
                lay(kind, x, z, turn, s, near, 1.03 if near else 1.12, 0.16 if near else 0.0)
    water_near = water & (sea.shore < 13)
    print("banchisa:", len(out), "lastre; coperti", {f"{a}-{b} m": round(float((ice & water & (sea.shore >= a) & (sea.shore < b)).sum() / (water & (sea.shore >= a) & (sea.shore < b)).sum()), 2) for a, b, *_ in BANDS}, water_near.sum() // 4, "m2 di riva")
    return out


def objects(ground):
    out = [dict(k="floe_sea_ice_camp", x=CX, z=CZ, yaw=0, zone="camp_seal", y=SEA)]
    out += [dict(k=k, x=round(x, 2), z=round(z, 2), yaw=yaw, zone="camp_seal", y=TOP, s=s) for k, x, z, yaw, s in GEAR]
    return out + _drift(ground)
