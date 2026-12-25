"""La valle coltivata del pianoro (tavole eight-vales-estensione-2, 3, 6 e dettagli-3, 5): sei luoghi composti lungo la strada e il rio.

1 Casa da te' sulla strada, col suo campo di te' dentro il muretto.
2 Giardino della luna: quattro lati di muro, porta a luna sulla strada, portone verso il belvedere V06, stagno col padiglione.
3 Tintoria sulla riva: tettoia, tini, stenditoi, muretto dal giardino fino ai massi del torrente.
4 Frutteto di ciliegi, cinto da muretti e da uno steccato di bambu'.
5 Forno del vasaio sotto il terrazzo della bottega, con l'argilla e l'acqua della fonte; parapetto sul ciglio delle nuvole.
6 Granaio tondo e aia, all'arrivo dalla gola, fra l'arco di roccia e il bambu'.
Ogni muro parte e finisce contro qualcosa (un altro muro, un pilastro, una roccia). La strada e' lastricata dal borgo alle risaie.
"""
import math

ZONE = "valle"
# alberi e piante sparse che stavano dove ora ci sono muri, campi e case
REMOVE = [
    ("mountain_maple_a", 14.69, 23.29), ("mountain_maple_a", 15.63, 30.38), ("mountain_maple_a", 21.87, 15.44), ("mountain_maple_a", 17.69, 47.83),
    ("mountain_maple_a", 5.14, 46.69), ("mountain_maple_b", 11.32, 51.87), ("mountain_maple_b", 22.0, 44.0),
    ("mountain_bamboo_a", 21.77, 29.9), ("mountain_bamboo_a", 18.05, 38.58), ("mountain_bamboo_a", 14.77, 45.32),
    ("mountain_undergrowth_b", 18.03, 28.75), ("mountain_undergrowth_a", 17.8, 24.83), ("mountain_undergrowth_b", 20.6, 20.64), ("mountain_undergrowth_b", 13.03, 12.95),
    ("mountain_undergrowth_a", 27.46, 12.18), ("mountain_undergrowth_b", 28.99, 16.1), ("mountain_undergrowth_b", 23.48, 52.05), ("mountain_undergrowth_a", 21.82, 49.75),
    ("mountain_gorge_rock_b", 15.78, 40.84), ("mountain_gorge_rock_b", 24.0, 24.0), ("mountain_gorge_rock_b", 21.62, 43.56), ("mountain_irises", 22.39, 39.36),
    ("mountain_wild_bank", 16.64, 19.89), ("mountain_wild_bank", 20.89, 33.03),
    ("mountain_undergrowth_b", 28.0, 57.47), ("mountain_undergrowth_b", 27.13, 52.7), ("mountain_irises", 34.73, 57.2), ("mountain_irises", 10.51, 43.37), ("mountain_irises", 8.24, 45.62), ("mountain_irises", 23.95, 17.08), ("mountain_irises", 16.55, 54.66),
]
# i cimeli sparsi trovano un posto: l'albero dei desideri e i cumuli coi nastri al belvedere, la fine del sentiero che esce dal giardino
MOVE = [
    (("mountain_wishing_tree", 21.73, 38.83), dict(x=28.4, z=33.2, yaw=200.0)),
    (("mountain_ribbon_cairns", 13.6, 31.75), dict(x=33.8, z=37.2, yaw=-60.0)),
    (("mountain_maple_a", 14.0, 58.0), dict(x=11.4, z=60.6)),
    (("mountain_moss_lantern", 12.2, 21.0), dict(x=12.35, z=15.0)),
]
CLEAR = [(17, 21, 4.6), (22.5, 20.5, 3.6), (19.5, 26.0, 3.0), (17, 32.5, 4.5), (22, 32.5, 4.5), (16, 37.5, 3.5), (22, 37.5, 3.5), (10, 45, 4), (7, 49.5, 4.5), (7, 43, 3.0), (28, 12.5, 5), (30, 16.5, 3.5),
         (15.5, 45.5, 2.6), (19, 45.5, 2.6), (22.4, 45.5, 2.6), (15.5, 50, 2.6), (19, 50, 2.6), (22.4, 50, 2.6), (15.5, 54.4, 2.6), (19, 54.4, 2.6), (22.4, 54.4, 2.6), (-23, 69.8, 5), (-17.8, 67.5, 3.4), (-18, 71, 2.6)]
LAMPS, SMOKES, FIRES = [], [], []
ROAD_EAST = [(8.6, 10.4), (10.0, 18.0), (10.5, 28.0), (6.5, 35.3)]
ROAD_WEST = [(-4.4, 39.2), (-6.5, 40.0), (-12.0, 46.0), (-14.0, 56.0), (-12.0, 66.0)]


def objects(ground):
    out = []

    def put(k, x, z, yaw=0.0, y=None, s=1.0):
        item = dict(k=k, x=round(x, 2), z=round(z, 2), yaw=round(yaw, 1), zone=ZONE)
        if y is not None:
            item["y"] = round(y, 2)
        if s != 1.0:
            item["s"] = round(s, 2)
        out.append(item)

    def under(x, z, yaw, half_w, half_d):
        """Quote del terreno sotto un'impronta girata: minima e massima."""
        a = math.radians(yaw)
        spots = [ground(x + u * half_w * math.cos(a) + v * half_d * math.sin(a), z - u * half_w * math.sin(a) + v * half_d * math.cos(a)) for u in (-1, -0.5, 0, 0.5, 1) for v in (-1, 0, 1)]
        return min(spots), max(spots)

    def house(k, x, z, yaw, half_w, half_d, keep=0.12):
        """Un edificio col basamento: il piano sta appena sopra il punto piu' alto del terreno, il basamento scende sotto il piu' basso."""
        low, high = under(x, z, yaw, half_w, half_d)
        if high - low > 1.0:
            raise SystemExit(f"extra_valle: {k} su {high - low:.2f} m di dislivello")
        y = high - keep
        put(k, x, z, yaw, y)
        return y

    def spot(x, z, yaw, side, front):
        a = math.radians(yaw)
        return x + side * math.cos(a) + front * math.sin(a), z - side * math.sin(a) + front * math.cos(a)

    def lamp(x, z, y, energy=1.3, reach=6.0, colour="#FFB060"):
        LAMPS.append([round(x, 2), round(z, 2), round(y - ground(x, z), 2), colour, energy, reach])

    def wall(kinds, a, b, sunk=0.0, turn=0):
        """Muro continuo da a a b, a gradoni che seguono il terreno; `kinds` = un pezzo per modulo (None = varco)."""
        n = len(kinds)
        size = math.hypot(b[0] - a[0], b[1] - a[1])
        yaw = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        if not 2.6 < size / n < 3.04:
            raise SystemExit(f"extra_valle: moduli da {size / n:.2f} m fra {a} e {b}")
        for i, k in enumerate(kinds):
            if k is None:
                continue
            t = (i + 0.5) / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            low, high = under(x, z, yaw, 1.45, 0.2)
            put(k, x, z, yaw + turn, (low + high) / 2 - sunk)

    def field(a, b, gaps=(), start=0):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.9))
        wall([None if i in gaps else ("mountain_field_wall", "mountain_field_wall_b")[(i + start) % 2] for i in range(n)], a, b, 0.04)

    def pillar(x, z, up=0.0):
        put("mountain_garden_pillar", x, z, 0, max(ground(x + u, z + v) for u in (-0.5, 0.5) for v in (-0.5, 0.5)) - 0.05 + up)

    def flags(points, first=0):
        """Strada lastricata: un tratto ogni 1,75 m, girato lungo la via."""
        walked, i = 0.9, first
        for a, b in zip(points, points[1:]):
            size = math.hypot(b[0] - a[0], b[1] - a[1])
            while walked < size:
                t = walked / size
                yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                dx, dz = (b[0] - a[0]) / size * 0.8, (b[1] - a[1]) / size * 0.8
                rise = (ground(x + dx, z + dz) - ground(x - dx, z - dz)) / 1.6
                level = (ground(x + dx, z + dz) + ground(x - dx, z - dz) + ground(x, z)) / 3 + 0.03
                if abs(rise) > 0.05:                                    # il pezzo in salita sale verso il suo retro (-Z a yaw 0)
                    put("mountain_road_flags_up_" + "ab"[i % 2], x, z, yaw + (180 if rise > 0 else 0), level)
                else:
                    put("mountain_road_flags_" + "ab"[i % 2], x, z, yaw + (180 if i % 3 == 1 else 0), level)
                walked, i = walked + 1.72, i + 1
            walked -= size

    flags(ROAD_EAST)
    flags(ROAD_WEST, 1)
    # testate del ponticello: balaustra di pietra dal parapetto del ponte alla strada
    for x, z, dx, dz in ((5.75, 32.75, 0.48, -0.877), (7.2, 30.1, 0.48, -0.877), (-6.1, 37.9, -0.93, 0.37)):
        low, high = under(x, z, math.degrees(math.atan2(-dz, dx)), 1.45, 0.2)
        put("mountain_wall_balustrade", x, z, math.degrees(math.atan2(-dz, dx)), low + 0.02)

    # ------------------------------------------------ 1. casa da te' sulla strada
    x, z, yaw = 17.0, 20.6, -90
    y = house("mountain_lane_teahouse", x, z, yaw, 3.2, 2.4)
    for side in (-2.87, 0.35, 2.87):
        lamp(*spot(x, z, yaw, side, 2.5), y + 2.55, 1.2, 6.0, "#FF9A4C")
    lamp(*spot(x, z, yaw, -1.9, 1.6), y + 0.8, 1.3, 4.5, "#FF8038")
    SMOKES.append([*[round(v, 2) for v in spot(x, z, yaw, -1.95, 1.0)], round(y + 1.3 - ground(*spot(x, z, yaw, -1.95, 1.0)), 2), 0.22])
    field((13.3, 14.6), (25.0, 14.6))
    field((25.0, 14.6), (25.0, 28.4), start=1)
    for i, zz in enumerate((17.3, 20.4, 23.5, 26.4)):
        put("mountain_tea_bed", 22.2, zz, 180 * (i % 2))
    put("mountain_tea_basket", 19.9, 25.0, 40)
    put("table_set", 14.6, 25.6, 20)
    put("mountain_tea_roaster", 17.6, 26.3, 0)
    put("mountain_chrysanthemums", 13.9, 15.9, -60)
    put("mountain_cloud_shrub", 19.0, 16.3, 0)
    put("bench", 12.75, 24.3, -90)

    # ------------------------------------------------ 2. giardino della luna
    G, X0, X1, Z0, Z1 = "mountain_garden_wall", 13.0, 25.0, 28.5, 40.5
    wall([G, "mountain_wall_moongate", G, G], (X0, Z0), (X0, Z1))
    wall([G, G, G, G], (X1, Z0), (X0, Z0))
    wall([G, "mountain_gate_open", G, G], (X1, Z1), (X1, Z0))
    wall([G, G, G, G], (X0, Z1), (X1, Z1))
    for px, pz in ((X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)):
        pillar(px, pz)
    x, z = 19.9, 32.7
    low, high = under(x, z, 0, 3.9, 2.9)
    y = (low + high) / 2 + 0.06
    put("mountain_pond_pavilion", x, z, 0, y)
    lamp(x + 1.75, z + 0.7, y + 2.6, 1.6, 7.0)
    flags([(9.6, 33.0), (12.4, 33.0)])
    flags([(13.8, 33.2), (15.2, 36.6), (18.6, 37.6), (21.8, 37.3), (24.3, 36.0)], 1)
    flags([(26.0, 36.0), (28.4, 38.6), (29.4, 40.8)])
    lamp(X1 + 0.5, 36.0, ground(X1, 36.0) + 2.7, 1.2, 6.0, "#FF9A4C")
    put("mountain_cherry_a", 15.4, 38.9, 40)
    put("mountain_cherry_b", 23.0, 39.0, 200, s=0.92)
    put("mountain_cherry_b", 14.7, 30.0, 110, s=0.85)
    put("bench", 18.8, 39.5, 180)
    put("mountain_chrysanthemums", 20.4, 39.5, 180)
    put("eight_vales_stone_lantern", 16.4, 35.6)
    put("mountain_mound_shrub", 24.2, 29.4, 20)
    put("mountain_rock_blooms", 24.0, 34.1, -80)

    # ------------------------------------------------ 3. tintoria sulla riva
    x, z, yaw = 10.0, 46.0, -90
    y = house("mountain_dyer_shed", x, z, yaw, 2.5, 1.9)
    lamp(*spot(x, z, yaw, 2.05, 2.0), y + 2.2, 1.2, 6.0, "#FF9A4C")
    put("mountain_dye_vats", 5.6, 45.0, 90)
    put("mountain_dye_rack", 7.3, 50.6, 4)
    put("mountain_dye_rack", 9.0, 53.2, -4)
    put("mountain_indigo_vat", 11.9, 42.6, -120)
    put("mountain_mulberry", 11.6, 50.2, 60)
    put("woodpile", 11.9, 41.6, 0)
    flags([(6.7, 38.3), (7.4, 42.0), (7.4, 47.8)])
    field((13.0, 40.8), (13.0, 57.4), start=1)
    field((13.0, 55.6), (4.6, 55.6))
    put("mountain_gorge_rock_b", 3.6, 55.3, 30, ground(3.6, 55.3) - 0.25, 1.1)

    # ------------------------------------------------ 4. frutteto
    for i, x in enumerate((15.5, 19.0, 22.4)):
        for j, z in enumerate((45.4, 49.8, 54.2)):
            put("mountain_cherry_" + "ab"[(i + j) % 2], x + 0.35 * math.sin(3 * i + 5 * j), z + 0.35 * math.cos(4 * i + 2 * j), (i * 137 + j * 71) % 360, None, 0.92 + 0.07 * ((i * 2 + j) % 4))
    wall(["mountain_wall_bamboo", "mountain_wall_bamboo", None, "mountain_wall_bamboo"], (13.3, 42.6), (24.8, 42.6), 0.05)
    field((24.8, 42.6), (24.8, 57.2))
    field((24.8, 57.2), (13.0, 57.2), gaps=(2,), start=1)
    put("basket", 17.4, 46.8, 30)
    put("crate_apples", 20.7, 52.0, 15)
    put("handcart", 18.0, 43.9, 80)

    # filari di te' oltre il muretto, sul prato che guarda le nuvole
    for i, zz in enumerate((53.4, 56.4, 59.0)):
        for j, xx in enumerate((30.2, 34.7)):
            put("mountain_tea_bed", xx, zz, 180 * ((i + j) % 2))
    put("mountain_tea_basket", 27.4, 55.6, 80)

    # ------------------------------------------------ 5. forno del vasaio
    x, z, yaw = 28.6, 11.6, 0
    y = house("mountain_potter_kiln", x, z, yaw, 3.3, 1.9)
    SMOKES.append([x - 1.35, z - 0.15, round(y + 2.9 - ground(x - 1.35, z - 0.15), 2), 0.6])
    lamp(x - 1.35, z + 1.9, y + 0.8, 2.6, 7.5, "#FF7A34")
    lamp(x + 1.0, z + 1.6, y + 2.1, 1.1, 5.5)
    put("mountain_potter_wheel", 31.2, 15.4, 160)
    put("mountain_glazed_jars", 26.0, 15.3, 20)
    put("big_jar", 24.2, 12.6, 0)
    put("big_jar", 24.0, 13.7, 0)
    put("woodpile", 24.2, 10.6, 90)
    field((35.2, 12.4), (35.2, 27.0))
    field((35.2, 27.0), (36.3, 29.7))
    put("mountain_gorge_rock_b", 35.3, 11.7, 70, ground(35.3, 11.7) - 0.2, 1.05)

    # ------------------------------------------------ 6. granaio tondo e aia
    x, z, yaw = -22.8, 70.0, 90
    house("mountain_round_granary", x, z, yaw, 2.4, 2.4, 0.18)
    field((-27.4, 65.2), (-27.4, 74.2))
    field((-27.4, 74.2), (-18.6, 74.2), start=1)
    put("mountain_gorge_rock_b", -18.0, 74.0, 20, ground(-18.0, 74.0) - 0.25, 1.1)
    put("mountain_rice_roller", -16.6, 66.0, 60)
    put("mountain_thresher", -16.0, 63.7, 180)
    put("mountain_rice_sacks", -20.4, 73.0, 170)
    put("mountain_golden_rice", -25.8, 66.4, 0)
    put("mountain_golden_rice", -25.6, 73.0, 120)
    return out
