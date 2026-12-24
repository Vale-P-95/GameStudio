"""Eight Vales, angoli (tavola eight-vales-dettagli-3, approvata il 24/12): mulino alla chiusa, studio sul precipizio, approdo sotto casa, sosta alla fonte.
Fronte verso -Y, origine al centro a terra, metri. Riusa es_ (eight_signs), eg_ (eight_goods), el_ (eight_land), er_ (eight_retreat) ed em_ (eight_market).
Nomi interni col prefisso ek_."""
EK_BAMBOO, EK_JOINT, EK_PAPER, EK_INK, EK_PLASTER = '#C6A65C', '#8E7038', '#EADDBB', '#3A3A40', '#D9CBA8'
EK_WHEEL, EK_GLAZE = '#8A6A42', ('#9A4A2C', '#8A3E26', '#A65A34')


# ---------- primitive
def ek_bamboo(mb, pts, r=.05, col=EK_BAMBOO, joints=True):
    """Canna di bambu' con i nodi."""
    P_ = [Vector(p) for p in pts]
    es_tube(mb, P_, r, col, L3(8, 6, 4))
    if not joints or C.lod == 2: return
    for a, b in zip(P_, P_[1:]):
        d = b-a; n = max(1, int(d.length/.45))
        for i in range(n+1):
            p = a+d*((i+.12)/(n+.24)); es_tube(mb, [p-d.normalized()*.018, p+d.normalized()*.018], r*1.16, EK_JOINT, L3(8, 6, 4), caps=False)


def ek_lash(mb, c, r, k=2, t=.018):
    """Legatura leggera attorno a un palo verticale."""
    c = Vector(c); n = L3(8, 6, 5)
    for i in range(k if C.lod == 0 else 1):
        es_tube(mb, [c+Vector((math.cos(2*math.pi*j/n)*r, math.sin(2*math.pi*j/n)*r, (i-(k-1)/2)*t*2.2)) for j in range(n+1)], t, '#C49A5C', L3(4, 3, 3), caps=False)


def ek_shrub(mb, R, x, y, z, s, k=70):
    """Cespuglio leggero: cuore scuro e foglie a rombo (2 triangoli l'una)."""
    o = Vector((x, y, z+s*.38))
    es_rev_at(mb, x, y, z, ((0, s*.08, .6), (s*.36, s*.22, .7), (s*.40, s*.45, .9), (s*.22, s*.66, 1.), (0, s*.72, 1.1)), L3(8, 6, 4), '#4E7F38')
    for i in range(L3(k, k//2, k//5)):
        a, e = R.uniform(0, 6.28), math.asin(R.uniform(-.55, 1.))
        p = o+Vector((math.cos(a)*math.cos(e)*s*.60, math.sin(a)*math.cos(e)*s*.56, math.sin(e)*s*.46))
        el_leaflet(mb, R, p, s*R.uniform(.11, .15)*L3(1, 1.3, 2.), R.choice(EL_GREENS), R.uniform(0, 6.28), R.uniform(-.06, .08))


def ek_jar(mb, x, y, z, r, h, col, lid=True):
    """Orcio di terracotta smaltata, leggero."""
    n = L3(10, 8, 6) if r > .15 else L3(8, 6, 5)
    es_rev_at(mb, x, y, z, ((0, 0, .6), (r*.62, 0, .65), (r*.95, h*.28, .9), (r, h*.52, 1.15), (r*.80, h*.75, 1.05), (r*.52, h*.86, .8), (r*.64, h*.92, 1.2), (0, h*.92, .7)), n, col, smooth=True)
    if lid: es_rev_at(mb, x, y, z, ((r*.60, h*.92, .7), (r*.56, h*.99, 1.1), (r*.14, h*1.03, 1.2), (r*.10, h*1.09, 1.), (0, h*1.09, 1.)), n, '#7A3420')


def ek_bucket(mb, x, y, z, r, h, rz=0., rx=0., full=None):
    """Mastello a doghe con due cerchi di ferro."""
    n = L3(12, 10, 7)
    with put(mb, x, y, z, rz, rx):
        es_rev(mb, ((0, 0, .6), (r*.86, 0, .75), (r, h, 1.1), (r*.86, h, .8), (r*.80, h*.25, .45), (0, h*.25, .4)), n, '#8A5E38', r=W_PAINT[1])
        for q in (.18, .78): es_rev(mb, ((r*(.86+.14*q)+.008, h*q-.02, .8), (r*(.86+.14*q)+.012, h*q+.02, 1.1)), n, '#3E3A40', r=PLASTER)
        if full: es_rev(mb, ((r*.92, h*.86, .9), (0, h*.93, 1.1)), n, full)


def ek_greens(mb, R, p, r, k, cols=('#5E9A3C', '#86B44A', '#4E7F38')):
    """Mazzo di verdure o foglie."""
    x, y, z = p
    for _ in range(L3(k, k//2, k//5)):
        a, q = R.uniform(0, 6.28), R.random()**.6
        el_leaflet(mb, R, (x+math.cos(a)*q*r, y+math.sin(a)*q*r, z+.08*(1-q*q)+R.uniform(0, .03)), R.uniform(.06, .10)*L3(1, 1.3, 2.), R.choice(cols), R.uniform(0, 6.28), R.uniform(-.02, .06))


def ek_basket(mb, R, x, y, z, r, h, goods=None):
    """Cesto basso: goods = 'greens', 'red' o None."""
    n = L3(10, 8, 6)
    es_rev_at(mb, x, y, z, ((r*.86, 0, .7), (r, h*.55, 1.), (r*1.08, h, 1.25), (r*.90, h*.96, .7), (0, h*.82, .5)), n, '#C99A55')
    if goods == 'greens': ek_greens(mb, R, (x, y, z+h*.85), r*.85, 22)
    elif goods:
        for i in range(L3(7, 5, 3)):
            a = i*2.4; q = r*.70*math.sqrt(i/7)
            em_ball(mb, (x+math.cos(a)*q, y+math.sin(a)*q, z+h*.92+.04*(1-i/7)), r*.28, R.choice(('#C8341C', '#E2551C')), L3(4, 4, 3))


def ek_flowers(mb, R, c, rad, k, col='#F4F0E4'):
    x, y, z = c
    for _ in range(L3(k, k//2, 0)):
        p = Vector((x+R.uniform(-rad, rad), y+R.uniform(-rad, rad)*.6, z+R.uniform(-.1, .1)))
        es_add(mb, [p+Vector((-.035, 0, 0)), p+Vector((0, -.035, .014)), p+Vector((.035, 0, 0)), p+Vector((0, .035, .014))], [(0, 1, 2, 3)], col, 1.15)


def ek_plant(mb, R, x, y, z, s, flowers=True):
    ek_shrub(mb, R, x, y, z, s)
    if flowers: ek_flowers(mb, R, (x, y-s*.45, z+s*.6), s*.4, 9, R.choice(('#F4F0E4', '#F0B8C0', '#F4F0E4')))


def ek_quad(mb, pts, col, k=1.):
    """Foglio piatto visibile dal lato dell'ordine antiorario."""
    es_add(mb, pts, [tuple(range(len(pts)))], col, k)


def ek_coil(mb, x, y, z, r):
    n = L3(10, 8, 6)
    for t in range(L3(2, 1, 1)):
        q = r*(1-.3*t)
        es_tube(mb, [(x+math.cos(2*math.pi*i/n)*q, y+math.sin(2*math.pi*i/n)*q*.9, z+.02*t) for i in range(n+1)], .025, '#C49A5C', 3, caps=False)


# ================================================================ 1. mulino alla chiusa
def ek_wheel(mb, R, r=1.15, w=.42):
    """Ruota ferma: piano XZ, asse lungo Y, origine al mozzo."""
    n = L3(18, 14, 8)
    for y in (-w/2, w/2):
        for rr, t in ((r, .15), (r*.70, .09)):
            P_ = [Vector((math.cos(2*math.pi*i/n)*rr, y, math.sin(2*math.pi*i/n)*rr)) for i in range(n+1)]
            for a, b in zip(P_, P_[1:]):
                d = (b-a).normalized()*.02; es_bar(mb, a-d, b+d, t, .08, EK_WHEEL, R.uniform(.9, 1.15))
        for i in range(8):
            a = 2*math.pi*i/8+.2; es_bar(mb, (0, y, 0), (math.cos(a)*r, y, math.sin(a)*r), .09, .06, '#7A5A38')
            es_dome(mb, (math.cos(a)*r, y+(.045 if y > 0 else -.045), math.sin(a)*r), .045, EG_BRASS, (0, 1 if y > 0 else -1, 0), 5)
    for i in range(L3(14, 12, 8)):
        a = 2*math.pi*i/L3(14, 12, 8)
        with put(mb, math.cos(a)*r*.92, 0, math.sin(a)*r*.92, 0, 0, -math.degrees(a)): er_w(mb, R, (0, 0, 0), (.36, w+.04, .05), '#6E5A36')
    for y, rr in ((-w/2-.06, .22), (w/2+.06, .18)):
        es_tube(mb, [(0, y-.07, 0), (0, y+.07, 0)], rr, '#6E5A36', L3(12, 9, 6))
        es_dome(mb, (0, y-.07, 0), rr*.6, EG_BRASS, (0, -1, 0), 8)
    es_tube(mb, [(0, -w/2-.3, 0), (0, w/2+.35, 0)], .075, '#5A4632', L3(9, 7, 5))


@er_slate
def mountain_nook_mill(R):
    """Angolo del mulino: capanno rosso su zoccolo, ruota di legno e bronzo, canale su cavalletti che cade nella pozza, gradini, passi di pietra, sacchi e ceste."""
    mb = MB(); S, _ = el_rng('mountain_nook_mill')
    T = .55
    # terrazzino e gradini sul fronte sinistro
    el_core(mb, (-1.35, .75, (T-.1)/2), (3.3, 2.3, T-.1))
    el_wall(mb, S, (-3.1, -.45), (.4, -.45), 0, T-.08, .3, .24, (.4, .75), cheap=True)
    el_wall(mb, S, (.3, -.3), (.3, 1.9), 0, T-.08, .26, .24, (.45, .8), cheap=True)
    el_wall(mb, S, (-3.0, 1.9), (-3.0, -.3), 0, T-.08, .26, .24, (.45, .8), cheap=True)
    el_flags(mb, S, -3.15, .45, -.6, 1.95, T, .62, 1., .12, cheap=True)
    ramp = er_stair(mb, S, -2.15, -.58, 1.5, 3, T/3, .32)
    # capanno del mulino
    x0, x1, y0, y1 = -3.0, -1.15, .85, 1.9; top = T+1.75
    el_wall(mb, S, (x0, y1-.12), (x1, y1-.12), T, T+.55, .24, .27, (.4, .7))
    er_w(mb, R, ((x0+x1)/2, y1-.14, T+1.15), (x1-x0-.1, .08, 1.2), '#8A5E3A')
    for i in range(8): er_w(mb, R, (x0+.15+i*.22, y1-.20, T+1.15), (.04, .05, 1.2), ER_DARK, 2)
    for x in (x0, x1):
        for y in (y0, y1): es_red(mb, R, (x, y, T+(top-T)/2), (.15, .15, top-T), chips=1, long=2)
    for y in (y0, y1): es_red(mb, R, ((x0+x1)/2, y, top-.05), (x1-x0+.35, .13, .15), chips=2, long=0)
    with put(mb, (x0+x1)/2, (y0+y1)/2, 0): er_gable(mb, R, (x1-x0)/2+.38, (y1-y0)/2+.42, top+.04, top+.72, 8, 4)
    for i in range(5):                                                              # mazzi di paglia appesi
        x = x0+.3+i*.32; es_rope(mb, [(x, y0+.05, top-.1), (x, y0+.05, top-.3)], .012)
        es_tube(mb, [(x, y0+.05, top-.28), (x, y0+.05, top-.36), (x, y0+.05, top-.30-R.uniform(.28, .42))], [.035, .045, .085], EG_STRAW, L3(7, 5, 3), jit=.3)
    # ruota e incastellatura
    with put(mb, -.45, .25, T+1.0): ek_wheel(mb, R, 1.08, .40)
    for y in (-.12, .66):
        es_wood(mb, R, (-.45, y, T+.55), (.17, .12, 1.1), '#6E4A30', 2)
        for sg in (-1, 1): es_beam2(mb, R, (-.45+sg*.55, y, T), (-.45+sg*.06, y, T+.9), .11, .10, EG_WOOD)
    # canale su cavalletti, versa verso -Y nella pozza
    zc = T+1.45
    for x in (.62, 1.22):
        for y in (.15, 1.55):
            es_wood(mb, R, (x, y, (zc+.45)/2), (.15, .15, zc+.45), '#7A5532', 2, chips=2)
    for y in (.15, 1.55):
        es_wood(mb, R, (.92, y, zc-.14), (.95, .14, .14), '#6E4A30', 0)
        es_wood(mb, R, (.92, y, zc+.42), (.85, .10, .10), EG_WOOD, 0)
        ek_lash(mb, (.62, y, zc-.14), 0.097, 2, .018)
    er_w(mb, R, (.92, 1.0, zc-.04), (.50, 1.9, .06), '#7A5532', 1)
    for x in (.66, 1.18): er_w(mb, R, (x, 1.0, zc+.09), (.07, 1.9, .22), '#8E6440', 1)
    el_water(mb, lambda u, v: Vector((lerp(.70, 1.14, v), lerp(1.95, .03, u), zc+.06)), 6, 3, 3, .3)
    el_fall(mb, R, .72, 1.14, .06, .06, zc+.06, 5)
    for z, x, y in ((.12, .46, .22), (.36, .44, .3), (.60, .46, .34)):
        el_block(mb, S, (x, y, z), (.42, .42, .23), S.uniform(-8, 8), None, .1)
    # spalla di roccia dietro
    for x, y, z, rx, ry, rz in ((-.2, 2.05, .5, .9, .5, .9), (1.55, 1.8, .55, .75, .6, .9)):
        el_rock(mb, S, (x, y, z), (rx, ry, rz), S.uniform(-20, 20), moss=.45)
    ek_plant(mb, R, 1.5, 1.65, 1.35, .7); ek_plant(mb, R, .2, 2.0, 1.2, .6, False)
    # pozza, rio e passi di pietra
    el_water(mb, lambda u, v: Vector((lerp(.45, 2.75, v)+.12*math.sin(u*6), lerp(.55, -2.3, u), .045+.004*math.sin(v*9))), 12, 8, 11, .1)
    for x, y in ((.85, -.75), (1.35, -1.25), (1.9, -1.7), (2.45, -2.05)):
        el_block(mb, S, (x, y, .06), (.55, .42, .13), S.uniform(20, 50), S.choice(EL_FLAG), .1)
    for x, y in [(.35, -.2-.38*i) for i in range(6)]+[(2.85, .5-.5*i) for i in range(6)]:
        el_block(mb, S, (x+S.uniform(-.1, .1), y, .07), (S.uniform(.3, .45), S.uniform(.3, .45), S.uniform(.14, .24)), S.uniform(0, 90), None, .2, cheap=True)
    ek_bamboo(mb, [(2.95, -.5, 0), (2.95, -.45, .55)], .06)
    ek_bamboo(mb, [(3.15, -.3, .60), (2.45, -.75, .45)], .055)
    el_water(mb, lambda u, v: Vector((2.45-.18*u+(v-.5)*.08, -.75-.12*u, .44-.39*u**1.7)), 5, 1, 17, .7, double=True)
    # sacchi, mastello rovesciato, cesta, stuoia di paglia
    er_small(eg_bag, mb, R, -.75, -.30, T, .24, .50, '#C2A87C')
    er_small(eg_bag, mb, R, -.20, -.28, T, .20, .40, '#B9A076', None, False, False, None, 25)
    es_block(mb, R, (.02, -.62, .14), (.52, .32, .20), '#C9B080', 12, .1, .08)
    ek_bucket(mb, -1.05, -.80, .24, .23, .46, 35, 78)
    ek_basket(mb, R, -.62, -1.10, 0, .34, .30, 'greens')
    es_block(mb, R, (-2.55, .15, T+.14), (.75, .48, .26), EG_STRAW, 14, .12, .09)
    ek_jar(mb, -1.0, .25, T, .14, .30, '#6E4A38')
    # palo di bambu' e corda sul fronte sinistro
    ek_bamboo(mb, [(-3.15, -1.45, 0), (-3.15, -1.45, .95)], .06)
    es_rope(mb, [(-3.15, -1.45, .82), (-3.05, -1.0, .62), (-3.05, -.55, .88)], .022)
    el_moss(mb, R, [(R.uniform(-3.1, .4), -.6, R.uniform(.05, T)) for _ in range(6)]+[(R.uniform(.4, 2.8), R.uniform(-2.2, -.4), .12) for _ in range(3)], (.07, .15))
    for p, s in (((-3.2, -.95, 0), .6), ((-1.0, -1.5, 0), .35), ((3.0, -1.3, 0), .5), ((2.6, 1.0, 0), .65)): ek_plant(mb, R, *p, s)
    es_grass(mb, R, [(-3.3, .2), (-2.9, -1.6), (-1.3, -1.55), (-.2, -1.75), (.4, -2.3), (2.9, -2.3), (3.1, .2), (-.1, -1.0)], 1.1)
    col = [((-3.15, -.6, -.2), (.45, 1.95, T)), ramp, ((x0, y0, T), (x1, y1, top)), ((-1.55, -.12, T), (.45, .68, T+2.05)), ((.52, .05, -.2), (1.32, 1.65, zc+.45)), ((-1.2, 1.6, -.2), (2.3, 2.5, 1.35))]
    return mb, col


# ================================================================ 2. studio sul precipizio
@er_slate
def mountain_nook_study(R):
    """Studio del pittore: tettoia rossa con scaffale di rotoli, tavolo basso, rotolo appeso, parapetto di pietra e calderone."""
    mb = MB(); S, _ = el_rng('mountain_nook_study')
    Z = .18; top = Z+2.55
    er_base(mb, S, -3.0, 3.0, -1.7, 1.7, Z, flags=True, t=.3)
    # pali, travi e tetto sulla meta' sinistra
    for x in (-2.75, -.35):
        for y in (-.25, 1.35): er_post(mb, R, S, x, y, Z, top-Z, .18)
    for y in (-.25, 1.35): es_red(mb, R, (-1.55, y, top-.08), (2.8, .15, .18), chips=3, long=0)
    for x in (-2.75, -.35):
        es_red(mb, R, (x, .55, top+.06), (.14, 2.0, .15), chips=1, long=1)
        for y, sg in ((-.25, 1), (1.35, -1)): es_beam2(mb, R, (x, y+sg*.04, top-.6), (x, y+sg*.45, top-.08), .09, .10, ES_RED)
    with put(mb, -1.55, .55, 0): er_gable(mb, R, 1.55, 1.25, top+.08, top+.98, 9, 5)
    # scaffale con libri e rotoli
    xa, xb, yb = -2.65, -1.35, 1.32
    er_w(mb, R, ((xa+xb)/2, yb+.14, Z+.95), (xb-xa, .06, 1.9), ER_DARK, 2)
    for x in (xa, xb): er_w(mb, R, (x, yb-.04, Z+.95), (.08, .36, 1.9), '#7A5232', 2)
    for k, z in enumerate((Z+.10, Z+.55, Z+1.0, Z+1.45, Z+1.88)):
        er_w(mb, R, ((xa+xb)/2, yb-.04, z), (xb-xa+.08, .38, .06), ER_WOOD, 0)
        if k == 4: continue
        x = xa+.12
        while x < xb-.14:
            if R.random() < .5:
                for i in range(R.randint(2, 4)):
                    w = R.uniform(.05, .08); er_w(mb, R, (x+w/2, yb-.08, z+.17), (w, .24, R.uniform(.22, .32)), R.choice(('#8A3A28', '#3E5A78', '#5A6A44', '#C8B080')), 2); x += w+.008
                x += .05
            else:
                for i, dz in enumerate((.07, .07, .18)):
                    es_tube(mb, [(x+.06+(i % 2)*.12+(.06 if i == 2 else 0)-(.12 if i == 2 else 0), yb-.22, z+dz), (x+.06+(i % 2)*.12+(.06 if i == 2 else 0)-(.12 if i == 2 else 0), yb+.08, z+dz)], .045, EK_PAPER, L3(6, 5, 3))
                x += .27
    ek_jar(mb, xa+.3, yb-.05, Z+1.91, .11, .22, '#5A4030')
    # tavolo basso col rotolo aperto
    tx, ty, zt = -1.45, -.35, Z+.56
    er_table(mb, R, tx, ty, Z, 1.65, .82, .52)
    ek_quad(mb, [(tx-.48, ty-.30, zt+.012), (tx+.48, ty-.30, zt+.012), (tx+.48, ty+.26, zt+.012), (tx-.48, ty+.26, zt+.012)], EK_PAPER)
    for x in (tx-.52, tx+.52):
        es_tube(mb, [(x, ty-.34, zt+.05), (x, ty+.30, zt+.05)], .045, '#D8C8A0', L3(10, 8, 6))
        for y in (ty-.36, ty+.32): es_dome(mb, (x, y, zt+.05), .035, ER_DARK, (0, -1 if y < ty else 1, 0), 6)
    for pts in (((-.36, -.12), (-.20, .08), (-.12, -.02), (.02, .16), (.16, -.06), (.34, -.10)), ((-.30, -.18), (-.05, -.16), (.30, -.20))):
        for (a, b), (c, d) in zip(pts, pts[1:]): es_bar(mb, (tx+a, ty+b, zt+.016), (tx+c, ty+d, zt+.016), .004, .022, '#5A5A60')
    es_block(mb, R, (tx-.35, ty-.32, zt+.035), (.22, .14, .05), EK_INK, 8, .02)
    ek_jar(mb, tx-.70, ty-.05, zt, .11, .20, '#5A6A58', False)
    for i in range(5):
        a = (i-2)*.16; p = (tx-.70+a*.16, ty-.05, zt+.16); q = (tx-.70+a*.55, ty-.05+.03*(i % 2), zt+.48)
        ek_bamboo(mb, [p, q], .010, '#9A7A48', False); es_tube(mb, [q, Vector(q)+Vector((a*.06, 0, .08))], [.022, .004], EK_INK, L3(6, 4, 3))
    es_rev_at(mb, tx+.42, ty+.28, zt, ((0, 0, .8), (.09, 0, .8), (.06, .05, 1.), (.11, .11, 1.2), (.05, .12, .8), (0, .12, .8)), L3(10, 8, 6), EG_BRONZE)
    es_flame(mb, R, (tx+.42, ty+.28, zt+.12), .09, .035, 3)
    es_rev_at(mb, tx+.12, ty-.66, Z, ((0, 0, .7), (.07, 0, .9), (.08, .15, 1.15), (.065, .15, .8), (0, .12, .6)), L3(10, 8, 6), '#D8D2C0')
    with put(mb, tx+.55, -1.05, Z):
        es_wood(mb, R, (0, 0, .34), (.55, .28, .08), '#9A6C42', 0)
        for sg in (-1, 1): es_wood(mb, R, (sg*.19, 0, .15), (.08, .24, .30), ER_DARK, 2)
        es_wood(mb, R, (0, 0, .14), (.38, .05, .06), ER_DARK, 0)
    for x, y, z, l in ((-2.62, -.92, Z+.13, .55), (-2.56, -.66, Z+.13, .55), (-2.60, -.80, Z+.33, .5), (-.35, .15, Z+.11, .65), (-.28, .38, Z+.11, .6), (-.32, .27, Z+.29, .6)):
        es_tube(mb, [(x-l/2, y, z), (x+l/2, y, z)], .11, R.choice((EK_PAPER, '#D2BC90')), L3(10, 8, 5), smooth=False)
        es_tube(mb, [(x-.03, y, z), (x+.03, y, z)], .115, '#8A3A28', L3(10, 8, 5), caps=False)
    es_rev_at(mb, -.10, -.02, Z, ((.40, 0, .7), (.37, .03, 1.), (.14, .05, .85), (0, .05, .9)), L3(14, 10, 7), EG_STRAW)
    # rotolo appeso sul telaio di bambu'
    px, py = .35, .55
    for sg in (-1, 1):
        ek_bamboo(mb, [(px+sg*.48, py, Z), (px+sg*.48, py, Z+2.28)], .04)
        es_wood(mb, R, (px+sg*.48, py, Z+.04), (.14, .50, .09), ER_DARK, 1)
    ek_bamboo(mb, [(px-.62, py, Z+2.22), (px+.62, py, Z+2.22)], .045)
    ek_bamboo(mb, [(px-.48, py, Z+.40), (px+.48, py, Z+.40)], .03, joints=False)
    for dy, hw, z0, z1, c in ((-.03, .40, .62, 2.14, '#B4A88C'), (-.035, .31, .80, 1.92, EK_PAPER)):
        ek_quad(mb, [(px-hw, py+dy, Z+z0), (px+hw, py+dy, Z+z0), (px+hw, py+dy, Z+z1), (px-hw, py+dy, Z+z1)], c)
    er_w(mb, R, (px, py+.01, Z+1.38), (.80, .04, 1.52), '#8A8070', 2)
    for pts, w, c in (([(-.26, 1.10), (-.13, 1.42), (-.06, 1.30), (.05, 1.70), (.14, 1.38), (.27, 1.14)], .045, '#4A5058'), ([(-.22, 1.04), (-.04, 1.24), (.06, 1.10), (.20, 1.22)], .06, '#6A707A'), ([(-.20, .94), (.22, .96)], .03, '#8A909A')):
        es_line(mb, [(px+x, Z+z) for x, z in pts], w, py-.045, c)
    es_tube(mb, [(px-.44, py-.04, Z+.62), (px+.44, py-.04, Z+.62)], .03, ER_DARK, L3(8, 6, 4))
    # parapetto di pietra con pilastrini, edera e nappa
    for p, q in (((-.25, 1.55), (1.1, 1.55)), ((1.1, 1.55), (2.45, 1.15))):
        el_wall(mb, S, p, q, Z, Z+.68, .24, .30, (.45, .7))
        el_wall(mb, S, p, q, Z+.68, Z+.80, .34, .12, (.6, .9))
    for x, y in ((-.25, 1.55), (1.1, 1.55), (2.45, 1.15)):
        el_block(mb, S, (x, y, Z+.50), (.28, .28, 1.0), 0, None, .06); el_block(mb, S, (x, y, Z+1.05), (.34, .34, .11), 0, None, .06)
    for x, y, L in ((.0, 1.40, .45), (.95, 1.40, .35), (1.3, 1.36, .65), (2.3, 1.02, .55)):
        for i in range(L3(16, 8, 3)):
            t = R.random(); el_leaflet(mb, R, (x+R.uniform(-.16, .16)*(1-t*.5), y+R.uniform(-.04, .02), Z+.84-L*t), .06, R.choice(EL_GREENS), R.uniform(0, 6.28), R.uniform(-.02, .05))
    es_knot(mb, (2.15, 1.02, Z+.82), .045, EG_BRONZE); es_tassel(mb, R, (2.15, 1.02, Z+.78), .30, .065)
    er_rail(mb, R, (2.55, 1.05), (2.9, -.25), Z, .75)
    # lanterna a terra, calderone con canna, bollitori
    es_rev_at(mb, 1.55, .75, Z, ((0, 0, .7), (.14, 0, .7), (.13, .06, 1.)), 4, EG_IRON)
    es_glow(mb, [(1.55+.10*math.cos(a), .75+.10*math.sin(a), Z+z) for z in (.06, .28) for a in [i*math.pi/2 for i in range(4)]], [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], [.55]*4+[.9]*4, [(1., .7, .3)]*8)
    for i in range(4): a = i*math.pi/2; es_bar(mb, (1.55+.11*math.cos(a), .75+.11*math.sin(a), Z+.05), (1.55+.11*math.cos(a), .75+.11*math.sin(a), Z+.30), .024, .024, EG_IRON)
    es_rev_at(mb, 1.55, .75, Z, ((.17, .28, .9), (.11, .36, 1.1), (0, .42, 1.)), 4, EG_IRON)
    cx, cy = 2.25, -.85
    for i in range(3):
        a = i*2.1+.5; el_block(mb, S, (cx+math.cos(a)*.3, cy+math.sin(a)*.3, Z+.08), (.24, .2, .16), math.degrees(a), None, .1)
    es_rev_at(mb, cx, cy, Z+.10, ((0, 0, .6), (.30, .03, .8), (.44, .20, 1.), (.40, .42, 1.15), (.43, .50, 1.25), (.37, .50, .7), (.33, .40, .5), (0, .40, .5)), L3(16, 12, 8), '#7A4A28', smooth=True)
    es_rev_at(mb, cx, cy, Z+.10, ((.36, .46, 1.), (0, .47, 1.1)), L3(16, 12, 8), '#6E9A90')
    es_ring(mb, (cx, cy, Z+.46), .435, .022, EG_BRASS, 'z', L3(16, 12, 8))
    ek_bamboo(mb, [(2.88, -.75, Z), (2.88, -.75, Z+.98)], .055)
    ek_bamboo(mb, [(2.96, -.73, Z+.95), (2.45, -.84, Z+.80)], .045, joints=False)
    el_water(mb, lambda u, v: Vector((2.45-.14*u+(v-.5)*.05, -.84, Z+.79-.22*u**1.6)), 4, 1, 23, .8, double=True)
    er_small(eg_kettle, mb, R, (1.45, -1.35, Z+.12), .15, '#5A4A3A', ER_DARK)
    es_rev_at(mb, 1.45, -1.35, Z, ((0, 0, .6), (.22, 0, .8), (.20, .12, 1.), (0, .12, .9)), L3(10, 8, 6), '#4A4448')
    ek_bucket(mb, 2.72, -1.40, Z, .18, .24)
    er_lamp(mb, R, -2.75, -.55, top-.10, 1.25)
    es_tassel(mb, R, (-.75, -.38, top-.18), .34, .08)
    ek_plant(mb, R, -.05, 1.0, Z, .5); ek_plant(mb, R, 3.05, 1.2, 0, .55, False)
    el_moss(mb, R, [(R.uniform(-2.9, 2.9), -1.7, R.uniform(.05, Z)) for _ in range(6)]+[(R.uniform(-.2, 1.0), 1.42, Z) for _ in range(4)], (.07, .14))
    es_grass(mb, R, [(-3.1, -1.6), (-3.1, .4), (-1.5, -1.82), (.6, -1.8), (2.3, -1.82), (3.12, -.6), (3.1, 1.5), (-.6, 1.8)], .9)
    col = [((-3.0, -1.7, -.3), (3.0, 1.7, Z)), ((-3.0, -2.0, -.3), (3.0, -1.7, 0), 0., Z), ((-3.3, -1.7, -.3), (-3.0, 1.7, 0), 0., Z, 'x'), ((3.0, -1.7, -.3), (3.3, 1.7, 0), Z, 0., 'x')]
    col += [((x-.11, y-.11, Z), (x+.11, y+.11, top)) for x in (-2.75, -.35) for y in (-.25, 1.35)]
    col += [((xa, yb-.24, Z), (xb, yb+.18, Z+1.92)), ((tx-.82, ty-.41, Z), (tx+.82, ty+.41, zt+.05)), ((px-.55, py-.2, Z), (px+.55, py+.2, Z+2.25)),
            ((-.4, 1.42, Z), (1.25, 1.7, Z+1.0)), ((1.1, 1.0, Z), (2.6, 1.55, Z+1.0)), ((2.5, -.3, Z), (2.95, 1.1, Z+.85)), ((cx-.45, cy-.45, Z), (cx+.45, cy+.45, Z+.6))]
    return mb, col


# ================================================================ 3. approdo sotto casa
def ek_ladder(mb, R, p0, p1, w=.5, n=5):
    p0, p1 = Vector(p0), Vector(p1)
    for sg in (-1, 1): es_beam2(mb, R, p0+Vector((sg*w/2, 0, 0)), p1+Vector((sg*w/2, 0, 0)), .07, .09, '#8A603C')
    for i in range(n):
        p = p0.lerp(p1, (i+.6)/(n+.2)); er_w(mb, R, p, (w+.1, .07, .05), '#9A6C42', 0)


@er_slate
def mountain_nook_landing(R):
    """Approdo sotto la casa: tavolato con dispensa, soppalco, scala, palo rosso, orci, casse di verdure, stoffe stese e zattera di bambu'."""
    mb = MB(); S, _ = el_rng('mountain_nook_landing')
    D = .34; top = D+2.65; H1 = D+1.05
    # tavolato su pali
    em_deck(mb, R, -3.1, .75, -1.6, 1.6, D, .30)
    for x in (-3.0, -1.7, -.4, .65):
        for y in (-1.45, 0, 1.45): er_w(mb, R, (x, y, (D-.09)/2), (.16, .16, D-.09), EM_POST, 2)
    for y in (-1.5, 1.5): er_w(mb, R, (-1.18, y, D-.15), (3.9, .13, .12), EM_DARK, 0)
    # parete di fondo, soppalco della dispensa e solaio
    er_w(mb, R, (-2.05, 1.52, (D+top)/2), (2.1, .08, top-D), '#6E4A30')
    for i in range(7): er_w(mb, R, (-2.95+i*.31, 1.46, (D+top)/2), (.035, .05, top-D), ER_DARK, 2)
    em_deck(mb, R, -3.1, -1.25, .55, 1.5, H1, .30)
    es_wood(mb, R, (-2.17, .56, H1-.12), (1.95, .13, .15), EM_POST, 0)
    for x in (-3.0, -1.3): es_wood(mb, R, (x, .58, (D+H1)/2), (.13, .13, H1-D), EM_POST, 2)
    for x in (-3.0, -.1): es_wood(mb, R, (x, 1.45, (D+top)/2), (.17, .17, top-D), EM_POST, 2)
    es_red(mb, R, (-.35, -.20, (D+top)/2), (.26, .26, top-D), chips=8, long=2)
    el_block(mb, S, (-.35, -.20, D+.07), (.42, .42, .14), 0, None, .06)
    for y in (-.20, 1.45): es_wood(mb, R, (-1.3, y, top), (3.75, .18, .20), '#7A5232', 0)
    for i in range(8): er_w(mb, R, (-3.0+i*.49, .55, top+.13), (.13, 2.25, .09), EM_DARK, 1)
    er_w(mb, R, (-1.3, .62, top+.21), (3.8, 2.1, .06), '#8A603C', 0)
    # balconcino sul fianco destro
    er_w(mb, R, (.35, .35, top-.55), (1.0, 1.25, .09), '#8A603C', 1)
    for x, y in ((.75, -.22), (.75, .92)):
        es_wood(mb, R, (x, y, (top+.45)/2), (.14, .14, top+.45), EM_POST, 2)
        ek_lash(mb, (x, y, D+.2), 0.092, 2, .018)
    for z in (top-.10, top+.32): es_wood(mb, R, (.77, .35, z), (.08, 1.25, .08), '#8A603C', 1)
    for i in range(5): er_w(mb, R, (.77, -.02+i*.19, top-.12), (.05, .05, .84), '#8A603C', 2)
    # scala che sale al piano di sopra, lungo X
    for i in range(9):
        t = i/8; er_w(mb, R, (lerp(-.30, -1.55, t), .78, lerp(D+.22, top-.12, t)), (.24, .70, .07), '#9A6C42', 1)
    for y in (.43, 1.13):
        es_beam2(mb, R, (-.14, y, D+.04), (-1.72, y, top), .20, .07, '#7A5232')
    es_beam2(mb, R, (-.16, .41, D+.92), (-1.55, .41, top+.55), .07, .07, EG_WOOD)
    # scaletta a pioli del soppalco
    ek_ladder(mb, R, (-2.62, -.12, D), (-2.62, .52, H1+.22), .48, 4)
    # stoffe stese e lanterne
    for i, c in enumerate(('#3E5A90', '#46689E', '#A8402C', '#3E5A90', '#A8402C')):
        x = -2.95+i*.25+(.14 if i > 2 else 0)
        es_cloth(mb, R, [(x, -.02+.02*(i % 2), top-.08), (x, -.05, top-.55), (x, -.03, top-1.0-.08*(i % 3))], .25, c, across=(1, 0, 0), sway=.018, tail=False)
    ek_bamboo(mb, [(-3.15, -.03, top-.07), (-1.55, -.03, top-.07)], .025, joints=False)
    em_lantern(mb, R, -1.30, -.30, top-.10, .15, .20); em_lantern(mb, R, -3.12, -.22, top-.10, .13, .14); em_lantern(mb, R, .80, -.34, top-.35, .10, .12)
    # merci: soppalco
    ek_basket(mb, R, -2.85, .85, H1, .23, .20, 'red'); ek_basket(mb, R, -2.35, .80, H1, .22, .18, 'red')
    ek_basket(mb, R, -1.85, .82, H1, .24, .20, 'greens'); ek_basket(mb, R, -1.45, .78, H1, .18, .16, 'red')
    for i, x in enumerate((-2.85, -2.35, -1.80)): ek_jar(mb, x, 1.25, H1, .14, .30+.06*(i % 2), ('#A87848', '#8A5A38')[i % 2])
    er_w(mb, R, (-2.17, 1.3, H1+.72), (1.85, .30, .06), ER_WOOD, 0)
    for i in range(4): ek_jar(mb, -2.90+i*.47, 1.3, H1+.75, .09+.02*(i % 2), .2, ('#C8B080', '#7A5A40', '#5A6A58')[i % 3])
    # merci: piano
    er_small(eg_bag, mb, R, -2.90, .95, D, .26, .60, '#B9A076'); er_small(eg_bag, mb, R, -2.10, .95, D, .25, .55, '#C2A87C', None, False, False, None, 20)
    er_small(eg_bag, mb, R, -2.95, -.55, D, .23, .48, '#B4966A', None, False, False, None, -15)
    ek_basket(mb, R, -1.60, .50, D, .27, .25, 'greens'); ek_basket(mb, R, -2.25, .25, D, .26, .24, 'red')
    for x, y, z, r, h, k in ((-.95, -.45, D, .28, .66, 0), (-.40, -.78, D, .30, .72, 1), (.12, -.30, D, .30, .80, 2), (.20, .22, D, .22, .55, 0)):
        ek_jar(mb, x, y, z, r, h, EK_GLAZE[k])
    for x, y, rz, goods in ((-1.65, -.95, 10, 'greens'), (-1.90, -.40, -12, 'red'), (.20, -1.00, -8, 'red')):
        em_crate(mb, R, x, y, D, .50, .24, rz)
        if goods == 'greens': ek_greens(mb, R, (x, y, D+.25), .2, 36)
        else:
            for i in range(L3(12, 8, 3)):
                em_ball(mb, (x-.15+.10*(i % 4), y-.12+.12*(i//4), D+.29), .058, R.choice(('#C8341C', '#E2551C', '#D88A28')))
    ek_coil(mb, -2.75, -1.15, D+.02, .2)
    # pagaia e pertica
    es_tube(mb, [(.95, -.95, .10), (.62, -.55, D+1.75)], .030, '#9A6C42', L3(7, 5, 4))
    es_block(mb, R, (1.0, -1.01, .28), (.20, .05, .52), '#A8784A', 0, .03, .02, rx=-10, ry=-10)
    # acqua e zattera
    el_water(mb, lambda u, v: Vector((lerp(.55, 3.35, v), lerp(2.0, -2.1, u), .035+.005*math.sin(u*14+v*5))), 12, 8, 31, .05)
    for i in range(7):
        x = 1.22+i*.235; y0 = -1.75+R.uniform(-.1, .1); y1 = 1.55+R.uniform(-.1, .1)
        ek_bamboo(mb, [(x, y0, .14), (x, y1, .14)], .115, R.choice(('#B89A54', '#C6A65C', '#A88A48')), False)
        es_tube(mb, [(x, y0-.012, .14), (x, y0, .14)], .08, '#6A5428', L3(8, 6, 4))
    for y in (-1.35, -.1, 1.15):
        es_wood(mb, R, (1.925, y, .27), (1.66, .13, .06), '#8A6A40', 0)
        for x in (1.22, 1.69, 2.16, 2.63): es_ring(mb, (x, y, .14), .125, .018, '#C49A5C', 'y', L3(8, 6, 5))
    for x, y, z, s, h, rz in ((1.65, .45, .30, .52, .34, 8), (2.20, .20, .30, .50, .46, -6), (1.95, .90, .30, .46, .28, 20)):
        em_crate(mb, R, x, y, z, s, h, rz)
    ek_basket(mb, R, 1.55, 1.25, .30, .22, .18); ek_coil(mb, 2.05, -.75, .31, .26)
    ek_bamboo(mb, [(1.25, .7, .32), (2.95, -.55, 1.05)], .028, '#9A7A48', False)
    for x, y, h in ((.82, -1.62, D+.62), (.82, 1.62, D+.40)):
        es_tube(mb, [(x, y, 0), (x, y, h)], .085, '#7A5232', L3(9, 7, 5), smooth=False)
        ek_lash(mb, (x, y, h-.13), 0.102, 2, .018)
    es_rope(mb, [(.82, -1.62, D+.45), (1.02, -1.62, .24), (1.24, -1.50, .25)], .02)
    ek_plant(mb, R, -3.3, -1.45, 0, .55); ek_plant(mb, R, 3.05, 1.75, 0, .7); ek_plant(mb, R, .75, 1.95, 0, .5, False)
    el_moss(mb, R, [(R.uniform(-3.0, .6), -1.62, D-.06) for _ in range(5)], (.06, .11))
    es_grass(mb, R, [(-3.3, -.9), (-3.3, .4), (-3.25, 1.6), (-2.3, -1.75), (-1.0, -1.75), (.2, -1.78), (3.4, -1.6), (3.4, .6), (-1.0, 1.75)], 1.0)
    col = [((-3.1, -1.6, -.2), (.75, 1.6, D)), ((-3.1, -2.05, -.2), (.75, -1.6, -.1), -.1, D), ((-3.1, 1.46, D), (-1.0, 1.6, top)), ((-3.1, .55, D), (-1.75, 1.5, H1)),
           ((-.50, -.35, D), (-.20, -.05, top)), ((-1.7, .42, D), (-.12, 1.15, D+1.1)), ((-1.20, -.75, D), (.45, .05, D+.75)), ((-.72, -1.1, D), (-.08, -.45, D+.75)),
           ((1.1, -1.8, -.2), (2.75, 1.6, .28)), ((1.35, .15, .28), (2.48, 1.15, .75))]
    return mb, col


# ================================================================ 4. sosta alla fonte
@er_slate
def mountain_nook_rest(R):
    """Sosta alla fonte: tettoia rossa con panca e cappello di paglia, tavolino da te', fontana di bambu', palo coi nastri e staccionata."""
    mb = MB(); S, _ = el_rng('mountain_nook_rest')
    Z = .45; top = Z+2.45
    er_base(mb, S, -3.0, -.15, -.45, 1.65, Z, flags=True, t=.3)
    ramp = er_stair(mb, S, -1.75, -.43, 1.9, 3, Z/3, .32)
    for x in (-2.78, -.40):
        for y in (-.20, 1.40): er_post(mb, R, S, x, y, Z, top-Z, .19)
    for y in (-.20, 1.40): es_red(mb, R, (-1.59, y, top-.08), (2.8, .15, .18), chips=3, long=0)
    for x in (-2.78, -.40):
        es_red(mb, R, (x, .60, top+.06), (.14, 1.95, .15), chips=1, long=1)
        es_beam2(mb, R, (x+(.04 if x < -1 else -.04), -.20, top-.58), (x+(.45 if x < -1 else -.45), -.20, top-.12), .09, .10, ES_RED)
    with put(mb, -1.59, .60, 0): er_gable(mb, R, 1.55, 1.25, top+.08, top+.95, 9, 5)
    # parete di fondo intonacata e schienale
    er_w(mb, R, (-1.95, 1.44, Z+1.50), (1.65, .08, 1.75), EK_PLASTER, 2)
    for x in (-2.78, -1.12): er_w(mb, R, (x, 1.39, Z+1.20), (.10, .10, 2.35), ER_DARK, 2)
    for z in (.64, .86): es_wood(mb, R, (-1.75, 1.30, Z+z), (1.95, .07, .12), '#8E6440', 0)
    for i in range(6): er_w(mb, R, (-2.62+i*.35, 1.33, Z+.55), (.06, .05, .75), ER_DARK, 2)
    es_wood(mb, R, (-1.75, .92, Z+.46), (2.0, .68, .10), '#A67648', 0)
    for x in (-2.65, -.85):
        for y in (.66, 1.20): es_wood(mb, R, (x, y, Z+.20), (.11, .11, .42), ER_DARK, 2)
    es_rev_at(mb, -2.0, .88, Z+.52, ((0, 0, .6), (.36, 0, .75), (.34, .03, 1.1), (.13, .12, .95), (.04, .18, 1.2), (0, .19, 1.)), L3(18, 12, 8), EG_STRAW)
    es_block(mb, R, (-1.25, .80, Z+.55), (.34, .26, .08), '#E6DCC4', 14, .05, .03)
    es_cloth(mb, R, [(-1.22, .72, Z+.60), (-1.20, .56, Z+.52), (-1.19, .55, Z+.22)], .22, '#E6DCC4', across=(1, 0, 0), sway=.01, tail=False)
    er_table(mb, R, -.55, .95, Z, .55, .62, .50)
    er_small(eg_kettle, mb, R, (-.60, 1.05, Z+.54), .11, '#6A4A38', ER_DARK)
    for x, y in ((-.42, .80), (-.68, .76), (-.38, 1.12)):
        es_rev_at(mb, x, y, Z+.54, ((0, 0, .7), (.035, 0, .8), (.052, .07, 1.15), (.042, .072, .7), (0, .055, .7)), L3(9, 7, 5), '#7A8A74')
    er_lamp(mb, R, -2.0, -.22, top-.16, 1.2)
    # mastello di legno con bricco
    ek_bucket(mb, .02, .05, 0, .24, .48)
    er_small(eg_kettle, mb, R, (.02, .05, .48), .13, '#4A4C56', ER_DARK)
    # fontana: vasca di pietra, montanti di bambu', getto e mestolo
    fx, fy = .75, -.30
    es_rev_at(mb, fx, fy, 0, ((0, 0, .6), (.54, 0, .7), (.62, .25, 1.), (.60, .46, 1.15), (.46, .46, .8), (.43, .34, .55), (0, .34, .5)), L3(16, 12, 8), '#8C909C')
    es_rev_at(mb, fx, fy, 0, ((.45, .41, 1.), (0, .42, 1.15)), L3(16, 12, 8), '#4E9A94')
    for x in (fx-.45, fx+.45):
        ek_bamboo(mb, [(x, fy+.55, 0), (x, fy+.55, 1.42)], .085)
        ek_lash(mb, (x, fy+.55, 1.13), 0.102, 2, .016)
    ek_bamboo(mb, [(fx-.62, fy+.55, 1.20), (fx+.62, fy+.55, 1.20)], .05, joints=False)
    ek_bamboo(mb, [(fx-.45, fy+.52, 1.18), (fx-.06, fy+.05, 1.02)], .055, joints=False)
    el_water(mb, lambda u, v: Vector((fx-.06+.09*u+(v-.5)*.07, fy+.05-.09*u, 1.0-.58*u**1.7)), 6, 2, 41, .75, double=True)
    for i in range(L3(6, 3, 0)): es_snow(mb, R, (fx+.03+R.gauss(0, .06), fy-.04+R.gauss(0, .06), .43), R.uniform(.04, .07))
    ek_bamboo(mb, [(fx+.20, fy-.20, .52), (fx+1.05, fy-.55, .30)], .022, '#9A7A48', False)
    es_rev_at(mb, fx+.16, fy-.18, .46, ((0, 0, .7), (.08, .01, .8), (.10, .11, 1.15), (.08, .11, .7), (0, .06, .6)), L3(10, 8, 6), '#B8964E')
    ek_bucket(mb, .15, -1.02, 0, .15, .20)
    # palo coi nastri
    px, py = 2.35, -1.15
    es_tube(mb, [(px, py, 0), (px+.03, py, 1.42)], .11, '#8A603C', L3(10, 8, 6), smooth=False)
    es_tube(mb, [(px+.03, py, 1.42), (px+.035, py, 1.52)], [.125, .115], '#B8925A', L3(10, 8, 6), smooth=False)
    ek_lash(mb, (px+.02, py, .98), 0.132, 2, .022)
    for i, c in enumerate(('#B4301C', '#34509A', '#E6E0D0', '#B4301C', '#34509A')):
        a = -2.5+i*.55; d = Vector((math.cos(a), math.sin(a), 0))
        p = Vector((px+.02, py, .98))+d*.13
        es_cloth(mb, R, [p, p+d*.14+Vector((0, 0, -.22)), p+d*.18+Vector((0, 0, -.50-.07*(i % 3)))], .08, c, across=(-d.y, d.x, 0), sway=.02)
    el_block(mb, S, (px, py, .08), (.45, .4, .18), 20, None, .15)
    # staccionata, muretto e lastricato
    for i in range(8):
        x = 1.45+i*.19; ek_bamboo(mb, [(x, .95+i*.03, 0), (x, .95+i*.03, .62+.05*(i % 2))], .032, joints=False)
    for z in (.20, .46): ek_bamboo(mb, [(1.40, .90, z), (2.85, 1.17, z)], .028, joints=False)
    el_wall(mb, S, (2.55, -1.75), (3.0, .65), 0, .34, .28, .17, (.3, .55))
    el_flags(mb, S, -.2, 2.3, -1.9, -.95, .05, .6, .9, .09, cheap=True)
    el_flags(mb, S, 1.4, 2.4, -.95, .75, .05, .55, .7, .09, cheap=True)
    for p, s in (((-2.95, -.95, 0), .75), ((-3.2, -.3, 0), .5), ((1.5, .25, 0), .55), ((2.0, .65, 0), .42), ((2.9, -1.55, 0), .55), ((-.45, -1.55, 0), .3)): ek_plant(mb, R, *p, s)
    el_moss(mb, R, [(*(fx+math.cos(a)*.6, fy+math.sin(a)*.6), R.uniform(.05, .4)) for a in [R.uniform(0, 6.28) for _ in range(9)]]+[(R.uniform(-3.0, -.2), -.47, R.uniform(.05, Z)) for _ in range(5)], (.06, .14))
    es_grass(mb, R, [(-3.2, -1.3), (-2.85, -1.55), (-.65, -1.3), (1.2, .35), (1.75, -.6), (2.9, .9), (2.75, -1.9), (.9, -1.95), (-3.2, 1.2), (.5, .55)], 1.1)
    col = [((-3.0, -.45, -.3), (-.15, 1.65, Z)), ramp, ((-2.8, 1.38, Z), (-1.10, 1.5, top)), ((-2.75, .58, Z), (-.75, 1.28, Z+.52)), ((-.83, .64, Z), (-.27, 1.26, Z+.55)),
           ((fx-.6, fy-.6, -.2), (fx+.6, fy+.62, .46)), ((px-.12, py-.12, -.2), (px+.15, py+.12, 1.5)), ((1.4, .88, -.2), (2.88, 1.2, .62)), ((2.45, -1.75, -.2), (3.1, .65, .34))]
    col += [((x-.12, y-.12, Z), (x+.12, y+.12, top)) for x in (-2.78, -.40) for y in (-.20, 1.40)]
    return mb, col


EIGHT_NOOKS = {f.__name__: f for f in (mountain_nook_mill, mountain_nook_study, mountain_nook_landing, mountain_nook_rest)}
