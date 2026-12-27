# Interni delle Strette: la casa rosa sulle terrazze. Due anziani, agrumi in vaso, marmellate e saponi per il porto.
# Guscio: rettangolo con volta bassa a nervature, zoccolo di piastrelle a onde, giardino d'inverno nel bow-window sul mare.
O77_X, O77_Y, O77_Z, O77_RISE = 4.20, 3.30, 2.34, .78                                                 # mezze misure, imposta della volta, freccia
O77_PINK, O77_PINK2, O77_WHITE = '#E8B6A4', '#DFA392', '#F1ECE0'
O77_BLUE, O77_MID, O77_SKY, O77_LEMON = '#2C5796', '#3F78B4', '#8DB8D2', '#EBC63A'
O77_WOOD, O77_DARK, O77_HONEY = '#8E623E', '#6E4A30', '#B98A56'
O77_VAULT = ('#DCC6A2', '#D2B992', '#E4D1B0', '#CDB289')
O77_FRUIT = dict(limone=('#EBC63A', '#F4DE78'), arancia=('#E28A2A', '#F2AE4A'), rosa=('#E89A6A', '#E0685E'), lime=('#8FB04A', '#C6DA82'))
O77_XB, O77_BW = 1.90, 2.70                                                                           # centro e larghezza del bow-window


def o77_vz(y):
    """Quota della volta alla distanza y dal colmo."""
    r = (O77_Y**2+O77_RISE**2)/(2*O77_RISE)
    return O77_Z+O77_RISE-(r-math.sqrt(r*r-y*y))


@__import__('contextlib').contextmanager
def o77_mat(mb, k):
    """Superficie (metallo, ruvidita') per i pezzi costruiti dentro il blocco."""
    o = getattr(mb, 'cls', None)
    mb.cls = k
    try:
        yield
    finally:
        mb.cls = o


# ---------- piastrelle dipinte
def o77_tile(m, x, z, s, sz, col, q=1.):
    """Piastrella di parete smussata, base in (x, z) a sinistra in basso."""
    g, b = .003, .009
    a0, a1, c0, c1 = x+g, x+s-g, z+g, z+sz-g
    V = [(a0, -.018, c0), (a1, -.018, c0), (a1, -.018, c1), (a0, -.018, c1), (a0+b, -.034, c0+b), (a1-b, -.034, c0+b), (a1-b, -.034, c1-b), (a0+b, -.034, c1-b)]
    with tint(m, col):
        m.add(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [uv(PLASTER, .4+.02*i, .4) for i in range(8)], [.72*q]*4+[q]*4, smooth=False)


def o77_paint(m, P, W, col, y=-.0352):
    """Pennellata: nastro lungo i punti (x, z) con mezza larghezza W."""
    V = []
    for k, (a, b) in enumerate(P):
        c, e = P[max(0, k-1)], P[min(len(P)-1, k+1)]
        t = Vector((e[0]-c[0], e[1]-c[1])).normalized()
        V += [(a-t.y*W[k], y, b+t.x*W[k]), (a+t.y*W[k], y, b-t.x*W[k])]
    with tint(m, col):
        m.add(V, [(2*k+1, 2*k+3, 2*k+2, 2*k) for k in range(len(P)-1)], [uv(PLASTER, .2+.02*(k % 20), .4) for k in range(len(V))], [1.]*len(V), smooth=False)


def o77_wave(m, x, z, s, sz, col, foam=O77_WHITE):
    """Onda dipinta dentro una piastrella: dorso pieno, ricciolo bianco e blu."""
    e = .012
    U = [i/9 for i in range(10)]
    H = [.26+.44*u**1.7 for u in U]
    X = lambda u: x+e+(s-2*e)*u
    Z = lambda v: z+e+(sz-2*e)*v
    V = [q for u, h in zip(U, H) for q in ((X(u), -.0350, Z(0)), (X(u), -.0350, Z(h)))]
    with tint(m, col):
        m.add(V, [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(9)], [uv(PLASTER, .3+.01*k, .4) for k in range(20)], [c for _ in U for c in (.86, 1.06)], smooth=False)
    cx, cz, r = .70, .66, .21
    C_ = [(X(cx+r*(1-.68*k/13)*math.sin(1.9-5.4*k/13)), Z(cz+r*(1-.68*k/13)*math.cos(1.9-5.4*k/13))) for k in range(14)]
    o77_paint(m, C_, [lerp(.0085, .004, k/13) for k in range(14)], col, -.0356)
    o77_paint(m, [(X(u), Z(.10+.36*u**1.7)) for u in U[::2]], [.0035]*5, foam, -.0357)


def o77_dado(m, R, a, b, rows=3, s=.225, z0=.03):
    """Zoccolo di piastrelle a onde blu e bianche, con toro blu e filo giallo in cima."""
    n = max(1, round((b-a)/s))
    q = (b-a)/n
    with o77_mat(m, GLAZE):
        with tint(m, '#BDB6A8'):
            quad(m, [(a, -.019, 0), (b, -.019, 0), (b, -.019, z0+rows*s), (a, -.019, z0+rows*s)], PLASTER, .85)
        for j in range(rows):
            for i in range(n):
                k = R.uniform(.95, 1.03)
                o77_tile(m, a+q*i, z0+s*j, q, s, ('#EFEEE6', '#E9ECE8', '#F3EFE4')[R.randrange(3)], k)
                o77_wave(m, a+q*i, z0+s*j, q, s, (O77_BLUE, O77_MID, '#5E93C0')[j] if (i+j) % 5 else (O77_MID, O77_BLUE, O77_MID)[j])
        zt = z0+rows*s
        P = ((-.018, 0), (-.046, .004), (-.056, .022), (-.050, .042), (-.018, .048))
        for (y0, h0), (y1, h1) in zip(P, P[1:]):
            with tint(m, O77_BLUE):
                quad(m, [(a, y0, zt+h0), (b, y0, zt+h0), (b, y1, zt+h1), (a, y1, zt+h1)], PLASTER, .8+.3*(h1/.048))
        with tint(m, O77_LEMON):
            quad(m, [(a, -.030, zt+.048), (b, -.030, zt+.048), (b, -.030, zt+.060), (a, -.030, zt+.060)], PLASTER, 1.)


# ---------- agrumi
def o77_fruit(mb, R, x, y, z, k='limone', s=.042):
    """Agrume intero coricato, buccia lucida."""
    c = O77_FRUIT[k][0]
    if k == 'limone':
        k48_lemon(mb, R, x, y, z, s)
        return
    with o77_mat(mb, WAX):
        soft(mb, (x, y, z), (2*s, 2*s, 1.9*s), c, 2, .015, 12, 8)
        soft(mb, (x+s*.25, y-s*.2, z+1.84*s), (.012, .012, .008), '#6E8A3E', 2, 0, 5, 4)


def o77_half(mb, x, y, z, k='arancia', s=.044, rx=0, rz=0):
    """Mezzo agrume col taglio in su: buccia, albedo bianco, spicchi."""
    rind, pulp = O77_FRUIT[k]
    with put(mb, x, y, z, rz, rx), o77_mat(mb, WAX):
        turn(mb, [(0, 0, .6), (s*.55, s*.12, .75), (s*.92, s*.50, .95), (s, s*.92, 1.), (s*.97, s*.96, 1.05)], rind, reg=PLASTER, n=20)
        n = 20
        A = [6.2832*i/n for i in range(n)]
        V = [(0, 0, s*.955)]+[(q*s*math.cos(a), q*s*math.sin(a), s*.96) for q in (.80, .86, .97) for a in A]
        F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+j*n+n+i, 1+j*n+n+(i+1) % n, 1+j*n+(i+1) % n) for j in (0, 1) for i in range(n)]
        o = mb.t if hasattr(mb, 't') else None
        mb.t = None
        W = hx('#F6EFD8')
        P = hx(pulp)
        mb.add(V, F, [uv(PLASTER, .4, .4)]*len(V), [W]+[W if i % 4 == 0 else P for i in range(n)]+[W]*n+[hx(rind)]*n, smooth=False)
        mb.t = o


def o77_slice(mb, x, y, z, k='limone', s=.040, rz=0, rx=0):
    """Fetta sottile distesa."""
    with put(mb, x, y, z, rz, rx, s=1.):
        o77_half(mb, 0, 0, -s*.90, k, s) if False else None
        n = 20
        rind, pulp = O77_FRUIT[k]
        W, P, C_ = hx('#F6EFD8'), hx(pulp), hx(rind)
        o = getattr(mb, 't', None)
        mb.t = None
        V = [(0, 0, .007)]+[(q*s*math.cos(6.2832*i/n), q*s*math.sin(6.2832*i/n), h) for q, h in ((.80, .007), (.86, .007), (1., .006), (1., 0)) for i in range(n)]
        F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+j*n+n+i, 1+j*n+n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(3) for i in range(n)]
        mb.add(V, F, [uv(PLASTER, .4, .4)]*len(V), [W]+[W if i % 4 == 0 else P for i in range(n)]+[W]*n+[C_]*(2*n), smooth=False)
        mb.t = o


def o77_pot(mb, R, x, y, z, r=.15, h=.24, kind=0):
    """Vaso di maiolica: piede, pancia, labbro, fascia dipinta; terra dentro."""
    body, band = ((O77_WHITE, O77_BLUE), ('#3F78B4', O77_WHITE), ('#E3A493', O77_WHITE), ('#C9784E', '#E8C48E'), (O77_WHITE, O77_LEMON))[kind % 5]
    with put(mb, x, y, z):
        turn(mb, [(0, 0, .5), (r*1.10, 0, .6), (r*1.18, .012, .9), (r*1.18, .028, 1), (r*.8, .024, .7)], body, reg=PLASTER, n=22)
        with o77_mat(mb, GLAZE if kind % 5 != 3 else None):
            turn(mb, [(r*.62, .02, .6), (r*.70, .03, .8), (r*.92, h*.45, 1), (r*.98, h*.80, 1), (r*1.12, h*.84, 1.02), (r*1.14, h*.97, 1.05), (r*1.04, h, 1), (r*.92, h*.95, .6), (r*.9, h*.84, .4)], body, reg=PLASTER, n=26)
            turn(mb, [(r*.945, h*.48, 1), (r*.985, h*.64, 1.05), (r*.992, h*.76, 1)], band, reg=PLASTER, n=26)
            for i in range(9):
                a = 6.2832*i/9
                soft(mb, (r*.86*math.cos(a), r*.86*math.sin(a), h*.22), (r*.22, r*.22, h*.18), band, 2, 0, 7, 5)
        turn(mb, [(r*.93, h*.86, .7), (r*.5, h*.90, .9), (0, h*.92, 1)], '#5E4230', reg=PLASTER, n=16, wob=.06)


def p_o77_tree(R, H=1.05, kind=0, fr='limone', cr=.25, n=62):
    """Alberello di agrumi in vaso di maiolica: fusto nudo, chioma tonda potata, frutti e fiori."""
    mb = MB()
    h = .27
    o77_pot(mb, R, 0, 0, 0, .165, h, kind)
    c = Vector((0, 0, H-cr*.92))
    tube(mb, [(0, 0, h*.8), (.012, .006, lerp(h, c.z, .4)), (-.010, 0, lerp(h, c.z, .8)), (0, 0, c.z)], .018, .013, '#7E6A4A', 8, W_PAINT[1], 4, .1)
    soft(mb, (0, 0, c.z-cr*.82), (cr*1.7, cr*1.7, cr*1.64), '#33522A', 2.1, .18, 12, 8)
    for i in range(n):
        t = 1-2*(i+.5)/n
        a = 2.39996*i
        s = math.sqrt(1-t*t)
        d = Vector((s*math.cos(a), s*math.sin(a), t))
        p = c+d*cr*(.94+.10*n3(d, 2.2, H))
        k48_twig(mb, R, p-d*.06, d+Vector((R.uniform(-.6, .6), R.uniform(-.6, .6), R.uniform(-.4, .3))), .10, 6, .078)
    for i in range(9):
        t = .45-1.2*(i+.5)/9
        a = 2.39996*i+.9
        s = math.sqrt(1-t*t)
        p = c+Vector((s*math.cos(a), s*math.sin(a), t))*cr*1.13
        if fr == 'limone':
            with put(mb, *p, 0, 180+R.uniform(-15, 15)), o77_mat(mb, WAX):
                turn(mb, [(0, -.050, .8), (.012, -.045, .9), (.029, -.026, 1), (.037, 0, 1), (.028, .030, .95), (.008, .050, .8), (0, .054, .7)], R.choice(K48_LEMON), reg=PLASTER, n=9)
        else:
            o77_fruit(mb, R, p.x, p.y, p.z-.03, fr, .036)
    for i in range(9):
        t, a = R.uniform(-.1, .9), R.uniform(0, 6.28)
        s = math.sqrt(1-t*t)
        p = c+Vector((s*math.cos(a), s*math.sin(a), t))*cr*1.17
        for q in range(5):
            leaf_to(mb, R, p, p+Vector((.026*math.cos(1.257*q), .026*math.sin(1.257*q), .010)), ('#FAF4E6',))
    return mb


def p_o77_flowers(R, kind=1, col='#E27F8C', s=1., tall=.24, lots=20):
    """Vaso di fiori della terrazza: gerani, margherite o lavanda, con le corolle vere."""
    mb = MB()
    r, h = .105*s, .16*s
    o77_pot(mb, R, 0, 0, 0, r, h, kind)
    for i in range(lots):
        a = 2.39996*i
        e = R.uniform(.15, 1.)
        p = Vector((r*.5*e*math.cos(a), r*.5*e*math.sin(a), h*.85))
        q = Vector((r*1.75*e*math.cos(a), r*1.75*e*math.sin(a), h+tall*s*(1.05-.55*e*e)*R.uniform(.85, 1.1)))
        tube(mb, [p, p.lerp(q, .5)+Vector((0, 0, .02)), q], .0035, .0022, '#6E8E44', 4, PLASTER, 2)
        for t in (.45, .65, .8):
            w = p.lerp(q, t)
            b = a+R.uniform(-1.6, 1.6)
            leaf_to(mb, R, w, w+Vector((.055*s*math.cos(b), .055*s*math.sin(b), R.uniform(-.005, .03))), ('#6E9A48', '#5C863C', '#86AC58'))
        if i % 2 == 0:
            for g in range(5):
                b = 1.257*g+a
                leaf_to(mb, R, q, q+Vector((.030*s*math.cos(b), .030*s*math.sin(b), .010)), (col, tuple_hex(col, 1.08)))
            soft(mb, (q.x, q.y, q.z-.002), (.014*s, .014*s, .012*s), '#EBC63A', 2, 0, 6, 4)
    return mb


# ---------- guscio
def o77_floor(rm, R):
    """Cotto rosato a ottagoni con i tozzetti blu e gialli."""
    b = rm.g['Base']
    B = rect_poly(-O77_X, O77_X, -O77_Y, O77_Y)
    under(b, B, '#9A7462', -.030)
    s, e = .42, .10
    nx, ny = round(2*O77_X/s), round(2*O77_Y/s)
    sx, sy = 2*O77_X/nx, 2*O77_Y/ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -O77_X+sx*i, -O77_Y+sy*j
            x1, y1 = x0+sx, y0+sy
            tile(b, R, [(x0+e, y0), (x1-e, y0), (x1, y0+e), (x1, y1-e), (x1-e, y1), (x0+e, y1), (x0, y1-e), (x0, y0+e)], R.choice(('#CE9A7C', '#C68E70', '#D6A688', '#CB9478')), PLASTER, gap=.004, bev=.010, var=.08)
    for i in range(1, nx):
        for j in range(1, ny):
            x, y = -O77_X+sx*i, -O77_Y+sy*j
            tile(b, R, [(x, y-e), (x+e, y), (x, y+e), (x-e, y)], (O77_MID, '#EFEAE0')[(i+j) % 2] if (i*3+j) % 7 else O77_LEMON, PLASTER, gap=.005, bev=.008, var=.05)


def o77_walls(rm, R, F, D):
    """Quattro pareti: intonaco rosa conchiglia, zoccolo a onde, ritti di legno, lunette sotto la volta."""
    a, b = O77_XB+O77_X-O77_BW/2, O77_XB+O77_X+O77_BW/2
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        col = O77_PINK2 if g == 'WallBack' else O77_PINK
        with put(m, x, y, 0, rz):
            P = [(0, a, 0), (b, W, 0), (a, b, 2.16)] if g == 'WallBack' else [(0, W, 0)]
            for u0, u1, z0 in P:
                with put(m, u0, 0, 0), tint(m, col):
                    plaster_wall(m, R, u1-u0, O77_Z+.02, z0, foot=.80, st=.22)
            if g in ('WallLeft', 'WallRight'):
                f = lambda u, v: Vector((W*u, -.012-.010*n3((u*5, v*3, 1), 1.), lerp(O77_Z-.02, o77_vz(W*u-W/2)+.06, v)))
                with tint(m, col):
                    sheet(m, f, 36, 6, PLASTER, lambda u, v: .92+.08*n3((u*6, v*2, 4), 1.), lambda u, v: (tri_wave(u*4), .3+.4*v))
            S = {'WallBack': [(3.06, a-.10), (b+.10, W-.10)], 'WallFront': [(.10, D-.72), (D+.72, W-.10)]}.get(g, [(.10, W-.10)])
            for u0, u1 in S:
                if u1-u0 > .15:
                    o77_dado(m, R, u0, u1)
            X = {'WallBack': (.08, a-.09, b+.09, W-.08), 'WallFront': (.08, 2.70, W-2.72, W-.08), 'WallLeft': (.08, 2.35, W-.08), 'WallRight': (.08, 1.62, W-.08)}[g]
            for t in X:
                box(m, R, (t, -.035, O77_Z/2), (.15, .14, O77_Z), O77_WOOD, 2, bev=.022)
            box(m, R, (W/2, -.045, O77_Z-.02), (W, .17, .17), O77_WOOD, 0, bev=.026)
            for t in X[1:-1]:
                for s in (-1, 1):
                    if g == 'WallBack' and s == (1 if t < O77_XB+O77_X else -1):
                        continue
                    curve_seg(m, R, (t+s*.05, -.05, O77_Z-.62), (t+s*.08, -.05, O77_Z-.16), (t+s*.50, -.05, O77_Z-.09), (.09, .09), O77_WOOD)


def o77_vault(rm, R):
    """Volta bassa a botte: tavole chiare e nervature di legno curvate, con le chiavi scolpite a conchiglia."""
    m = rm.g['Ceiling']
    n = 24
    Y = [-O77_Y+2*O77_Y*i/n for i in range(n+1)]
    for i in range(n):
        y0, y1 = Y[i], Y[i+1]
        z0, z1 = o77_vz(y0), o77_vz(y1)
        an = math.atan2(z1-z0, y1-y0)
        c = [-O77_X, -O77_X+2.8+R.uniform(-.9, .9), O77_X-2.8+R.uniform(-.9, .9), O77_X]
        for a, b in zip(c, c[1:]):
            box(m, R, ((a+b)/2, (y0+y1)/2, (z0+z1)/2+.045+R.uniform(-.003, .003)), (b-a-.006, math.hypot(y1-y0, z1-z0)-.004, .045), R.choice(O77_VAULT), 0, Matrix.Rotation(an, 4, 'X'), .008)
    for i in range(7):
        x = lerp(-O77_X+.08, O77_X-.08, i/6)
        P = [Vector((x, y, o77_vz(y)-.055)) for y in (-O77_Y+2*O77_Y*k/18 for k in range(19))]
        for p, q in zip(P, P[1:]):
            v = (q-p)*.05
            seg(m, R, p-v, q+v, (.13, .17), O77_WOOD, .020)
    box(m, R, (0, 0, o77_vz(0)-.075), (2*O77_X, .17, .15), O77_WOOD, 0, bev=.022)
    for i in range(1, 6):
        x = lerp(-O77_X+.08, O77_X-.08, i/6)
        turn(m, [(0, -.075, .8), (.05, -.070, 1), (.115, -.035, 1), (.125, 0, .9)], '#E9D3B4', (x, 0, o77_vz(0)-.150), PLASTER, 20)
        for k in range(8):
            a = .7854*k
            tube(m, [(x+.02*math.cos(a), .02*math.sin(a), o77_vz(0)-.226), (x+.075*math.cos(a), .075*math.sin(a), o77_vz(0)-.212), (x+.118*math.cos(a), .118*math.sin(a), o77_vz(0)-.170)], .008, .012, '#DFA392', 5, PLASTER, 2)


def o77_window(m, R, x, z, w, h, seed=1):
    """Finestra bianca e blu sul mare, davanzale di piastrelle, scuri aperti dipinti."""
    G = globals()
    old = G['view']
    G['view'] = sea_pane
    try:
        window_in(m, R, x, z, w, h, '#E9E2D2', muntins=(1, 1))
    finally:
        G['view'] = old
    for s in (-1, 1):
        with put(m, x+s*(w/2+.09), -.06, z+.02, s*-14):
            box(m, R, (s*.17, -.02, h/2), (.32, .032, h-.02), O77_MID, 2, bev=.008)
            for q in (.24, .76):
                box(m, R, (s*.17, -.042, h*q), (.23, .014, h*.36), '#5E93C0', 2, bev=.005)
            for q in (.12, .5, .88):
                box(m, R, (s*.17, -.040, h*q), (.30, .020, .045), O77_BLUE, 0, bev=.005)


def o77_bay(rm, R):
    """Giardino d'inverno: bow-window a tre facce sul mare, bancale di piastrelle pieno di vasi, tettino a strisce."""
    m = rm.g['WallBack']
    r = O77_BW/2
    P = [(-r, 0), (-.86, .95), (.86, .95), (r, 0)]
    zb, zg, zt = .32, .60, 2.12
    wh = '#EEE7D8'
    with put(m, O77_XB, O77_Y, 0):
        o77_dado(m, R, -r+.02, r-.02, 1, .26, .0)
        box(m, R, (0, -.01, zb+.012), (2*r+.04, .16, .06), O77_HONEY, 0, bev=.018)
        for i in range(13):                                                                          # piano di piastrelle del bancale
            for j in range(5):
                x0, y0 = -1.30+.20*i, .06+.19*j
                p = clip(rect_poly(x0, x0+.2, y0, y0+.19), [(-r, .05), (r, .05), (.86, .95), (-.86, .95)])
                if len(p) > 2:
                    tile(m, R, p, ('#EFEBE0', O77_SKY)[(i+j) % 2], PLASTER, zb+.02, gap=.003, bev=.006, var=.05)
        for k, (p, q) in enumerate(zip(P, P[1:])):
            L = math.dist(p, q)
            an = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
            with put(m, p[0], p[1], 0, an):
                with tint(m, O77_PINK2):
                    quad(m, [(0, 0, zb), (L, 0, zb), (L, 0, zg), (0, 0, zg)], PLASTER, .95)
                box(m, R, (L/2, -.03, zg+.01), (L+.04, .20, .055), wh, 0, bev=.014)
                box(m, R, (L/2, .0, zt+.02), (L+.06, .13, .13), wh, 0, bev=.016)
                box(m, R, (L/2, .0, 1.62), (L, .045, .045), wh, 0, bev=.008)
                nn = 3 if k == 1 else 2
                for i in range(1, nn):
                    box(m, R, (L*i/nn, 0, (zg+zt)/2), (.045, .045, zt-zg), wh, 2, bev=.008)
                for i in range(nn):                                                                  # archetti in cima ai vetri
                    a, w = L*i/nn, L/nn
                    for s in (0, 1):
                        x0 = a+w*s
                        curve_seg(m, R, (x0, 0, zt-.22), (x0, 0, zt-.03), (x0+(w*.38 if s == 0 else -w*.38), 0, zt-.03), (.032, .032), wh, 4)
        for x, y in P:
            box(m, R, (x, y, (zb+zt)/2+.05), (.11, .11, zt-zb+.10), wh, 2, bev=.018)
        for i in range(12):                                                                          # soffitto a doghe bianche e blu
            x0, x1 = lerp(-r, r, i/12), lerp(-r, r, (i+1)/12)
            Yb = lambda x: .95 if abs(x) < .86 else .95*(r-abs(x))/(r-.86)
            with tint(m, (O77_WHITE, '#6E9EC6')[i % 2]):
                quad(m, [(x0, -.02, zt+.10), (x0, max(.0, Yb(x0)), zt+.05), (x1, max(.0, Yb(x1)), zt+.05), (x1, -.02, zt+.10)], PLASTER, 1.)
        N = 9                                                                                        # mantovana smerlata sull'apertura
        V = [(-r-.02, 2.20)]
        for i in range(N):
            for j in range(7):
                a = math.pi*(1-j/6)
                V.append((-r+2*r*(i+.5+.5*math.cos(a))/N, 2.02-.085*math.sin(a)))
        V.append((r+.02, 2.20))
        for i in range(N):
            x0 = -r+2*r*i/N
            w = 2*r/N
            Q = [(x0, 2.24), (x0, 2.05)]+[(x0+w*(.5-.5*math.cos(math.pi*j/8)), 2.05-.10*math.sin(math.pi*j/8)) for j in range(1, 8)]+[(x0+w, 2.05), (x0+w, 2.24)]
            cut_shape(m, Q, -.075, .035, (O77_MID, O77_WHITE)[i % 2])
        box(m, R, (0, -.085, 2.24), (2*r+.30, .16, .13), O77_WOOD, 0, bev=.024)
        with put(m, 0, .99, .30):
            sea_panorama(m, R, 3.7, 1.95, 9)


def o77_garden(rm, R):
    """I vasi del giardino d'inverno: alberelli ai lati, fiori bassi al centro perche' il mare resti libero."""
    y0, z = O77_Y, .345
    g = 'WallBack'
    T = ((-.98, .34, 1.28, 0, 'limone', .26), (-.52, .66, .98, 2, 'arancia', .22), (1.00, .32, 1.34, 1, 'limone', .27), (.58, .68, 1.02, 4, 'rosa', .22))
    for x, y, H, k, fr, cr in T:
        rm.put(p_o77_tree(R, H, k, fr, cr, 56), O77_XB+x, y0+y, R.uniform(0, 360), z, g, False)
    for x, y, k, c, s in ((-.52, .22, 1, '#E27F8C', 1.), (-.18, .30, 0, '#F2EDE2', .9), (.10, .62, 3, '#EBC63A', .95), (.18, .24, 2, '#7E8AC8', .9), (.54, .24, 0, '#E8604E', 1.05), (-.18, .70, 4, '#C98AC0', .85)):
        rm.put(p_o77_flowers(R, k, c, s, .20), O77_XB+x, y0+y, R.uniform(0, 360), z, g, False)
    for x, s in ((-.62, .8), (.66, .75)):
        rm.put(p_hanging_plant(R, .16, s), O77_XB+x, y0+.42, R.uniform(0, 360), 2.12, 'Ceiling', False)


# ---------- cucina in muratura
def p_o77_kitchen(R, w=2.92, d=.68, h=.86):
    """Cucina in muratura: fuoco sotto il paiolo di rame della marmellata, legnaia, acquaio col rubinetto della cisterna, cappa che esce dalla volta."""
    mb = MB()
    pk, wh = '#E4AE9C', '#EFE8DA'
    X = (-w/2, -w/2+1.08, -w/2+1.86, w/2)                                                            # fuoco, legnaia, acquaio
    B = lambda x0, x1, y0, y1, zt, t, col, bev=.022: tile(mb, R, rect_poly(x0, x1, y0, y1), col, PLASTER, zt, bev=bev, h=t, gap=.001, var=.04)
    for i, x in enumerate(X):
        e = .16
        x0 = x if i == 0 else x-e if i == 3 else x-e/2
        B(x0, x0+e, -d, -.02, h-.10, h-.10, pk)
    B(-w/2, w/2, -.10, 0, h-.10, h-.10, pk)
    B(-w/2-.03, w/2+.03, -d-.03, 0, .10, .10, '#C98E7C')
    with tint(mb, '#7A5A4C'):
        for x0, x1 in zip(X, X[1:]):
            quad(mb, [(x0, -.102, .1), (x1, -.102, .1), (x1, -.102, h-.1), (x0, -.102, h-.1)], PLASTER, .8)
    for i, (x0, x1) in enumerate(zip(X, X[1:])):                                                     # fronti ad arco
        a, b = x0+(.16 if i == 0 else .08), x1-(.16 if i == 2 else .08)
        c, r = (a+b)/2, (b-a)/2
        zs, k = h-.36, 14
        rise = .20
        Q = [(c+r*math.cos(math.pi*(1-j/k)), zs+rise*math.sin(math.pi*j/k)) for j in range(k+1)]
        with tint(mb, pk):
            for (p0, q0), (p1, q1) in zip(Q, Q[1:]):
                quad(mb, [(p0, -d, q0), (p1, -d, q1), (p1, -d, h-.09), (p0, -d, h-.09)], PLASTER, .97)
                quad(mb, [(p0, -d, q0), (p0, -d+.22, q0), (p1, -d+.22, q1), (p1, -d, q1)], PLASTER, .72)
        with o77_mat(mb, GLAZE):
            for j in range(k):                                                                       # ghiera di piastrelle alternate
                (p0, q0), (p1, q1) = Q[j], Q[j+1]
                m0, m1 = (Vector((p-c, 0, (q-zs)*r/rise)).normalized() for p, q in (Q[j], Q[j+1]))
                e = .055
                with tint(mb, (O77_BLUE, wh)[j % 2]):
                    quad(mb, [(p0, -d-.012, q0), (p1, -d-.012, q1), (p1+m1.x*e, -d-.012, q1+m1.z*e), (p0+m0.x*e, -d-.012, q0+m0.z*e)], PLASTER, 1.)
    with o77_mat(mb, GLAZE):                                                                         # piano di piastrelle con toro blu
        n = round(w/.20)
        for i in range(n):
            for j in range(3):
                x0 = -w/2+w*i/n
                cx, cy = x0+w/n/2, -d*(j+.5)/3
                if abs(cx-(-w/2+.54)) < .33 and j < 3 or abs(cx-(X[2]+.53)) < .30 and j in (0, 1, 2):
                    continue
                tile(mb, R, rect_poly(x0, x0+w/n, -d*(j+1)/3, -d*j/3), ('#F1EDE2', '#EAE8DE')[(i+j) % 2], PLASTER, h, bev=.006, h=.05, gap=.003, var=.03)
    B(-w/2-.02, w/2+.02, -d-.035, .0, h-.045, .06, wh, .010)
    box(mb, R, (0, -d-.03, h-.028), (w+.06, .055, .062), O77_BLUE, 0, bev=.020)
    # fuoco e paiolo
    fx = -w/2+.54
    with put(mb, fx, -.40, .11):
        embers(mb, R, .50, .30, 30, .06, .85)
        for y, z in ((-.07, 0), (.06, 0), (0, .06)):
            pole(mb, R, (-.20, y, .05+z), (.20, y+.04, .06+z), .036, '#6A4A38')
    with put(mb, fx, -.40, .17):
        flame(mb, R, .34, .22, 3)
    turn(mb, [(.335, h-.01, .7), (.345, h+.012, 1), (.300, h+.022, 1), (.285, h+.005, .7)], O77_BLUE, (fx, -.35, 0), PLASTER, 36)
    B(fx-.35, fx+.35, -d+.0, -.02, h+.001, .05, '#D9C6B4', .008)
    with o77_mat(mb, (.85, .30)):
        turn(mb, [(.20, h+.0, .7), (.268, h+.05, .9), (.290, h+.14, 1), (.292, h+.20, 1.05), (.312, h+.215, 1.15), (.318, h+.225, 1.1), (.300, h+.228, 1), (.278, h+.205, .7), (.272, h+.15, .5)], '#C9703E', (fx, -.35, 0), PLASTER, 40)
        for s in (-1, 1):
            tube(mb, [(fx+s*.285, -.42, h+.17), (fx+s*.36, -.40, h+.20), (fx+s*.36, -.30, h+.20), (fx+s*.285, -.28, h+.17)], .011, col='#B8864A', n=8, reg=PLASTER)
        for i in range(18):
            a = 6.2832*i/18
            soft(mb, (fx+.291*math.cos(a), -.35+.291*math.sin(a), h+.172), (.014, .014, .014), '#E0A060', 2, 0, 6, 4)
    with o77_mat(mb, (0., .12)):                                                                     # marmellata che sobbolle, scorze a galla
        turn(mb, [(.276, h+.165, .82), (.20, h+.172, .95), (.10, h+.176, 1.08), (0, h+.177, 1.15)], '#E08418', (fx, -.35, 0), PLASTER, 30, wob=.03)
        for i in range(22):
            a = 2.4*i
            q = .25*math.sqrt((i+.5)/22)
            s = R.uniform(.014, .034)
            soft(mb, (fx+q*math.cos(a), -.35+q*math.sin(a), h+.168), (s, s, s*.8), ('#F2AE3A', '#F6C860', '#E8942A')[i % 3], 2, 0, 9, 6)
        for i in range(9):
            a = 2.4*i+1
            q = .23*math.sqrt((i+.5)/9)
            p = Vector((fx+q*math.cos(a), -.35+q*math.sin(a), h+.182))
            tube(mb, [p, p+Vector((.022, .012, .008)), p+Vector((.034, .034, 0))], .005, col='#F0B02A', n=5, reg=PLASTER, k=2)
    tube(mb, [(fx+.02, -.36, h+.17), (fx+.12, -.40, h+.36), (fx+.24, -.46, h+.60)], .014, .016, '#A87844', 8, W_PAINT[1])
    # legnaia
    for i, (x, z) in enumerate(((-.17, .16), (0, .15), (.17, .16), (-.09, .28), (.09, .285), (.0, .40))):
        c = (X[1]+X[2])/2+x*1.1
        rod(mb, (c, -.14, z), (c+.01, -d+.05, z), .064, ('#8A6242', '#7A5436')[i % 2], n=11, reg=W_PAINT[1])
        turn_y_at(mb, (c+.01, -d+.047, z), .050, .012, '#D9B88A')
    # acquaio
    sx = X[2]+.53
    with o77_mat(mb, GLAZE):
        for c, s in (((sx, -.10, h-.03), (.62, .10, .14)), ((sx, -d+.07, h-.05), (.62, .11, .22)), ((sx-.28, -.36, h-.03), (.07, .46, .14)), ((sx+.28, -.36, h-.03), (.07, .46, .14))):
            soft(mb, (c[0], c[1], c[2]-s[2]/2+.02), s, wh, 7, .01, 20, 8, dark=.85)
        soft(mb, (sx, -.35, h-.21), (.56, .50, .07), '#DCE4E2', 6, 0, 18, 7)
        for i in range(4):
            o77_paint(mb, [(sx-.25+.13*i+.10*t/6, h-.055+.030*(t/6)**2) for t in range(7)]+[(sx-.25+.13*i+.10+.018*math.cos(q), h-.036+.018*math.sin(q)) for q in (1.3, .3, -.8, -1.9)], [.006]*11, O77_BLUE, -d+.012)
    with o77_mat(mb, (0., .10)):
        with tint(mb, '#9CC4CC'):
            sheet(mb, lambda u, v: Vector((sx-.25+.50*u, -.57+.44*v, h-.075+.003*math.sin(u*17+v*9))), 10, 8, PLASTER, 1., lambda u, v: (.2+.5*u, .2+.5*v))
        for x, y, k in ((-.12, -.42, 'limone'), (.02, -.30, 'arancia'), (.13, -.42, 'limone'), (-.03, -.47, 'rosa')):
            o77_fruit(mb, R, sx+x, y, h-.115, k, .040)
    tube(mb, [(sx+.18, -.30, h-.18), (sx+.18, -.30, .42), (sx+.18, -.24, .26), (sx+.18, -.02, .22)], .030, col='#9A7048', n=10, reg=PLASTER)
    # alzata dipinta
    n = round(w/.20)
    s = w/n
    with o77_mat(mb, GLAZE):
        with tint(mb, '#BDB6A8'):
            quad(mb, [(-w/2, -.014, h), (w/2, -.014, h), (w/2, -.014, h+.62), (-w/2, -.014, h+.62)], PLASTER, .85)
        for i in range(n):
            for j in range(3):
                x0, z0 = -w/2+s*i, h+.005+.20*j
                o77_tile(mb, x0, z0, s, .20, ('#F2EEE2', '#ECEBE2')[(i+j) % 2])
                if j == 0:
                    o77_wave(mb, x0, z0, s, .20, O77_MID)
                elif (i+j) % 2:
                    soft(mb, (x0+s/2, -.034, z0+.062), (.085, .012, .068), O77_LEMON, 2, 0, 12, 6)
                    for q in (-1, 1):
                        a = Vector((x0+s/2+q*.012, -.0375, z0+.128))
                        tint_poly(mb, [a, a+Vector((q*.032, 0, .004)), a+Vector((q*.056, 0, .034)), a+Vector((q*.020, 0, .026))][::q], '#5E8A48')
                else:
                    c = (x0+s/2, z0+.10)
                    for q in range(4):
                        a = 1.5708*q+.785
                        o77_paint(mb, [(c[0]+.012*math.cos(a), c[1]+.012*math.sin(a)), (c[0]+.036*math.cos(a), c[1]+.036*math.sin(a)), (c[0]+.062*math.cos(a), c[1]+.062*math.sin(a))], [.003, .012, .002], O77_BLUE)
        box(mb, R, (0, -.035, h+.635), (w+.02, .050, .040), O77_BLUE, 0, bev=.014)
    # cappa sopra il fuoco: sale fino alla volta
    z0, z1 = 1.66, 2.60
    f = lambda t: (lerp(.56, .27, t**.75), lerp(.60, .34, t**.75))
    K = 8
    for k in range(K):
        (a0, b0), (a1, b1) = f(k/K), f((k+1)/K)
        q0, q1 = lerp(z0, z1, k/K), lerp(z0, z1, (k+1)/K)
        with tint(mb, pk):
            quad(mb, [(fx-a0, -b0, q0), (fx+a0, -b0, q0), (fx+a1, -b1, q1), (fx-a1, -b1, q1)], PLASTER, 1.0)
            quad(mb, [(fx+a0, -b0, q0), (fx+a0, 0, q0), (fx+a1, 0, q1), (fx+a1, -b1, q1)], PLASTER, .9)
            quad(mb, [(fx-a0, 0, q0), (fx-a0, -b0, q0), (fx-a1, -b1, q1), (fx-a1, 0, q1)], PLASTER, .9)
    with tint(mb, '#6E5448'):
        quad(mb, [(fx-.55, 0, z0+.02), (fx+.55, 0, z0+.02), (fx+.55, -.59, z0+.02), (fx-.55, -.59, z0+.02)], PLASTER, .8)
    box(mb, R, (fx, -.62, z0-.02), (1.26, .10, .15), O77_WOOD, 0, bev=.026)
    for s_ in (-1, 1):
        box(mb, R, (fx+s_*.58, -.30, z0-.02), (.09, .62, .13), O77_WOOD, 1, bev=.020)
        curve_seg(mb, R, (fx+s_*.58, -.04, z0-.42), (fx+s_*.58, -.10, z0-.12), (fx+s_*.58, -.44, z0-.07), (.075, .085), O77_WOOD)
    box(mb, R, (fx, -.655, z0+.065), (1.30, .17, .030), O77_HONEY, 0, bev=.008)
    for i, x in enumerate((-.46, -.22, .04, .28, .48)):
        if i % 2 == 0:
            with put(mb, fx+x, -.630, z0+.205, 0, 80), o77_mat(mb, GLAZE):
                turn(mb, [(0, 0, .7), (.06, .002, .8), (.108, .016, 1), (.115, .020, 1.05), (.066, .010, .9), (0, .009, .95)], (O77_WHITE, O77_SKY, '#E9C2B4')[i//2], reg=PLASTER, n=26)
                turn(mb, [(.090, .0165, 1), (.102, .0200, 1)][::-1], O77_BLUE, reg=PLASTER, n=26)
                turn(mb, [(0, .0112, 1), (.034, .0112, 1)][::-1], (O77_LEMON, O77_BLUE, O77_LEMON)[i//2], reg=PLASTER, n=14)
        else:
            with o77_mat(mb, GLAZE):
                turn(mb, [(0, 0, .6), (.040, 0, .8), (.056, .04, 1), (.046, .10, 1), (.034, .12, .9), (.044, .145, 1.05), (.036, .143, .6)], (O77_MID, '#E3A493')[i//2], (fx+x, -.655, z0+.080), PLASTER, 20)
    # cisterna di maiolica con rubinetto: acqua piovana della terrazza
    zc = 1.58
    with o77_mat(mb, GLAZE):
        turn(mb, [(0, 0, .5), (.10, 0, .7), (.150, .05, 1), (.165, .20, 1), (.150, .36, 1), (.10, .41, 1), (.115, .43, 1.05), (.06, .47, 1), (.02, .49, 1), (.03, .52, 1), (0, .535, 1)], O77_WHITE, (sx, -.185, zc), PLASTER, 30, sm=1)
        for a, b in ((.052, .075), (.335, .358)):
            turn(mb, [(.1545, a, 1), (.162, (a+b)/2, 1), (.158, b, 1)], O77_BLUE, (sx, -.185, zc), PLASTER, 30)
        for i in range(8):
            a = .7854*i
            soft(mb, (sx+.158*math.cos(a), -.185+.158*math.sin(a), zc+.17), (.05, .05, .075), O77_MID, 2, 0, 8, 6)
    box(mb, R, (sx, -.17, zc-.02), (.44, .36, .045), O77_HONEY, 0, bev=.012)
    for s_ in (-1, 1):
        curve_seg(mb, R, (sx+s_*.17, -.02, zc-.24), (sx+s_*.17, -.06, zc-.06), (sx+s_*.17, -.28, zc-.05), (.04, .05), O77_WOOD, 5)
    with o77_mat(mb, (.8, .35)):
        rod(mb, (sx, -.32, zc+.045), (sx, -.42, zc+.045), .013, BRASS)
        tube(mb, [(sx, -.40, zc+.045), (sx, -.445, zc+.040), (sx, -.450, zc-.01)], .012, col=BRASS, n=9, reg=PLASTER)
        rod(mb, (sx-.045, -.385, zc+.078), (sx+.045, -.385, zc+.078), .008, BRASS)
        tube(mb, [(sx+.12, -.06, zc+.40), (sx+.14, -.04, zc+.60), (sx+.14, .0, zc+.76)], .018, col='#B0643A', n=9, reg=PLASTER)
    # mensola delle tazze fra cappa e cisterna
    mx = (fx+.62+sx-.24)/2+.02
    box(mb, R, (mx, -.12, 1.62), (.62, .22, .035), O77_HONEY, 0, bev=.010)
    for i in range(4):
        x = mx-.23+.155*i
        rod(mb, (x, -.17, 1.605), (x, -.17, 1.565), .005, BRASS, n=6)
        with put(mb, x, -.17, 1.465, 90*(i % 2)+30, 0):
            with o77_mat(mb, GLAZE):
                turn(mb, [(0, 0, .6), (.030, 0, .8), (.040, .03, 1), (.040, .085, 1), (.034, .083, .6), (.033, .03, .4), (0, .012, .4)], (O77_WHITE, O77_MID, '#E3A493', O77_LEMON)[i], reg=PLASTER, n=18)
                tube(mb, [(.038, 0, .070), (.066, 0, .062), (.062, 0, .030), (.038, 0, .024)], .006, col=(O77_WHITE, O77_MID, '#E3A493', O77_LEMON)[i], n=6, reg=PLASTER)
    for i in range(5):
        with o77_mat(mb, GLAZE):
            turn(mb, [(0, 0, .5), (.040, 0, .7), (.045, .02, 1), (.045, .085+.02*(i % 2), 1), (.030, .105+.02*(i % 2), 1), (.036, .125+.02*(i % 2), 1), (0, .130+.02*(i % 2), 1)], ('#D8B98C', O77_WHITE, '#B9C9A2', O77_SKY, '#E3A493')[i], (mx-.24+.12*i, -.12, 1.638), PLASTER, 16)
    # sul piano: tagliere delle scorze
    cx = (X[1]+X[2])/2+.02
    box(mb, R, (cx, -.36, h+.014), (.44, .30, .026), '#D2A468', 0, Matrix.Rotation(.12, 4, 'Z'), .008)
    for x, y, k, r_ in ((-.10, .05, 'arancia', 20), (-.02, .08, 'arancia', 60), (.09, .05, 'limone', 10)):
        o77_half(mb, cx+x, -.36+y, h+.027, k, .043, 0, r_)
    for i in range(12):
        x, y, a = cx+R.uniform(-.02, .17), -.36+R.uniform(-.12, -.02), R.uniform(0, 6.28)
        p = Vector((x, y, h+.031))
        tube(mb, [p, p+Vector((.025*math.cos(a), .025*math.sin(a), .006)), p+Vector((.05*math.cos(a+.5), .05*math.sin(a+.5), 0))], .0045, col=('#E89A2E', '#EBC63A')[i % 2], n=4, reg=PLASTER, k=2)
    return mb


# ---------- vetrina dei vasetti
O77_JAM = (('#F08A1A', 1.), ('#F2B02A', 1.), ('#E2543A', .95), ('#F4CE4A', 1.), ('#D9466A', .9), ('#EE9C6A', 1.), ('#B8C84A', .95))


def o77_jar(mb, R, x, y, z, k=0, h=.17, r=.050, lit=True):
    """Vasetto di marmellata controluce: vetro acceso dalla finestra, cappuccio di tela, spago."""
    c, q = O77_JAM[k % 7]
    prof = [(0, 0, .30), (r*.90, 0, .34), (r, h*.10, .46), (r, h*.32, .62), (r, h*.56, .74), (r*.92, h*.66, .62), (r*.74, h*.74, .42), (r*.74, h*.86, .36)]
    if lit:
        with glow(mb, c):
            turn(mb, prof, c, (x, y, z), PLASTER, 14)
    else:
        with o77_mat(mb, GLAZE):
            turn(mb, [(a, b, s*1.45) for a, b, s in prof], c, (x, y, z), PLASTER, 14)
    cap = (O77_WHITE, '#E39A92', O77_SKY, O77_LEMON, O77_WHITE, O77_MID)[(k*5+int(abs(x)*37)) % 6]
    with o77_mat(mb, CLOTH_):
        turn(mb, [(r*1.10, h*.72, .75), (r*.82, h*.84, .85), (r*.86, h*.96, 1), (0, h, 1.05)], cap, (x, y, z), PLASTER, 14, wob=.06)
    sh_a_torus(mb, (x, y, z+h*.84), r*.80, .0045, '#B8864A', 10, 4)


def p_o77_jars(R, w=2.10, d=.46, zb=.80, H=1.96):
    """Dispensa davanti alla finestra: credenza dipinta coi rami di limone, tre ripiani sospesi nel vetro, vasetti accesi dal sole."""
    mb = MB()
    c, tr = '#F0EADC', O77_MID
    box(mb, R, (0, -d/2, zb/2), (w-.04, d-.04, zb-.10), c, 0, bev=.014)
    box(mb, R, (0, -d/2, .05), (w, d, .10), tr, 0, bev=.014)
    box(mb, R, (0, -d/2-.01, zb-.02), (w+.06, d+.05, .055), O77_HONEY, 0, bev=.018)
    n = 4
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        W = w/n-.05
        box(mb, R, (x, -d+.012, zb/2+.015), (W, .030, zb-.20), tr, 2, bev=.010)
        box(mb, R, (x, -d-.006, zb/2+.015), (W-.11, .016, zb-.31), c, 2, bev=.006)
        s = 1 if i % 2 else -1
        P = [(x-s*.10, -d-.016, .22), (x+s*.02, -d-.017, .34), (x-s*.05, -d-.017, .46), (x+s*.09, -d-.017, .60)]
        tube(mb, P, .006, .004, '#7A6236', 5, PLASTER, 4)
        for dx, z, a in ((-.02, .29, 1), (.05, .37, -1), (.00, .42, 1), (-.09, .50, -1), (.02, .55, 1), (-.10, .27, -1), (.10, .55, -1)):
            p = Vector((x+s*dx, -d-.018, z))
            q = p+Vector((s*a*.060, -.002, .040))
            t = Vector((-(q-p).z, 0, (q-p).x))*.32
            tint_poly(mb, [p, p.lerp(q, .5)-t, q, p.lerp(q, .5)+t], ('#4E7E44', '#6E9A54')[int(z*100) % 2])
        for dx, z in ((.07, .30), (-.075, .40), (.08, .49)):
            soft(mb, (x+s*dx, -d-.018, z-.03), (.050, .014, .066), O77_LEMON, 2, 0, 10, 7)
        soft(mb, (x-s*(W/2-.03), -d-.018, zb/2+.02), (.034, .034, .034), BRASS, 2, 0, 9, 6)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -.16, (zb+H)/2), (.055, .20, H-zb), c, 2, bev=.012)
        for z in (1.18, 1.56):
            soft(mb, (s*(w/2-.03), -.265, z-.03), (.05, .03, .06), tr, 2, 0, 9, 6)
    box(mb, R, (0, -.16, H), (w+.06, .24, .06), c, 0, bev=.016)
    N = 10
    for i in range(N):
        x0 = -w/2+w*i/N
        W = w/N
        cut_shape(mb, [(x0, H-.02), (x0+W*.12, H-.075), (x0+W*.5, H-.105), (x0+W*.88, H-.075), (x0+W, H-.02)], -.285, .018, (tr, c)[i % 2])
    for z in (1.18, 1.56):
        box(mb, R, (0, -.16, z), (w-.08, .19, .026), O77_HONEY, 0, bev=.007)
        rod(mb, (-w/2+.05, -.250, z+.055), (w/2-.05, -.250, z+.055), .006, BRASS, n=7)
    k = 0
    for z, m in ((zb+.008, 13), (1.193, 14), (1.573, 13)):
        for i in range(m):
            if (z < 1 and i in (5, 6, 7)):
                continue
            x = -w/2+.13+(w-.26)*i/(m-1)+R.uniform(-.006, .006)
            o77_jar(mb, R, x, -.15+R.uniform(-.012, .012), z, k, R.choice((.15, .17, .19)), .053)
            k += 1+R.randrange(3)
    # posto di lavoro: imbuto, vasetti vuoti, spago
    with o77_mat(mb, (.8, .32)):
        turn(mb, [(.010, 0, .6), (.013, .06, .8), (.075, .13, 1), (.082, .135, 1.05), (.070, .132, .7), (.011, .06, .5)], '#C9703E', (-.02, -.30, zb+.16), PLASTER, 22)
    with o77_mat(mb, GLAZE):
        turn(mb, [(0, 0, .5), (.052, 0, .7), (.054, .02, .95), (.054, .12, 1.1), (.040, .15, 1), (.045, .165, 1.05), (.038, .16, .7)], '#D8CDB2', (-.02, -.30, zb+.008), PLASTER, 18)
        turn(mb, [(0, .01, .8), (.050, .012, .9), (.0545, .07, 1), (0, .075, 1.1)], '#E8901E', (-.02, -.30, zb+.010), PLASTER, 18)
    for i in range(3):
        soft(mb, (.22+.13*(i % 2), -.33+.06*(i//2), zb+.008+.004*i), (.12, .12, .010), (O77_WHITE, '#E39A92', O77_SKY)[i], 4, .03, 14, 4)
    turn(mb, [(0, 0, .6), (.034, 0, .8), (.030, .012, 1), (.030, .050, 1), (.034, .062, 1), (0, .063, 1)], '#CBA468', (.48, -.34, zb+.008), PLASTER, 14)
    return mb


# ---------- banco dei saponi
O77_SOAP = ('#EFC9BE', '#F2E6BE', '#C6D9E4', '#F3EFE6', '#E3A493', '#D6DDB6')


def o77_bar(mb, x, y, z, k, rz=0, s=1.):
    """Saponetta con un'onda in rilievo."""
    with put(mb, x, y, z, rz, s=s), o77_mat(mb, WAX):
        soft(mb, (0, 0, 0), (.092, .060, .036), O77_SOAP[k % 6], 5, .015, 12, 5, dark=.80)
        tube(mb, [(-.028, -.006, .0355), (-.012, .008, .037), (.006, -.006, .037), (.026, .006, .0355)], .0032, col=tuple_hex(O77_SOAP[k % 6], .84), n=4, reg=PLASTER, k=2)


def p_o77_soap(R, w=1.62, d=.60, h=.84):
    """Banco dei saponi: lastra chiara, stampo lungo col pane da tagliare, archetto col filo, stampi a conchiglia, catino e olio."""
    mb = MB()
    for sx in (-1, 1):
        for sy in (0, 1):
            turn(mb, [(.034, 0, .7), (.044, .05, 1), (.028, .10, .9), (.036, .30, 1), (.030, .52, 1), (.046, .60, 1), (.046, h-.12, 1)], O77_WHITE, (sx*(w/2-.10), -.09-sy*(d-.18), 0), W_PAINT[1], 14, sm=1)
        box(mb, R, (sx*(w/2-.10), -d/2, h-.10), (.05, d-.16, .11), O77_WHITE, 1, bev=.010)
    for y in (-.07, -d+.07):
        box(mb, R, (0, y, h-.10), (w-.16, .045, .11), O77_WHITE, 0, bev=.010)
    tile(mb, R, rect_poly(-w/2-.03, w/2+.03, -d-.02, 0), '#E4DED2', PLASTER, h, bev=.016, h=.055, gap=.001, var=.02)
    for i in range(5):
        box(mb, R, (0, -d+.09+(d-.18)*i/4, .22), (w-.14, .085, .026), O77_HONEY, 0, bev=.007)
    # stampo lungo e pane di sapone marmorizzato, meta' gia' a fette
    x, y = -.40, -.36
    for q in (-1, 1):
        box(mb, R, (x, y+q*.075, h+.055), (.62, .018, .11), O77_HONEY, 0, bev=.005)
    box(mb, R, (x, y, h+.010), (.62, .15, .018), O77_HONEY, 0, bev=.004)
    box(mb, R, (x-.305, y, h+.055), (.018, .15, .11), O77_HONEY, 1, bev=.005)
    with o77_mat(mb, WAX):
        soft(mb, (x-.10, y, h+.018), (.38, .128, .100), '#F2E4D4', 9, .01, 26, 8, dark=.85)
        for i in range(7):
            tube(mb, [(x-.26+.055*i, y-.05, h+.1185), (x-.245+.055*i, y, h+.1190), (x-.262+.055*i, y+.05, h+.1185)], .006, .004, ('#E39A92', '#D9808A')[i % 2], 5, PLASTER, 2)
        for i in range(4):
            soft(mb, (x+.155+.052*i, y+.004*i, h+.018), (.034, .125, .096), O77_SOAP[0], 8, .01, 18, 8, dark=.85)
    a = [(x+.115, y-.115, h+.13), (x+.115, y-.14, h+.25), (x+.115, y, h+.31), (x+.115, y+.14, h+.25), (x+.115, y+.115, h+.13)]
    tube(mb, a, .011, col=O77_DARK, n=8, reg=W_PAINT[1])
    rod(mb, a[0], a[-1], .0018, '#C9CCC8', n=5)
    # stampi di ottone a conchiglia, pieni
    for i, (px, py) in enumerate(((.10, -.45), (.24, -.45), (.10, -.31), (.24, -.31))):
        with o77_mat(mb, (.75, .35)):
            turn(mb, [(.030, 0, .6), (.034, .004, .8), (.056, .040, 1), (.060, .044, 1.1), (.052, .040, .7)], BRASS, (px, py, h), PLASTER, 16)
        with o77_mat(mb, WAX):
            turn(mb, [(.053, .036, .95), (.030, .042, 1.02), (0, .044, 1.05)], O77_SOAP[i], (px, py, h), PLASTER, 16)
            for q in range(5):
                an = 1.0472*(q-2)
                rod(mb, (px, py-.026, h+.043), (px+.040*math.sin(an*.62), py-.026+.062*math.cos(an*.62), h+.0395), .0035, tuple_hex(O77_SOAP[i], 1.04), n=5)
    # catino dell'impasto col mestone, orciolo dell'olio, petali
    with o77_mat(mb, GLAZE):
        turn(mb, [(0, 0, .5), (.09, 0, .6), (.10, .012, .8), (.16, .085, 1), (.178, .115, 1.08), (.168, .118, 1), (.14, .075, .7), (.10, .06, .6)], O77_MID, (.56, -.34, h), PLASTER, 30)
        turn(mb, [(.150, .088, .9), (.07, .094, 1), (0, .096, 1.03)], '#F1DCCB', (.56, -.34, h), PLASTER, 24, wob=.04)
        turn(mb, [(0, 0, .5), (.055, 0, .7), (.085, .06, 1), (.080, .15, 1), (.035, .21, .95), (.030, .25, 1), (.042, .265, 1.05), (.030, .262, .5)], '#A8B45A', (.70, -.11, h), PLASTER, 22, sm=1)
    tube(mb, [(.54, -.32, h+.085), (.62, -.25, h+.20), (.70, -.20, h+.30)], .011, col=O77_HONEY, n=7, reg=W_PAINT[1])
    for i in range(16):
        p = Vector((.36+R.uniform(-.05, .05), -.13+R.uniform(-.05, .05), h+.004+.002*(i % 4)))
        an = R.uniform(0, 6.28)
        leaf_to(mb, R, p, p+Vector((.026*math.cos(an), .026*math.sin(an), .010)), ('#E27F8C', '#EBC63A', '#F3DCD2', '#9A8AC8'))
    # sotto: cassette di saponi pronti e un orcio
    for i in range(2):
        cx = -.42+.52*i
        box(mb, R, (cx, -d/2, .245), (.44, .34, .016), '#B98A56', 0, bev=.003)
        for q in (-1, 1):
            box(mb, R, (cx, -d/2+q*.17, .30), (.46, .016, .10), '#C9A06A', 0, bev=.004)
            box(mb, R, (cx+q*.225, -d/2, .30), (.016, .34, .10), '#BE9256', 1, bev=.004)
        for k in range(12):
            o77_bar(mb, cx-.155+.104*(k % 4), -d/2-.10+.10*(k//4), .255+.0*(k % 2), k//4+3*i, 90, .95)
    with o77_mat(mb, GLAZE):
        turn(mb, [(0, .235, .5), (.10, .235, .7), (.135, .32, 1), (.125, .43, 1), (.075, .49, .95), (.090, .515, 1.05), (.070, .51, .5)], '#C98A6A', (.58, -d/2, 0), PLASTER, 24, sm=1)
    return mb


def p_o77_rack(R, w=1.62, n=3, d=.24):
    """Rastrelliera dei saponi: ripiani a stecche dove le forme asciugano, mazzetti di lavanda e spago ai pioli."""
    mb = MB()
    H = .30*n
    for s in (-1, 1):
        cut = [(s*w/2, 0)]
        box(mb, R, (s*(w/2-.02), -d/2, H/2+.02), (.035, d, H+.10), O77_MID, 2, bev=.010)
        soft(mb, (s*(w/2-.02), -d/2, H+.06), (.05, .10, .05), O77_LEMON, 2, 0, 10, 7)
    for j in range(n):
        z = .06+.30*j
        for i in range(4):
            box(mb, R, (0, -.035-.058*i, z), (w-.05, .040, .018), O77_HONEY, 0, bev=.005)
        for i in range(10):
            x = -w/2+.12+(w-.24)*i/9
            if j == 1 and i in (4, 5):
                continue
            o77_bar(mb, x, -.12, z+.010, (i//2+j) % 6, 90+R.uniform(-7, 7), 1.12)
            if (i+j) % 3 == 0:
                o77_bar(mb, x+.01, -.12, z+.052, (i//2+j+1) % 6, R.uniform(-20, 20), 1.0)
    z = .06
    rod(mb, (-w/2, -d+.01, z-.03), (w/2, -d+.01, z-.03), .012, O77_WOOD, reg=W_PAINT[1])
    for i in range(4):
        x = -.60+.40*i
        for k in range(12):
            a = .5236*k
            p = Vector((x, -d+.01, z-.06))
            q = p+Vector((.055*math.cos(a), .045*math.sin(a), -.20-.03*(k % 3)))
            rod(mb, p+Vector((0, 0, .03)), q, .0022, '#8A9A5E', .0014, 4)
            soft(mb, (q.x, q.y, q.z-.055), (.018, .018, .070), ('#8E82C0', '#A294CC', '#7A70AE')[k % 3], 2, .08, 6, 5)
        ring_rod(mb, (x, -d+.01, z-.075), .016, .006, '#E39A92', 8)
    return mb


# ---------- salotto
def p_o77_sofabed(R, L=2.02, d=.90, h=.40):
    """Divano-letto: cassone blu maiolica col cassetto-letto sotto mezzo tirato, materasso, spalliera di cuscini, trapunta ripiegata."""
    mb = MB()
    box(mb, R, (0, -d/2+.02, .26), (L, d-.06, .22), O77_MID, 0, bev=.016)
    for s in (-1, 1):                                                                                # testate a conchiglia
        P = [(-d/2+.02, .02), (d/2-.02, .02)]+[(((d/2-.02)*math.cos(math.pi*i/14)), .50+.26*math.sin(math.pi*i/14)) for i in range(15)]
        with put(mb, s*(L/2+.01), -d/2, 0, 90):
            cut_shape(mb, P, -.024, .048, O77_BLUE)
            for q in (-1, 1):
                for i in range(7):
                    a = math.pi*(i+.5)/7
                    tube(mb, [(0, q*.027, .46), (.19*math.cos(a), q*.029, .46+.13*math.sin(a)), (.36*math.cos(a), q*.027, .47+.235*math.sin(a))], .010, .014, O77_WHITE, 6, PLASTER, 2)
    y = -d-.10                                                                                       # cassetto tirato di un palmo
    box(mb, R, (0, y, .115), (L-.12, .035, .17), O77_WHITE, 0, bev=.010)
    box(mb, R, (0, y+.30, .045), (L-.14, .60, .03), O77_HONEY, 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(L/2-.075), y+.30, .11), (.03, .60, .15), O77_WHITE, 1, bev=.006)
        ring_rod(mb, (s*.42, y-.030, .105), .034, .007, BRASS, 16, 'y')
        for i in range(3):
            o77_paint(mb, [(s*(.62+.10*i)+.08*t/6, .10+.030*(t/6)**2) for t in range(7)]+[(s*(.62+.10*i)+.08+.016*math.cos(q), .116+.016*math.sin(q)) for q in (1.2, .1, -1., -2.)], [.005]*11, O77_BLUE, y-.0195)
    soft(mb, (0, y+.16, .06), (L-.18, .28, .13), '#F0E4D2', 6, .03, 30, 8)
    for i in range(3):
        x = -.62+.62*i
        box(mb, R, (x, -d+.044, .27), (.54, .018, .15), '#5E93C0', 0, bev=.007)
        for k in range(5):
            a = math.pi*(k+.5)/5
            rod(mb, (x, -d+.034, .215), (x+.070*math.cos(a), -d+.034, .215+.085*math.sin(a)), .009, O77_WHITE, .013, 6)
    pad(mb, R, 0, -d/2+.01, .365, L-.08, d-.10, '#EFDCCB', 0, '#E39A92', .13)
    for i, (x, c, w_) in enumerate(((-.66, O77_MID, .50), (-.16, '#E39A92', .48), (.34, O77_WHITE, .50), (.76, O77_LEMON, .42))):
        cushion(mb, (x, -.17, .49), w_, c, -20, R.uniform(-5, 5), .17)
    cushion(mb, (-.44, -.33, .49), .32, O77_LEMON, -30, 14, .13)
    cushion(mb, (.56, -.34, .49), .34, '#5E93C0', -32, -12, .13)
    f = lambda u, v: (lambda t: Vector((.52+.44*u, -.42-t if t < .46 else -.88-.018*math.sin(u*14)*(t-.46)*4, .512+.012*math.sin(u*9+t*8) if t < .43 else .512-max(0, t-.46)*.95)))(v*.80)
    quilt_sheet(mb, f, 18, 26, 4)
    return mb


def o77_cat(mb, R, x, y, z, rz=0, s=1.):
    """Gatto rosso che dorme acciambellato: dorso a spirale, testa sulle zampe, coda che chiude il cerchio."""
    O, S, W = hx('#D98A48'), hx('#AE5E2C'), hx('#F6E6CE')
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a, b))

    def sweep(P, rad, col, n=16, flat=.86):
        m = len(P)
        V, C_, F = [], [], []
        for i, p in enumerate(P):
            t = (P[min(m-1, i+1)]-P[max(0, i-1)]).normalized()
            a = t.cross(Vector((0, 0, 1))).normalized()
            b = a.cross(t)
            for j in range(n):
                q = 6.2832*j/n
                V.append(p+a*rad[i]*math.cos(q)+b*rad[i]*flat*math.sin(q))
                C_.append(col(i/(m-1), math.cos(q), math.sin(q)))
        F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]
        F += [tuple(range(n))[::-1], tuple((m-1)*n+j for j in range(n))]
        o = getattr(mb, 't', None)
        mb.t = None
        mb.add(V, F, [uv(PLASTER, .3+.02*(i % 9), .4) for i in range(len(V))], C_)
        mb.t = o
    with put(mb, x, y, z, rz, s=s), o77_mat(mb, CLOTH_):
        K = 26
        A = [math.radians(lerp(20, 262, i/K)) for i in range(K+1)]
        rr = [.040+.052*math.sin(math.pi*min(1, (i/K*1.02+.06)))**.62+.012*math.exp(-((i/K-.22)/.12)**2) for i in range(K+1)]
        P = [Vector((.112*math.cos(a), .098*math.sin(a), q*.84)) for a, q in zip(A, rr)]

        def fur(u, c, v):
            k = math.sin(u*46+1.2*c)
            q = mix(O, S, (k-.25)*1.6 if v > -.1 else 0)
            q = mix(q, W, -v*1.4-.35)
            return tuple(e*(.72+.28*(v+1)/2) for e in q)
        sweep(P, rr, fur)
        soft(mb, (0, 0, .0), (.16, .14, .10), '#C97C40', 2.2, .05, 14, 8)
        tail = [Vector((.150*math.cos(a), .142*math.sin(a), .032)) for a in (math.radians(lerp(258, 385, i/14)) for i in range(15))]
        sweep(tail, [.026-.010*(i/14)**2 for i in range(15)], lambda u, c, v: tuple(e*(.75+.2*(v+1)) for e in (mix(O, S, math.sin(u*28)*1.4) if u < .86 else W)), 10)
        hx_, hy_ = .070, -.030
        with put(mb, hx_, hy_, .030, -128):
            soft(mb, (0, 0, 0), (.108, .098, .088), '#D98A48', 2.2, .02, 18, 12)
            soft(mb, (0, -.046, .010), (.052, .036, .036), '#F6E6CE', 2, 0, 12, 8)
            soft(mb, (0, -.063, .030), (.014, .010, .010), '#C9685E', 2, 0, 7, 5)
            for q in (-1, 1):
                tube(mb, [(q*.014, -.0485, .050), (q*.024, -.0475, .045), (q*.035, -.0405, .050)], .0024, col='#6A3C22', n=4, reg=PLASTER, k=3)
                V = [Vector((q*.014, .000, .078)), Vector((q*.046, .002, .066)), Vector((q*.037, .006, .116)), Vector((q*.028, .026, .076))]
                F = [(0, 1, 2), (1, 3, 2), (3, 0, 2)]
                both(mb, V, F if q > 0 else [g[::-1] for g in F], [uv(PLASTER, .4, .4)]*4, [tuple(hx('#C9783C'))]*3+[tuple(hx('#C9783C'))])
                soft(mb, (q*.030, -.001, .078), (.018, .006, .024), '#E9A99A', 2, 0, 7, 5)
            for i in range(3):
                soft(mb, (-.024+.024*i, .010, .080), (.009, .060, .010), '#A85A2A', 2, 0, 7, 5)
        soft(mb, (.018, -.066, .0), (.058, .044, .034), '#F6E6CE', 2.2, .02, 12, 7)
        soft(mb, (.062, -.092, .0), (.054, .040, .030), '#E9B98A', 2.2, .02, 12, 7)


def p_o77_catbed(R):
    """La cesta del gatto, con dentro il gatto."""
    mb = MB()
    sh_d_basket(mb, R, .30, .13, ('#C9A062', '#D6B072', '#B88C50'), 4, 15)
    soft(mb, (0, 0, .03), (.50, .50, .10), '#5E93C0', 3, .06, 24, 8)
    o77_cat(mb, R, 0, .0, .112, 200, 1.42)
    return mb


def p_o77_tea(R, r=.27, h=.50):
    """Tavolino fra le due poltrone: piano di maiolica con la rosa di agrumi, tre piedi curvi, vassoio."""
    mb = MB()
    turn(mb, [(r*.9, h-.045, .6), (r, h-.035, .9), (r+.012, h-.012, 1), (r, h, 1.05), (r*.92, h, 1)], O77_WOOD, reg=W_PAINT[1], n=36)
    with o77_mat(mb, GLAZE):
        turn(mb, [(r*.93, h, .95), (r*.90, h+.004, 1), (0, h+.004, 1)], O77_WHITE, reg=PLASTER, n=36)
        for i in range(16):
            a = .3927*i
            with put(mb, 0, 0, h+.0055, math.degrees(a)), tint(mb, (O77_BLUE, O77_LEMON)[i % 2]):
                quad(mb, [(r*.62, -.012, 0), (r*.76, -.030, 0), (r*.86, 0, 0), (r*.76, .030, 0)], PLASTER, 1.)
    turn(mb, [(.030, .16, .8), (.045, .20, 1), (.026, .28, .9), (.036, .38, 1), (.075, h-.05, 1)], O77_WOOD, reg=W_PAINT[1], n=16, sm=1)
    for i in range(3):
        a = 2.0944*i+.5
        tube(mb, [(.02*math.cos(a), .02*math.sin(a), .22), (.13*math.cos(a), .13*math.sin(a), .17), (.19*math.cos(a), .19*math.sin(a), .06), (.235*math.cos(a), .235*math.sin(a), .014)], .022, .016, O77_WOOD, 9, W_PAINT[1])
    return mb


def p_o77_table(R, r=.62, h=.76):
    """Tavolo tondo di casa: tovaglia bianca col bordo a onde, tagliere con gli agrumi aperti, spremiagrumi."""
    mb = MB()
    merge(mb, p_round_table(R, r, h, '#A87848'))
    W, B, Y_ = hx('#F2EBDD'), hx(O77_MID), hx(O77_LEMON)

    def f(u, v):
        a = 6.2832*u
        q = v*1.34
        if q < 1.:
            return Vector((q*(r+.006)*math.cos(a), q*(r+.006)*math.sin(a), h+.006))
        e = (q-1)
        k = r+.010+.016*math.sin(a*14)*e*3+.02*e
        return Vector((k*math.cos(a), k*math.sin(a), h+.004-e*r*(1.0+.10*math.sin(a*3+1))))

    def col(u, v):
        q = v*1.34
        s = .90+.12*math.sin(6.2832*u*14+.6)*(q > 1)
        c = W
        if 1.20 < q < 1.255+.03*math.sin(6.2832*u*28):
            c = B
        elif q > 1.31 or .84 < q < .865:
            c = Y_ if q < 1 else B
        elif .78+.016*math.sin(6.2832*u*22) < q < .815+.016*math.sin(6.2832*u*22):
            c = B
        return tuple(e*s for e in c)
    with o77_mat(mb, CLOTH_):
        o = getattr(mb, 't', None)
        mb.t = None
        sheet(mb, f, 126, 40, PLASTER, col, lambda u, v: (.2+.5*abs(2*u-1), .2+.4*v))
        sheet(mb, lambda u, v: f(u, .74+.26*v)-Vector((.006*math.cos(6.2832*u), .006*math.sin(6.2832*u), 0)), 84, 6, PLASTER, lambda u, v: tuple(e*.7 for e in W), lambda u, v: (.2, .2+.4*v), flip=True)
        mb.t = o
    z = h+.008
    box(mb, R, (.10, -.20, z+.013), (.46, .28, .026), '#C08A52', 0, Matrix.Rotation(-.22, 4, 'Z'), .009)
    for x, y, k, s in ((-.02, -.14, 'arancia', .046), (.10, -.12, 'rosa', .054), (.23, -.17, 'limone', .040), (.02, -.24, 'limone', .040)):
        o77_half(mb, x, y, z+.026, k, s, R.uniform(-6, 6), R.uniform(0, 90))
    for i, (x, y, k) in enumerate(((.13, -.27, 'arancia'), (.165, -.285, 'arancia'), (.20, -.30, 'arancia'), (.26, -.25, 'limone'), (.285, -.235, 'limone'))):
        o77_slice(mb, x, y, z+.027+.005*(i % 3), k, .042)
    for x, y, k in ((.42, -.08, 'arancia'), (.46, .06, 'limone'), (-.08, -.46, 'lime')):
        o77_fruit(mb, R, x, y, z, k, .042)
    k48_twig(mb, R, (.36, .04, z+.03), (.7, .5, .15), .14, 7, .085)
    with o77_mat(mb, GLAZE):                                                                         # spremiagrumi
        x, y = -.32, -.22
        turn(mb, [(0, 0, .5), (.075, 0, .7), (.092, .030, 1), (.096, .040, 1.05), (.086, .036, .8), (.050, .018, .7), (.044, .035, .95), (.026, .066, 1), (0, .082, 1.05)], O77_SKY, (x, y, z), PLASTER, 26)
        for i in range(10):
            a = .6283*i
            rod(mb, (x+.044*math.cos(a), y+.044*math.sin(a), z+.028), (x+.006*math.cos(a), y+.006*math.sin(a), z+.080), .005, '#A9CBDE', .003, 5)
    return mb


# ---------- ingresso
def p_o77_pegs(R, w=1.30):
    """Pioli dell'ingresso: due cappelli di paglia, due grembiuli da lavoro, cesoie da potatura."""
    mb = MB()
    box(mb, R, (0, -.02, 0), (w, .038, .11), O77_MID, 0, bev=.012)
    X = [-w/2+.13+(w-.26)*i/4 for i in range(5)]
    for x in X:
        rod(mb, (x, -.03, .0), (x, -.13, .025), .012, O77_HONEY, n=9, reg=W_PAINT[1])
        soft(mb, (x, -.135, .008), (.034, .034, .034), O77_LEMON, 2, 0, 9, 6)
    for x, c, b in ((X[1], '#5E93C0', O77_WHITE), (X[3], '#E8C860', O77_BLUE)):
        with put(mb, x, -.075, .0):
            tube(mb, [(-.10, -.01, -.16), (-.03, -.03, .0), (.03, -.03, .0), (.10, -.01, -.16)], .006, col=b, n=5, reg=PLASTER)
            with put(mb, 0, 0, -.14):
                drape(mb, .30, .74, c, 0, 0, 2, .026, x*7)
            with o77_mat(mb, CLOTH_):
                soft(mb, (.0, -.092, -.66), (.17, .020, .15), b, 5, .03, 14, 7)
    for x, rib, s in ((X[0], O77_BLUE, 1.), (X[4], '#E08A84', .9)):
        with put(mb, x, -.075, -.095, 0, 82, s=s):
            turn(mb, [(.205, -.006, .7), (.212, .004, 1), (.150, .016, .95), (.106, .020, 1), (.100, .075, 1), (.078, .100, 1), (0, .110, 1.02)], '#E2BE74', reg=THATCH, n=30, wob=.02)
            turn(mb, [(.1065, .021, .9), (.109, .030, 1), (.1035, .055, .95)], rib, reg=PLASTER, n=30)
            for i in range(5):
                ring_rod(mb, (0, 0, .0125+.0008*i), .125+.018*i, .0032, '#C99E54', 26)
    x = X[2]
    for s in (-1, 1):
        tube(mb, [(x+s*.028, -.115, -.02), (x+s*.045, -.115, -.09), (x+s*.010, -.115, -.15)], .010, col='#C4503A', n=7, reg=PLASTER)
        seg(mb, R, (x+s*.010, -.115, -.15), (x-s*.020, -.115, -.25), (.024, .006), STEEL, .002)
    return mb


def p_o77_portcrate(R):
    """La consegna per il porto: carretto basso con vasetti nella paglia, saponi legati e un ramo di limone."""
    mb = MB()
    w, d = .84, .50
    for y in (-1, 1):
        for x in (-.27, .27):
            with put(mb, x, y*(d/2+.045), .115):
                turn_y_at(mb, (0, 0, 0), .115, .040, O77_WOOD)
                turn_y_at(mb, (0, y*.008, 0), .032, .062, BRASS)
    for x in (-.27, .27):
        rod(mb, (x, -d/2-.05, .115), (x, d/2+.05, .115), .015, IRONC)
    for i in range(4):
        box(mb, R, (0, -d/2+d*(i+.5)/4, .205), (w, d/4-.006, .028), O77_HONEY, 0, bev=.006)
    for j in range(2):
        for s in (-1, 1):
            box(mb, R, (0, s*(d/2-.010), .265+.085*j), (w, .020, .074), (O77_MID, O77_WHITE)[j], 0, bev=.006)
            box(mb, R, (s*(w/2-.010), 0, .265+.085*j), (.020, d-.03, .074), (O77_MID, O77_WHITE)[j], 1, bev=.006)
    tube(mb, [(w/2, -.10, .24), (w/2+.20, -.06, .30), (w/2+.30, 0, .52), (w/2+.20, .06, .30), (w/2, .10, .24)], .014, col=ROPE, n=7, reg=PLASTER)
    soft(mb, (0, 0, .22), (w-.05, d-.05, .10), '#D9BE7A', 7, .10, 24, 7)
    for i in range(60):
        x, y, a = R.uniform(-.38, .38), R.uniform(-.21, .21), R.uniform(0, 6.28)
        rod(mb, (x, y, .318), (x+.06*math.cos(a), y+.06*math.sin(a), .325+R.uniform(0, .02)), .0025, R.choice(('#E6CC86', '#D2B064', '#F0DC9E')), n=3)
    for i in range(8):
        o77_jar(mb, R, -.32+.115*(i % 4), -.10+.20*(i//4), .285, i*2+1, .17, .050, False)
    for i in range(6):
        z = .305+.040*(i//2)
        o77_bar(mb, .20+.12*(i % 2), -.09, z, i//2+3*(i % 2), 90, 1.15)
    for q in (.20, .32):
        tube(mb, [(q, -.150, .33), (q, -.150, .432), (q, -.030, .432), (q, -.030, .33)], .004, col='#E39A92', n=5, reg=PLASTER, k=1)
    k48_twig(mb, R, (.16, .10, .34), (.9, .1, .25), .22, 11, .10)
    for x, y in ((.24, .12), (.33, .08)):
        o77_fruit(mb, R, x, y, .33, 'limone', .040)
    return mb


# ---------- oggetti da prendere in mano
def o77_glasses(m, Q):
    """Occhiali tondi da lettura."""
    for s in (-1, 1):
        ring_rod(m, (s*.027, 0, .024), .021, .0024, BRASS, 18, 'y')
        tube(m, [(s*.048, 0, .028), (s*.052, .05, .026), (s*.046, .10, .008)], .0020, col=BRASS, n=4, reg=PLASTER, k=3)
    tube(m, [(-.007, 0, .028), (0, -.002, .034), (.007, 0, .028)], .0022, col=BRASS, n=4, reg=PLASTER, k=2)


def o77_book(m, Q):
    """Ricettario aperto: pagine chiare con macchie d'arancia e un rametto disegnato."""
    box(m, Q, (0, 0, .004), (.30, .20, .008), O77_BLUE, 0, bev=.002)
    for s in (-1, 1):
        with tint(m, '#F3E8CC'):
            sheet(m, lambda u, v: Vector((s*.142*u, -.092+.184*v, .010+.020*math.sin(math.pi*min(1, u*1.15))*(1-.5*u))), 10, 2, PLASTER, lambda u, v: .78+.24*min(1, u*4), lambda u, v: (.3+.2*u, .3+.2*v), flip=s < 0)
    for i in range(5):
        a = Vector((.055+.012*(i % 2), -.05+.022*i, .030))
        leaf_to(m, Q, a, a+Vector((.020 if i % 2 else -.020, .012, 0)), ('#6E8E54',))
    for x, y, r in ((-.09, .04, .010), (-.06, -.03, .007)):
        turn(m, [(r, .0305, 1), (0, .031, 1)], '#E8B45A', (x, y, 0), PLASTER, 10)


def o77_shawl(m, Q):
    """Lavoro a maglia a meta', coi ferri infilati e il gomitolo."""
    with o77_mat(m, CLOTH_):
        soft(m, (0, 0, 0), (.24, .18, .045), '#E39A92', 4, .10, 20, 8)
        for i in range(6):
            tube(m, [(-.10, -.07+.028*i, .043), (0, -.066+.028*i, .048), (.10, -.07+.028*i, .043)], .005, col='#CF827C', n=4, reg=PLASTER, k=2)
        yarnball(m, Q, .17, .02, 0, .045, '#E39A92')
    for s in (-1, 1):
        rod(m, (-.13, s*.03, .055), (.12, -s*.05, .062), .004, '#D9B070', n=6)
        soft(m, (-.135, s*.03, .048), (.014, .014, .014), O77_BLUE, 2, 0, 7, 5)


def o77_can(m, Q):
    """Annaffiatoio di rame dal becco lungo."""
    with o77_mat(m, (.8, .34)):
        turn(m, [(0, 0, .5), (.098, 0, .7), (.104, .012, 1), (.094, .15, 1), (.080, .185, 1), (.066, .190, .9), (.060, .175, .4), (0, .165, .3)], '#B8683A', reg=PLASTER, n=26)
        tube(m, [(.085, 0, .045), (.17, 0, .10), (.25, 0, .22)], .016, .009, '#B8683A', 9, PLASTER)
        turn_y_at(m, (.262, 0, .235), .026, .020, '#C97A48')
        tube(m, [(-.085, 0, .04), (-.165, 0, .10), (-.12, 0, .24), (0, 0, .275), (.06, 0, .19)], .009, col='#8E5A34', n=8, reg=PLASTER)


def o77_openjar(m, Q):
    """Vasetto aperto col cucchiaio dentro."""
    with o77_mat(m, GLAZE):
        turn(m, [(0, 0, .55), (.046, 0, .7), (.050, .02, .95), (.050, .095, 1.1), (.040, .118, 1), (.043, .130, 1.05), (.037, .127, .8), (.037, .100, .7), (0, .102, .9)], '#EE981E', reg=PLASTER, n=20)
    rod(m, (.0, 0, .08), (.045, .02, .20), .004, '#C9B48A', n=6)
    soft(m, (.047, .021, .195), (.016, .012, .022), '#D9C49A', 2, 0, 7, 5)


def o77_parcel(m, Q):
    """Pacchetto di saponi legato con lo spago e un fiore di lavanda."""
    for i in range(3):
        o77_bar(m, 0, 0, .036*i, (0, 3, 2)[i], 0, 1.15)
    for a in (0, 90):
        with put(m, 0, 0, 0, a):
            e = .055 if a == 0 else .036
            tube(m, [(-e, 0, .002), (-e, 0, .115), (e, 0, .115), (e, 0, .002)], .003, col='#B8864A', n=4, reg=PLASTER, k=1)
    for i in range(3):
        rod(m, (-.03, .01*i-.01, .118), (.03, .012*i-.012, .120), .0018, '#7E9A54', n=4)
        soft(m, (.040, .012*i-.012, .114), (.028, .011, .011), '#8E82C0', 2, 0, 7, 5)


def o77_bowlfruit(m, Q):
    """Ciotola di maiolica colma di agrumi."""
    with o77_mat(m, GLAZE):
        bowl(m, 0, 0, 0, .165, O77_WHITE)
        turn(m, [(.148, .074, 1), (.1635, .096, 1)], O77_BLUE, reg=PLASTER, n=28)
    for i, (x, y, z) in enumerate(((-.07, .0, .055), (.05, .06, .055), (.05, -.06, .055), (-.02, .08, .062), (-.03, -.085, .062), (.0, .0, .112), (.085, .0, .080))):
        o77_fruit(m, Q, x, y, z, ('arancia', 'limone', 'rosa', 'limone', 'lime', 'arancia', 'limone')[i], .043)
    for a in (.4, 2.2, 4.):
        p = Vector((.03*math.cos(a), .03*math.sin(a), .185))
        leaf_to(m, Q, p, p+Vector((.075*math.cos(a), .075*math.sin(a), .012)), K48_LEAF)


def o77_tea_cup(c):
    def go(m, Q):
        with o77_mat(m, GLAZE):
            turn(m, [(0, 0, .6), (.050, .001, .8), (.070, .012, 1), (.066, .013, .9), (.026, .008, .8)], O77_WHITE, reg=PLASTER, n=22)
            turn(m, [(.022, .008, .7), (.026, .014, .9), (.042, .040, 1), (.046, .066, 1.05), (.041, .064, .7), (.034, .050, .6)], c, reg=PLASTER, n=22)
            turn(m, [(.040, .056, .9), (0, .057, 1)], '#C9853A', reg=PLASTER, n=18)
            tube(m, [(.042, 0, .056), (.064, 0, .052), (.060, 0, .030), (.038, 0, .026)], .0045, col=c, n=6, reg=PLASTER)
    return go


# ---------- la stanza
def nr_pink_house(R):
    """Casa rosa sulle terrazze: due poltrone vicine davanti al mare, il paiolo sul fuoco, la consegna per il porto pronta alla porta."""
    rm = Room('nr_pink_house')
    X, Y = O77_X, O77_Y
    B = rect_poly(-X, X, -Y, Y)
    F = wall_frames(-X, X, -Y, Y)
    D = X+.35                                                                                        # porta a x = -.35
    room_box(rm, -X, X, -Y, Y, 3.1)
    o77_floor(rm, R)
    rim(rm, R, B, None, '#A89C92')
    o77_walls(rm, R, F, D)
    o77_vault(rm, R)
    x, y, rz, _ = F['WallFront']
    with put(rm.g['WallFront'], x, y, 0, rz):
        door_in(rm.g['WallFront'], R, D, 1.12, 2.06, '#3F78B4', False, O77_WOOD)
        o77_window(rm.g['WallFront'], R, 1.36, 1.02, .92, .92, 2)
    x, y, rz, _ = F['WallLeft']
    with put(rm.g['WallLeft'], x, y, 0, rz):
        G = globals()
        old = G['view']
        G['view'] = sea_pane
        try:
            window_in(rm.g['WallLeft'], R, 3.95, .86, 1.86, 1.12, '#E9E2D2', muntins=(3, 0))
        finally:
            G['view'] = old
    x, y, rz, _ = F['WallRight']
    with put(rm.g['WallRight'], x, y, 0, rz):
        o77_window(rm.g['WallRight'], R, 3.55, 1.16, 1.20, .92, 3)
    rm.exits += [dict(to='outside', at=[X-D, 0, Y-.14])]
    rm.info = dict(size=[2*X, 2*Y, O77_Z+O77_RISE], spawn=[X-D, .05, Y-.62], cam='corner', sky=2.2)
    rm.ampia = True
    o77_bay(rm, R)
    o77_garden(rm, R)
    # cucina, dispensa, saponi
    on_wall(rm, F, 'WallBack', p_o77_kitchen(R), 1.56, out=.02)
    rm.light('omni', (-X+.80, Y-1.05, .60), '#FF8A3A', 1.15, 4.0, True)
    on_wall(rm, F, 'WallLeft', p_o77_jars(R), 3.95, out=.05)
    on_wall(rm, F, 'WallFront', p_o77_soap(R), 6.95, out=.06)
    on_wall(rm, F, 'WallFront', p_o77_rack(R), 6.95, 1.30, .05, False)
    # cassette appena salite dalla terrazza
    m = MB()
    for x, z, a, k in ((0, 0, 0, 'arancia'), (0, .25, 5, 'limone')):
        with put(m, x, -.22, z, a):
            for q in (-1, 1):
                for i in range(3):
                    box(m, R, (0, q*.175, .05+.080*i), (.50, .016, .068), ('#D2AA70', '#C29A60')[i % 2], 0, bev=.004)
                    box(m, R, (q*.245, 0, .05+.080*i), (.016, .34, .068), '#C89E62', 1, bev=.004)
                for r_ in (-1, 1):
                    box(m, R, (q*.225, r_*.155, .125), (.034, .034, .24), '#9A7044', 2, bev=.004)
            box(m, R, (0, 0, .014), (.48, .34, .016), '#A87C46', 0, bev=.003)
            if z:
                for i in range(20):
                    o77_fruit(m, R, -.185+.092*(i % 5), -.12+.08*(i//5), .165+R.uniform(0, .02), ('limone', 'limone', 'arancia', 'rosa')[(i*3) % 4 if i > 8 else 0], .042)
                for i in range(3):
                    k48_twig(m, R, (R.uniform(-.15, .15), R.uniform(-.1, .1), .24), (R.uniform(-1, 1), R.uniform(-1, 1), .5), .12, 5, .09)
    on_wall(rm, F, 'WallLeft', m, 1.95, out=.06)
    # salotto davanti al mare
    rm.put(p_rug_oval(R, 1.30, .92, (O77_MID, '#EFE4D0', '#E39A92')), O77_XB, 1.72, 0, .004, solid=False)
    rm.put(p_armchair(R, '#E0A096', O77_LEMON), O77_XB-.66, 1.88, 168)
    rm.put(p_armchair(R, '#5E93C0', '#F0E6D4'), O77_XB+.66, 1.88, 192)
    m = p_o77_tea(R)
    prop(m, 'tankard', 'o77_tazza_rosa', o77_tea_cup('#E39A92'), -.12, .05, .505, 200)
    prop(m, 'tankard', 'o77_tazza_blu', o77_tea_cup(O77_MID), .12, .07, .505, -20)
    prop(m, 'keepsake', 'o77_occhiali', o77_glasses, .06, -.12, .505, 30)
    rm.put(m, O77_XB, 2.02, 0)
    rm.put(p_o77_catbed(R), 3.72, 2.72, 0)
    # divano-letto sotto la finestra di destra
    on_wall(rm, F, 'WallRight', p_o77_sofabed(R), 3.55, out=.06)
    m = MB()
    prop(m, 'folded', 'o77_maglia', o77_shawl, 0, 0, 0, 20)
    on_wall(rm, F, 'WallRight', m, 3.60, .505, .52, False)
    m = p_o77_tea(R, .23, .52)
    ship_lantern(m, R, 0, .02, .525, 1.05, BRASS, O77_MID)
    on_wall(rm, F, 'WallRight', m, 5.02, out=.34)
    rm.light('omni', (X-.55, -Y+1.62, .98), '#FFB45E', .8, 3.0)
    # tavolo
    rm.put(p_striped(R, 1.80, 1.55, (O77_MID, '#EFE4D0', '#8DB8D2', '#EFE4D0', '#E39A92', '#EFE4D0', O77_LEMON, '#EFE4D0')), -1.25, .15, 0, .004, solid=False)
    m = p_o77_table(R)
    prop(m, 'bowl', 'o77_agrumi', o77_bowlfruit, -.12, .22, .768, 0)
    prop(m, 'jar', 'o77_marmellata', o77_openjar, .26, .20, .768, 0)
    prop(m, 'book', 'o77_ricettario', o77_book, -.36, .02, .768, 105)
    prop(m, 'knife', 'o77_coltello', lambda q, Q: _kn(q, Q, 0, 0, 0, 0), .30, -.36, .768, 70)
    rm.put(m, -1.25, .15, 0, solid=.9)
    for a, c in ((-140, O77_LEMON), (32, O77_MID), (128, '#E39A92')):
        q = math.radians(a)
        rm.put(p_stool(R, .19, .45, O77_WOOD, c), -1.25+.92*math.cos(q), .15+.92*math.sin(q), a)
    # ingresso: pioli, panca, consegna per il porto
    on_wall(rm, F, 'WallFront', p_o77_pegs(R), 2.92-.25, 1.80, .05, False) if False else None
    on_wall(rm, F, 'WallFront', p_o77_pegs(R, 1.10), 3.12, 1.80, .06, False)
    on_wall(rm, F, 'WallFront', p_o77_portcrate(R), 1.36, out=.42)
    m = MB()
    prop(m, 'box', 'o77_saponi_legati', o77_parcel, 0, 0, 0, 15)
    on_wall(rm, F, 'WallFront', m, 6.40, .84, .30, False)
    m = MB()
    prop(m, 'tool', 'o77_annaffiatoio', o77_can, 0, 0, 0, 150)
    rm.put(m, .28, 2.92, 0, 0, solid=False)
    m = p_o77_flowers(R, 0, '#E27F8C', 1.7, .26, 24)
    rm.put(m, .30, -2.98, 0, solid=False)
    # luci
    for x, y, d in ((-1.25, .15, .34), (1.7, .2, .30), (-2.6, -1.7, .26)):
        z = o77_vz(y)-.16
        rm.put(p_ship_lantern(R, d, metal=BRASS, base=O77_MID), x, y, R.uniform(-20, 20), z, 'Ceiling', False)
        rm.light('omni', (x, y, z-d-.42), '#FFB45E', 1.45, 5.2)
    return rm


ROOMS.update(nr_pink_house=nr_pink_house)
THEME_OF.update(nr_pink_house='d42_inn')
FEW.update(nr_pink_house=12)
