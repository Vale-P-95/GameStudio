# Pezzo forest_* mancante dalle tavole di Cedar Deep (estensione 5, dettagli 5).
# forest_wall_door: modulo di muro di 2 m con la porta di assi aperta verso l'interno (+Y). Origine al centro a terra, fronte -Y, metri.
# Varco libero 1.29 x 2.25 (Wren e' 1.70 x 0.70). Solo le due superfici del kit (legno e tinte, erba): nessuna superficie condivisa. Prefisso wd_.
WDOOR = {}
WD_WOOD = ('#8E4422', '#9C4E28', '#843E1E', '#A4582C')
WD_DARK = '#5A2A16'
WD_CARVE = '#C27A40'
WD_IRON = '#38343A'


def wd_leaf(mb, R):
    """Anta aperta. Assi lungo X locale dal cardine; il lato con le bandelle e l'anello e' +Y locale (guarda nel varco)."""
    W, H, n = 1.26, 2.19, L3(6, 6, 2)
    for i in range(n):
        cp_box(mb, R, (W * (i + .5) / n, 0, .045 + H / 2), (W / n - .008, .06, H - R.uniform(0, .02)), R.choice(WD_WOOD), long=2, bev=L3(.01, .006, 0))
    for z in (.42, 1.82):
        cp_box(mb, R, (W / 2, -.042, z), (W - .10, .025, .14), WD_DARK, long=0, bev=L3(.006, 0, 0))     # traverse dietro
        if C.lod == 2:
            continue
        cp_flat(mb, [Vector((x, .034, z + dz)) for x, dz in ((0, -.040), (.50, -.028), (.60, 0), (.50, .028), (0, .040))], [(0, 4, 3, 2, 1)], WD_IRON)
        for x in (.09, .42):
            cp_bead(mb, (x, .040, z), .018, '#6A666C')
    if C.lod == 2:
        return
    cp_box(mb, R, (1.06, .038, 1.14), (.09, .012, .15), WD_IRON, long=2, bev=0)
    cp_loop(mb, (1.06, .062, 1.06), .075, .085, .014, WD_IRON, k=L3(10, 7, 5), plane='xz')


def forest_wall_door(R):
    """Muro di assi di cedro con stipiti grossi, architrave intagliato, anta aperta e soglia di pietra piatta."""
    mb = MB()
    for sg in (-1, 1):
        cp_box(mb, R, (sg * .725, 0, 1.125), (.15, .28, 2.29), WD_WOOD[3 if sg < 0 else 1], long=2, bev=.018)        # stipite (luce 1.30)
        for k, x in enumerate((.851, .950)[:L3(2, 2, 1)]):
            w = L3(.098, .098, .199)
            cp_box(mb, R, (sg * (x if C.lod < 2 else .90), 0, 1.25), (w, .18 - .012 * k, 2.52), R.choice(WD_WOOD), long=2, bev=L3(.012, .008, 0))
        cp_box(mb, R, (sg * .825, 0, .09), (.35, .30, .18), WD_DARK, long=0, bev=.016)                              # zoccolo
    # architrave sporgente, assi sopra e trave di coronamento
    cp_box(mb, R, (0, -.012, 2.385), (1.74, .32, .27), '#A4582C', long=0, bev=.022)
    cp_box(mb, R, (0, 0, 2.57), (2.0, .25, .12), WD_WOOD[2], long=0, bev=.018)
    if C.lod < 2:                                                                                                   # intaglio: rombo tra due punte di freccia
        y = -.178
        def quad(p, col=WD_CARVE):
            cp_flat(mb, [Vector((x, y, 2.385 + z)) for x, z in p], [tuple(range(len(p)))], col)
        quad(((-.10, 0), (0, -.085), (.10, 0), (0, .085)))
        y = -.180
        quad(((-.042, 0), (0, -.036), (.042, 0), (0, .036)), WD_DARK)
        for sg in (-1, 1):
            for x0 in (.16, .38):
                a = [(sg * x0, .08), (sg * (x0 + .05), .08), (sg * (x0 + .17), 0), (sg * (x0 + .12), 0)]
                b = [(sg * (x0 + .12), 0), (sg * (x0 + .17), 0), (sg * (x0 + .05), -.08), (sg * x0, -.08)]
                quad(a[::-1] if sg > 0 else a); quad(b[::-1] if sg > 0 else b)
        for z in (1.90, .55):                                                                                       # cardini sullo stipite
            cp_box(mb, R, (.68, .155, z - .0), (.07, .05, .12), WD_IRON, long=2, bev=0)
    with put(mb, .68, .175, 0, 85):
        wd_leaf(mb, R)
    # soglia: tre lastre a filo di terra davanti, una sotto il varco (niente gradino da scavalcare)
    for x, y, w, d, h, c in ((-.42, -.31, .50, .30, .050, '#8A8880'), (.10, -.33, .50, .34, .058, '#969288'), (.55, -.29, .34, .26, .046, '#7E7C76'), (0, -.02, 1.28, .24, .022, '#86827A')):
        cp_puff(mb, R, (x, y, 0), (w, d, h * 2), c, p=5, n=L3(14, 10, 6), m=L3(6, 4, 2), rough=.05, rz=R.uniform(-4, 4) if y < -.1 else 0)
    cp_moss(mb, R, [(-.62, -.34, .035), (-.20, -.45, .02), (.66, -.22, .04), (-.86, -.15, .17), (.90, -.14, .17)], .075)
    cp_moss(mb, R, [(-.74, -.15, .20), (.62, -.45, .02)], .055)
    co_tufts(mb, R, ((-.90, -.20), (-.74, -.36), (.82, -.24), (-.86, .19), (.90, .18)), k=(6, 3, 1))
    return mb, [((-1.0, -.16, 0), (-.65, .16, 2.63)), ((.65, -.16, 0), (1.0, .16, 2.63))]


WDOOR = {"forest_wall_door": ch_seeded(forest_wall_door, 9911)}
BARE.update(WDOOR)                                                                                # erba e muschio gia' messi a mano
