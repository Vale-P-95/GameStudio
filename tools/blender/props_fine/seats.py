"""Famiglia: sedute e tavoli. Gambe tornite infilate nel piano (testa del tenone e cuneo in vista), traverse, spigoli e conche d'uso dove ci si siede.
Il piano dello sgabello e' un'asse sola a fibra lunga: gli anelli del legno si vedono solo sulle teste dei tenoni e delle assi."""
S_RED, S_CRM = '#A8432F', '#E6D6B4'
# piani di taglio per s_cut: il contorno sta in (y, z), (x, z) o (x, y), lo spessore sull'asse che resta
S_YZ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
S_XZ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
S_XY = Matrix()


@contextmanager
def s_at(mb, M):
    """Lavora in uno spazio locale."""
    o = mb.M.copy()
    mb.M = o @ M
    try:
        yield
    finally:
        mb.M = o


def s_face(mb, P, reg, U, K, out, smooth=False, close=False):
    """f_grid che si orienta da sola verso `out` (vettore, o punto interno se finisce per 'c')."""
    P = [[Vector(p) for p in r] for r in P]
    s = Vector((0, 0, 0))
    n = len(P[0])
    for a, b in zip(P, P[1:]):
        for i in range(n if close else n-1):
            j = (i+1) % n
            nn = (a[j]-a[i]).cross(b[j]-a[i])+(b[j]-a[i]).cross(b[i]-a[i])
            if callable(out):
                s += Vector((nn.dot(out((a[i]+b[j])/2)), 0, 0))
            else:
                s += Vector((nn.dot(Vector(out)), 0, 0))
    f_grid(mb, P, reg, U, K, close=close, smooth=smooth, flip=s.x < 0)


def s_tone(R, lo=.90, hi=1.03):
    q, w = R.uniform(lo, hi), R.uniform(-.03, .03)
    return (q*(1+w), q, q*(1-w))


def s_mul(t, k):
    return tuple(c*k for c in t)


def s_turned(mb, R, a, b, prof, col, n=12, foot=False, caps=(1, 1)):
    """Pezzo tornito tra due punti; prof = [(t, raggio, ombra), ...]. foot: la base e' tagliata piatta a terra."""
    a, b = Vector(a), Vector(b)
    L, T = (b-a).length, (b-a).normalized()
    X, Y = f_frame(T)
    reg, u0, v0 = f_wood_uv(R, col)
    u0, v0, tone = min(u0, max(0, 1-L/2.1)), v0*.9, s_tone(R)
    P, U, K = [], [], []
    for i, (t, r, s) in enumerate(prof):
        c = a+T*L*t
        row = [c+(X*math.cos(6.2832*j/n)+Y*math.sin(6.2832*j/n))*r for j in range(n)]
        if foot and i == 0:
            row = [p-T*(p.z/T.z) for p in row]
        P.append(row)
        U.append([(u0+t*L/2.1, v0+.40*abs(2*j/n-1)) for j in range(n)])
        K.append([s_mul(tone, s)]*n)
    with f_tint(mb, col):
        f_grid(mb, P, reg, U, K, close=True)
    with f_ends(mb, col):
        for e, row in ((0, P[0]), (1, P[-1])):
            if caps[e]:
                f = tuple(range(n))
                mb.add(row, [f if e else f[::-1]], [uv(ENDS[0], .5+.34*math.cos(6.2832*j/n), .5+.34*math.sin(6.2832*j/n)) for j in range(n)], [s_mul(tone, .8)]*n, smooth=False)


def s_leg(r, foot=.75, neck=.72, ring=None):
    """Profilo di una gamba tornita: caviglia, ventre, anello inciso, collo che entra nel piano. ring = quota (0..1) del rigonfio per la traversa."""
    p = [(0, r*foot*.90, .62), (.018, r*foot, .80), (.10, r*foot*.98, .92), (.24, r*.92, .98), (.40, r*1.04, 1.), (.56, r*1.02, 1.), (.68, r*.90, .98)]
    p += [(.715, r*.86, .70), (.725, r*.98, 1.05), (.755, r*1.02, 1.08), (.785, r*.98, 1.), (.795, r*.84, .68)]
    p += [(.86, r*.90, .92), (.94, r*.86, .80), (1., r*neck, .60)]
    if ring:
        p = [q for q in p if abs(q[0]-ring) > .06]+[(ring-.05, r*.95, .96), (ring-.02, r*1.16, 1.05), (ring+.02, r*1.16, 1.03), (ring+.05, r*.95, .90)]
    return sorted(p)


def s_rung(mb, R, a, b, r, col, n=8, worn=0.):
    """Traversa tornita: teste sottili che entrano nelle gambe, ventre pieno; worn = lucida dove si appoggiano i piedi."""
    s_turned(mb, R, a, b, [(0, r*.62, .55), (.08, r*.70, .72), (.20, r*.92, .95), (.5, r*1.1, 1.+worn), (.80, r*.92, .95), (.92, r*.70, .72), (1, r*.62, .55)], col, n, caps=(0, 0))


def s_wedge(mb, R, p, w, l, h, col, rz):
    with s_at(mb, Matrix.Translation(Vector(p)) @ Matrix.Rotation(rz, 4, 'Z')):
        x, y = l/2, w/2
        with f_tint(mb, col):
            mb.add([(-x, -y, h), (x, -y*.7, h), (x, y*.7, h), (-x, y, h)], [(0, 1, 2, 3)], [uv(W_PAINT[0], *q) for q in ((.3, .3), (.36, .3), (.36, .34), (.3, .34))], [.80]*4, smooth=False)


def s_tenon(mb, R, p, r, col, rz=math.pi/2, n=12, h=.0022):
    """Testa tonda del tenone a filo del piano, con il foro scuro intorno e il cuneo piantato di traverso alla fibra."""
    with s_at(mb, Matrix.Translation(Vector(p))):
        ring = lambda q, z: [(q*math.cos(6.2832*i/n), q*math.sin(6.2832*i/n), z) for i in range(n)]
        flat_ = [[(.4, .4)]*n]*2
        with f_tint(mb, col):
            s_face(mb, [ring(r*1.13, .0004), ring(r*.98, .0004)], W_PAINT[1], flat_, [[.62]*n, [.30]*n], (0, 0, 1), close=True)
        with f_ends(mb, col):
            s_face(mb, [ring(r, 0), ring(r*.93, h)], ENDS[0], [[(.3, .3)]*n, [(.5+.34*math.cos(6.2832*i/n), .5+.34*math.sin(6.2832*i/n)) for i in range(n)]], [[.55]*n, [.96]*n], (0, 0, 1), close=True)
            mb.add(ring(r*.93, h), [tuple(range(n))], [uv(ENDS[0], .5+.34*math.cos(6.2832*i/n), .5+.34*math.sin(6.2832*i/n)) for i in range(n)], [.98]*n, smooth=False)
        s_wedge(mb, R, (0, 0, 0), r*.24, r*1.80, h+.0006, F_WALN, rz)


def s_tenon_sq(mb, R, p, sx, sy, col, rz=0., h=.002):
    """Come s_tenon, per un tenone quadro passante."""
    with s_at(mb, Matrix.Translation(Vector(p))):
        q = lambda k, z: [(-sx/2-k, -sy/2-k, z), (sx/2+k, -sy/2-k, z), (sx/2+k, sy/2+k, z), (-sx/2-k, sy/2+k, z)]
        with f_tint(mb, col):
            s_face(mb, [q(.0035, .0004), q(-.001, .0004)], W_PAINT[1], [[(.4, .4)]*4]*2, [[.62]*4, [.28]*4], (0, 0, 1), close=True)
        with f_ends(mb, col):
            us = [(.28, .56), (.72, .56), (.72, .80), (.28, .80)]
            s_face(mb, [q(0, 0), q(-.0025, h)], ENDS[0], [us, us], [[.55]*4, [.96]*4], (0, 0, 1), close=True)
            mb.add(q(-.0025, h), [(0, 1, 2, 3)], [uv(ENDS[0], *u) for u in us], [.98]*4, smooth=False)
        s_wedge(mb, R, (0, 0, 0), .008, (sx if abs(math.cos(rz)) > .5 else sy)*.90, h+.0006, F_WALN, rz)


def s_peg(mb, p, n, r=.008, col=F_PALE, h=.003):
    """Caviglia di legno che ferma un giunto: testa appena sporgente."""
    x, y = f_frame(n)
    n, p = Vector(n).normalized(), Vector(p)
    m = 7
    ring = lambda q, z: [p+n*z+(x*math.cos(6.2832*i/m)+y*math.sin(6.2832*i/m))*q for i in range(m)]
    with f_ends(mb, col):
        U = [[(.5+.3*math.cos(6.2832*i/m), .5+.3*math.sin(6.2832*i/m)) for i in range(m)]]*2
        s_face(mb, [ring(r*1.25, .0003), ring(r, .0005), ring(r*.86, h)], ENDS[0], [[(.02, .02)]*m]+U, [[.6]*m, [.42]*m, [1.]*m], n, close=True)
        f = tuple(range(m))
        mb.add(ring(r*.86, h), [f if x.cross(y).dot(n) > 0 else f[::-1]], [uv(ENDS[0], *u) for u in U[0]], [1.]*m, smooth=False)


def s_bar(mb, R, a, b, w, t, col, up=(0, 0, 1), **k):
    """Asse vera tra due punti: w larghezza lungo `up`, t spessore."""
    a, b = Vector(a), Vector(b)
    X = (b-a).normalized()
    Y = Vector(up).cross(X).normalized()
    Z = X.cross(Y)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    with s_at(mb, Matrix.Translation((a+b)/2) @ M):
        f_board(mb, R, (0, 0, 0), ((b-a).length, t, w), 0, col, **k)


def s_cut(mb, R, pts, t, col, plane, c=(0, 0, 0), grain=0, bev=.004, shade=None):
    """Tavola sagomata: contorno qualsiasi segato da un'asse spessa t, spigoli smussati. grain = 0 o 1, asse della fibra nel piano del contorno."""
    p = [Vector((q[0], q[1])) for q in pts]
    m = len(p)
    if sum(a.x*b.y-b.x*a.y for a, b in zip(p, p[1:]+p[:1])) < 0:
        p = p[::-1]
    nor = []
    for i in range(m):
        d0, d1 = (p[i]-p[i-1]).normalized(), (p[(i+1) % m]-p[i]).normalized()
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
        q = (n0+n1)
        nor.append(q/max(.5, 1+n0.dot(n1)))
    reg, u0, v0 = f_wood_uv(R, col)
    lo = [min(q[k] for q in p) for k in (0, 1)]
    hi = [max(q[k] for q in p) for k in (0, 1)]
    g, o = grain, 1-grain
    u0 = min(u0, max(0, 1-(hi[g]-lo[g])/2.1))
    v0 = min(v0, .95-min(.9, (hi[o]-lo[o])/.26))
    z_ = min(1, .9*.26/max(hi[o]-lo[o], .01))
    U = lambda q: (u0+(q[g]-lo[g])/2.1*z_, v0+(q[o]-lo[o])/.26*z_)
    tone = s_tone(R)
    sh = shade or (lambda q: 1.)
    inn = [a+b*bev for a, b in zip(p, nor)]
    h = t/2
    V = lambda q, z: (q.x, q.y, z)
    with s_at(mb, Matrix.Translation(Vector(c)) @ plane), f_tint(mb, col):
        for s in (1, -1):
            f = tuple(range(m))
            mb.add([V(q, s*h) for q in inn], [f if s > 0 else f[::-1]], [uv(reg, *U(q)) for q in inn], [s_mul(tone, sh(q)) for q in p], smooth=False)
            for i in range(m):
                j = (i+1) % m
                fc = (0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)
                mb.add([V(p[i], s*(h-bev)), V(p[j], s*(h-bev)), V(inn[j], s*h), V(inn[i], s*h)], [fc], [uv(reg, *U(q)) for q in (p[i], p[j], inn[j], inn[i])], [s_mul(tone, 1.08*sh(p[i])), s_mul(tone, 1.08*sh(p[j]))]*2, smooth=False)
        for i in range(m):
            j = (i+1) % m
            a, b = U(p[i]), U(p[j])
            mb.add([V(p[i], -h+bev), V(p[j], -h+bev), V(p[j], h-bev), V(p[i], h-bev)], [(0, 1, 2, 3)], [uv(reg, a[0], a[1]), uv(reg, b[0], a[1]), uv(reg, b[0], min(1, a[1]+t/.26)), uv(reg, a[0], min(1, a[1]+t/.26))], [s_mul(tone, .86*sh(p[i])), s_mul(tone, .86*sh(p[j]))]*2, smooth=False)


def s_slab(mb, R, L, z, t, half, top, col, shade, nx=12, ny=5, bev=.007, tone=None):
    """Asse spessa lungo X consumata dall'uso: half(x, lato) mezza larghezza, top(x, y) quanto scende il piano, shade(x, y) lucido o sporco."""
    reg, u0, v0 = f_wood_uv(R, col)
    tone = tone or s_tone(R)
    xs = [-L, -L+bev]+[lerp(-L+bev, L-bev, i/nx) for i in range(1, nx)]+[L-bev, L]
    W = max(half(x, s) for x in xs for s in (-1, 1))
    zoom = min(1, .92*.26/(2*W))
    u0, v0 = min(u0, max(0, 1-2*L/2.1*zoom)), min(v0, .96-2*W/.26*zoom)
    U = lambda x, w: (u0+(x+L)/2.1*zoom, min(1, max(0, v0+(w+W)/.26*zoom)))
    end = lambda x: bev if abs(x) > L-1e-6 else 0
    T_, S = [], {-1: [], 1: []}
    for x in xs:
        e, a, b = end(x), -half(x, -1), half(x, 1)
        ys = [a]+[lerp(a+bev, b-bev, i/ny) for i in range(ny+1)]+[b]
        T_.append([(x, y, z-top(x, y)-e-(bev if k in (0, ny+2) else 0)) for k, y in enumerate(ys)])
    K = [[s_mul(tone, shade(p[0], p[1])*(1.05 if k in (1, ny+1) else 1)*(.94 if end(p[0]) else 1)) for k, p in enumerate(r)] for r in T_]
    with f_tint(mb, col):
        s_face(mb, T_, reg, [[U(p[0], p[1]) for p in r] for r in T_], K, (0, 0, 1), smooth=True)
        for s, i in ((-1, 0), (1, -1)):
            P = [[(r[i][0], r[i][1], z-t+bev*.7), r[i]] for r in T_]
            s_face(mb, P, reg, [[U(p[0], s*W-s*t), U(p[0], s*W)] for r in P for p in [r[1]]], [[s_mul(tone, .66), s_mul(tone, .92)] for _ in P], (0, s, 0))
            Q = [[(r[i][0], r[i][1]-s*bev*.7, z-t), (r[i][0], r[i][1], z-t+bev*.7)] for r in T_]
            s_face(mb, Q, reg, [[U(p[0], 0), U(p[0], .02)] for r in Q for p in [r[1]]], [[s_mul(tone, .55), s_mul(tone, .72)] for _ in Q], (0, s, -1))
        B = [[(r[0][0], r[0][1]+bev*.7, z-t), (r[-1][0], r[-1][1]-bev*.7, z-t)] for r in (T_[0], T_[len(T_)//2], T_[-1])]
        s_face(mb, B, reg, [[U(p[0], -W), U(p[0], W)] for r in B for p in [r[1]]], [[s_mul(tone, .55)]*2]*3, (0, 0, -1))
    ks, kz = .33/max(W, t*.7), .5+(.13 if t < W else 0)
    with f_ends(mb, col):
        for s, r in ((-1, T_[0]), (1, T_[-1])):
            P = [[(p[0], p[1], z-t+(bev*.7 if i in (0, len(r)-1) else 0)) for i, p in enumerate(r)], r]
            s_face(mb, P, ENDS[0], [[(.5+ks*p[1], kz+ks*(p[2]-z+t/2)) for p in w] for w in P], [[s_mul(tone, .78)]*len(r), [s_mul(tone, .98)]*len(r)], (s, 0, 0))


def s_disc(mb, R, r, z, t, col, dish, n=32, rings=(0, .30, .55, .76, .90), bev=.009, wob=.012):
    """Piano tondo segato da un'asse sola: fibra lungo X, teste con gli anelli ai due capi, conca al centro dove ci si siede."""
    sd = R.uniform(0, 90)
    reg, u0, v0 = f_wood_uv(R, col)
    tone = s_tone(R, .96, 1.03)
    zoom = .90*.26/(2*r)
    U = lambda p: (u0+(p[0]+r)/2.1*zoom, .05+(p[1]+r)/.26*zoom)
    ang = [6.2832*i/n for i in range(n)]
    rr = [r*(1-wob*max(0, .5+n3((math.cos(a)*2, math.sin(a)*2, 3), 1.3, sd))) for a in ang]
    drop = lambda q: dish*(1-min(1, q/.92)**2.4)
    P = [[(q*w*math.cos(a), q*w*math.sin(a), z-drop(q)) for a, w in zip(ang, rr)] for q in rings]
    P += [[((w-bev)*math.cos(a), (w-bev)*math.sin(a), z-bev*.10) for a, w in zip(ang, rr)], [((w-bev*.3)*math.cos(a), (w-bev*.3)*math.sin(a), z-bev*.45) for a, w in zip(ang, rr)], [(w*math.cos(a), w*math.sin(a), z-bev*1.3) for a, w in zip(ang, rr)]]
    lv = [1.07, 1.07, 1.05, 1., .93, .97, 1.08, .98]
    K = [[s_mul(tone, k*(1+.10*n3((p[0]*9, p[1]*9, 1), 1., sd))) for p in row] for k, row in zip(lv, P)]
    with f_tint(mb, col):
        s_face(mb, P, reg, [[U(p) for p in row] for row in P], K, (0, 0, 1), smooth=True, close=True)
        lo = [[(w*math.cos(a), w*math.sin(a), z-t+.006) for a, w in zip(ang, rr)], [((w-.006)*math.cos(a), (w-.006)*math.sin(a), z-t) for a, w in zip(ang, rr)]]
        s_face(mb, lo+[[(0, 0, z-t)]*n], reg, [[U(p) for p in row] for row in lo]+[[U((0, 0))]*n], [[s_mul(tone, k)]*n for k in (.66, .55, .45)], (0, 0, -1), close=True)
    for i in range(n):                                                                                 # il fianco: anelli ai due capi, venatura lunga sui lati
        j = (i+1) % n
        c = math.cos((ang[i]+ang[i]+6.2832/n)/2)
        q = [lo[0][i], lo[0][j], P[-1][j], P[-1][i]]
        if abs(c) > .84:
            with f_ends(mb, col):
                mb.add(q, [(0, 1, 2, 3)], [uv(ENDS[0], .5+.40*p[1]/r*1.3, .60+.40*(p[2]-z+t)/r*1.3) for p in q], [s_mul(tone, .50)]*2+[s_mul(tone, .68)]*2)
        else:
            with f_tint(mb, col):
                mb.add(q, [(0, 1, 2, 3)], [uv(reg, u0+(p[0]+r)/2.1, .3+(p[2]-z+t)/.26) for p in q], [s_mul(tone, .64)]*2+[s_mul(tone, .90)]*2)


def s_cushion(mb, R, w, d, h, col, cord=None, tufts=(), n=24, e=5.):
    """Cuscino cucito: due teli gonfi uniti da un cordoncino, grinze alla cucitura e bottoni che affondano. Base a z = 0."""
    sd = R.uniform(0, 90)
    B = []
    for i in range(n):
        a = 6.2832*(i+.5)/n
        a += .115*math.sin(4*a)                                                                      # punti piu' fitti agli angoli
        c, s = math.cos(a), math.sin(a)
        k = (abs(c)**e+abs(s)**e)**(-1/e)*(1-.035*(1-abs(math.sin(2*a))))
        B.append((w/2*c*k, d/2*s*k, a))
    rs_ = {1: (1., .955, .86, .68, .42, 0.), -1: (1., .90, .60, 0.)}
    for sg in (1, -1):
        P, U, K = [], [], []
        for q in rs_[sg]:
            row, cs = [], []
            for x, y, a in B:
                pinch = .10*(1 if B.index((x, y, a)) % 2 else -1)*(q > .8)*(q < 1)
                zz = h*.64*(1-q**3.2)**.62*(1+pinch) if sg > 0 else h*.36*(1-q**8)**.6
                k_ = 1.
                for tx, ty in tufts:
                    g = math.exp(-((x*q-tx)**2+(y*q-ty)**2)/.0016)
                    zz -= h*.20*g*(sg > 0)
                    k_ -= .22*g
                row.append((x*q, y*q, h*.36+sg*zz+.004*(sg > 0)*n3((x*q*6, y*q*6, sg), 1., sd)*(q < 1)))
                cs.append((lerp(.66, 1., min(1, (1-q)*5)) if sg > 0 else .55)*k_*(1+.6*pinch))
            P.append(row)
            K.append(cs)
            U.append([(.4+.5*p[0], .4+.7*p[1]) for p in row])
        with tint(mb, col):
            s_face(mb, P, PLASTER, U, K, (0, 0, sg), smooth=True, close=True)
    f_tube(mb, [(x*1.005, y*1.005, h*.36) for x, y, _ in B]+[(B[0][0]*1.005, B[0][1]*1.005, h*.36)], .0055, col=cord or col, n=4, k=1, reg=PLASTER, closed=True, caps=False)
    for tx, ty in tufts:
        soft(mb, (tx, ty, h*.80-.004), (.026, .026, .012), cord or col, 2, 0, 6, 3)


def s_hexmix(a, b, t):
    p = lambda s: [int(s[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(lerp(x, y, t)) for x, y in zip(p(a), p(b)))


# ---------- sgabello
def x_stool(R, r=.19, h=.46, col=F_OAK, cushion=None):
    """Sgabello da bottega: asse tonda scavata, quattro gambe tornite passanti, traverse a due altezze (i fori non si incontrano)."""
    mb = MB()
    top, t = h-.0025, .042
    s_disc(mb, R, r, top, t, col, .009)
    q = lambda i: math.pi/4+math.pi*i/2
    A = [Vector((r*.985*math.cos(q(i)), r*.985*math.sin(q(i)), 0)) for i in range(4)]
    B = [Vector((r*.66*math.cos(q(i)), r*.66*math.sin(q(i)), h-t+.006)) for i in range(4)]
    dark = s_hexmix(col, F_WALN, .30)
    zr = (.215, .150)                                                                                  # fianchi alti, fronte e retro bassi
    for i in range(4):
        s_turned(mb, R, A[i], B[i], s_leg(.0225, ring=None), dark, 12, foot=True)
        d = (B[i]-A[i])/(B[i].z-A[i].z)
        p = A[i]+d*top
        rho = p.xy.length/r
        s_tenon(mb, R, (p.x, p.y, top-.009*(1-min(1, rho/.92)**2.4)+.0002), .0165, F_HONEY)
    for i in range(4):
        z = zr[i % 2]
        a, b = (A[k]+(B[k]-A[k])*(z/B[k].z) for k in (i, (i+1) % 4))
        s_rung(mb, R, a, b, .0125, dark, 9, .10 if i == 2 else 0)
    return mb


# ---------- panca
def x_bench(R, w=1.6, d=.32, h=.45, col=F_OAK):
    """Panca: asse spessa con due conche d'uso, spalle sagomate a doppio tenone passante, catena bloccata da un cuneo per parte."""
    mb = MB()
    t, L, x0 = .052, w/2, w/2-.20
    sd = R.uniform(0, 90)
    bite = lambda x, s: .010*max(0, n3((x*3, s*4, 0), 1.6, sd)*2)+(.006*math.exp(-((abs(x)-.32)/.2)**2) if s < 0 else 0)
    half = lambda x, s: d/2-bite(x, s)
    seat = lambda x, y: math.exp(-((abs(x)-.34)/.19)**2)*max(0, 1-(y/(d*.46))**2)
    top = lambda x, y: .009*seat(x, y)+.0012*(1+n3((x*3, y*9, 2), 2., sd))
    s_slab(mb, R, L, h, t, half, top, col, lambda x, y: .93+.15*seat(x, y)+.10*n3((x*4, y*10, 5), 1.2, sd), nx=18, ny=5)
    with f_tint(mb, col):                                                                              # spacco del seccarsi, in testa
        z = h-.0008
        mb.add([(L-.008, .012, z), (L-.008, .017, z), (L-.10, .020, z), (L-.17, .017, z), (L-.10, .0165, z)], [(0, 1, 2, 3, 4)], [uv(W_PAINT[1], .4, .4)]*5, [.32]*5, smooth=False)
    dark = s_hexmix(col, F_WALN, .22)
    f, a = d*.47, d*.36
    out = [(-f, 0), (-f, .035), (-f+.012, .060), (-a+.022, .115), (-a+.030, .20), (-a+.014, .30), (-a, h-t+.004)]
    arch = [(.030, .085), (.060, .062), (.076, .030), (.084, 0)]
    pts = out+[(-x, z) for x, z in out[::-1]]+[(x, z) for x, z in arch[::-1]]+[(-x, z) for x, z in arch]
    for s in (-1, 1):
        s_cut(mb, R, pts, .046, dark, S_YZ, (s*x0, 0, 0), grain=1, shade=lambda q: lerp(.70, 1., min(1, q.y/.10))*(1-.16*max(0, (q.y-.3)/.1)))
        for sy in (-1, 1):
            s_tenon_sq(mb, R, (s*x0, sy*.075, h-top(s*x0, sy*.075)+.0004), .042, .056, F_HONEY, rz=math.pi/2)
        # cuneo che tira la spalla contro la catena
        xw = s*(x0+.023+.010)
        s_cut(mb, R, [(-.0085, .165), (.0085, .165), (.0135, .305), (-.0135, .305)], .012, F_PALE, S_XZ, (xw+s*.004, 0, 0), grain=1, bev=.002)
    s_bar(mb, R, (-x0-.085, 0, .235), (x0+.085, 0, .235), .078, .030, dark, wear=.006, bev=.005)
    return mb


# ---------- cavalletto
def x_trestle(R, h=.55, w=.70, col=F_PALE):
    """Cavalletto da falegname: trave segnata dai tagli di sega, gambe incassate a mezzo legno nei fianchi e fermate da caviglie, tiranti."""
    mb = MB()
    bw, bh, sd = .112, .105, R.uniform(0, 90)
    top = lambda x, y: .002*(1+n3((x*5, y*12, 0), 1.4, sd))+.004*math.exp(-(x/.16)**2)
    s_slab(mb, R, w/2, h, bh, lambda x, s: bw/2-.005*max(0, n3((x*4, s*3, 0), 2., sd)*2), top, col, lambda x, y: .92+.10*math.exp(-(x/.2)**2)+.12*n3((x*6, y*12, 4), 1.2, sd), nx=12, ny=4, bev=.008)
    leg = s_hexmix(col, F_OAK, .35)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = Vector((sx*(w/2-.034), sy*.221, 0)), Vector((sx*(w/2-.090), sy*.064, h-.024))
            T = (b-a).normalized()
            a2 = a-T*.012
            s_bar(mb, R, a2, b, .062, .044, leg, up=(1, 0, 0), wear=.006, bev=.006)
            out = Vector((0, sy, 0))
            out = (out-T*out.dot(T)).normalized()
            for k in (.030, .070):
                p = b-T*k+out*.0222+Vector((.010*(1 if k < .05 else -1), 0, 0))
                s_peg(mb, p, out, .0085, F_WALN, .004)
        # tirante tra le due gambe, inchiodato dal lato esterno
        q = .34
        x = lerp(sx*(w/2-.034), sx*(w/2-.090), q)+sx*.040
        y = lerp(.221, .064, q)+.012
        z = q*(h-.024)
        s_bar(mb, R, (x, -y, z), (x, y, z), .056, .020, leg, wear=.004)
        for sy in (-1, 1):
            for k in (-1, 1):
                f_nail(mb, (x+sx*.0102, sy*(y-.026)+.008*k, z+.012*k), (sx, 0, 0), .0055)
    for v in mb.v:                                                                                     # piedi tagliati a filo di terra
        v.z = max(0, v.z)
    # tagli di sega rimasti sullo spigolo e sul piano
    for x, a, y0, y1 in ((-.17, .10, -.050, .020), (.055, -.05, -.050, .046), (.082, .03, -.050, -.012), (.21, .16, -.02, .050)):
        with f_tint(mb, col):
            e = lambda y: h-top(x, y)+.0007
            P = [(x+a*y0-.0016, y0, e(y0)), (x+a*y0+.0016, y0, e(y0)), (x+a*y1+.0012, y1, e(y1)), (x+a*y1-.0012, y1, e(y1))]
            mb.add(P, [(0, 1, 2, 3)], [uv(W_PAINT[1], .4, .4)]*4, [.34]*4, smooth=False)
    return mb


# ---------- tavolo
def x_table(R, w=1.82, d=.848, h=.80, col=F_OAK):
    """Tavolo da lavoro: quattro assi chiuse da due testate incavigliate, fasce, gambe tornite tra blocchi squadrati e catena bassa consumata dai piedi."""
    mb = MB()
    t, L, sd = .046, w/2, R.uniform(0, 90)
    hb = .105                                                                                          # larghezza delle testate
    dark = s_hexmix(col, F_WALN, .30)
    cuts = [-d/2, -d*.245, .012, d*.255, d/2]
    for y0, y1 in zip(cuts, cuts[1:]):
        c, hw = (y0+y1)/2, (y1-y0)/2-.0020
        edge = lambda x, s: hw-(.007*max(0, n3((x*3, s*4, y0*9), 1.7, sd)*2) if (c+s*hw)**2 > (d*.45)**2 else 0)
        top = lambda x, y: .0014*(1+n3((x*2.5, (y+c)*8, 1), 2., sd))+.0035*math.exp(-(x/.45)**2-((abs(y+c)-.30)/.12)**2)
        sh = lambda x, y: .95+.09*math.exp(-(x/.55)**2-((abs(y+c)-.26)/.16)**2)+.09*n3((x*4, (y+c)*8, 3), 1.2, sd)
        with put(mb, 0, c, 0):
            s_slab(mb, R, L-hb-.001, h-R.uniform(0, .0012), t, edge, top, col, sh, nx=12, ny=3, bev=.0065, tone=s_tone(R, .84, 1.05))
    for s in (-1, 1):
        with put(mb, s*(L-hb/2), 0, 0, 90):
            s_slab(mb, R, d/2, h+.0005, t+.002, lambda x, k: hb/2-.005*max(0, n3((x*4, k*3, s), 1.6, sd)*2)*(k != s), lambda x, y: .001*(1+n3((x*4, y*9, 7), 1.5, sd)), col, lambda x, y: .95+.10*n3((x*5, y*9, s), 1.3, sd), nx=7, ny=3, bev=.005)
        for i in range(4):
            y = (cuts[i]+cuts[i+1])/2
            for k in (-.045, .045):
                s_peg(mb, (s*(L-hb+.040), y+k, h+.0002), (0, 0, 1), .0075, F_HONEY, .002)
    # segni di coltello dove si taglia
    for x, y, a, l in ((-.30, -.24, .5, .11), (-.26, -.27, .62, .15), (-.21, -.22, .42, .09), (.34, -.20, -.35, .13), (.38, -.26, -.5, .08), (.05, .20, 1.2, .10)):
        ca, sa = math.cos(a), math.sin(a)
        with f_tint(mb, col):
            z = h-.0004
            mb.add([(x-ca*l/2, y-sa*l/2, z), (x+sa*.0011, y-ca*.0011, z), (x+ca*l/2, y+sa*l/2, z), (x-sa*.0011, y+ca*.0011, z)], [(0, 1, 2, 3)], [uv(W_PAINT[1], .4, .4)]*4, [.48]*4, smooth=False)
    X, Y, b, zt = L-.135, d/2-.095, .088, h-t
    prof = [(0, .024, .60), (.03, .034, .85), (.10, .037, .95), (.17, .030, .80), (.20, .026, .62)]
    up = [(0, .030, .60), (.04, .040, .95), (.08, .041, 1.05), (.11, .031, .66), (.16, .030, .85), (.36, .042, 1.), (.55, .041, 1.02), (.78, .031, .98), (.86, .029, .70), (.89, .040, 1.04), (.94, .041, 1.), (1, .031, .60)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*X, sy*Y
            s_turned(mb, R, (x, y, 0), (x, y, .085), [(k/.2, r, s) for k, r, s in prof], dark, 12, foot=True, caps=(1, 0))
            f_board(mb, R, (x, y, .125), (b, b, .090), 2, dark, bev=.008, wear=.003)
            s_turned(mb, R, (x, y, .168), (x, y, zt-.155), up, dark, 14, caps=(0, 0))
            f_board(mb, R, (x, y, zt-.080), (b, b, .160), 2, dark, bev=.007, wear=.002)
            for z in (zt-.045, zt-.105):
                s_peg(mb, (x+.012, y+sy*b/2, z), (0, sy, 0), .0075, F_HONEY)
                s_peg(mb, (x+sx*b/2, y+.012, z+.012), (sx, 0, 0), .0075, F_HONEY)
    ap = lambda l: [(-l, 0), (-l, .118), (l, .118), (l, 0), (l-.05, 0), (l-.075, .018), (l-.13, .026), (-l+.13, .026), (-l+.075, .018), (-l+.05, 0)]
    for s in (-1, 1):
        s_cut(mb, R, ap(X-b/2+.004), .026, dark, S_XZ, (0, s*(Y+.020), zt-.119))
        s_cut(mb, R, ap(Y-b/2+.004), .026, dark, S_YZ, (s*(X+.020), 0, zt-.119))
        f_board(mb, R, (s*X, 0, .125), (.036, 2*Y-b+.006, .058), 1, dark, bev=.006, wear=.004)
    f_board(mb, R, (0, 0, .125), (2*X+.016, .058, .036), 0, dark, bev=.007, wear=.008)
    for s in (-1, 1):
        s_tenon_x(mb, R, (s*(X+.018), 0, .125), s, .050, .026)
    return mb


def s_tenon_x(mb, R, p, s, w, h):
    """Testa di tenone passante su una faccia verticale rivolta a +X o -X, con due cunei."""
    M = Matrix.Translation(Vector(p)) @ Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    with s_at(mb, M):
        s_tenon_sq(mb, R, (0, 0, 0), w, h, F_HONEY, rz=0., h=.004)


# ---------- tavolo tondo
def x_round_table(R, r=.598, h=.78, col=F_OAK):
    """Tavolo tondo a colonna: assi segate in tondo su due traverse, colonna tornita, quattro piedi ricurvi incastrati nel blocco e incavigliati."""
    mb = MB()
    t, sd, bev = .044, R.uniform(0, 90), .007
    dark = s_hexmix(col, F_WALN, .30)
    cuts = [-1, -.70, -.34, .03, .36, .69, 1]
    for y0, y1 in zip(cuts, cuts[1:]):
        reg, u0, v0 = f_wood_uv(R, col)
        tone = s_tone(R, .84, 1.05)
        v0 = min(v0, .96-(y1-y0)*r/.26*.95)
        ya, yb = y0*r+(.0016 if y0 > -1 else 0), y1*r-(.0016 if y1 < 1 else 0)
        aa, ab = math.asin(max(-1, ya/r)), math.asin(min(1, yb/r))
        arc = [r*math.sin(lerp(aa, ab, k)) for k in ((.16, .30, .48, .72) if y0 == -1 else (.28, .52, .70, .84) if y1 == 1 else (.33, .67))]
        ys = [ya, ya+.007 if y0 > -1 else ya+.0004, *arc, yb-.007 if y1 < 1 else yb-.0004, yb]
        xe = [math.sqrt(max(1e-4, r*r-y*y)) for y in ys]
        U = lambda p: (u0*.8+(p[0]+r)/2.1, v0+(p[1]-ys[0])/.26*.95)
        dz = R.uniform(0, .0012)
        low = lambda x, y: h-.0008-dz-.0012*(1+n3((x*4, y*9, 0), 1.6, sd))-.003*math.exp(-((math.hypot(x, y)-.42)/.10)**2)
        P = []
        for y, e in zip(ys, xe):
            q = max(0, e-bev)
            edge = .005 if (y == ys[0] and y0 > -1) or (y == ys[-1] and y1 < 1) else 0
            row = [(-e, y, h-bev*1.2)]+[(x, y, low(x, y)-edge) for x in (-q, -q*.72, -q*.36, 0, q*.36, q*.72, q)]+[(e, y, h-bev*1.2)]
            P.append(row)
        sh = lambda p: (.95+.10*math.exp(-((math.hypot(p[0], p[1])-.40)/.13)**2)+.10*n3((p[0]*5, p[1]*9, 2), 1.2, sd))
        with f_tint(mb, col):
            s_face(mb, P, reg, [[U(p) for p in w] for w in P], [[s_mul(tone, sh(p)*(1.04 if k in (0, 8) else 1)*(.62 if (j == 0 and y0 > -1) or (j == len(P)-1 and y1 < 1) else 1.03)) for k, p in enumerate(w)] for j, w in enumerate(P)], (0, 0, 1))
        for s, k in ((-1, 0), (1, 8)):
            for a, b in zip(P, P[1:]):
                a, b = a[k], b[k]
                q = [(a[0], a[1], h-t), (b[0], b[1], h-t), b, a]
                q = q if s > 0 else q[::-1]
                z = lambda p: (p[2]-h+t)
                if abs(a[1]+b[1])/2 < r*.66:
                    with f_ends(mb, col):
                        mb.add(q, [(0, 1, 2, 3)], [uv(ENDS[0], .16+(p[1]-ys[0])/(ys[-1]-ys[0])*.68, .56+z(p)/.2*.68) for p in q], [s_mul(tone, lerp(.66, .92, z(p)/t)) for p in q], smooth=False)
                else:
                    with f_tint(mb, col):
                        mb.add(q, [(0, 1, 2, 3)], [uv(reg, u0*.8+(p[0]+r)/2.1, .4+z(p)/.26) for p in q], [s_mul(tone, lerp(.60, .92, z(p)/t)) for p in q], smooth=False)
    n = 36
    ring = lambda q, z: [(q*math.cos(6.2832*i/n), q*math.sin(6.2832*i/n), z) for i in range(n)]
    with f_tint(mb, dark):                                                                             # sottopiano: chiude le fessure e il disotto
        for z, s, k in ((h-.012, 1, .22), (h-t, -1, .50)):
            mb.add(ring(r*.985, z), [tuple(range(n))[::s]], [uv(W_PAINT[1], .2+.28*(p[0]+r), .1+.7*(p[1]+r)) for p in ring(r, z)], [k]*n, smooth=False)
    with f_tint(mb, dark):
        s_face(mb, [ring(r*.982, h-t), ring(r*.982, h-.012)], W_PAINT[1], [[(.4, .4)]*n]*2, [[.46]*n]*2, lambda c: Vector((c.x, c.y, 0)), close=True)
    for x in (-.25, .25):
        f_board(mb, R, (x, 0, h-t-.018), (.075, .98, .038), 1, dark, bev=.008)
    f_board(mb, R, (0, 0, h-t-.022), (.44, .24, .046), 0, dark, bev=.010)
    zc = h-t-.044
    s_turned(mb, R, (0, 0, .055), (0, 0, zc), [(k, q*1.12, s) for k, q, s in (
        (0, .040, .50), (.015, .062, .72), (.045, .076, .90), (.08, .078, .95), (.33, .078, .98), (.36, .072, 1.05), (.375, .056, .62), (.40, .055, .75), (.42, .070, 1.06), (.45, .072, 1.05),
        (.47, .056, .64), (.52, .060, .88), (.60, .078, 1.), (.68, .080, 1.03), (.78, .062, 1.), (.86, .047, .92), (.885, .045, .66), (.90, .060, 1.05), (.93, .062, 1.02), (.95, .054, .70), (.965, .085, .95), (1, .092, .80))], col, 20, caps=(1, 0))
    leg = [(.060, .075), (.060, .245), (.095, .262), (.150, .240), (.235, .172), (.320, .112), (.400, .078), (.455, .070), (.492, .058), (.505, .034), (.498, .008), (.485, 0), (.405, 0), (.390, .010), (.340, .034), (.265, .070), (.190, .096), (.120, .088)]
    for i in range(4):
        with put(mb, 0, 0, 0, 90*i+45):
            s_cut(mb, R, leg, .074, col, S_XZ, bev=.008, shade=lambda q: lerp(.74, 1.02, min(1, q.y/.09))*(1.06 if q.x > .38 and q.y > .05 else 1))
            for x, z in ((.108, .215), (.115, .135)):
                for s in (-1, 1):
                    s_peg(mb, (x, s*.037, z), (0, s, 0), .009, F_HONEY)
    return mb


def s_slat(mb, R, z, h, x, bow, t, col, arch=0., n=8):
    """Stecca curva di uno schienale: si incastra nei montanti a x = +-x e spancia verso +Y di `bow`; arch alza il bordo in mezzo."""
    reg, u0, v0 = f_wood_uv(R, col)
    tone = s_tone(R)
    y = lambda k: bow*(1-k*k)
    sec = ((-1, 0, .70), (-1, 1, .95), (1, 1, 1.08), (1, 0, 1.02))
    P = []
    for i in range(n+1):
        k = 2*i/n-1
        up = h/2+arch*(1-k*k)
        P.append([(k*x, y(k)-t/2, z-h/2+.004), (k*x, y(k)-t/2, z+up-.005), (k*x, y(k)-t/2+.005, z+up), (k*x, y(k)+t/2-.004, z+up), (k*x, y(k)+t/2, z+up-.005), (k*x, y(k)+t/2, z-h/2+.004), (k*x, y(k), z-h/2)])
    e = (.88, .98, 1.10, 1.08, .9, .75, .66)
    with f_tint(mb, col):
        for j in range(7):
            q = (j+1) % 7
            s_face(mb, [[r[j], r[q]] for r in P], reg, [[(u0+.5*i/n*x, v0+(r[j][2]-z+h/2)/.26), (u0+.5*i/n*x, v0+(r[q][2]-z+h/2)/.26+(.02 if q == 0 else 0))] for i, r in enumerate(P)], [[s_mul(tone, e[j]), s_mul(tone, e[j])]]*(n+1), lambda c: c-Vector((c.x, bow*(1-(c.x/x)**2), z)), smooth=j not in (1, 3))


# ---------- sedia a dondolo
def x_rocking_chair(R, cushion=S_RED):
    """Sedia a dondolo della nonna: pattini segati in curva, montanti torniti, schienale a stecche curve, cuscino a bottoni, federa chiara e plaid."""
    mb = MB()
    c, c2, w = '#7A4E30', '#8E5C38', .56
    arc = [(-.525, .160), (-.44, .104), (-.33, .058), (-.20, .024), (-.06, .004), (.08, 0), (.22, .012), (.36, .046), (.50, .106), (.600, .170)]
    X = w/2
    for s in (-1, 1):
        th = [.030, .040, .046, .050, .052, .052, .050, .046, .040, .028]
        s_cut(mb, R, arc+[(y-(.10*(z-.02)), z+q) for (y, z), q in zip(arc, th)][::-1], .040, c, S_YZ, (s*X, 0, 0), bev=.006, shade=lambda q: 1.)
        # montante davanti: dal pattino al bracciolo
        s_turned(mb, R, (s*X, -.235, .055), (s*X, -.240, .665), [(0, .015, .55), (.04, .017, .75), (.10, .022, .95), (.20, .0245, 1.), (.30, .021, .96), (.325, .016, .62), (.345, .022, 1.05), (.36, .0225, .95), (.375, .017, .64), (.45, .024, .95), (.56, .025, 1.), (.66, .024, .96), (.685, .017, .62), (.72, .022, 1.02), (.82, .025, 1.05), (.92, .018, .92), (1, .014, .60)], c, 8, caps=(0, 0))
        # montante dietro: sale fino al pomolo
        s_turned(mb, R, (s*X, .205, .045), (s*X, .245, .47), [(0, .015, .55), (.05, .018, .78), (.18, .024, .98), (.30, .025, 1.), (.42, .018, .66), (.46, .024, 1.05), (.52, .024, 1.), (.56, .018, .66), (.72, .025, 1.), (1, .025, .95)], c, 8, caps=(0, 0))
        s_turned(mb, R, (s*X, .243, .455), (s*(X-.012), .418, 1.205), [(0, .024, .85), (.10, .025, 1.), (.26, .025, 1.), (.285, .019, .66), (.30, .0245, 1.05), (.33, .0245, 1.), (.345, .020, .70), (.42, .0235, 1.), (.80, .0215, 1.), (.895, .019, .92), (.91, .014, .60), (.925, .020, 1.04), (.935, .0195, .95), (.945, .013, .60), (.962, .0205, 1.05), (.980, .0215, 1.08), (.995, .015, 1.08), (1, .005, 1.08)], c, 8, caps=(0, 1))
        s_peg(mb, (s*(X+.020), -.235, .078), (s, 0, 0), .007, F_HONEY)
        s_peg(mb, (s*(X+.020), .207, .060), (s, 0, 0), .007, F_HONEY)
        # bracciolo: asse sagomata con la mano larga e consumata davanti
        arm = [(-.024, .285), (.024, .285), (.022, .12), (.028, -.06), (.040, -.20), (.043, -.28), (.034, -.330), (.012, -.352), (-.016, -.350), (-.036, -.328), (-.040, -.27), (-.034, -.16), (-.024, 0), (-.022, .14)]
        with put(mb, s*X, 0, .668, 0, 3):
            s_cut(mb, R, [(s*x, y) for x, y in arm], .030, c2, S_XY, (0, 0, 0), grain=1, bev=.008, shade=lambda q: 1.08 if q.y < -.18 else .98)
            s_tenon(mb, R, (0, -.240, .0151), .012, F_HONEY, 0, 10)
        for z, y0, y1 in ((.235, -.236, .222), (.345, -.236, .232)):
            s_rung(mb, R, (s*X, y0, z), (s*X, y1, z+.006), .0115, c, 6)
    s_rung(mb, R, (-X, -.236, .285), (X, -.236, .285), .0135, c, 7, .10)
    s_rung(mb, R, (-X, -.236, .175), (X, -.236, .175), .0125, c, 7, .06)
    s_rung(mb, R, (-X, .222, .255), (X, .222, .255), .0125, c, 6)
    # sedile: telaio e cinque assi
    for y, zz in ((-.236, .418), (.236, .418)):
        f_board(mb, R, (0, y, zz), (w-.02, .030, .050), 0, c, bev=.006)
    for s in (-1, 1):
        f_board(mb, R, (s*X, 0, .418), (.030, .44, .050), 1, c, bev=.006)
    for i in range(5):
        f_board(mb, R, (0, -.216+.108*i, .444), (w+.030 if 0 < i < 4 else w-.056, .103, .022), 0, c2, bev=.006, wear=.004, seg=3)
    # schienale: quattro stecche sempre piu' alte
    rk = math.atan2(.418-.243, 1.205-.455)
    with put(mb, 0, .243, .455, 0, -math.degrees(rk)):
        for z, h, a in ((.185, .062, .008), (.335, .066, .012), (.485, .072, .018), (.640, .088, .030)):
            s_slat(mb, R, z, h, X-.012, .034, .017, c2, a)
    with put(mb, 0, -.012, .455):
        s_cushion(mb, R, w*.93, .455, .088, cushion, '#C8694E', ((-.11, -.09), (.11, -.09), (-.11, .10), (.11, .10), (0, 0)))
    with put(mb, .03, .232, .688, 4, 70):
        s_cushion(mb, R, .40, .35, .14, S_CRM, '#C9B48A', (), 24, 4.)
    s_plaid(mb, R, -.075, .400, 1.126, .33, .20, .50, rk, cushion)
    return mb


def s_plaid(mb, R, x, y, z, w, fr, bk, rake, col):
    """Plaid piegato sopra l'ultima stecca: scende poco davanti e molto dietro, con pieghe, righe tessute e frange."""
    L = fr+bk+.05
    nu = 9
    sd = R.uniform(0, 90)

    def at(u, v, off):
        s = v*L
        g = (u-.5)*w*(1-.06*math.sin(3.14*min(1, abs(s-fr)/.25)))
        fold = math.sin(u*15.7+sd+.6*math.sin(v*5))
        if s < fr:                                                                                     # davanti: segue l'inclinazione della stecca
            k = fr-s
            p = Vector((g, -.026-(.010+.03*k)*(1+fold)*.5, -k))
        elif s < fr+.05:
            a = (s-fr)/.05*math.pi
            p = Vector((g, -.026*math.cos(a)*1., .020*math.sin(a)+.003*fold*math.sin(a)))
        else:
            k = s-fr-.05
            p = Vector((g, .026+(.010+.03*k)*(1+fold)*.5, -k))
        n = Vector((0, -1, 0)) if s < fr else Vector((0, 1, 0)) if s > fr+.05 else Vector((0, -math.cos((s-fr)/.05*math.pi), math.sin((s-fr)/.05*math.pi)))
        f = max(0, 1-((p.x+x)/.268)**2)                                                                # la stecca sotto e' curva e arcuata: il panno la segue
        p = Vector((p.x, p.y+.038*f+p.z*(math.sin(rake) if s < fr else .10), p.z+.024*f))
        return p+n*off, fold

    def stripe(v):
        q = min(v, 1-v)*L
        return '#D9B06A' if .035 < q < .050 or .080 < q < .090 else '#6E3A34' if .055 < q < .075 else col
    with put(mb, x, y, z):
        cuts = sorted({round(q/L, 4) for q in (0, .035, .050, .055, .075, .080, .090)} | {round(1-q/L, 4) for q in (0, .035, .050, .055, .075, .080, .090)} | {round((fr+.05*i/4)/L, 4) for i in range(5)} | {round((fr+.05+(bk-.10)*i/6)/L, 4) for i in range(1, 6)} | {round((.09+(fr-.09)*.5)/L, 4)})
        for off, dk in ((.0045, 1.), (-.0015, .62)):
            for v0, v1 in zip(cuts, cuts[1:]):
                P = [[at(i/nu, v, off) for i in range(nu+1)] for v in (v0, v1)]
                with tint(mb, stripe((v0+v1)/2)):
                    s = (v0+v1)/2*L
                    out = Vector((0, -1, 0)) if s < fr else Vector((0, 1, 0)) if s > fr+.05 else Vector((0, .01, 1))
                    s_face(mb, [[p for p, _ in r] for r in P], PLASTER, [[(.2+.4*i/nu, .2+.6*v) for i in range(nu+1)] for v in (v0, v1)], [[dk*(.86+.16*f) for _, f in r] for r in P], out*(1 if off > 0 else -1), smooth=True)
        with tint(mb, '#C9A062'):                                                                       # frange annodate
            for v in (0, 1):
                for i in range(12):
                    p, _ = at((i+.5)/12, v, .001)
                    sg = -1 if v == 0 else 1
                    l, dx = R.uniform(.030, .040), R.uniform(-.004, .004)
                    q = [p+Vector((-.005, 0, .002)), p+Vector((.005, 0, .002)), p+Vector((dx+.007, sg*.003, -l)), p+Vector((dx-.007, sg*.003, -l))]
                    mb.add(q+q, [(0, 1, 2, 3), (7, 6, 5, 4)], [uv(PLASTER, .3+.02*k, .3) for k in range(8)], [.8, .8, 1., 1.]*2, smooth=False)


# ---------- panca da sgrossare
def x_shaving_horse(R):
    """Panca del carradore: ci si siede a cavalcioni verso -X, i piedi spingono la pedana e la testa della forca blocca il pezzo sul piano inclinato."""
    mb = MB()
    h, L, d, t, sd = .497, .652, .235, .058, R.uniform(0, 90)
    pine, oak = F_PALE, F_OAK
    seat = lambda x, y: math.exp(-((x+.36)/.17)**2)*max(0, 1-(y/.12)**2)
    half = lambda x, s: d/2-.022*math.exp(-((x+.13)/.13)**2)-.007*max(0, n3((x*3, s*4, 0), 1.7, sd)*2)
    s_slab(mb, R, L, h, t, half, lambda x, y: .012*seat(x, y)+.0012*(1+n3((x*3, y*9, 2), 2., sd)), pine, lambda x, y: .94+.12*seat(x, y)+.10*n3((x*4, y*10, 5), 1.2, sd), nx=16, ny=5, bev=.009)
    leg = s_hexmix(pine, F_OAK, .30)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = Vector((sx*.575, sy*.185, 0)), Vector((sx*.505, sy*.062, h-t+.008))
            s_turned(mb, R, a, b, s_leg(.029, .80, .76), leg, 11, foot=True, caps=(1, 0))
            p = a+(b-a)*(h/b.z)
            s_tenon(mb, R, (p.x, p.y, h-.0006), .021, F_HONEY)
        q = .17/(h-t+.008)
        y = lerp(.185, .062, q)
        x = lerp(.575, .505, q)
        s_rung(mb, R, (sx*x, -y, .17), (sx*x, y, .17), .015, leg, 8)
    # piano inclinato su un sostegno sagomato, alto verso chi lavora
    x0, x1, z0, z1 = .635, .045, h+.012, .735
    rise = math.atan2(z1-z0, x0-x1)
    s_bar(mb, R, (x0, 0, z0), (x1, 0, z1), .036, .165, oak, up=(0, 0, 1), wear=.006, bev=.007)
    zr = lerp(z0, z1, (x0-.115)/(x0-x1))-.019
    s_cut(mb, R, [(-.075, h-.004), (.075, h-.004), (.075, h+.03), (.050, h+.075), (.056, zr), (-.056, zr), (-.050, h+.075), (-.075, h+.03)], .048, oak, S_YZ, (.115, 0, 0), grain=1)
    for s in (-1, 1):
        s_peg(mb, (.115+.004, s*.045, lerp(z0, z1, (x0-.119)/(x0-x1))+.0187), (math.sin(rise), 0, math.cos(rise)), .008, F_HONEY)
        f_nail(mb, (x0-.040, s*.050, lerp(z0, z1, .040/(x0-x1))+.0190), (math.sin(rise), 0, math.cos(rise)), .008)
    # forca: due montanti sul perno che attraversa la panca, testa in alto, pedana in basso
    xt, xb, zt, zb = .285, .375, .950, .115
    at = lambda z: lerp(xb, xt, (z-zb)/(zt-zb))
    dy = .138
    ax = Vector((xt-xb, 0, zt-zb)).normalized()
    for s in (-1, 1):
        s_bar(mb, R, (at(zb), s*dy, zb), (at(zt), s*dy, zt), .052, .030, oak, up=(1, 0, 0), wear=.005, bev=.006)
        for z in (.870, .905):                                                                         # fori di regolazione
            p = Vector((at(z), s*(dy+.0154), z))
            with f_tint(mb, F_WALN):
                m = 8
                f = [(p.x+.0075*math.cos(6.2832*i/m), p.y, p.z+.0075*math.sin(6.2832*i/m)) for i in range(m)]
                mb.add(f, [tuple(range(m))[::-s]], [uv(W_PAINT[1], .4, .4)]*m, [.30]*m, smooth=False)
    zp = h-t/2
    s_turned(mb, R, (at(zp), -dy-.040, zp), (at(zp), dy+.040, zp), [(0, .013, .8), (.02, .016, 1.), (.07, .016, 1.), (.08, .0125, .8), (.92, .0125, .8), (.93, .016, 1.), (.98, .016, 1.), (1, .013, .8)], F_WALN, 9)
    zb2 = lerp(z0, z1, (x0-at(.77))/(x0-x1))+.018                                                     # sopra del piano sotto la testa
    zh = zb2+.036+.040
    jaw = [(-.050, -.030), (.050, -.038), (.056, .010), (.030, .046), (-.030, .046), (-.054, .016)]
    s_cut(mb, R, jaw, .232, oak, S_XZ, (at(zh), 0, zh), grain=0, bev=.007)
    s_turned(mb, R, (at(zh), -dy-.034, zh+.006), (at(zh), dy+.034, zh+.006), [(0, .010, .8), (.03, .013, 1.), (.08, .013, 1.), (.09, .010, .8), (.91, .010, .8), (.92, .013, 1.), (.97, .013, 1.), (1, .010, .8)], F_WALN, 8)
    s_turned(mb, R, (at(zb+.06), -.235, zb+.06), (at(zb+.06), .235, zb+.06), [(0, .017, .8), (.02, .021, 1.), (.15, .022, 1.10), (.21, .021, .9), (.30, .019, .9), (.70, .019, .9), (.79, .021, .9), (.85, .022, 1.10), (.98, .021, 1.), (1, .017, .8)], leg, 11)
    # doga in lavorazione: grezza sotto la testa, sfaccettata e chiara dove il coltello e' gia' passato
    u = Vector((-math.cos(rise), 0, math.sin(rise)))
    nn = Vector((math.sin(rise), 0, math.cos(rise)))
    o = Vector((x0, 0, z0))+nn*.036
    s_bar(mb, R, o+u*.10, o+u*.47, .034, .062, F_HONEY, up=(0, 0, 1), bev=.010, wear=.006)
    s_bar(mb, R, o-nn*.005+u*.465, o-nn*.005+u*.74, .024, .050, '#D8AE74', up=(0, 0, 1), bev=.008, wear=.002)
    # coltello a due manici posato di traverso sulla panca
    with put(mb, -.10, .005, h+.0035, 8):
        with tint(mb, '#8FA5B2'):
            s_steel(mb, [(-.016, -.105), (.016, -.112), (.020, 0), (.016, .112), (-.016, .105), (-.012, 0)], .004)
        for s in (-1, 1):
            f_tube(mb, [(.006, s*.106, .002), (.010, s*.124, .004), (-.010, s*.136, .010), (-.030, s*.138, .012)], .0045, col='#8FA5B2', n=5, k=3)
            s_turned(mb, R, (-.026, s*.138, .012), (-.128, s*.146, .012), [(0, .008, .7), (.06, .011, 1.), (.35, .013, 1.05), (.75, .0115, 1.), (.93, .0135, 1.05), (1, .009, .9)], F_WALN, 9)
    shavings(mb, R, .30, 0, 0, .9, .7, 24)
    shavings(mb, R, .712, -.06, 0, 0, 0, 1)
    for x, y, z, k in ((.02, -.03, h, 3), (.19, .07, h, 3), (-.42, .03, h-.010, 1)):
        shavings(mb, R, x, y, z, .10, .06, k)
    return mb


def s_steel(mb, pts, t):
    """Lama sottile: piatta sotto, filo lucido sul bordo -X."""
    m = len(pts)
    top = [(x*.75+.003, y*.985, t) for x, y in pts]
    lo = [(x, y, .0005) for x, y in pts]
    f = tuple(range(m))
    A = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    F = [f, *[(m+i, m+(i+1) % m, (i+1) % m, i) for i in range(m)]] if A > 0 else [f[::-1], *[(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]]
    mb.add(top+lo, F, [uv(PLASTER, .3+x, .3+y) for x, y, _ in top+lo], [.95]*m+[1.15 if x < 0 else .7 for x, _ in pts], smooth=False)


# ---------- sedia
def x_chair(R, col=F_WALN, cushion='#4F8A8B'):
    """Sedia buona di casa: gambe tornite, schienale con rosone intagliato su quattro fuselli, cuscino trapuntato."""
    mb = MB()
    w, d, h = .44, .42, .46
    X, Y0, Y1 = w/2-.034, -d/2+.034, d/2-.033
    lite = s_hexmix(col, F_OAK, .25)
    prof = [(0, .013, .60), (.02, .017, .85), (.06, .019, 1.), (.10, .014, .80), (.12, .011, .60), (.14, .017, 1.05), (.16, .017, 1.), (.18, .012, .66), (.34, .022, 1.), (.50, .0245, 1.04), (.62, .019, .96), (.655, .013, .62), (.68, .020, 1.06), (.71, .020, 1.), (.73, .014, .62), (.78, .021, .95)]
    for sx in (-1, 1):
        for y in (Y0, Y1):
            s_turned(mb, R, (sx*X, y, 0), (sx*X, y, h-.065), [(k/.78 if k < .78 else 1, q*1.14, s) for k, q, s in prof], col, 10, foot=True, caps=(1, 0))
            f_board(mb, R, (sx*X, y, h-.070), (.050, .050, .080), 2, col, bev=.005, wear=.001)
            s_peg(mb, (sx*(X+.025), y+.004, h-.072), (sx, 0, 0), .0055, F_HONEY)
        s_rung(mb, R, (sx*X, Y0, .150), (sx*X, Y1, .150), .0115, col, 8)
    s_rung(mb, R, (-X, (Y0+Y1)/2, .150), (X, (Y0+Y1)/2, .150), .0115, col, 8, .06)
    ap = lambda l: [(-l, .012), (-l, .058), (l, .058), (l, .012), (l*.70, 0), (l*.40, .014), (0, .004), (-l*.40, .014), (-l*.70, 0)]
    for y in (Y0-.006, Y1+.004):
        s_cut(mb, R, ap(X-.018), .020, col, S_XZ, (0, y, h-.103), bev=.003)
    for s in (-1, 1):
        s_cut(mb, R, ap((Y1-Y0)/2-.018), .020, col, S_YZ, (s*(X+.006), (Y0+Y1)/2, h-.103), bev=.003)
    sd = R.uniform(0, 90)
    s_slab(mb, R, w/2, h, .030, lambda x, s: d/2-.004*max(0, n3((x*4, s*3, 0), 2., sd)*2)-(.012 if abs(x) > w/2-.004 else 0), lambda x, y: 0., lite, lambda x, y: .98+.08*n3((x*6, y*9, 1), 1., sd), nx=8, ny=2, bev=.007)
    with put(mb, 0, -.012, h-.002):
        s_cushion(mb, R, w*.93, d*.90, .076, cushion, '#D8B878', ((-.095, -.085), (.095, -.085), (-.095, .085), (.095, .085)))
    for s in (-1, 1):                                                                                 # lacci del cuscino annodati ai montanti
        f_tube(mb, [(s*.165, .150, h+.030), (s*.196, .158, h+.026), (s*.202, .192, h+.024), (s*.176, .206, h+.022)], .0042, col='#D8B878', n=4, k=3, reg=PLASTER)
        f_tube(mb, [(s*.198, .158, h+.026), (s*.208, .140, h+.008), (s*.206, .105, h+.004)], .0045, .0035, col='#D8B878', n=4, k=3, reg=PLASTER)
    # schienale, inclinato all'indietro
    rk = math.atan2(.072, .54)
    with put(mb, 0, d/2-.030, h, 0, -math.degrees(rk)):
        for s in (-1, 1):
            s_turned(mb, R, (s*.180, 0, -.012), (s*.188, 0, .420), [(0, .015, .60), (.03, .020, .9), (.10, .0215, 1.), (.26, .0195, .98), (.29, .0145, .62), (.315, .0205, 1.05), (.34, .0205, 1.), (.365, .0145, .62), (.50, .0195, 1.), (.75, .020, 1.), (.90, .017, .92), (1, .0135, .60)], col, 10, caps=(0, 0))
        s_slat(mb, R, .130, .044, .180, .012, .018, lite, .0, 6)
        for x in (-.105, -.035, .035, .105):
            yy = .012*(1-(x/.18)**2)
            s_turned(mb, R, (x, yy, .145), (x*1.02, yy*.5, .400), [(0, .006, .55), (.10, .008, .9), (.40, .0115, 1.), (.47, .008, .66), (.50, .0125, 1.06), (.53, .008, .66), (.62, .0110, 1.), (.90, .008, .9), (1, .006, .6)], lite, 7, caps=(0, 0))
        cz, rr = .553, .200
        a0 = math.asin((.455-cz)/rr)
        disc = [(rr*math.cos(lerp(a0, math.pi-a0, i/22)), cz+rr*math.sin(lerp(a0, math.pi-a0, i/22))) for i in range(23)]
        s_cut(mb, R, [(-.205, .392), (-.10, .400), (0, .388), (.10, .400), (.205, .392), (.214, .405), (.214, .442), (.200, .456)]+disc+[(-.200, .456), (-.214, .442), (-.214, .405)], .030, col, S_XZ, bev=.005, shade=lambda q: 1.04 if q.y > .46 else .94)
        s_rosette(mb, R, (0, -.0150, cz), .172, lite)
        for s in (-1, 1):
            s_peg(mb, (s*.188, -.0152, .424), (0, -1, 0), .006, F_HONEY)
    return mb


def s_rosette(mb, R, c, r, col, n=32):
    """Rosone intagliato a bassorilievo, rivolto a -Y: cordone, otto petali scavati e bottone centrale. La fibra resta verticale."""
    reg, u0, v0 = f_wood_uv(R, col)
    tone = s_tone(R)
    H = lambda q, a: (
        .0002 if q > .995 else
        .0085*math.sin(math.pi*min(1, (1-q)/.13))**.8 if q > .87 else
        .0095*max(0, 1-(q/.20)**2)**.5+.002 if q < .20 else
        .0005+.0125*max(0, abs(math.cos(4*a))**.9*math.sin(math.pi*((q-.20)/.67)**1.25)))
    qs = (1., .97, .935, .90, .87, .80, .70, .55, .38, .21, .19, .12, 0.)
    P = [[(c[0]+r*q*math.cos(6.2832*i/n), c[1]-H(q, 6.2832*i/n), c[2]+r*q*math.sin(6.2832*i/n)) for i in range(n)] for q in qs]
    K = [[s_mul(tone, .40+.78*min(1, H(q, 6.2832*i/n)/.0100)) for i in range(n)] for q in qs]
    k = .90*.26/(2*r)
    with f_tint(mb, col):
        s_face(mb, P, reg, [[(u0+(p[2]-c[2]+r)/2.1*k, .05+(p[0]+r)/.26*k) for p in w] for w in P], K, (0, -1, 0), smooth=True, close=True)


FINE.update({"stool": x_stool, "bench": x_bench, "trestle": x_trestle, "table": x_table, "round_table": x_round_table,
             "rocking_chair": x_rocking_chair, "shaving_horse": x_shaving_horse, "chair": x_chair})
