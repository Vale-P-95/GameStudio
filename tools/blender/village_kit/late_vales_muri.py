"""Eight Vales, muri di terrazza del borgo (tavola 06-eight-vales-borgo): bastioni brevi di massi storti col muschio a cuscini.

Al posto del cordone di zolla continuo ogni modulo ha cuscini di muschio staccati, con lingue di lunghezza diversa che scendono fra le
pietre, e tratti di coronamento nudo. Stessa posa dei moduli di ruins.py: fronte verso -Y, ciglio a quota 3 piede a -0,55.
Le pietre nascono una volta sola, con un seme per pietra: LOD1 e LOD2 hanno le stesse masse e la stessa sagoma del modello vicino.
Coordinate del muro: s lungo il paramento, z quota, d quanto sporge in fuori."""
_MURI_STONE = ('#D2C9B6', '#BFB9AC', '#DDD5C2', '#C9C0A8', '#B4B0A8', '#CFC2A2')
_MURI_CAP = ('#DAD2BE', '#C6BEAC', '#E0D8C4')
_MURI_ROCK = ('#C2B8A4', '#ABA396', '#CEC3AC', '#A09A90')
_MURI_BATTER = .055
_MURI_PLAIN = 0                                                                         # 1 mentre nascono le testate: pietre piu' semplici


def _muri_flat(x0, x1, bow, seed):
    """Paramento quasi dritto: inclinato, con una pancia di `bow` metri; agli estremi resta sul filo."""
    def at(s, z, d):
        t = max(0., min(1., (s-x0)/(x1-x0))); q = math.sin(math.pi*t)
        return Vector((s, _MURI_BATTER*z-bow*q*(1.05-.12*z)-.05*q*n3((s*.9, z*.8, seed), 1.)-d, z))
    return at


def _muri_round(half, out, seed):
    """Paramento a torrione: arco di corda 2 x half che sporge `out` metri. Restituisce funzione e lunghezza dell'arco."""
    r = (half*half+out*out)/(2*out); a0 = math.acos(max(-1., (r-out)/r)); L = 2*a0*r

    def at(s, z, d):
        a = s/r; q = r+d-_MURI_BATTER*z*1.3+.05*n3((s*.9, z*.8, seed), 1.); return Vector((q*math.sin(a), r-out-q*math.cos(a), z))
    return at, L


def _muri_block(mb, S, q, d):
    """Un masso: in LOD1 e' ricco come da vicino, in LOD2 una faccia sola, un poco piu' stretta perche' il giunto in ombra si legga ancora."""
    global C
    if C.lod == 2: cx, cz = sum(p[0] for p in q)/4, sum(p[1] for p in q)/4; block(mb, S, tuple((x+math.copysign(.028, cx-x), z+math.copysign(.028, cz-z)) for x, z in q), d); return
    old = C; C = LodCfg(max(0, C.lod-1+(_MURI_PLAIN if C.lod else 0)))
    try: block(mb, S, q, d)
    finally: C = old


def _muri_bend(mb, k0, at):
    """Porta sul paramento i vertici nati in piano (x = s, y = -d)."""
    for i in range(k0, len(mb.v)): v = mb.v[i]; mb.v[i] = at(v.x, v.z, -v.y)


def _muri_face(mb, at, x0, x1, z1, seed, tall=(.40, .66), wide=(.50, 1.15), back=True):
    """Massi a corsi storti: qualcuno spezzato in due, qualcuno alto, giunti in ombra."""
    V = random.Random(seed); z = -.55; Z = [z]
    while z < z1-.30: z += V.uniform(*tall); Z.append(z)
    k = (z1+.55)/(Z[-1]+.55); Z = [(q+.55)*k-.55 for q in Z]; k0 = len(mb.v); n = max(1, round((x1-x0)/L3(.5, .75, 1.5)))
    lv = lambda i, x: Z[i]+(.13*n3((x*.75, i*3.1+seed, 0), 1.1) if 0 < i < len(Z)-1 else 0)
    if back:
        for i in range(n): a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); quad(mb, [(a, .0, -.55), (b, .0, -.55), (b, .0, z1-.04), (a, .0, z1-.04)], S_PAINT[2], (.060, .064, .066))
    for i in range(len(Z)-1):
        x, sl = x0, 0
        while x < x1-.02:
            w = V.uniform(*wide); w = x1-x if x1-x-w < .36 else w; y = x+w; sr = 0 if y > x1-.02 else V.uniform(-.10, .10); S = random.Random(V.randrange(1 << 30)); cut = V.random()
            q = ((x+sl, lv(i, x)), (y+sr, lv(i, y)), (y-sr, lv(i+1, y)), (x-sl, lv(i+1, x)))
            with tint(mb, S.choice(_MURI_STONE)):
                if cut < .20 and w > .55:                                                # due pietre una sull'altra
                    t = S.uniform(.42, .62); m1, m2 = [tuple(lerp(p, r, u) for p, r in zip(q[a], q[b])) for a, b, u in ((0, 3, t), (1, 2, t+S.uniform(-.12, .12)))]
                    _muri_block(mb, S, (q[0], q[1], m2, m1), .15); _muri_block(mb, S, (m1, m2, q[2], q[3]), .13)
                else: _muri_block(mb, S, q, .13+S.uniform(0, .07))
            x, sl = y, sr
    _muri_bend(mb, k0, at)


def _muri_head(mb, x, z1, sg, seed):
    """Testata: dove il modulo vicino rientra si vede il fianco di pietra, non il vuoto. Segue la scarpa del paramento, senza sporgerne."""
    global _MURI_PLAIN
    k0 = len(mb.v); _MURI_PLAIN = 1
    try:
        with put(mb, x, 0 if sg > 0 else .55, 0, 90 if sg > 0 else -90):
            if C.lod == 2: quad(mb, [(0, 0, -.55), (.55, 0, -.55), (.55, 0, z1), (0, 0, z1)], S_PAINT[2], (.50, .47, .42))
            else: _muri_face(mb, lambda s, z, d: Vector((s, -d, z)), 0, .55, z1, seed, wide=(.54, .57))
    finally: _MURI_PLAIN = 0
    for i in range(k0, len(mb.v)): v = mb.v[i]; mb.v[i] = Vector((v.x, v.y+_MURI_BATTER*v.z, v.z))


def _muri_cope(mb, at, x0, x1, H, seed, low=(), deep=.50):
    """Coronamento: massi piatti e gobbi di altezza diversa; dentro i tratti `low` (coperti dal muschio) restano bassi."""
    V = random.Random(seed*7+3); x = x0
    while x < x1-.05:
        w = V.uniform(.42, .95); w = x1-x if x1-x-w < .32 else w; m = x+w/2; under = any(a < m < b for a, b in low)
        h = V.uniform(.20, .26) if under else V.choice((.24, .30, .34, .40, .48)); S = random.Random(V.randrange(1 << 30)); k0 = len(mb.v)
        with tint(mb, S.choice(_MURI_CAP)): chunk(mb, S, (m, deep/2-.12+S.uniform(-.05, .05), H-.19+h/2), (w*1.14, deep+S.uniform(-.02, .12), h*1.25), False, C.lod == 0)
        _muri_bend(mb, k0, at); x += w


def _muri_moss(mb, at, s0, s1, z, long, seed, back=.5, rise=.12, thick=.11, blades=1.):
    """Un cuscino di muschio posato sul ciglio: gobbe tonde, orlo a lobi, lingue lunghe fino a `long` metri giu' per il paramento.
    Con back = 0 e' una mensola di muschio a mezza altezza, nata in un giunto."""
    V = random.Random(seed*31+5); w = s1-s0; tongues = [(V.uniform(.14, .86), V.uniform(.10, .19)*min(1., 1.1/w)+.03, V.uniform(.35, 1.)) for _ in range(max(1, round(w/.45)))]

    def reach(t):
        e = max(0., 1-abs(2*t-1)**3); return e**.5*(.16+.05*n3((t*w*4, seed, 0), 1.)+max(0., long-.16)*max(q*math.exp(-((t-c)/g)**2) for c, g, q in tongues))
    P_ = [(V.uniform(0, w), V.uniform(-back, long*.9), V.uniform(.08, .19)) for _ in range(int(9+w*(back+long)*20))]
    hump = lambda s, p: max([math.sqrt(1-((s-a)**2+(p-b)**2)/(g*g))*g for a, b, g in P_ if (s-a)**2+(p-b)**2 < g*g] or [0.])
    nu, na, nb = max(4, round(w/L3(.075, .16, .34))), L3(6, 3, 1) if back else 0, max(2, round((.25+long*.7)/L3(.085, .18, .42))); vs, us, cs = [], [], []
    top, mid, low = (.140, .335, .078), (.058, .150, .036), (.020, .046, .015)

    def spot(i, j):
        t = i/nu; e = max(0., 1-abs(2*t-1)**4); q = reach(t); s = s0+w*t
        if j < na: p = -back*(1-j/na)*(.45+.55*e**.5)
        else: p = q*(j-na)/nb
        h = hump(w*t, p); g = e**.35*(1 if p <= 0 else max(0., 1-(p/max(q, .01))**5))*(1 if j else .15)
        if p <= 0: return at(s, z-.08+(.10+rise+h*.62)*g+(.03 if j else -.06), thick*g*(1+p/back) if back else 0.), h, g
        return at(s, z-.10-p+(.10+rise)*g*max(0, 1-p/.16), (thick*.65+h*.60)*g-.02), h, g
    for i in range(nu+1):
        for j in range(na+nb+1):
            p, h, g = spot(i, j); vs.append(p); us.append(uv(PLASTER, tri_wave(p.x/1.3), tri_wave((p.y+p.z)/.9))); k = min(1., h/.17); n = .5+.5*n3((p.x*1.3, p.z*1.7, seed), 1.)
            a = [lerp(x, y, k) for x, y in zip(low, mid)]; f = max(0., k-.35)/.65*(.25+.45*n); cs.append(tuple(lerp(x, y, f)*lerp(.62, 1., g) for x, y in zip(a, top)))
    m = na+nb+1; o = getattr(mb, 't', None); mb.t = None
    mb.add(vs, [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(nu) for j in range(m-1)], us, cs)
    W = random.Random(seed*17+1); eps = .02; area = w*(back+.3+long*.35)                               # fogliette posate come squame: rompono il lucido della gobba e l'orlo

    def skin(t, p):
        """Punto della pelle del cuscino a `t` lungo il ciglio e `p` metri dal filo (negativo = sul piano)."""
        q = reach(t); e = max(0., 1-abs(2*t-1)**4); h = hump(w*t, p); g = e**.35*(1 if p <= 0 else max(0., 1-(p/max(q, .01))**5)); x = s0+w*t
        if p <= 0: return at(x, z-.08+(.10+rise+h*.62)*g+.03, thick*g*(1+p/back) if back else 0.), h
        return at(x, z-.10-p+(.10+rise)*g*max(0, 1-p/.16), (thick*.65+h*.60)*g-.02), h
    for i in range(int(area*400*blades)):
        t, b, f, az, tall, warm = W.uniform(.03, .97), W.random(), W.random(), W.uniform(-.9, .9), W.uniform(.036, .072), W.random()
        if C.lod and i % (8 if C.lod == 1 else 50): continue
        q = reach(t); p = -back*b*.95 if back and f < back/(back+q+.1) else q*b**.8*1.04
        P, h = skin(t, p); u_, _ = skin(min(1., t+eps), p); v_, _ = skin(t, p+eps); u_ = (u_-P).normalized(); v_ = (v_-P); v_ = (v_-u_*v_.dot(u_)).normalized(); nn = u_.cross(v_)
        if nn.dot(Vector((0, -1, .6))) < 0: nn = -nn
        d_ = (v_*math.cos(az)+u_*math.sin(az)).normalized(); c_ = nn.cross(d_).normalized(); l = tall*L3(1, 1.9, 3.6); P = P+nn*.012
        k = min(1., .25+h/.14); cc = [lerp(x, y, k)*(1.12 if warm > .8 else .86+.2*warm) for x, y in zip(mid, top)]; lit = [q_*1.25 for q_ in cc]
        mb.add([P-d_*l*.5, P+c_*l*.42+nn*l*.10, P+d_*l*.75+nn*l*.42, P-c_*l*.42+nn*l*.10], [(3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [tuple(q_*.7 for q_ in cc), tuple(cc), tuple(lit), tuple(cc)])
    mb.t = o


def _muri_flowers(mb, at, s0, s1, z, k, seed, d=.10, cols=('#F4F0E2', '#E9D9F2', '#F0C8D0')):
    """Fiorellini bianchi, rosa e lilla fra il muschio."""
    V = random.Random(seed*13+9); o = getattr(mb, 't', None); mb.t = None
    for i in range(k):
        p = at(V.uniform(s0, s1), z+V.uniform(.06, .30), V.uniform(-.35, d)); c = hx(cols[V.randrange(len(cols))]); r = V.uniform(.030, .050)*L3(1, 1.5, 2.4); a0 = V.uniform(0, 6)
        if C.lod == 2 or C.lod and i % 2: continue
        n = L3(5, 4, 3); q = [p+Vector((math.cos(a0+j*6.283/n)*r, -.02, math.sin(a0+j*6.283/n)*r*.9)) for j in range(n)]; mb.add(q, [tuple(range(n))], [uv(PLASTER, .5, .5)]*n, [c]*n, smooth=False)
        if C.lod == 0: blade(mb, V, p-Vector((0, 0, .16)), .16, .014, .1, 0, 0, .7)
    mb.t = o


def _muri_foot(mb, at, x0, x1, k, seed):
    """Sassi caduti e ciuffi: il piede non finisce mai con una riga."""
    V = random.Random(seed*3+2)
    for _ in range(k if C.lod < 2 else k//2):
        s, r = V.uniform(x0, x1), V.uniform(.14, .34); S = random.Random(V.randrange(1 << 30)); p = at(s, 0, V.uniform(.10, .42)); b = V.random()
        if b < .5:
            with tint(mb, S.choice(_MURI_STONE)): chunk(mb, S, (p.x, p.y, .02), (r*1.4, r*1.2, r*.9), True, False)
        else:
            for _ in range(L3(12, 5, 2)): blade(mb, S, (p.x+S.gauss(0, .10), p.y+S.gauss(0, .08), -.05), S.uniform(.16, .44), L3(.026, .05, .12), S.uniform(.2, .8), S.uniform(0, 6.28), S.choice((0, 1, 3)), .7)


def _muri_earth(mb, at, x0, x1, H, seed):
    """Terra dietro il coronamento, che scende e si perde sotto il terreno del ripiano anche quando il modulo sporge o sta piu' in alto."""
    k0 = len(mb.v); n = L3(8, 4, 2); o = getattr(mb, 't', None); mb.t = None; vs, us, cs = [], [], []; rows = ((.05, 0.), (.95, .06), (1.55, .50))
    for i in range(n+1):
        for y, dz in rows: x = lerp(x0, x1, i/n); vs.append(Vector((x, y, H-dz+.04*n3((x*2, y*2, seed), 1.)))); us.append(uv(PLASTER, tri_wave(x/1.3), tri_wave(y/.9))); n_ = .5+.5*n3((x*1.6, y*2.3, seed+5), 1.); cs.append((lerp(.24, .36, n_), lerp(.31, .42, n_), lerp(.09, .12, n_)))
    mb.add(vs, [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(n) for j in range(2)], us, cs); mb.t = o; _muri_bend(mb, k0, at)


def _muri_straight(seed, moss, H=3., bow=.10, ledges=(), flowers=(), foot=5):
    """Tratto di 3 m. moss = [(da, a, lunghezza della lingua)] sul ciglio; ledges = [(da, a, quota, lunghezza)] mensole a mezza altezza."""
    def go(_):
        mb = MB(); at = _muri_flat(-1.65, 1.65, bow, seed); es_anchor(mb, random.Random(1), (0, .3, 0))
        _muri_face(mb, at, -1.65, 1.65, H-.05, seed); [_muri_head(mb, 1.65*sg, H-.05, sg, seed+sg) for sg in (-1, 1)]
        _muri_cope(mb, at, -1.65, 1.65, H, seed, [m[:2] for m in moss]); _muri_earth(mb, at, -1.65, 1.65, H, seed)
        for i, (a, b, l) in enumerate(moss): _muri_moss(mb, at, a, b, H, l, seed*10+i)
        for i, (a, b, z, l) in enumerate(ledges): _muri_moss(mb, at, a, b, z, l, seed*10+i+50, back=0., rise=.05, thick=.16, blades=.8)
        for a, b, k in flowers: _muri_flowers(mb, at, a, b, H, k, seed)
        _muri_foot(mb, at, -1.4, 1.4, foot, seed); return mb, [((-1.5, -.06, -.55), (1.5, .55, H))]
    return go


def _muri_ramp(seed, moss, H=3., rise=3.25/7.8, flowers=()):
    """Parapetto di pietra lungo una scala: sale con i gradini verso +X, coperto di muschio a tratti; copre la sponda di terra della scala."""
    def go(_):
        mb = MB(); flat = _muri_flat(-1.65, 1.65, .05, seed); es_anchor(mb, random.Random(1), (0, .3, 0))

        def at(s, z, d): v = flat(s, z, d); v.z += s*rise; return v
        k0 = len(mb.v); _muri_face(mb, lambda s, z, d: Vector((s, -d, z)), -1.65, 1.65, H-.05, seed)
        for i in range(k0, len(mb.v)): v = mb.v[i]; mb.v[i] = at(v.x, v.z if v.z > 0 else v.z*2.2, -v.y)                      # il piede scende di piu': sotto c'e' un modulo in piano
        [_muri_head(mb, 1.65*sg, H-.05+1.65*sg*rise, sg, seed+sg) for sg in (-1, 1)]; _muri_cope(mb, at, -1.65, 1.65, H, seed, [m[:2] for m in moss], .62)
        for i, (a, b, l) in enumerate(moss): _muri_moss(mb, at, a, b, H, l, seed*10+i, back=.52)
        for a, b, k in flowers: _muri_flowers(mb, at, a, b, H, k, seed)
        V_ = [(x, y, z+x*rise) for z in (-1.1, H+.4) for x, y in ((-1.6, .04), (1.6, .04), (1.6, .55), (-1.6, .55))]
        return mb, [('mesh', V_, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])]
    return go


def _muri_tower(seed, moss, H=3., half=1.55, out=1.15, ledges=(), flowers=(), foot=6, tall=(.40, .66)):
    """Bastione tondo, un piccolo torrione che regge l'angolo o spezza un muro lungo: in cima terra, muschio e fiori."""
    def go(_):
        mb = MB(); at, L = _muri_round(half, out, seed); a, b = -L/2, L/2; es_anchor(mb, random.Random(1), (0, .3, 0))
        _muri_face(mb, at, a, b, H-.05, seed, tall); _muri_cope(mb, at, a, b, H, seed, [(p*L/2, q*L/2) for p, q, _ in moss])
        n = L3(14, 9, 6); rim = [at(lerp(a, b, i/n), H, -.10) for i in range(n+1)]; o = getattr(mb, 't', None); mb.t = None
        ring = [Vector((p.x, p.y, H-.02)) for p in rim]; c = Vector((0, .15, H+.07)); far = [Vector((half*.95, 1.25, H-.30)), Vector((-half*.95, 1.25, H-.30))]; ring += far
        mb.add([c]+ring, [(0, 1+i, 1+(i+1) % len(ring)) for i in range(len(ring))], [uv(PLASTER, tri_wave(p.x/1.3), tri_wave(p.y/.9)) for p in [c]+ring], [(.34, .41, .12)]+[(.21, .27, .08)]*len(ring)); mb.t = o
        for i, (p, q, l) in enumerate(moss): _muri_moss(mb, at, p*L/2, q*L/2, H, l, seed*10+i, back=.75)
        for i, (p, q, z, l) in enumerate(ledges): _muri_moss(mb, at, p*L/2, q*L/2, z, l, seed*10+i+50, back=0., rise=.05, thick=.16, blades=.8)
        for p, q, k in flowers: _muri_flowers(mb, at, p*L/2, q*L/2, H, k, seed)
        _muri_foot(mb, at, a*.9, b*.9, foot, seed)
        m = 6; P_ = [at(lerp(a, b, i/m), 0, 0) for i in range(m+1)]+[Vector((half, .6, 0)), Vector((-half, .6, 0))]; k = len(P_)
        V_ = [(p.x, p.y, z) for z in (-.55, H) for p in P_]; F = [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
        return mb, [('mesh', V_, F)]
    return go


def _muri_crag(_):
    """Roccia viva che esce dal pendio al posto del muro: due spalle a lastre verticali, muschio sulle cenge, massi al piede."""
    global _EREM_ROCK
    mb = MB(); old = _EREM_ROCK; _EREM_ROCK = _MURI_ROCK; S, R = el_rng('mountain_retain_300_crag'); es_anchor(mb, R, (0, .3, 0))
    _erem_crag(mb, S, [(-.7, -.55, .55, 1.75, 1.45), (.7, -.60, .60, 1.55, 1.30), (2.1, -.66, .72, 1.30, 1.10), (3.15, -.70, .82, 1.02, .92)], 4.1, 34, 13, moss=.60)
    _erem_crag(mb, S, [(-.7, 1.00, .55, 1.15, 1.10), (.9, 1.02, .62, 1.05, .98), (2.0, 1.00, .72, .92, .85), (2.62, .98, .80, .74, .70)], 7.3, 26, 11, moss=.60)
    _EREM_ROCK = old
    _muri_moss(mb, lambda s, z, d: Vector((s, .35-d, z)), -1.35, -.15, 3.22, .75, 71, back=.8); _muri_moss(mb, lambda s, z, d: Vector((s, .28-d, z)), .55, 1.45, 2.72, .5, 72, back=.7)
    _muri_moss(mb, lambda s, z, d: Vector((s, -.42-d, z)), -.2, .75, 1.15, .45, 73, back=.4)
    _muri_flowers(mb, lambda s, z, d: Vector((s, .1-d, z)), -.2, .7, 1.12, 9, 71)
    for x, y, r in ((-1.75, -.62, .42), (.15, -.92, .50), (1.75, -.45, .38)): el_rock(mb, S, (x, y, .02), (r, r*.85, r*.75), S.uniform(0, 180), moss=.5)
    return mb, [((-2.0, -.35, -.7), (.5, 1.3, 3.0)), ((.5, -.15, -.7), (2.0, 1.2, 2.5))]


_MURI = dict(
    mountain_retain_300_straight=_muri_straight(11, ((-1.78, .15, 1.10), (.92, 1.72, .35)), ledges=((.25, .95, 1.45, .40),), flowers=((-1.2, -.3, 9),), bow=.14),
    mountain_retain_300_b=_muri_straight(23, ((-1.70, -1.02, .30), (.55, 1.78, .55)), ledges=((-1.15, -.45, 1.75, .35),), bow=.06),
    mountain_retain_300_c=_muri_straight(37, ((-1.0, 1.75, 1.45),), bow=.18, flowers=((-.4, 1.1, 8),)),
    mountain_retain_300_round=_muri_tower(41, ((-.92, -.38, .8), (-.12, .62, 1.3), (.78, 1.0, .4)), ledges=((-.42, -.12, 1.35, .5),), flowers=((-.6, .5, 14),)),
    mountain_retain_300_ramp=_muri_ramp(61, ((-1.78, -.15, .60), (.40, 1.75, .85)), flowers=((-1.4, -.3, 6),)),
    mountain_retain_300_crag=_muri_crag)
LATE.update({n_: weathered(f_, moss=1.25) for n_, f_ in _MURI.items()}); BARE.update(_MURI)
