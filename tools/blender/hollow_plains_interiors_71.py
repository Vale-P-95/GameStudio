# Interni delle Strette, seconda serie: la casa del guardiano sotto l'osservatorio (tavola approvata narrows-osservatorio-interni, meta' destra).
# Stanza a volta di pietra e intonaco rosa: letto nell'alcova, stufa di ceramica coi tondi azzurri, oblo' grande sul mare, erbe, scala in su.
# Usa carte, mappamondi e sfera armillare del file 70.
O71_X, O71_Y, O71_S, O71_F, O71_E = 4.10, 3.30, 2.30, 1.30, 2.4                                       # mezza pianta, imposta della volta, freccia, esponente
O71_RAD = dict(br=.15, fr=1.10, fl=1.10, bl=.60)                                                      # smussi degli angoli
O71_PINK, O71_PALE, O71_ROSE = '#DA988E', '#EAB9AE', '#BE7A72'
O71_STONE = ('#B3A6A0', '#A2968F', '#C2B4A6', '#968C8A', '#B8A69A')
O71_WOOD, O71_DARK, O71_PLANK = '#7C5034', '#5C3B28', ('#8E6040', '#7E5438', '#9A6C48', '#865A3C')
O71_BLUE, O71_SKY, O71_CREAM, O71_WHITE = '#3F759C', '#7FA9C2', '#E2D2B4', '#D8CCBC'
O71_WIN = (.10, 1.86, .95)                                                                            # oblo': x, z, raggio
O71_BED = (1.50, 1.075, .875)                                                                         # alcova: y del centro, mezza luce, imposta dell'arco
O71_ARCH = (3.52, .42, .96, 2.48)                                                                     # arco della scala: x, mezza luce, soglia, imposta
O71_PIT = (-2.85, -1.85, -2.60, -1.75)                                                                # buca sotto la lastra


def o71_ring(mb, c, r, t, col=IRONC, n=18, ax='z', reg=None):
    """Anello liscio e leggero: un tubo chiuso invece di tante aste."""
    P = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    tube(mb, [Vector(c)+Vector(P(2*math.pi*i/n)) for i in range(n+1)], t, col=col, n=6, reg=reg or PLASTER, k=1, caps=False)


def o71_armilla(m, r=.115):
    """Sfera armillare da scrittoio: cinque cerchi, l'asse e il sole nel mezzo."""
    turn(m, [(0, 0, .6), (.066, 0, .7), (.070, .012, 1), (.046, .024, 1), (.013, .045, .9), (.011, .080, 1), (.022, .090, 1), (0, .095, .9)], '#8E6430', reg=PLASTER, n=20, sm=1)
    for q, rx, rz, t in ((r, 90, 0, .007), (r*.95, 90, 62, .005), (r*.90, 24, 20, .008), (r*.86, 90, 118, .005), (r*.80, -20, 50, .004)):
        with put(m, 0, 0, .09+r, rz, rx):
            o71_ring(m, (0, 0, 0), q, t, BRASS, 32)
    rod(m, (0, 0, .09), (0, 0, .09+2*r), .003, '#8E6430')
    soft(m, (0, 0, .09+r-.026), (.052, .052, .052), '#E0A23A', 2, 0, 14, 10)


def o71_vault(x):
    """Quota della volta alla distanza x dall'asse."""
    return O71_S+O71_F*max(0., 1-abs(x/O71_X)**O71_E)**(1/O71_E)


def o71_mix(a, b, t):
    t = max(0., min(1., t))
    return tuple(lerp(p, q, t) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))


def o71_paint(mb, f, nu, nv, col, flip=False, two=0., smooth=True, cls=None):
    """Superficie dipinta nei vertici: col(u, v) da' il colore; two = spessore se si vede dai due lati."""
    o, k0 = getattr(mb, 't', None), getattr(mb, 'cls', None)
    mb.t, mb.cls = None, cls or k0
    e = .004

    def N(u, v):
        u, v = min(u, 1-e), min(v, 1-e)
        w = (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v))
        return w.normalized() if w.length > 1e-12 else Vector((0, 0, 1))
    for fl in ((False, True) if two else (flip,)):
        g = (lambda u, v: f(u, v)+N(u, v)*(-two if fl else two)) if two else f
        sheet(mb, g, nu, nv, PLASTER, 1., lambda u, v: (tri_wave(u*1.7+.1), tri_wave(v*1.7+.1)), flip=fl, smooth=smooth)
        k = len(mb.c)-(nu+1)*(nv+1)
        for i in range(nu+1):
            for j in range(nv+1):
                mb.c[k+i*(nv+1)+j] = tuple(col(i/nu, j/nv))
    mb.t, mb.cls = o, k0


def o71_outline(step=.115):
    """Contorno della stanza in senso orario visto dall'alto: gruppo -> [(x, y, giro)], con +y locale verso fuori."""
    X, Y, q = O71_X, O71_Y, O71_RAD

    def line(a, b, rz):
        n = max(1, round(math.dist(a, b)/step))
        return [(lerp(a[0], b[0], i/n), lerp(a[1], b[1], i/n), rz) for i in range(n+1)]

    def arc(cx, cy, r, a0, a1):
        n = max(2, 2*round(r*math.radians(abs(a1-a0))/step/2))
        return [(cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a)), a-90) for a in (lerp(a0, a1, i/n) for i in range(n+1))]
    A = dict(br=arc(X-q['br'], Y-q['br'], q['br'], 90, 0), fr=arc(X-q['fr'], -Y+q['fr'], q['fr'], 0, -90), fl=arc(-X+q['fl'], -Y+q['fl'], q['fl'], -90, -180), bl=arc(-X+q['bl'], Y-q['bl'], q['bl'], -180, -270))
    h = {k: len(v)//2 for k, v in A.items()}
    S = dict(back=line((-X+q['bl'], Y), (X-q['br'], Y), 0), right=line((X, Y-q['br']), (X, -Y+q['fr']), -90), front=line((X-q['fr'], -Y), (-X+q['fl'], -Y), -180), left=line((-X, -Y+q['fl']), (-X, Y-q['bl']), -270))
    G = dict(WallBack=A['bl'][h['bl']:-1]+S['back']+A['br'][1:h['br']+1], WallRight=A['br'][h['br']:-1]+S['right']+A['fr'][1:h['fr']+1],
             WallFront=A['fr'][h['fr']:-1]+S['front']+A['fl'][1:h['fl']+1], WallLeft=A['fl'][h['fl']:-1]+S['left']+A['bl'][1:h['bl']+1])
    B = [p for k in ('br', 'fr', 'fl', 'bl') for p in A[k]]                                           # contorno convesso, poi antiorario
    return G, [(x, y) for x, y, _ in B][::-1], A


def o71_hole(g, x, y, z):
    """Vero dove l'intonaco si apre: oblo', alcova, arco della scala."""
    if g == 'WallBack':
        a, w, z0, z1 = O71_ARCH
        return math.hypot(x-O71_WIN[0], z-O71_WIN[1]) < O71_WIN[2]+.06 or (abs(x-a) < w+.04 and z0-.02 < z < z1) or (z >= z1 and math.hypot(x-a, z-z1) < w+.04)
    if g == 'WallLeft':
        c, w, z1 = O71_BED
        return abs(y-c) < w+.05 and (z < z1 or math.hypot(y-c, z-z1) < w+.05)
    return False


def o71_plaster(x, y, z, z0=0.):
    """Intonaco rosa a calce: velature chiare, aloni di mattone, piede piu' scuro."""
    p = (x, y, z)
    c = o71_mix(O71_PINK, O71_PALE, .35+1.3*n3(p, .75)+.5*n3(p, 2.3))
    c = o71_mix(c, O71_ROSE, (n3(p, 1.1, 4)-.10)*2.0)
    c = o71_mix(c, '#A87A6C', (n3(p, 5.5, 2)-.36)*3.2)
    return tuple(q*lerp(.80, 1, min(1, (z-z0)*1.1+.15)) for q in c)


def o71_walls(rm, R):
    G, B, A = o71_outline()
    n = 32
    for g, P in G.items():
        m = rm.g[g]
        V, F, C_, U = [], [], [], []
        Z = lambda x, j: min(3.68*j/n, o71_vault(x)+.05)
        for x, y, rz in P:
            a = math.radians(rz)
            o = Vector((-math.sin(a), math.cos(a), 0))
            for j in range(n+1):
                z = Z(x, j)
                p = Vector((x, y, z))
                V.append(p+o*(.016+.030*n3(p, 1.3, 1)))
                C_.append(o71_plaster(x, y, z))
                U.append(uv(PLASTER, tri_wave((x+y)/3.1), tri_wave(z/2.7)))
        for i in range(len(P)-1):
            for j in range(n):
                k = i*(n+1)+j
                q = (V[k]+V[k+n+2])/2
                if V[k+1].z-V[k].z < .004 and V[k+n+2].z-V[k+n+1].z < .004 or o71_hole(g, q.x, q.y, q.z):
                    continue
                F.append((k, k+n+1, k+n+2, k+1))
        m.t = None
        m.add(V, F, U, C_)
    # piede di pietra: corsi veri sui tratti dritti, conci brevi negli smussi
    X, Y = O71_X, O71_Y
    W = [('WallBack', (-.95, Y), (1.36, Y), 0, .50), ('WallBack', (2.52, Y), (3.02, Y), 0, .42), ('WallRight', (X, .5), (X, -2.2), -90, .34), ('WallFront', (3.0, -Y), (-3.0, -Y), 180, .40), ('WallLeft', (-X, -2.2), (-X, .30), 90, .46)]
    for g, k in (('WallRight', 'fr'), ('WallLeft', 'fl')):
        Q = A[k]
        for i in range(0, len(Q)-1, 4):
            a, b = Q[i], Q[min(i+4, len(Q)-1)]
            W.append((g, a[:2], b[:2], math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), .38))
    for g, a, b, rz, h in W:
        with put(rm.g[g], *a, 0, rz), tint(rm.g[g], R.choice(O71_STONE[:3])):
            stone_field(rm.g[g], R, 0, math.dist(a, b), -.08, h, .09, row=(.15, .24), wd=(.22, .50), top_jag=.10)
    for g, a, rz, z, k in (('WallRight', (X, -.25), -90, 1.75, 4), ('WallFront', (1.25, -Y), 180, 1.75, 5), ('WallFront', (-2.0, -Y), 180, 1.95, 4), ('WallLeft', (-X, -.75), 90, 1.5, 3), ('WallBack', (1.45, Y), 0, 2.55, 3)):
        for i in range(k):                                                                            # pietre che affiorano dove l'intonaco e' caduto
            with put(rm.g[g], *a, 0, rz), tint(rm.g[g], R.choice(O71_STONE)):
                stone(rm.g[g], R, -.30+.25*(i % 2)+R.uniform(-.04, .04), z+.15*(i//2), R.uniform(.20, .26), R.uniform(.12, .15), .035, .012)
    return B


def o71_arc_stones(m, R, r, zs, w, d, n, y=0.):
    """Arco di conci attorno a un vano: r luce, w larghezza della ghiera, d profondita'."""
    for i in range(n):
        a = math.pi*(i+.5)/n
        e = w+(.05 if i == n//2 else R.uniform(-.012, .016))
        q = r+e/2-.01
        with put(m, q*math.cos(a), y, zs+q*math.sin(a), 0, 0, 90-math.degrees(a)):
            box(m, R, (0, 0, 0), (math.pi*(r+w*.6)/n-.012, d+R.uniform(0, .03), e), R.choice(O71_STONE), 0, bev=.030)


def o71_ceiling(rm, R):
    """Volta: assi lungo la stanza sopra, intonaco sui fianchi, cinque centine curve sulle mensole di pietra."""
    m = rm.g['Ceiling']
    X, Y = O71_X, O71_Y
    for s in (-1, 1):
        f = lambda u, v: (lambda x: Vector((s*x, lerp(-Y-.05, Y+.05, v), o71_vault(x)+.012)))(X*(1-(1-u)**2*.24))
        o71_paint(m, f, 14, 44, lambda u, v: (lambda p: tuple(q*.94 for q in o71_plaster(p.x, p.y, p.z)))(f(u, v)), flip=s > 0)
    P = [(x, o71_vault(x)) for x in (lerp(-3.28, 3.28, i/400) for i in range(401))]
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1]+math.dist(a, b))
    n = round(L[-1]/.21)
    YS = (-Y-.02, -1.3, 1.3, Y+.02)
    for i in range(n):
        s = L[-1]*(i+.5)/n
        k = min(range(401), key=lambda j: abs(L[j]-s))
        x, z = P[k]
        a, b = P[max(0, k-2)], P[min(400, k+2)]
        t = -math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        for y0, y1 in zip(YS, YS[1:]):
            with put(m, x, (y0+y1)/2, z+.016, 0, 0, t):
                box(m, R, (0, 0, R.uniform(-.004, .004)), (L[-1]/n-.007, y1-y0-.006, .034), R.choice(O71_PLANK), 1, bev=.008)
    for y in (-2.62, -1.30, 0, 1.30, 2.62):
        xs = [-X+.03]+[X*math.sin(math.radians(q))*(.995) for q in range(-75, 76, 10)]+[X-.03]
        for a, b in zip(xs, xs[1:]):
            p, q = (Vector((x*.985, y, o71_vault(x)-.085)) for x in (a, b))
            v = (q-p)*.035
            seg(m, R, p-v, q+v, (.16, .20), O71_WOOD, .024)
        for s in (-1, 1):                                                                             # saetta e mensola
            if s > 0 and y > 1:
                continue
            g = rm.g['WallRight' if s > 0 else 'WallLeft']
            if abs(y) < 2.3:
                curve_seg(m, R, (s*(X-.11), y, O71_S-.12), (s*(X-.20), y, O71_S+.42), (s*(X-.92), y, o71_vault(X-.92)-.19), (.12, .13), O71_DARK, 5)
                box(g, R, (s*(X-.09), y, O71_S-.20), (.24, .24, .13), O71_STONE[2], 0, bev=.03)
                box(g, R, (s*(X-.06), y, O71_S-.31), (.16, .18, .11), O71_STONE[1], 0, bev=.03)
    for s in (-1, 1):                                                                                 # listone dove le assi finiscono sull'intonaco
        with put(m, 3.26*s, 0, o71_vault(3.26)-.012, 0, 0, 52*s):
            box(m, R, (0, 0, 0), (.13, 2*Y, .060), O71_DARK, 1, bev=.014)
    box(m, R, (0, 0, o71_vault(0)-.20), (.19, 2*Y, .17), O71_DARK, 1, bev=.026)
    for s in (-1, 1):
        x = 2.25*s
        with put(m, x, 0, o71_vault(x)-.055, 0, 0, 27*s):
            box(m, R, (0, 0, 0), (.13, 2*Y, .11), O71_WOOD, 1, bev=.02)


def o71_window(rm, R):
    """Il grande oblo': spalla di pietra, anello di legno a doghe curve, due cerchi d'ottone coi perni, lo stretto dietro."""
    m = rm.g['WallBack']
    x, z, r = O71_WIN
    with put(m, x, O71_Y, 0):
        with put(m, 0, .26, z-r-.12):
            sea_panorama(m, R, 2*r+.1, 2*r+.24, 11)
    with put(m, x, O71_Y, z):
        N = 72
        f = lambda u, v: Vector(((r+.03)*math.cos(6.2832*u), lerp(-.02, .27, v), (r+.03)*math.sin(6.2832*u)))
        o71_paint(m, f, N, 3, lambda u, v: tuple(q*lerp(1., .8, v) for q in o71_plaster(3*u, v, 1.)), flip=False)
        n = 14
        for i in range(n):                                                                            # gavelli di legno: settori veri, con la vena lungo il giro
            a0, a1 = 360*i/n+.35, 360*(i+1)/n-.35
            with m_rot_x(m):
                b41_sec(m, r-.015, r+.205, a0, a1, -.055, .115, O71_PLANK[i % 3], 5)
        for q, t, y in ((r-.005, .024, -.105), (r+.185, .017, -.112), (r+.085, .009, -.118)):
            tube(m, [(q*math.cos(6.2832*i/N), y, q*math.sin(6.2832*i/N)) for i in range(N+1)], t, col=BRASS, n=10, reg=PLASTER, k=1, caps=False)
        for i in range(28):
            a = 6.2832*(i+.5)/28
            soft(m, ((r+.135)*math.cos(a), -.118, (r+.135)*math.sin(a)-.018), (.036, .030, .036), '#E0B85A', 2, 0, 8, 6)
        for s in (-1, 1):                                                                             # perni e chiavistello: l'oblo' si apre a bilico
            turn_y_at(m, (s*(r+.10), -.135, 0), .062, .05, BRASS)
            turn_y_at(m, (s*(r+.10), -.165, 0), .030, .03, '#8E6430')
        rod(m, (0, -.13, -r-.05), (0, -.17, -r+.10), .012, BRASS)
        soft(m, (0, -.18, -r+.09), (.045, .045, .045), BRASS, 2, 0, 12, 8)


@contextmanager
def m_rot_x(mb):
    """Asse z locale verso la stanza: serve a costruire anelli piani contro il muro."""
    o = mb.M.copy()
    mb.M = o @ Matrix.Rotation(math.radians(90), 4, 'X')
    try:
        yield
    finally:
        mb.M = o


def o71_quilt_col(u, v):
    """Coperta azzurra stampata a onde e fiori chiari, bordo di mattone."""
    a, b = u*7, v*5
    c = o71_mix('#5C8FB2', '#7FAAC2', .5+.8*n3((u*5, v*5, 1), 1.))
    i, j = math.floor(a), math.floor(b)
    x, y = a-i-.5, b-j-.5
    r, t = math.hypot(x, y), math.atan2(y, x)
    if (i+j) % 2 == 0:
        c = o71_mix(c, O71_CREAM, 1. if r < .30*(.72+.28*math.cos(6*t)) else 0)
        c = o71_mix(c, '#C98A5A', 1. if r < .075 else 0)
    elif abs(r-.27) < .045:
        c = hx('#386A90')
    e = min(u, 1-u, v, 1-v)
    if .022 < e < .040:
        c = hx('#B9705A')
    elif e < .022:
        c = hx(O71_CREAM)
    return c


def o71_alcove(rm, R):
    """Alcova ad arco scavata nel muro: letto su cassettoni, coperta azzurra, mensola coi vasi, conchiglia e libro."""
    m = rm.g['WallLeft']
    yc, w, zs = O71_BED
    D = .98
    with put(m, -O71_X, yc, 0, 90):
        def out(u):                                                                                    # profilo del vano, da sinistra a destra
            t = u*(2*zs+math.pi*w)
            if t < zs:
                return Vector((-w, 0, t))
            if t > zs+math.pi*w:
                return Vector((w, 0, zs-(t-zs-math.pi*w)))
            a = math.pi-(t-zs)/w
            return Vector((w*math.cos(a), 0, zs+w*math.sin(a)))
        f = lambda u, v: out(u)*lerp(1, .985, v)+Vector((0, D*v-.02, 0))
        o71_paint(m, f, 60, 10, lambda u, v: (lambda p: tuple(q*.97 for q in o71_plaster(p.x+7, p.y*2, p.z)))(f(u, v)), flip=True)
        g = lambda u, v: Vector((lerp(-w, w, u), D-.02, v*(zs+math.sqrt(max(0, w*w-lerp(-w, w, u)**2)))))
        o71_paint(m, g, 28, 18, lambda u, v: (lambda p: o71_plaster(p.x+9, 1, p.z))(g(u, v)))
        for s in (-1, 1):
            for j in range(4):
                box(m, R, (s*(w+.085+.018*(j % 2)), .06, zs*(j+.5)/4), (.21+.036*(j % 2), .30, zs/4-.012), R.choice(O71_STONE), 0, bev=.032)
        o71_arc_stones(m, R, w, zs, .19, .30, 17, .06)
    b = MB()
    with put(b, 0, 0, 0):
        W = 2*w-.05
        box(b, R, (0, -.075, .06), (W, .07, .12), O71_DARK, 0, bev=.014)                               # letto a cassettoni
        for x in (-W/2+.05, 0, W/2-.05):
            box(b, R, (x, -.085, .27), (.09, .09, .46), O71_WOOD, 2, bev=.016)
        box(b, R, (0, -.085, .475), (W, .10, .07), O71_WOOD, 0, bev=.018)
        for s in (-1, 1):
            x = s*W/4
            box(b, R, (x, -.075, .275), (W/2-.12, .045, .29), O71_PLANK[1+s], 0, bev=.016)
            box(b, R, (x, -.102, .275), (W/2-.24, .016, .19), O71_PLANK[2], 0, bev=.007)
            o71_ring(b, (x, -.125, .27), .036, .007, BRASS, 16, 'y')
            soft(b, (x, -.118, .295), (.032, .024, .026), BRASS, 2, 0, 10, 6)
        soft(b, (0, .40, .40), (W-.02, .94, .25), '#E4D6BC', 9, .02, 48, 10, dark=.7)
        for i in range(5):                                                                            # testata a doghe curve verso la stufa
            a = lerp(-1, 1, i/4)
            box(b, R, (w-.075, .44+.19*a, .82-.05*a*a), (.040, .17, .56-.10*a*a), O71_PLANK[i % 4], 2, bev=.016)
        curve_seg(b, R, (w-.08, -.03, .98), (w-.08, .44, 1.22), (w-.08, .92, .98), (.085, .070), O71_WOOD, 8)
        for y, s_ in ((.20, 1.), (.62, .96)):
            with put(b, w-.36, y, .645, 90+R.uniform(-7, 7)):
                soft(b, (0, 0, 0), (.42*s_, .36, .17), '#EFE5D2', 3.2, .05, 28, 12, dark=.76)
        def q(u, v):                                                                                   # coperta: cade davanti, rimboccata al muro
            x = lerp(-W/2+.03, w-.54, u)
            t = v*1.30
            y = .84-t
            z = .665+.018*math.sin(u*9+v*4)+.020*n3((u*5, v*4, 2), 1.)
            if y < -.10:
                k = -.10-y
                y = -.142-.020*math.sin(u*26)*min(1, k*5)-.012*math.sin(u*11+1)
                z -= k-.030*min(1, k*9)
            return Vector((x, y, z))
        o71_paint(b, q, 64, 42, o71_quilt_col, two=.006, cls=CLOTH_)
        fo = lambda u, v: q(1., 0)+Vector((-.02+.15*v, -1.25*u*.72, .024+.028*math.sin(math.pi*v)))
        o71_paint(b, fo, 40, 8, lambda u, v: hx('#EFE5D2') if .1 < v < .9 else hx('#C9BBA2'), flip=False, two=.006, cls=CLOTH_)
        box(b, R, (-.18, .84, 1.30), (1.20, .20, .040), O71_WOOD, 0, bev=.012)                          # mensola in fondo all'alcova
        for x in (-.62, .26):
            curve_seg(b, R, (x, .92, 1.10), (x, .90, 1.26), (x, .77, 1.28), (.045, .045), O71_DARK, 4)
        for x, s_, c in ((-.62, .62, None), (-.36, .52, '#D8694A')):
            plant(b, R, x, .83, 1.32, s_, c, 1.0)
        book(b, R, .20, .85, 1.32, '#4F7694', (.20, .15, .045), 12)
        book(b, R, .21, .85, 1.365, '#A8553F', (.17, .13, .038), -8)
        conch(b, R, -.06, .82, 1.32, .8, 30)
        for i in range(5):                                                                            # rampicante che scende dalla mensola
            leaves_dry(b, R, 0, 0, -9, 0)
            x0 = -.68+.09*i
            P = [Vector((x0, .78, 1.46)), Vector((x0-.05, .70, 1.38)), Vector((x0-.06+.02*i, .70, 1.16)), Vector((x0-.02, .71, 1.0+.04*(i % 3)))]
            tube(b, P, .006, .003, '#6E8A3E', 5, PLASTER, 4)
            for j in range(16):
                t = j/15*2.95
                p = P[int(t)].lerp(P[int(t)+1], t % 1)
                leaf_to(b, R, p, p+Vector((R.uniform(-.07, .07), R.uniform(-.06, .02), R.uniform(-.06, .01))), ('#7E9A4A', '#6A8A40', '#94AC58'))
    prop(b, 'cushion', 'o71_cuscinetto', lambda k, Q: o71_paint(k, lambda u, v: (lambda a, e: Vector((.15*abs(math.cos(a))**.6*math.copysign(1, math.cos(a))*math.sin(e), .15*abs(math.sin(a))**.6*math.copysign(1, math.sin(a))*math.sin(e), .055-.055*math.cos(e))))(6.2832*u, math.pi*v), 32, 14, lambda u, v: hx('#C97F5E') if int(u*16) % 2 else hx(O71_CREAM), cls=CLOTH_), .30, .30, .70, 20)
    rm.put(b, -O71_X, yc, 90, 0, 'WallLeft', False)
    rm.box((-O71_X, yc-w, 0), (-O71_X+.17, yc+w, 1.0))


def o71_loft(mb, W, D, prof, col, hole=None, N=80, e=6.):
    """Corpo a pianta di quadrato morbido (centro 0, -D/2): prof = [(aggetto, z)], con i vani tolti cella per cella sul davanti."""
    V, F, K, U = [], [], [], []
    for g, z in prof:
        for i in range(N):
            a = 6.2832*i/N
            c, s = math.cos(a), math.sin(a)
            k = (abs(c)**e+abs(s)**e)**(-1/e)
            x, y = k*c*(W/2+g), -D/2+k*s*(D/2+g)
            w = 1+.006*n3((x*3, y*3, z*3), 1.)
            V.append((x*w, y, z))
            K.append(col(x, y, z))
            U.append(uv(PLASTER, tri_wave(x*.7+.3), tri_wave(z*.7+y*.4+1)))
    for j in range(len(prof)-1):
        for i in range(N):
            f = (j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i)
            c = sum((Vector(V[q]) for q in f), Vector())/4
            if hole and c.y < -D*.8 and hole(c.x, c.z):
                continue
            F.append(f)
    F.append(tuple((len(prof)-1)*N+i for i in range(N)))
    mb.t = None
    mb.add(V, F, U, K)


def o71_cave(mb, w, z0, zs, y, d, col='#4A3028'):
    """Interno buio di un vano ad arco, visto da davanti."""
    P = [(-w, z0), (-w, zs)]+[(w*math.cos(a), zs+w*math.sin(a)) for a in (math.pi*(1-i/10) for i in range(1, 10))]+[(w, zs), (w, z0)]
    c0, c1 = tuple(hx(col)), tuple(q*.45 for q in hx(col))
    k = len(P)
    both(mb, [(x, y, z) for x, z in P]+[(x*.92, y+d, z) for x, z in P], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(k+i for i in range(k))], [uv(PLASTER, .4, .4)]*(2*k), [c0]*k+[c1]*k)


def p_o71_stove(R, top=3.55):
    """La stufa di ceramica: due corpi di maiolica chiara coi tondi azzurri, bocca ad arco, legnaia nella base, canna smaltata poi rame."""
    mb = MB()
    crackle = lambda x, y, z: o71_mix(o71_mix('#D3C6B6', '#C2B1A2', .4+1.1*n3((x, y, z), 2.2)), '#B99C88', max((n3((x, y, z), 6., 3)-.30)*2.2, .55-z*4))
    zz = lambda a, b, n: [lerp(a, b, i/n) for i in range(n+1)]
    box(mb, R, (0, -.60, .02), (1.50, 1.30, .05), O71_STONE[3], 0, bev=.02)                              # lastra di pietra sotto
    for x, y in ((-.5, -1.26), (.0, -1.28), (.5, -1.25)):
        box(mb, R, (x, y+.03, .025), (.48, .16, .055), R.choice(O71_STONE), 0, bev=.02)
    niche = lambda x, z: abs(x) < .25 and .09 < z and (z < .22 or math.hypot(x/1.0, (z-.22)/.62) < .25)
    o71_loft(mb, 1.24, 1.02, [(.02, .04), (.02, .09)]+[(0, z) for z in zz(.10, .42, 12)]+[(.015, .435), (.035, .45), (.04, .47), (.03, .49), (0, .50), (-.12, .502)], crackle, niche)
    o71_cave(mb, .25, .085, .13, -1.015, .55)
    tube(mb, [(-.26, -1.025, .08), (-.26, -1.025, .20)]+[(.26*math.cos(a), -1.025, .22+.165*math.sin(a)) for a in (math.pi*(1-i/8) for i in range(9))]+[(.26, -1.025, .20), (.26, -1.025, .08)], .022, col=O71_BLUE, n=9, reg=PLASTER, k=3)
    for i, (x, z) in enumerate(((-.15, .13), (-.02, .13), (.13, .135), (-.09, .235), (.06, .24))):       # ceppi al caldo, pronti
        log(mb, R, (x, -1.02+.02*(i % 3), z), (x+.01, -.60, z), .055, .052, wob=.12)
    W, D, z0 = .98, .80, .50
    mouth = lambda x, z: abs(x) < .19 and .60 < z and (z < .78 or math.hypot(x, z-.78) < .19)
    with put(mb, 0, -.08, 0):
        o71_loft(mb, W, D, [(.03, z0), (.035, .52), (.02, .55)]+[(0, z) for z in zz(.56, 1.30, 26)]+[(.012, 1.31), (.035, 1.33), (.045, 1.355), (.035, 1.385), (.0, 1.40), (-.10, 1.402)], crackle, mouth)
        o71_cave(mb, .19, .595, .78, -D+.004, .46, '#5A3020')
        y = -D-.012
        A = [(-.205, y, .59), (-.205, y, .70), (-.205, y, .78)]+[(.205*math.cos(a), y, .78+.205*math.sin(a)) for a in (math.pi*(1-i/9) for i in range(1, 9))]+[(.205, y, .78), (.205, y, .70), (.205, y, .59)]
        tube(mb, A, .024, col=BRASS, n=10, reg=PLASTER, k=3)
        for i in range(9):                                                                            # ghiera di piastrelle azzurre
            a = math.pi*(i+.5)/9
            with put(mb, .272*math.cos(a), y+.006, .78+.272*math.sin(a), 0, 0, 90-math.degrees(a)):
                box(mb, R, (0, 0, 0), (.086, .030, .085), (O71_BLUE, O71_SKY)[i % 2], 0, bev=.010)
        box(mb, R, (0, y-.045, .575), (.52, .13, .035), IRONC, 0, bev=.008)
        for i in range(5):
            rod(mb, (-.14+.07*i, y-.01, .605), (-.14+.07*i, y-.01, .675), .007, IRONC)
        rod(mb, (-.18, y-.01, .675), (.18, y-.01, .675), .008, IRONC)
        with put(mb, 0, -D+.24, .615):
            embers(mb, R, .32, .30, 18, .055, .85)
            for a, q in ((20, 0), (-24, .045)):
                with put(mb, 0, 0, .035+q, a):
                    log(mb, R, (-.13, 0, 0), (.13, 0, .01), .032, .030, wob=.15)
        with put(mb, 0, -D+.22, .66):
            flame(mb, R, .26, .20, 3)

        def disc(x, y_, z, rz, r=.066, k=0):                                                          # i tondi azzurri: cavetto, anello chiaro, stella
            with put(mb, x, y_, z, rz):
                with m_rot_x(mb):
                    turn(mb, [(r*1.18, -.004, .7), (r*1.18, .010, 1), (r*1.05, .017, 1.05), (r*.95, .010, .75)], '#C9BBA8', reg=PLASTER, n=18)
                    turn(mb, [(r*.96, .008, .85), (r*.5, .003, .92), (0, .002, .95)], (O71_BLUE, '#7298B2', '#4F7694')[k % 3], reg=PLASTER, n=18)
                    for i in range(6):
                        with put(mb, 0, 0, .006, 60*i+15):
                            with tint(mb, O71_CREAM):
                                quad(mb, [(0, -.010, .002), (r*.70, 0, .004), (0, .010, .002)], PLASTER, 1.)
        for i in range(5):
            disc(-.36+.18*i, -D, 1.225, 0, .066, i)
        for s in (-1, 1):
            for j in range(3):
                disc(s*.385, -D, .66+.17*j, 0, .056, j+1)
            for i in range(4):
                for j in range(3):
                    if (i+j) % 2 == 0:
                        disc(s*W/2, -.13-.18*i, .70+.26*j, 90*s, .066, i+j)
        box(mb, R, (.08, -.52, 1.412), (.60, .46, .026), IRONC, 0, bev=.008)                            # piastra per cuocere
        for r_ in (.12, .07):
            o71_ring(mb, (.21, -.52, 1.424), r_, .004, '#2E2B2A', 28)
        iron_kettle(mb, R, .20, -.52, 1.427, 1.02, '#5E6E78', 160)
        # canna: tre tamburi di maiolica con fasce azzurre, poi rame con collari d'ottone
        x, y = -.22, -.24
        turn(mb, [(.20, 1.395, .7), (.20, 1.43, 1), (.165, 1.46, .9), (.150, 1.49, .9)], O71_WHITE, (x, y, 0), PLASTER, 34, sm=1)
        for i in range(3):
            z = 1.49+.24*i
            turn(mb, [(.148, z, .75), (.155, z+.012, 1), (.155, z+.228, 1), (.148, z+.24, .75)], O71_WHITE, (x, y, 0), PLASTER, 34)
            turn(mb, [(.157, z+.09, .9), (.163, z+.10, 1), (.163, z+.14, 1), (.157, z+.15, .9)], (O71_BLUE, O71_SKY, O71_BLUE)[i], (x, y, 0), PLASTER, 34)
        turn(mb, [(.150, 2.21, .8), (.178, 2.225, 1), (.178, 2.25, 1), (.11, 2.29, .9)], BRASS, (x, y, 0), PLASTER, 34)
        turn(mb, [(.092, 2.26, .9), (.092, top+.05, 1)], COPPER, (x, y, 0), PLASTER, 28)
        for z in (2.62, 3.02):
            turn(mb, [(.092, z-.03, .7), (.102, z-.02, 1), (.102, z+.02, 1), (.092, z+.03, .7)], BRASS, (x, y, 0), PLASTER, 28)
        turn(mb, [(.20, top-.03, .8), (.19, top-.055, 1), (.095, top-.075, .9)][::-1], IRONC, (x, y, 0), PLASTER, 28)
        rod(mb, (x, y-.09, 2.48), (x+.0, y-.17, 2.48), .007, IRONC)
        soft(mb, (x, y-.18, 2.462), (.036, .036, .036), BRASS, 2, 0, 10, 7)
    for i, x in enumerate((.50, .56)):                                                                # attizzatoio e paletta appesi al fianco
        rod(mb, (.52, -.30-.12*i, 1.06), (.575, -.30-.12*i, 1.08), .006, IRONC)
        rod(mb, (.565, -.30-.12*i, 1.07), (.565, -.30-.12*i, .62), .008, IRONC)
        o71_ring(mb, (.565, -.30-.12*i, 1.085), .017, .005, BRASS, 14, 'x')
    box(mb, R, (.565, -.42, .57), (.016, .085, .12), IRONC, 0, bev=.004)
    return mb


def o71_herb(mb, R, x, y, z, L, w, col, k=64, tip=None):
    """Mazzo appeso a testa in giu': gambi, legatura azzurra, foglie vere e spighe in punta."""
    c0 = Vector((x, y, z))
    rod(mb, (x, y, z), (x, y, z-.05), .004, ROPE, n=5)
    for i in range(9):
        a = .698*i+R.random()*.4
        rod(mb, (x+.014*math.cos(a), y+.014*math.sin(a), z-.035), (x+w*.42*math.cos(a), y+w*.42*math.sin(a), z-L*R.uniform(.62, .86)), .0034, '#7E8248', .002, 4)
    turn(mb, [(.018, -.085, .8), (.024, -.075, 1), (.024, -.055, 1), (.018, -.045, .8)], O71_BLUE, (x, y, z), PLASTER, 12)
    for i in range(k):
        t = (i+R.random())/k
        a = 2.4*i
        r = w*(.16+.40*math.sin(math.pi*min(1, .12+.80*t)))*R.uniform(.55, 1.)
        p = c0+Vector((r*math.cos(a), r*math.sin(a), -.09-(L-.12)*t))
        q = R.uniform(.045, .078)
        leaf_to(mb, R, p, p+Vector((math.cos(a)*q*.62, math.sin(a)*q*.62, -q*.75)), col)
        if tip and t > .55 and i % 3 == 0:
            for j in range(3):
                soft(mb, tuple(p+Vector((.010*j*math.cos(a), .010*j*math.sin(a), -.018*j-.02))), (.017-.003*j, .017-.003*j, .024), tip, 2, 0, 5, 3)


O71_GREEN = (('#6E8E48', '#87A35A', '#59793C'), ('#8C9C5C', '#A3AC68', '#75854A'), ('#7E9A7A', '#96AE8C', '#668468'))


def p_o71_herb_table(R):
    """Tavolo delle erbe: piano spesso su due cavalletti, telaio di tondi legati sopra, mazzi ad asciugare, vasetti vivi e mortaio."""
    mb = MB()
    w, d, h = 1.56, .74, .80
    for i in range(3):
        box(mb, R, (R.uniform(-.012, .012), -d/2+d*(i+.5)/3, h-.032), (w, d/3-.005, .064), O71_PLANK[i], 0, bev=.016)
    for s in (-1, 1):
        x = s*(w/2-.20)
        for q in (-1, 1):
            curve_seg(mb, R, (x+s*.05, q*.32, 0), (x, q*.26, .36), (x, q*.20, h-.06), (.085, .085), O71_WOOD, 5)
        box(mb, R, (x, 0, h-.10), (.09, d-.08, .08), O71_WOOD, 1, bev=.016)
        box(mb, R, (x+s*.02, 0, .22), (.07, .56, .07), O71_DARK, 1, bev=.014)
    box(mb, R, (0, 0, .24), (w-.36, .09, .06), O71_DARK, 0, bev=.014)
    for i in range(2):
        box(mb, R, (0, -.10+.20*i, .285), (w-.44, .185, .028), O71_PLANK[2+i], 0, bev=.008)
    for s in (-1, 1):                                                                                 # telaio: due forcelle, corrente, traverse
        x = s*(w/2-.05)
        rod(mb, (x, .10, h-.18), (x+s*.03, .10, 1.92), .024, '#8A5C3A', .019, 10, W_PAINT[1])
        rod(mb, (x+s*.02, .10, 1.42), (x+s*.03, -.10, 1.86), .015, '#8A5C3A', .012, 8, W_PAINT[1])
        lash(mb, (x+s*.018, .10, 1.44), .024, (0, 0, 1), 4, .006)
        rod(mb, (x+s*.03, -.24, 1.86), (x+s*.03, .32, 1.90), .017, '#8A5C3A', n=9, reg=W_PAINT[1])
        lash(mb, (x+s*.03, .10, 1.885), .026, (0, 1, 0), 4, .006)
        box(mb, R, (x, .10, h-.13), (.08, .08, .06), IRONC, 0, bev=.006)
    for y, z in ((-.19, 1.88), (.05, 1.91), (.27, 1.915)):
        rod(mb, (-w/2-.10, y, z), (w/2+.10, y, z), .015, '#96683F', n=9, reg=W_PAINT[1])
    for i in range(10):                                                                               # mazzi corti: sotto si lavora in piedi
        y = (-.19, .27, .05)[i % 3]
        o71_herb(mb, R, -.66+.147*i, y, 1.89, R.uniform(.34, .46), R.uniform(.14, .19), O71_GREEN[i % 3], 48, ('#7E78B8', None, '#C98AA0', '#D9A84A', None)[i % 5])
    for x, y, s, c, t in ((-.05, .20, .66, None, 1.1), (.20, .22, .56, '#8A7AB8', 1.2), (.44, .17, .70, None, 1.0), (.64, .22, .52, '#E3C24A', .9)):
        plant(mb, R, x, y, h, s, c, t)
    prop(mb, 'mortar', 'o71_mortaio', lambda m, Q: merge(m, (lambda k: (mortar(k, Q, 0, 0, 0), k)[1])(MB()), 0, 0, 0, 0, 1.45), -.56, .08, h, 200)
    box(mb, R, (-.16, -.16, h+.011), (.40, .24, .022), '#B98A5C', 0, bev=.008)
    prop(mb, 'herbs', 'o71_salvia', lambda m, Q: herb_pile(m, Q, 0, 0, 0, 12, '#8AA082'), -.17, -.15, h+.023, 10)
    prop(mb, 'knife', 'o71_roncolino', lambda m, Q: (rod(m, (-.10, 0, .012), (0, 0, .012), .011, O71_DARK, n=9, reg=W_PAINT[1]), curve_seg(m, Q, (0, 0, .008), (.06, .0, .008), (.09, -.045, .008), (.018, .004), STEEL, 5)), .13, -.21, h, 20)
    bowl(mb, .42, -.16, h, .105, O71_BLUE, '#8A9A5E')
    jar(mb, .62, -.10, h, '#D8CBB8', .17, .06, .7, '#B98A5C')
    jar(mb, .69, .02, h, '#7298B2', .13, .05, .7, '#B98A5C')
    for i, x in enumerate((-.42, .05, .40)):                                                            # sotto: cesti dei semi e panni
        if i == 1:
            folded(mb, R, x, 0, .30, .32, .26, 4, (O71_CREAM, O71_SKY, '#C98A74'))
        else:
            turn(mb, [(0, .30, .5), (.12, .30, .7), (.15, .36, .95), (.165, .47, 1), (.150, .47, .7), (.13, .40, .5), (0, .40, .5)], '#B08A58', (x, 0, 0), THATCH, 24)
            for k in range(3):
                o71_ring(mb, (x, 0, .34+.05*k), .142+.011*k, .011, ('#C9A468', '#9A7244')[k % 2], 22)
            soft(mb, (x, 0, .40), (.25, .25, .09), ('#C9A050', None, '#8E6A52')[i], 2.4, .10, 18, 8)
    return mb


def p_o71_shelf(R, w=1.12, H=2.34, d=.36):
    """Lo scaffale alto delle carte: spalle sagomate, cinque ripiani, rotoli ritti nei vasi, mappamondi di tre eta'."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -d/2, (H-.10)/2), (.065, d, H-.10), O71_WOOD, 2, bev=.016)
        for z in (.55, 1.05, 1.52):
            soft(mb, (s*(w/2-.03), -d-.006, z-.02), (.040, .024, .040), BRASS, 2, 0, 9, 6)
        soft(mb, (s*(w/2-.03), -d/2, H-.11), (.10, .12, .12), O71_DARK, 2.2, 0, 14, 9, W_PAINT[1])
    for i in range(4):
        box(mb, R, (lerp(-w*.375, w*.375, i/3), -.012, H/2-.04), (w/4-.018, .022, H-.14), O71_PLANK[i], 2, bev=.006)
    curve_seg(mb, R, (-w/2+.05, -.03, H-.10), (0, -.03, H+.20), (w/2-.05, -.03, H-.10), (.05, .10), O71_WOOD, 9)
    Z = (.10, .56, 1.04, 1.48, 1.90)
    for i, z in enumerate(Z):
        box(mb, R, (0, -d/2, z-.022), (w-.11, d-.02, .044), O71_PLANK[(i+1) % 4], 0, bev=.010)
        rod(mb, (-w/2+.05, -d+.010, z+.055), (w/2-.05, -d+.010, z+.055), .006, BRASS)
    for i in range(9):                                                                                # in basso i rotoli grandi, coricati
        scroll(mb, R, (-.42+.105*i, -d/2, .145+.075*(i % 2)), d-.06, .044)
    for i in range(6):
        scroll(mb, R, (-.36+.15*i, -d/2+.01, .315), d-.08, .040)
    with put(mb, -.10, -.02, Z[1]):
        fill_archive(mb, R, w-.40, .40, 'books')
    o70_globe(mb, R, .36, -d/2, Z[1], .130, '#5E88A0', '#D0B07A')
    for i in range(12):
        scroll(mb, R, (-.40+.068*(i % 7), -d/2, Z[2]+.036+.062*(i//7)), d-.07, .031)
    o70_globe(mb, R, .28, -d/2, Z[2], .115, '#7A9A86', '#C9A46A')
    for x, c, k in ((-.33, '#7298B2', 7), (.30, '#C08068', 5)):                                        # vasi coi rotoli ritti
        jar(mb, x, -d/2, Z[3], c, .19, .105, .86)
        for i in range(k):
            a = 2.4*i
            q = Vector((x+.045*math.cos(a), -d/2+.045*math.sin(a), Z[3]+.06))
            p = q+Vector((.055*math.cos(a), .035*math.sin(a), R.uniform(.22, .30)))
            rod(mb, q, p, .021, ('#EFE2C2', '#E6D4AC', '#DCC79A')[i % 3], n=10)
    box(mb, R, (-.01, -d/2, Z[3]+.075), (.24, .20, .15), '#8A5A3A', 0, bev=.012)
    box(mb, R, (-.01, -d/2-.104, Z[3]+.10), (.05, .012, .05), BRASS, 0, bev=.004)
    o70_globe(mb, R, -.30, -d/2, Z[4], .135, '#4F7694', '#C9A46A')
    for i in range(5):
        scroll(mb, R, (.20, -.09-.055*i, Z[4]+.034), .46, .030, 'x')
    for i in range(4):
        scroll(mb, R, (.22, -.12-.055*i, Z[4]+.088), .42, .030, 'x')
    for i in range(7):                                                                                # catenella col sestante appesa al fianco
        o71_ring(mb, (w/2+.012, -d*.55, 1.70-.034*i), .016, .0045, BRASS, 10, 'x' if i % 2 else 'y')
    with put(mb, w/2+.022, -d*.55, 1.34, 90):
        tube(mb, [(.13*math.cos(a), 0, .13*math.sin(a)) for a in (math.radians(q) for q in range(210, 331, 12))], .010, col=BRASS, n=8, reg=PLASTER)
        for a in (210, 270, 330):
            rod(mb, (0, 0, .11), (.13*math.cos(math.radians(a)), 0, .13*math.sin(math.radians(a))), .006, '#8E6430')
        turn_y_at(mb, (0, -.008, .11), .030, .018, BRASS)
    return mb


def o71_lens(m, r=.075, col='#CFE6E6'):
    """Lente di vetro nel suo cerchio, asse z."""
    o71_ring(m, (0, 0, .012), r, .008, BRASS, 30)
    for s in (1, -1):
        o71_paint(m, lambda u, v: Vector((r*v*math.cos(6.2832*u), r*v*math.sin(6.2832*u), .012+s*.012*(1-v*v))), 30, 6, lambda u, v: o71_mix(col, '#FFFFFF', .7 if .5 < v < .8 and .1 < u < .3 else .15*v), flip=s > 0, cls=(0., .12))


def p_o71_desk(R, w=1.46, d=.62, h=.79):
    """Scrittoio del guardiano: gambe tornite, due cassetti, alzatina con le boccette, lente a braccio, vetro in lavorazione sul panno."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.026), (w, d/3-.004, .052), O71_PLANK[(i+1) % 4], 0, bev=.013)
    for sx in (-1, 1):
        for y in (-.07, -d+.07):
            turn(mb, [(.026, 0, .7), (.040, .03, 1), (.028, .08, .9), (.040, .30, 1), (.046, .42, 1), (.028, .50, .85), (.044, .54, 1), (.044, h-.05, 1)], O71_WOOD, (sx*(w/2-.08), y, 0), W_PAINT[1], 16, sm=1)
        box(mb, R, (sx*(w/2-.08), -d/2, h-.13), (.05, d-.14, .15), O71_WOOD, 1, bev=.010)
        box(mb, R, (sx*(w/2-.08), -d/2, .16), (.045, d-.14, .045), O71_DARK, 1, bev=.010)
        box(mb, R, (sx*w*.225, -d+.055, h-.125), (w*.38, .04, .13), O71_PLANK[2], 0, bev=.012)
        o71_ring(mb, (sx*w*.225, -d+.018, h-.14), .024, .005, BRASS, 14, 'y')
    box(mb, R, (0, -.05, h-.13), (w-.18, .03, .15), O71_WOOD, 0, bev=.008)
    for x in (-w/2+.05, w/2-.05):                                                                     # alzatina
        box(mb, R, (x, -.09, h+.09), (.035, .16, .18), O71_WOOD, 2, bev=.010)
    box(mb, R, (0, -.09, h+.18), (w-.02, .18, .028), O71_WOOD, 0, bev=.010)
    for i in range(8):
        c = ('#6E9AA8', '#8AA868', '#C98A5A', '#B08AA8', '#D9B45A')[i % 5]
        (bottle(mb, -.62+.10*i, -.09+.02*(i % 2), h+.194, c, .13+.035*(i % 3), .030) if i % 4 != 3 else jar(mb, -.62+.10*i, -.09, h+.194, '#D8CBB8', .11, .042, .7, '#B98A5C'))
    with put(mb, .50, -.10, h+.194, 20):
        o71_armilla(mb)
    for i in range(6):
        scroll(mb, R, (.12+.075*(i % 4), -.10, h+.030+.050*(i//4)), .16, .023)
    o70_chart(mb, R, -.16, -.40, h, .60, .36, 4, 21.)
    with put(mb, .44, -.38, h+.004, 14):                                                               # panno azzurro, polvere rossa e il vetro da lucidare
        o71_paint(mb, lambda u, v: Vector((.34*(u-.5)*(1+.05*math.sin(v*9)), .28*(v-.5)*(1+.06*math.sin(u*8)), .006+.005*math.sin(u*14+v*9))), 22, 18, lambda u, v: hx(O71_CREAM) if min(u, v, 1-u, 1-v) < .07 else hx(O71_SKY), cls=CLOTH_)
        turn(mb, [(0, .010, .6), (.045, .010, .8), (.050, .028, 1), (.043, .026, .7), (0, .022, .8)], '#A85A44', (.10, .07, 0), PLASTER, 20)
    prop(mb, 'instrument', 'o71_vetro', lambda m, Q: o71_lens(m), .42, -.40, h+.018, 0)
    turn(mb, [(0, h, .6), (.065, h, .7), (.068, h+.014, 1), (.018, h+.030, .9), (.012, h+.05, .9), (0, h+.05, .9)], '#8E6430', (-.58, -.30, 0), PLASTER, 22)      # lente a braccio
    tube(mb, [(-.58, -.30, h+.04), (-.58, -.30, h+.24), (-.54, -.33, h+.34), (-.44, -.37, h+.35)], .009, col=BRASS, n=9, reg=PLASTER)
    soft(mb, (-.58, -.30, h+.225), (.036, .036, .036), BRASS, 2, 0, 10, 7)
    with put(mb, -.36, -.40, h+.335, 0, -24):
        o71_lens(mb, .088)
    quill(mb, R, .10, -.23, h)
    prop(mb, 'instrument', 'o71_compasso', o70_dividers, -.12, -.47, h+.008, 25)
    return mb


def o71_rug_col(w, d, a='#2F628A', b='#5A8CAE', c='#B3573C'):
    def col(u, v):
        x, y = (u-.5)*w, (v-.5)*d
        e = min(w/2-abs(x), d/2-abs(y))
        k = 1+.22*n3((x*22, y*5, 2), 1.)+.12*n3((x*2, y*2, 5), 1.)
        if e < .035:
            q = hx(O71_CREAM)
        elif e < .06 or .20 < e < .225:
            q = hx(c)
        elif e < .20:
            t = (x if d/2-abs(y) < w/2-abs(x) else y)/.13
            q = hx(O71_CREAM) if abs((t % 1)-.5)+abs(e-.13)/.12 < .42 else hx(a)
        elif .30 < e < .318:
            q = hx(O71_CREAM)
        else:
            g = abs(((x/.36) % 1)-.5)+abs(((y/.36) % 1)-.5)
            q = hx(c) if g < .11 else hx(O71_CREAM) if g < .16 else hx(b) if g < .36 else hx(a) if e > .318 else hx(b)
        return tuple(min(1., t*k) for t in q)
    return col


def p_o71_rug(R, w=2.3, d=1.5, fold=None):
    """Tappeto azzurro annodato: cornice a rombi, frange, onde del tessuto; fold = tratto arrotolato a sinistra."""
    mb = MB()
    C_ = o71_rug_col(w, d)
    f = lambda u, v: Vector((w*(u-.5), d*(v-.5), .012+.005*math.sin(u*13+v*4)+.004*n3((u*6, v*6, 1), 1.)))
    if fold:
        r = .062

        def g(u, v):
            x = w*u
            y = d*(v-.5)
            if x > fold:
                return Vector((x-w/2, y, .012+.005*math.sin(u*13+v*4)))
            t = (fold-x)/r
            q = r*(1-.050*t)
            return Vector((fold-w/2-q*math.sin(t)*.98, y, .012+r-q*math.cos(t)))
        o71_paint(mb, g, 90, 34, C_, two=.005, cls=CLOTH_)
    else:
        o71_paint(mb, f, round(w/.035), round(d/.035), C_, cls=CLOTH_)
    for s in ((1,) if fold else (-1, 1)):
        for i in range(round(d/.030)):
            y = -d/2+.030*(i+.5)
            rod(mb, (s*(w/2-.005), y, .012), (s*(w/2+.055+R.uniform(0, .02)), y+R.uniform(-.008, .008), .007), .0055, O71_CREAM, .003, 5)
    return mb


def o71_gift(m, Q):
    """Un cannocchiale piccolo, nuovo, col nastro azzurro: e' per qualcuno."""
    with put(m, 0, 0, .040, 0, 0, 90):
        r = .030
        turn(m, [(0, -.17, .5), (r*.62, -.17, .9), (r*.72, -.155, 1), (r*.66, -.14, .9), (r*.66, -.03, 1), (r*.86, -.025, 1), (r*.86, .07, 1), (r*1.02, .075, 1), (r*1.02, .16, 1), (r*1.2, .165, 1), (r*1.2, .185, 1), (r*.95, .185, .5), (0, .178, .4)], BRASS, reg=PLASTER, n=24)
        turn(m, [(r*.89, -.018, .9), (r*.92, .0, 1), (r*.92, .045, 1), (r*.89, .062, .9)], '#8A4A34', reg=PLASTER, n=24)
        turn(m, [(r*1.06, .10, .9), (r*1.10, .105, 1), (r*1.10, .125, 1), (r*1.06, .13, .9)], '#4F86B0', reg=PLASTER, n=24)
    for s in (-1, 1):
        o71_paint(m, lambda u, v: Vector((.115+.010*(v-.5)*2, s*(.004+.050*math.sin(math.pi*u)), .068+.030*math.sin(math.pi*u)*(1-u)+.0*v)), 12, 2, lambda u, v: hx('#5F96BE'), two=.0015, cls=CLOTH_)
        o71_paint(m, lambda u, v: Vector((.115+.012*(v-.5)*2+.012*u, s*(.006+.075*u), .070-.052*u*u)), 8, 2, lambda u, v: hx('#5F96BE'), two=.0015, cls=CLOTH_)
    soft(m, (.115, 0, .064), (.020, .020, .016), '#4F86B0', 2, 0, 10, 7)


def p_o71_chest(R, w=.66, d=.42, h=.26):
    """Forziere del guardiano: quercia e ottone, coperchio bombato aperto, fodera azzurra col regalo sopra."""
    mb = MB()
    t = .028
    for s in (-1, 1):
        box(mb, R, (0, s*(d/2-t/2), h/2), (w, t, h), O71_PLANK[1], 0, bev=.007)
        box(mb, R, (s*(w/2-t/2), 0, h/2), (t, d-.05, h), O71_PLANK[0], 1, bev=.007)
        for x in (-.20, .20):
            box(mb, R, (x, s*(d/2+.004), h/2), (.050, .012, h+.006), BRASS, 0, bev=.004)
            for z in (.05, .13, .21):
                soft(mb, (x, s*(d/2+.012), z-.009), (.018, .014, .018), '#E0B85A', 2, 0, 7, 5)
        for q in (-1, 1):
            box(mb, R, (s*(w/2-.012), q*(d/2-.012), h/2), (.040, .040, h+.012), BRASS, 0, bev=.006)
        tube(mb, [(s*(w/2+.008), -.07, .17), (s*(w/2+.045), -.05, .13), (s*(w/2+.045), .05, .13), (s*(w/2+.008), .07, .17)], .010, col=BRASS, n=8, reg=PLASTER)
    box(mb, R, (0, 0, .012), (w-.02, d-.02, .024), O71_DARK, 0, bev=.004)
    box(mb, R, (0, -d/2-.012, h-.045), (.11, .016, .095), BRASS, 0, bev=.006)
    soft(mb, (0, -d/2-.026, h-.07), (.022, .014, .030), '#4A3428', 2, 0, 8, 6)
    f = lambda u, v: Vector(((w-.07)*(u-.5), (d-.07)*(v-.5), .150+.024*n3((u*5, v*4, 3), 1.)+.070*max(abs(2*u-1)**6, abs(2*v-1)**6)))
    o71_paint(mb, f, 28, 20, lambda u, v: o71_mix('#6F9AB6', '#A9C6D2', .5+1.2*n3((u*5, v*4, 3), 1.)), cls=CLOTH_)
    prop(mb, 'instrument', 'o71_cannocchiale_dono', o71_gift, -.03, -.02, .160, 16)
    scroll(mb, R, (.20, .07, .185), .20, .020)
    with put(mb, 0, d/2-.005, h+.004, 0, -104):                                                         # coperchio: mezzo tamburo ribaltato sui cardini
        K = 9
        for i in range(K):
            a = math.pi*(i+.5)/K
            y, z = -d/2+d/2*math.cos(a), .02+.115*math.sin(a)
            s = math.degrees(math.atan2(.115*math.cos(a), -d/2*math.sin(a)))
            with put(mb, 0, y, z, 0, s):
                box(mb, R, (0, 0, 0), (w, .076, .022), O71_PLANK[i % 3], 0, bev=.005)
                for x in (-.20, .20, -w/2+.02, w/2-.02):
                    box(mb, R, (x, 0, -.012), (.046, .080, .010), BRASS, 0, bev=.003)
        for s in (-1, 1):
            P = [(s*(w/2-.02), -d/2+d/2*math.cos(math.pi*i/12), .012+.108*math.sin(math.pi*i/12)) for i in range(13)]
            both(mb, P, [tuple(range(13))], [uv(W_PAINT[1], .4, .4)]*13, [tuple(hx(O71_WOOD))]*13)
    return mb


def o71_pit(rm, R):
    """La buca sotto la lastra: sponde di pietra, fondo di terra, forziere; la lastra scostata sui rulli, il ferro che l'ha alzata."""
    b = rm.g['Base']
    x0, x1, y0, y1 = O71_PIT
    h = .50
    xc, yc = (x0+x1)/2, (y0+y1)/2
    for a, L, rz in (((x0, y1), x1-x0, 0), ((x1, y1), y1-y0, -90), ((x1, y0), x1-x0, 180), ((x0, y0), y1-y0, 90)):
        with put(b, *a, -h, rz), tint(b, O71_STONE[1]):
            stone_field(b, R, 0, L, 0, h-.03, .10, row=(.15, .20), wd=(.20, .38))
        with put(b, *a, -h, rz):
            with tint(b, '#6A5A50'):
                quad(b, [(0, .03, 0), (L, .03, 0), (L, .03, h), (0, .03, h)], PLASTER, .8)
    f = lambda u, v: Vector((lerp(x0-.05, x1+.05, u), lerp(y0-.05, y1+.05, v), -h+.03+.04*n3((u*4, v*4, 1), 1.)))
    o71_paint(b, f, 16, 14, lambda u, v: o71_mix('#8A6A50', '#6E5240', .5+1.3*n3((u*5, v*5, 3), 1.)))
    rm.put(p_o71_chest(R), xc+.04, yc-.02, 168, -h+.055, solid=False)
    for x, y, s in ((x0+.10, y0+.12, .12), (x1-.10, y0+.10, .10), (x0+.12, y1-.14, .09)):
        soft(b, (x, y, -h+.03), (s*1.3, s, s*.8), R.choice(O71_STONE), 2.6, .12, 12, 8)
    # la lastra: grande, irregolare, tirata verso la stanza sopra due rulli
    P = [(-.62, -.40), (-.20, -.50), (.40, -.46), (.63, -.12), (.56, .34), (.10, .47), (-.44, .42), (-.66, .06)]
    with put(b, xc+.26, y1+.40, .115, 7, 4.5):
        tile(b, R, P, '#B0A298', S_PAINT, 0., bev=.035, h=.095, gap=0)
        under(b, P[::-1], '#6E625C', -.094)
        rn = [Vector((x, y, -.094)) for x, y in P]
        with tint(b, '#8A7E78'):
            for a, c in zip(rn, rn[1:]+rn[:1]):
                quad(b, [a, c, c+Vector((0, 0, .075)), a+Vector((0, 0, .075))], S_PAINT[0], .85)
    for y, r in ((y1+.12, .030), (y1+.62, .036)):
        rod(b, (xc-.52, y, r), (xc+1.02, y+.05, r), r, '#96683F', n=14, reg=W_PAINT[1])
    m = MB()                                                                                          # leva di ferro col manico fasciato
    rod(m, (0, 0, .018), (.86, 0, .018), .014, IRONC, n=10)
    box(m, R, (-.03, 0, .016), (.10, .042, .012), IRONC, 0, bev=.004)
    rod(m, (.60, 0, .018), (.84, 0, .018), .020, '#8A5A3A', n=12)
    rm.put(m, x1+.13, y0+.05, 82, 0, solid=False)
    rm.box((x0-.10, y0-.05, 0), (x1+.14, y1+.88, .55))


def p_o71_basin(R, top=3.25):
    """L'acqua della cupola: la gronda di rame scende nel serbatoio, il rubinetto riempie la vasca di pietra, lo scarico torna nel pavimento."""
    mb = MB()
    turn(mb, [(.26, 0, .6), (.26, .05, .9), (.19, .09, 1), (.135, .20, .95), (.125, .42, 1), (.17, .56, .95), (.20, .62, .9)], O71_STONE[2], (0, -.30, 0), S_PAINT[0], 30, sm=1)
    turn(mb, [(.18, .60, .6), (.31, .655, .85), (.345, .74, 1), (.350, .80, 1.05), (.335, .825, 1.1), (.300, .815, .9), (.280, .74, .7), (.18, .70, .6), (0, .69, .55)], O71_STONE[0], (0, -.33, 0), S_PAINT[0], 40, sm=1)
    N = 36
    o71_paint(mb, lambda u, v: Vector((.293*v*math.cos(6.2832*u), -.33+.293*v*math.sin(6.2832*u), .785+.002*math.sin(v*26))), N, 10, lambda u, v: o71_mix('#4F9FB4', '#DDF0EE', .75*(math.sin(v*26) > .75)+.25*n3((v*4*math.cos(6.28*u), v*4*math.sin(6.28*u), 1), 1.)), flip=True, cls=(0., .10))
    box(mb, R, (0, -.05, .70), (.50, .12, .24), O71_STONE[1], 0, bev=.03)
    # serbatoio di rame a pancia, con la spia di vetro e il rubinetto
    y = -.20
    turn(mb, [(0, 1.16, .6), (.10, 1.165, .7), (.155, 1.21, .9), (.180, 1.33, 1), (.175, 1.48, 1), (.13, 1.58, 1), (.065, 1.63, .95), (.050, 1.68, .9)], COPPER, (0, y, 0), PLASTER, 34, sm=1)
    for z, r in ((1.24, .170), (1.50, .172)):
        tube(mb, [(r*1.02*math.cos(.1745*i), y+r*1.02*math.sin(.1745*i), z) for i in range(37)], .008, col=BRASS, n=7, reg=PLASTER, k=1)
    for s in (-1, 1):
        tube(mb, [(s*.19, 0, 1.24), (s*.19, y, 1.24)], .013, col=IRONC, n=8, reg=PLASTER)
        box(mb, R, (s*.19, -.012, 1.24), (.06, .024, .11), IRONC, 0, bev=.006)
    tube(mb, [(0, y-.15, 1.215), (0, y-.23, 1.215), (0, y-.255, 1.19), (0, y-.257, 1.13)], .017, .014, BRASS, 12, PLASTER)
    rod(mb, (0, y-.21, 1.22), (0, y-.21, 1.275), .008, BRASS)
    rod(mb, (-.040, y-.21, 1.275), (.040, y-.21, 1.275), .008, BRASS)
    rod(mb, (0, y-.257, 1.13), (.002, y-.257, .79), .0045, '#CFE8EA', .003, 8)
    P = [(0, y, 1.66), (0, y, 1.92), (.10, y+.02, 2.10), (.24, y+.06, 2.24), (.26, y+.07, 2.60), (.26, y+.07, top)]
    tube(mb, P, .036, col=COPPER, n=16, reg=PLASTER, k=7)
    for z in (1.86, 2.40, 2.86):
        x, yy = (0, y) if z < 2 else (.26, y+.07)
        turn(mb, [(.036, z-.02, .7), (.047, z-.014, 1), (.047, z+.014, 1), (.036, z+.02, .7)], BRASS, (x, yy, 0), PLASTER, 20)
        rod(mb, (x, yy, z), (x, .01, z), .010, IRONC)
    o71_ring(mb, (0, -.62, .008), .085, .010, IRONC, 24)                                                # griglia dello scarico
    for i in range(5):
        x = -.056+.028*i
        q = math.sqrt(.083**2-x*x)
        rod(mb, (x, -.62-q, .008), (x, -.62+q, .008), .005, IRONC, n=6)
    # telo, sapone, tazzina di latta
    rod(mb, (.44, 0, 1.24), (.44, -.09, 1.24), .009, IRONC)
    o71_ring(mb, (.44, -.095, 1.16), .080, .008, BRASS, 26, 'y')
    with put(mb, .44, -.095, 1.085):
        for s in (-1, 1):
            o71_paint(mb, lambda u, v: Vector((.21*(u-.5)*(.55+.45*v), s*(.016+.010*math.sin(u*16+s)), -.50*v*(1 if s < 0 else .84))), 26, 14, lambda u, v: hx(O71_BLUE) if .80 < v < .84 or .87 < v < .89 else hx('#EDE2CE'), two=.003, cls=CLOTH_)
    soft(mb, (-.235, -.17, .822), (.085, .055, .034), '#E3CFA0', 3, .03, 16, 8)
    return mb


def p_o71_float_lamp(R, drop=1.0):
    """Lume di vetro soffiato: un galleggiante ambrato nella sua rete, la fiamma dentro."""
    mb = MB()
    mb.hung = True
    r = .185
    z = -drop
    tube(mb, [(0, 0, 0), (0, 0, -drop*.5), (0, 0, z+r+.13)], .010, col=ROPE, n=7, reg=PLASTER)
    lash(mb, (0, 0, z+r+.12), .020, (0, 0, 1), 6, .007)
    with glow(mb, '#FFFFFF'):
        mb.t = None
        N, K = 32, 18
        V, C_ = [], []
        for j in range(K+1):
            q = math.pi*j/K
            for i in range(N):
                a = 6.2832*i/N
                V.append((r*math.sin(q)*math.cos(a), r*math.sin(q)*math.sin(a), z-r*math.cos(q)))
                t = j/K
                C_.append(o71_mix(o71_mix('#C8600F', '#FFB84A', 1-abs(t-.42)*2.8), '#8E3A0A', (abs(t-.45)-.30)*2.2))
        mb.add(V, [(j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i) for j in range(K) for i in range(N)], [uv(PLASTER, .4, .4)]*len(V), C_)
    e = r+.007
    n = 9
    for s in (-1, 1):                                                                                 # rete a rombi
        for i in range(n):
            P = []
            for j in range(13):
                q = lerp(.16, math.pi-.10, j/12)
                a = 6.2832*i/n+s*(j/12)*1.40
                P.append((e*math.sin(q)*math.cos(a), e*math.sin(q)*math.sin(a), z-e*math.cos(q)))
            P.append((.006*math.cos(i), .006*math.sin(i), z+r+.12))
            tube(mb, P, .0052, col='#A8875A', n=5, reg=PLASTER, k=2)
    for i in range(7):
        a = .9*i
        rod(mb, (0, 0, z-r-.005), (.022*math.cos(a), .022*math.sin(a), z-r-.11), .005, '#C9A468', .003, 5)
    lash(mb, (0, 0, z-r-.012), .014, (0, 0, 1), 4, .005)
    return mb


def p_o71_ladder_rack(R, w=1.30):
    """Scaletta appesa alle centine davanti alla stufa: ci finisce di seccare quello che al tavolo e' ancora verde."""
    mb = MB()
    for y in (-.17, .17):
        rod(mb, (-w/2-.08, y, 0), (w/2+.08, y, .012), .022, '#8A5C3A', .019, 11, W_PAINT[1])
    for i in range(6):
        x = lerp(-w/2+.05, w/2-.05, i/5)
        rod(mb, (x, -.215, .002), (x, .215, .010), .014, '#A2744A', n=9, reg=W_PAINT[1])
    for s in (-1, 1):
        for y in (-.17, .17):
            tube(mb, [(s*(w/2-.02), y, .01), (s*(w/2-.02), y*.6, .32), (s*(w/2-.02), 0, .62)], .008, col=ROPE, n=6, reg=PLASTER)
            lash(mb, (s*(w/2-.02), y, .006), .026, (1, 0, 0), 4, .006)
        tube(mb, [(s*(w/2-.02), 0, .60), (s*(w/2-.02), 0, 1.0)], .010, col=ROPE, n=6, reg=PLASTER)
    for i in range(8):
        o71_herb(mb, R, lerp(-w/2+.10, w/2-.10, i/7), (-.17, .17)[i % 2], -.01, R.uniform(.36, .50), R.uniform(.15, .20), (('#A3A068', '#B0A268', '#8A8A52'), ('#94A07E', '#7E8E70', '#A8AC86'), ('#B08A5A', '#A07E4E', '#8E7C4A'))[i % 3], 46, ('#8A7AB0', '#D9B45A', None, '#B8707E')[i % 4])
    return mb


def p_o71_window_seat(R, w=1.62, d=.42, h=.42):
    """Sedile di pietra sotto l'oblo': assi sopra, cuscino a righe azzurre, plaid."""
    mb = MB()
    with tint(mb, O71_STONE[0]), put(mb, 0, -d+.05, 0):
        stone_field(mb, R, -w/2, w/2, 0, h-.05, .12, row=(.15, .19), wd=(.22, .42))
    for s in (-1, 1):
        with tint(mb, O71_STONE[1]), put(mb, s*(w/2-.05), 0 if s > 0 else -d, 0, -90*s):
            stone_field(mb, R, 0, d, 0, h-.05, .12, row=(.15, .19), wd=(.18, .3))
    for i in range(2):
        box(mb, R, (0, -d*(i+.5)/2+.0, h-.025), (w+.07, d/2-.002+.02*(i), .05), O71_PLANK[i], 0, bev=.014)
    f = lambda u, v: (lambda a, e: Vector(((w/2-.09)*math.copysign(abs(math.cos(a))**.22, math.cos(a))*math.sin(e)**.35, -d/2+(d/2-.035)*math.copysign(abs(math.sin(a))**.32, math.sin(a))*math.sin(e)**.35, h+.052-.052*math.copysign(abs(math.cos(e))**.8, math.cos(e))+.008*n3((u*7, v*3, 1), 1.))))(6.2832*u, math.pi*v)
    o71_paint(mb, f, 90, 16, lambda u, v: (lambda p: hx(O71_CREAM) if (p.x/.115) % 1 < .16 else hx('#B96C52') if .46 < (p.x/.115) % 1 < .54 else o71_mix('#3F739A', '#5C8DAE', .5+n3((p.x*9, p.y*9, 1), 1.)))(f(u, v)), cls=CLOTH_)
    return mb


def p_o71_heights(R, h=1.42):
    """Asticella delle altezze: tacche e nastrini, uno per ogni volta che il piccolo e' cresciuto."""
    mb = MB()
    box(mb, R, (0, -.018, h/2+.30), (.15, .036, h), O71_PLANK[2], 2, bev=.012)
    for s in (-1, 1):
        soft(mb, (0, -.040, h/2+.28+s*(h/2-.07)), (.030, .022, .030), BRASS, 2, 0, 9, 6)
    for i in range(23):
        box(mb, R, (-.045+(.012 if i % 4 == 0 else 0), -.037, .42+.055*i), (.050+(.024 if i % 4 == 0 else 0), .004, .006), '#4E3222', 0, bev=.001)
    for i, z in enumerate((.86, .93, 1.02, 1.08, 1.17)):
        c = ('#C06A50', '#D9A84A', '#7E9A6A', '#B0789A', '#4F86B0')[i]
        rod(mb, (.052, -.03, z), (.052, -.050, z), .006, BRASS)
        for q in (0, 1):
            o71_paint(mb, lambda u, v: Vector((.052+(.022+.018*q)*u+.012*(v-.5)*(1-.3*u), -.052-.010*math.sin(u*5+q), z-.10*u-.012*q*u+.010*(v-.5))), 10, 2, lambda u, v: hx(c), two=.0012, cls=CLOTH_)
    return mb


def p_o71_keepsakes(R, w=.92):
    """Mensola dei ricordi di mare: due assi su corde, un veliero di legno, conchiglie, un galleggiante verde."""
    mb = MB()
    for z in (0, .40):
        box(mb, R, (0, -.13, z), (w, .20, .034), O71_PLANK[1 if z else 3], 0, bev=.011)
        for s in (-1, 1):
            soft(mb, (s*(w/2-.07), -.13, z-.060), (.034, .034, .034), ROPE, 2, 0, 9, 6)
    for s in (-1, 1):
        rod(mb, (s*(w/2-.07), 0, .86), (s*(w/2-.07), -.17, .88), .014, IRONC)
        for y in (-.20, -.06):
            tube(mb, [(s*(w/2-.07), -.13, .87), (s*(w/2-.07), y, .42), (s*(w/2-.07), y, -.03)], .008, col=ROPE, n=6, reg=PLASTER, k=3)
    with put(mb, -.12, -.13, .417, 8, 0, 0):                                                           # veliero
        N = 20
        V = []
        for v in (0, .35, .7, 1):
            for i in range(N):
                a = 6.2832*i/N
                V.append((.19*math.cos(a)*(.72+.28*v), .056*math.sin(a)*(.25+.75*v**.6), .030+.062*v+.022*math.cos(a)**2*v))
        with tint(mb, '#A8603F'):
            mb.add(V, [(j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i) for j in range(3) for i in range(N)]+[tuple(range(N))[::-1], tuple(3*N+i for i in range(N))], [uv(W_PAINT[1], .3+q[0], .5+q[1]) for q in V], [.75]*N+[.9]*N+[1.]*2*N, smooth=False)
        for x, h_ in ((.05, .36), (-.08, .29)):
            rod(mb, (x, 0, .08), (x, 0, .08+h_), .005, O71_DARK, n=6)
            o71_paint(mb, lambda u, v: Vector((x-.005+(.10*(1-v)+.045)*(u-.5)*1.6, -.012-.020*math.sin(math.pi*u)*math.sin(math.pi*v), .12+(h_-.07)*v)), 10, 8, lambda u, v: hx('#E9DCC2') if int(v*5) % 2 else hx('#5C8FB2'), two=.0015, cls=CLOTH_)
        for x in (-.10, .10):
            box(mb, R, (x, 0, .014), (.02, .10, .032), O71_DARK, 0, bev=.004)
    soft(mb, (.28, -.13, .417), (.15, .15, .15), '#5E9A86', 2, 0, 20, 14)
    conch(mb, R, -.30, -.13, .017, 1.0, 40)
    book(mb, R, -.02, -.13, .017, '#8A4A3A', (.20, .15, .04), 6)
    for i in range(3):
        soft(mb, (.18+.085*i, -.12-.02*(i % 2), .017), (.075, .060, .034), ('#E8C0AE', '#D9CDB8', '#C99A8A')[i], 2.2, .08, 14, 8)
    return mb


def p_o71_bedside(R, w=.52, d=.44, h=.50):
    """Cassetta da letto col ripiano dei ceppi sotto e la fila delle conchiglie."""
    mb = MB()
    for i in range(2):
        box(mb, R, (0, -d*(i+.5)/2, h-.022), (w+.04, d/2-.004, .044), O71_PLANK[i], 0, bev=.013)
    for sx in (-1, 1):
        for y in (-.045, -d+.045):
            box(mb, R, (sx*(w/2-.03), y, (h-.04)/2), (.06, .06, h-.04), O71_WOOD, 2, bev=.014)
    box(mb, R, (0, -d/2, .10), (w-.06, d-.06, .03), O71_PLANK[2], 0, bev=.008)
    for i, (x, z) in enumerate(((-.15, .17), (-.03, .168), (.10, .172), (-.09, .27), (.04, .268), (-.02, .36))):
        log(mb, R, (x, -d+.02+.02*(i % 3), z), (x+.01, -.03, z), .056, .052, wob=.13)
    ship_lantern(mb, R, -.10, -.20, h, 1.05)
    prop(mb, 'tankard', 'o71_tazza_notte', lambda q, Q: mug(q, 0, 0, 0, '#7298B2', 1.05), .13, -.28, h, 60)
    prop(mb, 'book', 'o71_libro_maree', lambda q, Q: book(q, Q, 0, 0, 0, '#A8604A', (.19, .14, .035)), .13, -.12, h, 78)
    return mb


def o71_stairs(rm, R):
    """Scala di pietra lungo il muro: sei gradini consumati, pianerottolo, corrimano di corda su piantane d'ottone; l'arco e i gradini che salgono alla sala."""
    b = rm.g['Base']
    X, Y = O71_X, O71_Y
    x0, x1 = 3.16, X+.03
    y0, t, st = .55, .30, O71_ARCH[2]/6
    col = ('#B6A9A0', '#A99C94', '#C0B2A6', '#AEA098')
    yl = y0+5*t
    for i in range(6):
        z = st*(i+1)
        y = y0+t*i
        yy = y+t+.03 if i < 5 else Y+.02
        n = 1 if i < 5 else 3
        for j in range(n):
            a, c = lerp(y, yy, j/n), lerp(y, yy, (j+1)/n)
            k = .40+.24*R.random()
            for u0, u1 in ((0, k), (k, 1)):
                p, q = lerp(x0-.035, x1, u0), lerp(x0-.035, x1, u1)
                tile(b, R, rect_poly(p, q, a-.025*(j == 0), c), R.choice(col), S_PAINT, z, bev=.030, h=.075, gap=.004)
        with tint(b, '#93877F'):
            quad(b, [(x0, y, z-st-.02), (x1, y, z-st-.02), (x1, y, z-.05), (x0, y, z-.05)], S_PAINT[1], .78, [(0, 0), (1, 0), (1, .25), (0, .25)])
        rm.box((x0, y, 0), (X, yy, max(.02, z-st) if i < 5 else z))
    W = lambda y: min(6, max(0, math.floor((y-y0)/t)+1))*st                                             # fianco verso la stanza: conci che seguono i gradini
    for i in range(6):
        ya, yb = y0+t*i, (y0+t*(i+1) if i < 5 else Y)
        n = max(1, round((yb-ya)/.31))
        rows = i+1
        for j in range(rows):
            for k in range(n):
                a, c = lerp(ya, yb, k/n), lerp(ya, yb, (k+1)/n)
                a, c = a+(.07 if j % 2 and k else 0), c+(.07 if j % 2 and k < n-1 else 0)
                vouss(b, R, (x0+.030+R.uniform(-.010, .006), (a+c)/2, st*(j+.5)-.02), (0, 1, 0), (-1, 0, 0), c-a, st, .11, R.choice(O71_STONE[:4]))
    # corrimano
    P = []
    for y in (y0+.10, y0+.98, yl+.22, Y-.12):
        z = W(y)
        turn(b, [(.034, z, .7), (.036, z+.02, 1), (.015, z+.05, .9), (.013, z+.40, 1), (.020, z+.43, 1), (.013, z+.46, .9), (.013, z+.84, 1), (.026, z+.87, 1), (.026, z+.91, 1), (0, z+.935, 1)], BRASS, (x0+.045, y, 0), PLASTER, 16)
        P.append(Vector((x0+.045, y, z+.80)))
    for q in (0, -.40):
        Q = []
        for a, c in zip(P, P[1:]):
            Q += [a+Vector((0, 0, q)), a.lerp(c, .5)+Vector((0, 0, q-.065))]
        Q.append(P[-1]+Vector((0, 0, q)))
        tube(b, Q, .017 if q == 0 else .011, col='#B8945E', n=9, reg=THATCH, k=6)
    for a, c in zip(P, P[1:]):
        rm.col.append((Matrix(), [x0, a.y, 0], [x0+.08, c.y, max(a.z, c.z)]))
    rm.info['stair'] = [[(x0+.08+X)/2, y0-.06, 0], [(x0+.08+X)/2, yl+.04, O71_ARCH[2]], .84]
    # arco e tromba della scala oltre il muro
    m = rm.g['WallBack']
    a, w, zf, zs = O71_ARCH
    with put(m, a, Y, 0):
        o71_arc_stones(m, R, w, zs, .15, .30, 9, .08)
        for s in (-1, 1):
            for j in range(5):
                q = lerp(zf, zs, (j+.5)/5)
                box(m, R, (s*(w+.060+.012*(j % 2)), .08, q), (.15+.024*(j % 2), .30, (zs-zf)/5-.012), R.choice(O71_STONE), 0, bev=.028)
        L, rise = 2.3, 1.30
        lift = lambda y: max(0, y-.35)*rise/2.0
        for s in (-1, 1):
            f = lambda u, v: Vector((s*w*1.02, lerp(.0, L, u), lerp(zf-.05, zs+.02+lift(L*u), v)))
            o71_paint(m, f, 24, 18, lambda u, v: (lambda p: o71_plaster(p.x+5, p.y, p.z, zf))(f(u, v)), flip=s > 0)
        g = lambda u, v: Vector((w*1.02*math.cos(math.pi*(1-u)), L*v, zs+lift(L*v)+w*1.02*math.sin(math.pi*(1-u))))
        o71_paint(m, g, 18, 24, lambda u, v: (lambda p: o71_plaster(p.x+5, p.y, p.z, zf))(g(u, v)), flip=True)
        e = lambda u, v: Vector((lerp(-w*1.02, w*1.02, u), L-.02, lerp(zf, zs+w+1.6, v)))
        o71_paint(m, e, 8, 24, lambda u, v: (lambda p: o71_plaster(p.x+2, p.y, p.z, zf))(e(u, v)))
        for i in range(8):
            z = zf+st*(i+1)
            y = .32+.25*i
            tile(m, R, rect_poly(-w-.02, w+.02, y-.02, y+.28), col[i % 4], S_PAINT, z, bev=.028, h=.075, gap=.002)
            with tint(m, '#93877F'):
                quad(m, [(-w-.02, y, z-st), (w+.02, y, z-st), (w+.02, y, z-.05), (-w-.02, y, z-.05)], S_PAINT[1], .8, [(0, 0), (1, 0), (1, .25), (0, .25)])
        tile(m, R, rect_poly(-w-.02, w+.02, -.04, .34), col[1], S_PAINT, zf, bev=.02, h=.075, gap=.002)
    rm.exits += [dict(to='nr_observatory', at=[a, zf, -(Y-.42)])]


def nr_observer_home(R):
    """Casa del guardiano: fuori il mare, dentro le erbe che seccano, e sotto la lastra un cannocchiale piccolo col nastro, ancora da regalare."""
    rm = Room('nr_observer_home')
    X, Y = O71_X, O71_Y
    b = rm.g['Base']
    B = o71_walls(rm, R)
    x0, x1, y0, y1 = O71_PIT
    for q in ((-X-.1, x0, -Y-.1, Y+.1), (x1, X+.1, -Y-.1, Y+.1), (x0, x1, -Y-.1, y0), (x0, x1, y1, Y+.1)):
        c = clip(rect_poly(*q), B)
        under(b, c, '#5E504A', -.04)
        fl_slabs(b, R, c, .58, ('#B5A294', '#A6948A', '#C0AC9A', '#9C8C84', '#B89E90'), .40, .013)
    rim(rm, R, B, '#9A8E86', t=.24)
    poly_box(rm, B, 4.2)
    o71_ceiling(rm, R)
    o71_window(rm, R)
    o71_alcove(rm, R)
    rm.info = dict(size=[2*X, 2*Y, O71_S+O71_F], spawn=[2.62, .05, .28], cam='corner', sky=2.2)
    o71_stairs(rm, R)
    rm.put(p_o71_stove(R, o71_vault(-2.1)), -1.95, Y-.04, 0)
    rm.put(p_o71_window_seat(R), O71_WIN[0], Y-.03, 0)
    rm.put(p_o71_shelf(R), 1.96, Y-.05, 0)
    m = MB()
    jar(m, 0, 0, 0, '#C08068', .42, .165, .84)
    for i in range(8):
        a = 2.4*i
        q = Vector((.07*math.cos(a), .07*math.sin(a), .10))
        p = q+Vector((.085*math.cos(a), .055*math.sin(a), R.uniform(.52, .82)))
        rod(m, q, p, .030, ('#EFE2C2', '#E6D4AC', '#DCC79A')[i % 3], n=12)
        soft(m, tuple(q.lerp(p, .72)-Vector((0, 0, .014))), (.070, .070, .028), O71_BLUE, 3, 0, 10, 5) if i % 3 == 0 else None
    rm.put(m, 2.80, Y-.32, 0)
    rm.put(p_o71_herb_table(R), .95, .10, 0)
    rm.put(p_o71_rug(R, 2.5, 1.65), 1.15, -.72, 0, 0, solid=False)
    rm.put(p_o71_rug(R, 1.70, 1.05), -2.75, 1.42, 90, 0, solid=False)
    rm.put(p_o71_rug(R, 1.45, .95, .42), -.98, -1.95, 6, 0, solid=False)
    # scrittoio, carta, sgabello
    rm.put(p_o71_desk(R), X-.05, -1.38, -90)
    m = MB()
    with put(m, 0, -.035, 0, 0, 90):
        o70_chart(m, R, 0, 0, 0, 1.12, .74, 0, 33., False)
    for s in (-1, 1):
        rod(m, (-.62, -.045, s*.37), (.62, -.045, s*.37), .017, O71_WOOD, n=10, reg=W_PAINT[1])
        for q in (-1, 1):
            soft(m, (q*.63, -.045, s*.37-.021), (.042, .042, .042), BRASS, 2, 0, 10, 7)
    for q in (-.40, .40):
        tube(m, [(q, -.045, .37), (q*.5, -.030, .47), (0, -.02, .55)], .005, col=ROPE, n=5, reg=PLASTER)
    soft(m, (0, -.02, .54), (.03, .04, .03), BRASS, 2, 0, 9, 6)
    rm.put(m, X-.03, -1.42, -90, 1.68, 'WallRight', False)
    m = MB()
    prop(m, 'stool', 'o71_sgabello_alto', lambda q, Q: merge(q, p_stool(Q, .19, .48, O71_WOOD, '#7298B2')), 3.12, -1.42, 0, 20)
    prop(m, 'stool', 'o71_sgabello_erbe', lambda q, Q: merge(q, p_stool(Q, .18, .44, '#8A5C3A')), 1.42, -.62, 0, 50)
    # l'angolo della merenda: due posti, uno piu' basso
    q = MB()
    turn(q, [(.20, 0, .6), (.22, .02, .9), (.07, .08, .9), (.045, .16, 1), (.060, .34, 1), (.040, .50, .9), (.16, .56, .8)], O71_WOOD, reg=W_PAINT[1], n=26, sm=1)
    turn(q, [(0, .56, .6), (.36, .562, .7), (.385, .575, 1), (.380, .605, 1.05), (0, .608, 1)], O71_PLANK[2], reg=W_PAINT[1], n=40)
    bowl(q, -.17, .02, .608, .085, '#7298B2', '#D9A05A')
    bowl(q, .17, .05, .608, .068, '#C98A74', '#D9A05A')
    spoon(q, R, -.05, .09, .608, 70)
    prop(q, 'loaf', 'o71_pane', lambda k, Q: loaf(k, Q, 0, 0, 0, .21), .02, -.17, .608, 12)
    rm.put(q, .40, -2.80, 0)
    prop(m, 'stool', 'o71_sgabello_piccolo', lambda q, Q: merge(q, p_stool(Q, .155, .32, '#9A6C48', '#C97F5E')), .98, -2.68, 0, 10)
    prop(m, 'stool', 'o71_sgabello_grande', lambda q, Q: merge(q, p_stool(Q, .19, .45, O71_WOOD)), -.18, -2.72, 0, 35)
    rm.put(m, 0, 0, solid=False)
    rm.put(p_star_cloth(R, 1.55, .78), -.62, -Y+.05, 180, 2.78, 'WallFront', False)                   # il cielo ricamato, sopra la merenda
    m = p_mug_shelf(R, .80)
    rm.put(m, .40, -Y+.04, 180, 1.42, 'WallFront', False)
    rm.put(p_o71_basin(R, o71_vault(2.1)), 2.18, -Y+.04, 180)
    rm.put(p_pegs(R, .80, ((-.22, .34, .98, '#4F7694'), (.24, .24, .56, '#C27A5A'))), -1.02, -Y+.05, 180, 1.72, 'WallFront', False)
    m = MB()
    prop(m, 'boots', 'o71_stivali', lambda q, Q: boots(q, Q, 0, 0, 0, '#6E4A36', 0), -.86, -3.02, 0, 170)
    prop(m, 'boots', 'o71_stivaletti', lambda q, Q: merge(q, (lambda k: (boots(k, Q, 0, 0, 0, '#4F7694', 0), k)[1])(MB()), 0, 0, 0, 0, .66), -1.24, -3.05, 0, 186)
    rm.put(m, 0, 0, solid=False)
    rm.put(p_o71_bedside(R), -X+.05, .02, 90)
    rm.put(p_o71_heights(R), -X+.03, -1.02, 90, 0, 'WallLeft', False)
    o71_pit(rm, R)
    q = -.7071                                                                                        # smusso davanti a sinistra: la mensola dei ricordi di mare
    rm.put(p_o71_keepsakes(R), -X+O71_RAD['fl']*(1+q)+.05, -Y+O71_RAD['fl']*(1+q)+.05, 135, 1.32, 'WallFront', False)
    rm.put(p_a40_broom(R), -3.02, Y-.10, 0, 0, 'WallBack', False)
    rm.put(p_hanging_plant(R, .55, 1.15), 1.62, 2.72, 0, o71_vault(1.62)-.02, 'Ceiling', False)
    # lumi
    F = lambda x, y, z, e, r: rm.light('omni', (x, y, z), '#FFB45E', e, r)
    x, y = -3.18, .0
    rm.put(p_o71_float_lamp(R, .92), x, y, 0, o71_vault(x)-.18, 'Ceiling', False)
    F(x+.12, y, o71_vault(x)-1.10, 1.25, 4.6)
    x, y = -1.90, 1.72
    rm.put(p_o71_ladder_rack(R), x, y, 0, 2.52, 'Ceiling', False)
    x, y = .30, -1.30
    rm.put(p_ship_lantern(R, .62), x, y, 12, o71_vault(x)-.24, 'Ceiling', False)
    F(x, y, o71_vault(x)-1.22, 1.35, 5.2)
    x, y = -.62, 1.30
    rm.put(p_ship_lantern(R, .50), x, y, -14, o71_vault(x)-.18, 'Ceiling', False)
    F(x, y, o71_vault(x)-1.10, 1.1, 4.8)
    for x, y, rz, z, g in ((X-.02, -.28, -90, 1.98, 'WallRight'), (1.42, -Y+.02, 180, 2.0, 'WallFront')):
        m = MB()
        tube(m, [(0, 0, .22), (0, -.12, .30), (0, -.24, .25)], .012, col=IRONC, n=8, reg=PLASTER)
        box(m, R, (0, -.012, .20), (.06, .024, .14), IRONC, 0, bev=.006)
        ship_lantern(m, R, 0, -.24, -.22, 1.15)
        rm.put(m, x, y, rz, z, g, False)
        a = math.radians(rz)
        F(x+math.sin(a)*.72, y-math.cos(a)*.72, z-.10, .80, 4.4)
    F(O71_ARCH[0], Y+1.15, 2.75, .8, 3.0)
    rm.light('omni', (-1.95, Y-1.45, .80), '#FF8A3C', .8, 3.4, True)
    return rm


ROOMS.update(nr_observer_home=nr_observer_home)
THEME_OF.update(nr_observer_home='d42_inn')
FEW.update(nr_observer_home=12)
