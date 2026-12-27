"""Scrivenhold: quote delle terrazze e posto di ogni pezzo (viale, canale, piazza della Cancelleria, mercato, giardino, mura).

Misure in metri: X est, Z sud, quota Y. Nel kit la fronte di un pezzo guarda verso +Z con yaw 0, +X con yaw 90, -X con yaw -90.
Il viale sale verso nord su cinque terrazze; il mercato sta a est, su due piani; il giardino dell'orologio ricongiunge i due percorsi.
"""
import math
import random

XW, XE = -15.0, 13.0                    # facciate del viale
XS = 1.5                                # asse della scalea e della Cancelleria
XC = -7.4                               # asse del canale (luce 3,6 m): accosto alla scalea, come nella tavola 07
LANE = -3.6                             # striscia di 1,9 m tra scalea e canale: lampioni e bacheche
BACK = 18.2                             # retro della fila est del viale
#           quota, sud, nord
TERRACES = [(0.0, 88, 56), (1.6, 56, 40), (4.8, 40, 24), (8.0, 24, 8), (12.8, 8, -62)]
# Distretto degli archivi, dietro le file ovest: ogni edificio sta per intero su una terrazza, percio' i salti non cadono dove cadono sul viale.
WEST_TERRACES = [(0.0, 90, 65), (1.6, 65, 48), (4.8, 48, 24), (8.0, 24, 8), (12.8, 8, -62)]
WEST_X = (-51.0, -28.0)                 # dal filo interno delle mura alla schiena dei palazzi
WEST_FLOOR = -21.0                      # le terrazze passano sotto i palazzi del viale: senza, davanti alle loro porte restava una fossa
WEST_GATE = 28.0                        # asse dell'ingresso dal viale: due androni in fila e l'arco del distretto
POSTERN = 72                            # modulo delle mura con la postierla, di fronte alla stazione di posta
BRIDGES = (62, 50, 34, 18)               # ponticelli del canale (z)
HOIST = (-33.0, 10.5)                   # montacarichi dei libri: il ballatoio finisce a filo della terrazza alta
SQUARE = (-21.5, 24.5, -28.5)           # piazza della Cancelleria: facciate ovest, est, nord
WALLS = (-52.0, 88.0, -62.0, 93.5)      # mura: ovest, est, nord, sud
COURT, GARDEN = 1.6, 5.2                # corte alta del mercato, giardino dell'orologio
PLAZA = (37.0, 51.5, 68.0, 83.5)        # piazza bassa del mercato: x0, x1, z0, z1 (quota 0)
ENTRY = (73.0, 79.0)                    # varco dal vicolo al mercato (z)
CITY_HALL = (46.0, 16.8, 6.8)           # Cancelleria: fronte, gronda, profondita' del pieno (occlusione); la guglia sta a 52 m
AQUEDUCT = (35.1, 40.0)                 # piloni a x 19,4 / 27,4 / 42,8 / 47,4
CAMP = (34.0, 196.0)                    # campo fuori le mura
PALAZZI = ("hold_palazzo_800_a", "hold_palazzo_800_b", "hold_palazzo_800_c")
BAY, TALL = "hold_palazzo_800_bay", "hold_palazzo_800_tall"
HIGH = ("hold_palazzo_800_a5", "hold_palazzo_800_c5", "hold_palazzo_800_f5")   # un piano in piu': chiudono il primo tratto del viale
FRONTS = ("hold_archive_front_a", "hold_archive_front_b", "hold_archive_front_c")  # cortile del Grande Archivio


def terrace(z):
    """Quota della terrazza del viale a cui appartiene la riga z."""
    return next((y for y, _, north in TERRACES if z >= north), TERRACES[-1][0])


def level(x, z):
    """Quota della citta' in un punto dentro le mura (senza il canale)."""
    if z > 90:
        return COURT if x >= 62 and z < 91.5 else 0.0                       # il cortile dietro il mercato arriva alle mura
    if WEST_X[0] <= x <= WEST_FLOOR:
        return next((y for y, _, north in WEST_TERRACES if z >= north), WEST_TERRACES[-1][0])
    if x < BACK or z < 3.2:
        return terrace(z)
    if z >= 47.2 and x >= 25.6:
        if PLAZA[0] <= x <= PLAZA[1] and PLAZA[2] <= z:
            return 0.0
        if ENTRY[0] <= z and x < PLAZA[0]:
            return 0.0
        return COURT if x < 64 or z > (55 if x < 73 else 47) else GARDEN
    if x < 25.6:                                                            # vicolo dietro il viale: sale dal varco al giardino
        t = min(1.0, max(0.0, (72 - z) / 32.0))
        return round(4.8 * t * t * (3 - 2 * t), 3)
    t = min(1.0, max(0.0, (x - 25.6) / 6.0))
    return 4.8 + (GARDEN - 4.8) * t


def drop(y):
    """Quanto sta l'acqua sotto la strada nel tratto di canale alla quota y."""
    return 0.75 if y == 0 else 1.27


def canal(x, z):
    return abs(x - XC) <= 1.6 and 8 < z <= 91


class Placer:
    def __init__(self):
        self.items, self.rng = [], random.Random(1213)

    def put(self, kind, x, z, yaw=0.0, y=None, s=None, zone="city"):
        item = dict(k=kind, x=round(x, 2), z=round(z, 2), yaw=round(yaw, 1), zone=zone, y=round(level(x, z) if y is None else y, 3))
        if s:
            item["s"] = round(s, 2)
        self.items.append(item)

    def row(self, kinds, x, zs, yaw, y=None):
        """Fila di palazzi lungo Z, mai due uguali accanto."""
        for i, z in enumerate(zs):
            self.put(kinds[i % len(kinds)], x, z, yaw, terrace(z) if y is None else y)


def avenue(p):
    a, b, c = PALAZZI
    a5, c5, f5 = HIGH
    west = [84, 76, 68, 60, 52, 44, 36, 28, 20, 12, 4]
    for z, kind in zip(west, (b, TALL, a5, f5, c5, a5, TALL, BAY, c, a, b)):   # facciate mai uguali accanto, gronde a quote diverse
        p.put("hold_palazzo_800_arch" if z == WEST_GATE else kind, XW - 2.6, z, 90, terrace(z))
    for z, kind in zip(west, (BAY, None, TALL, a5, c5, f5, a5, None, BAY, b, TALL)):
        p.put(kind or "hold_palazzo_800_arch", XE + 2.6, z, -90, terrace(z))
    for i, z in enumerate(west):                                             # schiena contro schiena: la fronte guarda il distretto degli archivi e sta alla sua quota
        p.put("hold_palazzo_800_arch" if z == WEST_GATE else (c, a, b)[i % 3], XW - 9.4, z, -90, level(WEST_X[1], z))
    for z in (22.5, 19.5, 16.5, 13.5, 10.5, 7.5, 4.6):                       # sotto il retro delle case alte: muro verso il vicolo
        p.put("hold_rampart_300", BACK + (0.2 if z > 9 else 1.1), z, 90, 4.8)   # dietro le botteghe resta stretto
    p.put("hold_rampart_pier", BACK + 1.1, 9.4, 90, 4.8)
    for z in (5.0, 7.2):                                                     # sotto l'ultima casa il vicolo sta 8 m piu' in basso: secondo ordine
        p.put("hold_rampart_480", BACK + 0.65, z, 90, 8.0)
    # le due gallerie coperte della tavola 07: la seconda sta 3 m piu' bassa sul suo terrazzo, col piano al terzo piano dei palazzi
    p.put("hold_sky_gallery_long", XW, 56, 90, 2.8)
    p.put("hold_sky_gallery_long", XW, 24, 90, 5.0)
    for (low, south, north), (high, _, _) in zip(TERRACES, TERRACES[1:]):
        step = round(high - low, 1)
        tag = {1.6: "160", 3.2: "300", 4.8: "480"}[step]
        wall = "hold_rampart_" + tag
        pier = {1.6: "hold_rampart_pier_160", 3.2: "hold_rampart_pier", 4.8: "hold_rampart_pier_480"}[step]
        lamp = wall if step == 1.6 else wall + "_b"
        if step == 1.6:                                                      # la riva ovest sale con la sua gradinata, come nella tavola
            p.put("hold_plaza_stairs", -12.3, north + 2.9, 0, low)
            p.put(pier, -14.6, north, 0, low)
        else:
            p.put(lamp, -13.5, north, 0, low)
            p.put(wall, -11.3, north + 0.03, 0, low)
        if step == 4.8:
            p.put("hold_canal_mouth", XC, north, 0, low)
        else:
            p.put("hold_lock_" + ("160" if step == 1.6 else "320"), XC, north, 0, low)
        p.put(pier, -4.0, north, 0, low)
        p.put(pier, 6.52, north, 0, low)
        p.put(wall, 8.5, north, 0, low)
        p.put(lamp, 11.5, north, 0, low)
        flights = round(step / 1.6)
        for f in range(flights):
            foot = north + 3.35 + 5.2 * (flights - 1 - f)
            p.put("hold_grand_stairs", XS, foot, 0, low + 1.6 * f)
            if f:
                p.put("hold_stair_block_" + ("160" if f == 1 else "320"), XS, foot + 1.6, 0, low)
    for y, south, north in TERRACES[:-1]:
        for z in range(south - 2, north, -4):
            bridge = z in BRIDGES
            p.put("hold_canal_400" + ("_rail" if y == 0 else "") + ("_bridge" if bridge else ""), XC, z, 0, y)
            p.put("hold_flags_400", -13.7, z, p.rng.choice((0, 90, 180, 270)), y - 0.02)
            for x in (9.0, 11.2):                                     # marciapiedi di lastre, carreggiata di cubetti
                p.put("hold_paving_grey", x, z, p.rng.choice((0, 90, 180, 270)), y - 0.02 - (0.03 if x == 11.2 else 0))
            for x in (-1.6, 2.4):
                p.put(p.rng.choice(("hold_cobbles_400", "hold_cobbles_400_b")), x + 0.6, z, p.rng.choice((0, 180)), y)
            p.put("hold_cobbles_400", 5.0, z, 180, y - 0.012)
            p.put("hold_kerb_400", -3.2, z, 0, y)
            p.put("hold_kerb_400", 7.0, z, 180, y)
    p.put("hold_sluice_house", XC, 88, 180, 0)
    # tavola 207: l'acquedotto parte dalle case del viale, scavalca il vicolo delle botteghe e porta l'acqua al giardino e al mercato.
    # Sul viale stava in asse e copriva la Cancelleria. Le mescite con le tende rosse stanno sotto le case di destra
    p.put("hold_aqueduct", *AQUEDUCT, 0, 4.8)
    for i, z in enumerate((68, 60, 45, 37, 13)):             # non davanti agli androni (z 76 e 28)
        p.put("hold_tavern_" + "ab"[i % 2], XE - 0.75, z, -90, terrace(z))
    warm = [(XE - 1.8, z) for z in (68, 60, 45, 37, 13)] + [(AQUEDUCT[0] - 7.7, 41.8), (AQUEDUCT[0] + 7.7, 41.8)]  # mescite e pile
    # tavole 201 e 203: insegne sopra le botteghe, bucato nel vicolo di ponente, tende a righe, colonne con la campana e cippi
    for i, z in enumerate((81, 72, 56, 49, 33, 22, 9)):
        p.put("hold_sign_" + ("book", "key", "boot", "mug", "anvil")[i % 5], XE - 0.75, z, -90, terrace(z) + 3.6)
    for i, z in enumerate((72, 49, 22)):
        p.put("hold_awning_blue", XE - 0.75, z, -90, terrace(z) + 2.9)
    for z in (66, 52, 34):                                                   # nel vicolo dietro le case di levante
        p.put("hold_laundry", 22.0, z, 0, level(22.0, z) + 4.6)
    for z in (84.6, 30):
        p.put("hold_bell_post", LANE - 0.4, z, 90, terrace(z))
        p.put("hold_chain_stones", LANE - 0.4, z - 3.4, 90, terrace(z))
    # tavole 202 e 200: edicole votive sulle facciate di ponente, forzieri sigillati e bracieri lungo il viale
    for z in (68, 20):
        p.put("hold_shrine", XW + 0.75, z, 90, terrace(z))
    for z in (78, 45, 11):
        p.put("hold_chest_stack", XW + 1.2, z, 90, terrace(z))
    for z in (73, 53, 41):
        p.put("hold_brazier", XW + 0.9, z, 0, terrace(z))
    for z in (68, 20):
        p.put("hold_ash_basin", XW + 1.4, z - 1.7, 0, terrace(z))
    for z, kind in zip((78, 45, 11), ("hold_papers", "hold_scales", "hold_papers")):   # sul forziere piccolo di ogni pila
        p.put(kind, XW + 1.16, z - 0.5, 90, terrace(z) + 0.46)
    # tavola 204: chiatte sull'acqua, lampioni sulla riva ovest e paletti lungo il parapetto
    quay = []
    for i, z in enumerate((79, 62, 44, 28, 13)):                             # lontane da ponti e chiuse
        p.put("hold_barge", XC + (0.45 if i % 2 else -0.45), z, 180 * (i % 2), level(XC + 3.0, z) - drop(level(XC + 3.0, z)) - 0.03)
    for y, south, north in TERRACES[:-1]:
        for z in range(south - 4, north, -12):
            if min(abs(z - b) for b in BRIDGES) > 2:
                p.put("hold_street_lamp", XC - 3.0, z, 90, y)
                quay.append((XC - 3.0, z))
        for z in range(south - 6, north, -8):
            if y and min(abs(z - b) for b in BRIDGES) > 2:                    # nel primo tratto ci sono gia' le colonnine della ringhiera
                for dx in (-2.55, 2.55):
                    p.put("hold_bollard_iron", XC + dx, z, 0, y)
    # lampioni ai due lati della scalea, bacheche ai piedi, siepi a palla, paletti lungo il canale. Il primo tratto, davanti alla prima
    # rampa, resta sgombro: e' il punto da cui si vede tutto il viale (tavola 07)
    lamps = []
    for z in (84, 77, 70.5, 57.8, 53, 47.5, 42.6, 37, 31.5, 26.6, 21, 15.5, 10.6, 5, 0):
        close = 8 < z < 60
        for x in (LANE if close else -4.2, 6.6 if close else 7.7):
            if z == 70.5 and x < 0:
                continue
            p.put("hold_street_lamp", x, z, 90 if x < 0 else -90)
            lamps.append((x, z))
    for z in (60.0, 52.7, 37.4, 23.1):
        p.put("hold_notice_board", LANE - 0.5, z, 20)
    for x, z in ((7.4, 61.9), (9.4, 45), (9.4, 13)):                         # a z 29 sbuca il passaggio dal giardino
        p.put("hold_notice_board", x, z, -20)
    for x, z, s_ in ((-11.2, 64.6, 1.35), (8.1, 64.8, 1.25)):                 # le due siepi del primo piano della tavola
        p.put("hold_topiary_a", x, z, 40, s=s_)
    for z in (80.5, 41.4, 25.4, 9.4):
        p.put("hold_topiary_a", -13.0, z, p.rng.uniform(0, 360), s=p.rng.uniform(1.15, 1.4))
        p.put("hold_topiary_a", 11.4, z, p.rng.uniform(0, 360), s=p.rng.uniform(1.15, 1.4))
    p.put("hold_topiary_a", -11.2, 46.4, 0, s=1.2)
    doors = [(XW + 0.75, 58.0), (XW + 0.75, 48.0)]                           # lanterne ai portoni della riva ovest
    for x, z in doors:
        p.put("hold_wall_lantern", x, z, 90, terrace(z) + 3.3, s=1.5)
    p.put("bench", 11.4, 73, -90)
    p.put("bench", 11.4, 48.5, -90)
    p.put("hold_handcart", 10.9, 68, 200)
    p.put("crate_empty", 11.5, 43.4, 30)
    p.put("barrel", 11.6, 44.6, 0)
    # le luci aggiunte sono accenti vicini: (energia, portata, distanza a cui si spengono). Portata corta = meno costo in QHD
    taverns, piers = warm[:-2], warm[-2:]
    return (lamps + [(x, z, 5.5, 9.0, 45.0) for x, z in quay] + [(x + 1.2, z, 6.5, 10.0, 60.0) for x, z in doors] + [(x, z, 6.5, 9.0, 40.0) for x, z in taverns[::2]]
            + [(x, z, 8.0, 10.0, 60.0) for x, z in piers])


def archive_yard(p):
    """Il cortile del Grande Archivio (concept 205): il cantiere sta contro i muri, il centro resta libero per l'arena."""
    west, east, north = SQUARE
    wx, ex, nz = west + 0.12, east - 0.12, -29.3                             # fili delle facciate
    y = TERRACES[-1][0]
    for k, z in (("hold_scaffold_a", -8.5), ("hold_scaffold_b", -19.0), ("hold_bales_a", -22.4), ("hold_bales_c", -0.6)):
        p.put(k, wx, z, 90, y)
    for k, z in (("hold_bales_b", 2.6), ("hold_scaffold_b", -3.6), ("hold_scaffold_a", -15.6), ("hold_bales_c", -21.0)):
        p.put(k, ex, z, -90, y)
    p.put("hold_timber_frame", -11.3, -30.15, 0, y)
    p.put("hold_bales_b", -15.4, -28.7, 0, y)
    p.put("hold_archive_crane", 18.6, nz, 0, y, s=1.3)
    p.put("hold_bales_c", 22.6, nz, 0, y)
    for x, z in ((-16.4, -7.5), (-16.4, -16.5), (19.4, -7.5), (19.4, -16.5)):
        p.put("hold_bollard_seal", x, z, 90, y)
    for x in (-7.6, -6.4, 9.4, 10.6):
        p.put("hold_bollard_iron", x, 6.6, 0, y)
    for x, yaw in ((wx, 90), (ex, -90)):
        for z in (-2.4, -13.0, -23.0):
            p.put("hold_wall_lantern", x, z, yaw, y + 3.3, s=1.5)
        for z in (-25.8, 1.4) if yaw < 0 else (1.4,):
            p.put("hold_archive_banner", x + (0.2 if yaw > 0 else -0.2), z, yaw, y + 9.2)
    p.put("hold_square_inlay", XS, -10.0, 0, y + 0.034)
    return [(wx + 1.9, -8.5), (ex - 1.9, -15.6), (18.4, -25.2), (-12.4, -25.6), (XS - 3.6, -27.6), (XS + 3.6, -27.6)]


def square(p):
    west, east, north = SQUARE
    fa, fb, fc = FRONTS
    p.put("hold_chancellery", XS, -35.2, 0)                                  # palazzo della tavola 07: portico a z -26, gradini fino a z -24, ali a -31,7, padiglioni a -29,6
    for dx, dz, yaw in ((0, 3.93, 0), (3.43, 0.5, 90), (-3.43, 0.5, -90)):   # quadranti sulla torre: uno in asse al viale, due verso il mercato e gli archivi
        p.put("hold_chancellery_clock", XS + dx, -35.2 + dz, yaw, y=12.8 + 30.45, s=1.4)
    for x in (*range(-20, -4, 4), *range(8, 25, 4)):                         # lastre fino al filo delle ali
        p.put("hold_flags_400", x + 0.5, -30, 0, 12.822)
    for i, z in enumerate((-4, -12, -20, -28)):
        p.put((fc, fa, fb, "hold_arch_gate")[i], west - 2.6, z, 90)            # a z -28 si passa al mercato dei libri
        p.put((fb, fc, fa, fc)[i], east + 2.6, z, -90)
    for x in (-32, -24, 26, 34):                                             # tetti dietro la Cancelleria
        p.put(p.rng.choice(PALAZZI), x, -44, 0)
    for x in (-14.5, -6.5, 1.5, 9.5, 17.5):
        p.put(p.rng.choice(PALAZZI), x, -52, 0)
    for z in range(6, -28, -4):
        for x in range(-20, 25, 4):
            if z > 0 and not -13 < x < 12:
                continue
            middle = -15 < x < 17                                            # stessa serie di sorteggi di prima: il resto della citta' non cambia
            p.put(p.rng.choice(("hold_flags_400", "hold_flags_400_b")) if middle else "hold_flags_400", x + 0.5, z, p.rng.choice((0, 180)), 12.822)
    lamps = [(x, z) for x in (-16.5, 19.5) for z in (-3, -12, -21)] + [(-6.0, -23.6), (9.0, -23.6), (-1.9, -22.4), (4.9, -22.4)]
    for x, z in lamps:
        p.put("hold_street_lamp", x, z, 90 if x < 0 else -90)
    return lamps + archive_yard(p)


def market(p):
    """La tavola 08 e' disegnata dall'angolo sud-ovest della piazza bassa, verso nord-est: fontana in mezzo, due scale che scendono dai muri
    nord ed est, dietro la casa a graticcio, la terrazza sui portici, la torre dell'orologio e la fila bassa di levante."""
    x0, x1, z0, z1 = PLAZA
    put, turn = p.put, p.rng.uniform
    # nord: case d'angolo, bottega della fornaia, terrazze che si aprono sul giardino, portici
    put("hold_corner_house", 30.4, 49.0, 0, COURT)
    put("hold_terrace_400_stair", 36.3, 49.6, 0, COURT)
    put("hold_stairs_360", 36.3, 58.9, 0, COURT)
    put("hold_timber_house", 41.4, 50.1, 0, COURT)
    put("hold_wing_400_dormer", 46.3, 49.6, 0, COURT)
    put("hold_terrace_400_stair", 50.3, 49.6, 0, COURT)
    put("hold_stairs_360", 50.3, 58.9, 0, COURT)
    put("hold_terrace_400", 54.3, 49.6, 0, COURT)
    put("hold_corner_house", 59.6, 49.0, 0, COURT)
    # angolo di nord-est: casa a graticcio, terrazza su due arcate con la sua scala, torre dell'orologio alle spalle
    put("hold_timber_house", 55.0, 54.6, 0, COURT)
    for z in (59.1, 63.1):
        put("hold_terrace_400", 55.2, z, -90, COURT)
    put("hold_stairs_360", 55.9, 72.0, 0, COURT)
    for x, z in ((53.6, 64.4), (53.6, 58.0)):
        put("hold_topiary_a", x, z, turn(0, 360), COURT + 3.6, 0.9)
    put("hold_clock_tower", 69.4, 49.0, 180, GARDEN)                         # sale dal giardino e spunta dietro le case del mercato
    # ovest ed est: ali su portico, aperte dove danno sul mercato
    for i, z in enumerate((55, 59, 63, 67, 71)):
        put(("hold_wing_400_a", "hold_wing_400_gate", "hold_wing_400_dormer", "hold_wing_400_a")[i % 4], 28.0, z, 90, COURT)
    put("hold_wing_end", 28.0, 73, -90, COURT)
    for x in (26.6, 29.6):                                                   # la testata poggia sul muro della corte, non sull'aria
        put("hold_plaza_wall_300", x, 73.6, 0, 0.0)
    put("hold_plaza_pillar", 31.1, 73.4, 0, 0.0)
    for i, z in enumerate((81.6, 85.6)):
        put(("hold_wing_400_shop", "hold_wing_400_a")[i], 28.0, z, 90, 0.0)
    put("hold_wing_end", 28.0, 79.6, 90, 0.0)
    for i, z in enumerate((55, 59, 63, 67, 71)):
        put(("hold_wing_400_a", "hold_wing_400_a", "hold_wing_400_a", "hold_wing_400_shop", "hold_wing_400_dormer")[i], 60.0, z, -90, COURT)
    put("hold_corner_house", 60.8, 77.8, -90, COURT, 1.06)                    # la casa grande che chiude la tavola a destra
    put("hold_wing_400_gate", 60.0, 83, -90, COURT)
    # sud: botteghe basse contro le mura; a ponente il loggiato del riposo, 3,6 m sopra la piazza: da qui si vede la tavola
    for i, x in enumerate((45, 49, 53)):
        put(("hold_wing_400_a", "hold_wing_400_shop", "hold_wing_400_gate")[i], x, 86.4, 180, 0.0)
    put("hold_corner_house", 58.6, 87.0, 180, COURT)
    put("hold_terrace_400_stair", 33.0, 89.6, 180, 0.0)
    put("hold_stairs_360", 33.0, 80.3, 180, 0.0)
    for x in (37.0, 41.0):
        put("hold_terrace_400", x, 89.6, 180, 0.0)
    for x, z, yaw in ((31.0, 89.0, 90), (31.0, 90.9, 90)):
        put("hold_rampart_300", x, z, yaw, 0.45)
    put("bench", 39.0, 91.2, 180, 3.6)
    # muri della piazza bassa, alti 1,6 m, con le due scale e i pilastri d'angolo
    nx, ez = 47.2, 76.4                                                      # assi delle due scale
    for i, x in enumerate((38.5, 41.5, nx - 3.35, nx + 3.35)):
        put("hold_plaza_wall_300_b" if i == 1 else "hold_plaza_wall_300", x, z0 + 0.02 * (i % 2), 0, 0.0)
    put("hold_plaza_stairs", nx, z0 + 2.9, 0, 0.0)
    for x in (nx - 2.25, nx + 2.25):
        put("hold_plaza_pillar", x, z0 - 0.1, 0, 0.0)
    for i, z in enumerate((69.5, ez - 3.35, ez + 3.35, 82.1)):
        put("hold_plaza_wall_300_b" if i == 1 else "hold_plaza_wall_300", x1 + 0.02 * (i % 2), z, -90, 0.0)
    put("hold_plaza_stairs", x1 - 2.9, ez, -90, 0.0)
    for z in (ez - 2.25, ez + 2.25):
        put("hold_plaza_pillar", x1 + 0.1, z, -90, 0.0)
    put("hold_plaza_wall_300_b", x0, 69.5, 90, 0.0)
    put("hold_plaza_wall_300", x0 + 0.02, 71.4, 90, 0.0)
    put("hold_plaza_pillar", x0, 72.8, 90, 0.0)
    for i, x in enumerate((35.5, 32.5)):
        put("hold_plaza_wall_300", x, 73.0 + 0.02 * i, 0, 0.0)
    for c in ((x0, z0), (x1, z0)):
        put("hold_plaza_pillar", c[0], c[1], 0, 0.0)
    # muretti di ponente e di mezzogiorno: separano la piazza dal cortile di scarico davanti alle botteghe; si entra fra i pilastri
    put("hold_plaza_wall_300", 39.6, 80.4, -90, 0.0)
    for i, x in enumerate((41.0, 44.0, 47.0, 50.0)):
        put("hold_plaza_wall_300", x, 82.0 + 0.02 * (i % 2), 0, 0.0)
    # il mercato: banchi a righe attorno alla fontana, merce a terra fra l'uno e l'altro
    put("hold_fountain", 45.2, 75.6, 0, 0.0, 0.72)
    for k, x, z, yaw, y in (("bread", 42.2, 72.0, 60, 0), ("greens", 40.9, 77.0, 30, 0), ("books", 44.3, 79.8, -30, 0), ("cloth", 48.4, 80.2, 180, 0), ("bread", 50.3, 71.4, -70, 0), ("greens", 43.1, 69.6, 0, 0),
                            ("greens", 46.1, 55.6, 0, COURT), ("bread", 51.9, 62.9, -90, COURT), ("cloth", 32.0, 68.6, 90, COURT), ("greens", 32.0, 64.4, 90, COURT), ("bread", 42.6, 65.4, 180, COURT)):
        put("hold_stall_" + k, x, z, yaw, y, 0.85 if (k, y) in (("books", 0), ("cloth", 0)) or z == 77.0 else None)   # i tre del primo piano, piccoli come nella tavola
    put("well_roofed", 32.8, 58.4, 20, COURT)
    put("well_roofed", 46.5, 63.9, 20, COURT)
    for x, z, yaw, y in ((53.2, 79.6, 70, COURT), (56.4, 82.4, 90, COURT), (34.8, 71.0, 80, COURT), (36.4, 84.9, 10, 0.0)):
        put("hold_handcart", x, z, yaw, y)
    for x, z, y in ((50.2, 66.9, COURT), (52.6, 73.0, COURT), (52.6, 82.4, COURT), (36.7, 65.8, COURT), (35.0, 66.6, COURT), (31.8, 71.6, COURT),
                    (39.0, 55.4, COURT), (43.6, 55.6, COURT), (48.2, 55.4, COURT), (57.6, 74.4, COURT), (32.2, 83.3, 0)):
        put(p.rng.choice(("hold_topiary_a", "hold_topiary_a", "hold_topiary_b")), x, z, turn(0, 360), y, turn(0.95, 1.2))
    for k, x, z, y in (("sack_pile", 41.1, 70.2, 0), ("basket", 43.9, 71.3, 0), ("crate_apples", 40.7, 74.2, 0), ("crate_apples", 44.4, 77.9, 0), ("basket", 48.0, 78.3, 0), ("basket", 43.4, 75.0, 0), ("barrel", 40.6, 79.6, 0),
                       ("crate_empty", 43.2, 80.2, 0), ("barrel", 47.9, 80.9, 0), ("sack_pile", 47.6, 79.3, 0), ("barrel_water", 50.6, 82.9, 0), ("basket", 50.6, 73.6, 0), ("crate_empty", 38.3, 69.0, 0),
                       ("bench", 37.8, 62.6, COURT), ("bench", 46.6, 61.4, COURT), ("crate_apples", 44.6, 54.8, COURT), ("crate_empty", 51.6, 54.4, COURT), ("trough_stone", 56.6, 75.8, COURT),
                       ("sack_pile", 56.5, 80.2, COURT), ("basket", 31.4, 66.5, COURT), ("crate_apples", 31.4, 70.4, COURT), ("barrel", 31.2, 62.4, COURT), ("crate_apples", 51.9, 60.6, COURT), ("barrel", 52.2, 65.2, COURT)):
        put(k, x, z, turn(0, 360), y)
    lamps = [(37.8, 68.4), (54.3, 70.4), (44.2, 60.4), (52.1, 57.6), (32.6, 55.0), (56.8, 78.0)]
    for x, z in lamps:
        put("hold_street_lamp", x, z, 0, 0.0 if z > 68 and x < 51.5 else COURT)
    return lamps


def garden(p):
    """Il giardino dell'orologio, 5,2 m: siepi in fila, aiuole, panche, e le case che lo chiudono."""
    a, b, c = PALAZZI
    for i, x in enumerate((30, 38, 46, 54, 62)):
        p.put((a, TALL, b, BAY, c)[i], x, 5.4, 0, GARDEN)
    high_wall(p, (19.4, 22.4, 24.9), (20.0, 24.0), 4.8)                      # il salto verso le case alte, in cima al vicolo
    for i, z in enumerate((13, 21, 29)):
        p.put((b, a, c)[i % 3], 68.6, z, -90, GARDEN)
    p.put("hold_fountain", 45.4, 21.0, 0, GARDEN)
    for x in (30.5, 35.5, 40.0, 50.8, 55.3, 60.0):
        for z in (15.0, 27.0, 35.0):
            p.put("hold_topiary_b" if x in (35.5, 55.3) else "hold_topiary_a", x, z, p.rng.uniform(0, 360), GARDEN, p.rng.uniform(1.05, 1.3))
    for x, z, yaw in ((39.0, 18.6, 90), (40.6, 17.0, 140), (51.8, 18.6, -90), (51.8, 23.4, -90)):
        p.put("bench", x, z, yaw, GARDEN)
    for x, z in ((32.2, 45.0), (57.6, 38.6)):
        p.put("tree_green", x, z, p.rng.uniform(0, 360), GARDEN, 0.55, "garden")
    p.put("hold_notice_board", 27.0, 21.0, 60)
    for z in range(10, 46, 4):
        for x in (43.4, 47.4):
            p.put("hold_paving_a", x, z, 90, GARDEN - 0.02)
    for x in (*range(20, 42, 4), 51.4, 55.4, 59.4):
        p.put("hold_paving_b", x + (0.4 if x < 42 else 0), 28.0 if x < 30 else 21.0, 0)
    # tavola 206: pergole, aiuole fiorite, graticci d'edera e comignoli accesi sui tetti
    for x, z in ((33.0, 21.0), (57.6, 21.0), (37.6, 31.5), (53.0, 31.5)):
        p.put("hold_pergola", x, z, 0, GARDEN)
    for i, (x, z, yaw) in enumerate(((33.0, 17.5, 0), (60.0, 17.5, 0), (33.0, 24.5, 0), (60.0, 24.5, 0), (29.0, 43.0, 0), (33.0, 39.0, 90), (55.0, 43.0, 0), (60.0, 43.0, 0))):
        p.put("hold_bed_" + "ab"[i % 2], x, z, yaw, GARDEN)
    for x in (30.0, 38.0, 46.0, 54.0, 62.0):
        p.put("hold_trellis", x + 2.4, 8.8, 0, GARDEN)
        p.put("hold_trellis", x - 2.4, 8.8, 0, GARDEN)
    for z in (10.5, 17.0, 25.0):                                              # verde fitto contro le case di levante
        p.put("hold_trellis", 65.2, z, -90, GARDEN)
    for i, x in enumerate((34.0, 42.0, 50.0, 58.0)):
        p.put("hold_bed_" + "ab"[i % 2], x, 10.0, 0, GARDEN)
    for i, x in enumerate((30, 38, 46, 54, 62)):
        p.put("hold_roof_chimney", x + (-2.6, 2.4)[i % 2], 4.6, 0, GARDEN + 16.2)
    for i, z in enumerate((76, 60, 44, 28, 12)):
        p.put("hold_roof_chimney", (XW - 3.4) if i % 2 else (XE + 3.4), z + (2.4 if z == 12 else 0), 90, terrace(z) + 16.2 + (3.1 if z in (60, 44) else 0.0))
    lamps = [(42.0, 14.0), (49.0, 28.0), (28.8, 21.8), (39.6, 40.0), (58.4, 18.0), (24.4, 35.0), (24.4, 53.0)]
    for x, z in lamps:
        p.put("hold_street_lamp", x, z, 0)
    return lamps


def outer(p):
    """Mura, porta coi due basamenti, file di case fuori dal percorso (tetti visti dall'alto)."""
    west, east, north, south = WALLS
    p.put("hold_city_gate", XS, south, 0, 0.0)
    for x in (-7.0, 10.0):
        p.put("hold_guardian_plinth", x, south + 7.2, 0, 0.0)
    for x in range(-48, -10, 8):
        p.put("hold_city_wall_800", x + 2.9, south, 0, 0.0)
    for x in range(16, 88, 8):
        p.put("hold_city_wall_800", x, south, 0, 0.0)
    for z in range(88, -62, -8):
        p.put("hold_mill_postern" if z == POSTERN else "hold_city_wall_800", west, z, -90, terrace(z))
        p.put("hold_city_wall_800", east, z, 90, east_wall(z))
    for x in range(-48, 88, 8):
        p.put("hold_city_wall_800", x, north, 180, 12.8)
    for x, z in ((west, south), (east, south), (west, north), (east, north), (west, 8), (50, south)):
        p.put("hold_wall_tower", x, z, 0, terrace(min(z, 92)) if z < south else 0.0)
    p.put("hold_wall_tower", east, 5.5, 0, GARDEN)                           # a cavallo del salto fra giardino e terrazza alta
    east_row(p)


def east_wall(z):
    """Quota delle mura di levante: dietro il giardino il suolo sta piu' in basso della terrazza del viale."""
    return min(terrace(z), GARDEN) if z >= 8 else terrace(z)


def east_row(p):
    """La fila sotto le mura di levante: ogni casa parte dal suo suolo, i salti hanno un muro e si passano a piedi."""
    a, b, c = PALAZZI
    for i, z in enumerate(range(84, -46, -8)):
        y = COURT if z > 48 else GARDEN if z > 2 else TERRACES[-1][0]
        p.put("hold_palazzo_800_arch" if z == 36 else (b, c, a)[i % 3], 76.0, z, 90, y)   # l'androne unisce il giardino al vicolo delle mura
    high_wall(p, (67.9, 70.9, 72.3), (68.0, 72.0), GARDEN)
    high_wall(p, (79.8, 82.8, 85.6), (80.5, 84.5), GARDEN)
    # 3,6 m fra cortile e giardino: una scala dietro la torre dell'orologio, una nel vicolo delle mura
    for foot, stair, walls, slabs in ((56.0, 66.0, (63.2, 68.7, 71.7), (65.0, 69.0, 72.0)), (48.0, 82.5, (79.9, 85.2), (80.5, 84.5))):
        p.put("hold_stairs_360", stair, foot + 5.6, 0, COURT)
        for x in walls:
            p.put("hold_rampart_480", x, foot + 0.4, 0, GARDEN - 4.8)
        for x in slabs:
            p.put("hold_flags_400", x, foot - 1.7, 0, GARDEN + 0.02)         # chiude il pendio fra il muro e il giardino


def high_wall(p, walls, slabs, low):
    """Muro a due ordini fra il quartiere basso (z >= 4) e la terrazza alta; le lastre chiudono il pendio dietro la balaustra."""
    for x in walls:
        p.put("hold_rampart_300", x, 4.45, 0, low)
        p.put("hold_rampart_480", x, 3.95, 0, 8.0)
    for x in slabs:
        p.put("hold_flags_400", x, 2.2, 0, 12.82)


def quarters(p):
    """Tavole 3, 4 e 6 dell'estensione: cartai a nord-est, scalinata dei lampionai sopra, ronda sulle mura, botteghe."""
    houses = ("hold_paper_house_a", "hold_paper_house_b", "hold_paper_house_c", "hold_paper_loft")
    for row, (z, yaw) in enumerate(((-6.0, 180), (-30.0, 0))):              # due file che si guardano sul cortile delle vasche
        for i, x in enumerate((33.0, 41.6, 50.2, 58.8, 67.4)):
            if row and i == 2: p.put("hold_paper_bindery", x, z - 2.9, yaw, 12.8)     # la bottega in cui si entra: stesso fronte, 12 m di fondo
            else: p.put(houses[(i + 2 * row) % 4], x, z, yaw, 12.8)
    for x, z, k, yaw in ((38, -16, "vat_stone", 0), (43, -16, "vat_stone", 0), (48, -16.5, "vat_wood", 20), (38, -21, "rack", 0), (41, -21, "rack", 0), (44, -21, "rack", 0),
                         (54, -18, "channel", 0), (58, -18, "channel", 0), (62, -18, "channel", 0), (62, -19.8, "wheel_frame", 0), (52, -22, "table", 10), (55.5, -13, "reams", -20),
                         (34, -14, "rag_pile", 30), (35, -22, "rag_basket", 0), (66, -13, "rag_basket", 50), (41, -18.5, "line", 0), (60, -23, "line", 0),
                         (36, -12.5, "vat_wood", -25), (49, -23, "vat_wood", 50), (66, -18, "vat_stone", 90), (38, -24, "rack", 0), (41, -24, "rack", 0), (44, -24, "rack", 0), (66, -23, "rack", 90),
                         (58, -23.5, "table", -5), (64, -12.8, "table", 0), (50, -12.6, "reams", 15), (34.5, -18, "reams", 80), (68, -15, "rag_basket", 0), (46, -12.8, "rag_pile", -40), (52, -12.6, "line", 0), (33.5, -24, "line", 90)):
        p.put("hold_cartai_" + k, x, z, yaw, 12.8 + (2.9 if k == "line" else 0.0))
    for x in (38.0, 50.0, 62.0):                                             # festoni di lanterne sopra il cortile
        p.put("hold_lamp_row", x, -19.0, 90, 12.8 + 4.6)
    p.put("hold_cartai_wheel", 62.0, -19.8, 0, 12.8 + 1.75)
    for i in range(2):                                                       # la scalinata sale verso le mura nord
        p.put("hold_lamp_stair", 46.0, -44.0 - 6.64 * i, 0, 12.8 + 3.0 * i)
    for z in (-52.1, -55.5):                                                 # muri sotto la seconda rampa, che sta 3 m sopra il cortile
        for side in (-1, 1):
            p.put("hold_arch_sill_480", 46.0 + 2.25 * side, z, 90 * side, 10.85)
    for x in (45.35, 46.65):
        p.put("hold_arch_sill_480", x, -57.0, 180, 10.85)
    for x, kind, y in ((37.0, "house", 0.0), (55.5, "workshop", 0.0), (64.5, "house", 0.0)):
        p.put("hold_lamp_" + kind, x, -46.0, 0, 12.8 + y)
    for x, z, k, dz in ((51.0, -41.5, "bench", 0), (58.5, -41.5, "rack", 0), (41.0, -41.5, "casks", 0), (61.5, -41.5, "ladder", 0)):
        p.put("hold_lamp_" + k, x, z, 0, 12.8)
    for i in range(3):
        p.put("hold_lamp_row", 46.0, -40.0 - 4.5 * i, 0, 12.8 + 4.2 + 1.6 * i)
    west, east, north, south = WALLS                                         # sulle mura
    fit = ("brazier", "banner", "wall_lamp", "beacon", "hoarding", "banner", "watchpost", "wall_lamp", "ballista", "brazier", "mangonel", "cauldron")
    for i, x in enumerate(range(-40, 88, 8)):
        p.put("hold_muri_" + fit[i % 12], x, north, 180, 12.8)
    for i, z in enumerate(range(80, -62, -8)):
        p.put("hold_muri_" + fit[(i + 4) % 12], west, 67.0 if z == POSTERN else z, -90, terrace(z))   # la postierla resta libera
        p.put("hold_muri_" + fit[(i + 8) % 12], east, z, 90, east_wall(z))
    for i, x in enumerate((-40, -32, -24, 24, 32, 40, 48)):
        p.put("hold_muri_" + fit[(i * 5) % 12], x, south, 0, 0.0)
    shops = ("inks", "binder", "seals", "lamps", "maps")                     # botteghe nel vicolo dietro il viale
    for i, z in enumerate((68.0, 56.0, 44.0, 20.0, 12.0)):
        p.put("hold_shop_" + shops[i], XE + 5.95, z, 90, level(XE + 6.4, z))
    for x, z, yaw, k in ((XW + 1.3, 36.0, 90, "reading"), (36.0, -38.5, 0, "brazier"), (68.0, -38.5, 0, "bookcart"), (29.0, 9.6, 0, "press"), (66.0, 40.0, -90, "hoist")):
        p.put("hold_ang_" + k, x, z, yaw)
    for x, z, yaw, k in ((XW + 1.2, 24.0, 90, "clerk_desk"), (XW + 1.2, 15.0, 90, "drawer_cabinet"), (XW + 1.2, 6.0, 90, "crate_stack"), (31.0, 10.5, 0, "scroll_tubes_sacks")):
        p.put("hold_" + k, x, z, yaw)


def west_district(p, ground):
    """Tavola 6: a ovest del viale il distretto degli archivi (al posto della fila di palazzi uguali), fuori le mura il borgo della cartiera."""
    def arch(k, x, z, yaw=90, dy=0.0):
        p.put("hold_arch_" + k, x, z, yaw, level(x, z) + dy)
    for k, x, z in (("scholar_c", -39.0, 85.3), ("scholar_a", -39.0, 77.3), ("scholar_b", -39.0, 69.3), ("copy_hall", -39.0, 56.2), ("index_tower", -39.0, 40.0), ("gate", -31.0, WEST_GATE)):
        arch(k, x, z)
    # muri e gradinate tra le terrazze: [z del salto, passo del muro, x della gradinata]
    for z, tag, foot in ((65, "160", -31.4), (48, "300", -31.4), (24, "300", -39.0)):
        rise = 1.6 if tag == "160" else 3.2
        low = level(-40, z + 0.5)
        p.put("hold_arch_steps_" + ("160" if tag == "160" else "320"), foot, z + rise * 2.25, 0, low)
        west_x, east_x = foot - 2.5, foot + 2.5
        for i in range(math.ceil((west_x - WEST_X[0]) / 3.0)):
            p.put("hold_rampart_" + tag, west_x - 1.5 - 3.0 * i, z, 0, low)
        for i in range(math.ceil((WEST_X[1] - 0.3 - east_x) / 3.0)):
            p.put("hold_rampart_" + tag, east_x + 1.5 + 3.0 * i, z, 0, low)
    hx, hz = HOIST                                                          # dal chiostro al mercato dei libri si sale col montacarichi
    p.put("hold_arch_sill_480", hx, 8, 0, 8.0)
    for i in range(6):
        p.put("hold_rampart_480" + ("_b" if i in (1, 4) else ""), hx - 3.25 - 3.0 * i, 8, 0, 8.0)
    p.put("hold_rampart_480", hx + 3.25, 8, 0, 8.0)
    # chiostro sotto il muro della terrazza alta, col giardino di lettura a est del pozzo
    arch("cloister_corner", -46.5, 10.2, 0)
    for z in (13.7, 17.7, 21.7):
        arch("cloister_bay_b" if z == 17.7 else "cloister_bay_a", -46.5, z)
    for x in (-43.0, -39.0):
        arch("cloister_bay_a", x, 10.2, 0)
    arch("cloister_well", -39.0, 17.0, 0)
    for k, x, z, yaw in (("bed_a", -42.3, 14.0, 0), ("bed_b", -35.7, 14.2, 0), ("bed_b", -42.4, 20.0, 0), ("bed_a", -35.4, 20.4, 0), ("tree", -43.6, 21.8, 0), ("tree", -34.0, 21.9, 0),
                         ("bench_a", -43.6, 17.0, 90), ("bench_b", -39.0, 13.2, 0), ("pergola", -31.0, 19.0, 90), ("lectern", -31.0, 16.0, -90), ("bench_b", -29.4, 19.0, -90), ("tree", -29.6, 14.6, 0),
                         ("hedge", -30.0, 22.8, 0), ("hedge", -32.0, 22.8, 0)):
        arch("garden_" + k, x, z, yaw)
    for k, x, z, yaw in (("stall_a", -44, -4, 90), ("stall_b", -44, -11, 90), ("stall_d", -44, -18, 90), ("stall_c", -36, -15, 0), ("bookbarrow", -31.5, -19, 40)):
        arch(k, x, z, yaw)
    arch("foundry", -42.0, -38.0)
    for k, x, z, yaw in (("wax_cauldron_a", -34, -33.5, 0), ("wax_cauldron_b", -34, -38.4, 0), ("wax_rack", -47, -45, 90), ("wax_bench", -37.8, -45.5, 0), ("wax_press", -30.4, -37.6, 90), ("wax_channel", -42, -45.2, 0)):
        arch(k, x, z, yaw)
    arch("scholar_b", -39.0, -52.0)
    lights = [(-30.0, 92.2), (-29.6, 75.0), (-29.0, 60.6), (-42.2, 32.2), (-33.0, 45.6), (-41.6, 23.0), (-36.2, 12.6), (-36.4, 5.6), (-30.0, -9.0), (-38.6, -24.0), (-29.6, -31.4)]
    for x, z in lights:
        p.put("hold_street_lamp", x, z, 0)

    def mill(k, x, z, yaw=90, dy=0.0):                                      # fuori le mura: il terreno decide la quota
        p.put("hold_mill_" + k, x, z, yaw, ground(x, z) + dy, zone="outside")
    mill("house", -66.0, 24.0)
    mill("wheel", -66.0, 24.0 - 4.22, 90, 1.85)
    mill("dryshed", -63.0, 52.0)
    mill("cottage_a", -72.0, 40.0, 100)
    mill("cottage_b", -74.0, 58.0, 80)
    mill("pigeontower", -70.0, 10.0)
    mill("post", -63.0, 70.0)
    for i in range(10):
        mill("fence", -79.0, 14.0 + 3.0 * i)
    for i, (x, z, k) in enumerate(((-60, 14, "vat_stone"), (-60, 33, "vat_wood"), (-59, 58, "rack"), (-59, 62, "rack"), (-69, 30, "table"), (-68, 49, "reams"), (-61, 45, "rag_basket"))):
        p.put("hold_cartai_" + k, x, z, 90 + 7 * i, ground(x, z), zone="outside")
    return lights


def camp(p, ground):
    """Il campo di chi e' arrivato a piedi dalle terre: fuochi, carretti, ceste. Le persone le mette la trama."""
    x, z = CAMP
    p.put("forest_fire_ring", x, z, 0, ground(x, z), zone="camp")
    for k, dx, dz, yaw in (("cart", -6.4, -6.0, 30), ("cart", 5.8, 5.2, -40), ("handcart", 6.8, -2.4, 100), ("bench", -2.6, 1.2, 70), ("bench", 2.4, 1.8, -60), ("basket", -3.4, -2.2, 0), ("sack_pile", -5.0, -1.6, 20),
                           ("barrel_water", 4.8, -4.4, 0), ("crate_apples", -7.6, 1.0, 10), ("hay_bale", 7.4, 1.6, 40), ("hay_bale_b", 8.6, 2.8, 10), ("signpost", -13.0, -7.0, 20)):
        p.put(k, x + dx, z + dz, yaw, ground(x + dx, z + dz), zone="camp")


# Alberi sparsi fuori le mura, sorteggiati una volta e poi fermi: [dorato, x, z, gradi, scala]
FIELD_TREES = [
    (1, 122.28, 53.54, 111.0, 0.87), (0, -219.24, 178.2, 243.0, 0.84), (0, 201.12, -15.6, 164.1, 0.92), (0, -172.97, 193.95, 65.6, 0.71),
    (1, 129.46, -234.13, 218.6, 1.04), (0, 231.28, 225.31, 74.5, 0.86), (0, 48.51, -181.15, 76.4, 0.94), (0, 194.3, 66.4, 303.3, 0.79),
    (1, 107.58, 82.25, 356.8, 1.09), (0, 67.12, 231.72, 233.7, 0.91), (0, -125.76, -189.48, 24.9, 0.87), (0, -186.61, 205.16, 74.3, 0.78),
    (0, 72.68, -193.88, 250.4, 0.93), (1, 226.5, -114.55, 225.0, 1.05), (0, -112.27, 168.27, 323.7, 0.82), (0, 201.01, 80.5, 81.9, 0.71),
    (0, -229.74, -150.62, 86.4, 0.85), (1, 131.32, -116.02, 293.0, 0.95), (0, 227.5, -48.9, 280.8, 0.97), (0, -149.21, 72.98, 13.9, 0.87),
    (1, -45.54, 119.86, 248.9, 0.84), (0, -231.0, 232.09, 45.6, 1.05), (1, -99.35, 133.45, 111.5, 1.02), (0, 127.74, 173.26, 107.2, 1.0),
    (0, -174.01, -121.54, 35.6, 0.71), (0, -174.3, -205.41, 358.6, 0.79), (0, -90.01, -70.24, 308.0, 0.73),
    (1, 107.66, -123.53, 275.7, 0.76), (1, 116.54, -12.54, 239.4, 0.89), (0, -186.42, -0.89, 318.6, 0.92), (0, 100.5, -183.87, 71.9, 1.04),
    (1, -157.89, 199.34, 14.2, 0.84), (1, 189.68, 199.49, 149.2, 1.04), (0, -143.31, 158.29, 92.7, 0.81), (0, 171.01, 115.3, 6.7, 0.99),
    (0, -65.38, -222.83, 346.2, 0.96), (1, 15.85, -97.55, 19.1, 0.72), (1, -7.59, -166.37, 248.8, 1.0), (1, -74.06, -33.63, 246.9, 0.71),
    (0, 66.15, 148.13, 163.2, 0.8), (0, -138.97, -179.68, 41.2, 1.05), (1, -184.92, -229.87, 44.0, 0.79), (0, 215.61, -48.05, 103.9, 0.71),
    (0, 149.11, 52.46, 224.5, 0.95), (0, -144.15, -0.08, 215.7, 0.71), (1, 175.77, -191.62, 44.8, 0.96), (0, 194.11, 216.07, 77.3, 1.06),
    (0, -87.85, -14.75, 160.4, 1.05), (0, 202.71, -0.15, 289.0, 1.09), (0, 139.7, 137.18, 137.5, 0.83), (0, 128.01, -212.4, 71.3, 0.83),
    (1, 90.78, -217.55, 3.1, 0.75), (0, -108.02, -224.93, 252.3, 0.98), (0, 12.15, -233.22, 103.8, 1.03), (0, 46.83, 154.91, 116.6, 0.77),
    (0, -208.37, 200.39, 220.0, 0.9), (0, 223.25, 205.64, 250.3, 0.73), (0, 178.29, -123.56, 211.6, 0.82), (0, -96.76, -143.4, 144.5, 0.78),
    (0, 172.88, 198.24, 80.0, 1.09), (0, 134.03, -148.73, 222.3, 0.87), (0, -99.62, 200.57, 56.6, 0.72), (0, -123.0, 32.64, 338.1, 0.82),
    (0, 120.3, -195.23, 332.8, 0.82), (0, -207.74, -60.98, 276.6, 0.8), (0, -156.09, 149.38, 63.6, 0.8), (0, 64.5, 162.88, 226.9, 0.99),
    (1, -199.76, 233.0, 70.6, 0.94), (0, 131.85, 66.33, 88.3, 1.06), (1, 225.88, 153.22, 283.1, 0.99), (1, -7.68, -111.63, 262.7, 0.71),
    (0, 220.26, 59.15, 135.9, 0.73), (0, 177.29, -174.92, 346.7, 0.72), (0, -210.68, -208.52, 204.4, 0.93),
    (0, -121.54, -172.28, 129.3, 0.86), (0, -227.51, 43.81, 196.3, 0.77), (1, 191.75, -34.24, 49.0, 1.04), (0, 112.61, -92.53, 114.6, 0.8),
    (1, 172.31, 54.82, 334.4, 0.83), (0, -123.1, -148.21, 65.4, 0.72), (0, 120.6, -170.52, 10.8, 0.91), (0, 220.45, 40.67, 287.8, 0.71),
    (0, 115.35, -71.18, 199.7, 0.89), (0, -131.75, 197.46, 141.0, 0.94), (0, -6.32, -144.67, 16.1, 1.05), (0, 173.55, 165.51, 134.0, 0.91),
    (1, 198.8, 230.54, 29.1, 1.06), (0, -72.36, 33.76, 44.7, 1.09), (0, -149.39, -33.76, 287.7, 0.73), (0, -107.41, 114.01, 123.7, 0.96),
]


def objects(ground):
    """Tutti i pezzi e le luci. ground(x, z) = quota del terreno."""
    p = Placer()
    lamps = avenue(p) + square(p) + market(p) + garden(p)
    outer(p)
    quarters(p)
    camp(p, ground)
    lamps += west_district(p, ground)
    for gold, x, z, yaw, s_ in FIELD_TREES:
        p.put("tree_gold" if gold else "tree_green", x, z, yaw, ground(x, z), s_, "fields")
    vary(p)
    ends(p)
    for o in p.items:                                                        # i sassi sporgono 8 cm: affondati, il piede non entra nella pietra
        if o["k"].startswith(("hold_paving", "hold_cobbles", "hold_kerb")):
            o["y"] = round(o["y"] - 0.015, 3)
    # Le lastre chiare sono tolte dal gioco (terreni nuovi): il selciato e' quello del terreno. Restano nel giro dei dadi, cosi' il resto non cambia.
    return [o for o in p.items if o["k"] not in ("hold_paving_a", "hold_paving_b")], lamps


def vary(p):
    """Di ogni palazzo a, b, c ci sono due versioni (porta, stanze accese e retro diversi): in ogni fila si alternano, cosi' lo stesso non torna mai a 24 metri."""
    seen = {}
    for o in p.items:
        if o["k"] in PALAZZI:
            row = (o["k"], o["yaw"], o["x"] if o["yaw"] else o["z"])
            seen[row] = seen.get(row, 0) + 1
            if seen[row] % 2 == 0:
                o["k"] += "2"


def ends(p):
    """Testate di pietra dove una fila di palazzi finisce in vista."""
    rows = [o for o in p.items if o["k"].startswith("hold_palazzo_800")]
    for o in rows:
        turn = math.radians(o["yaw"])
        dx, dz = math.cos(turn), -math.sin(turn)                             # +X del pezzo
        for sg in (1, -1):
            near = [q for q in p.items if q is not o and "hold_" in q["k"] and any(s in q["k"] for s in ("palazzo", "chancellery", "city_wall")) and
                    math.hypot(q["x"] - o["x"] - sg * dx * 7, q["z"] - o["z"] - sg * dz * 7) < 4.6]
            if not near:
                p.put("hold_palazzo_end", o["x"] + sg * dx * 4, o["z"] + sg * dz * 4, o["yaw"] + (0 if sg > 0 else 180), o["y"])


def occluders(items):
    """Scatole piene dentro le case: [centro, misure, yaw]. Nell'androne la scatola parte da sopra la volta."""
    size = {"hold_palazzo_800": (7.9, 13.5, 4.4, 0), "hold_archive_front": (7.9, 12, 4.4, 0), "hold_palazzo_800_a5": (7.9, 16.6, 4.4, 0), "hold_palazzo_800_c5": (7.9, 16.6, 4.4, 0), "hold_palazzo_800_f5": (7.9, 16.6, 4.4, 0), "hold_timber_house": (4.2, 5.6, 4.0, 0), "hold_clock_tower": (2.6, 11, 2.6, 0), "hold_palazzo_800_arch": (7.9, 9.6, 4.4, 3.9), "hold_chancellery_clock": None, "hold_chancellery": (*CITY_HALL, 0), "hold_palazzo_800_bay": (7.9, 12.2, 4.4, 0), "hold_city_wall": (8, 7, 2.2, 0), "hold_wing_400": (4, 2.8, 3.6, 3.5), "hold_corner_house": (6, 7.5, 5.4, 0)}
    out = []
    for o in items:
        key = next((k for k in sorted(size, key=len, reverse=True) if o["k"].startswith(k)), None)
        if key and size[key]:
            w, h, d, up = size[key]
            out.append([[o["x"], round(o["y"] + up + h / 2, 2), o["z"]], [w, h, d], o["yaw"]])
    return out


def falls():
    """Acqua che trabocca dalle chiuse: x, z, quota alta, quota bassa, larghezza."""
    out = []
    for (low, _, north), (high, _, _) in zip(TERRACES[:3], TERRACES[1:4]):
        out.append(dict(x=XC, z=north + 0.24, top=round(high - 1.2, 2), foot=round(low - drop(low) - 0.03, 2), width=1.3))
    return out


def water():
    """Un velo d'acqua per ogni tratto di canale, 1,27 m sotto la strada; 75 cm nel primo, dove la tavola 07 lo guarda dal viale."""
    return [dict(x=XC, y=round(y - drop(y), 2), width=3.7, south=south + (2.6 if south == 88 else 0.0), north=north - (2.6 if north == 8 else 0.0)) for y, south, north in TERRACES[:-1]]


def streaks(lamps):
    """Riflessi dei lampioni del viale: x, quota, z, altezza della luce, z minima e massima del piano su cui il riflesso puo' stendersi."""
    out = []
    for x, z in lamps:
        if not XW < x < 20 or z > 88:
            continue
        y, south, north = next(t for t in TERRACES if z >= t[2])
        out.append([x, y, z, 3.15, north if y < 12 else -29, south])
    return out


def drips(items):
    """Gocce dalle gronde: punta e fianchi delle gallerie, cornici e balconi dei palazzi sul viale. x, quota, z, altezza della caduta."""
    out, rng = [], random.Random(31)
    for o in items:
        if o["k"] == "hold_sky_gallery_long":
            for i in range(9):
                out.append([round(o["x"] + 14.1 - (0 if i < 3 else (i - 2) * 1.7), 2), round(o["y"] + (15.5 if i % 2 else 12.5), 2), round(o["z"] + (rng.uniform(-1.7, 1.7) if i < 3 else 2.4 * rng.choice((-1, 1))), 2), 12.0])
        elif o["k"].startswith("hold_palazzo_800") and o["x"] in (round(XW - 2.6, 2), round(XE + 2.6, 2)):
            side = 1 if o["x"] < 0 else -1
            for i in range(5):
                low = i < 2
                out.append([round(o["x"] + side * (3.45 if low else 3.1), 2), round(o["y"] + (6.8 if low else 12.9), 2), round(o["z"] + rng.uniform(-3.6, 3.6), 2), 6.7 if low else 12.6])
    return out


def puddles():
    """Pozze lungo i cordoli e ai piedi delle scale: x, z, lunghezza, larghezza, gradi."""
    return [[-2.0, 80.6, 2.6, 1.1, 78], [4.6, 76.4, 2.2, 1.3, 20], [-0.6, 71.2, 3.0, 1.2, 8], [5.4, 67.6, 2.4, 1.0, 95], [1.2, 62.4, 3.4, 1.1, 4], [-1.8, 54.2, 2.4, 1.0, 10], [4.8, 51.4, 2.0, 0.9, 80], [2.0, 38.6, 2.4, 0.9, 5],
            [5.2, 22.8, 2.2, 0.8, 5], [-3.2, 1.0, 3.0, 1.4, 30], [6.4, -4.6, 3.6, 1.6, 12], [-7.4, -11.0, 3.2, 1.8, 50], [2.2, -14.4, 4.0, 1.7, -14], [11.0, -17.4, 2.8, 1.4, 35], [-2.6, -20.6, 2.4, 1.2, 0]]


def decks():
    """Lastre invisibili: [larghezza, punto, punto...]. Orli delle terrazze, bordi del canale, terrazze del mercato verso il giardino."""
    out = []
    for (_, _, z), (high, _, _) in zip(TERRACES, TERRACES[1:]):
        for x, width in ((-12.4, 5.2), (4.05, 18.1)):
            out.append([width, [x, high, z - 0.2], [x, high, z - 2.6]])
    middle, width = (WEST_X[0] + WEST_FLOOR) / 2, WEST_FLOOR - WEST_X[0]
    for (_, _, z), (high, _, _) in zip(WEST_TERRACES, WEST_TERRACES[1:]):
        out.append([width, [middle, high, z - 0.2], [middle, high, z - 2.6]])
    for y, south, north in TERRACES[:-1]:
        out.append([1.3, [XC + 2.45, y, south - 0.2], [XC + 2.45, y, north + 0.2]])
        out.append([1.3, [XC - 2.45, y, south - 0.2], [XC - 2.45, y, north + 0.2]])
    for x in (36.3, 50.3, 54.3):
        out.append([4.0, [x, GARDEN, 47.6], [x, GARDEN, 44.8]])
    x0, x1, z0, z1 = PLAZA
    out.append([x1 - x0, [(x0 + x1) / 2, COURT, z0 - 0.2], [(x0 + x1) / 2, COURT, z0 - 2.4]])
    out.append([2.2, [x0 - 1.3, COURT, z0], [x0 - 1.3, COURT, ENTRY[0] - 0.2]])
    out.append([2.2, [x1 + 1.3, COURT, z0], [x1 + 1.3, COURT, z1]])
    out.append([6.4, [33.6, COURT, 70.6], [33.6, COURT, ENTRY[0] - 0.2]])
    return out
