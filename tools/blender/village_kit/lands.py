# ---------- edifici delle altre terre (tavola 4): palude, foresta, montagna, costa
def hang_fish(mb, R, x, y, z, L=.42, col='#9FB2B8'):
    with put(mb, x, y, z-L, R.uniform(0, 180)), tint(mb, col): lathe(mb, [(0, 0, .8), (.05, .06, 1), (.075, L*.5, 1), (.04, L*.85, .9), (.015, L*.92, .8)], PLASTER, n=L3(8, 6, 4)); mb.add([(0, 0, L*.88), (-.08, 0, L*1.08), (.08, 0, L*1.08)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [.9]*3, smooth=False)
def fish_sign(mb, R, col='#A8764C'):
    """Insegna a forma di pesce, senza scritte, nel piano XZ."""
    n = L3(16, 10, 8); p = [(.36*math.cos(2*math.pi*i/n), .17*math.sin(2*math.pi*i/n)) for i in range(n)]
    with tint(mb, col):
        for y, fl in ((-.03, 0), (.03, 1)): mb.add([(x, y, z) for x, z in p], [tuple(range(n))[::-1] if fl else tuple(range(n))], [uv(W_PAINT[1], .5+x, .5+z) for x, z in p], [1.]*n, smooth=False); q = [(.30, y, 0), (.52, y, -.17), (.52, y, .17)]; mb.add(q, [(2, 1, 0) if fl else (0, 1, 2)], [uv(W_PAINT[1], .5, .5)]*3, [.9]*3, smooth=False)
        mb.add([(x, y, z) for x, z in p for y in (-.03, .03)], [(2*i, 2*i+1, 2*((i+1) % n)+1, 2*((i+1) % n)) for i in range(n)], [uv(W_PAINT[1], .5, .5)]*(2*n), [.6]*(2*n), smooth=False)
def deck_ring(mb, R, ri, ro, z, skip=None):
    n = L3(30, 20, 13)
    for i in range(n):
        a = 360*(i+.5)/n
        if skip and skip[0] < a < skip[1]: continue
        with on_drum(mb, (ro+ri)/2, a, z): plank(mb, R, (0, 0, 0), (2*math.pi*ro/n*.94, ro-ri, .08), long=1)
def rail_ring(mb, R, r, z, m=14, skip=None, h=.92):
    for i in range(m):
        a0, a1 = 360*i/m, 360*(i+1)/m; p, q = [Vector((math.cos(math.radians(a))*r, math.sin(math.radians(a))*r, z)) for a in (a0, a1)]
        log(mb, R, p-Vector((0, 0, .1)), p+Vector((0, 0, h+.08)), .055, wob=.1, seg=2)
        if skip and a0 >= skip[0]-1 and a1 <= skip[1]+1: continue
        for k in (.5, 1): log(mb, R, p+Vector((0, 0, h*k)), q+Vector((0, 0, h*k)), .045, wob=.1, seg=1, ends=(0, 0))
def stilt_hut(R):
    mb = MB(); F, a = 2.3, 1.55; gr = '#6E9468'; D = 2.25
    for x in (-1.9, 0, 1.9):
        for y in (-1.9, 0, 1.9):
            if x or y: q = Vector((x+R.uniform(-.2, .2), y+R.uniform(-.2, .2), -.9)); m = Vector((x+R.uniform(-.12, .12), y+R.uniform(-.12, .12), 1.0)); log(mb, R, q, m, .13, .12, wob=.2, ends=(0, 0)); log(mb, R, m, (x, y, F), .12, .11, wob=.2, ends=(0, 0))
    for y in (-1.9, 0, 1.9): log(mb, R, (-D-.1, y, F-.02), (D+.1, y, F-.02), .11, wob=.1)
    deck(mb, R, -D, D, -D, D, F+.12); z = F+.16; H = 1.9
    for q, (x, y, rz, L) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz):
            with tint(mb, '#D8B676'):
                n = L3(34, 18, 7); [log(mb, R, (L*(i+.5)/n, -.02, z), (L*(i+.5)/n, -.02, z+H), L/n*.55, wob=.05, seg=1, ends=(0, 0)) for i in range(n) if not (q == 0 and 1.75 < L*(i+.5)/n < 2.65)]
                quad(mb, [(0, .02, z), (L, .02, z), (L, .02, z+H), (0, .02, z+H)], PLASTER, .55)
            with tint(mb, gr):
                for x_ in (0, 1.0, L-1.0 if q == 0 else L-1.0, L): beam(mb, R, (x_, z), (x_, z+H), .17, .18)
                for zz in (z+.08, z+.85, z+H-.05): beam(mb, R, (0, zz), (L, zz), .13, .15) if q or zz != z+.85 else beam(mb, R, (0, zz), (1.7, zz), .13, .15)
            if q == 0:
                with put(mb, 2.2, -.03, z): door(mb, R, .82, 1.65, arch=False, col='#A8794C', step=False)
            with put(mb, .5 if q == 0 else L/2, -.06, z+.95): win(mb, R, .5, .55, frame=gr, lit=True)
    zr = z+H-.15
    def lean(f): return lambda u, v: f(u, v)+Vector((.55*v**2, 0, 0))
    with tint(mb, '#F0D08A', False): roof_face(mb, R, lean(cone_f(2.65, .12, zr, 5.3, lambda v: .45*(1-v)**2.6+.55*(1-v)**1.05)), 'thatch', curved=3, T=.2)
    with put(mb, .55, 0, zr+5.0):
        log(mb, R, (0, 0, 0), (.05, 0, .35), .15, .12, wob=.1)
        for i in range(L3(40, 16, 6)): blade(mb, R, (R.gauss(.05, .05), R.gauss(0, .05), .25), R.uniform(.35, .65), .05*L3(1, 1.8, 3), R.uniform(.3, .8), R.uniform(0, 6.28), 1, .8)
    with put(mb, .62, -a-.05, 0):                                                                # tettuccio sulla porta
        for sg in (-1, 1): log(mb, R, (sg*.75, -.62, F+.1), (sg*.75, -.62, z+1.75), .06, wob=.15)
        with tint(mb, gr):
            for sg in (-1, 1): log(mb, R, (sg*1.12, -1.22, z+1.40), (-sg*.12, -1.22, z+2.42), .07, wob=.1)
        with tint(mb, '#F0D08A', False), put(mb, 0, 0, 0, 90): gable_roof(mb, R, -1.16, .5, 1.05, z+1.50, z+2.30, 'thatch', T=.14, ridge=False)
    ladder(mb, R, (-.55, -D-.75, -.4), (-.55, -D-.02, F+.75), .55); lantern(mb, R, 1.55, -a-.35, z+1.55)
    for i in range(6): 
        with put(mb, 1.25, -D-1.0-.42*i, .28, R.uniform(-4, 4)): plank(mb, R, (0, 0, 0), (1.15, .38, .06))
    for x in (.8, 1.7):
        for y in (-3.2, -5.2): log(mb, R, (x, y, -.9), (x, y, .55), .07, wob=.2)
    log(mb, R, (D-.1, -D+.3, F), (D+.5, -D-.3, F+2.6), .03, .015, wob=.1); log(mb, R, (D-.2, -D+.5, F), (D+.7, -D+.2, F+2.3), .03, .015, wob=.1)
    for x, c in ((-1.9, '#C9573E'), (2.0, '#8FB0B8')):
        cord(mb, [Vector((x, -D-.02, F+.10)), Vector((x, -D-.13, F+.04)), Vector((x+.01, -D-.13, F-.12)), Vector((x, -D-.12, F-.24))], .014)   # galleggianti da rete appesi al bordo del piano
        with put(mb, x, -D-.12, F-.55):
            with tint(mb, c): lathe(mb, [(0, 0, .8), (.075, .03, .9), (.095, .10, 1), (.095, .22, 1), (.07, .29, .95), (0, .32, .9)], PLASTER, n=L3(12, 8, 5))
            with tint(mb, '#D8C49A'): lathe(mb, [(.099, .135, .9), (.102, .15, 1), (.102, .18, 1), (.099, .195, .9)], PLASTER, n=L3(12, 8, 5))
    merge(mb, pot(R, 1.1, True), -.1, -a-.35, F+.16); merge(mb, basket(R, .24, .2), -1.2, -a-.35, F+.16)
    pts = [(math.cos(t)*rr_, math.sin(t)*rr_) for t, rr_ in ((R.uniform(-.4, 3.6), R.uniform(2.6, 3.8)) for _ in range(26))]
    for x, y in pts:                                                                              # canne e tife
        for _ in range(L3(10, 4, 2)): blade(mb, R, (x+R.gauss(0, .15), y+R.gauss(0, .15), -.1), R.uniform(.8, 1.7), .045*L3(1, 1.8, 3), R.uniform(.05, .25), R.uniform(0, 6.28), R.choice((0, 2, 1)), .6)
        if C.lod < 2 and R.random() < .6: h = R.uniform(1.2, 1.8); log(mb, R, (x, y, 0), (x+.05, y, h), .012, seg=1, ends=(0, 0)); 
        if C.lod < 2 and R.random() < .6:
            with put(mb, x+.05, y, 1.4), tint(mb, '#7A4A2E'): lathe(mb, [(0, 0, .8), (.04, .02, 1), (.04, .24, 1), (0, .27, .9)], PLASTER, n=6)
    return mb, [((-D, -D, F-.05), (D, D, F+.16)), ((-a, -a, F), (a, a, F+3.4))]+[((x-.14, y-.14, -.6), (x+.14, y+.14, F)) for x in (-1.9, 0, 1.9) for y in (-1.9, 0, 1.9) if x or y]+[((.65, -5.5, -.3), (1.85, -D-.8, .31))]
def hull(mb, R, L, B, k, g, col, strakes=7, inner=False):
    """Scafo: k(t) quota della chiglia, g(t) del bordo, B(t) mezza larghezza; t da -1 (prua) a 1."""
    def f(u, v): t = 2*u-1; a = math.pi*(1+v); c, s_ = math.cos(a), math.sin(a); return Vector((L*t, B(t)*(1 if c > 0 else -1)*abs(c)**.75, g(t)+(g(t)-k(t))*(-1)*abs(s_)**.85))
    nu, nv = L3(26, 16, 9), L3(18, 12, 8)
    with tint(mb, col):
        sheet(mb, f, nu, nv, W_PAINT[1], lambda u, v: .62+.38*abs(2*v-1), lambda u, v: (tri_wave(v*5), tri_wave(u*4)), flip=True)
        if inner: sheet(mb, lambda u, v: f(u, v)*1.0+Vector((0, 0, .03)), nu, nv, W_PAINT[2], .5, lambda u, v: (tri_wave(v*5), tri_wave(u*4)), flip=False)
        for q in range(strakes+1):
            v = q/strakes
            if .42 < v < .58: continue
            n = L3(14, 9, 5); pts = [f(lerp(.02, .98, i/n), v) for i in range(n+1)]; r_ = .035 if 0 < q < strakes else .09
            for i in range(n): log(mb, R, pts[i]*1.0, pts[i+1]*1.0, r_*L/4, wob=.08, seg=1, ends=(0, 0), flat=.8) if C.lod < 2 or q in (0, strakes) else None
        n = L3(18, 11, 7); pts = [f(i/n, .5)-Vector((0, 0, .03)) for i in range(n+1)]; [log(mb, R, p, q, .10*L/4, wob=.06, seg=1, ends=(0, 0)) for p, q in zip(pts, pts[1:])]
    return f
def boat_shop(R):
    mb = MB(); L = 4.4; dk = TAR
    f = tar_hull(mb, R, L, lambda t: 2.0*(max(0, 1-abs(t)**2.6))**.62+.06, lambda t: .45+(3.6 if t < 0 else 2.3)*abs(t)**3.4, lambda t: 2.95+(1.75 if t < 0 else .95)*abs(t)**2.1)
    tarp(mb, R, f, None, .85, patches=((.28, .34, .09, .22, '#A89680'), (.74, .30, .07, .18, '#B7A58C')))
    x0, x1, yf, yb, H = -1.35, 2.15, -2.40, -.6, 2.72                                             # fronte della bottega nello scafo
    for x, y, rz, w in ((x0, yf, 0, x1-x0), (x1, yf, 90, yb-yf), (x0, yb, -90, yb-yf)):
        with put(mb, x, y, 0, rz):
            plank_wall(mb, R, w, H+.35, -.3, '#D6D8D0', step=.26)
            with tint(mb, '#6E5A48'): beam(mb, R, (-.05, H), (w+.05, H), .2, .2); beam(mb, R, (0, -.3), (0, H), .18, .18); beam(mb, R, (w, -.3), (w, H), .18, .18)
    roof_face(mb, R, lambda u, v: Vector((lerp(x0-.2, x1+.2, u), lerp(yf-.45, yb-.6, v), H+.02+.42*v)), 'shingle', '#7E7A56', su=.4, sv=.34, T=.06)
    with put(mb, .35, yf-.02, .05): door(mb, R, .95, 1.95, arch=False, col='#5F6E72')
    for x in (-.62, 1.45):
        with put(mb, x, yf-.05, 1.0): win(mb, R, .7, .72, lit=True, shutters=None)
    for x in (-2.7, 3.0):
        for y in (-1.55, 1.55): log(mb, R, (x, y*1.15, -.4), (x, y*.98, 3.05), .13, .11, wob=.18)
    for x in (-3.0, -1.8, 1.0, 2.6): log(mb, R, (x, -.9, .25+.12*abs(x)), (x, .9, .25+.12*abs(x)), .16, wob=.15); log(mb, R, (x, -.55, -.2), (x, -.55, .3+.1*abs(x)), .14, wob=.12, seg=2); log(mb, R, (x, .55, -.2), (x, .55, .3+.1*abs(x)), .14, wob=.12, seg=2)
    with put(mb, 2.7, .3, 3.2): 
        with tint(mb, '#B5583E'): drum_stones(mb, R, .22, 0, 1.55, .05, row=(.12, .14), wd=(.22, .28)); drum(mb, R, .22, 0, 1.55, n=8)
        lathe(mb, [(.32, 1.62, .8), (.30, 1.72, 1), (0, 1.95, 1)], TERRA, n=8)
    with put(mb, -4.6, -1.5, 0):                                                                  # rete stesa e galleggianti
        for x in (-.95, .95): log(mb, R, (x, 0, -.4), (x, 0, 2.3), .07, wob=.18)
        log(mb, R, (-1.15, 0, 2.2), (1.15, 0, 2.2), .05, wob=.1); nx, nz = L3(11, 7, 4), L3(8, 5, 3)
        g = lambda u, v: Vector((lerp(-.8, .8, u), .12*math.sin(u*5), 2.16-(1.45-.75*(2*u-1)**2)*v-.18*math.sin(math.pi*u)*(1-v)*0))
        with tint(mb, '#C9AE7E'):
            for i in range(nx+1): pts = [g(i/nx, j/3) for j in range(4)]; [log(mb, R, p, q, .012*L3(1, 1.6, 2.6), wob=0, seg=1, ends=(0, 0)) for p, q in zip(pts, pts[1:])]
            for j in range(1, nz+1): pts = [g(i/5, j/nz) for i in range(6)]; [log(mb, R, p, q, .012*L3(1, 1.6, 2.6), wob=0, seg=1, ends=(0, 0)) for p, q in zip(pts, pts[1:])]
        for x, z, c in ((-.95, 1.35, '#C9573E'), (.2, .62, '#C9573E'), (.95, 1.3, '#8FB0B8')):
            with put(mb, x, -.12, z), tint(mb, c): lathe(mb, [(0, 0, .8), (.10, .07, 1), (.10, .27, 1), (0, .34, .9)], PLASTER, n=L3(12, 8, 5))
    with put(mb, 3.2, -3.35, .05, 8): hull(mb, R, 1.55, lambda t: .42*(max(0, 1-abs(t)**2.4))**.7+.02, lambda t: .05+.28*abs(t)**3, lambda t: .48+.22*abs(t)**2, '#6E5644', 5, True); [plank(mb, R, (x, 0, .42), (.2, .72, .04), long=1) for x in (-.6, .1, .7)]
    log(mb, R, (2.3, -2.25, 0), (2.45, -2.0, 1.95), .03, wob=.1); log(mb, R, (2.6, -2.3, 0), (2.6, -2.0, 1.8), .03, wob=.1); lantern(mb, R, -.15, yf-.25, 2.15); merge(mb, basket(R, .3, .26), -1.0, yf-.5); merge(mb, basket(R, .26, .2), 1.5, yf-.45)
    with put(mb, -2.4, -2.1, 0): barrel(mb, R, .3, .72)
    return mb, [((x0-.1, yf-.05, -.4), (x1+.1, yb, 3.)), ((-2.6, -1.9, 1.3), (2.8, 1.9, 3.7)), ((-1.6, -1.1, -.2), (1.6, 1.1, 1.3)), ((-4.0, -1., 2.7), (4.0, 1., 4.0)), ((1.6, -3.8, 0), (4.8, -2.9, .6))]+[((x-.18, y-.18, -.4), (x+.18, y+.18, 3.)) for x in (-2.7, 3.0) for y in (-1.7, 1.7)]
_LH_RED, _LH_BEAM, _LH_END = '#CC5E36', '#C4603A', (1., .80, .62)
_LH_SQ = [(1, -.72), (1, .72), (.72, 1), (-.72, 1), (-1, .72), (-1, -.72), (-.72, -1), (.72, -1)]        # squadrato all'ascia: quattro facce e spigoli tolti
def _lh_S(k): return random.Random("casa bassa %s" % k)                                               # ogni pezzo ha il suo sorteggio: nei tre livelli esce uguale
def _lh_log(mb, k, p0, p1, r0, r1=None, col=_LH_RED, n=(12, 8, 5), step=(.45, .8, 2.2), ends=(1, 1), out=None, core=None, sec=None, wob=.05, cut=None, mid=None, tex=None, seam=0., e=1.):
    """Tronco tondo (o di sezione sec) uguale nei tre livelli: stesse gobbe, tinta e vena, solo meno lati.
    out = verso l'esterno: con core = (da, a) fra quelle distanze si fanno solo le facce viste da fuori; seam scurisce sopra e sotto, dove i tronchi si toccano;
    cut(z) = (a, b): le teste seguono la falda; mid = freccia a meta'; ends: 1 testa segata, 2 legno liscio."""
    q = _lh_S(k); p0, p1 = Vector(p0), Vector(p1); ax = p1-p0; L = ax.length; ax.normalize(); sx = Vector(out) if out else ax.cross(Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, 1, 0))); sx = (sx-ax*sx.dot(ax)).normalized(); sy = ax.cross(sx)
    if sec is _LH_SQ and C.lod == 2: sec = [(.93, -.93), (.93, .93), (-.93, .93), (-.93, -.93)]
    N = len(sec) if sec else n[C.lod]; r1 = r1 or r0*q.uniform(.90, 1.); sd = q.uniform(0, 90); r = q.choice(tex or W_PAINT); tl = max(1, math.ceil(L/2.2)); u0 = q.uniform(0, max(0, 1-L/2.2)); tone = q.uniform(.80, 1.04)*e; w_ = q.uniform(-.05, .09); spin = q.uniform(0, 6.28); er = q.choice(ENDS)
    c0 = [a*b*tone for a, b in zip(hx(col, .8, 1.), (1, 1+w_, 1+w_))]; fat = 1 if sec else 1/math.cos(math.pi/N)**.5
    A = sec or [(math.cos(2*math.pi*i/N), math.sin(2*math.pi*i/N)) for i in range(N)]; per = [0.]; [per.append(per[-1]+math.dist(A[i], A[(i+1) % N])*r0/.52) for i in range(N)]
    D = sorted({0., L, *[L*i/tl for i in range(tl)], *(c for c in core or () if .001 < c < L-.001)}); D = [a+(b-a)*i/m for a, b in zip(D, D[1:]) for m in (max(1, round((b-a)/step[C.lod])),) for i in range(m)]+[L]
    vs, us, cs = [], [], []
    for d in D:
        t = d/L; c = p0+ax*d+(sx*n3((d*.8, sd, 0), 1.)+sy*n3((d*.8, sd, 7), 1.)*(.4 if seam else 1))*r0*wob*3*(1 if .02 < t < .98 or not sec else 0)+(Vector(mid)*4*t*(1-t) if mid else Vector())
        for i in range(N+1):
            x, y = A[i % N]; g = lerp(r0, r1, t)*fat*(1+wob*1.6*n3((x*1.3+sd, y*1.3, d*1.1), 1.)); p = c+(sx*x+sy*y)*g
            if cut and d in (0., L): z = p.z; p = p+ax*((cut(z)[d > 0]-p.dot(ax)))
            v = tri_wave(per[i]+sd) if sec else .06+.88*tri_wave(2*i/N+.5); g_ = 1-seam*abs(y)**3+.16*n3((d*.7, x+sd, y), 1.)
            vs.append(p); us.append(uv(r, tri_wave(d/L*tl) if tl > 1 else u0+d/2.2, v)); cs.append(tuple(min(1., z*g_) for z in c0))
    m = N+1; F = []
    for j in range(len(D)-1):
        half = core and core[0]-1e-6 <= (D[j]+D[j+1])/2 <= core[1]+1e-6; F += [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for i in range(N) if not half or math.cos(2*math.pi*(i+.5)/N) > .1]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, smooth=not sec)
    for s_, on in enumerate(ends):
        if not on: continue
        G = vs[s_*(len(D)-1)*m:][:N]; w = ax*(1 if s_ else -1); ctr = sum(G, Vector())/N; B = [ctr+(p-ctr)*.90+w*r0*.10 for p in G] if C.lod == 0 and r0 > .06 and on == 1 else G; f = lambda I: tuple(I) if s_ else tuple(I[::-1])
        if B is not G: mb.add(G+B, [f((i, (i+1) % N, N+(i+1) % N, N+i)) for i in range(N)], [uv(r, .3+.02*i, .5) for i in range(2*N)], [tuple(.80*z for z in c0)]*N+[tuple(.95*z for z in c0)]*N)
        if on == 2: mb.add(B, [f(range(N))], [uv(r, .3+.12*(p-ctr).dot(sx)/r0, .5+.35*(p-ctr).dot(sy)/r0) for p in B], [tuple(.92*z for z in c0)]*N, smooth=False)
        elif C.lod == 2 or r0 < .09: mb.add(B, [f(range(N))], [uv(er, .5+.09*math.cos(2*math.pi*i/N), .82+.07*math.sin(2*math.pi*i/N)) for i in range(N)], [tuple(.90*z*tone for z in _LH_END)]*N, smooth=False)   # da lontano solo alburno chiaro
        else:                                                                                      # testa segata: alburno chiaro con gli anelli, durame stretto in mezzo
            I = [ctr+(p-ctr)*.17+w*r0*(.12 if C.lod == 0 else .02) for p in G]; U = lambda k: [uv(er, .5+k*math.cos(spin+2*math.pi*i/N), .5+k*math.sin(spin+2*math.pi*i/N)) for i in range(N)]
            mb.add(B+I, [f((i, (i+1) % N, N+(i+1) % N, N+i)) for i in range(N)]+[f(range(N, 2*N))], U(.405)+U(.265), [tuple(z*tone for z in _LH_END)]*(2*N), smooth=False)
    mb.t = o
def _lh_chink(mb, k, p0, p1, out, h=.042):
    """Calfataggio fra due tronchi: cordone di stoppa e muschio che riempie la fessura fino quasi a filo."""
    p0, p1, out = Vector(p0), Vector(p1), Vector(out); L = (p1-p0).length
    if L < .15: return
    sd = _lh_S(k).uniform(0, 90); m = max(1, math.ceil(L/L3(.30, .60, 1.9))); ax = (p1-p0)/L; up = Vector((0, 0, 1)); a, b = hx('#6E4A2C', .8, 1.), hx('#5C6430', .8, 1.); vs, us, cs = [], [], []; r = S_PAINT[3]
    for i in range(m+1):
        d = L*i/m; g = min(1, max(0, .42+1.7*n3((d*.8, sd, 0), 1.))); w = h*(1+.7*n3((d*1.3, sd, 4), 1.)); p = p0+ax*d; l = .80+.35*n3((d*2.1, sd, 9), 1.); c = tuple(lerp(x, y, g)*l for x, y in zip(a, b))
        for s_, o_, e in (((-1, -.045, .60), (0, .012*g, 1.), (1, -.045, .78)) if C.lod < 2 else ((-1, -.02, .80), (1, -.02, .86))): vs.append(p+up*w*s_+out*o_); us.append(uv(r, tri_wave(d/.8), .5+.3*s_)); cs.append(tuple(e*q for q in c))
    e = L3(3, 3, 2); F = [(e*i+j, e*i+e+j, e*i+e+1+j, e*i+1+j) for i in range(m) for j in range(e-1)]; F = F if ax.cross(up).dot(out) > 0 else [f[::-1] for f in F]; o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs); mb.t = o
def _lh_window(mb, k, w=.75, h=.65, sw=.33):
    """Finestra incassata nello spessore dei tronchi: vetro in fondo, spallette profonde, architrave, davanzale su due mensole, imposte sui cardini. y = 0 e' l'asse della parete."""
    R = _lh_S(k); o, mb.t = getattr(mb, 't', None), hx('#F2AE4C'); P_ = [(-w/2, -.05, 0), (w/2, -.05, 0), (w/2, -.05, h), (-w/2, -.05, h), (.05*w, -.05, h*.42)]
    mb.add(P_, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5), (.6, .5))], [.50, .58, .50, .42, 1.], smooth=False); mb.t = o
    with tint(mb, '#A9502F'):
        for sg in (-1, 1): plank(mb, R, (sg*(w/2+.04), -.13, h/2), (.10, .24, h+.02), long=2); (plank(mb, R, (sg*w*.36, -.215, -.135), (.08, .10, .11), long=2, bev=.02) if C.lod < 2 else None)
        plank(mb, R, (0, -.155, h+.045), (w+.40, .27, .11), bev=.018); plank(mb, R, (0, -.175, -.045), (w+.36, .33, .08), bev=.018)
        plank(mb, R, (0, -.095, h/2), (.045, .05, h), long=2, bev=.006); plank(mb, R, (0, -.095, h*.56), (w, .045, .042), bev=.006)
    for sg in (-1, 1):
        with put(mb, sg*(w/2+.10), -.235, .0, -sg*13): teal_leaf(mb, _lh_S(f"{k} imposta {sg}"), 0 if sg > 0 else -sw, sw, h+.02, -sg)
def _lh_herbs(mb, k, x, y, z, s=1.):
    """Mazzo d'erbe a testa in giu': legatura, foglie scure in fuori e chiare in punta."""
    q = _lh_S(k); m = L3(84, 32, 8); wm = L3(1., 1.3, 2.); col = q.choice(((.36, .56, .30), (.48, .56, .26), (.34, .50, .38))); o = getattr(mb, 't', None); mb.t = None; h = (.46+q.uniform(-.06, .08))*s
    for i in range(84):
        t = ((i*31) % 84+.5)/84; a = i*2.4+q.uniform(-.3, .3); rr = (.02+.10*math.sin(min(1, t*1.2)*math.pi*.62))*s; L = q.uniform(.08, .13)*s; r = BLADES[q.choice((0, 2, 2, 1))]; l = q.uniform(.55, 1.)
        if i >= m: continue
        p = Vector((x+rr*math.cos(a), y+rr*.8*math.sin(a), z-.04-h*t)); d = Vector((math.cos(a)*.45, math.sin(a)*.4, -1)).normalized()*L*wm**.5; w = Vector((-math.sin(a), math.cos(a), 0))*L3(.016, .021, .021)*s*wm**1.5
        mb.add([p, p+d*.5+w, p+d, p+d*.5-w], [(0, 1, 2, 3)], [uv(r, .5, .05), uv(r, 1, .4), uv(r, .5, .95), uv(r, 0, .4)], [tuple(l*c*g for c in col) for g in (.5, .9, 1.1, .9)], mat=1)
    mb.t = o; _lh_log(mb, f"{k} gambi", (x, y, z+.07), (x, y, z-.05), .011*s, .020*s, '#7C8A48', (6, 4, 3), ends=(0, 0), wob=.1)
def _lh_chimney(mb, x, y, z0, z1, r=.52, r1=.43):
    """Camino tondo di sassi grossi: parte appena sotto la falda, si stringe e chiude con una lastra su quattro sassi."""
    R = _lh_S("camino"); h = z1-z0
    with put(mb, x, y, z0):
        with tint(mb, L3('#A08C74', '#A08C74', '#B4A694')): drum(mb, R, r, 0, h+.1, r1, n=L3(10, 8, 7), foot=.7)
        with tint(mb, '#C4B6A6'):
            drum_stones(mb, R, r, 0, h, .08, row=(.31, .42), wd=(.46, .70), r1=r1); drum_stones(mb, R, r1+.08, h, h+.15, .09, row=(.15, .15), wd=(.36, .50))
            o = mb.M.copy(); mb.M = o @ Matrix.Translation((.02, 0, h+.15)) @ Matrix.Rotation(.05, 4, 'X')
            lathe(mb, [(0, .0, .35), (r1*.62, .0, .35), (r1*.62, .13, .45), (r1*1.22, .13, .55), (r1*1.30, .17, .95), (r1*1.22, .23, 1.), (0, .27, .95)], S_PAINT[4], n=L3(11, 9, 7), wob=.10, seed=3); mb.M = o
def _lh_stack(mb, k, P_, x0, x1, r, col, n=(14, 8, 5)):
    """Ciocchi accatastati: P_ = (y, z) dei centri, dal muro x0 alla testa x1."""
    q = _lh_S(k)
    for i, (y, z) in enumerate(P_): g = q.uniform(.86, 1.04); d = q.uniform(-.05, .06); _lh_log(mb, f"{k} {i}", (x0, y, z), (x1+math.copysign(d, x1-x0), y, z), r*g, r*g*.97, col, n, (.4, 2, 2), ends=(0, 1), out=(0, 0, 1), core=(0, abs(x1+math.copysign(d, x1-x0)-x0)), wob=.09, e=q.uniform(.85, 1.1))
def loggers_house(R):
    """Casa dei boscaioli: bassa e lunga, tronchi di cedro rosso incastrati e calfatati di muschio, portico di pali squadrati con mensola e saette, comignolo di pietra, tetto curvo d'assi col colmo che risale a corna.
    Tutto e' sorteggiato per nome (_lh_S), mai con R: i tre livelli mostrano gli stessi pezzi nello stesso posto."""
    mb = MB(); X, Y, r = 3.7, 2.0, .165; N = 7; st = r*1.9; H = N*st; dx0, dx1 = -.55, .45; xd = (dx0+dx1)/2; yp = -Y-1.55; yb = yp+.15; zR = H+2.02; Wn = ((-2.2, -1), (2.1, -1), (1.15, 1)); wz, ww, wh = .95, .75, .65   # finestre: x e lato
    f = swoop(X+.85, yp-.35, H+.02, 0, zR, 1.65, .15, .40, .12, .09); g = swoop(X+.85, Y+.75, H-.02, 0, zR, 1.35, .15, .40, .10); roof = lambda q, u=.09: (f(u, 1-q/(yp-.35)) if q < 0 else g(u, 1-q/(Y+.75))).z
    def lim(z):                                                                                    # da dove a dove un tronco del timpano sta sotto la falda
        E_ = []
        for s_, far in ((-1, 2.6), (1, 2.6)):
            a, b = 0., far
            for _ in range(18): c = (a+b)/2; a, b = (c, b) if roof(s_*c)-.07 > z else (a, c)
            E_.append(s_*a)
        return E_
    for k in range(N):                                                                            # pareti lunghe, con i vani di porta e finestre tagliati nei tronchi
        z = r+k*st
        for s_ in (-1, 1):
            cut = sorted([(dx0, dx1)]*(s_ < 0)+[(x-ww/2-.04, x+ww/2+.04) for x, q in Wn if q == s_ and wz < z < wz+wh]); xs = [-X-.42]+[q for c in cut for q in c]+[X+.42]
            for a, b in zip(xs[::2], xs[1::2]):
                e0, e1 = a < -X, b > X; _lh_log(mb, f"fronte {k} {s_} {a:.1f}", (a, s_*Y, z), (b, s_*Y, z), r, r*.97, out=(0, s_, 0), core=(.27*e0, b-a-.27*e1), ends=(e0, e1), wob=.05, seam=.50, e=.88 if k == 0 else 1.)
                if k: _lh_chink(mb, f"stoppa {k} {s_} {a:.1f}", (max(a, -X), s_*(Y+.112), z-st/2), (min(b, X), s_*(Y+.112), z-st/2), (0, s_, 0))
    z = r+N*st; _lh_log(mb, "sopra il fronte", (-X, -Y, z), (X, -Y, z), r, r*.97, out=(0, -1, 0), core=(0, 2*X), ends=(0, 0), wob=.05, seam=.50); _lh_chink(mb, "stoppa alta", (-X, -Y-.112, z-st/2), (X, -Y-.112, z-st/2), (0, -1, 0))   # chiude il fronte fino alla falda: dal portico non si vede il sottotetto
    for k in range(-1, N+5):                                                                        # fianchi e timpani: stesso passo fino al colmo, in alto le teste seguono la falda
        z = r*1.95+k*st
        for sg in (-1, 1):
            a, b = (-Y-.42, Y+(.42 if k < N-1 else .17)) if k < N else lim(z)
            if b-a < .5: continue
            _lh_log(mb, f"fianco {k} {sg}", (sg*X, a, z), (sg*X, b, z), r, r*.97, out=(sg, 0, 0), core=(.27, b-a-.27) if k < N else (0, b-a), ends=(1, 1) if k < N else (0, 0), cut=lim if k >= N else None, wob=.05, seam=.50, e=.86 if k < 1 else 1.)
            if k >= 0: c, d = (-Y, Y) if k < N else lim(z-st/2); _lh_chink(mb, f"stoppa f {k} {sg}", (sg*(X+.112), c, z-st/2), (sg*(X+.112), d, z-st/2), (sg, 0, 0))
    for sg in (-1, 1):                                                                            # arcarecci che portano lo sporto della falda
        for i, y in enumerate((-1.35, 0, 1.15)): z = roof(y)-(.25 if y else .34); _lh_log(mb, f"arcareccio {sg} {i}", (sg*(X+.05), y, z), (sg*(X+.70), y, z+.03), .10, .10, _LH_BEAM, (10, 7, 5), ends=(0, 1), wob=.05)
    with put(mb, xd, -Y-.08, .02): teal_door(mb, _lh_S("porta"), .88, 1.95)
    for sg in (-1, 1): _lh_log(mb, f"stipite {sg}", (xd+sg*.54, -Y-.14, 0), (xd+sg*.54, -Y-.14, 1.96), .095, .09, _LH_BEAM, sec=_LH_SQ, out=(1, 0, 0), ends=(0, 0), wob=.03)
    _lh_log(mb, "architrave", (dx0-.26, -Y-.16, 2.05), (dx1+.26, -Y-.16, 2.05), .115, .11, _LH_BEAM, sec=_LH_SQ, out=(0, -1, 0), wob=.03)
    for i, (x, s_) in enumerate(Wn):
        with put(mb, x, s_*Y, wz, 0 if s_ < 0 else 180): _lh_window(mb, f"finestra {i}")
    PX = (-X-.35, -1.35, 1.35, X+.35)                                                             # portico: palo squadrato su un sasso, mensola, saette verso la trave
    for i, x in enumerate(PX):
        _lh_log(mb, f"sasso {i}", (x, yb, -.4), (x, yb, .09), .27, .23, '#A79C90', (9, 7, 5), (.5, 1, 1), ends=(0, 2), wob=.12, tex=S_PAINT[2:4])
        _lh_log(mb, f"palo {i}", (x, yb, .05), (x, yb, H-.44), .175, .155, _LH_BEAM, sec=_LH_SQ, out=(1, 0, 0), ends=(0, 0), step=(.4, .6, 2), wob=.045)
        _lh_log(mb, f"mensola {i}", (x, yb-.16, H-.325), (x, yb+.16, H-.325), 1., 1., _LH_BEAM, sec=[(.38, -.01), (.38, .045), (.20, .15), (-.20, .15), (-.38, .045), (-.38, -.01)], out=(1, 0, 0), ends=(2, 2 if C.lod < 2 else 0), wob=.0, e=.92)
        for sg in (-1, 1):
            if abs(x+sg*.6) < X+.4: _lh_log(mb, f"saetta {i} {sg}", (x+sg*.10, yb, 1.18), (x+sg*.64, yb, H-.30), .062, .058, _LH_BEAM, sec=_LH_SQ, out=(0, -1, 0), ends=(0, 0), wob=.03, mid=(sg*.03, 0, -.03))
    _lh_log(mb, "trave", (-X-.8, yb, H-.16), (X+.8, yb, H-.16), .175, .165, _LH_BEAM, step=(.5, .8, 2.4), wob=.05)
    for x in (-X-.1, X+.1): _lh_log(mb, f"catena {x}", (x, yb-.05, H-.02), (x, -Y+.1, H+.10), .10, .095, _LH_BEAM, (10, 7, 5), ends=(1, 0))
    for h, m, v1 in ((f, 10, .50), (g, 8, .24)):                                                  # puntoni: dalla gronda fino al muro, teste in vista
        for i in range(m):
            u = (i+.5)/m; at = lambda v: h(u, v)-swoop_n(h, u, v)*.165; a, b = at(.02)+(h(u, 0)-h(u, .1)).normalized()*.05, at(v1); _lh_log(mb, f"puntone {m} {i}", a, b, .058, .055, _LH_BEAM, (7, 5, 3), (.7, 1, 1.1), ends=(1, 0), mid=at((.02+v1)/2)-(a+b)/2, wob=.05)
    _lh_chimney(mb, -2.1, .55, roof(1.1, .27)-.22, H+2.85)
    with tint(mb, '#C8764A'):                                                                     # a sinistra panca d'asse su cavalletti, a destra mezzo tronco su due ciocchi
        S = _lh_S("panca"); plank(mb, S, (-2.6, yp+.04, .50), (2.0, .17, .06), bev=.015); plank(mb, S, (-2.6, yp+.22, .50), (1.94, .17, .06), bev=.015)
        for x in (-3.3, -1.9): plank(mb, S, (x, yp+.13, .43), (.09, .36, .08), long=1); [lay(mb, S, Vector((x, yp+.13+q*.20, 0)), Vector((x, yp+.13+q*.10, .42)), .09, .06, Vector((1, 0, 0))) for q in (-1, 1)]
    _lh_log(mb, "mezzo tronco", (1.62, yp+.12, .50), (3.58, yp+.12, .50), .19, .18, '#D07C4C', sec=[(1, 0), (.86, -.52), (.45, -.88), (-.45, -.88), (-.86, -.52), (-1, 0), (-.9, .14), (.9, .14)][::-1], out=(0, 1, 0), wob=.03)
    for x in (2.0, 3.2): _lh_log(mb, f"ciocco {x}", (x, yp+.12, -.05), (x, yp+.12, .36), .15, .14, '#A8563A', (12, 8, 6), ends=(0, 0), wob=.10)
    with tint(mb, '#4A2A20'):                                                                     # fodera dietro la stoppa: niente luce che passa
        for sg in (-1, 1):
            m = L3(12, 12, 6); Q = [(2*q/m-1)*Y for q in range(m+1)]
            with put(mb, sg*X, 0, 0, 90*sg): mb.add([(q, .03, .02) for q in Q]+[(q, .03, max(H+.1, roof(q*sg)-.13)) for q in Q], [(i, i+1, m+2+i, m+1+i) for i in range(m)], [uv(W_NAT[0], .2+.02*i, .4) for i in range(2*m+2)], [.62]*(2*m+2), smooth=False)
        for x0, x1 in ((-X, dx0), (dx1, X)): mb.add([(x0, -Y-.03, .02), (x1, -Y-.03, .02), (x1, -Y-.03, H+.46), (x0, -Y-.03, H+.46)], [(0, 1, 2, 3)], [uv(W_NAT[0], .2+.15*i, .4) for i in range(4)], [.62]*4, smooth=False)
        mb.add([(X, Y+.03, .02), (-X, Y+.03, .02), (-X, Y+.03, H+.20), (X, Y+.03, H+.20)], [(0, 1, 2, 3)], [uv(W_NAT[0], .2+.15*i, .4) for i in range(4)], [.62]*4, smooth=False)
    _lh_stack(mb, "catasta", [(lerp(-1.35, 1.35, (i+.5+k*.5)/9), .15+k*.262) for k in range(3) for i in range(9-k)], X+.20, X+1.02, .150, '#8E4A30')
    for y in (-1.62, 1.62): _lh_log(mb, f"ritto {y}", (X+.62, y, -.3), (X+.62, y, 1.02), .07, .06, _LH_BEAM, (8, 6, 5), ends=(0, 1))
    _lh_stack(mb, "legna", [((i-(6-k//2-k % 2)/2)*.215-.1, .11+k*.188) for k in range(5) for i in range(7-k//2-k % 2)], -X-.18, -X-.76, .112, '#9A5234', (11, 7, 5))
    for y in (-.98, .78): _lh_log(mb, f"ritto l {y}", (-X-.46, y, -.3), (-X-.46, y, 1.10), .055, .05, _LH_BEAM, (8, 6, 5), ends=(0, 1))
    for i, x in enumerate((-1.55, 2.6)):                                                           # retro: due ritti a morsa che tengono dritta la parete, coi loro cavicchi
        _lh_log(mb, f"morsa {i}", (x, Y+r+.06, -.1), (x, Y+r+.06, H-.06), .085, .08, _LH_BEAM, sec=_LH_SQ, out=(0, 1, 0), ends=(0, 2), wob=.04)
        for z in L3((.48, 1.73), (.48, 1.73), ()): _lh_log(mb, f"cavicchio {i} {z}", (x, Y+r+.12, z), (x, Y+r+.21, z), .028, .024, '#E0A468', (6, 5, 3), ends=(0, 2))
    with put(mb, -.58, Y+r+.07, 1.38, 180): saw_blade(mb, 1.46, .17, 20)                            # segone a due mani appeso ai pioli
    for sg in (-1, 1): _lh_log(mb, f"manico {sg}", (-.58+sg*.71, Y+r+.07, 1.33), (-.58+sg*.71, Y+r+.07, 1.60), .024, .020, '#D08C50', (7, 5, 4), ends=(2, 2)); _lh_log(mb, f"piolo {sg}", (-.58+sg*.45, Y+r-.03, 1.555), (-.58+sg*.45, Y+r+.14, 1.58), .018, .016, '#E0A468', (6, 4, 4), ends=(0, 2))
    zt = 1.62                                                                                     # sotto il portico: un'accetta, una corda, le erbe del bosco
    for x in (-1.20, 3.28):
        with put(mb, x, -Y-r-.055, zt): plank(mb, _lh_S(f"asse {x}"), (0, 0, .10), (.34, .05, .09), bev=.012); [_lh_log(mb, f"gancio {x} {q}", (q, 0, .09), (q, -.15, .13), .017, .015, '#D08C50', (6, 4, 3), ends=(0, 2)) for q in L3((-.08, .08), (-.08, .08), ())]
    for q, (w_, h_) in enumerate(((.13, .27), (.15, .31), (.11, .24))): m = L3(14, 11, 9); (q < 1 or C.lod < 2) and cord(mb, [Vector((3.28+math.sin(a)*w_, -Y-r-.12-.025*q, zt-.17-math.cos(a)*h_)) for a in [6.2832*i/m for i in range(m+1)]], L3(.021, .021, .034))
    with put(mb, -1.22, -Y-r-.13, zt+.02): mb.M = mb.M @ Matrix.Rotation(math.radians(90), 4, 'Y'); axe(mb, _lh_S("accetta al muro"), (0, 0, -.18), 0, 0, .95)
    for i, (x, s_) in enumerate(((-3.22, 1.05), (-2.90, .85), (.80, .9), (2.95, 1.))): _lh_herbs(mb, f"erbe {i}", x, yb+.01 if i != 2 else -Y-r-.12, H-.40, s_)
    S = _lh_S("assi")
    with tint(mb, '#C07048'):
        for x, L_ in ((-3.56, 1.7), (-3.42, 1.45)): lay(mb, S, Vector((x, -Y-.62, .02)), Vector((x+.05, -Y-.22, L_)), .12, .035, Vector((1, 0, 0)))
    with put(mb, 1.22, -Y-.55, 0): barrel(mb, _lh_S("botte"), .27, .74, col='#B4683E')
    lp = [(-2.35, yb), (.86, yb), (2.35, yb)]; [porch_lantern(mb, _lh_S("lanterna"), x, y, H-.33, .08, 1.) for x, y in lp]
    lamplight(mb, 0, [(x, y+.1, H-.6) for x, y in lp]+[(-2.2, -Y-.4, 1.3), (2.1, -Y-.4, 1.3), (xd, -Y-.5, 1.3), (1.15, Y+.4, 1.25)], 1.25, .55)
    S = _lh_S("tetto"); curved_roof(mb, S, f, 4, .27, moss=1.); curved_roof(mb, S, g, 3, .27, moss=1.); horn_ridge(mb, S, f, .46, .56, L3(.17, .17, .205), '#B65C3A', L3(.10, .10, .145)); ridge_moss(mb, S, f, g, 2*X+1.7)
    for u, sg in ((0, -1), (1, 1)): [scroll_beam(mb, _lh_S(f"mantovana {u} {s_}"), [h(u, v)+Vector((sg*.09, 0, .01)) for v in (.97, .70, .44, .20, .06, 0)], (0, s_, 0), L3(.14, .14, .165), .21, '#B65C3A') for h, s_ in ((f, -1), (g, 1))]
    yc = yp-1.2                                                                                   # ceppo da spacco con l'accetta piantata, quattro ciocchi spaccati e le schegge attorno
    _lh_log(mb, "ceppo", (1.2, yc, -.06), (1.2, yc, .40), .31, .25, '#7E4630', (16, 10, 7), (.16, .25, .5), ends=(0, 1), wob=.13); axe(mb, _lh_S("accetta"), (1.2, yc, .42), 25, -14, .85)
    _lh_log(mb, "sedile", (-2.15, yp-.85, -.05), (-2.15, yp-.85, .34), .24, .21, '#8E4E34', (16, 10, 7), (.2, .4, .5), ends=(0, 1), wob=.12)
    WD = [(1, -.35), (.25, 1), (-.9, -.1), (-.3, -.75)]
    for i, (x, y, a) in enumerate(((1.85, yc-.12, .3), (1.98, yc+.16, 1.1), (1.72, yc+.38, -.5), (.62, yc-.22, 2.2))): d = Vector((math.cos(a), math.sin(a), 0))*.20; c = Vector((x, y, .06)); _lh_log(mb, f"spacco {i}", c-d, c+d, .085, .08, '#D88A54', sec=WD, ends=(2, 2 if C.lod < 2 else 0), step=(1, 1, 1), wob=.06)
    S = _lh_S("schegge")
    for i in range(18):
        a, d, s_, b, w_ = S.uniform(0, 6.28), .30+.65*S.random(), S.uniform(.06, .13), S.uniform(0, 3), S.uniform(.35, .6); c = Vector((1.25+math.cos(a)*d, yc+math.sin(a)*d*.8, .018)); u, v = Vector((math.cos(b), math.sin(b), .10))*s_/2, Vector((-math.sin(b), math.cos(b), .06))*s_*w_/2; o, mb.t = getattr(mb, 't', None), hx('#D88E54'); l = S.uniform(.7, 1.)
        if C.lod == 2 and i % 2: continue
        mb.add([c-u-v, c+u-v*.6, c+u*.8+v, c-u*.7+v*.8], [(0, 1, 2, 3)], [uv(CLEAN, .3+.05*i, .3), uv(CLEAN, .35+.05*i, .3), uv(CLEAN, .35+.05*i, .5), uv(CLEAN, .3+.05*i, .5)], [l]*4, smooth=False); mb.t = o
    return mb, [((-X-.2, -Y-.2, -.4), (X+.2, Y+.2, H+.4)), ((-X, -1.2, H+.4), (X, 1.2, H+1.5)), ((X+.2, -1.6, 0), (X+1.05, 1.6, .85)), ((-3.6, yp-.1, 0), (-1.6, yp+.32, .52)), ((1.6, yp-.1, 0), (3.6, yp+.32, .52))]+[((x-.2, yp-.05, -.4), (x+.2, yp+.35, H)) for x in (-X-.35, -1.35, 1.35, X+.35)]
def tree_house(R):
    mb = MB(); F = 3.5; bark = '#8E6E54'
    tr = lambda z: 1.05+1.1*math.exp(-max(0, z)/.75)-.035*z
    with tint(mb, bark):
        sheet(mb, lambda u, v: (lambda a, z: (lambda q: Vector((math.cos(a)*q+.25*math.sin(z*.35), math.sin(a)*q, z)))(tr(z)*(1+.13*math.sin(a*7+z*.5)*math.exp(-max(0, z)/2.6)+.07*n3((math.cos(a)*2, math.sin(a)*2, z*.5), 1.6))))(2*math.pi*u, lerp(-.4, 9.6, v**1.2)), L3(34, 20, 11), L3(22, 13, 7), W_PAINT[2], lambda u, v: .72+.28*math.sin(u*2*math.pi*7), lambda u, v: (tri_wave(u*5), tri_wave(v*4)))
        for i in range(7): a = i*.9+.3; c_, s_ = math.cos(a), math.sin(a); log(mb, R, (c_*1.3, s_*1.3, .55), (c_*2.3, s_*2.3, .08), .30, .18, wob=.25, ends=(0, 0)); log(mb, R, (c_*2.25, s_*2.25, .10), (math.cos(a+.2)*3.3, math.sin(a+.2)*3.3, -.15), .18, .07, wob=.25, ends=(0, 0))
        tips = []
        for i in range(7): a = i*.9; c_, s_ = math.cos(a), math.sin(a); b = Vector((c_*1.9, s_*1.9, 10.0+.5*math.sin(i*2.1))); log(mb, R, (c_*.35, s_*.35, 8.3+.15*i), b, .36, .22, wob=.2, ends=(0, 0)); t = b+Vector((c_*1.7, s_*1.7, .7)); log(mb, R, b, t, .22, .10, wob=.25, ends=(0, 0)); tips += [t, b+Vector((0, 0, 1.1))]
    for i, t in enumerate(tips+[Vector((0, 0, 12.4)), Vector((.9, -.8, 12.0)), Vector((-1.1, .5, 12.1)), Vector((.3, 1.2, 12.2))]): leaves(mb, R, t+Vector((0, 0, .3)), (1.85, 1.85, 1.35), 230, ('#5F8A3A', '#7CA246', '#456B2E'), .34)
    r = 2.15; H = 2.0; z = F+.1
    for i in range(10):
        a = 36*i
        with on_drum(mb, 1.0, a, 0): log(mb, R, (0, .1, F-1.35), (0, -1.75, F-.1), .10, wob=.12); log(mb, R, (0, .2, F-.06), (0, -2.05, F-.06), .10, wob=.1)
    deck_ring(mb, R, .9, 3.0, F+.05); rail_ring(mb, R, 2.92, F+.08, 14, (283, 335))
    n = L3(44, 26, 14)
    with tint(mb, '#C2A27A'):
        for i in range(n):
            with on_drum(mb, r, 360*(i+.5)/n): plank(mb, R, (0, 0, z+H/2), (2*math.pi*r/n-.012, .07, H), long=2, bev=.01)
    for a in range(0, 360, 45):
        with on_drum(mb, r+.05, a+8): log(mb, R, (0, 0, z), (0, 0, z+H), .07, wob=.1)
    with on_drum(mb, r+.08, 285, z): door(mb, R, .95, 1.75, arch=False, col='#8E5E3C', step=False)
    for a in (240, 200, 330, 60, 130):
        with on_drum(mb, r+.05, a, z+1.05): round_win(mb, R, .30)
    roof_face(mb, R, lambda u, v: Vector((.3*0, 0, 0))+cone_f(3.05, .98, z+H-.18, 1.75, lambda v: (1-v)**1.1)(u, v), 'shingle', '#8E8A56', su=.36, sv=.30, curved=3, T=.12)
    a0, a1 = 100, 305; m = 20                                                                     # scala a chiocciola attorno al tronco
    for i in range(m):
        a = lerp(a0, a1, i/(m-1)); zz = lerp(.22, F+.02, i/(m-1)); q = tr(zz)
        with on_drum(mb, q+.45, a, zz): plank(mb, R, (0, -.05, 0), (.46, 1.15, .08), long=1); log(mb, R, (0, .45, -.45), (0, -.40, -.05), .05, wob=.1, seg=1) if C.lod < 2 else None
        if i % 3 == 0 or i == m-1:
            with on_drum(mb, q+.98, a, zz): log(mb, R, (0, 0, 0), (0, 0, .95), .045, wob=.15, seg=1)
        if i % 3 == 0 and i+3 < m: b = lerp(a0, a1, (i+3)/(m-1)); z2 = lerp(.22, F+.02, (i+3)/(m-1)); p, q2 = Vector((math.cos(math.radians(a))*(q+.98), math.sin(math.radians(a))*(q+.98), zz+.9)), Vector((math.cos(math.radians(b))*(tr(z2)+.98), math.sin(math.radians(b))*(tr(z2)+.98), z2+.9)); md = (p+q2)/2*1.0+Vector((0, 0, -.12)); md.x *= 1.10; md.y *= 1.10; log(mb, R, p, md, .025, wob=0, seg=1, ends=(0, 0)); log(mb, R, md, q2, .025, wob=0, seg=1, ends=(0, 0))
    lantern(mb, R, 2.4*math.cos(math.radians(300)), 2.4*math.sin(math.radians(300)), z+1.6)
    tufts(mb, R, [(math.cos(a)*q, math.sin(a)*q) for a, q in ((R.uniform(0, 6.28), R.uniform(1.8, 3.2)) for _ in range(16))])
    S = [((math.cos(math.radians(lerp(a0, a1, i/(m-1))))*(tr(lerp(.22, F, i/(m-1)))+.5)-.42, math.sin(math.radians(lerp(a0, a1, i/(m-1))))*(tr(lerp(.22, F, i/(m-1)))+.5)-.42, lerp(.22, F+.02, i/(m-1))-.12), (math.cos(math.radians(lerp(a0, a1, i/(m-1))))*(tr(lerp(.22, F, i/(m-1)))+.5)+.42, math.sin(math.radians(lerp(a0, a1, i/(m-1))))*(tr(lerp(.22, F, i/(m-1)))+.5)+.42, lerp(.22, F+.02, i/(m-1))+.04)) for i in range(m)]
    return mb, [((-.95, -.95, -.4), (.95, .95, 9.5)), ((-2.2, -2.2, F-.05), (2.2, 2.2, F+.09)), ((-2.95, -1.2, F-.05), (2.95, 1.2, F+.09)), ((-1.2, -2.95, F-.05), (1.2, 2.95, F+.09)), ((-1.6, -1.6, F), (1.6, 1.6, z+3.2))]+S
def tea_shop(R):
    mb = MB(); gr, rd, bl = '#5E8C68', '#B8503E', '#8E9CA6'; T1, T2 = .55, 1.15
    with tint(mb, bl):
        for (X, Y, z0, z1) in ((4.7, 3.7, -.4, T1), (3.8, 2.85, T1, T2)):
            for x, y, rz, L in face_sides(-X, X, -Y, Y):
                with put(mb, x, y, 0, rz): stone_field(mb, R, -.05, L+.05, z0, z1, .14, row=(.27, .32), wd=(.5, 1.0))
            nx, ny = L3(9, 6, 3), L3(7, 5, 3)
            for i in range(nx):
                for j in range(ny):
                    cx, cy = -X+(i+.5)*2*X/nx, -Y+(j+.5)*2*Y/ny
                    if z1 == T1 and abs(cx) < 3.0 and abs(cy) < 2.2: continue
                    if z1 == T2 and abs(cx) < 2.3 and abs(cy) < 1.5: continue
                    with put(mb, cx, cy, z1-.07, 0, -90): stone(mb, R, -X/nx, -Y/ny, 2*X/nx, 2*Y/ny, .08)
        with put(mb, -.6, 0, 0): steps_stone(mb, R, -3.7, 1.8, 3, T1/3, .32)
        with put(mb, -.6, 0, T1): steps_stone(mb, R, -2.85, 1.8, 3, (T2-T1)/3, .30)
    def storey(a, b, z, H, doors=False, n=5):
        for q, (x, y, rz, L) in enumerate(face_sides(-a, a, -b, b)):
            with put(mb, x, y, 0, rz):
                k = n if q % 2 == 0 else max(2, n-1); timber_wall(mb, R, L, H, z, '#EADFC4', k, (), wood=gr)
                with tint(mb, gr): beam(mb, R, (0, z+.32), (L, z+.32), .12, .14)
                for i in range(k):
                    cx = L*(i+.5)/k
                    if doors and q == 0 and i in (1, k-2):
                        with put(mb, cx, -.05, z+.02): door(mb, R, min(1.05, L/k-.24), min(2.0, H-.25), arch=False, stones=False, col=rd, step=False)
                    else:
                        h = min(.85, H-.75)
                        with put(mb, cx, -.05, z+.48): win(mb, R, L/k*.42, h, frame=gr, lit=True, shutters=rd if (i+q) % 2 and not doors else None) if not (i+q) % 2 or doors else win(mb, R, L/k*.36, h, frame=gr, lit=True)
                        if (i+q) % 2 and not doors:
                            with tint(mb, rd): [plank(mb, R, (cx+sg*L/k*.32, -.10, z+.48+h/2), (L/k*.17, .05, h), long=2, bev=.01) for sg in (-1, 1)]
    def skirt_roof(a, b, a2, b2, z, h, ov=.75):
        swept_hip(mb, R, a, b, ov, z-.08, h, a2, b2, spots=((0, .24, .35, .09, .22), (0, .70, .30, .12, .20), (1, .5, .4, .15, .22), (2, .4, .4, .15, .2)), up=.36)
    z1 = T2; storey(2.9, 2.0, z1, 2.25, True, 5); za = z1+2.20; skirt_roof(2.9, 2.0, 2.15, 1.45, za-.12, .85, .95)
    z2 = za+.60; storey(2.2, 1.5, z2, 1.35, False, 5); zb = z2+1.32; skirt_roof(2.2, 1.5, 1.45, 1.0, zb-.12, .75, .72)
    z3 = zb+.55; storey(1.55, 1.1, z3, 1.65, False, 3); zc = z3+1.62
    deck(mb, R, -2.05, 2.05, -1.60, 1.60, z3+.02)
    with tint(mb, gr):
        for x, y, rz, L in face_sides(-2.0, 2.0, -1.55, 1.55):
            with put(mb, x, y, 0, rz): rail(mb, R, (0, 0, z3+.05), (L, 0, z3+.05), .62, 4)
    swept_gable(mb, R, -2.10, 2.10, 1.75, zc-.25, zc+1.15, spots=((.25, .5, .14, .22), (.74, .3, .10, .16)))
    for sg in (-1, 1):
        with put(mb, sg*1.55, 0, zc, 90*sg):
            gable_tri(mb, 1.1, .98, '#EADFC4')
            with tint(mb, gr): beam(mb, R, (-1.1, .02), (0, .98), .15, .18); beam(mb, R, (1.1, .02), (0, .98), .15, .18); beam(mb, R, (0, 0), (0, .9), .12, .15)
    with put(mb, -1.0, .45, zc+.35):
        with tint(mb, '#A0A8AC'): round_chimney(mb, R, .28, 1.45, .23)
    for y in (-2.6, 2.6): 
        with tint(mb, gr): log(mb, R, (3.6, y*.98, T2-.1), (3.6, y*.98, za-.15), .09, wob=.08)
    with put(mb, 3.6, -2.55, za-.35, 60): log(mb, R, (0, 0, 0), (0, -1.0, .02), .05, wob=.1); lantern(mb, R, 0, -.35, -.18); [log_iron(mb, R, (sg*.0, -.75+sg*.15, 0), (0, -.75+sg*.15, -.22)) for sg in (-1, 1)]; 
    with put(mb, 4.25, -2.93, za-.75, -30): fish_sign(mb, R, '#9A6A48') if False else lathe(mb, [(.10, -.12, .8), (.20, 0, 1), (.21, .12, 1), (.10, .22, 1), (.05, .25, .9), (.05, .30, 1), (0, .32, 1)], TERRA, n=L3(12, 8, 6))     # insegna: teiera
    for x, y, zz, s_ in ((-1.9, -2.5, T2, 1.2), (0., -2.5, T2, 1.2), (3.3, -2.45, T2, 1.0), (-2.4, -3.35, T1, 1.3), (3.0, -3.35, T1, 1.2)): merge(mb, pot(R, s_, True), x, y, zz)
    with put(mb, 2.45, -2.5, T2): plank(mb, R, (0, 0, .42), (1.2, .34, .07)); [log(mb, R, (sg*.45, 0, 0), (sg*.45, 0, .4), .06, seg=1) for sg in (-1, 1)]
    return mb, [((-4.75, -3.75, -.4), (4.75, 3.75, T1)), ((-3.85, -2.9, T1), (3.85, 2.9, T2)), ((-2.95, -2.05, T2), (2.95, 2.05, za)), ((-2.2, -1.5, za), (2.2, 1.5, zb)), ((-2.05, -1.6, zb), (2.05, 1.6, z3+.06)), ((-1.55, -1.1, z3), (1.55, 1.1, zc+1.0))]+[((-1.5, -3.7-.32*3, -.2), (.3, -3.7, 0), 0., T1), ((-1.5, -2.85-.30*3, T1-.2), (.3, -2.85, T1), T1, T2)]
def water_mill(R):
    mb = MB(); a, H = 1.75, 3.15; gr = '#5A6CA8'
    with tint(mb, '#B9B3A2'):
        for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
            with put(mb, x, y, 0, rz): stone_wall(mb, R, w, H, z0=-.8, hole=(w/2-.55, w/2+.55, -1, 2.1) if q == 3 else None, row=(.30, .42), wd=(.45, .95), d=.13)
        with put(mb, 1.15, -a-1.25, 0): [stone_field(mb, R, -.45, .45, -.8, 1.15, .14, row=(.28, .36), wd=(.4, .6))]; [([None for _ in ()])]
        for rz in (90, 180, 270):
            with put(mb, 1.15, -a-.95, 0, rz): stone_field(mb, R, -.45 if rz == 180 else -.30, .45 if rz == 180 else .30, -.8, 1.15, .14, y=.0 if rz != 180 else .30 and -.0, row=(.28, .36), wd=(.3, .6)) if False else None
        with put(mb, 1.15, -a-1.42, 0): boulder(mb, R, (0, 0, -.55), (1.15, .5, .75), .10)
    with tint(mb, '#8A6A4C'):                                                                     # cavalletto che regge l'asse della ruota
        for sg in (-1, 1): log(mb, R, (1.15+sg*.62, -a-1.42, -.3), (1.15+sg*.07, -a-1.42, 1.36), .09, wob=.08)
        log(mb, R, (.75, -a-1.42, .45), (1.55, -a-1.42, .45), .06, wob=.05)
    with put(mb, -a+.02, 0, .05, -90): door(mb, R, .95, 1.95, col='#8E5E3C')
    b, z, h = 2.05, H+.12, 2.2
    for y in (-1.5, 0, 1.5): log(mb, R, (-b-.55, y, H), (b+.9, y, H), .13, wob=.1)
    deck(mb, R, -b-.5, b+.85, -b-.75, b+.1, H+.12)
    for sg in (-1, 1): log(mb, R, (sg*1.3, -a, H-1.0), (sg*1.3, -b-.6, H-.05), .10, wob=.1)
    for q, (x, y, rz, L) in enumerate(face_sides(-b, b, -b, b)):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, L, h, z+.05, CREAM, 4, (0, 3) if q % 2 else (), wood=gr)
            with tint(mb, gr): beam(mb, R, (0, z+.75), (L, z+.75), .14, .15)
            for xx in ((L*.375, L*.625) if q == 0 else (L/2,)):
                with put(mb, xx, -.06, z+.95): win(mb, R, .62, .75, frame=gr, lit=True)
    with put(mb, -1.45, -b-.02, z+.05): door(mb, R, .8, 1.75, arch=False, col='#4F66A0', stones=False, step=False)
    zE = z+h; zR = zE+1.75
    for y, rz in ((-b, 0), (b, 180)):
        with put(mb, 0, y, 0, rz):
            with put(mb, -b, 0, 0): plank_wall(mb, R, 2*b, 1, zE, '#A8906A', top=lambda x: 1.6*(1-abs(x-b)/b))
            with tint(mb, gr): beam(mb, R, (-b, zE), (0, zE+1.66), .18, .2); beam(mb, R, (b, zE), (0, zE+1.66), .18, .2); beam(mb, R, (0, zE), (0, zE+1.5), .15, .17); beam(mb, R, (-b, zE), (b, zE), .18, .2)
    with put(mb, 0, 0, 0, 90): swept_gable(mb, R, -b-.75, b+.45, b+.55, zE-.38, zR-.02, spots=((.28, .30, .16, .20), (.72, .60, .16, .22), (.10, .70, .07, .16)))
    with tint(mb, '#8A6A4C'):                                                                     # canaletta, dal retro fin sopra la ruota
        for (p, q) in (((-3.6, -a-.62, 3.05), (.10, -a-.62, 2.72)),):
            p, q = Vector(p), Vector(q); c_ = (p+q)/2; M = Matrix.Rotation(-math.atan2(q.z-p.z, q.x-p.x), 4, 'Y'); L = (q-p).length
            plank(mb, R, c_, (L, .55, .06), M); [plank(mb, R, c_+Vector((0, sg*.29, .13)), (L, .06, .30), M) for sg in (-1, 1)]
            for x in (-3.3, -1.9): log(mb, R, (x, -a-.95, -.8), (x, -a-.93, 2.85), .10, wob=.15); log(mb, R, (x, -a-.28, -.8), (x, -a-.30, 2.85), .10, wob=.15); log(mb, R, (x, -a-1.05, 2.80), (x, -a-.2, 2.80), .09, wob=.1)
    with tint(mb, '#B5CCCB'): quad(mb, [(-3.55, -a-.88, 3.14), (.10, -a-.88, 2.83), (.10, -a-.36, 2.83), (-3.55, -a-.36, 3.14)], PLASTER, 1.)
    log(mb, R, (1.15, -a+.2, 1.25), (1.15, -a-1.55, 1.25), .13, wob=.05)
    log(mb, R, (b-.1, -b+.3, zE-.35), (b+1.65, -b+.1, zE-.15), .08, wob=.1); log(mb, R, (b, -b+.3, zE-1.1), (b+.9, -b+.2, zE-.28), .06, wob=.1, seg=2); log_iron(mb, R, (b+1.5, -b+.12, zE-.18), (b+1.5, -b+.12, zE-.75)); lantern(mb, R, b+1.5, -b+.12, zE-.9)
    with put(mb, -b-.1, -b-.45, z+.05): barrel(mb, R, .26, .6)
    for i in range(12): t = R.uniform(0, 6.28); d = R.uniform(2.3, 2.9); x_, y_ = math.cos(t)*d, abs(math.sin(t))*d*.9+(-.2 if i % 2 else 0); boulder(mb, R, (x_, max(y_, 2.1) if x_ < 0 else y_, -.35), (R.uniform(.6, 1.3), R.uniform(.5, 1.0), R.uniform(.6, 1.1)), .16)
    cushions_(mb, R, [(R.choice((-1, 1))*R.uniform(1.7, 1.95), R.uniform(-1.6, 1.8), R.uniform(-.2, H-.3), R.uniform(.16, .30)) for _ in range(9)]+[(R.uniform(-1.6, 0), -a-.12, R.uniform(.2, H-.4), R.uniform(.16, .28)) for _ in range(5)]); red_lantern(mb, R, -b-.35, -b-.35, zE-.5)
    return mb, [((-a-.1, -a-.1, -.8), (a+.1, a+.1, H)), ((-b-.5, -b-.75, H), (b+.85, b+.1, H+.16)), ((-b, -b, H), (b, b, zE+.9)), ((.55, -a-1.65, -.8), (1.75, -a-1.2, 1.2))]
def water_wheel(R):
    """Ruota ad acqua: piano XZ, asse lungo Y, origine al mozzo."""
    mb = MB(); r, w = 1.55, .62; n = L3(20, 14, 10)
    with tint(mb, '#8A6A4C'):
        for y in (-w/2, w/2):
            for rr_ in (r, r*.68):
                for i in range(n): a = 2*math.pi*(i+.5)/n; plank(mb, R, (math.cos(a)*rr_, y, math.sin(a)*rr_), (2*math.pi*rr_/n+.04, .07, .15), Matrix.Rotation(-a+math.pi/2, 4, 'Y'), bev=.012)
            for i in range(8): a = 2*math.pi*i/8; plank(mb, R, (math.cos(a)*r*.5, y, math.sin(a)*r*.5), (r*.95, .06, .10), Matrix.Rotation(-a, 4, 'Y'), bev=.01)
        for i in range(L3(16, 16, 10)): a = 2*math.pi*i/L3(16, 16, 10); plank(mb, R, (math.cos(a)*r*.86, 0, math.sin(a)*r*.86), (r*.36, w, .05), Matrix.Rotation(-a+.25, 4, 'Y'), bev=.01, long=1)
        with put(mb, 0, w*.75, 0, 0, 90): lathe(mb, [(0, 0, .8), (.22, .01, 1), (.24, w*1.5, 1), (0, w*1.52, .8)], W_PAINT[0], n=L3(12, 8, 6))
    blade(mb, R, (0, 0, 0), .1, .02, .2, 0, 0); return mb, []
def fishmonger(R):
    mb = MB(); X, Y, H = 2.7, 1.75, 2.2; co, dr, te = '#E08468', '#C2AC90', '#4F9A98'
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, co): plaster_wall(mb, R, L, H+.45, -.4, foot=.72)
            with tint(mb, '#D8C6B4'): stone_field(mb, R, -.03, L+.03, -.4, .34, .09, row=(.22, .32), wd=(.3, .65), top_jag=.14, hole=(.35, 1.75, -1, 2) if q == 0 else None)
    zE, zR = H-.08, H+1.75; sg_ = lambda u: .75*(2*u-1)**2
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((lerp(-X-.5, X+.5, u), sg*(Y+.62)*(1-v), lerp(zE-.22, zR, v**1.15)+sg_(u)*(.25+.75*v)*(1 if u < .5 else .55)))
        roof_face(mb, R, f, 'shingle', '#E3B0A0', su=.42, sv=.32, T=.12)
        with tint(mb, dr):
            for u in (0, .34, .68, 1):                                                            # rami di deriva sulle falde
                pts = [f(u, v)+Vector((R.uniform(-.06, .06), 0, .08)) for v in (0, .25, .5, .75, 1)]; [log(mb, R, p, q, .13-.012*i, .12-.012*i, wob=.25, seg=2, ends=(i == 0, 0)) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
                e = pts[0]; log(mb, R, e, e+Vector((R.uniform(-.1, .1), sg*.42, -.10)), .12, .05, wob=.25, seg=2)
                t = pts[-1]; log(mb, R, t, t+Vector((R.uniform(-.25, .25), -sg*.42, .38)), .09, .04, wob=.25, seg=2)
            pts = [f(u, 0)+Vector((0, 0, .0)) for u in [i/6 for i in range(7)]]; [log(mb, R, p, q, .11, wob=.2, seg=1, ends=(0, 0)) for p, q in zip(pts, pts[1:])]
    with tint(mb, dr):
        pts = [Vector((lerp(-X-.75, X+.75, u), 0, zR+.10+sg_(u)*(1 if u < .5 else .55))) for u in [i/7 for i in range(8)]]; [log(mb, R, p, q, .14, wob=.2, seg=2, ends=(i == 0, i == 6)) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
        for sg in (-1, 1):
            for y in (-Y, Y): log(mb, R, (sg*X, y, -.4), (sg*(X+.05), y, H+.1), .15, .13, wob=.22)
    for sg in (-1, 1):
        with put(mb, sg*X, 0, H, 90*sg): gable_tri(mb, Y, 1.6+(.45 if sg < 0 else .2), co); [log(mb, R, (x_, -.12, .0), (x_*.35, -.12, 1.35), .07, wob=.25) for x_ in (-1.1, 0, 1.1)]
    with put(mb, -1.65, -Y-.02, .06): door(mb, R, 1.0, 1.95, arch=False, col=te)
    with put(mb, .95, -Y-.04, 1.0): win(mb, R, .8, .7, frame=te, shutters=te)
    with put(mb, X+.03, 0, 1.0, 90): win(mb, R, .7, .7, frame=te, shutters=te)
    with put(mb, -.45, -Y-.98, 1.72): fish_sign(mb, R)
    log(mb, R, (-.45, -Y, 2.02), (-.45, -Y-1.15, 2.05), .045, wob=.1); log_iron(mb, R, (-.45, -Y-.98, 2.05), (-.45, -Y-.98, 1.88))
    deck(mb, R, -X-.3, -.55, -Y-1.45, -Y-.1, .10, 'y'); 
    log(mb, R, (.35, -Y-.95, -.3), (.35, -Y-.95, 1.65), .06, wob=.2); log(mb, R, (2.6, -Y-.95, -.3), (2.6, -Y-.95, 1.65), .06, wob=.2); log(mb, R, (.2, -Y-.95, 1.6), (2.75, -Y-.95, 1.6), .045, wob=.12)
    for i in range(L3(9, 9, 5)): hang_fish(mb, R, lerp(.5, 2.45, i/L3(8, 8, 4)), -Y-.95, 1.56, R.uniform(.34, .5), R.choice(('#9FB2B8', '#C2A08C', '#8FA0A8')))
    for i, x in enumerate((.10, .32, .52)):                                                       # remi
        with tint(mb, '#B8A080' if i % 2 else te): log(mb, R, (x, -Y-.32, 0), (x+.05, -Y-.14, 1.95), .025, seg=1); plank(mb, R, (x+.055, -Y-.13, 2.05), (.16, .035, .5), long=2)
    for x, y, c, s_ in ((-.15, -Y-1.25, te, .3), (3.15, -Y-.45, '#8A6A4C', .28)):
        with put(mb, x, y, 0): barrel(mb, R, s_, .7, '#7FA0A8', c)
    for x, y in ((.8, -Y-1.7), (1.5, -Y-1.6), (2.2, -Y-1.75)): merge(mb, basket(R, .27, .22), x, y); heap(mb, R, x, y, .14, .28, .28, '#A9BAC0', 7, .10)
    merge(mb, pot(R, 1.2), -2.75, -Y-1.1, .13)
    with put(mb, -2.5, -Y-.5, .14): crate(mb, R, .5, .36)
    for i in range(L3(18, 9, 0)):
        x, y = R.uniform(-3, 3.4), -Y-R.uniform(1.6, 2.5)
        with put(mb, x, y, .0, R.uniform(0, 360), 20), tint(mb, R.choice(('#F0D8C8', '#E8BFAE', '#F4EAD8'))): lathe(mb, [(.09, 0, .8), (.07, .03, 1), (0, .05, .95)], PLASTER, n=7)
    return mb, [((-X-.08, -Y-.08, -.4), (X+.08, Y+.08, H+.5)), ((-X, -.8, H+.5), (X, .8, H+1.6)), ((-X-.3, -Y-1.45, -.2), (-.55, -Y, .14))]
def tide_tower(R):
    mb = MB(); H, r0, r1 = 7.0, 2.05, 1.42; rr = lambda z: lerp(r0, r1, z/H); te = '#4FA8A2'
    with tint(mb, '#9A8C82'):
        for i in range(L3(34, 24, 12)): a = R.uniform(0, 360); q = R.uniform(1.9, 2.75); s_ = R.uniform(.5, .95); 
        for i in range(L3(30, 22, 12)):
            a = 360*i/L3(30, 22, 12); q = 2.15+.30*(i % 2); s_ = R.uniform(.6, 1.0)
            if 283 < a < 317: continue
            chunk(mb, R, (math.cos(math.radians(a))*q, math.sin(math.radians(a))*q, -.05+.35*((i+1) % 2)), (s_*1.25, s_*1.15, s_*1.15), True, C.lod == 0)
    with put(mb, 0, 0, 0, 0, 0, -4.5):
        with tint(mb, '#EDE2CC'): drum(mb, R, r0, -.5, H, r1)
        drum_stones(mb, R, rr(.8), .7, H-.3, .05, keep=.22, r1=r1, skip=[(280, 320, -1, 2.9)], inset=.015)
        for z in (2.35, 4.35, 5.25):
            with tint(mb, te): lathe(mb, [(rr(z)+.01, z, .8), (rr(z)+.05, z+.02, 1), (rr(z+.3)+.05, z+.30, 1), (rr(z+.3)+.01, z+.32, .9)], PLASTER, n=L3(28, 16, 10), wob=.01)
        with on_drum(mb, rr(3.4)+.05, 315, 3.25):
            with tint(mb, te): plank(mb, R, (0, -.12, -.06), (.7, .25, .09))
            arch_win(mb, R, .42, .8, st=te)
        zg = H; deck_ring(mb, R, r1-.2, 2.25, zg); rail_ring(mb, R, 2.18, zg+.04, 12, (28, 62), .85)
        for i in range(12):
            with on_drum(mb, r1-.05, 30*i): log(mb, R, (0, .05, zg-.75), (0, -.72, zg-.06), .07, wob=.1, seg=2)
        with tint(mb, te): lathe(mb, [(1.12, zg, .7), (1.12, zg+.55, 1), (1.2, zg+.58, 1), (1.2, zg+.68, 1)], PLASTER, n=L3(16, 12, 8)); lathe(mb, [(1.2, zg+1.78, .8), (1.2, zg+1.92, 1), (1.05, zg+1.95, .9)], PLASTER, n=L3(16, 12, 8)); [log(mb, R, (math.cos(a)*1.08, math.sin(a)*1.08, zg+.6), (math.cos(a)*1.08, math.sin(a)*1.08, zg+1.85), .055, wob=.03, seg=1) for a in [2*math.pi*i/8 for i in range(8)]]
        with tint(mb, '#F6D88A'): lathe(mb, [(1.02, zg+.66, .85), (1.02, zg+1.82, 1.)], FIRE, n=L3(16, 12, 8))
        roof_face(mb, R, cone_f(1.62, .05, zg+1.82, 1.45, lambda v: (1-v)**1.1), 'slate', '#54687E', su=.30, sv=.26, curved=3, T=.10)
        with tint(mb, te): lathe(mb, [(.13, zg+3.2, .8), (.16, zg+3.32, 1), (0, zg+3.48, 1)], PLASTER, n=8)
        log_iron(mb, R, (0, 0, zg+3.4), (0, 0, zg+4.15)); [log_iron(mb, R, (-.32*c_, -.32*s_, zg+3.85), (.32*c_, .32*s_, zg+3.85)) for c_, s_ in ((1, 0), (0, 1))]
        with put(mb, 0, 0, zg, -12):                                                              # braccio di carico
            log(mb, R, (1.75, 0, 0), (1.75, 0, 1.5), .11, wob=.1); log(mb, R, (1.55, 0, 1.35), (4.0, 0, 1.95), .10, .08, wob=.1); log(mb, R, (1.8, 0, .55), (3.2, 0, 1.68), .075, wob=.1); log(mb, R, (3.85, 0, 1.9), (3.85, 0, .55), .02, wob=0, seg=1); log_iron(mb, R, (3.85, 0, .55), (3.85, 0, .35)); log_iron(mb, R, (3.85, 0, .35), (3.97, 0, .28)); log_iron(mb, R, (3.97, 0, .28), (4.02, 0, .42))
    with on_drum(mb, 2.02, 300, .62):
        door(mb, R, 1.0, 1.95, col=te, step=False); 
        with tint(mb, te):
            for i in range(L3(9, 7, 5)):
                n = L3(9, 7, 5); a = 180*(i+.5)/n
                with put(mb, .84*math.cos(math.radians(a)), -.18, 1.45+.84*math.sin(math.radians(a)), 0, 0, 90-a): plank(mb, R, (0, 0, 0), (math.pi*.9/n+.03, .62, .07))
        for sg in (-1, 1): stone(mb, R, sg*.70-.14, -.6, .28, 2.0, .35)
    with put(mb, 0, 0, 0, 30): steps_stone(mb, R, -2.12, 1.35, 4, .155, .32)
    for x, y in ((-2.9, -2.2), (3.4, -2.6), (3.0, -3.0), (-3.3, -.8)): log(mb, R, (x, y, -.4), (x+.05, y, R.uniform(.5, .95)), .10, .085, wob=.2)
    return mb, [((-1.45, -1.45, -.4), (1.45, 1.45, 3.4)), ((-2.05, -.9, -.4), (2.05, .9, 3.0)), ((-.9, -2.05, -.4), (.9, 2.05, 3.0)), ((-1.55, -1.2, 3.4), (.95, 1.2, H)), ((-2.4, -1.8, H-.1), (1.4, 1.8, H+.05)), ((-1.6, -1., H), (.5, 1., H+3.2)), ((-2.7, -1.2, -.4), (2.7, 1.8, .6))]
LANDS = {"marsh_stilt_hut": stilt_hut, "marsh_boat_shop": boat_shop, "forest_loggers_house": loggers_house, "forest_tree_house": tree_house, "mountain_tea_shop": tea_shop, "mountain_water_mill": water_mill, "mountain_water_mill_wheel": water_wheel, "coast_fishmonger": fishmonger, "coast_tide_tower": tide_tower}
HUBS["mountain_water_mill"] = (1.15, -2.37, 1.25)
