"""Stillmere, aggiunte: piccoli luoghi con funzione nei vuoti lungo i percorsi, e correzioni di posa.

gen_layout.py applica questo file in coda, quando tutti gli altri pezzi sono gia' posati: MOVE, REMOVE e poi ADD.
Coordinate assolute (X est, Z sud), yaw Godot (a 0 il fronte guarda +Z). `y` None = suolo del generatore meno 4 cm.

ATTENZIONE alle quote: nel gioco `MarshPools.carve` scava pozze e alza zolle nelle aree `pools` di
stillmere_dressing.json, quindi li' il suolo NON e' quello di `sample_height` (fino a 0,9 m di differenza).
Le quote scritte a mano qui sotto vengono dal suolo del gioco, rifatto fuori da Godot con lo stesso rumore.
"""
import math

# Pezzi sospesi o sepolti (controllo del 25/12/2026 su tutti i pezzi, suolo del gioco).
MOVE = [
    (("marsh_reed_bed_b", -171.0, 83.0), dict(y=0.18)),
    (("marsh_reed_bed", -175.0, 61.0), dict(y=0.15)),
    (("marsh_laundry", -200.0, 120.0), dict(y=0.8)),
    (("stillmere_alder_a", -227.0, 147.0), dict(y=2.05)),
    (("stillmere_alder_a", -242.0, 148.0), dict(y=1.44)),
    (("stillmere_alder_a", -186.0, 122.0), dict(y=1.73)),
    (("stillmere_alder_a", -188.0, 42.0), dict(y=1.58)),
    (("stillmere_alder_a", -170.0, 122.0), dict(y=1.78)),
    (("stillmere_driftwood", -176.0, 100.0), dict(y=0.54)),
    (("stillmere_driftwood", -186.0, 58.0), dict(y=0.71)),
    (("stillmere_driftwood", -181.0, 48.0), dict(y=0.15)),
    (("stillmere_driftwood", -183.0, 112.0), dict(y=0.59)),
    (("marsh_reed_bed_b", -176.0, 82.0), dict(y=0.47)),
    (("marsh_reed_bed", -174.0, 90.0), dict(y=0.43)),
    (("marsh_reed_bed_b", -170.0, 100.0), dict(y=0.41)),
    (("marsh_reed_bed", -178.0, 64.0), dict(y=0.4)),
    (("marsh_reed_bed_b", -172.0, 108.0), dict(y=0.42)),
    (("marsh_alder_a", 154.0, 115.0), dict(y=0.14)),
    (("marsh_alder_a", 161.0, 178.0), dict(y=0.56)),
    (("marsh_lily_pads", 148.0, 136.0), dict(x=148.0, z=146.5)),
    (("marsh_lily_pads", 150.0, 172.0), dict(x=159.0, z=172.0)),
    (("marsh_lily_pads", 170.0, 165.0), dict(x=167.75, z=161.1)),
    (("marsh_lily_pads", 167.0, 101.0), dict(x=176.0, z=101.0)),
    (("marsh_reed_bed", 143.0, 182.0), dict(y=0.49)),
    (("marsh_reed_bed", 153.0, 182.0), dict(y=0.43)),
    (("marsh_reed_bed", 152.0, 172.0), dict(y=0.51)),
    (("marsh_reed_bed", 150.0, 160.0), dict(y=0.51)),
    (("marsh_reed_bed", 160.0, 150.0), dict(y=0.27)),
    (("marsh_reed_bed", 173.0, 150.0), dict(y=0.43)),
    (("marsh_reed_bed", 146.0, 192.0), dict(y=0.56)),
    (("marsh_reed_bed_b", 170.0, 158.0), dict(y=0.26)),
    (("marsh_reed_bed", 157.0, 139.0), dict(y=0.25)),
    (("stillmere_driftwood", 176.0, 146.0), dict(y=0.2)),
    (("stillmere_driftwood", 153.0, 135.0), dict(y=0.41)),
    (("marsh_eel_rack", -188.0, 52.0), dict(y=0.66)),
    (("marsh_net_frame", -228.0, 138.0), dict(y=0.73)),
    (("marsh_tool_rack", -232.0, 136.0), dict(y=0.75)),
    (("marsh_backpack", -238.0, 136.0), dict(y=0.81)),
    (("marsh_basket_stack", -196.0, 124.0), dict(y=0.67)),
    (("marsh_work_bench", -184.0, 108.0), dict(y=0.67)),
    (("marsh_lookout", -43.2, 275.12), dict(y=0.08)),
    (("marsh_peat_bank", -14.97, 262.17), dict(y=0.67)),
    (("marsh_corner_reedshelter", -13.39, 278.58), dict(x=-6.89, z=282.33, y=0.38)),
    (("marsh_mod_peatwall", -13.88, 268.4), dict(y=0.45)),
    (("marsh_mod_peatwall", -13.57, 266.32), dict(y=0.57)),
    (("marsh_shop_candles", -46.22, 261.52), dict(x=-46.22, z=265.27, y=0.35)),
    (("marsh_tuft_cottongrass", -35.29, 256.08), dict(y=0.26)),
    (("marsh_moss_mound", -20.31, 257.32), dict(y=0.49)),
    (("marsh_fungus_stump", -45.43, 269.73), dict(y=0.13)),
    (("marsh_dead_snag2", -8.44, 259.1), dict(y=-0.4)),
    (("marsh_mod_plankwall", -23.03, 282.19), dict(y=0.29)),
    (("marsh_mod_stonebase", 127.62, 225.06), dict(y=0.2)),
    (("marsh_fallen_log2", 113.39, 232.65), dict(y=0.79)),
    (("marsh_tuft_iris", 105.81, 218.42), dict(y=0.52)),
    (("marsh_crag", -102.49, 190.1), dict(y=0.26)),
    (("marsh_loosestrife", -99.32, 188.88), dict(x=-99.32, z=191.13, y=0.2)),
    (("marsh_snag", -76.29, 214.87), dict(y=0.49)),
    (("marsh_fungus_log", -72.98, 216.78), dict(y=0.49)),
    (("marsh_peat_bank", -8.58, 229.89), dict(y=0.09)),
    (("marsh_loosestrife", 29.64, 220.46), dict(x=30.77, z=222.41, y=0.2)),
    (("marsh_peat_bank", 125.9, 207.96), dict(y=0.18)),
    (("marsh_fungus_log", 193.07, 187.38), dict(x=192.49, z=185.21, y=0.4)),
    (("marsh_menhir", 219.81, 168.65), dict(y=0.16)),
    (("marsh_crag", 283.25, 146.47), dict(y=0.06)),
    (("marsh_fungus_log", 316.38, 128.22), dict(x=314.88, z=125.62, y=0.44)),
    (("marsh_menhir", 367.04, 87.41), dict(y=0.04)),
    (("marsh_menhir", -145.5, 532.0), dict(y=8.01)),
    (("marsh_reed_mat", 20.71, 323.91), dict(y=0.68)),
    (("marsh_stump_hollow", 159.2, 166.16), dict(x=165.7, z=169.91, y=0.36)),
    (("marsh_peat_bank", -275.5, 8.42), dict(y=-0.4)),
    (("marsh_reed_mat", -274.34, 11.92), dict(x=-269.79, z=9.29, y=0.9)),
    (("marsh_path_litter", -279.79, 9.35), dict(x=-281.73, z=16.59, y=0.34)),
    (("marsh_stump_hollow", -279.65, 6.4), dict(x=-283.77, z=-0.74, y=0.43)),
    (("marsh_loosestrife", -306.75, -0.67), dict(x=-307.33, z=-2.84, y=0.32)),
    (("marsh_fungus_log", -311.28, -5.76), dict(y=0.85)),
    (("marsh_loosestrife", -313.26, -2.09), dict(y=0.83)),
    (("marsh_menhir", -355.89, -52.9), dict(y=0.88)),
    (("marsh_wattle", -356.68, -56.85), dict(y=0.62)),
    (("marsh_reed_mat", -366.45, -83.28), dict(x=-363.07, z=-89.13, y=0.22)),
    (("marsh_fungus_log", -393.58, -114.42), dict(y=0.48)),
    (("marsh_loosestrife", -396.5, -111.43), dict(y=0.63)),
    (("marsh_path_litter", -259.52, 431.33), dict(y=7.66)),
    (("marsh_offering_box", 159.74, 161.79), dict(x=154.67, z=160.43, y=0.56)),
    (("marsh_fire_bowl", 172.0, 147.0), dict(y=0.52)),
    (("marsh_stone_cairn", -136.4, 546.21), dict(y=8.31)),
    (("marsh_lamp_crook", -197.57, 214.57), dict(y=6.83)),
    (("marsh_tether_stump", -275.68, 20.79), dict(y=-0.4)),
    (("marsh_stone_cairn", -293.38, 1.53), dict(y=-0.4)),
    (("marsh_lamp_crook", -316.86, -11.76), dict(y=0.57)),
    (("marsh_post_notched", -367.77, -71.26), dict(y=-0.05)),
    (("marsh_marker_stakes", -375.46, -97.25), dict(y=-0.19)),
    (("marsh_shell_chime", -394.38, -116.48), dict(y=0.65)),
    (("marsh_lamp_crook", -192.88, 436.57), dict(y=0.55)),
    (("marsh_chest", -113.21, -74.71), dict(x=-114.95, z=-74.43, y=1.07, yaw=-109.55)),
    (("marsh_kit_reedcut", -114.44, -70.88), dict(x=-116.51, z=-69.02, y=1.07)),
    # barche rimesse a galla quando il villaggio ha avuto l'acqua sotto i pali
    (("marsh_reed_boat", -190.0, 92.0), dict(y=0.02)), (("marsh_reed_boat", -188.0, 64.0), dict(y=0.02)), (("marsh_reed_boat", -203.0, 99.0), dict(y=0.02)),
    # posto alla seconda casa-barca (vedi ADD, 13)
    (("marsh_reed_boat", -172.0, 68.6), dict(x=-184.2, z=60.4, yaw=70.0)),
    (("marsh_reed_bed", -175.0, 61.0), dict(x=-183.0, z=55.6)),
    (("marsh_reed_bed", -178.0, 64.0), dict(x=-180.6, z=68.0)),
]

# Nasse posate a cavallo del bordo dello slargo: tornano con le barche in secca (vedi ADD).
# Il telaio di pali in mezzo alla pozza della torbiera non reggeva niente: al suo posto c'e' il pontiletto (ADD, 14).
REMOVE = [("marsh_fish_traps", -134.5, 69.6), ("marsh_mod_frame", -37.96, 253.66)]


def _walk(x, z, heading, kinds):
    """Passerella di moduli in fila dal punto (x, z): heading in gradi Godot (0 = +X). Piano a 0,40 m sull'acqua."""
    out, r = [], 4.0 / math.radians(30)
    for kind in kinds:
        c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
        out.append((kind, round(x + 2 * c, 2), round(z - 2 * s, 2), heading, 0.0))
        turn = {"marsh_boardwalk_curve_l": 1, "marsh_boardwalk_curve_r": -1}.get(kind, 0)
        ahead, left = (r * 0.5, r * (1 - math.cos(math.radians(30))) * turn) if turn else (4.0, 0.0)
        x, z, heading = x + ahead * c - left * s, z - ahead * s - left * c, heading + 30 * turn
    return out


# (pezzo, x, z, yaw, y[, altre chiavi])
ADD = [
    # --- villaggio sull'acqua: slarghi sotto panni, reti e nasse, che prima stavano sul vuoto
    ("marsh_pier_4", -158.0, 69.4, 90, 0.475), ("marsh_pier_4", -154.0, 69.4, 90, 0.475),
    ("marsh_pier_4", -146.0, 69.4, 90, 0.475), ("marsh_pier_4", -143.7, 69.4, 90, 0.463),
    ("marsh_pier_4", -154.0, 74.6, 90, 0.475), ("marsh_pier_4", -144.0, 74.6, 90, 0.475),

    # 1. Isola della candela: chi parte in barca lascia un lume. Davanti al pontile, ci si arriva in barca.
    ("marsh_votive_islet", -113.0, 50.0, -45, 0.0),
    ("marsh_boat_skiff", -118.3, 52.6, 225, 0.02), ("marsh_candle_raft", -109.0, 55.5, 30, 0.02),
    ("marsh_candle_raft", -119.5, 47.0, -50, 0.02), ("marsh_offering_boats", -113.5, 57.0, 10, 0.02),
    ("marsh_lily_pads", -107.8, 47.5, 0, 0.02), ("marsh_lily_pads", -110.5, 44.0, 120, 0.02),
    ("marsh_alder_b", -108.6, 45.8, 40, -0.1),

    # 2. Barche in secca: la riva dove si ripara e si impecia, col corno da nebbia che chiama chi e' sul lago.
    ("marsh_upturned_boat", -147.0, 102.5, 8, None),
    ("marsh_reed_boat", -139.5, 99.8, 68, 0.56), ("marsh_boat_skiff", -154.5, 100.3, 104, 0.58),
    ("marsh_fish_traps", -152.4, 106.8, 40, None), ("marsh_net_frame", -141.5, 106.6, 12, None),
    ("marsh_kit_mooring", -136.0, 98.0, 60, None), ("marsh_lamp_crook", -143.6, 100.2, 150, None),
    ("marsh_alder_a", -161.0, 104.5, 20, None), ("marsh_alder_b", -130.0, 105.6, 200, None),
    ("marsh_fog_horn", -120.0, 100.6, 45, None), ("marsh_lamp_crook", -122.4, 102.6, 200, None),
    ("marsh_toy_boats", -121.0, 91.5, 15, 0.02), ("marsh_reed_bed", -126.5, 99.6, 30, 0.1),
    ("marsh_reed_bed_b", -112.6, 100.6, 80, -0.05),

    # 3. Taglio delle canne: covoni in fila ad asciugare e riparo di stuoie, fra la strada della riva e il lago.
    ("marsh_corner_reedshelter", -138.5, 149.5, -45, None), ("marsh_kit_reedcut", -143.0, 154.0, -30, None),
    ("marsh_reed_stooks", -131.5, 143.0, 12, None), ("marsh_reed_stooks", -127.0, 146.0, -8, None),
    ("marsh_reed_stooks", -133.5, 137.6, 20, None), ("marsh_reed_stooks", -128.8, 140.0, 5, None),
    ("marsh_reed_stooks", -124.0, 142.0, -15, None), ("marsh_boat_raft", -108.0, 107.5, 40, 0.02),

    # 4. Appostamento di caccia sulla riva: il paravento guarda il lago, si entra da terra.
    ("marsh_reed_hide", -90.0, 126.5, -45, None), ("marsh_reed_boat", -84.5, 119.8, 35, 0.02),
    ("marsh_kit_spears", -94.6, 127.6, 20, None), ("marsh_reed_bed", -94.0, 119.5, 10, 0.08),
    ("marsh_reed_bed_b", -84.0, 125.0, 100, 0.05), ("marsh_dead_snag2", -97.5, 121.5, 60, None),

    # 5. Torbiera vecchia, sotto l'argine d'arrivo: due cave, cataste, capanno del torbaro.
    ("marsh_peat_cut", -103.5, 489.0, 8, None), ("marsh_peat_cut", -100.0, 498.5, 190, None),
    ("marsh_peat_hut", -90.5, 484.0, -62, None), ("marsh_peat_stack", -96.0, 480.5, 15, None),
    ("marsh_peat_stack", -99.6, 480.0, 70, None), ("marsh_peat_stack", -110.6, 494.8, 100, None),
    ("marsh_peat_stack", -111.0, 498.4, 85, None), ("marsh_kit_peat", -93.8, 490.0, -40, None),
    ("marsh_lamp_crook", -94.6, 487.2, 140, None), ("marsh_tool_rack", -88.0, 490.6, -80, None),
    ("marsh_fire_bowl", -96.0, 485.0, 0, None), ("marsh_moss_mound", -107.0, 503.0, 0, None),
    ("marsh_tuft_cottongrass", -93.0, 501.5, 0, None), ("marsh_tuft_cottongrass", -110.5, 484.5, 40, None),

    # 6. Stagni gemelli sotto la strada: il ponticello vecchio ha ceduto, si pesca dalla passerella nuova.
    ("marsh_broken_bridge", -117.2, 341.2, 0, 0.0),
    *_walk(-111.4, 336.6, 0, ("marsh_boardwalk_4", "marsh_boardwalk_curve_r", "marsh_boardwalk_4")),
    ("marsh_mooring_cluster", -98.6, 341.6, 60, 0.0), ("marsh_boat_skiff", -101.6, 342.8, -25, 0.02),
    ("marsh_lily_pads", -96.0, 344.5, 0, 0.02), ("marsh_lily_pads", -99.5, 346.0, 80, 0.02),
    ("marsh_lily_pads", -120.5, 346.0, 150, 0.02), ("marsh_lily_pads", -115.0, 347.0, 220, 0.02),
    ("marsh_alder_a", -111.0, 347.8, 60, 0.05), ("marsh_alder_b", -90.6, 334.6, 160, 0.2),
    ("marsh_fish_rack", -113.8, 333.2, 15, None), ("marsh_eel_rack", -109.5, 331.6, -20, None),
    ("marsh_lamp_crook", -112.6, 335.2, 90, None),

    # 7. Pozza dei desideri ai piedi dell'argine, il primo specchio d'acqua che si incontra.
    ("marsh_alder_b", -170.6, 511.0, 0, -0.1), ("marsh_wish_willow", -160.6, 518.8, 30, None),
    ("marsh_offering_box", -158.8, 503.4, -40, None), ("marsh_boat_raft", -164.6, 513.6, 70, 0.02),
    ("marsh_lily_pads", -161.5, 509.0, 0, 0.02), ("marsh_lily_pads", -166.6, 507.6, 100, 0.02),
    ("marsh_reed_bed", -167.0, 516.6, 20, -0.05), ("marsh_reed_bed_b", -159.6, 506.6, 75, -0.05),

    # 8. Essiccatoio del villaggio: il paravento da' le spalle al lago, il fronte guarda le case.
    ("marsh_drying_shed", -226.6, 31.4, 0, None), ("marsh_peat_stack", -231.8, 32.4, 80, None),
    ("marsh_basket_stack", -221.2, 34.2, 30, None), ("marsh_fish_rack", -228.0, 38.0, 8, None),
    ("marsh_reed_boat", -207.4, 21.6, 60, None, dict(dy=0.29)), ("marsh_boat_skiff", -202.5, 12.0, 100, 0.02),
    ("marsh_kit_netmend", -211.0, 24.6, 40, None), ("marsh_alder_a", -218.0, 11.0, 90, 0.2),

    # 9. La strada vecchia dei tagliaboschi: ponte di pietra, isolotto degli ontani, ponticello crollato e il tetto affondato.
    ("marsh_stone_bridge_6", -261.0, 20.0, 90, 0.3), ("marsh_broken_bridge", -264.2, -0.6, 90, 0.0),
    ("marsh_alder_a", -272.6, 9.0, 130, 0.38), ("marsh_alder_b", -258.4, 8.4, 20, -0.1),
    ("marsh_stone_cairn", -264.6, 13.4, 0, 0.78), ("marsh_lamp_crook", -262.6, 7.6, 100, 0.49),
    ("marsh_sunk_roof", -276.0, 1.5, 35, -0.05), ("marsh_lily_pads", -270.0, -1.5, 0, 0.02),
    ("marsh_lily_pads", -259.0, 19.0, 60, 0.02), ("marsh_boat_skiff", -254.5, 12.5, 20, 0.02),
    ("marsh_fungus_log", -268.6, 13.6, 30, 0.38),

    # 10. Seconda posta di caccia a levante, in vista dalla strada della rocca.
    ("marsh_reed_hide", 359.6, 113.0, 180, 0.6), ("marsh_boat_skiff", 349.0, 121.0, 30, 0.02),
    ("marsh_alder_b", 348.0, 110.5, 0, 0.0), ("marsh_lily_pads", 345.0, 126.0, 0, 0.02),
    ("marsh_reed_stooks", 364.6, 108.8, 200, 0.4),

    # 11. Lume dei viandanti nel lago basso, davanti alla strada della riva di levante.
    ("marsh_votive_islet", 227.5, 121.0, 20, 0.0), ("marsh_boat_raft", 233.6, 125.4, 60, 0.02),
    ("marsh_candle_raft", 223.0, 126.0, 0, 0.02), ("marsh_lily_pads", 232.0, 118.5, 0, 0.02),

    # 12. Approdo sullo Slow: chi scende il torrente tira su la barca e aspetta gli altri al fuoco.
    ("marsh_upturned_boat", -107.0, 418.6, 190, None), ("marsh_reed_boat", -101.8, 425.6, 100, None, dict(dy=0.29)),
    ("marsh_fire_bowl", -111.8, 421.6, 0, None), ("marsh_tether_stump", -107.6, 424.4, 0, None),
    ("marsh_alder_a", -112.6, 427.0, 250, None), ("marsh_net_frame", -114.6, 418.0, 70, None),

    # 13. Seconda casa-barca, come nella tavola 05: lo scafo vecchio tirato sui pali accanto alla casa a due piani.
    #     Ci si arriva dal molo con due campate; il ballatoio la lega alla casa vicina.
    ("marsh_boat_house", -175.6, 59.8, 0, 0.475),
    ("marsh_pier_4", -172.2, 68.0, 0, 0.465), ("marsh_pier_4", -172.2, 65.2, 0, 0.455),
    ("marsh_catwalk_6", -168.4, 61.6, 90, 0.475), ("marsh_laundry", -172.4, 66.6, 90, 1.06),
    ("marsh_fish_traps", -170.9, 64.4, 30, 1.05), ("marsh_boat_skiff", -177.6, 53.8, 172, 0.02),

    # 14. Campo dei cavatori, come nella tavola della torbiera: dal fuoco al pontiletto, dove il barchino carica la torba.
    ("marsh_jetty_narrow", -40.2, 257.6, 43, 0.3), ("marsh_jetty_narrow", -42.9, 254.7, 43, 0.29),
    ("marsh_boat_skiff", -41.0, 253.0, 133, 0.02), ("marsh_mooring_cluster", -45.4, 252.0, 40, 0.0),
    ("marsh_lamp_crook", -38.0, 260.2, 200, None), ("marsh_net_frame", -36.4, 257.6, -45, None),
    ("marsh_gouged_stump", -35.2, 258.8, 30, None), ("marsh_stump_step", -32.6, 257.6, 0, None),
    ("marsh_peat_stack", -28.4, 258.4, 20, None), ("marsh_peat_stack", -26.6, 260.0, -15, None), ("marsh_kit_peat", -30.2, 257.0, 60, None),
    ("marsh_eel_rack", -37.4, 262.6, 40, None), ("marsh_basket_stack", -38.9, 260.9, 0, None),

    # 15. Pezzi arrivati con altri lavori (segnavia e ponticelli), qui perche' rigenerare non li perda.
    ("marsh_tether_stump", -544.7, 381.3, 40, 40.77),
    ("marsh_fallen_log2", -117.8, 165.6, 25, 0.34),
    ("marsh_stone_cairn", -343.4, 146.7, 70, 1.44),
    ("marsh_fallen_log2", -349.9, -98.6, -50, 0.23),
    ("marsh_stone_cairn", -452.6, 391.7, 20, 40.99),
    ("marsh_kit_mooring", 139.8, 140.9, 30, 0.1),
    ("marsh_stump_step", -214, 60, 15, 0.95),
    ("marsh_barrel_table", -227, 108, 0, 0.95),
    ("marsh_work_bench", -247, 63, -20, 0.95),
    ("marsh_stump_step", -459.6, -212.6, 35, 0.43),
]


def apply(pieces, height, make_doors):
    """Aggiunge i luoghi e corregge le pose sulla lista dei pezzi, sul posto. `height(x, z)` = suolo del generatore."""
    def find(kind, x, z):
        near = min((math.hypot(p["x"] - x, p["z"] - z), i) for i, p in enumerate(pieces) if p["piece"] == kind)
        if near[0] > 0.5:
            raise SystemExit("extra_still: %s vicino a (%s, %s) non c'e'" % (kind, x, z))
        return near[1]

    for (kind, x, z), change in MOVE:
        pieces[find(kind, x, z)].update(change)
    for kind, x, z in REMOVE:
        pieces.pop(find(kind, x, z))
    for kind, x, z, yaw, y, *more in ADD:
        y = height(x, z) + (0.02 if kind in FLOORED else -0.04) if y is None else y
        entry = dict(piece=kind, x=x, y=round(y, 2), z=z, yaw=float(yaw), sy=1.0, solid=kind not in FLOATING,
                     lift=0.0, pitch=0.0, doors=make_doors(kind))
        for change in more:
            entry["y"] = round(entry["y"] + change["dy"], 2)  # barche in secca: la chiglia poggia, non affonda
        pieces.append(entry)


# Hanno il proprio piano di terra battuta: poggiano a filo del suolo.
FLOORED = ("marsh_reed_hide", "marsh_drying_shed", "marsh_upturned_boat", "marsh_reed_stooks", "marsh_peat_cut")
# Galleggiano o si attraversano: nessuna collisione.
FLOATING = ("marsh_lily_pads", "marsh_candle_raft", "marsh_offering_boats", "marsh_toy_boats", "marsh_reed_bed", "marsh_reed_bed_b")
