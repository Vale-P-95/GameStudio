"""Terza serie di interni di Hollow Plains (D-055, zero crediti), dai concept assets/art/concept/environments/hollow-plains-interni-13..18:
sala dei capifamiglia con cantina. Eseguito da hollow_plains_interiors.py: ogni funzione ritorna una Room e si registra in ROOMS."""
# ---------- finestre ad arco e boiserie
def arch_view(mb, R, w, h, k=1.35, y=.10, seed=0, lead='#5E564E', step=.21):
    """Finestra ad arco acuto: cielo e colline a fasce, piombi a losanga. Origine al centro del davanzale."""
    r = k*w/2; cx = w/2-r; a = math.acos((r-w/2)/r) if k > 1 else math.pi/2; hs = h-r*math.sin(a); hw = lambda z: w/2 if z <= hs else max(0, cx+math.sqrt(max(0, r*r-(z-hs)**2)))
    sky = [(0, '#A9B858'), (.18, '#93AE86'), (.30, '#C9C48A'), (.36, '#F2E6C8'), (1.01, '#8FC0DE')]; n = 18; Z = [h*i/n for i in range(n+1)]
    def col(t): i = next(i for i in range(4) if t <= sky[i+1][0]); q = (t-sky[i][0])/(sky[i+1][0]-sky[i][0]); return tuple(lerp(u, v, q) for u, v in zip(hx(sky[i][1]), hx(sky[i+1][1])))
    WINDOWS.append((mb.M.copy(), w*.92, h*.90)); o = getattr(mb, 'sky', False); mb.sky = True
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(s_*hw(z), y, z) for z in Z for s_ in (-1, 1)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+2), [col(z/h) for z in Z for _ in (0, 1)], smooth=False)
    mb.sky = o; m = int((w+h)/step)+2
    for s_ in (-1, 1):
        for i in range(-m, m):
            P = [(x, s_*(x-i*step)*1.35) for x in (-w/2+w*j/40 for j in range(41))]; P = [(x, z) for x, z in P if 0 < z < h and abs(x) < hw(z)]
            if len(P) > 2: seg(mb, R, (P[0][0], y-.03, P[0][1]), (P[-1][0], y-.03, P[-1][1]), (.014, .020), lead, .002)
    box(mb, R, (0, y-.04, h*.46), (.05, .05, h*.92), '#7A5236', 2, bev=.008)
def wainscot(mb, R, w, h=1.02, col='#7A4E34', gaps=()):
    """Boiserie a riquadri con zoccolo e cimasa; gaps = tratti (x0, x1) lasciati liberi."""
    X = [0]+[q for g in sorted(gaps) for q in g]+[w]
    for x0, x1 in zip(X[::2], X[1::2]):
        if x1-x0 < .12: continue
        n = max(1, round((x1-x0)/.52)); c = (x0+x1)/2; box(mb, R, (c, -.045, h/2), (x1-x0, .05, h), '#6A422C', 0, bev=.004)
        for z, t, d in ((.07, .14, .11), (h-.03, .08, .15), (h-.13, .10, .09)): box(mb, R, (c, -.05-d/4, z), (x1-x0, d, t), col, bev=.012)
        for i in range(n+1): box(mb, R, (min(x1-.05, max(x0+.05, lerp(x0, x1, i/n))), -.075, h/2), (.10, .06, h-.10), R.choice((col, '#84583A')), 2, bev=.010)
        for i in range(n): box(mb, R, (lerp(x0, x1, (i+.5)/n), -.070, h/2-.03), ((x1-x0)/n-.20, .035, h-.44), R.choice((col, '#8A5C3E', '#74492F')), 2, bev=.022)
def curve_seg(mb, R, p, c, q, s, col, n=6):
    """Saetta curva a sezione quadrata: p e q estremi, c punto di controllo."""
    p, c, q = Vector(p), Vector(c), Vector(q); P = [p.lerp(c, t).lerp(c.lerp(q, t), t) for t in (i/n for i in range(n+1))]; [seg(mb, R, a-(b-a)*.06, b+(b-a)*.06, s, col, .018) for a, b in zip(P, P[1:])]
# ---------- sala dei capifamiglia
def p_council_table(R, r0=1.12, r1=1.78, h=.80, a0=-52, a1=232):
    """Tavolo a ferro di cavallo, aperto verso la porta: conci di quercia, bordo doppio, gambe tornite a coppie."""
    mb = MB(); n = 26
    for i in range(n):
        a, b = (math.radians(lerp(a0, a1, q/n)+(.16 if q == i else -.16)) for q in (i, i+1)); m = (r0+r1)/2+R.uniform(-.04, .04); c = R.choice(('#B07C46', '#A8733E', '#BA8850', '#9E6A38'))
        for ra, rb in ((r0, m-.003), (m+.003, r1)): tile(mb, R, [(ra*math.cos(a), ra*math.sin(a)), (rb*math.cos(a), rb*math.sin(a)), (rb*math.cos(b), rb*math.sin(b)), (ra*math.cos(b), ra*math.sin(b))], c, W_PAINT, h, bev=.010, h=.07, gap=.001, wood=True)
    with tint(mb, '#7E5030'):
        for r_, fl in ((r0+.05, True), (r1-.05, False), (r1-.09, True), (r0+.09, False)): sheet(mb, lambda u, v: (lambda t: Vector((r_*math.cos(t), r_*math.sin(t), h-.20+.14*v)))(math.radians(lerp(a0+1, a1-1, u))), 60, 1, W_PAINT[1], .8, lambda u, v: (tri_wave(u*5), .2+.4*v), flip=fl)
        sheet(mb, lambda u, v: (lambda t, r_: Vector((r_*math.cos(t), r_*math.sin(t), h-.066)))(math.radians(lerp(a0, a1, u)), lerp(r0, r1, v)), 60, 1, W_PAINT[1], .5, lambda u, v: (tri_wave(u*5), v), flip=False)
    for i in range(9):
        a = math.radians(lerp(a0+4, a1-4, i/8))
        for r_ in (r0+.12, r1-.13): turn(mb, [(.045, 0, .7), (.060, .05, 1), (.036, .11, .8), (.052, .32, 1), (.034, .48, .8), (.056, .56, 1), (.050, h-.08, .8)], '#8A5836', (r_*math.cos(a), r_*math.sin(a), 0), W_PAINT[1], 12)
        seg(mb, R, ((r0+.12)*math.cos(a), (r0+.12)*math.sin(a), .17), ((r1-.13)*math.cos(a), (r1-.13)*math.sin(a), .17), (.06, .06), '#7E5030')
    on = lambda a, r_: ((r_*math.cos(math.radians(a))), r_*math.sin(math.radians(a)))
    for a in (-30, 62, 128, 214): x, y = on(a, 1.42); turn(mb, [(0, 0, .7), (.075, 0, .8), (.080, .02, 1), (.022, .05, .8), (.030, .12, 1), (.018, .16, .8), (.050, .21, 1), (.045, .225, .9), (0, .22, .8)], '#5E5650', (x, y, h), PLASTER, 14); candle(mb, R, x, y, h+.215, .15)
    for a, r_, f in ((8, 1.58, '#C9A050'), (40, 1.35, '#D9C48A'), (95, 1.56, '#8E5A34'), (160, 1.40, '#C98A4A'), (196, 1.60, '#D6BE84')): x, y = on(a, r_); bowl(mb, x, y, h, .115, R.choice(('#8A5636', '#9A4E3A', '#A8794A')), f)
    for a, r_ in ((-42, 1.62), (-14, 1.60), (22, 1.63), (52, 1.62), (78, 1.30), (112, 1.60), (146, 1.62), (178, 1.58), (222, 1.62)): x, y = on(a, r_); cup(mb, x, y, h, R.choice(('#A9583A', '#8E6A4A', '#5E6E7A', '#B98A4E')), 1.1)
    x, y = on(-22, 1.36); [soft(mb, (x+s_*.12, y, h+.004), (.26, .32, .040), '#EFE2C0', 5, .02, 14, 6) for s_ in (-1, 1)]; box(mb, R, (x, y, h+.008), (.54, .36, .016), '#6E3E2C', bev=.005); quill(mb, R, x+.36, y+.02, h)
    x, y = on(90, 1.32); turn(mb, [(.070, 0, .8), (.062, .02, 1), (.045, .07, 1), (.030, .10, .9), (0, .11, .8)], BRASS, (x, y, h), PLASTER, 16); turn(mb, [(.010, .10, .7), (.018, .14, 1), (.014, .19, .9), (0, .20, .8)], '#6E4430', (x, y, h), W_PAINT[1], 10)
    return mb
def p_council_chair(R, col='#8A5836', cushion='#A8432F', style=0, cover=False):
    """Seggio di famiglia dallo schienale alto, ognuno con il suo intaglio; cover = coperto da un telo per chi non c'e' piu'. Schienale verso +Y."""
    mb = MB(); w, d, h, t = .50, .46, .47, (1.18, 1.26, 1.12, 1.22)[style % 4]; box(mb, R, (0, 0, h-.03), (w, d, .055), col, bev=.015); soft(mb, (0, -.01, h-.005), (w*.90, d*.86, .075), cushion, 4)
    for sx in (-1, 1):
        turn(mb, [(.030, 0, .7), (.040, .05, 1), (.024, .12, .8), (.038, .28, 1), (.030, h-.05, .8)], col, (sx*(w/2-.05), -d/2+.05, 0), W_PAINT[1], 10); seg(mb, R, (sx*(w/2-.04), d/2-.03, 0), (sx*(w/2-.04), d/2+.05, t), (.055, .055), col, .012); soft(mb, (sx*(w/2-.04), d/2+.052, t-.01), (.075, .075, .09), '#9A6840', 2, 0, 10, 7)
        box(mb, R, (sx*(w/2-.05), 0, .20), (.035, d-.08, .045), col, 1)
    y = lambda z: d/2-.03+.08*z/t; box(mb, R, (0, y(t-.10), t-.10), (w-.10, .045, .13), col, bev=.02); box(mb, R, (0, y(.62), .62), (w-.10, .04, .07), col, bev=.012); zc = (t-.17+.655)/2; H = t-.17-.655
    if style % 4 == 0: [box(mb, R, (x, y(zc), zc), (.050, .028, H), col, 2, bev=.008) for x in (-.13, -.045, .045, .13)]
    elif style % 4 == 1: box(mb, R, (0, y(zc), zc), (w-.14, .028, H), '#9A6840', 2, bev=.010); [soft(mb, (.075*math.cos(a), y(zc)-.018, zc-.025+.075*math.sin(a)), (.062, .025, .062), '#D2A64A', 2, 0, 8, 6) for a in (6.283*i/6 for i in range(6))]
    elif style % 4 == 2: [seg(mb, R, (s_*-.17, y(.66), .66), (s_*.17, y(t-.17), t-.17), (.04, .026), col, .008) for s_ in (-1, 1)]; soft(mb, (0, y(zc)-.012, zc-.05), (.10, .035, .10), '#4F7F78', 2, 0, 10, 7)
    else: box(mb, R, (0, y(zc), zc), (.15, .030, H), col, 2, bev=.012); [seg(mb, R, (s_*.17, y(.68), .68), (s_*.09, y(t-.18), t-.18), (.030, .026), col, .008) for s_ in (-1, 1)]; [leaf_to(mb, R, Vector((0, y(zc)-.022, zc-.10+.08*i)), Vector((s_*.075, y(zc)-.03, zc-.04+.08*i)), ('#8E9A50', '#A8A85C')) for i in range(3) for s_ in (-1, 1)]
    if cover:
        o = getattr(mb, 'cls', None); mb.cls = CLOTH_; sd = R.uniform(0, 9); W = w+.13
        def f(u, v):                                                                                 # telo buttato sullo schienale: davanti corto, dietro lungo, pieghe che si aprono in basso
            s_ = lerp(-.62, .86, v); q = abs(s_); x = W*(u-.5)*(1+.16*q); fold = .020*math.sin(u*19+sd)*min(1, q*2.2)+.012*math.sin(u*31+2*sd)*q; top = t+.045-.035*(2*u-1)**2; yb = d/2+.045
            return Vector((x, yb-.045*math.cos(min(q/.07, 1)*math.pi/2)*(0)+(-1 if s_ < 0 else 1)*(.050*min(1, q/.06)+.035*q)+fold, top-q*(1-.02*math.sin(u*9+sd))))
        with tint(mb, '#C9C2B4'): [sheet(mb, f, 30, 22, PLASTER, lambda u, v: .84+.16*math.sin(u*19+sd+1.1), lambda u, v: (.1+.5*u, .1+.7*v), flip=fl) for fl in (False, True)]
        mb.cls = o
    return mb
def p_plain_map(R, r=.98):
    """Mappa della pianura dipinta su cuoio: strade, torrente, boschi e casette intagliate come segnaposto."""
    mb = MB(); n = 54; e = lambda a: r*(.90+.06*math.sin(3*a+1)+.045*math.sin(7*a+.5)+.03*math.sin(13*a)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#C99A58'): sheet(mb, lambda u, v: (lambda a: Vector((e(a)*v*math.cos(a), .92*e(a)*v*math.sin(a), .010+.012*max(0, v-.82)*5*(.5+.5*math.sin(5*a)))))(2*math.pi*u), n, 10, PLASTER, lambda u, v: lerp(1, .78, v**4)+.10*n3((math.cos(6.283*u)*v*4, math.sin(6.283*u)*v*4, 3), 1.), lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u)), flip=True)
    mb.cls = o; ink = lambda P, w, c: [mb_quad(mb, [(p[0]-(q[1]-p[1])/L*w, p[1]+(q[0]-p[0])/L*w, .0145), (p[0]+(q[1]-p[1])/L*w, p[1]-(q[0]-p[0])/L*w, .0145), (q[0]+(q[1]-p[1])/L*w, q[1]-(q[0]-p[0])/L*w, .0145), (q[0]-(q[1]-p[1])/L*w, q[1]+(q[0]-p[0])/L*w, .0145)], c) for p, q in zip(P, P[1:]) for L in (math.dist(p, q),)]
    ink([(-.70+.07*i, .28*math.sin(i*.42)-.05*i+.42) for i in range(21)], .022, '#5E8CA6'); ink([(-.62+.08*i, -.42+.10*math.sin(i*.7)+.035*i) for i in range(15)], .009, '#8A4A34'); ink([(.05+.05*math.sin(i*.8), -.60+.09*i) for i in range(13)], .008, '#8A4A34')
    for _ in range(26): a, q = R.uniform(0, 6.28), r*math.sqrt(R.random())*.72; soft(mb, (q*math.cos(a), q*math.sin(a), .012), (.05, .045, .006), R.choice(('#7E9450', '#6A8248', '#94A05A')), 2, .1, 7, 4)
    for x, y, q in ((-.34, -.22, 0), (.22, -.10, 30), (.42, .30, -20), (-.10, .34, 12), (-.52, .20, 50), (.06, -.44, 80), (.50, -.28, 15), (-.18, .02, 40), (.20, .52, 5)):
        with put(mb, x, y, .014, q): c = R.choice(('#C9925A', '#B47A48', '#D6A468')); box(mb, R, (0, 0, .030), (.085, .065, .060), c, bev=.004); [box(mb, R, (0, s_*.020, .076), (.10, .056, .012), R.choice(('#8A3E2E', '#4E6A8A')), 0, Matrix.Rotation(-s_*.80, 4, 'X'), .003) for s_ in (-1, 1)]
    return mb
def p_seed_cabinet(R, w=1.62, h=1.72, nx=6, nz=6):
    """Mobile dei semi: cassetti dipinti a colori spenti, uno aperto, ciotole di grano in cima."""
    mb = MB(); d = .46; c = '#7A5034'; box(mb, R, (0, -d/2, h/2), (w, d, h-.04), '#5E3C28', 2, bev=.01); box(mb, R, (0, -d/2, h), (w+.12, d+.09, .07), c, bev=.02); box(mb, R, (0, -d/2, .06), (w+.08, d+.06, .12), c, bev=.02); [box(mb, R, (s_*(w/2-.02), -d-.005, h/2), (.07, .05, h-.1), c, 2, bev=.012) for s_ in (-1, 1)]
    cw, ch = (w-.14)/nx, (h-.22)/nz; cols = ('#7E8A54', '#C08F3E', '#A34B38', '#5E7F86', '#B26A3C', '#8E9A66', '#D0A654')
    for i in range(nx):
        for j in range(nz):
            x, z = -w/2+.07+cw*(i+.5), .14+ch*(j+.5); op = .16 if (i, j) == (4, 2) else .05 if (i, j) == (1, 4) else 0; box(mb, R, (x, -d-.012-op, z), (cw-.022, .035, ch-.022), R.choice(cols), bev=.010); box(mb, R, (x, -d-.032-op, z+.01), (cw*.42, .010, ch*.26), '#E6D6AE', bev=.003); soft(mb, (x, -d-.055-op, z-.075), (.032, .034, .032), BRASS, 2, 0, 9, 6)
            if op > .1: box(mb, R, (x, -d-op/2, z-ch*.2), (cw-.05, op, ch*.5), '#8A6040'); soft(mb, (x, -d-op/2, z), (cw-.07, op-.02, .06), '#C9A050', 3, .08, 12, 6)
    for x, f in ((-.50, '#D6B25E'), (.02, '#B0713C'), (.50, '#E0CC94')): bowl(mb, x, -d/2-.02, h+.035, .15, '#8E5C38', f)
    return mb
def p_bell_rope(R, L=4.4):
    """Corda della campanella con nodo e fiocco; origine al gancio."""
    mb = MB(); rope(mb, (0, 0, 0), (0, 0, -L), '#CDAA6C', .026, round(L*6)); soft(mb, (0, 0, -L-.06), (.11, .11, .13), '#CDAA6C', 2, .06, 12, 8); [rod(mb, (.02*math.cos(a), .02*math.sin(a), -L-.05), (.05*math.cos(a), .05*math.sin(a), -L-.27), .009, '#D8B87C', n=5) for a in (.7*i for i in range(9))]; turn(mb, [(.04, -L-.10, .8), (.045, -L-.08, 1), (.04, -L-.06, .8)], '#A8432F', reg=PLASTER, n=12)
    return mb
def tied_sack(mb, R, x, y, s, tie):
    sack(mb, R, x, y, s, R.choice(('#D6BE92', '#C9AE80', '#DCC8A0'))); turn(mb, [(.11*s, .42*s, .8), (.13*s, .45*s, 1), (.11*s, .48*s, .8)], tie, (x, y, 0), PLASTER, 12)
def p_ring_chandelier(R, r=1.0, drop=2.3, k=12):
    """Corona di ferro battuto a k candele, tre catene e anello di raccolta."""
    mb = MB(); z = -drop; n = 48; rod(mb, (0, 0, 0), (0, 0, -.10), .03); chain(mb, [(0, 0, -.08), (0, 0, z+.98)], .05); ring_rod(mb, (0, 0, z+.94), .07, .014, IRONC, 16, 'y')
    for a, b, h_ in ((r-.012, r+.012, .085), (r+.004, r+.030, .022)):
        for dz in ((0,) if h_ > .05 else (-.045, .045)): turn(mb, [(a, z+dz-h_/2, .7), (b, z+dz-h_/2, .8), (b, z+dz+h_/2, 1), (a, z+dz+h_/2, .9), (a, z+dz-h_/2, .7)], IRONC, reg=PLASTER, n=n)
    for i in range(4): a = math.pi*i/2+.26; chain(mb, [(r*math.cos(a), r*math.sin(a), z+.05), (.06*math.cos(a), .06*math.sin(a), z+.90)], .045); rod(mb, (0, 0, z-.01), (r*math.cos(a), r*math.sin(a), z-.01), .011)
    turn(mb, [(0, z-.10, .7), (.05, z-.07, .9), (.07, z, 1), (.05, z+.05, .9), (0, z+.08, 1)], IRONC, reg=PLASTER, n=16)
    for i in range(k):
        a = 6.2832*(i+.5)/k; x, y = (r+.075)*math.cos(a), (r+.075)*math.sin(a); tube(mb, [(r*math.cos(a), r*math.sin(a), z-.03), ((r+.05)*math.cos(a), (r+.05)*math.sin(a), z-.05), (x, y, z+.045)], .011, .009, IRONC, 6, PLASTER); turn(mb, [(0, z+.045, .7), (.048, z+.05, .9), (.056, z+.075, 1), (.044, z+.066, .8), (0, z+.064, .8)], IRONC, (x, y, 0), PLASTER, 14); candle(mb, R, x, y, z+.062, .13+.03*(i % 3)); soft(mb, (r*math.cos(a+.26), r*math.sin(a+.26), z-.018), (.05, .05, .036), '#77757C', 2, 0, 8, 5)
    return mb
def elders_hall(R):
    rm = Room('elders_hall'); X, Y, h, zr, w = 5.0, 3.7, 3.45, 6.55, '#7E5032'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, 5.); lime = ('#E2D2AE', '#D8C6A0', '#EADCBC', '#CFBB94', '#DDCCA6'); blue = ('#466E9E', '#527AA8', '#3E6492', '#4A7098')
    fl_slabs(b, R, B, .72, ('#C9A878', '#BE9A6A', '#D2B486', '#B8925F', '#C4A274'), .10, .014); under(b, B, '#7A6248'); rim(rm, R, B, w, '#D8C6A0', .26); F = wall_frames(-X, X, -Y, Y)
    win = {'WallBack': [(t, 1.28, .86, 1.78, 1.35) for t in (3.95, 6.05, 8.15)], 'WallFront': [(t, 1.28, .70, 1.25, 1.0) for t in (1.7, 3.05, 6.95, 8.3)], 'WallRight': [(t, 1.28, .70, 1.25, 1.0) for t in (2.05, 5.35)], 'WallLeft': []}
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            block_wall(mb, R, W, h+.05, lime, win[g], .46, .24, .016, back='#CDBC98')
            for i, (t, z, ww, hh, k) in enumerate(win[g]):
                with put(mb, t, 0, z): recess(mb, R, ww, hh, .20, k, 0., '#D8C8A6', .7, ('#EFE2C4', '#E2D3B0'), .13, .86); arch_view(mb, R, ww, hh, k, .17, i+t); box(mb, R, (0, -.09, -.05), (ww+.34, .26, .10), '#E6D8B8', bev=.02)
            wainscot(mb, R, W, 1.02, gaps={'WallFront': ((X-.98, X+.98),), 'WallLeft': ((2.42, 4.92),)}.get(g, ()))
            box(mb, R, (W/2, -.07, h-.04), (W, .20, .20), w, bev=.03)
    with put(rm.g['WallFront'], X, -Y, 0, 180): door_in(rm.g['WallFront'], R, X, 1.40, 2.45, '#7A4A30', stones='#DCCAA4')
    gable_in(rm, R, -X, X, Y, h, zr, w, blue, gcol='#DFCFAC', cover='#4F6F9A', over=.22, rafters=13, collar=False); Yr = Y+.22; zf = lambda y: h+(zr-h)*(1-abs(y)/Yr)
    for q in (.30, .62):
        for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')): box(rm.g[g], R, (0, sg*Yr*(1-q), lerp(h, zr, q)-.10), (2*X, .13, .15), w, 0, Matrix.Rotation(-sg*math.atan2(zr-h, Yr), 4, 'X'), .02)
    for x in (-3.55, -1.18, 1.18, 3.55):                                                             # capriate a sbalzo: mensola, monaco, saette curve, catena alta
        for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):
            m = rm.g[g]; P = lambda y, z: (x, sg*y, z); seg(m, R, P(Y, h+.02), P(.05, zr-.24), (.24, .26), w, .03); box(m, R, P(Y-.62, h-.02), (.26, 1.42, .26), '#8A5A38', 1, bev=.035); box(m, R, P(Y-1.36, h-.02), (.30, .10, .30), '#9A6840', 1, bev=.03)
            box(m, R, P(Y-1.22, (h+zf(Y-1.22))/2-.02), (.19, .19, zf(Y-1.22)-h-.05), w, 2, bev=.025); curve_seg(m, R, P(Y-.06, h-1.25), P(Y-.16, h-.30), P(Y-1.08, h-.12), (.17, .20), '#8A5A38'); box(m, R, P(Y-.09, h-1.28), (.26, .22, .20), '#9A6840', 0, bev=.03)
            curve_seg(m, R, P(Y-1.22, h+.18), P(1.55, zr-1.15), P(.42, zr-1.02), (.16, .20), '#8A5A38', 7); turn(m, [(0, -.19, .7), (.07, -.17, .9), (.085, -.10, 1), (.05, -.04, .8), (.10, 0, 1)], '#9A6840', P(Y-1.22, h-.13), W_PAINT[1], 14)
        m = rm.g['WallBack']; box(m, R, (x, 0, zr-.98), (.18, 1.9, .20), w, 1, bev=.03); box(m, R, (x, 0, zr-.58), (.16, .16, .72), w, 2, bev=.02)
    gr = rm.g['WallRight']                                                                           # trifora del timpano
    with put(gr, X, 0, 0, -90):
        for t, z, ww, hh in ((-.98, 3.72, .52, 1.12), (0, 3.72, .62, 1.72), (.98, 3.72, .52, 1.12)):
            with put(gr, t, -.03, z): arch_view(gr, R, ww, hh, 1.0, -.012, t); arch_ring(gr, R, ww, hh, 1., 0, ('#EFE2C4', '#E2D3B0'), .13, -.05, dep=.14); box(gr, R, (0, -.08, -.05), (ww+.30, .20, .10), '#E6D8B8', bev=.02)
    # camino, ballatoio e corda
    on_wall(rm, F, 'WallLeft', p_inn_fireplace(R, 2.70, True), 3.67, out=.02); gl = rm.g['WallLeft']; gz, gx = 2.86, -X+.98
    [box(gl, R, (lerp(-X, gx, (i+.5)/5), 0, gz), ((gx+X)/5-.006, 2*Y-.04, .055), R.choice(('#A8764A', '#9A6A40', '#B58252')), 1, bev=.008) for i in range(5)]; box(gl, R, (gx, 0, gz-.10), (.14, 2*Y, .20), w, 1, bev=.03)
    for y in (-3.45, -1.55, 1.55, 3.45): box(gl, R, ((gx-X)/2, y, gz-.11), (gx+X, .14, .16), w, 0, bev=.02); curve_seg(gl, R, (-X+.06, y, gz-.95), (-X+.16, y, gz-.24), (gx-.12, y, gz-.20), (.12, .14), '#8A5A38')
    ly = -2.62; n = 7
    for y0, y1 in ((-Y+.06, ly-.36), (ly+.36, Y-.06)): k = max(1, round((y1-y0)/1.05)); [box(gl, R, (gx, lerp(y0, y1, i/k), gz+.44), (.09, .09, .90), w, 2, bev=.018) for i in range(k+1)]; [box(gl, R, (gx, (y0+y1)/2, gz+z), (.07, y1-y0, .08), '#9A6840', 1, bev=.016) for z in (.44, .88)]
    rm.put(p_ladder(R, gz+.75, .52, .95, '#8A5A38'), gx+.05, ly, 90); rm.put(p_bell_rope(R, 4.55), -2.60, -1.75, 0, zr-.42, 'WallBack', False); box(rm.g['WallBack'], R, (-2.60, -.90, zr-.42), (.14, 1.9, .14), w, 1, bev=.02)
    on_wall(rm, F, 'WallBack', p_barn_tools(R, 2.0), 1.55, 1.12, out=.04, solid=False)
    # consiglio: tavolo, seggi, mappa
    cx, cy = 1.05, .18; rm.put(p_council_table(R), cx, cy, 0, 0, 'Base', False); rm.put(p_plain_map(R), cx, cy, 14, .030, 'Base', False)
    for i in range(20): a = math.radians(lerp(-50, 230, i/19)); x, y = cx+1.45*math.cos(a), cy+1.45*math.sin(a); rm.box((x-.24, y-.24, 0), (x+.24, y+.24, .82))
    A = [lerp(-46, 226, i/11) for i in range(12)]; cu = ('#A8432F', '#4E6A8A', '#7E8A4A', '#C9973E', '#8A4258', '#4F7F78', '#B8673A', '#5E7F96', '#A34B38', '#D0A654', '#6A7F4A', '#7A4668')
    for i, a in enumerate(A):
        empty = i in (4, 5, 7, 8); r_ = 2.16+R.uniform(-.03, .06); q = math.radians(a); rm.put(p_council_chair(R, ('#8A5836', '#7A4A2E', '#9A6840', '#6E4630')[(i*5) % 4], cu[i], i, empty), cx+r_*math.cos(q), cy+r_*math.sin(q), a-90+R.uniform(-9, 9)+(180 if empty and i in (5, 7) else 0))
    rm.put(p_rug(R, 4.1, 1.25, ('#A8432F', '#D9B878', '#9A3E30', '#5E7F96', '#A8432F')), cx-1.05, -1.72, 90 if False else 90, .026, solid=False)
    on_wall(rm, F, 'WallLeft', p_seed_cabinet(R), 1.38, out=.10) if False else on_wall(rm, F, 'WallBack', p_seed_cabinet(R, 1.50, 1.66), 1.62-.72, out=.10) if False else rm.put(p_seed_cabinet(R), -X+.11, 2.62, 90)
    m = MB(); [tied_sack(m, R, x, y, s_, c) for x, y, s_, c in ((0, 0, 1.05, '#A8432F'), (.44, .08, .95, '#4E6A8A'), (.20, -.38, .88, '#C9973E'), (.66, -.30, .80, '#7E8A4A'))]; rm.put(m, -X+.45, -1.42, 80); crumbs(b, R, -X+1.35, -1.25, .012, .5, .4, 60, '#D6B25E')
    rm.put(p_barrel(R, .28, .66), -X+.40, 1.55-.02); on_wall(rm, F, 'WallRight', p_bench(R, 1.7, .32, .45, '#8A5836'), 3.7, out=.36); on_wall(rm, F, 'WallRight', p_tossed_cloak(R, .55, .60, .45, .32, '#B9B2A4'), 4.15, out=.36, solid=False)
    on_wall(rm, F, 'WallBack', p_trunk(R, .95, .52, .56, '#5E7F86'), 9.2, out=.42); on_wall(rm, F, 'WallFront', p_pegs(R, 1.0, ((-.30, .30, .95, '#5E7A4E'), (.02, .28, .88, '#A34B38'), (.32, .30, .92, '#4E5E7A'))), 9.35, 1.72, out=.09, solid=False); on_wall(rm, F, 'WallFront', p_stick_stand(R), 6.45-.25, out=.30)
    # angoli vissuti: scrittoio delle quote, candelieri, seduta davanti al fuoco
    on_wall(rm, F, 'WallFront', p_desk(R), 8.0, out=.30); m = p_stool(R, .19, .46, '#7A4A2E', '#4E6A8A'); rm.put(m, -2.95, -2.42); rm.put(p_rug(R, 1.75, 1.05, ('#4E6A8A', '#D9B878', '#7E8A4A', '#A8432F', '#3E5876')), -2.95, -2.50, 3, .026, solid=False)
    rm.put(p_candle_stand(R), -4.55, -2.55); rm.put(p_candle_stand(R), 4.52, 2.05); rm.put(p_flag_basket(R), 4.50, -3.15); rm.put(p_rug_oval(R, .92, .62, ('#A8432F', '#D9C08A', '#4E6A8A')), -3.35, .05, 90, .026, solid=False); rm.put(p_armchair(R, '#7E8A4A', '#A8432F'), -3.05, .95, 38)
    m = MB(); [book(m, R, 0, 0, .046*i, c, (.26-.02*i, .20-.015*i, .045), 14*i) for i, c in enumerate(('#6E3A30', '#3E5E6E', '#7E7A3E', '#A87A3E'))]; rm.put(m, 3.55, -3.28, 20, .02, solid=False)
    # luci
    m = p_ring_chandelier(R, .95, 2.35); m.hung = True; rm.put(m, cx, cy, 0, zr-.18, 'Ceiling', False)
    for t in (5.0, 7.1): on_wall(rm, F, 'WallBack', p_wall_lantern(R), t, 1.82, out=.04, solid=False)
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.7, 1.82, out=.04, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 3.72, 1.82, out=.04, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 6.28, 1.82, out=.04, solid=False)
    rm.light('omni', (-X+1.0, .02, .75), '#FF8A3A', 2.4, 4.8, True); rm.light('omni', (cx, cy, zr-2.25), '#FFB45E', 3.4, 8.0); rm.light('omni', (cx, cy+.2, 1.55), '#FFB45E', .6, 3.4)
    for x, y in ((0, Y-.45), (2.1, Y-.45), (X-.45, 0), (1.28, -Y+.45), (-1.28, -Y+.45)): rm.light('omni', (x, y, 1.80), '#FFB45E', 1.0, 3.8)
    rm.exits += [dict(to='outside', at=[0, 0, Y-.12])]; rm.info.update(size=[2*X, 2*Y, zr], spawn=[-.35, .05, Y-1.0], cam='corner', sky=1.35); return rm
# ---------- cantina della comunita'
def toy_horse(mb, R, x, y, z, s=1., rz=0, col='#B98A56'):
    """Cavallino di legno su ruote, con la criniera di lana."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4)
    box(mb, R, (0, 0, .055), (.34, .13, .022), '#8A4A34', bev=.006); [turn_x(mb, (0, 0, 0), .01, .01) if False else None for _ in ()]
    for sx in (-1, 1):
        rod(mb, (sx*.12, -.085, .035), (sx*.12, .085, .035), .008, IRONC)
        for sy in (-1, 1):
            with put(mb, sx*.12, sy*.078, .035, 0, 90) if False else put(mb, sx*.12, sy*.078, .035): turn_disc(mb, .035, .016, '#5E7F86')
        [box(mb, R, (sx*.085, sy*.032, .13), (.030, .026, .14), col, 2, bev=.007) for sy in (-1, 1)]
    soft(mb, (0, 0, .17), (.27, .115, .125), col, 2.6, .02, 16, 9); seg(mb, R, (.10, 0, .24), (.165, 0, .36), (.07, .085), col, .02); soft(mb, (.195, 0, .335), (.15, .070, .078), col, 2.6, .02, 12, 8); [soft(mb, (.145, sy*.022, .400), (.022, .018, .045), col, 2, 0, 7, 5) for sy in (-1, 1)]
    [soft(mb, (lerp(.06, .125, i/5), 0, lerp(.27, .39, i/5)), (.035, .030, .050), '#5A3A2A', 2, .1, 7, 5) for i in range(6)]; [rod(mb, (-.13, .008*i, .26), (-.19, .016*i, .13), .007, '#5A3A2A', n=5) for i in (-1, 0, 1)]; [soft(mb, (.225, sy*.034, .372), (.013, .010, .013), '#2B1D14', 2, 0, 6, 4) for sy in (-1, 1)]; soft(mb, (-.01, 0, .272), (.12, .122, .032), '#A8432F', 3, .02, 12, 6); mb.M = o
def turn_disc(mb, r, t, col):
    """Dischetto con asse Y centrato nell'origine locale."""
    n = 16; vs = [(r*q*math.cos(6.283*i/n), y, r*q*math.sin(6.283*i/n)) for y, q in ((-t/2, .86), (-t/4, 1), (t/4, 1), (t/2, .86)) for i in range(n)]
    with tint(mb, col): mb.add(vs, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n)), tuple(3*n+i for i in range(n))[::-1]], [uv(W_PAINT[1], .4+x, .4+z) for x, _, z in vs], [.9]*len(vs), smooth=False)
def p_cradle(R, blanket='#7E94A8', col='#A8764A'):
    """Culla a dondolo con coperta lavorata a maglia."""
    mb = MB(); L, w = .82, .44
    for sx in (-1, 1):
        x = sx*L/2; box(mb, R, (x, 0, .34), (.035, w+.06, .34), col, 1, bev=.012); soft(mb, (x, 0, .47), (.045, w*.72, .16), col, 3, 0, 16, 8); n = 9; P = [(x, .33*math.sin(t), .43-.43*math.cos(t)) for t in (lerp(-.92, .92, i/n) for i in range(n+1))]; [seg(mb, R, p, q, (.040, .055), '#8A5836', .010) for p, q in zip(P, P[1:])]; box(mb, R, (x, 0, .12), (.035, .10, .20), col, 2)
    for sy in (-1, 1):
        for i in range(8): box(mb, R, (lerp(-L/2+.06, L/2-.06, i/7), sy*(w/2+.02), .34), (.050, .022, .24), R.choice((col, '#B58252')), 2, Matrix.Rotation(-sy*.16, 4, 'X'), .008)
        [box(mb, R, (0, sy*(w/2+dy), z), (L, .035, .040), '#8A5836', bev=.010) for z, dy in ((.22, 0), (.46, .04))]
    box(mb, R, (0, 0, .20), (L-.02, w-.02, .025), col); soft(mb, (0, 0, .21), (L-.06, w-.04, .11), '#EFE4CC', 4, .02); soft(mb, (-L/2+.15, 0, .29), (.20, .28, .09), '#F4ECD8', 3, .04); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for i in range(9): soft(mb, (-.08+.052*i, 0, .285-.002*i), (.062, w-.01, .070), (blanket, '#E6DCC4', '#A8554A')[(i//2) % 3], 3.4, .05, 16, 7)
    with put(mb, .20, -w/2-.055, .505): drape(mb, .34, .30, blanket, .10, 0, 2, .012)
    mb.cls = o; return mb
def p_sand_jars(R, n=6, step=.50):
    """Orci sigillati affondati nella sabbia, ognuno con il cappuccio di stoffa legato."""
    mb = MB(); L = n*step+.3; cols = ('#A8432F', '#5E8C9A', '#7E9ABA', '#D0A03E', '#B8673A', '#6E8450')
    with tint(mb, '#C9A468'): sheet(mb, lambda u, v: Vector((L*(u-.5), lerp(.46, -.52, v), .22*math.sin(math.pi*min(1, v*1.05))**.6*(1-.15*abs(2*u-1)**3)+.030*n3((u*9, v*4, 1), 1.)-.02)), 44, 16, PLASTER, lambda u, v: .86+.20*n3((u*22, v*10, 2), 1.), lambda u, v: (tri_wave(u*3), v), flip=True)
    for i in range(n):
        x, y, s = -L/2+.40+step*i, R.uniform(-.06, .08), R.uniform(.92, 1.10); c = R.choice(('#B8693E', '#A8583A', '#C47A4A')); t = cols[i % 6]
        turn(mb, [(.14*s, .02, .6), (.215*s, .18*s, .9), (.225*s, .30*s, 1), (.18*s, .44*s, 1), (.115*s, .53*s, .9), (.125*s, .57*s, 1)], c, (x, y, 0), PLASTER, 26, sm=2); turn(mb, [(.150*s, .475*s, .7), (.158*s, .50*s, .9), (.126*s, .545*s, .8), (.138*s, .59*s, 1), (.120*s, .625*s, 1), (0, .64*s, 1)], t, (x, y, 0), PLASTER, 22, wob=.05); ring_rod(mb, (x, y, .548*s), .130*s, .011, '#E0CDA0', 20)
        for k in range(7): a = .9*k+i; box(mb, R, (x+.150*s*math.cos(a), y+.150*s*math.sin(a), .470*s), (.055, .010, .07), t, 2, Matrix.Rotation(a+math.pi/2, 4, 'Z'), .003)
    return mb
def fill_store(mb, R, w, k):
    """Dispensa comune: forme di formaggio, candele a mazzi, vasi di miele, coperte."""
    k %= 4
    if k == 0: fill_linen(mb, R, w, 0)
    elif k == 1:
        for i in range(max(2, int(w/.24))): x = -w/2+w*(i+.5)/int(w/.24); turn(mb, [(0, 0, .6), (.105, 0, .7), (.11, .05, 1), (.105, .10, 1), (0, .10, .95)], R.choice(('#E0B84E', '#D8A83E', '#E8C868')), (x, 0, 0), PLASTER, 18)
    elif k == 2: [jar(mb, -w/2+w*(i+.5)/8, R.uniform(-.03, .03), 0, R.choice(('#D8932E', '#C97E22', '#E0A640')), .17, .058, .8, '#E6D6AE') for i in range(8)]
    else:
        for i in range(5):
            x = -w/2+w*(i+.5)/5; [turn(mb, [(0, 0, .8), (.014, 0, .9), (.012, q, 1), (0, q+.01, 1)], '#F0E4C4', (x+dx, dy, 0), PLASTER, 7) for dx, dy, q in ((R.uniform(-.045, .045), R.uniform(-.04, .04), R.uniform(.16, .22)) for _ in range(8))]; ring_rod(mb, (x, 0, .08), .055, .007, '#A8432F', 14)
def p_store_rack(R, w=1.15, h=1.95, n=4, first=0):
    """Scaffale di quercia della dispensa comune, addossato al muro."""
    mb = MB(); d = .36; c = '#7A5034'; [box(mb, R, (s_*(w/2-.03), -d/2+q, h/2), (.07, .07, h), c, 2, bev=.012) for s_ in (-1, 1) for q in (-d/2+.03, d/2-.05)]; box(mb, R, (0, -.015, h/2), (w-.06, .025, h-.06), '#5A3A28', 2)
    for k in range(n):
        z = .16+(h-.24)*k/n; box(mb, R, (0, -d/2, z), (w, d, .045), R.choice((c, '#84583A')), bev=.010)
        with put(mb, 0, -d/2-.02, z+.024): fill_store(mb, R, w-.16, k+first)
    box(mb, R, (0, -d/2, h), (w+.06, d+.04, .05), c, bev=.014); return mb
def padlock(mb, R, x, y, z, s=1.):
    box(mb, R, (x, y, z), (.075*s, .032, .085*s), '#6A625C', 2, bev=.010); ring_rod(mb, (x, y, z+.050*s), .026*s, .007, IRONC, 14, 'y'); soft(mb, (x, y-.017, z-.012), (.014, .008, .022), '#241A14', 2, 0, 7, 5)
def p_weights_table(R):
    """Tavolo dei conti: pesi di pietra con anello, bacchette incise, monete, foglietti, candela."""
    mb = p_table(R, 1.40, .74, .78, '#8E5E3A'); h = .78; merge(mb, p_scoop(R), .46, -.20, h, 30)
    for i in range(5): s = .055+.012*i; x = -.52+.135*i; turn(mb, [(0, 0, .7), (s*.9, 0, .8), (s, .02, 1), (s*.8, .055+.02*i, 1), (0, .06+.02*i, .95)], '#6E747C', (x, .20, h), S_PAINT[1], 14); ring_rod(mb, (x, .20, h+.075+.02*i), .018, .005, IRONC, 10, 'y')
    for i in range(9): rod(mb, (-.30+.022*i, -.24+R.uniform(-.02, .02), h+.010+.012*(i % 2)), (-.10+.022*i, -.05+R.uniform(-.02, .02), h+.010+.012*(i % 2)), .009, R.choice(('#D0A468', '#B98A52', '#E0BC84')), n=6)
    candle(mb, R, .22, .16, h, .17); sheets(mb, R, .10, -.16, h, 3); coins(mb, R, -.52, -.12, h, 6); return mb
def stone_box(mb, R, c, s, col, bev=.035):
    """Concio squadrato di pietra (centro e dimensioni), con spigoli consumati."""
    vouss(mb, R, c, (1, 0, 0), (0, 0, 1), s[0], s[1], s[2], col) if bev < .03 else tile(mb, R, rect_poly(c[0]-s[0]/2, c[0]+s[0]/2, c[1]-s[1]/2, c[1]+s[1]/2), col, S_PAINT, c[2]+s[2]/2, bev=bev, h=s[2], gap=.002)
def day_stair(rm, R, x, y0, y1, w, z, cols, wood):
    """Scala di pietra lungo +Y che sale a una botola aperta: luce del giorno in cima, corrimano di legno."""
    b = rm.g['Base']; k = rm.g['WallBack']; n = round(z/.20); L = y1-y0
    for i in range(n):
        ya = lerp(y0, y1, i/n); za = z*(i+1)/n; stone_box(b, R, (x, (ya+y1)/2 if i > n-3 else ya+L/n*.5, za-.09), (w, L/n+.03, .18), R.choice(cols), .03)
    for s_ in (-1, 1):                                                                             # fianchi pieni
        for i in range(n):
            ya, yb = lerp(y0, y1, i/n), lerp(y0, y1, (i+1)/n); m = max(1, round((z*(i+1)/n-.16)/.26)); H = z*(i+1)/n-.17
            if s_ < 0 and H > .05: [stone_box(b, R, (x-w/2+.11, (ya+yb)/2, H*(j+.5)/m), (.20, yb-ya-.004, H/m-.004), R.choice(cols), .02) for j in range(m)]
        X_ = x+s_*(w/2-.05); [seg(b, R, (X_, lerp(y0, y1, t), z*t+.05), (X_, lerp(y0, y1, t), z*t+1.0), (.07, .07), wood, .012) for t in ((.06, .5, .94) if s_ < 0 else (.06, .94))]; seg(b, R, (X_, y0-.05, .98), (X_, y1, z+.92), (.08, .09), wood, .016)
    A, B_ = Vector((0, y1-.95, z+.62)), Vector((0, y1+.12, z+.30)); P = lambda u, t: tuple(A.lerp(B_, t)+Vector((x+u*w/2, 0, 0)))     # cielo oltre la botola, col telaio
    with glow(k, '#CFE4F4'): quad(k, [P(-.9, 0), P(.9, 0), P(.9, 1), P(-.9, 1)][::-1], PLASTER, 1.)
    for a, c in ((P(-1, 0), P(1, 0)), (P(-1, 1), P(1, 1)), (P(-.95, 0), P(-.95, 1)), (P(.95, 0), P(.95, 1))): seg(k, R, a, c, (.12, .14), wood, .02)
    L_ = P(-1, 0), P(1, 0); WINDOWS.append((k.M @ Matrix.Translation((x, y1-.45, z+.25)) @ Matrix.Rotation(math.radians(-60), 4, 'X'), .9, .8))
    rm.box((x-w/2, y0+.1, 0), (x+w/2, y1+.4, 2.2))
def elders_cellar(R):
    rm = Room('elders_cellar'); X, Y, yv, zs, rise, w = 3.5, 2.55, 1.275, 1.95, 1.02, '#7A5236'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, 3.2); oc = ('#D2AA6E', '#C69C60', '#DCB67C', '#BA8F54', '#CFA468')
    fl_earth(b, R, -X-.1, X+.1, -Y-.1, Y+.1, '#A67A4A', '#8A6038'); fl_slabs(b, R, B, .62, ('#C2A074', '#B5926A', '#CDAE84'), .20, .035, lambda x, y: x > -.9+.8*math.sin(y*2.1) and not (x < .6 and y > 1.1)); rim(rm, R, B, w, '#C69C60', .24); F = wall_frames(-X, X, -Y, Y)
    top = lambda u: zs+rise*math.sqrt(max(0, 1-((u % yv*1.-0)/yv-0)**2)) if False else zs+rise*math.sqrt(max(0, 1-(((u % (2*yv))-yv)/yv)**2))
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            if g in ('WallLeft', 'WallRight'): block_wall(mb, R, W, zs+rise, oc, (), .44, .23, .035, top=top, back='#9A7444')
            else: block_wall(mb, R, W, zs+.06, oc, (), .44, .23, .035, back='#9A7444')
    day_stair(rm, R, X-.60, -.75, 2.15, 1.06, 2.05, ('#D2AA6E', '#C69C60', '#DCB67C'), w)
    for q, gs in ((yv, ('WallBack', 'Ceiling')), (-yv, ('Ceiling', 'Ceiling'))):                     # due volte affiancate
        o = [(g, rm.g[g].M.copy()) for g in set(gs)]
        for g, M in o: rm.g[g].M = M @ Matrix.Translation((0, q, 0))
        x_vault(rm, R, X, yv, zs, rise, oc, .50, 7, gs, back='#9A7444'); x_ribs(rm, R, (-X+.15, -1.75, .25, X-.15), yv, zs, rise, ('#E2C08A', '#D6B27A'), .24, .14, 13, gs)
        for g, M in o: rm.g[g].M = M
    px = (-1.75, .25, 2.25)
    for i in range(16): x = -X+2*X*(i+.5)/16; stone_box(rm.g['WallBack'], R, (x, 0, zs+.05), (2*X/16-.005, .40, .30), R.choice(oc))
    for x in px[:2]:                                                                                 # pilastri quadrati a spigoli smussati
        for k in range(6): stone_box(b, R, (x, 0, .26+.27*k), (.38+R.uniform(-.012, .012), .38+R.uniform(-.012, .012), .262), R.choice(oc))
        for z, s_, t in ((.065, .56, .13), (1.68, .46, .10), (1.80, .56, .15)): stone_box(b, R, (x, 0, z), (s_, s_, t), '#E2C08A')
        rm.box((x-.24, -.24, 0), (x+.24, .24, 2.))
        for s_ in (-1, 1): curve_seg(b, R, (x+s_*.20, 0, 1.30), (x+s_*.26, 0, 1.78), (x+s_*.72, 0, 1.86), (.13, .13), w, 5)
    # merci
    rm.put(p_sand_jars(R, 6, .47), -X+.62, .92, 90) if False else on_wall(rm, F, 'WallLeft', p_sand_jars(R, 5, .47), 3.62, out=.56)
    on_wall(rm, F, 'WallBack', p_store_rack(R, 1.15, 1.88, 4, 1), 2.02, out=.06); on_wall(rm, F, 'WallBack', p_store_rack(R, 1.10, 1.82, 4, 2), 3.42, out=.06); on_wall(rm, F, 'WallBack', p_store_rack(R, 1.05, 1.88, 4, 0), 4.65, out=.06)
    m = p_trunk(R, 1.20, .62, .72, '#7E5236'); [padlock(m, R, x, -.37, .34, s_) for x, s_ in ((-.30, 1.1), (0, 1.35), (.30, .95))]; rm.put(m, -.72, 1.28, 6)
    rm.put(p_weights_table(R), .95, -1.10, -10); rm.put(p_stool(R, .17, .42, '#8E5C36'), 1.35, -1.85, 20); rm.put(p_handcart(R, '#CDB083'), -1.55, -1.62, 24); on_wall(rm, F, 'WallRight', p_handcart(R, None), 3.35, out=.85) if False else rm.put(p_cradle(R), 2.78, -2.14, 6)
    m = p_crate(R, .55, .36, None); o_ = p_fiddle(R); o = m.M.copy(); m.M = Matrix.Translation((.05, -.10, .42)) @ Matrix.Rotation(math.radians(-72), 4, 'X') @ Matrix.Translation((0, .1, .30)); merge(m, o_, 0, 0, 0); m.M = o; rm.put(m, 1.98, 2.10, 8)
    m = MB(); boots(m, R, 0, 0, 0, '#7A4A30', 20); boots(m, R, .36, .16, 0, '#5E4636', -35); boots(m, R, -.30, .22, 0, '#8E5C3A', 60); folded(m, R, .10, .48, 0, .32, .26, 4); toy_horse(m, R, .62, -.12, 0, 1., 25); [box(m, R, (x, y, .30+.01*i if i < 0 else z), (.055, .032, .003), '#EFE2C0', bev=.001) for i, (x, y, z) in enumerate(((.12, .32, .13), (.44, .04, .012), (-.12, -.06, .012)))]; rm.put(m, .15, -2.02, 0, 0, 'Base', False); rm.box((-.35, -2.3, 0), (.95, -1.45, .3))
    rm.put(p_barrel(R, .25, .60), -3.05, -.62); rm.put(p_basket(R, .24, .26, 'straw'), -2.55, -.40); rm.put(p_basket(R, .26, .28, '#C98A4A'), -3.02, -2.05); m = MB(); tied_sack(m, R, 0, 0, .95, '#A8432F'); tied_sack(m, R, .42, .06, .85, '#4E6A8A'); rm.put(m, -2.45, -2.18); rm.put(p_basket(R, .22, .24, 'straw'), .95, 1.55)
    on_wall(rm, F, 'WallFront', p_provisions_rack(R, 1.6), 3.5, 1.80, out=.04, solid=False); on_wall(rm, F, 'WallRight', p_straw(R, 'broom'), 2.62, 1.45, out=.05, solid=False); on_wall(rm, F, 'WallFront', p_logs(R, .9, 3), 5.9, out=.05); straw_litter(b, R, -3.2, 3.2, -2.3, 2.3, 200, .012)
    for x, y in ((-.75, yv), (1.35, -yv+.15)): rm.put(p_hanging_lantern(R, .85), x, y, 0, zs+rise-.03, 'Ceiling' if y < 0 else 'WallBack', False); rm.light('omni', (x, y, zs+rise-1.02), '#FFB45E', 1.6, 4.6)
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 1.28, 1.60, out=.05, solid=False); rm.light('omni', (-X+.42, -1.27, 1.55), '#FFB45E', 1.7, 3.6); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 4.05, 1.60, out=.05, solid=False); rm.light('omni', (X-.42, -1.50, 1.55), '#FFB45E', 1.5, 3.4)
    rm.exits += [dict(to='outside', at=[X-.60, 0, .95])]; rm.info = dict(size=[2*X, 2*Y, zs+rise], spawn=[X-.75, .05, 1.35], cam='corner', sky=1.6, stair=[[X-.60, -.80, 0], [X-.60, 2.15, 2.05], 1.06]); return rm
# ---------- casa torre
def checked_cloth(mb, R, r, h, drop=.34, cols=('#E2D6BC', '#B8443A', '#54789A'), cell=.115):
    """Tovaglia tonda a quadri che ricade a pieghe dal tavolo di raggio r alto h."""
    sd = R.uniform(0, 9); W, A, B_ = (hx(c) for c in cols); o = getattr(mb, 'cls', None); t0 = getattr(mb, 't', None); mb.cls = CLOTH_; mb.t = None; L = r+drop
    def f(u, v, e=0.):
        a, q = 2*math.pi*u, v*L; k = max(0, q-r)/drop; fo = math.sin(a*9+sd)*.6+.4*math.sin(a*14+2*sd); rr = min(q, r+.012)+(.012+.055*k*(1+fo)*.5+.03*k)*(q > r)-e
        return Vector((rr*math.cos(a), rr*math.sin(a), h+.008-e-(max(0, q-r)*(1-.05*fo) if q > r else 0)+.002*math.sin(a*5+q*20)))
    def c(u, v):
        a, q = 2*math.pi*u, v*L; i, j = (math.floor(q*g/cell+.25) % 4 for g in (math.cos(a), math.sin(a))); x = W
        if i == 0: x = tuple(p*.45+z*.55 for p, z in zip(x, A))
        if j == 0: x = tuple(p*z**.6 for p, z in zip(x, A))
        if i == 2: x = tuple(p*.72+z*.28 for p, z in zip(x, B_))
        if j == 2: x = tuple(p*.72+z*.28 for p, z in zip(x, B_))
        g = .86+.14*math.sin(a*9+sd+1)*min(1, max(0, q-r)*9); return tuple(p*g for p in x)
    sheet(mb, f, 108, 34, PLASTER, c, lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u)), flip=True); sheet(mb, f, 108, 34, PLASTER, lambda u, v: tuple(.7*k for k in c(u, v)), lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u))); mb.cls = o; mb.t = t0
def p_hood_hearth(R, h=3.0, w=1.35, col='#D9C49A', stones='#B9A283'):
    """Focolare rialzato con cappa intonacata, braccio di ferro e paiolo; schiena su y = 0."""
    mb = MB(); d = .82
    with put(mb, -w/2, -d, 0), tint(mb, stones): stone_field(mb, R, 0, w, 0, .27, .10, row=(.13, .14), wd=(.18, .34))
    for s_ in (-1, 1):
        with put(mb, s_*w/2, -d if s_ > 0 else 0, 0, 90*s_), tint(mb, stones): stone_field(mb, R, 0, d, 0, .27, .08, row=(.13, .14), wd=(.18, .34))
        with put(mb, s_*(w/2-.13)-.13, -.46, .25), tint(mb, stones): stone_field(mb, R, 0, .26, 0, .82, .10, row=(.13, .22), wd=(.25, .26))
        with put(mb, s_*w/2, -.46 if s_ > 0 else 0, .25, 90*s_), tint(mb, stones): stone_field(mb, R, 0, .46, 0, .82, .06, row=(.13, .22), wd=(.2, .3))
        x = s_*(w/2-.26); q = [(x, -.47, .25), (x, 0, .25), (x, 0, 1.08), (x, -.47, 1.08)]
        with tint(mb, '#5A463C'): quad(mb, q if s_ < 0 else q[::-1], S_NAT[2], .6)
    for i in range(5): stone_box(mb, R, (-w/2+w*(i+.5)/5, -d/2-.02, .285), (w/5-.006, d+.10, .07), R.choice(('#C9B28E', '#BCA47E', '#D2BC98')), .02)
    with put(mb, 0, -.05, .28), tint(mb, '#4E3C34'): stone_field(mb, R, -w/2+.24, w/2-.24, 0, .86, .05, row=(.12, .18), wd=(.18, .30))
    H = h-1.05; prof = lambda t: (lerp(w/2+.08, .27, min(1, t*1.35)**.62), lerp(.66, .34, min(1, t*1.35)**.62))   # cappa svasata che si stringe verso il soffitto
    def hood(u, v):
        a, b = prof(v); p = u*(2*b+2*a); e = .015*n3((u*7, v*6, 1), 1.); x, y = (-a, -p) if p < b else (-a+(p-b), -b) if p < b+2*a else (a, -b+(p-b-2*a)); return Vector((x*(1+e), y*(1+e), 1.05+H*v))
    with tint(mb, col): sheet(mb, hood, 40, 16, PLASTER, lambda u, v: lerp(.62, 1, min(1, v*5))*(.94+.12*n3((u*9, v*7, 4), 1.)), lambda u, v: (tri_wave(u*1.6), v*.95))
    box(mb, R, (0, -.36, 1.07), (w+.26, .78, .11), '#7A4E32', bev=.025)
    with put(mb, 0, -.40, .32): [log(mb, R, (-.26, .07*q, .03+.05*(q % 2)), (.26, -.06*q, .06+.05*(q % 2)), .048, wob=.15, seg=2) for q in (-1, 0, 1)]; embers(mb, R, .62, .36, 30, .06, .85); flame(mb, R, .52, .50, 5)
    X = -w/2+.20; rod(mb, (X, -.50, .32), (X, -.50, 1.0), .016, IRONC); rod(mb, (X, -.50, .98), (.05, -.46, .98), .013, IRONC); rod(mb, (X, -.50, .76), (-.18, -.48, .98), .010, IRONC); chain(mb, [(.05, -.46, .98), (.05, -.46, .90)], .03)
    turn(mb, [(0, .60, .6), (.10, .61, .7), (.145, .68, .9), (.14, .78, 1), (.115, .82, 1), (.13, .835, 1), (.10, .83, .7), (0, .79, .5)], '#4E4A48', (.05, -.46, 0), PLASTER, 20); tube(mb, [(-.075, -.46, .82), (-.05, -.46, .90), (.05, -.46, .925), (.15, -.46, .90), (.175, -.46, .82)], .008, col=IRONC, n=6, reg=PLASTER)
    for x, z_, k in ((-.52, .12, 0), (-.30, .10, 1), (.34, .13, 0), (.54, .11, 1)): jar(mb, x, -.60, 1.125, ('#B8693E', '#5E7F96')[k], z_+.06, .05, .7, '#D9C9A4')
    return mb
def p_drawer_stair(R, run=2.15, rise=3.0, w=.82, col='#8A5836', n=12):
    """Scala ripida a cassetti: sale verso +X con la schiena su y = 0; fianco a cassettiera e corrimano di fune."""
    mb = MB(); st = run/n; hs = rise/n; cs = ('#94603C', '#865436', '#9E6A44')
    for i in range(n):
        x = -run/2+st*(i+.5); z = hs*(i+1); box(mb, R, (x-.02, -w/2, z-.022), (st+.06, w, .045), R.choice(cs), 1, bev=.010); box(mb, R, (x-st/2+.012, -w/2, z-hs/2-.02), (.025, w-.02, hs-.03), col, 1)
        H = z-.045; m = max(1, round(H/.28)); box(mb, R, (x, -w+.05, H/2), (st-.004, .05, H), '#6E4630', 2)
    k = 5; cw = run/k
    for i in range(k):                                                                                # colonne di cassetti sotto i gradini
        H = hs*math.floor((i*cw+.002)/st+1)-.09; m = int(H/.25) if i else 1; x = -run/2+cw*(i+.5)
        for j in range(m): z = .06+(H-.06)*(j+.5)/max(1, m); hh = (H-.06)/max(1, m); box(mb, R, (x, -w+.012, z), (cw-.03, .035, hh-.02), R.choice(cs), 0, bev=.012); soft(mb, (x, -w-.022, z-.018), (.036, .036, .036), IRONC if i % 2 else BRASS, 2, 0, 9, 6)
    a, b = Vector((-run/2-.02, -w+.02, 0)), Vector((run/2-.10, -w+.02, rise)); d = b-a
    for t in (0, .5, .93): p = a+d*t; turn(mb, [(.045, 0, .7), (.050, .06, 1), (.032, .14, .8), (.045, .42, 1), (.032, .70, .8), (.055, .80, 1), (.05, .88, 1), (0, .93, 1)], '#7A4A2E', tuple(p+Vector((0, 0, hs if t == 0 else .02))), W_PAINT[1], 12)
    P = [a+d*t+Vector((0, 0, .80+(hs if t == 0 else 0))) for t in (0, .5, .93)]
    for p, q in zip(P, P[1:]): m = (p+q)/2-Vector((0, 0, .12)); L_ = [p.lerp(m, t).lerp(m.lerp(q, t), t) for t in (0, .25, .5, .75, 1)]; [rope(mb, tuple(u), tuple(v), '#D2B074', .020, 5) for u, v in zip(L_, L_[1:])]
    return mb
def ceiling_hole(rm, R, X, Y, h, hole, boards, beam, w=.24, up=.55, lit='#C98A4A', n=5):
    """Soffitto di assi su travi con un vano: dal vano si intravede il piano di sopra illuminato."""
    x0, x1, y0, y1 = hole; m = rm.g['Ceiling']; k = round(2*Y/w)
    for i in range(k):
        y = -Y+2*Y*(i+.5)/k; seg_ = [(-X-.1, X+.1)] if not (y0 < y < y1) else [(-X-.1, x0), (x1, X+.1)]
        for a, b in seg_:
            if b-a > .06: box(m, R, ((a+b)/2, y, h+.04), (b-a, 2*Y/k-.006, .06), R.choice(boards), 1, bev=.008)
    for i in range(n):
        x = -X+2*X*(i+.5)/n; Y_ = [(-Y-.1, Y+.1)] if not (x0-.08 < x < x1+.08) else [(-Y-.1, y0-.05), (y1+.05, Y+.1)]
        for a, b in Y_:
            if b-a > .25: box(m, R, (x, (a+b)/2, h-.08), (.17, b-a, .19), beam, 1, bev=.03)
    for x in (x0, x1): box(m, R, (x, (y0+y1)/2, h-.06), (.14, y1-y0+.26, .22), beam, 1, bev=.025)
    for y in (y0, y1): box(m, R, ((x0+x1)/2, y, h-.06), (x1-x0+.10, .14, .22), beam, 0, bev=.025)
    with tint(m, '#8A5C3C'):
        for q in ([(x0, y0), (x1, y0)], [(x1, y0), (x1, y1)], [(x1, y1), (x0, y1)], [(x0, y1), (x0, y0)]): (a, b), (c, d) = q; quad(m, [(a, b, h), (c, d, h), (c, d, h+up), (a, b, h+up)], W_PAINT[1], .8)
    with tint(m, lit): quad(m, [(x0, y0, h+up), (x1, y0, h+up), (x1, y1, h+up), (x0, y1, h+up)][::-1], W_PAINT[2], .9)
def p_dresser(R, w=1.10, h=1.95):
    """Credenza della torre: cassetti sotto, ripiano a giorno con tazze appese, brocche a righe in cima."""
    mb = MB(); d = .46; c = '#8E5230'; box(mb, R, (0, -d/2, .47), (w, d, .90), '#6E3E26', 2); box(mb, R, (0, -d/2-.01, .95), (w+.08, d+.08, .055), c, bev=.018); box(mb, R, (0, -.02, 1.45), (w-.04, .03, .95), '#6E3E26', 2); box(mb, R, (0, -d/2, .05), (w+.05, d+.05, .10), c, bev=.015)
    for s_ in (-1, 1): box(mb, R, (s_*(w/2-.03), -.17, 1.45), (.05, .32, .96), c, 2, bev=.014); box(mb, R, (s_*(w/2-.01), -d, .47), (.07, .05, .86), c, 2, bev=.012)
    for z in (1.36, h): box(mb, R, (0, -.17-(.03 if z == h else 0), z), (w+(.12 if z == h else -.04), .34+(.08 if z == h else 0), .045), c, bev=.014)
    for j in range(4):
        for i in range(2 if j == 3 else 1): W = (w-.12)/(2 if j == 3 else 1); x = 0 if j < 3 else (i-.5)*W; z = .20+.205*j; box(mb, R, (x, -d-.014, z), (W-.02, .035, .185), R.choice(('#A2633A', '#96592F', '#AC6E44')), 0, bev=.016); [soft(mb, (x+q, -d-.05, z-.018), (.036, .036, .036), BRASS, 2, 0, 9, 6) for q in ((-.28, .28) if j < 3 else (0,))]
    for i in range(5): x = -.40+.20*i; rod(mb, (x, -.24, 1.335), (x, -.24, 1.29), .005, IRONC); cup(mb, x, -.24, 1.19, ('#DCD6C4', '#5E7F96', '#C9833E', '#DCD6C4', '#7E94A8')[i], 1.05)
    folded(mb, R, -.24, -.20, .98, .30, .24, 3); bowl(mb, .22, -.20, .98, .14, '#C9A878', '#8E5A34'); [plate(mb, R, -.32+.21*i, -.12, 1.385, .085) for i in range(4)]
    for i, (x, a_, b_) in enumerate(((-.36, '#5A5450', '#4E4844'), (-.08, '#E6DEC8', '#4E6E96'), (.18, '#D0843C', '#E6DEC8'))):
        turn(mb, [(0, 0, .7), (.075, 0, .8), (.098, .07, 1), (.092, .15, 1), (.045, .21, .9), (.052, .25, 1), (.035, .25, .6), (0, .2, .4)], a_, (x, -.18, h+.022), PLASTER, 20); turn(mb, [(.099, .075, .9), (.1015, .10, 1), (.097, .125, .9)], b_, (x, -.18, h+.022), PLASTER, 20); tube(mb, [(x+.045, -.18, h+.25), (x+.12, -.18, h+.22), (x+.092, -.18, h+.12)], .012, col=a_, n=7, reg=PLASTER)
    candle(mb, R, .43, -.20, h+.022, .16); return mb
def rubble_wall(mb, R, W, h, cols, plaster=None, hole=None, row=(.13, .24), wd=(.16, .38)):
    """Muro di pietrame a corsi irregolari, ogni corso con una sua tinta."""
    z = 0
    with tint(mb, '#7E6C54'): (quad(mb, [(-.05, .03, -.05), (W+.05, .03, -.05), (W+.05, .03, h+.05), (-.05, .03, h+.05)], PLASTER, .8) if not hole else [quad(mb, [(a, .03, c), (b, .03, c), (b, .03, d), (a, .03, d)], PLASTER, .8) for a, b, c, d in ((-.05, hole[0], -.05, h), (hole[1], W+.05, -.05, h), (hole[0], hole[1], -.05, hole[2]), (hole[0], hole[1], hole[3], h))])
    while z < h-.02:
        k = min(R.uniform(.30, .46), h-z); k = h-z if h-z-k < .16 else k
        for i in range(max(2, round(W/1.1))): a, b = W*i/max(2, round(W/1.1)), W*(i+1)/max(2, round(W/1.1)); tn = tint(mb, R.choice(cols)); tn.__enter__(); stone_field(mb, R, a, b, z, z+k, .09, row=row, wd=wd, hole=hole); tn.__exit__(None, None, None)
        z += k
def p_open_hatch(R, w=.82, d=.82, col='#8A5836', lid=-112):
    """Botola aperta con telaio alto, buio profondo, cima della scala e coperchio ribaltato con l'anello."""
    mb = MB(); z = .085
    for s_ in (-1, 1): box(mb, R, (s_*(w/2+.06), 0, z/2), (.13, d+.25, z), '#6E4630', 1, bev=.018); box(mb, R, (0, s_*(d/2+.06), z/2), (w, .13, z), '#6E4630', 0, bev=.018)
    a, b = w/2, d/2
    for q, (x, y, k) in enumerate(((a, b, .30), (a*.86, b*.86, .16), (a*.66, b*.66, .07))):
        with tint(mb, '#7A5638'): quad(mb, [(-x, -y, .046+.002*q), (x, -y, .046+.002*q), (x, y, .046+.002*q), (-x, y, .046+.002*q)], PLASTER, k)
    for s_ in (-1, 1): seg(mb, R, (s_*.19, -.02, .05), (s_*.19, b-.02, .62), (.06, .045), '#9A6840', .012)
    for t in (.18, .52, .86): y, zz = lerp(-.02, b-.02, t), lerp(.05, .62, t); rod(mb, (-.19, y, zz), (.19, y, zz), .020, HONEY, reg=W_PAINT[1])
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, b+.10, z+.01)) @ Matrix.Rotation(math.radians(lid), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z')
    for i in range(4): box(mb, R, (-w/2+w*(i+.5)/4, d/2, 0), (w/4-.006, d, .045), R.choice((col, '#94603C', '#7E5030')), 1, bev=.010)
    for f in (-1, 1): [box(mb, R, (0, y, f*.035), (w-.08, .10, .028), '#9A6840', bev=.008) for y in (.16, d-.16)]
    [box(mb, R, (s_*w*.30, .20, -.052), (.05, .42, .010), IRONC, 1, bev=.003) for s_ in (-1, 1)]; ring_rod(mb, (0, d*.62, -.058), .085, .013, IRONC, 20); soft(mb, (0, d*.62+.085, -.075), (.05, .05, .04), IRONC, 2, 0, 9, 6); mb.M = o; return mb
def tower_house(R):
    rm = Room('tower_house'); X, Y, h, w = 2.3, 2.2, 3.0, '#7E5032'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); st = ('#CDB488', '#BEA67E', '#D8C29A', '#B49C7A', '#C6A97A', '#A89880')
    fl_cobbles(b, R, B, .27, ('#C2AC88', '#B09C80', '#D0BA94', '#A3947E', '#BFA278'), '#9A8258'); rim(rm, R, B, w, '#C6B08A', .24); F = wall_frames(-X, X, -Y, Y); wt = 2.12
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            rubble_wall(mb, R, W, h, st, hole=(wt-.36, wt+.36, 1.42, 2.30) if g == 'WallLeft' else None); box(mb, R, (W/2, -.05, h-.10), (W, .22, .20), w, bev=.035)
            [box(mb, R, (t, -.05, h/2), (.16, .16, h), w, 2, bev=.03) for t in (.05, W-.05)]
            if g == 'WallLeft':
                window_in(mb, R, wt, 1.44, .66, .84, w, sill='#A8764A', muntins=(1, 1)); box(mb, R, (wt, -.10, 2.36), (1.05, .20, .15), w, bev=.03)
                with put(mb, wt+.37, -.06, 1.44, 62): box(mb, R, (.20, 0, .42), (.40, .035, .84), '#B8382C', 2, bev=.008); [box(mb, R, (.20, -.025, z), (.36, .02, .07), '#A22E26') for z in (.14, .70)]
    with put(rm.g['WallFront'], X, -Y, 0, 180): door_in(rm.g['WallFront'], R, 3.10, 1.0, 2.05, '#5E7F86', stones='#CDB488')
    ceiling_hole(rm, R, X, Y, h, (-X+.08, -X+1.0, .72, Y-.08), ('#A2724A', '#96683F', '#AE7E54'), w)
    on_wall(rm, F, 'WallLeft', p_hood_hearth(R, h-.02), 1.02, out=.03); on_wall(rm, F, 'WallLeft', p_drawer_stair(R, 2.10, 3.0), 3.22, out=.05)
    m = MB(); [box(m, R, (0, -.05, 0), (.62, .09, .10), w, bev=.02)]; [garment(m, .28, .85, c_, i) if False else None for i, c_ in ()]; on_wall(rm, F, 'WallFront', p_pegs(R, .85, ((-.24, .30, .95, '#4E6A9A'), (.02, .26, .88, '#A8432F'), (.27, .28, .92, '#5E7A4E'))), 4.05, 1.70, out=.08, solid=False)
    on_wall(rm, F, 'WallBack', p_dresser(R), 3.72, out=.10); on_wall(rm, F, 'WallBack', p_barrel(R, .20, .50), 1.62, out=.36); m = MB(); braid(m, R, 0, 0, 0, '#A83248', .78, .085); on_wall(rm, F, 'WallBack', m, 2.35, 2.45, out=.14, solid=False); on_wall(rm, F, 'WallBack', p_stick_stand(R), 2.62, out=.30)
    m = p_round_table(R, .52, .76, '#7E4E30'); checked_cloth(m, R, .53, .765); dinner(m, R, .775, .50, False); bowl(m, -.26, .16, .775, .11, '#C9925A', '#E0C48E'); rm.put(m, .55, .25, 10)
    for x, y, a, c, q in ((-.33, .02, 100, '#3E7086', '#D2B074'), (.88, -.62, 205, '#A8362E', '#D2B074'), (1.02, 1.02, -30, '#8A5836', '#C9A66C')): rm.put(p_chair(R, c, q), x, y, a)
    m = MB(); o = getattr(m, 'cls', None); m.cls = CLOTH_
    with tint(m, '#CDBC9A'): sheet(m, lambda u, v: (lambda a, q: Vector((.58*q*math.cos(a)*(1+.13*math.sin(4*a+.6)+.05*math.sin(11*a)), .40*q*math.sin(a)*(1+.10*math.sin(3*a)+.05*math.sin(9*a)), .030+.022*math.sqrt(max(0, 1-q**4))+.016*n3((q*9*math.cos(a), q*9*math.sin(a), 0), 1.)-.024*q**6)))(2*math.pi*u, v), 60, 16, PLASTER, lambda u, v: .80+.28*n3((v*11*math.cos(6.283*u), v*11*math.sin(6.283*u), 3), 1.), lambda u, v: (.5+.4*v*math.cos(6.283*u), .5+.4*v*math.sin(6.283*u)), flip=True)
    m.cls = o; rm.put(m, -.72, -.98, 78, 0, 'Base', False)
    rm.put(p_open_hatch(R), 1.58, -1.42, 90); rm.put(p_basket(R, .20, .24, 'wood') if False else p_basket(R, .20, .24, 'straw'), -1.12, -.02 if False else -1.92); on_wall(rm, F, 'WallRight', p_logs(R, .8, 3), 1.05, out=.05)
    m = MB(); jar(m, 0, 0, 0, '#B8593A', .22, .09, .6); rm.put(m, 1.98, -.42, solid=False); m = MB(); plant(m, R, 0, 0, 0, .55); on_wall(rm, F, 'WallLeft', m, wt-.12, 1.46, out=.14, solid=False); on_wall(rm, F, 'WallRight', p_shelf(R, 1.0, 2, .22, .36, '#8A5836', fill_store), 1.25, 1.35, out=.05, solid=False)
    rm.light('omni', (-X+1.30, -1.18, .85), '#FF8A3A', 1.35, 4.6, True); rm.light('omni', (.55, .25, 1.45), '#FFB45E', .9, 3.6); rm.light('omni', (1.75, 1.45, 2.25), '#FFB45E', .8, 3.2); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.55, 1.75, out=.06, solid=False); rm.light('omni', (X-.42, -.35, 1.7), '#FFB45E', 1.2, 3.6); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.20, 1.75, out=.06, solid=False); rm.light('omni', (.10, -Y+.42, 1.7), '#FFB45E', 1.5, 3.4)
    rm.exits += [dict(to='outside', at=[-.80, 0, Y-.12]), dict(to='tower_top', at=[-X+.50, 0, .22]), dict(to='tower_cellar', at=[1.02, 0, 1.42])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-.55, .05, Y-.75], cam='corner', sky=2.0, stair=[[-X+.45, -.05, 0], [-X+.45, 2.1, 3.0], .85]); return rm
def pyramid_in(rm, R, X, Y, h, zr, boards, rafter, wood, over=.22, n=14, k=5):
    """Tetto a padiglione visto da dentro: tavole a corsi, puntoni che salgono al nodo centrale."""
    X_, Y_ = X+over, Y+over; hw = lambda q: (X_*(1-q), Y_*(1-q))
    for g, ax, sg in (('WallBack', 'y', 1), ('Ceiling', 'y', -1), ('WallLeft', 'x', -1), ('WallRight', 'x', 1)):
        m = rm.g[g]; D = Y_ if ax == 'y' else X_; an = math.atan2(zr-h, D); Ls = math.hypot(zr-h, D)
        for i in range(n):
            q = (i+.5)/n; a, c = hw(i/n); z = lerp(h, zr, q)+.10; L = 2*(a if ax == 'y' else c); e = sg*D*(1-q)
            if ax == 'y': box(m, R, (0, e, z), (L, Ls/n+.004, .04), R.choice(boards), 0, Matrix.Rotation(-sg*an, 4, 'X'), .006)
            else: box(m, R, (e, 0, z), (Ls/n+.004, L, .04), R.choice(boards), 1, Matrix.Rotation(sg*an, 4, 'Y'), .006)
        W = X if ax == 'y' else Y; e = sg*((Y if ax == 'y' else X)+.05); box(m, R, (0, e, h+.16) if ax == 'y' else (e, 0, h+.16), (2*X_, .06, .46) if ax == 'y' else (.06, 2*Y_, .46), wood, 0 if ax == 'y' else 1)
        for i in range(k):
            t = lerp(-.72, .72, i/(k-1))*W; P = lambda s_, dz=0.: (t*(1-s_*.93), sg*D*(1-s_), lerp(h, zr, s_)+dz) if ax == 'y' else (sg*D*(1-s_), t*(1-s_*.93), lerp(h, zr, s_)+dz); seg(m, R, P(.0), P(.95), (.09, .13), rafter, .018)
        for q in (.34, .64): a, c = hw(q); L = 2*(a if ax == 'y' else c); e = sg*D*(1-q); box(m, R, (0, e, lerp(h, zr, q)-.02) if ax == 'y' else (e, 0, lerp(h, zr, q)-.02), (L, .10, .11) if ax == 'y' else (.10, L, .11), wood, 0 if ax == 'y' else 1, bev=.015)
    for sx, sy, g in ((-1, 1, 'WallBack'), (1, 1, 'WallBack'), (-1, -1, 'Ceiling'), (1, -1, 'Ceiling')): seg(rm.g[g], R, (sx*X_, sy*Y_, h+.02), (0, 0, zr), (.13, .16), wood, .02)
    m = rm.g['WallBack']; soft(m, (0, 0, zr-.42), (.42, .42, .46), '#8A5836', 2.2, .10, 20, 12, W_PAINT[1]); [ring_rod(m, (0, 0, zr-.42+z), r_, .016, '#C9973E', 24) for z, r_ in ((.14, .190), (.32, .195))]; [soft(m, (.20*math.cos(a), .20*math.sin(a), zr-.24), (.08, .08, .10), '#B07C46', 2, 0, 8, 6) for a in (6.283*i/8 for i in range(8))]; soft(m, (0, 0, zr-.52), (.13, .13, .14), '#B07C46', 2, 0, 12, 8)
def p_vane(R, drop=.6, kind=0):
    """Segnavento appeso: uccello o freccia di ferro battuto su un'asta con i quattro bracci."""
    mb = MB(); c = ('#8A8076', '#6E665E', '#9A7A4A')[kind % 3]; rod(mb, (0, 0, 0), (0, 0, -drop), .006, '#C9B48A'); z = -drop; rod(mb, (0, 0, z), (0, 0, z-.26), .008, c); rod(mb, (-.20, 0, z-.16), (.20, 0, z-.16), .007, c); rod(mb, (0, -.13, z-.22), (0, .13, z-.22), .006, c)
    P = [(.17, .03), (.10, .09), (.03, .06), (-.05, .08), (-.17, .15), (-.13, .04), (-.19, .0), (-.04, -.02), (.07, .0)] if kind % 2 == 0 else [(.22, .0), (.12, .07), (.12, .02), (-.10, .02), (-.18, .08), (-.15, .0), (-.18, -.08), (-.10, -.02), (.12, -.02), (.12, -.07)]
    for y, fl in ((-.006, 0), (.006, 1)):
        q = [(x, y, z-.02+zz) for x, zz in P]; mb.t, o = hx(c), getattr(mb, 't', None); ctr = (0, y, z+.02); n = len(q); mb.add([ctr]+q, [((0, i+1, (i+1) % n+1) if fl == 0 else (0, (i+1) % n+1, i+1)) for i in range(n)], [uv(PLASTER, .4+v[0], .4+v[2]) for v in [ctr]+q], [.9]*(n+1), smooth=False); mb.t = o
    return mb
def p_kite(R, s=.5, a='#EBDCB8', b='#B8432F', seed=0):
    """Aquilone a losanga con stecche e coda di fiocchi, appeso al muro."""
    mb = MB(); P = [(0, .55*s), (.34*s, .12*s), (0, -.55*s), (-.34*s, .12*s)]; c = (0, -.045, .12*s); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for i in range(4):
        p, q = P[i], P[(i+1) % 4]
        with tint(mb, (a, b)[i % 2]): V = [c, (p[0], -.020, p[1]), (q[0], -.020, q[1])]; mb.add(V, [(0, 2, 1)], [uv(PLASTER, .4+x, .4+z) for x, _, z in V], [1, .84, .84], smooth=False)
    mb.cls = o; rod(mb, (0, -.050, P[0][1]), (0, -.050, P[2][1]), .006, '#B98A52', n=5); rod(mb, (P[3][0], -.050, P[3][1]), (P[1][0], -.050, P[1][1]), .006, '#B98A52', n=5); T = [(.05*math.sin(i*1.3+seed)*s*2, -.03, -.55*s-.09*i) for i in range(7)]; tube(mb, T, .005, col='#D8C8A0', n=5, reg=PLASTER)
    for i, t in enumerate(T[1:]): [soft(mb, (t[0]+sx*.032, t[1], t[2]-.02), (.062, .012, .040), ('#B8432F', '#4E6E9A', '#D9A23A')[(i+seed) % 3], 2, .1, 8, 5) for sx in (-1, 1)]
    return mb
def patchwork_bed(mb, R, w=1.08, L=1.92, col='#8A5632', cols=('#4E6E92', '#EADFC4', '#A8463A', '#C99A4A', '#6E8CA0', '#D9C8A0')):
    """Letto a cassettoni con trapunta a riquadri; testata su y = 0."""
    q = [[cols[(i*2+j*3+(i*j) % 2) % len(cols)] for i in range(8)] for j in range(9)]; bed(mb, R, w, L, col, q, '#E8D8B4', head=1.02, foot=.60, cover2='#D9A878'); box(mb, R, (0, -L/2, .155), (w-.06, L-.14, .27), '#6E4228', 1)
    for s_ in (-1, 1): [(box(mb, R, (s_*(w/2-.01), -L*(i+.5)/3-.02, .16), (.035, L/3-.10, .22), '#9A6238', 1, bev=.014), soft(mb, (s_*(w/2+.02), -L*(i+.5)/3-.02, .145), (.036, .036, .036), BRASS, 2, 0, 9, 6)) for i in range(3)]
def p_map_table(R):
    """Tavolo delle carte: mappa della pianura, compasso, bussola, calamaio, lente e rotoli sul ripiano basso."""
    mb = p_table(R, 1.35, .82, .74, '#8A5632'); h = .74; box(mb, R, (0, 0, .22), (1.18, .66, .045), '#7A4A2C', bev=.012); merge(mb, p_plain_map(R), 0, .02, h-.004, 4, .44)
    for i in range(6): scroll(mb, R, (-.30+.09*i, .02*(i % 2), .275+(.05 if i % 3 == 1 else 0)), .46, .030, 'y')
    for x, y, r_ in ((-.52, -.26, .062), (.45, .26, .055)): turn(mb, [(0, 0, .7), (r_, 0, .8), (r_*1.06, .012, 1), (r_*1.06, .028, 1), (r_*.92, .030, .9), (r_*.90, .020, .6), (0, .020, 1)], BRASS, (x, y, h), PLASTER, 22); turn(mb, [(0, .021, 1), (r_*.88, .021, 1)], '#E8E4D2', (x, y, h), PLASTER, 18); rod(mb, (x-r_*.6, y-r_*.3, h+.026), (x+r_*.6, y+r_*.3, h+.026), .004, '#A8362E', n=4)
    quill(mb, R, .53, -.20, h); candle(mb, R, -.50, .24, h, .14); [rod(mb, (.24, -.28, h+.17), (.24+q, -.28+.05*q, h+.010), .006, BRASS, .003, 6) for q in (-.05, .06)]; soft(mb, (.24, -.28, h+.165), (.022, .022, .028), BRASS, 2, 0, 8, 6); return mb
def p_window_seat(R, w=1.0, cu=('#C9973E', '#D9A848', '#3F7A78', '#B0402E')):
    """Cassapanca sotto la finestra con cuscini in fila."""
    mb = MB(); d = .44; box(mb, R, (0, -d/2, .20), (w, d, .40), '#7A4A2C', bev=.014); box(mb, R, (0, -d/2-.01, .42), (w+.05, d+.05, .05), '#9A6238', bev=.016); [box(mb, R, (x, -d-.012, .20), (w/2-.06, .03, .28), '#8E5A36', bev=.016) for x in (-w/4, w/4)]
    for i, c in enumerate(cu): x = -w/2+w*(i+.5)/len(cu); o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, -.14, .44)) @ Matrix.Rotation(math.radians(R.uniform(-12, 12)), 4, 'Y') @ Matrix.Rotation(math.radians(-16), 4, 'X'); soft(mb, (0, 0, 0), (w/len(cu)*1.12, .13, .31), c, 3.4, .05, 16, 10); mb.M = o
    return mb
def tower_top(R):
    rm = Room('tower_top'); X, Y, h, zr, w = 2.8, 2.6, 2.05, 5.0, '#7E4E2E'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h+.4); pl = ('#A2683C', '#96602F', '#AE7446', '#8E5830', '#A66E40'); H = (1.55, 2.62, -2.42, -1.12)
    fl_hole(b, R, -X, X, -Y, Y, H, .24, ('#B27A48', '#A86E3E', '#BE8856', '#A2683A')); stair_hole(rm, R, *H, w, 'y'); rim(rm, R, B, w, t=.26)
    def paint(mb, W, g): wall_planks_in(mb, R, W, h+.05, pl, 0, .20); frame_in(mb, R, W, h, 0, 3, w, .16); box(mb, R, (W/2, -.03, .07), (W, .05, .14), w, bev=.01)
    F = wall_split(rm, R, -X, X, -Y, Y, h, paint); pyramid_in(rm, R, X, Y, h, zr, ('#3E6288', '#466C92', '#38597C', '#4C739A'), '#5A86AE', w)
    for g, ts in (('WallLeft', ((2.0, .84, .92),)), ('WallBack', ((1.05, .66, .80), (4.55, .74, .82))), ('WallRight', ((2.2, .8, .85),)), ('WallFront', ((3.9, .8, .85),))):
        x, y, rz, W = F[g]
        with put(rm.g[g], x, y, 0, rz): [window_in(rm.g[g], R, t, .98, a, c, w, sill='#A06A40', muntins=(1, 2)) for t, a, c in ts]
    x, y, rz, W = F['WallLeft']
    with put(rm.g['WallLeft'], x, y, 0, rz): m = rm.g['WallLeft']; [curtain(m, 2.0+s_*.50, 1.98, .42, 1.05, c, s_, -.15) for s_, c in ((-1, '#A8564A'), (1, '#B87A5E'))]; rod(m, (1.35, -.14, 1.98), (2.65, -.14, 1.98), .016, IRONC)
    m = MB(); patchwork_bed(m, R); rm.put(m, -X+.66, Y-.40-.14, 0) if False else rm.put(m, -X+.68, 1.42, 0)
    m = MB(); box(m, R, (0, 0, .28), (.42, .40, .56), '#7A4A2C', bev=.014); box(m, R, (0, -.205, .30), (.34, .02, .20), '#96602F'); soft(m, (0, -.225, .29), (.03, .03, .03), BRASS, 2, 0, 8, 5); candle(m, R, .05, .02, .565, .13); book(m, R, -.09, -.05, .565, '#4E6A5A', (.20, .15, .04), 15); rm.put(m, -X+.34, -.92, 90)
    on_wall(rm, F, 'WallBack', p_window_seat(R, 1.02), 1.98, out=.10)
    fx = 3.35; on_wall(rm, F, 'WallBack', p_stone_flue(R, 2.62, .74, .46, ('#BCA684', '#AC9674', '#CBB694', '#A08C70')), fx, out=.02); on_wall(rm, F, 'WallBack', p_iron_stove(R, 1.30), fx, out=.92); k = MB(); kettle(k, R, .02, 0, .94, '#4E4A48'); on_wall(rm, F, 'WallBack', k, fx-.10, .0, out=.92, solid=False)
    for i in range(4): stone_box(b, R, (-X+fx-.45+.30*i, Y-.94, .03), (.29, 1.0, .07), R.choice(('#BCA684', '#CBB694', '#AC9674')), .02)
    m = MB(); box(m, R, (0, -.19, .80), (1.55, .38, .05), '#9A6238', bev=.014); box(m, R, (0, -.19, .40), (1.45, .34, .04), '#8A5632', bev=.012); [box(m, R, (x, -.19, .40), (.05, .36, .80), '#7A4A2C', 2, bev=.012) for x in (-.72, 0, .72)]
    plant(m, R, -.55, -.18, .825, .50); plant(m, R, .10, -.16, .825, .36); [jar(m, x, -.18, .42, c, .20, .08, .6) for x, c in ((-.50, '#B8693E'), (-.25, '#7E8A5A'), (.22, '#5E7F96'))]; [book(m, R, .52, -.18, .425+.052*i, c, (.26, .19, .05), 8*i-8) for i, c in enumerate(('#8A3E2E', '#4E6A5A', '#C9973E'))]
    for i in range(6): a = 1.2+.12*i; leaf_to(m, R, Vector((.50, -.18, .99)), Vector((.50+.30*math.cos(a), -.18+.05*math.sin(i), .99+.32*math.sin(a))), ('#5E6E7A', '#D8D0BC', '#8A5A3A'))
    jar(m, .50, -.18, .825, '#C9B48A', .17, .06, .7); pebbles(m, R, -.22, -.24, .826, 9); on_wall(rm, F, 'WallBack', m, 4.62, out=.08)
    rm.put(p_rug_round(R, 1.22, ('#3E5E86', '#E6D8B4', '#A8564A', '#5E82A4')), .35, -.10, 0, .004, solid=False); rm.put(p_map_table(R), .35, -.05, -8); rm.put(p_stool(R, .19, .44, '#9A6840', '#D2B074'), .75, -.82, 20)
    for i, (x, z, s_, a, c) in enumerate(((3.42, 1.62, .62, '#EBDCB8', '#B8432F'), (3.98, 1.45, .52, '#4E6E9A', '#EBDCB8'), (4.48, 1.66, .48, '#B8432F', '#D9A23A'))): on_wall(rm, F, 'WallLeft', p_kite(R, s_, a, c, i), x, z, out=.10, solid=False)
    for i, (x, y, z, dr) in enumerate(((-1.35, .75, 3.35, .75), (-.65, 1.35, 3.30, .95), (.95, 1.05, 3.45, .85), (1.45, .15, 3.25, .70), (-1.2, -.7, 3.45, .80), (.25, -1.35, 3.30, .75))): m = p_vane(R, dr, i); m.hung = True; rm.put(m, x, y, 40*i, z, 'Ceiling' if y < 0 else 'WallBack', False)
    m = p_hanging_lantern(R, 1.95); m.hung = True; rm.put(m, 0, .02, 0, zr-.55, 'Ceiling', False)
    balusters(b, R, (H[0]-.07, H[3]+.07), (H[1], H[3]+.07), 0, .86); balusters(b, R, (H[0]-.07, H[2]+.02), (H[0]-.07, H[3]+.07), 0, .86, newels=(True, False)); rm.box((H[0]-.14, H[2], 0), (H[0], H[3]+.14, 1.)); rm.box((H[0], H[3], 0), (H[1]+.2, H[3]+.14, 1.)); rm.box((H[0], H[2], -.02), (H[1], H[3], 1.))
    rm.put(p_basket(R, .20, .24, 'straw'), -2.35, -1.95); rm.put(p_trunk(R, .82, .48, .50, '#4E6E86', IRONC, BRASS), -1.35, -2.18, 180); on_wall(rm, F, 'WallRight', p_shelf(R, .9, 2, .22, .34, '#8A5632', lambda mb, R, W, k: [book(mb, R, -W/2+.10+.20*i, 0, 0, R.choice(('#8A3E2E', '#4E6A5A', '#C9973E', '#3E5E86')), (.17, .14, .06), R.uniform(-12, 12)) for i in range(4)]), 1.0, 1.25, out=.06, solid=False); on_wall(rm, F, 'WallRight', p_spyglass(R), 2.25, out=.55)
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 1.05, 1.62, out=.08, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 2.62, 1.62, out=.08, solid=False)
    rm.light('omni', (0, 0, 2.15), '#FFB45E', 2.4, 5.5); rm.light('omni', (-X+.42, -1.55, 1.5), '#FFB45E', 1.6, 3.4); rm.light('omni', (-.18, Y-.45, 1.5), '#FFB45E', 1.5, 3.4); rm.light('omni', (-X+fx, Y-1.45, .5), '#FF8A3A', 2.0, 3.4, True)
    rm.exits += [dict(to='tower_house', at=[H[0]-.45, 0, 1.75])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.55, .05, 1.65], cam='corner', sky=1.6); return rm
def tint_lamp(mb, R, x, y, z, s, col):
    """Lanterna dal vetro colorato (blu, verde, ambra, rosa) appesa al suo gancio."""
    with put(mb, x, y, z, s=s):
        rod(mb, (0, 0, 0), (0, 0, -.12), .008); turn(mb, [(.10, -.17, .8), (.075, -.13, 1), (.02, -.10, 1), (0, -.10, 1)], ('#4E4844', '#8A6236', '#5E5650')[int(abs(x*7)) % 3], reg=PLASTER, n=6); turn(mb, [(0, -.42, .7), (.10, -.42, .7), (.10, -.385, 1), (0, -.385, 1)], IRONC, reg=PLASTER, n=6)
        for i in range(6): a = math.pi*i/3; rod(mb, (.082*math.cos(a), .082*math.sin(a), -.39), (.072*math.cos(a), .072*math.sin(a), -.16), .007, IRONC, n=4)
        c = hx(col, 1., 1.); f = lambda q, w_: tuple(min(1, v*q+w_) for v in c)
        with glow(mb, '#FFFFFF'):
            mb.t = None; Z = ((-.385, .068, f(.42, 0)), (-.335, .070, f(.80, 0)), (-.285, .070, f(1., .20)), (-.235, .067, f(.95, .06)), (-.165, .060, f(.45, 0))); n = 12
            mb.add([(rr*(.87 if i % 2 else 1)*math.cos(math.pi*i/6), rr*(.87 if i % 2 else 1)*math.sin(math.pi*i/6), zz) for zz, rr, _ in Z for i in range(n)], [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(4) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*5), [k for _, _, k in Z for _ in range(n)], smooth=True)
def p_glass_kiln(R):
    """Fornace da vetro: zoccolo di mattoni, volta a botte, bocca ad arco e braci vive."""
    mb = MB(); w, d, cs = 1.15, .95, ('#B0583A', '#A24C32', '#BC6644', '#96442E'); z0 = .42; r = .46
    for (x, y, rz, L) in ((-w/2, -d, 0, w), (w/2, -d, 90, d), (-w/2, 0, -90, d)):
        with put(mb, x, y, 0, rz): brick_skin(mb, R, lambda u, v: Vector((u, 0, v)), (0, L), (0, z0), .20, .085, cs, .02)
    for i in range(6): box(mb, R, (-w/2-.02+(w+.04)*(i+.5)/6, -d/2-.03, z0+.025), ((w+.04)/6-.005, d+.10, .06), R.choice(cs), 1, bev=.010)
    n = 15
    for j in range(5):
        for i in range(n): a = math.pi*(i+.5)/n; rr = r+.06; box(mb, R, (rr*math.cos(a), -d+.10+(d-.12)*(j+.5)/5, z0+.05+rr*1.12*math.sin(a)), (.12, (d-.12)/5-.005, math.pi*rr*1.06/n), R.choice(cs), 1, Matrix.Rotation(-a, 4, 'Y'), .010)
    y = -d+.10; k = 13; q = .30
    for i in range(k): a = math.pi*(i+.5)/k; box(mb, R, ((q+.07)*math.cos(a), y-.03, z0+.06+(q+.07)*math.sin(a)), (.13, .12, math.pi*(q+.07)/k-.004), '#C87450', 2, Matrix.Rotation(-a, 4, 'Y'), .010)
    m = 16; ring = lambda rr, yy, zk: [(rr*math.cos(math.pi*i/m), yy, z0+.05+rr*zk*math.sin(math.pi*i/m)) for i in range(m+1)]; A, B_ = ring(r+.02, y, 1.10), ring(q+.02, y, 1.)
    with tint(mb, '#9A4E36'): mb.add(A+B_, [(m+1+i, i, i+1, m+2+i) for i in range(m)], [uv(PLASTER, .4+x, .3+z) for x, _, z in A+B_], [.8]*(2*m+2), smooth=False)
    with tint(mb, '#5A382C'): C_ = ring(q, y+.60, 1.); D_ = ring(q, y, 1.); mb.add(D_+C_, [(i, m+1+i, m+2+i, i+1) for i in range(m)]+[tuple(range(m+1, 2*m+2))[::-1]], [uv(PLASTER, .4+x, .3+z) for x, _, z in D_+C_], [.9]*(m+1)+[.45]*(m+1), smooth=False)
    with put(mb, 0, y+.24, z0+.08): [log(mb, R, (-.20, .05*g, .02), (.20, -.04*g, .05), .036, wob=.15, seg=1) for g in (-1, 1)]; embers(mb, R, .46, .40, 30, .055, .9); flame(mb, R, .30, .40, 5)
    turn(mb, [(.10, z0+.50, .7), (.085, z0+.56, 1), (.08, z0+.80, 1), (.10, z0+.82, 1), (.10, z0+.85, .9), (0, z0+.85, .5)], '#6A6460', (.10, -.35, 0), PLASTER, 16); box(mb, R, (0, -d-.16, z0-.02), (.66, .26, .05), '#6A6460', bev=.010); [rod(mb, (.44+.05*i, -d-.10, .02), (.50+.04*i, -d+.02, 1.05), .009, IRONC) for i in range(3)]; return mb
def p_glass_bench(R, w=2.3):
    """Banco da molatore: mola con manovella, dischi di vetro in rastrelliera, pinze, lume e barattoli."""
    mb = p_table(R, w, .72, .84, '#9A6A40'); h = .84; box(mb, R, (0, 0, .24), (w-.2, .56, .05), '#7E5232', bev=.012); cs = ('#9CC8D6', '#C98A4A', '#8EBFA8', '#B8D4DC', '#C9A07E', '#7FA9C8', '#D8C48E')
    with put(mb, -w/2+.36, -.02, h): [box(mb, R, (0, s_*.09, .10), (.38, .05, .20), '#7E5232', bev=.012) for s_ in (-1, 1)]; turn_y_at(mb, (0, 0, .24), .20, .07, '#B4AEA4'); rod(mb, (0, -.17, .24), (0, .15, .24), .014); rod(mb, (0, -.17, .24), (.09, -.19, .34), .011); rod(mb, (.09, -.19, .34), (.09, -.27, .34), .018, HONEY)
    with put(mb, .42, .16, h):
        for s_ in (-1, 1): box(mb, R, (s_*.42, 0, .44), (.05, .26, .88), '#8A5836', 2, bev=.012)
        box(mb, R, (0, .11, .44), (.82, .025, .86), '#7A4A2E', 2)
        for j in range(4):
            box(mb, R, (0, 0, .03+.215*j), (.84, .26, .03), '#94603C', bev=.008)
            for i in range(6 if j % 2 else 5): x = -.33+.66*i/(5 if j % 2 else 4); o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, -.02, .045+.215*j)) @ Matrix.Rotation(math.radians(R.uniform(14, 24)), 4, 'Z') @ Matrix.Rotation(math.radians(-10), 4, 'X'); c = R.choice(cs); turn_y_at(mb, (0, 0, .088), .088, .014, c); turn_y_at(mb, (0, -.009, .088), .056, .004, tuple_hex(c, 1.12)); turn_y_at(mb, (0, -.012, .088), .014, .004, '#6E665E'); mb.M = o
    for i in range(7): x = -.35+.13*i; o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, -.20+R.uniform(-.03, .03), h+.012)) @ Matrix.Rotation(math.radians(R.uniform(-35, 35)), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((0, 0, .1)); hang_tool(mb, R, ('tongs', 'blade', 'tongs', 'hammer', 'tongs', 'saw', 'blade')[i], .20); mb.M = o
    for i in range(6): bottle(mb, -.55+.085*i, .24, h, R.choice(('#6E94A4', '#8E9A5E', '#C98A4A', '#D8D0B8')), R.uniform(.12, .20), .032)
    candle(mb, R, -.62, .02, h, .15); [sheets(mb, R, 1.0, -.16, h, 2)]
    for i, x in enumerate((-.75, -.30, .18, .70)): merge(mb, p_basket(R, .17, .20, 'straw') if i % 2 else p_bucket(R, .14, .22), x, 0, .265)
    return mb
def turn_y_at(mb, c, r, t, col):
    with put(mb, *c): turn_disc(mb, r, t, col)
def tuple_hex(c, k): return '#%02X%02X%02X' % tuple(min(255, int(int(c[i:i+2], 16)*k)) for i in (1, 3, 5))
def tower_cellar(R):
    rm = Room('tower_cellar'); X, Y, h, w = 2.3, 2.2, 2.62, '#6E4A30'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); H = (-.30, .55, 1.12, 2.0); F = wall_frames(-X, X, -Y, Y); Rg = random.Random(11)
    fl_earth(b, R, -X-.1, X+.1, -Y-.1, Y+.1, '#9A6A40', '#7E5636'); rim(rm, R, B, w, '#8E8A90', .24); br = ('#A8553A', '#B4603F', '#984A32', '#BC6C48', '#8E4430')
    [box(b, R, (-1.25+.28*i, -1.35+R.uniform(-.08, .08), .004), (.25, 1.35+R.uniform(-.2, .2), .035), R.choice(('#8E6040', '#82563A', '#9A6C48')), 1, bev=.01) for i in range(7)]
    bands = ((0, .52, ('#85828C', '#78767F', '#928E96')), (.52, .74, ('#A8643E', '#9A5838')), (.74, 1.34, ('#8A8790', '#7C7A84', '#96929A')), (1.34, 1.60, ('#9E6242', '#B07448', '#8E5A40')), (1.60, h, ('#807E88', '#8E8A92', '#75737C')))
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            if g == 'WallBack': block_wall(mb, R, W, h+.05, br, (), .235, .092, .022, back='#8E6A54')
            else:
                with tint(mb, '#5A4A42'): quad(mb, [(-.05, .03, -.05), (W+.05, .03, -.05), (W+.05, .03, h+.05), (-.05, .03, h+.05)], PLASTER, .8)
                for z0, z1, cs in bands:
                    for i in range(3):
                        with tint(mb, R.choice(cs)): stone_field(mb, R, W*i/3, W*(i+1)/3, z0, z1, .13 if z1-z0 > .3 else .08, row=(.22, .34) if z1-z0 > .3 else (.10, .14), wd=(.45, .95) if z1-z0 > .3 else (.3, .7))
    m = rm.g['Ceiling']; k = 15                                                                       # soffitto di tronchi con la botola
    for i in range(k):
        x = -X+2*X*(i+.5)/k
        for a, c in ([(-Y-.12, Y+.12)] if not (H[0] < x < H[1]) else [(-Y-.12, H[2]-.06), (H[3]+.06, Y+.12)]):
            if c-a > .2: log(m, R, (x, a, h+.10), (x, c, h+.10), .155, wob=.08, seg=max(1, int((c-a)/.7)))
    for y in (-1.15, .55): log(m, R, (-X-.1, y, h-.13), (X+.1, y, h-.13), .11, wob=.08, seg=6)
    for x in H[:2]: box(m, R, (x, (H[2]+H[3])/2, h+.02), (.10, H[3]-H[2]+.2, .34), w, 1, bev=.02)
    for y in H[2:]: box(m, R, ((H[0]+H[1])/2, y, h+.02), (H[1]-H[0]+.1, .10, .34), w, 0, bev=.02)
    with tint(m, '#D8A868'): quad(m, [(H[0], H[2], h+.55), (H[1], H[2], h+.55), (H[1], H[3], h+.55), (H[0], H[3], h+.55)][::-1], W_PAINT[2], 1.)
    with tint(m, '#7A5236'): [quad(m, [(a, c, h), (a2, c2, h), (a2, c2, h+.55), (a, c, h+.55)], W_PAINT[1], .8) for a, c, a2, c2 in ((H[0], H[2], H[1], H[2]), (H[1], H[2], H[1], H[3]), (H[1], H[3], H[0], H[3]), (H[0], H[3], H[0], H[2]))]
    rm.put(p_ladder(R, h+.35, .50, .62, '#8A5C38'), .12, 1.62, 0)
    on_wall(rm, F, 'WallLeft', p_glass_bench(R, 2.35), 2.35, out=.52); rm.put(p_stool(R, .19, .56, '#8E5C36', '#A8322A'), -1.30, -1.35 if False else -.95, 15)
    m = MB(); drape(m, .46, .85, '#A8623A', .02, 0, 2, .02); rod(m, (0, 0, .02), (0, -.06, .05), .010); on_wall(rm, F, 'WallLeft', m, .55, 1.62, out=.18, solid=False); on_wall(rm, F, 'WallLeft', p_tool_rail(R, ('tongs', 'blade', 'hammer', 'tongs', 'saw'), 1.15, .32), 1.55, 1.72, out=.16, solid=False)
    on_wall(rm, F, 'WallBack', p_glass_kiln(R), 3.88, out=.12); on_wall(rm, F, 'WallBack', p_barrel(R, .25, .66), .42, out=.42); rm.put(p_crate(R, .46, .32, None), -1.08, 1.85, 8)
    gl = ('#FF9A1E', '#FF7A18', '#FFB62E', '#4EC860', '#2E9CF0', '#34D8B0', '#FF8E20', '#F2C22E', '#F0502E'); L_ = []; i = 0
    for z, xs in ((2.36, (1.95, 2.40, 2.85, 3.30, 3.75, 4.20)), (1.86, (1.80, 2.22, 2.64, 3.06, 3.48, 3.90, 4.32)), (1.38, (1.95, 2.35, 2.75))):
        m = rm.g['WallBack']; x0, x1 = min(xs)-.2, max(xs)+.2
        with put(m, -X, Y, 0, 0): rod(m, (x0, -.11, z+.03), (x1, -.11, z+.03), .012); [rod(m, (x, .0, z+.03), (x, -.11, z+.03), .010) for x in (x0+.05, x1-.05)]; [tint_lamp(m, R, x, -.13, z+.03-R.uniform(.0, .05), R.uniform(.92, 1.18), gl[(i := i+1) % 9]) for x in xs]
    for x, y, r_, f in ((-1.02, 1.12, .19, '#D9B070'), (.95, -1.05, .17, None), (1.55, -1.62, .19, None)): rm.put(p_basket(R, r_, r_*1.1, f) if False else p_bucket(R, r_*.85, r_*1.35), x, y)
    for _ in range(46): x, y = 1.25+Rg.gauss(0, .22), -1.32+Rg.gauss(0, .16); q = Rg.uniform(.012, .035); a = Rg.uniform(0, 6.28); mb_quad(b, [(x+q*math.cos(a+t), y+q*.8*math.sin(a+t), .018+.004*Rg.random()) for t in (0, 1.7, 3.2, 4.6)], Rg.choice(('#A8D0DC', '#8EC0B0', '#D8E4E4', '#D09A5A')))
    on_wall(rm, F, 'WallRight', p_shelf(R, 1.3, 3, .28, .38, '#7E5232', fill_bottles), 1.45, .95, out=.16, solid=False); on_wall(rm, F, 'WallRight', p_logs(R, .9, 3), 3.25, out=.16); on_wall(rm, F, 'WallFront', p_crate(R, .55, .36, None), 1.2, out=.50); on_wall(rm, F, 'WallFront', p_sack_pile(R, (2, 1), '#D8C49A', '#5E7F96'), 3.55, out=.42)
    rm.light('omni', (-X+3.88, Y-1.42, .80), '#FF8A3A', 3.0, 4.2, True); rm.light('omni', (.75, Y-.55, 1.75), '#FFB45E', 2.6, 4.4); rm.light('omni', (1.75, Y-.55, 1.95), '#FFB45E', 1.8, 3.8); rm.light('omni', (-1.45, -.42, 1.35), '#FFB45E', 1.8, 3.6); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.4, 1.65, out=.16, solid=False); rm.light('omni', (-.10, -Y+.52, 1.6), '#FFB45E', 1.6, 3.8)
    rm.exits += [dict(to='tower_house', at=[.12, 0, -.72])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[.05, .05, .25], cam='corner', sky=1.); return rm
ROOMS.update(elders_hall=elders_hall, elders_cellar=elders_cellar, tower_house=tower_house, tower_top=tower_top, tower_cellar=tower_cellar)
THEME_OF.update(elders_hall='scribe', elders_cellar='store', tower_house='inn', tower_top='scribe', tower_cellar='store')
