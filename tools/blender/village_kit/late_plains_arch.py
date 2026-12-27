# ---------- Pianure: il grande arco del castello, intero e a sesto acuto, dentro un muro grosso che scende a sinistra verso il colle
# e a destra sale in un pezzo piu' alto e frastagliato. Facce larghe e calme, conci a gruppi, ghiera chiara con gocciolatoio.
# Prende il posto della versione di ruins.py.
_AR_R, _AR_K, _AR_ZS, _AR_RING, _AR_TH, _AR_Z0 = 3.0, 1.345, 3.1, .74, 2.4, -1.2                       # mezza luce, sesto, imposta, altezza dei conci, spessore, piede
_AR_WALL, _AR_PALE, _AR_STONE = '#F2DDB0', '#FFE3B2', '#F3D8A5'
_AR_TOP = [(-7.0, 4.7), (-6.2, 5.35), (-5.2, 5.95), (-4.2, 6.75), (-3.2, 7.45), (-2.0, 8.0), (-.8, 8.3), (.6, 8.36), (2.0, 8.24), (3.2, 8.12), (4.8, 8.15)]
_AR_HIGH = [(4.25, 9.35), (4.6, 9.6), (5.45, 9.75), (5.7, 9.45), (6.25, 9.55), (6.5, 9.95), (7.2, 10.05), (7.4, 9.7), (7.7, 9.6), (8.0, 8.9)]


def _ar_prof(P_, x):
    if x <= P_[0][0]: return P_[0][1]
    return next((lerp(a[1], b[1], (x-a[0])/(b[0]-a[0])) for a, b in zip(P_, P_[1:]) if a[0] <= x <= b[0]), P_[-1][1])


def _ar_u(x): return .08+.37*tri_wave(x/2.6)                                                       # la parte dell'intonaco senza strappi
def _ar_v(z): return .28+.44*tri_wave(z/2.6)
def _ar_top(x): return _ar_prof(_AR_TOP, x)+.10*n3((x*1.1, 3, 0), 1.2)
def _ar_high(x): return _ar_prof(_AR_HIGH, x)


def _ar_curve(x, e=0.):
    """Quota dell'intradosso alla distanza x dal centro, allargato di e."""
    off = _AR_R*(_AR_K-1); Q = _AR_R*_AR_K+e; return _AR_ZS+math.sqrt(max(0, Q*Q-(abs(x)+off)**2))


@contextmanager
def _ar_soft():
    """Tempo leggero sulla pietra: macchie larghe e tenui, un'ombra di muschio solo al piede. Le facce restano chiare.
    Dell'atlante usa solo le pietre pulite: quelle col muschio dipinto, su conci cosi' grandi, sembrano toppe."""
    global weather, S_PAINT
    old = weather, S_PAINT; S_PAINT = [S_PAINT[i] for i in (0, 2, 3, 6)]
    def weather(p):
        big = 1+.10*n3((p.x, p.y, p.z), .35, 3); w = n3((p.x*.6, p.z*.6, p.y), .8, 9); m = max(0, 1-(p.z+.4)/1.7)*.38
        return big*(1.02+.03*w)*(1-.30*m), big*(1-.10*m), big*(.98-.05*w)*(1-.50*m)
    try: yield
    finally: weather, S_PAINT = old


def _ar_concio(mb, R, P, s0, s1, t0, t1, ya, yb, sh=1., bev=.05):
    """Concio passante della ghiera: P(s, t) -> (x, z), faccia a ya (verso chi guarda), fondo a yb. Angoli scheggiati, spigoli smussati; il sotto e' vera pietra vista da sotto."""
    r = R.choice(STONES); e = R.uniform(1.0, 1.13)*sh; wr = R.gauss(.012, .012); hs, ht = s1-s0, t1-t0; g = .012; u0, v0 = R.random()*.3, .33+R.random()*.06
    C4 = [(s0+g, t0), (s1-g, t0), (s1-g, t1), (s0+g, t1)]; O = []
    if C.lod < 2:
        for i, (s, t) in enumerate(C4):
            a, b = C4[i-1], C4[(i+1) % 4]; k = [min(.4, R.uniform(.035, .085)*(2. if R.random() < .16 else 1)/max(.05, math.hypot(q[0]-s, q[1]-t))) for q in (a, b)]
            O += [(lerp(s, a[0], k[0]), lerp(t, a[1], k[0])), (lerp(s, b[0], k[1]), lerp(t, b[1], k[1]))]
    else: O = C4
    m = len(O); cs_, ct = (s0+s1)/2, (t0+t1)/2; dy = R.uniform(-.03, .03); tl = R.uniform(-.03, .03); vs, us, cs = [], [], []
    ringy = ((yb, 0, .62), (ya+dy+bev, 0, .80), (ya+dy, bev, 1.06)) if C.lod < 2 else ((yb, 0, .72), (ya+dy, .01, 1.02))
    for y, ins, q in ringy:
        for s, t in O:
            s_, t_ = lerp(s, cs_, min(.4, 2*ins/max(.1, hs))), lerp(t, ct, min(.4, 2*ins/max(.1, ht))); x, z = P(s_, t_); yy = y+(tl*(t_-ct)/max(.1, ht)*2 if ins else 0); p = Vector((x, yy, z)); vs.append(p)
            low = .93 if t < ct and not ins else 1.; W_ = weather(mb.M @ p); cs.append(tuple(e*q*low*c*w for c, w in zip((1+wr, 1, 1-wr), W_))); us.append(uv(r, min(.98, u0+.6*(s_-s0)/max(hs, .7)+(0 if ins else .06)), min(.98, max(.02, v0+.34*(t_-t0)/max(ht, .7)+(.30 if t > ct else -.30)*(y == yb)))))
    n = len(ringy); F = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(n-1) for i in range(m)]+[tuple((n-1)*m+i for i in range(m))]
    a, b, c = [vs[i] for i in F[-1][:3]]
    if (b-a).cross(c-b).y > 0: F = [f[::-1] for f in F]
    mb.add(vs, F, us, cs, smooth=False)


def _ar_ring(mb, R):
    """Ghiera, stipiti, sottarco e gocciolatoio: gli stessi giunti sul fronte e sul retro, teste piu' lunghe e piu' corte che si ammorsano nel sottarco."""
    off = _AR_R*(_AR_K-1); Rk = _AR_R*_AR_K; am = math.acos(off/Rk); V = random.Random(5); hy = _AR_TH/2; n = 9
    def cuts(k, lo, hi, j):
        c = [lo+(hi-lo)*i/k+(V.uniform(-j, j) if 0 < i < k else 0) for i in range(k+1)]; return list(zip(c, c[1:]))
    for sg in (-1, 1):
        arc = lambda a, t, sg=sg: (sg*(math.cos(a/Rk)*(Rk+t)-off), _AR_ZS+math.sin(a/Rk)*(Rk+t)); jamb = lambda z, t, sg=sg: (sg*(_AR_R+t), z); L = am*Rk
        for face in (0, 1):
            A = cuts(n, 0, L-.17, .06); J = cuts(7, _AR_Z0, _AR_ZS, .07)
            Y = lambda d, face=face: (-hy-.17, -hy+d) if not face else None
            with put(mb, 0, 0, 0, 180 if face else 0):
                sgn = lambda f: (lambda s, t: ((lambda q: (-q[0], q[1]))(f(s, t)) if face else f(s, t)))
                for i, (a, b) in enumerate(A):
                    d = (.62, .92)[i % 2]; _ar_concio(mb, R, sgn(arc), a, b, 0, _AR_RING*(1+V.uniform(-.05, .07)), -hy-.17, -hy+d)
                for i, (a, b) in enumerate(J):
                    d = (.92, .62)[i % 2]; _ar_concio(mb, R, sgn(jamb), a, b, 0, _AR_RING*(1.0, 1.24)[i % 2]*(1+V.uniform(-.05, .05)), -hy-.17, -hy+d)
                for i, (a, b) in enumerate(cuts(L3(13, 13, 6), -.10, L+.04, .04)): _ar_concio(mb, R, sgn(arc), a, b, _AR_RING+.02, _AR_RING+.18, -hy-.21, -hy+.2, .97, .03)       # gocciolatoio: tiene l'acqua lontana dalla faccia
                x_, z_ = arc(-.10, _AR_RING+.1); _ar_concio(mb, R, lambda s, t: ((-x_ if face else x_)+s, z_+t), -.17, .17, -.26, .02, -hy-.27, -hy+.2)                      # peduccio
        with tint(mb, _AR_STONE):                                                                    # sottarco: conci larghi, arretrati di un dito
            for f, S in ((arc, cuts(11, 0, L, .07)), (jamb, cuts(7, _AR_Z0, _AR_ZS, .09))):
                for a, b in S: _ar_concio(mb, R, f, a, b, .05+V.uniform(0, .03), .5, -hy+.5, hy-.5, .98)
    zt = _ar_curve(0)
    for face in (0, 1):
        with put(mb, 0, 0, 0, 180 if face else 0): _ar_concio(mb, R, lambda s, t: (s*(1+.30*t), zt+t), -.21, .21, -.02, _AR_RING+.12, -hy-.24, -hy+.95, 1.03)
    with tint(mb, _AR_STONE): _ar_concio(mb, R, lambda s, t: (s, zt+t), -.24, .24, .06, .5, -hy+.6, hy-.6, .98)


def _ar_y(x, z, hy, sd, bite):
    """Rilievo della faccia: onde larghe e basse; bite(x, z) = quanto manca di paramento."""
    return -hy+.09*n3((x*.45, z*.45, sd), 1., 7)+.035*n3((x*1.5, z*1.3, sd), 1., 8)+bite(x, z)


def _ar_face(mb, R, xs, low, top, brk, hy, sd, bite, na, nb, edge):
    """Una faccia del muro a colonne: da low(x) a top(x), con una riga di vertici alla quota brk cosi' i pezzi vicini combaciano."""
    o = getattr(mb, 't', None); vs, us, cs = [], [], []; rows = None; F = []; b0 = hx(_AR_WALL); mb.t = None
    for i, x in enumerate(xs):
        lo, hi = low(x), top(x); Z = ([lerp(lo, brk, j/na) for j in range(na)] if lo < brk-.01 else [lo]*na)+[lerp(max(lo, brk), hi, j/nb) for j in range(nb+1)]
        for z in Z:
            x_ = x+edge(x, z); y = _ar_y(x_, z, hy, sd, bite); vs.append(Vector((x_, y, z))); us.append(uv(PLASTER, _ar_u(x_+sd), _ar_v(z)))
            big = 1+.14*n3((x_*.35, z*.35, sd), 1., 3); wm = n3((x_*.5, z*.4, sd+4), 1., 5); st = max(0, n3((x_*1.5, z*.16, sd), 1., 6)-.05)*math.exp(-max(0, hi-z)/1.9); m = max(0, 1-(z+.3)/2.)*.42; q = big*(1-.55*st)*(1-.55*min(1, bite(x_, z)*2.5))
            cs.append(tuple(c*q*k for c, k in zip(b0, (.97+.05*wm-.20*m, .91-.10*m, .80-.07*wm-.30*m))))
    m = na+nb+1
    for i in range(len(xs)-1):
        for j in range(m-1):
            f = (i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1)
            if (vs[f[0]]-vs[f[3]]).length+(vs[f[1]]-vs[f[2]]).length > .02: F.append(f)
    mb.add(vs, F, us, cs); mb.t = o


def _ar_block(mb, R, q4, yf, d, col, near, e=1.):
    """Concio posato sulla faccia ondulata: near = sbozzato e in rilievo, altrimenti una lastra appena leggibile, quasi del colore del muro."""
    cx, cz = sum(p[0] for p in q4)/4, sum(p[1] for p in q4)/4; w, h = q4[1][0]-q4[0][0], min(q4[3][1]-q4[0][1], q4[2][1]-q4[1][1])
    if w < .16 or h < .10: return
    g = .014 if near else .007; O = P_ = [(x+math.copysign(g, cx-x), z+math.copysign(g, cz-z)) for x, z in q4]; m = min(w, h); r = R.choice(S_PAINT); wr = R.gauss(0, .02); fu = R.choice((-1, 1)); vs, us, cs = [], [], []
    if near and C.lod == 0:
        O = []; big = R.randrange(8)
        for i in range(4):
            (x, z), (xp, zp), (xn, zn) = P_[i], P_[i-1], P_[(i+1) % 4]; lp, ln = math.hypot(xp-x, zp-z), math.hypot(xn-x, zn-z); k1, k2 = [m*(R.uniform(.24, .40) if i == big else R.uniform(.06, .18)) for _ in (0, 1)]
            O += [(x+(xp-x)*k1/lp, z+(zp-z)*k1/lp), (x+(xn-x)*k2/ln, z+(zn-z)*k2/ln)]
    n = len(O); tx, tz = R.uniform(-.3, .3)*d, R.uniform(-.3, .1)*d
    def pt(x, z, o, sh): v = Vector((x, yf(x, z)-o, z)); vs.append(v); cs.append(tuple(e*sh*c*q for c, q in zip((1+wr, 1, 1-wr), weather(mb.M @ v)))); us.append(uv(r, .5+.42*fu*(x-cx)/max(w, h), .5+.42*(z-cz)/max(h, w)))
    f_ = lambda x, z: d+tx*(x-cx)/w+tz*(z-cz)/h
    with tint(mb, col):
        if C.lod == 2 or C.lod == 1 and not near: [pt(x, z, max(.05, f_(x, z)), 1.) for x, z in O]; mb.add(vs, [tuple(range(n))], us, cs, smooth=False); return
        [pt(x, z, -.05, .50 if near else .74) for x, z in O]; b = min(.035, m*.12) if near else .012
        for x, z in O: k = min(.4, b/max(.01, math.hypot(cx-x, cz-z))); pt(lerp(x, cx, k), lerp(z, cz, k), f_(x, z), .99)
        mb.add(vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n, 2*n))], us, cs, smooth=False)


def _ar_courses(mb, R, a, b, top, yf, groups, seed, hole=False, void=None):
    """Corsi di conci sulla faccia. Gli stessi tagli in tutti i livelli. groups = [(x, z, rx, rz)] dove la pietra sporge; altrove corre appena segnata, con zone lisce."""
    V = random.Random(seed); z = _AR_Z0; k = 0; wave = lambda x, k: .06*n3((x*.6, k*3.7+seed, 0), 1.4) if k else 0
    while z < 10.3:
        h = V.choice((.38, .46, .52, .60)); x = a+V.uniform(-.3, 0)
        while x < b-.05:
            w = V.choice((.62, .78, .95, 1.15, 1.35)); x1 = min(x+w, b); x1 = b if b-x1 < .35 else x1; x0 = max(x, a); c, m = (x0+x1)/2, z+h/2; sr = V.uniform(-.03, .03); q_, e, dq, ci = V.random(), V.uniform(-1, 1), V.random(), V.randrange(3); x = x1
            t0, t1 = top(x0)-.16, top(x1)-.16
            if min(t0, t1) < z+.14 or (hole and abs(c) < _AR_R+.70 and m < _ar_curve(min(abs(c), _AR_R+.70), .70)) or (void and void(c, m) > .03): continue
            near = any(((c-gx)/rx)**2+((m-gz)/rz)**2+.55*e < 1 for gx, gz, rx, rz in groups); calm = n3((c*.42, m*.5, seed*3), 1., 2) < -.02
            if not near and (calm and q_ < .85 or q_ < .16): continue
            P4 = ((x0+.02, z+wave(x0, k)), (x1+sr, z+wave(x1, k)), (x1-sr, min(t1, z+h+wave(x1, k+1))), (x0+.02, min(t0, z+h+wave(x0, k+1))))
            if near: _ar_block(mb, R, P4, yf, .045+.055*dq, (_AR_STONE, '#FBE1AF', '#EBCF9A')[ci], True, .97+.05*e)
            elif C.lod < 2: _ar_block(mb, R, P4, yf, .014+.012*dq, '#FFE4B2', False, .97+.035*e)
        z += h; k += 1


@contextmanager
def _ar_leaves():
    """Foglie d'edera a sei triangoli, senza rovescio: stanno addosso al muro."""
    global ivy_leaf, twig
    old, ot = ivy_leaf, twig
    def twig(mb, a, b, r0, r1): w = Vector((r0*1.5, 0, 0)); d = Vector((0, -.03, 0)); mb.add([a-w, a+w+d, b+w+d, b-w], [(0, 1, 2, 3)], [uv(W_NAT[0], *q) for q in ((.1, .2), (.2, .2), (.2, .4), (.1, .4))], [.6]*4)
    def ivy_leaf(mb, R, p, n, q, col, roll=None, back=True):
        if C.lod: return old(mb, R, p, n, q, col, roll, False)
        n = Vector(n).normalized(); t = n.cross(Vector((0, 0, 1))).normalized(); u = t.cross(n); a = R.gauss(0, .5); X, Z = t*math.cos(a)+u*math.sin(a), u*math.cos(a)-t*math.sin(a); e = R.uniform(.84, 1.14); p = Vector(p)+n*R.uniform(.01, .05); lift = R.uniform(.1, .45)
        P_ = lambda x, z, o: p+X*x*q+Z*z*q+n*q*(o-lift*z*.55); c = lambda k: (e*k,)*3
        with tint(mb, col): mb.add([P_(0, -.30, .10)]+[P_(x, z, -.2*abs(x)) for x, z in LEAF6], [(0, 1+i, 1+(i+1) % 6) for i in range(6)], [uv(PLASTER, .5, .5)]*7, [c(1.1), c(.70), c(.92), c(.78), c(1.), c(.78), c(.92)], smooth=False)
    try: yield
    finally: ivy_leaf, twig = old, ot


def _ar_sod(mb, *a, **k):
    """La zolla di ruins.py, piu' chiara e dorata: erba secca d'estate."""
    n = len(mb.c); sod(mb, *a, **k); mb.c[n:] = [(min(1.6, c[0]*2.2), min(1.6, c[1]*1.8), min(1.6, c[2]*1.35)) for c in mb.c[n:]]


def _ar_crack(mb, x, z, L, yf, seed, a=0.):
    """Crepa a inchiostro: segno sottile che cambia direzione e finisce in punta."""
    if C.lod == 2: return
    V = random.Random(seed); P_ = [(x, z)]; n = 7
    for i in range(n): b = a+V.uniform(-.75, .75); P_.append((P_[-1][0]+math.sin(b)*L/n, P_[-1][1]-math.cos(b)*L/n))
    vs = []
    for i, (p, q) in enumerate(P_): w = .024*math.sin(math.pi*min(1, (i+.35)/(n+.35)))+.002; vs += [(p-w, yf(p, q)-.016, q), (p+w, yf(p, q)-.016, q)]
    mb.add(vs, [(2*i+2, 2*i+3, 2*i+1, 2*i) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [(.40, .30, .20)]*len(vs), smooth=False)


def castle_arch_great(R):
    """Grande arco: luce 6 m, colmo interno 7 m, muro di 2,4 m largo 15; piede a -1,2 per il pendio."""
    mb = MB(); hy = _AR_TH/2-.02; hb = hy+.20; sd = 11; X0, XS, X1 = -7., 4.25, 8.; r_ = _AR_R+.36; g = L3(.33, .65, 1.4)
    def seg(a, b): n = max(1, round((b-a)/g)); return [lerp(a, b, i/n) for i in range(n+1)]
    none = lambda x, z: 0.
    gash = lambda x, z: .34*max(0, min(1, 1.5*(1-math.hypot((x-7.35)/1.15, (z-8.5)/1.75)+.35*n3((x*1.3, z*1.3, 2), 1.))))     # paramento caduto in alto a destra
    eL = lambda x, z: (.24+.50*n3((1, z*.9, 4), 1.2))*max(0, 1-(x-X0)/1.) if x < X0+1 else 0.
    eR = lambda x, z: (-.24+.45*n3((2, z*.9, 5), 1.2))*max(0, 1-(X1-x)/1.) if x > X1-1 else 0.
    na, nb, nh = L3(12, 6, 3), L3(14, 7, 4), L3(24, 13, 7)
    with _ar_soft():
        for back in (0, 1):
            sx = -1 if back else 1
            with put(mb, 0, 0, 0, 180 if back else 0):
                T = lambda x: _ar_top(sx*x); H_ = lambda x: _ar_high(sx*x); eg = lambda x, z: sx*(eL(sx*x, z)+eR(sx*x, z)); bt = lambda x, z: gash(sx*x, z); s_ = sd+30*back
                foot = lambda x: _AR_Z0; bow = lambda x: _ar_curve(min(abs(x), r_), .36)
                brk = _ar_curve(r_, .36)
                for a, b, lw in ((X0, -r_, foot), (-r_, r_, bow), (r_, XS+.5, foot)):
                    if back: a, b = -b, -a
                    _ar_face(mb, R, seg(a, b), lw, T, brk, hy, s_, none, na, nb, eg)
                a, b = (XS, X1) if not back else (-X1, -XS); _ar_face(mb, R, seg(a, b), foot, H_, _AR_Z0, hb, s_, bt, 0, nh, eg)
                yA = lambda x, z: _ar_y(x, z, hy, s_, none); yB = lambda x, z: _ar_y(x, z, hb, s_, bt)
                GA = ((-6.1, .9, 1.1, .9), (-6.3, 4.1, .9, .7), (-2.7, 6.9, 1.2, .45), (-4.2, 4.6, .55, 1.3)) if not back else ((-5.6, 3.0, 1.3, .8), (-6.2, 0., .9, .8), (2.4, 7.1, 1.1, .45), (-3.9, 5.9, .8, .7))
                GB = ((5.2, .7, 1.2, .8), (4.4, 4.5, .55, 6.), (4.75, 7.8, .7, 1.2), (7.1, 5.6, 1.1, 1.0), (6.0, 9.2, 1.0, .4)) if not back else ((6.4, 1.6, 1.4, .9), (4.4, 4.5, .55, 6.), (4.9, 6.8, .8, .9), (7.0, 6.1, 1.0, .8))
                for (a, b), top_, y_, G_, vd in (((X0+.25, XS), T, yA, GA, None), ((XS+.02, X1-.2), H_, yB, GB, bt)): a, b = (a, b) if not back else (-b, -a); _ar_courses(mb, R, a, b, top_, y_, [(sx*gx, gz, rx, rz) for gx, gz, rx, rz in G_], 3+back+(4 if vd else 0), vd is None, vd)
                for i, (x, z, l, a_) in enumerate(((-5.2, 5.2, 1.3, .3), (-4.6, 2.6, 1.0, -.4), (2.4, 7.7, .6, .5)) if not back else ((-4.7, 5.6, 1.4, -.3), (-6.4, 2.2, .9, .4))): _ar_crack(mb, sx*x, z, l, yA, i+5+9*back, a_)
                for i, (x, z, l, a_) in enumerate(((6.1, 7.3, 1.7, -.2), (5.3, 5.2, 1.1, .4), (7.1, 3.2, 1.2, .2)) if not back else ((6.9, 6.4, 1.5, .3), (5.2, 4.4, 1.2, -.3))): _ar_crack(mb, sx*x, z, l, yB, i+25+9*back, a_)
                with tint(mb, _AR_STONE):                                                           # corso di ciglio: pietre piatte sotto la zolla, a cavallo del bordo
                    x = X0+.2
                    while x < XS-.2: w = R.uniform(.5, .95)*L3(1, 1.2, 2.2); h = R.uniform(.20, .32); chunk(mb, R, (sx*(x+w/2), yA(sx*(x+w/2), 7)+.20, _ar_top(x+w/2)-.10), (w*1.08, .66, h), False, False); x += w
                    V = random.Random(41+back); z = 6.7                                             # paramento caduto: il nucleo resta a corsi, sassi piatti piu' o meno sporgenti
                    while z < 10.1:
                        h = V.uniform(.24, .38); x = 6.0+V.uniform(0, .3)
                        while x < X1-.1:
                            w = V.uniform(.40, .72)*L3(1, 1, 1.5); c = x+w/2; o_ = V.uniform(-.10, .10)
                            if gash(c, z+h/2) > .04 and z+h/2 < _ar_high(min(c, X1))-.08: chunk(mb, R, (sx*min(c, X1-.1), yB(sx*c, z+h/2)+.02+o_, z+h/2), (w*1.12, .62, h*1.22), False, False)
                            x += w
                        z += h
        for x_, f in ((X0, _ar_top), (X1, _ar_high)):                                               # testate rotte: fondo e pietrame ammorsato
            sg = -1 if x_ < 0 else 1; h_ = hy if sg < 0 else hb; e_ = eL if sg < 0 else eR; n = L3(14, 8, 4); zt = f(x_)
            def end(u, v, h_=h_, e_=e_, x_=x_, zt=zt, sg=sg): z = lerp(_AR_Z0, zt, v); y = lerp(-h_, h_, u); return Vector((x_+e_(x_, z)-sg*.10*math.sin(math.pi*u), y, z))
            with tint(mb, _AR_STONE):
                sheet(mb, end, L3(5, 3, 2), n, PLASTER, .72, flip=sg < 0)
                rows = round((zt-_AR_Z0)/L3(.42, .52, 1.)); per = L3(4, 2, 2); hh = (zt-_AR_Z0)/rows
                for i in range(rows):
                    for j in range(per):
                        z = _AR_Z0+(i+.5)*hh; wd = 2*h_/per; y = -h_+(j+.5+(.22 if i % 2 else -.22))*wd; chunk(mb, R, (x_+e_(x_, z)-sg*(.05+R.uniform(-.09, .09)), max(-h_+.24, min(h_-.24, y)), z), (R.uniform(.42, .54), wd*1.2, hh*1.25), False, False)
        sheet(mb, lambda u, v: (lambda x: Vector((x+eL(x, _ar_top(x)), lerp(-hy, hy, v), _ar_top(x)-.02)))(lerp(X0, XS+.5, u)), L3(24, 14, 9), 1, PLASTER, (.62, .52, .36))      # letto sotto la terra
        P_ = [p[0] for p in _AR_HIGH]; Q = [x for a, b in zip(P_, P_[1:]) for x in ((a, (a+b)/2) if C.lod < 2 else (a,))]+[X1]
        vs = [Vector((x+eR(x, _ar_high(x)), y, _ar_high(x)-.02)) for x in Q for y in (-hb, hb)]; mb.add(vs, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(Q)-1)], [uv(PLASTER, tri_wave(p.x/2), tri_wave(p.y/2)) for p in vs], [(.80, .68, .48)]*len(vs), smooth=False)
        with tint(mb, _AR_STONE):
            sheet(mb, lambda u, v: Vector((XS, lerp(-hb, hb, u), lerp(_AR_Z0, _ar_high(XS), v))), 1, 4, PLASTER, .8, flip=True)
            for z in [_AR_Z0+.2+L3(.52, .70, .95)*i for i in range(21)]:                                         # catena d'angolo dove il muro alto risalta su quello dell'arco
                if z > 9.45: break
                if z > 7.9: [chunk(mb, R, (XS+.16+R.uniform(-.12, .10), y, z), (.62, .72, .58), False, False) for y in (-.62, 0, .62)]
                for y in (-1, 1): w = R.uniform(.38, .62); chunk(mb, R, (XS+w/2-.05, y*(hb-.13), z), (w, .46, L3(.54, .73, 1.)), False, False)
            x = XS+.1                                                                              # cresta alta: corsi smossi, sassi grossi sui bordi e piu' piccoli nel mezzo
            while x < X1-.15:
                w = R.uniform(.42, .70)*L3(1, 1.1, 1.5)
                for y in L3((-1, -.4, .35, 1), (-1, 0, 1), (-.8, .8)): s = R.uniform(.24, .46); chunk(mb, R, (min(X1-.3, x+w/2)+R.uniform(-.1, .1), y*(hb-.22), _ar_high(min(X1-.3, x+w/2))+R.uniform(-.06, .12)), (w*1.15, .74, s), abs(y) < .9 and R.random() < .5, False)
                x += w
        with tint(mb, _AR_PALE): _ar_ring(mb, R)
        for x, y, s in ((-6.3, -1.45, .95), (-5.5, -1.40, .6), (5.4, -1.62, .8), (7.4, -1.65, 1.05), (-6.0, 1.5, .8), (4.9, 1.65, .7), (7.0, 1.7, 1.0)):      # massi caduti, addossati e affondati
            with tint(mb, _AR_STONE): chunk(mb, R, (x, y, -.22), (s*1.25, s, s*1.15), False, C.lod == 0)
    for back in (0, 1):
        sx = -1 if back else 1; h_ = lambda x: hy
        with put(mb, 0, 0, 0, 180 if back else 0):
            a, b = (X0+.02, XS+.05) if not back else (-XS-.05, -X0-.02); _ar_sod(mb, R, a, b, lambda x: _ar_top(sx*x)-.01, -hy-.02, .02, .11, .10, L3(17, 10, 8), (.10, .28), .8)
            for a, b, z in ((4.7, 5.6, 9.75), (6.45, 7.3, 10.0)): a, b = (a, b) if not back else (-b, -a); _ar_sod(mb, R, a, b, lambda x: _ar_high(sx*x)+.11, -hb+.10, .02, .08, .08, 18, (.10, .26), .8)
            IV = ((-4.5, .75, 6.4, 7, 0), (-5.1, .5, 2.6, 4, 1), (4.0, .55, 6.6, 6, 2), (3.45, 1.0, 2.0, 7, 3), (5.9, .5, 2.3, 4, 4)) if not back else ((-4.3, .8, 5.0, 7, 5), (4.0, .6, 6.2, 7, 6), (2.9, .9, 1.3, 5, 7))
            for x, w, l, k, q in IV:
                hi_ = x > XS; z = (_ar_high(x) if hi_ else _ar_top(x)); y = -(hb if hi_ else hy)-.12
                with _ar_leaves(): [falls(mb, R, sx*x+.12*i, z+.02, w*(1-.35*i), l, k, y=y-.03*i, s=L3(.18, .21, .25), seed=300+q*17+i*5, dens=L3(.95, .45, .19), cols=('#86A84E', '#9DBC5C', '#729444', '#AFC76C', '#C6BC62')) for i in range(2 if l > 4 else 1)]
    B = [((X0, -hy, _AR_Z0), (-6., hy, 5.0)), ((-6., -hy, _AR_Z0), (-5., hy, 5.7)), ((-5., -hy, _AR_Z0), (-4., hy, 6.5)), ((-4., -hy-.1, _AR_Z0), (-_AR_R, hy+.1, 7.2)), ((_AR_R, -hy-.1, _AR_Z0), (XS, hy+.1, 8.15)), ((XS, -hb, _AR_Z0), (6.3, hb, 9.5)), ((6.3, -hb, _AR_Z0), (7.4, hb, 9.95)), ((7.4, -hb, _AR_Z0), (X1, hb, 9.4))]
    for i in range(10): a, b = -3+.6*i, -2.4+.6*i; B.append(((a, -hy-.1, _ar_curve(max(abs(a), abs(b))-.2)), (b, hy+.1, _ar_top((a+b)/2))))
    for x, y, s in ((-6.3, -1.45, .95), (7.4, -1.65, 1.05), (7.0, 1.7, 1.0)): B.append(((x-s*.5, min(y-s*.4, y+s*.4), -.7), (x+s*.5, max(y-s*.4, y+s*.4), .22)))
    return mb, B


LATE["castle_arch_great"] = castle_arch_great
BARE.add("castle_arch_great")                                                                    # il terreno e' in pendenza: ciuffi a quota zero resterebbero in aria
