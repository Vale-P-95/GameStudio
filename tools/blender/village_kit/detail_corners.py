# ---------- dettagli dei Narrows, tavola "3 angoli": vicolo del bucato (basso a sinistra) e cortile dell'argano (basso a destra)
# Quota 0 = terra, fronte verso -Y, metri veri (giocatore 1,7 m). Eseguito da build.py dopo tutti gli altri moduli.
DC_WOOD, DC_DARKW, DC_HONEY, DC_ROPE, DC_IRON = '#94603A', '#6E4930', '#B07C46', '#C79E5E', '#5C5654'
DC_PINK, DC_TEAL, DC_CREAM, DC_CORAL, DC_OCHRE, DC_NETB, DC_TERRA = '#E58C8C', '#2F8A86', '#E8DCBC', '#C65A48', '#B9823F', '#4E7F8C', '#B96842'
DC_PLINTH, DC_BLOCK = ('#76778C', '#686A82', '#85879A'), ('#4E5066', '#43455A', '#5A5C72')

def dc_tube(mb, pts, r, col=DC_ROPE, n=4, twist=.9):
    """Cordino leggero (reti, giri d'argano): pochi lati, creste chiare e scure alternate."""
    P_ = [Vector(p) for p in pts]; n = max(3, n-C.lod); vs, cs = [], []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d)
        for k in range(n): a = 2*math.pi*k/n+i*twist; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r); cs.append(.7 if (k+i) % 3 == 0 else 1.02)
    with tint(mb, col): mb.add(vs, [(i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n) for i in range(len(P_)-1) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)

def dc_fine(pts, k=4):
    """Spezzata infittita, per far vedere la torsione della cima."""
    P_ = [Vector(p) for p in pts]; return [a.lerp(b, i/k) for a, b in zip(P_, P_[1:]) for i in range(k)]+[P_[-1]]

def dc_wall(mb, R, w, h, z0, foot=.88, st=.45):
    """Intonaco leggermente mosso, senza scrostature (poche facce)."""
    nx, nz = max(1, round(w/(st*L3(1, 1.8, 3)))), max(1, round(h/(st*L3(1, 1.8, 3)))); sd = R.uniform(0, 50)
    sheet(mb, lambda u, v: Vector((w*u, -.022*n3((u*w+sd, 0, v*h), 1.3)*(1 if 0 < u < 1 and 0 < v < 1 else 0), z0+h*v)), nx, nz, PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.2)), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))

def dc_block(mb, R, c, size, col, rz=0, b=.028):
    """Concio di pietra squadrato con gli spigoli smussati e un poco irregolari."""
    h = [s/2 for s in size]; b = min(b, min(h)*.5); r = R.choice(STONES); t = R.uniform(.84, 1.04); u0, v0 = R.uniform(0, .4), R.uniform(0, .4); vs, idx = [], {}
    jit = {}
    for ax in range(3):
        for p in (-1, 1):
            for q in (-1, 1):
                for w in (-1, 1):
                    s = (p, q, w); v = [s[k]*(h[k]-(0 if k == ax else b)) for k in range(3)]
                    if s not in jit: jit[s] = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))*.012
                    idx[ax, s] = len(vs); vs.append(Vector(v)+jit[s])
    F = []
    for ax in range(3):
        a, d = [k for k in range(3) if k != ax]
        for sg in (-1, 1):
            f = []
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s = [0]*3; s[ax] = sg; s[a] = p; s[d] = q; f.append(idx[ax, tuple(s)])
            F.append(f)
    if C.lod < 2:
        for e in range(3):
            a, d = [k for k in range(3) if k != e]
            for p in (-1, 1):
                for q in (-1, 1):
                    k0, k1 = [0]*3, [0]*3; k0[a] = k1[a] = p; k0[d] = k1[d] = q; k0[e], k1[e] = -1, 1; k0, k1 = tuple(k0), tuple(k1)
                    F.append([idx[a, k0], idx[a, k1], idx[d, k1], idx[d, k0]])
        for p in (-1, 1):
            for q in (-1, 1):
                for w in (-1, 1): F.append([idx[k, (p, q, w)] for k in range(3)])
    out = []
    for f in F:
        P_ = [vs[i] for i in f]; n_ = (P_[1]-P_[0]).cross(P_[2]-P_[0]); out.append(tuple(f) if n_.dot(sum(P_, Vector())) > 0 else tuple(f[::-1]))
    us = [uv(r, u0+(v.x+v.y*.7)*.45+.3, v0+(v.z+v.y*.6)*.6+.3) for v in vs]; cs = [t*(.72 if v.z < -h[2]*.6 else 1.) for v in vs]
    with put(mb, c[0], c[1], c[2], rz), tint(mb, col): mb.add(vs, out, us, cs, smooth=False)

def dc_cloth(mb, f, col, nu, nv, u0=0., u1=1., v0=0., v1=1., off=0.):
    """Pezzo di telo a due facce su f(u, v) (v = 0 in alto): off stacca le bande ricamate davanti e dietro."""
    for sg, sh in ((-1, 1.), (1, .78)):
        g = lambda u, v: f(lerp(u0, u1, u), lerp(v0, v1, v))+Vector((0, sg*(off+.004), 0))
        vs = [g(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; m = nv+1
        F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)]
        us = [uv(PLASTER, tri_wave(lerp(u0, u1, i/nu)*1.3), tri_wave(lerp(v0, v1, j/nv)*1.6)) for i in range(nu+1) for j in range(nv+1)]
        cs = [sh*(.9+.12*math.sin(lerp(u0, u1, i/nu)*17+1)) for i in range(nu+1) for j in range(nv+1)]
        with tint(mb, col): mb.add(vs, [q[::-1] for q in F] if sg < 0 else F, us, cs, mat=3)

def dc_stitch(mb, f, pts, w, col, off=.012):
    """Ricamo piatto lungo una curva in (u, v), sulle due facce del telo."""
    for sg in (-1, 1):
        P_ = [f(u, v)+Vector((0, sg*off, 0)) for u, v in pts]; vs = []
        for i, p in enumerate(P_):
            d = P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]; s_ = Vector((-d.z, 0, d.x)).normalized()*w/2; vs += [p-s_, p+s_]
        F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(P_)-1)]
        with tint(mb, col): mb.add(vs, F+[q[::-1] for q in F], [uv(PLASTER, .4, .4)]*len(vs), [1.]*len(vs), mat=3)

def dc_lantern(mb, R, x, y, z, s=1., top=None):
    """Lanterna di ferro a sei montanti con il vetro acceso, tetto a cono e anello; top = quota del gancio se e' appesa."""
    n = 6
    with put(mb, x, y, z, 15, 0, 0, s):
        with tint(mb, '#FFB448'): lathe(mb, [(.062, .045, .9), (.092, .13, 1.), (.07, .235, .85)], FIRE, n=n)
        with tint(mb, DC_IRON):
            lathe(mb, [(0, 0, .6), (.10, .0, .8), (.11, .02, 1.1), (.085, .045, .8), (0, .045, .5)], IRON, n=n)
            lathe(mb, [(.075, .235, .6), (.13, .245, 1.1), (.085, .29, .9), (.03, .33, 1), (.022, .36, .7), (0, .365, 1)], IRON, n=n)
        if C.lod < 2:
            for i in range(n):
                a = 2*math.pi*i/n; dc_tube(mb, [(math.cos(a)*r, math.sin(a)*r, q) for r, q in ((.072, .04), (.102, .13), (.08, .24))], .008, DC_IRON, 3, 0)
            dc_tube(mb, [(math.cos(a)*.035, 0, .395+math.sin(a)*.035) for a in (2*math.pi*i/8 for i in range(9))], .008, DC_IRON, 3, 0)
    if top is not None: dc_tube(mb, [(x, y, z+.40*s), (x, y, top)], .011, DC_IRON, 4)

def dc_coil(mb, R, x, y, z, r=.2, k=4, tail=True):
    """Cima adugliata: giri che si stringono, con il capo che scappa di lato."""
    m = L3(14, 9, 6); K = k if C.lod < 2 else 2; pts = []
    for i in range(m*K+1):
        a = 2*math.pi*i/m; t = i/(m*K); rr = r*(1-.28*t)+.012*math.sin(a*2.3)
        pts.append((x+math.cos(a)*rr, y+math.sin(a)*rr, z+.028+.085*t))
    dc_tube(mb, pts, .029, DC_ROPE, 5, 1.1)
    if tail: a = R.uniform(0, 6.28); dc_tube(mb, [pts[0], (x+math.cos(a)*r*1.35, y+math.sin(a)*r*1.35, z+.03), (x+math.cos(a+.6)*r*1.7, y+math.sin(a+.6)*r*1.7, z+.022)], .024, DC_ROPE, 5)

def dc_pot(mb, R, x, y, z, r=.2, col=DC_TERRA, plant='#5C8A3A', bloom=None, staves=False, k=1.):
    """Vaso di coccio o mezza botte, con il cespo di foglie (e fiori) dentro."""
    with put(mb, x, y, z):
        if staves:
            barrel(mb, R, r, r*1.7, col='#8E5C38'); h = r*1.62
        else:
            with tint(mb, col): lathe(mb, [(r*.6, 0, .6), (r*.9, r*.35, .85), (r, r*.95, 1.05), (r*.72, r*1.45, .9), (r*.9, r*1.6, 1.15), (r*.86, r*1.72, 1.), (r*.7, r*1.66, .5), (0, r*1.55, .35)], PLASTER, n=L3(11, 8, 6))
            h = r*1.62
        for i in range(int(L3(28, 18, 8)*k)):
            a = R.uniform(0, 6.28); e = R.uniform(.1, 1.45); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)*.8))
            ivy_leaf(mb, R, Vector((0, 0, h))+d*r*R.uniform(.55, 1.05), d+Vector((0, -.3, .3)), R.uniform(.07, .11), R.choice((plant, '#7CA046', '#46702F')), back=False)
        if bloom:
            with tint(mb, bloom):
                for _ in range(L3(16, 6, 2)):
                    a = R.uniform(0, 6.28); d = R.random()**.5*r*.85
                    with put(mb, math.cos(a)*d, math.sin(a)*d, h+r*(.95-.5*(d/r)**2)): lathe(mb, [(0, 0, .8), (.028, .012, 1.1), (0, .028, 1)], PLASTER, n=5)

def dc_nail(mb, x, y, z):
    with put(mb, x, y, z, 0, 90), tint(mb, DC_IRON): lathe(mb, [(.017, -.002, .9), (.012, .009, 1.3), (0, .012, 1)], IRON, n=5)

def dc_crate(mb, R, w, d, h, x=0, y=0, z=0, rz=0, col=DC_WOOD, open_=False, brace=1):
    """Cassa di assi con montanti d'angolo, cornici, croce di rinforzo e chiodi."""
    with put(mb, x, y, z, rz):
        with tint(mb, '#3A281C'): plank(mb, R, (0, 0, h*(.3 if open_ else .5)), (w-.07, d-.07, h*(.5 if open_ else .9)))
        with tint(mb, col):
            k = max(2, round(h/.17))
            for i in range(L3(k, k, 2)):
                q = L3(k, k, 2); zz = h*(i+.5)/q; th = h/q-.012
                for sg in (-1, 1):
                    plank(mb, R, (0, sg*(d/2-.02), zz), (w-.04, .032, th)); plank(mb, R, (sg*(w/2-.02), 0, zz), (.032, d-.06, th), long=1)
        with tint(mb, DC_HONEY):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*(w/2-.028), sy*(d/2-.028), h/2), (.07, .07, h+.012), long=2)
            for zz in (.035, h-.035):
                for sg in (-1, 1): plank(mb, R, (0, sg*(d/2), zz), (w-.11, .03, .07)); plank(mb, R, (sg*(w/2), 0, zz), (.03, d-.11, .07), long=1)
        if brace and C.lod < 2:
            a = math.atan2(h-.16, w-.16)
            with tint(mb, col): plank(mb, R, (0, -d/2-.004, h/2), (math.hypot(w-.14, h-.15), .022, .065), Matrix.Rotation(-a*brace, 4, 'Y'))
        if C.lod == 0:
            for sx in (-1, 1):
                for zz in (.035, h-.035): dc_nail(mb, sx*(w/2-.03), -d/2-.035, zz)
        if not open_:
            with tint(mb, col):
                q = L3(4, 3, 1)
                for i in range(q): plank(mb, R, (0, lerp(-d/2, d/2, (i+.5)/q), h+.012), (w+.01, d/q-.01, .032))

def dc_tufts(mb, R, spots, k=1.):
    for x, y in spots:
        for _ in range(int(L3(11, 5, 3)*k)): blade(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .05), 0), R.uniform(.08, .22), L3(.022, .035, .06), R.uniform(.15, .6), R.uniform(0, 6.28), R.choice((0, 1, 3)), .6)

def dc_net(mb, R, f, nu, nv, col, r=.0085, floats=0):
    """Rete a rombi annodata su f(u, v), v = 0 in alto, con le ralinghe piu' grosse."""
    nu, nv = L3(nu, nu*2//3, max(3, nu//3)), L3(nv, nv*2//3, max(3, nv//3)); k = L3(1, 1.5, 2.4)
    for i in range(-nv, nu):                                     # due famiglie di diagonali: maglie a losanga
        for sg in (1, -1):
            pts = [f((i+j)/nu if sg > 0 else 1-(i+j)/nu, j/nv) for j in range(nv+1) if 0 <= i+j <= nu]
            if len(pts) > 1: dc_tube(mb, pts, r*k, col, 3, 0)
    for v in (0, 1): dc_tube(mb, [f(i/nu, v) for i in range(nu+1)], r*2.2, DC_ROPE, 4)
    for u in (0, 1): dc_tube(mb, [f(u, j/nv) for j in range(nv+1)], r*2., DC_ROPE, 4)
    for q in range(floats if C.lod < 2 else 0):
        p = f((q+.5)/floats, 1)
        with put(mb, p.x, p.y, p.z-.09), tint(mb, ('#B9583E', '#C9A468', '#7FA8A6')[q % 3]): lathe(mb, [(0, 0, .7), (.045, .025, 1), (.055, .07, 1.1), (.04, .12, 1), (0, .14, .9)], PLASTER, n=L3(8, 6, 5))

def dc_hank(mb, R, x, y, z, l=.55, col='#A9793F'):
    """Fascio di cime legato stretto, appeso."""
    with tint(mb, DC_IRON): dc_tube(mb, [(x+math.cos(a)*.045, y, z+.02+math.sin(a)*.045) for a in (2*math.pi*i/10 for i in range(11))], .012, DC_IRON, 4)
    for i in range(L3(5, 4, 3)):
        a = i*2.4; ox, oy = math.cos(a)*.045, math.sin(a)*.025; e = l*R.uniform(.82, 1.08)
        dc_tube(mb, [(x, y, z), (x+ox*.8, y+oy*.8, z-.08), (x+ox*.45, y+oy*.4, z-.19), (x+ox*1.5, y+oy, z-e*.65), (x+ox*2.1, y+oy*1.2, z-e)], .023, col, 4, 1.2)
    wrap(mb, x, y, z-.19, .045, 3, DC_ROPE)

def dc_ring(mb, c, r, t, col=DC_IRON, axis='y', n=10):
    c = Vector(c); n = L3(n, 8, 6)
    pts = [c+(Vector((math.cos(a)*r, 0, math.sin(a)*r)) if axis == 'y' else Vector((0, math.cos(a)*r, math.sin(a)*r))) for a in (2*math.pi*i/n for i in range(n+1))]
    dc_tube(mb, pts, t, col, 5, 0)

def dc_chain(mb, pts, r=.07, t=.018, col=DC_IRON):
    """Catena ad anelli ovali alternati."""
    P_ = [Vector(p) for p in pts]; a, b = P_[0], P_[-1]; L = (b-a).length; step = r*1.45; k = max(1, round(L/step)); d = (b-a).normalized()
    s1 = d.cross(Vector((0, 1, 0))).normalized(); s2 = d.cross(s1).normalized(); m = L3(8, 7, 5)
    for i in range(k):
        c = a.lerp(b, (i+.5)/k); o = s1 if i % 2 else s2
        dc_tube(mb, [c+d*math.cos(q)*r+o*math.sin(q)*r*.6 for q in (2*math.pi*j/m for j in range(m+1))], t, col, 4, 0)

# ---------- 1. il bucato steso di traverso al vicolo
def coast_alley_laundry(R):
    """Due pali con la mensola di ferro, la corda con quattro panni e le carrucole. Luce 4,4 m, orlo piu' basso a 2,05 m."""
    mb = MB(); X = 2.25; zr = 3.18
    for sg in (-1, 1):
        x = sg*(X+.12)
        with tint(mb, DC_WOOD):
            log(mb, R, (x+sg*.02, .02, -.05), (x, 0, 1.7), .105, .092, wob=.10, seg=3, ends=(0, 0)); log(mb, R, (x, 0, 1.7), (x-sg*.02, 0, 3.42), .092, .078, wob=.10, seg=3, ends=(0, 1))
            for dy in (-1, 1): log(mb, R, (x, dy*.42, -.02), (x, dy*.06, .62), .05, .042, wob=.10, seg=2)
            log(mb, R, (x+sg*.17, 0, -.02), (x+sg*.03, 0, .55), .048, .04, wob=.10, seg=2)
        with tint(mb, DC_DARKW): plank(mb, R, (x-sg*.02, 0, 3.46), (.22, .22, .06))
        for _ in range(L3(6, 4, 3)):
            a = R.uniform(0, 6.28); s = R.uniform(.10, .17)
            with tint(mb, R.choice(DC_PLINTH)): boulder(mb, R, (x+math.cos(a)*.17, math.sin(a)*.15, 0), (s*1.4, s*1.15, s), .14)
        # mensola di ferro: fascia sul palo, braccio, saetta e ricciolo
        xi = x-sg*.09
        for zz in (2.72, 3.22): wrap(mb, x, 0, zz, .10, 3, DC_IRON)
        dc_tube(mb, [(xi, 0, 3.24), (xi-sg*.30, 0, 3.24), (xi-sg*.36, 0, 3.215)], .024, DC_IRON, 5, 0)
        dc_tube(mb, [(xi, 0, 2.73), (xi-sg*.30, 0, 3.22)], .019, DC_IRON, 5, 0)
        dc_tube(mb, [(xi-sg*(.085+math.cos(a)*.075*(1-a/9)), 0, 3.09+math.sin(a)*.075*(1-a/9)) for a in (i*.5 for i in range(L3(13, 11, 8)))], .012, DC_IRON, 4, 0)
        dc_ring(mb, (xi-sg*.31, 0, zr+.02), .05, .014)
        wrap(mb, x, 0, 1.25, .10, 4, DC_ROPE)                                   # capo di riserva dato volta al palo
    a, b = Vector((-X+.27, 0, zr)), Vector((X-.27, 0, zr))
    line = lambda t: a.lerp(b, t)-Vector((0, 0, .13*4*t*(1-t)))
    cord(mb, [line(i/L3(30, 16, 8)) for i in range(L3(31, 17, 9))], .018, DC_ROPE)
    for sg in (-1, 1):
        x = sg*(X+.02); dc_tube(mb, [(sg*(X-.27), 0, zr), (x, -.10, 2.3), (x+sg*.04, -.11, 1.27)], .016, DC_ROPE, 5)
    dc_hank(mb, R, X+.12, -.14, 1.22, .42, DC_ROPE); dc_lantern(mb, R, -X+.21, 0, 2.45, .9, top=3.23)
    L = b.x-a.x
    for i, (xc, w, drop, kind) in enumerate(((-1.38, .86, .96, 0), (-.40, .78, .99, 1), (.55, .74, .82, 2), (1.42, .80, .99, 3))):
        sd = R.uniform(0, 6)
        def f(u, v, xc=xc, w=w, drop=drop, sd=sd):
            x = xc+w*(u-.5)*(1-.05*math.sin(v*3)); top = line((xc+w*(u-.5)-a.x)/L)
            return Vector((x+.015*math.sin(v*7+sd)*v, (.075*math.sin(u*11+sd)+.03*math.sin(u*23+sd*2))*min(1, v*1.6)+.05*v*math.sin(sd), top.z+.012-drop*v*(1+.02*math.sin(u*9+sd))))
        nu, nv = L3(16, 8, 4), L3(10, 6, 3); m = L3(1, 1, 0)
        col = (DC_CREAM, DC_TEAL, '#E2CFA8', DC_CORAL)[kind]; dc_cloth(mb, f, col, nu, nv)
        dc_cloth(mb, f, col, nu, 1, v0=0, v1=.06, off=.016)
        if C.lod < 2:
            wave = lambda v0, amp, k=34: [(t, v0+amp*math.sin(t*5*2*math.pi)) for t in (lerp(.04, .96, j/k) for j in range(k+1))]
            if kind == 0:
                dc_cloth(mb, f, DC_TEAL, nu, 3, v0=.60, v1=.86, off=.006); dc_stitch(mb, f, wave(.70, .035), .032, DC_CREAM, .016); dc_stitch(mb, f, wave(.79, .025), .016, DC_CREAM, .016)
                dc_cloth(mb, f, DC_TEAL, nu, 1, v0=.90, v1=.93, off=.006)
            elif kind == 1:
                for v0 in (.78, .86): dc_cloth(mb, f, '#8FC0B2', nu, 1, v0=v0, v1=v0+.028, off=.006)
                for u0 in (.05, .92): dc_cloth(mb, f, '#5CA69C', 1, nv, u0=u0, u1=u0+.035, off=.008)
            elif kind == 2:
                for v0 in (.80, .875): dc_cloth(mb, f, '#C99A62', nu, 1, v0=v0, v1=v0+.022, off=.006)
            else:
                for u0, u1 in ((.07, .11), (.89, .93)): dc_cloth(mb, f, '#E2A47A', 1, nv, u0=u0, u1=u1, v0=.07, v1=.93, off=.006)
                for v0 in (.09, .87): dc_cloth(mb, f, '#E2A47A', nu, 1, u0=.07, u1=.93, v0=v0, v1=v0+.035, off=.007)
                dc_stitch(mb, f, [(.5+.25*math.cos(t)*(1+.18*math.cos(t*6)), .48+.19*math.sin(t)*(1+.18*math.cos(t*6))) for t in (2*math.pi*j/30 for j in range(31))], .022, '#EDBE8E')
                dc_stitch(mb, f, [(.5+.12*math.cos(t), .48+.09*math.sin(t)) for t in (2*math.pi*j/16 for j in range(17))], .022, '#EDBE8E')
            for j in range(L3(15, 8, 0)):                                        # frangia
                u = (j+.5)/L3(15, 8, 1); p = f(u, 1)
                if kind in (2, 3): dc_tube(mb, [p, p+Vector((R.uniform(-.008, .008), 0, -.05))], .006, col, 3)
        for u in (.08, .92):                                                     # mollette
            p = f(u, 0)
            with tint(mb, DC_HONEY): plank(mb, R, (p.x, p.y-.025, p.z-.005), (.028, .02, .10), long=2); plank(mb, R, (p.x, p.y+.025, p.z-.005), (.028, .02, .10), long=2)
    dc_tufts(mb, R, [(sg*(X+.12)+R.uniform(-.3, .3), R.uniform(-.35, .35)) for sg in (-1, 1) for _ in range(5)])
    return mb, [((sg*(X+.12)-.2, -.2, 0), (sg*(X+.12)+.2, .2, 3.45)) for sg in (-1, 1)]

# ---------- 2. la scala di corda
def coast_alley_ladder(R):
    """Scala di corda a pioli appesa a una trave su due mensole: si accosta a un muro o a una gronda (muro a y = +0,28). Alta 3,4 m."""
    mb = MB(); W = .30; zt = 3.22; yb, yt = -.34, .04
    with tint(mb, DC_WOOD):
        log(mb, R, (-.62, yt+.02, zt+.07), (.62, yt+.02, zt+.07), .075, .072, wob=.08, seg=4)
        for sg in (-1, 1):
            log(mb, R, (sg*.48, .30, zt+.10), (sg*.48, yt-.08, zt+.02), .055, .05, wob=.08, seg=2); log(mb, R, (sg*.48, .28, zt-.40), (sg*.48, yt+.05, zt+.0), .04, wob=.08, seg=2)
    for sg in (-1, 1):
        with tint(mb, DC_DARKW): plank(mb, R, (sg*.48, .29, zt-.16), (.15, .055, .72), long=2)
        for zz in (zt+.14, zt-.46): dc_nail(mb, sg*.48, .255, zz)
    def rp(sg, t):   # t = 0 a terra, 1 in cima
        return Vector((sg*(W+.025*(1-t))+.022*math.sin(t*7+sg), lerp(yb, yt, t)-.05*math.sin(math.pi*t), lerp(.16, zt, t)))
    for sg in (-1, 1):
        cord(mb, [rp(sg, i/L3(30, 16, 8)) for i in range(L3(31, 17, 9))], .030, DC_ROPE)
        for zz in (-.02, .025): dc_ring(mb, (sg*W+zz*sg, yt+.02, zt+.07), .085, .026, DC_ROPE, 'x')
        dc_tube(mb, [rp(sg, 1), (sg*W, yt-.075, zt+.09)], .030, DC_ROPE, 6)
        p = rp(sg, 0); dc_tube(mb, [p, (p.x+sg*.03, p.y-.04, .05), (p.x+sg*.16, p.y-.10, .03)], .026, DC_ROPE, 5)
        wrap(mb, p.x, p.y, p.z+.02, .035, 3, DC_ROPE)
        dc_coil(mb, R, sg*.52, yb-.02, 0, .13, 3, False)
    n = 10
    for i in range(n):
        t = (i+.6)/(n+.3); l, r_ = rp(-1, t), rp(1, t); dz = R.uniform(-.012, .012)
        with tint(mb, R.choice((DC_HONEY, DC_WOOD, '#A06E40'))):
            log(mb, R, (l.x-.09, l.y-.012, l.z+dz), (r_.x+.09, r_.y-.012, r_.z-dz), .040, .038, wob=.08, seg=3, flat=.8)
        if C.lod < 2:
            for p in (l, r_):
                for dx in (-.04, .045): dc_ring(mb, (p.x+dx, p.y-.008, p.z), .046, .012, DC_ROPE, 'x', 8)
                dc_tube(mb, [p+Vector((-.035, -.06, .05)), p+Vector((.04, -.062, -.045))], .012, DC_ROPE, 4)
    for sg in (-1, 1): dc_tufts(mb, R, [(sg*.55, yb+.05), (sg*.3, yb+.12)])
    return mb, [((-.45, yb-.1, 0), (.45, yt+.1, 3.2))]

# ---------- 3. la soglia di casa
def coast_alley_stoop(R):
    """Spicchio di muro rosa con la porta verde socchiusa sui gradini, finestra, gronda d'ardesia, reti, lanterna, cassa e vasi. 4,4 m."""
    mb = MB(); W = 2.15; H = 2.95; dx0, dx1, zs, zd = -.42, .60, .34, 2.42; wx0, wx1, wz0, wz1 = 1.08, 1.72, 1.30, 2.12
    with tint(mb, DC_PINK):
        for x0, x1, z0, z1 in ((-W, dx0, 0, H), (dx0, dx1, zd, H), (dx1, wx0, 0, H), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, H), (wx1, W, 0, H)):
            with put(mb, x0, 0, 0): dc_wall(mb, R, x1-x0, z1-z0, z0, .82 if z0 == 0 else .98)
        with put(mb, W, .30, 0, 180): dc_wall(mb, R, 2*W, H, 0, st=1.5)
        for sg in (-1, 1):
            with put(mb, sg*W, .30 if sg < 0 else 0, 0, -90*(1 if sg < 0 else -1)): dc_wall(mb, R, .30, H, 0, st=1.5)
    with tint(mb, DC_PINK): plank(mb, R, (0, .15, H-.01), (2*W, .30, .03))
    with tint(mb, DC_WOOD):                                                      # telaio
        for x in (-W+.05, -.86, W-.05): log(mb, R, (x, -.02, -.05), (x, -.02, H), .085, .08, wob=.07, seg=4, ends=(0, 0))
        log(mb, R, (-W-.12, -.05, H-.05), (W+.12, -.05, H-.05), .10, wob=.07, seg=6)
        for x, sg in ((-.86, -1), (-.86, 1), (W-.05, -1), (-W+.05, 1)):
            log(mb, R, (x, -.07, H-.62), (x+sg*.42, -.07, H-.10), .055, wob=.08, seg=2)
            log(mb, R, (x, -.03, H-.45), (x, -.66, H-.04), .06, wob=.08, seg=2)
    stone_field(mb, R, -W-.02, dx0-.14, 0, .34, .10, row=(.16, .19), wd=(.3, .62)); stone_field(mb, R, dx1+.14, W+.02, 0, .34, .10, row=(.16, .19), wd=(.3, .62))
    # gronda d'ardesia
    roof_face(mb, R, lambda u, v: Vector((lerp(-W-.28, W+.28, u), lerp(-.82, .34, v), lerp(H-.02, H+.50, v)+.09*(1-v)**3+.10*(2*u-1)**6*(1-v))), 'slate', '#5E6076', su=.42, sv=.34, T=.09, curved=1)
    with tint(mb, DC_DARKW):
        log(mb, R, (-W-.3, .34, H+.52), (W+.3, .34, H+.52), .07, wob=.08, seg=5)
        for x in (-1.75, -1.0, -.2, .6, 1.4, 2.0): log(mb, R, (x, 0, H+.06), (x, -.93, H-.13), .045, wob=.08, seg=2)
    # vano della porta, telaio e anta socchiusa verso l'esterno
    with tint(mb, '#3B2620'):
        quad(mb, [(dx0, .24, zs), (dx1, .24, zs), (dx1, .24, zd), (dx0, .24, zd)], PLASTER, .55)
        for sg, x in ((1, dx0), (-1, dx1)):
            q = [(x, 0, zs), (x, .24, zs), (x, .24, zd), (x, 0, zd)]; quad(mb, q if sg > 0 else q[::-1], PLASTER, .7)
        quad(mb, [(dx0, 0, zd), (dx0, .24, zd), (dx1, .24, zd), (dx1, 0, zd)], PLASTER, .6)
    with tint(mb, DC_DARKW):
        for z in (1.15, 1.75): plank(mb, R, (.09, .21, z), (dx1-dx0, .05, .08))
    with tint(mb, DC_WOOD):
        for x in (dx0-.07, dx1+.07): plank(mb, R, (x, -.075, (zs+zd)/2), (.15, .13, zd-zs+.05), long=2)
        plank(mb, R, ((dx0+dx1)/2, -.09, zd+.09), (dx1-dx0+.44, .17, .17))
    with put(mb, dx0+.02, -.05, zs+.02, -72):
        lw = dx1-dx0-.06; lh = zd-zs-.05
        with tint(mb, '#2E7F7C'):
            for i in range(5): plank(mb, R, (lw*(i+.5)/5, 0, lh/2), (lw/5-.012, .055, lh+R.uniform(-.015, .0)), long=2)
        with tint(mb, '#276A68'):
            for z in (.22, lh*.52, lh-.2): plank(mb, R, (lw/2, -.042, z), (lw-.04, .03, .11))
        for z in (.34, lh-.34):
            with tint(mb, DC_IRON): plank(mb, R, (lw*.3, -.062, z), (lw*.62, .014, .045))
            for x in (.05, .3, .55): dc_nail(mb, x, -.07, z)
        dc_ring(mb, (lw-.11, -.075, lh*.45), .055, .014)
    # gradini
    for i, (z0, y0, x0, x1) in enumerate(((0, -.86, dx0-.36, dx1+.30), (.17, -.50, dx0-.20, dx1+.17))):
        k = 4-i; y1 = .0
        for j in range(k):
            a, b = lerp(x0, x1, j/k), lerp(x0, x1, (j+1)/k)
            dc_block(mb, R, ((a+b)/2, (y0+y1)/2+R.uniform(-.02, .02), z0+.085), (b-a-.012, y1-y0, .172), R.choice(('#A8A2A6', '#98949C', '#B4ACAA')), R.uniform(-1.5, 1.5), .035)
    # finestra con imposte, tenda e davanzale fiorito
    xc, ww = (wx0+wx1)/2, wx1-wx0
    quad(mb, [(wx0, .12, wz0), (wx1, .12, wz0), (wx1, .12, wz1), (wx0, .12, wz1)], GLASS, 1.)
    with put(mb, 0, .09, 0):
        for sg in (-1, 1):
            cur = lambda u, v, sg=sg: Vector((xc+sg*(ww/2-.02)-sg*u*ww*.36*(1-.6*math.sin(math.pi*min(1, v*1.3))), .0+.015*math.sin(u*14), wz1-v*(wz1-wz0)))
            dc_cloth(mb, cur, '#E9B7A4', L3(6, 4, 2), L3(8, 5, 3))
    with tint(mb, DC_WOOD):
        for x in (wx0, wx1): plank(mb, R, (x, -.05, (wz0+wz1)/2), (.10, .15, wz1-wz0+.1), long=2)
        plank(mb, R, (xc, -.06, wz1+.05), (ww+.3, .17, .13)); plank(mb, R, (xc, -.15, wz0-.05), (ww+.36, .34, .09))
        plank(mb, R, (xc, .0, (wz0+wz1)/2), (.045, .05, wz1-wz0), long=2); plank(mb, R, (xc, .0, wz0+(wz1-wz0)*.55), (ww, .05, .045))
    for sg in (-1, 1):
        with put(mb, xc+sg*(ww/2+.05), -.08, wz0, sg*-12):
            with tint(mb, '#2E7F7C'):
                for q in range(2): plank(mb, R, (sg*(.07+.14*q), 0, (wz1-wz0)/2), (.132, .04, wz1-wz0), long=2)
            with tint(mb, '#276A68'):
                for z in (.16, wz1-wz0-.16): plank(mb, R, (sg*.14, -.032, z), (.27, .024, .075))
    for k, x in enumerate((xc-.19, xc+.17)): dc_pot(mb, R, x, -.2, wz0-.005, .085+.012*k, bloom='#E88C8C' if k else None, k=.45)
    # mensola di ferro con la lanterna, a sinistra della porta
    with tint(mb, DC_IRON): plank(mb, R, (-.98, -.10, 2.42), (.07, .025, .62), long=2)
    dc_tube(mb, [(-.98, -.1, 2.66), (-.98, -.58, 2.66), (-.98, -.63, 2.62)], .022, DC_IRON, 5, 0)
    dc_tube(mb, [(-.98, -.11, 2.18), (-.98, -.50, 2.65)], .017, DC_IRON, 5, 0)
    dc_tube(mb, [(-.98, -.24+math.cos(a)*.09*(1-a/10), 2.54+math.sin(a)*.09*(1-a/10)) for a in (i*.55 for i in range(L3(12, 9, 6)))], .011, DC_IRON, 4, 0)
    dc_lantern(mb, R, -.98, -.55, 2.04, 1.1, top=2.66)
    dc_lantern(mb, R, .86, -.22, 1.92, .9, top=2.36); dc_tube(mb, [(.86, 0, 2.38), (.86, -.23, 2.36)], .016, DC_IRON, 4)
    # reti appese agli anelli, con il fascio di cime in testa
    for xc_, col, w, l, y in ((-1.78, DC_NETB, .72, 1.62, -.17), (-1.30, DC_OCHRE, .58, 1.34, -.21)):
        zt = 2.42
        dc_ring(mb, (xc_, -.09, zt+.02), .06, .016); dc_hank(mb, R, xc_, -.15, zt-.02, .42)
        for layer in (0,):
            def f(u, v, xc_=xc_, w=w, l=l, y=y, layer=layer, zt=zt):
                wd = w*(.10+.90*math.sin(math.pi*min(1, v*.80+.02))**1.1)*(1-.12*layer)
                return Vector((xc_+(u-.5)*wd+.03*math.sin(v*5+layer*3), y+.05*layer-.09*math.sin(math.pi*u)*math.sin(math.pi*v)*(1-2*layer*.4), zt-.14-l*v*(.90+.10*math.sin(math.pi*u))-.05*layer))
            dc_net(mb, R, f, 8, 10, col, .007)
    dc_hank(mb, R, .84, -.10, 1.74, .46, '#8E6434')
    # cose a terra
    dc_pot(mb, R, -1.88, -.55, 0, .25, staves=True, bloom='#E4A0A8', k=1.1)
    dc_pot(mb, R, -.98, -.40, 0, .19, bloom=None, k=1.)
    coast_basket(mb, R, -1.30, -.74, 0, .23, .24); dc_coil(mb, R, -1.30, -.74, .17, .17, 2, False)
    dc_crate(mb, R, .66, .52, .54, 1.45, -.36, 0, -5)
    for i, (ang, z) in enumerate(((20, .585), (-35, .60), (65, .615))):          # ferri da pesca sulla cassa
        with put(mb, 1.42+i*.04, -.36, z, ang):
            dc_tube(mb, [(-.21, 0, 0), (.15, .01, 0), (.21, .07, .02), (.16, .12, .01)], .018, DC_IRON, 5, 0); dc_ring(mb, (-.235, 0, 0), .028, .012)
    dc_pot(mb, R, .90, -.72, 0, .15, staves=True, k=.7)
    for x in (-.86, W-.05):
        for i in range(L3(18, 12, 8)):
            z = R.uniform(.3, 2.9) if x > 0 else R.uniform(2.2, 2.9)
            ivy_leaf(mb, R, (x+R.gauss(0, .07), -.12, z), (R.gauss(0, .3), -1, .15), R.uniform(.08, .14), R.choice(('#5F8A3C', '#7DA24C', '#46702F')), back=False)
    dc_tufts(mb, R, [(-2.15, -.35), (-.95, -.62), (-.7, -.9), (.95, -.3), (1.05, -.72), (1.95, -.3), (2.15, -.2), (-1.6, -.2)], .55)
    return mb, [((-W-.1, -.1, 0), (W+.1, .34, H)), ((dx0-.36, -.86, 0), (dx1+.30, -.50, .17)), ((dx0-.20, -.50, 0), (dx1+.17, -.10, .34)),
                ((-2.15, -.82, 0), (-.80, -.1, .6)), ((1.10, -.66, 0), (2.08, -.1, .62)), ((.74, -.88, 0), (1.06, -.56, .4))]

# ---------- 4. il grande argano
def coast_yard_winch(R):
    """Argano di travi sul basamento di pietra: tamburo di cima, manovella, incastellatura con il picco, catena col gancio e conci legati. 4,4 x 4,4 m."""
    mb = MB(); x0, x1, y0, y1, H = -1.6, 1.65, -.82, .92, .74
    # basamento: due corsi di conci e la copertina sporgente
    for c in range(2):
        z = .02+c*.29+.145
        for axis, fixed, a, b in (('x', y0+.16, x0, x1), ('x', y1-.16, x0, x1), ('y', x0+.16, y0+.32, y1-.32), ('y', x1-.16, y0+.32, y1-.32)):
            p = a
            while p < b-.05:
                w = R.uniform(.36, .6); w = b-p if b-p-w < .28 else w; col = R.choice(DC_PLINTH)
                if axis == 'x': dc_block(mb, R, (p+w/2, fixed+R.uniform(-.015, .015), z), (w-.016, .32, .278), col, 0, .035)
                else: dc_block(mb, R, (fixed, p+w/2, z), (.32, w-.016, .278), col, 0, .035)
                p += w
    with tint(mb, '#4A4448'): plank(mb, R, (.02, .05, .33), (x1-x0-.3, y1-y0-.3, .62))
    xs = [x0-.07, -1.02, -.45, .15, .72, 1.2, x1+.07]; ys = [y0-.08, -.26, .36, y1+.06]
    for i in range(6):
        for j in range(3):
            off = .14*(j % 2) if 0 < i < 5 else 0
            dc_block(mb, R, ((xs[i]+xs[i+1])/2+off*.5, (ys[j]+ys[j+1])/2, H-.06), (xs[i+1]-xs[i]-.016, ys[j+1]-ys[j]-.016, .13), R.choice(('#9496A6', '#858798', '#A2A2AE')), 0, .03)
    # telaio di base in travi
    with tint(mb, DC_WOOD):
        for y in (-.55, .34): plank(mb, R, (-.34, y, H+.09), (1.95, .19, .18))
        for x in (-1.21, .53): plank(mb, R, (x, -.1, H+.09), (.19, 1.18, .17), long=1)
    for x in (-1.21, .53):
        for y in (-.55, .34): dc_nail(mb, x, y-.10, H+.09)
    AX, AZ = -.34, H+.76
    # spalle sagomate che portano l'asse
    for x in (-1.10, .42):
        with tint(mb, DC_HONEY):
            for sg in (-1, 1): log(mb, R, (x, -.1+sg*.46, H+.14), (x, -.1+sg*.10, AZ+.10), .095, .085, wob=.05, seg=2, flat=1.)
            plank(mb, R, (x, -.1, H+.40), (.14, .58, .15), long=1); plank(mb, R, (x, -.1, AZ), (.17, .34, .34), long=2)
        with put(mb, x, -.1, AZ+.02, 0, 0, 90), tint(mb, DC_WOOD): lathe(mb, [(0, -.09, .6), (.19, -.085, .9), (.22, .0, 1), (.19, .085, .9), (0, .09, .6)], WOODS[0], n=L3(14, 9, 6))
        for zz in (-.13, .13): dc_nail(mb, x-.09, -.27, AZ+zz); dc_nail(mb, x-.09, .07, AZ+zz)
    # asse, tamburo, flange e rocchetto
    with tint(mb, DC_DARKW): log(mb, R, (-1.34, -.1, AZ), (.76, -.1, AZ), .085, .085, wob=.03, seg=3)
    def disc(x, r, t, col, spokes=True):
        with put(mb, x, -.1, AZ, 0, 0, 90):
            with tint(mb, col): lathe(mb, [(0, -t/2, .7), (r*.94, -t/2, .85), (r, -t/3, 1.1), (r, t/3, 1.), (r*.94, t/2, .8), (0, t/2, .7)], WOODS[2], n=L3(20, 12, 8))
        if spokes and C.lod < 2:
            for sg in ((-1 if x < 0 else 1),):                          # ferramenta solo sulla faccia in vista
                xx = x+sg*(t/2+.006); dc_ring(mb, (xx, -.1, AZ), r*.80, .016, DC_IRON, 'x', 14); dc_ring(mb, (xx, -.1, AZ), r*.30, .020, DC_IRON, 'x', 10)
                for i in range(6): a = i*math.pi/3+.3; dc_nail(mb, xx, -.1+math.cos(a)*r*.56, AZ+math.sin(a)*r*.56)
    for x in (-.93, .25): disc(x, .54, .11, DC_WOOD)
    with put(mb, -.34, -.1, AZ, 0, 0, 90), tint(mb, DC_DARKW): lathe(mb, [(.30, -.55, .8), (.30, .55, .8)], WOODS[1], n=L3(16, 10, 8))
    turns = L3(13, 10, 6); m = L3(12, 9, 7)
    dc_tube(mb, [(lerp(-.85, .17, i/(turns*m)), -.1+math.cos(2*math.pi*i/m)*(.355+.006*math.sin(i*.37)), AZ+math.sin(2*math.pi*i/m)*(.355+.006*math.sin(i*.37))) for i in range(turns*m+1)], 1.02/turns*.53, DC_ROPE, 5 if C.lod == 0 else 4, .8)
    disc(.60, .27, .09, DC_HONEY)
    if C.lod < 2:
        with tint(mb, DC_IRON):
            for i in range(14):
                a = i*math.pi/7; plank(mb, R, (.66, -.1+math.cos(a)*.20, AZ+math.sin(a)*.20), (.04, .07, .05), Matrix.Rotation(a, 4, 'X'))
        dc_tube(mb, [(.66, -.36, AZ-.30), (.66, -.25, AZ-.17), (.66, -.13, AZ-.22)], .022, DC_IRON, 5, 0)
    with tint(mb, DC_IRON): log(mb, R, (.68, -.1, AZ), (.86, -.1, AZ), .06, .055, wob=.03, seg=1)
    crank = Vector((.86, -.40, AZ-.20))
    dc_tube(mb, [(.84, -.1, AZ), tuple(crank)], .034, DC_IRON, 6, 0)
    with tint(mb, DC_HONEY): log(mb, R, crank+Vector((-.02, 0, 0)), crank+Vector((.34, 0, 0)), .042, .046, wob=.04, seg=2)
    dc_ring(mb, (.87, -.1, AZ), .05, .022, DC_IRON, 'x')
    # incastellatura: due gambe incrociate, puntoni posteriori, traverse e legature
    def beam3(a, b, r, col=DC_WOOD):
        with tint(mb, col): log(mb, R, a, b, r, r*.90, wob=.05, seg=max(3, int((Vector(b)-Vector(a)).length/.8)))
    AF, BF = (-1.32, .52, H), (.30, .40, 4.22); CF, DF = (.95, .62, H), (-.78, .52, 3.96)
    beam3(AF, BF, .135); beam3(CF, DF, .125, DC_HONEY)
    beam3((-1.15, .90, H), (-.33, .50, 2.78), .09, DC_DARKW); beam3((.42, .90, H), (-.20, .50, 2.82), .09, DC_DARKW)
    beam3((-1.05, .50, 2.06), (.50, .53, 2.06), .075); beam3((-1.12, .52, 1.20), (.82, .62, 1.20), .08, DC_DARKW)
    for p, q, t in ((AF, BF, (2.62-H)/(4.22-H)), ):
        c = Vector(p).lerp(Vector(q), t)
    cr = Vector((-.20, .47, 2.70))
    for k in range(L3(5, 3, 2)):
        zz = k*.045-.13; dc_tube(mb, [(cr.x+math.cos(a)*.22, cr.y+math.sin(a)*.17, cr.z+zz+math.cos(a)*.10*(1 if k % 2 else -1)) for a in (2*math.pi*i/14 for i in range(15))], .028, DC_ROPE, 5)
    for p, q, t, r in ((AF, BF, .80, .14), (CF, DF, .84, .13)):
        c = Vector(p).lerp(Vector(q), t)
        for k in range(L3(3, 2, 1)): wrap(mb, c.x, c.y, c.z+k*.06-.12, r, 1)
    # picco verso destra con tirante, catena e gancio
    j0, j1 = Vector((-.36, .40, 3.42)), Vector((2.25, -.05, 3.82))
    beam3(tuple(j0+Vector((-.3, .05, -.05))), tuple(j1+Vector((.14, -.02, .02))), .10)
    dc_tube(mb, dc_fine(sag(tuple(Vector(BF)+Vector((0, -.1, -.1))), tuple(j1+Vector((-.12, 0, .1))), .04), 2), .025, DC_ROPE, 5)
    beam3((.60, .54, 2.55), tuple(j0.lerp(j1, .48)+Vector((0, 0, -.06))), .065, DC_DARKW)
    for dx in (-.05, .03): dc_ring(mb, (j1.x+dx, j1.y, j1.z), .12, .022, DC_ROPE, 'x', 12)
    hx_, hy = j1.x, j1.y
    dc_chain(mb, [(hx_, hy, j1.z-.12), (hx_, hy, 2.62)], .085, .023)
    dc_tube(mb, [(hx_, hy, 2.64), (hx_, hy, 2.50)], .05, DC_IRON, 6, 0); dc_ring(mb, (hx_, hy, 2.52), .065, .022)
    dc_tube(mb, [(hx_, hy, 2.50), (hx_, hy, 2.30), (hx_+.10, hy, 2.18), (hx_+.11, hy, 2.05), (hx_+.02, hy, 1.95), (hx_-.11, hy, 1.97), (hx_-.16, hy, 2.09), (hx_-.14, hy, 2.17)], .038, DC_IRON, 7, 0)
    # puleggia in testa e cima che scende al tamburo
    pc = Vector((.30, .20, 4.02))
    with put(mb, pc.x, pc.y, pc.z, 0, 90), tint(mb, DC_DARKW): lathe(mb, [(0, -.035, .6), (.15, -.04, 1.1), (.10, 0, .5), (.15, .04, 1.1), (0, .035, .6)], WOODS[0], n=L3(14, 9, 6))
    for dy in (-.065, .065): dc_tube(mb, [(pc.x, pc.y+dy, pc.z-.02), (pc.x, pc.y+dy, pc.z+.17), (pc.x, .40, 4.17)], .022, DC_IRON, 4, 0)
    dc_tube(mb, [(pc.x, pc.y-.09, pc.z), (pc.x, pc.y+.09, pc.z)], .035, DC_IRON, 6, 0)
    dc_tube(mb, dc_fine(((pc.x-.14, pc.y, pc.z), (-.1, .05, 2.85), (-.34, -.08, AZ+.37)), 7), .030, DC_ROPE, 5)
    dc_tube(mb, dc_fine(((pc.x+.14, pc.y, pc.z), (.80, .40, 2.3), (1.02, .72, H+.05)), 7), .026, DC_ROPE, 5)
    # cime che scavalcano il bordo e finiscono in duglie a terra
    dc_tube(mb, dc_fine(((-.62, -.42, AZ-.22), (-.72, -.68, H+.22), (-.78, -.93, H+.02), (-.80, -.96, .36), (-.86, -1.02, .05), (-1.15, -1.12, .04), (-1.34, -.98, .04))), .032, DC_ROPE, 5)
    dc_tube(mb, dc_fine(((-.05, -.45, AZ-.26), (.05, -.72, H+.14), (.08, -.94, H+.0), (.04, -.97, .28), (.20, -1.05, .05), (.52, -1.14, .04), (.66, -.99, .04))), .030, DC_ROPE, 5)
    dc_coil(mb, R, -1.42, -1.05, 0, .19, 3, False); dc_coil(mb, R, .55, -1.08, 0, .14, 2, False)
    # conci impilati sul pianale, legati con la cima
    with tint(mb, DC_WOOD): plank(mb, R, (1.18, -.06, H+.05), (.92, 1.02, .09), long=1)
    zz = H+.10
    for c, (n, l) in enumerate(((3, .84), (2, .76), (2, .68))):
        p = 1.18-l/2
        for i in range(n):
            w = l/n*R.uniform(.9, 1.1) if i < n-1 else 1.18+l/2-p
            for j, yy in enumerate((-.27, .17)): dc_block(mb, R, (p+w/2+R.uniform(-.015, .015), yy+R.uniform(-.015, .015), zz+.095), (w-.022, .42-c*.03, .19), R.choice(DC_BLOCK), R.uniform(-2.5, 2.5), .032)
            p += w
        zz += .195
    for x in (.97, 1.40):
        cord(mb, [Vector(p) for p in ((x, -.60, H+.08), (x, -.50, H+.45), (x, -.46, zz+.02), (x, .0, zz+.035), (x, .36, zz+.02), (x, .40, H+.45), (x, .48, H+.08))], .030, DC_ROPE)
        dc_ring(mb, (x, -.56, H+.20), .045, .022, DC_ROPE)
    # lanterna, chiave e grillo sulla copertina
    dc_lantern(mb, R, .45, -.72, H+.01, .78)
    with put(mb, 1.02, -.72, H+.035, 12):
        dc_tube(mb, [(-.2, 0, 0), (.17, 0, 0)], .024, DC_IRON, 6, 0)
        for x, r in ((-.245, .05), (.215, .055)): dc_tube(mb, [(x+math.cos(a)*r, math.sin(a)*r, 0) for a in (i*math.pi/5+(.7 if x > 0 else 3.8) for i in range(9))], .019, DC_IRON, 5, 0)
    dc_tube(mb, [(-1.36+math.cos(a)*.08, -.66+math.sin(a)*.055, H+.025) for a in (i*math.pi/6 for i in range(13))], .018, DC_IRON, 5, 0)
    for _ in range(L3(26, 10, 4)):
        x = R.choice((x0, x1))+R.uniform(-.12, .12)
        ivy_leaf(mb, R, (x, y0-.03, R.uniform(.02, .3)), (R.gauss(0, .3), -1, .4), R.uniform(.07, .12), R.choice(('#5F8A3C', '#7DA24C')), back=False)
    dc_tufts(mb, R, [(x0-.1, -.7), (x0-.08, .4), (-.45, y0-.12), (.95, y0-.1), (x1+.1, -.5), (x1+.08, .6), (-1.1, y0-.1)])
    return mb, [((x0-.1, -1.0, 0), (x1+.1, y1+.1, H)), ((-1.45, -.68, H), (.75, .42, 1.95)), ((.70, -.58, H), (1.68, .45, 1.45)), ((-1.45, .3, H), (1.1, 1.0, 4.35))]

# ---------- 5. le casse del cortile
def coast_yard_crates(R):
    """Grappolo di casse rinforzate, barile cerchiato, telo buttato, duglie e lanterna. 3,4 x 1,8 m."""
    mb = MB()
    dc_crate(mb, R, .72, .60, .44, -1.30, -.05, 0, 14, open_=True)
    with put(mb, -1.30, -.05, 0, 14):
        with tint(mb, DC_HONEY):
            for i, (a, x) in enumerate(((12, -.12), (-9, .08), (25, .02))): plank(mb, R, (x, .0, .40+i*.035), (.11, .50, .05), Matrix.Rotation(math.radians(a), 4, 'Z'), long=1)
        dc_coil(mb, R, .13, .05, .27, .13, 3, False)
    dc_crate(mb, R, .66, .60, .58, -.66, .45, 0, -8, DC_DARKW, brace=-1)
    dc_crate(mb, R, .76, .68, .70, .05, -.12, 0, 6)
    dc_coil(mb, R, .02, -.14, .725, .22, 4)
    dc_crate(mb, R, .82, .72, .62, 1.02, -.42, 0, -13, '#86552F', brace=-1)
    dc_coil(mb, R, .98, -.44, .645, .21, 3, False); dc_lantern(mb, R, .99, -.45, .70, 1.05)
    cord(mb, [Vector(p) for p in ((1.14, -.54, .72), (1.27, -.70, .66), (1.34, -.82, .55), (1.38, -.86, .2), (1.42, -.90, .035), (1.17, -1.04, .035), (.92, -.98, .035))], .028, DC_ROPE)
    with put(mb, 2.02, .55, 0):
        barrel(mb, R, .30, .84, col='#8A5432')
        for z in (.34, .56):
            with tint(mb, DC_IRON): lathe(mb, [(.312, z, .8), (.318, z+.04, 1)], IRON, n=L3(12, 8, 6))
        with tint(mb, DC_WOOD):
            for i in range(4): plank(mb, R, (0, (i-1.5)*.10, .745), (.40 if i in (0, 3) else .46, .094, .025))
    with tint(mb, DC_DARKW): plank(mb, R, (1.88, -.18, .22), (.48, .44, .44))     # sotto il telo
    sd = R.uniform(0, 6)
    def tarp(u, v):                                                              # telo grezzo buttato sopra, con le falde fino a terra
        a = 2*math.pi*u; rr = lerp(.05, .66+.12*math.sin(a*5+sd), v); px, py = math.cos(a)*rr*1.05, math.sin(a)*rr*.85
        inside = max(abs(px)/.29, abs(py)/.27); z = .485 if inside <= 1 else max(.015, .485-(inside-1)*.78)
        fold = .04*math.sin(a*9+sd)*min(1, max(0, inside-.8))
        return Vector((1.88+px*(1+fold)*.9, -.18+py*(1+fold), z+fold*.6+.012*math.sin(a*4+v*9)))
    with tint(mb, '#BFA57C'):
        sheet(mb, tarp, L3(32, 18, 10), L3(9, 5, 3), PLASTER, lambda u, v: .9+.12*math.sin(u*55+sd)*v, lambda u, v: (tri_wave(u*4), v*.8), flip=False)
    dc_coil(mb, R, -.55, -.55, 0, .20, 3); dc_coil(mb, R, -.68, .45, .60, .17, 2, False)
    cord(mb, [Vector(p) for p in ((-.1, -.35, .74), (-.28, -.50, .66), (-.34, -.55, .3), (-.40, -.62, .04), (-.62, -.78, .035), (-.95, -.66, .035))], .026, DC_ROPE)
    dc_tufts(mb, R, [(-1.72, .1), (-1.0, .35), (-.4, .2), (.52, -.3), (.5, .2), (2.36, -.3), (1.4, .75), (-1.0, -.42)])
    return mb, [((-1.70, -.40, 0), (-.95, .32, .46)), ((-1.0, .14, 0), (-.32, .78, .6)), ((-.35, -.48, 0), (.45, .24, .72)), ((.56, -.84, 0), (1.46, .0, .65)), ((1.5, -.62, 0), (2.34, .2, .5)), ((1.70, .23, 0), (2.34, .87, .84))]

# ---------- 6. le reti stese sul telaio di pali
def coast_yard_nets(R):
    """Telaio di pali con la traversa: due reti a festoni, una borsa di rete, galleggianti, cime, lanterna e cesto. 3,6 x 2,8 m."""
    mb = MB(); X = 1.65
    for sg in (-1, 1):
        with tint(mb, DC_WOOD):
            log(mb, R, (sg*X, 0, -.05), (sg*(X+.02), 0, 2.78), .10, .082, wob=.11, seg=5)
            for dy in (-1, 1): log(mb, R, (sg*X, dy*.52, -.02), (sg*X, dy*.05, .95), .058, .048, wob=.11, seg=2)
            log(mb, R, (sg*X, 0, 2.05), (sg*(X-.48), 0, 2.56), .055, wob=.11, seg=2)
        wrap(mb, sg*(X+.015), 0, 2.56, .11, 3); wrap(mb, sg*X, 0, .95, .11, 2)
        for _ in range(L3(3, 2, 2)):
            a = R.uniform(0, 6.28); s = R.uniform(.14, .2)
            with tint(mb, R.choice(DC_PLINTH)): boulder(mb, R, (sg*X+math.cos(a)*.2, math.sin(a)*.17, 0), (s*1.4, s*1.1, s), .14)
    with tint(mb, DC_HONEY): log(mb, R, (-X-.28, 0, 2.62), (X+.28, 0, 2.60), .075, .068, wob=.09, seg=7)
    def swag(x0, x1, col, y, drop, seed, nu, nv, fl):
        pins = (x0, (x0+x1)/2+.06*math.sin(seed), x1)
        for p in pins:
            dc_ring(mb, (p, 0, 2.61), .09, .019, DC_ROPE, 'x'); dc_tube(mb, [(p, -.05, 2.54), (p, y, 2.40)], .016, DC_ROPE, 4)
        def f(u, v):
            h = abs(math.sin(2*math.pi*u)); top = 2.40-.20*h
            x = lerp(x0, x1, u)+.04*math.sin(v*4+seed)*v-(u-.5)*.20*v
            z = top-v*drop*(.62+.38*math.sin(math.pi*u)+.07*math.sin(u*13+seed))
            return Vector((x, y-.11*math.sin(u*14+seed)*v*(1-.5*v)+.04*math.sin(v*6+seed), z))
        dc_net(mb, R, f, nu, nv, col, .0062, fl)
    swag(-X+.16, .22, DC_NETB, -.10, 1.62, 1.3, 14, 10, 4)
    swag(-.08, X-.16, DC_OCHRE, .08, 1.36, 4.1, 12, 9, 3)
    dc_hank(mb, R, -.06, -.19, 2.40, .70); dc_hank(mb, R, X-.14, -.14, 2.42, .52, '#8E6434')
    def bag(u, v):
        a = 2*math.pi*u; rr = .05+.19*math.sin(math.pi*min(1, v*.86))**1.3
        return Vector((-X-.02+math.cos(a)*rr, -.26+math.sin(a)*rr*.8, 2.14-.82*v))
    dc_tube(mb, [(-X-.02, -.04, 2.60), (-X-.02, -.26, 2.14)], .02, DC_ROPE, 5); dc_net(mb, R, bag, 7, 6, '#8A7A4E', .006)
    for i in range(L3(6, 4, 2)):
        with tint(mb, ('#C9A468', '#B9583E', '#7FA8A6')[i % 3]):
            a = i*2.2
            with put(mb, -X-.02+math.cos(a)*.08, -.26+math.sin(a)*.06, 1.36+(i//3)*.10): lathe(mb, [(0, 0, .7), (.05, .02, .95), (.062, .06, 1.1), (.045, .1, 1), (0, .12, .9)], PLASTER, n=8)
    dc_tube(mb, [(X, -.04, 2.62), (X+.24, -.14, 2.60)], .02, DC_IRON, 4); dc_lantern(mb, R, X+.25, -.15, 1.98, 1., top=2.61)
    coast_basket(mb, R, 1.18, -.42, 0, .26, .27); dc_coil(mb, R, 1.18, -.42, .19, .19, 3, False)
    dc_coil(mb, R, -1.15, -.40, 0, .22, 4)
    dc_tufts(mb, R, [(sg*X+R.uniform(-.3, .3), R.uniform(-.4, .4)) for sg in (-1, 1) for _ in range(6)]+[(-.4, .1), (.5, -.05)])
    return mb, [((-X-.24, -.45, 0), (-X+.2, .45, 2.7)), ((X-.2, -.25, 0), (X+.22, .25, 2.7)), ((-X+.2, -.16, .65), (X-.2, .18, 2.7)), ((.9, -.68, 0), (1.46, -.16, .36))]

DETAIL.update({f_.__name__: f_ for f_ in (coast_alley_laundry, coast_alley_ladder, coast_alley_stoop, coast_yard_winch, coast_yard_crates, coast_yard_nets)})
