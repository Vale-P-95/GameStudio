# Interni delle Strette, seconda serie: la sala dell'osservatorio (tavola approvata narrows-osservatorio-interni).
# Sala tonda con cupola d'ardesia aperta sul cielo, grande telescopio d'ottone al centro, scala curva e ballatoio.
O70_R, O70_H, O70_D, O70_TOP = 4.30, 2.74, 3.55, 3.35                                               # raggio, piano del ballatoio, imposta della cupola, freccia
O70_STONE = ('#B9A994', '#A89A8A', '#C6B69E', '#9E9084')
O70_SLATE = ('#44607C', '#3A526E', '#506C88', '#34495F', '#5A7690')
O70_WOOD, O70_DARK, O70_PLANK = '#7E5232', '#5E3C28', ('#96683E', '#8A5C36', '#A27446', '#7E5230')
O70_BRASS, O70_BRONZE, O70_LIME = '#C99A3E', '#8E6430', '#D9B49C'
O70_SLIT = .64                                                                                        # mezza apertura della fessura, verso -X come fuori
O70_ARCH = ((180, 1.30, .74, 2.22), (2, 1.30, .74, 2.22))                                             # archi sul mare: gradi, larghezza, davanzale, colmo


def o70_xyz(r, d, z):
    """Punto della sala in coordinate cilindriche."""
    a = math.radians(d)
    return Vector((r*math.cos(a), r*math.sin(a), z))


def o70_dome(f, d, k=0.):
    """Punto della cupola: f = salita in gradi (0 imposta, 90 colmo), k = distanza verso fuori."""
    q = math.radians(f)
    return o70_xyz((O70_R+.05+k)*math.cos(q), d, O70_D+(O70_TOP+k)*math.sin(q))


def o70_open(p, m=0.):
    """Vero se il punto della cupola cade nella fessura del telescopio."""
    return p.x < .42+m and abs(p.y) < O70_SLIT+m


def o70_annulus(mb, r0, r1, z, col, n=72, h=.012):
    """Anello d'ottone incassato nel pavimento."""
    turn(mb, [(r1, z-.01, .6), (r1, z+h*.6, .9), (r1-.006, z+h, 1), (r0+.006, z+h, 1), (r0, z+h*.6, .8), (r0, z-.01, .5)], col, reg=PLASTER, n=n)


def o70_sky(rm, R):
    """Il cielo oltre la fessura: tramonto sul mare, nubi rosa, prime stelle."""
    m = rm.g['Ceiling']
    o = getattr(m, 'sky', False)
    m.sky = True
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))

    def col(u, v):
        c = mix(mix('#E89A5E', '#A8688E', v*3.0), '#2C4488', (v-.26)*2.2)
        c = mix(c, '#141F52', (v-.62)*2.2)
        k = n3((u*3.2, v*8, 2), 1.)+.5*n3((u*8, v*19, 6), 1.)
        return mix(c, '#F4B48C', (k-.12)*2.4*(1-v*.95))
    S = lambda u, v: (lambda q: Vector((-(O70_R+1.25)*math.cos(q), lerp(-2.1, 2.1, u)*(1.+.25*math.cos(q)), O70_D-.15+(O70_TOP+1.15)*math.sin(q))))(math.radians(lerp(-4, 118, v)))
    try:
        with glow(m, '#FFFFFF'):
            m.t = None
            sheet(m, S, 34, 66, PLASTER, 1., lambda u, v: (.4, .4), smooth=False)
            k = len(m.c)-35*67
            for i in range(35):
                for j in range(67):
                    m.c[k+i*67+j] = col(i/34, j/66)
            Q = random.Random(7)
            for _ in range(46):
                p = S(Q.uniform(.12, .88), Q.uniform(.42, .98))
                e = Q.uniform(.008, .022)
                c = Vector((0, 0, O70_D))
                w = (c-p).normalized()
                a = w.orthogonal().normalized()*e
                b = w.cross(a)
                p = p+w*.05
                m.add([p+a, p+b, p-a, p-b], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [hx('#FFF6DC')]*4, smooth=False)
    finally:
        m.sky = o
    p = o70_dome(48, 180, -.02)                                                                        # la luce del cielo entra dalla fessura
    WINDOWS.append((Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(38), 4, 'X') @ Matrix.Translation((0, 0, -1.3)), 1.15, 2.6))


def o70_dome_shell(rm, R):
    """Cupola: fondo scuro, squame d'ardesia a corsi, costole di legno con filo d'ottone, guide della fessura."""
    m = rm.g['Ceiling']
    N, K = 96, 20
    V, F = [], []
    for i in range(N):
        for j in range(K):
            q = [o70_dome(89.*(j+b)/K, 360*(i+a)/N, .07) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            c = sum(q, Vector())/4
            if all(o70_open(p) for p in q):
                continue
            s = 1 if c.y > 0 else -1
            q = [Vector((p.x, s*O70_SLIT, p.z)) if o70_open(p) and c.x < .3 else p for p in q]
            k = len(V)
            V += q
            F.append((k+3, k+2, k+1, k))
    with tint(m, '#26323F'):
        m.add(V, F, [uv(PLASTER, .4, .4)]*len(V), [.7]*len(V), smooth=False)
    f, row = 2.5, 0
    while f < 84:                                                                                     # corsi di lastre sovrapposte
        rr = (O70_R+.05)*math.cos(math.radians(f))
        n = max(9, round(2*math.pi*rr/.34))
        w = 2*math.pi*rr/n
        for i in range(n):
            d = 360*(i+.5*(row % 2))/n
            p = o70_dome(f, d, .02)
            if o70_open(p, .10):
                continue
            t = math.degrees(math.atan2((O70_R+.05)*math.sin(math.radians(f)), O70_TOP*math.cos(math.radians(f))))
            with put(m, p.x, p.y, p.z, d-90, t+4):
                box(m, R, (R.uniform(-.006, .006), .010, R.uniform(-.012, .012)), (w-.012, .026, .44*R.uniform(.96, 1.04)), R.choice(O70_SLATE), 2, bev=.007)
        f += 5.5
        row += 1
    for i in range(12):                                                                               # costole
        d = 15+30*i
        P = [o70_dome(q, d, -.055) for q in range(0, 87, 5)]
        if any(o70_open(p, .05) for p in P):
            P = [p for p in P if not o70_open(p, .05)]
        for a, b in zip(P, P[1:]):
            v = (b-a)*.05
            seg(m, R, a-v, b+v, (.115, .15), O70_WOOD, .018)
        Q = [p*1 for p in P]
        c = Vector((0, 0, O70_D+.4))
        tube(m, [p+(c-p).normalized()*.082 for p in Q[::2]], .011, col=O70_BRASS, n=6, reg=PLASTER, k=3)
    for s in (-1, 1):                                                                                 # guide della fessura con la cremagliera
        P = []
        for j in range(25):
            q = math.radians(lerp(0, 97, j/24))
            P.append(Vector((-(O70_R+.0)*math.cos(q), s*(O70_SLIT+.06), O70_D+(O70_TOP+.0)*math.sin(q)*.995)))
        for a, b in zip(P, P[1:]):
            v = (b-a)*.06
            seg(m, R, a-v, b+v, (.15, .24), O70_WOOD, .022)
        c = Vector((0, s*O70_SLIT, O70_D+.4))
        tube(m, [p+(c-p).normalized()*.13 for p in P[::2]], .016, col=O70_BRASS, n=7, reg=PLASTER, k=3)
        for j in range(1, 24, 2):
            soft(m, tuple(P[j]+(c-P[j]).normalized()*.14-Vector((0, 0, .02))), (.05, .05, .05), O70_BRONZE, 2, 0, 8, 6)
    q = math.radians(97)
    box(m, R, (-(O70_R)*math.cos(q), 0, O70_D+O70_TOP*math.sin(q)*.995), (.20, 1.55, .24), O70_WOOD, 1, bev=.03)
    turn(m, [(0, O70_D+O70_TOP-.52, .8), (.05, O70_D+O70_TOP-.50, 1), (.10, O70_D+O70_TOP-.40, 1), (.06, O70_D+O70_TOP-.32, .9), (.24, O70_D+O70_TOP-.22, 1), (.27, O70_D+O70_TOP+.02, .9)], O70_BRONZE, (.62, 0, 0), PLASTER, 24, sm=1)
    for i in range(36):                                                                               # trave ad anello all'imposta, col filo d'ottone
        d = 10*i+5
        g = rm.g['WallBack' if d < 180 else 'Ceiling']
        with on_in(g, O70_R-.05, d, O70_D-.06):
            box(g, R, (0, 0, 0), (2*O70_R*math.sin(math.radians(5))+.02, .20, .24), O70_WOOD, 0, bev=.026)
            box(g, R, (0, -.105, .0), (2*O70_R*math.sin(math.radians(5))+.01, .014, .045), O70_BRASS, 0, bev=.004)


def o70_arch(rm, R, d, w, z0, z1):
    """Arco di pietra aperto sul mare: davanzale largo, conci, spalle, e lo stretto dietro."""
    m = rm.g['WallBack' if 0 < d <= 180 else 'WallFront']
    r = w/2
    zs = z1-r
    with on_in(m, O70_R, d):
        with put(m, 0, .30, z0):
            sea_pane(m, w+.5, z1-z0+.1, d*.01, 1.)
        for s in (-1, 1):
            K = 9                                                                                     # triangolo d'intonaco fra arco e vano
            P = [(s*r*math.cos(math.pi/2*i/K), zs+r*math.sin(math.pi/2*i/K)) for i in range(K+1)]
            with tint(m, O70_LIME):
                for a, b in zip(P, P[1:]):
                    q = [(a[0], -.01, a[1]), (s*r*1.02, -.01, a[1]), (s*r*1.02, -.01, b[1]), (b[0], -.01, b[1])]
                    quad(m, q if s > 0 else q[::-1], PLASTER, .92)
            for j in range(5):
                zz = lerp(z0, zs, (j+.5)/5)
                box(m, R, (s*(r+.075), .10, zz), (.21+.03*(j % 2), .50, (zs-z0)/5-.012), R.choice(O70_STONE), 0, bev=.026)
        n = 11
        for i in range(n):
            a = math.pi*(i+.5)/n
            with put(m, (r+.075)*math.cos(a), .10, zs+(r+.075)*math.sin(a), 0, 0, 90-math.degrees(a)):
                box(m, R, (0, 0, 0), (math.pi*(r+.075)/n-.010, .52, .23+(.05 if i == n//2 else 0)), R.choice(O70_STONE), 0, bev=.026)
        for i in range(3):
            box(m, R, (lerp(-w/3, w/3, i/2)*1.12, .02, z0-.05), (w/3+.09, .62, .12), R.choice(O70_STONE), 0, bev=.03)


def o70_column(rm, R, d):
    """Colonna di pietra contro il muro, col capitello e la mensola che regge il ballatoio."""
    m = rm.g['WallBack' if d <= 180 else 'WallFront']
    with on_in(m, O70_R-.12, d):
        stone_box(m, R, (0, 0, .11), (.44, .44, .22), '#A89A8A')
        for j in range(6):
            turn(m, [(.150, .22+.37*j, .7), (.163, .235+.37*j, 1), (.160, .575+.37*j, 1), (.148, .588+.37*j, .7)], R.choice(O70_STONE), reg=S_PAINT[0], n=18, wob=.02)
        turn(m, [(.150, 2.44, .7), (.17, 2.46, 1), (.165, 2.49, .9), (.23, 2.60, 1), (.23, 2.64, 1)], '#C6B69E', reg=S_PAINT[0], n=18)


def o70_deck(rm, R, a0, a1):
    """Ballatoio: travi a raggiera, tavolato curvo, bordo di legno e ottone, ringhiera a balaustri."""
    b = rm.g['WallBack']
    ri, h = 3.32, O70_H
    n = round((a1-a0)/6)
    for i in range(n):
        d0, d1 = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n)
        for j in range(4):
            r0, r1 = lerp(ri, O70_R+.03, j/4), lerp(ri, O70_R+.03, (j+1)/4)
            e = (.5*(j % 2))*(d1-d0)
            u0, u1 = max(a0, d0-e), (d1-e if i < n-1 else a1)
            b41_sec(b, r0+.004, r1-.004, u0+.06, u1-.06, h-.05, h+R.uniform(-.002, .002), R.choice(O70_PLANK), 2)
        b41_sec(b, ri-.05, ri+.05, d0, d1, h-.26, h+.015, O70_WOOD, 2)
        b41_sec(b, ri-.066, ri-.050, d0, d1, h-.14, h-.09, O70_BRASS, 2, PLASTER)
        with put(b, 0, 0, 0, d0+.01):
            box(b, R, ((ri+O70_R)/2, 0, h-.125), (O70_R-ri, .085, .14), O70_WOOD, 0, bev=.014)
        p = o70_xyz((ri+O70_R)/2, (d0+d1)/2, 0)
        L = O70_R*math.radians(d1-d0)/2+.03
        rm.col.append((Matrix.Translation(p) @ Matrix.Rotation(math.radians((d0+d1)/2), 4, 'Z'), [-(O70_R-ri)/2-.05, -L, h-.24], [(O70_R-ri)/2+.1, L, h]))
        rm.col.append((Matrix.Translation(o70_xyz(ri, (d0+d1)/2, 0)) @ Matrix.Rotation(math.radians((d0+d1)/2), 4, 'Z'), [-.05, -L*.8, h], [.04, L*.8, h+.98]))
    for d in range(round(a0/24)*24, round(a1), 24):
        if a0+2 < d < a1-2:
            with put(b, 0, 0, 0, d):
                curve_seg(b, R, (O70_R-.10, 0, h-.85), (O70_R-.20, 0, h-.26), (ri+.20, 0, h-.21), (.10, .11), O70_DARK)
    o70_rail(b, R, [o70_xyz(ri, lerp(a0, a1, i/(4*n)), h) for i in range(4*n+1)], 4*4)


def o70_rail(b, R, P, big):
    """Ringhiera: corrimano, traversa e balaustri torniti lungo i punti P; un ritto col pomo ogni big punti."""
    up = Vector((0, 0, 1))
    tube(b, [p+up*.94 for p in P[::2]], .036, col=O70_WOOD, n=10, reg=W_PAINT[1], k=3)
    tube(b, [p+up*.15 for p in P[::2]], .022, col=O70_WOOD, n=8, reg=W_PAINT[1], k=3)
    for i, p in enumerate(P):
        if i % big == 0 or i == len(P)-1:
            box(b, R, (p.x, p.y, p.z+.50), (.10, .10, 1.02), O70_WOOD, 2, bev=.018)
            turn(b, [(.050, 1.00, .8), (.062, 1.02, 1), (.040, 1.045, .9), (.064, 1.09, 1.05), (.050, 1.135, 1), (0, 1.15, 1)], O70_BRASS, tuple(p), PLASTER, 14)
        else:
            turn(b, [(.013, .15, .8), (.017, .27, .95), (.031, .40, 1), (.024, .52, 1), (.013, .62, .85), (.019, .68, 1), (.013, .74, .9), (.016, .94, 1)], '#94643A', tuple(p), W_PAINT[1], 9)


def o70_stair(rm, R, a0, a1):
    """Scala curva lungo il muro, dal pavimento al ballatoio: gradini, cosciale, ringhiera."""
    b = rm.g['Base']
    n, h, r0 = 16, O70_H, 3.32
    da = (a1-a0)/n
    st = h/n
    A = lambda s: a0+da*s
    for i in range(n):
        z = st*(i+1)
        lo, hi = sorted((A(i)-da*.12, A(i+1)))
        b41_sec(b, r0, O70_R+.04, lo, hi, z-.048, z, O70_PLANK[i % 4], 2)
        q0, q1 = sorted((A(i)+da*.06, A(i)+da*.16))
        b41_sec(b, r0+.03, O70_R+.04, q0, q1, z-st, z-.048, O70_DARK, 1, shade=(.55, .85))
        x = o70_xyz(3.84, A(i+.5), 0)
        rm.col.append((Matrix.Translation(x) @ Matrix.Rotation(math.radians(A(i+.5)), 4, 'Z'), [-.50, -.165, 0], [.50, .165, max(.02, z-st)]))
        if i > 1:
            x = o70_xyz(r0-.02, A(i+.5), 0)
            rm.col.append((Matrix.Translation(x) @ Matrix.Rotation(math.radians(A(i+.5)), 4, 'Z'), [-.05, -.14, 0], [.03, .14, z+.90]))
    P = [o70_xyz(r0-.02, A(s), st*(s+1)) for s in range(-1, n)]
    for p, q in zip(P[1:], P[2:]):
        v = (q-p)*.05
        seg(b, R, p-v-Vector((0, 0, .12)), q+v-Vector((0, 0, .12)), (.07, .30), O70_WOOD, .016)
        seg(b, R, p-v-Vector((0, 0, .06))+p.normalized()*-.036, q+v-Vector((0, 0, .06))+q.normalized()*-.036, (.012, .035), O70_BRASS, .003)
    o70_rail(b, R, [o70_xyz(r0-.02, A(s/2), st*(s/2+1)-.06) for s in range(0, 2*n-1)], 10)
    C = lambda s, z: [*o70_xyz(3.84, A(s), 0)[:2], z]
    rm.info['ramp'] = [C(-1, 0), C(7.5, st*8.5), .86]
    rm.info['stair'] = [C(7.5, st*8.5), C(n-.4, h), .86]


def p_o70_telescope(R):
    """Il grande telescopio: basamento a gradoni con luci verdi, piattaforma girevole, forcella, ruote graduate, tubo d'ottone puntato alla fessura."""
    mb = MB()
    turn(mb, [(1.30, 0, .55), (1.30, .13, .9), (1.27, .16, 1), (1.02, .165, .85)], '#7E6E60', reg=S_PAINT[0], n=64)
    turn(mb, [(1.05, .16, .6), (1.05, .31, .95), (1.02, .34, 1), (.80, .345, .85)], O70_DARK, reg=W_PAINT[1], n=64)
    turn(mb, [(.82, .34, .6), (.82, .50, .95), (.78, .54, 1), (.40, .545, .85)], O70_WOOD, reg=W_PAINT[1], n=64)
    for r, z in ((1.302, .125), (1.053, .305), (.823, .495)):
        ring_rod(mb, (0, 0, z), r, .014, O70_BRASS, 64)
        ring_rod(mb, (0, 0, z-.095), r, .009, O70_BRONZE, 64)
    for r, z, n, o in ((1.055, .245, 16, 0), (.825, .430, 12, 7)):                                     # vetri verdi accesi: bioluce del mare in fiale
        for i in range(n):
            a = 6.2832*i/n+math.radians(o)
            with put(mb, r*math.cos(a), r*math.sin(a), z, math.degrees(a)+90):
                turn_y_at(mb, (0, .012, 0), .040, .026, O70_BRASS)
                with glow(mb, '#5FE0C4' if i % 3 else '#A6F2DC'):
                    soft(mb, (0, -.020, -.025), (.050, .022, .050), '#5FE0C4' if i % 3 else '#A6F2DC', 2, 0, 12, 8)
    for i in range(24):                                                                               # borchie sul gradone di pietra
        a = 6.2832*(i+.5)/24
        soft(mb, (1.285*math.cos(a), 1.285*math.sin(a), .045), (.05, .05, .05), O70_BRONZE, 2, 0, 8, 6)
    turn(mb, [(.60, .54, .6), (.62, .57, .9), (.62, .63, 1), (.56, .66, 1), (.34, .70, 1), (.26, .78, .9), (.22, .90, 1), (.27, .98, 1), (.27, 1.02, 1), (0, 1.03, .9)], '#6A4A34', reg=PLASTER, n=48, sm=1)
    for i in range(12):
        a = .5236*i
        tube(mb, [(.585*math.cos(a), .585*math.sin(a), .655), (.36*math.cos(a), .36*math.sin(a), .715), (.255*math.cos(a), .255*math.sin(a), .82), (.262*math.cos(a), .262*math.sin(a), .97)], .016, .012, O70_BRASS, 8, PLASTER, 4)
    for r, z in ((.345, .705), (.275, .995)):
        ring_rod(mb, (0, 0, z), r, .018, O70_BRASS, 40)
    ring_rod(mb, (0, 0, .60), .625, .020, O70_BRASS, 48)
    for i in range(48):                                                                               # cremagliera del giro
        a = 6.2832*i/48
        with put(mb, .645*math.cos(a), .645*math.sin(a), .600, math.degrees(a)):
            box(mb, R, (0, 0, 0), (.035, .040, .050), O70_BRASS, 2, bev=.006)
    zc, el = 1.62, 42
    for s in (-1, 1):                                                                                 # forcella
        tube(mb, [(0, s*.10, .98), (0, s*.30, 1.06), (0, s*.40, 1.28), (0, s*.40, zc+.05)], .070, .055, O70_BRONZE, 14, PLASTER, 6)
        turn_y_at(mb, (0, s*.40+.07, zc), .125, .14, O70_BRASS)
        with put(mb, 0, s*.52, zc):                                                                   # ruota graduata con razze
            r = .60
            for q, t, c in ((r, .030, O70_BRASS), (r-.075, .016, O70_BRONZE), (.17, .022, O70_BRASS)):
                ring_rod(mb, (0, 0, 0), q, t, c, 48, 'y')
            for i in range(10):
                a = .6283*i+.2
                rod(mb, (.10*math.cos(a), 0, .10*math.sin(a)), (r*math.cos(a), 0, r*math.sin(a)), .020, O70_BRONZE, .014, 8)
            for i in range(60):
                a = .10472*i
                e = .055 if i % 5 else .085
                seg(mb, R, ((r-.01)*math.cos(a), s*.028, (r-.01)*math.sin(a)), ((r-e)*math.cos(a), s*.028, (r-e)*math.sin(a)), (.006, .010), '#5E4022', .001)
            if s < 0:
                for i in range(8):                                                                    # pomoli per girarla a mano
                    a = .7854*i
                    rod(mb, (r*math.cos(a), 0, r*math.sin(a)), ((r+.12)*math.cos(a), 0, (r+.12)*math.sin(a)), .013, O70_BRASS, .010, 8)
                    soft(mb, ((r+.13)*math.cos(a), 0, (r+.13)*math.sin(a)-.025), (.05, .05, .05), O70_WOOD, 2, 0, 9, 7, W_PAINT[1])
    with put(mb, 0, 0, zc, 0, 0, -(90-el)):                                                           # tubo: asse Z locale verso la fessura
        P = [(0, -1.02, .6), (.050, -1.02, .9), (.062, -1.00, 1), (.055, -.97, .9), (.055, -.88, .95), (.085, -.86, 1), (.090, -.80, 1), (.082, -.78, .85), (.080, -.52, 1), (.120, -.50, 1), (.128, -.44, 1), (.118, -.41, .85),
             (.150, -.30, .95), (.190, -.26, 1), (.196, -.18, 1), (.182, -.15, .8), (.178, .18, 1), (.196, .21, 1), (.196, .29, 1), (.180, .32, .85), (.168, .62, 1), (.190, .64, 1), (.196, .72, 1), (.176, .75, .85), (.170, 1.02, 1), (.205, 1.05, 1), (.215, 1.12, 1), (.235, 1.20, 1), (.330, 1.30, 1), (.345, 1.34, 1)]
        turn(mb, P[:12], O70_BRASS, reg=PLASTER, n=32)
        turn(mb, P[11:22], '#A9742E', reg=PLASTER, n=36)
        turn(mb, P[21:], O70_BRASS, reg=PLASTER, n=40)
        for z in (-.22, .25, .68):
            ring_rod(mb, (0, 0, z), .200, .012, O70_BRONZE, 36)
            for i in range(10):
                a = .6283*i
                soft(mb, (.204*math.cos(a), .204*math.sin(a), z-.016), (.032, .032, .032), '#E0B85A', 2, 0, 7, 5)
        for q, t, c in ((.40, .036, O70_BRASS), (.445, .016, O70_BRONZE)):                             # la grande lente nel suo cerchio
            ring_rod(mb, (0, 0, 1.42), q, t, c, 52)
        for i in range(12):
            a = .5236*i
            rod(mb, (.335*math.cos(a), .335*math.sin(a), 1.33), (.400*math.cos(a), .400*math.sin(a), 1.42), .012, O70_BRONZE)
            soft(mb, (.445*math.cos(a), .445*math.sin(a), 1.40), (.05, .05, .05), O70_BRASS, 2, 0, 8, 6)
        lens = lambda u, v, e: Vector((.385*v*math.cos(6.2832*u), .385*v*math.sin(6.2832*u), 1.42+e*.055*(1-v*v)))
        shade = lambda u, v: .72+.34*max(0, math.cos(6.2832*(u-.15)))*v+(.45 if .62 < v < .80 and .10 < u < .24 else 0)
        for e in (1, -1):
            with tint(mb, '#BFE0E2'):
                sheet(mb, lambda u, v: lens(u, v, e), 44, 12, PLASTER, shade, lambda u, v: (.4+.1*u, .4+.1*v), flip=e > 0)
        with put(mb, .27, 0, -.30):                                                                   # cercatore: un cannocchiale piccolo in groppa al grande
            turn(mb, [(0, -.30, .6), (.026, -.30, .9), (.022, -.26, .9), (.032, -.10, 1), (.032, .30, 1), (.045, .33, 1), (.045, .42, 1), (.036, .42, .5), (0, .40, .4)], O70_BRASS, reg=PLASTER, n=18)
        for z in (-.36, -.06):
            rod(mb, (.10, 0, z), (.27, 0, z), .012, O70_BRONZE)
        for s in (-1, 1):                                                                             # contrappesi sul lato dell'occhio
            rod(mb, (0, s*.09, -.60), (0, s*.24, -.66), .014, O70_BRONZE)
            soft(mb, (0, s*.27, -.74), (.13, .13, .15), '#6E5A48', 3, 0, 14, 9)
    for q in (-.17, .17):                                                                             # manovella e catena del giro lento
        rod(mb, (.52, q, .66), (.52, q, .92), .020, O70_BRONZE)
    rod(mb, (.52, -.20, .90), (.52, .20, .90), .014, IRONC)
    gear(mb, (.52, 0, .90), .105, O70_BRASS, 12, .035, 'y')
    seg(mb, R, (.52, -.21, .90), (.62, -.23, .99), (.028, .016), IRONC, .004)
    rod(mb, (.62, -.23, .99), (.62, -.33, .99), .018, O70_WOOD, reg=W_PAINT[1])
    return mb


def o70_globe(mb, R, x, y, z, r=.15, sea='#4E8A92', land='#C9A46A', tilt=22, legs='ring'):
    """Mappamondo dipinto col mare e le terre, meridiano d'ottone e piede tornito."""
    with put(mb, x, y, z, R.uniform(0, 360)):
        turn(mb, [(0, 0, .6), (r*.62, 0, .7), (r*.66, .012, 1), (r*.50, .026, 1), (r*.16, .045, .9), (r*.12, r*.38, 1), (r*.22, r*.46, 1), (0, r*.48, .9)], O70_WOOD, reg=W_PAINT[1], n=22, sm=1)
        c = r*1.62
        ring_rod(mb, (0, 0, c), r*1.13, r*.045, O70_BRASS, 34, 'y')
        s = R.uniform(0, 40)

        def f(u, v):
            a, p = 6.2832*u, math.pi*v
            return Vector((r*math.sin(p)*math.cos(a), r*math.sin(p)*math.sin(a), -r*math.cos(p)))

        def col(u, v):
            q = f(u, v)/r
            k = n3((q.x*1.7+s, q.y*1.7, q.z*1.7), 1.)+.4*n3((q.x*4, q.y*4+s, q.z*4), 1.)
            h = hx(land) if k > .10 else hx('#8A6A42') if k > .055 else hx(sea)
            return tuple(e*(.80+.25*max(0, q.z+.3)) for e in h)
        with put(mb, 0, 0, c, 0, 0, tilt):
            o = mb.t if hasattr(mb, 't') else None
            mb.t = None
            sheet(mb, f, 44, 26, PLASTER, 1., lambda u, v: (.42, .42), flip=False)
            k = len(mb.c)-45*27
            for i in range(45):
                for j in range(27):
                    mb.c[k+i*27+j] = col((i % 44)/44, j/26)
            mb.t = o
            rod(mb, (0, 0, -r*1.16), (0, 0, r*1.16), r*.035, O70_BRASS)


def o70_chart(mb, R, x, y, z, w, d, rz=0, seed=0, roll_=True):
    """Carta del cielo o della costa stesa: carta calda, fasce d'acqua, linee sottili, bordi che si arricciano."""
    A, B, D = hx('#DFC795'), hx('#A9BDB2'), hx('#94724C')

    def col(u, v):
        q = n3((u*2.4+seed, v*2.4, 3), 1.1)+.4*n3((u*6, v*6+seed, 3), 1.)
        e = min(u, 1-u, v, 1-v)
        g = min(abs((u*6) % 1-.5), abs((v*4) % 1-.5))
        c = D if abs(q) < .035 else B if q < 0 else A
        k = (.72+.28*min(1, e*14))*(.86 if g > .47 else 1.)
        return tuple(t*k for t in c)
    with put(mb, x, y, z, rz):
        f = lambda u, v: Vector((w*(u-.5), d*(v-.5), .004+.050*max(0, (abs(u-.5)-.40)/.10)**2+.003*math.sin(u*9+seed)))
        o = getattr(mb, 't', None)
        mb.t = None
        sheet(mb, f, 60, 40, PLASTER, 1., lambda u, v: (.2+.5*u, .2+.4*v), smooth=False)
        k = len(mb.c)-61*41
        for i in range(61):
            for j in range(41):
                mb.c[k+i*41+j] = col(i/60, j/40)
        mb.t = o
        if roll_:
            for s in (-1, 1):
                rod(mb, (s*(w/2+.004), -d/2, .040), (s*(w/2+.004), d/2, .040), .022, '#E6D4AC', n=10)


def o70_dividers(m, Q):
    """Compasso d'ottone da carteggio."""
    for s in (-1, 1):
        rod(m, (0, s*.004, .008), (.17, s*.035, .006), .0065, O70_BRASS, .003, 7)
    soft(m, (-.004, 0, 0), (.028, .028, .022), '#E0B85A', 2, 0, 10, 7)


def o70_armilla(m, Q, r=.13):
    """Sfera armillare da tavolo: cerchi incrociati, il sole nel mezzo."""
    turn(m, [(0, 0, .6), (.070, 0, .7), (.074, .012, 1), (.050, .024, 1), (.014, .045, .9), (.012, .090, 1), (.024, .100, 1), (0, .105, .9)], O70_BRONZE, reg=PLASTER, n=20, sm=1)
    for q, rx, rz, t in ((r, 90, 0, .007), (r*.95, 90, 62, .006), (r*.90, 24, 20, .009), (r*.86, 90, 118, .005)):
        with put(m, 0, 0, .10+r, rz, rx):
            ring_rod(m, (0, 0, 0), q, t, O70_BRASS, 34)
    rod(m, (0, 0, .10), (0, 0, .10+2*r), .003, O70_BRONZE)
    soft(m, (0, 0, .10+r-.028), (.056, .056, .056), '#E0A23A', 2, 0, 14, 10)


def o70_scope(mb, x, y, z, rz, el, L=.62, r=.036):
    """Cannocchiale su cavalletto basso."""
    with put(mb, x, y, z, rz):
        for a in (30, 150, 270):
            q = math.radians(a)
            rod(mb, (0, 0, .30), (.17*math.cos(q), .17*math.sin(q), 0), .011, O70_WOOD, .009, 7, W_PAINT[1])
        soft(mb, (0, 0, .28), (.055, .055, .055), O70_BRASS, 2, 0, 10, 7)
        with put(mb, 0, 0, .345, 0, 0, 90-el):
            turn(mb, [(0, -L*.45, .5), (r*.55, -L*.45, .9), (r*.62, -L*.40, 1), (r*.60, -L*.12, 1), (r*.80, -L*.11, 1), (r*.80, L*.18, 1), (r, L*.19, 1), (r, L*.50, 1), (r*1.18, L*.51, 1), (r*1.18, L*.56, 1), (r*.95, L*.56, .5), (0, L*.53, .35)], O70_BRASS, reg=PLASTER, n=20)


def p_o70_desk(R, w=1.45, d=.62, h=.80, seed=0, globe=-1):
    """Tavolo da carteggio: piano spesso, gambe a X di legno curvo, cassetti, carta stesa, mappamondo, lampada."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.03), (w+R.uniform(-.02, .02), d/3-.006, .06), O70_PLANK[(i+seed) % 4], 0, bev=.014)
    for s in (-1, 1):
        for a, b in ((-.06, -d+.07), (-d+.07, -.06)):
            curve_seg(mb, R, (s*(w/2-.13), a, 0), (s*(w/2-.13), (a+b)/2+(a-b)*.08, h*.45), (s*(w/2-.13), b, h-.06), (.075, .075), O70_WOOD)
        turn_y_at(mb, (s*(w/2-.13)-0, -d/2+.02, h*.45), .038, .05, O70_BRASS)
    rod(mb, (-w/2+.13, -d/2, h*.45), (w/2-.13, -d/2, h*.45), .026, O70_DARK, reg=W_PAINT[1])
    for i in range(2):
        x = (-1 if i else 1)*w*.17
        box(mb, R, (x, -d+.05, h-.125), (w*.32, .05, .12), O70_WOOD, 0, bev=.012)
        soft(mb, (x, -d+.018, h-.14), (.035, .03, .035), O70_BRASS, 2, 0, 9, 7)
    o70_chart(mb, R, -globe*w*.10, -d*.52, h, .72, .44, R.uniform(-6, 6), seed*3.1)
    o70_globe(mb, R, globe*w*.36, -.20, h, .135, ('#4E8A92', '#5E7EA0')[seed % 2])
    prop(mb, 'instrument', 'o70_compasso', o70_dividers, -globe*w*.06, -d*.60, h+.010, 35+50*seed)
    x = -globe*w*.40
    ship_lantern(mb, R, x, -.17, h, .92)
    for i in range(3):
        scroll(mb, R, (x+.02*i, -d+.17+.01*i, h+.034+.052*(i == 2)), .24, .026)
    return mb


def p_o70_wallmap(R, w=1.35, h=.92, seed=0):
    """Carta grande tesa fra due bastoni, col telo che la copre di giorno raccolto sopra."""
    mb = MB()
    with put(mb, 0, -.045, 0, 0, 90):
        o70_chart(mb, R, 0, 0, 0, w, h, 0, 5+seed*2.3, False)
    for s in (-1, 1):
        rod(mb, (-w/2-.07, -.05, s*h/2), (w/2+.07, -.05, s*h/2), .020, O70_WOOD, reg=W_PAINT[1])
        for q in (-1, 1):
            soft(mb, (q*(w/2+.085), -.05, s*h/2-.024), (.048, .048, .048), O70_BRASS, 2, 0, 10, 7)
    for q in (-1, 1):
        rod(mb, (q*w*.36, 0, h/2+.12), (q*w*.36, -.07, h/2+.12), .012, IRONC)
        tube(mb, [(q*w*.36, -.055, h/2+.12), (q*w*.36, -.055, h/2)], .006, col=ROPE, n=5, reg=PLASTER)
    f = lambda u, v: Vector((w*1.12*(u-.5), -.065-.050*math.sin(math.pi*v)-.012*math.sin(u*31), h/2+.18-.10*math.sin(math.pi*u*2)**2*.6-.13*v-.10*math.sin(math.pi*u)*v))
    with tint(mb, ('#B9563E', '#4E8A86')[seed % 2]):
        both_sheet(mb, f, 40, 8, .004)
    return mb


def p_o70_shelf(R, w=1.10, H=2.05, d=.34):
    """Scaffale degli strumenti: rotoli in cellette a losanga, libri, un mappamondo, scatole."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -d/2, H/2), (.06, d, H), O70_WOOD, 2, bev=.014)
    for i in range(3):
        box(mb, R, (lerp(-w/3, w/3, i/2), -.012, H/2), (w/3-.03, .022, H-.06), O70_PLANK[i], 2, bev=.006)
    Z = (.08, .72, 1.20, 1.62, H-.03)
    for z in Z:
        box(mb, R, (0, -d/2, z), (w-.10, d-.01, .045), O70_WOOD, 0, bev=.010)
    for s in (-1, 1):                                                                                 # losanghe piene di rotoli
        for q in (-.25, .25):
            seg(mb, R, (q*w-s*.22, -d/2, .11), (q*w+s*.22, -d/2, .69), (d-.05, .022), O70_PLANK[1], .004)
    for x, z in ((-.25*w, .16), (.25*w, .16), (0, .30), (-.25*w, .50), (.25*w, .50)):
        for i in range(5):
            scroll(mb, R, (x+R.uniform(-.07, .07), -d/2-.02, z+R.uniform(-.03, .06)), d-.06, R.uniform(.022, .030))
    with put(mb, 0, -.02, .745):
        fill_archive(mb, R, w-.14, .42, 'books')
    o70_globe(mb, R, -w*.24, -d/2, 1.225, .115, '#6E8EA0', '#D0B07A')
    prop(mb, 'instrument', 'o70_armilla', lambda m, Q: o70_armilla(m, Q, .11), w*.20, -d/2, 1.225, 30)
    for i, c in enumerate(('#8A5A3A', '#4E7E78')):
        box(mb, R, (-w*.26+.30*i, -d/2, 1.725), (.24, .22, .16), c, 0, bev=.012)
        soft(mb, (-w*.26+.30*i, -d/2-.118, 1.71), (.03, .02, .03), O70_BRASS, 2, 0, 8, 6)
    for i in range(4):
        scroll(mb, R, (w*.28, -.10-.05*i, 1.68+.02*(i % 2)), .30, .026, 'x')
    box(mb, R, (0, -d/2, H+.03), (w+.10, d+.07, .07), O70_WOOD, 0, bev=.022)
    return mb


def p_o70_plant_sill(R, k=3):
    """Vasi sul davanzale dell'arco: finocchio di mare e gerani, il vento li piega verso dentro."""
    mb = MB()
    for i in range(k):
        x = lerp(-.42, .42, i/max(1, k-1))
        plant(mb, R, x, -.02, 0, R.uniform(.62, .82), R.choice(('#D8694A', '#E3B0A2', None)), 1.1)
    return mb


def p_o70_night_seat(R):
    """La poltroncina delle notti lunghe: panca girevole a gradino, coperta, due tazze, uno sgabellino accanto."""
    mb = MB()
    turn(mb, [(0, 0, .5), (.24, 0, .7), (.25, .03, 1), (.10, .06, .9), (.055, .10, .9), (.055, .38, 1), (.20, .42, .9)], O70_DARK, reg=W_PAINT[1], n=26)
    soft(mb, (0, 0, .40), (.50, .48, .11), '#A8432F', 4, .03, 24, 9)
    for i in range(7):
        a = math.radians(lerp(20, 160, i/6))
        rod(mb, (.21*math.cos(a), .20*math.sin(a), .44), (.27*math.cos(a), .25*math.sin(a), .86), .013, '#94643A', reg=W_PAINT[1])
    tube(mb, [(.27*math.cos(math.radians(a)), .25*math.sin(math.radians(a)), .87) for a in range(5, 180, 17)], .028, col=O70_WOOD, n=10, reg=W_PAINT[1])
    f = lambda u, v: (lambda a, q: Vector(((.285+.02*math.sin(u*17+v*5))*math.cos(a), (.265+.02*math.sin(u*17+v*5))*math.sin(a), .90-q)))(math.radians(lerp(38, 146, u)), .40*v*(1+.10*math.sin(u*9)))
    with tint(mb, '#3E7E86'):
        both_sheet(mb, f, 30, 12, .006)
    return mb


def o70_moons(rm, R):
    """Il fregio delle lune: tredici dischi girevoli lungo il muro, uno per giorno di marea grande; il filo d'ottone segna stanotte."""
    m = rm.g['WallFront']
    for i in range(13):
        d = lerp(186, 304, i/12)
        z = 2.92+.03*math.sin(i*1.3)
        with on_in(m, O70_R-.05, d, z):
            turn_y_at(m, (0, 0, 0), .185, .050, O70_DARK)
            ring_rod(m, (0, -.055, 0), .178, .013, O70_BRASS, 30, 'y')
            turn_y_at(m, (0, -.040, 0), .160, .018, '#2E4560')
            k = math.cos(2*math.pi*i/12)                                                              # fase: 1 nuova, -1 piena
            P = []
            n = 20
            for j in range(n+1):
                a = math.pi*(j/n-.5)
                P.append((.142*math.cos(a), .142*math.sin(a)))
            for (x0, z0), (x1, z1) in zip(P, P[1:]):
                g = 1 if i <= 6 else -1
                q = [(g*x0*k, -.064, z0), (g*x0, -.064, z0), (g*x1, -.064, z1), (g*x1*k, -.064, z1)]
                with tint(m, '#F0DFB4'):
                    quad(m, q if g > 0 else q[::-1], PLASTER, 1.)
        with on_in(m, O70_R-.04, d+4.9, z-.02):
            soft(m, (0, 0, -.03), (.05, .04, .05), O70_BRASS, 2, 0, 9, 7) if i < 12 else None
    tube(m, [o70_xyz(O70_R-.10, lerp(184, 306, i/30), 2.66+.02*math.sin(i)) for i in range(31)], .010, col=O70_BRASS, n=6, reg=PLASTER, k=2)
    with on_in(m, O70_R-.11, 243, 2.60):
        turn(m, [(0, -.15, .8), (.028, -.10, 1), (.034, -.04, 1), (.012, .05, 1), (.012, .08, 1), (0, .09, 1)], '#5FBFB0', reg=PLASTER, n=14)


def nr_observatory(R):
    """Sala dell'osservatorio: qualcuno passa qui tutte le notti chiare, e da poco qualcuno di piccolo gli tiene compagnia."""
    rm = Room('nr_observatory')
    r = O70_R
    b, wb, wf, mc = (rm.g[k] for k in ('Base', 'WallBack', 'WallFront', 'Ceiling'))
    B = ngon(r, 60)
    under(b, B, '#5A4C44', -.04)
    BR = ((1.62, 1.66), (2.36, 2.44), (2.52, 2.56))
    fl_slabs(b, R, B, .62, ('#A8998A', '#9A8C80', '#B6A692', '#8E8278', '#AE9C88'), .42, .014, lambda x, y: math.hypot(x, y) > .9)
    for r0, r1 in BR:
        o70_annulus(b, r0, r1, .002, O70_BRASS)
    for i in range(16):                                                                               # rosa dei venti d'ottone fra i cerchi
        with put(b, 0, 0, .004, 22.5*i):
            e = .60 if i % 4 == 0 else .34 if i % 2 == 0 else .16
            with tint(b, O70_BRASS if i % 2 == 0 else O70_BRONZE):
                quad(b, [(1.68, -.045, .006), (1.68+e, 0, .006), (1.68, .045, .006)], PLASTER, 1.)
    rim(rm, R, B, '#9A8E82', t=.24)
    poly_box(rm, B, 6.4)
    rm.within = r-.3
    dg = math.degrees(math.asin(.62/r))
    H = [(d, w, z0, z1) for d, w, z0, z1 in O70_ARCH]
    b41_wall(wb, R, r, 0, O70_D, O70_LIME, 14, 168)
    b41_wall(wb, R, r, 0, O70_D, O70_LIME, 168, 192, H[:1])
    b41_wall(wf, R, r, 0, O70_D, O70_LIME, 192, 350, [(270, 1.24, 0, 2.14)])
    b41_wall(wf, R, r, 0, O70_D, O70_LIME, -10, 14, H[1:])
    at = ringer(rm, r)
    with on_in(wf, r-.03, 270):
        door_in(wf, R, 0, 1.15, 2.12, '#3E8F88', True, O70_WOOD)
    rm.exits += [dict(to='outside', at=[0, 0, r-.30])]
    rm.info = dict(size=[2*r, 2*r, O70_D+O70_TOP], spawn=[0, .05, 3.35], cam='front', sky=2.2)
    for q in O70_ARCH:
        o70_arch(rm, R, *q)
    for d in (24, 66, 200, 246, 306, 342):
        o70_column(rm, R, d)
    o70_dome_shell(rm, R)
    o70_sky(rm, R)
    o70_stair(rm, R, 163, 98)
    o70_deck(rm, R, -52, 98)
    rm.put(p_o70_telescope(R), 0, .15, 0, solid=False)
    for a in (0, 30, 60):
        rm.col.append((Matrix.Translation((0, .15, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-1.12, -.60, 0], [1.12, .60, 1.6]))
        rm.col.append((Matrix.Translation((0, .15, 0)) @ Matrix.Rotation(math.radians(a+90), 4, 'Z'), [-1.12, -.60, 0], [1.12, .60, 1.6]))
    rm.cool = True
    for a in (35, 155, 275):
        q = o70_xyz(1.55, a, .42)
        rm.light('omni', (q.x, q.y+.15, q.z), '#6FE0D0', .7, 2.0)
    s = lambda w: r-math.sqrt(r*r-(w/2)**2)
    at(p_o70_desk(R, 1.45, .62, .80, 0, -1), 45, .10+s(1.45))
    at(p_o70_wallmap(R, 1.35, .92, 0), 45, .06+s(1.4), 1.72, 'WallBack', False)
    at(p_o70_desk(R, 1.35, .60, .80, 1, 1), 86, .10+s(1.35))
    at(p_o70_wallmap(R, 1.20, .86, 1), 86, .06+s(1.3), 1.74, 'WallBack', False)
    at(p_o70_shelf(R), 320, .06+s(1.1))
    for d in O70_ARCH:
        at(p_o70_plant_sill(R, 3 if d[0] == 180 else 2), d[0], -.12, d[2]+.02, None, False)
    # la notte lunga: sedia del guardiano all'oculare, sgabello e cannocchiale del piccolo all'arco
    rm.put(p_o70_night_seat(R), 1.72, .50, 95, solid=.8)
    m = MB()
    box(m, R, (0, 0, .13), (.44, .34, .26), '#4E7E78', 0, bev=.02)
    box(m, R, (0, 0, .27), (.48, .38, .03), O70_PLANK[0], 0, bev=.010)
    at(m, 193, .55)
    m = MB()
    o70_scope(m, 0, 0, 0, 180, 8, .55, .030)
    rm.put(m, -r+.20, -.36, 0, .76, 'WallFront', False)
    # sul ballatoio
    m = MB()
    o70_scope(m, 0, 0, 0, 0, 24, .82, .046)
    at(m, 74, .62, O70_H+.0, 'WallBack', False, 90)
    m = MB()
    o70_scope(m, 0, 0, 0, 0, 38, .70, .040)
    at(m, 40, .55, O70_H, 'WallBack', False, 60)
    m = MB()
    [book(m, R, .02*(i % 2), 0, .055*i, BOOKC[(i*3) % 7], (.26-.015*i, .19, .05), R.uniform(-12, 12)) for i in range(5)]
    at(m, 22, .28, O70_H, 'WallBack', False)
    m = p_chart_basket(R, 9)
    at(m, 8, .32, O70_H, 'WallBack', False)
    m = MB()
    plant(m, R, 0, 0, 0, 1.1, '#8E6AA8', 1.2)
    at(m, 57, .30, O70_H, 'WallBack', False)
    m = MB()
    plant(m, R, 0, 0, 0, 1.0, '#D8694A', 1.2)
    at(m, -32, .30, O70_H, 'WallBack', False)
    at(p_chest(R, .78, .42, .42, '#3E6E78', BRASS), -14, .10+s(.78), O70_H, 'WallBack', False)
    # accanto alla porta e sotto la scala
    at(p_cloaks(R, .95), 291, .08+s(.95), 1.72, None, False)
    at(p_bench(R, .98, .32, .44, O70_WOOD), 291, .10+s(.98))
    at(p_open_hatch(R, .84, .80, O70_WOOD, -100), 223, .72)
    q = o70_xyz(r-.95, 223, 0)
    rm.exits += [dict(to='nr_observer_home', at=[q.x, 0, -q.y])]
    o70_moons(rm, R)
    for d in (24, 66, 200, 246, 306):                                                                 # lanterne alle colonne
        p = o70_xyz(r-.42, d, 2.10)
        g = 'WallBack' if d < 180 else 'WallFront'
        m = MB()
        tube(m, [(0, .16, .24), (0, .02, .30), (0, -.02, .22)], .012, col=IRONC, n=7, reg=PLASTER)
        ship_lantern(m, R, 0, -.02, -.24, 1.15)
        rm.put(m, p.x, p.y, d-90, p.z, g, False)
        rm.light('omni', (p.x*.90, p.y*.90, p.z-.08), '#FFB45E', 1.0, 4.6)
    m = MB()
    prop(m, 'tankard', 'o70_tazza_grande', lambda q, Q: mug(q, 0, 0, 0, '#8E5A3A', 1.15), .93, .86, .168, 40)
    prop(m, 'tankard', 'o70_tazza_piccola', lambda q, Q: mug(q, 0, 0, 0, '#4F8A86', .85), 1.08, .72, .168, 210)
    prop(m, 'toy', 'o70_barchetta', lambda q, Q: merge(q, p_framed_toy_boat(Q)), 1.0, -.72, .168, 30)
    rm.put(m, 0, 0, solid=False)
    return rm


def p_framed_toy_boat(R):
    """Barchetta di legno del piccolo, con la vela rossa rattoppata."""
    mb = MB()
    b41_hull(mb, [(-.10, 0, .05), (-.06, -.035, .05), (.06, -.035, .05), (.11, 0, .055), (.06, .035, .05), (-.06, .035, .05), (-.06, -.018, 0), (.06, -.018, 0), (.06, .018, 0), (-.06, .018, 0)],
             ((0, 1, 2, 3, 4, 5), (6, 7, 8, 9), (1, 2, 7, 6), (4, 5, 9, 8), (0, 1, 6), (0, 6, 9), (0, 9, 5), (3, 2, 7), (3, 7, 8), (3, 8, 4)), '#9A6A3C')
    rod(mb, (.01, 0, .05), (.01, 0, .21), .004, '#7E5232', reg=W_PAINT[1])
    both(mb, [(.004, 0, .20), (.004, 0, .07), (-.085, .012, .075)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx('#C4503A'))]*3)
    both(mb, [(.016, 0, .19), (.016, 0, .075), (.09, -.008, .075)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx('#EADFC4'))]*3)
    return mb


ROOMS.update(nr_observatory=nr_observatory)
THEME_OF.update(nr_observatory='d42_inn')
FEW.update(nr_observatory=12)
