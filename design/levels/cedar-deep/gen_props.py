"""Cedar Deep: gli oggetti delle tavole 100-113 (approvate il 23/12) posati a gruppi nei luoghi e lungo i sentieri.

Ogni gruppo ha un punto di partenza; il posto di ciascun pezzo si cerca attorno: lontano da sentieri, torrente,
altri oggetti e abitanti, su terreno abbastanza piano, con il fronte rivolto al centro del gruppo.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "../../../src/levels/cedar_deep/data")
KINDS = {}
for _file in ("cedar_deep/data/cedar_deep_objects.json", "hollow_plains/data/hollow_plains_objects.json"):
    with open(os.path.join(HERE, "../../../src/levels", _file), encoding="utf-8") as f:
        _data = json.load(f)
        KINDS.update(_data.get("kinds", _data))

# (centro x, z, distanza minima dal centro, pezzi)
GROUPS = [
    # il mercato dei boscaioli accanto al rifugio: cucina, mestieri e stoffe
    ((-150, 440), 17, ["cauldron_kitchen", "market_stall", "mushroom_rack", "berry_trays", "flour_sacks", "stump_table+served_food",
                      "carved_chest", "open_barrel", "bark_basket", "plank_bench", "tool_wall", "blanket_rack", "shawl_rail",
                      "drum_frame", "bell_post", "shingle_lantern"]),
    # il rifugio
    ((-150, 440), 8, ["rocking_chair", "plank_bench", "stump_table", "honey_pot", "shingle_lantern", "cloth_sacks", "frame_pack"]),
    # l'ingresso della terra
    ((-100, 470), 6, ["bell_frame", "boundary_post_a", "boundary_post_c", "boundary_rock"]),
    # il campo dei vecchi boscaioli
    ((-60, 120), 6, ["ruin_saw_pit", "cauldron_hearth", "crosscut_saw", "tool_stump", "tool_rest", "rope_coils",
                     "cloth_sacks", "frame_pack", "blanket_stool", "clacker_post", "shingle_lantern"]),
    # ceppo di pane e sale: il santuario nel ceppo e le offerte
    ((-190, 250), 3.5, ["stump_shrine", "incense_bowl", "memory_cairn", "token_string", "ribboned_stump", "carved_face_stump"]),
    # gli undici cumuli
    ((-58, -100), 2.5, ["memory_cairn"] * 6 + ["boundary_rock", "ribboned_stump"]),
    # rovine e rocce nei luoghi appartati
    ((-385, -125), 9, ["ruin_shrine_plinth", "incense_bowl"]),
    ((-345, 40), 6, ["trail_root_edge"]),
    ((-70, -88), 3, ["ruin_wall_roots"]),
    ((-52, -160), 11, ["ruin_tree_platform"]),
    ((-290, 210), 12, ["carved_face_stump"]),
    ((30, -205), 8, ["stump_table", "plank_bench", "boundary_post_b", "shingle_lantern"]),
    # secondo lotto (tavole 101-103): ceppi, tronchi, arbusti e funghi nei luoghi appartati
    ((-330, 60), 6, ["hollow_cedar", "sword_fern_giant", "fiddlehead_clump", "glow_caps"]),
    ((-240, -30), 6, ["split_cedar", "berry_bush", "moss_mound"]),
    ((-290, 190), 14, ["sawn_stump", "bracket_chunk", "sword_fern_giant"]),
    ((-380, -110), 14, ["nurse_log", "glow_caps", "fiddlehead_clump", "flora_outcrop"]),
    ((-40, -190), 8, ["log_stair", "berry_bush", "moss_mound"]),
    ((300, 120), 8, ["hollow_cedar", "sword_fern_giant", "bracket_chunk", "glow_caps"]),
    ((-200, 40), 8, ["sawn_stump", "nurse_log", "fiddlehead_clump", "berry_bush"]),
    ((60, -260), 8, ["split_cedar", "flora_outcrop", "glow_caps"]),
    ((8, -240), 7, ["clacker_post", "boundary_post_d", "trail_rope_posts"]),
    # le grandi rocce della tavola 100, nei luoghi appartati e lontano dalle viste misurate
    ((-385, -125), 14, ["rock_root_cliff"]),
    ((-345, 40), 12, ["rock_stairs", "rock_shards"]),
    ((-52, -160), 16, ["slab_arch", "rock_flat_slab"]),
    ((-290, 210), 18, ["rock_rooted_boulder", "rock_shards"]),
    ((300, 120), 16, ["rock_rooted_boulder", "rock_flat_slab"]),
    # oggetti di storia: registro dei tagli e panca degli stivali ai boscaioli, spina di resina e santuario delle pigne lungo i sentieri
    ((-60, 120), 9, ["tally_board"]),
    ((-78, 112), 4, ["boot_bench"]),
    ((-150, 440), 21, ["resin_tap"]),
    ((-58, -100), 6, ["cone_shrine"]),
]
# macchine della terra: (chiave, tipo, centro x, z, raggio dell'ingombro, punto verso cui sta la scaletta)
MACHINES = [("cedar_horn", "forest_listening_horn", (35.0, 15.0), 4.9)]
# pezzi piccoli a bordo sentiero, in giro
VERGE = ["trail_kerb_dressed", "trail_litter_heap", "trail_kerb_rough", "trail_litter_scatter", "boundary_post_a",
         "trail_root_edge", "trail_rope_posts", "trail_needle_carpet", "trail_kerb_rough", "boundary_post_b",
         "trail_litter_heap", "boundary_rock", "trail_kerb_dressed", "trail_litter_scatter", "boundary_post_d"]
VERGE_PATHS = ["road_gate_refuge", "road_refuge_yard", "yard_to_loop", "loop_to_glen", "glen_to_camp", "camp_to_watch", "pact_return"]
VERGE_EVERY = 31.0
# Nessuna luce propria: tre lampade in più costavano circa un millisecondo in QHD; le fiamme restano emissive.
LIGHTS = {}
# Il cantiere del legname è già al limite dei 16,7 ms senza oggetti: nessun pezzo entro questo raggio (x, z, m).
FULL = ((-28.0, 390.0, 70.0), (44.0, 215.0, 55.0))  # cantiere e segheria
FLAT = ("trail_needle_carpet", "trail_litter_scatter", "trail_sawdust", "trail_mud_ruts", "token_string", "berry_trays")


def _radius(kind):
    if not kind.startswith("forest_") and kind not in KINDS:
        kind = "forest_" + kind
    size = KINDS.get(kind, {}).get("size", [1.5, 1, 1.5])
    return 0.5 * max(size[0], size[2])


def _height(h, x, z):
    half = h.shape[0] // 2
    return float(h[int(round(z)) + half, int(round(x)) + half])


def _segment(p, a, b):
    ax, az = a
    dx, dz = b[0] - ax, b[1] - az
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz or 1.0)))
    return math.hypot(p[0] - ax - dx * t, p[1] - az - dz * t)


def place(h, taken_objects, paths, river, people):
    lines = [(v["pts"], 1.9 if v["kind"] in ("road", "return") else 1.3) for v in paths.values()]
    taken = [(o["x"], o["z"], min(_radius(o["k"]), 12.0)) for o in taken_objects if "x" in o]
    taken += [(x, z, 0.8) for x, z in people]
    out, trodden, lamps = [], [], []

    def free(x, z, r, gap, tolerance):
        if any(math.hypot(x - fx, z - fz) < far for fx, fz, far in FULL):
            return False
        for pts, half in lines:
            if any(_segment((x, z), a, b) < r * gap + half for a, b in zip(pts, pts[1:])):
                return False
        if any(_segment((x, z), a, b) < r + 3.2 for a, b in zip(river, river[1:])):
            return False
        if any(math.hypot(x - ox, z - oz) < r + orad + 0.25 for ox, oz, orad in taken):
            return False
        around = [_height(h, x + r * math.cos(a), z + r * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]]
        around.append(_height(h, x, z))
        return max(around) - min(around) <= tolerance

    def put(kind, x, z, yaw, lift=None):
        r = _radius(kind)
        ground = [_height(h, x + 0.7 * r * math.cos(a), z + 0.7 * r * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)]
        mid = _height(h, x, z)
        y = mid if kind in FLAT or kind.startswith("trail_") else min(ground + [mid])
        out.append(dict(k=_name(kind), x=round(x, 2), z=round(z, 2), y=round(y if lift is None else lift, 2), yaw=round(yaw, 1), zone="props"))
        if lift is None:
            taken.append((x, z, r))
            trodden.append([round(x, 1), round(z, 1), round(r + (2.5 if kind.startswith(("rock_", "slab_")) else 0.8), 1)])
        if kind in LIGHTS:
            up, colour, energy, reach = LIGHTS[kind]
            lamps.append([round(x, 2), round(z, 2), up, colour, energy, reach])
        return y

    for index, ((cx, cz), inner, pieces) in enumerate(GROUPS):
        rng = random.Random(4100 + index)
        for piece in pieces:
            kind, _, on_top = piece.partition("+")
            r = _radius(_name(kind))
            tolerance = 0.12 if kind in FLAT else min(1.4, 0.25 + 0.16 * r)
            if kind in ("hollow_cedar", "split_cedar", "sawn_stump") or kind.startswith(("rock_", "slab_")):  # le radici coprono il pendio
                tolerance = 2.8
            turn = rng.uniform(0, math.tau)
            for step in range(900):
                dist = inner + step * 0.045
                angle = turn + step * 2.39996
                x, z = cx + dist * math.cos(angle), cz + dist * math.sin(angle)
                if free(x, z, r, 1.0, tolerance):
                    yaw = math.degrees(math.atan2(cx - x, cz - z)) + rng.uniform(-18, 18)
                    y = put(kind, x, z, yaw)
                    if on_top:
                        put(on_top, x, z, yaw, y + KINDS[_name(kind)]["size"][1])
                    break
            else:
                print("senza posto:", kind, (cx, cz))

    for rock in [o for o in out if o["k"] == _name("rock_rooted_boulder")]:  # le radici sul masso sono di un cedro tagliato
        back = math.radians(rock["yaw"])
        for step in range(40):                                              # dietro il masso, dove il terreno e' libero
            side = (step + 1) // 2 * (0.06 if step % 2 else -0.06)
            x, z = rock["x"] - 4.5 * math.sin(back + side), rock["z"] - 4.5 * math.cos(back + side)
            clear = all(math.hypot(x - ox, z - oz) > 3.0 + orad for ox, oz, orad in taken if (ox, oz) != (rock["x"], rock["z"]) and math.hypot(ox - rock["x"], oz - rock["z"]) > 0.1)
            if clear and not any(_segment((x, z), a, b) < 3.3 + half for pts, half in lines for a, b in zip(pts, pts[1:])):
                put("sawn_stump", x, z, rock["yaw"] + 40.0)
                break
        else:
            print("ceppo del masso senza posto:", rock["x"], rock["z"])

    machines = []
    for key, kind, (cx, cz), r in MACHINES:
        for step in range(900):
            dist, angle = 5.0 + step * 0.045, step * 2.39996
            x, z = cx + dist * math.cos(angle), cz + dist * math.sin(angle)
            if free(x, z, r, 1.0, 1.6):
                y = min(_height(h, x + 2.0 * math.cos(a), z + 2.0 * math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
                yaw = math.degrees(math.atan2(cx - x, cz - z))
                machines.append(dict(key=key, kind=kind, x=round(x, 2), z=round(z, 2), y=round(min(y, _height(h, x, z)), 2), yaw=round(yaw, 1)))
                taken.append((x, z, r))
                trodden.append([round(x, 1), round(z, 1), round(r + 1.2, 1)])
                break
        else:
            print("senza posto:", key)

    count, side = 0, 1
    rng = random.Random(77)
    for name in VERGE_PATHS:
        walked = VERGE_EVERY * 0.6
        pts = paths[name]["pts"]
        for a, b in zip(pts, pts[1:]):
            length = math.dist(a, b)
            while walked < length:
                t = walked / length
                ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                kind = VERGE[count % len(VERGE)]
                r = _radius(_name(kind))
                half = 1.9 if paths[name]["kind"] in ("road", "return") else 1.3
                for flip in (side, -side):
                    x = a[0] + (b[0] - a[0]) * t - uz * flip * (half + r + 0.35)
                    z = a[1] + (b[1] - a[1]) * t + ux * flip * (half + r + 0.35)
                    if free(x, z, r, 0.95, 0.12 if kind in FLAT else 0.9):
                        along = math.degrees(math.atan2(ux, uz)) + 90.0
                        put(kind, x, z, along + rng.uniform(-10, 10) + (180 if flip > 0 else 0))
                        break
                count += 1
                side = -side
                walked += VERGE_EVERY + rng.uniform(-7, 7)
            walked -= length
    return out, trodden, lamps, machines


def _name(kind):
    return "forest_" + kind


def people():
    with open(os.path.join(DATA, "cedar_deep_people.json"), encoding="utf-8") as f:
        data = json.load(f)
    spots = [(p["at"][0], p["at"][1]) for p in data["props"]]
    for person in data["people"]:
        turns = [person] if "steps" in person else person["day"]
        for step in (step for turn in turns for step in turn["steps"]):
            if "at" in step:
                spots.append((step["at"][0], step["at"][1]))
    return spots
