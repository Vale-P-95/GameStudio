#!/usr/bin/env python3
"""Cedar Deep: villaggio sulle funi, apicoltori e cacciatori (tavole dell'estensione, approvate il 24/12/2026).

Scrive src/levels/cedar_deep/data/outposts/funi.json, che il mondo unisce al layout (CedarOutposts): non tocca
ne' cedar_deep_layout.json ne' il catalogo. Uso:  python3 gen_hamlets.py  (dopo gen_layout, se cambia il terreno).
"""
import json
import math
import os

import gen_layout as layout

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/levels/cedar_deep/data/outposts/funi.json")

# ------------------------------------------------------------------ villaggio sulle funi
ROPE_A, ROPE_C = (19.4, 261.0), (-35.4, 241.0)       # cedri alle due estremita', terreno alla stessa quota
ROPE_B = ((ROPE_A[0] + ROPE_C[0]) / 2, (ROPE_A[1] + ROPE_C[1]) / 2)
RING_REACH, BRIDGE, DECK_RISE, HOUSE_OUT = 5.6, 18.0, 6.0, 5.7
APIARY, HUNTERS = (-115.0, 388.0), (68.0, 440.0)


def yaw_along(a, b):
    """Rotazione che porta l'asse X del modulo da `a` verso `b`."""
    return round(math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])), 1)


def facing(p, at):
    """Rotazione di un modulo il cui fronte (+Z in Godot) guarda da `p` verso `at`."""
    return round(math.degrees(math.atan2(at[0] - p[0], at[1] - p[1])), 1)


def toward(a, b, metres):
    n = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) / n * metres, a[1] + (b[1] - a[1]) / n * metres)


def build(height):
    ground = lambda p: layout.sample_height(height, *p)
    out = dict(source="design/levels/cedar-deep/gen_hamlets.py", kinds={}, objects=[], paths={}, trodden=[], lamps=[], smokes=[], earth=[], sawdust=[])

    def put(kind, p, yaw=0.0, y=None, s=1.0, sy=None):
        item = dict(k=kind, x=round(p[0], 2), z=round(p[1], 2), yaw=yaw, zone="hamlets")
        if y is not None:
            item["y"] = round(y, 2)
        if s != 1.0:
            item["s"] = s
        if sy is not None:
            item["sy"] = sy
        out["objects"].append(item)

    def lamp(p, up=2.0, colour="#FFB45A", energy=2.2, reach=8.0):
        out["lamps"].append([round(p[0], 2), round(p[1], 2), round(up, 2), colour, energy, reach])

    def post(p, yaw=0.0):
        put("forest_lantern_post", p, yaw)
        lamp(p, 1.9, energy=2.0, reach=7.5)

    def fire(p):
        put("forest_fire_ring", p, 30.0)
        lamp(p, 0.8, "#FF9A40", 2.8, 10.0)
        out["smokes"].append([round(p[0], 2), round(p[1], 2), 1.2, 0.45])
        out["earth"].append([round(p[0], 2), round(p[1], 2), 2.6, 2.0])

    def at(centre, dx, dz):
        return (centre[0] + dx, centre[1] + dz)

    # --- funi: tre cedri in fila, un solo piano a 6 m, due chiocciole, due ponti e un terzo spezzato
    # il piede di ogni chiocciola (120 gradi nel modulo, raggio 4,1) deve toccare terra: decide il piu' basso dei due
    def foot(end, other):
        a = math.radians(120.0 - (yaw_along(end, other) + 180.0))
        return ground((end[0] + math.cos(a) * 4.1, end[1] + math.sin(a) * 4.1))

    deck = min(foot(ROPE_A, ROPE_C), foot(ROPE_C, ROPE_A)) - 0.05 + DECK_RISE
    for cedar in (ROPE_A, ROPE_B, ROPE_C):
        put("giant_cedar", cedar)
        out["trodden"].append([cedar[0], cedar[1], 9])
    put("forest_trunk_ring", ROPE_B, yaw_along(ROPE_A, ROPE_C), deck)
    for end, other in ((ROPE_A, ROPE_C), (ROPE_C, ROPE_A)):
        turn = yaw_along(end, other) + 180
        put("forest_trunk_ring_hatch", end, turn, deck)
        put("forest_spiral_stair", end, turn, deck - DECK_RISE)
    for a, b in ((ROPE_A, ROPE_B), (ROPE_B, ROPE_C)):
        put("forest_rope_bridge_18", toward(a, b, RING_REACH + BRIDGE / 2), yaw_along(a, b), deck)
    gap = toward(ROPE_C, ROPE_A, -RING_REACH)
    put("forest_rope_bridge_broken", gap, yaw_along(ROPE_A, ROPE_C), deck)
    for cedar, dx, dz in ((ROPE_A, -1.5, -4.6), (ROPE_B, 1.5, -4.6), (ROPE_B, -1.5, 4.6), (ROPE_C, 1.5, 4.6)):
        p = at(cedar, dx, dz)
        lamp(p, deck - ground(p) + 1.7, energy=2.0, reach=7.0)
    # sul piano: il montacarichi sul bordo, le scorte contro il tronco (resta 1,1 m per passare), i sonagli sotto il bordo
    def rim(cedar, degrees, radius):
        a = math.radians(degrees)
        return (cedar[0] + math.cos(a) * radius, cedar[1] + math.sin(a) * radius)

    for cedar, angle in ((ROPE_B, 75.0), (ROPE_A, 100.0)):
        p = rim(cedar, angle, 5.65)
        put("forest_rope_hoist", p, facing(cedar, p), deck)
    for cedar, angle in ((ROPE_B, -100.0), (ROPE_B, 125.0), (ROPE_C, 70.0)):
        p = rim(cedar, angle, 3.9)
        put("forest_loft_stores", p, facing(cedar, p), deck)
    for cedar, angle in ((ROPE_A, 60.0), (ROPE_B, -60.0), (ROPE_B, 110.0), (ROPE_C, -100.0)):
        put("forest_loft_charms", rim(cedar, angle, 5.65), angle, deck - 0.1)
    put("forest_loft_washline", at(ROPE_B, -7.0, 10.5), 20.0)
    # secondo livello, solo da guardare (tavola: passerelle a piu' altezze): due anelli stretti, un ponte e le scale di corda
    high, small = deck + 5.5, 0.8
    for cedar in (ROPE_B, ROPE_C):
        put("forest_trunk_ring", cedar, yaw_along(ROPE_A, ROPE_C), high, small)
        ladder = rim(cedar, 80.0, RING_REACH * small - 0.1)
        # la scala e' alta 12 m: schiacciata in altezza va dal tavolato all'anello di sopra
        put("forest_rope_ladder", ladder, facing(cedar, ladder), deck, sy=round((high - deck) / 12.06, 3))
        p = rim(cedar, 55.0, RING_REACH * small)
        put("forest_loft_charms", p, 55.0, high - 0.1)
        lamp(p, high - ground(p) + 1.4, energy=1.6, reach=6.0)
    behind = toward(ROPE_C, ROPE_B, -HOUSE_OUT * small)          # la casa sta in alto: sotto si sale e si passa liberi
    put("forest_ring_house", behind, facing(ROPE_C, behind), high, small)
    put("forest_rope_bridge_18", toward(ROPE_B, ROPE_C, math.dist(ROPE_B, ROPE_C) / 2), yaw_along(ROPE_B, ROPE_C), high,
        (math.dist(ROPE_B, ROPE_C) - 2 * RING_REACH * small) / BRIDGE)
    fire(at(ROPE_B, 3.0, 11.0))
    for kind, dx, dz, yaw in (("forest_plank_bench", 0.4, 12.6, 165), ("forest_plank_bench", 6.0, 10.0, 70), ("forest_rope_coils", -4.0, 9.0, 20),
                              ("forest_log_stack", -9.0, 7.0, 40), ("forest_herb_rack", 9.5, 7.5, -30), ("barrel", -2.6, 6.6, 0), ("cask", -1.6, 6.9, 40)):
        put(kind, at(ROPE_B, dx, dz), float(yaw))
    post(at(ROPE_A, -2.0, 7.0))
    post(at(ROPE_C, 3.0, 7.5), 40.0)

    # --- apicoltori: la capanna a nord, le arnie a mezzaluna verso il sole, il banco del miele accanto al fuoco
    c = APIARY
    fire(at(c, 0.0, 1.0))
    put("forest_root_hut", at(c, -2.0, -8.5), facing(at(c, -2.0, -8.5), c))
    for i, (kind, dx, dz) in enumerate((("forest_log_hive_single", -6.8, -0.6), ("forest_log_hives", -5.8, 3.4), ("forest_log_hive_single", -3.0, 6.2),
                                         ("forest_log_hives", 0.8, 7.0), ("forest_log_hive_single", 4.6, 6.0))):
        put(kind, at(c, dx, dz), facing(at(c, dx, dz), c))
    for kind, dx, dz, up in (("forest_honey_bench", 6.2, -0.8, 0), ("forest_wax_rack", 7.4, 3.8, 0)):
        put(kind, at(c, dx, dz), facing(at(c, dx, dz), c))
    for kind, dx, dz, yaw in (("forest_honey_pot", 5.0, -2.6, 15), ("forest_honey_pot", 7.4, 1.4, 130), ("forest_plank_bench", -3.2, 2.6, 75),
                              ("forest_herb_rack", 6.0, -5.6, -40), ("barrel", 2.6, -5.4, 0), ("basket_logs", -6.0, -5.0, 30)):
        put(kind, at(c, dx, dz), float(yaw))
    post(at(c, 3.6, -3.6))
    post(at(c, -4.6, 5.0), 60.0)

    # --- cacciatori: il capanno, l'essiccatoio sul suo braciere, le pelli sui telai, la vedetta verso il cantiere
    c = HUNTERS
    fire(at(c, -1.0, 0.0))
    put("forest_a_frame_hut", at(c, 2.0, -8.0), facing(at(c, 2.0, -8.0), c))
    for kind, dx, dz in (("forest_drying_rack", 6.0, 0.6), ("forest_game_table", 2.0, 7.0), ("forest_hide_frame", -5.0, 6.6),
                         ("forest_hide_frame_b", -1.6, 9.6), ("forest_hide_frame", 7.6, 6.2)):
        put(kind, at(c, dx, dz), facing(at(c, dx, dz), c))
    watch = at(c, -9.0, -3.5)
    put("forest_hunter_lookout", watch, facing(watch, c), ground(toward(watch, c, 6.0)) - 0.05)
    lamp(watch, 5.6, energy=1.8, reach=7.0)
    for kind, dx, dz, yaw in (("forest_plank_bench", -3.4, -2.6, 130), ("forest_log_stack", 8.4, -5.0, 70), ("forest_stump_axe", 4.8, -3.4, 200),
                              ("barrel", -2.0, -6.4, 0), ("crate_empty", -0.8, -6.8, 25), ("packs", 3.8, -5.4, 10)):
        put(kind, at(c, dx, dz), float(yaw))
    post(at(c, 3.8, 3.2))
    post(at(c, -6.0, 1.2), 25.0)

    for centre in (APIARY, HUNTERS):
        out["trodden"].append([centre[0], centre[1], 13])
        out["trodden"] += [[centre[0] + dx, centre[1] + dz, 7] for dx, dz in ((-8, -4), (8, 4), (-4, 8), (2, -9))]
        out["earth"].append([centre[0], centre[1], 3.5, 5.0])
    out["trodden"] += [[ROPE_B[0] + 4, ROPE_B[1] + 22, 11], [ROPE_B[0] + 3, ROPE_B[1] + 10, 8], [ROPE_A[0], ROPE_A[1], 11], [ROPE_C[0], ROPE_C[1], 11]]

    # --- sentierini stretti verso strade e sentieri che ci sono gia' (i collegamenti fra i nuclei sono del thread gemello)
    paths = dict(funi_path=[(34.0, 268.0), (28.0, 272.0), at(ROPE_A, 1.0, 8.0), at(ROPE_B, 6.0, 12.0)],
                 apiary_path=[(-120.0, 436.0), (-124.0, 420.0), (-112.0, 405.0), at(APIARY, 2.0, 5.0)],
                 hunters_path=[(-14.0, 430.0), (6.0, 437.0), (23.5, 431.5), (34.0, 436.0), (46.0, 446.0), at(HUNTERS, -4.0, 2.0)])
    for name, pts in paths.items():
        wound = layout.winding(pts, len(name) * 7, 1.6, 6.0)
        out["paths"][name] = dict(kind="trail", length_m=int(round(layout.poly_len(wound))), pts=[list(p) for p in wound])

    sizes = dict(forest_log_hives=[1.7, 1.6, 1.4], forest_log_hive_single=[1.6, 1.4, 1.4], forest_honey_bench=[2.0, 1.5, 1.2],
                 forest_wax_rack=[1.9, 1.6, 1.1], forest_drying_rack=[3.9, 2.3, 2.0], forest_hide_frame=[2.9, 2.1, 1.7],
                 forest_hide_frame_b=[2.3, 1.5, 1.8], forest_hunter_lookout=[3.9, 7.8, 7.6], forest_game_table=[3.0, 1.9, 1.8],
                 forest_rope_bridge_broken=[6.0, 4.0, 2.2],
                 forest_rope_hoist=[1.0, 7.4, 2.0], forest_loft_stores=[1.4, 0.8, 0.8], forest_loft_washline=[2.6, 1.8, 0.6],
                 forest_loft_charms=[0.5, 1.1, 0.5],
                 forest_rope_ladder=[1.0, 12.1, 0.5])
    for kind, size in sizes.items():
        big = max(size) > 3.5
        out["kinds"][kind] = dict(kit=kind, shape="", size=size, collide="none" if kind in ("forest_loft_charms", "forest_rope_ladder") else "kit", visible_to=450 if big else 200, shadow=True, far_shadow=big)
        if not big:
            out["kinds"][kind]["steps"] = [18, 45]
    return out


def main():
    height = layout.build_height()[3]
    data = build(height)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("ok: %d oggetti, %d sentieri, %d lanterne" % (len(data["objects"]), len(data["paths"]), len(data["lamps"])))


if __name__ == "__main__":
    main()
