# Interni di Floe, terra dei ghiacci: l'officina delle slitte e degli arpioni (tavola approvata, riquadro destro).
# Capannone di legno di deriva e blocchi di ghiaccio sul ghiaccio marino: slitta sui cavalletti, botola sull'acqua blu, arpioni, pelle tesa.
O79_X, O79_Y, O79_H, O79_ZR = 4.20, 3.40, 2.70, 4.20                                                  # mezza larghezza, mezza profondita', gronda, colmo (lungo Y)
O79_GREY = ('#9AA2A4', '#848C90', '#AEB4B2', '#747C80', '#929692')                                    # legno grigio di deriva
O79_HULL = ('#6E929C', '#A0685A')                                                                     # tavole di scafo recuperate, tinta consumata
O79_LOG, O79_LOGD, O79_NEW = '#928F86', '#75736C', ('#C9A878', '#D6B788', '#BC9866')                  # tronchi e legno nuovo della slitta
O79_ICE = ('#6CBEEC', '#52AAE0', '#86CCF4', '#469AD4', '#94D4F8')
O79_RED, O79_BONE, O79_SKIN, O79_IRON = '#CC3A2A', '#E6DABD', '#CDB08A', '#66747C'
O79_HOLE = (.45, 1.75, -2.85, -1.85)                                                                  # botola nel ghiaccio: x0, x1, y0, y1
O79_SKY = (.3125, .6875, .13, 1.47)                                                                   # apertura nella falda sinistra: salita 0-1, y0, y1


def o79_lash(mb, p, r, d=(0, 0, 1), k=4, t=.013, col=ROPE):
    """Legatura di corda leggera: k giri attorno all'asse d."""
    d = Vector(d).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    p = Vector(p)
    n = 7*k
    tube(mb, [p+d*(t*1.9*(i/7-k/2))+(a*math.cos(6.2832*i/7)+b*math.sin(6.2832*i/7))*r for i in range(n+1)], t, col=col, n=4, reg=PLASTER, k=1)


def o79_loop(mb, c, r, t, col, ax='z', n=18, s=5):
    """Anello leggero di corda o di ferro."""
    f = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    tube(mb, [Vector(c)+Vector(f(6.2832*i/n)) for i in range(n+1)], t, col=col, n=s, reg=PLASTER, k=1, caps=False)


def o79_mix(a, b, t):
    """Mescola due tinte (esadecimali o terne)."""
    a, b = (hx(q) if isinstance(q, str) else q for q in (a, b))
    t = max(0., min(1., t))
    return tuple(lerp(p, q, t) for p, q in zip(a, b))


def o79_hex(c):
    """Terna gia' smorzata da hx riportata a una tinta esadecimale usabile dalle primitive."""
    k = [q/max(1e-6, w) for q, w in zip(c, hx('#FFFFFF'))]
    return '#%02X%02X%02X' % tuple(round(255*max(0, min(1, q))**(1/2.2)) for q in k)


def o79_sheet(mb, f, nu, nv, col, to=None, smooth=True, both_=0.):
    """Foglio con colore per vertice, girato da solo verso il punto to; both_ = spessore, per i teli visti dai due lati."""
    o = getattr(mb, 't', None)
    mb.t = None
    a, b, c = f(.5, .5), f(.52, .5), f(.5, .52)
    n = (b-a).cross(c-a)
    fl = to is not None and n.dot(Vector(to)-a) < 0
    U = lambda u, v: (.22+.30*tri_wave(u*2), .15+.30*tri_wave(v*2))
    if both_:
        def N(u, v):
            u, v = min(u, .99), min(v, .99)
            q = (f(u+.01, v)-f(u, v)).cross(f(u, v+.01)-f(u, v))
            return q.normalized() if q.length > 1e-9 else Vector((0, 0, 1))
        sheet(mb, lambda u, v: f(u, v)+N(u, v)*both_, nu, nv, PLASTER, col, U, smooth=smooth)
        sheet(mb, lambda u, v: f(u, v)-N(u, v)*both_, nu, nv, PLASTER, lambda u, v: tuple(.86*q for q in col(u, v)), U, flip=True, smooth=smooth)
    else:
        sheet(mb, f, nu, nv, PLASTER, col, U, flip=fl, smooth=smooth)
    mb.t = o


def o79_face(mb, P, col, to, reg=None, c=1.):
    """Poligono piatto rivolto verso il punto to."""
    P = [Vector(p) for p in P]
    if (P[1]-P[0]).cross(P[2]-P[0]).dot(Vector(to)-P[0]) < 0:
        P = P[::-1]
    with tint(mb, col):
        quad(mb, P, reg or PLASTER, c, [(.1, .1), (.9, .1), (.9, .9), (.1, .9)][:len(P)])


def o79_axis(mb, p, q):
    """Terna locale con Z da p a q: restituisce la vecchia matrice da rimettere e la lunghezza."""
    p, q = Vector(p), Vector(q)
    o = mb.M.copy()
    mb.M = o @ Matrix.Translation(p) @ (q-p).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return o, (q-p).length


def o79_bone(mb, p, q, r=.022, col=O79_BONE):
    """Osso lungo: fusto stretto in mezzo e due condili per testa."""
    o, L = o79_axis(mb, p, q)
    turn(mb, [(0, 0, .8), (r*.95, L*.03, .95), (r*.80, L*.14, 1), (r*.60, L*.45, 1), (r*.72, L*.80, 1), (r*.95, L*.97, .95), (0, L, .8)], col, reg=PLASTER, n=10)
    for z in (-r*.5, L-r*1.3):
        for s in (-1, 1):
            soft(mb, (s*r*.72, 0, z), (r*1.7, r*1.6, r*1.9), col, 2.1, .06, 9, 6, dark=.85)
    mb.M = o


def o79_plate(mb, P, t, col, y=0.):
    """Sagoma piatta nel piano XZ, spessa t: punte, lame, raschietti."""
    n = len(P)
    U = [uv(PLASTER, .3+x*.8, .3+z*.8) for x, z in P]
    with tint(mb, col):
        mb.add([(x, y-t/2, z) for x, z in P], [tuple(range(n))], U, [1.]*n, smooth=False)
        mb.add([(x, y+t/2, z) for x, z in P], [tuple(range(n))[::-1]], U, [.9]*n, smooth=False)
        for i in range(n):
            a, b = P[i], P[(i+1) % n]
            mb.add([(a[0], y+t/2, a[1]), (b[0], y+t/2, b[1]), (b[0], y-t/2, b[1]), (a[0], y-t/2, a[1])], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3)]*4, [.8]*4, smooth=False)


def o79_strap(mb, P, w, col=O79_RED, side=(0, 1, 0), k=6, holes=True):
    """Correggia di cuoio larga w lungo i punti P; side = verso della larghezza."""
    P = [Vector(p) for p in P]
    Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    s = Vector(side).normalized()*w/2
    m = len(P)-1

    def at(t):
        i = min(m-1, int(t*m))
        f = t*m-i
        a, b, c, d = Q[i:i+4]
        return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    base = hx(col)
    o79_sheet(mb, lambda u, v: at(u)+s*(2*v-1), m*k, 3, lambda u, v: tuple(q*(1.06 if .2 < v < .8 else .74)*(.92+.12*math.sin(u*40)) for q in base), both_=.0026)
    if holes:
        soft(mb, tuple(at(.985)-Vector((0, 0, .010))), (.020, .020, .020), O79_BONE, 2, 0, 7, 5)


def o79_skin_col(cols, seed=0, sc=3.):
    """Tinta di pelle conciata: chiazze morbide, bordo piu' scuro."""
    A, B, D = (hx(c) if isinstance(c, str) else c for c in cols)

    def f(u, v):
        k = n3((u*sc+seed, v*sc, seed), 1.)+.4*n3((u*sc*3, v*sc*3, seed+4), 1.)
        e = min(u, 1-u, v, 1-v)
        c = o79_mix(A, B, .5+1.3*k)
        return o79_mix(D, c, min(1, .25+e*9))
    return f


def o79_flame(mb, x, y, z, h=.06, w=.018):
    """Fiammella bassa dell'olio di foca."""
    for c, m in (('#FFB84A', 1.), ('#FFF0B4', .62)):
        with glow(mb, c):
            turn(mb, [(0, 0, 1), (w*m, h*.16*m, 1), (w*.82*m, h*.42*m, 1), (w*.3*m, h*.76*m, 1), (0, h*m, 1)], None, (x, y-w*.55*(1-m), z), PLASTER, 8)


def o79_seal_lamp(mb, R, x, y, z, rz=0, s=1., feet=True):
    """Lampada a olio di foca: mezzaluna di pietra scavata, orlo di fiammelle sul lato dritto, pezzo di grasso che cola."""
    with put(mb, x, y, z, rz, 0, 0, s):
        def ring(k, zz):
            P = [(.19*k*math.cos(math.pi*i/14), .125*k*math.sin(math.pi*i/14)-.02) for i in range(15)]
            return [(a, b, zz) for a, b in P]+[(lerp(-.19*k, .19*k, i/8), -.02-.022*k*math.sin(math.pi*i/8), zz) for i in range(1, 8)]
        L = [ring(.62, .028), ring(.95, .060), ring(1.0, .092), ring(.90, .094), ring(.78, .066)]
        n = 22
        for a, b, c in ((0, 1, '#6E6A6C'), (1, 2, '#827C7C'), (2, 3, '#948C8A'), (3, 4, '#5A4A40')):
            with tint(mb, c):
                mb.add([Vector(p) for p in L[a]+L[b]], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(PLASTER, .3+p[0], .3+p[1]) for p in L[a]+L[b]], [.95]*(2*n), smooth=False)
        with glow(mb, '#E8942E'):
            mb.add([Vector((*p[:2], .070)) for p in L[4]], [tuple(range(n))], [uv(PLASTER, .4, .4)]*n, [.8]*n, smooth=False)
        soft(mb, (.05, .045, .066), (.10, .05, .034), '#F0DDB0', 2.4, .12, 12, 7)
        for i in range(5):                                                                            # lingue chiare ferme, e sopra il fuoco animato
            o79_flame(mb, lerp(-.125, .125, i/4), -.022, .086, .036+.020*math.sin(math.pi*i/4), .011)
        for x_ in (-.07, .07):
            with put(mb, x_, -.022, .088):
                flame(mb, R, .115, .060, 3)
        if feet:
            for a, b in ((-.10, .0), (.10, .0), (0, .07)):
                turn(mb, [(.020, 0, .7), (.026, .034, 1)], '#6E6A6C', (a, b, 0), PLASTER, 8)


def o79_slope(side, u, y, k=0.):
    """Punto della falda: side = -1 sinistra, +1 destra; u = 0 gronda, 1 colmo; k = distanza verso fuori."""
    d = O79_ZR-O79_H
    n = Vector((side*d, 0, O79_X)).normalized()
    return Vector((side*O79_X*(1-u), y, O79_H+d*u))+n*k


def o79_roof(rm, R):
    """Tetto a due falde: assi grigie su puntoni, arcarecci e costole di balena; apertura legata verso l'aurora."""
    m = rm.g['Ceiling']
    X, Y, h, zr = O79_X, O79_Y, O79_H, O79_ZR
    an = math.degrees(math.atan2(zr-h, X))
    u0, u1, y0, y1 = O79_SKY
    L = math.hypot(X, zr-h)
    N = 16
    mid = (0, 0, 1.5)
    for s in (-1, 1):
        Q = [(0, 1, -Y-.05, Y+.05)] if s > 0 else [(0, u0, -Y-.05, Y+.05), (u1, 1, -Y-.05, Y+.05), (u0, u1, -Y-.05, y0), (u0, u1, y1, Y+.05)]
        for a, b, c, d in Q:                                                                          # fondo scuro sopra le assi: niente cielo fra le fughe
            o79_face(m, [o79_slope(s, a, c, .07), o79_slope(s, b, c, .07), o79_slope(s, b, d, .07), o79_slope(s, a, d, .07)], '#4C463E', mid, c=.7)
        for i in range(N):
            u = (i+.5)/N
            cut = s < 0 and u0 < u < u1
            for a, b in (((-Y-.05, y0), (y1, Y+.05)) if cut else ((-Y-.05, lerp(-1.5, 1.5, R.random())), (None, Y+.05))):
                a = last if a is None else a
                last = b
                p = o79_slope(s, u, (a+b)/2, .035+R.uniform(-.004, .006))
                with put(m, p.x, p.y, p.z, 0, 0, s*an):
                    box(m, R, (0, 0, 0), (L/N-.010, b-a-.008, .04), R.choice(O79_GREY), 1, bev=.008)
    for i, y in enumerate((-3.22, -1.6, 0, 1.6, 3.22)):                                               # puntoni di tronco, legati al colmo
        for s in (-1, 1):
            pole(m, R, o79_slope(s, -.01, y, -.075), o79_slope(s, .99, y, -.075), .088, O79_LOG, .16, .075)
        o79_lash(m, (0, y, zr-.10), .13, (0, 1, 0), 4, .014)
    for u, r in ((.30, .055), (.70, .050)):                                                           # arcarecci
        for s in (-1, 1):
            pole(m, R, o79_slope(s, u, -Y, -.030), o79_slope(s, u, Y, -.030), r, O79_LOGD, .14)
    pole(m, R, (0, -Y, zr-.13), (0, Y, zr-.10), .095, O79_LOG, .12)
    for y in (-1.6, 1.6):                                                                             # catene e monaci
        pole(m, R, (-X-.02, y, h-.04), (X+.02, y, h-.01), .105, O79_LOG, .16)
        pole(m, R, (0, y, h), (0, y, zr-.18), .080, O79_LOGD, .16)
        o79_lash(m, (0, y, h-.03), .125, (1, 0, 0), 5, .014)
        for s in (-1, 1):                                                                             # costole di balena come saette
            P = [(s*(X-.12), y-.10, 1.28), (s*(X-.20), y-.12, 1.95), (s*(X-.62), y-.13, 2.62), (s*(X-1.45), y-.12, 3.10), (s*(X-2.55), y-.10, 3.46)]
            tube(m, P, .068, .036, O79_BONE, 12, PLASTER, 6, .05)
            o79_lash(m, (s*(X-.72), y-.07, 2.67), .150, (1, 0, .2), 4, .014)
            o79_lash(m, P[4], .062, (s*-1., 0, .35), 4, .011, O79_RED)
    # telaio dell'apertura, orlo di neve, pelle arrotolata pronta a chiuderla
    C4 = [o79_slope(-1, u0, y0, -.02), o79_slope(-1, u1, y0, -.02), o79_slope(-1, u1, y1, -.02), o79_slope(-1, u0, y1, -.02)]
    for a, b in zip(C4, C4[1:]+C4[:1]):
        v = (b-a).normalized()*.10
        pole(m, R, a-v, b+v, .052, O79_LOG, .14)
    for p in C4:
        o79_lash(m, p, .070, (0, 1, 0), 4, .011)
    for i in range(16):
        t = i/15
        p = o79_slope(-1, u0+.004, lerp(y0+.05, y1-.05, t), .055) if i % 3 else o79_slope(-1, lerp(u0, u1, t), (y0, y1)[i % 2], .06)
        soft(m, (p.x, p.y, p.z-.03), (R.uniform(.16, .26), R.uniform(.18, .30), R.uniform(.07, .12)), SNOW_, 2.4, .14, 14, 7, dark=.86)
    a, b = o79_slope(-1, u1+.045, y0-.06, -.13), o79_slope(-1, u1+.045, y1+.06, -.13)
    tube(m, [a, a.lerp(b, .3)-Vector((0, 0, .02)), a.lerp(b, .7)-Vector((0, 0, .015)), b], .082, .076, O79_SKIN, 14, PLASTER, 6, .06)
    for t in (.12, .5, .88):
        o79_lash(m, a.lerp(b, t)-Vector((0, 0, .012)), .092, (0, 1, 0), 2, .010, O79_RED)
    for i in range(5):                                                                                # ghiaccioli sotto l'orlo freddo
        p = o79_slope(-1, u0-.01, lerp(y0+.1, y1-.1, (i+R.uniform(.2, .8))/5), -.05)
        icicle(m, R, tuple(p), R.uniform(.10, .24), .014)
    # aurora
    o = getattr(m, 'sky', False)
    m.sky = True
    S = lambda u, v: o79_slope(-1, lerp(-.40, 1.25, v), lerp(-2.3, 3.9, u), 1.15)

    def col(u, v):
        c = o79_mix('#163466', '#0E1A44', v)
        w = .30+.40*v+.10*math.sin(u*9+v*5)+.05*n3((u*7, v*3, 2), 1.)
        for q, k, a in ((0., '#6CFFB4', 1.), (.24, '#3CE0B4', .9), (-.20, '#48E89C', .85), (.46, '#7A74F0', .6)):
            d = (u-(w-.15+q))
            c = o79_mix(c, k, a*math.exp(-(d/.075)**2)*(.90+.6*n3((u*26, v*2.5, 5), 1.)))
        return c
    try:
        with glow(m, '#FFFFFF'):
            o79_sheet(m, S, 56, 34, col, mid, False)
            Q = random.Random(79)
            for _ in range(40):
                p = S(Q.uniform(.05, .95), Q.uniform(.05, .95))
                w = (Vector((-2, .8, 2))-p).normalized()
                e = Q.uniform(.008, .018)
                a = w.orthogonal().normalized()*e
                b = w.cross(a)
                p = p+w*.05
                m.add([p+a, p+b, p-a, p-b], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [hx('#F2FAFF')]*4, smooth=False)
    finally:
        m.sky = o
    p = o79_slope(-1, (u0+u1)/2, (y0+y1)/2, .0)
    WINDOWS.append((Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(70), 4, 'X') @ Matrix.Translation((0, 0, -.8)), 1.3, 1.6))
    # sulle catene: pertiche e assi lunghe messe ad asciugare al caldo del tetto
    for i, (x, r) in enumerate(((1.95, .045), (2.10, .050), (2.26, .040), (2.03, .042))):
        pole(m, R, (x, -2.35+.2*i, h+.13+.085*(i == 3)), (x+R.uniform(-.08, .08), 2.3+.15*i, h+.14+.085*(i == 3)), r, R.choice(O79_NEW), .10)
    for i in range(3):
        box(m, R, (-1.55-.16*i, -.10+.1*i, h+.10+.012*i), (.15, 3.9, .035), O79_NEW[i], 1, bev=.008)


def o79_sods(m, R, w, z1, skip=()):
    """Corsi di zolle gelate alla base del muro: fermano il vento e tengono il caldo."""
    k = round(z1/.17)
    for j in range(k):
        x = -.2*(j % 2)
        while x < w:
            L = R.uniform(.38, .56)
            a, b = max(0, x), min(w, x+L)
            c = (a+b)/2
            if b-a > .1 and not any(abs(c-t) < q+.1 for t, q in skip):
                soft(m, (c, -.035-.018*(k-1-j), z1*j/k-.012), (b-a+.012, .22, z1/k+.034), R.choice(('#7A705E', '#6A6456', '#867A62', '#747A64', '#5E5A50')), 5.5, .10, 14, 7, dark=.70)
            x += L
    x = .1
    while x < w-.2:                                                                                   # neve soffiata dentro, sul primo ripiano
        L = R.uniform(.3, .9)
        if R.random() < .45 and not any(abs(x+L/2-t) < q+L/2 for t, q in skip):
            soft(m, (x+L/2, -.10, z1-.025), (L, .12, .06), SNOW_, 2.4, .16, 16, 7, dark=.86)
        x += L+.2


def o79_boards(m, R, w, h, z0, gable=False):
    """Tavole verticali di deriva, qualcuna di scafo dipinto; sotto il timpano salgono fino alla falda."""
    zz = lambda t: O79_H+(O79_ZR-O79_H)*(1-abs(t-w/2)/(w/2))
    with tint(m, '#4A443C'):
        quad(m, [(0, .03, 0), (w, .03, 0), (w, .03, h), (0, .03, h)], PLASTER, .8)
        if gable:
            quad(m, [(0, .03, h), (w, .03, h), (w/2, .03, O79_ZR+.05)], PLASTER, .8, [(.1, .1), (.9, .1), (.5, .9)])
    n = round(w/.23)
    for i in range(n):
        a, b = w*i/n+.005, w*(i+1)/n-.005
        c = R.choice(O79_HULL) if R.random() < .13 else R.choice(O79_GREY)
        box(m, R, ((a+b)/2, R.uniform(-.006, .006), (z0+h)/2), (b-a, .04, h-z0), c, 2, bev=.008)
        if gable:
            mid = (a+b)/2
            P = [(a, h), (b, h), (b, max(h+.01, zz(b)))]+([(w/2, O79_ZR)] if a < w/2 < b else [])+[(a, max(h+.01, zz(a)))]
            with tint(m, R.choice(O79_GREY)):
                quad(m, [(x, -.018, z) for x, z in P], W_PAINT[1], R.uniform(.88, 1.), [((z-h)/2.2+.05, .1+.8*(x-a)/(b-a)) for x, z in P])


def o79_hide_panel(m, R, x, z0, w, z1, seed=0):
    """Pelle inchiodata al muro contro gli spifferi, orlo a lobi."""
    f = lambda u, v: Vector((x+w*(u-.5)*(1+.05*math.sin(v*7+seed))*(1-.10*math.sin(math.pi*v)), -.066-.030*math.sin(u*11+seed)*math.sin(math.pi*v)**.5*.5-.012*math.sin(v*9), lerp(z0+.10*abs(math.sin(u*8+seed)), z1-.06*math.sin(math.pi*((u*3) % 1)), v)))
    o79_sheet(m, f, 30, 18, o79_skin_col((O79_SKIN, '#A9865E', '#7A5A40'), seed), (x, -3, 1))
    for i in range(4):
        p = f(.02+.32*i, .985)
        turn_y_at(m, (p.x, p.y-.006, p.z), .016, .012, O79_BONE)


def o79_ice_wall(m, R, w, h, gap):
    """Parete sopravento: blocchi di ghiaccio segati, neve pressata nelle fughe, una lastra chiara da cui passa il blu."""
    t0, t1, j0, j1 = gap
    K = 7
    d = h/K
    with tint(m, '#3C86B8'):
        for a, b, z0, z1 in ((0, w, 0, j0*d), (0, w, j1*d, h), (0, t0, j0*d, j1*d), (t1, w, j0*d, j1*d)):
            quad(m, [(a, .05, z0), (b, .05, z0), (b, .05, z1), (a, .05, z1)], PLASTER, .85)
    for j in range(K):
        for a, b in (((0, t0), (t1, w)) if j0 <= j < j1 else ((0, w),)):
            n = max(1, round((b-a)/.62))
            e = [a]+[lerp(a, b, (i+(.5 if j % 2 and n > 2 else 0)+R.uniform(-.08, .08))/n) for i in range(1, n)]+[b]
            for p, q in zip(e, e[1:]):
                with icy(m):
                    soft(m, ((p+q)/2, .045+R.uniform(-.012, .012), d*j), (q-p-.012, .26, d-.010), R.choice(O79_ICE), 11, .014, 16, 8, dark=.80)
    for j in range(1, K):                                                                             # neve nelle fughe
        x = R.uniform(0, .6)
        while x < w-.4:
            L = R.uniform(.35, 1.1)
            if not (j0 <= j <= j1 and x+L > t0 and x < t1):
                frost(m, R, (x, d*j), (min(w-.05, x+L), d*j), 10, .040, -.085)
            x += L+R.uniform(1.0, 2.6)
    z0, z1 = j0*d, j1*d
    with put(m, (t0+t1)/2, .10, z0):
        WINDOWS.append((m.M.copy(), t1-t0, z1-z0))
        o = getattr(m, 'sky', False)
        m.sky = True

        def col(u, v):
            k = n3((u*4, v*3, 1), 1.)+.5*n3((u*11, v*8, 4), 1.)
            c = o79_mix(o79_mix('#1E6CB0', '#6CCCF0', v*.8+.25+.5*k), '#58E8B8', .35*max(0, math.sin(u*5+v*2)))
            return o79_mix(c, '#F2FCFF', .8 if abs(u*1.3-v*.5-.42+.03*math.sin(v*14)) < .008 and v < .7 else 0)
        with glow(m, '#FFFFFF'):
            o79_sheet(m, lambda u, v: Vector(((t1-t0)*(u-.5), .012*math.sin(u*9)*math.sin(v*7), (z1-z0)*v)), 64, 40, col, (0, -3, 0), False)
        m.sky = o
    for z, r in ((z0-.02, .055), (z1+.04, .065)):
        pole(m, R, (t0-.22, -.085, z), (t1+.22, -.085, z+.01), r, O79_LOG, .12)
    for z in (z0-.02, z1+.04):
        for x in (t0-.16, t1+.16):
            o79_lash(m, (x, -.085, z), .078, (1, 0, 0), 3, .012)


def o79_shell(rm, R, F):
    """Muri, pali e legature."""
    X, Y, h = O79_X, O79_Y, O79_H
    PT = dict(WallBack=(.12, 2.62, 4.78, 6.42, 8.28), WallFront=(.12, 2.35, 4.45, 5.95, 7.60, 8.28), WallRight=(.18, 1.80, 3.40, 5.00, 6.62), WallLeft=(.18, 1.80, 3.40, 5.00, 6.62))
    for g, (x, y, rz, w) in F.items():
        m = rm.g[g]
        door_ = ((X+2.5, .80),) if g == 'WallFront' else ()
        with put(m, x, y, 0, rz):
            if g == 'WallLeft':
                o79_ice_wall(m, R, w, h, (2.02, 3.18, 3, 5))
            else:
                o79_boards(m, R, w, h, .45, g in ('WallBack', 'WallFront'))
                o79_sods(m, R, w, .52, door_)
                for z in (1.42,):                                                                     # corrente a mezza altezza, a tratti fra porta e pali
                    for a, b in (((0, w),) if g != 'WallFront' else ((0, 5.88), (7.6, w))):
                        pole(m, R, (a+.02, -.075, z), (b-.02, -.075, z+.02), .045, O79_LOGD, .14)
            for t in PT[g]:
                pole(m, R, (t, -.10, -.02), (t+R.uniform(-.03, .03), -.10, h), .100, O79_LOG, .18, .088)
                o79_lash(m, (t, -.10, h-.08), .118, (0, 0, 1), 4, .014)
                if g != 'WallLeft':
                    o79_lash(m, (t, -.10, 1.43), .112, (0, 0, 1), 3, .012)
            pole(m, R, (-.05, -.12, h-.02), (w+.05, -.12, h), .100, O79_LOG, .16)
            if g == 'WallBack':
                o79_hide_panel(m, R, 3.70, .72, 1.90, 2.45, 2)
                o79_hide_panel(m, R, 1.36, 1.02, 2.10, 2.42, 7)
                o79_hide_panel(m, R, 7.35, 1.02, 1.55, 2.40, 4)
            for _ in range(3):
                q = R.uniform(.3, w-.9)
                frost(m, R, (q, h-.10), (q+R.uniform(.3, .6), h-.10), 10, .05, -.22)
            if door_:
                door_in(m, R, door_[0][0], 1.12, 2.08, '#8A9A9E', False, O79_LOG)
                bank(m, R, (door_[0][0]-.52, .015), (door_[0][0]+.50, .015), .07, SNOW_, -.13)


def o79_floor(rm, R):
    """Assito grigio posato sul ghiaccio, interrotto dalla botola."""
    b = rm.g['Base']
    X, Y = O79_X, O79_Y
    x0, x1, y0, y1 = O79_HOLE
    for f in (rect_poly(-X, X, y1, Y), rect_poly(-X, X, -Y, y0), rect_poly(-X, x0, y0, y1), rect_poly(x1, X, y0, y1)):
        fl_planks(b, R, f, .24, ('#A2A29C', '#8E908C', '#B0AEA4', '#7E8080', '#989488'), 'x', 0., (1.5, 2.9))
    k = len(b.f)
    rim(rm, R, rect_poly(-X, X, -Y, Y), None, '#7E8486')
    drop = [i for i in range(k, len(b.f)) if len(b.f[i]) == 4 and all(abs((b.M.inverted() @ Vector(b.v[j])).z+.045) < .002 for j in b.f[i])]
    for i in drop:                                                                                    # il fondo unico del bordo passa sotto l'acqua: qui il pavimento e' aperto
        for j in b.f[i]:
            b.v[j] = Vector((max(x0, min(x1, b.v[j].x)), max(y0, min(y1, b.v[j].y)), -1.30))
    e = .18
    for f in ((-X-e, x0-.02, -Y-e, Y+e), (x1+.02, X+e, -Y-e, Y+e), (x0-.02, x1+.02, -Y-e, y0-.02), (x0-.02, x1+.02, y1+.02, Y+e)):
        o79_face(b, [(f[0], f[2], -.045), (f[1], f[2], -.045), (f[1], f[3], -.045), (f[0], f[3], -.045)], '#4A443E', (0, 0, 9))


def p_o79_hatch(R):
    """Botola nel ghiaccio: orlo di tronchi, pareti di ghiaccio blu, cristalli, acqua illuminata, scaletta, pali con doppia corda, sportello alzato."""
    mb = MB()
    X0, X1, Y0, Y1 = O79_HOLE
    cx, cy = (X0+X1)/2, (Y0+Y1)/2
    a, b, dep = (X1-X0)/2, (Y1-Y0)/2, 1.12
    A, D = hx('#D6F2F8'), hx('#1A6CB4')
    for x, y, rz, w in ((0, b, 0, 2*a), (a, 0, -90, 2*b), (0, -b, 180, 2*a), (-a, 0, 90, 2*b)):       # quattro pareti di ghiaccio tagliato
        with put(mb, x, y, 0, rz), icy(mb):
            f = lambda u, v: Vector((w*(u-.5)*1.02, .05-.10*abs(n3((u*3.1, v*2.4, x*3+y), 1.1))*math.sin(math.pi*min(1, v*1.1)), lerp(.02, -dep, v)))
            o79_sheet(mb, f, 26, 18, lambda u, v: tuple(q*(.90+.30*n3((u*5, v*5, x+y*2), 1.3)) for q in o79_mix(A, D, v*1.05)), (0, -3, -.5), False)
    with icy(mb):                                                                                     # cristalli che sporgono dalle pareti
        for i in range(17):
            t = R.random()
            s = R.choice((-1, 1))
            x, y = ((s*(a-.02), lerp(-b*.8, b*.4, t)) if i % 2 else (lerp(-a*.85, a*.85, t), -b+.03))
            r, L = R.uniform(.045, .085), R.uniform(.20, .42)
            z = R.uniform(-.92, -.45)
            q = Vector((-x*.30+R.uniform(-.1, .1), -y*.30+R.uniform(-.05, .1), 1)).normalized()*L
            o, l = o79_axis(mb, (x, y, z), Vector((x, y, z))+q)
            with tint(mb, R.choice(('#A8E8F8', '#78D0F0', '#D2F6FC', '#5CBCE8'))):
                P = [(r*math.cos(1.0472*j), r*math.sin(1.0472*j)) for j in range(6)]
                for j in range(6):
                    p, n = P[j], P[(j+1) % 6]
                    mb.add([(*p, 0), (*n, 0), (*n, l*.86), (*p, l*.86)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.72, .72, 1.05, 1.05], smooth=False)
                    mb.add([(*p, l*.86), (*n, l*.86), (r*.12, 0, l)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.05, 1.05, 1.2], smooth=False)
            mb.M = o
    with glow(mb, '#FFFFFF'):                                                                         # l'acqua: il giorno passa sotto il ghiaccio
        def wat(u, v):
            k = abs(n3((u*4.6, v*3.6, 3), 1.))+.5*abs(n3((u*10, v*8, 8), 1.))
            c = o79_mix('#0E62A4', '#2AB0E0', .15+1.5*k)
            return o79_mix(c, '#D8FAFF', .9*max(0, 1-k*13))
        o79_sheet(mb, lambda u, v: Vector((2.1*a*(u-.5), 2.1*b*(v-.5), -.86+.010*math.sin(u*17+v*9))), 36, 28, wat, (0, 0, 3), False)
    for i in range(9):                                                                                # lastrine di ghiaccio a galla
        x, y = R.uniform(-a*.8, a*.8), R.uniform(-b*.8, b*.3)
        with icy(mb):
            soft(mb, (x, y, -.875), (R.uniform(.12, .26), R.uniform(.10, .20), .05), R.choice(('#E2F6FA', '#C4EAF4')), 3.4, .2, 12, 6)
    for s in (-1, 1):                                                                                 # orlo di tronchi incrociati
        pole(mb, R, (-a-.26, s*(b+.07), .065), (a+.26, s*(b+.07), .070), .085, O79_LOG, .14)
        pole(mb, R, (s*(a+.07), -b-.24, .095), (s*(a+.07), b+.24, .100), .080, O79_LOG, .14)
        for q in (-1, 1):
            o79_lash(mb, (s*(a+.07), q*(b+.07), .10), .105, (0, 1, 0), 4, .013)
    P = [(s*(a+.10), q*(b+.10)) for s, q in ((-1, 1), (-1, -1), (1, -1), (1, 1))]
    for x, y in P:                                                                                    # pali del parapetto con pomo d'osso
        pole(mb, R, (x, y, 0), (x, y, .90), .044, O79_LOGD, .12)
        soft(mb, (x, y, .885), (.10, .10, .085), O79_BONE, 2.2, .08, 12, 8)
        for z in (.48, .80):
            o79_lash(mb, (x, y, z), .052, (0, 0, 1), 3, .011)
    for (x, y), (u, v) in zip(P, P[1:]):                                                              # doppia corda su tre lati
        for z, sg in ((.48, .07), (.80, .05)):
            tube(mb, [(x, y, z), (lerp(x, u, .5), lerp(y, v, .5), z-sg), (u, v, z)], .017, col=ROPE, n=8, reg=THATCH, k=8)
    o79_strap(mb, [(P[0][0], P[0][1]+.05, .80), (0, P[0][1]+.07, .72), (P[3][0], P[3][1]+.05, .80)], .055, side=(0, 0, 1), k=9)   # dal lato della scala una correggia rossa che si sgancia
    x, y, z = P[3][0], P[3][1]+.06, .80
    ring_rod(mb, (x, y, z), .030, .008, O79_IRON, 14, 'y')
    for s in (-1, 1):                                                                                 # scaletta, appoggiata al bordo
        pole(mb, R, (.24+s*.19, b-.30, -1.06), (.24+s*.17, b+.01, .62), .034, O79_LOG, .10)
    for i in range(5):
        t = (i+.45)/5.6
        yy, zz = lerp(b-.30, b+.01, t), lerp(-1.06, .62, t)
        o79_bone(mb, (.24-.22, yy-.03, zz), (.24+.22, yy-.03, zz), .026)
        for s in (-1, 1):
            o79_lash(mb, (.24+s*.18, yy-.01, zz), .044, (0, .2, 1), 2, .009)
    x, y = P[1]                                                                                       # canna fissa: bacchetta elastica, campanello d'osso, lenza nell'acqua
    tube(mb, [(x, y, .55), (x+.03, y+.02, .95), (x+.18, y+.12, 1.24), (x+.42, y+.30, 1.30)], .015, .006, '#B08A5C', 8, W_PAINT[1], 6)
    o79_lash(mb, (x, y, .62), .050, (0, 0, 1), 4, .008, O79_RED)
    tube(mb, [(x+.42, y+.30, 1.30), (x+.43, y+.31, .2), (x+.43, y+.32, -.86)], .0035, col='#EDE4CC', n=5, reg=PLASTER)
    turn(mb, [(.034, 0, .8), (.036, .010, 1), (.026, .045, 1), (.012, .062, 1), (0, .066, .9)], O79_BONE, (x+.33, y+.24, 1.185), PLASTER, 14)
    tube(mb, [(x+.33, y+.24, 1.25), (x+.33, y+.24, 1.30)], .004, col=O79_RED, n=5, reg=PLASTER)
    with put(mb, -.10, -b-.30, .02, 0, -12):                                                          # sportello alzato contro il muro di fronte
        for i in range(5):
            box(mb, R, (-.50+.25*i, 0, .55), (.24, .045, 1.10), R.choice(O79_GREY), 2, bev=.010)
        for z in (.22, .88):
            pole(mb, R, (-.60, .05, z), (.60, .05, z), .032, O79_LOGD, .10)
        o79_strap(mb, [(-.10, .04, .90), (-.05, .10, 1.0), (.05, .10, 1.0), (.10, .04, .90)], .04, side=(0, .4, 1), holes=False)
    return mb


def p_o79_hoist(R, L=1.15):
    """Paranco della botola: bozzello di legno e osso appeso alla trave, gancio di ferro; origine alla trave."""
    mb = MB()
    o79_lash(mb, (0, 0, .02), .125, (0, 1, 0), 5, .014)
    tube(mb, [(0, 0, -.10), (0, 0, -.20)], .014, col=ROPE, n=7, reg=THATCH)
    for s in (-1, 1):
        o79_plate(mb, [(-.055, -.42), (.055, -.42), (.080, -.32), (.060, -.20), (-.060, -.20), (-.080, -.32)], .024, O79_LOG, s*.045)
    turn_y_at(mb, (0, .0, -.31), .066, .05, O79_BONE)
    turn_y_at(mb, (0, -.060, -.31), .020, .016, O79_IRON)
    tube(mb, [(-.068, 0, -L+.12), (-.068, 0, -.5), (-.060, 0, -.28), (0, 0, -.240), (.060, 0, -.28), (.10, .02, -.6), (.30, .10, -1.25), (.62, .44, -1.98)], .013, col=ROPE, n=7, reg=THATCH, k=7)
    o79_lash(mb, (-.068, 0, -L+.10), .022, (0, 0, 1), 5, .008, O79_RED)
    tube(mb, [(-.068, 0, -L+.12), (-.068, 0, -L+.02), (-.010, 0, -L-.05), (-.028, 0, -L-.13), (-.10, 0, -L-.13), (-.135, 0, -L-.06)], .017, .008, O79_IRON, 10, PLASTER, 7)
    return mb


def o79_runner(mb, R, y, col, shoe=1., rz=0):
    """Pattino di legno piegato a vapore, con la suola di osso fissata a pioli."""
    P = [(-1.30, y, .44), (-1.24, y, .22), (-1.04, y, .05), (-.70, y, .0), (0, y, -.004), (.70, y, .0), (1.02, y, .07), (1.24, y, .28), (1.32, y, .55), (1.22, y, .78), (1.02, y, .84)]
    tube(mb, P, .040, .030, col, 12, W_PAINT[1], 5, .05)
    n = 9
    for i in range(n):
        x = -.92+.225*i
        if (i+.5)/n <= shoe:
            box(mb, R, (x, y, -.043+(.045 if i == 0 else .0)), (.215, .060, .022), O79_BONE, 0, Matrix.Rotation(.30 if i == 0 else 0, 4, 'Y'), .005)
            for q in (-.06, .06):
                turn_y_at(mb, (x+q, y-.030, -.040), .007, .008, '#7A5A40') if i else None


def p_o79_sled(R):
    """La slitta in costruzione sui cavalletti: un fianco finito e legato di rosso, l'altro ancora con la corda da tiro e il bastone che lo stringe."""
    mb = MB()
    for x in (-.66, .66):                                                                             # cavalletti
        pole(mb, R, (x, -.60, .47), (x, .60, .47), .062, O79_LOGD, .16)
        for s in (-1, 1):
            for q in (-1, 1):
                pole(mb, R, (x+q*.22, s*.50, 0), (x+q*.02, s*.40, .46), .036, O79_LOG, .14)
            pole(mb, R, (x-.17, s*.475, .13), (x+.17, s*.475, .13), .024, O79_LOG, .10)
            o79_lash(mb, (x, s*.41, .43), .075, (0, 1, 0), 3, .012)
    with put(mb, 0, 0, .585):
        o79_runner(mb, R, -.36, O79_NEW[0], 1.)
        o79_runner(mb, R, .36, O79_NEW[2], .56)
        XS = (-.92, -.46, 0, .46, .90)
        for i, x in enumerate(XS):
            for s in (-1, 1):
                pole(mb, R, (x, s*.36, .02), (x, s*.335, .34), .024, O79_NEW[(i+s) % 3], .10)
            box(mb, R, (x, 0, .345), (.075, .80, .036), O79_NEW[(i*2) % 3], 1, bev=.010)
            for s in (-1, 1):
                done = s < 0 or i < 2
                o79_lash(mb, (x, s*.345, .335), .048, (.35, 0, 1), 4 if done else 2, .010, O79_RED if done else ROPE)
                if done:
                    o79_lash(mb, (x, s*.36, .03), .050, (1, 0, 0), 3, .009, O79_RED)
        for s in (-1, 1):                                                                             # correnti di sponda e montanti dietro
            pole(mb, R, (-1.20, s*.335, .375), (1.04, s*.335, .375), .026, O79_NEW[1], .10)
            tube(mb, [(-.92, s*.335, .10), (-.98, s*.335, .44), (-1.10, s*.33, .78), (-1.30, s*.31, .98)], .026, .021, O79_NEW[0], 10, W_PAINT[1], 6)
            o79_lash(mb, (-.985, s*.335, .39), .045, (0, 0, 1), 4, .009, O79_RED)
        tube(mb, [(-1.29, -.40, .975), (-1.315, 0, .995), (-1.29, .40, .975)], .024, col=O79_NEW[1], n=10, reg=W_PAINT[1], k=5)
        for s in (-1, 1):
            o79_lash(mb, (-1.29, s*.31, .975), .036, (0, 1, 0), 4, .008, O79_RED)
        pole(mb, R, (1.06, -.42, .835), (1.06, .42, .835), .024, O79_NEW[1], .08)
        for i, y in enumerate((-.255, -.130, 0.)):                                                    # piano: tre stecche fissate, una ancora di traverso
            box(mb, R, (-.02, y, .380), (2.02, .105, .022), O79_NEW[i], 0, bev=.007)
            for x in XS:
                turn(mb, [(.010, 0, 1), (.009, .006, 1), (0, .008, 1)], '#7A5A40', (x, y, .390), PLASTER, 7)
        with put(mb, .22, .20, .402, 17):
            box(mb, R, (0, 0, 0), (1.55, .100, .022), O79_NEW[1], 0, bev=.007)
        for z in (.50, .53):                                                                          # torchio di corda fra le punte, col bastone che la stringe
            tube(mb, [(1.295, -.36, z), (1.30, -.05, z+.010*(1 if z > .51 else -1)), (1.30, .05, z-.010*(1 if z > .51 else -1)), (1.295, .36, z)], .011, col=ROPE, n=7, reg=THATCH, k=6)
        o79_lash(mb, (1.30, 0, .515), .024, (0, 1, 0), 6, .010)
        rod(mb, (1.30, .01, .33), (1.30, -.01, .72), .015, O79_LOGD, n=8, reg=W_PAINT[1])
        # la correggia lunga srotolata sul piano e fino a terra
        o79_strap(mb, [(-.62, -.10, .405), (-.30, -.20, .408), (.05, -.10, .408), (.28, -.26, .412), (.34, -.42, .36), (.36, -.46, .05), (.33, -.47, -.35), (.38, -.60, -.560), (.60, -.78, -.572), (.86, -.70, -.572)], .050, side=(.55, 1, 0), k=8)
        A = o79_skin_col(('#4E7494', '#6A90AC', '#34526E'), 5, 3.)                                        # panno azzurro buttato sul corrente
        k2 = lambda v: (.30*min(1, v/.55), max(0, v-.55)*.62)
        o79_sheet(mb, lambda u, v: Vector((.66+.30*(u-.5)*(1+.12*v)+.02*math.sin(v*6), -.10-k2(v)[0]-.035*math.sin(min(1.57, k2(v)[1]*22)), .408+.008*math.sin(u*14)*v-k2(v)[1]-.012*math.sin(u*19)*(v > .55)*0)), 22, 22, A, both_=.004)
        prop(mb, 'mallet', 'o79_mazzuolo', lambda m, Q: o79_mallet(m, Q), -.62, .02, .394, 35)
        prop(mb, 'tankard', 'o79_tazza', lambda m, Q: mug(m, 0, 0, 0, '#6A7E86', 1.05), .20, -.06, .394, 70)
    return mb


def o79_mallet(m, Q):
    """Mazzuolo: testa di vertebra di balena, manico legato di rosso."""
    rod(m, (-.17, 0, .030), (.06, 0, .038), .013, '#9A7650', .012, 9, W_PAINT[1])
    soft(m, (.09, 0, 0), (.085, .15, .080), O79_BONE, 4, .08, 16, 10)
    o79_lash(m, (.028, 0, .038), .018, (1, 0, 0), 3, .006, O79_RED)


def o79_adze(m, Q):
    """Ascia da lisciare: manico curvo e lama traversa."""
    tube(m, [(-.20, 0, .016), (-.05, .02, .016), (.10, .01, .020), (.17, -.01, .045)], .015, .017, '#A07C54', 9, W_PAINT[1], 5)
    with put(m, .17, -.01, .030, 0, 0, 62):
        box(m, Q, (0, 0, .02), (.035, .065, .15), O79_IRON, 2, bev=.006)
    o79_lash(m, (.165, -.01, .044), .024, (1, 0, .4), 4, .006, O79_RED)


def o79_ulu(m, Q):
    """Raschietto a mezzaluna col manico d'osso."""
    P = [(.085*math.cos(a), .075-.080*math.sin(a)) for a in (math.pi*i/10 for i in range(11))]
    with put(m, 0, 0, .004, 0, 90):
        o79_plate(m, P[::-1], .005, '#8E9CA4')
        rod(m, (-.055, 0, .092), (.055, 0, .092), .014, O79_BONE)


def p_o79_hide_tent(R, w=1.35, d=1.10, H=1.62):
    """Telaio a tenda: due cavalle legate in cima, la pelle di foca gettata sul colmo e tirata ai correnti con le corde."""
    mb = MB()
    for s in (-1, 1):
        x = s*w/2
        for q in (-1, 1):
            pole(mb, R, (x, q*d/2, 0), (x, -q*.13, H+.18), .046, O79_LOG, .16, .036)
        pole(mb, R, (x, -d/2+.02, .26), (x, d/2-.02, .26), .032, O79_LOGD, .14)
        o79_lash(mb, (x, 0, H-.02), .080, (1, 0, 0), 5, .014)
        for q in (-1, 1):
            o79_lash(mb, (x, q*(d/2-.10), .26), .058, (0, 1, 0), 3, .011)
    pole(mb, R, (-w/2-.20, 0, H-.03), (w/2+.20, 0, H-.01), .044, O79_LOG, .12)
    for q in (-1, 1):
        pole(mb, R, (-w/2-.12, q*(d/2-.10), .33), (w/2+.12, q*(d/2-.10), .34), .034, O79_LOG, .14)

    def f(u, v):                                                                                      # v: orlo davanti 0, colmo .5, orlo dietro 1
        q = -1 if v < .5 else 1
        k = abs(v-.5)*2
        e = .5+.5*math.cos(u*4*2*math.pi)                                                             # quattro lobi tirati dalle corde
        k2 = k*(.80+.115*e if q < 0 else .62+.10*e)
        nx = (u-.5)*(w-.16)*(1-.13*math.sin(math.pi*min(1, k*1.05)))
        return Vector((nx, q*(.02+k2*(d/2-.115)), H+.018-k2*(H-.31)-.030*math.sin(math.pi*k)*(1+.5*math.sin(u*6.28))+(-.035*math.sin(math.pi*u))*(1-k)**3+.006*math.sin(u*31)*k))
    A = o79_skin_col(('#E4D2B0', '#C4A47A', '#9A7650'), 3, 2.2)

    def col(u, v):
        c = A(u, v)
        if abs(u-.40-.03*math.sin(v*9)) < .010 or (abs(v-.27) < .006 and u > .4):                      # cuciture della pelle
            c = tuple(q*.66 for q in c)
        return c
    o79_sheet(mb, f, 52, 46, col, both_=.004)
    for q, v in ((-1, 0.), (1, 1.)):                                                                  # corde ai correnti
        for i in range(5):
            u = max(.02, min(.98, i/4))
            p = f(u, v)
            b = Vector((p.x*1.04, q*(d/2-.10), .335))
            tube(mb, [p+Vector((0, 0, .03)), (p+b)/2+Vector((0, 0, .01)), b], .0065, col=ROPE, n=6, reg=THATCH, k=3)
            o79_lash(mb, b, .042, (1, 0, 0), 3, .008)
    for i in range(9):                                                                                # punti grossi lungo la cucitura
        v = .06+.045*i
        p = f(.40+.03*math.sin(v*9), v)
        rod(mb, tuple(p+Vector((-.020, -.012, .004))), tuple(p+Vector((.020, -.012, -.004))), .0035, O79_RED, n=5)
    prop(mb, 'tool', 'o79_raschietto', o79_ulu, -.28, -.78, .008, 25)
    return mb


def o79_harpoon(mb, R, x, y, L, kind, lean=0.):
    """Arpione intero: asta, avanzasta d'osso, testa a barbe di ferro, correggia rossa, cavo arrotolato a meta'."""
    with put(mb, x, y, .03, 0, 0, lean):
        z = L-.52
        rod(mb, (0, 0, 0), (0, 0, z), .019, R.choice(('#A9865C', '#96744E', '#B8956A')), .017, 10, W_PAINT[1])
        turn(mb, [(0, -.02, .7), (.016, 0, .9), (.021, .05, 1)], O79_BONE, (0, 0, 0), PLASTER, 9)
        rod(mb, (0, 0, z-.02), (0, 0, z+.20), .015, O79_BONE, .011, 10)
        o79_lash(mb, (0, 0, z-.03), .022, (0, 0, 1), 6, .007, O79_RED if kind % 2 == 0 else ROPE)
        o79_lash(mb, (0, 0, z+.18), .015, (0, 0, 1), 4, .005)
        b = z+.19
        S = (((0, 0), (.020, .06), (.060, .03), (.036, .15), (.052, .13), (0, .33), (-.052, .13), (-.036, .15), (-.060, .03), (-.020, .06)),
             ((-.012, 0), (.012, 0), (.014, .10), (.050, .08), (.016, .18), (.040, .165), (0, .34), (-.012, .20)),
             ((0, 0), (.042, .12), (.030, .22), (0, .33), (-.030, .22), (-.042, .12)))[kind % 3]
        o79_plate(mb, [(p, b+q) for p, q in S], .012, O79_IRON)
        rod(mb, (0, 0, b), (0, 0, b+.26), .009, '#7E8C94', .003, 6)
        if kind in (0, 4):
            for i in range(4):
                o79_loop(mb, (.0+.004*i, -.030-.006*i, z*.52-.015*i), .075+.004*(i % 2), .0065, ROPE, 'y', 14)
            o79_lash(mb, (0, -.012, z*.52+.075), .026, (0, 0, 1), 3, .006, O79_RED)


def p_o79_harpoon_rack(R, w=1.75):
    """Rastrelliera del concept: undici arpioni in piedi fra due correnti con pioli d'osso, ceppo a terra con gli incavi."""
    mb = MB()
    pole(mb, R, (-w/2, -.17, .05), (w/2, -.17, .05), .062, O79_LOGD, .14)
    for z, y in ((.70, -.085), (1.62, -.085)):
        pole(mb, R, (-w/2-.05, y, z), (w/2+.05, y, z+.01), .040, O79_LOG, .12)
        for x in (-w/2+.05, 0, w/2-.05):
            o79_lash(mb, (x, y, z), .050, (1, 0, 0), 4, .011)
    n = 11
    for i in range(n):
        x = lerp(-w/2+.10, w/2-.10, i/(n-1))
        o79_harpoon(mb, R, x, -.175, 2.12+.16*math.sin(i*2.1)+.10*math.sin(math.pi*i/(n-1)), (0, 1, 2, 3, 5, 4, 1, 2, 0, 3, 1)[i], R.uniform(-.8, .8))
        for z in (.70, 1.62):
            rod(mb, (x+.055, -.09, z+.01), (x+.060, -.225, z+.045), .010, O79_BONE, .008, 7)
    for z in (.76, 1.68):                                                                             # correggia che li ferma davanti
        o79_strap(mb, [(-w/2-.02, -.10, z)]+[(lerp(-w/2, w/2, (i+.5)/6), -.212-.010*(i % 2), z-.02) for i in range(6)]+[(w/2+.02, -.10, z)], .034, side=(0, 0, 1), k=5)
    return mb


def p_o79_bone_bench(R, w=2.10, d=.68, h=.82):
    """Banco dei lavori d'osso: piano spesso di deriva su gambe di ceppo, incudine piccola, morsa di legno, trapano ad arco, ossi in lavorazione, lampada."""
    mb = MB()
    for i in range(3):
        box(mb, R, (R.uniform(-.02, .02), -d*(i+.5)/3, h-.045), (w+R.uniform(-.05, .05), d/3-.008, .09), O79_GREY[(i*2) % 5], 0, bev=.018)
    for sx in (-1, 1):
        for y in (-.12, -d+.13):
            tube(mb, [(sx*(w/2-.10), y, 0), (sx*(w/2-.17), y, .18), (sx*(w/2-.20), y, h*.55), (sx*(w/2-.15), y, h-.08)], .098, .078, O79_LOG, 12, W_PAINT[1], 5, .10)
        pole(mb, R, (sx*(w/2-.17), -.08, .24), (sx*(w/2-.17), -d+.08, .24), .038, O79_LOGD, .12)
    box(mb, R, (0, -d/2, .285), (w-.34, d-.16, .04), O79_GREY[1], 0, bev=.010)
    for i, (x, c) in enumerate(((-.62, '#A89878'), (.02, '#8E6E4C'), (.60, '#A89878'))):                # sul ripiano sotto: ceste di ossi, legno e raschiature
        merge(mb, p_basket(R, .20, .20), x, -d/2, .305)
        for j in range(8):
            a = R.uniform(0, 6.28)
            q = Vector((x+.09*math.cos(a), -d/2+.09*math.sin(a), .42))
            if i == 1:
                rod(mb, tuple(q), tuple(q+Vector((.05*math.sin(a), .04*math.cos(a), .16))), .012, R.choice(O79_NEW), n=6, reg=W_PAINT[1])
            else:
                o79_bone(mb, tuple(q), tuple(q+Vector((.06*math.sin(a), .05*math.cos(a), .15))), .015)
    with put(mb, -.52, -.30, h):                                                                      # incudine su ceppo
        soft(mb, (0, 0, -.004), (.34, .26, .10), O79_LOGD, 6, .05, 20, 8, W_PAINT[1])
        soft(mb, (0, 0, .088), (.20, .13, .045), '#46525A', 7, .02, 16, 6)
        soft(mb, (0, 0, .120), (.11, .085, .07), '#46525A', 5, .02, 14, 6)
        soft(mb, (.01, 0, .178), (.25, .105, .060), '#56636C', 8, .02, 18, 8, dark=.8)
        rod(mb, (.12, 0, .212), (.235, 0, .218), .038, '#56636C', .006, 12)
    with put(mb, .16, -.44, h, 18):                                                                   # morsa a cuneo con l'osso mezzo intagliato
        for s in (-1, 1):
            box(mb, R, (0, s*.045, .035), (.20, .050, .075), O79_NEW[1], 0, bev=.010)
        o79_bone(mb, (-.18, 0, .085), (.20, 0, .092), .027)
        for i in range(5):
            o79_loop(mb, (-.03+.022*i, 0, .089), .0185, .0025, '#8A5A3A', 'x', 10, 4)
        o79_lash(mb, (-.075, 0, .040), .062, (1, 0, 0), 3, .008, O79_RED)
    with put(mb, .18, -.20, h, -12):                                                                  # trapano ad arco
        tube(mb, [(-.22, 0, .014), (-.08, .05, .016), (.10, .05, .016), (.24, 0, .014)], .012, .010, O79_BONE, 9, PLASTER, 5)
        tube(mb, [(-.22, 0, .016), (0, -.012, .040), (.24, 0, .016)], .003, col=O79_RED, n=5, reg=PLASTER)
        rod(mb, (.0, -.13, .018), (.0, .13, .028), .010, '#A07C54', n=8, reg=W_PAINT[1])
        rod(mb, (.0, -.20, .015), (.0, -.13, .018), .003, O79_IRON, .007, 7)
    for i in range(6):                                                                                # punte finite, in fila per misura
        with put(mb, -.18+.060*i, -.60, h+.006, 4*i-8, 90):
            o79_plate(mb, [(0, 0), (.012, .03), (.024, .02), (.012, .09-.004*i), (0, .15-.006*i), (-.012, .09-.004*i), (-.024, .02), (-.012, .03)], .008, O79_BONE)
    curls(mb, R, .05, -.36, h, .60, 26, '#EEE2C6')
    o79_seal_lamp(mb, R, .74, -.24, h, 14, 1.15)
    for p, q, r in (((.42, -.58, h+.022), (.80, -.50, h+.020), .024), ((-.94, -.46, h+.022), (-.74, -.60, h+.022), .020), ((-.96, -.16, h+.026), (-.78, -.34, h+.026), .026)):
        o79_bone(mb, p, q, r)
    prop(mb, 'knife', 'o79_coltello', o79_knife, .02, -.58, h+.004, 160)
    prop(mb, 'toy', 'o79_foca', o79_seal_toy, .52, -.40, h+.002, 205)
    return mb


def o79_knife(m, Q):
    """Coltello corto da intaglio, manico d'osso inciso."""
    rod(m, (-.10, 0, .012), (0, 0, .012), .012, O79_BONE, .010, 9)
    with put(m, 0, 0, .012, 0, 90):
        o79_plate(m, [(0, -.009), (.09, -.009), (.12, .012), (.08, .010), (0, .010)], .004, '#9AA8B0')
    o79_lash(m, (-.012, 0, .012), .013, (1, 0, 0), 2, .004, O79_RED)


def o79_seal_toy(m, Q):
    """Piccola foca d'osso appena finita."""
    turn_ = [(-.075, 0, .014, .010), (-.045, 0, .022, .020), (0, 0, .028, .027), (.040, 0, .034, .022), (.062, 0, .048, .017), (.082, 0, .050, .010)]
    o79_sheet(m, lambda u, v: (lambda t, a: (lambda i, f: Vector((lerp(turn_[i][0], turn_[i+1][0], f), lerp(turn_[i][3], turn_[i+1][3], f)*math.cos(a), lerp(turn_[i][2], turn_[i+1][2], f)+lerp(turn_[i][3], turn_[i+1][3], f)*math.sin(a))))(min(4, int(t)), t-min(4, int(t))))(5*u, 6.2832*v), 20, 14, lambda u, v: hx('#F0E6CC'), (0, -5, 0))
    soft(m, (.083, 0, .044), (.016, .020, .014), '#C8B48C', 2, 0, 8, 6)
    for s in (-1, 1):
        soft(m, (.018, s*.030, .002), (.040, .030, .010), '#E6DABD', 2.4, .05, 10, 6)
        soft(m, (-.088, s*.012, .010), (.040, .020, .008), '#E6DABD', 2.4, .05, 10, 6)


def p_o79_bone_shelf(R, w=1.80):
    """Mensola dei pezzi: sopra ossa e vertebre, sotto una fila di pioli con ossi scelti per misura."""
    mb = MB()
    box(mb, R, (0, -.11, .0), (w, .22, .040), O79_GREY[2], 0, bev=.010)
    for s in (-1, 1):
        curve_seg(mb, R, (s*(w/2-.16), -.02, -.24), (s*(w/2-.16), -.10, -.17), (s*(w/2-.16), -.19, -.02), (.035, .035), O79_LOGD)
    pole(mb, R, (-w/2, -.035, -.13), (w/2, -.035, -.13), .024, O79_LOG, .10)
    n = 9
    for i in range(n):
        x = lerp(-w/2+.10, w/2-.10, i/(n-1))
        rod(mb, (x, -.02, -.13), (x, -.10, -.115), .009, O79_LOGD, n=6)
        L = .30-.018*i+.03*(i % 2)
        if i in (3, 7):                                                                               # due matasse di tendine
            for j in range(4):
                tube(mb, [(x-.03, -.085, -.13), (x-.045+.01*j, -.09, -.30), (x+.005*j, -.09, -.36-.01*j), (x+.045-.01*j, -.09, -.28), (x+.03, -.085, -.13)], .005, col='#D9C49A', n=5, reg=THATCH, k=4)
        else:
            tube(mb, [(x, -.09, -.105), (x, -.095, -.16)], .005, col=ROPE, n=5, reg=PLASTER)
            o79_bone(mb, (x, -.092, -.17), (x+R.uniform(-.015, .015), -.092, -.17-L), .024)
    for i in range(5):                                                                                # vertebre
        x = -w/2+.16+.17*i
        s = 1.15-.10*i
        with put(mb, x, -.11, .020, R.uniform(-20, 20), 0, 0, s):
            turn(mb, [(0, 0, .7), (.045, 0, .8), (.036, .035, .95), (.036, .055, 1), (.047, .090, 1), (.034, .096, .9), (0, .088, .7)], O79_BONE, reg=PLASTER, n=14)
            for a in (0, 120, 240):
                q = math.radians(a+90)
                tube(mb, [(.03*math.cos(q), .03*math.sin(q), .05), (.085*math.cos(q), .070*math.sin(q), .065), (.115*math.cos(q), .085*math.sin(q), .085)], .014, .006, O79_BONE, 7, PLASTER, 3)
    for i in range(3):
        o79_bone(mb, (.18+.02*i, -.05-.05*i, .045), (.66-.03*i, -.06-.05*i, .045), .024)
    soft(mb, (.80, -.11, .018), (.12, .12, .10), '#7E8A8E', 3, .08, 14, 8)
    return mb


def p_o79_floats(R):
    """Galleggianti di pelle di foca intera gonfiata: corpo a fuso, collo legato, moncherini delle pinne, imbragatura di corda."""
    mb = MB()
    pole(mb, R, (-.60, -.05, 0), (.56, -.05, .01), .032, O79_LOGD, .12)
    for i, (x, z, r, c, L) in enumerate(((-.42, -.22, .115, '#B4452C', .52), (-.12, -.36, .100, '#8E5A42', .46), (.14, -.20, .120, '#C25A34', .54), (.42, -.32, .105, '#A83A28', .48))):
        with put(mb, x, -.15, z, 25*i, R.uniform(-5, 5), R.uniform(-8, 8)):
            g = lambda v: r*(math.sin(math.pi*min(1, max(0, v*.97+.015)))**.62)*(1.08-.30*v)
            A = o79_skin_col((c, o79_mix(c, '#F0C8A0', .30), o79_mix(c, '#3A2018', .35)), 3+i*2, 2.6)
            o79_sheet(mb, lambda u, v: Vector((g(1-v)*math.cos(6.2832*u), g(1-v)*math.sin(6.2832*u), -L*(1-v))), 24, 20, lambda u, v: A(.5+.3*math.cos(6.2832*u), .1+.8*v), (-5, 0, -L/2))
            turn(mb, [(.030, -.03, .8), (.022, .01, 1), (.034, .045, 1), (.020, .055, .9), (0, .055, .9)], O79_BONE, reg=PLASTER, n=11)
            o79_lash(mb, (0, 0, -.005), .030, (0, 0, 1), 3, .007)
            for q in (-1, 1):
                tube(mb, [(q*r*.80, 0, -L*.30), (q*r*1.25, -.01, -L*.38), (q*r*1.42, -.01, -L*.50)], .026, .012, o79_hex(o79_mix(c, '#3A2018', .2)), 8, PLASTER, 3)
            for v in (.36, .70):
                o79_loop(mb, (0, 0, -L*v), g(v)+.004, .007, ROPE, 'z', 20)
            for q in (0, 1.57, 3.14, 4.71):
                tube(mb, [((g(v)+.005)*math.cos(q), (g(v)+.005)*math.sin(q), -L*v) for v in (.04, .20, .36, .54, .70)], .006, col=ROPE, n=5, reg=PLASTER, k=2)
        tube(mb, [(x, -.15, z+.03), (x, -.11, z*.45), (x, -.085, .01), (x, -.04, .045), (x, -.02, -.02)], .008, col=ROPE, n=6, reg=PLASTER, k=4)
    return mb


def p_o79_net(R, w=1.10, H=.95):
    """Rete da foca a maglia larga, asciutta e appesa a festoni."""
    mb = MB()
    f = lambda u, v: Vector((w*(u-.5)*(1-.14*v), -.05-.05*abs(math.sin(u*9))*v, -.10*math.sin(math.pi*((u*3) % 1))*(1-v*.5)-H*v*(.68+.32*math.sin(math.pi*u))))
    n, k = 16, 11
    for i in range(n):
        for s in (0, 1):
            tube(mb, [f(min(1, (i+((j+s+i) % 2))/n), j/k) for j in range(k+1)], .0062, col=('#8E9AA0', '#A8B0B0')[s], n=4, reg=PLASTER, k=1, caps=False)
    for v in (0, 1):
        tube(mb, [f(i/24, v) for i in range(25)], .012, col=ROPE, n=6, reg=PLASTER, k=1)
    for i in range(4):
        p = f(min(.999, i/3), 0)
        rod(mb, (p.x, .02, .0), (p.x, -.09, .02), .012, O79_BONE)
    for i in range(7):
        p = f((i+.5)/7, 1)
        soft(mb, (p.x, p.y, p.z-.03), (.050, .040, .055), '#7C8286', 2.4, .10, 9, 7)
    return mb


def p_o79_runner_rail(R, w=1.60):
    """Pattini finiti e corregge rosse appesi a un corrente: due coppie gia' piegate, una fascia per ogni misura."""
    mb = MB()
    pole(mb, R, (-w/2, -.07, 0), (w/2, -.07, .01), .042, O79_LOG, .12)
    for i, x in enumerate((-.62, -.42, -.10, .10)):
        c = O79_NEW[(i//2) % 3]
        s = 1 if i % 2 else -1
        tube(mb, [(x, -.13, -1.22), (x, -.135, -.8), (x, -.14, -.2), (x+s*.02, -.145, .12), (x+s*.09, -.15, .36), (x+s*.20, -.155, .47), (x+s*.30, -.16, .44)], .033, .024, c, 11, W_PAINT[1], 5, .05)
        for j in range(5):
            box(mb, R, (x, -.172, -1.10+.225*j), (.046, .014, .212), O79_BONE, 2, bev=.004)
        o79_lash(mb, (x, -.105, 0), .058, (.0, 1, .0), 3, .010, O79_RED)
    for i, x in enumerate((.36, .47, .58, .69)):                                                      # corregge a cavallo del corrente, con la fibbia d'osso
        L = .88-.13*i
        o79_strap(mb, [(x, -.028, -L*.55), (x, -.018, -.12), (x, -.06, .052), (x, -.118, -.02), (x+.01, -.125, -.35), (x-.005, -.12, -L)], .056, (O79_RED, '#B83426', O79_RED, '#D8482E')[i], (1, 0, 0), 6)
        o79_loop(mb, (x-.005, -.122, -L-.028), .026, .007, O79_BONE, 'y', 12, 6)
    return mb


def p_o79_strap_pegs(R, w=1.15):
    """Attaccapanni di palco con la parka da lavoro, i finimenti rossi dei cani e i guantoni."""
    mb = MB()
    pole(mb, R, (-w/2, -.05, 0), (w/2, -.05, .02), .036, O79_LOG, .12)
    for x in (-.40, .0, .34):
        tube(mb, [(x, -.07, -.01), (x, -.15, .01), (x+.01, -.18, .09)], .015, .007, O79_BONE, 8, PLASTER, 4)
    # parka: corpo a campana, cappuccio col bordo di pelo, maniche
    A = o79_skin_col(('#8E6E50', '#A9845E', '#6A4E38'), 6, 3.)
    body = lambda u, v: (lambda a, r: Vector((-.40+r*1.25*math.cos(a), -.17+r*.55*math.sin(a), lerp(-1.02, -.16, v))))(6.2832*u, lerp(.205, .095, v**1.6)*(1+.05*math.sin(u*44)*(1-v)))
    o79_sheet(mb, body, 44, 16, A, (-5, -.17, -.5))
    for s in (-1, 1):
        tube(mb, [(-.40+s*.09, -.17, -.24), (-.40+s*.19, -.18, -.42), (-.40+s*.225, -.19, -.66), (-.40+s*.22, -.20, -.80)], .062, .056, '#96744F', 12, PLASTER, 5, .06)
        soft(mb, (-.40+s*.22, -.20, -.86), (.135, .135, .09), '#E4DCCB', 2.4, .16, 14, 8)
    soft(mb, (-.40, -.165, -.25), (.24, .19, .27), '#8E6E50', 2.4, .06, 18, 12)
    for i in range(20):                                                                               # pelo chiaro al cappuccio e all'orlo
        q = 6.2832*i/20
        soft(mb, (-.40+.095*math.cos(q), -.262, -.125+.105*math.sin(q)-.02), (.062, .050, .058), ('#EDE6D6', '#D8CDB8')[i % 2], 2.2, .18, 8, 6)
    for i in range(26):
        q = 6.2832*i/26
        soft(mb, (-.40+.262*math.cos(q), -.17+.118*math.sin(q), -1.06), (.082, .06, .085), ('#EDE6D6', '#D8CDB8')[i % 2], 2.2, .18, 8, 6)
    for k, x in enumerate((.0, .34)):                                                                 # finimenti: due anelli e il petto
        for r, z, o in ((.115, -.20, 0), (.150, -.42, .02)):
            tube(mb, [(x+r*math.cos(6.2832*i/14), -.165-o, z+r*1.25*math.sin(6.2832*i/14)) for i in range(15)], .0135, col=(O79_RED, '#B23A34')[k], n=7, reg=PLASTER, k=2)
        o79_strap(mb, [(x, -.18, -.30), (x+.01, -.20, -.46), (x, -.19, -.62), (x+.02, -.185, -.84)], .034, (O79_RED, '#B23A34')[k], (1, 0, 0), 5)
    return mb


def p_o79_steam_stove(R):
    """Stufetta di lamiera su lastra di pietra: il bollitore manda vapore nella cassa dove i pattini si ammorbidiscono per la piega."""
    mb = MB()
    for i, (x, y, a, b) in enumerate(((-.24, -.24, .50, .46), (.26, -.22, .48, .44), (-.22, -.66, .46, .40), (.25, -.65, .50, .42))):
        soft(mb, (x, y, -.01), (a, b, .085), ('#7E8488', '#8C8E90', '#747A80', '#868688')[i], 6, .06, 18, 8, S_PAINT[0], dark=.8)
    y = -.44
    for a in (30, 150, 270):
        q = math.radians(a)
        tube(mb, [(.17*math.cos(q), y+.17*math.sin(q), .20), (.23*math.cos(q), y+.23*math.sin(q), .13), (.25*math.cos(q), y+.25*math.sin(q), .07)], .020, .015, IRONC, 8, PLASTER, 4)
    turn(mb, [(0, .15, .6), (.20, .16, .8), (.255, .22, 1), (.270, .38, 1), (.262, .56, 1), (.235, .665, 1), (.262, .675, 1), (.262, .705, 1), (0, .712, .95)], '#34383E', (0, y, 0), PLASTER, 32)
    for z in (.225, .565):
        o79_loop(mb, (0, y, z), .268, .010, '#5A5E66', 'z', 32, 6)
    with put(mb, 0, y, 0):                                                                            # sportello con feritoie accese
        for i in range(5):
            a0 = math.radians(-90-24+12*i)
            for j in range(2):
                with glow(mb, ('#FF8A2A', '#FFB44A')[(i+j) % 2]):
                    p = Vector((.278*math.cos(a0), .278*math.sin(a0), .32+.09*j))
                    t = Vector((-math.sin(a0), math.cos(a0), 0))*.016
                    mb.add([p-t, p+t, p+t+Vector((0, 0, .06)), p-t+Vector((0, 0, .06))], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
        P = [(.276*math.cos(math.radians(q)), .276*math.sin(math.radians(q))) for q in (-125, -108, -90, -72, -55)]
        for z in (.285, .50):
            tube(mb, [(*p, z) for p in P], .011, col='#5A5E66', n=8, reg=PLASTER, k=3)
        for p in (P[0], P[-1]):
            rod(mb, (*p, .285), (*p, .50), .011, '#5A5E66')
        rod(mb, (.10, -.27, .40), (.13, -.33, .40), .009, O79_BONE)
    tube(mb, [(0, y+.17, .60), (0, y+.24, .78), (0, y+.27, .98), (0, y+.27, 1.04)], .062, col='#5C6066', n=16, reg=PLASTER, k=5)
    with put(mb, -.04, y-.02, .712):                                                                  # bollitore largo col becco verso la cassa
        turn(mb, [(0, 0, .6), (.135, 0, .8), (.165, .05, 1), (.150, .13, 1), (.085, .185, 1), (.070, .19, .9), (.075, .205, 1), (.02, .225, 1), (.024, .25, 1), (0, .26, .9)], '#A8703E', reg=PLASTER, n=26, sm=1)
        tube(mb, [(-.10, .03, .12), (-.20, .08, .18), (-.34, .16, .22), (-.50, .22, .20), (-.64, .24, .16)], .032, .026, O79_BONE, 12, PLASTER, 6)
        o79_lash(mb, (-.34, .16, .22), .036, (-1, .4, 0), 5, .007, O79_RED)
        tube(mb, [(-.11, -.02, .15), (-.09, -.02, .30), (0, -.02, .36), (.09, -.02, .30), (.11, -.02, .15)], .010, col=IRONC, n=8, reg=PLASTER, k=4)
    # cassa del vapore: quattro assi cerchiate di corda su due forcelle, col pattino infilato
    x0, x1, yc, zc = -2.24, -.66, -.22, .88
    for q in (-1, 1):
        box(mb, R, ((x0+x1)/2, yc+q*.115, zc), (x1-x0, .034, .25), O79_GREY[1+q], 0, bev=.008)
        box(mb, R, ((x0+x1)/2, yc, zc+q*.125), (x1-x0, .27, .034), O79_GREY[2+q], 0, bev=.008)
    box(mb, R, (x1+.012, yc, zc), (.03, .20, .22), O79_LOGD, 2, bev=.006)
    for x in (x0+.14, (x0+x1)/2, x1-.14):
        P = [(x, yc-.142, zc-.150), (x, yc+.142, zc-.150), (x, yc+.142, zc+.150), (x, yc-.142, zc+.150)]
        for a, b in zip(P, P[1:]+P[:1]):
            for e in (-.014, .014):
                rod(mb, (a[0]+e, a[1], a[2]), (b[0]+e, b[1], b[2]), .013, ROPE, n=6, reg=THATCH)
    for x in (x0+.32, x1-.32):
        for q in (-1, 1):
            pole(mb, R, (x, yc+q*.15, 0), (x, yc-q*.02, zc-.13), .036, O79_LOG, .12)
        o79_lash(mb, (x, yc+.02, zc-.18), .056, (0, 1, 0), 3, .011)
    o79_face(mb, [(x0-.002, yc-.09, zc-.10), (x0-.002, yc+.09, zc-.10), (x0-.002, yc+.09, zc+.10), (x0-.002, yc-.09, zc+.10)], '#4E4238', (x0-3, yc, zc))
    soft(mb, (x0+.0, yc, zc-.11), (.10, .20, .21), '#8E7A66', 3, .16, 16, 10, dark=.75)                  # straccio che tappa la bocca
    tube(mb, [(x0+.3, yc, zc), (x0-.12, yc-.01, zc), (x0-.42, yc-.01, zc+.02), (x0-.60, yc-.01, zc+.12), (x0-.66, yc-.01, zc+.28)], .032, .028, O79_NEW[1], 11, W_PAINT[1], 5, .05)
    return mb


def p_o79_pipe(R, L=1.98):
    """Tubo di lamiera a tratti, con la rosetta sotto il tetto e due bracci al muro."""
    mb = MB()
    for i in range(3):
        turn(mb, [(.062, L*i/3, .9), (.062, L*(i+1)/3-.03, 1), (.068, L*(i+1)/3-.028, 1), (.068, L*(i+1)/3, .9)], ('#5C6066', '#666A70', '#54585E')[i], reg=PLASTER, n=18)
    turn(mb, [(.075, 0, .8), (.17, .02, 1), (.17, .035, 1), (.075, .05, .9)], '#70747A', (0, 0, L-.28), PLASTER, 22)
    for z in (.45, 1.30):
        o79_loop(mb, (0, 0, z), .068, .011, '#7E8288', 'z', 18, 6)
        for q in (-1, 1):
            rod(mb, (q*.05, .05, z), (q*.09, .30, z+.06), .010, IRONC)
    return mb


def p_o79_timber(R, L=1.75):
    """Tronchi di deriva raccolti a riva, accatastati fra due coppie di picchetti."""
    mb = MB()
    r = .105
    for j, n in enumerate((4, 3, 2)):
        for i in range(n):
            y = -.14-.215*i-.107*j
            e = R.uniform(-.10, .10)
            pole(mb, R, (-L/2+e, y, r+.17*j), (L/2+e+R.uniform(-.1, .1), y, r+.17*j), r*R.uniform(.82, .98), R.choice((O79_LOG, '#A89A86', '#8A7E70', '#B0A494')), .20)
    for s in (-1, 1):
        for y in (-.02, -.90):
            pole(mb, R, (s*L*.36, y, 0), (s*L*.36, y, .72), .030, O79_LOGD, .12)
        tube(mb, [(s*L*.36, -.02, .66), (s*L*.36, -.45, .655), (s*L*.36, -.90, .66)], .012, col=ROPE, n=7, reg=THATCH, k=4)
        for y in (-.02, -.90):
            o79_lash(mb, (s*L*.36, y, .655), .038, (0, 0, 1), 3, .009)
    return mb


def p_o79_sew_table(R, w=1.45, d=.62, h=.78):
    """Tavolo della cucitura: pelliccia che pende dal piano, lampada, matasse, un cuscino da slitta a meta'."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.035), (w+R.uniform(-.04, .04), d/3-.008, .07), O79_GREY[(i+2) % 5], 0, bev=.014)
    for sx in (-1, 1):
        for y in (-.09, -d+.09):
            pole(mb, R, (sx*(w/2-.12), y, 0), (sx*(w/2-.14), y, h-.06), .052, O79_LOG, .16)
        pole(mb, R, (sx*(w/2-.13), -.08, .22), (sx*(w/2-.13), -d+.08, .22), .032, O79_LOGD, .12)
    pole(mb, R, (-w/2+.12, -d/2, .23), (w/2-.12, -d/2, .23), .034, O79_LOGD, .12)
    e = lambda u: .30+.07*math.sin(u*9)+.05*math.sin(u*21)

    def f(u, v):                                                                                      # pelle bruno rossa: piano, spigolo tondo, caduta
        s = v*(d*.70+e(u))
        x = -.24+.86*(u-.5)*(1+.05*math.sin(v*7))
        k = d*.70
        return Vector((x, -.20-min(s, k), h+.010)) if s < k else Vector((x, -.20-k-.045*math.sin(min(1.57, (s-k)*14)), h+.010-max(0, s-k)))
    o79_sheet(mb, f, 40, 34, o79_skin_col(('#9A4A34', '#B86444', '#5E3028'), 9, 3.), both_=.004)
    for i in range(520):                                                                              # pelo corto sul bordo
        u = R.random()
        v = R.uniform(.90, 1.)
        p = f(u, v)
        q = p+Vector((R.uniform(-.014, .014), -R.uniform(.008, .022), -R.uniform(.03, .07)))
        t = Vector((.005, 0, 0))
        with tint(mb, R.choice(('#B8684A', '#8E4632', '#D08A66'))):
            mb.add([p-t+Vector((0, -.007, 0)), p+t+Vector((0, -.007, 0)), q], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [.9, .9, 1.1], smooth=False)
    o79_seal_lamp(mb, R, .50, -.22, h, -10, 1.1)
    soft(mb, (.18, -.24, h), (.30, .26, .12), '#D9C6A0', 3.2, .08, 22, 12)                                 # cuscino mezzo cucito
    for i in range(7):
        rod(mb, (.06+.036*i, -.345, h+.082), (.075+.036*i, -.352, h+.050), .0035, O79_RED, n=5)
    for i, c in enumerate((O79_RED, '#E8DCC0', '#7A8E96')):
        turn(mb, [(.026, 0, .8), (.030, .008, 1), (.018, .014, .9), (.024, .04, 1), (.018, .066, .9), (.030, .072, 1), (.026, .08, .9), (0, .08, .8)], c, (.30+.075*i, -.48+.03*(i % 2), h), PLASTER, 14)
    return mb


def p_o79_fur_stool(R):
    """Sgabello del banco: quattro zampe di deriva e una pelliccia chiara buttata sopra, col pelo che pende."""
    mb = MB()
    for a in (45, 135, 225, 315):
        q = math.radians(a)
        pole(mb, R, (.24*math.cos(q), .20*math.sin(q), 0), (.17*math.cos(q), .14*math.sin(q), .42), .034, O79_LOG, .14)
    pole(mb, R, (-.18, 0, .16), (.18, 0, .16), .020, O79_LOGD, .1)
    soft(mb, (0, 0, .385), (.56, .46, .115), '#B9A88E', 3.2, .08, 26, 12, dark=.75)
    for i in range(1000):
        a = R.uniform(0, 6.283)
        v = R.random()**.6
        if i % 3 == 0:                                                                                # ciocche dell'orlo che cadono
            p = Vector((.275*math.cos(a), .225*math.sin(a), R.uniform(.42, .47)))
            d = Vector((.030*math.cos(a), .030*math.sin(a), -R.uniform(.08, .17)))
        else:
            p = Vector((.255*v*math.cos(a), .205*v*math.sin(a), .497-.022*v**4))
            w = a+R.gauss(0, .5)
            d = Vector((.07*math.cos(w), .07*math.sin(w), .012-.045*v**5))
        t = Vector((-math.sin(a), math.cos(a), 0))*.009
        with tint(mb, R.choice(('#E8DCC6', '#CDBA9C', '#F2EADA', '#B8A282'))):
            mb.add([p-t, p+t, p+d], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [.86, .86, 1.08], smooth=False)
            if i % 3 == 0:
                mb.add([p+t, p-t, p+d], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [.80, .80, 1.0], smooth=False)
    return mb


def p_o79_skull(R):
    """Grande palco sul timpano: cranio chiaro e due rami larghi, legato alla trave."""
    mb = MB()
    soft(mb, (0, -.10, -.18), (.20, .17, .24), O79_BONE, 2.6, .05, 18, 12)
    soft(mb, (0, -.13, -.42), (.115, .12, .32), O79_BONE, 2.6, .05, 16, 12)
    for s in (-1, 1):
        soft(mb, (s*.060, -.165, -.10), (.050, .045, .060), '#6A5440', 2, 0, 10, 8)
        P = [(s*.07, -.10, .02), (s*.26, -.14, .10), (s*.52, -.20, .16), (s*.78, -.22, .32), (s*.92, -.20, .56)]
        tube(mb, P, .040, .016, '#D9C8A4', 11, PLASTER, 6)
        for a, b, c in (((.40, -.17, .14), (.42, -.24, .34), (.38, -.26, .50)), ((.56, -.20, .18), (.62, -.27, .40), (.60, -.29, .58)), ((.72, -.22, .27), (.80, -.28, .46), (.82, -.29, .66)), ((.26, -.14, .10), (.24, -.26, .20), (.18, -.32, .34)), ((.80, -.22, .34), (.98, -.24, .40), (1.08, -.24, .50))):
            tube(mb, [(s*q[0], q[1], q[2]) for q in (a, b, c)], .022, .007, '#D9C8A4', 8, PLASTER, 5)
        o79_sheet(mb, lambda u, v: Vector((s*lerp(.42, .86, u), -.215-.02*math.sin(3.14*u)-.05*v, lerp(.15, .36, u)+.17*v*(1-.3*u))), 10, 5, lambda u, v: hx('#D2C09A'), both_=.010)
    o79_lash(mb, (0, -.08, .02), .085, (1, 0, 0), 4, .012)
    return mb


def p_o79_lamp_bracket(R):
    """Mensola di vertebra col lume a olio, e la pietra piatta che ripara il legno dal calore."""
    mb = MB()
    soft(mb, (0, -.035, -.10), (.34, .05, .46), '#7C8286', 6, .06, 18, 12, S_PAINT[0], dark=.85)
    curve_seg(mb, R, (0, -.05, -.24), (0, -.10, -.16), (0, -.22, -.05), (.05, .05), O79_LOGD)
    soft(mb, (0, -.17, -.050), (.40, .27, .045), O79_BONE, 3.4, .10, 22, 8)
    o79_seal_lamp(mb, R, 0, -.18, -.010, 0, .95)
    return mb


def o79_fish_bucket(m, Q):
    """Mastello col pescato della mattina."""
    turn(m, [(0, 0, .5), (.125, 0, .7), (.150, .12, .95), (.165, .25, 1), (.150, .252, .9), (.140, .20, .6), (0, .19, .6)], '#9A8468', reg=W_PAINT[1], n=22)
    for z in (.05, .20):
        ring_rod(m, (0, 0, z), .140+.10*z, .008, O79_RED, 22)
    for i in range(4):
        with put(m, -.055+.037*i, .01*(i % 2), .16, 35*i, 0, 12-8*i):
            o79_sheet(m, lambda u, v: Vector((.018*math.cos(6.2832*u)*math.sin(math.pi*min(1, v*1.04))**.7, .036*math.sin(6.2832*u)*math.sin(math.pi*min(1, v*1.04))**.7, .24*v)), 12, 12, lambda u, v: o79_mix('#A8BCC6', '#5E7C8C', .5+.5*math.sin(6.28*u)), (-5, 0, .12))
            o79_plate(m, [(0, .20), (.035, .28), (0, .262), (-.035, .28)], .006, '#6E8C9A')
    tube(m, [(-.16, 0, .22), (-.14, 0, .34), (0, 0, .40), (.14, 0, .34), (.16, 0, .22)], .009, col=ROPE, n=7, reg=THATCH, k=4)


def o79_strap_roll(m, Q):
    """Rotolo di correggia rossa nuova."""
    P = [(.008*(1+t*.85)*math.cos(t*2.1)*1.0*2.0, .008*(1+t*.85)*math.sin(t*2.1)*2.0, .028) for t in (i*.32 for i in range(38))]
    o79_strap(m, P+[(P[-1][0]+.09, P[-1][1]-.05, .028)], .052, side=(0, 0, 1), k=2, holes=False)


def floe_sled_shop(R):
    """Officina di Floe: chi costruisce slitte pesca mentre lavora, con un campanello sulla lenza; accanto agli attrezzi una foca intagliata per qualcuno."""
    rm = Room('floe_sled_shop')
    X, Y, h = O79_X, O79_Y, O79_H
    F = wall_frames(-X, X, -Y, Y)
    room_box(rm, -X, X, -Y, Y, h)
    o79_floor(rm, R)
    o79_shell(rm, R, F)
    o79_roof(rm, R)
    rm.cool = True
    x0, x1, y0, y1 = O79_HOLE
    cx, cy = (x0+x1)/2, (y0+y1)/2
    rm.put(p_o79_hatch(R), cx, cy, 0, solid=False)
    rm.box((x0-.18, -Y, 0), (x1+.18, y1+.18, 1.05))                                                   # il parapetto ferma chi cammina
    c = rm.g['Ceiling']
    pole(c, R, (cx, -Y, h+.09), (cx, -1.45, h+.10), .070, O79_LOG, .14)
    rm.put(p_o79_hoist(R), cx+.05, cy-.02, 0, h+.09, 'Ceiling', False)
    rm.put(p_o79_sled(R), -.85, .35, 9)
    b = rm.g['Base']
    shaving_heap(b, R, -.75, -.42, 1.35, .05, 110, ('#E8CC98', '#D8B47C', '#F0DAB0'))
    shaving_heap(b, R, -1.25, .85, .80, .04, 60, ('#E8CC98', '#D8B47C', '#F0DAB0'))
    rm.put(p_o79_hide_tent(R), 2.72, .95, -68)
    on_wall(rm, F, 'WallBack', p_o79_bone_bench(R), 1.42, 0, .16)
    on_wall(rm, F, 'WallBack', p_o79_bone_shelf(R), 1.40, 1.86, .07, False)
    on_wall(rm, F, 'WallBack', p_o79_harpoon_rack(R), 3.70, 0, .10)
    on_wall(rm, F, 'WallBack', p_o79_net(R), 5.55, 1.50, .10, False)
    on_wall(rm, F, 'WallBack', p_o79_floats(R), 5.62, 2.34, .14, False)
    on_wall(rm, F, 'WallBack', p_o79_sew_table(R), 7.30, 0, .16)
    on_wall(rm, F, 'WallBack', p_o79_skull(R), 4.20, 3.12, .12, False)
    rm.put(p_rope_coil(R, .24, 4), 1.35, 2.95, 20)
    rm.put(p_o79_fur_stool(R), -2.55, 2.20, 0, solid=.8)
    on_wall(rm, F, 'WallLeft', p_o79_timber(R), 2.60, 0, .20)
    on_wall(rm, F, 'WallLeft', p_o79_runner_rail(R), 4.72, 1.62, .20, False)
    on_wall(rm, F, 'WallLeft', p_o79_lamp_bracket(R), 1.80, 1.62, .19, False)
    on_wall(rm, F, 'WallRight', p_o79_steam_stove(R), 5.72, 0, .16)
    on_wall(rm, F, 'WallRight', p_o79_pipe(R), 5.72, 1.02, .33, False)
    on_wall(rm, F, 'WallRight', p_o79_lamp_bracket(R), 3.40, 1.72, .19, False)
    on_wall(rm, F, 'WallRight', p_rope_coils(R, 3), 1.05, 1.55, .12, False)
    on_wall(rm, F, 'WallFront', p_o79_strap_pegs(R), 5.18, 1.78, .12, False)
    rm.put(p_stick_barrel(R), -3.72, -2.92, 0)
    rm.put(p_barrel(R, .27, .68), 2.55, -2.98, 0)
    rm.put(p_fur_hide(R, .82, ('#B4B4B2', '#8E9092', '#D6D6D2', '#74767A'), 900), 1.45, .05, 24, .004, solid=False)
    for x, y, a, q in ((-2.95, -3.10, .60, .30), (-2.05, -3.05, .50, .26), (-3.70, .75, .42, .60), (-3.85, -2.35, .36, .60), (.15, -1.55, .40, .26), (2.05, -2.10, .22, .50), (.9, 3.15, .6, .22)):   # neve portata dentro o caduta dall'apertura
        soft(b, (x, y, -.012), (a, q, .045), SNOW_, 2.3, .28, 22, 7, dark=.9)
    m = MB()
    prop(m, 'bucket', 'o79_mastello', o79_fish_bucket, .05, -1.35, 0, 20)
    prop(m, 'boots', 'o79_stivali', lambda q, Q: boots(q, Q, 0, 0, 0, '#8A6A4C', 0), -.62, -3.05, 0, 170)
    prop(m, 'coil', 'o79_rotolo', o79_strap_roll, -1.32, -.62, 0, 0)
    prop(m, 'tool', 'o79_ascia', o79_adze, -.05, .98, .010, 120)
    prop(m, 'lantern', 'o79_lume', lambda q, Q: merge(q, p_bone_lantern(Q, .8)), 2.55, -2.98, .69, 15)
    prop(m, 'basket', 'o79_cesto', lambda q, Q: (merge(q, p_basket(Q, .20, .22)), [soft(q, (.08*math.cos(2.1*i), .08*math.sin(2.1*i), .13+.02*i), (.17, .15, .11), c, 2.4, .16, 12, 7) for i, c in enumerate(('#CDB08A', '#B8402E', '#E4D2B0', '#8E6E50'))]), 3.75, 2.05, 0, 0)
    rm.put(m, 0, 0, solid=False)
    for p, e, q in (((-2.05, 2.45, 1.45), 1.35, 4.8), ((3.35, 2.50, 1.45), 1.1, 4.4), ((2.80, -2.30, .50), 1.3, 4.4), ((-3.25, -1.60, 2.00), .75, 4.2), ((3.25, .0, 2.05), .95, 4.4), ((2.40, -2.65, 1.10), .7, 3.2)):
        rm.light('omni', p, '#FFB45E', e, q, True)
    rm.light('omni', (cx, cy, .10), '#5FC8FF', 2.6, 3.4)
    rm.light('omni', (-2.0, .8, 2.75), '#7FE8D0', 1.1, 3.6)
    rm.light('omni', (-3.55, -.80, 1.45), '#7CC8F0', 1.6, 3.2)
    rm.exits += [dict(to='outside', at=[-2.5, 0, Y-.12])]
    rm.info = dict(size=[2*X, 2*Y, O79_ZR], spawn=[-2.5, .05, Y-.80], cam='corner', sky=1.4)
    return rm


ROOMS.update(floe_sled_shop=floe_sled_shop)
THEME_OF.update(floe_sled_shop='d42_wood')
FEW.update(floe_sled_shop=12)
