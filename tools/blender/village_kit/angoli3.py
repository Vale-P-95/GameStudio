# ---------- Scrivenhold, angoli di strada (tavola dettagli 3, piu' torchio e carrello dei libri dalla tavola 2): sei scenette da marciapiede.
# Ognuna sta in 2,5 x 1,5 m. Fronte verso -Y, origine a terra al centro, metri.
ANG_BOOKS = ('#8A2F28', '#2E4A78', '#4C6A45', '#7A4A2C', '#A03A2E', '#35548E')
ANG_BLUE, ANG_CREAM, ANG_BRASS, ANG_DCLOTH = '#2E4470', '#E4D8BC', '#C9A050', '#4A4650'

def ang_books(mb, R, x0, x1, y0, y1, z, hmax=.26):
    """Fila di libri in piedi, dorsi verso -Y, appoggiati a quota z."""
    x = x0
    while x < x1-.04:
        w = min(x1-x, R.uniform(.04, .075)*L3(1, 1.6, 4)); h = hmax*R.uniform(.72, 1.); d = R.uniform(0, .03)
        with tint(mb, R.choice(ANG_BOOKS)): cut_box(mb, x+.003, x+w-.003, y0+d, y1, z+h, h, 1., .008)
        if C.lod == 0:
            with tint(mb, ANG_BRASS): cut_box(mb, x+.006, x+w-.006, y0+d-.006, y0+d, z+h*.8, .018, 1., .002)
        x += w

def ang_pile(mb, R, x, y, z, n=3, w=.3, d=.22):
    """Libri coricati uno sull'altro."""
    for i in range(n):
        with put(mb, x, y, z+.058*i, R.uniform(-14, 14)):
            with tint(mb, R.choice(ANG_BOOKS)): cut_box(mb, -w/2, w/2, -d/2, d/2, .056, .052, 1., .008)
            with tint(mb, ANG_CREAM): cut_box(mb, -w/2+.012, w/2+.004, -d/2-.003, d/2-.012, .046, .032, 1., .002)

def ang_flame(mb, x, y, z, s):
    """Fiamma dorata piatta sul piano rivolto verso -Y."""
    P_ = [(0, -.5), (.32, -.25), (.30, .08), (.12, .02), (.16, .30), (0, .60), (-.10, .24), (-.30, .08), (-.32, -.25)]
    with tint(mb, '#E0A848'): mb.add([(x+a*s, y, z+b*s) for a, b in P_], [tuple(range(len(P_)))], [uv(PLASTER, .5+a*.2, .5+b*.2) for a, b in P_], [1.1]*len(P_), smooth=False)

def ang_banner(mb, R, x, y, z, w=.36, h=.85):
    """Stendardo rosso a coda, appeso a un'asta orizzontale lungo X a quota z."""
    with tint(mb, KIRON): rod(mb, R, (x-w/2-.05, y, z), (x+w/2+.05, y, z), .016)
    f = lambda u, v: Vector((x-w/2+w*u, y+.025*math.sin(u*7+v*3)*(1-v), z-h*(1-v)-(.12*(1-abs(2*u-1)) if v < .001 else 0)))
    for s_ in (-1, 1):
        with tint(mb, AWAX): sheet(mb, lambda u, v: f(u, v)+Vector((0, .006*s_, 0)), L3(8, 4, 2), L3(6, 3, 1), PLASTER, lambda u, v: .80+.20*math.sin(u*8+v*3), flip=s_ > 0)
    ang_flame(mb, x, y-.045, z-h*.45, w*.62)

def ang_throw(mb, R, x0, x1, path, col, stripe=None):
    """Coperta buttata: path = punti (y, z) che il panno segue, largo da x0 a x1."""
    n = len(path)-1; sd = R.uniform(0, 9)
    def f(u, v):
        t = min(v*n, n-1e-4); i = int(t); k = t-i; (ya, za), (yb, zb) = path[i], path[i+1]; q = .014*math.sin(u*19+sd)*(.4+v)
        return Vector((lerp(x0, x1, u)+.03*math.sin(v*6+sd), lerp(ya, yb, k)-q, lerp(za, zb, k)+q*.5+.008))
    for s_ in (0, 1):
        with tint(mb, col): sheet(mb, lambda u, v: f(u, v)+Vector((0, 0, .008*s_)), L3(12, 6, 3), n*L3(3, 2, 1), PLASTER, lambda u, v: .78+.24*math.sin(u*19+sd), flip=bool(s_))
    if stripe and C.lod < 2:
        with tint(mb, stripe):
            for u in (.18, .82): [rod(mb, R, f(u, j/(n*3))+Vector((0, -.006, .012)), f(u, (j+1)/(n*3))+Vector((0, -.006, .012)), .010) for j in range(n*3)]

def ang_coil(mb, x, y, z, r=.17, turns=3):
    """Corda arrotolata a terra."""
    for k in range(L3(turns, 2, 1)):
        q = r-.018*k; cord(mb, [Vector((x+q*math.cos(a), y+q*math.sin(a), z+.028+.042*k)) for a in (2*math.pi*i/L3(16, 10, 6) for i in range(L3(16, 10, 6)+1))], .026, ROPE)

def ang_wheel(mb, R, r, t):
    """Ruota o puleggia leggera nel piano XZ: cerchione tornito, razze e mozzo."""
    with put(mb, 0, 0, 0, 0, 90): lathe(mb, [(r*.72, -t/2, .8), (r, -t/2, 1.05), (r, t/2, .9), (r*.72, t/2, .8), (r*.72, -t/2, .6)], WOODS[1], n=L3(14, 9, 6)); lathe(mb, [(0, -t*.8, .8), (r*.22, -t*.7, 1.1), (r*.22, t*.7, 1), (0, t*.8, .7)], IRON, n=L3(8, 6, 4))
    for i in range(L3(6, 6, 3)): a = 2*math.pi*i/L3(6, 6, 3); rod(mb, R, (0, 0, 0), (r*.76*math.cos(a), 0, r*.76*math.sin(a)), r*.09)

def ang_lamp(mb, R, x, y, z, s=1.):
    """Lanterna posata."""
    with put(mb, x, y, z, s=s): lantern_box(mb, R, .065, .09, .18)

def ang_pot(mb, R, x, y, z, r=.13):
    with tint(mb, '#9A6A48'): lathe(mb, [(0, 0, .7), (r*.7, 0, .8), (r, r*1.5, 1.05), (r*1.12, r*1.6, .9), (r*.85, r*1.62, .5), (0, r*1.5, .4)], PLASTER, c=(x, y, z), n=L3(12, 8, 6))
    for i in range(L3(34, 16, 5)):
        a = R.uniform(0, 6.28); q = R.uniform(0, r*1.1)
        ivy_leaf(mb, R, (x+q*math.cos(a), y+q*math.sin(a), z+r*1.7+R.uniform(0, r*1.3)), (math.cos(a)*.6, math.sin(a)*.6-.4, .7), R.uniform(.07, .12), R.choice(IVY), back=True)

def ang_reading(R):
    """Angolo di lettura (tavola 3, riquadro 1): finestra ad arco accesa, scaffale, panca col materasso blu, coperta rossa, libro aperto, lampada, gronda d'ardesia."""
    mb = MB()
    with put(mb, 0, .34, 0):
        lwall(mb, -1.2, 1.2, 0, 2.45, [(.36, .60, [(.70, 1.55)])])
        lopening(mb, R, .36, .60, .70, 1.55, True, .24, .16, True, False)
    lface(mb, [(1.2, .66, 0), (-1.2, .66, 0), (-1.2, .66, 2.45), (1.2, .66, 2.45)], .85)
    lface(mb, [(-1.2, .66, 0), (-1.2, .34, 0), (-1.2, .34, 2.45), (-1.2, .66, 2.45)], .92, 'yz'); lface(mb, [(1.2, .34, 0), (1.2, .66, 0), (1.2, .66, 2.45), (1.2, .34, 2.45)], .92, 'yz')
    lbox(mb, -1.24, 1.24, .28, .68, 2.45, 2.58, 1.12)
    # scaffale
    with tint(mb, KWOOD2):
        for x in (-1.12, -.42): cut_box(mb, x-.035, x+.035, .09, .34, 2.02, 1.92, 1.)
        for z in (.14, .60, 1.06, 1.52, 2.02): cut_box(mb, -1.16, -.38, .07, .34, z, .05, 1.)
        cut_box(mb, -1.11, -.43, .31, .34, 2.0, 1.9, .5)
    lbox(mb, -1.18, -.36, .05, .34, 0, .10, 1.05)
    for z in (.14, .60, 1.06): ang_books(mb, R, -1.08, -.46 if z != 1.06 else -.72, .12, .30, z, .32)
    for i in range(3): scroll(mb, R, -.60+.05*i, .18, 1.06+.075*(i % 2), .26, .042, 90)
    for x in (-.95, -.62):
        with tint(mb, ANG_BRASS): lathe(mb, [(0, 0, .7), (.08, .02, .9), (.11, .12, 1.1), (.05, .22, .9), (.065, .27, 1.1), (0, .28, 1)], PLASTER, c=(x, .2, 1.52), n=L3(12, 8, 5))
    # panca e materasso
    lbox(mb, -.34, 1.16, -.34, .34, 0, .34, 1.02); lbox(mb, -.37, 1.18, -.38, .34, .34, .42, 1.14)
    with tint(mb, ANG_BLUE): cut_box(mb, -.32, 1.14, -.34, .33, .56, .14, 1., .05)
    with tint(mb, AWAX):
        for z in (.445, .535): rod(mb, R, (-.30, -.343, z), (1.12, -.343, z), .009)
    ang_throw(mb, R, -.20, .28, [(.22, .57), (-.30, .57), (-.37, .54), (-.40, .40), (-.43, .10)], AWAX, ANG_BRASS)
    # vassoio tondo, libro aperto, tazza
    with tint(mb, KWOOD): lathe(mb, [(0, .56, .7), (.25, .56, .8), (.27, .61, 1.1), (.23, .615, .8), (0, .612, .9)], PLASTER, c=(.50, -.04, 0), n=L3(20, 12, 8))
    with put(mb, .50, -.05, .66, -8, -90): open_book(mb, R, 0, 0, .19)
    with tint(mb, ANG_CREAM): lathe(mb, [(0, .575, .8), (.075, .575, 1), (.078, .585, 1), (.03, .59, .8), (.045, .68, 1.1), (.036, .682, .5), (0, .66, .4)], PLASTER, c=(.87, -.14, 0), n=L3(12, 8, 6))
    # lampada d'ottone
    with tint(mb, ANG_BRASS):
        lathe(mb, [(0, .56, .7), (.085, .56, .9), (.07, .60, 1.1), (.018, .62, 1), (.016, .94, 1), (0, .95, 1)], PLASTER, c=(.98, .14, 0), n=L3(12, 8, 5))
        lathe(mb, [(.15, .86, .8), (.11, .96, 1.15), (.035, 1.01, 1), (0, 1.02, 1)], PLASTER, c=(.98, .14, 0), n=L3(16, 10, 6))
    with tint(mb, '#FFC45C'), fired(True): lathe(mb, [(0, .84, 1), (.125, .87, 1.1)], FIRE, c=(.98, .14, 0), n=L3(12, 8, 6))
    ang_pot(mb, R, -.20, .20, .56, .075); ang_pot(mb, R, -.98, -.45, 0, .13); ang_pile(mb, R, -.55, -.35, 0, 4)
    # gronda d'ardesia su due mensole, lanterna appesa
    with tint(mb, KWOOD2):
        for x in (-1.1, 1.1): log(mb, R, (x, .36, 2.05), (x, -.40, 2.52), .055, wob=.04, seg=1); log(mb, R, (x, .36, 2.52), (x, -.50, 2.52), .06, wob=.04, seg=1)
        log(mb, R, (-1.16, -.45, 2.56), (1.16, -.45, 2.56), .055, wob=.03)
    roof_face(mb, R, lambda u, v: Vector((lerp(-1.08, 1.08, u), lerp(-.56, .50, v), 2.58+.48*v-.05*math.sin(math.pi*v))), 'slate', AROOF, su=.30, sv=.24, T=.07, curved=1)
    lface(mb, [(-1.07, .50, 2.58), (-1.07, .30, 2.58), (-1.07, .50, 3.02)], .9, 'yz'); lface(mb, [(1.07, .30, 2.58), (1.07, .50, 2.58), (1.07, .50, 3.02)], .9, 'yz'); lface(mb, [(1.07, .50, 2.58), (-1.07, .50, 2.58), (-1.07, .50, 3.02), (1.07, .50, 3.02)], .85)
    lantern(mb, R, -.12, -.36, 2.18)
    ivy(mb, R, lambda u, v: (Vector((1.02+.13*u+.03*math.sin(v*11), .31, .55+1.75*v)), (0, -1, .1)), 30, .085)
    hidden_tuft(mb, R, .5, -.55)
    return mb, [((-1.2, .05, 0), (1.2, .68, 2.6)), ((-.37, -.40, 0), (1.18, .05, .58))]

def ang_hoist(R):
    """Paranco da strada (tavola 3, riquadro 2): ritto con braccio e saetta, carrucole, cassa di libri e rotoli appesa a quattro funi, bitta con la corda, bauli coperti."""
    mb = MB(); px, py = .92, .30
    lbox(mb, px-.30, px+.30, py-.30, py+.30, 0, .18, 1.0); lbox(mb, px-.22, px+.22, py-.22, py+.22, .18, .40, 1.12)
    with tint(mb, KWOOD2):
        log(mb, R, (px, py, .35), (px, py, 3.25), .11, .095, wob=.04)
        log(mb, R, (px+.22, py, 3.12), (-.72, -.12, 3.12), .085, .07, wob=.03)
        log(mb, R, (px, py, 2.30), (.20, .10, 3.06), .06, wob=.04)
    with tint(mb, KIRON):
        for z in (.55, 1.5, 3.12): cut_box(mb, px-.12, px+.12, py-.12, py+.12, z+.06, .12, 1., .012)
    tx, ty = -.55, -.08
    with tint(mb, KIRON): rod(mb, R, (tx, ty, 3.12), (tx, ty, 2.86), .018)
    with put(mb, tx, ty, 2.78), tint(mb, KWOOD): ang_wheel(mb, R, .12, .07)
    with put(mb, tx, ty, 2.34), tint(mb, KWOOD): ang_wheel(mb, R, .09, .06)
    cord(mb, [Vector((tx-.12, ty, 2.78)), Vector((tx-.09, ty, 2.34))], .016, ROPE); cord(mb, [Vector((tx+.12, ty, 2.78)), Vector((px-.11, py-.1, 1.15))], .018, ROPE)
    cz, s, h = .92, .72, .42
    with tint(mb, KIRON): rod(mb, R, (tx, ty, 2.26), (tx, ty, 2.02), .024)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): cord(mb, [Vector((tx, ty, 2.02)), Vector((tx+a*s*.47, ty+b*s*.47, cz+h)), Vector((tx+a*s*.52, ty+b*s*.52, cz))], .017, ROPE)
    crate_205(mb, R, tx, ty, cz, s, h, 0, open_=True)
    ang_pile(mb, R, tx-.14, ty-.08, cz+h*.55, 4, .30, .24)
    for i in range(4): scroll(mb, R, tx+.05+.085*i, ty+.04, cz+h*.55+.06*(i % 2), .50, .045, 90+R.uniform(-12, 12))
    with tint(mb, KWOOD2): lathe(mb, [(.14, 0, .7), (.13, .07, 1.1), (.09, .10, .8), (.095, .44, 1), (.14, .49, 1.15), (.10, .57, 1), (0, .59, .9)], PLASTER, c=(-.95, -.45, 0), n=L3(12, 8, 6))
    cord(mb, [Vector((-.95+.11*math.cos(a), -.45+.11*math.sin(a), .25+.005*a)) for a in (i*math.pi/5 for i in range(21))], .022, ROPE)
    ang_coil(mb, -.60, -.50, 0, .17)
    chest_205(mb, R, .72, -.35, 0, .66, .42, .34, -8); ang_pile(mb, R, .34, -.55, 0, 3)
    ang_throw(mb, R, .50, .95, [(-.20, .49), (-.36, .50), (-.54, .40), (-.62, .10)], '#8A4A34', '#C9A050')
    for i, (a, l) in enumerate(((-16, 1.0), (-10, .85))):
        with put(mb, 1.14+.02*i, -.05-.16*i, .02, 0, 0, a):
            with tint(mb, KPAPER): lathe(mb, [(.055, 0, .8), (.055, l, 1.05), (.028, l+.005, .6), (0, l, .6)], PLASTER, n=L3(10, 7, 5))
    ang_banner(mb, R, px, py-.17, 2.15, .34, .80)
    with tint(mb, KIRON): rod(mb, R, (px, py, 2.62), (px-.02, py-.40, 2.66), .016)
    lantern(mb, R, px-.02, py-.40, 2.40)
    hidden_tuft(mb, R, py, -.55)
    return mb, [((px-.30, py-.30, 0), (px+.30, py+.30, 3.2)), ((.30, -.70, 0), (1.12, -.14, .55)), ((-1.10, -.66, 0), (-.42, -.30, .58)), ((tx-.38, ty-.38, cz), (tx+.38, ty+.38, cz+h+.2))]

def ang_brazier(R):
    """Braciere di ronda (tavola 3, riquadro 3): merlatura, braciere sul plinto col cappello di ferro, panca col mantello, stendardo, barile con le aste."""
    mb = MB()
    lbox(mb, -1.20, 1.20, .38, .68, 0, .80, 1.0); lbox(mb, -1.24, 1.24, .34, .72, .80, .92, 1.14)
    for x in (-1.02, -.34, .34, 1.02): lbox(mb, x-.18, x+.18, .38, .68, .92, 1.26, 1.04); lbox(mb, x-.21, x+.21, .35, .71, 1.26, 1.36, 1.18)
    bx, by = -.38, -.14
    lbox(mb, bx-.40, bx+.40, by-.40, by+.40, 0, .14, .95); lbox(mb, bx-.30, bx+.30, by-.30, by+.30, .14, .36, 1.08); lbox(mb, bx-.34, bx+.34, by-.34, by+.34, .36, .44, 1.18)
    with tint(mb, KIRON):
        lathe(mb, [(.12, .44, .7), (.09, .50, 1), (.07, .60, .8), (.20, .66, 1), (.36, .80, 1.1), (.38, .86, .9), (.32, .85, .5), (.20, .76, .4), (0, .74, .4)], IRON, c=(bx, by, 0), n=L3(18, 10, 7))
        for q in range(4):
            a = math.pi/4+math.pi/2*q; rod(mb, R, (bx+.35*math.cos(a), by+.35*math.sin(a), .84), (bx+.27*math.cos(a), by+.27*math.sin(a), 1.55), .018)
        lathe(mb, [(.42, 1.50, .7), (.40, 1.56, 1.1), (.13, 1.86, .9), (.06, 1.90, 1), (.08, 1.96, 1.1), (0, 2.02, 1)], IRON, c=(bx, by, 0), n=L3(16, 9, 6), inner=True)
    embers(mb, R, bx, by, .78, .52, .52, 26, .46)
    # panca e mantello
    with tint(mb, KWOOD):
        for i, y in enumerate((-.46, -.31)): plank(mb, R, (.66, y, .46), (.94, .14, .07), long=0)
        for x in (.28, 1.04): plank(mb, R, (x, -.385, .215), (.09, .27, .43), long=2)
        plank(mb, R, (.66, -.385, .18), (.76, .05, .09), long=0)
    ang_throw(mb, R, .48, .88, [(-.24, .50), (-.45, .51), (-.55, .47), (-.57, .20), (-.60, .04)], ANG_DCLOTH)
    # barile con le aste e corda
    with put(mb, .90, .10, 0): barrel(mb, R, .22, .58)
    with tint(mb, KWOOD2):
        for dx, dy, ex in ((-.07, -.03, -.20), (.05, .02, .14), (.0, .07, -.02)):
            top = Vector((.90+dx+ex, .10+dy, 1.42)); log(mb, R, (.90+dx, .10+dy, .35), top, .022, wob=.04, seg=1)
            with tint(mb, KIRON): lathe(mb, [(.03, -.02, 1), (.042, .05, 1.1), (0, .20, 1)], IRON, c=tuple(top), n=L3(8, 6, 4))
    ang_coil(mb, 1.04, -.58, 0, .14, 2)
    with tint(mb, KIRON): rod(mb, R, (-1.17, .30, 0), (-1.17, .30, 2.30), .028)
    with tint(mb, ANG_BRASS): lathe(mb, [(0, 2.28, 1), (.05, 2.33, 1.1), (0, 2.42, 1)], PLASTER, c=(-1.17, .30, 0), n=8)
    ang_banner(mb, R, -.95, .28, 2.22, .38, .95)
    with tint(mb, KIRON): rod(mb, R, (-.97, .30, 2.22), (-1.17, .30, 2.22), .016); rod(mb, R, (.34, .36, 1.10), (.34, .22, 1.12), .016)
    ang_lamp(mb, R, .34, .21, .80, 1.0)
    hidden_tuft(mb, R, .53, -.55)
    return mb, [((-1.24, .34, 0), (1.24, .72, 1.36)), ((bx-.40, by-.40, 0), (bx+.40, by+.40, .95)), ((.19, -.54, 0), (1.14, -.22, .50)), ((.66, -.12, 0), (1.14, .34, .62))]

def ang_laundry(R):
    """Bucato sulla banchina (tavola 3, riquadro 4): due pali col filo e i panni, cordolo di calcare con anello d'ormeggio, cippo con lanterna, risme e botticella con la pianta."""
    mb = MB()
    lbox(mb, -1.22, 1.22, -.66, -.40, 0, .16, 1.06); lbox(mb, -1.24, 1.24, -.69, -.38, .16, .23, 1.16)
    with tint(mb, KWOOD2):
        for x in (-1.14, 1.14):
            log(mb, R, (x, .40, -.05), (x, .40, 2.35), .065, .05, wob=.05)
            log(mb, R, (x, .40, 2.27), (x, .16, 2.27), .032, wob=.05, seg=1)
    for x in (-1.14, 1.14): lbox(mb, x-.11, x+.11, .29, .51, 0, .14, 1.08)
    pts = [Vector((lerp(-1.14, 1.14, i/16), .38, 2.26-.13*math.sin(math.pi*i/16))) for i in range(17)]
    cord(mb, pts, .011, ROPE)
    for x, w, h, col in ((-.70, .44, .80, ANG_CREAM), (-.16, .46, .98, '#D9D2C0'), (.33, .34, .66, ANG_CREAM), (.76, .38, .84, '#CFC3A8')):
        z = 2.26-.13*math.sin(math.pi*(x+1.14)/2.28)
        with put(mb, x, .38, z-.005): cloth(mb, R, w, h, col, .06)
        if C.lod == 0:
            with tint(mb, KWOOD):
                for sg in (-1, 1): cut_box(mb, x+sg*w*.38-.015, x+sg*w*.38+.015, .35, .41, z+.045, .085, 1., .004)
    # cippo di pietra con la lanterna e anello di ferro
    lbox(mb, -1.16, -.88, -.34, -.06, 0, .66, 1.05); lbox(mb, -1.20, -.84, -.38, -.02, .66, .76, 1.18)
    ang_lamp(mb, R, -1.02, -.20, .76, 1.15)
    with tint(mb, KIRON):
        for x in (-.35, .62): cord(mb, [Vector((x+.085*math.cos(a), -.685-.012, .085+.085*math.sin(a))) for a in (2*math.pi*i/12 for i in range(13))], .018, KIRON); rod(mb, R, (x, -.66, .185), (x, -.71, .175), .018)
    cord(mb, [Vector(p) for p in ((-.35, -.70, .02), (-.30, -.71, .18), (-.20, -.60, .25), (-.05, -.42, .24), (.08, -.28, .04))], .022, ROPE)
    ang_coil(mb, .10, -.18, 0, .16)
    bale(mb, R, .58, -.14, 0, .46, .36, .22, 8); bale(mb, R, .59, -.13, .25, .40, .32, .19, -10); scroll(mb, R, .58, -.13, .47, .36, .05, 20)
    with put(mb, 1.00, -.14, 0): barrel(mb, R, .19, .40)
    ang_pot(mb, R, 1.00, -.14, .38, .12)
    with put(mb, -.55, .08, 0): crate_205(mb, R, 0, 0, 0, .42, .32, 6, open_=True)
    with tint(mb, ANG_CREAM): boulder(mb, R, (-.55, .08, .12), (.34, .30, .22), .05)
    hidden_tuft(mb, R, -.2, -.55)
    return mb, [((-1.24, -.69, 0), (1.24, -.38, .23)), ((-1.20, -.38, 0), (-.84, -.02, .76)), ((-1.21, .29, 0), (-1.07, .51, 2.3)), ((1.07, .29, 0), (1.21, .51, 2.3)), ((.34, -.32, 0), (1.20, .05, .52))]

def ang_press(R):
    """Torchio a vite da legatore (tavola 2, in alto a sinistra) sul banco di calcare, con lo stendardino, i telai della carta e le risme."""
    mb = MB()
    for x in (-.75, .15): lbox(mb, x-.14, x+.14, -.27, .27, 0, .50, 1.0)
    lbox(mb, -1.02, .42, -.38, .38, .50, .64, 1.14)
    with tint(mb, KWOOD2): cut_box(mb, -.86, .26, -.27, .27, .76, .12, 1., .018)
    for i in range(L3(9, 5, 2)):
        n = L3(9, 5, 2)
        with tint(mb, R.choice((KPAPER, '#E2D3B2', '#F1E7CF'))): cut_box(mb, -.58+R.uniform(-.015, .015), -.02+R.uniform(-.015, .015), -.22, .20, .76+.24*(i+1)/n, .24/n-.004, 1., .004)
    with tint(mb, KWOOD):
        cut_box(mb, -.66, .06, -.26, .24, 1.10, .10, 1., .018)
        for x in (-.76, .16):
            cut_box(mb, x-.065, x+.065, -.09, .09, 1.66, .90, 1.)
            plank(mb, R, (x, -.17, .84), (.11, .16, .16), long=1)
        cut_box(mb, -.90, .30, -.12, .12, 1.64, .17, 1.05, .022)
    with tint(mb, KIRON):
        lathe(mb, [(.12, 1.10, .8), (.11, 1.15, 1.1), (.052, 1.16, .8), (.052, 1.46, 1), (.10, 1.47, 1.1), (.10, 1.49, .8), (.05, 1.66, 1), (.06, 1.80, 1.1), (.08, 1.82, .9), (.06, 1.90, 1), (0, 1.91, 1)], IRON, c=(-.30, 0, 0), n=L3(14, 9, 6))
        if C.lod < 2:
            for i in range(L3(9, 6, 0)): z = 1.17+i*.032; cord(mb, [Vector((-.30+.062*math.cos(a), .062*math.sin(a), z+a*.005)) for a in (2*math.pi*j/10 for j in range(11))], .008, '#60626C')
        rod(mb, R, (-.72, -.02, 1.855), (.12, .02, 1.855), .022)
        for x in (-.72, .12): lathe(mb, [(0, -.045, 1), (.045, 0, 1.1), (0, .045, 1)], IRON, c=(x, -.02 if x < -.3 else .02, 1.855), n=8)
        for x in (-.76, .16): [cut_box(mb, x-.08, x+.08, -.105, .105, z, .06, 1., .008) for z in (1.60, .84)]
    ang_banner(mb, R, .16, -.14, 1.48, .17, .46)
    for x, a, s_ in ((.72, 14, .62), (.86, 20, .52)):
        with put(mb, x, .34-(.86-x)*.9, 0, -6, -a):
            with tint(mb, KWOOD):
                for sg in (-1, 1): cut_box(mb, *sorted((sg*s_*.5, sg*(s_*.5-.05))), -.02, .02, s_*1.2, s_*1.2, 1., .006); cut_box(mb, -s_*.5+.05, s_*.5-.05, -.02, .02, s_*1.2 if sg > 0 else .05, .05, 1., .006)
            with tint(mb, '#C9BC98'): quad(mb, [(-s_*.45, .005, .05), (s_*.45, .005, .05), (s_*.45, .005, s_*1.15), (-s_*.45, .005, s_*1.15)], PLASTER, .9)
    bale(mb, R, .80, -.40, 0, .48, .36, .22, -9); bale(mb, R, .82, -.40, .25, .42, .32, .20, 12); scroll(mb, R, 1.0, -.62, 0, .40, .055, 30)
    ang_lamp(mb, R, .30, -.20, .64, .95)
    with tint(mb, ANG_BRASS): lathe(mb, [(0, 0, .7), (.07, 0, .9), (.08, .10, 1.1), (.04, .13, .8), (.05, .17, 1.1), (0, .18, 1)], PLASTER, c=(-.90, -.24, .64), n=L3(12, 8, 5))
    with put(mb, -1.02, .50, 0): barrel(mb, R, .20, .62)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-1.22, -.38, 0), (.42, .70, .66)), ((-.90, -.27, .64), (.30, .27, 1.92)), ((.45, -.68, 0), (1.18, .55, .72))]

def ang_bookcart(R):
    """Carrello dei libri e scaletta a ruote (tavola 2, in basso): due ripiani pieni, montanti torniti, ruote a raggi, stendardi rossi."""
    mb = MB(); x0, x1, cx = -1.14, .08, -.53
    with tint(mb, KWOOD2):
        for z in (.40, .82): cut_box(mb, x0, x1, -.30, .30, z, .07, 1., .014)
        for x in (x0+.05, x1-.05):
            for y in (-.27, .27):
                lathe(mb, [(.035, .26, .8), (.048, .34, 1.1), (.048, .80, 1), (.028, .88, .8), (.040, 1.02, 1.1), (.028, 1.14, .8), (.048, 1.19, 1), (.050, 1.23, 1.1), (0, 1.28, 1)], WOODS[1], c=(x, y, 0), n=L3(10, 7, 4))
            rod(mb, R, (x, -.27, 1.14), (x, .27, 1.14), .022)
        rod(mb, R, (x0+.05, .27, 1.02), (x1-.05, .27, 1.02), .02)
    ang_books(mb, R, x0+.12, x1-.12, -.24, .0, .82, .32); ang_books(mb, R, x0+.12, x1-.42, -.24, .0, .40, .30)
    ang_books(mb, R, x0+.12, x1-.12, .02, .24, .82, .28)
    ang_pile(mb, R, x1-.26, -.10, .40, 4, .24, .22)
    for x in (x0+.20, x1-.20):
        for y in (-.37, .37):
            with put(mb, x, y, .22), tint(mb, KWOOD): ang_wheel(mb, R, .17, .07)
        with tint(mb, KIRON): rod(mb, R, (x, -.40, .22), (x, .40, .22), .022)
    ang_banner(mb, R, x0+.19, -.345, .80, .24, .42)
    # scaletta a ruote
    lx = .72; zt = 1.55
    with tint(mb, KWOOD):
        for sg in (-1, 1):
            x = lx+sg*.27
            log(mb, R, (x, -.55, .12), (x, -.02, zt), .042, wob=.03, seg=2); log(mb, R, (x, .50, .12), (x, .12, zt), .038, wob=.03, seg=2)
            log(mb, R, (x, -.36, .63), (x, .37, .63), .024, wob=.03, seg=1)
        for i in range(5):
            t = (i+1)/6; plank(mb, R, (lx, lerp(-.55, -.02, t), lerp(.12, zt, t)), (.54, .17, .042), long=0)
        cut_box(mb, lx-.34, lx+.34, -.10, .22, zt+.06, .07, 1., .014)
    for sg in (-1, 1):
        for y in (-.56, .50):
            with put(mb, lx+sg*.30, y, .085, 90), tint(mb, KWOOD2): ang_wheel(mb, R, .07, .05)
    with tint(mb, ROPE): cord(mb, [Vector((lx-.30, -.06, zt+.02)), Vector((lx-.36, -.14, 1.1)), Vector((lx-.32, -.30, .80))], .014, ROPE)
    ang_banner(mb, R, lx+.19, -.13, zt-.02, .22, .55)
    ang_pile(mb, R, lx-.08, .06, zt+.06, 3, .28, .20)
    ang_pile(mb, R, .25, -.52, 0, 5, .30, .24); scroll(mb, R, -.25, -.58, 0, .46, .055, 8)
    ang_lamp(mb, R, .25, .45, 0, 1.2)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((x0, -.42, 0), (x1, .42, 1.25)), ((lx-.34, -.62, 0), (lx+.34, .56, zt+.1))]

ANGOLI3 = {"hold_ang_reading": ang_reading, "hold_ang_hoist": ang_hoist, "hold_ang_brazier": ang_brazier, "hold_ang_laundry": ang_laundry, "hold_ang_press": ang_press, "hold_ang_bookcart": ang_bookcart}
