#!/usr/bin/env python3
"""Cedar Deep: fonte unica del layout (capitolo 5, "Il guardiano dei cedri").

Da questo file escono, sempre coerenti tra loro:
  - cedar_deep_layout.json        POI, percorsi, fiume, arene, sorgenti (metri, schema Godot)
  - cedar_deep_map.svg            mappa del livello con legenda
  - cedar_deep_arenas.svg         le tre aree di gioco in dettaglio
  - cedar_deep_height.r16         heightmap grezza (uint16 little-endian, 1024 x 1024)
  - cedar_deep_height_preview.png anteprima 512 px

Uso:  python3 gen_layout.py [--install] [--out DIR] [--no-r16]

Coordinate identiche a Godot: X est, Z sud (-Z = nord), Y su, 1 unita = 1 m, origine al
centro del terreno. Il documento di design e cedar-deep-level-design.md.
Dipende solo da numpy e Pillow. Stessa struttura di design/levels/stillmere/gen_layout.py.
"""
import argparse
import base64
import io
import json
import math
import os
import shutil

import numpy as np
from PIL import Image

import gen_floor as floor
import gen_hollow
import gen_props as props
import gen_stream
import gen_water
import gen_sawmill as sawmill
import gen_gorge as gorge
import gen_village as village

N = 1024                     # campioni per lato = metri (vertex_spacing 1.0, 4 x 4 regioni da 256)
HALF = N // 2
H_MIN, H_MAX = -4.0, 180.0   # intervallo di altezze dell'R16
SEED = 20261221
WALK_SPEED = 4.5             # m/s, da stillmere-level-design 5.1 (da misurare)

# ------------------------------------------------------------------ geometria
GREAT_CEDARS = dict(c=(-20.0, -300.0), r=150.0, floor=84.0)   # plateau del guardiano
TIMBER_YARD = dict(c=(-22.0, 394.0), r=50.0)
LESHY_LOOP = dict(c=(-190.0, 250.0), r=120.0)

RIVER = [(-30, -330), (-55, -210), *gorge.COURSE, (60, 180), (90, 280), (120, 380), (140, 500)]


def winding(pts, seed, reach=3.2, step=9.0):
    """Un sentiero di bosco non corre dritto: passa per gli stessi punti ma ondeggia tra l'uno e
    l'altro, al piu di `reach` metri."""
    rng = np.random.default_rng(seed)
    out = [tuple(pts[0])]
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        long = math.hypot(x1 - x0, z1 - z0)
        n = max(1, int(round(long / step)))
        side = rng.choice([-1, 1]) * min(reach, long * 0.06)
        waves, phase = rng.uniform(1.2, 2.2), rng.uniform(-0.4, 0.4)
        for i in range(1, n):
            t = i / n
            off = side * math.sin(math.pi * t) ** 0.7 * math.sin(math.pi * waves * t + phase)
            out.append((round(x0 + t * (x1 - x0) - off * (z1 - z0) / long, 2), round(z0 + t * (z1 - z0) + off * (x1 - x0) / long, 2)))
        out.append((x1, z1))
    return out


def ring(c, r, n=32):
    """Il giro del leshy: tondo e un po' storto, si chiude su se stesso."""
    out = []
    for i in range(n):
        a = i * 2 * math.pi / n + 0.35
        rr = r + 3.0 * math.sin(3 * a + 0.6) + 1.8 * math.sin(7 * a + 2.0) - 3.0
        out.append((round(c[0] + rr * math.cos(a), 2), round(c[1] + rr * math.sin(a), 2)))
    return out + [out[0]]


# kind: road | trail | tracking | loop | rope | slide | return
PATHS = {
    "road_gate_refuge": dict(kind="road", pts=[(-100, 470), (-122, 456), (-150, 440)]),
    "road_refuge_yard": dict(kind="road", pts=[(-150, 440), (-124, 436), (-92, 438), (-60, 434), *village.ROAD[:village.HUB + 1]]),
    "yard_to_loop": dict(kind="road", pts=[*village.ROAD[village.HUB:], *winding([(-84, 332), (-110, 310), (-150, 280), (-175, 262)], 47, 2.2)]),
    "leshy_loop": dict(kind="loop", pts=ring(LESHY_LOOP["c"], LESHY_LOOP["r"])),
    "loop_to_glen": dict(kind="trail", pts=winding([(-90, 215), (-130, 175), (-190, 150), (-250, 185), (-290, 210)], 41)),
    "glen_to_camp": dict(kind="trail", pts=winding([(-290, 210), (-240, 170), (-190, 140), (-130, 130), (-60, 120)], 43)),
    "camp_to_watch": dict(kind="trail", pts=[(-60, 120), *gorge.RIM_PATH, gorge.LOG_BRIDGE["b"], (28, 22), (60, -35), (85, -95)]),
    "log_bridge": dict(kind="rope", pts=[gorge.LOG_BRIDGE["a"], gorge.LOG_BRIDGE["b"]]),
    "rope_bridge_2": dict(kind="rope", pts=[(72, -58), (86, -80)]),
    "watch_to_hollow": dict(kind="trail", pts=[(85, -95), (90.5, -110), (90.5, -124), (84.5, -138), (75, -150), (50, -190), (30, -205)]),
    "dark_approach": dict(kind="trail", pts=[(30, -205), (10, -235), (-5, -265), (-20, -300)]),
    "pact_return": dict(kind="return", pts=[(-20, -300), (-45, -200), (-60, -80), *gorge.RETURN_PATH, (38, 97), (48, 135), (45, 170), (35, 183), (34.5, 190), (30, 200), (40, 290), (6, 336), (-8, 341), (-20, 352), (-33, 358), *reversed(village.ROAD[village.HUB:village.NORTH + 1])]),
    "log_slide": dict(kind="slide", pts=[(-60, 120), (-55, 200), (-50, 290), (-47, 358)]),
    "basajaun_trail": dict(kind="tracking", pts=[(30, 200), (34.5, 190), (36, 176), (56.5, 177), (60, 185.5), (63.8, 188), (68.8, 186.8), (76, 186), (130, 190), (230, 160), (330, 100)]),
    "curupira_trail": dict(kind="tracking", pts=[(-290, 210), (-340, 130), (-345, 40)]),
    "fox_trail": dict(kind="tracking", pts=[(-60, -80), (-170, -110), (-300, -125), (-385, -125)]),
    "mapinguari_trail": dict(kind="tracking", pts=[(120, 380), (210, 340), (290, 300)]),
    "moss_trail": dict(kind="trail", pts=[(-53, 432), (-52, 440), (-49, 447), (-47, 453)]),
}

# percorso critico: ogni tratto e una scena del capitolo (via PATTO; la via FORZA aggiunge i sette fuochi)
LEGS = [
    ("1", "Road Gate al Refuge (A1) e al Timber Yard (5.1)", ["road_gate_refuge", "road_refuge_yard"]),
    ("2", "Timber Yard al labirinto del leshy (A2 la tempesta, 5.2)", ["yard_to_loop"]),
    ("3", "Dal labirinto alla Squonk Glen (5.3)", ["loop_to_glen"]),
    ("4", "Dalla Glen al campo dei vecchi boscaioli (5.4)", ["glen_to_camp"]),
    ("5", "Dal campo alla Watch Ridge (5.5)", ["camp_to_watch"]),
    ("6", "Dalla cresta al Hunter's Hollow e ai Great Cedars (5.6)", ["watch_to_hollow", "dark_approach"]),
    ("7", "Via PATTO: ritorno al Timber Yard (5.7) e di nuovo ai cedri (5.8)", ["pact_return"]),
]


def poi(id, name, zone, phase, kind, x, z, r=8, quests=(), dialogue=(), lore=(), note=""):
    return dict(id=id, name=name, zone=zone, phase=phase, kind=kind, x=x, z=z, r=r,
                quests=list(quests), dialogue=list(dialogue), lore=list(lore), note=note)


# kind: entry | quest | lore | rest | creature | vista | item | shortcut | barrier | inkwell | reserved
# phase: L = nel capitolo 5 (terra giocabile), F = riservato / resto del gioco
POIS = [
    poi("C01", "Road Gate", "Approach", "L", "entry", -100, 470, 10, note="Ingresso della terra: la strada sale dal passo nella foresta bassa"),
    poi("C02a", "The Refuge", "The Refuge", "L", "rest", -150, 440, 14, ["M-05"], ["a1_refuge", "c5_rest"], note="Rifugio e punto di riposo R1 (A1 e 5.10). Tessel, il margine"),
    poi("C02b", "Refuge Cistern Notes", "The Refuge", "L", "lore", -175, 455, 5, lore=["Margin notes"], note="Appunti sul muro del rifugio, facoltativi"),
    poi("C03a", "Timber Yard", "Timber Yard", "L", "quest", -28, 390, 40, ["M-05"], ["c5_lord_fell"], ["Fell's tally"], "Il cantiere, tronchi larghi come case. Hub di 5.1 e di 5.7"),
    poi("C03b", "Lord Fell's Table", "Timber Yard", "L", "quest", -23, 398, 8, ["M-05"], ["c5_lord_fell", "c5_yard_reading"], note="Dove il signore conta e dove il giocatore legge ad alta voce (5.7)"),
    poi("C03c", "Yard Fire (R4)", "Timber Yard", "L", "rest", -24.6, 411.6, 6, ["M-05"], note="Riposo del cantiere; viaggio rapido con R1, R2, R3"),
    poi("C03d", "Felled Cedar Row", "Timber Yard", "L", "vista", -5, 350, 10, note="File di cedri abbattuti: scala di cio che e in gioco"),
    poi("C03e", "Fell's Ledger Post", "Timber Yard", "L", "lore", -35, 402, 5, lore=["Fell's tally"], note="Conti dei morti e dei tronchi"),
    poi("C04a", "Storm Road", "Lower Forest", "L", "quest", -105, 312, 18, [], ["a2_storm"], note="Tratto della tempesta (A2): pioggia che indebolisce Wren, senza scontro. Lontano dai picchi"),
    poi("C04b", "Woodcutter's Wife Hut", "Lower Forest", "L", "quest", -165, 285, 8, ["S-BO2"], ["c5_leshy_wife"], note="La moglie del boscaiolo: pane e sale, cappotto rovesciato"),
    poi("C04c", "Bread-and-Salt Stump", "Lower Forest", "L", "quest", -190, 250, 7, ["S-BO2"], ["c5_leshy"], ["Leshy offering"], "Ceppo dell'offerta, al centro del labirinto; il leshy appare qui"),
    poi("C04d", "Loop Clue 1: Axe Blaze", "Lower Forest", "L", "item", -83, 262, 5, note="Indizio del labirinto 1: un segno d'ascia, sempre sullo stesso albero"),
    poi("C04e", "Loop Clue 2: Backwards Coat", "Lower Forest", "L", "item", -131, 330, 5, note="Indizio 2: un cappotto rovesciato appeso a un ramo"),
    poi("C04f", "Loop Clue 3: Moss Beard", "Lower Forest", "L", "item", -243, 316, 5, note="Indizio 3: muschio che cresce al contrario"),
    poi("C04g", "Loop Clue 4: No Shadow Stump", "Lower Forest", "L", "item", -295, 250, 5, note="Indizio 4: un ceppo senza ombra"),
    poi("C04h", "Loop Clue 5: Echo Calls", "Lower Forest", "L", "item", -243, 184, 5, note="Indizio 5: le voci dei boscaioli, da lontano"),
    poi("C04i", "Loop Clue 6: Salt Crust", "Lower Forest", "L", "item", -131, 170, 5, note="Indizio 6: sale sul ceppo di una vecchia offerta"),
    poi("C04j", "Loop Exit (Opened)", "Lower Forest", "L", "shortcut", -250, 185, 8, ["S-BO2"], note="Uscita verso la Squonk Glen: si apre dopo l'offerta o il cappotto rovesciato"),
    poi("C05a", "Squonk Glen", "Squonk Glen", "L", "quest", -290, 210, 14, ["S-BO1"], ["c5_squonk"], ["Tears in the sack"], "Radura del squonk: non si cattura, si scioglie in lacrime (5.3)"),
    poi("C05b", "Hunter's Sack Stone", "Squonk Glen", "L", "item", -272, 226, 5, ["S-BO1"], note="Il cacciatore e il sacco; la pagina resta quasi vuota"),
    poi("C06a", "Old Cutters' Camp", "Old Cutters' Camp", "L", "quest", -60, 120, 16, ["M-05"], ["c5_old_cutters"], ["Cutters' songs"], "Campo dei vecchi boscaioli: primo Annotate su un Warden (5.4)"),
    poi("C06b", "Camp Fire (R2)", "Old Cutters' Camp", "L", "rest", -78, 112, 6, ["M-05"], note="Riposo R2; punto di partenza della scorciatoia del log slide"),
    poi("C06c", "Cutters' Spring", "Old Cutters' Camp", "L", "lore", -40, 150, 6, lore=["Cutters' songs"], note="Sorgente del campo, facoltativa"),
    poi("C11d", "Notched Stump Clearing", "Road", "L", "lore", -46, 458, 11, lore=["Tre tacche parallele: il ceppo e' delle donne del muschio"], note="Radura dei ceppi (concept 213): rifugio del piccolo popolo del muschio fuori dalla strada; facoltativa"),
    poi("C06d", "Log Slide Top", "Old Cutters' Camp", "L", "shortcut", -60, 135, 7, note="Scivolo per i tronchi: discesa a senso unico verso il Timber Yard (si apre dall'alto)"),
    poi("C07a", "Cedar Trunk Bridge", "Watchman's Path", "L", "shortcut", 1, 53, 8, note="Cedro caduto e spianato sopra la gola del Cedar Run; il ponte di corda passa 6 m piu in alto"),
    poi("C07b", "Climbing Rope Marker", "Watchman's Path", "L", "vista", 35, 15, 7, note="Superfice segnata da arrampicare (solo qui il mondo la marca)"),
    poi("C07c", "Young Cutter's Warning", "Watchman's Path", "L", "quest", 50, -20, 7, ["M-05"], ["c5_sasabonsam_warning"], note="Il giovane boscaiolo: 'guarda sempre in su'"),
    poi("C07d", "Rope Bridge 2", "Watchman's Path", "L", "shortcut", 79, -69, 8, note="Secondo ponte, sull'arena: uscita alta per il giocatore"),
    poi("C07e", "Watch Ridge (Sasabonsam arena)", "Watch Ridge", "L", "creature", 85, -95, 45, ["M-05"], ["c5_sasabonsam_after"], note="Arena del sasabonsam: cedri enormi, piattaforme, ganci. [da allineare: redazione]"),
    poi("C07f", "Hanging Low Branch", "Watch Ridge", "L", "item", 100, -90, 6, note="Ramo basso dove il sasabonsam pende dai ganci a fine scontro"),
    poi("C08a", "Hunter's Hollow (R3)", "Hunter's Hollow", "L", "rest", 30, -205, 10, ["M-05"], note="Riposo R3 dopo il picco di 5.5 e prima del guardiano"),
    poi("C08b", "Seven Fires Far View", "Dark Approach", "L", "vista", 8, -240, 8, note="Da qui si vedono i sette fuochi da lontano e il suono si ritira (I-10)"),
    poi("C08c", "Axe Line", "Dark Approach", "L", "barrier", -12, -278, 8, lore=["Boundary of the cedars"], note="Linea d'ascia: soglia del sacro bosco, il suono cala negli ultimi 80 m"),
    poi("C09a", "The Keeper's Place (Humbaba)", "Great Cedars", "L", "creature", -20, -300, 150, ["M-05"], ["c5_humbaba"], note="Arena di Humbaba: prova e patto o i sette fuochi"),
    poi("C09b", "Great Cedar Inkwell", "Great Cedars", "L", "inkwell", -30, -322, 14, lore=["Black pool under the cedar roots"], note="Sorgente maggiore sotto le radici del grande cedro (D-042): luogo di 5.6 e 5.8. Non ricarica"),
    poi("C09c", "Seventh Splendour Stone", "Great Cedars", "L", "lore", 25, -330, 6, note="Pietra con sette segni: i sette splendori"),
    poi("C10a", "Cedar Run Ford", "Cedar Run", "L", "shortcut", -6, 19, 6, note="Guado a pietre sul Cedar Run lungo il ritorno"),
    poi("C10b", "Inkwell: Road Pool", "Lower Forest", "L", "inkwell", -135, 345, 7, lore=["Black pool by the road"], note="Sorgente minore lungo la strada: landmark (I-14, I-28), si legge una riga, niente ricarica"),
    poi("C10c", "Inkwell: Cutters' Pool", "Old Cutters' Camp", "L", "inkwell", -20, 165, 7, lore=["Black pool by the camp"], note="Sorgente minore al campo: landmark"),
    poi("C10d", "Inkwell: Ridge Pool", "Watchman's Path", "L", "inkwell", 40, 5, 7, lore=["Black pool on the ridge"], note="Sorgente minore sulla salita: landmark verso la cresta"),
    poi("C10e", "Fallen Giant Cedar", "Cedar Run", "L", "vista", -52, -160, 9, note="Un cedro caduto da solo, largo come una casa: landmark sul ritorno"),
    poi("C10f", "Eleven Cairns", "Cedar Run", "L", "lore", -58, -100, 8, ["M-05"], ["c5_lord_fell"], ["Eleven dead woodcutters"], "Undici cumuli di sassi dove sono morti i boscaioli: tutti ai grandi cedri, non al margine (risposta alla domanda di 5.1)"),
    poi("C11a", "Fox Pearl Shrine", "West Woods", "L", "lore", -385, -125, 9, ["S-BO3"], note="Altare della volpe a nove code (S-BO3): facoltativo, sulla pista della volpe"),
    poi("C11b", "Basajaun's Shelter", "East Pasture", "L", "lore", 330, 100, 10, note="Rifugio del basajaun che avvisa della tempesta; facoltativo"),
    poi("C11c", "Curupira's Hollow", "West Woods", "L", "lore", -345, 40, 9, note="Tana del curupira che imita le voci; facoltativa"),
    poi("F01", "Mapinguari Marsh", "South East", "F", "reserved", 290, 300, 35, note="Il mapinguari, ostile: riservato"),
    poi("F02", "Fox Court", "West Woods", "F", "reserved", -390, -150, 30, note="Corte della volpe: riservato"),
    poi("F03", "Eight Vales Pass", "North Pass", "F", "reserved", 300, -380, 40, note="Passo verso gli altri paesi: riservato"),
]

# ----------------------------------------------------------------------- arene
SEVEN_FIRES = []
for _i in range(7):
    _a = math.radians(-90 + _i * 360 / 7)
    SEVEN_FIRES.append(dict(id="F%d" % (_i + 1), x=round(GREAT_CEDARS["c"][0] + 70 * math.cos(_a), 1),
                            z=round(GREAT_CEDARS["c"][1] + 70 * math.sin(_a), 1), r=16))

# Il ceppo di pane e sale, al centro dell'anello (gli indizi stanno in leshy_clues.gd).
LESHY_OBJECTS = [dict(k="forest_offering_stump", x=-190.0, z=250.0, yaw=38, zone="leshy")]

LOOP_CLUES = [dict(id=p["id"], x=p["x"], z=p["z"]) for p in POIS if p["id"].startswith("C04") and p["id"] not in ("C04a", "C04b", "C04c", "C04j")]

WATCH_RIDGE = dict(
    id="sasabonsam", center=(85, -95), rx=55, rz=45,
    note="Cresta con cinque cedri giganti (tronco 3,5 m di raggio). Il sasabonsam sta in alto, pende dai ganci a fine scontro",
    cedars=[dict(id="T%d" % (i + 1), x=x, z=z, trunk_r=3.5, platform_y=12) for i, (x, z) in enumerate(
        [(60, -80), (95, -70), (115, -105), (80, -120), (50, -108)])],
    rope_bridges=[dict(a="T1", b="T2"), dict(a="T2", b="T3"), dict(a="T3", b="T4"), dict(a="T4", b="T5")],
    hook_anchors=[dict(x=70, z=-100), dict(x=100, z=-85), dict(x=88, z=-115)],
    cover=[dict(x=72, z=-76, len=9, yaw=30), dict(x=105, z=-95, len=8, yaw=-40), dict(x=65, z=-115, len=7, yaw=75)],
    entrances=[dict(name="S (sentiero)", x=60, z=-35), dict(name="E ponte di corda 2", x=79, z=-69), dict(name="N (verso Hunter's Hollow)", x=75, z=-150)],
)

GREAT_CEDAR_ARENA = dict(
    id="humbaba", center=GREAT_CEDARS["c"], r=GREAT_CEDARS["r"], floor_y=GREAT_CEDARS["floor"],
    note="Plateau del guardiano: la prova si fa alla linea d'ascia, la via FORZA gira sui sette fuochi",
    great_cedar=dict(x=-30, z=-322, trunk_r=7.0),
    keeper_spot=(-20, -300), axe_line=dict(x=-12, z=-278, len=30),
    fires=SEVEN_FIRES,
    approach=dict(note="Avvicinamento di circa 220 m dal Hunter's Hollow: i sette fuochi si vedono da lontano, il sonoro cala negli ultimi 80 m (I-10)"),
    micro_rest_s=20,
)

LESHY_ARENA = dict(
    id="leshy", center=LESHY_LOOP["c"], r=LESHY_LOOP["r"],
    note="Anello di bosco fitto: nessuno scontro. Un indizio nuovo ogni 90 secondi di giro; l'uscita si apre con l'offerta o con il cappotto rovesciato",
    ring_length_m=int(round(2 * math.pi * LESHY_LOOP["r"])), clue_interval_s=90,
    clues=LOOP_CLUES, offering_stump=(-190, 250), exit=(-250, 185), entry=(-175, 262),
)

INKWELLS = [dict(id="C09b", scale="major", note="Grande cedro: 5.6 e 5.8"),
            dict(id="C10b", scale="minor", note="Landmark sulla strada"),
            dict(id="C10c", scale="minor", note="Landmark al campo"),
            dict(id="C10d", scale="minor", note="Landmark sulla salita")]


# ------------------------------------------------------------ geometria base

def moss_clearing():
    """Radura dei ceppi: nove ceppi con le tre tacche, porte fra i cedri e stenditoi (coordinate: u a destra, v in fondo, entrando dal sentiero)."""
    cx, cz, fx, fz = -46.0, 458.0, 0.26, 0.97
    def at(u, v): return (round(cx - fz * u + fx * v, 2), round(cz + fx * u + fz * v, 2))
    def put(k, x, z, yaw, s=1.0): return dict(k=k, x=x, z=z, yaw=round(yaw), zone="moss", s=s)
    front = math.degrees(math.atan2(-fx, -fz))   # le tacche guardano chi arriva
    out = []
    for kind, u, v, turn, s in (("big", 0.0, -1.5, 0, 1.0), ("a", -3.6, 1.0, 14, 1.0), ("b", -2.7, 3.9, -18, 1.1), ("c", -4.9, 5.4, 9, 1.0), ("a", -1.3, 7.6, -11, 0.85),
                                ("b", 2.9, 1.5, 21, 0.95), ("c", 3.5, 4.8, -8, 0.9), ("b", 1.5, 6.5, 6, 0.85), ("a", 5.1, 2.3, -22, 0.9)):
        out.append(put("forest_notch_stump_" + kind, *at(u, v), front + turn, s))
    heart = at(0.0, 3.0)
    def facing(x, z): return math.degrees(math.atan2(heart[0] - x, heart[1] - z))
    for u, v, s in ((-7.0, 3.2, 1.0), (6.8, 5.0, 0.9), (0.6, 10.2, 1.1)):
        x, z = at(u, v); yaw = facing(x, z)
        out.append(put("forest_moss_door", x, z, yaw, s))
        back = 3.1
        out.append(put("giant_cedar", round(x - math.sin(math.radians(yaw)) * back, 2), round(z - math.cos(math.radians(yaw)) * back, 2), 0))
    for u, v in ((-6.3, 6.4), (6.0, 7.8), (3.4, 9.6)):
        x, z = at(u, v)
        out.append(put("forest_herb_rack", x, z, facing(x, z)))
    return out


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


def box_blur(a, size):
    """Sfocatura a scatola separabile, solo numpy."""
    k = size // 2
    pad = np.pad(a, k, mode="edge")
    c = np.cumsum(pad, axis=0, dtype=np.float64)
    c = np.vstack([np.zeros((1, c.shape[1])), c])
    a1 = (c[size:] - c[:-size]) / size
    c = np.cumsum(a1, axis=1)
    c = np.hstack([np.zeros((c.shape[0], 1)), c])
    return ((c[:, size:] - c[:, :-size]) / size).astype(np.float32)


def build_height():
    ax = np.arange(N, dtype=np.float32) - HALF
    X, Z = np.meshgrid(ax, ax)
    big, mid, fine = fbm(SEED, 160, 3), fbm(SEED + 5, 40, 3), fbm(SEED + 11, 9, 2)
    # valle che sale da sud (z +) a nord (z -): 8 m all'ingresso, circa 80 m al plateau
    climb = smoothstep(480, -330, Z)
    h = 8 + 74 * climb
    # il valle serpeggia: pareti laterali che salgono con la distanza dall'asse
    axis = 20 * np.sin(Z / 130.0) - 25 * climb
    wall = smoothstep(150, 430, np.abs(X - axis))
    h += wall * (38 + 34 * climb)
    h += 5.5 * big + 2.2 * mid + 0.5 * fine
    # cresta di bordo
    edge = np.maximum(np.abs(X), np.abs(Z))
    h += 30 * smoothstep(480, 512, edge)
    # cresta della Watch Ridge: dorsale lungo il sentiero
    dr = dist_to_polyline(X, Z, PATHS["camp_to_watch"]["pts"] + PATHS["watch_to_hollow"]["pts"][1:])
    h += 16 * np.exp(-(dr / 40.0) ** 2)
    # plateau dei Great Cedars: catino con piano
    gc = GREAT_CEDARS
    dg = np.hypot(X - gc["c"][0], Z - gc["c"][1])
    w = smoothstep(gc["r"] + 40, gc["r"] * 0.55, dg)
    h = h * (1 - w) + (gc["floor"] + 1.2 * big) * w
    # cantiere: piano
    ty = TIMBER_YARD
    dy = np.hypot(X - ty["c"][0], Z - ty["c"][1])
    w = smoothstep(ty["r"] + 25, ty["r"] * 0.6, dy)
    yard_h = float(np.mean(h[(dy < 12)])) if (dy < 12).any() else 14.0
    h = h * (1 - w) + yard_h * w
    # campo dei boscaioli e rifugio: terrazzi
    for (cx, cz, r) in [(-60, 120, 30), (-150, 440, 28), (30, -205, 22), (-290, 210, 24)]:
        dd = np.hypot(X - cx, Z - cz)
        w = smoothstep(r + 18, r * 0.6, dd)
        local = float(h[int(cz + HALF), int(cx + HALF)])
        h = h * (1 - w) + local * w
    # sentieri: seguono una versione levigata del terreno (pendenza massima camminabile 40 gradi)
    soft = box_blur(box_blur(h, 21), 21)
    for k, p in PATHS.items():
        if p["kind"] in ("road", "trail", "return", "slide", "loop"):
            dd = dist_to_polyline(X, Z, p["pts"])
            w = smoothstep(9.0, 2.5, dd) * (0.9 if p["kind"] in ("road", "trail", "return") else 0.6)
            h = h * (1 - w) + soft * w
    # fiume Cedar Run: letto che scende sempre, gola al ponte di tronco (concept 01-cedar-ponti)
    h, gorge_info = gorge.carve(X, Z, h, RIVER, HALF)
    # villaggio dei boscaioli al Timber Yard (concept 02-cedar-boscaioli)
    gorge_info["yard_y"] = round(yard_h, 2)
    h = village.shape(X, Z, h, gorge_info["yard_y"])
    h = forest_floor(X, Z, h)
    h = sawmill.shape(X, Z, h)
    h = gen_water.shape(X, Z, h, RIVER)
    # sorgenti: una piccola conca
    for p in POIS:
        if p["kind"] == "inkwell":
            dd = np.hypot(X - p["x"], Z - p["z"])
            h = h - 0.5 * smoothstep(p["r"], p["r"] * 0.3, dd)
    # ripiano sotto la pozza dei boscaioli (C10c): la conca d'inchiostro deve appoggiare in piano
    pool = next(p for p in POIS if p["id"] == "C10c")
    w = smoothstep(20.0, 6.5, np.hypot(X - pool["x"], Z - pool["z"]))
    h = h * (1 - w) + 34.18 * w
    # per ultimo il letto a pozze e salti: legge il terreno finito
    before = h
    h, _ = gen_stream.shape(X, Z, h, RIVER)
    gorge_info["stream"] = gen_stream.dress(before, h, RIVER)
    h = gen_hollow.shape(X, Z, h)
    return X, Z, gorge_info, np.clip(h, H_MIN + 0.01, H_MAX - 0.01).astype(np.float32)


def forest_floor(X, Z, h):
    """Dossi, buche e sponde del sottobosco (gen_floor), lontano da cio che deve restare com'e."""
    to_path = np.full(h.shape, 1e9, dtype=np.float32)
    for p in PATHS.values():
        if p["kind"] in ("road", "trail", "return", "slide", "loop"):
            to_path = np.minimum(to_path, dist_to_polyline(X, Z, p["pts"]))
    # gola e fiume, villaggio e cantiere, bordo della terra
    keep = smoothstep(16, 26, dist_to_polyline(X, Z, RIVER))
    ty = TIMBER_YARD
    keep = keep * smoothstep(ty["r"] + 18, ty["r"] + 34, np.hypot(X - ty["c"][0], Z - ty["c"][1]))
    keep = keep * smoothstep(490, 470, np.maximum(np.abs(X), np.abs(Z)))
    # nelle arene il terreno resta leggibile: solo un terzo del rilievo
    gc, ridge = GREAT_CEDAR_ARENA, WATCH_RIDGE
    keep = keep * (0.35 + 0.65 * smoothstep(80, 125, np.hypot(X - gc["center"][0], Z - gc["center"][1])))
    keep = keep * (0.2 + 0.8 * smoothstep(1.0, 1.5, np.hypot((X - ridge["center"][0]) / ridge["rx"], (Z - ridge["center"][1]) / ridge["rz"])))
    for p in POIS:
        if p["id"] in ("C09a", "C07e", "C03a", "C04a") or p["kind"] == "reserved":
            continue
        dd = np.hypot(X - p["x"], Z - p["z"])
        r = min(p["r"], 14)
        keep = keep * smoothstep(r * 0.75, r + 6, dd)
    for f in SEVEN_FIRES:
        keep = keep * smoothstep(3.5, 8, np.hypot(X - f["x"], Z - f["z"]))
    for t in ridge["cedars"] + [GREAT_CEDAR_ARENA["great_cedar"]]:
        keep = keep * smoothstep(t["trunk_r"] + 1.5, t["trunk_r"] + 6, np.hypot(X - t["x"], Z - t["z"]))
    return floor.shape(X, Z, h, fbm(SEED + 23, 22, 2), fbm(SEED + 29, 64, 2), to_path, keep)


def to_r16(h):
    v = (h - H_MIN) / (H_MAX - H_MIN)
    return np.clip(np.round(v * 65535), 0, 65535).astype("<u2")


def sample_height(h, x, z):
    j = min(max(int(round(x + HALF)), 0), N - 1)
    i = min(max(int(round(z + HALF)), 0), N - 1)
    return float(h[i, j])


def poly_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))


def critical_path(h):
    legs = []
    for num, name, keys in LEGS:
        pts = []
        for k in keys:
            seg = PATHS[k]["pts"]
            pts += seg if not pts else seg[1:]
        length = poly_len(pts)
        climb = 0.0
        prev = sample_height(h, *pts[0])
        for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
            for t in np.linspace(0, 1, max(2, int(math.hypot(x1 - x0, z1 - z0) / 5))):
                cur = sample_height(h, x0 + t * (x1 - x0), z0 + t * (z1 - z0))
                climb += max(0.0, cur - prev)
                prev = cur
        legs.append(dict(leg=num, name=name, length_m=int(round(length)), climb_m=int(round(climb)), pts=[list(p) for p in pts]))
    return legs


def poi_coverage(crit):
    """Distanza massima dal percorso critico al POI piu vicino (regola: un POI ogni 30 s di cammino)."""
    pts = []
    for leg in crit:
        for (x0, z0), (x1, z1) in zip(leg["pts"][:-1], leg["pts"][1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 10))
            pts += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    worst = 0.0
    where = None
    for (x, z) in pts:
        d = min(math.hypot(x - p["x"], z - p["z"]) - p["r"] * 0.0 for p in POIS if p["phase"] == "L")
        if d > worst:
            worst, where = d, (round(x), round(z))
    return worst, where


# ------------------------------------------------------------------- render
COL = dict(quest="#d9a21b", lore="#3c6fb0", rest="#2f9e5f", creature="#c0392b", vista="#7d5ba6", item="#4aa3a2",
           entry="#222222", barrier="#8a8a8a", reserved="#9a9a9a", shortcut="#c26b1a", inkwell="#14122b")
STYLE = dict(road=("#7a5a2e", 3.2, ""), trail=("#8a6a3a", 2.0, ""), loop=("#b04a1a", 2.2, "6 4"),
             rope=("#5a3a1a", 2.4, "2 2"), slide=("#a07a00", 2.6, "7 3"), tracking=("#d98a2b", 1.6, "3 4"),
             return_=("#5a8a2a", 2.4, "8 3"))


def base_image(h, step=2):
    hs = h[::step, ::step]
    gy, gx = np.gradient(hs, step)
    shade = np.clip(0.5 + (-gx * 0.9 + gy * 0.9) * 0.8, 0.2, 1.0)
    t = np.clip((hs - H_MIN) / (H_MAX - H_MIN), 0, 1)[..., None]
    low = np.array([92, 124, 78], dtype=np.float32)
    high = np.array([170, 160, 140], dtype=np.float32)
    img = low * (1 - t) + high * t
    img = img * (0.7 + 0.45 * shade[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def svg_map(h, path, data):
    S = 1.0
    W_MAP = N * S
    W, H = int(W_MAP + 470), int(N * S + 90)
    off_x, off_y = 20, 60
    def P(x, z):
        return off_x + (x + HALF) * S, off_y + (z + HALF) * S
    img = base_image(h)
    img = img.resize((int(W_MAP), int(N * S)), Image.BILINEAR)
    buf = io.BytesIO(); img.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    o = []
    A = o.append
    A('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H))
    A('<rect width="100%" height="100%" fill="#f3efe2"/>')
    A('<text x="20" y="30" font-size="22" font-weight="700">Cedar Deep: mappa del livello</text>')
    A('<text x="20" y="48" font-size="12" fill="#555">Nord in alto. Quadro = 100 m. Coordinate Godot (X est, Z sud). Il vertical slice non lo comprende: e il capitolo 5.</text>')
    A('<image x="%d" y="%d" width="%d" height="%d" href="data:image/png;base64,%s"/>' % (off_x, off_y, W_MAP, N * S, b64))
    for g in range(-500, 501, 100):
        x, _ = P(g, 0); _, z = P(0, g)
        A('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#000" stroke-opacity="0.12"/>' % (x, off_y, x, off_y + N * S))
        A('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000" stroke-opacity="0.12"/>' % (off_x, z, off_x + W_MAP, z))
    A('<polyline fill="none" stroke="#3a78b5" stroke-width="5" stroke-opacity="0.8" stroke-linecap="round" points="%s"/>' % " ".join("%.1f,%.1f" % P(*p) for p in RIVER))
    for k, p in PATHS.items():
        col, w, dash = STYLE.get(p["kind"], STYLE["road"]) if p["kind"] != "return" else STYLE["return_"]
        A('<polyline fill="none" stroke="%s" stroke-width="%.1f" stroke-dasharray="%s" stroke-linecap="round" stroke-linejoin="round" points="%s"/>' % (col, w, dash, " ".join("%.1f,%.1f" % P(*q) for q in p["pts"])))
    for leg in data["critical_path"]:
        A('<polyline fill="none" stroke="#8a5a00" stroke-width="5.5" stroke-opacity="0.45" stroke-linecap="round" points="%s"/>' % " ".join("%.1f,%.1f" % P(*q) for q in leg["pts"]))
    for f in SEVEN_FIRES:
        x, z = P(f["x"], f["z"])
        A('<circle cx="%.1f" cy="%.1f" r="7" fill="#f0a020" stroke="#fff" stroke-width="1.4"/>' % (x, z))
    for a in (WATCH_RIDGE, GREAT_CEDAR_ARENA, LESHY_ARENA):
        cx, cz = P(*a["center"])
        rx = a.get("rx", a.get("r")) * S; rz = a.get("rz", a.get("r")) * S
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="#c0392b" stroke-width="1.8" stroke-dasharray="5 3"/>' % (cx, cz, rx, rz))
    for p in POIS:
        x, z = P(p["x"], p["z"])
        col = COL.get(p["kind"], "#333")
        if p["phase"] == "F":
            A('<circle cx="%.1f" cy="%.1f" r="6" fill="#fff" fill-opacity="0.8" stroke="#777"/><text x="%.1f" y="%.1f" font-size="9.5" font-weight="700" fill="#555" text-anchor="middle">%s</text>' % (x, z, x, z + 3.3, p["id"]))
            continue
        if p["kind"] == "rest":
            A('<rect x="%.1f" y="%.1f" width="13" height="13" rx="2" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x - 6.5, z - 6.5, col))
        elif p["kind"] == "creature":
            A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z - 8, x + 8, z + 6, x - 8, z + 6, col))
        elif p["kind"] == "inkwell":
            A('<circle cx="%.1f" cy="%.1f" r="7.5" fill="%s" stroke="#e8c14a" stroke-width="2"/>' % (x, z, col))
        elif p["kind"] == "vista":
            A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z - 7.5, x + 7.5, z, x, z + 7.5, x - 7.5, z, col))
        else:
            A('<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (x, z, col))
        A('<text x="%.1f" y="%.1f" font-size="9.5" font-weight="700" fill="#1b1b1b" stroke="#fff" stroke-width="3" paint-order="stroke">%s</text>' % (x + 9, z - 7, p["id"]))
    for i, leg in enumerate(data["critical_path"]):
        x, z = P(*leg["pts"][-1])
        A('<circle cx="%.1f" cy="%.1f" r="8.5" fill="#8a5a00" stroke="#fff" stroke-width="1.5"/><text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">%s</text>' % (x + 14, z + 12, x + 14, z + 15.3, leg["leg"]))
    A('<g transform="translate(%d,%d)">' % (off_x + 28, off_y + 36) + '<polygon points="0,-26 8,0 0,-6 -8,0" fill="#111"/><text x="0" y="16" font-size="12" font-weight="700" text-anchor="middle">N</text></g>')
    lx, y = off_x + W_MAP + 12, 78
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Legenda</text>' % (lx, y)); y += 18
    for k, t, shp in [("rest", "Sosta di lettura (salvataggio)", "sq"), ("quest", "Scena o missione", "ci"), ("lore", "Testo di lore", "ci"),
                      ("creature", "Arena di creatura", "tr"), ("vista", "Belvedere", "di"), ("item", "Indizio o oggetto", "ci"),
                      ("shortcut", "Scorciatoia, ponte o uscita", "ci"), ("barrier", "Limite morbido", "ci"), ("inkwell", "Sorgente di inchiostro vivo", "ci")]:
        col = COL[k]
        if shp == "sq": A('<rect x="%d" y="%d" width="12" height="12" rx="2" fill="%s"/>' % (lx, y - 10, col))
        elif shp == "tr": A('<polygon points="%d,%d %d,%d %d,%d" fill="%s"/>' % (lx + 6, y - 11, lx + 13, y + 2, lx - 1, y + 2, col))
        else: A('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (lx + 6, y - 4, col))
        A('<text x="%d" y="%d" font-size="11.5">%s</text>' % (lx + 22, y, t)); y += 17
    A('<circle cx="%d" cy="%d" r="6" fill="#f0a020"/><text x="%d" y="%d" font-size="11.5">Uno dei sette fuochi (via FORZA)</text>' % (lx + 6, y - 4, lx + 22, y)); y += 17
    for k, t in [("road", "Strada"), ("trail", "Sentiero"), ("loop", "Anello del leshy (chiuso)"), ("rope", "Ponte di corda"), ("slide", "Scivolo dei tronchi (discesa)"), ("return", "Via PATTO: ritorno al cantiere"), ("tracking", "Piste facoltative")]:
        col, w, dash = STYLE.get(k, STYLE["road"]) if k != "return" else STYLE["return_"]
        A('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="%.1f" stroke-dasharray="%s"/><text x="%d" y="%d" font-size="11.5">%s</text>' % (lx, y - 4, lx + 16, y - 4, col, w, dash, lx + 22, y, t)); y += 17
    A('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#3a78b5" stroke-width="5"/><text x="%d" y="%d" font-size="11.5">Fiume Cedar Run</text>' % (lx, y - 4, lx + 16, y - 4, lx + 22, y)); y += 22
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Percorso critico (via PATTO)</text>' % (lx, y)); y += 18
    for leg in data["critical_path"]:
        A('<text x="%d" y="%d" font-size="10.5"><tspan font-weight="700">%s.</tspan> %s (%d m, +%d m)</text>' % (lx, y, leg["leg"], leg["name"], leg["length_m"], leg["climb_m"])); y += 14
    y += 10
    A('<text x="%d" y="%d" font-size="14" font-weight="700">Punti di interesse</text>' % (lx, y)); y += 16
    for p in POIS:
        A('<text x="%d" y="%d" font-size="9.5"><tspan font-weight="700">%s</tspan> %s</text>' % (lx, y, p["id"], p["name"].replace("&", "e"))); y += 11.2
    A('</svg>')
    open(path, "w", encoding="utf-8").write("\n".join(o))


def svg_arenas(path):
    o = []
    A = o.append
    W, H = 1500, 1520
    A('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H))
    A('<rect width="100%" height="100%" fill="#f3efe2"/>')
    A('<text x="20" y="30" font-size="22" font-weight="700">Cedar Deep: le tre aree di gioco</text>')
    def panel(title, x0, y0, w, hh, cx, cz, span, body):
        s = w / span
        A('<g><text x="%d" y="%d" font-size="15" font-weight="700">%s</text>' % (x0, y0 - 8, title))
        A('<rect x="%d" y="%d" width="%d" height="%d" fill="#dfe6cf" stroke="#444"/>' % (x0, y0, w, hh))
        A('<clipPath id="c%d_%d"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#c%d_%d)">' % (x0, y0, x0, y0, w, hh, x0, y0))
        def pp(x, z): return x0 + w / 2 + (x - cx) * s, y0 + hh / 2 + (z - cz) * s
        body(pp, s)
        A('</g><text x="%d" y="%d" font-size="11" fill="#444">Scala: la barra misura 50 m</text><line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="3"/></g>' % (x0 + 6, y0 + hh - 10, x0 + 6, y0 + hh - 22, x0 + 6 + 50 * s, y0 + hh - 22))
    def leshy(pp, s):
        L = LESHY_ARENA
        pts = " ".join("%.1f,%.1f" % pp(*q) for q in PATHS["leshy_loop"]["pts"])
        A('<polyline points="%s" fill="none" stroke="#b04a1a" stroke-width="3" stroke-dasharray="7 4"/>' % pts)
        for c in L["clues"]:
            x, z = pp(c["x"], c["z"]); A('<circle cx="%.1f" cy="%.1f" r="8" fill="#4aa3a2" stroke="#fff"/><text x="%.1f" y="%.1f" font-size="10" font-weight="700">%s</text>' % (x, z, x + 10, z - 8, c["id"][3:]))
        for nm, (px, pz), col in [("ceppo dell'offerta", L["offering_stump"], "#d9a21b"), ("uscita", L["exit"], "#2f9e5f"), ("ingresso", L["entry"], "#222")]:
            x, z = pp(px, pz); A('<circle cx="%.1f" cy="%.1f" r="9" fill="%s" stroke="#fff" stroke-width="1.5"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700">%s</text>' % (x, z, col, x + 12, z + 4, nm))
    def watch(pp, s):
        W_ = WATCH_RIDGE
        cx, cz = pp(*W_["center"])
        A('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#c9d6b0" stroke="#c0392b" stroke-dasharray="5 3" stroke-width="2"/>' % (cx, cz, W_["rx"] * s, W_["rz"] * s))
        pos = {c["id"]: pp(c["x"], c["z"]) for c in W_["cedars"]}
        for br in W_["rope_bridges"]:
            a, b = pos[br["a"]], pos[br["b"]]
            A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#5a3a1a" stroke-width="2.4" stroke-dasharray="3 3"/>' % (a[0], a[1], b[0], b[1]))
        for c in W_["cedars"]:
            x, z = pos[c["id"]]
            A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#3d6b2a" stroke="#1f3a12" stroke-width="2"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">%s</text>' % (x, z, c["trunk_r"] * s * 1.4, x, z + 4, c["id"]))
        for hk in W_["hook_anchors"]:
            x, z = pp(hk["x"], hk["z"]); A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#c0392b"/>' % (x, z - 7, x + 6, z + 5, x - 6, z + 5))
        for cv in W_["cover"]:
            x, z = pp(cv["x"], cv["z"])
            A('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#6a4a2a" transform="rotate(%d %.1f %.1f)"/>' % (x - cv["len"] * s / 2, z - 1.0 * s, cv["len"] * s, 2.0 * s, cv["yaw"], x, z))
        for e in W_["entrances"]:
            x, z = pp(e["x"], e["z"]); A('<circle cx="%.1f" cy="%.1f" r="6" fill="#222"/><text x="%.1f" y="%.1f" font-size="10">%s</text>' % (x, z, x + 9, z + 4, e["name"]))
    def cedars(pp, s):
        G = GREAT_CEDAR_ARENA
        cx, cz = pp(*G["center"])
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#cfd9b8" stroke="#c0392b" stroke-dasharray="6 4" stroke-width="2"/>' % (cx, cz, G["r"] * s))
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#f0a020" stroke-opacity="0.5" stroke-width="1.5" stroke-dasharray="3 3"/>' % (cx, cz, 70 * s))
        for f in G["fires"]:
            x, z = pp(f["x"], f["z"])
            A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f0a020" fill-opacity="0.25" stroke="#f0a020" stroke-width="1.5"/><circle cx="%.1f" cy="%.1f" r="6" fill="#f0a020" stroke="#fff"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700">%s</text>' % (x, z, f["r"] * s, x, z, x + 9, z - 8, f["id"]))
        gx, gz = pp(G["great_cedar"]["x"], G["great_cedar"]["z"])
        A('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#3d6b2a" stroke="#1f3a12" stroke-width="2"/><text x="%.1f" y="%.1f" font-size="11" fill="#fff" text-anchor="middle" font-weight="700">cedro</text>' % (gx, gz, G["great_cedar"]["trunk_r"] * s, gx, gz + 4))
        A('<circle cx="%.1f" cy="%.1f" r="9" fill="#14122b" stroke="#e8c14a" stroke-width="2"/>' % (gx - 10, gz - 4))
        kx, kz = pp(*G["keeper_spot"]); A('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#c0392b" stroke="#fff"/><text x="%.1f" y="%.1f" font-size="11" font-weight="700">Humbaba</text>' % (kx, kz - 9, kx + 9, kz + 7, kx - 9, kz + 7, kx + 12, kz + 4))
        al = G["axe_line"]; ax, az = pp(al["x"], al["z"])
        A('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="3"/><text x="%.1f" y="%.1f" font-size="11">linea d\'ascia (prova)</text>' % (ax - al["len"] * s / 2, az, ax + al["len"] * s / 2, az, ax + al["len"] * s / 2 + 6, az + 4))
        apr = PATHS["dark_approach"]["pts"]
        A('<polyline points="%s" fill="none" stroke="#8a6a3a" stroke-width="3"/>' % " ".join("%.1f,%.1f" % pp(*q) for q in apr))
    panel("1. Il labirinto del leshy (anello 120 m di raggio)", 20, 60, 700, 700, *LESHY_LOOP["c"], 300, leshy)
    panel("2. Watch Ridge: il sasabonsam", 780, 60, 700, 700, 85, -95, 150, watch)
    panel("3. Great Cedars: Humbaba, la prova e i sette fuochi", 380, 810, 740, 690, -20, -295, 360, cedars)
    A('</svg>')
    open(path, "w", encoding="utf-8").write("\n".join(o))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--no-r16", action="store_true")
    ap.add_argument("--install", action="store_true", help="copia JSON e R16 in src/levels/cedar_deep/data")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    X, Z, gorge_info, h = build_height()
    crit = critical_path(h)
    fires, lamps = village.lights()
    pois = []
    for p in POIS:
        q = dict(p); q["y"] = round(sample_height(h, p["x"], p["z"]), 2); pois.append(q)
    worst, where = poi_coverage(crit)
    inkwells = []
    for ink in INKWELLS:
        p = next(q for q in pois if q["id"] == ink["id"])
        inkwells.append(dict(id=ink["id"], scale=ink["scale"], note=ink["note"], x=p["x"], y=p["y"], z=p["z"], r=p["r"],
                             states=dict(alive="inchiostro che si muove piano (D-042)", quiet="fermo: nessuna creatura legata")))
    built = gorge.objects(gorge_info, h, HALF) + village.objects(gorge_info["yard_y"]) + sawmill.objects(h) + LESHY_OBJECTS + moss_clearing()
    stream_boulders, stream_falls = gorge_info.pop("stream")
    water = gen_water.place(h, RIVER)
    hollow_rills, hollow_falls, _ = gen_hollow.water(h)
    prop_objects, prop_rooms, prop_lamps, machines = props.place(h, built + water, PATHS, RIVER, props.people())
    data = dict(
        schema=1, units="metri", axes="X est, Z sud, Y su; origine al centro del terreno; nord = -Z",
        terrain=dict(size_m=N, region_size=256, regions="4 x 4", vertex_spacing=1.0, height_range=[H_MIN, H_MAX],
                     r16_file="cedar_deep_height.r16", r16_format="uint16 little-endian, righe da nord (z=-512) a sud, colonne da ovest (x=-512) a est; altezza = H_MIN + v/65535*(H_MAX-H_MIN)",
                     import_position=[-HALF, 0, -HALF], water_level_y=None),
        great_cedars=GREAT_CEDARS, timber_yard=TIMBER_YARD, leshy_loop=LESHY_LOOP,
        river=dict(name="Cedar Run", pts=[list(p) for p in RIVER], bed_depth_m=3.4),
        stream=dict(pts=[list(p) for p in gorge.COURSE], width_m=4.6),   # tratto con massi e felci fitti
        decks=gorge.decks(gorge_info) + village.decks(gorge_info["yard_y"]),   # impalcati: [ax, az, ay, bx, bz, by, mezza larghezza]
        terrace=[list(p) for p in village.TERRACE],
        gorge=gorge_info, objects=built + water + prop_objects, fires=fires, lamps=lamps + gorge.lamps() + sawmill.lamps() + prop_lamps, yard_paint=village.paint(), smokes=village.smokes() + sawmill.smokes(),
                sawmill_water=sawmill.water(h), rills=gen_water.rills(h, RIVER) + hollow_rills, falls=stream_falls + hollow_falls, lines=dict(**village.lines(), rim=gorge.rim_lines(h, HALF), banks=gen_stream.banks(RIVER)),
        trodden=[[x, z, 12] for x, z in gorge.COURSE[1:]] + [[x, z, 7] for x, z in gorge.ROPE_CEDARS + gorge.CEDARS] + [list(r) for r in village.rooms()] + sawmill.rooms() + prop_rooms + [[o["x"], o["z"], 3.4, 1] if o["k"] == "forest_root_pool" else [o["x"], o["z"], 4.0] for o in water] + gen_water.wet(h, RIVER) + floor.walked(),
        paths={k: dict(kind=v["kind"], length_m=int(round(poly_len(v["pts"]))), pts=[list(p) for p in v["pts"]]) for k, v in PATHS.items()},
        pois=pois, inkwells=inkwells,
        arenas=dict(leshy=LESHY_ARENA, sasabonsam=WATCH_RIDGE, humbaba=GREAT_CEDAR_ARENA),
        critical_path=crit, critical_path_total_m=sum(c["length_m"] for c in crit),
        max_distance_to_poi_m=round(worst), walk_speed_mps=WALK_SPEED, machines=machines,
    )
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scatter_base.json"), encoding="utf-8") as f:
        data["scatter_base"] = json.load(f)
    with open(os.path.join(a.out, "cedar_deep_layout.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    svg_map(h, os.path.join(a.out, "cedar_deep_map.svg"), data)
    svg_arenas(os.path.join(a.out, "cedar_deep_arenas.svg"))
    prev = ((h - H_MIN) / (H_MAX - H_MIN) * 255).astype(np.uint8)
    Image.fromarray(prev).resize((512, 512), Image.BILINEAR).save(os.path.join(a.out, "cedar_deep_height_preview.png"))
    if not a.no_r16:
        to_r16(h).tofile(os.path.join(a.out, "cedar_deep_height.r16"))
    if a.install:
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/levels/cedar_deep/data")
        for name in ("cedar_deep_layout.json", "cedar_deep_height.r16"):
            shutil.copy(os.path.join(a.out, name), data_dir)
        with open(os.path.join(data_dir, "cedar_deep_sawmill_boulders.json"), "w", encoding="utf-8") as f:
            json.dump(dict(source="gen_sawmill.py: [modello, x, y, z, giro in gradi, misura]", boulders=sawmill.boulders(h)), f)
        with open(os.path.join(data_dir, "cedar_deep_stream_boulders.json"), "w", encoding="utf-8") as f:
            json.dump(dict(source="gen_stream.py: [modello, x, y, z, giro in gradi, misura]", boulders=stream_boulders), f)
    print("ok: %d POI, percorso critico %d m, salita %d m, h min %.1f max %.1f, distanza max da un POI %d m (%s)" % (
        len(pois), data["critical_path_total_m"], sum(c["climb_m"] for c in crit), h.min(), h.max(), worst, where))


if __name__ == "__main__":
    main()
