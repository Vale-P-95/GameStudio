# Interni delle Strette, seconda serie: la veleria sulla terrazza delle vele (tavola approvata narrows-veleria-interni).
# Navata rosa con volta a capriate curve, tavolo da cucito di cinque metri, vele appese, soppalco con le amache, argano e paiolo della pece.
O72_X, O72_Y, O72_H, O72_ZR, O72_XV = 3.60, 5.00, 3.20, 5.40, 3.72                                      # mezza larghezza, mezza lunghezza, imposta, colmo, mezza luce della volta
O72_LX, O72_LZ, O72_LY = 1.95, 2.35, -1.30                                                            # soppalco: bordo, piano, inizio
O72_ARCHES = (-4.86, -2.95, -1.30, .90, 2.90, 4.86)
O72_PINK, O72_PINK2 = '#DB9088', '#CF827E'
O72_WOOD, O72_DARK, O72_PLANK = '#80553A', '#654230', ('#94683F', '#885C3A', '#A07448', '#7E5538')
O72_CANVAS = ('#EADDC0', '#E2D2B0', '#F0E5CC', '#DCCBA6')
O72_TEAL, O72_CORAL, O72_SEAM = '#4A968E', '#D96F52', '#A8885C'
O72_STONE = ('#B4A89C', '#A2968E', '#C2B4A2', '#988E8A')


def o72_vz(x, k=0.):
    """Quota della volta sopra x; k = distanza verso il basso."""
    return O72_H+(O72_ZR-O72_H)*math.sqrt(max(0, 1-(x/O72_XV)**2))-k


def o72_vp(d, y, k=0.):
    """Punto della volta: d in gradi (0 a destra, 90 al colmo, 180 a sinistra), k verso dentro."""
    a = math.radians(d)
    return Vector(((O72_XV-k)*math.cos(a), y, O72_H+(O72_ZR-O72_H-k)*math.sin(a)))


def o72_curve(P, t):
    """Curva morbida che passa per i punti P, t da 0 a 1."""
    P = [Vector(p) for p in P]
    n = len(P)-1
    i = min(int(t*n), n-1)
    q = t*n-i
    a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(n, i+2)]
    return .5*(2*b+(c-a)*q+(2*a-5*b+4*c-d)*q*q+(3*b-a-3*c+d)*q**3)


@contextmanager
def o72_cloth(mb):
    o = getattr(mb, 'cls', None)
    mb.cls = CLOTH_
    try:
        yield
    finally:
        mb.cls = o


def o72_vault(rm, R):
    """Volta: tavolato curvo, sei capriate, arcarecci, saette, e il lucernario fra le capriate di sinistra."""
    N = 34
    D = 180/N
    for i in range(N):
        d = D*(i+.5)
        a, b = o72_vp(D*i, 0), o72_vp(D*(i+1), 0)
        c = (a+b)/2
        m = rm.g['Ceiling' if d < 90 else 'WallLeft']
        rot = Matrix.Rotation(-math.atan2(b.z-a.z, b.x-a.x), 4, 'Y')
        spans = [(-O72_Y-.2, O72_Y+.2)] if not 117 < d < 143 else [(-O72_Y-.2, -1.24), (2.84, O72_Y+.2)]
        for y0, y1 in spans:
            k = max(1, round((y1-y0)/3.4))
            for j in range(k):
                q0, q1 = lerp(y0, y1, j/k), lerp(y0, y1, (j+1)/k)
                e = .014*((i+j) % 2)
                box(m, R, (c.x*(1+e/4), (q0+q1)/2, c.z+e), ((b-a).length*1.09, q1-q0+.02, .036), R.choice(O72_PLANK), 1, rot, .007)
    for y in O72_ARCHES:
        P = [o72_vp(q, y, .13) for q in range(0, 181, 9)]
        for a, b in zip(P, P[1:]):
            m = rm.g['Ceiling' if a.x+b.x > 0 else 'WallLeft']
            v = (b-a)*.05
            seg(m, R, a-v, b+v, (.19, .25), O72_WOOD, .024)
        for q in range(18, 170, 24):                                                                 # cavicchi delle giunte
            p = o72_vp(q, y, .13)
            m = rm.g['Ceiling' if p.x > 0 else 'WallLeft']
            rod(m, (p.x, y-.115, p.z), (p.x, y+.115, p.z), .020, '#A87C50', n=8, reg=W_PAINT[1])
    for q in (24, 50, 76, 104, 130, 156):                                                             # arcarecci
        a, b = o72_vp(q, -O72_Y, .06), o72_vp(q, O72_Y, .06)
        m = rm.g['Ceiling' if q < 90 else 'WallLeft']
        pole(m, R, a, b, .058, O72_DARK, .08, .058)
        for y0, y1 in zip(O72_ARCHES, O72_ARCHES[1:]):
            if q in (50, 76, 104, 130) and not (q > 90 and -1.4 < y0 < 2.8):
                for y, s in ((y0, 1), (y1, -1)):
                    p, r = o72_vp(q+(9 if q < 90 else -9), y, .15), o72_vp(q, y+s*.62, .08)
                    curve_seg(m, R, p, (p+r)/2+Vector((0, 0, -.06)), r, (.075, .085), O72_WOOD, 4)
    pole(rm.g['Ceiling'], R, (0, -O72_Y, O72_ZR-.13), (0, O72_Y, O72_ZR-.13), .10, O72_WOOD, .06, .10)
    m = rm.g['WallLeft']                                                                              # lucernario: vetri a losanga di legno, il cielo dietro
    d0, d1 = 116.5, 143.5
    a, b = o72_vp(d0, 0, -.05), o72_vp(d1, 0, -.05)
    t = (a-b).normalized()
    o = Vector((t.z, 0, -t.x))
    o = o if o.x < 0 else -o
    x = o.cross(t)                                                                                    # x della finestra lungo il muro
    c = (a+b)/2+Vector((0, .80, 0))
    h = (a-b).length
    W = Matrix(((x.x, o.x, t.x, c.x-t.x*h/2), (x.y, o.y, t.y, c.y), (x.z, o.z, t.z, c.z-t.z*h/2), (0, 0, 0, 1)))
    s_ = getattr(m, 'sky', False)
    m.sky = True
    M0 = m.M.copy()
    m.M = M0 @ W @ Matrix.Translation((0, .10, 0))
    mix = lambda p, q, k: tuple(lerp(u, v, max(0., min(1., k))) for u, v in zip(hx(p) if isinstance(p, str) else p, hx(q)))
    nx, ny = 60, 24
    with glow(m, '#FFFFFF'):
        m.t = None
        m.add([(-2.3+4.6*i/nx, 0, -.1+(h+.2)*j/ny) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],
              [uv(PLASTER, .4, .4)]*((nx+1)*(ny+1)), [mix(mix('#D6ECEC', '#6FB4DC', j/ny*1.2), '#FFF9EC', (n3((i*.075, j*.17, 3), 1.)+.5*n3((i*.2, j*.4, 7), 1.)-.02)*2.6) for j in range(ny+1) for i in range(nx+1)], smooth=False)
    m.sky = s_
    for i in range(15):
        u = lerp(-2.1, 2.1, i/14)
        box(m, R, (u, -.02, h/2), (.05 if i % 7 else .09, .07, h+.10), O72_WOOD, 2, bev=.008)
    for z in (0, h/2, h):
        box(m, R, (0, -.03, z), (4.25, .09, .07), O72_WOOD, 0, bev=.010)
    m.M = M0
    WINDOWS.append((W.copy(), 3.9, h))


def o72_skin(m, R, w, holes, col):
    """Intonaco di una parete attorno ai vani; holes = (t, larghezza, z0, z1)."""
    X = [0]
    P = []
    for t, a, z0, z1 in sorted(holes):
        P += [(X[-1], t-a/2, 0, O72_H), (t-a/2, t+a/2, 0, z0), (t-a/2, t+a/2, z1, O72_H)]
        X.append(t+a/2)
    P.append((X[-1], w, 0, O72_H))
    for a, b, z0, z1 in P:
        if b-a > .04 and z1-z0 > .03:
            with put(m, a, 0, 0), tint(m, col):
                plaster_wall(m, R, b-a, z1-z0, z0, foot=.86 if z0 < .2 else 1., st=.20)


def o72_gable(m, R, col):
    """Timpano curvo di una testata, nelle coordinate della parete."""
    w = 2*O72_X
    with tint(m, col):
        sheet(m, lambda u, v: Vector((w*u, -.02*n3((u*9, v*4, 2), 1.), O72_H-.03+v*(o72_vz(w*(u-.5))-O72_H+.03))), 44, 12, PLASTER, 1., lambda u, v: (tri_wave(u*w/4), tri_wave((O72_H+v*2)/2.4)))


def o72_shutter(mb, R, x, z, w, h, s, open_=26, top=.0):
    """Scuro di tavole verde acqua aperto verso la stanza; s = lato del cardine, top = arrotondamento in cima."""
    with put(mb, x, -.12, z, -s*open_):
        for i in range(4):
            u = (i+.5)/4
            e = top*(u if s > 0 else 1-u)**2
            box(mb, R, (s*w*u, 0, h/2-e/2), (w/4-.006, .034, h-e), R.choice((O72_TEAL, '#428A84', '#559F96')), 2, bev=.007)
        for q in (.17, .80):
            box(mb, R, (s*w*.5, -.026, h*q), (w*.96, .022, .075), '#3E7E78', 0, bev=.006)
            box(mb, R, (s*w*.24, -.042, h*q), (w*.52, .010, .030), IRONC, 0, bev=.003)
            soft(mb, (s*w*.50, -.050, h*q-.012), (.026, .016, .026), IRONC, 2, 0, 7, 5)


def o72_round(m, R, t, z, r):
    """La finestra a timone: anello verde acqua, otto razze, cerchio interno, davanzale e scuri."""
    with put(m, t, 0, z):
        sea_disc(m, r, -.045, .62)
        n = 28
        for i in range(n):
            a = 2*math.pi*(i+.5)/n
            for q, c, wd, dp in ((1.03, O72_TEAL, .10, .13), (1.17, O72_WOOD, .15, .17)):
                with put(m, r*q*math.cos(a), -.05, r*q*math.sin(a), 0, 0, -math.degrees(a)):
                    box(m, R, (0, -.02, 0), (wd, dp, 2*math.pi*r*(q+.06)/n+.004), c, 2, bev=.012)
        for i in range(8):
            a = math.pi*i/4
            seg(m, R, (r*.42*math.cos(a), -.08, r*.42*math.sin(a)), (r*math.cos(a), -.08, r*math.sin(a)), (.055, .040), O72_TEAL, .008)
        for i in range(24):
            a = 2*math.pi*(i+.5)/24
            with put(m, r*.42*math.cos(a), -.08, r*.42*math.sin(a), 0, 0, -math.degrees(a)):
                box(m, R, (0, 0, 0), (.045, .060, 2*math.pi*r*.45/24+.004), O72_TEAL, 2, bev=.007)
        box(m, R, (0, -.16, -r*1.27), (r*1.7, .28, .07), O72_WOOD, 0, bev=.02)
        for s in (-1, 1):
            o72_shutter(m, R, s*r*1.27, -r*.92, .46, r*1.84, s, 18, .34)


def o72_sea_door(rm, R, F, t, w, z0, z1):
    """Il vano sul mare: stipiti grossi, scuri spalancati, davanzale consumato, bozzello e scala di corda che scende alle barche."""
    x, y, rz, W = F['WallRight']
    m = rm.g['WallRight']
    with put(m, x, y, 0, rz):
        with put(m, t, .10, z0):
            sea_panorama(m, R, w, z1-z0, 9)
        for s in (-1, 1):
            box(m, R, (t+s*(w/2+.06), -.03, (z0+z1)/2), (.15, .34, z1-z0+.10), O72_WOOD, 2, bev=.025)
            o72_shutter(m, R, t+s*(w/2+.10), z0+.03, .50, z1-z0-.08, s, 14)
        box(m, R, (t, -.04, z1+.07), (w+.44, .36, .17), O72_WOOD, 0, bev=.03)
        box(m, R, (t, -.10, z0-.045), (w+.34, .50, .10), '#94683F', 0, bev=.03)
        for i in range(4):                                                                           # mensole del davanzale
            box(m, R, (t+lerp(-w/2+.1, w/2-.1, i/3), -.10, z0-.16), (.09, .22, .14), O72_DARK, 2, bev=.016)
        xl = t+.34
        for s in (-1, 1):                                                                            # anelli nell'architrave e nodi
            ring_rod(m, (xl+s*.17, -.17, z1-.05), .036, .010, IRONC, 14, 'y')
            Q = [(xl+s*.17, -.17, z1-.09), (xl+s*.172, -.20, z1-.60), (xl+s*.165, -.27, z0+.42), (xl+s*.17, -.36, z0+.07), (xl+s*.175, -.375, z0-.02), (xl+s*.18, -.375, .20), (xl+s*.19, -.42, .035), (xl+s*.20, -.62, .025)]
            tube(m, Q, .019, col=ROPE, n=8, reg=PLASTER, k=5)
            lash(m, (xl+s*.17, -.17, z1-.13), .028, (0, 0, 1), 4, .010)
        for i in range(8):
            z = z1-.27-.215*i
            yy = -.18-.19*min(1, max(0, (z1-.3-z)/(z1-.3-z0)))**1.6
            rod(m, (xl-.24, yy, z), (xl+.24, yy, z), .022, '#A87C50', n=10, reg=W_PAINT[1])
            for s in (-1, 1):
                lash(m, (xl+s*.17, yy, z), .030, (1, 0, 0), 3, .009)
        merge(m, p_block_tackle(R, .16), t-.46, -.20, z1-.02)


def o72_sail_seams(mb, f, V, n=40, t=.0055, col=O72_SEAM, off=.012):
    """Cuciture dei ferzi lungo u, sulle due facce."""
    for v in V:
        P = [f(i/n, v) for i in range(n+1)]
        for s in (-1, 1):
            Q = []
            for i, p in enumerate(P):
                e = .01
                u = min(i/n, 1-e)
                w = min(v, 1-e)
                N = (f(u+e, w)-f(u, w)).cross(f(u, w+e)-f(u, w)).normalized()
                Q.append(p+N*s*off)
            tube(mb, Q, t, col=col, n=4, reg=PLASTER, k=1)


def p_o72_high_sail(R, C_, sag, cols, nu=40):
    """Vela tesa in alto per i quattro angoli ad asciugare: ferzi cuciti, ralinga di corda, anelli e cime fino alle capriate."""
    mb = MB()
    A, B, C2, D = (Vector(c) for c in C_)

    def f(u, v):
        p = A.lerp(B, u).lerp(D.lerp(C2, u), v)
        su, sv = math.sin(math.pi*u), math.sin(math.pi*v)
        m = (A+B+C2+D)/4
        k = .10*max(su*(1-sv), sv*(1-su))
        q = Vector((lerp(p.x, m.x, k), lerp(p.y, m.y, k), p.z))
        q.z -= sag*(.52*su+.48*sv)+.022*math.sin(u*15+v*4)*su*sv+.016*math.sin(v*23+u*6)*su*sv
        return q
    n = len(cols)
    with o72_cloth(mb):
        for i, c in enumerate(cols):
            with tint(mb, c):
                both_sheet(mb, lambda u, v, i=i: f(u, min(.9999, (i+v)/n)), nu, max(4, round(28/n)), .004)
    o72_sail_seams(mb, f, [i/n for i in range(1, n)], nu)
    for e in (lambda s: f(s, 0), lambda s: f(s, 1), lambda s: f(0, s), lambda s: f(1, s)):
        tube(mb, [e(i/26) for i in range(27)], .013, col=ROPE, n=6, reg=PLASTER, k=1)
    for p in (A, B, C2, D):
        ring_rod(mb, tuple(p), .040, .011, BRASS, 16, 'x')
        y = min(O72_ARCHES, key=lambda q: abs(q-p.y))
        t = Vector((p.x*1.02, y, o72_vz(p.x*1.02, .25)))
        if (t-p).length > .12:
            tube(mb, [p, p.lerp(t, .5), t], .011, col=ROPE, n=6, reg=PLASTER, k=1)
        lash(mb, tuple(p+Vector((0, 0, .06))), .022, (0, 0, 1), 4, .008)
    return mb


O72_PATH = ((-1.66, .02), (-1.46, .045), (-1.24, .05), (-1.05, .14), (-.975, .42), (-.95, .68), (-.86, .815), (-.55, .812), (-.10, .812), (.20, .83), (.62, 1.00), (1.08, 1.44), (1.44, 1.98), (1.66, 2.42))


def o72_big(u, v):
    """La vela in lavorazione: dal pavimento sale sul tavolo e poi al pennone; u lungo il telo, v di traverso."""
    p = o72_curve([(x, 0, z) for x, z in O72_PATH], min(.9999, u))
    k = len(O72_PATH)-1
    s = u*k
    fl = max(0, min(1, (5.2-s)/3.2))                                                                 # quanto e' a terra o cadente
    up = max(0, min(1, (s-9)/4))
    y0, y1 = lerp(lerp(.22, -.18, fl), .55, up), lerp(lerp(2.36, 1.55, fl), 2.75, up)
    y = lerp(y0, y1, v)+.05*math.sin(s*1.3+v*5)*fl
    w = (.030+.050*fl)*abs(math.sin(v*(10+3*math.sin(s*.4))+.5*s))*(1-up)
    x = p.x-(.07*fl*math.sin(v*17+s*.5) if s < 5.6 else 0)-.10*up*math.sin(math.pi*v)*(1-(s-9)/4.)
    z = p.z+(w if s < 3.4 or s > 6 else .3*w)-.16*math.sin(math.pi*v)*max(0, math.sin(math.pi*min(1, max(0, (s-9.2)/3.8))))
    if s > 6 and up < .2:
        z += .012*max(0, math.sin(v*31+s*2.1))
    return Vector((x, y, z))


def p_o72_big_sail(R):
    """La grande vela sul tavolo: sette ferzi, bordo di corallo, ralinga, pennone appeso a due paranchi, toppa a forma di pesce."""
    mb = MB()
    cols = (O72_CORAL, O72_CANVAS[0], O72_CANVAS[1], O72_CANVAS[2], O72_CANVAS[0], O72_CANVAS[3], O72_TEAL)
    B = (0, .06, .24, .42, .60, .78, .95, 1.)
    with o72_cloth(mb):
        for i, c in enumerate(cols):
            with tint(mb, c):
                both_sheet(mb, lambda u, v, i=i: o72_big(u, lerp(B[i], B[i+1], v)*.9999), 84, 2 if i in (0, 6) else 7, .004)
    o72_sail_seams(mb, o72_big, B[1:-1], 60, .005)
    for v in (0, 1):
        tube(mb, [o72_big(i/70, v) for i in range(71)], .014, col=ROPE, n=6, reg=PLASTER, k=1)
    tube(mb, [o72_big(0, i/30) for i in range(31)], .014, col=ROPE, n=6, reg=PLASTER, k=1)
    a, b = Vector((1.70, .36, 2.47)), Vector((1.70, 2.94, 2.47))
    pole(mb, R, a, b, .042, '#94683F', .06, .034)
    for i in range(13):                                                                              # matafioni: ogni occhiello legato al pennone
        p = o72_big(.985, (i+.5)/13)
        ring_rod(mb, (p.x+.006, p.y, p.z-.02), .020, .006, BRASS, 12, 'x')
        lash(mb, (1.70, p.y, 2.47), .050, (0, 1, 0), 2, .007)
    M = lambda q, r, e=.016: (lambda p: (p.x, p.y, p.z+e))(o72_big(lerp(.50, .665, q), lerp(.30, .66, r)))      # toppa: un pesce di tela corallo
    n = 26
    top = lambda t: .5+.36*math.sin(math.pi*min(1, t/.74))**.8*(1 if t < .74 else 0)+(0 if t < .74 else .40*(t-.74)/.26)+(.05 if .70 < t < .78 else 0)
    with o72_cloth(mb), tint(mb, O72_CORAL):
        V = [M(i/n, 1-top(i/n), .024) for i in range(n+1)]+[M(i/n, top(i/n), .024) for i in range(n+1)]
        F_ = [(i, i+1, n+2+i, n+1+i) for i in range(n)]
        c = Vector(V[1])-Vector(V[0])
        nz = c.cross(Vector(V[n+1])-Vector(V[0])).z
        both(mb, V, F_, [uv(PLASTER, .3, .4)]*len(V), [1.]*len(V))
    for i in range(0, n+1):                                                                          # punti larghi tutt'attorno, gli ultimi mancano
        for s, r in ((1, top(i/n)), (-1, 1-top(i/n))):
            if s < 0 and i > 17:
                continue
            p, q = M(i/n, r-s*.05, .030), M(i/n+.012, r+s*.05, .030)
            rod(mb, p, q, .0042, '#F2E8D0', n=5)
    p = Vector(M(.16, .60, .030))
    soft(mb, tuple(p), (.026, .026, .012), '#F6EFDC', 2, 0, 9, 6)
    p = Vector(M(18/n, .16, .034))                                                                    # l'ago e' ancora infilato, col filo
    rod(mb, p, p+Vector((.02, -.10, .035)), .0045, STEEL, .002, 7)
    tube(mb, [p, p+Vector((.06, .05, .012)), p+Vector((.02, -.16, .008)), p+Vector((.10, -.22, .010))], .0035, col='#F2E8D0', n=5, reg=PLASTER, k=4)
    return mb


def p_o72_table(R, L=5.2, w=1.04, h=.80):
    """Il tavolo da cucito: tre assi lunghe quanto una randa, cavalletti con la catena, ripiano basso per scampoli e ceste."""
    mb = MB()
    for i in range(3):
        for j, (a, b) in enumerate(((0, .58), (.58, 1)) if i % 2 else ((0, .40), (.40, 1))):
            box(mb, R, (w*(i+.5)/3-w/2, lerp(-L/2, L/2, (a+b)/2), h-.035), (w/3-.007, L*(b-a)-.008, .07), O72_PLANK[(i*2+j) % 4], 1, bev=.014)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.09), 0, h-.115), (.06, L-.3, .11), O72_WOOD, 1, bev=.012)
    ys = [lerp(-L/2+.42, L/2-.42, i/4) for i in range(5)]
    for y in ys:
        for s in (-1, 1):
            curve_seg(mb, R, (s*(w/2-.06), y, 0), (s*(w/2-.15), y, .36), (s*(w/2-.12), y, h-.07), (.095, .105), O72_WOOD, 5)
        box(mb, R, (0, y, .215), (w-.18, .075, .09), O72_DARK, 0, bev=.014)
        box(mb, R, (0, y, h-.12), (w-.10, .085, .10), O72_DARK, 0, bev=.014)
    for i in range(3):
        box(mb, R, (-.24+.24*i, 0, .275), (.225, L-.6, .032), O72_PLANK[i+1], 1, bev=.008)
    for y in (-1.95, -.95, 1.4):                                                                     # sotto: scampoli arrotolati e ceste
        for k in range(5):
            o72_roll(mb, R, (-.30+.13*(k % 4), y-.34, .34+.12*(k//4)), (-.30+.13*(k % 4)+R.uniform(-.02, .02), y+.34, .34+.12*(k//4)), R.uniform(.045, .062), R.choice(O72_CANVAS+(O72_TEAL, O72_CORAL)), False)
    reed_basket(mb, R, 'bowl', .02, -1.45, .29, 1.7)
    reed_basket(mb, R, 'hive', .05, .15, .29, 1.3)
    for i in range(7):
        a = .9*i
        soft(mb, (.02+.13*math.cos(a), -1.45+.13*math.sin(a), .40), (.12, .12, .11), R.choice(('#D8B47A', O72_CORAL, '#EADDC0', O72_TEAL)), 2, .05, 12, 8)
    for i in range(27):                                                                               # la misura intagliata sul bordo: una tacca ogni venti centimetri
        box(mb, R, (-w/2-.001, -L/2+.1+.19*i, h-.02), (.010, .010, .045 if i % 5 else .07), O72_DARK, 2, bev=.001)
    return mb


def o72_roll(mb, R, p, q, r, col, ends=True):
    """Rotolo di tela: corpo appena mosso, giri a spirale in testa, due legature."""
    p, q = Vector(p), Vector(q)
    v = q-p
    L = v.length
    o = mb.M.copy()
    mb.M = o @ Matrix.Translation(p) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    with o72_cloth(mb):
        turn(mb, [(0, .004, .7), (r*.94, 0, .75), (r, .012, .9), (r*1.02, L*.3, 1), (r*.99, L*.62, 1), (r, L-.012, 1), (r*.94, L, 1), (0, L-.006, .85)], col, reg=PLASTER, n=16, wob=.025)
        with tint(mb, tuple_hex(col, .90)):                                                          # lembo libero del telo
            sheet(mb, lambda u, w: Vector(((r+.006)*math.cos(.5*w), (r+.006)*math.sin(.5*w)-.010*w, lerp(.01, L-.01, u))), 4, 4, PLASTER, 1., lambda u, w: (.3+.2*u, .3+.1*w), flip=True)
        if ends:
            for z in ((L+.001,) if abs(v.z) > .5*L else (L+.001, -.001)):
                P = [((r*.94*(1-i/30))*math.cos(.75*i), (r*.94*(1-i/30))*math.sin(.75*i), z) for i in range(30)]
                tube(mb, P, .0045, col=tuple_hex(col, .66), n=3, reg=PLASTER, k=1)
    for k in (.22, .76):
        turn(mb, [(r*1.0, L*k-.014, .7), (r*1.03+.012, L*k-.006, 1), (r*1.03+.012, L*k+.006, 1), (r*1.0, L*k+.014, .7)], ROPE, reg=PLASTER, n=16)
    mb.M = o


def p_o72_coil(R, r, k, col=ROPE, t=.022):
    """Cima da scotta adugliata in tondo, un solo capo che gira e sale."""
    mb = MB()
    for j in range(3):
        n = 14*k
        q = r-j*t*1.85
        tube(mb, [((q+t*.15*math.sin(i*1.7+j))*math.cos(6.2832*i/14+j), (q+t*.15*math.sin(i*1.7+j))*math.sin(6.2832*i/14+j), t+t*1.8*i/14) for i in range(n+1)], t, col=tuple_hex(col, 1-.07*j), n=6, reg=PLASTER, k=1)
    tube(mb, [(r, 0, t), (r+t*3, t*3, t), (r+t*8, -t, t), (r+t*13, t*2, t)], t, col=col, n=6, reg=PLASTER, k=4)
    return mb


def p_o72_rack(R, L=3.3, d=.72):
    """Lo scaffale dei rotoli: sotto i teli pesanti in piedi, in mezzo quelli stesi, dietro i leggeri; una sbarra li trattiene."""
    mb = MB()
    H = 1.98
    xs = [lerp(-L/2+.06, L/2-.06, i/3) for i in range(4)]
    for x in xs:
        box(mb, R, (x, -d+.06, .66), (.10, .10, 1.32), O72_WOOD, 2, bev=.018)
        box(mb, R, (x, -.07, H/2), (.10, .10, H), O72_WOOD, 2, bev=.018)
        for z in (.12, 1.16):
            box(mb, R, (x, -d/2, z), (.08, d, .10), O72_DARK, 1, bev=.014)
        seg(mb, R, (x, -d+.10, 1.28), (x, -.08, 1.72), (.06, .06), O72_WOOD, .010)
    for z in (.18, 1.22):
        for i in range(4):
            box(mb, R, (0, -d*(i+.5)/4, z), (L, d/4-.010, .035), O72_PLANK[i], 0, bev=.008)
    rod(mb, (-L/2-.06, -d+.02, .72), (L/2+.06, -d+.02, .72), .028, '#A07448', n=10, reg=W_PAINT[1])
    rod(mb, (-L/2-.06, -.10, H-.10), (L/2+.06, -.10, H-.10), .026, '#A07448', n=10, reg=W_PAINT[1])
    for x in xs:
        lash(mb, (x, -d+.015, .72), .050, (1, 0, 0), 3, .009)
    x = -L/2+.20
    i = 0
    while x < L/2-.14:                                                                               # in piedi, appoggiati al fondo
        r = R.uniform(.060, .088)
        o72_roll(mb, R, (x+R.uniform(-.02, .02), -d+.18+R.uniform(-.01, .02), .20), (x+R.uniform(-.05, .07), -.17-.05*(i % 2), R.uniform(.98, 1.09)), r, (O72_CANVAS+(O72_CANVAS[0], '#8FBDB4', O72_CANVAS[2], O72_TEAL))[(i*3) % 8] if i != 9 else O72_CORAL)
        x += r*2+.030
        i += 1
    for z, y, rr in ((1.33, -.60, .092), (1.33, -.41, .088), (1.485, -.505, .080)):                     # stesi di piatto
        for a, b in ((-L/2+.03, -.30), (-.20, L/2-.14)):
            o72_roll(mb, R, (a+R.uniform(0, .07), y, z), (b+R.uniform(-.05, .05), y+R.uniform(-.01, .01), z), rr, R.choice(O72_CANVAS+(O72_TEAL,)))
    x = -L/2+.18
    i = 0
    while x < L/2-.12:                                                                               # dietro, i teli leggeri
        r = R.uniform(.044, .062)
        o72_roll(mb, R, (x, -.24, 1.25), (x+R.uniform(-.06, .06), -.165, R.uniform(1.95, 2.18)), r, (O72_CANVAS+('#9CC4BA', '#E7A48E'))[(i*5) % 6])
        x += r*2+.055
        i += 1
    return mb


def p_o72_winch(R):
    """L'argano delle vele: zoccolo di pietra, cavalletti di quercia, tamburo con la cima avvolta, corona dentata con l'arpione, ruota a pioli."""
    mb = MB()
    for i in range(4):
        for j in range(2):
            stone_box(mb, R, (lerp(-.60, .60, i/3), -.21-.40*j, .17), (.395, .395, .34), R.choice(O72_STONE), .04)
    y, z = -.42, .97
    for s in (-1, 1):
        x = s*.40
        for q in (-1, 1):
            curve_seg(mb, R, (x, y+q*.33, .34), (x, y+q*.24, .70), (x, y+q*.03, z+.02), (.105, .115), O72_WOOD, 5)
        box(mb, R, (x, y, .385), (.12, .80, .10), O72_DARK, 1, bev=.018)
        turn_y = turn_y_at
        with put(mb, x, y, z, 90):
            turn_y(mb, (0, .07, 0), .105, .14, IRONC)
        soft(mb, (x, y, z+.06), (.15, .19, .11), O72_WOOD, 3, 0, 14, 9, W_PAINT[1])
    box(mb, R, (0, y+.24, .50), (.80, .07, .10), O72_DARK, 0, bev=.014)
    box(mb, R, (0, y-.24, .50), (.80, .07, .10), O72_DARK, 0, bev=.014)
    rod(mb, (-.80, y, z), (.60, y, z), .034, IRONC, n=14)
    rod(mb, (-.31, y, z), (.31, y, z), .150, '#94683F', n=26, reg=W_PAINT[1])
    for s in (-1, 1):
        rod(mb, (s*.31, y, z), (s*.345, y, z), .265, O72_WOOD, n=30, reg=W_PAINT[1])
        ring_rod(mb, (s*.328, y, z), .265, .014, IRONC, 30, 'x')
    for r, n0, e in ((.168, 17, 0), (.198, 13, .02)):                                                  # due mani di cima sul tamburo
        P = [(-.285+e+(.57-2*e)*i/(16*n0), y+r*math.cos(6.2832*i/16), z+r*math.sin(6.2832*i/16)) for i in range(16*n0+1)]
        tube(mb, P, .0175, col='#D8B270', n=6, reg=PLASTER, k=1)
    with put(mb, .50, y, z, 90):
        gear(mb, (0, 0, 0), .31, '#6E6660', 30, .055, 'y')
        for i in range(6):
            a = 1.0472*i
            seg(mb, R, (.05*math.cos(a), 0, .05*math.sin(a)), (.27*math.cos(a), 0, .27*math.sin(a)), (.030, .035), '#6E6660', .005)
    seg(mb, R, (.50, y-.34, .58), (.50, y-.25, .80), (.030, .045), IRONC, .006)                         # arpione che tiene il carico
    soft(mb, (.50, y-.345, .545), (.07, .07, .07), BRASS, 2, 0, 12, 8)
    with put(mb, -.70, y, z):                                                                          # ruota a pioli per due mani
        r = .46
        n = 20
        for i in range(n):
            a = 2*math.pi*(i+.5)/n
            with put(mb, 0, r*math.cos(a), r*math.sin(a), 0, math.degrees(a), 0):
                box(mb, R, (0, 0, 0), (.055, .075, 2*math.pi*r/n+.012), O72_WOOD, 2, bev=.012)
        for i in range(8):
            a = math.pi*i/4+.2
            rod(mb, (0, .05*math.cos(a), .05*math.sin(a)), (0, r*math.cos(a), r*math.sin(a)), .023, '#A07448', .019, 9, W_PAINT[1])
            rod(mb, (0, (r+.02)*math.cos(a), (r+.02)*math.sin(a)), (0, (r+.17)*math.cos(a), (r+.17)*math.sin(a)), .021, '#A07448', .026, 9, W_PAINT[1])
        with put(mb, .045, 0, 0, 90):
            turn_y_at(mb, (0, .045, 0), .085, .09, IRONC)
    return mb


def p_o72_pitch(R):
    """Il fuoco della pece: focolare di pietra alzato, paiolo sul treppiede, cappa di rame con la canna al tetto, matasse incerate che sgocciolano sul vassoio."""
    mb = MB()
    for i in range(4):
        for j in range(4):
            stone_box(mb, R, (lerp(-.42, .42, i/3), lerp(-.13, -.83, j/3), .10), (.272, .226, .20+R.uniform(-.01, .01)), R.choice(O72_STONE), .03)
    with put(mb, 0, -.50, .20):
        for a in (.5, 2.6, 4.7):
            c, q = math.cos(a), math.sin(a)
            curve_seg(mb, R, (.19*c, .19*q, .36), (.30*c, .30*q, .32), (.33*c, .33*q, 0), (.034, .034), '#4E4A48', 4)
        ring_rod(mb, (0, 0, .35), .215, .015, '#4E4A48', 24)
        with put(mb, 0, 0, .012):
            embers(mb, R, .44, .44, 16, .075, .8)
        with put(mb, 0, 0, .06):
            flame(mb, R, .24, .26, 3)
        for i in range(3):
            a = 2.1*i+.3
            rod(mb, (.30*math.cos(a), .30*math.sin(a), .035), (.05*math.cos(a), .05*math.sin(a), .075), .032, '#6E4A34', .028, 9, W_PAINT[1])
        turn(mb, [(0, .33, .5), (.18, .345, .7), (.265, .45, .9), (.275, .57, 1), (.235, .69, 1), (.255, .715, 1), (.262, .74, 1), (.235, .735, .8), (.225, .65, .4), (0, .65, .4)], '#4E5048', n=32)
        turn(mb, [(.228, .682, 1), (.11, .688, 1), (0, .685, 1)], '#7A4422', n=26)
        for x, y in ((.05, .06), (-.09, .02), (.02, -.10), (.11, -.04)):
            soft(mb, (x, y, .678), (.055, .055, .022), '#9A5A2E', 2, 0, 10, 6)
    for i in range(6):                                                                                 # parafuoco di pietra al muro
        for j in range(5):
            stone_box(mb, R, (lerp(-.46, .46, i/5)+(.05 if j % 2 else -.02), -.055, .30+.205*j), (.182, .10, .198), R.choice(O72_STONE), .025)
    zc, y = 1.74, -.46
    n = 32
    P = [(.60, zc, .8), (.61, zc+.05, 1), (.58, zc+.07, 1), (.44, zc+.26, 1), (.24, zc+.46, 1), (.125, zc+.62, 1), (.105, zc+.70, 1)]
    turn(mb, P, COPPER, (0, y, 0), PLASTER, n, sm=1)
    turn(mb, [(r-.012, z, .5) for r, z, _ in P][::-1], '#6E4A3A', (0, y, 0), PLASTER, n)
    ring_rod(mb, (0, y, zc+.03), .612, .016, BRASS, 40)
    for i in range(16):
        a = 6.2832*i/16
        soft(mb, (.605*math.cos(a), y+.605*math.sin(a), zc+.045), (.026, .026, .026), BRASS, 2, 0, 7, 5)
    rod(mb, (0, y, zc+.66), (0, y, o72_vz(O72_X+y)+.12), .100, '#8E5E44', n=22)
    for z in (zc+.72, 3.05, 3.75):
        ring_rod(mb, (0, y, z), .104, .012, BRASS, 24)
    for s in (-1, 1):                                                                                  # staffe che reggono la cappa al muro
        curve_seg(mb, R, (s*.40, 0, zc-.02), (s*.40, y*.3, zc+.42), (s*.30, y+.10, zc+.36), (.030, .030), IRONC, 5)
    rod(mb, (-.66, -.10, 1.52), (-.66, -.86, 1.52), .016, '#A07448', n=8, reg=W_PAINT[1])                # asta delle matasse incerate
    for i in range(4):
        with put(mb, -.66, -.24-.17*i, 1.52, 90):
            c = ('#C98E3E', '#D8A654', '#A86A34', O72_CORAL)[i]
            for k in range(3):
                tube(mb, [((.055+.007*k)*math.sin(t), .012*(k-1), -.25+.255*math.cos(t)) for t in (6.2832*j/12 for j in range(13))], .010, col=c, n=6, reg=PLASTER, k=2)
            lash(mb, (0, 0, -.27), .036, (0, 0, 1), 3, .008, tuple_hex(c, .8))
    curve_seg(mb, R, (-.66, 0, 1.25), (-.66, -.05, 1.47), (-.66, -.30, 1.51), (.026, .026), IRONC, 4)
    box(mb, R, (-.72, -.50, .035), (.30, .86, .05), '#8E6A48', 1, bev=.010)
    for q in (-1, 1):
        box(mb, R, (-.72+q*.145, -.50, .07), (.022, .88, .06), O72_DARK, 1, bev=.005)
    for i in range(9):
        soft(mb, (-.72+R.uniform(-.09, .09), -.50+R.uniform(-.36, .36), .058), (.05, .05, .012), '#C9893A', 2, .1, 9, 5)
    return mb


def p_o72_hammock(R, L=1.95, cols=(O72_CANVAS[2], O72_TEAL), blanket=O72_CORAL, hook=1.55, sag=.95):
    """Amaca ritagliata da una vecchia vela: ferzi di traverso, stecca in testa, coperta mezza fuori, cuscino. Lungo X, z = 0 al piano del soppalco."""
    mb = MB()
    X = L*.36
    ax = lambda x: hook-sag*(1-(2*x/L)**2)
    S = lambda u, v, e=0.: (lambda x, q: Vector((x, q*.34*(1-.22*(x/X)**2), ax(x)+.17*q*q+e)))(lerp(-X, X, u), 2*v-1)
    with o72_cloth(mb):
        for i in range(6):
            with tint(mb, cols[i % 2] if i in (1, 4) else cols[0]):
                both_sheet(mb, lambda u, v, i=i: S((i+u)/6, v), 5, 14, .004)
        with tint(mb, blanket):
            both_sheet(mb, lambda u, v: S(.50+.30*u, 1.12*v-.30 if v > .28 else .0, .022+.006*math.sin(u*19))-Vector((0, .02+.02*math.sin(u*13), max(0, .27-v)*1.55)), 14, 18, .006)
        soft(mb, tuple(S(.14, .5, .02)), (.30, .46, .13), O72_CANVAS[1], 3, .05, 18, 9)
    for s in (0, 1):
        q = 1 if s else -1
        a, b = S(s, 0), S(s, 1)
        rod(mb, a-Vector((0, .03, 0)), b+Vector((0, .03, 0)), .017, '#94683F', n=9, reg=W_PAINT[1])
        for i in range(6):
            tube(mb, [S(s, i/5), Vector((q*(L/2-.09), 0, ax(L/2)-.03))], .006, col=ROPE, n=5, reg=PLASTER, k=1)
        ring_rod(mb, (q*(L/2-.08), 0, ax(L/2)-.02), .030, .009, IRONC, 14, 'y')
        lash(mb, (q*(L/2-.02), 0, ax(L/2)-.01), .022, (1, 0, 0), 4, .009)
    return mb


def o72_loft(rm, R):
    """Soppalco basso: ritti con le saette, travi, tavolato, parapetto di pali e corda, scala ripida lungo il fondo."""
    b = rm.g['WallRight']
    x0, z, y0, Y = O72_LX, O72_LZ, O72_LY, O72_Y
    n = round((Y-y0)/.22)
    for i in range(n):
        k = .5+.12*(i % 3)
        for a, c in ((x0-.05, lerp(x0, O72_X, k)), (lerp(x0, O72_X, k), O72_X)):
            box(b, R, ((a+c)/2, y0+(Y-y0)*(i+.5)/n, z-.025), (c-a-.005, (Y-y0)/n-.007, .05), R.choice(O72_PLANK), 0, bev=.008)
    box(b, R, (x0+.02, (y0+Y)/2, z-.155), (.17, Y-y0+.10, .21), O72_WOOD, 1, bev=.028)
    for i in range(9):
        y = lerp(y0+.10, Y-.12, i/8)
        box(b, R, ((x0+O72_X)/2, y, z-.115), (O72_X-x0, .10, .13), O72_DARK, 0, bev=.014)
    ps = (y0+.06, .90, 2.90)
    for y in ps:
        box(b, R, (x0+.02, y, (z-.25)/2), (.165, .165, z-.25), O72_WOOD, 2, bev=.026)
        stone_box(b, R, (x0+.02, y, .07), (.27, .27, .14), O72_STONE[1])
        for s in (-1, 1):
            if not (y == ps[0] and s < 0):
                curve_seg(b, R, (x0+.02, y+s*.07, z-.80), (x0+.02, y+s*.10, z-.38), (x0+.02, y+s*.52, z-.27), (.09, .10), O72_WOOD, 5)
        curve_seg(b, R, (x0+.09, y, z-.74), (x0+.12, y, z-.34), (x0+.52, y, z-.20), (.08, .09), O72_WOOD, 5)
        rm.box((x0-.07, y-.09, 0), (x0+.11, y+.09, z-.2))
    rm.box((x0-.06, y0, z-.24), (O72_X, Y, z))

    def rail(p, q):
        p, q = Vector(p), Vector(q)
        k = max(1, round((q-p).length/.92))
        for i in range(k+1):
            c = p.lerp(q, i/k)
            box(b, R, (c.x, c.y, z+.46), (.085, .085, .94), O72_WOOD, 2, bev=.016)
            soft(b, (c.x, c.y, z+.92), (.12, .12, .09), O72_WOOD, 2.4, 0, 12, 8, W_PAINT[1])
        up = Vector((0, 0, 1))
        pole(b, R, p+up*(z+.86), q+up*(z+.86), .036, '#94683F', .06)
        pole(b, R, p+up*(z+.12), q+up*(z+.12), .026, '#94683F', .06)
        for i in range(k):                                                                           # fra i ritti la corda a zig-zag
            a, c = p.lerp(q, i/k), p.lerp(q, (i+1)/k)
            m = 8
            P = [a.lerp(c, .05+.90*j/m)+up*(z+(.84 if j % 2 else .14)) for j in range(m+1)]
            tube(b, P, .0125, col=ROPE, n=6, reg=PLASTER, k=1)
        lo = [min(p[i], q[i])-.05 for i in (0, 1)]
        hi = [max(p[i], q[i])+.05 for i in (0, 1)]
        rm.box((*lo, z), (*hi, z+.95))
    rail((x0+.04, y0+.06, 0), (x0+.04, Y-.90, 0))
    rail((x0+.04, y0+.06, 0), (O72_X-.10, y0+.06, 0))
    g = rm.g['Base']                                                                                  # scala
    n, xs, ys, w = 11, -.20, Y-.46, .80
    run, st = (x0-xs)/n, z/n
    for i in range(n):
        x = xs+run*(i+.5)
        if i < n-1:
            box(g, R, (x+.02, ys, st*(i+1)-.024), (run+.07, w-.06, .048), O72_PLANK[i % 4], 1, bev=.012)
        rm.box((x-run/2, ys-w/2, 0), (x+run/2, ys+w/2, max(.03, st*i)))
    for s in (-1, 1):
        seg(g, R, (xs-.10, ys+s*(w/2-.01), .0), (x0-.02, ys+s*(w/2-.01), z-.13), (.055, .22), O72_WOOD, .014)
    for x, h in ((xs-.02, 1.02), (lerp(xs, x0, .52), 1.0)):
        zz = z*(x-xs)/(x0-xs)
        box(g, R, (x, ys-w/2-.02, zz+h/2-.05), (.075, .075, h+.10), O72_WOOD, 2, bev=.014)
        soft(g, (x, ys-w/2-.02, zz+h-.02), (.11, .11, .09), O72_WOOD, 2.4, 0, 12, 8, W_PAINT[1])
    A, M_, B = (xs-.02, ys-w/2-.02, .92), (lerp(xs, x0, .52), ys-w/2-.02, z*.52+.90), (x0+.04, ys-w/2-.04, z+.84)
    for a, c in ((A, M_), (M_, B)):
        a, c = Vector(a), Vector(c)
        tube(g, [a, a.lerp(c, .5)-Vector((0, 0, .07)), c], .021, col=ROPE, n=8, reg=PLASTER, k=6)
        for p in (a, c):
            lash(g, tuple(p), .045, (0, 0, 1), 3, .010)
    rm.info['stair'] = [[xs-.10, ys, 0], [x0, ys, z], w]


def o72_rigging(rm, R):
    """Le manovre: dal tamburo dell'argano al bozzello di volta, poi lungo le capriate fino al pennone della vela grande."""
    m = rm.g['Ceiling']

    def blk(x, y, drop=.22):
        z = o72_vz(x, .25)
        merge(m, o72_block(R, drop), x, y, z)
        return Vector((x, y, z-drop-.13))
    a = Vector((2.98, -4.0, 1.02))
    b = blk(2.62, -2.95, .30)
    c1, c2 = blk(1.70, .90), blk(1.70, 2.90)
    for P in ((a, b), (b, c1), (c1, c2), (c1, Vector((1.70, .94, 2.50))), (c2, Vector((1.70, 2.86, 2.50)))):
        v = P[1]-P[0]
        s = .03*v.length if abs(v.z) < .8*v.length else 0
        tube(m, [P[0], P[0].lerp(P[1], .5)-Vector((0, 0, s)), P[1]], .014, col='#D8B270', n=7, reg=PLASTER, k=5)
    for y in (.94, 2.86):
        lash(m, (1.70, y, 2.50), .055, (0, 1, 0), 5, .011)
    for x, y, d in ((-1.9, -2.95, .55), (.55, -2.95, .42), (-2.35, 2.90, .75), (2.35, -1.30, .30), (-.55, 2.90, .30)):    # paranchi a riposo col gancio
        merge(m, p_block_tackle(R, d), x, y, o72_vz(x, .25), R.uniform(-40, 40))


def o72_block(R, drop):
    """Bozzello di volta appeso alla capriata: due guance di legno, puleggia d'ottone, stroppo di corda."""
    mb = MB()
    tube(mb, [(0, 0, .02), (0, 0, -drop)], .014, col=ROPE, n=6, reg=PLASTER, k=1)
    for y in (-.036, .036):
        soft(mb, (0, y, -drop-.24), (.16, .034, .24), '#94683F', 2.6, .02, 18, 10, W_PAINT[1])
    turn_y_at(mb, (0, .025, -drop-.13), .062, .046, BRASS)
    rod(mb, (0, -.065, -drop-.13), (0, .065, -drop-.13), .013, IRONC)
    lash(mb, (0, 0, -.02), .035, (0, 0, 1), 3, .010)
    return mb


# ---------- oggetti sciolti
def o72_fid(m, Q):
    """Caviglia da impiombare: cono di legno chiaro."""
    rod(m, (-.13, 0, .018), (.13, 0, .010), .019, '#C99A62', .003, 12, W_PAINT[1])
    soft(m, (-.135, 0, 0), (.036, .040, .040), '#A8743E', 2, 0, 10, 7, W_PAINT[1])


def o72_awl(m, Q):
    """Punteruolo col manico tornito."""
    soft(m, (-.06, 0, 0), (.11, .036, .036), '#8E4E32', 2.2, 0, 14, 9, W_PAINT[1])
    rod(m, (-.01, 0, .018), (.10, 0, .012), .006, STEEL, .0015, 8)


def o72_palm(m, Q):
    """Guardamano da velaio: anello di cuoio col ditale d'ottone."""
    P = [(.048*math.cos(6.2832*i/18), .036*math.sin(6.2832*i/18), .020) for i in range(19)]
    for z in (0, .012, .024):
        tube(m, [(x, y, .008+z) for x, y, _ in P], .008, col='#A5683C', n=6, reg=PLASTER, k=1)
    soft(m, (.050, 0, .004), (.022, .040, .040), '#8E5632', 2.4, 0, 12, 8)
    soft(m, (.062, 0, .012), (.012, .024, .024), BRASS, 2, 0, 10, 7)


def o72_wax(m, Q):
    """Pane di cera d'api coi solchi del filo."""
    o = getattr(m, 'cls', None)
    m.cls = WAX
    turn(m, [(0, 0, .7), (.048, 0, .8), (.054, .008, 1), (.052, .032, 1), (.044, .040, 1), (0, .041, 1)], '#D9A648', reg=PLASTER, n=24, wob=.03)
    m.cls = o
    for y in (-.016, .006, .022):
        box(m, Q, (0, y, .0405), (.074, .0035, .003), '#A87830', 0, bev=.0005)


def o72_mallet(m, Q):
    """Mazzuolo per ribattere gli occhielli."""
    rod(m, (-.055, 0, .045), (.055, 0, .045), .045, '#94683F', n=18, reg=W_PAINT[1])
    for s in (-1, 1):
        ring_rod(m, (s*.045, 0, .045), .046, .004, IRONC, 20, 'x')
    rod(m, (0, -.03, .045), (0, -.27, .020), .015, '#C99A62', .018, 10, W_PAINT[1])


def o72_shears(m, Q):
    """Forbicioni da tela."""
    for s in (-1, 1):
        seg(m, Q, (0, 0, .008+.004*s), (.17, s*.022, .008+.004*s), (.026, .005), STEEL, .002)
        tube(m, [(0, 0, .010), (-.05, s*.022, .010), (-.10, s*.050, .010), (-.145, s*.036, .010), (-.13, s*.010, .010), (-.07, s*.012, .010)], .007, col=IRONC, n=7, reg=PLASTER, k=4)
    soft(m, (0, 0, .004), (.020, .020, .018), BRASS, 2, 0, 9, 6)


def o72_rings(m, Q):
    """Cassettina degli occhielli d'ottone."""
    box(m, Q, (0, 0, .010), (.30, .20, .02), '#94683F', 0, bev=.004)
    for s in (-1, 1):
        box(m, Q, (0, s*.095, .035), (.30, .014, .06), '#80553A', 0, bev=.004)
        box(m, Q, (s*.145, 0, .035), (.014, .20, .06), '#80553A', 1, bev=.004)
    box(m, Q, (.02, 0, .032), (.010, .18, .05), '#80553A', 1, bev=.003)
    for _ in range(15):
        ring_rod(m, (Q.uniform(-.115, -.01), Q.uniform(-.065, .065), .026+.010*Q.random()), Q.uniform(.013, .018), .0045, BRASS, 10)
    for k in range(4):
        with put(m, .055+.045*(k % 2), -.045+.09*(k//2), .021, 0, 0, 0, .30):
            spool(m, Q, 0, 0, 0, (O72_CORAL, '#EADDC0', O72_TEAL, '#D8A654')[k])


def o72_toy(m, Q):
    """Barchetta con la vela cucita da mani piccole: punti storti, filo corallo."""
    b41_hull(m, [(-.15, 0, .085), (-.09, -.055, .07), (.08, -.055, .07), (.17, 0, .095), (.08, .055, .07), (-.09, .055, .07), (-.10, -.026, 0), (.09, -.026, 0), (.09, .026, 0), (-.10, .026, 0)],
             ((0, 1, 2, 3, 4, 5), (6, 7, 8, 9), (1, 2, 7, 6), (4, 5, 9, 8), (0, 1, 6), (0, 6, 9), (0, 9, 5), (3, 2, 7), (3, 7, 8), (3, 8, 4)), '#4F9A92')
    rod(m, (.01, 0, .06), (.01, 0, .36), .007, '#94683F', .005, 8, W_PAINT[1])
    f = lambda u, v: Vector((.004-.135*(1-v)*u, .020*math.sin(math.pi*u)*(1-v), .115+.225*v+.02*u*(1-v)))
    with o72_cloth(m), tint(m, '#EADDC0'):
        both_sheet(m, f, 8, 8, .002)
    for i in range(7):
        p = f(.55, .08+.09*i)
        rod(m, p+Vector((-.012, -.005, .004*(i % 3))), p+Vector((.010, -.005, .012-.004*(i % 2))), .0022, O72_CORAL, n=4)


def o72_ladle(m, Q):
    """Mestolo lungo della pece."""
    turn(m, [(0, 0, .6), (.036, .008, .8), (.050, .034, 1), (.046, .036, .8), (.030, .014, .5), (0, .012, .45)], IRONC, reg=PLASTER, n=18)
    rod(m, (.046, 0, .032), (.42, 0, .050), .009, IRONC, .012, 8)
    ring_rod(m, (.435, 0, .050), .018, .005, IRONC, 12)


def o72_sailbag(m, Q):
    """Sacco di tela con una vela piegata, pronto da consegnare."""
    with o72_cloth(m):
        soft(m, (0, 0, 0), (.44, .40, .60), O72_CANVAS[0], 3.2, .07, 26, 16)
        soft(m, (0, 0, .56), (.18, .17, .17), O72_CANVAS[1], 2.2, .15, 18, 10)
        turn(m, [(.216, .16, .9), (.226, .17, 1), (.226, .25, 1), (.216, .26, .9)], O72_CORAL, reg=PLASTER, n=30)
    for z in (.575, .592):
        ring_rod(m, (0, 0, z), .076, .011, ROPE, 18)


def p_o72_twine(R):
    """Il banco dei fili: rocche di spago sui pioli in ordine di grossezza, ciascuna col suo capo che passa in un anello e pende pronto; sotto, il pancone coi cassetti."""
    mb = MB()
    w, d, h = 1.45, .46, .78
    for i in range(2):
        box(mb, R, (0, -d*(i+.5)/2, h-.03), (w, d/2-.006, .06), O72_PLANK[i], 0, bev=.014)
    for s in (-1, 1):
        for y in (-.06, -d+.06):
            box(mb, R, (s*(w/2-.08), y, (h-.06)/2), (.085, .085, h-.06), O72_WOOD, 2, bev=.014)
    box(mb, R, (0, -d/2, .16), (w-.10, d-.08, .035), O72_PLANK[2], 0, bev=.008)
    for i in range(3):
        x = lerp(-.42, .42, i/2)
        box(mb, R, (x, -d+.05, h-.155), (.40, .06, .17), O72_TEAL if i != 1 else '#559F96', 0, bev=.012)
        soft(mb, (x, -d+.005, h-.175), (.045, .035, .035), BRASS, 2, 0, 9, 7)
    for z in (1.16, 1.60):
        box(mb, R, (0, -.025, z-.02), (w, .05, .10), O72_WOOD, 0, bev=.012)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.05), -.022, 1.28), (.08, .044, 1.04), O72_WOOD, 2, bev=.012)
    cs = ('#EADDC0', O72_CORAL, '#D8A654', O72_TEAL, '#C9B48A', '#E7A48E', '#8FBDB4', '#B98A4A')
    for j, z in enumerate((1.16, 1.60)):
        for i in range(5):
            x, k = lerp(-.56, .56, i/4), lerp(.066, .098, i/4)
            c = cs[(i*3+j*2) % 8]
            with put(mb, x, -.04, z, 0, 78):                                                          # la rocca infilata sul piolo, inclinata verso la mano
                rod(mb, (0, 0, 0), (0, 0, .25), .014, '#A07448', n=8, reg=W_PAINT[1])
                turn(mb, [(k*1.05, .025, .7), (k*1.08, .035, 1), (k*1.0, .045, .8)]+[(k*(1.0 if q % 2 else .95)*(1-.05*q/7), .05+.022*q, 1. if q % 2 else .8) for q in range(8)]+[(k*.40, .212, .8), (0, .213, .7)], c, reg=PLASTER, n=16)
            tube(mb, [(x+k*.9, -.16, z+.04), (x+k*1.05, -.20, z-.06), (x+.03, -.215, z-.17), (x+.04, -.215, z-.24-.03*(i % 3))], .005, col=c, n=5, reg=PLASTER, k=3)
    for i, (x, c) in enumerate(((-.50, '#C9B48A'), (-.30, O72_CORAL))):                                # gomitoli grossi sul ripiano
        soft(mb, (x, -d/2, .178), (.19, .19, .17), c, 2, .03, 16, 11)
        for a in (10, 60, 115):
            with put(mb, x, -d/2, .263, a, 70):
                ring_rod(mb, (0, 0, 0), .096, .006, tuple_hex(c, .85), 14)
    reed_basket(mb, R, 'bowl', .34, -d/2, .178, 1.4)
    for i in range(4):
        soft(mb, (.30+.09*(i % 2), -d/2-.04+.09*(i//2), .24), (.11, .10, .10), cs[i+1], 2, .05, 11, 8)
    return mb


def p_o72_delivery(R):
    """Il banco delle consegne: panca con tre vele piegate e legate, cartellini di legno intagliato appesi."""
    mb = p_bench(R, 1.35, .46, .44, O72_WOOD)
    for i, (x, c) in enumerate(((-.42, O72_TEAL), (.02, O72_CANVAS[2]), (.45, O72_CORAL))):
        k = (4, 3, 5)[i]
        with o72_cloth(mb):
            for j in range(k):
                soft(mb, (x+R.uniform(-.012, .012), R.uniform(-.01, .01), .44+.062*j), (.38, .40, .078), c if j % 2 == (i % 2) else O72_CANVAS[j % 4], 5, .03, 22, 8)
        z = .44+.062*k+.016
        for q in (0, 90):
            with put(mb, x, 0, 0, q):
                tube(mb, [(-.196, 0, .46), (-.196, 0, z-.03), (-.15, 0, z+.004), (.15, 0, z+.004), (.196, 0, z-.03), (.196, 0, .46)], .008, col=ROPE, n=6, reg=PLASTER, k=1)
        for s in (-1, 1):
            tube(mb, [(x, 0, z+.006), (x+s*.05, .03, z+.035), (x+s*.075, -.01, z+.012), (x, 0, z+.008)], .007, col=ROPE, n=6, reg=PLASTER, k=4)
        box(mb, R, (x+.05, -.212, z-.12), (.075, .010, .055), '#C99A62', 0, bev=.004)
        for j in range(i+1):
            soft(mb, (x+.030+.020*j, -.220, z-.127), (.012, .008, .014), '#7E5538', 2, 0, 7, 5)
    return mb


def nr_sail_loft(R):
    """Veleria della terrazza: la vela grande torna in acqua domani; manca di finire la toppa a pesce, e un apprendista cuce la sua."""
    rm = Room('nr_sail_loft')
    X, Y, h = O72_X, O72_Y, O72_H
    B = rect_poly(-X, X, -Y, Y)
    F = wall_frames(-X, X, -Y, Y)
    b = rm.g['Base']
    fl_slabs(b, R, B, .56, ('#B4A696', '#A89A90', '#C0B09A', '#9C9092', '#B8A898'), .42, .015)
    under(b, B, '#5E5248', -.04)
    rim(rm, R, B, None, '#A89C92')
    room_box(rm, -X, X, -Y, Y, 5.6)
    tw, wn = Y+.20, (1.70, .52, 2.00)                                                                 # vano sul mare: t, larghezza, z0, z1
    door_t = X+1.90
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            o72_skin(m, R, W, [(tw, *wn)] if g == 'WallRight' else [], O72_PINK if g != 'WallBack' else O72_PINK2)
            gaps = [(0, W)]
            if g == 'WallFront':
                gaps = [(0, door_t-.80), (door_t+.80, W)]
            for a, c in gaps:
                with tint(m, '#B4A496'):
                    stone_field(m, R, a, c, -.10, .36, .09, row=(.15, .23), wd=(.24, .48), top_jag=.10)
            if g in ('WallLeft', 'WallRight'):
                for yy in O72_ARCHES:
                    t = yy+Y if g == 'WallLeft' else Y-yy
                    box(m, R, (t, -.06, h/2+.05), (.20, .22, h+.12), O72_WOOD, 2, bev=.028)
                    stone_box(m, R, (t, -.08, .09), (.30, .30, .20), O72_STONE[0])
                box(m, R, (W/2, -.05, h-.04), (W, .17, .17), O72_WOOD, 0, bev=.025)
            else:
                o72_gable(m, R, O72_PINK if g == 'WallFront' else O72_PINK2)
                for t in ((2.55, W-3.30) if g == 'WallFront' else (.40, 4.72)):
                    box(m, R, (t, -.04, h/2), (.17, .15, h), O72_WOOD, 2, bev=.024)
                box(m, R, (W/2, -.05, h-.04), (W, .18, .18), O72_WOOD, 0, bev=.025)
            if g == 'WallFront':
                door_in(m, R, door_t, 1.30, 2.15, O72_TEAL, True, O72_WOOD)
            old = globals()['view']
            globals()['view'] = sea_pane
            try:
                if g == 'WallFront':
                    lattice_window(m, R, 3.22, 1.02, .85, .90, O72_TEAL, (2, 2))
                if g == 'WallBack':
                    lattice_window(m, R, X+2.72, 2.98, .72, .78, O72_WOOD, (1, 1))
                    for s in (-1, 1):
                        o72_shutter(m, R, X+2.72+s*.43, 2.98, .32, .78, s, 24)
                    o72_round(m, R, X-1.38, 1.56, .78)
            finally:
                globals()['view'] = old
    o72_sea_door(rm, R, F, tw, *wn)
    o72_vault(rm, R)
    rm.info.update(size=[2*X, 2*Y, O72_ZR], spawn=[-1.90, .05, Y-.62], cam='corner', sky=2.2)
    rm.exits += [dict(to='outside', at=[-1.90, 0, Y-.14])]
    rm.ampia = True
    o72_loft(rm, R)
    # tavolo e vela grande
    T = Vector((-.40, 0, 0))
    rm.put(p_o72_table(R), T.x, T.y)
    rm.put(p_o72_big_sail(R), 0, 0, solid=False)
    rm.box((.12, .55, .85), (1.75, 2.75, 2.45))
    rm.box((-1.60, -.10, 0), (-.90, 1.55, .40))
    o72_rigging(rm, R)
    # vele alte
    rm.put(p_o72_high_sail(R, ((-2.65, -2.85, 3.98), (.55, -2.85, 4.72), (.35, .80, 4.62), (-2.85, .80, 3.78)), .72, (O72_CANVAS[2], O72_CANVAS[0], O72_CORAL, O72_CANVAS[2], O72_CANVAS[1], O72_CANVAS[0])), 0, 0, 0, 0, 'Ceiling', False)
    rm.put(p_o72_high_sail(R, ((-2.35, 1.0, 4.35), (1.15, 1.0, 4.85), (1.25, 4.70, 4.62), (-2.75, 4.70, 3.95)), .66, (O72_CANVAS[0], O72_CANVAS[1], O72_CANVAS[2], '#8FC0B6', O72_CANVAS[0])), 0, 0, 0, 0, 'Ceiling', False)
    # parete sinistra
    on_wall(rm, F, 'WallLeft', p_o72_rack(R), 5.10, out=.14)
    on_wall(rm, F, 'WallLeft', p_sea_chest(R, .92, .50, .46, False), 1.15, out=.16)
    on_wall(rm, F, 'WallLeft', p_rope_coils(R, 3), 1.15, 1.80, .02, False)
    rm.put(p_o72_coil(R, .27, 5), -X+.62, -2.70, 40)
    m = MB()
    for i, x in enumerate((-.42, 0, .42)):
        merge(m, p_block_tackle(R, .10+.10*(i % 2)), x, -.13, 0)
        rod(m, (x, .02, .02), (x, -.17, .05), .016, '#94683F', n=8, reg=W_PAINT[1])
    on_wall(rm, F, 'WallLeft', m, 2.65, 2.10, .03, False)
    on_wall(rm, F, 'WallLeft', p_barrel(R, .30, .74), 7.42, out=.50)
    on_wall(rm, F, 'WallLeft', p_crate(R, .52, .34), 9.35, out=.48)
    rm.put(p_o72_coil(R, .24, 4, '#C9A66A'), -X+.62, 3.32, 200)
    m = MB()
    for x, z, L_, c in ((-.42, 0, .62, ROPE), (-.12, .05, .50, '#C9A66A'), (.18, 0, .58, '#8FB0A8'), (.46, .04, .46, ROPE)):
        hank(m, R, x, z, L_, c)
        rod(m, (x, .03, z), (x, -.16, z+.04), .015, '#94683F', n=8, reg=W_PAINT[1])
    on_wall(rm, F, 'WallLeft', m, 8.75, 2.05, .05, False)
    # sotto la finestra a timone
    on_wall(rm, F, 'WallBack', p_bench(R, 1.25, .34, .42, O72_WOOD), X-1.38, out=.36)
    m = MB()
    plant(m, R, 0, 0, 0, .95, O72_CORAL, 1.1)
    on_wall(rm, F, 'WallBack', m, X-2.55, 0, .40)
    # sotto il soppalco
    on_wall(rm, F, 'WallRight', p_o72_twine(R), 1.20, out=.12)
    on_wall(rm, F, 'WallRight', p_sea_chest(R, .86, .46, .46, True), 2.75, out=.12)
    m = MB()
    reed_basket(m, R, 'hive', 0, 0, 0, 1.7)
    on_wall(rm, F, 'WallRight', m, 3.62, out=.42)
    # fuoco della pece e argano
    on_wall(rm, F, 'WallRight', p_o72_pitch(R), Y+2.12, out=.04)
    on_wall(rm, F, 'WallRight', p_o72_winch(R), Y+4.02, out=.10)
    on_wall(rm, F, 'WallFront', p_o72_delivery(R), 3.22, out=.36)
    rm.put(p_rope_mat(R, 1.15, .72), -1.90, -4.15, 0, .002, solid=False)
    # soppalco
    for y, c, k in ((1.90, (O72_CANVAS[2], O72_TEAL), O72_CORAL), (-.20, (O72_CANVAS[0], '#E0A08C'), O72_TEAL)):
        L_ = 1.84 if y > 1 else 2.02
        rm.put(p_o72_hammock(R, L_, c, k), 3.02, y, 90, O72_LZ, 'WallRight', False)
    m = MB()
    folded_stack(m, R, 0, 0, 0, 5, .52, .40, (O72_CANVAS[0], O72_TEAL, O72_CANVAS[2], O72_CORAL, O72_CANVAS[1]))
    rm.put(m, 3.15, 3.35, 80, O72_LZ, 'WallRight', False)
    rm.put(p_sea_chest(R, .80, .42, .40, False), 3.34, 4.25, -90, O72_LZ, 'WallRight', False)
    m = MB()
    plant(m, R, 0, 0, 0, .85, None, 1.2)
    rm.put(m, 2.22, -1.02, 0, O72_LZ, 'WallRight', False)
    # sgabelli
    for x, y, a in ((-1.30, -1.75, 10), (-1.28, -.75, 50), (.52, -1.55, 20)):
        rm.put(p_stool(R, .20, .47, O72_WOOD), x, y, a)
    rm.put(p_stool(R, .17, .32, O72_TEAL), .46, -2.35, 30)
    # oggetti sciolti
    H = .802
    m = MB()
    for k, n, f, x, y, a in (('tool', 'o72_caviglia', o72_fid, -.66, -1.50, 25), ('tool', 'o72_punteruolo', o72_awl, -.50, -.62, 70), ('tool', 'o72_guardamano', o72_palm, -.70, -.40, 20), ('stub', 'o72_cera', o72_wax, -.20, -.55, 0),
                             ('mallet', 'o72_mazzuolo', o72_mallet, -.12, -1.40, 60), ('knife', 'o72_forbici', o72_shears, -.60, -1.05, 140), ('box', 'o72_occhielli', o72_rings, -.12, -1.85, 8), ('toy', 'o72_barchetta', o72_toy, -.10, -2.36, 160),
                             ('tankard', 'o72_tazza', lambda q, Q: mug(q, 0, 0, 0, O72_TEAL, 1.15), -.74, -2.05, 40), ('coil', 'o72_sagola', lambda q, Q: merge(q, p_o72_coil(Q, .085, 3, ROPE, .009), s=1.), -.62, -2.36, 0)):
        prop(m, k, n, f, x, y, H, a)
    for i, c in enumerate(('#EADDC0', O72_CORAL, '#D8A654')):
        prop(m, 'spool', f'o72_filo{i}', lambda q, Q, c=c: spool(q, Q, 0, 0, 0, c, 1.), -.32+.13*i, -.22+.05*(i % 2), H, 0)
    prop(m, 'scoop', 'o72_mestolo', o72_ladle, 2.72, -2.98, .02, 60)
    prop(m, 'sack', 'o72_saccovela', o72_sailbag, 1.05, -4.42, 0, 0)
    prop(m, 'sack', 'o72_saccovela', o72_sailbag, 1.50, -4.55, 0, 70)
    rm.put(m, 0, 0, solid=False)
    m = MB()                                                                                          # scampolo corallo col vuoto del pesce, e ritagli
    with o72_cloth(m), tint(m, O72_CORAL):
        both_sheet(m, lambda u, v: Vector((-.40+.42*(u-.5), -2.02+.34*(v-.5)+.02*math.sin(u*7), H+.010+.008*math.sin(u*9+v*5)-.0)), 14, 10, .003)
    for i in range(12):
        x, y = R.uniform(-1.6, .9), R.uniform(-2.9, -.5)
        z = .012
        if -.98 < x < .18 and y > -2.65:
            continue
        with o72_cloth(m):
            box(m, R, (x, y, z), (R.uniform(.05, .13), R.uniform(.015, .04), .004), R.choice((O72_CORAL, O72_CANVAS[0], O72_TEAL)), 0, Matrix.Rotation(R.uniform(0, 3), 4, 'Z'), .001)
    rm.put(m, 0, 0, solid=False)
    # luci
    for x, y, zl, k in ((-2.05, -2.95, 2.55, 1.0), (-.40, -1.30, 2.45, 1.0), (-2.20, 2.90, 2.50, .95), (2.45, 3.30, 3.62, .7)):
        zt = o72_vz(x, .25)
        rm.put(p_ship_lantern(R, zt-zl-.60, base='#C9604A'), x, y, R.uniform(-20, 20), zt, 'Ceiling', False)
        rm.light('omni', (x, y, zl+.08), '#FFB45E', 1.7*k, 5.4)
    rm.put(p_ship_lantern(R, .04, 1.0), 2.62, 3.30, 10, O72_LZ-.18, 'WallRight', False)
    rm.light('omni', (2.62, 3.30, 1.70), '#FFB45E', 1.1, 3.8)
    rm.light('omni', (3.00, -2.12, .72), '#FF8A3A', 1.9, 4.4, True)
    return rm


ROOMS.update(nr_sail_loft=nr_sail_loft)
THEME_OF.update(nr_sail_loft='d42_inn')
FEW.update(nr_sail_loft=12)
