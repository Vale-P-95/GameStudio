#!/usr/bin/env python3
"""Hollow Plains: fonte unica del layout (capitolo 6, "The belly of the plain").

Da questo file escono, sempre coerenti tra loro:
  - hollow_plains_layout.json        POI, percorsi, arene, campi e oggetti posati (metri, schema Godot)
  - hollow_plains_height.r16         heightmap grezza (uint16 little-endian, 1536 x 1536)
  - hollow_plains_tint.png           colore del suolo e dell'erba, zona per zona (768 x 768, 2 m per pixel)
  - hollow_plains_zones.png          pesi delle zone per lo scatter: R prato, G brughiera, B grano
  - hollow_plains_map.png            mappa del livello con POI, percorsi e oggetti

Uso:  python3 gen_layout.py [--out DIR] [--install]
      --install scrive JSON e R16 anche in src/levels/hollow_plains/data/

Coordinate identiche a Godot: X est, Z sud (-Z = nord), Y su, 1 unita = 1 m, origine al
centro del terreno. Il documento di design e hollow-plains-level-design.md (sezione 9: quantita).
Dipende solo da numpy e Pillow. Stessa struttura di design/levels/cedar-deep/gen_layout.py.
"""
import argparse
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gen_borgo as borgo
import gen_places as places

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_DATA = os.path.join(HERE, "..", "..", "..", "src", "levels", "hollow_plains", "data")

N = 1536                     # campioni per lato = metri (6 x 6 regioni da 256)
HALF = N // 2
H_MIN, H_MAX = -20.0, 80.0   # intervallo di altezze dell'R16
PLAIN = 20.0                 # quota media dell'altopiano
SEED = 20261222
WALK_SPEED = 4.5             # m/s, da stillmere-level-design 5.1
ROAD_CLEAR = 3.5             # m liberi dall'asse di una strada

# ------------------------------------------------------------------ geometria
EMPTY_VILLAGE = dict(c=(-60, 300), r=70)
LIVED_VILLAGE = dict(c=(-300, 80), r=66)
SKY_EDGE = dict(c=(480, -250), r=110, h=13.0)
OPEN_ARENA = dict(c=(520, -300), r=150)
NW_HILL = dict(c=(-430, -380), r=64, h=26.0)
SCOOP = dict(c=(230, -560), r=125, depth=26.0)   # la conca scavata all'orizzonte del concept
STREAM = [(196, -452), (185, -410), (215, -330), (190, -190), (215, -60), (195, 80), (225, 230), (205, 400), (230, 700)]

# tavolati di roccia al bordo (concept: mesas all'orizzonte): centro, semiassi, altezza
MESAS = [
    dict(c=(-650, -610), size=(120, 80), h=30.0), dict(c=(-80, -690), size=(150, 60), h=26.0),
    dict(c=(690, -90), size=(55, 120), h=28.0), dict(c=(640, 560), size=(100, 90), h=30.0),
    dict(c=(-690, 330), size=(60, 130), h=27.0), dict(c=(-330, 680), size=(130, 60), h=22.0),
]
# boschetti: centro, raggio, alberi. Lontani dalle arene e dalle strade: chiudono le viste lunghe
GROVES = [
    ((-545, 290), 46, 16), ((-590, 70), 34, 10), ((330, 330), 44, 15), ((430, 110), 36, 12), ((50, -290), 40, 13),
    ((-130, -330), 48, 17), ((-260, -500), 40, 12), ((610, 90), 40, 12), ((350, 540), 48, 16), ((-400, 440), 44, 15),
    ((540, 380), 36, 11), ((-130, 520), 34, 11), ((130, 400), 30, 9), ((-70, 200), 20, 5), ((340, -300), 34, 10),
    ((-390, -140), 32, 9), ((60, -520), 36, 10),
]
# filari: da, a, passo (m). Bordano campi e strade
ROWS = [
    ((-446, 170), (-352, 220), 11), ((-440, -20), (-360, -36), 11), ((-222, 2), (-196, -34), 11), ((78, 232), (84, 300), 11),
    ((-205, 372), (-130, 384), 11), ((-150, 262), (-222, 205), 14), ((22, 640), (18, 520), 15), ((-210, 132), (-120, 134), 15),
]

# la salita al borgo (design/levels/hollow-plains/borgo-colle-design.md): via incassata sul sentiero della rovina,
# due campi, poggi di roccia e gruppi di alberi che incorniciano il colle
APPROACH = [(-262, -154), (-270, -161), (-294, -196), (-322, -238), (-343, -270), (-350, -281), (-364, -304)]
HILL_FIELDS = [dict(id="hill_field_1", c=(-300, -308), size=(32, 24), yaw=34),
               dict(id="hill_field_2", c=(-384, -250), size=(34, 24), yaw=28)]
# centro, raggio, altezza (m): pareti abbastanza ripide da far affiorare la roccia
KNOLLS = [((-330, -331), 15, 5.0), ((-384, -290), 13, 4.2), ((-296, -256), 17, 5.5), ((-372, -214), 20, 4.5), ((-268, -214), 14, 3.6)]
HILL_GROVES = [((-398, -272), 13, 7), ((-322, -344), 12, 6), ((-268, -270), 16, 9), ((-378, -196), 18, 9), ((-300, -180), 11, 5)]

# campi: centro, lati (m), rotazione (gradi). I solchi corrono lungo il lato x.
FIELDS = [
    dict(id="field_1", c=(-395, 20), size=(60, 44), yaw=12),
    dict(id="field_2", c=(-400, 135), size=(64, 48), yaw=-8),
    dict(id="field_3", c=(-300, 185), size=(56, 40), yaw=4),
    dict(id="field_4", c=(-255, -25), size=(50, 40), yaw=20),
    dict(id="field_5", c=(40, 262), size=(60, 48), yaw=-14),
    dict(id="field_6", c=(-165, 345), size=(48, 40), yaw=10),
]

# kind: road | trail | tracking | return
PATHS = {
    "entry_road": dict(kind="road", pts=[(0, 660), (0, 560), (-6, 470)] + places.SUNKEN_LANE),
    "empty_to_lived": dict(kind="road", pts=places.FARM_WEST + [(-195, 205), (-248, 118)] + places.EAST_LANE[::-1]),
    "lived_to_pasture": dict(kind="road", pts=places.EAST_LANE + [(-240, 108), (-225, 114), (-100, 120), (10, 145), (120, 160)]),
    "pasture_to_cellar": dict(kind="trail", pts=[(120, 160), (50, 78), (-60, 10), (-180, -60)]),
    "cellar_to_east": dict(kind="trail", pts=[(-180, -60), (-60, -58), (60, -25), (150, 0)]),
    "east_road": dict(kind="road", pts=[(150, 0), (250, -32), (350, -92), (450, -150)]),
    "to_sky_edge": dict(kind="trail", pts=[(450, -150), (472, -198), (480, -250)]),
    "to_open_arena": dict(kind="trail", pts=[(480, -250), (520, -300)]),
    "evening_return": dict(kind="return", pts=[(520, -300), (380, -190), (200, -70), (50, 78), (-100, 120)]),
    "stream_trail": dict(kind="tracking", pts=[(215, -60), (195, 80), (225, 230), (205, 400)]),
    "west_trail": dict(kind="tracking", pts=places.WEST_LANE + [(-440, 70), (-530, -20), (-540, -140)]),
    "ruin_trail": dict(kind="tracking", pts=[(-180, -60), (-270, -160)] + places.HILL_LANE),
    "scoop_trail": dict(kind="tracking", pts=[(150, 0), (120, -160), (130, -310), (165, -425)]),
}



def rounded(pts, times=3):
    """Arrotonda una spezzata (Chaikin) tenendo gli estremi: niente curve a gomito."""
    for _ in range(times):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out += [tuple(round(a[i] * k + b[i] * (1 - k), 1) for i in (0, 1)) for k in (0.75, 0.25)]
        pts = out + [pts[-1]]
    return pts


STREAM = rounded(STREAM)
for _p in PATHS.values():
    _p["pts"] = rounded(_p["pts"])

# percorso critico: ogni tratto e una scena del capitolo
LEGS = [
    ("1", "Strada d'ingresso al Villaggio Vuoto (6.1)", ["entry_road"]),
    ("2", "Dal Villaggio Vuoto al Villaggio Abitato (6.2)", ["empty_to_lived"]),
    ("3", "Dal consiglio al Pascolo del bonnacon (6.3)", ["lived_to_pasture"]),
    ("4", "Dal Pascolo alla Cantina (6.4)", ["pasture_to_cellar"]),
    ("5", "Dalla Cantina alla Strada Est, manticora (6.5)", ["cellar_to_east", "east_road"]),
    ("6", "Dal rifugio est al Margine del Cielo e all'Arena Aperta (6.6)", ["to_sky_edge", "to_open_arena"]),
    ("7", "Ritorno al rifugio, la sera amara (6.7, 6.8)", ["evening_return"]),
]


def poi(id, name, zone, phase, kind, x, z, r=8, quests=(), dialogue=(), lore=(), note=""):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=x, z=z, r=r,
                quests=list(quests), dialogue=list(dialogue), lore=list(lore), note=note)


# phase: L = nel capitolo 6, F = riservato. Id HP-xx provvisori: le quest non sono ancora nel registro.
POIS = [
    poi("HP01", "Entry Road", "Entry Road", "L", "entry", 0, 600, 8, note="Arrivo: una strada sola, il villaggio si vede gia"),
    poi("HP01b", "Leaning Signpost", "Entry Road", "L", "lore", -8, 478, 5, note="Cartello con le tacche: qualcuno contava le porte"),
    poi("HP02", "The Empty Village", "Empty Village", "L", "quest", -60, 300, 12, dialogue=["c6_empty_village"], note="Porte aperte, pane duro, nessuno. L'haetae siede sulla strada"),
    poi("HP02b", "Loom House", "Empty Village", "L", "lore", -92, 322, 6, note="Il telaio con la navetta a meta"),
    poi("HP03", "Council Hall", "Lived-in Village", "L", "quest", -300, 80, 12, dialogue=["c6_council"], note="La Sala dei Capifamiglia"),
    poi("HP03b", "Village Forge", "Lived-in Village", "L", "creature", -338, 70, 7, note="Bulgasari, seconda fase"),
    poi("HP04", "Bonnacon Pasture", "Pasture", "L", "creature", 120, 160, 12, dialogue=["c6_bonnacon"], note="Prateria aperta: lasciare spazio alla scia"),
    poi("HP04b", "The Lone Thorn", "Pasture", "L", "vista", 70, 190, 6, note="Albero di spine isolato, landmark"),
    poi("HP05", "The Cellar", "Cellar", "L", "quest", -180, -60, 10, dialogue=["c6_old_woman"], note="Granaio in rovina: la donna nascosta"),
    poi("HP05b", "Cellar Rest", "Cellar", "L", "rest", -196, -74, 6, note="Riposo"),
    poi("HP05c", "Roadside Shrine", "Cellar", "L", "lore", -20, -46, 5, note="Altarino con la campana"),
    poi("HP06", "East Road", "East Road", "L", "creature", 300, -62, 12, note="Arena della manticora: rettilineo tra l'erba"),
    poi("HP06b", "East Road Shelter", "East Road", "L", "rest", 400, -104, 8, note="Capanna: riposo prima del climax"),
    poi("HP06c", "End of the East Road", "East Road", "L", "quest", 450, -150, 8, dialogue=["c6_manticore_after"], note="Dopo la manticora"),
    poi("HP07", "Sky's Edge", "Sky's Edge", "L", "vista", 480, -250, 10, dialogue=["c6_khodumodumo_approach"], note="La scelta: campo aperto o farsi inghiottire"),
    poi("HP08", "The Open Field", "Open Arena", "L", "creature", 520, -300, 40, note="Khodumodumo in campo aperto. c6_inside e c6_belly_opened partono dal boss, non da qui"),
    poi("HP09", "The Shelter", "Shelter", "L", "rest", -100, 120, 9, dialogue=["c6_rest"], note="La sera amara"),
    poi("HP10", "Dry Stream Crossing", "Dry Stream", "L", "vista", 207, -20, 8, note="Letto secco: pista del basilisco"),
    poi("HP10b", "Basilisk Shallows", "Dry Stream", "L", "creature", 225, 230, 12, note="Basilisco: letto stretto a sassi"),
    poi("HP11", "Karkadann Flats", "West Flats", "F", "creature", -540, -140, 40, note="Karkadann, seconda fase"),
    poi("HP12", "The Ruined Tower-House", "North-west Hill", "L", "vista", -430, -380, 20, note="Casa-torre in rovina: landmark, facoltativa"),
    poi("HP13", "The Scooped Hollow", "North Plain", "L", "vista", 165, -430, 10, note="Conca scavata dal passaggio di Khodumodumo (dal concept)"),
    poi("HP14", "Crossroads", "Entry Road", "L", "lore", -195, 205, 6, note="Cippi di confine spostati: la terra contesa"),
    poi("HP15", "Halfway Cart", "Pasture", "L", "lore", -40, 22, 5, note="Un carro lasciato a meta strada"),
    poi("HP15b", "Bell in the Grass", "Pasture", "L", "lore", 88, 32, 5, note="Il campanaccio di una capra, senza la capra"),
    poi("HP16", "Return Cairn", "East Road", "L", "lore", 290, -130, 5, note="Tumulo sulla via del ritorno"),
]

ARENAS = dict(
    haetae=dict(id="haetae", center=[-52, 322], r=10, creature_size=[1.6, 1.8, 2.6], note="Nessuna arena: la prova e sulla strada"),
    bonnacon=dict(id="bonnacon", center=[125, 165], r=50, creature_size=[1.6, 2.0, 3.0], note="100 m aperti"),
    manticore=dict(id="manticore", center=[300, -62], r=45, creature_size=[1.8, 2.2, 3.6], note="40 m di erba su ogni lato"),
    basilisk=dict(id="basilisk", center=[225, 230], r=16, creature_size=[1.0, 1.0, 4.0], note="Letto del torrente"),
    karkadann=dict(id="karkadann", center=[-540, -140], r=40, creature_size=[2.2, 2.8, 4.2], note="Seconda fase"),
    bulgasari=dict(id="bulgasari", center=[-339, 76], r=8, creature_size=[1.4, 1.6, 2.2], note="Seconda fase"),
    khodumodumo=dict(id="khodumodumo", center=list(OPEN_ARENA["c"]), r=OPEN_ARENA["r"], creature_size=[60, 25, 40],
                     note="Campo aperto; la pancia e una scena separata"),
)


# ------------------------------------------------------------ geometria base
def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def fbm(seed, cell, octaves=4, persistence=0.5):
    rng = np.random.default_rng(seed)
    out = np.zeros((N, N), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = max(2, cell // (2 ** o))
        g = rng.random((N // c + 4, N // c + 4)).astype(np.float32)
        im = Image.fromarray(g).resize(((N // c + 4) * c,) * 2, Image.BICUBIC)
        out += (np.asarray(im)[c:c + N, c:c + N] - 0.5) * amp
        total += amp
        amp *= persistence
    return out / total * 2.0


def dist_to_polyline(X, Z, pts):
    d = np.full(np.shape(X), 1e9, dtype=np.float32)
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        dx, dz = x1 - x0, z1 - z0
        t = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz), 0, 1)
        d = np.minimum(d, np.hypot(X - (x0 + t * dx), Z - (z0 + t * dz)))
    return d


def box_blur(a, size):
    k = size // 2
    for axis in (0, 1):
        pad = [(k + 1, k) if i == axis else (0, 0) for i in (0, 1)]
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
        a = (np.take(c, range(size, c.shape[axis]), axis) - np.take(c, range(0, c.shape[axis] - size), axis)) / size
    return a.astype(np.float32)


def flatten(h, X, Z, cx, cz, r, margin):
    """Spiana un disco alla quota media del suo centro, con un raccordo di `margin` metri."""
    d = np.hypot(X - cx, Z - cz)
    level = float(h[d < max(8.0, r * 0.5)].mean())
    w = smoothstep(r + margin, r, d)
    return h * (1 - w) + level * w


def seat_walls(items, h):
    """Muri di contenimento e scale: la cima resta a filo del terreno che reggono, qualunque sia il piede.
    Le mura di cresta poggiano invece sul punto piu' basso della loro campata."""
    spec = dict(wall_retain_250=(2.5, 1.2, 0.12), wall_retain_120=(1.2, 1.2, 0.12), stairs_ramp=(2.5, 4.4, 0.0), stairs_worn=(3.25, 4.4, -0.14), stairs_wide=(1.0, 2.2, 0.0), stairs_borgo=(0.0, 0.0, 0.0))
    court = hill_top()                                             # le quote del borgo si contano da qui
    for i in items:
        a = math.radians(i["yaw"])
        if "span" in i:
            half = i.pop("span")
            i["y"] = round(min(sample_height(h, i["x"] + t * half * math.cos(a), i["z"] - t * half * math.sin(a)) for t in (-1, -0.5, 0, 0.5, 1)) + 0.25, 2)
        for k, (tall, back, lip) in spec.items():
            if i["k"].startswith(k) and "shelf" in i:              # borgo: la quota del ripiano e' nota
                i["y"] = round(court + i.pop("shelf") + lip - tall * i.get("s", 1.0), 2)
            elif i["k"].startswith(k) and "y" not in i:
                above = sample_height(h, i["x"] - back * math.sin(a), i["z"] - back * math.cos(a))
                i["y"] = round(above + lip - tall, 2)


def polygon_mask(poly):
    im = Image.new("L", (N, N))
    ImageDraw.Draw(im).polygon([(x + HALF, z + HALF) for x, z in poly], fill=255)
    return np.asarray(im, np.float32) / 255


def inside_polygon(X, Z, poly):
    """Punti della griglia dentro il poligono, senza il mezzo metro in piu' che aggiunge il disegno."""
    out = np.zeros(X.shape, bool)
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if z0 != z1:
            out ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / (z1 - z0) + x0)
    return out


def lay_ramp(h, X, Z, top, ramp):
    """Un sentiero in pendenza (o il letto del ruscello) scavato fra i ripiani."""
    gap, level = np.full_like(h, 1e9), np.zeros_like(h)
    for (u0, v0, y0), (u1, v1, y1) in zip(ramp["pts"], ramp["pts"][1:]):
        (x0, z0), (x1, z1) = borgo.world((u0, v0)), borgo.world((u1, v1))
        t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
        d = np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0))
        level, gap = np.where(d < gap, top + y0 + (y1 - y0) * t, level), np.minimum(gap, d)
    w = smoothstep(ramp["half"] + 1.4, ramp["half"], gap)
    h[:] = h * (1 - w) + level * w


HILL_TOP = []


def hill_top():
    """Quota zero del borgo (m): la media del colle prima dei ripiani."""
    return HILL_TOP[0]


def hill_shelves(h, X, Z):
    """Ripiani irregolari del borgo (gen_borgo.SHELVES): bordi netti dove c'e' un muro, scarpate erbose ai lati."""
    cx, cz = NW_HILL["c"]
    top = float(h[np.hypot(X - cx, Z - cz) < 18].mean())
    HILL_TOP[:] = [top]
    masks, total, mixed, closest = [], np.zeros_like(h), np.zeros_like(h), np.full_like(h, 1e9)
    for shelf in borgo.SHELVES:
        poly = [borgo.world(p) for p in shelf["poly"]]
        rim = dist_to_polyline(X, Z, poly + poly[:1])
        within = inside_polygon(X, Z, poly)
        away, level = np.where(within, 0.0, rim), top + shelf["level"]
        pull = 1 / (away + 0.3) ** 3                               # fuori dai ripiani comanda il piu' vicino
        total, mixed, closest = total + pull, mixed + pull * level, np.minimum(closest, away)
        masks.append((within, level))
    w = smoothstep(32.0, 0.0, closest)
    h[:] = h * (1 - w) + mixed / total * w
    for mask, level in masks:
        h[mask] = level
    # il masso del mastio: fianco dritto e ripido, solo gli orli smussati; sentieri e scale ci passano sopra
    keep = places.KEEP
    side = np.clip((keep["foot"] - np.hypot(X - keep["c"][0], Z - keep["c"][1])) / (keep["foot"] - keep["flat"]), 0, 1)
    h += keep["rise"] * (0.75 * side + 0.25 * side * side * (3 - 2 * side))
    for ramp in borgo.RAMPS:                                       # sentieri e letto del ruscello in pendenza
        lay_ramp(h, X, Z, top, ramp)
    for edge, deg, level in borgo.STAIRS:                          # pianerottolo in cima, il terreno segue la rampa da sotto
        (x0, z0), a = borgo.world(edge), math.radians(borgo.turn(deg))
        down, side = (X - x0) * math.sin(a) + (Z - z0) * math.cos(a), (X - x0) * math.cos(a) - (Z - z0) * math.sin(a)
        strip = np.abs(side) < 2.9
        h[strip & (down > -2.4) & (down <= -1.0)] = top + level
        under = strip & (down > -1.0) & (down < borgo.STAIR_RUN - 1.4)
        slope = top + level - 0.45 - borgo.STAIR_RISE * np.clip((down + 1.2) / borgo.STAIR_RUN, 0, 1)
        h[under] = slope[under]
        # verso il ruscello la sponda scende dolce, cosi' ci cresce l'erba
        bank = side * np.sign((borgo.world((edge[0] - 1, edge[1]))[0] - x0) * math.cos(a) - (borgo.world((edge[0] - 1, edge[1]))[1] - z0) * math.sin(a))
        w = np.where((bank > 2.8) & (down > -2.4) & (down < borgo.STAIR_RUN), smoothstep(6.6, 2.8, bank), 0.0)
        h[:] = h * (1 - w) + np.minimum(slope, top + level - 0.2) * w
    for ramp in borgo.SHOULDERS:                                   # dopo le scale, che spianano la sponda
        lay_ramp(h, X, Z, top, ramp)
    d = dist_to_polyline(X, Z, [borgo.world(p) for p in borgo.BROOK])
    h -= 0.45 * smoothstep(1.7, 0.5, d)


CRAG = dict(floor=16.0, drop=17.0, face=11.0, ledge=2.5)    # sperone di roccia sotto il borgo


def crag_mask():
    """Cio' che nel borgo deve restare dov'e': ripiani, muri, sentieri, ruscello e il masso del mastio."""
    im = Image.new("L", (N, N))
    d = ImageDraw.Draw(im)
    px = lambda p: (p[0] + HALF, p[1] + HALF)
    for shelf in borgo.SHELVES:
        d.polygon([px(borgo.world(p)) for p in shelf["poly"]], fill=255, outline=255)
    lines = [(borgo.LANE, 11), (borgo.BROOK[:11], 5)] + [(c, 7) for c in borgo.CRESTS] + [(w[3], 5) for w in borgo.WALLS]
    lines += [([q[:2] for q in r["pts"]], 8) for r in borgo.RAMPS]
    for line, width in lines:
        d.line([px(borgo.world(p)) for p in line], fill=255, width=width, joint="curve")
    d.line([px(p) for p in places.HILL_LANE], fill=255, width=11, joint="curve")
    (kx, kz), r = places.KEEP["c"], places.KEEP["spur"]
    d.ellipse([px((kx - r, kz - r)), px((kx + r, kz + r))], fill=255)
    return np.asarray(im) > 127


def crag(h, X, Z):
    """Fa del colle uno sperone: fuori dal borgo il terreno cade a picco fino alla pianura."""
    built = crag_mask()
    cx, cz = NW_HILL["c"]
    j0, i0, side = int(cx + HALF) - 170, int(cz + HALF) - 170, 340
    part = built[i0:i0 + side, j0:j0 + side]
    inner = part.copy()
    inner[1:-1, 1:-1] &= part[:-2, 1:-1] & part[2:, 1:-1] & part[1:-1, :-2] & part[1:-1, 2:]
    edge = np.argwhere(part & ~inner).astype(np.float32)
    cells = np.stack(np.mgrid[0:side, 0:side], -1).reshape(-1, 2).astype(np.float32)
    gap = np.concatenate([np.sqrt(((c[:, None] - edge[None]) ** 2).sum(-1).min(1))
                          for c in np.array_split(cells, 64)]).reshape(side, side)
    gap[part] = 0
    view = (slice(i0, i0 + side), slice(j0, j0 + side))
    # speroni e rientranze: il ciglio non e' un anello
    gap = np.maximum(gap + CRAG["ledge"] * 2.0 * fbm(SEED + 41, 48, 3)[view] * smoothstep(0, 6, gap), 0)
    a = math.radians(borgo.AXIS)
    v = (X[view] - borgo.HILL[0]) * math.sin(a) + (Z[view] - borgo.HILL[1]) * math.cos(a)
    soft = 1.0 - 0.6 * smoothstep(34.0, 58.0, v)                # verso valle, dove sale il sentiero, e' piu' dolce
    drop = CRAG["drop"] * soft * (0.35 * smoothstep(0.5, 3.5, gap) + 0.65 * smoothstep(5.0, CRAG["face"] + 3, gap))
    drop += 0.3 * np.clip(gap - CRAG["face"], 0, 60)
    low = np.minimum(h[view], CRAG["floor"] + 1.2 * fbm(SEED + 43, 32, 2)[view])
    fade = smoothstep(40.0, 72.0, gap)                          # lontano dal borgo la pianura resta la sua
    h[view] = np.maximum(h[view] - drop, low) * (1 - fade) + h[view] * fade


def crag_keeps():
    """Cerchi senza roccia automatica: solo sopra il borgo costruito, non sulle pareti dello sperone."""
    built = crag_mask()
    cx, cz = NW_HILL["c"]
    out = []
    for z in range(int(cz) - 100, int(cz) + 100, 6):
        for x in range(int(cx) - 100, int(cx) + 100, 6):
            if built[z + HALF - 3:z + HALF + 4, x + HALF - 3:x + HALF + 4].mean() > 0.6:
                out.append([x, z, 4.5])
    return out


def approach_land(h, X, Z):
    """Ondulazioni, un avvallamento, poggi e la via incassata nella piana sotto il borgo."""
    road = rounded(APPROACH)
    d_road = dist_to_polyline(X, Z, road)
    hill = np.hypot(X - NW_HILL["c"][0], Z - NW_HILL["c"][1])
    w = smoothstep(72.0, 105.0, hill) * smoothstep(175.0, 95.0, np.hypot(X + 328, Z + 262))
    for f in HILL_FIELDS:                                            # i campi restano piani
        w = w * smoothstep(max(f["size"]) * 0.55, max(f["size"]) * 0.55 + 14, np.hypot(X - f["c"][0], Z - f["c"][1]))
    h += w * (2.6 * fbm(SEED + 51, 96, 2) + 1.3 * fbm(SEED + 53, 40, 2))
    gully = rounded([(-398, -318), (-372, -283), (-352, -262), (-322, -256), (-296, -228), (-250, -232)])
    h -= 2.2 * w * smoothstep(13.0, 2.0, dist_to_polyline(X, Z, gully))
    for c, r, rise in KNOLLS:
        ragged = 1 + 0.9 * fbm(SEED + 57, 24, 3)
        for k, (du, dv, part) in enumerate(((0, 0, 1.0), (0.75, 0.35, 0.65), (-0.6, -0.5, 0.55))):    # tre gobbe, non una torta
            turn = c[0] * 0.13 + c[1] * 0.07
            x = c[0] + r * (du * math.cos(turn) - dv * math.sin(turn))
            z = c[1] + r * (du * math.sin(turn) + dv * math.cos(turn))
            d = np.hypot(X - x, Z - z) * ragged
            bump = rise * part * smoothstep(r * (1.25 - 0.25 * k), r * 0.3, d) * smoothstep(3.0, 9.0, d_road)
            lift = bump if k == 0 else np.maximum(lift, bump)
        h += lift
    # la via: fondo regolare e sponde alte, il terreno ai lati resta mosso
    soft = box_blur(box_blur(h, 11), 11)
    k = smoothstep(7.0, 2.5, d_road)
    ends = np.minimum(np.hypot(X - road[0][0], Z - road[0][1]), np.hypot(X - road[-1][0], Z - road[-1][1]))
    h[:] = h * (1 - k) + soft * k - 1.3 * smoothstep(5.2, 2.0, d_road) * smoothstep(0.0, 16.0, ends)


def build_height():
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)
    h = PLAIN + 13.0 * fbm(SEED, 384, 2) + 2.2 * fbm(SEED + 5, 96, 3) + 0.25 * fbm(SEED + 11, 12, 2)
    # colline basse al bordo: l'orizzonte resta lontano e il limite della mappa non si vede
    edge = (np.abs(X) ** 4 + np.abs(Z) ** 4) ** 0.25 + 130 * fbm(SEED + 21, 256, 2)
    h += 26 * smoothstep(600, 860, edge)
    for hill in (SKY_EDGE, NW_HILL):
        d = np.hypot(X - hill["c"][0], Z - hill["c"][1])
        h += hill["h"] * smoothstep(hill["r"] * 1.6, hill["r"] * 0.15, d)
    ragged = 0.22 * fbm(SEED + 31, 64, 3)
    for m in MESAS:                        # due gradoni, bordo frastagliato
        d = np.hypot((X - m["c"][0]) / m["size"][0], (Z - m["c"][1]) / m["size"][1]) + ragged
        h += m["h"] * (0.6 * smoothstep(1.0, 0.86, d) + 0.4 * smoothstep(0.66, 0.54, d))
    d = np.hypot(X - SCOOP["c"][0], Z - SCOOP["c"][1])
    h -= SCOOP["depth"] * smoothstep(SCOOP["r"], SCOOP["r"] * 0.55, d)
    h = flatten(h, X, Z, *EMPTY_VILLAGE["c"], EMPTY_VILLAGE["r"], 45)
    h = flatten(h, X, Z, *LIVED_VILLAGE["c"], LIVED_VILLAGE["r"], 45)
    h = flatten(h, X, Z, *NW_HILL["c"], 24, 20)
    h = flatten(h, X, Z, *OPEN_ARENA["c"], 28, 60)
    for f in FIELDS:
        h = flatten(h, X, Z, *f["c"], max(f["size"]) * 0.6, 18)
    for f in HILL_FIELDS:
        h = flatten(h, X, Z, *f["c"], max(f["size"]) * 0.55, 14)
    for cx, cz, r in [(-180, -60, 18), (-100, 120, 14), (400, -104, 10), (125, 165, 40)]:
        h = flatten(h, X, Z, cx, cz, r, 14)
    hill_shelves(h, X, Z)
    crag(h, X, Z)
    ds = dist_to_polyline(X, Z, STREAM)
    h -= 3.2 * smoothstep(11.0, 4.0, ds)
    soft = box_blur(box_blur(h, 15), 15)
    for p in PATHS.values():
        if p["kind"] in ("road", "trail"):
            w = smoothstep(8.0, 2.5, dist_to_polyline(X, Z, p["pts"])) * 0.9
            h = h * (1 - w) + soft * w
    d = dist_to_polyline(X, Z, rounded(places.SUNKEN["pts"]))       # via incassata, sfuma ai due capi
    ends = np.minimum(np.hypot(X - places.SUNKEN["pts"][0][0], Z - places.SUNKEN["pts"][0][1]),
                      np.hypot(X - places.SUNKEN["pts"][-1][0], Z - places.SUNKEN["pts"][-1][1]))
    h -= places.SUNKEN["drop"] * smoothstep(places.SUNKEN["half"] + places.SUNKEN["bank"], places.SUNKEN["half"], d) * smoothstep(0, 14, ends)
    for t in places.TERRACES:                                       # bordo netto: lo tiene il muro
        h += t["rise"] * polygon_mask(t["poly"])
    approach_land(h, X, Z)
    return np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32)


def build_zones(items):
    """Pesi 0-1 delle zone (prato, brughiera, grano, terra bruciata, gesso) e colore del suolo."""
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)
    broad, fine = fbm(SEED + 41, 192, 3), fbm(SEED + 43, 48, 3)

    def near(c, r0, r1, wobble=70):
        return smoothstep(r1, r0, np.hypot(X - c[0], Z - c[1]) + wobble * (broad + 0.5 * fine))

    meadow = smoothstep(75, 18, dist_to_polyline(X, Z, STREAM) + 40 * broad + 20 * fine)
    for v in (EMPTY_VILLAGE, LIVED_VILLAGE):
        meadow = np.maximum(meadow, 0.8 * near(v["c"], 60, 150))
    for c, r, _ in GROVES + HILL_GROVES:
        meadow = np.maximum(meadow, 0.9 * near(c, r * 0.8, r + 34, 30))
    meadow = np.maximum(meadow, 0.75 * smoothstep(0.12, 0.42, broad + 0.35 * fine))   # chiazze nella pianura
    heath = np.maximum(near(NW_HILL["c"], 150, 330), near((-60, -470), 120, 300))
    wheat = np.maximum(near((-330, 400), 130, 300), near((300, 420), 110, 260))
    scorched = near((520, -290), 130, 300)
    chalk = near(SCOOP["c"], SCOOP["r"] * 0.9, SCOOP["r"] * 1.15, 12)
    tint = np.ones((N, N, 3), np.float32) * np.array([0.87, 0.95, 1.0])
    for weight, col in [(smoothstep(-0.1, -0.5, broad), (0.78, 0.78, 0.88)), (wheat, (0.96, 1.0, 0.92)), (heath, (0.70, 0.80, 1.0)),
                        (meadow, (0.66, 0.92, 0.72)), (scorched, (0.80, 0.66, 0.66)), (chalk, (0.96, 1.0, 1.0))]:
        w = np.clip(weight, 0, 1)[..., None]
        tint = tint * (1 - w) + np.array(col) * w
    tint = np.clip(tint * (1 + 0.10 * fine[..., None]), 0, 1)
    for line, r, col, force in borgo.greens():                       # ruscello, piede dei muri, orti: erba fresca
        w = (force * smoothstep(r, r * 0.35, dist_to_polyline(X, Z, line) + 1.2 * fine))[..., None]
        tint = tint * (1 - w) + np.array(col) * w
    # la terra battuta (strade, piazze, sotto gli edifici) tiene il suo colore, appena raffreddato
    earth = np.zeros((N, N), np.float32)
    for p in PATHS.values():
        if p["kind"] in ("road", "trail"):
            earth = np.maximum(earth, smoothstep(6.0, 2.5, dist_to_polyline(X, Z, p["pts"])))
    for area in places.PAVED:                                        # e il selciato resta chiaro
        earth = np.maximum(earth, polygon_mask(area["poly"]))
    earth = np.maximum(earth, smoothstep(3.6, 1.4, dist_to_polyline(X, Z, rounded(APPROACH)) + 0.8 * fine))
    spots = [(*EMPTY_VILLAGE["c"], 20), (*LIVED_VILLAGE["c"], 19)] + [(i["x"], i["z"], TRODDEN[i["k"]] * i.get("s", 1.0)) for i in items if i["k"] in TRODDEN]
    for x, z, r in spots:
        i, j, k = int(z) + HALF, int(x) + HALF, int(r) + 8
        cut = (slice(max(i - k, 0), i + k), slice(max(j - k, 0), j + k))
        earth[cut] = np.maximum(earth[cut], smoothstep(r + 5, r - 1, np.hypot(X[cut] - x, Z[cut] - z)))
    tint = tint * (1 - earth[..., None]) + np.array([0.90, 0.93, 1.0]) * earth[..., None]
    for area in places.PAVED:                                        # selciato di pietra chiara, non arancione
        m = polygon_mask(area["poly"])[..., None] * (1 if area["layer"] == "stone" else 0)
        tint = tint * (1 - m) + np.array([0.84, 0.92, 1.0]) * (1 + 0.10 * fine[..., None]) * m
    clear = 1 - np.clip(scorched + chalk, 0, 1)
    return tint, np.stack([meadow * clear, heath * clear, wheat * (1 - meadow) * clear], -1)


def save_map(a, step, path):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    im.resize((N // step, N // step), Image.BOX).save(path)


def sample_height(h, x, z):
    j = min(max(int(round(x + HALF)), 0), N - 1)
    i = min(max(int(round(z + HALF)), 0), N - 1)
    return float(h[i, j])


# ----------------------------------------------------------- oggetti posati
class Placer:
    """Posa gli oggetti senza sovrapposizioni e fuori dalle strade. Deterministico."""

    def __init__(self):
        self.rng = random.Random(SEED)
        self.items = []
        self.discs = []

    def free(self, x, z, r, road=True):
        if not all(math.hypot(x - a, z - b) > r + c for a, b, c in self.discs):
            return False
        return not road or near_road(x, z) >= r + ROAD_CLEAR

    def put(self, k, x, z, yaw=0.0, r=0.0, zone="", s=1.0):
        item = dict(k=k, x=round(x, 2), z=round(z, 2), yaw=round(yaw % 360, 1), zone=zone)
        if s != 1.0:
            item["s"] = round(s, 2)
        self.items.append(item)
        if r > 0:
            self.discs.append((x, z, r))

    def scatter(self, k, count, center, r0, r1, r, zone, face=None, s=(1.0, 1.0), road=True, sector=(0, 360)):
        placed = 0
        for _ in range(count * 200):
            if placed == count:
                return
            a = math.radians(self.rng.uniform(*sector))
            d = math.sqrt(self.rng.uniform(r0 * r0, r1 * r1))
            x, z = center[0] + d * math.sin(a), center[1] + d * math.cos(a)
            if not self.free(x, z, r, road):
                continue
            yaw = self.rng.uniform(0, 360)
            if face:
                yaw = facing(x, z, *face) + self.rng.uniform(-14, 14)
            self.put(k, x, z, yaw, r, zone, self.rng.uniform(*s))
            placed += 1
        raise SystemExit("non c'e posto per %d x %s in %s (posati %d)" % (count, k, zone, placed))


def facing(x, z, tx, tz):
    """Rotazione Y (gradi) che porta il fronte (+Z locale) verso il punto."""
    return math.degrees(math.atan2(tx - x, tz - z))


def fence_line(pl, a, b, zone, gap=0.0, module=3.0):
    """Staccionata da a a b a moduli di 3 m; `gap` = quota di moduli mancanti."""
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / module)
    yaw = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(n):
        t = (i + 0.5) / n
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if near_road(x, z) < 4.0 or pl.rng.random() < gap:
            continue
        pl.put(pl.rng.choice(("fence_a", "fence_b", "fence_a", "fence_broken")), x, z, yaw, 0.0, zone)


def rect_corners(c, size, yaw):
    a = math.radians(yaw)
    out = []
    for sx, sz in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        lx, lz = sx * size[0] / 2, sz * size[1] / 2
        out.append((c[0] + lx * math.cos(a) + lz * math.sin(a), c[1] - lx * math.sin(a) + lz * math.cos(a)))
    return out


def near_road(x, z):
    """Distanza dall'asse della strada piu' vicina, piste comprese (non la via del ritorno)."""
    best = 1e9
    for p in PATHS.values():
        if p["kind"] == "return":
            continue
        for (x0, z0), (x1, z1) in zip(p["pts"][:-1], p["pts"][1:]):
            dx, dz = x1 - x0, z1 - z0
            t = min(max(((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz), 0.0), 1.0)
            best = min(best, math.hypot(x - x0 - t * dx, z - z0 - t * dz))
    return best


def place_objects():
    pl = Placer()
    rng = pl.rng
    for f in FIELDS:                       # i campi prenotano il posto prima di tutto il resto
        pl.discs.append((*f["c"], min(f["size"]) * 0.62))

    # --- Luoghi d'insieme: i due villaggi e il borgo sotto la rovina (gen_places.py)
    ev, lv = EMPTY_VILLAGE["c"], LIVED_VILLAGE["c"]
    places.empty_village(pl, near_road)
    places.lived_village(pl, near_road)
    places.hill_hamlet(pl, near_road)
    kinds = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/levels/hollow_plains/data/hollow_plains_objects.json")))["kinds"]
    for zone, density in (("lived_village", 1.0), ("empty_village", 0.6), ("nw_hill", 0.7)):
        places.dress_fronts(pl, zone, near_road, lambda i: places.doorsteps(i, kinds[i["k"]]), density)

    places.vary_gardens(pl)

    # --- Campi: solchi, recinti con varchi, covoni, spaventapasseri, cippi
    for f in FIELDS:
        zone = f["id"]
        corners = rect_corners(f["c"], (f["size"][0] + 6, f["size"][1] + 6), f["yaw"])
        for i in range(4):
            fence_line(pl, corners[i], corners[(i + 1) % 4], zone, gap=0.45)
            pl.put("boundary_stone", *corners[i], rng.uniform(0, 360), 0.6, zone)
        a = math.radians(f["yaw"])
        for _ in range(2):
            lx, lz = rng.uniform(-0.35, 0.35) * f["size"][0], rng.uniform(-0.35, 0.35) * f["size"][1]
            pl.put("scarecrow", f["c"][0] + lx * math.cos(a) + lz * math.sin(a),
                   f["c"][1] - lx * math.sin(a) + lz * math.cos(a), rng.uniform(0, 360), 0.0, zone)
        far = max(f["size"]) * 0.6
        pl.scatter("haystack", 14, f["c"], far, far + 30, 1.3, zone, s=(0.8, 1.25))
        pl.scatter("hay_bale", 6, f["c"], far, far + 26, 0.8, zone)
        pl.scatter("plough", 1, f["c"], far, far + 12, 1.5, zone)
    for spot in [(-440, 80), (90, 305), (-215, 330)]:
        pl.scatter("barn", 1, spot, 0, 25, 8.0, "fields")

    # --- Strada d'ingresso
    zone = "entry_road"
    pl.put("signpost", -8, 478, 160, 0.8, zone)
    pl.put("cart", 11, 520, 200, 2.6, zone)
    fence_line(pl, (-9, 560), (-15, 440), zone, gap=0.5)
    fence_line(pl, (9, 470), (-14, 385), zone, gap=0.6)
    pl.scatter("thorn_tree", 4, (0, 500), 20, 90, 2.5, zone, s=(0.9, 1.6))
    pl.scatter("boundary_stone", 5, (0, 520), 6, 60, 0.8, zone)

    # --- Pascolo: resta aperto al centro (scia del bonnacon)
    pl.discs.append((125, 165, 46))
    zone = "pasture"
    pl.put("thorn_tree", 70, 190, 40, 3.0, zone, 2.0)
    pl.scatter("trough", 2, (125, 165), 48, 60, 1.6, zone)
    pl.scatter("pen", 1, (125, 165), 56, 80, 8.0, zone)
    pl.scatter("barn", 1, (125, 165), 60, 85, 8.0, zone)
    pl.scatter("haystack", 8, (125, 165), 50, 90, 1.3, zone)
    pl.scatter("thorn_tree", 3, (125, 165), 55, 95, 2.5, zone, s=(0.8, 1.5))

    # --- Rifugio (6.8) e crocevia
    zone = "shelter"
    pl.put("hut", -100, 131, 180, 4.0, zone)
    pl.scatter("woodpile", 2, (-100, 125), 6, 16, 1.4, zone)
    pl.scatter("table_set", 1, (-100, 125), 6, 18, 2.6, zone)
    pl.put("signpost", -190, 199, 40, 0.8, "crossroads")
    pl.scatter("boundary_stone", 7, (-195, 205), 5, 22, 0.8, "crossroads")
    pl.put("cart", -34, 28, 250, 2.6, "crossroads")

    # --- Cantina (6.4)
    zone = "cellar"
    pl.put("granary_ruin", -186, -72, facing(-186, -72, -180, -60), 7.0, zone)
    pl.put("cellar_hatch", -176, -70, 30, 1.6, zone)
    pl.scatter("barrel", 8, (-182, -66), 7, 20, 0.6, zone)
    pl.scatter("cart", 1, (-182, -66), 10, 26, 2.6, zone)
    pl.scatter("rubble", 6, (-182, -66), 8, 24, 1.2, zone)
    pl.scatter("thorn_tree", 2, (-182, -66), 20, 50, 2.5, zone, s=(0.9, 1.6))
    fence_line(pl, (-205, -40), (-165, -38), zone, gap=0.4)
    pl.put("shrine", -20, -46, facing(-20, -46, -20, -56), 1.0, zone)

    # --- Strada Est (6.5): torri, capanna, ossa
    zone = "east_road"
    pl.put("watchtower", 158, 16, 200, 3.0, zone)
    pl.put("watchtower", 262, -52, 20, 3.0, zone)
    pl.put("watchtower", 340, -72, 210, 3.0, zone)
    pl.put("watchtower", 462, -138, 230, 3.0, zone)
    pl.put("hut", 404, -112, facing(404, -112, 400, -121), 4.0, zone)
    pl.put("shrine", 160, -10, 0, 1.0, zone)
    pl.put("signpost", 145, 6, 280, 0.8, zone)
    pl.scatter("bones", 9, (310, -66), 8, 60, 1.0, zone)
    pl.scatter("thorn_tree", 6, (300, -62), 48, 110, 2.5, zone, s=(0.8, 1.5))
    pl.scatter("boundary_stone", 8, (300, -62), 10, 110, 0.8, zone)
    pl.scatter("cart", 1, (300, -62), 12, 30, 2.6, zone)

    # --- Margine del Cielo: solo pietre erette
    for i in range(12):
        a = math.radians(i * 30 + rng.uniform(-6, 6))
        pl.put("standing_stone", 480 + 26 * math.sin(a), -250 + 26 * math.cos(a), rng.uniform(0, 360), 1.0,
               "sky_edge", rng.uniform(0.7, 1.35))
    pl.scatter("bones", 6, OPEN_ARENA["c"], 40, 120, 1.0, "open_arena")
    pl.put("rubble", 290, -136, 0, 1.4, "open_arena", 1.4)

    # --- Torrente secco
    zone = "dry_stream"
    pl.put("plank_bridge", 207, -18.3, 17, 0.0, zone)
    for i in range(110):
        seg = rng.randrange(1, len(STREAM) - 2)
        if STREAM[seg][1] > 560:
            continue
        t = rng.random()
        x = STREAM[seg][0] * (1 - t) + STREAM[seg + 1][0] * t + rng.uniform(-9, 9)
        z = STREAM[seg][1] * (1 - t) + STREAM[seg + 1][1] * t
        if pl.free(x, z, 1.2, road=False) and math.hypot(x - 207, z + 18) > 9:
            pl.put("boulder", x, z, rng.uniform(0, 360), 1.0, zone, rng.uniform(0.35, 1.0))

    pl.scatter("rubble", 10, NW_HILL["c"], 11, 27, 1.2, "nw_hill", s=(0.7, 1.4))
    pl.scatter("thorn_tree", 3, NW_HILL["c"], 70, 100, 2.5, "nw_hill", s=(0.9, 1.6))

    # --- Boschetti, filari, alberi lungo il torrente e attorno alle case
    keep_open = [(a["center"], a["r"] + 6) for a in ARENAS.values()] + [(SKY_EDGE["c"], 60)]
    def tree(x, z, zone, r, road=True):
        if not pl.free(x, z, r, road) or any(math.hypot(x - c[0], z - c[1]) < k for c, k in keep_open):
            return False
        pl.put("tree_gold" if rng.random() < 0.3 else "tree_green", x, z, rng.uniform(0, 360), r, zone, rng.uniform(0.6, 1.15))
        return True
    for c, radius, count in GROVES:
        for _ in range(count * 12):
            if count == 0:
                break
            a, d = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
            count -= tree(c[0] + d * math.cos(a), c[1] + d * math.sin(a), "grove", 2.6)
    for a, b, step in ROWS:
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / step)
        for i in range(n + 1):
            tree(a[0] + (b[0] - a[0]) * i / n + rng.uniform(-0.8, 0.8), a[1] + (b[1] - a[1]) * i / n + rng.uniform(-0.8, 0.8), "row", 1.5)
    for (x0, z0), (x1, z1) in zip(STREAM[:-1], STREAM[1:]):
        for _ in range(max(1, int(math.hypot(x1 - x0, z1 - z0) / 14))):
            t, side = rng.random(), rng.choice((-1, 1)) * rng.uniform(10, 24)
            if -400 < z0 < 600 and rng.random() < 0.7:
                tree(x0 + (x1 - x0) * t + side, z0 + (z1 - z0) * t, "dry_stream", 2.6)
    for c, r0, r1, count in [(ev, 52, 84, 8), (lv, 54, 88, 9), ((-100, 128), 10, 30, 3), ((-195, 205), 8, 26, 2), ((-20, -46), 6, 16, 1)]:
        for _ in range(count * 30):
            if count == 0:
                break
            a, d = rng.uniform(0, 2 * math.pi), rng.uniform(r0, r1)
            count -= tree(c[0] + d * math.cos(a), c[1] + d * math.sin(a), "village_trees", 2.6)

    # --- La pianura: alberi di spine, mulino sulla cresta, sassi
    pl.discs += [(*EMPTY_VILLAGE["c"], 60), (*LIVED_VILLAGE["c"], 60)]    # niente massi nelle piazze
    pl.put("windmill_wood", 20, 420, 200, 6.0, "plain")
    pl.scatter("thorn_tree", 14, (0, 0), 120, 620, 2.5, "plain", s=(0.8, 1.7))
    pl.scatter("boulder", 60, (0, 0), 80, 640, 1.8, "plain", s=(0.4, 1.4))
    for m in MESAS:                        # frane ai piedi dei tavolati
        for _ in range(16):
            a, k = rng.uniform(0, 2 * math.pi), rng.uniform(1.0, 1.3)
            x, z = m["c"][0] + m["size"][0] * k * math.cos(a), m["c"][1] + m["size"][1] * k * math.sin(a)
            if max(abs(x), abs(z)) < HALF - 20 and pl.free(x, z, 2.0):
                pl.put("boulder", x, z, rng.uniform(0, 360), 2.0, "mesa", rng.uniform(1.0, 3.0))
    pl.scatter("rubble", 10, SCOOP["c"], 112, 140, 1.2, "scoop", s=(0.8, 1.8))

    # --- La salita al borgo: in coda, cosi' il resto della mappa non si rimescola
    zone = "hill_approach"
    road = rounded(APPROACH)
    for f in HILL_FIELDS:
        corners = rect_corners(f["c"], (f["size"][0] + 5, f["size"][1] + 5), f["yaw"])
        for i in range(4):
            fence_line(pl, corners[i], corners[(i + 1) % 4], zone, gap=0.4)
            pl.put("boundary_stone", *corners[i], rng.uniform(0, 360), 0.6, zone)
        pl.scatter("haystack", 5, f["c"], max(f["size"]) * 0.6, max(f["size"]) * 0.6 + 12, 1.3, zone, s=(0.8, 1.2))
        pl.scatter("sheaf", 9, f["c"], 4, min(f["size"]) * 0.45, 0.6, zone, road=False)
        pl.put("scarecrow", f["c"][0] + rng.uniform(-6, 6), f["c"][1] + rng.uniform(-5, 5), rng.uniform(0, 360), 0.0, zone)
    # muretti a secco in cima alle sponde, rotti qua e la'; massi e pietre al piede
    for side in (-1, 1):
        for x, z, ux, uz in places.along(road, 3.0, 4.0):
            px, pz = x - side * uz * 4.7, z + side * ux * 4.7
            patch = math.sin(x * 0.11 + side * 2.1) + math.sin(z * 0.073)
            if patch < -0.55 or not pl.free(px, pz, 0.4, road=False):
                continue
            k = "drystone_broken" if patch < -0.2 else rng.choice(("drystone_a", "drystone_b", "wall_low_straight"))
            pl.put(k, px, pz, -math.degrees(math.atan2(uz, ux)), 0.4, zone)
        for x, z, ux, uz in places.along(road, 3.05, 2.0):     # cordoli: il lato strada e' +Z del modello
            px, pz = x - side * uz * 1.9, z + side * ux * 1.9
            if rng.random() < 0.12:
                continue
            pl.put(rng.choice(("kerb_stones_a", "kerb_stones_b")), px, pz,
                   -math.degrees(math.atan2(uz, ux)) + (180 if side == 1 else 0), 0.0, zone)
        for x, z, ux, uz in places.along(road, 7.0, 3.5 + side):
            off = rng.uniform(2.8, 3.6)
            pl.put("field_rocks", x - side * uz * off, z + side * ux * off, rng.uniform(0, 360), 0.0, zone, rng.uniform(0.45, 0.9))
    for k, x, z in [("waymark_cairn", -263, -165), ("milestone", -297, -194), ("milestone", -346, -266), ("waymark_cairn", -360, -301)]:
        near = min(places.along(road, 0.5), key=lambda q: math.hypot(q[0] - x, q[1] - z))
        away = 1 if (x - near[0]) * -near[3] + (z - near[1]) * near[2] >= 0 else -1
        pl.put(k, near[0] - away * near[3] * 3.4, near[1] + away * near[2] * 3.4, rng.uniform(0, 360), 0.9, zone)
    for f in HILL_FIELDS:                     # il grano: file di ciuffi con un margine e qualche vuoto
        a = math.radians(f["yaw"])
        w, d = f["size"][0] - 4, f["size"][1] - 4
        for i in range(int(w / 2.1) + 1):
            for j in range(int(d / 2.1) + 1):
                lx, lz = -w / 2 + i * 2.1 + rng.uniform(-0.3, 0.3), -d / 2 + j * 2.1 + rng.uniform(-0.3, 0.3)
                x, z = f["c"][0] + lx * math.cos(a) + lz * math.sin(a), f["c"][1] - lx * math.sin(a) + lz * math.cos(a)
                if rng.random() < 0.06 or dist_to_polyline(np.float32(x), np.float32(z), road) < 6.0:
                    continue
                k = "wheat_clump_b" if rng.random() < 0.35 else "wheat_clump_a"
                pl.put(k, x, z, f["yaw"] + rng.uniform(-12, 12), 0.0, zone, rng.uniform(0.85, 1.1))
    for i, (c, r, rise) in enumerate(KNOLLS):  # la roccia affiora sul fianco che guarda la via
        near = min(places.along(road, 1.0), key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))
        ux, uz = near[0] - c[0], near[1] - c[1]
        length = math.hypot(ux, uz) or 1.0
        x, z = c[0] + ux / length * r * 0.55, c[1] + uz / length * r * 0.55
        k = "outcrop_a"                     # outcrop_b, alto e stretto, da lontano sembra una pila di vasi
        pl.put(k, x, z, math.degrees(math.atan2(ux, uz)) + rng.uniform(-20, 20), 3.2, zone, rng.uniform(1.0, 1.45))
        pl.put("outcrop_a", c[0] - ux / length * r * 0.2, c[1] - uz / length * r * 0.2, rng.uniform(0, 360), 3.2, zone, rng.uniform(0.7, 1.0))
    for c, r, rise in KNOLLS:
        pl.scatter("boulder", 7, c, r * 0.6, r * 1.25, 1.6, zone, s=(0.5, 1.6))
        pl.scatter("boulder", 4, c, r * 1.1, r * 1.6, 0.8, zone, s=(0.25, 0.6))
    for c, radius, count in HILL_GROVES:
        for _ in range(count * 14):
            if count == 0:
                break
            a, d = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
            count -= tree(c[0] + d * math.cos(a), c[1] + d * math.sin(a), zone, 2.4)
    for c in [(-300, -215), (-352, -296), (-318, -205), (-392, -232)]:
        pl.scatter("thorn_tree", 2, c, 0, 14, 2.2, zone, s=(0.8, 1.7))
    pl.scatter("boulder", 22, (-330, -262), 8, 85, 1.4, zone, s=(0.35, 1.1))
    return pl.items


# raggio di terra battuta sotto gli edifici: niente erba dentro le case (m)
TRODDEN = dict({k: round(max(abs(v) for v in f) + 0.9, 1) for k, f in places.FOOT.items()},
               watchtower=3.0, hut=4.6, granary_ruin=4.4, pen=6.5, table_set=2.0, well=2.6)


# --------------------------------------------------------------- verifiche
def poly_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))


def critical_path():
    legs = []
    for num, name, keys in LEGS:
        pts = []
        for k in keys:
            seg = PATHS[k]["pts"]
            pts += seg if not pts else seg[1:]
        legs.append(dict(leg=num, name=name, length_m=int(round(poly_len(pts))), pts=[list(p) for p in pts]))
    return legs


def poi_coverage(crit):
    """Distanza massima dal percorso critico al POI piu vicino (regola: un POI ogni 30 s di cammino)."""
    worst, where = 0.0, None
    for leg in crit:
        for (x0, z0), (x1, z1) in zip(leg["pts"][:-1], leg["pts"][1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 10))
            for i in range(n + 1):
                x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
                d = min(math.hypot(x - p["x"], z - p["z"]) for p in POIS if p["phase"] == "L")
                if d > worst:
                    worst, where = d, (round(x), round(z))
    return worst, where


# ------------------------------------------------------------------- mappa
KIND_COL = dict(quest="#d9a21b", lore="#3c6fb0", rest="#2f9e5f", creature="#c0392b", vista="#7d5ba6", entry="#222222")
PATH_COL = {"road": ("#7a4a24", 5), "trail": ("#8a6a3a", 3), "tracking": ("#d98a2b", 2), "return": ("#5a8a2a", 2)}


def draw_map(h, items, path):
    t = (h - h.min()) / (h.max() - h.min())
    gy, gx = np.gradient(h)
    shade = np.clip(0.85 - (gx + gy) * 0.9, 0.55, 1.15)[..., None]
    img = (np.array([196, 160, 92]) * (1 - t[..., None]) + np.array([226, 206, 160]) * t[..., None]) * shade
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    font = ImageFont.load_default(17)

    def P(p):
        return (p[0] + HALF, p[1] + HALF)

    dr.line([P(p) for p in STREAM], fill="#8c8478", width=14)
    for f in FIELDS:
        dr.polygon([P(p) for p in rect_corners(f["c"], f["size"], f["yaw"])], fill="#7a4a30")
    for p in PATHS.values():
        dr.line([P(q) for q in p["pts"]], fill=PATH_COL[p["kind"]][0], width=PATH_COL[p["kind"]][1])
    for a in ARENAS.values():
        (x, z), r = P(a["center"]), a["r"]
        dr.ellipse((x - r, z - r, x + r, z + r), outline="#c0392b", width=2)
    for it in items:
        r = 4 if it["k"] in places.FOOT else 1.5
        x, z = P((it["x"], it["z"]))
        dr.rectangle((x - r, z - r, x + r, z + r), fill="#3b2a1c")
    for p in POIS:
        x, z = P((p["x"], p["z"]))
        dr.ellipse((x - 7, z - 7, x + 7, z + 7), fill=KIND_COL[p["kind"]], outline="white", width=2)
        dr.text((x + 10, z - 10), p["id"] + " " + p["name"], fill="#1b1b1b", font=font, stroke_width=3, stroke_fill="#f3efe2")
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args()
    items = place_objects()
    problems = places.check(items, near_road)
    if problems:
        raise SystemExit("pianta da correggere:\n  " + "\n  ".join(problems))
    h = build_height()
    crit = critical_path()
    seat_walls(items, h)
    for i in items:                        # gli affioramenti escono dal terreno, non ci stanno appoggiati
        if i["k"].startswith("outcrop_"):
            i["y"] = round(sample_height(h, i["x"], i["z"]) - 0.65 * i.get("s", 1.0), 2)
    worst, where = poi_coverage(crit)
    pois = [dict(p, y=round(sample_height(h, p["x"], p["z"]), 2)) for p in POIS]
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="6 x 6", vertex_spacing=1.0, height_range=[H_MIN, H_MAX],
                     r16_file="hollow_plains_height.r16", import_position=[-HALF, 0, -HALF], water_level_y=None),
        stream=dict(name="Dry Stream", width_m=11, pts=[list(p) for p in STREAM]),
        lanes=[dict(id="hill_lane", width_m=1.7, pts=[list(borgo.world(p)) for p in borgo.LANE]),
               dict(id="hill_road", width_m=2.8, pts=[list(p) for p in rounded(APPROACH)])],
        no_cliffs=crag_keeps(),
        lines=dict(**borgo.green_lines(lambda x, z: any(places.gap(i, x, z) < 0.5 for i in items if i["k"] in places.FOOT and i["zone"] == "nw_hill")),
                   house_foot=places.house_feet(items, near_road)),
        fires=[list(fire) for fire in places.FIRES],
        lamps=[list(lamp) for lamp in places.LAMPS],
        smokes=places.smokes(items),
        worn=borgo.worn(random.Random(SEED + 77)) + places.ruts(places.WEST_LANE[2:7]) + places.ruts(rounded(APPROACH), strength=0.75),
        brooks=[dict(id="hill_brook", width_m=0.95, pts=[list(borgo.world(p)) for p in borgo.BROOK])],
        fields=[dict(id=f["id"], c=list(f["c"]), size=list(f["size"]), yaw=f["yaw"]) for f in FIELDS + HILL_FIELDS],
        villages=[dict(id="empty_village", c=list(EMPTY_VILLAGE["c"]), r=26), dict(id="lived_village", c=list(LIVED_VILLAGE["c"]), r=10)],
        trodden=[[i["x"], i["z"], round(TRODDEN[i["k"]] * i.get("s", 1.0), 1)] for i in items if i["k"] in TRODDEN],
        paved=[dict(layer=p["layer"], poly=[[round(c, 1) for c in q] for q in p["poly"]]) for p in places.PAVED],
        paths={k: dict(kind=v["kind"], length_m=int(round(poly_len(v["pts"]))), pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=pois, inkwells=[], arenas=ARENAS,
        critical_path=crit, critical_path_total_m=sum(c["length_m"] for c in crit),
        max_distance_to_poi_m=round(worst), walk_speed_mps=WALK_SPEED, objects=items,
    )
    outs = [a.out] + ([GAME_DATA] if a.install else [])
    for out in outs:
        os.makedirs(out, exist_ok=True)
    draw_map(h, items, os.path.join(a.out, "hollow_plains_map.png"))
    tint, zones = build_zones(items)
    save_map(tint, 2, os.path.join(outs[-1], "hollow_plains_tint.png"))
    save_map(zones, 4, os.path.join(outs[-1], "hollow_plains_zones.png"))
    r16 = np.clip(np.round((h - H_MIN) / (H_MAX - H_MIN) * 65535), 0, 65535).astype("<u2")
    r16.tofile(os.path.join(outs[-1], "hollow_plains_height.r16"))
    # una riga per oggetto: i diff restano leggibili
    objects = data.pop("objects")
    text = json.dumps(data, indent=1, ensure_ascii=False)[:-2] + ',\n "objects": [\n  '
    text += ",\n  ".join(json.dumps(o, ensure_ascii=False) for o in objects) + "\n ]\n}\n"
    with open(os.path.join(outs[-1], "hollow_plains_layout.json"), "w", encoding="utf-8") as f:
        f.write(text)
    counts = {}
    for it in items:
        counts[it["k"]] = counts.get(it["k"], 0) + 1
    print("ok: %d POI, %d oggetti, percorso critico %d m, h %.1f..%.1f, distanza max da un POI %d m %s" % (
        len(pois), len(items), data["critical_path_total_m"], h.min(), h.max(), worst, where))
    print(counts)


if __name__ == "__main__":
    main()
