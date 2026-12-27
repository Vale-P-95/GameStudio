# Interni di Floe, seconda serie: la casa lunga fra le costole di balena (tavola approvata floe-casa-lunga, riquadro sinistro).
# Volta di costole vere che si stringe verso il fondo, pelli cucite, vertebre in colmo, focolare con foro del fumo sull'aurora, letti di pellicce.
O78_HW, O78_Y, O78_H = 3.62, 5.25, 4.02                                                              # mezza larghezza, mezza lunghezza, colmo
O78_TC = .205                                                                                        # sotto: parete; sopra: volta
O78_RIBS = [lerp(-5.02, 5.02, i/7) for i in range(8)]
O78_BONE, O78_BONE2, O78_WOOD, O78_CORD = '#F0E9D6', '#B5A488', '#7E6248', '#A98658'
O78_HIDES = ('#7A5646', '#A08468', '#64443A', '#C0AA8C', '#80402F', '#8A6A54', '#B4977A', '#6E4C40')
O78_BLUE, O78_BLUE2, O78_RED = '#3A629C', '#8FB6D2', '#A2402E'
O78_OPEN = {2: .055, 3: .125}                                                                        # campate aperte sul cielo: mezza apertura


def o78_sx(y):
    return 1-.07*(max(0, -y-2)/3.25)**2-.34*(max(0, y-1)/4.25)**2


def o78_sz(y):
    return 1-.05*(max(0, -y-2)/3.25)**2-.27*(max(0, y-1)/4.25)**2


def o78_p(t, y, o=0.):
    """Punto della volta: t da 0 (terra a destra) a 1 (terra a sinistra), o = distanza verso fuori."""
    a = math.pi*t
    c, s = math.cos(a), max(0, math.sin(a))
    return Vector((math.copysign(abs(c)**.88, c)*(O78_HW*o78_sx(y)+o), y, s**.85*(O78_H*o78_sz(y)+o)))


def o78_t(z, y=0.):
    """t della volta all'altezza z, lato destro."""
    return math.asin(min(1, z/(O78_H*o78_sz(y)))**(1/.85))/math.pi


def o78_ring(mb, c, r, t, col=ROPE, n=18, ax='z'):
    """Anello leggero di corda o d'osso."""
    P = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    tube(mb, [Vector(c)+Vector(P(6.28319*i/n)) for i in range(n+1)], t, col=col, n=4 if t < .008 else 5, reg=PLASTER, k=1, caps=False)


def o78_sheet(mb, f, a, b, col, eye, reg=PLASTER, us=None, smooth=True):
    """Superficie girata sempre verso il punto eye."""
    p, q, r = f(.5, .5), f(.51, .5), f(.5, .51)
    n = (q-p).cross(r-p)
    sheet(mb, f, a, b, reg, col, us or (lambda u, v: (tri_wave(u*1.7), .1+.8*v)), flip=n.dot(Vector(eye)-p) < 0, smooth=smooth)


def o78_mix(a, b, t):
    return tuple(lerp(p, q, max(0, min(1, t))) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))


def o78_bone(mb, P, R0, flat=.78, seed=0, axis=(0, 1, 0), n=13, k=4, foot=False):
    """Osso lungo lungo i punti P con raggi R0: sezione piatta, solchi per il lungo, chiazze ambrate, teste piene."""
    Q = [Vector(p) for p in P]
    Q = [Q[0]*2-Q[1]]+Q+[Q[-1]*2-Q[-2]]
    C_, W = [], []
    for i in range(len(Q)-3):
        a, b, c, d = Q[i:i+4]
        for j in range(k):
            t = j/k
            C_.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            W.append(lerp(R0[i], R0[i+1], t*t*(3-2*t)))
    C_.append(Q[-2])
    W.append(R0[-1])
    T0, T1 = (C_[1]-C_[0]).normalized(), (C_[-1]-C_[-2]).normalized()
    C_ = [C_[0]-T0*W[0]*.30, C_[0]-T0*W[0]*.18]+C_+[C_[-1]+T1*W[-1]*.45, C_[-1]+T1*W[-1]*.62]
    W = [.001, W[0]*.72]+W+[W[-1]*.66, .001]
    m = len(C_)
    Y = Vector(axis)
    V, K, U = [], [], []
    for i, p in enumerate(C_):
        T = (C_[min(m-1, i+1)]-C_[max(0, i-1)]).normalized()
        N = Y.cross(T).normalized()
        B = T.cross(N).normalized()
        for j in range(n+1):
            a = 2*math.pi*(j % n)/n
            e = W[i]*(1+.13*n3((math.cos(a)*1.4+seed, math.sin(a)*1.4, i*.33), 1.)+.05*math.cos(3*a+seed))
            q = p+N*math.cos(a)*e+B*math.sin(a)*e*flat
            V.append(q)
            g = n3((math.cos(a)*3+seed, math.sin(a)*3, i*.16), 1.2)
            h = n3((q.x*1.1+seed, q.y*1.1, q.z*1.4), 1.3)
            c = o78_mix(O78_BONE, O78_BONE2, .16+1.15*max(0, g-.06)+.75*max(0, h-.05)+(.42*max(0, 1-q.z/.7) if foot else 0))
            K.append(tuple(x*(.90+.14*math.sin(a+.7)) for x in c))
            U.append(uv(PLASTER, .1+.8*abs((i*.11) % 2-1), abs(2*j/n-1)))
    w = n+1
    mb.add(V, [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m-1) for j in range(n)], U, K)


def o78_fur(mb, R, f, n, cols, L=(.05, .09), w=.0065, us=(0, 1), vs=(0, 1), sway=.55, up=.012):
    """Pelo a ciocche sulla superficie f(u, v), pettinato verso v crescente; la faccia segue la normale du x dv."""
    for _ in range(n):
        u, v = R.uniform(*us), R.uniform(*vs)
        p = f(u, v)
        a, b = (f(min(1, u+.01), v)-f(max(0, u-.01), v)), (f(u, min(1, v+.01))-f(u, max(0, v-.01)))
        N = a.cross(b)
        if N.length < 1e-9:
            continue
        N.normalize()
        d = (b.normalized()+a.normalized()*(sway*2*n3((p.x*2.3, p.y*2.3, p.z*2.3+4), 1.3)+R.gauss(0, .16))).normalized()
        s = d.cross(N)*R.uniform(.7, 1.2)*w
        q = R.uniform(*L)
        k = n3((p.x*4, p.y*4, p.z*4), 1.4)+R.gauss(0, .2)
        c = cols[0] if abs(k) < .22 else cols[1] if k > 0 else cols[2]
        g = p+N*.005
        m = p+d*q*.5+N*(up+.004)
        e = p+d*q+N*up*R.uniform(.2, 1.1)
        with tint(mb, c):
            mb.add([g-s, g+s, m+s*.8, m-s*.8, e], [(0, 1, 2, 3), (3, 2, 4)], [uv(PLASTER, .4, .4)]*5, [.84, .84, 1, 1, 1.12])


def o78_skins(rm, R):
    """Pelli cucite, una fila per campata: concia diversa, orli scuri, punti di corda sulle giunture."""
    ys = [-O78_Y]+O78_RIBS[1:-1]+[O78_Y]
    for i in range(7):
        y0, y1 = ys[i], ys[i+1]
        op = O78_OPEN.get(i, 0)
        for sg in (0, 1):
            top = .5-op
            T = [0, .055, O78_TC, .305+R.uniform(-.02, .02), top] if op < .1 else [0, .055, O78_TC, top]
            for k in range(len(T)-1):
                wave = lambda y, q: 0 if q in (0, len(T)-1) or T[q] == O78_TC else .010*n3((y*2.1, q*3.3+i, sg*5), 1.3)

                def f(u, v, y0=y0, y1=y1, k=k, sg=sg):
                    y = lerp(y0, y1, u)
                    t = lerp(T[k]+wave(y, k), T[k+1]+wave(y, k+1), v)
                    o = .115-.10*math.sin(math.pi*u)*min(1, t*12)+.022*n3((y*2.4, t*22, i), 1.2)
                    q = o78_p(1-t if sg else t, y, o)
                    q.z -= .08 if k == 0 and v == 0 else 0
                    return q
                c = O78_HIDES[(i*3+k*2+sg*5) % 8] if k else '#6E4A36'

                def col(u, v, c=c, k=k, sg=sg):
                    e = min(u, 1-u, v*1.0, (1-v)*1.0)
                    g = n3((u*2.6+i*3, v*2.6+k*2, sg*4), 1.2)+.5*n3((u*8, v*8+i, k), 1.)
                    q = o78_mix(c, '#D2BC9C', max(0, g)*.7)
                    q = o78_mix(q, '#4E342C', max(0, -g)*.6)
                    return tuple(x*(.70+.30*min(1, e*9)) for x in q)
                g = rm.g[('WallLeft' if sg else 'WallRight') if T[k+1] <= O78_TC else 'Ceiling']
                o78_sheet(g, f, 16, 12, col, (0, (y0+y1)/2, 1.2))
                if k and T[k] != O78_TC:                                                              # punti di cucitura sulla giuntura bassa
                    for j in range(9):
                        u = (j+.6)/9.2
                        a, b, m = (f(u+q*.012, .0)+(f(u, .05 if q >= 0 else 0)-f(u, 0))*q*.9 for q in (1, -1, 0))
                        w = (Vector((0, 0, 1.2))-m)
                        w.y = 0
                        w = w.normalized()
                        d = (f(u, .06)-f(u, 0)).normalized()*.045
                        tube(g, [m-d+w*.004, m+w*.020, m+d+Vector((0, .02, 0))+w*.004], .0065, col='#E2CFA4', n=4, reg=PLASTER, k=1, caps=False)
            if op:                                                                                    # lembo arrotolato e legato sull'orlo dell'apertura
                g = rm.g['Ceiling']
                P = [o78_p(1-top if sg else top, lerp(y0+.10, y1-.10, q/6), .02+.02*math.sin(q*2)) for q in range(7)]
                tube(g, P, .085, col=O78_HIDES[(i+sg*3) % 8], n=12, reg=PLASTER, k=4, wob=.16)
                for q in (1, 3, 5):
                    lash(g, P[q], .092, (0, 1, 0), 3, .012, O78_CORD)
    for y, k, name in ((-O78_Y, 1, 'WallFront'), (O78_Y, -1, 'WallBack')):                            # testate di pelle tesa
        m = rm.g[name]
        for a, b, c0 in ((0, .34, '#7A5646'), (.34, .66, '#8A6A54'), (.66, 1, '#6E4C40')):
            for z0, z1 in ((0, .46), (.46, 1)):
                def f(u, v, a=a, b=b, z0=z0, z1=z1):
                    q = lerp(a, b, u)
                    x = lerp(-1, 1, q)*O78_HW*o78_sx(y)*1.08
                    tt = math.acos(min(1, abs(x)/(O78_HW*o78_sx(y)*1.081))**(1/.88))
                    z = math.sin(tt)**.85*O78_H*o78_sz(y)*1.06
                    return Vector((x, y-k*(.04+.05*math.sin(math.pi*u)*math.sin(math.pi*v)), z*lerp(z0, z1, v)))

                def col(u, v, c=c0 if z0 == 0 else O78_HIDES[int(a*9) % 8]):
                    g = n3((u*3+a*9, v*3+z0*5, y), 1.2)+.4*n3((u*9, v*9, a), 1.)
                    e = min(u, 1-u, v, 1-v)
                    return tuple(x*(.70+.30*min(1, e*10)) for x in o78_mix(o78_mix(c, '#D8B88E', g), '#5A3628', -g*.7))
                o78_sheet(m, f, 16, 12, col, (0, 0, 1.2))
        H = lambda x: math.sin(math.acos(min(1, abs(x)/(O78_HW*o78_sx(y)))**(1/.88)))**.85*O78_H*o78_sz(y)
        for x in ((-2.45, -1.62, -.78, .78, 1.62, 2.45) if k > 0 else (-1.55, 1.55)):                 # ossatura di pali della testata
            pole(m, R, (x*1.02, y+k*.06, -.05), (x*.95, y+k*.06, H(x*.95)-.02), .062, O78_WOOD, .12, .05)
        z = 2.34 if k > 0 else 2.30
        w = 3.0 if k > 0 else 1.78
        pole(m, R, (-w, y+k*.13, z-.02), (w, y+k*.13, z+.03), .062, O78_WOOD, .12)
        for x in ((-2.42, -1.60, 1.60, 2.42) if k > 0 else (-1.52, 1.52)):
            lash(m, (x*.97, y+k*.10, z), .108, (1, 0, .3), 4, .013, O78_CORD)


def o78_ribs(rm, R):
    """Otto coppie di costole che salgono da terra alle vertebre, legate alla base e in colmo."""
    for i, y in enumerate(O78_RIBS):
        for sg in (0, 1):
            j = .05*math.sin(i*2.3+sg)
            tt = [0, .02, .05, .09, .14, O78_TC, .27, .34, .41, .486]
            rr = [.185, .165, .150, .142, .138, .134, .126, .115, .104, .118]
            P = [o78_p(1-t if sg else t, y+j*math.sin(t*6), -.045) for t in tt]
            P[0].z = -.06
            s = o78_sx(y)**.7
            rr = [r*s for r in rr]
            o78_bone(rm.g['WallLeft' if sg else 'WallRight'], P[:7], rr[:7], .74, i*3.1+sg*7, k=4, foot=True)
            o78_bone(rm.g['Ceiling'], P[5:], rr[5:], .74, i*3.1+sg*7, k=4)
            for t, k in ((.085, 4), (.445, 4)):
                a, b = o78_p(t-.01, y), o78_p(t+.01, y)
                d = b-a
                c = o78_p(t, y+j*math.sin(t*6), -.045)
                if sg:
                    c.x, d.x = -c.x, -d.x
                lash(rm.g['Ceiling' if t > .2 else ('WallLeft' if sg else 'WallRight')], c, (.150 if t < .2 else .118)*s, d, k, .014, O78_CORD)
    m = rm.g['Ceiling']
    tube(m, [(0, lerp(-O78_Y, O78_Y, i/16), O78_H*o78_sz(lerp(-O78_Y, O78_Y, i/16))-.03) for i in range(17)], .075, col='#C9B28A', n=9, reg=PLASTER, k=2, wob=.10)
    n = 24
    for i in range(n):                                                                                # vertebre in colmo
        y = lerp(-O78_Y+.12, O78_Y-.12, i/(n-1))
        s = (1.12+.05*math.sin(i*1.9))*o78_sz(y)
        z = O78_H*o78_sz(y)-.03
        with put(m, 0, y, z, 0, 90, 0, s):
            turn(m, [(0, -.165, .7), (.115, -.160, .85), (.150, -.135, 1), (.112, -.075, .9), (.098, 0, .86), (.112, .075, .9), (.150, .135, 1), (.115, .160, .85), (0, .165, .7)], O78_BONE if i % 3 else '#D9C79E', reg=PLASTER, n=14, wob=.05)
        for sg in (-1, 1):
            o78_bone(m, [(sg*.08, y, z+.01), (sg*.22, y+.03, z-.02), (sg*.38*s, y+.07, z-.075)], [.060, .040, .052], .42, i+sg, axis=(0, 1, 0), n=8, k=2)


def o78_sky(rm):
    """Notte artica oltre l'apertura del fumo: blu fondo, tende verdi d'aurora, stelle."""
    m = rm.g['Ceiling']
    o = getattr(m, 'sky', False)
    m.sky = True

    def S(u, v):
        a = math.radians(lerp(26, 154, u))
        return Vector((4.3*math.cos(a)*1.1, lerp(-8.5, 8.0, v), 2.2+3.1*math.sin(a)))

    def col(u, v):
        c = o78_mix('#2A5C9E', '#142A62', 1-abs(2*u-1))
        k = u+.07*math.sin(v*13)+.03*math.sin(v*31+1)
        for q, w, h, e in ((.20, .06, '#58E8A4', .95), (.33, .035, '#7A8AE0', .6), (.42, .05, '#4CDCA6', .9), (.60, .07, '#3CC8A0', .85), (.70, .035, '#8A7AD8', .55), (.81, .06, '#58E8A4', .95)):
            c = o78_mix(c, h, e*math.exp(-((k-q)/w)**2)*(.65+.35*math.sin(v*50+q*9)))
        return c
    try:
        with glow(m, '#FFFFFF'):
            m.t = None
            o78_sheet(m, S, 56, 44, col, (0, -.5, 1.), us=lambda u, v: (.4, .4), smooth=False)
            Q = random.Random(78)
            for _ in range(60):
                p = S(Q.uniform(.1, .9), Q.uniform(.05, .95))
                w = (Vector((0, -.5, 1))-p).normalized()
                a = w.orthogonal().normalized()*Q.uniform(.008, .020)
                b = w.cross(a)
                p = p+w*.05
                m.add([p+a, p+b, p-a, p-b], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [hx('#FFF6DC')]*4, smooth=False)
    finally:
        m.sky = o
    WINDOWS.append((Matrix.Translation((0, .55, O78_H-.12)) @ Matrix.Rotation(math.radians(90), 4, 'X'), 1.5, 1.9))


def p_o78_lantern(R):
    """Lanterna da costola: vescica tesa fra quattro ossicini, cappello di legno."""
    mb = MB()
    turn(mb, [(0, 0, .6), (.075, 0, .7), (.088, .018, 1), (.074, .038, .9), (0, .038, .8)], '#6E5038', reg=W_PAINT[1], n=14)
    with glow(mb, '#FFFFFF'):
        mb.t = None
        Z = ((.038, .058, '#7A2E0A'), (.09, .072, '#B85A12'), (.15, .074, '#F0A038'), (.21, .066, '#C46A18'), (.26, .046, '#7E3610'))
        V, K = [], []
        for z, q, c in Z:
            V += [(q*math.cos(.44880*i), q*math.sin(.44880*i), z) for i in range(14)]
            K += [tuple(k*(.8 if i % 7 == 0 else 1) for k in hx(c)) for i in range(14)]
        mb.add(V, [(14*j+i, 14*j+(i+1) % 14, 14*j+14+(i+1) % 14, 14*j+14+i) for j in range(4) for i in range(14)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=True)
    for i in range(4):
        a = 1.5708*i+.6
        tube(mb, [(.080*math.cos(a), .080*math.sin(a), .03), (.094*math.cos(a), .094*math.sin(a), .14), (.070*math.cos(a), .070*math.sin(a), .25), (.04*math.cos(a), .04*math.sin(a), .29)], .010, .007, O78_BONE, 6, PLASTER, 3)
    turn(mb, [(.062, .255, .7), (.080, .268, 1), (.040, .300, 1), (0, .312, .9)], '#6E5038', reg=W_PAINT[1], n=14)
    tube(mb, [(-.04, 0, .295), (-.055, 0, .36), (0, 0, .40), (.055, 0, .36), (.04, 0, .295)], .007, col=O78_CORD, n=5, reg=PLASTER, k=3)
    return mb


def p_o78_hearth(R):
    """Focolare di massi con treppiede di pali, paiolo a catena, bricco appeso, legna ossuta che arde."""
    mb = MB()
    n = 15
    for k, (r, z, s, q) in enumerate(((.70, 0, .34, 13), (.655, .20, .28, 14))):
        for i in range(q):
            a = 6.2832*(i+.5*k)/q+R.uniform(-.03, .03)
            e = s*R.uniform(.90, 1.10)
            with tint(mb, R.choice(('#8E8A88', '#7A7E86', '#A09488', '#6E7480', '#98887A'))), put(mb, r*math.cos(a), r*math.sin(a), z+e*.36, math.degrees(a)+90):
                boulder(mb, R, (0, 0, 0), (e*1.08, e*.86, e*.84), rough=.10)
    turn(mb, [(.60, .02, .5), (.56, .10, .5), (0, .10, .5)], '#5A5048', reg=PLASTER, n=30)
    with put(mb, 0, 0, .13):
        embers(mb, R, 1.02, 1.02, 8, .16, .9)
    for i in range(7):
        a = .8976*i+.2
        with tint(mb, R.choice(('#6E4A32', '#4E3830', '#7E5638'))):
            log(mb, R, (.46*math.cos(a), .46*math.sin(a), .16), (.05*math.cos(a+.5), .05*math.sin(a+.5), .30), .046, .038, wob=.16)
    for x, y, h in ((0, 0, .44), (.17, .10, .30), (-.16, .06, .34), (.04, -.18, .30), (-.10, -.12, .26), (.12, -.05, .36)):
        with put(mb, x, y, .19, R.uniform(0, 180)):
            flame(mb, R, h, .15, 2)
    top = Vector((0, 0, 2.05))
    for a in (90, 215, 325):
        q = math.radians(a)
        d = Vector((math.cos(q), math.sin(q), 0))
        pole(mb, R, d*.90, top-d*.13+Vector((0, 0, .22)), .040, '#9A7650', .14, .030)
    lash(mb, top, .085, (0, 0, 1), 6, .014, O78_CORD)
    chain(mb, [(0, 0, 1.98), (0, 0, 1.32)], .060)
    # paiolo
    turn(mb, [(0, .62, .5), (.16, .625, .6), (.27, .68, .8), (.335, .80, 1), (.325, .92, 1), (.285, 1.00, .95), (.305, 1.035, 1.1), (.320, 1.045, 1.1), (.300, 1.055, 1), (.268, 1.02, .7), (.275, .97, .5), (0, .97, .5)], '#4E4A4A', reg=PLASTER, n=32, sm=1)
    turn(mb, [(.272, .975, .8), (.18, .988, 1), (0, .985, 1)], '#C07A3E', reg=PLASTER, n=28)
    for _ in range(15):
        a, q = R.uniform(0, 6.28), .22*R.random()**.5
        soft(mb, (q*math.cos(a), q*math.sin(a), .972), (.055, .045, .035), R.choice(('#E4C08A', '#B8502E', '#D8A05A', '#8E9A4E')), 2.4, .2, 8, 6)
    tube(mb, [(-.305, 0, 1.03), (-.29, 0, 1.20), (-.14, 0, 1.31), (0, 0, 1.335), (.14, 0, 1.31), (.29, 0, 1.20), (.305, 0, 1.03)], .012, col=IRONC, n=8, reg=PLASTER)
    for i in range(12):
        a = .5236*i
        soft(mb, (.332*math.cos(a), .332*math.sin(a), .86), (.028, .028, .028), '#6A6866', 2, 0, 7, 5)
    # bricco d'acqua a una gamba del treppiede
    a = math.radians(215)
    p = Vector((math.cos(a), math.sin(a), 0))*.50
    tube(mb, [(p.x*1.02, p.y*1.02, 1.08), (p.x, p.y, 1.02), (p.x, p.y, .90)], .009, col=IRONC, n=7, reg=PLASTER)
    with put(mb, p.x, p.y, .56, 215):
        turn(mb, [(0, 0, .6), (.075, .005, .7), (.105, .06, 1), (.095, .13, 1), (.055, .175, .95), (.060, .19, 1.05), (0, .205, 1)], '#A8623E', reg=PLASTER, n=20, sm=1)
        tube(mb, [(.09, 0, .07), (.145, 0, .11), (.165, 0, .165)], .020, .011, '#A8623E', 9, PLASTER)
        tube(mb, [(-.06, 0, .17), (-.07, 0, .28), (0, 0, .34), (.07, 0, .28), (.06, 0, .17)], .007, col=IRONC, n=7, reg=PLASTER)
        soft(mb, (0, 0, .20), (.028, .028, .028), BRASS, 2, 0, 8, 6)
    return mb


def p_o78_bed(R, L=2.02, D=1.12, h=.40, seed=0):
    """Letto rialzato su ceppi e pali legati: stuoia, pelliccia grande che ricade, coperta rossa, rotolo per la testa, ceste sotto."""
    mb = MB()
    FA = (('#EDE4D2', '#FBF5E8', '#CDBB9C'), ('#A9805A', '#C49C72', '#7E5A40'), ('#D9C4A0', '#EEDDBE', '#AE9068'), ('#8A5C44', '#A8745A', '#6A4434'))
    for x in (-L/2+.12, 0, L/2-.12):
        for y in (-.14, -D+.10):
            with tint(mb, O78_WOOD):
                log(mb, R, (x, y, 0), (x+.01, y, h-.08), .095, .080, wob=.16)
    for y in (-.12, -D+.08):
        pole(mb, R, (-L/2-.08, y, h-.045), (L/2+.08, y, h-.035), .068, '#A07C54', .13)
    for i in range(5):
        x = lerp(-L/2+.10, L/2-.10, i/4)
        pole(mb, R, (x, -.05, h-.0), (x+.01, -D+.02, h), .042, '#8E6C48', .12)
    for x in (-L/2+.12, 0, L/2-.12):
        lash(mb, (x, -D+.08, h-.045), .082, (1, 0, .2), 4, .012, O78_CORD)
    soft(mb, (0, -D/2, h+.02), (L-.04, D-.08, .15), '#7A5640', 7, .05, 34, 10)
    base = h+.195

    def cover(x0, x1, y0, drop, sd, z=0., puff=.05):
        S = D-y0+.02

        def f(u, v):
            x = lerp(x1, x0, u)+.035*n3((v*3+sd, u, 2), 1.4)
            s = v*(S+drop*(1+.28*n3((u*4.2+sd, 3, 1), 1.3)))
            b = puff*max(.05, .5+n3((x*2.2+sd, s*2.4, 5), 1.1))*min(1, 6*min(u, 1-u)+.15)
            r = .09
            if s < S-r:
                return Vector((x, -y0-s, base+z+b))
            a = min(1, (s-S+r)/(r*1.57))*math.pi/2
            q = max(0, s-S+r-r*1.57)
            return Vector((x+.02*math.sin(u*19+sd)*min(1, q*6), -y0-(S-r)-math.sin(a)*(r+b*.4)-.012*math.sin(u*23+sd)*min(1, q*7), base+z+b-(1-math.cos(a))*r-q))
        return f
    # pelliccia grande
    c = FA[seed % 4]
    sd = seed*4.7
    e = 1 if seed % 2 else -1
    X = sorted((e*(L/2-.02), -e*.14))
    f = cover(X[0], X[1], .08, .24, sd, .012, .075)
    q = lambda u, v, c=c: o78_mix(c[2], c[0], .55+n3((u*4, v*5, sd), 1.2))
    o78_sheet(mb, f, 18, 22, q, (0, -4, 4))
    o78_fur(mb, R, f, 1250, c, (.065, .115), .0105)
    # coperta di lana rossa o blu, con fasce chiare
    g = cover(*sorted((-e*(L/2-.03), e*.05)), .10, .17, sd+9, .0, .045)
    B0 = O78_RED if seed % 3 != 1 else '#7E3A2C'

    def wool(u, v):
        s = v*1.32
        b = min(abs(s-q) for q in (.24, .62, 1.06))
        k = O78_BLUE if b < .022 else '#D9B47E' if b < .042 else B0
        return tuple(x*(.86+.24*n3((u*6, v*6, sd), 1.4)+.10*math.sin(u*70)) for x in hx(k))
    o78_sheet(mb, g, 18, 34, wool, (0, -4, 4))
    # rotolo per la testa e pelle piegata ai piedi
    x = -e*(L/2-.20)
    P = [(x+.02*math.sin(i*2), lerp(-.16, -D+.16, i/5), base+.115) for i in range(6)]
    tube(mb, P, .105, col='#E2D3B6', n=16, reg=PLASTER, k=4, wob=.10)
    rr = lambda u, v: (lambda a, y: Vector((x+.108*math.cos(a), y, base+.115+.108*math.sin(a))))(math.radians(lerp(200, -20, u)), lerp(-D+.17, -.17, v))
    o78_fur(mb, R, rr, 260, FA[(seed % 2)*2], (.05, .085), .010)
    for y in (-.36, -D+.36):
        o78_ring(mb, (x, y, base+.115), .113, .010, O78_CORD, 18, 'y')
    if seed % 2 == 0:
        with put(mb, -.52, -D*.52, .012, 14):
            merge(mb, p_split_basket(R, .20, .22))
    else:
        soft(mb, (.45, -D*.52, 0), (.52, .40, .24), '#8E6242', 5, .06, 20, 10)
        for q in (-.14, .14):
            tube(mb, [(.45+q, -D*.52-.205, .02), (.45+q, -D*.52-.20, .20), (.45+q, -D*.52, .248), (.45+q, -D*.52+.19, .20)], .010, col=O78_CORD, n=6, reg=PLASTER)
    return mb


def o78_fish(mb, R, x, y, z, L, c):
    """Pesce aperto e affumicato appeso per la coda: due filetti con i tagli, coda in alto."""
    w = L*.17

    def f(u, v):
        s = math.sin(math.pi*min(1, .10+.92*v)**.8)**.75
        return Vector((x+w*(2*u-1)*s, y-.018*math.cos(math.pi*(u-.5))*s-.010, z-L*.14-L*.86*v))
    col = lambda u, v: tuple(k*(1.08 if abs((v*11) % 1-.5) > .20 else .74) for k in o78_mix(c, '#E8B088', 1-abs(2*u-1)))
    o78_sheet(mb, f, 6, 14, col, (x, y-2, z))
    b = lambda u, v: f(u, v)+Vector((0, .014+.034*math.cos(math.pi*(u-.5)), 0))
    o78_sheet(mb, b, 4, 7, lambda u, v: o78_mix('#7E8E98', '#B8C2C4', abs(2*u-1)), (x, y+2, z))
    for s in (-1, 1):
        g = lambda u, v, s=s: Vector((x+s*(.004+w*.62*v), y-.006+.010*u, z-L*.14+(L*.15+.02*v)*v+L*.06*(u-.5)*(1-v*.4)))
        both_sheet(mb, g, 2, 4, .003)
    tube(mb, [(x, y, z-L*.12), (x+.006, y-.005, z-.02), (x, y, z+.05)], .006, col=O78_CORD, n=5, reg=PLASTER)


def p_o78_fishrack(R, w=1.55, H=1.62):
    """Rastrelliera del pesce: due capre di pali, tre traverse, filetti rossi e argento, cesto che raccoglie."""
    mb = MB()
    for s in (-1, 1):
        pole(mb, R, (s*(w/2+.06), -.62, 0), (s*(w/2-.02), -.24, H+.16), .034, '#9A7850', .14)
        pole(mb, R, (s*(w/2+.06), -.02, 0), (s*(w/2-.02), -.36, H+.16), .034, '#8A6A48', .14)
        lash(mb, (s*(w/2-.01), -.30, H+.02), .075, (0, .2, 1), 5, .012, O78_CORD)
        pole(mb, R, (s*(w/2+.02), -.52, .50), (s*(w/2+.02), -.10, .52), .026, '#9A7850', .12)
    for y, z in ((-.30, H), (-.46, H-.42)):
        pole(mb, R, (-w/2-.14, y, z), (w/2+.14, y, z+.02), .028, '#A5835A', .12)
    for i in range(9):
        o78_fish(mb, R, lerp(-w/2+.12, w/2-.12, i/8), -.30, H-.03, R.uniform(.50, .60), ('#C65A34', '#D67A4A', '#B84A30')[i % 3])
    for i in range(8):
        o78_fish(mb, R, lerp(-w/2+.16, w/2-.20, i/7), -.47, H-.45, R.uniform(.38, .48), ('#8FA6B0', '#C65A34', '#A8B6BA')[i % 3])
    return mb


def p_o78_melt(R):
    """Fonte di casa: blocchi di ghiaccio su una grata d'ossa, l'acqua gocciola nel mastello col mestolo."""
    mb = MB()
    turn(mb, [(0, 0, .5), (.34, 0, .6), (.38, .03, .9), (.40, .34, 1), (.415, .36, 1.05), (.385, .365, .9), (.365, .30, .6), (0, .30, .6)], '#8A6242', reg=W_PAINT[1], n=30)
    for z in (.07, .28):
        o78_ring(mb, (0, 0, z), .40, .013, O78_CORD, 34)
    with icy(mb):
        turn(mb, [(.368, .312, .9), (.2, .316, 1), (0, .314, 1)], '#5FA8C4', reg=PLASTER, n=30)
    for s in (-1, 1):
        for y in (-.36, .36):
            pole(mb, R, (s*.46, y*1.12, 0), (s*.40, y, .78), .034, '#9A7850', .14)
        o78_bone(mb, [(s*.40, -.50, .72), (s*.40, 0, .75), (s*.40, .50, .72)], [.042, .032, .042], .8, s*3, axis=(1, 0, 0), n=9, k=4)
    for i in range(6):
        y = lerp(-.32, .32, i/5)
        o78_bone(mb, [(-.48, y, .785), (0, y+.01, .775), (.48, y, .785)], [.030, .021, .030], .8, i*2.1, axis=(0, 1, 0), n=8, k=3)
    ice_block(mb, R, (-.14, .02, .80), (.38, .44, .30), 8)
    ice_block(mb, R, (.24, -.08, .80), (.28, .34, .24), -14)
    ice_block(mb, R, (-.08, .02, 1.10), (.30, .30, .20), 24)
    for x, y in ((-.2, .06), (.05, -.10), (.22, .10)):
        icicle(mb, R, (x, y, .77), R.uniform(.08, .13), .012)
        with icy(mb):
            soft(mb, (x, y, .56-.06*x), (.016, .016, .030), '#BDEAF2', 2, 0, 7, 6)
    return mb


def o78_ladle(m, Q):
    """Mestolo di corno."""
    turn(m, [(0, 0, .6), (.040, .010, .8), (.055, .040, 1), (.050, .042, 1), (.034, .014, .6), (0, .008, .5)], '#C09A62', reg=PLASTER, n=16)
    tube(m, [(.05, 0, .035), (.11, 0, .06), (.20, 0, .075), (.29, 0, .06)], .011, .007, '#A47C4C', 8, PLASTER)


def p_o78_lamp(R, s=1., stand=True):
    """Lampada a olio di pietra, a mezzaluna, col lucignolo di muschio lungo il bordo dritto; sgabello a tre piedi."""
    mb = MB()
    z = .34 if stand else 0
    if stand:
        turn(mb, [(0, .28, .6), (.20, .28, .7), (.215, .30, 1), (.21, .34, 1), (0, .342, .95)], '#94683F', reg=W_PAINT[1], n=24, wob=.04)
        for a in (90, 210, 330):
            q = math.radians(a)
            pole(mb, R, (.21*math.cos(q), .21*math.sin(q), 0), (.12*math.cos(q), .12*math.sin(q), .30), .028, '#7E5838', .1)
    P = [(-.21, -.055), (-.12, -.075), (0, -.08), (.12, -.075), (.21, -.055), (.225, 0), (.18, .085), (.09, .135), (0, .15), (-.09, .135), (-.18, .085), (-.225, 0)]
    n = len(P)
    V, K = [], []
    for k, dz, c in ((.62, 0, .6), (.92, .045, .85), (1., .085, 1.), (.90, .088, 1.05), (.74, .055, .7), (.001, .050, .7)):
        V += [Vector((x*k*s, y*k*s, z+dz*s)) for x, y in P]
        K += [c]*n
    with tint(mb, '#8C8A92'):
        mb.add(V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(5) for i in range(n)], [uv(PLASTER, .3+p.x, .4+p.y) for p in V], K)
    turn(mb, [(.10*s, .062*s, .9), (0, .064*s, 1)], '#C98E3A', (0, .035*s, z), PLASTER, 18)
    for i in range(9):
        x = lerp(-.15, .15, i/8)*s
        soft(mb, (x, -.055*s, z+.070*s), (.045*s, .03*s, .03*s), '#5E5A38', 2, .2, 7, 5)
        h = (.055+.030*math.sin(i*2.4)**2)*s
        for q, c in ((1, '#F07A1E'), (.62, '#FFD25A')):
            with glow(mb, c):
                lathe(mb, [(0, 0, 1), (.016*q*s, h*.25*q, 1), (.011*q*s, h*.6*q, 1), (0, h*q, 1)], PLASTER, (x, (-.055-.012*(1-q))*s, z+.092*s), n=7)
    return mb


def p_o78_banner(R, w=.36, h=.86, k=0):
    """Stendardo di lana blu a coda, con la pinna di coda applicata, asta d'osso e frange."""
    mb = MB()
    o78_bone(mb, [(-w/2-.08, -.03, 0), (0, -.03, .012), (w/2+.08, -.03, 0)], [.024, .015, .024], 1., k, axis=(0, 1, 0), n=8, k=4)
    tube(mb, [(-w/2, -.03, .02), (0, 0, .15), (w/2, -.03, .02)], .007, col=O78_CORD, n=6, reg=PLASTER, k=2)

    def f(u, v):
        x = w*(u-.5)
        return Vector((x, -.035-.022*math.sin(v*3+k)*v-.012*math.sin(u*12+k)*v, -v*(h-.17*(1-abs(2*u-1)))))

    def col(u, v):
        e = min(u, 1-u)
        c = O78_BLUE2 if .055 < e < .11 or .06 < v < .085 else O78_BLUE
        return tuple(x*(.86+.16*math.sin(u*12+k)+.12*n3((u*7, v*12, k), 1.3)) for x in hx(c))
    o78_sheet(mb, f, 19, 26, col, (0, -3, -.4))
    o78_sheet(mb, lambda u, v: f(u, v)+Vector((0, .010, 0)), 8, 10, lambda u, v: hx('#2C4A78'), (0, 3, -.4))
    Q = [(0, -.60), (.030, -.44), (.045, -.36), (.125, -.24), (.115, -.215), (.035, -.262), (0, -.235)]
    Q = Q+[(-x, z) for x, z in Q[-2:0:-1]]
    with tint(mb, '#E9DFC4'):
        mb.add([(0, f(.5, .40).y-.012, -.33)]+[(x*w/.36, f(.5+x/w, -z/h).y-.009, z) for x, z in Q], [(0, 1+(i+1) % len(Q), 1+i) for i in range(len(Q))][::1], [uv(PLASTER, .4, .4)]*(len(Q)+1), [1.]*(len(Q)+1), smooth=False)
        mb.add([(0, f(.5, .40).y-.012, -.33)]+[(x*w/.36, f(.5+x/w, -z/h).y-.009, z) for x, z in Q], [(0, 1+i, 1+(i+1) % len(Q)) for i in range(len(Q))][::1], [uv(PLASTER, .4, .4)]*(len(Q)+1), [1.]*(len(Q)+1), smooth=False)
    for i in range(11):
        u = (i+.5)/11
        p = f(u, 1)
        tube(mb, [p, p+Vector((.004, -.004, -.05)), p+Vector((0, 0, -.09))], .007, .004, '#D9C79E', 5, PLASTER, 2)
    return mb


def p_o78_valance(R, L=1.18, h=.42, k=0):
    """Pelliccia appesa a una corda fra due costole: chiude lo spiffero sopra i letti; orlo a zampe."""
    mb = MB()
    C3 = (('#EFE8DA', '#FFFBF0', '#CFC2A8'), ('#A9805A', '#C49C72', '#7E5A40'), ('#D8C6A6', '#EFE2C8', '#AE9470'))[k % 3]
    tube(mb, [(-L/2-.14, 0, .05), (-L/4, -.01, .0), (0, -.01, -.01), (L/4, -.01, .0), (L/2+.14, 0, .05)], .013, col=O78_CORD, n=7, reg=PLASTER)

    def f(u, v):
        d = h*(.72+.42*abs(math.sin(u*math.pi*2.5+k))**1.4+.18*n3((u*5+k, 1, 2), 1.4))
        return Vector((L*(.5-u)*-1, -.03-.05*math.sin(math.pi*min(1, v*1.3))-.02*math.sin(u*17+k)*v, .02-.04*math.sin(math.pi*u)-d*v))
    g = lambda u, v: f(1-u, v)
    q = lambda u, v: o78_mix(C3[2], C3[0], .5+n3((u*4, v*3, k), 1.2)+.3*v)
    o78_sheet(mb, f, 20, 7, q, (0, -3, 0))
    o78_sheet(mb, lambda u, v: f(u, v)+Vector((0, .028, 0)), 20, 4, lambda u, v: hx('#8E6A4C'), (0, 3, 0))
    n = (f(.51, .5)-f(.5, .5)).cross(f(.5, .51)-f(.5, .5))
    o78_fur(mb, R, f if n.y < 0 else g, 340, C3, (.06, .11), .0105, up=.014)
    for i in range(6):
        x = lerp(-L/2+.08, L/2-.08, i/5)
        o78_ring(mb, (x, -.015, .0), .024, .006, '#E2CFA4', 8, 'x')
    return mb


def p_o78_drum(R, r=.40, k=0):
    """Tamburo a cornice: cerchio piegato, pelle tesa e scaldata al fuoco, onda dipinta, manico d'osso."""
    mb = MB()
    with put(mb, 0, 0, r+.03, 0, 78):
        turn(mb, [(r-.02, -.045, .6), (r+.012, -.045, .8), (r+.020, 0, 1), (r+.012, .042, 1), (r-.012, .046, 1)], '#9A6A40', reg=W_PAINT[1], n=44)

        def f(u, v):
            a = 6.2832*u
            return Vector((r*v*math.cos(a), r*v*math.sin(a), .046-.010*(1-v)))

        def col(u, v):
            p = f(u, v)
            w = p.y+.045*math.sin(p.x*17+k)
            c = o78_mix('#EAD6AC', '#D0AE78', .4+n3((p.x*5+k, p.y*5, 1), 1.3))
            if v > .90:
                c = hx(O78_BLUE)
            elif min(abs(w+.02), abs(w+.10), abs(w+.18)) < .013:
                c = hx((O78_BLUE, O78_RED)[k % 2])
            elif abs(math.hypot(p.x-.08, p.y-.17)-.065) < .012:
                c = hx(O78_RED)
            return c
        sheet(mb, f, 60, 26, PLASTER, col, lambda u, v: (.4, .4), flip=(f(.51, .5)-f(.5, .5)).cross(f(.5, .51)-f(.5, .5)).z < 0)
        sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .012)), 24, 2, PLASTER, .8, lambda u, v: (.4, .4), flip=(f(.51, .5)-f(.5, .5)).cross(f(.5, .51)-f(.5, .5)).z > 0)
        for i in range(22):
            a = .2856*i
            rod(mb, (1.03*r*math.cos(a), 1.03*r*math.sin(a), .038), (1.035*r*math.cos(a+.14), 1.035*r*math.sin(a+.14), -.036), .005, '#E2CFA4', n=5)
    return mb


def o78_beater(m, Q):
    """Battente del tamburo, avvolto di pelliccia."""
    rod(m, (-.16, 0, .022), (.10, 0, .028), .011, '#B08A58', .009, 9, W_PAINT[1])
    soft(m, (.13, 0, 0), (.10, .065, .062), '#E6DAC2', 2, .18, 14, 10)
    lash(m, (.085, 0, .028), .018, (1, 0, 0), 3, .004, O78_RED)


def o78_knuckles(m, Q):
    """Gioco degli ossicini: tavoletta di pelle con tre cerchi, astragali tirati, due pedine rosse."""
    turn(m, [(.255, 0, .8), (.250, .006, 1), (0, .008, 1)], '#B98A62', reg=PLASTER, n=34, wob=.05)
    for r in (.075, .145, .215):
        tube(m, [(r*math.cos(.3927*i), r*math.sin(.3927*i), .009) for i in range(17)], .0035, col=O78_BLUE, n=4, reg=PLASTER, k=2, caps=False)
    for i in range(9):
        a, q = Q.uniform(0, 6.28), Q.uniform(.03, .22)
        with put(m, q*math.cos(a), q*math.sin(a), .010, Q.uniform(0, 360)):
            for s in (-1, 1):
                soft(m, (s*.013, 0, 0), (.022, .030, .022), '#EFE4C8', 2.2, .12, 7, 5)
            soft(m, (0, 0, .002), (.024, .018, .016), '#E0D0AA', 2.4, .05, 6, 4)
    for x, y in ((.10, -.06), (-.15, .08)):
        turn(m, [(.016, 0, .8), (.017, .012, 1), (0, .015, 1)], O78_RED, (x, y, .009), PLASTER, 12)


def o78_whale(m, Q):
    """Balenottera intagliata nell'osso, liscia dalle mani."""
    f = lambda u, v: (lambda a, r: Vector((-.13+.26*u, r*math.cos(a), .048+r*.95*math.sin(a)+.05*max(0, u-.7)**1.2)))(6.2832*v, .046*max(.03, math.sin(math.pi*min(1, .05+u*.95)**.62))**.75)
    n = (f(.51, .25)-f(.5, .25)).cross(f(.5, .26)-f(.5, .25))
    sheet(m, f, 26, 18, PLASTER, lambda u, v: o78_mix('#8FB0C4', '#EDE4D0', .5-1.4*math.sin(6.2832*v)), lambda u, v: (.4, .4), flip=n.z < 0)
    with tint(m, '#8FB0C4'):
        both_sheet(m, lambda u, v: Vector((.125+.05*v-.03*abs(2*u-1)*-1, .15*(u-.5)*(.2+.8*v), .072+.012*v)), 8, 4, .004)
        for s in (-1, 1):
            both_sheet(m, lambda u, v: Vector((-.04+.04*(u-.5)+.03*v, s*(.036+.05*v), .035-.02*v)), 3, 4, .003)


def p_o78_cradle(R, L=.86, top=1.32):
    """Culla di pelle appesa a due corde fra le costole: sponde d'osso curvo, pelliccia bianca, cordino per dondolarla da seduti."""
    mb = MB()
    a = lambda u: math.sin(math.pi*u)
    f = lambda u, v: Vector((L*(u-.5), .22*(.55+.45*a(u)**.5)*math.cos(math.pi*(1+v)), .20-.20*(.45+.55*a(u)**.5)*math.sin(math.pi*v)))
    with tint(mb, '#A5724C'):
        both_sheet(mb, f, 18, 12, .008)
    for v in (0, 1):
        o78_bone(mb, [f(0, v)+Vector((-.05, 0, .03)), f(.25, v), f(.5, v), f(.75, v), f(1, v)+Vector((.05, 0, .03))], [.026, .020, .020, .020, .026], .9, v*3, axis=(0, 1, 0), n=9, k=4)
    for i in range(12):
        for v in (0, 1):
            o78_ring(mb, f((i+.7)/12.4, v), .028, .005, '#E2CFA4', 8, 'x')
    soft(mb, (0, 0, .06), (L*.82, .32, .13), '#EFE8DA', 3, .10, 22, 10)
    g = lambda u, v: Vector((L*.40*(1-2*u)*(1-.3*abs(2*v-1)), .19*(1-2*v), .192-.07*(2*v-1)**2-.05*(2*u-1)**2))
    n = (g(.51, .5)-g(.5, .5)).cross(g(.5, .51)-g(.5, .5))
    h = g if n.z > 0 else (lambda u, v: g(1-u, v))
    o78_fur(mb, R, h, 330, ('#EFE8DA', '#FFFBF0', '#CFC2A8'), (.05, .08), .010)
    soft(mb, (-L*.27, 0, .16), (.20, .24, .08), '#C8564A', 3, .06, 16, 8)
    for s in (-1, 1):
        for y in (0, 1):
            p = f(.5+s*.46, y)
            tube(mb, [p, p.lerp(Vector((s*L*.52, 0, top)), .5)+Vector((0, 0, .01)), Vector((s*L*.52, 0, top))], .010, col=O78_CORD, n=6, reg=PLASTER, k=3)
        lash(mb, (s*L*.52, 0, top+.03), .046, (1, 0, 0), 4, .011, O78_CORD)
    pole(mb, R, (-L*.52-.34, 0, top+.03), (L*.52+.34, 0, top+.03), .034, '#A07C54', .12)
    for i, c in enumerate((O78_RED, '#EFE4C8', O78_BLUE, '#EFE4C8', '#D8A040')):                       # sonaglio di dischi d'osso
        x = -.16+.08*i
        rod(mb, (x, 0, top), (x, 0, top-.16-.05*(i % 2)), .003, ROPE, n=4)
        soft(mb, (x, 0, top-.21-.05*(i % 2)), (.045, .020, .050), c, 2, .05, 10, 7)
    return mb


def p_o78_sewing(R, w=1.20, H=1.50):
    """Telaio con la pelle tesa da cucire: cornice di pali, tiranti, toppa blu a mezzo lavoro con l'ago d'osso."""
    mb = MB()
    with put(mb, 0, -.10, 0, 0, -9):
        for s in (-1, 1):
            pole(mb, R, (s*w/2, 0, 0), (s*(w/2-.02), 0, H+.14), .036, '#9A7850', .13)
        for z in (.26, H):
            pole(mb, R, (-w/2-.13, -.035, z), (w/2+.13, -.035, z+.01), .034, '#A5835A', .13)
            for s in (-1, 1):
                lash(mb, (s*w/2, -.02, z), .060, (1, 0, .4), 4, .011, O78_CORD)
        n = 40
        rr = lambda a: 1+.11*math.cos(4*a+.2)+.05*math.sin(6*a)+.03*math.sin(11*a)
        c = Vector((0, -.05, (H+.26)/2))
        f = lambda u, v: (lambda a: c+Vector((.43*v*rr(a)*math.cos(a), .02*(1-v), .49*v*rr(a)*math.sin(a))))(6.2832*u)
        col = lambda u, v: tuple(k*(.72+.28*min(1, (1-v)*9)) for k in o78_mix('#D9B486', '#A5724C', .25+n3((math.cos(6.28*u)*v*3, math.sin(6.28*u)*v*3, 3), 1.2)))
        o78_sheet(mb, f, 60, 12, col, (0, -4, 1))
        o78_sheet(mb, lambda u, v: f(u, v)+Vector((0, .016, 0)), 40, 5, lambda u, v: hx('#C9B090'), (0, 4, 1))
        for i in range(20):
            a = 6.2832*(i+.5)/20
            p = c+Vector((.43*rr(a)*math.cos(a), 0, .49*rr(a)*math.sin(a)))
            k = min((w/2-.03)/max(.001, abs(math.cos(a))), (H-.26)/2/max(.001, abs(math.sin(a))))
            rod(mb, p, c+Vector((k*math.cos(a), .01, k*math.sin(a))), .005, '#E2CFA4', n=5)
        B = [(-.17, .05), (-.05, .16), (.12, .13), (.19, -.02), (.08, -.17), (-.12, -.14)]               # toppa blu
        with tint(mb, O78_BLUE):
            mb.add([(x, -.062, c.z+z) for x, z in B][::-1], [tuple(range(6))], [uv(PLASTER, .4+x, .4+z) for x, z in B], [1.]*6, smooth=False)
        for (x0, z0), (x1, z1) in list(zip(B, B[1:]+B[:1]))[:4]:
            for q in (.15, .4, .65, .9):
                x, z = lerp(x0, x1, q), lerp(z0, z1, q)
                rod(mb, (x*.88, -.066, c.z+z*.88), (x*1.14, -.062, c.z+z*1.14), .004, '#F0E2BE', n=5)
        tube(mb, [(-.12, -.066, c.z-.14), (-.20, -.10, c.z-.20), (-.13, -.12, c.z-.30), (-.08, -.10, c.z-.26)], .003, col='#F0E2BE', n=5, reg=PLASTER)
        rod(mb, (-.08, -.10, c.z-.26), (.0, -.09, c.z-.20), .005, '#FFF6DC', .001, 6)
    for s in (-1, 1):
        pole(mb, R, (s*w/2*.94, .12, 0), (s*w/2*.92, .07, 1.08), .028, '#8A6A48', .12)
    return mb


def p_o78_rug(R, w=1.1, L=2.0, k=0):
    """Tappeto tessuto rosso e blu, fasce a denti e frange corte."""
    mb = MB()
    A, B, C3 = ((O78_RED, '#3E5E8C', '#D9B47E'), ('#3E5E8C', O78_RED, '#E0C594'), ('#8E3E2E', '#C08848', '#4A6A94'))[k % 3]

    def col(u, v):
        s = v*L
        d = abs(((u*w/.23) % 1)-.5)*2
        b = (s % .50)/.50
        c = B if b < .28 else C3 if b < .36 or .92 < b else A if abs(b-.64) > .10+.13*d else C3 if abs(b-.64) > .05+.13*d else B
        if min(u, 1-u) < .06:
            c = B
        return tuple(x*(.86+.16*(int(s/.02) % 2)+.20*n3((u*3, v*5, k), 1.3)) for x in hx(c))
    f = lambda u, v: Vector((w*(u-.5)*(1+.02*math.sin(v*9+k)), L*(v-.5), .004+.010*min(1, 14*min(u, 1-u, v, 1-v))+.006*max(0, n3((u*3, v*4, k), 1.3))))
    sheet(mb, f, 26, 52, PLASTER, col, lambda u, v: (.2+.3*u, .1+.8*v), smooth=False)
    for s in (0, 1):
        for i in range(22):
            p = f((i+.5)/22, s)
            tube(mb, [p, p+Vector((.004, (2*s-1)*.035, .002)), p+Vector((R.uniform(-.012, .012), (2*s-1)*.075, -.002))], .006, .004, '#E2CFA4', 4, PLASTER, 1)
    return mb


def p_o78_story(R, w=2.5, h=1.30):
    """Grande pelle blu del fondo: la balena, la luna e le onde, ritagliate in pelle chiara e cucite. Nessuna scritta."""
    mb = MB()
    pole(mb, R, (-w/2-.16, -.04, h/2+.05), (w/2+.16, -.04, h/2+.07), .034, '#A07C54', .12)
    f = lambda u, v: Vector((w*(u-.5)*(1+.03*n3((v*4, 2, 1), 1.3)), -.055-.018*math.sin(u*13)*v, h/2-h*v*(1+.06*math.sin(u*21)+.05*math.sin(u*8+1))))
    o78_sheet(mb, f, 60, 24, lambda u, v: tuple(k*(.80+.20*min(1, 12*min(u, 1-u, v, 1-v))) for k in o78_mix('#33578E', '#4C7CB4', .5+1.1*n3((u*4, v*2.4, 3), 1.2))), (0, -3, 0))
    y = lambda x, z: f(max(0, min(1, x/w+.5)), max(0, min(1, .5-z/h))).y

    def patch(P, c, d=.010, sew=True):
        m = Vector((sum(p[0] for p in P)/len(P), 0, sum(p[1] for p in P)/len(P)))
        ar = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1]))
        P = P if ar > 0 else P[::-1]
        with tint(mb, c):
            mb.add([(p[0], y(*p)-d, p[1]) for p in P], [tuple(range(len(P)))], [uv(PLASTER, .4+.1*p[0], .4+.1*p[1]) for p in P], [1.]*len(P), smooth=False)
        if sew:
            Q = P+P[:1]
            tube(mb, [(p[0], y(*p)-d-.002, p[1]) for p in Q], .0055, col='#F6E8C4', n=5, reg=PLASTER, k=1)
    W = []                                                                                            # balena: dorso, coda, ventre
    for i in range(23):
        t = i/22
        W.append((-.78+1.36*t, .02+.23*math.sin(math.pi*min(1, t*1.02))**.7*(1-.35*t)+.10*max(0, t-.7)/.3))
    W += [(.70, .24), (.86, .37), (.80, .20), (.92, .10), (.72, .13), (.60, .06)]
    for i in range(16):
        t = 1-i/15
        W.append((-.74+1.30*t, .02-.20*math.sin(math.pi*t**.7)*(1-.35*t)+.05*t*t))
    patch(W, '#E9DCBE')
    patch([(-.70+.95*t, -.04-.115*math.sin(math.pi*t**.7)*(1-.3*t)) for t in (i/12 for i in range(13))]+[(-.70+.95*t, -.05-.02*math.sin(math.pi*t)) for t in (1-i/8 for i in range(1, 8))], '#B8CEDA', .016)
    patch([(-.18, -.10), (-.02, -.12), (.10, -.36), (-.04, -.30)], '#D2C09A', .018)
    patch([(-.55+.022*math.cos(a), .075+.022*math.sin(a)) for a in (.6283*i for i in range(10))], '#4A3226', .016, False)
    patch([(-.92+.125*math.cos(a), .36+.125*math.sin(a)) for a in (.349*i for i in range(18))], '#E8B45A')
    for k in range(3):                                                                                # onde
        z = -.36-.085*k
        tube(mb, [(x, y(x, z)-.012, z+.026*math.sin(x*11+k*1.7)) for x in (lerp(-w/2+.10, w/2-.10, i/50) for i in range(51))], .010, col=('#B8CEDA', '#E9DCBE', '#8FB6D2')[k], n=6, reg=PLASTER, k=1)
    for x, z in ((-.40, .46), (.05, .40), (.38, .50), (1.02, .44), (.70, .52), (-.64, .52), (1.06, .22)):
        patch([(x+(.030 if i % 2 else .012)*math.cos(.7854*i), z+(.030 if i % 2 else .012)*math.sin(.7854*i)) for i in range(8)], '#FBF0D2', .010, False)
    for i in range(9):
        x = lerp(-w/2+.05, w/2-.05, i/8)
        o78_ring(mb, (x, -.045, h/2+.035), .044, .007, '#E2CFA4', 10, 'x')
    return mb


def p_o78_gutpane(R, w=1.24, h=.56):
    """Finestrella di budello cucito a strisce, tesa in una cornice d'osso: di giorno passa l'azzurro della neve."""
    mb = MB()
    o = getattr(mb, 'sky', False)
    mb.sky = True

    def f(u, v):
        x = w/2*(2*u-1)
        return Vector((x, -.03, h*v*math.sqrt(max(0, 1-(2*u-1)**2*.98))**.8))

    def col(u, v):
        s = abs((u*7) % 1-.5)
        c = o78_mix('#6FB4E4', '#D6F0FA', .45+.5*v+.5*n3((u*6, v*5, 1), 1.2))
        return tuple(k*(.58 if s > .455 else 1-.10*s) for k in c)
    try:
        with glow(mb, '#FFFFFF'):
            mb.t = None
            o78_sheet(mb, f, 56, 8, col, (0, -3, 0), us=lambda u, v: (.4, .4), smooth=False)
    finally:
        mb.sky = o
    A = [(w/2*1.04*math.cos(math.pi*i/10), -.05, h*1.04*math.sin(math.pi*i/10)**.85) for i in range(11)]
    o78_bone(mb, A, [.050]+[.036]*9+[.050], .9, 4, n=10, k=3)
    o78_bone(mb, [(-w/2-.10, -.055, -.01), (0, -.06, -.03), (w/2+.10, -.055, -.01)], [.050, .036, .050], .9, 8, axis=(0, 1, 0), n=10, k=5)
    for i in range(1, 7):
        u = i/7
        p, q = f(u, 0), f(u, 1)
        tube(mb, [p+Vector((0, -.008, 0)), (p+q)/2+Vector((.006, -.008, 0)), q+Vector((0, -.008, 0))], .005, col='#C9B48A', n=5, reg=PLASTER, k=2)
    return mb


def o78_curtain(mb, sg, w=.62, h=2.18):
    """Tenda di pelle della bussola, raccolta di lato con una corda."""
    def f(u, v):
        k = 1-.55*math.sin(math.pi*min(1, v*1.12)**1.3)*u
        x = w*u*k
        return Vector((sg*x, -.05-.045*math.sin(u*21)*(.3+v*.7)-.03*v, h*(1-v)+.03*math.sin(u*9)*v))
    col = lambda u, v: tuple(k*(.78+.22*math.sin(u*21+1.2)) for k in o78_mix('#7E5036', '#A5724C', .4+n3((u*4, v*4, sg), 1.2)))
    o78_sheet(mb, f, 36, 24, col, (0, -4, 1))
    o78_sheet(mb, lambda u, v: f(u, v)+Vector((0, .014, 0)), 12, 6, lambda u, v: hx('#6A4632'), (0, 4, 1))
    for i in range(4):
        pass
    tube(mb, [(sg*-.05, -.02, 1.02), (sg*.14, -.15, .97), (sg*w*.52, -.13, .99), (sg*w*.55, -.02, 1.03)], .014, col=O78_CORD, n=7, reg=PLASTER)


def p_o78_pokes(R):
    """Otri di pelle col grasso e le bacche, appesi e a terra, col collo legato e il tappo d'osso."""
    mb = MB()
    for x, y, z, s, c in ((-.30, -.30, 0, 1.15, '#7E5A44'), (.18, -.34, 0, 1.0, '#A07A58'), (-.02, -.66, 0, .82, '#8E4E3A')):
        with put(mb, x, y, z, R.uniform(-30, 30), 0, 0, s):
            turn(mb, [(0, 0, .5), (.16, .005, .65), (.215, .09, .95), (.205, .20, 1), (.150, .31, 1), (.070, .38, .9), (.045, .41, .85), (.065, .45, 1), (.050, .47, 1), (0, .47, .8)], c, reg=PLASTER, n=24, sm=1, wob=.09)
            lash(mb, (0, 0, .41), .052, (0, 0, 1), 3, .010, O78_CORD)
            for a in (0, 180):                                                                        # zampe legate dell'otre
                q = math.radians(a+20)
                tube(mb, [(.17*math.cos(q), .17*math.sin(q), .25), (.24*math.cos(q), .24*math.sin(q), .24), (.27*math.cos(q), .27*math.sin(q), .19)], .034, .018, c, 9, PLASTER)
            turn(mb, [(.024, .46, .8), (.022, .52, 1), (0, .528, 1)], '#EFE4C8', reg=PLASTER, n=10)
    return mb


def p_o78_stump(R, col):
    """Ceppo da sedile con la pelliccia legata sopra."""
    mb = MB()
    with tint(mb, '#8A6444'):
        log(mb, R, (0, 0, 0), (0, 0, .36), .185, .175, wob=.10)
    r = .235

    def f(u, v):
        a = 6.2832*u
        q = r*(1+.05*math.sin(3*a+1))
        s = v*1.55
        if s < .85:
            return Vector((q*s*math.cos(a), q*s*math.sin(a), .435-.035*s*s))
        k = s-.85
        e = q*(.85+.16*math.sin(min(1, k*3)*1.57))
        return Vector((e*math.cos(a), e*math.sin(a), .41-.02*k-r*1.05*k*(1+.30*math.sin(5*a+2)+.15*math.sin(9*a))))
    A, B = tuple_hex(col, 1.2), tuple_hex(col, .74)
    o78_sheet(mb, f, 30, 9, lambda u, v: o78_mix(B, col, .4+n3((math.cos(6.28*u)*v*3, math.sin(6.28*u)*v*3, 1), 1.2)+.5*(1-v)), (0, 0, 5))
    n = (f(.01, .3)-f(0, .3)).cross(f(0, .31)-f(0, .3)).z > 0
    o78_fur(mb, R, f if n else (lambda u, v: f(1-u, v)), 400, (col, A, B), (.05, .085), .0105, vs=(.03, 1))
    o78_ring(mb, (0, 0, .315), .222, .010, O78_CORD, 22)
    return mb


def p_o78_parkas(R):
    """Tre giacche di pelle appese a un'asta: cappuccio e orli di pelliccia chiara, una e' da bambino."""
    mb = MB()
    pole(mb, R, (-.66, -.06, .10), (.66, -.06, .11), .030, '#A07C54', .12)
    for x, s, c, k in ((-.40, 1., '#8E5A3E', 0), (.08, .94, O78_BLUE, 1), (.48, .60, '#A2402E', 2)):
        with put(mb, x, -.08, 0, 0, 0, 0, s):
            def f(u, v):
                a = 6.2832*u
                w = .075+.165*min(1, v*3.2)**.7+.05*v
                d = .045+.055*min(1, v*2.5)
                return Vector((w*math.cos(a), -.07+d*math.sin(a)*(1+.10*math.sin(a*5+k)*v), .02-.86*v+.02*math.sin(a*4)*v))
            o78_sheet(mb, f, 28, 14, lambda u, v: tuple(q*(.80+.2*math.sin(u*40+v*3)*v+.10*n3((u*6, v*5, k), 1.2)) for q in hx(c if not .70 < v < .77 else '#E2CFA4')), (-9, 0, -.4), us=lambda u, v: (.3+.2*tri_wave(u*2), .2+.5*v))
            for e in (-1, 1):
                tube(mb, [(e*.15, -.07, -.12), (e*.27, -.08, -.30), (e*.30, -.10, -.55)], .070, .058, c, 9, PLASTER, 3, .06)
                soft(mb, (e*.30, -.10, -.64), (.17, .17, .11), '#EFE8DA', 2.2, .30, 14, 9)
            tube(mb, [(.29*math.cos(.4488*i), -.07+.115*math.sin(.4488*i), -.84) for i in range(15)], .048, col='#EFE8DA', n=9, reg=PLASTER, k=2, wob=.35)
            soft(mb, (0, -.06, -.10), (.27, .20, .24), c, 2.3, .06, 16, 10)
            tube(mb, [(.115*math.cos(.5236*i), -.165-.01*math.sin(.5236*i), .02+.10*math.sin(.5236*i)) for i in range(13)], .034, col='#EFE8DA', n=8, reg=PLASTER, k=2, wob=.35)
            with put(mb, 0, -.150, .02, 0, 90):
                turn(mb, [(.10, 0, .5), (0, .004, .35)], '#5A3E30', reg=PLASTER, n=16)
            tube(mb, [(0, -.05, .10), (0, -.02, .16), (0, .02, .13)], .010, col=O78_CORD, n=6, reg=PLASTER)
    return mb


def o78_berries(m, Q):
    """Cestino di bacche gelate."""
    merge(m, p_basket(Q, .15, .13))
    for _ in range(60):
        a, q = Q.uniform(0, 6.283), Q.random()**.5
        soft(m, (.125*q*math.cos(a), .125*q*math.sin(a), .10+.035*(1-q*q)), (.040,)*3, Q.choice(('#C8302E', '#A8242E', '#D9483A', '#6E3E7E')), 2, .04, 7, 5)


def o78_ulu(m, Q):
    """Coltello a mezzaluna col manico d'osso."""
    with tint(m, STEEL):
        both_sheet(m, lambda u, v: Vector((.085*math.cos(math.pi*u)*(.25+.75*v), -.02-.075*math.sin(math.pi*u)**.6*v, .012)), 14, 4, .0025)
    o78_bone(m, [(-.055, .012, .014), (0, .018, .016), (.055, .012, .014)], [.017, .013, .017], .9, 2, axis=(0, 0, 1), n=8, k=3)


def o78_sinew(m, Q):
    """Rocchetto d'osso con il tendine da cucito."""
    turn(m, [(0, 0, .6), (.030, 0, .8), (.030, .010, 1), (.012, .014, .8), (.026, .020, 1), (.028, .035, .9), (.026, .050, 1), (.012, .056, .8), (.030, .060, 1), (.030, .070, 1), (0, .072, 1)], '#EAD9B0', reg=PLASTER, n=16)


def floe_bone_hall(R):
    """Casa lunga di Floe: quattro letti di pellicce attorno al fuoco; di sera si e' giocato agli ossicini e la culla ancora dondola."""
    rm = Room('floe_bone_hall')
    b = rm.g['Base']
    ys = [lerp(-O78_Y, O78_Y, i/14) for i in range(15)]
    B = [(O78_HW*o78_sx(y), y) for y in ys]+[(-O78_HW*o78_sx(y), y) for y in ys[::-1]]
    with tint(b, '#5A4436'):
        pass
    fl_planks(b, R, [(x*1.045, y*1.02) for x, y in B], .22, ('#8E735A', '#846A54', '#9A7E62', '#766050', '#8A6E54'), 'x', 0., (1.6, 3.0))
    rim(rm, R, B, None, '#8A8C92', .24)
    poly_box(rm, B, 4.2)
    o78_skins(rm, R)
    o78_ribs(rm, R)
    o78_sky(rm)
    # ingresso: anta blu, arco di due costole piccole, tende di pelle, budello alla luce
    wf, wb = rm.g['WallFront'], rm.g['WallBack']
    with put(wf, 0, -O78_Y+.07, 0, 180):
        door_in(wf, R, 0, 1.08, 2.02, '#3E659E', False, None)
        for s in (-1, 1):
            o78_bone(wf, [(s*.74, -.12, -.03), (s*.80, -.13, .55), (s*.78, -.13, 1.25), (s*.60, -.12, 1.88), (s*.30, -.11, 2.16), (s*.02, -.10, 2.24)], [.115, .092, .086, .082, .074, .078], .85, s*5, n=12, k=4, foot=True)
            with put(wf, s*.80, -.17, 0):
                o78_curtain(wf, s)
            lash(wf, (s*.79, -.13, .95), .105, (0, 0, 1), 4, .013, O78_CORD)
        lash(wf, (0, -.105, 2.23), .098, (1, 0, 0), 5, .013, O78_CORD)
        frost(wf, R, (-.54, .03), (.54, .03), 12, .09, -.17)
    rm.put(p_o78_gutpane(R), 0, -O78_Y+.11, 180, 2.66, 'WallFront', False)
    WINDOWS.append((Matrix.Translation((0, -O78_Y+.12, 2.66)) @ Matrix.Rotation(math.pi, 4, 'Z'), 1.1, .5))
    rm.exits += [dict(to='outside', at=[0, 0, O78_Y-.30])]
    rm.info = dict(size=[2*O78_HW, 2*O78_Y, O78_H], spawn=[0, .05, 4.25], cam='front', sky=1.7)
    X = lambda y, z=.6: o78_p(o78_t(z, y), y).x
    # centro: focolare
    rm.put(p_o78_hearth(R), 0, 0, 0, solid=False)
    for a in (0, 45, 90, 135):
        rm.col.append((Matrix.Rotation(math.radians(a), 4, 'Z'), [-.82, -.34, 0], [.82, .34, 1.2]))
    m = p_o78_lamp(R, 1.0)
    rm.put(m, .78, -1.18, 28, solid=.8)
    rm.put(p_o78_stump(R, '#D8C6A6'), -.80, -1.22, 20, solid=.8)
    rm.put(p_o78_stump(R, '#A8876A'), -.62, 1.30, 50, solid=.8)
    # letti: due per lato
    BEDS = ((-1, .10, 1), (-1, 2.36, 0), (1, -1.62, 2), (1, .66, 3))
    for s, y, k in BEDS:
        rm.put(p_o78_bed(R, 2.02, 1.10, .40, k), s*(X(y)-.30), y, 90 if s < 0 else -90)
    # pelliccia appesa fra le costole sopra i letti
    for i in range(7):
        y = (O78_RIBS[i]+O78_RIBS[i+1])/2
        for s in (-1, 1):
            z = 1.62+.05*math.sin(i*2.1+s)
            dx = (X(O78_RIBS[i+1], z)-X(O78_RIBS[i], z))/1.434
            a = math.degrees(math.atan(dx))
            rm.put(p_o78_valance(R, 1.10, .40, (i*2+(s > 0)) % 3), s*(X(y, z)-.10), y, (90-a) if s < 0 else (-90+a), z, 'WallLeft' if s < 0 else 'WallRight', False)
    # stendardi e lanterne alle costole
    for s, i, k in ((-1, 2, 0), (1, 2, 1), (-1, 4, 2), (1, 4, 3), (-1, 6, 4), (1, 6, 5)):
        y = O78_RIBS[i]
        z = 2.62*o78_sz(y)
        rm.put(p_o78_banner(R, .36, .82, k), s*(X(y, z)-.30), y, 90 if s < 0 else -90, z, 'WallLeft' if s < 0 else 'WallRight', False)
    for s, i in ((-1, 1), (1, 1), (-1, 3), (1, 3), (-1, 5), (1, 5)):
        y = O78_RIBS[i]
        z = 1.62
        m = MB()
        tube(m, [(0, .20, .74), (0, .05, .80), (0, 0, .72), (0, 0, .41)], .010, col=O78_CORD, n=7, reg=PLASTER)
        merge(m, p_o78_lantern(R))
        x = s*(X(y, z+.75)-.40)
        rm.put(m, x, y, 90 if s < 0 else -90, z, 'WallLeft' if s < 0 else 'WallRight', False)
        rm.light('omni', (x-s*.42, y, z-.10), '#FFB45E', .75, 3.4, True)
    # lato porta, a sinistra: pesce che finisce di affumicare; a destra: acqua e provviste
    y = -2.42
    rm.put(p_o78_fishrack(R), -(X(y)-.34), -2.62, 90)
    m = MB()
    merge(m, p_basket(R, .24, .26), -.42, -.20)
    merge(m, p_split_basket(R, .22, .26), .10, -.16)
    rm.put(m, -(X(-3.9)-.32), -3.98, 90, solid=.9)
    rm.put(p_o78_melt(R), 2.62, -3.38, -90, solid=.95)
    rm.put(p_o78_pokes(R), 2.72, -4.22, -90, solid=.9)
    # testata d'ingresso: pellicce da fuori e stivali
    rm.put(p_o78_parkas(R), -1.98, -O78_Y+.20, 180, 1.92, 'WallFront', False)
    rm.put(p_snowshoes(R), 1.95, -O78_Y+.24, 180, 1.42, 'WallFront', False)
    m = MB()
    prop(m, 'boots', 'o78_stivali', lambda q, Q: (boots(q, Q, -.12, 0, 0, '#8E6242', 6), boots(q, Q, .22, .02, 0, '#6E4A38', -9)), 0, 0, 0, 0)
    rm.put(m, -1.86, -4.72, 176, solid=False)
    # fondo: la pelle della balena, tamburi, gioco degli ossicini
    rm.put(p_o78_story(R, 2.35, 1.22), 0, O78_Y-.16, 0, 1.52, 'WallBack', False)
    m = MB()
    for i in range(6):
        with put(m, 0, 0, 0):
            pole(m, R, (-1.55+.02*i, -.18-.24*i, .10), (1.55-.04*i, -.18-.24*i, .10), .10, O78_WOOD, .10)
    rm.put(m, 0, O78_Y-.05, 0, solid=False)
    f = lambda u, v: Vector((1.52*(1-2*u)*(1-.05*v), -.06-1.48*v, .215+.020*n3((u*6, v*4, 1), 1.2)-.17*max(0, v-.93)/.07))
    m = MB()
    o78_sheet(m, f, 40, 24, lambda u, v: o78_mix('#A9805A', '#D8B88E', .4+n3((u*5, v*4, 2), 1.2)), (0, -3, 4))
    o78_fur(m, R, f, 1600, ('#B98A62', '#D8B88E', '#8E6242'), (.07, .12), .0115)
    rm.put(m, 0, O78_Y-.05, 0, solid=False)
    rm.box((-1.55, O78_Y-1.52, 0), (1.55, O78_Y, .20))
    m = p_o78_drum(R, .40, 0)
    rm.put(m, -1.12, O78_Y-.46, 24, .20, solid=False)
    m = p_o78_drum(R, .29, 1)
    rm.put(m, -.56, O78_Y-.36, 4, .20, solid=False)
    rm.put(p_floor_drum(R, .24, .38, O78_BLUE, '#9A6A46'), 1.16, O78_Y-.50, 0, .20, solid=False)
    m = MB()
    for x, y, c, a in ((-.48, -.95, '#7E3A2C', 20), (.70, -1.02, O78_BLUE, -25)):
        with put(m, x, y, .225, a):
            soft(m, (0, 0, 0), (.46, .42, .13), c, 3.2, .06, 22, 10)
    prop(m, 'toy', 'o78_ossicini', o78_knuckles, .10, -.98, .235, 0)
    prop(m, 'bowl', 'o78_ciotola_a', lambda q, Q: bowl(q, 0, 0, 0, .070, '#8A5C3A', '#A8642E'), .14, -.60, .235)
    prop(m, 'bowl', 'o78_ciotola_b', lambda q, Q: bowl(q, 0, 0, 0, .062, '#B08A5C', '#A8642E'), -.12, -1.30, .235)
    prop(m, 'instrument', 'o78_battente', o78_beater, -.62, -.66, .235, 35)
    rm.put(m, 0, O78_Y-.05, 0, solid=False)
    # fondo a destra: culla appesa e sgabello di chi la dondola cucendo; a sinistra il telaio
    y = 2.86
    x = X(y, 1.9)-.62
    rm.put(p_o78_cradle(R, .86, 1.24), x, y, 90, .72, 'WallRight', False)
    rm.col.append((Matrix.Translation((x, y, 0)), [-.28, -.55, .0], [.60, .55, 1.4]))
    rm.put(p_o78_stump(R, '#C49C72'), x-.62, y+.62, 10, solid=.8)
    m = MB()
    tube(m, [(x-.22, y, .92), (x-.38, y+.30, .62), (x-.50, y+.56, .52)], .007, col=O78_RED, n=6, reg=PLASTER)
    rm.put(m, 0, 0, solid=False)
    rm.put(p_o78_sewing(R), -(X(3.95)-.42), 3.98, 118, solid=.9)
    m = MB()
    merge(m, p_o78_lamp(R, .85))
    prop(m, 'spool', 'o78_tendine', o78_sinew, .15, .11, .343)
    rm.put(m, -1.32, 3.42, 200, solid=.8)
    # tappeti e pelli
    for w, L, x, y, a, k in ((1.15, 2.2, 0, -2.75, 2, 0), (1.0, 1.7, .05, 2.45, -3, 1)):
        rm.put(p_o78_rug(R, w, L, k), x, y, a, .002, solid=False)
    rm.put(p_fur_hide(R, .72, ('#E6DAC2', '#C6B08C', '#F6EEDC', '#D8C6A6'), 1000), -1.55, -.10, 82, .003, solid=False)
    rm.put(p_fur_hide(R, .66, n=1000), 1.55, 1.95, -66, .003, solid=False)
    # cose lasciate in giro
    m = MB()
    prop(m, 'scoop', 'o78_mestolo', o78_ladle, 2.30, -3.55, .372, 200)
    prop(m, 'toy', 'o78_balenottera', o78_whale, 2.30, .95, .66, 60)
    prop(m, 'knife', 'o78_ulu', o78_ulu, .90, -1.06, .345, 40)
    prop(m, 'basket', 'o78_bacche', o78_berries, .72, 1.18, 0)
    prop(m, 'folded', 'o78_pelle_piegata', lambda q, Q: [soft(q, (0, 0, .035*i), (.36-.02*i, .28, .045), c, 6, .05, 18, 8) for i, c in enumerate(('#A5724C', '#E6DAC2', '#7C4E3A'))], -2.42, .76, .66, 80)
    prop(m, 'bowl', 'o78_scodella_fuoco', lambda q, Q: bowl(q, 0, 0, 0, .080, '#6E5038', '#C07A3E'), -1.10, -.92, 0)
    rm.put(m, 0, 0, solid=False)
    rm.cool = True
    rm.within = 2.4
    rm.light('omni', (0, -.05, .62), '#FF8A3A', 2.5, 6.0, True)
    rm.light('omni', (0, 0, 1.75), '#FFA850', 1.3, 6.5, True)
    rm.light('omni', (.72, -1.55, .80), '#FFB45E', .7, 2.2, True)
    rm.light('omni', (-1.05, 3.20, .95), '#FFB45E', .6, 3.0, True)
    rm.light('omni', (.2, 4.0, 1.7), '#FFB45E', 1.0, 3.4)
    rm.light('omni', (0, -4.55, 2.35), '#7FBCF4', 1.7, 3.4)
    rm.light('omni', (0, .1, 3.45), '#6FB4E8', 1.0, 2.8)
    return rm


ROOMS.update(floe_bone_hall=floe_bone_hall)
THEME_OF.update(floe_bone_hall='d42_inn')
FEW.update(floe_bone_hall=12)
