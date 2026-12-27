# ---------- The Floe: le quattro botteghe (tavola floe-dettagli-1-negozi): pellicce, ossa intagliate, olio e lumi, legname da slitta. Fronte aperto a -Y.
FS_OLD, FS_WOOD, FS_DARK, FS_PALE = '#8A6A46', ('#8E6A44', '#7E5C3A', '#9A7650'), '#4E3A2A', ('#D8CCB4', '#C9B694', '#B8AC98')
FS_FURS, FS_STONE, FS_ROPE = ('#7A4A30', '#8E5A38', '#D8CCB4', '#9AA0AC', '#5E3E2C'), ('#4E566C', '#434A5E', '#5C667C'), '#C8A870'
def fs_floor(mb, R, X, Y, stone=False):
    """Pavimento rialzato di assi (o di lastre scure), con ghiaccio e neve attorno."""
    if stone:
        nx, ny = L3(8, 6, 3), L3(7, 5, 3)
        for i in range(nx):
            for j in range(ny):
                with tint(mb, R.choice(FS_STONE)): plank(mb, R, (lerp(-X, X, (i+.5)/nx), lerp(-Y, Y, (j+.5)/ny), .02+R.uniform(-.008, .008)), (2*X/nx-.03, 2*Y/ny-.03, .12), long=0)
    else:
        n = L3(15, 10, 5)
        for j in range(n):
            with tint(mb, R.choice(FS_WOOD)): plank(mb, R, (R.uniform(-.05, .05), lerp(-Y, Y, (j+.5)/n), .02), (2*X+R.uniform(-.1, .12), 2*Y/n-.015, .11), long=0)
    for x, y in ((-X, -Y), (X, -Y), (-X, Y), (X, Y), (0, -Y-.05), (-X-.05, 0), (X+.05, 0)):
        snow_heap(mb, R, x+R.uniform(-.2, .2), y, R.uniform(.25, .45), R.uniform(.16, .28), .07, R.uniform(-20, 20), .02)
    ice_floor(mb, R, X+.15, Y+.15, 14, 0, 0, (.3, .55))
def fs_post(mb, R, x, y, h, r=.11, col=FS_OLD, lashes=(1,)):
    woody(mb, R, [(x, y, -.1), (x+R.uniform(-.04, .04), y, h*.5), (x, y, h)], r, r*.85, col, n=L3(11, 8, 6), groove=.22, tip=False)
    for k in lashes: fl_lash(mb, (x, y, h-.16*k), (0, 0, 1), r*1.18, 5, .022, FS_ROPE)
def fs_beam(mb, R, a, b, r=.08, col=FS_OLD):
    a, b = Vector(a), Vector(b); woody(mb, R, [a, a.lerp(b, .5)+Vector((0, 0, R.uniform(-.02, .02))), b], r, r*.9, col, n=L3(10, 7, 5), groove=.2, tip=False)
def fs_roof(mb, R, f, cols, patches=14, snow=8, nu=20, nv=12, thick=.07):
    """Falda di pelli cucite sulla superficie f(u, v): v = 0 gronda, v = 1 colmo. Sopra toppe, neve e orlo di lembi."""
    o = getattr(mb, 't', None); sd = R.uniform(0, 90); up = Vector((0, 0, thick))
    with tint(mb, cols[0]):
        sheet(mb, f, L3(nu, nu//2, 4), L3(nv, nv//2, 3), PLASTER, lambda u, v: (.78+.34*n3((u*9, v*6, sd), 1.))*(.72 if abs((u*5) % 1-.5) > .47 else 1))
        sheet(mb, lambda u, v: f(u, v)-up, L3(nu, nu//2, 4), L3(nv, nv//2, 3), PLASTER, .55, flip=True)
    for j in range(L3(patches, patches//2, 3)): skin_patch(mb, R, f, R.uniform(.08, .92), R.uniform(.12, .85), R.uniform(.06, .12), R.uniform(.09, .18), R.choice(cols), .03+.004*(j % 4))
    for v0, k in ((.0, 26), (.48, 16)):
        fringe(mb, R, lambda t, v0=v0: (f(t, v0)+Vector((0, 0, .02 if v0 else -.02)), Vector((0, -1, 0)) if (f(t, .1)-f(t, .9)).y < -.3 else Vector(((f(t, .1)-f(t, .9)).x, (f(t, .1)-f(t, .9)).y, 0)).normalized()), k, .24, .17 if v0 else .24, cols)
    for _ in range(L3(snow, snow//2, 3)): snow_on(mb, R, f, 2, (.08, .92), (.55, .93), (.02, .045), (.04, .08), .045, '#C8D8EA')
def fs_hang(mb, R, x, y, ztop, w, h, col, yaw=0, spots=True):
    """Pelle appesa: sagoma con le zampe in basso, pelo a ciocche, chiazze."""
    sd = R.uniform(0, 90)
    with put(mb, x, y, ztop, yaw):
        def f(u, v): k = .62+.38*math.sin(math.pi*min(1, v*.8+.12)); leg = .16*h*max(0, abs(u-.5)*2-.55)*v**3; return Vector(((u-.5)*w*k, .045*math.sin(u*11+sd)*v, -v*h*(.88+.10*math.sin(u*14+sd)*v)-leg))
        for sg, fl in ((-1, False), (1, True)):
            with tint(mb, col): sheet(mb, lambda u, v: f(u, v)+Vector((0, .012*sg, 0)), L3(10, 6, 3), L3(9, 5, 3), PLASTER, lambda u, v: .78+.38*n3((u*4, v*5, sd), 1.)-(.18 if spots and n3((u*3, v*3, sd+7), 1.) > .25 else 0), flip=fl)
        if C.lod == 0:
            for _ in range(int(150*w*h)+40):
                u, v = R.random(), R.random(); lam(mb, f(u, v)+Vector((0, -.018, 0)), Vector((R.uniform(-.3, .3), -.35, -1)), R.uniform(.05, .11), .018, hx(col), R.uniform(.85, 1.3))
        cord(mb, [Vector((-w*.34, 0, -.02)), Vector((-w*.30, 0, .09))], .012, FS_ROPE); cord(mb, [Vector((w*.34, 0, -.02)), Vector((w*.30, 0, .09))], .012, FS_ROPE)
def fs_counter(mb, R, x0, x1, y, z=.95, d=.55, col=FS_OLD, stone=False):
    """Banco: piano spesso su pali, fronte di assi (o muretto di pietre scure)."""
    w, cx = x1-x0, (x0+x1)/2
    if stone:
        for r_ in range(4):
            x = x0
            while x < x1-.05:
                s_ = min(x1-x, R.uniform(.34, .60)); stone_(mb, R, (x+s_/2, y+.02, .08+.19*r_), (s_*1.04, d*.72, .22), R.uniform(-5, 5), R.choice(FS_STONE)); x += s_
    else:
        n = max(3, int(w/L3(.2, .3, .7)))
        for i in range(n):
            h = z-.08-R.uniform(0, .04)
            with tint(mb, R.choice(FS_WOOD)): plank(mb, R, (x0+w*(i+.5)/n, y-d*.2, .06+h/2), (w/n-.014, .06, h), long=2)
        fs_beam(mb, R, (x0, y-d*.27, .3), (x1, y-d*.27, .3), .045)
    for k in (-1, 1):
        with tint(mb, R.choice(FS_WOOD)): plank(mb, R, (cx, y+k*d*.25, z), (w+.16, d*.5-.01, .10), long=0)
    for x in (x0, cx, x1): fs_post(mb, R, x, y-d*.36, z-.04, .085, col)
def fs_shelves(mb, R, x0, x1, y, zs, d=.3):
    for x in (x0, (x0+x1)/2, x1):
        with tint(mb, FS_DARK): plank(mb, R, (x, y, max(zs)/2+.05), (.07, d*.8, max(zs)+.1), long=2)
    for z in zs:
        with tint(mb, R.choice(FS_WOOD)): plank(mb, R, ((x0+x1)/2, y, z), (x1-x0+.1, d, .055), long=0)
def fs_wall(mb, R, x0, x1, y, h, col=FS_WOOD, yaw=0):
    """Fondo di assi verticali consumate, legate da due traverse."""
    with put(mb, *((y, (x0+x1)/2) if yaw else ((x0+x1)/2, y)), 0, yaw):                               # con yaw = 90: x0, x1 sono quote lungo Y e y e' la X del fianco
        w = x1-x0; n = max(3, int(w/L3(.22, .36, .8)))
        for i in range(n):
            hh = h+R.uniform(-.08, .04)
            with tint(mb, R.choice(col)): plank(mb, R, (-w/2+w*(i+.5)/n, 0, hh/2), (w/n-.012, .07, hh), long=2)
        for z in (.45, h-.3): fs_beam(mb, R, (-w/2, -.06, z), (w/2, -.06, z), .04, FS_DARK)
def fs_lantern(mb, R, x, y, z):
    """Lanterna di ferro a gabbia con il lume acceso, appesa a una corda (z = gancio)."""
    cord(mb, [Vector((x, y, z)), Vector((x, y, z-.14))], .01, '#3A2A1C'); b = z-.46
    with tint(mb, '#3A3430'): lathe(mb, [(0, 0, .8), (.10, .01, .9), (.085, .04, .8)], PLASTER, (x, y, b), n=L3(8, 6, 5)); lathe(mb, [(.125, .24, .8), (.07, .29, 1), (.02, .33, .9), (0, .33, .9)], PLASTER, (x, y, b), n=L3(8, 6, 5))
    with tint(mb, '#F2A23E'): lathe(mb, [(.06, .04, 1.3), (.085, .14, 1.6), (.075, .24, 1.3)], FIRE, (x, y, b), n=L3(8, 6, 5))
    for i in range(L3(4, 4, 0)): a = .785+1.5708*i; cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, b+zz)) for r, zz in ((.085, .03), (.108, .14), (.115, .25))], .009, '#2A2620')
def fs_coil(mb, R, x, y, z, r, col=FS_ROPE, flat=True, k=6):
    """Rotolo di corda, steso a terra o appeso al muro."""
    for i in range(L3(k, 3, 2)):
        rr = r*(1-.035*(i % 3)-.02*i); P_ = []
        for j in range(L3(19, 13, 9)):
            a = 6.2832*j/L3(18, 12, 8); c, s_ = math.cos(a)*rr, math.sin(a)*rr
            P_.append(Vector((x+c, y+s_, z+.03+.022*i)) if flat else Vector((x+c*.75+.01*i, y-.012*i, z+s_*1.2)))
        cord(mb, P_, .022, col)
def fs_stool(mb, R, x, y, fur=True, h=.48):
    for i in range(4):
        a = .785+1.5708*i; woody(mb, R, [(x+math.cos(a)*.21, y+math.sin(a)*.21, .0), (x+math.cos(a)*.13, y+math.sin(a)*.13, h)], .033, .028, FS_OLD, n=7, tip=False)
    with tint(mb, FS_WOOD[0]): lathe(mb, [(0, 0, .8), (.21, .0, .9), (.22, .07, 1.1), (0, .08, 1)], PLASTER, (x, y, h-.02), n=L3(12, 8, 6))
    if fur: fl_cushion(mb, R, (x, y, h+.085), .42, .40, .11, '#D8CCB4', 220)
def fs_basket(mb, R, x, y, z, r, fill='#6E5236', k=12):
    with tint(mb, '#8A6434'): lathe(mb, [(r*.7, 0, .6), (r*.95, r*.3, 1), (r, r*.9, .95), (r*.9, r*.95, .55), (0, r*.6, .4)], PLASTER, (x, y, z), n=L3(14, 9, 6))
    for q, c in ((.3, '#5A4228'), (.62, '#3F5C88'), (.9, '#B89458')): cord(mb, [Vector((x+math.cos(6.2832*i/14)*r*1.02, y+math.sin(6.2832*i/14)*r*1.02, z+r*q)) for i in range(15)], .018, c)
    for i in range(L3(k, k//2, 3)):
        a = R.uniform(0, 6.28); q = R.random()**.5*r*.7; p = Vector((x+math.cos(a)*q, y+math.sin(a)*q, z+r*.6))
        woody(mb, R, [p, p+Vector((math.cos(a)*.08, math.sin(a)*.08, R.uniform(.16, .34)))], .022, .016, fill, n=6, tip=False)
def fs_skull(mb, R, p, s=1., horns=True, yaw=0):
    """Teschio di cervide: cranio, muso lungo, orbite scure e palchi."""
    with put(mb, *p, yaw, s=s):
        painted(mb, M_BONE, lambda: bone(mb, R, [(0, .02, .10), (0, -.04, .03), (0, -.09, -.10), (0, -.11, -.27)], (.085, .12, .062, .038), TUSK, seg=3, flat=.75))
        for sg in (-1, 1): ball(mb, R, (sg*.065, -.135, .02), .034, '#241C18', n=6)
        if horns:
            for sg in (-1, 1): painted(mb, M_BONE, lambda: antler(mb, R, (sg*.07, .02, .10), sg, .95))
def fs_bone(mb, R, pts, rad, seg=4):
    painted(mb, M_BONE, lambda: bone(mb, R, pts, rad, TUSK, seg=seg))
def fs_figure(mb, R, x, y, z, k):
    """Statuetta d'osso intagliata (figura seduta, animale, amuleto)."""
    h = R.uniform(.09, .17)
    if k % 3 == 2: fs_bone(mb, R, [(x-.08, y, z+.03), (x, y+R.uniform(-.04, .04), z+.05), (x+.08, y, z+.03)], (.034, .018, .03), 2); return
    with tint(mb, TUSK): lathe(mb, [(0, 0, .65), (.042, .0, .85), (.034, h*.45, 1.1), (.018, h*.62, .7), (.036, h*.78, 1.15), (.028, h*.94, 1.1), (0, h, .9)], PLASTER, (x, y, z), n=L3(9, 6, 5))
    if k % 3 == 1:
        for sg in (-1, 1): fs_bone(mb, R, [(x+sg*.018, y, z+h*.9), (x+sg*.045, y, z+h*1.15)], (.012, .004), 2)
def floe_shop_furs(R):
    """Bottega delle pellicce, 5 x 3,6 m: telaio di pali e zanne, tetto di pelli a due falde, banco coperto di pelli, pelli appese, pile piegate, cassa e sgabelli."""
    mb = MB(); X, Y = 2.15, 1.45; ze, zr = 2.62, 3.42; cols = ('#7A5038', '#8E6042', '#5E4232', '#C4B49A')
    fs_floor(mb, R, 2.65, 2.0)
    for x in (-X, X):
        for y in (-Y, Y): fs_post(mb, R, x, y, ze, .13, lashes=(1, 2.2))
        fs_post(mb, R, x, 0, zr-.04, .11)
        fs_beam(mb, R, (x, -Y-.3, ze), (x, Y+.3, ze), .09)
        for sg in (-1, 1):
            fs_beam(mb, R, (x*1.04, sg*(Y+.55), ze-.12), (x*1.04, -sg*.16, zr+.17), .075)
            tusk(mb, R, [(x*1.14, sg*(Y+.22), 1.62), (x*1.17, sg*(Y*.92), ze+.18), (x*1.16, sg*.62, zr-.02), (x*1.13, sg*.02, zr+.12)], (.12, .10, .075, .03))
        fl_lash(mb, (x*1.10, 0, zr+.10), (1, 0, 0), .17, 6, .026, FS_ROPE)
    fs_post(mb, R, .30, -Y, ze, .12, lashes=(1, 2, 5))
    for y in (-Y, Y): fs_beam(mb, R, (-X-.35, y, ze-.02), (X+.35, y, ze-.02), .09)
    fs_beam(mb, R, (-X-.4, 0, zr), (X+.4, 0, zr), .10)
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((lerp(-X-.2, X+.2, u if sg < 0 else 1-u), sg*lerp(Y+(.22 if sg < 0 else .45), 0, v), lerp(ze-.02, zr+.13, v)-.07*abs(math.sin(math.pi*u*4))*math.sin(math.pi*v)))
        fs_roof(mb, R, f, cols if sg < 0 else cols[::-1], 10, 7)
        if sg < 0:                                                                                   # due pelli chiare cucite sopra, dal contorno irregolare
            for u, v, du, dv in ((.22, .55, .13, .36), (.73, .48, .11, .32)): skin_patch(mb, R, f, u, v, du, dv, '#A8987E', .07)
    fs_hang(mb, R, -1.85, -Y-.56, ze+.12, .42, .62, '#2E4670', 0, False)
    fs_wall(mb, R, -X, X, Y, 1.9); fs_wall(mb, R, -Y+.5, Y, -X, 1.15, yaw=90)
    for i, x in enumerate((-1.75, -1.15, .10, .70, 1.25, 1.78)): fs_hang(mb, R, x, Y-.18-.05*(i % 2), 2.22, R.uniform(.52, .68), R.uniform(.9, 1.3), FS_FURS[(i*3) % 5])
    for i, y in enumerate((.15, .9)): fs_hang(mb, R, X+.02, y, 2.20, .6, 1.05, FS_FURS[(i+2) % 5], 90)
    fs_beam(mb, R, (-X, Y-.14, 2.22), (X, Y-.14, 2.22), .05)
    fs_shelves(mb, R, -.85, -.15, Y-.28, (.55, 1.05, 1.55), .36)
    for z in (.58, 1.08, 1.58):
        for x in (-.68, -.34): roll(mb, R, (x, Y-.30, z+.11), .28, .11, R.choice(FS_FURS), True, 90, 2)
    fs_counter(mb, R, -1.95, 1.95, -.95, .98, .62)
    for x0, w, c, lo in ((-1.55, .72, '#9AA0AC', .62), (-.62, .62, '#C4B49A', .45), (.48, .66, '#D8D2C4', .68), (1.22, .70, '#8E4E30', .80)):
        pelt(mb, R, lambda u, v, x0=x0, w=w, lo=lo: (lambda q: Vector((x0+w*u, q, 1.075)) if q > -1.31 else Vector((x0+w*u+.03*math.sin(v*9), -1.34-.05*math.sin(u*8), 1.075-(-1.31-q))))(lerp(-.80, -1.31-lo, v)), c, k=9, h=.17)
        if C.lod == 0:
            for _ in range(130):
                u, t = R.random(), R.uniform(0, lo+.5); q = -.80-t
                p_ = Vector((x0+w*u, q, 1.11)) if q > -1.31 else Vector((x0+w*u, -1.39, 1.075-(-1.31-q)))
                lam(mb, p_, Vector((R.uniform(-.3, .3), -.5, -1)), R.uniform(.06, .12), .018, hx(c), R.uniform(.9, 1.35))
    stone_(mb, R, (.05, -.92, 1.08), (.10, .26, .06), 30, '#8A8E98'); cord(mb, [Vector((.05, -1.0, 1.08)), Vector((.16, -1.22, 1.08))], .022, FS_DARK)
    fs_basket(mb, R, 1.78, -.85, 1.03, .20, '#7A5236', 9)
    for x, y, n, w in ((-2.25, -1.55, 4, .68), (-1.55, -1.72, 3, .62), (-.78, -1.78, 2, .66)):
        for i in range(n): fl_cushion(mb, R, (x+R.uniform(-.03, .03), y, .14+.13*i), w-.02*i, .46, .16, ('#D8CCB4', '#8E4E30', '#7A4030', '#C4B49A')[(i+n) % 4] if x < -1.9 else ('#2E4670', '#3F5C88', '#4A5262', '#C4B49A')[(i+n) % 4], 40 if (i+n) % 4 in (0, 3) else 0, R.uniform(-7, 7))
    roll(mb, R, (.32, -1.78, .21), .62, .15, '#B8AC98', True, 14); roll(mb, R, (.62, -1.55, .19), .48, .12, '#8E5A38', True, -28)
    pelt(mb, R, lambda u, v: Vector((lerp(.6, 1.25, u), lerp(-1.95, -1.5, v), .10+.02*math.sin(u*7)*math.sin(v*5))), '#8E5A38', k=7, h=.05)
    with put(mb, 2.28, -.75, .07, 8), tint(mb, '#7A4A34'): crate(mb, R, .55, .52)
    for i in range(L3(9, 5, 2)): fs_bone(mb, R, [(2.12+.045*i, -.75, .45), (2.14+.05*i, -.73+R.uniform(-.1, .1), .80)], (.018, .026), 2)
    fs_basket(mb, R, 2.35, -1.45, .07, .25, '#5E4630', 14); fs_stool(mb, R, 1.55, -1.72); fs_stool(mb, R, -.45, .45)
    fs_lantern(mb, R, .30, -Y-.19, 2.22); fs_lantern(mb, R, X+.12, -Y-.2, 2.24)
    for x, y in ((-2.55, -1.75), (2.55, -1.2), (2.5, 1.7)): dead_grass(mb, R, x, y, 14)
    return mb, [((-2.05, -1.35, 0), (2.05, -.62, 1.05), 'rot', 0), ((-X-.1, Y-.45, 0), (X+.1, Y+.1, 2.3), 'rot', 0), ((-X-.15, -.95, 0), (-X+.12, Y, 1.2), 'rot', 0), ((X-.14, Y-.6, 0), (X+.14, Y, 2.3), 'rot', 0), ((-2.6, -2.0, 0), (-1.2, -1.35, .6), 'rot', 0), ((2.0, -1.1, 0), (2.6, -.45, .6), 'rot', 0)]
def floe_shop_bone(R):
    """Bottega dell'intagliatore d'ossa, 5 x 3,6 m: capanna su costole di balena e palchi, tetto di pelli chiare orlate d'azzurro, banco d'osso con statuette, ciondoli appesi, zanne e vessillo blu."""
    mb = MB(); Y = 1.35; fs_floor(mb, R, 2.7, 2.0)
    top = lambda x: 3.02-.22*(x/2.3)**2
    def skin(u, v):
        x = lerp(-2.25, 2.25, u); y = lerp(-Y, Y+.25, v); h = top(x); k = max(0, v-.45)/.55; edge = (abs(u-.5)*2)**5
        return Vector((x*(1-.04*k), y, lerp(h, 1.55, k**1.8)-.25*edge-.05*abs(math.sin(math.pi*u*6))*math.sin(math.pi*v)))
    fs_roof(mb, R, skin, ('#D8D2C2', '#C8C2B4', '#B8AC98', '#E4E0D4'), 12, 14, 24, 14)
    for x0, x1, zs, za in ((-2.20, .62, 1.55, 2.72), (.62, 2.20, 1.35, 2.42)):                       # due archi d'ingresso: timpano di pelle e bordo di pelo azzurrato
        cx, rx = (x0+x1)/2, (x1-x0)/2
        arc = lambda u, x0=x0, x1=x1, zs=zs, za=za, cx=cx, rx=rx: Vector((cx-math.cos(math.pi*u)*rx, -Y+.02, zs+(za-zs)*math.sin(math.pi*u)**.6))
        for sg, fl in ((-1, False), (1, True)):
            with tint(mb, '#C8C2B4'): sheet(mb, lambda u, v: arc(u).lerp(Vector((arc(u).x, -Y+.02, top(arc(u).x)-.02)), v)+Vector((0, .012*sg, 0)), L3(16, 10, 5), L3(4, 3, 1), PLASTER, lambda u, v: .8+.3*n3((u*6, v*3, x0), 1.), flip=fl)
        P_ = [arc(i/14)+Vector((0, -.06, 0)) for i in range(15)]
        with tint(mb, '#9CB4C8'): limb(mb, R, P_, lambda t: .09, '#9CB4C8', n=8, groove=.3, twist=1.)
        if C.lod == 0:
            for i in range(230):
                u = R.random(); p = arc(u)+Vector((R.uniform(-.06, .06), -R.uniform(.05, .15), R.uniform(-.06, .06))); d = Vector((cx-p.x, -.3, zs-p.z)).normalized(); lam(mb, p, d+Vector((0, 0, -.4)), R.uniform(.07, .14), .022, hx(R.choice(('#B4C8D8', '#D8E0E8', '#8AA4BC'))), R.uniform(.9, 1.2))
    for x, zt in ((-2.2, 1.9), (.62, 2.25), (2.2, 1.7)):                                             # costole in facciata, col teschio
        lean = .12 if x < 0 else -.12 if x > 1 else 0
        fs_bone(mb, R, [(x-lean, -Y-.12, -.05), (x-lean*.6, -Y-.16, .9), (x, -Y-.14, zt), (x+lean*3, -Y-.05, min(top(x), zt+.7))], (.16, .12, .11, .07), 5)
        fl_lash(mb, (x-lean*.5, -Y-.15, 1.1), (0, 0, 1), .15, 6, .024, FS_ROPE); fs_skull(mb, R, (x, -Y-.30, zt-.12), 1.15, x != .62)
    fs_skull(mb, R, (-.79, -Y-.17, 2.82), 1.35)
    for sg in (-1, 1):
        for y in (-Y-.02, -.35): fs_bone(mb, R, [(sg*2.28, y, 1.3), (sg*2.0, y, top(sg*2.0)+.12), (sg*1.0, y, top(1.0)+.17), (-sg*.25, y, top(0)+.22)], (.12, .10, .075, .035), 5)
        for x in (.7, 1.85): painted(mb, M_BONE, lambda: antler(mb, R, (sg*x, -.45, top(x)+.05), sg, 1.0, R.uniform(-20, 20)))
    for x in (-.79, 1.41): fl_lash(mb, (x*.15, -Y-.02, top(0)+.2), (1, 0, 0), .14, 4, .025, FS_ROPE)
    fs_wall(mb, R, -2.2, 2.2, Y+.05, 1.6, ('#A89474', '#968468', '#B4A488'))
    fs_wall(mb, R, -1.0, Y, -2.22, 1.5, ('#A89474', '#968468'), 90); fs_wall(mb, R, -Y, 1.0, 2.22, 1.3, ('#A89474', '#968468'), 90)
    for sg in (-1, 1):                                                                               # pellicce chiare sui fianchi
        for y in (-1.0, -.35, .3): fs_hang(mb, R, sg*2.33, y, 1.75+.12*y, .72, 1.45, R.choice(('#D8D2C2', '#C4BBA8')), 90, False)
    fs_beam(mb, R, (-2.15, Y-.12, 2.05), (2.15, Y-.12, 2.05), .045)
    for i in range(L3(26, 17, 8)):
        x = lerp(-2.0, 1.95, (i+.5)/L3(26, 17, 8)); z = R.uniform(1.45, 1.8); cord(mb, [Vector((x, Y-.13, 2.05)), Vector((x, Y-.13, z))], .008, FS_DARK)
        if i % 3 == 0: ball(mb, R, (x, Y-.13, z-.04), .045, TUSK, n=7); fs_bone(mb, R, [(x, Y-.13, z-.07), (x+.02, Y-.13, z-.20)], (.02, .006), 2)
        else: fs_bone(mb, R, [(x, Y-.13, z), (x+R.uniform(-.03, .03), Y-.13, z-.11), (x+.01, Y-.13, z-.24)], (.032, .018, .028), 2)
    for i in range(L3(11, 8, 5)):                                                                    # corna e zanne in fila a destra
        x = .85+1.25*i/L3(10, 7, 4); fs_bone(mb, R, [(x, .55, 1.0), (x+.05, .58, 1.4), (x+.14, .52, 1.72)], (.045, .032, .008), 3)
    fs_beam(mb, R, (.75, .60, 1.42), (2.2, .60, 1.42), .035)
    fs_shelves(mb, R, -2.0, -.55, Y-.2, (.95, 1.3), .34); fs_shelves(mb, R, -.35, .65, Y-.2, (1.15, 1.45), .3)
    for i in range(L3(26, 14, 5)): x, z = ((R.uniform(-1.9, -.65), R.choice((.99, 1.34))) if i % 3 else (R.uniform(-.25, .55), R.choice((1.19, 1.49)))); fs_figure(mb, R, x, Y-.22+R.uniform(-.05, .05), z, i)
    for x in (-.55, .55, 1.65):                                                                      # banco: gambe d'osso, ripiani pieni di ritagli
        for y in (-1.22, -.72): fs_bone(mb, R, [(x, y, .03), (x+.02, y, .42), (x, y, .88)], (.11, .055, .09), 4)
    for z, d in ((.91, .72), (.52, .60), (.20, .60)):
        for k in (-1, 1):
            with tint(mb, R.choice(('#A88A62', '#967850'))): plank(mb, R, (.55, -.97+k*d*.25, z), (2.42 if z > .8 else 2.2, d*.5-.01, .08 if z > .8 else .045), long=0)
    fs_bone(mb, R, [(-.72, -1.36, .88), (.55, -1.37, .86), (1.82, -1.36, .88)], (.075, .05, .075), 6)
    for i in range(L3(13, 8, 4)): fs_figure(mb, R, -.45+1.7*i/L3(13, 8, 4)+R.uniform(-.04, .04), -1.05+R.uniform(-.14, .24), .955, i)
    for i in range(7): fs_figure(mb, R, 1.35+.085*i, -.85+R.uniform(-.03, .03), .955, 3*i)
    for i in range(L3(40, 18, 0)):
        z = R.choice((.56, .24)); x = R.uniform(-.45, 1.55); y = R.uniform(-1.2, -.8); a = R.uniform(0, 3.14); fs_bone(mb, R, [(x-math.cos(a)*.09, y-math.sin(a)*.06, z), (x+math.cos(a)*.09, y+math.sin(a)*.06, z+.01)], (.03, .02), 2)
    for x, y, a in ((.05, -1.15, 20), (.8, -.9, -35)):
        with put(mb, x, y, .975, a): rod(mb, R, (-.12, 0, 0), (.04, 0, 0), .014); stone_(mb, R, (.09, 0, -.02), (.12, .04, .04), 0, '#5A5A62')
    fl_candle(mb, R, 1.18, -1.16, .955, .045, .08)
    for x, y, z, l, a in ((-1.9, -1.75, .12, .7, 10), (-.85, -1.85, .11, .34, 70), (-.6, -1.66, .11, .34, -20)):
        with put(mb, x, y, z, a): fs_bone(mb, R, [(-l/2, 0, 0), (0, 0, .01), (l/2, 0, 0)], (.07, .03, .07), 3)
    fs_coil(mb, R, .5, -1.80, .07, .28); fs_coil(mb, R, 2.0, -1.45, .07, .22, '#8A6434'); fs_coil(mb, R, 1.95, -1.55, .10, .15)
    with tint(mb, '#5E4230'): lathe(mb, [(0, 0, .7), (.14, .02, .9), (.18, .14, 1), (.12, .26, .8), (.14, .29, 1), (0, .27, .5)], PLASTER, (1.35, -1.55, .07), n=L3(12, 8, 6))
    fs_stool(mb, R, -1.35, -1.0); fs_stool(mb, R, 2.35, -1.75, False, .38)
    for x, s_ in ((-2.45, 1.), (-1.95, .72)):
        fs_bone(mb, R, [(x-.1, -1.75, .0), (x-.28*s_, -1.78, .6*s_), (x-.22*s_, -1.75, 1.15*s_), (x+.04, -1.70, 1.55*s_)], (.11*s_, .085*s_, .055*s_, .008), 6)
    woody(mb, R, [(-2.45, -1.0, -.05), (-2.52, -1.0, 1.7), (-2.48, -1.0, 3.35)], .065, .045, FS_OLD, n=10, tip=False); fl_lash(mb, (-2.51, -1.0, 2.0), (0, 0, 1), .08, 5, .02, FS_ROPE)
    def flag(u, v):
        notch = max(0, u-.6)/.4*(.30*abs(math.sin(v*9.4))); return Vector((-2.50-1.05*(u-notch), -1.0-.11*math.sin(u*8)*u, lerp(2.45, 3.22, v)-.45*u**1.4+.07*math.sin(u*7)))
    for sg, fl in ((1, False), (-1, True)):
        with tint(mb, '#1F6A8A'): sheet(mb, lambda u, v: flag(u, v)+Vector((0, .007*sg, 0)), L3(14, 8, 4), L3(8, 4, 2), PLASTER, lambda u, v: .85+.25*math.sin(u*8+v*2), flip=fl)
    wolf = [(.20, .50), (.34, .58), (.42, .80), (.50, .62), (.58, .72), (.60, .55), (.74, .40), (.64, .34), (.52, .42), (.42, .24), (.32, .40)]
    for off in (.02, -.02):
        with tint(mb, '#D8E8EC'): mb.add([flag(u, v)+Vector((0, off, 0)) for u, v in wolf], [tuple(range(len(wolf)))[::-1] if off > 0 else tuple(range(len(wolf)))], [uv(PLASTER, u, v) for u, v in wolf], [1.1]*len(wolf), smooth=False)
    fs_lantern(mb, R, -.72, -Y-.16, 2.55)
    return mb, [((-.75, -1.38, 0), (1.85, -.58, .98), 'rot', 0), ((-2.35, Y-.4, 0), (2.35, Y+.15, 2.0), 'rot', 0), ((-2.4, -Y-.25, 0), (-2.05, Y, 1.8), 'rot', 0), ((2.05, -Y-.25, 0), (2.4, Y, 1.6), 'rot', 0), ((-2.65, -1.95, 0), (-2.15, -.9, 1.5), 'rot', 0)]
def fs_jar(mb, R, x, y, z, s, col, lamp=False):
    """Otre o vaso d'olio panciuto, col collo legato e il tappo."""
    with tint(mb, col): lathe(mb, [(0, 0, .6), (s*.55, .0, .8), (s, s*.6, 1.05), (s*.92, s*1.15, 1.2), (s*.34, s*1.62, .8), (s*.30, s*1.9, 1), (s*.40, s*2.0, 1.1), (0, s*2.02, .6)], PLASTER, (x, y, z), n=L3(14, 9, 6))
    cord(mb, [Vector((x+math.cos(6.2832*i/10)*s*.34, y+math.sin(6.2832*i/10)*s*.34, z+s*1.74)) for i in range(11)], s*.08, FS_ROPE)
    with tint(mb, FS_DARK): lathe(mb, [(s*.24, 0, .8), (s*.26, s*.22, 1.1), (0, s*.24, 1)], PLASTER, (x, y, z+s*2.0), n=L3(9, 6, 5))
def fs_lamp(mb, R, x, y, z, r):
    """Lume di pietra: coppa scura piena d'olio e una fiamma."""
    with tint(mb, R.choice(FS_STONE)): lathe(mb, [(r*.6, 0, .7), (r, r*.3, 1), (r*1.02, r*.7, 1.15), (r*.8, r*.75, .8), (0, r*.55, .5)], PLASTER, (x, y, z), n=L3(14, 9, 6))
    with tint(mb, '#C8943A'): lathe(mb, [(r*.78, 0, 1.3), (0, .006, 1.5)], PLASTER, (x, y, z+r*.66), n=L3(14, 9, 6))
    fl_flame(mb, R, x, y, z+r*.66, r*1.5)
def floe_shop_oils(R):
    """Bottega dell'olio e dei lumi, 5 x 3,8 m: muretti di pietra scura, pali fasciati, tetto basso di pelli innevate, scaffali di vasi, otri di rame, lumi accesi, botte e sacchi."""
    mb = MB(); X, Y = 2.1, 1.45; ze, zr = 2.5, 3.12; cols = ('#4A3A34', '#5E4636', '#3E3440', '#6E4E38')
    fs_floor(mb, R, 2.6, 2.05, stone=True)
    for x in (-X, X):
        for y in (-Y, Y): fs_post(mb, R, x, y, ze, .15, lashes=(1, 1.8, 7))
        fs_post(mb, R, x, 0, zr-.05, .11)
    fs_post(mb, R, .28, -Y+.05, ze, .15, lashes=(1, 1.8, 3, 6))
    for y in (-Y, Y): fs_beam(mb, R, (-X-.55, y, ze), (X+.55, y, ze+.02), .11)
    fs_beam(mb, R, (-X-.35, 0, zr), (X+.35, 0, zr), .11)
    for x in (-X-.05, X+.05):
        for sg in (-1, 1): fs_beam(mb, R, (x, sg*(Y+.72), ze-.02), (x, -sg*.12, zr+.12), .09)
        fl_lash(mb, (x, 0, zr+.06), (1, 0, 0), .14, 6, .025, FS_ROPE)
    for sg in (-1, 1):
        def f(u, v, sg=sg): x = lerp(-X-.3, X+.3, u if sg < 0 else 1-u); return Vector((x, sg*lerp(Y+(.30 if sg < 0 else .62), 0, v), lerp(ze-.02, zr+.13, max(0, v)**1.35)+.14*(abs(x)/(X+.3))**4*(1-v)-.06*abs(math.sin(math.pi*u*4))*math.sin(math.pi*v)))
        fs_roof(mb, R, f, cols, 12, 9)
        for x in (-1.1, .9): cord(mb, [f((x+X+.3)/(2*X+.6) if sg < 0 else 1-(x+X+.3)/(2*X+.6), i/8)+Vector((0, 0, .08)) for i in range(9)], .022, FS_ROPE)
    stone_(mb, R, (-.2, .32, zr-.05), (.42, .36, .62), 20, FS_STONE[1])
    fs_bone(mb, R, [(.75, 0, zr+.05), (1.05, 0, zr+.34), (1.45, 0, zr+.30), (1.62, 0, zr+.48)], (.09, .07, .08, .04), 5)
    fs_bone(mb, R, [(-X-.45, 0, zr-.05), (-X-.62, 0, zr+.26), (-X-.6, 0, zr+.45)], (.08, .06, .09), 4)
    fs_wall(mb, R, -X, X, Y, 2.05, ('#5E4230', '#6E4E38', '#4E3A2A'))
    for r_ in range(5):                                                                              # fianco sinistro di pietra
        for k in range(4): stone_(mb, R, (-X, -.35+.55*k+.1*(r_ % 2), .12+.22*r_), (.34, R.uniform(.5, .62), .25), R.uniform(-5, 5), R.choice(FS_STONE))
    fs_hang(mb, R, -X-.02, -1.05, 1.95, .7, 1.75, '#2E3650', 90, False); fs_hang(mb, R, X+.02, .7, 1.95, .8, 1.5, '#4A3A34', 90); fs_hang(mb, R, 1.85, Y-.14, 2.05, .46, 1.1, '#6E3A28')
    for x0, x1 in ((-1.9, -.55), (.55, 1.55)):
        fs_shelves(mb, R, x0, x1, Y-.22, (.55, 1.05, 1.5), .34)
        for z in (.58, 1.08, 1.53):
            n = max(2, int((x1-x0)/L3(.23, .33, .5)))
            for i in range(n): fs_jar(mb, R, x0+(x1-x0)*(i+.5)/n, Y-.24, z, R.uniform(.075, .105), R.choice(('#9A7442', '#7A5232', '#A88A5A', '#5E5248')))
    with tint(mb, '#B08A4A'): lathe(mb, [(0, 0, .7), (.30, 0, .9), (.30, .03, 1.2), (0, .04, 1.4)], PLASTER, (-.1, Y-.13, 1.55), 24 if C.lod == 0 else 10)
    fs_counter(mb, R, -1.15, 1.85, -1.02, .92, .68, stone=True)
    for x, y, s_ in ((-.95, -1.12, .17), (-.55, -1.22, .19), (-.62, -.85, .20)): fs_jar(mb, R, x, y, .97, s_, '#A8502C')
    fs_jar(mb, R, -.15, -.95, .97, .13, '#4A4650')
    for x, y, r_ in ((.62, -.95, .11), (.92, -.98, .11), (1.28, -1.15, .085), (1.55, -.90, .07), (.45, -.78, .07)): fs_lamp(mb, R, x, y, .97, r_)
    stone_(mb, R, (.62, -1.22, 1.01), (.38, .26, .09), 8, '#5C667C'); stone_(mb, R, (.62, -1.22, 1.08), (.26, .18, .06), 30, '#8A8E98')
    with put(mb, 1.72, -1.08, .97, -8), tint(mb, '#8A5A34'): crate(mb, R, .34, .22)
    for i in range(9): fl_candle(mb, R, 1.62+.09*(i % 3), -1.17+.09*(i//3), 1.10, .032, .06)
    for x, y, r_, h, c in ((-.55, -1.62, .27, .66, '#A89478'), (-.05, -1.70, .30, .70, '#B8A484'), (-1.75, .25, .34, .62, '#8C7A64'), (-1.6, -.55, .30, .58, '#9A8668'), (2.38, .2, .24, .66, '#6E5E50')): fl_sack(mb, R, x, y, .08, r_, h, c)
    with put(mb, -2.28, -1.35, .08): barrel(mb, R, .30, .72, col='#6E4A30')
    fs_coil(mb, R, -1.72, -1.68, .08, .26); fs_coil(mb, R, -1.72, -1.68, .12, .17); fs_basket(mb, R, -1.72, -1.68, .10, .14, '#C89A4A', 5)
    fs_basket(mb, R, 2.22, -1.35, .08, .21, '#5E4630', 10)
    cord(mb, [Vector((.42, -1.56, 1.9)), Vector((.45, -1.55, .75))], .014, FS_ROPE); woody(mb, R, [(.45, -1.55, .75), (.45, -1.55, .50)], .025, .022, FS_OLD, n=8, tip=False)
    with tint(mb, '#8A6434'): fl_cushion(mb, R, (.45, -1.55, .42), .17, .07, .22, '#8A6434')
    pelt(mb, R, lambda u, v: Vector((lerp(.85, 1.7, u), lerp(-1.95, -1.55, v), .11+.015*math.sin(u*8))), '#A89474', k=9, h=.05)
    for x, y, z in ((.90, -Y-.12, 2.14), (1.35, -Y-.1, 2.12)):
        cord(mb, [Vector((x, y, z)), Vector((x, y, z-.3))], .011, FS_ROPE); fs_jar(mb, R, x, y, z-.58, .13, '#7A5A3A')
    for x in (-1.75, 1.75): fs_hang(mb, R, x, -Y-.02, 2.08, .24, .55, '#3E3440', 0, False)
    fs_lantern(mb, R, -.45, .55, 2.45); fs_lantern(mb, R, X+.42, -Y-.02, 2.12); fs_lantern(mb, R, -.95, -Y-.14, 2.12)
    return mb, [((-1.3, -1.4, 0), (2.0, -.68, 1.0), 'rot', 0), ((-X-.1, Y-.45, 0), (X+.1, Y+.1, 2.2), 'rot', 0), ((-X-.2, -.65, 0), (-1.4, Y, 1.15), 'rot', 0), ((-2.6, -1.65, 0), (-1.95, -1.05, .85), 'rot', 0), ((-.85, -2.0, 0), (.25, -1.4, .75), 'rot', 0), ((X-.16, Y-.6, 0), (X+.16, Y, 2.2), 'rot', 0)]
def fs_runner(mb, R, P_, col, r=.045):
    """Pattino di slitta curvato a vapore."""
    with tint(mb, col): limb(mb, R, P_, lambda t: r*(1-.25*t), col, n=8, seg=.14, groove=.08, twist=.2)
def floe_shop_sleds(R):
    """Legnaiolo delle slitte, 5 x 4 m: capanna a capanna col timpano aperto sul fronte, capriata in vista, banco con trucioli, seghe e corde rosse appese, slitta davanti, pattini appoggiati e assi."""
    mb = MB(); X, Y = 1.85, 1.35; ze, zr = 2.05, 3.35; wood = ('#A8865C', '#96744E', '#B4946A')
    fs_floor(mb, R, 2.55, 1.95)
    for x in (-X, X):
        for y in (-Y, 0, Y): fs_post(mb, R, x, y, ze, .10 if y == 0 else .13, lashes=(1,))
        fs_beam(mb, R, (x, -Y-.45, ze), (x, Y+.3, ze), .085)
    for y in (-Y, Y):
        fs_beam(mb, R, (-X-.25, y, ze+.06), (X+.25, y, ze+.06), .095); fs_post(mb, R, 0, y, zr-.08, .09) if y > 0 else fs_beam(mb, R, (0, y, ze+.06), (0, y, zr-.05), .10)
        for sg in (-1, 1):
            fs_beam(mb, R, (sg*(X+.55), y-.02, ze-.22), (-sg*.14, y-.02, zr+.14), .085); fs_beam(mb, R, (sg*X, y, ze-.45), (sg*(X-.42), y, ze+.05), .055); fs_beam(mb, R, (0, y, ze+.35), (sg*.75, y, ze+.62), .05)
        fl_lash(mb, (0, y, zr-.12), (0, 0, 1), .14, 5, .022, FS_ROPE); [fl_lash(mb, (x, y, ze+.04), (1, 0, 0), .12, 4, .02, FS_ROPE) for x in (-X, 0, X)]
    fs_beam(mb, R, (0, -Y-.5, zr), (0, Y+.4, zr), .10)
    for sg in (-1, 1):
        def f(u, v, sg=sg): y = lerp(-Y-.42, Y+.35, u if sg > 0 else 1-u); return Vector((sg*lerp(X+.55, 0, v), y, lerp(ze-.13, zr+.18, v)-.04*abs(math.sin(math.pi*u*3))*math.sin(math.pi*v)))
        with tint(mb, '#7E5C3A'): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .09)), 8, 4, PLASTER, .7, flip=True)
        for k in range(L3(11, 7, 0)):                                                                # travetti e teste che sporgono
            u = (k+.5)/L3(11, 7, 1); a, b = f(u, -.03)-Vector((0, 0, .06)), f(u, .96)-Vector((0, 0, .06)); rod(mb, R, a, b, .032)
        fs_roof(mb, R, f, ('#B8A078', '#A89068', '#C4AC84'), 8, 11, 20, 12, .05)
        for u in (0, 1): fs_beam(mb, R, f(u, -.02), f(u, 1.0)+Vector((0, 0, .02)), .06)
    def drape(u, v): t = v*2-1; x = 1.05+.02*math.sin(u*7); return Vector((x+.42*(v-.5), -Y-.20+.40*u, lerp(ze-.13, zr+.18, 1-(x+.42*(v-.5))/(X+.55))+.13))
    pelt(mb, R, drape, '#8E3A2C', k=8, h=.12)
    fs_hang(mb, R, 1.12, -Y-.50, 2.82, .42, .62, '#8E3A2C', 0, False); fs_beam(mb, R, (.88, -Y-.46, 2.84), (1.38, -Y-.46, 2.84), .035)
    fs_wall(mb, R, -X, X, Y, 2.0, wood); fs_wall(mb, R, -.3, Y, X, 1.5, wood, 90); fs_wall(mb, R, .1, Y, -X, 1.1, wood, 90)
    fs_beam(mb, R, (-X, -Y+.05, 1.98), (X, -Y+.05, 1.98), .06)
    for x, c in ((-1.45, '#A8402C'), (1.35, '#8E3A2C')):
        fs_coil(mb, R, x, -Y-.08 if x < 0 else Y-.2, 1.58, .30, c, False, 7); cord(mb, [Vector((x, -Y if x < 0 else Y-.2, 1.9)), Vector((x, -Y if x < 0 else Y-.2, 2.05))], .02, c)
    for x, w, h in ((-.85, .14, .62), (-.55, .10, .52)):                                             # seghe appese
        cord(mb, [Vector((x, -Y, 2.0)), Vector((x, -Y, 1.84))], .009, FS_DARK)
        with tint(mb, '#A8B4C4'): plank(mb, R, (x, -Y, 1.84-h/2), (w, .014, h), long=2)
        with tint(mb, FS_WOOD[1]): plank(mb, R, (x, -Y, 1.88), (w+.08, .04, .07), long=0)
        for i in range(L3(8, 4, 0)): fs_bone(mb, R, [(x+w/2, -Y, 1.80-i*h/9), (x+w/2+.035, -Y, 1.77-i*h/9)], (.012, .002), 2)
    fs_beam(mb, R, (-1.7, Y-.12, 1.78), (1.0, Y-.12, 1.78), .04)
    for i in range(L3(14, 9, 5)):                                                                    # attrezzi alla parete
        x = -1.6+2.5*i/L3(13, 8, 4); z = 1.74; l = R.uniform(.24, .44)
        with tint(mb, R.choice(FS_WOOD)): plank(mb, R, (x, Y-.18, z-l/2), (.045, .035, l), long=2)
        with tint(mb, '#525A6A'): plank(mb, R, (x+(.04 if i % 3 == 1 else 0), Y-.19, z-l if i % 2 else z-.05), (.14 if i % 3 else .09, .05, .08), long=0)
    fs_counter(mb, R, -1.6, 1.55, -.05, .90, .62)
    for i in range(L3(120, 45, 8)):                                                                  # trucioli sul banco e a terra
        bench = i % 3 == 0; x, y, z = (R.uniform(-1.5, -.2), R.uniform(-.3, .2), .975) if bench else (R.gauss(-.7 if i % 2 else 1.0, .42), R.gauss(-1.72, .14), .10)
        a = R.uniform(0, 6.28); r_ = R.uniform(.03, .06)
        cord(mb, [Vector((x+math.cos(a+k*1.1)*r_*(1-k*.1), y+math.sin(a+k*1.1)*r_*(1-k*.1), z+.012*math.sin(k*1.4)+.012)) for k in range(5)], .010, R.choice(('#E0C494', '#D0AC78')))
    for x, y, a in ((.0, -.1, 15), (.45, .08, -40), (.85, -.12, 70), (1.2, .05, 10)):
        with put(mb, x, y, .98, a): rod(mb, R, (-.16, 0, 0), (.08, 0, 0), .017); stone_(mb, R, (.12, 0, -.02), (.11, .07, .05), 0, '#4E566C')
    with tint(mb, '#A8B4C4'): plank(mb, R, (.45, -.22, .965), (.42, .14, .016), long=0)
    for i in range(3): roll(mb, R, (-.9+.14*i, .75, 1.08+.06*(i % 2)), .9, .09, '#B8A078', False, 8*i, 2)
    fs_basket(mb, R, -1.45, -.05, .95, .17, '#A8865C', 10); fs_stool(mb, R, .2, .72)
    with put(mb, -.45, -1.22, .07, 6):                                                               # la slitta
        for sg in (-1, 1):
            fs_runner(mb, R, [(-1.05, sg*.33, .26), (-.85, sg*.33, .07), (0, sg*.33, .045), (.80, sg*.33, .07), (1.12, sg*.33, .22), (1.22, sg*.33, .46), (1.08, sg*.33, .62)], '#8A6440', .055)
            for x in (-.75, -.2, .35, .85): woody(mb, R, [(x, sg*.33, .07), (x, sg*.29, .34)], .035, .030, FS_OLD, n=7, tip=False); fl_lash(mb, (x, sg*.30, .32), (0, 0, 1), .045, 3, .012, FS_ROPE)
            fs_runner(mb, R, [(-1.0, sg*.29, .36), (0, sg*.29, .37), (.85, sg*.29, .38), (1.10, sg*.31, .55)], '#96744E', .038)
        for i in range(8):
            with tint(mb, R.choice(wood)): plank(mb, R, (-.85+.235*i, 0, .39), (.17, .66, .035), long=1)
        for x in (-.75, .85, 1.14): fs_beam(mb, R, (x, -.36, .30 if x < 1 else .46), (x, .36, .30 if x < 1 else .46), .035)
        cord(mb, [Vector((1.15, -.3, .5)), Vector((1.35, -.12, .2)), Vector((1.36, .12, .2)), Vector((1.15, .3, .5))], .02, '#A8402C')
        roll(mb, R, (.55, 0, .50), .55, .09, '#C4B49A', True, 90)
    for i in range(6):                                                                               # pattini appoggiati al fianco destro
        y = -1.15+.19*i; fs_runner(mb, R, [(2.48+.02*i, y, .05), (2.24, y, .75), (2.04, y+.02, 1.45), (1.98, y+.02, 1.85), (2.08, y+.03, 2.05), (2.28, y+.03, 2.02)], wood[i % 3], .042)
    fs_beam(mb, R, (2.14, -1.3, 1.15), (2.16, .1, 1.15), .03)
    for i in range(5): fs_runner(mb, R, [(1.0+.03*i, -1.72+.09*i, .11), (1.7, -1.70+.09*i, .13+.03*(i % 2)), (2.2, -1.62+.08*i, .35), (2.3, -1.55+.08*i, .85+.05*i)], '#C0A070', .030)
    for i in range(7):
        with put(mb, 1.85+R.uniform(-.06, .06), -1.78+.02*(i % 3), .12+.055*(i//2), R.uniform(-9, 9)), tint(mb, R.choice(wood)): plank(mb, R, (0, .14*(i % 2)-.07, 0), (1.0, .13, .05), long=0)
    for x in (-2.38, -1.78): fs_post(mb, R, x, -1.55, .72, .055, lashes=(1,))
    fs_beam(mb, R, (-2.48, -1.55, .66), (-1.68, -1.55, .66), .045)
    for i in range(4):
        x = -2.3+.17*i; woody(mb, R, [(x, -1.62, .80), (x+.02, -1.60, .30)], .024, .022, FS_OLD, n=7, tip=False); stone_(mb, R, (x, -1.62, .74), (.14, .09, .10), 0, '#4E566C')
    fs_basket(mb, R, -2.15, -.95, .07, .23, '#A8865C', 16); fs_basket(mb, R, 1.05, -1.55, .07, .25, '#8E3A2C', 18); fs_coil(mb, R, 1.05, -1.55, .30, .24, '#A8402C', True, 5)
    with tint(mb, '#3E4658'): lathe(mb, [(0, 0, .7), (.12, .01, .9), (.14, .22, 1.1), (.11, .22, .5), (0, .18, .4)], PLASTER, (1.48, -1.82, .07), n=L3(12, 8, 6))
    fs_lantern(mb, R, 1.35, -Y+.05, 1.96)
    return mb, [((-1.7, -.4, 0), (1.65, .3, 1.0), 'rot', 0), ((-X-.1, Y-.2, 0), (X+.1, Y+.1, 2.2), 'rot', 0), ((-1.55, -1.65, 0), (.8, -.8, .55), 'rot', 0), ((X-.12, -.3, 0), (2.5, Y, 1.9), 'rot', 0), ((1.0, -1.9, 0), (2.45, -1.0, .6), 'rot', 0), ((-X-.12, -Y-.12, 0), (-X+.12, -Y+.12, 2.1), 'rot', 0)]
FLOE_SHOPS_PIECES = {n_: no_skirt(f_) for n_, f_ in (("floe_shop_furs", floe_shop_furs), ("floe_shop_bone", floe_shop_bone), ("floe_shop_oils", floe_shop_oils), ("floe_shop_sleds", floe_shop_sleds))}
