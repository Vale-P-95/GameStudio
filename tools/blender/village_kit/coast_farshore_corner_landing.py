# ---------- riva ovest dei Narrows, angolo "approdo" (primo riquadro della tavola angoli, senza la grotta)
# Quota 0 = pelo dell'acqua; la pedana e' a CL_F, gli scalini scendono sotto il pelo verso -Y (lato acqua). La barca e' coast_rowboat.
CL_F = .40                                   # calpestio della pedana
CL_STONE, CL_STONE2, CL_WOOD, CL_WOOD2 = '#B4AA9C', '#9C948A', '#8A6442', '#6E4E36'
CL_OCRA, CL_GREEN = '#CF9838', '#4F9A80'


def cl_tube(mb, pts, r, col, n=4):
    """Filo sottile a n facce, per reti e legature."""
    pts = [Vector(p) for p in pts]; vs, cs = [], []; n = max(3, n-C.lod)
    for i, p in enumerate(pts):
        t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a)
        for k in range(n): q = 6.2832*k/n; vs.append(p+(a*math.cos(q)+b*math.sin(q))*r); cs.append(1. if k % 2 else .8)
    with tint(mb, col): mb.add(vs, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(pts)-1) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)


def cl_wrap(mb, x, y, z, r, k=3):
    """Giri di corda attorno a un palo, a filo semplice (la corda a trefoli qui costerebbe troppo)."""
    if C.lod == 2: return
    m = L3(8, 6, 4)
    cl_tube(mb, [(x+math.cos(a)*r, y+math.sin(a)*r, z+(a/6.2832-k/2)*.04) for a in (6.2832*i/m for i in range(m*(k if not C.lod else 1)+1))], .018, ROPE)


def cl_flag(mb, R, x0, x1, y0, y1, z, row=(.38, .62), wd=(.4, .95)):
    """Lastre irregolari in piano col giunto scuro: la faccia superiore sta a quota z."""
    with put(mb, 0, 0, z-.075, 0, -90), tint(mb, CL_STONE): stone_field(mb, R, x0, x1, y0, y1, d=.07, row=row, wd=wd)


def cl_face(mb, R, x, y, rz, a, b, z0, z1):
    """Muretto a secco sotto la pedana; il lato a vista guarda il -Y locale."""
    with put(mb, x, y, 0, rz), tint(mb, CL_STONE2):
        stone_field(mb, R, a, b, z0, z1, d=.14, row=(.24, .36), wd=(.34, .8))
        quad(mb, [(a, .02, z0), (b, .02, z0), (b, .02, z1), (a, .02, z1)], PLASTER, .25)


def cl_post(mb, R, x, y, z0, z1, r=.085, rope=True):
    with tint(mb, CL_WOOD): log(mb, R, (x, y, z0), (x+R.uniform(-.025, .025), y+R.uniform(-.025, .025), z1), r*1.08, r*.94, wob=.12, seg=3)
    with tint(mb, CL_WOOD2): lathe(mb, [(r*1.04, z1-.03, .8), (r*1.16, z1+.01, 1.1), (r*.9, z1+.07, 1.15), (0, z1+.09, 1)], WOODS[0], c=(x, y, 0), n=L3(10, 7, 5))
    if rope: cl_wrap(mb, x, y, z1-.16, r*1.14, 4)


def cl_rail(mb, R, pts, s=.14):
    """Corda tesa e panciuta fra le teste dei pali."""
    for a, b in zip(pts, pts[1:]): cord(mb, sag(a, b, s), .028)


def cl_ring(mb, R, c, r=.15, t=.028):
    """Anello di ferro nel piano XZ, con la staffa che entra nel palo."""
    c = Vector(c); n, m = L3(18, 10, 6), L3(7, 5, 3); vs, fs = [], []
    for i in range(n):
        a = 2*math.pi*i/n; d = Vector((math.cos(a), 0, math.sin(a)))
        for k in range(m): q = 2*math.pi*k/m; vs.append(c+d*(r+math.cos(q)*t)+Vector((0, math.sin(q)*t, 0)))
    for i in range(n):
        for k in range(m): fs.append((i*m+k, i*m+(k+1) % m, ((i+1) % n)*m+(k+1) % m, ((i+1) % n)*m+k))
    with tint(mb, '#5A5456'): mb.add(vs, fs, [uv(IRON, .3+.4*(i % m)/m, .5) for i in range(len(vs))], [1.]*len(vs))
    with tint(mb, '#4A4446'): plank(mb, R, (c.x, c.y+.02, c.z+r+.01), (.07, .09, .06))


def cl_net(mb, R, x, y, z, col, w=.34, h=1.25, rz=0):
    """Rete appesa a un piolo: collo legato, sacco a pieghe a maglie a rombi, fondo pesante e storto (la faccia a vista guarda il -Y locale)."""
    sd = R.uniform(0, 6); skew = R.uniform(-.09, .09)
    with put(mb, x, y, z, rz):
        with tint(mb, CL_WOOD2): log(mb, R, (0, .10, .05), (0, -.17, .09), .035, .028, wob=.1, seg=1)
        def f(u, v, k_=1., dy=0.):
            k = (.10+.90*min(1, v*1.15)**1.5*(1 if v < .78 else 1-((v-.78)/.22)**2*.68))*k_; q = 2*u-1
            return Vector((q*w*k+skew*v*v+.035*math.sin(v*5+sd)*v, dy-.05-.16*k*(1-q*q)-.055*math.sin(u*16+sd)*v, .04-h*v*(1-.20*q*q*v)+.035*math.sin(u*11+sd)*v))
        for k_, dy, n, sl in ((1., 0., L3(8, 5, 3), .75), (.66, .03, L3(4, 3, 0), 1.1)):
            for i in range(n):
                for sg in (-1, 1):
                    m = L3(8, 5, 2); cl_tube(mb, [f(tri_wave(2*(i+.5)/n+sg*sl*t/m), t/m, k_, dy) for t in range(m+1)], .012*L3(1, 1.7, 3), col, 3)
        for u in (0, 1): cl_tube(mb, [f(u, t/6) for t in range(7)], .018, col)
        cl_tube(mb, [f(t/6, 1) for t in range(7)], .018, col)
        cord(mb, [Vector((-.05, -.12, .12)), f(.5, .02)+Vector((0, -.04, 0)), Vector((.05, -.12, .12))], .022, col)
        cl_wrap(mb, 0, -.10, -h*.08, .055, 3)


def cl_palisade(mb, R, a, b, h0, h1, k):
    """Parete di pali accostati, di altezze diverse, con due traverse legate."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    for i in range(k):
        t = i/(k-1); p = a.lerp(b, t); h = lerp(h0, h1, t)+R.uniform(-.14, .14); r = R.uniform(.095, .122)
        with tint(mb, R.choice((CL_WOOD, CL_WOOD, CL_WOOD2, '#9A744E'))):
            log(mb, R, (p.x, p.y, -.6), (p.x+R.uniform(-.03, .03), p.y+R.uniform(-.02, .02), h), r, r*.9, wob=.13, seg=3, ends=(0, 1))
    d = (b-a).normalized(); n = Vector((d.y, -d.x, 0))
    for z in (.62, min(h0, h1)-.28):
        with tint(mb, CL_WOOD2): log(mb, R, a+n*.13+Vector((0, 0, z)), b+n*.13+Vector((0, 0, z+R.uniform(-.05, .05))), .06, .055, wob=.12)
        for t in (.06, .94): p = a.lerp(b, t)+n*.13; cl_wrap(mb, p.x, p.y, z, .085, 3)


def cl_barrel(mb, R, x, y, z, r=.29, h=.74, rz=0):
    with put(mb, x, y, z, rz):
        barrel(mb, R, r, h)
        with tint(mb, CL_WOOD2): lathe(mb, [(r*.73, h*.90, .9), (0, h*.91, 1)], WOODS[1], n=L3(12, 8, 6))


def cl_rock(mb, R, x, y, z, s, moss=True):
    with tint(mb, R.choice(('#6E6E72', '#62656A', '#7A766E'))): boulder(mb, R, (x, y, z), s, .30)
    if moss and C.lod < 2: [blade(mb, R, (x+R.gauss(0, s[0]*.2), y+R.gauss(0, s[1]*.2), z+s[2]*.82), R.uniform(.08, .2), .03, R.uniform(.4, .9), R.uniform(0, 6.28), R.choice((0, 1)), .6) for _ in range(L3(18, 8, 0))]


def coast_far_landing(R):
    """Approdo: pedana di lastre, pali con corde e anello, scalini nell'acqua, parete di pali con reti, gronda con lanterna, barili e ceste."""
    mb = MB(); F = CL_F; x0, x1, y0, y1 = -2.6, 2.5, -1.35, 1.75; sx0, sx1 = .35, 1.85; zb = -.65
    # pedana
    with tint(mb, '#6E6A52'): quad(mb, [(x0, y0, F-.055), (x1, y0, F-.055), (x1, y1, F-.055), (x0, y1, F-.055)], S_PAINT[2], .75)
    cl_flag(mb, R, x0, x1, y0, y1, F)
    cl_face(mb, R, 0, y0+.03, 0, sx0-.02, sx1+.02, zb, F-.07)
    cl_face(mb, R, 0, y0+.02, 0, x0, sx0, zb, F-.04); cl_face(mb, R, 0, y0+.02, 0, sx1, x1, zb, F-.04)
    cl_face(mb, R, x0+.02, 0, -90, -y1, -y0, zb, F-.04); cl_face(mb, R, x1-.02, 0, 90, y0, y1, zb, F-.04); cl_face(mb, R, 0, y1-.02, 180, -x1, -x0, zb, F-.04)
    # scalini di pietra nell'acqua
    for i in range(4):
        z = F-.16*(i+1); a, b = y0-.34*(i+1), y0-.34*i; w = .05*i
        cl_flag(mb, R, sx0-w, sx1+w, a-.04, b, z, row=(.36, .40), wd=(.4, .8))
        cl_face(mb, R, 0, a+.02, 0, sx0-w, sx1+w, zb, z-.05)
        for x, rz, u, v in ((sx0-w+.02, -90, -b, -a), (sx1+w-.02, 90, a, b)): cl_face(mb, R, x, 0, rz, u, v, zb, z-.05)
    for x, y, z, s in ((.12, -1.62, zb, (.55, .5, .85)), (.0, -2.25, zb, (.6, .65, .55)), (2.14, -1.66, zb, (.58, .55, .9)), (2.22, -2.3, zb, (.48, .5, .55)),
                       (-2.55, -1.3, zb, (.75, .7, .85)), (2.55, -.9, zb, (.6, .9, .8)), (-1.0, -1.5, zb, (.8, .45, .6))):
        cl_rock(mb, R, x, y, z, s)
    # angolo di roccia a destra in fondo, al posto della parete di grotta
    for x, y, z, s in ((2.05, 1.55, F-.2, (.95, .8, 1.15)), (2.45, .95, F-.2, (.6, .65, .7)), (1.5, 1.72, F-.15, (.65, .55, .7)), (2.3, 1.82, F+.4, (.75, .6, 1.25)), (2.6, 1.5, zb, (.8, 1.0, 1.2))):
        cl_rock(mb, R, x, y, z, s)
    # pali sul bordo con le corde: ormeggio con l'anello, ringhiera, corrimano della scala
    cl_post(mb, R, .18, -1.18, -.5, F+1.12, .13); cl_wrap(mb, .18, -1.18, F+.55, .148, 5)
    cl_ring(mb, R, (.18, -1.345, F+.62), .15, .028)
    for x, y in ((-2.42, -1.18), (-1.18, -1.22), (2.3, -1.15), (2.33, .1)): cl_post(mb, R, x, y, -.3, F+.86)
    for x in (sx0-.12, sx1+.14): cl_post(mb, R, x, -2.55, zb, F+.38, .082)
    T = F+.76
    cl_rail(mb, R, [(-2.42, -1.18, T), (-1.18, -1.22, T), (.18, -1.18, F+.92)]); cl_rail(mb, R, [(.23, -1.22, F+.82), (sx0-.12, -2.55, F+.30)], .16)
    cl_rail(mb, R, [(2.33, .1, T), (2.3, -1.15, T), (sx1+.14, -2.55, F+.30)], .13)
    cord(mb, [Vector((.20, -1.36, F+.49)), Vector((.30, -1.55, F+.18)), Vector((.42, -1.50, F+.02)), Vector((.62, -1.30, F-.10))], .028)
    rope_coil(mb, R, -.28, -.82, F+.01, .23, 2)
    # parapetto di pali contro la risacca, alto al petto: dal pontile si vede la pedana, non un muro
    cl_palisade(mb, R, (-2.45, 1.64), (1.12, 1.66), 1.68, 1.46, 17); cl_palisade(mb, R, (-2.5, -.15), (-2.5, 1.5), 1.34, 1.66, 8)
    with tint(mb, CL_WOOD2): log(mb, R, (-2.5, 1.44, 2.10), (-.42, 1.44, 2.12), .058, .052, wob=.1)      # traversa delle reti fra i montanti della gronda
    # gronda di assi sull'angolo, con la lanterna
    for x in (-2.36, -.55):
        with tint(mb, CL_WOOD2):
            log(mb, R, (x, 1.52, F), (x, 1.52, 2.62), .10, .09, wob=.1); log(mb, R, (x, 1.66, 2.58), (x, .86, 2.36), .075, .065, wob=.1)
            log(mb, R, (x, 1.48, 1.92), (x, 1.05, 2.36), .05, .045, wob=.1, seg=2)
        cl_wrap(mb, x, 1.52, 2.28, .115, 3)
    with tint(mb, CL_WOOD2): log(mb, R, (-2.62, .92, 2.34), (-.3, .92, 2.36), .065, wob=.1)
    sl = math.degrees(math.atan2(.30, .95))
    with put(mb, 0, .82, 2.42, 0, sl):
        for row in range(3):
            x = -2.72
            while x < -.28:
                w = R.uniform(.2, .34)
                with tint(mb, R.choice(('#5F5A5E', '#6A6266', '#55525A', '#6E5A4A'))): plank(mb, R, (x+w/2, .17+row*.31+R.uniform(-.025, .025), .035*(2-row)*.6), (w-.015, .40, .045), long=1)
                x += w
    lantern(mb, R, -.62, .90, 1.95)
    # reti ocra e verde sulla parete
    cl_net(mb, R, -1.82, 1.46, 1.98, CL_OCRA, .36, 1.35); cl_net(mb, R, -1.12, 1.46, 2.06, CL_GREEN, .32, 1.45)
    cl_net(mb, R, .12, 1.46, 1.42, CL_GREEN, .34, .78); cl_net(mb, R, .78, 1.46, 1.36, CL_OCRA, .30, .72)
    cl_net(mb, R, -.42, 1.82, 1.44, CL_OCRA, .36, 1.05, 180); cl_net(mb, R, -1.72, 1.80, 1.50, CL_GREEN, .32, .95, 180)   # il lato verso il pontile
    cl_net(mb, R, -2.29, .55, 1.34, CL_OCRA, .28, .72, 90)
    # barili, ceste, cassa
    cl_barrel(mb, R, -2.12, -.02, F, .29, .76); cl_barrel(mb, R, -2.08, .66, F, .26, .66, 40); cl_barrel(mb, R, -.45, 1.22, F, .25, .66, 15)
    coast_basket(mb, R, -1.55, .08, F, .30, .30)
    with put(mb, -1.55, .08, F+.19): rope_coil(mb, R, 0, 0, 0, .20, 2)
    coast_basket(mb, R, -1.6, 1.05, F, .28, .42, 'weed'); coast_basket(mb, R, .55, 1.25, F, .25, .24); 
    with put(mb, .55, 1.25, F+.15): rope_coil(mb, R, 0, 0, 0, .16, 2)
    with put(mb, 1.12, 1.02, F, -14): crate(mb, R, .5, .36)
    rope_coil(mb, R, 1.12, 1.02, F+.23, .17, 2)
    with tint(mb, CL_WOOD): log(mb, R, (-.95, 1.5, F), (-.72, 1.38, F+1.75), .028, .025, wob=.04); plank(mb, R, (-.96, 1.51, F+.14), (.13, .03, .34), long=2)
    # erba fra le lastre, fiorellini bianchi e muschio al piede delle pietre
    tufts(mb, R, [(-2.35, -.65), (-2.3, 1.3), (-.9, 1.45), (1.45, 1.35), (1.85, .85), (2.3, .45), (-.55, -1.25), (2.15, -.7), (-1.9, -1.25)], .7)
    flowers(mb, R, [(1.75, .7), (-.75, -1.18), (2.2, -.55)], '#F4F0DA')
    boxes = [((x0, y0, zb), (x1, y1, F)), ((sx0, y0-1.36, zb), (sx1, y0, F), -.24, F),
             ((-2.62, 1.52, F), (1.25, 1.8, 1.7)), ((-2.65, -.25, F), (-2.38, 1.52, 1.6)), ((-2.42, -.32, F), (-1.82, .95, 1.15)), ((-1.88, -.24, F), (-1.24, .4, .85)),
             ((-1.9, .8, F), (-1.3, 1.45, .9)), ((-.72, .95, F), (.82, 1.5, 1.05)), ((.85, .75, F), (1.4, 1.3, .9)), ((1.4, .65, F), (2.7, 2.1, 1.6)),
             ((.04, -1.33, F), (.32, -1.04, 1.5)), ((x0, -1.3, F), (.1, -1.1, 1.2)), ((2.2, -1.25, F), (2.45, .2, 1.2))]
    return mb, boxes


FARSHORE_CORNER_LANDING = {"coast_far_landing": coast_far_landing}
