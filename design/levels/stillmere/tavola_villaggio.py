"""Stillmere: il villaggio di palafitte ricomposto sulla tavola 05 (`assets/art/concept/environments/05-stillmere-palafitte.jpg`).

Solo pezzi gia' posati, spostati, girati, scalati o tolti: nessun tipo nuovo, nessuna texture in piu'.
Chi arriva dal molo vede, come nella tavola: il pontile che entra dal basso, un ramo che va alla casa del retaio a sinistra,
lo scafo nero su pali al centro con le due case alte dietro, l'affumicatoio a destra col fronte verso chi arriva, il secondo
scafo in fondo al pontile e la torre storta che spunta dietro. Fra le case resta acqua, con le barche ormeggiate.
gen_layout.py lo chiama per ultimo: il caso della terra non si sposta. Telecamera: occhio (-181; 4,4 sull'acqua; 76), 17 gradi a sinistra
dell'asse del pontile, fov 50.

Il piano dei pontili e' a 1,075 m; i ballatoi di casa del retaio, scafi e affumicatoio a 1,68: ci si sale con una campata in pendenza.
Chi sposta una casa con stanze aggiorna anche stillmere_rooms.json (posto entro 1 m), i paesani e village_fen.py.
"""
import math

DECK = 0.475                                             # zero dei moduli col piano a 1,075
RAMP = dict(y=0.775, pitch=-8.6)                         # campata che sale da 1,075 a 1,68 verso +Z locale

HOUSES = [  # pezzo, x e z di prima -> x, y, z, yaw, pianta, altezza
    (("marsh_house_two", -162.0, 63.98), (-159.3, 0.3, 55.3, -35, 1.3, 1.15)),
    (("marsh_boat_house", -151.0, 63.31), (-148.5, 0.355, 59.1, -60, 1.1, 1.1)),
    (("marsh_smokehouse", -149.0, 79.52), (-148.0, 0.3, 82.0, -95, 1.3, 1.15)),
    # le due case alte: pali piu' lunghi, si entra dalla scala a pioli
    (("marsh_house_small", -158.0, 77.9), (-138.0, 0.11, 53.0, -40, 1.3, 1.6)),
    (("marsh_house_gable", -139.33, 63.03), (-134.0, 0.14, 64.5, -30, 1.3, 1.55)),
    # in fondo al pontile. La torre e' storta gia' nel modello: girata cosi' pende a destra per chi arriva, e la prima rampa
    # guarda il villaggio. Inclinarla ancora romperebbe la salita
    (("marsh_boat_house", -175.6, 59.8), (-125.7, 0.475, 69.0, -80, 1.0, 1.0)),
    (("marsh_watchtower", -125.18, 78.82), (-113.2, -0.47, 75.0, -90, 1.75, 1.75)),
]

REMOVE = [  # chiudevano l'acqua fra il pontile e le case, o stavano dove adesso c'e' una casa
    ("marsh_catwalk_6", -168.4, 61.6), ("marsh_net_rack", -153.8, 75.4),
    ("marsh_laundry", -143.6, 75.3), ("marsh_laundry", -172.4, 66.6), ("marsh_reed_bed", -161.0, 60.5),
    ("marsh_reed_bed", -154.0, 82.5), ("marsh_reed_bed", -143.5, 82.0),
]
MOVE = [
    # ramo del pontile verso la casa del retaio: due campate e quella in pendenza
    (("marsh_pier_4", -168.0, 69.4), dict(x=-162.6, z=68.75, yaw=4)), (("marsh_pier_4", -172.2, 68.0), dict(x=-162.3, z=64.8, yaw=4)),
    (("marsh_pier_4", -172.2, 65.2), dict(x=-162.0, z=60.8, yaw=184, **RAMP)),
    # allo scafo, all'affumicatoio, alla scala della casa col timpano
    (("marsh_pier_4", -154.0, 69.4), dict(x=-152.0, z=67.7, yaw=0)), (("marsh_pier_4", -144.0, 74.6), dict(x=-152.0, z=63.7, yaw=180, **RAMP)),
    (("marsh_pier_4", -149.0, 74.6), dict(x=-154.8, z=78.25, yaw=0, **RAMP)), (("marsh_pier_4", -154.0, 74.6), dict(z=74.85)), (("marsh_pier_4", -162.0, 69.4), dict(x=-136.4, z=69.4)),
    # passerelle di corda verso la casa alta in fondo
    (("marsh_catwalk_6", -156.8, 63.0), dict(x=-143.4, z=65.3, yaw=-14, y=-0.125)),
    (("marsh_catwalk_6", -144.6, 63.0), dict(x=-141.8, z=59.5, yaw=-17, y=-0.125)),
    # attorno al secondo scafo, fino alla torre
    (("marsh_pier_4", -129.59, 74.41), dict(x=-131.3, z=75.0, yaw=225)), (("marsh_pier_4", -158.0, 69.4), dict(x=-127.0, z=76.7)),
    (("marsh_pier_4", -168.0, 74.6), dict(x=-122.7, z=75.7)),
    (("marsh_pier_nets", -130.6, 68.7), dict(x=-119.5, z=72.5, yaw=153)),
    # il banco del pesce sta davanti all'affumicatoio, reti e panni sul ramo del pontile
    (("marsh_fish_rack", -168.0, 75.3), dict(x=-158.0)), (("marsh_net_rack", -168.0, 68.3), dict(x=-163.5, z=65.4, yaw=94)),
    (("marsh_laundry", -156.3, 69.0), dict(x=-161.2, z=66.6, yaw=94)),
    (("marsh_fish_traps", -170.5, 74.9), dict(x=-167.4, z=76.8, y=-0.1)), (("marsh_fish_traps", -160.5, 69.4), dict(x=-158.9, z=66.3, y=-0.1)),
    (("marsh_fish_traps", -159.3, 74.4), dict(x=-152.6, z=84.8, y=1.68, yaw=10)), (("marsh_fish_traps", -170.9, 64.4), dict(x=-166.6, z=61.0, y=-0.1)),
    # barche: la grande di canne in primo piano, due nello specchio d'acqua fra i pontili, le altre fuori dalle case
    (("marsh_reed_boat", -167.0, 63.5), dict(x=-167.4, z=66.8, yaw=-84)), (("marsh_reed_boat", -133.0, 69.0), dict(x=-157.6, z=63.6, yaw=60)),
    (("marsh_reed_boat", -133.5, 76.6), dict(x=-157.3, z=68.0, yaw=28)),
    (("marsh_boat_heron", -163.0, 54.0), dict(x=-168.0, z=55.5, yaw=100)), (("marsh_boat_skiff", -152.0, 86.5), dict(x=-157.5, z=84.5, yaw=95)),
    (("marsh_boat_fisher", -147.0, 84.6), dict(x=-136.5, z=88.5)), (("marsh_boat_heron", -144.0, 88.5), dict(x=-158.0, z=46.5, yaw=20)),
    (("marsh_boat_raft", -153.5, 54.5), dict(x=-150.0, z=49.5)), (("marsh_boat_fisher", -145.0, 56.0), dict(x=-131.0, z=54.0)),
    (("marsh_boat_raft", -124.0, 69.4), dict(x=-120.5, z=62.0)), (("marsh_offering_boats", -156.3, 84.03), dict(x=-158.5, z=89.0)),
    (("marsh_mooring_cluster", -167.0, 56.0), dict(x=-165.9, z=59.0)), (("marsh_mooring_cluster", -149.0, 57.5), dict(x=-146.2, z=51.5)),
    (("marsh_mooring_cluster", -120.5, 71.0), dict(x=-121.5, z=64.6)),
    # canne ai bordi dell'inquadratura e fuori dalle case
    (("marsh_reed_bed", -168.0, 60.0), dict(x=-167.4, z=62.6)), (("marsh_reed_bed_b", -154.0, 60.0), dict(x=-171.4, z=77.4)),
    (("marsh_reed_bed", -147.0, 60.0), dict(x=-155.3, z=57.8)), (("marsh_reed_bed", -129.0, 66.0), dict(x=-131.0, z=60.5)),
    (("marsh_reed_bed", -121.0, 74.0), dict(x=-119.5, z=70.5)), (("marsh_reed_bed", -158.0, 55.0), dict(x=-153.0, z=49.5)),
    (("marsh_reed_bed_b", -119.0, 84.0), dict(x=-110.5, z=83.0)),
]


def apply(pieces):
    """Ricompone il villaggio sulla lista dei pezzi, sul posto. I posti di prima sono quelli dopo extra_still."""
    def find(kind, x, z):
        near = [p for p in pieces if p["piece"] == kind and math.hypot(p["x"] - x, p["z"] - z) < 0.5]
        if not near:
            raise SystemExit(f"tavola_villaggio: {kind} vicino a ({x}, {z}) non c'e'")
        return near[0]

    # prima si trovano tutti, poi si spostano: un posto nuovo puo' cadere su uno vecchio
    houses = [(find(*key), new) for key, new in HOUSES]
    moved = [(find(*key), new) for key, new in MOVE]
    gone = {id(find(*key)) for key in REMOVE}
    for p, (x, y, z, yaw, wide, tall) in houses:
        p.update(x=x, y=y, z=z, yaw=float(yaw), wide=wide, sy=tall)
    for p, new in moved:
        p.update({k: float(v) for k, v in new.items()})
    pieces[:] = [p for p in pieces if id(p) not in gone]
