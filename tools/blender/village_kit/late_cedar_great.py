# Cedar Deep, la casa alta che domina la tavola 02-cedar-boscaioli, fra i due cedri: base di pietra, piano d'assi sporgente, timpano, tetto a campana.
# Prefisso _gh_ per le funzioni di supporto. Ogni gruppo prende un seme proprio, cosi' i tre LOD hanno la stessa sagoma.
GH_X, GH_Y, GH_S = 3.3, 3.2, 3.2                                                                  # base di pietra: mezza larghezza, mezza profondita', altezza
GH_X2, GH_Y2, GH_Z2 = 3.55, 3.40, 3.42; GH_ZT = GH_Z2+2.9                                         # primo piano: pareti, pavimento, soffitto
GH_XE, GH_ZE, GH_ZR = 5.2, 5.72, 15.52; GH_YF, GH_YB, GH_RAKE = -GH_Y2-1.0, GH_Y2+.7, .55         # tetto: gronda, colmo, sporti; RAKE = quanto il colmo si protende oltre la gronda
GH_BEAM, GH_DARK, GH_TRIM, GH_RAIL = '#B65C36', '#A04E30', '#AC4C28', '#C07440'                      # travi rosse della tavola
GH_GOLD, GH_LAP = ('#D08C4C', '#C27C3E', '#DC9C5A', '#B87238', '#CC8646'), ('#A0603A', '#925430', '#AC6C40', '#8A5034')   # assi dorate; assi a scandola del timpano dietro
GH_GREY = ('#A89A8C', '#8E857C', '#B4A592', '#7F7A78', '#9C8E80', '#867C74')                         # pietre tonde della base


def _gh_sub(R): return random.Random(R.randrange(1 << 30))


def _gh_z(x, y):
    """Quota del tetto: falda concava, colmo insellato che risale verso il fronte, gronde appena rialzate agli angoli."""
    w = 1-min(1, abs(x)/GH_XE); t = (y-GH_YF)/(GH_YB-GH_YF); d = -1.25*(1-(1-t/.65)**2) if t < .65 else -1.25+.42*((t-.65)/.35)**2
    return GH_ZE+(GH_ZR-GH_ZE)*(.15*w+.85*w**2.5)+d*w**1.6+.34*(2*min(1, max(0, t))-1)**2*(1-w)**2


def _gh_arc():
    """Tabella: tratto di falda percorso dalla gronda (0-1) -> frazione della larghezza."""
    P = [(i/200, GH_XE*i/200, GH_ZE+(GH_ZR-GH_ZE)*(.15*i/200+.85*(i/200)**2.5)) for i in range(201)]; D = [0.]
    for a, b in zip(P, P[1:]): D.append(D[-1]+math.hypot(b[1]-a[1], b[2]-a[2]))
    return [d/D[-1] for d in D], D[-1]


GH_ARC, GH_LEN = _gh_arc()


def _gh_w(v):
    v = min(1., max(0., v)); k = next(i for i in range(1, 201) if GH_ARC[i] >= v-1e-9); a, b = GH_ARC[k-1], GH_ARC[k]; return (k-1+(v-a)/(b-a))/200


def _gh_falda(sg):
    """Superficie della falda: u da davanti a dietro, v dalla gronda al colmo (lunghezza d'arco)."""
    def f(u, v): w = _gh_w(v); x = sg*GH_XE*(1-w); y = lerp(GH_YF-GH_RAKE*w*w, GH_YB+.15*w*w, u); return Vector((x, y, _gh_z(x, y)))
    return f


def _gh_off(f, u, v, o):
    """Punto della falda spostato di o lungo la perpendicolare (negativo = verso l'interno): sul ripido la verticale non basta."""
    vv = min(.99, max(.01, v)); d = f(u, vv+.01)-f(u, vv-.01); s_ = 1 if d.x < 0 else -1; return f(u, v)+Vector((s_*d.z, 0, -s_*d.x)).normalized()*o


def _gh_half(z, y):
    """Mezza larghezza del timpano alla quota z."""
    a, b = 0., GH_XE
    for _ in range(30): m = (a+b)/2; a, b = (m, b) if _gh_z(m, y) > z else (a, m)
    return a


def _gh_sweep(mb, R, P, W, T, side, col=GH_TRIM):
    """Trave scolpita a sezione rettangolare smussata lungo i punti P: W mezza altezza, T mezzo spessore verso side."""
    P = [Vector(p) for p in P]; S = Vector(side).normalized(); m = len(P)-1; k = L3(8, 4, 4); c_ = .74; r = R.choice(W_PAINT); u0 = R.uniform(0, .4); vs, us, cs, F = [], [], [], []; D = 0.
    sec = [(-1, -c_), (-c_, -1), (c_, -1), (1, -c_), (1, c_), (c_, 1), (-c_, 1), (-1, c_)] if k == 8 else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, p in enumerate(P):
        d = (P[min(m, i+1)]-P[max(0, i-1)]).normalized(); n = S.cross(d).normalized(); D += (p-P[i-1]).length if i else 0; g = 1+.13*n3((D*1.3, 3, u0*9), 1.)
        for j, (a, b) in enumerate(sec): vs.append(p+S*a*T[i]+n*b*W[i]); us.append(uv(r, tri_wave(u0+D/2.1), .08+.84*(j/k if j < k/2 else 1-(j-k/2)/k))); cs.append(g*(1.10 if b > .9 else .74 if b < -.9 else .95))
    F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(m) for j in range(k)]+[tuple(range(k)), tuple(m*k+j for j in range(k))]; out = []
    for q, f in enumerate(F):                                                                     # ogni faccia guarda in fuori
        i = min(m-1, q//k); c = P[0].lerp(P[1], .5) if q == m*k else P[-1].lerp(P[-2], .5) if q > m*k else (P[i]+P[i+1])/2; Q = [vs[a] for a in f]; n = (Q[1]-Q[0]).cross(Q[2]-Q[0]); out.append(f if n.dot(sum(Q, Vector())/len(Q)-c) > 0 else f[::-1])
    with tint(mb, col): mb.add(vs, out, us, cs, smooth=False)


def _gh_curve(K, n):
    """Curva morbida (Catmull-Rom) per i punti K: n tratti per ogni intervallo."""
    K = [Vector(p) for p in K]; Q = []
    for i in range(len(K)-1):
        p0, p1, p2, p3 = K[max(0, i-1)], K[i], K[i+1], K[min(len(K)-1, i+2)]
        for j in range(n): t = j/n; Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return Q+[K[-1]]


def _gh_strip(mb, r, s0, s1, z0, za, zb, y, col, off):
    """Un'asse verticale vista da fuori: faccia piana e, da vicino, i due spigoli smussati che scendono nella fuga. La vena si specchia ogni 2,2 m, non si stira."""
    e = min(.022, (s1-s0)*.2); X = [(s0, .05, .34), (s0+e, 0, 1.), (s1-e, 0, 1.04), (s1, .05, .34)] if C.lod == 0 else [(s0+.007, 0, .97), (s1-.007, 0, 1.)]
    zt = min(za, zb); Z = [z0]+([z for z in (off+2.2*k for k in range(-2, 9)) if z0+.05 < z < zt-.05] if C.lod < 2 else [])+[None]; vs, us, cs = [], [], []; m = len(X)
    for z in Z:
        for x, d, c in X: q = lerp(za, zb, (x-s0)/(s1-s0)) if z is None else z; vs.append((x, y+d, q)); us.append(uv(r, tri_wave((q-off)/2.2) if C.lod < 2 else min(1, (q-z0)/2.6), .06+.88*(x-s0)/(s1-s0))); cs.append(c)
    with tint(mb, col): mb.add(vs, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(Z)-1) for i in range(m-1)], us, cs, smooth=False)


def _gh_boards(mb, seed, a, b, zb, gaps=(), w=.40, top=None, cols=GH_GOLD):
    """Parete di assi verticali da a a b (piante) che sale fino al tetto (o a top), col taglio in testa che segue la falda. gaps = (s0, s1, z0, z1) lungo la parete.
    Il sorteggio dipende dal seme: i tre modelli hanno le stesse assi. Attorno ai vani le assi si tagliano a misura."""
    R = random.Random(seed); a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b-a).length; n = round(L/w); rz = math.degrees(math.atan2(b.y-a.y, b.x-a.x)); zt = lambda s: top or (lambda p: _gh_z(p.x, p.y)-.09)(a.lerp(b, s/L))
    S_ = [0.]+[L*(i+R.uniform(-.17, .17))/n for i in range(1, n)]+[L]
    with put(mb, a.x, a.y, 0, rz):
        for s0, s1 in zip(S_, S_[1:]):
            col, y, off, r = R.choice(cols), -R.uniform(0, .022), R.uniform(0, 2.2), R.choice(W_PAINT); E = sorted({s0, s1, *[q for g in gaps for q in g[:2] if s0+.02 < q < s1-.02]})
            for c0, c1 in zip(E, E[1:]):
                Z = [zb]+[q for g in sorted(gaps, key=lambda g: g[2]) if g[0]-.02 < (c0+c1)/2 < g[1]+.02 for q in g[2:]]+[None]
                for z0, z1 in zip(Z[::2], Z[1::2]):
                    if (z1 or zt((c0+c1)/2))-z0 > .06: _gh_strip(mb, r, c0, c1, z0, z1 or zt(c0), z1 or zt(c1), y, col, off)
    d = (b-a).normalized(); q = Vector((-d.y, d.x, 0))*.36; m = 14                                # fondo scuro dietro le assi: chiude le fessure
    lo, hi = [a.lerp(b, .004+.992*i/m)+q for i in range(m+1)], []
    for i, p in enumerate(lo): hi.append(Vector((p.x, p.y, top or _gh_z(p.x, p.y)-.13)))
    mb.add([p+Vector((0, 0, zb)) for p in lo]+hi, [(i, i+1, m+2+i, m+1+i) for i in range(m)], [uv(PLASTER, .3, .4)]*(2*m+2), [(.16, .10, .07)]*(2*m+2), smooth=False)


def _gh_laps(mb, seed, y, z0, gap, cols=GH_LAP):
    """Timpano dietro: assi orizzontali accavallate (ogni corso copre quello sotto), con i giunti sfalsati."""
    R = random.Random(seed); g, za, zb = gap; Z = [lerp(z0, za, i/3) for i in range(3)]+[lerp(za, zb, i/3) for i in range(4)]
    while Z[-1] < 14.6: Z.append(Z[-1]+R.uniform(.34, .42))
    with put(mb, 0, y, 0, 180):
        for k, (a, b) in enumerate(zip(Z, Z[1:])):
            wa, wb = _gh_half(a+.09, y), _gh_half(b+.09, y); hole = za-.01 < (a+b)/2 < zb+.01; J = [c for c in ((-2.1, 0, 2.1) if k % 2 else (-3.0, -1.1, 1.1, 3.0)) if abs(c) < wb-.2 and not (hole and abs(c) < g+.2)]
            E = [None]+sorted(J+([-g, g] if hole else []))+[1e9]
            for c0, c1 in zip(E, E[1:]):
                if hole and c0 == -g: continue
                x0, t0 = (-wa, -wb) if c0 is None else (c0, c0); x1, t1 = (wa, wb) if c1 == 1e9 else (c1, c1); r = R.choice(W_PAINT); u = R.uniform(0, .5); d = R.uniform(.045, .065)
                with tint(mb, R.choice(cols)): mb.add([(x0, 0, a-.02), (x1, 0, a-.02), (x1, -d, a-.02), (x0, -d, a-.02), (t1, -.006, b), (t0, -.006, b)], [(1, 0, 3, 2), (3, 2, 4, 5)], [uv(r, tri_wave(u+(x-x0)/2.2), v) for x, v in ((x0, .1), (x1, .1), (x1, .06), (x0, .06), (t1, .94), (t0, .94))], [.3, .3, 1., 1., .78, .78], smooth=False)
    m = 14; q = [lerp(-1, 1, i/m)*(_gh_half(z0+.13, y)-.02) for i in range(m+1)]                     # fondo scuro
    mb.add([(x, y-.36, z0) for x in q]+[(x, y-.36, max(z0+.01, _gh_z(x, y)-.13)) for x in q], [(i+1, i, m+1+i, m+2+i) for i in range(m)], [uv(PLASTER, .3, .4)]*(2*m+2), [(.16, .10, .07)]*(2*m+2), smooth=False)


def _gh_log(mb, R, a, b, r0, r1=None, wob=.10, seg=None, ends=(1, 1)):
    """Tronco del kit, piu' magro nei modelli lontani: meno tratti e teste di una faccia sola. Il sorteggio resta lo stesso."""
    if C.lod == 2: r0 *= 1.22; r1 = r1 and r1*1.22                                              # sezione a tre lati: un poco piu' grossa, per lo stesso ingombro d'occhio
    if C.lod: seg = 1 if C.lod == 2 or (Vector(b)-Vector(a)).length < 1.8 else min(seg or 9, 2)
    k, k_ = len(mb.v), len(mb.f); log(mb, R, a, b, r0, r1, wob, seg, ends)
    if C.lod < 2: return
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); c = (a+b)/2; o = max((Vector((math.copysign(1, c.x), 0, 0)), Vector((0, math.copysign(1, c.y), 0)), Vector((0, 0, -1))), key=lambda o: (abs(o.dot(d)) < .5)*(1+abs(c.x)/GH_X2 if o.x else 1+abs(c.y)/GH_Y2 if o.y else .5)); X = -(o-d*o.dot(d)).normalized(); Y = X.cross(d)
    for q, (p, r_) in enumerate(((a, r0), (b, r1 or r0*.93))):                                     # la faccia piana guarda in fuori: la trave si vede larga quanto da vicino
        for i in range(4): w = 2*math.pi*(i % 3)/3; mb.v[k+q*4+i] = mb.M @ (p+(X*math.cos(w)+Y*math.sin(w))*r_)
    if any(o[j] and abs(abs(c[j])-w) < .13 and abs(a[j]-b[j]) < .1 for j, w in ((0, GH_X2), (1, GH_Y2))):   # trave dentro la parete: da lontano se ne vede solo la faccia in fuori
        for L_ in (mb.f, mb.uv, mb.m, mb.sm): L_[k_:] = L_[k_+1:k_+2]
        return
    for q in range(ends[0]+ends[1]):
        k = len(mb.f)-3*(ends[0]+ends[1])+q                                                       # tre spicchi -> un triangolo
        f, g = mb.f[k], mb.f[k+1]; u, w = mb.uv[k], mb.uv[k+1]; x, y = [i for i in g if i not in f][0], None
        mb.f[k] = [x if i == max(f) else i for i in f]; mb.uv[k] = [w[list(g).index(x)] if i == max(f) else z for i, z in zip(f, u)]
        for L_ in (mb.f, mb.uv, mb.m, mb.sm): del L_[k+1:k+3]


def _gh_bar(mb, R, c, size, long=0):
    """Listello: smussato da vicino, scatola semplice da lontano."""
    if C.lod == 0: plank(mb, R, c, size, long=long, bev=.014); return
    k = 2-long; c = Vector(c); r = R.choice(W_PAINT); vs, us = [], []                             # davanti e i due fianchi lunghi: il resto non si vede
    for e in (-1, 1):
        for i, (o, y) in enumerate(((-1, 1), (-1, -1), (1, -1), (1, 1))): p = [0, y*size[1]/2, 0]; p[long] = e*size[long]/2; p[k] = o*size[k]/2; vs.append(c+Vector(p)); us.append(uv(r, .3*(e+1), .15+.2*i))
    F = [(i, i+1, i+5, i+4) for i in range(3)]; mb.add(vs, F if long == 2 else [f[::-1] for f in F], us, [.9]*8, smooth=False)


def _gh_win(mb, seed, w, h, nx, nz, door=False):
    """Finestra accesa sul piano y = 0, davanzale a z = 0: vetri uno per uno, listelli, telaio grosso rosso, davanzale e architrave. Uguale nei tre modelli."""
    R = random.Random(seed); o = getattr(mb, 't', None); mb.t = None; X, H = w/2, h
    for i in range(nx):
        for j in range(nz):
            q = [(lerp(-X, X, (i+a)/nx), lerp(0, H, (j+b)/nz)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; e = R.uniform(.86, 1.10); cs, us = [], []
            for x, z in q: g = math.exp(-((x/w)**2*2.6+(z/H-.42)**2*2.2)); cs.append(tuple(min(1.25, e*lerp(a, b, g)) for a, b in zip((.72, .27, .05), (1.18, .70, .22)))); us.append(uv(LITC, min(1, max(0, g*1.05+(e-.97)*1.2)), .5))
            mb.add([(x, .05, z) for x, z in q], [(0, 1, 2, 3)], us, cs, smooth=False)
    mb.t = o; r = W_PAINT[0]
    with tint(mb, '#7A4630'):
        for i in range(1, nx): t = .05 if (i*2 == nx and door) else .022; x = lerp(-X, X, i/nx); mb.add([(x-t, .05, 0), (x-t, .012, 0), (x+t, .012, 0), (x+t, .05, 0), (x-t, .05, H), (x-t, .012, H), (x+t, .012, H), (x+t, .05, H)], [(1, 2, 6, 5)]+([(0, 1, 5, 4), (2, 3, 7, 6)] if C.lod == 0 else []), [uv(r, q, v) for q in (0, .6) for v in (.1, .2, .3, .4)], [.6, 1, 1, .6]*2, smooth=False)
        for j in range(1, nz): t = .020; z = lerp(0, H, j/nz); mb.add([(-X, .05, z-t), (X, .05, z-t), (X, .016, z-t), (-X, .016, z-t), (X, .016, z+t), (-X, .016, z+t), (X, .05, z+t), (-X, .05, z+t)], [(3, 2, 4, 5)]+([(0, 1, 2, 3)[::-1], (5, 4, 6, 7)] if C.lod == 0 else []), [uv(r, u, v) for u, v in ((0, .1), (.5, .1), (.5, .2), (0, .2), (.5, .3), (0, .3), (.5, .4), (0, .4))], [.6, .6, 1, 1, 1, 1, .8, .8], smooth=False)
    with tint(mb, GH_DARK):
        for sg in (-1, 1): _gh_bar(mb, R, (sg*(X+.045), -.035, H/2), (.13, .20, H+.02), 2)
        _gh_bar(mb, R, (0, -.055, H+.065), (w+.40, .24, .15))
        if not door: _gh_bar(mb, R, (0, -.085, -.055), (w+.36, .30, .11))


def _gh_stones(mb, seed, w, z0, z1, d=.17, cols=GH_GREY):
    """Muro di pietre grigie tonde da x = 0 a w (faccia verso -Y): stesse pietre nei tre modelli, a cuscino da vicino e piu' semplici da lontano."""
    R = random.Random(seed); quad(mb, [(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)], PLASTER, (.36, .29, .24)); z = z0
    while z < z1-.05:
        h = R.uniform(.42, .62); h = z1-z if z1-z-h < .24 else h; x = -.04
        while x < w-.01:
            q = R.uniform(.50, 1.12); q = w+.04-x if w+.04-x-q < .34 else q; a, b = q/2-.012, h/2-.012; c = min(a, b)*R.uniform(.26, .46); cx, cz = x+q/2, z+h/2+R.uniform(-.02, .02); r = R.choice([S_PAINT[k] for k in (0, 2, 3, 4, 6, 7)]); dd = d*R.uniform(.72, 1.0); e = R.uniform(.84, 1.); ju, jv = R.uniform(0, .3), R.uniform(0, .3)
            P = [(a-c, -b), (a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b)]; P = [(px*R.uniform(.93, 1.02), pz*R.uniform(.93, 1.02)) for px, pz in P]; lean_ = R.uniform(-.16, .16), R.uniform(-.12, .12); vs, us, cs = [], [], []
            def ring(Q, k, y, g):                                                                 # anello del concio; la faccia pende un poco, mai due uguali
                for px, pz in Q: vs.append((cx+px*k, -dd*y*(1+lean_[0]*px*k/a+lean_[1]*pz*k/b), cz+pz*k)); us.append(uv(r, ju+.35+.35*px*k/.5, jv+.35+.35*pz*k/.5)); cs.append(e*g*(1+.16*pz/b))
            if C.lod == 0: P = [q for i in range(8) for q in ([P[i], tuple((P[i][j]+P[i+1][j])/2+math.copysign(c*.17, P[i][j]) for j in (0, 1))] if i % 2 == 0 else [P[i]])]   # da vicino gli angoli sono tondi
            m = len(P)
            if C.lod == 0: ring(P, 1., 0, .42); ring(P, .955, .66, .80); ring(P, .80, .97, 1.); vs.append((cx, -dd*1.04, cz)); us.append(uv(r, ju+.35, jv+.35)); cs.append(e*1.02); F = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(2) for i in range(m)]+[(2*m+i, 2*m+(i+1) % m, 3*m) for i in range(m)]
            elif C.lod == 1: ring(P, .985, .25, .60); ring([(px*.98, pz*.98) for px, pz in ((a, -b), (a, b), (-a, b), (-a, -b))], .78, .97, 1.); F = [(1, 2, 9, 8), (0, 1, 8), (3, 4, 10, 9), (2, 3, 9), (5, 6, 11, 10), (4, 5, 10), (7, 0, 8, 11), (6, 7, 11), (8, 9, 10, 11)]
            else: ring([(a, -b), (a, b), (-a, b), (-a, -b)], .94, .8, .90); F = [(0, 1, 2, 3)]
            with tint(mb, R.choice(cols)): mb.add(vs, F, us, cs)
            x += q
        z += h


def _gh_moss(mb, R, f, L):
    """Muschio a cuscini, con le tinte delle altre case: fitto in gronda (dove scende oltre il bordo) e lungo il colmo, rado sulla falda. Stessi cuscini nei tre modelli."""
    def at(x, y):
        u = min(.985, max(.015, x/L)); v = max(0, min(1, y/GH_LEN)); N = swoop_n(f, u, v)
        if y >= 0: return f(u, v)+N*(.10 if y > .3 else .13), N
        out = (f(u, 0)-f(u, .03)).normalized(); q = -y; return f(u, 0)+N*.13+out*min(q, .24)-Vector((0, 0, 1))*max(0, min(q, .52)-.24), N if q < .12 else (N+out*2).normalized()
    x = R.uniform(.35, .6)
    while x < L-.3: a = R.uniform(.34, .95); roof_moss(mb, R, at, x, R.uniform(-.02, .24), a, R.uniform(.26, .66), R.uniform(.055, .085)); x += a*R.uniform(1.0, 2.0)
    x = R.uniform(.5, .8)
    while x < L-.4: a = R.uniform(.32, .95); roof_moss(mb, R, at, x, GH_LEN-R.uniform(.25, .75), a, R.uniform(.24, .75), R.uniform(.05, .08)); x += a*R.uniform(1.0, 2.2)
    for i in range(9): roof_moss(mb, R, at, L*(i+R.uniform(.2, .8))/9, GH_LEN*R.uniform(.14, .86), R.uniform(.16, .34), R.uniform(.35, .85), .07)


def _gh_roof(mb, R, sg):
    """Una falda: assi larghe verde-brune a corsi accavallati (tinte ROOF_CD delle altre case), tavolato sotto, arcarecci e puntoni a vista, tavola di bordo rossa che finisce in un ricciolo."""
    f = _gh_falda(sg); L = GH_YB-GH_YF+.4; n, K = 19, 6; up = Vector((0, 0, 1)); W_ = random.Random(77+sg)
    fl = (f(.6, .4)-f(.4, .4)).cross(f(.5, .5)-f(.5, .3)).z < 0
    for g, o in ((fl, -.05), (not fl, -.11))[C.lod == 2:]: sheet(mb, lambda u, v, o=o: _gh_off(f, u, v, o), 4, L3(12, 8, 6), W_NAT[1], .38 if o > -.1 else .62, lambda u, v: (tri_wave(v*5), .06+.88*tri_wave(u*4)), flip=g)
    V = [0]+[(k+.72)/(K-.28) for k in range(K)]; S_ = L3((0, .45, .86, 1.), (0, .5, 1.), (0, 1.)); o_ = getattr(mb, 't', None)
    for k in range(K):
        for i in range(n):                                                                        # un'asse: testa spessa in ombra, spigoli smussati, coda infilata sotto il corso di sopra
            r = W_.choice(W_PAINT); mb.t = hx(W_.choice(ROOF_CD)); uc = (i+.5+W_.uniform(-.05, .05))/n; du = .5/n*W_.uniform(.90, .99)*L3(1, 1, 1.26); sl = W_.uniform(.04, .24) if k == 0 else W_.uniform(-.20, .26); h0 = (.12 if k else .08)+W_.uniform(0, .045); e = W_.uniform(.84, 1.08); u0, w0 = W_.uniform(0, .4), W_.uniform(0, .45); sk = [W_.uniform(-.02, .02) for _ in (0, 1)]; gr = W_.uniform(0, 1) < .3; t = .095
            J = len(S_) if k < 3 or C.lod == 0 else 2; Lr = (V[k+1]-V[k])*GH_LEN; v0 = V[k]-(sl/GH_LEN if k else 0); v1 = min(1, V[k+1]+.03); vs, us, cs = [], [], []
            for j, s_ in enumerate(S_ if J == len(S_) else (0, 1.)):
                v = lerp(v0, v1, s_); a, b = f(max(0, uc-du), v), f(min(1, uc+du), v); N = swoop_n(f, uc, v); d = (f(uc, 0)-f(uc, .03)).normalized()*(sl if k == j == 0 else 0); h = lerp(h0, .022, s_); a, b = a+d+N*(h+sk[0]*(1-s_)), b+d+N*(h+sk[1]*(1-s_)); q = (b-a)*.10; c = {0: 1.10, .45: 1., .5: .98, .86: .88, 1.: .40}[s_] if J > 2 else (1.08, .74)[j]; g = (lerp(1, .86, s_), 1.04, lerp(1, .74, s_)) if gr else (1, 1, 1)
                P_, D, T = ([a-N*t, a-N*.014, a+q, b-q, b-N*.014, b-N*t], (.34, .62, 1., 1., .62, .34), (0, .05, .1, .9, .95, 1)) if C.lod == 0 else ([a, b], (.95, 1.), (.05, .95))
                vs += P_; cs += [tuple(e*c*x*z for z in g) for x in D]; us += [uv(r, u0+s_*Lr/2.4, w0+.5*x) for x in T]
            m = len(vs)//J; F = [(j*m+x, j*m+x+1, (j+1)*m+x+1, (j+1)*m+x) for j in range(J-1) for x in range(m-1)]+([(m-1, 0, m, 2*m-1)] if k == 0 and C.lod == 0 else [])
            p = F[(m-1)//2]; pos = (vs[p[1]]-vs[p[0]]).cross(vs[p[2]]-vs[p[0]]).dot(swoop_n(f, uc, max(.02, v0))) > 0; mb.add(vs, F if pos else [x[::-1] for x in F], us, cs, smooth=False)
            N = swoop_n(f, uc, v0); B = vs[:m] if m > 2 else [vs[0]-N*t, vs[0], vs[1], vs[1]-N*t]; m = len(B); mb.add(B, [tuple(range(m))[::-1] if pos else tuple(range(m))], [uv(r, u0+.05*(x in (0, m-1)), w0+.5*x/(m-1)) for x in range(m)], [e*(.80 if 0 < x < m-1 else .46) for x in range(m)], smooth=False)
    mb.t = o_; _gh_moss(mb, random.Random(140+sg), f, L)
    k = 14                                                                                        # assito chiaro sotto lo sporto davanti: un listone per corso, visto solo da sotto
    for i in range(k):
        c = []
        for v in (.015+.96*(i+.04)/k, .015+.96*(i+.96)/k): a = _gh_off(f, 0, v, -.125); p = f(0, v); c += [a, a+Vector((0, -GH_Y2+.05-a.y, _gh_z(p.x, -GH_Y2)-p.z))]
        Q = [c[0], c[1], c[3], c[2]]; N = (Q[1]-Q[0]).cross(Q[2]-Q[0]); Q = Q if N.x*sg < 0 else Q[::-1]
        with tint(mb, W_.choice(('#B48250', '#A47244', '#C08E5A'))): mb.add(Q, [(0, 1, 2, 3)], [uv(W_PAINT[i % len(W_PAINT)], x, y) for x, y in ((.1, .1), (.6, .1), (.6, .9), (.1, .9))], [W_.uniform(.8, 1.)]*4, smooth=False)
    with tint(mb, GH_BEAM):
        for i in range(8): u = (i+.7)/8.4; _gh_log(mb, R, f(u, .015)-up*.20, f(u, .165)-up*.25, .072, wob=.12, seg=1)                             # puntoni sotto la gronda
        for v in (.07, .36, .62, .84):                                                            # arcarecci: escono dal timpano e reggono le tavole di bordo
            g, h = f(0, v), f(1, v); p, q = _gh_off(f, 0, v, -.21), _gh_off(f, 1, v, -.21); y = Vector((0, 1, 0)); w = .10 if v > .1 else .12
            _gh_log(mb, R, p+y*.02, Vector((p.x, -GH_Y2+.2, p.z+_gh_z(g.x, -GH_Y2)-g.z)), w, w*.95, wob=.12, seg=2, ends=(0, 0)); _gh_log(mb, R, Vector((q.x, GH_Y2-.2, q.z+_gh_z(h.x, GH_Y2)-h.z)), q-y*.02, w, w*.95, wob=.12, seg=2, ends=(0, 0))
        _gh_log(mb, R, f(.01, 0)-up*.16, f(.5, 0)-up*.16, .10, wob=.10, ends=(0, 0)); _gh_log(mb, R, f(.5, 0)-up*.16, f(.99, 0)-up*.16, .10, wob=.10, ends=(0, 0))   # trave di gronda
    for u, dy in ((0, -.10), (1, .10)):                                                           # tavole di bordo grosse: scendono dal colmo e si avvolgono in un ricciolo scolpito
        J = L3(15, 10, 6); E = [f(u, .995*(i/J)**1.15)+Vector((0, dy, -.05)) for i in range(J+1)]; e = E[0]; H = L3(13, 10, 7); Q = []
        for i in range(H): q = i/H; w = math.radians(lerp(232, -84, q)); r_ = lerp(.17, .50, q**.8); Q.append(e+Vector((sg*(.40+r_*math.cos(w)), 0, .46+r_*math.sin(w))))
        _gh_sweep(mb, R, Q+E, [lerp(.10, .29, (i/H)**.7) for i in range(H)]+[lerp(.30, .23, i/J) for i in range(J+1)], [lerp(.13, .16, i/H) for i in range(H)]+[.16]*(J+1), (0, 1, 0))
        S = Vector((0, sg, 0)); Q2 = [p+Vector((0, math.copysign(.12, dy), 0)) for p in E]; _gh_sweep(mb, R, [p+(E[min(J, i+1)]-E[max(0, i-1)]).normalized().cross(S)*-.17 for i, p in enumerate(Q2)], [.065]*(J+1), [.09]*(J+1), (0, 1, 0), '#D07A48')   # listello chiaro sul bordo alto


def _gh_ridge(mb, R):
    """Trave di colmo insellata: davanti prosegue in un grande corno che si alza e si arriccia in avanti, dietro in uno piu' piccolo; muschio a cavallo."""
    n = L3(12, 8, 6); y0, y1 = GH_YF-GH_RAKE, GH_YB+.15; A = [Vector((0, lerp(y0, y1, i/n), _gh_z(0, lerp(y0, y1, i/n))+.10)) for i in range(n+1)]; k = L3(4, 3, 1)
    F = _gh_curve([A[0]+Vector((0, a, b)) for a, b in ((-1.22, 1.30), (-1.42, 1.32), (-1.50, 1.52), (-1.32, 1.70), (-1.06, 1.52), (-.92, 1.10), (-.70, .66), (-.38, .27))]+[A[0]], k)[:-1]; B = _gh_curve([A[-1]]+[A[-1]+Vector((0, a, b)) for a, b in ((.34, .14), (.54, .44), (.52, .78), (.34, .84), (.28, .66))], k)[1:]
    q, r = len(F), len(B); W = [lerp(.085, .37, (i/q)**.9) for i in range(q)]+[.36-.12*min(1, i/3) for i in range(n+1)]+[lerp(.22, .075, (i+1)/r) for i in range(r)]
    _gh_sweep(mb, R, F+A+B, W, [lerp(.13, .26, (i/q)**.7) for i in range(q)]+[.25]+[.21]*n+[lerp(.19, .10, (i+1)/r) for i in range(r)], (1, 0, 0))
    for t in (.02, .30): p = A[0].lerp(A[0]+(A[-1]-A[0])/12, t); _gh_sweep(mb, R, [p+Vector((0, -.06, .01)), p+Vector((0, .06, -.01))], [.355]*2, [.275]*2, (1, 0, 0), '#6E4A34')   # fasciature dove il corno esce dal colmo
    W_ = random.Random(9)
    for t in (.24, .41, .55, .74, .88): roof_moss(mb, W_, lambda x, y: (Vector((max(-.17, min(.17, y)), x, _gh_z(0, x)+.335-max(0, abs(y)-.16))), Vector((max(-.5, min(.5, y*2)), 0, 1)).normalized()), lerp(y0, y1, t)+W_.uniform(-.1, .1), 0, W_.uniform(.30, .60), .24, .08)


def _gh_rail(mb, R, a, b, h=.95, k=6, first=0):
    """Parapetto robusto, leggibile da lontano: ritti grossi che passano il corrimano, corrente a meta' e uno basso. first = 1 se il primo ritto c'e' gia'."""
    a, b = Vector(a), Vector(b); U = Vector((0, 0, h)); g = L3(1., 1.03, 1.)
    with tint(mb, GH_RAIL): _gh_log(mb, R, a+U, b+U, .080*g, wob=.1, seg=max(2, k//2)); _gh_log(mb, R, a+U*.56, b+U*.56, .045*g, wob=.1, seg=2, ends=(0, 0)); _gh_log(mb, R, a+U*.18, b+U*.18, .045*g, wob=.1, seg=2, ends=(0, 0))
    with tint(mb, GH_BEAM): [_gh_log(mb, R, p-Vector((0, 0, .05)), p+U*1.13, .078*g, wob=.1, seg=1) for i in range(first, k+1) for p in (a+(b-a)*i/k,)]


def _gh_bracket(mb, R, a, b, r=.12):
    """Mensolone: saettone grosso con la testa a cuscino sotto la trave che regge."""
    _gh_log(mb, R, a, b, r, r*.92, wob=.13, seg=2, ends=(C.lod < 2, C.lod < 2))


def _gh_base(mb, R):
    """Base di pietre grigie tonde, cantonali, porta turchese ad arco, finestrelle accese."""
    X, Y, S = GH_X, GH_Y, GH_S+.12
    for i, (x, y, rz, w, z0) in enumerate(((-X, -Y, 0, 2*X, -.35), (X, -Y, 90, 2*Y, -.35), (X, Y, 180, 2*X, -.35), (-X, Y, -90, 2*Y, -1.45))):
        g = .74
        with put(mb, x, y, 0, rz):
            if i: _gh_stones(mb, 30+i, w, z0, S); continue
            _gh_stones(mb, 30, w/2-g, z0, S)                                                      # fronte: due spalle e la fascia sopra l'arco, cosi' le pietre arrivano fino alla porta
            with put(mb, w/2+g, 0, 0): _gh_stones(mb, 35, w/2-g, z0, S)
            with put(mb, w/2-g, 0, 0): _gh_stones(mb, 36, 2*g, 2.34, S); quad(mb, [(0, 0, 1.2), (2*g, 0, 1.2), (2*g, 0, 2.36), (0, 0, 2.36)], PLASTER, (.36, .29, .24)); W_ = random.Random(4); [chunk(mb, W_, (g+q*.63, -.03, 2.20), (.24, .20, .26), False, False) for q in (-1, 1)]
    for sx in (-1, 1):                                                                            # cantonali alternati
        for sy in (-1, 1):
            W_ = random.Random(50+sx+3*sy); n = 5; k = len(mb.f)
            for i in range(n):
                with tint(mb, W_.choice(('#B8AA98', '#A09488', '#AC9E8E'))): chunk(mb, W_, (sx*(X-.04), sy*(Y-.04), (i+.45)*S/n), (.66 if i % 2 else .46, .46 if i % 2 else .66, S/n*.98), False, C.lod == 0)
            mb.sm[k:] = [True]*(len(mb.f)-k)                                                      # tondi come le altre pietre
    for sy in (-1, 1):                                                                            # testate del muro sotto il ballatoio, dove la roccia puo' mancare
        for i in range(3):
            with tint(mb, ('#A9A198', '#B4ABA0', '#9C968F')[i]): chunk(mb, R, (-X+.22, sy*(Y-.20), -.22-.44*i), (.72, .70, .46), False, False)
    with put(mb, 0, -Y-.12, .02): door(mb, R, 1.05, 2.05, arch=True, col=TEAL)
    for sg in (-1, 1):
        with put(mb, sg*(X+.17), -.55, 1.25, 90*sg): _gh_win(mb, 60+sg, .72, .86, 2, 2)


def _gh_first(mb, R):
    """Primo piano di assi sporgente sulla base, con travi a vista, finestre accese e il balcone grande."""
    X, Y, S, X2, Y2, Z2, ZT = GH_X, GH_Y, GH_S, GH_X2, GH_Y2, GH_Z2, GH_ZT; yf, yb = -Y2, -Y2-1.3; v0 = len(mb.v)
    with tint(mb, '#6E4A34'): plank(mb, R, (0, 0, S+.16), (2*X2+.04, 2*Y2+.04, .11))
    with tint(mb, GH_BEAM):
        for i in range(7): y = lerp(-Y+.1, Y-.1, i/6); [_gh_log(mb, R, (sg*(X-.3), y, S+.01), (sg*(X2+.30), y, S+.01), .12, wob=.12, seg=1) for sg in (-1, 1)]   # teste delle travi del solaio
        for sg in (-1, 1): _gh_log(mb, R, (sg*(X2+.03), -Y2-.22, S+.20), (sg*(X2+.03), Y2+.22, S+.20), .14, wob=.10); [_gh_bracket(mb, R, (sg*(X+.10), y, S-.85), (sg*(X2+.16), y, S-.06), .085) for y in (-Y+.45, 1.0, Y-.45)]
        _gh_log(mb, R, (-X2-.2, Y2+.03, S+.20), (X2+.2, Y2+.03, S+.20), .14, wob=.10); _gh_log(mb, R, (-X2-.2, yf-.03, S+.18), (X2+.2, yf-.03, S+.18), .14, wob=.10)
        for x in (-3.2, -1.25, 1.25, 3.2): _gh_log(mb, R, (x, -Y+.1, S+.05), (x, yb-.12, S+.05), .125, wob=.12, seg=2); _gh_bracket(mb, R, (x, -Y-.08, S-1.45), (x, yb+.32, S-.02), .125)   # travi e mensoloni del balcone
        _gh_log(mb, R, (-X2-.15, yb+.10, S+.10), (X2+.15, yb+.10, S+.10), .11, wob=.10)
    deck(mb, R, -X2-.12, X2+.12, yb, yf-.02, Z2-.035, 'x')
    G = [(-.58, .58, Z2, Z2+2.12), (-2.66, -1.38, Z2+.62, Z2+2.02), (1.38, 2.66, Z2+.62, Z2+2.02), (-.62, .62, ZT+.22, ZT+2.28), (-.42, .42, 9.72, 10.72)]
    _gh_boards(mb, 41, (-X2, yf), (X2, yf), S+.12, [(a+X2, b+X2, c, d) for a, b, c, d in G]); _gh_boards(mb, 42, (X2, Y2), (-X2, Y2), S+.12, [(X2-.6, X2+.6, Z2+.75, Z2+1.95)], top=ZT+.04); _gh_laps(mb, 45, Y2, ZT, (.42, ZT+1.0, ZT+2.0))
    for sg in (-1, 1): _gh_boards(mb, 43+sg, (sg*X2, -sg*Y2), (sg*X2, sg*Y2), S+.12, [(Y2+s-.62, Y2+s+.62, Z2+.75, Z2+1.95) for s in (-1.65, 1.65)])
    with put(mb, 0, yf-.05, Z2): door(mb, R, 1.0, 2.0, arch=False, col='#A56A44', stones=False, step=False)
    with tint(mb, GH_DARK):                                                                       # ossatura a vista
        for sx in (-1, 1):
            for sy in (-1, 1): _gh_log(mb, R, (sx*(X2+.02), sy*(Y2+.02), S+.1), (sx*(X2+.02), sy*(Y2+.02), _gh_z(X2, sy*Y2)-.10), .15, .14, wob=.12)
            _gh_log(mb, R, (sx*(X2+.05), 0, Z2-.1), (sx*(X2+.05), 0, _gh_z(X2, 0)-.10), .10, wob=.12); _gh_log(mb, R, (sx*(X2+.05), -Y2, Z2+2.24), (sx*(X2+.05), Y2, Z2+2.24), .09, wob=.10)
            _gh_log(mb, R, (sx*.78, yf-.05, Z2-.1), (sx*.78, yf-.05, ZT), .10, wob=.12); _gh_log(mb, R, (sx*3.35, yf-.05, Z2+.10), (sx*2.80, yf-.05, Z2+.62), .06, wob=.12, seg=1)
            _gh_log(mb, R, (sx*(X2+.05), -Y2, Z2+.62), (sx*(X2+.05), Y2, Z2+.62), .08, wob=.10)          # corrente sotto i davanzali e saette d'angolo sui fianchi
            for s in (-1, 1): _gh_log(mb, R, (sx*(X2+.06), s*(Y2-.95), S+.26), (sx*(X2+.06), s*(Y2-.10), Z2+.60), .065, wob=.12, seg=1)
            _gh_log(mb, R, (sx*1.05, Y2+.05, S+.2), (sx*1.05, Y2+.05, ZT), .11, wob=.12); _gh_log(mb, R, (sx*2.25, Y2+.06, S+.3), (sx*(X2-.10), Y2+.06, Z2+1.55), .09, wob=.12, seg=2)   # retro: ritti ai lati della finestra e saette contro i ritti d'angolo
            _gh_log(mb, R, (sx*1.10, Y2+.05, Z2+.62), (sx*2.66, Y2+.05, Z2+.62), .075, wob=.10, seg=1, ends=(0, 0)); _gh_log(mb, R, (sx*1.10, Y2+.05, Z2+2.12), (sx*(X2-.1), Y2+.05, Z2+2.12), .075, wob=.10, seg=1, ends=(0, 0))
        _gh_log(mb, R, (-X2+.1, yf-.05, Z2+2.26), (X2-.1, yf-.05, Z2+2.26), .085, wob=.10)
        for s in (-1, 1): _gh_log(mb, R, (-X2-.35, s*(Y2+.05), ZT+.04), (X2+.35, s*(Y2+.05), ZT+.04), .15, wob=.10)   # catena del timpano: la testa esce ai lati
    zr = Z2; _gh_rail(mb, R, (-X2+.02, yb+.10, zr), (X2-.02, yb+.10, zr), .95, 7); [_gh_rail(mb, R, (sg*(X2-.02), yb+.10, zr), (sg*(X2-.02), yf-.12, zr), .95, 1, 1) for sg in (-1, 1)]
    with tint(mb, GH_BEAM):
        for sg in (-1, 1):                                                                        # saettoni che portano lo sporto di gronda
            for y in (-Y2-.02, -1.0*0, Y2+.02): x = 4.72; _gh_bracket(mb, R, (sg*(X2+.10), y, Z2+1.35), (sg*x, y, _gh_z(x, y)-.24), .11)
        for x in (-2.7, -.9, .9, 2.7): _gh_log(mb, R, (x, Y-.2, S+.02), (x, Y2+.34, S+.02), .12, wob=.12, seg=1); _gh_bracket(mb, R, (x, Y+.08, S-.80), (x, Y2+.18, S-.08), .085)   # retro: teste del solaio e mensole, come davanti
    lamplight(mb, v0, [(x, yf-.35, Z2+1.3) for x in (-2.02, 2.02)]+[(0, yf-.45, 6.0), (0, yf-.35, ZT+1.3), (0, yf-.3, 10.1)]+[(sg*(X2+.4), s, Z2+1.3) for sg in (-1, 1) for s in (-1.65, 1.65)]+[(0, Y2+.4, Z2+1.3), (0, Y2+.4, ZT+1.4)], 1.35, .36)
    for x in (-2.02, 2.02):
        with put(mb, x, yf-.03, Z2+.72): _gh_win(mb, 71, 1.14, 1.20, 4, 3)
    for sg in (-1, 1):
        for s in (-1.65, 1.65):
            with put(mb, sg*(X2+.03), s, Z2+.84, 90*sg): _gh_win(mb, 73+sg, 1.06, 1.02, 4, 3)
    with put(mb, 0, Y2+.03, 0, 180):
        with put(mb, 0, 0, Z2+.84): _gh_win(mb, 76, 1.02, 1.02, 4, 3)
        with put(mb, 0, -.03, ZT+1.08): _gh_win(mb, 77, .68, .80, 2, 2)


def _gh_gable(mb, R):
    """Secondo piano dentro il timpano: porta-finestra accesa, balconcino, finestrella in alto, ossatura che segue la curva del tetto."""
    yf, ZT = -GH_Y2, GH_ZT; zb, yb = ZT+.20, yf-.98
    with put(mb, 0, yf-.03, zb+.06): _gh_win(mb, 81, 1.10, 1.94, 4, 4, True)
    with put(mb, 0, yf-.03, 9.80): _gh_win(mb, 82, .68, .82, 2, 2)
    with tint(mb, GH_DARK):
        for sx in (-1, 1): _gh_log(mb, R, (sx*.80, yf-.06, ZT), (sx*.80, yf-.06, 9.15), .095, wob=.12); _gh_log(mb, R, (sx*.62, yf-.06, 9.2), (sx*.56, yf-.06, 10.95), .075, wob=.12)
        w = _gh_half(9.2, yf)-.12; _gh_log(mb, R, (-w, yf-.08, 9.2), (w, yf-.08, 9.2), .12, wob=.10); w = _gh_half(10.95, yf)-.12; _gh_log(mb, R, (-w, yf-.08, 10.95), (w, yf-.08, 10.95), .095, wob=.10); _gh_log(mb, R, (0, yf-.06, 10.9), (0, yf-.06, _gh_z(0, yf)-.2), .10, wob=.10)
        y = GH_Y2+.07; w = _gh_half(9.2, y)-.12; _gh_log(mb, R, (-w, y, 9.2), (w, y, 9.2), .12, wob=.10); _gh_log(mb, R, (0, y, 9.2), (0, y, _gh_z(0, y)-.2), .11, wob=.10)   # ossatura del timpano dietro: catena alta, monaco, saette
        for sx in (-1, 1): _gh_log(mb, R, (sx*.72, y, ZT), (sx*.72, y, 9.2), .10, wob=.12); _gh_log(mb, R, (sx*.08, y+.02, 9.35), (sx*1.02, y+.02, 10.25), .075, wob=.12, seg=1); _gh_log(mb, R, (sx*2.1, y, ZT+.1), (sx*.80, y, 7.9), .085, wob=.12, seg=2)
    with tint(mb, GH_BEAM): _gh_log(mb, R, (0, GH_Y2-.2, 8.62), (0, GH_Y2+.92, 8.68), .11, wob=.10, seg=2); _gh_log(mb, R, (0, GH_Y2+.06, 9.12), (0, GH_Y2+.62, 8.72), .06, wob=.1, seg=1)   # trave del paranco sopra la finestra del solaio
    with tint(mb, '#5A4636'): _gh_log(mb, R, (0, GH_Y2+.78, 8.62), (0, GH_Y2+.78, 7.62), .022, wob=.05, seg=1, ends=(0, 0)); _gh_bar(mb, R, (0, GH_Y2+.78, 7.56), (.10, .10, .20), 2)
    for s, y in ((-1, yf-.09), (1, GH_Y2+.09)):                                                   # costole curve sul timpano, sotto la falda
        for sg in (-1, 1):
            n = L3(11, 9, 6); P = []
            for i in range(n+1): v = lerp(.17, .965, i/n); w = _gh_w(v); x = GH_XE*(1-w); e = .01; sl = (_gh_z(x-e, y)-_gh_z(x+e, y))/(2*e); k = 1/math.hypot(1, sl); P.append((sg*(x-.42*sl*k), y, _gh_z(x, y)-.42*k)) if x-.42*sl*k > .06 and _gh_z(x, y)-.42*k > ZT+.05 else None
            _gh_sweep(mb, R, P, [.12]*len(P), [.075]*len(P), (0, 1, 0), GH_DARK)
    deck(mb, R, -1.62, 1.62, yb, yf-.02, zb-.035, 'x'); _gh_rail(mb, R, (-1.54, yb+.07, zb), (1.54, yb+.07, zb), .92, 4); [_gh_rail(mb, R, (sg*1.54, yb+.07, zb), (sg*1.54, yf-.10, zb), .92, 1, 1) for sg in (-1, 1)]
    with tint(mb, GH_BEAM):
        for sg in (-1, 1): _gh_log(mb, R, (sg*1.25, yf+.1, zb-.17), (sg*1.25, yb-.06, zb-.17), .10, wob=.12, seg=1); _gh_bracket(mb, R, (sg*1.25, yf-.06, zb-1.0), (sg*1.25, yb+.22, zb-.20), .085)
        _gh_log(mb, R, (-1.7, yb+.10, zb-.12), (1.7, yb+.10, zb-.12), .075, wob=.10)


def _gh_walk(mb, R):
    """Ballatoio sul fianco sinistro alla quota del terreno: travi, saettoni contro la base, parapetto sul lato esterno; le due teste restano aperte."""
    x0, x1, y0, y1 = -GH_X-.14-1.2, -GH_X-.14, -GH_Y, GH_Y; deck(mb, R, x0, x1, y0, y1, -.005, 'y')
    with tint(mb, GH_BEAM):
        for y in (y0+.18, -1.05, 1.05, y1-.18): _gh_log(mb, R, (x0-.10, y, -.15), (x1+.15, y, -.15), .105, wob=.12, seg=1); _gh_bracket(mb, R, (x1-.02, y, -1.30), (x0+.16, y, -.22), .10)
        _gh_log(mb, R, (x0+.06, y0-.1, -.13), (x0+.06, y1+.1, -.13), .09, wob=.10)
    _gh_rail(mb, R, (x0+.07, y0+.03, .03), (x0+.07, y1-.03, .03), .95, 6)


def _gh_life(mb, R):
    """Segni di chi ci abita: ogni cosa sta appoggiata o appesa a una trave."""
    yf, yb = -GH_Y2, -GH_Y2-1.3
    for x in (-1.25, 1.25): porch_lantern(mb, R, x, yb+.35, GH_S-.06, .16, 1.05); porch_lantern(mb, R, x, yb+.62, GH_ZT-.06, .12, 1.0)   # sotto le travi dei due balconi, ai lati delle porte
    for sg in (-1, 1): porch_lantern(mb, R, sg*4.62, -GH_Y2-.02, _gh_z(4.62, -GH_Y2)-.36, .22, 1.1)
    for x in (-1.10, 2.95): herbs(mb, random.Random(12), x, GH_Z2+2.16, y=yf-.17)
    with put(mb, 2.05, -GH_Y-.17, 0): [_gh_log(mb, W_, ((i-(n-1)/2)*.225+W_.uniform(-.015, .015), -.62+W_.uniform(-.06, .06), .11+q*.19), ((i-(n-1)/2)*.225, -.06, .11+q*.19), .11*W_.uniform(.88, 1.05), wob=.2, seg=1, ends=(1, 0)) for W_ in (random.Random(3),) for q, n in enumerate((7, 6, 5, 4)) for i in range(n)]
    for x, r, h in ((-1.95, .33, .86), (-2.68, .28, .70)):
        with put(mb, x, -GH_Y-.55, 0): barrel(mb, R, r, h)
    with put(mb, -2.35, yf-.42, GH_Z2), tint(mb, '#A2673F'): plank(mb, R, (0, 0, .42), (1.3, .34, .07)); [plank(mb, R, (sg*.5, 0, .20), (.08, .30, .40), long=2) for sg in (-1, 1)]   # panca sul balcone
    with put(mb, 2.95, yf-.50, GH_Z2): barrel(mb, R, .25, .58)
    X, Y = GH_X, GH_Y; W_ = random.Random(21)                                                     # muschio al piede: gli stessi cuscini nei tre modelli
    for i in range(16):
        t = (i+W_.uniform(.1, .9))/16*(4*Y+2*X-2.2); g = W_.choice(('#5F7A34', '#6E8A3C', '#4F6A2E', '#8A9A48')); s_ = W_.uniform(.12, .24)
        p = (X+.20, -Y+t) if t < 2*Y else (X-(t-2*Y), Y+.20) if t < 2*Y+2*X else (lambda q: (math.copysign(1.0+abs(q), q), -Y-.20))(lerp(-2.2, 2.2, (t-2*Y-2*X)/(2*Y-2.2))); cushion(mb, W_, Vector((*p, .02)), s_, g)
    for x, y in ((X+.42, 1.7), (X+.35, Y+.3), (-1.4, Y+.45), (-X+.1, -Y-.55)): fern(mb, random.Random(5), x, y, 0, .42, 5)


def forest_great_house(R):
    """La casa alta della tavola: base 6,6 x 6,4 m, colmo a 15,8 m, fronte verso -Y; il ballatoio a sinistra sta alla quota 0."""
    mb = MB()
    for g in (_gh_base, _gh_first, _gh_gable, _gh_walk, lambda m, r: _gh_roof(m, r, -1), lambda m, r: _gh_roof(m, r, 1), _gh_ridge, _gh_life): g(mb, _gh_sub(R))
    X, Y, S, X2, Y2, Z2 = GH_X, GH_Y, GH_S, GH_X2, GH_Y2, GH_Z2; yb, zb, y3 = -Y2-1.3, GH_ZT+.20, -Y2-.98; W = -X-.14
    B = [((-X-.15, -Y-.15, -1.4), (X+.15, Y+.15, S)), ((-X2-.06, -Y2-.06, S), (X2+.06, Y2+.06, 6.5)), ((-X2-.12, yb, S-.05), (X2+.12, -Y2, Z2)), ((-X2, yb+.04, Z2), (X2, yb+.16, Z2+.98)), ((-1.62, y3, zb-.22), (1.62, -Y2, zb)), ((-1.62, y3+.01, zb), (1.62, y3+.13, zb+.95)), ((W-1.2, -Y, -.25), (W, Y, .03)), ((W-1.2, -Y, .03), (W-1.06, Y, 1.0))]
    B += [((sg*(X2-.02)-.06, yb, Z2), (sg*(X2-.02)+.06, -Y2, Z2+.98)) for sg in (-1, 1)]+[((sg*1.54-.06, y3, zb), (sg*1.54+.06, -Y2, zb+.95)) for sg in (-1, 1)]
    B += [((-_gh_half(z+1.4, -Y2)+.1, -Y2-.06, z), (_gh_half(z+1.4, -Y2)-.1, Y2+.06, z+1.4)) for z in (6.5, 7.9, 9.3, 10.7, 12.1)]                                       # timpano a gradoni dentro le falde
    for sg in (-1, 1):                                                                            # falde: superficie chiusa che segue la curva
        f = _gh_falda(sg); nu, nv = 4, 7; V = [tuple(f(i/nu, j/nv)+Vector((0, 0, o))) for o in (.10, -.22) for i in range(nu+1) for j in range(nv+1)]; w = nv+1; q = (nu+1)*w; F = [t for i in range(nu) for j in range(nv) for a in (i*w+j,) for t in ((a, a+w, a+w+1, a+1), (q+a, q+a+1, q+a+w+1, q+a+w))]
        rim = [i*w for i in range(nu+1)]+[nu*w+j for j in range(1, nv+1)]+[i*w+nv for i in range(nu-1, -1, -1)]+[j for j in range(nv-1, 0, -1)]; F += [(a, q+a, q+b, b) for a, b in zip(rim, rim[1:]+rim[:1])]; B.append(('mesh', V, [t[::-1] for t in F] if sg < 0 else F))
    return mb, B


LATE["forest_great_house"] = forest_great_house; BARE.add("forest_great_house")                  # l'erba al piede la mette gia' _gh_life: niente ciuffi sotto il ballatoio
