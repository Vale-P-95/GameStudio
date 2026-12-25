"""Cedar Deep, nuclei a ovest: carbonai, raccolta della resina ed erbolaria con sorgente (tavole
`cedar-deep-estensione-3-carbonai` e `-4-erbolaria`, approvate il 24/12).

Scrive `src/levels/cedar_deep/data/outposts/ovest.json`: nessun altro file del livello cambia.
Ogni pezzo ha un posto voluto (la composizione della tavola, vista da sud); attorno a quel posto si
cerca il terreno piu' piano, lontano dai sentieri e dagli altri pezzi.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "../../../src/levels/cedar_deep/data")
H_MIN, H_MAX = -4.0, 180.0

# nome: (larghezza x, altezza, profondita' z, edificio, collisione, visibile fino a)
NEW = {
    "charcoal_kiln": (4.6, 2.4, 4.5, False, True, 350),
    "charcoal_kiln_b": (3.6, 1.7, 3.4, False, True, 350),
    "coal_pit": (4.4, 1.1, 4.4, False, True, 220),
    "collier_hut": (6.6, 4.3, 4.8, True, True, 600),
    "whetting_bench": (2.6, 2.0, 2.0, False, True, 160),
    "resin_cedar": (4.2, 5.2, 4.0, False, True, 350),
    "resin_buckets": (3.0, 0.9, 1.5, False, True, 110),
    "resin_tap": (1.4, 1.5, 1.4, False, True, 110),
    "herb_house": (7.9, 4.7, 5.6, True, True, 600),
    "spring_pool": (6.4, 1.4, 6.6, False, True, 220),
    "herb_bed": (1.9, 0.8, 1.1, False, True, 90),
    "herb_bed_b": (2.8, 0.8, 1.1, False, True, 90),
    "herb_stand": (3.4, 3.0, 1.9, False, True, 160),
    "mortar_stump": (1.7, 1.1, 1.8, False, True, 90),
    "healing_bench": (2.9, 1.0, 0.8, False, True, 90),
    # dalle tavole di dettaglio (24/12): botteghe, angoli e flora
    "herb_shop": (4.0, 3.5, 3.3, True, True, 600),
    "resin_shop": (4.0, 3.3, 3.3, True, True, 600),
    "whet_shop": (4.5, 3.4, 3.1, True, True, 600),
    "collier_shelter": (3.6, 2.6, 1.9, False, True, 220),
    "wood_barrow": (2.1, 0.8, 1.2, False, True, 90),
    "coal_heap": (1.9, 1.4, 1.4, False, True, 90),
    "wood_chips": (2.6, 0.2, 2.0, False, False, 60),
    "spring_stones": (3.2, 0.1, 1.3, False, False, 60),
    "herb_pots": (1.6, 0.8, 1.2, False, True, 70),
    "towel_post": (1.8, 1.2, 1.2, False, True, 70),
    "spring_store": (1.8, 1.2, 1.3, False, True, 70),
    "foxglove": (0.9, 1.2, 0.8, False, False, 60),
    "skunk_cabbage": (1.4, 0.8, 1.2, False, False, 60),
    "bark_slabs": (1.7, 0.5, 1.2, False, False, 60),
    "wild_ginger": (0.9, 0.4, 0.8, False, False, 45),
    # secondo giro: arredi dell'erbolaria, rio, piattaforma, attrezzi e muri
    "herb_fence": (2.7, 0.7, 0.6, False, True, 90),
    "herb_lamp": (1.1, 2.1, 0.7, False, True, 110),
    "herb_barrels": (2.0, 1.2, 1.1, False, True, 90),
    "herb_steps": (3.1, 1.0, 2.8, False, True, 110),
    "herb_dry_fence": (3.5, 1.8, 0.9, False, True, 110),
    "herb_mossrocks": (2.6, 0.6, 2.0, False, True, 160),
    "cascade": (4.4, 2.4, 8.6, False, True, 220),
    "tree_platform": (5.1, 6.5, 3.8, False, True, 300),
    "tools_collier": (2.1, 1.5, 1.1, False, True, 90),
    "tools_resin": (1.9, 1.1, 0.8, False, True, 90),
    "tools_herb": (1.9, 1.7, 0.7, False, True, 90),
    "fence_twisted": (2.1, 1.4, 0.5, False, True, 110),
    "wall_logs": (2.1, 1.2, 0.8, False, True, 110),
    "wall_stone_moss": (2.1, 0.9, 0.8, False, True, 110),
    # terzo giro: passerella e moduli di parete (tavole estensione 3, 4 e 5, dettagli 5)
    "rope_bridge": (9.2, 5.6, 2.4, False, False, 220),
    "wall_planks": (2.0, 2.0, 0.8, False, True, 90),
    "wall_door": (2.0, 2.6, 1.9, False, True, 90),
    "wall_window": (2.0, 2.1, 0.6, False, True, 90),
    "roof_leanto": (2.2, 2.8, 1.5, False, True, 90),
    "palisade": (2.0, 1.6, 0.6, False, True, 90),
}

# Pezzi bassi e minuti: l'ombra non si vede quasi e costa un disegno a testa (misura sul PC del 24/12).
NO_SHADOW_UNDER = 0.8

# File di moduli a passo 2 m: nome del posto -> pezzi per modulo (la tettoia sta sopra il suo muro).
ROWS = {
    "shed_row": [("wall_window", "roof_leanto"), ("wall_planks", "roof_leanto"), ("wall_door",)],
    "palisade_row": [("palisade",), ("palisade",), ("palisade",)],
}

# Sentieri stretti fra i nuclei; l'ultimo scende agli apicoltori del thread gemello.
PATHS = {
    "refuge_to_spring": [(-150, 440), (-162, 456), (-175, 467), (-187, 473)],
    "spring_to_resin": [(-191, 474), (-203, 467), (-207, 455), (-201, 444)],
    "resin_to_colliers": [(-201, 444), (-206, 436), (-212, 430)],
    "colliers_to_hives": [(-212, 424), (-194, 413), (-170, 406), (-145, 395), (-115, 388)],
}

# Radure: terra battuta [x, z, raggio pieno, bordo] e terreno libero da alberi [x, z, raggio].
EARTH = [[-214, 426, 6, 5], [-192, 470, 4, 4], [-201, 444, 3, 3]]
SAWDUST = []
CLEAR = [[-214, 426, 18], [-191, 468, 16], [-201, 446, 10]]

# (pezzo, (x, z) voluto, rotazione: 0 = fronte a sud, tolleranza di quota sotto il pezzo)
THINGS = [
    # il campo dei carbonai
    ("charcoal_kiln", (-222.0, 421.0), 25, 1.2),
    ("charcoal_kiln_b", (-216.0, 417.0), 5, 1.0),
    ("collier_hut", (-206.0, 422.0), -20, 0.7),
    ("whetting_bench", (-208.0, 429.0), -10, 0.4),
    ("coal_pit", (-205.0, 434.0), 0, 0.8),
    ("log_stack", (-218.0, 426.0), 70, 0.8),
    ("log_pile", (-222.0, 430.0), 25, 0.8),
    ("stump_axe", (-216.0, 431.0), 0, 0.5),
    ("saw_rack", (-200.0, 418.0), -35, 0.7),
    ("tool_wall", (-211.0, 417.0), 0, 0.6),
    ("lantern_post", (-210.0, 432.0), 0, 0.5),
    # la raccolta della resina, tra il campo e la sorgente
    ("resin_cedar", (-197.0, 441.0), -25, 1.5),
    ("resin_cedar", (-209.0, 446.0), 35, 1.5),
    ("resin_cedar", (-199.0, 453.0), -10, 1.5),
    ("resin_tap", (-204.0, 439.0), 30, 0.6),
    ("resin_buckets", (-204.0, 449.0), 60, 0.5),
    # l'erbolaria con la sorgente
    ("herb_house", (-200.0, 466.0), 35, 0.6),
    ("spring_pool", (-188.0, 466.0), 0, 0.6),
    ("cascade", None, 0, 0.6),  # alle spalle della pozza
    ("healing_bench", (-183.0, 470.0), -65, 0.4),
    ("mortar_stump", (-191.0, 471.0), 0, 0.4),
    ("herb_stand", (-197.0, 474.0), 60, 0.5),
    ("herb_rack", (-194.0, 462.0), 20, 0.4),
    ("herb_bed", (-199.0, 479.0), 15, 0.4),
    ("herb_bed_b", (-193.0, 479.0), -5, 0.4),
    ("herb_bed", (-181.0, 463.0), 80, 0.4),
    ("mushroom_rack", (-207.0, 467.0), 75, 0.5),
    ("bark_basket", (-196.0, 470.0), 0, 0.4),
    ("lantern_post", (-187.0, 476.0), 0, 0.5),
    ("lantern_post", (-168.0, 458.0), 0, 0.5),
    # botteghe: l'affilatore al campo, la resina tra i cedri incisi, l'erborista sulla via della sorgente
    ("whet_shop", (-197.0, 429.0), -40, 0.6),
    ("resin_shop", (-190.0, 449.0), -30, 0.6),
    ("herb_shop", (-176.0, 459.0), -20, 0.5),
    # angoli dei carbonai
    ("collier_shelter", (-225.0, 414.0), 30, 0.7),
    ("wood_barrow", (-219.0, 436.0), 50, 0.5),
    ("coal_heap", (-226.0, 425.0), 0, 0.5),
    ("wood_chips", (-214.0, 424.0), 15, 0.5),
    ("bark_slabs", (-193.0, 438.0), 40, 0.5),
    ("bark_slabs", (-206.0, 455.0), -70, 0.5),
    # angolo della sorgente
    ("spring_stones", (-185.0, 472.5), 40, 0.4),
    ("towel_post", (-183.0, 466.0), -80, 0.4),
    ("spring_store", (-185.0, 459.0), 10, 0.5),
    ("herb_pots", (-193.0, 468.5), 0, 0.4),
    ("herb_pots", (-196.0, 459.0), 40, 0.5),
    # arredi dell'erbolaria (tavola estensione 4)
    ("herb_steps", (-178.0, 466.0), -25, 0.6),
    ("herb_barrels", (-205.0, 473.0), 40, 0.5),
    ("herb_dry_fence", (-205.0, 478.0), 60, 0.5),
    ("herb_fence", (-197.0, 482.0), 5, 0.4),
    ("herb_fence", (-192.0, 482.5), -8, 0.4),
    ("herb_lamp", (-184.0, 478.0), -30, 0.5),
    ("herb_lamp", (-180.0, 470.0), 40, 0.5),
    ("herb_mossrocks", (-182.0, 463.0), 70, 0.6),
    ("herb_mossrocks", (-195.0, 457.0), -20, 0.6),
    # piattaforma sull'albero del campo, attrezzi e muri (tavole estensione 3 e 5, dettagli 2 e 5)
    ("tree_platform", (-197.0, 420.0), -25, 1.4),
    ("tools_collier", (-211.0, 436.0), 20, 0.5),
    ("tools_resin", (-194.0, 445.0), -40, 0.5),
    ("tools_herb", (-172.0, 463.0), -30, 0.5),
    ("wall_logs", (-229.0, 420.0), 90, 0.6),
    ("wall_logs", (-229.0, 422.0), 90, 0.6),
    ("fence_twisted", (-221.0, 439.0), 35, 0.6),
    ("fence_twisted", (-199.0, 438.0), -40, 0.6),
    ("wall_stone_moss", (-210.0, 477.0), 70, 0.6),
    ("wall_stone_moss", (-172.0, 473.0), -55, 0.6),
    # ricovero di assi e palizzata al campo dei carbonai (lontano dall'erbolaria, che e' al limite)
    ("shed_row", (-212.0, 410.0), 0, 0.7),
    ("palisade_row", (-228.0, 434.0), 60, 0.8),
    # flora
    ("skunk_cabbage", (-184.0, 461.0), 0, 0.5),
    ("skunk_cabbage", (-192.0, 459.0), 120, 0.6),
    ("foxglove", (-202.0, 473.0), 0, 0.6),
    ("foxglove", (-188.0, 483.0), 90, 0.6),
    ("foxglove", (-179.0, 475.0), 200, 0.6),
    ("wild_ginger", (-190.0, 456.0), 0, 0.6),
    ("wild_ginger", (-204.0, 461.0), 70, 0.6),
    ("wild_ginger", (-181.0, 480.0), 150, 0.6),
]


def load_heights():
    raw = np.fromfile(os.path.join(DATA, "cedar_deep_height.r16"), "<u2").reshape(1024, 1024)
    return raw / 65535.0 * (H_MAX - H_MIN) + H_MIN


def height(h, x, z):
    """Quota bilineare, come la legge il gioco (un vertice al metro)."""
    fx, fz = x + 512.0, z + 512.0
    ix, iz = int(fx), int(fz)
    tx, tz = fx - ix, fz - iz
    a = h[iz, ix] * (1 - tx) + h[iz, ix + 1] * tx
    b = h[iz + 1, ix] * (1 - tx) + h[iz + 1, ix + 1] * tx
    return float(a * (1 - tz) + b * tz)


def segment(p, a, b):
    ax, az = a
    dx, dz = b[0] - ax, b[1] - az
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz or 1.0)))
    return math.hypot(p[0] - ax - dx * t, p[1] - az - dz * t)


def corners(x, z, w, d, yaw, shrink=1.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(x, z)]
    for u in (-0.5, 0.0, 0.5):
        for v in (-0.5, 0.0, 0.5):
            pts.append((x + (u * w * c + v * d * s) * shrink, z + (-u * w * s + v * d * c) * shrink))
    return pts


def main():
    h = load_heights()
    old = {}
    for name in ("cedar_deep_objects.json", "../../hollow_plains/data/hollow_plains_objects.json"):
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            old.update(json.load(f)["kinds"])
    kinds = {}
    for name, (w, tall, d, building, collide, far) in NEW.items():
        kind = {"kit": "forest_" + name, "shape": "", "size": [w, tall, d], "collide": "kit" if collide else "none",
                "visible_to": far, "shadow": building or tall > NO_SHADOW_UNDER}
        if building:
            kind["building"] = True
        else:
            kind["steps"] = [18, 45]
            kind["far_shadow"] = False
        kinds["forest_" + name] = kind

    lines = [p for p in PATHS.values()]
    objects, taken, report = [], [], []
    trodden = [list(c) for c in CLEAR]
    for name, spot, yaw, tolerance in THINGS:
        wx, wz = spot or (0.0, 0.0)
        k = "forest_" + name
        if name == "cascade":
            pool = next(o for o in objects if o["k"] == "forest_spring_pool")
            cx, cz = pool["x"], pool["z"] - 6.0
            objects.append({"k": k, "x": cx, "y": round(pool["y"] - 0.1, 2), "z": round(cz, 2), "yaw": 0, "zone": "west"})
            taken.append((cx, cz, 3.6))
            trodden.append([cx, round(cz, 1), 5.0])
            report.append((name, cx, round(cz, 1), pool["y"], 0.0))
            continue
        w, _, d = (2.0 * len(ROWS[name]), 0, 1.5) if name in ROWS else (kinds.get(k) or old[k])["size"]
        r = 0.42 * math.hypot(w, d)
        best = None
        for step in range(700):
            dist = step * 0.012
            angle = step * 2.39996
            x, z = wx + dist * math.cos(angle), wz + dist * math.sin(angle)
            if any(math.hypot(x - ox, z - oz) < r + orad for ox, oz, orad in taken):
                continue
            if any(segment((x, z), a, b) < r * 0.8 + 0.7 for line in lines for a, b in zip(line, line[1:])):
                continue
            ys = [height(h, px, pz) for px, pz in corners(x, z, w, d, yaw, 0.85)]
            span = max(ys) - min(ys)
            score = max(0.0, span - tolerance) * 10 + dist * 0.1 + span * 0.3
            if best is None or score < best[0]:
                best = (score, x, z, ys, span)
        if best is None:
            raise SystemExit(f"senza posto: {name} {wx},{wz}")
        _, x, z, ys, span = best
        # Gli edifici stanno a meta' pendio (il pavimento ha zoccolo e rampa), il resto appoggia in basso.
        y = (min(ys) + max(ys)) / 2 if name in ("collier_hut", "herb_house", "whet_shop", "resin_shop", "herb_shop") else float(np.percentile(ys, 25))
        if name in ROWS:
            turn = math.radians(yaw)
            for i, pieces in enumerate(ROWS[name]):
                off = 2.0 * (i - (len(ROWS[name]) - 1) / 2)
                objects += [{"k": "forest_" + piece, "x": round(x + off * math.cos(turn), 2),
                             "z": round(z - off * math.sin(turn), 2), "y": round(y, 2), "yaw": yaw, "zone": "west"}
                            for piece in pieces]
        else:
            objects.append({"k": k, "x": round(x, 2), "z": round(z, 2), "y": round(y, 2), "yaw": yaw, "zone": "west"})
        taken.append((x, z, r))
        trodden.append([round(x, 1), round(z, 1), round(r + 0.8, 1)])
        report.append((name, round(x, 1), round(z, 1), round(y, 2), round(span, 2)))

    # La passerella parte dalla piattaforma (x +5,78 e z +0,7 nel suo riferimento) e arriva a un secondo cedro.
    deck = next(o for o in objects if o["k"] == "forest_tree_platform")
    turn = math.radians(deck["yaw"])
    along = lambda x, z: (round(deck["x"] + x * math.cos(turn) + z * math.sin(turn), 2),
                          round(deck["z"] - x * math.sin(turn) + z * math.cos(turn), 2))
    bx, bz = along(5.78, 0.7)
    objects.append({"k": "forest_rope_bridge", "x": bx, "y": deck["y"], "z": bz, "yaw": deck["yaw"], "zone": "west"})
    ex, ez = along(10.28, 0.7)
    mast = {"k": "forest_resin_trunk", "x": ex, "y": round(height(h, ex, ez), 2), "z": ez, "yaw": 0, "zone": "west"}
    trodden += [[bx, bz, 4.0], [ex, ez, 3.0]]

    # Il guscio inciso della resina avvolge il piede di un cedro vivo: l'albero sta nello stesso punto.
    kinds["forest_resin_trunk"] = {
        "tree": {"model": ["tree_cedar_column_a", "tree_cedar_column_b"], "atlas": "cedar", "lod_ends": [60, 170],
                 "visible_to": 1100},
        "shape": "", "size": [1.9, 34, 1.9], "collide": "trunk", "visible_to": 1100, "shadow": True,
    }
    objects += [dict(o, k="forest_resin_trunk") for o in objects if o["k"] in ("forest_resin_cedar", "forest_tree_platform")]
    objects.append(mast)

    at = {o["k"]: o for o in objects}
    pool, kiln = at["forest_spring_pool"], at["forest_charcoal_kiln"]
    out = {
        "kinds": kinds,
        "objects": objects,
        "paths": {key: {"kind": "trail", "pts": [list(p) for p in pts]} for key, pts in PATHS.items()},
        "earth": EARTH,
        "sawdust": SAWDUST,
        "trodden": trodden,
        "springs": [[pool["x"], round(pool["y"] + 0.28, 2), pool["z"], 2.25]],
        "smokes": [[kiln["x"], kiln["z"], 2.5, 1.1], [at["forest_charcoal_kiln_b"]["x"], at["forest_charcoal_kiln_b"]["z"], 1.9, 0.7]],
        "lamps": [
            [kiln["x"] + 0.8, kiln["z"] + 2.0, 0.8, "#FF8A3A", 2.2, 7.0],
            [at["forest_collier_hut"]["x"], at["forest_collier_hut"]["z"] + 1.0, 2.3, "#FFB45A", 1.8, 7.0],
            [at["forest_herb_house"]["x"] + 0.8, at["forest_herb_house"]["z"] + 1.4, 2.3, "#FFB45A", 1.8, 7.0],
            # luci calde locali delle tavole: botteghe, piattaforma, lanterne; cielo e luce generale restano
            *[[at[f"forest_{n}"]["x"], at[f"forest_{n}"]["z"] + 1.2, 2.0, "#FFAE55", 1.6, 6.5]
              for n in ("whet_shop", "resin_shop", "herb_shop")],
            [at["forest_tree_platform"]["x"], at["forest_tree_platform"]["z"] + 2.4, 5.6, "#FFB45A", 2.0, 9.0],
            [kiln["x"] - 4.0, kiln["z"] + 6.0, 2.6, "#FF9A45", 1.4, 11.0],
            *[[o["x"], o["z"], 1.6, "#FFB45A", 1.6, 6.0 if o["k"] == "forest_lantern_post" else 4.5]
              for o in objects if o["k"] in ("forest_lantern_post", "forest_herb_lamp")],
        ],
        "pois": [{"id": "C12a", "name": "Herbalist's Spring", "zone": "West Cedars", "phase": "L", "kind": "rest",
                  "x": pool["x"] + 4.0, "y": pool["y"], "z": pool["z"] + 3.0, "r": 6, "quests": [], "dialogue": [],
                  "lore": [], "note": "Sorgente dell'erbolaria: riposo e erbe (tavola estensione 4)"}],
    }
    os.makedirs(os.path.join(DATA, "outposts"), exist_ok=True)
    with open(os.path.join(DATA, "outposts/ovest.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    for row in report:
        print(row)


if __name__ == "__main__":
    main()
