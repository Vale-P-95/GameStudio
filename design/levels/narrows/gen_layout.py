"""Narrows: heightmap, layout e mappa del livello (512 x 512 m).

Uso:  python3 gen_layout.py [--install]      (richiede numpy, scipy e Pillow)
Scrive narrows_layout.json, narrows_height.r16 e narrows_map.png; con --install copia i primi due in src/levels/narrows/data.
La forma della terra sta in gen_strait.py, case e oggetti in gen_harbour.py; le pareti scolpite si rifanno con gen_rock.py.
"""
import argparse
import json
import math
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

import gen_farshore as farshore
import gen_harbour as harbour
import gen_porto as porto
import gen_strait as g
import gen_terraces as terraces
from gen_strait import H_MAX, H_MIN, HALF, N, SEA, SEED

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import extras  # noqa: E402  (aggiunte tematiche: extra_*.py)

DATA = HERE.parents[2] / "src/levels/narrows/data"
flat = lambda line: [tuple(p[:2]) for p in line]
PATHS = {
    "south_road": dict(kind="road", pts=[(100, 240), *flat(g.SOUTH_ROAD)[1:], (31, 40), (28.4, 24)]),
    "quay_walk": dict(kind="trail", pts=[(28.4, 24), (28, 10), (28.4, -1.5), (36.4, -1.5)]),
    "quay_north": dict(kind="street", pts=[(36.4, -1.5), (36.0, -12), (35.6, -24)]),
    "quay_south": dict(kind="street", pts=[(36.4, -1.5), (36.6, 10), (36.2, 24)]),
    "harbour_stairs": dict(kind="street", pts=[(36.4, -1.5), (39, 4.6), (44.6, 6.2), (44.6, -4.8), (49, -7.4), (55.4, -7.4), (55.4, 3.8), (57.4, 8.6), (62.4, 10.2), (62.4, -1.4), (59.4, -4), (59.0, -14), (67.6, -14.4), (70.2, -11.8), (70.2, -46)]),
    "headland": dict(kind="trail", pts=[(70.2, -46), *flat(g.HEADLAND)[1:], (45.0, -58), (40.6, -56.6)]),
    "north_walk": dict(kind="trail", pts=flat(g.NORTH_WALK)),
    "north_beach": dict(kind="trail", pts=[(28.4, -1.5), (28, -16), (27.6, -30), (29.6, -44), (29.6, -68), (32, -76), (38, -82), (50, -74), (54.6, -61)]),
    "sandbar": dict(kind="trail", pts=[(28, 62), *flat(g.BAR), (-50, 52), (-53, 34), (-53.6, 22.5)]),
    "windward": dict(kind="trail", pts=[(-53.6, 22.5), (-60, 22.5), (-63.6, 20), (-75.0, 20), (-76, 8), (-78, -1.6), *flat(g.WEST_WALK)]),
    "hut_walk": dict(kind="trail", pts=[(49, 122), (38, 122), (30.6, 122), (13.4, 122)]),
    **terraces.PATHS,
}
LEGS = [("1", "La strada della costa fino al porto", ["south_road", "quay_walk"]), ("2", "Il porto a gradoni fino alla rupe", ["harbour_stairs"]), ("3", "Il cammino sopra lo stretto, verso il Floe", ["north_walk"])]


SEEDED = {k: v["pts"] for k, v in PATHS.items()}                         # la semina di gen_harbour.py guarda ancora i sentieri di prima
PATHS.update(porto.PATHS)


def poi(id, name, kind, p, r=6, phase="L", quests=(), dialogue=(), note="", zone="Lee Shore"):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=p[0], z=p[1], r=r, quests=list(quests), dialogue=list(dialogue), lore=[], note=note)


POIS = [
    poi("N01", "Coast Road", "entry", (96, 232), 8, note="Si arriva dalla terza terra: il mare, poi il faro a fasce"),
    poi("N02", "Lee Harbour", "quest", (36.0, 12.6), 8, quests=["M-10"], dialogue=["c10_arrival", "c10_headmen"], note="Il porto di Ansa: banchina, pescheria, torre delle maree"),
    poi("N03", "Tide-Keeper's Stair", "rest", (50.6, -27.4), 5, note="Riposo fra le capanne sotto gli scafi rovesciati"),
    poi("N04", "Pine Spur", "vista", (43.4, -57), 5, note="Oltre il ponte di corda: tutto lo stretto in un colpo d'occhio"),
    poi("N05", "Hut on Stilts", "quest", (12, 122), 5, quests=["F-03"], dialogue=["c10_unbound"], note="Rifugio degli Unbound: Tessel e Corwen"),
    poi("N06", "Nobody's Sandbar", "quest", (-9, 60.4), 7, quests=["M-10"], dialogue=["c10_eclipse", "c10_feast"], zone="Sandbar", note="Il banco fra le due rive, la terra di nessuno: un fuoco solo"),
    poi("N07", "Windward Village", "quest", (-62, 24), 8, quests=["M-10"], dialogue=["c10_headmen"], zone="Windward Shore", note="La riva di Dorric: muri d'acqua, imposte corallo"),
    poi("N08", "Broken Reef", "reserved", (-60, 112), 14, "F", quests=["M-10"], dialogue=["c10_adaro_after"], zone="Windward Shore", note="Scogliera dell'adaro: arena da progettare con la sessione dei combattimenti"),
    poi("N09", "Scylla's Shelf", "vista", (45, -148), 7, quests=["S-ST3"], dialogue=["c10_strait"], zone="The Strait", note="Da qui si guarda la caverna e, di sotto, il gorgo"),
    poi("N10", "Whirl Lookout", "vista", (-41, -138), 6, zone="The Strait", note="La rupe di fronte: il gorgo dall'alto"),
    poi("N11", "Moon Water", "reserved", (-10, 20), 24, "F", quests=["M-10"], dialogue=["c10_page"], zone="The Strait", note="Specchio di mare del Bakunawa: riservato alla scena dell'eclissi"),
    poi("N12", "Road to the Floe", "exit", (68, -242), 8, zone="The Strait", note="Verso il ghiaccio"),
]


POIS += [poi(id, name, kind, p, 5, note=note) for id, name, kind, p, note in terraces.POIS]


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
    grain = (noise(SEED, 110), noise(SEED + 1, 26), noise(SEED + 2, 7))
    h, field = g.shape(X, Z, grain)
    h = terraces.carve(X, Z, h, grain[2], g.box, g.ramps)
    h = farshore.shape(X, Z, h)
    fit = lambda h: np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32)
    return fit(porto.carve(X, Z, h, grain)), field, fit(h)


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
    """Pavimenti invisibili dove terreno e pezzi non combaciano: piede e testa di ogni scala, i due capi del ponte."""
    out, climbs = [], [foot for foot, _ in porto.CLIMBS]
    for (x0, z0, y0), (x1, z1, y1) in [*porto.STAIRS, *terraces.STAIRS]:
        n = math.hypot(x1 - x0, z1 - z0)
        dx, dz = (x1 - x0) / n, (z1 - z0) / n
        spot = lambda at_, y: [round(x0 + dx * at_, 2), round(y, 3), round(z0 + dz * at_, 2)]
        out.append([2.0, spot(-1.6, at(h, x0 - dx * 1.6, z0 - dz * 1.6)), spot(-0.1, y0 + 0.02)])
        head = [spot(n, y1 + 0.02), spot(n + 0.5, y1 + 0.02), spot(n + 1.9, at(h, x1 + dx * 1.9, z1 + dz * 1.9))]
        if (x0, z0, y0) in climbs:                                          # la scala grande finisce gia' a filo: basta il piano
            head[0][1] = head[1][1] = round(y1, 3)
        else:
            head.insert(0, spot(n - 0.9, y1 - 0.9 * (y1 - y0) / n + 0.02))
        out.append([2.0, *head])
    out.append([2.2, [104.9, 38.62, 11.6], [106.6, round(at(h, 106.6, 9.6), 3), 9.6]])  # dalla scala all'affumicatoio il sentiero gira: rampa anche di lato
    for x, way, bz, by in [(x, way, bz, by) for (x0, bz, by), (x1, _, _) in porto.BRIDGES for x, way in ((x0, 1), (x1, -1))]:     # i due capi dei ponti di corda
        out.append([1.4, [x - 0.5 * way, by - 0.04, bz], [x + 0.2 * way, by + 0.02, bz], [x + 1.8 * way, round(at(h, x + 1.8 * way, bz), 2), bz]])
    out.append([0.8, [33.75, porto.Q, -0.6], [33.75, porto.Q, 5.0]])          # l'angolo fra pontile e banchina, che chi cammina taglia corto
    hz = g.HUT[1]                                                           # dalla sabbia alle assi del pontile
    out.append([2.2, [33.8, round(at(h, 33.8, hz), 2), hz], [30.9, SEA + 0.52, hz], [30.2, SEA + 0.52, hz]])
    return out


def picture(h, objects, path):
    """Mappa ombreggiata, 3 pixel al metro."""
    k = 3
    big = np.asarray(Image.fromarray(h).resize((N * k, N * k), Image.BILINEAR))
    gz, gx = np.gradient(big, 1 / k)
    light = np.clip(0.62 + (-gx * 0.5 - gz * 0.35) / np.sqrt(1 + gx ** 2 + gz ** 2), 0.15, 1.15)[..., None]
    img = np.where((big < SEA)[..., None], np.array([40, 96, 130]), np.array([196, 184, 130])) * light
    img = np.where(((big % 5 < 0.12) & (big > SEA + 2))[..., None], img * 0.8, img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    m = lambda p: ((p[0] + HALF) * k, (p[1] + HALF) * k)
    for p in PATHS.values():
        d.line([m(q) for q in p["pts"]], fill=(150, 90, 40), width=3)
    for o in objects:
        x, y = m((o["x"], o["z"]))
        r = 8 if any(s in o["k"] for s in ("house", "cabin", "monger", "tower", "hut", "stairs")) else 2
        d.rectangle([x - r, y - r, x + r, y + r], fill=(150, 80, 50) if r == 8 else (70, 90, 130))
    for p in POIS:
        x, y = m((p["x"], p["z"]))
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(240, 200, 60), outline=(30, 30, 30))
        d.text((x + 9, y - 6), p["id"] + " " + p["name"], fill=(20, 20, 20))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true", help="copia JSON e R16 in src/levels/narrows/data")
    a = ap.parse_args()
    h, field, seeded = build()
    ground, before = lambda x, z: at(h, x, z), lambda x, z: at(seeded, x, z)
    objects = harbour.objects(before, field, list(SEEDED.values()))
    porto.apply(objects, before, ground)
    harbour.HOMES[:] = porto.homes(harbour.HOMES)
    objects, far_pois, far_lamps = farshore.apply(objects, ground)
    PATHS["farshore"] = dict(kind="trail", pts=farshore.PATH)     # dopo gli oggetti: la semina di scogli e merci non cambia
    terraces.trim_shadows(objects)
    lights = harbour.lights()
    for key, more in terraces.lights().items():
        lights[key] += more
    lights["lamps"] += far_lamps
    porto.lights(lights, objects, ground)
    legs = []
    for num, name, keys in LEGS:
        pts = [list(p) for key in keys for p in PATHS[key]["pts"]]
        size, up, steep = walk(h, pts)
        legs.append(dict(leg=num, name=name, length_m=size, climb_m=up, steepest_deg=steep, pts=pts))
    for key, path in PATHS.items():
        print("  sentiero", key, *walk(h, path["pts"]))
    rows = {k: [[[round(float(v), 2) for v in p] for p in line[::2]]] for k, line in g.rows().items()}
    # la sabbia dipinta si ferma al filo delle due banchine
    rows["east_sand"] = [[[min(x, harbour.FRONT + 0.4) if -28 < z < 28 else x, z] for x, z in rows["east_cliff"][0]]]
    rows["west_sand"] = [[[max(x, -58.2) if 5 < z < 47 else x, z] for x, z in rows["west_cliff"][0]]]
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="2 x 2", vertex_spacing=1.0, height_range=[H_MIN, H_MAX], r16_file="narrows_height.r16",
                     r16_format="uint16 little-endian, righe da nord a sud, colonne da ovest a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)", water_level_y=SEA),
        objects=objects, decks=decks(h), **lights, lift=terraces.LIFT, lines=rows, dry=farshore.DRY, trodden=[[x, z, 6.0] for _, x, z, _, y in harbour.HOMES if y > 12.7] + terraces.trodden() + [list(c) for c in porto.CLEAR],
        paved=[[*r] for r, _ in [*[f[:2] for f in porto.FLOORS if f[2]], *g.FLOORS[4:5], *g.FLOORS[7:9], *g.WEST_FLOORS, *[f for f in terraces.FLOORS if f[1] < terraces.C]]], whirlpool=[*g.WHIRL, 9.0], cave=[*g.CAVE],
        paths={k: dict(kind=v["kind"], length_m=walk(h, v["pts"])[0], pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=[dict(p, y=round(max(ground(p["x"], p["z"]), SEA + 0.5), 2)) for p in POIS] + far_pois, inkwells=[], arenas={}, critical_path=legs, critical_path_total_m=sum(leg["length_m"] for leg in legs),
    )
    extras.apply(HERE, data, ground)
    (HERE / "narrows_layout.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    np.round((h - H_MIN) / (H_MAX - H_MIN) * 65535).astype("<u2").tofile(HERE / "narrows_height.r16")
    picture(h, objects, HERE / "narrows_map.png")
    if a.install:
        for name in ("narrows_layout.json", "narrows_height.r16"):
            shutil.copy(HERE / name, DATA)
    print("ok:", len(objects), "oggetti, quote", round(float(h.min()), 1), round(float(h.max()), 1))


if __name__ == "__main__":
    main()
