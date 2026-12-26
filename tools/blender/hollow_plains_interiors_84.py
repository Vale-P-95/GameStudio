# Scrivenhold: l'alloggio nelle ali lunghe del palazzo (D-055). Tre giovani copisti, tre letti-scrittoio, un camino solo.
# Uno e' ordinato (blu), uno e' sommerso di fogli (rosso), uno costruisce uccelli di carta (ocra): il grande uccello appeso l'hanno fatto insieme.
O84_X, O84_Y, O84_H = 4.5, 3.5, 3.42
O84_ST = ('#B5A794', '#A6998A', '#BFB19C', '#9C9186', '#AFA08E', '#A99C86')
O84_WD, O84_DK, O84_PL = '#6E4630', '#543424', ('#7E5638', '#8A6040', '#6E4A30', '#84583A')
O84_RED, O84_BLU, O84_OCR, O84_PAP = '#A83428', '#33487E', '#C8902E', '#EFE4C8'
O84_RIB = (-1.5, 1.5)
O84_WIN = (4.5, .74, 1.90, 2.22, 1.9)                                                                 # centro sul muro, davanzale, larghezza, altezza, acutezza dell'arco


# ---------- attrezzi
def o84_face(mb, P, col, toward, c=1.):
    """Campitura piana convessa che guarda sempre dalla parte data."""
    P = [Vector(p) for p in P]
    n = (P[1]-P[0]).cross(P[2]-P[1])
    if n.length < 1e-9:
        n = (P[1]-P[0]).cross(P[-1]-P[0])
    if n.dot(Vector(toward)) < 0:
        P = P[::-1]
    with tint(mb, col):
        mb.add(P, [tuple(range(len(P)))], [uv(PLASTER, .3+.2*(i % 2), .3) for i in range(len(P))], [c]*len(P), smooth=False)


def o84_half(H, z):
    """Mezza larghezza dell'apertura H = (centro, z0, larghezza, altezza, k) alla quota z; k = 0 architrave, 1 tutto sesto, piu' di 1 sesto acuto."""
    x, z0, w, h, k = H
    if not k:
        return w/2
    r = k*w/2
    cx = w/2-r
    hs = z0+h-math.sqrt(max(0., r*r-cx*cx))
    return w/2 if z <= hs else max(0., cx+math.sqrt(max(0., r*r-(z-hs)**2)))


def o84_wall(mb, R, w, h, holes=()):
    """Muro di conci grandi e chiari, giunti sottili, faccia appena bombata."""
    cut = sorted({0., h, *(q for H in holes for q in ((H[1], H[1]+H[3]) if not H[4] else (H[1],)) if q > .05)})
    for a, b in zip(cut, cut[1:]):
        n = max(1, round((b-a)/.33))
        Z = [lerp(a, b, i/n) for i in range(n+1)]
        for z0, z1 in zip(Z, Z[1:]):
            E = [lambda z: 0.]
            for H in sorted(holes):
                if z1 > H[1]+.02 and z0 < H[1]+H[3]-.02:
                    E += [lambda z, H=H: H[0]-o84_half(H, z), lambda z, H=H: H[0]+o84_half(H, z)]
            E.append(lambda z: w)
            for f, g in zip(E[::2], E[1::2]):
                a0, a1, b0, b1 = f(z0), f(z1), g(z0), g(z1)
                L = (b0+b1-a0-a1)/2
                if L < .03:
                    continue
                o84_face(mb, [(a0, 0, z0), (b0, 0, z0), (b1, 0, z1), (a1, 0, z1)], '#6E6258', (0, -1, 0), .8)
                k = max(1, round(L/R.uniform(.55, .85)))
                Q = [0.]+[(i+R.uniform(-.2, .2))/k for i in range(1, k)]+[1.]
                for q0, q1 in zip(Q, Q[1:]):
                    P = [(lerp(a0, b0, q0), z0), (lerp(a0, b0, q1), z0), (lerp(a1, b1, q1), z1), (lerp(a1, b1, q0), z1)]
                    cx, cz = sum(p[0] for p in P)/4, (z0+z1)/2
                    hw, hz = (P[1][0]-P[0][0]+P[2][0]-P[3][0])/4, (z1-z0)/2
                    if hw < .03:
                        continue
                    d, e = R.uniform(.026, .046), R.uniform(.90, 1.05)
                    sq = lambda g_: [(cx+(x-cx)*max(0, 1-g_/hw), cz+(z-cz)*max(0, 1-g_/hz)) for x, z in P]
                    A, B_, T = sq(.003), sq(.008), sq(.026)
                    r, u0, v0 = R.choice(S_PAINT), R.uniform(0, .4), R.uniform(0, .4)
                    with tint(mb, R.choice(O84_ST)):
                        mb.add([(x, 0, z) for x, z in A]+[(x, -d*.7, z) for x, z in B_]+[(x, -d, z) for x, z in T],
                               [(8, 9, 10, 11)]+[(s+i, s+(i+1) % 4, s+4+(i+1) % 4, s+4+i) for s in (0, 4) for i in range(4)],
                               [uv(r, u0+(x-cx)/1.5+.25, v0+(z-cz)/1.2+.2) for x, z in A+B_+T], [.6*e]*4+[.86*e]*4+[e]*4, smooth=False)


def o84_frieze(mb, R, x0, x1, z=2.86):
    """Fregio dipinto su tavola: fondo rosso cardinale, losanghe ocra, bolli blu."""
    w = x1-x0
    sh_F_box(mb, R, ((x0+x1)/2, -.058, z), (w, .030, .25), O84_RED, 0, None, .004)
    for s in (-1, 1):
        sh_F_box(mb, R, ((x0+x1)/2, -.066, z+s*.135), (w, .050, .034), O84_WD, 0, None, .008)
        o84_face(mb, [(x0, -.0745, z+s*.095-.007), (x1, -.0745, z+s*.095-.007), (x1, -.0745, z+s*.095+.007), (x0, -.0745, z+s*.095+.007)], O84_OCR, (0, -1, 0))
    n = max(1, round(w/.30))
    for i in range(n):
        x = x0+w*(i+.5)/n
        o84_face(mb, [(x-.085, -.0750, z), (x, -.0750, z-.070), (x+.085, -.0750, z), (x, -.0750, z+.070)], O84_OCR if i % 2 else '#E4D2A8', (0, -1, 0))
        o84_face(mb, [(x-.045, -.0762, z), (x, -.0762, z-.038), (x+.045, -.0762, z), (x, -.0762, z+.038)], O84_BLU, (0, -1, 0))


def o84_quilt(mb, R, w, L, z, cols, over=.20, mess=0., front=-1):
    """Trapunta a pezze: copre il materasso (lungo X) e ricade dal lato davanti; mess = quanto e' scomposta."""
    sd = R.uniform(0, 30)
    T = L+over

    def f(u, v):
        q = v*T
        y = front*(-L/2+min(q, L))
        dz = -max(0., q-L)
        r = .05*math.exp(-((q-L)/.07)**2)
        b = .050*(1-(2*min(1, q/L)-1)**4)*(1-abs(2*u-1)**6)
        k = .010+mess*.050
        return Vector((w*(u-.5)+mess*.06*math.sin(v*5+sd), y+front*(.018 if q > L else 0)+front*.010*math.sin(u*26+sd)*(q > L), z+b-r*.4+dz+k*n3((u*5, v*4, sd), 1.3)))
    nu, nv = 9, 7
    N = lambda u, v: (lambda a, b: a.cross(b).normalized())(f(min(1, u+.02), v)-f(max(0, u-.02), v), f(u, min(1, v+.02))-f(u, max(0, v-.02)))
    s0 = 1 if N(.5, .3).z > 0 else -1
    for i in range(nu):
        for j in range(nv):
            c = cols[(i*2+j*3+(i*j) % 2) % len(cols)]
            g = lambda a, b, k=0.: f((i+a)/nu, (j+b)/nv)+N((i+a)/nu, (j+b)/nv)*s0*(.010+.012*math.sin(math.pi*a)*math.sin(math.pi*b))
            with tint(mb, c):
                sheet(mb, lambda a, b: g(a, b), 3, 3, PLASTER, lambda a, b: .78+.24*math.sin(math.pi*a)**.5*math.sin(math.pi*b)**.5, lambda a, b: (.2+.2*a, .2+.2*b), flip=s0 < 0)
    with tint(mb, '#8A7A66'):
        sheet(mb, lambda u, v: f(u, v)-N(u, v)*s0*.004, 12, 10, PLASTER, .7, lambda u, v: (.3, .3), flip=s0 > 0)


O84_EL = lambda cx, cy, a, b, n=9, t=0.: [(cx+a*math.cos(6.2832*i/n)*math.cos(t)-b*math.sin(6.2832*i/n)*math.sin(t), cy+a*math.cos(6.2832*i/n)*math.sin(t)+b*math.sin(6.2832*i/n)*math.cos(t)) for i in range(n)]


def o84_motif(k, a=O84_RED, b=O84_BLU, c=O84_OCR):
    """Miniature senza scritte, in coordinate del foglio (0-1): campiture convesse (colore, punti)."""
    S = [(a, [(.06, .05), (.10, .05), (.10, .95), (.06, .95)]), (a, [(.90, .05), (.94, .05), (.94, .95), (.90, .95)]), (b, [(.12, .91), (.88, .91), (.88, .945), (.12, .945)]), (b, [(.12, .055), (.88, .055), (.88, .09), (.12, .09)])]
    S += [(c, O84_EL(x, y, .055, .04, 8)) for x in (.08, .92) for y in (.075, .925)]
    if k == 'bird':
        S += [(b, O84_EL(.48, .50, .21, .105, 11, .35)), (c, [(.36, .52), (.60, .55), (.30, .80)]), (a, [(.33, .45), (.38, .39), (.15, .28), (.14, .36)]), (b, O84_EL(.68, .64, .075, .055, 9)), (c, [(.74, .66), (.74, .62), (.83, .63)]), ('#6E8A48', [(.16, .22), (.86, .18), (.86, .205), (.16, .245)])]
    elif k == 'flower':
        S += [('#6E8A48', [(.48, .14), (.52, .14), (.52, .55), (.48, .55)]), ('#6E8A48', O84_EL(.36, .32, .14, .045, 8, .5)), ('#6E8A48', O84_EL(.64, .36, .14, .045, 8, -.5+3.14))]
        S += [((a, c)[i % 2], O84_EL(.5+.15*math.cos(1.0472*i+.5), .64+.105*math.sin(1.0472*i+.5), .095, .055, 8, 1.0472*i+.5)) for i in range(6)]+[(b, O84_EL(.5, .64, .065, .046, 9))]
    elif k == 'sun':
        S += [(c, [(.5+.35*math.cos(q-.13), .5+.25*math.sin(q-.13)), (.5+.35*math.cos(q+.13), .5+.25*math.sin(q+.13)), (.5+.13*math.cos(q), .5+.09*math.sin(q))][::-1]) for q in (.5236*i for i in range(12))]+[(a, O84_EL(.5, .5, .17, .12, 14)), (c, O84_EL(.5, .5, .10, .07, 12))]
    elif k == 'boat':
        S += [(b, [(.14, .14), (.86, .14), (.86, .30), (.14, .30)]), ('#7E9AB8', [(.14, .30), (.86, .30), (.86, .32), (.14, .32)]), (a, [(.30, .30), (.68, .30), (.80, .42), (.20, .42)]), (c, [(.50, .45), (.74, .45), (.50, .80)]), ('#E8C870', [(.47, .45), (.47, .72), (.30, .45)])]
    elif k == 'towers':
        S += [((b, a, '#7E9AB8')[i % 3], [(x, .14), (x+w, .14), (x+w, h), (x, h)]) for i, (x, w, h) in enumerate(((.16, .16, .50), (.34, .20, .62), (.56, .13, .44), (.70, .16, .55)))]+[(c, [(x-.02, h), (x+w+.02, h), (x+w/2, h+.16)]) for x, w, h in ((.16, .16, .50), (.34, .20, .62), (.56, .13, .44), (.70, .16, .55))]
    elif k == 'draft':                                                                                # ancora in lavorazione: solo il capolettera fiorito e i righi colorati
        S = [(a, [(.10, .68), (.40, .68), (.40, .90), (.10, .90)]), (c, O84_EL(.25, .79, .10, .072, 10)), (b, O84_EL(.25, .79, .05, .036, 8))]+[((b, c)[i % 3 == 2], [(x0, y), (x1, y), (x1, y+.014), (x0, y+.014)]) for i, (x0, x1, y) in enumerate(((.46, .90, .86), (.46, .86, .79), (.46, .90, .72), (.10, .88, .60), (.10, .90, .53), (.10, .80, .46)))]
    return S


def o84_page(mb, f, toward, k='bird', paper=O84_PAP, nu=5, nv=7, cols=(O84_RED, O84_BLU, O84_OCR), back=False):
    """Foglio miniato su una superficie f(u, v): due facce e le campiture dipinte sulla faccia davanti."""
    w = Vector(toward)

    def N(u, v):
        n = (f(min(1, u+.03), v)-f(max(0, u-.03), v)).cross(f(u, min(1, v+.03))-f(u, max(0, v-.03))).normalized()
        return n if n.dot(w) > 0 else -n
    s = (f(.53, .5)-f(.47, .5)).cross(f(.5, .53)-f(.5, .47)).dot(w) > 0
    with tint(mb, paper):
        sheet(mb, lambda u, v: f(u, v)+N(u, v)*.0015, nu, nv, PLASTER, lambda u, v: 1.-.12*(u in (0, 1) or v in (0, 1)), lambda u, v: (.2+.3*u, .2+.3*v), flip=not s)
        sheet(mb, lambda u, v: f(u, v)-N(u, v)*.0015, nu, nv, PLASTER, 1.0, lambda u, v: (.2+.3*u, .2+.3*v), flip=s)
    for i, (c, P) in enumerate(o84_motif(k, *cols) if k else ()):
        o84_face(mb, [f(u, v)+N(u, v)*(.0040+.00035*i) for u, v in P], c, N(P[0][0], P[0][1]))
        if back:                                                                                      # le campiture trapassano la carta sottile
            o84_face(mb, [f(u, v)-N(u, v)*(.0040+.00035*i) for u, v in P], c, -N(P[0][0], P[0][1]))


def o84_flat(mb, R, x, y, z, k='bird', w=.24, d=.32, rz=0, curl=.02, **q):
    """Foglio posato su un piano, un angolo che si alza."""
    e = R.uniform(.3, 1)*curl
    with put(mb, x, y, z, rz):
        o84_page(mb, lambda u, v: Vector((w*(u-.5), d*(v-.5), .002+e*(u*v)**4+e*.8*((1-u)*(1-v))**5)), (0, 0, 1), k, R.choice((O84_PAP, '#F2EAD4', '#E8DAB8')), 4, 5, **q)


def o84_ream(mb, R, x, y, z, h, w=.25, d=.33, rz=0, k=None, sl=.010):
    """Risma di fogli sfalsati; k = miniatura sul foglio di sopra."""
    n = max(2, round(h/.022))
    for i in range(n):
        with put(mb, x+R.uniform(-sl, sl), y+R.uniform(-sl, sl), z+h*(i+.5)/n, rz+R.uniform(-300, 300)*sl):
            sh_F_box(mb, R, (0, 0, 0), (w, d, h/n*.90), R.choice((O84_PAP, '#E6D6B2', '#F2EAD4')), 0, None, .002)
    o84_flat(mb, R, x, y, z+h, k, w, d, rz+R.uniform(-4, 4))
    return z+h


def o84_bird(mb, x, y, z, rz=0, s=.14, col=O84_PAP, wing=None, up=.5):
    """Uccello di carta piegata: corpo a barchetta, ali spezzate, collo e coda; s = mezza apertura d'ali."""
    wing = wing or col
    T = [((.0, -.42, .10), (-.13, 0, .10), (0, 0, -.16), 0), ((0, -.42, .10), (0, 0, -.16), (.13, 0, .10), 0), ((0, .42, .10), (0, 0, -.16), (-.13, 0, .10), 0), ((0, .42, .10), (.13, 0, .10), (0, 0, -.16), 0),
         ((0, -.30, .08), (-.035, -.36, .06), (0, -.72, .52), 0), ((0, -.30, .08), (.035, -.36, .06), (0, -.72, .52), 0), ((0, -.72, .52), (0, -.60, .42), (0, -.92, .42), 1),
         ((0, .30, .08), (-.06, .40, .08), (0, .95, .42), 0), ((0, .30, .08), (.06, .40, .08), (0, .95, .42), 0)]
    for e in (-1, 1):
        T += [((e*.03, -.26, .12), (e*.52, -.20, .12+up*.55), (e*.03, .26, .12), 1), ((e*.52, -.20, .12+up*.55), (e*.50, .17, .12+up*.50), (e*.03, .26, .12), 1), ((e*.52, -.20, .12+up*.55), (e*1.0, .10, .12+up*.62), (e*.50, .17, .12+up*.50), 1)]
    with put(mb, x, y, z, rz, s=s):
        for a, b, c, w in T:
            for d, g in (((0, 0, 0), 1), ((0, 0, -.012), 0)):
                P = [Vector(q)+Vector(d) for q in (a, b, c)]
                n = (P[1]-P[0]).cross(P[2]-P[0])
                t = (0, 0, 1) if abs(n.z) > .02*n.length else (1, 0, 0)
                o84_face(mb, P, wing if w else col, t if g else tuple(-q for q in t), 1. if g else .8)


def o84_lamp(mb, R, x, y, z, s=1.):
    """Lume da scrittoio: piedino d'ottone e paralume di carta oleata a pieghe."""
    with put(mb, x, y, z, s=s):
        turn(mb, [(0, 0, .6), (.055, 0, .7), (.058, .010, 1), (.020, .024, .9), (.012, .05, 1), (.018, .075, 1), (.010, .10, .9), (.010, .17, 1), (0, .172, 1)], BRASS, reg=PLASTER, n=14)
        n = 28
        f = lambda u, v: (lambda a, r: Vector((r*math.cos(a), r*math.sin(a), .13+.13*v)))(6.2832*u, lerp(.088, .050, v)*(1+.045*(round(u*n) % 2)))
        with glow(mb, '#FFC878'):
            sh_c = lambda u, v: .62+.34*math.sin(math.pi*v)
            sheet(mb, f, n, 3, PLASTER, sh_c, lambda u, v: (.4, .4), flip=False, smooth=False)
        with tint(mb, '#E8C890'):
            sheet(mb, lambda u, v: f(u, v)*.96+Vector((0, 0, .008)), n, 2, PLASTER, .9, lambda u, v: (.4, .4), flip=True, smooth=False)
        ring_rod(mb, (0, 0, .13), .090, .003, BRASS, 16)


# ---------- finestra sul canale
def o84_canal(mb, w, h):
    """Oltre la vetrata: il canale fra le case dai tetti d'ardesia, le finestre accese, il ponte e una barca col lume."""
    WINDOWS.append((mb.M.copy(), w*.9, h*.92))
    o = getattr(mb, 'sky', False)
    mb.sky = True
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a if isinstance(a, tuple) else hx(a), b if isinstance(b, tuple) else hx(b)))
    lay = [0]

    def poly(P, col):
        lay[0] += 1
        y = .06-.0011*lay[0]
        c = col if isinstance(col, list) else [hx(col)]*len(P)
        q = [(x*w/2, y, z*h) for x, z in P]
        mb.add(q, [tuple(range(len(P)))], [uv(PLASTER, .4, .4)]*len(P), c, smooth=False)

    def rect(x0, x1, z0, z1, c0, c1=None):
        poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [hx(c0)]*2+[hx(c1 or c0)]*2)

    def house(x, ww, z0, z1, wall, roof, peak, lit=2, side=0):
        rect(x, x+ww, z0, z1, wall)
        poly([(x-.02, z1), (x+ww+.02, z1), (x+ww*(.5+side), z1+peak)], [hx(roof)]*2+[mix(roof, '#8FA0C8', .5)])
        Q = random.Random(int(x*100)+7)
        k = max(1, int(ww/.085))
        for i in range(k):
            for j in range(max(1, int((z1-z0)/.075))):
                if Q.random() < .30*lit:
                    a, b = x+ww*(i+.5)/k, z0+.035+.075*j
                    rect(a-.018, a+.018, b, b+.036, '#FFB24E', '#FFD88A')
    try:
        with glow(mb, '#FFFFFF'):
            mb.t = None
            cs = lambda u, v: mix(mix('#FFC07A', '#D898A8', (v-.40)*4.2), '#6C8CC8', (v-.62)*3.0) if n3((u*3, v*9, 2), 1.) < .16 else mix(mix('#FFDCA8', '#F0B4B8', (v-.40)*4.2), '#9CB4E0', (v-.62)*3.0)
            sheet(mb, lambda u, v: Vector((w*(u-.5), .10, h*v)), 16, 24, PLASTER, cs, lambda u, v: (.4, .4), flip=False)
            for i, (x, ww, z1, p) in enumerate(((-1., .30, .50, .10), (-.72, .20, .47, .07), (-.50, .13, .55, .22), (-.36, .24, .46, .08), (-.10, .20, .48, .09), (.12, .10, .58, .26), (.24, .26, .47, .08), (.52, .22, .51, .09), (.76, .26, .48, .08))):
                house(x, ww, .36, z1, ('#A8A0B8', '#B4A4B0', '#9C98B4')[i % 3], '#5E709C', p, 1)
            rect(-1, 1, 0, .37, '#4878A0', '#C8B4B8')                                                  # acqua
            Q = random.Random(3)
            for _ in range(46):
                x, z = Q.uniform(-.9, .9), Q.uniform(.01, .35)
                l = Q.uniform(.03, .12)*(1.25-z)
                poly([(x-l, z), (x, z-.004), (x+l, z), (x, z+.004)], Q.choice(('#F0B070', '#5E80B0', '#8E8AB4', '#FFC880')))
            rect(-.42, .42, .355, .385, '#8A7C88', '#A8949A')                                          # ponte sui suoi piloni
            for x in (-.40, 0, .40):
                rect(x-.035, x+.035, .30, .365, '#7A6E80', '#94848E')
            for x in (-.32, .32):
                poly([(x-.012, .385), (x+.012, .385), (x+.012, .44), (x-.012, .44)], '#4A4458')
                poly([(x-.022, .435), (x+.022, .435), (x, .475)], '#FFD27E')
            house(-1.02, .36, .10, .70, '#D0B49C', '#46608E', .16, 2.0, .1)                            # quinte vicine: riva sinistra e destra
            house(-.70, .22, .20, .58, '#E0C4A4', '#5672A0', .13, 2.2)
            house(.68, .40, .08, .66, '#D8B898', '#4A6492', .18, 2.0, -.1)
            house(.50, .20, .20, .55, '#C8AC98', '#5672A0', .12, 2.4)
            poly([(-1, .0), (-.55, .0), (-.46, .20), (-1, .20)], [hx('#6A5C62'), hx('#6A5C62'), hx('#9A8480'), hx('#9A8480')])
            poly([(.62, .0), (1, .0), (1, .20), (.48, .20)], [hx('#64585E'), hx('#64585E'), hx('#94807C'), hx('#94807C')])
            poly([(-.20, .115), (.16, .115), (.24, .165), (-.29, .165)], '#5E3A34')                   # barca con le balle di carta
            for x in (-.13, .0):
                rect(x-.055, x+.055, .160, .215, '#C8AE88', '#E8D2A8')
            rect(.115, .125, .16, .25, '#4A342E')
            poly([(.095, .235), (.145, .235), (.12, .285)], '#FFD27E')
    finally:
        mb.sky = o


def o84_window(mb, R):
    """Finestra gotica alta: strombo di pietra, due luci, rosetta di vetri colorati, sedile nel vano col cuscino."""
    x, z0, w, h, k = O84_WIN
    P = arch_pts(w, h, k, 0., 18)
    r = k*w/2
    cx = w/2-r
    hs = h-math.sqrt(r*r-cx*cx)
    top = lambda q: hs+math.sqrt(max(0, r*r-(abs(q)-cx)**2)) if abs(q) < w/2 else hs
    with put(mb, x, 0, z0):
        for p, q in zip(P, P[1:]):
            c = Vector((0, 0, h*.4))
            m = Vector(((p[0]+q[0])/2, 0, (p[1]+q[1])/2))
            o84_face(mb, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .30, q[1]), (p[0], .30, p[1])], '#C2B49E', c-m, .86)
        with put(mb, 0, .27, 0):
            o84_canal(mb, w+.06, h+.02)
        arch_ring(mb, R, w-.02, h, k, 0, O84_ST[:3], .20, -.03, .27, .15)
        S = '#B8AA96'
        T = lambda pts, rr=.030: tube(mb, [(a, .13, b) for a, b in pts], rr, col=S, n=8, reg=S_PAINT[0], k=3)
        T([(0, 0), (0, .5), (0, hs+.02), (0, hs+.10)], .036)
        T([(-w/2+.02, .0), (-w/2+.02, hs)], .036)
        T([(w/2-.02, .0), (w/2-.02, hs)], .036)
        a = w/4
        for s in (-1, 1):                                                                             # archetti delle due luci e contorno
            T([(s*w/2*.98, hs-.02), (s*(a+.33), hs+.34), (s*a, hs+.62)])
            T([(s*.0, hs-.02), (s*(a-.33), hs+.34), (s*a, hs+.62)])
            T([(s*q, top(q)-.02) for q in (w/2-.015, w/2*.86, w/2*.6, w/2*.3, .01)], .036)
            for z in (.42, .84) if hs > .9 else (.30, .62):
                box(mb, R, (s*w/4, .135, z), (w/2-.04, .018, .020), IRONC, 0, bev=.004)
        zc = hs+.98
        ring_rod(mb, (0, .13, zc), .235, .024, S, 26, 'y', S_PAINT[0])
        o2 = getattr(mb, 'sky', False)
        for i in range(8):                                                                            # rosetta: spicchi rossi, blu e ocra accesi dal cielo
            q0, q1 = .7854*i+.05, .7854*(i+1)-.05
            with glow(mb, '#FFFFFF'):
                mb.t = None
                mb.add([(.065*math.cos((q0+q1)/2), .125, zc+.065*math.sin((q0+q1)/2))]+[(.215*math.cos(lerp(q0, q1, j/4)), .125, zc+.215*math.sin(lerp(q0, q1, j/4))) for j in range(5)], [tuple(range(6))], [uv(PLASTER, .4, .4)]*6, [hx(('#D8402E', '#4A70C8', '#F0A83A', '#4A70C8')[i % 4])]*6, smooth=False)
        turn_y_at(mb, (0, .12, zc), .062, .022, S)
        for i in range(8):
            rod(mb, (.05*math.cos(.7854*i), .125, zc+.05*math.sin(.7854*i)), (.225*math.cos(.7854*i), .125, zc+.225*math.sin(.7854*i)), .009, S, n=6, reg=S_PAINT[0])
        box(mb, R, (0, -.02, -.045), (w+.30, .34, .09), '#C2B49E', 0, bev=.02)
    with put(mb, x, 0, 0):                                                                            # sedile di pietra sotto la finestra
        for i in range(4):
            stone_box(mb, R, (lerp(-.72, .72, i/3), -.26, .20), (.475, .50, .40), O84_ST[i % 5])
        soft(mb, (0, -.27, .395), (1.84, .46, .13), O84_RED, 5, .02, 40, 9)
        for q, c, a in ((-.66, O84_BLU, 14), (.70, O84_OCR, -18)):
            with put(mb, q, -.14, .49, a, 12):
                soft(mb, (0, 0, 0), (.38, .15, .36), c, 3.0, .03, 22, 12)
        for q in range(9):
            soft(mb, (-.80+.20*q, -.27, .512), (.030, .030, .014), O84_OCR, 2, 0, 8, 5)


# ---------- costole e soffitto
def o84_ribs(rm, R):
    """Due archi di pietra traversi su pilastri addossati: reggono i travetti dipinti e dividono la sala in tre campate."""
    mc = rm.g['Ceiling']
    y0 = O84_Y-.13
    for x in O84_RIB:
        for g, s in (('WallBack', 1), ('WallFront', -1)):
            m = rm.g[g]
            stone_box(m, R, (x, s*(O84_Y-.15), .11), (.44, .34, .22), O84_ST[3])
            for i in range(5):
                stone_box(m, R, (x, s*(O84_Y-.12), .22+.34*(i+.5)), (.31+.012*(i % 2), .24, .336), O84_ST[(i*2) % 5], .03)
            stone_box(m, R, (x, s*(O84_Y-.14), 1.98), (.40, .30, .12), O84_ST[2])
            box(m, R, (x, s*(O84_Y-.125), 1.86), (.335, .262, .040), O84_RED, 0, bev=.006)
            box(m, R, (x, s*(O84_Y-.125), .30), (.335, .262, .030), O84_BLU, 0, bev=.006)
        with put(mc, x, 0, 0, 90):
            E = lambda t: (lambda a, b, c: a.lerp(b, t).lerp(b.lerp(c, t), t))(Vector((-y0, 0, 2.04)), Vector((-2.62, 0, 3.02)), Vector((0, 0, 3.16)))
            n = 13
            for s in (-1, 1):
                P = [E(i/n) for i in range(n+1)]
                P = [Vector((s*p.x, 0, p.z)) for p in P]
                for i, (p, q) in enumerate(zip(P, P[1:])):
                    v = q-p
                    N = Vector((-v.z*s*-1, 0, v.x*s*-1)).normalized()
                    N = N if N.z > 0 else -N
                    c = (p+q)/2+N*.11
                    arch_stone(mc, R, tuple(c), (v.length*1.03, .30, .22), O84_ST[(i*3) % 6], Matrix.Rotation(-math.atan2(v.z*s, v.x*s), 4, 'Y'))
                    for e in (-1, 1):                                                                 # rinfianco d'intonaco fino ai travetti
                        o84_face(mc, [(p.x, e*.10, p.z+.12), (q.x, e*.10, q.z+.12), (q.x, e*.10, O84_H), (p.x, e*.10, O84_H)], '#B4A182', (0, e, 0), .86)
                        a, b = p+N*.115, q+N*.115
                        o84_face(mc, [a+Vector((0, e*.152, 0))-N*.012, b+Vector((0, e*.152, 0))-N*.012, b+Vector((0, e*.152, 0))+N*.012, a+Vector((0, e*.152, 0))+N*.012], O84_RED if i % 2 else O84_OCR, (0, e, 0))
            stone_box(mc, R, (0, 0, 3.25), (.30, .36, .30), O84_ST[2])
            for e in (-1, 1):                                                                         # chiave con la stella dipinta
                for i in range(8):
                    q = .7854*i
                    o84_face(mc, [(0, e*.184, 3.25), (.045*math.cos(q-.3), e*.184, 3.25+.045*math.sin(q-.3)), (.11*math.cos(q), e*.184, 3.25+.11*math.sin(q)), (.045*math.cos(q+.3), e*.184, 3.25+.045*math.sin(q+.3))], O84_OCR if i % 2 else O84_RED, (0, e, 0))


def o84_ceiling(rm, R):
    """Soffitto dipinto: fondo blu notte con stelle d'ocra fra i travetti, sotto ai travetti losanghe rosse e crema."""
    m = rm.g['Ceiling']
    X, Y, H = O84_X, O84_Y, O84_H
    ys = [lerp(-Y+.10, Y-.10, i/13) for i in range(14)]
    for a, b in ((-X, -1.5), (-1.5, 1.5), (1.5, X)):
        for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
            sheet_ = lambda u, v: Vector((lerp(a, b, u), lerp(y0, y1, v), H))
            sh_c_grid(m, sheet_, 6, 1, ('#3A5088', '#34497E')[i % 2], (0, 0, -1), 1., W_PAINT[1], lambda u, v: (.1+.8*u, .3+.4*v))
            for j in range(4):
                x, y = lerp(a, b, (j+.5+(.25 if i % 2 else -.15))/4.1), (y0+y1)/2+R.uniform(-.05, .05)
                r = R.uniform(.045, .075)
                for t in (0, .7854):
                    for s in (0, 1.5708):
                        c, d = math.cos(t+s), math.sin(t+s)
                        q = r*(1 if t == 0 else .62)
                        o84_face(m, [(x+c*q, y+d*q, H-.004-.001*(t > 0)-.0005*(s > 0)), (x-d*q*.2, y+c*q*.2, H-.004-.001*(t > 0)-.0005*(s > 0)), (x-c*q, y-d*q, H-.004-.001*(t > 0)-.0005*(s > 0)), (x+d*q*.2, y-c*q*.2, H-.004-.001*(t > 0)-.0005*(s > 0))], '#E8B94E', (0, 0, -1))
        for i, y in enumerate(ys):
            x0, x1 = a+.10, b-.10
            box(m, R, ((x0+x1)/2, y, H-.085), (x1-x0, .125, .17), O84_WD, 0, bev=.012)
            n = 8
            for j in range(n):
                x = lerp(x0, x1, (j+.5)/n)
                o84_face(m, [(x-.13, y, H-.1715), (x, y-.045, H-.1715), (x+.13, y, H-.1715), (x, y+.045, H-.1715)], (O84_RED, '#E4D2A8', O84_OCR)[(i+j) % 3], (0, 0, -1))
            for s in (-1, 1):
                o84_face(m, [(x0, y+s*.064, H-.12), (x1, y+s*.064, H-.12), (x1, y+s*.064, H-.095), (x0, y+s*.064, H-.095)], O84_RED if i % 2 else O84_OCR, (0, s, 0))


def o84_floor(b, R):
    """Pavimento a ottagoni di pietra grigia calda coi tozzetti rossi e blu."""
    B = rect_poly(-O84_X, O84_X, -O84_Y, O84_Y)
    under(b, B, '#5E544C', -.03)
    s, k = .50, .115
    for i in range(-10, 11):
        for j in range(-8, 9):
            cx, cy = i*s, j*s
            h = s/2
            tile(b, R, clip([(cx-h+k, cy-h), (cx+h-k, cy-h), (cx+h, cy-h+k), (cx+h, cy+h-k), (cx+h-k, cy+h), (cx-h+k, cy+h), (cx-h, cy+h-k), (cx-h, cy-h+k)], B), R.choice(('#A89C8E', '#9A9086', '#B4A794', '#8F867E')), S_PAINT, gap=.005, bev=.012)
            tile(b, R, clip([(cx+h, cy+h-k), (cx+h+k, cy+h), (cx+h, cy+h+k), (cx+h-k, cy+h)], B), (O84_RED, '#3E5484')[(i+j) % 2], PLASTER, gap=.005, bev=.010)


# ---------- letti-scrittoio
O84_WHO = dict(tidy=(O84_BLU, ('#33487E', '#4A6298', '#33487E', '#D8CBA8', '#5E78A8')), drown=(O84_RED, ('#A83428', '#C25A40', '#E0C9A0', '#8E2A24', '#C8902E')), birds=(O84_OCR, ('#C8902E', '#DDB468', '#EFE0BC', '#A83428', '#4A6298')))


def p_o84_deskbed(R, who='tidy', side=1):
    """Letto a soppalco con lo scrittoio sotto, nicchia gotica di legno dipinto; side = lato della scaletta. Schiena a y = 0."""
    mb = MB()
    L, D, Z = 2.36, 1.06, 1.60
    main, qc = O84_WHO[who]
    hx_ = L/2-.05
    for x in (-hx_, hx_):
        for y, h in ((-.05, 2.32), (-D+.05, 2.50)):
            box(mb, R, (x, y, h/2), (.10, .10, h), O84_WD, 2, bev=.016)
            box(mb, R, (x, y, .06), (.13, .13, .12), O84_DK, 2, bev=.014)
        turn(mb, [(.045, 2.50, .8), (.060, 2.52, 1), (.034, 2.55, .9), (.062, 2.61, 1), (.040, 2.67, 1), (0, 2.71, 1)], main, (x, -D+.05, 0), W_PAINT[1], 14)
    xl = side*(hx_-.46)                                                                               # ritto della scaletta
    box(mb, R, (xl, -D+.05, 1.12), (.07, .08, 2.24), O84_WD, 2, bev=.014)
    for i in range(5):
        z = .27+.27*i
        rod(mb, (xl, -D+.045, z), (side*hx_, -D+.045, z), .024, '#94683E', n=10, reg=W_PAINT[1])
    for y in (-.05, -D+.05):
        box(mb, R, (0, y, Z-.07), (L-.12, .075, .16), O84_WD, 0, bev=.014)
    for i in range(6):
        box(mb, R, (0, -.10-(D-.20)*(i+.5)/6, Z-.01), (L-.16, (D-.20)/6-.006, .030), O84_PL[i % 4], 0, bev=.005)
    for i in range(9):                                                                                # fondo a doghe: scuro sotto, dipinto sopra
        x = lerp(-hx_+.05, hx_-.05, (i+.5)/9)
        box(mb, R, (x, -.030, Z/2+.02), ((L-.2)/9-.006, .026, Z), O84_PL[(i*3) % 4], 2, bev=.004)
        box(mb, R, (x, -.030, Z+.32), ((L-.2)/9-.006, .026, .62), main, 2, bev=.004)
    for x in (-hx_, hx_):
        box(mb, R, (x, -D/2, Z+.16), (.045, D-.18, .30), main, 1, bev=.010)
        box(mb, R, (x, -D/2, Z+.33), (.07, D-.16, .05), O84_WD, 1, bev=.012)
    # sponda davanti: tavola dipinta con archetti
    a, b = sorted((xl, -side*hx_))
    box(mb, R, ((a+b)/2, -D+.05, Z+.15), (b-a-.06, .034, .25), main, 0, bev=.006)
    box(mb, R, ((a+b)/2, -D+.05, Z+.30), (b-a-.04, .060, .050), O84_WD, 0, bev=.012)
    n = 6
    for i in range(n):
        x = lerp(a+.06, b-.06, (i+.5)/n)
        w = (b-a)/n*.36
        o84_face(mb, [(x-w, -D+.0315, Z+.05), (x+w, -D+.0315, Z+.05), (x+w, -D+.0315, Z+.14), (x+w*.55, -D+.0315, Z+.20), (x, -D+.0315, Z+.245), (x-w*.55, -D+.0315, Z+.20), (x-w, -D+.0315, Z+.14)], '#8E7A58' if who == 'tidy' else '#BDA67C', (0, -1, 0))
        o84_face(mb, [(x-w*.5, -D+.030, Z+.13), (x, -D+.030, Z+.07), (x+w*.5, -D+.030, Z+.13), (x, -D+.030, Z+.19)], (O84_RED, O84_BLU, O84_OCR)[i % 3], (0, -1, 0))
    # arco gotico della nicchia: sopra (cielo del letto) e sotto (scrittoio)
    for z, zt, c in ((2.02, 2.60, O84_WD), (1.06, 1.50, O84_DK)):
        x0, x1 = (-hx_, hx_) if z > 2 else (a, b)
        for s, e in ((x0, 1), (x1, -1)):
            m = (x0+x1)/2
            curve_seg(mb, R, (s, -D+.05, z), (s+e*.10, -D+.05, zt-.06), (m, -D+.05, zt), (.055, .085), c, 7)
    turn_y_at(mb, (0, -D+.02, 2.61), .075, .07, main)
    turn_y_at(mb, (0, -D-.012, 2.61), .040, .02, O84_OCR if who != 'birds' else O84_RED)
    for x in (-hx_, hx_):
        curve_seg(mb, R, (x, -.05, 2.25), (x, -D*.4, 2.46), (x, -D+.05, 2.44), (.05, .06), O84_WD, 5)
    curtain(mb, -side*(hx_-.30), 2.44, .52, .80, main if who != 'birds' else '#DDB468', -side, -D+.0)       # tenda raccolta dalla parte del cuscino
    rod(mb, (-side*(hx_-.03), -D+.0, 2.44), (-side*(hx_-.72), -D+.0, 2.44), .010, BRASS)
    # letto
    soft(mb, (0, -D/2, Z+.01), (L-.20, D-.20, .16), '#E6DAC0', 6, .02, 40, 9)
    hs = -side
    if who == 'drown':
        with put(mb, .06*side, -D/2+.02, 0, 3):
            o84_quilt(mb, R, L-.62, D-.24, Z+.155, qc, .06, .9)
    else:
        with put(mb, .16*side, -D/2, 0):
            o84_quilt(mb, R, L-.62, D-.22, Z+.150, qc, .03, .10 if who == 'tidy' else .45)
    with put(mb, hs*(hx_-.27), -D/2, Z+.14, 90, 0, 0):
        soft(mb, (0, 0, 0), (.62, .34, .17), '#EFE4CC', 3.2, .05, 24, 12)
        if who != 'tidy':
            with put(mb, .10, -.12*side, .10, 25, 18):
                soft(mb, (0, 0, 0), (.44, .30, .13), qc[1], 3.0, .06, 22, 11)
    # scrittoio
    zt = .76
    for i in range(3):
        box(mb, R, (0, -.06-.60*(i+.5)/3, zt-.022), (L-.22, .196, .044), O84_PL[(i+1) % 4], 0, bev=.010)
    dx = side*(hx_-.30)
    for x in (dx-.21, dx+.21):
        box(mb, R, (x, -.36, .37), (.030, .54, .70), O84_WD, 2, bev=.006)
    for i in range(3):
        z = .15+.215*i
        box(mb, R, (dx, -.625, z), (.385, .030, .195), main if i % 2 == 0 else O84_PL[1], 0, bev=.010)
        soft(mb, (dx, -.655, z-.016), (.040, .034, .032), BRASS, 2, 0, 9, 7)
    box(mb, R, (-dx, -.36, .37), (.045, .50, .70), O84_WD, 2, bev=.010)
    box(mb, R, (0, -.13, 1.115), (L-.24, .20, .030), O84_PL[1], 0, bev=.008)
    for x in (-hx_+.12, 0, hx_-.12):
        curve_seg(mb, R, (x, -.045, .95), (x, -.07, 1.07), (x, -.20, 1.095), (.03, .035), O84_WD, 4)
    zt += .001
    u = -side                                                                                         # lato libero dello scrittoio
    o84_lamp(mb, R, u*.86, -.20, zt, 1.12)
    if who == 'tidy':
        with put(mb, .10*side, -.03, 1.13):
            for i in range(17):                                                                       # libri per altezza e per colore
                h = .27-.0062*i
                box(mb, R, (-.78+.052*i, -.10, h/2), (.046, .16, h), (O84_BLU, '#4A6298', '#5E78A8', '#7E94B0', '#A8A088')[i//4], 2, bev=.006)
                box(mb, R, (-.78+.052*i, -.182, h*.8), (.048, .006, .012), O84_OCR, 0, bev=.002)
        o84_ream(mb, R, dx-.02, -.21, zt, .05, .24, .32, 0, 'towers', .001)
        o84_flat(mb, R, u*.10, -.40, zt, 'draft', .30, .40, 0, .004)
        box(mb, R, (u*.31, -.40, zt+.008), (.040, .42, .012), '#B98A56', 1, bev=.003)
        for i, c in enumerate((O84_RED, '#C25A40', O84_OCR, '#DDB468', '#6E8A48', '#4A6298', O84_BLU)):  # vasetti in fila, dal caldo al freddo
            turn(mb, [(0, 0, .6), (.024, 0, .7), (.028, .012, 1), (.028, .040, 1), (.024, .045, 1), (.022, .036, .7)], '#E4D8C0', (u*(-.18+.066*i), -.115, zt), PLASTER, 12)
            turn(mb, [(.022, .034, 1), (0, .037, 1)], c, (u*(-.18+.066*i), -.115, zt), PLASTER, 10)
        for i in range(6):
            rod(mb, (u*(.40+.030*i), -.50, zt+.006), (u*(.40+.030*i), -.33+.012*i, zt+.006), .0055, ('#94683E', '#C8902E')[i % 2], .003, 6, W_PAINT[1])
        with put(mb, hs*-.30, -.36, Z+.21):                                                          # coperta ripiegata a spigolo
            for i in range(3):
                soft(mb, (.35*side*0, 0, .045*i), (.42, .56, .052), ('#D8CBA8', '#33487E', '#D8CBA8')[i], 7, .01, 22, 7)
        for i, k in enumerate(('boat', 'sun', 'flower')):
            with put(mb, u*(-.42+.36*i), -.046, .80, 0, 90):
                o84_flat(mb, R, 0, .14, 0, k, .20, .26, 0, 0.)
        o84_bird(mb, u*.62, -.44, zt+.030, 0, .085, '#DDB468', O84_RED)
    elif who == 'drown':
        with put(mb, 0, -.03, 1.13):
            Q = random.Random(4)
            x = -.98
            while x < .92:
                h, t, l = Q.uniform(.17, .29), Q.uniform(.035, .07), Q.choice((0, 0, 8, -9, 14))
                with put(mb, x+t/2, -.10, 0, 0, 0, l):
                    box(mb, R, (0, 0, h/2), (t, .16, h), Q.choice((O84_RED, '#8E5A3A', '#7E3A30', O84_OCR, '#5E78A8', '#6E7A4E')), 2, bev=.006)
                x += t+.012+(.035 if l else 0)
        for i, (x, y, h, k, a) in enumerate(((-.50, -.24, .24, 'sun', 9), (-.16, -.22, .13, 'bird', -12), (.20, -.26, .30, 'flower', 5), (.52, -.22, .18, 'boat', 20), (.02, -.46, .05, 'draft', -8), (.40, -.50, .07, 'towers', -24))):
            o84_ream(mb, R, x*u, y, zt, h, .23, .31, a, k, .022)
        o84_bird(mb, u*.21, -.27, zt+.335, 40, .085, '#5E78A8', O84_BLU)
        for i, (x, w, k, a) in enumerate(((-.62, .24, 'bird', 4), (-.18, .22, 'sun', -5), (.22, .25, 'draft', 3), (.56, .22, 'towers', -3))):   # fogli che scivolano dallo scrittoio e dal letto
            f = lambda p, v, x=x, w=w, a=a: Vector((u*x+w*(p-.5)+.004*a*(v-.5), -.52-.16*min(1, (1-v)*2.2)-.012*math.sin(p*5+x*9), zt+.012-max(0., (1-v)-.42)*.40*.9))
            o84_page(mb, f, (0, -1, .4), k, R.choice((O84_PAP, '#E8DAB8')), 4, 9)
        for i, (x, w, k) in enumerate(((-.52, .26, 'boat'), (-.10, .24, 'flower'), (.30, .26, 'bird'))):
            f = lambda p, v, x=x, w=w: Vector((x+w*(p-.5)+.05*(v-.5)*(1 if x < 0 else -1), -D+.015-.018*math.sin(math.pi*v)-.012*math.sin(p*6+x*8), Z+.345-.36*(1-v)*(1-.06*p)))
            o84_page(mb, f, (0, -1, 0), k, R.choice((O84_PAP, '#E8DAB8')), 4, 7)
        for i in range(5):
            o84_flat(mb, R, R.uniform(-.55, .5), -D/2+R.uniform(-.24, .24), Z+.25+.012*i, ('sun', 'draft', 'towers', 'boat', 'bird')[i], .24, .32, R.uniform(0, 360), .05)
        for x, y, s in ((.70*u, -.52, .055), (.66*u, -.30, .05)):
            sh_d_crumple(mb, R, Vector((x, y, zt+.024)), s, O84_PAP)
    else:
        with put(mb, 0, -.03, 1.13):
            for i in range(9):                                                                        # carte colorate in rotoli e fogli piegati
                scroll(mb, R, (-.92+.055*i, -.10, .030), .18, .025)
            for i in range(8):
                box(mb, R, (-.30, -.10, .010+.018*i), (.26, .17, .015), (O84_RED, O84_OCR, '#5E78A8', '#E4D2A8', '#6E8A48', '#C25A40', O84_BLU, '#DDB468')[i], 0, bev=.003)
            for i, c in enumerate((O84_PAP, O84_RED, '#5E78A8', '#DDB468', '#C25A40', O84_PAP)):
                o84_bird(mb, .02+.16*i, -.11, .022, -20+17*i, .068, c, up=.8)
        o84_flat(mb, R, -u*.02, -.36, zt, 'bird', .34, .40, 12, .02)
        with put(mb, u*.28, -.40, zt+.03, 25):                                                        # ala grande in costruzione: stecche e fogli
            for i in range(7):
                q = math.radians(18+20*i)
                rod(mb, (0, -.02, .01), (.30*math.cos(q), .24*math.sin(q)-.05, .10*math.sin(q)+.02), .004, '#B98A56', .0025, 5, W_PAINT[1])
                if i < 5:
                    g = lambda a_, b_, q=q: Vector(((.06+.24*b_)*math.cos(q+(a_-.5)*.34), (.06+.18*b_)*math.sin(q+(a_-.5)*.34)-.05, .10*math.sin(q)*b_+.035))
                    o84_page(mb, g, (0, 0, 1), None, (O84_RED, O84_OCR, '#E4D2A8', '#5E78A8', O84_BLU)[i], 2, 3)
        sh_c_scissors(mb, u*-.30, -.52, zt+.004, 30)
        for i in range(7):
            o84_flat(mb, R, R.uniform(-.5, .55), -.50+R.uniform(-.1, .1), zt+.002+.0015*i, None, .035, .10, R.uniform(0, 360), .01)
        for i in range(9):                                                                            # stormo appeso sotto al letto e al cielo della nicchia
            x = lerp(-.86, .86, i/8)*u
            d = (.20, .34, .16, .28, .42, .18, .30, .22, .36)[i]
            y = -.30-.42*((i*5 % 9)/9)
            rod(mb, (x, y, 1.53), (x, y, 1.53-d), .0016, '#D8C8A0', n=4)
            o84_bird(mb, x, y, 1.53-d-.02, 40*i, .085, (O84_PAP, '#DDB468', O84_PAP, '#C25A40', '#7E94B0')[i % 5], (O84_PAP, O84_OCR, O84_RED, '#E4D2A8', O84_BLU)[i % 5], .5+.2*(i % 3))
        for i in range(5):
            x = lerp(-.7, .7, i/4)
            z = 2.50-.30*abs(x)**1.6
            rod(mb, (x, -D+.05, z), (x, -D+.05, z-.20-.06*(i % 2)), .0016, '#D8C8A0', n=4)
            o84_bird(mb, x, -D+.05, z-.23-.06*(i % 2), 25*i, .095, ('#C25A40', O84_PAP, '#DDB468', O84_PAP, '#7E94B0')[i], up=.8)
    return mb


# ---------- camino
def p_o84_hearth(R):
    """Camino comune: colonnine, arco ribassato di conci, cappa che sale al soffitto coi tre uccelli di maiolica, bollitore sulla gru di ferro."""
    mb = MB()
    W, D, op = 1.96, .64, .60
    dk = '#3A302C'
    o84_face(mb, [(-op, -.10, 0), (op, -.10, 0), (op, -.10, 1.1), (-op, -.10, 1.1)], '#4A3C36', (0, -1, 0), .8)
    for s in (-1, 1):
        o84_face(mb, [(s*op, -.10, 0), (s*op, -D, 0), (s*op, -D, 1.1), (s*op, -.10, 1.1)], '#6A5A50', (-s, 0, 0), .8)
        for i in range(3):
            stone_box(mb, R, (s*(op+.19), -D/2, .13+.29*i+.145), (.37, D, .285), O84_ST[(i*2+(s > 0)) % 5])
        stone_box(mb, R, (s*(op+.19), -D/2-.03, .065), (.44, D+.08, .13), O84_ST[3])
        x = s*(op+.17)
        turn(mb, [(.095, .13, .7), (.105, .16, 1), (.075, .20, .8), (.068, .24, 1), (.064, .78, 1), (.074, .80, .8), (.070, .83, 1), (.115, .93, 1), (.125, .96, 1), (.10, .965, .8)], '#C6B8A2', (x, -D-.045, 0), S_PAINT[0], 20)
        ring_rod(mb, (x, -D-.045, .81), .075, .010, O84_RED, 18)
    r = 1.02
    c0 = .98-math.sqrt(r*r-op*op)
    n = 9
    for i in range(n):                                                                                # arco ribassato: conci a ventaglio
        q = math.asin(op/r)
        a = lerp(-q, q, (i+.5)/n)
        arch_stone(mb, R, ((r+.13)*math.sin(a), -D/2-.02, c0-.10+(r+.13)*math.cos(a)), ((r+.13)*2*q/n+.004, D+.05, .27+.04*(i == n//2)), O84_ST[(i*2) % 5], Matrix.Rotation(a, 4, 'Y'))
    for s in (-1, 1):
        stone_box(mb, R, (s*(op+.23), -D/2, 1.10), (.42, D, .27), O84_ST[1])
    stone_box(mb, R, (0, -D/2-.06, 1.30), (W+.24, D+.16, .10), '#C6B8A2', .03)
    stone_box(mb, R, (0, -D/2-.03, 1.235), (W+.10, D+.06, .05), O84_ST[3], .02)
    H = O84_H
    hw = lambda z: lerp(.86, .40, min(1, max(0, (z-1.35)/1.35))**.8)                                   # cappa a corsi che si stringono
    dp = lambda z: lerp(.58, .34, min(1, max(0, (z-1.35)/1.35))**.8)
    m = 9
    for j in range(m):
        z0, z1 = lerp(1.35, H, j/m), lerp(1.35, H, (j+1)/m)
        w0, w1, d0, d1 = hw(z0), hw(z1), dp(z0), dp(z1)
        k = 4 if j < 3 else 3
        off = .5 if j % 2 else 0
        Q = sorted({0., 1., *((i+off)/k for i in range(1 if not off else 0, k))})
        F = [([(lerp(-w0, w0, a), -d0, z0), (lerp(-w0, w0, b), -d0, z0), (lerp(-w1, w1, b), -d1, z1), (lerp(-w1, w1, a), -d1, z1)], Vector((0, -1, .2))) for a, b in zip(Q, Q[1:])]
        F += [([(s*w0, -d0, z0), (s*w0, 0, z0), (s*w1, 0, z1), (s*w1, -d1, z1)], Vector((s, 0, .2))) for s in (-1, 1)]
        for P, t in F:
            P = [Vector(p) for p in P]
            c = sum(P, Vector())/4
            nn = (P[1]-P[0]).cross(P[2]-P[0]).normalized()
            nn = nn if nn.dot(t) > 0 else -nn
            o84_face(mb, P, '#7A6E62', t, .8)
            g = lambda e, o: [p+(c-p).normalized()*e+nn*o for p in P]
            A, B_, T = g(.004, .0), g(.010, .024), g(.034, .034)
            f = 1 if (P[1]-P[0]).cross(P[2]-P[0]).dot(t) > 0 else -1
            reg, e = R.choice(S_PAINT), R.uniform(.92, 1.05)
            uu, vv = (P[1]-P[0]).normalized(), nn.cross((P[1]-P[0]).normalized())
            with tint(mb, R.choice(O84_ST)):
                mb.add(A+B_+T, [q_[::f] for q_ in [(8, 9, 10, 11)]+[(s+i, s+(i+1) % 4, s+4+(i+1) % 4, s+4+i) for s in (0, 4) for i in range(4)]], [uv(reg, .4+(p-c).dot(uu)/1.5, .4+(p-c).dot(vv)/1.2) for p in A+B_+T], [.6*e]*4+[.86*e]*4+[e]*4, smooth=False)
    # tre formelle di maiolica: un uccello per ciascuno
    sl = math.atan2(dp(1.55)-dp(2.0), .45)
    for i, (c, x) in enumerate(((O84_RED, -.36), (O84_BLU, 0), (O84_OCR, .36))):
        z = 1.66
        with put(mb, x, -dp(z)-.050, z, 0, -math.degrees(sl)):
            box(mb, R, (0, 0, 0), (.27, .040, .27), '#EFE6D2', 0, bev=.010)
            for s in (-1, 1):
                for q in ([(s*.118, -.13), (s*.128, -.13), (s*.128, .13), (s*.118, .13)], [(-.13, s*.118), (.13, s*.118), (.13, s*.128), (-.13, s*.128)]):
                    o84_face(mb, [(a, -.0225, b) for a, b in q], c, (0, -1, 0))
            f = -1 if i == 2 else 1
            for col, P in ((c, O84_EL(-.01, -.02, .062, .034, 11, .35)), (c, O84_EL(.052, .032, .024, .020, 9)), ('#8E8A9A', [(-.03, -.01), (.03, .0), (-.065, .072)]), (c, [(-.05, -.04), (-.04, -.055), (-.10, -.075), (-.10, -.05)]), (O84_OCR if i < 2 else O84_RED, [(.072, .040), (.072, .026), (.098, .030)])):
                o84_face(mb, [(f*a, -.0235-.0006*(col == '#8E8A9A'), b) for a, b in P], col, (0, -1, 0))
    # fuoco, alari, gru col bollitore
    stone_box(mb, R, (0, -D/2+.02, .03), (2*op, D-.12, .06), '#8A7A6E')
    with put(mb, 0, -.36, .10):
        embers(mb, R, .74, .30, 26, .07, .75)
    for s in (-1, 1):
        tube(mb, [(s*.36, -.14, .16), (s*.36, -.52, .15), (s*.36, -.58, .10), (s*.36, -.60, .06)], .014, col=IRONC, n=7, reg=PLASTER)
        turn(mb, [(.026, .06, .8), (.016, .10, 1), (.014, .30, 1), (.028, .33, 1), (.024, .37, 1), (0, .39, 1)], IRONC, (s*.36, -.56, 0), PLASTER, 10)
    for a, b, r_ in (((-.42, -.28, .22), (.42, -.30, .21), .058), ((-.40, -.43, .21), (.38, -.41, .22), .052), ((-.30, -.33, .31), (.34, -.40, .32), .048)):
        log(mb, R, a, b, r_, r_*.9, wob=.12, seg=2)
    with put(mb, 0, -.36, .28):
        flame(mb, R, .40, .20, 5)
    rod(mb, (.52, -.24, .08), (.52, -.24, .96), .016, IRONC)
    tube(mb, [(.52, -.24, .90), (.30, -.34, .92), (.05, -.40, .91)], .012, col=IRONC, n=7, reg=PLASTER)
    rod(mb, (.52, -.24, .62), (.24, -.355, .90), .010, IRONC)
    rod(mb, (.05, -.40, .905), (.05, -.40, .80), .007, IRONC)
    iron_kettle(mb, R, .05, -.40, .565, .80, a=70)
    # mensola
    zz = 1.352
    for x, c, s in ((-.92, O84_RED, 1.1), (-.79, O84_BLU, 1.1), (-.66, O84_OCR, 1.1)):
        mug(mb, x, -.62, zz, c, s)
    turn(mb, [(0, 0, .6), (.055, 0, .7), (.070, .05, 1), (.062, .12, 1), (.040, .15, .9), (.046, .17, 1), (.034, .165, .6)], '#D8CBA8', (.78, -.60, zz), PLASTER, 18)
    for i in range(7):
        a = 6.2832*i/7
        rod(mb, (.78+.015*math.cos(a), -.60+.015*math.sin(a), zz+.10), (.78+.055*math.cos(a), -.60+.055*math.sin(a), zz+.30+.02*(i % 3)), .005, ('#94683E', O84_RED, O84_OCR)[i % 3], .004, 6, W_PAINT[1])
        soft(mb, (.78+.057*math.cos(a), -.60+.057*math.sin(a), zz+.30+.02*(i % 3)), (.016, .016, .040), (O84_RED, O84_BLU, O84_OCR)[i % 3], 2, 0, 7, 6)
    stone_box(mb, R, (0, -D-.24, .015), (W+.10, .46, .030), '#8F867E', .008)                         # lastra davanti alla bocca
    rod(mb, (-.90, -D-.10, .03), (-.99, -D+.10, .86), .010, IRONC)                                    # attizzatoio appoggiato alla spalla
    return mb


# ---------- scaffale alto con la scala sulla rotaia
def p_o84_tall_shelf(R, L=3.0, H=2.66, d=.34):
    """Scaffale alto dei tre: quattro campate, cimasa ad archetti, rotaia d'ottone. Schiena a y = 0."""
    mb = MB()
    n = 4
    w = L/n
    for i in range(n+1):
        box(mb, R, (-L/2+w*i, -d/2, H/2), (.055, d, H), O84_WD, 2, bev=.012)
    for i in range(n):
        x = -L/2+w*(i+.5)
        box(mb, R, (x, -.012, H/2), (w-.05, .022, H-.05), '#7E5638', 2, bev=.004)
    Z = (.10, .50, .90, 1.28, 1.64, 1.98, 2.31)
    for j, z in enumerate(Z):
        for i in range(n):
            x = -L/2+w*(i+.5)
            box(mb, R, (x, -d/2, z-.015), (w-.05, d-.02, .032), O84_PL[(i+j) % 4], 0, bev=.007)
            h = (Z+(H-.02,))[j+1]-z-.05
            k = ('box', 'scrolls', 'books', 'flat', 'books', 'reams')[(i*5+j*2) % 6] if j else ('box', 'reams')[(i) % 2]
            with put(mb, x, -.02, z+.002):
                if k == 'box':                                                                        # cassette col frontale dipinto
                    for q in (-1, 1):
                        c = (O84_RED, O84_BLU, O84_OCR)[(i+j+(q > 0)) % 3]
                        box(mb, R, (q*w*.225, -d/2+.02, min(h, .27)/2), (w*.41, d-.08, min(h, .27)), c, 0, bev=.012)
                        turn_y_at(mb, (q*w*.225, -d+.055, min(h, .27)/2), .022, .020, BRASS)
                elif k == 'reams':
                    for q in (-1, 0, 1):
                        o84_ream(mb, R, q*w*.29, -.15, 0, h*R.uniform(.35, .8), .19, .24, R.uniform(-4, 4), None, .006)
                else:
                    fill_archive(mb, R, w-.10, h, k)
    box(mb, R, (0, -d/2, H+.02), (L+.10, d+.06, .06), O84_WD, 0, bev=.018)
    for i in range(n):                                                                                # cimasa
        x = -L/2+w*(i+.5)
        for s in (-1, 1):
            curve_seg(mb, R, (x+s*(w/2-.04), -d+.0, H-.30), (x+s*(w/2-.07), -d+.0, H-.05), (x, -d+.0, H-.015), (.035, .05), O84_WD, 5)
        turn_y_at(mb, (x, -d-.02, H+.02), .035, .02, (O84_RED, O84_BLU, O84_OCR, O84_RED)[i])
    rod(mb, (-L/2-.04, -d-.10, 2.12), (L/2+.04, -d-.10, 2.12), .018, BRASS, n=12)
    for i in range(n+1):
        rod(mb, (-L/2+w*i, -d+.01, 2.12), (-L/2+w*i, -d-.10, 2.12), .012, BRASS)
    return mb


def p_o84_rail_ladder(R, H=2.12, out=.50):
    """Scala a pioli su rotaia: ganci d'ottone sulla barra, rotelle a terra. La barra e' a y = 0, il piede a y = -out."""
    mb = MB()
    hw = .21
    T = lambda z: -out+out*(z/H)-.035
    for s in (-1, 1):
        seg(mb, R, (s*hw, T(.05), .05), (s*hw, T(H+.16), H+.16), (.036, .075), O84_WD, .010)
        tube(mb, [(s*hw, T(H)+.02, H-.06), (s*hw, -.035, H+.02), (s*hw, 0, H+.034), (s*hw, .028, H+.012), (s*hw, .026, H-.030)], .010, col=BRASS, n=7, reg=PLASTER)
        with put(mb, s*(hw+.035), T(.05), .050, 90):
            turn_y_at(mb, (0, 0, 0), .050, .030, '#7A4A2A')
            turn_y_at(mb, (0, 0, 0), .020, .042, BRASS)
    for i in range(8):
        z = .24+.255*i
        box(mb, R, (0, T(z), z), (2*hw+.01, .085, .028), '#94683E', 0, bev=.008)
    return mb


# ---------- organetto, uccello grande, filo, lanterne, stendardi, tappeto
def p_o84_organ(R):
    """Organetto da camera: canne di stagno in due file, tastiera corta, mantice rosso da tirare con la mano sinistra."""
    mb = MB()
    W, D, h = .98, .46, .74
    for s in (-1, 1):
        for y in (-.05, -D+.05):
            turn(mb, [(.022, 0, .6), (.030, .03, .9), (.020, .07, .9), (.030, .20, 1), (.022, .34, .9), (.032, .38, 1)], O84_WD, (s*(W/2-.05), y, 0), W_PAINT[1], 12)
        box(mb, R, (s*(W/2-.03), -D/2, .57), (.05, D, .38), O84_BLU, 2, bev=.012)
    box(mb, R, (0, -.20, .55), (W-.10, .34, .34), O84_BLU, 0, bev=.010)
    box(mb, R, (0, -.375, .55), (W-.24, .012, .24), O84_RED, 0, bev=.004)
    for i in range(5):
        x = lerp(-.29, .29, i/4)
        o84_face(mb, [(x-.055, -.3825, .55), (x, -.3825, .46), (x+.055, -.3825, .55), (x, -.3825, .64)], O84_OCR, (0, -1, 0))
    box(mb, R, (0, -D/2, h), (W+.04, D+.04, .045), O84_WD, 0, bev=.014)
    box(mb, R, (0, -.36, h+.045), (.74, .20, .05), O84_DK, 0, bev=.008)                               # tastiera
    for i in range(16):
        x = -.335+.0447*i
        box(mb, R, (x, -.375, h+.078), (.041, .17, .016), '#F0E4C6', 1, bev=.003)
        if i % 7 not in (2, 6) and i < 15:
            box(mb, R, (x+.022, -.345, h+.092), (.020, .10, .016), O84_RED, 1, bev=.003)
    box(mb, R, (0, -.16, h+.09), (.86, .20, .14), O84_WD, 0, bev=.012)
    zb = h+.16
    for f, (y, m) in enumerate(((-.105, 13), (-.205, 12))):
        for i in range(m):
            t = i/(m-1)
            L = lerp(.92, .30, t)*(1 if f == 0 else .74)
            r = lerp(.030, .015, t)
            x = lerp(-.37, .37, t)+(0 if f == 0 else .0)
            turn(mb, [(r*.35, 0, .6), (r*.9, .075, .9), (r, .080, 1), (r, L, 1), (r*.82, L, .7), (r*.82, L-.03, .4)], '#C4BEB0' if (i+f) % 3 else '#D0B06A', (x, y, zb), PLASTER, 12)
            o84_face(mb, [(x-r*.55, y-r*.93, zb+.082), (x+r*.55, y-r*.93, zb+.082), (x, y-r*1.03, zb+.125)], '#5A4A42', (0, -1, 0))
    seg(mb, R, (-.44, -.245, zb+.42), (.44, -.245, zb+.16), (.035, .055), O84_RED, .008)               # traversa che tiene le canne
    for s, z in ((-1, 1.10), (1, .52)):
        box(mb, R, (s*.43, -.15, zb+z/2-.02), (.05, .22, z), O84_WD, 2, bev=.012)
        turn(mb, [(.024, 0, .8), (.034, .015, 1), (.020, .035, .9), (.034, .07, 1), (0, .10, 1)], O84_OCR, (s*.43, -.15, zb+z-.02), W_PAINT[1], 12)
    n = 6                                                                                             # mantice a soffietto sul fianco
    for i in range(n):
        x = -W/2-.035-.040*i
        for q, k in ((0, 1.), (.020, .80)):
            box(mb, R, (x-q, -.22, .56), (.018, .32*k, .30*k), '#9A3A2C' if q == 0 else '#7A2C24', 2, bev=.006)
    box(mb, R, (-W/2-.035-.040*n, -.22, .56), (.024, .35, .33), O84_WD, 2, bev=.010)
    tube(mb, [(-W/2-.29, -.22, .60), (-W/2-.36, -.22, .62), (-W/2-.36, -.22, .50), (-W/2-.29, -.22, .52)], .010, col=BRASS, n=7, reg=PLASTER)
    return mb


def p_o84_great_bird(R):
    """Il grande uccello di carta dei tre: stecche di legno, penne ritagliate da fogli sbagliati, ognuno ha colorato la sua fila. Origine alle corde, becco verso -Y."""
    mb = MB()
    sh = lambda c: tuple_hex(c, R.uniform(.92, 1.08))

    def feather(p, d, up, L, w, c, tip):
        p, d, up = Vector(p), Vector(d).normalized(), Vector(up).normalized()
        s = d.cross(up).normalized()
        up = s.cross(d)
        f = lambda u, v: p+d*(L*v)+s*(w*(u-.5)*(math.sin(math.pi*min(1, .22+.70*v))**.7))+up*(-.10*L*v*v-.016*abs(2*u-1)+.004)
        for e, z in ((1, .0014), (-1, -.0014)):
            for a, b, cc in ((0, .72, c), (.72, 1., tip)):
                sh_c_grid(mb, lambda u, v: f(u, lerp(a, b, v))+up*z, 2, 5 if a == 0 else 2, cc, up*e, 1. if e > 0 else .86, smooth=False)
        rod(mb, tuple(p+up*.004), tuple(f(.5, .93)+up*.004), .0035, '#B98A56', .0015, 4, W_PAINT[1])
    for s in (-1, 1):
        W = lambda t: Vector((s*(.07+.80*t), -.10-.16*math.sin(math.pi*min(1, t*1.15))+.20*t*t, .02+.26*math.sin(math.pi*.62*t)-.05*t))
        tube(mb, [W(i/7) for i in range(8)], .011, .006, '#94683E', 7, W_PAINT[1], 3)
        for row, (m, L0, L1, w, c, tip, dz) in enumerate(((11, .34, .46, .115, O84_BLU, '#D8CBA8', -.010), (10, .24, .28, .105, O84_OCR, O84_PAP, .006), (9, .13, .16, .095, O84_RED, '#DDB468', .022))):
            for i in range(m):
                t = (i+.3)/m
                a = lerp(math.radians(88), math.radians(28), t**1.3)
                feather(W(t)+Vector((0, .004, dz)), (s*math.cos(a), math.sin(a), -.10+.12*t), (0, 0, 1), lerp(L0, L1, t), w, sh(c), tip)
    for i in range(9):                                                                                # coda
        a = lerp(-.55, .55, i/8)
        feather((.03*(i-4)*.6, .34, .01+.004*(i % 2)), (math.sin(a), math.cos(a), -.10), (0, 0, 1), .44-.14*abs(a), .10, sh((O84_RED, O84_OCR, O84_BLU)[i % 3]), O84_PAP)
    f = lambda q: (.0+.115*math.sin(math.pi*min(1, max(0, q))**.8)+.012)                              # corpo a coste di carta
    n, m = 14, 16
    B = lambda u, v: (lambda a, r: Vector((r*math.cos(a), -.42+.84*v, r*.92*math.sin(a)-.02+.09*max(0, .3-v)*3*.5)))(6.2832*u, f(v)*(1+.05*(round(v*m) % 2)))
    with tint(mb, '#EFE4C8'):
        sheet(mb, B, n, m, PLASTER, lambda u, v: .92 if round(v*m) % 2 else 1.03, lambda u, v: (.3+.2*u, .3+.3*v), flip=True, smooth=False)
    soft(mb, (0, -.50, .035), (.135, .185, .135), O84_RED, 2.2, 0, 16, 11)
    turn_p = [(0, 0, .8), (.036, .004, 1), (.020, .09, 1), (.002, .17, 1)]
    with put(mb, 0, -.575, .100, 0, 100):
        turn(mb, turn_p, O84_OCR, reg=PLASTER, n=10)
    for s in (-1, 1):
        soft(mb, (s*.052, -.545, .108), (.022, .028, .028), '#3A2C28', 2, 0, 9, 7)
        for y in (-.22, .22):
            rod(mb, (s*.30, y*.6-.05, .23), (s*.30, y*.6-.05, .60), .0022, '#D8C8A0', n=4)
    for i in range(3):
        rod(mb, (0, -.44, .15), (.03*(i-1), -.36, .27-.02*abs(i-1)), .005, O84_OCR, .003, 5)
    return mb


def p_o84_page_line(R, L, ks, w=.30, h=.42, sag=.10, first=.25):
    """Filo coi fogli miniati ad asciugare, da (0, 0, 0) a (L, 0, 0); davanti a -Y. ks = miniature."""
    mb = MB()
    Z = lambda x: -sag*4*(x/L)*(1-x/L)
    tube(mb, [(L*i/16, 0, Z(L*i/16)) for i in range(17)], .0055, col=ROPE, n=6, reg=PLASTER, k=1)
    n = len(ks)
    for i, k in enumerate(ks):
        x = lerp(first, L-first, i/max(1, n-1))
        ph, s = R.uniform(0, 6), R.uniform(-.03, .03)
        z = Z(x)
        hh = h*R.uniform(.94, 1.06)
        f = lambda u, v: Vector((x+w*(u-.5)+s*(1-v), -.012-.018*(1-v)*math.sin(u*5+ph)-.05*(1-v)**3*math.sin(ph), z+Z(x+w*(u-.5))-Z(x)-.004-hh*(1-v)))
        o84_page(mb, f, (0, -1, 0), k, R.choice(('#F6EED8', '#F4E8CC')), 5, 7, back=True)
        for q in (-1, 1):
            sh_d_peg(mb, R, x+q*w*.36, -.006, z+.012, q*4)
    return mb


def p_o84_paper_lamps(R):
    """Tre lanterne di carta pieghettata a quote diverse, una per colore; dentro, un lume a olio nel bicchiere. z = 0 e' l'anello all'arco."""
    mb = MB()
    turn_y_at(mb, (0, 0, -.02), .045, .05, IRONC)
    for x, y, d, r, c, g in ((-.02, -.34, .46, .165, O84_RED, '#FF7448'), (.04, .30, .30, .150, O84_BLU, '#7E9CE8'), (0, .02, .74, .190, O84_OCR, '#FFC060')):
        tube(mb, [(0, 0, -.03), (x*.5, y*.6, -.10), (x, y, -.16), (x, y, -d+r*.9)], .006, col=ROPE, n=6, reg=PLASTER, k=4)
        n = 36
        zc = -d
        S = lambda u, v, k=1.: (lambda a, p, q: Vector((x+q*math.sin(p)*math.cos(a), y+q*math.sin(p)*math.sin(a), zc-q*.92*math.cos(p))))(6.2832*u, lerp(.30, math.pi-.30, v), r*k*(1+.045*(1 if round(u*n) % 2 else -1)))
        with glow(mb, g):
            sheet(mb, S, n, 9, PLASTER, lambda u, v: (.44+.44*math.sin(math.pi*v)**2)*(1. if round(u*n) % 2 else .82), lambda u, v: (.4, .4), flip=False, smooth=False)
        for z in (-1, 1):
            turn(mb, [(r*.20, -.012, .8), (r*.34, -.010, 1), (r*.34, .010, 1), (r*.20, .012, 1)], c, (x, y, zc+z*r*.90), PLASTER, 18)
        tube(mb, [(x, y, zc-r*.90), (x, y, zc-r*.90-.05), (x, y, zc-r*.90-.10)], .006, col=c, n=6, reg=PLASTER)
        turn(mb, [(.003, -.10, .7), (.018, -.09, .8), (.012, -.012, 1), (.014, 0, 1), (0, .008, 1)], c, (x, y, zc-r*.90-.08), PLASTER, 10)
    return mb


def p_o84_banner(R, w=.56, h=1.55, k=0):
    """Stendardo rosso cardinale: orlo ocra, tre uccelli in volo, punta e nappe. z = 0 e' l'asta."""
    mb = MB()
    rod(mb, (-w/2-.09, -.06, 0), (w/2+.09, -.06, 0), .016, O84_WD, reg=W_PAINT[1])
    for s in (-1, 1):
        soft(mb, (s*(w/2+.10), -.06, -.026), (.05, .05, .052), O84_OCR, 2, 0, 12, 8)
        rod(mb, (s*w*.38, 0, .0), (s*w*.38, -.06, .0), .009, IRONC)
    ed = lambda u: h-.24*(1-abs(2*u-1))*-1-.24
    f = lambda u, v: Vector((w*(u-.5), -.062-.020*(1-.6*v)*math.sin(u*10+k*2)-.012, -(1-v)*ed(u)))
    N = Vector((0, -1, 0))
    with tint(mb, O84_RED):
        sheet(mb, lambda u, v: f(u, v)+N*.0015, 22, 14, PLASTER, lambda u, v: .84+.18*math.sin(u*10+k*2+1.4), lambda u, v: (.2+.3*u, .2+.5*v), flip=False)
        sheet(mb, lambda u, v: f(u, v)-N*.0015, 22, 14, PLASTER, .7, lambda u, v: (.2+.3*u, .2+.5*v), flip=True)
    P = lambda u, v, e=.006: f(u, v)+N*e
    for a, b in ((.05, .10), (.90, .95)):
        for i in range(10):
            o84_face(mb, [P(a, i/10), P(b, i/10), P(b, (i+1)/10), P(a, (i+1)/10)], O84_OCR, N)
    for v0, v1 in ((.05, .075), (.93, .955)):
        for i in range(12):
            u0, u1 = lerp(.10, .90, i/12), lerp(.10, .90, (i+1)/12)
            o84_face(mb, [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], O84_OCR, N)
    for i, (c, v) in enumerate((('#EFE4C8', .74), (O84_OCR, .52), ('#8FA4CC', .30))):
        g = 1 if (i+k) % 2 else -1
        for Q in ([(-.24, .035), (-.02, .0), (.02, .035)], [(-.02, .0), (.24, .055), (.02, .035)], [(-.05, .002), (.0, -.045), (.05, .012), (.0, .03)], [(-.035, -.028), (.02, -.035), (.10, -.075), (.05, -.078)], [(-.05, .0), (-.02, .022), (-.11, .036)]):
            o84_face(mb, [P(.5+g*x, v+z, .0075) for x, z in Q], c, N)
    for u in (0, .5, 1):
        p = f(u, 0)
        turn(mb, [(.003, -.11, .7), (.020, -.10, .8), (.013, -.02, 1), (.016, 0, 1), (0, .010, 1)], O84_OCR, tuple(p), PLASTER, 10)
    return mb


def p_o84_round_rug(R, r=1.18):
    """Tappeto tondo di trecce di stoffa cucite a spirale."""
    mb = MB()
    n = 15
    C_ = (O84_RED, '#8E2A24', O84_RED, O84_OCR, O84_BLU, '#33487E', '#D8CBA8', O84_RED, '#8E2A24', O84_BLU, O84_OCR, O84_RED, '#8E2A24', '#D8CBA8', O84_BLU)
    for i in range(n):
        r0, r1 = r*i/n, r*(i+1)/n
        m = max(14, round(6.2832*r1/.085))
        f = lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), .004+.013*math.sin(math.pi*v)**.6)))(6.2832*(u+.5*(v-.5)/m), lerp(r0, r1, v))
        sh_c_grid(mb, f, m*2, 3, C_[i], (0, 0, 1), lambda u, v: (1.05 if round(u*m*2) % 2 else .80)*(.74+.3*math.sin(math.pi*v)), smooth=False)
    return mb


def p_o84_supper_table(R):
    """Tavolo tondo a tre gambe curve: tre posti, tre ciotole diverse, la zuppiera in mezzo e un foglio cominciato a sei mani."""
    mb = MB()
    r, h = .62, .77
    B = [(r*math.cos(6.2832*i/40), r*math.sin(6.2832*i/40)) for i in range(40)]
    for i in range(6):
        y0, y1 = -r+2*r*i/6, -r+2*r*(i+1)/6
        tile(mb, R, clip(rect_poly(-r, r, y0, y1), B), O84_PL[i % 4], W_PAINT, h, bev=.010, h=.05, gap=.0025, wood=True)
    turn(mb, [(r-.012, h-.075, .6), (r+.014, h-.066, .9), (r+.016, h-.020, 1), (r+.004, h-.012, .9)], O84_WD, reg=W_PAINT[1], n=44)
    turn(mb, [(0, h-.085, .5), (r-.05, h-.080, .55), (r-.02, h-.05, .6)], O84_DK, reg=W_PAINT[1], n=30)
    for i in range(3):
        a = 2.0944*i+.52
        c, s = math.cos(a), math.sin(a)
        curve_seg(mb, R, (.50*c, .50*s, 0), (.10*c, .10*s, .30), (.42*c, .42*s, h-.06), (.065, .07), O84_WD, 7)
        soft(mb, (.50*c, .50*s, 0), (.10, .10, .05), O84_DK, 2.6, 0, 12, 7, W_PAINT[1])
    ring_rod(mb, (0, 0, .30), .20, .020, O84_WD, 22, reg=W_PAINT[1])
    turn(mb, [(0, 0, .5), (.075, 0, .6), (.085, .012, .9), (.150, .06, 1), (.165, .11, 1), (.158, .15, 1), (.168, .16, 1), (.150, .162, .8), (.145, .125, .6)], '#B8683A', (0, 0, h), PLASTER, 26, sm=1)
    turn(mb, [(.148, .118, .9), (.07, .126, 1), (0, .124, 1)], '#C8803C', (0, 0, h), PLASTER, 22)
    for i in range(9):
        a = R.uniform(0, 6.28)
        q = R.uniform(.02, .11)
        soft(mb, (q*math.cos(a), q*math.sin(a), h+.118), (.034, .028, .020), ('#D8602E', '#8EA04E', '#E8C878')[i % 3], 2.4, .1, 7, 5)
    rod(mb, (.10, .06, h+.12), (.24, .15, h+.24), .008, '#94683E', reg=W_PAINT[1])
    for i, (c, f) in enumerate((('#4A6298', '#C8803C'), (O84_RED, None), (O84_OCR, '#C8803C'))):
        a = 2.0944*i+1.57
        bowl(mb, .42*math.cos(a), .42*math.sin(a), h, .095, c, f)
        b_ = a+.42
        with put(mb, .42*math.cos(b_), .42*math.sin(b_), h+.004, math.degrees(a)+90):
            soft(mb, (0, .07, 0), (.036, .052, .012), '#94683E', 2.2, 0, 10, 6, W_PAINT[1])
            rod(mb, (0, .05, .007), (0, -.09, .010), .0055, '#94683E', reg=W_PAINT[1], n=6)
    return mb


def p_o84_floor_work(R):
    """Il lavoro lasciato a terra: su una stuoia blu lo scheletro del prossimo uccello, meta' gia' vestito di penne di carta."""
    mb = MB()
    n = 9
    C_ = (O84_BLU, '#4A6298', '#D8CBA8', O84_BLU, '#33487E', O84_OCR, O84_BLU, '#4A6298', '#D8CBA8')
    for i in range(n):                                                                                # stuoia ovale a trecce
        q0, q1 = i/n, (i+1)/n
        m = max(16, round(50*q1))
        f = lambda u, v: (lambda a, q: Vector(((.34*min(1, q*3)+.62*q)*math.cos(a), .66*q*math.sin(a), .004+.013*math.sin(math.pi*v)**.6)))(6.2832*u, lerp(q0, q1, v))
        sh_c_grid(mb, f, m*2, 3, C_[i], (0, 0, 1), lambda u, v: (1.05 if round(u*m*2) % 2 else .80)*(.74+.3*math.sin(math.pi*v)), smooth=False)
    z = .045
    tube(mb, [(0, -.40, z+.03), (0, -.18, z+.05), (0, .14, z+.05), (0, .42, z+.02)], .012, .007, '#B98A56', 8, W_PAINT[1])
    for i in range(6):                                                                                # centine del corpo
        y, q = -.24+.095*i, (.055, .080, .090, .085, .066, .042)[i]
        ring_rod(mb, (0, y, z+q*.8), q, .0045, '#C89A5E', 16, 'y', W_PAINT[1])
    soft(mb, (0, -.47, z), (.09, .13, .09), O84_PAP, 2.2, 0, 14, 9)
    with put(mb, 0, -.53, z+.045, 0, 100):
        turn(mb, [(0, 0, .8), (.022, .004, 1), (.012, .06, 1), (.002, .11, 1)], O84_OCR, reg=PLASTER, n=9)
    for s in (-1, 1):
        W = lambda t: Vector((s*(.06+.66*t), -.12-.13*math.sin(math.pi*min(1, t*1.15))+.16*t*t, z+.05+.05*math.sin(math.pi*t)))
        tube(mb, [W(i/6) for i in range(7)], .010, .006, '#B98A56', 7, W_PAINT[1], 3)
        for i in range(9):
            t = (i+.4)/9
            a = lerp(math.radians(88), math.radians(32), t**1.3)
            d = Vector((s*math.cos(a), math.sin(a), 0))
            p, l = W(t), lerp(.34, .42, t)
            rod(mb, tuple(p), tuple(p+d*l+Vector((0, 0, .015-p.z+z*.5))), .0045, '#C89A5E', .003, 6, W_PAINT[1])
            if s > 0 or i < 2:                                                                        # un'ala e' finita, l'altra appena cominciata
                e = d.cross(Vector((0, 0, 1)))
                g = lambda u, v: p+d*(l*lerp(.05, 1.06, v))+e*(.095*(u-.5)*math.sin(math.pi*min(1, .22+.70*v))**.7)+Vector((0, 0, .012+.003*i+(.012-p.z+z*.5)*v))
                o84_page(mb, g, (0, 0, 1), None, (O84_RED, O84_OCR, O84_PAP)[i % 3], 2, 5)
    for i in range(4):                                                                                # penne gia' tagliate, in fila per misura
        with put(mb, -.62+.07*i, .24+.02*i, .022+.002*i, -20+8*i):
            o84_page(mb, lambda u, v: Vector((.07*(u-.5)*math.sin(math.pi*min(1, .22+.70*v))**.7, .26*(v-.5), .004)), (0, 0, 1), None, (O84_BLU, '#7E94B0', O84_BLU, O84_OCR)[i], 2, 5)
    sh_c_scissors(mb, .56, -.36, .024, 60)
    return mb


def p_o84_roll_basket(R):
    """Cesta alta delle carte colorate in rotoli."""
    mb = MB()
    merge(mb, p_basket(R, .21, .32, 'straw'), 0, 0)
    for i in range(9):
        a, q = 2.4*i, .035+.012*i
        x, y = q*math.cos(a), q*math.sin(a)
        c = (O84_RED, O84_PAP, O84_BLU, O84_OCR, '#7E94B0')[i % 5]
        t = Vector((x*1.9, y*1.9, .62+.05*(i % 3)))
        rod(mb, (x, y, .10), tuple(t), .026, c, .026, 10)
        rod(mb, tuple(t), tuple(t+Vector((x*.02, y*.02, .003))), .016, '#8A6A4A', .016, 8)
    return mb


def p_o84_pouf(R, c, c2):
    """Cuscino alto da terra a spicchi, col bottone."""
    mb = MB()
    for i in range(8):
        a0, a1 = .7854*i, .7854*(i+1)
        f = lambda u, v: (lambda a, p: Vector(((.25*math.sin(p)**.55)*(1+.035*math.sin(math.pi*u))*math.cos(a), (.25*math.sin(p)**.55)*(1+.035*math.sin(math.pi*u))*math.sin(a), .125-.125*math.cos(p)*(1-.18*(p > 2.6)))))(lerp(a0, a1, u), lerp(.02, 3.12, v))
        with tint(mb, c if i % 2 else c2):
            sheet(mb, f, 5, 12, PLASTER, lambda u, v: .72+.30*math.sin(math.pi*u)**.6, lambda u, v: (.2+.3*u, .2+.4*v), flip=False)
    soft(mb, (0, 0, .225), (.05, .05, .02), O84_OCR, 2, 0, 10, 6)
    return mb


def o84_book_open(m, Q):
    sh_c_open_book(m, Q, 0, 0, 0, 0, .17, .24)


def o84_flute(m, Q):
    """Flauto dolce di bosso, con gli anelli rossi."""
    rod(m, (-.17, 0, .014), (.17, 0, .014), .012, '#C89A5A', .009, 12, W_PAINT[1])
    rod(m, (-.20, 0, .014), (-.165, 0, .014), .015, '#8E5A34', .015, 12, W_PAINT[1])
    for x in (-.10, .13):
        rod(m, (x-.006, 0, .014), (x+.006, 0, .014), .0145, O84_RED, .0145, 12)
    for i in range(6):
        soft(m, (-.07+.034*i, 0, .0235), (.009, .009, .003), '#5A3420', 2, 0, 6, 4)


def o84_brushes(m, Q):
    """Barattolo dei pennelli, punte rosse, blu e ocra."""
    turn(m, [(0, 0, .6), (.040, 0, .7), (.046, .02, 1), (.044, .10, 1), (.048, .11, 1), (.040, .108, .7), (.038, .05, .4)], '#7E94B0', reg=PLASTER, n=16)
    for i in range(6):
        a = 1.0472*i
        rod(m, (.012*math.cos(a), .012*math.sin(a), .03), (.052*math.cos(a), .052*math.sin(a), .21+.015*(i % 3)), .0045, '#B98A56', .0035, 6, W_PAINT[1])
        soft(m, (.053*math.cos(a), .053*math.sin(a), .21+.015*(i % 3)), (.013, .013, .034), (O84_RED, O84_BLU, O84_OCR)[i % 3], 2, 0, 7, 6)


def o84_colour(c):
    def f(m, Q):
        """Scodellina di colore macinato col pestello."""
        turn(m, [(0, 0, .6), (.028, 0, .7), (.046, .024, 1), (.044, .030, 1), (.036, .020, .8)], '#E4D8C0', reg=PLASTER, n=16)
        turn(m, [(.040, .021, .95), (.02, .025, 1), (0, .028, 1)], c, reg=PLASTER, n=12)
    return f


def o84_wool(m, Q):
    """Coperta di lana piegata, lasciata sul sedile della finestra."""
    for i, c in enumerate(('#D8CBA8', O84_OCR, '#D8CBA8')):
        soft(m, (Q.uniform(-.006, .006), 0, .036*i), (.34, .26, .044), c, 6, .02, 20, 7)


def sh_wing_study(R):
    """La stanza dei tre copisti: la cena e' pronta, ma i tre si sono fermati a finire il grande uccello e i fogli sono ancora sul filo."""
    rm = Room('sh_wing_study')
    X, Y, H = O84_X, O84_Y, O84_H
    b = rm.g['Base']
    F = wall_frames(-X, X, -Y, Y)
    room_box(rm, -X, X, -Y, Y, H)
    o84_floor(b, R)
    rim(rm, R, rect_poly(-X, X, -Y, Y), None, '#968C80')
    small = (X-2.92, 1.30, .74, .92, 1.5)
    HOLES = dict(WallBack=[O84_WIN], WallLeft=[], WallRight=[], WallFront=[(X, 0, 1.04, 2.08, 1), small])
    for g, hs in HOLES.items():
        x, y, rz, w = F[g]
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            o84_wall(m, R, w, H, hs)
            if g == 'WallBack':
                o84_frieze(m, R, 0, X-1.16)
                o84_frieze(m, R, X+1.16, w)
                o84_window(m, R)
            else:
                o84_frieze(m, R, 0, w)
            box(m, R, (w/2, -.045, .07), (w, .07, .14), O84_DK, 0, bev=.014) if g in ('WallLeft', 'WallRight') else None
            if g == 'WallFront':
                door_in(m, R, X, 1.12, 2.14, '#7F4E36', True, None, '#B5A794')
                sx, z0, sw, sh, k = small
                with put(m, sx, .20, z0):
                    view(m, sw+.04, sh+.02, .35)
                with put(m, sx, 0, z0):
                    P = arch_pts(sw, sh, k, 0., 12)
                    for p, q in zip(P, P[1:]):
                        o84_face(m, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .22, q[1]), (p[0], .22, p[1])], '#C2B49E', Vector((0, 0, sh*.45))-Vector(((p[0]+q[0])/2, 0, (p[1]+q[1])/2)), .85)
                    arch_ring(m, R, sw-.02, sh, k, 0, O84_ST[:3], .15, -.03, .22, .14)
                    box(m, R, (0, .10, sh/2), (.034, .035, sh), O84_WD, 2, bev=.006)
                    for z in (.28, .56):
                        box(m, R, (0, .105, z), (sw, .020, .020), IRONC, 0, bev=.004)
                    box(m, R, (0, -.03, -.045), (sw+.30, .28, .08), '#C2B49E', 0, bev=.016)
    o84_ribs(rm, R)
    o84_ceiling(rm, R)
    # i tre letti: ordinato davanti a sinistra, sommerso in fondo a sinistra, uccelli in fondo a destra vicino alla finestra
    bed = _fixed(p_o84_deskbed)
    on_wall(rm, F, 'WallLeft', bed(R, 'tidy', 1), 1.27, 0, .05)
    on_wall(rm, F, 'WallBack', bed(R, 'drown', -1), 1.52, 0, .05)
    on_wall(rm, F, 'WallBack', bed(R, 'birds', 1), 2*X-1.52, 0, .05)
    for x, y, c in ((-3.18, -2.36, O84_BLU), (-2.82, 2.18, O84_RED), (2.76, 2.20, O84_OCR)):
        rm.put(p_stool(R, .18, .45, O84_PL[0], c), x, y, R.uniform(0, 90))
    # scaffale alto e scala sulla rotaia
    on_wall(rm, F, 'WallLeft', _fixed(p_o84_tall_shelf)(R, 3.0), 4.10, 0, .05)
    on_wall(rm, F, 'WallLeft', p_o84_rail_ladder(R), 4.72, 0, .49)
    # camino, legna, stendardo
    on_wall(rm, F, 'WallRight', _fixed(p_o84_hearth)(R), Y+.10, 0, .02)
    on_wall(rm, F, 'WallRight', p_logs(R, .72, 4), Y-1.58, 0, .10)
    on_wall(rm, F, 'WallRight', p_o84_banner(R, .54, 1.45, 0), Y-1.55, 2.62, .05, False)
    # angolo della musica
    on_wall(rm, F, 'WallRight', p_o84_organ(R), Y+2.10, 0, .08)
    rm.put(p_stool(R, .18, .44, O84_PL[2], O84_RED), 3.42, -2.06, 20)
    on_wall(rm, F, 'WallRight', p_lute(R, .92), Y+3.02, 2.28, .06, False)
    on_wall(rm, F, 'WallFront', p_drum(R, .17, O84_RED), .62, 1.95, .06, False)
    # ingresso: catino sotto la finestrella, tre mantelli, baule
    on_wall(rm, F, 'WallFront', _fixed(p_washbench)(R, .92, .40, .62), X-2.92, 0, .06)
    on_wall(rm, F, 'WallFront', p_coat_rail(R, (O84_BLU, O84_RED, O84_OCR), 1.0), X+2.42, 1.92, .05, False)
    m = p_trunk(R, .96, .50, .50, O84_RED, BRASS)
    rm.put(m, -2.42, -Y+.36, 180)
    rm.put(p_mat(R, 1.35, .72, '#A8874E', '#7E3A30'), -.675, -2.98, 0, .012, solid=False)
    m = MB()                                                                                          # salvia e gerani sul davanzale piccolo
    plant(m, R, -.17, -.06, 0, .60, '#D8694A', .9)
    plant(m, R, .17, -.06, 0, .55, None, 1.0)
    on_wall(rm, F, 'WallFront', m, X-2.92, 1.30, 0, False)
    # tavola, tappeto, sgabelli
    tx, ty = 1.42, -.12
    rm.put(p_o84_round_rug(R), tx, ty, 0, .012, solid=False)
    rm.put(_fixed(p_o84_supper_table)(R), tx, ty, 0)
    for a, c in ((90, O84_BLU), (210, O84_RED), (330, O84_OCR)):
        q = math.radians(a)
        rm.put(p_stool(R, .18, .45, O84_PL[1], c), tx+.84*math.cos(q), ty+.84*math.sin(q), a)
    # a terra, dove c'e' posto per le ali: il secondo uccello
    rm.put(p_o84_floor_work(R), -1.95, -.35, 28, .012, solid=False, sc=1.18)
    rm.put(p_o84_pouf(R, O84_RED, '#C25A40'), -1.55, .62, 10)
    rm.put(p_o84_pouf(R, O84_OCR, '#DDB468'), -1.02, -.78, 30)
    rm.put(p_o84_roll_basket(R), -2.75, -1.42, 0)
    # in alto: lanterne all'arco, uccello grande, filo dei fogli
    rm.put(p_o84_paper_lamps(R), 1.5, ty, 0, 3.12, 'Ceiling', False)
    rm.put(p_o84_great_bird(R), .0, 1.15, 12, 2.60, 'Ceiling', False, 1.12)
    for q, s in ((-.30, -1), (.30, 1)):
        rod(rm.g['Ceiling'], (q, 1.15, 3.15), (q, 1.15, 3.36), .0025, '#D8C8A0', n=4)
    ks = ('flower', 'sun', 'draft', 'boat', 'bird', 'towers', 'flower', 'draft', 'sun', 'boat')
    rm.put(p_o84_page_line(R, 5.7, ks, .30, .42, .10, .55), -1.5, -2.85, 90, 2.46, 'Ceiling', False)
    rm.put(p_o84_page_line(R, 2.25, ('towers', 'bird', 'boat', 'sun'), .30, .42, .05, .30), 1.62, -1.45, 0, 2.42, 'Ceiling', False)
    rod(rm.g['Ceiling'], (1.5, -1.45, 2.42), (1.62, -1.45, 2.42), .006, IRONC)
    rod(rm.g['Ceiling'], (3.87, -1.45, 2.42), (X, -1.45, 2.42), .006, ROPE)
    for y in (-2.85, 0, 2.85):
        rod(rm.g['Ceiling'], (-1.5, y, 2.46-(.10 if y == 0 else 0)), (-1.5, y, 3.2 if y == 0 else 2.70), .0045, ROPE)
    for i, (x, y, z, c, w) in enumerate(((-.62, 2.1, 2.72, O84_PAP, O84_RED), (.70, 2.0, 2.90, '#DDB468', O84_PAP), (.95, 1.55, 2.62, '#7E94B0', O84_PAP), (-.95, 1.35, 2.85, O84_PAP, O84_OCR), (.55, .35, 2.86, '#C25A40', O84_PAP), (-.50, .20, 2.78, O84_PAP, O84_BLU))):   # i piccoli dietro al grande
        rod(rm.g['Ceiling'], (x, y, z), (x, y, 3.40), .0018, '#D8C8A0', n=4)
        o84_bird(rm.g['Ceiling'], x, y, z, 12+R.uniform(-15, 15), .13, c, w, .7)
    # fogli sfuggiti al letto rosso
    for i, (x, y, k, a) in enumerate(((-2.35, 1.72, 'sun', 20), (-3.42, 2.06, 'draft', 70), (-1.72, 2.02, 'flower', -35), (-2.55, 1.35, 'boat', 110))):
        o84_flat(b, R, x, y, .010+.002*i, k, .23, .31, a, .05)
    for x, y in ((-2.05, 1.62), (-3.05, 1.62), (-2.20, 2.30)):
        sh_d_crumple(b, R, Vector((x, y, .036)), .062, O84_PAP)
    # cose da toccare
    P = lambda *a: prop(b, *a)
    P('toy', 'o84_uccello', lambda m, Q: o84_bird(m, 0, 0, .026, 0, .11, '#C25A40', O84_PAP, .8), tx+.24, ty-.30, .772, 200)
    P('tankard', 'o84_tazza_blu', c37_mug(O84_BLU), tx+.20, ty+.36, .772, 30)
    P('tankard', 'o84_tazza_rossa', c37_mug(O84_RED), tx-.46, ty-.02, .772, 140)
    P('tankard', 'o84_tazza_ocra', c37_mug(O84_OCR), tx+.50, ty-.06, .772, 260)
    P('instrument', 'o84_flauto', o84_flute, .30, Y-.27, .530, 12)
    P('folded', 'o84_coperta', o84_wool, -.30, Y-.27, .520, 4)
    P('jar', 'o84_pennelli', o84_brushes, .62, Y+.02, .742, 0)
    P('bowl', 'o84_rosso', o84_colour(O84_RED), -.60, Y-.02, .742, 0)
    P('bowl', 'o84_blu', o84_colour(O84_BLU), -.48, Y-.04, .742, 0)
    rm.exits += [dict(to='outside', at=[0, 0, Y-.14])]
    rm.info = dict(size=[2*X, 2*Y, H], spawn=[0, .05, Y-1.0], cam='corner', sky=2.2)
    L = rm.light
    L('omni', (X-.75, -.10, .55), '#FF8A3A', 1.25, 4.6, True)
    L('omni', (1.5, ty+.02, 2.10), C37_GOLD, 1.35, 5.2)
    L('omni', (-4.12, -3.05, 1.04), C37_GOLD, .85, 2.8)
    L('omni', (-2.12, 3.14, 1.04), C37_GOLD, .85, 2.8)
    L('omni', (2.12, 3.14, 1.04), C37_GOLD, .85, 2.8)
    for g, t, z, e in (('WallLeft', 4.10, 0, .0), ('WallFront', X+1.02, 2.30, .55), ('WallRight', Y+2.55, 2.45, .9)):
        if not z:
            continue
        on_wall(rm, F, g, c37_lite(p_sh_iron_lantern, R), t, z, .05, False)
        x, y, rz, _ = F[g]
        a = math.radians(rz)
        L('omni', (x+math.cos(a)*t+math.sin(a)*.50, y+math.sin(a)*t-math.cos(a)*.50, z-.24), C37_GOLD, e, 4.4)
    L('omni', (-2.3, .5, 2.2), '#FFD9A0', .55, 4.6)
    rm.within = 0
    return rm


ROOMS.update(sh_wing_study=sh_wing_study)
THEME_OF.update(sh_wing_study='d42_inn')
FEW.update(sh_wing_study=12)
