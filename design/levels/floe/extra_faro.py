"""Floe, tema "faro": lo sperone col segnale di fuoco a est, l'arrivo alla sorgente, il campo dei cacciatori ricomposto per funzioni.

Il campo segue la tavola 10-floe-costa: neve pulita e piste battute, e ogni cosa sta con chi la usa.
  focolare   cerchio del fuoco, cucina a nord (stufa, grande braciere, dispensa), paiolo e secchi a ovest, tavola bassa a est, pesce ai due lati
  sala       armi contro la parete est, tamburo e braciere accanto alla porta, che resta libera
  pelli      telaio e stendino fra le tende a ovest
  legna      due cataste a fianco della casa di zolle
  slitte     attorno alla bottega; riva: banco del pesce, sega da ghiaccio, casse; reti a sud
  buca       la slitta-letto riparata dal muro di neve, rivolta al fuoco
"""
import math

# cose doppie, senza padrone o davanti a una porta
SPARE = [
    ("floe_aurora_drum", 11.07, 42.1), ("floe_backpack", 5.08, 35.56), ("floe_backpack", 19.02, 23.53), ("floe_bed", 24.08, 38.47), ("floe_berry_ice",
    -3.24, 34.56), ("floe_cauldron", -3.01, 38.09), ("floe_chests", -2.96, 46.29), ("floe_fish_frame", 1.44, 45.78), ("floe_fish_rack", -8.7, 39.32),
    ("floe_hide_rack", 4.55, 13.08), ("floe_hide_rack", 13.66, 40.44), ("floe_ice_auger", -9.76, 62.95), ("floe_low_table", 19.51, 31.25),
    ("floe_net_rail", 7.21, 41.22), ("floe_oil_lamp", 0.86, 38.59), ("floe_oil_lamp", 13.71, 29.17), ("floe_patch_screen", -6.67, 42.71),
    ("floe_rope_coils", 19.98, 62.78), ("floe_sacks", 3.11, 48.56), ("floe_sacks", 12.63, 70.82), ("floe_sled", -10.24, 17.88), ("floe_stool", 18.21,
    31.31), ("floe_stool", 20.56, 30.52), ("floe_supplies", -19.7, 22.36), ("floe_supplies", -9.38, 32.92), ("floe_supplies", -5.6, 16.6),
    ("floe_supplies", -4.4, 7.48), ("floe_supplies", -0.1, 42.68), ("floe_supplies", 5.24, 19.8), ("floe_supplies", 9.36, 39.48), ("floe_supplies", 13.49,
    31.8), ("floe_supplies", 13.66, 47.48), ("floe_supplies", 23.3, 29.72), ("floe_supplies", 28.97, 27.96), ("floe_windbreak_300", 16.93, 39.32),
    ("floe_windbreak_300", 19.68, 38.36), ("floe_windbreak_corner", 22.44, 36.28), ("floe_woven_rugs", -9.55, 35.86)]
# ceppi, alberi, ciuffi, lastre e scogli seminati in mezzo alle case
STRAY = [
    ("floe_berry_bush", -9.8, 47.8), ("floe_berry_bush", 12.4, 65.69), ("floe_berry_bush", 13.24, 17.35), ("floe_berry_bush", 14.07, 17.07),
    ("floe_blossom_cushion", 4.39, 59), ("floe_blossom_cushion", 5.14, 58.17), ("floe_blossom_cushion", 10.49, 13.67), ("floe_blossom_cushion", 22.46,
    5.55), ("floe_blossom_cushion", 23.57, 6.06), ("floe_cotton_grass", -2.34, 52.82), ("floe_cotton_grass", 3.99, 29.67), ("floe_cotton_grass", 16.37,
    14.75), ("floe_cotton_grass", 22.43, 76.36), ("floe_dead_tree", 1.11, 54.95), ("floe_driftwood", 36.38, 46.72), ("floe_driftwood", 44.49, 39.26),
    ("floe_frost_flowers", -10.46, 47.22), ("floe_frost_flowers", 2.98, 57.67), ("floe_frost_flowers", 3.56, 30.8), ("floe_frost_flowers", 11.16, 63.95),
    ("floe_frost_flowers", 11.85, 55.57), ("floe_frost_flowers", 21.75, 53.16), ("floe_ice_chunks", -29.56, 26.19), ("floe_ice_chunks", 7.84, 42.25),
    ("floe_ice_chunks", 12.97, 4.84), ("floe_ice_chunks", 16.98, 61.45), ("floe_ice_chunks", 20.94, 72.83), ("floe_ice_chunks", 22.22, 23.92),
    ("floe_ice_crystals_a", -27.18, 32.36), ("floe_ice_crystals_a", -17.76, 47.53), ("floe_ice_crystals_a", -13.6, 68.4), ("floe_ice_crystals_a", 30.8,
    12), ("floe_ice_crystals_b", -24.74, 21.88), ("floe_ice_crystals_b", -17.27, 5.38), ("floe_ice_crystals_b", -15.5, 40.86), ("floe_ice_crystals_b",
    -5.59, 40.17), ("floe_ice_crystals_b", -4.28, 53.52), ("floe_ice_crystals_b", -4.25, 51.31), ("floe_ice_crystals_b", -2.95, 70.89),
    ("floe_ice_crystals_b", -0.59, 50.74), ("floe_ice_crystals_b", 14.4, 0.6), ("floe_ice_crystals_b", 17.4, 4.6), ("floe_ice_crystals_b", 20.4, 66.4),
    ("floe_ice_crystals_b", 28.32, 11.57), ("floe_ice_plate_a", -22.63, 36.92), ("floe_ice_plate_a", -18.54, 38.17), ("floe_ice_plate_a", -14.91, 36.91),
    ("floe_ice_plate_a", -9.34, 59.86), ("floe_ice_plate_a", -7.01, 46.46), ("floe_ice_plate_a", -4.65, 66.54), ("floe_ice_plate_a", 9.08, 3.16),
    ("floe_ice_plate_a", 14.17, 57.87), ("floe_ice_plate_a", 19.55, 33.11), ("floe_ice_plate_a", 32.31, 39.35), ("floe_ice_plate_a", 33.43, 15.71),
    ("floe_ice_plate_b", -25.85, 36.14), ("floe_ice_plate_b", -25.25, 13.83), ("floe_ice_plate_b", -18.73, 30.45), ("floe_ice_plate_b", -7.1, 67.34),
    ("floe_ice_plate_b", -5.99, 65.68), ("floe_ice_plate_b", -3.4, 43.69), ("floe_ice_plate_b", 14.74, 54.24), ("floe_ice_plate_b", 32.52, 55.07),
    ("floe_krummholz_a", -30.17, 17.95), ("floe_krummholz_a", -7.61, 73.4), ("floe_krummholz_a", -2.9, 1.36), ("floe_krummholz_a", 9.62, 52.62),
    ("floe_krummholz_a", 32.74, 50.33), ("floe_krummholz_a", 36.54, 36.22), ("floe_krummholz_b", -23.73, 5.99), ("floe_krummholz_b", -20, 2.14),
    ("floe_krummholz_b", 19.19, 55.54), ("floe_krummholz_b", 21.39, 7.94), ("floe_lichen_gold", -31.22, 32.96), ("floe_lichen_gold", -29.44, 20.32),
    ("floe_lichen_gold", -18.17, 14.51), ("floe_lichen_gold", 5.55, 77.34), ("floe_lichen_gold", 17.89, 76.81), ("floe_lichen_gold", 20.41, 52.47),
    ("floe_lichen_red", -17.59, 15.87), ("floe_lichen_red", 6.59, 76.48), ("floe_lichen_red", 10.57, 14.58), ("floe_moss_mound", -31.78, 31.81),
    ("floe_moss_mound", -3.32, 37.8), ("floe_moss_mound", 1.67, 26.78), ("floe_moss_mound", 8.66, -0.06), ("floe_moss_mound", 9.83, -0.52),
    ("floe_moss_mound", 10.74, 16.03), ("floe_pebbles", 13.61, 74.43), ("floe_pebbles", 29.31, 17.91), ("floe_shrub_blue", -21.45, 19.56),
    ("floe_shrub_blue", -17.25, 31.58), ("floe_shrub_blue", -2.72, 5.06), ("floe_shrub_blue", 1.44, 50.92), ("floe_shrub_blue", 11.4, 13.15),
    ("floe_shrub_blue", 15.19, 15.03), ("floe_shrub_sage", -30.3, 19.83), ("floe_shrub_sage", -21.67, 4.59), ("floe_shrub_sage", -21.19, 21.13),
    ("floe_shrub_sage", -16.74, 14.55), ("floe_shrub_sage", -4.77, 5.47), ("floe_shrub_sage", 0.09, 52.27), ("floe_shrub_sage", 0.97, 51.88),
    ("floe_shrub_sage", 2.55, 52.48), ("floe_shrub_sage", 10.33, 2.81), ("floe_shrub_sage", 10.53, 65.22), ("floe_shrub_sage", 18.68, 11.1),
    ("floe_snow_drift", -29.71, 32.43), ("floe_snow_drift", -29.26, 21.64), ("floe_snow_drift", -28.59, 36.44), ("floe_snow_drift", -19.45, 28.28),
    ("floe_snow_drift", -9.98, 63.61), ("floe_snow_drift", -9.95, 50.5), ("floe_snow_drift", -9.33, 44.15), ("floe_snow_drift", -5.84, 70.78),
    ("floe_snow_drift", 10.51, 55.57), ("floe_snow_drift", 28.04, 51.23), ("floe_snow_drift", 28.09, 14.55), ("floe_snow_drift", 28.79, 59.35),
    ("floe_snow_drift", 31.02, 38.79), ("floe_snow_drift", 35.01, 40.5), ("floe_snow_rock_a", -31.18, 22.48), ("floe_snow_rock_a", -9.36, 61.6),
    ("floe_snow_rock_a", -6.22, 43.3), ("floe_snow_rock_a", -3.05, 46.99), ("floe_snow_rock_a", 0.74, 49.14), ("floe_snow_rock_a", 2.2, 4.39),
    ("floe_snow_rock_a", 11.61, 5.28), ("floe_snow_rock_a", 14.11, 61.99), ("floe_snow_rock_a", 16.58, 63.46), ("floe_snow_rock_a", 20.96, 41.31),
    ("floe_snow_rock_a", 23.62, 55.45), ("floe_snow_rock_b", -28.27, 22.41), ("floe_snow_rock_b", -25.41, 12.17), ("floe_snow_rock_b", 11.46, 27.71),
    ("floe_snow_rock_b", 11.85, 49.87), ("floe_snow_rock_b", 17.02, 65.68), ("floe_snow_rock_b", 23.66, 62.03), ("floe_snow_rock_b", 25.13, 54.11),
    ("floe_snow_rock_b", 30.81, 57.11), ("floe_snow_rock_b", 31.87, 37.49), ("floe_snow_rock_b", 35.32, 33.19), ("floe_snow_rock_b", 36.12, 22.29),
    ("floe_stump_a", -13.12, 46.2), ("floe_stump_a", 0.25, 68.32), ("floe_stump_a", 1.21, 29.82), ("floe_stump_a", 7.78, 79.39), ("floe_stump_a", 17.85,
    51.84), ("floe_stump_a", 20.28, 60.02), ("floe_tuft_gold", -32.11, 29.98), ("floe_tuft_gold", -30.84, 31.56), ("floe_tuft_gold", -22.15, 20.84),
    ("floe_tuft_gold", -17.55, 32.7), ("floe_tuft_gold", -16.61, 33.87), ("floe_tuft_gold", -11.3, 46.44), ("floe_tuft_gold", -8.58, 48.2),
    ("floe_tuft_gold", 0.06, 3.64), ("floe_tuft_gold", 6.91, 18.18), ("floe_tuft_gold", 6.93, 19.96), ("floe_tuft_gold", 7.57, 74.22), ("floe_tuft_gold",
    8.56, 77.01), ("floe_tuft_gold", 9.35, 0.39), ("floe_tuft_gold", 9.94, 57.59), ("floe_tuft_gold", 10.59, 66.67), ("floe_tuft_gold", 13.41, 12.93),
    ("floe_tuft_gold", 13.45, 74.68), ("floe_tuft_gold", 17.88, 13.76), ("floe_tuft_gold", 25.27, 6.9), ("floe_tuft_sage", -30.37, 33.44),
    ("floe_tuft_sage", -22.12, 22.45), ("floe_tuft_sage", -21.42, 6.32), ("floe_tuft_sage", -20.89, 4.35), ("floe_tuft_sage", -19.72, 6.03),
    ("floe_tuft_sage", -8.87, 47.36), ("floe_tuft_sage", -4.03, 39.8), ("floe_tuft_sage", -1.82, 2.8), ("floe_tuft_sage", -1.5, 49.49), ("floe_tuft_sage",
    -1.42, 48.59), ("floe_tuft_sage", -1.3, 4.57), ("floe_tuft_sage", -0.72, 39.46), ("floe_tuft_sage", 4.4, 56.87), ("floe_tuft_sage", 7.4, 76.33),
    ("floe_tuft_sage", 8.21, 56.55), ("floe_tuft_sage", 9.12, 57.49), ("floe_tuft_sage", 10.25, 58.72), ("floe_tuft_sage", 12.33, 12.32),
    ("floe_tuft_sage", 12.95, 73.98), ("floe_tuft_sage", 14.14, 73.88), ("floe_tuft_sage", 15.2, 16.78), ("floe_white_grass", -30.93, 32.16),
    ("floe_white_grass", -29.53, 22.32), ("floe_white_grass", -28.57, 37.31), ("floe_white_grass", -27.48, 22.95), ("floe_white_grass", -27.35, 19.98),
    ("floe_white_grass", -25.21, 31.95), ("floe_white_grass", -24.19, 16.56), ("floe_white_grass", -23.48, 18.18), ("floe_white_grass", -12.41, 15.21),
    ("floe_white_grass", -9.73, 49.73), ("floe_white_grass", -7.24, 50.94), ("floe_white_grass", -3.73, 48.04), ("floe_white_grass", -3.41, 34.27),
    ("floe_white_grass", -2.82, 4.95), ("floe_white_grass", 1.42, 15.58), ("floe_white_grass", 2.37, 59.4), ("floe_white_grass", 2.41, 6.73),
    ("floe_white_grass", 3.92, 10.08), ("floe_white_grass", 4.15, 78.87), ("floe_white_grass", 6.59, 17.04), ("floe_white_grass", 10.44, 1.12),
    ("floe_white_grass", 10.51, 8.09), ("floe_white_grass", 10.52, 43.6), ("floe_white_grass", 12.57, 44.16), ("floe_white_grass", 15.72, 15.67),
    ("floe_white_grass", 16.63, 75.06), ("floe_white_grass", 19.62, 22.96), ("floe_white_grass", 26.84, 9.82)]
# il vecchio basamento del faro e cio' che gli stava attorno; alla sorgente il segnavia piccolo, gli alberi davanti al riparo e l'angolo di neve diviso in due
FAR = [
    ("floe_beacon_rock", 146, 118), ("floe_beacon_tower", 147.71, 118.94), ("floe_beacon_pennants", 150.06, 120.25), ("floe_snow_drift", 144.96, 119.63),
    ("floe_snow_drift", 141.82, 111.26), ("floe_snow_drift", 147.22, 126.01), ("floe_snow_rock_b", 133.6, 114.6), ("floe_camp_beacon", 24, -84),
    ("floe_rock_tor", 22.96, -82.34), ("floe_rock_tor", 14.06, -94.97), ("floe_krummholz_b", 19.01, -93.39), ("floe_krummholz_b", 18.22, -97.92),
    ("floe_dead_tree", 25.88, -89.39), ("floe_stump_b", 28.05, -93.76), ("floe_snow_nook", 21.92, -89.42), ("floe_sled_berth", 14.91, -89.62)]
REMOVE = SPARE + STRAY + FAR

ROCK = (146.0, 118.0)                                                    # FloeCamps.BEACON: il posto della mappa non cambia
FOOT, TOP, TURN = 19.9, 29.9, 241.0                                      # quota del piede e del terrazzo, giro del fronte


def on_rock(right, back):
    """Punto del terrazzo: `right` verso destra e `back` verso il fondo, visti dal fronte dello sperone."""
    a = math.radians(TURN)
    return round(ROCK[0] + right * math.cos(a) - back * math.sin(a), 2), round(ROCK[1] - right * math.sin(a) - back * math.cos(a), 2)


def up(kind, right, back, yaw):
    x, z = on_rock(right, back)
    return ((kind, *OLD[kind]), dict(x=x, z=z, y=TOP, yaw=(TURN + yaw) % 360, s=1.0))


OLD = dict(floe_beacon_shelter=(147.02, 114.62), floe_beacon_fuel=(144.94, 121.78), floe_beacon_sight_stone=(142.13, 119.11))
TOWER = on_rock(0.0, 1.85)
MOVE = [
    (("floe_cook_tripod", 6.33, 45.03), dict(x=-1.0, z=41.5, yaw=150)),
    (("floe_buckets", -1.32, 35.07), dict(x=-3.9, z=40.6, yaw=60)),
    (("floe_supplies", -2.5, 40.76), dict(x=-5.35, z=41.8, yaw=100)),
    (("floe_log_pile", 11.26, 35.8), dict(x=6.3, z=14.2, yaw=100)),
    (("floe_spear_rack", 0.82, 26.4), dict(x=4.35, z=18.4, yaw=103)),
    (("floe_harpoon_stand", 4.2, 27.32), dict(x=6.85, z=20.05, yaw=103)),
    (("floe_supplies", 4.03, 25.8), dict(x=5.2, z=25.2, yaw=30)),
    (("floe_drying_stand", 14.17, 35.07), dict(x=-10.75, z=18.8, yaw=62)),
    (("floe_sled", -9.04, 27), dict(x=-12.2, z=37.4, yaw=-24)),
    (("floe_sled", 9.45, 47), dict(x=10.2, z=48.8, yaw=24)),
    (("floe_bell_tree", 11.82, 49.07), dict(x=8.3, z=53.2, yaw=226)),
    (("floe_low_table", 7.69, 37.47), dict(x=8.6, z=39.9, yaw=250)),
    (("floe_stool", 6.79, 38.42), dict(x=8.6, z=41.9, yaw=20)),
    (("floe_stool", 7.73, 38.73), dict(x=7.6, z=38.6, yaw=200)),
    up("floe_beacon_shelter", 3.7, 0.4, -90), up("floe_beacon_fuel", 1.5, -4.2, 178), up("floe_beacon_sight_stone", -2.6, -3.9, 0),
    (("floe_thin_crust", 35, -81), dict(x=25.0, z=-78.6, yaw=0)),            # stava su un pendio di 35 gradi: l'acqua sta in piano
]
MARK = (14.0, -78.6)                                                     # segnavia: dove la pista esce dal pendio, freccia verso vasca e riparo


def trail(points, r=2.3, step=1.7):
    """Pista battuta: cerchi in fila lungo una spezzata (il gioco li dipinge di neve calpestata)."""
    out = []
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(round(x0 + (x1 - x0) * i / n, 2), round(z0 + (z1 - z0) * i / n, 2), r) for i in range(n)]
    return out + [(*points[-1], r)]


CLEAR = [(138.0, 113.6, 7.0), (18.0, -84.0, 7.0), (13.9, 37.0, 7.0),
         *trail([(94, 90), (104, 87), (114, 88), (126, 91), (133, 99), (134.6, 106), (136, 111)]),      # dalla strada alta al faro, passando sotto il fuoco di vetta
         *trail([(12, -42.5), (9.5, -52), (10, -62), (12.4, -72), (15.4, -80), (18, -85.5)]),          # dalla cresta alla sorgente
         *trail([(2.0, 38.9), (1.7, 44.0), (-2.2, 47.6), (-6.0, 50.6)], 2.0),
         *trail([(4.0, 40), (4.2, 43.5), (5, 52), (8, 64)], 2.6), *trail([(-35, 28.6), (-27, 27.4), (-17, 27.8), (-10, 28.9)], 1.8), *trail([(-0.6, 34.6), (-9.6, 30.8)], 2.0), *trail([(4.6, 34.6), (10.6, 33.0), (15.4, 30.4)], 2.0),
         *trail([(4.4, 41), (9.6, 43.8), (14, 44.2)], 2.0), *trail([(14, 44.2), (20, 43.4), (23.8, 42.2)], 1.8), *trail([(15.4, 30.4), (20.4, 33.4), (24, 33.4)], 1.8)]
_flame = (TOWER[0], TOWER[1])
FIRES = [(*_flame, 16.6, 3.2)]
SMOKES = [(*_flame, 19.1, 2.6)]
LAMPS = [(*_flame, 18.1, "#FF8A3C", 12.0, 42.0, 240.0), (*_flame, 13.1, "#FF9A48", 3.0, 12.0, 120.0),
         (14.75, -78.7, 2.15, "#FFB45C", 1.6, 8.0), (17.2, 37.3, 1.1, "#FFB45C", 1.4, 6.5)]


def objects(ground):
    put = lambda k, x, z, yaw, **more: dict(k=k, x=x, z=z, yaw=yaw, zone="faro", **more)
    return [
        put("floe_faro_crag", *ROCK, TURN, y=FOOT),
        put("floe_faro_tower", *TOWER, TURN, y=TOP),
        put("floe_faro_waymark", *MARK, 28),
        put("floe_faro_sled_den", 19.1, 37.0, 180, s=0.95),
        put("floe_banner_post", 96.6, 86.6, 250),                          # bivio della strada alta: da qui si sale al faro
    ]
