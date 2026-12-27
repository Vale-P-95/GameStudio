# Bottega dei cartai di Scrivenhold, pezzi del gruppo F (eseguito da hollow_plains_interiors.py).
# Soppalco di asciugatura: stufa di ghisa, paranco, porta di carico, balle di carta, buco nel pavimento, forziere, candele, finestra a lamelle, passerella.
sh_F_WD = ('#6E4A30', '#7E5638', '#5E3E28', '#74502F')
sh_F_PAP = ('#DCCBA2', '#D2BD90', '#C9B283', '#E2D4B4')
sh_F_IR, sh_F_IRL, sh_F_BR = '#4A4442', '#54525A', '#A9793C'
def sh_F_w(R, k=1.): return tuple_hex(R.choice(sh_F_WD), k*R.uniform(.90, 1.10))
def sh_F_box(mb, R, c, s, col=None, long=0, rot=None, bev=.012):
    """Come box; i pezzi sottili (sotto i 26 mm) sono fatti senza il tremolio dei vertici, che ne rovescerebbe le facce."""
    if min(s) >= .026: box(mb, R, c, s, col, long, rot, bev); return
    H = [q/2 for q in s]; bev = min(bev, min(H)*.6); M = Matrix.Translation(Vector(c)) @ (rot or Matrix()); ctr = Vector(c); vs, cs, us, id_ = [], [], [], {}; r = PLASTER if col in METAL else R.choice(WOODS); sh = R.uniform(.88, 1.); u0 = R.uniform(0, .4); q_ = [k for k in range(3) if k != long]
    for ax in range(3):
        for k in range(8):
            g = [1 if k >> i & 1 else -1 for i in range(3)]; v = Vector([g[i]*(H[i]-(0 if i == ax else bev)) for i in range(3)]); id_[ax, tuple(g)] = len(vs); vs.append(M @ v); cs.append(sh); w_ = max(q_, key=lambda i: H[i]); us.append(uv(r, u0+(v[long]+H[long])/2.1, .1+.8*(v[w_]/H[w_]+1)/2))
    F = []; S = (-1, 1)
    def key(ax, d): return id_[ax, tuple(d[i] for i in range(3))]
    for ax in range(3):
        a, b = [i for i in range(3) if i != ax]
        for g in S: F.append([key(ax, {ax: g, a: p, b: q}) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for p in S:
            for q in S: F.append([key(a, {ax: -1, a: p, b: q}), key(a, {ax: 1, a: p, b: q}), key(b, {ax: 1, a: p, b: q}), key(b, {ax: -1, a: p, b: q})])
    for k in range(8): g = [1 if k >> i & 1 else -1 for i in range(3)]; F.append([id_[ax, tuple(g)] for ax in range(3)])
    F = [f if (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]).dot(sum((vs[i] for i in f), Vector())/len(f)-ctr) > 0 else f[::-1] for f in F]
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)
def sh_F_brace(mb, R, p, c, q, s, col, n=8):
    """Saetta curva d'un pezzo solo, spigoli smussati: p e q estremi, c punto di controllo, s = (larghezza, altezza)."""
    p, c, q = Vector(p), Vector(c), Vector(q); C_ = [p.lerp(c, t).lerp(c.lerp(q, t), t) for t in (i/n for i in range(n+1))]; sd = (c-p).cross(q-c).normalized(); a, b = s[0]/2, s[1]/2; e = min(a, b)*.24; r = R.choice(WOODS); vs, us, cs = [], [], []; k = R.uniform(.88, 1.); l = 0.
    O = ((a, -b+e), (a, b-e), (a-e, b), (-a+e, b), (-a, b-e), (-a, -b+e), (-a+e, -b), (a-e, -b))
    for i, w in enumerate(C_):
        T = (C_[min(i+1, n)]-C_[max(i-1, 0)]).normalized(); N = T.cross(sd); l += (w-C_[i-1]).length if i else 0
        for j, (x, y) in enumerate(O): vs.append(w+sd*x+N*y); us.append(uv(r, .1+l/2.1, .1+.8*abs(j/4-1))); cs.append(k*(1.06 if j in (2, 3) else .97))
    F = [(i*8+j, i*8+(j+1) % 8, (i+1)*8+(j+1) % 8, (i+1)*8+j) for i in range(n) for j in range(8)]+[tuple(range(8))[::-1], tuple(n*8+j for j in range(8))]
    f = F[0]; o = (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]).dot(sum((vs[i] for i in f), Vector())/4-(C_[0]+C_[1])/2)
    with tint(mb, col): mb.add(vs, F if o > 0 else [g[::-1] for g in F], us, cs, smooth=False)
def sh_F_leaf(mb, f, a, b, q=.0015):
    """Foglio chiuso: due facce e il taglio, senza fessure."""
    m = b+1; e = .01; vs = []
    def N(u, v): u, v = min(u, 1-e), min(v, 1-e); return (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v)).normalized()
    for s_ in (1, -1): vs += [f(i/a, j/b)+N(i/a, j/b)*q*s_ for i in range(a+1) for j in range(m)]
    k = (a+1)*m; G = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(a) for j in range(b)]; E = [i*m for i in range(a+1)]+[a*m+j for j in range(1, m)]+[i*m+b for i in range(a-1, -1, -1)]+[j for j in range(b-1, 0, -1)]
    mb.add(vs, G+[tuple(x+k for x in g[::-1]) for g in G]+[(x+k, y+k, y, x) for x, y in zip(E, E[1:]+E[:1])], [uv(PLASTER, .3+.02*(i % 9), .4) for i in range(2*k)], [1.]*k+[.86]*k, smooth=False)
def sh_F_cord(mb, pts, r=.012, col='#C9A46A', step=.026, lob=3, closed=False, tw=.62):
    """Corda ritorta lungo una spezzata fitta: sezione a trefoli che gira, solchi scuri."""
    P = [Vector(p) for p in pts]; P = P+[P[0]] if closed else P; D = [0.]
    for a, b in zip(P, P[1:]): D.append(D[-1]+(b-a).length)
    m = max(2, round(D[-1]/step)); C_, k = [], 0
    for i in range(m+1):
        s = D[-1]*i/m
        while k < len(P)-2 and D[k+1] < s: k += 1
        C_.append(P[k].lerp(P[k+1], (s-D[k])/max(1e-6, D[k+1]-D[k])))
    n = 2*lob; T = (C_[1]-C_[0]).normalized(); N = T.orthogonal().normalized(); vs, cs, us = [], [], []
    for i, p in enumerate(C_):
        q = (C_[1]-C_[-2] if closed and i in (0, m) else C_[min(i+1, m)]-C_[max(i-1, 0)]).normalized(); N = (N-q*N.dot(q)).normalized(); B = q.cross(N)
        for j in range(n): a = 2*math.pi*j/n+i*tw; hi = j % 2 == 0; vs.append(p+(N*math.cos(a)+B*math.sin(a))*r*(1.08 if hi else .74)); cs.append(1.04 if hi else .58); us.append(uv(PLASTER, .3+.02*(i % 9), .3+.05*j))
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m) for j in range(n)]+([] if closed else [tuple(range(n))[::-1], tuple(m*n+j for j in range(n))])
    with tint(mb, col): mb.add(vs, F, us, cs)
def sh_F_fray(mb, R, p, r=.011, col='#C9A46A', L=.09, k=8):
    """Capo di corda sfilacciato che pende da p."""
    p = Vector(p)
    for i in range(k): a = 6.283*i/k; d = R.uniform(.4, 1.5)*r; tube(mb, [p+Vector((math.cos(a), math.sin(a), 0))*r*.4+Vector((0, 0, .01)), p+Vector((math.cos(a)*d*1.6, math.sin(a)*d*1.6, -L*.5)), p+Vector((math.cos(a)*d*2, math.sin(a)*d*2, -L*R.uniform(.7, 1.1)))], r*.34, r*.10, col, 4, PLASTER, 2)
def sh_F_knot(mb, p, r=.012, col='#C9A46A', ax='x'):
    """Nodo: due volte strette e il cuore."""
    x, y, z = p; q = r*1.7; [ring_rod(mb, (x+(d if ax == 'x' else 0), y+(d if ax == 'y' else 0), z+(d if ax == 'z' else 0)), q, r*.8, col, 9, ax, PLASTER) for d in (-r*.8, r*.8)]
def sh_F_snap(mb, R, L, w, t, col, a=False, b=True, dep=.12, reg=None):
    """Asse da x = 0 a x = L con le teste spezzate a schegge (a = inizio, b = fine); legno chiaro nella rottura."""
    if t > .045:
        for s_ in (-1, 1):
            with put(mb, 0, 0, s_*t*.2495): sh_F_snap(mb, R, L, w, t*.499, col, a, b, dep, reg)
        return
    k = max(4, round(w/.027)); Y = [-w/2+w*j/k+(R.uniform(-.2, .2)*w/k if 0 < j < k else 0) for j in range(k+1)]; r = reg or R.choice(WOODS); u0 = R.uniform(0, .4); sh = R.uniform(.86, 1.)
    A = [R.uniform(0, dep*.55) if a else 0. for _ in Y]; B = [L-(R.uniform(dep*.25, dep) if b else 0.) for _ in Y]; vs, cs = [], []
    TA = [min(A[j], A[j+1])-R.uniform(.1, .8)*dep if a else None for j in range(k)]; TB = [max(B[j], B[j+1])+R.uniform(.1, .8)*dep if b else None for j in range(k)]
    def V(x, y, z, c): vs.append((x, y, z)); cs.append(c*sh); return len(vs)-1
    m0, m1 = (dep*1.1 if a else 0, L-dep*1.6 if b else L); rows = []
    for j, y in enumerate(Y): rows.append([[V(x, y, z, c) for x, c in ((A[j], 1.35 if a else 1.), (max(m0, A[j]), 1.), (min(m1, B[j]), 1.), (B[j], 1.35 if b else 1.))] for z in (-t/2, t/2)])
    F = []
    for j in range(k):
        (lo, hi), (lo2, hi2) = rows[j], rows[j+1]
        for q in range(3): F += [(hi[q], hi[q+1], hi2[q+1], hi2[q]), (lo[q], lo2[q], lo2[q+1], lo[q+1])]
        for T, q, s_ in ((TA[j], 0, -1), (TB[j], 3, 1)):
            f = []
            if T is None: f = [(lo[q], lo2[q], hi2[q], hi[q])]
            else: i = V(T, (Y[j]+Y[j+1])/2, R.uniform(-.3, .3)*t, 1.55); f = [(hi[q], i, hi2[q]), (lo[q], lo2[q], i), (lo[q], i, hi[q]), (lo2[q], hi2[q], i)]
            F += f if s_ > 0 else [g[::-1] for g in f]
    for j, s_ in ((0, 1), (k, -1)): lo, hi = rows[j]; F += [(lo[q], lo[q+1], hi[q+1], hi[q])[::s_] for q in range(3)]
    with tint(mb, col): mb.add(vs, F, [uv(r, u0+x/2.1, .08+.84*(y/w+.5)*.8+.1*z/t) for x, y, z in vs], cs, smooth=False)
def sh_F_plate(mb, pts, y0, y1, col, bev=.004, reg=None):
    """Piastra dal contorno (x, z) antiorario visto dal davanti; y0 = faccia davanti, y1 = dietro."""
    n = len(pts); cx, cz = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n; r = reg or W_PAINT[1]; R_ = max(math.hypot(x-cx, z-cz) for x, z in pts); q = 1-bev/R_; vs = []
    for y, s_ in ((y0, q), (y0+bev, 1), (y1-bev, 1), (y1, q)): vs += [(cx+(x-cx)*s_, y, cz+(z-cz)*s_) for x, z in pts]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)[::-1] for i in range(3) for j in range(n)]+[tuple(range(n)), tuple(3*n+j for j in range(n))[::-1]]
    with tint(mb, col): mb.add(vs, F, [uv(r, .5+.45*(x-cx)/R_, .5+.45*(z-cz)/R_) for x, y, z in vs], [.92]*n+[1.]*n+[.8]*2*n, smooth=False)
def sh_F_stud(mb, x, y, z, r=.011, col='#6A6866', ax='y'):
    """Borchia bombata: ax = y guarda verso -Y, z in su, x verso +X, X verso -X."""
    with put(mb, x, y, z, 0, 90 if ax == 'y' else 0, {'x': 90, 'X': -90}.get(ax, 0)): turn(mb, [(r, -.002, .6), (r, .002, .9), (r*.62, r*.55, 1.1), (0, r*.70, 1.2)], col, reg=PLASTER, n=8)
def sh_F_sheave(mb, x, y, z, r, rr, col='#77757C', t=None):
    """Puleggia ad asse Y: r = raggio dell'asse della corda, rr = raggio della corda; la gola e' vera."""
    t = t or rr*3.4; o, g = r+rr*.9, r-rr*.85
    with put(mb, x, y, z, 0, 90): turn(mb, [(0, -t/2, .7), (r*.30, -t/2-.003, .8), (r*.34, -t/2+.002, .5), (r*.80, -t/2+.002, .75), (o-.002, -t/2, .9), (o, -t/2+.003, 1), (g, -rr*.45, .5), (g, rr*.45, .5), (o, t/2-.003, 1), (o-.002, t/2, .9), (r*.80, t/2-.002, .75), (r*.34, t/2-.002, .5), (r*.30, t/2+.003, .9), (0, t/2, 1)], col, reg=PLASTER, n=26)
def sh_F_block(mb, R, x, z, r, rr, up=True, col='#7E5638'):
    """Bozzello ad asse Y: due guance di legno a uovo, puleggia vera in mezzo, staffa di ferro, perno e occhiello (up) sopra o sotto."""
    t = rr*3.4; g = t/2+.004; th = .022; a, b = r*1.02, r*1.62; O = [(x+a*math.cos(6.2832*i/22), z+b*math.sin(6.2832*i/22)*(1 if math.sin(6.2832*i/22)*(1 if up else -1) > 0 else .90)) for i in range(22)]
    sh_F_sheave(mb, x, 0, z, r, rr); [sh_F_plate(mb, O, *((-g-th, -g) if s_ < 0 else (g, g+th)), tuple_hex(col, R.uniform(.92, 1.08)), .006) for s_ in (-1, 1)]
    k = 1 if up else -1; e = z+k*(b+.022)
    for s_ in (-1, 1): Y = s_*(g+th+.004); sh_F_box(mb, R, (x, Y, z+k*b*.42), (r*.34, .008, b*1.22), sh_F_IR, 2, bev=.002); sh_F_stud(mb, x, Y-.004, z+k*b*.80, .008) if s_ < 0 else None; sh_F_box(mb, R, (x, s_*(g+th)*.55, z+k*(b+.010)), (r*.34, (g+th)*1.1, .012), sh_F_IR, 1, bev=.002)
    [turn_y_at(mb, (x, s_*(g+th+.002), z), r*.46, .010, tuple_hex(col, .72)) for s_ in (-1, 1)]; rod(mb, (x, -g-th-.020, z), (x, g+th+.014, z), r*.14, sh_F_IRL, n=10); sh_F_stud(mb, x, -g-th-.012, z, r*.24, sh_F_IRL)
    [sh_F_box(mb, R, (x, q, z-k*b*.86), (r*.5, .012, r*.16), tuple_hex(col, .8), 0, bev=.003) for q in (-g*.5, g*.5)]; ring_rod(mb, (x, 0, e+k*.014), .024, .0075, sh_F_IRL, 12, 'x'); return e
def sh_F_hook(mb, x, z, s=1., col='#54525A'):
    """Gancio di ferro forgiato appeso in (x, 0, z): gambo con spalla, pancia grossa, punta all'infuori. Alto .27 s."""
    pts = [(0, -.02), (0, -.07), (.004, -.105), (.052, -.145), (.062, -.200), (.018, -.246), (-.040, -.232), (-.066, -.188), (-.084, -.165)]; W = [.011, .013, .016, .020, .023, .022, .018, .012, .005]
    P = [Vector((x+s*a, 0, z+s*b)) for a, b in pts]; P = [P[0]]+P+[P[-1]*2-P[-2]]; vs, cs, m, k, n = [], [], 0, 4, 10; C_ = []; Q = []
    for i in range(len(pts)-1):
        a, b, c, d = P[i:i+4]
        for j in range(k): t = j/k; C_.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); Q.append(lerp(W[i], W[i+1], t)*s)
    C_.append(P[-2]); Q.append(W[-1]*s); m = len(C_)
    for i, p in enumerate(C_):
        T = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized(); N = Vector((0, 1, 0)); B = T.cross(N)
        for j in range(n): a = 6.2832*j/n; vs.append(p+(N*math.cos(a)*.82+B*math.sin(a))*Q[i]); cs.append(.82+.18*math.sin(a+.6))
    with tint(mb, col): mb.add(vs, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple((m-1)*n+j for j in range(n))], [uv(PLASTER, .4, .4)]*len(vs), cs)
    turn(mb, [(.013*s, -.075*s, .7), (.024*s, -.070*s, .9), (.024*s, -.055*s, 1), (.013*s, -.050*s, .9)], '#6A6866', (x, 0, z), PLASTER, 12); ring_rod(mb, (x, 0, z), .024*s, .009*s, col, 12, 'y')
def sh_F_tan(c1, r1, c2, r2, side):
    """Angolo (piano XZ) della normale alla tangente esterna fra due pulegge, dal lato dato (+1 sinistra andando da c1 a c2)."""
    dx, dz = c2[0]-c1[0], c2[1]-c1[1]; return math.atan2(dz, dx)+side*math.acos((r1-r2)/math.hypot(dx, dz))
def sh_F_arc(c, r, a0, a1, y=0., n=14): return [(c[0]+r*math.cos(lerp(a0, a1, i/n)), y, c[1]+r*math.sin(lerp(a0, a1, i/n))) for i in range(n+1)]
def sh_F_sky(mb, w, h, town=False):
    """Cielo dietro l'apertura, base in basso al centro: lo stesso vetro dei cieli delle altre finestre, cosi' segue l'ora del gioco. Guarda verso -Y."""
    view(mb, w, h, .62 if town else .20)
def sh_F_candle(mb, R, x, y, z, h=.15, r=.024, lit=True):
    """Candela grossa consumata: orlo irregolare, colate, pozza larga."""
    o = getattr(mb, 'cls', None); mb.cls = WAX; turn(mb, [(r*2.3, 0, .70), (r*2.1, .005, .88), (r*1.35, .009, .85), (r*1.04, .020, .84), (r*.98, h*.6, .95), (r*1.02, h, 1.12), (r*.72, h-.002, 1.15), (r*.55, h-.010, 1.2), (0, h-.012, 1.25)], '#EBDDB8', (x, y, z), PLASTER, 16, wob=.10, seed=x*9)
    for _ in range(6): a = R.uniform(0, 6.28); L = R.uniform(.25, .9)*h; c, s = math.cos(a), math.sin(a); tube(mb, [(x+r*.86*c, y+r*.86*s, z+h+.001), (x+r*1.05*c, y+r*1.05*s, z+h-.012), (x+r*1.05*c, y+r*1.05*s, z+h-L*.6), (x+r*1.07*c, y+r*1.07*s, z+h-L)], .0040, .0072, '#F0E4C2', 6, PLASTER, 3)
    mb.cls = o; rod(mb, (x, y, z+h-.014), (x, y, z+h+.008), .0018, '#2A211C', n=4)
    if lit: wick_flame(mb, x, y, z+h+.004, 1.4)
# ---------- stufa
def p_sh_iron_stove(R, pipe=3.0):
    """Stufa di ghisa del soppalco: bocca ad arco con griglia merlata, brace e fuoco, cenere accesa sotto, gambe arricciate, canna d'ottone brunito con anelli, bollitore e pentolino. pipe = quota della cima della canna."""
    mb = MB(); c, l = sh_F_IR, '#54525A'; w, d, z0, z1 = .78, .54, .235, .80; yf, yb = -.06-d, -.06; ym = (yf+yb)/2; y = yf
    sh_F_box(mb, R, (0, ym-.05, .03), (1.10, .86, .06), '#948A88', 0, bev=.016); [sh_F_box(mb, R, (x, ym-.05-.36, .062), (.30, .12, .012), q, 0, bev=.005) for x, q in ((-.35, '#A89C94'), (0, '#8E8480'), (.35, '#9C9290'))]
    for sx in (-1, 1):
        for sy in (-1, 1): X, Y = sx*(w/2-.05), ym+sy*(d/2-.05); tube(mb, [(X-sx*.02, Y, z0+.03), (X+sx*.025, Y+sy*.02, z0-.03), (X+sx*.015, Y+sy*.012, .13), (X+sx*.05, Y+sy*.03, .085), (X+sx*.085, Y+sy*.05, .082)], .040, .020, c, 9, PLASTER, 4); soft(mb, (X+sx*.075, Y+sy*.045, .060), (.075, .060, .036), l, 2.4, 0, 10, 6)
    sh_F_box(mb, R, (0, ym, z0-.005), (w+.05, d+.05, .045), l, 0, bev=.014); sh_F_box(mb, R, (0, ym, z0+.03), (w-.02, d-.02, .02), '#2E2624', 0)
    [sh_F_box(mb, R, (sx*(w/2-.015), ym, (z0+z1)/2), (.03, d-.02, z1-z0), c, 2, bev=.006) for sx in (-1, 1)]; sh_F_box(mb, R, (0, yb-.015, (z0+z1)/2), (w-.04, .03, z1-z0), '#332C2A', 2)
    for sx in (-1, 1): X = sx*(w/2+.004); [sh_F_box(mb, R, (X, ym+q, zz), (.014, a, b), l, 2, bev=.005) for q, zz, a, b in ((-.20, .52, .035, .44), (.20, .52, .035, .44), (0, .73, .40, .035), (0, .31, .40, .035))]; sh_F_box(mb, R, (X, ym, .52), (.010, .25, .27), l, 2, bev=.004); [sh_F_stud(mb, X+sx*.006, ym+a*.20, b, .011, '#77757C', 'x' if sx > 0 else 'X') for a in (-1, 1) for b in (.31, .73)]
    # fronte: piastra con la bocca ad arco vera
    r, zb, zs = .225, .335, .53; Q = [(-r, zb), (-r, (zb+zs)/2)]+[(r*math.cos(math.pi*(1-i/16)), zs+r*.86*math.sin(math.pi*(1-i/16))) for i in range(17)]+[(r, (zb+zs)/2), (r, zb)]; hw = w/2; vs, us, cs = [], [], []
    def rim(p):
        a, b = p; b = max(b, zb); dx, dz = a, b-zb
        if dz < 1e-6: return (math.copysign(hw, a), zb)
        k = min(hw/abs(dx) if abs(dx) > 1e-6 else 9e9, (z1-zb)/dz); return (dx*k, zb+dz*k)
    O = [rim(p) for p in Q]; i0 = min(range(len(O)), key=lambda i: math.hypot(O[i][0]+hw, O[i][1]-z1)); i1 = len(O)-1-i0; O[i0], O[i1] = (-hw, z1), (hw, z1); n = len(Q)
    for pts, Y, s_ in ((O, y, .95), (Q, y, .85), (Q, y+.045, .5)): vs += [(a, Y, b) for a, b in pts]; cs += [s_]*n; us += [uv(PLASTER, .5+a*.5, b*.5) for a, b in pts]
    with tint(mb, c): mb.add(vs, [f for i in range(n-1) for f in ((i, n+i, n+i+1, i+1), (n+i, 2*n+i, 2*n+i+1, n+i+1))], us, cs, smooth=False)
    sh_F_box(mb, R, (0, y+.018, (z0+zb)/2+.052), (w, .036, .040), c, 0, bev=.004); [sh_F_box(mb, R, (sx*.33, y+.018, z0+.035), (.12, .036, .05), c, 0, bev=.004) for sx in (-1, 1)]
    tube(mb, [(a*1.05, y-.006, b if i not in (0, n-1) else b-.005) for i, (a, b) in enumerate((q[0], zs+(q[1]-zs)*1.06 if q[1] > zs else q[1]) for q in Q)], .015, col='#77757C', n=8, reg=PLASTER, k=1); tube(mb, [(a*1.21, y-.002, b) for a, b in ((q[0], zs+(q[1]-zs)*1.20 if q[1] > zs else q[1]) for q in Q)], .007, col=l, n=6, reg=PLASTER, k=1)
    for sx in (-1, 1):
        with put(mb, sx*.320, y, .725, 0, 90): turn(mb, [(.048, -.003, .6), (.048, .008, .9), (.040, .014, 1), (.030, .008, .6), (.022, .012, .9), (.012, .020, 1.1), (0, .022, 1.2)], '#6A6866', reg=PLASTER, n=18)
        sh_F_box(mb, R, (sx*(hw-.022), y-.006, .53), (.032, .016, .48), l, 2, bev=.005)
    # griglia merlata
    yg = y-.012; [rod(mb, (x, yg, zb-.012), (x, yg, .505), .0085, sh_F_IRL, n=7) for x in (-.18, -.12, -.06, 0, .06, .12, .18)]; [rod(mb, (-r+.004, yg, z), (r-.004, yg, z), .0085, sh_F_IRL, n=7) for z in (.345, .405, .465)]; [sh_F_box(mb, R, (x, yg, .508), (.034, .020, .026), l, 2, bev=.004) for x in (-.18, -.12, -.06, 0, .06, .12, .18)]
    ring_rod(mb, (.275, y-.022, .50), .018, .005, sh_F_BR, 10, 'x'); sh_F_box(mb, R, (.275, y-.006, .52), (.030, .014, .05), sh_F_IRL, 2, bev=.004)
    # ripiano davanti, cassetto della cenere
    sh_F_box(mb, R, (0, y-.065, z0+.062), (w*.90, .13, .020), l, 0, bev=.007); rod(mb, (-w*.45, y-.130, z0+.066), (w*.45, y-.130, z0+.066), .013, '#6A6866', n=8); None
    sh_F_box(mb, R, (0, y+.16, .105), (.50, .26, .016), c, 0, bev=.004); [rod(mb, (x, y+.035, .112), (x, y+.035, z0-.02), .007, sh_F_IRL, n=6) for x in [-.24+.06*i for i in range(9)]]; [rod(mb, (-.245, y+.035, z), (.245, y+.035, z), .007, sh_F_IRL, n=6) for z in (.122, .175)]
    with put(mb, 0, y+.15, .128): embers(mb, R, .44, .19, 6, .058, 1.3)
    with put(mb, 0, ym-.03, .385): sh_F_box(mb, R, (0, 0, -.020), (w-.06, d-.06, .016), '#2E2624', 0); embers(mb, R, .46, .30, 11, .105, 1.3); flame(mb, R, .32, .13)
    for (a, b) in (((-.17, -.10, .440), (.12, .10, .47)), ((.17, -.08, .445), (-.10, .12, .49))): rod(mb, (a[0], ym+a[1], a[2]), (b[0], ym+b[1], b[2]), .036, '#3E2C24', .030, 9, W_PAINT[1])
    # piano, canna
    sh_F_box(mb, R, (0, ym, z1+.008), (w+.03, d+.03, .022), c, 0, bev=.006); sh_F_box(mb, R, (0, ym, z1+.036), (w+.10, d+.10, .038), l, 0, bev=.014); zt = z1+.055; py = ym+.10; r = .072; top = max(pipe, zt+.6)
    turn(mb, [(.150, 0, .6), (.150, .008, .9), (.118, .020, 1), (.098, .045, 1), (r+.004, .060, .8), (r, .062, .8)], '#6A6866', (0, py, zt), PLASTER, 24); m = max(2, round((top-zt)/.62)); Z = [lerp(zt+.05, top, i/m) for i in range(m+1)]
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        turn(mb, [(r+(.003 if i % 2 else 0), a, .44), (r+(.003 if i % 2 else 0), a+.06, .66), (r, (a+b)/2, .78), (r, b-.05, .62), (r, b, .42)], tuple_hex(sh_F_BR, 1.), (0, py, 0), PLASTER, 18); q = b if i < m-1 else b-.05
        turn(mb, [(r, q-.030, .5), (r+.012, q-.026, .8), (r+.012, q-.016, .9), (r+.005, q-.012, .7), (r+.018, q-.002, 1.1), (r+.018, q+.010, 1.1), (r+.005, q+.020, .7), (r, q+.024, .5)], sh_F_BR, (0, py, 0), PLASTER, 18)
    zk = zt+.62*.62; rod(mb, (r-.006, py, zk), (r+.055, py, zk), .006, sh_F_IRL, n=6); turn(mb, [(0, 0, .7), (.016, .002, 1), (.016, .010, 1), (0, .014, .9)], sh_F_BR, (r+.055, py, zk-.006), PLASTER, 10)
    with put(mb, -.245, ym-.10, zt, 160, s=1.12): kettle(mb, R, 0, 0, 0, '#6A6866')
    turn(mb, [(0, 0, .6), (.060, 0, .7), (.068, .015, .95), (.060, .085, 1), (.052, .100, .9), (.060, .108, 1), (.056, .114, 1), (.030, .130, 1), (.010, .134, .8), (.014, .146, 1), (0, .154, 1.1)], COPPER, (.265, ym-.05, zt), PLASTER, 16); tube(mb, [(.265+.062, ym-.05, zt+.08), (.265+.105, ym-.05, zt+.085), (.265+.10, ym-.05, zt+.030), (.265+.066, ym-.05, zt+.028)], .006, col=sh_F_BR, n=6, reg=PLASTER, k=4)
    return mb
# ---------- paranco
def p_sh_hoist(R, H=3.4):
    """Paranco del colmo: trave staffata, stelo d'ottone, bozzello doppio, rinvio e contrappeso; la corda e' una sola e passa nelle gole. z = 0 in alto, gancio a -H. Tutto nel piano XZ."""
    mb = MB(); rr = .0125; zb = -.20; sh_F_box(mb, R, (.14, 0, zb), (1.62, .17, .19), '#6E4A30', 0, bev=.020)
    for x in (-.52, .30): [sh_F_box(mb, R, (x, s_*.092, (zb-.105)/2), (.055, .010, abs(zb)+.105), sh_F_IR, 2, bev=.003) for s_ in (-1, 1)]; sh_F_box(mb, R, (x, 0, zb-.100), (.055, .19, .010), sh_F_IR, 1, bev=.003); [sh_F_stud(mb, x, -.097, z, .013) for z in (-.05, zb-.05)]
    # stelo d'ottone a cannocchiale
    turn(mb, [(0, -.42, .6), (.062, -.42, .7), (.070, -.405, 1), (.070, -.375, 1), (.056, -.365, .7), (.056, -.21, 1), (.062, -.205, .8), (.062, -.185, 1), (.046, -.178, .7), (.046, -.030, 1), (.075, -.024, .9), (.075, -.004, 1), (0, -.002, .8)], sh_F_BR, (0, 0, zb-.095), PLASTER, 24); ring_rod(mb, (0, 0, zb-.095-.445), .026, .009, sh_F_IRL, 12, 'y')
    U, ru = (0, zb-.095-.445-.05-.23), .110; L, rl = (0, -H+.57), .088; G, rg = (.80, zb-.235), .085
    sh_F_block(mb, R, *U, ru, rr); sh_F_block(mb, R, *L, rl, rr, False); sh_F_hook(mb, 0, -H+.351, 1.28)
    # rinvio sotto la trave
    sh_F_sheave(mb, G[0], 0, G[1], rg, rr); [sh_F_box(mb, R, (G[0], s_*.034, G[1]+.065), (.050, .010, .20), sh_F_IR, 2, bev=.003) for s_ in (-1, 1)]; rod(mb, (G[0], -.052, G[1]), (G[0], .052, G[1]), .013, sh_F_IRL, n=10); sh_F_box(mb, R, (G[0], 0, zb-.101), (.17, .15, .012), sh_F_IR, 0, bev=.003); [sh_F_stud(mb, G[0]+s_*.06, -.079, zb-.101, .009) for s_ in (-1, 1)]
    # corda: attacco sotto il bozzello alto, giu' a destra, sotto la puleggia bassa, su a sinistra, sopra quella alta, rinvio, contrappeso
    zc = max(-H*.60, L[1]+.35); a1 = sh_F_tan(L, rl, U, ru, 1); a2 = sh_F_tan(U, ru, G, rg, 1); be = (.045, 0, U[1]-ru*1.62-.020)
    P = [be, (rl, 0, L[1])]+sh_F_arc(L, rl, 0, a1-2*math.pi if a1 > 0 else a1, n=16)+sh_F_arc(U, ru, a1 % (2*math.pi), a2, n=18)+sh_F_arc(G, rg, a2, 0, n=12)+[(G[0]+rg, 0, zc+.03)]; sh_F_cord(mb, P, rr, step=.024)
    sh_F_knot(mb, (.045, 0, be[2]-.03), rr, ax='z'); ring_rod(mb, (.045, 0, be[2]+.010), .020, .006, sh_F_IRL, 10, 'y')
    x = G[0]+rg; ring_rod(mb, (x, 0, zc+.008), .024, .008, sh_F_IRL, 12, 'y'); sh_F_knot(mb, (x, 0, zc+.052), rr, ax='z')
    turn(mb, [(0, -.40, .5), (.074, -.40, .6), (.086, -.385, .9), (.088, -.300, .95), (.076, -.292, .5), (.076, -.286, .5), (.088, -.278, 1), (.088, -.190, .95), (.076, -.182, .5), (.076, -.176, .5), (.088, -.168, 1), (.084, -.085, 1), (.060, -.060, 1), (.026, -.045, .9), (.020, -.020, 1), (0, -.016, 1)], '#4A4746', (x, 0, zc), PLASTER, 24)
    # cima di manovra: giro sulla trave, penzola sfilacciata
    x = -.30; sh_F_cord(mb, [(x, -.098, zb+.10), (x, -.100, zb-.10), (x, 0, zb-.108), (x, .100, zb-.10), (x, .100, zb+.10), (x, 0, zb+.108)], .010, closed=True); sh_F_cord(mb, [(x+.024, -.098, zb+.10), (x+.024, -.100, zb-.10), (x+.024, 0, zb-.108), (x+.024, .100, zb-.10), (x+.024, .100, zb+.10), (x+.024, 0, zb+.108)], .010, closed=True)
    sh_F_knot(mb, (x+.012, -.112, zb-.02), .010, ax='z'); z = zb-.62; sh_F_cord(mb, [(x+.012, -.118, zb-.02), (x+.008, -.116, zb-.20), (x+.016, -.112, zb-.42), (x+.012, -.112, z)], .010); sh_F_fray(mb, R, (x+.012, -.112, z), .010); return mb
# ---------- balle di carta
def p_sh_paper_bale(R, w=.66, d=.46, h=.40, col=None):
    """Balla di carta: fogli impilati a risme, bordi mossi, corde doppie che stringono davvero e nodo sopra."""
    mb = MB(); a, b = w/2, d/2; K = max(8, round(h/.031)); nx, ny = max(6, round(w/.08)), max(4, round(d/.08)); sd = R.uniform(0, 40); XB = (-w*.27, w*.27); zh = h*.52; c0 = col or R.choice(sh_F_PAP[:3])
    B = [(-1+2*i/nx, -1) for i in range(nx)]+[(1, -1+2*i/ny) for i in range(ny)]+[(1-2*i/nx, 1) for i in range(nx)]+[(-1, 1-2*i/ny) for i in range(ny)]; n = len(B)
    def at(u, v, z, off):
        x, y = u*a, v*b; k = 1-.030*(abs(u*v)**5); x, y = x*k, y*k; sq = min(1, abs(x-XB[0])/.055, abs(x-XB[1])/.055); t = 4*(z/h)*(1-z/h); off += .012*t+.010*n3((x*4, y*4, z*5+sd), 1.4)-.012*(1-sq)*(abs(v) > .99); off -= .010*max(0, 1-abs(z-zh)/.045)
        zz = z+(.010*n3((x*3+sd, y*3, z*2), 1.3)-.012*(1-sq)*max(0, z/h*2-1)-.018*max(abs(u), abs(v))**6*max(0, z/h*4-3))*(1 if z > 0 else 0); return (x+(off if u > .99 else -off if u < -.99 else 0), y+(off if v > .99 else -off if v < -.99 else 0), max(0., zz))
    vs, cs, F = [], [], []; h0 = h-.012; rows = []
    ZK = [0]+sorted((k+R.uniform(-.28, .28))/K for k in range(1, K))+[1]
    for k in range(K):
        q = R.uniform(-.005, .006); s_ = R.uniform(.84, 1.06)
        for t, o, e in ((0.03, q-.006, .52), (.22, q, s_), (.92, q+.001, s_*1.04)): rows.append((h0*lerp(ZK[k], ZK[k+1], t), o, e))
    for z, o, e in rows: vs += [at(u, v, z, o) for u, v in B]; cs += [(e, e*.985, e*.95)]*n
    m = len(rows); F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]
    def cap(z, base, up):
        g = 5; i0 = len(vs)
        for r_ in range(1, g+1): q = 1-r_/g*.999; vs.extend(at(u*q, v*q, z, 0) for u, v in B); cs.extend([1.02 if up else .6]*n)
        rg = [base]+[i0+n*i for i in range(g)]
        for p, q in zip(rg, rg[1:]): F.extend(((p+j, p+(j+1) % n, q+(j+1) % n, q+j) if up else (p+j, q+j, q+(j+1) % n, p+(j+1) % n)) for j in range(n))
    cap(h, (m-1)*n, True); cap(0, 0, False)
    with tint(mb, c0): mb.add(vs, F, [uv(PLASTER, .3+.3*(x/w+.5), .3+.3*((y+z)/(d+h)+.5)) for x, y, z in vs], cs, smooth=False)
    # corde doppie
    r = .0075; ro = .012; rc = lambda x0, y0: [(sx*(x0-.03*(1-math.cos(t))), sy*(y0-.03*(1-math.sin(t)))) for sx, sy, T in ((1, -1, (0, .8, 1.57)), (1, 1, (1.57, .8, 0)), (-1, 1, (0, .8, 1.57)), (-1, -1, (1.57, .8, 0))) for t in T]
    def loop(ax, p):
        out = []; S = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
        A, Bz = (b+ro, (0, h)) if ax == 'x' else (a+ro, None)
        if ax == 'x':
            for y, z in ((-b*.96, .002), (0, .004), (b*.96, .002), (b+.006, .03), (b+ro, h*.3), (b+ro, h*.7), (b+.006, h-.035), (b*.93, h-.002), (b*.5, h+.001), (0, h+.002), (-b*.5, h+.001), (-b*.93, h-.002), (-b-.006, h-.035), (-b-ro, h*.7), (-b-ro, h*.3), (-b-.006, .03)): out.append((p, y, max(z, r)))
        else:
            for x, y in ((-a*.9, -b-ro), (-a*.3, -b-ro-.004), (a*.3, -b-ro-.004), (a*.9, -b-ro), (a+.004, -b*.96), (a+ro+.002, -b*.7), (a+ro+.004, b*.7), (a+.004, b*.96), (a*.9, b+ro), (-a*.9, b+ro), (-a-.004, b*.96), (-a-ro-.004, b*.7), (-a-ro-.002, -b*.7), (-a-.004, -b*.96)): out.append((x, y, p))
        return out
    for x in XB: [sh_F_cord(mb, loop('x', x+s_*.010), r, '#A07A48', .050, 2, True, .8) for s_ in (-1, 1)]
    [sh_F_cord(mb, loop('z', zh+s_*.010), r, '#A07A48', .050, 2, True, .8) for s_ in (-1, 1)]
    x = XB[0]; sh_F_knot(mb, (x, -.02, h+.010), r*1.3, '#A07A48', 'y'); [tube(mb, [(x, -.02, h+.014), (x+s_*.045, -.05, h+.024), (x+s_*.075, -.07+.03*s_, h+.006)], r*.8, r*.6, '#A07A48', 5, PLASTER, 3) for s_ in (-1, 1)]
    # qualche foglio che sporge
    for _ in range(3):
        s_ = R.choice((-1, 1)); x0 = R.uniform(-.8, .5)*a; ww = R.uniform(.08, .16); z = h*R.uniform(.25, .85); e = R.uniform(.018, .045); dr = R.uniform(.005, .025); f = lambda u, v, s_=s_, x0=x0, ww=ww, z=z, e=e, dr=dr: Vector((x0+ww*u+.02*v, s_*(b-.02+(e+.032)*v*(1-.35*u)), z-dr*v*v))
        with tint(mb, R.choice(sh_F_PAP)): sh_F_leaf(mb, f, 2, 3, .0015)
    return mb
def p_sh_bale_stack(R):
    """Pila di cinque balle varie: tre a terra, due sopra, storte come le ha lasciate il facchino. Schiena verso y = 0."""
    mb = MB()
    for w, d, h, x, y, z, a, c in ((.74, .50, .42, -.42, -.31, 0, 2, '#D2BD90'), (.62, .48, .36, .34, -.30, 0, -4, '#C6AE7E'), (.56, .40, .30, -.18, -.80, 0, 7, '#DCCBA2'), (.70, .46, .38, -.36, -.30, .425, -5, '#D8C598'), (.50, .38, .27, .36, -.29, .365, 9, '#CDB689')): merge(mb, p_sh_paper_bale(R, w, d, h, c), x, y, z, a)
    for x, y, a in ((.34, -.74, 20), (.52, -.86, -35), (-.62, -.84, 60)):
        with put(mb, x, y, .010, a), tint(mb, R.choice(sh_F_PAP)): sh_F_leaf(mb, lambda u, v: Vector(((u-.5)*.21, (v-.5)*.29, .012*(2*u-1)**2*(v)+.006*math.sin(v*5+a))), 4, 4, .0015)
    return mb
# ---------- porta di carico
def p_sh_hoist_door(R):
    """Porta di carico in quota: telaio, cielo del crepuscolo coi tetti, ante aperte in fuori, piattaforma su mensole con due balle, galloccia e corde. Muro a y = 0; z = 0 e' il piano della piattaforma."""
    mb = MB(); hw, hh = .58, 1.36
    with put(mb, 0, -.014, .0): sh_F_sky(mb, 2*hw+.02, hh+.02, True)
    [sh_F_box(mb, R, (sx*(hw+.085), -.095, (hh+.0)/2-.06), (.17, .19, hh+.34), sh_F_w(R), 2, bev=.018) for sx in (-1, 1)]; sh_F_box(mb, R, (0, -.105, hh+.085), (2*hw+.62, .22, .18), '#6E4A30', 0, bev=.022); sh_F_box(mb, R, (0, -.13, hh+.19), (2*hw+.70, .27, .035), '#5E3E28', 0, bev=.008)
    sh_F_box(mb, R, (0, -.05, hh-.055), (2*hw, .06, .11), '#4E3424', 0, bev=.010); [sh_F_box(mb, R, (x, -.115, hh-.018), (.17, .13, .024), sh_F_w(R, .8), 1, bev=.004) for x in (-.47, -.28, -.09, .10, .29, .48)]
    for sx in (-1, 1):                                                                                # ante viste di taglio, aperte in fuori
        for i, (a, b) in enumerate(((.565, .535), (.53, .50), (.495, .465))): sh_F_box(mb, R, (sx*(a+b)/2, -.135+.038*i, .62), (.036, .034, 1.18), sh_F_w(R, .86), 2, bev=.005)
        [seg(mb, R, (sx*.560, -.160, z), (sx*.468, -.052, z), (.012, .045), sh_F_IR, .003) for z in (.25, 1.02)]
        seg(mb, R, (sx*(hw+.02), -.20, hh-.02), (sx*(hw-.20), -.18, hh-.44+.1*(sx < 0)), (.045, .05), sh_F_w(R), .008) if sx < 0 else None
        [sh_F_brace(mb, R, (sx*(hw+.085), -.12, hh-.32), (sx*(hw+.085), -.12, hh-.02), (sx*(hw+.36), -.12, hh+.03), (.06, .08), '#5E3E28', 5)]
    # piattaforma
    W, D = .98, 1.02; [sh_F_box(mb, R, (sx*(W-.09), -D/2, -.125), (.13, D-.02, .15), '#6E4A30', 1, bev=.018) for sx in (-1, 1)]; sh_F_box(mb, R, (0, -D+.065, -.125), (2*W+.06, .13, .16), '#7E5638', 0, bev=.020); sh_F_box(mb, R, (0, -.075, -.135), (2*W+.30, .15, .19), '#6E4A30', 0, bev=.020); sh_F_box(mb, R, (0, -.52, -.13), (2*W-.30, .10, .11), '#5E3E28', 0, bev=.014)
    y = -D-.035; k = 0
    while y < -.03: q = min(R.uniform(.12, .17), -.005-y); e = R.uniform(-.02, .035); (sh_F_box(mb, R, (e/2, y+q/2, -.024+R.uniform(-.003, .003)), (2*W+.02+e, q-.008, .048), sh_F_w(R), 0, bev=.009) if k != 2 else ([sh_F_snap_at(mb, R, (-W, y+q/2, -.024), 0, 1.16, q-.008, .046), sh_F_snap_at(mb, R, (W+.02, y+q/2, -.024), 180, .70, q-.008, .046)])); y += q; k += 1
    for sx in (-1, 1):
        X = sx*(W-.09); sh_F_box(mb, R, (X, -.075, -.56), (.13, .15, .72), '#6E4A30', 2, bev=.016); sh_F_brace(mb, R, (X, -.11, -.84), (X, -.22, -.34), (X, -D+.20, -.18), (.12, .11), '#7E5638', 7); sh_F_stud(mb, X, -.152, -.80, .018)
        Xo = sx*(W+.005); sh_F_box(mb, R, (Xo-sx*.045, -D-.008, -.125), (.15, .012, .11), sh_F_IR, 0, bev=.003); sh_F_box(mb, R, (Xo+sx*.029, -D+.06, -.125), (.012, .15, .11), sh_F_IR, 1, bev=.003); [sh_F_stud(mb, Xo-sx*q, -D-.014, -.125, .013) for q in (0., .085)]; [tube(mb, [(Xo-sx*.045-.045, -D-.012, -.02), (Xo-sx*.045-.035, -D-.020, .050), (Xo-sx*.045+.035, -D-.020, .050), (Xo-sx*.045+.045, -D-.012, -.02)], .011, col=sh_F_IRL, n=7, reg=PLASTER, k=4)]
    merge(mb, p_sh_paper_bale(R, .60, .44, .40, '#D2BD90'), -.30, -.48, .004, 3); merge(mb, p_sh_paper_bale(R, .52, .42, .33, '#DCCBA2'), .30, -.46, .004, -5)
    # galloccia con la corda e due cime che scavalcano il bordo
    x = .76; sh_F_box(mb, R, (x, -.70, .018), (.09, .20, .030), '#5E3E28', 1, bev=.006); [sh_F_box(mb, R, (x, -.70+s_*.03, .055), (.035, .025, .06), sh_F_IR, 2, bev=.004) for s_ in (-1, 1)]; rod(mb, (x, -.82, .085), (x, -.58, .085), .015, sh_F_IR, n=9)
    sh_F_cord(mb, [(x+.035*math.sin(t*2)*(1), -.70+.075*math.cos(t), .108+.004*t/2+.012*math.sin(2*t+.8)) for t in [i*.45 for i in range(44)]], .010, step=.030)
    for x, z, y0 in ((-.12, -.92, -.76), (.16, -.62, -.78)): sh_F_cord(mb, [(x-.05, y0+.10, .013), (x-.02, y0, .013), (x, -D-.02, .013), (x+.002, -D-.052, .002), (x+.004, -D-.060, -.03), (x, -D-.058, -.25), (x+.006, -D-.055, z)], .011); sh_F_fray(mb, R, (x+.006, -D-.055, z), .011) if x < 0 else (sh_F_knot(mb, (x+.006, -D-.055, z), .013, ax='z'), sh_F_fray(mb, R, (x+.006, -D-.055, z-.02), .010, L=.06))
    return mb
def sh_F_snap_at(mb, R, p, rz, L, w, t, ry=0, rx=0, col=None, **k):
    with put(mb, *p, rz, rx, ry): sh_F_snap(mb, R, L, w, t, col or sh_F_w(R), **k)
# ---------- buco nel pavimento
def p_sh_broken_floor(R, w=1.3, d=1.0):
    """Buco nel pavimento: assito che copre il bordo, assi spezzate, travetti e buio. Vuole un vano w x d nel pavimento della stanza (vale_room hole); scende a -0.95. L'assito sporge .26 oltre il vano."""
    mb = MB(); m = .26; D = .95; X, Y = w/2, d/2; dk = '#3A281C'
    # vano: tavole scure che si spengono nel nero
    for (ax, ay), (bx, by) in (((-X, Y), (X, Y)), ((X, Y), (X, -Y)), ((X, -Y), (-X, -Y)), ((-X, -Y), (-X, Y))):
        L = math.hypot(bx-ax, by-ay); ox, oy = -(by-ay)/L*.004, (bx-ax)/L*.004; n = round(L/.16); r = R.choice(WOODS)
        with tint(mb, '#0A0808'): quad(mb, [(ax+ox-oy*2, ay+oy+ox*2, -D), (bx+ox+oy*2, by+oy-ox*2, -D), (bx+ox+oy*2, by+oy-ox*2, 0), (ax+ox-oy*2, ay+oy+ox*2, 0)], PLASTER, .3)
        for i in range(n):
            t0, t1 = i/n, (i+1)/n-.004; s_ = R.uniform(.8, 1.1); P = [(lerp(ax, bx, t), lerp(ay, by, t)) for t in (t0, t1)]
            with tint(mb, dk): mb.add([(*P[q], z) for z in (-D, -D*.62, -.30, .002) for q in (0, 1)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(3)], [uv(r, .1+.2*j, .1+.8*q) for j in range(4) for q in (0, 1)], [c*s_ for c in (.02, .10, .55, .95) for _ in (0, 1)], smooth=False)
    with tint(mb, '#0A0808'): quad(mb, [(-X, -Y, -D+.01), (X, -Y, -D+.01), (X, Y, -D+.01), (-X, Y, -D+.01)], PLASTER, .3)
    # travetti: due interi, uno schiantato
    for x, br in ((-X*.62, 0), (X*.06, 1), (X*.68, 0)):
        if not br: sh_F_box(mb, R, (x, 0, -.115), (.095, d+.04, .15), sh_F_w(R, .72), 1, bev=.012)
        else: sh_F_snap_at(mb, R, (x, -Y-.01, -.10), 90, d*.46, .10, .14, 9, col=sh_F_w(R, .82), dep=.16); sh_F_snap_at(mb, R, (x, Y+.01, -.10), -90, d*.30, .10, .14, 6, col=sh_F_w(R, .82), dep=.14)
    sh_F_box(mb, R, (0, -Y+.05, -.33), (w, .09, .13), '#4A3222', 0, bev=.012); seg(mb, R, (X*.75, Y-.05, -.24), (-X*.2, -Y+.12, -.72), (.10, .10), '#4A3222', .012)
    # assito: file lungo X, quelle sul vano spezzate ai due lati
    rows = []                                                                                        # i giunti cadono 3 cm dentro il vano, cosi' il bordo del pavimento non si vede mai
    for a, b in ((-Y-m, -Y+.03), (-Y+.03, Y-.03), (Y-.03, Y+m)):
        n = max(2, round((b-a)/.150)); c = [a]+[lerp(a, b, i/n)+R.uniform(-.014, .014) for i in range(1, n)]+[b]; rows += [(u, v-u, a > -Y-m and b < Y) for u, v in zip(c, c[1:])]
    for y, q, mid in rows:
        c = y+q/2; z = .012+R.uniform(-.002, .004); e0, e1 = -X-m-R.uniform(-.03, .06), X+m+R.uniform(-.03, .06)
        if not mid: x = R.uniform(-.3, .3); [sh_F_box(mb, R, ((a+b)/2, c, z), (b-a-.005, q-.007, .032), sh_F_w(R), 0, bev=.007) for a, b in ((e0, x), (x, e1))]; continue
        u = abs(c)/Y; k = .06+.22*u**2; a, b = -X+R.uniform(.03, .10)+k*w*.6, X-R.uniform(.03, .10)-k*w*.6; g = R.uniform(-2.2, 0); sh_F_snap_at(mb, R, (e0, c, z), 0, a-e0, q-.007, .032, 0, dep=.13); sh_F_snap_at(mb, R, (e1, c, z), 180, e1-b, q-.007, .032, 0, dep=.13)
        for x in (e0+.05, e1-.05): [turn(mb, [(.007, 0, .6), (.006, .003, 1), (0, .004, 1)], '#54525A', (x, c+s_*q*.28, z+.0155), PLASTER, 6) for s_ in (-1, 1)]
    # assi cadute dentro, di traverso
    with put(mb, -X*.70, -Y*.62, -.075, 24, 6, -5): sh_F_snap(mb, R, w*.62, .135, .034, '#8A6038', dep=.13)
    with put(mb, X*.92, -Y*.75, -.04, 142, -8, 14): sh_F_snap(mb, R, w*.66, .125, .034, '#7E5638', dep=.16)
    with put(mb, X*.25, Y*.95, -.02, -72, 0, 38): sh_F_snap(mb, R, d*.62, .115, .032, '#74502F', dep=.13)
    with put(mb, -X*.15, -Y-.16, .046, 12, 0, 0): sh_F_snap(mb, R, .46, .10, .026, '#8A6038', a=True, dep=.09)
    for _ in range(16):
        a = R.uniform(0, 6.283); f = R.uniform(1.10, 1.38)
        with put(mb, X*f*math.cos(a), Y*f*math.sin(a), .037, R.uniform(0, 360)): L = R.uniform(.04, .11); t = R.uniform(.004, .010); mb_c = R.choice(('#B08656', '#9A7044', '#8A6038')); tube(mb, [(0, 0, 0), (L*.5, t, .002), (L, 0, 0)], t*.7, t*.1, mb_c, 4, W_PAINT[1], 1)
    return mb
# ---------- forziere
def p_sh_iron_chest(R, w=.64, d=.42, h=.27):
    """Forziere piccolo di rovere e ferro: coperchio a spioventi, fasce chiodate, angolari, toppa e lucchetto, maniglie. Al centro; davanti a -Y."""
    mb = MB(); X, Y = w/2, d/2; c, l = sh_F_IR, sh_F_IRL; z0 = .035; zt = z0+h; g = .010
    sh_F_box(mb, R, (0, 0, z0/2+.012), (w-.03, d-.03, z0), '#4E3424', 0); k = 3
    for i in range(k): z = z0+h*(i+.5)/k; [sh_F_box(mb, R, (0, s_*(Y-.012), z), (w-.012, .024, h/k-.003), sh_F_w(R), 0, bev=.005) for s_ in (-1, 1)]; [sh_F_box(mb, R, (s_*(X-.012), 0, z), (.024, d-.03, h/k-.003), sh_F_w(R), 1, bev=.005) for s_ in (-1, 1)]
    P = [(-Y, zt+.012), (-Y*.93, zt+.075), (-Y*.60, zt+.150), (Y*.60, zt+.150), (Y*.93, zt+.075), (Y, zt+.012)]
    def strip(x, ww, t, o, col, bev=.004):
        for (a, b), (a2, b2) in zip(P, P[1:]):
            v = Vector((0, a2-a, b2-b)); nr = Vector((0, -v.z, v.y)).normalized(); mid = Vector((x, (a+a2)/2, (b+b2)/2))+nr*o; mb_M = Matrix.Rotation(math.atan2(v.z, v.y), 4, 'X'); sh_F_box(mb, R, mid, (ww, v.length+t*.9, t), col() if callable(col) else col, 0 if ww > .2 else 1, mb_M, bev)
    for (a, b), (a2, b2) in zip(P, P[1:]):
        v = Vector((0, a2-a, b2-b)); q = 1 if v.length < .13 else 2; M = Matrix.Rotation(math.atan2(v.z, v.y), 4, 'X'); nr = Vector((0, -v.z, v.y)).normalized()
        for i in range(q): sh_F_box(mb, R, Vector((0, lerp(a, a2, (i+.5)/q), lerp(b, b2, (i+.5)/q)))-nr*.010, (w-.012, v.length/q-.003, .020), sh_F_w(R), 0, M, .005)
    for s_ in (-1, 1): y0, y1 = (-X+.004, -X+.030) if s_ < 0 else (X-.030, X-.004); o = mb.M.copy(); mb.M = o @ Matrix.Rotation(math.pi/2, 4, 'Z'); sh_F_plate(mb, [(a*.97, b-.012) for a, b in P[::-1]][::-1] if False else [(a*.97, b-.008) for a, b in (P[0], P[5], P[4], P[3], P[2], P[1])], -y1, -y0, sh_F_w(R), .003); mb.M = o
    # ferri: base, orlo, fasce
    for z, q in ((z0+.020, .040), (zt-.016, .030), (zt+.018, .028)):
        [sh_F_box(mb, R, (0, s_*(Y+.003), z), (w+.020, .010, q), c, 0, bev=.003) for s_ in (-1, 1)]; [sh_F_box(mb, R, (s_*(X+.003), 0, z), (.010, d+.012, q), c, 1, bev=.003) for s_ in (-1, 1)]
    for x in (-X+.022, -w*.17, w*.17, X-.022):
        q = .044 if abs(x) > w*.3 else .032; [sh_F_box(mb, R, (x, s_*(Y+.004), z0+h/2), (q, .009, h-.02), c, 2, bev=.003) for s_ in (-1, 1)]; strip(x, q, .009, .004, c, .003); [sh_F_stud(mb, x, -Y-.009, z, .0075, '#77757C') for z in (z0+.020, z0+h*.40, z0+h*.66, zt-.014, zt+.020)]; [sh_F_stud(mb, x, y, zt+.158, .0075, '#77757C', 'z') for y in (-Y*.42, 0, Y*.42)]
    for s_ in (-1, 1):
        [sh_F_box(mb, R, (s_*(X+.004), y, z0+h/2), (.009, .040, h-.02), c, 2, bev=.003) for y in (-Y+.020, Y-.020)]; [sh_F_stud(mb, s_*(X+.009), y, z, .0075, '#77757C', 'x' if s_ > 0 else 'X') for y in (-Y+.020, Y-.020) for z in (z0+.020, z0+h*.5, zt-.014)]
        [sh_F_box(mb, R, (s_*(X+.008), y, z0+h*.60), (.014, .028, .040), l, 2, bev=.004) for y in (-.062, .062)]; tube(mb, [(s_*(X+.014), -.062, z0+h*.60), (s_*(X+.030), -.060, z0+h*.50), (s_*(X+.034), -.035, z0+h*.36), (s_*(X+.034), .035, z0+h*.36), (s_*(X+.030), .060, z0+h*.50), (s_*(X+.014), .062, z0+h*.60)], .0075, col='#6A6866', n=7, reg=PLASTER, k=4)
    # toppa, cerniera a linguetta e lucchetto
    sh_F_plate(mb, [(-.044, zt-.115), (0, zt-.140), (.044, zt-.115), (.050, zt-.050), (.040, zt+.004), (-.040, zt+.004), (-.050, zt-.050)], -Y-.018, -Y-.004, l, .003, PLASTER); sh_F_box(mb, R, (0, -Y-.020, zt-.012), (.040, .010, .080), '#6A6866', 2, bev=.004); [sh_F_stud(mb, x, -Y-.018, z, .006, '#8C9296') for x, z in ((-.036, zt-.010), (.036, zt-.010), (-.034, zt-.105), (.034, zt-.105))]
    ring_rod(mb, (0, -Y-.030, zt-.028), .014, .0045, l, 10, 'x'); z = zt-.088
    tube(mb, [(-.019, -Y-.036, z+.014), (-.019, -Y-.036, z+.042), (-.010, -Y-.036, z+.060), (.010, -Y-.036, z+.060), (.019, -Y-.036, z+.042), (.019, -Y-.036, z+.014)], .0050, col='#8C9296', n=7, reg=PLASTER, k=3); sh_F_plate(mb, [(-.026, z-.032), (0, z-.042), (.026, z-.032), (.031, z), (.028, z+.018), (-.028, z+.018), (-.031, z)], -Y-.050, -Y-.024, sh_F_BR, .004, PLASTER)
    with put(mb, 0, -Y-.050, z-.002, 0, 90): turn(mb, [(.0085, -.001, .5), (.0085, .0010, .5), (0, .0012, .5)], '#1E1614', reg=PLASTER, n=10)
    sh_F_box(mb, R, (0, -Y-.0508, z-.014), (.006, .002, .018), '#1E1614', 2, bev=.0005); return mb
# ---------- mensola con le candele
def p_sh_candle_nook(R, w=.62):
    """Mensola grossa con candele accese di altezze diverse, pozze e colate di cera oltre il bordo, piattino d'ottone. Muro a y = 0; z = 0 e' il piano."""
    mb = MB(); D = .23; sh_F_box(mb, R, (0, -.018, -.115), (w*.82, .036, .16), '#5E3E28', 0, bev=.010); sh_F_box(mb, R, (0, -D/2, -.024), (w, D, .048), '#7E5638', 0, bev=.012); sh_F_stud(mb, -w*.34, -.036, -.13, .012); sh_F_stud(mb, w*.34, -.036, -.13, .012)
    for sx in (-1, 1): x = sx*w*.30; sh_F_box(mb, R, (x, -.050, -.140), (.050, .040, .18), '#6E4A30', 2, bev=.008); sh_F_brace(mb, R, (x, -.060, -.225), (x, -.085, -.105), (x, -D+.035, -.055), (.044, .036), '#6E4A30', 5)
    C_ = ((-.215, -.115, .115, .024), (-.135, -.085, .185, .026), (-.075, -.150, .070, .022), (.095, -.080, .145, .025), (.170, -.140, .055, .027))
    for x, y, h, r in C_: sh_F_candle(mb, R, x*w/.62, y, .0, h, r)
    candle(mb, R, .245*w/.62, -.075, .0, .10)
    o = getattr(mb, 'cls', None); mb.cls = WAX
    for x, y, a, b in ((-.150, -.120, .19, .13), (-.090, -.196, .15, .085), (.135, -.120, .15, .13), (.170, -.198, .13, .080)): soft(mb, (x*w/.62, y, -.004), (a, b, .017), '#E9DAB4', 2.2, .22, 16, 6)
    for x, L in ((-.115, .070), (-.088, .125), (-.066, .050), (-.040, .032), (.142, .090), (.166, .048), (.186, .120), (.204, .035)):
        x *= w/.62; r = R.uniform(.0045, .0095); tube(mb, [(x, -D+.016, .003), (x, -D+.002, .004), (x, -D-.002, -.008), (x+R.uniform(-.003, .003), -D-.002, -L*.6), (x+R.uniform(-.003, .003), -D-.0015, -L)], r*1.35, r*.65, '#F0E4C2', 7, PLASTER, 4); soft(mb, (x, -D-.0025, -L-r*1.3), (r*1.7, r*1.6, r*2.6), '#F0E4C2', 2, 0, 7, 6)
    mb.cls = o; return mb
# ---------- finestra a lamelle
def p_sh_louvre_window(R, w=1.3, h=1.5):
    """Finestra a due ante di lamelle inclinate: dietro il blu del crepuscolo, asta di comando, cardini, lamella saltata. Muro a y = 0; z = 0 e' il filo basso del davanzale."""
    mb = MB(); t = .11; ix, z0, z1 = w/2-t, t, h-t
    with put(mb, 0, -.012, z0-.02): sh_F_sky(mb, 2*ix+.04, z1-z0+.04)
    [sh_F_box(mb, R, (sx*(w/2-t/2), -.075, h/2), (t, .15, h-.02), sh_F_w(R), 2, bev=.016) for sx in (-1, 1)]; sh_F_box(mb, R, (0, -.080, h-t/2), (w+.10, .17, t), '#6E4A30', 0, bev=.018); sh_F_box(mb, R, (0, -.105, t/2-.01), (w+.12, .21, t-.02), '#7E5638', 0, bev=.018)
    f = .062; zz0, zz1 = z0+f, z1-f; n = max(6, round((zz1-zz0)/.080)); p = (zz1-zz0)/n; gone = {(1, n-4)}; slack = {(0, 3): 7, (1, n-7): -5}
    for a, (x0, x1) in enumerate(((-ix+.004, -.003), (.003, ix-.004))):
        c = sh_F_WD[a]; [sh_F_box(mb, R, (x, -.090, (z0+z1)/2), (f, .055, z1-z0-.006), c, 2, bev=.009) for x in (x0+f/2, x1-f/2)]; [sh_F_box(mb, R, ((x0+x1)/2, -.090, z), (x1-x0-2*f+.01, .050, f), c, 0, bev=.008) for z in (z0+f/2, z1-f/2)]; L = x1-x0-2*f; xm = (x0+x1)/2
        for i in range(n):
            z = zz0+p*(i+.5)
            if (a, i) in gone:
                with put(mb, x0+f, -.088, z, 0, 32): sh_F_snap(mb, R, L*.34, .072, .013, '#7E5638', dep=.06)
                continue
            sh_F_box(mb, R, (xm, -.088, z), (L+.012, .076, .013), sh_F_w(R, 1.05), 0, Matrix.Rotation(math.radians(slack.get((a, i), 0)), 4, 'Y') @ Matrix.Rotation(math.radians(32+R.uniform(-2, 2)), 4, 'X'), .004)
        rod(mb, (xm, -.128, zz0+.02), (xm, -.128, zz1-.03), .007, '#5E3E28', n=7, reg=W_PAINT[1]); [ring_rod(mb, (xm, -.122, zz0+p*(i+.5)-.018), .009, .002, sh_F_IR, 6, 'x') for i in range(0, n, 2)]; soft(mb, (xm, -.128, zz0-.012), (.022, .022, .034), sh_F_BR, 2, 0, 9, 6)
        o = x0 if a == 0 else x1; s_ = 1 if a == 0 else -1
        for z in (z0+.14, z1-.14): sh_F_box(mb, R, (o+s_*.050, -.121, z), (.13, .008, .034), sh_F_IR, 0, bev=.002); rod(mb, (o-s_*.012, -.126, z-.030), (o-s_*.012, -.126, z+.030), .009, sh_F_IRL, n=8); [sh_F_stud(mb, o+s_*q, -.125, z, .006, '#77757C') for q in (.030, .062, .096)]
    z = (z0+z1)/2; sh_F_box(mb, R, (0, -.122, z), (.105, .010, .030), sh_F_IR, 0, bev=.003); [sh_F_box(mb, R, (sx*.038, -.126, z), (.018, .016, .046), sh_F_IRL, 2, bev=.003) for sx in (-1, 1)]; ring_rod(mb, (.012, -.134, z-.012), .014, .0035, sh_F_BR, 10, 'y')
    [sh_F_stud(mb, sx*(w/2-t/2), -.152, zz, .011) for sx in (-1, 1) for zz in (z0+.05, z1-.05)]; return mb
# ---------- passerella
def p_sh_catwalk(R, L=3., d=.95):
    """Passerella alta: travi, saette curve al muro, assi sconnesse, ringhiera spezzata col corrimano che penzola, corda annodata, candela in testa. z = 0 e' il piano di calpestio; muro a y = 0, si allunga in X."""
    mb = MB(); X = L/2; [sh_F_box(mb, R, (0, y, -.135), (L+q, .13, .16), c, 0, bev=.020) for y, c, q in ((-.085, '#6E4A30', .0), (-d+.15, '#7E5638', .10))]; m = max(2, round(L/1.35)); PX = [lerp(-X+.16, X-.16, i/m) for i in range(m+1)]
    for x in PX: sh_F_box(mb, R, (x, -d/2-.05, -.275), (.13, d+.08, .13), sh_F_w(R), 1, bev=.018); sh_F_box(mb, R, (x, -.070, -.68), (.13, .14, .78), '#5E3E28', 2, bev=.016); sh_F_brace(mb, R, (x, -.10, -1.02), (x, -.20, -.50), (x, -d+.12, -.335), (.105, .115), sh_F_w(R), 7); [sh_F_stud(mb, x, -.141, z, .015) for z in (-.42, -.96)]; sh_F_stud(mb, x, -d-.092, -.275, .016)
    x = -X-.02; k = 0; N_ = L/.19; gap = {round(N_*.70), round(N_*.70)+1}
    while x < X-.03:
        q = min(R.uniform(.16, .225), X+.02-x); e = R.uniform(-.025, .055); z = -.027+R.uniform(-.003, .005)
        if k in gap: sh_F_snap_at(mb, R, (x+q/2, -.012, z), -90, .50+.12*(k % 2), q-.008, .050, col=sh_F_w(R)); (sh_F_snap_at(mb, R, (x+q/2, -d-e, z), 90, .24, q-.008, .050, col=sh_F_w(R)) if k % 2 else None)
        else: sh_F_box(mb, R, (x+q/2, -(d+e)/2-.006, z), (q-.008, d+e-.010, .052), sh_F_w(R), 1, Matrix.Rotation(R.uniform(-.008, .008), 4, 'Z'), .010); [turn(mb, [(.008, 0, .6), (.007, .003, 1), (0, .004, 1)], '#54525A', (x+q/2+s_*q*.24, y, z+.0255), PLASTER, 6) for s_ in (-1, 1) for y in (-.09, -d+.14)]
        x += q; k += 1
    # ringhiera
    yr = -d+.06; H = .92; xs = [lerp(-X+.05, X-.05, i/4) for i in range(5)]; xb = xs[2]
    for i, x in enumerate(xs):
        if i == 3: sh_F_snap_at(mb, R, (x, yr, -.05), 0, .38, .075, .075, -90, col='#6E4A30', dep=.12); continue
        with put(mb, x, yr, 0, 0, -3 if i == 2 else 0): sh_F_box(mb, R, (0, 0, H/2-.03), (.082, .082, H+.06), sh_F_w(R), 2, bev=.012); (sh_F_box(mb, R, (0, 0, H+.022), (.105, .105, .030), '#5E3E28', 0, bev=.008) if i in (0, 4) else None)
    a = xs[0]; sh_F_snap_at(mb, R, (a, yr, H-.02), 0, xb-a+.30, .085, .060, .6, col='#7E5638', dep=.16); seg(mb, R, (a, yr, .46), (xb, yr, .455), (.050, .055), '#6E4A30', .010)
    n = max(3, round((xb-a)/.16)); [sh_F_box(mb, R, (lerp(a, xb, i/n), yr, .69), (.032, .032, .42), sh_F_w(R), 2, None, .006) for i in range(1, n) if i != n-2]
    with put(mb, xs[4]-.03, yr-.052, H-.10, 180, 0, 31): sh_F_snap(mb, R, (xs[4]-xb)*.74, .060, .072, '#7E5638', dep=.17)
    sh_F_stud(mb, xs[4]-.045, yr-.086, H-.13, .013); sh_F_snap_at(mb, R, (xs[4], yr, .46), 180, .30, .052, .050, 3, col='#6E4A30', dep=.10)
    # corda che tiene il corrimano rotto e ricade
    x = xb; [ring_rod(mb, (x, yr, H-.10+.021*i), .062, .010, '#C9A46A', 12, 'z', PLASTER) for i in range(4)]; sh_F_knot(mb, (x, yr-.068, H-.07), .011, ax='z'); sh_F_cord(mb, [(x+.01, yr-.075, H-.07), (x+.10, yr-.075, .56), (x+.18, yr-.085, .16), (x+.21, yr-.10, .022), (x+.23, -d-.075, .018), (x+.235, -d-.095, -.03), (x+.23, -d-.090, -.45), (x+.235, -d-.088, -.78)], .011); sh_F_knot(mb, (x+.232, -d-.089, -.62), .013, ax='z'); sh_F_fray(mb, R, (x+.235, -d-.088, -.78), .011)
    sh_F_candle(mb, R, -X+.20, -d+.24, .002, .13, .028); return mb
