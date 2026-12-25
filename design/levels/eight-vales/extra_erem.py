"""Eremo del ciglio (tavola eight-vales-estensione-4-eremo): la casa del campanaro sul bordo orientale della cresta dei pini.

Chi ci vive: un campanaro solo. Dorme e prega nella sala rossa, copia i rotoli delle valli sotto la tettoia, suona la campana quando la
nebbia sale, cosi' chi e' sulla cresta ritrova il sentiero; l'acqua e' la sorgente a ovest, accanto all'orto. Ci si arriva dal sentiero della
cresta (tratto 5): campanella al bivio, sedici metri di gradini nel prato, scalinata a sud. Il ponte di funi porta allo sperone dove si siede a guardare le nuvole.
"""
import math

F = 114.25                                  # quota del lastricato
CX, CZ = 14.0, -97.5                        # origine di mountain_erem_terrace
ZONE = "ridge"

MOVE = [
    # oggetti sparsi che stavano dove ora c'e' il lastricato: restano sulla cresta, lungo l'arrivo
    (("mountain_crag_pinnacle", 21.92, -105.23), dict(x=30.2, z=-117.5)),
    (("mountain_ruin_wall_tree", 19.37, -97.42), dict(x=17.0, z=-78.6, y=109.6)),
    (("mountain_fallen_pieces", 12.58, -100.94), dict(x=18.4, z=-82.6)),
    (("mountain_snow_boulder", 16.81, -103.6), dict(x=3.4, z=-111.0)),
    (("mountain_chime_post", 9.77, -105.02), dict(x=6.6, z=-81.6)),
    (("mountain_snow_patch", 4.71, -104.69), dict(x=12.0, z=-111.0)),
]

CLEAR = [
    (9.0, -68.0, 2.6), (9.4, -71.5, 2.6), (9.8, -75.0, 2.6), (10.0, -78.5, 2.6), (10.0, -82.0, 3.0), (10.0, -86.0, 3.8),     # arrivo
    (7.0, -95.0, 7.0), (14.0, -95.0, 7.5), (20.5, -95.0, 7.0), (8.0, -102.0, 7.5), (15.0, -102.0, 7.5), (21.5, -102.0, 6.5),   # terrazza
    (0.5, -98.5, 6.5), (23.0, -88.0, 5.0), (17.0, -86.0, 4.0), (29.0, -96.0, 7.0), (39.5, -94.5, 11.0), (27.0, -108.0, 5.0), (30.0, -86.0, 7.0), (42.0, -84.0, 8.0),
]

LAMPS, SMOKES = [], []


def spot(u, v):
    """Dalla terrazza (u verso est, v verso nord) alla mappa."""
    return round(CX + u, 2), round(CZ - v, 2)


def objects(ground):
    out = []
    LAMPS.clear()
    SMOKES.clear()

    def put(k, x, z, yaw=0.0, y=None, s=1.0):
        o = dict(k=k, x=round(x, 2), z=round(z, 2), yaw=float(yaw), zone=ZONE)
        if y is not None:
            o["y"] = round(y, 2)
        if s != 1.0:
            o["s"] = s
        out.append(o)

    def on(k, u, v, yaw=0.0, up=0.0, s=1.0):
        put(k, *spot(u, v), yaw, F + up, s)

    def lamp(x, z, y, energy, reach, colour="#FFB060"):
        LAMPS.append([round(x, 2), round(z, 2), round(y - ground(x, z), 2), colour, energy, reach])

    # la terrazza e le sue case
    on("mountain_erem_terrace", 0, 0)
    on("mountain_erem_hall", -4.5, 4.4)
    on("mountain_nook_study", 2.75, 5.35)
    on("mountain_bell_pavilion", 7.35, 0.7)
    on("mountain_incense_burner", -1.5, -0.9, -12)
    # ponte e sperone
    put("mountain_erem_rope_bridge", 29.5, -94.5, 0, F)
    put("mountain_erem_spur", 37.2, -94.5, 0, F - 0.03)
    put("mountain_cliff_pine", 42.3, -96.5, -20, F + 3.0, 1.15)
    put("mountain_cliff_pine", 41.1, -90.7, -70, F - 6.1, 0.95)       # radicati nelle cenge dello sperone
    put("mountain_cliff_pine", 36.8, -91.0, -130, F - 10.1, 1.05)
    put("mountain_moss_lantern", 39.9, -96.9, 30, F + 2.98)
    # vita di ogni giorno
    on("woodpile", -9.15, 4.2, 90)
    on("straw_broom", -8.6, 1.35, 25)
    on("mountain_tablet_rack", -9.05, -5.0, 90)
    on("bench", 1.2, -6.5, 180)
    on("mountain_lantern_pole", 3.2, -6.2, 200)
    on("mountain_lantern_pole", 9.35, -1.35, 180, 0.0, 0.95)
    put("mountain_spring_basin", -0.2, -103.4, 0, ground(-0.2, -101.4) - 0.02)
    put("garden_plot_herbs", -1.6, -96.8, 90)
    put("bucket", 1.9, -100.4, 0)
    # arrivo dal sentiero della cresta
    put("mountain_bell_post", 11.2, -66.6, -40)
    put("mountain_erem_path", 9.5, -68.9, 0, 104.86)
    put("mountain_lantern_pole", 7.3, -76.6, 0, ground(7.3, -76.2) - 0.02)
    for x in (7.7, 12.3):
        put("mountain_moss_lantern", x, -85.6, 0)
    # pini d'altura che incorniciano la vista
    for x, z, yaw, s in ((2.0, -88.4, -30, 1.5), (18.6, -108.0, 200, 1.45), (25.8, -106.6, -15, 1.4), (20.6, -88.4, -35, 1.25), (-4.4, -106.0, 60, 1.3)):
        put("mountain_cliff_pine", x, z, yaw, ground(x, z) - 0.15, s)
    # luci calde e fumo dell'incenso
    x, z = spot(-4.5, 4.6)
    lamp(x, z, F + 2.3, 2.6, 7.0, "#FFA04C")
    for sg in (-1, 1):
        x, z = spot(-4.5 + sg * 2.03, 4.4 - 2.9)
        lamp(x, z, F + 2.6, 1.3, 6.0)
    x, z = spot(1.25, 4.6)
    lamp(x, z, F + 2.1, 1.8, 6.5, "#FFB868")
    for u in (-1.66, 1.66):
        x, z = spot(7.35 + u, 0.7 - 1.25)
        lamp(x, z, F + 2.9, 1.1, 5.5)
    lamp(39.9, -96.9, F + 4.0, 0.9, 5.0)
    x, z = spot(-1.5, -0.9)
    SMOKES.append([x, z, round(F + 1.75 - ground(x, z), 2), 0.34])
    return out
