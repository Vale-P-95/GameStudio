"""Narrows, riva: difetti visti da Valerio il 24/12 (scogli verdi, battigia dritta, lampioni) e vicolo vero a Ponente.

I pezzi nuovi stanno in tools/blender/village_kit/late_shore.py.
"""
SEA = 10.0

# scogli che escono dall'acqua: il sasso verde a facce piatte (mountain_gorge_rock) diventa uno scoglio scolpito, quota 0 = pelo dell'acqua.
# tipo vecchio, x, z, tipo nuovo, scala. Quelli del tutto sommersi restano com'erano.
REEF = [
    ('b', 20.07, -230.62, 'b', 0.89), ('a', -21.86, -111.14, 'c', 0.8), ('b', 52.33, 208.97, 'b', 1.11), ('a', -16.53, -132.3, 'a', 1.05), ('b', -15.7, -178.12, 'b', 0.79),
    ('a', -63.59, 208.62, 'c', 1.22), ('a', 56.88, 225.33, 'a', 1.15), ('b', -33.07, 72.76, 'c', 0.77), ('a', 14.99, -42.34, 'a', 1.14), ('a', -44.75, 126.06, 'a', 1.25),
    ('b', 19.54, -220.12, 'b', 0.85), ('a', -22.83, -77.31, 'b', 0.91), ('a', 15.08, -156.6, 'a', 1.07), ('a', 13.74, 76.93, 'a', 1.03), ('b', 17.38, 99.84, 'b', 0.62),
    ('b', -24.78, -242.47, 'b', 0.9), ('a', 13.8, 91.65, 'a', 1.25), ('a', 11.3, 16.71, 'c', 1.08), ('a', 15.17, -61.59, 'b', 0.74), ('a', -31.82, -50.1, 'a', 1.17),
    ('a', -20.42, -239.46, 'b', 0.93), ('a', -18.52, -124.48, 'b', 1.13), ('a', -47.49, 142.28, 'a', 1.22), ('b', -53.69, 148.21, 'b', 1.06), ('a', 17.47, -14.33, 'c', 0.87),
    ('b', 59.3, 214.65, 'b', 1.14), ('a', -33.41, -38.25, 'b', 0.6), ('a', 10.65, -176.88, 'b', 0.91), ('a', 19.67, -40.65, 'c', 1.02), ('a', 13.02, 37.55, 'c', 0.9),
    ('b', -20.91, -197.47, 'b', 0.61), ('a', -44.27, 116.29, 'a', 1.01), ('b', 14.45, 58.95, 'c', 1.26), ('a', -55.96, 176.89, 'a', 0.91), ('a', 18.55, -67.18, 'c', 0.78),
    ('b', 58.23, 230.48, 'b', 0.6), ('b', 32.53, 140.43, 'b', 1.06), ('a', 8.82, -128.61, 'b', 1.12), ('b', 56.94, 220.36, 'b', 0.64), ('b', 32.36, 145.81, 'b', 0.98),
    ('b', -17.03, -120.03, 'b', 0.6), ('b', 36.43, 159.2, 'b', 0.8), ('a', 15.16, -93.33, 'b', 1.02), ('a', 15.98, -207.29, 'a', 1.05), ('b', 20.72, -30.45, 'b', 1.07),
    ('a', 9.59, 72.74, 'a', 1.25), ('b', -44.65, 130.41, 'b', 0.6), ('b', 39.0, 167.75, 'b', 1.18), ('b', -36.83, 87.15, 'b', 0.96), ('a', 41.78, 188.06, 'a', 1.25),
    ('b', 18.54, -79.08, 'b', 1.04), ('b', 14.11, -146.98, 'c', 0.75), ('a', -41.52, 110.29, 'a', 1.02), ('a', 11.4, 4.91, 'b', 1.06), ('b', -23.75, -237.96, 'b', 0.6),
    ('a', -21.73, -235.04, 'b', 1.08), ('b', 26.53, -241.49, 'b', 0.95), ('a', -16.05, -163.97, 'a', 1.25), ('b', 12.36, -132.13, 'b', 0.68), ('a', 63.35, 232.79, 'a', 1.04),
    ('a', -28.06, 71.54, 'a', 1.12), ('b', -48.46, 138.16, 'b', 0.8),
]

MOVE = [(("mountain_gorge_rock_" + old, x, z), dict(k="coast_late_reef_" + new, y=SEA, s=s)) for old, x, z, new, s in REEF]
MOVE += [
    # il pino attraversava la porta della capanna; il baule stava sul passo della pescheria
    (("mountain_cliff_pine", 47.0, -33.4), dict(x=51.4, z=-27.8, y=15.84)),
    (("coast_sea_chest", 37.6, -19.4), dict(x=37.4, z=-25.4, y=12.60)),
    # Ponente: panni all'imbocco del vicolo, lastre al centro, piante contro i muri
    (("coast_alley_laundry", -69.0, 65.8), dict(x=-67.9, z=60.6, y=11.62)),
    (("coast_paving", -69.0, 62.0), dict(x=-67.6, z=62.4, y=11.60, yaw=84.0)),
    (("coast_paving", -69.0, 65.0), dict(x=-67.7, z=65.4, y=11.62, yaw=96.0)),
    (("coast_paving", -69.0, 68.0), dict(x=-67.5, z=68.4, y=11.64, yaw=267.0)),
    (("coast_paving", -69.0, 71.0), dict(x=-66.9, z=71.5, y=11.62, yaw=75.0)),
    (("coast_plant_bougainvillea", -65.8, 60.4), dict(x=-64.3, z=70.55, y=11.42, yaw=0.0)),
    (("coast_plant_lemon", -70.6, 62.0), dict(x=-66.3, z=62.0, y=11.52, yaw=-90.0)),
]
MOVE += [(("marsh_lamp_post", -57.0, z), dict(k="coast_late_lamp_post")) for z in (-0.4, -29.0)]    # senza i ciuffi neri al piede
# muri, tetti e soglia posati da soli sulla sabbia: al loro posto tre case intere
REMOVE = [("coast_wall_door", -66.0, 64.0), ("coast_wall_porthole", -66.0, 67.6), ("coast_wall_plaster", -72.0, 64.0), ("coast_wall_plank", -72.0, 67.6),
          ("coast_wall_slateroof", -73.7, 64.0), ("coast_wall_tileroof", -73.6, 67.7), ("coast_wall_tileroof", -64.6, 64.0), ("coast_wall_slateroof", -64.5, 67.7),
          ("coast_wall_tileroof", -72.0, 77.0), ("coast_alley_stoop", -72.2, 72.0), ("coast_alley_ladder", -71.3, 68.0), ("coast_plant_ivybeam", -66.2, 71.6),
          ("coast_plant_thrift", -65.6, 73.6), ("coast_lavender", -73.23, 61.42)]
# campionario di muri, scale e tetti lasciato solo sulla spiaggia dei negozi: resta il cantiere delle barche, che ha un uso
REMOVE += [("coast_wall_ropefence", 35.8, 62.0), ("coast_wall_quay", 39.0, 66.5), ("coast_wall_stonestair", 39.5, 73.0), ("coast_wall_rockstair", 45.5, 57.5),
           ("coast_wall_hangingbox", 47.0, 52.6), ("coast_wall_pierposts", 34.6, 56.5), ("coast_wall_slateroof", 45.5, 72.0)]
MOVE += [(("coast_windpine", x, z), dict(k="coast_brim_pine", s=s)) for x, z, s in ((-80.0, 60.0, 0.9), (-68.0, 92.0, 0.75), (47.0, 66.0, 1.0), (52.0, 104.0, 0.8), (-71.0, 130.0, 1.0))]
CLEAR = [(-68.0, 64.0, 4.5), (-73.0, 66.0, 4.5), (-64.0, 66.0, 4.0), (-67.5, 74.0, 5.0), (-72.5, 77.0, 4.0), (-70.0, 53.0, 4.5),
         # niente ciuffi secchi, neri in controluce, al piede dei due lampioni del pontile
         (-57.0, -0.4, 1.2), (-57.0, -29.0, 1.2)]

# x, z, y (None = terra al centro), yaw, pezzo, scala
LANE = [("coast_late_lane_long", -72.4, 66.6, 11.93, 90, 1.12),      # di fila alle botteghe, porta sul vicolo
        ("coast_late_lane_loft", -64.3, 66.2, 11.48, -90, 1.12),     # di fronte, spalle al mare
        ("coast_late_lane_gable", -72.2, 76.8, 11.90, 90, 1.12),     # in testa al vicolo, scala verso il cortile
        ("coast_terrace_parapet", -63.2, 72.9, None, -90, 1.0), ("coast_terrace_parapet", -63.4, 76.7, None, -84, 1.0),    # il cortile si affaccia sul mare
        ("bench", -64.6, 73.4, None, 90, 1.0), ("barrel", -65.0, 77.4, None, 30, 1.0), ("basket", -65.7, 77.0, None, 0, 1.0),
        ("coast_plant_rosemary", -64.5, 75.4, None, 0, 1.0), ("coast_jar_cluster", -69.6, 59.6, None, 40, 1.0), ("crate_empty", -66.2, 62.9, None, 12, 1.0)]
#       battigia davanti al pontile e alle palafitte: x, z, yaw, scala. La terra sta a ovest
TIDE = [(-51.7, 1.9, -78, 1.0), (-51.3, -1.9, -99, 0.9), (-51.5, -15.6, -84, 1.05), (-51.6, -27.6, -97, 0.95), (-47.2, 6.6, -80, 1.1)]
_WARM = "#FFB058"
LAMPS = [[-69.4, 65.0, 2.4, _WARM, 3.4, 8.0], [-66.7, 66.4, 2.4, _WARM, 3.2, 8.0], [-69.0, 73.4, 2.6, _WARM, 3.0, 8.0],
         [-69.6, 57.9, 1.9, _WARM, 3.2, 7.0], [-69.4, 49.6, 2.1, _WARM, 3.2, 7.5]]
SMOKES = [[-72.96, 68.5, 5.4, 0.45]]


def objects(ground):
    out = [dict(k=k, x=x, z=z, yaw=float(yaw), zone="shore", y=round(ground(x, z) if y is None else y, 2), s=s) for k, x, z, y, yaw, s in LANE]
    return out + [dict(k="coast_late_tideline", x=x, z=z, yaw=float(yaw), zone="shore", y=SEA, s=s) for x, z, yaw, s in TIDE]


# barche in secca davanti all'argano, che serve a tirarle su: chiglia nella sabbia, prua verso terra
BOATS = [("coast_rowboat", 36.6, 53.4, 82.0), ("coast_rowboat_teal", 36.0, 62.4, 104.0), ("coast_smack", 37.4, 70.6, 95.0)]
_shore_objects = objects


def objects(ground):
    return _shore_objects(ground) + [dict(k=k, x=x, z=z, yaw=yaw, zone="shore", y=round(ground(x, z) - 0.06, 2)) for k, x, z, yaw in BOATS]


# la terrazza dell'argano (narrows-dettagli-3-angoli): lastricato a quota 12, a filo del terreno a monte; il gancio sporge oltre
# il ciglio, sopra le barche. x, z del centro; l'argano sta sul lato della scala grande
YARD, YARD_LEVEL, YARD_HIGH = (44.0, 54.4), 12.0, 1.35
MOVE.append((("coast_yard_winch", 42.6, 52.5), dict(x=41.9, z=52.6, yaw=180.0, y=YARD_LEVEL)))
CLEAR += [(42.0, 52.4, 3.4), (46.0, 52.4, 3.4), (42.0, 56.4, 3.4), (46.0, 56.4, 3.4)]
REMOVE += [("coast_succulent", 47.56, 52.36), ("coast_lavender", 42.92, 57.73)]             # crescevano dove ora c'e' il lastricato
_boat_objects = objects


def objects(ground):
    return _boat_objects(ground) + [dict(k="coast_winch_terrace", x=YARD[0], z=YARD[1], yaw=-90.0, zone="shore", y=round(YARD_LEVEL - YARD_HIGH, 2))]
