"""Primitive degli oggetti di scena visti da vicino (D-055, zero crediti): doghe, cerchi di ferro, vimini intrecciato, funi, assi consumate.
Eseguito sia da props_fine.py (arredi sciolti) sia da village_kit/build.py (pezzi del kit): usa solo MB, uv, n3, C, WOODS, ENDS, PLASTER, IRON,
lerp, tint e put. Metri, Z in alto. Ogni funzione rispetta C.lod: 0 vicino, 1 e 2 lontano. Le UV hanno la scala vera dell'atlante (2,1 m per
striscia lungo la fibra, 0,26 m di traverso), cosi' la venatura non si stira."""
F_WALN, F_OAK, F_HONEY, F_PALE, F_GREY = '#5E4030', '#8A5F3C', '#9A6E46', '#B98A56', '#8E8272'
F_IRON, F_RUST, F_ROPE, F_WICK, F_WICKD = '#8A8680', '#9C6C52', '#C2A06A', '#B58748', '#8A6234'


@contextmanager
def f_tint(mb, col):
    """Come tint; col = None lascia il legno naturale dell'atlante, chiaro e caldo (casse, cavalletti, staccionate)."""
    if col is None:
        yield
    else:
        with tint(mb, col):
            yield


@contextmanager
def f_ends(mb, col):
    """Gli anelli dell'atlante sono arancio acceso: le teste prendono il tono smorzato dell'asse a cui appartengono."""
    if col is None:
        yield
        return
    o, w = getattr(mb, 't', None), hx(col)
    k = min(1.25, .50+.95*max(w))
    mb.t = (.72*k, .67*k, .84*k)
    try:
        yield
    finally:
        mb.t = o


def f_lod(a, b, c):
    return (a, b, c)[C.lod]


def f_frame(axis):
    """Due versori ortogonali a un asse."""
    z = Vector(axis).normalized()
    x = z.cross(Vector((0, 0, 1)) if abs(z.z) < .9 else Vector((0, 1, 0))).normalized()
    return x, z.cross(x)


def f_grid(mb, P, reg, us, cs, close=False, smooth=True, flip=False):
    """Superficie da una griglia P[riga][colonna]; us e cs hanno la stessa forma. close: l'ultima colonna si unisce alla prima."""
    m, n = len(P), len(P[0])
    vs, uu, cc = [q for r in P for q in r], [uv(reg, *q) for r in us for q in r], [q for r in cs for q in r]
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n if close else n-1)]
    mb.add(vs, [f[::-1] for f in fs] if flip else fs, uu, cc, smooth=smooth)


def f_wood_uv(R, col=None):
    """Punto di partenza casuale nella striscia di legno: (regione, u0, v0). Con una tinta usa le strisce quasi bianche."""
    return R.choice(W_PAINT if col else W_NAT), R.uniform(0, .5), R.uniform(.04, .6)


def f_staves(mb, R, prof, n=16, t=.018, col=F_HONEY, gap=.0035, uneven=.004, inner=True, floor=None, a0=0., a1=360.):
    """Doghe vere, una per una: prof = [(raggio, z), ...] dal basso in alto, t spessore, uneven dislivello delle teste in cima.
    Ogni doga ha tinta, venatura e testa sue e gli spigoli smussati; fra due doghe resta una fessura scura. floor = quota del fondo interno."""
    n = f_lod(n, max(8, n*2//3), 8)
    if C.lod == 2:
        prof = [prof[0], prof[len(prof)//2], prof[-1]]
    da = math.radians(a1-a0)/n
    zs = prof[-1][1]
    for i in range(n):
        reg, u0, v0 = f_wood_uv(R, col)
        q, warm, dz, dr = R.uniform(.80, 1.04), R.uniform(-.04, .04), R.uniform(-uneven, uneven), R.uniform(-.0016, .0016)
        tone = (q*(1+warm), q, q*(1-warm))
        a = math.radians(a0)+da*(i+.5)
        ks = ((-1, 0.), (-.80, 1.), (.80, 1.), (1, 0.)) if C.lod == 0 else ((-1, 1.), (1, 1.))
        P, U, K = [], [], []
        for j, (r, z) in enumerate(prof):
            z_ = z+(dz if j == len(prof)-1 else 0)
            half = da/2-gap/2/max(r, .02)
            row = []
            for k, up in ks:
                rr = r+dr-(1-up)*min(.006, t*.35)
                b = a+half*k
                row.append((rr*math.cos(b), rr*math.sin(b), z_))
            P.append(row)
            U.append([(u0+z/2.1, v0+(k+1)*half*r/.26) for k, _ in ks])
            shade = lerp(.74, 1., min(1, z/max(zs*.35, 1e-3)))
            K.append([tuple(c*shade*(1 if up else .55) for c in tone) for _, up in ks])
        with f_tint(mb, col):
            f_grid(mb, P, reg, U, K, smooth=C.lod > 0)
            if inner:
                (r, z), (r0, z0) = prof[-1], prof[0]
                z, half = z+dz, da/2-gap/2/r
                ring = lambda rr, zz: [(rr*math.cos(a+half*k), rr*math.sin(a+half*k), zz) for k in (-1, 1)]
                b_ = .0035 if C.lod == 0 else 0
                with f_ends(mb, col):
                    f_grid(mb, [ring(r+dr-(.006 if C.lod == 0 else 0), z), ring(r-t+b_, z+b_*.4)], ENDS[0], [[(.2, .3), (.5, .3)], [(.2, .42), (.5, .42)]], [[tuple(c*1.06 for c in tone)]*2]*2, smooth=False)
                low = floor if floor is not None else z0
                ring = lambda rr, zz: [(rr*math.cos(a+da/2*k), rr*math.sin(a+da/2*k), zz) for k in (-1.04, 1.04)]
                f_grid(mb, [ring(r-t+b_, z+b_*.4), ring(f_radius(prof, (z+low)/2)-t, (z+low)/2), ring(f_radius(prof, low)-t, low)], reg, [[(u0+zz/2.1, v0), (u0+zz/2.1, v0+.25)] for zz in (z, (z+low)/2, low)], [[tuple(c*s for c in tone)]*2 for s in (.86, .60, .38)], smooth=False)


def f_radius(prof, z):
    """Raggio del profilo a una quota."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z <= z1:
            return lerp(r0, r1, max(0, (z-z0)/max(z1-z0, 1e-6)))
    return prof[-1][0]


def f_disc(mb, R, r, z, col=F_HONEY, boards=5, t=0., gap=.003, down=False, dome=0.):
    """Fondo o coperchio tondo fatto di assi affiancate; t > 0 aggiunge il bordo."""
    boards = f_lod(boards, boards, 1)
    for i in range(boards):
        x0, x1 = -r+2*r*i/boards+gap/2, -r+2*r*(i+1)/boards-gap/2
        reg, u0, v0 = f_wood_uv(R, col)
        q = R.uniform(.82, 1.04)
        dz = R.uniform(-.0015, .0015)
        m = f_lod(4, 3, 8)
        xs = [lerp(x0, x1, k/m) for k in range(m+1)]
        h = [math.sqrt(max(0, r*r-x*x)) for x in xs]
        rows = [[(x, s*y, z+dz+dome*(1-(x*x+y*y)/(r*r))) for x, y in zip(xs, h)] for s in (-1, 1)]
        mid = [(x, 0, z+dz+dome*(1-x*x/(r*r))) for x in xs]
        P = [rows[0], mid, rows[1]]
        U = [[(u0+(p[1]+r)/2.1, v0+(p[0]-x0)/.26) for p in w] for w in P]
        edge = lambda k: .80 if k in (0, m) else 1.
        with f_tint(mb, col):
            f_grid(mb, P, reg, U, [[q*edge(k) for k in range(m+1)]]*3, flip=down, smooth=False)
            if t:
                for s, w in ((0, rows[0]), (1, rows[1])):
                    f_grid(mb, [[(p[0], p[1], p[2]-t) for p in w], w], ENDS[0], [[(.2+.05*k, .3) for k in range(m+1)], [(.2+.05*k, .36) for k in range(m+1)]], [[q*.7]*(m+1), [q]*(m+1)], flip=bool(s), smooth=False)


def f_hoop(mb, R, r, z, w=.028, t=.0035, col=F_IRON, cone=0., n=28, rivets=2, a=None):
    """Cerchio di ferro battuto con la sovrapposizione delle due teste ribattute; cone = quanto il raggio cresce da sotto a sopra."""
    n = f_lod(n, 14, 8)
    a = R.uniform(0, 6.28) if a is None else a
    wob = [R.uniform(-.0012, .0012) for _ in range(n)]
    sec = ((0, 0), (t, .12), (t, .88), (0, 1)) if C.lod == 0 else ((t, 0), (t, 1))
    P, U, K = [], [], []
    for k, (o, v) in enumerate(sec):
        rr = r+o+cone*v
        P.append([((rr)*math.cos(a+2*math.pi*i/n), (rr)*math.sin(a+2*math.pi*i/n), z+w*(v-.5)+wob[i]) for i in range(n)])
        U.append([(abs((i/n*4) % 2-1), .2+.2*v) for i in range(n)])
        K.append([(.72, 1., 1.06, .80)[k] if C.lod == 0 else 1.]*n)
    with f_tint(mb, col):
        f_grid(mb, P, IRON, U, K, close=True)
        if C.lod == 0:
            da = .16
            Q = [[((r+cone*v+t*(1.0+.95*e))*math.cos(a+da*s), (r+cone*v+t*(1.0+.95*e))*math.sin(a+da*s), z+w*(v-.5)) for s, e in ((-1, 0), (-.96, 1), (.96, 1), (1, 0))] for v in (.04, .96)]
            f_grid(mb, Q, IRON, [[(.1*k, .1) for k in range(4)], [(.1*k, .3) for k in range(4)]], [[.7, 1.08, 1.08, .7]]*2, smooth=False)
            for i in range(rivets):
                b = a+da*(.55 if i % 2 else -.55)
                f_nail(mb, ((r+cone/2+t*1.9)*math.cos(b), (r+cone/2+t*1.9)*math.sin(b), z), (math.cos(b), math.sin(b), 0), .0055, col=None)


def f_nail(mb, p, n, r=.006, col=F_IRON, h=.45):
    """Testa di chiodo o ribattino bombata, orientata lungo n; solo da vicino."""
    if C.lod:
        return
    x, y = f_frame(n)
    n, p = Vector(n).normalized(), Vector(p)
    vs = [p+x*math.cos(k*1.0472)*r+y*math.sin(k*1.0472)*r for k in range(6)]+[p+n*r*h+x*math.cos(k*1.0472)*r*.6+y*math.sin(k*1.0472)*r*.6 for k in range(6)]+[p+n*r*h*1.25]
    fs = [(k, (k+1) % 6, 6+(k+1) % 6, 6+k) for k in range(6)]+[(6+k, 6+(k+1) % 6, 12) for k in range(6)]
    if x.cross(y).dot(n) < 0:
        fs = [f[::-1] for f in fs]
    go = lambda: mb.add(vs, fs, [uv(IRON, .4+.02*k, .4) for k in range(13)], [.72]*6+[1.05]*6+[1.12])
    if col:
        with f_tint(mb, col):
            go()
    else:
        go()


def f_curve(pts, k=5):
    """Punti di una curva morbida (Catmull-Rom) che passa per pts."""
    P = [Vector(p) for p in pts]
    if len(P) < 3:
        return [P[0].lerp(P[-1], j/k) for j in range(k+1)]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    out = []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]
        out += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (j/k for j in range(k))]
    return out+[P[-2]]


def f_tube(mb, pts, r, r1=None, col=F_IRON, n=6, k=5, reg=None, flat=1., caps=True, wob=0., shade=None, closed=False):
    """Tondino, vimini o manico lungo una curva; r in r1 lungo il pezzo, flat schiaccia la sezione."""
    C_ = f_curve(pts, max(1, k if C.lod == 0 else k//2)) if k > 1 else [Vector(p) for p in pts]
    n = f_lod(n, max(4, n*2//3), 3)
    m = len(C_)
    r1 = r if r1 is None else r1
    N = f_frame(C_[1]-C_[0])[0]
    P, U, K, L = [], [], [], 0.
    sd = (C_[0].x*31+C_[0].y*17+C_[0].z*7) % 40
    for i, p in enumerate(C_):
        if closed:
            T = (C_[(i+1) % (m-1)]-C_[(i-1) % (m-1)]).normalized()
        else:
            T = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized()
        N = (N-T*N.dot(T)).normalized()
        B = T.cross(N)
        L += (p-C_[i-1]).length if i else 0
        q = lerp(r, r1, i/(m-1))*(1+wob*2*n3(p, 9, sd))
        P.append([p+(N*math.cos(6.2832*j/n)+B*math.sin(6.2832*j/n)*flat)*q for j in range(n)])
        U.append([(.05+.9*abs((L/2.1) % 2-1), .2+.3*abs(2*j/n-1)) for j in range(n)])
        s = shade(i/(m-1)) if shade else 1.
        K.append([s*(.86+.14*math.sin(6.2832*j/n+.8)) for j in range(n)])
    go = lambda: (f_grid(mb, P, reg or (IRON if col in (F_IRON, F_RUST) else W_PAINT[1]), U, K, close=True), caps and not closed and mb.add(P[0]+P[-1], [tuple(range(n))[::-1], tuple(range(n, 2*n))], [uv(ENDS[0] if reg is None and col not in (F_IRON, F_RUST) else PLASTER, .4+.05*math.cos(j), .4+.05*math.sin(j)) for j in range(2*n)], [.85]*(2*n), smooth=False))
    if col:
        with f_tint(mb, col):
            go()
    else:
        go()


def f_rope(mb, pts, r=.012, col=F_ROPE, turns=None, strands=3, k=6):
    """Fune a trefoli ritorti lungo una curva; da lontano un tubo solo."""
    if C.lod:
        f_tube(mb, pts, r, col=col, n=5, k=k)
        return
    C_ = f_curve(pts, k)
    L = sum((b-a).length for a, b in zip(C_, C_[1:]))
    turns = turns or L/(r*7.5)
    m = max(4, min(260, int(turns*5)))
    acc = [0.]
    for a, b in zip(C_, C_[1:]):
        acc.append(acc[-1]+(b-a).length)
    def at(s):
        i = next((q for q in range(1, len(acc)) if acc[q] >= s-1e-9), len(acc)-1)
        t = (s-acc[i-1])/max(acc[i]-acc[i-1], 1e-9)
        return C_[i-1].lerp(C_[i], t), (C_[i]-C_[i-1]).normalized()
    N = f_frame(C_[1]-C_[0])[0]
    F = []
    for i in range(m+1):
        p, T = at(L*i/m)
        N = (N-T*N.dot(T)).normalized()
        F.append((p, N.copy(), T.cross(N)))
    for s in range(strands):
        ph = 6.2832*s/strands
        f_tube(mb, [p+(N*math.cos(ph+6.2832*turns*i/m)+B*math.sin(ph+6.2832*turns*i/m))*r*.52 for i, (p, N, B) in enumerate(F)], r*.56, col=col, n=4, k=1, reg=PLASTER, shade=lambda t, s=s: (.86, 1., .93)[s % 3])


def f_board(mb, R, c, size, long=0, col=F_OAK, rot=None, wear=.004, bev=.006, split=0., seg=None, tone=None):
    """Asse vera: smussi, bordo lungo mangiato dall'uso, teste con gli anelli e, con split, una spaccatura in testa. size = (x, y, z), long = asse della fibra."""
    if C.lod == 2:
        with f_tint(mb, col):
            plank(mb, R, c, size, rot, long, 0)
        return
    hx_ = [s/2 for s in size]
    ax = [q for q in range(3) if q != long]
    wide, thin = (ax if size[ax[0]] >= size[ax[1]] else ax[::-1])
    L, W, T_ = hx_[long], hx_[wide], hx_[thin]
    b = min(bev, T_*.6, W*.6)
    seg = seg or f_lod(max(2, min(10, round(size[long]/.13))), 1, 1)
    M = Matrix.Translation(Vector(c)) @ (rot.to_4x4() if rot else Matrix())
    e = [Vector((0, 0, 0)) for _ in range(3)]
    e[0][long], e[1][wide], e[2][thin] = 1, 1, 1
    if e[0].cross(e[1]).dot(e[2]) < 0:
        e[1] = -e[1]
    reg, u0, v0 = f_wood_uv(R, col)
    q, warm, sd = tone or R.uniform(.82, 1.04), R.uniform(-.04, .04), R.uniform(0, 90)
    u0 = min(u0, max(0, 1-size[long]/2.1))
    base = (q*(1+warm), q, q*(1-warm))
    sec = ((-W, -T_+b), (-W, T_-b), (-W+b, T_), (W-b, T_), (W, T_-b), (W, -T_+b), (W-b, -T_), (-W+b, -T_)) if C.lod == 0 else ((-W, -T_), (-W, T_), (W, T_), (W, -T_))
    edge = (.80, 1.06, 1.08, 1.08, 1.06, .80, .72, .72) if C.lod == 0 else (.8, 1, 1, .8)
    n = len(sec)
    P, U, K, run = [], [], [], [0.]
    for (a, d), (a2, d2) in zip(sec, sec[1:]+sec[:1]):
        run.append(run[-1]+math.hypot(a2-a, d2-d))
    rings = [(-L, .5)]+[(lerp(-L+b, L-b, i/seg), 0.) for i in range(seg+1)]+[(L, .5)] if C.lod == 0 else [(-L, 0.), (L, 0.)]
    for x, cut in rings:
        row, us, cs = [], [], []
        for i, (a, d) in enumerate(sec):
            bite = wear*max(0, n3((x*2, (a > 0)*3., d*4), 5.5, sd)*2.2) if C.lod == 0 else 0
            a_, d_ = a-math.copysign(bite+cut*b, a), d-math.copysign(cut*b+(bite*.4 if d > 0 else 0), d)
            row.append(M @ (e[0]*x+e[1]*a_+e[2]*d_))
            us.append((u0+(x+L)/2.1, v0+run[i]/.26 if v0+run[-1]/.26 < 1 else abs((v0+run[i]/.26) % 2-1)))
            cs.append(tuple(k*edge[i]*(.8 if cut else 1) for k in base))
        P.append(row)
        U.append(us)
        K.append(cs)
    with f_tint(mb, col):
        # ogni lato ha vertici propri, cosi' lo smusso resta netto e la venatura non gira intorno allo spigolo
        for i in range(n):
            j = (i+1) % n
            f_grid(mb, [[r[i], r[j]] for r in P], reg, [[u[i], (u[j][0], v0+run[i+1]/.26 if v0+run[-1]/.26 < 1 else u[j][1])] for u in U], [[k[i], k[j]] for k in K], smooth=False, flip=True)
    with f_ends(mb, col):
        for s, row in ((0, P[0]), (1, P[-1])):
            f = tuple(range(n))
            mb.add(row, [f if s else f[::-1]] if (e[1].cross(e[2])).dot(e[0]) < 0 else [f[::-1] if s else f], [uv(ENDS[0], .5+.32*a/max(W, T_), .5+.32*d/max(W, T_)) for a, d in sec], [tuple(k*.86 for k in base)]*n, smooth=False)
    if split and C.lod == 0:
        o = Vector([0, 0, 0])
        for sg in (R.choice((-1, 1)),):
            w_ = R.uniform(-.4, .4)*W
            tip, a_ = L-split*R.uniform(.7, 1.1), .0026
            pts = [M @ (e[0]*sg*(L+.0004)+e[1]*(w_-a_)+e[2]*(T_+.0006)), M @ (e[0]*sg*(L+.0004)+e[1]*(w_+a_)+e[2]*(T_+.0006)), M @ (e[0]*sg*tip+e[1]*(w_+.004)+e[2]*(T_+.0006))]
            nn = (pts[1]-pts[0]).cross(pts[2]-pts[0])
            mb.add(pts if nn.dot(M.to_3x3() @ e[2]) > 0 else pts[::-1], [(0, 1, 2)], [uv(DARK, .4, .4)]*3, [.35]*3, smooth=False)


def f_pole(mb, R, a, b, r, r1=None, col=F_OAK, n=9, seg=None, knots=2, wob=.05, cut=True):
    """Palo o gamba tornita a mano: sezione irregolare, asse appena storto, nodi e teste con gli anelli."""
    a, b = Vector(a), Vector(b)
    L = (b-a).length
    r1 = r if r1 is None else r1
    n = f_lod(n, 6, 4)
    seg = seg or f_lod(max(3, min(14, int(L/.10))), 2, 1)
    T = (b-a)/L
    X, Y = f_frame(T)
    sd = R.uniform(0, 90)
    ks = [(R.uniform(.15, .85), R.uniform(0, 6.28), R.uniform(.10, .22)) for _ in range(knots if C.lod == 0 else 0)]
    reg, u0, v0 = f_wood_uv(R, col)
    u0 = min(u0, max(0, 1-L/2.1))
    q = R.uniform(.84, 1.03)
    P, U, K = [], [], []
    st = [0., .012/max(L, .05)]+[lerp(.03, .97, i/seg) for i in range(seg+1)]+[1-.012/max(L, .05), 1.] if C.lod == 0 else [i/seg for i in range(seg+1)]
    for t in st:
        rr = lerp(r, r1, t)*(.86 if cut and C.lod == 0 and t in (0., 1.) else 1.)
        off = (X*n3((t*L*2, 0, 0), 1.6, sd)+Y*n3((t*L*2, 7, 0), 1.6, sd))*r*.35*math.sin(math.pi*t)
        row, us, cs = [], [], []
        for j in range(n):
            an = 6.2832*j/n
            w = 1+wob*2*n3((math.cos(an), math.sin(an), t*L*3), 1.5, sd)
            dark = 1.
            for kt, ka, kh in ks:
                g = math.exp(-((t-kt)*L/(r*.9))**2-(((an-ka+math.pi) % 6.2832-math.pi)/.55)**2)
                w += kh*g
                dark -= .30*g
            row.append(a+T*L*t+off+(X*math.cos(an)+Y*math.sin(an))*rr*w)
            us.append((u0+t*L/2.1, v0+.36*abs(2*j/n-1)*min(1, r*6.28/.26*1.4)))
            cs.append(q*dark*(.86 if t in (0., 1.) else 1.))
        P.append(row)
        U.append(us)
        K.append(cs)
    with f_tint(mb, col):
        f_grid(mb, P, reg, U, K, close=True)
    with f_ends(mb, col):
        for s, row in ((0, P[0]), (1, P[-1])):
            f = tuple(range(n))
            mb.add([Vector(p) for p in row], [f if s else f[::-1]], [uv(ENDS[0], .5+.42*math.cos(6.2832*j/n), .5+.42*math.sin(6.2832*j/n)) for j in range(n)], [q*.92]*n, smooth=False)


def f_wicker(mb, R, prof, stakes=18, row=.016, col=F_WICK, col2=F_WICKD, thick=.0075, rim=True, inner=True, bottom=True):
    """Cesto intrecciato davvero: montanti verticali e vimini orizzontali che passano davanti e dietro. prof = [(raggio, z), ...] dal basso in alto."""
    z0, z1 = prof[0][1], prof[-1][1]
    if C.lod:
        n = f_lod(0, 16, 8)
        rows = f_lod(0, 5, 3)
        for back_ in ((False, True) if inner else (False,)):
            P = [[((f_radius(prof, z)-(thick if back_ else 0))*math.cos(6.2832*i/n), (f_radius(prof, z)-(thick if back_ else 0))*math.sin(6.2832*i/n), z) for i in range(n)] for z in (lerp(z0, z1, j/rows) for j in range(rows+1))]
            with f_tint(mb, col):
                f_grid(mb, P, PLASTER, [[(.2+.3*abs(2*i/n-1), .2+.3*j/rows) for i in range(n)] for j in range(rows+1)], [[(.55 if back_ else .80)+.12*((i+j) % 2) for i in range(n)] for j in range(rows+1)], close=True, flip=back_)
    else:
        stakes += stakes % 2 == 0                                                                    # dispari: un vimine continuo alternerebbe da solo
        n = stakes*2
        m = max(3, round((z1-z0)/row))
        for i in range(stakes):
            a = 6.2832*i/stakes
            pts = [(f_radius(prof, z)*math.cos(a), f_radius(prof, z)*math.sin(a), z) for z in (lerp(z0, z1, j/5) for j in range(6))]
            f_tube(mb, pts, thick*.62, col=col2, n=4, k=1, reg=W_PAINT[1])
        for j in range(m):
            z = lerp(z0, z1, (j+.5)/m)
            r = f_radius(prof, z)
            dark = R.random() < .16
            tone = R.uniform(.82, 1.06)*lerp(.80, 1., min(1, (j+1)/m*2.2))
            P, U, K = [], [], []
            sec = ((1., 0.), (.1, .62), (-1., 0.), (.1, -.62))
            for i in range(n):
                a = 6.2832*(i+.5)/n
                out = (1 if ((i//2)+j) % 2 else -1)*(1. if i % 2 else .45)
                rr = r+out*thick*.85
                zz = z+R.uniform(-.0012, .0012)
                P.append([((rr+o*thick*.62)*math.cos(a), (rr+o*thick*.62)*math.sin(a), zz+h*(z1-z0)/m*.86) for o, h in sec])
                U.append([(.05+.9*abs((a*r/2.1*2) % 2-1), .3+.1*q) for q in range(4)])
                K.append([tone*(1.0 if out > 0 else .74)*w for w in (1.05, .95, .66, .60)])
            P.append(P[0])
            U.append(U[0])
            K.append(K[0])
            with f_tint(mb, col2 if dark else col):
                f_grid(mb, P, W_PAINT[1], U, K, close=True, flip=True)
    if bottom:
        with tint(mb, col2):
            n = f_lod(18, 10, 6)
            r = prof[0][0]
            up = z0+.012
            mb.add([(r*.99*math.cos(6.2832*i/n), r*.99*math.sin(6.2832*i/n), up) for i in range(n)]+[(0, 0, up+.004)], [(i, (i+1) % n, n) for i in range(n)], [uv(PLASTER, .3+.1*math.cos(i), .3+.1*math.sin(i)) for i in range(n+1)], [.5]*(n+1))
    if rim:
        r = prof[-1][0]
        k = f_lod(stakes*2, 16, 8)
        if C.lod:
            f_tube(mb, [(r*math.cos(6.2832*i/k), r*math.sin(6.2832*i/k), z1+thick*.5) for i in range(k+1)], thick*1.7, col=col, n=5, k=1, caps=False, closed=True, reg=W_PAINT[1])
        else:
            for ph in (0., 2.094, 4.189):                                                             # bordo a treccia: tre vimini che si avvolgono
                pts = []
                for i in range(k*2+1):
                    a = 6.2832*i/(k*2)
                    w = ph+6.2832*round(stakes*.9)*i/(k*2)
                    pts.append(((r+thick*1.15*math.cos(w))*math.cos(a), (r+thick*1.15*math.cos(w))*math.sin(a), z1+thick*.6+thick*1.0*math.sin(w)))
                f_tube(mb, pts, thick*.95, col=col, n=4, k=1, caps=False, closed=True, reg=W_PAINT[1], shade=lambda t, ph=ph: .84+.08*ph/2)


def f_liquid(mb, r, z, col, n=20):
    """Superficie di un liquido con il menisco."""
    n = f_lod(n, 12, 8)
    with f_tint(mb, col):
        mb.add([(r*math.cos(6.2832*i/n), r*math.sin(6.2832*i/n), z+.003) for i in range(n)]+[(r*.94*math.cos(6.2832*i/n), r*.94*math.sin(6.2832*i/n), z) for i in range(n)]+[(0, 0, z)], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)], [uv(PLASTER, .4+.1*math.cos(i), .4+.1*math.sin(i)) for i in range(2*n+1)], [1.08]*n+[.92]*(n+1))


def f_warm(fn, wood=(1.03, .86, .61), rest=None):
    """Il pezzo del kit con il legno caldo: nel gioco la grana e il cielo schiariscono e raffreddano, qui si compensa. `rest` = tinta di stoffa, corda e altro intonaco."""
    def go(R):
        out = fn(R); mb = out[0]
        q = [uv(r, a, a) for r in WOODS+W_PAINT+[ENDS[0]] for a in (0, 1)]
        vs = [p[1] for p in q[:-2]]; e = q[-2:]
        k = {}
        for f, u, m in zip(mb.f, mb.uv, mb.m):
            if m: continue
            x, y = sum(p[0] for p in u)/len(u), sum(p[1] for p in u)/len(u)
            is_wood = min(vs) <= y <= max(vs) or (min(e[0][0], e[1][0]) <= x <= max(e[0][0], e[1][0]) and min(e[0][1], e[1][1]) <= y <= max(e[0][1], e[1][1]))
            for i in f: k.setdefault(i, wood if is_wood else rest)
        for i, w in k.items():
            if w: c = mb.c[i]; mb.c[i] = tuple(min(1., a*b) for a, b in zip(c if isinstance(c, (tuple, list)) else (c,)*3, w))
        return out
    return go
