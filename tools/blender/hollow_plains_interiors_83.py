# Scrivenhold: la stanza del guardiano della chiusa (tavola approvata, riquadro di destra). Eseguito da hollow_plains_interiors.py.
# A sinistra si vive (stufa di maiolica, panca-letto, carta dei canali), a destra si lavora (paratoia, argano sotto il pozzo alto), in fondo la porta sull'acqua.
# Storia: il guardiano ha dormito sulla panca accanto alla campanella del galleggiante; l'acqua e' salita, la barca mattone e' arrivata e il suo contrassegno e' gia' staccato dalla tavola.
O83_X, O83_Y, O83_H, O83_TOP, O83_BAY = 4.0, 3.2, 3.30, 4.90, 1.55                                   # mezze misure, solaio, tetto del pozzo dell'argano, dove comincia il pozzo
O83_ST = ('#A9A098', '#9A938E', '#B4AAA0', '#8E8886', '#A29A94', '#AA9C8A')
O83_WD, O83_PL = ('#6E4A30', '#7E5638', '#5E3E28', '#74502F'), ('#8A6040', '#7E5638', '#96683F', '#84583A')
O83_BLUE, O83_BLUE2, O83_BRICK, O83_IVORY, O83_WET = '#33497E', '#2A3C6A', '#A2402F', '#E2D3AE', '#2E5A6A'
O83_PIT = (2.11, 3.59, 2.62)                                                                         # vasca della paratoia: x0, x1, bordo verso la stanza
O83_DOOR = (-.10, 1.80, 2.40)                                                                        # porta sul canale: centro, luce, altezza


# ---------- oltre i muri: colori dipinti, senza luce del gioco, nel materiale dei vetri
@contextmanager
def o83_sky(mb):
    o = getattr(mb, 'sky', False)
    mb.sky = True
    try:
        with glow(mb, '#FFFFFF'):
            mb.t = None
            yield
    finally:
        mb.sky = o


def o83_mix(a, b, t):
    t = max(0., min(1., t))
    return tuple(lerp(p, q, t) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))


O83_DEEP = 2.0                                                                                       # i colori dipinti schiariscono nel gioco: qui si scuriscono prima


def o83_deep(c):
    return tuple(max(0., q)**O83_DEEP for q in c)


def o83_solid(mb, V, F, col, open_=False):
    """Solido convesso dipinto: ogni faccia guarda fuori e prende un tono solo, luce dall'alto a sinistra."""
    V = [Vector(v) for v in V]
    c = sum(V, Vector())/len(V)
    L = Vector((-.45, -.55, .75)).normalized()
    col = hx(col) if isinstance(col, str) else col
    for f in F:
        P = [V[i] for i in f]
        n = (P[1]-P[0]).cross(P[2]-P[0])
        if n.length < 1e-9:
            continue
        n.normalize()
        if not open_ and n.dot(sum(P, Vector())/len(P)-c) < 0:
            P, n = P[::-1], -n
        k = .70+.36*max(0., n.dot(L))
        mb.add(P, [tuple(range(len(P)))], [uv(PLASTER, .4, .4)]*len(P), [o83_deep(min(1., q*k) for q in col)]*len(P), smooth=False)


def o83_pbox(mb, c, s, col, rz=0, rx=0, ry=0):
    with put(mb, *c, rz, rx, ry):
        V = [(x*s[0]/2, y*s[1]/2, z*s[2]/2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        o83_solid(mb, V, ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)), col)


def o83_bar(mb, a, b, w, col):
    """Asta squadrata dipinta fra due punti."""
    a, b = Vector(a), Vector(b)
    t = (b-a).normalized()
    u = (t.cross(Vector((0, 0, 1))) if abs(t.z) < .95 else t.cross(Vector((0, 1, 0)))).normalized()*w/2
    v = t.cross(u).normalized()*w/2
    V = [p+i*u+j*v for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o83_solid(mb, V, ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), col)


def o83_pgrid(mb, f, nu, nv, col, to=(0, -1, 0)):
    """Telo dipinto a maglia fitta, un colore per vertice, rivolto verso il verso dato."""
    V = [Vector(f(i/nu, j/nv)) for j in range(nv+1) for i in range(nu+1)]
    F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    q = F[len(F)//2+nu//2]
    if (V[q[1]]-V[q[0]]).cross(V[q[2]]-V[q[0]]).dot(Vector(to)) < 0:
        F = [g[::-1] for g in F]
    mb.add(V, F, [uv(PLASTER, .4, .4)]*len(V), [o83_deep(col(i/nu, j/nv)) for j in range(nv+1) for i in range(nu+1)], smooth=False)


def o83_houses(seed, n, W):
    """Le case dell'altra riva: (x0, x1, gronda, colmo, tinta, tetto) da sinistra a destra."""
    Q = random.Random(seed)
    w = [Q.uniform(.85, 1.25) for _ in range(n)]
    k, x, out = W/sum(w), -W/2, []
    for i, q in enumerate(w):
        e = Q.uniform(1.25, 1.95)
        out.append((x, x+q*k, e, e+Q.uniform(.45, .85), ('#D2B688', '#BFA27C', '#D9C095', '#B39A80', '#C9A676')[(i*2+seed) % 5], ('#5A6C86', '#4E5E78', '#667890', '#54647E')[(i+seed) % 4]))
        x += q*k
    return out


def o83_skycol(x, z, s=0.):
    c = o83_mix(o83_mix('#F6DDB4', '#A9CBE4', (z-.6)/1.6), '#5E92C8', (z-2.0)/2.6)
    k = n3((x*.55+s, z*1.7, s), 1.)+.5*n3((x*1.6, z*4.2, s+4), 1.)
    return o83_mix(c, '#FFF4E0', (k-.06)*2.3)


def o83_bank(mb, H, y, k=1., z0=0.):
    """Fila di case con tetti d'ardesia, finestre accese, porticina e riva di pietra; y = distanza, k = scala."""
    for i, (x0, x1, e, r, c, t) in enumerate(H):
        x0, x1, e, r = (q*k for q in (x0, x1, e, r))
        yy = y+.10*(i % 2)
        m, w = (x0+x1)/2, x1-x0
        o83_solid(mb, [(x0, yy, z0), (x1, yy, z0), (x1, yy, z0+e), (x0, yy, z0+e)], [(0, 1, 2, 3)], c, True)
        if i % 3 == 1:                                                                                # timpano verso l'acqua
            o83_solid(mb, [(x0, yy, z0+e), (x1, yy, z0+e), (m, yy, z0+r+.15*k)], [(0, 1, 2)], c, True)
            for s in (-1, 1):
                o83_bar(mb, (m, yy-.05, z0+r+.20*k), (m+s*(w/2+.08*k), yy-.05, z0+e-.05*k), .10*k, t)
            o83_solid(mb, [(m-.07*k, yy-.02, z0+e+.08*k), (m+.07*k, yy-.02, z0+e+.08*k), (m+.07*k, yy-.02, z0+e+.26*k), (m-.07*k, yy-.02, z0+e+.26*k)], [(0, 1, 2, 3)], '#FFD98A', True)
        else:
            P = [(x0-.05*k, yy-.08, z0+e-.03*k), (x1+.05*k, yy-.08, z0+e-.03*k), (x1-.06*k, yy+.10, z0+r), (x0+.06*k, yy+.10, z0+r)]
            o83_solid(mb, P, [(0, 1, 2, 3)], t, True)
            for j in range(1, 5):                                                                     # corsi delle lastre
                a, b = Vector(P[0]).lerp(Vector(P[3]), j/5), Vector(P[1]).lerp(Vector(P[2]), j/5)
                o83_solid(mb, [a+Vector((0, -.012, 0)), b+Vector((0, -.012, 0)), b+Vector((0, -.012, .018*k)), a+Vector((0, -.012, .018*k))], [(0, 1, 2, 3)], tuple(q*.72 for q in hx(t)), True)
            ch = m+w*.22*(1 if i % 2 else -1)
            o83_pbox(mb, (ch, yy+.02, z0+r+.02*k), (.13*k, .10, .36*k), '#A86A50')
        for z in ((.98,) if e/k < 1.5 else (.92, 1.42)):                                              # finestre: tre su quattro accese
            for j in range(2):
                xx = lerp(x0, x1, .28+.44*j)
                lit = (i*3+j+round(z*2)) % 4
                o83_solid(mb, [(xx+a*k, yy-.015, z0+b*k) for a, b in ((-.105, z-.03), (.105, z-.03), (.105, z+.27), (-.105, z+.27))], [(0, 1, 2, 3)], '#6A4A34', True)
                o83_solid(mb, [(xx+a*k, yy-.022, z0+b*k) for a, b in ((-.08, z), (.08, z), (.08, z+.24), (-.08, z+.24))], [(0, 1, 2, 3)], '#FFC860' if lit else '#7E97AE', True)
                for a, b in (((-.012, z), (.012, z+.24)), ((-.08, z+.11), (.08, z+.13))):
                    o83_solid(mb, [(xx+a[0]*k, yy-.028, z0+a[1]*k), (xx+b[0]*k, yy-.028, z0+a[1]*k), (xx+b[0]*k, yy-.028, z0+b[1]*k), (xx+a[0]*k, yy-.028, z0+b[1]*k)], [(0, 1, 2, 3)], '#5E4230', True)
        xx = lerp(x0, x1, .5 if i % 2 else .3)
        o83_solid(mb, [(xx+a*k, yy-.02, z0+b*k) for a, b in ((-.13, .22), (.13, .22), (.13, .70), (-.13, .70))], [(0, 1, 2, 3)], ('#3E5486', '#9A4634', '#6E4A30')[i % 3], True)
        if i % 2:
            o83_bar(mb, (x0, yy-.03, z0+.80*k), (x1, yy-.03, z0+.80*k), .05*k, '#7A5436')
    x0, x1 = H[0][0]*k, H[-1][1]*k
    n = round((x1-x0)/(.42*k))
    for i in range(n):                                                                                # riva di conci
        o83_pbox(mb, (lerp(x0, x1, (i+.5)/n), y-.16, z0+.09*k), ((x1-x0)/n-.012, .16, .22*k), ('#9C9288', '#8A8280', '#ADA294')[(i*2) % 3])


def o83_watercol(x, d, H, s=0.):
    """Acqua del canale: d da 0 (sotto le case) a 1 (ai nostri piedi); riflessi allungati di muri, tetti e finestre accese."""
    x2 = x+.10*n3((x*2.2, d*26, s), 1.)*(.4+d)
    c = hx('#5E8CA8')
    for x0, x1, e, r, w, t in H:
        if x0 <= x2 < x1:
            q = d*2.7
            c = hx(w) if q < e*.55 else hx(t) if q < r*.62 else hx('#7FB0CC')
            u = (x2-x0)/(x1-x0)
            if q < e*.6 and min(abs(u-.28), abs(u-.72)) < .09:
                c = hx('#FFD08A')
    c = o83_mix(c, '#1E5C78', .52+.36*d)
    k = n3((x*2.4/(d+.35), d*34, s+7), 1.)
    return o83_mix(tuple(q*(1+.30*k) for q in c), '#D6E8E8', .55 if k > .36 else 0.)


def o83_boat(mb):
    """La barca mattone con la riga d'ocra, ormeggiata davanti alla porta: balle legate, remo, lanterna di prua. Prua verso +X."""
    L, B, D = 1.05, .40, .34

    def hull(u, v):                                                                                   # u da poppa a prua, v da un bordo all'altro
        x = lerp(-L, L, u)
        k = max(.04, 1-abs(2*u-1.02)**2.6)**.6
        a = lerp(-1, 1, v)
        return Vector((x, a*B*k*(.80+.20*abs(a)), D*(abs(a)**3.6)*(1+.55*(2*u-1)**2)+.10*(2*u-1)**4))
    paint = lambda u, v: (lambda e, k: tuple(q*k for q in hx('#D9A648' if .80 < e < .90 else O83_BRICK if e > .42 else '#6E3A2C')))(abs(2*v-1), (.98 if v < .5 else .72)*(1+.10*n3((u*30, v*3, 1), 1.)))
    wood = lambda u, v: tuple(q*(.62+.45*abs(2*v-1))*(.9 if round(v*14) % 2 else 1.) for q in hx('#9A6A42'))
    V = lambda u, v: hull(u, v)+Vector((0, 0, .02))
    n, m = 30, 28
    for f, c, sg in ((hull, paint, 1), (V, wood, -1)):
        P = [f(i/n, j/m) for j in range(m+1) for i in range(n+1)]
        F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
        F = [g[::-1] for g in F] if sg > 0 else F                                                     # fuori guarda in basso, dentro in alto
        mb.add(P, F, [uv(PLASTER, .4, .4)]*len(P), [o83_deep(c(i/n, j/m)) for j in range(m+1) for i in range(n+1)], smooth=False)
    for v in (0., 1.):
        for i in range(16):
            o83_bar(mb, hull(i/16, v)+Vector((0, 0, .015)), hull((i+1)/16, v)+Vector((0, 0, .015)), .045, '#C08A54')
    for x in (-.62, .70):
        o83_pbox(mb, (x, 0, .30), (.14, .54, .035), '#B07C4A')
    for i, (x, y, z, w, a) in enumerate(((-.28, -.12, .16, .40, 4), (.14, -.11, .16, .38, -5), (-.24, .15, .16, .40, -3), (.18, .15, .16, .36, 6), (-.04, .0, .42, .42, 9))):
        with put(mb, x, y, z, a):
            o83_solid(mb, [(sx*w/2*k_, sy*.135*k_, zz) for zz, k_ in ((0, .92), (.05, 1.), (.21, 1.), (.26, .90)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                      [(4*r+j, 4*r+(j+1) % 4, 4*r+4+(j+1) % 4, 4*r+4+j) for r in range(3) for j in range(4)]+[(12, 13, 14, 15)], ('#E2D2AC', '#D3C096', '#EADDBC')[i % 3])
            for q in (-.11, .11):
                o83_pbox(mb, (q, 0, .131), (.024, .285, .272), '#8E6236')
    o83_bar(mb, (-.95, -.20, .36), (.35, -.34, .44), .035, '#C99A5E')
    o83_pbox(mb, (-1.02, -.18, .355), (.26, .12, .02), '#4E6A9A', 6)
    o83_bar(mb, (.93, 0, .42), (.93, 0, .86), .035, '#7E5638')
    o83_pbox(mb, (.93, 0, .93), (.10, .10, .14), '#FFE09A')
    o83_pbox(mb, (.93, 0, 1.02), (.14, .14, .035), '#B98A3C')


def o83_outwheel(mb, r=1.15, w=.42, n=16):
    """La ruota del mulino accanto, dipinta: due corone, razze e pale. Asse Y."""
    for s in (-1, 1):
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n
            o83_bar(mb, (r*math.cos(a), s*w/2, r*math.sin(a)), (r*math.cos(b), s*w/2, r*math.sin(b)), .10, '#7E5638')
        for i in range(8):
            a = math.pi*i/4+.2
            o83_bar(mb, (0, s*w/2, 0), (r*math.cos(a), s*w/2, r*math.sin(a)), .07, '#8E6340')
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        with put(mb, r*1.03*math.cos(a), 0, r*1.03*math.sin(a), 0, 0, -math.degrees(a)):
            o83_pbox(mb, (0, 0, 0), (.26, w, .03), ('#94683E', '#A0744A')[i % 2])
    o83_pbox(mb, (0, 0, 0), (.20, w+.2, .20), '#5E3E28', 0, 0, 20)


def o83_outside(mb, w, h):
    """Dietro la porta: approdo di pietra bagnata sotto la tettoia, gradini, barca alla riva, acqua, ruota e case. Origine a terra nel centro della porta, il fuori e' +Y."""
    WINDOWS.append((mb.M @ Matrix.Translation((0, .16, .05)), w*.95, h*.94))
    H = o83_houses(3, 7, 8.6)
    zw = -.26
    Q = random.Random(5)
    with o83_sky(mb):
        for j, (y0, y1) in enumerate(((.10, .46), (.46, .84), (.84, 1.20))):                         # lastre dell'approdo, lucide
            x = -1.75-.2*(j % 2)
            while x < 1.75:
                q = Q.uniform(.42, .70)
                c = o83_mix(Q.choice(('#8E8C92', '#7E8088', '#9C9894')), '#E8C48E', Q.uniform(0, .30))
                o83_pbox(mb, (x+q/2, (y0+y1)/2, -.05), (q-.018, y1-y0-.018, .08), c)
                x += q
        o83_pbox(mb, (0, .66, -.30), (3.7, 1.12, .40), '#5A5A62')
        for i in range(2):
            o83_pbox(mb, (-1.02, 1.33+.24*i, -.15-.07*i), (.95, .26, .07), '#86858C')
        for s in (-1, 1):                                                                             # tettoia su due ritti con le saette
            o83_pbox(mb, (s*1.28, 1.08, 1.22), (.16, .16, 2.50), '#7A5236')
            o83_pbox(mb, (s*1.28, 1.08, .06), (.24, .24, .16), '#9A9088')
            o83_bar(mb, (s*1.24, 1.08, 1.80), (s*.72, 1.08, 2.36), .10, '#8A5E3C')
        o83_pbox(mb, (0, 1.08, 2.50), (3.5, .18, .20), '#6E4A30')
        for i in range(9):
            o83_pbox(mb, (0, .16+.15*i, 2.64), (3.6, .143, .03), ('#8A6040', '#7A5236', '#96683F')[i % 3])
        for x in (-1.2, -.4, .4, 1.2):
            o83_pbox(mb, (x, .72, 2.58), (.09, 1.25, .11), '#6A4830')
        o83_bar(mb, (.52, 1.05, 2.42), (.52, 1.05, 2.14), .014, '#4A4448')                            # lanterna dell'approdo
        o83_pbox(mb, (.52, 1.05, 2.02), (.13, .13, .20), '#FFDF98')
        o83_pbox(mb, (.52, 1.05, 2.14), (.18, .18, .04), '#5A5058')
        o83_pbox(mb, (.52, 1.05, 1.90), (.16, .16, .03), '#5A5058')
        o83_pgrid(mb, lambda u, v: (lerp(-4.3, 4.3, u), lerp(3.42, 1.20, v), zw+.008*math.sin(u*70+v*31)), 150, 46, lambda u, v: o83_watercol(lerp(-4.3, 4.3, u), v, H, 2.), (0, 0, 1))
        o83_pgrid(mb, lambda u, v: (lerp(-4.6, 4.6, u), 3.75, lerp(zw, 3.7, v)), 90, 40, lambda u, v: o83_skycol(lerp(-4.6, 4.6, u), lerp(zw, 3.7, v)-.2, 1.))
        o83_bank(mb, H, 3.46, 1., zw-.02)
        with put(mb, .10, 2.12, zw-.07, 7):
            o83_boat(mb)
        for x in (-.72, 1.10):                                                                        # bitte di ghisa e cime d'ormeggio
            o83_pbox(mb, (x, 1.06, .07), (.09, .09, .16), '#4E4C54')
            o83_pbox(mb, (x, 1.06, .16), (.14, .14, .04), '#5C5A62')
            P = [Vector((x, 1.06, .10)).lerp(Vector((x*.8+.12, 1.80, .04)), i/6)-Vector((0, 0, .10*math.sin(math.pi*i/6))) for i in range(7)]
            for a, b in zip(P, P[1:]):
                o83_bar(mb, a, b, .024, '#D2AE74')
        with put(mb, 2.42, 2.55, zw+.62, 14):
            o83_outwheel(mb)
        o83_pbox(mb, (3.35, 2.75, .75), (1.0, .9, 2.5), '#C4B294')


def o83_pane(mb, w, h, seed, z=.5):
    """Vetro col canale dipinto: cielo, riva di fronte, acqua. z = quota della riva nel vetro (0-1)."""
    WINDOWS.append((mb.M.copy(), w, h))
    H = o83_houses(seed, 5, 3.6)
    with o83_sky(mb):
        o83_pgrid(mb, lambda u, v: (lerp(-1.3, 1.3, u), .46, lerp(h*z, h+.45, v)), 44, 24, lambda u, v: o83_skycol(lerp(-2, 2, u), lerp(.6, 3.2, v), seed))
        o83_pgrid(mb, lambda u, v: (lerp(-1.3, 1.3, u), lerp(.40, .04, v), lerp(h*z+.02, -.12, v)), 60, 30, lambda u, v: o83_watercol(lerp(-1.8, 1.8, u), v, H, seed), (0, -.6, 1))
        o83_bank(mb, H, .40, .36 if h > .9 else .26, h*z-.02)


# ---------- pezzi unici
def p_o83_leaf(R, w=.90, h=2.36, g=1):
    """Anta della porta sul canale: tavole blu notte consumate, telaio a Z, bandelle a punta, catenaccio e anello d'ottone. Cardini in x = 0, si allunga in +X; g = lato di anello e catenaccio (1 = -Y)."""
    mb = MB()
    for i in range(5):
        box(mb, R, (w*(i+.5)/5, 0, h/2), (w/5-.006, .046, h), tuple_hex((O83_BLUE, '#3A5288', '#2F4474')[i % 3], R.uniform(.94, 1.06)), 2, bev=.009)
    for s in (-1, 1):
        for z in (.24, h*.52, h-.24):
            box(mb, R, (w/2, s*.040, z), (w-.04, .034, .135), O83_WD[1], 0, bev=.011)
        seg(mb, R, (.09, s*.040, .33), (w-.09, s*.040, h*.52-.09), (.105, .030), O83_WD[3], .009)
        seg(mb, R, (.09, s*.040, h*.52+.10), (w-.09, s*.040, h-.33), (.105, .030), O83_WD[3], .009)
        for z in (.24, h-.24):
            sh_F_plate(mb, [(0, z-.030), (w*.66, z-.022), (w*.74, z-.040), (w*.84, z), (w*.74, z+.040), (w*.66, z+.022), (0, z+.030)], s*.058-.006, s*.058+.006, IRONC, .003)
            for i in range(4):
                rod(mb, (.10+.15*i, s*.060, z), (.10+.15*i, s*.072, z), .012, '#77757C', .008, 8)
    ring_rod(mb, (w-.13, -g*.085, 1.06), .058, .009, BRASS, 22, 'y')
    soft(mb, (w-.13, -g*.080, 1.105), (.045, .045, .040), BRASS, 2, 0, 10, 7)
    box(mb, R, (w-.16, -g*.066, 1.34), (.26, .012, .070), IRONC, 0, bev=.004)
    rod(mb, (w-.30, -g*.084, 1.34), (w+.02, -g*.084, 1.34), .012, '#77757C', n=10)
    rod(mb, (w-.17, -g*.084, 1.34), (w-.17, -g*.125, 1.32), .009, '#77757C', n=8)
    for z in (.24, h-.24):
        rod(mb, (-.012, -.02, z-.07), (-.012, -.02, z+.07), .023, '#54525A', n=12)
    return mb


def p_o83_bar(R, w=1.80):
    """Sbarra di sicurezza della porta sull'acqua: frassino a fasce blu e mattone, puntali d'ottone, posata su due forcelle di ferro."""
    mb = MB()
    L = w/2+.16
    with put(mb, 0, -.20, .98, 0, 0, 90):
        P = [(0, -L-.03, .7), (.030, -L-.02, .9), (.034, -L+.10, 1)]
        turn(mb, P+[(.034, -L+.11, .8)], BRASS, reg=PLASTER, n=16)
        turn(mb, [(.034, L-.11, .8), (.034, L-.10, 1), (.030, L+.02, .9), (0, L+.03, .7)], BRASS, reg=PLASTER, n=16)
        for i in range(9):
            a, b = lerp(-L+.11, L-.11, i/9), lerp(-L+.11, L-.11, (i+1)/9)
            turn(mb, [(.0305, a, .9), (.0315, (a+b)/2, 1), (.0305, b, .9)], (O83_IVORY, O83_BLUE, O83_IVORY, O83_BRICK)[i % 4], reg=W_PAINT[1], n=16)
    for s in (-1, 1):
        x = s*(w/2+.10)
        box(mb, R, (x, -.152, .93), (.07, .014, .22), IRONC, 2, bev=.004)
        tube(mb, [(x, -.155, .93), (x, -.20, .925), (x, -.250, .95), (x, -.262, 1.02)], .011, .008, IRONC, 8, PLASTER, 4)
        for z in (.85, .90, 1.01):
            sh_e_bolt(mb, x, -.160, z, .009)
    return mb


def o83_circle(mb, c, r, t, col, n=44):
    """Cerchio tondo e pieno sul piano XZ."""
    sh_e_sweep(mb, [(c[0]+r*math.cos(SH_E_TAU*i/n), c[1], c[2]+r*math.sin(SH_E_TAU*i/n)) for i in range(n)], t, col, 10, True)


def p_o83_gate(R):
    """Paratoia della chiusa contro il muro di fondo: vasca di pietra con l'acqua del canale, saracinesca di quercia fra le guide, cremagliera, ruota di manovra
    d'ottone, cricchetto; a destra l'asta dell'acqua con l'indice mosso dal galleggiante. Muro su y = 0, stanza a -Y."""
    mb = MB()
    x0, x1, yf, zb = O83_PIT[0]-2.85, O83_PIT[1]-2.85, O83_PIT[2]-O83_Y, -.95
    # vasca: pareti, arco del canale nel muro, acqua mossa
    for p, q in (((x0, 0), (x0, yf)), ((x0, yf), (x1, yf)), ((x1, yf), (x1, 0)), ((x1, 0), (x0, 0))):
        n = max(1, round(math.dist(p, q)/.36))
        for i in range(n):
            for j in range(3):
                a, b = Vector((*p, 0)).lerp(Vector((*q, 0)), i/n), Vector((*p, 0)).lerp(Vector((*q, 0)), (i+1)/n)
                za, z1 = lerp(zb, 0, j/3), lerp(zb, 0, (j+1)/3)
                with tint(mb, R.choice(O83_ST)):
                    quad(mb, [(a.x, a.y, za), (a.x, a.y, z1), (b.x, b.y, z1), (b.x, b.y, za)][::-1], R.choice(S_PAINT[:3]), (.50, .66, .86)[j]*R.uniform(.92, 1.06))
    with tint(mb, '#4E8C98'):
        o = getattr(mb, 'cls', None)
        mb.cls = GLAZE
        sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(yf, 0, v), -.36+.010*math.sin(u*17+v*5)+.008*math.sin(v*21-u*9))), 34, 14, PLASTER, lambda u, v: .74+.30*n3((u*6, v*4, 2), 1.)+(.35 if n3((u*13, v*9, 5), 1.) > .33 else 0), lambda u, v: (.3+.3*u, .3+.2*v), flip=False)
        mb.cls = o
    for i in range(5):                                                                                # bordo di lastre, un dito sopra il pavimento
        w = (x1-x0+.24)/5
        box(mb, R, (x0-.12+w*(i+.5), yf-.075, .012), (w-.010, .17, .085), R.choice(O83_ST), 0, bev=.022)
    for s, x in ((-1, x0-.06), (1, x1+.06)):
        for i in range(2):
            box(mb, R, (x, yf*(i+.5)/2, .012), (.13, -yf/2-.010, .085), R.choice(O83_ST), 1, bev=.020)
    # guide, traversa, saracinesca alzata d'un palmo
    for s in (-1, 1):
        box(mb, R, (s*.50, -.095, .66), (.14, .19, 3.16), O83_WD[0], 2, bev=.020)
        box(mb, R, (s*.425, -.100, .66), (.022, .055, 3.10), IRONC, 2, bev=.004)
        for z in (.36, 1.16, 1.86):
            box(mb, R, (s*.50, -.100, z), (.156, .206, .055), IRONC, 0, bev=.005)
            sh_e_bolt(mb, s*.50, -.205, z, .012)
        curve_seg(mb, R, (s*.50, -.10, 1.72), (s*.42, -.10, 2.02), (s*.17, -.10, 2.16), (.085, .08), O83_WD[2], 6)
    box(mb, R, (0, -.105, 2.27), (1.32, .22, .17), O83_WD[1], 0, bev=.026)
    for s in (-1, 1):
        box(mb, R, (s*.50, -.222, 2.27), (.10, .012, .13), IRONC, 2, bev=.004)
        [sh_e_bolt(mb, s*.50, -.229, z, .011) for z in (2.23, 2.31)]
    for j in range(5):
        z = -.56+.17*j
        box(mb, R, (0, -.100, z+.085), (.81, .062, .164), ('#5E5A44', '#6A5A40', '#74573A', '#7E5E3E', '#86623F')[j], 0, bev=.010)
    for s in (-1, 1):
        box(mb, R, (s*.26, -.140, -.135), (.055, .014, .82), IRONC, 2, bev=.004)
        [sh_e_bolt(mb, s*.26, -.149, -.475+.17*j, .011) for j in range(5)]
    for x, a, b in ((-.31, -.02, .015), (.12, .03, .012), (.35, .02, .017)):                          # fili d'acqua che passano fra le tavole
        o = getattr(mb, 'cls', None)
        mb.cls = GLAZE
        tube(mb, [(x, -.135, -.05), (x+a*.4, -.175, -.12), (x+a, -.195, -.26), (x+a*1.2, -.200, -.37)], b*.45, b, '#BFE0E2', 7, PLASTER, 4)
        soft(mb, (x+a*1.2, -.205, -.365), (.12, .10, .025), '#DDEEEA', 2, .20, 12, 5)
        mb.cls = o
    # cremagliera che sale nella traversa
    zr0, zr1 = .10, 2.72
    box(mb, R, (0, -.178, (zr0+zr1)/2), (.060, .050, zr1-zr0), '#54525A', 2, bev=.006)
    n = round((zr1-zr0-.3)/.052)
    for i in range(n):
        z = zr0+.26+.052*i
        sh_F_plate(mb, [(.028, z-.017), (.060, z-.008), (.060, z+.008), (.028, z+.017)], -.202, -.154, '#77757C', .002)
    box(mb, R, (0, -.170, .13), (.22, .070, .16), IRONC, 0, bev=.010)
    [sh_e_bolt(mb, x, -.206, .13, .013) for x in (-.075, .075)]
    for z in (2.20, 2.34):
        box(mb, R, (.0, -.226, z), (.17, .080, .040), IRONC, 0, bev=.006)
    # cavalletto davanti alla vasca: regge l'albero della ruota e fa da parapetto
    yw, zw, xw = yf-.16, 1.16, .148
    for s in (-1, 1):
        box(mb, R, (s*.66, yw, .64), (.115, .115, 1.28), O83_WD[0], 2, bev=.018)
        box(mb, R, (s*.66, yw, .055), (.17, .20, .11), O83_WD[2], 0, bev=.020)
        turn(mb, [(.075, 1.28, .8), (.078, 1.30, 1), (.050, 1.33, .9), (.058, 1.36, 1), (.040, 1.405, 1), (0, 1.415, 1)], BRASS, (s*.66, yw, 0), PLASTER, 16)
        seg(mb, R, (s*.62, yw, .80), (s*.36, yw, 1.10), (.065, .06), O83_WD[3], .010)
        box(mb, R, (s*.66, (yw-.19)/2, 1.17), (.075, -yw-.16, .085), O83_WD[1], 1, bev=.012)
    box(mb, R, (0, yw, zw), (1.36, .095, .135), O83_WD[1], 0, bev=.018)
    box(mb, R, (0, yw, .46), (1.24, .060, .085), O83_WD[3], 0, bev=.012)
    # albero, pignone, cricchetto, ruota di manovra
    rod(mb, (xw, -.09, zw), (xw, yw-.23, zw), .024, '#77757C', n=14)
    sh_e_gear(mb, (xw, -.178, zw), .094, .060, 11, '#6A6866', False, 0, .030)
    sh_e_gear(mb, (xw, yw-.085, zw), .115, .026, 18, '#54525A', True, 0, .034)
    seg(mb, R, (xw-.20, yw-.075, zw+.055), (xw-.085, yw-.085, zw+.085), (.030, .018), IRONC, .004)
    sh_e_bolt(mb, xw-.205, yw-.090, zw+.052, .017)
    box(mb, R, (xw, yw-.052, zw), (.17, .020, .19), IRONC, 2, bev=.008)
    [sh_e_bolt(mb, xw+a, yw-.063, zw+b, .009) for a in (-.065, .065) for b in (-.075, .075)]
    yh, r = yw-.195, .44
    o83_circle(mb, (xw, yh, zw), r, .025, BRASS, 56)
    o83_circle(mb, (xw, yh, zw), r-.060, .009, '#A9793C', 44)
    for i in range(6):
        a = SH_E_TAU*i/6+.26
        c, s = math.cos(a), math.sin(a)
        with put(mb, xw, yh, zw, 0, 0, 90-math.degrees(a)):
            turn(mb, [(.024, .05, .8), (.030, .075, 1), (.016, .11, .9), (.017, .20, 1), (.026, .235, 1), (.017, .27, .95), (.015, .37, .95), (.022, .405, 1), (.020, .43, .8)], '#8E5C36', reg=W_PAINT[1], n=11)
        rod(mb, (xw+(r+.015)*c, yh, zw+(r+.015)*s), (xw+(r+.05)*c, yh, zw+(r+.05)*s), .012, BRASS, n=9)
        with put(mb, xw, yh, zw, 0, 0, 90-math.degrees(a)):
            turn(mb, [(.013, r+.045, .7), (.019, r+.055, .9), (.023, r+.10, 1), (.018, r+.135, 1), (.023, r+.155, 1), (0, r+.168, 1)], '#7E4A2C', reg=W_PAINT[1], n=12)
    with put(mb, xw, yh, zw, 0, 90):
        turn(mb, [(0, -.05, .6), (.050, -.05, .8), (.066, -.038, 1), (.066, .022, 1), (.050, .040, 1), (.026, .046, .9), (.022, .066, 1), (0, .072, 1)], BRASS, reg=PLASTER, n=24)
    lash(mb, (xw+r*math.cos(1.31), yh, zw+r*math.sin(1.31)), .030, (1, 0, -.25), 5, .008, O83_BRICK)      # il cencio rosso legato dove la ruota si ferma: tutto aperto
    # asta dell'acqua, galleggiante, indice
    xs = .845
    box(mb, R, (xs, -.030, 1.02), (.155, .044, 2.16), O83_WD[2], 2, bev=.010)
    for i in range(19):
        z = .02+.105*i
        with put(mb, xs, -.055, z+.052):
            box(mb, R, (0, 0, 0), (.112, .010, .103), (O83_IVORY, O83_BLUE, O83_IVORY, O83_BRICK)[i % 4], 0, bev=.002)
            box(mb, R, (-.034, -.0065, .046), (.044, .004, .007), BRASS, 0, bev=.001)
    xf, yy = .645, -.300
    rod(mb, (xf, yy, -.30), (xf, yy, 1.58), .0085, BRASS, n=10)
    turn(mb, [(0, -.445, .7), (.050, -.430, .8), (.088, -.380, .95), (.098, -.330, 1), (.088, -.280, 1), (.050, -.235, 1), (.014, -.222, .9), (0, -.220, .9)], COPPER, (xf, yy, 0), PLASTER, 26, sm=1)
    ring_rod(mb, (xf, yy, -.330), .099, .006, BRASS, 30)
    for z in (.72, 1.42):
        tube(mb, [(xs-.05, -.045, z), (xf+.03, -.12, z), (xf+.013, yy+.06, z)], .0085, col=IRONC, n=7, reg=PLASTER, k=4)
        ring_rod(mb, (xf, yy, z), .017, .0055, IRONC, 14)
    zp = 1.26
    tube(mb, [(xf, yy, zp), (xf+.06, -.19, zp), (xs-.045, -.085, zp)], .0075, col=BRASS, n=8, reg=PLASTER, k=4)
    sh_F_plate(mb, [(xs-.062, zp-.030), (xs+.052, zp), (xs-.062, zp+.030), (xs-.040, zp)], -.086, -.078, '#E0B85A', .002)
    # carrucola in alto: di qui la cima corre alla campanella
    sh_e_cord(mb, [(xf, yy, 1.56), (xf+.004, yy, 2.1), (xf, yy, 2.90)], .0085, '#C9A46A', 3.)
    lash(mb, (xf, yy, 1.565), .014, (0, 0, 1), 4, .006)
    return mb


def o83_pulley(mb, R, x, y, z, ax='y', col='#7E5638'):
    """Carrucolina di guida: gola di bosso in una staffa di ferro."""
    with put(mb, x, y, z, 0 if ax == 'y' else 90):
        with put(mb, 0, 0, 0, 0, 90):
            turn(mb, [(0, -.014, .6), (.044, -.014, .8), (.046, -.010, 1), (.034, 0, .7), (.046, .010, 1), (.044, .014, 1), (0, .014, .9)], col, reg=W_PAINT[1], n=18)
        for s in (-1, 1):
            box(mb, R, (0, s*.021, .020), (.024, .006, .115), IRONC, 2, bev=.002)
        rod(mb, (0, -.030, 0), (0, .030, 0), .007, '#77757C', n=8)


def o83_bell_line(rm, R):
    """La cima del galleggiante gira la stanza sulle carrucole e finisce alla campanella sopra la testata della panca: sale l'acqua, suona, il guardiano si alza."""
    X, Y = O83_X, O83_Y
    z, g = 2.90, .0085
    xa, ya = 2.85+.645, Y-.300
    xb, yb, yc = -X+.20, Y-.20, 1.66
    m = rm.g['WallBack']
    for x, y, ax in ((xa-.044, ya, 'y'),):
        o83_pulley(m, R, x, y, z, ax)
        box(m, R, (x, (y+Y)/2+.02, z+.085), (.035, Y-y+.04, .030), IRONC, 1, bev=.004)
    P = [(xa, ya, z), (xa-.010, ya, z+.030), (xa-.044, ya, z+.044), (xa-.12, ya+.01, z+.040)]
    for i in range(1, 12):
        t = i/12
        P.append((lerp(xa-.12, xb+.04, t), lerp(ya+.01, yb, min(1, t*3)), z+.040-.050*math.sin(math.pi*((t*3) % 1))*.6))
    P.append((xb+.03, yb, z+.044))
    sh_e_cord(m, P, g, '#C9A46A', 3.2)
    for t in (1/3, 2/3):
        x = lerp(xa-.12, xb+.04, t)
        o83_pulley(m, R, x, yb, z-.006)
        box(m, R, (x, (yb+Y)/2, z+.085), (.032, Y-yb+.02, .028), IRONC, 1, bev=.004)
    m = rm.g['WallLeft']
    o83_pulley(m, R, xb-.01, yb-.02, z, 'x')
    box(m, R, ((-X+xb)/2, yb-.02, z+.085), (xb+X+.03, .032, .028), IRONC, 0, bev=.004)
    sh_e_cord(m, [(xb+.03, yb, z+.044), (xb, yb-.03, z+.046), (xb-.02, yb-.10, z+.040), (xb-.02, (yb+yc)/2, z+.004), (xb-.02, yc+.10, z+.040), (xb-.02, yc+.045, z+.046), (xb-.02, yc+.004, z+.020), (xb-.02, yc, z-.05), (xb-.02, yc, z-.20)], g, '#C9A46A', 3.2)
    o83_pulley(m, R, xb-.02, yc+.045, z, 'x')
    box(m, R, ((-X+xb)/2, yc+.045, z+.085), (xb+X+.03, .032, .028), IRONC, 0, bev=.004)
    with put(m, -X, yc, 0, 90):                                                                       # mensola a ricciolo, leva a bilanciere, campanella d'ottone con la nappa
        y = -(xb-.02+X)
        box(m, R, (-.14, -.022, 2.50), (.12, .035, .34), O83_WD[1], 2, bev=.010)
        tube(m, [(-.14, -.035, 2.44), (-.14, -.12, 2.47), (-.14, -.19, 2.56), (-.14, y, 2.62)], .013, .010, IRONC, 9, PLASTER, 5)
        sh_d_scroll(m, (-.14, -.095, 2.545), .040, .010, 0., 1.4, .007, IRONC)
        seg(m, R, (-.17, y, 2.625), (.03, y, 2.690), (.022, .014), IRONC, .004)
        rod(m, (-.14, y-.022, 2.632), (-.14, y+.022, 2.632), .010, BRASS, n=10)
        with put(m, -.165, y, 2.625):
            turn(m, [(.062, -.215, .5), (.088, -.212, .9), (.092, -.200, 1.05), (.078, -.180, 1), (.062, -.130, 1), (.054, -.085, 1), (.044, -.055, 1), (.020, -.040, 1), (.012, -.030, .9), (.012, 0, .9)], BRASS, reg=PLASTER, n=26)
            turn(m, [(.050, -.05, .3), (.056, -.13, .35), (.084, -.21, .5)][::-1], '#6E4E22', reg=PLASTER, n=26)
            rod(m, (0, 0, -.06), (0, 0, -.212), .006, IRONC, n=7)
            soft(m, (0, 0, -.250), (.036, .036, .044), '#54525A', 2, 0, 10, 8)
            ring_rod(m, (0, 0, -.168), .074, .0035, '#A9793C', 26)
            tube(m, [(0, 0, -.245), (.006, .004, -.36), (.002, 0, -.46)], .0045, col=O83_BRICK, n=6, reg=PLASTER, k=3)
            soft(m, (.002, 0, -.500), (.030, .030, .045), O83_BRICK, 2, .1, 9, 7)
            for i in range(8):
                a = .785*i
                tube(m, [(.002, 0, -.485), (.002+.012*math.cos(a), .012*math.sin(a), -.53), (.002+.018*math.cos(a), .018*math.sin(a), -.585)], .0045, .002, tuple_hex(O83_BRICK, R.uniform(.85, 1.15)), 5, PLASTER, 2)


def p_o83_rug(R, L=2.40, W=1.62):
    """Tappeto di trecce di lana cucite in giri: mattone e blu notte come la panca. Ogni giro e' una treccia vera, il bordo ondeggia."""
    mb = MB()
    o = getattr(mb, 'cls', None)
    mb.cls = CLOTH_
    cols = ('#A8452F', '#A8452F', '#33497E', '#2E4070', '#B4553A', '#8E3428', '#B4553A', '#3A5288', '#C98A5A', '#A2402F', '#8E3428', '#33497E', '#A8452F', '#B4553A', '#2E4070')
    st = .050
    n = int(W/2/st)
    with tint(mb, '#5E3428'):
        P = [(-L/2+.03, -W/2+.03), (L/2-.03, -W/2+.03), (L/2-.03, W/2-.03), (-L/2+.03, W/2-.03)]
        mb.add([(x, y, .004) for x, y in P], [(0, 1, 2, 3)], [uv(PLASTER, .3+.1*x, .3+.1*y) for x, y in P], [.7]*4, smooth=False)
    for k in range(n):
        a, b = L/2-st*(k+.5), W/2-st*(k+.5)
        rr = max(.012, .13-st*k*.55)
        rr = min(rr, a, b)
        Q = [(cx*(a-rr)+rr*math.cos(t), cy*(b-rr)+rr*math.sin(t)) for cx, cy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (math.pi/2*(t0+i/4) for i in range(5))]
        Q = sh_e_even([(x, y, 0) for x, y in Q]+[(*Q[0], 0)], .040)[:-1]
        m = len(Q)
        for s in (-1, 1):                                                                             # due capi che si scambiano di lato e d'altezza
            pts = []
            for i, p in enumerate(Q):
                t = (Q[(i+1) % m]-Q[i-1]).normalized()
                N = Vector((t.y, -t.x, 0))
                ph = math.pi*i/2.
                w = .0085*math.sin(p.x*3.1+p.y*2.3)*(1 if k == 0 else 1-k/n)
                pts.append(p+N*(s*.0125*math.cos(ph)+w)+Vector((0, 0, .0135+.0052*s*math.sin(ph)+.004*max(0, 1-k*.7)*math.sin(p.x*5+p.y*4))))
            sh_e_sweep(mb, pts, .0172, tuple_hex(cols[k % len(cols)], (1.0 if s > 0 else .86)*R.uniform(.97, 1.03)), 5, True)
    mb.cls = o
    return mb


def o83_token(mb, R, col, stripe):
    """Contrassegno di legno: una barchetta tagliata e dipinta, col foro per l'uncino. Schiena su y = 0, foro in alto a z = 0."""
    P = [(-.085, -.062), (-.060, -.108), (.055, -.108), (.092, -.055), (.020, -.066), (.020, -.012), (.0, .014), (-.020, -.012), (-.020, -.066)]
    sh_F_plate(mb, P, -.020, -.004, col, .003)
    sh_F_plate(mb, [(-.074, -.082), (.074, -.082), (.080, -.073), (-.080, -.073)], -.0225, -.019, stripe, .001)
    soft(mb, (0, -.021, -.008), (.013, .006, .013), '#3E2C20', 2, 0, 7, 4)


O83_BOATS = (('#3E5E94', O83_IVORY), ('#5E8A6A', '#D9A648'), ('#C9A050', O83_BRICK), ('#8E8A9A', '#3E5E94'), ('#D8C49A', '#5E8A6A'))


def p_o83_turns(R):
    """Tavola dei turni: sopra il canale alto, sotto quello basso, in mezzo le due porte della chiusa. Una barchetta di legno per ogni barca che aspetta; un uncino e' vuoto."""
    mb = MB()
    w, h = .96, .78
    for i in range(4):
        box(mb, R, (0, -.014, -h/2+h*(i+.5)/4), (w-.04, .026, h/4-.004), ('#2F4676', '#2F4676', '#5488B4', '#5488B4')[i], 0, bev=.004)
    for s in (-1, 1):
        box(mb, R, (s*w/2, -.026, 0), (.065, .052, h+.08), O83_WD[1], 2, bev=.012)
        box(mb, R, (0, -.030, s*(h/2+.02)), (w+.10, .060, .070), O83_WD[0], 0, bev=.014)
        [sh_e_bolt(mb, s*w/2, -.052, z, .010) for z in (-h/2-.0+.02, h/2-.02)]
    for z0 in (-.29, .10):                                                                            # onde intagliate: due per livello
        for j in range(2):
            f = [(lerp(-w/2+.05, w/2-.05, i/40), -.0285, z0+.105*j+.010*math.sin(i*1.25+j)) for i in range(41)]
            sh_e_sweep(mb, f, .0038, '#B8D2D8' if z0 > 0 else '#4A6E94', 5)
    with put(mb, 0, -.030, 0):                                                                        # le due porte della chiusa, a punta contro la corrente
        for s in (-1, 1):
            seg(mb, R, (s*.40, -.012, -.030), (0, -.012, .050), (.050, .022), '#8E5C36', .006)
            for q in (.30, .62):
                sh_e_bolt(mb, s*lerp(.40, 0, q), -.024, lerp(-.030, .050, q), .007, BRASS)
    X = (-.31, 0., .31)
    k = 0
    for row, z in ((0, .255), (1, -.115)):
        for i, x in enumerate(X):
            tube(mb, [(x, -.026, z+.012), (x, -.058, z+.006), (x, -.068, z+.026)], .0055, .004, BRASS, 7, PLASTER, 3)
            if row == 0 and i == 1:
                continue
            with put(mb, x, -.034, z, 0, 0, R.uniform(-5, 5)):
                o83_token(mb, R, *O83_BOATS[k])
            k += 1
    return mb


def o83_log(m, R):
    sh_c_open_book(m, R, 0, 0, 0, 0, .17, .25)


def o83_signal(mb, R, z, col, core, lit):
    """Lanterna da segnale col vetro colorato: accesa o col suo coperchio di latta calato. Appesa in (0, 0, z)."""
    with put(mb, 0, 0, z):
        rod(mb, (0, 0, 0), (0, 0, -.075), .005, IRONC, n=7)
        turn(mb, [(.054, -.330, .6), (.074, -.328, .8), (.078, -.312, 1), (.062, -.292, .9)], BRASS, reg=PLASTER, n=20)
        turn(mb, [(.058, -.135, .7), (.080, -.128, 1), (.074, -.112, 1), (.044, -.088, 1), (.034, -.078, .9), (.014, -.072, 1), (0, -.070, 1)], BRASS, reg=PLASTER, n=20)
        P = ((.060, -.295, .75), (.071, -.25, .95), (.074, -.21, 1.1), (.071, -.17, .95), (.060, -.132, .75))
        if lit:
            with glow(mb, col):
                turn(mb, P, col, reg=PLASTER, n=20)
            with glow(mb, core):
                soft(mb, (0, -.060, -.245), (.050, .034, .075), core, 2, 0, 10, 8)
        else:
            o = getattr(mb, 'cls', None)
            mb.cls = GLAZE
            turn(mb, P, col, reg=PLASTER, n=20)
            mb.cls = o
            turn(mb, [(.079, -.262, .7), (.081, -.255, 1), (.081, -.130, 1)], '#8C9296', reg=PLASTER, n=20)   # coperchio calato a due terzi
        for i in range(4):
            a = math.pi/4+math.pi/2*i
            rod(mb, (.079*math.cos(a), .079*math.sin(a), -.315), (.081*math.cos(a), .081*math.sin(a), -.125), .0045, BRASS, n=6)


def p_o83_signals(R, w=1.0):
    """Asta dei segnali davanti alla finestra: azzurra accesa (passa), rossa coperta (aspetta). Schiena su y = 0, asta in z = 0."""
    mb = MB()
    for s in (-1, 1):
        tube(mb, [(s*w/2, -.02, .04), (s*w/2, -.10, .035), (s*w/2, -.155, 0)], .011, col=IRONC, n=8, reg=PLASTER, k=4)
        soft(mb, (s*(w/2+.05), -.155, -.020), (.040, .040, .040), BRASS, 2, 0, 10, 7)
    rod(mb, (-w/2-.05, -.155, 0), (w/2+.05, -.155, 0), .011, IRONC, n=10)
    for x, c, k, lit in ((-.24, '#5E9AE0', '#E4F2FF', True), (.24, '#B8402E', '#FFD0A0', False)):
        ring_rod(mb, (x, -.155, 0), .018, .005, IRONC, 14, 'x')
        with put(mb, x, -.155, 0):
            o83_signal(mb, R, -.012, c, k, lit)
    return mb


def p_o83_desk(R, L=1.20, d=.56, h=.78):
    """Banco del registro sotto la finestra: piano spesso, cassetto, carte arrotolate nel ripiano, libro aperto, inchiostro azzurro."""
    mb = MB()
    for j in range(3):
        box(mb, R, (0, -d*(j+.5)/3, h-.026), (L+R.uniform(-.015, .015), d/3-.005, .052), O83_PL[j], 0, bev=.012)
    for s in (-1, 1):
        for y in (-.06, -d+.06):
            with put(mb, s*(L/2-.075), y, 0):
                box(mb, R, (0, 0, h-.16), (.075, .075, .22), O83_WD[0], 2, bev=.010)
                turn(mb, [(.022, 0, .6), (.034, .015, .9), (.034, .05, 1), (.020, .085, .9), (.030, .17, 1), (.036, .27, 1), (.028, .39, 1), (.020, .45, .9), (.033, .475, 1), (.033, .52, 1)], O83_WD[1], reg=W_PAINT[1], n=14, sm=1)
        box(mb, R, (s*(L/2-.075), -d/2, h-.115), (.040, d-.18, .115), O83_WD[2], 1, bev=.006)
        box(mb, R, (s*(L/2-.075), -d/2, .135), (.045, d-.10, .050), O83_WD[2], 1, bev=.008)
    box(mb, R, (0, -.06, h-.115), (L-.20, .034, .115), O83_WD[2], 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*L*.215, -d+.045, h-.115), (L*.40, .040, .112), O83_WD[1], 0, bev=.010)
        soft(mb, (s*L*.215, -d+.012, h-.130), (.034, .030, .034), BRASS, 2, 0, 10, 7)
    for j in range(3):
        box(mb, R, (0, -.12-.16*j, .168), (L-.12, .150, .022), O83_PL[(j+1) % 4], 0, bev=.005)
    for i, (x, y, z, c) in enumerate(((-.05, -.15, .215, '#E2D4B4'), (.02, -.23, .215, '#D2BE92'), (-.02, -.31, .215, '#EADFC4'), (.0, -.19, .272, '#C9B288'), (.04, -.27, .272, '#E2D4B4'))):
        rod(mb, (x-.38, y, z), (x+.38, y, z), .034, c, n=14, reg=PLASTER)
        for q in (-.38, .38):
            rod(mb, (x+q-.004, y, z), (x+q+.004, y, z), .020, '#8E6A42', n=10)
        rod(mb, (x-.012, y, z), (x+.012, y, z), .0365, (O83_BLUE, O83_BRICK)[i % 2], n=14, reg=PLASTER)
    sh_c_inkwell(mb, .40, -.16, h, 1.05, '#5E7690', '#3A62A8')
    sh_c_feather(mb, R, (.40, -.16, h+.035), 160, 24, .27, .044)
    return mb


def p_o83_oilskin(R):
    """Accanto all'ingresso: cerata color ocra e sciarpa sull'attaccapanni fatto con un remo spezzato."""
    mb = MB()
    with put(mb, 0, -.040, 1.76, 0, 0, 90):
        turn(mb, [(0, -.62, .7), (.026, -.61, .9), (.024, .06, 1), (.021, .16, 1)], '#A8753E', reg=W_PAINT[1], n=14)
    sh_F_plate(mb, [(.14, 1.735), (.24, 1.690), (.52, 1.682), (.62, 1.705), (.60, 1.735), (.63, 1.775), (.54, 1.835), (.24, 1.830), (.14, 1.785)], -.052, -.028, '#B07C46', .008)
    for x in (.36, .42):
        sh_F_plate(mb, [(x-.012, 1.683), (x+.012, 1.683), (x+.012, 1.833), (x-.012, 1.833)], -.0545, -.0275, O83_BLUE, .002)
    for x in (-.42, -.12, .18, .46):
        rod(mb, (x, -.04, 1.752), (x, -.135, 1.785), .013, O83_WD[2], .011, 9, W_PAINT[1])
        soft(mb, (x, -.142, 1.770), (.036, .036, .036), O83_WD[1], 2, 0, 9, 7, W_PAINT[1])
    cloak(mb, R, -.27, 1.775, .62, 1.02, '#C08A3A')
    with put(mb, .18, -.145, 1.785):
        drape(mb, .15, .74, O83_BRICK, folds=2, amp=.016)
    for x in (.46,):                                                                                  # cappello di cerata
        with put(mb, x, -.10, 1.70, 0, 76):
            turn(mb, [(.165, -.012, .7), (.170, 0, 1), (.110, .020, 1), (.098, .030, .9), (.092, .085, 1), (.060, .118, 1), (0, .126, 1)], '#B07C34', reg=PLASTER, n=26, sm=1)
            turn(mb, [(.100, .026, .8), (.102, .032, 1), (.099, .050, 1)], O83_BLUE, reg=PLASTER, n=26)
    return mb


def p_o83_drip(R):
    """Vaschetta di rame con la grata di assicelle: raccoglie l'acqua di cerata e stivali."""
    mb = MB()
    turn_w, dd = 1.10, .40
    for s in (-1, 1):
        box(mb, R, (s*turn_w/2, -.24, .045), (.028, dd, .090), COPPER, 1, bev=.008)
        box(mb, R, (0, -.24+s*dd/2, .045), (turn_w+.028, .028, .090), COPPER, 0, bev=.008)
    box(mb, R, (0, -.24, .018), (turn_w, dd, .020), '#8A5438', 0, bev=.002)
    for i in range(9):
        box(mb, R, (lerp(-turn_w/2+.07, turn_w/2-.07, i/8), -.24, .058), (.062, dd-.05, .018), O83_PL[i % 4], 1, bev=.005)
    return mb


def p_o83_wainscot(R, w=3.00, h=1.42):
    """Tavolato blu notte dietro la panca: tiene lontano il freddo della pietra; mensolina in cima."""
    mb = MB()
    n = 15
    for i in range(n):
        box(mb, R, (-w/2+w*(i+.5)/n, -.030, h/2), (w/n-.006, .036, h), tuple_hex((O83_BLUE, '#3A5288', '#2F4474')[i*2 % 3], R.uniform(.92, 1.06)), 2, bev=.007)
    box(mb, R, (0, -.070, h+.012), (w+.08, .150, .036), O83_WD[1], 0, bev=.011)
    box(mb, R, (0, -.056, h-.050), (w+.02, .030, .075), O83_WD[0], 0, bev=.009)
    box(mb, R, (0, -.058, .06), (w, .026, .12), O83_WD[2], 0, bev=.008)
    return mb


def p_o83_delivery(R, L=1.02, w=.62):
    """Il carico appena sceso dalla barca: carrello basso con le ruote cerchiate e il timone alzato, due balle di stracci legate per la cartiera e una cima."""
    mb = MB()
    h = .30
    for j in range(5):
        box(mb, R, (0, -w/2+w*(j+.5)/5, h), (L+R.uniform(-.015, .015), w/5-.006, .040), O83_PL[j % 4], 0, bev=.009)
    for s in (-1, 1):
        box(mb, R, (0, s*(w/2-.07), h-.055), (L-.06, .070, .075), O83_WD[1], 0, bev=.012)
        box(mb, R, (s*(L/2-.17), 0, h-.115), (.075, w+.02, .070), O83_WD[2], 1, bev=.012)
        for q in (-1, 1):
            x, y = s*(L/2-.17), q*(w/2+.045)
            with put(mb, x, y, .150, 0, 90):
                turn(mb, [(0, -.026, .6), (.040, -.028, .8), (.046, -.022, .9), (.146, -.020, .9), (.146, .020, 1), (.046, .022, 1), (.040, .034, 1), (.018, .038, 1), (0, .040, 1)], O83_WD[(s+q) % 3], reg=W_PAINT[1], n=26)
            sh_e_sweep(mb, [(x+.148*math.cos(SH_E_TAU*i/30), y, .150+.148*math.sin(SH_E_TAU*i/30)) for i in range(30)], .014, IRONC, 6, True)
    seg(mb, R, (L/2+.01, 0, h-.03), (L/2+.30, 0, .98), (.050, .042), O83_WD[1], .010)
    rod(mb, (L/2+.30, -.19, .985), (L/2+.30, .19, .985), .017, '#8E5C36', n=12, reg=W_PAINT[1])
    box(mb, R, (L/2-.01, 0, h-.02), (.05, .14, .10), IRONC, 1, bev=.006)
    merge(mb, c37_lite(p_sh_paper_bale, R, .74, .50, .36, '#C2B294'), -.06, 0, h+.02, 3)
    merge(mb, c37_lite(p_sh_paper_bale, R, .56, .42, .30, '#93A0A8'), -.12, .02, h+.39, -9)
    return mb


def p_o83_logs(R, w=.86, h=.62):
    """Legnaia accanto alla stufa: ferri curvi, ceppi veri coi loro anelli."""
    mb = MB()
    for s in (-1, 1):
        for y in (-.05, -.35):
            tube(mb, [(s*(w/2-.10), y, .02), (s*(w/2-.02), y, .08), (s*w/2, y, .30), (s*w/2, y, h), (s*(w/2+.035), y, h+.05)], .013, col=IRONC, n=8, reg=PLASTER, k=4)
        rod(mb, (s*w/2, -.05, h*.55), (s*w/2, -.35, h*.55), .010, IRONC, n=8)
    for y in (-.05, -.35):
        rod(mb, (-w/2+.10, y, .035), (w/2-.10, y, .035), .013, IRONC, n=8)
    z, row = .10, 0
    while z < h-.02:
        n = 6-(row % 2)
        for i in range(n):
            r = R.uniform(.060, .070)
            x = (i-(n-1)/2)*.137
            c = R.choice(('#7E5C40', '#8E6A48', '#6E5038'))
            rod(mb, (x, -.03+R.uniform(-.015, .015), z), (x+R.uniform(-.01, .01), -.38+R.uniform(-.02, .02), z), r, c, r*.94, 11, W_PAINT[1])
            with put(mb, x, -.385, z, 0, 90):
                for q, col in ((.86, '#D9B27A'), (.56, '#C99C62'), (.28, '#B98850')):
                    turn(mb, [(r*q, .012+.002*(1-q), .95), (0, .014+.002*(1-q), 1)], col, reg=PLASTER, n=12)
        z += .118
        row += 1
    return mb


def o83_flag_beam(mb, R, a, b, s=.24, col=None):
    box(mb, R, tuple((p+q)/2 for p, q in zip(a, b)), tuple(max(s, abs(q-p)) for p, q in zip(a, b)), col or O83_WD[0], 0 if abs(b[0]-a[0]) > abs(b[1]-a[1]) else 1, bev=.032)


# ---------- oggetti da prendere
def o83_spyglass(m, Q):
    with put(m, -.15, 0, .030, 0, 0, 90):
        turn(m, [(0, 0, .5), (.018, 0, .9), (.022, .010, 1), (.018, .022, 1), (.017, .085, 1), (.021, .088, 1), (.021, .100, 1), (.021, .175, 1), (.025, .180, 1), (.025, .192, 1), (.026, .275, 1), (.030, .280, 1), (.030, .300, 1), (.024, .300, .5), (0, .292, .4)], BRASS, reg=PLASTER, n=20)
        turn(m, [(.0262, .196, .9), (.0270, .235, 1), (.0266, .272, .9)], '#2F4474', reg=PLASTER, n=20)


def o83_loose_token(m, Q):
    with put(m, 0, .03, .022, 0, -90):
        o83_token(m, Q, O83_BRICK, '#D9A648')


def o83_oiler(m, Q):
    turn(m, [(0, 0, .5), (.050, 0, .7), (.054, .010, 1), (.050, .050, 1), (.022, .085, 1), (.013, .095, 1), (.013, .110, .9), (0, .112, .9)], COPPER, reg=PLASTER, n=20, sm=1)
    tube(m, [(.02, 0, .085), (.055, 0, .125), (.115, 0, .165)], .006, .003, BRASS, 8, PLASTER, 4)
    tube(m, [(-.045, 0, .030), (-.085, 0, .045), (-.080, 0, .085), (-.030, 0, .082)], .005, col=BRASS, n=7, reg=PLASTER, k=4)


def o83_key(m, Q):
    """Chiave a T per i chiavistelli delle porte d'acqua."""
    rod(m, (0, 0, .012), (.20, 0, .012), .010, '#77757C', n=10)
    rod(m, (0, -.075, .014), (0, .075, .014), .013, '#7E4A2C', .013, 10, W_PAINT[1])
    box(m, Q, (.205, 0, .013), (.040, .034, .026), IRONC, 0, bev=.004)


def o83_nightcap(m, Q):
    o = getattr(m, 'cls', None)
    m.cls = CLOTH_
    turn(m, [(.105, 0, .7), (.112, .012, 1), (.112, .034, 1), (.102, .044, .8)], O83_BRICK, reg=PLASTER, n=22)
    tube(m, [(0, 0, .030), (.02, 0, .085), (.11, .01, .085), (.19, .02, .035), (.24, .03, .022)], .095, .012, O83_BLUE, 14, PLASTER, 5)
    soft(m, (.255, .03, .004), (.05, .05, .045), O83_IVORY, 2, .12, 10, 7)
    m.cls = o


def o83_rope(m, Q):
    for j in range(4):
        r = .125-.012*(j % 2)-.006*j
        sh_e_sweep(m, [(r*math.cos(SH_E_TAU*i/34), r*math.sin(SH_E_TAU*i/34), .014+.024*j) for i in range(34)], .0135, SH_E_HEMP, 6, True, .62, THATCH)
    sh_e_cord(m, [(.11, .02, .085), (.02, .05, .10), (-.05, -.02, .095), (-.12, -.06, .06), (-.17, -.10, .014)], .0125)


def o83_wood_duck(m, Q):
    """Galleggiante di riserva scolpito ad anatra: serve quando quello di rame va ribattuto."""
    soft(m, (0, 0, 0), (.20, .105, .085), '#8E6A44', 2.2, .02, 18, 10, W_PAINT[1])
    tube(m, [(.065, 0, .055), (.085, 0, .095), (.095, 0, .115)], .026, .022, '#3E5E7E', 10, PLASTER, 3)
    soft(m, (.100, 0, .100), (.062, .050, .050), '#3E5E7E', 2, 0, 12, 8)
    soft(m, (.140, 0, .112), (.040, .026, .014), '#D9A648', 2.4, 0, 8, 5)
    tube(m, [(-.08, 0, .050), (-.115, 0, .075), (-.13, 0, .095)], .020, .006, '#7A5836', 8, PLASTER, 3)
    for s in (-1, 1):
        soft(m, (-.01, s*.046, .030), (.120, .022, .042), '#A8845A', 2.2, .05, 12, 7)
        soft(m, (.112, s*.023, .128), (.008, .005, .008), '#2A2220', 2, 0, 6, 4)
    ring_rod(m, (0, 0, .092), .013, .003, BRASS, 12, 'y')


# oggetto, dove l'ha lasciato chi lo usava: x, y, quota cercata, giro, raggio d'appoggio
O83_THINGS = [('book', 'registro', o83_log, -3.10, 2.80, .78, 2, .10), ('instrument', 'cannocchiale', o83_spyglass, -2.98, 3.13, 1.03, 5, .03), ('toy', 'contrassegno', o83_loose_token, -2.72, 2.88, .78, 20, .05),
              ('tool', 'oliatore', o83_oiler, 3.38, -.35, .80, 150, .05), ('key', 'chiave_chiusa', o83_key, 3.38, .95, .80, 200, .05), ('coil', 'cima', o83_rope, 1.62, 2.80, .0, 30, .12),
              ('keepsake', 'anatra', o83_wood_duck, -1.05, -3.05, .98, 25, .05), ('tankard', 'tazza_blu', c37_mug('#4E6A9A'), -3.46, 2.98, .78, 60, .04)]


def o83_things(rm, Q):
    """Posa gli oggetti col raggio che cerca il piano (c37_props), ma coi nomi di questa stanza."""
    G = globals()
    p = G['prop']
    G['prop'] = lambda mb, kind, key, *a, **k: p(mb, kind, key.replace('c37_', 'o83_'), *a, **k)
    try:
        c37_props(rm, Q)
    finally:
        G['prop'] = p


def o83_ceiling(rm, R):
    """Solaio basso a sinistra su due travi, pozzo alto a destra col tetto di tavole: le travi traverse reggono i rinvii dell'argano."""
    X, Y, h, T, B = O83_X, O83_Y, O83_H, O83_TOP, O83_BAY
    m = rm.g['Ceiling']
    n = round(2*Y/.25)
    for i in range(n):
        y0, y1 = -Y+2*Y*i/n, -Y+2*Y*(i+1)/n
        c37_board(m, R, -X, B, y0+.004, y1-.004, h+.05, O83_PL[(i*3) % 4])
        c37_board(m, R, B, X, y0+.004, y1-.004, T+.05, O83_PL[(i*3+1) % 4])
    with tint(m, '#2E221A'):
        quad(m, [(-X, Y, h+.11), (B, Y, h+.11), (B, -Y, h+.11), (-X, -Y, h+.11)], PLASTER, .5)
        quad(m, [(B, Y, T+.11), (X, Y, T+.11), (X, -Y, T+.11), (B, -Y, T+.11)], PLASTER, .5)
    for i in range(9):                                                                                # travetti da muro a muro, sopra le travi maestre
        y = lerp(-Y+.25, Y-.25, i/8)
        for a, b in ((-X, -1.35), (-1.35, B)):
            box(m, R, ((a+b)/2, y, h-.035), (b-a, .115, .155), O83_WD[i % 4], 0, bev=.014)
        if i % 2 == 0:
            box(m, R, ((B+X)/2, y, T-.04), (X-B, .13, .17), O83_WD[(i+1) % 4], 0, bev=.016)
    for x in (-1.35, B):
        box(m, R, (x, 0, h-.235), (.25, 2*Y, .29), O83_WD[0], 1, bev=.036)
        for s in (-1, 1):
            curve_seg(rm.g['WallBack' if s > 0 else 'WallFront'], R, (x, s*(Y-.10), h-1.02), (x, s*(Y-.18), h-.52), (x, s*(Y-.72), h-.36), (.13, .14), O83_WD[1], 7)
    k = round((T-h)/.20)
    for j in range(k):                                                                                # assito fra solaio basso e pozzo
        box(m, R, (B, 0, h+.0+(T-h)*(j+.5)/k), (.045, 2*Y, (T-h)/k-.006), O83_PL[j % 4], 1, bev=.007)
    for y in (-2.1, -.7, .7, 2.1):
        box(m, R, (B+.055, y, (h+T)/2), (.07, .13, T-h), O83_WD[1], 2, bev=.014)
    for y in (-2.05, 1.30):                                                                           # due travi basse attraverso il pozzo
        box(m, R, ((B+X)/2, y, h+.03), (X-B, .20, .23), O83_WD[0], 0, bev=.028)
    box(m, R, (3.50, -.375, h+.005), (.17, 3.35, .17), O83_WD[1], 1, bev=.022)                         # trave dei rinvii dell'argano, fra le due


# ---------- la stanza
def sh_lock_keeper(R):
    """Il guardiano della chiusa: panca-letto e stufa a sinistra, paratoia e argano a destra, la porta sul canale in fondo."""
    rm = Room('sh_lock_keeper')
    X, Y, h, T, B = O83_X, O83_Y, O83_H, O83_TOP, O83_BAY
    b = rm.g['Base']
    F = wall_frames(-X, X, -Y, Y)
    room_box(rm, -X, X, -Y, Y, h)
    G = globals()
    px0, px1, py = O83_PIT
    parts = (rect_poly(-X, X, -Y, py), rect_poly(-X, px0, py, Y), rect_poly(px1, X, py, Y))
    for q in parts:
        fl_slabs(b, R, q, .54, ('#9A8E80', '#8C847C', '#A69A88', '#80797A', '#94887A'), .30, .014)
    for q in (rect_poly(-X-.14, X+.14, -Y-.14, py), rect_poly(-X-.14, px0, py, Y+.14), rect_poly(px1, X+.14, py, Y+.14)):
        under(b, q, '#4A423E', -.04)
    u = G['under']
    G['under'] = lambda *a, **k: None
    try:
        rim(rm, R, rect_poly(-X, X, -Y, Y), None, '#8E867E')
    finally:
        G['under'] = u
    # muri di conci: sopra il pozzo dell'argano salgono fino al tetto alto
    dx, dw, dh = O83_DOOR
    wd = (dx+X, 0, dw, dh, False)
    wl = (-2.98+X, 1.02, 1.02, 1.20, False)
    wf = (X+1.45, 1.00, 1.10, 1.22, False)
    wh = (Y-.55, 3.62, 1.50, .86, False)                                                              # finestra alta sopra l'argano (parete destra)
    fr = (X-.95, 0, 1.06, 2.28, False)
    st = G['C37_ST']
    G['C37_ST'] = O83_ST
    try:
        for g, parts_ in (('WallBack', ((0, X+B, h, [wd, wl]), (X+B, X-B, T, []))), ('WallLeft', ((0, 2*Y, h, []),)), ('WallRight', ((0, 2*Y, T, [wh]),)), ('WallFront', ((0, X-B, T, []), (X-B, X+B, h, [fr, wf])))):
            x, y, rz, W = F[g]
            m = rm.g[g]
            for t0, w, hh, H in parts_:
                with put(m, x, y, 0, rz), put(m, t0, 0, 0):
                    c37_wall(m, R, w, hh, [(q[0]-t0, *q[1:]) for q in H])
    finally:
        G['C37_ST'] = st
    old = G['c37_pane']
    try:
        for g, H, nx, sd, z in (('WallBack', wl, 3, 4, .46), ('WallFront', wf, 4, 6, .42), ('WallRight', wh, 5, 8, .10)):
            x, y, rz, W = F[g]
            m = rm.g[g]

            def pane(mb, H_, y_=.20, seed=.3, sd=sd, z=z):
                with put(mb, H_[0], y_, H_[1]):
                    o83_pane(mb, H_[2], H_[3], sd, z)
            G['c37_pane'] = pane
            with put(m, x, y, 0, rz):
                c37_window(m, R, H, nx)
    finally:
        G['c37_pane'] = old
    m = rm.g['WallBack']
    with put(m, F['WallBack'][0], Y, 0):                                                              # porta sul canale
        c37_reveal(m, R, (wd[0], 0, dw, dh, False), .12)
        for s in (-1, 1):
            box(m, R, (wd[0]+s*(dw/2+.09), -.05, dh/2+.02), (.19, .20, dh+.04), O83_WD[0], 2, bev=.024)
        box(m, R, (wd[0], -.055, dh+.12), (dw+.74, .23, .25), O83_WD[1], 0, bev=.030)
        box(m, R, (wd[0], .02, -.002), (dw, .30, .060), '#B0A496', 0, bev=.018)
        with put(m, wd[0], 0, 0):
            o83_outside(m, dw, dh)
    m = rm.g['WallFront']
    with put(m, *F['WallFront'][:2], 0, 180):
        door_in(m, R, fr[0], 1.06, 2.24, O83_BRICK, False, O83_WD[0])
    for g, y in (('WallBack', Y-.09), ('WallFront', -Y+.09)):                                         # catene e ritti d'angolo
        m = rm.g[g]
        box(m, R, ((B-X)/2, y, h-.06), (X+B, .20, .36), O83_WD[0], 0, bev=.024)
        box(m, R, ((B+X)/2, y, T-.06), (X-B, .20, .36), O83_WD[0], 0, bev=.024)
        box(m, R, (-X+.11, y, h/2-.1), (.21, .19, h-.2), O83_WD[1], 2, bev=.022)
        box(m, R, (X-.10, y, T/2-.1), (.20, .19, T-.2), O83_WD[1], 2, bev=.022)
        box(m, R, (B, y, (h+T)/2), (.22, .19, T-h+.3), O83_WD[1], 2, bev=.022)
    box(rm.g['WallLeft'], R, (-X+.09, 0, h-.06), (.20, 2*Y, .36), O83_WD[0], 1, bev=.024)
    box(rm.g['WallRight'], R, (X-.09, 0, T-.06), (.20, 2*Y, .36), O83_WD[0], 1, bev=.024)
    o83_ceiling(rm, R)
    # l'acqua: ante aperte contro il muro, sbarra, paratoia, campanella
    rm.put(p_o83_leaf(R, g=-1), dx-dw/2-.10, Y-.20, 187, .02, 'WallBack', False)
    rm.put(p_o83_leaf(R), dx+dw/2+.10, Y-.20, -8, .02, 'WallBack', False)
    rm.put(p_o83_bar(R, dw), dx, Y, 0, 0, 'WallBack', False)
    on_wall(rm, F, 'WallBack', p_o83_gate(R), 2.85+X, 0, 0)
    o83_bell_line(rm, R)
    # il lavoro: argano, barile, tavola dei turni
    on_wall(rm, F, 'WallRight', c37_lite(p_sh_sluice_winch, R, h-.075, keep=.70), Y-.30, out=.03)
    rm.put(c37_lite(p_sh_water_barrel, R, .34, .82), X-.45, -1.42, 200, solid=.9)
    on_wall(rm, F, 'WallRight', p_o83_turns(R), Y+2.22, 1.72, .05, False)
    on_wall(rm, F, 'WallBack', p_o83_desk(R), -2.98+X, out=.10)
    on_wall(rm, F, 'WallBack', p_o83_signals(R), -2.98+X, 2.17, .05, False)
    rm.put(p_stool(R, .19, .47, '#8A5A36'), -2.92, 2.18, 25)
    # la vita: stufa, legna, panca-letto, tavolino, carta, remi, funi
    on_wall(rm, F, 'WallLeft', c37_lite(p_sh_tile_stove, R, h), Y-2.38, out=.05)
    on_wall(rm, F, 'WallFront', p_o83_logs(R), X+2.72, out=.10)
    on_wall(rm, F, 'WallLeft', c37_lite(p_sh_padded_bench, R, 2.4), Y+.36, out=.05)
    rm.put(c37_lite(p_sh_kettle_table, R), -2.46, -.42, 90)
    rm.put(c37_lite(p_sh_plaid_stool, R), -2.52, -1.52, 30)
    on_wall(rm, F, 'WallLeft', p_sh_canal_map(R, 1.30, .96), Y+.42, 1.92, .05, False)
    on_wall(rm, F, 'WallLeft', c37_lite(p_sh_oar_wall, R, keep=.75), Y-.86, 2.72, .05, False)
    on_wall(rm, F, 'WallLeft', c37_lite(p_sh_rope_wall, R, keep=.70), Y+2.36, 2.28, .05, False)
    rm.put(p_o83_rug(R), -.62, -.28, 90, .004, solid=False)
    rm.put(p_o83_oilskin(R), 2.75, -Y+.05, 180, 0, 'WallFront', False)
    on_wall(rm, F, 'WallFront', p_o83_drip(R), X-2.75, out=.05, solid=False)
    rm.put(p_o83_wainscot(R), -X+.05, .42, 90, 0, 'WallLeft', False)
    rm.put(p_o83_delivery(R), 1.62, 1.62, 200)
    rm.box((2.15, -Y, 0), (3.35, -Y+.50, 1.2))
    on_wall(rm, F, 'WallFront', c37_lite(p_sh_feather_banner, R, .44, 1.15), X+.22, 2.72, .06, False)
    on_wall(rm, F, 'WallFront', c37_lite(p_sh_iron_chest, R), X+1.45, out=.30)
    rm.put(p_mat(R, 1.10, .66, '#A8874E', '#7E6238'), .95, -Y+.62, 0, .010, solid=False)
    # luci
    L = rm.light
    L('omni', (-X+1.02, -2.38, .66), '#FF8A3A', 1.15, 4.6, True)
    L('omni', (-2.46, -.02, .78), C37_GOLD, .55, 2.6)
    port_lights(rm, R, ((-.62, -.55, h-.36, .20), (2.75, -2.05, h-.06, .22), (2.70, 1.30, h-.06, .30)), .80, base=O83_BLUE)
    for g, t, z, e in (('WallLeft', Y-1.58, 2.22, .85), ('WallFront', X-.02, 2.02, .75)):
        on_wall(rm, F, g, c37_lite(p_sh_iron_lantern, R), t, z, .05, False)
        x, y, rz, _ = F[g]
        a = math.radians(rz)
        L('omni', (x+math.cos(a)*t+math.sin(a)*.50, y+math.sin(a)*t-math.cos(a)*.50, z-.24), C37_GOLD, e, 4.0)
    L('omni', (dx, Y-.55, 1.25), '#BFD8EE', .85, 3.6)
    # cose da toccare
    prop(b, 'boots', 'o83_guardiano', lambda m, Q: boots(m, Q, 0, 0, 0, '#6E4430', 0), 2.62, -Y+.32, .068, 172)
    prop(b, 'hat', 'o83_berretto', o83_nightcap, -3.52, 1.22, .60, 200)
    o83_things(rm, O83_THINGS)
    rm.exits += [dict(to='outside', at=[.95, 0, Y-.14])]
    rm.within = 0
    rm.ampia = True
    rm.info.update(size=[2*X, 2*Y, T], spawn=[.95, .05, Y-.95], cam='corner', sky=2.0)
    return rm


ROOMS.update(sh_lock_keeper=sh_lock_keeper)
THEME_OF.update(sh_lock_keeper='d42_wood')
FEW.update(sh_lock_keeper=12)
