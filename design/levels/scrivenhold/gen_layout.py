"""Scrivenhold, la capitale: heightmap, layout e mappa del livello (512 x 512 m).

Uso:  python3 gen_layout.py [--install]      (richiede numpy e Pillow)
Scrive scrivenhold_layout.json, scrivenhold_height.r16 e scrivenhold_map.png; con --install copia i primi due in
src/levels/scrivenhold/data. Quote e pezzi della citta' stanno in gen_city.py; i pezzi 3D in tools/blender/village_kit
(hold.py, avenue.py, city.py).
"""
import argparse
import json
import math
import pathlib
import shutil

import numpy as np
from PIL import Image, ImageDraw

import gen_city as city

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[2] / "src/levels/scrivenhold/data"
N, HALF, SEED = 512, 256, 1213
H_MIN, H_MAX = -12.0, 48.0
XS, XC = city.XS, city.XC
WEST, EAST, NORTH, SOUTH = city.WALLS
MILL_PADS = [(-66, 23, 7.0, 12), (-63, 52, 5.0, 9), (-72, 40, 4.0, 8), (-74, 58, 4.0, 8), (-70, 10, 3.5, 7), (-63, 70, 5.0, 9)]   # x, z, raggio piano, fine raccordo
CX, CZ = city.CAMP

# Rettangoli lastricati [x0, z0, x1, z1, strato]; il resto dentro le mura e' prato (il giardino dell'orologio).
PAVED = [[WEST - 1, NORTH - 1, 25, SOUTH + 6, "cobble"], [24, NORTH - 1, EAST + 1, 3, "cobble"], [24, 47, EAST + 1, SOUTH + 1, "paving"], [66, 2, EAST + 1, 48, "cobble"], [20, 72, 36, 80, "paving"],
         [42, 6, 49, 48, "paving"], [24, 18, 62, 24, "paving"], [24, 18, 30, 31, "paving"], [34, 41, 53, 48, "paving"], [-12, SOUTH, 15, 110, "cobble"]]
AVENUE = [(XS, 88), (XS, 60.2), (XS, 54), (XS, 49.2), (XS, 38.2), (XS, 33.2), (XS, 22.2), (XS, 22), (XS, 6), (XS, -8)]
PATHS = {
    "south_road": dict(kind="road", pts=[(12, 252), (16, 228), (22, 208), (20, 186), (10, 160), (3, 134), (XS, 112), (XS, 88)]),
    "camp_walk": dict(kind="trail", pts=[(22, 200), (28, 199), (31, 198.4)]),
    "avenue": dict(kind="street", pts=[*AVENUE, (XS, -22.5)]),
    "chancellery_door": dict(kind="street", pts=[(XS, -20.4), (XS, -23.0), (XS, -26.0), (XS, -28.6)]),   # gradini e portico fino alla soglia del palazzo
    "canal_walk": dict(kind="street", pts=[(XS, 66), (-2.4, 63.2), (-4.4, 62), (XC, 62), (-12.7, 62), (-12.7, 78), (-12.7, 62), (-12.3, 60.4), (-12.3, 53.6), (-12.3, 50)]),
    "canal_walk_2": dict(kind="street", pts=[(XS, 53.4), (-2.4, 51.2), (-4.4, 50), (XC, 50), (-12.3, 50), (-12.3, 54)]),
    "market_gate": dict(kind="street", pts=[(XS, 80), (11, 76), (22, 76), (31, 76), (38, 75.6), (43.0, 73.9), (44.6, 72.8), (47.2, 72.4), (47.2, 67.0), (46.2, 66.5), (44.0, 66.9), (40.2, 67.0), (38.4, 64.6), (36.3, 61.4), (36.3, 53.4), (36.3, 48.0), (36.3, 43.5), (33, 33), (31, 31)]),
    "market_east": dict(kind="street", pts=[(44.6, 72.8), (47.6, 73.3), (47.6, 76.4), (53.2, 76.4), (53.4, 72.5), (53.4, 67.2), (50.6, 65.6), (50.3, 60.4), (50.3, 52), (50.3, 46), (50.2, 31)]),
    "market_terrace": dict(kind="street", pts=[(53.3, 74.4), (55.9, 73.6), (55.9, 64.6), (55.3, 61.5), (55.3, 58.6)]),
    "market_loggia": dict(kind="street", pts=[(33, 76), (33, 79.0), (33, 88.0), (36.4, 89.2), (41, 89.4)]),
    "garden_walk": dict(kind="street", pts=[(50.2, 31), (45.4, 27.4), (40.6, 24.6), (33, 23), (26, 28), (20, 28), (11, 28), (6.9, 35.2), (XS, 36.4)]),
    "back_lane": dict(kind="street", pts=[(22, 76), (22, 60), (22, 44), (22, 28), (22, 14)]),
    # distretto degli archivi: dal fondo del viale su per le gradinate, dagli androni all'arco, dalla piazza al mercato dei libri
    "archive_low": dict(kind="street", pts=[(-14.6, 78), (-14.6, 86), (-14.6, 90.2), (-24, 90.4), (-32, 90.4), (-32, 72), (-31.4, 69.4), (-31.4, 63), (-31.4, 56.4), (-31.4, 46.4), (-31.2, 36.0), (-34.0, 33.0), (-39.0, 32.8), (-39.0, 22.6), (-36.6, 17.6), (-33.0, 13.2)]),
    "archive_gate": dict(kind="street", pts=[(XS, 37.2), (-2.4, 35.2), (-4.4, 34), (XC, 34), (-13.2, 34), (-13.0, 28), (-21, city.WEST_GATE), (-31, city.WEST_GATE), (-34.6, 28.6), (-34.6, 33.0), (-39.0, 32.8)]),
    "book_market": dict(kind="street", pts=[(-13.8, -20.0), (-18.5, -27.6), (-24.1, -27.8), (-29, -26), (-38.6, -20), (-40.6, -12), (-38.6, 0), (-33.0, 5.6)]),
    "foundry_walk": dict(kind="street", pts=[(-29, -26), (-36.6, -30), (-36.8, -38), (-37.0, -43.2)]),
    "postern_walk": dict(kind="street", pts=[(-32, 90.4), (-46.4, 90.0), (-46.4, 72), (-51, 72), (-57, 72), (-60, 66)]),
    "mill_walk": dict(kind="trail", pts=[(-60, 66), (-57.4, 58), (-57.4, 46), (-57.4, 36.6), (-62, 36.6), (-65, 38)]),
    "square_walk": dict(kind="street", pts=[(XS, -4), (-13.5, -8), (-13.8, -20.0), (-6, -20.4), (12.0, -20.0), (11.4, -8), (XS, -4)]),
}
LEGS = [("1", "Dal campo alla porta dei guardiani", ["south_road"]), ("2", "Il viale fino alla Cancelleria", ["avenue"])]


def poi(id, name, kind, x, z, r=6, quests=(), dialogue=(), note="", zone="City", phase="L"):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=x, z=z, r=r, quests=list(quests), dialogue=list(dialogue), lore=[], note=note)


POIS = [
    poi("K01", "Road Outside the Walls", "entry", 14, 236, 8, zone="Fields", note="Si arriva dal Floe: la citta' intera sul colle, la torretta della Cancelleria in cima"),
    poi("K02", "The Camp", "quest", 31, 198.4, 8, ["M-12"], ["c12_camp"], "Il campo di chi e' venuto a piedi. Riposo", "Fields"),
    poi("K03", "Gate of the Lamassu", "quest", XS, 104, 7, ["M-12"], ["c12_gates"], "Due basamenti vuoti: i lamassu li mette la sessione delle creature"),
    poi("K04", "The Lock", "quest", -4.4, 62, 5, ["M-12"], ["c12_canal"], "La chiusa bassa del canale: hodag corretto o barcaiolo di Wyrmcrest"),
    poi("K05", "Tannery Grating", "lore", 22, 84, 4, ["S-CA1"], ["c12_tunnels"], "Il vicolo dietro il viale: qui sbuca la via dei cunicoli"),
    poi("K06", "Two-Level Market", "rest", 44.6, 72.8, 6, zone="Market", note="Piazza bassa, fontana e banchi; riposo"),
    poi("K11", "Copyists' Cloister", "rest", -43.0, 17.2, 3, note="Panca sotto le arcate del chiostro; riposo del distretto degli archivi"),
    poi("K07", "Clock Garden", "vista", 45.4, 27.4, 6, zone="Garden", note="Giardino alto sopra il mercato, accanto alla torre dell'orologio: ricongiunge mercato e viale"),
    poi("K08", "The Physician's Door", "quest", 9, 34, 5, ["M-12"], ["c12_nue_warning"], "Quartiere alto: una lampada ogni tre finestre"),
    poi("K09", "Chancellery Square", "reserved", XS, -10, 14, ["M-12"], ["c12_nue_after"], "Arena del nue: 46 x 28 m, da progettare con la sessione dei combattimenti", phase="F"),
    poi("K10", "Chancellery Door", "exit", XS, -22, 5, ["M-13"], [], "Ingresso alla sala della prima pagina (capitolo 13)", phase="F"),
]


def noise(seed, cell):
    """Rumore morbido N x N, ampiezza circa 1."""
    rng = np.random.default_rng(seed)
    out, amp = np.zeros((N, N), np.float32), 1.0
    for o in range(4):
        c = max(2, cell // 2 ** o)
        n = N // c + 4
        im = Image.fromarray(rng.uniform(-1, 1, (n, n)).astype(np.float32)).resize((n * c, n * c), Image.BICUBIC)
        out += np.asarray(im)[c:c + N, c:c + N] * amp
        amp *= 0.5
    return out / 1.4


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def road_distance(X, Z, pts):
    best = np.full(X.shape, 1e9, np.float32)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / max(dx * dx + dz * dz, 1e-6), 0, 1)
        best = np.minimum(best, np.hypot(X - ax - dx * t, Z - az - dz * t))
    return best


def build():
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)
    # Fuori: colline basse che salgono verso nord con la citta', piatte vicino alle mura, il campo su un rialzo.
    inside = np.array([[city.level(float(np.clip(x, WEST, EAST)), float(np.clip(z, NORTH, SOUTH - 1))) for x in ax] for z in ax], np.float32)
    away = np.hypot(np.maximum(0, np.maximum(WEST - X, X - EAST)), np.maximum(0, np.maximum(NORTH - Z, Z - SOUTH)))
    land = 5.0 * noise(SEED, 120) + 1.6 * noise(SEED + 1, 34) + 0.35 * noise(SEED + 2, 9)
    land += 5.0 * np.exp(-((X - CX) ** 2 + (Z - CZ) ** 2) / (2 * 30 ** 2)) + 11 * smooth(60, -200, Z)
    land -= 1.5
    h = np.where(away > 0, inside - 0.3 + (land - inside) * smooth(6, 70, away), inside)
    # A ovest, fuori le mura, i salti delle terrazze diventano un pendio; ogni edificio del borgo ha il suo piano.
    ramp = np.mean([np.roll(h, s, 0) for s in range(-10, 11)], 0)
    west = smooth(1, 5, WEST - X) * smooth(70, 45, WEST - X) * smooth(NORTH - 10, NORTH + 10, Z) * smooth(SOUTH + 12, SOUTH, Z)
    h = h + (ramp - h) * west
    for x, z, flat_r, blend_r in MILL_PADS:
        far = np.hypot(X - x, Z - z)
        h = h + (float(h[int(z + HALF), int(x + HALF)]) - h) * (1 - smooth(flat_r, blend_r, far)) * west
    near = road_distance(X, Z, PATHS["south_road"]["pts"])
    soft = h.copy()                                                         # la strada spiana le gobbe
    for _ in range(10):
        soft = (np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1) + soft) / 5
    h = np.where(away > 0, soft + (h - soft) * smooth(2.5, 9, near), h)
    camp = np.hypot(X - CX, Z - CZ)
    flat = float(h[int(CZ + HALF), int(CX + HALF)])
    h = np.where(away > 0, flat + (h - flat) * smooth(8, 20, camp), h)
    # Davanti alla postierla il terreno arriva a filo della soglia.
    door = np.hypot(np.maximum(0, np.abs(X + 56.5) - 3.5), np.maximum(0, np.abs(Z - city.POSTERN) - 2.5))
    h = np.where((away > 0) & (X < -50), h * smooth(0, 4, door), h)
    trough = (X >= XC - 1.6) & (X <= XC + 1.6) & (Z > 8) & (Z <= 90)
    h = np.where(trough, h - 2.3, h)
    return np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32), away


def at(h, x, z):
    i, j = np.clip(z + HALF, 0, N - 1.001), np.clip(x + HALF, 0, N - 1.001)
    a, b = int(i), int(j)
    s, t = i - a, j - b
    return float((h[a, b] * (1 - t) + h[a, b + 1] * t) * (1 - s) + (h[a + 1, b] * (1 - t) + h[a + 1, b + 1] * t) * s)


def length(pts):
    return round(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])))


def picture(h, objects, path):
    """Mappa ombreggiata, 3 pixel al metro."""
    k = 3
    big = np.asarray(Image.fromarray(h).resize((N * k, N * k), Image.BILINEAR))
    gz, gx = np.gradient(big, 1 / k)
    light = np.clip(0.62 + (-gx * 0.5 - gz * 0.35) / np.sqrt(1 + gx ** 2 + gz ** 2), 0.15, 1.15)[..., None]
    im = Image.fromarray(np.clip(np.array([150, 158, 120]) * light, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    m = lambda x, z: ((x + HALF) * k, (z + HALF) * k)
    sizes = dict(palazzo=(4, 2.6), wing_400=(2, 2.4), terrace=(2, 2.4), chancellery=(23, 5), corner=(3.5, 3), timber=(2.7, 2.7), clock=(2, 2), canal_400=(2, 2), lock=(2.4, .5), stairs=(4.5, 2), rampart=(1.5, .3), plaza_wall=(1.5, .3), city_wall=(4, 1.3), wall_tower=(3, 3), city_gate=(10.4, 3), stair_block=(4.5, 1), sky_gallery=(1.9, 7))
    tint = dict(palazzo=(70, 84, 130), chancellery=(40, 50, 100), canal_400=(50, 90, 160), lock=(110, 80, 50), stairs=(225, 220, 205), rampart=(60, 60, 66), plaza_wall=(120, 100, 70), city_wall=(80, 80, 88), stair_block=(200, 195, 180))
    for o in sorted(objects, key=lambda o: "paving" not in o["k"]):
        key = next((s for s in sizes if s in o["k"]), None)
        x, y = m(o["x"], o["z"])
        if key is None:
            r = 6 if "paving" in o["k"] else 2
            d.rectangle([x - r, y - r, x + r, y + r], fill=(188, 184, 172) if r == 6 else (90, 70, 50))
            continue
        a, b = sizes[key] if o["yaw"] % 180 == 0 else sizes[key][::-1]
        d.rectangle([x - a * k, y - b * k, x + a * k, y + b * k], fill=tint.get(key, (120, 104, 84)), outline=(30, 30, 36))
    for p in PATHS.values():
        d.line([m(*q) for q in p["pts"]], fill=(200, 60, 40), width=2)
    for p in POIS:
        x, y = m(p["x"], p["z"])
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(240, 200, 60), outline=(30, 30, 30))
        d.text((x + 8, y - 6), p["id"] + " " + p["name"], fill=(20, 20, 20))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true", help="copia JSON e R16 in src/levels/scrivenhold/data")
    a = ap.parse_args()
    h, away = build()
    ground = lambda x, z: at(h, x, z)

    objects, lamps = city.objects(ground)
    lights = [[x, z, 3.15, "#FFB050", *(near or (5.5, 13.0))] for x, z, *near in lamps] + [[XS, SOUTH, 5.0, "#FFB45E", 2.4, 9.0]]
    legs = [dict(leg=n, name=name, length_m=length([p for k in keys for p in PATHS[k]["pts"]]), pts=[list(p) for k in keys for p in PATHS[k]["pts"]]) for n, name, keys in LEGS]
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="2 x 2", vertex_spacing=1.0, height_range=[H_MIN, H_MAX], r16_file="scrivenhold_height.r16",
                     r16_format="uint16 little-endian, righe da nord a sud, colonne da ovest a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)", water_level_y=None),
        objects=objects, occluders=city.occluders(objects), decks=city.decks(), falls=city.falls(), canal=city.water(), fires=[[CX, CZ, 0.1, 1.0]], lamps=lights, lamp_fade=130, puddles=city.puddles(), streaks=city.streaks([(q[0], q[1]) for q in lights]), drips=city.drips(objects),
        smokes=[[32.3, 48.25, 11.8, 0.7], [61.5, 48.25, 11.8, 0.7], [-18.1, 47.1, 20.95, 0.9], [16.1, 27.0, 17.85, 0.9], [16.1, 66.55, 19.75, 0.9], [-18.1, 4.35, 17.85, 0.9]],
        paved=PAVED, trodden=[[x, z, 12.0] for x in range(int(WEST), int(EAST) + 8, 12) for z in range(int(NORTH), int(SOUTH) + 8, 12)], lines={},
        paths={k: dict(kind=v["kind"], length_m=length(v["pts"]), pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=[dict(p, y=round(ground(p["x"], p["z"]), 2)) for p in POIS], inkwells=[], arenas={}, critical_path=legs, critical_path_total_m=sum(leg["length_m"] for leg in legs),
    )
    (HERE / "scrivenhold_layout.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    np.round((h - H_MIN) / (H_MAX - H_MIN) * 65535).astype("<u2").tofile(HERE / "scrivenhold_height.r16")
    picture(h, objects, HERE / "scrivenhold_map.png")
    if a.install:
        DATA.mkdir(parents=True, exist_ok=True)
        for name in ("scrivenhold_layout.json", "scrivenhold_height.r16"):
            shutil.copy(HERE / name, DATA)
    print("ok:", len(objects), "oggetti,", len(lights), "lampade, quote", round(float(h.min()), 1), round(float(h.max()), 1))


if __name__ == "__main__":
    main()
