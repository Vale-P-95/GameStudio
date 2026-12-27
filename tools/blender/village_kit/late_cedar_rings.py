# Cedar Deep, villaggio dei boscaioli: anelli, chiocciole e casa tonda per i due cedri cresciuti (tronco di raggio 4,55 m), dalla tavola 02-cedar-boscaioli.
# Prefisso _cg_. Origine sull'asse del tronco (la casa: al centro della casa, tronco in +Y a 7,6 m). La corteccia ha solchi di 25 cm: legni e mensole entrano fino a CG_IN.
# Montaggio come nella tavola: stesso yaw per anello e chiocciola; la casa sta sul varco -X dell'anello "_house", dove il parapetto si apre sulla balconata. Chi sale arriva a +X.
CG_T, CG_IN, CG_R0, CG_R1, CG_RAIL = 4.55, 4.24, 4.75, 6.65, 6.48
CG_H0, CG_H1, CG_WELL = -52, -4, 5.97                                                               # botola: angoli e bordo esterno del pozzo (oltre c'e' una striscia di piano che regge il parapetto)
CG_SR = 5.9                                                                                        # raggio esterno dei gradini
CG_HOUSE, CG_HR, CG_HB = 7.6, 3.1, 4.9                                                             # distanza della casa dall'asse, raggio del muro, raggio della balconata
CG_OPEN = 41.5                                                                                     # mezza apertura del parapetto dell'anello verso la casa
CG_WOOD = ('#D69A5C', '#E2AC70', '#C68A4E', '#DA9450'); CG_BEAM, CG_POLE = '#DE9250', '#DC9E5E'          # travi e pali: cedro dorato come nella tavola, non rosso
CG_CUT = (1.25, 1.18, 1.05)                                                                          # teste tagliate: legno chiaro


def _cg_sub(R): return random.Random(R.randrange(1 << 30))


def _cg_grid_col(A, RR, solid, z0, z1):
    """Collisione di un piano ad anello come superficie unica: celle polari (angoli A, raggi RR), pareti solo dove il piano finisce."""
    na, nr = len(A), len(RR); full = abs(A[-1]-A[0]-360) < 1e-6; V = [tuple(polar(r, a, z)) for a in A for r in RR for z in (z0, z1)]; ix = lambda i, j, t: ((i % (na-1) if full else i)*nr+j)*2+t; F = []
    ok = lambda i, j: 0 <= j < nr-1 and (full or 0 <= i < na-1) and solid((A[i % (na-1)]+A[i % (na-1)+1])/2, (RR[j]+RR[j+1])/2)
    for i in range(na-1):
        for j in range(nr-1):
            if not ok(i, j): continue
            a, b, c, d = (i, j), (i, j+1), (i+1, j+1), (i+1, j); F += [tuple(ix(*p, 1) for p in (a, b, c, d)), tuple(ix(*p, 0) for p in (d, c, b, a))]
            for (p, q), n in (((b, a), (i-1, j)), ((c, b), (i, j+1)), ((d, c), (i+1, j)), ((a, d), (i, j-1))):
                if not ok(*n): F.append((ix(*p, 1), ix(*q, 1), ix(*q, 0), ix(*p, 0)))
    return ('mesh', V, F)


def _cg_rail_col(r, A, h=1.):
    """Scatole di parapetto da palo a palo (None interrompe)."""
    return [((r-.07, -r*math.sin(math.radians(b-a)/2), 0), (r+.07, r*math.sin(math.radians(b-a)/2), h), 'rot', (a+b)/2) for a, b in zip(A, A[1:]) if a is not None and b is not None]


def _cg_limb(mb, R, P_, r0, r1=None, ends=(0, 0), n=None):
    """Legno storto in un pezzo solo lungo i punti P_. Il sorteggio non dipende dal livello: da lontano e' lo stesso legno, con meno lati."""
    P_ = [Vector(p) for p in P_]; r1 = r1 or r0*.9; n = n or L3(9, 5, 3); m = len(P_)-1; Q = _cg_sub(R); sec = [Q.uniform(.86, 1.08) for _ in range(10)]; r = Q.choice(W_PAINT); u0, g, sd = Q.uniform(0, 1), Q.uniform(.86, 1.04), Q.uniform(0, 90); vs, us, cs, s_, run = [], [], [], None, 0.; W_ = sum((b-a).length for a, b in zip(P_, P_[1:]))/2.2; fold = max(1, round(m/max(W_, 1e-6))) if W_ > 1 else 0; u0 *= max(0, 1-W_)      # oltre 2,2 m la vena si specchia, e la piega cade su un giro di vertici
    for i, p in enumerate(P_):
        run += (p-P_[i-1]).length/2.2 if i else 0; d = (P_[min(m, i+1)]-P_[max(0, i-1)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else (Vector((0, 0, 1))-d*d.z if abs(d.z) < .9 else d.orthogonal()).normalized(); t = d.cross(s_); rr = lerp(r0, r1, i/m)*(1+.12*n3((run*3, sd, 0), 1.))*L3(1, 1.03, 1.14)
        for k in range(n+1): a = 2*math.pi*(k % n)/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr*(sec[k % n] if C.lod < 2 else 1)); us.append(uv(r, tri_wave(i/fold) if fold else u0+run, .06+.88*tri_wave(2*k/n))); cs.append(g)
    mb.add(vs, [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(m) for k in range(n)], us, cs)
    o = getattr(mb, 't', None); mb.t = None
    for e, on in enumerate(ends):                                                                    # testa tagliata, chiara
        if on: q = vs[e*m*(n+1):e*m*(n+1)+n]; mb.add(q, [tuple(range(n)) if e else tuple(range(n))[::-1]], [uv(ENDS[0], .5+.38*math.cos(2*math.pi*k/n), .5+.38*math.sin(2*math.pi*k/n)) for k in range(n)], [CG_CUT]*n, smooth=False)
    mb.t = o


def _cg_post(mb, R, p, h=1.12, r=.085, down=.32, tie=None):
    """Palo storto: piede sotto il piano, testa tagliata."""
    Q = _cg_sub(R); up = Vector((0, 0, 1)); j = lambda k: Vector((Q.uniform(-k, k), Q.uniform(-k, k), 0)); P_ = [p-up*down, p+up*(h*.45)+j(.035), p+up*h+j(.05)]
    with tint(mb, CG_POLE): _cg_limb(mb, Q, P_[::2] if C.lod else P_, r*1.05, r*.88, (0, 1))
    if tie: wrap(mb, p.x, p.y, p.z+tie, r*1.12, 2)


def _cg_deck(mb, R, r0, r1, a0=0, a1=360, z=0., wide=.30, under=True):
    """Assi radiali larghe, le stesse in tutti i livelli: cambia solo quante facce hanno. under = si vede da sotto."""
    n = max(1, round(math.radians(a1-a0)*r1/wide)); d = (a1-a0)/n; h = d/2-math.degrees(L3(.011, .006, .0)/r1)
    for i in range(n):
        a = a0+d*(i+.5); e, s_ = R.uniform(-.06, .08), R.uniform(-.03, .05); zt = z+R.uniform(-.008, .008); T = [polar(r0-s_, a-h, zt), polar(r1+e, a-h, zt), polar(r1+e+R.uniform(-.03, .03), a+h, zt), polar(r0-s_, a+h, zt)]; B = [p-Vector((0, 0, .075)) for p in T]; r = R.choice(W_PAINT); u, v, q = R.uniform(0, .3), R.uniform(0, .5), R.uniform(.80, 1.08)
        F = [(0, 1, 2, 3)]+([(7, 6, 5, 4)] if under else [])+([(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in ((0, 1, 2) if C.lod == 0 else (1,))] if C.lod < 2 else [])
        with tint(mb, R.choice(CG_WOOD)): mb.add(T+B, F, [uv(r, u+(j in (1, 2, 5, 6))*(r1-r0)/2.4, v+(j in (2, 3, 6, 7))*.4) for j in range(8)], [q]*4+[q*.86]*4, smooth=False)


def _cg_rail(mb, R, r, A, z=0.):
    """Parapetto rustico: pali storti agli angoli A (None interrompe), corrimano e traverso curvi d'un pezzo, un ritto sottile in mezzo a ogni campata."""
    up = Vector((0, 0, 1)); W = [[]]
    for a in A: W.append([]) if a is None else W[-1].append(a)
    for run in W:
        if len(run) < 2: continue
        Q = _cg_sub(R); H_, M_ = [], []
        for i, a in enumerate(run):
            _cg_post(mb, Q, polar(r, a, z), 1.10+Q.uniform(-.03, .07), .072, .30); H_.append(polar(r+Q.uniform(-.02, .02), a, z+.98+Q.uniform(-.03, .03))); M_.append(polar(r+Q.uniform(-.02, .02), a, z+.48+Q.uniform(-.05, .05)))
            if i+1 < len(run):
                m = (a+run[i+1])/2; h = polar(r+Q.uniform(-.01, .03), m, z+.97+Q.uniform(-.035, .015)); l = polar(r+Q.uniform(-.01, .03), m, z+.47+Q.uniform(-.04, .02)); b = polar(r, m+Q.uniform(-.5, .5), z-.06)
                with tint(mb, CG_POLE): _cg_limb(mb, Q, [b, h], .040, .034)
                H_ += [h]*(C.lod < 2); M_ += [l]*(C.lod < 2)
        for P_, rr in ((H_, .062), (M_, .042)):
            P_ = [P_[0]+(P_[0]-P_[1]).normalized()*.16]+P_+[P_[-1]+(P_[-1]-P_[-2]).normalized()*.16]
            with tint(mb, CG_POLE): _cg_limb(mb, Q, P_, rr, rr*.94, (1, 1))


def _cg_knee(mb, R, a, zf, r1, z1, rr=(.17, .13), c=0., pad=.80, far=4):
    """Mensola curva: esce dal tronco (asse in y = c) all'angolo a e quota zf, da un ceppo addossato alla corteccia, e si piega verso l'esterno fino a (r1, z1), sotto la trave che regge."""
    o = Vector((0, c, 0)); A_, B_ = polar(CG_IN-.40, a, zf-.30), polar(r1, a, z1); K_ = polar(lerp(CG_T, r1, .26), a, lerp(zf, z1, .60)); k = L3(8, 4, far-1); P_ = [o+A_*(1-t)**2+K_*2*t*(1-t)+B_*t*t for t in (i/k for i in range(k+1))]; Q = _cg_sub(R)
    _cg_limb(mb, Q, P_, rr[0], rr[1], n=L3(10, 6, far))
    if pad: p = o+polar(CG_T+.02, a, zf+.05); _cg_limb(mb, Q, [p-Vector((0, 0, pad*.55)), p+Vector((0, 0, pad*.45))], rr[0]*1.05, rr[0]*.95, (1, 1), n=L3(10, 6, far))


def _cg_moss(mb, R, f, k, w):
    """Cuscini di muschio col loro ciuffo lungo una linea f(t): stesso numero, posto e tinta in tutti i livelli."""
    for i in range(k):
        Q = _cg_sub(R); p = f((i+Q.uniform(.1, .9))/k); q = Q.uniform(*w); cushion(mb, Q, p-Vector((0, 0, q*.12)), q, Q.choice(('#A6A03C', '#B4A848', '#948F34'))); blade(mb, Q, (p.x, p.y, p.z), Q.uniform(.08, .16), L3(.022, .026, .03), Q.uniform(.4, 1.2), Q.uniform(0, 6.28), 1, .85)


def _cg_barrel(mb, R, r, h):
    if C.lod < 2: barrel(mb, R, r, h)
    else: lathe(mb, [(r*.82, 0, .7), (r, h*.3, .9), (r*1.10, h*.5, 1), (r, h*.7, .95), (r*.86, h, 1)], WOODS[1], n=6, rep=3); lathe(mb, [(r*.86, h, .8), (0, h*.96, .35)], WOODS[1], n=6)


def _cg_ring(house=None):
    def go(R):
        """Passerella ad anello con botola fra -52 e -4 gradi: piano da 4,75 a 6,65 m, varchi di 2 m a +X e -X. house = angolo a cui sta la casa tonda: li' il parapetto si apre sulla balconata."""
        mb = MB(); up = Vector((0, 0, 1)); near = lambda a, c, h: abs((a-c+180) % 360-180) < h; h0, h1, hc = CG_H0, CG_H1, house or 180
        [_cg_deck(mb, _cg_sub(R), CG_IN, CG_R1, a, b, 0, .46) for a, b in (((h1, hc-34), (hc+34, h0+360)) if house else ((h1, h0+360),))]; _cg_deck(mb, _cg_sub(R), CG_WELL, CG_R1, h0, h1, 0, .46)
        g = 9.; m = 8; side = lambda s: [s+g+(180-2*g)*i/m for i in range(m+1)]                       # pali: 9 per lato, il varco e' largo 2 m
        if house: up_, dn = [a for a in side(0) if a < hc-CG_OPEN-7]+[hc-CG_OPEN], [hc+CG_OPEN]+[a for a in side(180) if a > hc+CG_OPEN+7]
        else: up_, dn = side(0), side(180)
        J = [a for a in (side(0)+side(180) if house else up_+dn) if not (h0-3 < (a+180) % 360-180 < h1+2) and not (house and near(a, hc, 40))]
        with tint(mb, CG_BEAM):
            Q = _cg_sub(R)
            for i, a in enumerate(J):                                                                # una trave infissa nel tronco sotto ogni palo e la sua mensola curva
                _cg_limb(mb, Q, [polar(CG_IN, a, -.22), polar(6.88, a, -.20)], .135, .118, (0, 1))
                s6 = .05*((a+180) % 360-180); zf = max(-2.45, s6+2.32) if -120 < (a+180) % 360-180 < 0 else -2.45     # sotto le mensole passa chi sale: almeno 2,1 m liberi
                S = _cg_sub(Q)
                if zf < -1.05: _cg_knee(mb, S, a, zf, 6.20, -.36, (.150, .115), 0., .62, 3)
            for a in (h0-1.2, h1+1.2): log(mb, Q, polar(CG_IN, a, -.20), polar(6.80, a, -.18), .125, .110, wob=.14)               # travi di testa della botola
            a, b = (hc+30, hc+330) if house else (0, 360); n = round((b-a)/L3(10, 12, 20)); _cg_limb(mb, Q, [polar(6.56, lerp(a, b, i/n), -.155) for i in range(n+1)], .085, .085)      # cerchio di bordo d'un pezzo, sotto le teste delle assi
            for i in range(4): log(mb, Q, polar(CG_WELL+.05, h0+12*i, -.13), polar(CG_WELL+.05, h0+12*(i+1), -.13), .075, wob=.12, seg=1, ends=(0, 0))      # bordo del pozzo
        Q = _cg_sub(R); _cg_rail(mb, Q, CG_RAIL, [*up_, None, *dn])
        for a in (g, 360-g) if house else (g, 180-g, 180+g, 360-g): _cg_post(mb, Q, polar(CG_RAIL+.02, a), 1.55, .125, .42, 1.0)
        # parapetto del pozzo: testa a -53 gradi e guardia dello spigolo verso il varco
        P_ = [polar(r, h0-1.2) for r in (4.95, 5.70, CG_RAIL)]; G_ = [polar(CG_WELL+.06, h1-.2), polar(CG_WELL+.06, -g)]
        for p in P_[:2]+G_: _cg_post(mb, Q, p, 1.12, .078, .30)
        for K in (P_, G_+[polar(CG_RAIL, -g)]):
            with tint(mb, CG_POLE): [log(mb, Q, p+up*h, q+up*h, rr, wob=.14, seg=1, ends=(0, 0)) for p, q in zip(K, K[1:]) for h, rr in ((1., .052), (.5, .040))]
        Q = _cg_sub(R); p = polar(5.12, min(112, hc-50))
        with put(mb, p.x, p.y, 0): _cg_barrel(mb, Q, .28, .68)
        a = [q for q in dn if q > 235][0]; p = polar(CG_RAIL, a); _cg_post(mb, R, p, 2.3, .095, .35); q = polar(CG_RAIL-.55, a)      # lampione: palo alto del parapetto col braccio verso il piano
        with tint(mb, CG_BEAM): log(mb, R, p+up*2.16, q+up*2.22, .050, wob=.1, seg=1); log(mb, R, p+up*1.76, p.lerp(q, .6)+up*2.17, .036, wob=.1, seg=1)
        q = polar(CG_RAIL-.45, a); lantern(mb, R, q.x, q.y, 1.98)
        _cg_moss(mb, _cg_sub(R), lambda t: polar(6.60, lerp(12, hc-46 if house else 168, t), .01), 5, (.08, .15)); _cg_moss(mb, _cg_sub(R), lambda t: polar(4.80, lerp(h1+8, hc-38 if house else h0+352, t), .01), 5, (.09, .18))
        A = [h0, -40, -28, -16, h1, -.5]+[360*i/40 for i in range(1, 34)]+[360+h0]
        free = lambda a, r: not (h0 < (a+180) % 360-180 < -.5 and r < CG_WELL)
        return mb, [_cg_grid_col(A, (4.4, CG_WELL-.02, 6.67), free, -.35, 0)]+_cg_rail_col(CG_RAIL, [*up_, None, *dn])+[((4.5, -.07, 0), (6.5, .07, 1.), 'rot', h0-1.2), ((5.96, -.27, 0), (6.10, .27, 1.), 'rot', (h1-g)/2), ((6.0, -.07, 0), (6.5, .07, 1.), 'rot', -g)]
    return go


def _cg_spiral(H, deg):
    def go(R):
        """Chiocciola attorno al tronco: sale H metri in deg gradi e arriva a +X. Ogni gradino poggia su un piolo infisso nel tronco; una saetta ogni tre."""
        mb = MB(); up = Vector((0, 0, 1)); a0 = -deg; n = round(H/.2); da = deg/n; at = lambda i: (a0+da*(i+.5), H*(i+1)/n); Q = _cg_sub(R)
        for i in range(n-1):                                                                          # l'ultima alzata e' il piano dell'anello: niente doppione che sfarfalla
            a, z = at(i); g = da*Q.uniform(.55, .60); e = Q.uniform(-.05, .05); tw = Q.uniform(-.5, .5); z += Q.uniform(-.010, .006); T = [polar(CG_IN, a-g*1.1, z), polar(CG_SR+e, a-g+tw, z), polar(CG_SR+e+Q.uniform(-.03, .03), a+g+tw, z), polar(CG_IN, a+g*1.1, z)]; B = [p-up*.105 for p in T]
            r, q, u = Q.choice(W_PAINT), Q.uniform(.80, 1.10), Q.uniform(0, .3); us = [uv(r, u+(j in (1, 2, 5, 6))*.68, .1+(j in (2, 3, 6, 7))*.4) for j in range(8)]
            with tint(mb, Q.choice(CG_WOOD)): mb.add(T+B, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in L3((0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2))], us, [q]*4+[q*.80]*4, smooth=False)      # da lontano manca solo la testa dentro il tronco
            S = _cg_sub(Q)
            with tint(mb, CG_BEAM):
                _cg_limb(mb, S, [polar(CG_IN, a, z-.20), polar(5.74, a+tw*.8, z-.165)], .078, .064, (C.lod < 2, C.lod < 2))
                if i % 4 == 1: _cg_limb(mb, S, [polar(CG_IN, a, z-1.05), polar(5.30, a+tw*.6, z-.22)], .070, .058)
        I = list(range(0, n-4, 3))+[n-2]; P_ = [polar(5.80, at(i)[0], at(i)[1]) for i in I]; L = len(I)//2
        for j, p in enumerate(P_):                                                                    # parapetto: un palo ogni tre gradini, corrimano e traverso
            big = j in (0, len(I)-1); S = _cg_sub(Q); _cg_post(mb, S, p, 1.40 if big else 2.35 if j == L else 1.10, .098 if big or j == L else .066, .24, .98 if big or j == L else None)
            with tint(mb, CG_POLE): [log(mb, S, p+up*h, P_[j+1]+up*h, rr, wob=.14, seg=1, ends=(0, 0)) for h, rr in ((1.0, .054), (.52, .036))] if j+1 < len(P_) else None
        p = P_[L]; d = Vector((p.x, p.y, 0)).normalized()                                             # lanterna su un braccio che sporge fuori dalla scala
        with tint(mb, CG_BEAM): log(mb, R, p+up*2.22-d*.12, p+d*.55+up*2.28, .052, .042, wob=.1, seg=1); log(mb, R, p+up*1.80, p+d*.36+up*2.24, .036, wob=.1, seg=1)
        q = p+d*.44; lantern(mb, R, q.x, q.y, p.z+2.02)
        def edge(t): i = min(n-2, int(t*(n-1))); a, z = at(i); return polar(4.66, a, z)
        _cg_moss(mb, _cg_sub(R), edge, 3 if H < 7 else 4, (.07, .13))
        m = round(deg/2.5); pt = lambda i, r, z: tuple(polar(r, lerp(a0, 0, i/m), H*i/m+z))         # collisione: rampa a elica continua col parapetto in un solo pezzo
        V_ = [pt(i, r, z) for i in range(m+1) for r, z in ((4.40, -.3), (4.40, 0), (5.73, 0), (5.73, 1.), (5.87, 1.), (5.87, -.3))]
        F_ = [(6*i+k, 6*i+(k+1) % 6, 6*i+6+(k+1) % 6, 6*i+6+k) for i in range(m) for k in range(6)]+[(5, 2, 1, 0), (5, 4, 3, 2), (6*m, 6*m+1, 6*m+2, 6*m+5), (6*m+2, 6*m+3, 6*m+4, 6*m+5)]
        return mb, [('mesh', V_, F_), ((4.40, 0, H-.3), (5.73, .5, H), 'rot', 0)]
    return go


def _cg_tube(mb, P_, r, col, cs=1.):
    """Tondino di ferro battuto lungo i punti P_, chiuso ai capi."""
    P_ = [Vector(p) for p in P_]; n = L3(7, 5, 3); m = len(P_)-1; vs = []; s_ = None
    for i, p in enumerate(P_):
        d = (P_[min(m, i+1)]-P_[max(0, i-1)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_); rr = r[i] if isinstance(r, (list, tuple)) else r
        vs += [p+(s_*math.cos(6.28319*k/n)+t*math.sin(6.28319*k/n))*rr for k in range(n)]
    with tint(mb, col): mb.add(vs, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m) for k in range(n)]+[tuple(range(n))[::-1], tuple(range(m*n, m*n+n))], [uv(PLASTER, .45, .5)]*len(vs), [cs*(.7+.4*(k % 2)) for _ in P_ for k in range(n)])


def _cg_box(mb, R, c, size, long=0, rot=None):
    """Asse smussata da vicino; da lontano la stessa asse (stessa vena, stessa tinta) con le sole facce in vista: fronte, sotto e fianchi."""
    Q = _cg_sub(R)
    if C.lod == 0: plank(mb, Q, c, size, rot, long=long, bev=.012); return
    r = Q.choice(WOODS); g = Q.uniform(.80, 1.); u0 = Q.uniform(0, max(0, 1-size[long]/2.1)); a, b, d = (k/2 for k in size); M = Matrix.Translation(Vector(c)) @ (rot or Matrix()); V_ = [M @ Vector((x*a, y*b, z*d)) for y in (-1, 1) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    U = [uv(r, u0+((x if long == 0 else z)+1)*.5*size[long]/2.1, .08+.42*((z if long == 0 else x)+1)) for y in (-1, 1) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mb.add(V_, [(0, 1, 2, 3), (4, 5, 1, 0)]+([(5, 6, 2, 1), (7, 4, 0, 3), (6, 7, 3, 2)] if C.lod == 1 else []), U, [g]*8, smooth=False)


def _cg_board(mb, R, w, z0, z1):
    """Asse verticale di parete larga w, fuori verso -Y: spigoli smussati da vicino, solo la faccia da lontano."""
    Q = _cg_sub(R); r = Q.choice(W_PAINT); g = Q.uniform(.86, 1.04); u0, v0 = Q.uniform(0, max(0, 1-(z1-z0)/2.1)), Q.uniform(0, .15); a = w/2-.004; e = Q.uniform(-.006, .008)
    X = L3([(-a, .02, .5), (-a, -.016, .62), (-a+.016, -.034-e, 1), (a-.016, -.034-e, 1), (a, -.016, .62), (a, .02, .5)], [(-a, .02, .5), (-a, -.034-e, .97), (a, -.034-e, .97), (a, .02, .5)], [(-a-.004, -.034-e, .95), (a+.004, -.034-e, .95)]); n = len(X)
    mb.add([(x, y, z) for z in (z0, z1) for x, y, _ in X], [(i, i+1, n+i+1, n+i) for i in range(n-1)], [uv(r, u0+k*(z1-z0)/2.1, v0+.8*(x/w+.5)) for k in (0, 1) for x, _, _ in X], [g*q*k for k in (.90, 1.) for _, _, q in X], smooth=False)


def _cg_window(mb, R, w, h):
    """Finestra grande accesa della tavola: telaio grosso, vetri caldi, un rombo di listelli per battente, davanzale spesso. Muro a y = 0, fuori verso -Y. Disegno uguale in tutti i livelli."""
    nx, nz = L3(6, 4, 2), L3(4, 3, 2); o = getattr(mb, 't', None); mb.t = None; g_ = lambda x, z: math.exp(-((x/w)**2*2.6+(z/h-.40)**2*1.8)); V_ = [(lerp(-w/2, w/2, i/nx), .012, h*j/nz) for i in range(nx+1) for j in range(nz+1)]; G = [g_(x, z) for x, _, z in V_]
    mb.add(V_, [(i*(nz+1)+j, (i+1)*(nz+1)+j, (i+1)*(nz+1)+j+1, i*(nz+1)+j+1) for i in range(nx) for j in range(nz)], [uv(LITC, g, .5) for g in G], [tuple(lerp(a, b, g) for a, b in zip((.86, .36, .07), (1.20, .80, .30))) for g in G]); mb.t = o
    with tint(mb, '#D08444'):
        s_ = w/2
        for x0, x1 in ((-s_, 0), (0, s_)):
            for a, b, y in ((0, h, -.004), (h, 0, -.016)):
                d = Vector((x1-x0, 0, b-a)); n = Vector((-d.z, 0, d.x)).normalized()*.019; p, q = Vector((x0, y, a)), Vector((x1, y, b))
                if C.lod == 0: _cg_box(mb, R, (p+q)/2, (d.length, .024, .038), 0, Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'))
                else: _cg_sub(R); mb.add([p-n, q-n, q+n, p+n], [(0, 1, 2, 3)], [uv(W_PAINT[0], u, v) for u, v in ((0, .3), (.4, .3), (.4, .4), (0, .4))], [.9]*4, smooth=False)
        _cg_box(mb, R, (0, -.025, h/2), (.075, .05, h), 2)
    with tint(mb, '#D07A3C'):
        for sg in (-1, 1): _cg_box(mb, R, (sg*(w/2+.075), -.045, h/2), (.17, .13, h+.02), 2)
        _cg_box(mb, R, (0, -.06, h+.085), (w+.36, .16, .17)); _cg_box(mb, R, (0, -.10, -.055), (w+.38, .25, .10))


CG_EAVE, CG_ZE, CG_TIP = 4.5, 2.05, 6.35                                                           # tetto: raggio e quota di gronda, quota della punta delle scandole
def _cg_roof(v, o=0.):
    """Profilo del cono: quasi dritto come nella tavola, appena svasato in gronda. v da 0 a 1, o = quanto sopra la falda."""
    f = lambda v: (lerp(CG_EAVE, .10, v), CG_ZE+(CG_TIP-CG_ZE)*(.68*v+.32*v*v)); a, b = f(v-.01), f(v+.01); dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); r, z = f(v); return r+dz/l*o, z-dx/l*o


def _cg_shingles(mb, R, skip):
    """Otto corsi di scandole larghe e consumate, le stesse in tutti i livelli: bordo basso irregolare e in ombra, tinta oro che inverdisce dove il rumore dice muschio."""
    K = 8; sd = R.uniform(0, 60); md = hx('#8E8A2E'); mix = lambda a, b, t: tuple(lerp(x, y, t) for x, y in zip(a, b)); wet = lambda a, v: .62*n3((math.cos(math.radians(a))*1.9, math.sin(math.radians(a))*1.9, v*3.2+sd), 1.)+.30*n3((math.cos(math.radians(a))*5, math.sin(math.radians(a))*5, v*8+sd), 1.); o_ = getattr(mb, 't', None); mb.t = None
    S_, T_ = L3(((-1, -.02), (-.55, 0), (.5, 0), (1, -.02)), ((-1, 0), (1, 0)), ((-1, 0), (1, 0))), L3((0, .45, 1), (0, 1), (0, 1))
    for k in range(K):
        v0, v1 = max(0, k/K-(.030 if k else 0)), min(.985, (k+1)/K+.012); r0 = _cg_roof(v0)[0]; m = max(6, round(2*math.pi*r0/.60)); X = [_cg_sub(R) for _ in range(m)]; cut_ = [360*(i+.5*(k % 2)+q.uniform(-.17, .17))/m for i, q in enumerate(X)]
        for i in range(m):
            Q = X[i]; a0, a1 = cut_[i], cut_[i+1] if i+1 < m else cut_[0]+360; a = (a0+a1)/2; h = (a1-a0)/2*L3(.968, .980, 1.0); lo = v0-Q.uniform(0, .030)*(1 if k else .8); lift = Q.uniform(.090, .150); tw = Q.uniform(-1., 1.); jg = [Q.uniform(-.010, .010) for _ in range(4)]; t_ = Q.uniform(.055, .085)
            w = wet(a, v0); mo = min(1, max(0, (w+.06)/.20)); sh = Q.uniform(.80, 1.14); rg = Q.choice(W_PAINT); u0, vv = Q.uniform(0, .5), Q.uniform(0, .4); base = mix(hx(Q.choice(('#C0944A', '#AC8440', '#CEA65C', '#9C7C3E', '#B88A42'))), md, .85*mo+.05)
            if skip(polar(r0, a)): continue
            pt = lambda s_, t, o=0., j=0.: polar(*(lambda rz, aa: (rz[0]/math.cos(math.radians(aa-a)), aa, rz[1]))(_cg_roof(lerp(lo-j, v1, t), lerp(lift, .030, t)+o), a+s_*h+tw*(1-t))); n = len(S_)
            vs = [pt(s_, t, 0, (j+jg[x])*(t == 0)*(C.lod == 0)) for t in T_ for x, (s_, j) in enumerate(S_)]+[pt(s_, 0, -t_, (j+jg[x])*(C.lod == 0)) for x, (s_, j) in enumerate(S_)]; b = len(T_)*n; e = (len(T_)-1)*n
            F = [(y*n+x, y*n+x+1, (y+1)*n+x+1, (y+1)*n+x) for y in range(len(T_)-1) for x in range(n-1)]+[(b+x, b+x+1, x+1, x) for x in range(n-1)]+([(b, 0, e), (n-1, b+n-1, e+n-1)] if C.lod < 2 else [])
            sd_ = lambda t: lerp(1.06, .60, t); mb.add(vs, F, [uv(rg, u0+t*.4, vv+.25*(s_+1)) for t in T_ for s_, _ in S_]+[uv(rg, u0+.05, vv+.25*(s_+1)) for s_, _ in S_], [tuple(c*sh*sd_(t) for c in base) for t in T_ for _ in S_]+[tuple(c*sh*.40 for c in base)]*n, smooth=False)
    Q = _cg_sub(R); L_ = 6.1                                                                         # cuscini di muschio: in gronda pendono oltre il bordo, sulla falda stanno sul gradino fra due corsi
    for i in range(25):
        eave = i < 11; q = _cg_sub(Q); a0 = (360*(i+q.uniform(.1, .9))/11 if eave else q.uniform(0, 360)); v0 = .012 if eave else q.choice((1, 1, 2, 2, 3, 3, 4, 5, 6, 7))/K-.015; rr = _cg_roof(v0)[0]
        def at(x, y):
            v = v0+y/L_; p, p1 = _cg_roof(max(0, v), .105), _cg_roof(max(0, v), 1.105); a = a0+math.degrees(x/rr); P, N = polar(p[0], a, p[1]), polar(p1[0]-p[0], a, p1[1]-p[1])
            if v < 0: P += polar(min(.09, -v*L_*.6), a, max(-.15, v*L_*.6)); N = (N+polar(.9, a)).normalized()
            return P, N
        s_ = q.uniform(.40, .80) if eave else q.uniform(.32, .68)*min(1, .40+.25*rr); y = q.uniform(.20, .34)
        if skip(polar(rr, a0)): continue
        i0 = len(mb.v); roof_moss(mb, q, at, 0, 0, s_, y, .10 if eave else .08); mb.c[i0:] = [(min(1.3, c[0]*1.45), c[1]*1.02, c[2]*.60) for c in mb.c[i0:]]      # muschio dorato, non verde prato
    mb.t = o_


def forest_great_ring_house(R):
    """Casa tonda appesa al fianco del cedro: muro di raggio 3,1 m, balconata di 4,9 m, tetto a cono svasato. Quota 0 = piano dell'anello; la balconata gli sta sopra di 2 cm."""
    mb = MB(); up = Vector((0, 0, 1)); r, rd, H, T, Z0 = CG_HR, CG_HB, 2.4, CG_HOUSE, .022; dist = lambda p: math.hypot(p.x, p.y-T); foot = lambda x, z: Vector((x, T-math.sqrt(CG_IN**2-x*x), z))
    def reach(a, q, lim=CG_IN):
        while dist(polar(q, a)) < lim: q -= .04
        return q
    def soffit(Q):                                                                                    # sotto: tavole larghe da parte a parte, a scalino l'una sull'altra, appoggiate di traverso alle travi
        h = .44; y = -rd+.02
        while y < 4.25:
            q = _cg_sub(Q); y1 = min(4.3, y+h); r_ = q.choice(W_PAINT); g = q.uniform(.80, 1.04); v0 = q.uniform(0, .2); col = q.choice(('#D08A46', '#C07A3A', '#DC9A56', '#B87236'))
            xo = [math.sqrt(max(0, (rd-.02)**2-t*t)) for t in (y, y1)]; xi = [math.sqrt(max(0, CG_IN**2-(T-t)**2)) for t in (y, y1)]
            for sg in ((-1, 1) if max(xi) > 0 else (0,)):
                a, b = ((-xo[0], xo[0]), (-xo[1], xo[1])) if not sg else [tuple(sorted((sg*i_, sg*o_))) for i_, o_ in zip(xi, xo)]; k = L3(max(1, math.ceil((a[1]-a[0])/2.1)), max(1, math.ceil((a[1]-a[0])/2.1)), 1); vs, us, cs = [], [], []
                for i in range(k+1):
                    for (p0, p1), yy, z, vv, c in ((a, y, -.060, .06, .45), (a, y, -.092, .08, .80), (b, y1, -.062, .90, .98)): x = lerp(p0, p1, i/k); vs.append((x, yy, z)); us.append(uv(r_, tri_wave(i+(sg > 0)), v0+.8*vv)); cs.append(g*c)
                with tint(mb, col): mb.add(vs, [(3*i+m_, 3*i+1+m_, 3*i+4+m_, 3*i+3+m_) for i in range(k) for m_ in ((0, 1) if C.lod < 2 else (1,))], us, cs, smooth=False)
            y += h
    n = 72; Q = _cg_sub(R)                                                                            # ---- piano: assi a ventaglio tagliate sul tronco, pavimento della casa, tavolato sotto
    for i in range(n):
        a = 360*(i+.5)/n; q = reach(a, rd); S = _cg_sub(Q)
        if q-r > .06: _cg_deck(mb, S, r-.12, q, 360*i/n, 360*(i+1)/n, Z0, 9, False)
    with tint(mb, '#6E4E34'): mb.add([polar(r-.05, 30*i, -.012) for i in range(12)], [tuple(range(12))], [uv(W_PAINT[1], .5+.4*math.cos(i*.5236), .5+.4*math.sin(i*.5236)) for i in range(12)], [.7]*12, smooth=False)
    soffit(_cg_sub(R)); Q = _cg_sub(R); FAN = ((0, -5.0), (13, -4.7), (-13, -4.7), (26, -4.0), (-26, -4.0), (35, -3.2), (-35, -3.2)); c_ = Vector((0, T, 0)); ray = lambda f, t, z: c_+polar(t, f-90, z); rim = lambda f: T*math.cos(math.radians(f))+math.sqrt(rd**2-(T*math.sin(math.radians(f)))**2); tip = lambda f: rim(f)-1.25
    with tint(mb, CG_BEAM):                                                                             # ---- sette travi a ventaglio dal tronco al bordo, ognuna sulla sua mensola curva; una banchina passa sulle teste delle mensole
        for f, zf in FAN:
            S = _cg_sub(Q); cr = f == 13; _cg_limb(mb, S, [ray(f, lerp(CG_IN-.1, rim(f)+(.86 if cr else .20), t), -.215-.012*t) for t in L3((0, .25, .5, .75, 1), (0, .5, 1), (0, 1))], .145, .115, (0, 1), n=L3(10, 6, 4))      # la trave dell'argano e' una di queste, piu' lunga
            _cg_knee(mb, S, f-90, zf, tip(f), -.43, (.225, .125), T, .95)
        B_ = [ray(f, tip(f), -.44) for f in (-35, -26, -13, 0, 13, 26, 35)]; B_ = [B_[0]+(B_[0]-B_[1]).normalized()*.55]+B_+[B_[-1]+(B_[-1]-B_[-2]).normalized()*.55]; _cg_limb(mb, Q, B_, .150, .150, (1, 1), n=L3(10, 6, 4))
        a0, a1 = 149, 391; k = L3(28, 20, 14); _cg_limb(mb, Q, [polar(rd-.03, lerp(a0, a1, i/k), -.115) for i in range(k+1)], .095, .095)      # cerchio di bordo
    # ---- muro: assi verticali dorate, montanti, sei finestre grandi accese tutt'intorno (dietro c'e' il tronco), porta
    da, dw, W_ = 270, 21, [(24, 1.22), (336, 1.22), (156, 1.22), (204, 1.22), (300, .98), (240, .98)]; ZT = 2.92; n = 60; hit = lambda a, c, h: abs((a-c+180) % 360-180) < h; Q = _cg_sub(R); vw = len(mb.v)
    for i in range(n):
        a = 360*(i+.5)/n; W = 2*math.pi*r/n; Z = [0]; S = _cg_sub(Q); col = S.choice(('#DE8E44', '#CC7C38', '#E69248', '#C07034', '#DC8A42', '#D08644'))
        if hit(a, da, dw/2+1): Z += [0, 2.05]
        if any(hit(a, c, 11.9) for c, _ in W_): Z += [.74, 1.98]
        Z.append(ZT)
        with on_drum(mb, r, a), tint(mb, col): [_cg_board(mb, S, W, p, q) for p, q in zip(Z[::2], Z[1::2]) if q-p > .05]
    with tint(mb, '#3A2820'): sheet(mb, lambda u, v: polar(r-.42, 360*u, ZT*v), L3(24, 16, 10), 1, PLASTER, .5)      # fondo scuro: niente cielo tra un'asse e l'altra
    PO = (0, 180, 47, 133, 313, 227, 253.5, 286.5, 78, 102); Q = _cg_sub(R)
    with tint(mb, '#D07C40'):
        for a in PO:
            with on_drum(mb, r+.07, a): S = _cg_sub(Q); e = S.uniform(-.03, .03); _cg_limb(mb, S, L3([(0, 0, -.02), (e, -.01, 1.2), (0, 0, H+.10)], [(0, 0, -.02), (e, -.01, 1.2), (0, 0, H+.10)], [(0, 0, -.02), (0, 0, H+.10)]), .105, .092)
        k = L3(24, 18, 14); _cg_limb(mb, Q, [polar(r+.07, 360*i/k, H-.03) for i in range(k+1)], .095, .095); _cg_limb(mb, Q, [polar(r+.05, lerp(da+19, da+341, i/k), .10) for i in range(k+1)], .070, .070)
    # ---- tetto: puntoni di falda in vista sotto la gronda, tavolato, scandole, punta fasciata
    skip = lambda p: dist(p) < 3.5; Q = _cg_sub(R); u0 = lambda u: 90+360*u
    with tint(mb, '#C98C52'):
        for i in range(20):
            a = 18*i+9; S = _cg_sub(Q); p, q = _cg_roof(.34, -.15), _cg_roof(-.006, -.10)
            if dist(polar(q[0], a)) > CG_T-.2: _cg_limb(mb, S, [polar(p[0], a, p[1]), polar(q[0], a+S.uniform(-.6, .6), q[1])], .066, .058, (0, 1))
    with tint(mb, '#C08A50'): sheet(mb, lambda u, v: (lambda q: polar(q[0], u0(u), q[1]))(_cg_roof(lerp(.004, .36, v), -.055)), L3(40, 24, 14), L3(2, 1, 1), W_PAINT[1], .80, lambda u, v: (.1+.35*v, tri_wave(u*10)), flip=True)
    sheet(mb, lambda u, v: (lambda q: polar(q[0], u0(u), q[1]))(_cg_roof(lerp(.004, .99, v), -.012)), L3(36, 24, 11), L3(6, 4, 3), W_NAT[1], .30, lambda u, v: (tri_wave(u*8), v))
    LP = [polar(3.52, a, 1.80) for a in (0, 180, 240, 300)]; lamplight(mb, vw, LP+[polar(r+.25, c, 1.2) for c, _ in W_], 1.15, .62)      # chiarore di lanterne e finestre su pareti e sottogronda
    with on_drum(mb, r+.08, da, Z0), tint(mb, '#C87A42'): door(mb, R, 1.0, 2.0, arch=False, col=TEAL, stones=False, step=False)
    for c, w in W_:
        with on_drum(mb, r+.05, c, .80): _cg_window(mb, _cg_sub(R), w, 1.12)
    _cg_shingles(mb, _cg_sub(R), skip)
    with tint(mb, '#A8743F'): _cg_limb(mb, _cg_sub(R), [(0, 0, CG_TIP-.42), (.01, 0, CG_TIP-.05), (.03, 0, CG_TIP+.26)], .175, .10, (0, 1))
    wrap(mb, 0, 0, CG_TIP-.02, .155, 3)
    # ---- parapetto: aperto solo dove la balconata tocca l'anello
    A = [90+60+240*i/14 for i in range(15)]; _cg_rail(mb, _cg_sub(R), rd-.10, A, Z0)
    for a in (A[0], A[-1]):
        _cg_post(mb, _cg_sub(R), polar(rd-.10, a, Z0), 2.35, .105, .36, .98); p, q = polar(rd-.10, a, 2.20), polar(rd-.72, a, 2.28)
        with tint(mb, CG_BEAM): _cg_limb(mb, _cg_sub(R), [p, q], .052, .046, (0, 1)); _cg_limb(mb, _cg_sub(R), [p-up*.42, p.lerp(q, .62)-up*.02], .036)
        lantern(mb, _cg_sub(R), *polar(rd-.62, a, 2.10))                                              # lanterna sul palo d'ingresso, col braccio verso la balconata
    # ---- argano per i carichi: sta appeso alla trave a ventaglio piu' lunga, che sporge oltre il bordo; carrucola, corda col gancio e capo legato al parapetto
    e = ray(13, rim(13)+.66, 0); d = e.normalized(); w = Vector((-d.y, d.x, 0)); b = e-d*.02-up*.52; e += d*.18-up*.225
    with tint(mb, '#8A5E42'): [mb.add([b+d*x*.12*math.cos(q)+w*s*.05+up*.17*math.sin(q) for q in (6.28319*i/8 for i in range(8)) for x in (1,)], [tuple(range(8)) if s < 0 else tuple(range(8))[::-1]], [uv(ENDS[0], .5+.3*math.cos(.785*i), .5+.3*math.sin(.785*i)) for i in range(8)], [1.]*8, smooth=False) for s in (-1, 1)]; sheet(mb, lambda u, v: b+d*.12*math.cos(6.28319*u)+up*.17*math.sin(6.28319*u)+w*lerp(-.05, .05, v), 8, 1, W_PAINT[1], .7, smooth=False)
    cord(mb, [b+up*.40+w*.08, b+up*.15+w*.055, b+up*.05], .026); cord(mb, [b+up*.40-w*.08, b+up*.15-w*.055, b+up*.05], .026); cord(mb, [e-d*.20-up*.19-w*.10, e-d*.20-up*.16, e-d*.20-up*.19+w*.10], .026)
    k = b-up*2.05+d*.12; cord(mb, [b+d*.12, b.lerp(k, .5)+d*.115*.5, k+up*.10], .030); a = A[0]+240*9/14; p = polar(rd-.10, a, .55); cord(mb, [b-d*.12, b.lerp(p, .45)-up*.16, p-d*.0+w*.09], .026)      # il capo sale e si lega al palo
    wrap(mb, p.x, p.y, .55, .095, 4)
    h_ = [k+up*.12, k-up*.06, k-up*.18+d*.03]+[k-up*.31+Vector((d.x*math.cos(q), d.y*math.cos(q), math.sin(q)))*.145 for q in (math.radians(x) for x in (62, 20, -25, -70, -115, -160, -200))]; _cg_tube(mb, h_, [.026, .030, .034, .036, .040, .042, .042, .038, .030, .010], '#6A6664')
    # ---- vita sulla balconata: lanterne ai correnti, barile, cesta, matassa vicino all'argano
    for a in (0, 180, 240, 300):
        with put(mb, *polar(3.52, a, 2.02), s=1.35): lantern(mb, _cg_sub(R), 0, 0, 0)
    Q = _cg_sub(R); p = polar(3.62, 322)
    with put(mb, p.x, p.y, Z0): _cg_barrel(mb, Q, .27, .66)
    p = polar(3.58, 218); merge(mb, basket(Q, .25, .23), p.x, p.y, Z0)
    _cg_moss(mb, _cg_sub(R), lambda t: polar(rd-.03, lerp(156, 384, t), Z0-.01), 6, (.08, .15))
    # ---- collisione: piano unico tagliato sul tronco, muro, parapetto
    k = 48; E = [polar(min(rd, reach(360*i/k, rd, 4.42)), 360*i/k) for i in range(k)]; V_ = [(p.x, p.y, z) for z in (.02, -.32) for p in E]+[(0, 0, .02), (0, 0, -.32)]; F_ = [f for i in range(k) for j in ((i+1) % k,) for f in ((2*k, i, j), (2*k+1, k+j, k+i), (i, k+i, k+j, j))]
    c = 18; return mb, [('mesh', V_, F_)]+[((r-.18, -.56, 0), (r+.12, .56, H+.3), 'rot', 360*i/c) for i in range(c)]+_cg_rail_col(rd-.10, A)


CG_NEW = {"forest_great_ring_hatch": _cg_ring(), "forest_great_ring_west": _cg_ring(234), "forest_great_ring_east": _cg_ring(148), "forest_great_spiral_6": _cg_spiral(6., 120.), "forest_great_spiral_11": _cg_spiral(11.5, 170.), "forest_great_ring_house": forest_great_ring_house}
LATE.update(CG_NEW); BARE.update(CG_NEW)                                                            # stanno in aria attorno al tronco: niente erba ai piedi
