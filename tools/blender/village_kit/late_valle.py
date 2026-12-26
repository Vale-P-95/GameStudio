"""Eight Vales, la valle coltivata (tavole eight-vales-estensione-2, 3, 6 e dettagli-3, 5): casa da te' sulla strada, tettoia dei tintori,
granaio tondo, forno a cupola del vasaio, stagno col padiglione, muri di giardino e di campo, lastre della strada, ciliegi da frutto.
Fronte verso -Y, origine al centro a terra, metri. Riusa es_, el_, er_, em_, ea_, eg_, en_, ev_; nomi interni col prefisso _va_.
I muri hanno le fondamenta fino a -0,9: su un prato che scende si posano a gradoni senza luce sotto."""
_va_PLASTER, _va_FOUND = '#E2D5BA', -.9
_va_CLAY = ('#C98058', '#B96C48', '#D6946A', '#A85E40', '#C48A66')
_va_STRAW = ('#D8B25A', '#C99E48', '#E2C478')
_va_PINK = ('#F7C6D2', '#F2AFC2', '#FBDCE2', '#E998B0')
_va_THATCH = ('#B8A488', '#A8937A', '#C4B296', '#9A8670', '#B29C80')


def _va_flag(mb, S, x, y, z, w, d, rz=0., th=.16, n=7):
    """Lastra di strada: contorno irregolare a n lati, spigolo smussato, faccia quasi piana."""
    a0 = S.uniform(0, 6.28); col = S.choice(ER_PAVE); k = S.uniform(.84, 1.08); c, s_ = math.cos(math.radians(rz)), math.sin(math.radians(rz)); tl = S.uniform(-.012, .012)
    out = []
    for i in range(n):
        a = a0+6.2832*i/n; ca, sa = math.cos(a), math.sin(a); q = (abs(ca)**5+abs(sa)**5)**(-1/5)*S.uniform(.92, 1.04)
        out.append((ca*q*w/2, sa*q*d/2))
    rings = ((1., z-th, .55), (1., z-.022, .72), (.93, z, 1.)) if C.lod < 2 else ((1., z-.02, .8), (.96, z, 1.))
    vs, ks = [], []
    for g, zz, kk in rings:
        for px, py in out: X_, Y_ = px*g, py*g; vs.append((x+X_*c-Y_*s_, y+X_*s_+Y_*c, zz+(tl*px*3 if zz > z-.1 else 0))); ks.append(k*kk)
    m = len(rings)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple((m-1)*n+i for i in range(n))]
    es_add(mb, vs, F, col, ks=ks, r=S.choice(S_PAINT))


def _va_post(mb, R, S, x, y, z, h, w=.19):
    el_block(mb, S, (x, y, z+.08), (w*2, w*2, .2), 0, S.choice(ER_PAVE), .05)
    es_red(mb, R, (x, y, z+h/2+.05), (w, w, h-.1), chips=3, long=2)


def _va_brackets(mb, R, xs, ys, top, w=.10):
    """Saette rosse da ogni palo verso le travi, sui due assi."""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            if j not in (0, len(ys)-1): continue
            for sg in ((1,) if i == 0 else (-1,) if i == len(xs)-1 else (-1, 1)): es_beam2(mb, R, (x+sg*.04, y, top-.62), (x+sg*.52, y, top-.05), w, w, ES_RED)


def _va_noren(mb, R, x, y, z, w, h, col, k=4, rz=0):
    """Tenda corta a teli, con la sua canna: si passa sotto."""
    with put(mb, x, y, z, rz):
        es_tube(mb, [(-w/2-.12, 0, 0), (w/2+.12, 0, 0)], .028, '#7A5536', L3(6, 5, 4))
        for i in range(k):
            q = w/k; x0 = -w/2+q*(i+.5); ph = i*1.7
            f = lambda u, v: Vector((x0+(u-.5)*q*.93, .03*math.sin(u*7+ph)*v, -h*v))
            n = L3(6, 4, 2); eg_cloth(mb, f, [j/n for j in range(n+1)], [lambda u: .74, lambda u: .84], [col, '#E9E2D0', col], 4, top=0)


def _va_jar(mb, R, x, y, z, r, h, col):
    es_rev_at(mb, x, y, z, ((0, 0, .6), (r*.66, 0, .7), (r, h*.42, 1.), (r*.9, h*.7, 1.1), (r*.55, h*.88, .9), (r*.68, h, 1.2), (r*.5, h*.97, .5), (0, h*.9, .3)), L3(12, 9, 6), col, smooth=True)


def _va_low(fn):
    """Minuteria con la maglia di LOD 1 anche da vicino."""
    def go(*a, **k):
        global C
        full = C; C = LodCfg(max(1, full.lod))
        try: return fn(*a, **k)
        finally: C = full
    return go


# ================================================================ edifici
def _va_pagoda(mb, R, a, b, z, h, rx, ry, cols, rows):
    """Quattro falde concave d'ardesia da (a, b) in gronda a (rx, ry) in alto."""
    for rz, hw, hd, tw, td in ((0, a, b, rx, ry), (90, b, a, ry, rx), (180, a, b, rx, ry), (270, b, a, ry, rx)):
        def f(u, v, hw=hw, hd=hd, tw=tw, td=td):
            e = 2*u-1; g = v**.92
            return Vector((e*lerp(hw, tw, g), -lerp(hd, td, g)-.08*e**4*(1-v), z+h*v**1.45+.40*abs(e)**3.2*(1-v)**2))
        with put(mb, 0, 0, 0, rz):
            er_tiles(mb, R, f, cols if hw >= hd else max(4, round(cols*hw/hd)), rows)
            P_ = [f(0, i/6)+Vector((0, 0, .08)) for i in range(7)]; d = (P_[0]-P_[1]).normalized()
            es_tube(mb, [P_[0]+d*.34+Vector((0, 0, .24)), P_[0]+d*.17+Vector((0, 0, .08))]+P_, [.03, .065]+[.085]*7, ER_BOARD, L3(7, 5, 3))


@er_slate
def mountain_lane_teahouse(_):
    """Casa da te' aperta sulla strada: basamento di conci, colonne rosse, due tetti bassi a pagoda, bancone di pietra col bollitore a sinistra, pedana con tavolino a destra, scaffali sul fondo."""
    mb = MB(); S, R = el_rng('mountain_lane_teahouse')
    X, Y, Z = 2.75, 1.95, .34; top = Z+2.55; xs, ys = (-X, 0., X), (-Y, Y)
    er_base(mb, S, -X-.45, X+.45, -Y-.45, Y+.45, Z, flags=True, t=.34)
    el_core(mb, (0, 0, -.35), (2*X+.7, 2*Y+.7, .9))
    for w, d, z in ((2.9, .62, .17), (3.3, 1.0, .02)):                                               # gradino largo quanto la via d'accesso
        for i in range(5): el_block(mb, S, (-w/2+(i+.5)*w/5, -Y-.45-d/2+.1, z-.10), (w/5-.02, d, .24), S.uniform(-1, 1), S.choice(ER_PAVE), .05)
    for x in xs:
        for y in ys: _va_post(mb, R, S, x, y, Z, top-Z, .21)
    for y in ys: es_red(mb, R, (0, y, top-.10), (2*X+.62, .17, .22), long=0, chips=6)
    for x in xs: es_wood(mb, R, (x, 0, top+.05), (.16, 2*Y+.6, .18), ER_WOOD, 1)
    _va_brackets(mb, R, xs, ys, top-.12)
    for i in range(L3(11, 7, 0)):                                                                     # testate delle travicelle sotto la gronda
        x = lerp(-X-.45, X+.45, i/L3(10, 6, 1))
        if abs(x) > X+.4: x -= math.copysign(.22, x)                                                  # le ultime rientrano: poggiano sulla trave, che finisce li'
        for sg in (-1, 1): es_bar(mb, (x, sg*(Y-.1), top+.0975), (x, sg*(Y+.72), top+.0575), .185, .08, '#A8361F')   # alte quanto lo spazio fra trave e falda
    _va_pagoda(mb, R, X+1.05, Y+1.05, top+.12, .92, 1.55, .85, 13, 5)
    zt = top+.98                                                                                      # lanterna fra i due tetti, con la carta accesa
    es_block(mb, R, (0, 0, zt+.18), (2.7, 1.3, .5), '#3E3230', jit=0, bev=0)
    for sg in (-1, 1):
        es_glow(mb, [(x, sg*.66, zt+z) for x, z in ((-1.28, .1), (1.28, .1), (1.28, .4), (-1.28, .4))][::sg*-1], [(0, 1, 2, 3)], [.55]*4, [(1., .78, .42)]*4)
        for i in range(L3(9, 7, 3)): x = lerp(-1.34, 1.34, i/L3(8, 6, 2)); es_bar(mb, (x, sg*.69, zt), (x, sg*.69, zt+.44), .06, .05, '#A8361F')
        es_red(mb, R, (0, sg*.69, zt+.44), (2.85, .10, .10), long=0); es_red(mb, R, (0, sg*.69, zt+.05), (2.85, .10, .10), long=0)
        for y in (-.3, .3): es_bar(mb, (sg*1.37, y, zt), (sg*1.37, y, zt+.44), .06, .06, '#A8361F')
    with put(mb, 0, 0, zt+.44): er_gable(mb, R, 1.95, 1.18, .0, .82, 9, 4)
    # fondo: zoccolo, intonaco a pannelli, scaffali di orci
    for i in range(3):
        x0 = -X+.12+i*(2*X-.24)/3; w = (2*X-.24)/3
        if i == 1:
            es_red(mb, R, (0, Y, Z+1.0), (w, .08, .08), long=0); continue
        es_block(mb, R, (x0+w/2, Y, Z+1.22), (w-.02, .12, 2.10), _va_PLASTER, jit=.004, bev=.01, r=PLASTER, k=1.)
        es_red(mb, R, (x0+w/2, Y-.02, Z+.24), (w, .18, .12), long=0); es_red(mb, R, (x0+w/2, Y-.02, Z+1.28), (w, .15, .08), long=0)
    for sx in (-1, 1): es_red(mb, R, (sx*(X-.12-(2*X-.24)/3), Y, (top+Z)/2), (.13, .16, top-Z-.1), long=2)
    for i in range(L3(6, 5, 3)): x = lerp(-.78, .78, i/L3(5, 4, 2)); es_bar(mb, (x, Y, Z+1.04), (x, Y, top-.2), .05, .05, '#A8361F')   # grata al centro: si vede il campo di te'
    for z in (Z+.55, Z+1.05, Z+1.55): es_wood(mb, R, (-1.85, Y-.26, z), (1.45, .34, .06), ER_WOOD, 0)
    for x in (-2.55, -1.15): es_wood(mb, R, (x, Y-.24, Z+.9), (.08, .32, 1.7), ER_DARK, 2)
    for j, z in enumerate((Z+.58, Z+1.08, Z+1.58)):
        for i in range(5):
            if (i+j) % 4 == 3: continue
            _va_low(_va_jar)(mb, R, -2.38+i*.27, Y-.26, z, .10+.02*((i+j) % 2), .24+.07*((i*2+j) % 3), ('#4E9478', '#D8D2C0', '#A0603A', '#475F96')[(i+2*j) % 4])
    # bancone e focolare a sinistra
    ea1 = lambda c, sz: el_block(mb, S, c, sz, S.uniform(-1, 1), S.choice(ER_STONE), .06)
    el_core(mb, (-1.62, -1.05, Z+.36), (1.7, .56, .7))
    for c, z in enumerate((.14, .40, .64)):
        for i in range(4): ea1((-2.32+i*.47+(c % 2)*.05, -1.32, Z+z), (.45, .14, .25)); ea1((-2.32+i*.47, -.78, Z+z), (.45, .14, .25))
        for sx in (-2.5, -.74): ea1((sx, -1.05, Z+z), (.14, .5, .25))
    es_block(mb, R, (-1.62, -1.05, Z+.80), (2.05, .82, .09), '#8A8E9A', bev=.03)
    es_glow(mb, [(-1.95+dx, -1.40, Z+.2+dz) for dx, dz in ((-.20, .0), (.20, .0), (.17, .22), (0, .29), (-.17, .22))], [(0, 1, 2, 3, 4)], [.3, .3, .6, .85, .6], [(1., .55, .2)]*5)
    er_small(eg_kettle, mb, R, (-1.95, -1.05, Z+.86), .19, '#4A4C56', '#3A3A42'); er_small(eg_kettle, mb, R, (-1.35, -1.0, Z+.86), .13, '#3E8E72', EG_RED)
    for i, x in enumerate((-1.05, -.86, -.92)): es_rev_at(mb, x, -1.2+.17*i, Z+.85, ((0, 0, .7), (.045, 0, .8), (.062, .08, 1.1), (.05, .085, .7), (0, .06, .7)), L3(10, 8, 6), ('#D8CFB8', '#4E9478', '#D8CFB8')[i])
    for x in (-2.1, -1.35, -.65): er_stool(mb, R, x, -Y+.12, Z)
    # pedana a destra: stuoia, tavolino, cuscini
    em_deck(mb, R, .55, X-.15, -1.25, Y-.12, Z+.30)
    for x in (.60, X-.2): es_wood(mb, R, (x, .3, Z+.13), (.10, 2.9, .24), ER_DARK, 1)
    es_wood(mb, R, (1.58, -1.24, Z+.14), (2.05, .10, .26), ER_WOOD, 0)
    es_block(mb, R, (1.6, .25, Z+.32), (1.75, 2.0, .035), '#C9B47A', jit=0, bev=0, r=THATCH, k=1.)
    er_table(mb, R, 1.6, .25, Z+.33, 1.0, .72, .32)
    er_small(eg_kettle, mb, R, (1.5, .3, Z+.70), .11, '#3E8E72', EG_RED)
    for x, y in ((1.85, .1), (1.3, .02), (1.78, .45)): es_rev_at(mb, x, y, Z+.695, ((0, 0, .7), (.04, 0, .8), (.055, .07, 1.1), (.045, .072, .7), (0, .05, .7)), L3(8, 7, 5), '#D8CFB8')
    for x, y, c in ((1.6, -.55, EG_BLUE), (1.6, 1.05, '#A83A2A'), (.85, .25, EG_TEAL)): es_block(mb, R, (x, y, Z+.40), (.50, .46, .12), c, R.uniform(-9, 9), .12, .05, r=PLASTER, k=1.)
    # lanterne, tende, vaso fiorito
    for x, y in ((-X-.12, -Y-.52), (X+.12, -Y-.52), (.35, -Y-.05)): er_lamp(mb, R, x, y, top-.02+(.10 if y < -2.2 else -.12), 1.15)
    _va_noren(mb, R, 1.42, -Y-.02, top-.30, 2.2, .48, '#34508C')
    for x, y, s in ((-X-.12, -Y-.1, .5), (X+.18, -Y-.15, .55)):
        es_rev_at(mb, x+.05, y, Z, ((0, 0, .7), (.17, 0, .7), (.25, .32, 1.1), (.21, .33, .7), (0, .28, .6)), L3(10, 8, 6), '#A0603A'); er_bush(mb, R, (x+.05, y, Z+.25), s, 40)
    el_moss(mb, R, [(R.uniform(-X-.4, X+.4), -Y-.5, R.uniform(-.02, .28)) for _ in range(9)]+[(R.choice((-X-.48, X+.48)), R.uniform(-Y, Y), R.uniform(.0, .28)) for _ in range(8)], (.06, .14))
    es_grass(mb, R, [(sx*(X+.6), y) for sx in (-1, 1) for y in (-1.8, -.9, .1, 1.1, 2.1)]+[(x, Y+.62) for x in (-2.4, -1.2, 0, 1.3, 2.5)]+[(-2.2, -Y-.7), (2.3, -Y-.7)], 1.1)
    bx = [((-X-.45, -Y-.45, -.9), (X+.45, Y+.45, Z)), ((-X-.45, -Y-1.15, -.6), (X+.45, -Y-.45, -.1), 0., Z), ((X+.45, -Y-.45, -.6), (X+1.0, Y+.45, -.1), Z, 0., 'x'), ((-X-1.0, -Y-.45, -.6), (-X-.45, Y+.45, -.1), 0., Z, 'x'), ((-X-.45, Y+.45, -.6), (X+.45, Y+1.0, -.1), Z, 0.)]
    bx += [((x-.13, y-.13, Z), (x+.13, y+.13, top)) for x in xs for y in ys]+[((-2.6, -1.42, Z), (-.65, -.68, Z+.85)), ((.5, -1.28, Z), (X-.1, Y, Z+.31)), ((-X, Y-.42, Z), (-X+1.75, Y+.08, top)), ((X-1.75, Y-.08, Z), (X, Y+.08, top)), ((-1., Y-.08, Z), (1., Y+.08, Z+1.05))]
    return mb, bx


@er_slate
def mountain_dyer_shed(_):
    """Tettoia aperta dei tintori: quattro pali rossi, tetto d'ardesia a due falde, lastricato, banco con matasse e pezze piegate, orci di colore, canna con le matasse appese."""
    mb = MB(); S, R = el_rng('mountain_dyer_shed')
    X, Y, Z = 2.15, 1.55, .12; top = Z+2.5
    er_base(mb, S, -X-.4, X+.4, -Y-.4, Y+.4, Z, flags=True, t=.3); el_core(mb, (0, 0, -.42), (2*X+.6, 2*Y+.6, .9))
    for x in (-X, X):
        for y in (-Y, Y): _va_post(mb, R, S, x, y, Z, top-Z, .2)
        es_red(mb, R, (x, 0, top+.08), (.16, 2*Y+.6, .18), long=1, chips=4); es_wood(mb, R, (x, 0, top+.52), (.13, .13, .8), ER_WOOD, 2)
        for sg in (-1, 1): es_beam2(mb, R, (x, sg*(Y+.2), top+.12), (x, 0, top+1.02), .11, .12, ER_WOOD)
        for sg in (-1, 1): es_beam2(mb, R, (x, sg*(Y-.05), top-.6), (x, sg*(Y-.55), top), .09, .1, ES_RED)
    for y in (-Y, Y): es_red(mb, R, (0, y, top-.08), (2*X+.6, .16, .2), long=0, chips=5)
    _va_brackets(mb, R, (-X, X), (-Y, Y), top-.1)
    er_gable(mb, R, X+.8, Y+.85, top+.08, top+1.36, 13, 5)
    # parete di fondo a stuoie, bassa
    for i in range(4): x = -X+.1+(i+.5)*(2*X-.2)/4; es_block(mb, R, (x, Y, Z+.62), ((2*X-.2)/4-.04, .07, 1.0), R.choice(('#B89A62', '#A88A54')), jit=.01, bev=.01, r=THATCH, k=1.)
    for z in (Z+.12, Z+1.14): es_wood(mb, R, (0, Y, z), (2*X-.1, .11, .09), '#7A5536', 0)
    # banco lungo e pezze
    es_wood(mb, R, (.55, .65, Z+.74), (2.5, .75, .08), '#96683E', 0)
    for x in (-.55, 1.65):
        for y in (.38, .92): es_wood(mb, R, (x, y, Z+.36), (.10, .10, .72), ER_DARK, 2)
    es_wood(mb, R, (.55, .65, Z+.22), (2.1, .55, .05), '#7E5432', 0)
    cols = ('#2440C8', '#C4241C', '#F0A818', '#2E8E7A', '#7A3E9A', '#E6D8B8')
    for i, x in enumerate((-.35, .18, .72, 1.28)):
        for j in range(3-(i % 2)): es_block(mb, R, (x+R.uniform(-.03, .03), .66+R.uniform(-.03, .03), Z+.82+j*.075), (.44, .5, .07), cols[(i*2+j) % 6], R.uniform(-6, 6), .06, .025, r=PLASTER, k=1.)
    for i, x in enumerate((-.25, .35, 1.0)): _va_jar(mb, R, x, .65, Z+.25, .15, .30, ('#8A6A50', '#5A6070', '#9A7A52')[i])
    for i, (x, y, r, h) in enumerate(((-1.62, 1.0, .27, .66), (-1.05, 1.15, .22, .5), (-1.68, .35, .20, .42))): _va_jar(mb, R, x, y, Z, r, h, ('#4E6A8C', '#86553C', '#5A6478')[i])
    # matasse appese alla trave davanti
    es_tube(mb, [(-X+.2, -Y+.32, top-.42), (X-.2, -Y+.32, top-.42)], .035, '#A89A4E', L3(8, 6, 4))
    for i in (-1, 1): es_rope(mb, [(i*(X-.35), -Y+.32, top-.42), (i*(X-.35), -Y+.1, top-.1)], .014)
    for i in range(L3(9, 9, 5)):
        x = lerp(-X+.45, X-.45, i/L3(8, 8, 4)); c = cols[(i*5) % 6]; h = R.uniform(.42, .62)
        es_tube(mb, [(x, -Y+.32, top-.40), (x-.07, -Y+.32, top-.46-h*.4), (x, -Y+.30, top-.44-h), (x+.07, -Y+.32, top-.46-h*.4), (x, -Y+.32, top-.40)], [.028, .045, .055, .045, .028], c, L3(7, 5, 3), jit=.12)
    er_lamp(mb, R, X-.1, -Y-.45, top+.02, 1.1); er_stool(mb, R, .9, -.1, Z); er_stool(mb, R, -.1, -.15, Z)
    es_grass(mb, R, [(sx*(X+.55), y) for sx in (-1, 1) for y in (-1.5, -.5, .6, 1.5)]+[(x, sy*(Y+.55)) for sy in (-1, 1) for x in (-1.9, -.8, .5, 1.7)], 1.)
    el_moss(mb, R, [(R.uniform(-X, X), -Y-.42, R.uniform(-.02, .1)) for _ in range(6)], (.06, .12))
    q = [((-X-.4, -Y-.4, -.9), (X+.4, Y+.4, Z)), ((-X-.4, -Y-.8, -.5), (X+.4, -Y-.4, -.1), 0., Z), ((X+.4, -Y-.4, -.5), (X+.8, Y+.4, -.1), Z, 0., 'x'), ((-X-.8, -Y-.4, -.5), (-X-.4, Y+.4, -.1), 0., Z, 'x')]
    q += [((x-.13, y-.13, Z), (x+.13, y+.13, top)) for x in (-X, X) for y in (-Y, Y)]+[((-X, Y-.06, Z), (X, Y+.06, Z+1.2)), ((-.72, .27, Z), (1.82, 1.04, Z+.95)), ((-1.95, .1, Z), (-.8, 1.4, Z+.6))]
    return mb, q


@er_slate
def mountain_round_granary(_):
    """Granaio tondo sollevato su funghi di pietra (i topi non salgono): doghe cerchiate di bambu', porta con la scaletta, tetto a cono di stuoie di paglia a tre giri con le stecche, balle e sacchi al piede."""
    mb = MB(); S, R = el_rng('mountain_round_granary'); r, Z, H = 2.45, .62, 2.05; top = Z+H
    n = L3(10, 10, 8)
    for i in range(n):                                                                               # funghi di pietra
        a = 6.2832*(i+.5)/n; x, y = math.cos(a)*(r-.25), math.sin(a)*(r-.25)
        el_block(mb, S, (x, y, -.1), (.34, .34, .9), math.degrees(a), None, .08); es_rev_at(mb, x, y, .34, ((.20, 0, .7), (.33, .05, .9), (.30, .13, 1.1), (0, .15, 1.)), L3(9, 7, 5), '#8E96A8')
    el_block(mb, S, (0, 0, .15), (.5, .5, .75), 0, None, .08)
    for i in range(4): es_wood(mb, R, (0, (i-1.5)*1.15, Z-.10), (2*math.sqrt(max(.1, (r-.05)**2-((i-1.5)*1.15)**2)), .17, .18), ER_DARK, 0)
    es_rev(mb, ((0, Z-.03, .5), (r+.10, Z-.02, .7), (r+.12, Z+.07, 1.), (0, Z+.08, 1.)), L3(30, 20, 12), '#7E5838', r=W_PAINT[1])
    m = L3(38, 26, 14); da = 360/m                                                                    # doghe; vano della porta sul fronte (-90 gradi)
    for i in range(m):
        a = -90+(i+.5)*da
        if abs((a+90+180) % 360-180) < 14: continue
        with put(mb, math.cos(math.radians(a))*r, math.sin(math.radians(a))*r, Z+.05, a+90): es_wood(mb, R, (0, 0, H/2), (6.2832*r/m-.012, .09, H), R.choice(('#A27A4C', '#94703F', '#B08858', '#8C6A42')), 2, bev=.012)
    es_rev(mb, ((r-.07, Z, .5), (r-.07, top, .6)), L3(24, 16, 10), '#3E2C20')
    ring = lambda rr, z, t, c, gap: es_tube(mb, [(math.cos(math.radians(a))*rr, math.sin(math.radians(a))*rr, z) for a in [lerp(-90+gap, 270-gap, k/L3(36, 24, 14)) for k in range(L3(36, 24, 14)+1)]], t, c, L3(6, 4, 3), caps=False)
    for z in (Z+.35, Z+.42, Z+1.20, Z+1.27): ring(r+.075, z, .035, '#B99A50', 15)
    ring(r+.02, top-.05, .10, ES_DARK, 0)
    for sg in (-1, 1): es_red(mb, R, (sg*.62, -r-.02, Z+1.0), (.16, .24, 2.0), long=2, chips=3)
    es_red(mb, R, (0, -r-.03, top-.06), (1.55, .26, .16), long=0, chips=2); es_red(mb, R, (0, -r-.02, Z+.10), (1.3, .26, .10), long=0)
    for i in range(4): es_wood(mb, R, (-.405+i*.27, -r+.02, Z+1.02), (.262, .07, 1.80), '#8A3A24', 2)
    for z in (Z+.5, Z+1.5): es_wood(mb, R, (0, -r-.03, z), (1.04, .05, .11), '#5E3022', 0)
    es_ring(mb, (.32, -r-.08, Z+1.02), .08, .018, '#B08A45', 'y')
    for i in range(3): es_wood(mb, R, (0, -r-.30-(2-i)*.30, .14+i*.19-.02), (1.15, .30, .07), '#96683E', 0)
    for sg in (-1, 1): es_beam2(mb, R, (sg*.52, -r-1.08, -.05), (sg*.52, -r-.12, Z-.02), .16, .07, ER_DARK)
    # tetto a cono, tre giri sovrapposti
    Rr = r+1.02; h = 2.15; prof = lambda t: (Rr*(1-t)+.10*t, top-.32+h*t**.92)
    es_rev(mb, [(prof(t)[0]-.06, prof(t)[1]-.12, .55) for t in (0, .35, .7, 1)], L3(30, 20, 12), '#4E3A28', r=THATCH)
    g = L3(9, 6, 3)
    for k in range(g):
        t0, t1 = k/g, min(1, (k+1.35)/g); (r0, z0), (r1, z1) = prof(t0), prof(t1); q = max(8, int(6.2832*r0/L3(.30, .46, .95))); lift = .10 if k % 3 == 0 else .05
        for i in range(q):
            a0, a1 = 6.2832*(i+.5*(k % 2)+.03)/q, 6.2832*(i+.5*(k % 2)+.97)/q; dz = R.uniform(-.05, .02); c = R.choice(_va_THATCH); kk = R.uniform(.85, 1.1)
            p = [Vector((math.cos(a)*rr, math.sin(a)*rr, z)) for a, rr, z in ((a0, r0, z0+lift+dz), (a1, r0, z0+lift+dz), (a1, r1, z1+.02), (a0, r1, z1+.02))]
            es_add(mb, p+[p[0]-Vector((0, 0, lift+.05)), p[1]-Vector((0, 0, lift+.05))], [(0, 1, 2, 3), (4, 5, 1, 0)], c, ks=[kk*.9, kk*.9, kk*1.05, kk*1.05, kk*.5, kk*.5], r=THATCH)
    for i in range(L3(20, 14, 8)):                                                                    # stecche radiali e due cerchi che tengono la paglia
        a = 6.2832*i/L3(20, 14, 8); P_ = [(math.cos(a)*prof(t)[0], math.sin(a)*prof(t)[0], prof(t)[1]+.13) for t in (.0, .5, .97)]; es_tube(mb, P_, .028, '#7A5E3A', L3(5, 4, 3))
    for t in (.06, .36, .67): ring(prof(t)[0]+.02, prof(t)[1]+.14, .03, '#8E7038', 0)
    es_rev_at(mb, 0, 0, top-.32+h-.05, ((.34, 0, .7), (.40, .10, 1.), (.22, .22, .9), (.26, .30, 1.1), (.10, .44, 1.), (.13, .52, 1.1), (0, .66, 1.2)), L3(12, 8, 6), '#8E6440')
    # balle di paglia e sacchi
    for x, y, z, rz in ((1.75, -2.75, .36, 30), (2.45, -2.15, .36, 55), (2.05, -2.5, .98, 42), (-2.6, -2.0, .36, -40)):
        with put(mb, x, y, z, rz, 0, 0):
            c = R.choice(_va_STRAW); N = L3(14, 10, 7)
            vs = [(sx*.42, math.cos(6.2832*i/N)*.37, math.sin(6.2832*i/N)*.36) for sx in (-1, 1) for i in range(N)]
            es_add(mb, vs+[(-.44, 0, 0), (.44, 0, 0)], [(i, N+i, N+(i+1) % N, (i+1) % N) for i in range(N)]+[(2*N, i, (i+1) % N) for i in range(N)]+[(2*N+1, N+(i+1) % N, N+i) for i in range(N)], c, ks=[.75+.35*(v[2]/.36) for v in vs]+[1.1, 1.1], r=THATCH)
            for sx in (-.2, .2): es_ring(mb, (sx, 0, 0), .372, .022, '#8E6E3A', 'x', L3(14, 10, 6))
    er_small(lambda: [es_rev_at(mb, x, y, 0, ((0, 0, .6), (.22, .02, .7), (.27, .22, 1.), (.20, .46, 1.05), (.07, .54, .8), (.12, .63, 1.1), (0, .62, .8)), 10, '#D2BE94', True) for x, y in ((-1.35, -2.85), (-1.8, -2.6))])
    es_grass(mb, R, [(math.cos(a)*(r+.2+.2*(i % 2)), math.sin(a)*(r+.2+.2*(i % 2))) for i, a in enumerate([.3+.45*k for k in range(14)])]+[(1.3, -3.0), (2.7, -2.7), (-2.2, -2.9)], 1.1)
    return mb, [((-r*.72, -r*.72, -.3), (r*.72, r*.72, top)), ((-r*.95, -r*.40, -.3), (r*.95, r*.40, top)), ((-r*.40, -r*.98, -.3), (r*.40, r*.95, top)), ((-.6, -r-1.1, -.3), (.6, -r, 0), 0., Z), ((1.35, -3.1, 0), (2.85, -1.8, .75)), ((-3.0, -2.45, 0), (-2.2, -1.6, .72))]


@er_slate
def mountain_potter_kiln(_):
    """Forno a cupola del vasaio: basamento di conci, cupola di mattoni crudi, bocca accesa con l'arco, camino dietro, legnaia, tettoia rossa coi vasi in attesa sulle mensole."""
    mb = MB(); S, R = el_rng('mountain_potter_kiln'); Z = .30; cx, cy = -1.35, .15; Rd, Hd = 1.45, 1.85
    er_base(mb, S, -3.2, 3.5, -1.75, 2.0, Z, flags=True, t=.34); el_core(mb, (.15, .1, -.35), (6.4, 3.4, .9))
    with put(mb, cx, cy, Z):
        es_rev(mb, [(Rd*.97*math.cos(a), Hd*.97*math.sin(a), .75) for a in (0, .4, .8, 1.15, 1.4, 1.571)], L3(20, 14, 9), '#7E4E38', smooth=True)
        rows = L3(13, 9, 6)
        for j in range(rows):
            a = (j+.5)/rows*1.47; rr, z = Rd*math.cos(a), Hd*math.sin(a); q = max(5, int(6.2832*rr/L3(.34, .48, .8)))
            for i in range(q):
                t = 6.2832*(i+.5*(j % 2))/q; x, y = math.cos(t)*rr, math.sin(t)*rr
                if y < -.75 and abs(x) < .60 and z < 1.12: continue
                es_block(mb, R, (x, y, z), (.12, 6.2832*rr/q*.95, Hd*1.47/rows*1.02), R.choice(_va_CLAY), math.degrees(t), .10, .02 if C.lod == 0 else 0, PLASTER, R.uniform(.82, 1.08)*(1 if z > .4 else .85), ry=-math.degrees(math.atan2(math.sin(a)*Rd, math.cos(a)*Hd)))
        yf = -Rd-.02
        es_block(mb, R, (0, yf+.35, .46), (.94, .62, .96), '#201412', jit=0, bev=0, r=S_PAINT[0], k=.6)
        es_glow(mb, [(x, yf+.03, z) for x, z in ((-.40, .04), (.40, .04), (.40, .52), (.26, .78), (0, .88), (-.26, .78), (-.40, .52))], [tuple(range(7))], [.6, .6, .4, .2, .1, .2, .4], [(1., .55, .2)]*7)
        coal_bed(mb, R, 0, yf-.03, .04, .38, .12, .14)
        for i in (-1, 0, 1): es_flame(mb, R, (i*.2, yf-.02, .1), .40-.08*abs(i), .13, 3)
        for i in range(11): a = math.pi*(i+.5)/11; es_block(mb, R, (-math.cos(a)*.53, yf-.05, .50+math.sin(a)*.50), (.17, .34, .19), '#8E9AAE' if i % 2 else '#7C879C', ry=math.degrees(a)-90, jit=.06, r=S_PAINT[2], k=1.)
        for sg in (-1, 1):
            for z in (.12, .34): el_block(mb, S, (sg*.53, yf-.05, z), (.19, .36, .21), 0, None, .06)
        el_block(mb, S, (0, yf-.28, .03), (1.3, .5, .10), 0, S.choice(ER_PAVE), .05)
        es_rev(mb, ((.36, Hd-.16, .8), (.30, Hd+.10, 1.), (.26, Hd+.60, .95), (.33, Hd+.64, 1.1), (.33, Hd+.74, 1.), (.20, Hd+.74, .5), (.18, Hd+.30, .2)), L3(12, 9, 6), '#A8603F')
        for t in (.9, 2.3, 3.9): es_line_p = [Vector((math.cos(t+.05*k)*(Rd*math.cos(.5+.13*k)+.07), math.sin(t+.05*k)*(Rd*math.cos(.5+.13*k)+.07), Hd*math.sin(.5+.13*k)+.03)) for k in range(5)]; es_tube(mb, es_line_p, [.004, .016, .010, .015, .004], '#4A2A20', 3, caps=False)
    # legna ai lati della bocca e lungo il fianco
    log1 = _va_low(ev_log)
    for j, k in enumerate((6, 5, 4)):
        for i in range(k): log1(mb, R, (.02, .55+i*.19+j*.09, Z+.09+j*.165), (.72+R.uniform(-.05, .05), .55+i*.19+j*.09, Z+.09+j*.165), R.uniform(.08, .095))
    for i in range(3): log1(mb, R, (-2.9+i*.08, -1.45+i*.05, Z+.09+.15*(i == 2)), (-2.35+i*.05, -1.25-i*.08, Z+.10+.15*(i == 2)), .08)
    # tettoia dei vasi
    X0, X1, Y0, Y1 = 1.05, 3.15, -1.2, 1.35; top = Z+2.25
    for x in (X0, X1):
        for y in (Y0, Y1): _va_post(mb, R, S, x, y, Z, top-Z, .17)
        es_red(mb, R, (x, (Y0+Y1)/2, top+.06), (.14, Y1-Y0+.5, .16), long=1, chips=3); es_wood(mb, R, (x, (Y0+Y1)/2, top+.42), (.11, .11, .62), ER_WOOD, 2)
        for sg, y in ((1, Y0), (-1, Y1)): es_beam2(mb, R, (x, y-sg*.12, top+.12), (x, (Y0+Y1)/2, top+.82), .1, .1, ER_WOOD)
    for y in (Y0, Y1): es_red(mb, R, (2.1, y, top-.06), (X1-X0+.45, .14, .18), long=0, chips=3)
    with put(mb, 2.1, (Y0+Y1)/2, 0):
        er_gable(mb, R, 1.62, 1.95, top+.02, top+1.06, 8, 5)
    for z in (Z+.38, Z+.95, Z+1.5): es_wood(mb, R, (2.1, Y1-.22, z), (1.95, .42, .06), ER_WOOD, 0)
    for x in (1.2, 2.1, 3.0): es_wood(mb, R, (x, Y1-.18, Z+.8), (.08, .36, 1.6), ER_DARK, 2)
    pot_ = _va_low(_va_jar); cols = ('#B86A48', '#C98058', '#A0603A', '#D6A078', '#4E9478', '#475F96')
    for j, z in enumerate((Z+.41, Z+.98, Z+1.53)):
        for i in range(6):
            if (i*3+j) % 7 == 5: continue
            pot_(mb, R, 1.32+i*.31, Y1-.22+R.uniform(-.04, .04), z, R.uniform(.10, .135), R.uniform(.22, .36), cols[(i+j*2) % (4 if j < 2 else 6)])
    es_wood(mb, R, (2.1, -.55, Z+.50), (1.3, .5, .07), '#96683E', 0)
    for x in (1.55, 2.65): es_wood(mb, R, (x, -.55, Z+.24), (.09, .42, .46), ER_DARK, 2)
    for i, x in enumerate((1.66, 2.0, 2.36)): pot_(mb, R, x, -.55, Z+.535, .12, .20+.07*(i % 2), cols[i])
    es_block(mb, R, (2.55, -.52, Z+.60), (.22, .26, .14), '#A86848', 14, .12, .04, r=PLASTER, k=1.)
    for x, y, rr, h in ((3.32, -1.4, .24, .55), (.55, -1.42, .26, .62), (.95, -1.55, .17, .36)): _va_jar(mb, R, x, y, Z, rr, h, R.choice(cols[:3]))
    er_lamp(mb, R, X0-.05, Y0-.4, top+.02, 1.)
    el_moss(mb, R, [(R.uniform(-3.1, 3.4), -1.8, R.uniform(-.02, .24)) for _ in range(8)]+[(-3.25, R.uniform(-1.5, 1.8), R.uniform(0, .24)) for _ in range(4)], (.06, .13))
    es_grass(mb, R, [(x, -1.95) for x in (-3.1, -2.2, -.3, .9, 2.0, 3.3)]+[(x, 2.2) for x in (-2.8, -1.4, .2, 1.5, 3.0)]+[(-3.4, y) for y in (-1.2, 0, 1.3)]+[(3.7, y) for y in (-1.2, .1, 1.5)], 1.1)
    return mb, [((-3.2, -1.75, -.9), (3.5, 2.0, Z)), ((-3.2, -2.35, -.5), (3.5, -1.75, -.1), 0., Z), ((3.5, -1.75, -.5), (4.05, 2.0, -.1), Z, 0., 'x'), ((-3.75, -1.75, -.5), (-3.2, 2.0, -.1), 0., Z, 'x'), ((-3.2, 2.0, -.5), (3.5, 2.5, -.1), Z, 0.),
                ((cx-1.05, cy-1.05, Z), (cx+1.05, cy+1.05, Z+2.0)), ((cx-1.45, cy-.6, Z), (cx+1.45, cy+.6, Z+1.3)), ((cx-.65, cy-1.62, Z), (cx+.65, cy+1.45, Z+1.25)), ((0, .5, Z), (.75, 1.75, Z+.55)), ((X0, Y1-.45, Z), (X1, Y1+.08, top)), ((1.42, -.82, Z), (2.78, -.28, Z+.7)),
                *[((x-.1, y-.1, Z), (x+.1, y+.1, top)) for x in (X0, X1) for y in (Y0, Y1)]]


@er_slate
def mountain_pond_pavilion(_):
    """Stagno di giardino 9 x 7 m col bordo di massi e, a destra, padiglione rosso quadrato su pali con la passerella: ninfee, canne, acqua a filo del bordo. La sponda regge 0,9 m di dislivello."""
    mb = MB(); S, R = el_rng('mountain_pond_pavilion'); W = .22
    rad = lambda a: (4.05*(1+.07*math.sin(2*a+.6)+.05*math.sin(3*a+1.1)), 3.0*(1+.06*math.sin(2*a+2.)+.05*math.cos(3*a)))
    pt = lambda a, k=1.: (math.cos(a)*rad(a)[0]*k, math.sin(a)*rad(a)[1]*k)
    def tone(u, v):
        x, y = pt(6.2832*(1-u), v); q = max(0, n3((x*.75, y*2.3, 3), 1.)*1.5-.25)+max(0, v-.86)*2.2+max(0, n3((x*2.4, y*5.2, 9), 1.)-.38); q = min(1, q)
        return tuple(lerp(g, h, q) for g, h in zip((.13, .38, .42), (.62, .86, .88)))
    old = getattr(mb, 't', None); mb.t = None
    sheet(mb, lambda u, v: Vector((*pt(6.2832*(1-u), v), W)), L3(40, 28, 18), L3(12, 6, 3), PLASTER, tone, lambda u, v: (tri_wave(u*4), .2+.5*v)); mb.t = old
    n = L3(38, 38, 26)
    for i in range(n):                                                                               # sponda: massi in due corsi, il secondo a scalare
        a = 6.2832*i/n; x, y = pt(a, 1.035); w = 6.2832*3.5/n; g = S.uniform(.9, 1.15)
        el_block(mb, S, (x, y, W-.28), (w*g*1.12, S.uniform(.42, .62), S.uniform(.66, .80)), math.degrees(math.atan2(math.cos(a)*3., -math.sin(a)*4.05)), None, .20)
        x2, y2 = pt(a+.08, 1.09); el_block(mb, S, (x2, y2, -.52), (w*1.35, .60, .80), math.degrees(a)+90, None, .16, cheap=True)
        if i % 3 == 0: el_moss(mb, R, [(x, y, W+(.02 if i == 36 else .09))]*1, (.14, .26))        # il masso 36 e' piu' basso
    # padiglione su pali
    px, py, s_, Z = 1.75, .55, 1.25, .62; top = Z+2.2
    with put(mb, px, py, 0):
        for x in (-s_, s_):
            for y in (-s_, s_): el_block(mb, S, (x, y, -.05), (.36, .36, .8), 0, None, .08); es_red(mb, R, (x, y, (top+.2)/2+.1), (.17, .17, top-.2), chips=3, long=2)
        em_deck(mb, R, -s_-.2, s_+.2, -s_-.2, s_+.2, Z)
        for y in (-s_, s_): es_red(mb, R, (0, y, Z-.17), (2*s_+.5, .15, .16), long=0); es_red(mb, R, (0, y, top-.05), (2*s_+.45, .14, .18), long=0); 
        for x in (-s_, s_): es_red(mb, R, (x, 0, Z-.15), (.15, 2*s_+.4, .16), long=1); es_red(mb, R, (x, 0, top-.02), (.14, 2*s_+.45, .18), long=1)
        _va_brackets(mb, R, (-s_, s_), (-s_, s_), top-.05, .08)
        em_rail(mb, R, (-s_, s_), (s_, s_), Z, .72); em_rail(mb, R, (s_, -s_), (s_, s_), Z, .72); em_rail(mb, R, (-s_, -s_), (-s_, s_), Z, .72)
        for sg in (-1, 1): em_rail(mb, R, (sg*s_, -s_), (sg*.62, -s_), Z, .72)
        _va_pagoda(mb, R, s_+.85, s_+.85, top+.06, 1.35, .10, .10, 7, 5)
        es_rev_at(mb, 0, 0, top+1.38, ((.20, 0, .7), (.24, .10, 1.), (.12, .20, .9), (.17, .32, 1.1), (.08, .44, 1.), (0, .58, 1.2)), L3(10, 8, 6), ES_BRONZE)
        er_table(mb, R, 0, .25, Z, .8, .6, .38); er_small(eg_kettle, mb, R, (0, .28, Z+.43), .10, '#3E8E72', EG_RED); er_lamp(mb, R, 0, -s_-.02, top-.12, 1.)
        for sg in (-1, 1): es_block(mb, R, (sg*.75, .25, Z+.07), (.46, .46, .12), EG_BLUE if sg < 0 else '#A83A2A', 8*sg, .1, .05, r=PLASTER, k=1.)
    # passerella dalla sponda davanti
    y0, y1 = -3.45, py-s_-.18; zf = lambda t: lerp(.30, Z, t)
    for i in range(L3(13, 9, 5)):
        t = (i+.5)/L3(13, 9, 5); es_wood(mb, R, (px, lerp(y0, y1, t), zf(t)-.03), (1.22, (y1-y0)/L3(13, 9, 5)-.02, .07), R.choice(EM_WOOD), 0)
    for sg in (-1, 1):
        es_beam2(mb, R, (px+sg*.5, y0, zf(0)-.14), (px+sg*.5, y1, Z-.13), .15, .1, ER_DARK)
        for t in (.04, .5, .96): y = lerp(y0, y1, t); es_red(mb, R, (px+sg*.62, y, zf(t)+.18), (.10, .10, 1.2), long=2, chips=2)
        es_beam2(mb, R, (px+sg*.62, y0-.1, zf(0)+.72), (px+sg*.62, y1+.05, Z+.72), .08, .08, ES_RED)
    # verde d'acqua
    for x, y, r in ((-2.5, -.4, .34), (-1.9, .3, .28), (-2.2, 1.0, .36), (-.9, -1.2, .30), (-.6, 1.7, .32), (-1.4, 1.5, .24), (-2.9, .5, .22), (-1.4, -.7, .22)):
        ev_disc(mb, (x, y, W+.02), r, r*.94, R.choice(('#4EA83C', '#64BC48', '#3C9440')), L3(12, 9, 6), 1., R.uniform(0, 6.28), .22)
    for x, y in ((-2.25, .25), (-1.0, 1.35)): ew_lotus(mb, R, (x, y, W+.16), .22, 1.); es_tube(mb, [(x, y, W-.02), (x, y, W+.16)], .02, '#548A30', 4)
    for a in (2.2, 2.6, 3.5, 3.8, 4.1, .9):
        x, y = pt(a, .90)
        for _ in range(en_k(20, 6, .5, .3)): ew_blade(mb, (x+R.gauss(0, .16), y+R.gauss(0, .13), W-.05), R.uniform(0, 6.28), R.uniform(.1, .3), R.uniform(.7, 1.25), .020*L3(1, 1.6, 2.4), R.choice(EW_RICE), 1., .75)
    for a, s in ((2.9, .8), (1.7, .7), (5.75, .75), (4.45, .6)): x, y = pt(a, 1.18); er_bush(mb, R, (x, y, -.15), s, 80)
    es_grass(mb, R, [pt(.42*k, 1.17) for k in range(15)], 1.3)
    q = [((-4.3, -1.2, -.9), (-3.2, 1.4, .5)), ((3.35, -1.2, -.9), (4.4, 1.6, .5)), ((-3.6, 1.2, -.9), (-1.8, 2.7, .5)), ((-2.0, 2.3, -.9), (1.6, 3.4, .5)), ((1.4, 2.0, -.9), (3.6, 3.0, .5)), ((-3.6, -2.7, -.9), (-1.8, -1.0, .5)), ((-2.0, -3.3, -.9), (px-.66, -2.2, .5)), ((px+.66, -3.0, -.9), (3.7, -1.1, .5)), ((-3.3, -2.3, -.9), (px-.66, 2.4, .10)), ((px+.66, -2.3, -.9), (3.5, 2.4, .10))]
    q += [((px-.62, y0-.55, -.5), (px+.62, y0, 0), 0., .30), ((px-.62, y0, -.5), (px+.62, y1, .2), .30, Z), ((px-s_-.2, py-s_-.2, -.5), (px+s_+.2, py+s_+.2, Z))]
    q += [((px+a, py+b, Z), (px+c, py+d, Z+.8)) for a, b, c, d in ((-s_, s_-.06, s_, s_+.06), (s_-.06, -s_, s_+.06, s_), (-s_-.06, -s_, -s_+.06, s_), (-s_, -s_-.06, -.62, -s_+.06), (.62, -s_-.06, s_, -s_+.06))]
    q += [((px+sg*.62-.05, y0, .2), (px+sg*.62+.05, y1, Z+.75)) for sg in (-1, 1)]
    return mb, q


# ================================================================ muri e strada
@er_slate
def mountain_garden_wall(_):
    """Muro di giardino intonacato di 3 m con copertina di tegole, dello stesso profilo della porta a luna (H 2,55): due facce buone, fondamenta di conci fino a -0,9."""
    mb = MB(); S, R = el_rng('mountain_garden_wall'); H, t = 2.55, .32; nx, nz = L3(6, 4, 2), L3(4, 3, 1)
    for sg in (-1, 1):
        vs, ks = [], []
        for j in range(nz+1):
            for i in range(nx+1): x, z = lerp(-1.5, 1.5, i/nx), lerp(.2, H, j/nz); vs.append((x, sg*(t/2+(.012*n3((x*1.3, z*1.3, sg*4), 1.) if 0 < i < nx else 0)), z)); ks.append(.90+.10*min(1, z/1.2)+.10*n3((x*.9, z*.9, sg*7), 1.)*(0 < i < nx))
        F = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]
        es_add(mb, vs, F if sg < 0 else [f[::-1] for f in F], _va_PLASTER, ks=ks)
        for k in range(L3(3, 1, 0)):                                                                  # crepe e una scrostatura coi mattoni sotto
            p = [(R.uniform(-1.3, 1.3), R.uniform(1.0, 2.3))]
            for _i in range(4): p.append((p[-1][0]+R.uniform(-.09, .09), p[-1][1]-R.uniform(.05, .15)))
            for a, b in zip(p, p[1:]): es_bar(mb, (a[0], sg*(t/2+.004), a[1]), (b[0], sg*(t/2+.004), b[1]), .010, .012, '#A89878')
    for x in (-1.5, 1.5): es_add(mb, [(x, -t/2, 0), (x, t/2, 0), (x, t/2, H), (x, -t/2, H)], [(0, 1, 2, 3) if x > 0 else (0, 3, 2, 1)], _va_PLASTER, .85)
    ea_courses(mb, S, -1.5, 1.5, 0, 0, .34, t+.12, .34, (.4, .7)); ea_courses(mb, S, -1.5, 1.5, 0, _va_FOUND, 0, t+.10, .45, (.7, 1.0), True)
    for sg in (-1, 1): ea_tiles(mb, R, -1.5, 1.5, sg*.38, H+.03, 0, H+.3, .0, .25)
    es_bar(mb, (-1.5, 0, H-.01), (1.5, 0, H-.01), .1, t+.08, '#3A4256'); k = L3(6, 4, 2)
    es_tube(mb, [(lerp(-1.5, 1.5, i/k), 0, H+.32) for i in range(k+1)], .075, '#384055', L3(7, 5, 4), smooth=False); es_tube(mb, [(-1.5, 0, H+.40), (1.5, 0, H+.40)], .042, '#525C74', L3(6, 4, 3), smooth=False)
    el_moss(mb, R, [(R.uniform(-1.4, 1.4), sg*(t/2+.07), R.uniform(.0, .34)) for sg in (-1, 1) for _ in range(5)], (.05, .11))
    ea_ivy(mb, R, 1.05, -.18, .1, 1.7, 60)
    ea_foot(mb, R, [(-1.2, -.27), (-.3, -.26), (.7, -.27), (1.3, -.27)]); es_grass(mb, R, [(-1.1, .28), (.1, .28), (1.1, .28)], .9)
    return mb, [((-1.5, -t/2, _va_FOUND), (1.5, t/2, H+.3))]


@er_slate
def mountain_garden_pillar(_):
    """Pilastro d'angolo o di fine muro: conci in basso, intonaco, cappello a quattro falde di tegole e pomello. Chiude la copertina dei muri di giardino e raccorda i salti di quota."""
    mb = MB(); S, R = el_rng('mountain_garden_pillar'); w, H = .56, 2.72
    for j, z in enumerate((-.68, -.24)): el_block(mb, S, (0, 0, z), (w+.16, w+.16, .44), 0, None, .04)
    for j in range(2):
        for sx in (-1, 1): el_block(mb, S, (sx*(w/4+.03), 0, .10+j*.2), (w/2+.05, w+.12, .19), 0, None, .05)
    es_block(mb, R, (0, 0, (H+.38)/2), (w, w, H-.38), _va_PLASTER, jit=.01, bev=.03, r=PLASTER, k=1.)
    es_block(mb, R, (0, 0, H-.10), (w+.09, w+.09, .10), '#8E929A', jit=.03, bev=.02, r=PLASTER, k=1.)
    es_rev(mb, ((w*1.05, H-.03, .7), (w*1.12, H+.03, 1.), (w*.55, H+.24, .95), (.10, H+.44, 1.1), (0, H+.46, 1.)), 4, '#3D465C')
    for i in range(4): a = math.pi/4+i*math.pi/2; es_tube(mb, [(math.cos(a)*w*1.15, math.sin(a)*w*1.15, H+.08), (math.cos(a)*w*.55, math.sin(a)*w*.55, H+.27), (0, 0, H+.48)], [.05, .045, .04], '#525C74', L3(6, 4, 3))
    es_rev_at(mb, 0, 0, H+.44, ((.11, 0, .8), (.13, .07, 1.), (.07, .13, .9), (.10, .22, 1.1), (0, .32, 1.2)), L3(9, 7, 5), '#8E929A')
    el_moss(mb, R, [(R.uniform(-.3, .3), -.36, R.uniform(0, .3)) for _ in range(4)], (.05, .09)); es_grass(mb, R, [(-.36, -.36), (.36, -.34), (.36, .36), (-.34, .38)], .9)
    return mb, [((-w/2-.03, -w/2-.03, -.9), (w/2+.03, w/2+.03, H+.2))]


@er_slate
def mountain_gate_open(_):
    """Portone di giardino con le ante aperte verso l'interno (+Y): luce 1,9 m, tettuccio di tegole, soglia; modulo di 3 m in fila coi muri di giardino."""
    mb = MB(); S, R = el_rng('mountain_gate_open')
    for x in (-1.22, 1.22):
        el_block(mb, S, (x, 0, -.35), (.56, .5, 1.15), 0, None, .04); es_red(mb, R, (x, 0, 1.45), (.28, .32, 2.45), chips=6, long=2); es_red(mb, R, (x*1.12, -.02, .42), (.16, .38, .2), chips=2)
        sg = 1 if x > 0 else -1
        with put(mb, x-sg*.15, .14, 0, sg*-4):                                                           # anta girata di 90 gradi, contro il muro
            for i in range(4): es_wood(mb, R, (0, .12+i*.24, 1.28), (.07, .232, 2.12), '#A82E1C', 2)
            for z in (.4, 1.25, 2.15): es_red(mb, R, (-sg*.05, .48, z), (.05, .94, .10), chips=1, long=1)
            es_ring(mb, (-sg*.10, .78, 1.3), .10, .02, '#B08A45', 'x', L3(12, 8, 6))
    es_red(mb, R, (0, 0, 2.55), (2.95, .3, .22), chips=4, long=0); es_red(mb, R, (0, 0, 2.86), (2.2, .22, .12), chips=3, long=0)
    for x in (-.75, 0, .75): es_wood(mb, R, (x, 0, 2.73), (.14, .22, .16), '#8A2A1A', long=2)
    for i in range(3): el_block(mb, S, (-.72+i*.72, 0, -.30), (.70, .62, .66), 0, S.choice(ER_PAVE), .03)
    es_add(mb, [(-1.35, -.06, 2.92), (1.35, -.06, 2.92), (.55, -.06, 3.22), (0, -.06, 3.30), (-.55, -.06, 3.22)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], '#96301E', .9)
    for sg in (-1, 1): ea_tiles(mb, R, -1.7, 1.7, sg*.78, 2.88, 0, 3.40, .2, .31, 2); es_tube(mb, [(-1.7, sg*.78, 3.02), (-1.05, sg*.78, 2.82), (0, sg*.78, 2.80), (1.05, sg*.78, 2.82), (1.7, sg*.78, 3.02)], .045, '#A8361F', L3(6, 4, 3), smooth=False); es_tube(mb, [(x, sg*.38, 2.84) for x in (-1.5, 1.5)], .07, '#7A2A1C', L3(7, 5, 4))
    ea_ridge(mb, R, -1.7, 1.7, 0, 3.44, .1)
    er_lamp(mb, R, 0, -.42, 2.84, .95)
    for x in (-1.5, 1.5): es_rope(mb, [(x, -.74, 2.86), (x, -.75, 2.5)], .012); es_tassel(mb, R, (x, -.75, 2.5), .26, .06)
    ea_foot(mb, R, [(-1.45, -.36), (1.45, -.34), (-1.1, -.36)]); el_moss(mb, R, [(-1.35, -.28, .1), (1.3, -.3, .1)], (.07, .13))
    return mb, [((-1.5, -.24, -.9), (-1.06, .24, 2.8)), ((1.06, -.24, -.9), (1.5, .24, 2.8)), ((-1.16, .15, 0), (-1.0, 1.15, 2.3)), ((1.0, .15, 0), (1.16, 1.15, 2.3)), ((-1.06, -.35, -.9), (1.06, .35, .02)), ((-1.5, -.24, 2.44), (1.5, .24, 3.2))]


def _va_field(name, seed):
    @er_slate
    def go(_):
        """Muretto di campo a secco, 3 m, alto 0,8: corsi irregolari, coltelli di pietra in cima, muschio e fiori. Le teste sono piene: due moduli si toccano o si incrociano ad angolo."""
        mb = MB(); S, R = el_rng(name); H = .80; el_core(mb, (0, 0, (H+_va_FOUND)/2-.06), (2.9, .30, H-_va_FOUND-.14))
        for y in (-.17, .17):
            z = -.12
            for j, h in enumerate((.26, .24, .22, .20)):
                x = -1.52
                while x < 1.5:
                    w = S.uniform(.26, .58)*L3(1, 1.2, 1.9); w = 1.52-x if 1.52-x-w < .2 else w
                    el_block(mb, S, (x+w/2, y*(1.12-.10*j), z+h/2), (w-.012, .30, h*S.uniform(.95, 1.1)), S.uniform(-4, 4), None, .16, rx=S.uniform(-3, 3)); x += w
                z += h-.005
        el_block(mb, S, (0, 0, -.5), (3.0, .5, .8), 0, None, .02, cheap=True)
        x = -1.5
        while x < 1.48:                                                                              # coltelli in cima
            w = S.uniform(.16, .34)*L3(1, 1.3, 2.4); w = min(w, 1.52-x); el_block(mb, S, (x+w/2, S.uniform(-.02, .02), H+.02), (w-.01, S.uniform(.38, .48), S.uniform(.16, .25)), S.uniform(-7, 7), None, .18, ry=S.uniform(-8, 8)); x += w
        el_moss(mb, R, [(R.uniform(-1.4, 1.4), R.choice((-.12, 0, .12)), H+.10) for _ in range(8)]+[(R.uniform(-1.4, 1.4), R.choice((-.33, .33)), R.uniform(0, .5)) for _ in range(8)], (.08, .18))
        el_grass(mb, R, [(R.uniform(-1.3, 1.3), 0, H+.08) for _ in range(3)], 1.); es_grass(mb, R, [(-1.35+i*.45, R.choice((-.40, .40))) for i in range(7)], 1.2)
        if seed: er_bush(mb, R, (.75, -.52, -.05), .55, 60); ek_flowers(mb, R, (.75, -.72, .32), .3, 10); er_bush(mb, R, (-1.0, .55, -.05), .45, 45)
        else: ek_flowers(mb, R, (-.6, -.45, .16), .5, 12, '#F0B8C0')
        return mb, [((-1.52, -.25, -.9), (1.52, .25, H+.1))]
    return go


def _va_road(name, w, up=0.):
    @er_slate
    def go(_):
        """Tratto di strada lastricata, 1,8 m di lunghezza lungo Y: lastroni irregolari a filo (up = salita per metro verso +Y), erba e petali nei giunti."""
        mb = MB(); S, R = el_rng(name); ny = 3
        for j in range(ny):
            x = -w/2+S.uniform(-.12, .05); y = -.9+(j+.5)*1.8/ny
            while x < w/2-.15:
                q = S.uniform(.48, .92); q = w/2-x+S.uniform(-.05, .1) if w/2-x-q < .35 else q
                _va_flag(mb, S, x+q/2, y+S.uniform(-.05, .05), .035+up*y+S.uniform(-.012, .012), q*1.02, 1.8/ny*S.uniform(.98, 1.10), S.uniform(-7, 7), .22, L3(8, 7, 5)); x += q
        es_anchor(mb, R)
        if C.lod < 2: el_moss(mb, R, [(R.uniform(-w/2, w/2), t, up*t) for t in (-.8, -.4, 0, .4, .8)], (.05, .10))
        es_grass(mb, R, [(sg*(w/2+R.uniform(-.02, .10)), y) for sg in (-1, 1) for y in (-.75, -.3, .15, .6)]+[(R.uniform(-w/2, w/2), -.9+k*.6) for k in range(4)], .75)
        return mb, []
    return go


# ================================================================ verde
def _va_cherry(name, tall, lean):
    def go(_):
        """Ciliegio da frutto in fiore: tronco corto e largo, cinque rami, nuvole di fiori rosa, petali a terra."""
        mb = MB(); S, R = el_rng(name); H = tall
        en_bark(mb, S, [(0, 0, -.35), (lean*.2, 0, .3), (lean*.5, .03, .85), (lean*.7, 0, 1.35)], [.34, .24, .20, .19], '#6A4C3C', .15, 6, L3(12, 8, 5), L3(12, 8, 4), 1.2, .15)
        for i in range(5): a = 1.256*i+.4; d = Vector((math.cos(a), math.sin(a), 0)); en_bark(mb, S, [d*.12+Vector((0, 0, .20)), d*.42+Vector((0, 0, .03)), d*.70+Vector((0, 0, -.12))], [.11, .07, .02], '#6A4C3C', .1, 3, L3(6, 5, 3), L3(6, 4, 2), .5)
        pads = []; b = Vector((lean*.7, 0, 1.30))
        for i in range(6):
            a = 1.05*i+S.uniform(-.25, .25); q = S.uniform(1.15, 1.75) if i < 5 else .15; e = b+Vector((math.cos(a)*q, math.sin(a)*q, H*S.uniform(.22, .40)+(.55 if i == 5 else 0))); m = b.lerp(e, .5)+Vector((0, 0, .16))
            es_tube(mb, [b, b.lerp(m, .5), m, e], [.13, .10, .075, .035], '#5E4438', L3(7, 5, 3), jit=.14, seed=i); pads.append((e+Vector((0, 0, .12)), S.uniform(.80, 1.02)))
            for sg in (-1, 1): t = m+Vector((-math.sin(a)*sg*.55, math.cos(a)*sg*.55, S.uniform(.30, .55))); es_tube(mb, [m, t], [.05, .02], '#5E4438', L3(5, 4, 3)); pads.append((t+Vector((0, 0, .08)), S.uniform(.52, .70)))
        spray_crown(name, 'vale_garden', FULL_VALE['cherry'], [(c, (s, s, s*.70)) for c, s in pads], .44, 4.7, low=-.85, hang=.35, tufts=.7, fit=.93, lift=(.36, .85), stand=.35, arch=.24, sky=-.62, sunny=.55); old = MB()
        for c, s in pads:                                                                             # sorteggi dei petali di prima: tengono fermi quelli a terra e l'erba
            for _ in range(en_k(int(215*s), 8, .36, .13)):
                d = en_dir(R, -.45, 1.); p = c+Vector((d.x*s*.95, d.y*s*.95, d.z*s*.62+.03))*1.; q = c+(p-c)*R.uniform(.66, 1.04)
                en_leaf(old, q, d+Vector((R.gauss(0, .3), R.gauss(0, .3), .25)), R.uniform(.070, .122)*L3(1, 1.55, 2.6), R.choice(_va_PINK if R.random() < .93 else EN_LEAF), .80+.24*max(0, d.z), R.uniform(0, 6.28), .68)
        for _ in range(en_k(70, 10, .4, .2)): a, q = R.uniform(0, 6.28), R.uniform(.3, 2.1); en_leaf(mb, (math.cos(a)*q, math.sin(a)*q, .03), (R.gauss(0, .15), R.gauss(0, .15), 1), .045*L3(1, 1.4, 2.), R.choice(_va_PINK), 1.05, R.uniform(0, 6.28))
        es_grass(mb, R, [(math.cos(a)*.45, math.sin(a)*.45) for a in (.2, 1.3, 2.6, 3.7, 5.)], 1.2)
        return mb, [((-.26+lean*.2, -.24, -.3), (.26+lean*.4, .24, 1.5))]
    return go


_va_PIECES = {f.__name__: f for f in (mountain_lane_teahouse, mountain_dyer_shed, mountain_round_granary, mountain_potter_kiln, mountain_pond_pavilion, mountain_garden_wall, mountain_garden_pillar, mountain_gate_open)}
_va_PIECES.update(mountain_field_wall=_va_field('mountain_field_wall', 0), mountain_field_wall_b=_va_field('mountain_field_wall_b', 1),
                  mountain_road_flags_a=_va_road('mountain_road_flags_a', 2.3), mountain_road_flags_b=_va_road('mountain_road_flags_b', 2.5),
                  mountain_road_flags_up_a=_va_road('mountain_road_flags_up_a', 2.3, .10), mountain_road_flags_up_b=_va_road('mountain_road_flags_up_b', 2.5, .10),
                  mountain_cherry_a=_va_cherry('mountain_cherry_a', 4.0, .25), mountain_cherry_b=_va_cherry('mountain_cherry_b', 3.4, -.35))
BARE.update(_va_PIECES)                                                                              # erba e muschio sono gia' nei pezzi
LATE.update(_va_PIECES)
