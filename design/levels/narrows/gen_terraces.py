"""Narrows: le terrazze sopra il porto (estensione approvata: veleria col montacarichi, affumicatoio, osservatorio delle maree).

Tre ripiani a est del porto, che salgono dalla quota del promontorio; la forma, le scale, i sentieri e gli oggetti stanno qui,
gen_layout.py e gen_rock.py li aggiungono a quelli del porto. I pezzi: tools/blender/village_kit/coast_terraces.py.
"""
import numpy as np

import gen_strait as g

A, MID, B, MID2, C = g.TOP, g.TOP + g.RISE, g.TOP + 2 * g.RISE, g.TOP + 3 * g.RISE, g.TOP + 4 * g.RISE
# ripiani: rettangolo (x0, z0, x1, z1) e quota
FLOORS = [
    ((71.6, -47.0, 84.0, -42.5), A), ((78.5, -43.0, 90.0, -33.0), A),           # dal promontorio alla prima terrazza
    ((72.0, -30.0, 78.0, -21.0), g.T3),                                         # piede del montacarichi, a filo del gradone alto del porto
    ((78.0, -34.0, 96.0, -20.0), A), ((82.0, -21.0, 96.0, 16.0), A),            # terrazza delle vele
    ((94.6, 9.6, 97.0, 14.4), MID),
    ((104.2, -30.0, 121.0, 16.0), B),                                           # terrazza del fumo
    ((126.6, -4.4, 128.2, 0.4), MID2),
    ((135.4, -22.0, 152.0, 8.0), C),                                            # l'osservatorio in cima
]
#          piede, testa (x, z, quota)
STAIRS = [((87.0, 12.0, A), (87.0 + g.RUN, 12.0, MID)), ((96.6, 12.0, MID), (96.6 + g.RUN, 12.0, B)),
          ((119.0, -2.0, B), (119.0 + g.RUN, -2.0, MID2)), ((127.8, -2.0, MID2), (127.8 + g.RUN, -2.0, C))]
#        montacarichi: centro della piattaforma, quota bassa e alta
LIFT = dict(x=75.4, z=-25.5, low=g.T3, high=A)
PATHS = {
    "sail_terrace": dict(kind="street", pts=[(70.2, -46.0), (77.0, -44.6), (84.0, -41.0), (84.6, -32.0), (84.6, -10.0), (85.6, 2.0), (84.6, 10.0), (87.0, 12.0)]),
    "lift_walk": dict(kind="street", pts=[(70.2, -23.0), (73.6, -25.5)]),
    "smoke_terrace": dict(kind="street", pts=[(87.0, 12.0), (104.4, 12.0), (106.2, 12.0), (108.0, 8.0), (108.0, -2.0), (119.0, -2.0)]),
    "observatory_walk": dict(kind="street", pts=[(119.0, -2.0), (135.6, -2.0), (137.2, -2.0), (139.0, -4.0), (139.6, -10.0)]),
}
#        id, nome, tipo, (x, z), nota
POIS = [
    ("N13", "Sail Terraces", "rest", (86.0, -14.0), "La veleria e il montacarichi: qui si cuciono le vele e si tirano su i carichi"),
    ("N14", "Tide Observatory", "vista", (137.0, -5.0), "Il planetario delle maree e il cannocchiale sullo stretto"),
]


def carve(X, Z, h, fine, box, ramps):
    """Apre la collina verso il mare, taglia i ripiani (stesso bordo dei gradoni del porto) e stende le rampe sotto le scale.

    Senza l'apertura le terrazze restano in fondo a una cava e dal porto non si vedono: ogni fascia fa da tetto al terreno
    anche ai lati del ripiano, che risale solo oltre i fianchi e dietro l'osservatorio.
    """
    cap = np.select([X < 97.0, X < 104.2, X < 135.4], [A, MID, B], C) + 0.3 * fine
    cap += 0.9 * np.maximum(Z - 18.0, 0) + 0.9 * np.maximum(-36.0 - Z, 0) + 1.2 * np.maximum(X - 154.0, 0)
    opened = (X >= 78.0) | ((X >= 73.0) & (Z >= -0.5))
    h = np.where(opened, np.minimum(h, cap), h)
    for r, level in FLOORS:
        w = np.clip(box(X, Z, r) + 0.5, 0, 1)
        h = h * (1 - w) + (level + 0.02 * fine) * w
    return ramps(X, Z, h, STAIRS)


#        pezzo, x, z, yaw, quota, scala
BUILT = [
    ("coast_terrace_sail_loft", 91.6, -25.0, -90, A, 1.0), ("coast_house_pink", 91.4, -9.0, -90, A, 1.2),
    ("coast_terrace_smokehouse", 115.0, -18.0, -90, B, 1.1), ("coast_shell_house", 115.4, 6.6, -100, B, 1.1),
    ("coast_terrace_observatory", 145.0, -11.0, -90, C, 1.0),
]
PROPS = [
    ("coast_terrace_hoist", LIFT["x"], LIFT["z"], 0, g.T3),
    ("coast_terrace_orrery", 139.6, 1.8, -90, C), ("coast_brazier", 136.8, -9.0, 0, C), ("coast_signal_post", 137.0, 5.6, 40, C),
    ("coast_terrace_herbs", 138.0, -18.6, 0, C), ("coast_terrace_herbs", 141.4, -18.6, 0, C), ("coast_terrace_herbs", 144.8, -18.6, 0, C), ("coast_terrace_herbs", 148.2, -18.6, 0, C),
    ("coast_awning", 86.2, -29.6, -60, A), ("coast_drying_rack", 108.6, -24.4, -90, B), ("coast_drying_rack", 108.6, -12.0, -90, B),
    ("coast_catch", 109.6, -18.2, -90, B), ("coast_salt_mats", 119.0, 10.6, 40, B), ("coast_jar_cluster", 118.6, -11.4, -40, B),
    ("coast_sea_chest", 88.2, -17.0, -90, A), ("coast_jar_cluster", 89.0, -2.6, 0, A), ("coast_brazier", 87.6, -5.4, 0, A),
    # fitto come nella tavola della terrazza: banchi, rastrelliere e tendoni lungo i muri
    ("coast_drying_rack", 93.4, -17.6, -90, A), ("coast_catch", 93.0, -29.8, -90, A), ("coast_shell_stall", 94.2, 4.2, -90, A),
    ("coast_fish_stall", 118.0, -24.6, -90, B), ("coast_awning", 116.8, -9.6, -90, B), ("coast_clay_oven", 111.8, -26.8, 0, B),
    ("coast_drying_rack", 112.0, -9.8, 0, B), ("coast_terrace_herbs", 112.4, -6.2, 0, B),
    ("coast_terrace_herbs", 144.8, -16.2, 0, C), ("coast_terrace_herbs", 148.2, -16.2, 0, C), ("coast_terrace_herbs", 145.0, 1.0, 0, C), ("coast_terrace_herbs", 148.4, 1.0, 0, C),
    ("marsh_net_rack", 92.0, 4.0, 80, A), ("marsh_laundry", 114.0, 13.4, 0, B),
    ("marsh_lamp_post", 83.4, -18.4, 90, A), ("marsh_lamp_post", 83.4, 7.4, 90, A), ("marsh_lamp_post", 106.0, -6.0, 90, B), ("marsh_lamp_post", 118.4, -24.0, 90, B),
    ("marsh_lamp_post", 136.6, -13.4, 90, C),
]
GOODS = [("barrel", 88.6, -30.6, A), ("barrel", 89.6, -31.2, A), ("crate_empty", 87.4, -20.8, A), ("sack_pile", 93.6, -17.0, A), ("basket", 88.4, -12.6, A), ("barrel_water", 89.6, 6.8, A),
         ("barrel", 111.4, -25.6, B), ("crate_empty", 112.6, -26.4, B), ("barrel", 118.4, -13.6, B), ("sack_pile", 110.0, -6.4, B), ("bench", 110.6, -29.0, B), ("basket", 118.0, 12.4, B),
         ("barrel", 115.6, -8.0, B), ("crate_empty", 117.8, -11.6, B), ("barrel", 117.0, -28.0, B), ("sack_pile", 113.6, -23.4, B), ("bench", 115.2, -10.8, B),
         ("barrel", 92.8, -20.6, A), ("sack_pile", 92.4, -14.0, A), ("crate_empty", 93.8, -12.8, A),
         ("bench", 137.2, -13.0, C), ("crate_empty", 149.6, -1.4, C)]
# parapetti sui cigli (moduli da 3 m): x, z, yaw, quota. I vuoti sono scale, passerella e sentieri.
PARAPETS = ([(78.4, z, 90, A) for z in (-32.4, -29.4, -22.2)] + [(79.9, -20.4, 0, g.T3 + g.RISE * 2)] +
            [(82.4, z, 90, A) for z in (-18.6, -15.6, -12.6, -9.6, -6.6, -3.6, -0.6, 2.4, 5.4, 8.4, 14.4)] +
            [(104.7, z, 90, B) for z in (-28.4, -25.4, -22.4, -19.4, -16.4, -13.4, -10.4, -7.4, -4.4, -1.4, 1.6, 4.6, 7.6)] +
            [(135.9, z, 90, C) for z in (-20.4, -17.4, -14.4, -11.4, -8.4, -5.4, 2.6, 5.6)])
# pini contorti dal vento, come nella tavola dell'osservatorio: x, z, scala
PINES = [(92.0, -41.0, 1.0), (101.0, -34.0, 1.2), (100.0, 0.0, 0.8), (124.0, -16.0, 1.1), (123.0, 12.0, 0.9), (133.0, -26.0, 1.3), (150.0, 12.0, 1.0)]


# Verde e angoli (tavole dettagli 3 e 4): (pezzo senza prefisso, x, z, yaw) per ripiano.
DRESSING = {
    "A": [
        ("bougainvillea", 94.9, -17.0, -90),
        ("rosemary", 94.9, -19.0, 0),
        ("thrift", 94.9, -14.9, 30),
        ("lemon", 94.8, -1.2, -90),
        ("ivy_curtain", 95.0, 1.6, -90),
        ("thrift", 94.9, 7.6, 100),
        ("rosemary", 91.0, 14.8, 60),
        ("glasswort", 84.2, 14.8, 0),
        ("thrift", 80.0, -33.0, 200),
        ("glasswort", 94.6, -32.6, 80),
        ("rosemary", 89.8, -33.0, 140),
        ("ropewinch", 92.3, -1.6, -90),
        ("washline", 92.6, 8.3, 0),
    ],
    "B": [
        ("bougainvillea", 119.8, -8.0, -90),
        ("glasswort", 106.2, -28.8, 20),
        ("thrift", 119.6, -28.6, 0),
        ("rosemary", 119.8, -20.0, 90),
        ("lemon", 119.8, -5.4, -90),
        ("thrift", 119.9, 1.8, 45),
        ("glasswort", 106.0, 14.6, 150),
        ("rosemary", 112.0, -4.4, 10),
        ("ivy_curtain", 112.4, -29.0, 0),
        ("nook", 106.4, -8.5, -90),
    ],
    "C": [
        ("lemon", 141.2, -6.3, -90),
        ("lemon", 141.2, -15.7, -90),
        ("thrift", 137.4, -20.6, 70),
        ("rosemary", 150.6, -20.4, 0),
        ("glasswort", 150.6, 3.0, 210),
        ("thrift", 140.6, 6.4, 160),
        ("rosemary", 143.6, 6.4, 30),
        ("bougainvillea", 150.8, -3.4, -90),
        ("thrift", 150.6, -13.0, 300),
        ("ivy_curtain", 147.4, 6.6, 0),
    ],
}


# Oltre questa distanza (m) l'ombra di un piccolo oggetto di scena dei ripiani vale pochi pixel.
SHADOW_TO = 75.0


def trim_shadows(objects):
    """Ferma prima le ombre degli oggetti minuti: gli edifici (terrace_home) e i pini le tengono."""
    for item in objects:
        if item["zone"] in ("terrace", "terrace_edge"):
            item["shadow_to"] = SHADOW_TO


def objects(put):
    """Posa i pezzi con `put(kind, x, z, yaw, y, s, zone=...)` di gen_harbour."""
    for kind, x, z, yaw, y, s in BUILT:
        put(kind, x, z, yaw, y, s, zone="terrace_home")
    for kind, x, z, yaw, y in PROPS:
        put(kind, x, z, yaw, y, zone="terrace")
    for i, (kind, x, z, y) in enumerate(GOODS):
        put(kind, x, z, (i * 137.5) % 360, y, zone="terrace")
    for level, items in DRESSING.items():
        for name, x, z, yaw in items:
            put("coast_terrace_" + name, x, z, yaw, {"A": A, "B": B, "C": C}[level], zone="terrace")
    for x, z, yaw, y in PARAPETS:
        put("coast_terrace_parapet", x, z, yaw, y, zone="terrace_edge")
    for foot, head in STAIRS:
        put("coast_stairs", (foot[0] + head[0]) / 2, foot[1], -90, foot[2], zone="terrace")
    for i, (x, z, s) in enumerate(PINES):
        put("mountain_cliff_pine", x, z, -140 + (i * 53) % 100, None, s, zone="tree")


def trodden():
    """Dischi senza alberi ne' cespugli sui ripiani e davanti, perche' si vedano dal mare."""
    spots = [[float(x), float(z), 6.0] for (x0, z0, x1, z1), _ in FLOORS for x in np.arange(x0 + 3, x1 + 3, 8) for z in np.arange(z0 + 3, z1 + 3, 8)]
    return spots + [[float(x), float(z), 7.0] for x in (68, 78, 88, 98) for z in (6, 16, 26, 36)]


def lights():
    warm = "#FFB058"
    lamps = [[x, z, 2.3, warm, 2.2, 8.0] for kind, x, z, _, _ in PROPS if kind == "marsh_lamp_post"]
    lamps += [[88.0, -25.0, 2.3, warm, 2.6, 9.0], [88.0, -9.0, 2.4, warm, 2.6, 9.0], [112.0, -18.0, 2.3, warm, 2.6, 9.0], [141.0, -11.0, 2.6, warm, 3.0, 11.0]]
    # fumo del tubo dell'affumicatoio e del portico dei pesci
    return dict(lamps=lamps, smokes=[[115.4, -17.2, 4.6, 0.6], [115.3, -15.0, 2.4, 0.35]])
