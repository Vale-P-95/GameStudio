# Famiglia del dormitorio tondo di Cedar Deep (cd_ring_west): cuccette curve, casse, amaca, fascia coi pioli. Zero crediti.
# Coordinate polari della stanza: centro a (0, -3.75) dall'origine del pezzo; angolo in gradi, 0 = verso +Y, positivo verso +X.
C53_R = 3.75
C53_BARK, C53_RAIL, C53_SLAT, C53_ROPE = '#8A5636', '#A8703C', '#BC884E', '#CDAE78'
C53_GREEN, C53_BRICK, C53_CREAM, C53_OCHRE, C53_TEAL = '#4C6A3E', '#A8432F', '#E2D2B0', '#C9923E', '#3E6E72'


# ---------- aiuti
def c53_at(a, r, z=0.):
    """Punto della stanza tonda: angolo in gradi, raggio dal centro, quota."""
    q = math.radians(a)
    return Vector((r*math.sin(q), r*math.cos(q)-C53_R, z))


def c53_put(mb, a, r, z=0., rz=0):
    """Riferimento locale sul cerchio: X lungo il muro, +Y verso il muro."""
    p = c53_at(a, r)
    return put(mb, p.x, p.y, z, rz-a)


def c53_loop(mb, c, r, t, col, n=10, ax='z', reg=None):
    """Anello leggero in un solo giro di tubo: anelli da tenda, legature, maniglie."""
    Q = [2*math.pi*i/n for i in range(n+1)]
    P = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    tube(mb, [Vector(c)+Vector(P(a)) for a in Q], t, col=col, n=5, reg=reg or PLASTER, k=1, caps=False)


def c53_cord(mb, a, b, t, col, t1=None, reg=None):
    """Filo sottile tra due punti: frange e maglie di rete."""
    tube(mb, [a, b], t, t1, col, 4, reg or PLASTER, 1, caps=False)


def c53_arc(mb, a0, a1, r0, r1, z0, z1, col, bev=.008, sd=0.):
    """Asse curva a sezione smussata che segue il cerchio, con le due teste chiuse."""
    b = min(bev, (r1-r0)*.45, (z1-z0)*.45)
    S = [(r0+b, z0), (r1-b, z0), (r1, z0+b), (r1, z1-b), (r1-b, z1), (r0+b, z1), (r0, z1-b), (r0, z0+b)]
    n = max(2, round(abs(a1-a0)/2.5))
    L = math.radians(a1-a0)*(r0+r1)/2
    shade = lambda u, v: .90+.16*n3((u*L*2.2, v*2, sd), 1.7)
    with tint(mb, col):
        for i in range(8):
            (ra, za), (rb, zb) = S[i], S[(i+1) % 8]
            f = lambda u, v: c53_at(lerp(a0, a1, u), lerp(ra, rb, v), lerp(za, zb, v))
            sheet(mb, f, n, 1, W_PAINT[1], shade, lambda u, v, i=i: (tri_wave(u*L/1.3+sd), .12+.09*(i+v)), flip=True, smooth=i % 2 == 0)
        for a, rev in ((a0, True), (a1, False)):
            V = [c53_at(a, r, z) for r, z in S]
            us = [(.3+(r-r0)*1.5, .3+(z-z0)*1.5) for r, z in S]
            quad(mb, V[::-1] if rev else V, W_PAINT[1], .85, us[::-1] if rev else us)


def c53_pad(mb, a0, a1, r0, r1, z0, z1, col, e=3.2, n=24):
    """Materasso curvo: volume pieno e morbido che segue il cerchio, con le teste tonde."""
    rc, hr, zc, hz = (r0+r1)/2, (r1-r0)/2, (z0+z1)/2, (z1-z0)/2
    sgn = lambda q: math.copysign(abs(q)**(2/e), q)

    def f(u, v):
        w = .5-.5*math.cos(math.pi*u)
        k = max(0., 1-abs(2*w-1)**14)**.4
        t = 2*math.pi*v
        return c53_at(lerp(a0, a1, w), rc+hr*(.90+.10*k)*sgn(math.cos(t))*(1 if k > 0 else 0), zc+hz*k*sgn(math.sin(t)))
    with tint(mb, col):
        sheet(mb, f, n, 14, PLASTER, lambda u, v: .84+.16*math.sin(2*math.pi*v), lambda u, v: (.1+.6*tri_wave(u*3), .1+.6*tri_wave(v*2)), flip=True)


def c53_path(P, s):
    """Punto alla frazione s della lunghezza di una spezzata (raggio, quota)."""
    D = [math.dist(a, b) for a, b in zip(P, P[1:])]
    q = max(0., min(1., s))*sum(D)
    for a, b, d in zip(P, P[1:], D):
        if q <= d or b is P[-1]:
            t = min(1., q/d)
            return lerp(a[0], b[0], t), lerp(a[1], b[1], t)
        q -= d


def c53_cover(mb, a0, a1, P, nu, nv, color, puff=.010, rough=.0, sd=0., m=3, wave=0.):
    """Coperta a riquadri cuciti: P = profilo (raggio, quota) dal bordo verso il centro della stanza a quello verso il muro."""
    P = [tuple(p) for p in P]

    def pt(u, v):
        r, z = c53_path(P, v)
        lie = max(0., min(1., (r-P[0][0]-.05)/.08))
        z += rough*lie*(.6+n3((u*4.2, v*2.6, sd), 1.))
        r -= wave*(1-lie)*(.5+.5*math.sin(u*21+sd))
        return c53_at(lerp(a0, a1, u), r, z)
    for i in range(nu):
        for j in range(nv):
            c = hx(color(i, j))

            def f(u, v):
                U, V = (i+u)/nu, (j+v)/nv
                p = pt(U, V)
                h = puff*(math.sin(math.pi*u)*math.sin(math.pi*v))**.5 if puff else 0.
                r, _ = c53_path(P, V)
                if r > P[0][0]+.05:
                    p.z += h
                    return p
                return c53_at(lerp(a0, a1, U), math.hypot(p.x, p.y+C53_R)-h*.6, p.z)
            sh = lambda u, v: tuple(q*(.74+.30*(max(0., math.sin(math.pi*u)*math.sin(math.pi*v)))**.4) for q in c)
            sheet(mb, f, m, m, PLASTER, sh, lambda u, v: (.15+.07*(i % 8+u), .15+.10*(j % 6+v)))
    for v, w in ((0, .007), (1, .007)):                                                           # orlo: da' spessore alla stoffa
        tube(mb, [pt(q/16, v) for q in range(17)], w, col=color(0, 0), n=5, reg=PLASTER, k=1)
    for u in (0, 1):
        tube(mb, [pt(u, q/16) for q in range(17)], .007, col=color(0, 0), n=5, reg=PLASTER, k=1)
    return pt


def c53_curtain(mb, a0, a1, r, z0, z1, col, hem, folds=6, tie=None, sd=0.):
    """Tenda raccolta sul ferro: pieghe piene, balza in fondo; tie = quota del cordone che la stringe."""
    def f(u, v, back=0.):
        z = lerp(z0, z1, v)
        pinch = 0. if tie is None else .62*math.exp(-((z-tie)/.17)**2)
        a = lerp(a0, a1, .5+(u-.5)*(1-pinch))
        d = (.010+.014*(1-v)**.6)*(1-.4*pinch)
        return c53_at(a, r+d*math.sin(u*folds*2*math.pi+sd+.5*math.sin(3*v))+back, z)
    c, h = hx(col), hx(hem)
    band = lambda v: h if v < .09 else c
    for back in (0., .008):
        g = lambda u, v, back=back: f(u, v, back)
        for v0, v1, q in ((0., .09, h), (.09, 1., c)):
            sheet(mb, lambda u, v: g(u, lerp(v0, v1, v)), folds*5, 1 if v0 == 0 else 7, PLASTER, lambda u, v: tuple(x*(.80-.24*math.sin(u*folds*2*math.pi+sd+.5*math.sin(3*lerp(v0, v1, v)))) for x in q), lambda u, v: (.1+.6*u, .1+.6*lerp(v0, v1, v)), flip=back > 0)
    for i in range(folds+1):
        with c53_put(mb, lerp(a0, a1, i/folds), r, z1+.014):
            c53_loop(mb, (0, 0, 0), .020, .004, '#8E5E34', 9, 'x', W_PAINT[1])
    if tie is not None:
        am, w = (a0+a1)/2, math.radians(abs(a1-a0))*r*.20
        with c53_put(mb, am, r, tie):
            tube(mb, [(w*math.cos(q*.7854), .036*math.sin(q*.7854)+.004, .012*math.sin(q*.7854)) for q in range(9)], .008, col=hem, n=6, reg=PLASTER)
            soft(mb, (0, -.040, -.02), (.030, .024, .036), hem, 2, .05, 9, 6)
            for s in (-1, 1):
                rod(mb, (0, -.038, 0), (s*.018, -.046, -.12), .005, hem, .009, 6)


def c53_lash(mb, a, r, z, rad, turns=3):
    """Legatura di corda attorno a un ritto: qui si lega, non si pianta."""
    p = c53_at(a, r, z)
    n = turns*7
    P = [p+Vector((rad*math.cos(.8976*i), rad*math.sin(.8976*i), .015*(i/7-turns/2))) for i in range(n+1)]
    tube(mb, P, .0085, col=C53_ROPE, n=4, reg=THATCH, k=1, caps=False)


def c53_plate(mb, pts, y, d, col, k=.92, sh=1., reg=None):
    """Sagoma intagliata: poligono (x, z) in senso antiorario, spesso d, rivolto verso -Y."""
    cx, cz = (sum(p[i] for p in pts)/len(pts) for i in (0, 1))
    ring = lambda q, yy: [(cx+(x-cx)*q, yy, cz+(z-cz)*q) for x, z in pts]
    A, B, F = ring(1, y), ring(1, y-d*.6), ring(k, y-d)
    us = [(.4+(x-cx)*.8, .4+(z-cz)*.8) for x, z in pts]
    reg = reg or PLASTER
    n = len(pts)
    with tint(mb, col):
        for P, Q, s in ((A, B, .62), (B, F, .86)):
            for i in range(n):
                j = (i+1) % n
                quad(mb, [P[i], P[j], Q[j], Q[i]], reg, s*sh, [us[i], us[j], us[j], us[i]])
        quad(mb, F, reg, sh, us)


def c53_band(mb, pts, w, t, W, col, k=5):
    """Cinghia piatta lungo una curva: larghezza w nella direzione W, spessore t."""
    P = [Vector(p) for p in pts]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    C_ = []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]
        for j in range(k):
            q = j/k
            C_.append(.5*(2*b+(c-a)*q+(2*a-5*b+4*c-d)*q*q+(3*b-a-3*c+d)*q**3))
    C_.append(P[-2])
    m = len(C_)-1
    W = Vector(W).normalized()

    def ring(i):
        T = (C_[min(i+1, m)]-C_[max(i-1, 0)]).normalized()
        N = T.cross(W).normalized()
        return [C_[i]+W*(w/2*a)+N*(t/2*b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    G = [ring(i) for i in range(m+1)]
    with tint(mb, col):
        for e in range(4):
            sheet(mb, lambda u, v: G[round(u*m)][(e+round(v)) % 4], m, 1, PLASTER, (.78, .92, 1., .92)[e], lambda u, v: (.1+.7*u, .3+.1*v), flip=False)
        quad(mb, G[0][::-1], PLASTER, .8)
        quad(mb, G[m], PLASTER, .8)


def c53_leaf(x, z, L, w, deg):
    """Foglia a sei punte per i fregi dipinti."""
    a = math.radians(deg)
    P = [(0, 0), (L*.35, -w), (L*.75, -w*.7), (L, 0), (L*.75, w*.7), (L*.35, w)]
    return [(x+p*math.cos(a)-q*math.sin(a), z+p*math.sin(a)+q*math.cos(a)) for p, q in P]


def c53_disc(x, z, r, n=12):
    return [(x+r*math.cos(2*math.pi*i/n), z+r*math.sin(2*math.pi*i/n)) for i in range(n)]


# ---------- cose di chi ci dorme
def c53_sewing(m, Q):
    """Una camiciola da bambino cucita a meta': una manica e' ancora staccata, l'ago e' rimasto nel filo."""
    with put(m, 0, 0, 0, 0, -90):
        c53_plate(m, [(-.10, -.13), (.10, -.13), (.095, .05), (.07, .12), (.03, .13), (0, .105), (-.03, .13), (-.07, .12), (-.095, .05)], 0, .012, '#E4D6B8', .96)
        c53_plate(m, [(-.115, .015), (-.075, .115), (-.105, .125), (-.215, .045), (-.180, -.015)], -.001, .013, '#E4D6B8', .94)
        c53_plate(m, [(.130, .035), (.225, -.055), (.262, -.005), (.165, .115), (.140, .100)], 0, .012, '#D8C8A6', .94)
        c53_plate(m, [(-.065, -.11), (.0, -.105), (.005, -.045), (-.060, -.05)], -.012, .004, C53_BRICK, .94)
    for i in range(7):
        rod(m, (.088+.004*i, .040+.011*i, .014), (.096+.004*i, .044+.011*i, .014), .0022, C53_BRICK, n=5)
    tube(m, [(.115, .11, .014), (.16, .16, .006), (.21, .12, .010), (.235, .10, .006)], .0018, col=C53_BRICK, n=5)
    rod(m, (.232, .102, .006), (.285, .085, .007), .0018, '#C8C4BC', .0008, 6)
    turn(m, [(.019, 0, .8), (.019, .006, 1), (.013, .008, .9), (.014, .020, 1), (.013, .034, .9), (.019, .036, 1), (.019, .042, 1), (0, .042, 1)], C53_BRICK, (-.15, -.10, 0), PLASTER, 14)


def c53_drawing(m, Q):
    """Disegno di bambino appeso al filo: un albero grandissimo, un padre con l'ascia posata, un figlio per mano."""
    f = lambda u, v, d=0.: Vector(((u-.5)*.27, d-.010*math.sin(math.pi*u)-.006*math.sin(3*v), .20*v))
    sheet(m, f, 8, 6, PLASTER, lambda u, v: tuple(q*(.93+.08*v) for q in hx('#EBDDBA')), lambda u, v: (.2+.4*u, .2+.3*v))
    sheet(m, lambda u, v: f(u, v, .004), 8, 6, PLASTER, lambda u, v: tuple(q*.8 for q in hx('#EBDDBA')), None, flip=True)
    y = -.012
    c53_plate(m, [(-.075, .02), (-.050, .02), (-.054, .10), (-.070, .10)], y, .002, '#8A4E30')
    for z, w in ((.075, .055), (.105, .046), (.135, .034)):
        c53_plate(m, [(-.062-w, z), (-.062+w, z), (-.062, z+.050)], y-.001, .002, C53_GREEN)
    c53_plate(m, c53_disc(.095, .160, .017, 10), y, .002, C53_OCHRE)
    for x, h, c in ((.020, .080, C53_TEAL), (.068, .052, C53_BRICK)):
        c53_plate(m, [(x-.014, .022), (x+.014, .022), (x+.006, h), (x-.006, h)], y, .002, c)
        c53_plate(m, c53_disc(x, h+.010, .011, 8), y, .002, '#D9A070')
    rod(m, (.026, y-.002, .062), (.062, y-.002, .042), .0022, '#8A4E30', n=5)
    for x in (-.10, .10):
        box(m, Q, (x, -.006, .203), (.011, .020, .048), C53_SLAT, 2, bev=.003)


def c53_acorns(m, Q):
    """Undici ghiande in fila su una stecca, una per ogni uomo che manca; in fondo c'e' un cappuccio vuoto."""
    box(m, Q, (0, 0, .006), (.46, .042, .012), '#7E5230', 0, bev=.004)
    for i in range(12):
        x = -.203+.0369*i
        turn(m, [(.006, 0, .7), (.0135, .003, .9), (.0150, .011, 1), (.0135, .014, .8)], '#7A5234', (x, 0, .011), PLASTER, 12)
        if i < 11:
            turn(m, [(.0125, .012, .8), (.0130, .022, 1), (.0095, .034, 1), (.003, .040, 1), (0, .042, .8)], ('#C08A44', '#A87438', '#B8803C')[i % 3], (x, 0, .011), PLASTER, 12)


def c53_flute(m, Q):
    """Flauto di sambuco: due legature consumate dalle dita di chi suonava la sera."""
    rod(m, (-.17, 0, .014), (.17, 0, .014), .0135, '#C89A5C', .0115, 14, W_PAINT[1])
    for i in range(6):
        soft(m, (-.02+.027*i, 0, .0235), (.010, .010, .004), '#5A3A26', 2, 0, 8, 4)
    box(m, Q, (-.125, 0, .026), (.018, .010, .004), '#5A3A26', 0, bev=.001)
    for x, c in ((-.085, C53_BRICK), (.145, C53_TEAL)):
        for i in range(4):
            c53_loop(m, (x+.0045*i, 0, .014), .0140, .0026, c, 10, 'x')
    tube(m, [(.150, -.012, .012), (.175, -.035, .005), (.165, -.075, .004), (.190, -.10, .004)], .003, col=C53_TEAL, n=5)


def c53_bird(mb, x, y, z, rz):
    """Merlo intagliato, ancora mezzo grezzo."""
    with put(mb, x, y, z, rz):
        turn(mb, [(.028, 0, .7), (.030, .006, 1), (.026, .012, 1), (0, .013, 1)], '#7E5230', (0, 0, 0), W_PAINT[1], 14)
        rod(mb, (0, 0, .012), (0, 0, .034), .004, '#7E5230')
        with put(mb, 0, 0, .046, 0, 0, -18):
            soft(mb, (0, 0, -.020), (.095, .050, .050), '#C08A50', 2.2, .02, 11, 7, W_PAINT[1])
            soft(mb, (.042, 0, .008), (.040, .036, .036), '#C08A50', 2, .02, 9, 6, W_PAINT[1])
            rod(mb, (.056, 0, .026), (.082, 0, .024), .006, '#8A5636', .001, 8)
            soft(mb, (-.066, 0, -.004), (.070, .026, .012), '#A87040', 2.4, .02, 10, 6, W_PAINT[1])
        soft(mb, (.052, -.013, .078), (.006, .006, .006), '#3A2A22', 2, 0, 6, 5)


def c53_sock(mb, x, y, z, col, s=1):
    """Calza di lana stesa ad asciugare: x, y, z e' il bordo in alto."""
    P = [(x, y, z), (x, y-.004, z-.09), (x+.004*s, y-.004, z-.15), (x+.030*s, y-.004, z-.195), (x+.085*s, y-.004, z-.205)]
    tube(mb, P, .030, .026, col, 9, PLASTER, 3)
    soft(mb, (x+.088*s, y-.004, z-.232), (.070, .052, .052), C53_CREAM, 2, .02, 9, 6)
    for i in range(3):
        c53_loop(mb, (x, y, z-.008-.011*i), .029, .0065, C53_CREAM, 12)


def c53_ribbon_bow(mb, x, y, z, col):
    """Nastro rosso annodato sul cuscino: due asole, due code. Dice che il letto e' di qualcuno."""
    with put(mb, x, y, z):
        soft(mb, (0, 0, 0), (.036, .034, .022), col, 2.2, .04, 10, 6)
        for s in (-1, 1):
            c53_band(mb, [(0, 0, .010), (s*.045, .030, .034), (s*.085, .034, .018), (s*.050, .010, .006), (0, 0, .010)], .022, .003, (0, .35, 1), col, 5)
            c53_band(mb, [(s*.006, -.005, .012), (s*.030, -.060, .009), (s*.044, -.110, -.004), (s*.066, -.160, -.012)], .022, .003, (1, 0, 0), col, 4)


C53_BEDS = (
    (dict(q=('#4C6A3E', '#E2D2B0', '#7E9058', '#C9923E'), pat=0, throw=('#A8432F', '#E2D2B0'), curtain='#8E3A2A', hem='#C9923E', side=-1),
     dict(q=('#3E6E72', '#D9C08A', '#6E9A94', '#E2D2B0'), pat=1, throw=None, curtain='#4C6A3E', hem='#E2D2B0', side=-1)),
    (dict(q=('#C8B48E', '#B88A72', '#D8C8A6', '#A89A7A'), pat=2, throw=None, curtain='#6E7C58', hem='#A8432F', side=-1),
     dict(q=('#A8432F', '#C9923E', '#E2D2B0', '#7E3E24'), pat=0, throw=None, curtain='#3E6E72', hem='#C9923E', side=-1)),
    (dict(q=('#8E3E2C', '#C46E42', '#D9C08A', '#6E4430'), pat=1, throw=('#3E6E72', '#C9923E'), curtain='#B07C34', hem='#7E3E24', side=-1),
     dict(q=('#5C6A4A', '#C9923E', '#3E5E62', '#E2D2B0'), pat=2, throw=None, curtain='#7E3E24', hem='#D9C08A', side=-1)))


def c53_bed(mb, R, T, b, made, sd):
    """Un letto curvo completo: doghe, materasso, lenzuolo, cuscino e trapunta. T = quota del materasso."""
    for r0, r1 in ((2.785, 2.835), (3.615, 3.665)):
        c53_arc(mb, -16.6, 16.6, r0, r1, T-.24, T-.10, C53_RAIL, .010, sd+r0)
    for i in range(11):
        with c53_put(mb, lerp(-15.2, 15.2, i/10), 3.225, T-.122):
            box(mb, R, (0, 0, 0), (.095, .80, .022), C53_SLAT, 1, bev=.005)
    c53_pad(mb, -15.6, 15.6, 2.848, 3.602, T-.112, T, '#D8C6A0')
    w = .20 if made else .24
    for q, dz, s in ((0, 0, 1.), (1, .070, .92)):
        with c53_put(mb, -11.6+.4*q, 3.225+(0 if made else .03*q), T-.012+dz, 0 if made else 7*q):
            soft(mb, (0, 0, 0), (.33*s, .58*s, .125), C53_CREAM if q else b['q'][0], 3.0, .02 if made else .07, 17, 9)
    c = b['q']
    if b['pat'] == 0:
        color = lambda i, j: c[1] if (i+j) % 2 == 0 else c[(0, 2, 3)[(i*2+j) % 3]]
    elif b['pat'] == 1:
        color = lambda i, j: c[(i+abs(j-2)) % 4]
    else:
        color = lambda i, j: c[0] if j in (0, 5) or i in (0, 9) else c[1+(i//2+j) % 3]
    P = [(2.842, T-.060), (2.846, T-.004), (2.880, T+.022), (3.560, T+.022), (3.600, T-.004), (3.606, T-.05)]
    a0 = -7.7 if made else -6.4
    top = c53_cover(mb, a0, 15.75, P, 10, 6, color, .007 if made else .014, .0 if made else .030, sd, 3 if T < 1 else 2)
    foldc = C53_CREAM if made else '#D9C9A4'                                                       # risvolto del lenzuolo
    P2 = [(r, z+(.016 if made else .045)) for r, z in P]
    c53_cover(mb, a0-.9, a0+(1.8 if made else 2.4), P2, 1, 6, lambda i, j: foldc, .004, .0 if made else .022, sd)
    if b['throw']:
        t = b['throw']
        P3 = [(2.768, T-.27), (2.768, T+.020), (2.795, T+.058), (2.850, T+.064), (3.44, T+.064)]
        pt = c53_cover(mb, -2.6, 7.6, P3, 7, 5, lambda i, j: t[1] if i in (1, 5) else t[0], .0, .016, sd+4, 3, .012)
        for i in range(29):
            p = pt(i/28, 0)
            c53_cord(mb, p, p+Vector((0, 0, -.045)), .0035, t[i // 2 % 2], .005)
    return top


def p_c53_curved_bunk(R, k=0):
    """Modulo di cuccetta curva a due piani: segue il muro tondo, i ritti sono tronchetti legati, si sale dai pioli.
    k = 0: sotto chi rammenda (cucito a meta'), sopra un padre (disegno del figlio). k = 1: sotto il letto rifatto col nastro rosso, sopra chi conta le ghiande.
    k = 2: sotto chi suona il flauto, sopra chi intaglia uccelli. Origine sul muro a terra, a meta' del settore di 36 gradi."""
    mb = MB()
    k %= 3
    lo, up = C53_BEDS[k]
    H, T0, T1, A = 2.28, .52, 1.57, 16.85
    for s in (-1, 1):                                                                             # ritti di tronco appena incurvati
        for r in (2.815, 3.640):
            bow = R.uniform(.25, .55)
            tube(mb, [c53_at(s*A, r), c53_at(s*(A-bow*.7), r, .55), c53_at(s*(A-bow), r+.006, 1.15), c53_at(s*(A-bow*.4), r, 1.80), c53_at(s*A, r, H)], .050, .043, C53_BARK, 14, W_PAINT[1], 5, .05)
            with c53_put(mb, s*A, r, H):
                turn(mb, [(.044, -.012, .8), (.044, .004, .9), (.034, .014, 1.1), (0, .016, 1.1)], '#D9A868', (0, 0, 0), PLASTER, 14)
        for z0, z1 in ((T0-.22, T1-.98), (T1-.22, T1+.10)):                                       # testate a stecche fra ritto davanti e ritto dietro
            for i in range(3):
                z = lerp(z0, z1+.18, i/2)
                with c53_put(mb, s*(A-.25), 3.2275, z):
                    box(mb, R, (0, 0, 0), (.026, .78, .085), (C53_SLAT, C53_RAIL, C53_SLAT)[i], 1, bev=.008)
        with c53_put(mb, s*A, 3.2275, H-.10):
            box(mb, R, (0, 0, 0), (.045, .80, .055), C53_RAIL, 1, bev=.010)
        for r, z in ((2.815, T0-.17), (2.815, T1-.17), (2.815, H-.10), (3.640, T1-.17)):
            c53_lash(mb, s*(A-.25), r, z, .056, 3)
    c53_arc(mb, -A, A, 2.785, 2.835, H-.145, H-.055, C53_RAIL, .012, 1.)                           # cornice alta con il fregio dipinto
    c53_arc(mb, -A, A, 3.615, 3.655, H-.135, H-.065, C53_RAIL, .010, 2.)
    paint = (C53_GREEN, C53_BRICK, C53_TEAL)[k]
    for i in range(13):
        with c53_put(mb, lerp(-14.2, 14.2, i/12), 2.7855, H-.100):
            if i % 2:
                c53_plate(mb, c53_disc(0, 0, .015, 10), .001, .006, C53_OCHRE)
            else:
                for q in ((0, 180) if k != 1 else (45, 135)):
                    c53_plate(mb, c53_leaf(0, -.012 if k == 1 else 0, .046, .014, q), .001, .006, paint)
    top0 = c53_bed(mb, R, T0, lo, k == 1, 3.+k)
    top1 = c53_bed(mb, R, T1, up, False, 7.+2*k)
    for T in (T0, T1):                                                                            # schienale a due stecche curve e mensolina per le cose care
        for i in range(2):
            c53_arc(mb, -16.4, 16.4, 3.632, 3.654, T+.09+.12*i, T+.18+.12*i, (C53_SLAT, C53_RAIL)[i], .006, T+i)
        if k == 0 and T == T1:                                                                    # qui dietro pende il filo col disegno
            continue
        c53_arc(mb, -8.2, 1.2, 3.500, 3.655, T+.312, T+.334, '#8A5A36', .006, T)
        for a in (-7, 0):
            with c53_put(mb, a, 3.63, T+.312):
                c53_plate(mb, [(-.016, -.085), (.016, -.085), (.016, 0), (-.016, 0)], 0, .020, C53_RAIL, reg=W_PAINT[1])
                seg(mb, R, (0, -.012, -.075), (0, -.105, -.006), (.022, .018), C53_RAIL, .004)
    aL = 10.4                                                                                     # la scaletta: un montante in piu', i pioli arrivano al ritto
    for i in range(2):                                                                            # sponda alta: si ferma al varco della scaletta
        c53_arc(mb, -A+.6, aL, 2.788, 2.812, T1+.075+.125*i, T1+.140+.140*i, (C53_SLAT, C53_RAIL)[i], .008, 5.+i)
    for a in (-11, -4, 3):
        with c53_put(mb, a, 2.8245, T1+.075):
            box(mb, R, (0, 0, .03), (.045, .022, .36), C53_BARK, 2, bev=.006)
    tube(mb, [c53_at(aL, 2.798, 0), c53_at(aL+.25, 2.798, .7), c53_at(aL-.1, 2.798, 1.4), c53_at(aL, 2.798, T1+.36)], .031, .027, C53_BARK, 12, W_PAINT[1], 5, .04)
    with c53_put(mb, aL, 2.798, T1+.36):
        soft(mb, (0, 0, -.012), (.062, .062, .040), '#D9A868', 2.2, .02, 12, 8)
    for i in range(5):
        z = .245+.262*i
        p, q = c53_at(aL-1.0, 2.792, z), c53_at(A-.2, 2.806, z)
        rod(mb, p, q, .0165, '#C89458', .0165, 10, W_PAINT[1])
        soft(mb, p-Vector((0, 0, .019)), (.030, .040, .038), '#D9A868', 2.4, .02, 10, 6)
    for z in (.42, T1-.10):
        c53_lash(mb, aL, 2.798, z, .037, 3)
    for T, b, z in ((T0, lo, T1-.275), (T1, up, H-.180)):                                          # tende: ferro tondo di legno, raccolte dalla parte del capo
        for a0, a1 in zip(range(-16, 16, 4), range(-12, 20, 4)):
            rod(mb, c53_at(a0, 2.872, z), c53_at(a1, 2.872, z), .010, '#7E5230', n=8, reg=W_PAINT[1])
        for s in (-1, 1):
            with c53_put(mb, s*15.9, 2.86, z):
                box(mb, R, (0, 0, .02), (.030, .040, .080), C53_BARK, 2, bev=.006)
        low = T+.10
        c53_curtain(mb, -15.8, -12.0, 2.872, low, z-.034, b['curtain'], b['hem'], 5, lerp(low, z, .42), T)
        if T == T0:
            c53_curtain(mb, 12.9, 15.6, 2.872, low, z-.034, b['curtain'], b['hem'], 3, None, T+2)
    if k == 0:
        p = c53_at(2.6, 3.20, T0+.082)
        prop(mb, 'keepsake', 'c53_cucito', c53_sewing, p.x, p.y, p.z, 14)
        P = [c53_at(lerp(-16.2, 16.2, i/8), 3.60, H-.10-.16*(1-(i/4-1)**2)) for i in range(9)]
        tube(mb, P, .004, col=C53_ROPE, n=5, reg=THATCH)
        p = c53_at(1.0, 3.590, H-.262-.205)
        prop(mb, 'picture', 'c53_disegno', c53_drawing, p.x, p.y, p.z, -1)
        for a, s in ((7.6, 1), (9.7, 1)):
            z = H-.10-.16*(1-(a/16.2)**2)
            with c53_put(mb, a, 3.592, z):
                c53_sock(mb, 0, 0, .014, '#6E7E8A', s)
        with c53_put(mb, -3.5, 3.575, T0+.334):
            folded(mb, R, .10, 0, 0, .22, .13, 2, ('#C9A05A', '#A8453A'))
            turn(mb, [(.040, 0, .7), (.052, .010, .9), (.055, .050, 1), (.050, .056, .9), (.044, .020, .5), (0, .016, .5)], '#8A5A36', (-.10, 0, 0), W_PAINT[1], 16)
            for i, c in enumerate((C53_BRICK, C53_TEAL, C53_OCHRE)):
                soft(mb, (-.118+.018*i, .012*(-1)**i, .030), (.036, .036, .036), c, 2, .03, 10, 7)
    elif k == 1:
        with c53_put(mb, -11.2, 3.06, T0+.176):
            c53_ribbon_bow(mb, .02, .02, 0, '#B8342A')
        for s in (-1, 1):                                                                         # le pantofole di feltro, ancora pari
            with c53_put(mb, -5+1.1*s, 2.95, 0):
                soft(mb, (0, 0, 0), (.088, .25, .030), '#6E4430', 2.8, .02, 16, 6)
                soft(mb, (0, .055, .010), (.092, .15, .075), '#5C6A4A', 2.3, .02, 16, 9)
                tube(mb, [(-.038, .02, .046), (-.036, -.07, .034), (0, -.115, .034), (.036, -.07, .034), (.038, .02, .046)], .011, col='#A8432F', n=7, reg=PLASTER)
        with c53_put(mb, -3.5, 3.575, T1+.334):
            prop(mb, 'keepsake', 'c53_ghiande', c53_acorns, 0, 0, 0, 0)
        with c53_put(mb, -4.5, 3.575, T0+.334):
            clay_mug(mb, R, 0, 0, 0, '#4E6A72', 200)
    else:
        p = c53_at(-.2, 3.10, T0+.090)
        prop(mb, 'instrument', 'c53_flauto', c53_flute, p.x, p.y, p.z, 24)
        for i, a in enumerate((-6.6, -3.8, -.8)):
            p = c53_at(a, 3.575, T1+.334)
            c53_bird(mb, p.x, p.y, p.z, (-20, 160, -70)[i])
        with c53_put(mb, -3.5, 3.575, T0+.334):
            jar(mb, -.10, 0, 0, C53_TEAL, .11, .042)
            candle(mb, R, .08, 0, 0)
        with c53_put(mb, 5.6, 2.780, T1+.285):                                                     # berretto e sciarpa buttati sulla sponda
            c53_scarf(mb, 0, 0, 0, (C53_OCHRE, C53_BRICK), .30, .20, .030)
    return mb


# ---------- cassa ai piedi del letto
def c53_sweater(mb, x, y, z):
    """Maglione di lana piegato, collo a coste e fascia a rombi; una manica scavalca l'orlo della cassa."""
    a, b = '#46603A', '#E2D2B0'
    with put(mb, x, y, z):
        soft(mb, (0, 0, 0), (.50, .29, .085), a, 4.2, .04, 20, 7)
        soft(mb, (.004, .006, .065), (.47, .27, .065), a, 4.0, .05, 20, 7)
        for i in range(9):
            with put(mb, -.18+.045*i, -.045, .1285, 45):
                soft(mb, (0, 0, -.004), (.026, .026, .010), b if i % 2 else '#C9923E', 5, 0, 8, 4)
        for i in range(3):
            tube(mb, [(-.085+.004*i, .10, .126+.010*i), (-.05, .055, .130+.010*i), (0, .042, .131+.010*i), (.05, .055, .130+.010*i), (.085-.004*i, .10, .126+.010*i), (.05, .125, .128+.010*i), (-.05, .125, .128+.010*i), (-.085+.004*i, .10, .126+.010*i)], .0085, col=b, n=5, reg=PLASTER, k=2)
        P = [(.150, .040, .085), (.162, -.080, .125), (.166, -.165, .156), (.163, -.225, .125), (.159, -.240, .030), (.158, -.242, -.040)]
        tube(mb, P, .036, .033, a, 10, PLASTER, 3)
        for i in range(4):
            c53_loop(mb, (.158, -.242, -.046-.013*i), .031, .0085, b, 14)
        soft(mb, (.158, -.242, -.096), (.056, .056, .016), '#8A7A5C', 2.4, 0, 12, 5)


def p_c53_footlocker(R, k=0):
    """Cassa personale ai piedi del letto: tavole incastrate e cavicchi, niente ferro. Ognuno l'ha dipinta con quel che gli mancava:
    k = 0 il bosco di casa, k = 1 un cuore di foglie, k = 2 due uccelli e il sole; questa e' rimasta aperta, col maglione dentro."""
    mb = MB()
    k %= 3
    w, d, h, t = .80, .42, .34, .026
    body = ('#5E7450', '#9A4632', '#47707A')[k]
    trim = ('#A8703C', '#8A5A36', '#B47C44')[k]
    is_open = k == 2
    box(mb, R, (0, 0, .062), (w-.05, d-.05, .024), '#7E5230', 0, bev=.004)
    for s in (-1, 1):
        for i in range(2):
            z = .055+.140*i
            box(mb, R, (0, s*(d/2-t/2-.012), z+.068), (w-.06, t, .137), tuple_hex(body, (.96, 1.06)[i]), 0, bev=.006)
            box(mb, R, (s*(w/2-t/2-.012), 0, z+.068), (t, d-.06, .137), tuple_hex(body, (1.04, .95)[i]), 1, bev=.006)
        for q in (-1, 1):
            box(mb, R, (s*(w/2-.026), q*(d/2-.026), .172), (.052, .052, .344), trim, 2, bev=.010)
            soft(mb, (s*(w/2-.026), q*(d/2-.026), -.004), (.066, .066, .030), '#7E5230', 3, .02, 12, 6)
            for z in (.10, .27):
                with put(mb, s*(w/2-.026), q*(d/2)-(.004 if q > 0 else -.004), z, 0 if q < 0 else 180):
                    c53_plate(mb, c53_disc(0, 0, .009, 8), 0, .008, '#D9A868')
    for s in (-1, 1):
        box(mb, R, (0, s*(d/2-.020), .048), (w-.10, .034, .040), trim, 0, bev=.008)
        for q in (-1, 1):                                                                         # maniglie di corda con i nodi davanti
            soft(mb, (s*(w/2-.004), q*.085, .222), (.036, .036, .036), C53_ROPE, 2, .05, 10, 7, THATCH)
        x = s*(w/2+.004)
        tube(mb, [(x, -.085, .240), (x+s*.028, -.070, .200), (x+s*.036, 0, .168), (x+s*.028, .070, .200), (x, .085, .240)], .011, col=C53_ROPE, n=8, reg=THATCH)
    y = -d/2+.013
    if k == 0:                                                                                    # tre abeti e la casetta
        for x, s in ((-.24, 1.), (-.13, .72), (.25, .88)):
            c53_plate(mb, [(x-.009, .078), (x+.009, .078), (x+.009, .11), (x-.009, .11)], y, .008, '#7E5230')
            for i in range(3):
                q = (.062-.014*i)*s
                z = .100+.052*s*i
                c53_plate(mb, [(x-q, z), (x+q, z), (x, z+.078*s)], y-.002*i, .009, ('#D9C08A', '#C9B27A', '#E2D2B0')[i])
        c53_plate(mb, [(.01, .078), (.12, .078), (.12, .155), (.01, .155)], y, .008, C53_CREAM)
        c53_plate(mb, [(-.008, .152), (.138, .152), (.065, .222)], y, .012, C53_BRICK)
        c53_plate(mb, [(.052, .078), (.080, .078), (.080, .125), (.052, .125)], y-.008, .004, '#7E5230')
        c53_plate(mb, c53_disc(.165, .262, .020), y, .008, C53_OCHRE)
    elif k == 1:                                                                                  # cuore di foglie fra due rametti
        heart = lambda q: (.0066*16*math.sin(q)**3, .170+.0056*(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q)))
        for i in range(20):
            q0, q1 = math.pi*i/10, math.pi*(i+.92)/10
            (xa, za), (xb, zb) = heart(q0), heart(q1)
            c53_plate(mb, c53_leaf(xa, za, max(.020, math.dist((xa, za), (xb, zb))), .0085, math.degrees(math.atan2(zb-za, xb-xa))), y-.001*(i % 2), .009, (C53_CREAM, '#C9B27A')[i % 2])
        c53_plate(mb, c53_disc(0, .170, .017), y, .010, C53_OCHRE)
        for a in range(4):
            c53_plate(mb, c53_leaf(.024*math.cos(math.pi*a/2+.785), .170+.024*math.sin(math.pi*a/2+.785), .026, .008, 90*a+45), y, .008, C53_CREAM)
        for s in (-1, 1):
            c53_plate(mb, [(s*.255-.004, .090), (s*.255+.004, .090), (s*.255+.003, .262), (s*.255-.003, .262)], y, .006, '#C9B27A')
            for i in range(4):
                for q in (-1, 1):
                    c53_plate(mb, c53_leaf(s*.255+q*.004, .108+.038*i, .050-.006*i, .012, 90-q*52), y, .008, (C53_CREAM, C53_OCHRE)[i % 2])
            c53_plate(mb, c53_leaf(s*.255, .255, .034, .010, 90), y, .008, C53_CREAM)
    else:                                                                                         # due uccelli verso il sole
        c53_plate(mb, c53_disc(0, .165, .034, 16), y, .010, C53_OCHRE)
        for i in range(12):
            a = 30*i
            q = math.radians(a)
            c53_plate(mb, c53_leaf(.044*math.cos(q), .165+.044*math.sin(q), .030, .007, a), y, .007, C53_OCHRE)
        for s in (-1, 1):
            body_ = [(.105, .180), (.135, .150), (.200, .140), (.255, .170), (.310, .175), (.262, .198), (.200, .205), (.160, .212), (.130, .205)]
            pts = [(s*px, pz) for px, pz in body_]
            c53_plate(mb, pts if s > 0 else pts[::-1], y, .009, C53_CREAM)
            wing = [(.175, .175), (.245, .165), (.275, .255), (.225, .235)]
            pts = [(s*px, pz) for px, pz in wing]
            c53_plate(mb, pts if s > 0 else pts[::-1], y-.007, .006, C53_BRICK)
            c53_plate(mb, c53_disc(s*.140, .190, .005, 6), y-.008, .003, '#5A3A26')
            c53_plate(mb, c53_leaf(s*.215, .092, .050, .012, 90-s*70), y, .007, '#8FA070')
    o = MB()                                                                                      # coperchio, con la cerniera di corda sul dietro
    for i in range(3):
        q = (i-1)*(d+.02)/3
        lift = .014 if i == 1 else 0.
        with put(o, 0, d/2+q-.0, .022+lift, 0, (9, 0, -9)[i]):
            box(o, R, (0, 0, 0), (w+.03, (d+.02)/3+.004, .030), tuple_hex(body, (1.08, 1., .94)[i]), 0, bev=.007)
    for s in (-1, 1):
        for i in range(3):
            q = (i-1)*(d+.02)/3
            with put(o, s*(w/2-.10), d/2+q, .042+(.014 if i == 1 else 0), 0, (9, 0, -9)[i]):
                box(o, R, (0, 0, 0), (.055, (d+.02)/3+.004, .016), trim, 1, bev=.005)
    with put(o, 0, d/2, .0505, 0, -90):
        for a in range(0, 360, 45):
            c53_plate(o, c53_leaf(.014*math.cos(math.radians(a)), .014*math.sin(math.radians(a)), .046, .013, a), 0, .008, (C53_CREAM, C53_OCHRE)[(a // 45) % 2])
    with put(mb, 0, d/2-.004, .345, 0, 0):                                                         # origine del coperchio: spigolo di dietro
        inv = MB()
        merge(inv, o, 0, -d, 0)
        if is_open:
            for i, v in enumerate(inv.v):
                a = math.radians(-104)
                inv.v[i] = Vector((v.x, v.y*math.cos(a)-v.z*math.sin(a), v.y*math.sin(a)+v.z*math.cos(a)))
        merge(mb, inv)
    for s in (-1, 1):
        c53_loop(mb, (s*.24, d/2+.002, .345), .018, .006, C53_ROPE, 10, 'x', THATCH)
    if is_open:
        box(mb, R, (0, 0, .150), (w-.10, d-.10, .16), '#6A5038', 0, bev=.02)
        folded(mb, R, -.23, 0, .230, .20, .28, 2, ('#C9A05A', '#A8453A'))
        c53_sweater(mb, .09, 0, .228)
        for s in (-1, 1):
            tube(mb, [(s*(w/2-.05), .10, .335), (s*(w/2-.05), .20, .43), (s*(w/2-.05), .262, .545)], .006, col=C53_ROPE, n=6, reg=THATCH)
    else:                                                                                         # laccio di cuoio e bottone di legno
        c53_band(mb, [(0, -d/2-.012, .372), (0, -d/2-.022, .340), (0, -d/2-.018, .285)], .034, .006, (1, 0, 0), '#6E4430')
        with put(mb, 0, -d/2-.018, .302):
            c53_plate(mb, c53_disc(0, 0, .017), 0, .014, '#D9A868')
    return mb


# ---------- amaca
def p_c53_hammock(R, L=2.3, hook=1.70, sag=.95, posts=False):
    """Amaca di rete e tela fra due punti a distanza L e quota hook: ci dorme chi arriva ultimo. La tela e' cucita su una rete da resina, le funi si annodano a due anelli.
    Pezzo libero lungo X; posts=True aggiunge due ritti di prova (nella stanza la reggono i tronchi)."""
    mb = MB()
    X = L*.355
    ax = lambda x: hook-sag*(1-(2*x/L)**2)
    wd = lambda x: .43*(1-.30*(x/X)**2)

    def S(x, v, up=0.):
        q = max(-1., min(1., v))
        y = q*wd(x)
        z = ax(x)+.20*q*q*(1-.35*(x/X)**2)+up
        if abs(v) > 1:                                                                            # oltre l'orlo la stoffa cade dritta
            z -= (abs(v)-1)*wd(x)
            y += math.copysign(.022, v)
        return Vector((x, y, z))
    cols = [C53_CREAM, C53_TEAL, C53_CREAM, C53_OCHRE, C53_CREAM, C53_BRICK, C53_CREAM, C53_OCHRE, C53_CREAM, C53_TEAL, C53_CREAM]
    n = len(cols)
    for i, c in enumerate(cols):
        x0, x1 = lerp(-X, X, i/n), lerp(-X, X, (i+1)/n)
        for dz, fl in ((.0, False), (-.007, True)):
            sheet(mb, lambda u, v: S(lerp(x0, x1, u), lerp(-.70, .70, v), dz+.006*math.sin(v*31)*abs(lerp(x0, x1, u)/X)), 2, 16, PLASTER, lambda u, v: tuple(q*((.70 if fl else .92)+.10*math.sin(v*31)) for q in hx(c)), lambda u, v: (.1+.05*(i+u), .1+.6*v), flip=fl)
    step = 2*X/30
    for s in (-1, 1):                                                                             # la rete ai fianchi: maglie a rombo con i nodi
        for i in range(30):
            for j in range(3):
                x = -X+step*i
                va, vb = s*lerp(.70, 1., j/3), s*lerp(.70, 1., (j+1)/3)
                p, q = (x, x+step) if (i+j) % 2 else (x+step, x)
                c53_cord(mb, S(p, va), S(q, vb), .0042, C53_ROPE, None, THATCH)
                if (i+j) % 2 == 0 and j:
                    soft(mb, S(x+step, va)-Vector((0, 0, .006)), (.013, .013, .013), C53_ROPE, 2, 0, 5, 3, THATCH)
        tube(mb, [S(lerp(-X, X, i/16), s) for i in range(17)], .011, col=C53_ROPE, n=6, reg=THATCH, k=1)
        tube(mb, [S(lerp(-X, X, i/16), s*.70, .001) for i in range(17)], .007, col='#A98A58', n=5, reg=THATCH, k=1)
    for s in (-1, 1):
        ring = Vector((s*L*.445, 0, hook-sag*.195+.03))
        tube(mb, [S(s*X, lerp(-1, 1, i/12)) for i in range(13)], .013, col=C53_ROPE, n=6, reg=THATCH, k=1)
        for i in range(9):
            v = lerp(-1, 1, i/8)
            p = S(s*X, v)
            mid = p.lerp(ring, .5)-Vector((0, 0, .012))
            tube(mb, [p, mid, ring], .0052, col=C53_ROPE, n=5, reg=THATCH, k=2)
            soft(mb, p-Vector((0, 0, .015)), (.028, .028, .030), C53_ROPE, 2, .05, 6, 4, THATCH)
        c53_loop(mb, ring, .030, .009, '#8E5E34', 14, 'y', W_PAINT[1])
        end = Vector((s*L/2, 0, hook))
        for q in (-1, 1):
            tube(mb, [ring+Vector((s*.02, 0, .01)), ring.lerp(end, .5)+Vector((0, .010*q, .004)), end+Vector((-s*.02, .012*q, .010))], .010, col=C53_ROPE, n=7, reg=THATCH)
        u = (end-ring).normalized()
        for i in range(5):                                                                        # il nodo: cinque giri attorno alla fune doppia
            c = ring.lerp(end, .42)+u*(.017*(i-2))
            N = u.cross(Vector((0, 1, 0)))
            tube(mb, [c+(Vector((0, 1, 0))*math.cos(t*.7854)+N*math.sin(t*.7854))*.021 for t in range(9)], .0085, col='#B8965E', n=5, reg=THATCH, k=1)
        c53_loop(mb, end+Vector((0, 0, 0)), .026, .010, C53_ROPE, 12, 'y', THATCH)                 # asola per il gancio o il cavicchio
        if posts:
            pole(mb, R, (s*(L/2+.09), 0, 0), (s*(L/2+.09), 0, hook+.35), .075, C53_BARK)
            rod(mb, (s*(L/2+.09), 0, hook-.03), (s*(L/2-.05), 0, hook+.02), .017, C53_SLAT, .014)
    x = -X*.70
    slope = math.degrees(math.atan(2*sag*abs(2*x/L)/(L/2)))
    p = S(x, 0, .012)
    with put(mb, p.x, p.y, p.z, 0, 0, slope):
        soft(mb, (0, 0, 0), (.30, .47, .125), C53_BRICK, 3.0, .05, 22, 12)
        for q in (-1, 1):
            soft(mb, (0, q*.236, .046), (.055, .030, .030), C53_OCHRE, 2, .05, 9, 6)
    x0, x1 = -.02, X*.80                                                                          # la coperta scivolata da un lato
    c = (C53_GREEN, '#D9C08A')
    for i in range(8):
        a, b = lerp(x0, x1, i/8), lerp(x0, x1, (i+1)/8)
        for up, fl in ((.030, False), (.020, True)):
            f = lambda u, v: S(lerp(a, b, u)+.02*math.sin(v*5), lerp(-1.62, .62, v), up+.012*n3((lerp(a, b, u)*7, v*5, 0), 1.))
            sheet(mb, f, 2, 22, PLASTER, lambda u, v: tuple(q*(.95+.12*math.sin(v*17)) for q in hx(c[1 if i in (1, 6) else 0])), lambda u, v: (.1+.08*(i+u), .1+.6*v), flip=fl)
    for i in range(25):
        x = lerp(x0, x1, i/24)-.0
        p = S(x, -1.62, .025)
        c53_cord(mb, p, p+Vector((0, 0, -.05)), .0034, c[1], .005)
    return mb


# ---------- fascia coi pioli
def c53_bag(mb, R, col, flap):
    """Sacca di tela da spalla: corpo pieno, ribalta con bottone, tracolla sul piolo."""
    soft(mb, (0, -.085, -.52), (.27, .15, .27), col, 3.4, .06, 16, 9)
    c53_plate(mb, [(-.128, -.385), (-.105, -.425), (0, -.448), (.105, -.425), (.128, -.385), (.120, -.280), (-.120, -.280)], -.146, .016, flap, .95)
    soft(mb, (0, -.085, -.295), (.255, .150, .045), flap, 3.4, .03, 18, 6)
    with put(mb, 0, -.162, -.425):
        c53_plate(mb, c53_disc(0, 0, .013, 10), 0, .010, '#D9A868')
    for s in (-1, 1):
        c53_band(mb, [(s*.122, -.085, -.33), (s*.105, -.085, -.18), (s*.030, -.085, -.02), (0, -.085, .024)], .032, .006, (s*.65, .76, 0), '#6E4430', 5)
        c53_loop(mb, (s*.121, -.085, -.312), .017, .004, IRONC, 10, 'y')


def c53_belt(mb, R, col, a=.0):
    """Cintura da lavoro appesa per la fibbia: foro di faccia, borsellino infilato, punta che pende."""
    c53_band(mb, [(0, -.050, -.050), (0, -.056, -.25), (.004, -.052, -.50), (.010, -.046, -.76)], .046, .008, (1, 0, 0), col, 5)
    for p, q in (((-.032, -.052, -.062), (.032, -.052, -.062)), ((.032, -.052, -.062), (.032, -.052, .024)), ((.032, -.052, .024), (-.032, -.052, .024)), ((-.032, -.052, .024), (-.032, -.052, -.062))):
        rod(mb, p, q, .0065, IRONC, n=8)
    for i in range(5):
        soft(mb, (.006, -.055, -.70+.045*i), (.011, .008, .011), '#3E2A20', 2, 0, 8, 4)
    soft(mb, (.002, -.070, -.36), (.115, .070, .130), tuple_hex(col, .82), 3.8, .03, 16, 10)
    c53_plate(mb, [(-.052, -.265), (.002, -.300), (.056, -.265), (.056, -.225), (-.052, -.225)], -.100, .008, tuple_hex(col, 1.15), .95)
    with put(mb, .002, -.106, -.280):
        c53_plate(mb, c53_disc(0, 0, .009, 8), 0, .008, '#C9923E')


def c53_hat(mb, x, y, z, cols, s=1., pom=True):
    """Berretto di lana: risvolto a coste, corona a fasce, fiocco."""
    n = 30
    prof = [(.098, .055), (.103, .085), (.098, .120), (.080, .155), (.048, .178), (0, .186)]
    with put(mb, x, y, z, 0, 0, 0, s):
        def ring(j, u):
            r, h = prof[j]
            a = 2*math.pi*u
            q = r*(1+.035*math.cos(a*n/2)*(1-j/6))
            return Vector((q*math.cos(a), q*math.sin(a), h+.006*math.sin(a+1)))
        for j in range(len(prof)-1):
            sheet(mb, lambda u, v: ring(j, u).lerp(ring(j+1, u), v), n, 1, PLASTER, lambda u, v: tuple(q*(.90+.12*math.cos(math.pi*n*u)) for q in hx(cols[(j+1) % 2 if j < 3 else 1])), lambda u, v: (.1+.6*tri_wave(u*2), .2+.1*j+.1*v))
        sec = [(.094, .004), (.110, .000), (.118, .018), (.118, .052), (.110, .070), (.094, .066)]
        for j in range(6):
            (ra, za), (rb, zb) = sec[j], sec[(j+1) % 6]
            f = lambda u, v: Vector((lerp(ra, rb, v)*(1+.030*math.cos(math.pi*n*u))*math.cos(6.2832*u), lerp(ra, rb, v)*(1+.030*math.cos(math.pi*n*u))*math.sin(6.2832*u), lerp(za, zb, v)))
            sheet(mb, f, n, 1, PLASTER, lambda u, v: tuple(q*(.84+.18*math.cos(math.pi*n*u)) for q in hx(cols[0])), lambda u, v: (.1+.6*tri_wave(u*2), .2+.05*(j+v)))
        if pom:
            soft(mb, (0, 0, .172), (.066, .066, .060), cols[0], 2, .16, 11, 7)


def c53_scarf(mb, x, y, z, cols, L0=.62, L1=.46, off=.050):
    """Sciarpa a righe gettata su un piolo o una sponda: raccolta in alto, si apre in basso, frange."""
    for s, L in ((-1, L0), (1, L1)):
        n = 7
        X = lambda u, v: x+s*(.018+off*min(1., v*2.2))+(u-.5)*lerp(.070, .135, min(1., v*2))
        f = lambda u, v, b=0.: Vector((X(u, v), y-.018-.012*math.cos((u-.5)*9+s)*(1-.4*v)-.007*s+b, z+.012*(1-abs(2*u-1))*(1-v)-L*v))
        for i in range(n):
            for b, fl in ((0., True), (.012, False)):
                g = lambda u, v: f(u, (i+v)/n, b)
                sheet(mb, g, 6, 2, PLASTER, lambda u, v: tuple(q*(.86+.14*math.cos((u-.5)*9+s)) for q in hx(cols[1 if i in (2, 5, 6) and i != 5 else 0])), lambda u, v: (.1+.3*u, .1+.08*(i+v)), flip=fl)
        for u in (0, 1):
            tube(mb, [f(u, q/8, .006) for q in range(9)], .0065, col=cols[0], n=5, reg=PLASTER, k=1)
        for i in range(8):
            p = f((i+.5)/8, 1, .006)
            c53_cord(mb, p+Vector((0, 0, .008)), p+Vector((.004*math.sin(i*3), 0, -.055)), .005, cols[1], .006)
    soft(mb, (x, y-.008, z-.022), (.095, .050, .050), cols[0], 2.6, .05, 14, 8)


def p_c53_peg_rail(R, deg=36, z=1.74):
    """Fascia curva coi pioli per il muro tondo: ognuno ha il suo piolo e lo riconosce dalla foglia dipinta. Un piolo e' rimasto vuoto.
    Origine a terra sul muro, a meta' del settore; z = quota della fascia."""
    mb = MB()
    A = deg/2-.6
    c53_arc(mb, -A, A, 3.700, 3.742, z-.065, z+.065, C53_RAIL, .012, 4.)
    for q in (-1, 1):
        c53_arc(mb, -A, A, 3.690, 3.740, z+q*.074-.010, z+q*.074+.010, C53_GREEN, .006, 5.+q)
    n = max(2, round(deg/6))
    kinds = ('bag', 'scarf', 'hat', 'belt', 'empty', 'bag', 'hat', 'scarf', 'belt')
    marks = (C53_BRICK, C53_OCHRE, C53_TEAL, C53_CREAM, C53_GREEN)
    count = {}
    for i in range(n):
        a = lerp(-A+2.7, A-2.7, i/(n-1))
        what = kinds[i % len(kinds)]
        j = count[what] = count.get(what, -1)+1
        with c53_put(mb, a, 3.700, z):
            rod(mb, (0, .010, -.012), (0, -.125, .022), .015, C53_SLAT, .012, 12, W_PAINT[1])
            soft(mb, (0, -.130, .004), (.040, .030, .040), '#D9A868', 2.2, .02, 12, 8)
            for q in (0, 180):
                c53_plate(mb, c53_leaf(.012 if q == 0 else -.012, .040, .034, .011, q), .001, .006, marks[i % 5])
            if what == 'bag':
                c53_bag(mb, R, ('#B89A68', '#5E7450')[j % 2], ('#7E5230', '#C9A05A')[j % 2])
            elif what == 'scarf':
                c53_scarf(mb, 0, -.055, .024, ((C53_BRICK, C53_CREAM), (C53_TEAL, C53_OCHRE))[j % 2])
            elif what == 'hat':
                with put(mb, 0, -.120, -.085, 0, 14):
                    c53_hat(mb, 0, 0, 0, ((C53_OCHRE, C53_GREEN), (C53_CREAM, C53_BRICK))[j % 2])
            elif what == 'belt':
                c53_belt(mb, R, ('#7E4A2E', '#5E3E2A')[j % 2])
    return mb
