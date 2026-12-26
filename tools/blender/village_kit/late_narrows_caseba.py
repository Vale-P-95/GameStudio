# ---------- Narrows, capanne sotto lo scafo rovesciato (tavola cabins): insellatura forte, punte che salgono e si arricciano, bocche aperte alle due estremita',
# fasciame spesso, falchetta che fa da gronda, chiglia in evidenza, funi coi pesi. "a" lunga con la prua alta a sinistra, "b" raccolta e panciuta con la prua a destra.
CSB = {
    'a': dict(X=1.95, Y=1.55, H=2.15, xd=-.75, xw=.85, Lr=(3.70, 3.45), Le=(3.02, 2.92), rise=(1.85, 1.28), r0=3.72, e0=2.42, er=(.42, .30), b=2.16, be=(.60, .64), horn=(.95, .62), n=7,
              cols=('#5F5046', '#4C4039', '#69584A', '#544840', '#5B4B42'), ropes=((-1.62, 2), (.30, 1), (1.50, 2)), drop=((.30, .72), (.16, .80), (.24, .62))),
    'b': dict(X=1.70, Y=1.45, H=2.05, xd=.55, xw=-.75, Lr=(2.92, 3.12), Le=(2.52, 2.58), rise=(1.02, 1.42), r0=3.66, e0=2.36, er=(.50, .58), b=2.12, be=(.72, .66), horn=(.52, .80), n=6,
              cols=('#5B534B', '#4A4743', '#675B4E', '#524B45', '#454040'), ropes=((-1.28, 1), (-.28, 2), (1.36, 1)), drop=((.26, .55), (.14, .70), (.30, .66))),
}

def _csb_shape(k):
    """Restituisce f(t, w, sg, d): t = -1..1 da punta a punta, w = 0 in gronda e 1 al colmo, sg = lato, d = scostamento verso fuori."""
    def p0(t, w, sg):
        s, a = (0 if t < 0 else 1), min(1.02, abs(t)); sx = -1 if t < 0 else 1; c, z = math.cos(math.pi*w/2), math.sin(math.pi*w/2)
        r = k['r0']+k['rise'][s]*a**2.5+.10*a**9; e = k['e0']+k['er'][s]*a**2.2; b = k['b']*(1-(1-k['be'][s])*a**3.2)
        x = sx*(a*lerp(k['Le'][s], k['Lr'][s], w**1.5)+.20*a**4*math.sin(math.pi*w))
        return Vector((x, sg*b*max(0, c)**lerp(.70, 1.0, a**3), e+(r-e)*z**lerp(.86, 1.12, a**3)))
    def f(t, w, sg, d=0.):
        p = p0(t, w, sg)
        if not d: return p
        e = .012; ta = p0(min(1, t+e), w, sg)-p0(max(-1, t-e), w, sg); w_ = min(w, .985); tb = p0(t, min(1, w_+e), sg)-p0(t, max(0, w_-e), sg); n = ta.cross(tb).normalized()
        if n.dot(Vector((0, sg, .6))) < 0: n = -n
        if w > .94: n = n.lerp(Vector((-(p0(min(1, t+e), 1, sg)-p0(max(-1, t-e), 1, sg)).z, 0, (p0(min(1, t+e), 1, sg)-p0(max(-1, t-e), 1, sg)).x)).normalized(), (w-.94)/.06).normalized()
        return p+n*d
    return f

def _csb_beam(mb, R, P_, r, col, flat=1., n=None, caps=(1, 1), lum=1., vein=.8, up=(0, 0, 1)):
    """Trave curva intera (un solo solido lungo la linea): r = raggio in ogni punto, flat = altezza/larghezza della sezione, teste chiare."""
    P_ = [Vector(p) for p in P_]; r = r if isinstance(r, (list, tuple)) else [r]*len(P_); n = n or L3(10, 6, 4); m = len(P_)-1; s = 0; vs, us, cs = [], [], []; sd = R.uniform(0, 50); u0 = R.random(); cell = W_PAINT[1]; up = Vector(up)
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); a_ = d.cross(up); a_ = a_.normalized() if a_.length > .08 else d.cross(Vector((0, 1, 0))).normalized(); b_ = a_.cross(d); s += (p-P_[i-1]).length if i else 0
        for q in range(n+1):
            a = 2*math.pi*(q % n)/n+math.pi/n; ca, sa = math.cos(a), math.sin(a); g = (abs(ca)**3.2+abs(sa)**3.2)**(-1/3.2); w = 1+(.11 if C.lod < 2 else 0)*n3((s*1.6+sd, ca*.8, sa*.8), 1.)
            vs.append(p+(a_*ca+b_*sa*flat)*r[i]*g*w); us.append(uv(cell, tri_wave(u0+s*vein), .06+.88*abs(2*q/n-1))); cs.append(lum*(.84+.24*sa)*(1+.16*n3((s*2.3+sd, ca*2, sa*2), 1.)))
    F = [(i*(n+1)+q, (i+1)*(n+1)+q, (i+1)*(n+1)+q+1, i*(n+1)+q+1) for i in range(m) for q in range(n)]
    with tint(mb, col): mb.add(vs, [g[::-1] for g in F], us, cs, smooth=True)
    for e, i in ((0, 0), (1, m)):
        if not caps[e]: continue
        c = P_[i]; ring = [vs[i*(n+1)+q] for q in range(n)]; d = ((P_[1]-P_[0]) if not e else (P_[m-1]-P_[m])).normalized()*-1
        V = ring+[c+(v-c)*.80+d*r[i]*.10 for v in ring]+[c+d*r[i]*.12]; F = [(q, (q+1) % n, n+(q+1) % n, n+q) for q in range(n)]+[(n+q, n+(q+1) % n, 2*n) for q in range(n)]
        if ((V[1]-V[0]).cross(V[n+1]-V[0])).dot(d) < 0: F = [g[::-1] for g in F]
        with tint(mb, '#A98C6A'): mb.add(V, F, [uv(cell, .5+.3*math.cos(6.28*q/n), .5+.3*math.sin(6.28*q/n)) for q in range(n)]*2+[uv(cell, .5, .5)], [.75]*n+[1.]*n+[.8], smooth=False)

def _csb_hull(mb, k, Q):
    """Scafo: corsi di fasciame a labbro (ogni corso di due o tre tavole), interno di legno chiaro con ordinate, falchette, ruote di prua e chiglia."""
    f = _csb_shape(k); N = L3(40, 18, 12); n = L3(k['n'], k['n'], 5); R = Q('scafo')
    for sg in (-1, 1):
        for q in range(n):
            w0, w1 = (q/n)**.93, ((q+1)/n)**.93; hue = R.choice(k['cols']); sh, sd = R.uniform(.86, 1.12), R.uniform(0, 40); br = sorted((R.uniform(.18, .46), R.uniform(.56, .84)))[:1+(q % 2)]; edge = lambda u, w: w+(.018*math.sin(u*9+sd) if 0 < w < .99 else 0)
            cuts = [0]+[round(b*N) for b in br if C.lod < 2]+[N]; W_ = R.random()
            rows = L3([(0, -.03, .34), (0, .115, .70), (.10, .150, 1.12), (.50, .105, 1.0), (1.03, .015, .66)], [(0, -.03, .34), (.02, .145, 1.0), (1.03, .015, .72)], [(0, .125, .80), (1.0, .105, 1.0)])
            for bi, (i0, i1) in enumerate(zip(cuts, cuts[1:])):
                hue_ = hue if not bi else R.choice(k['cols']); sh_ = sh*R.uniform(.9, 1.1); lift = R.uniform(-.008, .014); vs, us, cs = [], [], []; U_ = [i/N for i in range(i0, i1+1)]
                if C.lod == 0: U_ = ([U_[0]+.004] if bi else [U_[0]])+[U_[0]+.010]+U_[1:-1]+[U_[-1]-.010]+([U_[-1]-.0005] if i1 < N else [U_[-1]])   # testa della tavola piu' scura
                for j, u in enumerate(U_):
                    dark = .62 if C.lod == 0 and ((j == 0 and bi) or (j == len(U_)-1 and i1 < N)) else 1.
                    for a, d, s_ in rows:
                        w = min(1., edge(u, w0) if a == 0 else lerp(edge(u, w0), edge(u, w1), a)); p = f(2*u-1, w, sg, d*(1-.55*max(0, (abs(2*u-1)-.94)/.06))+(lift if d > .05 else 0)+.010*math.sin(u*37+sd)*(d > .05))
                        vs.append(p); us.append(uv(W_PAINT[1], tri_wave(W_+u*3.4), .08+.84*min(1, a))); cs.append(s_*sh_*dark*(1+.22*n3((u*7, w*5+sd, 1), 1.))*(1.10 if w > .75 else 1.))
                m = len(rows); F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(len(U_)-1) for j in range(m-1)]
                g = F[len(F)//2]; nr = (vs[g[1]]-vs[g[0]]).cross(vs[g[3]]-vs[g[0]]); ref = f(2*U_[len(U_)//2]-1, (w0+w1)/2, sg, .1)-f(2*U_[len(U_)//2]-1, (w0+w1)/2, sg); j_ = len(F)//2 % (m-1)
                g = F[(len(F)//2)-j_+(m-2)]; nr = (vs[g[1]]-vs[g[0]]).cross(vs[g[3]]-vs[g[0]])
                with tint(mb, hue_): mb.add(vs, [g[::-1] for g in F] if nr.dot(ref) < 0 else F, us, cs, smooth=C.lod < 2)
        inn = lambda u, v, sg=sg: f(2*lerp(.004, .996, u)-1, v, sg, -.035)
        a, b, c = inn(.5, .5), inn(.51, .5), inn(.5, .55); out = (b-a).cross(c-a).dot(Vector((0, sg, .8))) > 0
        with tint(mb, '#7A5C44'): sheet(mb, inn, L3(20, 10, 7), L3(9, 4, 4), W_NAT[1], lambda u, v: .40+.34*abs(2*u-1)**2, lambda u, v: (tri_wave(u*3), tri_wave(v*4)), flip=out)
    # falchetta: trave di gronda spessa, sporge oltre le bocche
    for sg in (-1, 1):
        m = L3(24, 11, 8); T_ = [-1+2*i/m for i in range(m+1)]; P_ = [f(t, 0, sg, .055)+Vector((0, 0, .01)) for t in T_]; P_ = [P_[0]+(P_[0]-P_[1]).normalized()*.16]+P_+[P_[-1]+(P_[-1]-P_[-2]).normalized()*.16]
        _csb_beam(mb, R, P_, [.10]+[.125+.012*math.sin(3*t+sg) for t in T_]+[.10], '#6E5B4C', flat=1.15, n=L3(8, 5, 4))
    # ruote di prua e di poppa: due travi curve per bocca, dalla gronda al colmo
    for sx in (-1, 1):
        for sg in (-1, 1):
            m = L3(11, 5, 4); P_ = [f(sx, .985*i/m, sg, .045) for i in range(m+1)]; P_ = [P_[0]+Vector((0, 0, -.20))]+P_; _csb_beam(mb, R, P_, [.11]+[lerp(.125, .155, i/m) for i in range(m+1)], '#75614F', n=L3(8, 5, 4), up=(sx, 0, .1))
    # chiglia: trave di colmo che si ingrossa e finisce nel corno tagliato
    m = L3(26, 14, 9); T_ = [-1+2*i/m for i in range(m+1)]; K_ = [f(t, 1, 1, .11) for t in T_]; r_ = [.135+.075*abs(t)**3 for t in T_]
    def horn(a, b, l):
        d = (a-b).normalized(); sx = 1 if d.x > 0 else -1; o, p = [], a
        for i in range(L3(4, 2, 2)): h = l/L3(4, 2, 2); d = (d+Vector((-sx*.05, 0, .26*4/L3(4, 2, 2)))).normalized(); p = p+d*h; o.append(p)
        return o
    h0, h1 = horn(K_[0], K_[1], k['horn'][0]), horn(K_[-1], K_[-2], k['horn'][1]); q = len(h0); rh = [.21-.075*(i+1)/q for i in range(q)]
    _csb_beam(mb, R, h0[::-1]+K_+h1, rh[::-1]+r_+rh, '#7C6753', flat=1.05, n=L3(10, 6, 5), lum=1.06)
    if C.lod < 2:
        for a, b in ((h0[0], K_[0]), (h1[0], K_[-1])):                                            # fasciatura di corda alla radice del corno
            d = (a-b).normalized(); y = Vector((0, 1, 0)); z = d.cross(y).normalized(); J = L3(12, 6, 4)
            for i in range(L3(3, 1, 0)):
                c = b.lerp(a, .35+.062/(a-b).length*i); g = lambda e: (abs(math.cos(e))**3.2+abs(math.sin(e))**3.2)**(-1/3.2)*.232
                cord(mb, [c+(y*math.cos(e)+z*math.sin(e)*1.05)*g(e) for e in (2*math.pi*j/J for j in range(J+1))], L3(.036, .06, 0))
        for t in (-.90, -.66, .66, .90) if not C.lod else (-.90, .90):                             # ordinate a vista dentro le bocche
            _csb_beam(mb, R, [f(t, w, -1, -.09) for w in (.0, .2, .4, .6, .8, .96)][::L3(1, 1, 2)]+[f(t, w, 1, -.09) for w in (.96, .8, .6, .4, .2, .0)][::L3(1, 1, 2)], .055, '#8A6A4E', n=L3(6, 4, 3), caps=(0, 0))
    return f

def _csb_under(f):
    """Quota dell'interno dello scafo sopra un punto (raggio verso l'alto su una griglia fissa, uguale nei tre livelli)."""
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for sg in (-1, 1):
        o = len(V); V += [f(-1+2*i/48, j/16, sg, -.035) for i in range(49) for j in range(17)]; F += [(o+i*17+j, o+(i+1)*17+j, o+(i+1)*17+j+1, o+i*17+j+1) for i in range(48) for j in range(16)]
    T = BVHTree.FromPolygons(V, F)
    def z(x, y): y = y if abs(y) > .04 else .04; h = T.ray_cast(Vector((x, y, 1.)), Vector((0, 0, 1)))[0]; return h.z if h else 2.6
    return z

def _csb_walls(mb, R, X, Y, col, zt):
    """Intonaco unico dalla soglia fin dentro lo scafo: la cima segue la curva del fasciame, quindi non resta luce tra muro e tetto."""
    n = L3(44, 28, 16); m = L3(7, 4, 2); sd = R.uniform(0, 9)
    def f(u, v):
        a = 2*math.pi*u; c, s = math.cos(a), math.sin(a); g = (abs(c)**9+abs(s)**9)**(-1/9); q = .05*v+(.03*n3((c*2, s*2, v*2+sd), 1.5) if v < .9 else 0); x, y = (X-q)*c*g, (Y-q)*s*g; return Vector((x, y, lerp(-.3, zt(x, y)+.03, v)))
    with tint(mb, col): sheet(mb, f, n, m, PLASTER, lambda u, v: lerp(.62, 1, min(1, v*4))*(1 if v < .8 else .8), lambda u, v: (tri_wave(u*5), tri_wave(v*1.5)))

def _csb_wood(mb, R, x, y, rz, w=.9, rows=4, r=.075, l=.42):
    """Catasta di tondelli contro il muro: le teste chiare guardano fuori."""
    with put(mb, x, y, 0, rz):
        if C.lod == 2:
            for q in range(2): _csb_beam(mb, R, [(-w/2+.05*q, 0, .16+.26*q), (w/2-.05*q, 0, .16+.26*q)], .17, '#8A6A4C')
            return
        k = round(w/(2*r)); z = r
        if C.lod: k = k//2; r *= 2; rows = max(1, rows//2); z = r
        for q in range(rows):
            for i in range(k-(q % 2)-(q == rows-1)): a = r*R.uniform(.84, 1.06); c = (i-(k-1-(q % 2)-(q == rows-1))/2)*2*r; j = R.uniform(-.04, .04); _csb_beam(mb, R, [(c, -l/2+j, z), (c+R.uniform(-.02, .02), l/2+j, z)], a, R.choice(('#7A5B42', '#6A4E38', '#8A6A4C')), n=L3(6, 5, 4), caps=(1, 0))
            z += r*1.76
        for sg in (-1, 1): _csb_beam(mb, R, [(sg*(w/2+.05), -.05, -.1), (sg*(w/2+.08), -.03, z+.10)], .04, OLDW, n=L3(6, 4, 3))

def _csb_cord(mb, P_, r, n=None, step=2.7):
    """Fune a due trefoli leggera: tubo con creste chiare che girano; pochi triangoli anche quando e' lunga."""
    P_ = [Vector(p) for p in P_]; n = n or L3(6, 4, 3)
    if C.lod == 0 and step:
        D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]; m = max(2, math.ceil(D[-1]/(step*r))); Q_, j = [], 0
        for i in range(m+1):
            q = D[-1]*i/m
            while j < len(D)-2 and q > D[j+1]: j += 1
            Q_.append(P_[j].lerp(P_[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j])))
        P_ = Q_
    vs, cs, m = [], [], len(P_)-1
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); a_ = d.cross(Vector((.31, .17, 1))).normalized(); b_ = a_.cross(d)
        for q in range(n): a = 2*math.pi*q/n+i*(.52 if C.lod == 0 else .4); e = q % 2 if n > 3 else 0; vs.append(p+(a_*math.cos(a)+b_*math.sin(a))*r*(.76 if e else 1.14)); cs.append(.44 if e else 1.08)
    with tint(mb, '#C49A5C'): mb.add(vs, [(i*n+q, (i+1)*n+q, (i+1)*n+(q+1) % n, i*n+(q+1) % n) for i in range(m) for q in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)

def _csb_creel(mb, R, x, y, r=.30, h=.46):
    """Nassa di vimini a cupola: tre cerchi, costole piegate e manico di corda."""
    k, m = L3(12, 8, 5), L3(12, 8, 5); g = lambda a, v: Vector((x+math.cos(a)*r*(1-.62*v**2.6), y+math.sin(a)*r*(1-.62*v**2.6), .02+h*v))
    if C.lod == 2:
        with tint(mb, '#7A6238'): mb.add([g(6.2832*i/m, v) for v in (0, .6, 1) for i in range(m)]+[Vector((x, y, h+.03))], [(j*m+i, j*m+(i+1) % m, j*m+m+(i+1) % m, j*m+m+i) for j in (0, 1) for i in range(m)]+[(2*m+i, 2*m+(i+1) % m, 3*m) for i in range(m)], [uv(W_NAT[1], .5, .5)]*(3*m+1), [.6]*m+[.8]*m+[1.]*m+[.4])
        return
    def rod(P_, r_, c):
        vs, cs, e = [], [], len(P_)-1
        for i, p in enumerate(P_):
            d = (P_[min(i+1, e)]-P_[max(i-1, 0)]).normalized(); a_ = d.cross(Vector((.3, .2, 1))).normalized(); b_ = a_.cross(d); vs += [p+(a_*math.cos(a)+b_*math.sin(a))*r_ for a in (0, 2.094, 4.189)]; cs += [.7, 1.1, .85]
        with tint(mb, c): mb.add(vs, [(i*3+q, i*3+3+q, i*3+3+(q+1) % 3, i*3+(q+1) % 3) for i in range(e) for q in range(3)], [uv(W_NAT[1], tri_wave(i*.2), .5) for i in range(len(vs))], cs)
    for i in range(k): rod([g(6.2832*i/k, v) for v in L3((0, .3, .6, .85, 1), (0, .6, 1), (0, 1))], L3(.013, .020, .02), '#8A6E40')
    for v in L3((.03, .22, .42, .62, .82, 1), (.03, .45, 1), ()): rod([g(6.2832*i/m, v)*1. for i in range(m+1)], .022 if v in (.03, 1) else .015, ('#A08450', '#7A6238')[int(v*10) % 2])
    if C.lod == 0: _csb_cord(mb, [Vector((x+.11*math.cos(a), y, h+.02+.12*math.sin(a))) for a in (0, .8, 1.57, 2.34, 3.14)], .018, 4, 0)

def _csb_plinth(mb, R, X, Y, z):
    """Zoccolo visto da lontano: un concio per volta, fronte e cima, stesse misure di quello scolpito."""
    for x, y, rz, w in face_sides(-X, X, -Y, Y):
        with put(mb, x, y, 0, rz):
            q = -.05
            while q < w+.02:
                l = min(R.uniform(.38, .72)*L3(1, 1, 1.8), w+.06-q); h = z+R.uniform(-.05, .06); d = R.uniform(.12, .17); j = .03
                with tint(mb, R.choice(('#8F857C', '#A3978B', '#7E756E'))): mb.add([(q, -d*.8, -.3), (q+l-.01, -d*.8, -.3), (q+l-.01-j, -d, h-.05), (q+j, -d, h-.05), (q+l-.01-j, .03, h), (q+j, .03, h)], [(0, 1, 2, 3), (3, 2, 4, 5)], [uv(S_PAINT[1], *e) for e in ((.1, .1), (.9, .1), (.9, .8), (.1, .8), (.9, .95), (.1, .95))], [.55, .55, 1., 1., 1.1, 1.1], smooth=False)
                q += l

def _csb_weight(mb, R, p, d, s):
    """Capo di fune che scende dalla gronda con un sasso legato in croce."""
    q = p+Vector((R.uniform(-.02, .02), 0, -d)); _csb_cord(mb, [p, q], L3(.040, .044, .05))
    c = q-Vector((0, 0, .115*s))
    with tint(mb, R.choice(('#A79C94', '#B4A698', '#8F8780'))): boulder(mb, R, tuple(c-Vector((0, 0, .15*s))), (.27*s, .23*s, .30*s), .10) if not C.lod else chunk(mb, R, tuple(c), (.25*s, .21*s, .28*s), False, False)
    if C.lod == 0:
        for a in (0, 1): _csb_cord(mb, [c+Vector((math.cos(e)*.140*s*(1-a), math.cos(e)*.122*s*a, math.sin(e)*.152*s)) for e in (6.2832*i/8 for i in range(9))], .020, 4, 0)

def _csb_ropes(mb, R, k, f):
    """Funi grosse che passano sopra lo scafo, scavalcano la chiglia e tirano giu' coi pesi."""
    for (x, twin), dr in zip(k['ropes'], k['drop']):
        s = 0 if x < 0 else 1; t0 = x/(k['Le'][s]*1.03); sk = R.uniform(-.05, .05); m = L3(11, 6, 4)
        for tw in range(twin if C.lod == 0 else 1):
            t = t0+tw*.045; T = lambda e: t+sk*e+.012*math.sin(e*5); arm = []
            for sg in (-1, 1): arm.append([f(T(sg*(1-w)), w, sg, .185 if w < .9 else .245) for w in (i/m*.985 for i in range(m+1))])
            low = [a[0]+Vector((0, sg*.055, -.10)) for a, sg in zip(arm, (-1, 1))]; low2 = [p+(Vector((0, -sg*.15, -.02)) if tw else Vector((0, -sg*.02, -.16))) for p, sg in zip(low, (-1, 1))]; P_ = [low2[0], low[0]]+arm[0]+arm[1][::-1]+[low[1], low2[1]]
            _csb_cord(mb, P_, L3(.046, .056, .06), L3(6, 4, 3))
            if not tw: [_csb_weight(mb, R, p, d, R.uniform(.95, 1.25)) for p, d in list(zip(low2, dr))[:L3(2, 2, 1)]]

def _csb_skiff(mb, R, x, y, rz, tilt, L=1.85):
    """Vecchio barchino sfasciato, sdraiato di fianco contro il muro con la chiglia verso fuori."""
    n, m = L3(16, 7, 5), L3(5, 3, 3); w, h = .36, .46
    def g(t, v): b = max(0, 1-abs(t)**2.6)**.7; a = math.pi*v; return Vector((L/2*t*(1+.06*math.sin(a)*-1), w*b*math.cos(a)+(.0), h*.30*abs(t)**2.4+h*(1-(.90*math.sin(a)**.8)*(b**.5 if b > 0 else 0))))
    n0 = len(mb.v)
    with put(mb, x, y, .24, rz, tilt):
        for q in range(2*m):
            v0, v1 = q/(2*m), (q+1)/(2*m); c = ('#7E6450', '#6B5444', '#8C7058', '#5E4C40')[(q*3) % 4]; up = q < m
            for kf, d in ((0, .022), (1, -.012)):
                P_ = lambda i, v: (lambda p: p+Vector((0, p.y, p.z-h)).normalized()*d*(1 if (v == (v0 if up else v1)) or kf else .2) if p.y or p.z != h else p)(g(-1+2*i/n, v)); vs = [P_(i, v) for i in range(n+1) for v in (v0, v1)]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; g0 = F[n//2]; nr = (vs[g0[1]]-vs[g0[0]]).cross(vs[g0[3]]-vs[g0[0]]); o = vs[g0[0]]-Vector((vs[g0[0]].x, 0, h)); fl = (nr.dot(o) < 0) != bool(kf)
                with tint(mb, c if not kf else '#9A7A5A'): mb.add(vs, [e[::-1] for e in F] if fl else F, [uv(W_PAINT[1], tri_wave(i/n*1.4+q*.3), .1+.8*j) for i in range(n+1) for j in (0, 1)], [(.95 if not kf else .55)*(1 if j else .85) for i in range(n+1) for j in (0, 1)], smooth=False)
        for v in (0, 1): _csb_beam(mb, R, [g(-1+2*i/L3(10, 6, 4), v) for i in range(L3(11, 7, 5))], .034, '#8A6E56', n=L3(6, 4, 3))
        if C.lod < 2: _csb_beam(mb, R, [g(-1, 0)+Vector((-.07, 0, .10))]+[g(-1+2*i/8, .5)-Vector((0, 0, .02)) for i in range(9)][::L3(1, 2, 4)]+[g(1, 0)+Vector((.03, 0, .04))], .036, '#6A5444', n=L3(6, 4, 3))
        if C.lod < 2: [_csb_beam(mb, R, [g(t, .06), g(t, .94)], .035, '#94765A', n=4) for t in (-.35, .3)]
    dz = -.05-min(v.z for v in mb.v[n0:]); dy = y+.36-max(v.y for v in mb.v[n0:]); mb.v[n0:] = [Vector((v.x, v.y+dy, v.z+dz)) for v in mb.v[n0:]]      # poggia a terra e contro il muro

def _csb_cabin(kind):
    k = CSB[kind]
    def go(R):
        """Capanna rosa sotto uno scafo rovesciato: chiglia in alto, punte che si arricciano, funi che lo legano coi pesi."""
        mb = MB(); X, Y, H, xd, xw = k['X'], k['Y'], k['H'], k['xd'], k['xw']; z = .30; top = z+H; Q = lambda s: random.Random('caseba '+kind+s); a_ = kind == 'a'; pi = PINK if a_ else PINK2
        if C.lod: _csb_plinth(mb, Q('zoccolo'), X+.05, Y+.05, z)
        else:
            with tint(mb, '#A99E93'): base_ring(mb, Q('zoccolo'), -X-.05, X+.05, -Y-.05, Y+.05, z, '#B9AEA2')
        f = _csb_hull(mb, k, Q); zt = _csb_under(f); _csb_walls(mb, Q('muro'), X, Y, pi, zt)
        with put(mb, xd, -Y, z): door(mb, Q('porta'), .92, 1.85, arch=False, col=TEAL, stones=False, step=False)
        with put(mb, xw, -Y-.03, z+.95): win(mb, Q('f1'), .62, .66, frame=TEAL, lit=True, shutters=TEAL if a_ else None)
        with put(mb, X+.02, 0, z+.95, 90): win(mb, Q('f2'), .62, .66, frame=TEAL, lit=True)
        with put(mb, -X-.02, 0, z+.95, -90): win(mb, Q('f3'), .62, .66, frame=TEAL, lit=True, shutters=TEAL)
        if a_:                                                                                    # dal porto si vede il retro: la porta guarda il sentiero
            for i, x in enumerate((.62, -1.06)):
                with put(mb, x, Y+.03, z+.95, 180): win(mb, Q('r%d' % i), .62, .66, frame=TEAL, lit=True, shutters=TEAL if i == 0 else None)
        W = Q('pali')                                                                             # pali di mare curvi: la testa entra sotto la falchetta
        for sx in (-1, 1):
            tops = []
            for sy in (-1, 1):
                x, y = sx*(X+.16), sy*(Y+.16); s = 0 if sx < 0 else 1; xt = sx*(X+.26); t_ = min((abs(f(-1+2*i/200, 0, sy).x-xt), i) for i in range(201))[1]; e_ = f(-1+2*t_/200, 0, sy); yt = e_.y-sy*.02; zz = e_.z; B_ = W.uniform(-.09, .09); tops.append(Vector((xt, yt, zz)))
                _csb_beam(mb, W, [(x+sx*.03, y, -.4), (x+sx*(.10+B_), y+sy*.03, .55), (x+sx*(.03-B_), y+sy*.01, 1.35), (x+sx*.04, y+sy*.04, 2.0), (xt, yt, zz+.03)][::L3(1, 1, 2)], [.155, .135, .118, .115, .125][::L3(1, 1, 2)], OLDW, n=L3(9, 5, 4))
                if C.lod < 1: wrap(mb, x+sx*.05, y+sy*.045, 2.08, .150, 4)
            zc = top+.22; ya = abs(yt)-.05; xb = sx*(X+.26)                                              # catena fra i due pali, coi remi e le pertiche messi via sopra
            _csb_beam(mb, W, [(xb, -ya, zc-.03), (xb, 0, zc+.05), (xb, ya, zc-.03)], .095, '#7A6250', n=L3(8, 5, 4))
            if C.lod < 2:
                _csb_beam(mb, W, [(xb, 0, zc+.03), (xb, 0, zt(xb, 0)+.03)], .07, '#7A6250', n=L3(7, 4, 3), caps=(0, 0))
                for q, yy in enumerate((-.42, -.28, .34, .48)[::L3(1, 2, 1)]): _csb_beam(mb, W, [(sx*(X-.05), yy, zc+.16+.02*q), (sx*(X+.92+.10*(q % 3)), yy+W.uniform(-.08, .08), zc+.13+.05*(q % 2))], .036, ('#9A7F62', '#84694F')[q % 2], n=L3(6, 4, 3))
                lantern(mb, W, sx*(X+.62), 0, zc-.10)
        _csb_ropes(mb, Q('funi'), k, f)
        G = Q('roba')
        for y, w, dp, h in ((-Y-.225, 1.30, .44, z), (-Y-.56, 1.62, .42, z/2)):                    # soglia: due lastre consumate
            worn(mb, G, (xd+G.uniform(-.04, .04), y, h), (w, dp, h+.12), rz=G.uniform(-.03, .03), rough=.05, col='#968B80')
        with tint(mb, '#A79C94'): [boulder(mb, G, (xd+sg*.86, -Y-.34+.1*sg, -.08), (.36, .40, .30), .14) if not C.lod else chunk(mb, G, (xd+sg*.84, -Y-.34+.1*sg, .05), (.32, .38, .26), False, False) for sg in (-1, 1)] if C.lod < 2 else None
        if a_:
            brick_stack(mb, G, .75, .52, zt(.75, .52)-.30, 4.85, .19)
            _csb_skiff(mb, G, 1.02, -Y-.52, 3, 52); lantern(mb, G, .16, -Y-.28, top-.38); lantern(mb, G, 1.62, -Y-.28, top-.42)
            goods(mb, G, 0, (('barrel', X+.42, -Y-.42), ('basket', .02, -Y-.86), ('crate', -X+.06, -Y-.60), ('rope', X+.55, -Y+.25))); _csb_creel(mb, G, -X-.50, .62, .32, .52)
            with put(mb, -X+.06, -Y-.60, .39): crate(mb, G, .42, .32)
            fish_heap(mb, G, .02, -Y-.86, .16, .16, 4) if not C.lod else None; _csb_wood(mb, G, -X-.32, -.62, -90, .95, 5)
        else:
            lantern(mb, G, -.14, -Y-.28, top-.36); lantern(mb, G, -1.42, -Y-.28, top-.42)
            with tint(mb, '#8E735A'):                                                              # banco da rete sotto la finestra
                for q in range(2): plank(mb, G, (-.92, -Y-.42-.21*q, .66), (1.25, .20, .07))
                for x in (-1.40, -.46): log(mb, G, (x, -Y-.36, 0), (x+.03, -Y-.36, .64), .05, wob=.1, seg=1); log(mb, G, (x, -Y-.68, 0), (x+.03, -Y-.62, .64), .05, wob=.1, seg=1)
            with put(mb, -1.24, -Y-.52, .70): crate(mb, G, .40, .24)
            with put(mb, -.62, -Y-.50, .70): merge(mb, basket(G, .17, .14))
            goods(mb, G, 0, (('basket', -1.18, -Y-.55), ('barrel', X+.02, -Y-.62), ('rope', X+.50, -Y+.1), ('barrel', -X-.42, -Y+.15), ('crate', -X-.40, .85)))
            _csb_creel(mb, G, -.66, -Y-.58, .24, .46); _csb_creel(mb, G, X+.58, -.62, .33, .54); _csb_creel(mb, G, X+.50, .02, .26, .42); _csb_wood(mb, G, X+.32, .82, 90, .80, 4)
        with tint(mb, '#A88A64'): [(log(mb, G, (X+.44+.10*i, -.42+.16*i, 0), (X+.09, -.38+.16*i, 1.85), .028, wob=.05, seg=1), plank(mb, G, (X+.085, -.38+.16*i, 2.0), (.05, .15, .5), long=2)) for i in range(2)] if a_ else None
        E = Q('erba'); cushions_(mb, E, [(E.uniform(-2, 2), Y+.25, 0, E.uniform(.16, .30)) for _ in range(5)]); tufts_at(mb, E, -X, X, Y+.1, Y+.5, 0, L3(12, 5, 3))
        for x0, x1 in ((-X-.5, xd-.85), (X+.12, X+.6) if a_ else (xd+.85, X+.5)): tufts_at(mb, E, x0, x1, -Y-.95, -Y-.35, 0, L3(5, 2, 1))
        return mb, [((-X-.05, -Y-.05, -.4), (X+.05, Y+.05, top+1.1)), ((xd-.65, -Y-.65, -.3), (xd+.65, -Y, 0), 0., z)]
    return go

LATE["coast_boat_cabin_a"] = weathered(_csb_cabin('a'))
LATE["coast_boat_cabin_b"] = weathered(_csb_cabin('b'))
