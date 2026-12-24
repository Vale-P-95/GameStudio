"""Eight Vales, tavole 142, 143, 145 e 149: mercato, attrezzi, bagagli e stoffe (arredi della 144 esclusi).
Fronte verso -Y. Pezzi a terra: origine al centro a terra. Pezzi appesi (cachi, tappeto a onde, trapunta): origine = mezzeria del bastone.
Stoffa = superficie 3 (vento), colore nei vertici, v = metri sotto l'attacco / 2. Nomi interni col prefisso eg_; riusa le primitive es_ di eight_signs.py."""
EG_RED, EG_TEAL, EG_BLUE, EG_NAVY, EG_CREAM, EG_WHITE = '#B93A1E', '#3F8E70', '#475F96', '#33467A', '#E6D8B8', '#E9E6DA'
EG_WOOD, EG_IRON, EG_BRASS, EG_BRONZE, EG_ROPE, EG_STRAW = '#8A603C', '#4E5A74', '#A8823F', '#7C5A30', '#C49A5C', '#D2A652'
# ---------- primitive
def eg_path(pts, m):
    """Ricampiona una spezzata in m tratti (Catmull-Rom)."""
    P_ = [Vector(p) for p in pts]; n = len(P_)-1; out = []
    for i in range(m+1):
        t = i/m*n; j = min(n-1, int(t)); f = t-j; a, b, c, d = P_[max(0, j-1)], P_[j], P_[j+1], P_[min(n, j+2)]
        out.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-3*c+d-a)*f*f*f))
    return out
def eg_sweep(mb, R, pts, w, h, col=EG_WOOD, m=None, side=(0, 1, 0), ends=None):
    """Trave curva a sezione rettangolare smussata: w lungo side, h nell'altra direzione. ends = colore delle due punte verniciate."""
    m = m or L3(14, 8, 4); P_ = eg_path(pts, m); side = Vector(side); r = W_PAINT[R.randrange(len(W_PAINT))]; b = min(w, h)*.16 if C.lod == 0 else 0
    sec = [(-w/2+b, -h/2), (w/2-b, -h/2), (w/2, -h/2+b), (w/2, h/2-b), (w/2-b, h/2), (-w/2+b, h/2), (-w/2, h/2-b), (-w/2, -h/2+b)] if b else [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    n = len(sec); rings = []; D = 0
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); s_ = (side-d*side.dot(d)).normalized(); t = s_.cross(d)
        if i: D += (p-P_[i-1]).length
        g = 1+.05*n3((i*.9, w*7, h*11), 1.)
        rings.append(([p+(s_*a+t*c)*g for a, c in sec], D))
    def seg(a, b_, c_):
        vs, us, ks = [], [], []
        for i in range(a, b_+1):
            for j, p in enumerate(rings[i][0]): vs.append(p); us.append(uv(r, tri_wave(rings[i][1]*.6), .08+.84*j/(n-1))); ks.append(1.08 if sec[j][1] > 0 else .82)
        with tint(mb, c_): mb.add(vs, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(b_-a) for j in range(n)], us, ks, smooth=False)
    k = max(1, round(m*.12))
    if ends and m > 3: seg(0, k, ends); seg(k, m-k, col); seg(m-k, m, ends)
    else: seg(0, m, col)
    for i, fl in ((0, True), (m, False)):
        with tint(mb, ends or col): mb.add(rings[i][0], [tuple(range(n))[::-1] if fl else tuple(range(n))], [uv(r, .1+.1*sec[j][0]/w, .5+.4*sec[j][1]/h) for j in range(n)], [.75]*n, smooth=False)
def eg_cyl(mb, a, b, r, col, n=None, uvr=None):
    es_tube(mb, [a, b], r, col, n or L3(10, 7, 5), 1., False, True, uvr)
def eg_cloth(mb, f, us, edges, cols, sub=6, top=None, weight=None):
    """Telo a fasce: f(u, v) -> punto; edges = funzioni u -> v (confini delle fasce, v 0..1); cols = un colore per fascia, anche funzione di u."""
    o = getattr(mb, 't', None); mb.t = None; E = [lambda u: 0.]+list(edges)+[lambda u: 1.]
    top = f(.5, 0).z if top is None else top
    for b in range(len(E)-1):
        span = sum(E[b+1](u)-E[b](u) for u in (0, .25, .5, .75, 1))/5; m = max(1, math.ceil(span*L3(sub, sub*.55, sub*.3)))
        for i in range(len(us)-1):
            u0, u1 = us[i], us[i+1]; c = cols[b]; c = hx(c((u0+u1)/2) if callable(c) else c)
            for j in range(m):
                q = [(u, lerp(E[b](u), E[b+1](u), jj/m)) for u, jj in ((u0, j), (u1, j), (u1, j+1), (u0, j+1))]; vs = [f(*p) for p in q]
                if (vs[2]-vs[0]).length < 1e-4 or (vs[3]-vs[1]).length < 1e-4: continue
                uvs = [(.125, max(0, min(1, weight(*p) if weight else (top-v.z)/2))) for p, v in zip(q, vs)]
                k = .95+.09*n3((u0*5, j+b*3, 1), 1.)
                mb.add(vs, [(0, 1, 2, 3)], uvs, [tuple(min(1, z*k) for z in c)]*4, mat=3, smooth=False)
    mb.t = o
def eg_line(mb, f, pts, w, col, off=(0, -.006, 0), top=0, mat=0):
    """Tratto dipinto su una superficie f(u, v): pts in (u, v), w in unita' di (u, v); segue la curvatura."""
    o = getattr(mb, 't', None); off = Vector(off); c = hx(col); mb.t = None
    for s_, ((a, b), (c_, d)) in enumerate(zip(pts, pts[1:])):
        du, dv = c_-a, d-b; l = math.hypot(du, dv) or 1; nu_, nv_ = -dv/l*w/2, du/l*w/2; eu, ev = du/l*w*.35, dv/l*w*.35; m = max(1, int(l/L3(.09, .16, .5))); oo = off*(1+.12*(s_ % 3))
        for q in range(m):
            t0, t1 = q/m, (q+1)/m
            x0, y0 = a+du*t0-(eu if q == 0 else 0), b+dv*t0-(ev if q == 0 else 0); x1, y1 = a+du*t1+(eu if q == m-1 else 0), b+dv*t1+(ev if q == m-1 else 0)
            vs = [f(x0-nu_, y0-nv_)+oo, f(x1-nu_, y1-nv_)+oo, f(x1+nu_, y1+nv_)+oo, f(x0+nu_, y0+nv_)+oo]
            if mat == 3: mb.add(vs, [(0, 1, 2, 3)], [(.125, max(0, min(1, (top-v.z)/2))) for v in vs], [c]*4, mat=3, smooth=False)
            else:
                with tint(mb, col): mb.add(vs, [(0, 1, 2, 3)], [uv(PLASTER, .3+.2*(v.x % 1), .5) for v in vs], [1.]*4, smooth=False)
    mb.t = o
EG_PEAKS = ((0, 0), (.22, .55), (.34, .30), (.52, 1.), (.72, .28), (.83, .55), (1, 0))
def eg_mount(mb, f, u0, u1, v0, v1, w=.022, col=EG_WHITE, **k):
    """Il segno delle montagne: tre cime e un'onda sotto. v0 = base, v1 = cima."""
    eg_line(mb, f, [(lerp(u0, u1, x), lerp(v0, v1, y)) for x, y in EG_PEAKS], w, col, **k)
    if C.lod < 2: eg_line(mb, f, [(lerp(u0, u1, i/6), v0+(v0-v1)*(.22+.18*(i % 2))) for i in range(7)], w*.7, col, **k)
def eg_drape(mb, R, c, w, front, back_, col, hem=EG_WHITE, emblem=True, rz=0., depth=.10):
    """Panno steso su un piano o un bastone: c = centro del bordo, ricade davanti di front e dietro di back_."""
    with put(mb, c[0], c[1], c[2], rz):
        L = front+depth+back_; ph = R.uniform(0, 6)
        def f(u, v):
            s_ = v*L; x = (u-.5)*w*(1+.04*math.sin(v*9+ph))
            if s_ < back_: y, z = depth/2+.012, -(back_-s_)
            elif s_ < back_+depth: t = (s_-back_)/depth; y, z = depth/2*math.cos(math.pi*t), .006+.02*math.sin(math.pi*t)
            else: d = s_-back_-depth; y, z = -depth/2-.012-.018*math.sin(u*11+ph)*min(1, d*5), -d
            return Vector((x, y, z))
        side = lambda col_: (lambda u: hem if u < .08 or u > .92 else col_)
        eg_cloth(mb, f, [0, .08, .3, .5, .7, .92, 1], [lambda u: 1-.07/L], [side(col), hem], 14, weight=lambda u, v: max(0, -f(u, v).z)/2)
        if emblem: eg_mount(mb, f, .18, .82, (back_+depth+front*.68)/L, (back_+depth+front*.30)/L, .030/L, hem, mat=3, top=0)
def eg_bag(mb, R, x, y, z, r, h, col, patch=None, emblem=False, open_=False, sash=None, rz=0.):
    """Sacco di tela: pancia sformata, collo legato e bocca a ciuffo (o aperto col riso)."""
    n = L3(20, 12, 7); sd = R.uniform(0, 50)
    prof = [(0, .02), (.78, 0), (1.0, .14), (1.03, .32), (.95, .50), (.76, .66), (.46, .77), (.30, .82), (.33, .87), (.52, .96), (.30, .99), (0, .95)]
    if open_: prof = [(0, .02), (.80, 0), (1.0, .18), (1.02, .45), (.92, .66), (.80, .80), (.92, .84), (.86, .87), (.70, .83), (0, .80)]
    def S(a, t, k=1.):
        j = 0
        while j < len(prof)-2 and t > prof[j+1][1]: j += 1
        (r0, z0), (r1, z1) = prof[j], prof[j+1]; q = 0 if z1 == z0 else max(0, min(1, (t-z0)/(z1-z0))); rr = lerp(r0, r1, q)*r*(1+.11*n3((math.cos(a)*1.6, math.sin(a)*1.6, t*2+sd), 1.))*k
        return Vector((math.cos(a)*rr, math.sin(a)*rr*.86, t*h))
    with put(mb, x, y, z, rz):
        vs = []
        for j, (pr, pz) in enumerate(prof):
            for i in range(n):
                a = 2*math.pi*i/n; k = 1+.11*n3((math.cos(a)*1.6, math.sin(a)*1.6, pz*2+sd), 1.)+(.10*(i % 2)-.05 if j >= len(prof)-3 and not open_ else 0); vs.append(Vector((math.cos(a)*pr*r*k, math.sin(a)*pr*r*.86*k, pz*h)))
        es_add(mb, vs, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(prof)-1) for i in range(n)], col, smooth=True)
        if open_:
            eg_heap(mb, R, 0, 0, h*.80, r*.74, r*.62, h*.24, '#F2ECD8')
        else:
            n_ = L3(14, 10, 6)
            es_tube(mb, [(math.cos(2*math.pi*i/n_)*r*.34, math.sin(2*math.pi*i/n_)*r*.30, h*.825) for i in range(n_+1)], r*.07, EG_ROPE, L3(6, 4, 3))
            if C.lod < 2: es_tube(mb, [(0, -r*.30, h*.82), (r*.10, -r*.62, h*.72), (r*.14, -r*.78, h*.58)], r*.045, EG_ROPE, 4)
        if patch:
            us = [0, .25, .5, .75, 1]; vs = [S(-math.pi/2+(u-.5)*1.25, .60-v*.42, 1.022) for v in us for u in us]
            es_add(mb, vs, [(j*5+i, (j+1)*5+i, (j+1)*5+i+1, j*5+i+1) for j in range(4) for i in range(4)], patch, smooth=True)
            if C.lod == 0:
                st = lambda u, v: S(-math.pi/2+(u-.5)*1.25, .60-v*.42, 1.034)
                for q in (.1, .37, .63, .9):
                    for a, b in (((q, -.05), (q, .07)), ((q, .93), (q, 1.05)), ((-.04, q), (.07, q)), ((.93, q), (1.04, q))): eg_line(mb, st, [a, b], .025, '#8A6E48', off=(0, -.002, 0))
        if emblem: eg_mount(mb, lambda u, v: S(-math.pi/2+(u-.5)*1.25, .60-v*.42, 1.04), .16, .84, .66, .34, .07, EG_WHITE, off=(0, -.002, 0))
        if sash:
            st = [S(a, t, 1.045) for a, t in ((-1.65, .80), (-1.75, .62), (-1.9, .40), (-2.1, .14))]
            es_cloth(mb, R, st, r*.34, sash, top=h*.82, tail=False, sway=.004, across=(1, .1, 0))
def eg_heap(mb, R, x, y, z, rx, ry, h, col, grains=None):
    """Mucchio di riso o cereale: cupola ruvida e qualche chicco."""
    n, m = L3(20, 12, 8), L3(5, 3, 2); vs = [Vector((x, y, z+h))]
    for j in range(1, m+1):
        t = j/m
        for i in range(n):
            a = 2*math.pi*i/n; g = 1+.07*n3((i*1.3, j*2.1, rx*9), 1.); vs.append(Vector((x+math.cos(a)*rx*t*g, y+math.sin(a)*ry*t*g, z+h*(1-t**1.7)*(1+.2*n3((i*.9, j*1.7, 3), 1.)))))
    es_add(mb, vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], col, ks=[1.1]+[1.0+.1*((i*7) % 3-1) for i in range(len(vs)-1)])
    for _ in range(L3(int(rx*110) if grains is None else grains, 0, 0)):
        a, q = R.uniform(0, 6.28), R.uniform(0, .95); eg_grain(mb, R, (x+math.cos(a)*rx*q, y+math.sin(a)*ry*q, z+h*(1-q**1.7)+.006), col)
def eg_grain(mb, R, p, col='#F4EEDC', s=.016):
    p = Vector(p); a = R.uniform(0, 3.14); u = Vector((math.cos(a), math.sin(a), 0))*s; v = Vector((-u.y, u.x, 0))*.45
    es_add(mb, [p+u, p+v, p-u, p-v, p+Vector((0, 0, s*.6))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], col, 1.15)
def eg_wicker(mb, p, prof, col='#D9B06A', n=None, rims=()):
    """Cesto intrecciato: superficie di rivoluzione a ondine e bordi ritorti."""
    n = n or L3(28, 16, 8); vs, us, ks = [], [], []; fine = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        m = max(1, int(abs(z1-z0)/L3(.045, .09, 1.)))
        fine += [(lerp(r0, r1, q/m), lerp(z0, z1, q/m)) for q in range(m)]
    fine.append(prof[-1])
    for j, (r, z) in enumerate(fine):
        for i in range(n):
            a = 2*math.pi*(i+.5)/n; g = 1+(.022 if (i+j) % 2 else -.012)*(C.lod == 0); vs.append(Vector(p)+Vector((r*g*math.cos(a), r*g*math.sin(a), z))); us.append(uv(WICK, tri_wave(i*.3), tri_wave(j*.23))); ks.append(1.1 if (i+j) % 2 else .80)
    with tint(mb, col): mb.add(vs, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(fine)-1) for i in range(n)], us, ks, smooth=False)
    for r, z, t in rims:
        m = L3(28, 16, 8)
        es_tube(mb, [Vector(p)+Vector((r*math.cos(2*math.pi*i/m), r*math.sin(2*math.pi*i/m), z)) for i in range(m+1)], t, '#B98C4C', L3(6, 4, 3), jit=.25)
def eg_persimmon(mb, R, p, r):
    p = Vector(p); col = R.choice(('#E2551C', '#D9481A', '#E86A20', '#CC3F18'))
    with put(mb, p.x, p.y, p.z, R.uniform(0, 90), R.uniform(-9, 9), R.uniform(-9, 9)):
        es_rev(mb, ((0, -r*.86, .65), (r*.62, -r*.78, .72), (r*.98, -r*.34, .9), (r*1.04, r*.14, 1.08), (r*.80, r*.62, 1.18), (r*.36, r*.80, 1.1), (0, r*.74, .9)), L3(12, 8, 5), col, smooth=True)
        if C.lod < 2:
            for i in range(4):
                a = i*math.pi/2; d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0))
                es_add(mb, [Vector((0, 0, r*.86)), d*r*.30+s_*r*.24+Vector((0, 0, r*.82)), d*r*.66+Vector((0, 0, r*.70)), d*r*.30-s_*r*.24+Vector((0, 0, r*.82))], [(0, 3, 2, 1)], '#66702C', 1.)
            eg_cyl(mb, (0, 0, r*.8), (0, 0, r*1.05), r*.09, '#6A5028', 5)
def eg_leaf(mb, p, d, s, col='#5E8440'):
    p, d = Vector(p), Vector(d).normalized(); a = d.orthogonal().normalized()*s*.34
    es_add(mb, [p, p+d*s*.28+a*.62, p+d*s*.62+a*.50, p+d*s*1.15, p+d*s*.62-a*.50, p+d*s*.28-a*.62], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], col, 1.)
def eg_string(mb, R, top, n, r=.085, gap=.20):
    """Filza di cachi su una corda ritorta."""
    top = Vector(top); L = gap*n+.06; es_rope(mb, [top, top+Vector((R.uniform(-.02, .02), 0, -L*.5)), top+Vector((0, 0, -L))], .014)
    for i in range(n):
        sg = -1 if i % 2 else 1; z = -.17-i*gap; p = top+Vector((sg*r*.55, R.uniform(-.03, .03), z-r*.5))
        eg_persimmon(mb, R, p, r*R.uniform(.9, 1.1)); es_knot(mb, top+Vector((0, 0, z+r*.55)), .026)
        if C.lod < 2 and i % 2 == 0: eg_leaf(mb, top+Vector((0, -.02, z+r*.6)), (-sg, -.2, -.75), r*1.35)
def eg_jar(mb, R, p, r, h, glaze, cap, stripe=EG_BLUE, net=False, emblem=False):
    """Orcio smaltato con fasce, cuffia di stoffa legata e rete di corda."""
    prof = ((0, 0), (.62, 0), (.82, .10), (1.0, .34), (1.0, .52), (.86, .70), (.60, .80), (.56, .86), (.66, .90), (0, .90))
    with put(mb, p[0], p[1], p[2]):
        es_rev(mb, [(a*r, b*h, .72+.42*b) for a, b in prof], L3(22, 14, 8), glaze, smooth=True)
        def rr(z): return next(lerp(a, c, (z-b)/(d-b)) for (a, b), (c, d) in zip(prof[1:], prof[2:]) if d > b and b <= z <= d)*r
        for z0, z1 in ((.56, .60), (.63, .645), (.14, .17)):
            es_rev(mb, ((rr(z0)+.004, z0*h, .9), (rr(z1)+.004, z1*h, 1.05)), L3(22, 14, 8), stripe, smooth=True)
        n = L3(20, 12, 8); vs, ks = [], []
        for j, (q, z) in enumerate(((0, 1.04), (.45, 1.02), (.70, .93), (.74, .86), (.88, .79))):
            for i in range(n):
                a = 2*math.pi*i/n; g = 1+(.09 if i % 2 else -.05)*(j == 4); vs.append(Vector((math.cos(a)*q*r*g, math.sin(a)*q*r*g, z*h-(.03*h*(i % 3) if j == 4 else 0)))); ks.append((1.15, 1.1, 1., .75, 1.)[j]*(.94 if i % 2 else 1.04))
        es_add(mb, vs, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(4) for i in range(n)], cap, ks=ks, smooth=True)
        es_tube(mb, [(math.cos(2*math.pi*i/n)*r*.75, math.sin(2*math.pi*i/n)*r*.75, h*.865) for i in range(n+1)], r*.045, EG_ROPE, L3(6, 4, 3))
        if C.lod < 2:
            es_knot(mb, (r*.1, -r*.76, h*.865), r*.10, EG_TEAL); es_tassel(mb, R, (r*.16, -r*.90, h*.84), h*.16, r*.09, '#B8955A')
        if net and C.lod < 2:
            def S(a, z): return Vector((math.cos(a)*(rr(z)+.008), math.sin(a)*(rr(z)+.008), z*h))
            for i in range(8):
                for sg in (-1, 1): es_tube(mb, [S(2*math.pi*i/8+sg*q*.60, lerp(.14, .74, q)) for q in (0, .25, .5, .75, 1)], r*.022, EG_ROPE, L3(5, 3, 3))
            for z in (.14, .74): es_tube(mb, [S(2*math.pi*i/16, z) for i in range(17)], r*.026, EG_ROPE, 4)
        if emblem: eg_mount(mb, lambda u, v: Vector((math.cos(-math.pi/2+(u-.5)*1.7)*(rr(.60-v*.34)+.008), math.sin(-math.pi/2+(u-.5)*1.7)*(rr(.60-v*.34)+.008), (.60-v*.34)*h)), .1, .9, .75, .2, .07, EG_WHITE, off=(0, -.001, 0))
def eg_basket(mb, R, p, r, h, heap=None, col='#D4AC66'):
    eg_wicker(mb, p, ((0, 0), (r*.86, .005), (r, h*.5), (r*1.04, h)), col, L3(20, 12, 8), rims=((r*1.05, h, r*.09), (r*.9, h*.06, r*.06)))
    if heap: eg_heap(mb, R, p[0], p[1], p[2]+h*.80, r*.94, r*.94, r*.55, heap, grains=12)
def eg_crate(mb, R, x, y, z, s, h, rz=0.):
    """Cassa di assi con telaio e croce sul fronte."""
    def asse(c, size, col): es_block(mb, R, c, size, col, jit=.04, bev=0, r=W_PAINT[1], k=R.uniform(.9, 1.1))
    with put(mb, x, y, z, rz):
        asse((0, 0, h/2), (s-.04, s-.04, h-.02), '#6E4C32')
        for dx in (-1, 1):
            for dy in (-1, 1): asse((dx*(s/2-.03), dy*(s/2-.03), h/2), (.07, .07, h), '#8A5E38')
        for zz in (.04, h-.035):
            for sg in (-1, 1): asse((0, sg*(s/2-.015), zz), (s, .05, .07), '#96683E'); asse((sg*(s/2-.015), 0, zz), (.05, s-.1, .07), '#96683E')
        for sg in (-1, 1): es_bar(mb, (-s/2+.08, -s/2+.004, h/2-sg*(h/2-.09)), (s/2-.08, -s/2+.004, h/2+sg*(h/2-.09)), .06, .022+.004*sg, '#96683E')
def eg_kettle(mb, R, p, r, col, grip=EG_RED):
    """Bollitore panciuto col beccuccio e il manico ad arco."""
    with put(mb, p[0], p[1], p[2]):
        es_rev(mb, ((0, 0, .7), (r*.75, 0, .7), (r, r*.35, .85), (r*.98, r*.85, 1.1), (r*.62, r*1.22, 1.2), (r*.40, r*1.28, .8), (0, r*1.28, .8)), L3(18, 12, 8), col, smooth=True)
        es_rev(mb, ((r*.46, r*1.27, .8), (r*.42, r*1.36, 1.15), (r*.20, r*1.42, 1.1), (r*.08, r*1.44, 1.)), L3(12, 8, 6), col, smooth=True)
        es_dome(mb, (0, 0, r*1.42), r*.16, EG_RED, (0, 0, 1), 8, 1.3)
        es_tube(mb, [(-r*.85, 0, r*.55), (-r*1.35, 0, r*.80), (-r*1.55, 0, r*1.25), (-r*1.70, 0, r*1.36)], [r*.22, r*.17, r*.12, r*.10], col, L3(8, 6, 4))
        arc = [(math.cos(a)*r*.82, 0, r*1.05+math.sin(a)*r*.95) for a in [math.pi*i/10 for i in range(11)]]
        es_tube(mb, arc, r*.07, EG_BRONZE, L3(6, 4, 3)); es_tube(mb, arc[3:8], r*.12, grip, L3(8, 6, 4), jit=.15)
        for sg in (-1, 1): es_dome(mb, (sg*r*.83, -r*.02, r*1.05), r*.13, EG_BRASS, (sg, -.3, 0))
        es_ring(mb, (0, 0, r*.36), r*1.005, r*.035, EG_BRONZE, 'z', L3(18, 12, 8))
def eg_lantern(mb, R, p):
    """Lanterna quadrata di ferro col vetro acceso; p = gancio."""
    with put(mb, p[0], p[1], p[2]):
        es_ring(mb, (0, 0, -.04), .04, .010, EG_BRONZE, 'y', L3(10, 8, 6))
        es_rev(mb, ((0, -.07, 1.1), (.07, -.09, 1.), (.17, -.14, .9), (.16, -.17, .7)), 4, EG_IRON)
        es_rev(mb, ((.13, -.40, .8), (.15, -.43, 1.), (.12, -.47, .7), (0, -.47, .7)), 4, EG_IRON)
        s_ = .085
        for i in range(4):
            a = i*math.pi/2; d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0))
            es_glow(mb, [d*s_+t*sg*s_+Vector((0, 0, z)) for sg, z in ((-1, -.40), (1, -.40), (1, -.16), (-1, -.16))], [(0, 1, 2, 3)], [.5, .5, .9, .9], [(1., .72, .34)]*4)
            eg_cyl(mb, d*s_*1.04+t*s_*1.04+Vector((0, 0, -.41)), d*s_*1.04+t*s_*1.04+Vector((0, 0, -.15)), .012, EG_IRON, 4)
            if C.lod < 2: eg_cyl(mb, d*(s_+.004)+Vector((0, 0, -.40)), d*(s_+.004)+Vector((0, 0, -.16)), .006, EG_IRON, 3)
        es_tassel(mb, R, (0, 0, -.47), .09, .03)
def eg_rail(mb, R, x0, x1, z, r, y=0., col=EG_WOOD):
    """Bastone nodoso."""
    es_tube(mb, [(lerp(x0, x1, i/5), y+.008*math.sin(i*2.2), z+.008*math.sin(i*1.7)) for i in range(6)], r, col, L3(10, 7, 5), smooth=False, r=W_PAINT[2], jit=.10, seed=3)
# ---------- tavola 142
def eg_minijar(mb, p, r, h, glaze, cap):
    """Orcio piccolo da banco: smalto, filetto e cuffia."""
    with put(mb, p[0], p[1], p[2]):
        n = L3(10, 8, 6)
        es_rev(mb, ((r*.66, 0, .72), (r, h*.36, .95), (r*.90, h*.66, 1.05), (r*.58, h*.84, 1.1), (r*.62, h*.9, .8)), n, glaze, smooth=True)
        es_rev(mb, ((r*1.005, h*.50, .9), (r*.975, h*.57, 1.)), n, '#3E6A8E', smooth=True)
        es_rev(mb, ((r*.76, h*.84, .75), (r*.70, h*.95, 1.), (r*.34, h*1.04, 1.15), (0, h*1.05, 1.1)), n, cap, smooth=True)
def eg_minibasket(mb, R, p, r, h, heap=None, col='#D4AC66'):
    with put(mb, p[0], p[1], p[2]):
        es_rev(mb, ((r*.86, 0, .7), (r, h*.5, 1.), (r*1.04, h, 1.15), (r*.92, h*.96, .7), (0, h*.7, .6)), L3(12, 10, 8), col, r=WICK)
        es_ring(mb, (0, 0, h), r*1.02, r*.08, '#B98C4C', 'z', L3(12, 10, 8))
        if heap: eg_heap(mb, R, 0, 0, h*.80, r*.94, r*.94, r*.55, heap, grains=0)
def mountain_market_stall(R):
    """Banco del mercato: tetto d'ardesia innevato, tenda a strisce, banco su conci con panni e merci, casse e cuscino."""
    global C
    mb = MB(); full = C; low = LodCfg(max(1, full.lod)); tiny = LodCfg(2)                                          # low = minuteria: maglia da LOD 1 anche da vicino
    for x in (-1.62, 1.62):
        for y in (-.62, .70):
            es_wood(mb, R, (x, y, 1.40), (.17, .17, 2.75), EG_WOOD, 2, bev=.022)
            C = low; es_lash(mb, (x, y, 2.22), 'z', .11, .11, 5, .028); C = full
            if y < 0: es_beam2(mb, R, (x, y-.06, 1.55), (x, -1.22, 2.28), .09, .10, EG_WOOD)
        es_wood(mb, R, (x, .04, 2.56), (.15, 2.05, .15), EG_WOOD, 1)
        es_wood(mb, R, (x, .04, 2.95), (.12, .12, .70), EG_WOOD, 2)
        for sg in (-1, 1): eg_sweep(mb, R, [(x*1.14, sg*1.27+.04, 2.50), (x*1.14, .04-sg*.16, 3.56)], .13, .14, EG_WOOD, 2, side=(1, 0, 0))
        es_snow(mb, R, (x*1.14, .04, 3.50), .16)
        es_plate(mb, R, (x*1.19, -1.19, 2.54), (.05, .14, .16), EG_BRONZE)
    for y in (-.62, .70): es_wood(mb, R, (0, y, 2.50), (3.55, .13, .14), EG_WOOD, 0)
    es_wood(mb, R, (0, .04, 3.34), (3.6, .12, .13), EG_WOOD, 0)
    for sg in (-1, 1):                                                                             # tetto: assito e lastre sfalsate
        P_ = lambda x, v, lift=0.: Vector((x, .04+sg*lerp(1.28, 0, v), lerp(2.55, 3.40, v)+lift-.05*math.sin(v*3.14)))
        es_add(mb, [P_(x, v, -.02) for v in (0, .5, 1) for x in (-1.80, 1.80)], [(0, 1, 3, 2), (2, 3, 5, 4)], '#38404E', .8)
        rows, cols_ = L3(5, 4, 3), L3(9, 7, 3)
        for row in range(rows):
            v0, v1 = row/rows, min(1, (row+1.25)/rows); w = 3.66/cols_; off = (row % 2)*.5
            for j in range(-1 if off else 0, cols_):
                a, b = max(-1.83, -1.83+(j+off)*w), min(1.83, -1.83+(j+off+1)*w)
                if b-a < .08: continue
                col = R.choice(ES_STONES+('#5F7090',)); k = R.uniform(.80, 1.05); lf = R.uniform(.045, .065)
                top = [P_(a+.006, v0, lf), P_(b-.006, v0, lf+R.uniform(-.008, .008)), P_(b-.006, v1, .012), P_(a+.006, v1, .012)]
                es_add(mb, top+[p-Vector((0, 0, .04)) for p in top], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], col, ks=[k*1.1, k*1.1, k*.9, k*.9]+[k*.55]*4, r=R.choice(S_PAINT))
        for i in range(L3(5, 4, 3)): es_snow(mb, R, P_(R.uniform(-1.7, 1.7), R.uniform(.72, .98), .06), R.uniform(.10, .22))
    for i in range(10): es_block(mb, R, (-1.62+i*.36, .04, 3.45), (.37, .17, .10), ES_STONES[i % 3], bev=0, r=S_PAINT[0])
    for i in range(L3(5, 4, 3)): es_snow(mb, R, (-1.5+i*.72, .04, 3.50), R.uniform(.10, .18))
    def aw(u, v):                                                                                  # tenda a strisce, smerlata
        return Vector((lerp(-1.42, 1.72, u), lerp(-.95, -1.72, v), lerp(2.48, 2.08, v)-.09*math.sin(math.pi*v)*(.7+.3*math.sin(u*9.4))))
    us = [0, .04, .09, .2, .3, .4, .5, .6, .7, .8, .91, .96, 1]; stripe = lambda mid: (lambda u: EG_RED if u < .04 or u > .96 else EG_TEAL if u < .09 or u > .91 else mid)
    eg_cloth(mb, aw, us, [lambda u: .50, lambda u: .56, lambda u: .92], [stripe(EG_CREAM), stripe(EG_RED), stripe(EG_BLUE), stripe(EG_TEAL)], 9, weight=lambda u, v: v*.18)
    def val(u, v): return aw(u, 1)+Vector((0, -.015*v, -v*(.15+.07*abs(math.sin(u*math.pi*7)))))
    eg_cloth(mb, val, [i/28 for i in range(29)], [lambda u: .7], [EG_BLUE, EG_TEAL], 3, weight=lambda u, v: .18+v*.12)
    eg_rail(mb, R, -1.60, 1.90, 2.06, .045, -1.72)
    for c, z in enumerate((.11, .34, .55)):                                                        # zoccolo di conci
        h = .24 if c < 2 else .18; x = -1.62
        while x < 1.55:
            w = min(R.uniform(.34, .56), 1.62-x); es_slate(mb, R, (x+w/2, -.78, z), (w-.012, .30, h), R.uniform(-2, 2), jit=.07, bev=0); x += w
        for sx in (-1.64, 1.64):
            y = -.62
            while y < .70:
                w = min(R.uniform(.36, .55), .78-y); es_slate(mb, R, (sx, y+w/2, z), (.28, w-.012, h), R.uniform(-2, 2), jit=.07, bev=0); y += w
    for i, (y, d) in enumerate(((-.86, .24), (-.62, .24), (-.39, .22))): es_wood(mb, R, (0, y, .76+.004*i), (3.62, d-.008, .12), '#96683E', 0, bev=.016)
    for sx in (-1.62, 1.62): es_wood(mb, R, (sx, .28, .765), (.36, 1.15, .11), '#96683E', 1, bev=.016); es_plate(mb, R, (sx*1.10, -.99, .76), (.12, .05, .15), EG_BRONZE, rivets=((0, -.03, 0),))
    for i, x in enumerate((-.9, 0, .9)): es_moss(mb, R, (x+R.uniform(-.3, .3), -.94, .28+.1*i), .07)
    for k, (y, h) in enumerate(((-.55, .30), (-.85, .15))): es_slate(mb, R, (-2.02, y, h/2), (.42, .34, h), 3*k, jit=.06)
    for x, w, fr, col, em in ((-1.22, .48, .34, EG_TEAL, True), (-.68, .34, .30, EG_CREAM, False), (.30, .72, .58, EG_BLUE, True), (.98, .46, .44, EG_RED, False), (1.42, .30, .28, EG_CREAM, False)):
        eg_drape(mb, R, (x, -.87, .83+R.uniform(0, .006)), w, fr, .06, col, emblem=em, depth=.25)
    zt = .822; C = low                                                                             # merci
    eg_minibasket(mb, R, (-1.38, -.56, zt), .21, .11, '#F1EAD4'); eg_minibasket(mb, R, (-1.38, -.56, zt+.11), .18, .10, '#F1EAD4')
    eg_minibasket(mb, R, (-.98, -.74, zt), .20, .10, '#EBD6B4')
    with put(mb, -.40, -.68, zt):
        eg_minibasket(mb, R, (0, 0, 0), .28, .07, col='#A87844')
        C = tiny
        for dx, dy, dz in ((-.15, -.06, 0), (0, -.12, 0), (.15, -.05, 0), (-.08, .08, 0), (.09, .09, 0), (-.04, -.02, .09), (.07, .0, .085)): eg_persimmon(mb, R, (dx, dy, .09+dz), .075)
        C = low
    eg_minibasket(mb, R, (.10, -.66, zt), .15, .09, '#8EAA52')
    with put(mb, .55, -.66, zt):
        eg_heap(mb, R, 0, 0, 0, .24, .17, .09, '#EAD9AA', grains=0)
        for i in range(L3(14, 7, 3)):
            a = R.uniform(0, 3.14); es_tube(mb, [(math.cos(a+t*2.2)*R.uniform(.08, .2), math.sin(a+t*2.2)*R.uniform(.06, .13), .05+.05*math.sin(t*3.14)) for t in (0, .33, .66, 1)], .008, '#F0E0B0', L3(4, 3, 3))
    es_block(mb, R, (-.55, -.25, zt+.12), (.46, .36, .24), '#3E4048', jit=.05, bev=.07, r=S_PAINT[1])
    es_glow(mb, [(-.55+dx, -.445, zt+dz) for dx, dz in ((-.10, .03), (.10, .03), (.07, .14), (0, .17), (-.07, .14))], [(0, 1, 2, 3, 4)], [.4, .4, .8, 1., .8], [(1., .55, .2)]*5)
    C = tiny; eg_kettle(mb, R, (-.55, -.25, zt+.245), .14, '#4A4C56', '#3A3A42'); C = low
    for x, y, r, h, g, cap in ((.95, -.34, .12, .28, '#4E9478', EG_RED), (1.24, -.40, .14, .34, '#D8D2C0', EG_RED), (1.46, -.62, .10, .22, '#4E9478', EG_CREAM), (.68, -.30, .09, .20, '#D8D2C0', EG_TEAL)):
        eg_minijar(mb, (x, y, zt), r, h, g, cap)
    for i, (x, y) in enumerate(((1.05, -.68), (1.25, -.74), (.85, -.56))):
        with put(mb, x, y, 0):
            for k in range(2+i % 2): es_rev(mb, ((0, zt+k*.052, .7), (.07, zt+k*.052, .8), (.085, zt+k*.052+.048, 1.1), (0, zt+k*.052+.04, .6)), L3(12, 9, 6), ('#C9C3B2', '#8E9AAE')[(i+k) % 2])
    es_wood(mb, R, (-1.87, -.45, 2.40), (.42, .07, .07), EG_WOOD, 0)                              # stendardo sul fianco
    def bf(u, v): return Vector((-2.05+.36*u, -.50-.012*math.sin(v*7), 2.36-.78*v))
    eg_cloth(mb, bf, [0, .12, .5, .88, 1], [lambda u: .05, lambda u: .86+.14*(1-abs(2*u-1))-.07], [EG_RED, lambda u: EG_RED if u < .12 or u > .88 else EG_TEAL, EG_RED], 9, top=2.38)
    eg_mount(mb, bf, .2, .8, .55, .30, .035, EG_WHITE, mat=3, top=2.38, off=(0, -.008, 0))
    C = low; eg_string(mb, R, (-1.40, -.80, 2.44), 4, .082, .175); C = full
    es_wood(mb, R, (-.98, -.74, 2.42), (.07, .34, .07), EG_WOOD, 1); eg_lantern(mb, R, (-.98, -.88, 2.39))
    C = low
    eg_crate(mb, R, -.95, -1.22, 0, .50, .42, 7); eg_crate(mb, R, .72, -1.18, 0, .46, .40, -5); eg_crate(mb, R, -1.98, .30, 0, .44, .50, 3)
    eg_wicker(mb, (2.06, -.62, 0), ((0, 0), (.22, 0), (.28, .15), (.27, .36)), rims=((.28, .36, .028), (.23, .02, .02)))
    C = tiny
    for dx, dy in ((-.08, 0), (.08, .04), (.0, -.09)): eg_bag(mb, R, 2.06+dx, -.62+dy, .28, .11, .24, '#C9B48A')
    C = low; eg_kettle(mb, R, (1.92, -1.02, 0), .17, '#A0603A', EG_BRONZE)
    C = full
    def cu(u, v):
        t = (u-.5)*2; s_ = (v-.5)*2; k = max(0, 1-t*t)**.35*max(0, 1-s_*s_)**.35
        return Vector((1.42+t*.30*(1-.08*(1-s_*s_))+s_*.05, -1.42+s_*.24-t*.04, .03+.13*k))
    eg_cloth(mb, cu, [0, .06, .2, .35, .5, .65, .8, .94, 1], [lambda u: .1, lambda u: .9], [EG_TEAL]*3, 10, top=0)
    eg_mount(mb, cu, .2, .8, .34, .66, .05, EG_WHITE, off=(0, 0, .006))
    es_anchor(mb, R, (0, 0, .02))
    return mb, [((-1.82, -.95, -.2), (1.80, -.25, .86)), ((-1.80, -.25, -.2), (-1.45, .85, .80)), ((1.45, -.25, -.2), (1.80, .85, .80)), ((-1.73, .60, .8), (-1.52, .80, 2.6)), ((1.52, .60, .8), (1.73, .80, 2.6)), ((-2.22, -1.02, -.2), (-1.81, -.38, .30)), ((-1.20, -1.47, -.2), (-.70, -.97, .42)), ((.49, -1.41, -.2), (.95, -.95, .40))]
def mountain_steamer_oven(R):
    """Forno di pietra col fuoco nell'arco, piano di ardesia e torre di vaporiere di bambu'."""
    mb = MB()
    for c, z in enumerate((.11, .32, .53, .72)):
        h = .22 if c < 3 else .17
        for side, ln, off in ((0, 1.36, .50), (1, 1.36, .50), (2, .78, .57), (3, .78, .57)):
            s_ = -ln/2
            while s_ < ln/2-.02:
                w = min(R.uniform(.28, .46), ln/2-s_)
                if ln/2-s_-w < .14: w = ln/2-s_
                m = s_+w/2; s_ += w
                if side == 0 and c < 3:
                    a, b = m-w/2, m+w/2
                    for a_, b_ in ((a, min(b, -.04)), (max(a, .50), b)):
                        if b_-a_ > .05: es_slate(mb, R, ((a_+b_)/2, -off+.02, z), (b_-a_-.012, .26, h), 0, jit=.06)
                    continue
                p, sz = {0: ((m, -off+.02, z), (w-.012, .26, h)), 1: ((m, off-.02, z), (w-.012, .26, h)), 2: ((-off, m, z), (.26, w-.012, h)), 3: ((off, m, z), (.26, w-.012, h))}[side]
                es_slate(mb, R, p, sz, R.uniform(-2, 2), jit=.06)
    es_block(mb, R, (.23, -.12, .32), (.56, .40, .60), '#241A18', jit=0, bev=0, r=S_PAINT[0], k=.6)
    es_glow(mb, [(.23+x, -.335, z) for x, z in ((-.21, .09), (.21, .09), (.19, .36), (.11, .48), (0, .52), (-.11, .48), (-.19, .36))], [tuple(range(7))], [.45, .45, .5, .2, .1, .2, .5], [(1., .55, .2)]*7)
    es_flame(mb, R, (.23, -.39, .10), .30, .12)
    for i in range(9):
        a = math.pi*(i+.5)/9; es_block(mb, R, (.23-math.cos(a)*.30, -.54, .32+math.sin(a)*.28), (.11, .16, .13), '#A8603C', ry=math.degrees(a)-90, jit=.05, r=S_PAINT[2], k=1.)
    for sg in (-1, 1):
        for z in (.10, .23): es_block(mb, R, (.23+sg*.31, -.54, z), (.11, .16, .12), '#A8603C', jit=.05, r=S_PAINT[2], k=.95)
    es_plate(mb, R, (.23, -.63, .62), (.12, .05, .11), EG_BRONZE, rivets=((0, -.03, 0),))
    es_slate(mb, R, (.23, -.66, .04), (.66, .26, .09), 0, jit=.04)
    eg_cyl(mb, (-.14, -.66, .14), (.50, -.67, .13), .028, EG_BRONZE, 8); es_dome(mb, (-.14, -.66, .14), .045, EG_BRASS, (-1, 0, 0))
    for x in (-.34, .34): es_block(mb, R, (x, 0, .86), (.70, 1.14, .10), '#56627A', jit=.025, bev=.025, r=S_PAINT[2], k=.95)
    es_ring(mb, (-.06, .02, .925), .46, .045, '#3E4250', 'z', L3(24, 16, 10))
    for k in range(3):                                                                             # tre piani di vaporiere e coperchio
        z = .93+k*.155
        with put(mb, -.06, .02, z, k*23):
            es_rev(mb, ((.40, 0, .75), (.41, .14, 1.05), (.385, .15, .7), (0, .148, .6)), L3(28, 18, 10), ('#E2B868', '#D6A956', '#EAC274')[k])
            for zz in (.022, .128): es_ring(mb, (0, 0, zz), .41, .017, '#A8742E', 'z', L3(28, 18, 10))
            if C.lod < 2:
                for i in range(8): a = i*math.pi/4; es_block(mb, R, (math.cos(a)*.412, math.sin(a)*.412, .075), (.012, .05, .12), '#A87838', math.degrees(a), jit=0, bev=0, r=W_PAINT[1])
    with put(mb, -.06, .02, 1.40):                                                                  # coperchio di bambu' chiaro a corone
        es_rev(mb, ((.41, 0, .9), (.34, .05, 1.1), (.335, .046, .75), (.18, .085, 1.15), (.175, .08, .75), (0, .095, 1.05)), L3(28, 18, 10), '#E0B564')
        for rr, zz, t_ in ((.41, .0, .022), (.20, .086, .012)): es_ring(mb, (0, 0, zz), rr, t_, '#A8742E', 'z', L3(28, 18, 10))
    es_tube(mb, [(-.19, .02, 1.48), (-.13, .02, 1.53), (.01, .02, 1.53), (.07, .02, 1.48)], .018, '#8A5E30', L3(6, 4, 3))
    with put(mb, .50, .28, .91):
        es_rev(mb, ((0, 0, .8), (.11, 0, .8), (.11, .26, 1.1), (.125, .27, 1.2), (.11, .31, .9), (0, .33, 1.)), L3(14, 10, 6), '#9A7A36'); es_dome(mb, (0, 0, .32), .035, EG_IRON, (0, 0, 1))
        for zz in (.05, .22): es_ring(mb, (0, 0, zz), .112, .009, EG_BRONZE, 'z', L3(14, 10, 6))
    for y in (-.26, -.16): eg_cyl(mb, (.30, y, .93), (.66, y+.14, .93), .018, EG_BRASS, 6); es_ring(mb, (.69, y+.155, .93), .028, .009, EG_BRASS, 'z', 8)
    eg_drape(mb, R, (-.47, -.62, .915), .34, .46, .10, EG_TEAL, depth=.10)          # davanti ai conci: niente pietre che bucano il panno
    for x, y, z, s_ in ((-.62, -.52, .03, .12), (.66, -.5, .05, .10), (-.66, .2, .30, .07), (.6, .55, .45, .08)): es_moss(mb, R, (x, y, z), s_)
    es_grass(mb, R, [(-.75, -.45), (.78, -.3), (-.7, .55)], .8)
    return mb, [((-.70, -.66, -.2), (.70, .58, .92)), ((-.50, -.42, .92), (.40, .46, 1.55))]
def mountain_rice_sacks(R):
    """Sacchi di riso rattoppati, cassetta colma, paletta col riso sparso e ciotola."""
    mb = MB()
    eg_bag(mb, R, -.52, .28, 0, .30, .80, '#B4966A', patch='#4E8E78', rz=12)
    eg_bag(mb, R, .10, .46, 0, .33, 1.02, '#A89070', patch='#6A84A8', emblem=True)
    eg_bag(mb, R, .68, .20, 0, .32, .82, '#B9A076', patch='#5A78A6', emblem=True, rz=-10)
    eg_bag(mb, R, .14, -.10, 0, .33, .66, '#C2A87C', patch='#5F86A8', emblem=True, open_=True)
    eg_bag(mb, R, .88, -.30, 0, .19, .42, '#B09264')
    with put(mb, -.56, -.14, 0, -8):
        es_block(mb, R, (0, 0, .16), (.52, .42, .30), '#6E4428', jit=.0, bev=.015, r=W_PAINT[1], k=.9)
        for sg in (-1, 1): es_wood(mb, R, (0, sg*.21, .34), (.58, .06, .07), '#8A5832', 0, bev=.012); es_wood(mb, R, (sg*.26, 0, .34), (.06, .36, .07), '#8A5832', 1, bev=.012)
        for sx in (-1, 1):
            for sy in (-1, 1): es_wood(mb, R, (sx*.255, sy*.205, .17), (.06, .06, .34), '#7A4C2C', 2, bev=.008)
        eg_heap(mb, R, 0, 0, .31, .23, .18, .07, '#F0E6CC')
    with put(mb, -.20, -.52, .05, 28, 0, -6):
        vs = [Vector((x, math.cos(a)*w, .10-math.sin(a)*w*.75)) for x, w in ((-.28, .10), (-.10, .14), (.10, .13), (.24, .07)) for a in [math.pi*i/8 for i in range(9)]]
        es_add(mb, vs, [(j*9+i, j*9+i+1, (j+1)*9+i+1, (j+1)*9+i) for j in range(3) for i in range(8)], '#96602E', ks=[.8+.35*(i % 9 in (0, 8)) for i in range(36)], r=W_PAINT[2])
        es_add(mb, vs[:9], [tuple(range(9))], '#7A4A24', .8)
        es_tube(mb, [(-.27, 0, .08), (-.38, 0, .09), (-.47, 0, .10)], [.035, .032, .042], '#8A5830', L3(8, 6, 4))
        eg_heap(mb, R, .02, 0, .05, .24, .11, .09, '#F4EEDA')
        eg_heap(mb, R, .34, 0, -.045, .24, .18, .05, '#F4EEDA', grains=30)
    with put(mb, .42, -.56, 0):
        es_rev(mb, ((0, 0, .7), (.11, 0, .7), (.12, .03, .9), (.21, .10, 1.1), (.215, .14, 1.2), (.185, .135, .7), (0, .11, .6)), L3(18, 12, 8), '#8A6030', smooth=True)
        es_ring(mb, (0, 0, .09), .20, .012, '#3E6A8E', 'z', L3(18, 12, 8))
        eg_heap(mb, R, 0, 0, .12, .18, .18, .09, '#F4EEDA')
    for i in range(L3(46, 14, 0)): eg_grain(mb, R, (R.uniform(-.55, .75), R.uniform(-.85, -.55), .008), '#EFE8D2', .02)
    es_grass(mb, R, [(-1.0, .1), (1.05, .1), (.4, .85)], .7)
    return mb, [((-.90, -.38, -.2), (-.28, .60, .75)), ((-.28, -.42, -.2), (.45, .78, 1.0)), ((.45, -.45, -.2), (1.06, .50, .80))]
def mountain_persimmon_strings(R):
    """Bastone con ghiera di bronzo e quattro filze di cachi a seccare; cappio in punta. Origine = mezzeria del bastone."""
    mb = MB()
    es_tube(mb, [(-.80, 0, -.06), (-.3, 0, -.015), (.35, 0, .0), (.95, 0, .075)], [.052, .048, .042, .036], '#8A6440', L3(12, 8, 5), smooth=False, r=W_PAINT[2], jit=.08)
    eg_cyl(mb, (-.90, 0, -.072), (-.74, 0, -.052), .068, EG_BRONZE, L3(14, 10, 6)); es_ring(mb, (-.76, 0, -.055), .068, .012, EG_BRASS, 'x', L3(14, 10, 6)); es_dome(mb, (-.90, 0, -.072), .04, EG_BRASS, (-1, 0, -.12))
    for x, n, gap in ((-.54, 3, .235), (-.18, 4, .215), (.20, 4, .215), (.55, 3, .255)):
        z = -.06+.075*(x+.80)/1.3-.01
        es_lash(mb, (x, 0, z+.01), 'x', .052, .052, 3, .014)
        eg_string(mb, R, (x, -.01, z-.05), n, .105, gap)
    es_lash(mb, (.84, 0, .064), 'x', .045, .045, 3, .014)
    es_tube(mb, [(.86, -.03, .02), (.90, -.04, -.14), (.875, -.04, -.26), (.84, -.04, -.15), (.855, -.03, .0)], .015, EG_ROPE, L3(6, 4, 3))
    es_anchor(mb, R, (0, 0, -.01))
    return mb, []
def mountain_noodle_rack(R):
    """Cavalletto ad A per stendere la pasta: tre bastoni, matasse che pendono, panno verde e cesto sul ripiano."""
    mb = MB()
    for x in (-.78, .78):
        eg_sweep(mb, R, [(x*1.06, -.58, 0), (x*.99, .10, 1.95)], .085, .085, '#7E5634', 2, side=(1, 0, 0))
        eg_sweep(mb, R, [(x*1.02, .58, 0), (x*.95, -.10, 1.95)], .085, .085, '#7E5634', 2, side=(1, 0, 0))
        es_lash(mb, (x*.99, 0, 1.66), 'x', .10, .10, 4, .020)
        for y, z in ((-.29, .86), (-.47, .32), (.47, .32)): es_lash(mb, (x*(1.04-.03*z), y, z), 'z', .062, .062, 3, .018)
        es_wood(mb, R, (x*1.04, 0, .32), (.07, .98, .08), EG_WOOD, 1)
    for y, z in ((-.10, 1.69), (.12, 1.52), (-.30, .90)): eg_rail(mb, R, -.98, .98, z, .034, y)
    for y in (-.36, -.12, .12, .36): es_wood(mb, R, (0, y, .345), (1.62, .19, .035), '#96704A', 0, bev=.008)
    def strands(y, z, x0, x1, L, n):
        o = getattr(mb, 't', None); mb.t = None
        for i in range(n):
            x = lerp(x0, x1, (i+R.uniform(.2, .8))/n); l = L*R.uniform(.78, 1.04); w = (x1-x0)/n*.66; col = hx(R.choice(('#F1E2B4', '#EAD7A4', '#F6EAC4', '#E4CE98')))
            for sg, ln in ((-1, l), (1, l*.45)):
                pts = [(x, y, z+.038), (x, y+sg*.042, z+.012), (x+R.uniform(-.012, .012), y+sg*(.046+R.uniform(0, .02)), z-ln*.5), (x+R.uniform(-.025, .025), y+sg*(.04+R.uniform(0, .02)), z-ln)]
                if C.lod == 2: pts = pts[1:]
                for a, b in zip(pts, pts[1:]):
                    mb.add([Vector((a[0]-w/2, a[1], a[2])), Vector((a[0]+w/2, a[1], a[2])), Vector((b[0]+w/2, b[1], b[2])), Vector((b[0]-w/2, b[1], b[2]))], [(0, 1, 2, 3)], [(.125, max(0, (z-q[2])*.25)) for q in (a, a, b, b)], [col]*4, mat=3, smooth=False)
        mb.t = o
    strands(-.10, 1.69, -.68, .70, .74, L3(46, 26, 9)); strands(.12, 1.52, -.66, .60, .66, L3(28, 16, 6)); strands(-.30, .90, -.45, .02, .48, L3(18, 10, 4))
    eg_drape(mb, R, (.40, -.30, .915), .52, .50, .28, EG_TEAL, depth=.085)
    eg_basket(mb, R, (-.20, -.03, .36), .29, .09)
    eg_heap(mb, R, -.20, -.03, .41, .26, .26, .08, '#EAD9AA', grains=0)
    for i in range(L3(16, 8, 3)):
        a = R.uniform(0, 6.28); es_tube(mb, [(-.20+math.cos(a+t*2.6)*(.08+.012*i), -.03+math.sin(a+t*2.6)*(.07+.01*i), .44+.05*math.sin(t*3.14)) for t in (0, .33, .66, 1)], .008, '#F2E4B8', L3(4, 3, 3))
    es_grass(mb, R, [(-.9, -.55), (.9, .55)], .7)
    return mb, [((-.90, -.60, -.2), (-.70, .60, 1.9)), ((.70, -.60, -.2), (.90, .60, 1.9)), ((-.70, -.45, .28), (.70, .45, .46))]
def mountain_tea_tray(R):
    """Vassoio del te' lobato: teiera di smalto verde col manico rosso, bollitore rosso, quattro tazze e tovagliolo. Da posare su banchi o stuoie."""
    mb = MB(); n = L3(32, 20, 10)
    def lob(k, z, l): return [(Vector((math.cos(2*math.pi*i/n)*.52*k*(1+.05*math.cos(8*math.pi*i/n)), math.sin(2*math.pi*i/n)*.40*k*(1+.05*math.cos(8*math.pi*i/n)), z)), l) for i in range(n)]
    loops = [lob(.90, 0, .55), lob(1.0, .03, .7), lob(1.0, .085, 1.15), lob(.92, .09, 1.05), lob(.88, .058, .7), lob(.02, .058, .9)]
    es_add(mb, [p for l in loops for p, _ in l], [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(loops)-1) for i in range(n)], '#7E6440', ks=[k for l in loops for _, k in l], r=W_PAINT[1])
    zt = .060
    eg_kettle(mb, R, (-.12, .09, zt), .17, '#3E8E72', EG_RED)
    eg_mount(mb, lambda u, v: Vector((-.12+math.cos(-math.pi/2+(u-.5)*1.6)*.176, .09+math.sin(-math.pi/2+(u-.5)*1.6)*.176, zt+.145-v*.09)), .1, .9, .78, .15, .10, EG_WHITE, off=(0, -.001, 0))
    with put(mb, .28, .10, zt):
        es_rev(mb, ((0, 0, .7), (.10, 0, .7), (.108, .03, 1.1), (.10, .05, .9), (.10, .21, 1.1), (.115, .23, 1.2), (.09, .25, .8), (0, .25, .9)), L3(16, 12, 8), '#B53A20')
        for zz in (.04, .21): es_ring(mb, (0, 0, zz), .108, .012, EG_BRASS, 'z', L3(16, 12, 8))
        es_rev(mb, ((.09, .25, .9), (.05, .285, 1.1), (0, .29, 1.1)), L3(12, 8, 6), '#3E8E72'); es_dome(mb, (0, 0, .28), .025, EG_BRASS, (0, 0, 1))
        es_tube(mb, [(-.10, 0, .22), (-.07, 0, .34), (0, 0, .37), (.07, 0, .34), (.10, 0, .22)], .013, EG_BRONZE, L3(6, 4, 3))
        es_plate(mb, R, (0, -.108, .13), (.04, .015, .07), EG_BRASS)
    for i, (x, y) in enumerate(((-.27, -.17), (-.04, -.24), (.20, -.22), (.10, -.06))):
        z = zt+(.008 if i == 2 else 0)
        with put(mb, x, y, z):
            es_rev(mb, ((0, 0, .7), (.055, 0, .7), (.070, .025, .9), (.074, .10, 1.1), (.064, .103, 1.2), (.058, .085, .5), (0, .075, .6)), L3(16, 12, 7), '#D8CFB8', smooth=True)
            es_ring(mb, (0, 0, .048), .0735, .008, '#3E6A8E', 'z', L3(16, 12, 7)); es_ring(mb, (0, 0, .022), .069, .007, '#A84428', 'z', L3(16, 12, 7))
        if i in (2, 3): eg_cyl(mb, (x, y, z+.09), (x+.11, y+.03, z+.17), .008, '#9A9488', 5)
    def nap(u, v):
        p = Vector((.27, -.23, 0))+Vector(((u-.5)*.30-(v-.5)*.10, (v-.5)*.24+(u-.5)*.08, 0))
        r = math.hypot(p.x/.52, p.y/.40); p.z = max(.012, .105+.006*math.sin(u*9+v*5)-max(0, r-1.02)*.45)
        return p
    eg_cloth(mb, nap, [0, .08, .25, .5, .75, .92, 1], [lambda u: .08, lambda u: .9], [EG_TEAL]*3, 7, top=.105)
    eg_mount(mb, nap, .2, .8, .38, .66, .05, EG_WHITE, off=(0, 0, .005))
    es_anchor(mb, R, (0, 0, .01))
    return mb, [((-.54, -.42, -.05), (.54, .42, .09))]
# ---------- tavola 143
def mountain_haul_sled(R):
    """Slitta da carico: due pattini curvi con le punte rosse, traverse a piolo, centine incrociate, pianale di assi e staffe di ferro blu."""
    mb = MB()
    for y in (-.56, .56):
        eg_sweep(mb, R, [(-1.55, y, .36), (-1.15, y, .22), (-.3, y, .13), (.55, y, .13), (1.05, y, .16), (1.50, y, .24)], .17, .22, '#86603C', ends='#DC4418')
        for x, z in ((-1.02, .22), (-.05, .15), (.66, .15)):
            es_block(mb, R, (x, y, z), (.20, .21, .26), EG_IRON, jit=.03, bev=.025, r=S_PAINT[2], k=1.)
            sg = -1 if y < 0 else 1
            for dz in (.06, -.06): es_dome(mb, (x, y+sg*.105, z+dz), .026, EG_BRASS, (0, sg, 0))
            es_dome(mb, (x, y, z+.13), .030, EG_BRASS, (0, 0, 1))
    for x, z in ((-1.02, .22), (-.05, .15), (.66, .15)):
        eg_cyl(mb, (x, -.86, z), (x, .86, z), .072, '#8E6A44', L3(12, 8, 6), W_PAINT[2])
        for sg in (-1, 1): es_ring(mb, (x, sg*.675, z), .078, .022, EG_RED, 'y', L3(12, 8, 6))
    for sg in (-1, 1):
        eg_sweep(mb, R, [(-1.38, sg*.50, .36), (-.90, sg*.32, .58), (-.30, sg*.12, .62), (.20, -sg*.14, .50), (.55, -sg*.34, .26)], .12, .13+.008*sg, '#96704A')
    eg_sweep(mb, R, [(-1.40, -.52, .38), (-1.45, -.2, .52), (-1.45, .2, .52), (-1.40, .52, .38)], .13, .12, EG_WOOD, side=(1, 0, 0))
    es_wood(mb, R, (-.62, 0, .40), (.13, 1.02, .13), EG_WOOD, 1)
    for y in (-.36, .36): es_wood(mb, R, (-.62, y, .30), (.11, .11, .22), '#7A5234', 2)
    eg_sweep(mb, R, [(-.40, -.17, .53), (-.38, -.02, .70), (-.36, .17, .53)], .16, .05, '#A8845C', L3(8, 6, 3), side=(1, 0, 0))
    for i in range(5):
        y = -.44+i*.22; es_wood(mb, R, (1.00+R.uniform(-.04, .03), y, .295+R.uniform(-.004, .004)), (1.00, .205, .06), ('#8E6C48', '#9A7A52', '#86603C')[i % 3], 0, bev=.014)
        if i in (0, 4): es_wood(mb, R, (1.46, y, .297), (.12, .21, .068), '#DC4418', 0, 0., 4, .022)
    es_block(mb, R, (.66, 0, .345), (.13, 1.16, .035), '#8A6A38', jit=.02, bev=.01, r=PLASTER, k=1.)
    for i in range(5): es_dome(mb, (.66, -.44+i*.22, .36), .026, EG_BRASS, (0, 0, 1))
    for x, y, col in ((-.60, -.56, EG_TEAL), (.34, -.56, EG_RED)):
        for k in range(3): es_tube(mb, [(x+k*.035, y+math.cos(a)*.105, .135+math.sin(a)*.135) for a in [2*math.pi*i/12 for i in range(13)]], .018, col, L3(6, 4, 3), jit=.2)
        es_knot(mb, (x+.035, y-.12, .17), .035, col)
        es_tube(mb, [(x+.035, y-.12, .17), (x+.05, y-.135, .09)], .012, col, 4); es_tassel(mb, R, (x+.05, y-.135, .095), .06, .028, col)
    es_grass(mb, R, [(-1.3, -.75), (1.3, .75), (0, .8)], .6)
    return mb, [((-1.55, -.68, -.05), (.55, .68, .45)), ((.55, -.68, -.05), (1.55, .68, .34))]
def eg_wrap(mb, a, b, r, k=7, cols=(EG_RED, EG_TEAL)):
    """Legatura colorata sul manico."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); m = k if C.lod == 0 else 3
    for i in range(m):
        q = a.lerp(b, i/max(1, m-1)); es_tube(mb, [q+(s_*math.cos(2*math.pi*j/10)+t*math.sin(2*math.pi*j/10))*r for j in range(11)], (b-a).length/k*.55, cols[0] if i < 2 or i > m-3 else cols[1], L3(5, 3, 3))
def eg_blade(mb, pts, t, col='#5C6C8C'):
    """Lama di ferro battuto: lastra nel piano xz."""
    with put(mb, 0, -t/2, 0): es_poly(mb, pts, t, col)
def eg_hook(mb, s):
    es_ring(mb, (0, 0, 0), s*.20, s*.07, EG_IRON, 'y', L3(10, 8, 6))
    es_tube(mb, [(0, 0, -s*.2), (0, 0, -s*.62), (s*.12, 0, -s*.92), (s*.36, 0, -s*.92), (s*.50, 0, -s*.70), (s*.45, 0, -s*.50)], [s*.08, s*.09, s*.10, s*.09, s*.06, s*.02], EG_IRON, L3(8, 5, 4))
def mountain_tool_block(R):
    """Angolo degli attrezzi: ceppo con la scure piantata, martello a becco, rastrelliera di scalpelli, fune arrotolata e ganci di ferro."""
    mb = MB(); n = L3(18, 12, 8)
    with put(mb, -.55, 0, 0):
        es_rev(mb, ((.40, -.02, .65), (.36, .06, .8), (.33, .30, .95), (.34, .56, 1.05), (.31, .58, .9)), n, '#6E4E36', r=W_PAINT[3])
        es_rev(mb, ((.31, .58, .9), (.02, .592, 1.0)), n, '#C79C68', r=ENDS[0])
        for q in (.10, .20): es_ring(mb, (0, 0, .589), q, .006, '#96704A', 'z', n)
    with put(mb, -.62, -.04, .55, 0, 0, -28):                                                       # scure: testa piantata, manico in alto a destra
        eg_blade(mb, [(-.02, -.06), (.12, -.04), (.14, .16), (.26, .22), (.22, .40), (-.20, .38), (-.24, .20), (-.04, .15)], .065)
        es_line(mb, [(-.21, .37), (.21, .39)], .022, -.037, '#B8C4D8')
        es_tube(mb, [(-.02, 0, .12), (.30, 0, .13), (.60, 0, .12), (.86, 0, .15)], [.038, .034, .036, .048], '#8E6238', L3(10, 7, 5), r=W_PAINT[2])
        eg_cyl(mb, (.04, 0, .13), (.20, 0, .132), .052, EG_RED)
        for x in (.04, .20): es_ring(mb, (x, 0, .131), .052, .012, EG_BRASS, 'x', L3(10, 8, 6))
        es_dome(mb, (-.04, 0, .12), .055, EG_BRASS, (-1, 0, 0))
        eg_wrap(mb, (.62, 0, .125), (.78, 0, .14), .045)
        es_tube(mb, [(.66, -.05, .11), (.66, -.07, -.04), (.70, -.07, -.02), (.69, -.05, .09)], .009, EG_TEAL, 4); es_tassel(mb, R, (.66, -.07, -.03), .07, .025, EG_RED)
    with put(mb, -.02, -.34, 0, 0, 0, 12):                                                          # martello a becco appoggiato al ceppo
        es_tube(mb, [(0, 0, .12), (0, 0, .40), (.01, 0, .66), (.0, 0, .80)], [.038, .034, .040, .062], '#8E6238', L3(10, 7, 5), r=W_PAINT[2])
        es_block(mb, R, (.0, 0, .09), (.17, .15, .17), '#525E78', jit=.06, bev=.035, r=S_PAINT[2], k=1.)
        es_block(mb, R, (.12, 0, .09), (.09, .10, .11), '#525E78', jit=.06, bev=.02, r=S_PAINT[2], k=1.1)
        eg_blade(mb, [(-.40, .015), (-.08, .04), (-.08, .16), (-.22, .14)], .07, '#56648A')
        es_line(mb, [(-.39, .02), (-.20, .135)], .016, -.040, '#B8C4D8')
        eg_cyl(mb, (0, 0, .175), (0, 0, .24), .058, EG_BRONZE); es_dome(mb, (0, -.075, .09), .028, EG_BRASS)
        eg_wrap(mb, (0, 0, .52), (.006, 0, .62), .041, 5, (EG_TEAL, EG_TEAL))
    for x in (.25, 1.25):                                                                           # rastrelliera: cinque scalpelli
        es_wood(mb, R, (x, .14, .42), (.11, .12, .86), '#7E5634', 2); es_slate(mb, R, (x, .14, .05), (.24, .40, .12), R.uniform(-8, 8))
    es_wood(mb, R, (.75, .14, .74), (1.22, .14, .12), EG_WOOD, 0); es_wood(mb, R, (.75, .14, .34), (1.04, .10, .08), EG_WOOD, 0)
    for i in range(5):
        x = .39+i*.18; w = .035+.011*i; y = .04; z0 = .22+.02*(i % 2)
        es_bar(mb, (x, y, .48), (x, y, .66), .02, .02, EG_IRON)
        with put(mb, 0, y, 0): es_poly(mb, [(x-w/2, z0), (x+w/2, z0), (x+w*.42, .46), (x+.012, .52), (x-.012, .52), (x-w*.42, .46)], .016, '#66789A')
        es_line(mb, [(x-w/2, z0+.015), (x+w/2, z0+.015)], .016, y-.003, '#C4CEDE')
        es_tube(mb, [(x, y, .65), (x, y, .72), (x, y, .86), (x, y, .92)], [.032, .030, .040, .030], '#86562E', L3(10, 7, 5), r=W_PAINT[2])
        eg_wrap(mb, (x, y, .665), (x, y, .72), .034, 4); es_dome(mb, (x, y, .92), .030, EG_BRASS, (0, 0, 1))
    for k in range(4):                                                                              # fune arrotolata e ganci
        m = L3(24, 16, 8)
        es_tube(mb, [(1.42+math.cos(2*math.pi*i/m)*(.25-.012*k)+.015*k, -.22+math.sin(2*math.pi*i/m)*(.19-.01*k), .035+k*.052+.006*math.sin(i*1.9+k)) for i in range(m+1)], .030, ('#D9C294', '#CDB486')[k % 2], L3(7, 5, 3), jit=.22, seed=k)
    eg_wrap(mb, (1.62, -.30, .13), (1.66, -.18, .13), .095, 5, (EG_ROPE, EG_ROPE))
    es_tube(mb, [(1.18, -.30, .06), (.98, -.44, .03), (.82, -.46, .03)], .024, '#D9C294', L3(7, 5, 3), jit=.2)
    for x, y, s_, rz in ((.78, -.46, .24, -3), (.45, -.56, .20, -8), (.95, -.68, .18, 3), (1.45, -.60, .22, -2)):
        with put(mb, x, y, .025, rz*8, 90, 0): eg_hook(mb, s_)
    for x, y, a in ((.20, -.66, .3), (1.20, -.74, -.2)):
        d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, .03)); s_ = Vector((-d.y, d.x, 0)); eg_cyl(mb, p, p+d*.22, .026, EG_IRON, 8); eg_cyl(mb, p+d*.23-s_*.07, p+d*.23+s_*.07, .030, EG_IRON, 8)
    es_grass(mb, R, [(-1.0, -.1), (-.3, .38), (1.6, .2), (.6, .35)], .8)
    return mb, [((-.95, -.40, -.2), (-.20, .40, .80)), ((.18, .04, -.2), (1.32, .30, .95))]
# ---------- tavola 145
def eg_bucket(mb, R, x, y, z, r, h, lid=False):
    with put(mb, x, y, z):
        n = L3(18, 14, 8)
        for i in range(n):
            a0, a1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n-.012; k = R.uniform(.8, 1.1); top = h+R.uniform(-.008, .012)
            vs = [Vector((math.cos(a)*rr, math.sin(a)*rr, zz)) for a in (a0, a1) for rr, zz in ((r*.88, 0), (r, top), (r*.89, top), (r*.80, .05))]
            es_add(mb, vs, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], R.choice(('#8A5C38', '#94663E', '#7E5232')), k, r=W_PAINT[i % 4])
        for zz in (h*.14, h*.86): es_rev(mb, ((r*(.88+.12*(zz-.035)/h)+.008, zz-.035, .9), (r*(.88+.12*(zz+.035)/h)+.012, zz+.035, 1.1)), L3(22, 14, 8), EG_IRON, smooth=True)
        es_rev(mb, ((r*.99, h*.50, .8), (r*1.03, h*.56, 1.15), (r*.99, h*.60, .85), (r*1.04, h*.66, 1.1), (r*.99, h*.71, .8)), L3(22, 14, 8), EG_TEAL, smooth=True)
        k = Vector((-r*.62, -r*.84, h*.62)); es_knot(mb, k, .045, EG_TEAL); es_tassel(mb, R, k+Vector((0, -.02, -.02)), .12, .040, '#B8B478')
        if lid:
            es_rev(mb, ((r*1.0, h, .8), (r*.98, h+.045, 1.15), (0, h+.055, 1.05)), L3(22, 14, 8), '#8A5C38', r=ENDS[1])
            eg_bag(mb, R, .02, -.02, h+.05, .12, .14, '#D8CCB0', sash=EG_TEAL)
        else:
            es_rev(mb, ((r*.89, h*.82, .6), (r*.3, h*.822, 1.), (0, h*.823, 1.2)), L3(22, 14, 8), '#4A6A7E', smooth=True)
        for sg in (-1, 1): es_wood(mb, R, (sg*r*.95, 0, h+.02), (.06, .11, .16), '#8A5C38', 2)
        es_tube(mb, [(-r*.95, 0, h+.06), (-r*.45, 0, h+.24), (0, 0, h+.33), (r*.45, 0, h+.24), (r*.95, 0, h+.06)], .020, EG_ROPE, L3(7, 5, 3), jit=.2)
def mountain_water_yoke(R):
    """Bilanciere da spalla posato su un palo a forcella, coi due mastelli legati di verde appena sopra terra."""
    mb = MB()
    es_wood(mb, R, (0, 0, .56), (.13, .13, 1.16), '#7A5234', 2)
    for sg in (-1, 1): es_wood(mb, R, (0, sg*.085, 1.18), (.11, .05, .20), '#7A5234', 2)
    es_stone_foot(mb, R, 0, 0, .42, .40, .24)
    eg_sweep(mb, R, [(-1.10, 0, 1.13), (-.92, 0, 1.19), (-.55, 0, 1.13), (-.15, 0, 1.22), (.20, 0, 1.20), (.60, 0, 1.28), (.95, 0, 1.25), (1.08, 0, 1.31)], .10, .095, '#86582F')
    for x, z in ((-.70, 1.145), (.55, 1.275)):
        es_block(mb, R, (x, 0, z), (.12, .125, .12), EG_IRON, jit=.02, bev=.02, r=S_PAINT[2], k=1.); es_dome(mb, (x, -.062, z), .024, EG_BRASS)
    for x in (-.06, .06): es_lash(mb, (x, 0, 1.21), 'x', .065, .065, 2, .016)
    for x, z, h, r, lid in ((-.90, 1.185, .50, .30, True), (.90, 1.265, .46, .27, False)):
        es_lash(mb, (x, 0, z), 'x', .062, .062, 3, .016); zr = z-.16
        es_ring(mb, (x, 0, zr), .055, .016, EG_BRONZE, 'y', L3(12, 8, 6)); es_rope(mb, [(x, 0, z-.06), (x, 0, zr+.05)], .018)
        zb = .08; top = zb+h+.33
        es_rope(mb, [(x, 0, zr-.05), (x, 0, top)], .020); es_knot(mb, (x, 0, top), .038)
        eg_bucket(mb, R, x, 0, zb, r, h, lid)
    es_grass(mb, R, [(-1.2, .2), (1.2, -.2), (.25, .3)], .7)
    return mb, [((-1.20, -.30, -.2), (-.60, .30, .65)), ((-.22, -.20, -.2), (.22, .20, 1.3)), ((.63, -.27, -.2), (1.17, .27, .60))]
def eg_roll(mb, R, a, b, r, col, tie=EG_ROPE):
    """Fagotto arrotolato con le spirali alle teste e due legature."""
    a, b = Vector(a), Vector(b); d = b-a; x = d.normalized()
    es_tube(mb, [a, a+d*.08, a+d*.5, a+d*.92, b], [r*.86, r, r*.96, r*1.02, r*.86], col, L3(16, 10, 6), jit=.07)
    s_ = x.orthogonal().normalized(); t = x.cross(s_)
    if C.lod == 0:
        for p, o in ((a, -x), (b, x)): es_tube(mb, [p+o*.006+(s_*math.cos(i*.55)+t*math.sin(i*.55))*r*.80*(1-i/34) for i in range(30)], r*.05, '#8A7A60', 4)
    if tie:
        for q in (.24, .76): es_tube(mb, [a+d*q+(s_*math.cos(2*math.pi*i/12)+t*math.sin(2*math.pi*i/12))*r*1.07 for i in range(13)], r*.09, tie, L3(6, 4, 3))
def mountain_red_chest(R):
    """Baule rosso a coperchio bombato: cantonali blu, ferri di bronzo, cinghie verdi, anello di chiusura, toppe e panno arrotolato."""
    mb = MB(); X, Y, H = .70, .38, .62; zb = .06
    es_block(mb, R, (0, 0, zb+H/2), (2*X-.06, 2*Y-.06, H-.03), '#AA3214', jit=0, bev=.01, r=W_PAINT[1], k=.9)
    for i in range(6):
        x = -X+.08+(i+.5)*(2*X-.16)/6
        for sg in (-1, 1): es_wood(mb, R, (x, sg*(Y-.018), zb+H/2), ((2*X-.16)/6-.006, .045, H-.10), '#E04A1A' if i % 2 else '#CC3C16', 2, chips=3 if sg < 0 else 0, bev=.008)
    for sg in (-1, 1):
        es_wood(mb, R, (sg*(X-.02), 0, zb+H/2), (.05, 2*Y-.14, H-.08), '#CC3C16', 1, chips=2, bev=.008)
        for sy in (-1, 1):
            es_wood(mb, R, (sg*(X-.04), sy*(Y-.04), zb+H/2), (.11, .11, H), '#DC4418', 2, 0., 4, .022)
            for z in (zb+.07, zb+H-.07):
                es_block(mb, R, (sg*(X-.035), sy*(Y-.032), z), (.135, .12, .13), EG_BRONZE, jit=.02, bev=.012, r=PLASTER, k=1.)
                es_dome(mb, (sg*(X-.05), sy*(Y+.028), z), .022, EG_BRASS, (0, sy, 0))
            es_block(mb, R, (sg*(X-.10), sy*(Y-.09), .035), (.18, .16, .075), '#6A2C18', jit=.03, bev=.02, r=W_PAINT[1])
    for z in (zb+.035, zb+H-.02):
        for sg in (-1, 1): es_wood(mb, R, (0, sg*(Y-.006), z), (2*X-.14, .055, .075), '#DC4418', 0, 0., 6, .022); es_wood(mb, R, (sg*(X-.006), 0, z), (.055, 2*Y-.14, .075), '#DC4418', 1, 0., 3, .022)
    z0 = zb+H+.022; rise = .27; m = L3(10, 7, 4)
    def arc(t, k=1.): return (-(Y+.012*k)*math.cos(t*math.pi), z0+(rise+.012*k)*math.sin(t*math.pi)**.75)
    def strip(x0, x1, col, k=0., r=W_PAINT[1], ks=1.):
        vs = []
        for i in range(m+1):
            y, z = arc(i/m, k); vs += [Vector((x0, y, z)), Vector((x1, y, z))]
        es_add(mb, vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m)], col, ks=[ks*(.92+.2*math.sin(math.pi*(i//2)/m)) for i in range(2*m+2)], r=r)
    for i in range(6): a = -X+i*2*X/6; strip(a+.004, a+2*X/6-.004, '#E04A1A' if i % 2 else '#CC3C16', (i % 2)*.3)
    strip(-X, X, '#6A2414', -1.0, ks=.7)
    for sg in (-1, 1):
        strip(sg*X-.075, sg*X+.075, EG_IRON, 1.4, r=S_PAINT[2])
        vs = [Vector((sg*(X+.004), *arc(i/m, 1.))) for i in range(m+1)]
        es_add(mb, vs, [tuple(range(len(vs))) if sg < 0 else tuple(range(len(vs)))[::-1]], '#C23814', .85, r=W_PAINT[1])
        strip(sg*.42-.055, sg*.42+.055, EG_WOOD if sg < 0 else EG_TEAL, 2.0)
        for t in (.10, .32, .68, .90):
            y, z = arc(t, 2.3); es_dome(mb, (sg*X, y, z), .022, EG_BRASS, (0, y*.6, z-z0+.05)); es_dome(mb, (sg*.42, y, z), .018, EG_BRASS, (0, y*.6, z-z0+.05))
        es_plate(mb, R, (sg*.42, -Y-.022, z0+.005), (.14, .03, .16), EG_BRONZE, rivets=((-.04, -.02, .05), (.04, -.02, .05), (-.04, -.02, -.05), (.04, -.02, -.05)))
        es_tube(mb, [(sg*(X+.01), -.17, zb+.43), (sg*(X+.09), -.11, zb+.30), (sg*(X+.10), .11, zb+.30), (sg*(X+.01), .17, zb+.43)], .028, EG_ROPE, L3(8, 6, 4), jit=.2)
        for y in (-.17, .17): es_plate(mb, R, (sg*(X+.012), y, zb+.44), (.03, .09, .09), EG_BRONZE)
    es_wood(mb, R, (0, 0, z0+rise+.028), (2*X-.10, .10, .035), EG_WOOD, 0, bev=.008)
    strip(.07, .20, EG_TEAL, 2.6)
    es_cloth(mb, R, [(.135, -Y-.015, z0+.10), (.135, -Y-.05, z0-.03), (.13, -Y-.05, zb+H-.20)], .11, EG_TEAL, top=z0+.1, tail=False, sway=.008, across=(1, 0, 0))
    es_knot(mb, (.13, -Y-.065, zb+H-.20), .05, EG_TEAL); es_tassel(mb, R, (.13, -Y-.075, zb+H-.24), .14, .042, '#C9B886')
    es_plate(mb, R, (.02, -Y-.040, zb+H-.11), (.18, .035, .26), EG_BRONZE, rivets=((-.06, -.022, .09), (.06, -.022, .09), (-.06, -.022, -.09), (.06, -.022, -.09)))
    es_ring(mb, (.02, -Y-.078, zb+H-.20), .070, .016, '#5A4424', 'y', L3(16, 10, 6)); es_dome(mb, (.02, -Y-.058, zb+H-.12), .035, EG_BRASS)
    for x, z, s_ in ((-.50, zb+.24, .13), (-.22, zb+.14, .11), (.42, zb+.36, .10)):
        es_plate(mb, R, (x, -Y-.008, z), (s_, .008, s_*1.05), '#A8744A')
        if C.lod == 0:
            for q in (-.3, 0, .3):
                es_line(mb, [(x+q*s_, z-s_*.6), (x+q*s_, z+s_*.6)], .008, -Y-.016, '#D8B888'); es_line(mb, [(x-s_*.6, z+q*s_), (x+s_*.6, z+q*s_)], .008, -Y-.018, '#D8B888')
    zc = z0+rise+.085
    eg_roll(mb, R, (-.52, -.08, zc), (-.12, -.04, zc), .075, '#E8E2D2', tie=None)
    es_cloth(mb, R, [(-.02, .0, zc-.02), (-.04, -.20, zc-.035), (-.05, -.32, zc-.16), (-.05, -.40, zc-.27)], .26, EG_TEAL, top=zc, tail=False, sway=.006, across=(1, .1, 0))
    es_grass(mb, R, [(-.82, -.3), (.84, .2), (.1, .48)], .7)
    return mb, [((-.82, -.42, -.2), (.82, .42, .98))]
def mountain_pack_frame(R):
    """Gerla a telaio carica: fagotti, cassetta rossa, rotolo di stuoia, borsa verde, bottiglia e spallacci bianchi e verdi."""
    mb = MB()
    for x in (-.40, .40):
        eg_sweep(mb, R, [(x, .06, .02), (x*.94, .10, .75), (x*.90, .08, 1.62)], .09, .10, '#7E5432', side=(1, 0, 0))
        es_wood(mb, R, (x, -.12, .075), (.11, .74, .09), '#7E5432', 1)
        es_wood(mb, R, (x, -.20, .29), (.09, .58, .07), EG_WOOD, 1)
        es_wood(mb, R, (x, -.46, .17), (.07, .07, .26), EG_WOOD, 2)
        es_beam2(mb, R, (x, -.30, .10), (x*.96, .07, .62), .07, .08, EG_WOOD)
        es_tube(mb, [(x, -.47, .12), (x, -.56, .14), (x, -.56, .22)], .018, EG_BRONZE, L3(6, 4, 3))
        es_lash(mb, (x*.92, .09, 1.40), 'z', .068, .072, 4, .014)
    for z, w in ((1.52, .98), (1.14, .84), (.60, .84)): es_wood(mb, R, (0, .09, z), (w, .065, .085), EG_WOOD, 0)
    for y in (-.40, -.24, -.08): es_wood(mb, R, (0, y, .34), (.90, .12, .035), '#96704A', 0, bev=.008)
    eg_roll(mb, R, (-.48, -.22, .49), (.50, -.20, .49), .135, '#D6CCB4')
    es_block(mb, R, (0, -.17, .77), (.74, .34, .27), EG_RED, jit=.015, bev=.025, r=W_PAINT[1], k=1.)
    es_block(mb, R, (0, -.17, .84), (.755, .355, .025), '#8E2A14', jit=0, bev=0, r=W_PAINT[1])
    es_chips(mb, R, (0, -.17, .77), (.74, .34, .27), 0, 10)
    for x in (-.34, -.19, .19, .34): es_block(mb, R, (x, -.348, .77), (.045, .015, .28), EG_BRONZE, jit=0, bev=0, r=PLASTER)
    for x in (-.34, .34):
        for z in (.67, .87): es_dome(mb, (x, -.36, z), .018, EG_BRASS)
    es_plate(mb, R, (0, -.355, .815), (.07, .02, .09), EG_BRASS)
    eg_roll(mb, R, (-.38, -.14, 1.05), (.42, -.14, 1.04), .14, '#566C96')
    eg_roll(mb, R, (-.44, -.13, 1.36), (.40, -.15, 1.38), .19, '#DDD4BE')
    for x in (-.14, .16):
        es_tube(mb, [(x, .05, 1.63), (x, -.14, 1.585), (x, -.335, 1.39), (x, -.30, 1.16), (x, -.29, 1.05), (x, -.365, .90), (x, -.37, .64), (x, -.37, .49), (x, -.26, .34)], .014, EG_ROPE, L3(6, 4, 3), jit=.2)
    eg_bag(mb, R, -.48, -.20, .44, .13, .34, '#4E8E6E', patch='#62A486')
    es_tassel(mb, R, (-.48, -.33, .66), .09, .03, '#B8955A')
    es_rope(mb, [(-.48, -.17, .76), (-.40, .03, 1.30)], .014)
    with put(mb, -.50, -.46, 0):
        es_rev(mb, ((0, 0, .7), (.085, 0, .7), (.095, .04, 1.), (.095, .22, 1.1), (.04, .29, 1.), (.035, .34, .9), (0, .34, .9)), L3(14, 10, 6), '#4A6490', smooth=True)
        es_rev(mb, ((.04, .34, .9), (.042, .39, 1.1), (0, .39, 1.)), 8, EG_WOOD); es_ring(mb, (0, 0, .20), .097, .012, EG_ROPE, 'z', 12); es_ring(mb, (0, 0, .29), .045, .012, EG_ROPE, 'z', 10)
    es_rope(mb, [(-.50, -.50, .29), (-.44, -.30, .70)], .012)
    for x in (-.25, .25):                                                                           # spallacci sul dorso (+Y)
        es_cloth(mb, R, [(x, .10, 1.55), (x*1.1, .34, 1.66), (x*1.3, .48, 1.45), (x*1.35, .46, 1.05), (x*1.2, .34, .72), (x, .14, .60)], .12, EG_CREAM, top=1.66, tail=False, stripes=(EG_TEAL, EG_CREAM, EG_CREAM, EG_TEAL, EG_CREAM), sway=.004, across=(1, 0, 0), m=L3(14, 9, 5))
        es_ring(mb, (x*1.35, .46, 1.03), .045, .012, EG_BRONZE, 'x', L3(10, 8, 6))
    es_rope(mb, [(-.34, .47, 1.08), (.34, .47, 1.08)], .014)
    es_grass(mb, R, [(-.65, .1), (.65, -.3), (.1, .55)], .6)
    return mb, [((-.62, -.55, -.2), (.56, .20, 1.60))]
def mountain_glazed_jars(R):
    """Tre orci smaltati con cuffie di stoffa, rete di corda sul grande e una rete stesa a terra."""
    mb = MB()
    eg_jar(mb, R, (-.34, -.08, 0), .38, .82, '#D2CCBA', '#D8CCAE', stripe='#5A7896', net=True)
    eg_jar(mb, R, (.20, .40, 0), .39, 1.00, '#BCC4C0', '#4A6490', stripe='#3E6A8E')
    eg_jar(mb, R, (.62, -.06, 0), .25, .58, '#C8CCBA', '#4E9072', stripe='#5A7896')
    es_plate(mb, R, (-.10, -.41, .28), (.09, .02, .14), '#6AA086')
    def o(u, v): return Vector((.20+u*.62-v*.12, -.62+v*.36+u*.05, .03+.20*v*v*u+.008*math.sin(u*11+v*7)))
    k = L3(7, 5, 3)-1
    for i in range(k+1):
        for a, b in (((i/k, 0), (min(1, i/k+.5), 1)), ((i/k, 0), (max(0, i/k-.5), 1))):
            es_tube(mb, [o(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for t in (0, .33, .66, 1)], .012, EG_ROPE, L3(5, 3, 3))
    es_tube(mb, [o(u, v) for u, v in ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5), (0, 0))], .022, '#B88C50', L3(7, 5, 3), jit=.2)
    es_grass(mb, R, [(-.75, -.2), (.95, .1), (-.2, .6)], .7)
    return mb, [((-.70, -.44, -.2), (.02, .28, .80)), ((-.18, .04, -.2), (.58, .78, 1.0)), ((.38, -.30, -.2), (.86, .18, .58))]
# ---------- tavola 149
def eg_finial(mb, p):
    with put(mb, p[0], p[1], p[2]): es_rev(mb, ((.07, 0, .8), (.095, .03, 1.1), (.055, .07, .8), (.085, .13, 1.0), (.0, .24, 1.2)), L3(8, 6, 4), EG_RED)
def mountain_blue_awning(R):
    """Tettoia di tela blu: due pali coi puntali rossi, telo che scende sul bastone davanti, greca rossa e verde, toppe e nappe."""
    mb = MB()
    for x in (-1.55, 1.25):
        es_wood(mb, R, (x, .55, 1.36), (.12, .12, 2.72), '#7E5432', 2); eg_finial(mb, (x, .55, 2.72))
        es_wood(mb, R, (x, .55, .06), (.13, 1.0, .11), '#7E5432', 1)
        for sg in (-1, 1): es_beam2(mb, R, (x, .55+sg*.44, .10), (x, .55+sg*.05, .66), .075, .08, EG_WOOD)
        es_lash(mb, (x, .55, .66), 'z', .085, .085, 4, .018); es_lash(mb, (x, .55, 2.52), 'z', .085, .085, 4, .018)
    eg_rail(mb, R, -1.82, 1.55, 2.54, .055, .50, '#7E5432')
    eg_rail(mb, R, -.45, 1.95, .98, .055, -1.22, '#7E5432')
    for x, bx in ((-.15, -1.55), (1.62, 1.25)):
        es_beam2(mb, R, (bx, .50, .30), (x, -1.22, .96), .085, .08, EG_WOOD)
        es_lash(mb, (x, -1.22, .98), 'x', .07, .07, 4, .016)
    def f(u, v):
        x = lerp(lerp(-1.48, -.35, v**.8), lerp(1.18, 1.82, v), u)
        if v <= .84:
            t = v/.84; y = lerp(.46, -1.24, t); z = lerp(2.50, 1.035, t)-.46*math.sin(math.pi*t)*(.55+.45*math.sin(math.pi*u))+.13*math.sin(u*25+t*3)*math.sin(math.pi*t)**.6+.04*math.sin(t*17+u*5)*math.sin(math.pi*t)
        else:
            t = (v-.84)/.16; y = -1.24-.10*math.sin(t*1.8); z = 1.035-.34*t-.10*math.sin(u*25+3)**2*t; y += .07*math.sin(u*25+3)*t
        return Vector((x, y, z))
    def step(base, a): return lambda u: base+a*(0 if (u*3) % 1 < .25 else .5 if (u*3) % 1 < .42 else 1 if (u*3) % 1 < .75 else .5)
    wg = lambda u, v: .30*math.sin(math.pi*min(1, v/.9))+max(0, v-.84)*1.5
    eg_cloth(mb, f, [i/48 for i in range(49)], [step(.66, .075), step(.69, .075), step(.79, .075), step(.83, .075), lambda u: .965], [EG_BLUE, EG_WHITE, EG_RED, EG_WHITE, EG_TEAL, EG_WHITE], 14, weight=wg)
    for u0, v0, w, h, col in ((.06, .34, .20, .12, EG_TEAL), (.72, .46, .18, .11, '#C8C0B0')):
        g = lambda u, v, u0=u0, v0=v0, w=w, h=h: f(u0+u*w+v*.03, v0+v*h)
        eg_cloth(mb, lambda u, v: g(u, v)+Vector((0, -.008, .012)), [0, .5, 1], [], [col], 5, weight=lambda u, v: wg(u0+u*w, v0+v*h))
        if C.lod == 0:
            for q in (.1, .35, .6, .85):
                for a, b in (((q, -.07), (q, .10)), ((q, .90), (q, 1.07)), ((-.05, q), (.08, q)), ((.92, q), (1.05, q))): eg_line(mb, g, [a, b], .03, '#B89868', off=(0, -.012, .018))
    es_cloth(mb, R, [(1.70, -1.20, 1.0), (1.76, -1.24, .72), (1.80, -1.22, .36)], .30, EG_TEAL, top=1.0, across=(1, .2, 0))
    for x in (-1.46, 1.16): es_ring(mb, (x, .47, 2.46), .06, .016, EG_BRONZE, 'y', L3(12, 8, 6))
    for x, y, z in ((-.42, -1.28, .94), (1.86, -1.28, .92)):
        es_tube(mb, [(x, y, z), (x, y-.02, z-.34)], .022, EG_RED, L3(7, 5, 3), jit=.3)
        es_dome(mb, (x, y-.04, z-.36), .055, EG_BRONZE, (0, 0, -1), 10, 1.2); es_tassel(mb, R, (x, y-.02, z-.42), .18, .055, EG_TEAL)
    es_grass(mb, R, [(-1.8, .3), (1.5, .9), (-.2, -1.2), (1.6, -1.2)], .7)
    return mb, [((-1.68, .05, -.2), (-1.42, 1.05, 2.8)), ((1.12, .05, -.2), (1.38, 1.05, 2.8))]
def eg_hang_rail(mb, R, x0, x1, red=False):
    eg_rail(mb, R, x0, x1, 0, .042, 0, '#7E5432' if red else '#8A6E50')
    for x in (x0+.17, x1-.17): es_lash(mb, (x, 0, 0), 'x', .05, .05, 4, .014)
    if red:
        for x, sg in ((x0, -1), (x1, 1)):
            es_block(mb, R, (x+sg*.02, 0, 0), (.14, .11, .12), EG_RED, jit=.05, bev=.03, r=W_PAINT[1]); es_block(mb, R, (x+sg*.07, 0, .07), (.07, .09, .08), EG_RED, jit=.08, bev=.025, r=W_PAINT[1], ry=sg*30)
def mountain_wave_hanging(R):
    """Tappeto blu con le onde di montagna, bordo rosso e bianco, appeso a un bastone con nappe. Origine = mezzeria del bastone."""
    mb = MB(); eg_hang_rail(mb, R, -.80, .80)
    def f(u, v): return Vector(((u-.5)*1.02*(1+.03*v), -.055-.035*math.sin(u*14+.6)*(.35+.65*v)*min(1, v*5), -.03-1.62*v-(.03*math.sin(u*9))*v))
    us = [0, .035, .065]+[.065+.87*i/18 for i in range(1, 18)]+[.935, .965, 1]
    def inner(col): return lambda u: EG_WHITE if u < .035 or u > .965 else EG_RED if u < .065 or u > .935 else col
    def wave(base, ph, a=.032): return lambda u: max(.045, min(.93, base+.36*u+a*math.sin(u*19+ph)))
    eg_cloth(mb, f, us, [lambda u: .022, wave(.17, 0), wave(.205, .5), wave(.30, 1.2, .04), wave(.345, 1.7, .04), wave(.46, 2.4, .045), wave(.52, 2.9, .045), lambda u: .945, lambda u: .975],
             [EG_WHITE, inner(EG_NAVY), inner(EG_WHITE), inner(EG_BLUE), inner(EG_WHITE), inner(EG_TEAL), inner(EG_WHITE), inner('#356E82'), EG_RED, EG_WHITE], 16, top=0)
    pf = lambda u, v: f(.66+.20*u+.02*v, .66+.13*v)+Vector((0, -.008, 0))                        # toppa cucita
    eg_cloth(mb, pf, [0, .5, 1], [], ['#8E9CB4'], 4, top=0)
    if C.lod == 0:
        for q in (.15, .5, .85):
            for a, b in (((q, -.09), (q, .11)), ((q, .89), (q, 1.09)), ((-.07, q), (.09, q)), ((.91, q), (1.07, q))): eg_line(mb, pf, [a, b], .012, '#E0CFA4', off=(0, -.012, 0), mat=3, top=0)
    for sg in (-1, 1):
        x = sg*.51
        es_rope(mb, [(x*.98, -.05, -.02), (x*.98, -.01, .04), (x, .045, -.04)], .014)
        es_rope(mb, [(sg*.66, 0, -.03), (sg*.67, -.02, -.34), (sg*.665, -.02, -.52)], .016); es_tassel(mb, R, (sg*.665, -.02, -.52), .14, .042, EG_TEAL)
        es_ring(mb, (x, -.06, -1.70), .048, .013, EG_BRONZE, 'y', L3(12, 8, 6)); es_rope(mb, [(x, -.06, -1.74), (x, -.06, -1.88)], .011); es_tassel(mb, R, (x, -.06, -1.88), .15, .040, EG_TEAL)
    es_anchor(mb, R, (0, 0, -.01))
    return mb, []
def mountain_peak_quilt(R):
    """Trapunta imbottita a rombi con la cima bianca e verde e il campo rosso, appesa a un bastone dai capi rossi. Origine = mezzeria del bastone."""
    mb = MB(); eg_hang_rail(mb, R, -.90, .90, True)
    W, H = 1.40, 1.46; nq = 6
    def puff(u, v): return .040*abs(math.sin(math.pi*(u*nq+v*nq*1.04)*.5)*math.sin(math.pi*(u*nq-v*nq*1.04)*.5))**.5
    def f(u, v): return Vector(((u-.5)*W*(1+.05*v), -.05-puff(u, v)*min(1, v*8), -.05-H*v-.03*math.sin(u*7+1)*v))
    def peak(base): return lambda u: max(.04, min(.93, base+abs(u-.5)*.60-.028*(1-abs(((u*10) % 2)-1))))
    us = [0, .025, .06]+[i/24 for i in range(2, 23)]+[.94, .975, 1]
    def side(col): return lambda u: EG_WHITE if u < .025 or u > .975 else EG_BLUE if u < .06 or u > .94 else col
    sky = lambda u: EG_WHITE if u < .025 or u > .975 else EG_RED if .29 < u < .71 else EG_BLUE
    eg_cloth(mb, f, us, [lambda u: .025, peak(.36), peak(.43), peak(.52), peak(.60), peak(.69), peak(.76), lambda u: .945, lambda u: .975],
             [EG_WHITE, sky, side(EG_WHITE), side(EG_TEAL), side(EG_WHITE), side(EG_BLUE), side(EG_WHITE), side(EG_BLUE), EG_WHITE, EG_NAVY], 20, top=0)
    def diam(u, v, s_, col, lift):
        eg_cloth(mb, lambda a, b: f(u+(a-.5)*s_*2*max(.02, 1-abs(2*b-1)), v+(b-.5)*s_*1.9)+Vector((0, -lift, 0)), [0, .5, 1], [lambda a: .5], [col, col], 2, top=0)
    for u, v in ((.14, .12), (.86, .12), (.14, .34), (.86, .34), (.50, .90), (.16, .88), (.84, .88)):
        diam(u, v, .045, EG_WHITE, .014); diam(u, v, .024, EG_TEAL if v < .5 else EG_RED, .020)
    for x in (-.56, -.20, .20, .56): es_tube(mb, [(x, -.06, -.07), (x, -.055, .03), (x, .05, .01), (x, .03, -.06)], .020, EG_ROPE, L3(6, 4, 3))
    for sg in (-1, 1):
        x = sg*.75; es_rope(mb, [(x, -.03, -.66), (x+sg*.03, -.05, -.84)], .016); es_knot(mb, (x, -.07, -.66), .050); es_tassel(mb, R, (x+sg*.03, -.05, -.84), .14, .036, '#C9B886')
        es_rope(mb, [(sg*.72, -.02, -.02), (sg*.73, -.03, -.62)], .014)
    es_anchor(mb, R, (0, 0, -.01))
    return mb, []
def mountain_straw_cape(R):
    """Mantello di paglia col cappuccio, a balze sfrangiate, sul suo cavalletto."""
    mb = MB()
    es_wood(mb, R, (0, .06, .80), (.09, .09, 1.60), '#7E5432', 2)
    for a in (-90, 30, 150): a = math.radians(a); es_beam2(mb, R, (math.cos(a)*.36, .06+math.sin(a)*.36, .03), (0, .06, .34), .07, .07, EG_WOOD)
    eg_rail(mb, R, -.36, .36, 1.36, .035, .06)
    gap = .12
    def shell(z0, z1, r0, r1, n, col, k, jag):
        o = getattr(mb, 't', None); mb.t = None; c0 = hx(col)
        for i in range(n):
            a = -math.pi/2+gap/2+(2*math.pi-gap)*(i+.5)/n; w = (2*math.pi-gap)/n
            sh = R.uniform(.74, 1.16)*k; drop = R.uniform(-jag, jag*.6); lift = R.uniform(-.014, .014)
            def P_(da, t):
                r = lerp(r0, r1, t**.8)+lift*t+.028*math.sin(a*7)*t; return Vector((math.cos(a+da)*r, .04+math.sin(a+da)*r*.80, lerp(z0, z1+drop, t)))
            mb.add([P_(-w*.62, 0), P_(w*.62, 0), P_(w*.55, .62), P_(-w*.55, .62)], [(0, 3, 2, 1)], [es_uv(i), es_uv(i, 1), es_uv(i, 2), es_uv(i, 3)], [tuple(min(1, q*sh*f) for q in c0) for f in (.78, .78, 1., 1.)], mat=2, smooth=False)
            for s_ in ((-.28, .28) if C.lod == 0 else (0,)):
                ws = w*(.30 if C.lod == 0 else .56)
                vs = [P_(w*s_-ws, .60), P_(w*s_+ws, .60), P_(w*s_+R.uniform(-.01, .01), 1.0+R.uniform(-.06, .10))]
                mb.add(vs, [(0, 2, 1)], [es_uv(i, 1), es_uv(i, 2), es_uv(i, 3)], [tuple(min(1, q*sh*f) for q in c0) for f in (1., 1., 1.12)], mat=2, smooth=False)
        mb.t = o
    n = L3(70, 40, 18)
    shell(.90, .30, .34, .60, n, '#C9A85C', .92, .06)
    shell(1.18, .70, .26, .50, n, '#D6B668', 1.0, .05)
    shell(1.38, 1.02, .16, .46, n, '#DEC074', 1.06, .045)
    shell(1.48, 1.26, .12, .33, L3(52, 30, 14), '#E2C67C', 1.1, .035)
    nu, nv = L3(16, 12, 8), L3(6, 4, 3)                                                             # cappuccio: calotta aperta sul davanti
    def hd(u, v, k=1.):
        a = -math.pi/2+.80+(2*math.pi-1.60)*u
        r = (.235*math.sin(math.pi*(.55-.47*v))+.01)*k; z = 1.45+.40*v+.02*math.sin(u*9)*(1-v)
        return Vector((math.cos(a)*r, .04+math.sin(a)*r*.95+.05*v*v, z))
    for k, col, sh in ((1.0, '#D6B668', 1.0), (.90, '#6E4E28', .55)):
        vs = [hd(i/nu, j/nv, k) for j in range(nv+1) for i in range(nu+1)]
        es_add(mb, vs, [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)], col, ks=[sh*(1.1 if (v_ % 2) else .86) for v_ in range(len(vs))])
    es_tube(mb, [hd(0, j/6, 1.03) for j in range(7)]+[hd(1, 1-j/6, 1.03) for j in range(7)], .030, '#C4A256', L3(6, 4, 3), jit=.35)
    for i in range(L3(24, 12, 5)):
        a, b = R.uniform(0, 6.28), R.uniform(.06, .16); p = Vector((0, .09, 1.83))
        es_add(mb, [p+Vector((-.014, 0, 0)), p+Vector((.014, 0, 0)), p+Vector((math.cos(a)*b*.6, math.sin(a)*b*.6, R.uniform(.03, .13)))], [(0, 1, 2), (2, 1, 0)], '#DEC074', 1.05)
    k = Vector((0, -.27, 1.34)); es_knot(mb, k, .034, EG_NAVY)
    for sg in (-1, 1):
        es_tube(mb, [(sg*.14, -.15, 1.44), k, k+Vector((sg*.04, -.04, -.18)), k+Vector((sg*.05, -.08, -.30))], .012, EG_NAVY, L3(6, 4, 3))
        es_tassel(mb, R, k+Vector((sg*.05, -.08, -.30)), .08, .028, '#B8955A')
    es_plate(mb, R, (.30, -.38, .62), (.11, .012, .13), '#B89458', rz=30)
    es_grass(mb, R, [(-.5, .2), (.5, -.1)], .6)
    return mb, [((-.45, -.35, -.2), (.45, .45, 1.55))]
def mountain_parasol(R):
    """Ombrellone da mercato inclinato: otto spicchi verdi, bianchi e blu, orlo rosso a festoni, stecche, nappe e zoccolo di pietra."""
    mb = MB()
    es_stone_foot(mb, R, .0, 0, .60, .56, .34)
    a, b = Vector((0, 0, .15)), Vector((.36, -.20, 2.78)); d = (b-a).normalized()
    es_tube(mb, [a, a.lerp(b, .5), b], [.045, .042, .034], '#6E4A30', L3(10, 7, 5), r=W_PAINT[2])
    for q, col in ((.18, EG_IRON), (.45, EG_BRONZE)): es_tube(mb, [a.lerp(b, q), a.lerp(b, q+.04)], .056, col, L3(10, 7, 5))
    q = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(); o = mb.M.copy(); mb.M = o @ Matrix.Translation(b) @ q
    n = 8; RR = 1.42
    def pt(i, u, v):
        a0, a1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; p = Vector((math.cos(a0), math.sin(a0), 0)).lerp(Vector((math.cos(a1), math.sin(a1), 0)), u)
        return p*RR*v+Vector((0, 0, .10-.55*v**1.45-.045*math.sin(math.pi*u)*v))
    base = (EG_TEAL, '#4A68A0', EG_TEAL, EG_WHITE, EG_TEAL, '#4A68A0', EG_TEAL, '#4A68A0')   # verde e blu come nella tavola, un solo spicchio chiaro
    for i in range(n):
        f = lambda u, v, i=i: pt(i, u, max(.03, v))
        other = EG_WHITE if base[i] != EG_WHITE else EG_TEAL
        def zig(h, a_=.11): return lambda u: h-a_*(1-abs(2*u-1))
        eg_cloth(mb, f, [0, .06, .25, .5, .75, .94, 1], [zig(.55), zig(.68), lambda u: .93], [base[i], other, base[i], EG_RED], 9, weight=lambda u, v: .06*v)
        eg_cloth(mb, lambda u, v, i=i: pt(i, u, 1)+Vector((0, 0, -v*(.11+.05*math.sin(math.pi*u)))), [0, .25, .5, .75, 1], [lambda u: .55], [base[i], EG_RED], 2, weight=lambda u, v: .08+.1*v)
        es_tube(mb, [pt(i, 0, v)+Vector((0, 0, .008)) for v in (.03, .3, .6, 1)], .018, EG_RED, L3(6, 4, 3))
        es_tube(mb, [pt(i, 0, v)+Vector((0, 0, -.03)) for v in (.05, .4, .7, .98)], .016, '#5A3E2C', L3(6, 4, 3))
        es_bar(mb, (0, 0, -.55), pt(i, 0, .55)+Vector((0, 0, -.045)), .022, .022, '#5A3E2C')
        tip = pt(i, 0, 1)
        es_rope(mb, [tip, tip+Vector((0, 0, -.13))], .008); es_dome(mb, tip+Vector((0, 0, -.13)), .032, EG_BRONZE, (0, 0, -1), 8, 1.2); es_tassel(mb, R, tip+Vector((0, 0, -.16)), .11, .036, EG_RED if i % 3 == 0 else EG_TEAL)
    es_rev(mb, ((.075, -.58, .8), (.08, -.50, 1.1)), L3(10, 8, 6), EG_BRONZE); es_rev(mb, ((.14, .07, .8), (.09, .14, 1.15), (.02, .15, 1.)), L3(10, 8, 6), EG_TEAL)
    eg_finial(mb, (0, 0, .14)); mb.M = o
    es_grass(mb, R, [(-.5, .1), (.45, -.3)], .8)
    return mb, [((-.34, -.32, -.2), (.34, .32, .36)), ((-.08, -.18, .36), (.30, .08, 2.2))]
def mountain_sash_rolls(R):
    """Panca bassa con tre fasce arrotolate (verde a frecce, bianca, rossa) che scendono con le frange, e una pila di coperte piegate."""
    mb = MB()
    for y in (-.20, 0, .20): es_wood(mb, R, (0, y, .50), (1.56, .19, .055), EG_WOOD, 0, bev=.012)
    for x in (-.66, .66):
        es_wood(mb, R, (x, 0, .45), (.11, .62, .07), '#7A5234', 1)
        for y in (-.23, .23): es_wood(mb, R, (x, y, .22), (.09, .09, .46), '#7A5234', 2)
    es_wood(mb, R, (0, 0, .18), (1.30, .07, .08), '#7A5234', 0)
    r = .17
    for k, (x, ground, edge, pat) in enumerate(((-.50, EG_TEAL, EG_WHITE, 'zig'), (-.14, EG_CREAM, EG_RED, 'mid'), (.22, EG_RED, EG_TEAL, 'bars'))):
        w = .30; zc = .528+r
        with put(mb, x, .04, 0, (-9, 0, 9)[k]):
            m = L3(30, 18, 9); turns = 2.4
            def q(a): return r*(1-a/(turns*2*math.pi)*.62)
            def P_(a, xx): return Vector((xx, math.sin(a)*q(a), zc+math.cos(a)*q(a)))
            for t_ in range(m):
                a0, a1 = t_/m*turns*2*math.pi, (t_+1)/m*turns*2*math.pi
                for x0, x1, col in ((-w/2, -w/2+.04, edge), (-w/2+.04, w/2-.04, ground), (w/2-.04, w/2, edge)):
                    es_add(mb, [P_(a0, x0), P_(a0, x1), P_(a1, x1), P_(a1, x0)], [(0, 1, 2, 3)], col, .92+.14*(t_ % 2) if t_ % 3 else 1.)
                for sg in (-1, 1):
                    es_add(mb, [P_(a0, sg*w/2), P_(a1, sg*w/2), Vector((sg*w/2, math.sin(a1)*q(a1)*.80, zc+math.cos(a1)*q(a1)*.80))], [(0, 1, 2) if sg > 0 else (0, 2, 1)], (ground, edge)[t_ % 2], .75)
            def f(u, v, zc=zc):
                L = [(0, zc+r), (-.24, zc+.06), (-.365, .555), (-.385, .47), (-.39, .20), (-.42, .035), (-.60, .03)]
                t = max(0, min(1, v))*(len(L)-1); j = min(len(L)-2, int(t)); s_ = t-j
                return Vector(((u-.5)*w, lerp(L[j][0], L[j+1][0], s_)-.008*math.sin(u*7)*v, lerp(L[j][1], L[j+1][1], s_)+.006))
            def side(col, edge=edge): return lambda u: edge if u < .13 or u > .87 else col
            eg_cloth(mb, f, [0, .13, .3, .5, .7, .87, 1], [lambda u: .92, lambda u: .955], [side(ground), EG_WHITE if pat != 'mid' else EG_BLUE, edge], 16, top=zc+r)
            kw = dict(mat=3, top=zc+r)
            if pat == 'zig':
                for v0 in (.40, .52, .64, .76): eg_line(mb, f, [(.16, v0), (.5, v0+.07), (.84, v0)], .028, EG_WHITE, off=(0, -.008, .004), **kw)
            if pat == 'mid':
                for u0 in (.30, .70): eg_line(mb, f, [(u0, .25), (u0, .62)], .02, EG_RED, off=(0, -.008, .004), **kw)
                eg_line(mb, f, [(.22, .86), (.34, .86), (.34, .79), (.50, .79), (.50, .72), (.66, .72), (.66, .86), (.78, .86)], .022, EG_TEAL, off=(0, -.009, .006), **kw)
            if pat == 'bars':
                for u0, col in ((.34, EG_WHITE), (.50, EG_BLUE), (.66, EG_WHITE)): eg_line(mb, f, [(u0, .20), (u0, .84)], .022, col, off=(0, -.008, .004), **kw)
                eg_line(mb, f, [(.34, .84), (.66, .84), (.66, .76), (.50, .76)], .022, EG_WHITE, off=(0, -.01, .006), **kw)
            for i in range(L3(10, 7, 4)):
                p = f((i+.5)/L3(10, 7, 4), 1)
                es_bar(mb, p, p+Vector((R.uniform(-.02, .02), -R.uniform(.07, .11), -.015)), .018, .012, (ground, edge)[i % 2])
    for i, (col, hem) in enumerate(((EG_BLUE, EG_RED), (EG_TEAL, EG_WHITE), (EG_BLUE, EG_TEAL), ('#4A68A0', EG_RED))):
        z = .528+i*.075
        es_block(mb, R, (.58+R.uniform(-.015, .015), .02+R.uniform(-.015, .015), z+.037), (.34-.008*i, .44-.01*i, .072), col, R.uniform(-4, 4), jit=.03, bev=.028, r=PLASTER, k=1.)
        for x in (.47, .69): es_block(mb, R, (x, .02, z+.037), (.025, .455-.01*i, .078), hem, 0, jit=0, bev=.008, r=PLASTER, k=1.)
    eg_mount(mb, lambda u, v: Vector((.58+(u-.5)*.26, .02-(v-.5)*.26, .835)), .1, .9, .65, .3, .05, EG_WHITE, off=(0, 0, .004))
    es_tassel(mb, R, (.42, -.23, .70), .12, .035, '#C9B886')
    es_grass(mb, R, [(-.8, .3), (.8, -.2)], .7)
    return mb, [((-.80, -.32, -.2), (.80, .32, .84))]
EIGHT_GOODS = {f.__name__: f for f in (mountain_market_stall, mountain_steamer_oven, mountain_rice_sacks, mountain_persimmon_strings, mountain_noodle_rack, mountain_tea_tray, mountain_haul_sled, mountain_tool_block,
                                        mountain_water_yoke, mountain_red_chest, mountain_pack_frame, mountain_glazed_jars, mountain_blue_awning, mountain_wave_hanging, mountain_peak_quilt, mountain_straw_cape, mountain_parasol, mountain_sash_rolls)}
