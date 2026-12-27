#!/usr/bin/env python3
"""Stillmere: fonte unica del layout.

Da questo file escono, sempre coerenti tra loro:
  - stillmere_layout.json   POI, percorsi, arene (coordinate in metri, schema Godot)
  - stillmere_map.svg       mappa del livello con legenda
  - stillmere_arenas.svg    le tre arene in dettaglio
  - stillmere_height.r16    heightmap grezza (uint16 little-endian, 1536 x 1536)
  - stillmere_height_preview.png  anteprima 512 px della heightmap

Uso:  python3 gen_layout.py [--out DIR] [--no-r16]

Sistema di coordinate (identico a Godot): X verso est, Z verso sud (-Z = nord),
Y verso l'alto, 1 unita = 1 metro, origine al centro del terreno.
Il piano d'acqua e a Y = 0. Il documento di design e stillmere-level-design.md.
Dipende solo da numpy e Pillow.
"""
import argparse
import base64
import io
import json
import math
import os
import random

import numpy as np
from PIL import Image

import extra_still
import tavola_villaggio

# ----------------------------------------------------------------- costanti
N = 1536                     # campioni per lato = metri (vertex_spacing 1.0)
HALF = N // 2                # 768
H_MIN, H_MAX = -6.0, 60.0    # intervallo di altezze mappato sull'R16
WATER_Y = 0.0
SEED = 20261220

LAKE = dict(c=(100.0, -60.0), a=330.0, b=240.0)
HOLLOW = dict(c=(40.0, -40.0), r_deep=55.0)

FORD_ROUTE = [(20, 352), (40, 310), (70, 262), (100, 215), (110, 207)]

# ------------------------------------------------------------------ percorsi
PATHS = {
    "archive_road": dict(kind="road", slice=True, pts=[(-140, 600), (-140, 520), (-143, 457), (-147, 427), (-165, 340), (-190, 230), (-215, 130), (-235, 85)]),
    "shore_road": dict(kind="road", slice=True, pts=[(-215, 118), (-150, 175), (-60, 215), (40, 230), (110, 207), (150, 190), (230, 172), (320, 118), (395, 58)]),
    "ford_road": dict(kind="road", slice=True, pts=[(40, 228), (38, 290), (25, 340)]),
    "drove_road": dict(kind="road", slice=False, pts=[(25, 345), (80, 420), (150, 520), (230, 600)]),
    "keep_road": dict(kind="road", slice=False, pts=[(395, 58), (440, -40), (455, -200), (440, -380), (428, -421)]),
    "woods_path": dict(kind="trail", slice=True, pts=[(-235, 105), (-265, 150), (-310, 205), (-355, 258), (-410, 308)]),
    "deer_trail": dict(kind="tracking", slice=True, pts=[(-410, 312), (-385, 360), (-340, 415), (-250, 438), (-145, 442), (-60, 425), (-10, 392), (20, 352)]),
    "cutwoods_boardwalk": dict(kind="boardwalk", slice=True, pts=[(-250, 32), (-295, 5), (-335, -35), (-370, -80), (-395, -125), (-410, -150)]),
    "spit_boardwalk": dict(kind="boardwalk", slice=True, pts=[(150, 190), (146, 176), (155, 164), (166, 153), (166, 143)]),
    "landing_dock": dict(kind="boardwalk", slice=True, pts=[(-232, 72), (-205, 72), (-180, 72)]),
    "mill_creek_path": dict(kind="trail", slice=False, pts=[(-410, -150), (-470, -230), (-520, -300), (-545, -335)]),
    "punt_lane": dict(kind="punt", slice=True, pts=[(-180, 76), (-167, 92), (-110, 95), (-40, 125), (50, 150), (120, 145)]),
    "old_goat_path": dict(kind="shortcut", slice=True, pts=[(-410, 308), (-370, 240), (-300, 160), (-262, 125)]),
}
STREAM = [(-500, 330), (-430, 375), (-340, 415), (-250, 438), (-145, 442), (-60, 425), (-10, 392), (20, 350), (40, 310), (70, 262), (100, 215), (108, 182)]

SLICE_POLY = [(-560, -270), (-330, -270), (-235, -130), (-60, -190), (260, -190), (400, -40), (400, 235), (-100, 600), (-560, 600)]

# ---------------------------------------------------------------------- POI
# kind: entry | quest | lore | rest | creature | vista | item | shortcut | barrier | reserved
# phase: S = nel vertical slice, F = gioco completo (spazio riservato, solo sagoma)
def poi(id, name, zone, phase, kind, x, z, r=8, quests=(), dialogue=(), lore=(), note=""):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=x, z=z, r=r,
                quests=list(quests), dialogue=list(dialogue), lore=list(lore), note=note)

POIS = [
    poi("S01", "Road Gate", "Approach", "S", "entry", -140, 590, 10, note="Inizio del livello: la strada dall'Archivio entra nella nebbia"),
    poi("S02", "Plank Bridge", "Approach", "S", "vista", -145, 442, 8, note="Primo ponte sul torrente Slow; da qui si vede il bagliore del villaggio"),
    poi("S03", "Chancery Notice Post", "Approach", "S", "lore", -168, 330, 6, lore=["Chancery notice"], note="Avviso incollato su avvisi piu vecchi"),
    poi("S03b", "Road Page Stop", "Approach", "S", "quest", -180, 280, 10, ["M-01"], ["s1_road_page"], note="Sosta sulla strada: Wren apre il quaderno e legge la prima pagina (onboarding dei 15 minuti)"),
    poi("S04a", "Landing Stone and Dock", "The Landing", "S", "quest", -195, 72, 14, ["M-01", "M-04"], ["s1_landing", "s3_letter", "s4_redactor", "s4_choice"], ["Stone at the landing", "Boatman's pole", "Black bandage"], "Cuore del villaggio: arrivo, lettera, barca della Cancelleria"),
    poi("S04h", "Punt Mooring (village)", "The Landing", "S", "shortcut", -182, 76, 6, note="Partenza del barchino (traversal di Stillmere): barca a pertica fino al santuario, 260 m"),
    poi("S04b", "Boatmen's Hall", "The Landing", "S", "lore", -250, 60, 9, lore=["Boatmen's tally", "Fair bill", "Things people say"], note="Stanza unica 8x6 m, facoltativa"),
    poi("S04c", "Oldest House", "The Landing", "S", "lore", -270, 88, 8, ["S-AQ3"], lore=["Lintel inscription", "Herder's cheese"], note="Architrave con l'uomo selvatico dipinto"),
    poi("S04d", "Drying Racks", "The Landing", "S", "quest", -225, 105, 10, ["M-04", "S-AQ1"], ["s4_gran"], ["Letter never sent"], "Pim racconta la versione di Gran"),
    poi("S04e", "Pim's House", "The Landing", "S", "lore", -256, 114, 7, ["S-AQ1"], note="Finestra illuminata; Gran si sente ma non si vede"),
    poi("S04f", "Reading Fire (R1)", "The Landing", "S", "rest", -210, 93, 7, ["M-01"], ["s1_rest", "s4_end"], ["Children's rhyme", "The Keeping of Pages"], "Sosta di lettura = salvataggio. Fuoco accanto alle barche"),
    poi("S04g", "Reed Whistle Children", "The Landing", "S", "item", -212, 58, 5, lore=["Reed whistle"], note="Bambini con fischietti di canna verde"),
    poi("S05", "Cut-Woods Boardwalk", "Cut Woods", "S", "shortcut", -330, -30, 12, ["M-01"], note="Passerella; la terza asse e marcia (Pim avvisa)"),
    poi("S06a", "Boundary Stone", "Cut Woods", "S", "lore", -358, -68, 6, lore=["Boundary stone inscription"], note="'it watches you do it'"),
    poi("S06b", "Gouged Stumps", "Cut Woods", "S", "quest", -382, -110, 9, ["M-01"], ["s1_tracks_found"], note="Indizio 1 della pagina dell'hodag: tracce"),
    poi("S06c", "Reek Vent", "Cut Woods", "S", "quest", -405, -148, 10, ["M-01"], ["s1_smell_found"], note="Indizio 2: l'odore (uova e cane bagnato), nube visibile"),
    poi("S06d", "Woodcutters' Lookout", "Cut Woods", "S", "vista", -360, -168, 7, ["M-01"], ["s1_bellow_heard"], note="Indizio 3: il verso; piattaforma a 3 m, vista sulla radura"),
    poi("S06e", "Cut Clearing (Hodag arena)", "Cut Woods", "S", "creature", -425, -178, 38, ["M-01"], ["s1_first_wound", "s1_binding"], note="Arena dell'hodag"),
    poi("S06f", "Woodcutters' Fire (R4)", "Cut Woods", "S", "rest", -345, -100, 6, ["M-01"], note="Sosta prima dello scontro"),
    poi("S06g", "Hodag Lair", "Cut Woods", "S", "lore", -462, -218, 8, lore=["Fair ticket"], note="Tana: cassa da fiera di legno e filo di ferro, tenda a brandelli"),
    poi("S06h", "Fair Wagon Wreck", "Cut Woods", "S", "lore", -322, -62, 7, lore=["Fair ticket", "Fair bill"], note="Carro da fiera marcio con i manifesti"),
    poi("S07a", "Woods Trailhead", "Wild Man's Woods", "S", "quest", -265, 150, 9, ["M-04"], ["s4_wild_man_catalogue", "s4_wild_man_spare"], note="Qui aspetta l'uomo selvatico dopo la scelta (110 m dal molo)"),
    poi("S07b", "Boundary Oak", "Wild Man's Woods", "S", "quest", -310, 205, 12, ["M-02"], ["s2_wild_man"], note="Incontro: 'Sai di libro'. Insegna il tracciamento"),
    poi("S07c", "Wild Man's Glade", "Wild Man's Woods", "S", "quest", -410, 310, 14, ["M-02", "M-04"], ["s2_wild_man_book", "s4_wild_man_advice"], ["Herder's cheese"], "Il suo campo; sfoglia il Bestiario; consiglio prima del lago"),
    poi("S07d", "Deer Drinking Place", "Wild Man's Woods", "S", "quest", -300, 428, 10, ["M-02"], note="Tappa 1 del tracciamento: dove beve il cervo (segni sul fango, poi la pista porta al guado)"),
    poi("S07e", "Herders' High Pasture", "Wild Man's Woods", "S", "lore", -540, 385, 12, ["S-AQ3"], lore=["Herders' saying"], note="Capanna e pressa del formaggio; rilassa il percorso"),
    poi("S07g", "Hill Crest Vista", "Wild Man's Woods", "S", "vista", -455, 395, 10, note="Il punto piu alto: primo sguardo su tutto Stillmere"),
    poi("S08a", "Drover's Camp and Fire (R2)", "The Ford", "S", "rest", 45, 372, 9, ["M-02"], ["s2_ford"], note="Il mandriano; sosta"),
    poi("S08b", "The Ford (Kappa arena)", "The Ford", "S", "creature", 20, 350, 20, ["M-02"], ["s2_kappa", "s2_kappa_after_fight"], ["BOW FIRST post"], "Arena del kappa"),
    poi("S08c", "Offering Ledge", "The Ford", "S", "item", 0, 332, 5, lore=["Spring cucumber"], note="Sasso piatto per i cetrioli"),
    poi("S08d", "Cucumber Patch", "The Ford", "S", "item", 78, 392, 7, lore=["Spring cucumber"], note="Orto del mandriano: cetrioli da raccogliere"),
    poi("S08e", "Cattle Pastures", "The Ford", "S", "vista", 150, 450, 30, note="Bestiame; il mandriano ha perso due buoi"),
    poi("S09a", "Stream Footbridge", "Shore Road", "S", "vista", 110, 207, 6, note="Passerella sul tratto finale dello Slow"),
    poi("S09b", "Bone Shrine", "Shore Road", "S", "lore", 150, 128, 12, ["M-04"], ["s4_binding"], ["Shrine inscription"], "Santuario con la costola alta piu di una porta. Banco di approdo finale di Tarantasio"),
    poi("S09c", "Shrine Lantern (R3) and Pim's Perch", "Shore Road", "S", "rest", 145, 175, 8, ["M-04"], ["s4_pim_shout"], note="Sosta prima del boss; Pim grida da qui"),
    poi("S09f", "Punt Mooring (shrine)", "Shore Road", "S", "shortcut", 128, 148, 6, note="Arrivo del barchino accanto al santuario"),
    poi("S09d", "Bark Groves", "Shore Road", "S", "item", -120, 165, 8, lore=["Fever bark"], note="Corteccia della febbre; secondo gruppo vicino al santuario (120, 188)"),
    poi("S09e", "Keep Road Barrier", "Shore Road", "S", "barrier", 395, 58, 10, lore=["Serpent token", "Keep gate motto"], note="Causeway allagato e canne gialle: chiuso fino a M-03"),
    poi("S10", "The Sink (Tarantasio arena)", "The Sink", "S", "creature", 60, 10, 170, ["M-04"], ["s4_binding"], note="Arena di Tarantasio"),
    poi("S06i", "Hodag Inkwell", "Cut Woods", "S", "inkwell", -448, -236, 7, lore=["Black pool under the cedar stump"], note="Sorgente di inchiostro vivo (D-042): polla nera sotto le radici del grande cedro tagliato, 20 m dalla tana. Facoltativa, fuori dal percorso critico; si trova seguendo il filo nero dalla tana"),
    poi("S08f", "Kappa Inkwell", "The Ford", "S", "inkwell", 46, 304, 7, lore=["Black spring in the Slow"], note="Sorgente di inchiostro vivo (D-042): sorgiva nera che alimenta lo Slow, 45 m a monte-sud del guado. Il fango attorno e nero e liscio"),
    poi("S10i", "Tarantasio Inkwell", "The Sink", "S", "inkwell", 40, -40, 12, lore=["Black pool at the lake bottom"], note="Sorgente di inchiostro vivo (D-042): polla nera sul fondo del bacino profondo; dalla superficie e una macchia scura che si muove. Solo vista, nessuna immersione nello slice"),
    poi("F01", "Keep of Wyrmcrest", "Wyrmcrest Crag", "F", "reserved", 430, -440, 40, ["M-03", "M-04"], note="Rocca di Lady Ilda: nello slice solo sagoma lontana"),
    poi("F03", "Whisper Reeds", "North Reeds", "F", "reserved", 250, -230, 45, ["M-03"], note="Il kelpie, di notte: lingua di fango e polla profonda"),
    poi("F04", "Still Pool", "West Bog", "F", "reserved", -515, -40, 30, ["S-AQ1"], note="Rusalka"),
    poi("F05", "Open Lake (cuero)", "The Sink", "F", "reserved", 150, -190, 40, note="Cuero, 'una pelle sull'acqua'"),
    poi("F06", "Pulpwater Mill", "Mill Creek", "F", "reserved", -545, -335, 35, ["M-08"], note="Il mulino delle brutte copie (capitolo 7)"),
    poi("F07", "Unbound Refuge", "North Reeds", "F", "reserved", -120, -290, 25, ["M-09"], note="Rifugio degli Unbound su un'isola di canne"),
    poi("F08", "Washers' Brook", "Wild Man's Woods", "F", "reserved", -345, 150, 20, ["S-AQ2"], note="Anguana e lavandaie"),
]

# ------------------------------------------------------------------- arene
rng_layout = random.Random(SEED)

def scatter(rng, n, cx, cz, rx, rz, min_d, avoid=()):
    pts = []
    tries = 0
    while len(pts) < n and tries < 5000:
        tries += 1
        a = rng.random() * 2 * math.pi
        rr = math.sqrt(rng.random())
        x, z = cx + rr * rx * math.cos(a), cz + rr * rz * math.sin(a)
        if all(math.hypot(x - px, z - pz) >= min_d for px, pz in pts) and all(math.hypot(x - ax, z - az) >= ar for ax, az, ar in avoid):
            pts.append((round(x, 1), round(z, 1)))
    return pts

HODAG = dict(
    id="hodag", center=(-425, -178), rx=38, rz=30,
    note="Radura tagliata. Creatura 'grande': circa 4 m di lunghezza, 2 m al garrese",
    entrances=[dict(name="E (passerella)", x=-392, z=-150), dict(name="SW (sentiero di selvaggina)", x=-452, z=-150)],
    lair=(-462, -218), inkwell=(-448, -236),
    logs=[dict(x=-440, z=-190, len=8, yaw=20), dict(x=-408, z=-165, len=7, yaw=-35), dict(x=-420, z=-205, len=9, yaw=80),
          dict(x=-395, z=-188, len=6, yaw=10), dict(x=-448, z=-168, len=7, yaw=60), dict(x=-430, z=-150, len=8, yaw=-10)],
    pools=[dict(x=-414, z=-182, r=7), dict(x=-438, z=-170, r=6), dict(x=-425, z=-198, r=8)],
    trap=dict(note="Opzione trappola (M-01, facoltativa): tronchi su rampa di 3 m, leva a corda sul belvedere", lever=(-360, -168), drop=(-433, -184)),
)
HODAG["stumps"] = scatter(random.Random(SEED + 1), 26, -425, -178, 36, 28, 4.5, [(p["x"], p["z"], p["r"] + 1) for p in HODAG["pools"]])

FORD = dict(
    id="kappa", center=(20, 350), r=16,
    note="Guado: letto di ghiaia 14 x 6 m a 0,4 m, pozze fino a 1,3 m ai lati",
    bow_spot=(8, 337), kappa_spot=(22, 351), wrestle_bar=dict(x=22, z=351, len=14, wid=6, yaw=-25),
    offering_ledge=(0, 332), post=(16, 335), inkwell=(46, 304),
)

BASIN = HOLLOW["c"]
HOLLOW_ARENA = dict(
    id="tarantasio", center=(60, 10), rx=170, rz=140,
    note="Lago basso: bacino profondo, piattaforma di acque basse, isole di canne, relitti come coperture",
    basin=dict(x=BASIN[0], z=BASIN[1], r_deep=55, r_slope=110, r_shelf=170),
    inkwell=(BASIN[0], BASIN[1]),
    thin_flats=dict(x=110, z=95, rx=75, rz=40),
    islands=[dict(id=f"I{i+1}", x=x, z=z, r=r) for i, (x, z, r) in enumerate(
        [(-45, 35, 10), (-5, 80, 9), (55, 85, 11), (110, 55, 8), (125, -10, 9), (-75, -35, 8), (85, -85, 10)])],
    yellow_reeds=[dict(id=f"Y{i+1}", x=x, z=z, r=r) for i, (x, z, r) in enumerate(
        [(-20, 55, 14), (80, 65, 16), (130, 25, 12), (-60, -10, 12), (100, -70, 13)])],
    wrecks=[dict(id=f"W{i+1}", x=x, z=z, len=9, wid=3, yaw=yaw) for i, (x, z, yaw) in enumerate(
        [(10, 30, 15), (70, 40, -30), (-20, -70, 80), (105, 5, 40)])],
    mooring_posts=[dict(id=f"M{i+1}", x=x, z=z) for i, (x, z) in enumerate(
        [(-60, 25), (-25, 62), (20, 90), (75, 100), (120, 70), (135, 5), (-85, -45), (70, -95)])],
    safe_bank=dict(name="Pim's Perch", x=145, z=175),
    binding_bank=dict(name="Bone Shrine spit", x=150, z=128, rx=20, rz=12),
    access=[dict(name="Shrine spit (principale)", x=150, z=190), dict(name="Dock wading (ovest)", x=-190, z=70), dict(name="Causeway sud", x=40, z=228)],
    sluice=dict(note="Opzione B, da approvare: due vecchie paratie di drenaggio abbassano l'acqua di 0,4 m", gates=[(60, 195), (-30, 185)]),
)

# ------------------------------------------------------------ piu livelli (piano P-09)
# Argine d'arrivo alto 8 m con ponte sullo Slow, tre rampe di scala, terrazza del villaggio a +3 m.
CREST = 8.0
BRIDGE_A, BRIDGE_B = (-143, 457), (-147, 427)        # spalle del ponte (S02)
STAIR_TOP, STAIR_END = (-190, 230), (-215, 130)       # tratto in discesa dell'archive road
FLIGHT_RUN, FLIGHT_RISE = 3.6, 2.0                    # modulo marsh_stairs_stone
MOSS_RUN = 3.8  # santuario: marsh_moss_steps sale di 2 m in 3,8 m verso nord
FLIGHTS = (15.0, 40.0, 65.0)                          # distanza da STAIR_TOP dell'inizio di ogni rampa
FOOT = (80.0, 90.0)                                   # ultimo scivolo verso il villaggio
VILLAGE_Y, TERRACE_Y = 0.95, 3.95
STAIRS_Z = (84.0, 112.0)                              # scale di legno alla terrazza
TERRACE = (-290.0, -249.0, 74.0, 122.0)               # x0, x1 (muro a est), z0, z1

def crest_profile(s):
    """Quota della strada a s metri da STAIR_TOP verso il villaggio."""
    y = np.full(np.shape(s), CREST, dtype=np.float32)
    for f in FLIGHTS:
        y -= FLIGHT_RISE * np.clip((s - f) / FLIGHT_RUN, 0.0, 1.0)
    low = CREST - FLIGHT_RISE * len(FLIGHTS)
    return y - (low - VILLAGE_Y) * np.clip((s - FOOT[0]) / (FOOT[1] - FOOT[0]), 0.0, 1.0)

# Dossi (x, z, raggio, altezza): rompono il piano attorno a The Landing, lontano dai percorsi.
KNOLLS = [(-227, 147, 10, 1.6), (-245, 143, 11, 2.0), (-186, 122, 9, 1.3), (-188, 42, 10, 1.4),
          (-236, 40, 9, 1.2), (-286, 58, 14, 2.6), (-292, 142, 16, 2.8), (-188, 100, 7, 0.9),
          (-214, 30, 8, 1.1), (-170, 122, 10, 1.5)]


def knoll_lift(x, z):
    """Rialzo dei dossi in (x, z): numeri o griglie."""
    lift = 0.0
    for kx, kz, r, h in KNOLLS:
        t = np.clip(1.0 - np.hypot(x - kx, z - kz) / r, 0.0, 1.0)
        lift = lift + h * t * t * (3.0 - 2.0 * t)
    return lift


# Santuario (concept 03): isolotto a due ripiani sopra lo spit, con due rampe da sud.
# Il banco di Tarantasio (150, 128) resta basso, a ovest dell'isolotto.
SHRINE = (166.0, 122.0)
SHRINE_TIERS = [(11.5, 3.0), (7.5, 5.0)]  # raggio, quota
SHRINE_FOOT = 137.0                      # z del primo gradino
SHRINE_FLIGHTS = [(0.0, 1.0), (5.5, 3.0)]  # distanza dal piede, quota di partenza


def shrine_levels(X, Z, h):
    r = np.hypot(X - SHRINE[0], Z - SHRINE[1])
    for radius, top in SHRINE_TIERS:
        h = np.where(r <= radius, top, h)
    s = SHRINE_FOOT - Z
    ramp = np.full(h.shape, SHRINE_FLIGHTS[0][1], dtype=np.float32)
    under = np.zeros(h.shape, dtype=np.float32)
    for f, y in SHRINE_FLIGHTS:
        ramp = np.where(s >= f, y + FLIGHT_RISE * np.clip((s - f) / MOSS_RUN, 0, 1), ramp)
        under = np.maximum(under, ((s > f + 1.0) & (s < f + MOSS_RUN - 1.0)).astype(np.float32))
    corridor = (np.abs(X - SHRINE[0]) <= 2.0) & (s >= 0) & (Z >= SHRINE[1])
    # spiazzo ai piedi delle scale, alla quota delle tavole della passerella (1.0)
    apron = (np.abs(X - SHRINE[0]) <= 2.5) & (s < 0) & (Z <= SHRINE_FOOT + 5.0)
    h = np.where(apron, SHRINE_FLIGHTS[0][1], h)
    return np.where(corridor, ramp - 0.3 * under, h).astype(np.float32)


def shrine_pieces(add):
    """Muri dei due ripiani, scale, ontani e canne del santuario."""
    for radius, base, sy, count in [(11.5, 0.15, 1.03, 16), (7.5, 2.85, 0.8, 11)]:
        for i in range(count):
            a = 2.0 * math.pi * i / count
            dx, dz = math.sin(a), math.cos(a)  # a = 0 guarda a sud, verso le scale
            x, z = SHRINE[0] + dx * (radius + 0.3), SHRINE[1] + dz * (radius + 0.3)
            if abs(x - SHRINE[0]) < 4.5 and dz > 0:
                continue
            add("marsh_retain_250", x, base, z, math.degrees(a), sy)
    for side in (-1.0, 1.0):
        for z, base, sy in [(132.6, 0.15, 1.03), (128.6, 2.85, 0.8)]:
            add("marsh_retain_250", SHRINE[0] + side * 4.6, base, z, 0.0, sy, solid=False)
    # tavole tra la passerella e le scale: senza, il terreno scende e resta uno scalino
    add("marsh_pier_4", SHRINE[0], 0.35, 141.0, 0.0)
    for f, y in SHRINE_FLIGHTS:
        add("marsh_moss_steps", SHRINE[0], y, SHRINE_FOOT - f, 0.0, lift=0.05)
    # concept 03: la costola di gigante sopra l'arrivo, edicola e altare in cima
    add("marsh_rib_arch", SHRINE[0], 0.7, 144.2, 0.0)
    add("marsh_shrine_aedicule", SHRINE[0], SHRINE_TIERS[-1][1], SHRINE[1] - 4.2, 0.0)
    add("marsh_shrine_altar", SHRINE[0], SHRINE_TIERS[-1][1], SHRINE[1] - 1.2, 0.0)
    # ontani contorti con i piedi nell'acqua, ontani giovani sui ripiani
    for i, (x, z) in enumerate([(154, 115), (179, 114), (171, 105), (157, 106), (182, 132),
                                (177, 143), (154, 148), (141, 170), (161, 178), (139, 188)]):
        piece = "marsh_alder_b" if i % 2 else "marsh_alder_a"
        add(piece, float(x), 0.0, float(z), float(i * 97 % 360))
    for i, (x, z, y) in enumerate([(175.5, 120, 2.8), (157, 127, 2.8), (171.5, 118, 4.85)]):
        add("stillmere_alder_a", float(x), y, float(z), float(i * 137 % 360))
    for i, (x, z) in enumerate([(148, 136), (144, 142), (184, 121), (181, 140), (150, 172),
                                (170, 165), (148, 112), (167, 101)]):
        add("marsh_lily_pads", float(x), 0.02, float(z), float(i * 71 % 360), solid=False)
    for x, z in [(150.5, 140.0), (149.2, 141.4), (147.6, 141.9), (146.3, 143.2)]:
        add("marsh_stump_step", x, -0.1, z, float(int(x * 37) % 360))
    reeds = [(143, 182), (153, 182), (141, 168), (152, 172), (150, 160), (162, 162), (160, 150),
             (173, 150), (178, 138), (183, 124), (176, 108), (163, 105), (152, 112), (146, 192),
             (170, 158), (157, 139)]
    for i, (x, z) in enumerate(reeds):
        piece = "marsh_reed_bed_b" if i % 3 == 2 else "marsh_reed_bed"
        add(piece, float(x), 0.0, float(z), float(i * 47 % 180), solid=False)
    for i, (x, z) in enumerate([(148, 155), (176, 146), (185, 112), (153, 135)]):
        add("stillmere_driftwood", float(x), 0.05, float(z), float(i * 63 % 360), solid=False)


def add_levels(X, Z, h):
    crest = [(-140, 600), (-140, 520), BRIDGE_A, BRIDGE_B, (-165, 340), STAIR_TOP]
    bank = np.where(dist_to_polyline(X, Z, crest) < 1e9, CREST - np.maximum(dist_to_polyline(X, Z, crest) - 5.0, 0) * 0.65, 0)
    # tratto delle scale: la quota segue la distanza percorsa
    ux, uz = STAIR_END[0] - STAIR_TOP[0], STAIR_END[1] - STAIR_TOP[1]
    length = math.hypot(ux, uz)
    ux, uz = ux / length, uz / length
    s = np.clip((X - STAIR_TOP[0]) * ux + (Z - STAIR_TOP[1]) * uz, 0, FOOT[1])
    d = np.hypot(X - (STAIR_TOP[0] + ux * s), Z - (STAIR_TOP[1] + uz * s))
    # le rampe stanno 12 cm sotto i gradini, che cosi restano in vista
    on_flight = np.zeros_like(h)
    for f in FLIGHTS:
        on_flight = np.maximum(on_flight, ((s > f + 1.0) & (s < f + FLIGHT_RUN - 1.0) & (d < 3.5)).astype(np.float32))
    stairs = crest_profile(s) - np.maximum(d - 5.0, 0) * 0.65 - 0.3 * on_flight
    before = ((X - STAIR_TOP[0]) * ux + (Z - STAIR_TOP[1]) * uz) <= 0
    bank = np.where(before, bank, stairs)
    # il varco del ponte resta com'era: le spalle sono muri
    gap = (Z > BRIDGE_B[1]) & (Z < BRIDGE_A[1]) & (np.abs(X + 145) < 30)
    near = (np.abs(X + 165) < 80) & (Z > 130)
    h = np.where(near & ~gap, np.maximum(h, bank), h)
    # terrazza alta del villaggio: muro dritto a est, rampe morbide sugli altri lati
    x0, x1, z0, z1 = TERRACE
    out = np.maximum(np.maximum(x0 - X, 0), np.maximum(z0 - Z, Z - z1).clip(0))
    top = TERRACE_Y - out * 0.6
    h = np.where((X <= x1) & (top > h), top, h)
    return np.where(h > 0.2, h + knoll_lift(X, Z).astype(np.float32), h)

KIT_STATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets",
                         "art", "3d", "environments", "hollow_plains", "hp_village_kit",
                         "stats.json")


def doors(piece):
    """Porte del modulo (file, posizione in Godot, rotazione) dalle misure di Blender."""
    with open(KIT_STATS, encoding="utf-8") as f:
        kit = json.load(f)
    return [dict(file=d["file"], x=d["pos"][0], y=d["pos"][2], z=-d["pos"][1], yaw=d["rot_z"])
            for d in kit.get(piece, {}).get("porte", [])]


def level_pieces():
    """Moduli appoggiati sul terreno: nome, posizione, rotazione y in gradi, scala y."""
    out = []
    def add(piece, x, y, z, yaw, sy=1.0, solid=True, lift=0.0, pitch=0.0, wide=1.0):
        out.append(dict(piece=piece, x=round(x, 2), y=round(y, 2), z=round(z, 2), yaw=round(yaw, 2),
                        sy=sy, **(dict(wide=wide) if wide != 1.0 else {}), solid=solid, lift=lift, pitch=pitch, doors=doors(piece)))
    dx, dz = BRIDGE_B[0] - BRIDGE_A[0], BRIDGE_B[1] - BRIDGE_A[1]
    length = math.hypot(dx, dz)
    ux, uz = dx / length, dz / length
    n = int(round(length / 5.0))
    for i in range(n):
        t = (i + 0.5) * length / n
        add("marsh_bridge_pier" if i in (1, 4) else "marsh_bridge_span",
            BRIDGE_A[0] + ux * t, CREST - 8.0, BRIDGE_A[1] + uz * t, math.degrees(math.atan2(ux, uz)))
    for (ex, ez), face in ((BRIDGE_A, 1), (BRIDGE_B, -1)):
        yaw = math.degrees(math.atan2(ux * face, uz * face))
        for k in (-1, 0, 1):
            x, z = ex - uz * 4 * k + ux * face * 0.6, ez + ux * 4 * k + uz * face * 0.6
            add("marsh_retain_600", x, -0.5, z, yaw)
            add("marsh_retain_250", x, 5.5, z, yaw)
    sx, sz = STAIR_END[0] - STAIR_TOP[0], STAIR_END[1] - STAIR_TOP[1]
    length = math.hypot(sx, sz)
    sx, sz = sx / length, sz / length
    for i, f in enumerate(FLIGHTS):
        s = f + FLIGHT_RUN / 2
        add("marsh_stairs_stone", STAIR_TOP[0] + sx * s, CREST - FLIGHT_RISE * (i + 1),
            STAIR_TOP[1] + sz * s, math.degrees(math.atan2(sx, sz)), lift=0.1)
    for z in range(76, 122, 4):
        # dietro le scale il muro non ha collisione: la rampa arriva al piano senza scalino
        add("marsh_retain_250", TERRACE[1] + 0.4, VILLAGE_Y, float(z), 90.0, 1.14,
            all(abs(z - at) > 2.5 for at in STAIRS_Z + (96.0,)))
    for z in STAIRS_Z:
        add("marsh_stairs_wood", TERRACE[1] + 2.9, VILLAGE_Y, z, 90.0)
    for i in range(6):
        add("marsh_walkway_high", TERRACE[1] + 2.0 + 4.0 * i, VILLAGE_Y, 96.0, 90.0)
    add("marsh_stairs_wood", TERRACE[1] + 26.5, VILLAGE_Y, 96.0, 90.0)
    stilt_village(add)
    land_village(add)
    shrine_pieces(add)
    return out


# Case a misura di Wren (regola di Valerio, 23/12/2026): crescono in pianta e in altezza, il
# fronte e il piano da cui si entra restano dove sono.
HOUSE_GROW = (1.3, 1.15)
HOUSE_FRONT = {"marsh_house_two": 3.4, "marsh_boat_house": 3.3, "marsh_house_gable": 3.3,
               "marsh_house_small": 3.0, "marsh_smokehouse": 4.4, "marsh_boat_shop": 3.8,
               "marsh_watchtower": 2.9}
HOUSE_PORCH = {"marsh_house_two": 1.2, "marsh_smokehouse": 1.2}  # ballatoio basso: resta alla sua quota


def add_house(add, piece, x, y, z, yaw, deck=0.0):
    """Posa una casa ingrandita; deck = quota, sullo zero del pezzo, del piano su cui poggia."""
    wide, tall = HOUSE_GROW
    back = HOUSE_FRONT[piece] * (wide - 1.0)
    deck = HOUSE_PORCH.get(piece, deck)
    add(piece, x - math.sin(math.radians(yaw)) * back, y - deck * (tall - 1.0),
        z - math.cos(math.radians(yaw)) * back, yaw, tall, wide=wide)


# ------------------------------------------------------- villaggio a terra
def ground_y(x, z):
    """Quota dei moduli a terra: terrazza, oppure suolo del villaggio piu i dossi."""
    if TERRACE[0] <= x <= TERRACE[1] and TERRACE[2] <= z <= TERRACE[3]:
        return TERRACE_Y
    return float(VILLAGE_Y + knoll_lift(x, z))


def land_village(add):
    """Case su palafitte, attrezzi e alberi tra l'argine e il molo, e sulla terrazza."""
    # rampa di tavole dal suolo (0.95) al piano della passerella del molo (1.43), che
    # altrimenti e uno scalino che il personaggio non sale
    add("marsh_pier_4", -234.0, 0.59, 72.0, 90.0, pitch=-6.8)
    for piece, x, z, yaw in [
        # terrazza, fronte a est verso la passerella
        ("marsh_house_gable", -270, 87, 90), ("marsh_house_two", -264, 113, 90),
        ("marsh_smokehouse", -280, 106, 90), ("marsh_house_small", -262, 80, 90),
        # sala dei barcaioli e case verso il molo
        ("marsh_boat_shop", -252, 55, 0), ("marsh_house_gable", -229, 55, -15),
        ("marsh_house_small", -212, 56, 0), ("marsh_house_two", -198, 58, -20),
        # ai lati della strada d'arrivo
        ("marsh_house_two", -232, 126, 90), ("marsh_house_small", -196, 112, -90),
        ("marsh_house_gable", -205, 86, -90),
    ]:
        add_house(add, piece, float(x), ground_y(x, z), float(z), float(yaw))
    for piece, x, z, yaw in [
        ("marsh_fish_rack", -218, 103, 10), ("marsh_net_rack", -218, 97, 80),
        ("marsh_net_rack", -213, 108, -25), ("marsh_laundry", -240, 66, 0),
        ("marsh_laundry", -219, 62, 25), ("marsh_net_rack", -194, 80, 90),
        ("marsh_fish_rack", -276, 93, 90), ("marsh_laundry", -276, 116, 0),
        ("marsh_net_rack", -258, 62, 90), ("marsh_laundry", -200, 120, 40),
        ("marsh_fish_rack", -240, 119.5, 100),
    ]:
        add(piece, float(x), ground_y(x, z), float(z), float(yaw))
    for i, (x, z) in enumerate([(-214, 100), (-193, 77), (-245, 62), (-204, 63), (-236, 116),
                                (-257, 118), (-266, 100), (-190, 108), (-240, 50)]):
        add("marsh_fish_traps", float(x), ground_y(x, z), float(z), float(i * 71 % 360))
    for x, z, yaw in [(-190, 92, 25), (-188, 64, 100), (-203, 99, -60)]:
        add("marsh_reed_boat", float(x), 0.02, float(z), float(yaw))
    for i, (x, z) in enumerate([(-227, 147), (-247, 141), (-242, 148), (-186, 122), (-188, 42),
                                (-236, 40), (-286, 56), (-280, 64), (-292, 140), (-286, 148),
                                (-214, 30), (-170, 122), (-188, 99), (-285, 80), (-287, 118)]):
        add("stillmere_alder_a", float(x), ground_y(x, z) - 0.15, float(z), float(i * 97 % 360))
    for i, (x, z) in enumerate([(-184, 92), (-176, 100), (-186, 58), (-181, 48), (-183, 112)]):
        add("stillmere_driftwood", float(x), ground_y(x, z), float(z), float(i * 63 % 360),
            solid=False)
    for i, (x, z) in enumerate([(-176, 82), (-174, 90), (-175, 55), (-172, 46), (-170, 100),
                                (-178, 64), (-172, 108)]):
        add("marsh_reed_bed" if i % 2 else "marsh_reed_bed_b", float(x), 0.0, float(z),
            float(i * 47 % 180), solid=False)


# ------------------------------------------------- villaggio sull'acqua (concept 05)
# Quota dei moduli: il piano dei pontili e a 0.6 m sul loro zero, quindi 0.35 lo porta
# a 1.075, la quota delle tavole del molo (altrimenti al ritorno c'e uno scalino).
PIER_Y = 0.475
PIER_DECK = 0.6
PIER_Z = 72.0


def stilt_village(add):
    """Palafitte, pontili, barche e canneti a est del molo. yaw 0 = fronte a sud."""
    # pontile principale dal molo, con testa a est
    for i, x in enumerate(range(-180, -134, 4)):
        add("marsh_pier_4_b" if i == 6 else "marsh_pier_4", float(x), PIER_Y, PIER_Z, 90.0)
    add("marsh_pier_end", -132.0, PIER_Y, PIER_Z, 90.0)
    # slarghi tra il pontile e le facciate
    for x, z in [(-168, 69.4), (-162, 69.4), (-150, 69.4), (-140, 69.4), (-168, 74.6),
                 (-158, 74.6), (-149, 74.6), (-138, 74.6)]:
        add("marsh_pier_4", float(x), PIER_Y, z, 90.0)
    # case fitte, ballatoi a 2-4 m l'uno dall'altro come nel concept
    add_house(add, "marsh_house_two", -162.0, PIER_Y, 65.0, 0.0, PIER_DECK)
    add_house(add, "marsh_boat_house", -151.0, PIER_Y, 64.3, 0.0, PIER_DECK)
    add_house(add, "marsh_house_gable", -139.5, PIER_Y, 64.0, -10.0, PIER_DECK)
    add_house(add, "marsh_house_small", -158.0, PIER_Y, 77.0, 180.0, PIER_DECK)
    add_house(add, "marsh_smokehouse", -149.0, PIER_Y, 78.2, 180.0, PIER_DECK)
    add_house(add, "marsh_house_small", -138.5, PIER_Y, 77.0, 165.0, PIER_DECK)
    add("marsh_catwalk_6", -156.8, PIER_Y, 63.0, 90.0)
    add("marsh_catwalk_6", -144.6, PIER_Y, 63.0, 90.0)
    # torre di vedetta subito dietro, su un tratto di pontile in diagonale: la sua
    # piattaforma e a 0.9 m, 0.3 sopra il piano dei pontili
    add("marsh_pier_4", -131.0 + 2.0 * 0.7071, PIER_Y, 73.0 + 2.0 * 0.7071, 45.0)
    add_house(add, "marsh_watchtower", -125.8, PIER_Y - 0.3, 78.2, -135.0, 0.9)
    deck = PIER_Y + 0.6
    add("marsh_net_rack", -168.0, deck, 68.3, 0.0)
    add("marsh_laundry", -156.3, deck, 69.0, 0.0, solid=False)
    add("marsh_laundry", -144.5, deck, 68.8, 8.0, solid=False)
    add("marsh_fish_rack", -168.0, deck, 75.3, 0.0)
    add("marsh_net_rack", -153.8, deck, 75.4, 0.0)
    add("marsh_laundry", -143.6, deck, 75.3, -6.0, solid=False)
    # nessuna nassa attraverso gli slarghi: (-160.5, 69.4) sta sul bordo, (-159.3, 74.4) sulle assi
    for x, z, yaw in [(-170.5, 74.9, 20), (-160.5, 69.4, 90), (-146.0, 69.3, 60),
                      (-159.3, 74.4, 100), (-134.5, 69.6, 35)]:
        add("marsh_fish_traps", x, deck, z, float(yaw))
    for x, z, yaw in [(-172, 68.6, 95), (-173.5, 76.0, 80), (-156.0, 92.0, 40),
                      (-133, 69.0, 82), (-133.5, 76.6, 120), (-167, 63.5, 20)]:
        # la barca in (-156, 92) sta sulla rotta del barchino: resta attraversabile
        add("marsh_reed_boat", float(x), 0.02, float(z), float(yaw), solid=(x, z) != (-156.0, 92.0))
    moorings(add)
    reeds = [(-168, 60), (-161, 60.5), (-154, 60), (-147, 60), (-136, 59), (-166, 80),
             (-154, 82.5), (-143.5, 82), (-134, 82), (-121, 74), (-129, 66), (-171, 83),
             (-175, 61), (-158, 55), (-119, 84)]
    for i, (x, z) in enumerate(reeds):
        piece = "marsh_reed_bed_b" if i % 3 == 2 else "marsh_reed_bed"
        add(piece, float(x), 0.0, float(z), float(i * 47 % 180), solid=False)


def moorings(add):
    """Barche e pontili fitti (concept 05, tavola 43): pontiletti, ormeggi e barche diverse."""
    # un molo sottile che scende a sud tra le case, col piano alla quota del pontile principale,
    # e due teste con le reti stese
    # il primo tratto lega il molo al pontile principale; 1 cm piu basso, per non sfarfallare
    # dove le assi si sovrappongono
    for z, y in [(75.5, PIER_Y + 0.14), (77.9, PIER_Y + 0.15), (81.9, PIER_Y + 0.15)]:
        add("marsh_jetty_narrow", -164.0, y, z, 0.0)
    add("marsh_pier_nets", -164.0, PIER_Y, 85.9, 180.0)
    add("marsh_pier_nets", -130.6, PIER_Y, 68.7, 180.0)
    # prua verso +X a yaw 0; l'acqua comincia a est di x = -168
    for piece, x, z, yaw in [
        ("marsh_boat_heron", -163.0, 54.0, 12),
        ("marsh_boat_fisher", -166.3, 82.4, 92),
        ("marsh_boat_awning", -161.6, 82.0, 86),
        ("marsh_boat_skiff", -152.0, 86.5, 104),
        ("marsh_boat_raft", -124.0, 69.4, 8),
        ("marsh_boat_skiff", -128.4, 58.4, 158),
        ("marsh_boat_fisher", -145.0, 56.0, 6),
        ("marsh_boat_heron", -144.0, 88.5, 192),
        ("marsh_boat_skiff", -134.0, 85.6, 28),
        ("marsh_boat_raft", -153.5, 54.5, 74),
        ("marsh_boat_awning", -124.5, 89.0, 214),
        ("marsh_boat_fisher", -147.0, 84.6, 4),
        ("marsh_boat_skiff", -139.6, 83.6, 176),
    ]:
        add(piece, x, 0.02, z, float(yaw))
    for x, z, yaw in [(-160.5, 90.0, 0), (-120.5, 71.0, 70), (-149.0, 57.5, 140),
                      (-129.0, 87.0, 215), (-167.0, 56.0, 300)]:
        # il primo ormeggio e sulla rotta del barchino
        add("marsh_mooring_cluster", x, 0.0, z, float(yaw), solid=(x, z) != (-160.5, 90.0))


# ------------------------------------------------------------ paesaggio (tavole 82-87)
# Gruppi lungo le strade dello slice, fuori dal villaggio: ogni voce e' (pezzo, avanti, di lato).
SCENERY_LAND = [
    [("marsh_crag", 0, 0), ("marsh_loosestrife", -3.2, -1.2), ("marsh_fungus_log", 3.6, -1.6), ("marsh_loosestrife", 2.4, 2.4)],
    [("marsh_snag", 0, 1.0), ("marsh_stump_hollow", -3.0, -1.0), ("marsh_loosestrife", 1.8, -1.4), ("marsh_fungus_log", 3.8, 1.4)],
    [("marsh_menhir", 0, 0), ("marsh_loosestrife", -1.8, -1.0), ("marsh_wattle", 3.6, -1.8), ("marsh_path_litter", -3.8, -2.0)],
    [("marsh_peat_bank", 0, 1.6), ("marsh_reed_mat", -2.8, -0.8), ("marsh_path_litter", 3.2, -1.4), ("marsh_stump_hollow", 4.6, 1.2)],
]
SCENERY_WATER = [
    [("marsh_arch_ruin", 0, 2.0), ("marsh_old_posts", -5.5, -0.5), ("marsh_step_slabs", 3.8, -1.0)],
    [("marsh_sunk_roof", 0, 2.0), ("marsh_old_posts", 5.0, -1.0), ("marsh_hull_ribs", -5.5, 0)],
    [("marsh_hull_ribs", 0, 0), ("marsh_snag", 4.5, 2.5), ("marsh_log_bridge", -4.0, 0.5)],
    [("marsh_sluice", 0, 1.0), ("marsh_weir", 3.4, 1.0), ("marsh_weir", -3.4, 1.0), ("marsh_step_slabs", 0, -2.6)],
    [("marsh_snag", 0, 0), ("marsh_crag", -5.0, 2.0), ("marsh_log_bridge", 4.5, -1.0)],
]
SCENERY_EVERY = 34.0  # metri di strada fra un gruppo e il successivo
SIGN_EVERY = 26.0  # metri di strada fra un segnale e il successivo
SCENERY_VILLAGE = (-250.0, -100.0, 30.0, 150.0)  # qui il villaggio ha gia' i suoi oggetti


# ------------------------------------------------- lumi, segnali e offerte (tavole 92-94)
SIGN_ROAD = ("marsh_lamp_hanging", "marsh_post_notched", "marsh_marker_stakes", "marsh_shell_chime",
             "marsh_heron_totem", "marsh_tether_stump", "marsh_stone_cairn", "marsh_lamp_crook")
# luogo per luogo: (x, z, pezzo). Santuario sull'isola, imbocco della passerella, approdo, guado.
SIGN_SPOTS = [
    (150.0, 193.0, "marsh_heron_totem"), (146.5, 180.0, "marsh_wish_willow"),
    (158.0, 160.0, "marsh_offering_box"), (170.0, 156.0, "marsh_stone_cairn"),
    (172.0, 147.0, "marsh_fire_bowl"), (160.0, 146.0, "marsh_lamp_hanging"),
    (141.0, 170.0, "marsh_offering_basket"), (153.0, 172.0, "marsh_offering_boats"),
    (175.0, 165.0, "marsh_candle_raft"), (138.0, 160.0, "marsh_offering_boats"),
    (-141.0, 74.5, "marsh_candle_raft"), (-157.0, 92.0, "marsh_offering_boats"),
    (44.0, 236.0, "marsh_marker_stakes"), (32.0, 340.0, "marsh_marker_stakes"),
    (-228.0, 112.0, "marsh_heron_totem"), (-262.0, 146.0, "marsh_wish_willow"),
]
SIGN_CLEAR = (-145.0, 442.0, 40.0)  # il mercatino del piccolo popolo sotto il ponte S02
FLOATING = ("marsh_offering_basket", "marsh_offering_boats", "marsh_candle_raft")


def scenery_pieces(h, taken):
    """Rocce, ceppi, rovine e sentieri nelle zone vuote lungo le strade; `taken` = pezzi gia' posati."""
    rng = np.random.default_rng(8287)
    out = []
    kept = [(p["x"], p["z"], 7.0 if p["piece"].startswith("marsh_house") else 4.0) for p in taken]
    kept += [(p["x"], p["z"], p["r"] + 2.0) for p in POIS]
    roads = [np.array(v["pts"], float) for v in PATHS.values()]

    def road_gap(x, z):
        best = 1e9
        for pts in roads:
            a, b = pts[:-1], pts[1:]
            d = b - a
            t = np.clip(((np.array([x, z]) - a) * d).sum(1) / (d * d).sum(1), 0.0, 1.0)
            best = min(best, float(np.hypot(*(a + d * t[:, None] - (x, z)).T).min()))
        return best

    def place(piece, x, z, yaw, wet):
        y = sample_height(h, x, z)
        rise = max(abs(sample_height(h, x + dx, z + dz) - y) for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        if wet and not -1.6 <= y - WATER_Y <= 0.1:
            return
        if not wet and (y - WATER_Y < 0.15 or rise > 0.7):
            return
        if road_gap(x, z) < 3.4 or any(math.hypot(x - a, z - b) < r for a, b, r in kept):
            return
        v = SCENERY_VILLAGE
        if v[0] <= x <= v[1] and v[2] <= z <= v[3]:
            return
        kept.append((x, z, 2.2))
        out.append(dict(piece=piece, x=round(x, 2), y=round(WATER_Y if wet else y - 0.04, 2), z=round(z, 2),
                        yaw=round(yaw, 2), sy=1.0, solid=True, lift=0.0, pitch=0.0, doors=[]))

    turn = [0, 0]
    station = 0
    for name in ("shore_road", "archive_road", "woods_path", "ford_road", "spit_boardwalk",
                 "cutwoods_boardwalk", "old_goat_path", "deer_trail"):
        pts = PATHS[name]["pts"]
        walked, side = 0.0, 1
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            length = math.hypot(bx - ax, bz - az)
            ux, uz = (bx - ax) / length, (bz - az) / length
            while walked < length:
                side, station = -side, station + 1
                # un gruppo asciutto accanto alla strada; ogni due soste anche uno in acqua, piu' lontano
                searches = [(False, (5.5, 7.0, 9.0, 12.0))]
                if station % 2:
                    searches.append((True, (9.0, 13.0, 18.0, 24.0, 32.0, 42.0, 55.0)))
                for wet, offsets in searches:
                    found = None
                    for flip, off in ((f, o) for o in offsets for f in (side, -side)):
                        x, z = ax + ux * walked - uz * off * flip, az + uz * walked + ux * off * flip
                        y = sample_height(h, x, z) - WATER_Y
                        if (-1.6 <= y <= -0.2) if wet else y >= 0.15:
                            found = (x, z, flip)
                            break
                    if not found:
                        continue
                    x, z, flip = found
                    groups = SCENERY_WATER if wet else SCENERY_LAND
                    group = groups[turn[wet] % len(groups)]
                    turn[wet] += 1
                    # il lato lungo del gruppo corre con la strada, il fondo guarda lontano
                    yaw = math.degrees(math.atan2(-uz, ux)) + (180.0 if flip > 0 else 0.0)
                    gx, gz = -uz * flip, ux * flip
                    for piece, ahead, away in group:
                        place(piece, x + ux * ahead + gx * away, z + uz * ahead + gz * away,
                              yaw + float(rng.uniform(-22, 22)), wet)
                walked += SCENERY_EVERY
            walked -= length

    def put_sign(piece, x, z, yaw):
        floating = piece in FLOATING
        y = sample_height(h, x, z)
        if math.hypot(x - SIGN_CLEAR[0], z - SIGN_CLEAR[1]) < SIGN_CLEAR[2]:
            return False
        if (floating and y - WATER_Y > -0.15) or (not floating and not -0.7 <= y - WATER_Y):
            return False
        if any(math.hypot(x - a, z - b) < min(r, 2.0) for a, b, r in kept):
            return False
        kept.append((x, z, 2.0))
        out.append(dict(piece=piece, x=round(x, 2), y=round(WATER_Y if floating else max(y, WATER_Y) - 0.04, 2),
                        z=round(z, 2), yaw=round(yaw, 2), sy=1.0, solid=not floating, lift=0.0, pitch=0.0, doors=[]))
        return True

    for x, z, piece in SIGN_SPOTS:
        # se il punto e' del terreno sbagliato, cerca li' attorno
        for dx, dz in [(0, 0)] + [(r * math.cos(k * 0.8), r * math.sin(k * 0.8)) for r in (2.5, 5.0, 8.0) for k in range(8)]:
            if road_gap(x + dx, z + dz) >= 1.6 and put_sign(piece, x + dx, z + dz, float(rng.uniform(-180, 180))):
                break
    count, side, walked = 0, 1, 12.0
    for name in ("shore_road", "archive_road", "woods_path", "ford_road", "cutwoods_boardwalk", "deer_trail"):
        pts = PATHS[name]["pts"]
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            length = math.hypot(bx - ax, bz - az)
            ux, uz = (bx - ax) / length, (bz - az) / length
            while walked < length:
                off = 3.6 * side
                x, z = ax + ux * walked - uz * off, az + uz * walked + ux * off
                v = SCENERY_VILLAGE
                if not (v[0] <= x <= v[1] and v[2] <= z <= v[3]) and road_gap(x, z) >= 3.0:
                    if put_sign(SIGN_ROAD[count % len(SIGN_ROAD)], x, z, math.degrees(math.atan2(-uz, ux)) + (180.0 if side > 0 else 0.0)):
                        count, side = count + 1, -side
                walked += SIGN_EVERY
            walked -= length
    return out


# ------------------------------------------------- oggetti del villaggio (tavole 88-91 e 95)
VILLAGE_CRAFTS = ("marsh_fish_stall", "marsh_cook_pot", "marsh_eel_rack", "marsh_net_frame",
                  "marsh_drying_line", "marsh_basket_stack", "marsh_barrel_table", "marsh_pantry",
                  "marsh_tool_rack", "marsh_work_bench", "marsh_herb_stand", "marsh_chest",
                  "marsh_cloak_stand", "marsh_backpack", "marsh_cradle", "marsh_rugs")
CRAFT_HALF = {"marsh_fish_stall": 1.3, "marsh_drying_line": 1.7, "marsh_net_frame": 1.3,
              "marsh_eel_rack": 1.1, "marsh_barrel_table": 1.2, "marsh_cradle": 1.1}


def village_crafts(h, taken):
    """Banchi, cucine e panni nei vuoti fra le case: all'asciutto, mai su porte, strade o punti di gioco."""
    rng = np.random.default_rng(8895)
    spots = placed_spots()
    houses = [(p["x"], p["z"]) for p in taken if p["piece"] in HOUSE_FRONT]
    solid = []
    for p in taken:
        r = 8.5 if p["piece"] in HOUSE_FRONT else 3.2
        solid.append((p["x"], p["z"], r))
    solid += [(x, z, r - 1.0) for x, z, r in spots if r <= 6]
    roads = [np.array(v["pts"], float) for v in PATHS.values()]

    def road_gap(x, z):
        best = 1e9
        for pts in roads:
            a, b = pts[:-1], pts[1:]
            d = b - a
            t = np.clip(((np.array([x, z]) - a) * d).sum(1) / (d * d).sum(1), 0.0, 1.0)
            best = min(best, float(np.hypot(*(a + d * t[:, None] - (x, z)).T).min()))
        return best

    v = SCENERY_VILLAGE
    free = []
    for x in np.arange(v[0], v[1], 2.0):
        for z in np.arange(v[2], v[3], 2.0):
            near = min(math.hypot(x - a, z - b) for a, b in houses)
            if not 8.5 <= near <= 13.5 or sample_height(h, x, z) - WATER_Y < 0.3 or road_gap(x, z) < 3.2:
                continue
            if abs(sample_height(h, x + 1.5, z) - sample_height(h, x - 1.5, z)) > 0.35:
                continue
            free.append((float(x), float(z), near))
    order = rng.permutation(len(free))
    out, k = [], 0
    for i in order:
        x, z, _ = free[i]
        piece = VILLAGE_CRAFTS[k % len(VILLAGE_CRAFTS)]
        half = CRAFT_HALF.get(piece, 0.9)
        if any(math.hypot(x - a, z - b) < r + half for a, b, r in solid):
            continue
        # il fronte guarda la casa piu' vicina
        hx, hz = min(houses, key=lambda q: math.hypot(x - q[0], z - q[1]))
        yaw = math.degrees(math.atan2(hx - x, hz - z)) + 180.0 + float(rng.uniform(-25, 25))
        out.append(dict(piece=piece, x=round(x, 2), y=round(ground_y(x, z) - 0.02, 2), z=round(z, 2),
                        yaw=round(yaw, 2), sy=1.0, solid=True, lift=0.0, pitch=0.0, doors=[]))
        solid.append((x, z, half + 1.6))
        k += 1
        if k >= 32:
            break
    return out


# ------------------------------------------------- luoghi d'insieme (tavole 96-99)
# (nome, centro cercato, membri): membro = (pezzo, destra, avanti verso la strada, rotazione, suolo, indispensabile)
PLACE_SETS = (
    ("torbiera", (-30.0, 268.0), (
        ("marsh_peat_hut", 0.0, 0.0, 0.0, "land", True),
        ("marsh_peat_stack", -5.6, 1.6, 20.0, "land", True),
        ("marsh_peat_stack", 5.4, 2.2, -35.0, "land", False),
        ("marsh_peat_stack", 6.4, -2.4, 75.0, "land", False),
        ("marsh_eel_rack", -5.2, 6.0, 10.0, "land", False),
        ("marsh_peat_bank", -8.5, -3.0, 90.0, "land", False),
        ("marsh_tool_rack", 3.6, 5.4, -15.0, "land", False),
        ("marsh_lamp_crook", 1.6, 7.6, 180.0, "land", False),
        ("marsh_lookout", 12.0, -9.0, 20.0, "land", False),
        ("marsh_work_bench", 5.5, 3.5, -35.0, "land", False),
        ("marsh_tool_rack", 8.0, 1.0, -70.0, "land", False),
        ("marsh_fire_bowl", 1.5, 6.0, 0.0, "land", False),
        ("marsh_peat_stack", -9.0, 5.0, 30.0, "land", False),
        ("marsh_peat_stack", -12.0, -4.0, -15.0, "land", False),
        ("marsh_peat_bank", -14.0, 8.0, 60.0, "land", False),
        ("marsh_reed_boat", 12.0, 7.0, 75.0, "water", False),
        ("marsh_boat_skiff", -13.0, 13.0, -40.0, "water", False),
        ("marsh_basket_stack", 3.0, -5.5, 90.0, "land", False),
        ("marsh_corner_reedshelter", -18.0, -8.0, 20.0, "land", False),
        ("marsh_kit_peat", -6.0, 7.5, 40.0, "land", False),
        ("marsh_mod_peatwall", -16.0, 2.0, 90.0, "land", False),
        ("marsh_mod_peatwall", -16.0, 4.1, 90.0, "land", False),
        ("marsh_mod_wovenfence", -4.0, -9.0, 0.0, "land", False),
        ("marsh_mod_wovenfence", -2.0, -9.0, 0.0, "land", False),
        ("marsh_shop_candles", 17.0, 4.0, -60.0, "land", False),
        ("marsh_tuft_cottongrass", 7.0, 11.0, 0.0, "land", False),
        ("marsh_moss_mound", -8.0, 12.0, 0.0, "land", False),
        ("marsh_fungus_stump", 15.0, -4.0, 0.0, "land", False),
        ("marsh_dead_snag2", -20.0, 12.0, 0.0, "land", False),
        ("marsh_mod_frame", 10.0, 13.0, 15.0, "land", False),
        ("marsh_mod_plankwall", -9.0, -13.0, 0.0, "land", False),
        ("marsh_kit_mooring", 5.0, 13.0, 0.0, "land", False),
    )),
    ("capanne", (262.0, 214.0), (
        ("marsh_round_hut", 0.0, 0.0, 0.0, "land", True),
        ("marsh_round_hut", -9.5, -3.0, 25.0, "land", True),
        ("marsh_round_hut", 9.0, -5.5, -30.0, "land", False),
        ("marsh_round_hut", -3.0, -11.0, 8.0, "land", False),
        ("marsh_cook_pot", -3.8, 5.2, 0.0, "land", False),
        ("marsh_drying_line", 6.2, 2.4, -60.0, "land", False),
        ("marsh_basket_stack", -7.0, 2.2, 40.0, "land", False),
        ("marsh_wattle", 5.0, -11.5, 0.0, "land", False),
        ("marsh_wattle", -11.0, -9.0, 70.0, "land", False),
        ("marsh_lamp_crook", 2.2, 6.4, 180.0, "land", False),
        ("marsh_eel_rack", -1.5, 9.5, 0.0, "land", False),
        ("marsh_fire_bowl", 0.5, 5.6, 0.0, "land", False),
        ("marsh_net_frame", 11.5, 2.0, -40.0, "land", False),
        ("marsh_net_rack", -12.5, 3.0, 70.0, "land", False),
        ("marsh_fish_rack", 12.5, -11.0, -20.0, "land", False),
        ("marsh_boat_skiff", 8.0, 12.0, 40.0, "water", False),
        ("marsh_reed_boat", -10.0, 11.0, -60.0, "water", False),
        ("marsh_shrine_aedicule", -8.0, 9.0, 20.0, "land", False),
        ("marsh_shop_fish", 15.0, 6.0, -55.0, "land", False),
        ("marsh_shop_weaver", -16.0, -4.0, 60.0, "land", False),
        ("marsh_corner_understilt", -4.0, 17.0, 180.0, "bank", False),
        ("marsh_kit_netmend", 5.0, 7.5, 30.0, "land", False),
        ("marsh_kit_lantern", -2.5, 7.0, 0.0, "land", False),
        ("marsh_mod_reedfence", -4.0, -17.0, 0.0, "land", False),
        ("marsh_mod_reedfence", -2.0, -17.0, 0.0, "land", False),
        ("marsh_mod_reedfence", 0.0, -17.0, 0.0, "land", False),
        ("marsh_mod_wattlewall", 9.0, -14.0, 30.0, "land", False),
        ("marsh_tuft_iris", 12.0, 13.0, 0.0, "bank", False),
        ("marsh_tuft_cattail", -14.0, 9.0, 0.0, "bank", False),
        ("marsh_tuft_marigold", 8.0, 9.0, 0.0, "land", False),
    )),
    ("chiusa", (120.0, 222.0), (
        ("marsh_peat_hut", 0.0, 0.0, 0.0, "land", True),
        ("marsh_sluice", -7.5, 2.5, 0.0, "bank", True),
        ("marsh_net_frame", -5.4, 2.5, 30.0, "land", False),
        ("marsh_basket_stack", 4.8, 2.6, 0.0, "land", False),
        ("marsh_wattle", 5.8, -2.5, 80.0, "land", False),
        ("marsh_lamp_crook", -2.0, 6.0, 180.0, "land", False),
        ("marsh_net_frame", 6.5, 6.0, -30.0, "land", False),
        ("marsh_fish_rack", -2.0, -7.0, 10.0, "land", False),
        ("marsh_work_bench", 3.0, 5.5, 160.0, "land", False),
        ("marsh_boat_skiff", -12.0, 7.0, 70.0, "water", False),
        ("marsh_mooring_post", -9.5, 6.0, 0.0, "bank", False),
        ("marsh_shop_boatyard", 11.0, 3.0, -70.0, "land", False),
        ("marsh_kit_mooring", -6.0, 6.0, 0.0, "land", False),
        ("marsh_kit_mudshoes", 2.0, 4.5, 0.0, "land", False),
        ("marsh_kit_spears", -4.0, -4.0, 45.0, "land", False),
        ("marsh_mod_stonebase", -10.0, -6.0, 0.0, "land", False),
        ("marsh_mod_ropedeck", -12.0, 11.0, 70.0, "water", False),
        ("marsh_mod_ropedeck", -10.0, 13.0, 70.0, "bank", False),
        ("marsh_mod_ropedeck", -9.0, 9.0, 0.0, "land", False),
        ("marsh_tuft_cattail", -11.0, -2.0, 0.0, "bank", False),
        ("marsh_fallen_log2", 6.0, -8.0, 40.0, "land", False),
        ("marsh_tuft_iris", 8.0, 8.0, 0.0, "land", False),
    )),
    ("campanile", (-112.0, -84.0), (
        ("marsh_bell_tower", 0.0, 0.0, 0.0, "water", True),
        ("marsh_pier_4", 0.0, 6.0, 0.0, "deck", False),
        ("marsh_pier_4", 0.3, 10.0, 4.0, "deck", False),
        ("marsh_pier_4", 1.4, 16.5, 16.0, "deck", False),
        ("marsh_old_posts", -5.0, 4.0, 30.0, "water", False),
        ("marsh_old_posts", 5.5, 11.0, -60.0, "water", False),
        ("marsh_hull_ribs", -6.5, -3.5, 50.0, "water", False),
        ("marsh_candle_raft", 4.0, 5.0, 0.0, "float", False),
        ("marsh_candle_raft", -3.0, 13.0, 40.0, "float", False),
        ("marsh_shrine_aedicule", -6.5, 17.0, 100.0, "water", False),
        ("marsh_chest", 2.6, 9.0, -70.0, "deck", False),
        ("marsh_reed_mat", -2.5, 2.5, 20.0, "float", False),
        ("marsh_wreck_a", 9.0, -4.0, -30.0, "water", False),
        ("marsh_fish_rack", -8.0, 9.0, 50.0, "water", False),
        ("marsh_fever_reeds_a", 5.0, -6.0, 0.0, "water", False),
        ("marsh_fever_reeds_b", -6.5, 0.5, 90.0, "water", False),
        ("marsh_corner_shrine", -16.0, 8.0, 120.0, "water", False),
        ("marsh_kit_reedcut", 3.0, 13.0, 0.0, "deck", False),
        ("marsh_tuft_cattail", 7.0, 0.0, 0.0, "water", False),
        ("marsh_tuft_cattail", -5.0, -7.0, 0.0, "water", False),
        ("marsh_tuft_iris", -9.0, 4.0, 0.0, "water", False),
    )),
)
PLACE_HALF = {"marsh_shop_fish": 3.6, "marsh_shop_weaver": 3.8, "marsh_shop_boatyard": 3.9, "marsh_shop_candles": 3.5, "marsh_corner_understilt": 5.0,
              "marsh_corner_shrine": 4.0, "marsh_corner_reedshelter": 4.0, "marsh_peat_hut": 4.0, "marsh_round_hut": 3.0, "marsh_bell_tower": 3.5, "marsh_pier_4": 1.5}


def places(h, taken):
    """Capanno del torbaiolo, villaggio di capanne tonde, casa della chiusa e campanile nella palude."""
    spots = placed_spots()
    solid = [(p["x"], p["z"], 3.0) for p in taken] + [(x, z, r - 1.0) for x, z, r in spots]
    roads = [np.array(v["pts"], float) for v in PATHS.values()]

    def nearest_road(x, z):
        best = (1e9, x, z + 1.0)
        for pts in roads:
            a, b = pts[:-1], pts[1:]
            d = b - a
            t = np.clip(((np.array([x, z]) - a) * d).sum(1) / (d * d).sum(1), 0.0, 1.0)
            q = a + d * t[:, None]
            gap = np.hypot(*(q - (x, z)).T)
            i = int(gap.argmin())
            if gap[i] < best[0]:
                best = (float(gap[i]), float(q[i][0]), float(q[i][1]))
        return best

    def fits(piece, x, z, ground):
        y = sample_height(h, x, z) - WATER_Y
        half = PLACE_HALF.get(piece, 1.2)
        if ground == "land":
            if y < 0.2 or nearest_road(x, z)[0] < half + 1.6:
                return False
            if max(abs(sample_height(h, x + half / 2, z) - sample_height(h, x - half / 2, z)),
                   abs(sample_height(h, x, z + half / 2) - sample_height(h, x, z - half / 2))) > 0.45:
                return False
        elif ground == "bank":
            if not -1.0 <= y <= 0.35:
                return False
        elif not -2.2 <= y <= -0.15:
            return False
        return all(math.hypot(x - a, z - b) >= r + half for a, b, r in solid)

    out = []
    rings = [(0.0, 0.0)] + [(r * math.cos(k * math.pi / 12), r * math.sin(k * math.pi / 12))
                            for r in range(4, 81, 4) for k in range(24)]
    for name, (cx, cz), members in PLACE_SETS:
        for ox, oz in rings:
            x0, z0 = cx + ox, cz + oz
            _, rx, rz = nearest_road(x0, z0)
            yaw = math.degrees(math.atan2(rx - x0, rz - z0))
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            found, missing = [], False
            for piece, right, fwd, turn, ground, needed in members:
                x, z = x0 + right * c + fwd * s, z0 - right * s + fwd * c
                if fits(piece, x, z, ground):
                    y = dict(deck=0.47, float=WATER_Y, water=WATER_Y - 0.05, bank=WATER_Y).get(
                        ground, sample_height(h, x, z) - 0.05)
                    found.append(dict(piece=piece, x=round(x, 2), y=round(y, 2), z=round(z, 2),
                                      yaw=round(yaw + turn, 2), sy=1.0, solid=ground != "float",
                                      lift=0.0, pitch=0.0, doors=doors(piece)))
                elif needed:
                    missing = True
                    break
            if not missing and len(found) >= (len(members) * 2 + 2) // 3:
                out += found
                solid += [(p["x"], p["z"], PLACE_HALF.get(p["piece"], 1.2)) for p in found]
                print("luogo", name, "a", round(x0), round(z0), "pezzi", len(found))
                break
        else:
            print("luogo", name, "senza posto")
    return out


# ------------------------------------------------- ciglio della strada d'ingresso (primi 15 minuti)
VERGE = ("marsh_wattle", "marsh_tuft_cattail", "marsh_tuft_iris", "marsh_mod_wovenfence", "marsh_tuft_cottongrass", "marsh_marker_stakes", "marsh_path_litter", "marsh_stone_cairn",
         "marsh_tether_stump", "marsh_path_litter", "marsh_post_notched", "marsh_old_posts")
VERGE_EVERY = 11.0


def road_verge(h, taken):
    """Staccionate di canne, pietre, paline e ceppi sui due cigli, dalla porta al villaggio."""
    rng = np.random.default_rng(1500)
    solid = [(p["x"], p["z"]) for p in taken]
    spots = [(x, z, r) for x, z, r in placed_spots() if r > 3]
    out, k, walked, side = [], 0, 6.0, 1
    pts = PATHS["archive_road"]["pts"]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        length = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / length, (bz - az) / length
        while walked < length:
            off = (2.7 + float(rng.uniform(0.0, 0.4))) * side
            x, z = ax + ux * walked - uz * off, az + uz * walked + ux * off
            y = sample_height(h, x, z)
            v = SCENERY_VILLAGE
            if (not (v[0] <= x <= v[1] and v[2] <= z <= v[3]) and y - WATER_Y > 0.3
                    and math.hypot(x - SIGN_CLEAR[0], z - SIGN_CLEAR[1]) > SIGN_CLEAR[2]
                    and abs(y - sample_height(h, ax + ux * walked, az + uz * walked)) < 0.9
                    and all(math.hypot(x - a, z - b) > 4.0 for a, b in solid)
                    and all(math.hypot(x - a, z - b) > r for a, b, r in spots)):
                piece = VERGE[k % len(VERGE)]
                # la staccionata corre lungo la strada, il resto sta come capita
                yaw = math.degrees(math.atan2(ux, uz)) + 90.0 if piece == "marsh_wattle" else float(rng.uniform(-180, 180))
                out.append(dict(piece=piece, x=round(x, 2), y=round(y - 0.05, 2), z=round(z, 2), yaw=round(yaw, 2),
                                sy=1.0, solid=True, lift=0.0, pitch=0.0, doors=[]))
                solid.append((x, z))
                k, side = k + 1, -side
            walked += VERGE_EVERY
        walked -= length
    return out


# ------------------------------------------------------------ suolo mosso
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src",
                        "levels", "stillmere", "data")


def placed_spots():
    """(x, z, raggio) di tutto cio che ha gia un posto: li il suolo resta com'era."""
    spots = [(p["x"], p["z"], p["r"] + 3) for p in POIS]
    spots += [(p["x"], p["z"], 9 if p["piece"].startswith("marsh_house") else 4)
              for p in level_pieces()]
    for name in ("stillmere_gathering.json", "stillmere_collectibles.json"):
        with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
            stack = [json.load(f)]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                if "x" in node and "z" in node:
                    spots.append((node["x"], node["z"], 3))
                stack += node.values()
            elif isinstance(node, list):
                stack += node
    return spots


def floor_relief(X, Z, h):
    """Dossi, gobbe e spallette lungo i sentieri (bibbia visiva: la palude non e un tavolo).
    Solo sulla terra asciutta, mai sotto percorsi, case, luoghi, arene e punti di raccolta."""
    def calm(d, near, far):
        return smoothstep(near, far, d).astype(np.float32)

    mask = np.ones(h.shape, dtype=np.float32)
    road = np.full(h.shape, 1e9, dtype=np.float32)
    for p in PATHS.values():
        road = np.minimum(road, dist_to_polyline(X, Z, p["pts"]))
    mask *= calm(dist_to_polyline(X, Z, STREAM), 9, 17)
    mask *= calm(dist_to_polyline(X, Z, FORD_ROUTE), 3, 10)
    mask *= calm(dist_to_polyline(X, Z, KELPIE_TONGUE), 5, 14)
    for x, z, r in placed_spots():
        i0, i1 = max(int(z - r - 9) + HALF, 0), min(int(z + r + 10) + HALF, N)
        j0, j1 = max(int(x - r - 9) + HALF, 0), min(int(x + r + 10) + HALF, N)
        d = np.hypot(X[i0:i1, j0:j1] - x, Z[i0:i1, j0:j1] - z)
        mask[i0:i1, j0:j1] *= calm(d, r, r + 8)
    # villaggio, arene e banco del santuario
    for cx, cz, rx, rz in [(-235, 80, 58, 52), (-425, -178, HODAG["rx"] + 6, HODAG["rz"] + 6),
                           (20, 350, 34, 34), (248, -240, 44, 44), (SHRINE[0], 150, 34, 52)]:
        mask *= calm(np.hypot((X - cx) / rx, (Z - cz) / rz), 1.0, 1.3)
    dry = smoothstep(0.25, 0.75, h).astype(np.float32)

    swell = smoothstep(0.0, 0.55, fbm(SEED + 31, 46, 2))    # dossi larghi
    humps = fbm(SEED + 37, 17, 2)                            # gobbe e buche
    hilly = 1.0 + 0.5 * smoothstep(1.5, 5.0, h)
    lift = (1.9 * swell + 0.6 * np.clip(humps, -0.45, 1.0)) * hilly * calm(road, 3.5, 13)
    # spallette: il sentiero sta un poco incassato, a tratti
    bank = np.exp(-(((road - 4.6) / 1.5) ** 2)) * smoothstep(-0.15, 0.35, fbm(SEED + 41, 34, 2))
    lift = (lift + 0.55 * bank * calm(road, 2.2, 3.4)) * mask * dry
    return np.where(h > 0.25, np.maximum(h + lift, 0.2), h).astype(np.float32)


# ------------------------------------------------------------ geometria base
def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)

def fbm(seed, cell, octaves=4, persistence=0.5):
    rng = np.random.default_rng(seed)
    out = np.zeros((N, N), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = max(2, cell // (2 ** o))
        g = rng.random((N // c + 4, N // c + 4)).astype(np.float32)
        im = Image.fromarray(g, "F").resize(((N // c + 4) * c, (N // c + 4) * c), Image.BICUBIC)
        a = np.asarray(im)[c:c + N, c:c + N]
        out += (a - 0.5) * amp
        total += amp
        amp *= persistence
    return out / total * 2.0

def dist_to_polyline(X, Z, pts):
    d = np.full(X.shape, 1e9, dtype=np.float32)
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        dx, dz = x1 - x0, z1 - z0
        L2 = dx * dx + dz * dz
        t = np.clip(((X - x0) * dx + (Z - z0) * dz) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - (x0 + t * dx), Z - (z0 + t * dz)))
    return d

# Whisper Reeds (kelpie): a tongue of mud from the north shore to the edge of a deep black pool,
# with tussocks around it, so the shallows are not one flat floor.
KELPIE_POOL = dict(c=(232.0, -224.0), r=17.0, bed=-2.6)
KELPIE_TONGUE = [(292, -283), (276, -270), (266, -258), (254, -250), (247, -241)]


def whisper_reeds(X, Z, h):
    wobble, grain = fbm(SEED + 41, 14, 3), fbm(SEED + 43, 5, 2)
    near = smoothstep(62, 44, np.hypot(X - 248, Z + 240))
    # tussocks and channels in the shallows around the arena
    lumps = smoothstep(0.08, 0.55, wobble) * 0.55 - smoothstep(0.1, 0.6, -wobble) * 0.28
    h = h + near * (lumps + 0.07 * grain)
    # the tongue of mud, humped and uneven
    dt = dist_to_polyline(X, Z, KELPIE_TONGUE) + 1.6 * wobble
    w = smoothstep(7.5, 2.0, dt)
    h = h * (1 - w) + np.maximum(h, 0.2 + 0.09 * wobble + 0.05 * grain) * w
    # the pool: an irregular bowl with a steep lip
    cx, cz = KELPIE_POOL["c"]
    d = np.hypot(X - cx, Z - cz) * (1 + 0.16 * wobble) / KELPIE_POOL["r"]
    w = smoothstep(1.05, 0.55, d)
    return h * (1 - w) + (KELPIE_POOL["bed"] + 0.15 * grain) * w


def build_height():
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)               # righe = z, colonne = x
    noise_big = fbm(SEED, 192, 3)
    noise_mid = fbm(SEED + 7, 48, 3)
    noise_fine = fbm(SEED + 13, 10, 2)

    # palude di base: 0,35 m con bitorzoli
    h = 0.35 + 0.22 * noise_big + 0.12 * noise_mid + 0.05 * noise_fine

    # rilievi: colline a sud-ovest, rocca a nord-est, cresta di bordo
    def gauss(cx, cz, sx, sz, amp):
        return amp * np.exp(-(((X - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2))
    hills = gauss(-450, 390, 160, 140, 36) + gauss(-540, 270, 100, 90, 22) + gauss(-330, 330, 80, 60, 9) + gauss(-520, 440, 90, 70, 16)
    crag = gauss(430, -440, 70, 70, 48) + gauss(380, -380, 90, 60, 14)
    mill = gauss(-545, -335, 70, 60, 5)
    h += hills * (1 + 0.18 * noise_mid) + crag + mill

    # lago ellisse con bordo irregolare
    cx, cz = LAKE["c"]
    d = np.sqrt(((X - cx) / LAKE["a"]) ** 2 + ((Z - cz) / LAKE["b"]) ** 2) * (1 + 0.10 * noise_big + 0.04 * noise_mid)
    shore = smoothstep(1.06, 0.93, d)         # 0 fuori, 1 dentro
    # profilo del fondo: piattaforma bassa, scarpata, bacino
    rb = np.hypot((X - BASIN[0]) / 1.0, (Z - BASIN[1]) / 0.9)
    bed = -0.30 - 0.50 * smoothstep(170, 110, rb) - 0.80 * smoothstep(110, 55, rb) - 1.00 * smoothstep(55, 0, rb)
    bed += 0.06 * noise_mid
    h = h * (1 - shore) + bed * shore
    # piana di acque basse (thin flats) piu alta
    tf = np.exp(-(((X - 110) / 75) ** 2 + ((Z - 95) / 40) ** 2))
    h += tf * 0.38 * shore
    # isole di canne
    for isl in HOLLOW_ARENA["islands"]:
        di = np.hypot(X - isl["x"], Z - isl["z"])
        h = np.maximum(h, np.where(di < isl["r"] * 1.5, 0.35 * smoothstep(isl["r"] * 1.5, isl["r"] * 0.8, di) + (-0.7) * (1 - smoothstep(isl["r"] * 1.5, isl["r"] * 0.8, di)), h))
    # spit del santuario
    ds = dist_to_polyline(X, Z, PATHS["spit_boardwalk"]["pts"])
    h = np.where(ds < 9, np.maximum(h, 0.55 * smoothstep(9, 4, ds)), h)
    # banco di approdo
    db = np.hypot((X - 150) / 20, (Z - 128) / 12)
    h = np.where(db < 1.4, np.maximum(h, 0.45 * smoothstep(1.4, 0.7, db)), h)

    # stagni di palude casuali, lontani da percorsi e arene
    rng = random.Random(SEED + 99)
    keepout = [(-235, 70, 70), (-425, -178, 55), (20, 350, 40), (150, 150, 45), (-410, 310, 50)]
    allpaths = [p["pts"] for p in PATHS.values()]
    ponds = 0
    while ponds < 46:
        px, pz = rng.uniform(-560, 560), rng.uniform(-560, 600)
        pr = rng.uniform(6, 15)
        if any(math.hypot(px - kx, pz - kz) < kr + pr for kx, kz, kr in keepout):
            continue
        if math.hypot((px - cx) / LAKE["a"], (pz - cz) / LAKE["b"]) < 1.2:
            continue
        if px < -300 and pz > 180:
            continue                                  # colline: niente stagni
        if min(min(math.hypot(px - a, pz - b) for a, b in pts) for pts in allpaths) < 20:
            continue
        dd = np.hypot(X - px, Z - pz)
        h = np.minimum(h, np.where(dd < pr, -0.28 * smoothstep(pr, pr * 0.5, dd) + h * (1 - smoothstep(pr, pr * 0.5, dd)), h))
        ponds += 1

    # radura dell'hodag: pianeggiante con pozze
    hc = HODAG["center"]
    dh = np.hypot((X - hc[0]) / HODAG["rx"], (Z - hc[1]) / HODAG["rz"])
    w = smoothstep(1.35, 0.9, dh)
    h = h * (1 - w) + 0.55 * w
    for p in HODAG["pools"]:
        dd = np.hypot(X - p["x"], Z - p["z"])
        h = np.where(dd < p["r"], h - 0.8 * smoothstep(p["r"], p["r"] * 0.4, dd), h)
    # villaggio: piattaforma rialzata
    dv = np.hypot(X + 235, Z - 80)
    w = smoothstep(75, 45, dv)
    h = h * (1 - w) + 0.95 * w
    # strade rialzate sulla palude (colmo +0,3 sopra il terreno, minimo 0,6)
    for nm in ("archive_road", "shore_road", "ford_road", "drove_road", "keep_road"):
        dr = dist_to_polyline(X, Z, PATHS[nm]["pts"])
        w = smoothstep(7, 2.5, dr)
        low = np.maximum(h, 0.6)
        h = np.where(h < 6, h * (1 - w) + low * w, h)     # in collina segue il terreno
    # torrente Slow: letto a 0,9 m (pozze 1,3 m vicino al guado, barra 0,4 m)
    dsr = dist_to_polyline(X, Z, STREAM)
    width = 4.5 + 6.0 * np.exp(-(((X - 20) / 40) ** 2 + ((Z - 350) / 40) ** 2))
    cut = smoothstep(width + 3, width * 0.5, dsr)
    bed_s = np.minimum(h, 0.0) - 0.9 * 0 + 0.0
    bed_level = -0.9 + 0.0 * h
    # barra del guado
    bar = np.exp(-(((X - 22) / 9) ** 2 + ((Z - 351) / 5) ** 2))
    bed_level = bed_level + 0.55 * bar
    upland = smoothstep(1.5, 4.0, h)                       # in collina il letto segue il terreno
    bed_level = bed_level * (1 - upland) + (h - 0.9) * upland
    h = np.where(dsr < width + 3, h * (1 - cut) + np.minimum(h, bed_level) * cut, h)
    # il ponte e il ponticello restano mesh: terreno invariato
    # letto rialzato lungo il percorso critico (guado accorciato): il torrente resta profondo solo
    # nel tratto breve vicino al belvedere S07g e nel guado dell'arena del kappa
    exceptions = [(-430, 372, 45), (20, 350, 32)]
    keep = np.zeros_like(h)
    for ex, ez, er in exceptions:
        keep = np.maximum(keep, smoothstep(er + 14, er, np.hypot(X - ex, Z - ez)))
    for pts in (PATHS["deer_trail"]["pts"], FORD_ROUTE):
        wd = smoothstep(5.0, 1.8, dist_to_polyline(X, Z, pts)) * (1 - keep)
        h = h * (1 - wd) + np.maximum(h, -0.12) * wd
    h = add_levels(X, Z, h)
    h = shrine_levels(X, Z, h)
    h = floor_relief(X, Z, h)
    h = whisper_reeds(X, Z, h)
    # cresta di bordo che chiude il mondo
    edge = np.maximum(np.abs(X), np.abs(Z))
    rim = 26 * smoothstep(560, 745, edge) * (0.8 + 0.4 * (noise_big + 1) / 2)
    h = h + rim
    return X, Z, np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32)

def to_r16(h):
    v = (h - H_MIN) / (H_MAX - H_MIN)
    return np.clip(np.round(v * 65535), 0, 65535).astype("<u2")

def sample_height(h, x, z):
    j = int(round(x + HALF)); i = int(round(z + HALF))
    j = min(max(j, 0), N - 1); i = min(max(i, 0), N - 1)
    return float(h[i, j])

# ----------------------------------------------------------- render della base
def base_image(h, px_per_m_div=2):
    s = px_per_m_div
    hs = h[::s, ::s]
    gy, gx = np.gradient(hs, s)
    shade = np.clip(0.5 + (-gx * 0.6 + gy * 0.6) * 0.9, 0.2, 1.0)
    img = np.zeros(hs.shape + (3,), dtype=np.float32)
    land_lo = np.array([150, 168, 120], dtype=np.float32)    # palude
    land_hi = np.array([176, 160, 118], dtype=np.float32)    # collina
    rock = np.array([150, 142, 130], dtype=np.float32)
    t = np.clip(hs / 28.0, 0, 1)[..., None]
    land = land_lo * (1 - t) + land_hi * t
    t2 = np.clip((hs - 24) / 24, 0, 1)[..., None]
    land = land * (1 - t2) + rock * t2
    wet = np.clip((0.6 - hs) / 0.6, 0, 1)[..., None]
    land = land * (1 - 0.25 * wet) + np.array([112, 134, 104]) * 0.25 * wet
    dep = np.clip(-hs / 2.6, 0, 1)[..., None]
    water_lo = np.array([156, 192, 200], dtype=np.float32)
    water_hi = np.array([70, 112, 140], dtype=np.float32)
    water = water_lo * (1 - dep) + water_hi * dep
    is_w = (hs < WATER_Y)[..., None]
    img = np.where(is_w, water, land)
    img = img * (0.72 + 0.4 * shade[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")

# ------------------------------------------------------------------- SVG util
COL = dict(quest="#d9a21b", lore="#3c6fb0", rest="#2f9e5f", creature="#c0392b", vista="#7d5ba6",
           item="#4aa3a2", entry="#222222", barrier="#8a8a8a", reserved="#9a9a9a", shortcut="#c26b1a", landmark="#555555", inkwell="#14122b")

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

class Map:
    def __init__(self, s, ox, oz, x0, z0):
        self.s, self.ox, self.oz, self.x0, self.z0 = s, ox, oz, x0, z0
    def P(self, x, z):
        return (self.ox + (x - self.x0) * self.s, self.oz + (z - self.z0) * self.s)
    def pts(self, ps):
        return " ".join("%.1f,%.1f" % self.P(x, z) for x, z in ps)

def svg_map(h, out_path, data):
    s = 0.72
    x0, z0 = -620.0, -620.0
    W_MAP = int(1240 * s) + 40
    W, H = W_MAP + 470, 1210
    m = Map(s, 20, 70, x0, z0)
    o = []
    A = o.append
    A('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica,Arial,sans-serif">' % (W, H, W, H))
    A('<rect width="100%" height="100%" fill="#f4efe3"/>')
    A('<text x="20" y="34" font-size="24" font-weight="700" fill="#2b2b2b">Stillmere: mappa del livello</text>')
    A('<text x="20" y="54" font-size="12.5" fill="#555">Nord in alto. 1 quadro = 100 m. Coordinate Godot (X est, Z sud). Il vertical slice e il perimetro arancione tratteggiato.</text>')
    # base
    img = base_image(h)
    c = img.crop(((HALF - 620) // 2, (HALF - 620) // 2, (HALF + 620) // 2, (HALF + 620) // 2)).resize((1240, 1240), Image.BICUBIC)
    buf = io.BytesIO(); c.save(buf, "JPEG", quality=84)
    bx, bz = m.P(-620, -620)
    A('<image x="%.1f" y="%.1f" width="%.1f" height="%.1f" xlink:href="data:image/jpeg;base64,%s"/>' % (bx, bz, 1240 * s, 1240 * s, base64.b64encode(buf.getvalue()).decode()))
    A('<defs><clipPath id="mapclip"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>'
      '<marker id="arr" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8a5a00"/></marker></defs>' % (bx, bz, 1240 * s, 1240 * s))
    A('<g clip-path="url(#mapclip)">')
    # griglia 100 m
    for g in range(-600, 601, 100):
        a = m.P(g, -620); b = m.P(g, 620)
        A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-opacity="0.10" stroke-width="0.6"/>' % (a[0], a[1], b[0], b[1]))
        a = m.P(-620, g); b = m.P(620, g)
        A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-opacity="0.10" stroke-width="0.6"/>' % (a[0], a[1], b[0], b[1]))
    # nucleo giocabile della terra intera
    A('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#444" stroke-width="1.2" stroke-dasharray="2 4"/>' % (*m.P(-600, -600), 1200 * s, 1200 * s))
    # perimetro dello slice
    A('<polygon points="%s" fill="#ff8c00" fill-opacity="0.05" stroke="#e67300" stroke-width="2.4" stroke-dasharray="9 5"/>' % m.pts(SLICE_POLY))
    # zone riservate (F) sfumate
    for p in POIS:
        if p["phase"] == "F":
            cx, cz = m.P(p["x"], p["z"])
            A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" fill-opacity="0.35" stroke="#777" stroke-width="1.4" stroke-dasharray="3 3"/>' % (cx, cz, p["r"] * s))
    # torrente
    A('<polyline points="%s" fill="none" stroke="#5e97bd" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>' % (m.pts(STREAM), 7 * s))
    # percorsi
    style = dict(road=("#7a5a33", 7, ""), trail=("#7a5a33", 3.2, "6 3"), tracking=("#c06a00", 3.2, "2 4"), boardwalk=("#3b2a17", 4.5, "3 1.5"), shortcut=("#c26b1a", 3.2, "7 3"), punt=("#1f5f8b", 3.2, "1 4"))
    for nm, p in PATHS.items():
        col, w, dash = style[p["kind"]]
        op = 1 if p["slice"] else 0.55
        A('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-opacity="%.2f" stroke-dasharray="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (m.pts(p["pts"]), col, w * s * (1.0 if p["kind"] != "road" else 1.0) * 1.5, op, dash))
    # percorso critico
    crit = data["critical_path"]
    for leg in crit:
        A('<polyline points="%s" fill="none" stroke="#8a5a00" stroke-width="2.4" stroke-opacity="0.9" marker-end="url(#arr)" stroke-linejoin="round"/>' % m.pts(leg["pts"]))
    # arene
    hc = HODAG["center"]; px, pz = m.P(*hc)
    A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#c0392b" fill-opacity="0.12" stroke="#c0392b" stroke-width="1.8"/>' % (px, pz, HODAG["rx"] * s, HODAG["rz"] * s))
    px, pz = m.P(*FORD["center"])
    A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1b998b" fill-opacity="0.15" stroke="#1b998b" stroke-width="1.8"/>' % (px, pz, FORD["r"] * s * 1.4))
    ha = HOLLOW_ARENA
    px, pz = m.P(*ha["center"])
    A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#6a3d9a" fill-opacity="0.08" stroke="#6a3d9a" stroke-width="1.8" stroke-dasharray="6 3"/>' % (px, pz, ha["rx"] * s, ha["rz"] * s))
    bpx, bpz = m.P(ha["basin"]["x"], ha["basin"]["z"])
    A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1d3b5c" fill-opacity="0.22" stroke="#1d3b5c" stroke-width="1.2"/>' % (bpx, bpz, ha["basin"]["r_deep"] * s))
    for isl in ha["islands"]:
        ix, iz = m.P(isl["x"], isl["z"])
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6aa84f" stroke="#2f6b2f" stroke-width="1"/>' % (ix, iz, isl["r"] * s))
    for y in ha["yellow_reeds"]:
        ix, iz = m.P(y["x"], y["z"])
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e8d44d" fill-opacity="0.65" stroke="#b39b00" stroke-width="1"/>' % (ix, iz, y["r"] * s))
    # POI
    for p in POIS:
        x, z = m.P(p["x"], p["z"])
        col = COL.get(p["kind"], "#333")
        if p["phase"] == "F":
            A('<circle cx="%.1f" cy="%.1f" r="6" fill="#fff" stroke="#777" stroke-width="1.4"/>' % (x, z))
            A('<text x="%.1f" y="%.1f" font-size="9.5" font-weight="700" fill="#666" stroke="#fff" stroke-width="2.4" paint-order="stroke" text-anchor="middle">%s</text>' % (x, z + 3.3, p["id"]))
            continue
        if p["kind"] == "rest":
            A('<rect x="%.1f" y="%.1f" width="13" height="13" rx="2" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x - 6.5, z - 6.5, col))
        elif p["kind"] in ("creature",):
            A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z - 8, x + 8, z + 6, x - 8, z + 6, col))
        elif p["kind"] == "inkwell":
            A('<circle cx="%.1f" cy="%.1f" r="7.5" fill="%s" stroke="#e8c14a" stroke-width="2"/>' % (x, z, col))
        elif p["kind"] == "vista":
            A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z - 7.5, x + 7.5, z, x, z + 7.5, x - 7.5, z, col))
        else:
            A('<circle cx="%.1f" cy="%.1f" r="6.2" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z, col))
        A('<text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#1b1b1b" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="start">%s</text>' % (x + 9, z - 7, p["id"]))
    # numeri del percorso critico
    for i, leg in enumerate(crit):
        x, z = m.P(*leg["pts"][-1])
        A('<circle cx="%.1f" cy="%.1f" r="8.5" fill="#8a5a00" stroke="#fff" stroke-width="1.5"/><text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">%d</text>' % (x + 14, z + 12, x + 14, z + 15.5, i + 1))
    A('</g>')
    # etichette assi
    for g in range(-600, 601, 200):
        x, _ = m.P(g, 0)
        A('<text x="%.1f" y="%.1f" font-size="10" fill="#555" text-anchor="middle">%d</text>' % (x, m.P(0, 620)[1] + 14, g))
        _, z = m.P(0, g)
        A('<text x="%.1f" y="%.1f" font-size="10" fill="#555" text-anchor="end">%d</text>' % (m.P(-620, 0)[0] + 24, z + 3, g))
    # scala e bussola
    sx, sz = m.P(-590, 590)
    A('<g transform="translate(%.1f,%.1f)"><rect x="-4" y="-16" width="%.1f" height="26" fill="#fff" fill-opacity="0.8"/><line x1="0" y1="0" x2="%.1f" y2="0" stroke="#111" stroke-width="3"/><text x="0" y="-5" font-size="10">0</text><text x="%.1f" y="-5" font-size="10" text-anchor="end">100 m</text></g>' % (sx, sz, 100 * s + 8, 100 * s, 100 * s))
    nx, nz = m.P(570, -560)
    A('<g transform="translate(%.1f,%.1f)"><polygon points="0,-18 7,6 0,1 -7,6" fill="#222"/><text x="0" y="22" font-size="12" font-weight="700" text-anchor="middle">N</text></g>' % (nx, nz))
    # legenda
    lx = W_MAP + 10
    y = 78
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Legenda</text>' % (lx, y)); y += 18
    leg = [("rest", "Sosta di lettura (salvataggio)", "sq"), ("quest", "Scena o missione", "ci"), ("lore", "Testo di lore", "ci"),
           ("creature", "Arena di creatura", "tr"), ("vista", "Belvedere", "di"), ("item", "Oggetti da raccogliere", "ci"), ("barrier", "Limite morbido", "ci"), ("inkwell", "Sorgente di inchiostro vivo", "ci")]
    for k, t, shp in leg:
        col = COL[k]
        if shp == "sq": A('<rect x="%d" y="%d" width="12" height="12" rx="2" fill="%s"/>' % (lx, y - 10, col))
        elif shp == "tr": A('<polygon points="%d,%d %d,%d %d,%d" fill="%s"/>' % (lx + 6, y - 11, lx + 13, y + 1, lx - 1, y + 1, col))
        elif shp == "di": A('<polygon points="%d,%d %d,%d %d,%d %d,%d" fill="%s"/>' % (lx + 6, y - 12, lx + 13, y - 5, lx + 6, y + 2, lx - 1, y - 5, col))
        else: A('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (lx + 6, y - 4, col))
        A('<text x="%d" y="%d" font-size="11.5">%s</text>' % (lx + 22, y, t)); y += 17
    A('<circle cx="%d" cy="%d" r="6" fill="#fff" stroke="#777" stroke-dasharray="3 2"/><text x="%d" y="%d" font-size="11.5">Gioco completo (spazio riservato, solo sagoma)</text>' % (lx + 6, y - 4, lx + 22, y)); y += 17
    items = [("#8a5a00", "line", "Percorso critico dello slice (numerato)"), ("#7a5a33", "road", "Strada"), ("#3b2a17", "plank", "Passerella di tavole"),
             ("#c06a00", "dot", "Sentiero del tracciamento (tracce di cervo)"), ("#c26b1a", "dash", "Scorciatoia (si apre dall'altro lato)"), ("#1f5f8b", "dot", "Rotta del barchino (punt)"), ("#5e97bd", "line", "Torrente Slow")]
    for col, k, t in items:
        dash = {"line": "", "road": "", "plank": "3 1.5", "dot": "2 4", "dash": "7 3"}[k]
        A('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="4" stroke-dasharray="%s"/><text x="%d" y="%d" font-size="11.5">%s</text>' % (lx, y - 4, lx + 16, y - 4, col, dash, lx + 22, y, t)); y += 17
    A('<circle cx="%d" cy="%d" r="6" fill="#e8d44d"/><text x="%d" y="%d" font-size="11.5">Canne gialle (fiato che porta la febbre)</text>' % (lx + 6, y - 4, lx + 22, y)); y += 17
    A('<circle cx="%d" cy="%d" r="6" fill="#6aa84f"/><text x="%d" y="%d" font-size="11.5">Isola di canne verdi</text>' % (lx + 6, y - 4, lx + 22, y)); y += 24
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Punti di interesse</text>' % (lx, y)); y += 16
    shown = [p for p in POIS]
    for p in shown:
        tag = "(F) " if p["phase"] == "F" else ""
        A('<text x="%d" y="%d" font-size="10.3"><tspan font-weight="700">%s</tspan> %s%s</text>' % (lx, y, p["id"], tag, esc(p["name"]))); y += 12.6
    y += 8
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Percorso critico</text>' % (lx, y)); y += 16
    for i, leg in enumerate(crit):
        A('<text x="%d" y="%d" font-size="10.3"><tspan font-weight="700">%d.</tspan> %s (%d m)</text>' % (lx, y, i + 1, esc(leg["name"]), leg["length_m"])); y += 12.6
    A('</svg>')
    open(out_path, "w", encoding="utf-8").write("\n".join(o))
    return H if y < H else y + 10

# -------------------------------------------------------------- SVG arene
def svg_arenas(out_path):
    W, H = 1500, 1780
    o = []
    A = o.append
    A('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica,Arial,sans-serif">' % (W, H, W, H))
    A('<rect width="100%" height="100%" fill="#f4efe3"/>')
    A('<text x="20" y="34" font-size="22" font-weight="700">Stillmere: le tre arene (pianta)</text>')
    A('<text x="20" y="54" font-size="12.5" fill="#555">Nord in alto. Ogni riquadro ha la sua scala. Coordinate in metri come in stillmere_layout.json.</text>')

    def panel(title, x0p, y0p, wp, hp, cx, cz, span_x, fn):
        s = wp / span_x
        m = Map(s, x0p, y0p, cx - span_x / 2, cz - hp / s / 2)
        A('<rect x="%d" y="%d" width="%d" height="%d" fill="#e6e1c9" stroke="#444"/>' % (x0p, y0p, wp, hp))
        A('<text x="%d" y="%d" font-size="15" font-weight="700">%s</text>' % (x0p, y0p - 8, esc(title)))
        A('<clipPath id="c%d_%d"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#c%d_%d)">' % (x0p, y0p, x0p, y0p, wp, hp, x0p, y0p))
        fn(m, s)
        # griglia 10 m / 50 m
        step = 10 if span_x < 200 else 50
        gx = math.floor((cx - span_x / 2) / step) * step
        while gx < cx + span_x / 2:
            a = m.P(gx, cz - hp / s / 2); b = m.P(gx, cz + hp / s / 2)
            A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-opacity="0.09"/>' % (a[0], a[1], b[0], b[1])); gx += step
        gz = math.floor((cz - hp / s / 2) / step) * step
        while gz < cz + hp / s / 2:
            a = m.P(cx - span_x / 2, gz); b = m.P(cx + span_x / 2, gz)
            A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-opacity="0.09"/>' % (a[0], a[1], b[0], b[1])); gz += step
        A('</g>')
        A('<g transform="translate(%d,%d)"><line x1="0" y1="0" x2="%.1f" y2="0" stroke="#111" stroke-width="3"/><text x="0" y="-5" font-size="10">0</text><text x="%.1f" y="-5" font-size="10" text-anchor="end">%d m</text></g>' % (x0p + 10, y0p + hp - 12, step * s * (5 if step == 10 else 2), step * s * (5 if step == 10 else 2), step * (5 if step == 10 else 2)))
        return m

    def lab(m, x, z, t, size=10, dx=6, dy=-6, col="#222"):
        px, pz = m.P(x, z)
        A('<text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s" stroke="#fff" stroke-width="3" paint-order="stroke">%s</text>' % (px + dx, pz + dy, size, col, esc(t)))

    # --- hodag
    def hodag(m, s):
        cx, cz = HODAG["center"]; px, pz = m.P(cx, cz)
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#c6b98a" stroke="#8a7a45" stroke-width="2"/>' % (px, pz, HODAG["rx"] * s, HODAG["rz"] * s))
        for p in HODAG["pools"]:
            a, b = m.P(p["x"], p["z"]); A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6f98a6" stroke="#47707e"/>' % (a, b, p["r"] * s))
        for lg in HODAG["logs"]:
            a, b = m.P(lg["x"], lg["z"])
            A('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#7a5a33" stroke="#4d3920" transform="rotate(%d %.1f %.1f)"/>' % (a - lg["len"] * s / 2, b - 0.6 * s, lg["len"] * s, 1.2 * s, lg["yaw"], a, b))
        for (x, z) in HODAG["stumps"]:
            a, b = m.P(x, z); A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#a68a5b" stroke="#5c4526"/>' % (a, b, 0.55 * s))
        for e in HODAG["entrances"]:
            a, b = m.P(e["x"], e["z"]); A('<circle cx="%.1f" cy="%.1f" r="5" fill="#2f9e5f" stroke="#fff"/>' % (a, b)); lab(m, e["x"], e["z"], e["name"], 10, 8, 4)
        a, b = m.P(*HODAG["lair"]); A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#c0392b" stroke="#fff"/>' % (a, b - 9, a + 9, b + 7, a - 9, b + 7)); lab(m, HODAG["lair"][0], HODAG["lair"][1], "Tana", 11, 12, 4)
        a, b = m.P(*HODAG["trap"]["lever"]); A('<rect x="%.1f" y="%.1f" width="10" height="10" fill="#7d5ba6" stroke="#fff"/>' % (a - 5, b - 5)); lab(m, HODAG["trap"]["lever"][0], HODAG["trap"]["lever"][1], "Belvedere / leva trappola", 10, 10, 4)
        a, b = m.P(*HODAG["trap"]["drop"]); A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#7d5ba6" stroke-width="2" stroke-dasharray="4 3"/>' % (a, b, 4 * s)); lab(m, HODAG["trap"]["drop"][0], HODAG["trap"]["drop"][1], "Punto di caduta", 10, 8, -8)
    panel("1. Cut Clearing: hodag (radura 76 x 60 m, 26 ceppi, 6 tronchi, 3 pozze)", 20, 100, 710, 560, HODAG["center"][0] + 15, HODAG["center"][1], 130, hodag)

    # --- kappa
    def kappa(m, s):
        cx, cz = FORD["center"]
        A('<polyline points="%s" fill="none" stroke="#5e97bd" stroke-width="%.1f" stroke-linecap="round"/>' % (m.pts([(-10, 400), (-5, 380), (5, 365), (22, 350), (35, 330), (45, 310), (55, 290)]), 22 * s))
        px, pz = m.P(FORD["wrestle_bar"]["x"], FORD["wrestle_bar"]["z"])
        A('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#cfc6a3" stroke="#8a7a45" transform="rotate(%d %.1f %.1f)"/>' % (px - 7 * s, pz - 3 * s, 14 * s, 6 * s, FORD["wrestle_bar"]["yaw"], px, pz))
        for nm, (x, z), col in (("Punto dell'inchino", FORD["bow_spot"], "#d9a21b"), ("Kappa", FORD["kappa_spot"], "#c0392b"), ("Sasso delle offerte", FORD["offering_ledge"], "#4aa3a2"), ("Palo BOW FIRST", FORD["post"], "#3c6fb0")):
            a, b = m.P(x, z); A('<circle cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (a, b, col)); lab(m, x, z, nm, 11, 11, 4)
        lab(m, 28, 346, "barra di ghiaia 14x6 m, 0,4 m", 10, 0, 28)
        lab(m, -4, 372, "pozza 1,3 m", 10, 0, 0)
        lab(m, 45, 318, "pozza 1,3 m", 10, 0, 0)
        a, b = m.P(45, 372); A('<rect x="%.1f" y="%.1f" width="12" height="12" rx="2" fill="#2f9e5f" stroke="#fff"/>' % (a - 6, b - 6)); lab(m, 45, 372, "Fuoco del mandriano (R2)", 11, 12, 4)
        A('<path d="M%.1f %.1f L%.1f %.1f" stroke="#666" stroke-dasharray="4 3"/>' % (*m.P(-14, 345), *m.P(-14, 345)))
    panel("2. The Ford: kappa (guado largo 22 m)", 770, 100, 710, 560, 20, 350, 90, kappa)

    # --- hollow
    def hollow(m, s):
        ha = HOLLOW_ARENA
        A('<rect x="0" y="0" width="1500" height="2000" fill="#e6e1c9"/>')
        cx, cz = LAKE["c"]
        px, pz = m.P(cx, cz)
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#9fc3cf"/>' % (px, pz, LAKE["a"] * s, LAKE["b"] * s))
        b = ha["basin"]; px, pz = m.P(b["x"], b["z"])
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#7da9bd"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#4f7f9c"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1d3b5c"/>' % (px, pz, b["r_shelf"] * s, px, pz, b["r_slope"] * s, px, pz, b["r_deep"] * s))
        t = ha["thin_flats"]; px, pz = m.P(t["x"], t["z"])
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#b8d6dd" stroke="#6aa0b0" stroke-dasharray="3 3"/>' % (px, pz, t["rx"] * s, t["rz"] * s))
        lab(m, t["x"] - 40, t["z"] + 4, "acque basse (thin flats)", 11, 0, 0, "#1d3b5c")
        lab(m, b["x"] - 30, b["z"] + 38, "bacino 2,6 m", 12, 0, 0, "#17324a")
        lab(m, b["x"] + 60, b["z"] + 115, "scarpata", 11, 0, 0, "#17324a")
        px, pz = m.P(*ha["center"])
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="#6a3d9a" stroke-width="2" stroke-dasharray="7 4"/>' % (px, pz, ha["rx"] * s, ha["rz"] * s))
        for i in ha["islands"]:
            a, c = m.P(i["x"], i["z"]); A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6aa84f" stroke="#2f6b2f"/>' % (a, c, i["r"] * s)); lab(m, i["x"], i["z"], i["id"], 10, -7, 4, "#0b2a0b")
        for y in ha["yellow_reeds"]:
            a, c = m.P(y["x"], y["z"]); A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e8d44d" fill-opacity="0.7" stroke="#b39b00"/>' % (a, c, y["r"] * s)); lab(m, y["x"], y["z"], y["id"], 9, -6, 3, "#5a4a00")
        for w in ha["wrecks"]:
            a, c = m.P(w["x"], w["z"]); A('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#5b4326" stroke="#fff" transform="rotate(%d %.1f %.1f)"/>' % (a - w["len"] * s / 2, c - w["wid"] * s / 2, w["len"] * s, w["wid"] * s, w["yaw"], a, c)); lab(m, w["x"], w["z"], w["id"], 9, 8, -4)
        for q in ha["mooring_posts"]:
            a, c = m.P(q["x"], q["z"]); A('<circle cx="%.1f" cy="%.1f" r="3.4" fill="#d9a21b" stroke="#222"/>' % (a, c)); lab(m, q["x"], q["z"], q["id"], 9, 5, -3)
        bb = ha["binding_bank"]; a, c = m.P(bb["x"], bb["z"]); A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#cfc6a3" stroke="#8a7a45" stroke-width="2"/>' % (a, c, bb["rx"] * s, bb["rz"] * s)); lab(m, bb["x"], bb["z"], "Banco di approdo / Bone Shrine", 11, 24, -2)
        sb = ha["safe_bank"]; a, c = m.P(sb["x"], sb["z"]); A('<rect x="%.1f" y="%.1f" width="13" height="13" rx="2" fill="#2f9e5f" stroke="#fff"/>' % (a - 6.5, c - 6.5)); lab(m, sb["x"], sb["z"], "Pim's Perch + sosta R3", 11, 12, 4)
        a, c = m.P(*BASIN); A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#c0392b" stroke="#fff"/>' % (a, c - 9, a + 9, c + 7, a - 9, c + 7))
        lab(m, BASIN[0], BASIN[1], "Tana di Tarantasio", 11, 12, 4, "#fff")
        for ac in ha["access"]:
            a, c = m.P(ac["x"], ac["z"]); A('<circle cx="%.1f" cy="%.1f" r="5" fill="#fff" stroke="#2f9e5f" stroke-width="2.5"/>' % (a, c)); lab(m, ac["x"], ac["z"], "Accesso: " + ac["name"], 10, 8, 4)
        for g in ha["sluice"]["gates"]:
            a, c = m.P(*g); A('<rect x="%.1f" y="%.1f" width="9" height="9" fill="#7d5ba6" stroke="#fff"/>' % (a - 4.5, c - 4.5)); lab(m, g[0], g[1], "paratia (opz. B)", 9, 8, 4, "#4b2f75")
        pts = [(150, 190), (150, 160), (150, 128)]
        A('<polyline points="%s" fill="none" stroke="#3b2a17" stroke-width="%.1f" stroke-dasharray="3 1.5"/>' % (m.pts(pts), 3 * s))
        A('<polyline points="%s" fill="none" stroke="#7a5a33" stroke-width="%.1f"/>' % (m.pts(PATHS["shore_road"]["pts"]), 6 * s))
    panel("3. The Sink: Tarantasio (ellisse 340 x 280 m; bacino profondo 110 m)", 20, 730, 1460, 1000, 60, 40, 470, hollow)
    A('</svg>')
    open(out_path, "w", encoding="utf-8").write("\n".join(o))

# --------------------------------------------------------------- percorso critico
def poly_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))

def critical_path():
    P = PATHS
    def pid(i):
        return next(p for p in POIS if p["id"] == i)
    legs = [
        ("Road Gate al Landing (arrivo nella nebbia)", [(-140, 590)] + P["archive_road"]["pts"][1:]),
        ("Landing alle tracce dell'hodag (passerella)", [(-195, 72)] + P["cutwoods_boardwalk"]["pts"] + [(-425, -178)]),
        ("Ritorno al fuoco R1 (salvataggio)", [(-425, -178)] + P["cutwoods_boardwalk"]["pts"][::-1] + [(-210, 93)]),
        ("Landing all'uomo selvatico (Boundary Oak e radura)", [(-210, 93)] + P["woods_path"]["pts"]),
        ("Sentiero del cervo, dalla radura al guado", P["deer_trail"]["pts"]),
        ("Guado al santuario e a Pim's Perch", FORD_ROUTE + [(145, 190), (145, 175)]),
        ("Santuario al Landing (lettera e racconto di Gran)", [(145, 175)] + P["shore_road"]["pts"][5:0:-1] + [(-215, 118), (-225, 105)]),
        ("Landing al lago: boss e approdo", [(-225, 105), (-215, 118)] + P["shore_road"]["pts"][1:6] + [(150, 160), (150, 128)]),
    ]
    out = []
    for name, pts in legs:
        out.append(dict(name=name, pts=[list(p) for p in pts], length_m=int(round(poly_len(pts)))))
    return out

# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--no-r16", action="store_true", help="non scrive il file R16 (4,7 MB)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    X, Z, h = build_height()
    crit = critical_path()
    pois = []
    for p in POIS:
        q = dict(p)
        q["y"] = CREST if p["id"] == "S02" else round(sample_height(h, p["x"], p["z"]), 2)
        pois.append(q)
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="6 x 6", vertex_spacing=1.0, height_range=[H_MIN, H_MAX],
                     r16_file="stillmere_height.r16", r16_format="uint16 little-endian, righe da nord (z=-768) a sud, colonne da ovest (x=-768) a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)",
                     import_position=[-HALF, 0, -HALF], water_level_y=WATER_Y),
        lake=LAKE, hollow=HOLLOW, slice_polygon=[list(p) for p in SLICE_POLY],
        paths={k: dict(kind=v["kind"], slice=v["slice"], length_m=int(round(poly_len(v["pts"]))), pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        stream=dict(name="The Slow", pts=[list(p) for p in STREAM]),
        inkwells=[dict(id=q["id"], creature=c, x=q["x"], y=q["y"], z=q["z"], r=q["r"],
                       states=dict(alive="inchiostro nero che si muove piano, filo nero verso la tana (D-042)", quiet="dopo il binding: inchiostro fermo, nessun movimento, la creatura e nella pagina"))
                  for q, c in [(q, {"S06i": "hodag", "S08f": "kappa", "S10i": "tarantasio"}[q["id"]]) for q in pois if q["kind"] == "inkwell"]],
        pois=pois, arenas=dict(hodag=HODAG, kappa=FORD, tarantasio=HOLLOW_ARENA), critical_path=crit,
        critical_path_total_m=sum(c["length_m"] for c in crit),
        no_cliffs=[[SHRINE[0], SHRINE[1] + 2, 22]],  # ripiani costruiti: muri, non roccia
    )
    with open(os.path.join(a.out, "stillmere_layout.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "stillmere_levels.json"), "w", encoding="utf-8") as f:
        pieces = (built := level_pieces()) + (crafts := village_crafts(h, built)) + (spots_ := places(h, built + crafts)) + scenery_pieces(h, built + crafts + spots_) + road_verge(h, built + crafts + spots_)
        extra_still.apply(pieces, lambda x, z: sample_height(h, x, z), doors)
        tavola_villaggio.apply(pieces)
        json.dump(dict(bridge=dict(a=list(BRIDGE_A), b=list(BRIDGE_B), deck_y=CREST), pieces=pieces), f, indent=1)
    svg_map(h, os.path.join(a.out, "stillmere_map.svg"), data)
    svg_arenas(os.path.join(a.out, "stillmere_arenas.svg"))
    prev = ((h - H_MIN) / (H_MAX - H_MIN) * 255).astype(np.uint8)
    Image.fromarray(prev).resize((512, 512), Image.BILINEAR).save(os.path.join(a.out, "stillmere_height_preview.png"))
    if not a.no_r16:
        to_r16(h).tofile(os.path.join(a.out, "stillmere_height.r16"))
    print("ok: %d POI, percorso critico %d m, h min %.2f max %.2f" % (len(pois), data["critical_path_total_m"], h.min(), h.max()))

if __name__ == "__main__":
    main()
