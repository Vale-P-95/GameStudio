# ---------- dettagli dei Narrows, tavola "negozi" (riga in basso): la veleria sotto le vele tese e la bottega di carte e strumenti
# Quota 0 = terra, fronte verso -Y, metri. Gli oggetti sono quelli della tavola narrows-dettagli-1-negozi.
# Il seme e' fisso qui dentro: aggiungere altri file detail_* non cambia l'aspetto di queste due botteghe.
DB_PINK, DB_PINK2, DB_WOOD, DB_WOOD2, DB_DARKW, DB_CANVAS, DB_CANVAS2, DB_ROLL = '#C97A6C', '#D4897A', '#9C6B45', '#B5804F', '#6E4A32', '#E9D6AE', '#D9C193', '#DCC9A0'
DB_TEAL, DB_BRASS, DB_BRASS2, DB_STEEL, DB_PAPER, DB_INK, DB_CORAL, DB_SLATE, DB_ROPE, DB_STONE = '#2E7A74', '#D6A23C', '#F0C661', '#8E99A0', '#EAD9AC', '#5A4630', '#BC6240', '#48627C', '#C29A5C', '#B4A692'

def db_rope(mb, pts, r=.022, col=DB_ROPE):
    """Cima ritorta a quattro facce: meta' dei triangoli della cord() del kit, stessa lettura a trefoli."""
    P_ = [Vector(p) for p in pts]; D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]
    m = max(2, min(48, int(D[-1]/(r*L3(3.6, 7., 14.))))); j = 0; Q = []
    for i in range(m+1):
        q = D[-1]*i/m
        while j < len(D)-2 and q > D[j+1]: j += 1
        Q.append(P_[j].lerp(P_[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j])))
    vs, cs = [], []; k_ = L3(4, 3, 3)
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = d.orthogonal().normalized() if abs(d.z) > .98 else d.cross(Vector((0, 0, 1))).normalized(); t = s_.cross(d)
        for k in range(k_): a = 2*math.pi*k/k_+i*.75; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r*1.1); cs.append(.5 if k == i % k_ else 1.06 if k % 2 else .9)
    with tint(mb, col): mb.add(vs, [(i*k_+k, (i+1)*k_+k, (i+1)*k_+(k+1) % k_, i*k_+(k+1) % k_) for i in range(m) for k in range(k_)], [uv(PLASTER, .5, .5)]*len(vs), cs)

def db_strand(mb, pts, r, col=DB_ROPE):
    """Filo di rete: tubo a tre facce senza suddivisioni."""
    P_ = [Vector(p) for p in pts]; vs = []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.orthogonal().normalized(); t = s_.cross(d)
        vs += [p+(s_*math.cos(a)+t*math.sin(a))*r*1.15 for a in (0, 2.09, 4.19)]
    with tint(mb, col): mb.add(vs, [(i*3+k, (i+1)*3+k, (i+1)*3+(k+1) % 3, i*3+(k+1) % 3) for i in range(len(P_)-1) for k in range(3)], [uv(PLASTER, .5, .5)]*len(vs), [(1.05, .9, .7)[i % 3] for i in range(len(vs))])

def db_wrap(mb, x, y, z, r, k=3, col=DB_ROPE):
    """Legatura: giri di cima attorno a un palo."""
    if C.lod == 2: return
    for i in range(min(k, 3) if not C.lod else 1): db_ring(mb, (x, y, z+(i-(min(k, 3)-1)/2)*.06), r, .026, col, (0, 0, 1), n=L3(8, 6, 4))

def db_wood(mb, R, c, size, col, M, long=0):
    """Trave a spigoli vivi (12 triangoli) con la venatura lungo l'asse long."""
    h = [q/2 for q in size]; c = Vector(c); cell = R.choice(W_PAINT); u0 = R.uniform(0, max(0, 1-size[long]/2.1)); vs, us, cs, fs = [], [], [], []; sh = R.uniform(.86, 1.)
    for ax in range(3):
        o = [i for i in range(3) if i != ax]; a = long if long in o else o[0]; b = o[0] if a == o[1] else o[1]
        for sg in (-1, 1):
            q = []
            for pa, pb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = Vector((0, 0, 0)); v[ax] = sg*h[ax]; v[a] = pa*h[a]; v[b] = pb*h[b]
                q.append((c+M @ v, uv(cell, u0+(pa*h[a]+h[a])/2.1 if ax != long else .3+.2*pa, .1+.8*(pb+1)/2)))
            n_ = (q[1][0]-q[0][0]).cross(q[2][0]-q[0][0]); axis = Vector((0, 0, 0)); axis[ax] = sg
            if n_.dot(M @ axis) < 0: q = q[::-1]
            k = len(vs); vs += [v for v, _ in q]; us += [u for _, u in q]; fs.append((k, k+1, k+2, k+3))
            cs += [sh*(1.08 if (M @ axis).z > .5 else .7 if ax == long else .92)]*4
    with tint(mb, col): mb.add(vs, fs, us, cs, smooth=False)

def db_sweep(mb, R, P_, w, h, col):
    """Tavola continua lungo una spezzata curva (profili del tetto): niente giunti sovrapposti."""
    P_ = [Vector(p) for p in P_]; n = len(P_); vs, us, cs = [], [], []; cell = R.choice(W_PAINT); D = 0.
    for i, p in enumerate(P_):
        d = (P_[min(i+1, n-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized(); t = s_.cross(d)
        if i: D += (p-P_[i-1]).length
        for k, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))):
            vs.append(p+s_*a*w/2+t*b*h/2); us.append(uv(cell, tri_wave(D/2.1), .1+.8*(k % 2))); cs.append(1.05 if k in (2, 3) else .85)
    F = [(i*5+k, (i+1)*5+k, (i+1)*5+k+1, i*5+k+1) for i in range(n-1) for k in range(4)]
    c0 = sum(vs[:4], Vector())/4; n0 = (vs[F[0][1]]-vs[F[0][0]]).cross(vs[F[0][2]]-vs[F[0][0]])
    if n0.dot(vs[F[0][0]]-c0) < 0: F = [f[::-1] for f in F]
    e0, e1 = (0, 1, 2, 3), tuple((n-1)*5+k for k in range(4))
    for e, out in ((e0, P_[0]-P_[1]), (e1, P_[-1]-P_[-2])):
        if (vs[e[1]]-vs[e[0]]).cross(vs[e[2]]-vs[e[0]]).dot(out) < 0: e = e[::-1]
        F.append(e)
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)

def db_dir(a, b):
    """Rotazione che porta l'asse X sulla direzione a -> b."""
    d = (Vector(b)-Vector(a)).normalized(); return Vector((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4()

def db_beam(mb, R, a, b, w=.13, h=.13, col=DB_WOOD, bev=None):
    """Trave squadrata fra due punti qualsiasi."""
    a, b = Vector(a), Vector(b); db_wood(mb, R, (a+b)/2, ((b-a).length, w, h), col, db_dir(a, b).to_3x3())

def db_box(mb, R, c, size, col, rz=0, long=0, bev=None):
    db_wood(mb, R, c, size, col, Matrix.Rotation(math.radians(rz), 3, 'Z'), long)

def db_cube(mb, c, size, col, rz=0, cell=None, sh=1.):
    """Parallelepipedo a spigoli vivi (12 triangoli) per libri, liste e pezzi minuti."""
    h = [q/2 for q in size]; a = math.radians(rz); ca, sa = math.cos(a), math.sin(a); c = Vector(c); cell = cell or PLASTER
    vs = [c+Vector((x*h[0]*ca-y*h[1]*sa, x*h[0]*sa+y*h[1]*ca, z*h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)); vv, fs, cs = [], [], []
    for f, k in zip(F, (.82, .95, .9, .86, .7, 1.1)):
        n = len(vv); vv += [vs[i] for i in f]; fs.append((n, n+1, n+2, n+3)); cs += [k*sh]*4
    with tint(mb, col): mb.add(vv, fs, [uv(cell, *q) for _ in F for q in ((.2, .2), (.6, .2), (.6, .5), (.2, .5))], cs, smooth=False)

def db_log(mb, R, a, b, r0, r1=None, col=DB_WOOD, seg=2, ends=(1, 1)):
    with tint(mb, col): log(mb, R, a, b, r0, r1, wob=.08, seg=seg, ends=ends)

def db_cyl(mb, a, b, r0, col, r1=None, n=None, caps=(1, 1), sh=(.82, 1.05), cell=None):
    """Cilindro o cono pulito fra due punti (ottone, vetro, rocchetti)."""
    a, b = Vector(a), Vector(b); r1 = r0 if r1 is None else r1; n = n or L3(8, 6, 5); d = (b-a).normalized()
    s_ = d.orthogonal().normalized(); t = d.cross(s_); cell = cell or PLASTER
    vs = [p+(s_*math.cos(2*math.pi*i/n)+t*math.sin(2*math.pi*i/n))*r for p, r in ((a, r0), (b, r1)) for i in range(n)]
    cs = [sh[0 if i < n else 1]*(.86+.22*max(0, math.sin(2*math.pi*(i % n)/n+1.))) for i in range(2*n)]
    F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    with tint(mb, col):
        mb.add(vs, F, [uv(cell, .3+.4*(i % n)/n, .3+.3*(i//n)) for i in range(2*n)], cs)
        for on, base, sh_, rev in ((caps[0], 0, sh[0]*.85, True), (caps[1], n, sh[1]*1.05, False)):
            if not on: continue
            ring = vs[base:base+n]; idx = list(range(n))[::-1] if rev else list(range(n))
            mb.add(ring, [tuple(idx)], [uv(cell, .5+.2*math.cos(2*math.pi*i/n), .5+.2*math.sin(2*math.pi*i/n)) for i in range(n)], [sh_]*n, smooth=False)

def db_ball(mb, c, r, col, n=None, m=None, sq=1.):
    n = n or L3(10, 8, 6); m = m or L3(6, 5, 4)
    vs = [Vector(c)+Vector((math.sin(math.pi*j/m)*math.cos(2*math.pi*i/n)*r, math.sin(math.pi*j/m)*math.sin(2*math.pi*i/n)*r, math.cos(math.pi*j/m)*r*sq)) for j in range(m+1) for i in range(n)]
    cs = [.72+.45*max(0, math.cos(math.pi*(j/m-.25)))*(.6+.4*max(0, math.sin(2*math.pi*i/n-.3))) for j in range(m+1) for i in range(n)]
    F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(m) for i in range(n)]
    with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .3+.3*(i % n)/n, .3+.3*j/m) for j in range(m+1) for i in range(n)], cs)

def db_ring(mb, c, r, t, col, normal=(0, 0, 1), n=None):
    """Anello a sezione quadra: cerchi di botte, meridiani, sfere armillari, occhielli."""
    n = n or L3(8, 7, 5); c = Vector(c); d = Vector(normal).normalized(); s_ = d.orthogonal().normalized(); u = d.cross(s_); vs, cs = [], []
    for i in range(n):
        a = 2*math.pi*i/n; o = s_*math.cos(a)+u*math.sin(a)
        for k, (q, z) in enumerate(((t, 0), (0, t), (-t, 0), (0, -t))): vs.append(c+o*(r+q)+d*z); cs.append((1.15, 1., .7, .85)[k])
    with tint(mb, col): mb.add(vs, [(i*4+k, ((i+1) % n)*4+k, ((i+1) % n)*4+(k+1) % 4, i*4+(k+1) % 4) for i in range(n) for k in range(4)], [uv(PLASTER, .4, .4)]*len(vs), cs)

def db_sheet(mb, f, nu, nv, col, off, sh=1., back=.74, mat=0, shade=None):
    """Telo a due facce su f(u, v); off = scostamento della faccia di rovescio (evita lo sfarfallio anche sui teli verticali)."""
    nu, nv = L3(nu, max(2, nu//2), max(1, nu//4)), L3(nv, max(2, nv//2), max(1, nv//4)); m = nv+1; off = Vector(off)
    P_ = [f(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]
    us = [uv(PLASTER, tri_wave(i/nu*1.7), tri_wave(j/nv*1.3)) for i in range(nu+1) for j in range(nv+1)]
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)]
    n_ = (P_[m]-P_[0]).cross(P_[1]-P_[0])
    flip = n_.dot(off) > 0
    sd = shade or (lambda u, v: .93+.09*math.sin(u*11+v*5))
    with tint(mb, col):
        cs = [sh*sd(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]
        mb.add(P_, [g[::-1] for g in F] if flip else F, us, cs, mat=mat)
        mb.add([p+off for p in P_], F if flip else [g[::-1] for g in F], us, [c*back for c in cs], mat=mat)

def db_stitch(mb, f, a, b, k, up, col=DB_INK, l=.028):
    """Cucitura: punti di traverso lungo il segmento (u, v) a -> b del telo f, sollevati di up."""
    if C.lod: return
    up = Vector(up)
    for i in range(k):
        t = (i+.5)/k; u, v = lerp(a[0], b[0], t), lerp(a[1], b[1], t); p = f(u, v)+up
        d = f(min(1, u+(b[0]-a[0])*.02), min(1, v+(b[1]-a[1])*.02))-f(max(0, u-(b[0]-a[0])*.02), max(0, v-(b[1]-a[1])*.02))
        s_ = d.cross(up).normalized()*l; w = d.normalized()*.005
        with tint(mb, col): mb.add([p-s_-w, p+s_-w, p+s_+w, p-s_+w], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [.9]*4, smooth=False)

def db_roll(mb, R, a, b, r, col=DB_ROLL, ties=(), tie=DB_ROPE, flap=True):
    """Rotolo di tela o di carta: corpo, teste a spirale (anelli chiari e scuri), lembo e legature."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); n = L3(8, 6, 5) if r > .05 else L3(6, 5, 4); s_ = d.orthogonal().normalized(); t = d.cross(s_)
    db_cyl(mb, a, b, r, col, n=n, caps=(0, 0), sh=(.95, 1.02))
    for e, sg in ((a, -1), (b, 1)):
        rings = ((1., 1., 0), (.62, .6, .008), (0, 1.05, .012)) if C.lod == 0 else ((1., .95, 0), (0, .65, .006))
        vs = [e+d*sg*o+(s_*math.cos(2*math.pi*i/n)+t*math.sin(2*math.pi*i/n))*r*k for k, _, o in rings for i in range(n)]
        cs = [c for _, c, _ in rings for i in range(n)]
        F = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(rings)-1) for i in range(n)]
        if sg < 0: F = [g[::-1] for g in F]
        with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, smooth=False)
    if flap and C.lod < 2:                                                                          # lembo di coda
        w = s_*r*1.015
        with tint(mb, col): mb.add([a+w, b+w, b+(s_+t*.45).normalized()*r*1.09, a+(s_+t*.45).normalized()*r*1.09], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .7, .2), uv(PLASTER, .7, .3), uv(PLASTER, .2, .3)], [1.12]*4, smooth=False)
    if C.lod < 2:
        for q in ties:
            p = a.lerp(b, q)
            for k in range(L3(2 if r > .08 else 1, 1, 1)):
                db_ring(mb, p+d*(k-.5*(r > .08))*.032, r+.008, .018, tie, d, n=n)

def db_coil(mb, R, p, rx, rz, k=4, th=.022, axis='y', col=DB_ROPE):
    """Matassa di cima appesa: spire lunghe e fitte una nell'altra, con la legatura in cima."""
    p = Vector(p); th *= 1.35; k = L3(max(3, k-1), 2, 1)
    for i in range(k):
        o = Vector((R.uniform(-.015, .015), (i-k/2)*th*.9, R.uniform(-.02, .02)))
        sx, sz = rx*(.82-.34*(i % 2))*R.uniform(.9, 1.08), rz*(1-.1*(i % 2))*R.uniform(.93, 1.04); m = L3(12, 9, 6)
        db_rope(mb, [p+o+Vector((math.sin(a)*sx*(1-.18*math.cos(a)), 0, -rz+math.cos(a)*sz)) for a in (2*math.pi*j/m for j in range(m+1))], th, col)
    for i in range(L3(2, 1, 0)): db_ring(mb, p+Vector((0, 0, -rz*.22-.055*i)), rx*.42, th*.9, col, (0, 0, 1), n=L3(8, 6, 4))

def db_flat_coil(mb, R, x, y, z, r=.22, th=.022):
    """Cima adugliata a terra."""
    th *= 1.3; m = L3(32, 20, 10); turns = 2.3
    db_rope(mb, [Vector((x+math.cos(a)*q, y+math.sin(a)*q, z+th)) for a, q in ((2*math.pi*turns*i/m, r-th*2.1*turns*i/m) for i in range(m+1))], th, DB_ROPE)
    db_rope(mb, [Vector((x+r, y, z+th)), Vector((x+r+.1, y-.07, z+th)), Vector((x+r+.2, y-.02, z+th))], th, DB_ROPE)

def db_line(mb, pts, w, col, normal):
    """Tratto dipinto piatto (coste sulle carte, lancette, tacche)."""
    n_ = Vector(normal).normalized()
    with tint(mb, col):
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); s_ = (b-a).cross(n_).normalized()*w/2; q = [a-s_, a+s_, b+s_, b-s_]
            if (q[1]-q[0]).cross(q[2]-q[0]).dot(n_) < 0: q = q[::-1]
            mb.add(q, [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [.95]*4, smooth=False)

def db_poly(mb, pts, col, normal, c=1.):
    n_ = Vector(normal); P_ = [Vector(p) for p in pts]
    if (P_[1]-P_[0]).cross(P_[2]-P_[0]).dot(n_) < 0: P_ = P_[::-1]
    with tint(mb, col): mb.add(P_, [tuple(range(len(P_)))], [uv(PLASTER, tri_wave(p.x*.7+.3), tri_wave((p.y+p.z)*.7+.3)) for p in P_], [c]*len(P_), smooth=False)

def db_ground(mb, R, x0, x1, y0, y1):
    """Piazzola della tavola: terra battuta dal bordo irregolare, ciottoli, sassolini e ciuffi d'erba sul margine."""
    cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2
    sq = lambda a, k: (cx+rx*k*math.copysign(abs(math.cos(a))**.45, math.cos(a)), cy+ry*k*math.copysign(abs(math.sin(a))**.45, math.sin(a)))
    n = L3(48, 28, 14); edge = [(*sq(2*math.pi*i/n, R.uniform(.96, 1.05)), .006) for i in range(n)]
    db_poly(mb, edge, '#B58158', (0, 0, 1), .95)
    with tint(mb, '#96694A'):
        mb.add([Vector(p) for p in edge]+[Vector((p[0]*1.01, p[1]*1.01, -.06)) for p in edge], [(i+n, (i+1) % n+n, (i+1) % n, i) for i in range(n)], [uv(PLASTER, .5, .5)]*(2*n), [.8]*(2*n), smooth=False)
    step = L3(.55, .68, .95); y = y0+.14; row = 0
    while y < y1-.1:
        x = x0+.12+(step*.5 if row % 2 else 0)
        while x < x1-.08:
            px, py = x+R.uniform(-.04, .04), y+R.uniform(-.04, .04); inside = (abs(px-cx)/rx)**4.5+(abs(py-cy)/ry)**4.5 < .82
            if inside and R.random() < .93:
                k = 5 if C.lod < 2 else 4; rr = step*R.uniform(.44, .53); h = R.uniform(.018, .034); ph = R.uniform(0, 6)
                ring = [(math.cos(ph+2*math.pi*i/k)*rr*R.uniform(.85, 1.12), math.sin(ph+2*math.pi*i/k)*rr*R.uniform(.72, 1.)) for i in range(k)]
                vs = [Vector((px+a, py+b, .004)) for a, b in ring]+[Vector((px+a*.82, py+b*.82, h)) for a, b in ring]
                cell = R.choice(STONES[:8])
                with tint(mb, R.choice(('#B7A690', '#C4AF92', '#A8998A', '#BDA184'))):
                    mb.add(vs, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k, 2*k))], [uv(cell, .5+(v.x-px)/(rr*3), .5+(v.y-py)/(rr*3)) for v in vs], [.78]*k+[1.05]*k, smooth=False)
            x += step
        y += step*.88; row += 1
    for i in range(L3(20, 9, 0)):
        x, y = sq(R.uniform(0, 6.28), R.uniform(.93, 1.08)); s = R.uniform(.025, .065)
        db_ball(mb, (x, y, s*.3), s, R.choice(('#A89A86', '#C8B89C', '#8E8478')), n=6, m=3, sq=.6)
    pts = [sq(a, R.uniform(.9, 1.0)) for a in (R.uniform(0, 6.28) for _ in range(L3(22, 13, 7)))]
    for x, y in pts:
        for _ in range(L3(5, 3, 2)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .06), 0), R.uniform(.07, .2)*(1.5 if y > cy else 1), L3(.022, .036, .07), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)

def db_door(mb, R, x, y, w=1.0, h=2.15, arch=False):
    """Porta verde acqua chiusa, fissa, con stipiti, chiodi e maniglia (affaccia verso -Y)."""
    k = L3(6, 4, 2)
    for i in range(k):
        u = -w/2+w*(i+.5)/k; hh = h-(.22*(2*u/w)**2 if arch else 0)
        db_box(mb, R, (x+u, y-.03, hh/2), (w/k-.012, .06, hh), DB_TEAL if i % 2 else '#357F76', long=2)
    for z in (.32, 1.35): db_box(mb, R, (x, y-.075, z), (w-.08, .025, .1), '#27635F')
    for sg in (-1, 1): db_beam(mb, R, (x+sg*(w/2+.07), y-.05, -.02), (x+sg*(w/2+.07), y-.05, h+.04), .13, .13, DB_WOOD)
    db_beam(mb, R, (x-w/2-.18, y-.06, h+.08), (x+w/2+.18, y-.06, h+.08), .15, .14, DB_WOOD)
    db_ring(mb, (x+w*.3, y-.10, 1.02), .045, .011, '#3C3430', (0, 1, 0), n=L3(10, 7, 5))
    if C.lod == 0:
        for z in (.32, 1.35):
            for i in range(5): db_ball(mb, (x-w/2+.12+i*(w-.24)/4, y-.09, z), .016, '#3C3430', n=6, m=3)

def db_wall(mb, R, a, b, h, col=DB_PINK, posts=(), rails=(), z0=-.05):
    """Muro intonacato rosa sul segmento a -> b, a due facce, col suo telaio di legno."""
    ax, ay = a; bx, by = b; L = math.hypot(bx-ax, by-ay); rz = math.degrees(math.atan2(by-ay, bx-ax))
    nx, nz = max(2, round(L/L3(.5, .9, 2.))), max(2, round((h-z0)/L3(.5, .9, 2.)))
    with put(mb, ax, ay, 0, rz):
        with tint(mb, col):
            for y, fl in ((0, False), (.12, True)):
                sheet(mb, lambda u, v, y=y, fl=fl: Vector((L*u, y+(1 if fl else -1)*.014*abs(n3((u*L, v*3, y), 1.7))*(0 < u < 1), lerp(z0, h, v))), nx, nz, PLASTER, lambda u, v: lerp(.74, 1.02, min(1, v*2.2)), lambda u, v: (tri_wave(u*L/3.5), tri_wave(v*1.2)), flip=fl)
            quad(mb, [(0, 0, h), (L, 0, h), (L, .12, h), (0, .12, h)], PLASTER, .8)
        for x in posts: db_beam(mb, R, (x, -.02, 0), (x, -.02, h), .12, .13)
        for z in rails: db_beam(mb, R, (0, -.015, z), (L, -.015, z), .10, .12)

def db_stool(mb, R, x, y, h=.46, r=.19):
    with put(mb, x, y, 0, R.uniform(0, 90)):
        with tint(mb, DB_WOOD2): lathe(mb, [(0, h-.07, .7), (r*.94, h-.07, .75), (r, h-.035, 1.), (r*.95, h, 1.08), (0, h+.004, 1.1)], WOODS[1], n=L3(10, 8, 6))
        for i in range(4):
            a = i*math.pi/2+.78; db_log(mb, R, (math.cos(a)*r*.95, math.sin(a)*r*.95, 0), (math.cos(a)*r*.55, math.sin(a)*r*.55, h-.05), .028, .03, seg=1)
        if C.lod < 2:
            for i in range(4):
                a, b = i*math.pi/2+.78, (i+1)*math.pi/2+.78; db_log(mb, R, (math.cos(a)*r*.82, math.sin(a)*r*.82, .16), (math.cos(b)*r*.82, math.sin(b)*r*.82, .16), .016, col=DB_WOOD, seg=1, ends=(0, 0))

def db_crate(mb, R, x, y, z, w, d, h, rz=0, col=DB_WOOD2, lid=True):
    """Cassa di assi con telaio e diagonale su ogni fianco."""
    with put(mb, x, y, z, rz):
        for i in range(3):
            zz = h*(i+.5)/3
            for sg in (-1, 1): db_box(mb, R, (0, sg*(d/2-.012), zz), (w-.02, .024, h/3-.008), col); db_box(mb, R, (sg*(w/2-.012), 0, zz), (.024, d-.05, h/3-.008), col, long=1)
        for sx in (-1, 1):
            for sy in (-1, 1): db_box(mb, R, (sx*(w/2-.02), sy*(d/2-.0), h/2), (.055, .045, h+.012), DB_WOOD, long=2)
        for sg in (-1, 1):
            for zz in (.03, h-.03): db_box(mb, R, (0, sg*(d/2+.008), zz), (w, .022, .055), DB_WOOD); db_box(mb, R, (sg*(w/2+.008), 0, zz), (.022, d, .055), DB_WOOD, long=1)
            if C.lod < 2:
                db_beam(mb, R, (-w/2+.04, sg*(d/2+.006), .06), (w/2-.04, sg*(d/2+.006), h-.06), .018, .055, DB_WOOD)
                db_beam(mb, R, (sg*(w/2+.006), -d/2+.04, .06), (sg*(w/2+.006), d/2-.04, h-.06), .018, .055, DB_WOOD)
        if lid:
            for i in range(4): db_box(mb, R, (0, -d/2+d*(i+.5)/4, h+.015), (w-.03, d/4-.01, .024), col)
        else: db_poly(mb, [(-w/2, -d/2, h*.35), (w/2, -d/2, h*.35), (w/2, d/2, h*.35), (-w/2, d/2, h*.35)], '#2E241E', (0, 0, 1))

def db_barrel(mb, R, x, y, r, h, col='#9A5F38'):
    """Botte a doghe con quattro cerchi di ferro."""
    n = L3(10, 8, 6)
    with put(mb, x, y, 0):
        with tint(mb, col):
            prof = [(r*.84, 0, .7), (r*.97, h*.25, .9), (r*1.04, h*.5, 1.), (r*.97, h*.75, 1.05), (r*.86, h, 1.1), (r*.74, h, .8), (r*.72, h*.86, .4), (0, h*.86, .35)]
            lathe(mb, prof, WOODS[1], n=n, rep=5)
        if C.lod == 0:
            for i in range(n):                                                                       # fughe fra le doghe
                a = 2*math.pi*i/n; db_strand(mb, [Vector((math.cos(a)*k*1.004, math.sin(a)*k*1.004, z)) for k, z in ((r*.84, .01), (r*.97, h*.25), (r*1.04, h*.5), (r*.97, h*.75), (r*.86, h-.01))], .005, DB_DARKW)
        for z, k in ((.08, .885), (.30, .99), (.70, .99), (.92, .895)): db_ring(mb, (0, 0, h*z), r*k+.008, .016, '#5A5654', n=n) if C.lod == 0 or z in (.08, .92) else None

def db_basket(mb, R, x, y, z, r, h):
    """Cesto di vimini a cerchi intrecciati col bordo grosso."""
    with put(mb, x, y, z):
        with tint(mb, '#B07C40'):
            k = L3(4, 3, 2); prof = [(r*.7, 0, .55)]
            for i in range(k):
                rr = lerp(r*.76, r, (i+.5)/k); prof += [(rr*.96, h*i/k, .6), (rr*1.05, h*(i+.5)/k, 1.12 if i % 2 else .92)]
            lathe(mb, prof+[(r*.97, h, .7), (r*.86, h*.96, .5), (r*.8, h*.55, .38), (0, h*.5, .3)], WICK, n=L3(12, 9, 7), rep=5)
        db_ring(mb, (0, 0, h), r*.99, .028, '#C08E4E')
        if C.lod == 0:
            for i in range(14):
                a = 2*math.pi*i/14; db_strand(mb, [Vector((math.cos(a)*r*.8, math.sin(a)*r*.8, .02)), Vector((math.cos(a)*r*1.06, math.sin(a)*r*1.06, h*.92))], .008, '#8A5E30')

def db_spool(mb, R, x, y, z, r, h, thread, col=DB_WOOD2):
    """Rocchetto: due flange di legno e il filo avvolto a righe."""
    n = L3(8, 6, 5)
    with put(mb, x, y, z):
        db_cyl(mb, (0, 0, 0), (0, 0, h*.12), r, col, n=n); db_cyl(mb, (0, 0, h*.88), (0, 0, h), r*.9, col, n=n)
        db_cyl(mb, (0, 0, h*.12), (0, 0, h*.88), r*.68, thread, n=n, caps=(0, 0))
        if C.lod == 0:
            db_ring(mb, (0, 0, h*.4), r*.69, .007, thread, n=n)
        db_cyl(mb, (0, 0, h), (0, 0, h+.015), r*.2, '#3C3028', n=6)

def db_shears(mb, R, p, ang, l=.34, up=(0, 0, 1)):
    """Forbici da velaio: due lame d'acciaio incrociate e due occhielli, appoggiate di piatto o appese (up = normale del piano)."""
    u = Vector(up).normalized(); s0 = Vector((1, 0, 0)) if abs(u.x) < .9 else Vector((0, 1, 0)); s0 = (s0-u*s0.dot(u)).normalized(); t0 = u.cross(s0)
    p = Vector(p); a0 = math.radians(ang)
    for sg in (-1, 1):
        d = s0*math.cos(a0+sg*.20)+t0*math.sin(a0+sg*.20); e = d.cross(u)
        tip = p+d*l*.55+u*.008*sg
        with tint(mb, '#AAB4BA'):
            q = [p+e*.022, p-e*.022, tip]
            mb.add(q+[x+u*.012 for x in q], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], [uv(PLASTER, .4, .4)]*6, [1.15, .9, 1.2, 1.15, .9, 1.2], smooth=False)
        h_ = p-d*l*.30+u*.008
        db_cyl(mb, p, h_, .012, '#4A4442', n=6, caps=(0, 0)); db_ring(mb, h_-d*.04, .042, .012, '#4A4442', u, n=L3(10, 7, 5))
    db_ball(mb, p+u*.016, .016, DB_BRASS, n=6, m=4)

def db_lamp(mb, R, x, y, z, s=1.):
    """Lanterna da nave appoggiata: base e cappello d'ottone, vetro acceso, gabbia e maniglia."""
    n = L3(10, 7, 5)
    with put(mb, x, y, z, 0, 0, 0, s):
        with tint(mb, DB_BRASS): lathe(mb, [(0, 0, .6), (.11, 0, .7), (.12, .025, 1.1), (.075, .05, .9), (.085, .075, 1.)], PLASTER, n=n)
        with tint(mb, '#F4A742'): lathe(mb, [(.06, .075, .9), (.085, .16, 1.), (.055, .26, .9)], FIRE, n=n)
        with tint(mb, DB_BRASS): lathe(mb, [(.075, .26, .8), (.095, .28, 1.15), (.05, .33, .9), (.03, .37, 1.), (0, .375, 1.)], PLASTER, n=n)
        for i in range(4):
            a = i*math.pi/2+.4; db_strand(mb, [Vector((math.cos(a)*k, math.sin(a)*k, zz)) for k, zz in ((.078, .06), (.102, .17), (.075, .275))], .007, '#7A5A28')
        db_ring(mb, (0, 0, .405), .045, .008, DB_BRASS, (0, 1, 0), n=n)

# ====================================================================================================== veleria
def db_coast_shop_sails(_R):
    """La veleria: tenda di tela su pertiche legate, banco da lavoro con gli attrezzi, scaffale dei rotoli, fianco rattoppato. 6 x 3,7 m, alta 3,4."""
    R = random.Random(5211); mb = MB()
    db_ground(mb, R, -3.0, 2.95, -2.25, 2.05)
    BY = 1.5                                                                                         # muro di fondo
    db_wall(mb, R, (-2.25, BY), (2.3, BY), 2.42, DB_PINK, posts=(.06, 1.82, 3.28, 4.49), rails=(2.36,))
    for x in (-2.2, -.75, .75, 2.2): db_beam(mb, R, (x, BY+.15, 0), (x, BY+.15, 2.4), .12, .08)
    for z in (.12, 1.3): db_beam(mb, R, (-2.25, BY+.155, z), (2.3, BY+.155, z), .12, .12)
    db_wall(mb, R, (2.24, .12), (2.24, BY), 2.18, DB_PINK2, rails=(.16, 2.12))
    # montanti e pertiche
    for x, y, h in ((-2.28, -.15, 2.75), (2.26, .08, 3.32), (-2.28, BY+.05, 2.5), (2.28, BY+.05, 2.5)):
        db_beam(mb, R, (x, y, -.08), (x, y, h), .16, .16, DB_WOOD)
        db_ball(mb, (x, y, .02), .15, DB_STONE, n=8, m=4, sq=.55)
    db_beam(mb, R, (-2.28, .2, 2.7), (-1.75, .2, 3.08), .11, .11)
    db_log(mb, R, (-1.85, .2, 3.12), (2.55, .2, 3.18), .075, col=DB_WOOD, seg=6)                      # colmo
    db_wrap(mb, 2.26, .12, 3.14, .12, 5); db_wrap(mb, 2.26, .12, 2.92, .11, 4); db_wrap(mb, 2.26, .12, 2.35, .12, 5)
    for x in (-1.6, -.55, .55, 1.65, 2.4):                                                           # legature del colmo
        for k in range(L3(2, 2, 1)): db_ring(mb, (x+k*.05, .2, 3.165), .088, .024, DB_ROPE, (1, 0, 0), n=L3(8, 6, 5))
    db_log(mb, R, (-3.12, -1.66, 2.27), (1.02, -1.66, 2.60), .06, col=DB_WOOD, seg=5)                 # pertica del davanti
    for x in (-2.95, -2.45, -.9, .55, .9):
        for k in range(L3(2, 2, 1)): db_ring(mb, (x+k*.045, -1.66, 2.285+.08*(x+2.9)), .072, .021, DB_ROPE, (1, 0, 0), n=L3(8, 6, 5))
    db_beam(mb, R, (-2.28, -.2, 2.0), (-2.5, -1.62, 2.28), .09, .10)                                  # braccio dal montante sinistro
    db_beam(mb, R, (-2.28, -.2, 2.55), (-2.28, -.75, 2.2), .07, .08)
    db_rope(mb, [Vector((-3.05, -1.66, 2.30)), Vector((-2.7, -.85, 2.55)), Vector((-2.3, -.15, 2.72))], .018)
    db_log(mb, R, (.62, -.98, .92), (.22, -1.63, 2.53), .045, .04, col=DB_WOOD2, seg=3)               # puntello obliquo sul banco
    db_log(mb, R, (.12, -1.66, 2.61), (.34, -1.66, 2.63), .05, col=DB_WOOD2, seg=1)
    db_wrap(mb, .6, -.99, .98, .055, 3)
    # fianco destro: trave avanti e indietro, pertica in fondo
    db_log(mb, R, (2.40, -.75, 2.26), (2.40, 1.92, 2.34), .08, col=DB_WOOD, seg=5)
    db_beam(mb, R, (2.33, -.60, 2.24), (2.27, -.05, 1.75), .09, .10)
    for y in (-.6, -.1, .55, 1.15, 1.62):
        for k in range(L3(2, 1, 1)): db_ring(mb, (2.40, y+k*.05, 2.285+.012*y), .095, .023, DB_ROPE, (0, 1, 0), n=L3(8, 6, 5))
    db_log(mb, R, (2.2, 1.62, 2.40), (3.02, 1.62, 2.44), .06, col=DB_WOOD, seg=2)
    db_wrap(mb, 2.28, 1.62, 2.38, .1, 3)
    # travicelli a vista sul lato destro e rotolo posato sulla catena
    db_beam(mb, R, (.9, BY, 2.40), (.9, .2, 3.08), .08, .09, DB_DARKW); db_beam(mb, R, (2.26, BY, 2.36), (2.26, .14, 3.05), .09, .10)
    db_beam(mb, R, (.6, .75, 2.55), (2.35, .75, 2.55), .10, .10, DB_DARKW)
    db_roll(mb, R, (1.25, .68, 2.68), (1.75, .68, 2.68), .08, DB_CANVAS2, ties=(.5,))
    # tele
    sag_ties = lambda u: abs(math.sin(u*math.pi*3))
    def front(u, v):
        x = lerp(lerp(-3.0, .9, u), lerp(-1.75, 1.95, u), v); y = lerp(-1.66, .2, v)
        z = lerp(lerp(2.33, 2.655, u), 3.235, v)-.07*abs(math.sin(u*math.pi*2))*(1-v)**2-.17*math.sin(math.pi*v)*(.55+.45*math.sin(math.pi*u))-.08*abs(math.sin(math.pi*(x+1.75)/1.233))*v**5-.05*abs(math.sin(u*math.pi*2.6))*(1-v)**4
        z -= .035*math.sin(u*31+v*3)*math.sin(math.pi*v)*sag_ties(u)
        return Vector((x, y, z))
    def rear(u, v):
        x = lerp(lerp(-2.0, 2.45, u), lerp(-1.75, 2.45, u), v); y = lerp(1.86, .2, v)
        return Vector((x, y, lerp(2.47, 3.235, v)-.11*math.sin(math.pi*v)*(.5+.5*math.sin(math.pi*u))-.08*abs(math.sin(math.pi*(x+1.75)/1.233))*v**5))
    db_sheet(mb, front, 24, 11, DB_CANVAS, (0, 0, -.022), back=.78)
    db_sheet(mb, rear, 14, 6, DB_CANVAS2, (0, 0, -.022), back=.72)
    for a, b, k in (((.0, .42), (1., .40), 46), ((.36, .02), (.36, .98), 16), ((.70, .02), (.70, .98), 16), ((.02, .06), (.98, .06), 46)): db_stitch(mb, front, a, b, k, (0, 0, .006))
    db_stitch(mb, rear, (.0, .45), (1., .45), 30, (0, 0, .006))
    for u in (0, .333, .666, 1):
        db_rope(mb, [front(u, 1)+Vector((0, 0, .02)), Vector((front(u, 1).x, .2, 3.27))], .016)
        db_rope(mb, [front(u, 0)+Vector((0, 0, .01)), Vector((front(u, 0).x, -1.66, 2.27+.08*(front(u, 0).x+3.12)))], .014)
    db_rope(mb, [front(i/16, 0) for i in range(17)], .014, '#B79A6A'); db_rope(mb, [front(1, i/12) for i in range(13)], .014, '#B79A6A')
    # tela rattoppata appesa al fianco
    def side(u, v):
        y = lerp(.14, 1.56, u); top = 2.19+.01*y; bulge = .085*math.sin(math.pi*v)*(.3+.7*abs(math.sin(u*math.pi*2.2)))+.02*math.sin(u*23)*v
        return Vector((2.34+bulge, y+.03*math.sin(v*5)*(1 if u < .5 else -1)*v, lerp(top, .55+.05*math.sin(u*9)+.04*math.sin(u*27), v)-.05*math.sin(math.pi*u*3)**2*(1-v)))
    db_sheet(mb, side, 14, 11, DB_CANVAS, (-.02, 0, 0), back=.7)
    for u0, v0, u1, v1, c in ((.06, .52, .50, .93, '#DDC89C'), (.56, .08, .93, .42, '#E2CDA0')):
        g = lambda u, v, u0=u0, v0=v0, u1=u1, v1=v1: side(lerp(u0, u1, u), lerp(v0, v1, v))+Vector((.012 if not C.lod else .035, 0, 0))
        db_sheet(mb, g, 6, 6, c, (-.004, 0, 0))
        for a, b in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))): db_stitch(mb, g, a, b, 8, (.006, 0, 0), l=.026)
    for a, b, k in (((.0, .48), (1., .46), 24), ((.53, .0), (.55, 1.), 26)): db_stitch(mb, side, a, b, k, (.016, 0, 0), l=.03)
    for u in (.02, .34, .66, .98): db_rope(mb, [side(u, 0)+Vector((0, 0, -.01)), Vector((2.42, lerp(.14, 1.56, u), 2.31+.012*u))], .013)
    for u in (.02, .98): db_rope(mb, [side(u, 1), Vector((2.34+(.01 if u < .5 else .0), lerp(.06, 1.6, u), .18))], .012)
    db_beam(mb, R, (2.30, .05, .14), (2.30, BY+.1, .14), .14, .16)
    # paranco e matassa sulla pertica in fondo a destra
    db_ring(mb, (2.86, 1.62, 2.32), .055, .016, '#4E4A48', (0, 1, 0)); db_ring(mb, (2.86, 1.62, 2.22), .045, .014, '#4E4A48', (1, 0, 0))
    with tint(mb, DB_WOOD2): boulder(mb, R, (2.86, 1.62, 1.86), (.24, .18, .34), .04)
    db_ring(mb, (2.86, 1.53, 2.0), .06, .02, DB_DARKW, (0, 1, 0))
    db_coil(mb, R, (2.86, 1.62, 1.90), .11, .50, 6, .024)
    db_coil(mb, R, (2.86, 1.57, 1.90), .07, .46, 4, .022)
    # fianco sinistro: rotolo appeso col telo, matasse
    for x in (-2.95, -2.45): db_rope(mb, [Vector((x, -1.66, 2.29)), Vector((x, -1.66, 1.93))], .017)
    db_roll(mb, R, (-3.12, -1.66, 1.80), (-2.28, -1.66, 1.84), .13, DB_ROLL, ties=(.2, .8))
    flap = lambda u, v: Vector((lerp(-2.93, -2.42, u), -1.66-.13+.03*math.sin(u*7)*v, lerp(1.80, 1.20+.04*math.sin(u*14), v)))
    db_sheet(mb, flap, 8, 6, DB_CANVAS2, (0, .006, 0)); db_stitch(mb, flap, (.05, .88), (.95, .88), 12, (0, -.006, 0))
    db_coil(mb, R, (-3.05, -1.82, 1.70), .13, .46, 4, .022); db_coil(mb, R, (-2.40, -1.82, 1.72), .10, .34, 4, .019)
    # muro di fondo: matassa, rotoli alti, forbici sul ceppo, scaffale, fascio di rotoli, porta
    db_log(mb, R, (-1.95, BY, 2.05), (-1.95, BY-.16, 2.08), .025, seg=1); db_coil(mb, R, (-1.95, BY-.12, 2.08), .15, .48, 4, .022)
    db_roll(mb, R, (-1.30, 1.02, .04), (-1.58, BY-.12, 2.05), .12, DB_ROLL, flap=True)
    db_roll(mb, R, (-.98, 1.0, .04), (-1.24, BY-.14, 2.08), .12, DB_CANVAS, flap=True)
    db_beam(mb, R, (-.62, 1.2, 0), (-.62, 1.2, 1.55), .12, .12, DB_DARKW); db_box(mb, R, (-.62, 1.16, 1.58), (.34, .22, .09), DB_WOOD2); db_box(mb, R, (-.62, 1.2, 1.70), (.2, .16, .16), DB_WOOD)
    for x in (-.72, -.52): db_log(mb, R, (x, 1.12, 1.42), (x, 1.02, 1.42), .012, seg=1); db_shears(mb, R, (x, 1.04, 1.24), 90, .30, up=(0, -1, 0))
    for x in (-.40, .76): db_beam(mb, R, (x, 1.14, 0), (x, 1.14, 2.12), .08, .09, DB_WOOD); db_beam(mb, R, (x, BY-.08, 0), (x, BY-.08, 2.12), .08, .09, DB_DARKW)
    for i, z in enumerate((.42, .96, 1.50, 2.02)):
        for k in range(2): db_box(mb, R, (.18, 1.21+.16*k, z), (1.22, .15, .045), DB_WOOD if i < 3 else DB_WOOD2)
    for z, r, xs in ((1.615, .095, (-.34, .62)), (1.075, .10, (-.30, .70))):
        db_roll(mb, R, (xs[0], 1.24, z), (xs[1], 1.24, z), r, DB_ROLL, ties=(.78,))
        db_roll(mb, R, (xs[0]+.12, 1.38, z+.06), (xs[1]-.05, 1.38, z+.06), r*.8, DB_CANVAS2)
    db_roll(mb, R, (-.28, 1.22, 2.14), (.58, 1.24, 2.14), .095, DB_CANVAS, ties=(.25,)); db_roll(mb, R, (-.12, 1.36, 2.13), (.72, 1.36, 2.13), .08, DB_ROLL)
    for i in range(L3(7, 4, 2)):                                                                      # attrezzi sui ripiani bassi: pulegge, bozzelli, gomitoli
        x = -.28+i*.16
        with tint(mb, R.choice((DB_WOOD2, DB_DARKW, '#8E6A40'))): boulder(mb, R, (x, 1.24+R.uniform(-.03, .06), .44), (.13, .11, R.uniform(.09, .15)), .1) if i % 2 else db_cyl(mb, (x, 1.25, .445), (x, 1.25, .56), .055, DB_BRASS if i == 2 else '#7A5030')
    for x in (-.2, .12, .46): db_flat_coil(mb, R, x, 1.27, .0, .13, .016)
    for i, (x, h, tl) in enumerate(((.86, 1.55, .02), (.98, 1.80, .06), (1.10, 1.95, .02), (.92, 1.35, -.04), (1.05, 1.62, -.03))):
        db_roll(mb, R, (x+tl*.4, .98+.08*(i % 3), .03), (x-tl, 1.30+.05*(i % 3), h), .062, (DB_ROLL, DB_CANVAS, DB_CANVAS2)[i % 3], flap=False)
    for z in (.62, 1.05):
        for k in range(L3(4, 2, 1)): db_rope(mb, [Vector((.99+math.cos(a)*.21, 1.11+(z-.6)*.15+math.sin(a)*.16, z+k*.028)) for a in (2*math.pi*j/L3(18, 10, 6) for j in range(L3(19, 11, 7)))], .013)
    db_log(mb, R, (1.17, 1.3, 0), (1.14, BY-.05, 1.5), .022, col=DB_DARKW, seg=1)
    db_door(mb, R, 1.70, BY-.02, .86, 2.2)
    lantern(mb, R, -.74, -.12, 2.06)
    # banco da lavoro
    X0, X1, YF, YB, H = -1.72, .78, -1.28, -.56, .86
    for i in range(3): db_box(mb, R, ((X0+X1)/2, lerp(YF, YB, (i+.5)/3), H), (X1-X0, (YB-YF)/3-.012, .11), DB_WOOD2 if i != 1 else '#A8744A', bev=.018)
    for x in (X0+.14, X1-.14):
        for y in (YF+.1, YB-.1): db_beam(mb, R, (x, y, 0), (x, y, H-.04), .12, .12, DB_WOOD)
        db_beam(mb, R, (x, YF+.1, .22), (x, YB-.1, .22), .07, .09, DB_DARKW)
        if C.lod < 2: db_beam(mb, R, (x, YF+.1, .5), (x+(.32 if x < 0 else -.32), YF+.1, H-.07), .06, .07, DB_WOOD)
    db_beam(mb, R, (X0+.1, YF+.1, H-.12), (X1-.1, YF+.1, H-.12), .06, .10, DB_WOOD)
    for k in range(3): db_box(mb, R, ((X0+X1)/2, YF+.18+.2*k, .24), (X1-X0-.2, .18, .04), DB_DARKW)
    for x, y, L_, r in ((-1.4, -.95, .34, .07), (-.95, -1.02, .28, .055), (-1.2, -.75, .4, .05)): db_roll(mb, R, (x, y, .26+r), (x+L_, y+.03, .26+r), r, DB_CANVAS2, ties=(.5,))
    db_flat_coil(mb, R, -.3, -.95, .26, .16, .018); db_crate(mb, R, .22, -.92, .26, .3, .3, .18, 12, DB_WOOD, lid=False)
    for i in range(L3(8, 4, 2)): db_cyl(mb, (-.66+i*.05+R.uniform(-.02, .02), -1.12+R.uniform(-.05, .1), .28), (-.60+i*.05+R.uniform(-.1, .1), -.9+R.uniform(-.08, .1), .29+R.uniform(0, .06)), .014, R.choice((DB_STEEL, DB_WOOD2, DB_DARKW)), n=6)
    # telo sul banco, con il lembo che pende
    def cloth_(u, v):
        x = lerp(-1.05, .30, u); d = YB-YF; s = v*(d+.24)
        if s <= d: return Vector((x, YB-s, H+.062+.010*math.sin(u*17+v*4)*math.sin(math.pi*u)))
        q = s-d; return Vector((x*(1-.02*q), YF-.02-.035*math.sin(u*11)*q*4, H+.062-q*(1-.2*abs(math.sin(u*13)))))
    db_sheet(mb, cloth_, 12, 8, DB_CANVAS, (0, .004, -.006), shade=lambda u, v: .95+.06*math.sin(u*13)-.14*(v > .78))
    db_stitch(mb, cloth_, (.04, .7), (.96, .7), 26, (0, 0, .007), l=.018)
    top = H+.072
    # mazzuola
    with tint(mb, '#8A5636'): plank(mb, R, (-.28, -.82, top+.07), (.24, .15, .13), Matrix.Rotation(math.radians(58), 4, 'Z'), bev=.03)
    db_log(mb, R, (-.24, -.87, top+.05), (-.04, -1.12, top+.03), .028, .034, col=DB_WOOD2, seg=1)
    # spago, anello, spezzone di cima
    db_flat_coil(mb, R, -.62, -.74, top-.008, .085, .009); db_ring(mb, (-.68, -1.02, top+.012), .05, .012, DB_BRASS)
    db_rope(mb, [Vector(p) for p in ((-.55, -1.33, .62), (-.55, -1.31, top-.01), (-.48, -1.15, top+.012), (-.36, -1.07, top+.012), (-.2, -.99, top+.012))], .016)
    # estremita' sinistra: rotolone, rocchetti, forbicine
    db_roll(mb, R, (-1.95, -.78, H+.19), (-1.18, -.64, H+.19), .13, DB_ROLL, ties=(.55,))
    for x, y, r, h, th in ((-1.62, -1.08, .065, .15, DB_DARKW), (-1.47, -1.16, .055, .12, '#3F6E8E'), (-1.36, -.98, .062, .2, '#C7A86A'), (-1.21, -1.12, .05, .17, '#4A7E9A'), (-1.18, -.9, .058, .22, '#9A6A3E'), (-1.08, -1.04, .048, .11, '#B4503C'), (-1.52, -.93, .045, .13, DB_CANVAS)):
        db_spool(mb, R, x, y, H+.055, r, h, th)
    db_shears(mb, R, (-1.34, -1.2, top), 15, .24)
    # estremita' destra: cesoie grandi, scatolette, passacavi, ago lungo d'acciaio
    db_shears(mb, R, (.50, -1.14, H+.075), 205, .46)
    db_spool(mb, R, .62, -.82, H+.055, .055, .09, '#6A5A4A'); db_cyl(mb, (.48, -.76, H+.055), (.48, -.76, H+.19), .028, DB_WOOD2)
    db_ring(mb, (.66, -1.08, H+.075), .06, .02, '#6E6660'); db_box(mb, R, (.40, -.92, H+.08), (.14, .09, .05), DB_DARKW, 30)
    for k in range(3): db_ring(mb, (.35+.07*k, -1.22, H+.068), .026, .008, DB_BRASS2, n=L3(10, 7, 5))
    db_cyl(mb, (.45, -1.0, H+.07), (-.50, -.56, 1.95), .016, DB_STEEL, r1=.008, n=6); db_ring(mb, (.47, -1.01, H+.075), .035, .01, DB_STEEL, (.5, .2, 1))
    for k in range(L3(3, 1, 0)): db_ring(mb, (X1-.14, YF+.1, H-.2-.04*k), .085, .016, DB_ROPE, n=L3(8, 7, 5))
    db_rope(mb, [Vector(p) for p in ((X1-.1, YF+.04, H+.02), (X1-.02, YF-.04, H-.08), (X1-.05, YF-.02, .42), (X1-.16, YF+.02, .2))], .016)
    db_coil(mb, R, (X0+.12, YF-.02, .74), .08, .24, 3, .018)
    # davanti: botte coi rotoli, sgabello, ritagli, cesto dei rocchetti, cassa, cima a terra
    db_barrel(mb, R, -2.22, -1.22, .29, .74)
    db_roll(mb, R, (-2.24, -1.22, .42), (-2.40, -1.14, 1.34), .085, DB_ROLL, flap=True); db_roll(mb, R, (-2.14, -1.24, .42), (-2.02, -1.28, 1.14), .07, DB_CANVAS)
    db_stool(mb, R, -1.68, -1.66, .46, .18)
    for i in range(L3(13, 7, 4)):                                                                     # ritagli di tela a terra
        x, y = -.62+R.gauss(0, .24), -1.72+R.gauss(0, .14); n = R.randint(5, 6); r = R.uniform(.1, .22); ph = R.uniform(0, 6)
        P_ = [(x, y, .066+.004*i)]+[(x+math.cos(ph+2*math.pi*k/n)*r*R.uniform(.45, 1.2), y+math.sin(ph+2*math.pi*k/n)*r*R.uniform(.35, .9), .04+.004*i+R.uniform(0, .025)) for k in range(n)]
        for k in range(n): db_poly(mb, [P_[0], P_[1+k], P_[1+(k+1) % n]], (DB_CANVAS, DB_CANVAS2, '#F0E2C0')[i % 3], (0, 0, 1), R.uniform(.82, 1.08))
    db_basket(mb, R, .42, -1.80, .02, .28, .24)
    for i in range(L3(13, 7, 4)):
        a = i*2.4; d = .05+.16*((i*7) % 5)/5; x, y = .42+math.cos(a)*d, -1.80+math.sin(a)*d; th = ('#4A7E9A', '#8AA6B4', '#B4503C', '#C7A86A', DB_DARKW)[i % 5]
        lx, ly, h = R.uniform(-.07, .07), R.uniform(-.07, .07), R.uniform(.13, .24)
        db_cyl(mb, (x, y, .17), (x+lx, y+ly, .17+h), .038, th, n=L3(8, 6, 4)); db_cyl(mb, (x+lx, y+ly, .17+h), (x+lx*1.25, y+ly*1.25, .20+h), .048, DB_WOOD2, n=L3(8, 6, 4))
    db_crate(mb, R, 1.02, -1.38, .02, .56, .46, .36, -12)
    db_flat_coil(mb, R, 1.92, -1.45, .03, .23, .022); db_flat_coil(mb, R, 1.55, -.78, .03, .09, .016)
    boxes = [((-2.35, BY-.05, 0), (2.35, BY+.15, 2.45)), ((2.14, 0, 0), (2.44, BY, 2.2)), ((2.16, -.04, 0), (2.38, .18, 3.0)), ((-2.38, -.26, 0), (-2.18, -.05, 2.6)),
             ((X0-.05, YF, 0), (X1, YB, .95)), ((-2.52, -1.52, 0), (-1.93, -.92, .75)), ((-.42, 1.05, 0), (1.15, BY, 1.6)), ((.74, -1.62, 0), (1.32, -1.14, .42))]
    return mb, boxes

# ====================================================================================================== carte e strumenti
def db_block(mb, R, c, size, col):
    """Concio bombato: fianchi e due facce con lo smusso (28 triangoli)."""
    h = [q/2 for q in size]; b = min(.04, h[2]*.35); c = Vector(c); cell = R.choice(S_PAINT); ou, ov = R.uniform(.15, .4), R.uniform(.15, .4)
    ring = lambda y, k: [c+Vector((sx*(h[0]-k)+R.uniform(-.012, .012), y, sz*(h[2]-k)+R.uniform(-.012, .012))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    L_ = [ring(-h[1], b), ring(-h[1]+b, 0), ring(h[1]-b, 0), ring(h[1], b)]; vs, fs, us, cs = [], [], [], []
    def face(q, sh):
        n = len(vs); vs.extend(q); fs.append((n, n+1, n+2, n+3)); us.extend(uv(cell, ou+(v.x-c.x+v.y-c.y)*.55+.2, ov+(v.z-c.z)*.55+.2) for v in q); cs.extend([sh]*4)
    face(L_[0], .98); face(L_[3][::-1], .9)
    for a, bb in zip(L_, L_[1:]):
        for i, sh in zip(range(4), (.74, .9, 1.1, .85)):
            j = (i+1) % 4; face([a[i], bb[i], bb[j], a[j]], sh)
    o_ = getattr(mb, 't', None); mb.t = hx(col); mb.add(vs, fs, us, cs, smooth=False); mb.t = o_

def db_masonry(mb, R, a, b, z0, z1, th, row=.22, col=DB_STONE, ragged=False):
    """Muro di conci squadrati fra a e b (in pianta), spesso th, con malta scura all'interno."""
    ax, ay = a; bx, by = b; L = math.hypot(bx-ax, by-ay); rz = math.degrees(math.atan2(by-ay, bx-ax))
    with put(mb, ax, ay, 0, rz):
        db_cube(mb, (L/2, 0, (z0+z1)/2), (L-.06, th-.07, z1-z0-.04), '#A8957C', sh=.85)
        rows = max(1, round((z1-z0)/row)); h = (z1-z0)/rows
        for j in range(rows):
            x = 0.; first = True
            while x < L-.02:
                w = R.uniform(.5, .76)*(.55 if first and j % 2 else 1)*(1 if C.lod < 2 else 2); w = L-x if L-x-w < .18 else w; first = False
                db_block(mb, R, (x+w/2+(R.uniform(-.03, .03) if ragged else 0), 0, z0+h*(j+.5)), (w-.014, th*R.uniform(.96, 1.06), h-.012), R.choice((col, '#A79A8A', '#C0B09A', '#9C9490', '#B8A488')))
                x += w

def db_wall_lantern(mb, R, x, y, z, rz=0):
    """Lanterna d'ottone su braccio a muro (il muro sta a +Y locale)."""
    with put(mb, x, y, z, rz):
        db_box(mb, R, (0, .15, .22), (.09, .03, .26), DB_BRASS, long=2)
        db_rope(mb, [Vector((0, .14, .30)), Vector((0, .03, .36)), Vector((0, -.02, .33))], .014, '#8A6428')
        db_lamp(mb, R, 0, -.02, -.10, 1.05)

def db_books(mb, R, x, y, z, n, w=.27, d=.19):
    for i in range(n):
        h = R.uniform(.045, .065); rz = R.uniform(-12, 12); dx = R.uniform(-.02, .02); c = R.choice(('#8E3E34', '#6E4A32', '#3F5E62', '#A8683C', '#5A3A4A', '#7A6A3A'))
        with put(mb, x+dx, y, z, rz):
            if C.lod == 2: db_cube(mb, (0, 0, h/2), (w, d, h), c)
            else:
                db_cube(mb, (0, 0, .007), (w, d, .012), c); db_cube(mb, (0, 0, h-.007), (w, d, .012), c); db_cube(mb, (-w/2+.01, 0, h/2), (.02, d, h-.026), c)
                db_cube(mb, (.006, 0, h/2), (w-.03, d-.025, h-.026), '#E6D4A8')
        z += h
    return z

def db_chart(mb, R, x, y, z, rz=0, l=.36, r=.04, tie=DB_CORAL, tilt=None):
    """Carta arrotolata; per default coricata lungo X locale."""
    with put(mb, x, y, z, rz):
        db_roll(mb, R, (-l/2, 0, 0), (l/2, 0, 0), r, DB_PAPER, ties=(.62,) if tie else (), tie=tie or DB_ROPE, flap=False)

def db_globe(mb, R, x, y, z):
    with put(mb, x, y, z):
        with tint(mb, DB_BRASS): lathe(mb, [(0, 0, .6), (.14, 0, .7), (.15, .025, 1.15), (.08, .05, .8), (.03, .07, 1.), (.022, .14, .9), (.045, .155, 1.1), (.02, .17, .9)], PLASTER, n=L3(10, 8, 6))
        c = Vector((0, 0, .39)); db_ball(mb, c, .17, '#2F6474', n=L3(14, 10, 7), m=L3(9, 7, 5))
        if C.lod < 2:                                                                                 # terre emerse e meridiani dorati
            for _ in range(7):
                th0, ph0 = R.uniform(0, 6.28), R.uniform(.6, 2.5); pts = []
                for i in range(7):
                    a = 2*math.pi*i/7; rr = R.uniform(.16, .42); ph = ph0+math.sin(a)*rr; th = th0+math.cos(a)*rr/max(.4, math.sin(ph0))
                    pts.append(c+Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph)))*.1735)
                db_poly(mb, pts, '#A8A05C', (pts[0]+pts[3])/2-c)
            db_ring(mb, c, .174, .004, DB_BRASS2); db_ring(mb, c, .174, .004, DB_BRASS2, (1, 0, 0))
        db_ring(mb, c, .205, .014, DB_BRASS, (.35, 1, 0), n=L3(14, 10, 8)); db_ring(mb, c, .222, .016, DB_BRASS2, (.18, .06, 1), n=L3(14, 10, 8))
        db_cyl(mb, c+Vector((0, 0, -.23)), c+Vector((0, 0, .235)), .008, DB_BRASS, n=6); db_ball(mb, c+Vector((0, 0, .245)), .024, DB_BRASS2, n=8, m=5)

def db_armillary(mb, R, x, y, z):
    with put(mb, x, y, z):
        with tint(mb, DB_BRASS): lathe(mb, [(0, 0, .6), (.13, 0, .7), (.14, .022, 1.15), (.06, .045, .8), (.02, .06, 1.), (.017, .14, .9), (.035, .155, 1.1), (.015, .17, .9)], PLASTER, n=L3(8, 7, 5))
        c = Vector((0, 0, .36))
        for n_, r in (((0, 0, 1), .175), ((0, 1, .12), .185), ((1, 0, .25), .165), ((.5, -.5, .7), .145)): db_ring(mb, c, r, .011, DB_BRASS if r > .17 else DB_BRASS2, n_, n=L3(14, 10, 8))
        db_cyl(mb, c+Vector((-.09, 0, -.2)), c+Vector((.09, 0, .2)), .007, DB_BRASS2, n=6); db_ball(mb, c, .045, DB_BRASS, n=10, m=6)
        db_ball(mb, c+Vector((.093, 0, .207)), .018, DB_BRASS2, n=8, m=4)

def db_telescope(mb, R, x, y, z, rz=0):
    """Cannocchiale d'ottone a tre sezioni su treppiede, puntato in alto a sinistra."""
    with put(mb, x, y, z, rz):
        piv = Vector((0, 0, .27))
        for a in (.5, 2.6, 4.7): db_cyl(mb, (math.cos(a)*.14, math.sin(a)*.11, 0), piv, .016, DB_BRASS, r1=.012, n=6)
        db_cyl(mb, (0, 0, .2), (0, 0, .33), .022, DB_BRASS2); db_ball(mb, piv+Vector((0, 0, .06)), .034, DB_BRASS, n=8, m=5)
        d = Vector((-.86, -.12, .50)).normalized(); o = piv+Vector((0, 0, .09))
        for t0, t1, r in ((-.24, .02, .033), (.02, .22, .045), (.22, .42, .057)):
            db_cyl(mb, o+d*t0, o+d*t1, r, DB_BRASS); db_ring(mb, o+d*t1, r+.004, .009, DB_BRASS2, d, n=L3(8, 7, 5))
        db_cyl(mb, o+d*.421, o+d*.425, .048, '#6E9AA8', n=L3(10, 7, 5)); db_cyl(mb, o-d*.30, o-d*.24, .022, '#3C3430')

def db_clock(mb, R, x, y, z, rz=0):
    """Orologio d'ottone da banco: cassa su piedini, arco in cima, due quadranti, grata, pomelli."""
    with put(mb, x, y, z, rz):
        for sx in (-1, 1):
            for sy in (-1, 1): db_ball(mb, (sx*.17, sy*.09, .03), .034, DB_BRASS, n=8, m=5)
        db_box(mb, R, (0, 0, .085), (.46, .26, .05), DB_BRASS)
        db_box(mb, R, (0, 0, .50), (.38, .2, .80), '#A8702C', long=2)
        for sx in (-1, 1): db_cyl(mb, (sx*.185, -.095, .11), (sx*.185, -.095, .9), .022, DB_BRASS2); db_ball(mb, (sx*.185, -.095, .93), .034, DB_BRASS, n=8, m=5)
        db_cyl(mb, (0, -.101, .90), (0, .10, .90), .19, DB_BRASS, n=L3(10, 8, 6))
        db_cyl(mb, (0, -.02, 1.08), (0, .02, 1.08), .05, DB_BRASS, n=10); db_ball(mb, (0, 0, 1.11), .045, DB_BRASS2, n=10, m=6); db_ring(mb, (0, 0, 1.18), .034, .01, DB_BRASS, (0, 1, 0), n=10)
        for zc, r, h_, m_ in ((.79, .135, 60, 160), (.30, .10, 200, 20)):
            db_cyl(mb, (0, -.101, zc), (0, -.114, zc), r, '#F2E8CC', n=L3(10, 8, 6), sh=(1.15, 1.15)); db_ring(mb, (0, -.114, zc), r+.006, .016, DB_BRASS2, (0, 1, 0), n=L3(22, 12, 8))
            if C.lod < 2:
                for i in range(L3(8, 4, 4)):
                    a = i*math.pi/L3(4, 2, 2); db_line(mb, [(math.sin(a)*r*.72, -.1155, zc+math.cos(a)*r*.72), (math.sin(a)*r*.9, -.1155, zc+math.cos(a)*r*.9)], .008, '#3C3028', (0, -1, 0))
            for ang, l, w in ((h_, r*.5, .016), (m_, r*.75, .010)):
                a = math.radians(ang); db_line(mb, [(0, -.117, zc), (math.sin(a)*l, -.117, zc+math.cos(a)*l)], w, '#2E2420', (0, -1, 0))
            db_ball(mb, (0, -.12, zc), .012, DB_BRASS, n=6, m=4)
        db_box(mb, R, (0, -.11, .535), (.27, .022, .15), '#7A5224')
        for i in range(L3(7, 4, 3)): db_cyl(mb, (lerp(-.11, .11, i/(L3(7, 4, 3)-1)), -.125, .475), (lerp(-.11, .11, i/(L3(7, 4, 3)-1)), -.125, .60), .012, DB_BRASS2, n=6)
        for z_ in (.445, .63): db_box(mb, R, (0, -.11, z_), (.34, .03, .03), DB_BRASS)
        for sx in (-1, 1): db_cyl(mb, (sx*.19, 0, .46), (sx*.245, 0, .46), .045, DB_BRASS, n=10); db_cyl(mb, (sx*.245, 0, .46), (sx*.27, 0, .46), .025, DB_BRASS2, n=8)

def db_wall_map(mb, R, cx, y, cz, w, h):
    """Carta nautica appesa: pergamena dai bordi irregolari, mare verde acqua, coste, rotte e rosa dei venti."""
    n = 6; edge = []
    for (ax, az), (bx, bz) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1))):
        edge += [(cx+lerp(ax, bx, i/n)*w/2+R.uniform(-.015, .015), y, cz+lerp(az, bz, i/n)*h/2+R.uniform(-.015, .015)) for i in range(n)]
    db_poly(mb, edge, '#CDB88A', (0, -1, 0), .98)
    db_poly(mb, [(cx+(p[0]-cx)*.88, y-.004, cz+(p[2]-cz)*.86) for p in edge], '#A9BFA8', (0, -1, 0))
    for ox, oz, rx, rz in ((-.22, .10, .20, .17), (.14, -.08, .17, .21), (.28, .20, .11, .09), (-.24, -.22, .09, .07), (.02, .22, .06, .05)):
        k = 11; pts = [(cx+ox*w+math.cos(2*math.pi*i/k)*rx*w*R.uniform(.55, 1.2), y-.008, cz+oz*h+math.sin(2*math.pi*i/k)*rz*h*R.uniform(.55, 1.2)) for i in range(k)]
        db_poly(mb, pts, '#D9C48C', (0, -1, 0), .95)
        if C.lod < 2: db_line(mb, [(p[0], y-.011, p[2]) for p in pts+pts[:1]], .009, DB_INK, (0, -1, 0))
    if C.lod == 0:
        for i in range(3): db_line(mb, [(cx+w*(-.42+.14*k+.03*math.sin(k*2+i)), y-.012, cz+h*(-.3+.25*i+.07*math.sin(k+i*2))) for k in range(7)], .006, '#9A4A34', (0, -1, 0))
        for i in range(8):
            a = i*math.pi/4; l = .085 if i % 2 == 0 else .045; db_line(mb, [(cx-w*.26, y-.014, cz-h*.04), (cx-w*.26+math.cos(a)*l, y-.014, cz-h*.04+math.sin(a)*l)], .012, DB_INK, (0, -1, 0))
    for sx in (-1, 1):
        for sz in (-1, 1): db_ball(mb, (cx+sx*w*.46, y-.018, cz+sz*h*.45), .022, DB_BRASS, n=6, m=4)

def db_chain(mb, a, b, col='#B08636'):
    a, b = Vector(a), Vector(b); k = max(2, int((b-a).length/.055))
    for i in range(L3(k, k//2, 2)):
        p = a.lerp(b, (i+.5)/L3(k, k//2, 2)); db_ring(mb, p, .03 if C.lod == 0 else .045, .008, col, (1, 0, 0) if i % 2 else (0, 1, 0), n=L3(6, 5, 4))

def db_ivy(mb, R, pts, k, s=.11, spread=.09):
    """Tralcio d'edera lungo una spezzata."""
    P_ = [Vector(p) for p in pts]
    for a, b in zip(P_, P_[1:]):
        db_log(mb, R, a, b, .013, .010, col='#5A6A34', seg=1, ends=(0, 0))
        for i in range(L3(k, max(1, k//2), 1)):
            p = a.lerp(b, (i+R.random())/L3(k, max(1, k//2), 1))+Vector((R.gauss(0, spread), R.gauss(0, spread*.5), R.gauss(0, spread)))
            ivy_leaf(mb, R, p, (R.gauss(0, .35), -1, R.gauss(.35, .3)), s*R.uniform(.75, 1.25), R.choice(IVY[:5]), back=True)

def db_coast_shop_charts(_R):
    """Bottega di carte e strumenti: banco d'angolo su zoccolo di pietra, capriata a vista, tetto d'ardesia ricurvo col profilo corallo e abbaino. 5,5 x 4 m, alta 3,9."""
    R = random.Random(6379); mb = MB()
    db_ground(mb, R, -2.95, 2.9, -2.55, 2.1)
    BY = 1.45
    db_wall(mb, R, (-2.05, BY), (2.05, BY), 2.62, DB_PINK, posts=(.06, 1.78, 3.06), rails=(2.30,))
    for x in (-1.0, 0., 1.0): db_beam(mb, R, (x, BY+.15, 0), (x, BY+.15, 2.45), .12, .08)
    for z in (.12, 1.3): db_beam(mb, R, (-2.0, BY+.155, z), (2.0, BY+.155, z), .12, .12)
    db_masonry(mb, R, (-2.17, -.95), (-2.17, BY+.2), -.05, 2.38, .34, .34, ragged=True)                 # fianco sinistro di pietra
    db_masonry(mb, R, (-2.33, -.95), (-1.88, -.95), -.05, 2.38, .34, .34, ragged=True)
    db_masonry(mb, R, (2.0, BY-.02), (2.45, BY-.02), -.05, 2.42, .42, .34, ragged=True)               # pilastro di destra
    db_masonry(mb, R, (2.22, .55), (2.22, BY+.2), -.05, .9, .34, .3)
    # zoccolo del banco: fronte e fianco destro
    db_masonry(mb, R, (-1.78, -1.12), (1.98, -1.12), -.05, .86, .34, .3)
    db_masonry(mb, R, (1.82, -.94), (1.82, .98), -.05, .86, .32, .3)
    for x in (-1.78, -.6, .7):                                                                        # mensole di legno sotto il piano
        db_beam(mb, R, (x, -1.31, .50), (x, -1.43, .86), .09, .09, DB_WOOD); db_beam(mb, R, (x, -1.32, .40), (x, -1.32, .88), .08, .11, DB_WOOD)
    db_beam(mb, R, (2.0, -.2, .50), (2.14, -.2, .86), .09, .09); db_beam(mb, R, (2.0, -.2, .40), (2.0, -.2, .88), .11, .08)
    for i in range(2):
        db_box(mb, R, (.12, -1.30+.29*i, .915), (4.02, .28, .09), DB_WOOD2 if i == 0 else '#A8744A', bev=.02)
        db_box(mb, R, (1.72+.29*i, .28, .912), (.28, 2.02, .09), DB_WOOD2 if i else '#A8744A', long=1, bev=.02)
    top = .962
    # montanti e capriata del davanti
    for x, y in ((-1.83, -.98), (1.98, -1.02)):
        db_beam(mb, R, (x, y, .9 if x > 0 else -.05), (x, y, 2.45), .17, .17, DB_WOOD)
        for sg in (-1, 1):
            if x+sg*.5 > -1.9 and x+sg*.5 < 2.05: db_beam(mb, R, (x+sg*.05, y, 1.82), (x+sg*.52, y, 2.32), .10, .11)
    db_beam(mb, R, (1.98, 1.25, .9), (1.98, 1.25, 2.45), .15, .15); db_beam(mb, R, (1.98, .72, 2.32), (1.98, 1.2, 1.85), .09, .10); db_beam(mb, R, (1.98, -.52, 2.32), (1.98, -.98, 1.85), .09, .10)
    xr, zr = -.4, 3.58
    for y in (-1.06, BY+.02):
        db_beam(mb, R, (-2.35, y, 2.40), (2.25, y, 2.40), .18, .17, DB_WOOD)
        db_beam(mb, R, (xr, y, 2.45), (xr, y, zr-.12), .14, .14)
        db_beam(mb, R, (-2.0, y, 2.46), (xr-.06, y, zr-.16), .12, .12); db_beam(mb, R, (1.9, y, 2.44), (xr+.06, y, zr-.16), .12, .12)
        for sg, dx in ((-1, .78), (1, .92)): db_beam(mb, R, (xr+sg*.06, y, 2.52), (xr+sg*dx, y, 3.02), .09, .10); db_beam(mb, R, (xr+sg*dx, y, 2.46), (xr+sg*dx, y, 3.02), .08, .09)
    db_beam(mb, R, (1.98, -1.02, 2.38), (1.98, BY, 2.38), .16, .15); db_beam(mb, R, (-1.95, -1.02, 2.38), (-1.95, BY, 2.38), .16, .15)
    with tint(mb, DB_PINK): quad(mb, [(-2.0, BY+.08, 2.45), (1.9, BY+.08, 2.45), (xr, BY+.08, zr-.12)], PLASTER, .85, [(0, 0), (1, 0), (.4, .6)])
    with tint(mb, DB_PINK): quad(mb, [(1.9, BY+.14, 2.45), (-2.0, BY+.14, 2.45), (xr, BY+.14, zr-.12)], PLASTER, .85, [(0, 0), (1, 0), (.6, .6)])
    # tetto: due falde concave con le punte rialzate
    Y0, Y1 = -1.62, 1.92
    def slope(sg):
        xe, ze = (-2.78, 2.42) if sg < 0 else (2.82, 2.38)
        return lambda u, v: Vector((lerp(xe, xr, v), lerp(Y0, Y1, u), lerp(ze, zr, v**1.45 if v > 0 else 0)+.14*abs(2*u-1)**3*(1-.3*v)+.05*(1-v)**4))
    for sg in (-1, 1):
        f = slope(sg)
        roof_face(mb, R, f, 'slate', DB_SLATE, su=.42, sv=.33, T=.085, curved=2)
        n = L3(7, 5, 3)
        for u, dy in ((0, -.02), (1, .02)):                                                           # tavole di bordo corallo sui timpani
            P_ = [f(u, i/n)+Vector((0, dy, .055)) for i in range(n+1)]
            db_sweep(mb, R, P_, .17, .13, DB_CORAL)
            d = (P_[0]-P_[1]).normalized(); db_beam(mb, R, P_[0]-d*.04, P_[0]+d*.20+Vector((0, 0, .07)), .18, .12, '#CB7448')
        P_ = [f(i/n, 0)+Vector((0, 0, .02)) for i in range(n+1)]
        db_sweep(mb, R, P_, .13, .11, DB_CORAL)
        for i in range(L3(5, 4, 0)):                                                                   # teste dei travetti sotto la gronda
            p = f((i+.5)/7, 0); db_beam(mb, R, p+Vector((-sg*.34, 0, -.11)), p+Vector((sg*.04, 0, -.13)), .09, .09, DB_WOOD)
    n = L3(8, 5, 3)
    P_ = [Vector((xr, lerp(Y0-.06, Y1+.06, i/n), zr+.11+.17*abs(2*i/n-1)**3)) for i in range(n+1)]
    db_sweep(mb, R, P_, .21, .16, DB_CORAL)
    for e, d in ((P_[0], -1), (P_[-1], 1)): db_beam(mb, R, e, e+Vector((0, d*.2, .1)), .24, .17, '#CB7448')
    # abbaino basso sulla falda destra: pareti rosa col telaio e un suo tettuccio
    fr = slope(1); vz = lambda x: fr(.5, (2.82-x)/(2.82-xr)).z
    dy0, dy1, dxf, dxb = -.45, 1.15, 1.55, .35
    zf, zt = vz(dxf)-.05, vz(dxf)+.44
    with tint(mb, DB_PINK):
        quad(mb, [(dxf, dy0, zf), (dxf, dy1, zf), (dxf, dy1, zt), (dxf, dy0, zt)], PLASTER, .95)
        for y, o in ((dy0, 1), (dy1, -1)):
            q = [(dxf, y, zf), (dxf, y, zt), (dxb, y, vz(dxb)+.12), (dxb, y, vz(dxb)-.05), (dxf-.6, y, vz(dxf-.6)-.05)]
            quad(mb, q if o > 0 else q[::-1], PLASTER, .85, [(0, 0), (0, .5), (1, .5), (1, 0), (.5, 0)])
    for y in (dy0, dy0+.5, dy1-.5, dy1): db_beam(mb, R, (dxf+.02, y, zf), (dxf+.02, y, zt), .09, .09, DB_WOOD)
    db_beam(mb, R, (dxf+.03, dy0-.12, zf+.04), (dxf+.03, dy1+.12, zf+.04), .12, .11, DB_CORAL); db_beam(mb, R, (dxf+.03, dy0-.1, zt), (dxf+.03, dy1+.1, zt), .11, .1, DB_WOOD)
    g = lambda u, v: Vector((lerp(dxf+.42, dxb-.3, v), lerp(dy0-.24, dy1+.24, u), lerp(zt+.02, vz(dxb-.3)+.13, v**1.3)+.09*abs(2*u-1)**3*(1-v)))
    roof_face(mb, R, g, 'slate', DB_SLATE, su=.3, sv=.26, T=.07)
    for u in (0, 1):
        P_ = [g(u, i/4)+Vector((0, 0, .05)) for i in range(5)]
        db_sweep(mb, R, P_, .13, .11, DB_CORAL)
    P_ = [g(i/4, 0)+Vector((0, 0, .02)) for i in range(5)]
    db_sweep(mb, R, P_, .11, .10, DB_CORAL)
    # porta in fondo a sinistra, scaffali al centro, carta al muro a destra
    db_door(mb, R, -1.33, BY-.02, .92, 2.2, arch=True)
    for x in (-.65, .28, 1.02): db_beam(mb, R, (x, 1.24, 0), (x, 1.24, 2.34), .08, .1, DB_WOOD)
    for x0, x1, zs in ((-.65, .28, (.5, .92, 1.36, 1.82, 2.26)), (.28, 1.02, (.55, 1.08, 1.50))):
        for z in zs: db_box(mb, R, ((x0+x1)/2, 1.29, z), (x1-x0, .34, .045), DB_WOOD)
    db_box(mb, R, (-.18, 1.43, 1.2), (.92, .02, 2.3), DB_DARKW)
    for i in range(L3(6, 4, 3)):                                                                      # carte in piedi
        x = -.22+i*.085; db_roll(mb, R, (x, 1.24, 1.40), (x+R.uniform(-.04, .04), 1.34, 1.40+R.uniform(.30, .40)), .038, DB_PAPER, flap=False, ties=(.3,) if i % 2 else (), tie=DB_CORAL)
    for i in range(L3(5, 4, 3)):
        x = .46+i*.11; db_roll(mb, R, (x, 1.22, 1.53), (x+(i-2)*.035, 1.34, 1.53+R.uniform(.42, .54)), .045, DB_PAPER, flap=False, ties=(.28,) if i % 2 == 0 else ())
    db_books(mb, R, -.45, 1.22, 1.385, 4, .2); db_books(mb, R, -.33, 1.22, .945, 5, .3); db_books(mb, R, .62, 1.2, 1.10, 5, .36, .22); db_books(mb, R, .58, 1.2, .58, 6, .38, .22)
    for x, z, r, c in ((-.45, 1.845, .085, '#3F6E72'), (-.10, 1.845, .105, DB_BRASS), (.14, 1.845, .07, '#7A5A3A'), (.03, .945, .075, '#9CB0A8'), (.16, .945, .05, DB_BRASS), (-.45, .525, .09, '#6E4A32'), (-.2, .525, .07, DB_CORAL), (.06, .525, .08, '#3F5E62')):
        with put(mb, x, 1.24, z):
            with tint(mb, c): lathe(mb, rounded([(r*.6, 0, .6), (r, r*.8, 1.), (r*.55, r*1.55, 1.1), (r*.3, r*1.75, .9), (r*.36, r*2.05, 1.), (0, r*2.07, .8)], 2), PLASTER, n=L3(10, 7, 5))
    db_barrel(mb, R, -.50, 1.27, .11, .26) if C.lod < 2 else None
    with put(mb, 0, 0, 0): pass
    for x, z, r in ((-.3, 1.95, .12),):
        db_ball(mb, (x, 1.24, z), r, DB_BRASS, sq=.85); db_ring(mb, (x, 1.24, z+r*.95), .05, .012, DB_BRASS2, (0, 1, 0))
    db_wall_map(mb, R, 1.55, BY-.135, 1.62, .92, .82)
    db_box(mb, R, (1.55, BY-.11, 2.07), (1.02, .05, .06), DB_WOOD)
    # appesi alla catena: astrolabio e peso d'ottone
    db_chain(mb, (-.18, -1.14, 2.34), (-.18, -1.14, 1.98))
    c = Vector((-.18, -1.14, 1.77))
    db_cyl(mb, c+Vector((0, -.012, 0)), c+Vector((0, .012, 0)), .17, '#3C5A5E', n=L3(14, 10, 8), sh=(1., 1.))
    for r, t, col in ((.18, .022, DB_BRASS), (.115, .009, DB_BRASS2), (.055, .008, DB_BRASS2)): db_ring(mb, c+Vector((0, -.016, 0)), r, t, col, (0, 1, 0), n=L3(14, 10, 8))
    for a in (0, 60, 120): a = math.radians(a); db_line(mb, [c+Vector((-math.cos(a)*.17, -.019, -math.sin(a)*.17)), c+Vector((math.cos(a)*.17, -.019, math.sin(a)*.17))], .012, DB_BRASS2, (0, -1, 0))
    db_ball(mb, c+Vector((0, -.022, 0)), .024, DB_BRASS2, n=8, m=4); db_cyl(mb, c+Vector((0, 0, -.19)), c+Vector((0, 0, -.27)), .035, DB_BRASS, r1=.012)
    db_chain(mb, (.62, -1.14, 2.34), (.62, -1.14, 1.82)); db_ball(mb, (.62, -1.14, 1.73), .085, DB_BRASS); db_ring(mb, (.62, -1.14, 1.73), .087, .007, DB_BRASS2); db_cyl(mb, (.62, -1.14, 1.65), (.62, -1.14, 1.58), .022, DB_BRASS, r1=.006)
    # sul banco: vassoio di carte con la pergamena, globo, carta srotolata, armillare, cannocchiale, cupola, lanterna, orologio
    with put(mb, -1.45, -1.10, top, 6):
        db_box(mb, R, (0, 0, .02), (.62, .34, .03), DB_WOOD)
        for sg in (-1, 1): db_box(mb, R, (0, sg*.17, .065), (.64, .03, .09), DB_WOOD2); db_box(mb, R, (sg*.31, 0, .065), (.03, .34, .09), DB_WOOD2, long=1)
        for i, (x, lean, h) in enumerate(((-.23, -.14, .40), (-.13, -.05, .50), (-.02, .02, .58), (.09, .05, .46), (.22, .1, .34), (-.19, -.02, .33))):
            db_roll(mb, R, (x, .06+.04*(i % 2), .05), (x+lean, .12+.03*(i % 3), .05+h), .042, DB_PAPER, flap=False, ties=(.25,) if i % 3 == 0 else (), tie=DB_CORAL)
        sh = [(-.12, -.05, .08), (.17, -.07, .08), (.15, .045, .46), (-.15, .06, .44)]
        db_poly(mb, sh, '#F1E2B8', (0, -1, .3)); db_poly(mb, [(a, b+.006, c_) for a, b, c_ in sh], '#D8C494', (0, 1, -.3))
        if C.lod == 0:
            for i in range(7): t = .16+i*.1; db_line(mb, [(lerp(-.09, -.11, t)+.0, lerp(-.053, .05, t)-.003, lerp(.09, .43, t)), (lerp(.13, .11, t)-R.uniform(0, .06), lerp(-.072, .035, t)-.003, lerp(.09, .44, t))], .008, DB_INK, (0, -1, .3))
    db_globe(mb, R, -.78, -.98, top)
    sheet_ = [(-.55, -1.40, top+.008), (.52, -1.38, top+.008), (.55, -.90, top+.008), (-.50, -.88, top+.008)]
    db_poly(mb, sheet_, '#EFDFB2', (0, 0, 1))
    for x, y in ((-.55, -1.14), (.55, -1.14)): db_chart(mb, R, x, y, top+.055, 88 if x < 0 else 94, .56, .05, None)
    if C.lod < 2:
        for ox, oy, rx, ry in ((-.22, -1.16, .14, .10), (.14, -1.08, .17, .09), (.28, -1.27, .09, .06), (-.02, -.99, .07, .04)):
            k = 10; pts = [(ox+math.cos(2*math.pi*i/k)*rx*R.uniform(.6, 1.2), oy+math.sin(2*math.pi*i/k)*ry*R.uniform(.6, 1.2), top+.012) for i in range(k)]
            db_poly(mb, pts, '#C3C49A', (0, 0, 1)); db_line(mb, [(a, b, top+.015) for a, b, _ in pts+pts[:1]], .007, DB_INK, (0, 0, 1))
        for i in range(2): db_line(mb, [(-.45+.15*k, -1.28+.2*i+.05*math.sin(k*1.7+i), top+.016) for k in range(7)], .005, '#9A4A34', (0, 0, 1))
    db_armillary(mb, R, .92, -1.18, top)
    db_telescope(mb, R, 1.55, -.72, top, 18)
    with put(mb, 1.72, -1.12, top):                                                                   # cupola d'ottone (sestante a calotta)
        with tint(mb, DB_BRASS): lathe(mb, [(0, 0, .6), (.13, 0, .75), (.14, .03, 1.15), (.10, .045, .8), (.11, .07, 1.), (.085, .13, 1.15), (.04, .165, 1.2), (0, .172, 1.2)], PLASTER, n=L3(10, 8, 6))
        db_cyl(mb, (0, 0, .17), (0, 0, .215), .016, DB_BRASS2); db_ring(mb, (0, 0, .235), .026, .008, DB_BRASS2, (0, 1, 0), n=10)
    db_lamp(mb, R, 1.82, -.35, top, 1.25)
    db_clock(mb, R, 1.80, .42, top, -32)
    db_books(mb, R, 1.78, .96, top, 3, .28); db_chart(mb, R, 1.70, .06, top+.045, 55, .34, .038)
    # lanterne, gancio e rete sul fianco sinistro
    db_wall_lantern(mb, R, -2.1, -1.30, 1.78, 0); db_wall_lantern(mb, R, -1.90, BY-.19, 1.52, 0)
    db_log(mb, R, (-2.6, -1.42, 2.40), (-2.6, -1.42, 2.18), .018, seg=1); db_ring(mb, (-2.6, -1.42, 2.14), .05, .016, DB_ROPE, (0, 1, 0)); db_ring(mb, (-2.6, -1.42, 2.04), .035, .016, DB_ROPE, (1, 0, 0))
    def bag(front_):
        def f(u, v):
            a = lerp(-1, 1, u); wid = .05+.34*math.sin(math.pi*min(1, v*.72+.02))**.9*(1-max(0, v-.8)*2.4)
            sagz = 2.0-v*1.12+(1-abs(a)**2)*-.10*v
            return Vector((-2.6+a*wid+.07*v*math.sin(v*3), -1.42+front_*(1-a*a)*.17*math.sin(math.pi*v*.85), sagz+.22*v*a*a))
        return f
    for fr_ in (-1, 1):
        f = bag(fr_); nu, nv = L3(8, 5, 3), L3(9, 6, 4); th = L3(.0085, .012, .02)
        for i in range(-nv, nu+1):                                                                     # maglie a losanga, blu in mezzo
            for sg in (1, -1):
                pts = [((i+k)/nu if sg > 0 else 1-(i+k)/nu, k/nv) for k in range(nv+1) if 0 <= i+k <= nu]
                for lo_, hi_, col in ((0, .39, DB_ROPE), (.39, .72, '#3E8CA8'), (.72, 1.01, DB_ROPE)):
                    run = [(u, v) for u, v in pts if lo_-.12 <= v <= hi_]
                    if len(run) > 1: db_strand(mb, [f(u, v) for u, v in run], th, col)
        for u in (0, 1): db_rope(mb, [f(u, k/8) for k in range(9)], .016)
        db_rope(mb, [f(k/6, 1) for k in range(7)], .02); db_rope(mb, [f(0, 0), Vector((-2.6, -1.42, 2.03))], .012); db_rope(mb, [f(1, 0), Vector((-2.6, -1.42, 2.03))], .012)
    # cassa di carte, sgabello, cesto
    db_crate(mb, R, -2.18, -1.80, .02, .62, .52, .42, 6, lid=False)
    for i, (dx, dy, lx, ly, h) in enumerate(((-.18, -.08, -.34, -.04, .42), (-.05, .06, -.18, .08, .56), (.08, -.05, -.02, -.02, .64), (.18, .08, .10, .08, .58), (.20, -.10, .24, -.06, .46), (-.14, .12, -.30, .14, .36), (.02, -.14, .06, -.14, .40))):
        db_roll(mb, R, (-2.18+dx*.6, -1.80+dy*.6, .22), (-2.18+dx+lx, -1.80+dy+ly, .46+h*.82), .052, DB_PAPER, flap=False, ties=(.55,) if i % 2 == 0 else (), tie=DB_CORAL)
    db_stool(mb, R, -.72, -1.92, .60, .19)
    db_basket(mb, R, .55, -2.02, .02, .30, .27)
    for i, (dx, dy, c) in enumerate(((-.09, -.02, DB_STEEL), (.08, .05, '#6E6660'), (.02, -.09, DB_BRASS), (-.02, .10, '#9CB0A8'))):
        db_ball(mb, (.55+dx, -2.02+dy, .25), .075, c, n=9, m=6, sq=.9)
        db_cyl(mb, (.55+dx, -2.02+dy, .30), (.55+dx+.02, -2.02+dy, .38), .022, c, r1=.008, n=6)
    # edera sul pilastro, sull'angolo del banco e due vasi
    db_ivy(mb, R, [(2.5, 1.12, 2.45), (2.42, 1.1, 1.95), (2.55, 1.14, 1.5), (2.38, 1.12, 1.05), (2.46, 1.1, .55)], 6, .15)
    db_ivy(mb, R, [(2.2, 1.18, 2.4), (2.12, 1.2, 1.9), (2.2, 1.2, 1.6)], 4, .12, .06)
    db_ivy(mb, R, [(1.05, -1.50, .96), (1.30, -1.48, .99), (1.52, -1.50, .82), (1.45, -1.40, .5), (1.62, -1.45, .22), (1.55, -1.52, .05)], 4, .13, .06)
    db_ivy(mb, R, [(1.30, -1.48, .98), (1.20, -1.46, .62), (1.34, -1.47, .38)], 4, .105, .05)
    for x, y, s in ((1.66, -1.66, .9), (2.52, .55, 1.3)):
        with put(mb, x, y, .02, 0, 0, 0, s), tint(mb, '#B4623C'): lathe(mb, [(.085, 0, .6), (.135, .06, .85), (.158, .13, 1.), (.105, .25, .85), (.128, .29, 1.1), (.09, .29, .5), (0, .24, .3)], PLASTER, n=L3(10, 7, 5))
        for i in range(L3(12, 7, 3)): ivy_leaf(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .05), .02+s*.34+R.uniform(0, .14)), (R.gauss(0, .5), -.6, R.uniform(.3, 1)), .085*s, R.choice(IVY[:4]))
    boxes = [((-2.05, BY-.06, 0), (2.05, BY+.16, 2.6)), ((-2.36, -1.12, 0), (-1.86, BY+.2, 2.4)), ((-1.86, -1.46, 0), (2.14, -.86, .98)),
             ((1.54, -.86, 0), (2.14, 1.25, .98)), ((1.98, 1.22, 0), (2.48, BY+.22, 2.42)), ((-2.52, -2.08, 0), (-1.86, -1.52, .44))]
    return mb, boxes

DETAIL["coast_shop_sails"] = db_coast_shop_sails
DETAIL["coast_shop_charts"] = db_coast_shop_charts
