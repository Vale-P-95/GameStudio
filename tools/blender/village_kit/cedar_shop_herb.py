# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
# Bottega dell'erborista (cedar-deep-dettagli-1-negozi, in basso a sinistra). Fronte -Y (timpano), banco a L sul fronte e sul fianco sinistro,
# muri di assi sul retro e a destra. Usa le primitive hb_ di cedar_herbalist.py; prefisso hs_.
SHOP_HERB = {}
def hs_valance(mb, R, a, b, z, out, w=.22):
    """Mantovana a festoni: assicelle dal fondo tondo tra a e b (x, y), appese alla quota z; out = verso esterno in gradi."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b-a; L = d.length; n = max(3, round(L/L3(w, w*1.6, w*3))); s = L/n
    with put(mb, a.x, a.y, z, math.degrees(math.atan2(d.y, d.x))):
        for i in range(n):
            x0, x1, m = i*s+.004, (i+1)*s-.004, (i+.5)*s
            pts = [(x0, 0), (x1, 0), (x1, -.12), (m+s*.30, -.18), (m, -.20), (m-s*.30, -.18), (x0, -.12)]
            pts = [pts[0], pts[1], pts[2], (m+s*.18, -.195), (m-s*.18, -.195), pts[6]]
            if C.lod: pts = [(x0, 0), (x1, 0), (x1, -.12), (m, -.20), (x0, -.12)]
            cp_prism(mb, R, pts, .035, R.choice(('#B0582A', '#9C4A24', '#BC6A32')), y=.012*(i % 2))
        with tint(mb, HB_DARK): hb_box(mb, R, (L/2, 0, .015), (L, .07, .07), 0)
def hs_drawer(mb, R, x, y, z, w, h):
    """Fronte di cassetto in rilievo con maniglia di ferro (faccia verso -Y)."""
    with tint(mb, HB_DARK): hb_box(mb, R, (x, y+.004, z), (w+.06, .025, h+.06), 0)
    with tint(mb, '#A8643A'): hb_box(mb, R, (x, y-.018, z), (w, .035, h), 0)
    with tint(mb, '#4A4A54'):                                                                     # maniglia a staffa
        hb_box(mb, R, (x, y-.068, z-.025), (.19, .026, .032), 0)
        for sg in (-1, 1): hb_box(mb, R, (x+sg*.082, y-.048, z-.002), (.034, .03, .072), 2)
def hs_bunch(mb, R, x, y, z, L, cols):
    """Mazzo appeso della bottega: il mazzo grande di hx_bunch; il viola e' fatto di foglie colorate (una superficie in meno)."""
    with hs_far():
        if C.lod == 1 and y > .5: return                             # dal secondo livello, quelli dentro in ombra non servono
        if cols is HB_PURPLE: hb_bunch(mb, R, x, y, z, L*1.12, cols)
        else: hx_bunch(mb, R, x, y, z, L*1.12, list(cols), 90 if x < -1.45 else 0)
def hs_planks(mb, R, x0, x1, y, z0, z1, cols=('#96603A', '#A66C40', '#885232'), w=.20):
    """Parete di assi verticali sul piano y (fronte -Y, vista dai due lati)."""
    n = max(1, round((x1-x0)/L3(w, w*1.8, w*4)))
    for i in range(n):
        with tint(mb, R.choice(cols)): hb_box(mb, R, (lerp(x0, x1, (i+.5)/n), y+R.uniform(-.006, .006), (z0+z1)/2), ((x1-x0)/n+.004, .06, z1-z0), 2)
# Versione leggera (24/12): sul PC in QHD il pezzo costava troppo. La minuteria usa i tagli del LOD1 gia' dal vicino,
# perche' il banco si guarda da 6-15 m; niente decimazione (cedar_light/forest_herb_shop.txt = 1), cosi' non si aprono buchi.
@contextmanager
def hs_far():
    """Costruisce quello che sta dentro con i tagli del LOD1 (o del livello corrente, se piu' lontano)."""
    global C
    old = C; C = LodCfg(max(old.lod, 1))
    try: yield
    finally: C = old
def hs_leaves(mb, R, p, rad, k, cols, L=.11, w=.032, up=.5, q=1.):
    """hb_leaves con meta' delle foglie, piu' larghe: stessa massa di colore."""
    if C.lod == 0: k, L, w = k//2, L*1.12, w*1.55
    hb_leaves(mb, R, p, rad, k, cols, L, w, up, q)
def hs_shakes(mb, R, f, inside, **kw):
    """hx_shakes con la fodera sotto le scandole a maglia larga (non si vede quasi mai)."""
    global sheet
    full = sheet
    sheet = lambda m, g, nu, nv, *a, **k: full(m, g, min(nu, 4), min(nv, 5), *a, **k)
    try: hx_shakes(mb, R, f, inside, **kw)
    finally: sheet = full
def hs_barge(mb, R, f, u, out, col, w=.15):
    """Tavola di bordo del timpano in un solo listello continuo lungo la falda."""
    k = L3(5, 3, 2); out = Vector(out); n_out = out.normalized()*.045; rw = R.choice(W_PAINT)
    P_ = [f(u, i/k)+out for i in range(k+1)]; P_[0] += (P_[0]-P_[1]).normalized()*.03
    vs, us = [], []
    for i, pt in enumerate(P_):
        side = (P_[min(i+1, k)]-P_[max(i-1, 0)]).normalized().cross(n_out).normalized()*(w/2)
        vs += [pt-side-n_out, pt+side-n_out, pt+side+n_out, pt-side+n_out]; us += [uv(rw, i/k, v) for v in (.1, .4, .6, .9)]
    F = [(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in range(k) for j in range(4)]+[(0, 3, 2, 1), tuple(k*4+j for j in range(4))]
    if (vs[1]-vs[0]).cross(vs[5]-vs[0]).dot(vs[0]-(vs[0]+vs[2])/2) < 0: F = [g[::-1] for g in F]
    with tint(mb, col): mb.add(vs, F, us, [.9]*len(vs), smooth=False)
def hs_ware(mb, R, x, y, z, r, h, col, neck=False):
    """Vaso o ampolla: cinque lati, senza fondo; dal secondo livello tre lati e due anelli."""
    if C.lod:
        with tint(mb, col): lathe(mb, [(r, 0, .7), (r*.9, h*.6, 1.15), (0, h*.95, .8)], PLASTER, (x, y, z), n=4)
        return
    prof = [(r, 0, .7), (r*1.05, h*.45, 1.15), (r*.30, h*.68, .9), (r*.32, h, 1.25), (0, h, .7)] if neck else [(r*.8, 0, .7), (r, h*.55, 1.1), (r*.5, h*.85, .8), (0, h*.9, 1.1)]
    with tint(mb, col): lathe(mb, prof, PLASTER, (x, y, z), n=5)
def hs_shelves(mb, R, x0, x1, y, z0, levels, d=.26):
    """Lo scaffale di hb_shelves con assi a spigolo vivo e merce a pochi lati."""
    H = levels[-1]+.34
    with tint(mb, HB_DARK):
        for x in (x0, x1): hb_box(mb, R, (x, y-d/2, (z0+H)/2), (.06, d, H-z0), 2)
    for z in levels+[H]:
        with tint(mb, HB_WOOD): hb_box(mb, R, ((x0+x1)/2, y-d/2, z), (x1-x0+.1, d+.02, .045), 0)
    if C.lod == 2: return
    for z in levels:
        x = x0+.12
        while x < x1-.10:
            k = R.random()
            if k < .5: r = R.uniform(.062, .09); hs_ware(mb, R, x, y-d/2, z+.022, r, R.uniform(.17, .27), R.choice(('#A8603A', '#C98A4A', '#5E7A68', '#8E4A30', '#D0AE7A'))); x += r*2+.14
            else: hs_ware(mb, R, x, y-d/2, z+.022, .052, R.uniform(.22, .28), R.choice(HB_GLASSES), True); x += .23
def hs_basket(mb, x, y, z, r, h):
    """Cesto: intero da vicino, tre anelli dal secondo livello."""
    if C.lod == 0:
        with hs_far(): hb_basket(mb, x, y, z, r, h)
    elif C.lod == 1:
        with tint(mb, '#A87C46'): lathe(mb, [(r*.75, 0, .6), (r, h*.75, 1.1), (0, h*.8, .4)], WOODS[1], (x, y, z), n=6)
def hs_mortar(mb, R, x, y, z, r, col='#8C8C86'):
    if C.lod == 0:
        with hs_far(): hb_mortar(mb, R, x, y, z, r, col)
    elif C.lod == 1:
        with tint(mb, col): lathe(mb, [(r*.7, 0, .6), (r*1.1, r*1.25, 1.15), (0, r*.9, .4)], PLASTER, (x, y, z), n=6)
def forest_herb_shop(R):
    """Banco dell'erborista: cassetti, ampolle, libro, mortaio, mazzi appesi, frontone con mantovana, stendardo azzurro, lanterna, vasi."""
    mb = MB(); X, Yf, Yb = 1.38, -1.05, 1.12; F, top = .14, 1.0
    HB_FAR[0] = True
    # basamento di pietra, assito, lastricato e gradini
    for x0, y0, rz, w in face_sides(-1.46, 1.46, Yf-.12, Yb+.08):
        with put(mb, x0, y0, 0, rz), tint(mb, '#7E8878'): stone_field(mb, R, 0, w, -.20, .10, .07, row=(.30, .31), wd=(.55, .95))
    with tint(mb, HB_WOOD):
        for i in range(L3(12, 8, 4)): k = L3(12, 8, 4); hb_box(mb, R, (lerp(-1.46, 1.46, (i+.5)/k), (Yf-.12+Yb+.08)/2, F-.03), (2.92/k-.012, Yb-Yf+.2, .06), 1)
    for x, y, sx, sy in ((-.55, -1.42, .50, .26), (-.02, -1.44, .48, .24), (.50, -1.41, .52, .27), (1.02, -1.43, .46, .24), (1.46, -1.34, .34, .26)):
        hb_rock(mb, R, (x, y, .015), (sx, sy, .09), R.choice(HB_STONE), R.uniform(-8, 8), p=5, n=L3(7, 6, 5), m=3)
    hb_rock(mb, R, (-1.05, -1.33, .055), (.62, .32, .15), '#8C969A', 4, p=6, rough=.06, n=L3(7, 6, 5), m=3)
    hb_rock(mb, R, (-1.05, -1.53, .02), (.58, .22, .08), '#788690', -3, p=6, rough=.06, n=L3(7, 6, 5), m=3)
    with tint(mb, HB_DARK): hb_box(mb, R, (0, Yf-.12, F-.05), (2.94, .07, .11), 0)
    # pareti di assi sul retro e a destra, con le traverse
    hs_planks(mb, R, -X, X, Yb, F, 2.24)
    with put(mb, X+.02, Yb, 0, -90): hs_planks(mb, R, 0, Yb-Yf, 0, F, 2.24)
    with tint(mb, HB_WOOD):
        for z in (.30, 1.55): hb_box(mb, R, (0, Yb+.05, z), (2*X, .05, .10), 0); hb_box(mb, R, (X+.07, (Yf+Yb)/2, z), (.05, Yb-Yf, .10), 1)
    # pali, piedi di pietra, travi di gronda, saette
    with hs_far(), tint(mb, HB_WOOD):
        for x in (-X, X):
            for y in (Yf, Yb): plank(mb, R, (x, y, (F+2.24)/2), (.14, .14, 2.24-F), long=2, bev=.022)
            plank(mb, R, (x, 0, 2.25), (.15, Yb-Yf+.42, .13), long=1, bev=.02)
        for y in (Yf, Yb): plank(mb, R, (0, y, 2.24), (2*X+.30, .14, .13), bev=.02)
        for x in (-X, X):
            s = -math.copysign(1, x)
            log(mb, R, (x, Yf, 1.86), (x+s*.34, Yf, 2.19), .045, .04, wob=.05, seg=1); log(mb, R, (x, Yf, 1.86), (x, Yf+.34, 2.19), .045, .04, wob=.05, seg=1)
    # tetto a due falde col timpano sul fronte, gronde rialzate
    RX, y0, y1, ze, zr = 1.80, -1.45, 1.40, 2.17, 3.17
    def face(sg):
        return lambda u, v: Vector((sg*lerp(RX, 0, v), lerp(y0, y1, u), lerp(ze, zr, v)-.09*math.sin(math.pi*v)+.11*(2*u-1)**2*(1-v)**2+.05*(2*u-1)**4*v))
    for sg in (-1, 1):
        f = face(sg)
        hs_shakes(mb, R, f, (0, 0, 1.9), ex=.28, w=.26, th=.042, cols=HB_SHAKES, lining=HB_LINING, moss=.04)
        for u, sy in ((0, -1), (1, 1)): hs_barge(mb, R, f, u, (0, sy*.04, .012), '#8E4C2A', .15)
    with tint(mb, '#96542E'):
        n = L3(4, 3, 2); hz = lambda t: zr+.07+.05*(2*t-1)**4-.02*math.sin(math.pi*t)
        for i in range(n): a, b = i/n, (i+1)/n; log(mb, R, (0, lerp(y0-.08, y1+.08, a), hz(a)), (0, lerp(y0-.08, y1+.08, b), hz(b)), .085, .085, wob=.06, seg=1, ends=(i == 0, i == n-1))
        for y in (y0-.01, y1+.01):
            with put(mb, 0, y, zr+.05): lathe(mb, [(.05, 0, .7), (.085, .07, 1), (.045, .12, .8), (.07, .17, 1.15), (.02, .23, .9), (0, .27, 1)], WOODS[1], n=L3(9, 6, 4))
    # timpani con il telaio
    for y, d in ((Yf, -1), (Yb, 1)):
        cp_prism(mb, R, [(-X, 2.28), (X, 2.28), (X, 2.33), (0, 3.04), (-X, 2.33)], .06, '#B9854E', y=y)
        with hs_far(), put(mb, 0, y+(0 if d < 0 else .06), 0), tint(mb, HB_WOOD):
            beam(mb, R, (0, 2.3), (0, 3.02), .10, .12)
            for sg in (-1, 1):
                beam(mb, R, (sg*X, 2.33), (0, 3.04), .11, .12); beam(mb, R, (0, 2.34), (sg*.66, 2.68), .08, .10); beam(mb, R, (sg*.70, 2.30), (sg*.70, 2.66), .08, .10)
    # mantovana a festoni: fronte, fianco sinistro, fianco destro
    hs_valance(mb, R, (-X-.10, Yf-.13), (X+.10, Yf-.13), 2.19, -90)
    hs_valance(mb, R, (-1.66, 1.28), (-1.66, -1.30), 2.14, 180)
    hs_valance(mb, R, (1.66, -1.30), (1.66, 1.28), 2.14, 0)
    with tint(mb, HB_DARK):
        for x in (-1.66, 1.66):
            for y in (-1.02, 1.02): twig(mb, Vector((math.copysign(X, x), y, 2.21)), Vector((x, y, 2.16)), .035, .035)
    # banco a L: cassa di assi, piano sporgente e cassetti sul fronte
    hs_planks(mb, R, -X, X, -1.08, F, top-.08, ('#80482A', '#8E5432', '#763E22'))
    with put(mb, -1.40, -.70, 0, -90): hs_planks(mb, R, -1.22, .0, 0, F, top-.08)
    hs_planks(mb, R, -X, -1.0, .52, F, top-.08)
    with tint(mb, HB_DARK):
        for z in (F+.05, top-.11): hb_box(mb, R, (0, -1.12, z), (2*X, .05, .09), 0)
        for x in (-.47, .47): hb_box(mb, R, (x, -1.125, (F+top)/2-.03), (.10, .06, top-F-.1), 2)
    for x in (-.92, 0, .92): hs_drawer(mb, R, x, -1.125, .55, .66, .34)
    with hs_far(), tint(mb, '#B4713F'):
        for i, y in enumerate((-1.17, -.92)): plank(mb, R, (0, y+.0, top-.04), (2*X+.20, .245, .08), bev=.014)
        plank(mb, R, (-1.26, -.14, top-.04), (.40, 1.30, .075), long=1, bev=.014)
    # merce sul banco frontale: ampolle, ciotola di erbe, libro aperto, vaso
    for x, y, s, c in ((-.66, -.98, 1.45, '#6E9A4A'), (-.50, -.90, 1.75, '#7AA08A'), (-.34, -1.02, 1.30, '#C08A34'), (-.20, -.90, 1.55, '#8A9A3A'), (-.10, -1.10, 1.0, '#C9772E'), (-.80, -.86, 1.1, '#5E8A6E')):
        if C.lod == 0:
            with hs_far(): hb_bottle(mb, R, x, y, top, s, c)
        elif C.lod == 1: hs_ware(mb, R, x, y, top, .05*s, .20*s, c)
    hb_bowl(mb, -.40, -1.20, top, .14, '#8A5030', '#6E8A34'); hs_leaves(mb, R, (-.40, -1.20, top+.08), (.09, .08, .03), 18, HB_LEAF, .07, .024, .3)
    with hs_far(): hb_book(mb, R, .52, -1.07, top, -6)
    with tint(mb, HB_PALE): plank(mb, R, (.04, -1.14, top+.02), (.26, .18, .035), Matrix.Rotation(math.radians(12), 4, 'Z'), bev=.006)
    hs_leaves(mb, R, (.04, -1.14, top+.04), (.11, .07, .02), 16, HB_DRY[1], .07, .022, .05)
    def pot(x, y, z, r, k, cols=HB_LEAF):
        hs_ware(mb, R, x, y, z, r, r*1.55, '#A8603A'); hs_leaves(mb, R, (x, y, z+r*1.35), (r*.9, r*.9, r*.9), k, cols, r*1.1, r*.42, .9)
    pot(1.17, -1.02, top, .085, 26); pot(-1.20, -1.14, top, .09, 24)
    with tint(mb, '#6E3C22'): plank(mb, R, (1.0, -.88, top+.06), (.26, .18, .12), bev=.012)
    # sul fianco: mortaio grande e ampolle
    hs_mortar(mb, R, -1.30, -.62, top, .14, '#6E7276')
    for y, s, c in ((-.28, 1.4, '#7AA08A'), (-.12, 1.05, '#C9A040'), (.04, 1.55, '#6E8A48'), (.22, 1.0, '#8A5A86')): hs_ware(mb, R, -1.26+R.uniform(-.06, .06), y, top, .05*s, .20*s, c, True)
    with hs_far(): hb_bowl(mb, -1.24, .40, top, .11, '#8A5030', '#A89A3A')
    # scaffali: retro e parete destra, con vasi, ampolle e fasci secchi in alto
    hs_shelves(mb, R, -1.24, .14, Yb-.04, F, [1.14, 1.56], .24)
    hs_shelves(mb, R, .32, 1.24, Yb-.04, F, [.98, 1.36], .24)
    with put(mb, X-.05, .88, 0, -90): hs_shelves(mb, R, 0, 1.42, 0, F, [1.14, 1.54], .24)
    for x, y, z, c in ((.55, .96, 1.79, 1), (.88, .96, 1.79, 2), (-1.0, .96, 1.97, 0), (1.20, .50, 1.97, 1), (1.20, .10, 1.97, 3), (1.20, -.30, 1.97, 1)):
        hs_leaves(mb, R, (x, y, z-.05), (.14, .12, .07), 26, HB_DRY[c], .12, .030, .4)
    # mazzi appesi: nel timpano, sotto la gronda sinistra e dentro
    for i, (x, z) in enumerate(((-.54, 2.70), (-.18, 2.80), (.18, 2.80), (.54, 2.70))): hs_bunch(mb, R, x, Yf-.20, z, .56, (HB_DRY[0], HB_DRY[1], HB_DRY[1], HB_PURPLE)[i])
    with tint(mb, HB_DARK): twig(mb, Vector((-1.52, -1.02, 2.02)), Vector((-1.52, .42, 2.02)), .028, .028)
    for i, y in enumerate((-.82, -.47, -.12, .23)): hs_bunch(mb, R, -1.52, y, 2.00, R.uniform(.48, .56), (HB_DRY[0], HB_DRY[1], HB_PURPLE, HB_DRY[3])[i])
    for i, x in enumerate((-.72, -.28, .72)): hs_bunch(mb, R, x, .55, 2.20, .45, HB_DRY[(i+1) % 4])
    # scorte: erbe secche sui ripiani, sacchetti, cesti sotto la gronda di destra del banco e merce fitta
    for x, c in (() if C.lod == 2 else ((-1.02, 1), (-.62, 0), (-.20, 3), (.52, 1), (1.02, 2))):
        
        hs_basket(mb, x, .98, F+.30, .15, .13)
        hs_leaves(mb, R, (x, .98, F+.40), (.12, .10, .08), 26, HB_DRY[c], .10, .030, .7)
    for y, c in ((.62, 1), (.22, 0), (-.18, 3), (-.52, 2)):
        hs_leaves(mb, R, (X-.17, y, 1.56), (.10, .15, .08), 30, HB_DRY[c], .11, .030, .4)
    for x, y in (() if C.lod == 2 else ((-.95, -1.10), (.86, -1.14))): cp_puff(mb, R, (x, y, top+.07), (.17, .15, .16), '#C2A46E', p=3, rough=.08, n=L3(8, 7, 5), m=L3(5, 4, 3))
    hs_ware(mb, R, .26, -.86, top, .07, .20, '#C98A4A'); hs_ware(mb, R, .80, -.86, top, .06, .16, '#5E7A68')
    hs_mortar(mb, R, .95, -1.08, top, .08, '#B06A40')
    # stendardo azzurro e lanterna
    with hs_far(), put(mb, -1.56, .80, 2.0, -90): hb_banner(mb, R, .48, .92)
    with tint(mb, HB_DARK):
        twig(mb, Vector((X, Yf, 2.08)), Vector((1.74, -1.30, 2.08)), .035, .03); twig(mb, Vector((X, Yf, 1.84)), Vector((1.62, -1.22, 2.07)), .022, .022)
    lantern(mb, R, 1.72, -1.29, 1.90)
    lantern(mb, R, .23, .72, 1.98)
    # vasi di erbe ai lati: botte e cassetta a sinistra, rampicante a destra
    with hs_far(), put(mb, -1.66, -1.20, 0): barrel(mb, R, .23, .48, col='#9A5A30')
    hs_leaves(mb, R, (-1.66, -1.20, .44), (.20, .20, .24), 95, HB_LEAF, .12, .05, .9)
    with hs_far():
        for _ in range(L3(5, 3, 2)): hb_spike(mb, R, -1.66+R.gauss(0, .09), -1.20+R.gauss(0, .09), .48, R.uniform(.34, .50))
    with hs_far(), put(mb, -1.70, -.68, 0, 6): crate(mb, R, .40, .32)
    hs_leaves(mb, R, (-1.70, -.68, .22), (.17, .17, .12), 70, ('#4F8A34', '#66A040', '#3E7230'), .11, .05, .7)
    pts = [(1.50, -1.08, .02), (1.47, -1.14, .45), (1.52, -1.07, .85), (1.46, -1.13, 1.30), (1.50, -1.08, 1.68)]
    with tint(mb, '#5A7434'):
        for a, b in zip(pts, pts[1:]): twig(mb, Vector(a), Vector(b), .018, .012)
    for i in range(L3(15, 9, 5)):
        t = i/L3(15, 9, 5)*(len(pts)-1); k = int(t); p = Vector(pts[k]).lerp(Vector(pts[k+1]), t-k)
        hs_leaves(mb, R, p, (.10, .08, .08), 11, HB_LEAF, .09, .045, .3)
    with hs_far():
        for x, y in ((-1.40, -1.55), (1.52, -1.20), (1.50, 1.15), (-1.50, 1.18)): hb_moss_patch(mb, R, x, y, .03, .16, .10, 4, .09)
    with hs_far():
        for _ in range(L3(3, 2, 1)): hb_spike(mb, R, -.62+R.gauss(0, .09), -1.56+R.gauss(0, .03), 0, R.uniform(.26, .36))
    hs_leaves(mb, R, (-.58, -1.55, 0), (.18, .08, .10), 30, HB_LEAF, .10, .04, .8)
    with hs_far():
        fern(mb, R, -1.72, -.30, 0, .34, 6); fern(mb, R, 1.66, -.85, 0, .34, 6); fern(mb, R, 1.66, .55, 0, .36, 6)
    with hs_far():
        for _ in range(L3(2, 1, 1)): cp_grass(mb, R, [(-1.6, -.45), (-1.55, .4), (-1.45, 1.25), (-.5, 1.3), (.6, 1.3), (1.55, 1.2), (1.6, .2), (1.62, -.5), (1.35, -1.55), (.2, -1.62), (-1.38, -1.58), (-1.85, -1.4)], .55)
    mb.m = [2 if m == 3 else m for m in mb.m]                    # lo stendardo con le foglie (a doppia faccia): una superficie in meno
    b = [((-1.48, -1.20, 0), (1.48, -.75, top)), ((-1.48, -.75, 0), (-1.0, .56, top)), ((-X-.07, Yb-.28, 0), (X+.07, Yb+.08, 2.25)), ((X-.28, -.75, 0), (X+.08, Yb, 2.25)),
         ((-1.0, -.75, 0), (X-.28, Yb-.28, F)), ((-X-.07, Yf-.07, 0), (-X+.07, Yf+.07, 2.25)), ((X-.07, Yf-.07, 0), (X+.07, Yf+.07, 2.25)), ((-X-.07, .52, 0), (-X+.07, Yb, 2.25)),
         ((-1.90, -1.44, 0), (-1.44, -.96, .5)), ((-1.91, -.89, 0), (-1.49, -.47, .34)), ((-1.36, -1.49, 0), (-.74, -1.17, .13))]
    return hb_done(mb, b)
SHOP_HERB = {'forest_herb_shop': ch_seeded(forest_herb_shop, 9911)}
BARE.add('forest_herb_shop')                                                                      # erba e muschio gia' messi a mano
