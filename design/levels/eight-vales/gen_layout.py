"""Eight Vales, la valle piu' bassa: heightmap, layout e mappa del livello pilota (512 x 512 m).

Uso:  python3 gen_layout.py [--install]      (richiede numpy e Pillow)
Scrive eight_vales_layout.json, eight_vales_height.r16 ed eight_vales_map.png; con --install copia i primi due in
src/levels/eight_vales/data. La gola e il pianoro stanno in gen_vale.py, il borgo in gen_village.py; le pareti
scolpite si rifanno con gen_rock.py dopo ogni cambio di quote.
"""
import argparse
import json
import math
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

import gen_vale as vale
import gen_village as village
from gen_vale import H_MAX, H_MIN, HALF, N, SEED, g
from gen_village import w

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import extras  # noqa: E402  (aggiunte tematiche: extra_*.py)

DATA = HERE.parents[2] / "src/levels/eight_vales/data"

STEPS_XZ = [g(p[:2]) for p in vale.STEPS]
CLIMB = [vale.LEDGE[0], vale.LEDGE[1], vale.STAIRS[0][0], vale.STAIRS[0][1], vale.STAIRS[1][0], vale.STAIRS[1][1], (7.7, 40.2), vale.BRIDGE[1]]
LEFT = [vale.BRIDGE[0], (-12.6, 38.8), *vale.STAIRS[2], *vale.STAIRS[3], *vale.STAIRS[4], (-12.0, 84.0)]
S = village.STAIRS
PATHS = {
    "road_in": dict(kind="road", pts=[g(p) for p in vale.ROAD_IN]),
    "ford": dict(kind="stones", pts=[g((-9.4, 2.4)), *[g(p) for p in vale.FORD], STEPS_XZ[0]]),
    "gorge_steps": dict(kind="steps", pts=STEPS_XZ),
    "gorge_climb": dict(kind="trail", pts=[g(p[:2]) for p in CLIMB]),
    "red_bridge": dict(kind="bridge", pts=[g(vale.BRIDGE[1]), g(vale.BRIDGE[0])]),
    "gorge_cut": dict(kind="trail", pts=[g(p[:2]) for p in LEFT]),
    "vale_path": dict(kind="trail", pts=[tuple(p) for p in vale.VALE_PATH]),
    "village_street": dict(kind="street", pts=[(8.5, 9.5), *[w(p[:2]) for p in village.STREET[1:]]]),
    "ridge": dict(kind="trail", pts=[w(p[:2]) for p in village.RIDGE]),
    "west_return": dict(kind="trail", pts=[w(p[:2]) for p in village.WEST]),
    "shop_lane": dict(kind="street", pts=[w(p) for p in village.SHOP_LANE]),
}
LEGS = [("1", "Strada, guado e gradoni fino al riparo", ["road_in", "ford", "gorge_steps"]), ("2", "Cengia, scale e ponte rosso", ["gorge_climb", "red_bridge"]),
        ("3", "Taglio nella roccia e risaie", ["gorge_cut", "vale_path"]), ("4", "Il borgo, dalla piazza del forno alla casa degli anziani", ["village_street"]), ("5", "Cresta dei pini e belvedere", ["ridge"])]


def poi(id, name, kind, p, r=6, phase="L", quests=(), dialogue=(), lore=(), note="", zone="Gorge"):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=p[0], z=p[1], r=r, quests=list(quests), dialogue=list(dialogue), lore=list(lore), note=note)


POIS = [
    poi("V01", "Vale Road", "entry", g((-42, -98)), 8, note="Ingresso della terra dalla valle a sud"),
    poi("V02", "Ford Stones", "shortcut", g((0, 2.5)), 6, note="Guado a pietre davanti alla pozza: prima vista del ponte rosso, dove si arrivera' piu' tardi"),
    poi("V03", "Traveller's Shelter", "rest", g((21, 19)), 4, note="Riposo R1 col tetto d'ardesia"),
    poi("V04", "Red Bridge", "quest", g((-2, 38)), 6, quests=["M-07"], note="EV-4: di notte Maren racconta qui il racconto vietato"),
    poi("V05", "Rice Terraces", "vista", (-30, 44), 6, zone="Vale", note="Risaie a ventaglio: dal ponticello si vede tutto il borgo"),
    poi("V06", "Cloud Edge", "vista", (31, 42), 6, zone="Vale", note="Ciglio sul mare di nuvole: si vedono le altre valli"),
    poi("V07", "Oven Square", "quest", w((0.2, 0.8)), 6, quests=["M-07"], zone="Village", note="Piazza del forno: gli anziani delle valli si parlano solo qui"),
    poi("V08", "Water Mill", "lore", w((-9.6, 12.4)), 4, zone="Village", note="Il mulino gira anche adesso che nessuno porta grano"),
    poi("V09", "Teahouse", "quest", w((1.2, 19.2)), 4, quests=["M-07"], zone="Village", note="Casa da te' col ponte coperto: qui si convince la prima valle"),
    poi("V10", "Village Rest", "rest", w((7.6, 37.0)), 4, zone="Village", note="Riposo R2 fra padiglione e casa col ballatoio"),
    poi("V11", "House of Old Tam and Old Edda", "quest", w((-1.8, 52)), 6, quests=["M-07"], zone="Village", note="EV-1: sette letti rifatti. Maren e' la piu' calma della stanza"),
    poi("V12", "Pine Ridge Lookout", "vista", w((17, 126)), 7, zone="Ridge", note="EV-8: da qui, lontanissimo, il nido del Simurgh"),
    poi("V13", "Poisoned Pass", "reserved", w((-38, 118)), 14, "F", zone="Ridge", note="EV-2, il tatzelwurm: riservato"),
    poi("V14", "Eight Gates Field", "reserved", (60, -215), 30, "F", zone="North", note="EV-6, otto porte e otto tini: arena riservata, da progettare con la sessione dei combattimenti"),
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
    waves = (noise(SEED, 110), noise(SEED + 1, 28), noise(SEED + 2, 7))
    h, drop = vale.land(X, Z, waves)
    h, flat = vale.rice(X, Z, h)
    h = village.shape(X, Z, h, waves[1], drop)
    h = village.restore(X, Z, vale.carve(X, Z, h, waves))
    h, line = vale.vale(X, Z, h)
    flat &= vale.line_field(X, Z, line)[0] > 2.4
    flat &= vale.line_field(X, Z, vale.RIVER)[0] > 5.0
    flat &= vale.line_field(X, Z, village.lift(village.WEST))[0] > 2.4
    return np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32), flat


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


def segments(line):
    return [[list(a), list(b)] for a, b in zip(line, line[1:])]


def decks(h):
    """Piani invisibili su cui si cammina dove modulo e terreno non combaciano: guado, ripiani di roccia, soglie di
    scale e ponti. Ognuno e' [larghezza, [x, y, z], ...], con le quote del piano di calpestio."""
    ground = lambda x, z: at(h, x, z) + 0.02
    out = []

    def strip(points, wide=2.2):
        out.append([wide, *[[round(float(x), 2), round(float(y), 3), round(float(z), 2)] for x, y, z in points]])

    def sill(x, z, y, dx, dz, slope=0.0, outer=1.7, wide=2.2, inner=0.3):
        """Dalla testa di un modulo, in quota `y`, al terreno davanti; (dx, dz) guarda in fuori; `slope` e' la pendenza del modulo."""
        a, b = (x - dx * inner, z - dz * inner), (x + dx * outer, z + dz * outer)
        strip([(a[0], y - slope * inner, a[1]), (x, y, z), (b[0], ground(*b), b[1])], wide)

    ford = [(*g(p), vale.POOL_Y + 0.33) for p in vale.FORD]
    start, end = g((-9.6, 2.4)), g((10.2, 2.4))
    strip([(start[0], ground(*start), start[1]), *[(x, y, z) for x, z, y in ford], (end[0], 40.6, end[1]), (*np.array([g((11.4, 3.6))[0], 40.72]), g((11.4, 3.6))[1])], 1.5)
    links = [vale.to_map(line) for line in [vale.LEDGE] + vale.LINKS] + [village.lift(line) for line in (*village.LINKS[:5], *village.LINKS[-3:])]
    stairs = [vale.to_map(s) for s in vale.STAIRS] + [village.lift(s) for s in village.STAIRS]
    heads = [(b, a) for a, b in stairs] + [(a, b) for a, b in stairs]
    joined = [p for line in links for p in (line[0], line[-1])]
    for line in links:
        line = [tuple(p) for p in line]
        for k, after in ((0, 1), (-1, -2)):                                 # dove la via piega, il piano non deve sporgere sopra i gradini
            for end, other in heads:
                if math.hypot(end[0] - line[k][0], end[1] - line[k][1]) > 0.3:
                    continue
                size = math.hypot(end[0] - other[0], end[1] - other[1])
                dx, dz = (end[0] - other[0]) / size, (end[1] - other[1]) / size
                far = math.hypot(line[after][0] - end[0], line[after][1] - end[1])
                if ((line[after][0] - end[0]) * dx + (line[after][1] - end[1]) * dz) / far > 0.9:
                    continue
                moved = (end[0] + dx * 1.15, end[1] + dz * 1.15, end[2])
                strip([(end[0], end[2], end[1]), (end[0] + dx * 2.2, end[2], end[1] + dz * 2.2)])
                line[k] = moved
        strip([(x, y, z) for x, z, y in line])
    top = village.BASE + 3 * village.R                                      # testate del ponte coperto e passaggio dietro la casa da te', sul ciglio
    for line, wide in ([(1.4, -0.01), (2.6, 0.0), (3.4, 0.02)], 2.4), ([(9.0, 0.02), (10.8, 0.0)], 2.4):
        strip([(w((u, 21.2))[0], top + y, w((u, 21.2))[1]) for u, y in line], wide)
    for line, y, wide in ([(-8.4, 11.4), (-5.4, 10.8), (-2.3, 8.4)], village.R, 1.6), ([(-5.0, 0.4), (-2.3, 1.9), (-0.7, 0.3)], 0.0, 1.4), ([(-1.3, -1.35), (0.1, 0.2)], 0.0, 2.6):   # dietro il muro il terreno scende prima del ciglio
        strip([(w(p)[0], village.BASE + y + 0.01, w(p)[1]) for p in line], wide)
    strip([(w((2.75, v))[0], top + 0.01, w((2.75, v))[1]) for v in (20.8, 28.4)], 1.5)
    alone = lambda p: all(math.hypot(p[0] - q[0], p[1] - q[1]) > 0.5 for q in joined)
    for a, b in stairs + [vale.to_map(vale.STEPS), village.lift(village.SHOP_STEPS)]:
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        dx, dz = (b[0] - a[0]) / size, (b[1] - a[1]) / size
        slope = (b[2] - a[2]) / size
        if alone(b):
            sill(b[0], b[1], b[2], dx, dz, slope)
        if alone(a):
            sill(a[0], a[1], a[2], -dx, -dz, -slope)
    (x, z), turn, wide = vale.VALE_BRIDGE
    arcs = [(x, z, 69.86, turn, wide), (*w(village.ARC[0]), village.BASE + village.ARC[1] + 0.01, 0.0, 1.0)]
    for x, z, y, yaw, wide in arcs:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for side in (-1, 1):
            sill(x + side * 2.45 * wide * c, z - side * 2.45 * wide * s, y, side * c, -side * s, -0.3, 1.9, 1.5 * wide)
    return out


def lines(flat):
    """Linee lungo cui lo scatter fa crescere le cose."""
    return dict(
        rice_rows=vale.rice_rows(flat),
        rice_lips=vale.rice_lips(flat),
        rice_plants=vale.rice_rows(flat, 5),        # file piantate, rade: fra l'una e l'altra si vede l'acqua
        gorge_walk=[[list(g(p[:2])) for p in vale.STEPS], [list(g(p[:2])) for p in CLIMB[:-1]], [list(g(p[:2])) for p in LEFT[1:]]],
        pool=[[list(g((vale.POOL["c"][0] + (vale.POOL["a"] + 1.5) * math.cos(t), vale.POOL["c"][1] + (vale.POOL["b"] + 1.5) * math.sin(t)))) for t in np.linspace(0, 2 * math.pi, 25)]],
        river=[[[x, z] for x, z, _ in vale.RIVER], [list(g(p)) for p in vale.OUTFLOW]],
        brook=[[list(w(p[:2])) for p in village.BROOK]],
        wall_foot=[[list(w(spec["poly"][i])), list(w(spec["poly"][(i + 1) % len(spec["poly"])]))] for spec in village.SHELVES for i in spec["walls"]],
        street=[[list(p) for p in PATHS["village_street"]["pts"]]],
        trail_edges=[[list(p) for p in PATHS[k]["pts"]] for k in ("vale_path", "west_return", "gorge_cut")],
    )


def picture(h, objects, path):
    """Mappa ombreggiata, 3 pixel al metro, con sentieri, moduli e luoghi."""
    k = 3
    big = np.asarray(Image.fromarray(h).resize((N * k, N * k), Image.BILINEAR))
    gz, gx = np.gradient(big, 1 / k)
    light = np.clip(0.62 + (-gx * 0.5 - gz * 0.35) / np.sqrt(1 + gx ** 2 + gz ** 2), 0.15, 1.15)[..., None]
    t = np.clip((big - 30) / 130, 0, 1)[..., None]
    img = (np.array([104, 150, 96]) * (1 - t) + np.array([196, 186, 172]) * t) * light
    img = np.where((big % 5 < 0.12)[..., None], img * 0.8, img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    m = lambda p: ((p[0] + HALF) * k, (p[1] + HALF) * k)
    d.line([m(p[:2]) for p in vale.RIVER], fill=(60, 140, 190), width=9)
    d.line([m(w(p[:2])) for p in village.BROOK], fill=(60, 140, 190), width=5)
    for p in PATHS.values():
        d.line([m(q) for q in p["pts"]], fill=(120, 70, 30), width=3)
    for o in objects:
        x, y = m((o["x"], o["z"]))
        r = 8 if any(s in o["k"] for s in ("house", "bakery", "shop", "mill", "pavilion", "shelter")) else 2
        d.rectangle([x - r, y - r, x + r, y + r], fill=(180, 60, 40) if r == 8 else (40, 70, 40))
    for p in POIS:
        x, y = m((p["x"], p["z"]))
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(240, 200, 60), outline=(30, 30, 30))
        d.text((x + 9, y - 6), p["id"] + " " + p["name"], fill=(20, 20, 20))
    im.save(path)


def mill_spouts(h, objects):
    """Getti del mulino (tavola 06): dalla canaletta sulla ruota, dalla ruota al ruscello, e il troppopieno accanto."""
    mill = next(o for o in objects if o["k"] == "mountain_water_mill")
    size, turn = mill.get("s", 1.0), math.radians(mill["yaw"])
    found = []
    # x, quota e z nel pezzo; giro rispetto al mulino; larghezza; salto (None: fino a terra); gettata
    for x, y, z, yaw, width, drop, throw in ((0.12, 2.86, 2.37, 90, 0.50, 0.75, 0.40), (2.15, 1.20, 2.37, 90, 0.62, None, 0.35), (-0.85, 2.98, 2.62, 0, 0.60, None, 0.55)):
        at_x = mill["x"] + size * (x * math.cos(turn) + z * math.sin(turn))
        at_z = mill["z"] + size * (z * math.cos(turn) - x * math.sin(turn))
        top = mill["y"] + y * size
        facing = turn + math.radians(yaw)
        foot = at(h, at_x + math.sin(facing) * throw, at_z + math.cos(facing) * throw)
        found.append(dict(x=round(at_x, 2), y=round(top, 2), z=round(at_z, 2), yaw=round(mill["yaw"] + yaw, 1), width=width,
                          drop=round(top - foot if drop is None else drop * size, 2), throw=throw))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true", help="copia JSON e R16 in src/levels/eight_vales/data")
    a = ap.parse_args()
    h, flat = build()
    objects = vale.objects() + village.objects()
    objects += json.loads((HERE / "props_placed.json").read_text())      # tavole 142-149 (place_props.py)
    objects += json.loads((HERE / "zones_placed.json").read_text())      # zone di estensione (place_zones.py)
    legs = []
    for num, name, keys in LEGS:
        pts = [list(p) for key in keys for p in PATHS[key]["pts"]]
        size, up, steep = walk(h, pts)
        legs.append(dict(leg=num, name=name, length_m=size, climb_m=up, steepest_deg=steep, pts=pts))
        print("tratto", num, name, size, "m, salita", up, "m, pendenza massima", steep)
    pois = [dict(p, y=round(at(h, p["x"], p["z"]), 2)) for p in POIS]
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="2 x 2", vertex_spacing=1.0, height_range=[H_MIN, H_MAX], r16_file="eight_vales_height.r16",
                     r16_format="uint16 little-endian, righe da nord a sud, colonne da ovest a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)", water_level_y=None),
        pool=dict(c=list(g(vale.POOL["c"])), a=vale.POOL["a"], b=vale.POOL["b"], y=vale.POOL_Y), shelf_y=vale.SHELF_Y,
        spouts=mill_spouts(h, objects),
        falls=[dict(x=f["u"], z=g((0, f["lip"]))[1], top=f["top"], foot=f["foot"], width=f["width"], throw=f["throw"]) for f in (vale.LOWER_FALL, vale.UPPER_FALL)],
        river=dict(pts=[[x, z] for x, z, _ in vale.RIVER], width_m=vale.RIVER_HALF * 2), outflow=[list(g(p)) for p in vale.OUTFLOW], shelf_stream=[list(g((-2.0, v))) for v in (50.2, 46, 41, 36, 31, 30.1)],
        brook=[list(w(p[:2])) for p in village.BROOK],
        objects=objects, decks=decks(h), **village.lights(),
        trodden=[[*w(p), 5.5] for _, p, _, _ in village.HOUSES] + [[*w(p), 3.0] for _, p, _, _ in village.THINGS],
        lines=lines(flat), paved=[[*w(p), 2.2, 1.0] for _, spots in village.PAVED for p in spots] + [[*w(p[:2]), p[2], 1.0] for p in village.FLOORS],
        paths={k: dict(kind=v["kind"], length_m=walk(h, v["pts"])[0], pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=pois, inkwells=[], arenas={}, critical_path=legs, critical_path_total_m=sum(leg["length_m"] for leg in legs),
    )
    extras.apply(HERE, data, lambda x, z: at(h, x, z))
    (HERE / "eight_vales_layout.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    np.round((h - H_MIN) / (H_MAX - H_MIN) * 65535).astype("<u2").tofile(HERE / "eight_vales_height.r16")
    picture(h, objects, HERE / "eight_vales_map.png")
    if a.install:
        for name in ("eight_vales_layout.json", "eight_vales_height.r16"):
            shutil.copy(HERE / name, DATA)
    print("ok:", len(objects), "oggetti,", len(data["lines"]["rice_rows"]), "file di riso, quote", round(float(h.min()), 1), round(float(h.max()), 1))


if __name__ == "__main__":
    main()
