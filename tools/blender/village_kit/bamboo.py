# ---------- gola di bambu' di Eight Vales (concept 04-eight-vales-bambu): canneto, aceri rossi, pini a nuvola, ponte vermiglio, rupi muschiate, cascata
BMOSS, GROCK, MAPLE_, BAMB_ = '#7C9438', '#87838F', ('#D9401C', '#E9662A', '#BC2C1C', '#F0883A'), ('#6E9A34', '#88AE40', '#567F2C', '#A2BC50')
MGL = (.80, .86, .70)                                                                             # tinta del muschio in luce
def lam(mb, p, d, L, w, col, k=1., up=None):
    """Foglia a lancia: due triangoli, scura all'attacco. Sta nella terza superficie (M_HP_HouseLeaf): doppia faccia, colori dei vertici, niente contorno."""
    d = d.normalized(); s_ = d.cross(up or Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); m = p+d*L*.42; o = getattr(mb, 't', None); mb.t = None
    mb.add([p, m+s_*w, p+d*L-Vector((0, 0, L*.16)), m-s_*w], [(0, 1, 2), (0, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(q*z*k for z in col) for q in (.72, 1.22, 1.5, 1.08)], mat=2, smooth=False); mb.t = o
def culm(mb, R, x, y, h, r, lean, az, dense=1., zb=.32):
    """Canna di bambu': segmenti coi nodi in rilievo, si curva in cima, rametti a ventaglio con foglie a lancia."""
    d = Vector((math.cos(az), math.sin(az), 0)); at = lambda t: Vector((x, y, -.15))+d*lean*h*t**2.4+Vector((0, 0, h*(t-.10*lean*t**3))); n = L3(7, 5, 3); K = L3(max(6, round(h/.42)), max(4, round(h/1.1)), 3); g = R.uniform(.82, 1.12); c0, c1 = hx('#567A2C'), hx('#9DB64C'); warm = R.random() < .16
    vs, cs, us, F = [], [], [], []; rows = []
    for i in range(K+1):
        t = i/K; rr = r*(1-.62*t**1.6)
        rows += [(t, rr*1.0, .74), (min(1, t+.05/h), rr*1.17, 1.28), (min(1, t+.10/h), rr*.98, 1.0)] if C.lod == 0 and i < K else [(t, rr, 1.)]
    for t, rr, q in rows:
        c = tuple(lerp(a, b, min(1, t*1.25))*q*g*(z if warm else 1) for a, b, z in zip(c0, c1, (1.32, 1.02, .8))); p = at(t)
        for k in range(n): a = 2*math.pi*k/n; vs.append(p+Vector((math.cos(a)*rr, math.sin(a)*rr, 0))); cs.append(c); us.append(uv(PLASTER, .2+.6*k/n, tri_wave(t*h*.4)))
    m = len(rows); F = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(m-1) for k in range(n)]; o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, smooth=True); mb.t = o
    N = L3(round(h*4.3*dense), round(h*2.4*dense), max(4, round(h*.9*dense)))
    for i in range(N):                                                                             # rametti: fitti in alto, foglie pendenti
        t = lerp(zb, .99, ((i+R.random())/N)**.8); p = at(t); a = R.uniform(0, 6.28); L = R.uniform(.50, 1.35)*(1.1-.35*t); e = Vector((math.cos(a), math.sin(a), R.uniform(.15, .55))).normalized(); q = p+e*L; col = hx(R.choice(BAMB_)); lit = .62+.55*t+R.uniform(-.10, .12)
        if C.lod == 0: twig(mb, p, q, .010, .004)
        for j in range(L3(9, 5, 2)):
            s_ = R.uniform(.35, 1.05); b = p.lerp(q, s_); f = a+R.gauss(0, .85); ln = R.uniform(.26, .46)*L3(1, 1.5, 2.8); lam(mb, b, Vector((math.cos(f), math.sin(f), R.uniform(-.75, .10))), ln, ln*L3(.105, .13, .17), col, lit)
def bamboo(kind):
    def go(R):
        """Canneto. a = ciuffo di 13 canne alte 8-11 m, b = ciuffo giovane di 4-6 m, c = quinta fitta lunga 5 m da mettere in fila. Collisione solo sul nucleo."""
        mb = MB(); n, X, Y, h0, h1 = {'a': (13, 1.05, .95, 8., 11.2), 'b': (9, .60, .55, 3.6, 6.2), 'c': (24, 2.45, .85, 7.5, 11.)}[kind]; n = L3(n, n, max(5, n//2))
        for i in range(n):
            x, y = (lerp(-X, X, (i+R.random())/n), R.uniform(-Y, Y)) if kind == 'c' else (lambda a, q: (math.cos(a)*X*q, math.sin(a)*Y*q))(i*2.4+R.uniform(-.3, .3), math.sqrt((i+.5)/n)); h = R.uniform(h0, h1); culm(mb, R, x, y, h, R.uniform(.045, .078)*(1 if kind != 'b' else .62), R.uniform(.06, .22), math.atan2(y, x)+R.gauss(0, .5), 1. if kind != 'c' else .9, R.uniform(.24, .42))
        for _ in range(L3(150, 40, 6)): a, q = R.uniform(0, 6.28), R.random()**.6*1.25; lam(mb, Vector((math.cos(a)*X*q, math.sin(a)*Y*q, .02+R.uniform(0, .02))), Vector((math.cos(a*7), math.sin(a*7), .03)), R.uniform(.14, .26), .022, hx(R.choice(('#C9AE62', '#A89A50', '#8C9A48'))), .8)   # foglie cadute
        for _ in range(L3(8, 4, 0)): a = R.uniform(0, 6.28); p = Vector((math.cos(a)*X*1.05, math.sin(a)*Y*1.1, -.05)); log(mb, R, p, p+Vector((0, 0, R.uniform(.25, .7))), .035, .008, wob=.05, seg=2)   # germogli
        [fern(mb, R, math.cos(a)*X*1.25, math.sin(a)*Y*1.35, 0, R.uniform(.45, .75)) for a in [R.uniform(0, 6.28) for _ in range(6)]]
        k = .62 if kind == 'c' else .5; return mb, [((-X*(.98 if kind == 'c' else k), -Y*k, -.1), (X*(.98 if kind == 'c' else k), Y*k, 3.2), 'rot', 0)]
    return go
def star(mb, R, p, n, q, col, k):
    """Foglia d'acero: stella a cinque punte rivolta verso n; il rovescio lo copre il nucleo della chioma."""
    n = n.normalized(); s_ = n.orthogonal().normalized(); t = n.cross(s_); a0 = R.uniform(0, 6.28); L = (1., .82, .82, .55, .55); A = (0, .95, -.95, 1.95, -1.95); o = getattr(mb, 't', None); mb.t = None; at = lambda a, r: p+(s_*math.cos(a+a0)+t*math.sin(a+a0))*r*q
    if C.lod: mb.add([at(0, 1.35), at(1.7, .9), at(3.14, .9), at(-1.7, .9)], [(0, 1, 2), (0, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(z*k*w for z in col) for w in (1.1, .9, .75, .95)], smooth=False)
    else: mb.add([p-n*q*.05]+[at(a, l) for a, l in zip(A, L)]+[at(a+w, .30) for a in A[:3] for w in (-.42, .42)], [(0, 6+2*i, 1+i, 7+2*i) for i in range(3)]+[(0, 8, 4), (0, 5, 11)], [uv(PLASTER, .5, .5)]*12, [tuple(z*k*.72 for z in col)]+[tuple(z*k*1.12 for z in col)]*5+[tuple(z*k*.84 for z in col)]*6, smooth=False)
    mb.t = o
def pad(mb, R, c, rx, ry, rz, k, cols, q, lump='#B4351C'):
    """Palco di foglie: nucleo scuro irregolare piu' foglie orientate verso fuori, chiare in alto e scure sotto."""
    c = Vector(c); sd = R.uniform(0, 90); m = L3(10, 7, 5)
    f = lambda a, e: (lambda d: (c+Vector((d.x*rx, d.y*ry, d.z*rz))*(1+.34*n3(d*1.7, 1., int(sd))), d))(Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))
    with tint(mb, lump): sheet(mb, lambda u, v: c+(f(2*math.pi*u, math.pi*(v-.5))[0]-c)*.62, m, L3(6, 4, 3), PLASTER, lambda u, v: .30+.45*v, lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v), flip=False)
    for _ in range(L3(k, k//2, k//7)):
        e = math.asin(max(-1, min(1, R.uniform(-.75, 1.)))); p, d = f(R.uniform(0, 6.28), e); p = c+(p-c)*R.uniform(.62, 1.12); star(mb, R, p, d+Vector((R.gauss(0, .45), R.gauss(0, .45), .35)), q*R.uniform(.75, 1.25)*L3(1, 1.35, 2.3), hx(R.choice(cols)), .62+.42*max(0, d.z)+R.uniform(-.08, .14))
def maple(kind):
    def go(R):
        """Acero rosso a palchi. a = 5,5 m con tronco doppio, b = 3 m, basso e largo, per sporgersi dalle rocce."""
        mb = MB(); s = 1. if kind == 'a' else .58; B = '#6B4A3E'; T = [((0, 0, -.2), (.10, .05, .8), (-.05, .15, 1.7), (.22, .10, 2.7), (.05, .2, 3.7)), ((.05, 0, .2), (.45, -.15, 1.0), (.95, -.30, 1.9), (1.15, -.25, 2.8))] if kind == 'a' else [((0, 0, -.2), (.35, -.10, .8), (1.0, -.35, 1.5), (1.7, -.45, 2.0)), ((.1, .05, .3), (-.25, .25, 1.4), (-.60, .35, 2.4))]
        z_ = lambda p: Vector(p)*s
        for i, P_ in enumerate(T): root(mb, R, [z_(p) for p in P_], (.21, .14)[i]*s**.7, .05*s, B, .55)
        L_ = [(.05, .25, 4.35, 1.55, 1.40, .62), (-1.35, .35, 3.55, 1.25, 1.10, .50), (1.45, -.35, 3.35, 1.30, 1.15, .50), (.55, 1.30, 3.65, 1.15, 1.0, .46), (-.45, -1.15, 3.20, 1.20, .95, .45), (-1.70, -.55, 2.55, .95, .85, .36), (2.05, .45, 2.60, .95, .80, .36), (.75, -1.35, 2.45, .90, .75, .32)] if kind == 'a' else [(-.75, .35, 2.75, 1.45, 1.25, .48), (1.75, -.5, 2.45, 1.45, 1.15, .46), (.55, .45, 2.95, 1.30, 1.15, .46), (.65, -1.05, 2.05, 1.10, .85, .36), (-1.55, -.35, 2.05, 1.0, .80, .34), (2.75, -.35, 1.75, .95, .80, .32)]
        for i, (x, y, z, a, b, c) in enumerate(L_):
            P_ = T[1 if x > .8 and kind == 'a' or x < 0 and kind != 'a' else 0]; q = min((Vector(p) for p in P_[1:]), key=lambda p: (p-Vector((x, y, z-.9))).length); root(mb, R, [q*s, z_((lerp(q.x, x, .5), lerp(q.y, y, .5), lerp(q.z, z, .62))), z_((x, y, z-.05))], .07*s**.7, .02*s, B, .5); cs_ = MAPLE_ if i % 3 else MAPLE_[1:]; q_ = .165*(1 if kind == 'a' else .80); g = R.uniform(0, 6.28); pad(mb, R, z_((x, y, z)), a*s*.86, b*s*.86, c*s*.95, round(290*(a*b/1.5)), cs_, q_)
            for h_ in range(3): e = g+2.1*h_; pad(mb, R, z_((x+math.cos(e)*a*.72, y+math.sin(e)*b*.72, z+R.uniform(-.34, .26))), a*s*.52, b*s*.52, c*s*.66, round(150*(a*b/1.5)), cs_, q_)
        for _ in range(L3(70, 24, 4)): a, q = R.uniform(0, 6.28), R.random()**.6*2.3*s; star(mb, R, Vector((math.cos(a)*q, math.sin(a)*q, .025)), Vector((R.gauss(0, .15), R.gauss(0, .15), 1)), .10, hx(R.choice(MAPLE_)), .85)
        for a in (.4, 1.9, 3.3, 4.8): root(mb, R, [(0, 0, .12*s), (math.cos(a)*.35*s, math.sin(a)*.35*s, .02), (math.cos(a)*.75*s, math.sin(a)*.75*s, -.14)], .10*s, .03*s, B, .6)
        return mb, [((-.2*s, -.2*s, -.2), (.35*s, .2*s, 2.2*s), 'rot', 0)]
    return go
def needle_pad(mb, R, c, rx, ry, rz, k):
    """Cuscino d'aghi del pino a nuvola: cupola piatta sotto, aghi corti a raggiera."""
    c = Vector(c); sd = R.randrange(90); f = lambda a, e: (lambda d: (c+Vector((d.x*rx, d.y*ry, max(-.18, d.z)*rz))*(1+.26*n3(d*2.0, 1., sd)), d))(Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))
    with tint(mb, '#3C6230'): sheet(mb, lambda u, v: c+(f(2*math.pi*u, math.pi*(v-.5))[0]-c)*.84, L3(12, 8, 5), L3(6, 4, 3), PLASTER, lambda u, v: .40+.75*v, lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v), flip=False)
    for _ in range(L3(k, k//3, k//12)):
        e = math.asin(R.uniform(-.25, 1.)); a = R.uniform(0, 6.28); p, d = f(a, e); p = c+(p-c)*.84; col = hx(R.choice(('#4E7A36', '#66923E', '#3C6430', '#7FA548')))
        for _ in range(L3(5, 3, 2)): lam(mb, p, d+Vector((R.gauss(0, .5), R.gauss(0, .5), R.uniform(.0, .8))), R.uniform(.12, .20)*L3(1, 1.5, 2.8), .012*L3(1, 2., 4.5), col, .66+.5*max(0, d.z))
def cliff_pine(R):
    """Pino contorto a nuvola che si sporge dalla roccia: 4,2 m verso +X, alto 3,6 m."""
    mb = MB(); B = '#7A5240'; T = [(0, 0, -.3), (.25, .05, .6), (.95, -.10, 1.15), (.85, .10, 1.95), (1.60, .05, 2.45), (2.50, -.05, 2.45), (3.10, .05, 2.80)]; root(mb, R, T, .25, .07, B, .9)
    for i, (x, y, z, a, b, c, j) in enumerate(((3.3, .05, 3.0, 1.0, .80, .38, 6), (2.35, .75, 2.75, .85, .65, .32, 5), (2.45, -.80, 2.45, .90, .62, .32, 5), (1.45, .15, 3.25, 1.05, .85, .42, 4), (.15, .20, 2.55, .85, .70, .34, 3), (1.75, -.75, 1.65, .80, .55, .28, 2), (4.0, -.35, 2.35, .70, .55, .26, 6))):
        p = Vector(T[j]); root(mb, R, [p, (lerp(p.x, x, .5), lerp(p.y, y, .5), lerp(p.z, z, .35)-.08), (x, y, z-.04)], .085, .03, B, .7); needle_pad(mb, R, (x, y, z), a*.85, b*.85, c*1.1, round(380*a*b)); g = R.uniform(0, 6.28); [needle_pad(mb, R, (x+math.cos(g+2.1*h_)*a*.72, y+math.sin(g+2.1*h_)*b*.72, z+R.uniform(-.16, .14)), a*.45, b*.45, c*.8, round(170*a*b)) for h_ in range(3)]
    for a, l in ((2.4, 1.0), (3.6, 1.1), (4.9, .8), (1.2, .7)): root(mb, R, [(0, 0, .15), (math.cos(a)*l*.45, math.sin(a)*l*.45, .10), (math.cos(a)*l, math.sin(a)*l, -.22)], .13, .035, B, .8)
    moss_run(mb, R, lambda t: Vector((lerp(.1, .9, t), 0, lerp(.6, 1.25, t))), 6, (.07, .14)); return mb, [((-.25, -.25, -.3), (.35, .25, 1.2), 'rot', 0)]
def red_bridge(R):
    """Ponte ad arco vermiglio: luce 14 m lungo X, largo 2,4 m, freccia 1,5 m, i capi a quota 0. Parapetti a tre correnti, pilastrini col cappuccio di bronzo."""
    mb = MB(); L, W, f_ = 7., 1.2, 1.5; z = lambda x: f_*(1-(x/L)**2); n = L3(52, 28, 12); RED = ('#C8402A', '#B93624', '#D24E34')
    for i in range(n):
        x = lerp(-L, L, (i+.5)/n)
        with tint(mb, R.choice(('#A87C54', '#94694A', '#B58A60', '#836044'))): plank(mb, R, (x, R.uniform(-.02, .02), z(x)-.04), (2*L/n-.014, 2*W+.10+R.uniform(-.05, .05), .08), Matrix.Rotation(math.atan(2*f_*x/L/L), 4, 'Y'), long=1)
    m = L3(18, 12, 6); X_ = [lerp(-L, L, i/m) for i in range(m+1)]
    def rail_(y, h, w, t, cols, ex=0):
        for i in range(m):
            a, b = Vector((X_[i], y, z(X_[i])+h)), Vector((X_[i+1], y, z(X_[i+1])+h)); d = (b-a).normalized()
            with tint(mb, R.choice(cols)): lay(mb, R, a-d*.02, b+d*.02, w, t, Vector((0, 1, 0)), .012)
    for sg in (-1, 1):
        rail_(sg*(W-.05), -.24, .20, .34, ('#7A5438', '#6E4A32')); rail_(sg*(W+.10), -.10, .10, .26, RED)
        rail_(sg*(W+.06), .92, .15, .09, RED); rail_(sg*(W+.06), .60, .07, .08, RED); rail_(sg*(W+.06), .26, .09, .10, RED)
        k = 8
        for i in range(k+1):
            x = lerp(-L+.05, L-.05, i/k); big = i % 2 == 0; r = .105 if big else .055; h = 1.22 if big else .90; p = Vector((x, sg*(W+.06), z(x)))
            with tint(mb, R.choice(RED)): log(mb, R, p-Vector((0, 0, .34)), p+Vector((0, 0, h)), r, r*.97, wob=.03, seg=L3(3, 1, 1))
            if big:
                with put(mb, p.x, p.y, p.z+h-.02), tint(mb, '#5E5240'): lathe(mb, [(r*1.18, 0, .8), (r*1.25, .06, 1.1), (r*.85, .10, .9), (r*1.15, .17, 1.2), (r*.95, .25, 1.1), (r*.35, .32, 1.2), (0, .38, 1.3)], PLASTER, n=L3(10, 7, 5))
                with tint(mb, '#4E463C'): [lathe(mb, [(r*1.10, z0, .9), (r*1.10, z0+.06, 1.1)], PLASTER, (p.x, p.y, p.z), n=L3(10, 7, 5)) for z0 in (.02, h-.22)] if C.lod < 2 else None
    for i in range(1, 8):                                                                          # traversi sotto l'impalcato
        x = lerp(-L, L, i/8)
        with tint(mb, '#6E4A32'): log(mb, R, (x, -W-.30, z(x)-.40), (x, W+.30, z(x)-.40), .10, wob=.05, seg=1)
    with tint(mb, '#8E8A90'): [chunk(mb, R, (sg*(L+.10), y, -.22), (.62, .70, .50), False, C.lod == 0) for sg in (-1, 1) for y in (-1.05, -.35, .35, 1.05)]
    [cushion(mb, R, Vector((sg*(L+R.uniform(-.1, .3)), y, .02)), R.uniform(.12, .22), BMOSS) for sg in (-1, 1) for y in (-1.25, 1.2, .5)]
    N = 8; return mb, [((lerp(-L, L, i/N), -W-.05, -.5), (lerp(-L, L, (i+1)/N), W+.05, 0), z(lerp(-L, L, i/N)), z(lerp(-L, L, (i+1)/N)), 'x') for i in range(N)]+[((lerp(-L, L, i/N), sg*(W+.06)-.07, 0), (lerp(-L, L, (i+1)/N), sg*(W+.06)+.07, 0), z(lerp(-L, L, i/N))+1., z(lerp(-L, L, (i+1)/N))+1., 'x') for i in range(N) for sg in (-1, 1)]
def bridge_pier(R):
    """Pila di pietra del ponte, 2,0 x 2,8 m alla base, alta 6 m: conci irregolari con muschio nei giunti. Quota 0 = sommita'."""
    mb = MB(); H, k = 6., L3(12, 12, 6); h = H/k
    for i in range(k):
        t = i/k; a, b = lerp(1.05, .80, t), lerp(1.45, 1.20, t); z0 = -H+i*h
        for q, (x0, x1, y0, y1, rz) in enumerate(((-a, a, -b, -b, 0), (-b, b, -a, -a, 90), (-a, a, -b, -b, 180), (-b, b, -a, -a, 270))):
            with put(mb, 0, 0, 0, rz):
                x = x0
                while x < x1-.02:
                    w = min(x1-x, R.uniform(.50, .95)); w = x1-x if x1-x-w < .28 else w
                    with tint(mb, R.choice(('#8D8992', '#9A969C', '#7E7B86', '#A29C98'))): cut_box(mb, x+.012, x+w-.012, y0-R.uniform(0, .05), y0+.34, z0+h-R.uniform(0, .02), h-.02, R.uniform(.80, 1.12), .035)
                    if C.lod == 0 and R.random() < .34: cushion(mb, R, Vector((x+w*R.random(), y0-.03, z0+.01)), R.uniform(.07, .15), R.choice((BMOSS, '#64802E')))
                    x += w
    with tint(mb, '#A29EA2'): cut_box(mb, -1.0, 1.0, -1.45, 1.45, .0, .26, 1.05, .05)
    moss_run(mb, R, lambda t: Vector((lerp(-.98, .98, t), -1.44, .0)), 10, (.10, .22)); [fern(mb, R, x, y, -H, .7) for x, y in ((1.2, -1.2), (-1.25, -1.0), (.4, -1.65))]
    return mb, [((-1.05, -1.45, -H-.2), (1.05, 1.45, 0), 'rot', 0)]
def hang_green(mb, R, P_, T, k):
    """Verde che vive sulla rupe: felci, ciuffi, fronde che pendono, cespuglietti, secondo la pendenza."""
    n, m = len(P_)-1, len(P_[0])-1
    for _ in range(L3(k, k//2, k//8)):
        i, j = R.randrange(1, n), R.randrange(1, m); p = P_[i][j]; q = R.random()
        if q < .30: fern(mb, R, p.x, p.y-.03, p.z, R.uniform(.35, .75))
        elif q < .72:
            for _ in range(L3(12, 6, 3)): blade(mb, R, (p.x+R.gauss(0, .16), p.y+R.gauss(0, .06), p.z-.04), R.uniform(.18, .52), L3(.030, .05, .12), R.uniform(.5, 1.5), R.uniform(3.4, 6.0), R.choice((0, 1, 2)), .7)
        else:
            col = hx(R.choice(('#5B8A34', '#77A042', '#44702C')))
            for _ in range(L3(26, 10, 3)): d = Vector((R.gauss(0, .6), -abs(R.gauss(.4, .4)), R.uniform(-.3, .7))); lam(mb, p+d*.20, d, R.uniform(.12, .22)*L3(1, 1.6, 3), .035*L3(1, 1.5, 3), col, R.uniform(.7, 1.15))
def gorge_cliff(kind):
    def go(R):
        """Rupe muschiata della gola, alta 8 m, passo 6 m: blocchi, cenge verdi, felci. corner = angolo sporgente di 90 gradi. Fronte -Y, piano alto a 8,0 erboso per 3 m."""
        mb = MB(); H = 8.; f = crag(R, -3, 3, -.4, H, (1.0, 1.75), 6., random.Random(131), .72); nx, nz = L3(34, 17, 7), L3(40, 20, 8); P_, T_ = [], []; cn = kind == 'corner'; sd = {'a': 5, 'b': 15, 'corner': 25}[kind]; back = .95
        for i in range(nx+1):
            u = i/nx; x = 6*u-3; w = min(1, min(u, 1-u)/.15); a, b = [], []
            for j in range(nz+1):
                z = lerp(-.3, H, j/nz); d, t, e = f(x, z); o = d+.11*n3((x*1.7*w, z*1.7, 3), 1.)*w-back*max(0, z/H)**1.8+.55*w*n3((x*.4, z*.4, sd), 1.); jx = w*.10*n3((x*3, z*3, 1), 1.) if 0 < i < nx else 0
                a.append(Vector(((4+o)*math.sin((u+jx/6)*math.pi/2), 4-(4+o)*math.cos((u+jx/6)*math.pi/2), z)) if cn else Vector((x+jx, -o, z))); b.append((t, e))
            P_.append(a); T_.append(b)
        rock_grid(mb, R, P_, T_, .42, '#9A96A0', False, .26, 1., BMOSS, MGL); rows = []
        for q, (dy, h) in enumerate(((0, 0), (-.16, .10), (.25, .22), (1.1, .12), (3.2, 0))):       # orlo erboso: zolla che sporge e si raccorda al piano
            r_ = []
            for i in range(nx+1):
                p = P_[i][nz]; w = min(1, min(i, nx-i)/nx/.15); hh = h*(1+.7*w*n3((i*24/nx*.45, q*3, 2), 1.))
                if cn: c = Vector((0, 4, H)); k = (p-c).length; r_.append(c+(p-c)*max(0, (k-dy*(1 if q < 4 else 9))/k)+Vector((0, 0, hh)))
                else: r_.append(Vector((p.x, p.y+dy*(1+.4*w*n3((i*24/nx*.5, 5, q), 1.)) if q < 4 else 4., H+hh)))
            rows.append(r_)
        G = [[rows[q][i] for q in range(5)] for i in range(nx+1)]; rock_grid(mb, R, G, [[(1., 1.)]*5 for _ in G], -9, GROCK, False, .1, 1., BMOSS, MGL)
        [end_wall(mb, R, P_[e], bk, ou, '#9A96A0', top=BMOSS, gl=MGL) for e, bk, ou in (((0, Vector((0, 1, 0)), Vector((-1, 0, 0))), (-1, Vector((-1, 0, 0)), Vector((0, 1, 0)))) if cn else ((0, Vector((0, 1, 0)), Vector((-1, 0, 0))), (-1, Vector((0, 1, 0)), Vector((1, 0, 0)))))]
        for _ in range(L3(230, 70, 10)): i = R.randrange(nx); p = G[i][1].lerp(G[i+1][2], R.random()); blade(mb, R, (p.x, p.y, p.z-.05), R.uniform(.16, .42), L3(.03, .06, .14), R.uniform(.3, 1.3), R.uniform(3.2, 6.2), R.choice((0, 1, 2)), .7)
        hang_green(mb, R, P_, T_, 46)
        with tint(mb, '#7E7A86'): [boulder(mb, R, (*((lambda g, r: (r*math.sin(g), 4-r*math.cos(g)))(R.uniform(.1, 1.45), R.uniform(4.9, 5.7)) if cn else (R.uniform(-2.6, 2.6), -R.uniform(.9, 1.7))), -.12), (R.uniform(.4, .9), R.uniform(.35, .7), R.uniform(.3, .65)), rough=.15) for _ in range(L3(6, 4, 2))]
        if not cn: return mb, [((-3, -.25, -.3), (3, 1.4, 2.8)), ((-3, .1, 2.8), (3, 2., 5.6)), ((-3, .55, 5.6), (3, 4., H))]
        k = 8; V = [(r*math.sin(i/k*math.pi/2), 4-r*math.cos(i/k*math.pi/2), z) for r, z in ((4.2, -.3), (3.85, 2.8), (3.45, 5.6), (3.1, H)) for i in range(k+1)]; n = k+1
        return mb, [('mesh', V+[(0, 4, H)], [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(3) for i in range(k)]+[(3*n+i, 3*n+i+1, len(V)) for i in range(k)])]
    return go
def gorge_rock(kind):
    def go(R):
        """Masso muschiato con felci. a = 3,2 x 2,6 m, alto 1,9; b = 1,9 x 1,6, alto 0,9; c = lastra piatta da guado, 1,9 x 1,5, sporge 0,32 dall'acqua."""
        mb = MB(); W, D, H, sd, pk, pw = {'a': (3.4, 2.8, 2.2, 5.1, ((-.1, .1, 1.), (.45, -.2, .66)), .50), 'b': (2.0, 1.7, 1.05, 7.7, ((.1, 0, 1.), (-.5, .1, .7)), .48), 'c': (2.0, 1.6, .36, 3.3, ((0, 0, 1.),), .16)}[kind]
        P_ = height_mass(mb, R, W, D, H, sd, 34, .10, '#9A96A0', .56 if kind != 'c' else 1.12, .2 if kind != 'c' else .34, {'a': .28, 'b': .18, 'c': .03}[kind], -.35, pw, pk, top=BMOSS, gl=MGL)
        if kind != 'c': hang_green(mb, R, P_, None, 12 if kind == 'a' else 6); f_rocks(mb, R, [(W*.55*math.cos(a), D*.55*math.sin(a)) for a in (-.7, -2., .6)], (.2, .4), 0)
        else: [blade(mb, R, (lambda a: (math.cos(a)*W*.42, math.sin(a)*D*.42, .16))(R.uniform(0, 6.28)), R.uniform(.08, .20), .03, .8, R.uniform(0, 6.28), 1, .7) for _ in range(L3(60, 20, 3))]
        return mb, [mass_mesh(P_, L3(5, 3, 2))]
    return go
def path_steps(R):
    """Sentiero a gradoni della gola: 6 lastre irregolari, sale 1,2 m in 3,6 m verso +Y, largo 1,9 m; muschio nei giunti, corda a destra. Le rampe si mettono in fila."""
    mb = MB(); n, H, L, hw = 6, 1.2, 3.6, .95
    with tint(mb, '#4E5A30'): mb.add([(-hw-.25, -.05, -.25), (hw+.25, -.05, -.25), (hw+.25, L+.02, H-.12), (-hw-.25, L+.02, H-.12)], [(0, 1, 2, 3)], [uv(S_PAINT[3], .1+.8*(k in (1, 2)), .1+.8*(k > 1)) for k in range(4)], [.7]*4, smooth=False)
    for i in range(n):
        y0, z = L*i/n, H*(i+1)/n; x = -hw+R.uniform(-.12, .05); e = hw+R.uniform(-.05, .14)
        while x < e-.05:
            w = min(e-x, R.uniform(.55, 1.05)); w = e-x if e-x-w < .35 else w
            with tint(mb, R.choice(('#A09C9E', '#8E8A92', '#B0A8A0', '#97928E'))): cut_box(mb, x+.015, x+w-.015, y0-R.uniform(.0, .08), y0+L/n+.10, z+R.uniform(-.012, .012), .26, R.uniform(.85, 1.15), .04)
            if R.random() < .7: cushion(mb, R, Vector((x+w, y0+R.uniform(.05, .4), z-.03)), R.uniform(.06, .13), R.choice((BMOSS, '#64802E')))
            x += w
    for sg in (-1, 1):
        for t in [(i+.5)/7 for i in range(7)]:
            with tint(mb, R.choice(('#7E7A86', '#8E8A94'))): boulder(mb, R, (sg*(hw+R.uniform(.22, .38)), L*t, H*t-.18), (R.uniform(.35, .6), R.uniform(.35, .6), R.uniform(.35, .55)), rough=.15)
            cushion(mb, R, Vector((sg*(hw+.30), L*t+.05, H*t+.20)), R.uniform(.14, .24), BMOSS)
        for _ in range(L3(5, 3, 0)): t = R.random(); fern(mb, R, sg*(hw+R.uniform(.4, .65)), L*t, H*t, R.uniform(.35, .6))
        for _ in range(L3(60, 20, 4)): t = R.random(); blade(mb, R, (sg*(hw+R.uniform(.05, .6)), L*t, H*t-.05), R.uniform(.15, .38), L3(.03, .06, .12), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    rope_line(mb, R, [Vector((hw+.22, y, H*y/L)) for y in (.30, 1.8, 3.30)], .12, .028, (.86,), True, .068, .4)
    for _ in range(L3(14, 6, 0)): t = R.random(); i = int(t*n); star(mb, R, Vector((R.uniform(-hw, hw), L*(i+.5)/n, H*(i+1)/n+.02)), Vector((0, 0, 1)), .07, hx(R.choice(MAPLE_)), .9)
    return mb, [((-hw-.2, 0, -.4), (hw+.2, L, 0), 0., H)]
def rest_shelter(R):
    """Riparo del viandante: quattro pali, tetto d'ardesia ricurvo, panca e tavolino su lastre."""
    mb = MB(); X, Y, H = 1.35, 1.0, 2.15
    with tint(mb, '#A29C98'): [cut_box(mb, lerp(-1.75, 1.75, i/4)+.02, lerp(-1.75, 1.75, (i+1)/4)-.02, lerp(-1.4, 1.4, j/3)+.02, lerp(-1.4, 1.4, (j+1)/3)-.02, .10+R.uniform(-.015, .015), .3, R.uniform(.85, 1.12), .04) for i in range(4) for j in range(3)]
    with tint(mb, '#7A5438'):
        for x in (-X, X):
            for y in (-Y, Y): log(mb, R, (x, y, .05), (x, y, H), .095, .085, wob=.08); [log(mb, R, (x, y, H-.55), (x-math.copysign(.42, x), y, H-.05), .05, wob=.08, seg=1)]
            log(mb, R, (x, -Y-.45, H), (x, Y+.45, H), .085, wob=.06); log(mb, R, (x, 0, H), (x, 0, H+.72), .07, wob=.06, seg=1)
        [log(mb, R, (-X-.45, y, H+.10), (X+.45, y, H+.10), .085, wob=.06) for y in (-Y, Y)]; [log(mb, R, (x, -Y-.1, .62), (x, Y+.1, .62), .05, wob=.06) for x in (-X,)]
    swept_gable(mb, R, -X-.62, X+.62, Y+.62, H-.20, H+.72, spots=(), sag=.20, col='#3E4E6A')
    with tint(mb, '#9A7048'): plank(mb, R, (-.85, .15, .48), (.42, 1.7, .08), long=1); [log(mb, R, (-.85, y, .08), (-.85, y, .45), .10, wob=.1, seg=1) for y in (-.45, .75)]; [plank(mb, R, (.25+d, .15, .66), (.30, .95, .06), long=1) for d in (-.16, .16)]; [log(mb, R, (.25, y, .08), (.25, y, .63), .075, wob=.1, seg=1) for y in (-.12, .42)]
    if C.lod < 2:
        merge(mb, pot(R, .5), .28, .0, .69); lantern(mb, R, X-.05, -Y-.12, H-.30); [cushion(mb, R, Vector((x, y, .06)), R.uniform(.12, .2), BMOSS) for x, y in ((-1.7, -1.2), (1.6, -1.35), (1.75, .6), (-1.7, .9))]
    [fern(mb, R, x, y, 0, .6) for x, y in ((-1.95, -.9), (1.95, -1.0), (1.9, 1.1), (-1.6, 1.6))]
    return mb, [((-1.75, -1.4, -.2), (1.75, 1.4, .10))]+[((x-.1, y-.1, .1), (x+.1, y+.1, H)) for x in (-X, X) for y in (-Y, Y)]+[((-1.06, -.7, .1), (-.64, 1.0, .52)), ((-.07, -.33, .1), (.57, .63, .69)), ((-X-.6, -Y-.6, H), (X+.6, Y+.6, H+.7))]
def fall_frame(R):
    """Cornice della cascata: due spalle di roccia, soglia incavata e massi al piede. Alta 6 m, luce d'acqua 3 m, larga 8. L'acqua e' un pezzo a parte."""
    mb = MB(); H = 6.; f = crag(R, -4, 4, -.4, H+1, (1.05, 1.7), amp=.62); nx, nz = L3(46, 23, 10), L3(34, 17, 7); P_, T_ = [], []
    for i in range(nx+1):
        x = lerp(-4, 4, i/nx); g = min(1, max(0, (abs(x)-1.35)/.65)); g = g*g*(3-2*g); top = H+(1.0+.35*n3((x*.8, 2, 2), 1.))*g-.22*(1-g); a, b = [], []
        for j in range(nz+1): z = lerp(-.4, top, j/nz); d, t, e = f(x, z); a.append(Vector((x+.10*n3((x*3, z*3, 1), 1.), -d*(.35+.65*g)-.10*n3((x*1.7, z*1.7, 3), 1.)-1.15*g*(1-.55*z/H)+.75*(z/H)**2, z))); b.append((t*(.72+.28*g), e))
        P_.append(a); T_.append(b)
    rock_grid(mb, R, P_, T_, .52, '#77747F', False, .22, 1., BMOSS, MGL); rows = [[P_[i][nz]+Vector((0, dy*2.8, dz*(1 if abs(lerp(-4, 4, i/nx)) > 1.7 else 0)+.0)) for dy, dz in ((0, 0), (.25, .14), (1., .05))] for i in range(nx+1)]; rock_grid(mb, R, rows, [[(1., 1.)]*3 for _ in rows], .2, '#77747F', False, .2, 1., BMOSS, MGL)
    L_ = [c for c in P_ if abs(c[0].x) > 1.9]; hang_green(mb, R, L_, None, 44)
    for x, y, s_ in ((-2.2, -1.7, 1.1), (2.3, -1.6, 1.2), (-1.2, -2.3, .7), (1.1, -2.5, .8), (.1, -1.7, .75), (-3.2, -1.9, .9), (3.3, -2.0, .8)):
        with tint(mb, R.choice(('#6E6C7A', '#7E7A86'))): boulder(mb, R, (x, y, -.25), (s_*1.2, s_, s_*.85), rough=.15)
        if abs(x) > 1.8: cushion(mb, R, Vector((x, y, s_*.52)), s_*.38, BMOSS)
    return mb, [((-4, -1.1, -.4), (-1.7, 2.8, H+.9)), ((1.7, -1.1, -.4), (4, 2.8, H+.9)), ((-1.7, .1, -.4), (1.7, 2.8, H-.25))]
def fall_water(R):
    """Acqua ferma della cascata, 6 m x 2,8 m: veli sovrapposti a strisce, schiuma al piede. Da togliere se il livello usa lo shader delle cascate."""
    mb = MB(); H = 6.; o = getattr(mb, 't', None); mb.t = None
    for q, (hw, y0, kk) in enumerate(((1.42, .45, 1.), (1.05, .28, 1.12))):
        nx, nz = L3(26, 13, 6), L3(18, 9, 4); g = lambda x, t, q=q: Vector((x*(1+.10*t)+.05*n3((x*3, t*3, q), 1.), y0-1.05*t**.45-.16*n3((x*2.6, t*1.2, q), 1.), H-.28-(H-.10)*t**1.25)); V = [[g(lerp(-hw, hw, i/nx), j/nz) for j in range(nz+1)] for i in range(nx+1)]
        for i in range(nx):
            s_ = .5+.9*n3((i*24/nx*.9, q*7, 1), 1.); lo = max(.25, 1-.55*abs(n3((i*1.3, q, 5), 1.))*1.6) if q else 1.
            for j in range(nz):
                if j/nz > lo: continue
                t = j/nz; b = min(1.2, max(.50, .52+.55*s_+.42*t**3+.30*n3((i*.9, t*5, q+3), 1.)))*kk; c = (.52*b+.30*t**3, .80*b+.10*t**3, .95*b); mb.add([V[i][j], V[i][j+1], V[i+1][j+1], V[i+1][j]], [(0, 1, 2, 3)], [uv(PLASTER, .3+.02*k, .5) for k in range(4)], [c]*4, smooth=True)
    mb.t = o
    for i in range(L3(46, 24, 8)):
        a = R.uniform(0, 6.28); d = R.random()**.6; s_ = R.uniform(.14, .42)*(1.15-.5*d)
        with tint(mb, '#F4FBFF'): boulder(mb, R, (math.cos(a)*1.9*d, -.95+math.sin(a)*.95*d, -.12), (s_*1.5, s_*1.3, s_*1.1), rough=.22)
    for j in range(L3(4, 3, 1)):
        n = L3(30, 18, 10); r0 = 1.6+j*.55
        with tint(mb, '#DDF3F6'):
            for i in range(n):
                if n3((i*.7, j*3, 2), 1.) < -.12: continue
                p = lambda k, r: Vector((math.cos(2*math.pi*k/n)*r*1.25, -.95+math.sin(2*math.pi*k/n)*r*.8, .03)); w = .10-.015*j; mb.add([p(i, r0), p(i+1, r0), p(i+1, r0+w), p(i, r0+w)], [(3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [1.05]*4, smooth=False)
    return mb, []
def wild_bank(R):
    """Riva fiorita: iris viola, felci, fiorellini bianchi e sassi muschiati, 3 x 1,2 m."""
    mb = MB(); [merge(mb, mountain_irises(R)[0], x, y, 0, R.uniform(0, 360), s_) for x, y, s_ in ((-.95, .10, 1.15), (.15, .25, 1.3), (1.05, -.05, 1.05))]
    for x, y, s_ in ((-1.4, -.25, .5), (-.4, -.30, .38), (.65, -.35, .45), (1.45, .2, .55)):
        with tint(mb, '#7E7A86'): boulder(mb, R, (x, y, -.12), (s_*1.3, s_, s_*.9), rough=.15)
        cushion(mb, R, Vector((x, y, s_*.52)), s_*.42, BMOSS)
    [fern(mb, R, x, y, 0, R.uniform(.5, .8)) for x, y in ((-1.5, .3), (-.45, .45), (.6, .5), (1.55, -.2), (.0, -.35))]
    for _ in range(L3(26, 12, 0)):
        x, y = R.uniform(-1.5, 1.5), R.uniform(-.5, .5); h = R.uniform(.16, .34); blade(mb, R, (x, y, 0), h, .014, .1, 0, 1, .7)
        for k in range(5): a = 1.257*k; lam(mb, Vector((x, y, h)), Vector((math.cos(a), math.sin(a), .5)), .05, .016, (1.15, 1.15, 1.1))
    for _ in range(L3(110, 36, 8)): blade(mb, R, (R.uniform(-1.6, 1.6), R.uniform(-.55, .6), -.04), R.uniform(.14, .40), L3(.03, .06, .14), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .65)
    return mb, []
def undergrowth(kind):
    def go(R):
        """Sottobosco, chiazza di circa 3,4 x 3 m che copre il suolo nudo: a = felci fitte, cuscini di muschio e foglie d'acero cadute; b = arbusti bassi, felci e germogli di bambu'."""
        mb = MB(); spot = lambda k=1.: (lambda a, r: (math.cos(a)*r*1.75, math.sin(a)*r*1.5))(R.uniform(0, 6.28), math.sqrt(R.random())*k)
        for _ in range(L3(9, 5, 2)): x, y = spot(.85); s_ = R.uniform(.18, .40); cushion(mb, R, Vector((x, y, -.07)), s_, R.choice((BMOSS, '#64802E', '#7E9443')))
        for _ in range(L3(4, 3, 2)):
            x, y = spot(.8); s_ = R.uniform(.35, .75)
            with tint(mb, '#7E7A86'): boulder(mb, R, (x, y, -.14), (s_*1.3, s_, s_*.8), rough=.15)
            cushion(mb, R, Vector((x, y, s_*.42)), s_*.42, BMOSS)
        for _ in range(L3(20 if kind == 'a' else 9, 9 if kind == 'a' else 5, 0)): x, y = spot(); fern(mb, R, x, y, -.02, R.uniform(.45, .95))
        if kind == 'b':
            for _ in range(L3(5, 4, 3)):                                                            # arbusti: cupole di foglie lanceolate su rametti
                x, y = spot(.75); r = R.uniform(.38, .62); g = R.choice(((.30, .47, .10), (.40, .53, .12), (.23, .39, .11)))
                for _ in range(L3(210, 60, 14)):
                    a, e = R.uniform(0, 6.28), R.uniform(-.1, 1.4); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); q = R.uniform(.62, 1.); k = (.50+.55*q*max(.2, d.z))*R.uniform(.85, 1.15)
                    lam(mb, Vector((x, y, .10))+d*r*q, (d+Vector((R.gauss(0, .5), R.gauss(0, .5), -.1))).normalized(), L3(.13, .24, .42), L3(.045, .10, .20), g, k)
            for _ in range(L3(3, 2, 0)): x, y = spot(.7); culm(mb, R, x, y, R.uniform(.9, 1.7), .022, .10, R.uniform(0, 6.28), .5)
        for _ in range(L3(240, 70, 14)): x, y = spot(); blade(mb, R, (x, y, -.04), R.uniform(.12, .38), L3(.03, .06, .16), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .65)
        for _ in range(L3(34 if kind == 'a' else 12, 10, 0)): x, y = spot(); star(mb, R, Vector((x, y, R.uniform(.02, .10))), Vector((R.gauss(0, .3), R.gauss(0, .3), 1)).normalized(), R.uniform(.06, .10), hx(R.choice(MAPLE_)), .95)
        return mb, []
    return go
def pool_shore(R):
    """Riva di ciottoli, 4 m lungo X: sassi bagnati verso l'acqua (-Y), massi muschiati e felci verso terra. Nasconde il bordo netto fra acqua e terreno."""
    mb = MB(); wv = lambda x: .16*math.sin(x*2.1)+.10*math.sin(x*4.3+1)
    for _ in range(L3(52, 30, 14)):
        x, v = R.uniform(-2.1, 2.1), R.random(); y = lerp(-.80, .35, v)+wv(x); s_ = R.uniform(.12, .30)*(1+.7*v)*L3(1, 1.3, 1.8)
        with tint(mb, R.choice(('#5E5C6C', '#6C6A78', '#77707A')) if v < .4 else R.choice(('#8E8A94', '#7E7A86', '#9A9296'))): boulder(mb, R, (x, y, -.12+.10*v), (s_*1.35, s_, s_*.75), rough=.12)
    for x, s_ in ((-1.7, .62), (-.55, .85), (.75, .55), (1.6, .78)):
        y = .42+wv(x)
        with tint(mb, '#7E7A86'): boulder(mb, R, (x, y, -.15), (s_*1.35, s_, s_*.9), rough=.15)
        cushion(mb, R, Vector((x, y, s_*.50)), s_*.45, BMOSS)
    [fern(mb, R, x, .7+wv(x), 0, R.uniform(.5, .85)) for x in (-2., -1.1, .1, 1.1, 2.)]
    for _ in range(L3(110, 34, 8)): x = R.uniform(-2.1, 2.1); blade(mb, R, (x, R.uniform(.2, .95)+wv(x), -.04), R.uniform(.15, .42), L3(.03, .06, .15), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .65)
    return mb, []
def path_landing(R):
    """Pianerottolo del sentiero, 2,6 x 2,4 m, piano a quota 0,10: lastre a spacco con muschio nei giunti e sassi ai lati. Unisce due rampe o fa curvare il cammino."""
    mb = MB(); G = [[Vector((lerp(-1.3, 1.3, i/4)+(R.uniform(-.16, .16) if 0 < i < 4 else 0), lerp(-1.2, 1.2, j/4)+(R.uniform(-.14, .14) if 0 < j < 4 else 0), 0)) for j in range(5)] for i in range(5)]
    with tint(mb, '#4E5A30'): mb.add([(-1.5, -1.25, .06), (1.5, -1.25, .06), (1.5, 1.25, .06), (-1.5, 1.25, .06)], [(0, 1, 2, 3)], [uv(S_PAINT[3], .1+.8*(k in (1, 2)), .1+.8*(k > 1)) for k in range(4)], [.7]*4, smooth=False)
    for i in range(4):
        for j in range(4):
            q = [G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]]; c = sum(q, Vector())/4; z = R.uniform(-.012, .012); a = [c+(p-c)*.93+Vector((0, 0, -.25)) for p in q]; b = [c+(p-c)*.93+Vector((0, 0, z+.075)) for p in q]; t = [c+(p-c)*.84+Vector((0, 0, z+.10)) for p in q]; V_ = a+b+t; k = R.uniform(.85, 1.15)
            with tint(mb, R.choice(('#A09C9E', '#8E8A92', '#B0A8A0', '#97928E'))): mb.add(V_, [(8, 9, 10, 11)]+[(m+e, m+(e+1) % 4, m+4+(e+1) % 4, m+4+e) for m in (0, 4) for e in range(4)], [uv(PLASTER, .15+.7*((p.x+1.4)/2.8), .15+.7*((p.y+1.3)/2.6)) for p in V_], [.6*k]*4+[.9*k]*4+[k]*4, smooth=False)
            if R.random() < .5: cushion(mb, R, Vector((q[2].x, q[2].y, .06)), R.uniform(.07, .14), R.choice((BMOSS, '#64802E')))
    for sg in (-1, 1):
        for y in (-.95, -.35, .3, .95):
            with tint(mb, R.choice(('#7E7A86', '#8E8A94'))): boulder(mb, R, (sg*R.uniform(1.5, 1.66), y, -.18), (R.uniform(.35, .65), R.uniform(.35, .6), R.uniform(.35, .6)), rough=.15)
            cushion(mb, R, Vector((sg*1.58, y, .22)), R.uniform(.14, .24), BMOSS)
        [fern(mb, R, sg*1.85, y, 0, R.uniform(.4, .65)) for y in (-.6, .7)]
    for _ in range(L3(90, 30, 5)): sg = R.choice((-1, 1)); blade(mb, R, (sg*R.uniform(1.3, 1.95), R.uniform(-1.2, 1.2), -.05), R.uniform(.12, .34), L3(.03, .06, .14), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    for _ in range(L3(16, 6, 0)): star(mb, R, Vector((R.uniform(-1.2, 1.2), R.uniform(-1.1, 1.1), .125)), Vector((0, 0, 1)), .07, hx(R.choice(MAPLE_)), .9)
    return mb, [((-1.5, -1.2, -.4), (1.5, 1.2, .10))]
def moss_lantern(R):
    """Lanterna di pietra muschiata del sentiero, alta 1,55 m: base, fusto, camera della luce con quattro finestre, cappello a falde rialzate e pomo."""
    mb = MB(); st = '#A6A29C'; N = 6
    def ring(P_, k=1.):
        n = L3(N*2, N, N); V_, U_, K_ = [], [], []
        for r, z, c in P_:
            for i in range(n): a = 2*math.pi*(i+.5)/n; q = r*(1 if n == N or i % 2 else 1.035); V_.append(Vector((q*math.cos(a), q*math.sin(a), z+(.045*(i % 2) if c < 0 else 0)))); U_.append(uv(PLASTER, .1+.8*(i/n), .1+.8*min(1, z/1.6))); K_.append(abs(c)*k)
        m = len(P_)-1; mb.add(V_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)]+[tuple(m*n+i for i in range(n))], U_, K_, smooth=False)
    with tint(mb, st):
        ring(((.36, -.12, .7), (.36, .10, .95), (.31, .16, 1.05), (.20, .20, .9))); ring(((.13, .18, .75), (.115, .45, .95), (.15, .50, 1.05), (.115, .55, .95), (.13, .82, .9))); ring(((.14, .80, .7), (.29, .88, .95), (.29, .95, 1.05), (.2, .97, .9)))
        for i in range(4): a = math.pi/4+i*math.pi/2; cut_box(mb, .155*math.cos(a)-.04, .155*math.cos(a)+.04, .155*math.sin(a)-.04, .155*math.sin(a)+.04, 1.20, .25, .95, .01)
        ring(((.21, 1.17, .7), (.42, 1.19, -.95), (.40, 1.24, -1.05), (.20, 1.36, 1.0), (.09, 1.42, .95))); ring(((.06, 1.40, .8), (.095, 1.47, 1.), (.07, 1.53, 1.05), (.015, 1.58, 1.)))
    with tint(mb, '#FFE9B0'): ring(((.095, .96, 1.25), (.095, 1.19, 1.25)))
    for x, y, z, s_ in ((.17, .10, 1.325, .075), (.25, .15, 1.275, .085), (-.15, -.14, 1.335, .07), (-.23, -.17, 1.28, .08), (-.27, -.05, 1.285, .06), (.02, .22, 1.325, .07), (.02, -.31, 1.27, .06), (.22, -.12, .935, .05), (-.2, -.13, .935, .045), (.26, .1, .145, .07), (-.22, .18, .15, .08), (-.1, -.27, .15, .07), (.12, -.29, .13, .06)): cushion(mb, R, Vector((x, y, z)), s_, BMOSS)
    [fern(mb, R, x, y, 0, .38) for x, y in ((.42, .15), (-.40, .22))]
    for _ in range(L3(50, 18, 4)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.42, math.sin(a)*.42, -.04), R.uniform(.1, .3), L3(.025, .05, .12), .6, R.uniform(0, 6.28), R.choice((0, 1)), .7)
    return mb, [((-.34, -.34, -.12), (.34, .34, .2)), ((-.15, -.15, .2), (.15, .15, .85)), ((-.32, -.32, .85), (.32, .32, 1.5))]
BAMBOO = {"mountain_bamboo_a": bamboo('a'), "mountain_bamboo_b": bamboo('b'), "mountain_bamboo_c": bamboo('c'), "mountain_maple_a": maple('a'), "mountain_maple_b": maple('b'), "mountain_cliff_pine": cliff_pine, "mountain_red_bridge": red_bridge, "mountain_bridge_pier": bridge_pier,
          "mountain_gorge_cliff_600_a": gorge_cliff('a'), "mountain_gorge_cliff_600_b": gorge_cliff('b'), "mountain_gorge_cliff_corner": gorge_cliff('corner'), "mountain_gorge_rock_a": gorge_rock('a'), "mountain_gorge_rock_b": gorge_rock('b'), "mountain_ford_stone": gorge_rock('c'),
          "mountain_path_steps": path_steps, "mountain_rest_shelter": rest_shelter, "mountain_fall_frame": fall_frame, "mountain_fall_water": fall_water, "mountain_wild_bank": wild_bank,
          "mountain_undergrowth_a": undergrowth('a'), "mountain_undergrowth_b": undergrowth('b'), "mountain_pool_shore": pool_shore, "mountain_path_landing": path_landing, "mountain_moss_lantern": moss_lantern}
BAMBOO = {n_: no_skirt(f_) for n_, f_ in BAMBOO.items()}
