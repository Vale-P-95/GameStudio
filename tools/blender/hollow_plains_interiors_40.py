# Forno del villaggio, Pianure (eseguito da hollow_plains_interiors.py): bottega, macina sotto, camera sotto la paglia.
# Una sola casa e una sola giornata: grano -> macina -> setaccio -> impasto -> lievitazione -> forno -> vendita; sopra dorme chi si alza prima dell'alba.
@contextmanager
def a40_with(**new):
    """Finche' dura il blocco sostituisce (o toglie, con None) i costruttori indicati."""
    old = {k: globals()[k] for k in new}; globals().update({k: v or (lambda *a, **q: MB()) for k, v in new.items()})
    try: yield
    finally: globals().update(old)
def a40_swap(room, **new):
    """Come a40_with, ma mentre si costruisce la stanza di partenza."""
    base = ROOMS[room]
    def f(R):
        with a40_with(**new): return base(R)
    ROOMS[room] = f
def a40_on(rm, piece, deg, inset=.02, z=0., rz=0, solid=True, g=None):
    """Posa contro il muro tondo, con le misure finali della stanza."""
    q = rm.info['size'][0]/2*SPACE[rm.name][0]-inset; a = math.radians(deg); place_at(rm, piece, q*math.cos(a), q*math.sin(a), deg-90+rz, z, g or ('Base' if z < .3 else 'WallBack' if deg <= 180 else 'WallFront'), solid)
def a40_lamp(rm, i, deg, q, z, k=1.):
    """Sposta la luce i sulla sua fiamma nuova: gradi, distanza dal centro e altezza finali."""
    a = math.radians(deg); x, y = grown_xy(rm, q*math.cos(a), q*math.sin(a)); kv = SPACE[rm.name][1]; l = rm.lights[i]; l['pos'] = [round(x, 3), z/kv if z/kv > 1.3 else z, round(-y, 3)]; l['energy'] *= k
@contextmanager
def a40_fr(mb, p, t, n):
    """Riferimento locale su una superficie: X = t, Z = n (verso chi guarda)."""
    t, n = Vector(t), Vector(n).normalized(); t = (t-n*t.dot(n)).normalized(); o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ Matrix((t, n.cross(t), n)).transposed().to_4x4()
    try: yield
    finally: mb.M = o
def a40_wheat(mb, P, N, col, s=1., pairs=8, stem='#D9C08A'):
    """Spiga a rilievo lungo i punti P con normali N: gambo e coppie di chicchi."""
    tube(mb, [Vector(p)+Vector(n).normalized()*.004 for p, n in zip(P, N)], .010*s, .007*s, stem, 6, PLASTER, 2); k = len(P)-1
    for i in range(pairs):
        t = .38+.60*i/(pairs-1); j = min(k-1, int(t*k)); q = t*k-j; p = Vector(P[j]).lerp(Vector(P[j+1]), q); n = Vector(N[j]).lerp(Vector(N[j+1]), q); d = Vector(P[j+1])-Vector(P[j])
        with a40_fr(mb, p, d, n):
            for s_ in (-1, 1):
                with put(mb, .012*s, s_*.030*s, -.006*s, s_*32): soft(mb, (.030*s, 0, 0), (.090*s, .038*s, .030*s), col, 2.1, 0, 9, 5)
    d = Vector(P[-1])-Vector(P[-2])
    with a40_fr(mb, P[-1], d, N[-1]): soft(mb, (.03*s, 0, -.006*s), (.10*s, .036*s, .03*s), col, 2.1, 0, 9, 5)
A40_CRUST = ('#CE8A40', '#C27832', '#DCA055', '#B86E2E', '#E0AC62'); A40_CUT, A40_RAW = '#F2D8A4', '#DFCB9C'
def a40_mark(mb, k, z, col=A40_CUT, s=1.):
    """Il segno di famiglia stampato in cima al pane: sole, spiga, ruota, onda."""
    f = lambda x, y: (x*s, y*s, z-.30*(x*x+y*y)*s)
    if k == 0: [tube(mb, [f(.018*math.cos(a), .018*math.sin(a)), f(.060*math.cos(a), .060*math.sin(a))], .0055, col=col, n=5, reg=PLASTER, k=1) for a in (.7854*i for i in range(8))]
    elif k == 1: tube(mb, [f(0, -.065), f(0, .065)], .005, col=col, n=5, reg=PLASTER, k=1); [tube(mb, [f(0, y), f(q*.034, y+.030)], .0055, col=col, n=5, reg=PLASTER, k=1) for y in (-.04, -.012, .016) for q in (-1, 1)]
    elif k == 2: tube(mb, [f(.055*math.cos(a), .055*math.sin(a)) for a in (.5236*i for i in range(13))], .005, col=col, n=5, reg=PLASTER, k=1); [tube(mb, [f(-.05*math.cos(a), -.05*math.sin(a)), f(.05*math.cos(a), .05*math.sin(a))], .005, col=col, n=5, reg=PLASTER, k=1) for a in (.4, 1.97)]
    else: [tube(mb, [f(x, y+.012*math.sin(x*75)) for x in (-.06, -.04, -.02, 0, .02, .04, .06)], .005, col=col, n=5, reg=PLASTER, k=1) for y in (-.028, 0, .028)]
def a40_bread(mb, R, kind, x, y, z, rz=0, s=1., raw=False, mark=None):
    """Pani del forno: tondo, lungo, treccia, ciambella, panino, spiga. raw = crudo, infarinato."""
    c = A40_RAW if raw else R.choice(A40_CRUST); cut = '#C2A468' if raw else A40_CUT
    with put(mb, x, y, z, rz, s=s):
        if kind == 'tondo':
            soft(mb, (0, 0, 0), (.27, .27, .125), c, 2.25, .03, 20, 9, dark=.5)
            if mark is None: [tube(mb, [(q*math.cos(a), q*math.sin(a), .1255-1.55*q*q) for q in (-.085, -.045, 0, .045, .085)], .0085, .0085, cut, 5, PLASTER, 1) for a in (.3, 1.87)]
            else: a40_mark(mb, mark, .125, cut, 1.15)
        elif kind == 'lungo':
            soft(mb, (0, 0, 0), (.38, .135, .095), c, 2.4, .03, 18, 8, dark=.5); [tube(mb, [(q-.022, -.036, .083), (q, 0, .0945), (q+.022, .036, .083)], .0075, col=cut, n=5, reg=PLASTER, k=1) for q in (-.11, -.037, .037, .11)]
        elif kind == 'treccia':
            for i in range(8):
                with put(mb, -.158+.045*i, (.020, -.020)[i % 2], .004, (38, -38)[i % 2]): soft(mb, (0, 0, 0), (.105, .062, .082 if 0 < i < 7 else .06), c, 2.1, .02, 10, 6, dark=.45)
        elif kind == 'ciambella': tube(mb, [(.082*math.cos(a), .082*math.sin(a), .030) for a in (.4488*i for i in range(15))], .034, col=c, n=8, reg=PLASTER, k=1, caps=False)
        elif kind == 'panino': soft(mb, (0, 0, 0), (.115, .10, .066), c, 2.2, .04, 11, 6, dark=.5); tube(mb, [(-.034, 0, .061), (0, 0, .067), (.034, 0, .061)], .005, col=cut, n=4, reg=PLASTER, k=1)
        else:
            for i in range(7):
                with put(mb, -.15+.05*i, (.022, -.022)[i % 2], 0, (32, -32)[i % 2]): soft(mb, (0, 0, 0), (.115, .055, .058), c, 2., .03, 9, 6, dark=.45)
def a40_sack(mb, R, x, y, z=0., s=1., col='#E9DEC4', tie='#B4472E', rz=0, tag=True):
    """Sacco pieno in piedi: fondo squadrato, pieghe che si raccolgono al collo, legaccio col cartellino di legno della famiglia."""
    Q = [(0, 0), (.15, 0), (.205, .025), (.228, .13), (.226, .25), (.200, .37), (.135, .465), (.066, .520), (.052, .545), (.056, .565), (.088, .620), (.094, .640), (.060, .620), (0, .590)]; n = 33; sd = R.uniform(0, 40); P = [Q[0]]+Q+[Q[-1]]; rr = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): rr += [tuple(.5*(2*b[i]+(c[i]-a[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(3*b[i]-a[i]-3*c[i]+d[i])*t**3) for i in (0, 1)) for t in (0, .5)]
    rr.append(Q[-1]); V, C_ = [], []; m = len(rr)
    for j, (r, h) in enumerate(rr):
        w = min(1, max(0, (h-.30)/.18)); e = lerp(3.4, 2., w)
        for i in range(n):
            a = 6.2832*(i % (n-1))/(n-1); c, q = math.cos(a), math.sin(a); k = (abs(c)**e+abs(q)**e)**(-1/e); pl = math.sin(a*8+sd); b = 1+.05*n3((c*1.4, q*1.4, h*5+sd), 1.3)*2+.13*w*pl; V.append((1.10*max(0, r)*k*b*c, .92*max(0, r)*k*b*q, max(0, h)+.012*w*pl)); C_.append((.62+.38*min(1, h*5))*(1-.16*w*(1-pl)))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with put(mb, x, y, z, rz, R.uniform(-3, 3), R.uniform(-3, 3), s):
        with tint(mb, col): mb.add(V, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)], [uv(PLASTER, .2+.6*tri_wave(i/16), .2+.6*j/m) for j in range(m) for i in range(n)], C_)
        [ring_rod(mb, (0, 0, .540+.013*q), .060, .0085, tie, 14, 'z', PLASTER) for q in (0, 1)]; tube(mb, [(.02, -.058, .545), (.045, -.10, .50), (.05, -.165, .42)], .006, col=tie, n=5, reg=PLASTER, k=3)
        if tag: a40_slab(mb, (.052, -.198, .385), (.050, .010, .075), '#B98A56')
    mb.cls = o
def a40_slab(mb, c, s, col, rot=None):
    """Scatoletta esatta, senza smussi ne' tremolio: tacche, solchi, pale sottili."""
    M = Matrix.Translation(c) @ (rot or Matrix()); V = [M @ Vector((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    with tint(mb, col): mb.add([V[i] for f in A40_CUBE for i in f], [(4*k, 4*k+1, 4*k+2, 4*k+3) for k in range(6)], [uv(PLASTER, .4+.02*q, .4) for q in range(24)], [1.]*24, smooth=False)
A40_CUBE = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
def a40_brick(mb, R, c, s, col, a=0, reg=None, bev=.014):
    """Mattone o concio smussato, girato di a gradi nel piano della parete; il davanti guarda -Y."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Rotation(math.pi/2, 4, 'X'); tile(mb, R, rect_poly(-s[0]/2, s[0]/2, -s[2]/2, s[2]/2), col, reg or PLASTER, s[1]/2, bev=bev, h=max(.11, s[1]), gap=.003, var=.16); mb.M = o
# ---------- bottega
def p_a40_oven(R):
    """Il forno del villaggio: basamento di pietra, cupola di terracotta con due spighe di calce, portale di mattoni profondo; dentro il fuoco e' spinto in fondo e i pani cuociono davanti."""
    mb = MB(); K = 2/2.3
    def D(a, p): r = 1.12*math.cos(p)**K*(1+.018*n3((math.cos(a)*2, math.sin(a)*2, p*2), 1.4)); return Vector((r*math.cos(a), r*math.sin(a), .88+1.38*math.sin(p)**K))
    def Dn(a, p): e = .01; return (D(a+e, p)-D(a-e, p)).cross(D(a, p+e)-D(a, max(.001, p-e))).normalized()
    rad = math.radians; pm = .47
    with put(mb, 0, -.15, 0):
        a0, a1 = rad(-90+31), rad(270-31); brick_skin(mb, R, lambda u, v: Vector((1.16*math.cos(u/1.16), 1.16*math.sin(u/1.16), v)), (a0*1.16, a1*1.16), (0, .84), .34, .21, ('#B7A07C', '#A8916E', '#C4AE8A', '#9C8768'), .035, gap=.008, reg=S_PAINT[0])
        turn(mb, [(1.10, .82, .7), (1.21, .84, .9), (1.22, .91, 1), (1.09, .935, 1)], '#B5714A', reg=PLASTER, n=44)
        with tint(mb, '#C2764E'):
            sheet(mb, lambda u, v: D(lerp(rad(-90+24), rad(270-24), u), lerp(.0, pm, v)), 40, 7, PLASTER, lambda u, v: .80+.20*v, lambda u, v: (tri_wave(u*3), v*.4)); sheet(mb, lambda u, v: D(lerp(-math.pi/2, 1.5*math.pi, u), lerp(pm, 1.565, v)), 48, 14, PLASTER, 1., lambda u, v: (tri_wave(u*3.4), .4+v*.6))
        for s_ in (-1, 1): Q = [(rad(-90+s_*lerp(40, 58, t)+s_*10*math.sin(math.pi*t)), lerp(.06, 1.02, t)) for t in (i/12 for i in range(13))]; a40_wheat(mb, [D(*q) for q in Q], [Dn(*q) for q in Q], '#F0E2C2', 1.55, 9, '#E6D3AA')
        bk = ('#A9573C', '#B5633F', '#9A4E36', '#BC6E4A'); w = .67; yf = -1.31                                            # portale
        brick_skin(mb, R, lambda u, v: Vector((-w+u, yf, v)), (0, 2*w), (0, .86), .22, .095, bk, .018, skip=lambda u, v: abs(u-w) < .25 and v < .30 or math.hypot(u-w, v-.28) < .25)
        brick_skin(mb, R, lambda u, v: Vector((w, yf+u, v)), (0, .50), (0, .86), .22, .095, bk, .018); brick_skin(mb, R, lambda u, v: Vector((-w, yf+.50-u, v)), (0, .50), (0, .86), .22, .095, bk, .018)
        with tint(mb, '#5E4438'): [quad(mb, [(x0, yf+.012, z0), (x1, yf+.012, z0), (x1, yf+.012, z1), (x0, yf+.012, z1)], PLASTER, .6) for x0, x1, z0, z1 in ((-w, -.24, 0, .86), (.24, w, 0, .86), (-.24, .24, .50, .86))]
        with tint(mb, '#4A362C'): quad(mb, [(-.26, -.85, 0), (.26, -.85, 0), (.26, -.85, .55), (-.26, -.85, .55)], PLASTER, .35); [quad(mb, p if x < 0 else p[::-1], PLASTER, .5) for x in (-.255, .255) for p in ([(x, yf, 0), (x, -.85, 0), (x, -.85, .55), (x, yf, .55)],)]
        for i in range(7): a = 180*(i+.5)/7; a40_brick(mb, R, (.30*math.cos(rad(a)), yf+.03, .27+.30*math.sin(rad(a))), (.125, .14, .12), '#C98F62', 90-a)
        with put(mb, 0, -1.12, .0), tint(mb, '#A39A90'): ash(mb, .46, .42)
        [tile(mb, R, rect_poly(-.73+.49*i, -.24+.49*i, -1.50, -.98), c, S_PAINT[0], .940, bev=.020, h=.12, gap=.003) for i, c in enumerate(('#B9A27E', '#C4AE8A', '#AE9876'))]                                          # soglia di pietra
        with tint(mb, '#7A4C38'): quad(mb, [(-.80, -1.02, .942), (.80, -1.02, .942), (.80, -.10, .942), (-.80, -.10, .942)], PLASTER, .8)
        A = [(1., -.15)]+[(math.cos(math.pi*i/14), math.sin(math.pi*i/14)) for i in range(15)]+[(-1., -.15)]
        def T(u, v): q = u*16; j = min(15, int(q)); x, z = (lerp(A[j][i], A[j+1][i], q-j) for i in (0, 1)); k = lerp(.42, .74, min(1, v*1.8)); return Vector((x*k, lerp(-1.33, -.24, v), 1.09+z*(.42+.06*v)))
        with tint(mb, '#8A5844'): sheet(mb, T, 16, 8, PLASTER, lambda u, v: lerp(.95, .35, min(1, v*1.5)), lambda u, v: (tri_wave(u*2), v))
        with tint(mb, '#3A2620'): quad(mb, [(-.80, -.25, .90), (.80, -.25, .90), (.80, -.25, 1.62), (-.80, -.25, 1.62)], PLASTER, .5)
        for i in range(11):
            a = 180*(i+.5)/11; key = i == 5; q = .565 if key else .55; a40_brick(mb, R, (q*math.cos(rad(a)), -1.09-(.02 if key else 0), 1.09+q*math.sin(rad(a))), (.170 if key else .162, .54, .30 if key else .26), '#D9C4A0' if key else ('#C98F62', '#B5633F')[i % 2], 90-a, S_PAINT[0] if key else None, .018)
        [a40_brick(mb, R, (s_*.55, -1.09, 1.015), (.26, .54, .155), '#B5633F') for s_ in (-1, 1)]
        with put(mb, -.16, -.50, .95): embers(mb, R, .95, .42, 40, .075, .9); [log(mb, R, (-.30+.1*q, -.08+.08*q, .05), (.26, .10-.09*q, .09+.03*q), .045, wob=.15, seg=1) for q in (-1, 0, 1)]
        with put(mb, -.10, -.46, .97): flame(mb, R, .34, .50, 5)
        for k, x, y, rz in (('tondo', .27, -.92, 20), ('tondo', -.02, -1.02, 70), ('tondo', -.28, -.88, 0), ('lungo', .38, -.66, 80)): a40_bread(mb, R, k, x, y, .945, rz, .92, mark=None if k == 'lungo' else int(x*9) % 4)
        prop(mb, 'loaf', 'a40_sfornato', lambda m, Q: a40_bread(m, Q, 'tondo', 0, 0, 0, 0, 1., mark=0), .54, -1.36, .938, 25)
        with put(mb, -.83, -1.17, 0, 24, -12):                                                                            # il portello di legno e ferro, tolto e appoggiato
            P = [(-.36, 0), (.36, 0)]+[(.36*math.cos(math.pi*i/12), .16+.36*math.sin(math.pi*i/12)) for i in range(13)]; cut_shape(mb, P, -.02, .035, '#8A5F3C'); [box(mb, R, (0, -.028, z), (.66, .012, .045), IRONC, bev=.004) for z in (.10, .32)]; [soft(mb, (x, -.036, z-.012), (.024, .014, .024), '#6A6866', 2, 0, 7, 4) for x in (-.26, 0, .26) for z in (.10, .32)]; tube(mb, [(-.12, -.03, .21), (-.10, -.085, .21), (.10, -.085, .21), (.12, -.03, .21)], .014, col=IRONC, n=7, reg=PLASTER)
    return mb
def p_a40_hood(R, top=4.75):
    """Cappa di calce sopra la bocca e canna di mattoni fino alla paglia: il fumo esce davanti e sale da qui. Stessa origine del forno."""
    mb = MB(); z0, z1 = 1.80, 2.62
    def H(u, v): a = 2*math.pi*u; k = (1-v)**1.7; hx_, hy = lerp(.27, .66, k), lerp(.27, .46, k); yc = lerp(-1.05, -1.02, k); c, s_ = math.cos(a), math.sin(a); e = 5.; q = (abs(c)**e+abs(s_)**e)**(-1/e); return Vector((hx_*q*c, yc+hy*q*s_, lerp(z0, z1, v)))
    with put(mb, 0, -.15, 0):
        with tint(mb, '#EAD9B5'): sheet(mb, H, 48, 12, PLASTER, lambda u, v: lerp(.62 if .55 < u < .95 else .85, 1, min(1, v*3.2)), lambda u, v: (tri_wave(u*3), v*.7))
        with tint(mb, '#3E302A'): sheet(mb, lambda u, v: (lambda p: Vector((p.x*.95, (p.y+1.03)*.95-1.03, p.z)))(H(u, v)), 24, 6, PLASTER, .5, lambda u, v: (tri_wave(u*2), v*.5), flip=True)
        for (x, y), (lx, ly) in (((0, -1.49), (1.46, .10)), ((-.67, -1.10), (.10, .74)), ((.67, -1.10), (.10, .74))): box(mb, R, (x, y, z0+.04), (lx, ly, .13), OAK, 0 if lx > ly else 1, bev=.02)
        [seg(mb, R, (s_*.67, -1.43, z0), (s_*.67, -.96, 1.42), (.075, .08), OAK, .012) for s_ in (-1, 1)]
        b = .235; yc = -1.05; bk = ('#A9573C', '#B5633F', '#9A4E36', '#BC6E4A')
        for (x0, y0), (dx, dy) in (((-b, yc-b), (1, 0)), ((b, yc-b), (0, 1)), ((b, yc+b), (-1, 0)), ((-b, yc+b), (0, -1))): brick_skin(mb, R, lambda u, v: Vector((x0+dx*u, y0+dy*u, v)), (0, 2*b), (z1-.02, top), .235, .105, bk, .016)
        [box(mb, R, (0, yc, z), (2*b+.10, 2*b+.10, .07), '#C98F62', bev=.014) for z in (z1+.02, z1+.30)]
    return mb
def p_a40_apron(R):
    """Ventaglio di mattoni anneriti davanti alla bocca: qui cadono braci e cenere, il cotto chiaro si rovinerebbe."""
    mb = MB(); bk = ('#7E4A3A', '#6E4438', '#8A5040', '#74463A')
    with put(mb, 0, -.15, 0):
        for j, (r0, r1) in enumerate(((1.20, 1.42), (1.42, 1.64), (1.64, 1.86), (1.86, 2.02))):
            n = round(2*r1*1.12/(.15 if j < 3 else .24))
            for i in range(n): a = [math.radians(-90)+1.12*(2*(i+q)/n-1) for q in (0, 1)]; tile(mb, R, [(r0*math.cos(a[0]), r0*math.sin(a[0])), (r1*math.cos(a[0]), r1*math.sin(a[0])), (r1*math.cos(a[1]), r1*math.sin(a[1])), (r0*math.cos(a[1]), r0*math.sin(a[1]))], R.choice(bk) if j < 3 else '#C9B592', PLASTER, .020, bev=.010, h=.03, gap=.003, var=.14)
        [soft(mb, (R.gauss(0, .22), -1.62+R.gauss(0, .08), .018), (q, q*.8, q*.6), R.choice(('#3A302C', '#5A504A')), 2, .2, 6, 4) for q in (R.uniform(.012, .035) for _ in range(16))]
    return mb
def p_a40_rack(R, w=1.46, d=.46):
    """Scaffale alto dei pani finiti, un tipo per ripiano: ceste di panini, tondi col segno di famiglia, filoni, trecce sul telo; in cima le ciambelle infilate alla pertica. Dove manca il pane e' gia' stato venduto."""
    mb = MB(); H = 2.02; c = '#8A5F3C'
    for sx in (-1, 1):
        [box(mb, R, (sx*w/2, sy*(d/2-.03), H/2 if sy < 0 else .92), (.065, .065, H if sy < 0 else 1.84), c, 2, bev=.014) for sy in (-1, 1)]; [box(mb, R, (sx*w/2, 0, z), (.045, d-.06, .06), c, 1, bev=.01) for z in (.20, .62, 1.00, 1.38, 1.72)]
    for z in (.245, .665, 1.045, 1.425, 1.765): [box(mb, R, (0, -d/2+d*(i+.5)/5, z), (w+.06, d/5-.018, .026), ('#B98A56', '#A87848')[i % 2], bev=.007) for i in range(5)]
    for x in (-.36, .36):                                                                                                  # ceste basse di panini
        turn(mb, [(0, 0, .5), (.24, 0, .7), (.29, .05, .95), (.31, .13, 1.05), (.29, .13, .85), (.26, .05, .6), (0, .04, .6)], '#E0B878', (x, 0, .258), THATCH, 24, sm=1, rep=3)
        for i in range(11 if x < 0 else 8): a = i*2.4; q = .075*math.sqrt(i); a40_bread(mb, R, 'panino', x+q*math.cos(a), q*math.sin(a)*.86, .300+(.050 if i < 5 else .02), R.uniform(0, 180), 1.05)
    for i in range(5): x = -.57+.285*i; a40_bread(mb, R, 'tondo', x, .055, .680, R.uniform(0, 90), .98, mark=i % 4); i not in (1, 4) and a40_bread(mb, R, 'tondo', x+.05, -.115, .680+(.055 if i == 0 else .0), R.uniform(0, 90), .82, mark=(i+1) % 4) if i < 4 else None
    [a40_bread(mb, R, 'lungo', -.62+.155*i, .0+R.uniform(-.015, .015), 1.060, 90+R.uniform(-4, 4), 1.02) for i in range(9) if i not in (5, 6)]; [a40_bread(mb, R, 'lungo', -.545+.155*i, .02, 1.140, 90+R.uniform(-5, 5), .96) for i in range(3)]
    for i in (0, 1): prop(mb, 'loaf', 'a40_filone', lambda m, Q: a40_bread(m, Q, 'lungo', 0, 0, 0), .165+.16*i, -.02, 1.060, 90-5*i)
    with put(mb, -.22, -d/2-.012, 1.443): towel(mb, .72, .17, '#EFE4CC', over=.42)
    [a40_bread(mb, R, 'treccia', x, y, 1.462, a, 1.0) for x, y, a in ((-.43, -.05, 88), (-.25, .00, 92), (-.07, -.03, 86), (.10, .01, 95))]; [a40_bread(mb, R, 'spiga', .46, y, 1.440, a, .95) for y, a in ((-.10, 4), (.06, -5))]
    [a40_bread(mb, R, 'tondo', x, .03, 1.780, a, .92, mark=k) for x, a, k in ((-.56, 0, 2), (-.30, 40, 0), (.55, 80, 3))]
    rod(mb, (-w/2-.10, -d/2+.03, H-.035), (w/2+.10, -d/2+.03, H-.035), .016, '#B98A56', n=9, reg=W_PAINT[1])
    for i in range(9):
        if i in (5, 6): continue
        with put(mb, -.60+.15*i, -d/2+.03, H-.10, 0, 0, 90): a40_bread(mb, R, 'ciambella', 0, 0, -.030, 0, .92)
    return mb
def p_a40_table(R):
    """Il banco: da destra la fontana di farina, la massa tagliata col raschietto, le porzioni in fila, i tondi gia' segnati sulla pala corta, rivolta al forno."""
    mb = p_table(R, 2.0, .98, .86, '#9A6A40', low=True, top=.10); z = .862
    dust(mb, R, .50, .02, z, 1.0, .75, '#F6EDD8', '#9A6A40', 210); dust(mb, R, -.60, -.02, z, .75, .7, '#F6EDD8', '#9A6A40', 90)
    F_ = lambda q: .115*math.exp(-((q-.62)/.24)**2)+.012*(q < .5)                                                         # vulcano di farina con l'acqua nel mezzo
    with tint(mb, '#CBBFA4'): sheet(mb, lambda u, v: (lambda a, q: Vector((.64+.235*q*math.cos(a)*(1+.05*math.sin(3*a)), .16+.215*q*math.sin(a)*(1+.05*math.sin(2*a+1)), z+.002+F_(q)*(1+.12*n3((q*3*math.cos(a), q*3*math.sin(a), 1), 1.5)))))(6.2832*u, v), 34, 12, PLASTER, lambda u, v: .74+.26*min(1, abs(v-.30)*3.2), lambda u, v: (.2+.3*tri_wave(u*2), .2+.4*v), flip=True)
    turn(mb, [(.075, .030, .9), (0, .031, 1.05)], '#B9CDC6', (.64, .16, z), PLASTER, 16)
    prop(mb, 'jug', 'a40_acqua', lambda m, Q: jug(m, Q, 0, 0, 0, '#5E7E86', .24), .87, -.22, z, 200); prop(mb, 'bowl', 'a40_sale', lambda m, Q: bowl(m, 0, 0, 0, .085, '#B9673F', '#FBF7EC'), .50, -.30, z)
    soft(mb, (.10, .16, z), (.50, .36, .155), '#CBB584', 2.5, .06, 26, 12, dark=.6); a40_slab(mb, (-.115, .16, z+.10), (.006, .24, .17), '#8FA5B2', Matrix.Rotation(-.16, 4, 'Y')); rod(mb, (-.130, .05, z+.19), (-.130, .27, z+.19), .019, '#8A5A34', n=10, reg=W_PAINT[1])   # raschietto piantato nel taglio
    soft(mb, (-.235, .20, z), (.17, .20, .105), '#CBB584', 2.5, .06, 16, 9, dark=.6)
    [soft(mb, (.28-.155*i, -.27+.012*(i % 2), z), (.128, .122, .085), '#E2CF9E', 2.2, .04, 14, 8, dark=.6) for i in range(4)]
    with put(mb, -.66, .05, z):                                                                                            # pala corta
        box(mb, R, (0, 0, .010), (.50, .52, .018), '#CDA068', 1, bev=.007); box(mb, R, (0, .29, .012), (.16, .10, .022), '#CDA068', 1, bev=.007); rod(mb, (0, .30, .014), (0, .60, .034), .018, '#8A5F3C', n=10, reg=W_PAINT[1])
        a40_bread(mb, R, 'tondo', -.115, .10, .020, 10, .86, True, 0); a40_bread(mb, R, 'tondo', .115, .13, .020, 50, .86, True, 0); a40_bread(mb, R, 'tondo', -.10, -.13, .020, 0, .86, True, 0); soft(mb, (.13, -.11, .020), (.235, .235, .105), A40_RAW, 2.25, .03, 18, 9)
    prop(mb, 'keepsake', 'a40_timbro', a40_stamp, -.34, -.12, z, 70)
    with put(mb, .02, -.49, z): towel(mb, .36, .36, STRAWC, over=.16)
    merge(mb, pot(R, 1.0), -.66, 0, .22); turn(mb, [(0, 0, .5), (.16, 0, .7), (.24, .10, 1), (.25, .16, 1.05), (.235, .16, .85), (.15, .04, .6), (0, .03, .6)], '#B9764E', (-.18, .02, .225), PLASTER, 26, sm=1); soft(mb, (-.18, .02, .33), (.40, .40, .11), '#EFE4CC', 2.6, .05, 18, 7)      # massa di domani sotto il panno
    for i in range(3): turn(mb, [(0, 0, .5), (.19, 0, .7), (.215, .045, 1), (.205, .045, .8), (.18, .008, .6), (0, .008, .7)], '#6A6866', (.42, 0, .222+.022*i), PLASTER, 22)
    box(mb, R, (.76, .02, .26), (.10, .52, .05), '#CDA068', 1, bev=.01); return mb
def a40_stamp(m, Q):
    """Timbro da pane della famiglia: pomolo consumato e sole intagliato sotto, posato su un fianco."""
    with put(m, 0, 0, .046, 0, 78): turn(m, [(0, -.004, .8), (.040, -.004, .85), (.046, .004, 1), (.046, .022, 1), (.030, .034, .85), (.016, .050, .9), (.014, .075, 1), (.024, .092, 1), (.026, .108, 1.05), (.016, .122, 1), (0, .125, 1)], '#A87444', reg=W_PAINT[1], n=26, sm=1); ring_rod(m, (0, 0, -.006), .036, .004, '#6E4628', 22, 'z', PLASTER); [rod(m, (.010*math.cos(a), .010*math.sin(a), -.006), (.030*math.cos(a), .030*math.sin(a), -.006), .0036, '#6E4628', n=5) for a in (.7854*i for i in range(8))]; tube(m, [(.0, .016, .060), (.0, .040, .066), (.012, .062, .050), (.02, .075, .020)], .0035, col='#B4472E', n=5, reg=PLASTER, k=3)
def p_a40_proof(R, w=1.24, d=.46):
    """Banco della lievitazione sotto la finestra: i filoni crudi riposano fra le pieghe del telo, meta' scoperti; sotto, i tondi nei cestini di paglia."""
    mb = p_table(R, w, d, .80, '#9A6A40', low=True, top=.06); z = .803; n = 6; L = w-.08
    def F_(u, v): p = u*n; q = abs(p-round(p)); return Vector((L*(u-.5), (v-.5)*(d-.02)-.01+.010*math.sin(p*3), z+.082*(math.cos(min(1, q/.19)*math.pi)*.5+.5)*(1-.14*math.sin(v*3.1+round(p)*1.7))+.004))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#EFE4CC'): sheet(mb, F_, n*18, 6, PLASTER, lambda u, v: .74+.26*min(1, abs(u*n-round(u*n))/.12+(.6 if abs(u*n-round(u*n)) < .03 else 0)), lambda u, v: (tri_wave(u*3), .2+.4*v)); [sheet(mb, lambda u, v: Vector((L*(u-.5), -d/2-.006-.012*math.sin(u*31)**2, z+.004-.20*v-.012*math.sin(u*9))), 40, 4, PLASTER, lambda u, v: .84+.16*math.sin(u*31)**2, lambda u, v: (tri_wave(u*3), .2+.3*v), flip=fl) for fl in (True, False)]
    mb.cls = o
    for i in range(n): x = L*((i+.5)/n-.5); i != 4 and [soft(mb, (x, 0, z+.006), (.142, .36, .088), A40_RAW, 2.4, .04, 14, 9, dark=.6), tube(mb, [(x-.018, -.10, z+.082), (x+.018, .10, z+.082)], .005, col='#C2A468', n=5, reg=PLASTER, k=1)]
    prop(mb, 'rag', 'a40_telo', lambda m, Q: folded(m, Q, 0, 0, 0, .15, .24, 2, ('#EFE4CC', '#E2D2AE')), L*(4.5/n-.5), .02, z+.006, 88)
    for i in range(4):
        x = -.42+.28*i; turn(mb, [(0, 0, .5), (.085, 0, .7), (.125, .07, 1), (.132, .105, 1.05), (.118, .10, .8), (.08, .035, .6), (0, .035, .6)], '#D0A35C', (x, .0, .222), THATCH, 20, sm=1, rep=3); i != 2 and soft(mb, (x, 0, .262), (.215, .215, .115), A40_RAW, 2.2, .03, 14, 8, dark=.6)
    return mb
def p_a40_tally(R):
    """Le taglie del pane: per ogni famiglia un bastoncino spaccato in due, meta' resta qui e meta' a casa; a ogni pane si intaccano insieme."""
    mb = MB(); box(mb, R, (0, -.018, 0), (.62, .032, .10), '#7E5030', bev=.010); box(mb, R, (0, -.018, -.50), (.62, .032, .06), '#7E5030', bev=.010); [box(mb, R, (s_*.28, -.014, -.25), (.05, .026, .52), '#7E5030', 2, bev=.008) for s_ in (-1, 1)]; box(mb, R, (0, -.075, -.515), (.62, .13, .022), '#8E5C38', bev=.006)
    cs = ('#B4472E', '#D9A23A', '#5E7896', '#6E8450', '#EFE4CC', '#8A4A6E', '#C9693A')
    for i in range(7):
        x = -.23+.077*i; rod(mb, (x, -.03, .0), (x, -.085, .012), .006, IRONC, n=6)
        for j, s_ in enumerate((-1, 1) if i != 4 else (1,)):
            a = s_*R.uniform(.03, .08); L = R.uniform(.24, .30)
            with put(mb, x, -.062-.012*j, -.005, 0, 0, math.degrees(a)): box(mb, R, (s_*.008, 0, -L/2-.02), (.020, .010, L), R.choice(('#CDA068', '#B98A56', '#D9B684')), 2, bev=.003); [a40_slab(mb, (s_*.0175, -.002, -.075-.020*q), (.007, .012, .006), '#4A2C1C') for q in range(R.randint(4, 9))]
        ring_rod(mb, (x, -.066, -.010), .013, .0045, cs[i], 9, 'x', PLASTER); tube(mb, [(x, -.075, -.02), (x+.006, -.088, -.07), (x-.004, -.090, -.11)], .004, col=cs[i], n=5, reg=PLASTER, k=2)
    prop(mb, 'chart', 'a40_taglia', a40_tally_pair, .03, -.075, -.503, 8); return mb
def a40_tally_pair(m, Q):
    for s_ in (-1, 1):
        with put(m, 0, s_*.016, 0, s_*4): box(m, Q, (0, 0, .008), (.29, .024, .015), ('#D9B684', '#CDA068')[s_ > 0], 0, bev=.004); [a40_slab(m, (-.10+.021*q, -s_*.010, .0135), (.006, .010, .007), '#4A2C1C') for q in range(8)]; rod(m, (.128, 0, .010), (.128, 0, .0165), .005, '#3A2A20', n=8)
    [a40_slab(m, (.070+.008*q, 0, .0085), (.0055, .062, .019), '#B4472E') for q in (0, 1)]
def p_a40_counter(R):
    """Sul banco di vendita il cestino dei panini e la ciotola delle monete; sotto, due gerle coperte pronte per il giro. Stessa origine della finestra."""
    mb = MB(); z = .990; turn(mb, [(0, 0, .5), (.07, 0, .7), (.10, .022, 1), (.095, .024, .85), (.065, .008, .6), (0, .008, .7)], '#8A5F3C', (-.68, -.36, z), W_PAINT[1], 22); feast(mb, R, z+.009, (('coins', -.68, -.36),))
    turn(mb, [(0, 0, .5), (.12, 0, .7), (.155, .05, 1), (.165, .09, 1.05), (.15, .09, .85), (.12, .03, .6), (0, .03, .6)], '#E0B878', (.62, -.28, z), THATCH, 22, sm=1, rep=3); [a40_bread(mb, R, 'panino', .62+.062*math.sqrt(i)*math.cos(i*2.4), -.28+.062*math.sqrt(i)*math.sin(i*2.4), z+.045+(.035 if i < 3 else 0), i*50, .95) for i in range(8)]
    for x, c in ((-.36, '#EFE4CC'), (.30, '#D9A23A')):
        with put(mb, x, -.31, 0, 20*x): turn(mb, [(0, 0, .5), (.17, 0, .7), (.20, .10, .9), (.235, .34, 1), (.245, .37, 1.08), (.225, .37, .8), (.19, .10, .5), (0, .08, .5)], '#D8AA68', reg=THATCH, n=26, sm=1, rep=3); [ring_rod(mb, (0, 0, q), r, .010, '#8A5A34', 26, 'z', THATCH) for q, r in ((.14, .212), (.36, .245))]; [a40_bread(mb, R, 'tondo', .085*math.cos(a), .085*math.sin(a), .335, a*50, .72) for a in (.4, 2.5, 4.6)]; soft(mb, (.0, .03, .355), (.44, .40, .125), c, 3., .08, 22, 7); [tube(mb, [(s_*.20, .07, .30), (s_*.21, .16, .26), (s_*.17, .19, .12)], .012, col='#6E4630', n=6, reg=PLASTER) for s_ in (-1, 1)]
    return mb
def p_a40_ring_poles(R, L=1.7, up=1.75):
    """Due pertiche appese ai puntoni con le ciambelle secche del viaggio e mazzi d'alloro: si calano con la fune."""
    mb = MB()
    for y, dz in ((-.17, 0), (.17, .16)):
        rod(mb, (-L/2, y, dz), (L/2, y, dz), .019, '#B98A56', n=9, reg=W_PAINT[1])
        for i in range(12):
            if (i*5+int(y*10)) % 7 == 0: continue
            with put(mb, -L/2+.16+.125*i, y, dz-.062, R.uniform(-8, 8), R.uniform(-6, 6), 90): a40_bread(mb, R, 'ciambella', 0, 0, -.030, 0, R.uniform(.86, .98))
    for sx in (-1, 1): p = (sx*L*.46, 0, .55); [rod(mb, (sx*L*.46, y, dz), p, .007, ROPE, n=5) for y, dz in ((-.17, 0), (.17, .16))]; rod(mb, p, (sx*L*.34, 0, up+.10), .008, ROPE, n=6); soft(mb, (p[0], 0, .53), (.035, .035, .045), ROPE, 2, 0, 8, 5)
    for x, y, z_ in ((-L*.47, -.17, 0), (L*.47, .17, .16)):
        for i in range(16): a = R.uniform(0, 6.28); p = Vector((x+R.uniform(-.02, .02), y, z_-.03-.012*i)); leaf_to(mb, R, p, p+Vector((.07*math.cos(a), .07*math.sin(a), -.055)), ('#6E8450', '#5E7640', '#7E9458'))
        tube(mb, [(x, y, z_+.02), (x, y, z_-.22)], .005, col='#6E5A34', n=5, reg=PLASTER, k=1)
    return mb
def a40_madre(m, Q):
    """La pasta madre di casa: coccio crepato e ricucito col filo di rame, la pasta gonfia che solleva il panno."""
    jar(m, 0, 0, 0, '#B9764E', .22, .105, .80); soft(m, (0, 0, .200), (.180, .180, .075), '#F0E3C0', 2.2, .06, 18, 8); f = lambda u, v: (lambda a, q: Vector((q*math.cos(a)*(1+.10*math.sin(4*a)), q*math.sin(a)*(1+.10*math.sin(4*a)), .280-(.9*q*q if q < .10 else .009+1.05*(q-.10)*(1+.35*math.sin(6*a))))))(6.2832*u, .175*v)
    with tint(m, '#EFE4CC'): both_sheet(m, f, 30, 7, .002)
    [rod(m, (.104*math.cos(a), .104*math.sin(a), .07+.022*i), (.108*math.cos(a+.16), .108*math.sin(a+.16), .078+.022*i), .0028, COPPER, n=5) for i in range(4) for a in (-1.62+.05*(i % 2),)]
def p_a40_seed_shelf(R, w=1.15):
    """Mensola dei semi e del sale accanto alla madia; al centro la pasta madre, l'unica cosa che non si presta mai."""
    mb = MB(); box(mb, R, (0, -.12, 0), (w, .24, .045), HONEY, bev=.012); [curve_seg(mb, R, (s_*w*.36, -.02, -.24), (s_*w*.36, -.05, -.06), (s_*w*.36, -.21, -.04), (.045, .045), HONEY, 5) for s_ in (-1, 1)]
    for x, c, f, h in ((-.46, '#5E7E86', '#E8D6A0', .15), (-.31, '#E6D6B4', '#3E3A44', .13), (.31, '#B9673F', '#FBF7EC', .15), (.45, '#7E8A5A', '#C98A3A', .13)): jar(mb, x, -.12, .023, c, h, .066, .84); soft(mb, (x, -.12, .023+h*.80), (.096, .096, h*.22), f, 2.4, .05, 12, 5)
    prop(mb, 'keepsake', 'a40_madre', a40_madre, .0, -.125, .023); return mb
def p_a40_water(R):
    """Tino dell'acqua per l'impasto, col mestolo agganciato al bordo e il secchio accanto."""
    mb = p_barrel(R, .30, .74, '#5E7C8C'); tube(mb, [(.10, -.10, .72), (.20, -.20, .84), (.27, -.27, .80), (.29, -.29, .72)], .012, col='#8A5F3C', n=7, reg=W_PAINT[1]); soft(mb, (.06, -.06, .66), (.12, .12, .07), '#8A5F3C', 2.3, 0, 12, 6); return mb
def p_a40_broom(R):
    """Lo scopino del forno: pertica lunga con gli stracci bagnati che puliscono il piano dopo le braci; accanto il tirabrace."""
    mb = MB()
    with put(mb, -.10, 0, 0, 0, -8): rod(mb, (0, 0, .02), (0, 0, 1.85), .017, '#A87848', n=9, reg=W_PAINT[1]); [tube(mb, [(0, 0, 1.80), (.05*math.cos(a), .05*math.sin(a), 1.88), (.10*math.cos(a), .10*math.sin(a), 1.80), (.105*math.cos(a), .105*math.sin(a), 1.62+.05*(i % 3))], .020, .013, ('#C9B592', '#A8937A', '#B98A66')[i % 3], 6, PLASTER, 3) for i, a in enumerate(.698*k for k in range(9))]; ring_rod(mb, (0, 0, 1.80), .030, .009, ROPE, 12, 'z', PLASTER)
    with put(mb, .12, 0, 0, 0, -7): rod(mb, (0, 0, .02), (0, 0, 1.72), .014, '#6A6866', n=8); box(mb, R, (0, 0, 1.75), (.26, .020, .10), IRONC, bev=.006)
    return mb
def p_a40_aprons(R):
    """Accanto alla porta: due grembiuli infarinati e le cuffie di tela, da mettersi entrando."""
    mb = MB(); box(mb, R, (0, -.02, 0), (.72, .045, .11), HONEY, bev=.012); [(tube(mb, [(x, -.03, 0), (x, -.10, .01), (x, -.14, .05)], .013, .010, OAK, 8), soft(mb, (x, -.142, .04), (.032, .032, .026), OAK, 2, 0, 9, 6, W_PAINT[1])) for x in (-.27, -.09, .09, .27)]
    for x, w, h, c, b in ((-.22, .36, .92, '#EFE4CC', '#C9B592'), (.10, .33, .80, '#D9A23A', '#B4472E')):
        with put(mb, x, -.085, -.06): garment(mb, w, h, c, x*9, b)
    turn(mb, [(.095, -.10, .7), (.10, -.085, .95), (.098, -.05, .9), (.115, -.02, 1), (.09, .03, 1), (0, .045, 1.05)], '#F2EAD8', (.29, -.14, -.02), PLASTER, 20, sm=1, wob=.10); return mb
THEMES['a40_forno'] = ('flour crumbs flour'.split(), 'flour crumbs flour'.split()); THEMES['a40_macina'] = ('flour crumbs'.split(), 'flour straw flour'.split()); THEMES['a40_camera'] = ('rag folded'.split(), 'straw'.split()); THEME_OF.update(bakery='a40_forno', bakery_cellar='a40_macina', bakery_loft='a40_camera')
def p_a40_landing(R, W=1.34, D=1.08):
    """Il passo verso la camera di sopra: pianerottolo di assi su due saette, botola aperta con lo sportello che pende, vano buio che sale nella paglia. Origine al muro, z = 0 sul tavolato."""
    mb = MB(); w = '#7E5638'; pl = ('#A87848', '#94663F', '#B08252'); x1, y0, y1 = .36, -.86, -.16; top = lambda y: .46-.62*y
    for s_ in (-1, 1): box(mb, R, (s_*(W/2-.06), -D/2+.04, -.085), (.10, D+.06, .13), w, 1, bev=.014); seg(mb, R, (s_*(W/2-.06), .02, -.66), (s_*(W/2-.06), -.74, -.13), (.085, .085), w, .012); box(mb, R, (s_*(x1+.035), (y0+y1)/2, -.05), (.07, y1-y0+.14, .11), '#6E4630', 1, bev=.010)
    box(mb, R, (0, -D+.03, -.085), (W+.08, .10, .15), w, 0, bev=.016); [box(mb, R, (0, y, -.05), (2*x1+.02, .07, .11), '#6E4630', 0, bev=.010) for y in (y0-.035, y1+.035)]
    [box(mb, R, (0, y, 0), (W, d-.006, .035), pl[i % 3], 0, bev=.006) for i, (y, d) in enumerate((((-D+y0)/2, D+y0), ((y1+.05)/2, .05-y1)))]; [box(mb, R, (s_*(x1+W/2)/2, y0+(y1-y0)*(i+.5)/4, 0), (W/2-x1, (y1-y0)/4-.006, .035), pl[(i+s_) % 3], 0, bev=.006) for s_ in (-1, 1) for i in range(4)]
    a, b, X = y0-.03, y1+.03, x1+.03                                                                                     # il cassero: assi in piedi fuori, buio dentro, tagliato sulla falda
    for s_ in (-1, 1): [box(mb, R, (s_*(X+.015), lerp(a, b, (i+.5)/4), top(lerp(a, b, (i+.5)/4))/2), (.028, (b-a)/4-.006, top(lerp(a, b, (i+.5)/4))), pl[(i+1) % 3], 2, bev=.006) for i in range(4)]
    [box(mb, R, (lerp(-X, X, (i+.5)/4), a-.015, top(a)/2), (2*X/4-.006, .028, top(a)), pl[i % 3], 2, bev=.006) for i in range(4)]
    with tint(mb, '#3A2A20'):
        for P in ([(-X, a, 0), (-X, b, 0), (-X, b, top(b)), (-X, a, top(a))], [(X, b, 0), (X, a, 0), (X, a, top(a)), (X, b, top(b))], [(X, a, 0), (-X, a, 0), (-X, a, top(a)), (X, a, top(a))], [(-X, b, 0), (X, b, 0), (X, b, top(b)), (-X, b, top(b))], [(-X, a, top(a)-.02), (-X, b, top(b)-.02), (X, b, top(b)-.02), (X, a, top(a)-.02)]): quad(mb, P, PLASTER, .35); quad(mb, P[::-1], PLASTER, .35)
    with put(mb, -x1-.02, (y0+y1)/2, -.10, 0, 0, 6):                                                                       # sportello spalancato in giu', con le bandelle e la maniglia
        [box(mb, R, (0, -.33+.165*(i+.5), -.34), (.034, .158, .66), pl[i % 3], 2, bev=.007) for i in range(4)]; [box(mb, R, (.028, 0, z), (.024, .60, .08), '#6E4630', 1, bev=.007) for z in (-.14, -.54)]; [box(mb, R, (.018, y, .00), (.012, .06, .16), IRONC, 2, bev=.003) for y in (-.22, .22)]; tube(mb, [(.03, -.08, -.60), (.075, -.05, -.60), (.075, .05, -.60), (.03, .08, -.60)], .010, col=IRONC, n=6, reg=PLASTER)
    return mb
a40_swap('bakery', p_bread_oven=p_a40_oven, p_bread_rack=p_a40_rack, p_kneading_table=None, p_dough_trough=None, p_basket=None, p_bench=None, sack=None, p_ladder=None, plant=None)
@enrich('bakery')
def _(rm, R, F):
    X, Y = (3.75-.98)*math.cos(math.radians(83)), (3.75-.98)*math.sin(math.radians(83)); place_at(rm, p_a40_hood(R), X, Y, -7, 0, 'Base', False); place_at(rm, p_a40_apron(R), X, Y, -7, 0, 'Base', False)
    place_at(rm, p_a40_table(R), .06, -.70, 12, solid=.87); a40_on(rm, p_dough_trough(R), 17, .38); a40_on(rm, p_a40_proof(R), 40, .34, solid=.9); a40_on(rm, p_a40_broom(R), 63.5, .30, solid=False); a40_on(rm, p_a40_tally(R), 190.5, .03, 1.52, solid=False); a40_on(rm, p_a40_counter(R), 171, .10, 0, solid=False); a40_on(rm, p_a40_aprons(R), 291, .03, 1.62, solid=False)
    a40_on(rm, p_a40_landing(R), 200, 0, 2.70, solid=False, g='WallFront'); a40_on(rm, p_ladder(R, 3.05, .46, .48), 200, .31); m = MB(); plant(m, R, 0, 0, 0, .9); a40_on(rm, m, 146, .32, solid=False)
    a40_on(rm, p_a40_seed_shelf(R), 343, .03, 1.28, solid=False); a40_on(rm, p_a40_water(R), 315, .34, solid=.78); a40_on(rm, p_flour_sieves(R), 322, .03, 1.75, solid=False)
    for d, q, s_, c, t in ((328, .30, 1.08, '#E9DEC4', '#B4472E'), (338, .30, 1.02, '#E2D2AE', '#5E7896'), (348, .29, .92, '#EFE6D0', '#D9A23A')): m = MB(); a40_sack(m, R, 0, 0, 0, s_, c, t, R.uniform(-20, 20)); a40_on(rm, m, d, q-.03, solid=.78)
    rm.lights[0]['energy'] *= .68                                                                                    # brace, non incendio: la massa sul banco resta color pane crudo
    for l, x, y, k in zip(rm.lights[1:3], (-1.72, 1.95), (1.22, .52), (1.05, .8)): l['pos'][0], l['pos'][2] = x, -y; l['energy'] *= k                       # i lumi stanno un passo dal muro: illuminano pani e madia, non l'intonaco
    m = p_a40_ring_poles(R); place_at(rm, m, -1.55, .55, 62, 2.55, 'Ceiling', False)
# ---------- la macina sotto la bottega
def a40_round_col(rm, X, Y, rad_, h, arms=()):
    """Ingombro tondo (due quadrati incrociati) piu' le stanghe (angolo, da, a, z0, z1); misure finali."""
    k, kv = SPACE[rm.name]; e = rad_*.80/k
    for a in (0, 45): rm.col.append((Matrix.Translation((X/k, Y/k, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-e, -e, 0], [e, e, h/kv]))
    for a, x0, x1, z0, z1 in arms: rm.col.append((Matrix.Translation((X/k, Y/k, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [x0/k, -.07/k, z0/kv], [x1/k, .07/k, z1/kv]))
def p_a40_mola(R):
    """La macina a clessidra: il cono fisso sta nel basamento di mattoni, la pietra di sopra e' insieme tramoggia e macina e la fa girare chi spinge la stanga camminando in tondo. La farina cade nel canale di legno."""
    mb = MB(); st = '#5E5C66'; S_ = S_PAINT[0]
    brick_skin(mb, R, lambda u, v: Vector((.80*math.cos(u/.80), .80*math.sin(u/.80), v)), (0, 2*math.pi*.80), (.0, .44), .24, .11, ('#C98F62', '#B5714A', '#D2A578', '#BE8058'), .02); turn(mb, [(.84, 0, .5), (.87, .02, .8), (.86, .07, .9), (.80, .08, .8)], '#A8865E', reg=PLASTER, n=40)
    turn(mb, [(.80, .43, .6), (.90, .435, .75), (.93, .46, .95), (.93, .585, 1), (.905, .60, 1.05), (.885, .585, .9), (.875, .50, .6), (.50, .495, .6)], '#94663F', reg=W_PAINT[1], n=44, rep=4); [ring_rod(mb, (0, 0, z), .932, .009, IRONC, 44) for z in (.475, .565)]
    for i in range(12): a = 6.2832*i/12; a40_slab(mb, (.918*math.cos(a), .918*math.sin(a), .522), (.012, .026, .112), '#7E5638', Matrix.Rotation(a, 4, 'Z'))
    with tint(mb, '#F3EBD8'): sheet(mb, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), .515+.075*(1-v)**1.4*(1+.5*n3((math.cos(a)*3, math.sin(a)*3, v*2), 1.4))+.012*n3((math.cos(a)*9, math.sin(a)*9, v*6), 1.))))(6.2832*u, lerp(.42, .88, v)), 60, 6, PLASTER, lambda u, v: lerp(.80, 1, min(1, v*2.5)), lambda u, v: (tri_wave(u*4), v*.5), flip=True)
    turn(mb, [(.40, .50, .6), (.44, .56, .9), (.42, .62, .8)], '#8E8A88', reg=S_, n=32)
    turn(mb, [(.30, .60, .3), (.44, .595, .5), (.485, .61, .85), (.480, .68, 1), (.40, .84, 1), (.325, .97, .95), (.305, 1.05, .92), (.325, 1.13, .95), (.40, 1.27, 1), (.470, 1.41, 1), (.480, 1.475, 1.05), (.440, 1.485, .95), (.405, 1.45, .7), (.30, 1.28, .5), (.24, 1.22, .45)], st, reg=S_, n=44, sm=1, wob=.02, rep=4)
    with tint(mb, '#E0B452'): sheet(mb, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), 1.36+.12*(1-(q/.40)**1.4)+.014*n3((q*14*math.cos(a), q*14*math.sin(a), 3), 1.))))(6.2832*u, .40*v), 34, 9, PLASTER, lambda u, v: .78+.4*n3((v*22*math.cos(6.2832*u), v*22*math.sin(6.2832*u), 5), 1.)+.12*(1-v), lambda u, v: (tri_wave(u*3), v), flip=True)
    for i in range(120): a, q = R.uniform(0, 6.28), .37*math.sqrt(R.random()); z = 1.372+.12*(1-(q/.40)**1.4); b = R.uniform(0, 3.1); u, v = Vector((math.cos(b), math.sin(b), .1))*.012, Vector((-math.sin(b), math.cos(b), .1))*.0055; p = Vector((q*math.cos(a), q*math.sin(a), z)); a40_quad(mb, [p-u, p-v, p+u, p+v], R.choice(('#F0D488', '#C99236', '#E8C468')))
    ring_rod(mb, (0, 0, 1.05), .325, .022, IRONC, 40); w = '#8A5A34'                                             # giogo e stanga
    for sy in (-1, 1): box(mb, R, (0, sy*.385, 1.05), (1.26, .10, .13), w, 0, bev=.018); box(mb, R, (0, sy*.325, 1.05), (.17, .07, .16), '#6E4630', 1, bev=.012); [rod(mb, (x, sy*.440, 1.05), (x, sy*.455, 1.05), .020, IRONC, n=8) for x in (-.045, .045)]
    for sx in (-1, 1):
        box(mb, R, (sx*.56, 0, 1.05), (.11, .92, .115), '#7A4E30', 1, bev=.016); [box(mb, R, (sx*.56, sy*.385, 1.05), (.135, .030, .150), IRONC, 2, bev=.004) for sy in (-1, 1)]
    seg(mb, R, (.50, 0, 1.055), (1.52, 0, 1.075), (.095, .095), '#A06A3C', .022); seg(mb, R, (-.50, 0, 1.055), (-.98, 0, 1.065), (.090, .090), '#A06A3C', .022); [box(mb, R, (sx*.56, 0, 1.055), (.05, .118, .125), IRONC, 2, bev=.004) for sx in (-1, 1)]
    for i in range(9): x = 1.14+.040*i; ring_rod(mb, (x, 0, 1.070), .062, .021, ('#C9A05A', '#B98A46')[i % 2], 12, 'x', PLASTER)     # presa fasciata di stoffa
    tube(mb, [(1.46, -.04, 1.05), (1.48, -.075, .98), (1.47, -.08, .86)], .014, .010, '#B4472E', 6, PLASTER)
    prop(mb, 'scoop', 'a40_mola', lambda m, Q: merge(m, p_scoop(Q)), .10, -.72, .535, 82); return mb
def a40_quad(mb, p, c):
    with tint(mb, c): mb.add(p, [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
def p_a40_track(R, r0=.98, r1=1.72):
    """La pista: tre giri di lastrine chiare consumate dai passi di chi spinge la stanga."""
    mb = MB(); w = (r1-r0)/3
    for j in range(3):
        a_, b = r0+w*j, r0+w*(j+1); n = round(6.2832*b/.30)
        for i in range(n): t = [6.2832*(i+q+.5*(j % 2))/n for q in (0, .5, 1)]; tile(mb, R, [(a_*math.cos(t[0]), a_*math.sin(t[0])), (b*math.cos(t[0]), b*math.sin(t[0])), (b/math.cos(t[1]-t[0])*math.cos(t[1]), b/math.cos(t[1]-t[0])*math.sin(t[1])), (b*math.cos(t[2]), b*math.sin(t[2])), (a_*math.cos(t[2]), a_*math.sin(t[2]))], R.choice(('#D9C4A0', '#CDB690', '#C2A880') if j == 1 else ('#B89A74', '#AC8E6A', '#C2A880')), S_PAINT[0], .014-.004*(j == 1), bev=.014, h=.03, gap=.005, var=.12)
    dust(mb, R, .75, -.75, .014, .8, .7, ground='#CDB690', k=110); return mb
def p_a40_silo(R, r=.42, h=1.45, lid=True, pour=False):
    """Granaio di paglia a cordoni cuciti, su tre sassi per l'umido; in basso lo sportellino a saracinesca da cui il grano scende da solo."""
    mb = MB(); N = round(h/.046); z0 = .10; rr = lambda t: r*(.80+.20*math.sin(math.pi*(.12+.70*t))); [boulder(mb, R, (r*.62*math.cos(a), r*.62*math.sin(a), 0), (.26, .22, .15), .15) for a in (.5, 2.6, 4.7)]; pr = [(0, z0, .4)]
    for i in range(N): t = i/N; z = z0+h*t; q = rr(t); pr += [(q-.010, z, .55), (q+.012, z+.011, .95), (q+.012, z+.032, 1.02)]
    q = rr(1); z = z0+h; pr += [(q-.004, z+.004, .9), (q-.035, z, .7), (q-.045, z-.16, .4)] ; turn(mb, pr, '#E8C67A', reg=THATCH, n=30, rep=5)
    for i in range(1, N, 1):
        z = z0+h*i/N; q = rr(i/N)+.0145; m = 13
        for j in range(m): a = 6.2832*(j+.5*(i % 2)+R.uniform(-.1, .1))/m; mb_quad(mb, [(q*math.cos(a+b_), q*math.sin(a+b_), z+c_) for b_, c_ in ((-.012, .004), (.016, .004), (.034, .036), (.006, .036))], '#8A5F34')
    if lid:
        pl = []
        for i in range(8): t = i/8; pl += [((q+.045)*(1-t)+.02, z0+h+.01+.20*t, .7), ((q+.055)*(1-t)+.02, z0+h+.022+.20*t, 1)]
        turn(mb, [(q-.02, z0+h-.0, .5)]+pl+[(0, z0+h+.215, 1)], '#DDB462', reg=THATCH, n=28, rep=5); tube(mb, [(-.05, 0, z0+h+.18), (-.03, 0, z0+h+.27), (.03, 0, z0+h+.27), (.05, 0, z0+h+.18)], .013, col='#8A5F34', n=6, reg=PLASTER)
    else:
        with tint(mb, '#E0B452'): sheet(mb, lambda u, v: Vector((q*.95*v*math.cos(6.2832*u), q*.95*v*math.sin(6.2832*u), z0+h-.10+.10*(1-v)+.012*n3((v*8*math.cos(6.2832*u), v*8*math.sin(6.2832*u), 2), 1.))), 28, 7, PLASTER, lambda u, v: .80+.4*n3((v*20*math.cos(6.2832*u), v*20*math.sin(6.2832*u), 5), 1.), lambda u, v: (tri_wave(u*3), v), flip=True)
    y = -rr(.15)-.01; [box(mb, R, (s_*.105, y-.005, .36), (.035, .07, .36), '#7E5230', 2, bev=.008) for s_ in (-1, 1)]; box(mb, R, (0, y-.005, .545), (.26, .08, .035), '#7E5230', bev=.008); box(mb, R, (0, y+.02, .30), (.18, .03, .20), '#3A2A20', 2); box(mb, R, (0, y-.012, .44 if pour else .32), (.170, .018, .22), '#A87444', 2, bev=.005); rod(mb, (0, y-.02, .54 if pour else .42), (0, y-.075, .54 if pour else .42), .011, '#6E4630', n=8)
    box(mb, R, (0, y-.075, .205), (.21, .19, .020), '#94663F', 1, Matrix.Rotation(.45, 4, 'X'), .005); [box(mb, R, (s_*.100, y-.075, .235), (.016, .19, .060), '#94663F', 1, Matrix.Rotation(.45, 4, 'X'), .004) for s_ in (-1, 1)]
    if pour:                                                                                                        # il grano scende nello staio
        tube(mb, [(0, y+.0, .285), (0, y-.09, .245), (0, y-.165, .205), (0, y-.20, .15)], .045, .032, '#E6BC5C', 9, PLASTER, 3)
        with put(mb, 0, y-.25, 0): a40_staio(mb, R)
        for _ in range(60): a, g = R.uniform(3.3, 6.1), abs(R.gauss(.24, .12)); p = Vector((g*1.3*math.cos(a), y-.25+g*math.sin(a), .006)); b = R.uniform(0, 3.1); a40_quad(mb, [p-Vector((math.cos(b), math.sin(b), 0))*.012, p-Vector((-math.sin(b), math.cos(b), 0))*.006, p+Vector((math.cos(b), math.sin(b), 0))*.012, p+Vector((-math.sin(b), math.cos(b), 0))*.006], R.choice(('#E2BC58', '#D2A03E')))
    return mb
def a40_staio(mb, R):
    """Lo staio: la misura di legno cerchiata, colma."""
    turn(mb, [(0, 0, .5), (.165, 0, .7), (.170, .01, .9), (.170, .19, 1), (.155, .19, .9), (.150, .10, .5)], '#A87444', reg=W_PAINT[1], n=24, rep=2); [ring_rod(mb, (0, 0, z), .171, .008, IRONC, 24) for z in (.035, .15)]; turn(mb, [(.152, .165, .85), (.09, .20, 1), (0, .225, 1.05)], '#E2B856', reg=PLASTER, n=20, wob=.04)
def p_a40_sifter(R, w=1.22, d=.62, h=.60):
    """Il cassone del setaccio: il vaglio di crine scorre sui due regoli, sotto cresce il cono di farina bianca; la crusca resta nel mastello."""
    mb = MB(); c = '#7E5638'
    for sy in (-1, 1): [box(mb, R, (0, sy*d/2, .04+h*(k+.5)/3), (w, .045, h/3-.006), (c, '#8A6040')[k % 2], bev=.010) for k in range(3)]
    for sx in (-1, 1): [box(mb, R, (sx*w/2, 0, .04+h*(k+.5)/3), (.045, d, h/3-.006), c, 1, bev=.010) for k in range(3)]; [box(mb, R, (sx*(w/2-.012), sy*(d/2-.012), .33), (.085, .085, .66), '#6E4630', 2, bev=.012) for sy in (-1, 1)]
    with tint(mb, '#F4ECD9'): sheet(mb, lambda u, v: Vector(((u-.5)*(w-.04), (v-.5)*(d-.04), .33+.27*math.exp(-(((u-.60)*2.9)**2+((v-.5)*1.9)**2))+.02*n3((u*4, v*4, 0), 1.5))), 20, 12, PLASTER, lambda u, v: .78+.24*math.exp(-((u-.60)**2*6+(v-.5)**2*4)))
    for sy in (-1, 1): seg(mb, R, (-w/2-.02, sy*.19, .672), (w/2+.02, sy*.19, .672), (.035, .040), '#B98A56', .008)
    r = .262; x = .14                                                                                                # il vaglio
    turn(mb, [(r-.012, .695, .7), (r, .695, .8), (r+.004, .71, .95), (r+.004, .80, 1), (r-.006, .812, 1.05), (r-.018, .80, .85), (r-.018, .725, .6)], '#CDA068', (x, 0, 0), W_PAINT[1], 36, rep=3); [ring_rod(mb, (x, 0, z), r+.005, .0055, '#8E5E34', 34) for z in (.722, .785)]
    turn(mb, [(r-.018, .722, .85), (.12, .748, .95), (0, .760, 1)], '#E9DCBE', (x, 0, 0), PLASTER, 26, wob=.05); [soft(mb, (x+.17*math.sqrt(R.random())*math.cos(a), .17*math.sqrt(R.random())*math.sin(a), .742), (.020, .014, .010), R.choice(('#B98A46', '#C99A58')), 2, .2, 6, 4) for a in (R.uniform(0, 6.28) for _ in range(34))]
    box(mb, R, (-.44, 0, .672), (.24, d-.02, .028), '#A87444', 1, bev=.008)                                           # ripiano a sinistra
    prop(mb, 'toy', 'a40_mulinello', a40_windmill, -.44, .12, .688, -25); prop(mb, 'spool', 'a40_filo', a40_spool, -.46, -.16, .688, 30)
    with put(mb, .86, -.06, 0): turn(mb, [(0, 0, .5), (.19, 0, .7), (.215, .22, 1), (.222, .30, 1.05), (.205, .30, .85), (.19, .16, .5)], '#8E6040', reg=W_PAINT[1], n=24, rep=2); [ring_rod(mb, (0, 0, z), .202+.05*z, .008, IRONC, 24) for z in (.06, .23)]; turn(mb, [(.200, .235, .8), (.10, .285, 1), (0, .315, 1)], '#C08E4E', reg=PLASTER, n=20, wob=.08)
    return mb
def a40_windmill(m, Q):
    """Mulinello intagliato per la bambina: torretta tornita, quattro pale di assicella e uno spago per farle girare."""
    turn(m, [(0, 0, .6), (.052, 0, .8), (.055, .010, 1), (.046, .016, .9), (.036, .110, 1), (.034, .116, 1)], '#EADCB4', reg=PLASTER, n=22); turn(m, [(.044, .112, .8), (.046, .118, 1), (0, .172, 1.05)], '#B4472E', reg=PLASTER, n=22); box(m, Q, (0, -.045, .028), (.024, .014, .046), '#5E7896', 2, bev=.005); rod(m, (0, -.030, .122), (0, -.066, .124), .006, '#6E4630', n=8)
    for a in range(4):
        with put(m, 0, -.060, .124, 0, 0, 90*a+18): a40_slab(m, (0, 0, .050), (.007, .006, .088), '#8A5F3C'); a40_slab(m, (.013, -.001, .060), (.024, .003, .062), ('#D9A23A', '#EFE4CC')[a % 2], Matrix.Rotation(.18, 4, 'Z'))
    soft(m, (0, -.069, .116), (.016, .012, .016), '#B4472E', 2, 0, 8, 6); tube(m, [(.0, -.05, .122), (.05, -.06, .07), (.075, -.03, .004), (.10, .01, .003)], .0022, col=ROPE, n=4, reg=PLASTER, k=4)
def a40_spool(m, Q):
    """Rocchetto di filo cerato con l'ago curvo dei sacchi."""
    turn(m, [(0, 0, .7), (.034, 0, .8), (.036, .008, 1), (.016, .014, .8), (.016, .062, .8), (.036, .068, 1), (.034, .076, 1), (0, .077, .95)], '#A87444', reg=W_PAINT[1], n=20); turn(m, [(.016, .013, .6), (.028, .017, .9), (.030, .038, 1), (.028, .059, .95), (.016, .063, .7)], '#E2CFA0', reg=PLASTER, n=20); tube(m, [(.030, -.004, .036), (.036, -.03, .022), (.030, -.06, .004)], .0018, col='#E2CFA0', n=4, reg=PLASTER, k=3); tube(m, [(-.028, -.050, .004), (.004, -.066, .004), (.034, -.058, .004), (.054, -.034, .004)], .0028, .0010, STEEL, 5, PLASTER, 3)
def p_a40_flour(R):
    """I sacchi di farina pronti per la bottega, in fila su una pedana di doghe perche' non prendano umido: un legaccio di colore per famiglia."""
    mb = MB(); [box(mb, R, (0, -.10-.155*i, .075), (1.80, .13, .030), ('#A87848', '#94663F')[i % 2], bev=.008) for i in range(5)]; [box(mb, R, (x, -.41, .03), (.08, .74, .06), '#7E5638', 1, bev=.010) for x in (-.72, 0, .72)]
    T_ = ('#B4472E', '#5E7896', '#D9A23A', '#6E8450', '#B4472E', '#8A4A6E'); [a40_sack(mb, R, -.66+.44*i, -.26+.02*(i % 2), .09, 1.16, ('#EFE6D0', '#E9DEC4')[i % 2], T_[i], R.uniform(-14, 14)) for i in range(4)]; [a40_sack(mb, R, x, -.66, .09, .96, '#EFE6D0', T_[k], R.uniform(-14, 14)) for x, k in ((-.52, 4), (-.10, 5))]
    return mb
def p_a40_wheat_sacks(R):
    """Il grano appena arrivato: sacchi di iuta scura, uno gia' slegato coi bordi arrotolati e la paletta dentro."""
    mb = MB(); [a40_sack(mb, R, x, y, 0, s_, c, '#6E4630', R.uniform(-15, 15), False) for x, y, s_, c in ((-.30, -.27, 1.15, '#B08A56'), (.17, -.25, 1.06, '#A47E4C'))]
    with put(mb, -.02, -.70, 0): turn(mb, [(0, 0, .5), (.17, 0, .6), (.225, .05, .9), (.232, .20, 1), (.208, .30, .9), (.236, .305, .8), (.246, .325, .95), (.236, .348, 1.05), (.212, .345, .95), (.192, .30, .6)], '#B08A56', reg=PLASTER, n=30, sm=1, wob=.05, rep=2); turn(mb, [(.192, .295, .8), (.10, .335, 1), (0, .35, 1.03)], '#E0B452', reg=PLASTER, n=24, wob=.07); prop(mb, 'scoop', 'a40_grano', a40_grain_scoop, .02, .0, .335, 60)
    return mb
def a40_grain_scoop(m, Q):
    p = p_scoop(random.Random(2)); merge(m, p, 0, 0, 0); soft(m, (0, -.03, .035), (.135, .25, .095), '#E0B452', 2.4, .05, 14, 7)
def p_a40_dressing(R):
    """La macina di riserva in riparazione: i solchi rifatti a meta', con la martellina e la mazzuola ancora sul ceppo e le schegge in terra."""
    mb = MB(); r = .50
    with put(mb, 0, -.30, 0, 0, -15), evh_face(mb, 0, 0, r):
        turn(mb, [(0, 0, .5), (r*.97, 0, .7), (r, .03, .95), (r, .15, 1), (r*.965, .175, 1.05), (.115, .178, 1), (.105, .165, .8), (.100, .06, .4), (0, .06, .35)], '#9A9690', reg=S_PAINT[0], n=44, wob=.012, rep=4)
        for i in range(8):
            for j in range(3):
                a = 2*math.pi*i/8; L = .33-.085*j; new = i < 5; o_ = .042*j; c = math.cos(a); s_ = math.sin(a); m_ = .135+L/2+.05*j; a40_slab(mb, (m_*c-o_*s_, m_*s_+o_*c, .178), (L, .022 if new else .013, .010), '#4E4A4A' if new else '#7E7A74', Matrix.Rotation(a, 4, 'Z')); new and a40_slab(mb, (m_*c-(o_+.015)*s_, m_*s_+(o_+.015)*c, .178), (L, .008, .012), '#D9D5CC', Matrix.Rotation(a, 4, 'Z'))
    for sx in (-1, 1): wedge_ = [(-.10, 0), (.10, 0), (.02, .09)]; o = mb.M.copy(); mb.M = o @ Matrix.Translation((sx*.26, -.40, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z'); cut_shape(mb, wedge_, -.05, .10, '#8A5F3C'); mb.M = o
    with put(mb, .74, -.36, 0): turn(mb, [(0, 0, .5), (.19, 0, .7), (.185, .05, .9), (.17, .30, 1), (.165, .33, 1), (0, .335, .95)], '#7A5238', reg=W_PAINT[1], n=20, wob=.06, rep=2); turn(mb, [(.160, .332, .8), (0, .336, 1)], '#C99A62', reg=ENDS[0], n=20)
    prop(mb, 'tool', 'a40_martellina', a40_pick, .70, -.36, .336, 30); prop(mb, 'shell', 'a40_ammonite', a40_ammonite, .84, -.44, .336, -20)
    with tint(mb, '#A8A49C'): [boulder(mb, R, (R.gauss(.05, .28), -.62+R.gauss(0, .09), 0), (q, q*.8, q*.5), .25) for q in (R.uniform(.015, .045) for _ in range(20))]
    return mb
def a40_pick(m, Q):
    """Martellina a doppio taglio per rifare i solchi."""
    rod(m, (-.16, 0, .020), (.10, 0, .026), .0125, '#A87444', .0105, 10, W_PAINT[1]); box(m, Q, (.095, 0, .027), (.034, .070, .036), IRONC, 1, bev=.006)
    for s_ in (-1, 1): cut = [(.079, s_*.034, .010), (.111, s_*.034, .010), (.111, s_*.034, .044), (.079, s_*.034, .044), (.076, s_*.088, .025), (.114, s_*.088, .025), (.114, s_*.088, .029), (.076, s_*.088, .029)]; F_ = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; tn = tint(m, STEEL); tn.__enter__(); m.add(cut, F_ if s_ < 0 else [f[::-1] for f in F_], [uv(PLASTER, .4, .4)]*8, [1.]*8, smooth=False); tn.__exit__(None, None, None)
def a40_ammonite(m, Q):
    """Conchiglia di pietra saltata fuori dalla macina: qui una volta c'era il mare."""
    boulder(m, Q, (0, 0, 0), (.15, .12, .045), .16); P = [((.003+.0023*i)*math.cos(.5*i), (.003+.0023*i)*math.sin(.5*i), .040) for i in range(25)]; P2 = [Vector(p) for p in P]
    for i in range(24): tube(m, [P2[i], P2[i+1]], .0030+.00042*i, .0030+.00042*(i+1), '#D9B98A', 7, PLASTER, 1); (i > 7) and [soft(m, tuple(P2[i].lerp(P2[i+1], q)+Vector((0, 0, .0010+.00038*i))), (.0035, .008+.0006*i, .005), '#8A6A48', 2, 0, 5, 3) for q in (.25, .75)]
def p_a40_carrier(R):
    """La spalliera per portare su i sacchi: due rami curvi, un ripiano, le cinghie imbottite; il primo sacco e' gia' legato."""
    mb = MB()
    with put(mb, 0, -.40, 0, 0, -13):
        for sx in (-1, 1): tube(mb, [(sx*.21, 0, .0), (sx*.20, .01, .40), (sx*.17, .02, .85), (sx*.13, .05, 1.18)], .021, .015, '#A87848', 8, W_PAINT[1])
        [rod(mb, (-w, .012, z), (w, .012, z), .013, '#8A5F3C', n=8, reg=W_PAINT[1]) for w, z in ((.21, .16), (.20, .46), (.18, .78), (.145, 1.08))]; box(mb, R, (0, -.15, .17), (.44, .32, .025), '#94663F', 0, bev=.008); [seg(mb, R, (sx*.18, -.29, .17), (sx*.20, .0, .02), (.022, .022), '#8A5F3C', .005) for sx in (-1, 1)]
        a40_sack(mb, R, 0, -.165, .185, 1.05, '#EFE6D0', '#B4472E', 4); [tube(mb, [(-.20, .01, z), (-k, -.17, z), (-.14, -.165-k*.86, z+.01), (.14, -.165-k*.86, z+.01), (k, -.17, z), (.20, .01, z)], .010, col='#6E4630', n=6, reg=PLASTER, k=4) for z, k in ((.34, .285), (.56, .275))]
        for sx in (-1, 1): tube(mb, [(sx*.07, .03, 1.0), (sx*.13, .13, .88), (sx*.17, .14, .62), (sx*.17, .04, .40)], .018, col='#B4472E', n=7, reg=PLASTER, k=3)
    return mb
def a40_samples(m, Q):
    """Il campionario: un mazzetto di spighe per ognuno degli ultimi cinque raccolti, legati alla tavola. Quello buio e' l'anno della pioggia."""
    w, h = .86, .48; [box(m, Q, (0, -.012, h*(i+.5)/3), (w, .022, h/3-.004), ('#8E5C38', '#9A6A40')[i % 2], bev=.005) for i in range(3)]; [box(m, Q, (0, -.022, z), (w+.05, .036, .040), '#6E4630', bev=.010) for z in (0.02, h-.02)]; [box(m, Q, (s_*(w/2+.005), -.022, h/2), (.040, .036, h), '#6E4630', 2, bev=.010) for s_ in (-1, 1)]
    for i, (g, st, rb) in enumerate((('#E6BE5C', '#C9A850', '#B4472E'), ('#D29A3E', '#B08A40', '#5E7896'), ('#6E5A48', '#5E5040', '#8A8480'), ('#EBCB74', '#D2B45C', '#6E8450'), ('#DDA848', '#C09A48', '#D9A23A'))):
        x = -.34+.17*i; k = .72 if i == 2 else 1.
        for q in (-1, 1): P = [Vector((x-q*.006, -.034, .07)), Vector((x+q*.004, -.036, .17)), Vector((x+q*.020, -.038, .17+.12*k)), Vector((x+q*(.040 if i != 2 else .062), -.040, .17+.21*k))]; a40_wheat(m, P, [Vector((0, -1, 0))]*4, g, .66*k, 5, st)
        [a40_slab(m, (x, -.036, .125+.016*j), (.040, .024, .013), rb) for j in (0, 1)]; [tube(m, [(x, -.048, .13), (x+s_*.022, -.050, .10), (x+s_*.018, -.048, .065)], .004, .003, rb, 5, PLASTER, 2) for s_ in (-1, 1)]
def p_a40_samples(R): mb = MB(); prop(mb, 'picture', 'a40_spighe', a40_samples, 0, 0, 0); return mb
def p_a40_grain_tools(R, w=1.50):
    """Sopra i sacchi, ai loro pioli: la pala di legno per rivoltare il grano, il rastrello, la fune del paranco e la spazzola delle pietre."""
    mb = MB(); box(mb, R, (0, -.02, 0), (w, .045, .10), '#7E5638', bev=.012); [tube(mb, [(x, -.03, 0), (x, -.10, .01), (x, -.125, .045)], .012, .010, OAK, 8, W_PAINT[1]) for x in (-.62, -.56, -.16, -.10, .30, .64)]
    rod(mb, (-.59, -.085, .10), (-.59, -.075, -.62), .016, '#B98A56', n=10, reg=W_PAINT[1]); cut_shape(mb, [(-.71, -.96), (-.68, -1.0), (-.50, -1.0), (-.47, -.96), (-.48, -.66), (-.54, -.60), (-.64, -.60), (-.70, -.66)], -.105, .025, '#CFA468'); rod(mb, (-.65, -.085, .10), (-.53, -.085, .10), .014, '#8A5F3C', n=8)
    rod(mb, (-.13, -.085, .12), (-.13, -.080, -.86), .015, '#A87444', n=10, reg=W_PAINT[1]); box(mb, R, (-.13, -.085, -.87), (.46, .045, .050), '#8A5F3C', bev=.010); [rod(mb, (-.33+.10*i, -.095, -.89), (-.33+.10*i, -.110, -1.0), .010, '#CFA468', .006, 8) for i in range(5)]
    for i in range(5): k = .150+.010*(i % 3); tube(mb, [(.30+k*math.sin(a), -.075-.016*i, -.17+k*1.12*math.cos(a)) for a in (6.2832*q/20 for q in range(21))], .013, col=('#D9B684', '#C9A46E')[i % 2], n=6, reg=PLASTER, k=1)
    tube(mb, [(.42, -.09, -.28), (.45, -.10, -.42), (.43, -.09, -.55)], .013, col='#D9B684', n=6, reg=PLASTER, k=3); tube(mb, [(.43, -.09, -.54), (.43, -.09, -.60), (.47, -.09, -.65), (.42, -.09, -.69), (.38, -.09, -.64)], .012, .008, IRONC, 8, PLASTER, 3)
    tube(mb, [(.60, -.095, -.15), (.64, -.11, .03), (.68, -.095, -.15)], .005, col=ROPE, n=5, reg=PLASTER, k=3); box(mb, R, (.64, -.095, -.17), (.24, .06, .055), '#A87444', bev=.014); [rod(mb, (.54+.033*(i % 7), -.075-.030*(i//7), -.195), (.535+.0345*(i % 7), -.070-.034*(i//7), -.262), .0075, '#E2CFA0', .010, 5) for i in range(14)]
    return mb
a40_swap('bakery_cellar', p_mill=None, p_flour_chest=None, p_grain_bin=None, p_sack_pile=None, p_handcart=None, p_scoop=None, p_scale_bench=None, p_wall_lantern=None)
@enrich('bakery_cellar')
def _(rm, R, F):
    X, Y, a = .22, -.16, -38; place_at(rm, p_a40_mola(R), X, Y, a, 0, 'Base', False); a40_round_col(rm, X, Y, .875, 1.45, ((a, -1.0, 1.55, .95, 1.12),)); place_at(rm, p_a40_track(R), X, Y, 0, 0, 'Base', False)
    a40_on(rm, p_a40_silo(R, .44, 1.50), 101, .50); a40_on(rm, p_a40_silo(R, .40, 1.22, True, True), 84, .47, solid=.8); a40_on(rm, p_a40_silo(R, .33, .92, False), 70, .40)
    a40_on(rm, p_a40_sifter(R), 47, .42); a40_on(rm, p_flour_sieves(R), 55, .04, 1.62, solid=False); a40_on(rm, p_a40_dressing(R), 350, .03, solid=.9); a40_on(rm, p_a40_wheat_sacks(R), 322, .06); a40_on(rm, p_scale_bench(R), 297, .34); a40_on(rm, p_a40_samples(R), 297, .04, 1.32, solid=False)
    a40_on(rm, p_a40_flour(R), 262, .03, solid=.85); a40_on(rm, p_a40_grain_tools(R), 250, .03, 1.95, solid=False); a40_on(rm, p_dead_sacks(R), 321, .03, 1.95, solid=False); a40_on(rm, p_a40_carrier(R), 231, .03)
    for i, d, z in ((0, 166, 2.15), (1, 61, 2.25), (2, 336, 2.10)): a40_on(rm, p_wall_lantern(R), d, .02, z, solid=False); a40_lamp(rm, i, d, 3.10, z-.20, .85 if i else 1.)

# ---------- la camera sotto la paglia
def p_a40_box_bed(R, w=2.02, d=1.28, H=1.88, blu='#5E7896', cr='#EFE0BC'):
    """Il letto-armadio dei fornai: cassa dipinta d'azzurro col fregio di spighe, tenda da tirare quando fuori e' ancora giorno, coperte disfatte. Sotto, due cassetti; sul tetto le ceste e la coperta d'inverno."""
    mb = MB(); dk = '#4C6480'; L = w-.10; y0 = -d; zb = .52
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.02), -d/2, H/2), (.045, d, H), blu, 2, bev=.010); box(mb, R, (sx*(w/2-.03), y0, H/2), (.10, .09, H), dk, 2, bev=.018); soft(mb, (sx*(w/2-.03), y0, H-.01), (.12, .12, .13), '#D9A23A', 2.2, 0, 14, 9)
    [box(mb, R, (lerp(-L/2, L/2, (i+.5)/8), -.035, (H+zb)/2), (L/8-.006, .035, H-zb), (cr, '#E6D3AA')[i % 2], 2, bev=.006) for i in range(8)]
    for i in range(6): box(mb, R, (0, -d*(i+.5)/6, H-.03), (w-.04, d/6-.006, .035), '#7E5638', 0, bev=.007)
    box(mb, R, (0, y0-.005, H-.02), (w+.10, .13, .075), dk, 0, bev=.018); box(mb, R, (0, y0+.01, .245), (w-.12, .05, .45), blu, 0, bev=.010); box(mb, R, (0, y0-.01, .035), (w-.06, .09, .07), dk, 0, bev=.012); box(mb, R, (0, y0-.012, .50), (w-.10, .085, .075), dk, 0, bev=.016)
    az = lambda x: H-.33+.16*math.sqrt(max(0, 1-(x/(L/2))**2)); n = 18                                              # frontone ad arco
    for i in range(n): xa, xb = (lerp(-L/2+.0, L/2, q/n) for q in (i, i+1)); cut_shape(mb, [(xa, az(xa)), (xb, az(xb)), (xb, H-.05), (xa, H-.05)], y0-.012, .032, blu)
    tube(mb, [(x, y0-.018, az(x)-.006) for x in (lerp(-L/2+.02, L/2-.02, i/24) for i in range(25))], .015, col=cr, n=7, reg=PLASTER, k=1)
    for s_ in (-1, 1): X = [lerp(.05, .84, i/8) for i in range(9)]; a40_wheat(mb, [Vector((s_*x, y0-.018, az(x)+.075+.012*math.sin(x*9)-.02*x)) for x in X], [Vector((0, -1, 0))]*9, cr, .82, 8, '#E6D3AA')
    soft(mb, (0, y0-.030, az(0)+.048), (.085, .030, .085), '#D9A23A', 2, 0, 14, 8)
    for s_ in (-1, 1):                                                                                               # cassetti: quello a destra e' rimasto aperto
        op = .17 if s_ > 0 else 0; x = s_*.46; box(mb, R, (x, y0-.030-op, .265), (.80, .035, .32), blu, 0, bev=.012); [a40_slab(mb, (x+q*.355, y0-.050-op, .265), (.012, .006, .25), cr) for q in (-1, 1)]; [a40_slab(mb, (x, y0-.050-op, .265+q*.118), (.70, .006, .012), cr) for q in (-1, 1)]; tube(mb, [(x-.07, y0-.045-op, .29), (x-.05, y0-.085-op, .25), (x+.05, y0-.085-op, .25), (x+.07, y0-.045-op, .29)], .011, col=ROPE, n=7, reg=PLASTER)
        if op: [box(mb, R, (x+q*.385, y0-.03-op/2, .265), (.022, op+.05, .26), '#94663F', 1, bev=.004) for q in (-1, 1)]; box(mb, R, (x, y0-op/2-.02, .30), (.76, op+.04, .03), '#94663F', 0, bev=.004); folded(mb, R, x-.21, y0-op/2-.012, .315, .26, .14, 3, ('#EFE4CC', '#D9A23A', '#E2D2AE')); prop(mb, 'linen', 'a40_tela', a40_linen, x+.16, y0-op/2-.012, .315, 90)
    soft(mb, (0, -d/2, zb-.03), (L-.03, d-.10, .22), '#EFE4CC', 9, .012, 30, 8); [box(mb, R, (0, -d/2, .47), (L, d-.06, .03), '#7E5638', 0, bev=.005)]
    zt = zb+.175; soft(mb, (-.72, -.37, zt-.01), (.36, .52, .17), '#F2E8D2', 3., .06, 22, 10); soft(mb, (-.70, -.93, zt-.01), (.36, .50, .17), '#F2E8D2', 3., .06, 22, 10); soft(mb, (-.66, -.40, zt+.11), (.30, .42, .13), '#D9A23A', 3., .06, 18, 9)
    chk = (('#D9A23A', '#D27A34'), ('#B4472E', '#EFDDB0')); nu, nv = 12, 9                                            # trapunta: lembo tirato indietro da chi si e' alzato per primo
    def Q_(u, v):
        x = lerp(-.42+.34*max(0, v-.45)*1.4, L/2-.05, u); y = lerp(-.07, y0+.075, v); e = min(1, u*5); return Vector((x, y, zt+.035+.060*math.sin(math.pi*min(1, max(0, v)))**.4*e+.028*n3((u*3.4, v*3.1, 2), 1.4)+.055*math.exp(-((v-.27)/.16)**2)*math.sin(math.pi*min(1, u*1.15))))
    [sheet_cell(mb, Q_, i/nu, (i+1)/nu, j/nv, (j+1)/nv, chk[j % 2][i % 2], .010) for i in range(nu) for j in range(nv)]
    tube(mb, [Q_(0, v/14)+Vector((-.01, 0, .012)) for v in range(15)], .034, col='#F2E8D2', n=8, reg=PLASTER, k=1); soft(mb, (-.33, -.90, zt+.05), (.24, .50, .07), '#F2E8D2', 3., .08, 18, 7)
    rod(mb, (-L/2+.02, y0+.055, H-.13), (L/2-.02, y0+.055, H-.13), .012, BRASS, n=8)                                    # tende raccolte
    for s_, wd in ((-1, .30), (1, .24)):
        with put(mb, s_*(L/2-.02-wd/2), y0+.055, H-.13): drape(mb, wd, H-.13-zb-.10, '#B4472E', 0, -.035, 2, .030, s_*2)
        [ring_rod(mb, (s_*(L/2-.05-.06*i), y0+.055, H-.13), .020, .004, BRASS, 10, 'x') for i in range(4)]; tube(mb, [(s_*(L/2-.02), y0+.06, 1.02), (s_*(L/2-.02-wd*.5), y0-.045, .98), (s_*(L/2-.02-wd), y0+.05, 1.02)], .014, col='#D9A23A', n=7, reg=PLASTER, k=4)
    box(mb, R, (.0, -.13, 1.36), (.62, .15, .025), blu, 0, bev=.007); [soft(mb, (x, -.12, 1.372), (.055, .055, .075), c, 2.4, .04, 10, 7) for x, c in ((-.24, '#C9693A'), (-.17, '#D9A23A'))]; ring_rod(mb, (.20, -.13, 1.43), .055, .013, '#D9B684', 18, 'y', THATCH)
    soft(mb, (-.42, -.62, H-.012), (.70, .50, .13), '#7E8A5A', 4., .04, 22, 8); soft(mb, (-.42, -.62, H+.105), (.66, .47, .10), '#EFE0BC', 4., .04, 22, 8); merge(mb, a40_basket(R), .46, -.60, H-.012); return mb
def a40_basket(R):
    m = MB(); turn(m, [(0, 0, .5), (.20, 0, .7), (.24, .10, .95), (.255, .24, 1.05), (.235, .24, .8), (.20, .10, .5), (0, .08, .5)], '#D8AA68', reg=THATCH, n=26, sm=1, rep=3); [soft(m, (x, y, .17), (.19, .15, .13), c, 2.6, .12, 14, 7) for x, y, c in ((-.08, .04, '#C9693A'), (.09, -.03, '#EFE4CC'), (.0, .11, '#5E7896'))]; return m
def a40_linen(m, Q):
    """Rotolo di tela pulita legato col nastro."""
    with put(m, 0, 0, .040, 0, 0, 90): turn(m, [(0, -.11, .6), (.038, -.11, .85), (.040, -.10, 1), (.040, .10, 1), (.038, .11, .85), (0, .11, .6)], '#F2E8D2', reg=PLASTER, n=20); [turn(m, [(.041, z-.006, .9), (.0425, z, 1), (.041, z+.006, .9)], '#B4472E', reg=PLASTER, n=20) for z in (-.045, .045)]
def p_a40_madia_bed(R, L=1.50, w=.80):
    """Il letto della bambina: la vecchia madia dell'impasto, segata a un lato perche' salga da sola, con le ruote di pane dipinte sulle sponde."""
    mb = MB(); c = '#B98A56'; dk = '#8A5F3C'; zf = .30
    for sx in (-1, 1): [rod(mb, (sx*(L/2-.16), sy*(w/2-.02), 0), (sx*(L/2-.22), sy*(w/2-.16), zf), .036, dk, .030, 11, W_PAINT[1]) for sy in (-1, 1)]; box(mb, R, (sx*(L/2-.19), 0, .16), (.05, w-.16, .05), dk, 1, bev=.010)
    box(mb, R, (0, 0, zf), (L-.10, w-.24, .04), dk, 0, bev=.008)
    for k in (0, 1): box(mb, R, (0, w/2-.075+.055*k, zf+.10+.155*k), (L-.02, .035, .165), (c, '#C99A62')[k], 0, Matrix.Rotation(-.34, 4, 'X'), .010)
    box(mb, R, (0, -w/2+.075, zf+.10), (L-.02, .035, .165), c, 0, Matrix.Rotation(.34, 4, 'X'), .010); [box(mb, R, (s_*(L/2-.17), -w/2+.020, zf+.255), (.32, .035, .165), '#C99A62', 0, Matrix.Rotation(.34, 4, 'X'), .010) for s_ in (-1, 1)]
    for sx, h in ((-1, .62), (1, .40)): x = sx*(L/2-.02); P = [(-w/2+.13, zf-.02), (w/2-.13, zf-.02), (w/2+.02, zf+h*.70), (w/2-.12, zf+h*.94), (0, zf+h), (-w/2+.12, zf+h*.94), (-w/2-.02, zf+h*.70)]; o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z'); cut_shape(mb, P, -.020, .020, c); mb.M = o @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'); cut_shape(mb, P, -.020, .020, c); mb.M = o
    for sx, z in ((-1, zf+.38), (1, zf+.22)):                                                                       # sole dipinto dentro la testata e fuori dalla pediera
        with a40_fr(mb, (sx*(L/2-.02)+.021, 0, z), (0, 1, 0), (1, 0, 0)): turn(mb, [(.070, .0, .9), (.066, .004, 1), (0, .005, 1)], '#D9A23A', reg=PLASTER, n=22); [a40_slab(mb, (.105*math.cos(a), .105*math.sin(a), .001), (.045, .016, .004), '#B4472E', Matrix.Rotation(a, 4, 'Z')) for a in (.5236*i for i in range(12))]
    soft(mb, (0, 0, zf+.02), (L-.10, w-.16, .19), '#EFE4CC', 7, .02, 28, 8); soft(mb, (-L/2+.22, .02, zf+.19), (.30, .46, .13), '#F2E8D2', 3., .06, 20, 9)
    C_ = ('#E9DCC0', '#B4472E', '#D9A23A', '#5E7896', '#E9DCC0', '#6E8450', '#C9693A'); f = lambda u, v: Vector((lerp(-.32, L/2-.07, u), (v-.5)*(w-.02), zf+.235+.045*math.sin(math.pi*v)+.030*math.exp(-((v-.55)/.2)**2)*math.sin(math.pi*u)+.012*n3((u*4, v*3, 1), 1.5)-.05*abs(2*v-1)**5)); [sheet_cell(mb, f, i/8, (i+1)/8, j/6, (j+1)/6, C_[(i*3+j*2+i*j) % 7], .008) for i in range(8) for j in range(6)]
    soft(mb, (-.34, 0, zf+.255), (.17, w-.12, .055), '#F2E8D2', 3., .06, 18, 6)
    return mb
def a40_cart(m, Q):
    """Il carretto del pane in piccolo: sponde intagliate, due ruote che girano e tre pagnotte di legno."""
    box(m, Q, (0, 0, .062), (.17, .095, .012), '#A87444', 0, bev=.003); [a40_slab(m, (0, s_*.045, .082), (.17, .009, .034), '#5E7896') for s_ in (-1, 1)]; [a40_slab(m, (s_*.081, 0, .078), (.009, .092, .026), '#5E7896') for s_ in (-1, 1)]; rod(m, (-.01, -.062, .036), (-.01, .062, .036), .005, '#6E4630', n=8)
    for s_ in (-1, 1):
        with a40_fr(m, (-.01, s_*.054, .036), (1, 0, 0), (0, s_, 0)): turn(m, [(0, 0, .7), (.034, 0, .8), (.036, .004, 1), (.034, .009, 1), (.028, .008, .8), (0, .008, .95)], '#D9A23A', reg=PLASTER, n=22); [a40_slab(m, (.016*math.cos(a), .016*math.sin(a), .009), (.024, .005, .003), '#8E3A2A', Matrix.Rotation(a, 4, 'Z')) for a in (0, 1.571, 3.1416, 4.712)]; soft(m, (0, 0, .006), (.012, .012, .008), '#8E3A2A', 2, 0, 8, 4)
        tube(m, [(.080, s_*.030, .064), (.14, s_*.028, .060), (.19, s_*.022, .040)], .0048, .004, '#8A5F3C', 6, W_PAINT[1], 2)
    rod(m, (.19, -.026, .040), (.19, .026, .040), .0045, '#8A5F3C', n=7); rod(m, (-.075, 0, .058), (-.080, 0, .002), .005, '#8A5F3C', n=7); [a40_bread(m, Q, 'tondo' if i else 'lungo', -.045+.048*i, (-.008, .012, -.006)[i], .067, 90 if not i else 20*i, .22) for i in range(3)]
def p_a40_shoulders(R):
    """Le spalle di terracotta che tengono caldo il camino, una per lato: e' il fianco del forno di sotto che continua. Panche basse coi cuscini. Stessa origine del camino."""
    mb = MB(); cl = '#C2764E'
    for s_ in (-1, 1):
        def B(a, p, s_=s_): K = 2/2.4; return Vector((s_*(.66+.52*math.cos(p)**K*math.sin(a)), -.60*math.cos(p)**K*math.cos(a), .10+1.34*math.sin(p)**K*(1+.012*math.sin(a*3))))
        with tint(mb, cl): sheet(mb, lambda u, v: B(lerp(-.25, 1.65, u), lerp(0, 1.56, v)), 18, 14, PLASTER, lambda u, v: .72+.28*min(1, v*3), lambda u, v: (tri_wave(u*1.3), v), flip=s_ < 0)
        soft(mb, (s_*.98, -.40, 0), (.66, .62, .40), cl, 7, .02, 28, 10); tile(mb, R, rect_poly(s_*.98-.35, s_*.98+.35, -.73, -.07), '#C9B592', S_PAINT[0], .435, bev=.020, h=.12, gap=0.)
        soft(mb, (s_*1.0, -.44, .436), (.56, .48, .10), ('#B4472E', '#D9A23A')[s_ > 0], 5, .03, 24, 8); Q = [(lerp(.25, .75, t), lerp(.40, 1.10, t)) for t in (i/8 for i in range(9))]; N_ = lambda a, p: (lambda n_: n_ if n_.y < 0 else -n_)((B(a+.01, p)-B(a-.01, p)).cross(B(a, p+.01)-B(a, p-.01)).normalized()); a40_wheat(mb, [B(*q) for q in Q], [N_(*q) for q in Q], '#F0E2C2', 1.0, 7, '#E6D3AA')
    prop(mb, 'toy', 'a40_carretto', a40_cart, -.80, -.66, .436, 205)
    [prop(mb, 'tankard', 'a40_tazza%d' % i, lambda m, Q, c=c: a40_mug(m, c), x, y, .436, a) for i, (x, y, c, a) in enumerate(((.76, -.68, '#5E7896', 40), (.88, -.70, '#EFE0BC', 200)))]
    return mb
def a40_mug(m, c):
    """Tazza di coccio col fondo di tisana."""
    turn(m, [(0, .003, .5), (.036, 0, .7), (.044, .012, .95), (.046, .080, 1.05), (.042, .083, .95), (.038, .060, .5), (0, .058, .5)], c, reg=PLASTER, n=22, sm=1); turn(m, [(.039, .062, .9), (0, .063, 1)], '#8A5A2E', reg=PLASTER, n=18); tube(m, [(.044, 0, .070), (.070, 0, .070), (.076, 0, .046), (.062, 0, .024), (.044, 0, .022)], .0065, col=c, n=6, reg=PLASTER)
def p_a40_night(R):
    """Il ceppo accanto al letto: la lanterna, e la candela che sveglia: ogni spillo segna un'ora, quando la cera lo lascia cadere suona sul piattino."""
    mb = MB(); turn(mb, [(0, .47, .5), (.24, .47, .7), (.25, .485, .95), (.245, .515, 1.05), (0, .52, 1)], '#8A5F3C', reg=W_PAINT[1], n=30); [rod(mb, (.10*math.cos(a), .10*math.sin(a), .48), (.21*math.cos(a), .21*math.sin(a), 0), .026, '#7A5238', .021, 10, W_PAINT[1]) for a in (.5, 2.6, 4.7)]; [seg(mb, R, (.155*math.cos(a), .155*math.sin(a), .24), (.155*math.cos(a+2.094), .155*math.sin(a+2.094), .24), (.024, .024), '#7A5238', .005) for a in (.5, 2.594, 4.689)]
    lantern_on(mb, R, -.09, .10, .520, .80); prop(mb, 'keepsake', 'a40_sveglia', a40_clock, .09, -.08, .520, 20); return mb
def a40_clock(m, Q):
    turn(m, [(0, 0, .6), (.055, 0, .7), (.095, .010, 1), (.100, .017, 1.05), (.092, .016, .85), (.050, .006, .8), (0, .006, .9)], BRASS, reg=PLASTER, n=30, sm=1); turn(m, [(0, .006, .6), (.030, .006, .7), (.031, .022, 1), (.024, .026, .9)], BRASS, reg=PLASTER, n=20); o = getattr(m, 'cls', None); m.cls = WAX
    turn(m, [(.020, .020, .8), (.0205, .150, 1.05), (.0185, .153, 1.05), (.010, .149, .9), (0, .148, .85)], '#EFDDA6', reg=PLASTER, n=20); [tube(m, [(.020*math.cos(a), .020*math.sin(a), .150), (.0225*math.cos(a), .0225*math.sin(a), .150-h*.5), (.0225*math.cos(a), .0225*math.sin(a), .150-h)], .0045, .0055, '#EFDDA6', 6, PLASTER, 2) for a, h in ((.6, .035), (2.8, .055), (4.6, .025))]; m.cls = o; rod(m, (0, 0, .146), (.002, 0, .160), .0018, '#2E2622', n=5)
    for i in range(4): a = -1.57+.35*(i % 2); z = .048+.026*i; d = Vector((math.cos(a), math.sin(a), 0)); rod(m, d*.017+Vector((0, 0, z)), d*.044+Vector((0, 0, z)), .0014, STEEL, n=5); soft(m, tuple(d*.045+Vector((0, 0, z-.004))), (.008, .008, .008), '#B4472E', 2, 0, 7, 5)
    rod(m, (.045, -.050, .0115), (.070, -.030, .014), .0014, STEEL, n=5); soft(m, (.045, -.050, .008), (.008, .008, .008), '#B4472E', 2, 0, 7, 5)
def p_a40_salt_dough(R, w=1.55):
    """Festone di pasta di sale fatto coi ritagli dell'impasto: soli, lune, cuori e pesci d'aria dipinti, uno piu' storto dell'altro."""
    mb = MB(); f = lambda t: Vector((w*(t-.5), -.055, -.20*(1-(2*t-1)**2))); tube(mb, [f(i/20) for i in range(21)], .0055, col='#B4472E', n=5, reg=PLASTER, k=1); [soft(mb, tuple(f(t)+Vector((0, .02, -.03))), (.05, .05, .05), OAK, 2, 0, 9, 6) for t in (0, 1)]
    for i in range(8):
        p = f((i+.6)/8.2); c = ('#D9A23A', '#EFE0BC', '#B4472E', '#5E7896')[i % 4]; k = i % 4; z = -.085-.02*(i % 2); tube(mb, [p, p+Vector((0, -.004, z+.05))], .0028, col='#E2CFA0', n=4, reg=PLASTER, k=1)
        with evh_face(mb, p.x, -.058, p.z+z, R.uniform(-12, 12)):
            if k == 0: soft(mb, (0, 0, -.007), (.066, .066, .018), c, 2.4, .03, 16, 6); [soft(mb, (.045*math.cos(a), .045*math.sin(a), -.005), (.026, .026, .013), '#E8BE5C', 2, .05, 8, 5) for a in (.785*q for q in range(8))]
            elif k == 1: [soft(mb, (.036*math.cos(a), .036*math.sin(a), -.006), (.016+.020*math.sin((a-.9)/4.5*math.pi), .016+.020*math.sin((a-.9)/4.5*math.pi), .015), c, 2.2, .02, 9, 5) for a in (.9+.375*q for q in range(1, 12))]
            elif k == 2: tube(mb, [(.040*math.sin(t)**3, .034*(1.1*math.cos(t)-.42*math.cos(2*t)-.17*math.cos(3*t)-.07*math.cos(4*t)), 0) for t in (6.2832*q/18 for q in range(19))], .0095, col=c, n=7, reg=PLASTER, k=1); soft(mb, (0, .0, -.006), (.052, .046, .014), c, 2.2, .03, 14, 6)
            else: [soft(mb, (.030*math.cos(a), .030*math.sin(a), -.006), (.040, .040, .015), c, 2.2, .03, 10, 5) for a in (1.257*q+.31 for q in range(5))]; soft(mb, (0, 0, -.002), (.030, .030, .016), '#EFE0BC', 2, .03, 10, 5)
    return mb
def a40_wedding(m, Q):
    """Il pane delle nozze, seccato e tenuto: una treccia chiusa a corona con le spighe e il nastro sbiadito. Appeso, guarda verso -Y; base a z = 0."""
    r = .125; zc = .175
    for i in range(22): a = 6.2832*i/22; b = 1 if i % 2 else -1; o = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))); q = o*(r+.012*b)+Vector((0, -.030, zc)); m_ = m.M.copy(); m.M = m_ @ Matrix.Translation(q) @ Matrix(((t+o*.55*b).normalized(), (o-t*.55*b).normalized(), (t+o*.55*b).normalized().cross((o-t*.55*b).normalized()))).transposed().to_4x4(); soft(m, (0, 0, -.026), (.098, .050, .052), ('#C98A3E', '#BE7C34')[i % 2], 2.1, .02, 12, 7); m.M = m_
    for s_ in (-1, 1): a40_wheat(m, [Vector((s_*x, -.060, z)) for x, z in ((.012, .035), (.045, .040), (.085, .070), (.112, .115))], [Vector((0, -1, 0))]*4, '#E6BE5C', .40, 5, '#C9A850'); tube(m, [(s_*.008, -.066, .040), (s_*.040, -.072, .020), (s_*.052, -.066, .0)], .007, .004, '#B8705E', 6, PLASTER, 3)
    soft(m, (0, -.074, .028), (.030, .022, .026), '#B8705E', 2.4, .04, 10, 6); tube(m, [(-.03, -.02, zc+r), (0, -.012, zc+r+.07), (.03, -.02, zc+r)], .004, col='#B8705E', n=5, reg=PLASTER, k=3)
def p_a40_wedding(R): mb = MB(); rod(mb, (0, .01, .365), (0, -.035, .375), .006, IRONC, n=7); prop(mb, 'keepsake', 'a40_nozze', a40_wedding, 0, 0, 0); return mb
def p_a40_clogs(R):
    """Gli zoccoli infarinati, grandi e piccoli, sotto i grembiuli: si lasciano appena si esce dalla botola."""
    mb = MB(); box(mb, R, (0, -.16, .035), (.86, .30, .030), '#94663F', 0, bev=.008); [box(mb, R, (s_*.36, -.16, .012), (.05, .28, .024), '#7E5638', 1, bev=.005) for s_ in (-1, 1)]
    for i, (x, s_, c) in enumerate(((-.27, 1., '#B98A56'), (.03, .92, '#A87444'), (.29, .62, '#B4472E'))): prop(mb, 'boots', 'a40_zoccoli%d' % i, lambda m, Q, s_=s_, c=c: a40_clog_pair(m, s_, c), x, -.15, .050, (4, -6, 10)[i])
    return mb
def a40_clog_pair(m, s, c):
    for q in (-1, 1):
        with put(m, q*.058*s, 0, 0, q*3, s=s):
            soft(m, (0, 0, 0), (.095, .27, .075), c, 3., .02, 18, 8, W_PAINT[1]); soft(m, (0, -.060, .018), (.094, .15, .092), c, 2.4, .02, 18, 9, W_PAINT[1]); soft(m, (0, -.125, .035), (.050, .060, .045), c, 2., .02, 12, 7, W_PAINT[1]); turn(m, [(.036, 0, .7), (0, .002, .35)], '#3E2A20', (0, .052, .0755), PLASTER, 16); soft(m, (0, -.05, .090), (.05, .06, .024), '#F2EAD8', 2, .1, 9, 5)
def p_a40_rocker(R):
    """La sedia a dondolo col plaid buttato sullo schienale: il posto di chi aspetta che la bambina si addormenti."""
    with a40_with(towel=lambda *a, **q: None): mb = p_rocking_chair(R)
    P = [Vector(p) for p in ((0, .315, .80), (0, .345, .96), (0, .380, 1.12), (0, .425, 1.185), (0, .470, 1.12), (0, .490, .90), (0, .485, .62))]; k = len(P)-1
    def f(u, v): j = min(k-1, int(v*k)); p = P[j].lerp(P[j+1], v*k-j); return p+Vector((-.04+(u-.5)*(.40+.05*v)+.02*math.sin(v*5), .012*math.sin(u*15)*max(0, v-.5)*2, .03*(u-.5)*(1 if v > .5 else -1)))
    C_ = ('#D9A23A', '#5E7896', '#EFE0BC'); [sheet_cell(mb, f, i/5, (i+1)/5, j/9, (j+1)/9, C_[(i+j) % 3] if (i+j) % 2 else C_[2], .007) for i in range(5) for j in range(9)]
    for i in range(11): q = f((i+.5)/11, 1); tube(mb, [q, q+Vector((.004*(i % 3-1), .004, -.055))], .0045, .003, C_[i % 3], 4, PLASTER, 1)
    return mb
def p_a40_rug(R, rx, ry, base=p_rug_oval):
    """Il tappeto intrecciato, tirato verso il camino: le pantofole restano sul legno."""
    mb = MB(); merge(mb, base(R, rx, ry), .30, .24); return mb
def p_a40_village(R):
    """Il gioco lasciato a meta' sul tappeto: le case tonde del villaggio in legno, in cerchio attorno al forno, e una ancora da mettere in piedi."""
    mb = MB(); W_ = ('#EFE0BC', '#E6D3AA', '#DDC79A'); T_ = ('#D9A23A', '#B4472E', '#5E7896', '#D9A23A', '#6E8450')
    def casa(x, y, s, w, t, rx=0, ry=0, z=.022):
        with put(mb, x, y, z, rx, ry, 0, s): turn(mb, [(0, 0, .6), (.048, 0, .7), (.050, .006, .95), (.046, .058, 1), (0, .060, .9)], w, reg=PLASTER, n=18); turn(mb, [(.040, .056, .7), (.066, .060, .9), (.066, .067, 1), (.030, .108, 1), (.008, .132, 1.05), (0, .134, 1.05)], t, reg=PLASTER, n=18); box(mb, R, (0, -.047, .021), (.024, .010, .040), '#7E5638', 2, bev=.003)
    for i in range(5): a = .5+1.05*i; casa(.21*math.cos(a), .19*math.sin(a), (1.15, .95, 1.25, 1., 1.1)[i], W_[i % 3], T_[i])
    casa(.0, .0, 1.5, '#C2764E', '#B4472E'); casa(-.16, -.30, 1.05, W_[1], T_[2], 90, 0, .075)
    for x, y, h in ((.10, .30, .11), (.33, .12, .09), (.36, -.06, .12), (-.30, .10, .10)): turn(mb, [(0, 0, .6), (.012, 0, .7), (.012, .022, .8), (.034, .024, .85), (.020, h*.7, 1), (0, h, 1.05)], '#6E8450', (x, y, .022), PLASTER, 12)
    return mb
def p_a40_wall_shelf(R, w=1.30):
    """Mensola azzurra come il letto: coperte piegate, il vaso con la lavanda, il cesto del rammendo. Ai pioli il cappello di paglia e la borsa del mercato."""
    mb = MB(); blu = '#5E7896'; cr = '#EFE0BC'
    for z, d in ((0, .27), (.40, .20)): box(mb, R, (0, -d/2, z), (w, d, .032), blu, 0, bev=.008); a40_slab(mb, (0, -d-.001, z), (w-.03, .006, .010), cr)
    for sx in (-1, 1): cut = [(-.02, -.20), (-.02, .44), (-.19, .40), (-.13, .22), (-.25, .0), (-.10, -.08)]; o = mb.M.copy(); mb.M = o @ Matrix.Translation((sx*(w/2-.05), 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z'); cut_shape(mb, cut, -.014, .014, blu); mb.M = o @ Matrix.Translation((sx*(w/2-.05), 0, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'); cut_shape(mb, [(-x, z) for x, z in cut][::-1], -.014, .014, blu); mb.M = o
    folded(mb, R, -.38, -.14, .016, .32, .20, 4, ('#EFE4CC', '#D9A23A', '#5E7896', '#B4472E')); folded(mb, R, .02, -.14, .016, .26, .19, 3, ('#6E8450', '#EFE4CC', '#C9693A'))
    with put(mb, .37, -.145, .016, s=.50): merge(mb, a40_basket(R), 0, 0, 0)
    turn(mb, [(0, 0, .5), (.045, 0, .7), (.062, .05, 1), (.048, .10, 1), (.036, .125, .9), (.044, .145, 1.05), (.034, .143, .7), (.026, .11, .4)], '#C2764E', (-.36, -.10, .416), PLASTER, 22, sm=1)
    for i in range(15): a, q = 2.4*i, .018+.0055*i; p = Vector((-.36, -.10, .53)); t = p+Vector((q*math.cos(a)*1.3, q*math.sin(a)*.8, .19-.004*i)); tube(mb, [p, p.lerp(t, .5)+Vector((0, 0, .02)), t], .0032, .0025, '#8E9A5E', 4, PLASTER, 2); [soft(mb, tuple(p.lerp(t, k_)+Vector((0, 0, .004))), (.017, .017, .024), ('#8E7AA8', '#A08CBC')[i % 2], 2, 0, 6, 4) for k_ in (.86, .95, 1.03)]
    for x, h, c in ((-.10, .13, '#EFE0BC'), (.05, .16, '#6E8450'), (.20, .11, '#D9A23A')): jar(mb, x, -.10, .416, c, h, .048)
    soft(mb, (.42, -.10, .416), (.16, .10, .06), '#B4472E', 3, .05, 14, 6); soft(mb, (.42, -.10, .468), (.13, .08, .05), '#EFE4CC', 3, .05, 14, 6)
    [tube(mb, [(x, .0, -.13), (x, -.075, -.125), (x, -.10, -.09)], .012, .010, OAK, 8, W_PAINT[1]) for x in (-.40, -.05, .32)]
    with a40_fr(mb, (-.40, -.052, -.27), (1, 0, 0), (0, -1, .10)): turn(mb, [(.200, .0, .8), (.202, .008, 1), (.110, .016, .95), (.100, .030, .9), (.092, .085, 1), (.060, .105, 1.05), (0, .110, 1.05)], '#E2BC6A', reg=THATCH, n=30, sm=1, rep=3); turn(mb, [(.108, .018, .8), (.105, .042, 1), (.100, .044, .9)], '#B4472E', reg=PLASTER, n=28)
    post_bag(mb, R, .32, -.09, -.93, .95, '#8A5630', 0, True); return mb
def a40_small_tools(m, Q):
    """Gli attrezzi a misura di bambina, copie in piccolo di quelli della bottega: la pala da forno e il matterello, appesi a un laccio."""
    box(m, Q, (-.045, -.012, .30), (.022, .016, .38), '#B98A56', 2, bev=.004); cut_shape(m, [(-.105, .02), (-.085, -.03), (-.005, -.03), (.015, .02), (.010, .10), (-.030, .135), (-.060, .135), (-.100, .10)], -.024, .016, '#CFA468')
    with put(m, .065, -.034, .13): turn(m, [(0, -.03, .7), (.012, -.028, .9), (.014, .0, 1), (.009, .026, .8), (.026, .034, .95), (.028, .12, 1), (.026, .206, .95), (.009, .214, .8), (.014, .24, 1), (.012, .268, .9), (0, .27, .9)], '#A87444', reg=W_PAINT[1], n=16)
    for x, z, c in ((-.045, .485, '#B4472E'), (.065, .395, '#5E7896')): tube(m, [(x-.010, -.02, z-.01), (x*.6, -.022, .55), (0, -.026, .60), (x*.7, -.026, .55), (x+.010, -.02, z-.01)], .0045, col=c, n=5, reg=PLASTER, k=3)
def p_a40_small_tools(R): mb = MB(); tube(mb, [(0, .03, .59), (0, -.03, .592), (0, -.045, .612)], .009, .008, IRONC, 8, PLASTER); prop(mb, 'tool', 'a40_attrezzini', a40_small_tools, 0, 0, 0); return mb
def p_a40_wool(R):
    """Bastone con le matasse messe ad asciugare e lo scialle dei giorni di vento."""
    mb = MB(); w = 1.10; rod(mb, (-w/2, -.10, 0), (w/2, -.10, 0), .017, '#8A5F3C', n=10, reg=W_PAINT[1]); [tube(mb, [(sx*(w/2-.10), 0, .05), (sx*(w/2-.10), -.09, .04), (sx*(w/2-.10), -.125, -.005), (sx*(w/2-.10), -.10, -.03)], .010, .009, IRONC, 7) for sx in (-1, 1)]
    for x, c, L in ((-.33, '#D9A23A', .40), (-.21, '#B4472E', .36), (-.09, '#5E7896', .42), (.02, '#EFE0BC', .34)):
        for j in range(5): q = (j-2)*.011; tube(mb, [(x+q, -.122, -L*.45), (x+q*.8, -.118, .0), (x+q*.8, -.10, .022), (x+q*.8, -.080, .0), (x+q, -.078, -L*.45), (x+q*1.2, -.085, -L), (x+q*1.2, -.115, -L), (x+q, -.122, -L*.45)], .0095, col=c, n=6, reg=PLASTER, k=2)
        tube(mb, [(x-.034, -.10, -L*.72), (x, -.142, -L*.72), (x+.034, -.10, -L*.72)], .008, col='#8A5F3C', n=5, reg=PLASTER, k=3)
    with put(mb, .29, -.10, .018): drape(mb, .32, .66, '#C9693A', 0, -.02, 4, .026, 5)
    return mb
def p_a40_towel(R):
    """Il panno di casa asciuga al suo pertichino, a un passo e mezzo dal fuoco."""
    mb = MB(); box(mb, R, (0, -.015, 0), (.50, .028, .08), '#7E5638', bev=.008); [seg(mb, R, (s_*.21, -.02, 0), (s_*.21, -.14, .02), (.028, .032), '#7E5638', .006) for s_ in (-1, 1)]; rod(mb, (-.25, -.13, .02), (.25, -.13, .02), .013, '#B98A56', n=8, reg=W_PAINT[1])
    with put(mb, .01, -.13, .036): towel(mb, .33, .40, CREAM, over=.02)
    return mb
a40_swap('bakery_loft', p_brick_hearth=None, p_nightstand=None, p_clothes_rail=None, p_proof_shelf=None, p_rocking_chair=None, p_stool=None, p_table=None, plant=None, jar=None, bed=None, p_basket=None, p_trunk=None, p_wall_lantern=None, p_rug_oval=p_a40_rug)
@enrich('bakery_loft')
def _(rm, R, F):
    with a40_with(towel=None): m = p_brick_hearth(R, 2.9)
    a40_on(rm, p_a40_towel(R), 63, .02, 1.22, solid=False); a40_on(rm, m, 86, .14); a40_on(rm, p_a40_shoulders(R), 86, .10); a40_on(rm, p_a40_box_bed(R), 144, .20); a40_on(rm, p_a40_night(R), 116, .36)
    a40_on(rm, p_a40_madia_bed(R), 34, .52); a40_on(rm, p_a40_salt_dough(R), 34, .05, 1.62, solid=False); a40_on(rm, p_a40_wedding(R), 111, .03, 1.28, solid=False)
    a40_on(rm, p_trunk(R, .92, .54, .60, '#A8432F', IRONC, BRASS), 5, .40); a40_on(rm, p_clothes_rail(R, ((-.60, .34, .78, CREAM, None), (-.18, .32, .82, '#D3A03C', None), (.24, .36, .80, '#A8432F', '#5E4030'), (.64, .26, .54, '#5E7896', '#D9A23A'))), 5, .02, 1.64, solid=False)
    a40_on(rm, p_washstand(R), 243, .32); a40_on(rm, p_a40_aprons(R), 218, .03, 1.58, solid=False); a40_on(rm, p_a40_clogs(R), 218, .03, 0, solid=False)
    a40_on(rm, p_a40_wall_shelf(R), 194, .03, 1.16, solid=False); a40_on(rm, p_a40_small_tools(R), 180, .14, .92, solid=False); a40_on(rm, p_a40_wool(R), 321, .03, 1.62, solid=False)
    place_at(rm, p_a40_rocker(R), 1.42, 1.18, -146); place_at(rm, p_a40_village(R), .42, -.22, 20, 0, 'Base', False)
    a40_on(rm, yarn_basket(R, .20), 328, .24, solid=.6); [soft(rm.g['Base'], (-.95+.16*i, -1.02+.03*i, z), (w, l, .012), c, 2.4, 0, 14, 5) for i in range(2) for z, w, l, c in ((.050, .076, .130, '#EFE0BC'), (.055, .054, .104, '#4A2A20'))]
    for d in (231, 340): a40_on(rm, p_wall_lantern(R), d, .02, 1.60, solid=False)
    a40_lamp(rm, 0, 86, 1.95, .50, .50); a40_lamp(rm, 1, 110, 2.80, 1.10, .36)                                        # il fuoco e la candela stanno un passo dal muro, per non bruciare mattoni e intonaco
    for d, e in ((231, .95), (340, .80)): warm_at(rm, 2.65*math.cos(math.radians(d)), 2.65*math.sin(math.radians(d)), 1.42, '#FFB45E', e, 3.4)
