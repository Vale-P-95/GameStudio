"""Case su palafitte di Stillmere, seconda parte (D-055, zero crediti), dai concept stillmere-interni-21 e 22: casa-barca con bottega,
cantiere delle barche, sala dei barcaioli, casa della nonna. Usa il guscio e i pezzi di hollow_plains_interiors_9.py."""
TARW, SALT = ('#54443A', '#5E4C40', '#4C3E36', '#66544A'), ('#A3937C', '#B0A28C', '#978870', '#BBAE98', '#8E8068')
PAINTED = ('#4F9486', '#B8503A', '#E0D6BE', '#6E98B0', '#A89A84', '#E6DCC6', '#5E8E96', '#C4604A', '#8E8068')
def candlestick(mb, R, x, y, z, h=.16):
    turn(mb, [(0, 0, .6), (.050, 0, .8), (.052, .008, 1), (.012, .020, .9), (.010, .055, 1), (.024, .062, 1), (.020, .072, .8), (0, .072, .8)], BRASS, (x, y, z), n=20); candle(mb, R, x, y, z+.066, h)
def pan_scale(mb, R, x, y, z, a=0):
    """Bilancia a due piatti d'ottone."""
    with put(mb, x, y, z, a):
        box(mb, R, (0, 0, .02), (.26, .13, .04), '#6E4630', bev=.010); turn(mb, [(.022, .04, .8), (.012, .07, 1), (.010, .28, 1), (.018, .30, 1), (0, .32, 1)], BRASS, n=14); tube(mb, [(-.19, 0, .285), (0, 0, .30), (.19, 0, .265)], .007, col=BRASS, n=7, reg=PLASTER)
        for sx, dz in ((-1, 0), (1, -.02)): zz = .15+dz; [tube(mb, [(sx*.19, 0, .275+dz*.8), (sx*.19+.06*math.cos(q), .06*math.sin(q), zz)], .0025, col=BRASS, n=4, reg=PLASTER, k=1) for q in (0, 2.09, 4.19)]; turn(mb, [(0, zz-.016, .7), (.045, zz-.013, .8), (.068, zz, 1), (.062, zz, .9), (0, zz-.010, .7)], BRASS, (sx*.19, 0, 0), n=22)
        [soft(mb, (.19+dx, dy, .125), (.030, .030, .028), '#B8503A', 2, .1, 8, 6) for dx, dy in ((-.02, 0), (.02, .01), (0, -.02))]
def striped_curtain(mb, R, w, h, cols=('#3F8A86', '#EADFC6'), k=9, y=0.):
    """Tenda a righe larghe, pieghe profonde, appesa ad anelli."""
    n = k*8; f = lambda u, v: Vector((w*(u-.5), y-.045*math.sin(u*k*6.2832*.5)*(.6+.4*(1-v))-.012*math.sin(u*31+v*4), -h*(1-v)))
    c = [hx(q) for q in cols]; [sheet(mb, f, n, 12, PLASTER, lambda u, v: tuple(q*(.82+.18*math.sin(u*k*3.1416+1.)) for q in c[int(min(k-1e-3, u*k)) % len(c)]), lambda u, v: (tri_wave(u*2), v*.8), flip=fl) for fl in (False, True)]
    [ring_rod(mb, (w*((i+.5)/k-.5), y, .022), .024, .005, BRASS, 14, 'x') for i in range(k)]
def oar(mb, R, p, q, col='#B08A5A', tip='#4F9486', w=.15):
    """Remo: manico tondo e pala dipinta. p = impugnatura, q = punta della pala."""
    p, q = Vector(p), Vector(q); d = (q-p).normalized(); L = (q-p).length; m = p+d*(L-.62); rod(mb, p, m, .020, col, .022, 9, W_PAINT[1]); rod(mb, p-d*.02, p+d*.13, .024, tuple_hex(col, .8), n=9, reg=W_PAINT[1]); a = d.cross(Vector((0, 1, 0))); a = (a if a.length > .2 else d.cross(Vector((1, 0, 0)))).normalized(); b = a.cross(d); S_ = ((0, .022), (.10, w*.36), (.30, w*.50), (.52, w*.48), (.62, w*.36))
    for t0, t1, c in ((0, 2, col), (2, 4, tip)):
        V, F_, U = [], [], []
        for t, k in S_[t0:t1+1]:
            for u, v in ((-k, 0), (0, .016), (k, 0), (0, -.016)): V.append(m+d*t+a*u+b*v); U.append(uv(W_PAINT[1], .1+t, .5+u*2))
        for i in range(2): F_ += [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for j in range(4)]
        with tint(mb, c): mb.add(V, F_+([(8, 9, 10, 11)] if t0 else [])+([f[::-1] for f in ()]), U, [.94, 1.04, .94, .9]*3, smooth=False)
def p_oar_rack(R, k=5, L=2.1):
    mb = MB(); w = .22*k+.1; [box(mb, R, (0, -.14, z), (w, .10, .06), '#7E5E42', 0, bev=.012) for z in (.55, 1.40)]; [box(mb, R, (s_*(w/2-.03), -.08, .85), (.06, .10, 1.7), '#7E5E42', 2, bev=.012) for s_ in (-1, 1)]
    for i in range(k): x = -w/2+.16+.22*i; oar(mb, R, (x+.02, -.17, L*R.uniform(.96, 1.05)), (x, -.36, .03), R.choice(('#B08A5A', '#A07C50', '#BE9868')), ('#5E94A8', '#4F9486', '#B8503A', '#E0D6BE', '#5E94A8')[i % 5])
    return mb
def glass_float(mb, R, z, r=.17, col='#4E9A78'):
    """Galleggiante di vetro in una rete di corda, con il lume dentro: verde bottiglia, luce che cresce verso il cuore."""
    c = hx(col, 1., 1.); n, m = 20, 12
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(r*math.sin(math.pi*j/m)*math.cos(6.2832*i/n), r*math.sin(math.pi*j/m)*math.sin(6.2832*i/n), z-r*math.cos(math.pi*j/m)) for j in range(m+1) for i in range(n)], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*(m+1)), [tuple(min(1, q*g+w_) for q in c) for j in range(m+1) for i in range(n) for g, w_ in ((lerp(.50, 1.25, math.exp(-((j/m-.38)/.24)**2)), .30*math.exp(-((j/m-.36)/.13)**2)),)])
    for i in range(10):
        for s_ in (-1, 1): tube(mb, [(r*1.03*math.sin(math.pi*t)*math.cos(.628*i+s_*1.5*t), r*1.03*math.sin(math.pi*t)*math.sin(.628*i+s_*1.5*t), z-r*1.03*math.cos(math.pi*t)) for t in (q/8 for q in range(9))], .0062, col=ROPE, n=5, reg=PLASTER, k=1)
    ring_rod(mb, (0, 0, z+r*1.03), .028, .009, ROPE, 14)
def p_glass_float(R, drop=.6, r=.17, col='#4E9A78'):
    mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop)], .011, col=ROPE, n=6, reg=PLASTER, k=1); glass_float(mb, R, -drop-r, r, col); mb.hung = True; return mb
def bent_rib(mb, R, x, y, w, h, col='#D9B070'):
    P = [(x+w/2*math.cos(math.pi*i/8), y, .02+h*math.sin(math.pi*i/8)) for i in range(9)]; [seg(mb, R, a, b, (.045, .030), col, .006) for a, b in zip(P, P[1:])]
# ---------- casa-barca
def hull_y(z, x, Y, H, X): t = min(1, abs(x)/(X*1.06)); return (Y*(1-.46*t**3.0))*max(0., 1-(z/(H*(1+.10*t*t)))**2.6)**.62
def hull_in(rm, R, X, Y, H, col=TARW, rib='#C49A62', keel='#8A5E3A'):
    """Scafo rovesciato visto da dentro: corsi sovrapposti, ordinate curve chiare, chiglia in alto, paratie alle due teste."""
    N = 11; Z = lambda q: H*math.sin(q*math.pi/2)**.92; nu = 26
    for sg in (1, -1):
        for j in range(N):
            for part in range(3):                                                                   # fianco davanti basso = WallFront, il resto davanti e' soffitto
                x0, x1 = lerp(-X, X, part/3)-.01, lerp(-X, X, (part+1)/3)+.01; g = 'WallBack' if sg > 0 else ('WallFront' if j < 5 else 'Ceiling'); m = rm.g[g]; q0, q1 = j/N, (j+1.10)/N
                def f(u, v, x0=x0, x1=x1, q0=q0, q1=q1): x = lerp(x0, x1, u); z = min(H*(1+.10*(x/X)**2)*.999, Z(min(1, lerp(q0, q1, v)))*(1+.10*(x/X)**2)); return Vector((x, sg*max(0., hull_y(z, x, Y, H, X)-.030*(1-v)), z))
                with tint(m, R.choice(col)): sheet(m, f, 9, 2, W_PAINT[1], lambda u, v: lerp(1., .66, v), lambda u, v: (tri_wave(u*1.0+j*.37+part*.5), .08+.8*v), flip=sg < 0)
        for x in [lerp(-X+.18, X-.18, i/9) for i in range(10)]:                                       # ordinate
            P = [Vector((x, sg*(hull_y(z, x, Y, H, X)-.055), z)) for z in (Z(q)*(1+.10*(x/X)**2)*.985 for q in (0, .12, .24, .36, .48, .60, .72, .84, .95))]
            for i, (a, b) in enumerate(zip(P, P[1:])): m = rm.g['WallBack' if sg > 0 else ('WallFront' if i < 4 else 'Ceiling')]; seg(m, R, a-(b-a)*.04, b+(b-a)*.04, (.070, .085), rib, .012)
        for q, w_ in ((.30, .08), (.62, .07)):                                                        # correnti lungo lo scafo
            m = rm.g['WallBack' if sg > 0 else ('WallFront' if q < .4 else 'Ceiling')]; P = [Vector((x, sg*(hull_y(z, x, Y, H, X)-.115), z)) for x in (lerp(-X, X, i/8) for i in range(9)) for z in (Z(q)*(1+.10*(x/X)**2),)]; [seg(m, R, a, b, (w_, .035), tuple_hex(rib, .84), .008) for a, b in zip(P, P[1:])]
    m = rm.g['WallBack']; P = [Vector((x, 0, H*(1+.10*(x/X)**2)-.06)) for x in (lerp(-X-.2, X+.2, i/8) for i in range(9))]; [seg(m, R, a-(b-a)*.05, b+(b-a)*.05, (.20, .22), keel, .02) for a, b in zip(P, P[1:])]
    for g, sx in (('WallLeft', -1), ('WallRight', 1)):
        m = rm.g[g]; k = 15; x = sx*(X+.02); zt = H*1.10
        for i in range(k):
            half = hull_y(0, X, Y, H, X); top = lambda y: zt*max(0., 1-min(1, abs(y)/half)**(1/.62))**(1/2.6); y0, y1 = lerp(-half, half, i/k), lerp(-half, half, (i+1)/k); e = .004; V = [(x, y0+e, 0), (x, y1-e, 0), (x, y1-e, top(y1)), (x, y0+e, top(y0))]
            with tint(m, R.choice(col)): quad(m, V if sx < 0 else V[::-1], W_PAINT[1], R.uniform(.86, 1.), [(0, .1), (0, .9), (top(y1)/3.6, .9), (top(y0)/3.6, .1)] if sx < 0 else [(top(y0)/3.6, .1), (top(y1)/3.6, .9), (0, .9), (0, .1)])
            box(m, R, (x+sx*.03, (y0+y1)/2, .9), (.02, (y1-y0)+.02, 1.8), '#3A302A', 2, bev=.002) if .15*k < i < .85*k else None
        for z in (.55, 1.55, 2.4): yb = hull_y(z, X, Y, H, X); box(m, R, (x-sx*.05, 0, z), (.07, 2*yb+.08, .11), tuple_hex(rib, .84), 1, bev=.014)
        P = [Vector((x-sx*.06, 0, z)) for z in (0, 1.1, 2.2, zt-.05)]; [seg(m, R, a, b, (.15, .13), keel, .02) for a, b in zip(P, P[1:])]
def p_hull_shelves(R, Y, H, X, x0, w=2.1, lv=((.80, 'pots'), (1.26, 'bottles'), (1.66, 'mix'))):
    """Mensole che seguono la curva dello scafo: ognuna rientra quanto la parete alla sua quota. Origine al suolo sull'asse della stanza."""
    mb = MB(); fl = dict(pots=fill_pots(('#B8693E', '#6E93A8', '#D9CDB4', '#4F9486')), bottles=fill_bottles, mix=fill_pots(('#8E6E9A', '#D9A24A', '#6E8A4A', '#E0D6BE')))
    for z, k in lv:
        y = min(hull_y(z+.30, x, Y, H, X) for x in (x0-w/2, x0+w/2))-.10; d = .34 if z < 1 else .26
        box(mb, R, (0, y-d/2, z), (w, d, .045), '#9A7048', 0, bev=.012); box(mb, R, (0, y-d-.005, z+.045), (w, .018, .05), '#B88A58', 0, bev=.005)
        for s_ in (-1, 0, 1): yh = hull_y(z-.18, x0+s_*w*.46, Y, H, X)-.06; curve_seg(mb, R, (s_*w*.46, yh, z-.24), (s_*w*.46, y-.02, z-.16), (s_*w*.46, y-d*.85, z-.03), (.045, .05), '#7A5434')
        with put(mb, 0, y, z+.022): fl[k](mb, R, w-.12, 0)
    return mb
def p_boat_counter(R, L=2.5):
    """Banco di bottega ricavato da una barca su ceppi: coperta di assi e sopra la merce."""
    mb = MB(); h = .86
    with put(mb, 0, 0, .24): boat_hull(mb, R, L, .86, .56, ('#8A5A36', '#96643C', '#7E5030'), 2)
    for i in range(5): y = -.34+.17*i; q = L*(.44-.10*(abs(i-2)/2)**2); box(mb, R, (0, y, h-.02), (2*q, .163, .045), R.choice(('#B08656', '#A67C4E', '#BC9260')), 0, bev=.010)
    for x in (-L*.28, L*.28): [box(mb, R, (x, s_*.26, .19), (.16, .12, .40), '#7A5638', 2, Matrix.Rotation(-s_*.22, 4, 'X'), .018) for s_ in (-1, 1)]; box(mb, R, (x, 0, .10), (.18, .80, .10), '#6E4E34', 1, bev=.018)
    pan_scale(mb, R, -.72, .04, h, 12); candlestick(mb, R, -.46, -.20, h, .15); candlestick(mb, R, .42, .20, h, .13)
    for i, c in enumerate(('#C9862E', '#B8503A', '#6E8A3E', '#8E6E9A', '#D9A24A')): pickles(mb, R, -.26+.135*i, .12-.05*(i % 2), h, c, .17, .052)
    turn(mb, [(0, 0, .6), (.055, 0, .8), (.085, .07, 1), (.070, .15, 1), (.040, .19, .9), (.058, .235, 1), (.050, .235, .8), (0, .19, .5)], '#B07A3E', (.56, .02, h), n=24); tube(mb, [(.62, .02, h+.20), (.68, .02, h+.15), (.64, .02, h+.07)], .009, col='#B07A3E', n=7, reg=PLASTER)
    reed_basket(mb, R, 'bowl', .80, -.06, h, 1.05); [soft(mb, (.80+.075*math.cos(a), -.06+.075*math.sin(a), h+.06+.02*(i % 2)), (.075, .075, .070), R.choice(('#B8402E', '#C9832E')), 2, .04, 12, 9) for i, a in enumerate((0, 1.25, 2.5, 3.77, 5.0))]; soft(mb, (.80, -.06, h+.10), (.075, .075, .07), '#B8402E', 2, .04, 12, 9)
    [turn(mb, [(0, 0, .7), (.016, 0, .9), (.018, .006, 1), (0, .007, 1)], BRASS, (x, y, h+.004), n=12) for x, y in ((-.06, -.18), (-.02, -.21), (.03, -.16), (.08, -.22))]; [soft(mb, (x, y, h), (.055, .065, .022), c, 2, .1, 10, 6) for x, y, c in ((.20, -.20, '#E6D2B4'), (.29, -.16, '#D9B8A0'), (.25, -.26, '#EADFC6'))]
    return mb
def p_stick_barrel(R):
    mb = MB(); barrel(mb, R, .25, .58, '#3E2E22', '#94683E')
    for i in range(9): a = 2.4*i; q = .05+.016*i; h = R.uniform(.95, 1.25); p, e = Vector((q*.5*math.cos(a), q*.5*math.sin(a), .25)), Vector((q*1.55*math.cos(a), q*1.55*math.sin(a), h)); pole(mb, R, p, e, .017, R.choice(('#8A5E3A', '#6E4A30', '#A87E50')), .10, .014); (soft(mb, e, (.055, .055, .055), R.choice(('#4F9486', '#B8503A', '#6E4A30')), 2, .05, 12, 9) if i % 3 else tube(mb, [e, e+Vector((0, 0, .06)), e+Vector((.06, 0, .10)), e+Vector((.11, 0, .05))], .014, col='#6E4A30', n=7, reg=W_PAINT[1]))
    return mb
def marsh_boat_house(R):
    rm = Room('marsh_boat_house'); X, Y, H = 3.2, 1.95, 3.15; dk = lambda *c: tuple(c); marsh_deck(rm, R, X, Y, ('#8A6A4A', '#967456', '#7E6042', '#A07E5C'), ('#6E9AA0', '#7E8C98')); hull_in(rm, R, X, Y, H); rm.box((-X-.3, -Y-.3, -.2), (X+.3, Y+.3, 0)); rm.box((-X-.3, Y-.22, 0), (X+.3, Y+.3, H)); rm.box((-X-.3, -Y-.3, 0), (X+.3, -Y+.22, H)); [rm.box((min(s_*X, s_*(X+.3)), -Y, 0), (max(s_*X, s_*(X+.3)), Y, H)) for s_ in (-1, 1)]
    [rm.box((-X, min(s_*hull_y(z+.2, 0, Y, H, X), s_*Y), z), (X, max(s_*hull_y(z+.2, 0, Y, H, X), s_*Y), z+.4)) for z in (1.55, 1.95, 2.35, 2.75) for s_ in (-1, 1)]     # lo scafo stringe in alto: la telecamera resta dentro
    F = wall_frames(-X, X, -Y, Y); xd = .71; m = rm.g['WallFront']; yd = hull_y(2.05, xd, Y, H, X)-.06
    with put(m, xd+.72, -yd, 0, 180): door_in(m, R, .72, .96, 1.94, TEALP, False, '#7E5C3E'); [box(m, R, (.72+s_*.66, .16, 1.0), (.10, .46, 2.12), '#7E5C3E', 2, bev=.016) for s_ in (-1, 1)]; box(m, R, (.72, .14, 2.12), (1.50, .44, .12), '#8A6444', 0, bev=.018)
    m = rm.g['WallBack']; yw = hull_y(1.95, .1, Y, H, X)-.04
    with put(m, .10, yw, 0, 0):
        turn_y_at(m, (0, .13, 1.52), .37, .34, '#B08A4E'); [box(m, R, (.33*math.cos(a), -.075, 1.52+.33*math.sin(a)), (.045, .03, .045), BRASS, bev=.008) for a in (.4+1.047*i for i in range(6))]; round_window_in(m, R, 1.52, .27, BRASS)
    rm.put(p_hull_shelves(R, Y, H, X, -1.95, 2.0), -1.95, 0, 0, 0, 'WallBack', False); rm.put(p_boat_counter(R, 2.1), -1.92, -.28, 6); m = MB(); [reed_basket(m, R, k, x, y, 0, s) for k, x, y, s in (('hive', 0, 0, 1.5), ('bowl', .38, .05, 1.3), ('lid', .75, -.04, 1.4))]; rm.put(m, -2.65, 1.36, 0); rm.put(p_crate(R, .42, .30, None), -1.50, 1.34, 4)
    m = p_iron_stove(R, 2.05); rm.put(m, .98, 1.02, 0); rm.put(p_rocking_chair(R, '#3F8A86'), .12, 1.12, 30, solid=.8); m = MB(); weave_ = p_rug(R, 1.25, .85, ('#A8483A', '#D9B87A', '#4E8A8A', '#E2CC9A', '#A8483A')); rm.put(weave_, .72, .22, 6, .005, solid=False)
    yb = hull_y(.75, 2.6, Y, H, X)-.06; m = MB(); box(m, R, (0, -.42, .20), (1.75, .84, .36), '#7A5236', 0, bev=.018); [(box(m, R, (x, -.845, .20), (.74, .03, .25), '#9A6C44', 0, bev=.012), soft(m, (x, -.87, .20), (.05, .035, .035), BRASS, 2, 0, 9, 6)) for x in (-.42, .42)]; soft(m, (0, -.42, .36), (1.70, .80, .20), '#EFE4CC', 5, .02, 28, 8)
    with put(m, .10, -.42, .02, -90): quilt(m, .62, 1.12, .53, ('#3F8A86', '#EADFC6', '#C9683A', '#5E9A92', '#D9B87A'), (6, 7), .28, .12)
    cushion(m, (-.62, -.40, .62), .46, '#F0E6D0', -62, -90, .15); cushion(m, (-.52, -.56, .66), .32, '#C9683A', -58, -84, .12); rm.put(m, 2.18, yb-.02, 180 if False else 0)
    m = MB(); rod(m, (-.55, 0, .03), (.55, 0, .03), .014, BRASS); striped_curtain(m, R, .95, 1.62, k=8); rm.put(m, X-.42, .30, 90, 1.95, 'WallRight', False); m = MB(); rod(m, (0, -.62, 0), (0, .92, 0), .012, BRASS); rm.put(m, X-.42, .30, 0, 1.98, 'WallRight', False)
    rm.put(p_hull_shelves(R, Y, H, X, 2.15, 1.05, ((1.34, 'pots'), (1.70, 'mix'))), 2.15, 0, 0, 0, 'WallBack', False); rm.put(p_trunk(R, .92, .50, .52, '#7E5A3A', BRASS, BRASS), 2.25, -.62, 186); rm.put(p_stick_barrel(R), 2.82, -.98); m = MB(); [reed_basket(m, R, 'hand', 0, 0, 0, 1.35)]; [soft(m, (.07*math.cos(a), .07*math.sin(a), .16), (.09, .09, .085), '#B8402E', 2, .04, 12, 9) for a in (0, 1.6, 3.1, 4.7)]; rm.put(m, -2.72, -1.22, 20)
    m = MB(); [oar(m, R, (x, .10*i, 1.55-.05*i), (x-.10, -.16, .04), tip=c) for i, (x, c) in enumerate(((-.12, '#5E94A8'), (.08, '#4F9486'), (.26, '#B8503A')))]; rm.put(m, -.68, hull_y(1.4, -.7, Y, H, X)-.28, 0, 0, 'WallBack', False)
    m = MB(); [hank(m, R, x, 0, L_, c) for x, L_, c in ((-.18, .40, ROPE), (.02, .46, '#A8483A'), (.20, .36, '#8E7A5A'))]; rm.put(m, -.62, hull_y(2.05, -.6, Y, H, X)-.02, 0, 2.02, 'WallBack', False); m = MB(); [bunch(m, R, x, 0, 0, c, .30, .08) for x, c in ((-.14, '#6E8A3E'), (.10, '#8A9A52'))]; rm.put(m, 1.50, hull_y(2.2, 1.5, Y, H, X)-.16, 0, 2.12, 'WallBack', False)
    for x, y, d in ((-1.75, .10, .72), (.35, -.05, .60), (2.15, -.05, .70)): m = p_hanging_lantern(R, d); m.hung = True; rm.put(m, x, y, 0, H-.12, 'Ceiling', False)
    rm.light('omni', (.98, .62, .62), '#FF8A3A', 1.6, 3.4, True); rm.light('omni', (-1.75, .10, 1.95), '#FFB45E', 1.8, 4.4); rm.light('omni', (.35, -.05, 2.05), '#FFB45E', 1.5, 4.4); rm.light('omni', (2.15, -.05, 1.95), '#FFB45E', 1.5, 4.2); rm.light('omni', (-1.3, -.2, 1.25), '#FFB45E', .7, 2.6)
    rm.exits += [dict(to='outside', at=[xd, 0, yd-.12])]; rm.info = dict(size=[2*X, 2*Y, H], spawn=[xd, .05, yd-.62], cam='corner', sky=2.2); return rm
# ---------- cantiere delle barche
def wood_curls(mb, R, x, y, w, h, k, cols=('#E8C48A', '#DDB272', '#F0D2A0', '#D2A05E')):
    """Trucioli di pialla freschi: riccioli chiari a due facce, fitti al centro."""
    for i in range(k):
        a = R.uniform(0, 6.283); q = R.random()**.75; z = h*max(0, 1-(q/.8)**1.6)*R.uniform(.35, 1); big = R.uniform(.018, .042); t_, wd, tw, tilt = R.uniform(4, 9), R.uniform(.022, .042), R.uniform(-.05, .05), R.uniform(-.5, .5)
        with put(mb, x+w/2*q*math.cos(a), y+w/2*q*math.sin(a), z+.012, R.uniform(0, 360)), tint(mb, R.choice(cols)):
            f = lambda u, v: Vector(((v-.5)*wd+tw*u, big*(1-.45*u)*math.cos(t_*u), big*(1+math.sin(t_*u)*(1-.45*u))+(v-.5)*wd*tilt)); [sheet(mb, f, 8, 1, PLASTER, lambda u, v: lerp(.80, 1.06, u), lambda u, v: (.3+.1*u, .3+.1*v), flip=fl) for fl in (False, True)]
def p_new_boat(R, L=3.3):
    """La barca in costruzione: fasciame chiaro, ordinate, banchi, sui cavalletti con i morsetti."""
    mb = MB(); z = .56; wd = ('#D2A462', '#C99A58', '#DDB272', '#C4924E')
    with put(mb, 0, 0, z):
        boat_hull(mb, R, L, 1.12, .50, wd, 2); B = lambda t: .56*max(.02, 1-abs(2*t-1)**3.2)**.55
        for t in (.16, .25, .34, .43, .52, .61, .70, .79, .86):
            P = [Vector((L*(t-.5)*(1-.05*(1-abs(math.cos(a)))), .95*B(t)*math.copysign(abs(math.cos(a))**.75, math.cos(a)), .50*(1-math.sin(a)**.8)+.30*abs(2*t-1)**2.6*(1-.55*math.sin(a))+.035)) for a in (math.pi*i/12 for i in range(13))]; [seg(mb, R, a, b, (.038, .042), '#B98748', .006) for a, b in zip(P, P[1:])]
        for t in (.28, .50, .73): box(mb, R, (L*(t-.5), 0, .36+.30*abs(2*t-1)**2.6), (.22, 1.86*B(t)*.97, .035), '#DDB272', 1, bev=.008)
        for t, s_ in ((.36, 1), (.44, -1), (.60, 1), (.66, -1)): y = s_*(B(t)); box(mb, R, (L*(t-.5), y, .54), (.05, .10, .03), IRONC, 1, bev=.005); rod(mb, (L*(t-.5), y+s_*.045, .54), (L*(t-.5), y+s_*.045, .34), .009); rod(mb, (L*(t-.5), y-s_*.045, .44), (L*(t-.5), y-s_*.045, .58), .008)
    for x in (-L*.27, L*.27):
        box(mb, R, (x, 0, .57), (.12, 1.05, .09), '#7E5C3E', 1, bev=.016); [seg(mb, R, (x+sx*.24, sy*.50, 0), (x+sx*.03, sy*.34, .56), (.07, .07), '#8A6444', .012) for sx in (-1, 1) for sy in (-1, 1)]; [box(mb, R, (x, s_*.50, .74), (.08, .07, .28), '#8A6444', 2, Matrix.Rotation(-s_*.25, 4, 'X'), .012) for s_ in (-1, 1)]; [seg(mb, R, (x+sx*.17, -.44, .20), (x+sx*.17, .44, .20), (.045, .05), '#7E5C3E', .008) for sx in (-1, 1)]
    return mb
def p_steam_box(R):
    """Stufa a vapore di lamiera per piegare le ordinate: bocca di brace, sfiato, canna di coccio."""
    mb = MB(); w, d, h = .95, .72, .82; c = '#5E6E62'; [box(mb, R, (sx*(w/2-.08), -d/2+sy*(d/2-.08), .06), (.10, .10, .12), '#4E4A48', bev=.012) for sx in (-1, 1) for sy in (-1, 1)]
    box(mb, R, (0, -d/2, h-.03), (w+.06, d+.06, .06), tuple_hex(c, 1.1), bev=.018); box(mb, R, (0, -.03, h/2+.06), (w, .06, h-.14), c, bev=.012); [box(mb, R, (sx*(w/2-.03), -d/2, h/2+.06), (.06, d, h-.14), c, 1, bev=.012) for sx in (-1, 1)]; box(mb, R, (0, -d+.03, h-.17), (w, .06, .22), c, bev=.012); box(mb, R, (0, -d+.03, .16), (w, .06, .10), c, bev=.012); box(mb, R, (-.30, -d+.02, .42), (.36, .07, .46), tuple_hex(c, .9), 2, bev=.016)
    with tint(mb, '#3A302A'): quad(mb, [(-w/2+.06, -.08, .12), (w/2-.06, -.08, .12), (w/2-.06, -.08, h-.1), (-w/2+.06, -.08, h-.1)], PLASTER, .5)
    [box(mb, R, (x, -d+.02-.05*k, .14+.0*k), (.13, .10, .06), R.choice(('#A8553A', '#B8623F', '#98482F')), bev=.010) for x in (.02, .16, .30, .42) for k in (0, 1, 2)]
    with put(mb, .18, -.38, .17): embers(mb, R, .46, .44, 34, .065, .75)
    with put(mb, .18, -.42, .22): flame(mb, R, .26, .24, 3)
    for sx in (-1, 1): [soft(mb, (sx*(w/2-.05), -d-.005, z), (.028, .022, .028), '#8E8A84', 2, 0, 8, 6) for z in (.18, .34, .50, .66)]
    ring_rod(mb, (-.30, -d-.03, .44), .045, .008, IRONC, 16, 'y'); turn(mb, [(.075, h, .7), (.085, h+.02, 1), (.055, h+.05, 1), (.055, h+.14, 1), (.068, h+.15, 1), (.045, h+.14, .6), (0, h+.05, .4)], '#8E8A84', (.10, -.34, 0), n=22)
    tube(mb, [(-.28, -.24, h-.02), (-.28, -.24, 1.42), (-.28, -.12, 1.60), (-.28, .02, 1.66)], .070, col='#B0563A', n=14, reg=PLASTER); [turn(mb, [(.075, -.03, .8), (.088, 0, 1), (.075, .03, 1)], '#C46A48', (-.28, -.24, z), n=18) for z in (.86, 1.36)]
    return mb
def p_tar_pot(R):
    """Paiolo di pece sul treppiede con la brace sotto."""
    mb = MB(); [curve_seg(mb, R, (.16*math.cos(a), .16*math.sin(a), .34), (.27*math.cos(a), .27*math.sin(a), .30), (.30*math.cos(a), .30*math.sin(a), 0), (.032, .032), '#4E4A48') for a in (.5, 2.6, 4.7)]; ring_rod(mb, (0, 0, .34), .20, .014, '#4E4A48', 26); [soft(mb, (.27*math.cos(a), .27*math.sin(a), 0), (.16, .13, .10), R.choice(S_COL9), 2.6, .12, 12, 8) for a in (.55*i for i in range(12))]
    with put(mb, 0, 0, .015): embers(mb, R, .40, .40, 40, .06, .8)
    with put(mb, 0, 0, .06): flame(mb, R, .24, .26, 3)
    turn(mb, [(0, .33, .5), (.16, .345, .7), (.235, .44, .9), (.245, .54, 1), (.205, .64, 1), (.225, .665, 1), (.232, .69, 1), (.205, .685, .8), (.20, .60, .4), (0, .60, .4)], '#4E5048', n=34); turn(mb, [(.200, .635, 1), (.10, .640, 1), (0, .637, 1)], '#6E3A20', n=26); [soft(mb, (x, y, .632), (.05, .05, .02), '#8E4E2A', 2, 0, 10, 6) for x, y in ((.05, .06), (-.08, .02), (.02, -.09))]; rod(mb, (.03, .02, .60), (.26, .10, 1.10), .015, '#A8804E', reg=W_PAINT[1]); [ring_rod(mb, (s_*.245, 0, .56), .038, .009, '#4E4A48', 14, 'y') for s_ in (-1, 1)]
    return mb
S_COL9 = ('#8E8A84', '#9A958C', '#7E7A76')
def p_plan_board(R, w=.78, h=.86):
    """Tavola di ardesia rossa con il disegno di una barca a gesso: sagoma, sezioni, nessuna scritta."""
    mb = MB(); box(mb, R, (0, -.03, 0), (w, .045, h), '#8A4A34', 2, bev=.010); [box(mb, R, (0, -.04, s_*h/2), (w+.08, .06, .05), '#8A6444', 0, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.04, 0), (.05, .06, h), '#8A6444', 2, bev=.010) for s_ in (-1, 1)]; L = lambda P: tube(mb, [(x, -.056, z) for x, z in P], .0042, col='#EADFCB', n=4, reg=PLASTER, k=3)
    L([(-.30, .22), (-.18, .10), (0, .06), (.18, .10), (.30, .22)]); L([(-.30, .22), (-.15, .185), (0, .175), (.15, .185), (.30, .22)]); [L([(x, .18), (x*1.02, .09)]) for x in (-.18, -.09, 0, .09, .18)]; L([(-.30, -.14), (-.15, -.03), (.10, -.03), (.30, -.14)]); L([(-.30, -.14), (-.15, -.25), (.10, -.25), (.30, -.14)]); L([(-.30, -.14), (.30, -.14)]); [L([(x, -.05), (x, -.23)]) for x in (-.14, 0, .12)]; L([(-.32, -.33), (.32, -.33)]); [L([(x, -.345), (x, -.315)]) for x in (-.32, -.16, 0, .16, .32)]; return mb
def p_block_tackle(R, drop=.5):
    """Bozzello con puleggia e cima."""
    mb = MB(); tube(mb, [(0, 0, 0), (.004, 0, -drop)], .012, col=ROPE, n=6, reg=PLASTER, k=1); c = -drop-.12; [soft(mb, (0, y, c-.10), (.13, .030, .20), '#8A5E3A', 2.6, .03, 16, 9) for y in (-.030, .030)]; turn_y_at(mb, (0, 0, c), .048, .034, '#A8804E'); [tube(mb, [(sx*.046, 0, c), (sx*.05, .004, c-.22), (sx*.035, 0, c-.40)], .010, col=ROPE, n=6, reg=PLASTER) for sx in (-1, 1)]; tube(mb, [(0, 0, c-.38), (.02, 0, c-.44), (0, 0, c-.50), (-.03, 0, c-.46)], .010, col='#6A6866', n=6, reg=PLASTER); return mb
def p_work_bench(R, w=2.9):
    """Bancone da maestro d'ascia: assi spesse, morsa, pialle, martelli, barattoli di chiodi, candela."""
    mb = MB(); h = .86; [box(mb, R, (0, -.11-.215*i, h-.05), (w, .21, .10), R.choice(('#A67C4E', '#9A7046', '#B08656')), 0, bev=.016) for i in range(3)]
    for x in (-w/2+.22, 0, w/2-.22): [box(mb, R, (x, y, (h-.1)/2), (.12, .10, h-.1), '#7A5638', 2, bev=.016) for y in (-.12, -.56)]; box(mb, R, (x, -.34, .16), (.09, .42, .08), '#7A5638', 1, bev=.012)
    box(mb, R, (0, -.34, .22), (w-.35, .40, .035), '#8A6444', 0, bev=.010); box(mb, R, (-w/2+.45, -.69, .70), (.38, .07, .26), '#7A5638', 2, bev=.014); rod(mb, (-w/2+.45, -.64, .64), (-w/2+.45, -.84, .64), .021); rod(mb, (-w/2+.31, -.82, .64), (-w/2+.59, -.82, .64), .011, OAK)
    for x, y, a in ((-.95, -.30, 15), (-.10, -.45, -70), (.85, -.36, 20)):
        with put(mb, x, y, h, a): box(mb, R, (0, 0, .035), (.27, .075, .07), '#C99A58', bev=.014); box(mb, R, (-.02, 0, .10), (.03, .05, .11), STEEL, 2, Matrix.Rotation(.5, 4, 'Y')); soft(mb, (.10, 0, .06), (.05, .05, .055), OAK)
    [mallet(mb, R, x, y, h, a) for x, y, a in ((-.52, -.48, 30), (.45, -.22, 120))]; [(turn(mb, [(0, 0, .6), (.040, 0, .8), (.044, .07, 1), (.036, .07, .7), (0, .06, .5)], c, (x, -.16, h), n=16), [rod(mb, (x+R.uniform(-.02, .02), -.16+R.uniform(-.02, .02), h+.05), (x+R.uniform(-.03, .03), -.16+R.uniform(-.03, .03), h+.095), .003) for _ in range(7)]) for x, c in ((.12, '#8E8A84'), (.24, '#A8804E'), (1.22, '#8E8A84'))]; candlestick(mb, R, 1.05, -.18, h, .12); [box(mb, R, (x, y, h+.012), (.30, .018, .018), STEEL, 0, Matrix.Rotation(a, 4, 'Z'), .004) for x, y, a in ((-.30, -.25, .3), (.62, -.50, -.2), (.20, -.52, .1))]; shaving_heap(mb, R, .1, -.35, .0, .02, 1) if False else None
    [soft(mb, (x, -.34, .235), (.30, .26, .16), c, 4, .08, 14, 8) for x, c in ((-.85, '#8E8068'), (-.45, '#7E6A54'))]; box(mb, R, (.45, -.34, .34), (.5, .30, .20), '#8A5E3A', 0, bev=.012); [rod(mb, (.15+.1*i, -.52, .47), (.95-.05*i, -.20, .47+.02*i), .018, '#C99A58', reg=W_PAINT[1]) for i in range(5)]; return mb
def p_canvas_rolls(R):
    mb = MB(); [(rod(mb, (x, -.24-.04*i, 0), (x+.03, -.08, h), r, c, n=18), turn(mb, [(r*.6, h-.002, .5), (r*.62, h+.003, .8), (r*.3, h+.004, .6), (0, h+.004, .9)], c, (x+.03, -.08, 0), n=16), [ring_rod(mb, (x+.012*q, -.21+.10*q/2-.04*i*(1-q/2), h*q*.45+.15), r+.004, .007, ROPE, 18) for q in (0, 1.6)]) for i, (x, h, r, c) in enumerate(((-.20, 1.45, .085, '#E6DCC2'), (.05, 1.25, .10, '#D9CBA8'), (.28, 1.55, .08, '#C9B892')))]; return mb
def marsh_boat_yard(R):
    rm = Room('marsh_boat_yard'); X, Y, h, zr = 3.8, 2.6, 2.75, 4.0; b = rm.g['Base']; marsh_deck(rm, R, X, Y, SALT, ('#6E98A0', '#B87A44'), side='#7A6650'); W0 = ('#6E5C4C', '#7A6654', '#645446', '#806C58')
    def wall(m, w, g):
        wall_planks_in(m, R, w, h, W0, pw=.26); [pole(m, R, (.1, -.07, z), (w-.1, -.07, z), .045, '#8A6A48') for z in ((1.05,) if g == 'WallRight' else ())]
    F = shell_in(rm, R, X, Y, h, wall, (('WallRight', 1.9, 1.10), ('WallLeft', 1.35, 1.15), ('WallFront', 5.9, 1.10)), None, '#6E5A46', '#8A6A48', n=(4, 3)); m = rm.g['WallFront']
    with put(m, X, -Y, 0, 180): door_in(m, R, X+.125, 1.25, 2.05, '#5E4C3E', False, '#8A6A48')
    thatch_in(rm, R, X, Y, h, zr, planks=('#A08462', '#8E7454', '#AE9270', '#7E684C'), wood='#9A7650', boards=('#8E7454', '#7E684C', '#9A8060'), n=8, over=.18, smoke=.25)
    rm.put(p_new_boat(R), -.10, -.30, 24, solid=False); [rm.box((-.10+x*math.cos(.419)-.42, -.30+x*math.sin(.419)-.42, 0), (-.10+x*math.cos(.419)+.42, -.30+x*math.sin(.419)+.42, 1.1)) for x in (-1.15, -.55, 0, .55, 1.15)]
    wood_curls(b, R, .25, -.62, 2.7, .10, 520); wood_curls(b, R, -.9, .35, 1.4, .06, 160); clippings(b, R, -1.6, 1.8, -1.8, 1.0, 160, ('#E8C48A', '#DDB272', '#D2A05E')); rm.put(p_steam_box(R), -X+.12, 1.10, 90); m = MB(); [bent_rib(m, R, 0, -.10-.045*i, .80-.03*i, .42-.02*i, R.choice(('#D9B070', '#CDA25E'))) for i in range(6)]; rm.put(m, -X+.62, 2.08, 4); m = MB(); [bent_rib(m, R, 0, -.10-.045*i, .70-.03*i, .38-.02*i, R.choice(('#D9B070', '#CDA25E'))) for i in range(5)]; rm.put(m, -X+.34, -1.55, 92)
    on_wall(rm, F, 'WallBack', p_work_bench(R), 3.15, out=.06); [on_wall(rm, F, 'WallBack', p_tool_rail(R, K.split(), 1.8, L_), 2.50, z_, .05, False) for K, L_, z_ in (('saw hammer blade saw chisel mallet saw tongs hammer saw', .38, 2.22), ('blade chisel hammer blade chisel chisel blade mallet chisel blade hammer', .30, 1.58))]; on_wall(rm, F, 'WallBack', p_plan_board(R), 4.05, 1.62, .05, False); m = p_ladder(R, 2.5, .42, .42, '#A07C54'); on_wall(rm, F, 'WallBack', m, 5.10, 0, .10, False)
    m = MB(); [hank(m, R, x, 0, L_, c) for x, L_, c in ((-.15, .50, ROPE), (.08, .42, '#8E7A5A'))]; on_wall(rm, F, 'WallBack', m, 1.38, 2.10, .05, False); on_wall(rm, F, 'WallBack', p_shelf(R, .70, 1, .22, .3, '#8A6444', fill_pigments), .85, 1.45, .05, False); rm.put(p_tar_pot(R), X-1.12, Y-.62, 20); on_wall(rm, F, 'WallRight', p_canvas_rolls(R), .62, out=.02); on_wall(rm, F, 'WallRight', p_oar_rack(R, 5, 2.3), 3.55, out=.05)
    for x, y, k in ((X-1.75, Y-.40, 7), (X-.45, -.10, 8)):
        m = MB(); barrel(m, R, .17, .36, '#3E2E22', '#94683E'); [rod(m, (.05*math.cos(2.4*i), .05*math.sin(2.4*i), .1), (.13*math.cos(2.4*i), .13*math.sin(2.4*i), R.uniform(.52, .74)), .017, R.choice(('#D9B878', '#B8905A', '#E0C890')), n=7, reg=W_PAINT[1]) for i in range(k)]; rm.put(m, x, y)
    m = MB(); box(m, R, (0, 0, .13), (.46, .34, .26), '#C09A66', bev=.02); mallet(m, R, -.04, 0, .26, 40); box(m, R, (.14, .08, .285), (.10, .07, .05), '#6A6866', bev=.012); rm.put(m, 1.55, -1.85, 14); rm.put(p_sawhorses(R, 1.5), -2.55, -1.92, 6)
    m = MB(); pole(m, R, (0, -Y+.2, 0), (0, Y-.1, 0), .11, '#9A7650', .06); [lash(m, (0, y, 0), .125, (0, 1, 0), 6, .016) for y in (-1.2, .4, 1.6)]; rm.put(m, .15, 0, 0, h+.08, 'Ceiling', False); [rm.put(p_block_tackle(R, d), x, y, a, z, g, False) for x, y, z, d, a, g in ((.15, -.55, h, .30, 20, 'Ceiling'), (X-.55, .95, h-.02, .35, 80, 'WallRight'), (X-.55, .35, h-.02, .20, 70, 'WallRight'))]
    on_wall(rm, F, 'WallBack', p_wall_lantern(R), 1.75, 1.72, .05, False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.72, 1.72, .05, False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.60, 1.75, .05, False); m = p_hanging_lantern(R, .75); m.hung = True; rm.put(m, -1.35, -.1, 0, h+.35, 'Ceiling', False); m = p_hanging_lantern(R, .70); m.hung = True; rm.put(m, 1.65, .1, 0, h+.35, 'Ceiling', False)
    rm.light('omni', (-X+.95, 1.28, .60), '#FF8A3A', 2.0, 3.8, True); rm.light('omni', (X-1.12, Y-.70, .45), '#FF7A30', 1.7, 3.4, True); rm.light('omni', (-1.35, -.1, 2.05), '#FFB45E', 1.8, 5.0); rm.light('omni', (1.65, .1, 2.10), '#FFB45E', 1.6, 5.0); rm.light('omni', (-1.95, 2.2, 1.70), '#FFB45E', .9, 3.2); rm.light('omni', (.55, 2.1, 1.35), '#FFB45E', .8, 3.0)
    rm.exits += [dict(to='outside', at=[-.125, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[-.125, .05, Y-.62], cam='corner', sky=2.6); return rm
# ---------- sala dei barcaioli
def fence_foot(mb, R, x0, x1, h=.78, cols=PAINTED, gaps=()):
    """Zoccolo di assi di barca dipinte e scrostate, alte ognuna a modo suo."""
    x = x0
    while x < x1-.05:
        w = R.uniform(.11, .17)
        if not any(a < x+w/2 < b for a, b in gaps):
            c = R.choice(cols); hh = h*R.uniform(.90, 1.10); box(mb, R, (x+w/2, -.075, hh/2), (w-.010, .028, hh), c, 2, Matrix.Rotation(R.uniform(-.012, .012), 4, 'Y'), .007); [box(mb, R, (x+w/2+R.uniform(-.03, .03), -.0905, R.uniform(.05, hh-.1)), (R.uniform(.02, .05), .003, R.uniform(.05, .22)), '#94826A', 2, bev=.0008) for _ in range(2)]; [soft(mb, (x+w/2, -.092, z), (.014, .008, .014), '#5E5854', 2, 0, 7, 5) for z in (.12, hh-.10)]
        x += w
def clay_mug(mb, R, x, y, z, col, a=0, s=1.):
    with put(mb, x, y, z, a, s=s): turn(mb, [(0, 0, .6), (.034, 0, .8), (.040, .02, 1), (.038, .085, 1), (.041, .092, 1), (.034, .090, .8), (.032, .02, .4), (0, .016, .4)], col, n=20); tube(mb, [(.038, 0, .075), (.066, 0, .070), (.066, 0, .032), (.039, 0, .022)], .006, col=col, n=6, reg=PLASTER)
def p_mug_hearth(R, zc=3.5, w=1.75, col='#DCCB9E'):
    """Camino intonacato con la cappa, trave con le tazze appese, due remi incrociati, paiolo sul fuoco."""
    mb = MB(); d = .72; h = 1.28; F_ = lambda u, v: Vector((lerp(w/2+.02, .42, v**.75)*(2*u-1), -lerp(d, .40, v**.8), lerp(h+.10, zc, v)))
    for sx in (-1, 1): soft(mb, (sx*(w/2-.17), -d/2, 0), (.36, d, h+.06), col, 8, .03, 24, 12, dark=.78)
    with tint(mb, col): sheet(mb, F_, 12, 14, PLASTER, lambda u, v: lerp(.80, 1., min(1, v*3))*(.95+.08*n3((u*5, v*5, 0), 1.2)), lambda u, v: (.05+.6*u, .05+.9*v)); [quad(mb, [q for q in ((p[0], p[1], p[2]), (p[0], 0, p[2]), (r_[0], 0, r_[2]), (r_[0], r_[1], r_[2]))][::(1 if s_ else -1)], PLASTER, .84, [(0, 0), (.3, 0), (.3, .1), (0, .1)]) for s_ in (0, 1) for j in range(8) for p, r_ in ((F_(s_, j/8), F_(s_, (j+1)/8)),)]
    with tint(mb, '#4A3A30'): quad(mb, [(-w/2+.3, -.10, 0), (w/2-.3, -.10, 0), (w/2-.3, -.10, h+.2), (-w/2+.3, -.10, h+.2)], PLASTER, .6)
    pole(mb, R, (-w/2-.18, -d-.03, h+.06), (w/2+.18, -d-.03, h+.06), .090, '#8A5E3A', .10); [(tube(mb, [(x, -d-.12, h+.02), (x, -d-.16, h-.02), (x, -d-.14, h-.05)], .006, col='#5E5854', n=5, reg=PLASTER), clay_mug(mb, R, x, -d-.145, h-.145, c, R.uniform(-40, 220))) for x, c in ((-w/2+.02+(w-.04)*i/7, ('#4F9486', '#E0D6BE', '#6E98B0', '#D9A24A', '#B8503A', '#5E8A5E', '#E0D6BE', '#A8483A')[i]) for i in range(8))]
    B = [(.86*math.cos(a)*(1+.05*math.sin(3*a)), -.72+.52*math.sin(a)*(1+.06*math.cos(5*a))) for a in (6.2832*i/24 for i in range(24))]; tile(mb, R, B, '#B4A48C', S_PAINT, .09, bev=.04, h=.09, gap=0)
    with put(mb, 0, -.46, .10): embers(mb, R, .62, .40, 44, .07, .72); [pole(mb, R, (.34*math.cos(a), .22*math.sin(a), .03), (.05*math.cos(a), .04*math.sin(a), .17), .042, '#5A4434') for a in (.2, 1.3, 2.3, 3.4, 4.4, 5.4)]
    with put(mb, 0, -.46, .17): flame(mb, R, .40, .38, 4)
    tube(mb, [(0, -.50, h), (0, -.50, .98)], .009, col='#4E4A48', n=6, reg=PLASTER, k=1); merge(mb, p_pot_iron(R, .92, '#B07A3A'), 0, -.50, .56)
    for s_ in (-1, 1): p, q = F_(.5-s_*.30, .16), F_(.5+s_*.34, .60); o = Vector((0, -.06-.03*(s_ > 0), 0)); oar(mb, R, p+o, q+o, '#A87A4A', ('#5E94A8', '#B8503A')[s_ > 0], .17)
    return mb
def p_tally_board(R, w=.92, h=.52):
    """Lavagna dei turni: tacche a gesso in gruppi di cinque (conto dei traghetti, S04b)."""
    mb = MB(); box(mb, R, (0, -.025, 0), (w, .03, h), '#4A5258', 0, bev=.006); [box(mb, R, (0, -.035, s_*h/2), (w+.08, .05, .05), '#7E5C3E', 0, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.035, 0), (.05, .05, h), '#7E5C3E', 2, bev=.010) for s_ in (-1, 1)]
    for j in range(4):
        for i in range(5):
            if j == 3 and i > 2: continue
            x, z = -w*.38+.165*i, h*.33-.115*j; [rod(mb, (x+.018*k, -.044, z-.034), (x+.018*k+R.uniform(-.004, .004), -.044, z+.034), .0032, '#EADFCB', n=4) for k in range(4)]; rod(mb, (x-.016, -.046, z-.02), (x+.070, -.046, z+.022), .0032, '#EADFCB', n=4)
    box(mb, R, (0, -.07, -h/2+.03), (.30, .05, .02), '#7E5C3E', 0, bev=.005); [rod(mb, (x, -.075, -h/2+.05), (x+.05, -.07, -h/2+.05), .007, '#EADFCB', n=7) for x in (-.08, .02)]; return mb
def p_lure_board(R, w=.85, h=.80):
    """Tavola delle esche: ami, galleggianti e pesciolini di legno dipinto in fila su pioli."""
    mb = MB(); n = 5; [box(mb, R, (0, -.02, -h/2+h*(i+.5)/n), (w, .035, h/n-.006), R.choice(('#8A6444', '#7E5A3C', '#94704E')), 0, bev=.006) for i in range(n)]
    for j in range(5):
        for i in range(5):
            x, z = -w*.40+w*.80*i/4, h*.36-h*.18*j; c = R.choice(('#B8503A', '#4F9486', '#E0D6BE', '#D9A24A', '#6E98B0', '#A8804E')); rod(mb, (x, -.03, z+.03), (x, -.07, z+.035), .005, '#5E5854', n=5)
            if (i+j) % 3: a = R.uniform(-.3, .3); soft(mb, (x, -.060, z-.030), (.115, .030, .045), c, 2, .04, 14, 8); both(mb, [(x+.050, -.060, z-.008), (x+.088, -.060, z+.020), (x+.080, -.060, z-.034)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(q for q in hx(c))]*3); soft(mb, (x-.036, -.076, z-.006), (.009, .006, .009), '#2E2622', 2, 0, 6, 5)
            else: soft(mb, (x, -.060, z-.040), (.040, .040, .055), c, 2, 0, 12, 8); tube(mb, [(x, -.060, z-.04), (x, -.060, z-.075), (x+.018, -.060, z-.085), (x+.024, -.060, z-.068)], .003, col='#8E8A84', n=4, reg=PLASTER)
    return mb
def p_hall_table(R, L=3.3):
    """Tavolata ricavata da un solo tronco: bordo vivo, sgabelli di ceppo sotto, cena e conti dei barcaioli."""
    mb = MB(); h = .80; n = 4; W = .92; E_ = [(-L/2+L*i/18, -W/2+.045*math.sin(i*1.3)+R.uniform(-.02, .02)) for i in range(19)]+[(L/2-L*i/18, W/2+.045*math.sin(i*1.7+1)+R.uniform(-.02, .02)) for i in range(19)]
    A, B_ = E_[:19], E_[19:][::-1]
    for i in range(n):                                                                              # assi con il bordo vivo ai due lati esterni
        lo = [(x, lerp(-W/2, W/2, i/n)+.002) for x, _ in A] if i else A; hi = [(x, lerp(-W/2, W/2, (i+1)/n)-.002) for x, _ in A] if i < n-1 else B_; c = R.choice(('#B8823E', '#AE7A3A', '#C08C48')); m_ = len(lo); rg = W_PAINT[1]; V, U, K = [], [], []
        for k, ((x0, y0), (x1, y1)) in enumerate(zip(lo, hi)):
            for (y, z, q) in ((y0+.02, h-.10, .55), (y0, h-.02, .86), (y0+.018, h, 1.), (y1-.018, h, 1.), (y1, h-.02, .86), (y1-.02, h-.10, .55)): V.append((x0, y, z)); U.append(uv(rg, .05+.9*k/(m_-1), .5+(y-(y0+y1)/2)*1.6+(z-h)*.8)); K.append(q)
        with tint(mb, c): mb.add(V, [(6*k+j, 6*k+j+6, 6*k+j+7, 6*k+j+1) for k in range(m_-1) for j in range(5)]+[(5, 4, 3, 2, 1, 0)][:0], U, K); [mb.add(V[6*q:6*q+6], [(0, 1, 2, 3, 4, 5) if q == 0 else (5, 4, 3, 2, 1, 0)][:1] if False else [tuple(range(6))[::(-1 if q == 0 else 1)]], [uv(rg, .3, .1+.15*j) for j in range(6)], [.7]*6, smooth=False) for q in (0, m_-1)]
    for x in (-L*.32, L*.32): [box(mb, R, (x, s_*.20, (h-.09)/2), (.24, .16, h-.09), '#7A5638', 2, Matrix.Rotation(s_*.14, 4, 'X'), .03) for s_ in (-1, 1)]; box(mb, R, (x, 0, .05), (.28, .80, .10), '#6E4E34', 1, bev=.024)
    merge(mb, p_pot_iron(R, .60, '#D9A24A'), -.95, .02, h+.02); [clay_mug(mb, R, x, y, h, c, a) for x, y, c, a in ((-1.35, -.28, '#4F9486', 20), (-.55, -.30, '#4F9486', 200), (-.45, .26, '#B8693E', 80), (.30, .30, '#5E8A5E', 140), (1.25, -.18, '#B8693E', 10), (1.05, .30, '#6E98B0', 300))]; soft(mb, (-1.32, .16, h), (.28, .24, .12), '#B87A3A', 2.4, .04, 22, 10); [tube(mb, [(-1.42+.07*i, .07, h+.085), (-1.39+.07*i, .16, h+.122), (-1.36+.07*i, .25, h+.085)], .008, col='#E6C080', n=5, reg=PLASTER) for i in range(3)]
    [box(mb, R, (.02+.06*i+R.uniform(-.008, .008), -.14+.058*j+R.uniform(-.008, .008), h+.014), (.036, .036, .028), R.choice(('#D9B878', '#C09A5E', '#8A5E3A')), 0, Matrix.Rotation(R.uniform(-.4, .4), 4, 'Z'), .005) for i in range(5) for j in range(4) if R.random() < .85]
    with put(mb, .72, -.05, h+.004, 14): box(mb, R, (0, 0, .008), (.44, .31, .016), '#7A4A34', bev=.004); [sheet(mb, lambda u, v, s_=s_: Vector((s_*lerp(.004, .205, u), .29*(v-.5), .020+.026*math.sin(math.pi*u**.7))), 8, 3, PLASTER, lambda u, v: hx('#F0E6CC')[0]*lerp(.78, 1.02, min(1, u*5)), lambda u, v: (.1+.3*u, .1+.4*v), flip=s_ < 0) for s_ in (-1, 1)]; [rod(mb, (s_*.05, y, .049), (s_*R.uniform(.12, .17), y, .048), .0016, '#6E5A4A', n=4) for s_ in (-1, 1) for y in (-.09+.03*i for i in range(7))]
    turn(mb, [(0, 0, .6), (.07, .004, .9), (.085, .016, 1), (.07, .010, .8), (0, .008, .8)], '#8E8068', (.36, .02, h), n=22); candle(mb, R, .36, .02, h+.008, .10); [bottle(mb, x, y, h, c, .20, .045) for x, y, c in ((-.30, .06, '#7EA88A'), (1.42, .14, '#8AB0A0'))]; [bowl(mb, x, y, h, .075, c) for x, y, c in ((-.68, .12, '#C9B892'), (-1.12, -.22, '#C9B892'))]; [spoon(mb, R, x, y, h, a) for x, y, a in ((-.58, -.06, 40), (1.02, -.26, -20))]; crumbs(mb, R, -1.1, .2, h, .5, .3, 30); return mb
def p_log_bench(R, L=3.0):
    mb = MB(); box(mb, R, (0, 0, .43), (L, .30, .085), '#A87A42', 0, bev=.026); [box(mb, R, (x, 0, .20), (.16, .26, .40), '#7A5638', 2, bev=.026) for x in (-L*.38, 0, L*.38)]; return mb
def p_tap_barrel(R, r=.27):
    mb = MB(); barrel(mb, R, r, .72, '#7A5434', '#9A6A3E'); turn(mb, [(r*.86, .70, .8), (r*.84, .715, 1), (0, .716, 1)], '#A67C4E', n=26, reg=W_PAINT[1]); rod(mb, (0, -r-.0, .20), (0, -r-.12, .20), .018, BRASS); tube(mb, [(0, -r-.10, .20), (0, -r-.14, .19), (0, -r-.145, .14)], .013, col=BRASS, n=8, reg=PLASTER); box(mb, R, (0, -r-.10, .245), (.075, .016, .016), BRASS, bev=.004); clay_mug(mb, R, .06, .02, .716, '#4F9486', 40); clay_mug(mb, R, -.08, -.04, .716, '#E0D6BE', 200); return mb
def p_wall_bell(R):
    mb = MB(); curve_seg(mb, R, (0, -.02, -.10), (0, -.10, .02), (0, -.30, .02), (.05, .05), '#7A5638'); rod(mb, (0, -.27, .02), (0, -.27, -.08), .008); turn(mb, [(0, -.07, .8), (.045, -.09, 1), (.060, -.16, 1), (.075, -.23, 1), (.110, -.275, 1), (.115, -.29, 1), (.095, -.285, .7), (.06, -.2, .4), (0, -.12, .4)][::-1], BRASS, (0, -.27, 0), n=28); tube(mb, [(0, -.27, -.20), (0, -.27, -.32), (.01, -.27, -.62)], .009, col=ROPE, n=6, reg=PLASTER); soft(mb, (0, -.27, -.315), (.035, .035, .035), BRASS, 2, 0, 10, 7); lash(mb, (.01, -.27, -.62), .014, k=5, t=.007); return mb
def coat(mb, R, x, col, L=.95, w=.36):
    with put(mb, x, -.10, 0): garment(mb, w, L, col, x*9)
def p_coat_rail(R, cols, w=1.1):
    mb = MB(); box(mb, R, (0, -.03, 0), (w, .045, .11), '#8A6444', 0, bev=.012)
    for i, c in enumerate(cols): x = -w/2+w*(i+.5)/len(cols); rod(mb, (x, -.05, 0), (x, -.14, .03), .012, OAK, reg=W_PAINT[1]); coat(mb, R, x, c, R.uniform(.80, 1.0), w/len(cols)*1.25)
    return mb
def p_drying_net(R, L=1.3):
    mb = MB(); f = lambda u, v: Vector((.13*math.sin(math.pi*min(1, v*1.15+.05))*math.cos(6.2832*u)*(1+.12*math.sin(9*u)), -.16+.09*math.sin(math.pi*min(1, v*1.15+.05))*math.sin(6.2832*u), -L*v)); n, k = 14, 14; [tube(mb, [f(((j+s_+i) % 2+i)/n, j/k) for j in range(k+1)], .0055, col='#B99C6C', n=4, reg=PLASTER, k=1, caps=False) for i in range(n) for s_ in (0, 1)]; ring_rod(mb, (0, -.16, 0), .03, .012, ROPE, 12); rod(mb, (0, 0, .03), (0, -.17, .02), .012, OAK, reg=W_PAINT[1]); return mb
def marsh_boatmen_hall(R):
    rm = Room('marsh_boatmen_hall'); X, Y, h, zr = 3.8, 2.9, 2.5, 4.9; marsh_deck(rm, R, X, Y, ('#8E7E6A', '#9A8A74', '#82725E', '#A4947E'), ('#B8503A', '#A84A36'), side='#7A6650'); wins = (('WallRight', 1.45, 1.05), ('WallLeft', 4.6, 1.05), ('WallFront', 1.5, 1.02), ('WallFront', 6.1, 1.02)); G = {'WallFront': ((X-.14-.75, X-.14+.75),)}
    def wall(m, w, g): mud(m, R, w, h, '#E0CC94', [q[1:] for q in (('WallLeft', .7, 2.0, .6, .5), ('WallRight', 2.6, 2.1, .5, .4), ('WallBack', 6.9, 1.95, .7, .5), ('WallFront', 3.0, 1.9, .5, .5)) if q[0] == g]); fence_foot(m, R, .12, w-.12, .74, gaps=G.get(g, ()))
    F = shell_in(rm, R, X, Y, h, wall, wins, .14, '#4F9486', '#4F9486', n=(4, 3)); thatch_in(rm, R, X, Y, h, zr, 'y', gable='#E0CC94', n=7, smoke=.12)
    m = rm.g['Ceiling']
    for y in (-1.35, 1.05): pole(m, R, (-X-.05, y, h+.05), (X+.05, y, h+.05), .115, DRIFT, .10); pole(m, R, (0, y, h+.05), (0, y, zr-.1), .09, DRIFT); [curve_seg(m, R, (s_*1.9, y, h+.12), (s_*1.35, y, h+.9), (s_*.10, y, h+1.35), (.10, .10), DRIFT) for s_ in (-1, 1)]; [lash(m, (x, y, h+.05), .135, (1, 0, 0), 5, .015) for x in (-2.4, 0, 2.4)]
    on_wall(rm, F, 'WallBack', p_mug_hearth(R, 3.9), 3.45, out=.03); m = MB(); merge(m, woodpile(R, 1.0, 4)); on_wall(rm, F, 'WallBack', m, 5.35, out=.02); on_wall(rm, F, 'WallBack', p_shelf(R, 1.1, 2, .24, .34, '#7E5C3E', fill_pots(('#6A6866', '#8A5E3A', '#4F9486'))), 5.45, 1.42, .05, False); on_wall(rm, F, 'WallBack', p_drying_net(R), 6.55, 1.98, .04, False)
    on_wall(rm, F, 'WallBack', p_notice_board(R, 1.15, .78), 1.45, 1.82, .05, False); on_wall(rm, F, 'WallBack', p_tally_board(R), 1.45, 1.12, .07, False); m = p_bench(R, 1.3, .32, .45, '#7E5E42'); yarnball(m, R, -.40, 0, .45, .10, '#A8804E'); 
    with put(m, .05, -.17, .455): towel(m, .34, .30, '#E0D6BE', over=.26)
    reed_basket(m, R, 'bowl', .42, 0, .45, 1.1); on_wall(rm, F, 'WallBack', m, 1.40, out=.30); on_wall(rm, F, 'WallLeft', p_drying_net(R, 1.1), 5.45, 1.85, .04, False)
    rm.put(p_hall_table(R), -.35, -.45, 0); [rm.put(p_log_bench(R), -.35, y, 0) for y in (-1.30, .40)]; rm.put(p_mat(R, 1.05, .75, '#C9A050', '#8A6A34', 2), .14, -Y+.62, 0, .004, 'Base', False)
    on_wall(rm, F, 'WallRight', p_pole_rack(R, 6), 2.35, out=.06); on_wall(rm, F, 'WallRight', p_lure_board(R), 2.42+.05, 1.90, .06, False) if False else on_wall(rm, F, 'WallLeft', p_lure_board(R, 1.05, .95), 3.25, 1.62, .10, False); on_wall(rm, F, 'WallRight', p_tap_barrel(R), 3.25, out=.34); on_wall(rm, F, 'WallRight', p_coat_rail(R, ('#4E7E98', '#8E6A4A', '#B8503A', '#6E8A4A')), 4.35, 1.78, .10, False); m = p_boot_bench(R, 1.15); on_wall(rm, F, 'WallRight', m, 4.35, out=.34); on_wall(rm, F, 'WallRight', p_wall_bell(R), 5.35, 2.05, .06, False)
    on_wall(rm, F, 'WallLeft', p_oar_rack(R, 5, 2.1), 1.75, out=.08); m = MB(); [reed_basket(m, R, k, x, y, 0, s) for k, x, y, s in (('hive', 0, 0, 1.5), ('hand', .42, .06, 1.4))]; rm.put(m, -X+.42, Y-.55, 0); on_wall(rm, F, 'WallFront', p_store_rack(R, 1.1, 1.5, 3, 0), 2.65-.05, out=.08) if False else None; on_wall(rm, F, 'WallFront', p_trunk(R, .95, .5, .52, '#5E8E96', IRONC, ROPE), 6.1, out=.36); on_wall(rm, F, 'WallFront', p_barrel(R, .28, .66), .65, out=.42); on_wall(rm, F, 'WallFront', p_crate(R, .55, .36, None), 1.35, out=.42)
    for x, y, d, c in ((-1.55, -1.35, .52, '#4E9A78'), (1.35, -1.35, .60, '#4E8AA8'), (1.75, 1.05, .45, '#4E9A78')): rm.put(p_glass_float(R, d, .19, c), x, y, 0, h+.0, 'Ceiling', False)
    for x, y in ((-1.10, -1.35), (.90, -1.35), (-2.35, 1.05)): m = p_hanging_lantern(R, .42); m.hung = True; rm.put(m, x, y, 0, h, 'Ceiling', False)
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), .55, 1.72, .05, False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.52, 1.95, .05, False)
    rm.light('omni', (-.35, Y-.95, .75), '#FF8A3A', 2.6, 5.0, True); rm.light('omni', (-1.35, -1.25, 1.85), '#FFC070', 1.6, 4.8); rm.light('omni', (1.10, -1.25, 1.85), '#FFC070', 1.6, 4.8); rm.light('omni', (3.35, 2.2, 1.65), '#FFB45E', .9, 3.4); rm.light('omni', (-3.35, -.35, 1.85), '#FFB45E', .9, 3.4); rm.light('omni', (0, -.45, 1.15), '#FFB45E', .7, 2.8); rm.light('omni', (-2.35, 1.0, 1.95), '#FFB45E', 1.0, 3.8)
    rm.exits += [dict(to='outside', at=[.14, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.14, .05, Y-.62], cam='corner', sky=2.4); return rm
# ---------- casa della nonna
def painted_reeds(mb, R, x0, x1, gaps=(), cols=('#5E8AA8', '#7EA4BC', '#4E7A9A'), z0=.02):
    """Canne e onde dipinte a mano in azzurro sulla calce."""
    x = x0
    while x < x1:
        if not any(a < x < b for a, b in gaps):
            for i in range(R.randint(4, 7)):
                h = R.uniform(.35, .95); l_ = R.uniform(-.22, .22); w = R.uniform(.010, .018); c = R.choice(cols); P = [(x+R.uniform(-.02, .02)+l_*t*t, z0+.22+h*t) for t in (0, .35, .7, 1)]; W = (w*.6, w, w*.8, .001); V = [v for (a, b), k in zip(P, W) for v in ((a-k, -.050, b), (a+k, -.050, b))]
                with tint(mb, c): mb.add(V, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(3)], [uv(PLASTER, .3+.05*k, .4) for k in range(8)], [.95]*8, smooth=False)
        x += R.uniform(.24, .46)
    wave_band(mb, R, x0, x1, z0+.16, .24, cols[1], gaps)
def p_blue_dresser(R, w=1.25, h=1.95, c='#5E8EA8'):
    """Credenza azzurra scrostata: piatti in piedi, ciotole, tazze appese, vasi con erbe sul piano e in cima."""
    mb = MB(); d = .48; dk = tuple_hex(c, .80); box(mb, R, (0, -.02, h*.5), (w, .04, h), dk, 2, bev=.008); [box(mb, R, (s_*(w/2-.03), -d/2, .43), (.06, d, .86), c, 2, bev=.014) for s_ in (-1, 1)]; [box(mb, R, (s_*(w/2-.03), -.15, 1.40), (.05, .28, 1.08), c, 2, bev=.014) for s_ in (-1, 1)]; box(mb, R, (0, -d/2-.01, .88), (w+.08, d+.06, .055), '#A67C4E', 0, bev=.016); box(mb, R, (0, -d/2, .05), (w+.03, d+.03, .10), c, 0, bev=.014); box(mb, R, (0, -.16, h), (w+.12, .36, .055), c, 0, bev=.018)
    for i in range(3): box(mb, R, (-w*.25, -d+.01, .20+.235*i), (w*.46, .035, .21), tuple_hex(c, 1.06), 0, bev=.012); [soft(mb, (-w*.25+s_*.12, -d-.015, .20+.235*i), (.038, .034, .038), BRASS, 2, 0, 9, 6) for s_ in (-1, 1)]
    with tint(mb, '#3E3630'): quad(mb, [(.03, -.05, .1), (w/2-.05, -.05, .1), (w/2-.05, -.05, .85), (.03, -.05, .85)], PLASTER, .6)
    box(mb, R, (w*.25, -d/2, .46), (w*.46, d-.05, .03), c, 0, bev=.006); [log(mb, R, (.12+.095*(i % 5), -d+.05, .15+.09*(i//5)), (.12+.095*(i % 5), -.08, .15+.09*(i//5)), .042, wob=.15) for i in range(10)]; [bowl(mb, .16+.17*i, -.26, .475, .085, k) for i, k in enumerate(('#D9CDB4', '#B8693E', '#6E93A8'))]
    for j, z in enumerate((1.16, 1.50)):
        box(mb, R, (0, -.15, z), (w-.06, .26, .035), c, 0, bev=.008); box(mb, R, (0, -.255, z+.06), (w-.08, .016, .022), c, 0, bev=.004)
        if j: [turn_plate(mb, R, -w*.36+w*.24*i, z+.018, ('#7EA4BC', '#E6DCC6', '#6E93A8', '#E6DCC6')[i]) for i in range(4)]
        else: [bowl(mb, -w*.36+w*.18*i, -.15, z+.018, .070, ('#B8693E', '#E6DCC6', '#6E93A8', '#D9A24A', '#E6DCC6')[i]) for i in range(5)]
        [(tube(mb, [(x, -.24, z-.018), (x, -.255, z-.045)], .004, col=BRASS, n=5, reg=PLASTER, k=1), clay_mug(mb, R, x, -.252, z-.135, k, 90, .88)) for x, k in ((-w*.38+w*.19*i, ('#B8693E', '#E6DCC6', '#6E93A8', '#D9A24A', '#B8503A')[i]) for i in range(5))] if j else None
    for x, y, z, s_ in ((-.42, -.17, h+.027, .8), (-.48, -.20, .908, .75)): merge(mb, pot(R, s_, False), x, y, z); [leaf(mb, R, Vector((x+R.uniform(-.09, .09), y+R.uniform(-.09, .09), z+.25*s_+R.uniform(0, .18))), R.uniform(.07, .12)) for _ in range(30)]
    jar(mb, .05, -.16, h+.027, '#D9CDB4', .16, .055, .7); jar(mb, .36, -.18, h+.027, '#8A4A34', .22, .085, .7); 
    with put(mb, .30, -.36, .908): towel(mb, .30, .26, '#E0C4B0', over=.22)
    clay_mug(mb, R, -.18, -.33, .908, '#B8693E', 60); lamp(mb, R, -.08, -.20, .908+.40, .9) if False else None; return mb
def turn_plate(mb, R, x, z, c, r=.115):
    with put(mb, x, -.075, z+r*.97, 0, 76): turn(mb, [(0, 0, .8), (r*.62, .003, .9), (r*.68, .010, .72), (r, .020, 1), (r, .012, .8), (0, -.006, .6)], c, n=28); ring_rod(mb, (0, 0, .018), r*.86, .003, '#4E7A9A' if c != '#4E7A9A' else '#E6DCC6', 28)
def p_shell_wreath(R):
    """Ghirlanda di conchiglie di fiume a fiore."""
    mb = MB()
    for r, n, s_, z in ((.19, 9, .125, -.03), (.09, 6, .10, -.055), (0, 1, .09, -.075)):
        for i in range(n):
            a = 6.2832*i/max(1, n)+r*7; c = Vector((r*math.cos(a), z, r*math.sin(a))); soft(mb, (c.x, c.y, c.z-s_*.45), (s_, .055, s_*.92), R.choice(('#EADFC6', '#E2CDB0', '#F0E8D6')), 2.2, .05, 16, 9); [tube(mb, [(c.x, c.y-.028, c.z-s_*.36), (c.x+s_*.30*q, c.y-.030, c.z), (c.x+s_*.40*q, c.y-.018, c.z+s_*.32)], .0035, col='#C9A98A', n=4, reg=PLASTER, k=2) for q in (-1, -.35, .35, 1)]
    return mb
def p_canopy(R, w=1.35, d=1.9, col='#A84A40'):
    """Aste d'ottone e tenda raccolta attorno al letto grande."""
    mb = MB(); rod(mb, (-w/2, -d*.98, 0), (-w/2, 0, 0), .016, BRASS); rod(mb, (-w/2, -d*.98, 0), (w/2, -d*.98, 0), .016, BRASS) if False else rod(mb, (w/2, -d*.75, .0), (w/2, 0, 0), .016, BRASS); [soft(mb, (s_*w/2, y, -.028), (.055, .055, .055), BRASS, 2, 0, 12, 9) for s_, y in ((-1, -d*.98), (1, -d*.75))]; [tube(mb, [(s_*w/2, y, 0), (s_*w/2, y, z)], .008, col=ROPE, n=6, reg=PLASTER, k=1) for s_, y, z in ((-1, -d*.80, .75), (1, -d*.60, .75))]
    for s_, L_, c, dd in ((-1, .95, col, 1), (1, .62, '#B8A078', 1)):
        with put(mb, s_*w/2, -.02, -.02, -90): curtain(mb, L_*.5, 0, L_, 1.62, c, -1, 0.)
        [ring_rod(mb, (s_*w/2, -.06-L_*i/8, -.002), .026, .005, BRASS, 12, 'y') for i in range(8)]
    return mb
def p_turned_bed(R, w=1.3, L=1.95, cols=('#A8564A', '#E2CFA8', '#6E93A8', '#D9BC86', '#8E4A44', '#EADFC6'), wood='#9A6236'):
    """Letto con colonnine tornite, testata intagliata, trapunta a riquadri. Testata su y = 0."""
    mb = MB()
    for y, H in ((-.05, 1.25), (-L, .92)): [turn(mb, [(.045, 0, .7), (.052, .10, 1), (.034, .16, .8), (.050, .24, 1), (.050, .50, 1), (.030, .56, .8), (.052, .66, 1), (.030, H-.18, .9), (.056, H-.10, 1), (.028, H-.04, .8), (.050, H+.02, 1), (.030, H+.07, 1), (0, H+.08, 1)], wood, (sx*w/2, y, 0), W_PAINT[1], 18) for sx in (-1, 1)]
    for y, z0, z1, k in ((-.05, .40, 1.06, 6), (-L, .28, .74, 4)): P = [(-w/2+.05, z0), (w/2-.05, z0), (w/2-.05, z1-.12), (w*.28, z1-.04), (0, z1+.05), (-w*.28, z1-.04), (-w/2+.05, z1-.12)]; [box(mb, R, (x, y, (z0+zt)/2), (w*.9/k-.006, .035, zt-z0), tuple_hex(wood, R.uniform(.9, 1.1)), 2, bev=.008) for i in range(k) for x in (-w*.45+w*.9*(i+.5)/k,) for zt in (z1+.02-.14*abs(2*(i+.5)/k-1)**1.6,)]; tube(mb, [(x, y-.0, z+.01) for x, z in P[2:]], .028, col=wood, n=9, reg=W_PAINT[1])
    [box(mb, R, (sx*(w/2-.01), -L/2, .30), (.05, L-.1, .18), wood, 1, bev=.016) for sx in (-1, 1)]; soft(mb, (0, -L/2, .26), (w-.08, L-.10, .34), '#EFE4CC', 5, .02, 28, 10)
    with put(mb, 0, 0, 0): quilt(mb, w-.10, L*.66, .575, cols, (8, 9), -L*.28, .30)
    [cushion(mb, (x, -.32, .66), .52, '#F2EAD6', -58, r, .17) for x, r in ((-w*.24, 5), (w*.24, -6))]; return mb
def p_clay_fire(R, col='#C08466', pipe=2.9, w=.95):
    """Caminetto d'angolo di argilla rosata: bocca ad arco, mensola con bollitore e vaso, canna intonacata bianca."""
    mb = MB(); d = .62; h = .98; S = lambda c, s, q=1., e=7: soft(mb, c, s, tuple_hex(col, q), e, .05, 26, 10, dark=.80)
    for sx in (-1, 1): S((sx*(w/2-.13), -d/2, 0), (.28, d, h))
    S((0, -.10, 0), (w*.9, .22, h)); S((0, -d/2, h-.30), (w+.01, d+.01, .30)); S((0, -d/2-.04, h-.04), (w+.18, d+.16, .10), 1.12, 5); S((0, -d/2-.10, 0), (w+.14, d+.30, .09), .9)
    with tint(mb, '#4A3428'): quad(mb, [(-w/2+.2, -.20, .08), (w/2-.2, -.20, .08), (w/2-.2, -.20, h-.1), (-w/2+.2, -.20, h-.1)], PLASTER, .5)
    r = w/2-.24
    for i in range(9): a = math.pi*(i+.5)/9; box(mb, R, ((r+.05)*math.cos(a), -d-.005, .38+(r+.05)*math.sin(a)), (.11, .08, .125), R.choice(('#D9A282', '#CC9272', '#E0B092')), 2, Matrix.Rotation(-a, 4, 'Y'), .016)
    with put(mb, 0, -.36, .095): embers(mb, R, .38, .30, 26, .06, .8); [pole(mb, R, (-.17, y, .05+z), (.17, y+.04, .06+z), .038, '#5A4234') for y, z in ((-.07, 0), (.06, 0), (0, .06))]
    with put(mb, 0, -.36, .16): flame(mb, R, .34, .28, 3)
    tube(mb, [(0, -.20, h), (0, -.18, h+.35), (0, -.17, h+.8), (0, -.17, pipe)], .20, .13, '#E6DCC8', 18, PLASTER, 5); kettle(mb, R, .20, -.42, h+.055, '#8A4A34'); merge(mb, pot(R, .55, False), -.28, -.40, h+.055); [leaf(mb, R, Vector((-.28+R.uniform(-.07, .07), -.40+R.uniform(-.07, .07), h+.20+R.uniform(0, .15))), R.uniform(.06, .10)) for _ in range(22)]; clay_mug(mb, R, .02, -.48, h+.055, '#B8693E', 30); return mb
def p_firefly_jar(R):
    mb = MB(); w = .40; [turn(mb, [(.024, 0, .7), (.030, .10, 1), (.020, .30, .8), (.030, .56, 1)], '#8A5E3A', (sx*.15, sy*.13, 0), W_PAINT[1], 12) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .575), (w, .36, .04), '#9A6C44', bev=.014); z = .595
    with glow(mb, '#FFE08A'): turn(mb, [(0, .004, 1), (.075, .006, .8), (.085, .05, .9), (.085, .16, .75), (.062, .20, .6)], '#F0D890', (0, 0, z), n=24); [soft(mb, (.088*math.cos(a), .088*math.sin(a), z+q), (.018, .018, .018), '#FFF4B0', 2, 0, 7, 5) for a, q in ((R.uniform(0, 6.28), R.uniform(.03, .15)) for _ in range(12))]
    turn(mb, [(.064, .20, .8), (.068, .205, 1), (.066, .225, 1), (0, .23, 1)], '#8A6444', (0, 0, z), W_PAINT[1], 22); ring_rod(mb, (0, 0, z+.198), .066, .005, ROPE, 22); return mb
def p_toy_boat_big(R):
    mb = MB()
    with put(mb, 0, 0, .06): boat_hull(mb, R, .72, .27, .15, ('#A8703E', '#B8824C')); [box(mb, R, (x, 0, .13), (.05, .22, .014), '#7A4A2A', 1, bev=.003) for x in (-.12, .10)]
    [box(mb, R, (x, 0, .03), (.05, .22, .06), '#8A6444', 1, bev=.008) for x in (-.18, .18)]; soft(mb, (.0, .02, .14), (.12, .09, .10), '#C9683A', 2.4, .08, 12, 9); return mb
def p_footstool(R):
    mb = MB(); [turn(mb, [(.018, 0, .7), (.024, .05, 1), (.016, .14, .8), (.026, .22, 1)], '#9A6236', (.15*math.cos(a), .15*math.sin(a), 0), W_PAINT[1], 12) for a in (.78, 2.36, 3.93, 5.5)]; n = 8; f = lambda a, q: Vector((.23*math.sin(q*1.45)*math.cos(a), .23*math.sin(q*1.45)*math.sin(a), .21+.085*math.cos(q*1.45)**.8))
    for i in range(n):
        with tint(mb, ('#5E93A8', '#EADFC6')[i % 2]): sheet(mb, lambda u, v: f(6.2832*(i+u)/n, max(.02, 1-v)), 5, 7, PLASTER, lambda u, v: .74 if u in (0, 1) else 1., lambda u, v: (.2+.2*u, .2+.3*v))
    soft(mb, (0, 0, .285), (.045, .045, .03), '#A8564A', 2, 0, 9, 6); ring_rod(mb, (0, 0, .225), .225, .012, '#A8564A', 28); mb.s = [CLOTH_]*len(mb.v); return mb
def marsh_gran_house(R):
    rm = Room('marsh_gran_house'); X, Y, h, zr = 2.8, 2.4, 2.32, 4.4; marsh_deck(rm, R, X, Y, ('#9A8268', '#A68E74', '#8E765C', '#B09A80'), ('#A87A4A',), side='#7A6650'); wins = (('WallRight', 1.05, 1.05), ('WallRight', 3.75, 1.05), ('WallLeft', 1.5, 1.05), ('WallFront', .85, 1.02), ('WallFront', 4.75, 1.02)); G = {g: tuple((t-.75, t+.75) for q, t, _ in wins if q == g) for g in ('WallRight', 'WallLeft', 'WallFront')}; G['WallFront'] += ((X-.14-.7, X-.14+.7),)
    def wall(m, w, g): mud(m, R, w, h, '#ECE4D2', [q[1:] for q in (('WallBack', .5, 2.0, .5, .4), ('WallLeft', 4.3, 1.95, .5, .5)) if q[0] == g]); painted_reeds(m, R, .3, w-.3, G.get(g, ())[-1:] if g == 'WallFront' else ())
    F = shell_in(rm, R, X, Y, h, wall, wins, .14, '#4F9486', '#4F9486', n=(3, 3)); thatch_in(rm, R, X, Y, h, zr, 'y', gable='#ECE4D2', n=6, wood='#8A7660')
    m = rm.g['Ceiling']; [pole(m, R, (-X-.05, y, h+.05), (X+.05, y, h+.05), .10, '#8A7660', .10) for y in (-.9,)]; pole(m, R, (0, -.9, h+.05), (0, -.9, zr-.1), .08, '#8A7660'); [curve_seg(m, R, (s_*1.5, -.9, h+.12), (s_*1.0, -.9, h+.8), (s_*.09, -.9, h+1.15), (.085, .085), '#8A7660') for s_ in (-1, 1)]; [lash(m, (x, -.9, h+.05), .12, (1, 0, 0), 5, .014) for x in (-1.7, 0, 1.7)]
    on_wall(rm, F, 'WallBack', p_blue_dresser(R), .98, out=.05); on_wall(rm, F, 'WallBack', p_firefly_jar(R), 1.92, out=.26); on_wall(rm, F, 'WallBack', p_shell_wreath(R), 1.92, 1.72, .06, False); m = p_turned_bed(R); on_wall(rm, F, 'WallBack', m, 3.36, out=.15); on_wall(rm, F, 'WallBack', p_canopy(R), 3.36, 2.12, .05, False)
    m = p_turned_bed(R, .74, 1.35, ('#6E93A8', '#EADFC6', '#8AAABC', '#E2CFA8', '#5E829A'), '#A87042'); on_wall(rm, F, 'WallLeft', m, 3.0+.15, out=.05); rm.put(p_toy_boat_big(R), -2.35, -.22, 78)
    rm.put(p_clay_fire(R), X-.10, .40, -90); rm.put(p_rocking_chair(R, '#5E93A8'), 1.42, -.92, 142, solid=.75); m = MB(); fleece_ = towel(m, .52, .55, '#8E5A86', over=.0) if False else None; reed_basket(m, R, 'bowl', 0, 0, 0, 1.9); [yarnball(m, R, x, y, .09, .085, c) for x, y, c in ((-.10, .02, '#E6DCC6'), (.09, .06, '#8E5A86'), (.02, -.10, '#5E93A8'), (.0, .06, '#C9A050'))]; rm.put(m, X-.42, -1.02, 10)
    rm.put(p_rug_oval(R, 1.15, .78, ('#A8564A', '#5E8296', '#D9C49A', '#8E4A44', '#7E9AA8')), .68, -.55, 6, .004, solid=False); rm.put(p_footstool(R), .80, -.42, solid=.7)
    m = p_round_table(R, .52, .74, '#9A6C44'); h_ = .74; candlestick(m, R, .02, .06, h_, .14); [bowl(m, x, y, h_, .08, c) for x, y, c in ((-.24, .16, '#E6DCC6'), (.26, .18, '#6E93A8'))]; clay_mug(m, R, -.06, -.22, h_, '#6E93A8', 30); box(m, R, (.24, -.12, h_+.004), (.20, .26, .004), '#F0E6CC', 1, Matrix.Rotation(.4, 4, 'Z'), .001); turn(m, [(0, 0, .8), (.09, .004, .9), (.115, .016, 1), (.09, .010, .8), (0, .008, .8)], '#E6DCC6', (-.28, -.08, h_), n=26); [soft(m, (.26+dx, .18+dy, h_+.045), (.05, .05, .045), c, 2, .06, 9, 7) for dx, dy, c in ((-.03, 0, '#B8402E'), (.03, .02, '#6E8A3E'), (0, -.03, '#D9A24A'))]; rm.put(m, -1.45, -1.0, solid=.8)
    [rm.put(p_reed_chair(R, c, q), -1.45+.70*math.cos(a), -1.0+.68*math.sin(a), math.degrees(a)-90, solid=.8) for a, c, q in ((.5, '#8A5E3A', None), (2.2, '#9A6C44', '#5E93A8'), (3.75, '#8A5E3A', None), (5.2, '#9A6C44', '#A8564A'))]
    m = MB(); [(rod(m, (x, -.04, 0), (x, -.10, .01), .008), turn_pan(m, R, x, c, r_)) for x, c, r_ in ((-.26, '#5E5854', .085), (-.04, '#8A4A34', .10), (.18, '#5E5854', .075))]; box(m, R, (0, -.03, .0), (.70, .04, .07), '#8A6444', 0, bev=.010); on_wall(rm, F, 'WallLeft', m, 4.25, 1.62, .05, False)
    on_wall(rm, F, 'WallLeft', p_tap_barrel(R, .19), .52, out=.32); [on_wall(rm, F, 'WallRight', p_hanging_food(R, .4, ('herb', 'herb')), t, 1.98, .05, False) for t in (2.75,)]; on_wall(rm, F, 'WallFront', p_shelf(R, .85, 2, .22, .32, '#8A6444', fill_linen), 1.92+.02, 1.25, .05, False); on_wall(rm, F, 'WallFront', p_trunk(R, .85, .48, .48, '#A8564A', BRASS, BRASS), 4.75, out=.34); on_wall(rm, F, 'WallFront', p_coat_rail(R, ('#8E5A86', '#5E8EA8', '#C9A050'), .8), 3.62+.02, 1.66, .06, False)
    m = MB(); flower_box(m, R, .70); on_wall(rm, F, 'WallRight', m, 3.75, 1.02, .10, False); m = MB(); [candle(m, R, x, -.14, 0, q) for x, q in ((-.10, .10), (.02, .15), (.13, .08))]; on_wall(rm, F, 'WallRight', m, 1.05, 1.075, .05, False)
    on_wall(rm, F, 'WallBack', p_wall_lantern(R), .22, 1.75, .05, False); m = p_hanging_lantern(R, .50); m.hung = True; rm.put(m, -.95, -.9, 0, h, 'Ceiling', False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.42, 1.72, .05, False)
    rm.light('omni', (X-.95, .40, .65), '#FF8A3A', 1.0, 4.2, True); rm.light('omni', (-.95, -.9, 1.65), '#FFB45E', 1.5, 5.0); rm.light('omni', (-.88, 1.95, .95), '#FFD88A', .45, 2.8); rm.light('omni', (-2.4, 2.05, 1.62), '#FFB45E', .9, 3.2); rm.light('omni', (-2.45, .0, 1.62), '#FFB45E', .8, 3.2); rm.light('omni', (1.55, 1.35, 1.45), '#FFB45E', .4, 3.4)
    rm.exits += [dict(to='outside', at=[.14, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.14, .05, Y-.62], cam='corner', sky=2.4); return rm
def turn_pan(mb, R, x, c, r):
    """Padella appesa per il manico."""
    rod(mb, (x, -.09, .0), (x, -.075, -.20), .011, c, n=8); turn_y_at(mb, (x, -.065, -.20-r), r, .035, c); turn_y_at(mb, (x, -.086, -.20-r), r*.84, .004, tuple_hex(c, .62))
ROOMS.update(marsh_boat_house=marsh_boat_house, marsh_boat_yard=marsh_boat_yard, marsh_boatmen_hall=marsh_boatmen_hall, marsh_gran_house=marsh_gran_house)
THEME_OF.update(marsh_boat_house='store', marsh_boat_yard='wood', marsh_boatmen_hall='inn', marsh_gran_house='bed')
