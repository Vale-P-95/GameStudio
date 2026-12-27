# Quarta revisione delle stanze, gruppo D (eseguito da hollow_plains_interiors.py).
# Stillmere: casa nello scafo, sala dei barcaioli, casa delle candele, ciabattino. Coordinate prima di grow().
def deck_slab(mb, P, z0, t, col):
    """Ripiano piatto di forma qualsiasi: P antioraria vista dall'alto, spessore t."""
    k = len(P); V = [(x, y, z0+t) for x, y in P]+[(x, y, z0) for x, y in P]
    with tint(mb, col): mb.add(V, [tuple(range(k)), tuple(range(k, 2*k))[::-1]]+[(j, k+j, k+(j+1) % k, (j+1) % k) for j in range(k)], [uv(W_PAINT[1], .5+x*.8, .4+y) for x, y in P]*2, [1.]*k+[.7]*k, smooth=False)
def cut_solid(mb, P, y0, t, col):
    """cut_shape chiusa anche dietro, per i pezzi che si guardano da due lati."""
    cut_shape(mb, P, y0, t, col); k = len(P)
    with tint(mb, col): mb.add([(x, y0+t, z) for x, z in P[::-1]], [tuple(range(k))], [uv(W_PAINT[1], .5+x, .4+z) for x, z in P[::-1]], [.95]*k, smooth=False)
def loop_cord(mb, f, n, r, col=ROPE, lo=0., hi=1.):
    """Cordino che segue f(t), t da lo a hi."""
    tube(mb, [f(lerp(lo, hi, i/n)) for i in range(n+1)], r, col=col, n=6, reg=PLASTER, k=1)
def ribbon_tail(mb, p, L, w, col, d=(0, -1), sway=.03, ph=0.):
    """Nastro che pende da p, con un'onda leggera e la punta tagliata in sbieco."""
    p = Vector(p); t = Vector((-d[1], d[0], 0)); o = Vector((d[0], d[1], 0)); f = lambda u, v: p+t*((u-.5)*w)+o*(sway*math.sin(v*6+ph)*v)+t*(sway*.7*math.sin(v*4+ph))+Vector((0, 0, -L*v*(1-.10*u*(v > .95))))
    with tint(mb, col): both_sheet(mb, f, 2, 10, .002)
# ---------- casa nello scafo
def p_helm_pegs(R, r=.40):
    """Il timone della vecchia barca, ora attaccapanni: ogni impugnatura tiene la cosa di qualcuno; quella col nastro rosso aspetta."""
    mb = MB(); y = -.115; W, D = '#A8743E', '#7E5232'; rod(mb, (0, .05, 0), (0, y-.05, 0), .035, IRONC, n=12)
    for i in range(16):                                                                              # gavelli del cerchio
        a, b = 6.2832*i/16, 6.2832*(i+1)/16; seg(mb, R, (r*math.cos(a), y, r*math.sin(a)), (r*math.cos(b), y, r*math.sin(b)), (.062, .075), W if i % 4 < 2 else tuple_hex(W, .90), .008)
    for q in (r-.020, r+.020): loop_cord(mb, lambda t, q=q: (q*math.cos(6.2832*t), y-.034, q*math.sin(6.2832*t)), 40, .006, BRASS)
    for i in range(8):
        a = math.pi*i/4; u = Vector((math.cos(a), 0, math.sin(a))); c = Vector((0, y, 0)); rod(mb, c+u*.07, c+u*(r+.02), .017, D, .014, 9, W_PAINT[1]); [soft(mb, tuple(c+u*q-Vector((0, 0, .024))), (.048, .048, .048), D, 2, 0, 9, 7, W_PAINT[1]) for q in (.17, .27)]
        P = [r+.03, r+.055, r+.09, r+.135, r+.165]; K = (.014, .021, .024, .019, .010); [rod(mb, c+u*P[j], c+u*P[j+1], K[j], W, K[j+1], 9, W_PAINT[1]) for j in range(4)]
    turn_y_at(mb, (0, y-.02, 0), .105, .085, D); turn_y_at(mb, (0, y-.045, 0), .072, .055, BRASS); turn_y_at(mb, (0, y-.065, 0), .030, .045, '#A9793C')
    H = [Vector(((r+.10)*math.cos(math.pi*k/4), y, (r+.10)*math.sin(math.pi*k/4))) for k in range(8)]; cord = lambda p, L: tube(mb, [p+Vector((0, .026, 0)), p+Vector((0, 0, .028)), p+Vector((0, -.030, -.01)), p+Vector((0, -.032, -L))], .0045, col=ROPE, n=5, reg=PLASTER, k=3)
    p = H[2]; [loop_cord(mb, lambda t, q=q: (p.x+.027*math.cos(6.2832*t), p.y+.027*math.sin(6.2832*t), p.z-.012+.012*q), 12, .008, '#B8332C') for q in range(3)]; [ribbon_tail(mb, (p.x+s_*.018, p.y-.030, p.z), L, .030, '#B8332C', ph=s_) for s_, L in ((-1, .30), (1, .24))]
    p = H[4]; cord(p, .06); q = p+Vector((0, -.032, -.06)); ring_rod(mb, (q.x, q.y, q.z-.030), .030, .006, BRASS, 14, 'y'); rod(mb, q-Vector((0, 0, .060)), q-Vector((0, 0, .185)), .007, BRASS); [box(mb, R, (q.x+.018, q.y, q.z-z), (.032, .008, .014), BRASS, bev=.002) for z in (.150, .178)]       # la chiave
    p = H[5]; cord(p, .08); q = p+Vector((0, -.032, -.08)); soft(mb, (q.x, q.y, q.z-.15), (.085, .045, .15), '#3F6E9A', 2.6, .04, 14, 10); soft(mb, (q.x+.045, q.y, q.z-.095), (.035, .034, .065), '#3F6E9A', 2.3, .04, 9, 7); turn(mb, [(.044, -.012, .8), (.047, .006, 1), (.044, .026, .9)], CREAM, (q.x, q.y, q.z-.030), PLASTER, 14)          # la muffola
    p = H[6]; cord(p, .05); [soft(mb, (p.x+.006*(-1)**k, p.y-.034, p.z-.105-.055*k), (.052, .024, .046), ('#EADCC6', '#D9B8A4', '#C99A86', '#F0E8D8', '#B8A08A')[k], 2.2, .08, 11, 7) for k in range(5)]; rod(mb, (p.x, p.y-.034, p.z-.05), (p.x, p.y-.034, p.z-.33), .003, ROPE, n=4)                     # conchiglie
    p = H[7]; cord(p, .06); turn(mb, [(0, 0, .8), (.018, -.004, 1), (.030, -.030, 1), (.036, -.065, 1), (.052, -.088, 1), (.044, -.088, .6), (0, -.03, .4)][::-1], BRASS, (p.x, p.y-.032, p.z-.055), n=18); soft(mb, (p.x, p.y-.032, p.z-.165), (.020, .020, .024), IRONC, 2, 0, 8, 6)             # la campanella
    p = H[0]; cord(p, .05); rod(mb, p+Vector((0, -.034, -.05)), p+Vector((0, -.034, -.32)), .009, '#B98A56', reg=W_PAINT[1]); soft(mb, (p.x, p.y-.050, p.z-.40), (.085, .055, .085), '#B98A56', 2.2, .03, 14, 9, W_PAINT[1])                     # il mestolo
    return mb
def p_skiff_dresser(R, H=1.92, W=1.0, D=.42):
    """Credenza fatta con un barchino in piedi sulla poppa: ripiani tra i banchi, dentro ottanio, stoviglie e tele di casa."""
    mb = MB(); pr = lambda v: (.74+.26*math.sin(math.pi/2*min(1, v/.42)))*max(0, 1-max(0, (v-.42)/.58)**2.3)**.75; dp = lambda v: D*(.82+.18*math.sin(math.pi/2*min(1, v/.42)))*(1-.62*max(0, (v-.35)/.65)**2.2)
    z0 = .10; h = H-z0; f = lambda a, v, k=1.: Vector((W/2*pr(v)*k*math.copysign(abs(math.cos(a))**.8, math.cos(a)), -D+dp(v)*k*math.sin(a)**.75, z0+h*v)); n = 9
    for i in range(n):
        a0, a1 = math.pi*i/n, math.pi*(i+1)/n; e = R.uniform(.92, 1.06)
        for c, k, fl in ((('#8A5A36', '#96643C', '#7E5030')[i % 3], 1., False), (tuple_hex('#4A8E8A', e), .965, True)):
            with tint(mb, c): sheet(mb, lambda u, v, k=k: f(lerp(a0+.010, a1-.010, u), v, k), 3, 30, W_PAINT[1], lambda u, v, fl=fl: (.62+.38*abs(math.cos(a0)) if fl else 1.)*(.80 if u in (0, 1) else 1.), lambda u, v: (.05+.9*v, .1+.7*u), flip=fl)
    with tint(mb, '#3A2C22'): sheet(mb, lambda u, v: f(math.pi*u, v, .985), 20, 24, PLASTER, .7); sheet(mb, lambda u, v: f(math.pi*u, v, .98), 20, 24, PLASTER, .7, flip=True)
    for a, s_ in ((0, 1), (math.pi, -1)): tube(mb, [f(a, i/26)+Vector((0, -.004, 0)) for i in range(27)], .026, .020, '#B07C46', 9, W_PAINT[1], 1)
    seg(mb, R, (0, -D-.012, H-.10), (0, -D+.02, H+.09), (.055, .075), '#8A5A36', .012); ring_rod(mb, (0, -D-.055, H+.015), .032, .008, IRONC, 14, 'y')
    deck_slab(mb, [tuple(f(math.pi*i/16, 0, 1.02)[:2]) for i in range(17)], z0-.035, .055, '#7E5030'); [box(mb, R, (0, y, .035), (W*.86, .085, .07), '#6E4A30', 0, bev=.014) for y in (-D+.05, -.10)]
    zs = (.50, .88, 1.24)
    for z in zs: v = (z-z0)/h; deck_slab(mb, [tuple(f(math.pi*i/16, v, .955)[:2]) for i in range(17)], z-.016, .032, '#B98A56'); w = W*pr(v)*.95; box(mb, R, (0, -D+.004, z+.030), (w, .014, .018), '#D9A84E', 0, bev=.003)
    [jar(mb, x, y, z0+.02, c, q, r_, .7) for x, y, c, q, r_ in ((-.22, -.24, '#B8693E', .27, .095), (.02, -.18, '#D9CDB4', .30, .100), (.23, -.26, '#4E6E92', .23, .085))]
    z = zs[0]+.016; [soft(mb, (-.24, -.25, z+.055*i), (.27-.012*i, .22, .058), c, 3.4, .04, 18, 8) for i, c in enumerate(('#E6DCC6', '#C9683A', '#E2B864', '#5E8EA8'))]; [bowl(mb, .06, -.26, z+.028*i, .085, c) for i, c in enumerate(('#B8693E', '#E0D6BE', '#6E98B0'))]; bottle(mb, .22, -.20, z, '#7EA88A', .22, .042); bottle(mb, .31, -.24, z, '#C98A4E', .17, .036)
    z = zs[1]+.016; [turn(mb, [(0, 0, .8), (.10, .004, 1), (.105, .012, 1), (.075, .012, .9), (0, .008, .9)], c, reg=PLASTER, n=22) for c in ()]
    for x, c in ((-.27, '#E0D6BE'), (-.09, '#6E98B0'), (.09, '#E0D6BE')):                                # piatti in piedi contro il fasciame
        with put(mb, x, -.13, z+.105, 0, 80): turn(mb, [(0, 0, .8), (.070, .002, .9), (.098, .012, 1), (.100, .018, 1), (.070, .010, .85), (0, .008, .9)], c, reg=PLASTER, n=24); ring_rod(mb, (0, 0, .015), .080, .004, '#3F6E9A' if c == '#E0D6BE' else CREAM, 22)
    [clay_mug(mb, R, x, -.32, z, c, a) for x, c, a in ((-.19, '#C9683A', 40), (0, '#4F9486', 200))]; jar(mb, .27, -.25, z, '#D9A24A', .15, .055, .7)
    z = zs[2]+.016; [book(mb, R, -.16, -.27, z+.045*i, c, (.20, .15, .042), 8*i) for i, c in enumerate(('#A8432F', '#3F5E7A'))]; soft(mb, (.12, -.26, z), (.16, .055, .045), '#B8693E', 2.4, 0, 14, 8, W_PAINT[1]); rod(mb, (.12, -.26, z+.03), (.12, -.26, z+.21), .004, OAK)
    cut_solid(mb, [(.126, z+.065), (.205, z+.065), (.126, z+.20)], -.262, .004, '#EFE4CC')
    return mb
@enrich('marsh_boat_house')
def _(rm, R, F):                                                                                        # la barca che li porto' fin qui e' il tetto; il suo timone tiene le cose di tutti
    relight(rm, 1.18); on_wall(rm, F, 'WallLeft', p_helm_pegs(R), 1.95, 2.06, out=.19, solid=False); rm.light('omni', (-2.45, .12, 2.25), '#FFC27A', 1.1, 2.8)
    rm.put(p_skiff_dresser(R), -.72, -1.47, 180); rm.light('omni', (-.72, -.75, 1.75), '#FFC27A', 1.0, 2.8)
    rm.put(p_mat(R, .85, .50, '#C9A862', '#3F6E7C', 1), .71, -1.18, 0, .004, 'Base', False)
# ---------- sala dei barcaioli
def p_race_punt(R, L=4.2, at=1.56):
    """La barca della regata, posata sulle catene del tetto e legata: fasce dipinte, corona di canne a prua, un nastro per ogni vittoria."""
    mb = MB(); Q = ['#E6DCC6', '#C4503A', '#C4503A', '#E2B34A', '#3F7E8E', '#3F7E8E', '#E2B34A', '#C4503A', '#C4503A', '#E6DCC6']; w, d = .74, .36
    with stretch(mb, 1, 1, .85):
        boat_hull(mb, StrakeOrder(Q), L, w, d, Q, 2); B = lambda t: (w/2)*max(.02, 1-abs(2*t-1)**3.2)**.55; S = lambda t: .30*abs(2*t-1)**2.6
        with tint(mb, '#4A3A2E'): [sheet(mb, lambda t, v: (lambda a: Vector((L*(t-.5)*(1-.05*(1-abs(math.cos(a))))*.985, .985*B(t)*math.copysign(abs(math.cos(a))**.75, math.cos(a)), d*(1-math.sin(a)**.8)+S(t)*(1-.55*math.sin(a))+.008)))(math.pi*(.02+.96*v)), 24, 20, W_PAINT[1], .8, flip=fl) for fl in (False, True)]
    for x in (-at, at):                                                                               # legature: sopra i bordi e sotto la catena
        for q in (-.035, 0, .035): tube(mb, [(x+q, .39, .10), (x+q, .37, .43), (x+q, 0, .46), (x+q, -.37, .43), (x+q, -.39, .10), (x+q, -.16, -.25), (x+q, .16, -.25), (x+q, .39, .10)], .012, col=ROPE, n=6, reg=PLASTER, k=4)
    c = Vector((-L/2+.02, 0, .44))
    for i in range(46): a = 6.2832*i/46; o = Vector((0, math.cos(a), math.sin(a))); t = Vector((0, -math.sin(a), math.cos(a))); leaf_to(mb, R, c+o*.15+Vector((-.05, 0, 0)), c+o*(.15+.05*R.uniform(-1, 1))+t*.13+Vector((-.06-.05*R.random(), 0, 0)), ('#7E9A4A', '#9AAE5A', '#C9B45E'))
    loop_cord(mb, lambda t: (c.x-.05, .15*math.cos(6.2832*t), c.z+.15*math.sin(6.2832*t)), 26, .016, '#A8904A'); [soft(mb, (c.x-.075, .15*math.cos(a), c.z-.03+.15*math.sin(a)), (.05, .06, .06), k, 2, .05, 10, 7) for a, k in ((.4, '#C4503A'), (1.7, '#E6DCC6'), (2.9, '#E2B34A'), (4.2, '#C4503A'), (5.4, '#E6DCC6'))]
    for i, k in enumerate(('#C4503A', '#3F7E8E', '#E2B34A', '#E6DCC6', '#6E8A4A', '#C4503A', '#3F7E8E')): t = .30+.065*i; ribbon_tail(mb, (L*(t-.5), B(t)+.030, .30+.85*S(t)), .34+.10*(i*3 % 4)/3, .038, k, (0, 1), .035, i*1.3); turn_y_at(mb, (L*(t-.5), B(t)+.034, .30+.85*S(t)), .026, .014, '#D8A840')
    return mb
def p_ferry_chart(R, r=.52, h=.60):
    """Tavolo dei turni: la palude in rilievo, una barchetta per ogni barcaiolo. I fiocchi di lana sono la nebbia di stamattina: una barca e' ancora la' dentro."""
    mb = MB(); turn(mb, [(.25, 0, .6), (.27, .02, .8), (.23, .10, .9), (.20, .30, 1), (.24, h-.10, 1), (.30, h-.05, .8)], '#7A5638', reg=W_PAINT[1], n=20, wob=.05); [loop_cord(mb, lambda t, z=z: (.215*math.cos(6.2832*t), .215*math.sin(6.2832*t), z), 22, .014) for z in (.24, .265, .29, .315)]
    turn(mb, [(r-.05, h-.055, .6), (r+.02, h-.045, .85), (r+.035, h, 1), (r+.03, h+.035, 1.05), (r-.005, h+.038, 1), (r-.012, h+.012, .7), (0, h+.012, .9)], '#A07446', reg=W_PAINT[1], n=36)
    def sea(u, v): q = .5+n3((u*3, v*5, 7), 1.6); return tuple(lerp(a, b, min(1, max(0, q))) for a, b in zip(hx('#2F6472'), hx('#5E9A9A')))
    sheet(mb, lambda u, v: Vector(((r-.014)*v*math.cos(6.2832*u), (r-.014)*v*math.sin(6.2832*u), h+.0155)), 40, 6, PLASTER, sea, lambda u, v: (.4, .4), flip=True); top = h+.014
    I_ = ((-.26, .20, .24, .17, 20), (.10, .30, .20, .13, -15), (.33, .10, .17, .20, 0), (-.34, -.14, .17, .19, 10), (.02, -.02, .20, .15, 35), (.24, -.26, .22, .15, -30), (-.12, -.34, .22, .13, 12))
    for i, (x, y, a, b, q) in enumerate(I_):
        with put(mb, x, y, top, q): soft(mb, (0, 0, -.018), (a, b, .040), '#D9C48A', 2.2, .14, 20, 6); soft(mb, (0, 0, -.018), (a*.80, b*.78, .052), ('#7E9A54', '#8EA45E', '#6E8E50')[i % 3], 2.2, .14, 18, 6)
        for k in range(1+(i % 3 != 1)):
            with put(mb, x+(.05*k-.02), y+.03*(-1)**k, top+.030, 40*i+70*k):
                [rod(mb, (sx*.013, sy*.010, -.012), (sx*.013, sy*.010, .012), .0025, '#6E4A30', n=4) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .024), (.040, .030, .026), ('#EADFC6', '#C98A56', '#8EA8B0')[(i+k) % 3], bev=.002); [box(mb, R, (0, s_*.011, .046), (.050, .030, .006), '#C9A050', 0, Matrix.Rotation(-s_*.75, 4, 'X'), .001) for s_ in (-1, 1)]
        for k in range(6): a_ = R.uniform(0, 6.28); p = Vector((x+a*.34*math.cos(a_), y+b*.34*math.sin(a_), top+.020)); rod(mb, p, p+Vector((R.uniform(-.008, .008), R.uniform(-.008, .008), .034)), .0022, '#A8904A', n=4)
    for x, y, a, c in ((-.07, .16, 30, '#C4503A'), (.20, .16, 80, '#E2B34A'), (-.16, -.14, -40, '#E6DCC6'), (.14, -.13, 10, '#8E5A86'), (-.36, .02, 85, '#6E8A4A'), (.06, -.45, 5, '#3F5E9A')):
        with put(mb, x, y, top+.002, a): soft(mb, (0, 0, 0), (.088, .034, .020), c, 2, 0, 14, 7); soft(mb, (0, 0, .013), (.062, .020, .010), '#5E4030', 2, 0, 10, 5); rod(mb, (0, 0, .01), (0, 0, .062), .002, OAK, n=4); both(mb, [(0, 0, .060), (0, 0, .036), (.034, 0, .048)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx(c))]*3)
    [soft(mb, (x, y, top+.012+z), (q, q*.8, q*.5), '#EFEBE2', 2, .22, 12, 8) for x, y, z, q in ((.36, -.12, 0, .13), (.42, -.04, .005, .10), (.40, -.18, .01, .09), (.33, -.05, .03, .09), (.40, -.11, .04, .09))]; box(mb, R, (.39, -.085, top+.105), (.004, .030, .022), '#C4503A', bev=.001); rod(mb, (.39, -.10, top+.03), (.39, -.10, top+.12), .0022, OAK, n=4)
    clay_mug(mb, R, -.44, -.26, h+.036, '#4F9486', 200) if False else None; rod(mb, (-.16, r+.012, h+.045), (.22, r-.06, h+.050), .010, '#B98A56', .006, 8, W_PAINT[1]); return mb
def p_knot_board(R, w=.80, h=.92):
    """La tavola dei nodi degli apprendisti: otto nodi fatti bene e un posto con la cima ancora sciolta."""
    mb = MB(); [box(mb, R, (-w/2+w*(i+.5)/5, -.022, 0), (w/5-.004, .034, h), R.choice(('#3F6E7C', '#46788A', '#3A6572')), 2, bev=.006) for i in range(5)]; [box(mb, R, (0, -.036, s_*h/2), (w+.09, .062, .060), '#B07C46', 0, bev=.013) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.036, 0), (.060, .062, h), '#B07C46', 2, bev=.013) for s_ in (-1, 1)]
    T = 6.2832; s = .032
    K = [lambda t: (math.sin(T*t)+2*math.sin(2*T*t), math.cos(T*t)-2*math.cos(2*T*t), math.sin(3*T*t)), lambda t: ((2+math.cos(2*T*t))*math.cos(3*T*t), (2+math.cos(2*T*t))*math.sin(3*T*t), math.sin(4*T*t)), lambda t: ((2+math.cos(5*T*t))*math.cos(2*T*t), (2+math.cos(5*T*t))*math.sin(2*T*t), math.sin(5*T*t)),
         lambda t: (3*math.cos(3*T*t+.7), 2.6*math.cos(2*T*t+.2), math.cos(7*T*t)), None, lambda t: (3.1*math.sin(2*T*t), 1.5*math.sin(3*T*t+.4), math.cos(5*T*t)), lambda t: ((2.1+.8*math.cos(4*T*t))*math.cos(3*T*t), (2.1+.8*math.cos(4*T*t))*math.sin(3*T*t), .9*math.sin(4*T*t)), lambda t: (1.6*math.sin(3*T*t+.5), 3*math.sin(2*T*t), math.cos(5*T*t))]
    C_ = ('#D9BC82', '#EADFC6', '#C4604A', '#C9A468', '#D9BC82', '#EADFC6', '#D9A24A', '#D9BC82')
    for i in range(9):
        x, z = -w*.31+w*.31*(i % 3), h*.31-h*.31*(i//3); ry = -.066
        if i < 8 and K[i]: loop_cord(mb, lambda t, k=K[i]: (lambda q: (x+q[0]*s, ry-q[2]*.011, z+q[1]*s))(k(t)), 84, .0105, C_[i]); rod(mb, (x, -.03, z+.078), (x, -.095, z+.085), .007, BRASS, n=8)
        elif i == 4: soft(mb, (x, ry-.02, z-.055), (.115, .095, .115), C_[4], 2, .02, 16, 11); [loop_cord(mb, lambda t, q=q, ax=ax: (lambda a: (x+(.056*math.cos(a) if ax != 0 else q), ry-.02-(.050*math.sin(a) if ax != 2 else .050*math.sqrt(max(0, 1-(q/.056)**2))*.0+.0), z+.003+(.056*math.sin(a) if ax == 0 else q)))(6.2832*t), 18, .010, C_[4]) for ax in (0, 1) for q in (-.022, 0, .022)]; tube(mb, [(x, ry, z+.05), (x+.01, ry, z+.10), (x-.02, ry+.02, z+.135)], .0105, col=C_[4], n=6, reg=PLASTER)          # pugno di scimmia
        else: [rod(mb, (x+q, -.03, z+.05), (x+q, -.10, z+.058), .009, BRASS, n=8) for q in (-.05, .05)]; tube(mb, [(x-.05, -.075, z+.07), (x-.02, -.085, z+.03), (x+.05, -.080, z+.068), (x+.085, -.090, z-.03), (x+.06, -.10, z-.22), (x+.10, -.09, z-.40), (x+.06, -.085, z-.48)], .0105, col='#EADFC6', n=7, reg=PLASTER, k=6)
        box(mb, R, (x, -.043, z-.128), (.10, .006, .022), '#E2CFA0', 0, bev=.002) if i < 6 else None
    return mb
def p_cup_ledge(R, w=.78):
    """Mensola della regata: coppa d'ottone coi nastri, due coccarde e la pala spezzata dell'anno in cui persero ridendo."""
    mb = MB(); box(mb, R, (0, -.12, 0), (w, .23, .040), '#A07446', 0, bev=.012); box(mb, R, (0, -.022, -.05), (w-.08, .035, .07), '#7A5638', 0, bev=.010); [curve_seg(mb, R, (s_*w*.36, -.03, -.17), (s_*w*.36, -.05, -.05), (s_*w*.36, -.20, -.025), (.040, .040), '#7A5638') for s_ in (-1, 1)]
    turn(mb, [(0, 0, .7), (.070, 0, .8), (.072, .018, 1), (.030, .035, .9), (.016, .070, 1), (.026, .085, 1), (.018, .100, .9), (.060, .135, 1), (.090, .200, 1), (.098, .275, 1), (.104, .285, 1), (.094, .285, .8), (.082, .20, .5), (0, .13, .4)], BRASS, (-.12, -.125, .020), n=28)
    [tube(mb, [(-.12+s_*.088, -.125, .275), (-.12+s_*.155, -.125, .285), (-.12+s_*.150, -.125, .215), (-.12+s_*.075, -.125, .185)], .009, col=BRASS, n=8, reg=PLASTER) for s_ in (-1, 1)]; [ribbon_tail(mb, (-.12+dx, -.215, .20), L, .032, c, ph=i) for i, (dx, L, c) in enumerate(((-.030, .30, '#C4503A'), (.012, .36, '#3F7E8E'), (.045, .27, '#E2B34A')))]
    oar(mb, R, (.30, -.045, .035), (.17, -.045, .68), '#A07C50', '#C4503A', .15); [seg(mb, R, (.30+.012*k, -.05, .055), (.303+.014*k, -.05, .022+.006*abs(k)), (.010, .010), '#D9B070', .002) for k in (-1, 0, 1)]
    for x, z, c in ((.24, .115, '#3F7E8E'), (-.33, .10, '#E2B34A')): turn_y_at(mb, (x, -.215 if x < 0 else -.16, z), .052, .014, c); turn_y_at(mb, (x, -.225 if x < 0 else -.17, z), .028, .014, CREAM); [ribbon_tail(mb, (x+q, -.212 if x < 0 else -.158, z-.03), .12, .024, c, ph=q*40, sway=.010) for q in (-.018, .018)]; x < 0 and rod(mb, (x, -.20, .02), (x, -.20, z), .008, OAK)
    return mb
@enrich('marsh_boatmen_hall')
def _(rm, R, F):                                                                                        # la sera prima della regata: turni sul tavolo, nodi da finire, la barca vecchia sulle travi
    relight(rm, 1.05); m = p_race_punt(R); rm.put(m, 2.20, -.15, 90, 2.62, 'Ceiling', False); rm.light('omni', (2.25, -.4, 2.15), '#FFCB8A', 1.5, 4.0)
    rm.put(p_ferry_chart(R), 2.18, -1.32, 25); rm.put(p_log_stool(R), 1.72, -2.05, 30) if 'p_log_stool' in globals() else rm.put(p_stool(R, .17, .42, '#8A6444', '#3F7E8E'), 1.68, -2.02, 30)
    m = MB(); merge(m, p_knot_board(R), s=.76); on_wall(rm, F, 'WallFront', m, 4.645, 1.42, out=.05, solid=False); on_wall(rm, F, 'WallLeft', p_cup_ledge(R), .52, 1.12, out=.06, solid=False)
    rm.put(p_rug_oval(R, .98, .42, ('#A8432F', '#D9C48A', '#3F6E7C')), -.35, 1.10, 0, .004, solid=False); rm.put(p_reed_chair(R, '#8A6444', '#3F7E8E'), 1.42, 1.42, -72)
    rm.put(p_net_heap(R), -2.55, -1.85, 30, solid=False); rm.light('omni', (-2.4, -1.9, 1.9), '#FFCB8A', 1.0, 3.6)
# ---------- casa delle candele
def moon_face(mb, x, z, r, k, y=-.050):
    """Dischetto di legno blu con la fase dipinta: k da -1 (falce calante) a 1 (falce crescente), 0 = piena."""
    turn_y_at(mb, (x, y+.012, z), r*1.16, .022, '#C9973E'); turn_y_at(mb, (x, y+.004, z), r*1.02, .020, '#1E3050'); s_ = 1 if k >= 0 else -1; e = 1-2*abs(k); n = 14
    L_ = [(s_*r*.92*math.cos(a), r*.92*math.sin(a)) for a in (-math.pi/2+math.pi*i/n for i in range(n+1))]; T_ = [(s_*e*r*.92*math.cos(a), r*.92*math.sin(a)) for a in (math.pi/2-math.pi*i/n for i in range(1, n))]
    N = [tuple(q) for q in zip(L_[1:-1], T_[::-1])]; P = [L_[0]]+[p for p, _ in N]+[L_[-1]]; Q = [L_[0]]+[q for _, q in N]+[L_[-1]]
    for i in range(n):
        V = [(x+p[0], y-.0075, z+p[1]) for p in (P[i], P[i+1], Q[i+1], Q[i])]
        V = V if s_ > 0 else V[::-1]
        with tint(mb, '#F2E3B0'): mb.add(V, [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
def p_moon_shelf(R, w=1.02):
    """Il conto delle notti: sette lune dipinte e sotto ognuna la sua candela, sempre piu' consumata. Quella della luna piena e' accesa."""
    mb = MB(); f = lambda t: .16*math.sin(math.pi*t); N = 12
    for i in range(N): a, b = i/N, (i+1)/N; seg(mb, R, (w*(a-.5), -.018, f(a)+.20), (w*(b-.5), -.018, f(b)+.20), (.026, .215), ('#8A5E3A', '#7E5434')[i % 2], .004)
    box(mb, R, (0, -.095, 0), (w+.04, .19, .034), '#9A6A42', 0, bev=.010); [curve_seg(mb, R, (s_*w*.40, -.02, -.14), (s_*w*.40, -.03, -.03), (s_*w*.40, -.16, -.02), (.034, .036), '#6E4A30') for s_ in (-1, 1)]
    for i, k in enumerate((.18, .45, .74, 1.0, -.74, -.45, -.18)):
        t = (i+.5)/7; x = w*(t-.5); moon_face(mb, x, f(t)+.225, .052, k if i != 3 else 1.0); turn(mb, [(0, 0, .7), (.036, 0, .8), (.042, .010, 1), (.030, .014, .8), (0, .012, .7)], BRASS, (x, -.115, .017), n=18)
        if i in (3, 4): candle(mb, R, x, -.115, .028, .15)
        elif i < 3: H = (.035, .060, .095)[i]; turn(mb, [(.024, 0, .8), (.022, H*.8, 1), (.015, H, 1), (0, H-.006, .8)], DIP_COLS[i], (x, -.115, .028), PLASTER, 14); rod(mb, (x, -.115, .02+H), (x+.004, -.115, .042+H), .0028, '#3A2C24', n=4); soft(mb, (x+.020, -.120, .028), (.022, .018, .03), DIP_COLS[i], 2, .1, 7, 5)
        else: dipped(mb, (x, -.115, .24), .205, .016, DIP_COLS[i-2])
    return mb
def tin_star(mb, c, r, col='#C9973E', a0=math.pi/2, t=.30, k=5):
    """Stella di latta a rilievo, traforata: i forellini lasciano uscire la luce."""
    c = Vector(c); P = [c+Vector(((r if i % 2 == 0 else r*.45)*math.cos(a0+math.pi*i/k), 0, (r if i % 2 == 0 else r*.45)*math.sin(a0+math.pi*i/k))) for i in range(2*k)]
    for s_ in (-1, 1):
        A = c+Vector((0, s_*r*t, 0))
        for i in range(2*k):
            p, q = P[i], P[(i+1) % (2*k)]; V = [A, p, q] if s_ < 0 else [A, q, p]
            with tint(mb, col): mb.add([tuple(v) for v in V], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [(.80, 1.08)[(i+(s_ > 0)) % 2]]*3, smooth=False)
            for u in (.30, .55):
                g = A.lerp((p if i % 2 == 0 else q), u).lerp((q if i % 2 == 0 else p), .18)+Vector((0, s_*.002, 0))
                with glow(mb, '#FFD88A'): soft(mb, (g.x, g.y, g.z-.005), (.010, .008, .010), '#FFD88A', 2, 0, 6, 4)
def p_star_mobile(R, drop=1.55):
    """Il cielo che si e' fatta in casa: falce e stelle di latta traforata appese a due bilancini di legno. Origine al colmo."""
    mb = MB(); loop_cord(mb, lambda t: (0, 0, .12-(drop+.12)*t), 3, .009); turn(mb, [(0, -.05, .8), (.03, -.04, 1), (.045, 0, 1), (.025, .035, 1), (0, .045, .8)], '#8A5E3A', (0, 0, -drop), W_PAINT[1], 14)
    A = ((.15, .50), (1.72, .40)); J = 0; C_ = ('#C9973E', '#A9ABA6', '#C9973E', '#B8803A')
    for a, r in A:
        u = Vector((math.cos(a), math.sin(a), 0)); tube(mb, [tuple(u*-r+Vector((0, 0, -drop-.055))), (0, 0, -drop-.005), tuple(u*r+Vector((0, 0, -drop-.055)))], .013, col='#8A5E3A', n=8, reg=W_PAINT[1], k=6)
        for s_ in (-1, 1): e = u*(r-.02)*s_+Vector((0, 0, -drop-.055)); L = (.26, .44, .34, .20)[J]; q = (.115, .095, .085, .105)[J]; rod(mb, tuple(e+Vector((0, 0, .02))), tuple(e-Vector((0, 0, L))), .0035, ROPE, n=5); tin_star(mb, (e.x, e.y, e.z-L-q*.97), q, C_[J]); J += 1
    z = -drop-.50; rod(mb, (0, 0, -drop), (.028, 0, z+.165), .0035, ROPE, n=5); n = 18; O_ = [(.17*math.cos(a), .17*math.sin(a)) for a in (math.radians(80+280*i/n*.93) for i in range(n+1))]; I_ = [(.065+.135*math.cos(a), .012+.135*math.sin(a)) for a in (math.radians(98+280*i/n*.87) for i in range(n+1))]
    for y, s_ in ((-.016, 1), (.016, -1)):
        for i in range(n):
            V = [(p[0], y, z+p[1]) for p in (O_[i], O_[i+1], I_[i+1], I_[i])]
            with tint(mb, '#E2C26A'): mb.add(V if s_ < 0 else V[::-1], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
            i % 2 and 2 < i < 16 and (lambda g: (g.__enter__(), soft(mb, ((O_[i][0]+I_[i][0])/2, y-s_*.002, z+(O_[i][1]+I_[i][1])/2-.006), (.012, .008, .012), '#FFD88A', 2, 0, 6, 4), g.__exit__(None, None, None)))(glow(mb, '#FFD88A'))
    [tube(mb, [(x, 0, z+q) for x, q in E_], .017, col='#C9973E', n=6, reg=PLASTER, k=1) for E_ in (O_, I_)]; return mb
def p_year_candle(R, H=1.42, r=.165):
    """Il cero dell'anno: fasce di cera colorata raccontano la palude, dal fondo alle stelle. In alto e' ancora liscio: mancano i mesi che devono venire."""
    mb = MB(); z0 = .15; turn(mb, [(0, 0, .6), (.27, 0, .7), (.28, .02, .9), (.27, .06, 1), (.22, .08, .8), (.23, .12, 1), (.225, .15, 1), (0, .152, .9)], '#7A5030', reg=W_PAINT[1], n=30)
    bands = ((.00, .20, '#34507A'), (.20, .40, '#6E98A8'), (.40, .62, '#EBCB84'), (.62, .84, '#C9583E'), (.84, 1.0, '#34507A')); h = H-z0; top = .70                        # fasce fino a top*h, poi cera nuda
    for a, b, c in bands: turn(mb, [(r-.004, 0, .8), (r+.004, .008, 1), (r+.004, h*top*(b-a)-.008, 1), (r-.004, h*top*(b-a), .8)], c, (0, 0, z0+h*top*a), PLASTER, 34); ring_rod(mb, (0, 0, z0+h*top*b), r+.004, .007, '#F0DDB0', 34, reg=PLASTER)
    turn(mb, [(r, h*top, .8), (r*.985, h*.86, 1), (r*.96, h-.03, 1), (r*.86, h-.004, 1.05), (r*.55, h-.016, .95), (0, h-.026, .9)], '#EFDDAE', (0, 0, z0), PLASTER, 34); rod(mb, (0, 0, H-.04), (.012, .005, H+.075), .009, '#EFE6D2', .007, 7, PLASTER)
    Z = lambda q: z0+h*top*q; at = lambda deg: put(mb, 0, 0, 0, deg)
    for j in range(3): loop_cord(mb, lambda t, j=j: ((r+.006)*math.cos(6.2832*t), (r+.006)*math.sin(6.2832*t), Z(.045+.055*j)+.010*math.sin(6.2832*t*9+j*1.6)), 72, .0065, ('#8EB4C4', '#EFE6D2', '#6E98A8')[j])          # acqua
    for i in range(6):                                                                                # barche sulla seconda fascia
        with at(60*i): soft(mb, (0, -r-.004, Z(.235)), (.075, .020, .022), ('#C9583E', '#7A5030', '#E2B864')[i % 3], 2.2, 0, 12, 7); rod(mb, (0, -r-.008, Z(.255)), (0, -r-.008, Z(.375)), .0035, '#5E4030', n=5); cut_shape(mb, [(.006, Z(.268)), (.040, Z(.268)), (.006, Z(.365))], -r-.011, .008, '#F4EBD4')
    for i in range(7):                                                                                # case su pali
        with at(360/7*i+14): c = ('#8A4A34', '#34507A', '#7A5030')[i % 3]; [rod(mb, (s_*.022, -r-.004, Z(.41)), (s_*.022, -r-.004, Z(.47)), .004, '#6E4A30', n=5) for s_ in (-1, 1)]; box(mb, R, (0, -r-.004, Z(.505)), (.066, .020, .056), '#F4EBD4', bev=.003); cut_shape(mb, [(-.048, Z(.535)), (.048, Z(.535)), (0, Z(.61))], -r-.018, .020, c); box(mb, R, (0, -r-.015, Z(.50)), (.016, .006, .034), c, bev=.002)
    for i in range(20):                                                                               # canne
        with at(18*i+4): L = .055+.030*(i*7 % 5)/4; rod(mb, (0, -r-.005, Z(.635)), (.006*(-1)**i, -r-.007, Z(.655)+L), .0036, '#F0DDB0', n=5); soft(mb, (.006*(-1)**i, -r-.008, Z(.655)+L-.008), (.015, .012, .040), '#6E3A24', 2.2, 0, 8, 6)
    [star(mb, ((r+.0075)*math.cos(a), (r+.0075)*math.sin(a), Z(.92)+.028*math.sin(i*2.2)), .024 if i % 2 else .015, '#F2DC92', (math.cos(a), math.sin(a), 0)) for i, a in enumerate(.3927*q for q in range(16))]
    loop_cord(mb, lambda t: ((r+.002)*math.cos(9*t+.5), (r+.002)*math.sin(9*t+.5), z0+h*(.73+.12*t)), 40, .0030, '#C9A868')                                                         # il segno graffiato per la prossima fascia
    with put(mb, 0, 0, z0+h*.80, -20, 0): rod(mb, (0, -r+.02, 0), (.01, -r-.055, .012), .005, STEEL, n=7); rod(mb, (.01, -r-.055, .012), (.022, -r-.15, .030), .012, '#7A5030', n=9, reg=W_PAINT[1])                                    # la sgorbia piantata nella cera
    for i in range(16): a = R.uniform(0, 6.28); q = R.uniform(.20, .25); tube(mb, [(q*math.cos(a)+.016*math.cos(t)*(1-t/14), q*math.sin(a)+.016*math.sin(t)*(1-t/14), .155+.003*t) for t in (.9*k for k in range(7))], .0032, col=R.choice(('#EFDDAE', '#C9583E', '#6E98A8', '#EBCB84')), n=5, reg=PLASTER, k=2)
    return mb
@enrich('marsh_candle_cabin')
def _(rm, R, F):                                                                                        # chi teme il buio si e' fatta la notte in casa, e per la festa prepara il cero dell'anno
    relight(rm, 1.02); rm.put(p_year_candle(R), .22, 1.42, 8); rm.light('omni', (.10, .85, 1.75), '#FFC98A', 1.0, 2.6)
    on_wall(rm, F, 'WallFront', p_moon_shelf(R), 3.62, 1.32, out=.05, solid=False); rm.light('omni', (-1.42, -1.62, 1.72), '#FFC27A', .8, 2.4, True)
    rm.put(p_star_mobile(R), 0, -.78, 20, 3.80, 'Ceiling', False); rm.light('omni', (0, -.78, 2.0), '#FFD89A', 1.0, 3.0)
# ---------- casa del ciabattino
def sole_cut(mb, x, z, L, col, side=1, y=-.007, t=.014, mark=0):
    """Suola di legno dipinta, tacco in alto: (x, z) e' il foro del tacco. mark = il segno di famiglia."""
    P = [(.00, .035), (.16, .030), (.20, -.10), (.165, -.30), (.215, -.62), (.20, -.86), (.09, -1.0), (-.08, -.97), (-.17, -.80), (-.165, -.55), (-.115, -.32), (-.15, -.10), (-.13, .030)]
    m = len(P); S_ = [tuple(.5*(2*b[q]+(c[q]-a[q])*u+(2*a[q]-5*b[q]+4*c[q]-d[q])*u*u+(3*b[q]-a[q]-3*c[q]+d[q])*u**3) for q in (0, 1)) for a, b, c, d in ((P[i-1], P[i], P[(i+1) % m], P[(i+2) % m]) for i in range(m)) for u in (0, .33, .66)]
    V = [(x+side*a*L, z+.03+b*L) for a, b in S_]; V = V[::-1] if side > 0 else V; cut_solid(mb, V, y-t/2, t, col); cx, cz = x+side*.02*L, z+.03-.70*L
    for fy, s_ in ((y-t/2-.002, -1), (y+t/2+.002, 1)):
        if mark == 0: star(mb, (cx, fy, cz), .13*L, '#F2E3B0', (0, s_, 0))
        elif mark == 1: [tube(mb, [(cx+(-.12+.04*k)*L, fy, cz+(-.05+.09*j+.022*math.sin(k*1.6))*L) for k in range(7)], .0028, col='#F2E8D4', n=4, reg=PLASTER, k=2) for j in range(2)]
        elif mark == 2: [soft(mb, (cx+.07*L*math.cos(a), fy, cz+.07*L*math.sin(a)-.022*L), (.050*L, .005, .050*L), '#F2E8D4', 2, 0, 7, 5) for a in (1.2566*k for k in range(5))]; soft(mb, (cx, fy+s_*.001, cz-.02*L), (.045*L, .007, .045*L), '#D9A23A', 2, 0, 7, 5)
        else: [box(mb, R0_, (cx, fy, cz+.06*L*j), (.18*L, .003, .022*L), '#F2E8D4', 0, bev=.0008) for j in (-1, 0, 1)]
R0_ = random.Random(24)
def p_sole_garland(R, FAM, w=1.3):
    """Le misure del villaggio: ogni famiglia una fila di suole di legno, dal piu' piccolo al piu' grande, appese alla trave. Origine al centro della trave."""
    mb = MB(); N = sum(len(f[1]) for f in FAM); i = 0; gap = w/(N+.6*(len(FAM)-1)); x = -w/2+gap/2
    for c, SZ, mark in FAM:
        for k, L in enumerate(SZ):
            D = .20+.05*((i*2) % 3); sd = 1 if i % 2 else -1; loop_cord(mb, lambda t: (x, .112*math.cos(6.2832*t), .112*math.sin(6.2832*t)), 16, .005); tube(mb, [(x, -.112, .0), (x, -.06, -.12), (x, 0, -D)], .004, col=ROPE, n=5, reg=PLASTER, k=3)
            with put(mb, x, 0, -D, R.uniform(-22, 22)): sole_cut(mb, 0, 0, L, tuple_hex(c, R.uniform(.92, 1.08)), sd, 0, .014, mark); soft(mb, (0, 0, -.008), (.014, .024, .016), ROPE, 2, 0, 7, 5)
            i += 1; x += gap
        x += .6*gap
    return mb
def p_leak_tub(R):
    """La prova della palude: gli stivali restano nel mastello una notte; chi fa le bollicine torna sul banco. Quelli buoni sgocciolano capovolti."""
    mb = MB(); merge(mb, p_tin_tub(R, .36, .27)); w = .27*.62
    for x, y, c, a, s_ in ((-.15, .08, '#6E4430', 20, .92), (.02, .12, '#6E4430', 8, .92), (.13, -.10, '#5E6A4A', -35, .80)): boot(mb, R, x, y, .045, s_, c, a, 1.15); ring_rod(mb, (x, y, w+.004), .085*s_, .0035, '#CFE0E0', 18, reg=PLASTER)
    [soft(mb, (.10+R.gauss(0, .025), -.21+R.gauss(0, .02), w-.002), (q, q, q*.8), '#E2EEEE', 2, 0, 7, 5) for q in (.018, .024, .013, .016, .020, .011, .014)]; tube(mb, [(.095, -.155, .115+w), (.115, -.165, .135+w), (.135, -.158, .118+w)], .006, col='#C4503A', n=6, reg=PLASTER)
    H = .98; [pole(mb, R, (s_*.46, .41, 0), (s_*.42, .41, H+.05), .026, '#9A6C44', .08) for s_ in (-1, 1)]; [box(mb, R, (s_*.46, .41, .022), (.07, .22, .044), '#8E6240', 1, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, .41, H-.10), (.94, .055, .060), '#A8743E', 0, bev=.012); box(mb, R, (0, .41, .30), (.88, .040, .045), '#8E6240', 0, bev=.010)
    for x, c, s_ in ((-.27, '#8A5638', .92), (-.09, '#8A5638', .92), (.12, '#4E7A6E', .72), (.27, '#4E7A6E', .72)): rod(mb, (x, .40, H-.10), (x, .30, H+.16), .013, '#C99A5A', n=8, reg=W_PAINT[1]); o = put(mb, x, .31, H+.33*s_, 180, 180); o.__enter__(); boot(mb, R, 0, 0, 0, s_, c, 0, .75); o.__exit__(None, None, None)
    m = MB(); puddle(m, R, 0, 0, .62, .26); merge(mb, m, .02, .40, .0); return mb
def p_stitch_pony(R):
    """Cavalletto da cucito: ci si siede a cavalcioni e la morsa tiene lo stivale; i due aghi sono ancora infilati nell'ultimo punto."""
    mb = MB(); h = .47; c = '#9A6838'; box(mb, R, (-.02, 0, h), (.86, .25, .055), c, 0, bev=.020); [seg(mb, R, (x+sx*.06, sy*.17, 0), (x, sy*.075, h-.02), (.055, .055), '#7E5634', .012) for x, sx in ((-.36, -1), (.30, 1)) for sy in (-1, 1)]; seg(mb, R, (-.39, 0, .20), (.33, 0, .20), (.035, .045), '#7E5634', .008); soft(mb, (-.25, 0, h+.022), (.31, .27, .075), '#A84432', 3, .03, 20, 9); ring_rod(mb, (-.25, 0, h+.058), .012, .008, '#D9A848', 10)
    for s_ in (-1, 1):                                                                               # le due ganasce incurvate
        J = [(s_*(.050+.055*math.sin(math.pi*t)**.9*(1-.2*t)-.022*t), h+.02+.50*t) for t in (i/12 for i in range(13))]; O_ = [(y+s_*.024, z) for y, z in J]; P = J+O_[::-1]; P = P if s_ < 0 else P[::-1]
        with put(mb, .24, 0, 0, 90): cut_solid(mb, P, -.058, .116, '#B8824A')
        seg(mb, R, (.24, s_*.036, h+.47), (.24, s_*.026, h+.53), (.125, .020), '#8E4A30', .004)
    tube(mb, [(.24, -.10, h+.26), (.24, 0, h+.275), (.24, .10, h+.26)], .009, col='#5E4030', n=6, reg=PLASTER); tube(mb, [(.24, .09, h+.27), (.25, .17, h+.05), (.23, .16, .18), (.20, .12, .07)], .008, col='#5E4030', n=6, reg=PLASTER); box(mb, R, (.16, .10, .045), (.24, .09, .022), '#7E5634', 0, Matrix.Rotation(.16, 4, 'Y'), .006)
    with put(mb, .24, 0, h+.50, 90): boot(mb, R, 0, .03, .0, .82, '#B8683A', 0, .85)
    [soft(mb, (.24+.075*math.cos(a), .045*math.sin(a)+.0, h+.545), (.010, .010, .010), '#F0E4C8', 2, 0, 6, 4) for a in (.4*k for k in range(16))]
    for s_, q in ((-1, .22), (1, .28)): p = Vector((.17, s_*.052, h+.55)); tube(mb, [p, p+Vector((-.03, s_*.08, -.05)), p+Vector((-.02, s_*.13, -q)), p+Vector((.02, s_*.12, -q-.10))], .0030, col='#F0E4C8', n=5, reg=PLASTER, k=5); rod(mb, p+Vector((.02, s_*.12, -q-.10)), p+Vector((.026, s_*.118, -q-.19)), .0035, STEEL, .001, 6)
    ring_rod(mb, (-.03, .05, h+.034), .040, .007, '#D9A848', 16); hd = put(mb, .05, -.04, h+.040, 70); hd.__enter__(); hammer(mb, R, .20, .55); hd.__exit__(None, None, None); return mb
@enrich('marsh_cobbler_cabin')
def _(rm, R, F):                                                                                        # calza tutta Stillmere: le misure di ogni famiglia pendono dalla trave, e nessuno stivale esce senza una notte in acqua
    relight(rm, 1.02); rm.put(p_stitch_pony(R), -1.45, .85, 90, solid=.75); rm.put(p_leak_tub(R), .62, 1.15, -5, solid=.85)
    rm.put(p_sole_garland(R, (('#C4503A', (.13, .17, .22, .27), 0), ('#3F6E9A', (.15, .20, .25), 1)), 1.10), -1.28, .55, 0, 2.155, 'Ceiling', False); rm.put(p_sole_garland(R, (('#D9A848', (.14, .24, .26), 2), ('#4E8A6A', (.12, .16, .19, .23, .28), 3)), 1.25), .72, .55, 0, 2.155, 'Ceiling', False)
    rm.light('omni', (.55, .10, 1.75), '#FFCB8A', .9, 3.0)
