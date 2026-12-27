# Interni di Cedar Deep: la dispensa fredda (cd_cold_larder), dentro forest_cliff_house. Il fondo e' la roccia viva della terrazza. Zero crediti.
# Una vena d'acqua riempie la vasca scavata, tiene al fresco burro, latte e trote, e se ne va per il canaletto sotto la grata, fuori dal muro davanti.
C59_X, C59_Y = 3.40, 2.80                                                                           # mezza larghezza e mezza profondita'
C59_STONE = ('#7E8096', '#70728A', '#8C8CA2', '#787890')                                            # sasso a secco, grigio viola
C59_ROCK = ('#5E607A', '#6C6C86', '#7C7A92', '#56566E')                                             # roccia viva
C59_RED = ('#A8583A', '#96492F', '#B86A46', '#8A432C')                                              # assi rosse sopra la pietra
C59_FLOOR = ('#6C6E84', '#787A90', '#62647A', '#828296', '#6E6C84')
C59_WOOD, C59_PALE = '#8A5636', '#B8844E'
C59_MOSS = ('#5E7A3A', '#4E6A32', '#728E48', '#6A8240')
C59_BX, C59_BY = -.62, 2.12                                                                         # centro della vasca
C59_CX = -.08                                                                                       # mezzeria del canaletto
C59_NICHE = ((-2.18, 1.22, .86, .56, .26), (1.32, 1.14, .98, .60, .26), (.92, 2.18, .52, .42, .22), (2.12, .30, .66, .56, .34))   # nicchie: x, z centro, larghezza, altezza, fondo


# ---------- la roccia
def c59_z(y):
    """Falda unica curva: 2,45 m sul fronte, quasi 4 contro la roccia."""
    return 2.45+1.50*max(0., (y+C59_Y)/(2*C59_Y))**1.25


def c59_smooth(a, b, t):
    t = max(0., min(1., (t-a)/(b-a)))
    return t*t*(3-2*t)


def c59_crack(z):
    """Ascissa della fessura da cui esce l'acqua."""
    return C59_BX+.10*math.sin(z*2.6+.6)+.05*math.sin(z*7.1)


def c59_rock(x, z):
    """Sporgenza della roccia dal piano del muro verso la stanza, e ombra della spaccatura (0-1)."""
    d, g = .37, 0.
    for sc, amp, sd in ((1.05, .25, 3.3), (2.9, .075, 8.1)):
        q = Vector((x*sc*.86+.25*n3((x, z, sd), .8), z*sc*1.30+.18*n3((x, z, sd+4), .9), sd))
        D, P = noise.voronoi(q)
        c = P[0]
        d += amp*(1.7*n3(c, 1.31, 2)+.9*n3(c, 1.7, 5)*(q.x-c.x)+1.1*(n3(c, 1.9, 7)-.10)*(q.y-c.y))
        e = max(0., 1-(D[1]-D[0])/.16)
        d -= amp*.42*e*e
        g = max(g, e*e*(1. if sc < 2 else .45))
    d += .22*math.exp(-max(0., z)/.20)+.012*n3((x, z, 1), 6.)
    t = abs(x-c59_crack(z))                                                                          # la fessura: stretta in alto, larga alla bocca, poi un labbro di pietra
    k = c59_smooth(3.35, 2.6, z)*c59_smooth(1.40, 1.62, z)
    w = .05+.09*c59_smooth(3.0, 1.7, z)
    m = k*(1-c59_smooth(w*.55, w*1.5, t))
    d -= .20*m
    d += .26*math.exp(-((z-1.40)/.11)**2)*(1-c59_smooth(.14, .34, t))
    d = min(.62, max(d, .12-.10*m))
    for cx, cz, nw, nh, dep in C59_NICHE:
        r = (abs((x-cx)/(nw/2))**3.2+abs((z-cz)/(nh/2))**3.2)**(1/3.2)
        k = 1-c59_smooth(.90, 1.10, r+.10*n3((x*2, z*2, cx), 1.))
        d = lerp(d, -dep+.07*n3((x, z, cx), 3.), k)
        g = max(g, (.75 if cz > .5 else .30)*k)
    return d, max(g, m*.8)


def c59_rock_wall(mb, R):
    """Il fondo della dispensa: roccia a blocchi scolpiti, spaccature scure, bagnata e muschiosa dove passa la vena."""
    X, nx, nz, top = C59_X+.10, 150, 88, 4.08
    H = [[c59_rock(lerp(-X, X, i/nx), lerp(-.10, top, j/nz)) for j in range(nz+1)] for i in range(nx+1)]
    A, B, W = hx('#4E4E68'), hx('#8886A2'), hx('#3E505E')
    M0, M1 = hx('#4E6A32'), hx('#7A9448')
    vs, cs, us = [], [], []
    for i in range(nx+1):
        for j in range(nz+1):
            x, z = lerp(-X, X, i/nx), lerp(-.10, top, j/nz)
            d, g = H[i][j]
            up = H[i][j][0]-H[i][min(nz, j+2)][0]                                                    # quanto la superficie guarda in su
            t = max(0., min(1., .48+.75*n3((x, z, 2), 1.1)+.35*n3((x, z*3, 6), 2.4)))
            c = [lerp(p, q, t) for p, q in zip(A, B)]
            wet = max(0., 1-abs(x-c59_crack(z))/.42)*c59_smooth(3.5, 2.2, z)
            c = [lerp(p, q, .62*wet) for p, q in zip(c, W)]
            m = c59_smooth(.02, .13, up)*(.40+.6*max(0., 1-abs(x-C59_BX)/1.7))+.55*max(0., wet-.25)*(n3((x, z, 9), 4.) > .02)+.7*c59_smooth(.02, .30, n3((x, z, 4), 1.3))*c59_smooth(1.2, .1, z)
            m = max(0., min(.92, m*(1.1+1.2*n3((x, z, 5), 5.))))
            q = [lerp(p, o, max(0., min(1., .5+n3((x, z, 7), 9.)))) for p, o in zip(M0, M1)]
            c = [lerp(p, o, m) for p, o in zip(c, q)]
            k = 1-.62*g
            vs.append((x, C59_Y-d, z))
            cs.append(tuple(max(.05, v*k) for v in c))
            us.append(uv(S_PAINT[1], tri_wave(x/1.1+5), tri_wave((z+d*.7)/.95)))
    n = nz+1
    mb.add(vs, [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(nx) for j in range(nz)], us, cs)
    for x, y, z, sx, sy, sz in ((-2.18, 2.64, .84, 1.06, .56, .15), (1.32, 2.62, .74, 1.20, .60, .15), (.92, 2.58, 1.90, .74, .46, .12), (2.45, 2.40, 1.62, .62, .52, .13), (-2.75, 2.42, 1.98, .72, .50, .13)):
        soft(mb, (x, y, z-.03), (sx, sy, sz), R.choice(C59_ROCK[1:3]), 4.6, .10, 26, 10, S_PAINT[2])     # mensole naturali


def c59_surf(x, z):
    """Punto sulla roccia in coordinate di stanza."""
    return Vector((x, C59_Y-c59_rock(x, z)[0], z))


def c59_mossy(mb, R, P, s=1.):
    """Cuscini di muschio, piccoli e fitti."""
    for x, y, z in P:
        for _ in range(7):
            soft(mb, (x+R.gauss(0, .055)*s, y+R.gauss(0, .025)*s, z-.020+R.uniform(-.008, .008)), (.085*s*R.uniform(.6, 1.3), .080*s*R.uniform(.7, 1.1), .060*s), R.choice(C59_MOSS), 2, .2, 8, 5)


def c59_fern(mb, R, x, y, z, s=.42, k=7, az=None):
    """Felce di roccia: fronde ad arco con foglioline appaiate, viste da due parti."""
    for i in range(k):
        a = (6.2832*i/k+R.uniform(-.3, .3)) if az is None else az+(i-(k-1)/2)*2.3/k
        L, e = s*R.uniform(.75, 1.1), Vector((math.cos(a), math.sin(a), 0))
        N = Vector((-e.y, e.x, 0))
        P = [Vector((x, y, z))+(e*(L*t*(1 if az is None else .75))+Vector((0, 0, L*(.95*t-(1.05 if az is None else 1.45)*t*t)))) for t in (j/9 for j in range(10))]
        tube(mb, P[::3], .005, .002, '#5E7434', 4, PLASTER, 2, caps=False)
        for j in range(1, 10):
            w = L*.26*math.sin(math.pi*min(1., .16+j/10))
            for sg in (-1, 1):
                p, q = P[j], P[j]+N*(sg*w)+e*(w*.45)-Vector((0, 0, w*.22))
                if az is not None:                                                                   # sulla parete: foglie piene, che prendono luce da ogni lato
                    leaf(mb, R, p.lerp(q, .62)-Vector((0, .008, 0)), .030+w*.75, ('#5E8A3A', '#729C48', '#4E7834'))
                    continue
                b = (e*.020*(s/.42))
                c = tuple(v*R.uniform(.8, 1.1) for v in hx(R.choice(('#5E8A3A', '#6E9A44', '#4E7834'))))
                both(mb, [p-b, q, p+b], [(0, 1, 2)], [uv(PLASTER, .4, .4), uv(PLASTER, .5, .5), uv(PLASTER, .4, .5)], [c]*3)


# ---------- la vena, la vasca, il canaletto
def c59_water(mb, f, nu, nv, col, flip=False):
    """Superficie d'acqua lucida con colore per punto."""
    o, t = getattr(mb, 'cls', None), getattr(mb, 't', None)
    mb.cls, mb.t = (0., .10), None
    sheet(mb, f, nu, nv, PLASTER, col, lambda u, v: (.40+.06*u, .40+.06*v), flip=flip)
    mb.cls, mb.t = o, t


def c59_vein(mb, R):
    """La vena: esce dalla fessura, corre sulla roccia, salta dal labbro di pietra e cade nella vasca."""
    lo, hi = hx('#3E7482'), hx('#B8DADA')
    n = 34
    P = []
    for i in range(n+1):
        z = lerp(2.62, 1.47, i/n)
        P.append(c59_surf(c59_crack(z), z))
    P = [sum((P[max(0, min(n, i+k))] for k in (-2, -1, 0, 1, 2)), Vector())/5 for i in range(n+1)]
    def ribbon(u, v):
        i = min(n, round(v*n))
        w = .035+.085*v
        return P[i]+Vector(((u-.5)*2*w, -.030-.020*(1-(2*u-1)**2), 0))
    streak = lambda u, v: (lambda k: tuple(lerp(p, q, k) for p, q in zip(lo, hi)))(max(0., min(1., .34+1.0*n3((u*7, v*3.2, 1), 1.3))))
    c59_water(mb, ribbon, 8, n, streak, True)
    L = P[-1]+Vector((0, -.05, 0))
    fy = L.y-.16
    for i, (x, w, dy) in enumerate(((-.080, .088, .004), (.010, .104, -.024), (.092, .078, .008))):   # la caduta: lembi d'acqua dai bordi mossi
        def fall(u, v, x=x, w=w, dy=dy, i=i):
            t = v
            q = w*(1-.35*t+.45*n3((t*4.5, i, 1), 1.)*t)
            k = math.sin(min(1, t*2.2)*1.571)
            return Vector((L.x+x*(1+.25*t)+(u-.5)*2*q*.62+.012*math.sin(t*9+i)*t, L.y+.02-(L.y+.02-fy-dy)*k-.014*(1-(2*u-1)**2), lerp(L.z+.016, .548, t**1.35)))
        for fl in (False, True):
            c59_water(mb, fall, 6, 22, lambda u, v, i=i: tuple(lerp(p, q, max(0., min(1., .22+.22*v+1.2*n3((u*2.6+i*3, v*2.4, i), 1.6)))) for p, q in zip(lo, hx('#D2EAE8'))), fl)
    for i in range(20):
        a, r = R.uniform(0, 6.28), .06+.16*R.random()
        soft(mb, (L.x+r*1.3*math.cos(a), fy-.03+r*.7*math.sin(a), .545), (.034, .028, .012), R.choice(('#C6E0DE', '#A8CECE')), 2, .2, 7, 4)
    for i in range(14):                                                                              # gocce sulla roccia bagnata
        z = R.uniform(1.5, 2.9)
        p = c59_surf(c59_crack(z)+R.choice((-1, 1))*R.uniform(.12, .30), z)
        soft(mb, (p.x, p.y-.006, p.z), (.012, .012, .030), '#BFDCDC', 2, 0, 6, 5)
    return (L.x, fy-.03)


def c59_basin(mb, R, hit):
    """Vasca scavata nel masso: bordo consumato, tacca del troppo pieno, acqua ferma con i cerchi della caduta."""
    ax, ay, h = 1.10, .56, .60
    X0, Y0 = C59_BX, C59_BY
    notch = lambda a: math.exp(-(((X0+ax*math.cos(a)-C59_CX)/.10)**2))*(math.sin(a) < 0)
    prof = ((1.13, -.04), (1.13, .06), (1.05, .20), (1.03, .38), (1.07, .52), (1.05, h-.02), (.99, h+.012), (.90, h+.010), (.84, h-.03), (.81, h-.14), (.76, .24))
    n, m = 92, len(prof)-1
    def f(u, v):
        a = 6.2832*u
        j = min(m, round(v*m))
        r, z = prof[j]
        c, s = math.cos(a), math.sin(a)
        k = (abs(c)**2.7+abs(s)**2.7)**(-1/2.7)
        r *= 1+(.045*n3((c*2.2, s*2.2, z*2.2), 1.4, 3)+.020*n3((c*6, s*6, z*5), 1.3))*(1 if j < 7 else .5)
        if j >= 5:
            z -= .085*notch(a)
        return Vector((X0+ax*r*k*c, Y0+ay*r*k*s, z))
    A, B, M = hx('#565870'), hx('#8E8CA6'), hx('#56723A')
    def col(u, v):
        p = f(u, v)
        t = max(0., min(1., .5+.7*n3(p, 2.1)+.3*n3(p, 9.)))
        c = [lerp(a, b, t)*(.55 if v > .85 else 1.) for a, b in zip(A, B)]
        w = max(0., min(.85, 1.6*n3(p, 2.6, 4)+.55*c59_smooth(.22, .0, p.z)))
        return tuple(lerp(a, b, w) for a, b in zip(c, M))
    t = getattr(mb, 't', None)
    mb.t = None
    sheet(mb, f, n, m, S_PAINT[2], col, lambda u, v: (tri_wave(u*7), .1+.8*v), flip=False)
    mb.t = t
    deep, mid, hi = hx('#2E5E68'), hx('#5A98A0'), hx('#BFE0DE')
    zw = h-.055
    def w(u, v):
        a, r = 6.2832*u, v*.885
        c, s = math.cos(a), math.sin(a)
        k = (abs(c)**2.7+abs(s)**2.7)**(-1/2.7)
        x, y = X0+ax*r*k*c, Y0+ay*r*k*s
        q = math.hypot(x-hit[0], y-hit[1])
        return Vector((x, y, zw+.008*math.sin(q*42)*math.exp(-q*2.2)))
    def wc(u, v):
        p = w(u, v)
        q = math.hypot(p.x-hit[0], p.y-hit[1])
        e = max(0., math.sin(q*42))**3*math.exp(-q*2.0)
        k = max(0., min(1., .30+.5*v**3+.6*n3(p, 3.)))
        return tuple(lerp(lerp(a, b, k), c, min(1, .85*e+.25*(n3((p.x*5, p.y*14, 1), 1.) > .30))) for a, b, c in zip(deep, mid, hi))
    c59_water(mb, w, 72, 22, wc, True)
    y0 = Y0-ay*1.02                                                                                  # troppo pieno: velo che scende dalla tacca nel canaletto
    P = [(y0+.12, zw+.004), (y0+.02, zw+.002), (y0-.045, zw-.035), (y0-.075, .34), (y0-.085, .16), (y0-.09, -.02)]
    f2 = lambda u, v: (lambda i, t: Vector((C59_CX+(u-.5)*(.13+.03*v), lerp(P[i][0], P[i+1][0], t)-.012*(1-(2*u-1)**2), lerp(P[i][1], P[i+1][1], t))))(min(4, int(v*5)), v*5-min(4, int(v*5)))
    c59_water(mb, f2, 6, 20, lambda u, v: tuple(lerp(a, b, max(0., min(1., .36+1.1*n3((u*6, v*2.5, 3), 1.4)))) for a, b in zip(hx('#3E7482'), hx('#C6E2DE'))), True)
    return zw


def c59_channel(mb, R, y0, y1):
    """Canaletto nel pavimento: sponde di pietra, acqua che corre, grata di listelli di cedro su due correnti. Esce da un occhio nel muro davanti."""
    w = .15
    a, b, c = hx('#2A4A54'), hx('#4E8A92'), hx('#C6E2DE')
    c59_water(mb, lambda u, v: Vector((C59_CX+(u-.5)*2*w, lerp(y0, y1, v), -.030+.004*math.sin(v*60+u*3))), 6, 90,
              lambda u, v: (lambda k: tuple(lerp(lerp(p, q, min(1, k*2)), r, max(0, k*2-1)) for p, q, r in zip(a, b, c)))(max(0., min(1., .40+.8*n3((u*2.5, v*11, 2), 1.)))))
    for s in (-1, 1):
        y = y0
        while y < y1-.05:
            L = min(R.uniform(.32, .55), y1-y)
            tile(mb, R, rect_poly(*sorted((C59_CX+s*w, C59_CX+s*(w+.115))), y, y+L), R.choice(('#8E8894', '#9A949E', '#7E7886')), S_PAINT, .010, .014, .06, .003)
            y += L
    ya, yb = y0+.02, y1-.30
    for s in (-1, 1):
        box(mb, R, (C59_CX+s*(w-.018), (ya+yb)/2, -.012), (.030, yb-ya, .026), '#6E4630', 1, bev=.004)
    k = round((yb-ya)/.088)
    for i in range(k):
        y = lerp(ya, yb, (i+.5)/k)
        if i in (11,):                                                                               # un listello manca: si vede correre l'acqua
            continue
        box(mb, R, (C59_CX, y, .006), (2*w-.012, .046, .022), R.choice(('#8A5636', '#96623E', '#7A4A30', '#A06C44')), 0, Matrix.Rotation(R.gauss(0, .012), 4, 'Z'), .006)


# ---------- i pezzi
def c59_wheel(mb, x, y, z, r, t, col, stand=True, mark=0):
    """Forma di formaggio: in piedi (faccia verso chi guarda) o distesa."""
    P = [(0, 0, .85), (r*.90, 0, .92), (r*.98, .010, .95), (r*1.015, t*.5, 1), (r*.98, t-.010, 1), (r*.90, t, 1), (r*.62, t+.003, .97), (0, t+.004, 1)]
    with put(mb, x, y, z+(r if stand else 0), 0, 90 if stand else 0):
        turn(mb, P, col, reg=PLASTER, n=28)
        if mark:                                                                                     # stampo: cerchio e tre punte d'abete premuti nella crosta
            c = tuple_hex(col, .70)
            turn(mb, [(r*.66, t+.002, .9), (r*.69, t+.007, 1), (r*.72, t+.002, .9)], c, reg=PLASTER, n=24)
            for i in range(3):
                a, w = r*(.36-.24*i), r*(.34-.07*i)
                V = [(-w, -a, t+.008), (w, -a, t+.008), (0, -a+r*.34, t+.008)]
                with tint(mb, c):
                    mb.add(V, [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)


def c59_cut_wheel(mb, x, y, z, r, t, rind, heart, a0=.7, rz=0):
    """Forma aperta: manca una fetta, dentro la pasta chiara con gli occhi."""
    n = 26
    with put(mb, x, y, z, rz):
        P = [(0, 0), (r*.96, 0), (r, t*.12), (r*1.01, t*.5), (r, t*.88), (r*.96, t), (0, t)]
        with tint(mb, rind):
            sheet(mb, lambda u, v: (lambda a, p: Vector((p[0]*math.cos(a), p[0]*math.sin(a), p[1])))(lerp(a0, 6.2832, u), P[round(v*6)]), n, 6, PLASTER, 1., None)
        for a, fl in ((a0, False), (6.2832, True)):
            V = [(q*math.cos(a), q*math.sin(a), h) for q, h in P[:6]]+[(0, 0, t)]
            with tint(mb, heart):
                mb.add(V, [tuple(range(7))[::-1] if fl else tuple(range(7))], [uv(PLASTER, .4, .4)]*7, [1.]*7, smooth=False)
            for q, h in ((.3, .35), (.55, .65), (.75, .3), (.45, .2)):
                s = -1 if fl else 1
                soft(mb, (r*q*math.cos(a)-.002*s*math.sin(a), r*q*math.sin(a)+.002*s*math.cos(a), t*h), (.020, .020, .020), tuple_hex(heart, .72), 2, 0, 7, 5)


def c59_crock(mb, x, y, z, r, h, col, cap='#D9C8A0', tie='#A8432F', lid=False):
    """Orcio di gres: tappato con un telo legato oppure con un coperchio di legno."""
    turn(mb, [(0, 0, .5), (r*.78, 0, .6), (r*.86, .012, .8), (r, h*.35, .95), (r*1.01, h*.60, 1), (r*.86, h*.84, 1), (r*.74, h*.92, .95), (r*.80, h, 1.05), (r*.6, h, .7)], col, (x, y, z), PLASTER, 22, sm=1)
    if lid:
        turn(mb, [(r*.88, h, .7), (r*.90, h+.008, 1), (r*.88, h+.026, 1), (0, h+.028, 1)], '#A87444', (x, y, z), W_PAINT[1], 20)
        soft(mb, (x, y, z+h+.024), (.042, .042, .034), '#7E4E30', 2.2, 0, 9, 6)
    else:
        turn(mb, [(r*1.04, h*.80, .72), (r*.90, h*.93, .85), (r*.86, h*1.0, 1), (r*.50, h*1.035, 1), (0, h*1.04, 1)], cap, (x, y, z), PLASTER, 20, wob=.07)
        turn(mb, [(r*.86, h*.905, .8), (r*.915, h*.925, 1), (r*.86, h*.945, .8)], tie, (x, y, z), PLASTER, 18)


def c59_bundle(mb, R, x, y, z, col, s=1., a=0, dust=0.):
    """Porzione annodata in un telo: pieghe che salgono al nodo e due orecchie."""
    P = ((0, 0), (.070, 0), (.104, .022), (.112, .060), (.094, .098), (.056, .122), (.024, .134), (.020, .146))
    c = tuple(lerp(p, q, dust) for p, q in zip(hx(col), hx('#A8A098')))
    ph = R.uniform(0, 6)
    with put(mb, x, y, z, a, s=s):
        t = getattr(mb, 't', None)
        mb.t = None
        f = lambda u, v: (lambda j, an: Vector((P[j][0]*(1+(.05+.11*(j/7)**2)*(j > 1)*math.sin(8*an+ph)+.05*n3((math.cos(an), math.sin(an), j), 1.3))*math.cos(an), P[j][0]*.94*(1+(.05+.11*(j/7)**2)*(j > 1)*math.sin(8*an+ph))*math.sin(an), P[j][1])))(round(v*7), 6.2832*u)
        sheet(mb, f, 32, 7, PLASTER, lambda u, v: tuple(min(1, q*(.62+.30*min(1, v*2.2)+.12*math.sin(8*6.2832*u+ph))) for q in c), lambda u, v: (.2+.5*tri_wave(u*2), .2+.5*v))
        mb.t = t
        k = '#%02X%02X%02X' % tuple(int(255*min(1, max(0, q*.8))**(1/2.2)) for q in c)
        soft(mb, (0, 0, .128), (.052, .042, .036), k, 2.2, .08, 10, 7)
        for sg in (-1, 1):
            tube(mb, [(sg*.008, 0, .144), (sg*.030, .005, .168), (sg*.055, .010, .176), (sg*.076, .008, .164)], .011, .021, k, 7, PLASTER, 3, .18)
            soft(mb, (sg*.080, .007, .144), (.040, .026, .036), k, 2.6, .12, 8, 6)


def p_c59_cheese_stair(R, w=2.10):
    """La scala dei formaggi: ripiani sempre meno profondi salendo. Le forme stanno in piedi fra due regoli e si fanno rotolare di un quarto di giro al giorno."""
    mb = MB()
    Z = ((.30, .60), (.74, .52), (1.18, .44), (1.60, .37), (2.02, .31))
    for s in (-1, 0, 1):                                                                             # fianchi: ritto dietro e montante inclinato davanti
        x = s*(w/2-.03)
        box(mb, R, (x, -.045, 1.20), (.075, .075, 2.40), C59_WOOD, 2, bev=.012)
        seg(mb, R, (x, -.63, 0), (x, -.30, 2.40), (.070, .075), C59_WOOD, .012)
        for z, d in Z:
            box(mb, R, (x, -d/2, z-.045), (.050, d-.04, .060), '#6E4228', 1, bev=.008)
    rinds = ('#C9923E', '#A8432F', '#B8A884', '#8E8678', '#D2A85A', '#7E5A3C', '#6E7E5A')
    for j, (z, d) in enumerate(Z):
        for i in range(2 if d < .40 else 3):
            k = 2 if d < .40 else 3
            box(mb, R, (0, -d*(i+.5)/k, z), (w, d/k-.022, .030), R.choice((C59_PALE, '#A8743E', '#B07C48')), 0, bev=.007)
        if j in (0, 2):                                                                              # forme grandi distese
            x = -w/2+.24
            k = 0
            while x < w/2-.18:
                r = .165 if j == 0 else .140
                c = rinds[(k*2+j) % 7]
                if j == 2 and k == 2:
                    c59_cut_wheel(mb, x, -d/2-.03, z+.016, r, .115, '#A8432F', '#E8CC84', .95, -108)
                else:
                    c59_wheel(mb, x, -d/2-.02, z+.016, r, R.uniform(.10, .13), c, False)
                    if j == 0 and k % 2 == 0:
                        c59_wheel(mb, x+R.uniform(-.015, .015), -d/2-.02, z+.142, r*.93, .105, rinds[(k*2+4) % 7], False)
                x += 2*r+.075
                k += 1
            continue
        r = (.0, .150, 0, .138, .122)[j]                                                             # forme in piedi: si girano
        t = .105
        yf = -d+.055
        box(mb, R, (0, yf-.022, z+.035), (w-.08, .020, .042), '#8E5A36', 0, bev=.005)
        box(mb, R, (0, yf+t+.022, z+.035), (w-.08, .020, .042), '#8E5A36', 0, bev=.005)
        n = int((w-.10)/(2*r+.030))
        for i in range(n):
            x = lerp(-w/2+.05+r+.01, w/2-.05-r-.01, i/(n-1))
            if j == 3 and i == 4:                                                                    # un posto vuoto: la forma e' a terra dalla spazzola
                continue
            with put(mb, x, yf+t, z+.018+r, 0, 0, R.uniform(-28, 28)):
                c59_wheel(mb, 0, 0, -r, r*R.uniform(.96, 1.0), t, rinds[(i*3+j) % 7], True, 1)
            if i:
                xm = x-(w-.12-2*r)/(n-1)/2
                box(mb, R, (xm, yf+t/2, z+.030), (.030, .090, .030), '#6E4228', 1, bev=.006)
    box(mb, R, (0, -.17, 2.42), (w+.10, .34, .040), C59_WOOD, 0, bev=.010)                            # ripiano alto: orci, si prende con la scaletta
    for i, (r, h, c, l) in enumerate(((.115, .30, '#6E5A4A', 0), (.090, .22, '#8A6A4C', 1), (.125, .34, '#5E6A5A', 0), (.095, .24, '#A08860', 0), (.120, .30, '#7A5444', 1), (.090, .25, '#5A6472', 0), (.110, .28, '#8E7450', 1))):
        c59_crock(mb, lerp(-w/2+.15, w/2-.15, i/6), -.17, 2.44, r, h, c, ('#D9C8A0', '#C9A45E', '#CFC2A6')[i % 3], '#A8432F', l)
    rod(mb, (-w/2-.04, -.40, 2.40), (w/2+.04, -.40, 2.40), .016, IRONC)                                # la guida della scaletta
    for s in (-1, 0, 1):
        tube(mb, [(s*(w/2-.03), -.33, 2.36), (s*(w/2-.03), -.37, 2.35), (s*(w/2-.03), -.40, 2.39)], .012, col=IRONC, n=6, reg=PLASTER, k=3)
    return mb


def p_c59_rail_ladder(R):
    """Scaletta che corre sulla guida: due rotelle di ferro in cima, piedi foderati di cuoio."""
    mb = MB()
    a, b = Vector((0, -1.02, 0)), Vector((0, -.42, 2.34))
    for s in (-1, 1):
        e = Vector((s*.20, 0, 0))
        tube(mb, [a+e, a.lerp(b, .5)+e+Vector((s*.006, 0, 0)), b+e*.92], .030, .025, C59_PALE, 10, W_PAINT[1], 5, .06)
        soft(mb, (s*.20, -1.02, -.004), (.085, .095, .070), '#5E3A28', 3, .05, 10, 7)
        x = s*.184
        with put(mb, x, -.40, 2.438, 0, 0, 90):
            turn(mb, [(0, -.012, .7), (.032, -.012, .8), (.024, 0, .7), (.032, .012, 1), (0, .012, 1)], '#6E767C', reg=PLASTER, n=16)
        tube(mb, [(x, -.425, 2.28), (x+s*.022, -.435, 2.36), (x+s*.022, -.40, 2.438)], .009, col=IRONC, n=6, reg=PLASTER, k=3)
    for i in range(7):
        p = a.lerp(b, (i+.9)/7.6)
        rod(mb, p+Vector((-.215, 0, 0)), p+Vector((.215, 0, 0)), .019, '#A06A3C' if i % 2 else '#96623A', reg=W_PAINT[1])
    return mb


def p_c59_barrel_cradle(R):
    """Tre barili sdraiati sulla culla di travi, con le tacche tonde. Uno e' in uso: spina di legno e ciotola che raccoglie la goccia."""
    mb = MB()
    r, L = .285, .74
    for y in (-.20, -.66):
        box(mb, R, (0, y, .20), (1.44, .11, .13), C59_WOOD, 0, bev=.018)
        for x in (-.66, 0, .66):
            box(mb, R, (x, y, .075), (.13, .15, .15), '#6E4228', 2, bev=.014)
        for x in (-.33, .33):                                                                        # zeppe che seguono la pancia
            for s in (-1, 1):
                with put(mb, x+s*.215, y, .30, 0, 0, -s*42):
                    box(mb, R, (0, 0, 0), (.17, .10, .075), '#A06C40', 0, bev=.012)
    cols = (('#8A5434', '#5E4A3C'), ('#96603A', '#5E4A3C'), ('#7E4A30', '#5E4A3C'))
    for i, (x, z) in enumerate(((-.33, .56), (.33, .56), (0, 1.045))):
        with put(mb, x, -.07, z, 0, 90):
            barrel(mb, R, r*.90, L, cols[i][0], cols[i][1])
            turn(mb, [(r*.80, L-.030, .6), (r*.79, L-.018, .9), (0, L-.016, 1)], ('#B07C4A', '#A8703E', '#9E6A3E')[i], reg=W_PAINT[1], n=26)
        for q in (-.10, .0, .10):
            box(mb, R, (x+q, -L-.056, z), (.004, .004, 2*math.sqrt(max(0, (r*.74)**2-q*q))), '#5E3A26', 2, bev=.001)
        with put(mb, x, -.44, z+r*.985):
            soft(mb, (0, 0, -.016), (.055, .055, .040), '#C99A5E', 2.4, .04, 10, 6)                   # tappo di sopra
    y, z = -L-.05, .385
    with put(mb, -.33, y, z, 0, 90):
        turn(mb, [(.030, -.02, .7), (.026, .05, 1), (.020, .15, 1), (.024, .16, 1), (0, .162, .9)], '#C99A5E', reg=W_PAINT[1], n=14)
    rod(mb, (-.33, y-.105, z+.01), (-.33, y-.105, z+.085), .010, '#8E5A34', reg=W_PAINT[1])
    box(mb, R, (-.33, y-.105, z+.090), (.080, .022, .022), '#A8432F', 0, bev=.006)
    tube(mb, [(-.33, y-.125, z-.015), (-.33, y-.125, z-.045)], .012, .009, '#C99A5E', 8, PLASTER, 2)
    soft(mb, (-.33, y-.125, z-.080), (.012, .012, .022), '#9E3A2A', 2, 0, 7, 5)
    bark_z = .185                                                                                    # ceppo sotto la ciotola
    turn(mb, [(.165, 0, .7), (.150, .04, .9), (.145, bark_z-.012, 1), (.135, bark_z, .9)], '#7A4C34', (-.33, y-.115, 0), W_PAINT[1], 20, wob=.06)
    turn(mb, [(.136, bark_z-.001, .85), (.08, bark_z+.001, 1), (0, bark_z+.001, .9)], '#D9A06C', (-.33, y-.115, 0), W_PAINT[1], 20)
    turn(mb, [(0, 0, .6), (.045, 0, .7), (.088, .034, 1), (.098, .062, 1), (.088, .062, .9), (.070, .036, .6), (0, .030, .6)], '#A87444', (-.33, y-.115, bark_z), W_PAINT[1], 22)
    turn(mb, [(.074, .040, .9), (0, .041, 1)], '#7E2E26', (-.33, y-.115, bark_z), PLASTER, 18)
    return mb


def p_c59_mushroom_logs(R, w=1.72):
    """I tronchi dei funghi: cinque tronchi forati e inoculati, poggiati al cavalletto sopra un letto di muschio; una grondaia di corteccia presa dalla roccia li tiene bagnati."""
    mb = MB()
    for s in (-1, 1):                                                                                # cavalletto
        x = s*(w/2-.10)
        for q in (-1, 1):
            tube(mb, [(x, -.34+q*.20, 0), (x, -.34+q*.02, .98)], .032, .028, C59_WOOD, 9, W_PAINT[1], 3, .06)
        box(mb, R, (x, -.34, .36), (.045, .32, .055), '#6E4228', 1, bev=.010)
    tube(mb, [(-w/2, -.34, .90), (0, -.34, .885), (w/2, -.34, .90)], .038, .034, '#96603A', 10, W_PAINT[1], 5, .06)
    box(mb, R, (0, -.48, .035), (w+.06, .82, .075), '#5E4030', 0, bev=.016)                            # vassoio di assi col muschio
    for s in (-1, 1):
        box(mb, R, (0, -.48+s*.41, .075), (w+.10, .040, .09), C59_WOOD, 0, bev=.010)
        box(mb, R, (s*(w/2+.03), -.48, .075), (.040, .86, .09), C59_WOOD, 1, bev=.010)
    for i in range(74):
        soft(mb, (R.uniform(-w/2+.05, w/2-.05), R.uniform(-.84, -.12), .055), (R.uniform(.09, .17), R.uniform(.09, .15), R.uniform(.045, .07)), R.choice(C59_MOSS), 2, .22, 9, 5)
    kinds = (('#A06A40', '#E8D8B4', 0), ('#E0B65E', '#F0E2BC', 1), ('#8E5638', '#E8D8B4', 0), ('#D9C9A8', '#F0E6D0', 1), ('#A8623A', '#E8D8B4', 0))
    for i in range(5):
        x = lerp(-w/2+.20, w/2-.20, i/4)
        a, b = Vector((x+R.uniform(-.02, .02), -.80, .09)), Vector((x+R.uniform(-.03, .03), -.30, 1.16))
        r = R.uniform(.075, .092)
        v = (b-a).normalized()
        o = mb.M.copy()
        U = Vector((1, 0, 0))
        N = U.cross(v).normalized()                                                                  # verso la stanza e in su
        if N.y > 0:
            N = -N
        mb.M = o @ Matrix.Translation(a) @ Matrix((U, -N, v)).transposed().to_4x4()
        L = (b-a).length
        bark = ('#8E8476', '#7A5A44', '#8A7C6C', '#6E5240', '#857868')[i]                             # Z lungo il tronco, -Y verso la stanza
        with tint(mb, bark):
            sheet(mb, lambda u, q: (lambda t, k: Vector((r*k*math.cos(t), r*k*math.sin(t), L*q)))(6.2832*u, 1+.05*n3((math.cos(6.2832*u)*2, math.sin(6.2832*u)*2, q*6), 1., i)-.03*(int(u*20+.5) % 2)), 20, 14, W_PAINT[1], lambda u, q: (.62 if int(u*20+.5) % 2 else 1.02)*(1+.35*n3((u*9, q*14, i), 1.)), lambda u, q: (tri_wave(q*2), .1+.8*abs(2*u-1)))
        for z, s in ((0, -1), (L, 1)):
            turn(mb, [(r*.99, z, .7), (r*.6, z+s*.004, 1), (0, z+s*.005, .85)][::s], '#D2A070', reg=W_PAINT[1], n=20)
        cap, stem, fan = kinds[i]
        for j in range(17):
            q, t = R.uniform(.10, .93)*L, math.radians(R.uniform(-168, -12))
            with put(mb, r*.93*math.cos(t), r*.93*math.sin(t), q, math.degrees(t), 0, R.uniform(38, 66)):   # il gambo esce dalla corteccia e gira verso l'alto
                k = R.uniform(.55, 1.15)
                if fan:                                                                              # orecchioni: ventagli a mensola
                    for m in range(3):
                        with put(mb, .012*m, .018*(m-1), .010+.016*m, 26*(m-1)):
                            turn(mb, [(.005, 0, .7), (.014*k, .016*k, .8), (.040*k, .034*k, 1), (.044*k, .040*k, 1.05), (.022*k, .036*k, 1), (0, .028*k, .9)], tuple_hex(cap, R.uniform(.9, 1.08)), reg=PLASTER, n=11, wob=.18)
                else:
                    turn(mb, [(.012*k, 0, .7), (.010*k, .030*k, 1), (.013*k, .040*k, .8)], stem, reg=PLASTER, n=7)
                    turn(mb, [(.013*k, .036*k, .55), (.042*k, .030*k, .6), (.047*k, .038*k, .95), (.040*k, .056*k, 1), (.022*k, .068*k, 1.05), (0, .071*k, 1.05)], tuple_hex(cap, R.uniform(.88, 1.1)), reg=PLASTER, n=13, wob=.06)
        for j in range(5):                                                                           # tappi di cera dove e' entrato il seme
            t = math.radians(R.uniform(-160, -20))
            soft(mb, (r*math.cos(t), r*math.sin(t), L*(j+.5)/5), (.022, .022, .022), '#E2C88A', 2, 0, 7, 5)
        mb.M = o
    z0, z1 = 1.46, 1.36                                                                              # grondaia: viene dalla roccia (a +X) e scende verso il fronte
    x0, x1 = w/2+.62, -w/2+.02
    g = lambda u, v: (lambda t: Vector((lerp(x0, x1, v), -.38+.062*math.cos(t), lerp(z0, z1, v)+.055*math.sin(t))))(math.pi+math.pi*u)
    with tint(mb, '#8A5A3A'):
        sheet(mb, g, 10, 16, W_PAINT[1], 1., lambda u, v: (tri_wave(v*2), .2+.6*u), flip=True)
        sheet(mb, lambda u, v: g(u, v)+Vector((0, .010*math.cos(math.pi+math.pi*u), .010*math.sin(math.pi+math.pi*u))), 10, 16, W_PAINT[1], .7, lambda u, v: (tri_wave(v*2), .2+.6*u), flip=False)
    c59_water(mb, lambda u, v: Vector((lerp(x0, x1+.02, v), -.38+.090*(u-.5), lerp(z0, z1, v)-.026)), 3, 30, lambda u, v: tuple(lerp(a, b, max(0, min(1, .4+.8*n3((u*2, v*13, 1), 1.)))) for a, b in zip(hx('#4E8A92'), hx('#D6ECE8'))), False)
    for x in (-w/2+.16, w/2-.22):
        q = lerp(z0, z1, (x-x0)/(x1-x0))
        tube(mb, [(x, -.02, q+.16), (x, -.20, q+.13), (x, -.38, q-.075), (x, -.455, q+.02)], .010, col=IRONC, n=6, reg=PLASTER, k=4)
    for i in range(5):                                                                               # un filo di gocce sopra ogni tronco
        x = lerp(-w/2+.20, w/2-.20, i/4)
        q = lerp(z0, z1, (x-x0)/(x1-x0))-.07
        for k in range(3):
            soft(mb, (x, -.40, q-.03-.055*k), (.010, .010, .020), '#CFE6E4', 2, 0, 6, 5)
    return mb


def c59_scale(mb, R, x, y, z, a=0):
    """Bilancia grande a due piatti: colonna tornita di cedro, giogo d'ottone, piatti di rame appesi a tre catenelle. Pende dalla parte dei pesi."""
    with put(mb, x, y, z, a):
        box(mb, R, (0, 0, .022), (.40, .18, .044), '#6E3E28', 0, bev=.012)
        turn(mb, [(.050, .044, .8), (.052, .060, 1), (.026, .085, .9), (.022, .20, 1), (.032, .26, 1), (.020, .30, .9), (.018, .50, 1), (.030, .52, 1), (.020, .56, 1), (0, .575, 1)], '#96603A', reg=W_PAINT[1], n=18, sm=1)
        tilt = .045
        P = [(-.27, 0, .525+tilt), (-.14, 0, .555+tilt*.6), (0, 0, .535), (.14, 0, .555-tilt*.6), (.27, 0, .525-tilt)]
        tube(mb, P, .010, col=BRASS, n=9, reg=PLASTER, k=4)
        soft(mb, (0, -.026, .515), (.050, .024, .050), BRASS, 2, 0, 14, 9)
        rod(mb, (0, -.030, .53), (.012, -.030, .40), .004, IRONC, .002)
        for s, zz in ((-1, .525+tilt), (1, .525-tilt)):
            px, pz = s*.27, zz-.33
            ring_rod(mb, (px, 0, zz-.012), .014, .004, BRASS, 10, 'y')
            for q in (.5, 2.6, 4.7):
                tube(mb, [(px, 0, zz-.024), (px+.105*math.cos(q), .105*math.sin(q), pz+.016)], .0035, col=BRASS, n=5, reg=PLASTER, k=1)
            turn(mb, [(0, -.022, .7), (.070, -.016, .8), (.108, .010, 1), (.116, .016, 1), (.106, .014, .9), (.066, -.008, .75), (0, -.014, .7)], COPPER, (px, 0, pz), PLASTER, 28)
        c59_bundle(mb, R, -.27, 0, .525+tilt-.33-.012, '#5E7E6A', .80, 30)
        for q, (dx, dy, r) in enumerate(((-.030, .010, .034), (.036, .016, .028), (.004, -.040, .024))):
            turn(mb, [(0, 0, .6), (r, 0, .7), (r*1.04, r*.7, 1), (r*.8, r*1.3, 1), (r*.3, r*1.45, 1), (r*.34, r*1.8, 1), (0, r*1.9, 1)], '#6E6A72', (.27+dx, dy, .525-tilt-.33-.012), PLASTER, 14)


def c59_weight(m, Q):
    """Peso di pietra col pomello di ferro."""
    turn(m, [(0, 0, .6), (.042, 0, .7), (.045, .012, .95), (.043, .048, 1), (.034, .060, 1), (.012, .064, .9), (.010, .076, 1), (.017, .088, 1), (0, .094, 1)], '#7A7684', reg=PLASTER, n=18, sm=1)


def p_c59_portion_counter(R, w=1.95):
    """Il banco delle porzioni: bilancia, teli pronti, e dietro la casella di ogni famiglia col suo filo colorato. La fila in alto e' piena da settimane: nessuno e' venuto."""
    mb = MB()
    h, d = .84, .60
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.03), (w, d/3-.006, .060), ('#8A5232', '#965C38', '#824A2E')[i], 0, bev=.012)
    for s in (-1, 1):
        for y in (-.07, -d+.07):
            box(mb, R, (s*(w/2-.10), y, h/2-.03), (.095, .095, h-.06), C59_WOOD, 2, bev=.014)
        box(mb, R, (s*(w/2-.10), -d/2, .64), (.060, d-.12, .09), '#6E4228', 1, bev=.010)
    box(mb, R, (0, -d/2, .20), (w-.10, d-.08, .034), '#A06C40', 0, bev=.010)
    k = 7                                                                                            # le caselle
    z0, hh, W = 1.24, .285, w+.02
    box(mb, R, (0, -.018, z0+1.5*hh), (W, .022, 3*hh+.02), '#6E3E2A', 0, bev=.004)
    for j in range(4):
        box(mb, R, (0, -.135, z0+j*hh), (W+(.08 if j == 3 else 0), .25+(.05 if j == 3 else 0), .024), C59_WOOD, 0, bev=.007)
    for i in range(k+1):
        box(mb, R, (-W/2+W*i/k, -.130, z0+1.5*hh), (.022, .235, 3*hh), '#96603A', 2, bev=.006)
    fresh = ('#5E7E6A', '#B8683E', '#D2B684', '#6E8A94', '#A8504A', '#C9A04E', '#7E7A98')
    for j in range(3):
        for i in range(k):
            x, z = -W/2+W*(i+.5)/k, z0+j*hh
            c = fresh[(i*3+j*2) % 7]
            tube(mb, [(x-.03, -.262, z-.004), (x, -.272, z-.030), (x+.03, -.262, z-.004)], .006, col=c, n=5, reg=PLASTER, k=3)      # il filo della famiglia
            if j == 2:                                                                               # fila mai ritirata: teli scoloriti, polvere, rametto secco
                c59_bundle(mb, R, x+R.uniform(-.012, .012), -.140, z+.012, c, 1.0, R.uniform(-25, 25), .52)
                tube(mb, [(x-.02, -.215, z+.150), (x+.03, -.240, z+.105), (x+.05, -.250, z+.050)], .003, col='#8A6A44', n=4, reg=PLASTER, k=2)
                for q in range(6):
                    leaf(mb, R, Vector((x+.012*q-.012, -.235-.004*q, z+.140-.017*q)), .036, ('#9A7E4A', '#86683C', '#A88E58'))
            elif (j, i) in ((1, 1), (1, 5), (0, 3)):
                c59_bundle(mb, R, x, -.140, z+.012, c, .98, R.uniform(-25, 25))
    for a, b in (((-W/2+.01, -.05), 1), ((W/2-.01, -.05), 1)):                                        # ragnatela nell'angolo della fila in alto
        x, y = a
        for t in (.2, .45, .7):
            s = 1 if x < 0 else -1
            tube(mb, [(x, -.258, z0+3*hh-.02-.16*t), (x+s*.05*t, -.262, z0+3*hh-.02-.07*t), (x+s*.16*t, -.258, z0+3*hh-.02)], .0016, col='#C9C6C0', n=3, reg=PLASTER, k=3)
    c59_scale(mb, R, -.18, -.34, h, 6)
    for i, x in enumerate((.36, .60, .83)):                                                          # porzioni pronte: in fila, troppe
        for y in (-.42, -.20):
            c59_bundle(mb, R, x+R.uniform(-.015, .015), y-.02, h, fresh[(i*2+(y < -.3)*3) % 7], 1.0, R.uniform(-30, 30))
    box(mb, R, (-.72, -.34, h+.014), (.36, .28, .028), '#A87848', 0, bev=.010)                        # tagliere: lo speck che si sta affettando
    soft(mb, (-.78, -.32, h+.026), (.20, .13, .10), '#8A3E30', 3.2, .06, 18, 9)
    soft(mb, (-.78, -.32, h+.090), (.19, .12, .040), '#E2C8A0', 3., .05, 16, 6)
    for i in range(3):
        soft(mb, (-.645+.030*i, -.33, h+.027), (.016, .115, .085), '#B0584A', 3, .05, 12, 8)
    prop(mb, 'tool', 'c59_peso', c59_weight, .10, -.50, h, 0)
    prop(mb, 'knife', 'c59_coltello', lambda m, Q: knife(m, Q, 0, 0, 0), -.62, -.50, h, 100)
    for i in range(4):                                                                               # sotto: teli piegati e cassetta dei pesi
        soft(mb, (-.62, -.31, .217+.045*i), (.40-.01*i, .30, .052), ('#D2B684', '#5E7E6A', '#A8504A', '#6E8A94')[i], 5, .03, 20, 7)
    for i in range(9):
        soft(mb, (.10+.105*(i % 3)+R.uniform(-.01, .01), -.42+.12*(i//3), .212), (.13, .12, .10), R.choice(('#C9A06A', '#B88E58', '#D2AC78')), 2.3, .10, 11, 8)      # patate
    c59_crock(mb, .62, -.30, .218, .125, .30, '#6E5A4A', '#CFC2A6')
    c59_crock(mb, .86, -.27, .218, .085, .22, '#8A6A4C', '#C9A45E', lid=True)
    return mb


def c59_comb(mb, R, w, h, s=.0175, full=.65, seed=0):
    """Favo nel suo telaino, nel piano XZ, faccia verso -Y: celle piene d'oro, celle chiuse di cera, celle vuote."""
    with tint(mb, '#C98A2E'):
        for y, fl in ((.012, True), (-.010, False)):
            quad(mb, [(-w/2, y, 0), (w/2, y, 0), (w/2, y, h), (-w/2, y, h)][::-1 if fl else 1], PLASTER, .75)
    o, cl = getattr(mb, 't', None), getattr(mb, 'cls', None)
    mb.t, mb.cls = None, (0., .25)
    nx, nz = int(w/(1.5*s)), int(h/(1.732*s))
    for i in range(nx):
        for j in range(nz):
            x, z = -w/2+s+1.5*s*i, .9*s+1.732*s*(j+.5*(i % 2))
            if z > h-.8*s:
                continue
            k = n3((x*6, z*6, seed), 1.)
            c, e = (hx('#E8C878'), .4) if k > .16 else (hx('#E89A22'), -.3) if k > -.5+full*.1 else (hx('#7A4618'), -.9)
            V = [(x+s*q*math.cos(1.0472*g), y, z+s*q*math.sin(1.0472*g)) for q, y in ((.97, -.012), (.74, -.0135), (.58, -.0125+e*.004)) for g in range(6)]
            rim_ = tuple(1.15*p for p in hx('#D9A648'))
            mb.add(V, [(6*r+g, 6*r+(g+1) % 6, 6*r+6+(g+1) % 6, 6*r+6+g) for r in (0, 1) for g in range(6)]+[tuple(range(12, 18))], [uv(PLASTER, .4, .4)]*18, [rim_]*12+[c]*6, smooth=False)
    mb.t, mb.cls = o, cl
    for x in (-1, 1):
        box(mb, R, (x*(w/2+.010), 0, h/2), (.022, .034, h+.02), '#B8844E', 2, bev=.004)
    box(mb, R, (0, 0, h+.010), (w+.12, .036, .026), '#B8844E', 0, bev=.005)
    box(mb, R, (0, 0, -.008), (w+.04, .034, .018), '#A8743E', 0, bev=.004)


def c59_honey_jar(mb, x, y, z, r=.050, h=.13, cap='#D9C8A0'):
    """Vaso di miele: vetro d'ambra e cappuccio di tela."""
    o = getattr(mb, 'cls', None)
    mb.cls = (0., .15)
    turn(mb, [(0, 0, .55), (r*.92, 0, .65), (r, .010, .85), (r, h*.70, 1.05), (r*.84, h*.80, 1.1)], '#D98A1E', (x, y, z), PLASTER, 16)
    mb.cls = o
    turn(mb, [(r*1.04, h*.74, .75), (r*.90, h*.84, .9), (r*.92, h*.96, 1), (0, h*1.0, 1.05)], cap, (x, y, z), PLASTER, 16, wob=.06)
    turn(mb, [(r*.90, h*.80, .8), (r*.96, h*.83, 1), (r*.90, h*.86, .8)], '#A8432F', (x, y, z), PLASTER, 14)


def p_c59_honey_bench(R, w=1.40, d=.52, h=.80):
    """Il banco del miele sotto la finestra: telaini di favo da disopercolare sulla vaschetta, vasi pieni in riga dove la luce li accende."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.028), (w, d/3-.006, .056), ('#96623A', '#8A5634', '#A06C40')[i], 0, bev=.012)
    for s in (-1, 1):
        for y in (-.06, -d+.06):
            tube(mb, [(s*(w/2-.12), y, h-.05), (s*(w/2-.06), y*1.02, 0)], .036, .030, C59_WOOD, 9, W_PAINT[1], 3, .05)
        box(mb, R, (s*(w/2-.09), -d/2, .30), (.045, d-.10, .06), '#6E4228', 1, bev=.010)
    box(mb, R, (0, -d/2, .335), (w-.16, .30, .028), '#A06C40', 0, bev=.008)
    x, y = -.30, -.27                                                                                # vaschetta di legno con tre telaini in piedi
    for s in (-1, 1):
        box(mb, R, (x, y+s*.135, h+.050), (.60, .022, .10), '#A8743E', 0, bev=.006)
        box(mb, R, (x+s*.29, y, h+.050), (.022, .27, .10), '#A8743E', 1, bev=.006)
    c59_water(mb, lambda u, v: Vector((x+(u-.5)*.56, y+(v-.5)*.25, h+.030)), 6, 4, lambda u, v: tuple(q*(.9+.3*n3((u*4, v*4, 1), 1.)) for q in hx('#D98A1E')))
    for i, yy in enumerate((.085, .005, -.080)):
        with put(mb, x+R.uniform(-.01, .01), y+yy, h+.050, R.uniform(-1.5, 1.5), -9 if i == 2 else 0):
            c59_comb(mb, R, .42, .235, .0185, 1, i)
    with put(mb, .26, -.32, h+.012, 14, -84):                                                         # un favo steso sull'asse, da aprire
        c59_comb(mb, R, .30, .19, .0185, 1, 7)
    for i in range(5):
        c59_honey_jar(mb, .18+.118*i, -.10-.012*(i % 2), h, .050, .130, ('#D9C8A0', '#A8504A', '#D9C8A0', '#5E7E6A', '#D9C8A0')[i])
    prop(mb, 'honeypot', 'c59_miele', lambda m, Q: c59_honey_jar(m, 0, 0, 0, .056, .14, '#C9A45E'), .52, -.36, h, 0)
    for i, (px, c) in enumerate(((-.42, '#8A6A4C'), (-.14, '#A08860'), (.16, '#6E5A4A'), (.44, '#7A5444'))):
        c59_crock(mb, px, -d/2, .349, .105, .25+.02*(i % 2), c, ('#C9A45E', '#D9C8A0')[i % 2])
    return mb


def p_c59_extractor(R):
    """Lo smielatore: mastello di doghe su tre gambe, gabbia coi telaini, manovella con le due ruote dentate, cannella che versa il miele nell'orcio."""
    mb = MB()
    r, z0, z1 = .265, .44, 1.00
    n = 20
    for i in range(n):
        a0, a1 = 6.2832*i/n+.012, 6.2832*(i+1)/n-.012
        with tint(mb, ('#A06C40', '#8E5A36', '#B07C48')[(i*2) % 3]):
            sheet(mb, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), lerp(z0, z1, v))))(lerp(a0, a1, u), r+.012*math.sin(math.pi*v)), 2, 5, W_PAINT[1], lambda u, v: .82+.18*v, lambda u, v: (.1+.6*v, .2+.5*u))
    turn(mb, [(0, z0+.02, .5), (r*.985, z0+.02, .5), (r*.94, z0+.30, .55), (r*.94, z1, .9), (r*1.01, z1, 1)][::-1], '#7A5030', reg=W_PAINT[1], n=30)
    turn(mb, [(r*.99, z0-.004, .6), (0, z0-.006, .5)], '#5E3A26', reg=W_PAINT[1], n=30)
    for z in (z0+.07, z1-.07):
        turn(mb, [(r+.004, z-.020, .8), (r+.022, z-.018, 1), (r+.022, z+.018, 1), (r+.004, z+.020, .8)], IRONC, reg=PLASTER, n=32)
    for i in range(3):
        a = math.radians(90+120*i)
        tube(mb, [(r*.80*math.cos(a), r*.80*math.sin(a), z0+.05), (r*1.08*math.cos(a), r*1.08*math.sin(a), 0)], .034, .028, C59_WOOD, 9, W_PAINT[1], 3, .05)
    rod(mb, (0, 0, z0+.02), (0, 0, z1+.13), .013, '#6E767C')
    for i in range(3):                                                                               # la gabbia coi telaini che gira
        with put(mb, 0, 0, z0+.24, 120*i+20):
            with put(mb, 0, -.105, 0, 0, 0):
                c59_comb(mb, R, .27, .26, .021, .4, 11+i)
    box(mb, R, (0, 0, z1+.032), (2*r+.10, .080, .050), C59_WOOD, 0, bev=.010)
    with put(mb, 0, 0, z1+.105):                                                                     # ruota piana sull'asse
        turn(mb, [(0, -.010, .7), (.085, -.010, .8), (.085, .010, 1), (0, .012, 1)], '#7A8288', reg=PLASTER, n=24)
        for i in range(14):
            a = 6.2832*i/14
            box(mb, R, (.092*math.cos(a), .092*math.sin(a), 0), (.020, .014, .018), '#7A8288', 0, Matrix.Rotation(a, 4, 'Z'), .002)
    with put(mb, .108, 0, z1+.185, 0, 0, 90):                                                        # ruota ritta con la manovella
        turn(mb, [(0, -.010, .7), (.070, -.010, .8), (.070, .010, 1), (0, .012, 1)], '#8A9298', reg=PLASTER, n=22)
        for i in range(12):
            a = 6.2832*i/12
            box(mb, R, (.076*math.cos(a), .076*math.sin(a), 0), (.018, .014, .018), '#8A9298', 0, Matrix.Rotation(a, 4, 'Z'), .002)
    box(mb, R, (.185, 0, z1+.115), (.040, .060, .150), C59_WOOD, 2, bev=.008)
    tube(mb, [(.10, 0, z1+.185), (.27, 0, z1+.185), (.285, 0, z1+.185)], .010, col=IRONC, n=8, reg=PLASTER, k=2)
    tube(mb, [(.283, 0, z1+.185), (.290, -.06, z1+.23), (.290, -.12, z1+.265)], .010, col=IRONC, n=8, reg=PLASTER, k=3)
    rod(mb, (.285, -.12, z1+.265), (.375, -.12, z1+.265), .017, '#A8432F', .020, 12, W_PAINT[1])
    y = -r-.01                                                                                       # cannella, filo di miele, orcio
    tube(mb, [(0, y+.03, z0+.055), (0, y-.05, z0+.050), (0, y-.075, z0+.020)], .020, .017, BRASS, 10, PLASTER, 3)
    box(mb, R, (0, y-.030, z0+.085), (.060, .014, .016), BRASS, 0, bev=.003)
    o = getattr(mb, 'cls', None)
    mb.cls = (0., .12)
    tube(mb, [(0, y-.076, z0+.018), (.002, y-.080, z0-.08), (0, y-.080, .205)], .009, .005, '#E09A24', 8, PLASTER, 4)
    turn(mb, [(.088, .205, .9), (.04, .208, 1), (0, .212, 1)], '#E09A24', (0, y-.080, 0), PLASTER, 20)
    mb.cls = o
    turn(mb, [(0, 0, .5), (.088, 0, .6), (.112, .05, .9), (.118, .14, 1), (.100, .215, 1), (.108, .235, 1.05), (.092, .235, .8), (.088, .190, .5)], '#7A5444', (0, y-.080, 0), PLASTER, 24, sm=1)
    return mb


def c59_braid(mb, R, x, y, z, L, col, white=False):
    """Treccia di cipolle o d'aglio: gambi intrecciati e bulbi a spina."""
    for k in range(3):
        tube(mb, [(x+.013*math.sin(k*2.09+j*1.5), y+.011*math.cos(k*2.09+j*1.5), z-L*j/9) for j in range(10)], .0085, .010, ('#C9AE78', '#B89A62', '#D2BC8A')[k], 5, PLASTER, 2)
    n = round(L/.036)
    for i in range(n):
        a, q = i*2.4, z-L*.16-(L*.88)*(i+.5)/n
        s = R.uniform(.88, 1.12)*(.80 if white else 1.)
        cx, cy = x+.034*s*math.cos(a), y+.034*s*math.sin(a)
        c = tuple_hex(R.choice(col), R.uniform(.92, 1.06))
        turn(mb, [(0, -.032, .7), (.018, -.030, .8), (.033, -.010, 1), (.029, .012, 1), (.010, .030, 1), (.004, .046, .95)], c, (cx, cy, q), PLASTER, 11, wob=.10 if white else .03)


def c59_trout(mb, R, l=.34, smoked=True):
    """Trota nel piano XZ, testa in basso, con pinne, coda e macchie. Origine alla coda."""
    back, belly = ('#6E3C1C', '#B8742E') if smoked else ('#5E6E5A', '#D2C8B4')
    A, B = hx(back), hx(belly)
    P = ((0, .000), (.022, .05), (.040, .16), (.078, .34), (.098, .52), (.094, .70), (.074, .84), (.044, .94), (0, 1.0))
    o, cl = getattr(mb, 't', None), getattr(mb, 'cls', None)
    mb.t, mb.cls = None, (0., .38)
    f = lambda u, v: (lambda p, a: Vector((l*p[0]*1.35*math.cos(a), l*p[0]*.62*math.sin(a), -l*p[1])))(P[round(v*8)], 6.2832*u)
    sheet(mb, f, 16, 8, PLASTER, lambda u, v: tuple(lerp(a, b, c59_smooth(-.5, .7, -math.cos(6.2832*u)))*(1-.45*(n3((u*9, v*11, l), 1.3) > .24)*(math.cos(6.2832*u) > -.3)) for a, b in zip(A, B)), lambda u, v: (.2+.3*u, .2+.3*v), flip=True)
    fin = tuple(.75*q for q in A)
    for V in ([(0, 0, -l*.06), (l*.12, 0, l*.10), (0, 0, l*.05), (-l*.12, 0, l*.10)], [(l*.115, 0, -l*.42), (l*.20, 0, -l*.40), (l*.125, 0, -l*.58)], [(-l*.11, 0, -l*.36), (-l*.18, 0, -l*.30), (-l*.12, 0, -l*.46)], [(-l*.10, 0, -l*.68), (-l*.19, 0, -l*.58), (-l*.12, 0, -l*.76)]):
        both(mb, V, [tuple(range(len(V)))], [uv(PLASTER, .4, .4)]*len(V), [fin]*len(V))
    mb.t, mb.cls = o, cl
    for s in (-1, 1):
        soft(mb, (l*.035, s*l*.046, -l*.925), (.013, .010, .013), '#E8DCC0', 2, 0, 7, 5)
        soft(mb, (l*.035, s*(l*.046+.004), -l*.923), (.007, .006, .007), '#2A1E16', 2, 0, 6, 4)


def p_c59_larder_wheel(R, top=.0, drop=.34):
    """La giostra: ruota di cedro appesa a una girella di ferro. I dischi di legno infilati sulle corde fermano i topi; si gira per prendere cio' che serve."""
    mb = MB()
    mb.hung = False
    r, z = .62, -drop
    ring_rod(mb, (0, 0, -.03), .030, .009, IRONC, 14, 'x')
    turn(mb, [(0, -.075, .8), (.022, -.070, 1), (.026, -.095, 1), (.016, -.115, .9), (0, -.118, .8)], '#6E767C', reg=PLASTER, n=14)
    rope(mb, (0, 0, -.10), (0, 0, z+.02), '#C9AE78', .013, 14)
    turn(mb, [(0, -.170, .55), (.20, -.200, .60), (.215, -.196, .9), (.20, -.186, 1), (.03, -.150, 1), (0, -.148, 1)], '#A06C40', reg=W_PAINT[1], n=32)   # il disco grande contro i topi
    n = 20
    for i in range(n):
        a = 6.2832*(i+.5)/n
        with put(mb, r*math.cos(a), r*math.sin(a), z, math.degrees(a)+90):
            box(mb, R, (0, 0, 0), (6.2832*r/n+.012, .065, .046), ('#96603A', '#8A5434')[i % 2], 0, bev=.010)
    for i in range(3):
        a = math.pi*i/3
        seg(mb, R, (-r*math.cos(a), -r*math.sin(a), z+.006), (r*math.cos(a), r*math.sin(a), z+.006), (.050, .042), C59_WOOD, .008)
    turn(mb, [(0, z-.045, .7), (.060, z-.042, .9), (.075, z, 1), (.060, z+.045, 1), (0, z+.050, 1)], '#6E4228', reg=W_PAINT[1], n=20)
    for i in range(3):
        a = 2.0944*i+.3
        tube(mb, [(0, 0, z+.13), (r*.55*math.cos(a), r*.55*math.sin(a), z+.028)], .006, col='#C9AE78', n=5, reg=PLASTER, k=2)
    k = 10
    for i in range(k):
        a = 6.2832*i/k
        x, y = r*math.cos(a), r*math.sin(a)
        tube(mb, [(x, y, z-.02), (x+.003, y, z-.12)], .0055, col='#C9AE78', n=5, reg=PLASTER, k=2)
        turn(mb, [(0, z-.086, .6), (.052, z-.094, .7), (.056, z-.088, 1), (.012, z-.076, 1), (0, z-.075, 1)], '#B07C48', (x, y, 0), W_PAINT[1], 18)
        q = z-.115
        if i % 2 == 0:
            with put(mb, x, y, q-.030, R.uniform(0, 360)):
                c59_trout(mb, R, R.uniform(.31, .37))
        elif i % 4 == 1:
            c59_braid(mb, R, x, y, q, .40, ('#C97A3E', '#B8622E', '#D28A4A', '#9A3E46'))
        else:
            c59_braid(mb, R, x, y, q, .34, ('#EAE0D0', '#DCD0C4', '#E2D2DA'), True)
    return mb


def c59_milk_can(m, Q):
    """Bidoncino di latta per il latte, col coperchio e il manico."""
    turn(m, [(0, 0, .5), (.066, 0, .65), (.071, .010, .9), (.071, .175, 1), (.050, .215, 1), (.044, .232, .95), (.050, .250, 1), (.050, .262, 1), (0, .270, 1.05)], '#B4BABC', reg=PLASTER, n=22)
    soft(m, (0, 0, .266), (.030, .030, .022), '#B4BABC', 2, 0, 9, 6)
    for z in (.030, .165):
        turn(m, [(.071, z-.006, .8), (.076, z, 1), (.071, z+.006, .8)], '#6A6866', reg=PLASTER, n=22)
    tube(m, [(-.058, 0, .200), (-.080, 0, .280), (0, 0, .345), (.080, 0, .280), (.058, 0, .200)], .0055, col='#6A6866', n=6, reg=PLASTER, k=4)


def c59_butter(m, Q):
    """Panetto di burro con lo stampo d'abete, sulla foglia."""
    for i in range(3):
        soft(m, (.02*(i-1), .010*(i % 2), 0), (.17, .13, .010), ('#5E7E3A', '#6E8E46', '#547434')[i], 2.2, .12, 14, 5)
    turn(m, [(0, .006, .7), (.050, .006, .8), (.055, .016, 1), (.053, .046, 1), (.046, .052, 1), (0, .053, 1)], '#E0BE62', reg=PLASTER, n=22)
    for i in range(3):
        a, w = .030-.020*i, .028-.006*i
        with tint(m, '#B8923E'):
            m.add([(-w, -a, .0555), (w, -a, .0555), (0, -a+.028, .0555)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)


def c59_ladle(m, Q):
    """Mestolo di legno col manico a gancio."""
    turn(m, [(0, 0, .6), (.034, .006, .8), (.048, .034, 1), (.046, .046, 1), (.040, .038, .7), (0, .014, .6)], '#A87444', reg=W_PAINT[1], n=16)
    tube(m, [(.044, 0, .036), (.12, 0, .050), (.24, 0, .058), (.275, 0, .044)], .009, .007, '#A87444', 7, W_PAINT[1], 3)


def c59_cat_bowl(m, Q):
    """La ciotolina bassa del cacciatore di topi: resta la lisca."""
    turn(m, [(0, 0, .6), (.058, 0, .7), (.072, .010, .9), (.066, .036, 1), (.058, .036, .9), (.052, .014, .65), (0, .012, .7)], '#5E7E86', reg=PLASTER, n=22)
    tube(m, [(-.040, .004, .020), (0, 0, .024), (.034, -.004, .020)], .0032, col='#E8DEC8', n=5, reg=PLASTER, k=2)
    for i in range(4):
        x = -.026+.015*i
        tube(m, [(x-.004, -.016, .019), (x, 0, .024), (x-.004, .016, .019)], .0020, col='#E8DEC8', n=4, reg=PLASTER, k=1)
    soft(m, (.042, -.005, .014), (.022, .016, .014), '#D9CDB4', 2, .1, 8, 6)


def c59_brush(m, Q):
    """Spazzola di saggina per le croste."""
    box(m, Q, (0, 0, .045), (.17, .055, .026), '#A06C40', 0, bev=.009)
    for i in range(33):
        x, y = -.070+.014*(i % 11), -.017+.017*(i//11)
        rod(m, (x, y, .036), (x+Q.uniform(-.004, .004), y+Q.uniform(-.004, .004), .002), .0045, '#D2B878', n=4)


def c59_mush_basket(m, Q):
    """Cestello dei funghi appena colti."""
    merge(m, basket(Q, .125, .11))
    for i in range(13):
        a, q = 2.4*i, .085*((i+.3)/13)**.5
        turn(m, [(.010, -.02, .7), (.034, -.006, .8), (.037, .002, 1), (.026, .018, 1), (0, .026, 1)], Q.choice(('#A06A40', '#8E5638', '#E0B65E', '#D9C9A8')), (q*math.cos(a), q*math.sin(a), .098+.016*Q.random()), PLASTER, 11)


def c59_sand_box(R):
    """Cassetta di sabbia umida: carote, rape e barbabietole ripiantate fino al collo, col ciuffo fuori."""
    mb = MB()
    w, d, h = .92, .42, .34
    for s in (-1, 1):
        for j in range(2):
            box(mb, R, (0, s*(d/2), .085+.165*j), (w, .030, .155), ('#96603A', '#8A5434')[j], 0, bev=.008)
            box(mb, R, (s*(w/2-.01), 0, .085+.165*j), (.030, d-.02, .155), '#8A5434', 1, bev=.008)
        for y in (-1, 1):
            box(mb, R, (s*(w/2-.045), y*(d/2+.020), h/2), (.055, .024, h), '#6E4228', 2, bev=.006)
    with tint(mb, '#B09A78'):
        sheet(mb, lambda u, v: Vector((lerp(-w/2+.02, w/2-.02, u), lerp(-d/2+.02, d/2-.02, v), h-.055+.030*n3((u*4, v*3, 1), 1.6))), 22, 10, PLASTER, lambda u, v: .85+.3*n3((u*20, v*12, 2), 1.))
    for i in range(18):
        x, y = -w/2+.09+.092*(i % 9), -.095+.19*(i//9)+R.uniform(-.015, .015)
        k = (0, 0, 1, 2, 0, 1, 0, 2, 0)[(i+i//9*2) % 9]
        c, r = (('#D9742E', .022), ('#D9C6CE', .038), ('#8A2E46', .034))[k]
        turn(mb, [(r*.9, -.03, .7), (r, 0, 1), (r*.8, r*.6, 1), (0, r*.75, .9)], c, (x, y, h-.050), PLASTER, 11, wob=.08)
        for q in range(4):
            a = 1.57*q+R.uniform(-.4, .4)
            p = Vector((x, y, h-.04))
            tube(mb, [p, p+Vector((.025*math.cos(a), .025*math.sin(a), .05)), p+Vector((.06*math.cos(a), .05*math.sin(a), .085))], .004, .002, '#6E8A3E' if k < 2 else '#8A3E4A', 4, PLASTER, 2, caps=False)
            leaf(mb, R, p+Vector((.05*math.cos(a), .042*math.sin(a), .080)), .060, ('#5E8A3A', '#729C48', '#4E7830'))
    return mb


def p_c59_shawl(R):
    """Lo scialle di chi entra: qui dentro fa freddo anche d'estate. Due pioli, uno e' libero."""
    mb = MB()
    box(mb, R, (0, -.10, 0), (.62, .040, .11), C59_WOOD, 0, bev=.012)
    for x in (-.19, .19):
        tube(mb, [(x, -.11, 0), (x, -.18, .012), (x, -.215, .045)], .013, .011, '#A8743E', 8, W_PAINT[1], 3)
    with put(mb, -.19, -.175, .035):
        drape(mb, .40, .95, '#7E6A8E', folds=2, amp=.045, seed=2)
        for i in range(14):
            x = lerp(-.17, .17, i/13)
            tube(mb, [(x, -.06, -.94), (x+.004, -.062, -1.03)], .005, .003, '#D2B684', 4, PLASTER, 1, caps=False)
    return mb


def c59_nest(mb, R):
    """La tana bassa nella roccia di chi tiene lontani i topi: cuscino di muschio e paglia con l'impronta del corpo, una coperta, impronte di latte."""
    x, y = 2.12, 2.72
    n = 30
    with tint(mb, '#C9A860'):
        sheet(mb, lambda u, v: (lambda a, q: Vector((x+.30*q*math.cos(a), y-.04+.23*q*math.sin(a), .055+.075*math.sin(min(1, q)*2.6)**2+.012*n3((q*6*math.cos(a), q*6*math.sin(a), 1), 1.4))))(6.2832*u, 1.02*v), n, 8, PLASTER, lambda u, v: .72+.35*n3((u*40, v*6, 2), 1.)+.15*v, None, flip=True)
    for i in range(60):
        a, q = R.uniform(0, 6.28), R.uniform(.55, 1.12)
        p = Vector((x+.30*q*math.cos(a), y-.04+.23*q*math.sin(a), .11))
        t = a+1.57+R.uniform(-.5, .5)
        rod(mb, p, p+Vector((.09*math.cos(t), .07*math.sin(t), R.uniform(-.035, .02))), .0032, R.choice(('#D9BC74', '#C9A45A', '#E2CC8A')), n=3)


def c59_walls(rm, R, F, D, wx, ww, wz, wh):
    """Sasso a secco sui tre lati, assi rosse fino alla falda, montanti di cedro, porta e finestra."""
    X, Y = C59_X, C59_Y
    hs = 2.30
    m = rm.g['WallFront']
    x, y, rz, W = F['WallFront']
    old = globals()['view']
    with put(m, x, y, 0, rz):
        a, b = D-.68, D+.68
        c, d = wx-ww/2-.04, wx+ww/2+.04
        for p, q, z0, z1 in ((0, a, 0, 2.46), (b, c, 0, 2.46), (d, W, 0, 2.46), (c, d, 0, wz-.02), (c, d, wz+wh+.02, 2.46), (a, b, 2.20, 2.46)):
            with put(m, p, 0, z0):
                rubble_wall(m, R, q-p, z1-z0, C59_STONE, row=(.17, .31), wd=(.24, .60))
        globals()['view'] = wood_pane
        try:
            door_in(m, R, D, 1.12, 2.08, '#3E8E98', False, C59_WOOD)
            with put(m, 0, -.055, 0):
                lattice_window(m, R, wx, wz, ww, wh, C59_WOOD, (3, 2))
        finally:
            globals()['view'] = old
        box(m, R, (W/2, -.10, 2.37), (W, .16, .17), C59_WOOD, 0, bev=.025)
        t = X-C59_CX                                                                                 # l'occhio di scarico: archetto di pietra e buio dietro
        with tint(m, '#1E2428'):
            quad(m, [(t-.15, -.125, -.03), (t+.15, -.125, -.03), (t+.15, -.125, .19), (t-.15, -.125, .19)], PLASTER, .5)
        for i in range(7):
            an = math.pi*(i+.5)/7
            with put(m, t+.185*math.cos(an), -.115, .035+.185*math.sin(an), 0, 0, 90-math.degrees(an)):
                box(m, R, (0, 0, 0), (.095, .12, .085), R.choice(C59_STONE), 0, bev=.016)
    for g, f, sx in (('WallLeft', 1, -X), ('WallRight', -1, X)):
        m = rm.g[g]
        x, y, rz, W = F[g]
        with put(m, x, y, 0, rz):
            rubble_wall(m, R, W, hs, C59_STONE, row=(.18, .33), wd=(.26, .64))
            box(m, R, (W/2, -.07, hs+.04), (W, .20, .15), C59_WOOD, 0, bev=.024)
        gable_boards(m, R, sx, f, -Y, Y, lambda q: c59_z(q)+.03, C59_RED, hs+.08, 22, .05)
        for yy in (-Y+.10, -1.10, .75):                                                              # ritti che portano gli arcarecci
            zt = c59_z(yy)-.10
            box(m, R, (sx+f*.115, yy, zt/2), (.15, .17, zt), C59_WOOD, 2, bev=.022)
            if yy > -2:
                a = Vector((sx+f*.17, yy, zt-.78))
                curve_seg(m, R, a, a+Vector((f*.06, 0, .42)), a+Vector((f*.50, 0, .60)), (.085, .085), '#6E4228')


def c59_roof(rm, R):
    """La falda unica vista da sotto: due arcarecci tondi, puntoni curvi, assi traverse con le fughe scure."""
    X, Y = C59_X, C59_Y
    m = rm.g['Ceiling']
    with tint(m, '#2A1C18'):
        sheet(m, lambda u, v: Vector((lerp(-X-.1, X+.1, u), lerp(-Y-.1, Y+.1, v), c59_z(lerp(-Y, Y, v))+.045)), 4, 16, PLASTER, .5, None, flip=True)
    k = 25
    for j in range(k):
        y0, y1 = lerp(-Y-.04, Y+.04, j/k)+.005, lerp(-Y-.04, Y+.04, (j+1)/k)-.005
        x = -X-.05
        while x < X:
            L = R.uniform(1.3, 2.6)
            x1 = min(X+.05, x+L)
            x1 = X+.05 if X+.05-x1 < .5 else x1
            s = R.uniform(-.006, .006)
            V = [(x+.003, y0, c59_z(y0)+s), (x1-.003, y0, c59_z(y0)+s), (x1-.003, y1, c59_z(y1)+s), (x+.003, y1, c59_z(y1)+s)]
            u = R.uniform(0, .3)
            with tint(m, R.choice(('#8A6042', '#7C5438', '#966A48', '#845A3C'))):
                quad(m, V[::-1], R.choice(W_PAINT), R.uniform(.80, 1.), [(u, .9), (u+.65, .9), (u+.65, .1), (u, .1)])
            x = x1
    for i in range(8):
        x = lerp(-X+.12, X-.12, i/7)
        P = [(x+.012*math.sin(i*3+q), lerp(-Y+.02, Y-.10, q/6), c59_z(lerp(-Y+.02, Y-.10, q/6))-.070) for q in range(7)]
        tube(m, P, .066, .058, R.choice((C59_WOOD, '#7E4C30', '#96603C')), 10, W_PAINT[1], 3, .06)
    for y in (-1.10, .75):
        z = c59_z(y)-.235
        tube(m, [(lerp(-X+.02, X-.02, q/6), y+.02*math.sin(q*2.1), z+.012*math.sin(q*1.7)) for q in range(7)], .112, .104, '#96603C', 16, W_PAINT[1], 4, .05)


def cd_cold_larder(R):
    """La dispensa fredda: la roccia tiene il fresco, la vena riempie la vasca. Le porzioni sono ancora preparate per quanti erano prima."""
    rm = Room('cd_cold_larder')
    X, Y = C59_X, C59_Y
    b, wb = rm.g['Base'], rm.g['WallBack']
    B = rect_poly(-X, X, -Y, Y)
    F = wall_frames(-X, X, -Y, Y)
    room_box(rm, -X, X, -Y, Y, 3.9)
    y0 = C59_BY-.67                                                                                  # dove il velo del troppo pieno tocca il canaletto
    w = .265
    for f in (rect_poly(-X, C59_CX-w, -Y, Y), rect_poly(C59_CX+w, X, -Y, Y), rect_poly(C59_CX-w, C59_CX+w, y0+.02, Y)):
        under(b, f, '#4A4850', -.03)
        fl_slabs(b, R, f, .46, C59_FLOOR, .42, .016)
    rim(rm, R, B, None, '#7E7C86')
    D, wx = X-.90, X+1.20
    c59_walls(rm, R, F, D, wx, 1.0, 1.12, .88)
    c59_roof(rm, R)
    c59_rock_wall(wb, R)
    rm.box((-X, Y-.42, 0), (X, Y, 3.))
    hit = c59_vein(b, R)
    zw = c59_basin(b, R, hit)
    rm.box((C59_BX-1.08, C59_BY-.56, 0), (C59_BX+1.08, Y, 1.0))
    c59_channel(b, R, -Y+.02, y0)
    # la roccia continua nel pavimento, con muschio e felci
    for x, y, sx, sy, sz in ((-2.05, 2.14, .80, .50, .15), (-1.86, 1.76, .46, .34, .075), (-2.75, 2.10, .90, .62, .20), (.78, 2.12, .62, .46, .17), (.72, 1.72, .40, .30, .07), (1.75, 2.20, .60, .34, .12), (3.05, 2.20, .70, .62, .24), (2.62, 2.12, .44, .34, .10)):
        soft(b, (x, y, -.03), (sx, sy, sz), R.choice(C59_ROCK), 3.8, .16, 20, 9, S_PAINT[2])
    c59_mossy(b, R, [(-1.80, 1.98, .08), (-2.10, 1.95, .12), (.62, 1.98, .10), (.80, 1.90, .13), (-1.50, 1.62, .02), (.52, 1.56, .02), (2.90, 1.98, .18), (-2.95, 1.92, .16), (C59_CX-.30, y0+.05, .01), (C59_CX+.30, y0+.02, .01), (C59_CX-.24, -1.9, .01), (C59_CX+.25, -.6, .01)], 1.)
    P = []
    while len(P) < 34:
        x, z = R.uniform(-3.2, 3.2), R.uniform(.5, 3.4)
        if c59_rock(x, z)[0]-c59_rock(x, z+.07)[0] > .05 and all(abs(x-n[0]) > n[2]/2 or abs(z-n[1]) > n[3]/2 for n in C59_NICHE):
            p = c59_surf(x, z)
            P.append((p.x, p.y+.030, p.z+.02))
    c59_mossy(wb, R, P, .85)
    for x, z, s in ((C59_BX-.42, 1.72, .40), (C59_BX+.38, 1.86, .44), (C59_BX+.30, 2.55, .36), (C59_BX-.30, 2.72, .40), (-2.75, 2.10, .42), (2.45, 1.74, .40), (1.75, 1.95, .30), (.30, 1.05, .34), (-1.55, .98, .34)):
        p = c59_surf(x, z)
        c59_fern(wb, R, p.x, p.y+.03, p.z, s, 8, -1.57)
    for x, y in ((-1.72, 1.86), (.60, 1.84), (3.10, 1.90)):
        c59_fern(b, R, x, y, .06, .36, 8)
    # nella vasca: bidoni del latte nell'acqua, burro sulla tavoletta che galleggia; trote sulla lastra bagnata
    m = MB()
    for i, (x, y) in enumerate(((-1.38, 2.10), (-1.18, 1.92), (-1.16, 2.22))):
        if i == 1:
            prop(m, 'jug', 'c59_latte', c59_milk_can, x, y, zw-.10, 25)
        else:
            with put(m, x, y, zw-.11, 40*i):
                c59_milk_can(m, R)
    box(m, R, (.06, 2.16, zw+.012), (.46, .32, .034), '#B07C48', 0, Matrix.Rotation(.12, 4, 'Z'), .010)
    prop(m, 'dried', 'c59_burro', c59_butter, -.05, 2.13, zw+.029, 20)
    with put(m, .15, 2.19, zw+.029, -30):
        c59_butter(m, R)
    soft(m, (-.80, 1.65, .575), (.62, .30, .060), '#6E6A7C', 5, .05, 24, 8, S_PAINT[2])              # la lastra delle trote, a ponte sul bordo
    for i in range(9):
        leaf(m, R, Vector((-1.02+.055*i, 1.64+.05*(i % 2), .640)), .11, ('#5E8A3A', '#4E7830', '#729C48'))
    for i in range(3):
        with put(m, -1.00+.02*i, 1.735-.080*i, .655+.004*i, 4*i-4, 78), put(m, 0, 0, 0, 0, 0, -90):
            c59_trout(m, R, .36, False)
    prop(m, 'scoop', 'c59_mestolo', c59_ladle, .34, 1.68, .612, 200)
    rm.put(m, 0, 0, solid=False)
    # nicchie
    m = MB()
    for i, (r, h, c, l) in enumerate(((.115, .30, '#5E6A5A', 0), (.095, .24, '#8A6A4C', 1), (.105, .28, '#6E5A4A', 0))):
        c59_crock(m, -2.46+.27*i, 2.66+.02*(i % 2), .955, r, h, c, '#CFC2A6', '#A8432F', l)
    turn(m, [(0, 0, .6), (.10, 0, .7), (.19, .05, 1), (.20, .075, 1), (.185, .075, .9), (.10, .02, .7), (0, .018, .6)], '#A87444', (1.10, 2.56, .855), W_PAINT[1], 26)       # uova nel muschio
    for i in range(9):
        a, q = 2.4*i, .125*((i+.3)/9)**.5
        soft(m, (1.10+q*math.cos(a), 2.56+q*math.sin(a), .885+.012*(i < 3)), (.056, .046, .058), R.choice(('#E2D0B4', '#D2B08A', '#C99A74', '#E8DEC8')), 2, 0, 11, 8)
    c59_crock(m, 1.42, 2.62, .855, .085, .21, '#7A5444', '#D9C8A0')
    c59_crock(m, 1.63, 2.60, .855, .095, .26, '#5A6472', '#C9A45E', lid=True)
    stub(m, R, .84, 2.56, 1.995)
    stub(m, R, 1.00, 2.54, 1.995)
    c59_nest(m, R)
    rm.put(m, 0, 0, g='WallBack', solid=False)
    rm.light('omni', (.92, 2.36, 2.16), '#FFB45E', .45, 1.8)
    rm.light('omni', (2.12, 2.20, .52), '#FFB45E', .30, 1.4)
    m = MB()
    prop(m, 'bowl', 'c59_ciotolina', c59_cat_bowl, 2.28, 2.02, .012, 30)
    for i in range(6):                                                                               # impronte di latte che vanno verso i formaggi
        x, y = 2.20-.02*i+.055*(i % 2), 1.88-.125*i
        for dx, dy, s in ((0, 0, .030), (-.016, .020, .012), (-.005, .026, .012), (.007, .026, .012), (.017, .019, .012)):
            soft(m, (x+dx, y-dy, .003), (s, s, .003), '#D9D2C4', 2, 0, 7, 3)
    rm.put(m, 0, 0, solid=False)
    # arredi
    on_wall(rm, F, 'WallRight', p_c59_cheese_stair(R), Y-1.02, out=.12)
    on_wall(rm, F, 'WallRight', p_c59_rail_ladder(R), Y-.42, out=.12)
    on_wall(rm, F, 'WallRight', p_c59_barrel_cradle(R), Y+1.78, out=.14)
    on_wall(rm, F, 'WallLeft', p_c59_portion_counter(R), Y-1.42, out=.12)
    m = p_c59_mushroom_logs(R)
    x, y, rz, _ = F['WallLeft']
    rm.put(m, -X+.12, .98, 90, 0, 'Base', False)
    rm.box((-X, .04, 0), (-X+1.06, 1.92, 1.3))
    on_wall(rm, F, 'WallFront', p_c59_honey_bench(R), wx, out=.14)
    on_wall(rm, F, 'WallFront', p_c59_extractor(R), wx+1.16, out=.52)
    on_wall(rm, F, 'WallFront', p_c59_shawl(R), D-1.05, 1.62, .06, False)
    rm.put(c59_sand_box(R), 1.25, 2.14, 0)
    # la giostra e le due lanterne, appese agli arcarecci
    rm.put(p_c59_larder_wheel(R), .72, .75, 12, c59_z(.75)-.345, 'Ceiling', False)
    for x, yy, d, k in ((-1.62, -1.10, .10, 1.15), (2.02, .75, .34, 1.1)):
        z = c59_z(yy)-.335
        rm.put(p_ship_lantern(R, d, **RUSTL), x, yy, 20, z, 'Ceiling', False)
        rm.light('omni', (x, yy, z-d-.42), '#FFB45E', 1.7*k, 5.6)
    rm.cool = True
    rm.light('omni', (C59_BX, 1.55, 1.55), '#A8CCE0', 1.5, 3.6)
    rm.light('omni', (-X+1.0, 1.1, 1.75), '#B4CCD8', .7, 2.6)
    # cose sciolte
    m = MB()
    prop(m, 'tool', 'c59_spazzola', c59_brush, 2.94, -.38, .543, 70)
    prop(m, 'dried', 'c59_funghi', c59_mush_basket, -2.12, .62, .004, 10)
    prop(m, 'box', 'c59_forma', lambda o, Q: c59_wheel(o, 0, 0, 0, .140, .105, '#C9923E', False, 1), 2.88, -.38, .438, 0)
    rm.put(m, 0, 0, solid=False)
    m = MB()
    merge(m, basket(R, .25, .26))                                                                    # la gerla di chi porta le porzioni a casa
    prop(m, 'sack', 'c59_fagotto', lambda o, Q: c59_bundle(o, Q, 0, 0, 0, '#A8504A', 1.15), .02, 0, .17, 30)
    for i, c in enumerate(('#5E7E6A', '#C9A04E')):
        c59_bundle(m, R, -.10+.05*i, .13*(1-2*i), .12, c, .9, 60*i)
    rm.put(m, -2.92, -.20, 0)
    rm.put(p_stool(R, .19, .43, '#96623A'), 2.88, -.38, 15)                                            # la forma in lavoro, sullo sgabello con la spazzola
    rm.exits += [dict(to='outside', at=[X-D, 0, Y-.14])]
    rm.info.update(size=[2*X, 2*Y, 3.95], cam='corner', sky=2.2, spawn=[X-D, .05, Y-.62])
    rm.ampia = True
    return rm


ROOMS.update(cd_cold_larder=cd_cold_larder)
THEME_OF.update(cd_cold_larder='d42_inn')
FEW.update(cd_cold_larder=12)
