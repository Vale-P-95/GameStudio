"""Eight Vales, mercato su palafitte (tavola eight-vales-estensione-5-moduli, veduta 153): banco coperto, piattaforma delle merci, passerella, capanna.
Fronte verso -Y, origine al centro a terra, metri. La passerella corre lungo Y. Nomi interni col prefisso em_; riusa le primitive es_, eg_ ed el_."""
EM_WOOD = ('#94653C', '#84582F', '#A37244', '#8C6238')
EM_POST, EM_DARK, EM_SLATE = '#6E4A30', '#4E3628', ('#465066', '#3A4256', '#525C74', '#404A5E')
EM_H = 1.6                                                                                          # quota del piano
# ---------- struttura
def em_wood(mb, R, c, size, col=ES_WOOD, long=None, rz=0., chips=0, bev=0):
    """Tavola o trave a 12 triangoli (budget): la maglia di LOD1 di plank non ha le schegge degli smussi a zero."""
    global C
    o = C; C = LodCfg(max(1, o.lod))
    try: es_wood(mb, R, c, size, col, long, rz, 0, .01)
    finally: C = o
    if chips: es_chips(mb, R, c, size, rz, chips)
def em_beam(mb, R, a, b, t, d, col=ES_WOOD):
    global C
    o = C; C = LodCfg(max(1, o.lod))
    try: es_beam2(mb, R, a, b, t, d, col, .01)
    finally: C = o
def em_deck(mb, R, x0, x1, y0, y1, z, wide=.27):
    """Assi per il lungo di Y (teste in vista sul fronte), faccia superiore a quota z."""
    n = max(2, round((x1-x0)/(wide*L3(1, 1.4, 3.)))); w = (x1-x0)/n
    for i in range(n):
        d = R.uniform(-.035, .035)
        es_block(mb, R, (x0+(i+.5)*w, (y0+y1)/2+d/2, z-.045+R.uniform(-.006, 0)), (w-.018, y1-y0+abs(d), .09), R.choice(EM_WOOD), jit=.006, bev=0, r=W_PAINT[1], k=R.uniform(.9, 1.12))
def em_stilts(mb, R, xs, ys, z, brace=True, skip=()):
    """Pali su conci, travi sotto il piano e saette sui lati in vista."""
    for x in xs:
        for y in ys:
            if (x, y) in skip: continue
            es_slate(mb, R, (x, y, .11), (.40, .40, .24), R.uniform(-12, 12), jit=.08, bev=0)
            em_wood(mb, R, (x, y, (z-.1)/2+.08), (.18, .18, z-.26), EM_POST, 2, bev=0)
    for y in ys: em_wood(mb, R, ((xs[0]+xs[-1])/2, y, z-.19), (xs[-1]-xs[0]+.45, .15, .17), EM_POST, 0)
    for x in xs: em_wood(mb, R, (x, (ys[0]+ys[-1])/2, z-.34), (.13, ys[-1]-ys[0]+.35, .13), EM_DARK, 1)
    if not brace: return
    for y in (ys[0], ys[-1]):
        for x, sg in ((xs[0], 1), (xs[-1], -1)): em_beam(mb, R, (x, y-.02, z-.95), (x+sg*.66, y-.02, z-.24), .10, .09, EM_POST)
    for x in (xs[0], xs[-1]):
        for y, sg in ((ys[0], 1), (ys[-1], -1)):
            with put(mb, x, y, 0, 90): em_beam(mb, R, (0, 0, z-.95), (sg*.66, 0, z-.38), .09, .08, EM_POST)
def em_rail(mb, R, p0, p1, z, h=.92, cross=True):
    """Ringhiera rossa a croci tra due punti (x, y) sul piano a quota z."""
    a, b = Vector((*p0, z)), Vector((*p1, z)); d = b-a; L = d.length; n = max(1, round(L/1.15)); ang = math.degrees(math.atan2(d.y, d.x))
    with put(mb, a.x, a.y, z, ang):
        for i in range(n+1):
            x = L*i/n
            em_wood(mb, R, (x, 0, h/2+.01), (.105, .105, h+.04), ES_RED, 2, bev=0)
            es_block(mb, R, (x, 0, h+.065), (.14, .14, .07), EM_DARK, jit=.04, bev=0, r=W_PAINT[1])
        em_wood(mb, R, (L/2, 0, h-.10), (L, .085, .085), ES_RED, 0, chips=3, bev=0)
        em_wood(mb, R, (L/2, 0, .20), (L, .06, .065), ES_RED, 0, bev=0)
        if C.lod < 2 and cross:
            for i in range(n):
                x0, x1 = L*i/n+.06, L*(i+1)/n-.06
                es_bar(mb, (x0, -.008, .23), (x1, -.008, h-.14), .045, .032, ES_RED, .95); es_bar(mb, (x0, .008, h-.14), (x1, .008, .23), .045, .032, ES_RED, .9)
def em_stair(mb, R, x0, x1, yf, yt, z, col=EM_POST):
    """Scala di legno da (yf, terra) a (yt, z) con corrimano sui due lati."""
    n = 8; rise, run = z/n, (yt-yf)/n
    for i in range(n):
        em_wood(mb, R, ((x0+x1)/2, yf+run*(i+.62), rise*(i+1)-.035), (x1-x0, run*1.12, .07), R.choice(EM_WOOD), 0)
    for x in (x0-.02, x1+.02):
        em_beam(mb, R, (x, yf+.02, .04), (x, yt+.02, z-.12), .17, .08, col)
        es_red(mb, R, (x, yf+.14, .53), (.09, .09, 1.0), chips=2, long=2); es_red(mb, R, (x, yt-.06, z+.45), (.10, .10, .95), chips=2, long=2)
        em_beam(mb, R, (x, yf+.14, .98), (x, yt-.06, z+.86), .075, .07, ES_RED)
    es_slate(mb, R, ((x0+x1)/2, yf+.04, .035), (x1-x0+.30, .42, .09), 0, jit=.05, bev=0)
def em_roof(mb, R, X, D, ze, zr, yc=0., lift=.30):
    """Tetto curvo d'ardesia a due falde, colmo lungo X, punte rialzate."""
    bend = lambda u: lift*abs(2*u-1)**3
    def P_(sg, u, v, up=0.): return Vector((lerp(-X, X, u)*(1-.05*v), yc+sg*lerp(D, 0, v), lerp(ze, zr, v**1.5)+bend(u)*(1-.35*v)+up))
    nu = L3(12, 8, 4)
    for sg in (-1, 1):
        for up, col, k in ((-.02, '#2E3442', .8), (-.11, EM_DARK, .9)):                               # assito sopra e sotto
            F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(4) for i in range(nu)]
            es_add(mb, [P_(sg, i/nu, v, up) for v in (0, .3, .6, .85, 1) for i in range(nu+1)], F if (sg < 0) == (up > -.05) else [f[::-1] for f in F], col, k)
        rows, cols_ = L3(6, 4, 3), L3(12, 8, 4)
        for row in range(rows):
            v0, v1 = row/rows, min(1, (row+1.25)/rows); off = (row % 2)*.5
            for j in range(-1 if off else 0, cols_):
                a, b = max(0, (j+off)/cols_), min(1, (j+off+1)/cols_)
                if b-a < .02: continue
                g = .0015; k = R.uniform(.85, 1.12); lf = R.uniform(.045, .065)
                top = [P_(sg, a+g, v0, lf), P_(sg, b-g, v0, lf+R.uniform(-.008, .008)), P_(sg, b-g, v1, .012), P_(sg, a+g, v1, .012)]
                vs = top+[p-Vector((0, 0, .05)) for p in top]; F = [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)]
                es_add(mb, vs, F if sg < 0 else [f[::-1] for f in F], R.choice(EM_SLATE), ks=[k*1.15, k*1.15, k*.9, k*.9]+[k*.6]*4, r=R.choice(S_PAINT))
        es_tube(mb, [P_(sg, i/nu, 0, -.08) for i in range(nu+1)], .05, EM_POST, L3(6, 4, 3))            # trave di gronda
        for u in (0, 1): es_tube(mb, [P_(sg, u, v, .06) for v in (0, .25, .5, .75, 1)], [.085, .075, .07, .07, .08], '#333A4A', L3(7, 5, 4))
    ridge = [P_(1, i/nu, 1, .09) for i in range(nu+1)]
    es_tube(mb, ridge, .115, '#333A4A', L3(8, 6, 4))
    es_tube(mb, [p+Vector((0, 0, .11)) for p in ridge], .05, '#525C74', L3(6, 4, 3))
    for p, sg in ((ridge[0], -1), (ridge[-1], 1)):
        es_tube(mb, [p, p+Vector((sg*.16, 0, .06)), p+Vector((sg*.24, 0, .22)), p+Vector((sg*.15, 0, .33)), p+Vector((sg*.06, 0, .28))], [.13, .11, .085, .06, .03], '#4A5268', L3(8, 6, 4))
        for s_ in (-1, 1): em_beam(mb, R, (p.x*.985, yc+s_*(D-.04), ze+bend(0)-.12), (p.x*.985, yc, zr+bend(0)*.65-.12), .14, .07, EM_POST)
def em_brackets(mb, R, x, y, z, sx, sy):
    """Mensole rosse in cima ai pali."""
    em_beam(mb, R, (x, y, z-.55), (x-sx*.42, y, z-.08), .085, .08, ES_RED)
    em_wood(mb, R, (x, y-sy*.02, z-.02), (.30, .24, .10), EM_DARK, 0)
# ---------- merci
def em_crate(mb, R, x, y, z, s, h, rz=0.):
    """Cassa leggera: corpo, coperchio chiaro e due montanti sul fronte."""
    with put(mb, x, y, z, rz):
        em_wood(mb, R, (0, 0, h/2), (s-.04, s-.04, h-.02), '#7A5232', 0)
        em_wood(mb, R, (0, 0, h-.03), (s, s, .06), '#A8784A', 0)
        for sg in (-1, 1): em_wood(mb, R, (sg*(s/2-.045), -s/2+.02, h/2-.02), (.07, .05, h-.04), '#A8784A', 2)
def em_ball(mb, p, r, col, n=None):
    n = n or L3(5, 4, 3); p = Vector(p)                                                            # cupola aperta sotto: il fondo non si vede mai
    vs = [p+Vector((math.cos(2*math.pi*i/n)*r*q, math.sin(2*math.pi*i/n)*r*q, z*r)) for q, z in ((.85, -.55), (.82, .45)) for i in range(n)]+[p+Vector((0, 0, r*.9))]
    es_add(mb, vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)], col, ks=[.7]*n+[1.05]*n+[1.25], smooth=True)
def em_tray(mb, R, x, y, z, w, d, col, r=.07, tilt=18, rz=0.):
    """Cassetta bassa inclinata verso il fronte, colma di frutti o ortaggi."""
    with put(mb, x, y, z, rz, tilt):
        es_block(mb, R, (0, 0, .04), (w-.04, d-.04, .06), EM_DARK, jit=.02, bev=0, r=W_PAINT[1])
        for sg in (-1, 1):
            em_wood(mb, R, (0, sg*(d/2-.02), .09), (w, .05, .15), '#A8784A', 0, bev=0); em_wood(mb, R, (sg*(w/2-.02), 0, .09), (.05, d-.08, .15), '#96683E', 1, bev=0)
        nx, ny = max(2, int(w/(r*2.1))), max(2, int(d/(r*2.1)))
        if C.lod == 2: eg_heap(mb, R, 0, 0, .1, w/2-.05, d/2-.05, .12, col[0] if isinstance(col, (list, tuple)) else col, grains=0); return
        for i in range(nx):
            for j in range(ny):
                em_ball(mb, ((i+.5)/nx*(w-.11)-(w-.11)/2+R.uniform(-.012, .012), (j+.5)/ny*(d-.11)-(d-.11)/2+R.uniform(-.012, .012), .14+R.uniform(0, .025)+(.03 if 0 < j < ny-1 and 0 < i < nx-1 else 0)), r*R.uniform(.92, 1.08), R.choice(col) if isinstance(col, (list, tuple)) else col)
def em_stand(mb, R, x, y, w, z=EM_H, goods=(('#C8341C', '#E2551C'), ('#5E9A3C', '#86B44A'))):
    """Banco a due gradini di cassette."""
    em_wood(mb, R, (x, y+.28, z+.28), (w, .34, .56), '#7A5232', 0)
    em_wood(mb, R, (x, y-.10, z+.13), (w, .42, .26), '#8A5E38', 0)
    n = max(1, round(w/.66)); k = w/n
    for i in range(n):
        a = x-w/2+k*(i+.5)
        em_tray(mb, R, a, y-.11, z+.27, k-.05, .40, goods[i % 2], .092)
        em_tray(mb, R, a, y+.28, z+.57, k-.05, .36, goods[(i+1) % 2], .09)
def em_barrel(mb, R, x, y, z, r, h, col='#8A5E38', lid=True):
    n = L3(9, 8, 6)
    with put(mb, x, y, z, R.uniform(0, 60)):
        es_rev(mb, ((r*.82, 0, .7), (r*.97, h*.22, .95), (r*1.05, h*.5, 1.1), (r*.97, h*.78, 1.05), (r*.82, h, .9)), n, col, r=W_PAINT[1])
        es_rev(mb, ((r*.82, h, .8), (r*.72, h-.04, .6), (0, h-.03, .95)), n, '#B08458' if lid else EM_DARK, r=W_PAINT[2])
        for q, rr in ((.14, .935), (.34, 1.03), (.72, 1.015), (.90, .90)):
            es_rev(mb, ((r*rr+.008, h*q-.022, .8), (r*rr+.012, h*q+.022, 1.1)), n, '#3E3A40', r=PLASTER)
def em_lantern(mb, R, x, y, z, r=.15, cord_=.22):
    """Lanterna di carta aranciata; (x, y, z) = appiglio."""
    es_rope(mb, [Vector((x, y, z+.03)), Vector((x, y, z-cord_))], .012)
    zc = z-cord_-r*1.25; n = L3(10, 8, 6); prof = ((.50, -1.12), (.86, -.72), (1.0, 0), (.86, .72), (.50, 1.12))
    vs, us, cs = [], [], []
    for j, (a, b) in enumerate(prof):
        for i in range(n):
            t = 2*math.pi*i/n; vs.append(Vector((x+math.cos(t)*r*a, y+math.sin(t)*r*a, zc+r*b))); us.append(.45+.45*(a-.5)); cs.append((1., .70, .36) if i % 2 else (1., .56, .24))
    es_glow(mb, vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(4) for i in range(n)], us, cs)
    with put(mb, x, y, zc):
        for sg in (-1, 1): es_rev(mb, ((r*.56, sg*r*1.08, .9), (r*.50, sg*r*1.28, 1.1), (0, sg*r*1.32, 1.)), L3(10, 8, 6), EM_DARK)
    if C.lod < 2: es_tube(mb, [(x, y, zc-r*1.3), (x, y, zc-r*1.6), (x, y, zc-r*2.5)], [r*.08, r*.20, r*.28], '#C0381E', L3(7, 5, 3), jit=.3)
def em_pennant(mb, R, x, y, z, w=.20, L=.60, col='#B4301C'):
    em_wood(mb, R, (x, y, z), (w+.07, .04, .04), EM_DARK, 0)
    es_cloth(mb, R, [(x, y, z-.02), (x, y-.012, z-L*.5), (x, y, z-L)], w, col, across=(1, 0, 0), sway=.012)
    es_line(mb, [(x-w*.2, z-L*.30), (x, z-L*.18), (x+w*.2, z-L*.30), (x, z-L*.44), (x-w*.2, z-L*.30)], .018, y-.04, '#E8C878')
def em_bolts(mb, R, x, y, z, cols, L=.62, r=.075, rz=0.):
    """Pezze di stoffa arrotolate, impilate."""
    spots = ((-r*2, r), (0, r), (r*2, r), (-r, r*2.7), (r, r*2.7))
    with put(mb, x, y, z, rz):
        for (dx, dz), col in zip(spots, cols):
            d = R.uniform(-.05, .05)
            es_tube(mb, [(dx, -L/2+d, dz), (dx, L/2+d, dz)], r, col, L3(10, 7, 5), smooth=False)
            es_tube(mb, [(dx, -L/2+d-.012, dz), (dx, -L/2+d, dz)], r*.34, '#E6D8B8', L3(8, 6, 4))
def em_bush(mb, R, x, y, s):
    el_bush(mb, R, (x, y, 0), s, 42)
def em_rail_col(a, b, z=EM_H): return ((min(a[0], b[0])-.06, min(a[1], b[1])-.06, z), (max(a[0], b[0])+.06, max(a[1], b[1])+.06, z+1.0))
def em_stair_col(x0, x1, yf, yt, z=EM_H):
    return [((x0, yf, -.2), (x1, yt, 0), .02, z), ((x0-.09, yf, -.2), (x0, yt, 0), .9, z+.9), ((x1, yf, -.2), (x1+.09, yt, 0), .9, z+.9)]
# ---------- pezzi
def mountain_stilt_stall(_):
    """Banco su palafitte: piano a 1,6 m, tetto curvo d'ardesia, tenda a righe, merci, ringhiera rossa, scala e lanterne."""
    mb = MB(); S, R = el_rng('mountain_stilt_stall'); H = EM_H
    em_stilts(mb, R, (-2.28, 0, 2.28), (-1.76, 0, 1.76), H, skip=((0, 0),))
    em_deck(mb, R, -2.5, 2.5, -2.0, 2.0, H)
    for y in (-1.99, 1.99): em_wood(mb, R, (0, y, H-.14), (5.05, .08, .12), EM_POST, 0)
    for x in (-2.49, 2.49): em_wood(mb, R, (x, 0, H-.14), (.08, 3.9, .12), EM_POST, 1)
    # muro di conci dietro e ai lati, sotto il piano
    el_wall(mb, S, (-2.3, 1.55), (.2, 1.55), 0, .62, .34, .30, (.45, .7), cheap=True, col='#6E7890')
    el_wall(mb, S, (-2.05, 1.4), (-2.05, -.3), 0, .42, .30, .21, (.4, .65), cheap=True, col='#6E7890')
    # colonne del tetto
    ze = H+2.42
    for x in (-2.28, 2.28):
        for y in (-1.62, 1.76):
            es_red(mb, R, (x, y, H+1.21), (.15, .15, 2.46), chips=5, long=2)
            em_brackets(mb, R, x, y, ze, 1 if x > 0 else -1, 1 if y > 0 else -1)
    for y in (-1.62, 1.76): em_wood(mb, R, (0, y, ze+.04), (4.95, .15, .17), EM_POST, 0)
    for x in (-2.28, 2.28):
        em_wood(mb, R, (x, .07, ze+.02), (.13, 3.45, .14), EM_POST, 1)
        em_wood(mb, R, (x, .07, ze+.48), (.13, .13, .84), EM_POST, 2)
        em_beam(mb, R, (x, .07, ze+.70), (x*.62, .07, ze+.14), .09, .09, EM_POST)
    em_wood(mb, R, (0, .07, ze+.88), (4.7, .12, .14), EM_POST, 0)
    em_roof(mb, R, 2.72, 1.98, ze+.02, ze+1.10, .18, .34)
    # ringhiere: fronte (varco per la scala), lati e retro
    rails = [((-2.42, -1.93), (.86, -1.93)), ((2.02, -1.93), (2.42, -1.93)), ((-2.42, -1.93), (-2.42, 1.93)), ((2.42, -1.93), (2.42, 1.93)), ((-2.42, 1.93), (2.42, 1.93))]
    for a, b in rails: em_rail(mb, R, a, b, H, .66, cross=a[1] < 1 and b[1] < 1)
    em_stair(mb, R, .96, 1.92, -3.75, -2.0, H)
    # tenda a righe rosse e crema sul fronte destro
    def aw(u, v): return Vector((lerp(-.35, 2.55, u), lerp(-1.62, -2.66, v), lerp(ze-.02, ze-.44, v)-.07*math.sin(math.pi*v)*(.7+.3*math.sin(u*14))))
    stripe = lambda u: '#C0402A' if int(u*11) % 2 == 0 else '#EBDDBC'
    us = [i/22 for i in range(23)] if not C.lod else [i/11 for i in range(12)]
    eg_cloth(mb, aw, us, [], [stripe], 8, weight=lambda u, v: v*.16)
    def val(u, v): return aw(u, 1)+Vector((0, -.012*v, -v*(.13+.08*abs(math.sin(u*math.pi*11)))))
    eg_cloth(mb, val, us, [], [stripe], 2, weight=lambda u, v: .16+v*.12)
    eg_rail(mb, R, -.40, 2.60, ze-.47, .038, -2.66)
    for x in (-.28, 2.46): em_beam(mb, R, (x, -1.66, ze-.30), (x, -2.66, ze-.47), .06, .06, EM_DARK)
    # merci sul piano
    for x in (-2.12, -.68): em_wood(mb, R, (x, -1.22, H+.13), (.10, .70, .26), EM_POST, 1)
    em_stand(mb, R, -1.40, -1.32, 1.56, H+.24)
    em_stand(mb, R, 1.00, 1.20, 1.20, goods=(('#C8341C', '#A82A18'), ('#D8741C', '#E89A2C')))
    em_wood(mb, R, (.15, -1.55, H+.20), (.52, .38, .40), '#7A5232', 0)
    em_tray(mb, R, .15, -1.55, H+.42, .60, .46, ('#86B44A', '#A8C05A'), .072, 10)
    em_wood(mb, R, (-.85, 1.45, H+.45), (1.5, .50, .07), '#96683E', 0)
    for x in (-1.5, -.2): em_wood(mb, R, (x, 1.45, H+.21), (.09, .42, .42), EM_POST, 2)
    for x, r_, h_, g, cap in ((-1.38, .14, .34, '#4E9478', EG_RED), (-1.02, .11, .26, '#D8D2C0', EG_TEAL), (-.62, .16, .38, '#8A5A3A', EG_RED)):
        eg_minijar(mb, (x, 1.45, H+.485), r_, h_, g, cap)
    em_crate(mb, R, -1.95, .25, H, .52, .46, 8); em_crate(mb, R, -1.90, .80, H, .48, .42, -6); em_crate(mb, R, -1.95, .42, H+.46, .42, .34, 14)
    em_tray(mb, R, -1.95, .42, H+.80, .36, .34, '#E0902C', .085, 0)
    em_barrel(mb, R, 2.00, .45, H, .26, .62)
    em_bolts(mb, R, -1.35, -.45, H, ('#3D5178', '#B4371F', '#3F8E70', '#C9A24A', '#475F96'), .60, .08, 82)
    # panni che ricadono dal bordo
    for x, w, fr, col, em in ((-.55, .52, .62, EG_BLUE, True), (-.02, .42, .42, EG_RED, False), (.44, .30, .52, EG_TEAL, False)):
        eg_drape(mb, R, (x, -2.02, H+.018+R.uniform(0, .008)), w, fr, .22, col, emblem=em, depth=.10)
    # lanterne e stendardi
    em_lantern(mb, R, -2.55, -2.02, ze+.08, .18, .20); em_beam(mb, R, (-2.28, -1.66, ze+.04), (-2.56, -2.03, ze+.09), .07, .07, EM_DARK)
    em_lantern(mb, R, .10, -1.72, ze-.02, .17, .16)
    em_lantern(mb, R, 2.55, 1.60, ze+.02, .14, .18); em_wood(mb, R, (2.42, 1.62, ze+.03), (.36, .06, .06), EM_DARK, 0)
    for x, L in ((-1.75, .66), (-1.20, .48), (-.72, .56)): em_pennant(mb, R, x, -1.73, ze-.02, .19, L)
    em_pennant(mb, R, 2.45, -1.73, ze-.05, .18, .80)
    # sotto il piano
    em_crate(mb, R, -1.45, -1.35, 0, .62, .52, 6); em_crate(mb, R, -.80, -1.45, 0, .50, .44, -9);
    em_barrel(mb, R, -.10, -1.40, 0, .28, .68); em_barrel(mb, R, .42, -1.68, 0, .22, .50, '#76502E')
    eg_wicker(mb, (2.05, -.85, 0), ((0, 0), (.24, 0), (.32, .18), (.30, .40)), n=L3(12, 10, 8), rims=((.31, .40, .030),))
    if C.lod < 2: eg_bag(mb, R, -2.0, -.85, 0, .27, .55, '#C9B48A', rz=-20)
    for x, y, s_ in ((-2.55, -1.75, .66), (2.6, .9, .58)): em_bush(mb, R, x, y, s_)
    el_moss(mb, R, [(-2.28, -1.93, .2), (0, -1.93, .22), (2.28, -1.93, .18), (-1.4, 1.38, .63), (-.3, 1.38, .63), (2.28, -.2, .22)], (.08, .15))
    es_grass(mb, R, [(-2.6, -2.1), (-1.95, -1.98), (.3, -2.05), (2.4, -2.1), (2.55, -.2), (-2.55, .6), (-2.4, 2.0), (1.4, 2.0), (.75, -3.7), (2.15, -3.6)], 1.1)
    col = [((-2.5, -2.0, .06), (2.5, 2.0, H))]+em_stair_col(.96, 1.92, -3.75, -2.0)+[em_rail_col(a, b) for a, b in rails]
    col += [((x-.09, y-.09, H), (x+.09, y+.09, ze)) for x in (-2.28, 2.28) for y in (-1.62, 1.76)]
    col += [((-2.20, -1.72, H), (-.62, -.84, H+1.14)), ((.40, .90, H), (1.60, 1.68, H+.90)), ((-1.62, 1.18, H), (-.10, 1.72, H+.86)), ((-2.24, -.02, H), (-1.64, 1.06, H+.82)), ((1.72, .17, H), (2.28, .73, H+.62)), ((-1.70, -.72, H), (-1.0, -.18, H+.36)), ((-.15, -1.80, H), (.47, -1.30, H+.65))]
    return mb, col
def mountain_stilt_deck(_):
    """Piattaforma scoperta su palafitte, piano a 1,6 m: ringhiera rossa, barili, sacchi, stoffe stese e in pezze, scala."""
    mb = MB(); S, R = el_rng('mountain_stilt_deck'); H = EM_H
    em_stilts(mb, R, (-1.98, 0, 1.98), (-1.38, 1.38), H)
    em_deck(mb, R, -2.2, 2.2, -1.6, 1.6, H)
    for y in (-1.59, 1.59): em_wood(mb, R, (0, y, H-.14), (4.45, .08, .12), EM_POST, 0)
    for x in (-2.19, 2.19): em_wood(mb, R, (x, 0, H-.14), (.08, 3.1, .12), EM_POST, 1)
    el_wall(mb, S, (-2.0, 1.22), (.6, 1.22), 0, .56, .34, .28, (.45, .7), cheap=True, col='#6E7890')
    rails = [((-2.12, -1.53), (.36, -1.53)), ((1.54, -1.53), (2.12, -1.53)), ((-2.12, -1.53), (-2.12, 1.53)), ((2.12, -1.53), (2.12, 1.53)), ((-2.12, 1.53), (2.12, 1.53))]
    for a, b in rails: em_rail(mb, R, a, b, H)
    em_stair(mb, R, .46, 1.44, -3.35, -1.6, H)
    for x, y, r_, h_, c in ((-1.70, 1.10, .30, .76, '#8A5E38'), (-1.08, 1.18, .27, .66, '#76502E'), (-1.68, .48, .24, .58, '#96683E')):
        em_barrel(mb, R, x, y, H, r_, h_, c)
    eg_minibasket(mb, R, (-1.70, 1.10, H+.73), .20, .11, '#8EAA52')
    for x, y, r_, h_, c, rz in ((1.62, 1.05, .34, .72, '#C9B48A', -12), (.98, 1.16, .30, .62, '#B8A078', 10), (1.70, .42, .28, .56, '#D6C49C', 30)):
        eg_bag(mb, R, x, y, H, r_, h_, c, patch='#9A7A52' if rz < 0 else None, open_=rz == 30, rz=rz)
    # stenditoio delle stoffe tra due pali
    for x in (-.55, .55): es_red(mb, R, (x, 1.38, H+1.05), (.10, .10, 2.10), chips=3, long=2); eg_finial(mb, (x, 1.38, H+2.08))
    eg_rail(mb, R, -.78, .78, H+1.94, .040, 1.38)
    for x, w, fr, c, em in ((-.28, .40, 1.15, EG_BLUE, True), (.16, .34, .86, EG_RED, False), (.46, .18, 1.0, '#C9A24A', False)):
        eg_drape(mb, R, (x, 1.38, H+1.975), w, fr, fr*.55, c, emblem=em, depth=.09)
    em_wood(mb, R, (-1.15, -.95, H+.40), (1.25, .62, .08), '#96683E', 0)
    for x in (-1.68, -.62): em_wood(mb, R, (x, -.95, H+.18), (.09, .54, .36), EM_POST, 2)
    em_bolts(mb, R, -1.35, -.95, H+.44, ('#3F8E70', '#B4371F', '#3D5178', '#E6D8B8', '#C9A24A'), .56, .078)
    eg_drape(mb, R, (-.75, -.95, H+.452), .34, .34, .20, EG_TEAL, emblem=False, depth=.64)
    em_crate(mb, R, 1.72, -.55, H, .50, .44, -8); em_tray(mb, R, 1.72, -.55, H+.45, .48, .44, ('#D8741C', '#C8341C'), .065, 6)
    for x, w, fr, c, em in ((-.95, .60, .66, EG_RED, True), (-.32, .34, .46, EG_CREAM, False), (1.84, .30, .55, EG_BLUE, False)):
        eg_drape(mb, R, (x, -1.62, H+.018), w, fr, .20, c, emblem=em, depth=.10)
    es_red(mb, R, (-2.12, -1.53, H+1.30), (.11, .11, .80), chips=2, long=2); em_beam(mb, R, (-2.12, -1.55, H+1.66), (-2.34, -1.78, H+1.68), .065, .065, EM_DARK)
    em_lantern(mb, R, -2.34, -1.78, H+1.68, .16, .12)
    # sotto il piano
    em_crate(mb, R, -1.30, -1.05, 0, .58, .50, -7); em_crate(mb, R, -.68, -1.15, 0, .46, .40, 12); em_barrel(mb, R, -.02, -.95, 0, .27, .66)
    eg_wicker(mb, (1.75, -.60, 0), ((0, 0), (.22, 0), (.30, .18), (.28, .38)), n=L3(12, 10, 8), rims=((.29, .38, .028),))
    for x, y, s_ in ((-2.25, -1.2, .55), (2.3, .7, .6)): em_bush(mb, R, x, y, s_)
    el_moss(mb, R, [(-1.98, -1.55, .2), (0, -1.55, .2), (1.98, -1.55, .2), (-1.2, 1.04, .57)], (.08, .14))
    es_grass(mb, R, [(-2.3, -1.7), (-1.0, -1.7), (2.25, -1.6), (2.3, -.3), (-2.3, .5), (-1.6, 1.65), (1.2, 1.65), (.3, -3.3), (1.65, -3.2)], 1.1)
    col = [((-2.2, -1.6, .06), (2.2, 1.6, H))]+em_stair_col(.46, 1.44, -3.35, -1.6)+[em_rail_col(a, b) for a, b in rails]
    col += [((-2.02, .20, H), (-.78, 1.46, H+.80)), ((.66, .12, H), (2.02, 1.48, H+.66)), ((-1.80, -1.28, H), (-.54, -.62, H+.68)), ((1.45, -.80, H), (1.99, -.30, H+.62))]
    col += [((x-.07, 1.31, H), (x+.07, 1.45, H+2.1)) for x in (-.55, .55)]
    return mb, col
def mountain_boardwalk(_):
    """Passerella di assi: 4 m lungo Y, larga 1,8 m, piano a 0,35 m su pali; si accosta testa a testa."""
    mb = MB(); S, R = el_rng('mountain_boardwalk'); H = .35
    n = L3(15, 14, 5); d = 4./n
    for i in range(n):
        e = R.uniform(-.045, .045)
        es_block(mb, R, (e/2, -2+(i+.5)*d, H-.04+R.uniform(-.006, 0)), (1.80-abs(e), d-.022, .08), R.choice(EM_WOOD), R.uniform(-.5, .5), jit=.006, bev=.014 if not C.lod else 0, r=W_PAINT[1], k=R.uniform(.88, 1.14))
        if C.lod == 0:
            for x in (-.66, .66): es_dome(mb, (x+R.uniform(-.02, .02), -2+(i+.5)*d+R.uniform(-.04, .04), H-.002), .018, '#3E3A40', (0, 0, 1), 5)
    for x in (-.70, .70): em_wood(mb, R, (x, 0, H-.14), (.17, 3.98, .13), EM_POST, 1)
    for y in (-1.66, 0, 1.66):
        em_wood(mb, R, (0, y, H-.22), (1.98, .14, .11), EM_DARK, 0)
        for x in (-.93, .93):
            h = H+(.16 if y else .20)+R.uniform(-.02, .03)
            em_wood(mb, R, (x, y, h/2-.02), (.17, .17, h+.04), EM_POST, 2, bev=.03)
            es_lash(mb, (x, y, h-.10), 'z', .095, .095, 3, .016)
            es_slate(mb, R, (x*1.03, y+R.uniform(-.05, .05), .04), (.30, .32, .12), R.uniform(-30, 30), jit=.12, bev=.035 if not C.lod else 0)
    el_moss(mb, R, [(-.82, -1.1, H), (.84, .55, H), (-.93, 1.66, .50), (.93, -1.66, .12)], (.05, .10))
    el_leafpile(mb, R, (-.55, .7, H), .22, .3, 16, .01)
    es_grass(mb, R, [(-1.08, -1.5), (1.06, -.9), (-1.05, .35), (1.08, 1.2), (-1.0, 1.75), (1.0, -1.85), (-.98, -.6), (1.02, .25)], 1.0)
    # rampe di sola collisione oltre le teste: si sale da terra; tra due moduli restano sotto il piano del vicino
    col = [((-.9, -2.0, -.2), (.9, 2.0, H)), ((-.9, -2.5, -.2), (.9, -2.0, -.1), .0, H), ((-.9, 2.0, -.2), (.9, 2.5, -.1), H, .0)]
    col += [((x-.085, y-.085, H), (x+.085, y+.085, H+.2)) for x in (-.93, .93) for y in (-1.66, 0, 1.66)]
    return mb, col
def mountain_stilt_hut(_):
    """Capanna su palafitte: intonaco crema e telaio rosso, porta e finestra a grata, veranda con ringhiera, tetto curvo, scala."""
    mb = MB(); S, R = el_rng('mountain_stilt_hut'); H = EM_H
    em_stilts(mb, R, (-1.55, 1.55), (-1.45, 0, 1.45), H)
    em_deck(mb, R, -1.75, 1.75, -1.65, 1.65, H)
    for y in (-1.64, 1.64): em_wood(mb, R, (0, y, H-.14), (3.55, .08, .12), EM_POST, 0)
    for x in (-1.74, 1.74): em_wood(mb, R, (x, 0, H-.14), (.08, 3.2, .12), EM_POST, 1)
    el_wall(mb, S, (-1.55, 1.25), (1.55, 1.25), 0, .54, .34, .27, (.45, .72), cheap=True, col='#6E7890')
    X, y0, y1, ze = 1.35, -.55, 1.45, H+2.20
    for c, size in (((0, y0, H+1.1), (2*X, .10, 2.2)), ((0, y1, H+1.1), (2*X, .10, 2.2)), ((-X, (y0+y1)/2, H+1.1), (.10, y1-y0, 2.2)), ((X, (y0+y1)/2, H+1.1), (.10, y1-y0, 2.2))):
        es_block(mb, R, c, size, '#E8D8B4', jit=.003, bev=0, r=PLASTER, k=1.)
    for x in (-X, X):
        for y in (y0, y1): es_red(mb, R, (x, y, H+1.12), (.17, .17, 2.26), chips=5, long=2)
    for z, t in ((H+.07, .13), (H+.86, .09), (H+2.14, .15)):
        for y, sg in ((y0, -1), (y1, 1)): es_red(mb, R, (0, y+sg*.05, z), (2*X, .07, t), chips=3, long=0)
        for x, sg in ((-X, -1), (X, 1)): es_red(mb, R, (x+sg*.05, (y0+y1)/2, z), (.07, y1-y0, t), chips=3, long=1)
    for x, sg in ((-X-.05, -1), (X+.05, 1)):                                                        # montante e saette sui fianchi, timpani
        es_red(mb, R, (x, .45, H+1.1), (.07, .10, 2.1), chips=2, long=2)
        with put(mb, x, 0, 0, 90):
            em_beam(mb, R, (y0+.08, 0, H+.92), (.40, 0, H+2.08), .08, .06, ES_RED); em_beam(mb, R, (y1-.08, 0, H+.92), (.50, 0, H+2.08), .08, .06, ES_RED)
        g = [(x-sg*.05, y0, ze), (x-sg*.05, y1, ze), (x-sg*.05, .45, ze+.90)]
        es_add(mb, g, [(0, 1, 2) if sg > 0 else (2, 1, 0)], '#E8D8B4', 1.)
        es_red(mb, R, (x, .45, ze+.44), (.08, .11, .90), chips=1, long=2)
    for x in (-.45, .45): es_red(mb, R, (x, y1+.05, H+1.1), (.10, .07, 2.1), chips=2, long=2)
    # porta
    es_block(mb, R, (-.55, y0-.06, H+.95), (.82, .05, 1.80), EM_DARK, jit=.004, bev=0, r=W_PAINT[1])
    for i in range(4): em_wood(mb, R, (-.835+.19*i, y0-.095, H+.93), (.182, .035, 1.72), EM_WOOD[i], 2, bev=.008)
    for x in (-1.01, -.09): es_red(mb, R, (x, y0-.09, H+.95), (.10, .09, 1.90), chips=2, long=2)
    es_red(mb, R, (-.55, y0-.09, H+1.92), (1.08, .11, .12), chips=2, long=0)
    for z in (.45, 1.40): es_plate(mb, R, (-.55, y0-.12, H+z), (.74, .02, .07), '#4E4650')
    es_ring(mb, (-.30, y0-.14, H+1.0), .055, .012, ES_BRASS, 'y', L3(10, 8, 6))
    # finestra a grata, accesa
    es_glow(mb, [(x, y0-.056, H+z) for x, z in ((.30, 1.02), (1.04, 1.02), (1.04, 1.80), (.30, 1.80))], [(0, 1, 2, 3)], [.35, .35, .7, .7], [(1., .70, .36)]*4)
    for i in range(5): es_bar(mb, (.34+.165*i, y0-.075, H+1.02), (.34+.165*i, y0-.075, H+1.80), .035, .03, EM_DARK)
    for z in (1.28, 1.55): es_bar(mb, (.30, y0-.082, H+z), (1.04, y0-.082, H+z), .035, .03, EM_DARK)
    for z, t in ((.99, .09), (1.84, .10)): es_red(mb, R, (.67, y0-.09, H+z), (.94, .12, t), chips=2, long=0)
    for x in (.27, 1.07): es_red(mb, R, (x, y0-.085, H+1.41), (.08, .08, .80), chips=1, long=2)
    # veranda, colonne e tetto
    for x in (-1.60, 1.60):
        es_red(mb, R, (x, -1.45, H+1.08), (.13, .13, 2.20), chips=4, long=2); em_brackets(mb, R, x, -1.45, ze, 1 if x > 0 else -1, -1)
        em_wood(mb, R, (x, 0, ze+.02), (.12, 3.0, .13), EM_POST, 1)
    for y in (-1.45, y0, y1): em_wood(mb, R, (0, y, ze+.04), (3.45, .13, .15), EM_POST, 0)
    em_wood(mb, R, (0, .0, ze+.88), (3.3, .11, .13), EM_POST, 0)
    for x in (-1.35, 1.35): em_wood(mb, R, (x, 0, ze+.47), (.12, .12, .80), EM_POST, 2)
    em_roof(mb, R, 1.98, 1.95, ze+.02, ze+1.14, 0, .28)
    rails = [((-1.68, -1.57), (.12, -1.57)), ((1.28, -1.57), (1.68, -1.57)), ((-1.68, -1.57), (-1.68, -.55)), ((1.68, -1.57), (1.68, -.55))]
    for a, b in rails: em_rail(mb, R, a, b, H, .85)
    em_stair(mb, R, .22, 1.18, -3.40, -1.65, H)
    em_barrel(mb, R, -1.32, -.90, H, .23, .55); eg_minijar(mb, (1.45, -.82, H), .16, .38, '#4E9478', EG_RED)
    eg_minibasket(mb, R, (-1.32, -.90, H+.52), .16, .09, '#E0902C')
    em_lantern(mb, R, -1.78, -1.62, ze+.04, .16, .18); em_beam(mb, R, (-1.60, -1.47, ze+.02), (-1.79, -1.63, ze+.05), .065, .065, EM_DARK)
    em_pennant(mb, R, -1.12, -1.54, ze-.02, .18, .62); em_pennant(mb, R, -.72, -1.54, ze-.02, .18, .46)
    eg_drape(mb, R, (-.95, -1.67, H+.018), .46, .50, .18, EG_BLUE, emblem=True, depth=.10)
    # legnaia sotto il piano
    for j, k in enumerate((5, 4, 3)):
        for i in range(k):
            x = -.95+(i+j*.5)*.21; z = .11+j*.175
            es_tube(mb, [(x, -1.30+R.uniform(-.04, .04), z), (x, -.70, z)], .095, R.choice(('#7A5232', '#8A6040', '#6A4630')), L3(8, 6, 4), smooth=False)
            es_tube(mb, [(x, -1.345, z), (x, -1.30, z)], .072, '#C89C68', L3(8, 6, 4), smooth=False)
    em_crate(mb, R, .75, -.90, 0, .52, .44, 8)
    for x, y, s_ in ((-1.85, -.9, .6), (1.85, .8, .55)): em_bush(mb, R, x, y, s_)
    el_moss(mb, R, [(-1.55, -1.62, .2), (1.55, -1.62, .2), (-.6, 1.07, .55), (.8, 1.07, .55)], (.08, .14))
    es_grass(mb, R, [(-1.85, -1.75), (-.3, -1.6), (1.8, -1.65), (1.85, -.3), (-1.85, .5), (-1.2, 1.7), (1.0, 1.7), (.05, -3.3), (1.4, -3.25)], 1.1)
    col = [((-1.75, -1.65, .06), (1.75, 1.65, H)), ((-X-.09, y0-.12, H), (X+.09, y1+.09, ze))]+em_stair_col(.22, 1.18, -3.40, -1.65)+[em_rail_col(a, b) for a, b in rails]
    col += [((x-.08, -1.53, H), (x+.08, -1.37, ze)) for x in (-1.60, 1.60)]+[((-1.57, -1.14, H), (-1.07, -.66, H+.60))]
    return mb, col
EIGHT_MARKET = {f.__name__: f for f in (mountain_stilt_stall, mountain_stilt_deck, mountain_boardwalk, mountain_stilt_hut)}
