"""Rimette il borgo sotto la rovina sull'inquadratura della sua tavola, senza rigenerare la mappa.

`hollow_plains_layout.json` ha correzioni fatte a mano fuori dal borgo: qui si riscrivono solo gli oggetti del borgo
e le poche voci che dipendono da loro (sentiero, ruscello, fumi, terra battuta, linee del verde), con la pianta di
`gen_borgo.py`. Il terreno e i colori cambiano solo nella finestra del colle. Si puo' rilanciare quante volte si vuole.

    python3 design/levels/hollow-plains/recompose_borgo.py
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image

import gen_borgo as borgo
import gen_layout as land
import gen_places as places

DATA = os.path.join(land.HERE, "..", "..", "..", "src", "levels", "hollow_plains", "data")
LAYOUT = os.path.join(DATA, "hollow_plains_layout.json")
ZONE = "nw_hill"
WINDOW = (-560, -520, -300, -270)                       # x0, z0, x1, z1: il colle e il suo piede
# cio' che e' cresciuto da solo resta dov'e', se il terreno nuovo lo regge
WILD = ("red_bush", "sage_bush", "rubble", "mushroom_cluster", "dead_tree", "fallen_trunk", "old_stump", "boulder", "turf_edge")
STEEP = 0.75                                            # oltre questa pendenza un cespuglio posato cade


def local(x, z):
    s, c = math.sin(math.radians(borgo.AXIS)), math.cos(math.radians(borgo.AXIS))
    dx, dz = x - borgo.HILL[0], z - borgo.HILL[1]
    return dx * c - dz * s, dx * s + dz * c


def in_borgo(x, z):
    u, v = local(x, z)
    return -40 < u < 40 and -45 < v < 66


def steepness(h, x, z):
    p = [land.sample_height(h, x + a, z + b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))]
    return math.hypot(p[0] - p[1], p[2] - p[3]) / 4


def new_items():
    """Il borgo di gen_borgo.py, con le voci che gen_layout calcolava dopo la posa."""
    pl = land.Placer()
    places.hill_hamlet(pl, land.near_road)
    problems = places.check(pl.items, land.near_road)
    if problems:
        raise SystemExit("pianta da correggere:\n  " + "\n  ".join(problems))
    return pl.items


def merge_objects(old, h, fresh):
    """Tiene l'ordine dei vecchi oggetti: quelli del borgo lasciano il posto ai nuovi, il resto non si tocca."""
    solid = [i for i in fresh if i["k"] in places.FOOT]
    kept, dropped = [], []
    for item in old:
        if item["zone"] != ZONE or not in_borgo(item["x"], item["z"]):
            kept.append(item)
            continue
        x, z = item["x"], item["z"]
        u, v = local(x, z)
        clear = all(places.gap(i, x, z) > 0.8 for i in solid) and borgo.near((u, v), borgo.LANE) > 1.9 and not borgo.on_stairs((u, v))
        clear = clear and borgo.near((u, v), borgo.BROOK) > 0.9 and all(math.hypot(i["x"] - x, i["z"] - z) > 1.3 for i in fresh)
        clear = clear and math.hypot(u - borgo.APIARY[0], v - borgo.APIARY[1]) > borgo.APIARY[2] + 1.0
        if item["k"] in WILD and "y" not in item and clear and steepness(h, x, z) < STEEP and v > -32:
            kept.append(item)
        else:
            dropped.append(item)
    return kept, dropped


def write(data, path):
    """Le liste corte tornano come le scrive gen_layout.py; una riga per oggetto."""
    objects = data.pop("objects")
    track = next(lane for lane in data["lanes"] if lane["id"] == "circle_track")       # riga aggiunta a mano
    long = lambda v: "\n".join("  " + line for line in json.dumps(v, indent=1, ensure_ascii=False).splitlines())
    text = json.dumps(data, indent=1, ensure_ascii=False)[:-2] + ',\n "objects": [\n  '
    text = text.replace(long(track), "  " + json.dumps(track, ensure_ascii=False))
    text += ",\n  ".join(json.dumps(o, ensure_ascii=False) for o in objects) + "\n ]\n}\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def paste(path, fresh, step):
    """Mette nella mappa solo la finestra del colle."""
    old = np.asarray(Image.open(path)).copy()
    im = Image.fromarray((np.clip(fresh, 0, 1) * 255).astype(np.uint8)).resize((land.N // step, land.N // step), Image.BOX)
    x0, z0, x1, z1 = [(c + land.HALF) // step for c in WINDOW]
    old[z0:z1, x0:x1] = np.asarray(im)[z0:z1, x0:x1]
    Image.fromarray(old).save(path)


def main():
    with open(LAYOUT, encoding="utf-8") as f:
        data = json.load(f)
    h = land.build_height()
    fresh = new_items()
    land.seat_walls(fresh, h)
    kept, dropped = merge_objects(data["objects"], h, fresh)
    spot = next((n for n, i in enumerate(kept) if i["zone"] == ZONE), len(kept))
    data["objects"] = kept[:spot] + fresh + kept[spot:]

    hill = lambda x, z: math.hypot(x - borgo.HILL[0], z - borgo.HILL[1]) < 90
    lanes = {lane["id"]: lane for lane in data["lanes"]}
    lanes["hill_lane"]["pts"] = [list(borgo.world(p)) for p in borgo.LANE]
    data["brooks"][0]["pts"] = [list(borgo.world(p)) for p in borgo.BROOK]
    trail = land.PATHS["ruin_trail"]
    data["paths"]["ruin_trail"].update(pts=[list(p) for p in trail["pts"]], length_m=int(round(land.poly_len(trail["pts"]))))
    data["no_cliffs"] = [c for c in data["no_cliffs"] if not hill(c[0], c[1])] + [c for c in land.crag_keeps() if hill(c[0], c[1])]
    data["smokes"] = [s for s in data["smokes"] if not hill(s[0], s[1])] + places.smokes(fresh)
    data["trodden"] = [t for t in data["trodden"] if not hill(t[0], t[1])] + [
        [i["x"], i["z"], round(land.TRODDEN[i["k"]] * i.get("s", 1.0), 1)] for i in fresh if i["k"] in land.TRODDEN and i["k"] != "castle_keep"]
    keep = borgo.world(borgo.KEEP["at"])
    data["trodden"].append([*keep, 7.0])                            # attorno alla rovina torna l'erba, resta battuto l'interno
    worn = borgo.worn(random.Random(land.SEED + 77))
    data["worn"][:len(worn)] = worn                                 # gen_layout mette per prime le chiazze del borgo
    taken = lambda x, z: any(places.gap(i, x, z) < 0.5 for i in fresh if i["k"] in places.FOOT)
    data["lines"].update(borgo.green_lines(taken))
    feet = [s for s in data["lines"]["house_foot"] if not hill(*s[0])]
    data["lines"]["house_foot"] = feet + places.house_feet(fresh, land.near_road)
    for poi in data["pois"]:
        if hill(poi["x"], poi["z"]):
            poi["y"] = round(land.sample_height(h, poi["x"], poi["z"]), 2)
    write(dict(data), LAYOUT)

    path = os.path.join(DATA, "hollow_plains_height.r16")
    ground = np.fromfile(path, "<u2").reshape(land.N, land.N)
    x0, z0, x1, z1 = [c + land.HALF for c in WINDOW]
    level = np.clip(np.round((h - land.H_MIN) / (land.H_MAX - land.H_MIN) * 65535), 0, 65535).astype("<u2")
    ground[z0:z1, x0:x1] = level[z0:z1, x0:x1]
    ground.tofile(path)
    tint, zones = land.build_zones(data["objects"])
    paste(os.path.join(DATA, "hollow_plains_tint.png"), tint, 2)
    print("colle rifatto: %d pezzi nuovi, %d tolti, %d nella mappa" % (len(fresh), len(dropped), len(kept) + len(fresh)))


if __name__ == "__main__":
    main()
