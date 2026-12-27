# Interni di Cedar Deep: l'infermeria dei boscaioli (casa forest_loggers_house). Tronchi di cedro chiari, biancheria crema, salvia, un accento di rosso mattone.
# Il giro del lavoro si legge nella stanza: il paiolo bolle le bende, lo stendino le asciuga, il banco le arrotola, l'armadio tiene i balsami, le brandine aspettano.
C58_LOGS = ('#A87848', '#B4844E', '#9C6C3E', '#BA8E58', '#A67442')
C58_FLOOR = ('#886038', '#946A42', '#7C5632', '#9C744C', '#845C38')
C58_POST, C58_WOOD, C58_PALE, C58_DARK = '#8A5C38', '#A8764A', '#CFA06A', '#6A452C'
C58_LINEN, C58_LINEN2 = '#D8C8A6', '#C6B48F'
C58_SAGE, C58_SAGE2, C58_BRICK = '#7E8E68', '#66785A', '#A8432F'
C58_STONE = ('#8E8C98', '#A09CA2', '#7C7A88', '#AAA49E', '#94908E')
C58_ROPE = '#C2A67A'


# ---------- attrezzi comuni
def c58_drape(mb, pts, W, w, col, step=.04, nu=8, fold=0., waves=2.5, fringe=None, taper=None, sd=0., off=.007):
    """Stoffa larga w stesa lungo una linea di punti: due facce, pieghe morbide, frangia ai capi."""
    C_ = [p for p, _ in c56_path(pts, step)]
    m = len(C_)-1
    W = Vector(W).normalized()
    fr = []
    for i, p in enumerate(C_):
        T = (C_[min(i+1, m)]-C_[max(i-1, 0)]).normalized()
        S = (W-T*W.dot(T)).normalized()
        fr.append((p, S, T.cross(S)))
    cf = col if callable(col) else (lambda u, v: hx(col))

    def f(u, v, k=0.):
        p, S, N = fr[min(m, round(v*m))]
        ww = w*(taper(v) if taper else 1.)
        a = u*waves*6.2832+sd+1.3*math.sin(5*v+sd)
        return p+S*((u-.5)*ww+.006*math.sin(19*v+sd))+N*(fold*math.sin(a)+k)
    sh = lambda u, v: tuple(c*(.90+.13*math.sin(u*waves*6.2832+sd+1.3*math.sin(5*v+sd)+1.2)*(1 if fold else .3)) for c in cf(u, v))
    o, mb.t = getattr(mb, 't', None), None
    with d42_cls(mb, CLOTH_):
        sheet(mb, lambda u, v: f(u, v, off/2), nu, m, PLASTER, sh, lambda u, v: (.2+.3*u, .2+.5*v), flip=True)
        sheet(mb, lambda u, v: f(u, v, -off/2), nu, m, PLASTER, sh, lambda u, v: (.2+.3*u, .2+.5*v))
        if fringe:
            for v, e in ((0, 1), (1, -1)):
                k = max(4, round(w/.022))
                for i in range(k):
                    p = f((i+.5)/k, v)
                    d = (C_[0]-C_[1] if v == 0 else C_[-1]-C_[-2]).normalized()
                    tube(mb, [p, p+d*.045+W*.006*math.sin(i*2.1)], .0042, .003, fringe, 4, PLASTER, 1, caps=False)
    mb.t = o


def c58_vase(mb, x, y, z, col, h, r, neck=.5, plug=None):
    """Vasetto di coccio col tappo di tela legata."""
    k = r*neck
    turn(mb, [(r*.62, 0, .65), (r*.95, h*.26, .92), (r, h*.45, 1), (r*.84, h*.68, 1), (k, h*.84, .86), (k*1.2, h*.97, 1.08), (k*.9, h*.96, .6), (0, h*.90, .4)], col, (x, y, z), PLASTER, 16)
    if plug:
        turn(mb, [(k*1.32, h*.90, .7), (k*1.24, h*1.0, 1), (k*.8, h*1.07, 1.05), (0, h*1.08, 1)], plug, (x, y, z), PLASTER, 13, wob=.08)


def c58_lash(mb, c, d, r, turns=4):
    """Legatura di corda: giri stretti attorno all'asse d."""
    o = mb.M.copy()
    mb.M = o @ Matrix.Translation(Vector(c)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    z0 = -turns*.0065
    P = [(r-.006, z0, .5)]
    for i in range(turns):
        P += [(r+.0065, z0+.013*(i+.5), 1.05), (r-.001, z0+.013*(i+1), .55)]
    turn(mb, P, C58_ROPE, reg=PLASTER, n=13)
    mb.M = o


def c58_cover(mb, x0, x1, w, top, df, db, col, puff=.010, sq=.17, hem=None, sd=0., mess=0.):
    """Coperta distesa su un letto lungo x (muro a y=0, sponda libera a y=-w): cade davanti di df e dietro di db; imbottita a riquadri."""
    r, e = .055, .030
    A, B = df-r, w+2*e-2*r
    q = math.pi*r/2
    T = A+q+B+q+max(.01, db-r)

    def prof(s):
        if s < A:
            return -w-e, top-df+s, 0.
        s -= A
        if s < q:
            a = s/r
            return -w-e+r*(1-math.cos(a)), top-r+r*math.sin(a), a/1.571
        s -= q
        if s < B:
            return -w-e+r+s, top, 1.
        s -= B
        if s < q:
            a = s/r
            return e-r+r*math.sin(a), top-r+r*math.cos(a), 1-a/1.571
        return e, top-r-(s-q), 0.

    def P(u, v):
        s = v*T
        y, z, flat = prof(s)
        x = lerp(x0, x1, u)
        b = puff*abs(math.sin(math.pi*(x-x0)/sq)*math.sin(math.pi*s/sq))**.6
        hang = max(0, 1-s/max(.01, A))
        n = .010*n3((x*2.2, s*2.2, sd), 1.4, 3)+mess*(.5*n3((x*3.1, s*2.6, sd), 1.2, 9)+.35*abs(math.sin(9*x+5*s+sd)))
        return Vector((x+(.010+mess*.4)*math.sin(7*s+sd)*(1 if u in (0, 1) else .3), y-(1-flat)*(b+.016*hang*math.sin(17*x+sd))*(1 if y < -w/2 else -1), z+flat*(b+n)))
    g = .050 if puff or mess else .085
    nx, ny = max(4, round((x1-x0)/g)), max(12, round(T/g))
    f = lambda u, v: tuple(c*(.80+.24*abs(math.sin(math.pi*(x1-x0)*u/sq)*math.sin(math.pi*v*T/sq))**.4) for c in (col(u*(x1-x0)/sq, v*T/sq) if callable(col) else hx(col)))
    o, mb.t = getattr(mb, 't', None), None
    with d42_cls(mb, CLOTH_):
        sheet(mb, P, nx, ny, PLASTER, f, lambda u, v: (.2+.4*u, .2+.5*v))
        sheet(mb, lambda u, v: P(u, v)+Vector((0, .012 if v < .3 else 0, -.012)), nx//2, ny//2, PLASTER, lambda u, v: tuple(c*.6 for c in f(u, v)), None, flip=True)
    mb.t = o
    h = hem or C58_LINEN2
    with d42_cls(mb, CLOTH_):
        for u in (0, 1):
            tube(mb, [P(u, j/ny) for j in sorted({*range(0, ny+1, 2), ny})], .011, col=h, n=5, reg=PLASTER, k=1)
        tube(mb, [P(i/nx, 0) for i in sorted({*range(0, nx+1, 2), nx})], .011, col=h, n=5, reg=PLASTER, k=1)


def c58_pillow(mb, x, y, z, a=0, tilt=0, s=(.34, .56, .13), col=C58_LINEN, stripe=None):
    """Cuscino di piuma con gli angoli tirati e, se serve, le righe tessute."""
    with put(mb, x, y, z, a, 0, tilt), d42_cls(mb, CLOTH_):
        n, m = 30, 9
        for up in (1, -1):
            f = lambda u, v, up=up: (lambda p, q: Vector((p*s[0]/2*(1-.09*(1-abs(q)**2.2)*(abs(p))), q*s[1]/2*(1-.07*(1-abs(p)**2.2)*abs(q)), s[2]*.5+up*s[2]*.5*((1-p**4)*(1-q**4))**.55*(1+.10*n3((p*1.7, q*1.7, up), 1.2, 4)))))(2*u-1, 2*v-1)
            g = lambda u, v: tuple(c*(.78+.24*min(1, 5*min(u, 1-u, v, 1-v))) for c in hx(stripe if stripe and (abs(v-.20) < .035 or abs(v-.80) < .035 or abs(v-.28) < .012 or abs(v-.72) < .012) else col))
            o, mb.t = getattr(mb, 't', None), None
            sheet(mb, f, 8, 14, PLASTER, g, lambda u, v: (.2+.3*u, .2+.3*v), flip=up < 0)
            mb.t = o


def c58_roll(mb, x, y, z, r=.036, h=.085, col=C58_LINEN, lie=None):
    """Benda arrotolata, in piedi o coricata: la spirale si vede in testa, la coda e' fermata da uno spillo."""
    with put(mb, x, y, z+(r if lie is not None else 0), lie or 0, 90 if lie is not None else 0), d42_cls(mb, CLOTH_):
        if lie is not None:
            mb.M = mb.M @ Matrix.Translation((0, 0, -h/2))
        P = [(0, 0, .5), (r*.96, 0, .7), (r, .004, .9), (r, h-.004, 1.02), (r*.96, h, 1.05)]
        for i in range(3, 0, -1):
            q = r*.25*i
            P += [(q+.0035, h, 1.0), (q+.0015, h-.0035, .55), (q-.0015, h, 1.0)]
        turn(mb, P+[(0, h, .9)], col, reg=PLASTER, n=13)
        tube(mb, [(r*.92*math.cos(a), r*.92*math.sin(a)+.004, h*.52) for a in (0, .25)]+[(r*1.12, .010, h*.52)], .0022, col='#9A968E', n=5, reg=PLASTER, k=1)


def c58_shell(mb, L, r0, r1, arc=170, col='#C98E58', strap=None, curl=0.):
    """Stecca di corteccia di cedro curvata: mezzo guscio lungo L verso l'alto, fuori fibroso, dentro foderato; due cinghie."""
    A = math.radians(arc)
    F = lambda u, v, k=0.: (lambda a, r: Vector((r*math.sin(a), -r*math.cos(a)+curl*math.sin(math.pi*v), L*v+.018*math.cos(a*2.2)*(1 if v > .5 else -1)*abs(2*v-1)**6)))((u-.5)*A, lerp(r0, r1, v)+k+.004*math.sin(9*v))
    fib = lambda u, v: .82+.20*n3((u*22, v*1.5, 3), 1.)+.10*math.sin(46*u)
    with tint(mb, col):
        sheet(mb, lambda u, v: F(u, v), 13, 7, W_PAINT[1], fib, lambda u, v: (v, .1+.8*u))
    with tint(mb, '#B9A884'), d42_cls(mb, CLOTH_):
        sheet(mb, lambda u, v: F(u, v, -.011), 10, 5, PLASTER, lambda u, v: .72+.2*u, None, flip=True)
    for v in (0, 1):
        tube(mb, [F(i/9, v, -.005) for i in range(10)], .0065, col=C58_PALE, n=5, reg=PLASTER, k=1)
    for u in (0, 1):
        tube(mb, [F(u, i/5, -.005) for i in range(6)], .0065, col=C58_PALE, n=5, reg=PLASTER, k=1)
    if strap:
        for v in (.24, .76):
            c56_strap(mb, [F(i/8, v, .006) for i in range(9)], (0, 0, 1), .026, .005, strap, step=.03)
            if L > .30:
                c56_ring(mb, F(.62, v, .012), .013, .0028, '#A8843E', 'y')


def c58_stones(mb, R, rad, z0, z1, rows, cen=lambda z: (0., 0.), hole=None, d=.15, wd=.24, full=(0, 360)):
    """Muro tondo di sassi veri, corso per corso, sul fondo scuro della malta. hole = (gradi, mezza apertura, z basso, z alto)."""
    zz = [lerp(z0, z1, j/rows) for j in range(rows+1)]
    for j in range(rows):
        z, h = zz[j], zz[j+1]-zz[j]
        r = rad(z+h/2)
        cx, cy = cen(z+h/2)
        k = max(6, round(2*math.pi*r/wd))
        ph = R.uniform(0, 1)
        for i in range(k):
            a = 360*(i+ph)/k
            if hole and hole[2]-.03 < z+h/2 < hole[3] and abs((a-hole[0]+180) % 360-180) < hole[1]+130/k*.9:
                continue
            w = 2*math.pi*r/k
            q = math.radians(a)
            with put(mb, cx+(r-d*.42)*math.cos(q), cy+(r-d*.42)*math.sin(q), z+.004, a+90+R.uniform(-3, 3), R.uniform(-3, 3)):
                soft(mb, (0, 0, 0), (w*R.uniform(.93, .99), d*R.uniform(.95, 1.14), h*R.uniform(.94, 1.0)), R.choice(C58_STONE), 4.2, .07, 10, 6, dark=.74)
    with tint(mb, '#5C5450'):
        for a0, a1, za, zb in ((0, 360, z0, z1),) if not hole else ((hole[0]+hole[1], hole[0]-hole[1]+360, z0, z1), (hole[0]-hole[1], hole[0]+hole[1], hole[3], z1)):
            sheet(mb, lambda u, v: (lambda a, z: Vector((cen(z)[0]+(rad(z)-.045)*math.cos(a), cen(z)[1]+(rad(z)-.045)*math.sin(a), z)))(math.radians(lerp(a0, a1, u)), lerp(za, zb, v)), max(6, round((a1-a0)/12)), 6, PLASTER, .7)


def c58_table(mb, R, w, d, h, col=C58_WOOD, shelf=None):
    """Banco da lavoro: due tavole a orlo vivo, gambe di ramo divaricate, traversa legata."""
    for i in range(2):
        box(mb, R, (0, -d*(.25+.5*i), h-.028), (w, d/2-.006, .056), tuple_hex(col, 1.-.07*i), 0, bev=.014)
    for sx in (-1, 1):
        for y in (-.07, -d+.07):
            c52_branch(mb, [(sx*(w/2-.07), y, 0), (sx*(w/2-.10), y, h*.5), (sx*(w/2-.12), y, h-.05)], .034, .028, C58_POST, 10, 3, (0, 0), sx+y)
        c52_branch(mb, [(sx*(w/2-.085), -.07, .18), (sx*(w/2-.085), -d+.07, .18)], .020, .020, C58_WOOD, 8, 2)
    if shelf:
        box(mb, R, (0, -d/2, .215), (w-.12, d-.08, .030), tuple_hex(col, .86), 0, bev=.008)
    else:
        c52_branch(mb, [(-w/2+.08, -d/2, .185), (0, -d/2, .20), (w/2-.08, -d/2, .185)], .020, .020, C58_WOOD, 8, 3)


def c58_curls(mb, R, x, y, z, w, k):
    """Mucchietto di trucioli posato alla quota z."""
    with put(mb, 0, 0, z):
        wood_curls(mb, R, x, y, w, .02, k)


# ---------- camino tondo
def p_c58_round_hearth(R, zt, lean):
    """Il camino tondo di sasso che da fuori si vede uscire dal tetto: bocca a ventaglio, due paioli sulla gru, uno per bollire le bende e uno a bagnomaria per la resina."""
    mb = MB()
    M = (-90, 52, .46, 1.12)
    c58_stones(mb, R, lambda z: .84-.03*z, 0, .40, 2, wd=.36, d=.20)
    turn(mb, [(.80, .33, .6), (.80, .405, .9), (0, .405, .9)], '#6E6872', reg=PLASTER, n=36)
    for r, k, w in ((.72, 11, .36), (.43, 6, .40)):                                                      # lastre del piano
        for i in range(k):
            a = 360*(i+.3)/k
            with put(mb, r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), .385, a+90):
                soft(mb, (0, 0, 0), (w*1.06, .29, .058), R.choice(C58_STONE), 5, .05, 14, 5, dark=.8)
    body = lambda z: .635 if z < 1.24 else lerp(.635, .30, min(1, (z-1.24)/.72)**.8)
    cen = lambda z: (lambda t: (lean[0]*t, lean[1]*t))(max(0, min(1, (z-1.24)/(zt-1.4)))**1.2)
    c58_stones(mb, R, lambda z: body(z), .44, 1.14, 5, hole=M, d=.19, wd=.30)
    k = 17                                                                                           # giro di cunei che chiude la bocca
    for i in range(k):
        a = 360*i/k
        with put(mb, .57*math.cos(math.radians(a)), .57*math.sin(math.radians(a)), 1.115, a+90):
            soft(mb, (0, 0, 0), (.222, .23, .185), tuple_hex(C58_STONE[(i*2) % 5], .80), 4.6, .05, 10, 6, dark=.72)
    n = 24
    tube(mb, [(.625*math.cos(math.radians(lerp(-146, -34, i/n))), .625*math.sin(math.radians(lerp(-146, -34, i/n))), 1.108) for i in range(n+1)], .017, col=IRONC, n=8, reg=PLASTER, k=1)
    for a in (-146, -34):
        soft(mb, (.625*math.cos(math.radians(a)), .625*math.sin(math.radians(a)), 1.085), (.05, .05, .045), '#6A6462', 2.4, 0, 9, 6)
    c58_stones(mb, R, lambda z: body(z), 1.30, 1.98, 4, cen, d=.17, wd=.34)
    c58_stones(mb, R, lambda z: .30, 1.98, zt, max(4, round((zt-1.98)/.20)), cen, d=.15, wd=.30)
    c = cen(1.98)
    for i in range(12):                                                                               # collana di sassi alla spalla
        a = 30*i+8
        with put(mb, c[0]+.325*math.cos(math.radians(a)), c[1]+.325*math.sin(math.radians(a)), 1.935, a+90):
            soft(mb, (0, 0, 0), (.172, .13, .085), C58_STONE[(i*3) % 5], 3.4, .06, 11, 7)
    with tint(mb, '#4A3632'):                                                                        # gola nera di fuliggine
        sheet(mb, lambda u, v: Vector((.50*math.cos(math.radians(lerp(-38, 218, u))), .50*math.sin(math.radians(lerp(-38, 218, u))), lerp(.42, 1.20, v))), 26, 4, PLASTER, lambda u, v: .95-.35*v, None, flip=True)
        turn(mb, [(0, 1.15, .45), (.56, 1.15, .5)], '#3A2A28', reg=PLASTER, n=24)
        for a in (-38, 218):
            q = math.radians(a)
            V = [(r*math.cos(q), r*math.sin(q), z) for r, z in ((.48, .42), (.60, .42), (.60, 1.15), (.48, 1.15))]
            quad(mb, V if a < 0 else V[::-1], PLASTER, .7)
            quad(mb, V[::-1] if a < 0 else V, PLASTER, .7)
    with put(mb, 0, -.12, .445):
        embers(mb, R, .74, .58, 6, .105, .85)
        for y, z, s in ((-.10, .02, 0), (.10, .02, 0), (0, .10, .1)):
            c52_branch(mb, [(-.30, y, .03+z), (0, y+s, .04+z), (.30, y+.04, .03+z)], .046, .042, '#6A4632', 10, 3, seed=y)
    with put(mb, 0, -.10, .52):
        flame(mb, R, .40, .40, 4)
    # gru di ferro: ritto a destra, braccio che esce sopra la bocca
    px, py = .50, -.44
    rod(mb, (px, py, .44), (px, py, 1.10), .015, IRONC)
    tube(mb, [(px, py, 1.03), (.20, -.50, 1.05), (-.36, -.56, 1.04)], .012, col=IRONC, n=8, reg=PLASTER)
    tube(mb, [(px, py, .78), (.36, -.47, .92), (.18, -.50, 1.045)], .008, col=IRONC, n=6, reg=PLASTER)
    x, y, z = -.20, -.50, .56                                                                      # paiolo delle bende: una striscia esce sul bordo, la forcina per pescarla
    tube(mb, [(x-.165, y, z+.225), (x-.13, y-.02, z+.36), (x, y-.02, 1.035), (x+.13, y-.02, z+.36), (x+.165, y, z+.225)], .007, col=IRONC, n=6, reg=PLASTER)
    turn(mb, [(0, 0, .5), (.10, .005, .7), (.165, .06, .95), (.178, .14, 1), (.160, .215, .95), (.180, .235, 1.15), (.168, .238, 1), (.150, .205, .5), (0, .200, .5)], '#4E4846', (x, y, z), PLASTER, 30, sm=1)
    turn(mb, [(.150, .206, .9), (.08, .212, 1), (0, .210, 1)], '#B9B09A', (x, y, z), PLASTER, 22, wob=.03)
    for i, a in enumerate((200, 262, 330)):
        q = math.radians(a)
        o = Vector((math.cos(q), math.sin(q), 0))
        c = Vector((x, y, z))
        c58_drape(mb, [c+o*.05+Vector((0, 0, .215)), c+o*.12+Vector((0, 0, .225)), c+o*.172+Vector((0, 0, .246)), c+o*.192+Vector((0, 0, .20)), c+o*.190+Vector((0, 0, 0.11-.03*i))], (-math.sin(q), math.cos(q), 0), .055, '#8E8068', .03, 4, .004, 1.2)
    tube(mb, [(x+.02, y+.02, z+.20), (x+.09, y-.03, z+.36), (x+.17, y-.09, z+.56)], .011, .010, C58_PALE, 8, W_PAINT[1], 3)
    x, y, z = .22, -.50, .60                                                                         # pentolino della resina dentro la sua acqua
    tube(mb, [(x-.105, y, z+.145), (x, y-.015, 1.045), (x+.105, y, z+.145)], .006, col=IRONC, n=6, reg=PLASTER)
    turn(mb, [(0, 0, .5), (.075, .004, .7), (.110, .05, .95), (.112, .13, 1), (.120, .148, 1.1), (.108, .150, .95), (.098, .11, .5), (0, .11, .5)], '#A8623E', (x, y, z), PLASTER, 26, sm=1)
    turn(mb, [(.070, .10, .8), (.074, .185, 1), (.080, .190, 1.1), (.068, .190, .9), (.062, .165, .5)], '#7C5A44', (x, y, z), PLASTER, 22)
    with d42_cls(mb, GLAZE):
        turn(mb, [(.064, .168, .9), (.03, .176, 1.05), (0, .176, 1.1)], '#D07E1E', (x, y, z), PLASTER, 18)
    for a, c, s in ((-150, '#6E7E5E', 1.), (-24, '#8A5A3A', .85)):                                     # vasi al caldo sull'orlo
        c58_vase(mb, .74*math.cos(math.radians(a)), .74*math.sin(math.radians(a)), .44, c, .20*s, .075*s, .55, C58_LINEN2)
    return mb


# ---------- brandine
def c58_post(mb, x, y, h, r=.044, top='palla', col=C58_POST):
    """Montante di ramo tornito a coltello, col pomo."""
    c52_branch(mb, [(x, y, 0), (x+.006, y, h*.5), (x, y, h)], r*1.05, r*.92, col, 12, 4, (0, 0 if top == 'palla' else 1), x*3+y)
    if top == 'palla':
        turn(mb, [(r*.70, 0, .7), (r*.62, .016, .8), (r*1.05, .040, 1), (r*1.10, .066, 1.05), (r*.70, .094, 1), (0, .102, 1)], C58_PALE, (x, y, h-.006), PLASTER, 16)


def c58_frame(mb, R, L, w, z=.36, hh=1.02, hf=.72, head=-1):
    """Telaio di brandina: quattro montanti, sponde di tronchetto legate, rete di corda sotto il pagliericcio."""
    H, Fo = head*(L/2-.03), -head*(L/2-.03)
    for x, h in ((H, hh), (Fo, hf)):
        for y in (-.045, -w+.045):
            c58_post(mb, x, y, h)
    for y in (-.045, -w+.045):
        c52_branch(mb, [(-L/2+.03, y, z), (0, y, z-.008), (L/2-.03, y, z)], .036, .036, C58_WOOD, 10, 4, (0, 0), y)
        for x in (H, Fo):
            c58_lash(mb, (x, y, z), (0, 0, 1), .050, 3)
    for x in (H, Fo):
        c52_branch(mb, [(x, -.045, z-.01), (x, -w+.045, z-.01)], .032, .032, C58_WOOD, 9, 2, (0, 0))
    for i in range(9):
        x = lerp(-L/2+.14, L/2-.14, i/8)
        tube(mb, [(x, -.03, z-.02), (x, -w/2, z-.05), (x, -w+.03, z-.02)], .008, col=C58_ROPE, n=5, reg=PLASTER, k=3)
    return H, Fo


def c58_mattress(mb, x0, x1, w, z, t=.13, col=C58_LINEN2):
    """Pagliericcio di tela a righe salvia, trapuntato."""
    with d42_cls(mb, CLOTH_):
        soft(mb, ((x0+x1)/2, -w/2, z), (x1-x0, w, t), col, 7, .015, 28, 8, dark=.7)
        for y in (-w-.001, .001):
            for zz in (.03, t-.03):
                tube(mb, [(lerp(x0+.05, x1-.05, i/8), y, z+zz) for i in range(9)], .007, col=C58_SAGE, n=5, reg=PLASTER, k=1)


def p_c58_bed_waiting(R, L=2.0, w=.92):
    """La brandina accanto alla porta: vuota, rifatta con cura, il risvolto stirato. Sulla testata un cedro intagliato."""
    mb = MB()
    H, Fo = c58_frame(mb, R, L, w, .36, 1.04, .68)
    pts = [(H, -.09), (H, -w/2), (H, -w+.09)]
    for z, r in ((.60, .024), (.96, .030)):
        c52_branch(mb, [(H, -.05, z), (H, -w/2, z+.03), (H, -w+.05, z)], r, r, C58_WOOD, 10, 4, (0, 0), z)
    for i in range(7):
        y = lerp(-.13, -w+.13, i/6)
        if i == 3:
            continue
        c52_branch(mb, [(H, y, .60), (H+.006, y, .78), (H, y, .975)], .013, .012, C58_PALE, 7, 3, (0, 0), i)
    box(mb, R, (H, -w/2, .79), (.026, .16, .36), C58_PALE, 2, bev=.010)
    for sx in (-1, 1):
        for i in range(4):
            for q in (-1, 1):
                seg(mb, R, (H+sx*.016, -w/2, .92-.055*i), (H+sx*.016, -w/2+q*(.022+.012*i), .880-.055*i), (.012, .010), C58_SAGE2, .002)
        seg(mb, R, (H+sx*.016, -w/2, .925), (H+sx*.016, -w/2, .645), (.012, .010), C58_SAGE2, .002)
    c52_branch(mb, [(Fo, -.05, .60), (Fo, -w/2, .62), (Fo, -w+.05, .60)], .026, .026, C58_WOOD, 10, 4, (0, 0))
    c58_mattress(mb, -L/2+.08, L/2-.08, w-.10+.06, .40)
    c58_cover(mb, -L/2+.50, L/2-.075, w-.04, .545, .17, .10, lambda i, j: hx(('#8C9A72', '#7E8E68', '#98A680')[(int(i)+2*int(j)) % 3]), .013, .162, C58_LINEN)
    c58_cover(mb, -L/2+.42, -L/2+.62, w-.03, .562, .185, .10, C58_LINEN, .0, .5, C58_LINEN, 2.)                 # risvolto del lenzuolo
    c58_cover(mb, -L/2+.09, -L/2+.45, w-.05, .536, .13, .08, '#CDBD98', .0, .5, C58_LINEN2, 4.)
    c58_pillow(mb, -L/2+.30, -w/2, .535, 0, -7, (.34, .62, .13), C58_LINEN, C58_SAGE)
    with put(mb, L/2-.32, -w/2, .562, 90):                                                             # coperta di riserva ai piedi, piegata quadrata
        for i, c in enumerate((C58_BRICK, C58_LINEN2, C58_BRICK)):
            soft(mb, (0, 0, .030*i), (.62-.01*i, .30-.006*i, .034), c, 7, .012, 28, 6, dark=.72)
    prop(mb, 'toy', 'c58_mezzo', c58_unfinished, L/2-.31, -w/2+.02, .660, 24)
    return mb


def c58_pulley(mb, R, x, y, z, r=.062, ax=0):
    """Carrucola di legno di pero con la gola, fra due guance di ferro; ruota nel piano xz."""
    with put(mb, x, y, z, ax, 90):
        turn(mb, [(0, -.016, .7), (r, -.016, .85), (r*1.03, -.012, 1), (r*.84, 0, .55), (r*1.03, .012, 1), (r, .016, 1), (r*.45, .016, .9), (r*.40, .010, .7), (0, .010, .8)], '#C79A5C', reg=PLASTER, n=28)
        rod(mb, (0, 0, -.034), (0, 0, .034), .009, '#8A8680')
    with put(mb, x, y, z, ax):
        for s in (-1, 1):
            c56_strap(mb, [(0, s*.026, -.022), (0, s*.026, r*.7), (0, s*.020, r+.022), (0, 0, r+.036)], (1, 0, 0), .026, .005, IRONC, step=.02)
        c56_ring(mb, (0, 0, r+.052), .017, .0045, IRONC, 'y')


def c58_netstone(mb, R, x, y, z, s, col, top):
    """Sasso di fiume nella sua rete di corda, appeso a (x, y, top)."""
    soft(mb, (x, y, z), (s, s*.86, s*1.02), col, 2.3, .10, 16, 10)
    for i in range(6):
        a = math.pi*i/3+.3
        c, q = math.cos(a), math.sin(a)
        tube(mb, [(x+.02*c, y+.02*q, z-.004), (x+s*.40*c, y+s*.36*q, z+s*.12), (x+s*.535*c, y+s*.47*q, z+s*.50), (x+s*.36*c, y+s*.32*q, z+s*.92), (x, y, z+s*1.25)], .0065, col=C58_ROPE, n=4, reg=PLASTER, k=2)
    for k, zz in ((.47, .22), (.545, .52), (.44, .80)):
        tube(mb, [(x+s*k*math.cos(6.2832*i/16), y+s*k*.88*math.sin(6.2832*i/16), z+s*(zz+.02*(-1)**i)) for i in range(17)], .0065, col=C58_ROPE, n=5, reg=PLASTER, k=1)
    soft(mb, (x, y, z+s*1.20), (.036, .036, .040), C58_ROPE, 2, .05, 10, 7)
    if top:
        c56_rope(mb, [(x, y, z+s*1.24), (x, y, top)], .0085, C58_ROPE)


def p_c58_bed_traction(R, L=2.05, w=.94):
    """La brandina della gamba in trazione: culla di corteccia sospesa, staffa di cuoio, corda su due carrucole e un sasso di fiume che tira piano."""
    mb = MB()
    H, Fo = c58_frame(mb, R, L, w, .38, .98, .66)
    for z in (.62, .92):
        c52_branch(mb, [(H, -.05, z), (H, -w/2, z+.02), (H, -w+.05, z)], .028, .028, C58_WOOD, 10, 4, (0, 0), z)
    for i in range(3):
        box(mb, R, (H+.012, -w/2+(i-1)*.245, .77), (.022, .225, .29), (C58_PALE, C58_WOOD, C58_PALE)[i], 2, bev=.008)
    c58_mattress(mb, -L/2+.08, L/2-.08, w-.04, .42, .14)
    zt = .575
    c58_cover(mb, -L/2+.08, L/2-.08, w-.02, zt, .10, .08, '#CDBD98', .0, .5, C58_LINEN2, 1.)
    qc = (C58_BRICK, '#C9B68E', C58_SAGE, '#B8893E', '#C9B68E', C58_SAGE2)
    c58_cover(mb, -L/2+.46, .14, w, zt+.018, .27, .10, lambda i, j: hx(qc[(int(i)*2+int(j)*3) % 6]), .014, .170, C58_BRICK, 7., .012)
    c58_pillow(mb, -L/2+.30, -w/2+.02, zt-.01, 4, -12, (.36, .64, .15), C58_LINEN, C58_BRICK)
    c58_pillow(mb, -L/2+.22, -w/2-.03, zt+.075, -6, -34, (.32, .56, .12), '#CFC09C')
    # trave sopra il letto, su due capre
    zb, yb = 1.86, -w/2
    for x in (H-.0, Fo+.0):
        for s in (-1, 1):
            c52_branch(mb, [(x, yb+s*(w/2-.02), .30), (x, yb+s*.27, 1.15), (x, yb-s*.045, zb+.10)], .034, .028, C58_POST, 11, 4, (1, 1), s+x)
        c58_lash(mb, (x, yb, zb-.015), (1, 0, 0), .060, 5)
        c52_branch(mb, [(x, yb-.30, 1.06), (x, yb+.30, 1.06)], .020, .020, C58_WOOD, 8, 2)
    c52_branch(mb, [(-L/2-.10, yb, zb-.055), (0, yb, zb-.035), (L/2+.30, yb, zb-.050)], .042, .038, C58_WOOD, 13, 6, (1, 1), 4.)
    # culla della gamba
    lx0, lx1, lz = .10, .78, .86
    with put(mb, lx0, yb-.10, lz):
        mb.M = mb.M @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                 # il guscio corre lungo il letto, aperto in su
        c58_shell(mb, lx1-lx0, .105, .082, 176, '#C08450', C58_SAGE2)
    for i in range(3):                                                                                # imbottitura di lana e fasce che la chiudono
        x = lerp(lx0+.12, lx1-.12, i/2)
        with d42_cls(mb, CLOTH_):
            soft(mb, (x, yb-.10, lz-.075), (.20, .150, .075), '#D8CBAE', 2.8, .10, 14, 8)
    cr = Vector((.40, yb, zb-.225))
    c58_pulley(mb, R, cr.x, cr.y, cr.z)
    c56_rope(mb, [(cr.x, yb, cr.z+.115), (cr.x+.01, yb, zb-.08)], .008, C58_ROPE)
    c56_sling(mb, cr.x, yb, zb-.045, .044, .030, .007, C58_ROPE)
    for x in (lx0+.13, lx1-.13):                                                                     # le due brache della culla
        for s in (-1, 1):
            c56_rope(mb, [(x, yb-.10+s*.098, lz+.0), (x+.4*(cr.x-x), yb-.06+s*.07, lz+.18), (cr.x+(x-cr.x)*.25, yb-.01+s*.018, cr.z-.17)], .0070, C58_ROPE)
    soft(mb, (cr.x, yb-.005, cr.z-.215), (.075, .050, .060), C58_ROPE, 2.2, .06, 12, 8)
    c56_ring(mb, (cr.x, yb-.004, cr.z-.145), .022, .005, IRONC, 'y')
    c56_rope(mb, [(cr.x, yb, cr.z-.120), (cr.x, yb, cr.z-.06)], .008, C58_ROPE)
    # staffa e trazione
    f = Vector((lx1+.03, yb-.10, lz))
    c56_strap(mb, [f+Vector((-.10, -.075, .0)), f+Vector((.02, -.070, 0)), f+Vector((.075, 0, 0)), f+Vector((.02, .070, 0)), f+Vector((-.10, .075, 0))], (0, 0, 1), .060, .008, '#8A5434', '#E0CC9C', step=.025)
    box(mb, R, f+Vector((.075, 0, 0)), (.022, .105, .060), C58_PALE, 1, bev=.006)
    p1 = Vector((Fo+.115, yb-.10, lz+.03))                                                             # carrucola bassa sul montante dei piedi
    seg(mb, R, (Fo, yb-.44, lz-.02), (Fo, yb+.44, lz-.02), (.060, .046), C58_WOOD, .012)
    seg(mb, R, (Fo-.01, yb-.10, lz-.02), (Fo+.15, yb-.10, lz-.02), (.045, .040), C58_POST, .008)
    c58_pulley(mb, R, p1.x, p1.y, p1.z+.042, .060)
    r = .053
    c56_rope(mb, [f+Vector((.085, 0, 0)), (lerp(f.x, p1.x, .6), p1.y, p1.z+.072)]+[(p1.x+r*math.sin(a), p1.y, p1.z+.042+r*math.cos(a)) for a in (0, .5, 1., 1.571)]+[(p1.x+r, p1.y, p1.z-.12), (p1.x+r, p1.y, .60)], .0085, C58_ROPE)
    c58_netstone(mb, R, p1.x+r, p1.y, .37, .175, '#8E8C98', .62)
    # la corda per tirarsi su, con la sua maniglia tonda
    hx_ = -L/2+.52
    c56_sling(mb, hx_, yb, zb-.045, .044, .03, .007, C58_ROPE)
    c56_rope(mb, [(hx_, yb, zb-.11), (hx_, yb, 1.40)], .010, C58_ROPE)
    P = [(hx_-.10, yb, 1.29), (hx_, yb, 1.40), (hx_+.10, yb, 1.29)]
    c56_rope(mb, P, .009, C58_ROPE)
    c52_branch(mb, [(hx_-.13, yb, 1.285), (hx_, yb, 1.275), (hx_+.13, yb, 1.285)], .017, .017, C58_PALE, 10, 3)
    for i, s in enumerate((.115, .085)):                                                             # i sassi piu' piccoli, per i giorni dopo
        rod(mb, (Fo+.01, yb+.20+.17*i, lz-.02), (Fo+.10, yb+.20+.17*i, lz+.005), .012, C58_PALE, reg=W_PAINT[1])
        c58_netstone(mb, R, Fo+.085, yb+.20+.17*i, .62+.04*i, s, ('#A09CA2', '#AAA49E')[i], lz+.004)
    return mb


def p_c58_bed_sitting(R, L=2.05, w=.90):
    """La brandina di chi ha le costole rotte e dorme seduto: lo schienale si alza su due archi dentati, dal fondo parte la scaletta di corda per tirarsi su. Testa a destra."""
    mb = MB()
    H, Fo = c58_frame(mb, R, L, w, .37, .62, .78, 1)
    t = .13
    hinge = .32
    c58_mattress(mb, -L/2+.08, hinge+.02, w-.04, .41, t)
    c52_branch(mb, [(Fo, -.05, .70), (Fo, -w/2, .715), (Fo, -w+.05, .70)], .028, .028, C58_WOOD, 10, 4, (0, 0))
    a = 47
    with put(mb, hinge, 0, .43, 0, 0, -a):                                                             # telaio dello schienale con la sua imbottitura
        for y in (-.075, -w+.075):
            c52_branch(mb, [(0, y, -.02), (.42, y, -.03), (.84, y, -.02)], .026, .024, C58_PALE, 10, 4, (1, 1), y)
        for x in (.20, .50, .80):
            c52_branch(mb, [(x, -.06, -.025), (x, -w+.06, -.025)], .018, .018, C58_WOOD, 8, 2)
        c58_mattress(mb, .02, .84, w-.06, 0, .10)
        for y, s in ((-.27, .30), (-w+.27, -.4)):
            c58_pillow(mb, .56, y+s*.03, .085, s*12, 4, (.50, .40, .14), (C58_LINEN, '#CFC09C')[s < 0], C58_SAGE2 if s > 0 else None)
    for y in (-.015, -w+.015):                                                                         # archi dentati e nottolino
        n = 11
        arc = [(hinge+.62*math.cos(math.radians(q)), y, .43+.62*math.sin(math.radians(q))) for q in range(0, 79, 6)]
        c56_strap(mb, arc, (0, 1, 0), .030, .034, C58_POST, step=.04)
        for i in range(n):
            q = math.radians(6+7*i)
            with put(mb, hinge+.648*math.cos(q), y, .43+.648*math.sin(q), 0, 0, -math.degrees(q)):
                box(mb, R, (0, 0, 0), (.030, .030, .034), C58_PALE, 2, bev=.005)
        q = math.radians(a)
        rod(mb, (hinge+.62*math.cos(q), y+.03, .43+.62*math.sin(q)), (hinge+.62*math.cos(q), y-.04, .43+.62*math.sin(q)), .013, IRONC)
        seg(mb, R, (hinge+.62, y, .37), (hinge+.62, y, .46), (.05, .04), C58_POST, .008)
    c58_cover(mb, -L/2+.08, hinge, w-.02, .545, .11, .08, '#CDBD98', .0, .5, C58_LINEN2, 3.)
    stripe = lambda i, j: hx((C58_LINEN2, C58_SAGE, C58_LINEN2, C58_BRICK, C58_LINEN2, C58_SAGE2)[int(i*1.7) % 6])
    c58_cover(mb, -L/2+.09, -.10, w, .568, .32, .10, stripe, .010, .20, C58_SAGE2, 5., .022)
    c58_drape(mb, [(-.02, -w/2+.12, .60), (.10, -w/2-.05, .625), (.16, -w/2-.26, .605), (.17, -w-.035, .56), (.16, -w-.055, .42), (.17, -w-.050, .26)], (1, .15, 0), .40, lambda u, v: hx(C58_SAGE if abs(u-.5) < .32 else C58_LINEN), .035, 12, .016, 2.2, C58_LINEN)
    # scaletta di corda dal fondo al petto
    for s in (-1, 1):
        c56_rope(mb, [(Fo, -w/2+s*.075, .735), (-.70, -w/2+s*.075, .64), (-.30, -w/2+s*.07, .628), (.02, -w/2+s*.06, .652)], .008, C58_ROPE)
    for i in range(6):
        x = lerp(-.80, -.02, i/5)
        z = lerp(.672, .640, min(1, i/2))+.012
        c52_branch(mb, [(x, -w/2-.115, z), (x+.01, -w/2, z), (x, -w/2+.115, z)], .011, .011, C58_PALE, 8, 2)
    return mb


# ---------- armadio dei balsami
def c58_amber(mb, x, y, z, k, s, lit):
    """Vasetto di vetro soffiato pieno di balsamo di resina: piu' e' vicino al lume piu' si accende. k = forma, lit 0..1."""
    F = (((.030, 0), (.044, .012), (.047, .050), (.040, .078), (.024, .090), (.024, .104), (.029, .108)),
         ((.034, 0), (.036, .010), (.036, .085), (.033, .094), (.028, .098), (.031, .110)),
         ((.022, 0), (.050, .026), (.056, .050), (.044, .078), (.018, .096), (.016, .128), (.021, .134)),
         ((.040, 0), (.054, .010), (.054, .046), (.046, .058), (.040, .062), (.043, .070)))[k % 4]
    base = (('#7E2E06', '#96400A', '#8A3608', '#6E2606'), ('#E07A14', '#EC9020', '#D86810', '#C85A0C'))
    c0, c1 = hx(base[0][(k*3+int(x*50)) % 4], 1., 1.), hx(base[1][(k*3+int(x*50)) % 4], 1., 1.)
    n = 12
    P = [(r*s, q*s) for r, q in F]
    H = P[-1][1]
    vs, cs = [], []
    for r, q in P:
        for i in range(n):
            a = 6.2832*i/n
            vs.append((x+r*math.cos(a), y+r*math.sin(a), z+q))
            f = max(0, -math.sin(a))**1.5*lit*(1-abs(2*q/H-.8)*.7)
            cs.append(tuple(lerp(p, w, max(0, f))*(.55+.45*lit) for p, w in zip(c0, c1)))
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(P)-1) for i in range(n)]
    o = mb.t
    with glow(mb, '#C8700E'):
        mb.t = None
        mb.add(vs, fs, [uv(PLASTER, .4, .4)]*len(vs), cs)
    mb.t = o
    r = P[-1][0]
    if k % 4 in (0, 3):                                                                                # tela legata sul collo
        turn(mb, [(r*1.30, H-.018, .7), (r*1.16, H-.002, 1), (r*.9, H+.007, 1.05), (0, H+.009, 1)], (C58_LINEN, C58_SAGE, C58_BRICK)[(k+int(x*70)) % 3], (x, y, z), PLASTER, 14, wob=.10)
        turn(mb, [(r*1.13, H-.012, .7), (r*1.20, H-.008, 1), (r*1.13, H-.004, .8)], C58_ROPE, (x, y, z), PLASTER, 14)
    else:
        turn(mb, [(r*.8, H-.006, .7), (r*.94, H+.014, 1), (0, H+.017, 1)], '#B98A5A', (x, y, z), PLASTER, 12)


def p_c58_balsam_cabinet(R, w=1.42, d=.40, H=2.02):
    """L'armadio dei balsami: un lume al centro tiene morbida la resina e accende l'ambra di tutti i vasi. Ante salvia aperte, sotto i cassetti delle bende."""
    mb = MB()
    zb, zt = .74, 1.86
    box(mb, R, (0, -.020, H/2), (w, .040, H), '#8A5E3A', 2, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.025), -d/2, H/2), (.050, d, H), C58_WOOD, 2, bev=.012)
    box(mb, R, (0, -d/2-.010, zb-.030), (w+.06, d+.06, .055), '#8E623A', 0, bev=.014)
    for i in range(5):                                                                                # cimasa curva con l'orlo a onda
        x = lerp(-.8, .8, (i+.5)/5)*w/2*1.25
        box(mb, R, (x, -d/2-.01, H+.012+.075*(1-(x/w*2)**2)), (w/5+.03, d+.07, .055), C58_WOOD, 0, Matrix.Rotation(math.atan(.30*x/w*2), 4, 'Y'), .014)
    with tint(mb, C58_WOOD):
        pts = [(w/2*math.cos(math.pi*i/14), 1.97+.11*math.sin(math.pi*i/14)) for i in range(15)]
        mb.add([(0, -d+.012, 1.94)]+[(x, -d+.012, z) for x, z in pts], [(0, i+2, i+1) for i in range(14)], [uv(W_PAINT[1], .5+x/w*.8, .3) for x, z in [(0, 0)]+pts], [.9]*16, smooth=False)
    box(mb, R, (0, -d+.02, 1.925), (w-.04, .040, .11), C58_PALE, 0, bev=.012)
    for i in range(3):                                                                                # rametto di cedro intagliato sulla cimasa
        for q in (-1, 1):
            tube(mb, [(q*.03, -d-.006, 1.925), (q*(.10+.09*i), -d-.010, 1.945+.012*i), (q*(.15+.10*i), -d-.006, 1.925+.02*i)], .008, .003, C58_SAGE2, 6, PLASTER, 3)
    # ripiani: aperti al centro per il lume
    nw = .30
    shelves = (zb, 1.03, 1.31, 1.60)
    for z in shelves[1:]:
        for s in (-1, 1):
            box(mb, R, (s*(nw/2+(w/2-.05-nw/2)/2), -d/2+.01, z-.014), (w/2-.05-nw/2, d-.06, .028), C58_WOOD, 0, bev=.006)
            box(mb, R, (s*(nw/2+(w/2-.05-nw/2)/2), -d+.045, z+.022), (w/2-.05-nw/2, .012, .016), C58_PALE, 0, bev=.004)
    for s in (-1, 1):
        box(mb, R, (s*nw/2, -d/2+.01, (zb+zt)/2), (.026, d-.06, zt-zb), C58_WOOD, 2, bev=.006)
    box(mb, R, (0, -d/2+.01, 1.60), (nw, d-.06, .028), C58_WOOD, 0, bev=.006)
    with put(mb, 0, -.048, 1.24, 0, 90):                                                               # riflettore d'ottone battuto dietro la fiamma
        turn(mb, [(.128, .020, .6), (.136, .034, .9), (.128, .038, 1.1), (.10, .018, .95), (.05, .008, 1.05), (0, .006, 1.1)], '#A8762E', reg=PLASTER, n=28)
    turn(mb, [(0, 0, .6), (.075, 0, .7), (.080, .014, 1), (.030, .030, .9), (.022, .10, .9), (.034, .125, 1), (.070, .145, 1), (.076, .200, 1.05), (.066, .205, .9), (.0, .19, .7)], '#6E5426', (0, -.21, zb), PLASTER, 22)
    with put(mb, 0, -.21, zb+.215):
        flame(mb, R, .13, .055, 1)
    for a in range(4):
        q = math.radians(45+90*a)
        tube(mb, [(.074*math.cos(q), -.21+.074*math.sin(q), zb+.20), (.084*math.cos(q), -.21+.084*math.sin(q), zb+.30), (.050*math.cos(q), -.21+.050*math.sin(q), zb+.44)], .0045, col='#A8843E', n=5, reg=PLASTER)
    c56_ring(mb, (0, -.21, zb+.44), .050, .005, '#A8843E')
    ks = 0
    for si, z in enumerate(shelves):
        for s in (-1, 1):
            n = (4, 5, 5, 5)[si]
            for i in range(n):
                x = s*(nw/2+.075+(w/2-.05-nw/2-.13)*i/(n-1))
                ks += 1
                kk = (ks*7+si) % 4
                sc = R.uniform(1.15, 1.45)*(1.12 if si == 0 else 1.)
                near = max(0, 1-math.hypot(x, (z+.07-1.02)*1.3)/.95)
                if ks == 14:
                    c58_vase(mb, x, -.20, z, ('#6E7E5E', '#8A5A3A', '#B9A884')[ks % 3], .17, .055, .6, C58_LINEN2)
                    continue
                c58_amber(mb, x, -d+.13+R.uniform(-.01, .02), z, kk, sc, .25+.75*near)
                if si in (1, 2) and i % 2:
                    c58_amber(mb, x+s*.03, -.115, z, (kk+1) % 4, sc*1.12, .20+.7*near)
    for i, (x, c) in enumerate(((-.07, C58_BRICK), (.02, C58_SAGE), (.09, C58_LINEN))):
        c58_vase(mb, x, -.20, 1.614, c, .15+.02*(i % 2), .042, .6, C58_LINEN2)
    # cassetti sotto, uno aperto sulle bende
    for r in range(2):
        for c in range(3):
            x = (c-1)*(w-.10)/3
            z = .13+.28*r
            o = .15 if (r, c) == (1, 2) else 0
            box(mb, R, (x, -d-.005-o, z+.13), ((w-.10)/3-.012, .030, .262), (C58_SAGE, '#74845E', '#88986F')[(r+c) % 3], 0, bev=.012)
            c56_ring(mb, (x, -d-.036-o, z+.115), .026, .0055, '#A8843E', 'y')
            soft(mb, (x, -d-.028-o, z+.128), (.030, .022, .026), '#A8843E', 2, 0, 9, 6)
            if o:
                for s in (-1, 1):
                    box(mb, R, (x+s*.205, -d-o/2, z+.11), (.016, o+.02, .20), C58_PALE, 1, bev=.003)
                box(mb, R, (x, -d-o/2, z+.17), (.40, o, .010), C58_PALE, 1, bev=.002)
                for i in range(4):
                    c58_roll(mb, x-.14+.092*i, -d-o/2+.01, z+.172, .038, .080, (C58_LINEN, '#CFC09C')[i % 2])
    box(mb, R, (0, -d/2, .06), (w-.03, d-.03, .12), C58_DARK, 0, bev=.010)
    # ante aperte, col gancio degli attrezzi all'interno
    for s in (-1, 1):
        with put(mb, s*(w/2-.01), -d-.004, zb+.01):
            mb.M = mb.M @ Matrix.Rotation(math.radians(-s*38), 4, 'Z')
            W = .50
            box(mb, R, (s*W/2, 0, .555), (W, .030, 1.10), C58_SAGE, 2, bev=.010)
            for z in (.045, 1.065):
                box(mb, R, (s*W/2, -.018, z), (W, .020, .080), C58_SAGE2, 0, bev=.006)
            for x in (.035, W-.035):
                box(mb, R, (s*x, -.018, .555), (.068, .020, 1.10), C58_SAGE2, 2, bev=.006)
            box(mb, R, (s*W/2, -.022, .70), (W-.12, .022, .036), C58_PALE, 0, bev=.005)
            for i in range(4):
                x = s*(.105+.095*i)
                rod(mb, (x, -.03, .70), (x, -.06, .708), .006, '#A8843E')
                if s < 0:                                                                            # misurini di corno, dal grande al piccolo
                    q = 1.15-.17*i
                    rod(mb, (x, -.052, .70), (x, -.052, .70-.16*q), .006, C58_PALE, reg=W_PAINT[1])
                    soft(mb, (x, -.052, .70-.215*q), (.052*q, .034, .062*q), '#C9A878', 2.1, 0, 12, 8)
                elif i % 2 == 0:                                                                       # sacchetti d'erbe asciutte
                    soft(mb, (x, -.062, .53), (.080, .058, .105), (C58_LINEN2, C58_SAGE)[i//2], 2.4, .08, 14, 9)
                    turn(mb, [(.018, 0, .7), (.014, .012, .7), (.030, .040, 1), (.012, .044, .7)], (C58_LINEN2, C58_SAGE)[i//2], (x, -.062, .628), PLASTER, 12)
                    c56_ring(mb, (x, -.062, .640), .016, .004, C58_BRICK)
                else:                                                                                  # spatole
                    box(mb, R, (x, -.050, .60), (.020, .007, .17), C58_PALE, 2, bev=.003)
                    soft(mb, (x, -.050, .47), (.036, .010, .09), C58_PALE, 3, 0, 12, 7)
            for i in range(3):                                                                         # mazzi d'erba a testa in giu'
                x = s*(.13+.12*i)
                c = ('#5E6E46', '#6E7A4A', '#8A7A4A')[i]
                for j in range(1, 4):
                    soft(mb, (x+.024*(j-2), -.040-.008*(j % 2), .20+.012*abs(j-2)), (.044, .026, .15), tuple_hex(c, .85+.08*(j % 3)), 2, .10, 8, 6)
                tube(mb, [(x, -.036, .33), (x, -.034, .375)], .014, .006, '#8A7448', 7, PLASTER, 1)
                c56_ring(mb, (x, -.036, .335), .017, .004, C58_BRICK)
    return mb


# ---------- bende: stendino e banco dell'arrotolatore
def p_c58_bandage_airer(R, w=1.20, drop=.62):
    """Lo stendino che sale e scende: quattro bacchette fra due teste curve, le corde vanno alle carrucole e alla galloccia sul muro. Origine alla quota delle bacchette."""
    mb = MB()
    ys = (-.16, -.30, -.44, -.58)
    for s in (-1, 1):
        x = s*w/2
        c56_strap(mb, [(x, -.06, -.02), (x, -.22, .012), (x, -.37, .022), (x, -.52, .012), (x, -.68, -.02)], (0, 0, 1), .075, .026, C58_PALE, step=.05)
        for y in (-.16, -.58):
            c56_rope(mb, [(x, y, .02), (x*.99, -.37, .36)], .007, C58_ROPE)
        c56_rope(mb, [(x*.99, -.37, .36), (x*.98, -.37, drop)], .008, C58_ROPE)
        c58_pulley(mb, R, x*.98, -.37, drop-.02, .040, 90)
    for i, y in enumerate(ys):
        c52_branch(mb, [(-w/2-.05, y, .0), (0, y, -.012), (w/2+.05, y, .0)], .013, .013, C58_WOOD, 9, 5, (1, 1), i)
    n = 0
    for j, y in enumerate(ys):
        x = -w/2+.09
        while x < w/2-.08:
            n += 1
            b = R.choice((.075, .085, .10))
            L1, L2 = R.uniform(.34, .60), R.uniform(.25, .52)
            if (n*7) % 9 == 4:
                x += .10
                continue
            c = ('#BDAE8C', '#B2A27E', '#C2B492', '#AD9C78')[n % 4]
            sd = n*1.7
            c58_drape(mb, [(x+.006*math.sin(sd), y-.030, -L1), (x, y-.022+.010*math.sin(sd), -L1*.5), (x, y-.017, -.02), (x, y, .012), (x, y+.017, -.02), (x, y+.022, -L2*.5), (x-.005, y+.028, -L2)], (1, .05*math.sin(sd), 0), b, c, .085, 3, .005, 1., None, None, sd)
            x += b+R.uniform(.018, .035)
    c56_rope(mb, [(-w/2*.98, -.37, drop+.02), (-w/2-.02, -.20, drop-.02), (-w/2-.03, -.05, .30), (-w/2-.03, -.045, -.42)], .007, C58_ROPE)    # la tira, fermata al muro
    seg(mb, R, (-w/2-.03, -.045, -.52), (-w/2-.03, -.045, -.36), (.026, .040), C58_POST, .008)
    for i in range(4):
        tube(mb, [(-w/2-.05, -.07, -.40-.02*i), (-w/2-.01, -.075, -.47+.018*i)], .007, col=C58_ROPE, n=6, reg=PLASTER, k=1)
    return mb


def p_c58_roller_bench(R, w=1.06, d=.46, h=.80):
    """Il banco dell'arrotolatore: la striscia asciutta sale dalla cesta, passa fra due bastoni che la tirano e la manovella la avvolge."""
    mb = MB()
    c58_table(mb, R, w, d, h, C58_WOOD, True)
    x0 = .10
    for s in (-1, 1):
        box(mb, R, (x0+s*.13, -.23, h+.10), (.034, .13, .20), C58_POST, 2, bev=.010)
        box(mb, R, (x0+s*.13, -.23, h+.012), (.060, .24, .026), C58_POST, 1, bev=.008)
    rod(mb, (x0-.17, -.23, h+.145), (x0+.21, -.23, h+.145), .011, C58_PALE, reg=W_PAINT[1])
    with put(mb, x0-.05, -.23, h+.145, 0, 0, 90), d42_cls(mb, CLOTH_):                                  # rullo a meta'
        r = .058
        turn(mb, [(.012, 0, .5)]+[q for i in range(1, 6) for q in ((.011*i-.002, 0, .55), (.011*i+.004, -.003, 1.))]+[(r, .004, 1), (r, .096, 1), (.05, .10, 1), (.012, .10, .6)], C58_LINEN, reg=PLASTER, n=26)
    tube(mb, [(x0+.21, -.23, h+.145), (x0+.225, -.25, h+.10), (x0+.225, -.27, h+.055)], .008, col=IRONC, n=7, reg=PLASTER)
    rod(mb, (x0+.222, -.272, h+.055), (x0+.295, -.272, h+.055), .014, C58_PALE, .012, reg=W_PAINT[1])
    for y, z in ((-.36, .10), (-.40, .06)):
        rod(mb, (x0-.125, y, h+z), (x0+.125, y, h+z), .008, C58_PALE, reg=W_PAINT[1])
    for s in (-1, 1):
        box(mb, R, (x0+s*.13, -.38, h+.06), (.022, .10, .12), C58_POST, 2, bev=.006)
    c58_drape(mb, [(x0, -.285, h+.17), (x0, -.350, h+.112), (x0, -.385, h+.085), (x0, -.42, h+.060), (x0-.02, -.49, h+.02), (x0-.06, -.525, h-.12), (x0-.14, -.51, .52), (x0-.24, -.36, .455)], (1, 0, 0), .090, C58_LINEN, .035, 4, .003, 1.)
    c56_wicker(mb, R, x0-.26, -d/2-.02, .23, .175, .19)
    with d42_cls(mb, CLOTH_):
        for i in range(9):
            a = 2.4*i
            q = .030+.080*(i/9)**.5
            p = Vector((x0-.26+q*math.cos(a), -d/2-.02+q*math.sin(a), .400+.02*(i % 3)))
            c58_drape(mb, [p+Vector((-.05, .03, -.02)), p+Vector((0, 0, .035)), p+Vector((.05, -.02, .02)), p+Vector((.06, .03, -.02))], (.4, 1, 0), .07, (C58_LINEN, '#CFC09C')[i % 2], .025, 3, .004, 1., None, None, i)
    for i, (x, y) in enumerate(((-.40, -.13), (-.31, -.15), (-.36, -.225), (-.22, -.12), (-.27, -.21))):
        c58_roll(mb, x, y, h, .038, .085, (C58_LINEN, '#CFC09C', '#D2C49E')[i % 3])
    c58_roll(mb, -.31, -.165, h+.086, .036, .08, C58_LINEN)
    for i, (x, y, a) in enumerate(((.38, -.10, 20), (.42, -.19, 70))):
        prop(mb, 'linen', f'c58_{i}', lambda m, Q: c58_roll(m, 0, 0, 0, .040, .090, C58_LINEN), x, y, h, a)
    prop(mb, 'tool', 'c58_forbici', c58_shears, -.34, -.355, h+.001, 28)
    for i in range(2):                                                                                # rulli pronti sul ripiano sotto
        c58_roll(mb, .22+.10*i, -.20, .23, .040, .09, C58_LINEN2, 90)
    return mb


def c58_shears(m, Q):
    """Forbici a molla da bende: una sola lama d'acciaio piegata."""
    tube(m, [(-.10, .010, .008), (-.150, .030, .008), (-.172, 0, .008), (-.150, -.030, .008), (-.10, -.010, .008)], .0055, col='#6A6866', n=7, reg=PLASTER)
    for s in (-1, 1):
        with put(m, -.10, s*.010, .004*(s+1)+.002, -s*4):
            f = [(0, -.010), (.11, -.012*s-.006), (.150, -.012*s), (.11, .010), (0, .010)]
            for flip in (0, 1):
                with tint(m, STEEL):
                    V = [(a, b, .004*(1-flip)) for a, b in f]
                    m.add(V, [tuple(range(5))[::-1] if flip else tuple(range(5))], [uv(PLASTER, .4, .4)]*5, [1.05, 1.1, 1.15, .9, .9], smooth=False)
            for (a, b), (c, d) in zip(f, f[1:]+f[:1]):
                with tint(m, '#6A6866'):
                    quad(m, [(a, b, 0), (c, d, 0), (c, d, .004), (a, b, .004)], PLASTER, 1.)


# ---------- banco delle stecche
def p_c58_splint_bench(R, w=1.62, d=.56, h=.82):
    """Il banco delle stecche: la corteccia sta a mollo nel truogolo caldo, si curva sulle forme di gamba e di braccio, le cinghie la tengono finche' e' asciutta."""
    mb = MB()
    c58_table(mb, R, w, d, h, C58_WOOD, True)
    # forma della gamba su due cavalletti
    zf = h+.185
    with put(mb, -.54, -.31, zf):
        mb.M = mb.M @ Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))               # la forma corre lungo il banco, il guscio la copre da sopra
        turn(mb, [(0, 0, .7), (.080, .004, .9), (.084, .06, 1), (.076, .16, 1), (.080, .24, 1), (.072, .36, 1), (.048, .52, 1), (.044, .58, 1), (0, .585, .9)], '#D2A670', reg=W_PAINT[1], n=22, sm=1)
        with put(mb, 0, 0, .10):
            c58_shell(mb, .40, .098, .072, 235, '#B4713E', '#7A4A30')
    for x in (-.44, -.05):
        for s in (-1, 1):
            c52_branch(mb, [(x, -.31+s*.10, h), (x, -.31+s*.07, h+.09), (x, -.31+s*.035, zf-.045)], .014, .012, C58_POST, 8, 3, (0, 1), s)
        soft(mb, (x, -.31, zf-.10), (.036, .12, .045), C58_POST, 3, .04, 12, 7)
    # forma dell'avambraccio con la mano, in piedi, gia' vestita
    bx, by = .22, -.17
    turn(mb, [(0, 0, .6), (.085, 0, .7), (.088, .018, 1), (.030, .030, .9), (.028, .05, .9)], C58_POST, (bx, by, h), W_PAINT[1], 20)
    turn(mb, [(.036, .05, .9), (.050, .10, 1), (.052, .18, 1), (.040, .27, 1), (.030, .32, 1), (.040, .35, 1), (.042, .39, 1), (.030, .42, 1)], '#D2A670', (bx, by, h), W_PAINT[1], 18, sm=1)
    for i in range(4):
        q = i-1.5
        tube(mb, [(bx+.018*q, by, h+.405), (bx+.023*q, by-.006, h+.45), (bx+.025*q, by-.018, h+.485-.008*abs(q))], .0095, .0075, '#D2A670', 8, W_PAINT[1], 3)
    tube(mb, [(bx-.030, by-.005, h+.36), (bx-.062, by-.018, h+.395), (bx-.068, by-.028, h+.425)], .011, .008, '#D2A670', 8, W_PAINT[1], 3)
    with put(mb, bx, by, h+.10):
        c58_shell(mb, .21, .064, .050, 220, '#B4713E', C58_BRICK)
    # truogolo fumante con le strisce a mollo
    tx, ty = .56, -.30
    for s in (-1, 1):
        box(mb, R, (tx, ty+s*.13, h+.075), (.42, .026, .15), C58_POST, 0, bev=.008)
        box(mb, R, (tx+s*.20, ty, h+.075), (.026, .25, .15), C58_POST, 1, bev=.008)
    with d42_cls(mb, GLAZE):
        box(mb, R, (tx, ty, h+.105), (.38, .24, .010), '#5E7A70', 0, bev=.001)
    for i in range(4):
        y = ty-.085+.055*i
        c58_drape(mb, [(tx-.17, y, h+.10), (tx-.05, y, h+.118), (tx+.12, y+.01, h+.125), (tx+.24, y+.012, h+.20), (tx+.30, y+.014, h+.26+.02*(i % 2))], (0, 1, 0), .044, ('#A8683C', '#B87A4A', '#9A5C34')[i % 3], .04, 3, 0)
    # sotto: corteccia arrotolata e cesta di cinghie
    for i in range(3):
        x = -.52+.20*i
        with put(mb, x, -.06, .23+.085, 0, 90):
            for k in range(3):
                q = .080-.021*k
                sheet(mb, lambda u, v, q=q: Vector(((q-.010*u)*math.cos(6.0*u+k), (q-.010*u)*math.sin(6.0*u+k), .42*v)), 18, 2, W_PAINT[1], lambda u, v: tuple(c*(.72+.3*n3((u*9, v*2, k), 1.)) for c in hx('#8E5436')), lambda u, v: (v, u))
                sheet(mb, lambda u, v, q=q: Vector(((q-.006-.010*u)*math.cos(6.0*u+k), (q-.006-.010*u)*math.sin(6.0*u+k), .42*v)), 18, 2, W_PAINT[1], lambda u, v: tuple(c*.8 for c in hx('#D2A06A')), lambda u, v: (v, u), flip=True)
    c56_wicker(mb, R, .46, -d/2, .23, .17, .17)
    for i in range(6):
        a = 1.05*i
        c56_strap(mb, [(.46+.06*math.cos(a+q), -d/2+.06*math.sin(a+q), .37+.03*q+.008*i) for q in (0, .9, 1.8, 2.7)], (0, 0, 1), .028, .005, ('#8A5434', C58_SAGE2, '#A8703E')[i % 3], step=.03)
    prop(mb, 'mallet', 'c58_mazzuolo', lambda m, Q: (turn(m, [(0, 0, .6), (.036, 0, .8), (.040, .015, 1), (.040, .075, 1), (.036, .09, 1), (0, .09, 1)], C58_PALE, (0, 0, 0), W_PAINT[1], 18), tube(m, [(0, -.03, .045), (0, -.12, .040), (0, -.22, .014)], .012, .014, C58_POST, 9, W_PAINT[1], 3)), .02, -.44, h+.001, -62)
    return mb


def p_c58_splint_wall(R, w=1.62):
    """La rastrelliera delle stecche pronte, dalla gamba dell'uomo grande al polso di un bambino, ognuna col suo piolo."""
    mb = MB()
    for z in (.02, .62):
        c52_branch(mb, [(-w/2, -.035, z), (0, -.040, z+.008), (w/2, -.035, z)], .024, .024, C58_POST, 10, 6, (1, 1), z)
    D = ((.56, .085, .066, C58_SAGE2), (.50, .078, .060, '#8A5434'), (.44, .070, .054, C58_BRICK), (.38, .062, .048, C58_SAGE2), (.32, .054, .042, '#8A5434'), (.26, .046, .036, C58_BRICK), (.20, .038, .030, C58_SAGE2))
    x = -w/2+.12
    for i, (L, a, b, c) in enumerate(D):
        rod(mb, (x, -.03, .62), (x, -.12, .640), .011, C58_PALE, reg=W_PAINT[1])
        with put(mb, x, -.090 if i % 3 != 1 else -.055, .60-L, 0 if i % 3 != 1 else 180):
            c58_shell(mb, L, b, a, 175, ('#A86C3C', '#965A32', '#B4784A')[i % 3], c)
        tube(mb, [(x-a*.5, -.10, .585), (x, -.112, .650), (x+a*.5, -.10, .585)], .005, col=C58_ROPE, n=5, reg=PLASTER)
        x += a*2+.075+(.02 if i < 3 else .01)
    return mb


# ---------- stampelle e gamba di legno
def c58_crutch(mb, R, H, pad, seed=0):
    """Stampella da un ramo biforcuto, scortecciata; appoggio imbottito e legato, puntale di cuoio."""
    z = H*.56
    c52_branch(mb, [(0, 0, .02), (.008*math.sin(seed), 0, H*.3), (0, 0, z)], .017, .021, C58_PALE, 9, 3, (0, 0), seed)
    for s in (-1, 1):
        c52_branch(mb, [(0, 0, z-.05), (s*.030, 0, z+.06), (s*.062, 0, H*.78), (s*.082, 0, H-.02)], .016, .013, C58_PALE, 7, 3, (0, 0), seed+s)
    c52_branch(mb, [(-.066, 0, H*.77), (0, 0, H*.765), (.066, 0, H*.77)], .013, .013, C58_WOOD, 9, 2)
    c58_lash(mb, (0, 0, z-.035), (0, 0, 1), .023, 3)
    with d42_cls(mb, CLOTH_):
        tube(mb, [(-.125, 0, H-.004), (-.06, 0, H-.022), (0, 0, H-.028), (.06, 0, H-.022), (.125, 0, H-.004)], .029, col=pad, n=10, reg=PLASTER, k=2)
    for x in (-.075, 0, .075):
        c56_ring(mb, (x, 0, H-.024), .030, .004, C58_ROPE, 'x')
    turn(mb, [(0, 0, .5), (.024, 0, .6), (.026, .05, 1), (.021, .056, .9)], '#6A4630', reg=PLASTER, n=12)


def p_c58_crutch_rack(R, w=.94):
    """La rastrelliera delle stampelle, dalla piu' alta a quella di un bambino. Una sola misura per ciascuno."""
    mb = MB()
    box(mb, R, (0, -.17, .045), (w, .24, .050), C58_POST, 0, bev=.014)
    for s in (-1, 1):
        c52_branch(mb, [(s*(w/2-.05), -.04, .05), (s*(w/2-.05), -.04, .60), (s*(w/2-.05), -.04, 1.06)], .028, .026, C58_POST, 10, 4, (0, 1), s)
    box(mb, R, (0, -.075, .80), (w, .050, .070), C58_WOOD, 0, bev=.012)
    for i in range(5):
        x = lerp(-w/2+.13, w/2-.13, i/4)
        H = (1.42, 1.30, 1.36, 1.18, .82)[i]
        for s in (-1, 1):
            rod(mb, (x+s*.034, -.09, .80), (x+s*.034, -.175, .815), .010, C58_PALE, reg=W_PAINT[1])
        turn(mb, [(.034, 0, .5), (.038, .006, 1), (.030, .008, .6), (0, .008, .4)], C58_DARK, (x, -.20, .068), PLASTER, 14)
        with put(mb, x, -.20, .072, (0, 4, -5, 3, 0)[i], -5.0):
            c58_crutch(mb, R, H, (C58_BRICK, C58_SAGE, C58_LINEN2, C58_SAGE2, C58_BRICK)[i], i*1.3)
    return mb


def c58_leg(mb, R):
    """Gamba di legno su misura, coricata lungo x: coppa foderata, polpaccio tornito con un tralcio di cedro inciso, caviglia, puntale."""
    with put(mb, -.26, 0, 0, 0, 0, 90):
        turn(mb, [(.050, .05, .45), (.062, .004, .7), (.074, 0, 1), (.080, .010, 1.05), (.078, .09, 1), (.070, .16, 1), (.066, .22, 1.03), (.050, .33, 1), (.032, .42, .95), (.027, .46, .9), (.036, .475, 1.05), (.036, .490, 1.05), (.027, .505, .9), (.030, .56, 1), (.036, .60, 1), (0, .603, .8)], '#E0B47C', reg=W_PAINT[1], n=20, sm=1)
        for z in (.045, .10):
            turn(mb, [(.079, z-.010, .7), (.0835, z, 1), (.078, z+.010, .8)], '#8A5434', reg=PLASTER, n=28)
        for k in range(2):
            a0 = 2.2+3.1416*k
            L = [(lerp(.069, .040, i/12)*math.cos(a0+.9*i/12), lerp(.069, .040, i/12)*math.sin(a0+.9*i/12), .17+.21*i/12) for i in range(13)]
            tube(mb, L, .0035, col='#8E5A34', n=5, reg=PLASTER, k=1)
            for i in range(2, 12, 2):
                x, y, z = L[i]
                soft(mb, (x*1.01, y*1.01, z-.008), (.022, .022, .026), C58_SAGE2, 2, 0, 7, 5)
        with d42_cls(mb, CLOTH_):
            turn(mb, [(.074, .002, .8), (.070, -.010, 1.05), (.058, -.006, .9), (.050, .05, .5), (0, .06, .4)], '#D8CBAE', reg=PLASTER, n=24, wob=.12)


def p_c58_leg_bench(R, w=1.36, d=.48, h=.80):
    """Il banco sotto la finestra dove si intaglia la gamba nuova: due ganasce di legno la stringono, i trucioli cadono, la bacchetta tiene la misura dell'altra gamba."""
    mb = MB()
    c58_table(mb, R, w, d, h, '#96683E', False)
    y = -.335
    for x in (-.19, .02):                                                                             # ganasce con la vite di legno
        for s in (-1, 1):
            box(mb, R, (x, y+s*.092, h+.085), (.060, .045, .17), C58_POST, 2, bev=.010)
        rod(mb, (x, y-.15, h+.045), (x, y+.13, h+.045), .013, C58_PALE, reg=W_PAINT[1])
        for i in range(6):
            c56_ring(mb, (x, y-.118-.007*i, h+.045), .013, .0022, C58_WOOD, 'y')
        rod(mb, (x-.055, y-.156, h+.045), (x+.055, y-.156, h+.045), .010, C58_PALE, reg=W_PAINT[1])
    with put(mb, .02, y, h+.150, 0, 0, 0):
        c58_leg(mb, R)
    for s in (-1, 1):                                                                                 # cinghie da legare alla coscia
        c56_strap(mb, [(-.23, y+s*.075, h+.16), (-.30, y+s*.10, h+.12), (-.38, y+s*.09, h+.012), (-.52, y+s*.05, h+.006)], (0, .3, 1), .030, .005, '#8A5434', '#E0CC9C', step=.03)
    for i in range(4):
        c58_curls(mb, R, (-.10, .20, .36, .05)[i], (-.36, -.33, -.20, -.12)[i], h, .16, 4)
    rod(mb, (-.60, -.09, h+.012), (.30, -.075, h+.012), .009, C58_PALE, reg=W_PAINT[1])                   # bacchetta di misura con le tacche a filo
    for x in (-.50, -.31, -.02, .18):
        c56_ring(mb, (x, -.086, h+.012), .011, .003, C58_BRICK, 'x')
    prop(mb, 'chisel', 'c58_coltello', c58_drawknife, .44, -.33, h+.002, 14)
    for i, (x, s) in enumerate(((.50, 1.), (.60, .72))):                                                # forme di piede sul fondo del banco
        with put(mb, x, -.12, h, 90, 0, 0, s):
            soft(mb, (0, -.03, 0), (.085, .22, .062), '#D2A670', 2.6, .03, 18, 9, W_PAINT[1])
            turn(mb, [(.034, .035, .9), (.030, .09, 1), (.033, .15, 1), (0, .152, .9)], '#D2A670', (0, .045, 0), W_PAINT[1], 16, sm=1)
    for x, y_, s in ((.30, -.30, .9), (-.30, -.36, .7), (.05, -.52, 1.)):
        c58_curls(mb, R, x, y_, 0, .34*s, 7)
    c52_branch(mb, [(-.42, -.15, .11), (0, -.17, .12), (.40, -.16, .11)], .085, .075, C58_PALE, 16, 5, (1, 1), 9.)       # il ceppo per la prossima
    return mb


def c58_drawknife(m, Q):
    """Coltello a due manici."""
    tube(m, [(-.115, .062, .014), (-.110, .015, .012), (-.085, 0, .010)], .006, col='#6A6866', n=6, reg=PLASTER)
    tube(m, [(.115, .062, .014), (.110, .015, .012), (.085, 0, .010)], .006, col='#6A6866', n=6, reg=PLASTER)
    box(m, Q, (0, -.002, .009), (.180, .026, .006), STEEL, 0, bev=.002)
    box(m, Q, (0, -.018, .008), (.176, .010, .003), '#C4CAC8', 0, bev=.0005)
    for s in (-1, 1):
        rod(m, (s*.115, .058, .014), (s*.120, .145, .016), .011, C58_PALE, .014, reg=W_PAINT[1])


# ---------- acqua
def p_c58_wash_stump(R, d=.30):
    """Il lavamani: catino di rame in un ceppo di cedro cavo, brocca sulla mensola, e lo scolo di rame che attraversa il muro e va nel fosso."""
    mb = MB()
    y, h = -.32, .76
    n = 40
    rib = lambda a, z: (.255+.10*math.exp(-z/.12)+.030*math.exp(-((z-h)/.10)**2))*(1+.045*math.sin(7*a+1.3*z)+.02*math.sin(17*a))
    with tint(mb, '#8E5E40'):
        sheet(mb, lambda u, v: Vector((rib(6.2832*u, h*v)*math.cos(6.2832*u), y+rib(6.2832*u, h*v)*.88*math.sin(6.2832*u), h*v)), n, 10, W_PAINT[1], lambda u, v: .78+.22*math.sin(7*6.2832*u+1.3*h*v+1.2)+.16*n3((u*30, v*3, 2), 1.), lambda u, v: (tri_wave(v*1.2), tri_wave(u*4)))
    R0 = [(rib(6.2832*i/n, h)*math.cos(6.2832*i/n), y+rib(6.2832*i/n, h)*.88*math.sin(6.2832*i/n), h) for i in range(n)]
    I0 = [(.205*math.cos(6.2832*i/n), y+.200*math.sin(6.2832*i/n), h+.012) for i in range(n)]
    with tint(mb, '#D9A96E'):
        mb.add(R0+I0, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n), [.72]*n+[1.05]*n)
    turn(mb, [(.234, .010, .8), (.240, .022, 1.1), (.228, .028, 1.1), (.205, .012, .95), (.165, -.055, .8), (.09, -.095, .65), (.018, -.105, .5), (0, -.105, .3)], '#B87048', (0, y, h), PLASTER, 40, sm=1)
    with d42_cls(mb, GLAZE):
        turn(mb, [(.186, -.026, .85), (.10, -.024, 1), (0, -.025, 1.05)], '#8FA8A0', (0, y, h), PLASTER, 32)
    # scolo: esce dal ceppo, scende e passa il muro
    tube(mb, [(.20, y+.02, .52), (.33, y+.03, .50), (.385, y+.08, .40), (.39, y+.16, .30), (.39, -.12, .26), (.39, .05, .24)], .026, col='#A8623E', n=12, reg=PLASTER, k=6)
    for p, ax in (((.262, y+.022, .515), 'x'), ((.388, y+.115, .355), 'z')):
        c56_ring(mb, p, .029, .007, '#C98A5A', ax)
    with put(mb, .39, -.050, .262, 0, 90):
        turn(mb, [(.030, 0, .7), (.066, 0, .8), (.066, .010, 1), (.034, .016, 1)], '#8A8680', reg=PLASTER, n=22)
    # mensola con brocca, panno, sapone
    box(mb, R, (0, -.115, 1.12), (.80, .23, .040), C58_WOOD, 0, bev=.012)
    for s in (-1, 1):
        curve_seg(mb, R, (s*.30, -.02, .90), (s*.30, -.04, 1.05), (s*.30, -.19, 1.10), (.040, .040), C58_POST)
    jug(mb, R, -.17, -.125, 1.14, '#D0C4A4', .26, 25)
    for i, c in enumerate(('#C9B98E', '#A8B088', '#C9B98E')):
        soft(mb, (.07+.012*(i % 2), -.12+.01*i, 1.14+.030*i), (.095, .065, .032), c, 5, .03, 14, 7)
    turn(mb, [(0, 0, .6), (.05, 0, .7), (.058, .10, 1), (.062, .104, 1.1), (.052, .10, .6), (0, .02, .4)], '#8A5A3A', (.27, -.12, 1.14), PLASTER, 20)
    for i in range(4):
        tube(mb, [(.262+.008*i, -.12+.006*(i % 2), 1.17), (.245+.018*i, -.118, 1.30), (.235+.026*i, -.112, 1.36)], .005, col=C58_PALE, n=6, reg=W_PAINT[1])
        soft(mb, (.235+.026*i, -.112, 1.345), (.020, .016, .040), ('#C9B98E', C58_LINEN)[i % 2], 2.4, .05, 8, 6)
    rod(mb, (-.36, -.03, .98), (-.36, -.14, .99), .010, C58_PALE, reg=W_PAINT[1])
    c58_drape(mb, [(-.36, -.150, .52), (-.36, -.140, .75), (-.36, -.125, .97), (-.36, -.105, 1.000), (-.36, -.080, .97), (-.36, -.070, .70)], (1, 0, 0), .26, lambda u, v: hx(C58_BRICK if .05 < v < .09 or .12 < v < .14 else '#BFB08E'), .05, 10, .012, 1.8, None, lambda v: 1-.55*math.exp(-((v-.55)/.22)**2))
    return mb


# ---------- tavola della sagoma
def p_c58_body_board(R, w=.60, H=1.16):
    """La sagoma: un uomo di cedro chiaro intarsiato in una tavola scura; un piolo mattone dove fa male, salvia dove e' guarito."""
    mb = MB()
    for i in range(3):
        box(mb, R, ((i-1)*w/3, -.022, H/2), (w/3-.004, .040, H-.02*(i % 2)), ('#7A5034', '#84583A', '#744A30')[i], 2, bev=.008)
    for z in (.10, H-.10):
        box(mb, R, (0, -.050, z), (w+.05, .024, .060), C58_WOOD, 0, bev=.008)
    f = lambda v: '#B98A56'
    y = -.050
    with put(mb, 0, y, 0):
        soft(mb, (0, 0, .860), (.125, .036, .150), '#B98A56', 2.1, .02, 20, 11)
        c54_limb(mb, [(0, 0, .86), (0, 0, .82), (0, 0, .74), (0, 0, .62), (0, 0, .52)], [(.030, .014), (.075, .016), (.098, .018), (.078, .018), (.078, .017)], f, 18, 5)
        for s in (-1, 1):
            c54_limb(mb, [(s*.075, 0, .800), (s*.130, 0, .72), (s*.165, 0, .60), (s*.178, 0, .48), (s*.186, 0, .43)], [(.032, .015), (.030, .015), (.025, .014), (.020, .013), (.022, .012)], f, 14, 4)
            c54_limb(mb, [(s*.042, 0, .555), (s*.055, 0, .42), (s*.060, 0, .33), (s*.062, 0, .22), (s*.075, 0, .175)], [(.042, .017), (.038, .017), (.030, .016), (.026, .015), (.034, .013)], f, 14, 4)
    for x, z, c in ((.060, .30, C58_BRICK), (-.062, .665, C58_BRICK), (-.172, .57, '#56693F'), (.128, .72, '#56693F'), (-.056, .42, '#56693F')):
        rod(mb, (x, y-.010, z), (x, y-.040, z), .006, C58_PALE, reg=W_PAINT[1])
        soft(mb, (x, y-.044, z-.015), (.042, .032, .042), c, 2, 0, 12, 8)
    for i in range(6):                                                                                 # pioli che aspettano, in fila sul listello
        soft(mb, (-.20+.08*i, -.076, .085), (.026, .028, .026), (C58_BRICK, C58_SAGE)[i % 2], 2, 0, 10, 7)
    return mb


# ---------- sedia di chi veglia
def p_c58_vigil_chair(R):
    """La sedia di chi veglia, scavata in un solo tronco di cedro: braccioli lucidi, cuscino salvia, la coperta mattone buttata sul bracciolo."""
    mb = MB()
    r = .335
    sm = lambda t: (lambda q: q*q*(3-2*q))(min(1, max(0, t)))
    top = lambda a: .40+.25*sm((2.30-abs(a))/.35)+.50*sm((1.25-abs(a))/.95)                            # a = 0 dietro
    wob = lambda a, z: (1+.10*math.exp(-z/.10)+.028*math.sin(6*a+1.1)+.014*math.sin(13*a))
    pt = lambda a, z, q: Vector((q*wob(a, z)*math.sin(a), q*wob(a, z)*math.cos(a)+.10*max(0, z-.45)*max(0, math.cos(a)), z))
    A = lambda u: lerp(-math.pi, math.pi, u)
    with tint(mb, '#8E5E40'):
        sheet(mb, lambda u, v: pt(A(u), top(A(u))*v, r), 46, 12, W_PAINT[1], lambda u, v: .76+.18*math.sin(6*A(u)+2.2)+.20*n3((u*34, v*3, 5), 1.), lambda u, v: (tri_wave(v*1.6), tri_wave(u*5)), flip=True)
    with tint(mb, C58_PALE):
        sheet(mb, lambda u, v: pt(A(u), lerp(.395, max(.40, top(A(u))), v), r-.052), 46, 7, W_PAINT[1], lambda u, v: .78+.24*v, lambda u, v: (tri_wave(v), tri_wave(u*3)))
    sheet(mb, lambda u, v: (lambda a: pt(a, top(a), lerp(r, r-.052, v))+Vector((0, 0, .020*math.sin(math.pi*v))))(A(u)), 46, 4, PLASTER, lambda u, v: tuple(c*(.9+.15*math.sin(math.pi*v)) for c in hx('#E2B47A')), None, flip=True)
    turn(mb, [(.30, .385, .8), (.29, .398, .95), (0, .398, .95)], C58_WOOD, reg=PLASTER, n=30)
    with d42_cls(mb, CLOTH_):
        soft(mb, (0, -.015, .392), (.53, .53, .100), C58_SAGE, 3.0, .03, 30, 10)
        for x, y in ((0, 0), (.12, .09), (-.12, .09), (.12, -.11), (-.12, -.11)):
            soft(mb, (x, y-.015, .480), (.026, .026, .014), C58_LINEN, 2, 0, 9, 5)
    c58_pillow(mb, 0, .175, .60, 90, 72, (.34, .36, .11), C58_LINEN2, C58_SAGE2)
    bl = lambda u, v: hx(C58_LINEN if .08 < v < .12 or .16 < v < .18 or .88 < v < .92 or .82 < v < .84 else C58_BRICK)
    c58_drape(mb, [(.13, -.10, .490), (.235, -.09, .50), (.275, -.07, .60), (.300, -.06, .676), (.345, -.06, .680), (.385, -.07, .58), (.392, -.07, .38), (.385, -.06, .17)], (0, 1, 0), .40, bl, .035, 12, .014, 2.4, C58_LINEN)
    return mb


# ---------- animali dei guariti
def c58_animal(mb, k, c='#D2A268'):
    """Animaletto intagliato, alto un pollice lungo: 0 orso, 1 gufo, 2 lepre, 3 volpe, 4 lontra, 5 passero, 6 cervo, 7 riccio. Guarda verso -y."""
    g = W_PAINT[1]
    d = tuple_hex(c, .62)
    eye = lambda x, y, z: [soft(mb, (s*x, y, z), (.007, .006, .007), '#4A3226', 2, 0, 6, 4) for s in (-1, 1)]
    B = lambda p, s, e=2.3, col=c: soft(mb, p, s, col, e, .04, 11, 6, g)
    if k == 0:
        B((0, .010, .016), (.062, .092, .060)); B((0, -.046, .040), (.044, .042, .042)); B((0, -.066, .046), (.022, .022, .018), 2.2, d)
        [B((s*.022, y, 0), (.022, .024, .034)) for s in (-1, 1) for y in (-.018, .038)]; [B((s*.016, -.040, .076), (.014, .010, .014)) for s in (-1, 1)]; eye(.011, -.062, .064)
    elif k == 1:
        B((0, 0, 0), (.058, .050, .088), 2.4); B((0, -.004, .066), (.056, .050, .042), 2.6); [B((s*.020, -.002, .100), (.012, .012, .018)) for s in (-1, 1)]
        [soft(mb, (s*.013, -.028, .078), (.021, .008, .021), '#E6C48A', 2, 0, 10, 6) for s in (-1, 1)]
        [soft(mb, (s*.013, -.033, .084), (.008, .005, .008), '#4A3226', 2, 0, 6, 4) for s in (-1, 1)]; B((0, -.030, .070), (.007, .010, .011), 2, '#B8803E'); [B((s*.028, .004, .016), (.012, .036, .054), 2.2, d) for s in (-1, 1)]
    elif k == 2:
        B((0, .012, 0), (.046, .070, .056)); B((0, -.026, .034), (.034, .040, .036)); [tube(mb, [(s*.009, -.018, .064), (s*.013, -.006, .092), (s*.014, .004, .112)], .007, .004, c, 8, g, 3) for s in (-1, 1)]
        B((0, .048, .012), (.020, .020, .020), 2, '#E6D0A8'); [B((s*.014, -.034, 0), (.014, .024, .020)) for s in (-1, 1)]; eye(.013, -.038, .052)
    elif k == 3:
        B((0, .004, .020), (.036, .076, .040)); B((0, -.044, .042), (.036, .036, .034)); B((0, -.064, .046), (.016, .028, .014)); [B((s*.013, -.040, .068), (.013, .008, .022), 1.7) for s in (-1, 1)]
        tube(mb, [(0, .040, .042), (.016, .066, .038), (.020, .088, .054)], .012, .006, d, 9, g, 4); [rod(mb, (s*.012, y, .026), (s*.012, y, 0), .006, d, reg=g) for s in (-1, 1) for y in (-.024, .028)]; eye(.010, -.058, .062)
    elif k == 4:
        tube(mb, [(0, .080, .008), (0, .045, .016), (0, .005, .028), (0, -.020, .056), (0, -.030, .078)], .010, .017, c, 11, g, 5); B((0, -.036, .074), (.034, .038, .028)); B((0, .012, .006), (.036, .060, .040)); eye(.011, -.051, .090); [B((s*.016, -.032, .036), (.010, .022, .012), 2.2, d) for s in (-1, 1)]
    elif k == 5:
        B((0, 0, .012), (.040, .056, .040)); B((0, -.022, .038), (.030, .030, .028)); B((0, -.040, .048), (.008, .014, .007), 2, '#B8803E'); B((0, .036, .026), (.018, .036, .008), 2.6, d); [B((s*.018, .004, .020), (.008, .036, .022), 2.1, d) for s in (-1, 1)]; rod(mb, (0, 0, 0), (0, 0, .016), .006, d); eye(.009, -.032, .054)
    elif k == 6:
        B((0, .008, .040), (.036, .076, .036)); tube(mb, [(0, -.022, .060), (0, -.034, .086), (0, -.040, .098)], .012, .009, c, 9, g, 3); B((0, -.048, .092), (.022, .038, .022))
        [rod(mb, (s*.011, y, .050), (s*.012, y, 0), .0052, d, reg=g) for s in (-1, 1) for y in (-.018, .034)]
        for s in (-1, 1):
            tube(mb, [(s*.006, -.036, .110), (s*.020, -.032, .130), (s*.022, -.034, .150)], .0036, .0022, '#E6C48A', 6, g, 3); tube(mb, [(s*.018, -.032, .126), (s*.032, -.036, .140)], .0028, .002, '#E6C48A', 5, g, 2)
        eye(.010, -.056, .106)
    else:
        B((0, .008, 0), (.062, .076, .050), 2.2, d)
        for i in range(26):
            a, b = 2.4*i, .25+1.15*(i/26)
            n = Vector((math.cos(a)*math.sin(b), math.sin(a)*math.sin(b)*.9+.12, math.cos(b)*.9)); p = Vector((0, .008, .022))+Vector((n.x*.028, n.y*.034, n.z*.026)); rod(mb, p, p+n*.016, .0036, c, .001, 5, g)
        B((0, -.036, .006), (.028, .034, .024)); B((0, -.054, .014), (.008, .008, .008), 2, '#4A3226'); eye(.009, -.046, .021)


def c58_unfinished(m, Q):
    """L'animale di chi stava in questo letto: solo mezzo intagliato, l'altra meta' e' ancora legno."""
    box(m, Q, (.028, 0, .032), (.064, .056, .064), '#C08E58', 2, bev=.007)
    with put(m, 0, 0, 0, -90):
        soft(m, (0, -.026, 0), (.048, .072, .056), '#DDB07A', 2.3, .05, 16, 9, W_PAINT[1])
        soft(m, (0, -.060, .030), (.036, .040, .036), '#DDB07A', 2.3, .05, 14, 8, W_PAINT[1])
        soft(m, (0, -.078, .036), (.018, .018, .015), '#B8844E', 2.2, 0, 9, 6, W_PAINT[1])
        for s in (-1, 1):
            soft(m, (s*.013, -.056, .060), (.012, .009, .013), '#DDB07A', 2, 0, 8, 5, W_PAINT[1])
            soft(m, (s*.018, -.040, 0), (.018, .024, .022), '#DDB07A', 2.3, .04, 9, 6, W_PAINT[1])


def p_c58_sill_animals(R, w=1.10):
    """Sul davanzale, un animale per ogni guarito, in fila verso la porta."""
    mb = MB()
    order = (0, 2, 1, 6, 4, 7, 3, 5)
    cs = ('#B4844E', '#9A6638', '#A87444', '#BE9460', '#8C5A32')
    for i, k in enumerate(order):
        x = lerp(-w/2+.04, w/2-.04, i/7)
        y = -.205+.012*math.sin(i*2.3)
        if k in (0, 1, 6):
            prop(mb, 'toy', f'c58_{("orso", "gufo", "", "", "", "", "cervo")[k]}', lambda m, Q, k=k, i=i: c58_animal(m, k, cs[i % 5]), x, y, 0, (-1)**i*14)
        else:
            with put(mb, x, y, 0, (-1)**i*16):
                c58_animal(mb, k, cs[i % 5])
    return mb


# ---------- corda dei primi passi, corsia, biancheria, ceppi
def p_c58_first_steps(R, L=3.0, z=2.27, xs=(-1.07, 1.07)):
    """La pertica dei primi passi: chi si rialza va dal letto alla porta tenendosi alle maniglie di cuoio. Un nastro per ogni maniglia lasciata indietro."""
    mb = MB()
    c52_branch(mb, [(-L/2, 0, z), (-L/4, 0, z+.012), (0, 0, z-.006), (L/4, 0, z+.010), (L/2, 0, z)], .036, .034, C58_PALE, 13, 8, (1, 1), 3.)
    for x in xs:                                                                                     # staffe di ferro inchiodate ai fianchi della catena
        for s in (-1, 1):
            c56_strap(mb, [(x+s*.104, 0, z+.27), (x+s*.104, 0, z+.12), (x+s*.104, 0, z+.03)], (0, 1, 0), .050, .008, IRONC, step=.05)
            c56_ring(mb, (x+s*.104, 0, z), .043, .009, IRONC, 'x')
            for q in (.17, .24):
                soft(mb, (x+s*.110, 0, z+q-.010), (.014, .022, .022), '#6A6462', 2, 0, 8, 5)
    for i in range(6):
        x = lerp(-L/2+.18, L/2-.18, i/5)
        lo = z-.40-.02*(i % 2)
        q = [(x, .040, z+.02), (x, 0, z+.044), (x, -.040, z+.02), (x, -.050, z-.10), (x, -.075, lo+.06), (x, -.050, lo), (x, .050, lo), (x, .075, lo+.06), (x, .050, z-.10)]
        c56_strap(mb, q, (1, 0, 0), .034, .006, ('#8A5434', '#9A6238')[i % 2], '#E0CC9C', None, True, .055)
        rod(mb, (x, -.058, lo+.004), (x, .058, lo+.004), .017, C58_PALE, reg=W_PAINT[1])
        c = (C58_BRICK, C58_SAGE, C58_LINEN)[i % 3]
        with put(mb, x, 0, z-.115, 0):
            soft(mb, (0, -.056, -.014), (.044, .030, .030), c, 2.2, .06, 10, 7)
            for s in (-1, 1):
                c58_drape(mb, [(s*.004, -.064, 0), (s*.022, -.072, -.06), (s*.026, -.066, -.13-.02*s)], (1, .2*s, 0), .022, c, .03, 2, 0)
    return mb


def p_c58_runner(R, L=3.1, w=.80):
    """La corsia di stracci intrecciati sotto la pertica: consumata al centro da chi trascina il piede."""
    mb = MB()
    band = (C58_SAGE, C58_LINEN2, C58_SAGE2, C58_LINEN2, C58_BRICK, C58_LINEN2)
    n = round(L/.055)

    def col(u, v):
        i = int(u*n)
        c = hx(band[(i//3) % 6])
        k = math.exp(-((v-.5)/.20)**2)*.35
        g = hx('#B7A684')
        s = .72+.30*abs(math.sin(u*n*math.pi))*abs(math.sin(v*8*math.pi+(i % 2)*1.57))**.5
        return tuple(lerp(p, q, k)*s for p, q in zip(c, g))
    o, mb.t = getattr(mb, 't', None), None
    with d42_cls(mb, CLOTH_):
        sheet(mb, lambda u, v: Vector(((u-.5)*L, (v-.5)*w*(1+.015*math.sin(23*u)), .004+.016*min(1, 14*min(v, 1-v))*(.7+.3*abs(math.sin(u*n*math.pi))))), n+n//2, 16, PLASTER, col, lambda u, v: (.1+.8*tri_wave(u*3), .2+.4*v))
        for s in (-1, 1):
            tube(mb, [((i/20-.5)*L, s*w/2, .010) for i in range(21)], .012, col=C58_SAGE2, n=7, reg=PLASTER, k=1)
            for i in range(18):
                y = (i+.5)/18*w-w/2
                tube(mb, [(s*L/2, y, .012), (s*(L/2+.05), y+.008*math.sin(i*2.7), .008), (s*(L/2+.085), y+.012*math.sin(i*1.9), .005)], .006, .004, (C58_LINEN2, C58_SAGE)[i % 2], 5, PLASTER, 2)
    mb.t = o
    return mb


def p_c58_linen_shelf(R, w=1.10):
    """La mensola della biancheria pulita: lenzuola piegate a libro, coperte arrotolate, i camicioni ai pioli."""
    mb = MB()
    for z in (.0, .40):
        box(mb, R, (0, -.16, z), (w, .32, .036), C58_WOOD, 0, bev=.012)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.04), -.15, .19), (.040, .28, .42), C58_POST, 2, bev=.010)
        curve_seg(mb, R, (s*(w/2-.04), -.02, -.26), (s*(w/2-.04), -.04, -.06), (s*(w/2-.04), -.27, -.02), (.042, .042), C58_POST)
    cs = (C58_LINEN, '#CFC09C', C58_LINEN2, C58_SAGE)
    for j, (x, k, b) in enumerate(((-.36, 6, 3), (-.02, 5, 1), (.33, 7, 5))):
        for i in range(k):
            soft(mb, (x+.006*math.sin(i*2+j), -.165, .020+.042*i), (.29, .25, .040), C58_SAGE if i == b else cs[(i+j) % 3], 7, .015, 16, 5, dark=.72)
    for i, (x, z, c) in enumerate(((-.40, .418, C58_BRICK), (-.22, .418, C58_LINEN2), (-.31, .565, C58_SAGE), (.10, .418, C58_SAGE2), (.28, .418, C58_LINEN), (.44, .418, C58_BRICK))):
        r = .083
        with put(mb, x, -.30, z+r, 0, -90), d42_cls(mb, CLOTH_):
            P = [(0, .002, .5)]+[q for k in range(1, 6) for q in ((r*k/6-.003, .006, .5), (r*k/6+.004, 0, 1.))]+[(r, .012, 1), (r, .27, 1), (0, .275, .8)]
            turn(mb, P, c, reg=PLASTER, n=14)
            for y in (.07, .20):
                turn(mb, [(r-.002, y-.010, .7), (r+.005, y, 1), (r-.002, y+.010, .8)], C58_ROPE, reg=PLASTER, n=14)
    return mb


def p_c58_bed_curtain(R, L=2.10, zt=2.14, out=1.02):
    """La tenda di tela che si tira davanti alla brandina in fondo quando uno deve dormire: raccolta verso l'angolo, appesa ad anelli di legno."""
    mb = MB()
    c52_branch(mb, [(-L/2, -out, zt), (0, -out, zt-.008), (L/2, -out, zt)], .018, .017, C58_WOOD, 9, 5, (1, 1), 2.)
    for x in (-L/2+.06, L/2-.06):
        c52_branch(mb, [(x, -.02, zt+.03), (x, -out*.5, zt+.035), (x, -out-.05, zt+.03)], .018, .017, C58_POST, 8, 3, (1, 1), x)
    f, W, x0 = 6, .56, L/2-.12
    P = lambda u, v, k=0.: (lambda g: Vector((x0-W*u*(1-.10*g)-.02, -out+.046*(1-.35*g)*math.sin(f*6.2832*u+.7*math.sin(3*v))+k, lerp(zt-.035, .16, v)+.010*math.sin(f*6.2832*u))))(math.exp(-((v-.52)/.13)**2))
    sh = lambda u, v: tuple(c*(.82+.20*math.sin(f*6.2832*u+.7*math.sin(3*v)+math.pi)) for c in hx(C58_SAGE if .885 < v < .925 or .945 < v < .96 else '#C4B592'))
    with d42_cls(mb, CLOTH_):
        for q in (0, 1):
            sheet(mb, lambda u, v: P(u, v, .007*q), 36, 10, PLASTER, sh, lambda u, v: (.1+.6*u, .1+.8*v), flip=q == 1)
    for i in range(f+1):
        c56_ring(mb, (x0-.02-W*(i+.0)/f, -out, zt-.008), .029, .0055, C58_PALE, 'x')
    return mb


def p_c58_side_stump(R, h=.50, r=.19):
    """Ceppo da comodino con la cima piallata."""
    mb = MB()
    turn(mb, [(r*1.25, 0, .7), (r*1.08, .05, .9), (r*.97, .18, 1), (r*.95, h*.8, 1), (r*1.02, h-.02, 1), (r*.98, h, 1.05)], '#8E5E40', reg=W_PAINT[1], n=26, wob=.06)
    turn(mb, [(r*.98, h, .8), (r*.92, h+.006, 1.02)]+[q for i in range(5, 0, -1) for q in ((r*.17*i+.006, h+.007, 1.02), (r*.17*i, h+.006, .82))]+[(0, h+.007, .95)], '#B8844E', reg=PLASTER, n=26)
    return mb


def p_c58_left_coat(R):
    """Il piolo fra la porta e la brandina vuota: la giacca e il berretto di chi ci dormiva."""
    mb = MB()
    box(mb, R, (0, -.030, 1.70), (.50, .045, .095), C58_POST, 0, bev=.014)
    for x in (-.09, .155):
        rod(mb, (x, -.04, 1.70), (x, -.15, 1.725), .013, C58_PALE, reg=W_PAINT[1])
    c = lambda v: '#66744E' if v < .90 else C58_BRICK
    with put(mb, -.09, -.105, 0):
        c54_limb(mb, [(0, 0, 1.70), (0, 0, 1.665), (0, 0, 1.58), (.004, 0, 1.36), (0, 0, 1.13), (.004, 0, 1.02)], [(.050, .030), (.105, .044), (.150, .050), (.140, .054), (.158, .062), (.170, .064)], c, 20, 4)
        tube(mb, [(-.055, -.010, 1.700), (-.030, -.048, 1.668), (0, -.054, 1.640), (.030, -.048, 1.668), (.055, -.010, 1.700)], .017, col=C58_BRICK, n=8, reg=PLASTER, k=3)
        for q in (-1, 1):
            c54_limb(mb, [(q*.125, 0, 1.625), (q*.178, 0, 1.52), (q*.190, -.004, 1.36), (q*.182, -.012, 1.20), (q*.180, -.014, 1.15)], [(.042, .036), (.050, .040), (.044, .038), (.040, .036), (.043, .038)], c, 12, 4)
            box(mb, R, (q*.080, -.060, 1.20), (.098, .014, .090), '#58663F', 0, bev=.005)
        for k in range(4):                                                                             # alamari di legno
            rod(mb, (-.022, -.062-.002*k, 1.555-.115*k), (.022, -.062-.002*k, 1.555-.115*k), .0065, C58_PALE, reg=W_PAINT[1])
    with put(mb, .155, -.120, 1.715, 0, 14, 6):
        c56_loft(mb, [(0, 0, -.030, .100, .088, .8), (0, 0, .0, .106, .094, 1.), (0, 0, .035, .100, .088, 1.05), (0, 0, .042, .088, .078, .8), (0, 0, .080, .080, .070, 1.), (0, 0, .115, .048, .042, 1.05), (0, 0, .125, .012, .011, 1.05)], C58_BRICK, 20, 2.)
        soft(mb, (0, 0, .118), (.050, .050, .044), C58_LINEN2, 2, .14, 12, 7)
    return mb


# ---------- la stanza
def cd_infirmary(R):
    """L'infermeria dei boscaioli: chi si taglia o resta sotto un ramo viene portato qui. Tre brandine, il camino tondo, i balsami di resina. La brandina accanto alla porta e' vuota e rifatta, ma gli scarponi sono ancora sotto, e il suo animale e' rimasto a meta'."""
    rm = Room('cd_infirmary')
    X, Y, h, zr = 4.30, 3.00, 2.45, 4.20
    F = port_room(rm, R, X, Y, h, [('WallFront', X, '#3E7E80', C58_POST, 'outside')],
                  [('WallFront', 1.43, 1.08, 1.15, .95, C58_POST), ('WallFront', 2*X-1.43, 1.08, 1.15, .95, C58_POST)],
                  {'*': ('tronchi', C58_LOGS)}, pane=wood_pane, paint={'tronchi': log_wall}, wood=C58_POST, dado=0, floor='x', fcol=C58_FLOOR, top='x', zr=zr, ext='#7E7C86',
                  planks=('#96693F', '#A0744A', '#8A6040'), n=3)
    # camino
    hxx, hy, a = -2.32, 2.10, 24
    yt = 1.72
    zt = h+(zr-h)*(1-yt/Y)+.06
    q = math.radians(-a)
    lx, ly = 0, yt-hy
    rm.put(p_c58_round_hearth(R, zt, (lx*math.cos(q)-ly*math.sin(q), lx*math.sin(q)+ly*math.cos(q))), hxx, hy, a, solid=False)
    for k in (0, 45, 90, 135):
        rm.col.append((Matrix.Translation((hxx, hy, 0)) @ Matrix.Rotation(math.radians(k), 4, 'Z'), [-.84, -.34, 0], [.84, .34, 1.6]))
    rm.light('omni', (hxx+.50, hy-1.22, .62), '#FF8A3A', 1.45, 6.0, True)
    on_wall(rm, F, 'WallLeft', p_logs(R, .95, 3), 5.10, out=.06)
    # bende
    on_wall(rm, F, 'WallBack', p_c58_roller_bench(R), X-.72, out=.06)
    on_wall(rm, F, 'WallBack', p_c58_bandage_airer(R), X-.74, 2.02, .04, False)
    # balsami
    on_wall(rm, F, 'WallBack', p_c58_balsam_cabinet(R), X+.86, out=.06, solid=False)
    rm.box((.10, Y-.60, 0), (1.62, Y, 2.0))
    rm.light('omni', (.86, Y-.52, 1.16), '#FF9A36', .55, 2.4)
    # brandine
    on_wall(rm, F, 'WallBack', p_c58_bed_sitting(R), X+3.12, out=.07)
    on_wall(rm, F, 'WallBack', p_c58_bed_curtain(R), X+3.12, 0, .04, False)
    rm.put(p_c58_bed_traction(R), X-1.13, -.72, 180)
    on_wall(rm, F, 'WallFront', p_c58_bed_waiting(R), X-2.42, out=.07)
    m = MB()
    prop(m, 'boots', 'c58_scarponi', lambda o, Q: boots(o, Q, 0, 0, 0, '#6E4430'), 1.78, -2.30, .004, 172)
    rm.put(m, 0, 0, solid=False)
    on_wall(rm, F, 'WallFront', p_c58_left_coat(R), X-1.10, out=.05, solid=False)
    on_wall(rm, F, 'WallFront', p_c58_sill_animals(R), 1.43, 1.075, 0, False)
    # chi veglia
    rm.put(p_c58_vigil_chair(R), 2.62, 1.18, -62)
    rm.put(p_c58_side_stump(R), 3.86, 1.62)
    m = MB()
    bowl(m, -.03, -.05, .506, .085, '#8A5A36', '#B8843E')
    clay_mug(m, R, .09, .05, .506, '#6E7E5E', 40)
    rm.put(m, 3.86, 1.62, solid=False)
    rm.put(p_c58_side_stump(R, .52, .17), 3.98, .52)
    m = MB()
    candle(m, R, -.05, .04, .526)
    prop(m, 'bell', 'c58_campanello', c58_handbell, .07, -.05, .526, 20)
    rm.put(m, 3.98, .52, solid=False)
    on_wall(rm, F, 'WallRight', p_c58_body_board(R), Y-1.12, .86, .05, False)
    on_wall(rm, F, 'WallRight', p_c58_linen_shelf(R), Y+1.62, 1.12, .05, False)
    # lato sinistro: acqua, stecche, gamba
    on_wall(rm, F, 'WallLeft', p_c58_wash_stump(R), 1.35, out=.05)
    on_wall(rm, F, 'WallLeft', p_c58_splint_bench(R), 3.05, out=.06)
    on_wall(rm, F, 'WallLeft', p_c58_splint_wall(R), 3.05, 1.42, .05, False)
    on_wall(rm, F, 'WallFront', p_c58_leg_bench(R), 2*X-1.43, out=.07)
    on_wall(rm, F, 'WallFront', p_c58_crutch_rack(R), X+1.42, out=.06)
    # primi passi
    rm.put(p_c58_runner(R), .35, -.95, 0, .003, solid=False)
    rm.put(p_c58_first_steps(R), .25, -.95, 0, 0, 'WallBack', False)
    for x, y, d, k in ((-1.07, .45, .06, .70), (1.07, .65, .06, .70), (3.22, -1.55, .02, .65)):
        c57_lantern(rm, R, x, y, h+.02, d, k)
    rm.light('omni', (-3.55, -.75, 1.75), '#FFB45E', .85, 4.2)
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.02, 1.78, .04, False)
    rm.light('omni', (3.75, .95, 1.05), '#FFB45E', .35, 2.6)
    rm.info['spawn'] = [0, .05, Y-.62]
    rm.ampia = True
    return rm


def c58_handbell(m, Q):
    """Campanello d'ottone per chiamare chi veglia."""
    turn(m, [(.034, 0, .7), (.038, .004, 1.05), (.028, .022, 1), (.023, .044, 1), (.012, .056, 1), (0, .058, 1)], '#B8883A', reg=PLASTER, n=20, sm=1)
    turn(m, [(.007, .054, .8), (.010, .070, 1), (.008, .090, 1), (.012, .104, 1.05), (0, .110, 1)], C58_POST, reg=W_PAINT[1], n=12, sm=1)


ROOMS.update(cd_infirmary=cd_infirmary)
THEME_OF.update(cd_infirmary='d42_wood')
FEW.update(cd_infirmary=12)
