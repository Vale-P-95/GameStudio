# Interni di Hollow Plains, le case a schiera del borgo: due stanze che si alternano dietro la ventina di porte (row_house).
# hp_row_parlour: soggiorno-cucina di una famiglia di sette. hp_row_workroom: casa-bottega della cappellaia che intreccia la paglia.
O80_X, O80_Y, O80_H = 3.60, 3.20, 2.70
O80_POPPY, O80_SAGE, O80_CREAM, O80_HONEY, O80_HON2 = '#C4442E', '#8BA078', '#F0E0BE', '#A9713C', ('#B07A42', '#A06C38', '#BC8850', '#986434')
O80_BLUE, O80_DARK, O80_DRK2, O80_GOLD = '#8DB4D2', '#5C3D2A', ('#6A4630', '#5E3E2A', '#74503A', '#553826'), '#E0B452'
O80_TINTS = ('#E0B452', '#C4442E', '#EBD59A', '#8BA078', '#C98F3C', '#6F8FA8')


# ---------- attrezzi di modellazione
def o80_loft(mb, pts, col, n=14, k=5, flat=1.):
    """Volume morbido lungo una curva: pts = (x, y, z, raggio); col = tinta o funzione(punto, u, v). Serve per animali, calze, maniche."""
    P = [Vector(p) for p in pts]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    C_ = []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]
        for j in range(k):
            t = j/k
            C_.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C_.append(P[-2])
    m = len(C_)
    A = [Vector(c[:3]) for c in C_]
    FR = []
    N = None
    for i in range(m):
        T = (A[min(i+1, m-1)]-A[max(i-1, 0)]).normalized()
        N = T.orthogonal().normalized() if N is None else (N-T*N.dot(T)).normalized()
        FR.append((N.copy(), T.cross(N)))

    def f(u, v):
        i = min(m-1, round(v*(m-1)))
        r = max(.0004, C_[i][3])
        a = 6.2832*u
        q = (FR[i][0]*math.cos(a)+FR[i][1]*math.sin(a))*r
        q.z *= flat
        return A[i]+q
    c_ = col if callable(col) else (lambda p, u, v: hx(col))
    o = getattr(mb, 't', None)
    mb.t = None
    sheet(mb, f, n, m-1, PLASTER, 1., lambda u, v: (.3+.2*abs(2*u-1), .3+.3*v))
    b = len(mb.c)-(n+1)*m
    for i in range(n+1):
        for j in range(m):
            p = f((i % n)/n, j/(m-1))
            i_ = (i % n)/n
            q = .80+.20*max(0, min(1, (p.z-A[j].z)/max(.001, C_[j][3])*.5+.5))
            mb.c[b+i*m+j] = tuple(e*q for e in c_(p, i_, j/(m-1)))
    mb.t = o


def o80_curled(mb, R, s, base, patch, mask, ear='flop', seed=0.):
    """Animale acciambellato, muso sulla coda: corpo ad arco, cosce, zampe, coda, testa con orecchie e occhi chiusi."""
    def col(p, u, v):
        return hx(patch) if n3((p.x*5/s+seed, p.y*5/s, p.z*5/s), 1.) > .12 else hx(base)
    with put(mb, 0, 0, 0, s=s):
        o80_loft(mb, [(.20*math.cos(a), .20*math.sin(a), .115+.02*math.sin(3.1*t), r) for t, a, r in ((i/8, math.radians(lerp(-62, 208, i/8)), (.03, .10, .132, .138, .132, .126, .122, .105, .06)[i]) for i in range(9))], col, 18, 4)
        soft(mb, (.17, -.10, .01), (.20, .24, .17), base, 2.2, .04, 16, 10)                            # coscia
        o80_loft(mb, [(.15, -.20, .03, .030), (.05, -.27, .030, .032), (-.05, -.27, .028, .034), (-.10, -.25, .026, .024)], lambda p, u, v: hx(mask), 10, 3)
        o80_loft(mb, [(-.24, -.02, .06, .040), (-.20, -.17, .036, .036), (-.10, -.225, .030, .036), (-.045, -.215, .028, .024)], lambda p, u, v: hx(mask) if v > .6 else hx(base), 10, 3)
        o80_loft(mb, [(.10, -.12, .10, .034), (.24, -.21, .05, .034), (.14, -.33, .035, .036), (-.04, -.35, .035, .030), (-.14, -.31, .04, .012)], lambda p, u, v: hx(patch) if v < .8 else hx(mask), 10, 4)
        with put(mb, -.105, -.115, .075, -28):                                                       # testa appoggiata sulle zampe
            soft(mb, (0, 0, 0), (.165, .17, .145), base, 2.2, .04, 18, 12)
            soft(mb, (0, -.095, .008), (.082 if ear == 'flop' else .068, .13 if ear == 'flop' else .07, .072), mask, 2.2, .03, 14, 9)
            soft(mb, (0, -.155 if ear == 'flop' else -.126, .046), (.034, .026, .024), '#7A4A3E', 2, 0, 9, 6)
            for q in (-1, 1):
                tube(mb, [(q*.030, -.079, .080), (q*.046, -.076, .074), (q*.060, -.062, .080)], .0042, col='#5A3B2C', n=5, reg=PLASTER, k=3)
                if ear == 'flop':
                    o80_loft(mb, [(q*.055, .02, .125, .022), (q*.092, .005, .105, .036), (q*.105, -.015, .055, .034), (q*.100, -.025, .02, .012)], lambda p, u, v: hx(patch), 10, 3)
                else:
                    o80_loft(mb, [(q*.048, .015, .115, .036), (q*.058, .012, .150, .024), (q*.066, .010, .185, .002)], lambda p, u, v: hx(patch), 10, 3)


def o80_tapestrip(mb, P, w, col, side=(0, 1, 0), d=.011):
    """Treccia di paglia piatta lungo i punti P: spiga a rilievo, bordi dentellati, visibile dalle due parti."""
    P = [Vector(p) for p in P]
    D = [0.]
    for a, b in zip(P, P[1:]):
        D.append(D[-1]+(b-a).length)
    L, m = D[-1], max(4, round(D[-1]/d))
    S = Vector(side).normalized()

    def at(t):
        q = t*L
        for i in range(len(P)-1):
            if q <= D[i+1]+1e-9:
                return P[i].lerp(P[i+1], (q-D[i])/max(1e-6, D[i+1]-D[i]))
        return P[-1]
    C_ = [at(j/m) for j in range(m+1)]
    c0 = hx(col)
    for sg in (1, -1):
        V, K = [], []
        for j, p in enumerate(C_):
            T = (C_[min(m, j+1)]-C_[max(0, j-1)]).normalized()
            N = T.cross(S)
            e = w/2*(1.+.16*(-1)**j)
            for i, x in enumerate((-1, 0, 1)):
                V.append(p+S*x*e+N*sg*(.0035+.0045*((j+i) % 2)))
                K.append(tuple(h*(.70 if (j+abs(x)) % 3 == 0 else 1. if (j+i) % 2 else .88) for h in c0))
        F = [(3*j+i, 3*j+i+1, 3*j+i+4, 3*j+i+3)[::-sg] for j in range(m) for i in range(2)]
        o = getattr(mb, 't', None)
        mb.t = None
        mb.add(V, F, [uv(PLASTER, .3+.1*(i % 3), .3+.01*(i % 40)) for i in range(len(V))], K, smooth=False)
        mb.t = o


def o80_plait(mb, P, r, col):
    """Treccia a tre capi tondi, da vicino."""
    P = [Vector(p) for p in P]
    N = []
    for a, b in zip(P, P[1:]):
        m = max(2, round((b-a).length/(r*1.1)))
        N += [a.lerp(b, i/m) for i in range(m)]
    N.append(P[-1])
    for k in range(3):
        Q = []
        for i, p in enumerate(N):
            T = (N[min(i+1, len(N)-1)]-N[max(i-1, 0)]).normalized()
            S = T.cross(Vector((0, 0, 1)))
            S = S.normalized() if S.length > .1 else Vector((1, 0, 0))
            U = S.cross(T)
            f = i*.85+2.0944*k
            Q.append(p+S*math.sin(f)*r*1.25+U*math.sin(2*f)*r*.55)
        tube(mb, Q, r*.72, col=tuple_hex(col, (.86, 1., 1.08)[k]), n=6, reg=PLASTER, k=1)


def o80_hat(mb, rb=.21, rc=.092, hc=.105, col=O80_GOLD, band=O80_POPPY, curl=.012, flat=.72, trim=None, n=30, rows=9):
    """Cappello di paglia, falda a z = 0: giri di treccia cuciti a spirale, fodera, nastro col fiocco, papaveri se richiesti."""
    Q = []
    for i in range(rows+1):
        t = i/rows
        Q.append((lerp(rb, rc, t), curl*(1-t)**2*2-.004*math.sin(math.pi*t)))
    for i in range(1, 6):
        Q.append((rc*(1-.06*i/5), hc*.86*i/5))
    for i in range(1, 5):
        t = i/4
        Q.append((rc*.94*max(0., math.cos(1.5708*t))**flat, hc*(.86+.14*math.sin(1.5708*t))))
    prof = []
    for i, (r, z) in enumerate(Q):                                                                   # ogni giro: gola scura e dorso chiaro
        prof.append((r, z, .74))
        if i < len(Q)-1:
            r1, z1 = Q[i+1]
            prof.append(((r*.45+r1*.55)*1.004, (z+z1)/2+.0035, 1.05 if i % 2 else .98))
    turn(mb, prof, col, reg=PLASTER, n=n)
    inn = [(r*.985, z-.005, .62 if r < rc*1.02 else .84) for r, z in Q][::-1]
    turn(mb, inn[::2]+[inn[-1], (rb*1.004, Q[0][1]+.001, .9)], col, reg=PLASTER, n=n)
    if band:
        turn(mb, [(rc*1.005, .006, .75), (rc*1.045, .012, 1), (rc*1.030, .034, 1), (rc*.99, .040, .75)], band, reg=PLASTER, n=n)
        for q in (-1, 1):
            with put(mb, rc*1.03, 0, .022, 90, 0, q*24):
                soft(mb, (q*.026, 0, -.016), (.052, .016, .032), band, 2.2, .05, 10, 6)
            o80_loft(mb, [(rc*1.05, q*.004, .020, .009), (rc*1.05+.035, q*.018, .012+curl*.3, .011), (rc*1.05+.075, q*.030, .012+curl*.5, .010)], band, 6, 3, .35)
    if trim:
        for a in (150, 185, 218):
            o80_poppy(mb, rc*1.10*math.cos(math.radians(a)), rc*1.10*math.sin(math.radians(a)), .038, .050, trim)


def o80_poppy(mb, x, y, z, s=.07, col=O80_POPPY):
    """Papavero: quattro petali a coppa e il cuore scuro."""
    for i in range(4):
        a = 1.5708*i+.3
        soft(mb, (x+.33*s*math.cos(a), y+.33*s*math.sin(a), z+.004*(i % 2)), (s*.80, s*.80, s*.26), tuple_hex(col, (1., 1.12)[i % 2]), 2, .12, 9, 5)
    soft(mb, (x, y, z+s*.16), (s*.26, s*.26, s*.20), '#5A3A34', 2, 0, 7, 5)


def o80_wall_poppy(mb, x, z, h, s=.10, lean=.03, y=-.055):
    """Papavero dipinto a rilievo leggero sulla calce: gambo, due foglie, corolla di profilo."""
    tube(mb, [(x, y, z), (x+lean*.4, y, z+h*.5), (x+lean, y, z+h)], .0055, col='#6F8A5C', n=5, reg=PLASTER, k=4)
    for q in (-1, 1):
        o80_loft(mb, [(x+lean*.3, y, z+h*.28, .003), (x+lean*.3+q*.030, y, z+h*.42, .011), (x+lean*.3+q*.050, y, z+h*.60, .001)], '#7E9A68', 6, 3)
    with put(mb, x+lean, y+.004, z+h, 0, 90):
        for i in range(4):
            a = 1.5708*i+.6
            soft(mb, (.30*s*math.cos(a), .30*s*math.sin(a), 0), (s*.72, s*.72, .012), tuple_hex(O80_POPPY, (.95, 1.10)[i % 2]), 2, .10, 10, 5)
        soft(mb, (0, 0, .006), (s*.28, s*.28, .012), '#6A443A', 2, 0, 8, 5)


def o80_cloth(mb, w, h, col, seed=0, stripe=None):
    """Panno a cavallo dell'asta (z = 0), due lembi con le pieghe."""
    f = lambda u, v: (lambda a: Vector((w*(u-.5)*(1-.05*abs(a)), (.018+.013*math.sin(u*13+seed)*abs(a))*math.copysign(1, a)*min(1, abs(a)*7), .016-h*abs(a)*(1+.04*math.sin(u*7+seed)))))(2*v-1)
    with tint(mb, col):
        both_sheet(mb, f, 14, 14, .005)
    if stripe:
        for q in (.80, .88):
            for sg in (-1, 1):
                tube(mb, [f(i/12, .5+sg*q/2)+Vector((0, sg*.007, 0)) for i in range(13)], .006, col=stripe, n=5, reg=PLASTER, k=1)


def o80_shirt(mb, w, h, col, seed=0):
    """Camiciola appesa per le spalle, con le maniche che pendono."""
    o80_cloth(mb, w, h, col, seed)
    for q in (-1, 1):
        o80_loft(mb, [(q*w*.46, 0, -.012, w*.12), (q*w*.60, .004, -h*.22, w*.11), (q*w*.66, .010, -h*.50, w*.10), (q*w*.665, .010, -h*.53, w*.085)], col, 10, 3)
    tube(mb, [(-w*.16, -.028, .005), (0, -.034, -.035), (w*.16, -.028, .005)], .009, col=tuple_hex(col, .82), n=6, reg=PLASTER, k=4)


def o80_sock(mb, x, L, col):
    """Calza stesa: gamba, tallone, punta."""
    o80_loft(mb, [(x, 0, .012, .020), (x, -.004, -.03, .036), (x, 0, -L*.62, .030), (x, .006, -L*.86, .034), (x, -.050, -L, .030), (x, -.105, -L*1.03, .022), (x, -.125, -L*1.03, .004)], lambda p, u, v: hx(col) if not .10 < v < .20 and v < .84 else hx(O80_CREAM), 10, 3)


# ---------- soffitti
def o80_vaulted(rm, R, x0, x1, y0, y1, h, n, col, cols, main=True):
    """Soggiorno: travetti fitti con voltine di gesso crema e un trave maestro su mensole."""
    m = rm.g['Ceiling']
    k = 9
    s = (x1-x0)/k
    for i in range(k):
        a = x0+s*i
        with tint(m, '#EAD6AE'):
            sheet(m, lambda u, v, a=a: Vector((a+s*u, lerp(y0, y1, v), h-.05+.125*math.sin(math.pi*u))), 10, 10, PLASTER, lambda u, v: .74+.26*math.sin(math.pi*u), lambda u, v: (.1+.5*u, .1+.8*v), flip=True)
        for y, fl in ((y0+.02, True), (y1-.02, False)):                                              # lunette: chiudono la voltina contro le pareti
            Q = [(a+s*j/10, h-.10+(.05+.135*math.sin(math.pi*j/10))) for j in range(11)]
            with tint(m, '#E4CFA4'):
                for (xa, za), (xb, zb) in zip(Q, Q[1:]):
                    V = [(xa, y, h-.12), (xb, y, h-.12), (xb, y, zb), (xa, y, za)]
                    quad(m, V[::-1] if fl else V, PLASTER, .86)
    for i in range(k+1):
        x = min(max(x0+s*i, x0+.06), x1-.06)
        box(m, R, (x, (y0+y1)/2, h-.075), (.125, y1-y0, .17), O80_HON2[i % 4], 1, bev=.022)
    box(m, R, ((x0+x1)/2, .30, h-.255), (x1-x0, .23, .22), col, 0, bev=.035)
    for q in (-1, 1):
        curve_seg(m, R, (q*(x1-.03), .30, h-.86), (q*(x1-.10), .30, h-.44), (q*(x1-.55), .30, h-.36), (.13, .14), col)
    box(m, R, ((x0+x1)/2, (y0+y1)/2, h+.115), (x1-x0+.1, y1-y0+.1, .03), '#8A6A48', 0, bev=.004)


def o80_marquetry(rm, R, x0, x1, y0, y1, h, n, col, cols, main=True):
    """Bottega: cassettoni di legno scuro col fondo a intarsio di paglia, spighe d'oro a raggi alterni."""
    m = rm.g['Ceiling']
    a, b = 5, 4
    sx, sy = (x1-x0)/a, (y1-y0)/b
    for i in range(a):
        for j in range(b):
            cx, cy = x0+sx*(i+.5), y0+sy*(j+.5)
            P = [(cx-sx/2, cy-sy/2), (cx, cy-sy/2), (cx+sx/2, cy-sy/2), (cx+sx/2, cy), (cx+sx/2, cy+sy/2), (cx, cy+sy/2), (cx-sx/2, cy+sy/2), (cx-sx/2, cy)]
            for k in range(8):
                p, q = P[k], P[(k+1) % 8]
                for t in range(4):                                                                   # ogni spicchio in quattro nastri di paglia
                    c = tuple_hex(('#D2A24A', '#B9863A')[(k+t+i+j) % 2], (1., 1.08, .94, 1.04)[t])
                    r0, r1 = t/4, (t+1)/4
                    L = lambda e, r: (lerp(cx, e[0], r), lerp(cy, e[1], r), h-.01)
                    with tint(m, c):
                        V = [L(p, r0), L(q, r0), L(q, r1), L(p, r1)]
                        quad(m, V if t else [V[0], V[2], V[3]][::1], PLASTER, .92)
            turn_c = O80_BLUE if (i+j) % 2 else O80_POPPY
            soft(m, (cx, cy, h-.035), (.15, .15, .04), turn_c, 2, .02, 14, 6)
    for i in range(a+1):
        x = min(max(x0+sx*i, x0+.06), x1-.06)
        box(m, R, (x, (y0+y1)/2, h-.085), (.15, y1-y0, .17), O80_DRK2[i % 4], 1, bev=.026)
    for j in range(b+1):
        y = min(max(y0+sy*j, y0+.06), y1-.06)
        box(m, R, ((x0+x1)/2, y, h-.075), (x1-x0, .12, .14), O80_DRK2[(j+1) % 4], 0, bev=.022)
    box(m, R, ((x0+x1)/2, (y0+y1)/2, h+.05), (x1-x0+.1, y1-y0+.1, .03), '#6A4A34', 0, bev=.004)


def o80_shell(name, R, ceil, **k):
    """Guscio di una casa a schiera: fianchi ciechi, porta e finestre sulla strada."""
    rm = Room(name)
    G = globals()
    old = G['beams_ceiling']
    G['beams_ceiling'] = ceil
    try:
        F = vale_room(rm, R, O80_X, O80_Y, O80_H, **k)
    finally:
        G['beams_ceiling'] = old
    return rm, F


# ---------- soggiorno: pezzi
def p_o80_hearth(R, w=1.80, d=.88, top=2.62):
    """Focolare di casa: zoccolo di sasso, spalle intonacate, architrave di miele, cappa bombata coi papaveri, paiolo alla catena, e il settimo piatto tenuto in caldo."""
    mb = MB()
    zf = .30
    with put(mb, -w/2, -d, 0), tint(mb, '#C9AC7C'):
        stone_field(mb, R, 0, w, 0, zf, .10, row=(.14, .16), wd=(.20, .38))
    for s in (-1, 1):
        with put(mb, s*w/2, -d if s > 0 else 0, 0, 90*s), tint(mb, '#C9AC7C'):
            stone_field(mb, R, 0, d, 0, zf, .08, row=(.14, .16), wd=(.20, .36))
    for i in range(5):
        box(mb, R, (lerp(-w/2, w/2, (i+.5)/5), -d/2-.03, zf+.02), (w/5-.008, d+.10, .07), ('#B79A72', '#C6A880', '#AC9068')[i % 3], 1, bev=.018)
    zf += .055
    for s in (-1, 1):
        soft(mb, (s*(w/2-.15), -.36, zf-.02), (.30, .72, 1.12), '#DDBF8E', 8, .03, 22, 12, dark=.74)
    with tint(mb, '#5A3E30'):
        quad(mb, [(-w/2+.2, -.05, zf), (w/2-.2, -.05, zf), (w/2-.2, -.05, 1.65), (-w/2+.2, -.05, 1.65)], PLASTER, .62)
    for j in range(5):                                                                               # mattoni refrattari del fondo
        for i in range(5):
            x = lerp(-.52, .52, (i+.5)/5)+(.06 if j % 2 else -.04)
            box(mb, R, (x, -.075, zf+.10+.155*j), (.195, .05, .140), R.choice(('#A05A3C', '#8E4E36', '#B26A46')), 0, bev=.012)
    curve_seg(mb, R, (-w/2-.10, -.76, 1.36), (0, -.79, 1.50), (w/2+.10, -.76, 1.36), (.20, .19), O80_HONEY, 8)
    for s in (-1, 1):
        curve_seg(mb, R, (s*(w/2-.10), -.70, .98), (s*(w/2-.08), -.76, 1.18), (s*(w/2-.02), -.78, 1.30), (.13, .12), O80_HONEY)
    box(mb, R, (0, -.80, 1.525), (w+.26, .30, .05), O80_HON2[2], 0, bev=.016)

    def hood(u, v):
        t = math.pi*(1+u)
        a, b = lerp(w/2-.02, .44, v**.72), lerp(.80, .42, v**.72)
        e = .50
        return Vector((a*math.copysign(abs(math.cos(t))**e, math.cos(t)), -b*abs(math.sin(t))**e, lerp(1.53, top, v)))
    with tint(mb, O80_CREAM):
        sheet(mb, hood, 34, 16, PLASTER, lambda u, v: .92+.10*n3((u*6, v*4, 0), 1.2), lambda u, v: (.05+.8*u, .05+.85*v))
    for q, r, c in ((.965, .020, O80_POPPY), (.045, .014, O80_SAGE)):
        tube(mb, [hood(i/34, q)*1.0+Vector((0, -.006, 0)) for i in range(35)], r, col=c, n=7, reg=PLASTER, k=1)
    for x, h, s, l in ((-.40, .30, .13, -.05), (-.20, .46, .16, .02), (.03, .34, .13, .03), (.24, .52, .17, .03), (.45, .28, .12, .05)):
        zc = 1.66+h*.5
        q = lambda z: lerp(.80, .42, max(0, min(1, (z-1.53)/(top-1.53)))**.72)
        al = -math.degrees(math.atan2(q(zc-h*.4)-q(zc+h*.4), h*.8))
        with put(mb, 0, -q(zc)*(1-.10*(abs(x)/.5)**2)-.012, zc, 0, al):
            o80_wall_poppy(mb, x*.80, -h*.5, h, s, l*.5, 0)
    with put(mb, 0, -.36, zf):                                                                       # il fuoco
        embers(mb, R, .62, .40, 38, .07, .9)
        for a, y, z in (((-.30, -.10, .05), (.26, .06, .07), 0), ((-.24, .10, .06), (.30, -.08, .09), 0), ((-.18, -.02, .13), (.22, .04, .15), 0)):
            log(mb, R, a, y, .042, wob=.15, seg=2)
        flame(mb, R, .34, .22, 4)
    log_iron(mb, R, (0, -.36, 1.50), (0, -.36, 1.06))
    ring_rod(mb, (0, -.36, .985), .165, .009, IRONC, 24, 'y')
    turn(mb, [(0, .70, .5), (.12, .705, .7), (.185, .775, .95), (.198, .85, 1), (.178, .925, .95), (.168, .945, .8), (.190, .965, 1.05), (.182, .975, 1), (.160, .965, .7), (.160, .925, .5), (0, .92, .6)], '#4E4A48', (0, -.36, 0), PLASTER, 30, sm=1)
    turn(mb, [(.158, .938, .9), (0, .946, 1)], '#C9803A', (0, -.36, 0), PLASTER, 20)
    for i in range(7):                                                                               # sette tazze, sette colori, sulla mensola
        x = lerp(-.78, .78, i/6)
        clay_mug(mb, R, x, -.83, 1.55, (O80_POPPY, '#E8C878', O80_SAGE, '#EFE3CA', '#B9673F', '#6F8FA8', '#D9925A')[i], 40+25*i, (1.15, 1.1, 1.05, .95, .88, .82, .72)[i])
    prop(mb, 'plate', 'o80_in_caldo', o80_warm_plate, w/2-.17, -d+.085, zf-.002, 20)
    turn(mb, [(0, 0, .6), (.075, 0, .7), (.098, .05, 1), (.088, .115, 1), (.046, .150, .9), (.050, .162, 1), (.018, .174, 1), (.020, .192, 1), (0, .196, 1)], COPPER, (-w/2+.17, -d+.10, zf), PLASTER, 22, sm=1)
    tube(mb, [(-w/2+.09, -d+.10, zf+.12), (-w/2+.17, -d+.10, zf+.27), (-w/2+.25, -d+.10, zf+.12)], .008, col=IRONC, n=6, reg=PLASTER)
    tube(mb, [(-w/2+.25, -d+.07, zf+.06), (-w/2+.30, -d+.05, zf+.09), (-w/2+.325, -d+.04, zf+.14)], .018, .010, COPPER, 8, PLASTER)
    return mb


def o80_warm_plate(m, Q):
    """Piatto coperto da una scodella capovolta e da un tovagliolo: la cena di chi torna tardi."""
    turn(m, [(0, .002, .6), (.07, 0, .7), (.112, .014, 1), (.108, .019, .95), (.07, .010, .8), (0, .010, .9)], '#E8C878', reg=PLASTER, n=26)
    turn(m, [(.092, .012, .8), (.090, .030, 1), (.070, .062, 1), (.036, .078, .9), (.036, .088, 1), (0, .088, .9)], O80_SAGE, reg=PLASTER, n=26, sm=1)
    f = lambda u, v: Vector((.21*(u-.5), .21*(v-.5), .094-.050*max(0, (max(abs(u-.5), abs(v-.5))-.17)/.33)**1.2+.004*math.sin(u*17+v*9)))
    with tint(m, O80_POPPY):
        both_sheet(m, f, 12, 12, .003)


def p_o80_stair(R, W=1.15, D=.95, H=2.60, z1=1.30):
    """Scala ripida chiusa in un armadio di assi: sei gradini, porticina verde salvia in cima, tacche delle altezze coi nastri e la cuccia nel sottoscala. Origine nell'angolo, la scala scende verso +X."""
    mb = MB()
    n, t, w = 6, .215, .80
    for i in range(n):                                                                               # gradini: l'ultimo in alto tocca la porta
        x = W+t*(n-i-.5)
        z = z1/n*(i+1)
        box(mb, R, (x-.01, -w/2-.03, z-.025), (t+.05, w, .05), O80_HON2[i % 4], 1, bev=.014)
        box(mb, R, (x+t/2-.02, -w/2-.03, z-.05-(z1/n-.05)/2), (.025, w-.06, z1/n-.05), O80_CREAM, 1, bev=.004)
        k = 3
        for j in range(k):                                                                           # tavolato del fianco, a scaletta sotto i gradini
            xx = x-t/2+t*(j+.5)/k
            box(mb, R, (xx, -w-.005, (z-.05)/2), (t/k-.005, .025, z-.05), tuple_hex(O80_SAGE, R.uniform(.92, 1.06)), 2, bev=.006)
    a, b = Vector((W+t*n+.03, -w-.03, .10)), Vector((W+.02, -w-.03, z1+.02))
    v = Vector((0, 0, .66))
    box(mb, R, (a.x, a.y, .52), (.085, .085, 1.04), O80_HONEY, 2, bev=.016)
    turn(mb, [(.036, 1.03, .8), (.055, 1.06, 1), (.060, 1.10, 1), (.040, 1.15, 1), (0, 1.165, 1)], O80_POPPY, (a.x, a.y, 0), PLASTER, 18, sm=1)
    rope(mb, a+Vector((0, 0, .84)), b+v, ROPE, .022, 12)
    for q in (.36, .70):
        p = a.lerp(b, q)
        rod(mb, (p.x, p.y, p.z), tuple(p+Vector((0, 0, .76 if q < .5 else .70))), .017, O80_HONEY, reg=W_PAINT[1])
    # l'armadio della scala
    k = 5
    for i in range(k):
        box(mb, R, (W*(i+.5)/k, -D+.02, (z1+.04+H)/2), (W/k-.006, .035, H-z1-.04), O80_HON2[i % 4], 2, bev=.010)
    for y, ww in ((-.045, .08), (-D+.055, .12)):
        box(mb, R, (W-.02, y, (z1+H)/2), (.035, ww, H-z1), O80_HON2[1], 2, bev=.008)
    box(mb, R, (W-.02, -D/2+.03, H-.05), (.045, D-.10, .12), O80_HON2[0], 1, bev=.010)
    for x, y in ((W-.03, -D+.03), (.05, -D+.03)):
        box(mb, R, (x, y, H/2), (.10, .10, H), O80_HONEY, 2, bev=.018)
    box(mb, R, (W/2, -D+.015, z1+.01), (W, .10, .12), O80_HONEY, 0, bev=.020)
    box(mb, R, (W/2, -D+.01, H-.03), (W+.06, .12, .10), O80_HONEY, 0, bev=.020)
    with put(mb, W+.004, -D/2+.045, z1, 90):                                                        # porticina
        dw, dh = .72, 1.17
        for i in range(4):
            box(mb, R, (lerp(-dw/2, dw/2, (i+.5)/4), 0, dh/2), (dw/4-.005, .035, dh), tuple_hex(O80_SAGE, (.92, 1., .96, 1.05)[i]), 2, bev=.010)
        for z in (.20, dh-.20):
            box(mb, R, (0, -.030, z), (dw-.05, .025, .09), tuple_hex(O80_SAGE, .84), 0, bev=.008)
            box(mb, R, (-dw/2+.15, -.046, z), (.27, .010, .035), IRONC, 0, bev=.003)
        seg(mb, R, (-dw/2+.08, -.028, .26), (dw/2-.08, -.028, dh-.26), (.08, .022), tuple_hex(O80_SAGE, .84), .008)
        ring_rod(mb, (dw/2-.09, -.050, .56), .036, .007, IRONC, 16, 'y')
        for q in (-1, 1):                                                                            # cuore intagliato
            soft(mb, (q*.018, -.020, dh-.140), (.052, .012, .050), '#6A4A36', 2, 0, 10, 6)
    # sottoscala: arco e cuccia
    x0, x1_, zs, r = .17, W-.17, .42, (W-.34)/2
    m_ = 12
    for i in range(m_):
        a0, a1 = lerp(x0, x1_, i/m_), lerp(x0, x1_, (i+1)/m_)
        c = (a0+a1)/2-W/2
        z = zs+math.sqrt(max(0, r*r-c*c))*.88
        box(mb, R, ((a0+a1)/2, -D+.03, (z+z1)/2), ((a1-a0)-.002, .035, z1-z), tuple_hex(O80_SAGE, (.95, 1.03)[i//2 % 2]), 2, bev=.004)
    for q in (.11, W-.11):
        box(mb, R, (q, -D+.03, z1/2), (.13, .035, z1), O80_SAGE, 2, bev=.008)
    P = [Vector((W/2+(r+.03)*math.cos(q), -D+.005, zs+(r+.03)*math.sin(q)*.88)) for q in (math.pi*i/12 for i in range(13))]
    for p, q in zip(P, P[1:]):
        seg(mb, R, p-(q-p)*.06, q+(q-p)*.06, (.075, .05), O80_HONEY, .012)
    for q in (-1, 1):
        box(mb, R, (W/2+q*(r+.03), -D+.005, zs/2), (.05, .075, zs), O80_HONEY, 2, bev=.012)
    with tint(mb, '#7A5A42'):
        quad(mb, [(0, -.04, 0), (W, -.04, 0), (W, -.04, z1), (0, -.04, z1)], PLASTER, .72)
        quad(mb, [(W-.01, -.04, 0), (W-.01, -D+.05, 0), (W-.01, -D+.05, z1), (W-.01, -.04, z1)], PLASTER, .66)
    with put(mb, W/2, -.56, .01):                                                                   # cuscinone e cane
        soft(mb, (0, 0, 0), (.86, .70, .15), O80_POPPY, 3, .05, 26, 9)
        tube(mb, [(.415*math.cos(6.2832*i/24), .335*math.sin(6.2832*i/24), .085) for i in range(25)], .014, col=O80_CREAM, n=6, reg=PLASTER, k=1)
        with put(mb, 0, .02, .115):
            o80_curled(mb, R, 1.12, '#C9925A', '#8E5A34', '#F0E2C6', 'flop', 3.)
    for z, c in ((.78, '#E8C878'), (.94, O80_POPPY), (1.08, O80_CREAM), (1.22, '#6F8FA8'), (1.46, O80_SAGE)):  # quanto sono cresciuti
        box(mb, R, (W-.03, -D-.024, z), (.105, .010, .012), '#6A4428', 0, bev=.002)
        tube(mb, [(W+.028, -D-.010, z+.006), (W+.040, -D-.035, z-.010), (W+.036, -D-.040, z-.070)], .008, .006, c, 6, PLASTER, 3)
    return mb


def p_o80_table(R, L=2.55, d=.92, h=.77):
    """Tavolo lungo per sette, coi piedi a cavalletto curvo e la guida a papaveri: ogni posto ha il suo piatto."""
    mb = MB()
    for i in range(4):
        box(mb, R, (R.uniform(-.015, .015), lerp(-d/2, d/2, (i+.5)/4), h-.035), (L, d/4-.006, .07), O80_HON2[i], 0, bev=.020)
    for s in (-1, 1):
        x = s*(L/2-.42)
        box(mb, R, (x, 0, .045), (.12, d-.12, .09), O80_HONEY, 1, bev=.028)
        for q in (-1, 1):
            curve_seg(mb, R, (x, q*.34, .06), (x, q*.05, .36), (x, q*.30, h-.08), (.09, .10), O80_HONEY)
        box(mb, R, (x, 0, h-.10), (.11, d-.14, .08), O80_HONEY, 1, bev=.020)
    box(mb, R, (0, 0, .36), (L-.70, .07, .13), O80_HONEY, 0, bev=.020)
    f = lambda u, v: (lambda q: Vector((q if abs(q) < L/2 else math.copysign(L/2+.012+.010*math.sin(v*15), q), .30*(v-.5), h+.006 if abs(q) < L/2 else h+.004-(abs(q)-L/2))))((L+.40)*(u-.5))
    for a, b, c in ((0, .10, O80_POPPY), (.10, .20, O80_CREAM), (.20, .80, O80_SAGE), (.80, .90, O80_CREAM), (.90, 1, O80_POPPY)):
        with tint(mb, c):
            both_sheet(mb, lambda u, v: f(u, lerp(a, b, v)), 48, 3, .003)
    S = ((-1.06, 0, '#B9673F'), (-.62, .30, '#E8C878'), (.02, .30, O80_SAGE), (.64, .30, '#EFE3CA'), (-.48, -.30, '#6F8FA8'), (.38, -.30, O80_POPPY))
    for i, (x, y, c) in enumerate(S):
        s = (.125, .120, .115, .110, .095, .090)[i]
        turn(mb, [(0, .002, .6), (s*.6, 0, .7), (s, .014, 1), (s*.96, .019, .95), (s*.6, .010, .8), (0, .010, .9)], c, (x, y, h+.008), PLASTER, 26)
        bowl(mb, x, y, h+.018, s*.66, tuple_hex(c, .9), '#C9803A' if i in (0, 2, 4) else None)
        spoon(mb, R, x+s+.035, y, h+.003, 90)
    turn(mb, [(0, 0, .6), (.13, 0, .7), (.175, .06, 1), (.170, .13, 1), (.180, .145, 1.05), (.155, .140, .7), (.140, .10, .5), (0, .10, .6)], '#D9925A', (.05, 0, h+.008), PLASTER, 30, sm=1)
    turn(mb, [(.150, .118, .9), (0, .124, 1)], '#C9803A', (.05, 0, h+.008), PLASTER, 22)
    rod(mb, (.02, .04, h+.12), (.20, .13, h+.27), .010, O80_HONEY, reg=W_PAINT[1])
    loaf(mb, R, -.40, -.02, h+.008, .32, 18)
    loaf(mb, R, .52, .02, h+.008, .22, 80, True)
    jug(mb, R, -.80, .06, h+.008, O80_POPPY, .24, 40)
    prop(mb, 'knife', 'o80_pane', lambda o, Q: knife(o, Q, 0, 0, 0), -.18, -.12, h+.010, 24)
    with put(mb, .90, 0, h+.008):                                                                   # mazzo di papaveri e spighe
        jar(mb, 0, 0, 0, '#6F8FA8', .17, .062, .62)
        for i in range(12):
            a, q = 2.4*i, .03+.012*i
            p = (q*math.cos(a), q*math.sin(a), .30+.02*(i % 4))
            tube(mb, [(0, 0, .14), (p[0]*.5, p[1]*.5, .22), p], .003, col='#7E9A58', n=5, reg=PLASTER, k=2)
            if i % 2:
                o80_poppy(mb, *p, .062)
            else:
                soft(mb, (p[0], p[1], p[2]-.01), (.020, .020, .075), O80_GOLD, 2, .1, 8, 6)
    return mb


def p_o80_highchair(R):
    """Seggiolone del piccolo: gambe svasate, vassoio con la pappa, cinghia di stoffa."""
    mb = MB()
    c = '#B98A52'
    for x in (-1, 1):
        for y in (-1, 1):
            rod(mb, (x*.21, y*.20, 0), (x*.145, y*.14, .56), .022, c, .019, 10, W_PAINT[1])
        rod(mb, (x*.185, -.175, .20), (x*.185, .175, .20), .013, c, n=8, reg=W_PAINT[1])
        rod(mb, (x*.145, .14, .56), (x*.165, .19, 1.00), .018, c, n=9, reg=W_PAINT[1])
        rod(mb, (x*.145, -.13, .56), (x*.155, -.13, .765), .014, c, n=8, reg=W_PAINT[1])
        seg(mb, R, (x*.160, .175, .775), (x*.160, -.27, .775), (.045, .025), c, .008)
    rod(mb, (-.19, -.18, .27), (.19, -.18, .27), .016, c, n=8, reg=W_PAINT[1])
    box(mb, R, (0, 0, .565), (.36, .34, .035), c, 0, bev=.012)
    soft(mb, (0, 0, .575), (.31, .29, .06), O80_SAGE, 4, .03, 18, 7)
    for i in range(4):
        rod(mb, (lerp(-.09, .09, i/3), .150, .58), (lerp(-.10, .10, i/3), .188, .95), .009, c, n=7, reg=W_PAINT[1])
    curve_seg(mb, R, (-.19, .192, .97), (0, .20, 1.06), (.19, .192, .97), (.07, .024), c, 6)
    box(mb, R, (0, -.24, .80), (.42, .22, .025), O80_HON2[2], 0, bev=.010)
    bowl(mb, -.05, -.24, .812, .062, O80_POPPY, '#E8D08C')
    spoon(mb, R, .11, -.24, .813, 70)
    return mb


def p_o80_keg_seat(R):
    """Barilotto segato a sgabello, col cuscino legato."""
    mb = p_barrel(R, .19, .42)
    soft(mb, (0, 0, .405), (.37, .37, .095), O80_POPPY, 3, .04, 22, 8)
    for a in (40, 220):
        q = math.radians(a)
        tube(mb, [(.17*math.cos(q), .17*math.sin(q), .43), (.200*math.cos(q), .200*math.sin(q), .40), (.205*math.cos(q+.1), .205*math.sin(q+.1), .30)], .009, col=O80_CREAM, n=6, reg=PLASTER, k=3)
    return mb


def o80_wheel(mb, x, y, z, r, h, col='#D9A640', a0=0, cut=0):
    """Forma di formaggio; cut = gradi dello spicchio mancante, la pasta chiara resta a vista."""
    with put(mb, x, y, z, a0):
        if not cut:
            turn(mb, [(0, 0, .6), (r*.96, 0, .7), (r*1.02, h*.12, .9), (r*1.04, h*.5, 1), (r*1.02, h*.88, 1), (r*.95, h, 1.05), (0, h*1.01, 1)], col, reg=PLASTER, n=28)
            return
        A = math.radians(360-cut)
        P = [(r*.96, 0), (r*1.02, h*.12), (r*1.04, h*.5), (r*1.02, h*.88), (r*.95, h), (0, h*1.01)]
        with tint(mb, col):
            sheet(mb, lambda u, v: (lambda p: Vector((p[0]*math.cos(A*u), p[0]*math.sin(A*u), p[1])))(P[min(5, round(v*5))]), 26, 5, PLASTER, 1., lambda u, v: (.2+.4*u, .2+.4*v))
        with tint(mb, '#F0D88E'):
            for e, s in ((0, 1), (A, -1)):
                V = [(q*math.cos(e), q*math.sin(e), zz) for q, zz in [(0, 0)]+P]
                mb.add(V, [tuple(range(7))[::s]], [uv(PLASTER, .3+q*.1, .4) for q in range(7)], [1.]*7, smooth=False)


def p_o80_pantry(R, w=1.62, H=2.16, d=.44):
    """Dispensa a muro: telaio sagomato, anta a graticcio spalancata e tendina, forme di formaggio, conserve col cappuccio di stoffa, uova, salami appesi."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -d/2, H/2), (.07, d, H), O80_HONEY, 2, bev=.016)
    for i in range(6):
        box(mb, R, (lerp(-w/2, w/2, (i+.5)/6), -.02, H/2), (w/6-.006, .03, H-.06), tuple_hex(O80_SAGE, (.86, .94, .90)[i % 3]), 2, bev=.006)
    Z = (.10, .60, 1.02, 1.44)
    for z in Z:
        box(mb, R, (0, -d/2+.01, z), (w-.12, d-.04, .045), O80_HON2[2], 0, bev=.010)
    box(mb, R, (0, -d/2, H+.02), (w+.12, d+.10, .08), O80_HONEY, 0, bev=.026)
    curve_seg(mb, R, (-w/2+.06, -d-.01, H-.12), (0, -d-.01, H+.02), (w/2-.06, -d-.01, H-.12), (.05, .10), O80_HONEY, 8)
    # ripiano alto: cestelli e mele cotogne; appesi salami e cipolle
    for x, c, L in ((-.52, '#9A4A34', .26), (-.40, '#A85A3C', .31), (-.29, '#8E4232', .24)):
        rod(mb, (x, -.26, H-.03), (x, -.26, H-.12), .004, ROPE, n=5)
        soft(mb, (x, -.26, H-.12-L), (.060, .060, L), c, 2.4, .08, 12, 10)
        for q in (.3, .55, .8):
            ring_rod(mb, (x, -.26, H-.12-L*q), .031, .0035, ROPE, 12)
    braid(mb, R, .58, -.26, H-.06, '#D0A06A', .50, .075)
    braid(mb, R, .43, -.27, H-.06, '#B0654E', .44, .070)
    bowl(mb, .06, -.23, Z[3]+.022, .155, '#B98A56')
    for i in range(9):
        a, q = 2.4*i, .032*math.sqrt(i)
        soft(mb, (.06+q*math.cos(a), -.23+q*math.sin(a), Z[3]+.075+.018*(i < 3)), (.046, .046, .060), ('#F0E2CA', '#E3C6A0')[i % 2], 2, 0, 10, 8)
    # formaggi
    o80_wheel(mb, -.52, -.23, Z[2]+.022, .155, .10, '#D9A640')
    o80_wheel(mb, -.51, -.23, Z[2]+.126, .135, .09, '#E6C36A', 200, 62)
    o80_wheel(mb, -.18, -.24, Z[2]+.022, .140, .15, '#B5472F', 210, 55)
    o80_wheel(mb, .12, -.22, Z[2]+.022, .115, .08, '#EADFC4')
    o80_wheel(mb, .12, -.22, Z[2]+.106, .110, .08, '#E4D4AE')
    prop(mb, 'box', 'o80_formaggio', lambda m, Q: o80_wheel(m, 0, 0, 0, .085, .06, '#E0B24A', 0, 0), .37, -.25, Z[2]+.022, 0)
    o80_wheel(mb, .60, -.22, Z[2]+.022, .105, .20, '#C9963E')
    # conserve
    K = (('#B8392C', O80_CREAM), ('#D98A2E', O80_SAGE), ('#7E9A4A', O80_POPPY), ('#8E3A4A', '#E8C878'), ('#E0B03E', '#6F8FA8'))
    for i in range(8):
        x = lerp(-.66, .66, i/7)
        c, cap = K[(i*3) % 5]
        s = 1.+.18*(i % 3 == 1)
        for y in ((-.15, -.32) if i % 2 == 0 else (-.27,)):
            turn(mb, [(0, 0, .6), (.052*s, 0, .7), (.058*s, .015, 1), (.058*s, .125*s, 1), (.044*s, .148*s, .9), (.044*s, .16*s, 1)], c, (x, y, Z[1]+.022), PLASTER, 18)
            turn(mb, [(.062*s, .140*s, .75), (.049*s, .158*s, 1), (.050*s, .176*s, 1), (0, .186*s, 1.05)], cap, (x, y, Z[1]+.022), PLASTER, 18, wob=.05)
    prop(mb, 'jar', 'o80_conserva', lambda m, Q: (turn(m, [(0, 0, .6), (.055, 0, .7), (.062, .015, 1), (.062, .13, 1), (.046, .152, .9), (.046, .165, 1)], '#C4442E', reg=PLASTER, n=20), turn(m, [(.066, .145, .75), (.052, .165, 1), (.053, .182, 1), (0, .192, 1.05)], O80_CREAM, reg=PLASTER, n=20)), .24, -.36, Z[1]+.022)
    # basso: orci e patate
    crock(mb, R, -.55, -.24, Z[0]+.022, 1.45, '#B9673F')
    crock(mb, R, -.22, -.22, Z[0]+.022, 1.25, O80_SAGE)
    reed_basket(mb, R, 'bowl', .18, -.24, Z[0]+.022, .95)
    for i in range(11):
        a, q = 2.4*i, .035*math.sqrt(i)
        soft(mb, (.18+q*math.cos(a), -.24+q*math.sin(a), Z[0]+.075+.03*(i < 4)), (.080, .062, .055), ('#C9A066', '#B98C54')[i % 2], 2.2, .15, 9, 7)
    crock(mb, R, .57, -.24, Z[0]+.022, 1.55, '#8E5A3E')
    rod(mb, (-w/2+.08, -d+.03, .545), (w/2-.08, -d+.03, .545), .008, BRASS, n=7)                    # tendina a papavero, scostata davanti agli orci
    for s in (1,):
        f = lambda u, v: Vector((s*lerp(.32, .72, u), -d+.03-.020*math.sin(u*34+v), .55-.40*v))
        with tint(mb, O80_POPPY):
            both_sheet(mb, f, 34, 8, .003)
    for s in (-1,):                                                                                  # una sola anta a graticcio: dall'altro lato c'e' la cuccia del cane
        with put(mb, s*(w/2-.02), -d-.015, 0, 0):
            with put(mb, 0, 0, 0, -s*18):
                q = s*.36
                for x in (.03, .69):
                    box(mb, R, (s*x, 0, 1.13), (.06, .035, H-.22), O80_SAGE, 2, bev=.010)
                for z in (.12, 1.13, H-.02):
                    box(mb, R, (q, 0, z), (.70, .035, .075), O80_SAGE, 0, bev=.010)
                for z0, z1 in ((.16, 1.09), (1.17, H-.06)):
                    for i in range(-4, 7):
                        for e in (-1, 1):
                            xa, za, xb, zb = .06, z0+(z1-z0)*i/6, .66, z0+(z1-z0)*i/6+.60
                            t0, t1 = max(0, (z0-za)/.60), min(1, (z1-za)/.60)
                            if t1-t0 < .08:
                                continue
                            pa, pb = (lerp(xa, xb, t0), lerp(za, zb, t0)), (lerp(xa, xb, t1), lerp(za, zb, t1))
                            if e < 0:
                                pa, pb = (.72-pa[0], pa[1]), (.72-pb[0], pb[1])
                            seg(mb, R, (s*pa[0], .004*e, pa[1]), (s*pb[0], .004*e, pb[1]), (.016, .010), tuple_hex(O80_SAGE, 1.08), .002)
                soft(mb, (s*.66, -.035, 1.02), (.035, .035, .035), BRASS, 2, 0, 9, 7)
    return mb


def p_o80_airer(R, L=1.75, D=.50, drop=.42):
    """Stendino a carrucola sopra il focolare: sette misure di panni della stessa famiglia. Origine al soffitto."""
    mb = MB()
    z = -drop
    for s in (-1, 1):
        box(mb, R, (s*L/2, 0, z), (.045, D+.08, .055), O80_HONEY, 1, bev=.012)
        for q in (-1, 1):
            rod(mb, (s*L/2, q*D/2, z+.02), (s*L/2, 0, z+.24), .006, ROPE, n=5)
        tube(mb, [(s*L/2, 0, z+.24), (s*L/2, 0, -.10), (s*L/2, 0, -.06)], .008, col=ROPE, n=6, reg=PLASTER)
        turn_y_at(mb, (s*L/2, -.02, -.055), .045, .035, '#8E6238')
        box(mb, R, (s*L/2, 0, -.012), (.06, .08, .05), IRONC, 0, bev=.008)
    for y in (-D/2, 0, D/2):
        rod(mb, (-L/2-.05, y, z+.012), (L/2+.05, y, z+.012), .014, '#C49A60', n=10, reg=W_PAINT[1])
    o = getattr(mb, 'cls', None)
    mb.cls = CLOTH_
    zz = z+.026
    with put(mb, -.54, -D/2, zz):
        o80_shirt(mb, .42, .46, O80_CREAM, 1)
    with put(mb, .07, -D/2, zz):
        o80_shirt(mb, .32, .37, O80_POPPY, 2)
    with put(mb, .56, -D/2, zz):
        o80_shirt(mb, .23, .27, '#E8C878', 3)
    with put(mb, -.45, 0, zz):
        o80_cloth(mb, .62, .50, O80_SAGE, 4, O80_CREAM)
    for i, (c, l) in enumerate(((O80_POPPY, .30), (O80_POPPY, .30), ('#6F8FA8', .23), ('#6F8FA8', .23), ('#E8C878', .17), ('#E8C878', .17))):
        with put(mb, 0, 0, zz):
            o80_sock(mb, .08+.13*i, l, c)
    with put(mb, -.36, D/2, zz):
        o80_cloth(mb, .80, .44, '#EADFC4', 6, O80_POPPY)
    with put(mb, .38, D/2, zz):
        o80_cloth(mb, .44, .48, '#6F8FA8', 7, O80_CREAM)
    mb.cls = o
    return mb


def p_o80_clogs(R, w=1.72):
    """Panca d'ingresso con sette posti per gli zoccoli, dal piu' grande al piu' piccolo: un posto e' vuoto."""
    mb = MB()
    d, h = .36, .44
    box(mb, R, (0, -d/2, h-.02), (w, d, .05), O80_HON2[0], 0, bev=.016)
    box(mb, R, (0, -d/2, .05), (w-.06, d-.03, .035), O80_HON2[1], 0, bev=.010)
    for i in range(8):
        box(mb, R, (lerp(-w/2+.025, w/2-.025, i/7), -d/2, h/2), (.030, d-.03, h-.05), O80_SAGE, 2, bev=.008)
    for i in range(7):
        x = lerp(-w/2, w/2, (i+.5)/7)
        s = lerp(1.08, .52, i/6)
        if i == 1:                                                                                   # manca il paio della sorella grande: e' ancora nei campi
            continue
        c = ('#D9A95E', '#B9673F', '#C98F4A', O80_POPPY, '#D9A95E', '#6F8FA8', '#E8C878')[i]
        for q in (-1, 1):
            with put(mb, x+q*.047*s, -d/2-.02, .068, R.uniform(-5, 5), s=s):
                soft(mb, (0, 0, 0), (.080, .25, .085), c, 2.6, .03, 12, 8, W_PAINT[1])
                soft(mb, (0, -.115, .022), (.046, .070, .056), c, 2, .03, 9, 7, W_PAINT[1])
                soft(mb, (0, .052, .058), (.054, .110, .034), '#7A5236', 2.4, 0, 10, 6)
    return mb


def p_o80_sink(R, w=1.02, d=.52, h=.84):
    """Acquaio di pietra sotto la finestra del cortile: vasca scavata, secchio, tenda a papavero, scolapiatti."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.05), -d/2, h/2-.06), (.09, d-.06, h-.12), O80_HONEY, 2, bev=.016)
    f = lambda u, v: Vector(((w-.20)*(u-.5), -d+.06-.022*math.sin(u*44), h-.16-(h-.22)*v))
    with tint(mb, O80_POPPY):
        both_sheet(mb, f, 46, 5, .004)
    for y, dd in ((-d+.035, .07), (-.035, .07)):
        box(mb, R, (0, y, h-.075), (w, dd, .17), '#C2B49C', 0, bev=.024)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.10), -d/2, h-.075), (.20, d-.10, .17), '#B8A98F', 1, bev=.024)
    box(mb, R, (0, -d/2, h-.13), (w-.2, d-.1, .05), '#A6977E', 0, bev=.006)
    with tint(mb, '#A9C6C4'):
        quad(mb, [(-w/2+.20, -d+.07, h-.055), (w/2-.20, -d+.07, h-.055), (w/2-.20, -.07, h-.055), (-w/2+.20, -.07, h-.055)], PLASTER, 1.)
    for i, c in enumerate(('#E8C878', O80_SAGE, O80_CREAM)):                                         # piatti a scolare
        with put(mb, w/2-.10, -.17-.07*i, h+.115, 0, 78):
            turn(mb, [(0, -.004, .7), (.07, -.006, .8), (.110, .006, 1), (.105, .012, 1), (.065, .004, .85), (0, .004, .9)], c, reg=PLASTER, n=24)
    for y in (-.10, -.38):
        rod(mb, (w/2-.19, y, h+.03), (w/2-.02, y, h+.03), .007, '#B98A52', n=7, reg=W_PAINT[1])
    merge(mb, p_bucket(R, .13, .24, '#A9C6C4'), -w/2+.17, -.24, h+.01)
    return mb


def o80_slate(m, Q):
    """Lavagnetta dei compiti: un mulino e il sole disegnati col gesso."""
    box(m, Q, (0, 0, .008), (.33, .25, .010), '#4E5A5E', 0, bev=.002)
    for s in (-1, 1):
        box(m, Q, (s*.170, 0, .010), (.022, .27, .018), O80_HON2[2], 1, bev=.004)
        box(m, Q, (0, s*.130, .010), (.36, .022, .018), O80_HON2[2], 0, bev=.004)
    z = .0145
    T = lambda P, c='#EFE9DA': tube(m, [(x, y, z) for x, y in P], .0022, col=c, n=4, reg=PLASTER, k=2)
    T([(-.09, -.09), (-.07, .02), (-.03, .02), (-.01, -.09), (-.09, -.09)])
    for a in (20, 110, 200, 290):
        q = math.radians(a)
        T([(-.05, .03), (-.05+.075*math.cos(q), .03+.075*math.sin(q))])
    T([(.09+.026*math.cos(.6283*i), .06+.026*math.sin(.6283*i)) for i in range(11)], '#F0D070')
    T([(.02, -.09), (.06, -.055), (.10, -.088), (.15, -.05)], '#A9C48C')


def o80_horse(m, Q):
    """Cavallino di legno sulle ruote, tirato da una cordicella."""
    soft(m, (0, 0, .085), (.17, .065, .075), O80_POPPY, 2.6, .02, 16, 9)
    o80_loft(m, [(.055, 0, .125, .030), (.085, 0, .165, .024), (.105, 0, .195, .024), (.140, 0, .180, .015), (.150, 0, .174, .006)], O80_POPPY, 10, 3)
    for x in (-.055, .055):
        for y in (-.022, .022):
            rod(m, (x, y, .030), (x, y, .10), .010, tuple_hex(O80_POPPY, .85), n=7)
        for y in (-.045, .045):
            turn_y_at(m, (x, y+.006, .026), .026, .012, '#E8C878')
    box(m, Q, (0, 0, .034), (.19, .075, .014), O80_HON2[2], 0, bev=.004)
    tube(m, [(-.080, 0, .14), (-.105, 0, .12), (-.112, 0, .075)], .011, .004, '#EFE0BC', 7, PLASTER)
    for i in range(5):
        soft(m, (.050+.013*i, 0, .150+.013*i), (.018, .020, .028), '#EFE0BC', 2, .1, 7, 5)
    tube(m, [(.095, 0, .036), (.17, .02, .006), (.24, -.02, .005), (.30, .02, .005)], .003, col=ROPE, n=5, reg=PLASTER)


def o80_doll(m, Q):
    """Bambola di pezza con la gonna a papavero e le trecce di lana."""
    turn(m, [(0, 0, .5), (.075, 0, .7), (.080, .012, 1), (.040, .10, 1), (.028, .135, .9), (0, .14, .9)], O80_POPPY, reg=PLASTER, n=18, wob=.10)
    soft(m, (0, 0, .125), (.070, .066, .072), '#EBCFA8', 2, 0, 14, 10)
    soft(m, (0, .008, .148), (.078, .068, .056), '#A8662E', 2, .06, 14, 8)
    for s in (-1, 1):
        o80_loft(m, [(s*.030, 0, .112, .011), (s*.062, -.020, .085, .010), (s*.070, -.040, .062, .009)], '#E8C878', 8, 3)
        tube(m, [(s*.036, 0, .150), (s*.050, -.012, .120), (s*.048, -.018, .092)], .009, .006, '#A8662E', 7, PLASTER)


def p_o80_kids(R):
    """Angolo dei compiti: tavolino basso con lavagna, gessi e pallottoliere, due sgabellini."""
    mb = MB()
    w, d, h = .92, .54, .50
    for i in range(3):
        box(mb, R, (0, lerp(-d/2, d/2, (i+.5)/3), h-.02), (w, d/3-.005, .04), O80_HON2[i], 0, bev=.012)
    for x in (-1, 1):
        for y in (-1, 1):
            rod(mb, (x*(w/2-.05), y*(d/2-.05), 0), (x*(w/2-.11), y*(d/2-.09), h-.03), .028, O80_SAGE, .024, 10, W_PAINT[1])
    prop(mb, 'chart', 'o80_lavagna', o80_slate, -.20, -.07, h+.001, 8)
    for i, c in enumerate(('#F4EDE0', '#E8C878', '#D98A7A', '#A9C48C')):
        rod(mb, (-.02+.022*i, -.20, h+.007), (.02+.022*i, -.14, h+.007), .0065, c, n=7)
    with put(mb, .27, .10, h, -14):                                                                  # pallottoliere
        for s in (-1, 1):
            box(mb, R, (s*.135, 0, .11), (.022, .035, .22), O80_HONEY, 2, bev=.005)
        box(mb, R, (0, 0, .222), (.31, .035, .020), O80_HONEY, 0, bev=.005)
        box(mb, R, (0, 0, .012), (.34, .10, .024), O80_HONEY, 0, bev=.006)
        for j, c in enumerate((O80_POPPY, '#E8C878', O80_SAGE, '#6F8FA8')):
            z = .055+.042*j
            rod(mb, (-.13, 0, z), (.13, 0, z), .003, IRONC, n=5)
            for i in range(6):
                x = -.105+.030*i+(.055 if i > (2, 4, 1, 3)[j] else 0)
                turn_y_at(mb, (x, .011, z), .017, .022, c)
    return mb


def o80_blocks(m, Q):
    """Cubi di legno impilati a fare una torre col tetto."""
    for x, y, z, a, c in ((-.045, 0, 0, 4, '#E8C878'), (.045, .004, 0, -7, O80_SAGE), (0, .080, 0, 12, '#6F8FA8'), (0, .006, .074, 9, O80_POPPY)):
        with put(m, x, y, z, a):
            box(m, Q, (0, 0, .037), (.072, .072, .072), c, 0, bev=.008)
    turn(m, [(.054, .148, .7), (.054, .154, 1), (0, .215, 1)], O80_CREAM, (0, .006, 0), PLASTER, 4)


def hp_row_parlour(R):
    """Casa a schiera di una famiglia di sette. Si mangia: sei posti sono pieni, il settimo piatto sta in caldo sul focolare, manca un paio di zoccoli e un gancio e' vuoto. La figlia grande e' ancora nei campi."""
    X, Y, h = O80_X, O80_Y, O80_H
    rm, F = o80_shell('hp_row_parlour', R, o80_vaulted,
                      doors=[('WallFront', X+2.40, '#3F8F86', O80_HONEY, 'outside')],
                      wins=[('WallFront', 1.2, .98, .92, .98, O80_HONEY), ('WallFront', 3.6, .98, .92, .98, O80_HONEY), ('WallBack', 3.6, 1.20, .66, .78, O80_HONEY)],
                      wood='#94602F', cols={'*': '#F3E2BC'}, foot='#CDB084', dado=.40, floor='slab', fcol=('#C9A878', '#BD9868', '#D3B488', '#B58E62', '#C6A070'), ext='#A9947A')
    on_wall(rm, F, 'WallBack', p_o80_stair(R), 0, solid=False)
    rm.box((-X, Y-.97, 0), (-X+1.17, Y, 2.6))
    for i in range(6):
        x = -X+1.15+.215*(5-i)
        rm.box((x, Y-.86, 0), (x+.235, Y, 1.30/6*(i+1)))
    rm.box((-X+1.15, Y-.88, 0), (-X+2.50, Y-.80, 1.1))
    hx_ = 1.62
    on_wall(rm, F, 'WallBack', p_o80_hearth(R), X+hx_, out=.05)
    rm.light('omni', (hx_, Y-1.55, .90), '#FF9040', 1.15, 5.2, True)
    on_wall(rm, F, 'WallBack', p_o80_sink(R), 3.62, out=.07)
    m = MB()
    prop(m, 'boots', 'o80_scalino', lambda o, Q: (soft(o, (-.05, 0, 0), (.07, .19, .06), '#6F8FA8', 2.6, .03, 12, 7), soft(o, (.05, .02, 0), (.07, .19, .06), '#6F8FA8', 2.6, .03, 12, 7)), -X+1.15+.215*4.4, Y-.34, 1.30/3+.002, 80)
    rm.put(m, 0, 0, solid=False)
    tx, ty = .28, .02
    rm.put(p_rug_oval(R, 1.85, 1.12, (O80_POPPY, O80_POPPY, '#EFE0BC', O80_SAGE, O80_SAGE, '#EFE0BC', '#E0B452')), tx, ty, 0, .012, solid=False)
    rm.put(p_o80_table(R), tx, ty, 0)
    rm.put(p_reed_chair(R, '#A06A38', O80_SAGE), tx-1.62, ty, 90)
    rm.put(p_o80_highchair(R), tx+1.62, ty, -90)
    rm.put(p_chair(R, '#A9713C', O80_POPPY), tx-.64, ty+.78, 0)
    rm.put(p_stool(R, .19, .47, '#B98A52'), tx+.02, ty+.74, 20)
    rm.put(p_o80_keg_seat(R), tx+.66, ty+.75, 0)
    m = p_bench(R, 1.45, .32, .45, '#B07A42')
    soft(m, (.40, 0, .445), (.33, .27, .13), '#E8C878', 4, .04, 18, 8)
    soft(m, (-.36, 0, .445), (.36, .28, .06), O80_SAGE, 4, .04, 18, 7)
    rm.put(m, tx, ty-.80, 3)
    on_wall(rm, F, 'WallLeft', p_o80_pantry(R), Y+.72, out=.10)
    on_wall(rm, F, 'WallLeft', p_o80_clogs(R), 1.42, out=.10)
    m = p_coat_rail(R, (O80_SAGE, '#B9673F', '#6F8FA8', O80_POPPY, '#D9A95E'), 1.45)
    on_wall(rm, F, 'WallLeft', m, 1.42, 1.78, .06, False)
    m = MB()
    box(m, R, (0, -.03, 0), (.30, .045, .11), '#8A6444', 0, bev=.012)
    for q in (-.08, .08):
        rod(m, (q, -.05, 0), (q, -.14, .03), .012, O80_HONEY, reg=W_PAINT[1])
    with put(m, -.08, -.155, -.02, 0, 80):
        o80_hat(m, .17, .080, .09, O80_GOLD, O80_SAGE)
    on_wall(rm, F, 'WallLeft', m, .42, 1.78, .06, False)
    on_wall(rm, F, 'WallRight', p_dresser(R, 1.10, 1.95), 1.62, out=.10)
    # compiti e giochi, alla luce della finestra
    rm.put(p_rug_round(R, .80, ('#E8C878', O80_SAGE, '#EFE0BC', '#6F8FA8')), 2.52, -1.72, 0, .012, solid=False)
    rm.put(p_o80_kids(R), 2.62, -1.42, -90, solid=.9)
    rm.put(p_stool(R, .15, .29, O80_POPPY), 2.13, -1.62, 15)
    rm.put(p_stool(R, .15, .29, '#E8C878'), 2.58, -2.20, 50)
    m = MB()
    prop(m, 'toy', 'o80_cavallino', o80_horse, 1.72, -2.22, .035, 150)
    prop(m, 'toy', 'o80_cubi', o80_blocks, 3.12, -2.42, .035, 30)
    prop(m, 'ball', 'o80_palla', lambda o, Q: (soft(o, (0, 0, 0), (.13, .13, .13), O80_CREAM, 2, 0, 18, 12), ring_rod(o, (0, 0, .065), .0655, .008, O80_POPPY, 24), ring_rod(o, (0, 0, .065), .0655, .008, O80_SAGE, 24, 'y')), 1.95, -2.62, .012)
    prop(m, 'toy', 'o80_bambola', o80_doll, 2.72, -2.94, .463, 0)
    rm.put(m, 0, 0, solid=False)
    m = p_bench(R, 1.05, .34, .45, O80_HONEY)                                                       # panchetta sotto la finestra dei giochi
    rm.put(m, 2.55, -Y+.29, 0)
    m = MB()                                                                                         # cassetta dei giochi sotto la panca della strada
    for i in range(3):
        box(m, R, (0, -.16, .06+.11*i), (.74, .025, .105), O80_HON2[i], 0, bev=.008)
        box(m, R, (0, .16, .06+.11*i), (.74, .025, .105), O80_HON2[i], 0, bev=.008)
        for s in (-1, 1):
            box(m, R, (s*.365, 0, .06+.11*i), (.025, .32, .105), O80_HON2[i+1], 1, bev=.008)
    box(m, R, (0, 0, .02), (.72, .32, .03), O80_HONEY, 0, bev=.006)
    for i, c in enumerate((O80_POPPY, '#E8C878', '#6F8FA8', O80_SAGE, O80_CREAM, '#B9673F')):
        soft(m, (-.26+.105*i, .03*(-1)**i, .22), (.15, .15, .14), c, (2, 5)[i % 2], .04, 12, 8)
    on_wall(rm, F, 'WallFront', m, 3.55, out=.30)
    for t in (1.2, 3.6):                                                                             # fiori sulla strada
        m = MB()
        for s in (-1, 1):
            box(m, R, (0, -.09+s*.085, .075), (.92, .02, .14), O80_SAGE, 0, bev=.007)
            box(m, R, (s*.45, -.09, .075), (.02, .17, .14), O80_SAGE, 1, bev=.007)
        box(m, R, (0, -.09, .11), (.88, .15, .02), '#6A4A34', 0, bev=.002)
        for i in range(15):
            x, y, zz = -.40+.80*i/14, -.09+R.uniform(-.05, .05), R.uniform(.21, .34)
            tube(m, [(x, y, .11), (x+R.uniform(-.02, .02), y, zz*.7), (x+R.uniform(-.03, .03), y-.02, zz)], .0035, col='#6F8A4C', n=5, reg=PLASTER, k=2)
            for q in range(3):
                a = R.uniform(0, 6.28)
                o80_loft(m, [(x, y, .13, .004), (x+.030*math.cos(a), y+.030*math.sin(a), .17, .013), (x+.052*math.cos(a), y+.052*math.sin(a), .165, .002)], ('#6F8A4C', '#8BA85C')[q % 2], 6, 2)
            if i % 3 != 2:
                o80_poppy(m, x, y-.02, zz, R.uniform(.055, .075), (O80_POPPY, '#D9604A')[i % 2])
            else:
                soft(m, (x, y-.02, zz-.01), (.045, .045, .030), '#EFE0BC', 2, .1, 9, 6)
        on_wall(rm, F, 'WallFront', m, t, .985, .12, False)
    for t in (1.2, 3.6):                                                                             # tendine a mezza finestra, bordo papavero
        m = MB()
        rod(m, (-.56, -.17, 0), (.56, -.17, 0), .011, BRASS, n=8)
        for q in (-1, 1):
            f = lambda u, v, q=q: Vector((q*lerp(.54, .10+.14*v, u), -.17-.022*math.sin(u*30+v), .012-.40*v-.05*math.sin(math.pi*u)*v))
            for a, b, c in ((0, .82, '#F2E6CC'), (.82, 1, O80_POPPY)):
                with tint(m, c):
                    both_sheet(m, lambda u, v: f(u, lerp(a, b, v)), 26, 5 if a == 0 else 2, .003)
        on_wall(rm, F, 'WallFront', m, t, 1.98, .04, False)
    for g, S in (('WallRight', ((3.15, .34), (3.32, .50), (3.52, .38), (5.35, .40), (5.52, .56), (5.70, .36))), ('WallFront', ((2.18, .36), (2.33, .52), (2.50, .40)))):
        m = MB()
        for i, (t, hh) in enumerate(S):
            o80_wall_poppy(m, t, 1.02, hh, .12, (-.03, .02, .04)[i % 3])
        x, y, rz, _ = F[g]
        rm.put(m, x, y, rz, 0, g, False)
    rm.put(p_o80_airer(R), 2.55, 1.32, 90, h-.02, 'Ceiling', False)
    m = p_shelf(R, 1.05, 1, .24, .34, O80_HONEY)
    for i in range(4):
        crock(m, R, -.38+.24*i, -.12, .024, (.85, 1., .8, .95)[i], ('#B9673F', O80_SAGE, '#E8C878', '#6F8FA8')[i])
    on_wall(rm, F, 'WallRight', m, 4.38, 1.62, .05, False)
    on_wall(rm, F, 'WallBack', p_logs(R, .72, 4), X+3.02, out=.10)                                   # legna nell'angolo del focolare
    m = MB()                                                                                         # il raccolto del giorno accanto alla porta
    merge(m, p_crate(R, .46, .26, None), 0, -.24, 0)
    for i in range(16):
        a, q = 2.4*i, .052*math.sqrt(i)
        with put(m, q*1.2*math.cos(a), -.24+q*.75*math.sin(a), .16+.05*(i < 7), 50*i, 0, 70):
            turn(m, [(0, 0, .6), (.010, .02, .8), (.024, .09, .95), (.030, .15, 1), (.018, .165, .9), (0, .168, .8)], ('#D9762E', '#C9662A', '#E08A3A')[i % 3], reg=PLASTER, n=12, sm=1)
            for k in range(4):
                b = 1.57*k+i
                tube(m, [(0, 0, .160), (.018*math.cos(b), .018*math.sin(b), .21), (.040*math.cos(b), .040*math.sin(b), .25)], .005, .009, ('#6F8A4C', '#8BA85C')[k % 2], 5, PLASTER, 2)
    rm.put(m, -.95, -Y+.10, 180)
    m = MB()
    rod(m, (0, -.06, 0), (.06, -.05, 1.34), .014, '#B98A52', n=9, reg=W_PAINT[1])                    # scopa di saggina
    for i in range(40):
        q = lerp(-.13, .13, i/39)
        tube(m, [(.018+q*.12, -.06, .34), (q*.7, -.06+.03*math.sin(i*2.1), .18), (q, -.07+.05*math.sin(i*2.1), .012)], .006, col=('#C99A44', '#D8B05A', '#B4863A')[i % 3], n=5, reg=PLASTER, k=2)
    [ring_rod(m, (.016, -.06, z), .030, .007, O80_POPPY, 12) for z in (.30, .335)]
    on_wall(rm, F, 'WallFront', m, 2*X-.36, out=.08)
    m = MB()                                                                                         # mazzi del raccolto al trave maestro
    for i, (x, c) in enumerate(((-2.75, '#D9B050'), (-2.45, '#8BA078'), (-1.95, '#D9B050'), (-1.65, '#B07A8A'), (2.05, '#D9B050'), (2.35, '#8BA078'), (2.75, '#C4553E'))):
        bunch(m, R, x, .17, h-.24, c, .42, .13)
    rm.put(m, 0, 0, 0, 0, 'Ceiling', False)
    for x, y in ((-.62, -.02), (1.18, -.02)):
        rm.put(p_hanging_lantern(R, .34), x+.0, y, 0, h-.24, 'Ceiling', False)
        rm.light('omni', (x, y, h-.86), '#FFC070', 1.15, 5.2)
    rm.put(p_hanging_lantern(R, .22), -2.35, -1.55, 0, h-.16, 'Ceiling', False)
    rm.light('omni', (-2.35, -1.55, h-.70), '#FFC070', 1.15, 4.6)
    return rm


# ---------- bottega: pezzi
def o80_form(mb, R, r=.090, h=.13, col='#B98A52', base=True):
    """Forma di legno per la cupola: blocco tornito a doghe, piede e spina."""
    z = .03 if base else 0
    if base:
        turn(mb, [(0, 0, .6), (r*.72, 0, .7), (r*.76, .010, 1), (r*.70, .024, .9), (r*.40, .030, .8)], tuple_hex(col, .8), reg=W_PAINT[1], n=20)
    turn(mb, [(r*.55, z, .6), (r*.96, z+.004, .75), (r, z+.02, 1), (r*.97, z+h*.70, 1), (r*.80, z+h*.92, 1.05), (r*.45, z+h, 1.05), (0, z+h*1.02, 1.05)], col, reg=W_PAINT[1], n=24, sm=1)
    ring_rod(mb, (0, 0, z+.030), r*1.005, .0035, '#6A4428', 26)


def p_o80_press(R):
    """Pressa a vite per le falde: ceppo, due ritti, vite di legno filettata con la barra, corona d'ottone che stringe la falda e lascia libera la cupola."""
    mb = MB()
    W = .56
    for i in range(3):
        box(mb, R, (0, lerp(-.30, .30, (i+.5)/3), .60), (1.18, .195, .12), O80_DRK2[i], 0, bev=.022)
    for s in (-1, 1):
        box(mb, R, (s*.46, 0, .07), (.17, .74, .14), O80_DARK, 1, bev=.03)
        box(mb, R, (s*.46, 0, .33), (.15, .44, .42), O80_DRK2[0], 2, bev=.022)
        box(mb, R, (s*W*.86, 0, 1.28), (.125, .17, 1.26), O80_DARK, 2, bev=.024)
        curve_seg(mb, R, (s*W*.80, 0, 1.46), (s*W*.74, 0, 1.70), (s*W*.36, 0, 1.76), (.09, .10), O80_DRK2[2])
        for z in (.74, 1.83):
            turn_y_at(mb, (s*W*.86, -.085, z), .024, .022, BRASS)
    box(mb, R, (0, 0, 1.86), (1.28, .24, .20), O80_DARK, 0, bev=.036)
    turn(mb, [(.095, 1.735, .7), (.110, 1.745, 1), (.110, 1.765, 1)], BRASS, reg=PLASTER, n=26)
    turn(mb, [(.095, 1.95, .8), (.110, 1.96, 1), (.105, 1.985, 1), (.05, 1.99, .8)], BRASS, reg=PLASTER, n=26)
    turn(mb, [(0, 1.13, .6), (.045, 1.13, .8), (.045, 2.30, 1), (0, 2.31, 1)], '#B07A42', reg=W_PAINT[1], n=18)       # la vite
    N = 13*14
    tube(mb, [(.049*math.cos(6.2832*i/13), .049*math.sin(6.2832*i/13), 1.32+.95*i/N) for i in range(N+1)], .0115, col='#C08C50', n=6, reg=W_PAINT[1], k=1)
    soft(mb, (0, 0, 1.12), (.20, .20, .17), O80_DRK2[2], 4, .02, 22, 10, W_PAINT[1])
    rod(mb, (-.40, -.12, 1.205), (.40, .12, 1.205), .020, '#C08C50', n=12, reg=W_PAINT[1])            # la barra
    for s in (-1, 1):
        soft(mb, (s*.41, s*.123, 1.165), (.08, .08, .08), O80_POPPY, 2, 0, 14, 10, W_PAINT[1])
    for i in range(4):
        a = .7854+1.5708*i
        tube(mb, [(.05*math.cos(a), .05*math.sin(a), 1.12), (.15*math.cos(a), .15*math.sin(a), 1.06), (.185*math.cos(a), .185*math.sin(a), .93), (.185*math.cos(a), .185*math.sin(a), .80)], .016, col=BRASS, n=9, reg=PLASTER, k=4)
    turn(mb, [(0, .660, .6), (.31, .660, .7), (.325, .672, 1), (.325, .715, 1), (.31, .728, .95), (0, .730, .8)], '#6E6A68', reg=PLASTER, n=44)
    turn(mb, [(.115, .752, .5), (.255, .752, .7), (.268, .760, 1), (.268, .790, 1), (.250, .802, 1), (.130, .802, .95), (.115, .790, .7), (.115, .752, .5)], BRASS, reg=PLASTER, n=44)
    with put(mb, 0, 0, .734):
        o80_hat(mb, .300, .100, .125, O80_GOLD, None, .004)
    return mb


def p_o80_block_rack(R, w=2.05):
    """Rastrelliera delle forme: tre ripiani di cupole di legno di ogni testa, cerchi delle falde ai pioli, cassetti dei nastri."""
    mb = MB()
    d, H = .34, 2.02
    for x in (-w/2+.03, w/2-.03):
        box(mb, R, (x, -d/2, H/2), (.06, d, H), O80_DARK, 2, bev=.016)
    Z = (.52, .90, 1.28, 1.66)
    for z in Z:
        box(mb, R, (0, -d/2, z), (w-.08, d, .045), O80_DRK2[2], 0, bev=.012)
    box(mb, R, (0, -d/2-.01, H), (w+.10, d+.07, .07), O80_DARK, 0, bev=.022)
    box(mb, R, (0, -.015, H/2+.24), (w-.10, .02, H-.50), '#5F93BE', 0, bev=.004)
    for i in range(4):                                                                               # cassetti dei nastri
        x = lerp(-w/2+.05, w/2-.05, (i+.5)/4)
        op = .14 if i == 2 else 0
        box(mb, R, (x, -d/2-op, .27), ((w-.10)/4-.02, d, .40), O80_DRK2[i], 0, bev=.014) if not op else None
        if op:
            q = (w-.10)/4-.02
            for y in (-d-op, -.10-op):
                box(mb, R, (x, y, .27), (q, .025, .40), O80_DRK2[2], 0, bev=.010)
            for s in (-1, 1):
                box(mb, R, (x+s*(q/2-.012), -d/2-.05-op, .27), (.022, d-.12, .38), O80_DRK2[1], 1, bev=.006)
            for k in range(6):
                with put(mb, x-.14+.056*k, -d/2-.05-op, .44, 90):
                    turn_y_at(mb, (0, 0, 0), .062, .038, O80_TINTS[k])
        soft(mb, (x, -d-op-.028, .27), (.042, .042, .042), BRASS, 2, 0, 10, 7)
    G_ = {Z[0]: 6, Z[1]: 6, Z[2]: 5}
    C_ = ('#B98A52', '#A9713C', '#C99A60', '#8E5E38')
    for j, (z, n) in enumerate(G_.items()):
        for i in range(n):
            x = lerp(-w/2+.21, w/2-.21, i/(n-1))
            if (i, j) in ((4, 1),):                                                                  # la forma che manca e' sul banco
                continue
            r = .070+.022*((i*5+j*3) % 4)/3+.012*(j == 2)
            with put(mb, x, -d/2-.015, z+.022, 40*i):
                if (i+2*j) % 5 == 3:
                    o80_form(mb, R, r, .12, C_[(i+j) % 4])
                    with put(mb, 0, 0, .045):
                        o80_hat(mb, r+.055, r+.004, .125, O80_TINTS[(i+j) % 6], None, .002, rows=3)
                else:
                    o80_form(mb, R, r, .10+.02*((i+j) % 3), C_[(i+j) % 4])
    for i in range(4):                                                                               # cappelli finiti impilati in alto
        x = lerp(-w/2+.30, w/2-.30, i/3)
        for k in range((3, 2, 3, 1)[i]):
            with put(mb, x, -d/2-.03, Z[3]+.030+.036*k, 50*k):
                o80_hat(mb, .165-.004*i, .080, .085, O80_TINTS[(0, 2, 4, 0)[i]], O80_TINTS[(1, 3, 5, 1)[i]] if k == (3, 2, 3, 1)[i]-1 else None, .006, rows=6, n=24)
    return mb


def p_o80_braid_poles(R, L=2.6, seed=0):
    """Due pertiche al soffitto con le matasse di treccia divise per tinta. Origine al soffitto."""
    mb = MB()
    z = -.24
    for y in (-.17, .17):
        rod(mb, (-L/2, y, z), (L/2, y, z), .019, '#A9713C', n=10, reg=W_PAINT[1])
    for s in (-1, 1):
        box(mb, R, (s*(L/2-.10), 0, z+.012), (.045, .46, .045), O80_DARK, 1, bev=.010)
        for y in (-.17, .17):
            tube(mb, [(s*(L/2-.10), y, z+.03), (s*(L/2-.10), y*.8, z+.14), (s*(L/2-.10), y*.7, 0)], .008, col=ROPE, n=6, reg=PLASTER, k=2)
    k = 6
    for i in range(k):
        for j, y in enumerate((-.17, .17)):
            c = O80_TINTS[(i+3*j+seed) % 6]
            x0 = lerp(-L/2+.30, L/2-.30, i/(k-1))
            for q in range(3):
                x = x0+.052*(q-1)
                D = .40+.05*((i*2+q+j) % 4)
                P = []
                for e in range(19):                                                                  # cappio a goccia nel piano YZ
                    a = math.pi*(.5-2*e/18)
                    P.append((x+.010*math.sin(e), y+(.030+.020*math.sin(max(0, -math.sin(a))*1.5))*math.cos(a), z-D/2+.022+(D/2)*math.sin(a)))
                o80_tapestrip(mb, P, .046, c, (1, 0, 0), .017)
            tube(mb, [(x0-.085, y-.045, z-.10), (x0, y-.060, z-.112), (x0+.085, y-.045, z-.10)], .007, col=ROPE, n=5, reg=PLASTER, k=3)
    return mb


def p_o80_bench(R, L=3.0, d=.66, h=.80):
    """Banco lungo sotto le due finestre: cappello in cucitura sulla forma, treccia che sale dal cesto, forbici, spilli, rocchetti, nastri a rotolo."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.035), (L+R.uniform(-.02, .02), d/3-.006, .07), O80_DRK2[i], 0, bev=.018)
    for x in (-L/2+.16, 0, L/2-.16):
        for y in (-.09, -d+.09):
            box(mb, R, (x, y, h/2-.03), (.085, .085, h-.07), O80_DARK, 2, bev=.016)
    box(mb, R, (0, -d/2, .20), (L-.20, d-.16, .040), O80_DRK2[3], 0, bev=.010)
    for x, op in ((-.98, .0), (.98, 0)):
        box(mb, R, (x, -d+.045, h-.135), (.62, .04, .12), O80_DRK2[2], 0, bev=.012)
        soft(mb, (x, -d+.010, h-.155), (.036, .036, .036), BRASS, 2, 0, 9, 7)
    # lavoro in corso, al centro
    with put(mb, .12, -.36, h):
        o80_form(mb, R, .092, .13, '#B98A52')
        with put(mb, 0, 0, .040):
            o80_hat(mb, .178, .096, .130, O80_GOLD, None, .004)
    a = [(.12+.185*math.cos(q), -.36+.185*math.sin(q), h+.046) for q in (math.radians(d_) for d_ in range(200, 330, 13))]
    o80_tapestrip(mb, a+[(.36, -.50, h+.030), (.46, -.60, h+.018), (.52, -.665, h-.02), (.53, -.68, h-.22), (.53, -.675, .42)], .020, O80_GOLD, (0, 0, 1), .009)
    prop(mb, 'spool', 'o80_filo_rosso', lambda m, Q: spool(m, Q, 0, 0, 0, O80_POPPY, .62), .46, -.24, h)
    prop(mb, 'spool', 'o80_filo_crema', lambda m, Q: spool(m, Q, 0, 0, 0, '#EFE0BC', .62), .56, -.18, h)
    prop(mb, 'tool', 'o80_forbici', o80_shears, -.20, -.50, h, 30)
    with put(mb, -.18, -.22, h):                                                                    # puntaspilli
        soft(mb, (0, 0, 0), (.11, .11, .065), O80_POPPY, 2.4, .06, 16, 8)
        for i in range(12):
            q = 2.4*i
            r = .010*math.sqrt(i)
            p = Vector((r*math.cos(q), r*math.sin(q), .058))
            e = p+Vector((r*math.cos(q)*.4, r*math.sin(q)*.4, .035))
            rod(mb, p, e, .0012, STEEL, n=4)
            soft(mb, tuple(e-Vector((0, 0, .004))), (.009, .009, .009), ('#E8C878', '#EFE0BC', '#6F8FA8')[i % 3], 2, 0, 6, 5)
    # nastri a rotolo su un'asta
    for s in (-1, 1):
        box(mb, R, (-1.02+s*.33, -.17, h+.12), (.030, .12, .24), O80_DARK, 2, bev=.008)
    rod(mb, (-1.38, -.17, h+.17), (-.66, -.17, h+.17), .011, '#B98A52', n=8, reg=W_PAINT[1])
    for i in range(6):
        x = -1.29+.108*i
        with put(mb, x+.022, -.17, h+.17, 90):
            turn_y_at(mb, (0, 0, 0), .074-.007*(i % 3), .044, (O80_POPPY, '#6F8FA8', '#EFE0BC', O80_SAGE, '#C98F3C', '#8E4A5A')[i])
        if i % 2 == 0:
            with put(mb, x, -.246, h+.17):
                f = lambda u, v: Vector((.042*(u-.5), -.02*math.sin(v*4)-.10*v**3, -.155*min(1, v*1.15)))
                with tint(mb, (O80_POPPY, '', '#EFE0BC', '', '#C98F3C')[i]):
                    both_sheet(mb, f, 2, 10, .002)
    # un cappello finito aspetta, uno piccolo da bambina
    with put(mb, -.66, -.47, h+.012, 60):
        o80_hat(mb, .165, .078, .085, '#EBD59A', '#6F8FA8', .014)
    with put(mb, 1.16, -.33, h+.012, 200):
        o80_hat(mb, .235, .095, .100, O80_GOLD, O80_POPPY, .020, trim=O80_POPPY)
    coil(mb, R, .78, -.46, h, .085, '#D8B050')
    merge(mb, p_basket(R, .20, .26), -.95, -d/2, .22)
    for i in range(5):                                                                              # rotoli di treccia sul ripiano
        with put(mb, .42+.205*i, -d/2, .222):
            for q in range(4):
                ring_rod(mb, (0, 0, .018+.030*q), .090-.004*q, .017, O80_TINTS[(i+1) % 6], 20)
    return mb


def o80_shears(m, Q):
    """Forbici da paglia."""
    for s in (-1, 1):
        V = [(0, s*.004, .006), (.13, s*.002, .004), (.02, s*.016, .006)]
        both(m, V, [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx(STEEL))]*3)
        seg(m, Q, (.045, s*.004, .006), (-.02, -s*.010, .006), (.012, .006), STEEL, .002)
        ring_rod(m, (-.050, -s*.026, .007), .024, .005, O80_POPPY, 18)
    soft(m, (.008, 0, .006), (.012, .012, .008), BRASS, 2, 0, 8, 5)


def p_o80_alcove(R, w=2.30, d=1.10, H=2.52):
    """Letto a cassone nella nicchia: arco di legno scuro dipinto a spighe, cielo azzurro, tende di lino scostate, cassetti sotto, cuscini di paglia."""
    mb = MB()
    r, zs = .86, 1.36
    for i in range(8):                                                                               # fianchi e fondo
        box(mb, R, (lerp(-w/2, w/2, (i+.5)/8), -.03, H/2), (w/8-.006, .04, H), tuple_hex('#5F9CD0', (.94, 1., 1.05)[i % 3]), 2, bev=.007)
    for s in (-1, 1):
        for j in range(4):
            box(mb, R, (s*(w/2-.03), -d*(j+.5)/4, H/2), (.05, d/4-.005, H), O80_DRK2[j], 2, bev=.010)
        box(mb, R, (s*(w/2-.13), -d+.02, H/2), (.26, .08, H), O80_DARK, 2, bev=.022)
    box(mb, R, (0, -d/2, H-.02), (w, d, .05), O80_DRK2[1], 0, bev=.010)
    n = 18
    for i in range(n):                                                                               # fronte ad arco
        a0, a1 = lerp(-w/2+.25, w/2-.25, i/n), lerp(-w/2+.25, w/2-.25, (i+1)/n)
        c = (a0+a1)/2/(w/2-.25)
        z = zs+r*.92*math.sqrt(max(0, 1-c*c))
        box(mb, R, ((a0+a1)/2, -d+.02, (z+H)/2), (a1-a0-.001, .05, H-z), O80_DRK2[(i//3) % 4], 2, bev=.003)
    e = w/2-.24
    P = [Vector((e*math.cos(q), -d-.015, zs+r*.92*math.sin(q))) for q in (math.pi*i/20 for i in range(21))]
    for p, q in zip(P, P[1:]):
        seg(mb, R, p-(q-p)*.06, q+(q-p)*.06, (.09, .075), O80_DRK2[2], .018)
    for i in range(1, 20):                                                                           # spighe d'oro lungo l'arco
        q = math.pi*i/20
        c = Vector(((e+.085)*math.cos(q), -d-.026, zs+(r*.92+.085)*math.sin(q)))
        if c.z < H-.10:
            t = Vector((-math.sin(q), 0, math.cos(q)))
            for s in (-1, 1):
                nrm = Vector((math.cos(q), 0, math.sin(q)))
                o80_loft(mb, [(*c, .003), (*(c+t*.035+nrm*s*.014), .0095), (*(c+t*.070+nrm*s*.022), .001)], O80_GOLD, 6, 2)
    box(mb, R, (0, -d-.01, H-.02), (w+.10, .14, .12), O80_DARK, 0, bev=.03)
    # cassone
    box(mb, R, (0, -d/2-.02, .47), (w-.12, d-.04, .05), O80_DRK2[2], 0, bev=.012)
    for i in range(3):
        x = lerp(-w/2+.26, w/2-.26, (i+.5)/3)
        box(mb, R, (x, -d+.01, .25), ((w-.52)/3-.02, .05, .36), O80_DRK2[i], 0, bev=.016)
        box(mb, R, (x, -d-.018, .25), ((w-.52)/3-.16, .018, .22), '#5F9CD0', 0, bev=.010)
        soft(mb, (x, -d-.040, .235), (.042, .036, .042), BRASS, 2, 0, 10, 7)
    box(mb, R, (0, -d+.01, .52), (w-.46, .08, .12), O80_DARK, 0, bev=.02)
    soft(mb, (0, -d/2+.02, .48), (w-.18, d-.16, .22), '#EFE0BC', 6, .02, 30, 9)
    with put(mb, .34, -d/2+.02, .10, -90):
        quilt(mb, d-.34, 1.28, .60, ('#5F9CD0', '#EFE0BC', '#D9AE50', '#EFE0BC', '#6F8FA8', O80_POPPY), (6, 8), .55, .10)
    cushion(mb, (-.84, -.36, .84), .46, '#F4E9CF', -58, -90, .16)
    cushion(mb, (-.82, -.72, .84), .44, '#EAD9AE', -58, -86, .15)
    cushion(mb, (-.66, -.55, .80), .32, O80_POPPY, -50, -88, .11)
    # tende
    o = getattr(mb, 'cls', None)
    mb.cls = CLOTH_
    for s in (-1, 1):
        def f(u, v, s=s):
            x = lerp(.86, .86-.42*(1-.72*math.exp(-((v-.55)/.20)**2))*(1-.25*v), u)
            return Vector((s*x, -d+.10+.030*math.sin(u*26+v*2), 1.96-1.30*v-.36*(1-v)*max(0, (x-.45))**1.3))
        with tint(mb, '#E6D3A4'):
            both_sheet(mb, f, 26, 18, .004)
        tube(mb, [(s*.90, -d+.07, 1.30), (s*.76, -d+.04, 1.25), (s*.66, -d+.09, 1.27)], .018, col=O80_POPPY, n=7, reg=PLASTER, k=4)
    mb.cls = o
    # mensolina col lume
    box(mb, R, (.62, -.13, 1.24), (.52, .20, .035), O80_DRK2[2], 0, bev=.010)
    candle(mb, R, .50, -.13, 1.258)
    prop(mb, 'book', 'o80_modelli', lambda m, Q: book(m, Q, 0, 0, 0, '#6F8FA8', (.17, .12, .030), 0), .74, -.13, 1.258, 12)
    with put(mb, -.40, -.055, 1.46, 0, 90):                                                         # il primo cappello, piccolo, appeso sopra il cuscino
        o80_hat(mb, .115, .055, .055, '#D9AE50', '#6F8FA8', .008, rows=6, n=22)
    return mb


def o80_head(mb, R, z, col='#EBDCBE', s=1.):
    """Testa di tela imbottita, senza volto: collo, mento, nuca, cucitura."""
    with put(mb, 0, 0, z, s=s):
        turn(mb, [(0, 0, .5), (.062, 0, .7), (.060, .02, .9), (.046, .055, .9), (.045, .085, .85)], col, reg=PLASTER, n=20, sm=1)
        o80_loft(mb, [(0, -.018, .070, .030), (0, -.012, .105, .064), (0, 0, .160, .082), (0, .004, .215, .086), (0, .004, .262, .066), (0, .004, .285, .020)], col, 22, 4)
        soft(mb, (0, -.082, .135), (.026, .034, .042), col, 2.2, .02, 10, 8)
        tube(mb, [(-.0868, .004, .110), (-.090, .004, .18), (-.080, .004, .245)], .0025, col='#B0895A', n=4, reg=PLASTER, k=4)


def p_o80_heads(R, w=1.30):
    """Banchetto di prova: tre teste di tela su colonnine tornite, ognuna col cappello da finire."""
    mb = MB()
    h, d = .72, .40
    box(mb, R, (0, -d/2, h-.02), (w, d, .05), O80_DRK2[2], 0, bev=.018)
    for s in (-1, 1):
        for y in (-.07, -d+.07):
            turn(mb, [(.020, 0, .7), (.030, .05, 1), (.020, .12, .9), (.034, .30, 1), (.020, .46, .9), (.030, .56, 1), (.030, h-.04, 1)], O80_DARK, (s*(w/2-.09), y, 0), W_PAINT[1], 14)
    box(mb, R, (0, -d/2, h-.10), (w-.16, d-.10, .10), O80_DARK, 0, bev=.014)
    for i, (x, k, s) in enumerate(((-.43, .20, .96), (0, .34, 1.02), (.43, .12, .90))):
        turn(mb, [(0, 0, .6), (.085, 0, .7), (.090, .012, 1), (.070, .025, 1), (.022, .045, .9), (.028, k*.6, 1), (.020, k*.85, .9), (.040, k, 1), (0, k+.004, 1)], '#8E5E38', (x, -d/2, h+.003), W_PAINT[1], 20, sm=1)
        with put(mb, x, -d/2, h+k, (12, 0, -14)[i]):
            o80_head(mb, R, 0, ('#EBDCBE', '#E4CFA8', '#EFE3CA')[i], s)
            with put(mb, 0, .010, .215*s, (30, -90, 200)[i], -4):
                if i == 0:
                    o80_hat(mb, .195, .092, .105, '#EBD59A', O80_SAGE, .016)
                elif i == 1:
                    o80_hat(mb, .235, .096, .115, O80_GOLD, O80_POPPY, .026, trim=O80_POPPY)
                else:
                    o80_hat(mb, .145, .088, .120, '#C98F3C', '#6F8FA8', -.014)
    return mb


def p_o80_mirror(R):
    """Specchio ovale a bilico, da cliente in piedi: cornice con le spighe, piedi curvi."""
    mb = MB()
    zc, a, b = 1.10, .33, .62
    for s in (-1, 1):
        turn(mb, [(.024, .12, .8), (.034, .20, 1), (.022, .34, .9), (.030, .70, 1), (.022, zc-.06, .9), (.036, zc, 1), (.024, zc+.10, .9), (.030, zc+.22, 1), (0, zc+.27, 1)], O80_DARK, (s*.43, 0, 0), W_PAINT[1], 16, sm=1)
        for q in (-1, 1):
            curve_seg(mb, R, (s*.43, q*.27, .03), (s*.43, q*.10, .06), (s*.43, 0, .20), (.055, .06), O80_DARK)
        rod(mb, (s*.43, 0, zc), (s*(a+.02), 0, zc), .012, BRASS)
    rod(mb, (-.43, 0, .24), (.43, 0, .24), .020, O80_DARK, reg=W_PAINT[1])
    with put(mb, 0, 0, zc, 0, -7):
        E = lambda t, k=0.: Vector(((a+k)*math.cos(t), 0, (b+k)*math.sin(t)))
        P = [E(6.2832*i/40) for i in range(41)]
        tube(mb, P, .034, col='#7E5638', n=12, reg=W_PAINT[1], k=1)
        tube(mb, [E(6.2832*i/40, -.028)+Vector((0, -.026, 0)) for i in range(41)], .008, col=O80_GOLD, n=6, reg=PLASTER, k=1)
        o = getattr(mb, 't', None)
        mb.t = None
        f = lambda u, v: Vector((a*.95*v*math.cos(6.2832*u), -.014, b*.97*v*math.sin(6.2832*u)))
        sheet(mb, f, 40, 14, PLASTER, 1., lambda u, v: (.42, .42), flip=True)
        k = len(mb.c)-41*15
        A, B, D = hx('#DCE6E4'), hx('#93ABB6'), hx('#D8B98A')
        for i in range(41):
            for j in range(15):
                p = f(i/40, j/14)
                t = max(0, min(1, (p.z/b+1)/2))
                c = tuple(lerp(lerp(d_, y, min(1, t*2.2)), x, max(0, t*1.6-.6)) for x, y, d_ in zip(A, B, D))
                g = 1.16 if .05 < p.x*.8+p.z*.5+.10 < .17 or .21 < p.x*.8+p.z*.5+.10 < .24 else 1.
                mb.c[k+i*15+j] = tuple(min(1.1, e*g) for e in c)
        mb.t = o
        with put(mb, 0, 0, -.012):                                                                   # dorso
            box(mb, R, (0, .020, 0), (a*1.3, .012, b*1.55), O80_DARK, 2, bev=.004)
    for s in (-1, 1):
        for i in range(5):
            o80_loft(mb, [(s*.012*i, -.035, zc+b+.012-.004*i, .005), (s*(.030+.026*i), -.040, zc+b+.040+.004*i, .013), (s*(.055+.034*i), -.040, zc+b+.066-.004*i, .001)], O80_GOLD, 7, 2)
    return mb


def p_o80_soak(R):
    """Mastello dove la paglia sta a bagno prima di intrecciarla, e i covoni ritti divisi per lunghezza."""
    mb = MB()
    merge(mb, p_bucket(R, .30, .40, '#9DB9B4', '#7E5636'), 0, 0, 0)
    for i in range(46):
        a, q = R.uniform(0, 6.28), R.uniform(0, .16)
        b = R.uniform(-.25, .25)
        rod(mb, (q*math.cos(a), q*math.sin(a), .20), (q*1.9*math.cos(a)+.10+b*.2, q*1.9*math.sin(a)+b*.3, R.uniform(.66, .84)), .0045, R.choice((O80_GOLD, '#C99A44', '#EBD59A')), n=5)
    return mb


def p_o80_sheaves(R):
    """Tre covoni di paglia scelta, legati a meta', contro il muro."""
    mb = MB()
    for x, y, s, c in ((-.30, -.24, 1., O80_GOLD), (.08, -.22, 1.12, '#D2A24A'), (.40, -.26, .90, '#EBD59A')):
        with put(mb, x, y, 0, R.uniform(0, 60), 0, 0, s):
            turn(mb, [(0, .0, .5), (.145, 0, .55), (.130, .20, .85), (.085, .52, .95), (.080, .58, .9), (.110, .80, 1), (.150, 1.00, .9), (0, 1.02, .7)], c, reg=THATCH, n=22, sm=1, rep=3, wob=.10)
            for i in range(60):
                a, q = R.uniform(0, 6.28), R.uniform(.3, 1)**.5
                p = Vector((.082*q*math.cos(a), .082*q*math.sin(a), .56))
                e = Vector((.175*q*math.cos(a+.1), .175*q*math.sin(a+.1), R.uniform(1.02, 1.18)))
                rod(mb, p, e, .0048, R.choice((c, tuple_hex(c, .86), tuple_hex(c, 1.1))), .003, 4)
                if i % 3 == 0:
                    soft(mb, tuple(e-Vector((0, 0, .01))), (.017, .017, .062), tuple_hex(c, .92), 2, .1, 7, 5)
            tube(mb, [(.092*math.cos(a), .092*math.sin(a), .55+.012*math.sin(a)) for a in (6.2832*i/20 for i in range(21))], .017, col=O80_POPPY, n=7, reg=PLASTER, k=1)
    return mb


def p_o80_plait_post(R):
    """Il ritto della treccia: si aggancia il capo e si intreccia arretrando; la treccia scende e si raccoglie a spirale nel cesto."""
    mb = MB()
    turn(mb, [(0, 0, .6), (.17, 0, .7), (.18, .02, 1), (.15, .045, 1), (.034, .07, .9), (.030, .60, 1), (.038, .70, 1), (.026, .80, .9), (.030, 1.10, 1), (.042, 1.16, 1), (0, 1.20, 1)], O80_DARK, reg=W_PAINT[1], n=20)
    tube(mb, [(0, 0, 1.10), (0, -.08, 1.12), (0, -.10, 1.16)], .009, col=BRASS, n=7, reg=PLASTER)
    o80_plait(mb, [(0, -.09, 1.12), (.02, -.22, .86), (.05, -.36, .66), (.09, -.50, .56)], .013, O80_GOLD)
    for k in range(9):                                                                              # i fili ancora sciolti
        a = -.35+.0875*k
        tube(mb, [(.09, -.50, .56), (.10+a*.25, -.62, .53), (.11+a*.60, -.76, .44+.02*(k % 3))], .0042, col=(O80_GOLD, '#EBD59A', '#C99A44')[k % 3], n=5, reg=PLASTER, k=3)
    return mb


def p_o80_cat_box(R):
    """La cappelliera aperta del cappello piu' bello: ci dorme il gatto, il cappello aspetta sullo sgabello."""
    mb = MB()
    r = .27
    turn(mb, [(0, 0, .5), (r, 0, .7), (r*1.01, .10, 1), (r, .19, 1), (r*.96, .192, .9), (r*.95, .06, .55), (0, .05, .6)], '#5F9CD0', reg=PLASTER, n=36)
    for z, c in ((.035, '#EFE0BC'), (.160, O80_POPPY)):
        turn(mb, [(r*1.004, z-.012, .8), (r*1.025, z, 1), (r*1.004, z+.012, .9)], c, reg=PLASTER, n=36)
    for i in range(16):                                                                             # carta velina spiegazzata
        a = .3927*i
        soft(mb, (r*.80*math.cos(a), r*.80*math.sin(a), .10+.03*(i % 2)), (.13, .13, .10), ('#F4EBD8', '#EFE0BC')[i % 2], 1.8, .25, 9, 6)
    with put(mb, 0, .01, .125):
        o80_curled(mb, R, .80, '#E8DCC8', '#C98444', '#F6EEDF', 'up', 7.)
    with put(mb, -r*1.05-.045, .10, .245, 0, 0, -72):                                                   # coperchio appoggiato
        turn(mb, [(0, -.018, .8), (r*1.02, -.018, .9), (r*1.04, .005, 1), (r*1.02, .034, 1), (r*.98, .036, .8), (r*.96, 0, .6), (0, -.004, .7)], '#5F9CD0', reg=PLASTER, n=32)
    return mb


def hp_row_workroom(R):
    """Casa-bottega della cappellaia: paglia a bagno, treccia al ritto, cucitura alla finestra, falda sotto la pressa, prova allo specchio. Il cappello della sposa e' finito, ma nella sua scatola dorme il gatto."""
    X, Y, h = O80_X, O80_Y, O80_H
    rm, F = o80_shell('hp_row_workroom', R, o80_marquetry,
                      doors=[('WallFront', X-2.40, '#C98F3C', O80_DARK, 'outside')],
                      wins=[('WallFront', 3.6, .98, .98, 1.02, O80_DARK), ('WallFront', 6.0, .98, .98, 1.02, O80_DARK)],
                      wood=O80_DARK, cols={'*': '#6CA6DA'}, dado=0, floor='x', fcol=('#8A5E3C', '#7A5234', '#966844', '#6E4A30'), ext='#8E8A90')
    for g, S in (('WallLeft', ((.08, 2*Y-.08),)), ('WallRight', ((.08, 2*Y-1.2),)), ('WallBack', ((.08, 4.75),)), ('WallFront', ((.08, .42), (1.98, 2*X-.08)))):
        x, y, rz, _ = F[g]
        for a, b in S:                                                                              # zoccolo di doghe scure
            q = math.radians(rz)
            with put(rm.g[g], x+a*math.cos(q), y+a*math.sin(q), 0, rz):
                n = round((b-a)/.17)
                for i in range(n):
                    box(rm.g[g], R, ((b-a)*(i+.5)/n, -.055, .42), ((b-a)/n-.005, .03, .84), O80_DRK2[(i*3) % 4], 2, bev=.007)
                box(rm.g[g], R, ((b-a)/2, -.075, .865), (b-a, .09, .05), O80_DARK, 0, bev=.014)
    # parete di fondo: stufa piccola, pressa, alcova
    m = p_iron_stove(R, h-.10)
    turn(m, [(0, 0, .6), (.085, 0, .7), (.108, .05, 1), (.098, .115, 1), (.050, .150, .9), (.054, .162, 1), (.018, .174, 1), (.020, .192, 1), (0, .196, 1)], COPPER, (-.02, -.17, .93), PLASTER, 22, sm=1)
    tube(m, [(-.11, -.17, 1.04), (-.02, -.17, 1.20), (.07, -.17, 1.04)], .008, col=IRONC, n=6, reg=PLASTER)
    tube(m, [(.075, -.17, .99), (.13, -.17, 1.02), (.155, -.17, 1.08)], .018, .010, COPPER, 8, PLASTER)
    rm.put(m, -2.95, Y-.62, 0)
    m = MB()
    for i in range(4):
        for j in range(4):
            box(m, R, (-.42+.28*i, -.42+.28*j, .008), (.27, .27, .022), ('#A9A29A', '#98928C', '#B8AFA2')[(i+2*j) % 3], 0, bev=.008)
    rm.put(m, -2.98, Y-.62, 0, .004, solid=False)
    rm.light('omni', (-2.85, Y-1.25, .75), '#FF9A48', 1.1, 3.8, True)
    rm.put(p_o80_press(R), -1.12, Y-.62, 0)
    on_wall(rm, F, 'WallBack', p_o80_alcove(R), X+2.33, out=.05)
    rm.light('omni', (2.33, Y-.70, 1.62), '#FFC27A', .8, 2.6)
    # pareti lunghe
    on_wall(rm, F, 'WallLeft', p_o80_block_rack(R), Y+.18, out=.11)
    on_wall(rm, F, 'WallLeft', p_o80_sheaves(R), 1.28, out=.12)
    on_wall(rm, F, 'WallRight', p_o80_heads(R), 2.18, out=.12)
    rm.put(p_o80_mirror(R), X-.52, -.42, -62)
    # davanti: il banco lungo sotto le finestre
    rm.put(p_o80_bench(R), -1.16, -Y+.16, 180)
    m = p_stool(R, .20, .50, '#7E5636', '#5F9CD0')
    rm.put(m, -1.20, -1.98, 0)
    # il ritto della treccia al centro-sinistra, con la sedia bassa
    rm.put(p_rug_oval(R, 1.30, .92, (O80_GOLD, '#C99A44', '#EBD59A', O80_GOLD, '#5F9CD0', '#EBD59A')), .05, .10, 0, .004, solid=False)
    rm.put(p_o80_plait_post(R), -.55, .62, 40)
    rm.put(p_reed_chair(R, '#6A4630', '#5F9CD0'), .28, -.28, 220)
    rm.put(p_o80_soak(R), -1.32, .42, 0)
    m = MB()
    reed_basket(m, R, 'bowl', 0, 0, 0, 1.25)
    for q in range(5):
        ring_rod(m, (0, 0, .06+.024*q), .125-.012*q, .015, O80_GOLD, 24)
    rm.put(m, -.02, .52, 0, solid=False)
    rm.put(p_o80_cat_box(R), .98, 1.42, 20)
    m = p_stool(R, .20, .46, '#7E5636')
    prop(m, 'hat', 'o80_sposa', lambda o, Q: o80_hat(o, .225, .092, .100, '#F0DDA6', '#F6EEDF', .018, trim='#E8A89A'), 0, 0, .480, 40)
    rm.put(m, 1.62, 1.30, 0)
    for t, y, s in ((4.62, 1.60, 1.), (4.98, 1.78, .9), (5.32, 1.56, 1.05)):                      # cappelli pronti accanto alla porta
        m = MB()
        rod(m, (0, 0, 0), (0, -.10, .02), .012, O80_DARK, reg=W_PAINT[1])
        with put(m, 0, -.045, -.02, 0, 86):
            o80_hat(m, .185*s, .085, .09, O80_TINTS[(0, 4, 2)[round(t*3) % 3]], O80_TINTS[(1, 3, 5)[round(t*3) % 3]], .012)
        on_wall(rm, F, 'WallRight', m, t, y, .05, False)
    for t, z, a, b, q in ((1.50, 1.55, 0, 1, .20), (1.88, 1.86, 2, 5, .17), (3.42, 1.72, 4, 2, .21), (3.92, 1.50, 5, 1, .16), (4.26, 1.88, 0, 3, .19)):   # i finiti, alla parete della pressa
        m = MB()
        rod(m, (0, 0, 0), (0, -.10, .02), .012, O80_DARK, reg=W_PAINT[1])
        with put(m, 0, -.045, -.02, 0, 86):
            o80_hat(m, q, .085, .09, O80_TINTS[a], O80_TINTS[b], .012, trim=O80_POPPY if a == 5 else None)
        on_wall(rm, F, 'WallBack', m, t, z, .05, False)
    m = MB()                                                                                         # telai dei cerchi per le falde, sopra i covoni
    box(m, R, (0, -.03, 0), (1.10, .045, .10), O80_DARK, 0, bev=.012)
    for i, (x, q) in enumerate(((-.38, .17), (0, .23), (.38, .14))):
        rod(m, (x, -.05, 0), (x, -.15, .03), .012, O80_DARK, reg=W_PAINT[1])
        for e in range(2+i % 2):
            ring_rod(m, (x, -.075-.026*e, -q+.02+.03*e), q-.03*e, .011, ('#C99A60', '#A9713C')[e % 2], 34, 'y')
    on_wall(rm, F, 'WallLeft', m, 1.28, 1.98, .06, False)
    rm.put(p_coat_rail(R, ('#EFE0BC', O80_POPPY), .72), 1.165, Y-.60, -90, 1.78, 'WallBack', False)  # grembiuli sul fianco dell'alcova
    on_wall(rm, F, 'WallRight', p_boot_bench(R, 1.05), 5.0, out=.10)
    m = MB()
    prop(m, 'folded', 'o80_grembiule', lambda o, Q: folded(o, Q, 0, 0, 0, .28, .22, 2, ('#5F9CD0', '#EFE0BC')), 0, -.18, .47, 6)
    on_wall(rm, F, 'WallRight', m, 4.85, out=.10, solid=False)
    m = MB()
    prop(m, 'coil', 'o80_treccia', lambda o, Q: [ring_rod(o, (0, 0, .016+.028*q), .10-.006*q, .016, O80_POPPY, 24) for q in range(3)], .62, -.62, .024, 0)
    prop(m, 'tool', 'o80_ferro', o80_flatiron, -2.10, 2.35, .008, 20)
    rm.put(m, 0, 0, solid=False)
    b = rm.g['Base']
    scatter_straw(b, R, -2.6, .6, -2.2, 1.5, 110)
    rm.put(p_o80_braid_poles(R, 2.7, 0), -1.35, -1.28, 0, h-.12, 'Ceiling', False)
    rm.put(p_o80_braid_poles(R, 1.9, 2), 1.40, .10, 0, h-.12, 'Ceiling', False)
    for x, y, e in ((-.05, .85, 1.25), (1.75, -1.55, 1.1), (-2.55, .95, 1.1)):
        rm.put(p_hanging_lantern(R, .26), x, y, 0, h-.14, 'Ceiling', False)
        rm.light('omni', (x, y, h-.72), '#FFC070', e, 5.)
    return rm


def o80_flatiron(m, Q):
    """Ferro da stiro per le falde."""
    V = [(-.075, -.045, 0), (.02, -.045, 0), (.095, 0, 0), (.02, .045, 0), (-.075, .045, 0)]
    T = [(x*.94, y*.92, .034) for x, y, _ in V]
    with tint(m, '#5E5A58'):
        m.add(V+T, [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], [uv(PLASTER, .3+.02*i, .4) for i in range(10)], [.8]*5+[1.]*5, smooth=False)
    tube(m, [(-.05, 0, .034), (-.05, 0, .085), (-.03, 0, .098), (.03, 0, .098), (.045, 0, .085), (.045, 0, .034)], .007, col=IRONC, n=7, reg=PLASTER)
    rod(m, (-.032, 0, .098), (.030, 0, .098), .014, O80_HONEY, n=10, reg=W_PAINT[1])


ROOMS.update(hp_row_parlour=hp_row_parlour, hp_row_workroom=hp_row_workroom)
THEME_OF.update(hp_row_parlour='d42_inn', hp_row_workroom='d42_inn')
FEW.update(hp_row_parlour=12, hp_row_workroom=12)
