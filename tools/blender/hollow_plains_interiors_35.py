# Bottega dei cartai di Scrivenhold, pezzi del gruppo E: la stanza della chiusa (eseguito da hollow_plains_interiors.py).
SH_E_OAK, SH_E_OAK2, SH_E_OAK3, SH_E_HEMP, SH_E_IND, SH_E_BRICK = '#6E4A30', '#7E5638', '#5E3E28', '#B8935A', '#2E3E6E', '#A2402F'
SH_E_TAU = 2*math.pi
def sh_e_v(R, c, k=.09): return tuple_hex(c, R.uniform(1-k, 1+k))
def sh_e_mix(a, b, t): return tuple(lerp(p, q, t) for p, q in zip(a, b))
@contextmanager
def sh_e_raw(mb, cls=None):
    """Colori scritti vertice per vertice, senza tinta sopra."""
    o, k = getattr(mb, 't', None), getattr(mb, 'cls', None); mb.t = None; mb.cls = cls
    try: yield
    finally: mb.t, mb.cls = o, k
def sh_e_sweep(mb, P, r, col, n=6, closed=False, twist=0., reg=None):
    """Tubo per punti gia' fitti; twist > 0 lo rende corda a due capi: sezione a otto che gira e solco scuro."""
    P = [Vector(p) for p in P]; m = len(P); T = [(P[(i+1) % m]-P[i-1] if closed else P[min(i+1, m-1)]-P[max(i-1, 0)]).normalized() for i in range(m)]; N = T[0].orthogonal().normalized(); vs, cs, us = [], [], []; L = 0.
    for i in range(m+(1 if closed else 0)):
        q = i % m; N = (N-T[q]*N.dot(T[q])).normalized(); B = T[q].cross(N); L += (P[q]-P[q-1]).length if i else 0
        for j in range(n+1):
            a = SH_E_TAU*(j % n)/n; w = math.cos(2*(a-twist*i)) if twist else 0; vs.append(P[q]+(N*math.cos(a)+B*math.sin(a))*r*(1+.17*w)); cs.append(.80+.26*w if twist else .86+.16*math.sin(a+.6)); us.append(uv(reg or PLASTER, .1+.8*abs((L/1.8) % 2-1), abs(2*j/n-1)))
    w = n+1; k = m if closed else m-1; fs = [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(k) for j in range(n)]
    if not closed: fs += [tuple(range(n))[::-1], tuple((m-1)*w+j for j in range(n))]
    with tint(mb, col): mb.add(vs, fs, us, cs)
def sh_e_path(P, step):
    """Curva morbida per i punti dati, ricampionata a passo costante."""
    P = [Vector(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; C_ = [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in (i/14 for i in range(14))]+[P[-1]]
    return sh_e_even(C_, step)
def sh_e_even(C_, step):
    C_ = [Vector(p) for p in C_]; S = [0.]
    for a, b in zip(C_, C_[1:]): S.append(S[-1]+(b-a).length)
    n = max(2, round(S[-1]/step)); out = []; k = 0
    for i in range(n+1):
        s = S[-1]*i/n
        while k < len(S)-2 and S[k+1] < s: k += 1
        out.append(C_[k].lerp(C_[k+1], (s-S[k])/max(1e-9, S[k+1]-S[k])))
    return out
def sh_e_cord(mb, P, r=.013, col=SH_E_HEMP, step=2.2): sh_e_sweep(mb, sh_e_path(P, r*step), r, col, 6, False, .62, THATCH)
def sh_e_chain(mb, C_, pitch=.072, w=.068, r=.0105, col=IRONC):
    """Catena vera lungo una linea: maglie ovali infilate una nell'altra, una di piatto e una di taglio."""
    Q = sh_e_even(C_, pitch); L = pitch+4*r; X0 = Vector((1, 0, 0))
    for k, (a, b) in enumerate(zip(Q, Q[1:])):
        t = (b-a).normalized(); X0 = (X0-t*X0.dot(t)); X0 = X0.normalized() if X0.length > 1e-4 else t.orthogonal().normalized(); s = X0 if k % 2 == 0 else t.cross(X0); c = (a+b)/2; h = L/2-w/2; e = w/2-r
        sh_e_sweep(mb, [c+s*(e*math.cos(q))+t*(e*math.sin(q)+(h if math.sin(q) > 0 else -h)) for q in (SH_E_TAU*(i+.5)/10 for i in range(8))], r, col, 4, True)
def sh_e_loft(mb, S, n=14, reg=None, cls=None):
    """Forma a sezioni ellittiche dal basso in alto: (x, y, z, rx, ry, colore)."""
    vs, cs, us = [], [], []
    for q, (x, y, z, rx, ry, c) in enumerate(S):
        for i in range(n+1): a = SH_E_TAU*(i % n)/n; vs.append((x+rx*math.cos(a), y+ry*math.sin(a), z)); cs.append(tuple(k*(.92+.10*math.sin(a*2+q)) for k in hx(c))); us.append(uv(reg or W_PAINT[1], (z*.5) % 1, abs(2*i/n-1)))
    m = n+1
    with sh_e_raw(mb, cls): mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(len(S)-1) for i in range(n)], us, cs)
def sh_e_grid(mb, f, U, V, col, flip=False):
    """Telo su griglia non uniforme con colore per vertice."""
    m = len(V); F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(len(U)-1) for j in range(m-1)]; mb.add([f(u, v) for u in U for v in V], [g[::-1] for g in F] if flip else F, [uv(PLASTER, .2+.4*u, .2+.4*v) for u in U for v in V], [col(u, v) for u in U for v in V])
def sh_e_plaid(mb, f, W, L, cols, p=.17, back=True, flip=False, th=.006, shade=None):
    """Panno scozzese a due facce: righe nette tessute nei due versi; f(u, v) la forma, W e L le misure vere."""
    B = ((0, .40, 0), (.40, .62, 1), (.62, .72, 0), (.72, .80, 2), (.80, 1.0, 0)); H = [hx(c) for c in cols]
    def st(s): q = (s/p) % 1; return H[next(k for a, b, k in B if q < b or b == 1.0)]
    def cut(T):
        E = {0., T}; e = .0011
        for i in range(int(T/p)+1):
            for q in (.40, .62, .72, .80): E |= {(i+q)*p-e, (i+q)*p+e}
            E |= {(i+.13)*p, (i+.27)*p, (i+.90)*p}
        return [s/T for s in sorted(E) if 0 <= s <= T]
    U, V = cut(W), cut(L); sh = shade or (lambda u, v: 1.)
    def N(u, v): e = .012; u, v = min(u, 1-e), min(v, 1-e); return (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v)).normalized()*(-1 if flip else 1)
    c = lambda u, v: tuple(k*sh(u, v) for k in sh_e_mix(st(u*W), st(v*L), .5))
    with sh_e_raw(mb, CLOTH_):
        sh_e_grid(mb, f, U, V, c, flip)
        if back: g = lambda u, v: f(u, v)-N(u, v)*th; U2 = [i/14 for i in range(15)]; V2 = [i/20 for i in range(21)]; sh_e_grid(mb, g, U2, V2, lambda u, v: tuple(k*.72 for k in H[0]), not flip)
        if back:                                                                                    # orlo cucito tutto intorno: i due lati si chiudono
            e_ = [(u, 0) for u in U]+[(1, v) for v in V[1:]]+[(u, 1) for u in U[::-1][1:]]+[(0, v) for v in V[::-1][1:]]; m = len(e_); q = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)]; mb.add([k for u, v in e_ for k in (f(u, v), g(u, v))], [t[::-1] for t in q] if flip else q, [uv(PLASTER, .4, .4)]*(2*m), [tuple(k*.86 for k in c(u, v)) for u, v in e_ for _ in (0, 1)])
def sh_e_poly(mb, P, y, col):
    """Campitura dipinta sul piano XZ, rivolta a -Y; P in senso antiorario visto da davanti, a stella attorno al centro."""
    cx, cz = sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P); n = len(P); mb.add([(cx, y, cz)]+[(a, y, b) for a, b in P], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5+.3*a, .5+.3*b) for a, b in [(cx, cz)]+list(P)], [hx(col) if isinstance(col, str) else col]*(n+1), smooth=False)
def sh_e_line(mb, P, w, y, col, closed=False):
    """Linea dipinta di larghezza w (numero o lista) sul piano XZ."""
    P = [Vector((a, b)) for a, b in P]; m = len(P); V = []
    for i, p in enumerate(P): t = (P[(i+1) % m]-P[i-1] if closed else P[min(i+1, m-1)]-P[max(i-1, 0)]).normalized(); q = (w[i] if isinstance(w, list) else w)/2; V += [(p.x-t.y*q, y, p.y+t.x*q), (p.x+t.y*q, y, p.y-t.x*q)]
    mb.add(V, [(2*k, 2*k+1, (2*k+3) % (2*m), (2*k+2) % (2*m)) for k in range(m if closed else m-1)], [uv(PLASTER, .3+.3*a, .5+.3*c) for a, _, c in V], [hx(col) if isinstance(col, str) else col]*len(V), smooth=False)
def sh_e_extr(mb, P, y0, y1, col, bev=.008, reg=None, hole=None):
    """Sagoma tagliata nel legno o nel ferro: P (x, z) antiorario visto da davanti, da y0 (davanti) a y1 (dietro); hole = contorno interno con gli stessi punti."""
    P = [Vector(p) for p in P]; n = len(P); reg = reg or W_PAINT[1]
    def inset(Q, d):
        out = []
        for i in range(n): a, b, c = Q[i-1], Q[i], Q[(i+1) % n]; e, f = (b-a).normalized(), (c-b).normalized(); t = Vector((-e.y-f.y, e.x+f.x)); t = t.normalized() if t.length > 1e-6 else Vector((-e.y, e.x)); out.append(b+t*d/max(.45, t.dot(Vector((-e.y, e.x)))))
        return out
    I = inset(P, bev); R_ = [(P, y1, .62), (P, y0+bev, .86), (I, y0, 1.)]
    if hole: H = [Vector(p) for p in hole]; O = inset(H, -bev); R_ += [(O, y0, .98), (H, y0+bev, .8), (H, y1, .5)]
    vs = [(p.x, y, p.y) for Q, y, _ in R_ for p in Q]; cs = [s for Q, _, s in R_ for p in Q]; us = [uv(reg, .1+.45*(a % 1.7), .5+.45*(c % 1.0)) for a, _, c in vs]; fs = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(R_)-1) for i in range(n)]
    if not hole: fs += [tuple(2*n+i for i in range(n)), tuple(range(n))[::-1]]
    with tint(mb, col): mb.add(vs, fs, us, cs, smooth=False)
def sh_e_gear(mb, c, r, t, n, col=IRONC, ratchet=False, spokes=5, hub=.035, y=None):
    """Ruota dentata di ferro sul piano XZ, asse Y: denti squadrati, o a sega per il cricchetto."""
    prof = ((0, .90), (.10, 1.), (.72, .90)) if ratchet else ((0, .91), (.16, 1.), (.46, 1.), (.62, .91)); m = n*len(prof); O = [(r*k*math.cos(a), r*k*math.sin(a)) for i in range(n) for q, k in prof for a in (SH_E_TAU*(i+q)/n,)]; ri = r*(.70 if spokes else .26); H = [(ri*math.cos(SH_E_TAU*(i+(prof[j][0]))/n), ri*math.sin(SH_E_TAU*(i+prof[j][0])/n)) for i in range(n) for j in range(len(prof))]
    with put(mb, *c):
        sh_e_extr(mb, O, -t/2, t/2, col, min(.004, t*.2), PLASTER, H)
        with tint(mb, col): mb.add([(x, t/2, z) for x, z in O+H], [(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)], [uv(PLASTER, .4, .4)]*(2*m), [.6]*(2*m), smooth=False)
        for i in range(spokes): a = SH_E_TAU*i/spokes+.3; seg(mb, random.Random(i), (hub*.6*math.cos(a), 0, hub*.6*math.sin(a)), ((ri+.01)*math.cos(a), 0, (ri+.01)*math.sin(a)), (t*.55, r*.13), col, .004)
        with put(mb, 0, 0, 0, 0, 90): turn(mb, [(0, -t*.8, .7), (hub*.8, -t*.8, .8), (hub, -t*.6, 1), (hub, t*.6, 1), (hub*.8, t*.8, 1), (hub*.5, t*.82, .8), (hub*.45, t*1.05, 1), (0, t*1.1, 1)], '#54525A', reg=PLASTER, n=16)
def sh_e_bolt(mb, x, y, z, r=.016, col='#77757C'):
    """Testa di bullone che guarda -Y."""
    with put(mb, x, y, z, 0, 90): turn(mb, [(r*1.5, -.002, .55), (r*1.5, .004, .8), (r, .005, .85), (r*.92, r*.65, 1.05), (0, r*.9, 1.1)], col, reg=PLASTER, n=8)
def sh_e_block(mb, R, x, y, z, s=1., wood='#8A5E38'):
    """Bozzello di legno appeso: gancio in z, guance bombate, puleggia, fasciatura di ferro. Ritorna il centro della puleggia."""
    zc = z-.185*s; [soft(mb, (x, y+q*.030*s, zc-.105*s), (.150*s, .024*s, .215*s), sh_e_v(R, wood), 2.3, .02, 16, 9, W_PAINT[1]) for q in (-1, 1)]
    with put(mb, x, y, zc, 0, 90): turn(mb, [(0, -.017*s, .5), (.060*s, -.017*s, .7), (.052*s, 0, .8), (.060*s, .017*s, .9), (0, .017*s, .5)], '#54525A', reg=PLASTER, n=16)
    [sh_e_bolt(mb, x, y+(-.042)*s, zc, .013*s)]; sh_e_sweep(mb, [(x+.010*s*q, y-.047*s, zc+zz*s) for q, zz in ((0, -.10), (0, -.03), (0, .05), (0, .105))]+[(x, y, zc+.125*s)]+[(x, y+.047*s, zc+zz*s) for zz in (.105, .05, -.03, -.10)], .0065*s, IRONC, 5)
    sh_e_sweep(mb, [(x+.022*s*math.cos(a), y, z-.030*s+.026*s*math.sin(a)) for a in (SH_E_TAU*i/10 for i in range(10))], .007*s, IRONC, 6, True); return Vector((x, y, zc))
def sh_e_hook(mb, x, y, z, s=1., col=IRONC, eye=True, shank=.16):
    """Gancio da chiusa: occhio in alto (z), gambo e rostro appuntito."""
    if eye: sh_e_sweep(mb, [(x+.026*s*math.cos(a), y, z-.026*s+.026*s*math.sin(a)) for a in (SH_E_TAU*i/12 for i in range(12))], .0085*s, col, 6, True)
    z0 = z-.050*s; r = .055*s; c = z0-shank*s; tube(mb, [(x, y, z0), (x, y, lerp(z0, c, .6)), (x-.004*s, y, c+.02*s)]+[(x+r-r*math.cos(a), y, c-.012*s-r*1.15*math.sin(a)) for a in (.25, .8, 1.4, 2.0, 2.6, 3.1)]+[(x+2*r+.012*s, y, c+.030*s)], .0115*s, .004*s, col, 8, PLASTER, 3)
def sh_e_hank(mb, R, x, y, z, w=.17, h=.44, k=6, r=.0125, col=SH_E_HEMP):
    """Matassa di corda appesa a un piolo: giri lunghi, capo legato attorno a mezza altezza."""
    P = []
    for i in range(k*16+1):
        a = SH_E_TAU*i/16; j = i/16; q = .5+.5*math.cos(a); ww = w*(.62+.38*(1-q)**.6)*(1+.05*math.sin(j*2.1)); P.append((x+ww/2*math.sin(a)+.006*math.sin(j*5), y-.022-.026*(j/k)-.010*math.sin(a*1.0+j), z-(h*(1+.05*math.sin(j*1.7)))*(1-q)))
    c = sh_e_v(R, col, .06); sh_e_sweep(mb, sh_e_even(P, r*2.0), r, c, 6, False, .62, THATCH); zz = z-h*.36
    W_ = [(x+(w*.50+r)*math.cos(a), y-.034+(.034+r*1.3)*math.sin(a), zz+r*1.9*(a/SH_E_TAU-1.5)) for a in (i*SH_E_TAU/12 for i in range(37))]; sh_e_sweep(mb, sh_e_even(W_, r*2.0), r, tuple_hex(c, .92), 6, False, .62, THATCH)
    sh_e_cord(mb, [W_[-1], (x+w*.45, y-.08, zz-.05), (x+w*.30, y-.075, zz-.20), (x+w*.34, y-.06, z-h*1.08)], r, c); soft(mb, (x+w*.34, y-.06, z-h*1.08-.035), (.032, .032, .045), c, 2, .12, 8, 6)
def sh_e_peg(mb, R, x, z, L=.10, col='#7E5638'):
    with put(mb, x, 0, z, 0, 96): turn(mb, [(.030, 0, .6), (.030, .012, .9), (.015, .016, .9), (.013, L*.8, 1), (.019, L*.88, 1), (.017, L, 1.05), (0, L*1.03, 1)], col, reg=W_PAINT[1], n=10)
# ---------- stufa di maiolica
def sh_e_majolica(mb, R, x, z, s, kind):
    """Piastrella bianca smaltata, fiore blu dipinto e un poco in rilievo. Origine nell'angolo in basso, faccia a -Y."""
    V, F, C_ = [], [], []; cx, cz = x+s/2, z+s/2; k = R.uniform(.93, 1.05); w = R.uniform(-.03, .03); wh = tuple(q*k*e for q, e in zip(hx('#DDDCD2'), (1+w, 1, 1-w))); dk = tuple(q*R.uniform(.85, 1.2) for q in hx('#3A5688')); lt = tuple(q*R.uniform(.9, 1.1) for q in hx('#86A2C4')); gd = hx('#C09A52'); T = -.015
    def add(vs, fs, cs): b = len(V); V.extend((cx+a, y, cz+c) for a, y, c in vs); F.extend(tuple(b+i for i in f) for f in fs); C_.extend(cs)
    a, b = s/2-.0025, s/2-.012; sq = lambda q, y: [(-q, y, -q), (q, y, -q), (q, y, q), (-q, y, q)]; ed = tuple(q*.60 for q in hx('#9FA9B4'))
    add(sq(a, 0)+sq(b, T), [(4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], [ed]*4+[wh]*4)
    def petal(an, r0, rm, r1, ww, c, up=.005, q=1.35):
        ca, sa = math.cos(an), math.sin(an); L = lambda r, t: (r*ca-t*sa, r*sa+t*ca); p = [L(r0, 0), L(rm, -ww), L(r1, 0), L(rm, ww), L(rm, 0)]; e = T-.0018
        add([(u, e, v) for u, v in p[:4]]+[(p[4][0], e-up, p[4][1])], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [c]*4+[tuple(j*q for j in c)])
    def strip(P, ww, c, closed=False):
        m = len(P); vs = []
        for i, p in enumerate(P): n_, o = (P[(i+1) % m], P[i-1]) if closed else (P[min(i+1, m-1)], P[max(i-1, 0)]); t = Vector((n_[0]-o[0], n_[1]-o[1])).normalized(); vs += [(p[0]-t.y*ww/2, T-.0018, p[1]+t.x*ww/2), (p[0]+t.y*ww/2, T-.0018, p[1]-t.x*ww/2)]
        add(vs, [(2*i, 2*i+1, (2*i+3) % (2*m), (2*i+2) % (2*m)) for i in range(m if closed else m-1)], [c]*2*m)
    d = b*.94; q4 = [math.pi/2*i for i in range(4)]; e4 = [q+math.pi/4 for q in q4]
    if kind == 0:
        strip([(d*math.cos(q), d*math.sin(q)) for q in q4], .005, dk, True); [petal(q, .010, .034, d*.86, .016, dk) for q in q4]; [petal(q, .008, .028, d*.60, .010, lt) for q in e4]
        [petal(q, d*.80, d*1.02, d*1.30, .014, dk, .003) for q in e4]
    else:
        strip([((d*.66+d*.16*math.cos(4*q))*math.cos(q), (d*.66+d*.16*math.cos(4*q))*math.sin(q)) for q in (SH_E_TAU*(i+.5)/16 for i in range(16))], .007, dk, True); [petal(q, .008, .030, d*.70, .017, dk) for q in e4]; [petal(q, .008, .026, d*.52, .011, lt) for q in q4]
        [strip([(sx*(b-r_*math.cos(t)), sz*(b-r_*math.sin(t))) for t in ((0, .52, 1.05, 1.57) if sx*sz < 0 else (1.57, 1.05, .52, 0)) for r_ in (.028,)], .007, dk) for sx in (-1, 1) for sz in (-1, 1)]
    add([(0, T-.010, 0)]+[(.009*math.cos(t), T-.003, .009*math.sin(t)) for t in (SH_E_TAU*i/6 for i in range(6))], [(0, 1+i, 1+(i+1) % 6) for i in range(6)], [gd]*7)
    with sh_e_raw(mb, GLAZE): mb.add(V, F, [uv(PLASTER, .3+.2*((v[0]*3) % 1), .3+.2*((v[2]*3) % 1)) for v in V], C_, smooth=False)
def sh_e_tiles(mb, R, nx, nz, s, z0, skip=()):
    """Campo di piastrelle con la malta grigia dietro."""
    for i in range(nx):
        for j in range(nz):
            if (i, j) in skip: continue
            with tint(mb, '#8C8A88'): quad(mb, [(i*s, -.003, z0+j*s), ((i+1)*s, -.003, z0+j*s), ((i+1)*s, -.003, z0+(j+1)*s), (i*s, -.003, z0+(j+1)*s)], PLASTER, .7)
            sh_e_majolica(mb, R, i*s, z0+j*s, s, (i+j) % 2)
def sh_e_slab(mb, R, x0, x1, y0, y1, z, t, col='#9BA0A8'):
    """Cornice di pietra grigio azzurra: lastra col toro consumato e gola sotto."""
    c = lambda e, zz, h, k: box(mb, R, ((x0+x1)/2, (y0-e+y1)/2, zz), (x1-x0+2*e, y1-y0+e, h), tuple_hex(col, k), 0, bev=min(.016, h*.4)); c(.020, z+t*.20, t*.44, .86); c(.042, z+t*.68, t*.66, 1.)
def sh_e_arch(w, h, z0, e=0., m=11):
    """Contorno chiuso di una bocca a tutto sesto allargata di e."""
    r = w/2; zc = z0+h-r; return [(-r-e, z0-e), (r+e, z0-e)]+[((r+e)*math.cos(math.pi*i/m), zc+(r+e)*math.sin(math.pi*i/m)) for i in range(m+1)]
def p_sh_tile_stove(R, H=3.0):
    """Stufa di maiolica bianca e blu a due corpi: sportello ad arco di ferro col fuoco vero, bollitore d'ottone sul ripiano, pentola di rame in cima, canna di ferro fino ad H. Schiena su y = 0."""
    mb = MB(); s = .165; W, D, z0 = 6*s, 5*s, .13; zt = z0+5*s; zu = zt+.062; U0, U1, Du = -W/2, -W/2+5*s, 3*s; zv = zu+4*s
    sh_e_slab(mb, R, -W/2, W/2, -D, 0, 0, z0, '#8E929C')
    with put(mb, -W/2, -D, 0): sh_e_tiles(mb, R, 6, 5, s, z0, {(i, j) for i in (2, 3) for j in (1, 2, 3)})
    with put(mb, W/2, -D, 0, 90): sh_e_tiles(mb, R, 5, 5, s, z0)
    with put(mb, -W/2, 0, 0, -90): sh_e_tiles(mb, R, 5, 5, s, z0)
    with put(mb, U0, -Du, 0): sh_e_tiles(mb, R, 5, 4, s, zu)
    with put(mb, U1, -Du, 0, 90): sh_e_tiles(mb, R, 3, 4, s, zu)
    with put(mb, U0, 0, 0, -90): sh_e_tiles(mb, R, 3, 4, s, zu)
    for x, y, a, b in ((-W/2, -D, z0, zt), (W/2, -D, z0, zt), (U0, -Du, zu, zv), (U1, -Du, zu, zv)): rod(mb, (x, y, a), (x, y, b), .0165, '#C2C6C6', n=10)
    sh_e_slab(mb, R, -W/2, W/2, -D, 0, zt, .062); sh_e_slab(mb, R, U0, U1, -Du, 0, zv, .062); zs, ztop = zu+.004, zv+.066
    # bocca: vano di mattoni affumicati, braci e fuoco
    w, h, m0 = 2*s-.012, .455, z0+s+.012; i_ = '#4A4746'
    with put(mb, 0, -D, m0): recess(mb, R, w, h, .44, 1., 0., '#6A4436', .30, trim=False)
    with put(mb, 0, -D+.19, m0+.012):
        with put(mb, 0, -.03, .012): embers(mb, R, w-.03, .30, 12, .074, .95)
        [log(mb, R, p, q, .030, wob=.14, seg=1) for p, q in (((-.12, .02, .055), (.11, .07, .075)), ((-.10, .10, .06), (.12, .00, .10)), ((-.03, -.05, .05), (.06, .11, .13)))]; flame(mb, R, .27, .13, 4)
    with put(mb, 0, -D, 0):
        sh_e_extr(mb, sh_e_arch(w, h, m0, .092), -.034, .004, i_, .008, PLASTER, sh_e_arch(w, h, m0, .034)); sh_e_extr(mb, sh_e_arch(w, h, m0, .048), -.052, .002, '#54525A', .009, PLASTER, sh_e_arch(w, h, m0, .0))
        rr = w/2+.072; zc = m0+h-w/2; [sh_e_bolt(mb, rr*math.cos(a), -.034, zc+rr*math.sin(a), .010) for a in (.0, .52, 1.05, 1.57, 2.09, 2.62, 3.14)]; [sh_e_bolt(mb, sg*rr, -.034, m0+zz, .010) for sg in (-1, 1) for zz in (.02, .15)]
        box(mb, R, (0, -.040, m0-.055), (w+.21, .050, .082), i_, 0, bev=.010); box(mb, R, (0, -.075, m0-.012), (w+.25, .12, .020), '#54525A', 0, bev=.007); [sh_e_bolt(mb, x, -.066, m0-.058, .013, BRASS) for x in (-.11, 0, .11)]
        for zz in (m0+.05, m0+.27): rod(mb, (-rr-.026, -.046, zz-.032), (-rr-.026, -.046, zz+.032), .013, '#54525A', n=10); box(mb, R, (-rr+.012, -.050, zz), (.09, .012, .030), '#54525A', 0, bev=.004)
        tube(mb, [(rr-.012, -.040, m0+.21), (rr+.015, -.085, m0+.205), (rr+.022, -.095, m0+.15), (rr+.020, -.092, m0+.10)], .010, .012, BRASS, 8, PLASTER); box(mb, R, (rr-.006, -.045, m0+.205), (.046, .020, .060), '#54525A', 2, bev=.006)
        with put(mb, 0, -.012, zt-.058, 0, 90): turn(mb, [(.060, 0, .6), (.060, .012, .9), (.050, .018, 1.05), (.042, .012, .7), (.030, .012, .8), (.026, .022, 1.1), (.012, .026, 1), (.010, .040, 1), (0, .042, 1)], '#54525A', reg=PLASTER, n=20)
    # canna
    px, py, q = (U0+U1)/2+.02, -Du*.52, '#54525A'; turn(mb, [(.135, ztop-.006, .6), (.135, ztop+.022, .95), (.118, ztop+.030, 1), (.098, ztop+.075, .9), (.092, ztop+.110, 1), (.082, ztop+.115, .8), (.082, H, 1)], q, (px, py, 0), PLASTER, 24)
    for zz in (ztop+.20, lerp(ztop, H, .52), H-.10): turn(mb, [(.082, zz-.024, .6), (.097, zz-.020, .85), (.097, zz-.008, 1.05), (.089, zz, .8), (.097, zz+.008, 1.05), (.097, zz+.020, 1), (.082, zz+.024, .8)], '#5E5854', (px, py, 0), PLASTER, 24)
    # cose sui ripiani
    turn(mb, [(0, 0, .5), (.060, 0, .6), (.098, .035, .9), (.112, .085, 1), (.095, .135, 1), (.070, .150, .8), (.076, .160, 1.05), (.088, .172, 1.1), (.074, .176, 1), (.040, .190, 1), (.012, .196, .9), (.016, .212, 1.1), (0, .220, 1)], COPPER, (U0+.13, -Du*.60, ztop), PLASTER, 22); [ring_rod(mb, (U0+.13+sg*.112, -Du*.60, ztop+.105), .024, .006, COPPER, 9, 'y') for sg in (-1, 1)]
    jar(mb, U1-.12, -Du*.55, ztop, '#6E4A3A', .13, .055); kx, ky = -.27, -D+.155; turn(mb, [(0, 0, .5), (.135, 0, .7), (.142, .010, 1), (.135, .020, 1.05), (0, .021, .95)], '#7E5638', (kx, ky, zs), W_PAINT[1], 20); iron_kettle(mb, R, kx, ky, zs+.021, 1.08, '#A9793C', 200)
    candle(mb, R, .10, -D+.12, zs, .10); turn(mb, [(0, 0, .5), (.040, 0, .7), (.044, .006, .9), (.041, .014, .8), (.045, .050, 1), (.049, .100, 1), (.052, .106, 1.1), (.047, .106, 1), (.043, .030, .4), (0, .026, .35)], COPPER, (.37, -D+.25, zs), PLASTER, 20); tube(mb, [(.41, -D+.235, zs+.088), (.445, -D+.225, zs+.082), (.445, -D+.225, zs+.040), (.41, -D+.235, zs+.030)], .0065, col=COPPER, n=6, reg=PLASTER, k=3); return mb
# ---------- panca imbottita
def sh_e_pillow(mb, c, w, h, t, col, tilt=0, rz=0, seed=0, pipe=True, ry=0):
    """Cuscino gonfio con le orecchie agli angoli, grinze e cordoncino; c e' il centro del bordo basso."""
    f = lambda a, b, sg: (lambda k, wr: Vector((w/2*a*(1-.075*(1-b*b)*abs(a)**2), sg*t/2*k*(1+wr), h/2+h/2*b*(1-.075*(1-a*a)*abs(b)**2))))(max(0, (1-abs(a)**3.2)*(1-abs(b)**3.2))**.50*(1-.16*math.exp(-(a*a+b*b)*9)), .32*n3((a*1.7+seed, b*1.7, sg), 1.3)+.10*math.sin((a*b)*8+seed+a*4))
    with put(mb, *c, rz, tilt, ry):
        o = getattr(mb, 'cls', None); mb.cls = CLOTH_
        with tint(mb, col):
            for sg in (-1, 1): sheet(mb, lambda u, v: f(math.sin((u-.5)*math.pi), math.sin((v-.5)*math.pi), sg), 12, 10, PLASTER, lambda u, v: .74+.24*min(1, 4*min(u, 1-u, v, 1-v)+.2)+.12*n3((u*5+seed, v*5, 0), 1.), lambda u, v: (.2+.4*u, .2+.4*v), flip=sg > 0)
        if pipe: P = [f(*q, 0) for i in range(8) for q in ((lerp(-1, 1, i/8), -1),)]+[f(1, lerp(-1, 1, i/8), 0) for i in range(8)]+[f(lerp(1, -1, i/8), 1, 0) for i in range(8)]+[f(-1, lerp(1, -1, i/8), 0) for i in range(8)]; sh_e_sweep(mb, P, .0085, tuple_hex(col, .78), 4, True)
        mb.cls = o
def p_sh_padded_bench(R, L=2.4):
    """Panca lunga a muro: cassetti sotto, materasso indaco trapuntato, cuscini mattone contro il muro, scozzese che scende. Schiena su y = 0."""
    mb = MB(); D, h = .74, .42; o, o2, o3 = SH_E_OAK, SH_E_OAK2, SH_E_OAK3; n = max(2, round(L/.60)); yf = -D+.05
    box(mb, R, (0, -.02, h/2), (L-.06, .03, h), o3, 0); [box(mb, R, (sg*(L/2-.03), -D/2, h/2-.02), (.045, D-.06, h-.04), sh_e_v(R, o), 1) for sg in (-1, 1)]; box(mb, R, (0, yf+.055, h/2+.02), (L-.10, .015, h-.10), '#3E2A1E', 0)
    for i in range(n+1): x = lerp(-L/2+.045, L/2-.045, i/n); box(mb, R, (x, yf, h/2-.015), (.085, .085, h-.03), sh_e_v(R, o), 2, bev=.012); box(mb, R, (x, yf-.004, .035), (.108, .108, .070), sh_e_v(R, o3), 2, bev=.012)
    box(mb, R, (0, yf, .075), (L-.05, .055, .060), sh_e_v(R, o3), 0); box(mb, R, (0, yf-.004, h-.050), (L-.01, .085, .085), sh_e_v(R, o2), 0, bev=.014)
    k = 3; [box(mb, R, (0, -D/2+(j-1)*(D+.02)/3, h+.006), (L+.02, (D+.02)/3-.004, .036), sh_e_v(R, o2), 0, bev=.009) for j in range(k)]; box(mb, R, (0, -D-.006, h+.022), (L+.03, .030, .075), sh_e_v(R, '#855C3C'), 0, bev=.011)
    for i in range(n):
        x = lerp(-L/2+.045, L/2-.045, (i+.5)/n); ww = (L-.09)/n-.10; zc, hh = (.105+h-.092)/2, h-.092-.105-.012; pull = .035 if i == 1 else 0; y = yf+.012-pull; box(mb, R, (x, y, zc), (ww, .040, hh), sh_e_v(R, o2), 0, bev=.009)
        box(mb, R, (x, y-.026, zc), (ww-.10, .020, hh-.075), sh_e_v(R, '#8A6040'), 0, bev=.012); [box(mb, R, (x+sg*(ww/2-.012), y-.004, zc), (.032, .046, hh-.02), IRONC, 2, bev=.005) for sg in (-1, 1)]
        for sg in (-1, 1): [sh_e_bolt(mb, x+sg*(ww/2-.012), y-.028, zc+zz, .006) for zz in (-hh*.32, hh*.32)]
        box(mb, R, (x, y-.038, zc+.012), (.062, .008, .050), BRASS, 0, bev=.004); sh_e_sweep(mb, [(x+.030*math.cos(a), y-.052-.010*(1-math.sin(a)), zc-.010+.030*math.sin(a)) for a in (SH_E_TAU*j/12 for j in range(12))], .0055, BRASS, 6, True)
    # materasso trapuntato: imbottitura a riquadri gonfi, bottoni negli incroci
    zm = h+.024; ob = getattr(mb, 'cls', None); mb.cls = CLOTH_; soft(mb, (0, -D/2-.004, zm), (L-.03, D-.02, .105), tuple_hex(SH_E_IND, .82), 7, .01, 20, 5, dark=.5); nx, ny = round(L/.24), 3; sx, sy = (L-.03)/nx, (D-.02)/ny
    for i in range(nx):
        for j in range(ny): soft(mb, (-L/2+.015+sx*(i+.5), -.012-sy*(j+.5), zm+.022+R.uniform(-.004, .004)), (sx*1.055, sy*1.055, .128+R.uniform(-.006, .008)), sh_e_v(R, SH_E_IND, .08), 4.2, .012, 16, 6, dark=.42)
    [soft(mb, (-L/2+.015+sx*i, -.012-sy*j, zm+.086), (.030, .030, .020), '#1F2A4E', 2, 0, 7, 4) for i in range(1, nx) for j in (1, 2) if not -.45 < -L/2+.015+sx*i-L*.115 < .45]; mb.cls = ob; zt = zm+.145
    # cuscini
    X = [(-L*.400, .60, .42, 0, -6), (-L*.185, .66, .39, 1, 5), (L*.030, .58, .43, 2, -4), (L*.235, .64, .37, 3, 6)]; [sh_e_pillow(mb, (x, -.285-.012*(i % 2), zt-.020), w, hh, .215, sh_e_v(R, SH_E_BRICK, .12), -20-4*(i % 3), q, i*3.1, True, R.uniform(-6, 6)) for i, (x, w, hh, _, q) in enumerate(X)]
    sh_e_pillow(mb, (-L*.365, -.440, zt-.018), .44, .33, .18, '#8E3428', -30, 14, 7.7, True, 7); sh_e_pillow(mb, (L*.375, -.265, zt-.018), .42, .34, .18, '#AA4A34', -24, -11, 5.2, True, -6)
    with put(mb, L*.385, -.545, zt+.010, 14): soft(mb, (0, 0, -.022), (.36, .24, .095), '#D8C6A0', 3.2, .05, 20, 9, dark=.6)
    # scozzese
    bx, Wb, Lb = L*.115, .74, 1.02; S = sh_e_even(sh_e_path([(0, -.26, zt+.016), (0, -.44, zt+.030), (0, -.63, zt+.018), (0, -.745, zt-.035), (0, -D-.052, h+.03), (0, -D-.050, h-.10), (0, -D-.060, .105)], .02), Lb/40); T = len(S)-1
    def f(u, v):
        q = v*T; i = min(T-1, int(q)); p = S[i].lerp(S[i+1], q-i); g = min(1, max(0, (v-.36)/.22)); a = u-.5; fo = math.sin(u*SH_E_TAU*3.2+1.1+v*1.1); wr = math.sin(u*13+v*9)*.5+math.sin(v*17-u*5)*.5
        return Vector((bx+a*Wb*lerp(1.0, .86, g)+.10*(v-.5)*(1-g)+.03*math.sin(v*4), p.y-g*(.026+.026*fo)-.01*(1-g)*fo, p.z+(1-g)*(.026+.013*wr+.011*fo)+.035*g*v*a+(1-g)*(-.035)*max(0, abs(a)-.38)/.12))
    sh = lambda u, v: .88+.20*math.sin(u*SH_E_TAU*3.2+1.1+v*1.1+.9)*min(1, .35+max(0, v-.3)*2); sh_e_plaid(mb, f, Wb, Lb, ('#A23E30', '#474A44', '#CF9A52'), .185, True, True, .006, sh)
    for i in range(26): p = f((i+.5)/26, .995); tube(mb, [p+Vector((0, .003, .01)), p+Vector((R.uniform(-.008, .008), .002, -.022)), p+Vector((R.uniform(-.012, .012), 0, -.052))], .0052, .0024, '#8A3A2C', 4, PLASTER, 1, caps=False)
    return mb
# ---------- tavolino
def p_sh_kettle_table(R, w=1.05, d=.52, h=.44):
    """Tavolino basso di assi spesse: bollitore d'ottone sulla stuoia, tazza, piatto coi biscotti, lanterna accesa. Origine al centro."""
    mb = MB(); o, o2, o3 = SH_E_OAK, SH_E_OAK2, SH_E_OAK3; [box(mb, R, (R.uniform(-.006, .006), -d/2+d*(j+.5)/3, h-.028), (w+R.uniform(-.012, .012), d/3-.004, .056), c, 0, bev=.011) for j, c in enumerate(('#8A6040', '#7E5638', '#906444'))]
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx*(w/2-.085), sy*(d/2-.075); box(mb, R, (x, y, (h-.056)/2), (.082, .082, h-.056), sh_e_v(R, o), 2, bev=.012); box(mb, R, (x, y, .030), (.100, .100, .060), sh_e_v(R, o3), 2, bev=.012)
        box(mb, R, (sx*(w/2-.085), 0, h-.095), (.050, d-.20, .075), sh_e_v(R, o3), 1); box(mb, R, (sx*(w/2-.085), 0, .135), (.044, d-.20, .055), sh_e_v(R, o3), 1); curve_seg(mb, R, (sx*(w/2-.12), 0, .16), (sx*(w/2-.16), 0, .30), (sx*(w/2-.30), 0, h-.062), (.040, .036), o, 4)
        [(sh_e_bolt(mb, sx*(w/2-.085), -d/2-.001+.034, zz, .008)) for zz in (h-.095,)]; [soft(mb, (sx*(w/2-.045), -d/2+d*(j+.5)/3, h-.004), (.017, .017, .008), IRONC, 2, 0, 7, 4) for j in range(3)]
    for sy in (-1, 1): box(mb, R, (0, sy*(d/2-.075), h-.092), (w-.24, .044, .070), sh_e_v(R, o2), 0)
    box(mb, R, (0, 0, .150), (w-.20, .060, .040), sh_e_v(R, o), 0)
    kx, ky = -.31, -.02; [sh_e_sweep(mb, [(kx+r*math.cos(a), ky+r*math.sin(a), h+.009) for a in (SH_E_TAU*i/26 for i in range(26))], .0105, sh_e_v(R, '#C09A5A', .12), 5, True, .8, THATCH) for r in (.050, .070, .090, .110, .130)]; turn(mb, [(.05, h+.004, .7), (0, h+.012, .8)], '#A8824A', (kx, ky, 0), THATCH, 12); iron_kettle(mb, R, kx, ky, h+.016, 1.08, BRASS, -155)
    mug(mb, .015, .115, h, '#D9C9A8', 1.05); turn(mb, [(.040, 0, .9), (0, .002, 1)], '#6A3A24', (.015, .115, h+.083), PLASTER, 14); plate(mb, R, .055, -.115, h, .115, BRASS); [soft(mb, (.055+.040*math.cos(a), -.115+.036*math.sin(a), h+.009+.012*(i == 3)), (.056, .052, .020), sh_e_v(R, '#C48E4E', .1), 2.6, .08, 12, 6) for i, a in enumerate((.4, 2.5, 4.4, 5.6))]
    ship_lantern(mb, R, .335, .035, h+.001, 1.0, BRASS, BRASS); [soft(mb, (x, y, h-.001), (.016, .012, .008), '#D9B070', 2, .2, 6, 4) for x, y in ((.17, -.18), (.20, -.13), (-.10, -.19))]; return mb
# ---------- carta dei canali
def p_sh_canal_map(R, w=1.02, h=.80):
    """Carta dei canali incorniciata: isole, riva, canali, ponticelli e rosa dei venti, tutta dipinta e senza scritte. Schiena su y = 0, centro nell'origine."""
    mb = MB(); o, o2, o3 = SH_E_OAK, SH_E_OAK2, SH_E_OAK3; a, b = w/2, h/2; box(mb, R, (0, -.012, 0), (w-.05, .022, h-.05), '#5E4634', 0, bev=.004)
    f = lambda u, v: Vector(((u-.5)*(w-.15), -.030-.0025*(abs(2*u-1)**8+abs(2*v-1)**8)-.0008*math.sin(u*9), (v-.5)*(h-.15))); ob = getattr(mb, 'cls', None)
    with sh_e_raw(mb, CLOTH_):
        cc = [hx('#D8C294'), hx('#A9824E')]; sh_e_grid(mb, f, [i/18 for i in range(19)], [i/14 for i in range(15)], lambda u, v: tuple(k*(1+.10*n3((u*5, v*5, 2), 1.)) for k in sh_e_mix(cc[0], cc[1], max(abs(2*u-1), abs(2*v-1))**7*.8)))
        A, B = w/2-.115, h/2-.115; bd = [(-A, -B), (A, -B), (A, B), (-A, B)]; Y = -.0335; sh_e_line(mb, bd, .0055, Y-.0022, '#7A5636', True); sh_e_line(mb, [(x*.965, z*.955) for x, z in bd], .0024, Y-.0022, '#8A6438', True)
        sh_e_poly(mb, [(-A*.955, -B*.94), (A*.955, -B*.94), (A*.955, B*.94), (-A*.955, B*.94)], Y-.0012, '#AEB59C')
        isl = lambda cx, cz, rx, rz, sd, n=30: [(max(-A*.94, min(A*.94, cx+rx*k*math.cos(t))), max(-B*.92, min(B*.92, cz+rz*k*math.sin(t)))) for t in (SH_E_TAU*i/n for i in range(n)) for k in (1+.55*n3((math.cos(t)*1.4, math.sin(t)*1.4, sd), 1.)+.10*n3((math.cos(t)*5, math.sin(t)*5, sd+3), 1.),)]
        I = [(-.215, .055, .150, .185, 1.3), (.085, .10, .108, .145, 4.1), (.285, -.06, .100, .145, 7.7), (.02, -.185, .115, .062, 2.2), (.290, .195, .070, .045, 9.4), (-.29, -.225, .060, .036, 5.8)]
        for cx, cz, rx, rz, sd in I: P = isl(cx, cz, rx, rz, sd); E = isl(cx, cz, rx+.020, rz+.020, sd); q = I.index((cx, cz, rx, rz, sd))*.0003; sh_e_poly(mb, E, Y-.0024-q, '#8FA296'); sh_e_poly(mb, P, Y-.0046-q, sh_e_v(R, '#C9AE7C', .04)); sh_e_line(mb, P, .0045, Y-.0066-q, '#5E4430', True)
        C_ = [[(-.40, .13), (-.30, .10), (-.22, .02), (-.12, .03), (-.05, .00)], [(-.20, .25), (-.225, .13), (-.22, .02), (-.18, -.10), (-.20, -.20)], [(.05, .26), (.075, .16), (.06, .06), (.10, -.04)], [(-.03, .12), (.07, .125), (.19, .10)], [(.18, -.01), (.28, -.04), (.40, -.02)], [(.29, .10), (.285, -.04), (.30, -.16), (.27, -.24)], [(-.09, -.19), (.02, -.18), (.13, -.20)]]
        for q, P in enumerate(C_): P = [(p.x, p.z) for p in sh_e_path([(x, 0, z) for x, z in P], .018)]; m = len(P)-1; sh_e_line(mb, P, .0155, Y-.0088-q*.0002, '#5E4A38'); sh_e_line(mb, P, .0105, Y-.0106-q*.0002, '#4E7894')
        for x, z, an in ((-.27, .072, 1.0), (-.222, .10, 0), (-.195, -.07, .2), (.07, .10, .1), (.135, .115, 1.5), (.25, -.035, 1.4), (.288, -.10, 0), (.05, -.181, 1.4)): dx, dz = math.cos(an)*.014, math.sin(an)*.014; sh_e_line(mb, [(x-dx, z-dz), (x+dx, z+dz)], .009, Y-.0132, '#A8432F')
        HS = []
        for cx, cz, rx, rz, sd in I[:4]:
            for _ in range(9):
                t, q = R.uniform(0, 6.28), R.uniform(.25, .62); x, z = cx+rx*q*math.cos(t), cz+rz*q*math.sin(t); e = R.uniform(.006, .010)
                if min(math.dist((x, z), p) for P in C_ for g, k in zip(P, P[1:]) for p in ((lerp(g[0], k[0], .1*j), lerp(g[1], k[1], .1*j)) for j in range(11))) > .024 and all(math.dist((x, z), k) > .026 for k in HS): HS.append((x, z)); sh_e_poly(mb, [(x-e, z-e*.7), (x+e, z-e*.7), (x+e, z+e*.4), (x, z+e*1.3), (x-e, z+e*.4)], Y-.0088, R.choice(('#B4583E', '#8E6A4A', '#A8764A')))
        rx, rz = -.355, .215; [sh_e_poly(mb, [(rx, rz), (rx+.35*q*math.cos(t-.6), rz+.35*q*math.sin(t-.6)), (rx+q*math.cos(t), rz+q*math.sin(t)), (rx+.35*q*math.cos(t+.6), rz+.35*q*math.sin(t+.6))], Y-.0066-.001*(i % 2 == 0), '#A8362A' if i % 2 == 0 else '#5E4A3A') for i, t in enumerate(math.pi/4*j for j in range(8)) for q in (.052 if i % 2 == 0 else .034,)]; sh_e_line(mb, [(rx+.040*math.cos(t), rz+.040*math.sin(t)) for t in (SH_E_TAU*i/20 for i in range(20))], .0025, Y-.0060, '#7A5636', True)
        for x, z in ((-.10, -.265), (.17, .215), (.20, -.255), (-.36, -.09), (.39, .10)): [sh_e_line(mb, [(x-.018+.009*i, z+k*.012+(.004 if i % 2 else 0)) for i in range(5)], .0022, Y-.0046, '#7E9AA0') for k in (0, 1)]
    # cornice di quattro travetti che si incrociano, biette e chiodi
    for sg in (-1, 1): box(mb, R, (sg*(a-.045), -.038, 0), (.066, .056, h+.02), sh_e_v(R, o2), 2, bev=.011); box(mb, R, (0, -.050, sg*(b-.040)), (w+.09, .066, .072), sh_e_v(R, o), 0, bev=.013); box(mb, R, (0, -.084, sg*(b-.040)), (w-.02, .010, .030), sh_e_v(R, '#8A6040'), 0, bev=.004)
    for sx in (-1, 1):
        for sz in (-1, 1): sh_e_bolt(mb, sx*(a-.045), -.088, sz*(b-.040), .011); soft(mb, (sx*(a-.115), -.052, sz*(b-.112)-.012), (.026, .016, .026), BRASS, 2, 0, 9, 6)
    return mb
# ---------- remi e ganci
def sh_e_oar(mb, R, x, L=1.56, y=-.052, band='#4E6A8E', hole=False):
    """Pagaia a due pale: pale a lente con la costa, manico tondo, fasce azzurre consumate. Alto in z = 0."""
    c, c2 = sh_e_v(R, '#B07C46', .06), '#9A6A3C'; h = .50; S = []; prof = ((0, .012), (.012, .040), (.05, .058), (.14, .066), (.27, .064), (.36, .052), (.44, .034), (h, .021))
    w = lambda z: next(lerp(a[1], b[1], (z-a[0])/(b[0]-a[0])) for a, b in zip(prof, prof[1:]) if z <= b[0]+1e-9); t = lambda z: lerp(.009, .019, (z/h)**2); Z = sorted({p for p, _ in prof} | {.10, .1012, .125, .1262, .150, .1512, .165, .1662})
    col = lambda z: band if .1006 < z < .1256 or .1506 < z < .1656 else c
    S = [(x, y, -L, 0, 0, c2)]+[(x, y, -L+z, w(z), t(z), col(z)) for z in Z]+[(x, y, -L+h+.05, .0175, .0175, c2), (x, y, -L*.56, .0165, .0165, c), (x, y, -L*.44, .0165, .0165, c), (x, y, -h-.05, .0175, .0175, c2)]+[(x, y, -z, w(z), t(z), col(z)) for z in Z[::-1]]+[(x, y, 0, 0, 0, c2)]
    sh_e_loft(mb, S, 16); [rod(mb, (x, y-t(.2)*.6, -a), (x, y-.012, -b_), .0065, c2, .012, 7, W_PAINT[1]) for a, b_ in ((.06, .50), (L-.06, L-.50))]; [lash(mb, (x, y, -z), .0195, (0, 0, 1), 4, .0055, SH_E_HEMP) for z in (L*.40, L*.60)]
def p_sh_oar_wall(R):
    """Due pagaie, il mezzo marinaio, gancio grande, gancetti: tutto appoggiato a mensoline e pioli. Schiena su y = 0, alto in z = 0."""
    mb = MB()
    for x, L in ((-.36, 1.58), (-.17, 1.52)):
        sh_e_oar(mb, R, x, L)
        for z in (-.56, -L+.56): box(mb, R, (x, -.014, z), (.13, .028, .060), sh_e_v(R, SH_E_OAK2), 0, bev=.007); [rod(mb, (x+sg*.031, -.02, z), (x+sg*.031, -.095, z+.012), .0095, SH_E_OAK3, .012, 8, W_PAINT[1]) for sg in (-1, 1)]; sh_e_bolt(mb, x-.052, -.028, z, .006)
    # mezzo marinaio: asta con punta e rostro
    x = .07; rod(mb, (x, -.050, -1.50), (x, -.050, -.20), .0165, sh_e_v(R, '#8E623C'), .0145, 12, W_PAINT[1]); soft(mb, (x, -.050, -1.525), (.042, .042, .050), '#7A5030', 2.2, 0, 10, 7); turn(mb, [(.0175, -.30, .7), (.0215, -.295, 1), (.0195, -.18, 1), (.012, -.15, .9), (.008, -.06, 1), (0, 0, 1)], IRONC, (x, -.050, 0), PLASTER, 12); tube(mb, [(x, -.050, -.185), (x+.045, -.050, -.150), (x+.088, -.050, -.170), (x+.095, -.050, -.225), (x+.070, -.050, -.262)], .0125, .003, IRONC, 8, PLASTER); [sh_e_bolt(mb, x, -.069, z, .006) for z in (-.215, -.275)]
    for z in (-.46, -1.22): box(mb, R, (x, -.012, z), (.10, .024, .055), sh_e_v(R, SH_E_OAK2), 0, bev=.006); [rod(mb, (x+sg*.028, -.02, z), (x+sg*.028, -.085, z+.010), .0085, SH_E_OAK3, .011, 8, W_PAINT[1]) for sg in (-1, 1)]
    lash(mb, (x, -.050, -.80), .018, (0, 0, 1), 9, .006, SH_E_HEMP)
    box(mb, R, (.345, -.016, -.055), (.36, .032, .075), sh_e_v(R, SH_E_OAK), 0, bev=.009); [sh_e_bolt(mb, .345+sg*.155, -.032, -.055, .008) for sg in (-1, 1)]
    for x, s, sh_ in ((.245, 1.25, .20), (.405, .95, .13)): rod(mb, (x, -.02, -.055), (x, -.085, -.047), .009, IRONC, n=8); soft(mb, (x, -.088, -.057), (.024, .016, .022), IRONC, 2, 0, 8, 5); sh_e_hook(mb, x, -.058, -.040, s, IRONC, True, sh_)
    x = .30; rod(mb, (x, 0, -.62), (x, -.075, -.612), .009, IRONC, n=8); sh_e_cord(mb, [(x, -.055, -.602), (x+.022, -.056, -.66), (x+.006, -.056, -.74), (x-.020, -.054, -.66), (x, -.050, -.602)], .0075); sh_e_hook(mb, x, -.056, -.722, .85, '#54525A', True, .12); return mb
# ---------- corde
def p_sh_rope_wall(R):
    """Rastrelliera delle funi: tre matasse, bozzello con la sua cima, bozzello piccolo e ganci. Schiena su y = 0, alto in z = 0."""
    mb = MB(); w = 1.30; box(mb, R, (0, -.022, -.050), (w, .044, .100), sh_e_v(R, SH_E_OAK2), 0, bev=.011); box(mb, R, (0, -.030, -.006), (w+.04, .070, .022), sh_e_v(R, SH_E_OAK), 0, bev=.007); [sh_e_bolt(mb, sg*(w/2-.05), -.044, -.05, .010) for sg in (-1, 1)]
    X = (-.52, -.27, .01, .27, .50); [sh_e_peg(mb, R, x, -.055, .125) for x in X]
    sh_e_hank(mb, R, X[0], -.040, -.040, .19, .47, 6, .0130, '#B8935A'); sh_e_hank(mb, R, X[1], -.040, -.040, .16, .38, 5, .0125, '#A67E4A'); sh_e_hank(mb, R, X[3], -.040, -.040, .20, .55, 6, .0140, '#C4A064')
    x = X[2]; sh_e_cord(mb, [(x-.015, -.085, -.030), (x+.004, -.092, -.026), (x+.018, -.085, -.034), (x+.014, -.082, -.09), (x, -.082, -.135), (x-.014, -.082, -.09), (x-.015, -.085, -.034)], .008); c = sh_e_block(mb, R, x, -.082, -.118, 1.05)
    r = .062; P = [(c.x-r, c.y, c.z-.44)]+[(c.x-r, c.y, c.z-.18)]+[(c.x+r*math.cos(t), c.y, c.z+r*math.sin(t)) for t in (math.pi, 2.4, 1.57, .74, 0)]+[(c.x+r, c.y, c.z-.20), (c.x+r+.004, c.y, c.z-.56)]; sh_e_cord(mb, P, .0120, '#B08A52'); sh_e_hook(mb, c.x-r, c.y, c.z-.425, .95, IRONC, True, .10); lash(mb, (c.x-r, c.y, c.z-.40), .017, (0, 0, 1), 4, .006, SH_E_HEMP)
    q = Vector((c.x+r+.004, c.y, c.z-.56)); soft(mb, (q.x, q.y, q.z-.040), (.040, .040, .055), '#A67E4A', 2, .15, 9, 7); [tube(mb, [q+Vector((0, 0, -.03)), q+Vector((.010*math.cos(a), .010*math.sin(a), -.075)), q+Vector((.019*math.cos(a), .019*math.sin(a), -.115))], .005, .002, '#B8935A', 4, THATCH, 1) for a in (.3, 1.5, 2.8, 4.0, 5.2)]
    x = X[4]; sh_e_cord(mb, [(x-.013, -.085, -.030), (x, -.092, -.028), (x+.013, -.085, -.034), (x, -.078, -.115), (x-.013, -.085, -.034)], .0075); c = sh_e_block(mb, R, x, -.078, -.100, .72, '#7A5030'); sh_e_hook(mb, x, -.078, c.z-.075, .80, '#54525A', True, .07); return mb
# ---------- argano della chiusa
def sh_e_drum_x(mb, x, y, z, P, col, n=26):
    """Pezzo tornito con l'asse lungo X; P = (raggio, x, ombra) da sinistra a destra."""
    with put(mb, x, y, z, 0, 0, 90): turn(mb, P, col, reg=PLASTER, n=n)
def sh_e_crank_x(mb, x, y, z, a, L=.24, g=.17):
    """Manovella in fondo a un albero lungo X: braccio di ferro piatto e impugnatura di legno."""
    q = Vector((x, y+L*math.cos(a), z+L*math.sin(a))); seg(mb, random.Random(5), (x, y-.03*math.cos(a), z-.03*math.sin(a)), q, (.028, .040), IRONC, .006); sh_e_drum_x(mb, x-.026, y, z, [(0, 0, .8), (.040, 0, .9), (.040, .052, 1), (.022, .056, 1), (.020, .072, 1), (0, .074, 1)], '#54525A', 12); rod(mb, q-Vector((.02, 0, 0)), q+Vector((g+.02, 0, 0)), .011, IRONC, n=8); sh_e_drum_x(mb, q.x+.02, q.y, q.z, [(.012, 0, .7), (.021, .004, .9), (.026, g*.35, 1), (.021, g*.8, 1), (.024, g*.95, 1), (0, g, .9)], '#8A5E38', 12)
def sh_e_brace(mb, x, p, c, q, hw, t, col):
    """Saetta curva in un pezzo solo, nel piano YZ alla quota x: p, c, q = (y, z)."""
    p, c, q = Vector(p), Vector(c), Vector(q); P = [p.lerp(c, k).lerp(c.lerp(q, k), k) for k in (i/9 for i in range(10))]; T = [(P[min(i+1, 9)]-P[max(i-1, 0)]).normalized() for i in range(10)]; w = lambda i: hw*(1+.35*abs(i/4.5-1)**3); N = lambda i: Vector((-T[i].y, T[i].x))*w(i)
    with put(mb, x, 0, 0, 90): sh_e_extr(mb, [tuple(P[i]-N(i)) for i in range(10)]+[tuple(P[i]+N(i)) for i in range(9, -1, -1)], -t/2, t/2, col, .010)
def p_sh_sluice_winch(R, H=3.25):
    """Argano della chiusa. In alto, su mensola di travi, il tamburo di ferro con la catena avvolta che sale ai rinvii (a quota H, sotto la trave) e scende al banco; sotto, banco pesante con ruota dentata, cricchetto col nottolino, leva di legno e manovella. Schiena su y = 0."""
    mb = MB(); o, o2, o3, I2 = SH_E_OAK, SH_E_OAK2, SH_E_OAK3, '#54525A'; ht = .80
    # banco
    [box(mb, R, (R.uniform(-.006, .006), -.02-.76*(j+.5)/3, ht-.045), (1.52+R.uniform(-.02, .02), .76/3-.004, .090), sh_e_v(R, c), 0, bev=.014) for j, c in enumerate((o2, '#855C3C', '#7A5236'))]
    for sx in (-1, 1):
        for y in (-.13, -.68): box(mb, R, (sx*.62, y, ht/2-.05), (.135, .125, ht-.10), sh_e_v(R, o), 2, bev=.016)
        box(mb, R, (sx*.62, -.40, .055), (.175, .76, .110), sh_e_v(R, o3), 1, bev=.018); box(mb, R, (sx*.62, -.40, ht-.145), (.100, .66, .095), sh_e_v(R, o3), 1); seg(mb, R, (sx*.56, -.68, ht-.30), (sx*.34, -.68, ht-.10), (.070, .070), sh_e_v(R, o), .010); [sh_e_bolt(mb, sx*.62+q, -.745, ht-.16, .011) for q in (-.035, .035)]; box(mb, R, (sx*.62, -.785, ht-.045), (.10, .012, .094), IRONC, 2, bev=.004)
    box(mb, R, (0, -.13, .26), (1.12, .075, .110), sh_e_v(R, o3), 0); box(mb, R, (0, -.68, ht-.135), (1.12, .070, .085), sh_e_v(R, o), 0); [box(mb, R, (0, -.24-.11*j, .325), (1.24, .100, .026), sh_e_v(R, o2), 0) for j in range(2)]
    for j in range(3): sh_e_sweep(mb, [(.30+(.135-.012*j)*math.cos(a), -.27+(.105-.010*j)*math.sin(a), .356+.027*j) for a in (SH_E_TAU*i/30 for i in range(30))], .0155, sh_e_v(R, SH_E_HEMP), 6, True, .62, THATCH)
    # incastellatura sul banco: dormienti ferrati e due guance
    for y in (-.24, -.60):
        box(mb, R, (0, y, ht+.045), (1.16, .105, .090), sh_e_v(R, o3), 0, bev=.012); box(mb, R, (0, y-.004, ht+.096), (1.12, .080, .014), IRONC, 0, bev=.004); [box(mb, R, (x, y-.002, ht+.050), (.050, .122, .108), IRONC, 2, bev=.005) for x in (-.52, .54)]; [sh_e_bolt(mb, x, y-.063, ht+.05, .012) for x in (-.52, .54)]
        sh_e_extr(mb, [(-.38, ht+.10), (.44, ht+.10), (.45, ht+.27), (.10, ht+.66), (-.02, ht+.74), (-.20, ht+.74), (-.30, ht+.62), (-.36, ht+.34)], y-.032, y+.032, sh_e_v(R, o2), .010); sh_e_extr(mb, [(-.38, ht+.105), (-.30, ht+.105), (-.30, ht+.36), (-.36, ht+.36)], y-.042, y-.031, I2, .003, PLASTER)
    box(mb, R, (-.02, -.42, ht+.22), (.62, .30, .20), sh_e_v(R, o3), 0); gx, gz = -.10, ht+.545; rod(mb, (gx, -.16, gz), (gx, -.735, gz), .024, I2, n=12); sh_e_gear(mb, (gx, -.50, gz), .255, .050, 24, IRONC, False, 6, .050); sh_e_gear(mb, (gx, -.318, gz), .255, .040, 24, IRONC, False, 6, .050)
    with put(mb, gx, -.41, gz, 0, 90): turn(mb, [(.095, -.10, .5)]+[(.095+.013*abs(math.sin(i*1.5708)), -.085+.0145*i, .72+.32*(i % 2)) for i in range(13)]+[(.095, .10, .5)], SH_E_HEMP, reg=THATCH, n=18)
    sh_e_gear(mb, (gx, -.655, gz), .125, .030, 16, I2, True, 0, .034); pv = (gx+.215, -.655, gz+.045); tube(mb, [pv, (gx+.165, -.655, gz+.085), (gx+.112, -.655, gz+.068)], .017, .010, IRONC, 8, PLASTER, 3); sh_e_bolt(mb, pv[0], -.668, pv[2], .017); rod(mb, (pv[0], -.62, pv[2]), (pv[0], -.675, pv[2]), .013, I2, n=8)
    # leva: braccio pesante dalla ruota al rinvio, teste tonde con piastra
    A, B = Vector((gx-.02, gz+.02)), Vector((.33, ht+.215)); t = (B-A).normalized(); nrm = Vector((-t.y, t.x)); cap = lambda c, r, d, m=7: [c+(d*math.cos(q)+Vector((d.y, -d.x))*-math.sin(q))*r for q in (lerp(-math.pi/2, math.pi/2, i/m) for i in range(m+1))]
    yl = -.735; sh_e_extr(mb, [(p.x, p.y) for p in cap(B, .085, t)+cap(A, .118, -t)], yl-.036, yl+.034, sh_e_v(R, '#6A452C'), .013)
    for c, r in ((A, .072), (B, .056)): 
        with put(mb, c.x, yl-.034, c.y, 0, 90): turn(mb, [(r, 0, .6), (r, .010, .9), (r*.84, .014, 1.05), (r*.50, .014, .9), (r*.46, .032, 1), (r*.20, .036, 1.05), (0, .036, 1)], I2, reg=PLASTER, n=20)
        [sh_e_bolt(mb, c.x+r*.68*math.cos(q), yl-.047, c.y+r*.68*math.sin(q), .006) for q in (SH_E_TAU*i/5 for i in range(5))]
    [sh_e_extr(mb, [(p.x, p.y) for p in (A+t*q-nrm*.109, A+t*(q+.036)-nrm*.107, A+t*(q+.036)+nrm*.107, A+t*q+nrm*.109)], yl-.042, yl+.010, IRONC, .003, PLASTER) for q in (.16, .37)]
    # stanga lunga e manovella col suo pignone
    a, b = Vector((gx-.05, -.41, gz+.05)), Vector((gx-.45, -.41, gz+.36)); rod(mb, a, b, .026, sh_e_v(R, o2), .021, 12, W_PAINT[1]); rod(mb, a.lerp(b, .86), a.lerp(b, .90), .027, IRONC, n=12); rod(mb, a.lerp(b, .985), a.lerp(b, 1.02), .025, IRONC, n=12)
    cx, cz = -.285, ht+.295; rod(mb, (cx, -.26, cz), (cx, -.745, cz), .020, I2, n=10); sh_e_gear(mb, (cx, -.50, cz), .070, .056, 9, I2, False, 0, .022); sh_e_gear(mb, (cx, -.318, cz), .070, .046, 9, I2, False, 0, .022)
    with put(mb, cx, -.645, cz, 0, 90): turn(mb, [(.072, 0, .6), (.072, .014, .9), (.050, .020, 1), (.034, .050, .9), (.030, .092, 1)], IRONC, reg=PLASTER, n=18)
    k = Vector((cx-.075, -.742, cz-.175)); seg(mb, R, (cx+.012, -.742, cz+.028), k, (.034, .026), IRONC, .006); rod(mb, k, k+Vector((0, -.05, 0)), .011, I2, n=8)
    with put(mb, k.x, k.y-.02, k.z, 0, 90): turn(mb, [(.013, 0, .7), (.021, .006, .9), (.027, .055, 1), (.021, .115, 1), (.024, .135, 1), (0, .142, .9)], '#8A5E38', reg=W_PAINT[1], n=12)
    # rinvio della catena, in asse con la testa bassa della leva
    wx, wy, wz, wr = B.x, -.665, B.y, .088; rod(mb, (wx, -.55, wz), (wx, -.72, wz), .022, I2, n=10)
    with put(mb, wx, wy, wz, 0, 90): turn(mb, [(0, -.032, .5), (wr+.032, -.032, .7), (wr+.032, -.022, .9), (wr-.012, -.008, .5), (wr-.012, .008, .6), (wr+.032, .022, .9), (wr+.032, .030, 1), (0, .030, .8)], IRONC, reg=PLASTER, n=22)
    # mensola alta, montanti a muro e saette
    zs = 2.28; S0, S1 = -.54, .70
    for x in (-.42, .58): box(mb, R, (x, -.055, 2.25), (.13, .11, 1.42), sh_e_v(R, o), 2, bev=.014); sh_e_brace(mb, x, (-.085, 1.62), (-.20, 2.06), (-.50, zs-.10), .045, .095, sh_e_v(R, o3)); box(mb, R, (x, -.30, zs-.055), (.105, .56, .100), sh_e_v(R, o2), 1); [sh_e_bolt(mb, x, -.112, z, .012) for z in (1.72, 2.52, 2.84)]
    for y in (-.17, -.52): box(mb, R, ((S0+S1)/2, y, zs+.055), (S1-S0, .105, .120), sh_e_v(R, o2), 0, bev=.014)
    [sh_e_bolt(mb, x, -.5735, zs+.055, .019) for x in (-.42, .08, .58)]; [box(mb, R, (x, -.345, zs+.125), (.13, .46, .030), IRONC, 1, bev=.006) for x in (-.27, .47)]; box(mb, R, (.10, -.345, zs+.09), (.58, .24, .036), sh_e_v(R, o3), 0)
    # tamburo
    dx, dy, dz = .10, -.345, zs+.415; r0, rf = .125, .245
    for x in (-.285, .485):
        with put(mb, x, dy, 0, 90): sh_e_extr(mb, [(-.20, zs+.14), (.20, zs+.14), (.17, zs+.20), (.075, dz-.02), (.062, dz+.045), (0, dz+.075), (-.062, dz+.045), (-.075, dz-.02), (-.17, zs+.20)], -.022, .022, IRONC, .007, PLASTER)
        sh_e_drum_x(mb, x-.036, dy, dz, [(0, 0, .7), (.044, 0, .8), (.048, .008, 1), (.048, .064, 1), (.044, .072, 1), (0, .072, .9)], I2, 14)
        for q in (-.16, .16): soft(mb, (x, dy+q, zs+.135), (.032, .032, .026), I2, 2.4, 0, 7, 5)
    sh_e_drum_x(mb, dx-.42, dy, dz, [(0, 0, .8), (.026, 0, 1), (.026, .96, 1), (0, .96, 1)], I2, 12); fl = lambda sg: [(r0, -.018, .5), (rf-.006, -.018, .75), (rf, -.012, .95), (rf, .012, 1.05), (rf-.006, .018, 1), (rf-.036, .018, .95), (rf-.040, .010, .7), (r0+.01, .010, .8), (r0, .018, .8)]
    [sh_e_drum_x(mb, dx+q, dy, dz, fl(q), IRONC, 32) for q in (-.315, .315)]; n = 22; sh_e_drum_x(mb, dx-.30, dy, dz, [(0, 0, .6)]+[(r0+(.012 if i % 2 else 0), .60*i/n, 1. if i % 2 else .62) for i in range(n+1)]+[(0, .60, .6)], '#5A524E', 24)
    for q in (-.315, .315): [soft(mb, (dx+q+sg*.018, dy+(rf-.020)*math.cos(a), dz+(rf-.020)*math.sin(a)-.010), (.014, .022, .022), I2, 2, 0, 6, 4) for sg in (-1, 1) for a in (SH_E_TAU*i/10 for i in range(10))]
    sh_e_crank_x(mb, .615, dy, dz, -.55, .22, .15); rl = r0+.036
    # catena: dal rinvio del banco sale al tamburo, tre giri, poi ai rinvii in alto e giu' dall'altra parte, agganciata al dormiente
    xc = wx+wr; helix = [(lerp(xc-.03, dx-.205, i/84), dy-rl*math.cos(SH_E_TAU*i/28), dz+rl*math.sin(SH_E_TAU*i/28)) for i in range(85)]; up = dy-rl
    low = [(wx+wr*math.cos(q), wy, wz+wr*math.sin(q)) for q in (-2.4, -1.9, -1.4, -.9, -.4, 0)]; q1, q2, rt, ht_ = dx-.235, S0-.115, .062, H-.18
    sh_e_chain(mb, low+[(xc, lerp(wy, up, .3), lerp(wz, dz, .3)), (xc-.01, lerp(wy, up, .8), lerp(wz, dz, .85))]+helix, .074)
    top = [(q1, up, dz), (q1, lerp(up, -.50, .5), (dz+ht_)/2), (q1, -.50, ht_)]+[(q1-rt+rt*math.cos(a), -.50, ht_+rt*math.sin(a)) for a in (.6, 1.2)]+[(q1-rt, -.50, ht_+rt), (q2+rt, -.50, ht_+rt)]+[(q2+rt+rt*math.cos(a), -.50, ht_+rt*math.sin(a)) for a in (2.0, 2.6, 3.14)]+[(q2, -.50, 2.1), (q2, -.52, 1.30)]; sh_e_chain(mb, top, .074)
    sh_e_hook(mb, q2, -.52, 1.29, 1.25, IRONC, True, .17); zz = 1.29-.0625-.2125-.095; sh_e_sweep(mb, [(q2+.055+.052*math.cos(a), -.52, zz+.004+.052*math.sin(a)-.02) for a in (SH_E_TAU*i/14 for i in range(14))], .0095, I2, 6, True); sh_e_chain(mb, [(q2+.055, -.52, zz-.065), (q2+.085, -.55, ht+.105)], .050, .046, .0075)
    box(mb, R, ((q1+q2)/2, -.50, H-.035), (.68, .13, .070), sh_e_v(R, o), 0, bev=.012)
    for x in (q1-rt, q2+rt):
        [box(mb, R, (x, -.50+sg*.037, ht_+.055), (.040, .009, .190), IRONC, 2, bev=.003) for sg in (-1, 1)]
        with put(mb, x, -.50, ht_, 0, 90): turn(mb, [(0, -.042, .7), (.012, -.042, .9), (.012, -.026, .9), (rt+.012, -.026, .8), (rt+.012, -.018, 1), (rt-.022, 0, .6), (rt+.012, .018, 1), (rt+.012, .026, 1), (.012, .026, .9), (.012, .050, 1), (0, .050, 1)], I2, reg=PLASTER, n=18)
    # bozzello e cima verso il tamburino del banco
    bx = -.02; tube(mb, [(bx, -.52, zs), (bx, -.52, zs-.045), (bx+.020, -.52, zs-.070), (bx+.026, -.52, zs-.045)], .011, .006, IRONC, 8, PLASTER); c = sh_e_block(mb, R, bx+.010, -.50, zs-.050, 1.35); r = .078
    P = [(gx-.075, -.41, gz+.085), (lerp(gx-.075, c.x-r, .6), lerp(-.41, c.y, .6), lerp(gz+.08, c.z, .6))]+[(c.x+r*math.cos(q), c.y, c.z+r*math.sin(q)) for q in (math.pi, 2.4, 1.57, .74, 0)]+[(lerp(c.x+r, gx+.085, .4), lerp(c.y, -.41, .4), lerp(c.z, gz+.08, .4)), (gx+.085, -.41, gz+.075)]; sh_e_cord(mb, P, .0135)
    sh_e_cord(mb, [(-.44, -.50, zs-.005), (-.43, -.55, zs-.10), (-.34, -.56, zs-.26), (-.20, -.545, zs-.30), (c.x-.055, -.515, c.z-.05), (c.x-.045, -.50, c.z+.03)], .0115); lash(mb, (-.42, -.545, zs-.075), .020, (0, 0, 1), 3, .0065, SH_E_HEMP)
    # oliatore, chiave e straccio
    with put(mb, .63, -.60, ht+.001, 200): turn(mb, [(0, 0, .5), (.048, 0, .7), (.052, .010, 1), (.046, .070, 1), (.018, .100, .95), (.012, .112, 1), (.012, .125, 1), (0, .127, 1)], '#A9793C', reg=PLASTER, n=16); tube(mb, [(.010, 0, .118), (.060, 0, .165), (.130, 0, .200)], .008, .003, '#A9793C', 7, PLASTER); sh_e_sweep(mb, [(-.044, 0, .030), (-.075, 0, .040), (-.078, 0, .080), (-.030, 0, .092)], .005, '#A9793C', 6)
    with put(mb, .22, -.735, ht+.006, 14): box(mb, R, (0, 0, 0), (.20, .020, .010), STEEL, 0, bev=.003); [box(mb, R, (sg*.110, q*.013, 0), (.045, .012, .013), STEEL, 0, Matrix.Rotation(q*.35*sg, 4, 'Z'), .003) for sg in (-1, 1) for q in (-1, 1)]
    return mb
# ---------- barile
def p_sh_water_barrel(R, r=.40, h=.92):
    """Barile grande dell'acqua: doghe vere, sei cerchi di ferro ribaditi, acqua a filo, pompetta d'ottone sull'asse, rubinetto e corda. Origine al centro a terra, rubinetto a -Y."""
    mb = MB(); n = 22; rz = lambda z: r*(.86+.14*math.sin(math.pi*(.06+.88*z/h))); turn(mb, [(0, .03, .3), (rz(0)-.02, .03, .4), (rz(h*.5)-.014, h*.5, .4), (rz(h)-.02, h-.03, .4)], '#3A281C', reg=PLASTER, n=22)
    for i in range(n):
        a0, a1 = SH_E_TAU*i/n, SH_E_TAU*(i+1)/n; dr = R.uniform(-.003, .004); hh = h+R.uniform(-.006, .006); U = (.0, .10, .90, 1.); c = R.choice((SH_E_OAK, SH_E_OAK2, '#84593A', '#75503A')); f = lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), hh*v)))(lerp(a0, a1, u), rz(hh*v)+dr-(.010 if u in (0., 1.) else 0))
        W_ = [math.sin(math.pi/2*j/8)**1. if 0 else j/8 for j in range(9)]; m = 9; g = lambda u, v: .62 if u in (0., 1.) else 1-.16*(v < .1)-.08*n3((i, v*7, 0), 1.)
        with tint(mb, sh_e_v(R, c, .10)):
            mb.add([f(u, v) for u in U for v in W_], [(p*m+q, (p+1)*m+q, (p+1)*m+q+1, p*m+q+1) for p in range(3) for q in range(8)], [uv(W_PAINT[i % len(W_PAINT)], .1+.45*v, .2+.6*u) for u in U for v in W_], [g(u, v) for u in U for v in W_])
            q0, q1 = rz(h)+dr, rz(h)-.034; T = [(q0, a0+.012, hh), (q0, a1-.012, hh), (q1, a1-.012, hh), (q1, a0+.012, hh), (q1-.006, a1-.012, h-.16), (q1-.006, a0+.012, h-.16)]; mb.add([(q*math.cos(a), q*math.sin(a), z) for q, a, z in T], [(0, 1, 2, 3), (3, 2, 4, 5)], [uv(W_PAINT[i % len(W_PAINT)], .2+.1*(k % 2), .3+.1*(k//2)) for k in range(6)], [1.05, 1.05, .92, .92, .4, .4], smooth=False)
    for z, w in ((.055, .050), (.20, .042), (.345, .036), (h-.345, .036), (h-.20, .042), (h-.060, .050)): e = .006; turn(mb, [(rz(z-w/2)-.004, z-w/2, .5), (rz(z-w/2)+e+.004, z-w/2, .75), (rz(z)+e+.006, z, 1), (rz(z+w/2)+e+.004, z+w/2, 1.05), (rz(z+w/2)-.004, z+w/2, .8)], IRONC, reg=PLASTER, n=36); [soft(mb, ((rz(z)+e+.004)*math.cos(a), (rz(z)+e+.004)*math.sin(a), z-.009), (.018, .018, .018), '#77757C', 2, 0, 6, 4) for a in (1.0+z*3+k for k in (0, .10, 3.0, 3.1))]
    zw = h-.075; rw = rz(h)-.036
    with sh_e_raw(mb, GLAZE): a_, b_ = hx('#3E5A62'), hx('#7E9A9A'); K = 8; mb.add([(0, 0, zw)]+[(rw*(j+1)/K*math.cos(SH_E_TAU*i/28), rw*(j+1)/K*math.sin(SH_E_TAU*i/28), zw+.0035*math.sin((j+1)*2.1)) for j in range(K) for i in range(28)], [(0, 1+i, 1+(i+1) % 28) for i in range(28)]+[(1+j*28+i, 1+(j+1)*28+i, 1+(j+1)*28+(i+1) % 28, 1+j*28+(i+1) % 28) for j in range(K-1) for i in range(28)], [uv(PLASTER, .4, .4)]*(1+28*K), [a_]+[sh_e_mix(a_, b_, max(0, math.sin((j+1)*2.1))*.55+.12*math.sin(i*.6)) for j in range(K) for i in range(28)])
    # asse di traverso con la pompetta tornita della tavola
    with put(mb, 0, 0, 0, 24):
        box(mb, R, (0, .085, h+.016), (2*r*.90, .150, .026), sh_e_v(R, '#8A6040'), 0, bev=.007); turn(mb, [(0, 0, .5), (.058, 0, .7), (.062, .010, 1), (.050, .022, 1), (.026, .040, .85), (.018, .075, 1), (.024, .088, 1.05), (.018, .100, .9), (.040, .128, 1), (.076, .165, 1.05), (.080, .176, 1.1), (.060, .196, 1), (.028, .240, 1), (.013, .285, 1), (.019, .298, 1.05), (.011, .312, 1), (0, .330, 1)], BRASS, (.10, .085, h+.029), PLASTER, 22, 1)
        tube(mb, [(.155, .085, h+.200), (.205, .085, h+.215), (.225, .085, h+.180), (.225, .085, h+.155)], .013, .010, BRASS, 9, PLASTER); bowl(mb, -.17, .085, h+.029, .072, BRASS)
    # rubinetto d'ottone con la corda
    zt = .235; y = -rz(zt)
    with put(mb, 0, y, zt, 0, 90): turn(mb, [(.044, -.006, .6), (.046, .010, 1), (.030, .018, .9), (.022, .030, .9), (.022, .075, 1), (.030, .082, 1), (.030, .096, 1.05), (.020, .102, 1), (.019, .125, 1)], BRASS, reg=PLASTER, n=16)
    tube(mb, [(0, y-.115, zt), (0, y-.155, zt-.002), (0, y-.172, zt-.030), (0, y-.172, zt-.066)], .019, .016, BRASS, 12, PLASTER); turn(mb, [(.014, -.072, .5), (.021, -.070, .9), (.021, -.058, 1.05), (.016, -.054, .9)], BRASS, (0, y-.172, zt), PLASTER, 12); turn(mb, [(.016, 0, .8), (.016, .038, 1), (.011, .046, 1), (.010, .062, 1), (0, .064, 1)], BRASS, (0, y-.089, zt+.018), PLASTER, 12); tube(mb, [(-.050, y-.089, zt+.076), (0, y-.089, zt+.070), (.050, y-.089, zt+.076)], .0085, .0085, BRASS, 8, PLASTER); [soft(mb, (sg*.052, y-.089, zt+.066), (.022, .022, .022), BRASS, 2, 0, 8, 6) for sg in (-1, 1)]
    rr = rz(h*.5)+.017; P = [(rr*math.cos(a), rr*math.sin(a), h*.5+.010*math.sin(a*2)+z) for z, A_ in ((-.013, 0), (.013, 1)) for a in (SH_E_TAU*i/60 for i in range(60))]; [sh_e_sweep(mb, sh_e_even(P[60*k:60*k+60]+[P[60*k]], .026), .0125, sh_e_v(R, SH_E_HEMP, .06), 6, False, .62, THATCH) for k in (0, 1)]
    g = -1.05; q = Vector((math.cos(g), math.sin(g), 0)); p0 = q*(rr+.012)+Vector((0, 0, h*.5)); soft(mb, tuple(p0-Vector((0, 0, .03))), (.060, .060, .060), SH_E_HEMP, 2, .16, 10, 7); sh_e_cord(mb, [p0, p0+q*.022+Vector((.010, 0, -.12)), p0+q*.030+Vector((0, 0, -.30)), q*(rr+.05)+Vector((0, 0, .022)), q*(rr+.11)+Vector((.09, .03, .014)), q*(rr+.02)+Vector((.16, .09, .014))], .0125)
    return mb
# ---------- sgabello
def p_sh_plaid_stool(R, w=.44, d=.36, h=.46):
    """Sgabello con la seduta di paglia intrecciata a quarti e il panno a righe che scende da un lato. Origine al centro."""
    mb = MB(); o, o2, o3 = SH_E_OAK, SH_E_OAK2, SH_E_OAK3; L = {(sx, sy): (Vector((sx*(w/2-.005), sy*(d/2-.005), 0)), Vector((sx*(w/2-.050), sy*(d/2-.050), h-.012))) for sx in (-1, 1) for sy in (-1, 1)}
    for p, q in L.values(): seg(mb, R, p, q, (.050, .050), sh_e_v(R, o2), .009)
    at_ = lambda s, z: L[s][0].lerp(L[s][1], z/(h-.012))
    for z, pr in ((.135, (((-1, -1), (-1, 1)), ((1, -1), (1, 1)))), (.185, (((-1, -1), (1, -1)), ((-1, 1), (1, 1)))), (h-.050, (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))))): [seg(mb, R, at_(a, z), at_(b, z), (.030, .038) if z < .3 else (.034, .050), sh_e_v(R, o3 if z < .3 else o), .007) for a, b in pr]
    ax, ay = w/2-.008, d/2-.008; k = 13
    for i in range(k):
        t = i/k; a, b = ax*(1-t), ay*(1-t); c = min(.02, a*.4, b*.4); z = h-.008+.018*math.sin(math.pi*min(1, t*2.0+.15))-.010*t; P = []
        for (x0, y0), (x1, y1) in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))): u = Vector((x1-x0, y1-y0)).normalized(); m = max(2, round(math.dist((x0, y0), (x1, y1))/.045)); P += [(lerp(x0+u.x*c, x1-u.x*c, j/m), lerp(y0+u.y*c, y1-u.y*c, j/m), z-.006*(j in (0, m))) for j in range(m+1)]
        sh_e_sweep(mb, P, .0100 if i < k-1 else .013, sh_e_v(R, '#C09A58', .14), 6, True, 0, THATCH)
    box(mb, R, (0, 0, h-.024), (2*ax-.016, 2*ay-.016, .032), '#8A6A3C', 0, bev=.004)
    Wb, Lb = .33, .74; S = sh_e_even(sh_e_path([(-.10, 0, h+.031), (.02, 0, h+.034), (.13, 0, h+.034), (w/2+.012, 0, h+.020), (w/2+.040, 0, h-.07), (w/2+.040, 0, h-.20), (w/2+.050, 0, .075)], .02), Lb/30); T = len(S)-1
    def f(u, v): q = v*T; i = min(T-1, int(q)); p = S[i].lerp(S[i+1], q-i); g = min(1, max(0, (v-.36)/.2)); fo = math.sin(u*SH_E_TAU*2.4+.6+v*1.5); return Vector((p.x+g*(.014+.018*fo)+.05*(u-.5)*(1-g), -.035+(u-.5)*Wb*lerp(1., .92, g)+.05*(v-.4)*(1-g)-.03*v*g, p.z+(1-g)*(.008+.008*fo+.006*math.sin(v*21+u*4))+.10*g*(u-.5)*(v-.3)))
    sh_e_plaid(mb, f, Wb, Lb, ('#A88460', '#6E4A38', '#D8BE90'), .125, True, True, .005, lambda u, v: .90+.18*math.sin(u*SH_E_TAU*2.4+1.4+v*1.5)); [(lambda p: tube(mb, [p+Vector((0, 0, .008)), p+Vector((.002, R.uniform(-.005, .005), -.018)), p+Vector((.003, R.uniform(-.008, .008), -.040))], .0045, .002, '#9A7450', 4, PLASTER, 1, caps=False))(f((i+.5)/14, .995)) for i in range(14)]
    return mb
