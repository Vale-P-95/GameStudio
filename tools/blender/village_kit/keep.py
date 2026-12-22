# ---------- mastio in rovina: il segnale del borgo, visibile da lontano e visitabile alla base
def pointed(c, r, z0, zs, k):
    """Vano a sesto acuto centrato in c: mezza luce r, soglia z0, imposta zs. Restituisce la mezza larghezza libera alla quota b."""
    off = r*(k-1); Ro = r*k+.34
    def w(b): return 0 if b < z0+.05 else r+.10 if b < zs+.15 else (math.sqrt(max(0, Ro*Ro-(b-zs)**2))-off if b-zs < Ro else 0)
    return c, w
def carve(S, holes, b):
    for c, w in holes:
        h = w(b)
        if h > .12: S = [q for a, d in S for q in ((a, min(d, c-h)), (max(a, c+h), d)) if q[1]-q[0] > .15]
    return S
KFL = (5.6, 10.8, 16.0, 20.7)
def weather(p):
    """Tempo sulla pietra: muschio verso terra e sulle cornici, colature scure sotto i marcapiani, macchie calde e fredde. p in coordinate del pezzo."""
    s_ = p.x*1.0+p.y*1.37; big = n3((p.x, p.y, p.z), .22, 3); f_ = 1+.16*big; r, g, b = f_*(1+.05*big), f_, f_*(1-.07*big)
    d_ = min([q-p.z for q in KFL if q > p.z-.05] or [9]); run = max(0, n3((s_*1.9, p.z*.10, 0), 1., 5)*1.7-.12)*math.exp(-max(0, d_)/2.6); k = min(.62, run*1.5); r, g, b = lerp(r, r*.50, k), lerp(g, g*.50, k), lerp(b, b*.52, k)
    m = max(0, 1-p.z/4.2)*.9+max(0, n3((p.x, p.y, p.z*.6), .55, 9)-.18)*1.3; m = min(.72, max(0, m*(.55+1.3*n3((s_*.9, p.z*1.4, 1), 1.1, 11)))); return lerp(r, r*.66, m), lerp(g, g*.86, m), lerp(b, b*.42, m)
def block(mb, R, q4, d, y=0, far=0, chip=1.):
    """Concio sbozzato a mano: quattro angoli qualsiasi (x, z) in senso antiorario, spigoli scheggiati, faccia non piana."""
    cx, cz = sum(p[0] for p in q4)/4, sum(p[1] for p in q4)/4; w = min(abs(q4[1][0]-q4[0][0]), abs(q4[2][0]-q4[3][0])); h = min(abs(q4[3][1]-q4[0][1]), abs(q4[2][1]-q4[1][1]))
    if w < .07 or h < .07: return
    zw = (mb.M @ Vector((cx, 0, cz))).z; lv = min(2, C.lod+(zw > (4.9 if C.lod == 0 else 6.) or far)); r = R.choice(STONES); e = R.choice((.74, .82, .88, .92, .96, 1.02)); wr = R.gauss(0, .055); g_ = .014; m = min(w, h)
    P_ = [(x+math.copysign(g_, cx-x)+R.uniform(-.012, .012), z+math.copysign(g_, cz-z)+R.uniform(-.012, .012)) for x, z in q4]; O = P_
    if lv == 0:
        O = []; big = R.randrange(4) if R.random() < .45 else -1
        for i in range(4):
            (x, z), (xp, zp), (xn, zn) = P_[i], P_[i-1], P_[(i+1) % 4]; lp, ln = math.hypot(xp-x, zp-z), math.hypot(xn-x, zn-z); k1, k2 = [m*(R.uniform(.28, .48) if i == big else R.uniform(.07, .26))*chip for _ in (0, 1)]
            O += [(x+(xp-x)*min(.45, k1/lp), z+(zp-z)*min(.45, k1/lp)), (x+(xn-x)*min(.45, k2/ln), z+(zn-z)*min(.45, k2/ln))]
    n = len(O); e_ = min(d, .15); dd = d+e_*R.choice((-.45, -.2, -.05, 0, .1, .45)); tx, tz = R.uniform(-.22, .22), R.uniform(-.22, .14); fu = R.random() < .5; vs, cs, us = [], [], []
    def put_(x, z, q, sh): 
        v = Vector((x, y-(dd+e_*(q-1+tx*(x-cx)/w+tz*(z-cz)/h) if q else 0), z)); vs.append(v); W_ = weather(mb.M @ v); cs.append(tuple(e*sh*c*k for c, k in zip((1+wr, 1, 1-wr), W_))); us.append(uv(r, .5+(.46 if fu else -.46)*(x-cx)/max(w, h*.8), .5+.46*(z-cz)/max(h, w*.6)))
    if lv == 2: [put_(x, z, .8, .92) for x, z in O]; mb.add(vs, [tuple(range(n))], us, cs, smooth=False); return
    [put_(x, z, 0, .20) for x, z in O]; bv = min(.06, m*.22)*(.35+.65*chip); [put_(x+(cx-x)*min(.5, bv/max(.01, math.hypot(cx-x, cz-z))*R.uniform(.9, 1.5)), z+(cz-z)*min(.5, bv/max(.01, math.hypot(cx-x, cz-z))*R.uniform(.9, 1.7)), R.uniform(.78, 1.), .93) for x, z in O]
    F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    if lv == 0: put_(cx+R.uniform(-.15, .15)*w, cz+R.uniform(-.15, .15)*h, R.uniform(1.02, 1.22), 1.06); F += [(n+i, n+(i+1) % n, 2*n) for i in range(n)]
    else: F.append(tuple(range(n, 2*n)))
    mb.add(vs, F, us, cs, smooth=False)
PHI = (1+5**.5)/2; ICO = [Vector(v).normalized() for v in ((-1, PHI, 0), (1, PHI, 0), (-1, -PHI, 0), (1, -PHI, 0), (0, -1, PHI), (0, 1, PHI), (0, -1, -PHI), (0, 1, -PHI), (PHI, 0, -1), (PHI, 0, 1), (-PHI, 0, -1), (-PHI, 0, 1))]
ICF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def chunk(mb, R, c, size, rot=True, fine=None):
    """Pietrame spaccato: poliedro squadrato a facce vive, 20 triangoli (80 per i pezzi grossi da vicino)."""
    V, F = list(ICO), list(ICF); fine = C.lod == 0 and max(size) > .62 if fine is None else fine
    if fine:
        mid = {}; G = []
        def md(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(V); V.append((V[a]+V[b]).normalized())
            return mid[k]
        for a, b, c_ in F: x, y_, z = md(a, b), md(b, c_), md(c_, a); G += [(a, x, z), (b, y_, x), (c_, z, y_), (x, y_, z)]
        F = G
    M_ = (Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(R.gauss(0, .5), 3, 'X') @ Matrix.Rotation(R.gauss(0, .5), 3, 'Y')) if rot else Matrix.Identity(3); r = R.choice(STONES); e = R.uniform(.74, 1.04); wr = R.gauss(0, .05); sq = R.uniform(3., 7.); sd = R.uniform(0, 99); O_ = R.uniform(0, 6.28); Q = Matrix.Rotation(O_, 3, 'Z') @ Matrix.Rotation(R.uniform(0, 3), 3, 'X')
    vs, us, cs = [], [], []; c = Vector(c)
    for v in V:
        d = Q @ v; k = sum(abs(q)**sq for q in d)**(-1/sq); p = d*k*(1+.20*n3(d, 1.6, sd)); p = M_ @ Vector((p.x*size[0]/2, p.y*size[1]/2, p.z*size[2]/2)); vs.append(c+p); W_ = weather(mb.M @ (c+p)); q = .70+.34*max(0, min(1, .5+p.z/max(.05, size[2]))); cs.append(tuple(e*q*a*b for a, b in zip((1+wr, 1, 1-wr), W_))); us.append(uv(r, .5+.42*(d.x*.8+d.y*.6), .5+.42*(d.z*.85+d.y*.3)))
    mb.add(vs, F, us, cs, smooth=False)
def old_wall(mb, R, spans, z0, z1, th, L, broken=None, row=(.26, .60), d=.13, inner=True):
    """Muro antico a due facce: corsi di altezza diversa e un po' ondulati, conci grandi, spezzati e zeppe, qualche pietra caduta; dove il muro e' rotto si vede il nucleo di pietrame.
    broken(x, z) dice se quel bordo e' una rottura (nucleo a vista) o uno stipite (conci squadrati)."""
    dark = (.40, .35, .30); broken = broken or (lambda x, z: False)
    for face in ((0, 1) if inner else (0,)):
        fr = 0
        with put(mb, L if face else 0, th if face else 0, 0, 180 if face else 0):
            z = z0; kk = 0; sd = R.uniform(0, 90); wave = lambda x, k: (.075*n3((x*.8, k*3.7+sd, 0), 1.5, 6) if 0 < k else 0)
            rows = []
            while z < z1-.05: h = R.uniform(*row)*L3(1, 1.15, 1.45)*(1.18 if z > 8 else 1); h = z1-z if z1-z-h < .2 else h; rows.append((z, h, spans(z, z+h))); z += h
            for kk, (z, h, S) in enumerate(rows):
                last = kk == len(rows)-1; S_up = [] if last else rows[kk+1][2]
                for a0, b0 in S:
                    a, b = (L-b0, L-a0) if face else (a0, b0); X = lambda x: L-x if face else x; quad(mb, [(a, 0, z), (b, 0, z), (b, 0, z+h), (a, 0, z+h)], PLASTER, dark)
                    x = a; lo, hi = (lambda x, k=kk: z+wave(x, k)), (lambda x, k=kk: z+h+(0 if last else wave(x, k+1))); sl = 0
                    while x < b-.02:
                        w = R.choice((.34, .46, .58, .70, .82, .98, 1.22))*R.uniform(.88, 1.14)*L3(1, 1.15, 1.8); w = b-x if b-x-w < .28 else w; end = x+w >= b-.02; sr = 0 if end else R.uniform(-.055, .055); y1 = x+w; near = broken(X(a), z) and abs(x-a) < 1.0 or broken(X(b), z) and abs(b-y1) < 1.0
                        A, B, E, D_ = (x+sl, lo(x)), (y1+sr, lo(y1)), (y1-sr, hi(y1)), (x-sl, hi(x)); r_ = R.random()
                        if r_ < (.06 if near else .010) and 0 < kk and w < .75 and z < z1-2: quad(mb, [(x+.02, -.012, z+.02), (y1-.02, -.012, z+.02), (y1-.02, -.012, z+h-.02), (x+.02, -.012, z+h-.02)], PLASTER, (.075, .06, .05))                             # pietra caduta: resta il buco scuro
                        elif r_ < .20 and h > .36 and C.lod == 0: t = R.uniform(.34, .66); m1, m2 = (lerp(A[0], D_[0], t), lerp(A[1], D_[1], t)), (lerp(B[0], E[0], t), lerp(B[1], E[1], t)+R.uniform(-.03, .03)); block(mb, R, (A, B, m2, m1), d, 0, fr); block(mb, R, (m1, m2, E, D_), d, 0, fr)
                        elif r_ < .30 and w > .62 and C.lod == 0:                                     # concio con zeppa
                            t = R.uniform(.62, .80); u_ = R.uniform(.4, .6); n1, n2 = (lerp(A[0], B[0], t), lerp(A[1], B[1], t)), (lerp(D_[0], E[0], t), lerp(D_[1], E[1], t)); v1, v2 = (lerp(n1[0], n2[0], u_), lerp(n1[1], n2[1], u_)), (lerp(B[0], E[0], u_), lerp(B[1], E[1], u_)); block(mb, R, (A, n1, n2, D_), d); block(mb, R, (n1, B, v2, v1), d*.9); block(mb, R, (v1, v2, E, n2), d*.9)
                        else: block(mb, R, (A, B, E, D_), d, 0, fr)
                        x = y1; sl = sr
                    if face: continue
                    for e_, sg in ((a, -1), (b, 1)):                                                 # testate del muro
                        quad(mb, [(e_, 0, z), (e_, th, z), (e_, th, z+h), (e_, 0, z+h)] if sg > 0 else [(e_, th, z), (e_, 0, z), (e_, 0, z+h), (e_, th, z+h)], PLASTER, dark)
                        if broken(e_, z):
                            for i in range(L3(4, 3, 1)): s_ = R.uniform(.30, .68)*L3(1, 1.15, 1.9); chunk(mb, R, (e_+sg*R.uniform(-.22, .12), th*(i+R.uniform(.2, .8))/L3(4, 3, 1), z+h*R.uniform(.2, .9)), (s_*1.2, s_, s_*.85), fine=C.lod == 0 and z < 3.2)
                        else:
                            with put(mb, e_, 0 if sg > 0 else th, 0, 90 if sg > 0 else -90): t = R.uniform(.35, .65)*th; [block(mb, R, ((p, z), (q, z), (q, z+h), (p, z+h)), d*.6) for p, q in ((0, t), (t, th))]
                    up = sorted(p for p in S_up if p[1] > a and p[0] < b); free, x = [], a             # cime scoperte: letto scuro e pietre smosse
                    for p, q in up: free += [(x, min(b, p))] if p > x+.10 else []; x = max(x, q)
                    free += [(x, b)] if b > x+.10 else []; quad(mb, [(a, 0, z+h-.01), (b, 0, z+h-.01), (b, th, z+h-.01), (a, th, z+h-.01)], PLASTER, dark)
                    for p, q in free:
                        rough = broken(p, z+h) or broken(q, z+h); m = max(1, round((q-p)/L3(.52, .62, 1.3)))
                        for i in range(m):
                            for j in range(L3(3, 2, 1)):
                                sx, sy = (q-p)/m, th/L3(3, 2, 1); hh = R.uniform(.16, .46) if rough else R.uniform(.12, .17); chunk(mb, R, (p+sx*(i+.5)+R.uniform(-.05, .05), sy*(j+.5), z+h+hh*.18), (sx*R.uniform(.95, 1.25), sy*R.uniform(.95, 1.2), hh), rot=rough, fine=C.lod == 0 and z < 3.2 and rough)
def blob(mb, R, x, z, w, h, col='#D8C6A0', y=-.15):
    """Resto d'intonaco dal bordo smangiato."""
    n = L3(20, 12, 7); sd = R.uniform(0, 90); O = [(x+w*math.cos(2*math.pi*i/n)*(1+.34*n3((math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n), sd), 1.7)), z+h*math.sin(2*math.pi*i/n)*(1+.34*n3((math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n), sd+5), 1.7))) for i in range(n)]
    with tint(mb, col):
        vs = [(x, y-.02, z)]+[(a, y-.015*n3((a, b, 0), 2.), b) for a, b in O]+[(x+(a-x)*1.03, y+.09, z+(b-z)*1.03) for a, b in O]; mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, tri_wave(p[0]/2.4), tri_wave(p[2]/2.4)) for p in vs], [1.]+[tuple(.95*q for q in weather(mb.M @ Vector(p))) for p in vs[1:n+1]]+[.42]*n)
def moss_lump(mb, R, x, y, z, w=.34):
    with tint(mb, R.choice(('#7E9A4A', '#90A552', '#6B8A40'))): [chunk(mb, R, (x+R.gauss(0, w*.8), y+R.uniform(-.04, .08), z), (w*R.uniform(.4, .9), w*R.uniform(.4, .8), w*R.uniform(.22, .4)), rot=False, fine=False) for _ in range(L3(3, 1, 1))]
def crag_tree(mb, R, x, y, z):
    """Alberello storto cresciuto nel muro: tronco piegato dal vento, radici che scendono sulle pietre, chioma piatta a palchi."""
    P_ = [Vector((x, y, z-.3)), Vector((x-.25, y-.05, z+.8)), Vector((x+.20, y, z+1.7)), Vector((x+.95, y+.05, z+2.4)), Vector((x+1.25, y, z+3.3))]; W_ = (.26, .20, .17, .13, .07); bark = '#7A5F48'
    with tint(mb, bark):
        for a, b, p, q in zip(P_, P_[1:], W_, W_[1:]): log(mb, R, a, b, p, q, wob=.10, seg=2, ends=(0, 0))
        for dx, dy, dz in ((-.9, -.55, -1.0), (.5, -.75, -1.3), (1.1, .1, -.5), (-.4, .7, -.4)): log(mb, R, P_[0]+Vector((0, 0, .45)), P_[0]+Vector((dx, dy, .3+dz*.6)), .11, .04, wob=.16, seg=3, ends=(0, 0))
        T_ = []
        for i, (dx, dy, dz, k) in enumerate(((-1.5, .2, .5, 1), (-1.9, -.3, 1.2, 2), (1.5, .3, .1, 2), (2.1, -.2, .5, 3), (.7, .4, .8, 4), (-.7, -.2, .8, 4), (.9, -.8, .3, 3), (-.6, .9, .7, 3))): q = P_[k]+Vector((dx, dy, dz)); log(mb, R, P_[k], q, .075, .025, wob=.18, seg=3, ends=(0, 0)); T_.append(q)
    for q in T_:
        w = R.uniform(.75, 1.05)
        for _ in range(L3(120, 60, 16)):
            a, d = R.uniform(0, 6.283), R.random()**.55; p = q+Vector((math.cos(a)*d*w, math.sin(a)*d*w*.85, .22*(1-d*d)*R.uniform(-.6, 1.6)))
            ivy_leaf(mb, R, p, (math.cos(a)*.6+R.gauss(0, .3), math.sin(a)*.6+R.gauss(0, .3), .8), R.uniform(.17, .30), R.choice(('#7E8F3E', '#97A24A', '#6A7E38', '#B3AC54')))
def castle_keep(R):
    """Cornici, cantonali e portale usano gli stessi conci sbozzati dei muri."""
    global stone
    old = stone; stone = lambda mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None: block(mb, R, ((x0, z0), (x0+w, z0), (x0+w, z0+h), (x0, z0+h)), d, y)
    try: return castle_keep_(R)
    finally: stone = old
def castle_keep_(R):
    """Mastio 12 x 12 m, alto 22 al coronamento: alberello storto in cima, spigolo anteriore destro crollato, tre solai sfondati, botola per il sotterraneo."""
    mb = MB(); A, H, t = 6., 22., 1.5; g, lt = '#DCC497', '#EFDDB4'; FL = (5.6, 10.8, 16.0)
    PR = {1: ((-1, .3), (1.0, .9), (2.0, 2.6), (3.6, 4.7), (5.0, 5.9), (6.6, 7.1), (8.8, 7.7), (11.5, 8.0), (12.9, 8.5), (16.4, 8.7), (17.6, 9.5), (20., 9.6), (22.3, 10.1)), 2: ((-1, .3), (1.6, .9), (3.4, 1.4), (4.6, 3.1), (7.2, 3.6), (8.4, 5.1), (10.6, 5.4), (12.2, 6.9), (15.2, 7.1), (16.8, 8.3), (19.4, 8.5), (22.3, 9.3))}
    def cut(b, s_):                                                                               # quanto manca dallo spigolo: grandi morsi, poi denti irregolari
        P_ = PR[s_]; c = next((lerp(p[1], q[1], (b-p[0])/(q[0]-p[0])) for p, q in zip(P_, P_[1:]) if p[0] <= b <= q[0]), P_[-1][1]); return c+(.75*n3((s_*5.1, b*1.05, 0), 1., s_)+.50*n3((s_, b*3.3, s_*2), 1.))*(1 if b > 1.5 else .4)
    merl = lambda S, b, w, s_: S if b < H-1.25 else [q for a, d in S for i in range(6) for q in [(max(a, .1+2.02*i+.25*n3((i, s_, 0), 1.)), min(d, 1.35+2.02*i))] if q[1]-q[0] > .5 and (i*3+int(s_)) % 7 != 2 and b < H-.55-.7*max(0, n3((i*1.7, s_*3, 0), 1.))+.3]
    LA = lambda c, z: pointed(c, .42, z, z+1.55, 1.5)
    HO = [[pointed(4.4, 1.15, -1, 2.15, 1.35), LA(3.0, 7.2), LA(2.6, 12.4)], [LA(9.2, 7.2), LA(9.8, 12.4)], [LA(3.5, 7.2), LA(8.2, 7.2), LA(6., 12.4), LA(3.8, 17.2)], [LA(6., 2.6), LA(3.9, 7.2), LA(8., 12.4), LA(4.6, 17.2)]]
    def spans(q):
        def go(a, b):
            m = (a+b)/2; S = [(0, 2*A-cut(m, 1))] if q == 0 else [(cut(m, 2), 2*A)] if q == 1 else [(0, 2*A)]
            return merl(carve([p for p in S if p[1]-p[0] > .4], HO[q], m), m, 2*A, q+1)
        return go
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        S = spans(q)
        with put(mb, x, y, 0, rz):
            with tint(mb, g): old_wall(mb, R, S, -.6, H, t, w, broken=(lambda x_, z_: x_ > 2*A-cut(max(z_, 0), 1)-1.2 and x_ < 2*A-.05) if q == 0 else (lambda x_, z_: x_ < cut(max(z_, 0), 2)+1.2 and x_ > .05) if q == 1 else None)
            with tint(mb, lt):
                for zc in FL:                                                                      # marcapiano in pietra chiara
                    for a, b in S(zc-.05, zc+.05):
                        n = max(1, round((b-a)/L3(1.1, 1.6, 3.))); [stone(mb, R, a+(b-a)*i/n, zc-.14, (b-a)/n, .26, .27) for i in range(n)]
                for c, w_ in HO[q]:
                    if c == 4.4 and q == 0: continue
                    zb = next(z*.05 for z in range(500) if w_(z*.05) > .2); r_ = .42; zs = zb+1.5
                    if w > 0 and any(a < c-.9 and b > c+.9 for a, b in S(zb-.4, zb-.2)):
                        with put(mb, 0, 0, 0): voussoirs(mb, R, r_, zs, t, L3(4, 3, 2), 1.5, h=.34, cx=c); stone(mb, R, c-.75, zb-.26, 1.5, .26, .24); [stone(mb, R, c+sg*.62-.2, zb+.5*i, .40, .48, .19) for sg in (-1, 1) for i in range(3)]
            for zc, dz in ((-.6, 1.9),):                                                          # scarpa alla base
                with tint(mb, g), put(mb, 0, -.32, 0):
                    for a, b in carve([(-.32, 2*A+.32)] if q > 1 else [(-.32, 2*A-1.2)] if q == 0 else [(1.2, 2*A+.32)], HO[q][:1] if q == 0 else [], .5):
                        old_wall(mb, R, lambda p, s, a=a, b=b: [(a, b)], -.6, 1.05, .30, b, row=(.34, .56), d=.15, inner=False); n = max(1, round((b-a)/1.0))
                        for i in range(n):
                            with put(mb, a+(b-a)*(i+.5)/n, .16, 1.02, 0, -58): stone(mb, R, -(b-a)/n/2, -.26, (b-a)/n, .56, .10)
    for sx, sy in ((-1, -1), (1, 1)):                                                             # cantonali chiari
        with tint(mb, lt):
            z = 1.1; i = 0
            while z < H-1.3:
                h = R.uniform(.38, .66); L1, L2 = [q*R.uniform(.82, 1.2) for q in ((1.15, .62) if i % 2 else (.62, 1.15))]
                for (rz, L_) in ((0, L1), (-90 if sx < 0 else 90, L2)):
                    with put(mb, sx*A, sy*A, 0, rz if sy < 0 else 180 if rz == 0 else rz): 
                        left = (sx < 0) == (sy < 0) if rz == 0 else (sx < 0) != (sy < 0); stone(mb, R, -.08 if left else -L_+.08, z, L_, h, R.uniform(.19, .29)) if R.random() > .10 else None
                z += h; i += 1
    with put(mb, -A+4.4, -A, 0), tint(mb, lt):                                                    # portale
        voussoirs(mb, R, 1.15, 2.15, t, L3(7, 6, 4), 1.35, h=.52)
        for sg in (-1, 1):
            for i in range(4):
                for y, rz in ((0, 0), (t, 180)):
                    with put(mb, sg*1.42, y, 0, rz): stone(mb, R, -.32, .02+.53*i, .64 if i % 2 else .56, .52, .24)
        for y in (-.35, .35, 1.05): 
            with put(mb, 0, y, .06, 0, -90): stone(mb, R, -1.15, -.34, 2.3, .68, .05)
    # torretta della scala sull'angolo dietro a sinistra
    tx, ty, r, HT = -A+.35, A-.35, 1.75, 21.2
    with put(mb, tx, ty, 0):
        with tint(mb, '#8C8070'): drum(mb, R, r, -.6, HT, r*.96)
        with tint(mb, g): drum_stones(mb, R, r*1.0, -.6, HT, .13, row=(.28, .58), wd=(.45, 1.15), r1=r*.965)
        with tint(mb, lt): 
            for z in (*FL,): drum_stones(mb, R, r*1.05, z-.14, z+.16, .20, row=(.29, .30), wd=(.7, 1.0))
        for a, z in ((135, 4.2), (160, 9.3), (110, 14.2), (150, 19.0)):
            with on_drum(mb, r+.09, a, z): grate(mb, R, .22, .9)
        with tint(mb, g):                                                                          # testa crollata: conci scalati, senza tetto
            for i in range(L3(22, 14, 8)): a = 2*math.pi*i/L3(22, 14, 8); h = .25+.95*max(0, .5+.9*n3((math.cos(a)*1.4, math.sin(a)*1.4, 3), 1.)); chunk(mb, R, (math.cos(a)*(r-.16), math.sin(a)*(r-.16), HT+h*.35), (.62, .55, h), False, C.lod == 0)
        with tint(mb, '#8F9450'): lathe(mb, [(r*.96, HT-.02, .7), (r*.5, HT+.16, 1), (0, HT+.22, 1)], PLASTER, n=L3(16, 10, 7))
        for _ in range(L3(120, 40, 10)): a, q = R.uniform(0, 6.28), r*R.random()**.5; blade(mb, R, (math.cos(a)*q, math.sin(a)*q, HT+.1), R.uniform(.3, .75), L3(.03, .06, .14), R.uniform(.1, .7), R.uniform(0, 6.28), R.choice((0, 1, 3)), .9)
    # tre solai sfondati verso il crollo
    lo, hi = -A+t-.15, A-t+.15
    with tint(mb, '#7E6146'):
        for k, z in enumerate(FL):
            back = (-1.0, .4, 1.9)[k]                                                             # fin dove arriva il tavolato, da dietro
            for i in range(6):
                x = lerp(lo+.4, hi-.4, i/5); y1 = back-R.uniform(.3, 1.6)-(0 if x < 0 else -.45*x); log(mb, R, (x, hi, z), (x, max(lo, y1), z-R.uniform(.02, .16)), .17, .15, wob=.12, seg=3)
            log(mb, R, (lo, back+.8, z-.24), (hi-(0, .6, 1.6)[k], back+.8, z-.28), .19, wob=.10, seg=3)
            n = L3(20, 12, 5)
            for i in range(n):
                x0, x1 = lerp(lo, hi, i/n), lerp(lo, hi, (i+1)/n); y0 = back+R.uniform(-.7, .7)+max(0, x0)*.42
                if R.random() < .10 and C.lod < 2: continue
                plank(mb, R, ((x0+x1)/2, (y0+hi)/2, z+.21), (x1-x0-.02, hi-y0, .09), Matrix.Rotation(R.uniform(-.02, .02), 4, 'X'), long=1)
            for y in (0, 1) if False else (): pass
        for p, q_, r_ in (((3.4, -5.2, -.1), (.9, -.6, 5.75), .17), ((5.6, -4.4, -.1), (3.3, 1.0, 5.7), .15), ((2.2, -7.2, .1), (4.6, -4.4, 1.5), .15), ((-1.6, 1.0, .1), (1.9, -1.2, .35), .16), ((-.6, 3.0, 5.9), (1.9, 1.3, 10.9), .13)): log(mb, R, p, q_, r_, r_*.85, wob=.14, seg=4)
    # scala di pietra lungo il muro di fondo, spezzata a meta'
    n = 14; sx0, rise, run = 3.9, .225, .36
    with tint(mb, lt):
        for i in range(n):
            c_ = R.uniform(-.25, .25)
            with put(mb, sx0-run*(i+.5), hi-.72, rise*(i+1)-.05+R.uniform(-.012, .010), R.gauss(0, 1.2), -90+R.gauss(0, .7)):
                for p, q in ((-.75, c_), (c_, .72)): block(mb, R, ((-run/2-.02, p), (run/2+.05+R.uniform(0, .03), p), (run/2+.05+R.uniform(0, .03), q), (-run/2-.02, q)), .075, chip=.5)
        with put(mb, 0, hi-1.42, 0), tint(mb, g): old_wall(mb, R, lambda a, b: [(sx0-run*n, sx0-run*(b-.10)/rise)], -.2, rise*n-.12, .5, 0., row=(.22, .50), d=.11, inner=False)
        for i in range(n):                                                                        # alzate
            with put(mb, sx0-run*i, hi-1.42, 0, 90): quad(mb, [(0, .02, rise*i), (1.42, .02, rise*i), (1.42, .02, rise*(i+1)), (0, .02, rise*(i+1))], PLASTER, (.42, .37, .32)); [stone(mb, R, .71*j, rise*i, .71, rise-.02, .05) for j in (0, 1)]
        with put(mb, sx0-run*n, hi, 0, -90): rows_wall(mb, R, lambda a, b: [(0, 1.42)], -.3, rise*n-.05, .09, row=(.24, .34), wd=(.4, .8))
        m = L3(8, 6, 3)                                                                           # lastricato
        for i in range(m):
            for j in range(m):
                x, y = lerp(lo, hi, (i+.5)/m), lerp(lo, hi, (j+.5)/m); e = (hi-lo)/m
                if x > 1.5 and y < -1.6 or R.random() < .06: continue
                with put(mb, x, y, -.03+R.uniform(-.02, .02), R.uniform(-2, 2), -90): stone(mb, R, -e/2, -e/2, e, e, .07)
    with put(mb, lo+.95, -1.2, 0, 90): hatch(mb, R, 1.15)
    # crollo: massi fuori e dentro, il piu' grosso vicino allo spigolo
    with tint(mb, g):
        for i in range(L3(210, 95, 30)):
            d = R.random()**.62; a = math.radians(R.uniform(-112, 22)); s_ = R.choice((.22, .3, .4, .5, .65, .85, 1.15))*(1.15-d*.45)*L3(1, 1.15, 1.7); x, y = 4.0+math.cos(a)*5.6*d, -4.0+math.sin(a)*5.6*d
            if x < .6 and y < -5.0 or x < .4 and y < -3.6: continue
            chunk(mb, R, (x, y, max(0, 1.9*(1-d*1.35))*R.uniform(.55, 1.)+s_*.12), (s_*R.uniform(1.1, 1.7), s_, s_*R.uniform(.65, .95)))
        for i in range(L3(46, 20, 6)): s_ = R.uniform(.2, .55); chunk(mb, R, (R.uniform(-1.5, 4.2), R.uniform(-3.6, 1.8), s_*.15), (s_*1.3, s_, s_*.8))   # pietre cadute dentro
        for x, y, z, a, b, L_, Hh in ((6.6, -7.4, -.25, 24, 13, 2.4, 1.6), (8.0, -4.4, -.3, 70, -12, 2.0, 1.3), (4.6, -8.6, -.35, -18, 24, 1.5, 1.0)):                # brani di muro interi
            with put(mb, x, y, z, a, 6, b): old_wall(mb, R, lambda p, q_, L_=L_, s_=a: [(max(0, .3*n3((q_*2, s_, 0), 1.)+.12*q_), L_-.45*q_+.4*n3((q_*2.3, s_, 4), 1.))], 0, Hh, .8, L_, broken=lambda x_, z_: True)
    with tint(mb, '#A8936A'): lathe(mb, [(4.6, -.3, .8), (3.7, .15, .9), (2.7, .75, .95), (1.4, 1.55, 1), (0, 1.8, 1)], PLASTER, (3.9, -3.9, 0), n=L3(18, 11, 7), wob=.26, rep=3)
    for i in range(L3(34, 14, 4)): a = math.radians(R.uniform(-100, 12)); d = R.uniform(2.5, 5.8); tufts_at(mb, R, 3.9+math.cos(a)*d-.2, 3.9+math.cos(a)*d+.2, -3.9+math.sin(a)*d-.2, -3.9+math.sin(a)*d+.2, max(0, 1.55*(1-d/4.6)), 2)
    # muschio su scarpa, cornici e crepe
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        with put(mb, x, y, 0, rz):
            for _ in range(L3(26, 12, 3)): u = R.uniform(.2, 2*A-.2); moss_lump(mb, R, u, -.30, 1.10) if not (q == 0 and (3.0 < u < 5.8 or u > 9.6) or q == 1 and u < 1.6) else None
            for zc in FL:
                S = spans(q)(zc, zc+.1)
                for _ in range(L3(9, 4, 0)):
                    a, b = R.choice(S); moss_lump(mb, R, R.uniform(a, b), -.18, zc+.15, .26) if b-a > .5 else None
    for (bx, by, rz, x, z, w, h) in ((-A+t, A-t, -90, 5.4, 3.3, 1.5, 1.1), (-A+t, A-t, -90, 2.6, 1.7, .9, .9), (A-t, A-t, 180, 6.6, 4.4, 1.7, .7), (A-t, A-t, 180, 1.4, 8.4, 1.0, 1.2), (-A+t, A-t, -90, 6.6, 8.6, 1.3, .9)):       # intonaco rimasto dentro
        with put(mb, bx, by, 0, rz+180 if rz == 180 else rz+180): blob(mb, R, -x if rz == 180 else -x, z, w, h)
    # verde e stendardi scoloriti
    for (x0, x1, y0, y1) in ((-A+.1, -3.9, -A+.1, -A+t-.1), (-A+.1, -A+t-.1, -A+.2, A-2.3), (-A+2.4, A-.2, A-t+.1, A-.1)): tufts_at(mb, R, x0, x1, y0, y1, H-1.32, L3(46, 16, 5))
    for z, k in zip(FL, (26, 22, 18)): tufts_at(mb, R, -3.8, 3.6, 2.4, 4.2, z+.24, L3(k, k//3, 2))
    tree(mb, R, 2.6, 3.2, FL[1]+.2, 2.6, 1.0, 420); crag_tree(mb, R, -4.6, -5.1, H-1.5)
    for (x, y, rz, roots, zm) in ((-A, -A, 0, (.15, .5, .9, 1.4, 1.9, 2.5), 12.5), (-A, A, -90, (3.2, 4.2, 5.4, 6.6, 8.4, 9.6, 10.6, 11.6), 11.), (A, A, 180, (.4, 1.2, 2.2, 3.6, 5.2, 6.8), 9.5), (A, -A, 90, (6.8, 8.2, 9.4, 10.6, 11.6), 10.)):
        with put(mb, x, y, 0, rz): vines(mb, R, roots, zm, d=.18, lim=(.0, 2*A))
    with put(mb, -A+t, 0, 0, 90): vines(mb, R, (1.6, 2.3), 5.0, d=.16, lim=(.3, 3.))
    tufts(mb, R, [(R.uniform(-6.5, 1), R.uniform(-7.2, -6.5)) for _ in range(16)]+[(R.uniform(2, 9), R.uniform(-9, -6)) for _ in range(20)])
    W = [((-A-.35, -A-.35, -.6), (-A+4.4-1.25, -A+t, H-1.3)), ((-A+4.4+1.25, -A-.35, -.6), (3.3, -A+t, 1.9)), ((-A+4.4+1.25, -A, 1.9), (1.6, -A+t, 3.5)), ((-A+4.4+1.25, -A, 3.5), (.1, -A+t, 5.4)), ((-A+4.4-1.25, -A, 4.0), (-A+4.4+1.25, -A+t, 7.0)), ((-A+4.4-1.25, -A, 7.0), (-A+4.4-.45, -A+t, H-3)), ((-A-.35, -A+t, -.6), (-A+t, A+.35, H-1.3)), ((-A+t, A-t, -.6), (A+.35, A+.35, H-1.3)), ((A-t, -1.6, -.6), (A+.35, A-t, 6.5)), ((A-t, 1.2, 6.5), (A+.35, A-t, 13.)), ((A-t, 3.4, 13.), (A+.35, A-t, H-1.3)), ((tx-r, ty-r, -.6), (tx+r, ty+r, HT+.6))]
    W += [((lo, b_, z-.1), (hi, hi, z+.26)) for z, b_ in zip(FL, (-.6, .9, 2.3))]
    W += [((sx0-run*n, hi-1.44, -.2), (sx0, hi, 0), rise*n, 0., 'x'), ((lo, -1.2-1.3, -.3), (lo+1.85, .1, 1.)), ((1.9, -7.4, -.4), (6.6, -2.2, 1.3)), ((5.2, -8.2, -.4), (7.6, -6.4, 1.3)), ((6.6, -5.8, -.4), (8.4, -3.4, 1.2))]
    return mb, W
def tufts_at(mb, R, x0, x1, y0, y1, z, k):
    for _ in range(k):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        for _ in range(L3(5, 4, 3)): blade(mb, R, (x+R.gauss(0, .09), y+R.gauss(0, .09), z-.04), R.uniform(.22, .6), L3(.03, .06, .13), R.uniform(.05, .6), R.uniform(0, 6.28), 1, .95)
KEEP = {"castle_keep": castle_keep}
