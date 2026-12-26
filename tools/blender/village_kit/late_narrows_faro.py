# ---------- Narrows: torre delle maree, rifatta sulla tavola: fusto bianco intonacato e rastremato, scarpa di pietrame dove l'intonaco e' caduto,
# fasce dipinte a mano, portale con tettuccio ad arco, ballatoio su mensole curve, lanterna di vetri, cono largo di scandole, braccio di carico.
_nf_H, _nf_TEAL, _nf_WOOD = 7.0, '#4DB0A8', '#A2744C'
_nf_ROCK = ('#A3938C', '#B8A48C', '#968B8A', '#C4B092', '#9C8C80', '#AE9C94', '#8B8382')
_nf_WHITE = '#F3E7D3'


_nf_PL = (PLASTER[0], PLASTER[1]+PLASTER[3]*.34, PLASTER[2], PLASTER[3]*.62)                        # intonaco senza gli strappi disegnati nell'atlante


def _nf_col(h, k=1.): return tuple(q*k for q in hx(h))


def _nf_mix(a, b, t): t = max(0., min(1., t)); return tuple(p+(q-p)*t for p, q in zip(a, b))


def _nf_r(z):
    """Raggio del fusto: rastremato, appena svasato al piede e sotto il ballatoio."""
    t = max(0., z)/_nf_H; return lerp(2.05, 1.42, t)-.07*math.sin(math.pi*min(1, t))


def _nf_wall(a, z, off=0.):
    """Punto della parete (gradi, quota): tonda ma tirata a mano."""
    q = math.radians(a); k = _nf_r(z)*(1+.016*n3((math.cos(q)*1.6, math.sin(q)*1.6, z*.55), 1., 71))+off
    return Vector((math.cos(q)*k, math.sin(q)*k, z))


def _nf_open(a): d = abs((a-300+180) % 360-180); t = max(0, min(1, (d-24)/16)); return t*t*(3-2*t)     # 0 davanti alla porta, 1 altrove


def _nf_top(a):
    """Ciglio della scarpa: alto a sinistra e dietro, scende verso la porta."""
    q = math.radians(a); return (1.36+.42*math.cos(math.radians(a-195))+.24*n3((math.cos(q)*1.7, math.sin(q)*1.7, 0), 1.3, 12))*lerp(.62, 1, _nf_open(a))


def _nf_scarp(a, t, off=0.):
    """Superficie della scarpa: t da 0 (sotto terra) a 1 (ripiano erboso contro il muro)."""
    zt = _nf_top(a); w = .50+.10*math.cos(math.radians(a-185)); w *= _nf_open(a); e = .84
    if t < e: z = lerp(-.45, zt, t/e); b = lerp(w, w*.62, (t/e)**1.3)
    else: s = (t-e)/(1-e); z = zt+.10*math.sin(s*1.57)-.02; b = w*.62*math.cos(s*1.57)-.05*s
    return _nf_wall(a, z, b+off)


def _nf_clip(P, n, d):
    """Taglia il poligono P tenendo il lato n.p <= d."""
    O = []
    for i, p in enumerate(P):
        q = P[(i+1) % len(P)]; a, b = p[0]*n[0]+p[1]*n[1]-d, q[0]*n[0]+q[1]*n[1]-d
        if a <= 0: O.append(p)
        if a*b < 0: t = a/(a-b); O.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
    return O


def _nf_cells(mb, r, seeds, f, clip=(), high=.10, per=0., gap=.035, moss=None, keep=None, dust=0.):
    """Pietrame a secco: ogni pietra e' una cella fra le vicine, con spigoli rotti e dorso bombato. f(x, y, sporgenza) = punto; per = periodo in x."""
    A = [(x+k*per, y) for k in ((-1, 0, 1) if per else (0,)) for x, y in seeds]
    for sx, sy in seeds:
        if keep and not keep(sx, sy): continue
        e = .25 if dust else 1.3; P = [(sx-e, sy-e*.8), (sx+e, sy-e*.8), (sx+e, sy+e*.8), (sx-e, sy+e*.8)]
        for x, y in A:
            d = (x-sx, y-sy); l = math.hypot(*d)
            if 1e-6 < l < 1.8: P = _nf_clip(P, (d[0]/l, d[1]/l), (sx*d[0]+sy*d[1])/l+l/2-gap/2)
            if not P: break
        for n, d in clip: P = _nf_clip(P, n, d) if P else P
        col, k, hh, tx = r.choice(_nf_ROCK), r.uniform(.84, 1.10), high*r.uniform(.65, 1.35), r.choice(S_PAINT); tl = (r.uniform(-.25, .25), r.uniform(-.25, .25)); cut = [r.uniform(.14, .30) for _ in range(40)]
        if len(P) < 3: continue
        while len(P) > 4:                                                                         # i lati troppo corti si fondono nel loro punto medio
            i = min(range(len(P)), key=lambda i: math.dist(P[i], P[i-1]))
            if math.dist(P[i], P[i-1]) > L3(.06, .17, .24): break
            P[i-1] = ((P[i][0]+P[i-1][0])/2, (P[i][1]+P[i-1][1])/2); del P[i]
        c = (sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P)); size = max(math.dist(p, c) for p in P)
        if size < .07: continue
        if C.lod == 0: P = [(p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t) for i, p in enumerate(P) for q, t in ((P[i-1], cut[i]), (P[(i+1) % len(P)], cut[i+15]))]
        n = len(P); lev = ((1., -.05, .50), (.95, .55, .92), (.62, 1., 1.08)) if C.lod == 0 and not dust else ((1., -.05, .55), (.80, .85, 1.02)) if C.lod < 2 else ((.96, .7, .95),); base = _nf_mix(_nf_col(col, k), _nf_col(_nf_WHITE, .95), dust*r.uniform(.4, 1.6)); V, cs, us = [], [], []
        for s, h, sh in lev:
            for x, y in P:
                dx, dy = (x-c[0])*s, (y-c[1])*s; q = (c[0]+dx, c[1]+dy); V.append(f(q[0], q[1], h*hh*(1+tl[0]*dx/size*2+tl[1]*dy/size*2)))
                g = moss(*q) if moss and h > 0 else 0; b = tuple(m*sh*(1+.16*n3((q[0]*3, q[1]*3, sx), 1.)) for m in base); cs.append(_nf_mix(b, _nf_col('#87883F', .95), g)); us.append(uv(tx, .5+.45*dx/size, .5+.45*dy/size))
        F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(lev)-1) for i in range(n)]+[tuple((len(lev)-1)*n+i for i in range(n))]
        mb.add(V, F, us, cs, smooth=C.lod == 0)


def _nf_block(mb, r, c, size, col, reg=None, rnd=.22, rz=0., seg=None):
    """Blocco consumato: pianta a rettangolo stondato, dorso bombato, niente spigoli vivi. c = centro della base."""
    n = seg or L3(12, 8, 6); reg = reg or r.choice(S_PAINT); V, us, cs = [], [], []; w, d, h = size; k = r.uniform(.9, 1.06); J = [r.uniform(-.04, .04) for _ in range(n)]
    lev = ((1, 0, .6), (1.01, .72, .95), (.95, .95, 1.08), (.70, 1.02, 1.04)) if C.lod == 0 else ((1, 0, .65), (.96, .92, 1.03))
    for s, t, sh in lev:
        for i in range(n):
            a = 6.2832*(i+.5)/n; x, y = math.cos(a), math.sin(a); m = (abs(x)**4+abs(y)**4)**-.25*(1-rnd*.3+J[i])*s
            V.append(Vector(c)+Matrix.Rotation(math.radians(rz), 3, 'Z') @ Vector((x*m*w/2, y*m*d/2, t*h+J[i]*.15*h))); us.append(uv(reg, .5+.4*x*s, .2+.6*t if s > .9 else .5+.4*y*s)); cs.append(tuple(q*sh*k for q in _nf_col(col)))
    mb.add(V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(lev)-1) for i in range(n)]+[tuple((len(lev)-1)*n+i for i in range(n))], us, cs, smooth=C.lod == 0)


def _nf_arch(mb, r0, r1, y0, y1, foot, spring, col, wob=0., cut=0., n=None):
    """Cornice ad arco: sale da foot, gira attorno a z = spring, scende. Sezione smussata fra i raggi r0-r1 e le profondita' y0 (davanti)-y1."""
    n = n or L3(12, 8, 5); m = L3(4, 2, 1); path = [(1, 0, lerp(foot, spring, i/m), 0.) for i in range(m)]+[(math.cos(math.pi*i/n), math.sin(math.pi*i/n), spring, 1.) for i in range(n+1)]+[(-1, 0, lerp(spring, foot, i/m), 0.) for i in range(1, m+1)]
    b = min(.035, (r1-r0)*.3); sec = [(r0, y1), (r0, y0+b), (r0+b, y0), (r1-b, y0), (r1, y0+b), (r1, y1)] if C.lod < 2 else [(r0, y1), (r0, y0), (r1, y0), (r1, y1)]; V, us, cs = [], [], []
    for q, (cx, cz, z, _) in enumerate(path):
        for j, (rr, y) in enumerate(sec):
            e = wob*n3((cx*2, cz*2+z, j*.4), 1.6, 9); rr = rr+(e if rr > (r0+r1)/2 else 0); p = Vector((cx*rr, y+e*.5, z+cz*rr)); V.append(p); us.append(uv(PLASTER, tri_wave(q*.19), tri_wave(j*.23))); k = lerp(.80, 1.0, min(1, max(0, p.z)/.5))*(.72 if y == y1 else 1.)*(1+.10*n3((p.x*3, p.y, p.z*3), 1., 3)); cs.append(tuple(c*k for c in _nf_col(col)))
    s = len(sec); mb.add(V, [(q*s+j, q*s+j+1, (q+1)*s+j+1, (q+1)*s+j)[::-1] for q in range(len(path)-1) for j in range(s-1)], us, cs, smooth=C.lod == 0)
    for e in (0, len(path)-1): mb.add(V[e*s:e*s+s], [tuple(range(s)) if e == 0 else tuple(range(s))[::-1]], us[:s], cs[:s], smooth=False)


def _nf_band(mb, z0, z1, seed, col=_nf_TEAL, r_=None):
    """Fascia dipinta a pennello: bordi che ondeggiano, spessore di vernice, qualche sbiadita."""
    n = L3(40, 20, 10); V, us, cs = [], [], []; o_ = L3(.020, .022, .035)
    for i in range(n+1):
        a = 360*(i % n)/n; q = math.radians(a); e = [.045*n3((math.cos(q)*2.6, math.sin(q)*2.6, seed+k), 1.2)+.005*(((i % n)*7+k*3) % 5-2)*(C.lod == 0) for k in (0, 5)]; lo, hi = z0+e[0], z1+e[1]
        for z, off, sh in ((lo, -.01, .7), (lo+.02, o_, .94), (hi-.02, o_, 1.04), (hi, -.01, .85)):
            V.append(_nf_wall(a, z, off)); us.append(uv(PLASTER, tri_wave(i/n*8), tri_wave(z*.8))); f = max(0, n3((math.cos(q)*4, math.sin(q)*4, z*1.4+seed), 1.6)*1.5-.22); cs.append(_nf_mix(_nf_col(col, sh*(1+.22*n3((math.cos(q)*3, math.sin(q)*3, z*2), 1.3, seed))), _nf_col('#CFE2D2'), f))
    mb.add(V, [(i*4+j, (i+1)*4+j, (i+1)*4+j+1, i*4+j+1) for i in range(n) for j in range(3)], us, cs, smooth=True)


def _nf_body(mb):
    """Intonaco bianco caldo: ombre rosate basse, mani di calce una sull'altra."""
    n, m = L3(40, 20, 10), L3(16, 8, 8); V, us, cs = [], [], []
    for j in range(m+1):
        z = lerp(-.5, _nf_H, j/m)
        for i in range(n+1):
            a = 360*(i % n)/n; q = math.radians(a); V.append(_nf_wall(a, z)); us.append(uv(PLASTER, tri_wave(i/n*4), min(.98, .34+.62*tri_wave(z/1.9)))); g = n3((math.cos(q)*2.4, math.sin(q)*2.4, z*.9), 1.2, 23)
            c = _nf_mix(_nf_col(_nf_WHITE, 1.02), _nf_col('#D9C2B2'), .25+1.1*g-.05*z); cs.append(_nf_mix(c, _nf_col('#B99E8C'), .55-max(0, z-.6)*.6))
    mb.add(V, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], us, cs, smooth=True)


def _nf_patch(mb, a0, z0, ra, rz, seed):
    """Intonaco caduto: un grappolo di pietre del muro che spunta dalla calce, contorno frastagliato. ra, rz = mezze misure in metri."""
    if C.lod == 2: return
    r = random.Random(seed); rr = _nf_r(z0); S = []; y, k = -rz-.25, 0
    while y < rz+.3: S += [(x_*.36-ra-.4+(.18 if k % 2 else 0)+r.uniform(-.14, .14), y+r.uniform(-.08, .08)) for x_ in range(int((2*ra+.8)/.36)+1)]; y += .23; k += 1
    inn = lambda x, y: math.hypot(x/ra, y/rz) < 1+.9*n3((x*2, y*2, seed), 1.3)
    _nf_cells(mb, r, S, lambda x, y, h: _nf_wall(a0+math.degrees(x/rr), z0+y, h-.012), (), .07, gap=.012, keep=inn, dust=.32)


def _nf_foot(mb):
    """Scarpa: malta scura, pietrame, zolla d'erba sul ripiano."""
    n = L3(48, 24, 16); T_ = [0, .84, .93, 1.] if C.lod else [0, .3, .6, .84, .89, .95, 1.]; V, cs, us = [], [], []; tx = S_PAINT[2]
    for i in range(n+1):
        a = 324+312*i/n; w = i % 2
        for t in T_:
            V.append(_nf_scarp(a, t, -.015)); g = 1 if t > .87 else 0; c = _nf_mix(_nf_col('#6B5E58' if C.lod < 2 else '#8C7F78', .8) , _nf_col('#949448'), g); cs.append(c); us.append(uv(tx, tri_wave(i*.23), t))
    s = len(T_); mb.add(V, [(i*s+j, (i+1)*s+j, (i+1)*s+j+1, i*s+j+1) for i in range(n) for j in range(s-1)], us, cs, smooth=C.lod < 2)
    r = random.Random(417); K = 2.45; L_ = 2*math.pi*K; S = []; y = .12; k = 0
    while y < 2.05:                                                                               # corsi storti, pietre grosse in basso
        w = lerp(.70, .46, y/2.05); N = round(L_/w); S += [((i+.5*(k % 2)+r.uniform(-.26, .26))*L_/N, y+r.uniform(-.09, .09)) for i in range(N)]; y += w*.78; k += 1
    S = [(x, y) for x, y in S if _nf_open(math.degrees(x/K)) > .06]
    _nf_cells(mb, r, S, lambda x, y, h: _nf_scarp(math.degrees(x/K), max(0, min(.99, y/2.14)), h), [((0, 1), 1.93), ((0, -1), 0.)], .11, L_, moss=lambda x, y: max(0, min(.9, (y-1.62)*2.2+1.3*n3((x*.8, y, 0), 1., 5))))
    for i in range(L3(60, 24, 0)):                                                               # ciuffi sul ciglio
        a = r.uniform(0, 360)
        if _nf_open(a) < .5 or n3((math.cos(math.radians(a))*2, math.sin(math.radians(a))*2, 0), 1., 8) < -.12: continue
        blade(mb, r, _nf_scarp(a, r.uniform(.84, .97), -.02), r.uniform(.10, .24), L3(.035, .07, .1), r.uniform(.2, .7), math.radians(a+r.uniform(-50, 50)), r.choice((0, 1, 2)), .75)


def _nf_portal(mb, R):
    """Portale nel riferimento della porta: spallette e arco intonacati, cornice verde, tettuccio ricurvo di assi."""
    with tint(mb, '#D8C8B2'): door(mb, R, 1.0, 1.95, col='#3F9E98', step=False)
    _nf_arch(mb, .63, .93, -.24, .42, -.62, 1.45, _nf_WHITE, .05); _nf_arch(mb, .505, .655, -.30, -.10, 1.12, 1.45, _nf_TEAL, .012)
    r = random.Random(52)
    for sg in (-1, 1):                                                                            # pietre d'angolo al piede delle spallette
        for z, w in ((-.62, .46), (-.28, .40), (.02, .36))[:L3(3, 2, 1)]: _nf_block(mb, r, (sg*.80, -.12, z), (w, .42, .32), r.choice(_nf_ROCK[:4]))
    pts = [(-1.36, 1.55), (-1.20, 1.60)]+[(-1.03*math.cos(t), 1.42+1.02*math.sin(t)) for t in [math.radians(lerp(20, 160, i/9)) for i in range(10)]]+[(1.20, 1.60), (1.36, 1.55)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        l = math.dist(p, q); f0, b0 = -.66+r.uniform(-.06, .05), .30
        with put(mb, (p[0]+q[0])/2, 0, (p[1]+q[1])/2+.012*(i % 2), 0, 0, -math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))), tint(mb, r.choice(('#8E7460', '#9C8068', '#7E6A5C', '#A68A6E'))):
            for k in range(L3(2, 1, 1)): kk = L3(2, 1, 1); y0, y1 = lerp(f0, b0, k/kk), lerp(f0, b0, (k+1)/kk)+(.10 if k+1 < kk else 0); plank(mb, R, (0, (y0+y1)/2, .035*k), (l+.05, y1-y0, .06), long=1)
    with tint(mb, _nf_WOOD):
        for sg in (-1, 1): log(mb, R, (sg*.93, -.10, 1.05), (sg*1.17, -.42, 1.56), .05, wob=.1, seg=2)


def _nf_steps(mb):
    """Quattro alzate di pietra consumata, piu' larghe in basso (riferimento gia' girato verso la porta)."""
    r = random.Random(9)
    for i in range(4):
        z = .155*(4-i); w = 1.36+.10*i; k = L3((2, 3, 2, 3)[i], 2, 1); x = -w/2; W_ = [r.uniform(.75, 1.25) for _ in range(k)]; s = w/sum(W_)
        _nf_block(mb, r, (0, -2.12-.32*(i+.5)+.05, -.3), (w-.04, .46, z+.24), '#8E8078', seg=4 if C.lod else 8, rnd=.02)
        for q in W_: q *= s; _nf_block(mb, r, (x+q/2, -2.12-.32*(i+.5), z-.13), (q-.012, .37, .13), r.choice(('#B4A8A0', '#C0B2A0', '#A89EA0', '#BBAE9C')), rnd=.10); x += q


def _nf_window(mb, R):
    """Finestrella ad arco: cornice verde, vetri accesi, tettuccio e davanzale."""
    with on_drum(mb, _nf_r(4.05)-.01, 306, 3.86, 5):
        arch_win(mb, R, .44, .80, frame='#3E8C88', st=_nf_TEAL); r = random.Random(4)
        with tint(mb, '#8A6446'): plank(mb, R, (0, -.15, -.12), (.86, .30, .10)); [plank(mb, R, (x, -.09, -.24), (.09, .18, .16)) for x in (-.28, .28)]
        pts = [(-.50, .50), (-.38, .62), (-.22, .85), (0, .95), (.22, .85), (.38, .62), (.50, .50)]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            with put(mb, (p[0]+q[0])/2, -.13, (p[1]+q[1])/2+.07, 0, 0, -math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))), tint(mb, r.choice(('#3F9C96', '#56B4AC', '#4AA8A0'))): plank(mb, R, (0, 0, 0), (math.dist(p, q)+.04, .40+r.uniform(-.03, .03), .055), long=1)


def _nf_gallery(mb, R, zg):
    """Ballatoio: assito a raggiera, fascia curva, mensole intagliate col bottone, ringhiera bassa."""
    ro = 2.25
    with tint(mb, _nf_WOOD):
        deck_ring(mb, R, 1.2, ro, zg); n = L3(30, 20, 13)
        lathe(mb, [(ro-.16, zg-.17, .55), (ro+.02, zg-.17, .75), (ro+.05, zg-.10, 1.05), (ro+.05, zg-.02, 1.1), (ro-.02, zg+.02, .9)], W_PAINT[1], n=n, rep=6)
        lathe(mb, [(ro-.14, zg-.09, .5), (1.25, zg-.09, .4)], W_PAINT[1], n=n, rep=4)
        m = 13
        for i in range(m):
            a = math.radians(360*i/m+4); p = Vector((math.cos(a)*2.17, math.sin(a)*2.17, zg)); (log(mb, R, p-Vector((0, 0, .05)), p+Vector((R.uniform(-.02, .02), R.uniform(-.02, .02), .90)), .056, .05, wob=.14, seg=1) if C.lod == 0 else _nf_pole(mb, [p, p+Vector((0, 0, .90))], .056))
    for i in range(10):
        with on_drum(mb, _nf_r(6.4)-.02, 36*i+6):
            P_ = [(.06, -1.06), (-.06, -.90), (-.13, -.66), (-.28, -.40), (-.50, -.22), (-.78, -.13)][::L3(1, 2, 5)]+[(-.78, -.13)]*(C.lod == 1); _nf_pole(mb, [Vector((0, y, zg+z)) for y, z in P_], lambda t: lerp(.095, .085, t), sd=i)
            if C.lod == 0: _nf_block(mb, R, (0, -.05, zg-1.10), (.25, .25, .20), '#A87850', W_PAINT[2], rnd=.6, seg=8)
    N = m*L3(2, 1, 1)
    for z, w in ((.42, .036), (.80, .054)): _nf_pole(mb, [Vector((math.cos(a)*2.17, math.sin(a)*2.17, zg+z+.018*math.sin(i*2.3+z))) for i in range(N) for a in (math.radians(360*i/N+4),)], w, sd=int(z*50), close=True)


def _nf_lamp(mb, R, zg):
    """Lanterna: parapetto bianco, anelli e montanti verdi, vetri aperti sul lume di ottone acceso."""
    rl = 1.28; n = L3(24, 14, 8); z0, z1 = zg+.46, zg+1.60
    with tint(mb, _nf_WHITE): lathe(mb, [(rl+.03, zg-.02, .8), (rl, z0, 1.), (rl-.14, z0+.10, .9), (0, z0+.10, .7)], _nf_PL, n=n, wob=.01)
    with tint(mb, _nf_TEAL):
        lathe(mb, [(rl-.01, z0-.03, .7), (rl+.07, z0, .95), (rl+.07, z0+.15, 1.05), (rl-.12, z0+.18, .9), (rl-.12, z0+.05, .7)], PLASTER, n=n)
        lathe(mb, [(rl-.10, z1+.06, .6), (rl-.10, z1-.08, .7), (rl+.06, z1-.08, .95), (rl+.08, z1+.10, 1.05), (rl-.05, z1+.16, .8)], PLASTER, n=n)
        for i in range(6):
            with on_drum(mb, rl-.02, 60*i+12): plank(mb, R, (0, 0, (z0+z1)/2), (.085, .11, z1-z0), long=2)
    with tint(mb, '#6A4A38'): lathe(mb, [(rl+.02, z1+.10, .8), (0, z1+.10, .8)], W_PAINT[1], n=n)                    # soffitto di assi
    for i in range(6 if C.lod < 2 else 0):                                                          # vetri: negli angoli dei telai la salsedine li rende bianchi
        g = lambda u, v: Vector((math.cos(math.radians(60*(i+u)+12)), math.sin(math.radians(60*(i+u)+12)), 0))*(rl-.04)*math.cos(math.radians(30))/math.cos(math.radians(60*u-30))+Vector((0, 0, lerp(z0+.10, z1, v)))
        for p in ([(0, .50), (.05, .62), (.18, .82), (.44, 1.), (0, 1.)], [(1., .42), (1., 0), (.66, 0), (.86, .14), (.95, .28)]):
            q = [g(*k) for k in p]; n_ = len(q)
            for w, k in ((q, 1.05), (q[::-1], .9)): mb.add(w, [tuple(range(n_))], [uv(_nf_PL, .4, .4)]*n_, [_nf_col('#CFE6E4', k)]*n_, smooth=False)
    m = L3(14, 7, 6); zb = z0+.10
    with tint(mb, '#C99A4A'):
        lathe(mb, [(.36, zb, .7), (.34, zb+.08, 1.), (.15, zb+.12, .8), (.13, zb+.22, .9), (.27, zb+.27, 1.1), (.27, zb+.31, .9)], PLASTER, n=m)
        lathe(mb, [(.36, zb+.74, .7), (.30, zb+.80, 1.), (.10, zb+.92, 1.1), (.05, zb+1.06, .9), (0, zb+1.08, .9)], PLASTER, n=m)
        for i in range(L3(6, 4, 0)):
            with on_drum(mb, .30, 360*i/L3(6, 4, 1)): plank(mb, R, (0, 0, zb+.52), (.03, .03, .46), long=2, bev=.004)
    with tint(mb, '#FBE3A0'): lathe(mb, [(.20, zb+.29, .95), (.27, zb+.50, 1.1), (.24, zb+.75, 1.05)], (FIRE[0]+FIRE[2]*.75, FIRE[1], FIRE[2]*.24, FIRE[3]), n=m)
    ch = zb+1.05; log_iron(mb, R, (0, 0, ch), (0, 0, z1+.12))


def _nf_roof(mb, R, zg):
    """Cono basso e largo: spiovente appena insellato verso la gronda, gronda che ondeggia, teste dei travetti."""
    z0, h, re_ = zg+1.66, 1.42, 2.06
    def f(u, v):
        a = 2*math.pi*u; k = (1-v+.10*(1-v)**5)/1.10; e = (1-v)**2; r = re_*k*(1+.018*math.sin(5*a+1)*e)+.05*v
        return Vector((math.cos(a)*r, math.sin(a)*r, z0+h*v+.035*math.sin(3*a+.6)*e+.05*math.sin(math.pi*v)))
    roof_face(mb, R, f, 'slate', '#64768C', su=.34, sv=.27, curved=3, T=.09)
    with tint(mb, '#8A6246'):
        for i in range(L3(18, 0, 0)):                                                             # da lontano non si vedono
            a = 2*math.pi*(i+.5)/18; d = Vector((math.cos(a), math.sin(a), 0)); log(mb, R, d*1.22+Vector((0, 0, z0+.44)), d*1.93+Vector((0, 0, z0-.03)), .045, wob=.1, seg=1, ends=(0, 1))
    z = z0+h
    with tint(mb, _nf_TEAL): lathe(mb, [(.24, z-.13, .7), (.22, z-.02, 1), (.13, z+.10, 1), (.14, z+.17, 1.05), (0, z+.30, 1.)], PLASTER, n=L3(12, 8, 6))
    log_iron(mb, R, (0, 0, z+.2), (0, 0, zg+4.05)); [log_iron(mb, R, (-.30*c_, -.30*s_, zg+3.78), (.30*c_, .30*s_, zg+3.78)) for c_, s_ in ((1, 0), (0, 1))]


def _nf_pole(mb, P_, r, col=_nf_WOOD, sd=1, close=False):
    """Legno tondo curvato in un pezzo solo, raggio r (o r(t)), venatura lungo l'asse."""
    n = L3(6, 4, 3); q = random.Random(sd); rg = q.choice(W_PAINT); J = [q.uniform(.86, 1.08) for _ in range(n)]; V, us, cs = [], [], []; N = len(P_)
    for i, p in enumerate(P_):
        d = ((P_[(i+1) % N] if close else P_[min(i+1, N-1)])-P_[i-1 if close else max(0, i-1)]).normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((0, 1, 0))).normalized(); t = s.cross(d); w = (r(i/(N-1)) if callable(r) else r)*q.uniform(.92, 1.07)
        for k in range(n+1): a = 6.2832*(k % n)/n; V.append(p+(s*math.cos(a)+t*math.sin(a))*w*J[k % n]); us.append(uv(rg, tri_wave(i*.21), tri_wave(k/n*2)*.9+.05)); cs.append(_nf_col(col, .95+.12*J[k % n]*math.sin(a)))
    m = n+1; F = [(i*m+k, i*m+k+1, ((i+1) % N)*m+k+1, ((i+1) % N)*m+k) for i in range(N if close else N-1) for k in range(n)]+([] if close else [tuple(range(n))[::-1], tuple((N-1)*m+k for k in range(n))])
    a, b, c = V[F[0][0]], V[F[0][1]], V[F[0][2]]; mb.add(V, F if (b-a).cross(c-a).dot((a+c)/2-(P_[0]+P_[1])/2) > 0 else [f[::-1] for f in F], us, cs, smooth=True)


def _nf_rope(mb, P_, r=.03, col='#C79A5C'):
    """Fune: tubo continuo con la treccia segnata a chiaro e scuro."""
    n = L3(6, 4, 3); V, us, cs = [], [], []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(0, i-1)]).normalized(); s = d.cross(Vector((.23, .94, .1))).normalized(); t = d.cross(s)
        for k in range(n): a = 6.2832*(k/n+.17*i); V.append(p+(s*math.cos(a)+t*math.sin(a))*r); us.append(uv(PLASTER, .3, .4)); cs.append(_nf_col(col, (.72, 1.08)[(k+i) % 2]))
    m = len(P_); F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1], tuple((m-1)*n+k for k in range(n))]
    a, b, c = V[F[0][0]], V[F[0][1]], V[F[0][2]]; o = (b-a).cross(c-a).dot((a+c)/2-(P_[0]+P_[1])/2) > 0; mb.add(V, F if o else [f[::-1] for f in F], us, cs, smooth=True)


def _nf_coil(mb, p, q, w, k, r=.028):
    """Legatura: k giri di fune attorno al legno che va da p a q, di raggio w."""
    if C.lod: _nf_rope(mb, [p, q], w+.025); return
    d = (q-p); s = d.normalized().cross(Vector((.3, .2, .9))).normalized(); t = d.normalized().cross(s); N = k*L3(8, 5, 3); _nf_rope(mb, [p+d*(i/N)+(s*math.cos(6.2832*k*i/N)+t*math.sin(6.2832*k*i/N))*w for i in range(N+1)], r)


def _nf_crane(mb, R, zg):
    """Braccio di carico: trave alla quota della ringhiera, saetta fino al muro, fune con bozzello, anello e gancio. Torna i punti nel mondo."""
    wa = _nf_r(5.75)-.03; zb = zg+.86; pin, tip, low = Vector((1.55, 0, zb-.02)), Vector((4.02, 0, zb+.03)), Vector((wa, 0, 5.80)); knee = Vector((3.62, 0, zb-.05))
    with tint(mb, '#A97C50'):
        log(mb, R, (2.14, 0, zg-.12), (2.14, 0, zb+.22), .12, .11, wob=.1); log(mb, R, pin, tip, .115, .10, wob=.10); log(mb, R, low, knee, .10, .095, wob=.10)
        plank(mb, R, (wa+.05, 0, 5.80), (.16, .46, .36), long=1)
    up = Vector((0, 0, 1))
    if C.lod < 2:
        _nf_coil(mb, Vector((1.98, 0, zb)), Vector((2.32, 0, zb)), .135, 4); _nf_coil(mb, tip-Vector((.36, 0, .0)), tip-Vector((.12, 0, 0)), .125, 3); _nf_coil(mb, low.lerp(knee, .06), low.lerp(knee, .14), .118, 3)
    a, b = tip+Vector((-.30, 0, -.11)), low.lerp(knee, .10)+Vector((0, 0, -.10)); _nf_rope(mb, [a.lerp(b, i/L3(14, 6, 3))-up*.62*math.sin(math.pi*i/L3(14, 6, 3)) for i in range(L3(14, 6, 3)+1)], .024)
    return mb.M @ (tip+Vector((-.24, 0, -.10)))


def _nf_tackle(mb, R, p):
    """Fune a piombo sotto la punta del braccio: bozzello di legno, cappio annodato, gancio di ferro."""
    up = Vector((0, 0, 1)); zz = lambda a, b, n: [p-up*lerp(a, b, i/n) for i in range(n+1)]; _nf_rope(mb, zz(-.04, 1.50, L3(14, 5, 2)), .034)
    with put(mb, p.x, p.y, p.z-1.86, 12):
        with tint(mb, '#8E6240'):
            for y in (-.075, .075): plank(mb, R, (0, y, .20), (.24, .05, .42), long=2, bev=.03)
        if C.lod == 0:
          with put(mb, 0, 0, .20, 0, 90): lathe(mb, [(0, -.05, .8), (.10, -.05, .9), (.08, 0, .7), (.10, .05, .9), (0, .05, .8)], IRON, n=L3(12, 8, 5))
        with tint(mb, '#8E6240'): plank(mb, R, (0, 0, .42), (.16, .20, .06))
    q = p-up*1.80; N = L3(18, 9, 6)                                                                  # cappio a goccia che passa nel bozzello
    P_ = [q+Vector((.17*math.sin(6.2832*i/N)*(1-.55*math.cos(6.2832*i/N)), .02*math.cos(3.14*i/N), -.42+.40*math.cos(6.2832*i/N))) for i in range(N+1)]; _nf_rope(mb, P_, .030)
    _nf_coil(mb, q-up*.80, q-up*.96, .05, 3, .026)
    g = q-up*.94; H_ = [(0, 0), (0, -.14), (.075, -.21), (.10, -.30), (.05, -.38), (-.04, -.38), (-.10, -.31), (-.11, -.24)][::L3(1, 1, 2)]
    m = L3(6, 4, 3); V = []
    for i, (x, z) in enumerate(H_):
        a_, b_ = H_[max(0, i-1)], H_[min(len(H_)-1, i+1)]; d = Vector((b_[0]-a_[0], 0, b_[1]-a_[1])).normalized(); s = Vector((0, 1, 0)); t = d.cross(s); w = .026*(1 if i < len(H_)-1 else .3); V += [g+Vector((x, 0, z))+(s*math.cos(6.2832*k/m)+t*math.sin(6.2832*k/m))*w for k in range(m)]
    mb.add(V, [(i*m+k, i*m+(k+1) % m, (i+1)*m+(k+1) % m, (i+1)*m+k) for i in range(len(H_)-1) for k in range(m)]+[tuple(range(m))[::-1], tuple((len(H_)-1)*m+k for k in range(m))], [uv(IRON, .4, .5)]*len(V), [1.]*len(V), smooth=True)


def _nf_props(mb, R):
    """Roba del guardiano, addossata alla scarpa a sinistra della porta: barili, cesta, fune; i vecchi pali d'ormeggio."""
    for x, y, r, h in ((-1.05, -2.82, .29, .72), (-1.62, -2.62, .24, .50)):
        with put(mb, x, y, 0, R.uniform(0, 90)): barrel(mb, R, r, h, None, '#A4744A')
    merge(mb, basket(R, .26, .24), -.55, -3.02)
    for k in range(L3(3, 1, 1)): N = L3(16, 7, 6); _nf_rope(mb, [Vector((-2.22+(.24-.02*k)*math.cos(6.2832*i/N), -2.25+(.24-.02*k)*math.sin(6.2832*i/N), .04+.065*k)) for i in range(N+1)], .036)
    for x, y in ((-2.9, -2.2), (3.4, -2.6), (3.0, -3.0), (-3.3, -.8)): log(mb, R, (x, y, -.4), (x+.05, y, R.uniform(.5, .95)), .10, .085, wob=.2)


def _nf_tower(R):
    mb = MB(); zg = _nf_H
    with put(mb, 0, 0, 0, 0, 0, -4.5):
        _nf_body(mb); _nf_foot(mb)
        for k, (a, b) in enumerate(((3.20, 3.58), (4.98, 5.24), (5.62, 5.86))): _nf_band(mb, a, b, 3.7*k+1)
        for q in ((236, 1.95, .62, .42, 3), (200, 2.25, .60, .40, 8), (266, 1.62, .40, .36, 5), (341, 1.75, .45, .40, 6), (70, 2.05, .75, .40, 11), (128, 2.30, .55, .36, 14), (30, 4.40, .34, .20, 17), (238, 4.42, .30, .17, 21)): _nf_patch(mb, *q)
        _nf_window(mb, R); _nf_gallery(mb, R, zg); _nf_lamp(mb, R, zg); _nf_roof(mb, R, zg)
        with put(mb, 0, 0, 0, -12): tip = _nf_crane(mb, R, zg)
    _nf_tackle(mb, R, tip)
    with on_drum(mb, 2.02, 300, .62): _nf_portal(mb, R)
    with put(mb, 0, 0, 0, 30): _nf_steps(mb)
    _nf_props(mb, R)
    return mb, [((-1.45, -1.45, -.4), (1.45, 1.45, 3.4)), ((-2.05, -.9, -.4), (2.05, .9, 3.0)), ((-.9, -2.05, -.4), (.9, 2.05, 3.0)), ((-1.55, -1.2, 3.4), (.95, 1.2, _nf_H)), ((-2.4, -1.8, _nf_H-.1), (1.4, 1.8, _nf_H+.05)), ((-1.6, -1., _nf_H), (.5, 1., _nf_H+3.2)), ((-2.7, -1.2, -.4), (2.7, 1.8, .6))]


LATE["coast_tide_tower"] = weathered(_nf_tower, moss=.45, walls=.35)
