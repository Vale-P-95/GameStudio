# Interni di Cedar Deep: la casa dei bambini (seconda casa forest_loggers_house). Calce color miele, azzurro polvere, accenti ocra e ciliegia.
# Qui i figli dei boscaioli stanno e imparano mentre gli altri sono al taglio: si gioca col bosco per imparare a conoscerlo, e si aspetta chi torna.
C61_LIME, C61_LIME2 = '#CDA05C', '#BA8A48'
C61_BLUE = ('#5480CC', '#6089D2', '#4A75BE', '#6A92D6')
C61_SKYB = ('#5E8CD8', '#6A96DE', '#5380CC', '#6490DA')
C61_BLU, C61_BLUD = '#527EC4', '#3A5FA0'
C61_OCRA, C61_OCRA2, C61_CIL, C61_CIL2 = '#D19A34', '#B97F28', '#A83A3E', '#8A2C34'
C61_WOOD, C61_PALE, C61_POST, C61_DARK = '#B4804A', '#D2A468', '#96602F', '#6E4628'
C61_FLOOR = ('#A87A48', '#B48652', '#9C7042', '#BA8E58', '#A47646')
C61_CREAM, C61_GREEN, C61_GREEN2, C61_IRON = '#E0C898', '#587A42', '#3E5E38', '#54504E'
C61_ROPE = '#C8AA74'
C61_X, C61_Y, C61_H, C61_RISE = 4.10, 3.10, 2.42, .92


@contextmanager
def c61_raw(mb, cls=None):
    """Colori pieni punto per punto, senza la tinta del pezzo."""
    o, k = getattr(mb, 't', None), getattr(mb, 'cls', None)
    mb.t = None
    if cls:
        mb.cls = cls
    try:
        yield
    finally:
        mb.t, mb.cls = o, k


def c61_mul(c, k):
    return tuple(q*k for q in (hx(c) if isinstance(c, str) else c))


# ---------- sagome piatte
def c61_poly(s):
    """Una forma elementare come poligono (x, z) antiorario."""
    k = s[0]
    if k == 'e':
        _, x, z, a, b, *g = s
        g = math.radians(g[0]) if g else 0
        n = 18 if max(a, b) > .03 else 10
        return [(x+a*math.cos(t)*math.cos(g)-b*math.sin(t)*math.sin(g), z+a*math.cos(t)*math.sin(g)+b*math.sin(t)*math.cos(g)) for t in (6.2832*i/n for i in range(n))]
    if k == 'c':
        _, x0, z0, x1, z1, r0, r1 = s
        a = math.atan2(z1-z0, x1-x0)
        return [(x0+r0*math.cos(a+math.radians(q)), z0+r0*math.sin(a+math.radians(q))) for q in (90, 126, 162, 198, 234, 270)]+[(x1+r1*math.cos(a+math.radians(q)), z1+r1*math.sin(a+math.radians(q))) for q in (-90, -45, 0, 45, 90)]
    return list(s[1])


def c61_flat(mb, shapes, col, y=0., s=1., x=0., z=0., fl=1, back=False, th=0.):
    """Forme piatte nel piano XZ rivolte a -Y; back = anche il rovescio; th = spessore del cartoncino."""
    c = hx(col) if isinstance(col, str) else col
    with c61_raw(mb):
        for q in shapes:
            P = [(x+fl*s*a, z+s*b) for a, b in c61_poly(q)]
            P = P if fl > 0 else P[::-1]
            n = len(P)
            quad(mb, [(a, y, b) for a, b in P], PLASTER, c, [(.4, .4)]*n)
            if back:
                quad(mb, [(a, y+th, b) for a, b in P[::-1]], PLASTER, c, [(.4, .4)]*n)
            if th:
                e = c61_mul(c, .7)
                for i in range(n):
                    a, b = P[i], P[(i+1) % n]
                    quad(mb, [(a[0], y+th, a[1]), (b[0], y+th, b[1]), (b[0], y, b[1]), (a[0], y, a[1])], PLASTER, e, [(.4, .4)]*4)


def c61_cedar_sil(h, w, x=0., z=0., k=5):
    """Cedro di profilo: palchi che ricadono."""
    S = [('p', [(x-w*.05, z), (x+w*.05, z), (x+w*.03, z+h*.5), (x-w*.03, z+h*.5)])]
    for i in range(k):
        q = i/k
        a = w*.5*(1-q)**.9+.02*w
        z0, z1 = z+h*(.16+.80*q), z+h*(.16+.80*q)+h*.30*(1-.35*q)
        S.append(('p', [(x, z0+h*.045), (x+a*.5, z0+h*.01), (x+a, z0-h*.035), (x+a*.42, z0+(z1-z0)*.42), (x, min(z+h, z1)), (x-a*.42, z0+(z1-z0)*.42), (x-a, z0-h*.035), (x-a*.5, z0+h*.01)]))
    return S


C61_SIL = dict(
    cervo=[('e', 0, .52, .25, .125, -3), ('e', .17, .56, .12, .13), ('e', -.17, .53, .12, .13), ('c', .19, .60, .31, .84, .085, .05), ('c', .32, .87, .46, .81, .052, .026), ('c', .29, .89, .20, .94, .026, .008),
           ('c', .20, .47, .21, .22, .045, .020), ('c', .21, .22, .20, .0, .018, .018), ('c', .12, .47, .15, .24, .045, .02), ('c', .15, .24, .10, .04, .018, .016), ('c', -.18, .48, -.25, .25, .065, .024), ('c', -.25, .25, -.21, .0, .020, .018), ('c', -.12, .47, -.13, .24, .055, .022), ('c', -.13, .24, -.10, .02, .019, .016), ('c', -.26, .60, -.31, .52, .026, .012),
           ('c', .31, .90, .23, 1.10, .015, .011), ('c', .23, 1.10, .30, 1.28, .012, .005), ('c', .27, 1.00, .37, 1.10, .010, .005), ('c', .23, 1.10, .13, 1.22, .010, .005), ('c', .34, .91, .40, 1.08, .013, .009), ('c', .40, 1.08, .50, 1.22, .010, .005), ('c', .40, 1.06, .36, 1.20, .009, .005)],
    orso=[('e', -.02, .44, .34, .22), ('e', .16, .52, .18, .17), ('e', -.22, .42, .19, .21), ('e', .38, .50, .14, .12), ('c', .43, .48, .56, .43, .066, .040), ('e', .31, .62, .042, .042), ('e', .39, .63, .036, .036), ('c', .20, .36, .22, .05, .085, .062), ('c', .10, .36, .08, .06, .075, .055), ('c', -.26, .34, -.28, .05, .095, .062), ('c', -.12, .34, -.12, .06, .08, .055), ('e', .25, .035, .085, .036), ('e', -.25, .035, .085, .036), ('e', .11, .035, .07, .034), ('e', -.09, .035, .07, .034)],
    lepre=[('e', -.02, .21, .19, .13, 12), ('e', -.12, .17, .12, .13), ('e', .13, .26, .09, .11), ('e', .21, .40, .092, .072, -10), ('c', .17, .45, .08, .74, .030, .016), ('c', .21, .46, .20, .77, .030, .015), ('c', .15, .20, .17, .02, .032, .022), ('e', .19, .02, .05, .02), ('e', -.07, .025, .12, .026), ('e', -.25, .22, .045, .042)],
    civetta=[('e', 0, .36, .20, .30), ('e', 0, .66, .19, .155), ('c', -.12, .76, -.17, .88, .04, .008), ('c', .12, .76, .17, .88, .04, .008), ('c', -.14, .42, -.20, .12, .07, .02), ('c', .14, .42, .20, .12, .07, .02), ('c', 0, .20, 0, -.02, .08, .04), ('e', -.07, .06, .045, .025), ('e', .07, .06, .045, .025)],
    volpe=[('e', 0, .34, .25, .10, 4), ('c', .19, .38, .30, .52, .075, .055), ('e', .33, .56, .085, .065), ('c', .38, .54, .50, .50, .040, .014), ('p', [(.25, .58), (.33, .61), (.27, .72)]), ('p', [(.33, .61), (.39, .59), (.38, .71)]), ('c', .19, .30, .21, .0, .036, .018), ('c', .12, .30, .12, .02, .032, .016), ('c', -.19, .32, -.24, .15, .05, .022), ('c', -.24, .15, -.20, .0, .020, .017), ('c', -.12, .30, -.12, .01, .036, .017), ('c', -.22, .36, -.46, .30, .035, .075), ('c', -.46, .30, -.62, .36, .075, .012)])


def c61_track(k):
    """Impronte (coordinate in una tavoletta larga 1): cuscinetti e dita."""
    if k == 'cervo':
        return [('c', -.10, -.20, -.07, .20, .10, .035), ('c', .10, -.20, .07, .20, .10, .035), ('e', -.09, -.38, .040, .05), ('e', .09, -.38, .040, .05)]
    if k == 'orso':
        return [('e', 0, -.14, .27, .16), ('e', 0, -.28, .18, .08)]+[('e', x, z, .062, .078) for x, z in ((-.26, .06), (-.14, .16), (0, .20), (.14, .16), (.26, .06))]+[('c', x, z, x*1.12, z+.07, .018, .006) for x, z in ((-.29, .17), (-.155, .28), (0, .32), (.155, .28), (.29, .17))]
    if k == 'lepre':
        return [('e', -.15, .16, .065, .19, 6), ('e', .15, .16, .065, .19, -6), ('e', 0, -.10, .055, .07), ('e', .02, -.31, .055, .07)]
    if k == 'lince':
        return [('e', 0, -.15, .16, .12), ('e', -.10, -.21, .08, .07), ('e', .10, -.21, .08, .07)]+[('e', x, z, .066, .082, g) for x, z, g in ((-.21, .04, 20), (-.08, .19, 6), (.08, .19, -6), (.21, .04, -20))]
    if k == 'volpe':
        return [('e', 0, -.15, .105, .085)]+[('e', x, z, .055, .090, g) for x, z, g in ((-.15, .0, 14), (-.065, .19, 4), (.065, .19, -4), (.15, .0, -14))]+[('c', x, z, x, z+.06, .013, .004) for x, z in ((-.165, .12), (-.07, .31), (.07, .31), (.165, .12))]
    if k == 'corvo':
        return [('c', 0, -.05, 0, .32, .030, .014), ('c', 0, -.05, -.24, .20, .028, .012), ('c', 0, -.05, .24, .20, .028, .012), ('c', 0, -.05, .02, -.34, .030, .012), ('e', 0, -.05, .05, .05)]
    if k == 'castoro':
        return [('p', [(-.05, -.32), (.05, -.32), (.30, .16), (.16, .20), (.14, .30), (.02, .24), (-.12, .30), (-.16, .20), (-.30, .16)])]
    if k == 'mano':
        return [('e', 0, -.14, .155, .15)]+[('c', x*.62, -.05, x*1.15, z, .040, .036) for x, z in ((-.16, .20), (-.055, .28), (.055, .27), (.155, .19))]+[('c', .10, -.16, .27, -.01, .045, .036)]
    if k == 'scarpone':
        return [('e', 0, .12, .125, .20), ('e', 0, -.24, .10, .10), ('c', 0, -.05, 0, -.18, .085, .085)]
    return [('e', -.09, -.02, .05, .12, 8), ('e', .09, -.02, .05, .12, -8), ('e', -.10, .22, .038, .05), ('e', .10, .22, .038, .05), ('e', 0, -.28, .05, .05)]


# ---------- guscio
def c61_vz(y):
    t = min(1., abs(y)/C61_Y)
    return C61_H+C61_RISE*(1-t**2.1)**.82


def c61_arc(n):
    """n+1 punti dal colmo alla gronda, a passo uguale lungo la volta."""
    Q = [C61_Y*i/600 for i in range(601)]
    L = [0.]
    for a, b in zip(Q, Q[1:]):
        L.append(L[-1]+math.hypot(b-a, c61_vz(b)-c61_vz(a)))
    out, j = [], 0
    for i in range(n+1):
        t = L[-1]*i/n
        while j < 600 and L[j] < t-1e-9:
            j += 1
        out.append(Q[j])
    return out


C61_SKY = (.98, .62, 1.18, 2, 5)                                                                     # lucernario: x del centro, mezza larghezza, -, corsi della volta che apre


def c61_sky_col(u, v):
    """Il cielo visto dalla botola: azzurro chiaro, chiome di cedro ai bordi, un raggio."""
    c = d42_mix(hx('#A9CBDC'), hx('#DDE9DC'), .5+.8*n3((u*2, v*2, 3), 1.))
    e = min(u, 1-u, v, 1-v)
    g = e+.20*n3((u*7, v*7, 1), 1.)+.10*n3((u*17, v*17, 2), 1.)
    if g < .15:
        c = d42_mix(hx('#4E7A3E'), hx('#8FB45A'), .5+n3((u*30, v*30, 4), 1.))
    return d42_mix(c, hx('#FFF2C4'), .30*max(0, math.sin(5*u+4*v))**4)


def c61_roof(rm, R):
    """Volta bassa a botte: arcioni di cedro piegati a vapore dal pavimento al colmo e assi azzurre; sul tavolo si apre la botola a vetri."""
    X, Y = C61_X, C61_Y
    N = 15
    A = c61_arc(N)
    sx, hw, _, j0, j1 = C61_SKY
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):
        m = rm.g[g]
        with tint(m, '#33404A'):
            for a, b, r0, r1 in ((-X-.1, X+.1, 0, j0), (-X-.1, sx-hw, j0, j1), (sx+hw, X+.1, j0, j1), (-X-.1, X+.1, j1, N)) if sg > 0 else ((-X-.1, X+.1, 0, N),):
                sheet(m, lambda u, v: (lambda y: Vector((lerp(a, b, u), sg*y, c61_vz(y)+.035)))(A[min(N, round(lerp(r0, r1, v)))]), 3, r1-r0, PLASTER, .6, None, flip=sg > 0)
        for j in range(N):
            ya, yb = A[j], A[j+1]
            e = .004
            for a, b in ((-X-.05, sx-hw), (sx+hw, X+.05)) if sg > 0 and j0 <= j < j1 else ((-X-.05, X+.05),):
                x = a
                while x < b-.01:
                    x1 = x+R.uniform(1.3, 2.7)
                    x1 = b if b-x1 < .55 else x1
                    s = R.uniform(-.005, .005)
                    V = [(x+.003, sg*(ya+e), c61_vz(ya)+s), (x1-.003, sg*(ya+e), c61_vz(ya)+s), (x1-.003, sg*(yb-e), c61_vz(yb)+s), (x+.003, sg*(yb-e), c61_vz(yb)+s)]
                    u = R.uniform(0, .3)
                    U = [(u, .1), (u+.65, .1), (u+.65, .9), (u, .9)]
                    with tint(m, R.choice(C61_SKYB)):
                        quad(m, V[::-1] if sg > 0 else V, R.choice(W_PAINT), R.uniform(.84, 1.02), U[::-1] if sg > 0 else U)
                    x = x1
    # arcioni
    for i, x in enumerate((-X+.09, -1.74, 1.74, X-.09)):
        for sg in (1, -1):
            low = [(x+.012*math.sin(2*z+i), sg*(Y-.075-.03*(z/2.1)**2), z) for z in (0, .7, 1.4, 2.05)]
            up = [(x+.012*math.sin(4.2+i+q*.8), sg*Y*t, c61_vz(Y*t)-.085-.04*t**6) for q, t in enumerate((.93, .85, .75, .6, .42, .22, 0))]
            if sg > 0:
                tube(rm.g['WallBack'], low+up, .098, .074, C61_POST, 13, W_PAINT[1], 4, .05)
            else:
                tube(rm.g['WallFront'], low, .098, .092, C61_POST, 13, W_PAINT[1], 4, .05)
                tube(rm.g['Ceiling'], [low[-1]]+up, .092, .074, C61_POST, 13, W_PAINT[1], 4, .05)
        c56_strap(rm.g['WallBack'], [(x-.08, 0, c61_vz(0)-.10), (x, 0, c61_vz(0)-.168), (x+.08, 0, c61_vz(0)-.10)], (0, 1, 0), .20, .010, C61_IRON, step=.03)
    for x in (-3.0, -.86, .10, 2.9):                                                                  # centine sottili fra un arcione e l'altro
        if abs(x-sx) < hw:
            continue
        for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):
            tube(rm.g[g], [(x, sg*Y*t, c61_vz(Y*t)-.028) for t in (.985, .93, .82, .66, .45, .22, 0)], .040, .036, '#A8723C', 8, W_PAINT[1], 3, .05)
    tube(rm.g['WallBack'], [(-X, 0, c61_vz(0)-.03), (-1, .01, c61_vz(0)-.035), (1.5, -.01, c61_vz(0)-.03), (X, 0, c61_vz(0)-.03)], .060, .056, '#A8723C', 10, W_PAINT[1], 6, .04)
    for sg, g in ((1, 'WallBack'), (-1, 'WallFront')):                                                # banchina che corre sul muro
        box(rm.g[g], R, (0, sg*(Y-.06), C61_H-.02), (2*X, .16, .13), C61_WOOD, 0, bev=.03)
    # timpani di tronchetti
    for g, sx_ in (('WallLeft', -1), ('WallRight', 1)):
        m = rm.g[g]
        n = 5
        q = (C61_RISE+.05)/n
        for k in range(n):
            z = C61_H+q*(k+.5)
            w = next((y for y in [Y*(1-i/80) for i in range(80)] if c61_vz(y) > z-q*.35), .2)
            box(m, R, (sx_*(X-.01), 0, z), (.085, 2*w, q-.014), R.choice((C61_WOOD, '#BC8A54', '#A87440')), 1, bev=.036)
        with tint(m, '#4A3324'):
            V = [(sx_*(X+.02), -Y, C61_H)]+[(sx_*(X+.02), Y*t, c61_vz(Y*t)+.03) for t in (-.95, -.8, -.6, -.3, 0, .3, .6, .8, .95)]+[(sx_*(X+.02), Y, C61_H)]
            quad(m, V if sx_ > 0 else V[::-1], PLASTER, .7, [(.4, .4)]*len(V))
        box(m, R, (sx_*(X-.05), 0, C61_H-.02), (.14, 2*Y, .13), C61_WOOD, 1, bev=.03)
    # la botola a vetri
    m = rm.g['WallBack']
    ya, yb = A[j0], A[j1]
    p, q = Vector((sx, ya, c61_vz(ya))), Vector((sx, yb, c61_vz(yb)))
    T = (q-p).normalized()
    Nn = Vector((1, 0, 0)).cross(T)
    L, c = (q-p).length, (p+q)/2
    o = m.M.copy()
    m.M = Matrix(((1, T.x, Nn.x, c.x), (0, T.y, Nn.y, c.y), (0, T.z, Nn.z, c.z), (0, 0, 0, 1)))
    d = .20
    for s in (-1, 1):
        box(m, R, (s*(hw+.012), 0, d/2-.03), (.045, L+.09, d+.06), C61_CREAM, 1, bev=.008)
        box(m, R, (0, s*(L/2+.012), d/2-.03), (2*hw+.05, .045, d+.06), C61_CREAM, 0, bev=.008)
        box(m, R, (s*(hw+.045), 0, -.035), (.10, L+.18, .045), C61_CIL, 1, bev=.012)
        box(m, R, (0, s*(L/2+.045), -.035), (2*hw+.18, .10, .045), C61_CIL, 0, bev=.012)
    for x in (-hw/3, hw/3):
        box(m, R, (x, 0, d-.045), (.030, L, .040), C61_CIL, 1, bev=.006)
    box(m, R, (0, 0, d-.045), (2*hw, .030, .040), C61_CIL, 0, bev=.006)
    m.M = o
    Z = Vector((1, 0, 0)).cross(Nn)
    h = L
    q0 = c+Nn*(d-.01)-Z*h/2
    m.M = Matrix(((1, Nn.x, Z.x, q0.x), (0, Nn.y, Z.y, q0.y), (0, Nn.z, Z.z, q0.z), (0, 0, 0, 1)))
    WINDOWS.append((m.M.copy(), 2*hw, h))
    m.sky = True
    nx, ny = 46, 34
    with glow(m, '#FFFFFF'):
        m.t = None
        m.add([(-hw+2*hw*i/nx, 0, h*j/ny) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], [uv(PLASTER, .4, .4)]*((nx+1)*(ny+1)), [c61_sky_col(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)], smooth=False)
    m.sky = False
    m.M = o
    # cordino per aprirla, col pomo a ghianda
    a = q+Vector((hw*.55, 0, -.03))
    c56_rope(m, [a, a+Vector((0, .01, -.40)), a+Vector((0, 0, -.80))], .006, C61_ROPE)
    turn(m, [(0, -.075, .8), (.018, -.055, 1), (.022, -.03, 1), (.026, -.026, .7), (.022, -.008, 1), (0, .0, 1)], C61_OCRA, tuple(a+Vector((0, 0, -.80))), W_PAINT[1], 14)


def c61_frieze(mb, R, w, keep, y=-.012, z=2.135):
    """Fascia dipinta: un ramo di cedro che ondeggia, aghi in due verdi, pigne ocra e bacche ciliegia."""
    f = lambda x: z+.035*math.sin(3.1*x)+.012*math.sin(8*x+1)
    ok = lambda x: .12 < x < w-.12 and all(not a < x < b for a, b in keep)
    x = .06
    i = 0
    with c61_raw(mb):
        for zz, c in ((z+.112, C61_BLUD), (z-.118, C61_BLUD)):                                        # due filetti azzurri
            u = .0
            while u < w-.01:
                v = min(w, u+.25)
                if all(v <= a or u >= b for a, b in keep):
                    quad(mb, [(u, y, zz-.008), (v, y, zz-.008), (v, y, zz+.008), (u, y, zz+.008)], PLASTER, hx(c), [(.4, .4)]*4)
                u = v
        while x < w:
            x1 = x+.05
            if ok(x) and ok(x1):
                quad(mb, [(x, y-.001, f(x)-.006), (x1, y-.001, f(x1)-.006), (x1, y-.001, f(x1)+.006), (x, y-.001, f(x)+.006)], PLASTER, hx('#8A5A30'), [(.4, .4)]*4)
            x = x1
    x = .16
    while x < w-.1:
        if ok(x):
            s = 1 if i % 2 else -1
            L = R.uniform(.085, .112)
            a0 = math.radians(s*R.uniform(38, 55))
            for q in range(5):
                t = q/4
                px, pz = x+L*t*math.cos(a0), f(x)+L*t*math.sin(a0)
                for e in ((-1, 1) if q < 4 else (0,)):
                    c61_raw_leaf(mb, px, pz, a0+e*.75, .064*(1-.35*t), C61_GREEN if (i+q) % 3 else C61_GREEN2, y-.002)
            if i % 5 == 2:
                c61_flat(mb, [('e', x+.03, f(x)-s*.044, .022, .034)], C61_OCRA2, y-.003)
                c61_flat(mb, [('e', x+.03, f(x)-s*.044+.008, .014, .018)], C61_OCRA, y-.004)
            if i % 5 == 4:
                c61_flat(mb, [('e', x+.02+.02*q, f(x)-s*(.030+.012*(q % 2)), .0145, .0145) for q in range(3)], C61_CIL, y-.003)
        x += .078
        i += 1


def c61_raw_leaf(mb, x, z, a, L, c, y):
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a)*.17, math.cos(a)*.17)
    with c61_raw(mb):
        quad(mb, [(x, y, z), (x+L*(.5*u[0]-v[0]), y, z+L*(.5*u[1]-v[1])), (x+L*u[0], y, z+L*u[1]), (x+L*(.5*u[0]+v[0]), y, z+L*(.5*u[1]+v[1]))], PLASTER, hx(c), [(.4, .4)]*4)


def c61_shell(rm, R, door_t, wins):
    """Zoccolo di assi azzurre, calce color miele stesa a mano, fascia di cedro dipinta; volta e botola."""
    G = globals()
    old = G['vale_plaster'], G['view']

    def skin(m, R, w, h_, col, wd, n, foot, dado, brace=True):
        g = next(q for q in rm.g if rm.g[q] is m)
        wall_planks_in(m, R, w, .80, C61_BLUE, 0, .165, '#3E4E5C')
        box(m, R, (w/2, -.038, .815), (w, .085, .045), C61_CREAM, 0, bev=.014)
        box(m, R, (w/2, -.030, .055), (w, .060, .11), C61_BLUD, 0, bev=.012)
        a, b = hx(C61_LIME), hx(C61_LIME2)
        with c61_raw(m):
            sheet(m, lambda u, v: Vector((w*u, -.004+.007*n3((w*u*1.6, v*2.4, 5), 1., 2), lerp(.80, h_+.03, v))), round(w/.13), 13, PLASTER,
                  lambda u, v: c61_mul(d42_mix(a, b, .40+.9*n3((w*u*1.3, v*2, 1), 1., 3)+.25*(1-v)), .94+.16*n3((w*u*5, v*7, 2), 1., 4)), lambda u, v: (.08+.38*tri_wave(w*u/1.1), .30+.50*v))
        c61_frieze(m, R, w, [(door_t-.76, door_t+.76)] if g == 'WallFront' else [])
    G['vale_plaster'], G['view'] = skin, wood_pane
    try:
        F = vale_room(rm, R, C61_X, C61_Y, C61_H, [('WallFront', door_t, '#3E8486', C61_WOOD, 'outside')], wins, C61_WOOD, {'*': C61_LIME}, floor='x', fcol=C61_FLOOR, ext='#7E7C86', n=3)
    finally:
        G['vale_plaster'], G['view'] = old
    rm.g['Ceiling'] = MB()
    c61_roof(rm, R)
    rm.info['size'] = [2*C61_X, 2*C61_Y, C61_H+.35]
    return F


# ---------- la stufa con la panca calda
def c61_cyl(c, z0, z1, r, rd, k=.03):
    """Cilindro dagli spigoli tondi, ad asse verticale."""
    def f(P):
        a = np60.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-r+rd
        b = np60.abs(P[:, 2]-(z0+z1)/2)-(z1-z0)/2+rd
        return np60.hypot(np60.maximum(a, 0), np60.maximum(b, 0))+np60.minimum(np60.maximum(a, b), 0)-rd, k
    return f


def p_c61_warm_stove(R, zt):
    """Stufa d'angolo in muratura intonacata: corpo tondo, bocca girata verso la stanza, panca che gira ai due lati e resta tiepida. Origine nell'angolo dei muri."""
    mb = MB()
    cx, cy = .80, -.80
    ca = math.sqrt(.5)
    loc = lambda P: np60.stack([(P[:, 0]-cx)*ca+(P[:, 1]-cy)*ca, -((P[:, 0]-cx)*ca-(P[:, 1]-cy)*ca), P[:, 2]], 1)     # x di lato, -y verso la bocca
    L_ = lambda f: (lambda P: f(loc(P)))
    side = lambda s: L_(c60_c((s*.90, -.10, 1.00), (s*.45, -.08, 1.00), .125, .125, -.03))
    F0 = c60_field([c61_cyl((cx, cy), -.1, 1.38, .66, .14), c60_e((cx, cy, 1.34), (.60, .60, .34), .06), c60_b((.36, -.36, .62), (.40, .40, .84), .10, .10), c61_cyl((.56, -.56), 1.2, zt, .19, .02, .16),
                    c61_cyl((cx, cy), 1.255, 1.325, .715, .032, .02), c61_cyl((cx, cy), -.1, .43, 1.04, .07, .03), c60_b((.31, -1.75, .165), (.31, .86, .265), .07, .06), c60_b((1.75, -.31, .165), (.86, .31, .265), .07, .06),
                    L_(c60_c((0, -1.2, .69), (0, -.22, .69), .205, .205, -.03)), L_(c60_b((0, -.62, .57), (.205, .42, .12), .02, -.03)), side(1), side(-1),
                    c60_b((.62, -1.98, .20), (.24, .36, .13), .05, -.03)])
    F = lambda P: F0(P)+.005*np60.sin(7*P[:, 0]+3*P[:, 2])*np60.sin(6*P[:, 2]-5*P[:, 1])
    lime, warm, blue, soot = (np60.array(hx(q)) for q in ('#C9A468', '#B08648', C61_BLU, '#4A342A'))

    def col(P, N):
        Q = loc(P)
        rho = np60.hypot(P[:, 0]-cx, P[:, 1]-cy)
        t = np60.clip(.35+.3*np60.sin(3*P[:, 0]+5*P[:, 2])*np60.sin(4*P[:, 1]+2*P[:, 2])+.35*(1-P[:, 2]/1.4), 0, 1)[:, None]
        c = (lime+(warm-lime)*t)*(.86+.16*N[:, 2:3])
        b = ((np60.abs(P[:, 2]-1.29) < .036) & (rho > .68) & (P[:, 2] < 1.36)) | ((np60.abs(P[:, 2]-.30) < .016) & (np60.abs(N[:, 2]) < .5))
        c = np60.where(b[:, None], blue*(.92+.12*N[:, 2:3]), c)
        r = np60.hypot(Q[:, 0], Q[:, 2]-.67)
        s = np60.clip((.225-r)/.05, 0, 1)*(Q[:, 1] < -.1)*(Q[:, 1] > -.64)*(P[:, 2] > .455)*.85
        return c*(1-s[:, None])+soot*s[:, None]
    c60_blob(mb, F, (-.02, -2.66, -.02), (2.66, .02, zt), .040, col)
    # fiori dipinti fra la bocca e la cornice
    with put(mb, cx, cy, 0, 45):
        for a in (-52, -31, 31, 52):
            q = math.radians(a)
            with put(mb, .668*math.sin(q), -.668*math.cos(q), .86, a):
                c61_flat(mb, [('e', .040*math.cos(t), .040*math.sin(t), .024, .016, math.degrees(t)) for t in (6.2832*i/6 for i in range(6))], C61_BLUD, -.004)
                c61_flat(mb, [('e', 0, 0, .017, .017)], C61_OCRA, -.006)
                c61_flat(mb, [('c', 0, -.055, .010, -.20, .006, .004), ('e', .040, -.11, .036, .013, 28), ('e', -.030, -.15, .036, .013, 150)], C61_GREEN, -.003)
        for i in range(13):                                                                          # giro di mattonelle attorno alla bocca
            a = math.radians(lerp(-32, 212, i/12))
            x_, z_ = .247*math.cos(a), .69+.247*math.sin(a)
            with put(mb, x_, -math.sqrt(max(.01, .672**2-x_*x_))+.012, z_, math.degrees(math.asin(x_/.672)), 0, 90-math.degrees(a)), d42_cls(mb, GLAZE):
                box(mb, R, (0, 0, 0), (.098, .058, .072), (C61_CIL, C61_BLU)[i % 2], 0, bev=.012)
        with put(mb, 0, -.36, .465):
            embers(mb, R, .30, .34, 16, .055, .85)
            for y, z in ((-.05, .03), (.08, .03), (.01, .10)):
                c52_branch(mb, [(-.15, y, z), (.15, y+.02, z+.01)], .034, .030, '#6A4632', 9, 2, seed=y)
        with put(mb, 0, -.36, .53):
            flame(mb, R, .27, .15, 3)
        n = 9                                                                                       # parafuoco basso di ferro, piantato sul gradino
        G_ = [Vector((.90*math.sin(math.radians(lerp(-20, 20, i/(n-1)))), -.90*math.cos(math.radians(lerp(-20, 20, i/(n-1)))), 0)) for i in range(n)]
        for p in G_:
            rod(mb, p+Vector((0, 0, .42)), p+Vector((0, 0, .60)), .006, IRONC, n=7)
            soft(mb, tuple(p+Vector((0, 0, .598))), (.020, .020, .020), '#6A6462', 2, 0, 8, 6)
        for z in (.46, .57):
            tube(mb, [p+Vector((0, 0, z)) for p in G_], .0065, col=IRONC, n=7, reg=PLASTER, k=2)
        # mele al caldo nelle due nicchie e sulla spalla
        for s in (-1, 1):
            for i, (a, b) in enumerate(((-.05, 0), (.05, .01), (0, -.075))):
                q = Vector((s*(.60+a*.4), -.09+b+a, .885))
                soft(mb, tuple(q), (.075, .075, .066), (C61_CIL, '#C9862E', '#B8483A')[i], 2.2, .03, 14, 9)
                rod(mb, q+Vector((0, 0, .058)), q+Vector((.006, 0, .080)), .003, C61_DARK, n=5)
        # stanghetta tonda con le muffole ad asciugare
        P = [Vector((.80*math.sin(math.radians(a)), -.80*math.cos(math.radians(a)), 1.20)) for a in range(36, 79, 6)]
        tube(mb, P, .010, col=C61_PALE, n=8, reg=W_PAINT[1], k=2)
        for p in (P[0], P[-1]):
            rod(mb, p, p*.82+Vector((0, 0, 1.20*.18)), .009, C61_PALE, reg=W_PAINT[1])
        for i, a in enumerate((41, 49, 60, 68)):
            q = math.radians(a)
            with put(mb, .80*math.sin(q), -.80*math.cos(q), 1.200, a, s=.82):
                c54_mitten(mb, (C61_CIL, C61_CIL, C61_BLU, C61_BLU)[i], (C61_CREAM, C61_CREAM, C61_OCRA, C61_OCRA)[i])
    # panca: cuscini trapuntati
    for i, (y0, y1, c) in enumerate(((-2.56, -2.02, C61_CIL), (-2.00, -1.74, C61_OCRA))):
        with d42_cls(mb, CLOTH_):
            soft(mb, (.32, (y0+y1)/2, .425), (.52, y1-y0, .075), c, 6, .03, 26, 8, dark=.75)
            soft(mb, (.32, (y0+y1)/2, .488), (.030, .030, .014), C61_CREAM, 2, 0, 10, 6)
    c58_pillow(mb, .14, -2.36, .50, 0, 58, (.32, .42, .12), C61_BLU, C61_CREAM)
    with d42_cls(mb, CLOTH_):
        soft(mb, (1.98, -.32, .425), (1.0, .50, .070), C61_BLU, 6, .03, 30, 8, dark=.75)
        for x in (1.70, 1.98, 2.26):
            soft(mb, (x, -.32, .484), (.030, .030, .014), C61_OCRA, 2, 0, 10, 6)
    c58_pillow(mb, 1.60, -.17, .50, 90, 60, (.30, .40, .12), C61_OCRA, C61_CIL)
    folded(mb, R, 2.33, -.31, .492, .28, .30, 3, (C61_CIL, C61_CREAM, C61_OCRA))
    # legna corta nella nicchia della panca
    for i in range(3):
        for k in range(4-i):
            y = -2.26+.145*k+.072*i+.06
            c52_branch(mb, [(.42, y, .125+.095*i), (.655+.01*(k % 2), y, .125+.095*i)], .050, .047, '#7A4C30', 12, 2, (0, 0), seed=i*3.+k)
            with put(mb, .656+.01*(k % 2), y, .125+.095*i, 90), c61_raw(mb):
                d42_disc(mb, .046, lambda q, a: c61_mul(d42_cedar(q, a, 3, i+k), .62), 18, 7, .02, i+k)
    return mb


def c61_felt_shoe(m, Q, col=C61_BLU, band=C61_CREAM):
    """Paio di pantofole di feltro da bambino."""
    for s in (-1, 1):
        with put(m, s*.055, 0, 0, s*7), d42_cls(m, CLOTH_):
            soft(m, (0, -.035, 0), (.078, .170, .055), col, 2.6, .02, 16, 8)
            turn(m, [(.030, .030, .8), (.036, .055, 1), (.040, .082, 1.05), (.034, .084, .8), (.026, .050, .35), (0, .045, .3)], col, (0, .020, 0), PLASTER, 16)
            turn(m, [(.040, .066, .9), (.045, .076, 1.05), (.040, .087, 1)], band, (0, .020, 0), PLASTER, 16)
            soft(m, (0, -.095, .040), (.022, .022, .020), C61_OCRA, 2, 0, 9, 6)


# ---------- tavola a fetta di cedro
def c61_ring_top(mb, a, b, z, k=13, seed=0., n=60, m=62, wob=.03):
    """Piano di una fetta di tronco: gli anelli si contano. Ritorna il raggio per angolo."""
    R_ = lambda q, t: q*(1+wob*q*(math.sin(3*t+seed)+.6*math.sin(5*t+2*seed)+.35*math.sin(9*t+seed*3)))
    P = lambda q, t: (a*R_(q, t)*math.cos(t)-.05*(1-q), b*R_(q, t)*math.sin(t)+.03*(1-q))

    def col(q, t):
        c = d42_mix(hx('#98502E'), hx('#AE7040'), q*1.35) if q < .72 else hx('#BC8E50')
        d = (q*k+.10*math.sin(3*t+seed)) % 1
        return c61_mul(c, (1-.58*max(0., 1-abs(d-.80)/.20))*(.95+.07*math.sin(t*19+q*7)))
    with c61_raw(mb):
        V = [(-.05, .03, z)]+[(*P(j/m, 6.2832*i/n), z) for j in range(1, m+1) for i in range(n)]
        C_ = [col(0, 0)]+[col(j/m, 6.2832*i/n) for j in range(1, m+1) for i in range(n)]
        mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], [uv(PLASTER, .27+.16*p[0]/a, .54+.18*p[1]/b) for p in V], C_)
    return P


def p_c61_ring_table(R, a=.92, b=.60, h=.50):
    """La tavola bassa e' una fetta di cedro intera: ogni spillo colorato segna l'anello dell'anno in cui e' nato un bambino della casa."""
    mb = MB()
    P = c61_ring_top(mb, a, b, h, 15, 1.3)
    n = 64
    sheet(mb, lambda u, v: (lambda t, r: Vector((P(1, t)[0]*r, P(1, t)[1]*r, h-.10*v)))(-6.2832*u, 1+.022*math.sin(math.pi*v)+.012*n3((u*40, v*2, 1), 1.)), n, 4, W_PAINT[1], lambda u, v: c61_mul('#7E4E30', .75+.5*n3((u*60, v*2, 1), 1.)+.2), lambda u, v: (tri_wave(u*6), v), flip=False)
    with tint(mb, '#7A5234'):
        V = [(*P(1, 6.2832*i/40), h-.10) for i in range(40)]
        quad(mb, V[::-1], PLASTER, .55, [(.4, .4)]*40)
    for x, y in ((-.52, .22), (-.50, -.24), (.50, .24), (.54, -.20)):
        c52_branch(mb, [(x*1.12, y*1.25, 0), (x*1.02, y*1.08, h*.5), (x, y, h-.09)], .055, .048, C61_POST, 12, 3, (0, 0), x)
    c52_branch(mb, [(-.52, 0, .17), (0, .02, .19), (.52, 0, .17)], .026, .026, C61_WOOD, 9, 3)
    for y0, x in ((.22, -.51), (.22, .52)):
        c52_branch(mb, [(x, -.24, .17), (x, .24, .17)], .024, .024, C61_WOOD, 9, 2)
    cs = (C61_CIL, C61_OCRA, C61_BLU, C61_GREEN, C61_CIL, C61_BLU, C61_OCRA)
    t = math.radians(158)
    tip = []
    for i, q in enumerate((.955, .905, .86, .775, .72, .655, .59)):                                   # gli spilli sulla corteccia verso il cuore
        x, y = P(q, t+.03*(-1)**i)
        turn(mb, [(.0035, 0, .7), (.0035, .030, 1), (.010, .032, .8), (.013, .042, 1), (.009, .052, 1.05), (0, .055, 1.05)], cs[i], (x, y, h), PLASTER, 12)
        tip.append((x, y, h+.026))
    tube(mb, tip, .0022, col=C61_CREAM, n=4, reg=PLASTER, k=2)
    return mb


def c61_stool(mb, R, r, h, col, seat=None):
    """Sgabello di fetta di ramo, tre gambe; il sedile dipinto."""
    with put(mb, 0, 0, 0, R.uniform(0, 360)):
        turn(mb, [(r*.90, h-.055, .7), (r*1.0, h-.045, .9), (r*1.01, h-.014, 1), (r*.95, h, 1.03), (r*.55, h-.004, 1.0), (0, h-.006, .97)], col, reg=W_PAINT[1], n=26, wob=.02)
        turn(mb, [(0, h-.056, .5), (r*.9, h-.055, .6)][::-1], col, reg=PLASTER, n=20)
        for i in range(3):
            a = 6.2832*i/3+.4
            c, s = math.cos(a), math.sin(a)
            c52_branch(mb, [(r*1.0*c, r*1.0*s, 0), (r*.62*c, r*.62*s, h-.045)], .021, .024, C61_POST, 9, 2, (0, 0), a)
        if seat:
            with d42_cls(mb, CLOTH_):
                soft(mb, (0, 0, h-.008), (r*1.72, r*1.72, .050), seat, 2.6, .03, 22, 8, dark=.75)


def c61_spoon(mb, x, y, z, a, L=.15, col=C61_PALE):
    with put(mb, x, y, z, a):
        tube(mb, [(0, 0, .006), (L*.5, 0, .009), (L*.78, 0, .007)], .0045, .0050, col, 7, W_PAINT[1], 3)
        soft(mb, (L*.92, 0, .001), (.048, .032, .012), col, 2, 0, 14, 7, W_PAINT[1])


def c61_table_things(mb, R, h):
    """La merenda dei piccoli e, al capo della tavola, il posto apparecchiato per un grande."""
    # posto del grande (capo destro)
    x = .66
    with d42_cls(mb, CLOTH_):
        soft(mb, (x, .0, h), (.27, .40, .007), C61_BLU, 8, .01, 28, 5)
        for y in (-.17, .17):
            soft(mb, (x, y, h+.003), (.262, .018, .0065), C61_CREAM, 8, 0, 14, 5)
    turn(mb, [(0, 0, .6), (.075, 0, .7), (.115, .014, 1), (.118, .018, 1.05), (.080, .010, .85), (0, .010, .9)], '#C98A3C', (x-.01, .02, h+.007), PLASTER, 34)
    turn(mb, [(.034, 0, .6), (.040, .004, .7), (.070, .030, .95), (.080, .060, 1), (.082, .064, 1.1), (.076, .062, .9), (.062, .030, .6), (0, .014, .5)], '#6E8CA6', (x-.01, .02, h+.018), PLASTER, 34)
    c61_spoon(mb, x-.10, -.145, h+.007, 4, .20)
    clay_mug(mb, R, x-.15, .16, h, C61_CIL2, 200, 1.18)
    c60_sprig(mb, R, x-.01, .02, h+.078, 70, .12)
    # merende dei piccoli
    for (a, b, c, k) in ((-.18, -.36, C61_OCRA, 0), (-.30, .33, C61_CIL, 1), (.24, .36, C61_BLU, 2)):
        clay_mug(mb, R, a, b, h, c, 60*k+30, .78)
    turn(mb, [(0, 0, .6), (.10, 0, .7), (.135, .020, 1), (.140, .026, 1.05), (.10, .014, .85), (0, .012, .9)], C61_WOOD, (.12, -.06, h), W_PAINT[1], 34)
    for i, (a, b) in enumerate(((.075, -.09), (.15, -.10), (.17, -.02), (.09, .0), (.12, -.055))):       # biscotti a forma di foglia tonda
        soft(mb, (a, b, h+.012+(.016 if i == 4 else 0)), (.062, .055, .018), ('#C08440', '#B87838')[i % 2], 2.4, .06, 14, 7)
        soft(mb, (a, b, h+.028+(.016 if i == 4 else 0)), (.014, .014, .007), C61_CIL, 2, 0, 8, 5)
    with put(mb, -.12, .06, h+.002, 24):                                                             # foglio con un disegno iniziato e i pezzetti di gesso
        c61_sheet(mb, .22, .17, up=True)
        with put(mb, 0, 0, .004, 0, -90):
            c61_flat(mb, c61_cedar_sil(.12, .075, -.05, -.06), C61_GREEN, 0)
            c61_flat(mb, [('e', .055, .045, .017, .017)], C61_OCRA, 0)
    for i, (a, b, c) in enumerate(((-.02, -.20, C61_CIL), (.0, .17, C61_BLU), (-.05, .19, C61_OCRA), (-.27, -.05, C61_GREEN))):
        q = math.radians(70*i+20)
        rod(mb, (a, b, h+.007), (a+.05*math.cos(q), b+.05*math.sin(q), h+.007), .0065, c, n=8)


def c61_sheet(mb, w, d, up=False, col='#DCC796'):
    """Foglio di carta di corteccia: in piedi rivolto a -Y, o disteso."""
    f = (lambda u, v: Vector(((u-.5)*w, (v-.5)*d, .001+.006*(2*u-1)**4))) if up else (lambda u, v: Vector(((u-.5)*w, -.004-.010*(2*v-1)**4*(v < .5), (v-.5)*d)))
    for fl in (False, True):
        with tint(mb, col):
            sheet(mb, f if not fl else (lambda u, v: f(u, v)+(Vector((0, 0, -.001)) if up else Vector((0, .001, 0)))), 8, 8, PLASTER, lambda u, v: .92+.10*n3((u*6, v*6, 1), 1.), None, flip=fl)


def c61_top(m, Q):
    """Trottola."""
    with put(m, 0, .010, .030, 0, 58):
        turn(m, [(0, -.045, .7), (.006, -.038, .9), (.036, -.006, 1), (.040, .004, 1.05)], C61_CIL, reg=W_PAINT[1], n=22)
        turn(m, [(.040, .004, 1), (.034, .012, 1), (.010, .016, 1)], C61_OCRA, reg=W_PAINT[1], n=22)
        turn(m, [(.010, .014, .9), (.006, .020, 1), (.0055, .048, 1), (0, .050, 1)], C61_BLU, reg=W_PAINT[1], n=12)


# ---------- teatrino d'ombre
def p_c61_shadow_theatre(R, w=1.66, H=1.92, d=.52):
    """Teatrino delle ombre: telo di lino teso, lume dietro, e la favola di stasera gia' montata. Le stecche escono sotto, dove si tengono le figure."""
    mb = MB()
    sw, z0, z1 = 1.06, .70, 1.36
    y = -d
    box(mb, R, (0, y+.02, .33), (w-.10, .035, .60), C61_BLU, 0, bev=.010)                             # parapetto
    for i in range(3):
        x = (i-1)*.50
        box(mb, R, (x, y-.004, .33), (.44, .020, .50), C61_BLUD, 0, bev=.010)
        c61_flat(mb, c61_cedar_sil(.36, .24, x, .15, 4), C61_OCRA, y-.0155)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.045), y+.02, (H-.28)/2), (.09, .075, H-.28), C61_CIL, 2, bev=.016)
        box(mb, R, (s*(w/2-.02), y/2, .80), (.028, d-.06, 1.52), C61_BLU, 2, bev=.008)
        turn(mb, [(.040, 0, .8), (.028, .015, .9), (.048, .050, 1.05), (.034, .085, 1), (0, .095, 1)], C61_OCRA, (s*(w/2-.045), y+.02, H-.28), W_PAINT[1], 18)
    box(mb, R, (0, y-.02, z0-.045), (w-.06, .13, .040), C61_PALE, 0, bev=.012)
    fr = lambda x: H-.30+.20*math.cos(math.pi*x/w)**.8+.028*abs(math.sin(9*x))                       # frontone a onda
    n = 40
    X_ = [lerp(-w/2+.09, w/2-.09, i/n) for i in range(n+1)]
    with tint(mb, C61_CIL):
        for yy, fl in ((y-.008, 0), (y+.030, 1)):
            for a, b in zip(X_, X_[1:]):
                V = [(a, yy, z1+.03), (b, yy, z1+.03), (b, yy, fr(b)), (a, yy, fr(a))]
                quad(mb, V[::-1] if fl else V, W_PAINT[1], 1., [(.2+a/4, .1), (.2+b/4, .1), (.2+b/4, .8), (.2+a/4, .8)])
        for a, b in zip(X_, X_[1:]):
            quad(mb, [(a, y-.008, fr(a)), (b, y-.008, fr(b)), (b, y+.03, fr(b)), (a, y+.03, fr(a))], W_PAINT[1], 1.05)
    tube(mb, [(a, y-.012, fr(a)) for a in X_[::4]], .011, col=C61_OCRA, n=7, reg=PLASTER, k=3)
    c61_flat(mb, [('e', 0, H-.31, .085, .085)], C61_OCRA, y-.012)                                      # il sole intagliato
    c61_flat(mb, [('c', .10*math.cos(t), H-.31+.10*math.sin(t), .145*math.cos(t), H-.31+.145*math.sin(t), .011, .003) for t in (6.2832*i/12 for i in range(12))], C61_OCRA, y-.012)
    for s in (-1, 1):
        c61_flat(mb, C61_SIL['civetta'][:4], C61_OCRA2, y-.012, .17, s*.42, H-.47)
        c61_flat(mb, [('e', q, .67, .055, .055) for q in (-.075, .075)], C61_CIL2, y-.014, .17, s*.42, H-.47)
    # il telo acceso
    lit = lambda u, v: (lambda r: tuple(q*max(.22, 1-1.15*r*r) for q in (1.25, .44, .065)))(math.hypot((u-.46)*1.2, (v-.42)*.95))
    with glow(mb, '#FFFFFF'):
        mb.t = None
        sheet(mb, lambda u, v: Vector(((u-.5)*sw, y+.012, lerp(z0, z1, v))), 26, 18, PLASTER, lit, None)
    box(mb, R, (0, y+.03, z1+.025), (w-.14, .05, .05), C61_CIL, 0, bev=.010)
    for s in (-1, 1):
        box(mb, R, (s*(sw/2+.02), y+.012, (z0+z1)/2), (.05, .05, z1-z0), C61_CIL, 2, bev=.010)
    yy = y+.006                                                                                      # le ombre: stanno sul telo, nel bruno caldo della luce che filtra
    dk, md = '#3A1A0E', '#7A3C16'

    def shade(S, c, *k, **q):
        with glow(mb, c):
            t = mb.t
            c61_flat(mb, S, t, *k, **q)
    zg = z0+.055
    shade([('p', [(-sw/2, z0), (sw/2, z0), (sw/2, zg+.06), (.30, zg+.03), (.05, zg), (-.2, zg+.012), (-sw/2, zg+.05)])], dk, yy)
    for x, h, w_ in ((-.33, .42, .24), (.06, .36, .20), (.27, .47, .26)):
        shade(c61_cedar_sil(h, w_, x, zg-.01), md, yy+.002)
    for x, h, w_ in ((-.44, .55, .28), (.45, .58, .30)):
        shade(c61_cedar_sil(h, w_, x, zg), dk, yy-.001)
    shade(C61_SIL['cervo'], dk, yy-.002, .27, -.15, zg)
    shade(C61_SIL['lepre'], dk, yy-.002, .15, .13, zg)
    shade(C61_SIL['civetta'][:4], dk, yy-.002, .11, .27, zg+.40)
    shade([('e', -.20, z0+.50, .035, .035)], '#FFD98A', yy+.001)
    for x, h in ((-.15, .10), (.12, .09)):                                                          # stecche delle figure in scena
        rod(mb, (x, y-.03, z0-.02), (x, y+.004, zg+.02), .006, C61_PALE, n=7)
    # sipario ciliegia tirato ai lati
    for s in (-1, 1):
        P = [(s*(sw/2+.045), y-.030, z1+.03), (s*(sw/2+.040), y-.040, 1.18), (s*(sw/2+.095), y-.045, .96), (s*(sw/2+.07), y-.035, .72)]
        c58_drape(mb, P, (1, 0, 0), .20, C61_CIL, .03, 26, .018, 3., None, lambda v: 1-.55*math.exp(-((v-.66)/.12)**2), s)
        soft(mb, (s*(sw/2+.092), y-.055, .945), (.115, .06, .030), C61_OCRA, 2.4, .03, 14, 7)
    rod(mb, (-w/2+.10, y-.036, z1+.055), (w/2-.10, y-.036, z1+.055), .009, C61_PALE, reg=W_PAINT[1])
    # dentro: ripiano e lume a olio
    box(mb, R, (0, y/2, .60), (w-.08, d-.08, .028), C61_WOOD, 0, bev=.008)
    turn(mb, [(0, 0, .6), (.06, 0, .7), (.065, .02, 1), (.03, .035, .9), (.05, .07, 1), (.045, .10, 1), (0, .11, .9)], C61_OCRA2, (0, y/2+.06, .615), PLASTER, 20)
    with put(mb, 0, y/2+.06, .725):
        flame(mb, R, .09, .035, 2)
    return mb


def c61_puppet(kind, s=.17, col='#7A4A2C'):
    """Figura d'ombra sciolta, coricata: sagoma di corteccia sottile sulla sua stecca."""
    def f(m, Q):
        with put(m, 0, 0, .006, 0, -90):
            c61_flat(m, C61_SIL[kind], col, 0., s, 0, 0, back=True, th=.004)
            if kind == 'civetta':
                c61_flat(m, [('e', q, .67, .055, .055) for q in (-.075, .075)], C61_OCRA, -.001, s)
            rod(m, (0, .008, s*.55), (0, .008, -s*1.15), .0045, C61_PALE, n=7, reg=W_PAINT[1])
    return f


def p_c61_puppet_pot(R):
    """Vaso di coccio pieno di figure d'ombra che aspettano il loro turno."""
    mb = MB()
    turn(mb, [(0, 0, .6), (.085, 0, .7), (.115, .04, .95), (.120, .16, 1), (.100, .25, 1), (.112, .275, 1.05), (.100, .278, .9), (.088, .24, .5), (0, .20, .35)], C61_OCRA2, reg=PLASTER, n=30, sm=1)
    turn(mb, [(.1205, .13, .9), (.124, .15, 1), (.1185, .17, .9)], C61_BLU, reg=PLASTER, n=30)
    for i, (k, s, a, t) in enumerate((('volpe', .21, 15, -10), ('orso', .22, -35, 12), ('lepre', .19, 70, 9), ('civetta', .19, 120, -13))):
        with put(mb, 0, 0, .20, a, t*.4, t):
            rod(mb, (0, 0, 0), (0, 0, .26+.03*i), .0045, C61_PALE, n=7, reg=W_PAINT[1])
            c61_flat(mb, C61_SIL[k], ('#6E4024', '#7E4A2A')[i % 2], -.004, s, 0, .20+.03*i, back=True, th=.004)
    return mb


def p_c61_floor_pad(R, col, dot):
    """Cuscino tondo da terra."""
    mb = MB()
    with d42_cls(mb, CLOTH_):
        soft(mb, (0, 0, 0), (.44, .44, .115), col, 2.7, .03, 28, 10, dark=.72)
        tube(mb, [(.217*math.cos(6.2832*i/24), .217*math.sin(6.2832*i/24), .056) for i in range(25)], .009, col=dot, n=6, reg=PLASTER, k=1)
        soft(mb, (0, 0, .102), (.045, .045, .020), dot, 2, 0, 12, 6)
        for i in range(8):
            a = 6.2832*i/8
            tube(mb, [(.02*math.cos(a), .02*math.sin(a), .113), (.11*math.cos(a), .11*math.sin(a), .1125), (.19*math.cos(a), .19*math.sin(a), .090)], .0035, col=c61_dark(col), n=4, reg=PLASTER, k=2, caps=False)
    return mb


def c61_dark(c, k=.78):
    return tuple_hex(c, k)


# ---------- la tana nel tronco cavo
def p_c61_hollow_log(R, L=1.62, r=.70):
    """Un tronco di cedro caduto, cavo: dentro un materasso, cuscini e pelli per leggere o dormire. La bocca guarda -Y, il fondo sta contro il muro."""
    mb = MB()
    zc = .60
    ri = .565
    out = lambda t, y: r*(1+.030*math.sin(3*t+1)+.018*math.sin(7*t+2)+.045*n3((math.cos(t)*1.4, math.sin(t)*1.4, y*1.2), 1., 4)+(.024 if int(t/6.2832*56+.5) % 2 else -.020)*(1+1.4*n3((t*6, y*4, 1), 1.)))
    inn = lambda t, y: ri*(1+.025*math.sin(3*t+1)+.05*n3((math.cos(t)*1.6, math.sin(t)*1.6, y*1.5), 1., 9))
    yy = lambda v, t: -L*v-.05*math.sin(2*t+.6)*v-.030*math.sin(5*t)*v
    P = lambda f, u, v: (lambda t: Vector((f(t, v)*math.cos(t), yy(v, t), max(.0, zc+f(t, v)*math.sin(t)))))(6.2832*u)
    with tint(mb, '#8E5A3A'):
        sheet(mb, lambda u, v: P(out, u, v), 112, 16, W_PAINT[1], lambda u, v: (1.05 if int(u*56+.5) % 2 else .66)*(1+.4*n3((u*24, v*7, 1), 1.)), lambda u, v: (tri_wave(v*1.3), .34+.24*tri_wave(u*7)), flip=False)
    with tint(mb, '#B8834E'):
        sheet(mb, lambda u, v: P(inn, u, v), 56, 12, W_PAINT[1], lambda u, v: .74+.24*v+.14*math.sin(u*150+3*math.sin(v*5)), lambda u, v: (tri_wave(v*1.3), .1+.8*tri_wave(u*5)), flip=True)
        V = [P(inn, i/40, 0)+Vector((0, -.02, 0)) for i in range(40)]
        quad(mb, V, W_PAINT[1], .70, [(.5+p.x*.6, .5+(p.z-zc)*.6) for p in V])

    def ring(u, v):
        t = 6.2832*u
        a, b = P(inn, u, 1), P(out, u, 1)
        p = a.lerp(b, v)
        p.y -= .020*math.sin(math.pi*v)
        return p
    with c61_raw(mb):
        sheet(mb, ring, 96, 9, PLASTER, lambda u, v: c61_mul('#CFA05E' if v > .25 else '#B87244', .80+.24*abs(math.sin(v*16+.5*math.sin(u*19)))), None, flip=True)
    box(mb, R, (0, -L/2, .115), (.86, L-.10, .10), C61_POST, 1, bev=.02)                             # assito
    with d42_cls(mb, CLOTH_):
        soft(mb, (0, -L/2+.03, .16), (.92, L-.14, .13), C61_CREAM, 6, .02, 34, 8, dark=.7)
    qc = (C61_BLU, C61_CREAM, C61_OCRA, C61_CIL, C61_CREAM, C61_BLUD)

    def quilt_(u, v):
        i, j = int(u*5), int(v*7)
        return hx(qc[(i*2+j*3) % 6])
    with c61_raw(mb, CLOTH_):                                                                         # trapunta a pezze che scivola fuori dalla bocca
        f = lambda u, v: (lambda x, s: Vector((x, -L+.62-min(s, .66)-.045*max(0, min(1, (s-.60)/.1)), .300-.10*abs(x/.42)**4+.016*abs(math.sin(math.pi*u*5)*math.sin(math.pi*v*7))**.5+.018*n3((x*4, s*4, 2), 1.)-max(0, s-.64)*1.0)))((u-.5)*.80, v*.84)
        sheet(mb, f, 40, 44, PLASTER, lambda u, v: c61_mul(quilt_(min(.999, u), min(.999, v)), .78+.26*abs(math.sin(math.pi*u*5)*math.sin(math.pi*v*7))**.4), None, flip=True)
    c58_pillow(mb, -.18, -.42, .30, 80, -38, (.34, .46, .14), C61_BLU, C61_CREAM)
    c58_pillow(mb, .22, -.36, .30, 98, -44, (.32, .42, .14), C61_CIL, C61_OCRA)
    c58_pillow(mb, .05, -.62, .33, 84, -14, (.28, .36, .12), C61_OCRA, C61_CREAM)
    fleece(mb, R, (-.10, -L+.36, .30), (.52, .40, .045), '#D2BC92')
    # nodo aperto sul fianco: un finestrino tondo da cui si vede il lume
    with put(mb, -r*.985, -.86, zc+.13, -90, -9):
        with glow(mb, '#FFFFFF'):
            mb.t = None
            c61_flat(mb, [('e', 0, 0, .125, .125)], (1.0, .34, .045), -.082)
            mb.t = None
            c61_flat(mb, [('e', .01, .03, .070, .062)], (1.3, .50, .08), -.084)
        c56_ring(mb, (0, -.074, 0), .138, .030, C61_OCRA2, 'y')
        for a in (0, 90):
            q = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))*.13
            rod(mb, Vector((0, -.094, 0))-q, Vector((0, -.094, 0))+q, .010, C61_CIL, reg=W_PAINT[1])
        for i in range(9):
            a = 6.2832*i/9+.3
            c61_flat(mb, [('c', .165*math.cos(a), .165*math.sin(a), .20*math.cos(a), .20*math.sin(a), .010, .004)], C61_OCRA, -.082)
    # muschio, felci e un rametto vivo sul dorso
    mossy(mb, R, [(-.30, -.55, 1.235), (.10, -1.1, 1.300), (.36, -.7, 1.200), (-.12, -.25, 1.290), (.52, -1.25, 1.07), (-.50, -1.2, 1.09)], 1.25)
    c59_fern(mb, R, .28, -.50, 1.20, .30, 8)
    c59_fern(mb, R, -.38, -.95, 1.15, .24, 7)
    for x, y, s in ((-.05, -.80, 1.), (.06, -.86, .75), (-.12, -.74, .6)):                            # funghetti
        z = zc+r*1.01
        turn(mb, [(.012*s, 0, .8), (.010*s, .05*s, 1)], C61_CREAM, (x, y, z-.01), PLASTER, 10)
        turn(mb, [(.036*s, .045*s, .7), (.038*s, .054*s, 1), (.024*s, .078*s, 1), (0, .086*s, 1.05)], C61_OCRA, (x, y, z-.01), PLASTER, 16)
    # tendina scostata su un filo
    A = [(-.60, -L-.05, zc+.40), (0, -L-.065, zc+.50), (.56, -L-.05, zc+.42)]
    tube(mb, A, .006, col=C61_ROPE, n=6, reg=PLASTER, k=5)
    c58_drape(mb, [(-.47, -L-.075, zc+.455), (-.50, -L-.09, .75), (-.52, -L-.085, .42), (-.53, -L-.08, .10)], (1, .12, 0), .26, lambda u, v: hx(C61_CREAM if v > .92 or .84 < v < .87 else C61_BLU), .03, 30, .020, 3., None, lambda v: 1-.35*math.exp(-((v-.5)/.15)**2), 1.)
    for s in (-1, 1):                                                                               # zeppe che lo tengono fermo
        for y in (-.30, -L+.28):
            with put(mb, s*.56, y, 0, 0):
                soft(mb, (0, 0, 0), (.24, .20, .15), C61_POST, 3.4, .04, 12, 8, W_PAINT[1])
    return mb


def c61_book(m, Q):
    """Libro aperto delle foglie: una foglia incollata per pagina."""
    box(m, Q, (0, 0, .007), (.30, .20, .012), C61_CIL2, 0, bev=.004)
    for s in (-1, 1):
        f = lambda u, v, s=s: Vector((s*(.004+.140*u), .092*(2*v-1), .014+.018*math.sin(math.pi*min(1, u*1.15))**.7*(1-.35*u)))
        with tint(m, C61_CREAM):
            sheet(m, f, 10, 5, PLASTER, lambda u, v: .82+.2*min(1, u*4), None, flip=s < 0)
        with put(m, s*.075, 0, .0345, s*12, -90):
            c61_flat(m, [('c', 0, -.05, 0, .05, .0022, .0015)]+[('e', q*.018, z, .020, .008, q*35) for z in (-.02, .005, .03) for q in (-1, 1)] if s < 0 else [('e', 0, .008, .030, .045), ('c', 0, -.06, 0, .0, .0025, .0025)], C61_GREEN if s < 0 else C61_OCRA2, 0)


# ---------- il villaggio sugli alberi
def c61_bough(mb, R, p, L, a, k=7):
    """Palco di cedro in miniatura che ricade."""
    e = Vector((math.cos(a), math.sin(a), 0))
    N = Vector((-e.y, e.x, 0))
    P = [Vector(p)+e*(L*t)+Vector((0, 0, L*(.25*t-.55*t*t))) for t in (i/k for i in range(k+1))]
    tube(mb, P[::2]+([P[-1]] if k % 2 else []), .005, .002, '#7A5236', 4, PLASTER, 1, caps=False)
    for i in range(1, k+1):
        for s in (-1, 1):
            w = L*(.58*(1-.55*i/k))
            leaf_to(mb, R, P[i], P[i]+N*(s*w)+e*(w*.45)-Vector((0, 0, w*.62)), ('#6A8C50', '#587C46', '#7E9C58'))


def p_c61_tree_village(R, w=1.32, d=.74, zb=.46):
    """Il modellino del villaggio come lo sognano i bambini: tutto sugli alberi, case tonde coi tetti a punta, ponticelli di corda, una scala a pioli, un'altalena."""
    mb = MB()
    for s in (-1, 1):                                                                                # cavalletto
        for y in (-.10, -d+.10):
            c52_branch(mb, [(s*(w/2-.10), y, 0), (s*(w/2-.13), y, zb-.04)], .036, .032, C61_POST, 11, 3, (0, 0), s+y)
        c52_branch(mb, [(s*(w/2-.115), -.10, .15), (s*(w/2-.115), -d+.10, .15)], .020, .020, C61_WOOD, 8, 2)
    c52_branch(mb, [(-w/2+.115, -d/2, .15), (w/2-.115, -d/2, .15)], .020, .020, C61_WOOD, 8, 2)
    box(mb, R, (0, -d/2, zb-.02), (w, d, .05), C61_WOOD, 0, bev=.014)
    for y in (-.012, -d+.012):
        box(mb, R, (0, y, zb+.022), (w+.02, .030, .060), C61_BLU, 0, bev=.008)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.004), -d/2, zb+.022), (.030, d, .060), C61_BLU, 1, bev=.008)
    G_ = lambda x, y: zb+.020+.030*n3((x*3, y*3, 1), 1.)+.055*math.exp(-((x+.05)/.35)**2-((y+.30)/.2)**2)
    with c61_raw(mb):
        sheet(mb, lambda u, v: (lambda x, y: Vector((x, y, G_(x, y))))((u-.5)*(w-.04), -.024-(d-.05)*(1-v)), 40, 22, PLASTER, lambda u, v: c61_mul(d42_mix(hx('#6E8A4C'), hx('#A8894C'), .4+1.2*n3((u*7, v*4, 2), 1.)), .95), None)
    T = [(-.42, -.30, 1.10, .068), (.10, -.24, 1.36, .078), (.45, -.42, .96, .062)]
    tops = []
    for i, (x, y, h, r) in enumerate(T):
        z = G_(x, y)-.01
        c52_branch(mb, [(x, y, z), (x+.02*(-1)**i, y+.01, z+h*.5), (x+.01, y, z+h)], r, r*.45, ('#8E5838', '#9A6040', '#85523A')[i], 14, 6, (0, 1), i*2.)
        for k in range(6):                                                                           # radici
            a = 6.2832*k/6+i
            tube(mb, [(x+r*.6*math.cos(a), y+r*.6*math.sin(a), z+.09), (x+r*1.3*math.cos(a), y+r*1.3*math.sin(a), z+.025), (x+r*2.1*math.cos(a+.2), y+r*2.1*math.sin(a+.2), z-.005)], .020, .006, '#85523A', 6, W_PAINT[1], 3, caps=False)
        for q in range(5):                                                                           # palchi: massa scura sotto, rami veri sopra
            zq, rq = z+h+.05-.070*q, .045+.032*q
            turn(mb, [(rq*.35, -.045, .45), (rq, -.060, .7), (rq*.72, -.010, .95), (rq*.30, .045, 1.05), (.004, .10, 1.1)], ('#44643A', '#4E7040')[q % 2], (x+.012*(-1)**i, y, zq), PLASTER, 15, wob=.16, seed=q+i)
            for k in range(5+q):
                c61_bough(mb, R, (x+.012*(-1)**i, y, zq+.012), .070+.034*q, 6.2832*(k+.5*(q % 2))/(5+q)+i, 6)
        tops.append((x, y, z))

    def platform(i, h, rr, wall, roof, door_a, s=1.):
        x, y, z = tops[i]
        z += h
        turn(mb, [(rr*.75, -.014, .6), (rr, -.012, .8), (rr*1.01, .004, 1), (rr*.97, .008, 1), (0, .008, .95)], C61_PALE, (x, y, z), W_PAINT[1], 28)
        for k in range(5):
            a = 6.2832*k/5+.3
            tube(mb, [(x+rr*.80*math.cos(a), y+rr*.80*math.sin(a), z-.012), (x+.05*math.cos(a), y+.05*math.sin(a), z-.085)], .007, col=C61_POST, n=6, reg=W_PAINT[1], k=1)
        n = 14                                                                                       # parapetto
        for k in range(n):
            a = 6.2832*k/n
            if abs((math.degrees(a)-door_a+180) % 360-180) < 20:
                continue
            rod(mb, (x+rr*.94*math.cos(a), y+rr*.94*math.sin(a), z+.005), (x+rr*.94*math.cos(a), y+rr*.94*math.sin(a), z+.052), .0036, C61_OCRA, n=5)
        q0 = math.radians(door_a+22)
        tube(mb, [(x+rr*.94*math.cos(q0+(6.2832-.768)*k/20), y+rr*.94*math.sin(q0+(6.2832-.768)*k/20), z+.052) for k in range(21)], .0042, col=C61_OCRA, n=5, reg=PLASTER, k=1)
        r = rr*.62                                                                                   # casetta tonda attorno al tronco
        turn(mb, [(r, .005, .8), (r*1.02, .05, 1), (r, .118*s, 1)], wall, (x, y, z), PLASTER, 26)
        turn(mb, [(r*1.38, .098*s, .6), (r*1.42, .106*s, 1), (r*1.02, .150*s, 1), (r*.55, .220*s, 1.02), (.040, .275*s, 1.05)], roof, (x, y, z), W_PAINT[1], 26, wob=.02)
        a = math.radians(door_a)
        with put(mb, x+r*1.01*math.cos(a), y+r*1.01*math.sin(a), z+.008, door_a+90):
            c61_flat(mb, [('p', [(-.024, 0), (.024, 0), (.024, .055), (.013, .070), (-.013, .070), (-.024, .055)])], C61_DARK, -.004)
        for e in (55, -55, 180):
            a = math.radians(door_a+e)
            with put(mb, x+r*1.02*math.cos(a), y+r*1.02*math.sin(a), z+.058, door_a+e+90):
                with glow(mb, '#F0A848'):
                    c61_flat(mb, [('e', 0, 0, .015, .017)], mb.t, -.004)
        return Vector((x, y, z+.006)), rr
    A = platform(0, .50, .168, C61_CREAM, C61_CIL, -8)
    B = platform(1, .74, .182, '#D8B070', C61_BLUD, 192, 1.1)
    C_ = platform(1, .30, .150, C61_CREAM, C61_OCRA2, -35)
    D = platform(2, .44, .150, '#C9D0C4', C61_CIL2, 150)

    def bridge(p, rp, q, rq):
        e = (q-p)
        e.z = 0
        e.normalize()
        a, b = p+e*rp*.98, q-e*rq*.98
        N = Vector((-e.y, e.x, 0))
        L = (b-a).length
        n = max(5, round(L/.026))
        c = lambda t: a.lerp(b, t)-Vector((0, 0, L*.36*t*(1-t)))
        for i in range(n):
            t = (i+.5)/n
            seg(mb, R, c(t)-N*.036, c(t)+N*.036, (.019, .006), (C61_PALE, C61_WOOD)[i % 2], .002)
        for s in (-1, 1):
            P = [c(i/8)+N*(s*.036) for i in range(9)]
            tube(mb, P, .0030, col=C61_ROPE, n=5, reg=PLASTER, k=1)
            tube(mb, [q_+Vector((0, 0, .050)) for q_ in P], .0030, col=C61_ROPE, n=5, reg=PLASTER, k=1)
            for q_ in P[1:-1]:
                tube(mb, [q_, q_+Vector((0, 0, .050))], .0018, col=C61_ROPE, n=4, reg=PLASTER, k=1, caps=False)
    bridge(A[0], A[1], B[0], B[1])
    bridge(A[0], A[1], C_[0], C_[1])
    bridge(C_[0], C_[1], D[0], D[1])
    bridge(B[0], B[1], D[0], D[1])
    p = A[0]+Vector((-.06, -.150, 0))                                                                # scala di corda
    zz = G_(p.x, p.y-.05)
    for s in (-1, 1):
        tube(mb, [p+Vector((s*.026, 0, .02)), Vector((p.x+s*.026, p.y-.03, (p.z+zz)/2)), Vector((p.x+s*.030, p.y-.04, zz))], .0030, col=C61_ROPE, n=5, reg=PLASTER, k=3)
    for i in range(12):
        t = (i+.5)/12
        q = Vector((p.x, lerp(p.y-.002, p.y-.040, min(1, t*1.4)), lerp(p.z, zz, t)))
        rod(mb, q-Vector((.030, 0, 0)), q+Vector((.030, 0, 0)), .0036, C61_PALE, n=6)
    q = D[0]+Vector((.03, -.085, -.02))                                                              # altalena sotto la casa rossa
    for s in (-1, 1):
        rod(mb, q+Vector((s*.032, 0, 0)), q+Vector((s*.032, -.02, -.235)), .0022, C61_ROPE, n=4)
    box(mb, R, tuple(q+Vector((0, -.02, -.237))), (.085, .032, .008), C61_CIL, 0, bev=.002)
    for x, y, h in ((-.58, -.12, .14), (-.20, -.10, .11), (.60, -.16, .15), (.30, -.62, .10), (-.58, -.58, .09)):     # alberelli giovani
        z = G_(x, y)
        rod(mb, (x, y, z-.01), (x, y, z+h), .005, '#7A5236', .002, 6)
        for q_ in range(3):
            for k in range(5-q_):
                c61_bough(mb, R, (x, y, z+h-.005-h*.26*q_), h*(.26+.13*q_), 6.2832*(k+.4*q_)/(5-q_)+x*9, 4)
    for i, (x, y) in enumerate(((-.08, -.60), (.02, -.57), (-.16, -.55), (.14, -.63))):               # sassolini attorno al fuoco del prato
        soft(mb, (x, y, G_(x, y)-.004), (.045, .038, .026), '#A09A98', 2.4, .1, 9, 6)
    for i, (a, dx, dy, s, c) in enumerate(((B, -.02, -.155, 1., C61_BLU), (B, .030, -.150, .66, C61_CIL), (C_, .05, -.122, .7, C61_OCRA))):
        c61_peg(mb, a[0].x+dx, a[0].y+dy, a[0].z+.002, s*.62, c)
    return mb


def c61_peg(mb, x, y, z, s, c, hat=None):
    """Omino di legno tornito."""
    turn(mb, [(.026*s, 0, .7), (.027*s, .006*s, 1), (.020*s, .045*s, 1), (.012*s, .066*s, .9), (.019*s, .078*s, 1), (.022*s, .094*s, 1.02), (.014*s, .110*s, 1), (0, .114*s, 1)], C61_PALE, (x, y, z), W_PAINT[1], 16)
    turn(mb, [(.0275*s, .004*s, .85), (.0285*s, .008*s, 1), (.0215*s, .045*s, 1), (.0135*s, .064*s, 1)], c, (x, y, z), PLASTER, 16)
    turn(mb, [(.0235*s, .096*s, .9), (.0225*s, .102*s, 1), (.010*s, .122*s, 1), (0, .130*s, 1)], hat or C61_DARK, (x, y, z), PLASTER, 16)


def c61_family(m, Q):
    """Due omini legati per mano con un filo rosso: uno grande e uno piccolo."""
    c61_peg(m, -.030, 0, 0, 1.15, C61_GREEN, C61_CIL)
    c61_peg(m, .036, .004, 0, .74, C61_OCRA, C61_BLUD)
    tube(m, [(-.008, -.012, .055), (.008, -.018, .040), (.022, -.010, .040)], .0025, col=C61_CIL, n=5, reg=PLASTER, k=3)


# ---------- le impronte
def p_c61_track_wall(R, w=1.50):
    """Le tavolette d'argilla con le orme: sopra ognuna la sagoma di chi l'ha lasciata. Le ultime due sono una mano piccola e lo scarpone di un grande."""
    mb = MB()
    n, m = 5, 2
    K = [('cervo', 'cervo'), ('orso', 'orso'), ('lepre', 'lepre'), ('volpe', 'volpe'), ('lince', None), ('corvo', None), ('castoro', None), ('scoiattolo', None), ('mano', None), ('scarpone', None)]
    zt = 1.86
    for j in range(m+1):
        z = zt-.42*j if j < m else zt-.84
        c52_branch(mb, [(-w/2, -.045, z), (0, -.050, z+.006), (w/2, -.045, z)], .022, .021, C61_POST, 10, 4, (1, 1), j*2.)
    for s in (-1, 1):
        c52_branch(mb, [(s*(w/2-.07), -.030, zt-.92), (s*(w/2-.07), -.030, zt+.08)], .024, .022, C61_POST, 10, 3, (1, 1), s*3.)
    clay = ('#A06A44', '#93593A', '#AC784C', '#8C5638')
    for i, (k, sil) in enumerate(K):
        x = lerp(-w/2+.185, w/2-.185, (i % n)/(n-1))
        zc = zt-.42*(i//n)-.235
        s, a = .255, R.uniform(-2.5, 2.5)
        for q in (-1, 1):                                                                            # lacci di cuoio
            tube(mb, [(x+q*.07, -.062, zc+.10), (x+q*.055, -.078, zc+.17), (x+q*.05, -.068, zc+.255)], .0045, col='#7A4A2C', n=5, reg=PLASTER, k=2)
        with put(mb, x, -.050, zc, 0, 0, a):
            with put(mb, 0, 0, 0, 0, 90):
                soft(mb, (0, 0, .0), (s*1.02, s*1.10, .034), clay[i % 4], 5, .035, 28, 8, dark=.72)
            T = c61_track(k)
            c61_flat(mb, T, c61_dark(clay[i % 4], 1.25), -.0350, s*1.0, .002, -.004)
            c61_flat(mb, T, '#4A2618', -.0358, s*.95)
    return mb


def p_c61_clay_table(R, w=1.24, d=.46, h=.56):
    """Il tavolino dell'argilla: un vassoio di creta fresca con le orme premute di fresco, i timbri a forma di zampa e una ciotola d'acqua."""
    mb = MB()
    box(mb, R, (0, -d/2, h-.022), (w, d, .044), C61_WOOD, 0, bev=.014)
    box(mb, R, (0, -.035, h-.09), (w-.12, .025, .09), C61_BLU, 0, bev=.006)
    box(mb, R, (0, -d+.035, h-.09), (w-.12, .025, .09), C61_BLU, 0, bev=.006)
    for s in (-1, 1):
        for y in (-.06, -d+.06):
            c52_branch(mb, [(s*(w/2-.06), y, 0), (s*(w/2-.09), y, h-.04)], .030, .027, C61_POST, 10, 3, (0, 0), s+y)
        c52_branch(mb, [(s*(w/2-.07), -.06, .16), (s*(w/2-.07), -d+.06, .16)], .018, .018, C61_WOOD, 8, 2)
    x0 = -.20                                                                                        # vassoio
    for s in (-1, 1):
        box(mb, R, (x0, -d/2+s*.155, h+.018), (.66, .020, .040), C61_OCRA2, 0, bev=.005)
        box(mb, R, (x0+s*.32, -d/2, h+.018), (.020, .33, .040), C61_OCRA2, 1, bev=.005)
    with tint(mb, '#A06A48'):
        sheet(mb, lambda u, v: Vector((x0+(u-.5)*.62, -d/2+(v-.5)*.29, h+.022+.006*n3((u*5, v*3, 1), 1.))), 24, 12, PLASTER, lambda u, v: .92+.12*n3((u*9, v*6, 2), 1.), None)
    for k, x, y, a, s in (('volpe', -.40, -.30, -75, .15), ('volpe', -.27, -.18, -80, .15), ('volpe', -.14, -.29, -70, .15), ('volpe', .0, -.18, -78, .15)):
        with put(mb, x, y, h+.030, a, -90):
            c61_flat(mb, c61_track(k), '#4A281C', 0, s)
    bowl(mb, .33, -.16, h, .085, C61_BLUD, '#7E9AA0')
    soft(mb, (.50, -.13, h), (.13, .12, .095), '#A06A48', 2.4, .12, 16, 9)                             # pane di creta
    soft(mb, (.40, -.35, h), (.055, .055, .045), '#B07A54', 2.2, .10, 12, 8)
    prop(mb, 'tool', 'c61_timbro', c61_stamp, .23, -.33, h+.001, 20)
    with put(mb, .52, -.33, h):
        c61_stamp(mb, R, C61_CIL, 'orso')
    c58_drape(mb, [(.36, -d+.10, h+.004), (.36, -d-.004, h+.006), (.36, -d-.016, h-.08), (.36, -d-.012, h-.19)], (1, 0, 0), .15, C61_CREAM, .03, 7, .004, 2., None, None, 2.)
    turn(mb, [(0, 0, .6), (.10, 0, .7), (.13, .05, .95), (.135, .19, 1), (.125, .20, 1), (.118, .06, .5), (0, .05, .4)], C61_WOOD, (.30, -d/2, 0), W_PAINT[1], 26)      # secchio della creta di fiume
    turn(mb, [(.120, .165, .8), (.05, .195, 1), (0, .20, 1)], '#96603E', (.30, -d/2, 0), PLASTER, 20, wob=.06)
    return mb


def c61_stamp(m, Q, col=C61_OCRA, kind='lince'):
    """Timbro di legno con una zampa intagliata sotto: coricato, si vede l'orma."""
    with put(m, 0, .02, .036, 0, 78):
        turn(m, [(0, 0, .8), (.034, 0, .9), (.036, .006, 1), (.034, .018, 1), (.014, .026, .9), (.011, .055, 1), (.017, .080, 1.05), (.012, .096, 1), (0, .100, 1)], col, reg=W_PAINT[1], n=22)
        with put(m, 0, 0, -.001, 0, 90):
            c61_flat(m, c61_track(kind), C61_DARK, -.001, .058, back=False)


# ---------- telaio
def p_c61_loom(R, w=1.02, H=1.34):
    """Telaio a mano alto quanto un bambino: la coperta e' a meta', a fasce di montagne e di cedri. La spola aspetta sul bordo del tessuto."""
    mb = MB()
    y = -.20
    for s in (-1, 1):
        c52_branch(mb, [(s*w/2, y, .02), (s*(w/2+.006), y, H*.5), (s*w/2, y, H)], .036, .032, C61_POST, 12, 4, (0, 1), s)
        c52_branch(mb, [(s*w/2, y-.24, .035), (s*w/2, y, .06), (s*w/2, y+.17, .035)], .032, .032, C61_POST, 10, 3)
        c52_branch(mb, [(s*w/2, y+.13, .05), (s*w/2, y+.01, .52)], .020, .020, C61_WOOD, 8, 2)
    zt, zb = H-.10, .22
    for z in (zt, zb):
        c52_branch(mb, [(-w/2-.09, y, z), (0, y, z+.004), (w/2+.09, y, z)], .034, .034, C61_PALE, 13, 4, (1, 1), z)
        for s in (-1, 1):
            c58_lash(mb, (s*w/2, y, z), (1, 0, 0), .040, 3)
    a, b = w/2-.075, y-.036
    n = 46
    zm = .80
    with c61_raw(mb):
        for i in range(n):                                                                           # ordito
            x = lerp(-a, a, i/(n-1))
            c = hx(C61_CREAM)
            q = .0022
            yy = b+(.010 if i % 2 else -.004)
            V = [(x-q, b, zm-.02), (x+q, b, zm-.02), (x+q, yy, (zm+zt)/2), (x+q, b+.012, zt+.025), (x-q, b+.012, zt+.025), (x-q, yy, (zm+zt)/2)]
            quad(mb, V, PLASTER, c61_mul(c, .92+.12*(i % 2)), [(.4, .4)]*6)
            quad(mb, V[::-1], PLASTER, c61_mul(c, .7), [(.4, .4)]*6)

    def pat(u, v):
        X_, Z_ = u*24, v*30
        k = int(Z_)
        t = abs((X_/4) % 2-1)
        if k in (0, 1, 8, 9, 20, 21):
            return C61_CIL if k % 2 else C61_CREAM
        if 2 <= k <= 7:
            return C61_BLU if (Z_-2)/6 < .25+.75*t else C61_CREAM
        if 10 <= k <= 19:
            q = abs((X_/6) % 1-.5)*2
            zz = (Z_-10)/10
            return C61_GREEN if .10 < zz < .95 and q < (.80*(1-((zz*3) % 1)*.75))*(1.05-zz) else C61_OCRA
        return C61_BLUD if (Z_-22)/6 < .3+.6*t else C61_CREAM
    f = lambda u, v: Vector(((u-.5)*2*a*(1-.014*math.sin(math.pi*v)), b-.006+.006*math.sin(9*v+3*u), lerp(zb+.02, zm+.020*math.sin(5*u+.4), v)))
    with c61_raw(mb, CLOTH_):
        sheet(mb, f, 72, 60, PLASTER, lambda u, v: c61_mul(pat(min(u, .999), min(v, .999)), .88+.16*(int(v*60) % 2)), None)
        sheet(mb, lambda u, v: f(u, v)+Vector((0, .010, 0)), 20, 10, PLASTER, lambda u, v: c61_mul(C61_CREAM, .55), None, flip=True)
    rod(mb, (-w/2-.02, b+.004, zm+.23), (w/2+.02, b+.004, zm+.23), .011, C61_PALE, reg=W_PAINT[1])
    box(mb, R, (0, b-.002, zm+.12), (2*a+.10, .014, .045), C61_OCRA, 0, bev=.005)
    tube(mb, [(a-.02, b-.010, zm+.018), (a+.01, b-.05, zm-.10), (a-.05, b-.09, .30), (a-.16, b-.15, .16)], .0045, col=C61_CIL, n=5, reg=PLASTER, k=6)
    # cesto dei gomitoli
    with put(mb, .22, y-.26, 0):
        turn(mb, [(0, 0, .5), (.12, 0, .6), (.155, .05, .9), (.165, .13, 1), (.170, .145, 1.1), (.155, .142, .8), (.14, .06, .4), (0, .04, .35)], '#B8894E', reg=WICK, n=28)
        for x_, y_, z_, c, s in ((-.055, .02, .075, C61_CIL, .13), (.065, .04, .080, C61_BLU, .125), (0, -.065, .078, C61_OCRA, .12), (.02, .03, .150, C61_CREAM, .11)):
            c61_yarn(mb, x_, y_, z_, s, c)
    return mb


def c61_yarn(mb, x, y, z, s, c):
    """Gomitolo: palla con giri di filo che si vedono."""
    with d42_cls(mb, CLOTH_):
        soft(mb, (x, y, z), (s, s, s*.95), c61_dark(c, .85), 2, .02, 14, 9)
        for i in range(5):
            A = Matrix.Rotation(.63*i, 3, 'Z') @ Matrix.Rotation(.9+.35*i, 3, 'X')
            tube(mb, [Vector((x, y, z+s*.475))+A @ Vector((s*.50*math.cos(t), s*.50*math.sin(t), s*.10*math.sin(i*2))) for t in (6.2832*q/14 for q in range(15))], .0055, col=c, n=4, reg=PLASTER, k=1, caps=False)


def c61_shuttle(m, Q):
    """Spola col suo filo ciliegia."""
    soft(m, (0, 0, 0), (.22, .038, .024), C61_PALE, 2, 0, 24, 8, W_PAINT[1])
    soft(m, (0, 0, .010), (.10, .026, .020), C61_CIL, 3, .02, 16, 7)
    for i in range(7):
        x = -.036+.012*i
        tube(m, [(x, -.013, .014), (x, 0, .031), (x+.004, .013, .014)], .0028, col=C61_CIL, n=4, reg=PLASTER, k=3, caps=False)


# ---------- ganci bassi
def c61_hood_cape(mb, x, z, s, col, hem, lining):
    """Mantellina da bambino appesa per il cappio: cappuccio a punta, spalle tonde, falde che si aprono."""
    y = -.115
    with put(mb, x, y, z, 0, s=s), c61_raw(mb, CLOTH_):
        H = .62
        c = hx(col)

        def f(u, v, k=0.):                                                                           # u gira attorno (aperta davanti), v scende
            t = math.radians(lerp(-262, 82, u))
            a = lerp(.075, .185, v**.75)+.010*math.sin(9*t+2)*v
            r = 1+.10*v*math.sin(6*t+1.3)
            return Vector(((a-k)*r*math.cos(t), (a*.42-k)*r*math.sin(t), -.10-H*v+.018*math.sin(5*t)*v))
        cs = lambda u, v: c61_mul(hem if v > .92 or u < .025 or u > .975 else c, .86+.20*math.sin(6*math.radians(lerp(-262, 82, u))+2.2)*v)
        sheet(mb, lambda u, v: f(u, v), 44, 15, PLASTER, cs, lambda u, v: (.2+.5*u, .2+.5*v), flip=True)
        sheet(mb, lambda u, v: f(u, v*.97, .012), 44, 12, PLASTER, lambda u, v: c61_mul(lining, .62), None)
        P = [(0, .0, -.13, .082, .046, .85), (0, -.004, -.09, .098, .056, 1), (0, -.006, -.03, .094, .056, 1), (0, .004, .02, .066, .044, 1), (.006, .014, .055, .032, .026, 1), (.012, .02, .078, .008, .008, 1)]
        c56_loft(mb, P, col, 24, 2.1)
        tube(mb, [f(.0+.735, v)+Vector((0, -.004, 0)) for v in (.02, .25, .5, .75, .97)], .0035, col=hem, n=4, reg=PLASTER, k=2, caps=False)      # cucitura del dorso
        c61_flat(mb, [('p', [(0, -.045), (.022, -.012), (.018, .018), (0, .045), (-.018, .018), (-.022, -.012)])], lining, -.094, 1., .062, -.36)      # toppa a foglia
        c56_ring(mb, (0, -.02, .078), .016, .004, lining, 'x')                                      # cappio


def p_c61_low_pegs(R, w=2.02):
    """Ganci all'altezza dei piccoli: un disco dipinto dice di chi e' il posto. Cinque mantelline, due ganci vuoti; sotto mancano anche quei due paia di scarponcini."""
    mb = MB()
    z = 1.02
    box(mb, R, (0, -.050, z+.055), (w, .040, .27), C61_BLU, 0, bev=.014)
    box(mb, R, (0, -.17, .165), (w, .27, .034), C61_WOOD, 0, bev=.010)                                  # pedana degli scarponcini
    for x in (-w/2+.10, 0, w/2-.10):
        box(mb, R, (x, -.17, .075), (.045, .24, .150), C61_POST, 2, bev=.010)
    caps = {0: (C61_CIL, C61_CREAM, C61_OCRA), 1: (C61_OCRA, C61_BLUD, C61_CREAM), 3: (C61_BLUD, C61_CREAM, C61_CIL), 5: (C61_GREEN, C61_OCRA, C61_CREAM), 6: (C61_CIL2, C61_BLU, C61_CREAM)}
    marks = ('cervo', 'volpe', 'lepre', 'civetta', 'orso', 'cervo', 'lepre')
    disc = (C61_OCRA, C61_BLU, C61_CIL, C61_CREAM, C61_BLU, C61_CREAM, C61_OCRA)
    for i in range(7):
        x = lerp(-w/2+.16, w/2-.16, i/6)
        rod(mb, (x, -.06, z-.012), (x, -.145, z+.006), .010, C61_PALE, .013, 10, W_PAINT[1])
        soft(mb, (x, -.150, z-.008), (.034, .030, .034), C61_PALE, 2, 0, 12, 8, W_PAINT[1])
        c61_token(mb, x, 1.165, marks[i], disc[i], -.0715)
        if i in caps:
            c61_hood_cape(mb, x, z-.010, (.88, .98, 0, .84, 0, 1.0, .80)[i], *caps[i])
        if i not in (2, 4):
            with put(mb, x+.02, -.185, .182, R.uniform(-28, 28), s=.60):
                boots(mb, R, 0, 0, 0, ('#7A4A2C', '#5E6E7E', 0, '#8A5A34', 0, '#6E4430', '#7E3A34')[i])
    return mb


def c61_token(mb, x, z, kind, col, y=-.074):
    """Il disco dipinto sopra il gancio."""
    with put(mb, x, y, z, 0, 90):
        turn(mb, [(0, 0, .7), (.058, 0, .8), (.060, .006, 1), (.055, .012, 1), (0, .012, 1)], col, reg=W_PAINT[1], n=24)
    c61_flat(mb, C61_SIL[kind], C61_DARK if col != C61_CIL else C61_CREAM, y-.0135, .074, x-.004, z-.037)


# ---------- il cervo a dondolo
def p_c61_rocking_stag(R):
    """Cervo a dondolo: corpo intagliato, palchi di ramo vero che fanno da maniglie, sella imbottita, pattini consumati."""
    mb = MB()
    z = .42
    F = c60_field([c60_c((-.20, 0, z+.03), (.17, 0, z+.04), .115, .110, .03), c60_e((-.24, 0, z+.03), (.10, .105, .12), .04), c60_c((.20, 0, z+.10), (.36, 0, z+.36), .080, .052, .06), c60_e((.38, 0, z+.42), (.062, .052, .056), .03), c60_c((.40, 0, z+.41), (.52, 0, z+.35), .046, .032, .03),
                   c60_c((.36, .045, z+.46), (.31, .115, z+.50), .020, .010, .012), c60_c((.36, -.045, z+.46), (.31, -.115, z+.50), .020, .010, .012), c60_c((-.32, 0, z+.08), (-.38, 0, z+.13), .030, .018, .02)] +
                  [c60_c((x, s*.065, z-.02), (x+dx, s*.125, .10), .046, .026, .04) for x, dx in ((.17, .07), (-.22, -.06)) for s in (-1, 1)])
    col = c60_zone(c60_grain('#C88A4C', '#9A5E30', 22, 2.), ('#EBD0A0', lambda P: (z-.030-P[:, 2])/.02*(P[:, 2] > z-.12)), ('#EBD0A0', c60_near((.50, 0, z+.35), .045, .01)), ('#EBD0A0', c60_near((-.39, 0, z+.13), .045, .01)))
    c60_blob(mb, F, (-.46, -.18, .06), (.60, .18, 1.00), .022, col)
    for s in (-1, 1):
        soft(mb, (.412, s*.048, z+.420), (.022, .014, .024), C61_DARK, 2, 0, 10, 7)
        Q_ = [(.36, s*.030, z+.46), (.33, s*.10, z+.56), (.35, s*.17, z+.64), (.40, s*.19, z+.74)]
        c52_branch(mb, Q_, .017, .009, C61_PALE, 10, 4, (0, 1), s)
        for a, b in (((.335, s*.115, z+.585), (.43, s*.15, z+.62)), ((.355, s*.175, z+.66), (.28, s*.23, z+.72))):
            c52_branch(mb, [a, b], .010, .006, C61_PALE, 8, 2, (0, 1))
        P = [(-.52, s*.150, .115), (-.32, s*.150, .040), (0, s*.150, .018), (.34, s*.150, .042), (.58, s*.150, .125)]
        c56_strap(mb, P, (0, 1, 0), .042, .036, C61_CIL, step=.035)
    soft(mb, (.545, 0, z+.335), (.026, .034, .026), C61_DARK, 2, 0, 10, 7)
    for x in (-.29, .25):
        rod(mb, (x, -.165, .062), (x, .165, .062), .014, C61_PALE, reg=W_PAINT[1])
    rod(mb, (.02, -.21, .17), (.02, .21, .17), .015, C61_PALE, reg=W_PAINT[1])                         # appoggio per i piedi
    for s in (-1, 1):
        rod(mb, (.02, s*.12, .17), (.03, s*.09, z-.02), .011, C61_PALE, reg=W_PAINT[1])
    with c61_raw(mb, CLOTH_):                                                                         # gualdrappa e sella
        g = lambda u, v: (lambda t: Vector((lerp(-.17, .11, u), .124*math.sin(t)*1.02, z+.035+.124*math.cos(t))))(math.radians(lerp(-112, 112, v)))
        sheet(mb, g, 12, 26, PLASTER, lambda u, v: c61_mul(C61_CREAM if min(v, 1-v) < .06 or min(u, 1-u) < .09 else C61_BLU, .95), None, flip=True)
    with d42_cls(mb, CLOTH_):
        soft(mb, (-.03, 0, z+.150), (.20, .17, .048), C61_CIL, 2.8, .02, 20, 8, dark=.75)
    c56_strap(mb, [(.41+.0, -.053, z+.36), (.445, 0, z+.312), (.41, .053, z+.36)], (.5, 0, .8), .018, .005, C61_CIL2, step=.02)
    c56_rope(mb, [(.41, -.056, z+.36), (.26, -.095, z+.27), (.12, -.06, z+.20), (.09, 0, z+.185), (.12, .06, z+.20), (.26, .095, z+.27), (.41, .056, z+.36)], .007, C61_ROPE)
    return mb


# ---------- scaffale dei giochi, vivaio, disegni
def p_c61_toy_shelf(R, w=1.18, d=.34, h=.86):
    """Scaffale basso: ogni casella ha il suo colore, cosi' anche i piu' piccoli sanno dove rimettere le cose."""
    mb = MB()
    cols = (C61_OCRA, C61_BLU, C61_CIL, C61_BLU, C61_CIL, C61_OCRA)
    for z in (.075, .455, h-.015):
        box(mb, R, (0, -d/2, z), (w, d, .030), C61_WOOD if z < .6 else '#7E522E', 0, bev=.009)
    n = 3
    for i in range(n+1):
        box(mb, R, (lerp(-w/2+.015, w/2-.015, i/n), -d/2, (h+.03)/2), (.030, d-.01, h-.03), C61_WOOD, 2, bev=.008)
    for i in range(6):
        x, z = lerp(-w/2, w/2, (i % 3+.5)/3), .27+.375*(i//3)
        box(mb, R, (x, -.014, z), (w/3-.03, .018, .37), cols[i], 2, bev=.004)
    f = lambda i: lerp(-w/2, w/2, (i+.5)/3)
    z0, z1 = .090, .470
    for i, (x, y, z, a, c, s) in enumerate(((-.08, -.12, 0, 5, C61_BLU, 1), (.04, -.13, 0, -8, C61_CIL, 1), (-.03, -.22, 0, 20, C61_OCRA, 1), (.10, -.23, 0, 0, C61_CREAM, 1), (-.03, -.13, .075, 12, C61_CREAM, 1), (.0, -.13, .150, -20, C61_CIL, 1))):   # cubi
        with put(mb, f(0)+x, y-.01, z0+z, a):
            box(mb, R, (0, 0, .037), (.074, .074, .074), c, 0, bev=.008)
    x = f(1)                                                                                         # tamburo di pelle
    turn(mb, [(.0, .0, .6), (.108, 0, .7), (.110, .010, 1), (.110, .150, 1), (.108, .158, 1)], C61_CIL, (x, -.17, z0), W_PAINT[1], 30)
    turn(mb, [(.113, .135, .9), (.114, .160, 1), (.106, .166, 1), (0, .160, .96)], C61_CREAM, (x, -.17, z0), PLASTER, 30)
    for i in range(12):
        a = 6.2832*i/12
        b = a+.26
        tube(mb, [(x+.112*math.cos(a), -.17+.112*math.sin(a), z0+.138), (x+.112*math.cos(b), -.17+.112*math.sin(b), z0+.012), (x+.112*math.cos(a+.5236), -.17+.112*math.sin(a+.5236), z0+.138)], .0032, col=C61_ROPE, n=4, reg=PLASTER, k=1, caps=False)
    for s in (-1, 1):
        rod(mb, (x-.10, -.20+.05*s, z0+.170), (x+.10, -.14+.02*s, z0+.170), .006, C61_PALE, n=8)
        soft(mb, (x+.10, -.14+.02*s, z0+.158), (.026, .026, .026), C61_CIL, 2, 0, 10, 7)
    x = f(2)                                                                                         # castoro da tirare
    with put(mb, x-.01, -.18, z0, 78):
        for a in (-.045, .055):
            for s in (-1, 1):
                with put(mb, a, s*.040, .024, 0, 90):
                    turn(mb, [(0, -.007, .8), (.024, -.006, 1), (.024, .006, 1), (0, .007, .9)], C61_OCRA, reg=W_PAINT[1], n=18)
        soft(mb, (0, 0, .030), (.17, .070, .085), '#9A6238', 2.2, .02, 20, 10, W_PAINT[1])
        soft(mb, (.082, 0, .062), (.075, .062, .062), '#9A6238', 2.1, .02, 16, 9, W_PAINT[1])
        soft(mb, (-.120, 0, .040), (.10, .060, .018), C61_DARK, 2.6, .02, 16, 7, W_PAINT[1])
        soft(mb, (.120, 0, .072), (.014, .024, .014), C61_DARK, 2, 0, 9, 6)
        box(mb, R, (.114, 0, .064), (.006, .018, .020), C61_CREAM, 2, bev=.002)
        for s in (-1, 1):
            soft(mb, (.098, s*.024, .092), (.011, .009, .011), C61_DARK, 2, 0, 8, 6)
    y = f(0)-.135                                                                                    # libri di corteccia
    for i, (t, hh, c) in enumerate(((.035, .24, C61_BLUD), (.045, .27, C61_CIL), (.030, .22, C61_CREAM), (.042, .26, C61_OCRA2), (.035, .235, C61_GREEN))):
        with put(mb, y+t/2, -.16, z1, 0, 0, 0 if i < 4 else -9):
            box(mb, R, (0, 0, hh/2), (t, .17, hh), c, 2, bev=.006)
            box(mb, R, (0, -.002, hh/2+.003), (t-.010, .160, hh-.004), '#D8C08C', 2, bev=.003)
        y += t+.004
    with put(mb, f(1), -.17, z1):                                                                    # torre di anelli
        turn(mb, [(0, 0, .6), (.085, 0, .7), (.088, .012, 1), (.080, .020, 1), (.012, .022, .9), (.010, .215, 1), (.017, .222, 1), (.017, .235, 1), (0, .243, 1)], C61_PALE, reg=W_PAINT[1], n=26)
        for i, (r, c) in enumerate(((.080, C61_BLUD), (.069, C61_OCRA), (.058, C61_CIL), (.047, C61_CREAM))):
            tq = .034+.040*i
            turn(mb, [(r*.5, tq-.016, .7), (r, tq-.012, .9), (r*1.05, tq, 1.02), (r, tq+.014, 1), (r*.5, tq+.017, 1)], c, reg=W_PAINT[1], n=26)
    with put(mb, f(2), -.16, z1):                                                                    # pigne, ghiande e sassi belli nella ciotola dei tesori
        bowl(mb, 0, 0, 0, .115, C61_WOOD)
        for i, (a, r, c) in enumerate(((0, .05, '#8A5C34'), (1.6, .05, C61_OCRA2), (3.0, .055, '#8E98A0'), (4.4, .05, '#A8683C'), (0, 0, '#B8A890'))):
            soft(mb, (r*math.cos(a), r*math.sin(a), .040+.028*(i == 4)), (.055, .046, .044), c, 2.2, .07, 12, 8)
    # sopra: carillon, palla, animali
    prop(mb, 'ball', 'c61_palla', c61_ball, -.75, -.20, .0, 20)
    prop(mb, 'toy', 'c61_trottola', c61_top, f(1)-.02, -.275, h, 40)
    prop(mb, 'toy', 'c61_omini', c61_family, f(2)-.02, -.285, h, 8)
    return mb


def c61_ball(m, Q):
    """Palla di pezza a spicchi."""
    r = .075
    with c61_raw(m, CLOTH_):
        cs = [hx(q) for q in (C61_CIL2, '#A8824C', C61_BLUD, '#A8824C', C61_OCRA2, '#A8824C')]
        with put(m, 0, 0, r, 0, 28, 14):
            for k in range(6):
                sheet(m, lambda u, v: (lambda a, b: Vector((r*math.sin(b)*math.cos(a), r*math.sin(b)*math.sin(a), -r*math.cos(b)))*(1-.03*abs(2*u-1)**6))(6.2832*(k+u)/6, math.pi*v), 6, 12, PLASTER, c61_mul(cs[k], 1.), None)


def c61_seedling(mb, R, x, y, z, h, pot, tag, age=1.):
    """Piantina di cedro nel suo vasetto, col bastoncino colorato di chi la cura."""
    turn(mb, [(0, 0, .6), (.040, 0, .7), (.052, .060, 1), (.060, .064, 1.05), (.060, .082, 1.05), (.052, .082, .9), (.047, .068, .5), (0, .068, .45)], pot, (x, y, z), PLASTER, 22)
    turn(mb, [(.049, .066, .7), (.02, .074, 1), (0, .075, 1)], '#5E4230', (x, y, z), PLASTER, 14, wob=.05)
    z += .070
    rod(mb, (x, y, z), (x+.004, y, z+h), .0042, '#7A5236', .0018, 6)
    q = max(2, round(4*age))
    for j in range(q):
        for k in range(5):
            c61_bough(mb, R, (x+.003, y, z+h*(1-.20*j)-.004), h*(.20+.10*j), 6.2832*(k+.5*(j % 2))/5+x*7, 4)
    rod(mb, (x+.030, y+.012, z-.01), (x+.036, y+.014, z+.10), .0036, C61_PALE, n=6)
    soft(mb, (x+.036, y+.014, z+.088), (.020, .012, .030), tag, 3, 0, 9, 6)


def p_c61_nursery(R, w=1.56, d=.40, h=.56):
    """Il vivaio sotto la finestra: per ogni albero tagliato i bambini ne crescono uno. Le piantine sono in fila per eta'."""
    mb = MB()
    box(mb, R, (0, -d/2, h-.02), (w, d, .040), C61_WOOD, 0, bev=.012)
    box(mb, R, (0, -d/2, .17), (w-.10, d-.06, .030), C61_WOOD, 0, bev=.010)
    for s in (-1, 1):
        for y in (-.05, -d+.05):
            c52_branch(mb, [(s*(w/2-.05), y, 0), (s*(w/2-.06), y, h-.035)], .030, .028, C61_BLU, 10, 3, (0, 0), s+y)
    for y in (-.022, -d+.022):                                                                       # cassetta con la ghiaia
        box(mb, R, (0, y, h+.028), (w-.04, .022, .075), C61_BLU, 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -d/2, h+.028), (.022, d-.03, .075), C61_BLU, 1, bev=.006)
    with tint(mb, '#A08C74'):
        sheet(mb, lambda u, v: Vector(((u-.5)*(w-.07), -d/2+(v-.5)*(d-.05), h+.020+.006*n3((u*30, v*9, 1), 1.))), 40, 10, PLASTER, lambda u, v: .8+.4*n3((u*40, v*12, 2), 1.), None)
    pots = ('#B4683E', C61_OCRA2, '#A85C3C', C61_BLUD)
    tags = (C61_CIL, C61_BLU, C61_OCRA, C61_CREAM)
    for i in range(7):
        x = lerp(-w/2+.13, w/2-.36, i/6)
        c61_seedling(mb, R, x, -.13-.05*(i % 2), h+.020, .07+.038*i, pots[i % 4], tags[(i*3) % 4], .5+i/12)
    for i in range(3):
        c61_seedling(mb, R, lerp(-w/2+.20, w/2-.62, i/2), -.295, h+.020, .055+.01*i, pots[(i+2) % 4], tags[(i+1) % 4], .5)
    prop(mb, 'jug', 'c61_annaffiatoio', c61_can, w/2-.17, -.20, h+.022, 150)
    for x, c in ((-.45, '#B4683E'), (-.30, '#A85C3C')):                                               # vasi vuoti impilati e sacco di terriccio
        for k in range(3):
            turn(mb, [(.044, 0, .7), (.056, .064, 1), (.064, .068, 1.05), (.064, .086, 1.05), (.056, .086, .8), (.045, .02, .4), (0, .018, .4)], c, (x, -.20, .186+.030*k), PLASTER, 20)
    with d42_cls(mb, CLOTH_):
        soft(mb, (.18, -.20, .184), (.34, .24, .20), '#B89A68', 2.7, .08, 22, 11)
        soft(mb, (.18, -.20, .355), (.13, .10, .070), '#B89A68', 2.2, .14, 14, 8)
    c58_lash(mb, (.18, -.20, .372), (0, 0, 1), .046, 3)
    return mb


def c61_can(m, Q):
    """Piccolo annaffiatoio di coccio azzurro."""
    turn(m, [(0, 0, .6), (.055, 0, .7), (.066, .02, .95), (.064, .075, 1), (.045, .100, 1), (.048, .112, 1.05), (.040, .112, .8), (.036, .09, .4), (0, .085, .35)], C61_BLUD, reg=PLASTER, n=26, sm=1)
    tube(m, [(.058, 0, .035), (.095, 0, .070), (.125, 0, .118)], .013, .009, C61_BLUD, 10, PLASTER, 4)
    turn(m, [(.009, 0, .8), (.018, .010, 1), (0, .013, .9)], C61_OCRA, (.127, 0, .117), PLASTER, 12)
    tube(m, [(-.055, 0, .030), (-.100, 0, .055), (-.095, 0, .105), (-.042, 0, .104)], .008, col=C61_BLUD, n=8, reg=PLASTER, k=4)


def c61_drawing(m, Q, main=True):
    """Il disegno: un grande cedro, e sotto un grande e un piccolo per mano."""
    c61_sheet(m, .40, .50)
    y = -.013
    c61_flat(m, [('p', [(-.18, -.225), (.18, -.225), (.18, -.165), (.05, -.150), (-.18, -.170)])], '#9AAA5C', y)
    c61_flat(m, [('p', [(-.150, -.17), (-.055, -.17), (-.075, .02), (-.095, .12), (-.112, .02)])], '#A85C36', y-.001)
    G_ = [('e', -.10, .00, .100, .034), ('e', -.095, .045, .088, .032), ('e', -.10, .09, .074, .030), ('e', -.095, .13, .056, .028), ('e', -.098, .165, .034, .026)]
    c61_flat(m, G_, C61_GREEN, y-.002)
    c61_flat(m, [('e', x+.01, z+.010, a*.6, b*.35) for _, x, z, a, b in G_], '#86A45A', y-.003)
    c61_flat(m, [('e', .12, .17, .036, .036)]+[('c', .12+.046*math.cos(t), .17+.046*math.sin(t), .12+.066*math.cos(t), .17+.066*math.sin(t), .0045, .003) for t in (6.2832*i/9 for i in range(9))], C61_OCRA, y-.002)

    def man(x, z, s, c, hat):
        c61_flat(m, [('c', x-.018*s, z+.06*s, x-.022*s, z, .010*s, .010*s), ('c', x+.018*s, z+.06*s, x+.022*s, z, .010*s, .010*s)], C61_DARK, y-.003)
        c61_flat(m, [('p', [(x-.038*s, z+.055*s), (x+.038*s, z+.055*s), (x+.024*s, z+.140*s), (x-.024*s, z+.140*s)])], c, y-.004)
        c61_flat(m, [('e', x, z+.165*s, .026*s, .028*s)], '#E2AE7C', y-.005)
        c61_flat(m, [('p', [(x-.030*s, z+.175*s), (x+.030*s, z+.175*s), (x+.016*s, z+.205*s), (x-.016*s, z+.205*s)])], hat, y-.006)
    man(.020, -.185, 1.0, C61_CIL, C61_BLUD)
    man(.108, -.185, .62, C61_BLU, C61_OCRA)
    c61_flat(m, [('c', .042, -.070, .070, -.108, .007, .006), ('c', .070, -.108, .096, -.106, .006, .005), ('c', -.004, -.070, -.030, -.112, .007, .006), ('c', .121, -.107, .140, -.130, .005, .004)], C61_DARK, y-.0035)


def p_c61_drawing_line(R, w=1.24):
    """Cordino coi disegni dei bambini; quello grande sta in mezzo, al posto d'onore."""
    mb = MB()
    P = [(-w/2, -.03, .02), (-w*.22, -.035, -.025), (w*.22, -.035, -.025), (w/2, -.03, .02)]
    tube(mb, P, .0045, col=C61_ROPE, n=6, reg=PLASTER, k=6)
    for s in (-1, 1):
        rod(mb, (s*w/2, .0, .025), (s*w/2, -.05, .030), .010, C61_PALE, reg=W_PAINT[1])

    def pin(x, z):
        box(mb, R, (x, -.046, z-.012), (.013, .022, .058), C61_PALE, 2, bev=.003)
    prop(mb, 'picture', 'c61_disegno', c61_drawing, 0, -.028, -.285, 0)
    pin(-.13, -.030)
    pin(.13, -.030)
    for s, k, c in ((-1, 'volpe', C61_CIL), (1, 'civetta', C61_BLUD)):
        x = s*w*.355
        with put(mb, x, -.026, -.165, 0, 0, s*3):
            c61_sheet(mb, .25, .29)
            c61_flat(mb, C61_SIL[k], c, -.013, .20 if k == 'volpe' else .23, .01, -.10)
            c61_flat(mb, [('e', -.07, .09, .020, .020)] if k == 'volpe' else [('e', q, .054, .013, .013) for q in (-.007, .027)], C61_OCRA if k == 'volpe' else C61_CREAM, -.015)
        pin(x, -.012)
    return mb


# ---------- lumi di carta
def p_c61_paper_lamp(R, drop=.3, s=1., kind=0):
    """Lume di carta cerata sulle stecche di salice: a pigna, a zucca o a ghianda."""
    mb = MB()
    mb.hung = True
    pr = ([(.05, 0, .55), (.12, .05, .85), (.150, .13, 1), (.135, .22, .95), (.09, .30, .75), (.045, .34, .55)], [(.06, 0, .55), (.15, .04, .85), (.185, .12, 1), (.150, .21, .85), (.06, .25, .55)], [(.010, -.02, .5), (.075, .03, .8), (.120, .11, 1), (.128, .20, .9), (.12, .23, .65)])[kind]
    pr = [(r*s, z*s, k) for r, z, k in pr]
    top = pr[-1][1]
    z0 = -drop-top
    P = [pr[0]]+pr+[pr[-1]]
    pro = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(P[i], P[i+1], P[i+2], P[i+3])) for i in range(len(P)-3) for t in (0, .25, .5, .75)]+[pr[-1]]
    n = 24
    warm, deep = (1.30, .46, .060), (.70, .16, .018)
    with glow(mb, '#FFFFFF'):
        mb.t = None
        vs, cs = [], []
        for r, z, k in pro:
            for i in range(n):
                a = 6.2832*i/n
                q = r*(1-.035*(i % 2 == 0))
                vs.append((q*math.cos(a), q*math.sin(a), z0+z))
                cs.append(tuple(lerp(u, v, max(0, min(1, (k-.5)/.5)))*(.86 if i % 2 == 0 else 1.) for u, v in zip(deep, warm)))
        m = len(pro)
        mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)], [uv(PLASTER, .4, .4)]*len(vs), cs)
    for i in range(0, n, 2):
        a = 6.2832*i/n
        tube(mb, [((r*.968+.002)*math.cos(a), (r*.968+.002)*math.sin(a), z0+z) for r, z, _ in pro[::3]+[pro[-1]]], .0035, col=C61_WOOD, n=4, reg=PLASTER, k=1, caps=False)
    for (r, z, _) in (pr[0], pr[-1]):
        c56_ring(mb, (0, 0, z0+z), max(.012, r), .0065, C61_OCRA if kind != 2 else C61_CIL)
    if kind == 2:
        turn(mb, [(.133*s, .222*s, .7), (.138*s, .240*s, 1), (.105*s, .290*s, 1), (.03*s, .315*s, 1), (0, .32*s, 1)], C61_POST, (0, 0, z0), W_PAINT[1], 24)
    else:
        for i in range(3):
            a = 6.2832*i/3
            tube(mb, [(pr[-1][0]*math.cos(a), pr[-1][0]*math.sin(a), z0+top), (0, 0, z0+top+.09)], .003, col=C61_ROPE, n=4, reg=PLASTER, k=1)
    c56_rope(mb, [(0, 0, z0+top+(.07 if kind != 2 else .06)), (0, 0, 0)], .0065, C61_ROPE)
    soft(mb, (0, 0, z0+pr[0][1]-.075), (.022, .022, .075), C61_CIL, 2.2, .05, 10, 7)                  # nappina
    return mb


# ---------- pavimento e misure
def p_c61_step_path(R):
    """Il gioco del salto: fette di ramo incastrate a filo del pavimento, ognuna con un'orma. Si va dalla porta al teatrino saltando come l'animale."""
    mb = MB()
    pts = ((-.10, -1.72, 'lepre'), (-.62, -1.38, 'cervo'), (-.42, -.84, 'volpe'), (-.94, -.42, 'orso'), (-.70, .16, 'lince'), (-1.08, .68, 'corvo'), (-.52, .98, 'lepre'), (-.05, 1.36, 'cervo'))
    cs = (C61_OCRA, C61_BLU, C61_CIL)
    for i, (x, y, k) in enumerate(pts):
        a = math.degrees(math.atan2(pts[min(7, i+1)][1]-pts[max(0, i-1)][1], pts[min(7, i+1)][0]-pts[max(0, i-1)][0]))-90
        with put(mb, x, y, 0, a):
            turn(mb, [(.186, .000, .55), (.184, .006, .85), (.172, .008, 1), (.150, .008, 1)], '#B8834C', reg=W_PAINT[1], n=30, wob=.03, seed=i)
            turn(mb, [(.152, .008, .9), (.148, .0095, 1), (0, .0095, 1)], cs[i % 3], reg=PLASTER, n=30, wob=.03, seed=i)
            with put(mb, 0, 0, .0105, 0, -90):
                c61_flat(mb, c61_track(k), C61_CREAM if cs[i % 3] != C61_OCRA else C61_DARK, 0, .27)
    return mb


def p_c61_height_post(R):
    """Le altezze dei bambini, a tacche sull'arcione accanto alla porta: ognuno ha il suo colore. La piu' alta e' il segno di un grande, con un nastro."""
    mb = MB()
    cs = (C61_CIL, C61_BLU, C61_OCRA, C61_GREEN)
    for i, z in enumerate((.78, .84, .90, .97, 1.02, 1.10, 1.15, 1.24, 1.31, 1.42)):
        a = -90+(-1)**i*15
        P = [(.103*math.cos(math.radians(a+q)), .103*math.sin(math.radians(a+q)), z+.0) for q in (-32, -16, 0, 16, 32)]
        tube(mb, P, .0068, col=cs[(i*3+i//4) % 4], n=6, reg=PLASTER, k=1)
    tube(mb, [(.105*math.cos(math.radians(a)), .105*math.sin(math.radians(a)), 1.74) for a in range(-150, -29, 20)], .009, col=C61_CREAM, n=6, reg=PLASTER, k=1)
    c50_ribbon(mb, 0, -.112, 1.735, C61_CIL, .20)
    return mb


def c61_bell(m, Q):
    """La campanella della merenda."""
    turn(m, [(.036, 0, .7), (.040, .004, 1.05), (.030, .024, 1), (.025, .046, 1), (.012, .060, 1), (0, .062, 1)], C61_OCRA, reg=PLASTER, n=22, sm=1)
    turn(m, [(.007, .058, .8), (.010, .074, 1), (.008, .094, 1), (.012, .108, 1.05), (0, .114, 1)], C61_CIL, reg=W_PAINT[1], n=12, sm=1)


# ---------- la stanza
def cd_hearth_school(R):
    """La casa dei bambini: chi e' al taglio li lascia qui al mattino. Imparano le orme, contano gli anelli, crescono i cedri nuovi. Due ganci si sono appena svuotati; al capo della tavola c'e' un posto apparecchiato per un grande che sta per tornare."""
    rm = Room('cd_hearth_school')
    X, Y, h = C61_X, C61_Y, C61_H
    wx = 1.32
    F = c61_shell(rm, R, X, [('WallFront', wx, .98, 1.12, .92, C61_CIL), ('WallFront', 2*X-wx, .98, 1.12, .92, C61_CIL)])
    # stufa
    rm.put(p_c61_warm_stove(R, c61_vz(Y-.56)+.10), -X+.03, Y-.03, solid=False)
    rm.box((-X, Y-1.52, 0), (-X+1.52, Y, 2.0))
    rm.box((-X, Y-2.66, 0), (-X+.66, Y, .44))
    rm.box((-X, Y-.66, 0), (-X+2.66, Y, .44))
    rm.box((-X, Y-1.75, 0), (-X+1.75, Y, .42))
    rm.light('omni', (-X+1.95, Y-1.95, .80), '#FF8A3A', 1.0, 5.4, True)
    m = MB()
    prop(m, 'boots', 'c61_pantofole', c61_felt_shoe, -X+.36, Y-1.60, .432, 74)
    rm.put(m, 0, 0, solid=False)
    # disegni e teatrino
    on_wall(rm, F, 'WallBack', p_c61_drawing_line(R), X-.72, 1.78, .02, False)
    tx = 1.04
    on_wall(rm, F, 'WallBack', p_c61_shadow_theatre(R), X+tx, out=.05)
    rm.light('omni', (tx, Y-1.05, 1.02), '#FFB050', .42, 3.0)
    rm.put(p_c61_puppet_pot(R), tx-1.02, Y-.44, 12)
    for x, y, c, d in ((.42, 1.56, C61_CIL, C61_OCRA), (.98, 1.42, C61_OCRA, C61_BLUD), (1.56, 1.60, C61_BLU, C61_CREAM)):
        rm.put(p_c61_floor_pad(R, c, d), x, y, R.uniform(0, 90), .004, solid=False)
    m = MB()
    prop(m, 'toy', 'c61_ombra_volpe', c61_puppet('volpe', .20), 1.36, 1.25, .012, 34)
    rm.put(m, 0, 0, solid=False)
    # tana
    lx = X-.80
    rm.put(p_c61_hollow_log(R), lx, Y-.05, 0)
    m = MB()
    prop(m, 'book', 'c61_libro_foglie', c61_book, lx+.14, Y-1.36, .328, -14)
    rm.put(m, 0, 0, solid=False)
    rm.light('omni', (lx, Y-1.02, .98), '#FFB45E', .42, 2.2)
    rm.put(p_c61_paper_lamp(R, .05, .42, 1), lx+.05, Y-.98, 0, 1.13, 'Base', False)
    # parete destra
    on_wall(rm, F, 'WallRight', p_c61_tree_village(R), Y-.44, out=.06)
    rm.light('omni', (X-1.05, .42, 1.62), '#FFB45E', .35, 3.0)
    on_wall(rm, F, 'WallFront', p_c61_toy_shelf(R), wx, out=.055)
    # tavola
    x0, y0 = 1.02, -.42
    m = p_c61_ring_table(R)
    c61_table_things(m, R, .50)
    prop(m, 'bell', 'c61_campanella', c61_bell, .36, .02, .501, 0)
    rm.put(m, x0, y0, 0)
    for x, y, r, hh, c, s in ((1.17, .04, .185, .42, C61_WOOD, C61_CIL), (.28, -.86, .150, .30, C61_BLU, None), (-.42, -.80, .145, .25, C61_OCRA, None), (-1.14, .06, .150, .32, C61_CIL, None), (-.40, .80, .140, .27, C61_BLU, None), (.36, .84, .150, .34, C61_OCRA, None)):
        q = MB()
        c61_stool(q, R, r, hh, c, s)
        rm.put(q, x0+x, y0+y, 0)
    # fronte
    on_wall(rm, F, 'WallRight', p_c61_low_pegs(R), Y+1.52, out=.05)
    on_wall(rm, F, 'WallFront', p_c61_nursery(R), 2*X-wx+.02, out=.06)
    rm.put(p_c61_height_post(R), 1.74, -Y+.075, 180, 0, 'WallFront', False)
    # sinistra: orme, creta, telaio
    ty = -.42
    rm.put(p_c61_track_wall(R), -X+.02, ty, 90, 0, 'WallLeft', False)
    on_wall(rm, F, 'WallLeft', p_c61_clay_table(R), Y+ty, out=.055)
    on_wall(rm, F, 'WallLeft', p_c61_loom(R), Y-1.95, out=.06)
    m = MB()
    prop(m, 'spool', 'c61_spola', c61_shuttle, -X+.36, -1.30, 0, 70)
    rm.put(m, 0, 0, 0, .001, solid=False)
    rm.put(p_c61_rocking_stag(R), -2.35, -1.20, -28)
    rm.put(p_c61_step_path(R), 0, 0, 0, .002, solid=False)
    # lumi di carta
    for i, (x, y, d, s, e) in enumerate(((-1.74, -.55, .30, 1.15, 1.0), (-.86, 1.05, .20, 1.0, .60), (1.74, -1.25, .30, 1.1, .95), (2.9, .55, .22, 1.0, .70), (-3.0, -.75, .16, .95, .62))):
        z = c61_vz(y)-.12
        rm.put(p_c61_paper_lamp(R, d, s, (0, 2, 1, 0, 2)[i]), x, y, 0, z, 'Ceiling', False)
        rm.light('omni', (x, y, z-d-.42*s), '#FFB966', e, 5.0)
    rm.info['spawn'] = [0, .05, Y-.62]
    rm.ampia = True
    return rm


ROOMS.update(cd_hearth_school=cd_hearth_school)
THEMES['c61_scuola'] = (['crumbs'], ['leaves'])
THEME_OF.update(cd_hearth_school='c61_scuola')
FEW.update(cd_hearth_school=12)
