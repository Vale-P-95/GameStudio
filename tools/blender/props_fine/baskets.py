"""Famiglia: cesti pieni (paglia, ceppi, lana), giare smaltate, pentola di ferro, scopino di paglia.
Prefisso bk_ per le funzioni di appoggio. Misure in metri; stessi ingombri degli arredi che sostituiscono."""
BK_TERRA, BK_BARK, BK_SPLIT = '#B06A44', '#A0785A', '#D9B078'
BK_CLEAN = (.15, .36, .28, .30)                                       # zona pulita dell'intonaco, senza macchie: u, v, du, dv


def bk_uv(a, z, s=1.1):
    """Coordinate sull'intonaco pulito, specchiate cosi' non c'e' cucitura."""
    return BK_CLEAN[0]+BK_CLEAN[2]*abs(a/math.pi % 2-1), BK_CLEAN[1]+BK_CLEAN[3]*abs((z*s+1) % 2-1)


def bk_ring(r, a, z):
    return (r*math.cos(a), r*math.sin(a), z)


def bk_turn(mb, prof, n, col, wob=0., seed=0., shade=None):
    """Tornito chiuso su se stesso: prof = [(raggio, z, ombra), ...]; shade(a, z) aggiunge macchie e colature di tono."""
    A = [2*math.pi*i/n for i in range(n)]
    P = [[bk_ring(r*(1+wob*n3((math.cos(a), math.sin(a), z*2), 1.3, seed)), a, z) for a in A] for r, z, _ in prof]
    U = [[bk_uv(a, z) for a in A] for _, z, _ in prof]
    K = [[q*(shade(a, z) if shade else 1.) for a in A] for _, z, q in prof]
    with f_tint(mb, col):
        f_grid(mb, P, PLASTER, U, K, close=True)


def bk_smooth(pts, k=3):
    """Profilo (raggio, z) ammorbidito."""
    return [(max(0., p.x), p.y) for p in f_curve([(r, z, 0) for r, z in pts], k)]


# ---------- cesto intrecciato leggero: solo le facce che si vedono, il rovescio vero nelle file alte
def bk_basket(mb, R, prof, stakes=17, rows=13, thick=.010, bands=(), handles=0.):
    z0, z1 = prof[0][1], prof[-1][1]
    n, dz = stakes*2, (z1-z0)/rows
    rad = lambda z: f_radius(prof, z)
    for i in range(stakes):                                           # montanti
        a = 2*math.pi*i/stakes
        f_tube(mb, [bk_ring(rad(z), a, z) for z in (lerp(z0, z1, j/4) for j in range(5))], .0068, col=F_WICKD, n=4, k=1, caps=False, reg=W_PAINT[1])

    def strip(j, back):
        z = z0+dz*(j+.5)
        tone = R.uniform(.84, 1.06)*lerp(.74, 1., min(1, (j+1)/rows*2.2))
        P, U, K = [], [], []
        for o, h in ((-.45, -.60), (.75, 0), (-.45, .60)):
            row, us, cs = [], [], []
            for i in range(n):
                a = 2*math.pi*(i+.5)/n
                out = (1 if ((i//2)+j) % 2 else -1)*(1. if i % 2 else .5)
                s = -1 if back else 1
                row.append(bk_ring(rad(z)+out*thick*.85+s*o*thick*.8, a, z+h*dz*1.02))
                us.append((.15+.35*abs((a*rad(z)/.7) % 2-1), .40+.05*h))
                cs.append(tone*(1. if out*s > 0 else .66)*(1.06 if h == 0 else .72 if h > 0 else .52)*(.62 if back else 1.))
            P.append(row)
            U.append(us)
            K.append(cs)
        with f_tint(mb, F_WICKD if j in bands else F_WICK):
            f_grid(mb, P, PLASTER, U, K, close=True, flip=back)
    for j in range(rows):
        strip(j, False)
    for j in (rows-2, rows-1):
        strip(j, True)
    A = [2*math.pi*i/stakes for i in range(stakes)]                    # fodera scura: chiude le fessure da fuori e da dentro
    for back in (False, True):
        zs = (z0, lerp(z0, z1, .5), z1)
        P = [[bk_ring(rad(z)-thick*(1.75 if back else 1.6), a, z) for a in A] for z in zs]
        with f_tint(mb, F_WICKD):
            f_grid(mb, P, PLASTER, [[bk_uv(a, z) for a in A] for z in zs], [[.55]*stakes]*3, close=True, flip=back)
    r, k, turns = rad(z1), 40, 9                                       # bordo a treccia
    for q in range(3):
        pts = []
        for i in range(k+1):
            a, w = 2*math.pi*i/k, 2*math.pi*(q/3+turns*i/k)
            pts.append(bk_ring(r+.0095*math.cos(w), a, z1+.007+.0085*math.sin(w)))
        f_tube(mb, pts, .0088, col=F_WICK, n=4, k=1, caps=False, closed=True, reg=W_PAINT[1], shade=lambda t, q=q: (.82, 1.02, .92)[q])
    if handles:                                                       # due anse a cordone: entrano nell'intreccio sotto il bordo
        for s in (-1, 1):
            arc = [(s*(rad(z1-.05)+.010), -.082, z1-.055), (s*(r+.013), -.080, z1+.010), (s*(r+.004), -.050, z1+handles*.85), (s*r, 0, z1+handles),
                   (s*(r+.004), .050, z1+handles*.85), (s*(r+.013), .080, z1+.010), (s*(rad(z1-.05)+.010), .082, z1-.055)]
            f_rope(mb, arc, .0115, F_WICK, turns=5, strands=2, k=5)


# ---------- paglia
def bk_straw(mb, R, a, b, sag=.02, r=.0046, tone=None):
    """Un filo: tre facce, appena curvo."""
    a, b = Vector(a), Vector(b)
    m = (a+b)/2+Vector((R.uniform(-.01, .01), R.uniform(-.01, .01), sag))
    q = tone or R.uniform(.78, 1.12)
    f_tube(mb, [a, m, b], r, r*.7, col=R.choice((STRAWC, STRAWC, '#E3C478', '#C79A48')), n=3, k=1, reg=PLASTER, shade=lambda t: q*lerp(.82, 1.05, t))


def bk_tuft(mb, R, top, x, y, ang, L, w, lift=.012):
    """Ciocca di paglia pettinata: striscia bombata con la grana del tetto di paglia, adagiata sul mucchio."""
    d, s = Vector((math.cos(ang), math.sin(ang), 0)), Vector((-math.sin(ang), math.cos(ang), 0))
    u0, v0, q = R.uniform(.05, .9), R.uniform(.02, .40), R.uniform(.86, 1.16)
    P, U, K = [], [], []
    for i in range(4):
        t = i/3
        c = Vector((x, y, 0))+d*L*(t-.5)
        ww = w*(.65+.5*t)
        row = []
        for k, up in ((1, 0.), (0, 1.), (-1, 0.)):
            p = c+s*k*ww/2
            row.append((p.x, p.y, top(p.x, p.y)+(.004+lift*(.35+.65*up))*(1 if 0 < i < 3 else .55)))
        P.append(row)
        U.append([(u0+k*w*.45, v0+t*L*1.1) for k in (0, .5, 1)])
        K.append([q*(.62+.38*min(1, t*2.5))*e for e in (.70, 1.08, .70)])
    f_grid(mb, P, THATCH, U, K)


def x_basket_straw(R):
    mb = MB()
    r, h = .30, .345
    bk_basket(mb, R, [(r*.72, .004), (r*.90, h*.35), (r*.98, h*.75), (r*1.02, h)], rows=13, bands=(8, 9), handles=.075)
    ri = r*.985
    top = lambda x, y: h-.028+.108*max(0, 1-((x*x+y*y)/(ri*ri))**1.15)+.018*n3((x, y, 0), 7, 3)
    n, S = 20, (0., .35, .68, 1.)                                      # corpo del mucchio
    P = [[(ri*s*math.cos(2*math.pi*i/n), ri*s*math.sin(2*math.pi*i/n), top(ri*s*math.cos(2*math.pi*i/n), ri*s*math.sin(2*math.pi*i/n))-(.012 if s == 1 else 0)) for i in range(n)] for s in S[::-1]]
    f_grid(mb, P, THATCH, [[(.3+p[0]*.4, .3+p[1]*.7) for p in w] for w in P], [[.50+.12*(i % 2) for i in range(n)] for _ in S], close=True)
    for i in range(44):                                               # ciocche a strati, dal bordo verso il centro
        rho = ri*.80*math.sqrt(1-i/44)
        a = i*2.399
        bk_tuft(mb, R, top, rho*math.cos(a), rho*math.sin(a), a+math.pi/2+R.uniform(-.9, .9), R.uniform(.15, .24), R.uniform(.030, .050))
    for i in range(78):                                               # fili sciolti, coricati sul mucchio
        a, rho, g = R.uniform(0, 6.28), ri*.78*math.sqrt(R.random()), R.uniform(0, 6.28)
        L, x, y = R.uniform(.07, .14), rho*math.cos(a), rho*math.sin(a)
        p = [(x+s*L*math.cos(g), y+s*L*math.sin(g)) for s in (-1, 1)]
        k = min(1, *(ri*.96/max(.01, math.hypot(*q)) for q in p))
        p = [(q[0]*k, q[1]*k) for q in p]
        bk_straw(mb, R, (*p[0], top(*p[0])+.004), (*p[1], top(*p[1])+R.uniform(.012, .034)), .016)
    for i in range(30):                                               # fili che escono di punta, appoggiati al bordo
        a = 2*math.pi*(i+R.uniform(-.4, .4))/30
        g, q = a+R.uniform(-.5, .5), ri*R.uniform(.62, .78)
        e = R.uniform(.300, .328)
        bk_straw(mb, R, (q*math.cos(g), q*math.sin(g), top(q*math.cos(g), q*math.sin(g))+.002), (e*math.cos(a), e*math.sin(a), h+R.uniform(.020, .052)), .010)
    for i in range(12):                                               # qualche spiga ritta in cima
        a, q = R.uniform(0, 6.28), R.uniform(.02, .15)
        x, y = q*math.cos(a), q*math.sin(a)
        bk_straw(mb, R, (x, y, top(x, y)-.02), (x*1.5+R.uniform(-.05, .05), y*1.5+R.uniform(-.05, .05), top(x, y)+R.uniform(.045, .072)), .004)
    return mb


# ---------- ceppi
def bk_billet(mb, R, a, b, r, cut=None, ph=0.):
    """Pezzo di legna: corteccia a scaglie, testa segata con gli anelli. cut = ampiezza in gradi della parte tonda se e' spaccato (180 mezzo, 90 quarto)."""
    a, b = Vector(a), Vector(b)
    T = (b-a).normalized()
    X, Y = f_frame(T)
    L, sd = (b-a).length, R.uniform(0, 90)
    full = cut is None
    n = 14 if full else max(5, round(cut/28))
    an = [ph+2*math.pi*i/n for i in range(n)] if full else [ph+math.radians(cut)*(i/n-.5) for i in range(n+1)]
    sec = [r*(1+.10*n3((math.cos(q), math.sin(q), sd), 1.4, sd))*(1. if i % 2 else .935) for i, q in enumerate(an)]
    st, q0 = (0., .55, .975, 1.), R.uniform(.86, 1.1)
    u0, v0 = R.uniform(0, .6), R.uniform(.05, .5)
    P, U, K = [], [], []
    for t in st:
        c = a+T*L*t+X*r*.25*math.sin(math.pi*t)*n3((sd, 0, 0), 1, 1)
        k = .93 if t == 1 else 1.
        P.append([c+(X*math.cos(g)+Y*math.sin(g))*s*k*(1+.07*n3((i*3, t*4, 0), 1.1, sd)) for i, (g, s) in enumerate(zip(an, sec))])
        U.append([(u0+t*L/2.1, v0+.40*abs(2*i/len(an)-1)) for i in range(len(an))])
        K.append([q0*(1.30 if i % 2 else .82)*(.80 if t == 1 else 1) for i in range(len(an))])
    with f_tint(mb, BK_BARK):
        f_grid(mb, P, R.choice(W_NAT), U, K, close=full)
    # testa: anello di corteccia e disco segato, con gli anelli centrati sul midollo
    end, ctr = P[-1], a+T*L
    pith = ctr if full else ctr+(X*math.cos(ph)+Y*math.sin(ph))*0
    inn = [pith+(p-pith)*.90-T*.0015 for p in end]
    er, tone = R.choice(ENDS), R.uniform(.88, 1.04)
    f_grid(mb, [end, inn], PLASTER, [[(.3, .5)]*len(end)]*2, [[(.40, .27, .19)]*len(end), [(.62, .46, .32)]*len(end)], close=full, smooth=False)
    m = len(inn)
    mb.add(inn+[pith+T*.001], [(i, (i+1) % m, m) for i in range(m if full else m-1)], [uv(er, .5+.42*math.cos(g), .5+.42*math.sin(g)) for g in an]+[uv(er, .5, .5)], [tone*.96]*m+[tone], smooth=False)
    if not full:                                                      # facce spaccate: legno vivo, chiaro, un po' scheggiato
        core = [a+T*L*t+X*r*.25*math.sin(math.pi*t)*n3((sd, 0, 0), 1, 1)+(X*math.cos(ph)+Y*math.sin(ph))*r*(.10*n3((t*5, 2, 0), 1.3, sd) if 0 < t < 1 else 0) for t in st]
        core[-1] = pith
        for w, flip in ((0, True), (-1, False)):
            G = [[row[w], (Vector(row[w])+c)/2+(X*math.cos(ph)+Y*math.sin(ph))*r*.05*(-1 if i % 2 else 1), c] for i, (row, c) in enumerate(zip(P, core))]
            with f_tint(mb, BK_SPLIT):
                f_grid(mb, G, W_PAINT[1], [[(u0+t*L/2.1, v0+.22*k) for k in range(3)] for t in st], [[q0*e*1.22 for e in (.84, 1.02, .94)]]*4, smooth=False, flip=flip)


def x_basket_logs(R):
    mb = MB()
    r, h = .30, .285
    bk_basket(mb, R, [(r*.74, .004), (r*.91, h*.38), (r*.99, h*.78), (r*1.02, h)], rows=11, bands=(0, 1, 7), handles=.070)
    n = 16                                                            # fondo in ombra, tra un ceppo e l'altro
    P = [[bk_ring(q, 2*math.pi*i/n, z) for i in range(n)] for q, z in ((.292, h-.055), (.20, h-.050), (0, h-.04))]
    with f_tint(mb, BK_BARK):
        f_grid(mb, P, W_NAT[0], [[(.3+p[0], .4+p[1]) for p in w] for w in P], [[.34]*n]*3, close=True)
    # i ceppi stanno ritti e appoggiati uno all'altro: si impacchettano sul fondo, poi si aprono a ventaglio fino al bordo
    kinds = [(.056, None), (.048, None), (.052, None), (.044, None), (.050, None), (.041, None), (.046, None), (.038, None), (.043, None), (.070, 170), (.066, 175), (.074, 95), (.072, 100), (.066, 170), (.036, None)]
    D = [[.13*math.cos(i*2.4)*math.sqrt(i/6), .13*math.sin(i*2.4)*math.sqrt(i/6), (rr if c is None else rr*.74)] for i, (rr, c) in enumerate(kinds)]
    for _ in range(500):
        for i, p in enumerate(D):
            for q in D[i+1:]:
                dx, dy = q[0]-p[0], q[1]-p[1]
                d = math.hypot(dx, dy) or 1e-4
                e = (p[2]+q[2]+.003-d)/2
                if e > 0:
                    p[0] -= dx/d*e; p[1] -= dy/d*e; q[0] += dx/d*e; q[1] += dy/d*e
            d = math.hypot(p[0], p[1])
            lim = .243-p[2]
            if d > lim:
                p[0] *= lim/d; p[1] *= lim/d
            p[0] *= .999; p[1] *= .999
    for (x, y, q), (rr, c) in zip(D, kinds):
        z1 = h+R.uniform(.092, .165)-.18*math.hypot(x, y)
        f = lambda z: lerp(.92, 1.20, z/.36)
        ph = math.atan2(-y, -x)+R.uniform(-.8, .8)
        o = Vector((0, 0, 0)) if c is None else Vector((math.cos(ph), math.sin(ph), 0))*rr*(.40 if c > 120 else .55)
        lo, hi = h-.115, z1
        X, _ = f_frame((x*f(hi)-x*f(lo), y*f(hi)-y*f(lo), hi-lo))
        bk_billet(mb, R, Vector((x*f(lo), y*f(lo), lo))-o, Vector((x*f(hi), y*f(hi), hi))-o, rr, c, ph-math.atan2(X.y, X.x))
    return mb


# ---------- lana
def bk_ball(mb, R, c, r, col, w=.0125):
    """Gomitolo: sfera e due fasci di filo avvolti di traverso; solo la parte che si vede dall'alto."""
    c = Vector(c)
    n, m = 12, 5
    P, K = [], []
    for j in range(m+1):
        ph = math.pi*(.68-.68*j/m)
        P.append([c+Vector((math.sin(ph)*math.cos(2*math.pi*i/n), math.sin(ph)*math.sin(2*math.pi*i/n), math.cos(ph)))*r*.97 for i in range(n)])
        K.append([lerp(.70, .92, j/m)]*n)
    with f_tint(mb, col):
        f_grid(mb, P, PLASTER, [[bk_uv(i*.5, j*.3) for i in range(n)] for j in range(m+1)], K, close=True)
    a0 = R.uniform(0, 3.14)
    for b, (k, tilt) in enumerate(((7, .35), (6, .45))):
        g = a0+b*1.15
        A = Vector((math.cos(g)*math.cos(tilt), math.sin(g)*math.cos(tilt), math.sin(tilt))).normalized()
        up = (Vector((0, 0, 1))-A*A.z).normalized()
        sd = A.cross(up)
        base = r*(.985+.028*b)
        for s in range(k):
            d = (s-(k-1)/2)*w
            q = R.uniform(.88, 1.08)
            P, U, K = [], [], []
            for e, lift in ((-.54, 0.), (0., .0058), (.54, 0.)):
                x = d+e*w
                rho = math.sqrt(max(1e-5, base*base-x*x))+lift
                T = [lerp(-1.65, 1.65, i/7) for i in range(8)]
                P.append([c+A*(x+.004*math.sin(t*2+s))+(up*math.cos(t)+sd*math.sin(t))*(rho-(.010 if i in (0, 7) else 0)) for i, t in enumerate(T)])
                U.append([(.1+.07*i, .35+.05*e) for i in range(8)])
                K.append([q*(1.06 if e == 0 else .66)*lerp(.62, 1., max(0, math.cos(t))) for t in T])
            with f_tint(mb, col):
                f_grid(mb, P, PLASTER, U, K)


def bk_hank(mb, R, pts, r, col):
    """Matassa ritorta: due fasci di filo avvolti, con l'occhiello in testa."""
    C_ = f_curve(pts, 5)
    m = len(C_)-1
    for s in range(2):
        N = Vector((0, 0, 1))
        Q = []
        for i, p in enumerate(C_):
            T = (C_[min(i+1, m)]-C_[max(i-1, 0)]).normalized()
            N = (N-T*N.dot(T)).normalized()
            w = math.pi*s+2*math.pi*1.7*i/m
            taper = math.sin(math.pi*(.12+.76*i/m))**.5
            Q.append(p+(N*math.cos(w)+T.cross(N)*math.sin(w))*r*.52*taper)
        n = 9
        P, U, K = [], [], []
        N = f_frame(Q[1]-Q[0])[0]
        for i, p in enumerate(Q):
            T = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized()
            N = (N-T*N.dot(T)).normalized()
            B = T.cross(N)
            taper = math.sin(math.pi*(.10+.80*i/m))**.5
            P.append([p+(N*math.cos(2*math.pi*j/n)+B*math.sin(2*math.pi*j/n))*r*.60*taper*(1 if j % 2 else .90) for j in range(n)])
            U.append([(.1+.5*i/m, .30+.2*abs(2*j/n-1)) for j in range(n)])
            K.append([(1.04 if j % 2 else .68)*lerp(.66, 1., min(1, max(0, (P[-1][j].z-p.z)/r+.7))) for j in range(n)])
        with f_tint(mb, col):
            f_grid(mb, P, PLASTER, U, K, close=True)
            for row, f in ((P[0], tuple(range(n))[::-1]), (P[-1], tuple(range(n)))):
                mb.add(row, [f], [uv(PLASTER, .3, .5)]*n, [.6]*n)
    for e, k in ((0, 1), (m, m-1)):                                   # occhielli: il filo gira e torna nel fascio
        d = (C_[e]-C_[k]).normalized()
        b = d.cross(Vector((0, 0, 1))).normalized()
        c = C_[e]-d*r*.10
        f_tube(mb, [c+b*r*.30, c+d*r*.45+b*r*.42, c+d*r*.80, c+d*r*.45-b*r*.42, c-b*r*.30], r*.20, col=col, n=5, k=2, reg=PLASTER, caps=False)


def x_basket_wool(R):
    mb = MB()
    r, h = .32, .345
    bk_basket(mb, R, [(r*.72, .004), (r*.90, h*.35), (r*.98, h*.75), (r*1.02, h)], rows=11, bands=(3, 4))
    cream, oat, sand = '#EFE3C8', '#DCC7A0', '#B9966C'
    n = 15                                                            # letto di lana cardata, a fiocchi, sotto i gomitoli
    bump = [[R.uniform(-1, 1) for _ in range(n)] for _ in range(4)]
    P = [[bk_ring(q+.010*bump[j][i], 2*math.pi*(i+.5*(j % 2))/n, z+.017*bump[j][i]*(j < 3)) for i in range(n)] for j, (q, z) in enumerate(((.300, h-.022), (.235, h+.000), (.14, h+.005), (0, h+.01)))]
    with f_tint(mb, cream):
        f_grid(mb, P, PLASTER, [[bk_uv(i, j) for i in range(n)] for j in range(4)], [[.92+.14*w for w in v] for v in bump], close=True)
    ring = ((.095, 20, cream), (.092, 82, sand), (.094, 145, cream), (.088, 265, oat), (.092, 325, cream))
    for q, a, col in ring:
        a = math.radians(a)
        rho = .302-q
        bk_ball(mb, R, (rho*math.cos(a), rho*math.sin(a), h+.026), q, col)
    bk_ball(mb, R, (.010, .065, h+.080), .090, oat)
    bk_hank(mb, R, [(-.245, -.03, h+.050), (-.17, -.085, h+.078), (-.07, -.150, h+.100), (.03, -.170, h+.094)], .060, cream)
    bk_ball(mb, R, (.035, -.075, h+.070), .074, sand)
    return mb


# ---------- giare
def bk_drips(R, base, k, short, long_):
    """Bordo basso dello smalto: onda larga piu' colature strette di lunghezza diversa."""
    sd = R.uniform(0, 6.28)
    D = [(2*math.pi*(i+R.uniform(-.32, .32))/k, R.uniform(short, long_), R.uniform(.055, .10)) for i in range(k)]
    def end(a):
        z = base+.018*math.sin(a*3+sd)+.010*math.sin(a*7+sd*2)
        return z-max(L*math.exp(-abs(((a-c+math.pi) % (2*math.pi)-math.pi)/w)**2.6) for c, L, w in D)
    return end


def bk_glaze(mb, R, rad, end, top, n, rows, col, t=.005, seed=0.):
    """Pelle di smalto sopra la terracotta, da end(a) fino a top: orlo gonfio a goccia, tono piu' scuro dove si raccoglie, righe del tornio."""
    A = [2*math.pi*i/n for i in range(n)]
    st = [(0., -.002), (.006, t*1.5), (.020, t*1.25)]                  # orlo: attaccato alla terra, poi la goccia
    P, U, K = [], [], []
    for z_, o in st:
        P.append([bk_ring(rad(end(a)+z_)+o, a, end(a)+z_) for a in A])
        U.append([bk_uv(a, end(a)+z_) for a in A])
        K.append([(.58, .74, .82)[len(P)-1]]*n)
    for j in range(1, rows+1):
        v = j/rows
        row, us, cs = [], [], []
        for a in A:
            e = end(a)+.020
            z = lerp(e, top, v)
            rip = .0017*(1 if j % 2 else -1)
            row.append(bk_ring(rad(z)+t+rip, a, z))
            us.append(bk_uv(a, z))
            pool = lerp(.84, 1., min(1, (z-e)/.14))
            cs.append(pool*(1.05 if j % 2 else .93)*(1+.16*n3((math.cos(a)*2.2, math.sin(a)*2.2, z*1.4), 1.6, seed)))
        P.append(row)
        U.append(us)
        K.append(cs)
    P.append([bk_ring(rad(top+.006)-.003, a, top+.006) for a in A])   # chiude lo smalto contro il collo
    U.append(U[-1])
    K.append([.7]*n)
    with f_tint(mb, col):
        f_grid(mb, P, PLASTER, U, K, close=True)


def bk_chip(mb, R, rad, a, z, s, off=.0062, col=BK_TERRA):
    """Sbeccatura: chiazza irregolare di terracotta viva con il labbro d'ombra."""
    n, r0 = 8, rad(z)
    def at(k, q):
        g = 2*math.pi*k/n
        zz = z+q*math.sin(g)*s
        return bk_ring(rad(zz)+off, a+q*math.cos(g)*s*1.25/r0, zz)
    J = [R.uniform(.72, 1.15) for _ in range(n)]
    vs = [at(k, J[k]) for k in range(n)]+[at(k, J[k]*.80) for k in range(n)]+[at(0, 0)]
    with f_tint(mb, col):
        mb.add(vs, [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[(n+k, n+(k+1) % n, 2*n) for k in range(n)], [uv(PLASTER, .3+.02*k, .5) for k in range(2*n+1)], [.50]*n+[1.02]*n+[1.16], smooth=False)


def x_big_jar(R):
    mb = MB()
    h = .955
    out = bk_smooth([(.206, 0), (.216, .012), (.212, .034), (.222, .058), (.300, .160), (.345, .290), (.357, .420), (.338, .550), (.288, .670), (.222, .765), (.197, .805), (.203, .845), (.232, .905)], 3)
    rad = lambda z: f_radius(out, z)
    sd = R.uniform(0, 9)
    foot = lambda a, z: lerp(.62, 1., min(1, z/.06))*(1+.18*n3((math.cos(a), math.sin(a), z*5), 2.2, sd))
    # terracotta nuda: piede e ventre basso, collo e labbro arrotolato
    bk_turn(mb, [(q, z, 1.) for q, z in out if z < .24], 40, BK_TERRA, .008, sd, foot)
    lip = [(.232, .905), (.245, .918), (.250, .934), (.246, .950), (.234, .957)]
    neck = [(q, z, .80 if z < .815 else .94) for q, z in out if .77 < z < .90]
    bk_turn(mb, neck+[(q, z, 1.) for q, z in lip], 40, BK_TERRA)
    bk_turn(mb, [(.216, .950, .80), (.182, .84, .50), (.178, .80, .36), (.24, .70, .22), (.26, .60, .16), (0, .58, .14)], 28, TEAL)
    end = bk_drips(R, .150, 11, .030, .085)
    bk_glaze(mb, R, rad, end, .800, 60, 14, TEAL, seed=sd)
    # smalto interno che trabocca dal labbro e cola sul collo
    e2 = bk_drips(R, .912, 9, .012, .058)
    A = [2*math.pi*i/60 for i in range(60)]
    G = lambda a: [(f_radius(out+lip[1:3], e2(a))-.001, e2(a), .62), (f_radius(out+lip[1:3], e2(a)+.006)+.0055, e2(a)+.006, .84), (.2545, .936, .98), (.2495, .955, 1.12), (.234, .9625, 1.18), (.214, .954, 1.02), (.211, .914, .66)]
    cols = [G(a) for a in A]
    with f_tint(mb, TEAL):
        f_grid(mb, [[bk_ring(c[j][0], a, c[j][1]) for c, a in zip(cols, A)] for j in range(7)], PLASTER, [[bk_uv(a, j*.1) for a in A] for j in range(7)], [[c[j][2]*(1+.10*n3((math.cos(a), math.sin(a), 0), 3, sd)) for c, a in zip(cols, A)] for j in range(7)], close=True)
    for s in (-1, 1):                                                 # due anse a nastro, fra collo e spalla
        pts = [(s*.198, 0, .818), (s*.246, 0, .832), (s*.292, 0, .800), (s*.306, 0, .742), (s*.292, 0, .680), (s*.270, 0, .655)]
        with put(mb, 0, 0, 0, -16):
            f_tube(mb, pts, .021, .023, col=TEAL, n=8, k=3, reg=PLASTER, flat=1.35, shade=lambda t: .80+.26*math.sin(math.pi*t))
    for a, z, s in ((-1.95, .425, .026), (-1.62, .372, .012), (-.55, .60, .017), (1.2, .50, .022), (2.7, .33, .020)):
        bk_chip(mb, R, rad, a, z, s)
    bk_chip(mb, R, lambda z: f_radius(out+lip[1:4], z), -1.15, .934, .016, .0052)
    return mb


def bk_cord(mb, r, z, t, turns, k=52):
    """Corda a due trefoli chiusa ad anello."""
    for q in range(2):
        pts = []
        for i in range(k+1):
            a, w = 2*math.pi*i/k, math.pi*q+2*math.pi*turns*i/k
            pts.append(bk_ring(r+t*.5*math.cos(w), a, z+t*.5*math.sin(w)))
        f_tube(mb, pts, t*.62, col=F_ROPE, n=4, k=1, caps=False, closed=True, reg=PLASTER, shade=lambda _, q=q: (1.02, .84)[q])


def bk_stone(mb, R, c, size, col):
    """Sasso tondo mezzo interrato."""
    n, m, sd = 9, 4, R.uniform(0, 90)
    q0, P = R.uniform(.80, 1.08), []
    for j in range(m+1):
        ph = math.pi*(.60-.60*j/m)
        P.append([(c[0]+size[0]/2*math.sin(ph)*math.cos(g)*w, c[1]+size[1]/2*math.sin(ph)*math.sin(g)*w, c[2]+size[2]*(math.cos(ph)*w)) for g, w in ((2*math.pi*i/n, 1+.13*n3((math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n), ph), 1.1, sd)) for i in range(n))])
    with f_tint(mb, col):
        f_grid(mb, P, PLASTER, [[(.2+.1*abs(2*i/n-1), .4+.1*j/m) for i in range(n)] for j in range(m+1)], [[q0*lerp(.55, 1.05, min(1, j/2))]*n for j in range(m+1)], close=True)


def x_buried_jar(R):
    mb = MB()
    out = bk_smooth([(.400, 0), (.448, .22), (.460, .44), (.436, .62), (.372, .77), (.300, .875), (.272, .910), (.276, .940), (.296, .968)], 2)
    rad = lambda z: f_radius(out, z)
    sd, brown = R.uniform(0, 9), '#8A6A50'
    mud = lambda a, z: lerp(.58, 1., min(1, max(0, z-.05)/.16))*(1+.14*n3((math.cos(a)*1.6, math.sin(a)*1.6, z*3), 1.8, sd))
    ribs = lambda k: .0014*(1 if k % 2 else -1)
    bk_turn(mb, [(q+ribs(k), z, 1.02 if k % 2 else .95) for k, (q, z) in enumerate(out) if z < .80], 38, brown, .006, sd, mud)
    bk_turn(mb, [(.272, .905, .7), (.276, .940, .9), (.294, .964, 1.05), (.298, .985, 1.08), (.286, .995, 1.), (.262, .990, .5)], 32, brown)
    end = bk_drips(R, .665, 12, .05, .23)
    bk_glaze(mb, R, rad, end, .915, 54, 7, TEAL, .006, sd)
    for a, z, s in ((-1.25, .70, .030), (-2.35, .78, .018), (.6, .74, .026)):
        bk_chip(mb, R, rad, a, z, s, .0075, brown)
    # corda ritorta sotto il labbro, con il nodo davanti
    bk_cord(mb, rad(.930)+.012, .930, .013, 13)
    c, s = math.cos(-1.3), math.sin(-1.3)
    q = rad(.93)+.026
    mb_ = Vector((q*c, q*s, .930))
    f_rope(mb, [mb_+Vector((-.028, 0, .012)), mb_+Vector((0, -.014, .010)), mb_+Vector((.024, 0, -.010)), mb_+Vector((0, .006, -.020)), mb_+Vector((-.024, 0, 0))], .013, F_ROPE, turns=3, k=3)
    for dx, L in ((-.020, .105), (.020, .080)):
        z1 = .925-L
        f_rope(mb, [mb_+Vector((dx*.5, -.004, -.012)), mb_+Vector((dx, -.022, -.045)), Vector(((rad(z1)+.024)*c+dx*1.3, (rad(z1)+.024)*s, z1))], .009, F_ROPE, turns=3, k=3)
    # coperchio di assi con due traverse chiodate e una maniglia sola, consumata al centro
    f_disc(mb, R, .312, 1.030, '#94663F', 6, t=.034)
    with put(mb, 0, 0, 0, 0):
        f_board(mb, R, (0, 0, 1.049), (.50, .085, .038), 0, HONEY, wear=.007, split=.06)
        for x in (-.20, -.10, .10, .20):
            for y in (-.022, .022):
                f_nail(mb, (x, y, 1.068), (0, 0, 1), .008)
        f_board(mb, R, (0, 0, 1.082), (.20, .040, .034), 0, WALNUT, wear=.008)
    # terra smossa e rincalzo di sassi
    n = 32
    edge = [1+.035*n3((math.cos(2*math.pi*i/n)*2, math.sin(2*math.pi*i/n)*2, 0), 2, sd) for i in range(n)]
    H = [[bk_ring(q*(e if j < 2 else 1), 2*math.pi*i/n, z+(.030*n3((math.cos(2*math.pi*i/n)*2.5, math.sin(2*math.pi*i/n)*2.5, j), 2, sd) if 0 < j < 3 else 0)) for i, e in enumerate(edge)] for j, (q, z) in enumerate(((.532, -.016), (.500, .030), (.472, .066), (.425, .090)))]
    with f_tint(mb, '#86664C'):
        f_grid(mb, H, PLASTER, [[(.15+.35*abs(2*i/n-1), .32+.05*j) for i in range(n)] for j in range(4)], [[.70]*n, [.95]*n, [.85]*n, [.55]*n], close=True)
    a = 0.
    while a < 6.1:                                                    # sassi accostati, uno grande e uno piccolo, premuti nella terra
        w = R.uniform(.105, .185)
        g, q = a+w/2/.485, .488
        with put(mb, q*math.cos(g), q*math.sin(g), .012, math.degrees(g)+90):
            bk_stone(mb, R, (0, 0, 0), (w*.98, R.uniform(.088, .104), w*R.uniform(.42, .60)), R.choice(('#A8664C', '#A07A62', '#A89078')))
        a += w/.485*R.uniform(1.0, 1.15)
    return mb


# ---------- pentola di ferro
def x_pot_iron(R):
    mb = MB()
    iron = '#3A3634'
    out = bk_smooth([(.060, .046), (.125, .062), (.172, .112), (.189, .180), (.184, .240), (.160, .290), (.146, .315), (.152, .334), (.176, .352)], 2)
    rad = lambda z: f_radius(out, z)
    soot = lambda a, z: lerp(.62, 1.04, min(1, max(0, z-.06)/.18))*(1+.16*n3((math.cos(a)*2, math.sin(a)*2, z*6), 2, 4))
    bk_turn(mb, [(0, .042, .5)]+[(q, z, 1.) for q, z in out]+[(.187, .356, 1.25), (.189, .363, 1.40), (.182, .368, 1.45), (.166, .362, 1.10), (.145, .336, .62), (.138, .315, .46), (.146, .295, .38)], 30, iron, .006, 3, soot)
    for z, w in ((.205, .008), (.284, .006)):                          # cordoni di fusione
        q = rad(z)
        bk_turn(mb, [(q-.002, z-w, .75), (q+.0055, z-w*.45, 1.15), (q+.0055, z+w*.45, 1.35), (q-.004, z+w, .9)], 30, iron)
    f_liquid(mb, .146, .302, '#5A4032', 24)
    for x, y, q in ((.04, .03, .013), (-.055, -.02, .010), (-.01, .075, .008), (.075, -.05, .009)):   # bolle e pezzi a galla
        bk_stone(mb, R, (x, y, .302), (q*2.6, q*2.2, q*.8), R.choice(('#B9824A', '#A8623E', '#8E8A4C')))
    for a in (.5, 2.6, 4.7):                                          # tre piedi fusi col ventre, a zoccolo
        c, s = math.cos(a), math.sin(a)
        f_tube(mb, [(.128*c, .128*s, .105), (.150*c, .150*s, .062), (.151*c, .151*s, .022), (.156*c, .156*s, 0)], .021, .0135, col=iron, n=8, k=3, reg=PLASTER, shade=lambda t: lerp(.75, 1.05, t))
        f_tube(mb, [(.156*c, .156*s, 0), (.157*c, .157*s, .012)], .018, .015, col=iron, n=8, k=1, reg=PLASTER)
    for s in (-1, 1):                                                 # orecchie forate: il manico ci passa dentro e ci gira
        f_tube(mb, [(s*.166, -.026, .336), (s*.176, -.023, .372), (s*.177, 0, .392), (s*.176, .023, .372), (s*.166, .026, .336)], .0075, col=iron, n=6, k=3, reg=PLASTER, shade=lambda t: 1.25)
    arc = [(.172*math.cos(g), 0, .374+.135*math.sin(g)) for g in (math.pi*i/8 for i in range(9))]
    hook = lambda s: [(s*.160, 0, .390), (s*.166, 0, .374), (s*.180, 0, .368), (s*.187, 0, .380)]
    f_tube(mb, hook(1)[:0]+[(.160, .001, .366), (.176, .001, .364), (.187, .001, .376), (.183, 0, .400)]+arc[2:-2]+[(-.183, 0, .400), (-.187, .001, .376), (-.176, .001, .364), (-.160, .001, .366)], .0072, col=iron, n=6, k=3, reg=PLASTER, shade=lambda t: 1.15+.45*math.exp(-((t-.5)/.12)**2))
    return mb


# ---------- scopino di paglia da appendere
def x_straw_broom(R):
    mb = MB()
    y0 = -.052
    f_pole(mb, R, (0, -.003, .085), (0, -.050, .092), .008, .0085, F_WALN, n=8, seg=2, knots=0)        # piolo al muro
    f_rope(mb, [(.004, y0, .020), (.020, y0+.012, .055), (.014, -.030, .094), (0, -.030, .101), (-.014, -.030, .094), (-.020, y0+.012, .055), (-.004, y0, .020)], .0042, F_ROPE, k=4)
    fan = lambda v: lerp(.022, .127, min(1, max(0, v))**.85)                                           # mezza larghezza: impugnatura stretta, ventaglio largo
    thick = lambda v: lerp(.021, .016, v)
    zz = lambda v: lerp(-.045, -.335, v)
    n = 16                                                            # anima piena sotto i fili
    P = [[(fan(v)*.93*math.cos(g), y0+thick(v)*.85*math.sin(g), zz(v)-(.0 if v < 1 else .0)) for g in (2*math.pi*i/n for i in range(n))] for v in (.96, .6, .25, 0)]
    f_grid(mb, P, THATCH, [[(.2+p[0], .1+(p[2]+.36)*.9) for p in w] for w in P], [[.50]*n, [.62]*n, [.70]*n, [.7]*n], close=True)
    mb.add(P[0], [tuple(range(n))[::-1]], [uv(DARK, .4, .4)]*n, [.6]*n, smooth=False)
    for side in (-1, 1):                                              # fili davanti e dietro, aperti a ventaglio
        k = 34 if side < 0 else 13
        for i in range(k):
            t = (i+.5)/k*2-1
            j = R.uniform(-.02, .02)
            y = lambda v: y0+side*thick(v)*math.sqrt(max(.05, 1-(t*.98)**2))*1.02
            v1 = 1-.10*t*t+R.uniform(-.07, .05)
            q = R.uniform(.76, 1.12)
            pts = [(fan(v)*(t+(j if v > .5 else 0)), y(v)+side*R.uniform(0, .003), zz(v)) for v in (0., .30, .66, v1)]
            f_tube(mb, pts, .0040, .0032, col=R.choice((STRAWC, STRAWC, '#E3C478', '#C2944A')), n=4, k=1, reg=PLASTER, flat=1.1, shade=lambda s, q=q: q*(1.02-.20*s))
    for i in range(11):                                               # impugnatura: lo stesso fascio, stretto
        g = 2*math.pi*i/11
        f_tube(mb, [(.017*math.cos(g), y0+.017*math.sin(g), z) for z in (-.055, 0., .036+R.uniform(-.005, .006))], .0062, col=STRAWC, n=4, k=1, reg=PLASTER, shade=lambda s, q=R.uniform(.8, 1.08): q)
    def bind(z, a, b, turns, r=.0042, col='#9A4A3A'):
        """Legatura a giri affiancati attorno al fascio."""
        for w in range(turns):
            pts = [(a*math.cos(2*math.pi*i/14), y0+b*math.sin(2*math.pi*i/14), z-w*r*1.75) for i in range(15)]
            f_tube(mb, pts, r, col=col, n=3, k=1, caps=False, closed=True, reg=PLASTER, shade=lambda s, w=w: (1.05, .86)[w % 2])
    bind(.022, .0245, .0245, 3)
    bind(-.030, .0255, .0255, 4)
    for v, m in ((.24, 2), (.40, 2)):                                 # cuciture che tengono piatto il ventaglio
        bind(zz(v), fan(v)+.004, thick(v)+.0055, m, .0036)
    return mb


FINE.update({"basket_straw": x_basket_straw, "basket_logs": x_basket_logs, "basket_wool": x_basket_wool, "big_jar": x_big_jar,
             "buried_jar": x_buried_jar, "pot_iron": x_pot_iron, "straw_broom": x_straw_broom})
