# Cedar Deep, villaggio dei boscaioli: anelli, chiocciole e casa tonda per i due cedri cresciuti (tronco di raggio 4,55 m), dalla tavola 02-cedar-boscaioli.
# Prefisso _cg_. Origine sull'asse del tronco (la casa: al centro della casa, tronco in +Y a 7,6 m). La corteccia ha solchi di 25 cm: legni e mensole entrano fino a CG_IN.
# Montaggio come nella tavola: stesso yaw per anello e chiocciola; la casa sta sul varco -X dell'anello "_house", dove il parapetto si apre sulla balconata. Chi sale arriva a +X.
CG_T, CG_IN, CG_R0, CG_R1, CG_RAIL = 4.55, 4.24, 4.75, 6.65, 6.48
CG_H0, CG_H1, CG_WELL = -52, -4, 5.97                                                               # botola: angoli e bordo esterno del pozzo (oltre c'e' una striscia di piano che regge il parapetto)
CG_SR = 5.9                                                                                        # raggio esterno dei gradini
CG_HOUSE, CG_HR, CG_HB = 7.6, 3.1, 4.9                                                             # distanza della casa dall'asse, raggio del muro, raggio della balconata
CG_OPEN = 41.5                                                                                     # mezza apertura del parapetto dell'anello verso la casa
CG_WOOD = ('#A9835A', '#B8926A', '#97734E', '#AD8052'); CG_BEAM, CG_POLE = '#B27B4E', '#C08F5E'          # travi e pali: cedro dorato come nella tavola, non rosso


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


def _cg_post(mb, R, p, h=1.12, r=.085, down=.32, tie=None):
    with tint(mb, CG_POLE): log(mb, R, p-Vector((0, 0, down)), p+Vector((0, 0, h)), r, r*.86, wob=.15, seg=L3(2, 1, 1))
    if tie: wrap(mb, p.x, p.y, p.z+tie, r*1.12, 2)


def _cg_deck(mb, R, r0, r1, a0=0, a1=360, z=0., wide=.30):
    """Assi radiali come ring_deck, ma con la fessura sempre di un paio di centimetri: anche da lontano, con le assi larghe, il piano resta chiuso."""
    n = max(1, round(math.radians(a1-a0)*r1/L3(wide, wide*1.7, wide*4))); d = (a1-a0)/n; h = d/2-math.degrees(L3(.010, .007, .0)/r1)
    for i in range(n):
        a = a0+d*(i+.5); e, s_ = R.uniform(-.07, .10), R.uniform(-.03, .05); zt = z+R.uniform(-.008, .008); T = [polar(r0-s_, a-h, zt), polar(r1+e, a-h, zt), polar(r1+e+R.uniform(-.03, .03), a+h, zt), polar(r0-s_, a+h, zt)]; B = [p-Vector((0, 0, .075)) for p in T]; r = R.choice(W_PAINT); u, v, q = R.uniform(0, .3), R.uniform(0, .5), R.uniform(.74, 1.08)
        with tint(mb, R.choice(CG_WOOD)): mb.add(T+B, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], [uv(r, u+(j in (1, 2, 5, 6))*(r1-r0)/2.4, v+(j in (2, 3, 6, 7))*.4) for j in range(8)], [q]*4+[q*.6]*4, smooth=False)


def _cg_rail(mb, R, r, A, z=0.):
    with tint(mb, CG_POLE): ring_rail(mb, R, r, A, z, 1.0)


def _cg_strut(mb, R, a, b, r0, r1, c=0.):
    """Puntone: il piede prosegue nel legno del tronco, cosi' la testa segata non si vede nemmeno nei solchi."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized()*.05; i = 0
    while math.hypot(a.x, a.y-c) > CG_IN-.42 and i < 40: a -= d; i += 1                              # c = y dell'asse del tronco
    log(mb, R, a, b, r0, r1, wob=.13)


def _cg_belt(mb, c, r, a0, a1, z, k):
    """Corda tesa attorno al tronco: i due capi rientrano nella corteccia."""
    cord(mb, [Vector((c[0], c[1], 0))+polar(r-(.55 if i in (0, k) else 0), lerp(a0, a1, i/k), z+.05*math.sin(i*1.2)) for i in range(k+1)], .045)


def _cg_ring(house=None):
    def go(R):
        """Passerella ad anello con botola fra -52 e -4 gradi: piano da 4,75 a 6,65 m, varchi di 2 m a +X e -X. house = angolo a cui sta la casa tonda: li' il parapetto si apre sulla balconata."""
        mb = MB(); up = Vector((0, 0, 1)); near = lambda a, c, h: abs((a-c+180) % 360-180) < h; h0, h1, hc = CG_H0, CG_H1, house or 180
        [_cg_deck(mb, _cg_sub(R), CG_IN, CG_R1, a, b, 0, .385) for a, b in (((h1, hc-34), (hc+34, h0+360)) if house else ((h1, h0+360),))]; _cg_deck(mb, _cg_sub(R), CG_WELL, CG_R1, h0, h1)
        g = 9.; m = 8; side = lambda s: [s+g+(180-2*g)*i/m for i in range(m+1)]                       # pali: 9 per lato, il varco e' largo 2 m
        if house: up_, dn = [a for a in side(0) if a < hc-CG_OPEN-7]+[hc-CG_OPEN], [hc+CG_OPEN]+[a for a in side(180) if a > hc+CG_OPEN+7]
        else: up_, dn = side(0), side(180)
        J = [a for a in (side(0)+side(180) if house else up_+dn) if not (h0-3 < (a+180) % 360-180 < h1+2) and not (house and near(a, hc, 33))]
        with tint(mb, CG_BEAM):
            Q = _cg_sub(R)
            for i, a in enumerate(J):                                                                # mensole infisse nel tronco, una sotto ogni palo; il puntone scarica sul tronco
                if C.lod < 2: log(mb, Q, polar(CG_IN, a, -.21), polar(6.86, a, -.18), .135, .115, wob=.14, seg=1)
                s6 = .05*((a+180) % 360-180); zf = max(-2.45, s6+2.32) if -120 < (a+180) % 360-180 < 0 else -2.45     # sotto i puntoni passa chi sale: almeno 2,1 m liberi
                if zf > -1.05: continue
                _cg_strut(mb, Q, polar(CG_IN, a, zf), polar(6.22, a, -.30), .145, .115)
                if zf < -2.2 and C.lod < 2 and i % 2: log(mb, Q, polar(CG_IN, a, -1.10), polar(4.98, a, -1.52), .075, wob=.12, seg=1)      # saetta corta tra tronco e puntone
            for a in (h0-1.2, h1+1.2): log(mb, Q, polar(CG_IN, a, -.20), polar(6.80, a, -.18), .125, .110, wob=.14)               # travi di testa della botola
            n = L3(18, 18, 12)
            for r, rr in ((4.95, .06), (6.38, .075)):
                for i in range(n):
                    a, b = 360*i/n, 360*(i+1)/n
                    if (r < 5 and (C.lod == 2 or b > 360+h0-2)) or (house and near((a+b)/2, hc, 30)): continue
                    log(mb, Q, polar(r, a, -.135), polar(r, b, -.135), rr, wob=.12, seg=1, ends=(0, 0))
            for i in range(4): log(mb, Q, polar(CG_WELL+.05, h0+12*i, -.13), polar(CG_WELL+.05, h0+12*(i+1), -.13), .075, wob=.12, seg=1, ends=(0, 0))      # bordo del pozzo
        Q = _cg_sub(R); _cg_rail(mb, Q, CG_RAIL, [*up_, None, *dn])
        for a in (g, 360-g) if house else (g, 180-g, 180+g, 360-g): _cg_post(mb, Q, polar(CG_RAIL+.02, a), 1.55, .125, .42, 1.0)
        # parapetto del pozzo: testa a -53 gradi e guardia dello spigolo verso il varco
        P_ = [polar(r, h0-1.2) for r in (4.95, 5.70, CG_RAIL)]; G_ = [polar(CG_WELL+.06, h1-.2), polar(CG_WELL+.06, -g)]
        for p in P_[:2]+G_: _cg_post(mb, Q, p, 1.12, .078, .30)
        for K in (P_, G_+[polar(CG_RAIL, -g)]):
            with tint(mb, CG_POLE): [log(mb, Q, p+up*h, q+up*h, rr, wob=.14, seg=1, ends=(0, 0)) for p, q in zip(K, K[1:]) for h, rr in ((1., .052), (.5, .040))]
        if C.lod < 2:                                                                                 # corda che stringe i piedi dei puntoni al tronco, cose posate sul piano
            [_cg_belt(mb, (0, 0), 4.74, b, c, z, L3(k*2//3, k//3, 0)) for b, c, k in (((8, hc-34, 30), (hc+34, 262, 12)) if house else ((8, 262, 56),)) for z in ((-2.12, -2.01) if C.lod == 0 else (-2.06,)) if c-b > 20]
            Q = _cg_sub(R); p = polar(6.1, 56); merge(mb, basket(Q, .26, .24), p.x, p.y, 0); c = min(112, hc-50); p = polar(5.12, c)
            with put(mb, p.x, p.y, 0): barrel(mb, Q, .28, .68)
            p = polar(5.15, c+8); rope_coil(mb, Q, p.x, p.y, .03, .24, 4) if C.lod == 0 else None
        a = [q for q in dn if q > 235][0]; p = polar(CG_RAIL, a); _cg_post(mb, R, p, 2.3, .095, .35); q = polar(CG_RAIL-.55, a)      # lampione: palo alto del parapetto col braccio verso il piano
        with tint(mb, CG_BEAM): log(mb, R, p+up*2.16, q+up*2.22, .050, wob=.1, seg=1); log(mb, R, p+up*1.76, p.lerp(q, .6)+up*2.17, .036, wob=.1, seg=1)
        q = polar(CG_RAIL-.45, a); lantern(mb, R, q.x, q.y, 1.98)
        moss_run(mb, _cg_sub(R), lambda t: polar(6.60, lerp(12, hc-46 if house else 168, t), .01), 7, (.07, .17)); moss_run(mb, _cg_sub(R), lambda t: polar(4.80, lerp(h1+8, hc-38 if house else h0+352, t), .01), 8, (.08, .20))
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
            with tint(mb, Q.choice(CG_WOOD)): mb.add(T+B, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], us, [q]*4+[q*.55]*4, smooth=False)
            S = _cg_sub(Q)
            with tint(mb, CG_BEAM):
                if C.lod < 2 or i % 3 == 0: log(mb, S, polar(CG_IN, a, z-.20), polar(5.74, a+tw*.8, z-.165), .078, .062, wob=.14, seg=1)
                if i % 4 == 1 and C.lod < 2: log(mb, S, polar(CG_IN, a, z-1.05), polar(5.30, a+tw*.6, z-.22), .070, .058, wob=.14, seg=1)
        I = list(range(0, n-4, 3))+[n-2]; P_ = [polar(5.80, at(i)[0], at(i)[1]) for i in I]; L = len(I)//2
        for j, p in enumerate(P_):                                                                    # parapetto: un palo ogni tre gradini, corrimano e traverso
            big = j in (0, len(I)-1); S = _cg_sub(Q); _cg_post(mb, S, p, 1.40 if big else 2.35 if j == L else 1.10, .098 if big or j == L else .066, .24, .98 if big or j == L else None)
            with tint(mb, CG_POLE): [log(mb, S, p+up*h, P_[j+1]+up*h, rr, wob=.14, seg=L3(2, 1, 1), ends=(0, 0)) for h, rr in ((1.0, .054), (.52, .036))] if j+1 < len(P_) else None
        p = P_[L]; d = Vector((p.x, p.y, 0)).normalized()                                             # lanterna su un braccio che sporge fuori dalla scala
        with tint(mb, CG_BEAM): log(mb, R, p+up*2.22-d*.12, p+d*.55+up*2.28, .052, .042, wob=.1, seg=1); log(mb, R, p+up*1.80, p+d*.36+up*2.24, .036, wob=.1, seg=1)
        q = p+d*.44; lantern(mb, R, q.x, q.y, p.z+2.02)
        def edge(t): i = min(n-2, int(t*(n-1))); a, z = at(i); return polar(4.66, a, z)
        moss_run(mb, _cg_sub(R), edge, 9 if H < 7 else 10, (.06, .15))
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


def _cg_window(mb, R, w, h):
    """Finestra grande accesa della tavola: telaio grosso, vetri caldi inclinati uno per uno, listelli in diagonale, davanzale su due mensole. Muro a y = 0, fuori verso -Y."""
    nx, nz = L3(4, 2, 1), L3(4, 2, 1); o = getattr(mb, 't', None); mb.t = None
    for i in range(nx):
        for j in range(nz):
            q = [(lerp(-w/2, w/2, (i+a)/nx), lerp(0, h, (j+b)/nz)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; e = R.uniform(.88, 1.12); t = [R.gauss(0, .005) for _ in q]; G = [math.exp(-((x/w)**2*2.6+(z/h-.35)**2*1.8)) for x, z in q]
            mb.add([(x, .012+k, z) for (x, z), k in zip(q, t)], [(0, 1, 2, 3)], [uv(LITC, min(1, max(0, g*e)), .5) for g in G], [tuple(min(1.25, e*lerp(a, b, g)) for a, b in zip((.72, .27, .05), (1.15, .70, .24))) for g in G], smooth=False)
    mb.t = o
    with tint(mb, '#A06C44'):
        if C.lod < 2:                                                                                # listelli incrociati
            s_ = w/2; bar = lambda x0, z0, x1, z1, y: plank(mb, R, ((x0+x1)/2, y, (z0+z1)/2), (math.hypot(x1-x0, z1-z0), .022, .034), Matrix.Rotation(-math.atan2(z1-z0, x1-x0), 4, 'Y'), bev=.004)
            for x0, x1 in ((-s_, 0), (0, s_)):
                for k in range(L3(2, 1, 0)): z0, z1 = h*k/L3(2, 1, 1), h*(k+1)/L3(2, 1, 1); bar(x0, z0, x1, z1, -.004); bar(x0, z1, x1, z0, -.018)
                if C.lod == 0: bar(x0, h/2, x1, h/2, -.008)
        plank(mb, R, (0, -.02, h/2), (.075, .05, h), long=2)
    with tint(mb, '#96623E'):
        for sg in (-1, 1): plank(mb, R, (sg*(w/2+.075), -.045, h/2), (.17, .13, h+.02), long=2)
        plank(mb, R, (0, -.06, h+.085), (w+.46, .16, .17)); plank(mb, R, (0, -.10, -.055), (w+.40, .25, .10))
        if C.lod == 0: [plank(mb, R, (sg*w*.36, -.07, -.18), (.09, .14, .17)) for sg in (-1, 1)]


CG_EAVE, CG_ZE, CG_TIP = 4.5, 1.98, 6.35                                                           # tetto: raggio e quota di gronda, quota della punta delle scandole
def _cg_roof(v, o=0.):
    """Profilo svasato del cono: quasi piano in gronda, ripido in punta. v da 0 a 1, o = quanto sopra la falda."""
    f = lambda v: (lerp(CG_EAVE, .10, v), CG_ZE+(CG_TIP-CG_ZE)*(.44*v+.56*v*v)); a, b = f(v-.01), f(v+.01); dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); r, z = f(v); return r+dz/l*o, z-dx/l*o


def _cg_shingles(mb, R, skip):
    """Corsi di scandole larghe e consumate; dove il rumore dice muschio la scandola inverdisce e porta un cuscino che cola oltre il bordo."""
    K = L3(11, 7, 4); sd = R.uniform(0, 60); dk, md, lt = hx('#50522A'), hx('#85843A'), hx('#BDAE58'); mix = lambda a, b, t: tuple(lerp(x, y, t) for x, y in zip(a, b))
    wet = lambda a, v: .62*n3((math.cos(math.radians(a))*1.9, math.sin(math.radians(a))*1.9, v*3.2+sd), 1.)+.30*n3((math.cos(math.radians(a))*5, math.sin(math.radians(a))*5, v*8+sd), 1.)
    for k in range(K):
        v0, v1 = max(0, k/K-(.030 if k else 0)), min(.99, (k+1)/K+.012); r0 = _cg_roof(v0)[0]; m = max(7, round(2*math.pi*r0/L3(.375, .60, 1.25)))
        for i in range(m):
            Q = _cg_sub(R); a = 360*(i+.5*(k % 2))/m+Q.uniform(-.8, .8)*2/max(1, r0); h = 180/m*Q.uniform(.955, 1.0); lo = v0-Q.uniform(0, .020)*(1 if k else 1.4); lift = Q.uniform(.085, .115); tw = Q.uniform(-1.2, 1.2)
            if skip(polar(r0, a)): continue
            pt = lambda s_, t, o=0.: polar(*(lambda rz, aa: (rz[0]/math.cos(math.radians(aa-a)), aa, rz[1]))(_cg_roof(lerp(lo, v1, t), lerp(lift, .030, t)+o), a+s_*h+tw*(1-t)))
            T4 = [pt(-1, 0), pt(1, 0), pt(1, 1), pt(-1, 1)]; B4 = [pt(-1, 0, -.065), pt(1, 0, -.065), pt(1, 1, -.05), pt(-1, 1, -.05)]; w = wet(a, v0); mo = min(1, max(0, (w+.02)/.22)); sh = Q.uniform(.74, 1.12); rg = Q.choice(W_PAINT); u0, vv = Q.uniform(0, .5), Q.uniform(0, .5)
            base = mix(hx(Q.choice(('#A08E5C', '#8F8052', '#B09C66', '#857B56'))), md, .55*mo+.10); o_ = getattr(mb, 't', None); mb.t = None
            mb.add(T4+B4, [(0, 1, 2, 3), (7, 6, 5, 4)]+[(4+j, 4+(j+1) % 4, (j+1) % 4, j) for j in range(4)], [uv(rg, u0+(j in (2, 3, 6, 7))*.4, vv+(j in (1, 2, 5, 6))*.4) for j in range(8)], [tuple(c*q for c in base) for q in (sh, sh, sh*.62, sh*.62, sh*.42, sh*.42, sh*.4, sh*.4)], smooth=False)
            if mo > .22 and C.lod < 2:                                                                # cuscino: griglia bassa col bordo irregolare che pende oltre la scandola
                nu, nv = L3(4, 2, 1), L3(3, 1, 1); top = Q.uniform(.55, 1.05)*(.35+.65*mo); o1, o2 = Q.uniform(-.25, .25), Q.uniform(.95, 1.25); vs, cs, us = [], [], []
                for x in range(nu+1):
                    s_ = (2*x/nu-1)*o2+o1; e = 1.; q_ = 1-min(1, abs(2*x/nu-1))**2; d = Q.uniform(.03, .06)+Q.uniform(.02, .12)*mo*q_
                    vs.append(pt(s_*e, 0, .010)-Vector((0, 0, d))+polar(.035, a)); cs.append(tuple(c*.62 for c in dk))
                    for y in range(nv+1): t = top*y/nv*(.66+.34*q_+Q.uniform(-.07, .07)); b = math.sin(math.pi*min(1, .22+.78*y/nv)); vs.append(pt(s_*(1-.10*y/nv), max(-.02, t-.02), .010+.040*b*(.25+.75*q_)-.022*(y == nv))); g = Q.uniform(0, 1); cs.append(tuple(c*lerp(.8, 1.1, g) for c in mix(md, lt, g*.8*b)))
                w_ = nv+2; mb.add(vs, [(x*w_+y, (x+1)*w_+y, (x+1)*w_+y+1, x*w_+y+1) for x in range(nu) for y in range(nv+1)], [uv(S_PAINT[3], .2+.12*(j//w_), .2+.12*(j % w_)) for j in range(len(vs))], cs)
            mb.t = o_


def forest_great_ring_house(R):
    """Casa tonda appesa al fianco del cedro: muro di raggio 3,1 m, balconata di 4,9 m, tetto a cono svasato. Quota 0 = piano dell'anello; la balconata gli sta sopra di 2 cm."""
    mb = MB(); up = Vector((0, 0, 1)); r, rd, H, T, Z0 = CG_HR, CG_HB, 2.4, CG_HOUSE, .022; dist = lambda p: math.hypot(p.x, p.y-T); foot = lambda x, z: Vector((x, T-math.sqrt(CG_IN**2-x*x), z))
    def reach(a, q, lim=CG_IN):
        while dist(polar(q, a)) < lim: q -= .04
        return q
    n = L3(108, 60, 30); Q = _cg_sub(R)                                                               # ---- piano: assi a ventaglio tagliate sul tronco, tavolato sotto la casa
    for i in range(n):
        a = 360*(i+.5)/n; q = reach(a, rd)
        if q-r > .06: _cg_deck(mb, Q, r-.12, q, 360*i/n, 360*(i+1)/n, Z0, 9)
    _cg_deck(mb, Q, .25, r-.06, 0, 360, -.012, .8)
    Q = _cg_sub(R)
    with tint(mb, CG_BEAM):                                                                             # ---- travi: raggiera, due dormienti, cerchio di bordo
        for a in range(6, 366, L3(24, 24, 48)): e = reach(a, rd+.20, CG_IN+.02); log(mb, Q, polar(.4, a, -.20), polar(e, a, -.17), .125, .105, wob=.14)
        for y, x in ((-2.0, 4.15), (.9, 4.55)): log(mb, Q, (-x, y, -.42), (x, y, -.42), .155, .145, wob=.12)
        k = L3(30, 22, 14)
        for i in range(k):
            a, b = 360*i/k, 360*(i+1)/k
            if dist(polar(rd-.04, (a+b)/2)) > CG_IN+.1: log(mb, Q, polar(rd-.03, a, -.115), polar(rd-.03, b, -.115), .075, wob=.12, seg=1, ends=(0, 0))
        # ---- puntoni: due grossi che si incrociano fino a -5 m, due di fianco, due corti al centro; tutti infissi 30 cm nel tronco
        for sg, zf in ((-1, -5.0), (1, -4.55)): _cg_strut(mb, Q, foot(-sg*1.55, zf), Vector((sg*2.75, -2.05, -.50)), .215, .175, T); wrap(mb, sg*2.62, -1.88, -.66, .20, 2)
        for sg in (-1, 1):
            _cg_strut(mb, Q, foot(sg*2.35, -3.7), Vector((sg*3.95, .82, -.50)), .175, .145, T)
            if C.lod < 2: _cg_strut(mb, Q, foot(sg*.62, -2.55), Vector((sg*.95, .86, -.50)), .135, .115, T)
        S_ = [foot(-1.55, -5.).lerp(Vector((2.75, -2.05, -.5)), .30), foot(1.55, -4.55).lerp(Vector((-2.75, -2.05, -.5)), .30)]; log(mb, Q, S_[0]+(S_[0]-S_[1])*.10+up*.17, S_[1]+(S_[1]-S_[0])*.10+up*.17, .10, wob=.12)      # traversa che lega la coppia incrociata
    if C.lod < 2: [_cg_belt(mb, (0, T), 4.74, 232, 308, z, L3(16, 8, 0)) for z in (-4.32, -4.20)]
    # ---- muro: assi verticali scolorite, montanti rossi, quattro finestre grandi accese, porta turchese
    da, dw, W_ = 270, 21, [(24, 12.5), (336, 12.5), (156, 12.5), (204, 12.5)]; ZT = 2.86; n = L3(60, 40, 20); hit = lambda a, c, h: abs((a-c+180) % 360-180) < h; Q = _cg_sub(R)
    for i in range(n):
        a = 360*(i+.5)/n; W = 2*math.pi*r/n; Z = [0]
        if hit(a, da, dw/2+1): Z += [0, 2.05]
        for c, h in W_:
            if hit(a, c, h): Z += [.74, 1.98]
        Z.append(ZT)
        with on_drum(mb, r, a), tint(mb, Q.choice(('#B4875A', '#A98A62', '#C2966A', '#9C7A52', '#A39F82', '#B2A888'))): [plank(mb, Q, (0, 0, (p+q)/2), (W*.975, .06, q-p), long=2, bev=.01) for p, q in zip(Z[::2], Z[1::2]) if q-p > .05]
    with tint(mb, '#3A2820'): sheet(mb, lambda u, v: polar(r-.42, 360*u, ZT*v), L3(24, 16, 10), 1, PLASTER, .5)
    with on_drum(mb, r+.08, da, Z0): door(mb, R, 1.0, 2.0, arch=False, col=TEAL, stones=False, step=False)
    for c, h in W_:
        with on_drum(mb, r+.05, c, .80): _cg_window(mb, _cg_sub(R), 1.22, 1.12)
    PO = (0, 180, 47, 133, 313, 227, 253.5, 286.5, 78, 102); Q = _cg_sub(R)
    with tint(mb, '#8A5238'):
        for a in PO:
            with on_drum(mb, r+.07, a): log(mb, Q, (0, 0, -.02), (0, 0, H+.08), .10, .092, wob=.14)
        k = L3(20, 14, 10)
        for z, rr in ((.10, .070), (H-.05, .095)): [log(mb, Q, polar(r+.06, 360*i/k+9, z), polar(r+.06, 360*(i+1)/k+9, z), rr, wob=.1, seg=1, ends=(0, 0)) for i in range(k) if z > 1 or not hit(360*(i+.5)/k+9, da, 19)]
    # ---- tetto: puntoni di falda in vista, tavolato, scandole, punta fasciata
    skip = lambda p: dist(p) < 3.5; Q = _cg_sub(R); u0 = lambda u: 90+360*u
    with tint(mb, '#8A5A3E'):
        for i in range(L3(24, 24, 0)):
            a = (15 if C.lod < 2 else 30)*i; p, q = _cg_roof(.40, -.17), _cg_roof(-.012, -.13)
            if dist(polar(q[0], a)) > CG_T-.2: log(mb, Q, polar(p[0], a, p[1]), polar(q[0], a, q[1]), .068, .056, wob=.12, seg=1)
        k = L3(30, 22, 14)
        for i in range(k):                                                                           # cerchio che lega le teste dei correnti
            if dist(polar(4.3, 360*(i+.5)/k)) > CG_T-.2: q = _cg_roof(.045, -.10); log(mb, Q, polar(q[0], 360*i/k, q[1]), polar(q[0], 360*(i+1)/k, q[1]), .050, wob=.1, seg=1, ends=(0, 0))
    for flip, o_ in ((False, -.012), (True, -.075)): sheet(mb, lambda u, v, o_=o_: (lambda q: polar(q[0], u0(u), q[1]))(_cg_roof(lerp(.004, .99, v), o_)), L3(36, 24, 14), L3(7, 5, 3), W_NAT[1], .45, lambda u, v: (tri_wave(u*8), v), flip=flip)
    _cg_shingles(mb, _cg_sub(R), skip)
    with tint(mb, '#7A5236'): log(mb, R, (0, 0, CG_TIP-.42), (.02, 0, CG_TIP+.26), .165, .10, wob=.16)
    wrap(mb, 0, 0, CG_TIP-.02, .155, 3)
    # ---- parapetto: aperto solo dove la balconata tocca l'anello
    A = [90+60+240*i/14 for i in range(15)]; _cg_rail(mb, _cg_sub(R), rd-.10, A, Z0)
    for a in (A[0], A[-1]): _cg_post(mb, R, polar(rd-.10, a, Z0), 1.45, .11, .36, .98)
    # ---- argano per i carichi: trave che sporge oltre il bordo, carrucola, corda col gancio e capo legato al parapetto
    ha = 307; d = polar(1, ha); w = Vector((-d.y, d.x, 0)); e = d*5.62
    with tint(mb, CG_BEAM): log(mb, R, d*3.4-up*.36, e-up*.30, .125, .10, wob=.12)
    b = d*5.42-up*.62
    with tint(mb, '#8A5E42'): [mb.add([b+d*x*.12*math.cos(q)+w*s*.05+up*.17*math.sin(q) for q in (6.28319*i/8 for i in range(8)) for x in (1,)], [tuple(range(8)) if s < 0 else tuple(range(8))[::-1]], [uv(ENDS[0], .5+.3*math.cos(.785*i), .5+.3*math.sin(.785*i)) for i in range(8)], [1.]*8, smooth=False) for s in (-1, 1)]; sheet(mb, lambda u, v: b+d*.12*math.cos(6.28319*u)+up*.17*math.sin(6.28319*u)+w*lerp(-.05, .05, v), 8, 1, W_PAINT[1], .7, smooth=False)
    cord(mb, [b+up*.40+w*.08, b+up*.15+w*.055, b+up*.05], .026); cord(mb, [b+up*.40-w*.08, b+up*.15-w*.055, b+up*.05], .026); cord(mb, [e-d*.20-up*.19-w*.10, e-d*.20-up*.16, e-d*.20-up*.19+w*.10], .026)
    k = b-up*2.05+d*.12; cord(mb, [b+d*.12, b.lerp(k, .5)+d*.115*.5, k+up*.10], .030); a = A[0]+240*9/14; p = polar(rd-.10, a, .55); cord(mb, [b-d*.12, b.lerp(p, .45)-up*.16, p-d*.0+w*.09], .026)      # il capo sale e si lega al palo
    wrap(mb, p.x, p.y, .55, .095, 4)
    h_ = [k+up*.12, k-up*.06, k-up*.18+d*.03]+[k-up*.31+Vector((d.x*math.cos(q), d.y*math.cos(q), math.sin(q)))*.145 for q in (math.radians(x) for x in (62, 20, -25, -70, -115, -160, -200))]; _cg_tube(mb, h_, [.026, .030, .034, .036, .040, .042, .042, .038, .030, .010], '#6A6664')
    # ---- vita sulla balconata: lanterne ai correnti, barile, cesta, matassa vicino all'argano
    for a in (0, 180, 240, 300): p = polar(3.52, a); lantern(mb, R, p.x, p.y, 2.06)
    if C.lod < 2:
        Q = _cg_sub(R); p = polar(3.62, 322)
        with put(mb, p.x, p.y, Z0): barrel(mb, Q, .27, .66)
        p = polar(3.58, 218); merge(mb, basket(Q, .25, .23), p.x, p.y, Z0); p = polar(4.25, 310); rope_coil(mb, Q, p.x, p.y, Z0+.03, .24, 4) if C.lod == 0 else None
    moss_run(mb, _cg_sub(R), lambda t: polar(rd-.03, lerp(156, 384, t), Z0-.01), 14, (.07, .17))
    # ---- collisione: piano unico tagliato sul tronco, muro, parapetto
    k = 48; E = [polar(min(rd, reach(360*i/k, rd, 4.42)), 360*i/k) for i in range(k)]; V_ = [(p.x, p.y, z) for z in (.02, -.32) for p in E]+[(0, 0, .02), (0, 0, -.32)]; F_ = [f for i in range(k) for j in ((i+1) % k,) for f in ((2*k, i, j), (2*k+1, k+j, k+i), (i, k+i, k+j, j))]
    c = 18; return mb, [('mesh', V_, F_)]+[((r-.18, -.56, 0), (r+.12, .56, H+.3), 'rot', 360*i/c) for i in range(c)]+_cg_rail_col(rd-.10, A)


CG_NEW = {"forest_great_ring_hatch": _cg_ring(), "forest_great_ring_west": _cg_ring(234), "forest_great_ring_east": _cg_ring(148), "forest_great_spiral_6": _cg_spiral(6., 120.), "forest_great_spiral_11": _cg_spiral(11.5, 170.), "forest_great_ring_house": forest_great_ring_house}
LATE.update(CG_NEW); BARE.update(CG_NEW)                                                            # stanno in aria attorno al tronco: niente erba ai piedi
