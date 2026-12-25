"""Terrazze e osservatorio dei Narrows come nelle tavole narrows-estensione-3 e 4.

Terrazze A e B: fila continua di case e botteghe addossata al lato a monte, passeggiata libera sul lato del mare.
Osservatorio C: gradinata con la mezza cupola attorno al planetario, orto in fila con pergola e serra, bordura sul parapetto, pini del ciglio.
Pezzi nuovi: tools/blender/village_kit/late_terr.py. Le quote sono quelle di gen_terraces.py.
"""
import gen_terraces as t

A, B, C = t.A, t.B, t.C
DAIS = (147.4, 2.4)

REMOVE = [
    # A: muri isolati e merci dove ora stanno le case
    ("coast_terrace_bougainvillea", 94.9, -17.0), ("coast_terrace_ivy_curtain", 95.0, 1.6), ("coast_terrace_rosemary", 94.9, -19.0), ("coast_terrace_thrift", 94.9, -14.9),
    ("coast_terrace_thrift", 94.9, 7.6), ("coast_shell_stall", 94.2, 4.2), ("marsh_net_rack", 92.0, 4.0), ("coast_terrace_washline", 92.6, 8.3), ("coast_terrace_ropewinch", 92.3, -1.6),
    ("coast_drying_rack", 93.4, -17.6), ("coast_catch", 93.0, -29.8), ("sack_pile", 93.6, -17.0), ("sack_pile", 92.4, -14.0), ("crate_empty", 93.8, -12.8), ("barrel", 92.8, -20.6),
    ("coast_terrace_glasswort", 94.6, -32.6), ("coast_terrace_rosemary", 89.8, -33.0),
    # B
    ("coast_terrace_bougainvillea", 119.8, -8.0), ("coast_terrace_ivy_curtain", 112.4, -29.0), ("coast_fish_stall", 118.0, -24.6), ("coast_awning", 116.8, -9.6), ("coast_drying_rack", 112.0, -9.8),
    ("barrel", 118.4, -13.6), ("barrel", 115.6, -8.0), ("crate_empty", 117.8, -11.6), ("bench", 115.2, -10.8), ("coast_jar_cluster", 118.6, -11.4), ("coast_terrace_herbs", 112.4, -6.2),
    ("coast_terrace_rosemary", 112.0, -4.4), ("coast_terrace_lemon", 119.8, -5.4), ("barrel", 117.0, -28.0), ("coast_terrace_rosemary", 119.8, -20.0), ("coast_terrace_thrift", 119.9, 1.8),
    ("coast_terrace_thrift", 119.6, -28.6), ("marsh_lamp_post", 118.4, -24.0), ("coast_salt_mats", 119.0, 10.6), ("basket", 118.0, 12.4),
    # C: aiuole sparse, muri isolati, e cio' che ora e' sotto la gradinata
    *[("coast_terrace_herbs", x, z) for x, z in ((138.0, -18.6), (141.4, -18.6), (144.8, -18.6), (148.2, -18.6), (144.8, -16.2), (148.2, -16.2), (145.0, 1.0), (148.4, 1.0))],
    ("coast_terrace_bougainvillea", 150.8, -3.4), ("coast_terrace_ivy_curtain", 147.4, 6.6), ("coast_terrace_glasswort", 150.6, 3.0), ("coast_terrace_thrift", 140.6, 6.4),
    ("coast_terrace_rosemary", 143.6, 6.4), ("mountain_cliff_pine", 150.0, 12.0),
]
MOVE = [
    (("basket", 88.4, -12.6), dict(x=88.4, z=-11.9)),
    (("coast_terrace_sail_loft", 91.6, -25.0), dict(x=94.0, z=-23.4)), (("coast_house_pink", 91.4, -9.0), dict(x=93.8, z=-4.6)),
    (("barrel_water", 89.6, 6.8), dict(x=89.3, z=3.1)), (("coast_terrace_lemon", 94.8, -1.2), dict(x=89.8, z=-19.9)), (("coast_jar_cluster", 89.0, -2.6), dict(x=88.6, z=-8.6, yaw=-90.0)),
    (("coast_shell_house", 115.4, 6.6), dict(x=116.2, z=3.4, yaw=-90.0)), (("marsh_laundry", 114.0, 13.4), dict(x=110.6, z=14.4)),
    (("coast_terrace_orrery", 139.6, 1.8), dict(x=DAIS[0] - 0.2, z=DAIS[1], y=C + 0.33)), (("coast_signal_post", 137.0, 5.6), dict(x=137.0, z=2.6)),
    (("crate_empty", 149.6, -1.4), dict(x=144.4, z=16.6)),
    (("coast_awning", 86.2, -29.6), dict(x=88.9, z=-27.4, yaw=-90.0)),                                    # il tendone stava sul sentiero
]
PAVED = [[136, -3, 144, 7]]                                  # lastre attorno alla gradinata del planetario, come nella tavola
CLEAR = [(144, -27, 9), (137, -26, 9), (144, 14, 10), (137, 16, 9), (157, -12, 9), (158, 3, 9), (156, 15, 8), (131, -14, 7), (131, 6, 7),
         (124, -9, 5), (124, -26, 5), (123, 6, 5), (100, -14, 5), (100, 5, 5)]

HOMES = [  # pezzo, x, z, yaw, quota, scala
    ("coast_shop_sails", 93.8, -30.7, -90, A, 1.0), ("coast_row_gallery", 94.8, -13.8, -90, A, 1.0), ("coast_row_workshop", 94.8, 4.6, -90, A, 1.0),
    ("coast_loft_house", 118.2, -26.2, -90, B, 1.05), ("coast_row_workshop", 117.6, -9.3, -90, B, 1.0), ("coast_house_pink_long", 117.0, 10.5, -90, B, 0.95),
    ("coast_tide_dais", *DAIS, -90, C, 1.0),
]
PROPS = [
    # terrazza delle vele: verde in vaso e una bordura sotto il parapetto
    ("coast_brim_flowers", 83.05, -13.0, 90, A), ("coast_brim_flowers", 83.05, -3.6, 90, A), ("coast_brim_flowers", 83.05, 3.6, 90, A),
    ("coast_shell_stall", 88.2, 1.0, -90, A), ("coast_drying_rack", 88.0, -14.2, -90, A), ("coast_catch", 88.4, 6.4, -90, A),
    # terrazza del fumo
    ("coast_brim_flowers", 105.35, -20.0, 90, B), ("coast_brim_flowers", 105.35, -15.0, 90, B), ("coast_brim_flowers", 105.35, 3.0, 90, B),
    ("coast_terrace_lemon", 112.9, 6.9, -90, B),
    # osservatorio: orto a file con la pergola in fondo e la serra di fianco, vialetto lastricato fin sotto la gradinata
    *[("coast_garden_beds", x, z, yaw, C) for z, yaw in ((6.8, 0), (10.2, 180), (13.6, 0)) for x in (138.9, 142.7)],
    ("coast_garden_pergola", 140.8, 17.2, 180, C), ("coast_garden_greenhouse", 147.0, 12.2, -90, C),
    *[("coast_brim_flowers", 136.55, z, 90, C) for z in (-20.4, -17.2, 5.6, 8.6, 11.6, 14.6)],
    ("coast_terrace_rosemary", 144.6, 9.2, 30, C), ("coast_terrace_lemon", 150.4, 9.0, -90, C), ("coast_terrace_thrift", 151.0, -4.0, 60, C), ("bench", 137.9, -7.2, 80, C), ("basket", 140.9, 8.6, 20, C),
    ("barrel_water", 145.0, 14.6, 0, C),
]
PAVING = [(139.9, -1.0, 62), (141.6, 1.4, 28), (140.8, 4.0, 100), (140.8, 7.0, 82), (140.8, 10.0, 96), (140.8, 13.0, 86), (144.2, 12.2, 4)]
#        pini del ciglio: x, z, yaw (la chioma pende verso yaw 180 = mare), scala
PINES = [(138.6, -24.6, 172, 1.0), (138.0, 21.0, 196, 1.08), (151.4, -19.6, 215, 0.95), (151.0, 17.4, 150, 1.0)]


def objects(ground):
    out = [dict(k=k, x=x, z=z, yaw=float(yaw), zone="terrace_home", y=round(y, 2), **({"s": s} if s != 1.0 else {})) for k, x, z, yaw, y, s in HOMES]
    out += [dict(k=k, x=x, z=z, yaw=float(yaw), zone="terrace", y=round(y, 2)) for k, x, z, yaw, y in PROPS]
    out += [dict(k="coast_paving", x=x, z=z, yaw=float(yaw), zone="terrace", y=round(C + 0.01, 2), s=0.8) for x, z, yaw in PAVING if not (135.5 < x < 144.5 and -3.5 < z < 7.5)]     # qui il pavimento e' gia' dipinto
    out += [dict(k="coast_terrace_parapet", x=135.9, z=z, yaw=90.0, zone="terrace_edge", y=round(C, 2)) for z in (8.6, 11.6, 14.6)]
    out += [dict(k="coast_brim_pine", x=x, z=z, yaw=float(yaw), zone="tree", y=round(ground(x, z) - 0.08, 2), s=s) for x, z, yaw, s in PINES]
    return out
