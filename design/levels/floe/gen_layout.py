"""Costa di Floe: heightmap, layout e mappa del livello (512 x 512 m).

Uso:  python3 gen_layout.py [--install]      (richiede numpy, scipy e Pillow)
Scrive floe_layout.json, floe_height.r16 e floe_map.png; con --install copia i primi due in src/levels/floe/data.
La forma della terra sta in gen_coast.py, gli oggetti in gen_camp.py; le pareti scolpite si rifanno con gen_rock.py.
"""
import argparse
import json
import math
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

import baia
import campo
import gen_camp as camp
import crevasse
import gen_coast as coast
import rupe
import tavola
from gen_coast import H_MAX, H_MIN, HALF, N, SEA, SEED

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import extras  # noqa: E402  (aggiunte tematiche: extra_*.py)

DATA = HERE.parents[2] / "src/levels/floe/data"
flat = lambda line: [tuple(p[:2]) for p in line]


def JETTY(along):                                                          # noqa: N802
    root, out, _ = coast.jetty()
    return tuple(round(float(v), 2) for v in root + out * along)


PATHS = {
    "ice_road": dict(kind="road", pts=[(14, 244), (16, 214), (20, 190), (19, 175), (12, 160), (3, 143.5), (12, 132), (28, 121), (24, 104), (14, 84), (8, 64), (4, 52)]),
    "camp_walk": dict(kind="trail", pts=[(4, 52), (7.6, 40), (10.5, 24), (8, 8), (4, -4.4)]),
    "bluff_stairs": dict(kind="steps", pts=[(4, -5.2), (4, -17.2), (4, -20.8)]),
    "rim": dict(kind="trail", pts=[(4, -20.8), *flat(coast.RIM_PATH)[1:]]),
    "north_ramp": dict(kind="trail", pts=[*flat(coast.NORTH_RAMP), (-36, -186), (-52, -198), (-70, -214), (-92, -234)]),
    "north_shelf": dict(kind="trail", pts=[(-7, 34), (-12, 12), (-17, -4), (-22, -22), (-20.5, -34), (-20.4, -43), (-25, -49.5), (-24.6, -56), (-20, -62), (-14, -86), (-24, -108), (-34, -130), (-32, -150), (-34, -174)]),
    "east": dict(kind="trail", pts=flat(coast.EAST_PATH)),
    "south_ramp": dict(kind="trail", pts=[*flat(coast.SOUTH_RAMP)[::-1], (34, 140), (20, 136), (12, 132)]),
    "cave_walk": dict(kind="trail", pts=[(9, 14), (18, 6), (24, -1), (24, -9)]),
    "den_walk": dict(kind="trail", pts=[(34, -112), (43, -115.5), (49, -117.2), (51.4, -117.8)]),
    "outpost_walk": dict(kind="trail", pts=[(78, -40), (81, -46), (82.5, -52)]),
    "house_walk": dict(kind="trail", pts=[(98, 36), (101.5, 41), (103.5, 43.5)]),
    "jetty_walk": dict(kind="trail", pts=[(-9, 33), (-20, 29.6), (-29, 28.6), JETTY(-1.5), JETTY(3), JETTY(9), JETTY(3), JETTY(-2.5)]),
    "hull_walk": dict(kind="trail", pts=[(10.5, 24), (17.6, 21.6), (22.3, 19.6)]),
    "tracks": dict(kind="tracking", pts=camp.TRACKS),
}
LEGS = [("1", "Strada sul ghiaccio e creste di pressione fino al campo", ["ice_road"]), ("2", "Le tracce fino al bordo del ghiaccio", ["tracks"]),
        ("3", "Campo, scala sulla rupe, riparo nella neve", ["camp_walk", "bluff_stairs", "rim"]), ("4", "Discesa alla baia dell'akhlut e strada per Scrivenhold", ["north_ramp"])]


def poi(id, name, kind, p, r=6, phase="L", quests=(), dialogue=(), note="", zone="Shelf"):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=p[0], z=p[1], r=r, quests=list(quests), dialogue=list(dialogue), lore=[], note=note)


PATHS["camp_walk"]["pts"] = [coast.snug(p) for p in PATHS["camp_walk"]["pts"]]
PATHS["hull_walk"]["pts"] = [coast.snug(p) for p in PATHS["hull_walk"]["pts"]]
PATHS["ice_road"]["pts"][-1] = coast.snug((4, 52))
for _name in ("north_shelf", "jetty_walk"):
    PATHS[_name]["pts"][:2] = [coast.snug(p) for p in PATHS[_name]["pts"][:2]]
PATHS["cave_walk"]["pts"][0] = coast.snug((9, 14))
POIS = [
    poi("I01", "Ice Road", "entry", (14, 240), 8, note="Si arriva dai Narrows sul mare gelato"),
    poi("I02", "Pressure Ridges", "vista", (3, 143), 7, note="Il varco fra le creste: di la' si vedono il campo e l'aurora"),
    poi("I03", "Hunters' Camp", "quest", coast.snug((3, 47)), 8, quests=["M-11"], dialogue=["c11_hunters"], zone="Camp", note="Due cacciatori presi nella stessa notte"),
    poi("I04", "Bone Hall Rest", "rest", coast.snug((6, 37)), 4, zone="Camp", note="Riposo R1 davanti alla sala di costole"),
    poi("I05", "Where the Feet Stop", "quest", camp.TRACKS[-1], 6, quests=["M-11"], dialogue=["c11_edge"], note="Le tracce arrivano al bordo e finiscono nell'acqua"),
    poi("I06", "Ice Cave", "lore", (24, -9), 5, zone="Bluff", note="Grotta turchese: cristalli e silenzio, luce che viene dal ghiaccio"),
    poi("I07", "Lookout Cairn", "vista", coast.LOOKOUT, 5, zone="Bluff", note="Ometto, braciere e stendardo: si vede tutta la costa"),
    poi("I08", "Chancellery Outpost", "lore", coast.OUTPOST, 8, zone="Upper Snow", note="Avamposto squadrato e grigio, vuoto: Calla ha perso la strada del ritorno"),
    poi("I09", "Snowbank Shelter", "quest", coast.DEN, 5, quests=["M-11", "S-CA2"], dialogue=["c11_storm"], zone="Upper Snow", note="La notte di tempesta con Calla"),
    poi("I10", "Besieged House", "quest", coast.FAMILY, 8, quests=["S-BA2"], zone="Upper Snow", note="La famiglia assediata dallo stallo"),
    poi("I11", "Wolf's Door", "reserved", (-44, -166), 18, "F", quests=["M-11"], dialogue=["c11_akhlut_after"], zone="North Bay", note="Baia delle lastre: arena dell'akhlut, da progettare con la sessione dei combattimenti"),
    poi("I12", "Knocking Ice", "reserved", (-34, 6), 8, "F", note="Il qalupalik bussa sotto la banchisa: riservato"),
    poi("I13", "Road to Scrivenhold", "exit", (-92, -234), 8, zone="North Bay", note="Oltre il ghiaccio, le mura di Scrivenhold"),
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


def build():
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)
    h, shore, bluff = coast.shape(X, Z, (noise(SEED, 110), noise(SEED + 1, 26), noise(SEED + 2, 7)))
    return np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32), shore, bluff


def at(h, x, z):
    i, j = np.clip(z + HALF, 0, N - 1.001), np.clip(x + HALF, 0, N - 1.001)
    a, b = int(i), int(j)
    s, t = i - a, j - b
    return float((h[a, b] * (1 - t) + h[a, b + 1] * t) * (1 - s) + (h[a + 1, b] * (1 - t) + h[a + 1, b + 1] * t) * s)


def walk(h, pts):
    """Lunghezza, salita e pendenza massima (gradi, su 2 m) di una spezzata."""
    size = up = steep = 0.0
    for a, b in zip(pts, pts[1:]):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        size += n
        spots = [at(h, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, max(2, int(n / 2) + 1))]
        for p, q in zip(spots, spots[1:]):
            up += max(0.0, q - p)
            steep = max(steep, math.degrees(math.atan(abs(q - p) / max(n / (len(spots) - 1), 0.5))))
    return round(size), round(up), round(steep)


def decks(h):
    """Pavimenti invisibili dove terreno e pezzi non combaciano: soglia e testa della scala, soglia della grotta."""
    (x, z0, y0), (_, z1, _) = coast.STAIRS[0]
    cx, cz = coast.CAVE
    return [[2.2, [x, round(at(h, x, z0 + 2), 3), z0 + 2], [x, round(y0 + 0.02, 3), z0], [x, round(y0 + 0.2, 3), z0 - 0.3]],
            [2.4, [x, round(y0 + 7.08, 3), z1 + 0.2], [x, round(y0 + 7.46, 3), z1 - 0.45], [x, round(y0 + 7.46, 3), z1 - 0.9], [x, round(at(h, x, z1 - 3.4), 3), z1 - 3.4]],
            [9.6, [cx, round(at(h, cx, cz + 5.0), 3), cz + 5.0], [cx, coast.SHELF + 0.08, cz + 1.6], [cx, coast.SHELF + 0.08, cz - 0.5]]]


def picture(h, objects, path):
    """Mappa ombreggiata, 3 pixel al metro."""
    k = 3
    big = np.asarray(Image.fromarray(h).resize((N * k, N * k), Image.BILINEAR))
    gz, gx = np.gradient(big, 1 / k)
    light = np.clip(0.62 + (-gx * 0.5 - gz * 0.35) / np.sqrt(1 + gx ** 2 + gz ** 2), 0.15, 1.15)[..., None]
    img = np.where((big < SEA)[..., None], np.array([34, 62, 98]), np.array([206, 222, 234])) * light
    img = np.where(((big % 5 < 0.12) & (big > SEA + 2))[..., None], img * 0.8, img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    m = lambda p: ((p[0] + HALF) * k, (p[1] + HALF) * k)
    for p in PATHS.values():
        d.line([m(q) for q in p["pts"]], fill=(150, 90, 40), width=3)
    for o in objects:
        x, y = m((o["x"], o["z"]))
        r = 8 if any(s in o["k"] for s in ("hall", "house", "tent", "cave", "stairs")) else 2
        d.rectangle([x - r, y - r, x + r, y + r], fill=(150, 80, 50) if r == 8 else (70, 90, 130))
    for p in POIS:
        x, y = m((p["x"], p["z"]))
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(240, 200, 60), outline=(30, 30, 30))
        d.text((x + 9, y - 6), p["id"] + " " + p["name"], fill=(20, 20, 20))
    im.save(path)


def settle(data):
    """Le correzioni fatte sul terreno a lastre e cumuli (floe_settle.json): un pezzo tolto o spostato da un tema resta com'e'."""
    rules = json.loads((HERE / "floe_settle.json").read_text(encoding="utf-8"))
    spots = {(o["k"], o["x"], o["z"]): o for o in data["objects"]}
    for kind, x, z, fields in rules["changes"]:
        if (kind, x, z) in spots:
            spots[kind, x, z].update(fields)
    data["objects"] += rules["add"]
    data["fields"] = rules["fields"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true", help="copia JSON e R16 in src/levels/floe/data")
    a = ap.parse_args()
    h, shore, bluff = build()
    ground = lambda x, z: at(h, x, z)
    objects = camp.objects(ground, shore, bluff, [v["pts"] for v in PATHS.values()])
    legs = []
    for num, name, keys in LEGS:
        pts = [list(p) for key in keys for p in PATHS[key]["pts"]]
        size, up, steep = walk(h, pts)
        legs.append(dict(leg=num, name=name, length_m=size, climb_m=up, steepest_deg=steep, pts=pts))
        print("tratto", num, name, size, "m, salita", up, "m, pendenza massima", steep)
    for key in ("north_shelf", "east", "south_ramp", "cave_walk", "den_walk", "outpost_walk", "house_walk"):
        print("  sentiero", key, *walk(h, PATHS[key]["pts"]))
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="2 x 2", vertex_spacing=1.0, height_range=[H_MIN, H_MAX], r16_file="floe_height.r16",
                     r16_format="uint16 little-endian, righe da nord a sud, colonne da ovest a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)", water_level_y=SEA),
        objects=objects, decks=decks(h), **camp.lights(), tracks=camp.tracks(), bare_ice=camp.BARE_ICE, trodden=camp.TRODDEN,
        lines=dict(bluff_foot=[[list(p) for p in coast.BLUFF]], coast=[[[round(float(v), 2) for v in p] for p in coast.coast_line()]]),
        paths={k: dict(kind=v["kind"], length_m=walk(h, v["pts"])[0], pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=[dict(p, y=round(ground(p["x"], p["z"]), 2)) for p in POIS], inkwells=[], arenas={}, critical_path=legs, critical_path_total_m=sum(leg["length_m"] for leg in legs),
    )
    extras.apply(HERE, data, ground)
    settle(data)
    axis = np.arange(N) - HALF
    h = baia.carve(*np.meshgrid(axis, axis), h)                           # il mare davanti alle tende, come nella tavola
    baia.dress(data, h)
    h = crevasse.carve(*np.meshgrid(axis, axis), h)
    crevasse.dress(data, h)
    h = rupe.carve(*np.meshgrid(axis, axis), h)                           # lo sperone della grotta con la scala e la vedetta
    rupe.dress(data, h)
    h = tavola.carve(*np.meshgrid(axis, axis), h)
    campo.dress(data, h)                                                  # il campo come lo inquadra la tavola
    tavola.dress(data, h)                                                 # secondo giro: case raccolte attorno al fuoco, neve pulita
    (HERE / "floe_layout.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    np.round((h - H_MIN) / (H_MAX - H_MIN) * 65535).astype("<u2").tofile(HERE / "floe_height.r16")
    picture(h, data["objects"], HERE / "floe_map.png")
    if a.install:
        for name in ("floe_layout.json", "floe_height.r16"):
            shutil.copy(HERE / name, DATA)
    print("ok:", len(data["objects"]), "oggetti, quote", round(float(h.min()), 1), round(float(h.max()), 1))


if __name__ == "__main__":
    main()
