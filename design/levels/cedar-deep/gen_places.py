#!/usr/bin/env python3
"""Cedar Deep: portineria del ponte di cedro (tavola 117), casa del lume (tavola 116) e conca della sorgente (tavola 115).

Scrive src/levels/cedar_deep/data/outposts/luoghi.json, che il mondo unisce al layout (CedarOutposts). Terreno, acqua e
roccia della conca stanno in gen_hollow.py.  Uso:  python3 gen_places.py  (dopo gen_layout, se cambia il terreno).

A cosa servono: la portineria conta chi sale alla cresta e tiene su gli stendardi quando la cresta e' chiusa; la casa del
lume accende la notte per chi si perde nel bosco del leshy; alla conca il campo beve, si ripara e lascia un'offerta.
"""
import json
import math
import os

import gen_gorge
import gen_hollow
import gen_layout as layout
from gen_hamlets import ROPE_A, facing, toward, yaw_along

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/levels/cedar_deep/data/outposts/luoghi.json")

GATE, GATE_Y, GATE_LOOK = gen_gorge.GATEHOUSE, 67.05, (17.0, 42.56)        # verso la testa del ponte
BANNERS = ((26.05, 30.3), (20.35, 25.9))                                           # i due pali, ai lati del sentiero della guardia
DECK_Y, RING_REACH, BRIDGE, TOWER_REACH = 25.77, 5.6, 18.0, 7.6                    # piano del villaggio sulle funi
STUMP_RISE = 7.7
TOWER_WAY = (0.9391, 0.3437)                                                      # l'apertura dell'anello A verso est
SHELTER, WALL = (-48.6, 167.6), (-46.6, 173.6)


def local(at, yaw, x, y):
    """Punto del modulo (assi Blender, fronte -Y) portato nel livello."""
    a = math.radians(yaw)
    z = -y
    return (at[0] + x * math.cos(a) + z * math.sin(a), at[1] - x * math.sin(a) + z * math.cos(a))


def build(height):
    ground = lambda p: float(layout.sample_height(height, *p))
    out = dict(source="design/levels/cedar-deep/gen_places.py", kinds={}, objects=[], paths={}, trodden=[], lamps=[], smokes=[], pois=[], springs=[], earth=[])

    def put(kind, p, yaw=0.0, y=None, s=1.0, zone="places"):
        item = dict(k=kind, x=round(p[0], 2), z=round(p[1], 2), yaw=round(yaw, 1), zone=zone)
        if y is not None:
            item["y"] = round(y, 2)
        if s != 1.0:
            item["s"] = s
        out["objects"].append(item)

    def lamp(p, y, energy=2.0, reach=7.0, colour="#FFB45A"):
        """Luce a quota assoluta `y`: il livello la vuole sopra il terreno."""
        out["lamps"].append([round(p[0], 2), round(p[1], 2), round(y - ground(p), 2), colour, energy, reach])

    def poi(key, name, zone, kind, p, r, note, lore=()):
        out["pois"].append(dict(id=key, name=name, zone=zone, phase="L", kind=kind, x=round(p[0], 1), z=round(p[1], 1), r=r,
                                y=round(ground(p), 2), quests=[], dialogue=[], lore=list(lore), note=note))

    # --- portineria: contro il cedro della spalla, fronte alla testa del ponte
    yaw = facing(GATE, GATE_LOOK)
    put("forest_gatehouse", GATE, yaw, GATE_Y)
    lamp(local(GATE, yaw, 0.0, 0.3), GATE_Y + 3.0, 2.4, 7.0)
    lamp(local(GATE, yaw, 2.4, -3.2), GATE_Y + 2.8, 1.8, 7.0)
    middle = ((BANNERS[0][0] + BANNERS[1][0]) / 2, (BANNERS[0][1] + BANNERS[1][1]) / 2)
    put("forest_gate_banners", middle, yaw_along(BANNERS[1], BANNERS[0]), min(ground(p) for p in BANNERS))
    door = local(GATE, yaw, 0.0, -6.2)
    out["earth"].append([round(door[0], 2), round(door[1], 2), 2.2, 2.4])
    out["trodden"] += [[*GATE, 7.5], [round(door[0], 2), round(door[1], 2), 4]]
    poi("C13a", "Bridge Watch", "Cedar Run Gorge", "lore", door, 6, "Portineria del ponte di cedro: registro di chi sale, stendardi su a cresta chiusa",
        ["Tally of the ridge"])

    # --- casa del lume: un ceppo di gigante, la torre sopra, un ponte di funi dal villaggio
    at = lambda metres: (ROPE_A[0] + TOWER_WAY[0] * metres, ROPE_A[1] + TOWER_WAY[1] * metres)
    tower = at(RING_REACH + BRIDGE + TOWER_REACH)
    yaw = facing(tower, ROPE_A)
    put("forest_rope_bridge_18", at(RING_REACH + BRIDGE / 2), yaw_along(ROPE_A, tower), DECK_Y)
    put("forest_beacon_stump", tower, yaw + 40.0, DECK_Y - STUMP_RISE)
    put("forest_beacon_tower", tower, yaw, DECK_Y)
    for x, y, up, energy, reach in ((0.0, -2.3, 2.9, 2.2, 7.0), (0.0, 2.6, 2.9, 1.8, 6.0), (0.0, 0.0, 14.6, 5.0, 26.0), (2.2, -5.6, 2.4, 1.6, 7.0)):
        lamp(local(tower, yaw, x, y), DECK_Y + up, energy, reach)
    out["trodden"].append([round(tower[0], 2), round(tower[1], 2), 9])
    poi("C13b", "House of the Lantern", "Rope Hamlet", "vista", tower, 9, "Casa del lume: ogni boscaiolo fuori ha una lanterna accesa", ["One flame for each axe"])

    # --- conca della sorgente
    cave = gen_hollow.GROTTO["at"]
    put("forest_root_grotto", cave, 0.0, gen_hollow.GROTTO["y"])
    put("giant_cedar", (cave[0], cave[1] - 12.3), 0.0)
    inside = lambda x, y: (cave[0] + x, cave[1] - y)
    floor = gen_hollow.GROTTO["y"] + gen_hollow.STEP_UP
    put("forest_shingle_lantern", inside(1.5, 7.3), 200.0, floor)  # il ceppo delle offerte sta solo dal leshy
    for x, y, turn, s in ((-1.7, 5.6, 80, 0.8), (3.0, 5.2, 250, 0.7), (-1.3, 7.4, 140, 0.6)):
        put("forest_glow_caps", inside(x, y), turn, floor, s)
    lamp(inside(0.6, 5.2), floor + 1.1, 1.5, 6.5, "#7FD8C8")
    lamp(inside(1.5, 7.0), floor + 1.0, 1.2, 4.0)
    pool = gen_hollow.POOL["c"]
    turn = facing(SHELTER, pool)
    put("forest_spring_shelter", SHELTER, turn, max(ground(local(SHELTER, turn, x, y)) for x in (-1.8, 1.8) for y in (-1.6, 1.6)) - 0.12)
    lamp(local(SHELTER, turn, 0.0, -0.6), ground(SHELTER) + 2.4, 2.0, 7.0)
    turn = facing(pool, WALL)
    bend = [ground(local(WALL, turn, x, y)) for x in (-3.3, -1.6, 0.0, 1.6, 3.3) for y in (-0.6, 0.6)]
    put("forest_spring_wall", WALL, turn, min(bend) - 0.05)                       # regge la terra: il piede sta nel punto piu' basso
    beside = (-55.0, 173.5)                                                       # girato e arretrato: nessuna radice sotto la tettoia
    put("giant_cedar", beside, 200.0, ground(beside) - 0.6)
    # il guado sullo scolo, il tronco caduto nella pozza, le pietre sotto le radici dove l'acqua sparisce
    put("forest_rock_flat_slab", (-39.4, 175.2), 20.0, ground((-37.6, 175.2)) - 0.57, 0.7)
    put("forest_nurse_log", (-37.4, 161.6), 150.0, gen_hollow.POOL["water"] - 0.42, 0.62)
    put("forest_rock_rooted_boulder", (-32.0, 199.2), 200.0, s=0.9)
    put("forest_ledge_roots", (-32.4, 197.4), 0.0, s=0.7)
    for p, turn, s in (((-35.0, 157.6), 40, 0.8), ((-46.2, 159.2), 200, 0.9), ((-34.6, 162.6), 100, 0.7), ((-23.0, 163.4), 300, 1.0)):
        put("forest_sword_fern_giant", p, turn, s=s)
    for i, (x, z) in enumerate(((-31.6, 171.6), (-28.4, 170.4), (-24.6, 169.6), (-25.0, 173.0), (-33.4, 177.4), (-36.6, 178.6), (-41.8, 178.4), (-43.0, 163.0),
                                (-35.6, 168.6), (-32.2, 161.6), (-50.6, 163.4), (-24.4, 160.0), (-41.4, 173.0), (-30.2, 178.2))):
        put(("forest_sword_fern_giant", "forest_wild_ginger")[i % 3 // 2], (x, z), i * 77.0 % 360, s=0.62 + 0.09 * (i % 4))
    for p, turn in (((-36.0, 164.8), 30), ((-43.6, 164.8), 210), ((-40.6, 168.4), 120), ((-37.0, 171.0), 10)):
        put("forest_skunk_cabbage", p, turn)
    put("forest_bark_basket", local(SHELTER, facing(SHELTER, pool), 2.6, -2.2), 30.0)
    out["springs"] += gen_hollow.water(height)[2]
    # lastre per non affondare nella terra bagnata: dal guado alla pozza e alla grotta
    for x, z, turn, s in ((-35.6, 173.6, 10, 0.44), (-34.4, 171.2, 75, 0.36), (-33.0, 168.8, 130, 0.42), (-31.4, 166.6, 40, 0.34), (-30.0, 164.4, 95, 0.4),
                          (-29.0, 162.2, 15, 0.36), (-43.4, 171.6, 60, 0.4), (-44.4, 169.2, 120, 0.34)):
        put("forest_rock_flat_slab", (x, z), turn, ground((x, z)) - 0.9 * s + 0.10, s)
    out["trodden"] += [[-39.5, 167.0, 10.5], [cave[0], cave[1] - 5.0, 4.5], [cave[0], cave[1] + 3.0, 4.5], [*SHELTER, 4.5], [*WALL, 4], [beside[0], beside[1], 5], [cave[0], cave[1] - 12.3, 5]]
    out["earth"] += [[cave[0], cave[1] + 1.5, 1.8, 2.0], [cave[0] + 0.6, cave[1] - 6.0, 3.2, 1.2]]
    poi("C13c", "Weeping Hollow", "Old Cutters' Camp", "rest", (-46.0, 169.2), 6, "Conca della sorgente: tettoia, pozza, grotta di radici con l'offerta",
        ["What the camp owes the water"])

    paths = dict(conca_path=[(45.0, 170.0), (28.0, 172.0), (8.0, 176.0), (-12.0, 177.0), (-28.0, 174.5), (-36.5, 175.2), (-42.5, 175.4), (-47.0, 192.0), (-54.9, 202.0)],
                 conca_grotta=[(-28.0, 174.5), (-29.0, 168.0), (-28.6, 161.4), (-28.0, 153.4)])
    for i, (name, pts) in enumerate(paths.items()):
        wound = layout.winding(pts, 31 + i, 1.0, 6.0)
        out["paths"][name] = dict(kind="trail", length_m=int(round(layout.poly_len(wound))), pts=[list(p) for p in wound])
    # il resto del bosco resta dov'era: si toglie solo cio' che cade sui luoghi nuovi (ScatterHistory)
    out["scatter_base"] = dict(trodden_later=list(out["trodden"]), objects_later=[[o["x"], o["z"]] for o in out["objects"]],
                               pois_later=[p["id"] for p in out["pois"]], paths_later=list(paths),
                               remade=[[-54.0, 144.0, -20.0, 200.0], [26.0, 31.0, 48.0, 50.0]])
    return out


def main():
    height = layout.build_height()[3]
    data = build(height)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print("ok: %d oggetti, %d sentieri, %d luci" % (len(data["objects"]), len(data["paths"]), len(data["lamps"])))


if __name__ == "__main__":
    main()
