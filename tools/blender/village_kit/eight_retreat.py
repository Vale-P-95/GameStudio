"""Eight Vales, eremo e casolari (tavole di estensione 4-eremo e 5-moduli).
Fronte verso -Y, origine al centro a terra, metri. Riusa es_ (eight_signs), eg_ (eight_goods), el_ (eight_land) e i tetti di vales.py.
Nomi interni col prefisso er_."""
ER_BOARD, ER_CREAM, ER_WOOD, ER_DARK = '#86603E', '#E6D6B4', '#8E6440', '#4A3426'
ER_TILES = ('#4A5870', '#3F4C62', '#556278', '#47566A')


ER_STONE = ('#8E96A8', '#7E879C', '#9AA0AE', '#858C9C', '#A2A6B0')
ER_PAVE = ('#A6A8B0', '#969AA6', '#B0B0B4', '#9C9EA8')


# ---------- primitive
def er_slate(fn):
    """Ardesia grigio-azzurra delle tavole al posto della roccia chiara di el_, solo mentre si costruisce il pezzo."""
    def go(R):
        global EL_ROCK, EL_FLAG
        old = EL_ROCK, EL_FLAG; EL_ROCK, EL_FLAG = ER_STONE, ER_PAVE
        try: return fn(R)
        finally: EL_ROCK, EL_FLAG = old
    go.__name__, go.__doc__ = fn.__name__, fn.__doc__
    return go


def er_stair(mb, S, x, y_top, w, n, rise, tread, z0=0., cheek=False):
    """Scala di conci: sale verso +Y fino a y_top. Restituisce la rampa di collisione."""
    y0 = y_top-n*tread
    for i in range(n):
        y = y0+i*tread; zt = z0+rise*(i+1)
        k = max(1, round(w/.8))
        for j in range(k):
            el_block(mb, S, (x-w/2+(j+.5)*w/k, y+tread/2+.02, zt-rise/2), (w/k-.02, tread+.05, rise+.01), S.uniform(-1, 1), S.choice(EL_FLAG), .05)
        if i: el_core(mb, (x, y+tread/2+.02, (z0+zt-rise)/2), (w-.08, tread, zt-rise-z0))
    if cheek:
        for sg in (-1, 1):
            for i in range(n):
                zt = z0+rise*(i+1)+.12
                el_block(mb, S, (x+sg*(w/2+.13), y0+(i+.5)*tread, zt/2), (.26, tread+.02, zt), 0, S.choice(EL_ROCK), .05)
    return ((x-w/2, y0-.05, -.3), (x+w/2, y_top, 0), z0, z0+n*rise)


def er_base(mb, S, x0, x1, y0, y1, h, flags=True, t=.34, gap=None):
    """Basamento pieno di conci con lastricato sopra; gap = (x0, x1) vano della scala sul fronte."""
    el_core(mb, ((x0+x1)/2, (y0+y1)/2, (h-.08)/2), (x1-x0-.4, y1-y0-.4, h-.08))
    runs = [((x0, y0+t/2), (x1, y0+t/2))] if not gap else [((x0, y0+t/2), (gap[0], y0+t/2)), ((gap[1], y0+t/2), (x1, y0+t/2))]
    for i, (p, q) in enumerate(runs+[((x1-t/2, y0+t), (x1-t/2, y1-t)), ((x1, y1-t/2), (x0, y1-t/2)), ((x0+t/2, y1-t), (x0+t/2, y0+t))]):
        el_wall(mb, S, p, q, 0, h-.07, t, .26, (.5, .9), cheap=i >= len(runs))
    if flags: el_flags(mb, S, x0, x1, y0, y1, h, .8, 1., .1, cheap=True)


def er_post(mb, R, S, x, y, z, h, w=.19, foot=True, col=ES_RED):
    """Palo laccato su plinto di pietra."""
    if foot: el_block(mb, S, (x, y, z+.07), (w*1.8, w*1.8, .16), 0, S.choice(EL_FLAG), .06)
    es_wood(mb, R, (x, y, z+h/2), (w, w, h), col, 2, chips=2, bev=.024)


def er_rail(mb, R, p0, p1, z, h=.85, ends=(True, True)):
    """Ringhiera rossa fra due punti del piano."""
    p0, p1 = Vector((*p0, z)), Vector((*p1, z)); d = p1-p0; L = d.length
    n = max(1, round(L/.75))
    for i in range(0 if ends[0] else 1, n+1 if ends[1] else n):
        p = p0+d*(i/n)
        er_w(mb, R, (p.x, p.y, z+(h+.08)/2), (.10, .10, h+.08), ES_RED, 2)
        es_dome(mb, (p.x, p.y, z+h+.08), .065, ES_BRONZE, (0, 0, 1), 6, 1.2)
    for zz, t in ((h-.05, .09), (h*.55, .06), (.14, .06)):
        es_beam2(mb, R, p0+Vector((0, 0, zz)), p1+Vector((0, 0, zz)), t, t, ES_RED, 0)


def er_bush(mb, R, p, s, k=46):
    x, y, z = p
    leaves(mb, R, (x, y, z+s*.38), (s*.62, s*.58, s*.46), max(8, int(k*L3(1, .55, .25))), EL_GREENS, L3(.22, .29, .40))


def er_lamp(mb, R, x, y, z, s=1.):
    """Lanterna di carta calda appesa: z = punto di aggancio."""
    es_rope(mb, [(x, y, z), (x, y, z-.18)], .012)
    with put(mb, x, y, z-.18, 0, 0, 0, s):
        es_rev(mb, ((0, 0, .8), (.09, 0, .8), (.095, -.05, 1.)), L3(10, 8, 6), ER_DARK)
        o = getattr(mb, 't', None); n = L3(10, 8, 6); prof = ((.09, -.05, .45), (.155, -.13, .75), (.165, -.22, .9), (.15, -.31, .7), (.09, -.38, .4))
        vs = [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), zz) for r, zz, _ in prof for i in range(n)]
        es_glow(mb, vs, [(q*n+i, (q+1)*n+i, (q+1)*n+(i+1) % n, q*n+(i+1) % n) for q in range(len(prof)-1) for i in range(n)], [u for _, _, u in prof for i in range(n)], [(1., .66, .28)]*len(vs))
        es_rev(mb, ((.095, -.38, 1.), (.08, -.43, .8), (0, -.43, .8)), n, ER_DARK)
        es_tassel(mb, R, (0, 0, -.43), .16, .035)


def er_stool(mb, R, x, y, z):
    es_rev_at(mb, x, y, z, ((0, .40, 1.), (.19, .40, 1.1), (.19, .46, 1.2), (0, .47, 1.1)), L3(10, 8, 6), ER_WOOD)
    for a in range(3 if C.lod < 2 else 0):
        q = a*2.1+.3
        es_beam2(mb, R, (x+math.cos(q)*.16, y+math.sin(q)*.16, z), (x+math.cos(q)*.11, y+math.sin(q)*.11, z+.41), .06, .06, ER_DARK)


def es_rev_at(mb, x, y, z, prof, n, col, smooth=False):
    with put(mb, x, y, z): es_rev(mb, prof, n, col, smooth=smooth)


def er_table(mb, R, x, y, z, w, d, h=.55):
    es_wood(mb, R, (x, y, z+h), (w, d, .08), '#9A6C42', 0)
    for sx in (-1, 1):
        for sy in (-1, 1): es_wood(mb, R, (x+sx*(w/2-.08), y+sy*(d/2-.08), z+h/2), (.08, .08, h), ER_DARK, 2)


def er_small(fn, *a):
    """Minuteria: maglia da LOD 1 anche da vicino."""
    global C
    full = C; C = LodCfg(max(1, full.lod)); fn(*a); C = full


def er_tiles(mb, R, f, cols, rows, under=True):
    """Falda di lastre d'ardesia sulla superficie f(u, v): u lungo la gronda, v = 0 gronda, 1 colmo."""
    cols, rows = L3(cols, max(3, cols*2//3), 3), L3(rows, rows-1, 2)
    nu = L3(8, 6, 3)
    low = [f(i/nu, v)-Vector((0, 0, .09)) for v in (0, .34, .67, 1) for i in range(nu+1)]; w = nu+1
    es_add(mb, low, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(3) for i in range(nu)], ER_DARK, .8)
    es_add(mb, [f(i/nu, 0)-Vector((0, 0, q)) for q in (.09, -.02) for i in range(nu+1)], [(i, i+1, w+i+1, w+i) for i in range(nu)], ER_BOARD, .8)
    for row in range(rows):
        v0, v1 = row/rows, min(1, (row+1.25)/rows); off = (row % 2)*.5
        cuts = [0]+[(j+off)/cols for j in range(cols+1) if 0 < (j+off)/cols < 1]+[1]
        for a, b in zip(cuts, cuts[1:]):
            col = R.choice(ER_TILES); k = R.uniform(.82, 1.08); g = .05/cols; lf = R.uniform(.045, .065)
            top = [f(a+g, v0)+Vector((0, 0, lf)), f(b-g, v0)+Vector((0, 0, lf)), f(b-g, v1)+Vector((0, 0, .012)), f(a+g, v1)+Vector((0, 0, .012))]
            es_add(mb, top+[q-Vector((0, 0, .05)) for q in top], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], col, ks=[k*1.1, k*1.1, k*.9, k*.9]+[k*.55]*4, r=R.choice(S_PAINT))


def er_gable(mb, R, X, yh, zE, zR, cols=12, rows=6):
    """Tetto a due falde concave, colmo lungo X insellato, punte rialzate (tavola 5-moduli)."""
    def f(u, v):
        e = 2*u-1
        return Vector((e*X*(1+.05*(1-v)), -yh*(1-v), zE+(zR-zE)*v**1.3+.30*abs(e)**3*(1-v)+.20*e*e*v))
    for rz in (0, 180):
        with put(mb, 0, 0, 0, rz):
            er_tiles(mb, R, f, cols, rows)
            for u in (0, 1): es_tube(mb, [f(u, i/4)+Vector((0, 0, .04)) for i in range(5)], .075, ER_BOARD, L3(6, 5, 3))
    top = [Vector((f(i/8, 1).x, 0, f(i/8, 1).z+.08)) for i in range(9)]
    tips = lambda p, sg: [p+Vector((sg*.34, 0, .20)), p+Vector((sg*.14, 0, .05))]
    es_tube(mb, [tips(top[0], -1)[0], tips(top[0], -1)[1]]+top+[tips(top[-1], 1)[1], tips(top[-1], 1)[0]], [.06, .10]+[.12]*9+[.10, .06], ER_BOARD, L3(8, 6, 4))


def er_hip(mb, R, a, b, z, h, cols=8, rows=6):
    """Tetto a quattro falde concave con gli angoli che si alzano; a, b = semilati in gronda."""
    for rz, hw, hd in ((0, a, b), (90, b, a), (180, a, b), (270, b, a)):
        def f(u, v, hw=hw, hd=hd):
            e = 2*u-1; q = 1-.92*v
            return Vector((e*hw*q, -hd*q-.08*e**4*(1-v), z+h*v**1.3+.32*abs(e)**3*(1-v)**2))
        with put(mb, 0, 0, 0, rz):
            er_tiles(mb, R, f, cols, rows)
            P_ = [f(0, i/5)+Vector((0, 0, .08)) for i in range(6)]
            es_tube(mb, [P_[0]+(P_[0]-P_[1]).normalized()*.20+Vector((0, 0, .16))]+P_, [.045]+[.085]*6, ER_BOARD, L3(7, 5, 3))


def er_w(mb, R, c, size, col=ER_WOOD, long=None):
    """Asse leggera (12 triangoli) per telai, sbarre e tavolati."""
    x, y, z = c; a, b, h = [q/2 for q in size]
    vs = [(x+sx*a, y+sy*b, z+sz*h) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    es_add(mb, vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col, R.uniform(.85, 1.08), r=W_PAINT[1])


def er_tiny(fn, *a):
    global C
    full = C; C = LodCfg(2); fn(*a); C = full


# ================================================================ pezzi
@er_slate
def mountain_bell_pavilion(R):
    """Campana dell'eremo: basamento ottagonale di pietra con due gradinate basse, quattro pali rossi, tetto d'ardesia ricurvo, ceppo battente."""
    mb = MB(); S, _ = el_rng('mountain_bell_pavilion')
    Z = .44; RAD = 2.15
    pts = [(RAD*math.cos(math.pi/8+i*math.pi/4), RAD*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
    for p, q in zip(pts, pts[1:]+pts[:1]): el_wall(mb, S, p, q, 0, Z-.09, .34, .18, (.45, .75))
    es_rev(mb, ((RAD-.06, Z-.10, .8), (RAD-.04, Z-.035, 1.0), (0, Z-.035, 1.0)), 8, EL_MORTAR, math.pi/8-math.pi/8)
    el_flags(mb, S, -1.45, 1.45, -1.45, 1.45, Z, .72, 1., .1, cheap=True)
    for x, y, sx, sy in ((0, 1.72, 2.2, .46), (0, -1.72, 2.2, .46), (1.72, 0, .46, 2.2), (-1.72, 0, .46, 2.2)):
        el_block(mb, S, (x, y, Z-.05), (sx, sy, .1), 0, S.choice(EL_FLAG), .06)
    col = [((-1.98, -.85, -.3), (1.98, .85, Z)), ((-.85, -1.98, -.3), (.85, 1.98, Z)), ((-1.55, -1.55, -.3), (1.55, 1.55, Z))]
    yf = -RAD*math.cos(math.pi/8)
    col.append(er_stair(mb, S, 0, yf+.06, 1.7, 2, Z/2, .34))
    X, Y, top = 1.18, .95, Z+2.90
    for sx in (-1, 1):
        for sy in (-1, 1):
            er_post(mb, R, S, sx*X, sy*Y, Z, top-Z, .21)
            es_beam2(mb, R, (sx*(X-.06), sy*Y, top-.62), (sx*(X-.55), sy*Y, top-.14), .11, .12, ES_RED)
            es_plate(mb, R, (sx*X, sy*Y-.12, Z+.34), (.25, .03, .17), ES_BRONZE)
    for sy in (-1, 1):
        es_wood(mb, R, (0, sy*Y, top-.10), (2*X+.62, .17, .20), ES_RED, 0, chips=4)
        es_wood(mb, R, (0, sy*Y, top+.12), (2*X+.30, .13, .12), ER_WOOD, 0)
    for sx in (-1, 1): es_wood(mb, R, (sx*X, 0, top+.05), (.17, 2*Y+.55, .18), ES_RED, 1)
    es_wood(mb, R, (0, 0, top+.05), (2*X, .22, .22), ER_DARK, 0)
    er_gable(mb, R, X+.62, Y+.62, top+.12, top+1.17, 9, 6)
    for sx in (-1, 1):
        with put(mb, sx*X, 0, top+.12, sx*90): tri_front(mb, R, Y, .82, col=ER_DARK, wood=ES_RED)
    # campana di bronzo appesa alla trave
    es_rope(mb, [(-.05, 0, top), (-.05, 0, 2.66)], .045); es_rope(mb, [(.05, 0, top), (.05, 0, 2.66)], .045)
    es_lash(mb, (0, 0, top+.05), 'x', .13, .13, 3, .03)
    with put(mb, 0, 0, 2.68): es_bell(mb, R, 1.02, '#6E5A36')
    with put(mb, 0, 0, 2.68):
        for z, rr in ((-.38, .415), (-.76, .50)): es_ring(mb, (0, 0, z), rr, .018, ES_BRASS, 'z', L3(20, 12, 8))
    # ceppo battente appeso di lato
    es_tube(mb, [(.60, -.05, 1.82), (1.50, -.12, 1.82)], .095, '#9A6C42', L3(10, 8, 6), smooth=False)
    for x in (.68, 1.36):
        es_ring(mb, (x, -.05-(x-.6)*.08, 1.82), .10, .022, ES_RED, 'x', L3(10, 8, 6))
        es_rope(mb, [(x, -.06, 1.90), (x*.92, -.02, top)], .02)
    es_rope(mb, [(1.0, -.09, 1.72), (1.02, -.14, 1.05)], .022); es_tassel(mb, R, (1.02, -.14, 1.05), .24, .05)
    # nastro rosso, lanterne agli angoli, mazza appoggiata
    es_cloth(mb, R, [(-.72, -Y-.10, top-.18), (-.73, -Y-.14, top-.55), (-.70, -Y-.13, top-1.05)], .17, '#B4371F', sway=.02)
    for sx in (-1, 1): er_lamp(mb, R, sx*(X+.48), -Y-.30, top+.04, .85)
    es_tube(mb, [(1.78, -1.05, Z-.02), (X+.14, -Y-.05, 1.55)], .032, ER_WOOD, L3(7, 5, 4))
    es_tube(mb, [(1.66, -1.12, Z+.13), (1.95, -.92, Z+.13)], .11, '#9A6C42', L3(9, 7, 5), smooth=False)
    el_moss(mb, R, [(p[0]*1.0, p[1]*1.0, R.uniform(.03, .25)) for p in pts for _ in range(2)], (.07, .16))
    es_grass(mb, R, [(p[0]*1.07, p[1]*1.07) for p in pts], .9)
    col += [((sx*X-.14, sy*Y-.14, Z), (sx*X+.14, sy*Y+.14, top)) for sx in (-1, 1) for sy in (-1, 1)]
    col.append(((-.55, -.55, 1.66), (.55, .55, 2.68)))
    return mb, col


@er_slate
def mountain_cliff_shrine(R):
    """Tempietto quadrato: basamento di pietra, piano di assi con ringhiera rossa, edicola aperta sul fronte con altare e fiamma azzurra."""
    mb = MB(); S, _ = el_rng('mountain_cliff_shrine')
    A, Z = 2.05, .96
    er_base(mb, S, -A, A, -A, A, Z-.08, flags=False)
    k = L3(16, 11, 6)
    for i in range(k):
        er_w(mb, R, (-A-.08+(i+.5)*(2*A+.16)/k, 0, Z-.045), ((2*A+.16)/k-.018, 2*A+.16, .09), ('#9A6C42', '#8E6440', '#A67648')[i % 3], 1)
    for y in (-A-.02, A+.02): es_wood(mb, R, (0, y, Z-.14), (2*A+.3, .16, .14), ER_DARK, 0)
    ramp = er_stair(mb, S, 0, -A-.06, 1.55, 6, Z/6, .29, cheek=True)
    er_rail(mb, R, (-A, -A), (-.95, -A), Z); er_rail(mb, R, (.95, -A), (A, -A), Z)
    er_rail(mb, R, (-A, -A), (-A, A), Z, ends=(False, True)); er_rail(mb, R, (A, -A), (A, A), Z, ends=(False, True)); er_rail(mb, R, (-A, A), (A, A), Z, ends=(False, False))
    # edicola
    X, y0, y1 = 1.12, -.55, 1.40; top = Z+2.55
    for sx in (-1, 1):
        for y in (y0, y1): er_post(mb, R, S, sx*X, y, Z, top-Z, .18, foot=False)
    for y in (y0, y1): es_wood(mb, R, (0, y, top-.08), (2*X+.34, .15, .18), ES_RED, 0, chips=3)
    for sx in (-1, 1):
        es_wood(mb, R, (sx*X, (y0+y1)/2, top-.08), (.15, y1-y0+.30, .18), ES_RED, 1)
        es_wood(mb, R, (sx*X, (y0+y1)/2+.45, Z+.95), (.07, 1.0, 1.9), ER_CREAM, 2)
        for z in (Z+.12, Z+1.02, Z+1.90): es_wood(mb, R, (sx*X, (y0+y1)/2+.45, z), (.11, 1.05, .10), ES_RED, 1)
    es_wood(mb, R, (0, y1, Z+1.05), (2*X-.1, .07, 2.10), ER_CREAM, 2)
    for x in (-.55, .55): es_wood(mb, R, (x, y1-.05, Z+1.05), (.10, .08, 2.10), ES_RED, 2)
    for z in (Z+.12, Z+1.90): es_wood(mb, R, (0, y1-.05, z), (2*X-.1, .09, .11), ES_RED, 0)
    with put(mb, 0, (y0+y1)/2, 0): er_hip(mb, R, X+.66, (y1-y0)/2+.66, top-.04, 1.18)
    yc = (y0+y1)/2
    es_rev_at(mb, 0, yc, top+1.10, ((.24, 0, .8), (.20, .12, 1.), (.09, .16, .9), (.17, .28, 1.1), (.11, .40, 1.), (0, .52, 1.2)), L3(10, 8, 6), '#6A6E7A')
    # altare, pietra azzurra, offerte
    es_wood(mb, R, (0, y1-.36, Z+.36), (.95, .52, .72), '#7A4A30', 0)
    es_wood(mb, R, (0, y1-.36, Z+.76), (1.12, .62, .09), ES_RED, 0)
    es_rev_at(mb, 0, y1-.36, Z+.80, ((0, 0, .7), (.18, 0, .8), (.20, .10, 1.), (.12, .14, .9), (0, .14, .9)), L3(10, 8, 6), ES_BRONZE)
    with put(mb, 0, y1-.36, Z+.94):
        n = 6; vs = [(0, 0, 0)]+[(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for r, z in ((.11, .13), (.08, .30)) for i in range(n)]+[(0, 0, .48)]
        F = [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(1+i, 1+(i+1) % n, 7+(i+1) % n, 7+i) for i in range(n)]+[(7+i, 7+(i+1) % n, 13) for i in range(n)]
        es_add(mb, vs, F, '#6FD8F0', ks=[1.1]+[1.0+.3*(i % 2) for i in range(12)]+[1.35])
    for x, cl in ((-.34, '#D9481A'), (.34, '#D2A652')):
        eg_minibasket(mb, R, (x, y1-.38, Z+.80), .11, .07, cl)
    for sx in (-1, 1):
        es_cloth(mb, R, [(sx*.82, y1-.09, Z+1.85), (sx*.82, y1-.12, Z+1.45), (sx*.83, y1-.11, Z+.90)], .20, '#B4371F', sway=.01)
        er_small(eg_minijar, mb, (sx*.74, y1-.30, Z), .13, .34, '#4E9478', EG_RED)
        er_lamp(mb, R, sx*(X+.46), y0-.42, top+.02, .85)
    er_bush(mb, R, (-A-.25, .9, 0), .85); er_bush(mb, R, (A+.25, -.7, 0), .7)
    el_moss(mb, R, [(R.uniform(-A, A), -A-.02, R.uniform(.05, .6)) for _ in range(10)], (.08, .16))
    es_grass(mb, R, [(-A-.15, -A), (A+.2, -A+.4), (-1.15, -A-1.7), (1.2, -A-1.5), (A+.15, 1.4), (-A-.15, -.6)], 1.0)
    col = [((-A, -A, -.3), (A, A, Z)), ramp]
    col += [((sg*.905-.13, ramp[0][1], -.3), (sg*.905+.13, -A, 0), .28, Z+.12) for sg in (-1, 1)]          # guance della scala
    t = .07
    col += [((-A-t, -A-t, Z), (-.95, -A+t, Z+.95)), ((.95, -A-t, Z), (A+t, -A+t, Z+.95)), ((-A-t, -A, Z), (-A+t, A, Z+.95)), ((A-t, -A, Z), (A+t, A, Z+.95)), ((-A, A-t, Z), (A, A+t, Z+.95))]
    col += [((-X-.08, y1-.1, Z), (X+.08, y1+.08, top)), ((-X-.08, yc, Z), (-X+.08, y1, top)), ((X-.08, yc, Z), (X+.08, y1, top)), ((-.56, y1-.67, Z), (.56, y1-.05, Z+.85))]
    col += [((sx*X-.11, y0-.11, Z), (sx*X+.11, y0+.11, top)) for sx in (-1, 1)]
    return mb, col


@er_slate
def mountain_farm_cottage(R):
    """Casolare: stanza a telaio rosso a sinistra, portico aperto a destra con tavolo e legna, tetto d'ardesia ricurvo, orto."""
    mb = MB(); S, _ = el_rng('mountain_farm_cottage')
    X, Y, Z, H = 2.7, 1.9, .54, 2.38; top = Z+H; xm = .0
    er_base(mb, S, -X-.12, X+.12, -Y-.12, Y+.12, Z-.02, flags=False)
    el_flags(mb, S, xm, X+.12, -Y-.12, Y-.05, Z, .75, 1., .1, cheap=True)
    ramp = er_stair(mb, S, 1.35, -Y-.14, 1.6, 3, Z/3, .30)

    def wall(cx, cy, rz, w, wins=()):
        with put(mb, cx, cy, Z, rz):
            er_w(mb, R, (0, .04, H/2), (w, .12, H), ER_CREAM, 2)
            n = max(1, round(w/1.0))
            for i in range(n+1): er_w(mb, R, (-w/2+i*w/n, -.01, H/2), (.15, .17, H), ES_RED, 2)
            for z in (.09, .92, H-.08): er_w(mb, R, (0, -.035, z), (w+.14, .13, .14), ES_RED, 0)
            for x, ww in wins:
                er_w(mb, R, (x, -.035, 1.45), (ww, .06, .80), ER_DARK, 0)
                for i in range(4): er_w(mb, R, (x-ww/2+(i+.5)*ww/4, -.085, 1.45), (.05, .04, .82), '#B9824E', 2)
                for z in (1.04, 1.86): er_w(mb, R, (x, -.09, z), (ww+.14, .08, .08), ES_RED, 0)

    wall((-X+xm)/2, -Y, 0, xm+X, ((-.55, .7), (.55, .7)))
    wall((-X+xm)/2, Y, 180, xm+X)
    wall(-X, 0, -90, 2*Y, ((0, .9),))
    wall(xm, 0, 90, 2*Y, ((-.85, .65),))
    wall((xm+X)/2, Y, 180, X-xm, ((0, .8),))
    for y in (-Y, 0, Y): er_post(mb, R, S, X, y, Z, H, .19, foot=False)
    er_post(mb, R, S, 2.25, -Y, Z, H, .16, foot=False)
    es_wood(mb, R, ((xm+X)/2, -Y, top-.09), (X-xm+.2, .17, .19), ES_RED, 0, chips=3)
    es_wood(mb, R, (X, 0, top-.09), (.17, 2*Y+.2, .19), ES_RED, 1)
    es_beam2(mb, R, (X-.06, -Y, top-.62), (X-.55, -Y, top-.14), .10, .11, ES_RED)
    rise = 1.45
    er_gable(mb, R, X+.55, Y+.62, top-.10, top+rise+.17, 15, 7)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top, rz): tri_front(mb, R, Y, rise-.12, col=ER_CREAM, wood=ES_RED)
    # portico: tavolo, sgabello, catasta di legna, lanterna
    er_table(mb, R, 1.15, .35, Z, .95, .65, .52)
    er_small(eg_kettle, mb, R, (1.0, .35, Z+.56), .11, '#4A4C56', '#3A3A42'); er_small(eg_minijar, mb, (1.38, .42, Z+.56), .07, .15, '#D8D2C0', EG_TEAL)
    er_stool(mb, R, 1.15, -.45, Z)
    nl = L3(5, 4, 3)
    for j in range(nl):
        for i in range(nl-(j % 2)):
            x = 1.75+(i+.5*(j % 2))*(.82/nl); z = Z+.10+j*(.76/nl)
            es_tube(mb, [(x, 1.25+R.uniform(-.04, .04), z), (x, 1.80, z)], .40/nl, '#8A5E3A', L3(7, 6, 4), smooth=False)
            es_dome(mb, (x, 1.25-.045, z), .28/nl, '#C9A272', (0, -1, 0), 6, .2)
    eg_crate(mb, R, .42, 1.55, Z, .5, .48, 6)
    er_lamp(mb, R, .28, -Y-.30, top-.16, .9)
    # orto recintato e arbusti
    with tint(mb, '#C8F090', False): es_grass(mb, R, [(-2.55+(i % 7)*.30, -Y-.55-(i//7)*.36) for i in range(14)], 1.2)
    el_surface(mb, R, -2.75, -.55, -Y-1.10, -Y-.34, .03, EL_SOIL, 4, 2, .02)
    for x in (-2.8, -2.05, -1.3, -.55): es_wood(mb, R, (x, -Y-1.14, .16), (.07, .07, .36), ER_WOOD, 2)
    es_wood(mb, R, (-1.68, -Y-1.14, .24), (2.32, .05, .06), ER_WOOD, 0)
    er_bush(mb, R, (-X-.45, -.9, 0), 1.0, 60); er_bush(mb, R, (-X-.35, .5, 0), .75)
    merge(mb, pot(R, .9, True), 2.55, -Y-.45)
    el_moss(mb, R, [(R.uniform(-X, X), -Y-.14, R.uniform(.05, .35)) for _ in range(8)], (.07, .14))
    es_grass(mb, R, [(-X-.3, -Y-.3), (X+.3, -Y), (X+.25, 1.2), (-.3, -Y-.5), (2.4, -Y-.9), (-X-.2, Y)], 1.0)
    t = .1
    col = [((-X-.12, -Y-.12, -.3), (X+.12, Y+.12, Z)), ramp,
           ((-X-t, -Y-t, Z), (xm+t, Y+t, top)), ((xm, Y-t, Z), (X+t, Y+t, top)),
           ((X-.11, -Y-.11, Z), (X+.11, -Y+.11, top)), ((X-.11, -.11, Z), (X+.11, .11, top)), ((2.15, -Y-.1, Z), (2.35, -Y+.1, top)),
           ((1.67, 1.2, Z), (2.6, 1.85, Z+.9)), ((.68, .03, Z), (1.62, .68, Z+.6))]
    return mb, col


@er_slate
def mountain_tea_kitchen(R):
    """Tettoia del te': sei pali rossi, lastricato, focolare di pietra con bollitori, bancone a L, ripiani di orci sul fondo."""
    mb = MB(); S, _ = el_rng('mountain_tea_kitchen')
    X, Y, Z = 2.45, 1.85, .14; top = Z+2.62
    er_base(mb, S, -X-.3, X+.3, -Y-.3, Y+.3, Z, flags=True, t=.3)
    for x in (-X, X):
        for y in (-Y, Y): er_post(mb, R, S, x, y, Z, top-Z, .2)
    er_post(mb, R, S, 0, Y, Z, top-Z, .17, foot=False)
    for y in (-Y, Y): es_wood(mb, R, (0, y, top-.10), (2*X+.5, .17, .20), ER_WOOD, 0)
    for x in (-X, X):
        es_wood(mb, R, (x, 0, top+.06), (.17, 2*Y+.4, .18), ER_WOOD, 1)
        es_wood(mb, R, (x, 0, top+.55), (.13, .13, .85), ER_WOOD, 2)
        for sg in (-1, 1):
            es_beam2(mb, R, (x, sg*(Y-.05), top-.66), (x, sg*(Y-.52), top-.02), .10, .11, ER_WOOD)
            es_beam2(mb, R, (x, sg*(Y+.1), top+.1), (x, 0, top+1.05), .11, .12, ER_WOOD)
    er_gable(mb, R, X+.55, Y+.58, top+.02, top+1.34, 14, 6)
    # comignolo sul tetto
    es_block(mb, R, (-.9, -.55, top+1.02), (.34, .34, .34), '#5E687C', bev=.04)
    es_rev_at(mb, -.9, -.55, top+1.19, ((.22, 0, .7), (.12, .08, 1.), (.09, .22, .9), (.17, .26, 1.1), (0, .34, 1.1)), L3(10, 8, 6), '#4A4C56')
    # focolare a sinistra
    el_core(mb, (-1.55, .15, Z+.34), (1.15, .78, .68))
    for c, (z, w) in enumerate(((Z+.17, .42), (Z+.50, .50))):
        for y in (-.29, .59):
            x = -2.20+(c % 2)*.1
            while x < -.95:
                q = min(w, -.90-x)
                if not (y < 0 and abs(x+q/2+1.55) < .3 and c == 0): es_slate(mb, R, (x+q/2, y, z), (q-.02, .16, .32), jit=.07, bev=.03)
                x += q
    es_block(mb, R, (-1.55, .15, Z+.73), (1.45, 1.05, .11), '#8A8E9A', bev=.03)
    es_glow(mb, [(-1.55+dx, -.26, Z+dz) for dx, dz in ((-.24, .04), (.24, .04), (.19, .25), (0, .32), (-.19, .25))], [(0, 1, 2, 3, 4)], [.3, .3, .6, .85, .6], [(1., .55, .2)]*5)
    es_flame(mb, R, (-1.55, -.27, Z+.05), .24, .11, 3)
    er_small(eg_kettle, mb, R, (-1.85, .12, Z+.79), .17, '#4A4C56', '#3A3A42')
    er_small(eg_kettle, mb, R, (-1.25, .22, Z+.79), .14, '#6A4A38', ES_BRONZE)
    # bancone a L davanti a destra
    def counter(cx, cy, w, d):
        es_wood(mb, R, (cx, cy, Z+.39), (w-.12, d-.12, .74), '#8A5E3A', 0 if w > d else 1)
        es_wood(mb, R, (cx, cy, Z+.82), (w, d, .10), '#A67648', 0 if w > d else 1)
        for sx in (-1, 1):
            for sy in (-1, 1): es_wood(mb, R, (cx+sx*(w/2-.08), cy+sy*(d/2-.08), Z+.39), (.11, .11, .78), ER_DARK, 2)
    counter(1.35, -1.30, 1.90, .56); counter(2.02, -.45, .56, 1.14)
    zt = Z+.87
    for i, x in enumerate((.65, .95, 1.25)):
        es_rev_at(mb, x, -1.33+.05*(i % 2), zt, ((0, 0, .7), (.045, 0, .8), (.062, .08, 1.1), (.05, .085, .7), (0, .06, .7)), L3(10, 8, 6), ('#D8CFB8', '#4E9478', '#D8CFB8')[i])
    er_small(eg_kettle, mb, R, (1.75, -1.30, zt), .12, '#3E8E72', EG_RED); eg_minibasket(mb, R, (2.02, -.55, zt), .17, .09, '#8EAA52')
    er_small(eg_minijar, mb, (2.02, -.15, zt), .11, .26, '#D8D2C0', EG_TEAL)
    # ripiani sul fondo
    for z in (Z+.45, Z+1.05, Z+1.65): es_wood(mb, R, (1.15, Y-.18, z), (2.25, .40, .07), ER_WOOD, 0)
    for x in (.06, 1.15, 2.24): es_wood(mb, R, (x, Y-.14, Z+.90), (.08, .34, 1.80), ER_DARK, 2)
    glz = ('#4E9478', '#D8D2C0', '#A0603A', '#475F96')
    for j, z in enumerate((Z+.485, Z+1.085, Z+1.685)):
        for i, x in enumerate((.32, .62, .90, 1.42, 1.72, 2.02)):
            if (i+j) % 5 == 4: continue
            h = .22+.10*((i*3+j) % 3)/2
            er_tiny(eg_minijar, mb, (x, Y-.2, z), .09+.015*((i+j) % 2), h, glz[(i+2*j) % 4], (EG_RED, EG_CREAM, ER_DARK)[(i+j) % 3])
    for x, y in ((.75, -.62), (1.45, -.55), (-.45, -.95)): er_stool(mb, R, x, y, Z)
    for x, y, s in ((-X-.05, -.95, .5), (-X+.45, -Y-.05, .42)):
        es_rev_at(mb, x, y, Z, ((0, 0, .7), (.16, 0, .7), (.23, .30, 1.1), (.20, .31, .7), (0, .27, .6)), L3(10, 8, 6), '#A0603A')
        er_bush(mb, R, (x, y, Z+.24), s, 30)
    er_lamp(mb, R, -X-.05, -Y-.34, top+.02, 1.0); er_lamp(mb, R, .55, -Y-.05, top-.18, .85)
    es_cloth(mb, R, [(X+.14, -.6, top-.18), (X+.15, -.6, top-.55), (X+.15, -.6, top-.95)], .42, '#C9B886', sway=.02, across=(0, 1, 0))
    el_moss(mb, R, [(R.uniform(-X, X), -Y-.3, R.uniform(.02, .1)) for _ in range(6)], (.06, .12))
    es_grass(mb, R, [(-X-.45, -Y-.4), (X+.45, -Y-.35), (X+.45, .9), (-X-.45, 1.1), (-.9, -Y-.45), (1.1, -Y-.45), (0, Y+.45)], .9)
    col = [((-X-.3, -Y-.3, -.3), (X+.3, Y+.3, Z)),
           ((-X-.3, -Y-.65, -.3), (X+.3, -Y-.3, 0), 0., Z), ((-X-.3, Y+.3, -.3), (X+.3, Y+.65, 0), Z, 0.),   # scivoli sul bordo: si sale senza inciampare
           ((-X-.65, -Y-.3, -.3), (-X-.3, Y+.3, 0), 0., Z, 'x'), ((X+.3, -Y-.3, -.3), (X+.65, Y+.3, 0), Z, 0., 'x')]
    col += [((x-.13, y-.13, Z), (x+.13, y+.13, top)) for x in (-X, X) for y in (-Y, Y)]+[((-.11, Y-.11, Z), (.11, Y+.11, top))]
    col += [((-2.28, -.38, Z), (-.83, .68, Z+.80)), ((.40, -1.58, Z), (2.30, -1.02, Z+.87)), ((1.74, -1.02, Z), (2.30, .12, Z+.87)), ((.02, Y-.39, Z), (2.28, Y+.03, Z+1.72))]
    return mb, col


@er_slate
def mountain_tea_bed(R):
    """Aiuola del te' 4 x 1,5 m: bordo di sassi, terra, due file di arbusti tondi con fiori bianchi, cesto di foglie e cartello."""
    mb = MB(); S, _ = el_rng('mountain_tea_bed')
    X, Y = 2.0, .75
    for p, q in (((-X, -Y+.12), (X, -Y+.12)), ((X-.12, -Y+.24), (X-.12, Y-.24)), ((X, Y-.12), (-X, Y-.12)), ((-X+.12, Y-.24), (-X+.12, -Y+.24))):
        el_wall(mb, S, p, q, 0, .30, .25, .16, (.3, .52))
    el_surface(mb, R, -X+.2, X-.2, -Y+.2, Y-.2, .24, EL_SOIL, 10, 3, .03)
    for row, y in enumerate((-.17, .28)):
        for i in range(7):
            x = -1.55+i*.50+row*.10+R.uniform(-.05, .05); s = R.uniform(.55, .66)
            er_bush(mb, R, (x, y+R.uniform(-.04, .04), .13), s, 27)
            if C.lod < 2:
                for _ in range(L3(3, 2, 0)):
                    p = Vector((x+R.uniform(-.18, .18), y+R.uniform(-.24, .06), .13+s*R.uniform(.66, .84)))
                    es_add(mb, [p+Vector((-.03, 0, 0)), p+Vector((0, -.03, .012)), p+Vector((.03, 0, 0)), p+Vector((0, .03, .012))], [(0, 1, 2, 3)], '#F4F2E2', 1.15)
    # cesto di foglie
    bx, by = -1.72, -1.10
    eg_wicker(mb, (bx, by, 0), ((0, 0), (.26, 0), (.33, .17), (.34, .34)), '#C99A55', L3(20, 12, 8), rims=((.345, .34, .032), (.27, .02, .025)))
    es_rev_at(mb, bx, by, 0, ((.31, .30, .7), (0, .36, .8)), L3(12, 8, 6), '#5F8A3C')
    el_leafgreen(mb, R, (bx, by, .34), .29, L3(60, 24, 8))
    for _ in range(L3(6, 3, 0)):
        el_leaflet(mb, R, (bx+R.uniform(.35, .75), by+R.uniform(-.25, .25), .012), .05, '#7DA24C', R.uniform(0, 6.28))
    es_wood(mb, R, (X-.12, Y-.12, .48), (.09, .09, .96), ER_WOOD, 2)
    es_wood(mb, R, (X-.12, Y-.17, .84), (.50, .05, .26), '#A67648', 0)
    es_grass(mb, R, [(-X-.08, .3), (X+.08, -.3), (.6, -Y-.06), (-.7, -Y-.05), (1.6, Y+.08), (-1.5, Y+.08)], .8)
    return mb, [((-X, -Y, -.2), (X, Y, .30)), ((-1.75, -.40, .30), (1.85, .52, .90)), ((bx-.34, by-.34, -.2), (bx+.34, by+.34, .38))]


def el_leafgreen(mb, R, c, rad, k):
    """Foglie di te' colte, ammucchiate nel cesto."""
    x, y, z = c
    for _ in range(k):
        a, q = R.uniform(0, 6.28), R.random()**.6
        el_leaflet(mb, R, (x+math.cos(a)*q*rad, y+math.sin(a)*q*rad, z+.09*(1-q*q)*R.uniform(.4, 1)), R.uniform(.045, .07)*L3(1, 1.4, 2.2), R.choice(('#8DBA58', '#A8CC62', '#6FA044')), R.uniform(0, 6.28), R.uniform(-.02, .04))


@er_slate
def mountain_terrace_stair(R):
    """Muro di terrazza in conci 5 x 1,5 m con piano calpestabile, scala sul fronte e due pilastrini rossi in cima."""
    mb = MB(); S, _ = el_rng('mountain_terrace_stair')
    X, y0, y1, H = 2.5, .40, 2.0, 1.5
    sx, w = .75, 1.45
    el_core(mb, (0, (y0+y1)/2, (H-.1)/2), (2*X-.45, y1-y0-.45, H-.1))
    for p, q in (((-X, y0+.2), (X, y0+.2)), ((X-.2, y0+.4), (X-.2, y1-.4)), ((X, y1-.2), (-X, y1-.2)), ((-X+.2, y1-.4), (-X+.2, y0+.4))):
        el_wall(mb, S, p, q, 0, H-.09, .40, .36, (.45, .85))
    el_flags(mb, S, -X-.04, X+.04, y0-.04, y1+.04, H, .7, 1., .13, cheap=True)
    ramp = er_stair(mb, S, sx, y0+.02, w, 8, H/8, .30, cheek=True)
    for sg in (-1, 1):
        x = sx+sg*(w/2+.16)
        el_block(mb, S, (x, y0+.16, H+.09), (.36, .36, .2), 0, S.choice(EL_ROCK), .05)
        es_wood(mb, R, (x, y0+.16, H+.62), (.22, .22, .90), ES_RED, 2, chips=5, bev=.028)
        es_block(mb, R, (x, y0+.16, H+1.10), (.29, .29, .09), '#8A2A18')
        es_dome(mb, (x, y0+.16, H+1.14), .10, ES_BRONZE, (0, 0, 1), 8, 1.2)
        es_plate(mb, R, (x, y0+.04, H+.72), (.13, .025, .24), ES_BRONZE)
    el_moss(mb, R, [(R.uniform(-X, X), y0+.02, R.uniform(.05, H-.2)) for _ in range(14)], (.08, .18))
    el_moss(mb, R, [(R.uniform(-X, X), R.choice((y0+.1, y1-.1)), H-.04) for _ in range(12)], (.1, .2))
    el_grass(mb, R, [(R.uniform(-X, X), y1-.1, H-.02) for _ in range(5)]+[(-X+.1, y0+.2, H-.02), (X-.15, y0+.15, H-.02)], .8)
    es_grass(mb, R, [(-2.3, y0-.05), (-1.2, y0-.06), (-.3, y0-.1), (2.2, y0-.06), (sx-1.0, -1.7), (sx+1.0, -1.6), (-X-.06, 1.3), (X+.06, 1.1)], 1.1)
    er_bush(mb, R, (-2.15, .15, -.03), .55)
    col = [((-X, y0, -.3), (X, y1, H)), ramp]
    col += [((sx+sg*(w/2+.13)-.13, ramp[0][1], -.3), (sx+sg*(w/2+.13)+.13, y0, 0), .30, H+.12) for sg in (-1, 1)]
    col += [((sx+sg*(w/2+.16)-.17, y0, H), (sx+sg*(w/2+.16)+.17, y0+.34, H+1.15)) for sg in (-1, 1)]
    return mb, col


def mountain_rope_bridge(R):
    """Ponte di funi 8 m lungo X: assi a quota 0, funi portanti, corrimano che pende, pali fasciati alle estremita'."""
    mb = MB()
    L, W = 4.0, .85
    n = L3(34, 28, 14); step = 2*L/n
    for i in range(n):
        x = -L+(i+.5)*step
        es_wood(mb, R, (x, R.uniform(-.02, .02), -.045), (step-.025, 2*W+R.uniform(-.05, .08), .08), ('#9A6C42', '#86603C', '#A67648')[i % 3], 1, R.uniform(-1.2, 1.2), bev=.014)
    m = L3(16, 10, 6)
    sag = lambda x, z, d: z-d*(1-(x/L)**2)
    for sg in (-1, 1):
        es_tube(mb, [(lerp(-L, L, i/m), sg*(W-.06), sag(lerp(-L, L, i/m), -.12, .10)) for i in range(m+1)], .05, '#A8804A', L3(7, 5, 4))
        es_tube(mb, [(lerp(-L, L, i/m), sg*(W+.06), sag(lerp(-L, L, i/m), 1.18, .30)) for i in range(m+1)], .045, '#C49A5C', L3(8, 6, 4), jit=.10)
        k = 11
        for i in range(1, k):
            x = lerp(-L, L, i/k); zt = sag(x, 1.18, .30)
            es_tube(mb, [(x, sg*(W+.06), zt), (x, sg*(W-.02), -.10)], .020, '#C49A5C', L3(5, 4, 3), caps=False)
            if C.lod == 0: es_knot(mb, (x, sg*(W+.06), zt), .06)
        for x in (-L, L):
            px, py = x, sg*(W+.08)
            es_tube(mb, [(px, py, -.55), (px, py, .7), (px, py, 1.34)], [.14, .125, .11], '#8A6442', L3(10, 8, 6), smooth=False, r=W_PAINT[1])
            es_rev_at(mb, px, py, 1.34, ((.15, 0, .8), (.15, .09, 1.1), (.08, .13, 1.), (0, .19, 1.2)), L3(10, 8, 6), ER_DARK)
            es_lash(mb, (px, py, 1.17), 'z', .125, .125, 4, .030)
            es_lash(mb, (px, py, .12), 'z', .145, .145, 3, .030)
            es_block(mb, R, (px, py, -.02), (.40, .40, .14), '#6A7080', R.uniform(-10, 10), bev=.04)
            es_rope(mb, [(px, py, 1.14), (px+math.copysign(.55, x), py+sg*.12, .02)], .028)
        es_tassel(mb, R, (lerp(-L, L, 4/k), sg*(W+.06), sag(lerp(-L, L, 4/k), 1.18, .30)-.04), .18, .04)
    for x in (-L-.05, L+.05): es_wood(mb, R, (x, 0, -.13), (.24, 2*W+.45, .18), ER_DARK, 1)
    es_grass(mb, R, [(sx*(L+.32), sy*(W+.25)) for sx in (-1, 1) for sy in (-1, 1)], .8)
    col = [((-L, -W, -.2), (L, W, 0))]
    for sg in (-1, 1):
        for i in range(4):
            a, b = lerp(-L, L, i/4), lerp(-L, L, (i+1)/4)
            col.append(((a, sg*(W+.06)-.06, .06), (b, sg*(W+.06)+.06, max(sag(a, 1.2, .30), sag(b, 1.2, .30)))))
        col += [((x-.16, sg*(W+.08)-.16, .06), (x+.16, sg*(W+.08)+.16, 1.5)) for x in (-L, L)]
    return mb, col


EIGHT_RETREAT = {f.__name__: f for f in (mountain_bell_pavilion, mountain_cliff_shrine, mountain_farm_cottage, mountain_tea_kitchen, mountain_tea_bed, mountain_terrace_stair, mountain_rope_bridge)}
