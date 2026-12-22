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
NW_HILL = dict(c=(-430, -380), r=130, h=24.0)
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
    "entry_road": dict(kind="road", pts=[(0, 660), (0, 560), (-6, 470), (-34, 385), (-60, 300)]),
    "empty_to_lived": dict(kind="road", pts=[(-60, 300), (-118, 268), (-195, 205), (-245, 130), (-300, 80)]),
    "lived_to_pasture": dict(kind="road", pts=[(-300, 80), (-225, 118), (-100, 120), (10, 145), (120, 160)]),
    "pasture_to_cellar": dict(kind="trail", pts=[(120, 160), (50, 78), (-60, 10), (-180, -60)]),
    "cellar_to_east": dict(kind="trail", pts=[(-180, -60), (-60, -58), (60, -25), (150, 0)]),
    "east_road": dict(kind="road", pts=[(150, 0), (250, -32), (350, -92), (450, -150)]),
    "to_sky_edge": dict(kind="trail", pts=[(450, -150), (472, -198), (480, -250)]),
    "to_open_arena": dict(kind="trail", pts=[(480, -250), (520, -300)]),
    "evening_return": dict(kind="return", pts=[(520, -300), (380, -190), (200, -70), (50, 78), (-100, 120)]),
    "stream_trail": dict(kind="tracking", pts=[(215, -60), (195, 80), (225, 230), (205, 400)]),
    "west_trail": dict(kind="tracking", pts=[(-300, 80), (-440, 70), (-530, -20), (-540, -140)]),
    "ruin_trail": dict(kind="tracking", pts=[(-180, -60), (-270, -160), (-350, -280), (-430, -372)]),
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
    poi("HP03b", "Village Forge", "Lived-in Village", "L", "creature", -345, 60, 7, note="Bulgasari, seconda fase"),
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
    bulgasari=dict(id="bulgasari", center=[-345, 66], r=8, creature_size=[1.4, 1.6, 2.2], note="Seconda fase"),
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
    h = flatten(h, X, Z, *NW_HILL["c"], 30, 30)
    h = flatten(h, X, Z, *OPEN_ARENA["c"], 28, 60)
    for f in FIELDS:
        h = flatten(h, X, Z, *f["c"], max(f["size"]) * 0.6, 18)
    for cx, cz, r in [(-180, -60, 18), (-100, 120, 14), (400, -104, 10), (125, 165, 40)]:
        h = flatten(h, X, Z, cx, cz, r, 14)
    ds = dist_to_polyline(X, Z, STREAM)
    h -= 3.2 * smoothstep(11.0, 4.0, ds)
    soft = box_blur(box_blur(h, 15), 15)
    for p in PATHS.values():
        if p["kind"] in ("road", "trail"):
            w = smoothstep(8.0, 2.5, dist_to_polyline(X, Z, p["pts"])) * 0.9
            h = h * (1 - w) + soft * w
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
    for c, r, _ in GROVES:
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
    # la terra battuta (strade, piazze, sotto gli edifici) tiene il suo colore, appena raffreddato
    earth = np.zeros((N, N), np.float32)
    for p in PATHS.values():
        if p["kind"] in ("road", "trail"):
            earth = np.maximum(earth, smoothstep(6.0, 2.5, dist_to_polyline(X, Z, p["pts"])))
    spots = [(*EMPTY_VILLAGE["c"], 20), (*LIVED_VILLAGE["c"], 19)] + [(i["x"], i["z"], TRODDEN[i["k"]]) for i in items if i["k"] in TRODDEN]
    for x, z, r in spots:
        i, j, k = int(z) + HALF, int(x) + HALF, int(r) + 8
        cut = (slice(max(i - k, 0), i + k), slice(max(j - k, 0), j + k))
        earth[cut] = np.maximum(earth[cut], smoothstep(r + 5, r - 1, np.hypot(X[cut] - x, Z[cut] - z)))
    tint = tint * (1 - earth[..., None]) + np.array([0.90, 0.93, 1.0]) * earth[..., None]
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
        if road:
            for p in PATHS.values():
                if p["kind"] != "return" and float(dist_to_polyline(x, z, p["pts"])) < r + ROAD_CLEAR:
                    return False
        return all(math.hypot(x - a, z - b) > r + c for a, b, c in self.discs)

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
        near = min(float(dist_to_polyline(x, z, p["pts"])) for p in PATHS.values() if p["kind"] != "return")
        if near < 4.0 or pl.rng.random() < gap:
            continue
        pl.put("fence", x, z, yaw, 0.0, zone)


def rect_corners(c, size, yaw):
    a = math.radians(yaw)
    out = []
    for sx, sz in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        lx, lz = sx * size[0] / 2, sz * size[1] / 2
        out.append((c[0] + lx * math.cos(a) + lz * math.sin(a), c[1] - lx * math.sin(a) + lz * math.cos(a)))
    return out


def dress_houses(pl, zone):
    """Legna, vasi e cesti contro i muri di ogni casa della zona, come nel concept."""
    spots = dict(house_a=[("pot", -2.5, 2.8), ("pot", 3.1, 3.2), ("basket", 3.7, 2.4), ("woodpile", 4.1, 0.2)],
                 house_b=[("pot", 2.5, 2.9), ("pot", -0.6, 3.1), ("basket", -1.7, 2.9), ("woodpile", -4.6, 0.3)])
    for house in [i for i in pl.items if i["zone"] == zone and i["k"] in spots]:
        a = math.radians(house["yaw"])
        for k, lx, lz in spots[house["k"]]:
            if k != "woodpile" and pl.rng.random() < 0.25:
                continue
            lx, lz = lx + pl.rng.uniform(-0.15, 0.15), lz + pl.rng.uniform(-0.1, 0.2)
            pl.put(k, house["x"] + lx * math.cos(a) + lz * math.sin(a), house["z"] - lx * math.sin(a) + lz * math.cos(a),
                   house["yaw"] + (90 if k == "woodpile" else pl.rng.uniform(0, 360)), 0.0, zone)


def place_objects():
    pl = Placer()
    rng = pl.rng
    for f in FIELDS:                       # i campi prenotano il posto prima di tutto il resto
        pl.discs.append((*f["c"], min(f["size"]) * 0.62))

    # --- Villaggio Vuoto (6.1): 14 case attorno al pozzo, porte verso la piazza
    ev, zone = EMPTY_VILLAGE["c"], "empty_village"
    pl.put("well", ev[0] + 9, ev[1] - 4, 20, 2.0, zone)
    pl.put("table_set", ev[0] + 13, ev[1] + 6, 70, 2.6, zone)
    pl.put("cart", ev[0] + 19, ev[1] + 1, 130, 2.6, zone)
    pl.put("house_a", -96, 326, facing(-96, 326, *ev), 5.0, zone)          # la casa del telaio
    pl.put("loom", -89.5, 320.0, 70, 1.6, zone)
    pl.scatter("house_a", 6, ev, 17, 50, 5.6, zone, face=ev)
    pl.scatter("house_b", 7, ev, 17, 50, 5.6, zone, face=ev)
    pl.scatter("washing_line", 4, ev, 14, 50, 3.0, zone)
    dress_houses(pl, zone)
    pl.scatter("table_set", 4, ev, 12, 46, 2.6, zone)
    pl.scatter("pot", 14, ev, 8, 30, 0.4, zone)
    pl.scatter("basket", 7, ev, 8, 30, 0.4, zone)
    pl.scatter("cart", 1, ev, 25, 66, 2.6, zone)
    pl.scatter("pen", 2, ev, 44, 72, 8.0, zone)

    # --- Villaggio Abitato (6.2)
    lv, zone = LIVED_VILLAGE["c"], "lived_village"
    pl.put("council_hall", -318, 98, facing(-318, 98, *lv), 11.0, zone)
    pl.put("forge", -349, 54, facing(-349, 54, *lv), 6.0, zone)
    pl.put("windmill", -262, 34, facing(-262, 34, *lv), 6.0, zone)
    pl.put("well", lv[0] + 7, lv[1] - 9, 0, 2.0, zone)
    pl.scatter("house_a", 4, lv, 18, 50, 5.6, zone, face=lv)
    pl.scatter("house_b", 4, lv, 18, 50, 5.6, zone, face=lv)
    pl.scatter("granary", 1, lv, 30, 64, 7.5, zone, face=lv)
    pl.scatter("pen", 3, lv, 40, 72, 8.0, zone)
    pl.scatter("washing_line", 4, lv, 14, 50, 3.0, zone)
    dress_houses(pl, zone)
    pl.scatter("table_set", 3, lv, 14, 50, 2.6, zone)
    pl.scatter("trough", 4, lv, 25, 70, 1.6, zone)
    pl.scatter("cart", 2, lv, 20, 66, 2.6, zone)
    pl.scatter("pot", 10, lv, 8, 30, 0.4, zone)
    pl.scatter("basket", 5, lv, 8, 30, 0.4, zone)

    # --- Campi: solchi, recinti con varchi, covoni, spaventapasseri, cippi
    for f in FIELDS:
        zone = f["id"]
        pl.put("furrows", *f["c"], f["yaw"], 0.0, zone)
        pl.items[-1]["size"] = [f["size"][0], 0.35, f["size"][1]]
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
        pl.scatter("hay_shed", 1, spot, 0, 25, 8.0, "fields")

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
    pl.scatter("hay_shed", 1, (125, 165), 60, 85, 8.0, zone)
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

    # --- Collina nord-ovest: la casa-torre in rovina
    zone = "nw_hill"
    pl.put("tower_ruin", -436, -388, facing(-436, -388, -430, -360), 9.0, zone)
    for cx, cz, yaw in [(-452, -366, 90), (-452, -378, 90), (-440, -356, 0), (-424, -357, 4), (-410, -372, 90), (-411, -386, 86)]:
        pl.put("ruin_wall", cx, cz, yaw, 2.0, zone)
    pl.scatter("rubble", 14, (-432, -376), 11, 34, 1.2, zone, s=(0.7, 1.6))
    pl.scatter("thorn_tree", 3, (-432, -376), 30, 70, 2.5, zone, s=(0.9, 1.6))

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
    pl.put("windmill", 20, 420, 200, 6.0, "plain")
    pl.scatter("thorn_tree", 14, (0, 0), 120, 620, 2.5, "plain", s=(0.8, 1.7))
    pl.scatter("boulder", 60, (0, 0), 80, 640, 1.8, "plain", s=(0.4, 1.4))
    for m in MESAS:                        # frane ai piedi dei tavolati
        for _ in range(16):
            a, k = rng.uniform(0, 2 * math.pi), rng.uniform(1.0, 1.3)
            x, z = m["c"][0] + m["size"][0] * k * math.cos(a), m["c"][1] + m["size"][1] * k * math.sin(a)
            if max(abs(x), abs(z)) < HALF - 20 and pl.free(x, z, 2.0):
                pl.put("boulder", x, z, rng.uniform(0, 360), 2.0, "mesa", rng.uniform(1.0, 3.0))
    pl.scatter("rubble", 10, SCOOP["c"], 112, 140, 1.2, "scoop", s=(0.8, 1.8))
    return pl.items


# raggio di terra battuta sotto gli edifici: niente erba dentro le case (m)
TRODDEN = dict(house_a=4.6, house_b=4.8, council_hall=10.0, granary=6.4, granary_ruin=6.0, hay_shed=7.4, windmill=4.6,
               forge=5.2, hut=3.8, watchtower=3.0, tower_ruin=9.0, pen=6.5, table_set=2.0, well=2.6)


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
        r = dict(council_hall=8, tower_ruin=7, windmill=5, house_a=4, house_b=4, granary=5, granary_ruin=5, hay_shed=5).get(it["k"], 1.5)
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
    h = build_height()
    crit = critical_path()
    items = place_objects()
    worst, where = poi_coverage(crit)
    pois = [dict(p, y=round(sample_height(h, p["x"], p["z"]), 2)) for p in POIS]
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="6 x 6", vertex_spacing=1.0, height_range=[H_MIN, H_MAX],
                     r16_file="hollow_plains_height.r16", import_position=[-HALF, 0, -HALF], water_level_y=None),
        stream=dict(name="Dry Stream", width_m=11, pts=[list(p) for p in STREAM]),
        fields=[dict(id=f["id"], c=list(f["c"]), size=list(f["size"]), yaw=f["yaw"]) for f in FIELDS],
        villages=[dict(id="empty_village", c=list(EMPTY_VILLAGE["c"]), r=26), dict(id="lived_village", c=list(LIVED_VILLAGE["c"]), r=24)],
        trodden=[[i["x"], i["z"], TRODDEN[i["k"]]] for i in items if i["k"] in TRODDEN],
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
