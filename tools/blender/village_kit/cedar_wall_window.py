# Muro di assi con finestra a imposte (tavole estensione 5 e dettagli 5): modulo di 2 m, origine al centro a terra,
# fronte -Y. Testate come forest_wall_planks: mezzo palo a filo di x = +-1, traverse a z = 0,42 e 1,55, alto 2,04.
# Solo materiali del kit ed erba. Prefisso ww_.
WWINDOW = {}
WW_BOARD = ('#8E4A28', '#9C5630', '#7E3E22', '#A45C32')
WW_BEAM, WW_POST, WW_DARK, WW_SILL, WW_IRON = '#6E3820', '#7A3E22', '#341C10', '#A4602E', '#45403E'


def ww_box(mb, R, c, size, col, long=2, bev=.010, rz=0):
    cp_box(mb, R, c, size, col, rz=rz, long=long, bev=bev if C.lod == 0 else 0)


def ww_quad(mb, pts, rect_, col, q=1.):
    with tint(mb, col):
        mb.add(pts, [(0, 1, 2, 3)], [uv(rect_, .5, .5)] * 4, [q] * 4, smooth=False)


def ww_boards(mb, R, x0, x1, z0, z1):
    """Assi verticali tra x0 e x1, ognuna con la testa un poco diversa."""
    n = max(1, round((x1 - x0) / L3(.19, .27, .60)))
    w = (x1 - x0) / n
    for i in range(n):
        top = z1 - (R.uniform(0, .09) if z1 > 1.9 else 0)
        ww_box(mb, R, (x0 + w * (i + .5), R.uniform(-.004, .004), (z0 + top) / 2), (w - .008, .08, top - z0),
               R.choice(WW_BOARD), bev=.012)


def ww_shutter(mb, R, hx_, rz, face):
    """Imposta aperta, incernierata in (hx_, -.128); face = lato locale che resta in vista (+1 o -1)."""
    W, z0, z1 = .385, .90, 1.60
    with put(mb, hx_, -.128, 0, rz):
        n = L3(3, 2, 1)
        for i in range(n):
            ww_box(mb, R, (W * (i + .5) / n, 0, (z0 + z1) / 2), (W / n - .006, .040, z1 - z0), R.choice(WW_BOARD), bev=.007)
        if C.lod == 2:
            return
        for z in (z0 + .10, z1 - .10):
            ww_box(mb, R, (W / 2 - .01, face * .028, z), (W - .05, .018, .065), WW_BEAM, long=0, bev=.005)
            ww_box(mb, R, (.075, face * .041, z), (.19, .009, .030), WW_IRON, long=0, bev=0)


def forest_wall_window(R):
    """Muro di assi di 2 m con finestra a imposte aperte, vetro caldo, mazzetti appesi e davanzale con vasetto."""
    mb = MB()
    X0, Z0, Z1 = .40, .88, 1.62                                    # mezza luce e quote del vano
    # mezzi pali ai capi (uguali al muro di assi): due moduli accostati fanno un palo intero
    for sg in (-1, 1):
        ww_box(mb, R, (sg * .945, 0, 1.005), (.11, .23, 2.07), WP_FRAME, bev=.014)
    # fasciame attorno al vano
    for x0, x1 in ((-.89, -X0 - .05), (X0 + .05, .89)):
        ww_boards(mb, R, x0, x1, -.02, 1.99)
    ww_boards(mb, R, -X0 - .05, X0 + .05, -.02, Z0 - .02)
    ww_boards(mb, R, -X0 - .05, X0 + .05, Z1 + .02, 1.99)
    # traverse sul fronte: quella bassa intera, quella alta si ferma agli stipiti
    ww_box(mb, R, (0, -.072, .42), (1.778, .065, .15), WP_FRAME, long=0, bev=.014)
    for sg in (-1, 1):
        ww_box(mb, R, (sg * .674, -.072, 1.55), (.43, .065, .15), WP_FRAME, long=0, bev=.014)
    if C.lod < 2:
        for x in (-.82, -.30, .14, .82):
            wp_stud(mb, x, -.105, .42 + R.uniform(-.012, .012))
        for x in (-.82, .82):
            wp_stud(mb, x, -.105, 1.55 + R.uniform(-.012, .012))
    # telaio: stipiti e architrave sporgente
    for sg in (-1, 1):
        ww_box(mb, R, (sg * (X0 + .025), -.035, (Z0 + Z1) / 2), (.07, .15, Z1 - Z0 + .06), WW_POST)
    ww_box(mb, R, (0, -.045, Z1 + .075), (1.02, .16, .13), WW_BEAM, long=0, bev=.018)
    # vetro acceso davanti, scuri chiusi sul retro (un poco oltre il vano: nessuna fessura)
    xq, za, zb = X0 + .03, Z0 - .04, Z1 + .04
    ww_quad(mb, [(-xq, .015, za), (xq, .015, za), (xq, .015, zb), (-xq, .015, zb)], FIRE, '#C8742C', .75)
    ww_quad(mb, [(xq, .03, za), (-xq, .03, za), (-xq, .03, zb), (xq, .03, zb)], PLASTER, WW_DARK)
    if C.lod < 2:                                                  # dentro, in controluce: mensola con brocca
        ww_box(mb, R, (.20, .004, 1.04), (.38, .018, .030), WW_DARK, long=0, bev=0)
        cp_turn(mb, '#4A2816', [(.040, 0, .7), (.062, .05, 1.0), (.024, .11, .8), (.032, .13, .8)], (.24, .0, 1.055), n=6)
    ww_box(mb, R, (0, -.012, (Z0 + Z1) / 2), (.040, .035, Z1 - Z0), WW_SILL, bev=.006)
    ww_box(mb, R, (0, -.014, 1.23), (2 * X0, .035, .040), WW_SILL, long=0, bev=.006)
    if C.lod < 2:
        # mazzetti d'erbe appesi in ombra contro il vetro
        for x in (-.27, -.16, .22):
            top = Vector((x, -.035, Z1 - .02))
            low = top + Vector((0, 0, -R.uniform(.20, .26)))
            cord(mb, [top, top.lerp(low, .4)], .006, '#8A6A3A')
            with put(mb, low.x, low.y, low.z):
                cp_turn(mb, R.choice(('#4E6A2C', '#66762E', '#7A6A30')),
                        [(0, -.04, .7), (.050, 0, .9), (.030, .09, 1.0), (.006, .14, .8)], n=L3(6, 4, 4))
        # cerniere sul telaio e scuri sul retro: assicella di traverso
        ww_box(mb, R, (0, .06, 1.25), (2 * X0 + .08, .02, .08), WW_BEAM, long=0, bev=.005)
        for sg in (-1, 1):
            for z in (1.00, 1.50):
                ww_box(mb, R, (sg * (X0 + .005), -.118, z), (.035, .025, .085), WW_IRON, bev=0)
    ww_shutter(mb, R, -X0 - .005, -164, 1)
    ww_shutter(mb, R, X0 + .005, 335, -1)
    # davanzale su due mensole
    ww_box(mb, R, (0, -.145, Z0 - .035), (.98, .23, .065), WW_SILL, long=0, bev=.014)
    if C.lod < 2:
        for sg in (-1, 1):
            cc_beam(mb, R, (sg * .34, -.05, .66), (sg * .34, -.19, .815), .028, WW_BEAM, seg=1)
    # vasetto di coccio con la piantina
    px, py, pz = -.19, -.17, Z0 - .004
    cp_turn(mb, CP_CLAY, [(0, 0, .6), (.052, 0, .8), (.072, .095, 1.05), (.084, .10, 1.2), (.082, .125, 1.1), (.062, .12, .5), (0, .112, .4)],
            (px, py, pz), n=L3(10, 7, 5))
    cushion(mb, R, Vector((px, py, pz + .112)), .060, '#5F7A34')
    for _ in range(L3(16, 8, 3)):
        blade(mb, R, (px + R.gauss(0, .025), py + R.gauss(0, .025), pz + .13), R.uniform(.06, .11), L3(.018, .026, .05),
              R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .8)
    # muschio e ciuffi d'erba al piede e sul davanzale
    if C.lod < 2:
        for x, y, z, s in ((-.70, -.10, .0, .085), (-.48, -.11, .0, .055), (.62, -.10, .0, .090), (.12, .09, .0, .065),
                           (.30, -.19, Z0 - .006, .050), (.39, -.16, Z0 - .006, .035), (-.93, -.04, .0, .060)):
            cushion(mb, R, Vector((x, y, z)), s, R.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
    co_tufts(mb, R, ((-.80, -.16), (-.42, -.14), (.55, -.15), (.86, -.14), (.30, .15), (-.62, .15)), k=(7, 4, 2))
    return mb, [((-1.0, -.115, 0), (1.0, .115, 2.0))]


WWINDOW.update({"forest_wall_window": forest_wall_window})
BARE.update(WWINDOW)                                                  # l'erba ai piedi e' gia' messa a mano
