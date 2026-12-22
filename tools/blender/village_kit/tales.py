# Segni di chi ci abita: per ogni edificio due o tre cose sue, in posti scelti a mano. Coordinate Blender dell'edificio.
def laundry(mb, R, a, b, items):
    """Panni stesi fra due punti: corda molle e capi diversi (camicia, lenzuolo, calze)."""
    a, b = Vector(a), Vector(b); L = (b-a).length; P_ = lambda t: a+(b-a)*t-Vector((0, 0, .10*L*.35*math.sin(math.pi*t))); cord(mb, [P_(i/8) for i in range(9)], .010); X = (b-a).normalized(); N_ = Vector((X.y, -X.x, 0)); t = .08
    for kind, col, w, h in items:
        w_ = w/L; m, k = L3(6, 4, 2), L3(5, 3, 2); sd = R.uniform(0, 9); prof = {'camicia': lambda v: 1.5 if v < .30 else .95, 'calze': lambda v: .55, 'telo': lambda v: 1}[kind]
        with tint(mb, col):
            for piece in ((-.27, .27) if kind == 'calze' else (0,)):
                g = lambda i, j: P_(t+w_*(.5+piece+(i/m-.5)*prof(j/k)*(.5 if piece else 1)))-Vector((0, 0, h*j/k))+N_*(.05*math.sin(i*1.9+sd)*(j/k)+.03*n3((i, j, sd), .8))
                vs = [g(i, j) for i in range(m+1) for j in range(k+1)]; F = [(i*(k+1)+j, i*(k+1)+j+1, (i+1)*(k+1)+j+1, (i+1)*(k+1)+j) for i in range(m) for j in range(k)]; mb.add(vs, F+[f[::-1] for f in F], [uv(PLASTER, .1+.08*i, .1+.1*j) for i in range(m+1) for j in range(k+1)], [(.80 if (i+int(sd)) % 3 == 0 else 1.) for i in range(m+1) for j in range(k+1)], smooth=False)
        t += w_*1.12+.05
        if t > .9: break
def draped(mb, R, x, y, z, w, h, col, stripe=None):
    """Coperta appoggiata su una ringhiera: scende dai due lati."""
    n = L3(10, 5, 3); f = lambda i, v: Vector((x-w/2+w*i/n+.02*math.sin(i*2.1+v*3), y+(-.075-.015*math.sin(i*1.7) if v > 0 else .075+.012*math.cos(i*1.5)), z+.06-abs(v)*h*(1 if v > 0 else .55)*(1+.05*math.sin(i*1.3))))
    V = (-1, -.5, -.02, .02, .35, .7, 1); vs = [f(i, v) for i in range(n+1) for v in V]; q = len(V); F = [(i*q+j, i*q+j+1, (i+1)*q+j+1, (i+1)*q+j) for i in range(n) for j in range(q-1)]; c = hx(col); s_ = hx(stripe or col); mb.t = None
    mb.add(vs, F+[g[::-1] for g in F], [uv(PLASTER, .1+.05*i, .1+.1*j) for i in range(n+1) for j in range(q)], [tuple(a*(.78 if i % 3 == 1 else 1) for a in (s_ if j in (4,) else c)) for i in range(n+1) for j in range(q)], smooth=False)
def bunches(mb, R, a, b, k, cols=('#7E8F4E', '#A98A4A', '#8C6A86')):
    """Mazzi di erbe o cipolle legati a testa in giu' lungo una trave."""
    a, b = Vector(a), Vector(b)
    for i in range(k):
        p = a+(b-a)*(i+.5)/k; col = cols[i % len(cols)]; cord(mb, [p, p-Vector((0, 0, .10))], .008)
        with tint(mb, col):
            for _ in range(L3(16, 7, 3)): q = p+Vector((R.gauss(0, .055), R.gauss(0, .035), -R.uniform(.28, .46))); s_ = Vector((R.uniform(-1, 1), R.uniform(-1, 1), 0)).normalized()*L3(.022, .035, .06); m = p.lerp(q, .6); v = [p-Vector((0, 0, .09)), m+s_, q, m-s_]; mb.add(v, [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .3+.1*z, .4) for z in range(4)], [.6, .9, 1.05, .85], smooth=False)
def slate_board(mb, R, col='#3E4644'):
    """Lavagna dei conti: tacche a gesso a gruppi di cinque, un gruppo mai chiuso."""
    with tint(mb, '#8A6A4C'): [plank(mb, R, c, s_) for c, s_ in (((0, -.03, 0), (.62, .05, .05)), ((0, -.03, .78), (.62, .05, .05)))]; [plank(mb, R, (sg*.29, -.03, .39), (.05, .05, .82), long=2) for sg in (-1, 1)]
    with tint(mb, col): quad(mb, [(-.27, -.025, .02), (.27, -.025, .02), (.27, -.025, .76), (-.27, -.025, .76)], PLASTER, .95)
    if C.lod: return
    with tint(mb, '#EDE6D4'):
        for r_ in range(4):
            for g in range(2 if r_ < 3 else 1):
                for i in range(4 if r_ < 3 else 2): x, z = -.20+.23*g+.035*i, .66-.17*r_; mb.add([(x, -.031, z-.05), (x+.011, -.031, z-.05), (x+.016, -.031, z+.05), (x+.004, -.031, z+.05)], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
                if r_ < 3: x, z = -.215+.23*g, .66-.17*r_; mb.add([(x, -.032, z-.035), (x+.15, -.032, z+.03), (x+.15, -.032, z+.042), (x, -.032, z-.023)], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
def boots(mb, R, x, y, col='#6A4A34'):
    for i, rz in enumerate((-8, 14)):
        with put(mb, x+.17*i, y, 0, rz), tint(mb, col): lathe(mb, [(.055, .06, .7), (.060, .20, .9), (.068, .34, 1.), (.060, .345, .5), (0, .30, .25)], PLASTER, n=L3(8, 6, 4)); chunk(mb, R, (0, -.07, .05), (.12, .27, .11), False, False)
def tale_inn(mb, R):
    X, Y = 3.3, 2.55; yb, zu = -Y-1.12, 2.85; draped(mb, R, -1.05, yb, zu+.98, .85, .62, '#C46A5A', '#E8C978'); draped(mb, R, -.15, yb, zu+.98, .5, .75, '#6E9A8E', '#D9D0A8')
    for x, y, s_, p in ((-3.25, -Y-.62, 1.1, True), (-2.85, -Y-.55, .75, True), (1.55, -Y-.60, 1., False), (.55, -Y-.62, .8, True)):
        with put(mb, x, y, zu+.03): merge(mb, pot(R, s_, p))
    with put(mb, 2.12, -Y-.40, .02, 0, -14): slate_board(mb, R)
    bunches(mb, R, (-3.2, yb+.35, 2.72), (-1.9, yb+.35, 2.72), 5, ('#C98A4A', '#E3D3B0', '#A5603E')); boots(mb, R, -2.75, -Y-.32)
def tale_twin(mb, R):
    with on_drum(mb, 2.36, 236): s_game(mb, R, 0)
    with on_drum(mb, 2.36, 202): s_wash(mb, R, 0)
    with put(mb, 3.15, .25, 0), on_drum(mb, 1.86, 318): s_boots(mb, R, 0)
def tale_herbalist(mb, R):
    q = 2.35*math.cos(math.pi/8)+.12
    with on_drum(mb, q, 247.5): s_mortar(mb, R, .1)
    with on_drum(mb, q, 112.5): s_herbs(mb, R, 0)
    with on_drum(mb, q, 67.5): s_skep(mb, R, 0)
def tale_cartwright(mb, R):
    with put(mb, 3.4, 2.18, 0, 180): cart_wheel(mb, R, 1.6); s_staves(mb, R, 3.6)
    with put(mb, 3.4, -2.27, 0): s_slate(mb, R, -.45)
TALES = {'inn': tale_inn, 'house_twin': tale_twin, 'shop_herbalist': tale_herbalist, 'shop_cartwright': tale_cartwright}
# ---------- oggetti di mestiere e di casa, da appoggiare al muro: stesso riferimento di PROPS (X lungo il muro, fuori verso -Y)
def _disc(mb, R, x, y, z, r, h, col, k=1.): 
    with put(mb, x, y, z), tint(mb, col): lathe(mb, [(r*.8, 0, .7), (r, h*.35, 1.), (r*.8, h*.8, 1.05), (0, h, 1.1)], PLASTER, n=L3(9, 6, 5))
def _strip(mb, pts, w, col, up=Vector((0, 0, 1))):
    """Nastro piatto a due facce lungo una linea."""
    vs = [p+up*(s_*w/2) for p in pts for s_ in (-1, 1)]; F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(pts)-1)]
    with tint(mb, col): mb.add(vs, F+[f[::-1] for f in F], [uv(IRON, .4, .5)]*len(vs), [1., 1.15]*len(pts), smooth=False)
def stool(mb, R, x, y, h=.44, r=.19, col='#A07C54'):
    with tint(mb, col):
        for k in range(3): a = 2.1*k+R.uniform(0, .5); log(mb, R, (x+math.cos(a)*r*.95, y+math.sin(a)*r*.95, 0), (x+math.cos(a)*r*.6, y+math.sin(a)*r*.6, h), .024, wob=.1, seg=1)
    with put(mb, x, y, h-.01): log(mb, R, (0, 0, 0), (0, 0, .05), r, r*.97, wob=.06, seg=1)
def s_peel(mb, R, x):
    log(mb, R, (x-.10, -.42, .02), (x+.05, -.07, 1.62), .022, .02, wob=.08); 
    with put(mb, x+.07, -.055, 1.80, 0, -10): plank(mb, R, (0, 0, 0), (.34, .025, .46), long=2)
    log(mb, R, (x+.22, -.36, .02), (x+.16, -.06, 1.3), .018, wob=.1); chunk(mb, R, (x+.16, -.07, 1.36), (.20, .10, .22), False, False)
def s_bread(mb, R, x):
    for sg in (-1, 1): [log(mb, R, (x+sg*.42, y, 0), (x+sg*.42, y, 1.02), .026, wob=.08, seg=1) for y in (-.10, -.42)]
    for z in (.30, .62, .94):
        plank(mb, R, (x, -.26, z), (.92, .40, .03))
        for i in range(4): _disc(mb, R, x-.31+.205*i+R.uniform(-.02, .02), -.26+R.uniform(-.05, .05), z+.015, R.uniform(.075, .10), R.uniform(.09, .12), R.choice(('#C98A48', '#B87438', '#D9A560')))
def s_shoes(mb, R, x):
    with put(mb, x, -.04, 1.45): plank(mb, R, (0, 0, 0), (1.05, .05, .17))
    for i in range(5): c = Vector((x-.40+.20*i, -.085, 1.36-.02*(i % 2))); _strip(mb, [c+Vector((math.sin(a)*.072, -.004*k, -math.cos(a)*.085)) for k, a in enumerate(2.4*(q/7*2-1) for q in range(8))], .026, '#6B6B72', Vector((0, -1, 0)))
    for i in range(3): log(mb, R, (x-.3+.3*i, -.40-.05*i, .03), (x-.3+.3*i+.05, -.08, .95+.15*i), .016, wob=.08, seg=1)
def s_scythes(mb, R, x):
    for i, t in enumerate((-.22, .16)):
        a, b = Vector((x+t, -.36, .02)), Vector((x+t+.10, -.07, 1.62)); log(mb, R, a, b, .022, wob=.12); _strip(mb, [b+Vector((-.02-.62*u, -.02, .02-.20*u*u)) for u in (0, .2, .4, .6, .8, 1)], .055, '#9AA0A4')
        log(mb, R, a.lerp(b, .55), a.lerp(b, .55)+Vector((0, -.14, .02)), .014, seg=1)
    a, b = Vector((x+.42, -.38, .02)), Vector((x+.36, -.07, 1.5)); log(mb, R, a, b, .02, wob=.1); [log(mb, R, b+Vector((k*.07, 0, -.02)), b+Vector((k*.10, -.02, .30)), .010, .005, seg=1) for k in (-1, 0, 1)]
def s_skeins(mb, R, x):
    for sg in (-1, 1): log(mb, R, (x+sg*.52, -.22, 0), (x+sg*.52, -.22, 1.55), .03, wob=.08)
    log(mb, R, (x-.60, -.22, 1.52), (x+.60, -.22, 1.52), .026, wob=.06)
    for i, col in enumerate(('#3F6FA0', '#C2503F', '#D9A33C', '#6A8F54', '#7D4F86')):
        c = x-.40+.20*i; L = R.uniform(.50, .72)
        with tint(mb, col):
            for k in range(L3(5, 3, 2)): o = -.05+.10*k/L3(4, 2, 1); [log(mb, R, (c+o, -.22+s_*.035, 1.53), (c+o*.6, -.22+s_*.03, 1.53-L), .020, .024, wob=.15, seg=2, ends=(0, 1)) for s_ in (-1, 1)]
def s_shards(mb, R, x):
    for i in range(L3(22, 10, 5)):
        c = Vector((x+R.gauss(0, .20), -.28+R.gauss(0, .10), R.uniform(.01, .16))); a, b = [Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, .7))).normalized()*R.uniform(.06, .12) for _ in (0, 1)]; k = [c-a*.5, c+b*.5, c+a*.6, c-b*.4]; mb.add(k, [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(TERRA, .3+.1*q, .5) for q in range(4)], [R.uniform(.7, 1.05)]*4, smooth=False)
    with put(mb, x+.12, -.30, .10, 30, 74): merge(mb, pot(R, .85))
def s_herbs(mb, R, x):
    for sg in (-1, 1): log(mb, R, (x+sg*.55, -.34, 0), (x+sg*.42, -.07, 1.62), .024, wob=.1)
    for z, y in ((1.50, -.10), (1.02, -.18)): log(mb, R, (x-.56, y, z), (x+.56, y, z), .016, wob=.1, seg=2); bunches(mb, R, (x-.44, y-.01, z), (x+.44, y-.01, z), 4)
def s_skep(mb, R, x):
    for sg in (-1, 1): log(mb, R, (x+sg*.26, -.32, 0), (x+sg*.26, -.32, .40), .06, wob=.12, seg=1)
    plank(mb, R, (x, -.32, .42), (.78, .46, .05))
    with put(mb, x, -.32, .445): lathe(mb, [(.23, .0, .7)]+[(.24*math.sqrt(max(0, 1-(k/8)**2.4))+.012*(k % 2), .055*k, .82+.2*(k % 2)) for k in range(1, 8)]+[(0, .44, 1.)], THATCH, n=L3(14, 9, 6))
    with tint(mb, '#2E241C'): quad(mb, [(x-.045, -.572, .455), (x+.045, -.572, .455), (x+.035, -.565, .52), (x-.035, -.565, .52)], PLASTER, .6)
def s_game(mb, R, x):
    stool(mb, R, x-.46, -.36); stool(mb, R, x+.46, -.34, .40, .17, '#7E8F72'); stool(mb, R, x, -.32, .52, .23)
    with put(mb, x, -.32, .575, 12):
        for i in range(4):
            for j in range(4):
                with tint(mb, '#E4D3AC' if (i+j) % 2 else '#6E4A34'): X, Y = -.15+.075*i, -.15+.075*j; quad(mb, [(X, Y, 0), (X+.075, Y, 0), (X+.075, Y+.075, 0), (X, Y+.075, 0)], PLASTER, 1.)
    [_disc(mb, R, x+R.uniform(-.12, .12), -.32+R.uniform(-.12, .12), .576, .022, .02, R.choice(('#F0E8D4', '#8E3F36'))) for _ in range(7)]
def s_antlers(mb, R, x):
    with put(mb, x, -.04, 1.55): plank(mb, R, (0, 0, 0), (.24, .05, .34), long=2)
    with tint(mb, '#D8C8A4'):
        for sg in (-1, 1):
            P_ = [Vector((x+sg*.05, -.08, 1.60)), Vector((x+sg*.22, -.16, 1.72)), Vector((x+sg*.30, -.20, 1.92)), Vector((x+sg*.24, -.17, 2.10))]; [log(mb, R, a, b, .022-.005*i, .018-.005*i, seg=1) for i, (a, b) in enumerate(zip(P_, P_[1:]))]; log(mb, R, P_[1], P_[1]+Vector((sg*.02, -.13, .12)), .014, .005, seg=1); log(mb, R, P_[2], P_[2]+Vector((sg*.15, -.04, .10)), .013, .005, seg=1)
def s_hide(mb, R, x):
    """Telaio con una pelle tesa ad asciugare."""
    c = [Vector((x-.5, -.40, .04)), Vector((x+.5, -.40, .04)), Vector((x+.46, -.08, 1.55)), Vector((x-.46, -.08, 1.55))]; [log(mb, R, a, b, .028, wob=.1) for a, b in zip(c, c[1:]+c[:1])]; m = sum(c, Vector())/4; O = [m+(c[0]-m)*0+Vector((math.cos(t)*k*.33, -math.sin(t)*k*-.115, math.sin(t)*k*.54)) for t, k in ((2*math.pi*i/14, (1.05, .80, .92, 1.10, .86, .78, 1.0)[i % 7]) for i in range(14))]
    with tint(mb, '#C29A6C'): mb.add([m+Vector((0, -.05, 0))]+O, [(0, 1+i, 1+(i+1) % 14) for i in range(14)]+[(0, 1+(i+1) % 14, 1+i) for i in range(14)], [uv(PLASTER, .5+.02*i, .5) for i in range(15)], [1.1]+[.78]*14, smooth=False)
    [cord(mb, [p, m+(p-m)*1.28], .006) for p in O[::2]]
def s_cradle(mb, R, x):
    for sg in (-1, 1): plank(mb, R, (x+sg*.38, -.34, .30), (.04, .40, .38), long=1); log(mb, R, (x+sg*.36, -.54, .06), (x+sg*.36, -.14, .06), .03, wob=.2, seg=2)
    for sg in (-1, 1): plank(mb, R, (x, -.34+sg*.17, .27), (.76, .03, .26), Matrix.Rotation(sg*.18, 4, 'X'))
    with put(mb, x, -.34, .30), tint(mb, '#D9C9A6'): lathe(mb, [(.0, .0, .6), (.17, .02, .8), (.15, .10, 1.), (0, .15, 1.)], PLASTER, n=L3(10, 7, 5))
    with put(mb, x+.10, -.34, .34), tint(mb, '#7FA0A6'): sheet(mb, lambda u, v: Vector((-.40+.52*u, -.17+.34*v, .10*math.sin(math.pi*v)+.012*math.sin(u*14))), L3(8, 4, 2), L3(5, 3, 2), PLASTER, lambda u, v: .8+.2*(int(u*6) % 2))
def s_toy(mb, R, x):
    """Cavallino a rotelle, lasciato fuori."""
    with put(mb, x, -.32, 0, R.uniform(-35, 35)):
        plank(mb, R, (0, 0, .09), (.42, .16, .03)); 
        with tint(mb, '#5F8E8A'): [log(mb, R, (sx*.15, -.10, .055), (sx*.15, .10, .055), .055, wob=.03, seg=1) for sx in (-1, 1)]
        with tint(mb, '#C9803E'): log(mb, R, (-.13, 0, .32), (.12, 0, .33), .070, .075, wob=.05, seg=2); [log(mb, R, (sx*.11, sy*.04, .10), (sx*.10, sy*.03, .30), .020, seg=1) for sx in (-1, 1) for sy in (-1, 1)]; log(mb, R, (.10, 0, .34), (.19, 0, .52), .045, .040, wob=.05, seg=1); log(mb, R, (.17, 0, .53), (.30, 0, .47), .042, .028, seg=1)
        with tint(mb, '#8E3F36'): log(mb, R, (-.15, 0, .35), (-.24, 0, .20), .018, .008, seg=1); log(mb, R, (.07, 0, .43), (.16, 0, .58), .018, seg=1)
def s_peppers(mb, R, x):
    for i in range(3):
        t = x-.26+.26*i; log(mb, R, (t, .02, 1.88), (t, -.09, 1.90), .014, seg=1); cord(mb, [Vector((t, -.08, 1.89-.1*k)) for k in range(8)], .006)
        with tint(mb, ('#B8392C', '#D9A23C', '#C9552E')[i]):
            for k in range(L3(22, 10, 5)): p = Vector((t+R.gauss(0, .028), -.08+R.gauss(0, .02), 1.84-.68*k/L3(22, 10, 5))); log(mb, R, p, p+Vector((R.uniform(-.06, .06), R.uniform(-.05, .02), -.09)), .017, .006, seg=1)
def s_lute(mb, R, x):
    stool(mb, R, x-.24, -.38)
    with put(mb, x+.16, -.24, .30, 0, -14, 6):
        with tint(mb, '#C08A4E'):
            m = L3(14, 9, 6); O = [(math.cos(t)*.17*(1-.22*math.sin(t)), math.sin(t)*.24) for t in (2*math.pi*i/m for i in range(m))]; mb.add([(a, -.05, b) for a, b in O]+[(a*.96, .02, b*.96) for a, b in O]+[(0, .10, 0)], [tuple(range(m))]+[(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)]+[(m+i, 2*m, m+(i+1) % m) for i in range(m)], [uv(W_PAINT[1], .5+a, .5+b) for a, b in O]*2+[uv(W_PAINT[1], .5, .5)], [1.05]*m+[.8]*m+[.6], smooth=False)
        with tint(mb, '#2E241C'): mb.add([(.045*math.cos(t), -.053, .03+.045*math.sin(t)) for t in (2*math.pi*i/9 for i in range(9))], [tuple(range(9))], [uv(PLASTER, .5, .5)]*9, [.6]*9, smooth=False)
        plank(mb, R, (0, -.04, .50), (.045, .035, .58), long=2); plank(mb, R, (0, -.02, .83), (.075, .03, .13), Matrix.Rotation(-.5, 4, 'X'), long=2)
def s_canes(mb, R, x):
    """Tre bastoni di tre altezze: gli anziani sono dentro."""
    for t, h, col in ((-.16, 1.08, '#8A6A4C'), (.02, .98, '#5F4632'), (.18, 1.18, '#A98A64')):
        with tint(mb, col): a, b = Vector((x+t*1.5, -.36, .01)), Vector((x+t, -.07, h)); log(mb, R, a, b, .020, .017, wob=.2, seg=4); log(mb, R, b, b+Vector((.11, -.02, .03)), .020, .016, wob=.2, seg=1)
def s_candles(mb, R, x):
    """Ciotola delle offerte con candele consumate e spighe."""
    with put(mb, x, -.34, 0): stone(mb, R, -.32, .0, .64, .34, .30, y=.16)
    with put(mb, x, -.34, .33): merge(mb, basket(R, .17, .08)); [log(mb, R, (R.gauss(0, .07), R.gauss(0, .05), .05), (R.gauss(0, .14), R.gauss(0, .09), .30), .006, .012, seg=1) for _ in range(L3(12, 6, 3))]
    for t, h in ((-.24, .13), (-.17, .07), (.23, .10), (.28, .16)):
        with put(mb, x+t, -.36, .32), tint(mb, '#EFE2BE'): lathe(mb, [(.032, 0, .8), (.026, .02, 1.), (.024, h, 1.05), (0, h-.006, .8)], PLASTER, n=L3(7, 5, 4))
def s_saddle(mb, R, x):
    for sg in (-1, 1): [log(mb, R, (x+sg*.34, -.36+k*.20, 0), (x+sg*.34, -.36, .78), .03, wob=.1, seg=1) for k in (-1, 1)]
    log(mb, R, (x-.44, -.36, .80), (x+.44, -.36, .80), .055, wob=.06)
    with tint(mb, '#7A4A2E'): sheet(mb, lambda u, v: Vector((x-.26+.52*u, -.36-.30*math.sin((v-.5)*2.6), .90+.07*(2*u-1)**2-.34*(1-math.cos((v-.5)*2.6)))), L3(8, 4, 2), L3(9, 5, 3), PLASTER, lambda u, v: .75+.35*abs(2*u-1), flip=True); sheet(mb, lambda u, v: Vector((x-.26+.52*u, -.36-.30*math.sin((v-.5)*2.6), .89+.07*(2*u-1)**2-.34*(1-math.cos((v-.5)*2.6)))), L3(8, 4, 2), L3(9, 5, 3), PLASTER, .5)
    with tint(mb, '#A8443A'): sheet(mb, lambda u, v: Vector((x-.33+.66*u, -.36-.34*math.sin((v-.5)*2.9), .865-.40*(1-math.cos((v-.5)*2.9)))), L3(8, 4, 2), L3(9, 5, 3), PLASTER, lambda u, v: .8+.3*(int(v*7) % 2), flip=True)
def s_hoops(mb, R, x):
    for i, (t, r) in enumerate(((-.12, .42), (.10, .36), (.24, .27))): c = Vector((x+t, -.10-.10*i, r+.02)); q = Matrix.Rotation(-.22, 3, 'X'); _strip(mb, [c+q @ Vector((math.cos(a)*r, 0, math.sin(a)*r)) for a in (2*math.pi*k/L3(18, 10, 7) for k in range(L3(19, 11, 8)))], .045, '#77757A', Vector((0, -1, 0)))
def s_staves(mb, R, x):
    for i in range(9): h = R.uniform(.92, 1.0); a = -.32+.07*i; plank(mb, R, (x+a, -.20-.03*(i % 3), h/2), (.085, .022, h), Matrix.Rotation(-.16, 4, 'X') @ Matrix.Rotation(R.uniform(-.05, .05), 4, 'Y'), long=2, bev=.006)
def s_frame(mb, R, x):
    """Infissi finiti a meta', in attesa di vetro."""
    for t, y, col, h in ((-.12, -.20, '#D9B482', 1.15), (.14, -.32, '#B98E5E', .92)):
        with put(mb, x+t, y, .03, 0, -9), tint(mb, col): [plank(mb, R, (sg*.30, 0, h/2), (.07, .05, h), long=2) for sg in (-1, 0, 1)]; [plank(mb, R, (0, 0, h*q), (.66, .05, .07)) for q in (.03, .5, .97)]
def s_scales(mb, R, x):
    log(mb, R, (x, -.42, 0), (x, -.42, 1.55), .045, wob=.08); plank(mb, R, (x, -.42, .03), (.5, .34, .06)); log(mb, R, (x-.42, -.42, 1.46), (x+.42, -.42, 1.56), .020, wob=.05, seg=1)
    for sg, z in ((-1, 1.46), (1, 1.56)):
        c = Vector((x+sg*.41, -.42, z-.62)); [cord(mb, [Vector((x+sg*.41, -.42, z)), c+Vector((math.cos(a)*.15, math.sin(a)*.15, 0))], .006) for a in (0, 2.1, 4.2)]
        with put(mb, *c), tint(mb, '#A8874A'): lathe(mb, [(0, -.04, .7), (.12, -.025, .8), (.165, .01, 1.1), (.12, -.005, .8), (0, -.02, .7)], PLASTER, n=L3(10, 7, 5))
    sack(mb, R, x-.41, -.42+0, .30); 
def s_wash(mb, R, x):
    with put(mb, x-.20, -.34, 0): merge(mb, basket(R, .27, .28)); [_disc(mb, R, R.uniform(-.10, .10), R.uniform(-.10, .10), .20+.05*i, .15, .10, c) for i, c in enumerate(('#EDE4D0', '#7FA0A6', '#D9A58E'))]
    with put(mb, x+.36, -.20, .02, 0, -13), tint(mb, '#C9A87A'): [plank(mb, R, (0, 0, .30+.075*k), (.30, .035, .05)) for k in range(7)]; [plank(mb, R, (sg*.17, 0, .42), (.045, .045, .84), long=2) for sg in (-1, 1)]
def s_cage(mb, R, x):
    log(mb, R, (x, .03, 1.86), (x, -.32, 1.90), .020, wob=.08, seg=2); cord(mb, [Vector((x, -.28, 1.89)), Vector((x, -.28, 1.74))], .007); n = L3(12, 8, 6)
    with tint(mb, '#B79A5E'):
        for i in range(n): a = 2*math.pi*i/n; c, s_ = math.cos(a), math.sin(a); P_ = [Vector((x+c*r, -.28+s_*r, z)) for r, z in ((.13, 1.36), (.135, 1.58), (.09, 1.69), (.0, 1.745))]; [log(mb, R, p, q, .005, seg=1, ends=(0, 0)) for p, q in zip(P_, P_[1:])]
        with put(mb, x, -.28, 1.33): lathe(mb, [(.145, 0, .7), (.145, .03, 1.), (0, .032, .8)], PLASTER, n=L3(12, 8, 6))
    with tint(mb, '#D9A23C'): chunk(mb, R, (x, -.28, 1.45), (.06, .10, .08), False, False); chunk(mb, R, (x, -.33, 1.50), (.045, .05, .05), False, False)
def s_books(mb, R, x):
    stool(mb, R, x, -.32, .46, .22)
    for i, c in enumerate(('#8E3F36', '#4F6E7A', '#B98A3C', '#5E7A4E')):
        with put(mb, x+R.uniform(-.02, .02), -.32, .52+.048*i, R.uniform(-20, 20)), tint(mb, c): plank(mb, R, (0, 0, 0), (.27, .20, .042), bev=.005)
    log(mb, R, (x+.04, -.30, .70), (x+.13, -.24, .92), .004, .014, seg=1)
def s_spin(mb, R, x):
    """Filatoio con la matassa ancora sul fuso."""
    with put(mb, x-.10, -.30, .46): wheel(mb, R, .34, .045)
    plank(mb, R, (x+.08, -.30, .40), (.95, .16, .05)); [log(mb, R, (x+a, -.30+b, 0), (x+a*.8, -.30+b*.4, .40), .024, seg=1) for a, b in ((-.40, -.12), (-.40, .12), (.48, 0))]
    log(mb, R, (x+.42, -.30, .40), (x+.42, -.30, 1.12), .020, wob=.08, seg=2)
    with put(mb, x+.42, -.30, .90), tint(mb, '#E9DFC6'): lathe(mb, [(.02, 0, .8), (.09, .06, 1.), (.075, .20, 1.05), (.0, .32, 1.)], PLASTER, n=L3(9, 6, 5))
    cord(mb, [Vector((x+.36, -.30, .98)), Vector((x+.16, -.30, .74))], .005)
def s_boots(mb, R, x): boots(mb, R, x-.09, -.26, R.choice(('#6A4A34', '#4F3E34', '#8A5A3A')))
def s_mortar(mb, R, x):
    stool(mb, R, x, -.32, .50, .22)
    with put(mb, x, -.32, .555), tint(mb, '#A9A49A'): lathe(mb, [(.09, 0, .7), (.07, .03, .7), (.125, .17, 1.), (.095, .165, .6), (0, .07, .4)], PLASTER, n=L3(10, 7, 5))
    log(mb, R, (x+.02, -.32, .64), (x+.13, -.27, .84), .018, .014, seg=1); [_disc(mb, R, x-.15+.30*k, -.40, .555, .05, .035, c) for k, c in enumerate(('#C2503F', '#D9A33C'))]
def s_slate(mb, R, x):
    with put(mb, x, -.24, .02, 0, -13): slate_board(mb, R)
PROPS.update({k: (w, d, h, f, c) for k, w, d, h, f, c in (('peel', .55, .5, 2.0, s_peel, 0), ('bread', 1.05, .55, 1.15, s_bread, 1), ('shoes', 1.15, .5, 1.6, s_shoes, 0), ('scythes', 1.35, .5, 1.75, s_scythes, 0), ('skeins', 1.3, .4, 1.65, s_skeins, 0), ('shards', .8, .5, .45, s_shards, 0), ('herbs', 1.25, .45, 1.7, s_herbs, 0),
    ('skep', .85, .62, .95, s_skep, 1), ('game', 1.35, .62, .65, s_game, 0), ('antlers', .75, .3, 2.1, s_antlers, 0), ('hide', 1.15, .5, 1.65, s_hide, 0), ('cradle', .9, .6, .6, s_cradle, 0), ('toy', .6, .55, .65, s_toy, 0), ('peppers', .8, .2, 1.95, s_peppers, 0), ('lute', .8, .62, 1.2, s_lute, 0), ('canes', .65, .45, 1.2, s_canes, 0), ('candles', .75, .55, .7, s_candles, 1),
    ('saddle', 1., .75, 1.05, s_saddle, 1), ('hoops', .95, .45, .9, s_hoops, 0), ('staves', .8, .4, 1.05, s_staves, 0), ('frame', .95, .5, 1.2, s_frame, 0), ('scales', 1.15, .68, 1.65, s_scales, 0), ('wash', 1.05, .65, .9, s_wash, 0), ('cage', .4, .5, 1.95, s_cage, 0), ('books', .55, .6, .95, s_books, 0), ('spin', 1.1, .5, 1.2, s_spin, 0), ('boots', .5, .42, .36, s_boots, 0), ('mortar', .55, .6, .9, s_mortar, 0), ('slate', .75, .3, .95, s_slate, 0))})
COMMON = ('rick', 'sacks', 'broom', 'planks', 'coil', 'wheel', 'jars', 'casks', 'pail', 'crate')
WHO = {'shop_bakery': ('bread', 'peel', 'sacks'), 'shop_smithy': ('shoes', 'scythes'), 'shop_dyer': ('skeins', 'mortar'), 'shop_potter': ('shards', 'jars'),
    'house_hill': ('skep', 'boots'), 'house_tower': ('books', 'cage'), 'house_aframe': ('antlers', 'hide'), 'house_courtyard': ('cradle', 'toy', 'wash'), 'house_stepped': ('peppers', 'spin'), 'house_wavy': ('lute', 'boots', 'cage'), 'elders_hall': ('canes', 'candles', 'books'),
    'stables': ('saddle', 'shoes'), 'cooperage': ('hoops', 'staves'), 'joinery': ('frame', 'toy'), 'tithe_barn': ('scales', 'slate', 'scythes'), 'house_a': ('spin', 'boots'), 'house_b': ('antlers', 'hide'), 'house_long': ('cradle', 'toy', 'wash'), 'house_thatch': ('skep', 'herbs'), 'barn': ('scythes', 'saddle')}
ROWS = {'a': ('wash', 'cage'), 'b': ('boots', 'game'), 'c': ('boots', 'peppers'), 'd': ('books', 'slate'), 'e': ('toy', 'cradle'), 'f': ('lute', 'peppers')}
def who(name): return WHO.get(name) or (ROWS.get(name[-1], ()) if name.startswith('row_') else ())
