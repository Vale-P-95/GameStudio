"""Famiglia: Scrivenhold, arredi della Cancelleria visti da vicino. Paletti di ghisa, cippi col sigillo, forzieri, carte legate, cippi con catena,
colonna della campana, bacile delle ceneri. Materiali e regioni come i pezzi di prima: calcare (LIME) per colonna e cippi con catena, intonaco tinto
(PLASTER) per pietra scolpita, ferro, ottone e ceralacca, legno dipinto per i forzieri. Zoccoli, colonna e corpi stanno nelle stesse scatole di collisione."""
KH_STONE, KH_IRON, KH_CAST, KH_BRASS, KH_WAX = '#ACA69A', '#565963', '#5A5E6A', '#C29848', '#A02E2C'
KH_WOOD, KH_WOOD2, KH_TRAY, KH_PAPER, KH_RIB = '#54402F', '#634A35', '#7A5236', '#E6DABC', '#9E2B25'


# ---------- superfici
def kh_tri(x):
    return abs(x % 2-1)


def kh_uv(reg, u, v):
    """UV in metri: il calcare ripete ogni 8 m, le regioni dell'atlante vanno avanti e indietro (2 m per l'intonaco, 0,5 m il ferro)."""
    if reg == 'lime':
        return (u/TILE, v/TILE)
    s = .5 if reg is IRON else 1.6
    return uv(reg, .04+.92*kh_tri(u/s+.31), .04+.92*kh_tri(v/(s if reg is IRON else 1.)+.17))


def kh_face(mb, pts, ks, reg=PLASTER, off=0.):
    """Una faccia piana con vertici propri e UV secondo il piano su cui giace."""
    P = [Vector(p) for p in pts]
    n = (P[1]-P[0]).cross(P[2]-P[0])
    a = max(range(3), key=lambda i: abs(n[i]))
    iu, iv = ((1, 2), (0, 2), (0, 1))[a]
    ks = ks if isinstance(ks, (list, tuple)) else [ks]*len(P)
    mb.add(P, [tuple(range(len(P)))], [kh_uv(reg, p[iu]+off, p[iv]+off*.7) for p in P], list(ks), LIME if reg == 'lime' else 0, smooth=False)


def kh_box(mb, x0, x1, y0, y1, z0, z1, k=1., reg=PLASTER, bottom=False):
    """Scatola semplice per pezzi piccoli o interni: cinque facce, sei con bottom."""
    c = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for i in range(4):
        j = (i+1) % 4
        kh_face(mb, [c[i], c[j], c[4+j], c[4+i]], [k*.72, k*.72, k*.95, k*.95], reg)
    kh_face(mb, c[4:], k*1.1, reg)
    if bottom:
        kh_face(mb, c[3::-1], k*.6, reg)


def kh_block(mb, R, x0, x1, y0, y1, z0, z1, b=.014, k=1., reg='lime', wear=1., side=4, top=True, foot=False, taper=0.):
    """Concio squadrato: spigoli smussati, mangiati e sbeccati dall'uso, facce a vista appena mosse. taper stringe la testa, foot scurisce il piede."""
    if C.lod == 2:
        b, side = 0, 1
    side = f_lod(side, 1, 1)
    sd, cx, cy = R.uniform(0, 90), (x0+x1)/2, (y0+y1)/2
    off, tone = R.uniform(0, 5), k*R.uniform(.95, 1.03)

    def ring(inset, z, eat):
        hx_, hy_ = (x1-x0)/2-inset, (y1-y0)/2-inset
        c = b*.9
        P, corner = [], []
        sq = (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))
        for (ax, ay), (bx, by) in sq:
            for i in range(side+1):
                if b == 0 and i == side:
                    continue
                t = i/side
                px, py = lerp(ax, bx, t)*hx_, lerp(ay, by, t)*hy_
                d = c*(1-2*t)
                px, py = px+(d if bx > ax else -d if bx < ax else 0), py+(d if by > ay else -d if by < ay else 0)
                e = eat*b*wear*max(0., n3((px*1.3, py*1.3, z*1.3), 9., sd)*2.6-.15)*(1. if i in (0, side) else .3)
                m = max(abs(px), abs(py), 1e-6)
                P.append(Vector((cx+px*(1-e/m), cy+py*(1-e/m), z-e*(.8 if z > z0+b*2 else 0))))
                corner.append(i in (0, side))
        return P, corner
    H = z1-z0
    lv = [(0, z0, .5), (taper, z1-b, 1.), (taper+b, z1, .5)] if b else [(0, z0, 0), (taper, z1, 0)]
    if b and H > .30 and C.lod == 0:                                                       # facce alte: una fascia in piu' per consumare gli spigoli verticali
        m = max(1, round(H/.30))
        lv[1:1] = [(taper*q/(m+1), lerp(z0, z1-b, q/(m+1)), .8) for q in range(1, m+1)]
    rows = [ring(*q) for q in lv]
    n = len(rows[0][0])
    kz = lambda z: lerp(.66 if foot else .82, 1., min(1., (z-z0)/min(.16, H*.6)))
    for q in range(len(rows)-1):
        (A, ca), (B, _) = rows[q], rows[q+1]
        rim = b and q == len(rows)-2
        for i in range(n):
            j = (i+1) % n
            edge = b and ca[i] and ca[j] and (i+1) % (side+1) == 0
            f = tone*(1.16 if rim else 1.07 if edge else 1.)
            col = [f*kz(p.z)*(1+.16*n3(p, 3.1, sd)) for p in (A[i], A[j], B[j], B[i])]
            kh_face(mb, [A[i], A[j], B[j], B[i]], col, reg, off)
    if top:
        P = rows[-1][0]
        kh_face(mb, P, [tone*1.10*(1+.14*n3(p, 3.1, sd)) for p in P], reg, off)


def kh_turn(mb, prof, n=24, reg=PLASTER, c=(0, 0, 0), mod=None, sharp=30, a0=0., smooth=True, lod=None, dark=0.):
    """Pezzo tornito o colato: prof = [(raggio, z, tono), ...]; dove il profilo piega piu' di sharp gradi lo spigolo resta vivo.
    mod(angolo, z) -> fattore sul raggio, per scanalature e baccelli. lod = lati da lontano; dark scurisce i solchi di mod."""
    n = (n, *(lod or (max(6, n//2), max(5, n//4))))[C.lod]
    if C.lod == 2 and len(prof) > 4:                                                        # da lontano restano i punti che fanno la sagoma
        while len(prof) > 4:
            err = [(abs((q[0]-p[0])*(r_[1]-p[1])-(q[1]-p[1])*(r_[0]-p[0])), i) for i, (p, q, r_) in enumerate(zip(prof, prof[1:], prof[2:]), 1)]
            prof = [q for i, q in enumerate(prof) if i != min(err)[1]]
    run, parts, L = [0.], [[0]], 0.
    for p, q in zip(prof, prof[1:]):
        L += math.hypot(q[0]-p[0], q[1]-p[1])
        run.append(L)
    for i in range(1, len(prof)-1):
        p, q, r_ = prof[i-1:i+2]
        t = abs(math.degrees(math.atan2(r_[1]-q[1], r_[0]-q[0])-math.atan2(q[1]-p[1], q[0]-p[0])))
        parts[-1].append(i)
        if min(t, 360-t) > sharp and C.lod < 2:
            parts.append([i])
    parts[-1].append(len(prof)-1)
    big = max(p[0] for p in prof)
    w = 2*math.pi/n
    for part in parts:
        P, U, K = [], [], []
        for i in part:
            r, z, s = prof[i]
            row, us, cs = [], [], []
            for j in range(n+1):
                a = a0+w*(j % n)
                q = r*(mod(a, z) if mod and C.lod < 2 else 1.)
                row.append((c[0]+q*math.cos(a), c[1]+q*math.sin(a), c[2]+z))
                us.append(kh_uv(reg, w*j*big, run[i]))
                e = q/max(r, 1e-6) if mod else 1.
                cs.append(s*(1+dark*(e-1))*(1+.10*n3((q*math.cos(a), q*math.sin(a), z), 7., big*31)))
            P += row
            U += us
            K += cs
        m = n+1
        F = [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(len(part)-1) for i in range(n)]
        if mod and C.lod < 2:                                                               # con mod i quadri non sono piani: due triangoli, cosi' la normale e' esatta
            F = [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]
        mb.add(P, F, U, K, smooth=smooth)


@contextmanager
def kh_axis(mb, a, b):
    """Sposta l'origine in a con l'asse Z verso b."""
    a, b = Vector(a), Vector(b)
    x, y = f_frame(b-a)
    z = (b-a).normalized()
    if x.cross(y).dot(z) < 0:
        y = -y
    o = mb.M.copy()
    mb.M = o @ Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))
    try:
        yield (b-a).length
    finally:
        mb.M = o


def kh_bar(mb, path, wide, t, k=1., reg=PLASTER, ends=True, both=False, close=False):
    """Piattina, nastro o staffa piegata lungo path; wide = vettore larghezza. Il lato esterno e' tangente x wide (opposto se t < 0); both aggiunge il rovescio."""
    P, W = [Vector(p) for p in path], Vector(wide)/2
    w_ = W.normalized()
    m, o = len(P), 1 if t > 0 else -1                                                       # t negativo: lo spessore cresce dall'altra parte
    N = []
    for i in range(m):
        d0, d1 = (P[i]-P[i-1]) if i else None, (P[i+1]-P[i]) if i < m-1 else None
        n0, n1 = [d.cross(w_).normalized() if d else None for d in (d0, d1)]
        n0, n1 = n0 or n1, n1 or n0
        s = (n0+n1).normalized()
        N.append(s/max(.45, s.dot(n0)))
    run = 0.
    for i in range(m-1):
        a, b, na, nb = P[i], P[i+1], N[i]*t, N[i+1]*t
        L = (b-a).length
        u = [kh_uv(reg, q, v) for q, v in ((run, 0), (run, W.length*2), (run+L, W.length*2), (run+L, 0))]
        run += L
        q = [a-W+na, a+W+na, b+W+nb, b-W+nb]
        mb.add(q, [(3, 2, 1, 0)[::o]], u, [k*(1+.12*n3(p, 11., 3)) for p in q], smooth=False)
        if C.lod < 2:
            for s in (-1, 1):
                e = [a+W*s, a+W*s+na, b+W*s+nb, b+W*s]
                mb.add(e, [(0, 1, 2, 3) if s*o > 0 else (3, 2, 1, 0)], u, [k*.62, k*1.15, k*1.15, k*.62], smooth=False)
        if both:
            q = [a-W, a+W, b+W, b-W]
            mb.add(q, [(0, 1, 2, 3)[::o]], u, [k*.7]*4, smooth=False)
    if ends and C.lod < 2:
        for p, n, s in ((P[0], N[0], 0), (P[-1], N[-1], 1)):
            q = [p-W, p+W, p+W+n*t, p-W+n*t]
            mb.add(q, [(0, 1, 2, 3)[::-o] if s == 0 else (0, 1, 2, 3)[::o]], [kh_uv(reg, .1*i, .1) for i in range(4)], [k*.8]*4, smooth=False)


def kh_nails(mb, pts, n, r=.007, k=1.):
    """Teste di chiodo tonde sulla piattina, nella tinta corrente."""
    if C.lod:
        return
    for p in pts:
        with kh_axis(mb, p, Vector(p)+Vector(n)):
            c = [(r*math.cos(1.0472*i), r*math.sin(1.0472*i), 0) for i in range(6)]
            d = [(r*.62*math.cos(1.0472*i), r*.62*math.sin(1.0472*i), r*.55) for i in range(6)]
            mb.add(c+d, [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]+[(6, 7, 8, 9, 10, 11)], [uv(PLASTER, .4+.01*i, .4) for i in range(12)], [k*.75]*6+[k*1.3]*6)


def kh_ring(mb, c, x, y, rx, ry, r, n=12, m=5, k=1., reg=PLASTER, a0=0., a1=360.):
    """Anello, maglia o maniglia: tondino su un'ellisse nel piano (x, y)."""
    n, m = f_lod(n, max(6, n//2), 4), f_lod(m, 4, 3)
    c, x, y = Vector(c), Vector(x).normalized(), Vector(y).normalized()
    z, full = x.cross(y), abs(a1-a0) > 359
    P, U, K = [], [], []
    for i in range(n+1):
        a = math.radians(lerp(a0, a1, i/n))
        o = x*math.cos(a)*rx+y*math.sin(a)*ry
        d = (x*math.cos(a)*ry+y*math.sin(a)*rx).normalized()
        P.append([c+o+(d*math.cos(6.2832*j/m)+z*math.sin(6.2832*j/m))*r for j in range(m)])
        U.append([kh_uv(reg, i/n*(rx+ry)*3, .02*j) for j in range(m)])
        K.append([k*(1+.18*math.cos(6.2832*j/m)) for j in range(m)])
    vs = [p for q in P for p in q]
    fs = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n) for j in range(m)]
    if not full:
        fs += [tuple(range(m)), tuple(n*m+j for j in range(m))[::-1]]
    mb.add(vs, [f[::-1] for f in fs], [u for q in U for u in q], [q for w in K for q in w])


def kh_seal(mb, R, r, col=KH_WAX, tails=0.):
    """Sigillo di ceralacca colata: bordo sbavato, campo premuto col punzone, libro aperto in rilievo. Piano XY, verso +Z; tails = nastri sotto, verso -Y."""
    sd = R.uniform(0, 90)
    if tails and C.lod < 2:
        with tint(mb, KH_RIB):
            for s, l in ((-1, tails), (1, tails*.82)):
                w, x, d = r*.42, s*r*.30, s*l*.16
                A = [(x-w/2, -r*.72, min(.009, r*.12)), (x+w/2, -r*.72, min(.009, r*.12)), (x+d*.5+w/2, -r-l*.5, .010), (x+d*.5-w/2, -r-l*.5, .010), (x+d+w/2, -r-l, .004), (x+d-w/2, -r-l, .004), (x+d, -r-l+w*.55, .005)]
                mb.add(A, [(1, 0, 3, 2), (2, 3, 6, 4), (3, 5, 6)], [kh_uv(PLASTER, p[0]*2, p[1]) for p in A], [.75, .8, 1.1, 1.05, .85, .9, .95], smooth=False)
    wob = lambda a, z: 1+.13*n3((math.cos(a)*1.4, math.sin(a)*1.4, 0), 1.7, sd)
    with tint(mb, col):
        kh_turn(mb, [(r, 0, .6), (r*1.01, r*.10, .95), (r*.93, r*.21, 1.25), (r*.80, r*.23, 1.2), (r*.72, r*.15, .72), (0, r*.15, .95)], 20, mod=wob, sharp=60, lod=(10, 6))
        if C.lod == 0:
            z = r*.15
            for s in (-1, 1):
                x0, x1, y0, y1 = s*r*.05, s*r*.50, -r*.28, r*.26
                P = [(x0, y0, z), (x1, y0+r*.08, z), (x1, y1+r*.08, z), (x0, y1, z)]
                Q = [(p[0]*(.92 if abs(p[0]) > r*.2 else 1.4), p[1]*.88, z+r*(.10 if i in (1, 2) else .05)) for i, p in enumerate(P)]
                o = 1 if s > 0 else -1
                F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
                mb.add(P+Q, [f[::o] for f in F], [uv(PLASTER, .3, .3)]*8, [.7]*4+[1.3]*4, smooth=False)


def kh_hidden(mb, R, z=.2, x=0.):
    """Un filo d'erba minuscolo chiuso nel pieno del pezzo: il kit vuole l'erba come prima superficie, qui non cambia l'ingombro."""
    blade(mb, R, (x, 0, z), .03, .01, .1, 0, 1)


def kh_board(mb, R, c, size, long=0, col=None, **k):
    """f_board con le teste nella tinta piena: su un forziere verniciato gli anelli chiari farebbero un bordo arancio."""
    o = f_ends
    globals()['f_ends'] = f_tint
    try:
        f_board(mb, R, c, size, long, col, **k)
    finally:
        globals()['f_ends'] = o


# ---------- paletto di ghisa
def y_bollard_iron(R):
    """Paletto dissuasore di ghisa: flangia imbullonata, fusto a dieci scanalature, collare, collo e pomo lucidato dalle mani, tondo col libro."""
    mb = MB()
    mb.M = Matrix.Rotation(.006, 4, 'Z')                                                  # nessuno spigolo sui piani di simmetria: line_backs non vede falsi rovesci
    flute = lambda a, z: 1-.135*abs(math.sin(a*5))**.8 if .165 < z < .575 else 1.
    with tint(mb, KH_CAST):
        kh_turn(mb, [(.190, -.10, .5), (.190, .022, .72), (.186, .032, 1.2), (.140, .040, .95)], 24, lod=(12, 7))
        kh_turn(mb, [(.146, .036, .6), (.158, .058, .95), (.152, .078, 1.2), (.136, .086, .8), (.127, .104, .75), (.129, .120, 1.15), (.112, .134, .7)], 24, sharp=70, lod=(12, 7))
        kh_turn(mb, [(.121, .126, .7), (.121, .162, .85), (.121, .170, .95), (.114, .37, 1.), (.107, .570, 1.05), (.106, .580, 1.1), (.100, .612, .8)], 50, mod=flute, sharp=80, dark=4., lod=(12, 7))
        kh_turn(mb, [(.098, .602, .6), (.124, .618, .85), (.139, .638, 1.15), (.140, .655, 1.25), (.124, .672, 1.05), (.104, .684, .8), (.095, .705, .7), (.093, .765, .9),
                     (.107, .775, 1.1), (.108, .786, 1.1), (.090, .798, .7)], 24, sharp=75, lod=(12, 7))
        kh_turn(mb, [(.098, .794, .7), (.121, .818, .95), (.134, .852, 1.15), (.130, .888, 1.25), (.108, .922, 1.35), (.070, .944, 1.35), (.046, .952, .9), (.041, .962, 1.2), (.022, .969, 1.3), (0, .970, 1.3)], 24, sharp=60, lod=(12, 7))
        if C.lod == 0:
            for i in range(6):                                                              # dadi della flangia, sul giro esterno
                a = 6.2832*(i+.5)/6
                with put(mb, .170*math.cos(a), .170*math.sin(a), .030, math.degrees(a)):
                    kh_turn(mb, [(.0145, 0, .7), (.0145, .014, 1.), (.012, .018, 1.25), (0, .018, 1.2)], 6, smooth=False)
            for s in (0, 180):                                                              # tondo della Cancelleria davanti e dietro
                with put(mb, 0, 0, 0, s), put(mb, 0, -.100, .435, 0, 90):
                    kh_turn(mb, [(.052, 0, .5), (.052, .019, .8), (.047, .024, 1.3), (.041, .024, 1.2), (.038, .018, .6), (0, .018, .8)], 20)
                    for q in (-1, 1):
                        P = [(q*.002, -.018, .019), (q*.027, -.013, .0185), (q*.027, .018, .0185), (q*.002, .013, .019), (q*.003, -.016, .022), (q*.024, -.011, .026), (q*.024, .015, .026), (q*.003, .011, .022)]
                        mb.add(P, [f[::q] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))], [uv(PLASTER, .3, .3)]*8, [.7]*4+[1.4]*4, smooth=False)
    kh_hidden(mb, R)
    return mb, []


# ---------- cippo di pietra col sigillo
def y_bollard_seal(R):
    """Cippo monolitico: plinto squadrato, corpo ottagono rastremato con listello al piede, gola e cappello bombato; sigillo di ceralacca nel tondo scolpito."""
    mb = MB()
    mb.M = Matrix.Rotation(.006, 4, 'Z')                                                  # nessuno spigolo sui piani di simmetria: line_backs non vede falsi rovesci
    sd = R.uniform(0, 90)
    ap = math.cos(math.pi/8)

    def octa(a, z):
        """Sezione ottagona a spigoli vivi appena sbeccati, un piano verso -Y."""
        q = (a+math.pi/2+math.pi/8) % (math.pi/4)-math.pi/8
        k = ap/math.cos(q)
        bite = max(0., n3((math.cos(a)*.9, math.sin(a)*.9, z*2.2), 4.2, sd)*2.4-.5)*.05*(abs(q) > .30)
        return min(k, .985)-bite
    with tint(mb, KH_STONE):
        kh_block(mb, R, -.36, .36, -.355, .355, -.10, .125, .022, 1., PLASTER, wear=1.4, side=6, foot=True)
        kh_block(mb, R, -.325, .325, -.32, .32, .12, .185, .016, 1.02, PLASTER, wear=1.4, side=5)
        kh_turn(mb, [(.310, .180, .70), (.318, .195, 1.), (.318, .212, 1.12), (.300, .226, .80), (.297, .245, .90), (.291, .33, 1.), (.284, .43, 1.02), (.277, .53, 1.04), (.270, .612, 1.04), (.256, .626, .72), (.200, .627, .5)],
                32, mod=octa, sharp=38, lod=(8, 8), smooth=False, a0=math.pi/8 if C.lod else 0)
        kh_turn(mb, [(.215, .624, .5), (.250, .625, .6), (.252, .636, .62), (.272, .650, .85), (.281, .664, 1.10), (.281, .694, 1.16), (.268, .716, 1.14), (.243, .757, 1.10), (.196, .800, 1.08), (.125, .834, 1.08), (.050, .848, 1.1), (0, .850, 1.1)],
                32, mod=lambda a, z: octa(a, z) if z < .72 else lerp(octa(a, z), .97, min(1, (z-.72)/.08)), sharp=42, lod=(8, 8), a0=math.pi/8 if C.lod else 0)
    for s in (0, 180):
        with put(mb, 0, 0, 0, s), put(mb, 0, -.2605, .455, 0, 91.5):
            with tint(mb, KH_STONE):                                                        # cornice tonda lasciata in rilievo dallo scalpello
                kh_turn(mb, [(.118, -.012, .55), (.117, .010, .95), (.110, .017, 1.18), (.101, .017, 1.1), (.096, .010, .6), (.0, .010, .72)], 24, lod=(10, 6))
            with put(mb, 0, 0, .010):
                kh_seal(mb, R, .080, KH_WAX, .15)
    kh_hidden(mb, R)
    return mb, []


# ---------- forzieri
def kh_chest(mb, R, w, d, h, seal_at=.20):
    """Forziere d'archivio: assi su due traversine, coperchio piano a tre assi, reggette di ferro inchiodate, cantonali, cerniere, maniglie, serratura
    d'ottone e nastro sigillato a cavallo dell'apertura. Base z = 0, fronte -Y; h comprende le reggette, il coperchio regge un altro carico."""
    hb, t = h*.70, .020
    x, y, top = w/2, d/2, h-.005
    seg = f_lod(2 if w > .6 else 1, 1, 1)
    if C.lod == 2:
        with tint(mb, KH_WOOD):
            kh_box(mb, -x, x, -y, y, 0, hb, 1.)
        with tint(mb, KH_WOOD2):
            kh_box(mb, -x-.012, x+.012, -y-.012, y+.012, hb, top, 1.05)
    else:
        for s in (-1, 1):                                                                   # traversine: staccano il fondo dall'umido
            kh_board(mb, R, (s*x*.70, 0, .016), (.055, d*.96, .032), long=1, col=KH_WOOD, seg=1)
        kh_box(mb, -x+.012, x-.012, -y+.012, y-.012, .034, top-.03, .30, DARK, bottom=True)
        z0, n = .030, f_lod(3 if h > .40 else 2, 2, 1)
        for i in range(n):
            a, b = lerp(z0, hb, i/n), lerp(z0, hb, (i+1)/n)
            for s in (-1, 1):
                kh_board(mb, R, (0, s*(y-t/2), (a+b)/2), (w-.002, t, b-a-.003), 0, KH_WOOD, seg=seg if s < 0 else 1, wear=.003, bev=.004)
                kh_board(mb, R, (s*(x-t/2-.002), 0, (a+b)/2), (t, d-2*t-.001, b-a-.003), 1, KH_WOOD, seg=1, wear=.002, bev=.004)
        o = .012                                                                            # coperchio: fascia che scende sul corpo e tre assi piane
        zl, zt = hb+.004, top-.022
        for s in (-1, 1):
            kh_board(mb, R, (0, s*(y+o-t/2), (zl+zt)/2), (w+2*o, t, zt-zl), 0, KH_WOOD2, seg=seg, wear=.003, bev=.004)
            kh_board(mb, R, (s*(x+o-t/2), 0, (zl+zt)/2), (t, d+2*o-2*t-.001, zt-zl), 1, KH_WOOD2, seg=1, wear=.002, bev=.004)
        D = d+2*o+.008
        for i in range(3):
            kh_board(mb, R, (0, -D/2+D*(i+.5)/3, top-.011), (w+2*o+.008, D/3-.003, .022), 0, KH_WOOD2, seg=f_lod(2, 1, 1), wear=.005, bev=.005, split=.09 if i == 1 else 0)
    q, bw = .012+.004, .048
    with tint(mb, KH_IRON):
        for s in (-1, 1):
            X = s*w*.33
            lid = [(X, -y-q, hb+.012), (X, -y-q, top), (X, y+q, top), (X, y+q, hb+.012)]
            kh_bar(mb, lid, (bw, 0, 0), -.005, 1.05)
            kh_bar(mb, [(X, -y, .034), (X, -y, hb-.006)], (bw, 0, 0), -.005, .95)
            if C.lod < 2:
                kh_bar(mb, [(X, y, hb-.006), (X, y, .034)], (bw, 0, 0), -.005, .85)
            f = h*.10
            kh_nails(mb, [(X+e*.011, -y-.005, z) for e, z in ((-1, .034+f*.5), (1, hb*.5), (-1, hb-f*.6))], (0, -1, 0), .0075)
            kh_nails(mb, [(X+e*.011, -y-q-.005, z) for e, z in ((1, lerp(hb, top, .5)),)], (0, -1, 0), .0075)
            kh_nails(mb, [(X-.011, y*g, top+.005) for g in (-.78, .78)], (0, 0, 1), .0070)
            if C.lod == 0:                                                                  # cerniera dietro, nodo sull'asse del coperchio
                with kh_axis(mb, (X-bw/2, y+q+.004, hb+.004), (X+bw/2, y+q+.004, hb+.004)) as L:
                    kh_turn(mb, [(0, 0, .7), (.009, 0, .8), (.009, L, 1.1), (0, L, .8)], 8)
        if C.lod < 2:
            for sx in (-1, 1):                                                              # cantonali al piede del fronte
                a, b, e = (sx*(x-.085), -y, .064), (sx*x, -y, .064), (sx*x, -y+.075, .064)
                kh_bar(mb, [a, b, e] if sx > 0 else [e, b, a], (0, 0, .050), .004, .95)
                kh_nails(mb, [(sx*(x-.065), -y-.004, .064), (sx*(x-.025), -y-.004, .064)], (0, -1, 0), .0065)
                zm = hb*.62                                                                 # maniglia laterale che pende da due occhielli
                kh_bar(mb, [(sx*x, -.075*sx, zm), (sx*x, .075*sx, zm)], (0, 0, .034), .004, .95)
                kh_ring(mb, (sx*(x+.013), 0, zm), (0, 1, 0), (0, 0, 1), .052, .060, .0065, 8, 5, 1.1, a0=180, a1=360)
                for g in (-1, 1):
                    kh_ring(mb, (sx*(x+.008), g*.052, zm), (1, 0, 0), (0, 0, 1), .012, .012, .004, 6, 4, 1.)
    with tint(mb, KH_BRASS):                                                                # serratura: piastra sagomata, cerniera a caduta e buco della chiave
        pw, z1, z0 = .046, hb-.010, hb-.010-min(.11, h*.24)
        out = [(-pw, z1), (-pw, z0+.03), (-pw*.55, z0+.008), (0, z0), (pw*.55, z0+.008), (pw, z0+.03), (pw, z1)]
        P = [(a, -y-.0001, b) for a, b in out]+[(a*.93, -y-.006, lerp((z0+z1)/2, b, .95)) for a, b in out]
        mb.add(P, [(i, i+1, 8+i, 7+i) for i in range(6)]+[(6, 0, 7, 13), tuple(range(7, 14))], [kh_uv(PLASTER, p[0], p[2]) for p in P], [.6]*7+[1.12]*7, smooth=False)
        kh_bar(mb, [(0, -y-q-.001, hb+h*.17), (0, -y-q-.001, hb+.004), (0, -y-.012, hb-.012), (0, -y-.012, lerp(z1, z0, .52))], (.034, 0, 0), .005, 1.05)
        kh_nails(mb, [(0, -y-q-.006, hb+h*.13)], (0, -1, 0), .007)
        kh_nails(mb, [(g*pw*.72, -y-.006, z1-.014) for g in (-1, 1)], (0, -1, 0), .005)
        if C.lod == 0:
            with put(mb, 0, -y-.006, lerp(z1, z0, .76), 0, 90):
                kh_turn(mb, [(.011, 0, .6), (.010, .004, 1.3), (.006, .003, .3), (0, .001, .12)], 10)
    X, sr = w*seal_at, min(.046, h*.10)
    with tint(mb, KH_RIB):                                                                  # nastro della Cancelleria: se si apre il coperchio si strappa
        kh_bar(mb, [(X, -y*.55, top+.0005), (X, -y-q-.001, top+.0005), (X, -y-q-.001, hb+.004), (X, -y-.004, hb-.014), (X, -y-.002, hb*.46)], (.026, 0, 0), .003, 1.)
    with put(mb, X, -y-.004, hb*.80, 0, 90):
        kh_seal(mb, R, sr)


def y_chest_stack(R):
    """Tre forzieri sigillati in attesa dell'archivista: due a terra e il piu' piccolo sopra quello grande."""
    mb = MB()
    with put(mb, -.48, 0, 0, 6):
        kh_chest(mb, R, .84, .50, .55)
    with put(mb, .50, .04, 0, -9):
        kh_chest(mb, R, .70, .44, .46, -.20)
    with put(mb, -.40, .02, .55, -14):
        kh_chest(mb, R, .54, .36, .36)
    kh_hidden(mb, R, .2, -.48)
    return mb, []


# ---------- carte
def kh_ream(mb, R, hx_, hy_, z, h, tone, lay=9):
    """Risma: fogli a mano sovrapposti, bordi sfrangiati di un paio di millimetri, tono che cambia da foglio a foglio."""
    lay = f_lod(lay, 3, 1)
    for i in range(lay):
        a, b = z+h*i/lay, z+h*(i+1)/lay
        e = [R.uniform(0, .0055) for _ in range(4)]
        x0, x1, y0, y1 = -hx_+e[0], hx_-e[1], -hy_+e[2], hy_-e[3]
        k = tone*R.uniform(.80, 1.02)
        c = [(x, y, q) for q in (a, b) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
        for f in F:
            kh_face(mb, [c[j] for j in f], [k*(.80 if j < 4 else 1.05) for j in f])


def kh_scroll(mb, R, a, b, r, tie=True, burnt=False):
    """Pergamena arrotolata: tubo appena ovale, in testa si vedono i giri interni sfalsati; legaccio rosso con sigillino."""
    g = r*.16
    with kh_axis(mb, a, b) as L, tint(mb, KH_PAPER):
        e = [R.uniform(-.004, .004) for _ in range(4)]
        head = lambda z, s: [(r, z, 1.), (r-g*.5, z, 1.15), (r-g*.6, z-s*.016, .35), (r*.66, z-s*.016, .35), (r*.66, z+s*e[0], .95), (r*.66-g*.5, z+s*e[0], 1.1), (r*.66-g*.6, z-s*.016, .3), (r*.34, z-s*.016, .3), (r*.34, z+s*e[1], .9), (r*.2, z+s*e[1], 1.05), (r*.17, z-s*.012, .25), (0, z-s*.012, .2)]
        if C.lod:
            head = lambda z, s: [(r, z, 1.), (r*.5, z-s*.006, .5), (0, z-s*.008, .3)]
        bump = [(r*1.012, L*.3, 1.04), (r*.99, L*.62, 1.)]
        kh_turn(mb, head(0, -1)[::-1]+bump+head(L, 1), 14, mod=lambda a_, z: 1+.03*math.sin(a_*2+z*3), lod=(8, 5))
        if C.lod == 0:                                                                      # lembo del foglio lungo tutto il rotolo
            p = [(r*1.0*math.cos(q), r*1.0*math.sin(q)) for q in (.9, 1.35)]
            o = (r+.0035)
            vs = [(p[0][0], p[0][1], 0), (p[0][0], p[0][1], L), (o*math.cos(1.35), o*math.sin(1.35), L-.002), (o*math.cos(1.35), o*math.sin(1.35), .004), (r*.97*math.cos(1.37), r*.97*math.sin(1.37), L-.002), (r*.97*math.cos(1.37), r*.97*math.sin(1.37), .004)]
            mb.add(vs, [(0, 3, 2, 1), (3, 5, 4, 2)], [kh_uv(PLASTER, v[2], v[0]) for v in vs], [1., 1., 1.12, 1.12, .5, .5], smooth=False)
        if tie:
            with tint(mb, KH_RIB):
                z = L*.5
                kh_turn(mb, [(r*1.0, z-.013, .6), (r*1.07, z-.011, 1.), (r*1.07, z+.011, 1.05), (r*1.0, z+.013, .6)], 14, lod=(8, 5))


def y_papers(R):
    """Vassoio dell'archivista: tre risme legate a croce col nastro rosso e il sigillo, e tre pergamene arrotolate che si reggono fra loro."""
    mb = MB()
    zb = .012
    for i in range(f_lod(2, 1, 1)):                                                         # fondo e sponde: il vassoio regge i rotoli oltre il bordo del forziere
        n = f_lod(2, 1, 1)
        f_board(mb, R, (.175, -.0125-.20+.40*(i+.5)/n, zb/2), (.880, .398/n, zb), 0, KH_TRAY, seg=f_lod(4, 1, 1), bev=.002, wear=.001)
    if C.lod < 2:
        for y in (-.2065, .1815):
            f_board(mb, R, (.175, y, .020), (.880, .012, .040), 0, KH_TRAY, seg=f_lod(4, 1, 1), bev=.003, wear=.003)
        for x in (-.259, .609):
            f_board(mb, R, (x, -.0125, .024), (.012, .376, .048), 1, KH_TRAY, seg=f_lod(2, 1, 1), bev=.003, wear=.003)
    H, y0 = .066, -.0125
    for i, tone in enumerate((.92, 1., 1.06)):
        with put(mb, R.uniform(-.002, .002), y0+R.uniform(-.002, .002), zb+H*i, R.uniform(-1.1, 1.1)), tint(mb, (KH_PAPER, '#DCCBA2', KH_PAPER)[i]):
            kh_ream(mb, R, .238, .168, .001, H-.0015, tone)
    top = zb+3*H
    with put(mb, 0, y0, 0), tint(mb, KH_RIB):
        a, b, w = .2415, .1735, .034
        kh_bar(mb, [(-a, 0, zb+.001), (-a, 0, top), (a, 0, top), (a, 0, zb+.001)], (0, -w, 0), -.0016, 1., ends=False)
        kh_bar(mb, [(.03, -b, zb+.001), (.03, -b, top+.0016), (.03, b, top+.0016), (.03, b, zb+.001)], (w, 0, 0), -.0016, 1.04, ends=False)
    with put(mb, .03, y0, top+.003, 24):
        kh_seal(mb, R, .040, KH_WAX, .085)
    r = .044
    for x, y, z in ((.445, -.080, zb+r*1.03), (.430, .012, zb+r*1.03), (.436, -.034, zb+r*1.03+.0772)):
        s = R.uniform(-.004, .004)
        L = .150 if z < .1 else .143
        kh_scroll(mb, R, (x-L, y-s, z), (x+L, y+s, z), r)
    kh_hidden(mb, R, .10)
    return mb, []


# ---------- cippi con catena
def kh_chain(mb, a, b, s, pitch=.070, r=.0085):
    """Catena vera fra due occhielli: maglie ovali alternate di piatto e di taglio, appese in curva. Da lontano un tondino."""
    a, b = Vector(a), Vector(b)
    f = lambda t: a.lerp(b, t)-Vector((0, 0, s*4*t*(1-t)))
    if C.lod:
        m = f_lod(1, 10, 5)
        P = [f(i/m) for i in range(m+1)]
        f_tube(mb, P, .017, col=None, n=4, k=1, reg=PLASTER, caps=False)
        return
    m = 200
    P = [f(i/m) for i in range(m+1)]
    acc = [0.]
    for p, q in zip(P, P[1:]):
        acc.append(acc[-1]+(q-p).length)
    n = max(2, round(acc[-1]/pitch))
    at = lambda d: P[min(m, next((i for i, q in enumerate(acc) if q >= d-1e-9), m))]
    for i in range(n):
        p, q = at(acc[-1]*i/n), at(acc[-1]*(i+1)/n)
        T = (q-p).normalized()
        S = Vector((0, 1, 0))
        N = S if i % 2 else T.cross(S).normalized()
        kh_ring(mb, (p+q)/2, T, N, (q-p).length/2+r*1.15, .026, r, 10, 4, .95 if i % 2 else 1.08)


def y_chain_stones(R):
    """Tre cippi di calcare a testa bombata uniti da catene: zoccolo, fusto a spigoli smussati, cappello, pomo di ferro impiombato, occhielli murati."""
    mb = MB()
    for x in (-1.5, 0, 1.5):
        kh_block(mb, R, x-.17, x+.17, -.17, .17, 0, .115, .013, 1., wear=1.3, side=4, foot=True)
        kh_block(mb, R, x-.142, x+.142, -.142, .142, .113, .148, .012, 1.04, side=3)
        kh_block(mb, R, x-.120, x+.120, -.120, .120, .146, .785, .020, 1.04, wear=1.1, side=3, top=False, taper=.006)
        kh_block(mb, R, x-.133, x+.133, -.133, .133, .772, .802, .008, .98, side=3, top=False)
        kh_block(mb, R, x-.150, x+.150, -.150, .150, .800, .868, .012, 1.10, wear=1.2, side=4)
        if C.lod < 2:                                                                       # testa a padiglione basso: l'acqua scola
            P = [(x-.136, -.136), (x+.136, -.136), (x+.136, .136), (x-.136, .136)]
            Q = [(x-.043, -.043), (x+.043, -.043), (x+.043, .043), (x-.043, .043)]
            for i in range(4):
                j = (i+1) % 4
                kh_face(mb, [(*P[i], .866), (*P[j], .866), (*Q[j], .902), (*Q[i], .902)], [1.0, 1.0, 1.16, 1.16], 'lime')
        with tint(mb, KH_IRON):
            kh_turn(mb, [(.064, .894, .6), (.064, .908, 1.1), (.034, .914, .8), (.030, .924, .75), (.050, .938, .9), (.063, .960, 1.1), (.058, .984, 1.25), (.036, 1.006, 1.3), (.012, 1.018, 1.3), (0, 1.020, 1.2)], 16, c=(x, 0, 0), sharp=50, lod=(8, 6))
            for s in ((-1, 1) if x == 0 else (-1,) if x > 0 else (1,)):                     # rosetta e occhiello a cui la catena si aggancia
                with put(mb, x+s*.1165, 0, .72, 0 if s > 0 else 180, 0, 90):
                    kh_turn(mb, [(.034, 0, .6), (.033, .006, 1.), (.022, .011, 1.15), (0, .012, 1.)], 10, lod=(6, 5))
                if C.lod < 2:
                    kh_ring(mb, (x+s*.146, 0, .72), (1, 0, 0), (0, 0, 1), .020, .021, .0075, 10, 5, 1.05)
    with tint(mb, KH_IRON):
        for a, b in ((-1.5, 0), (0, 1.5)):
            kh_chain(mb, (a+.150, 0, .706), (b-.150, 0, .706), .20)
    kh_hidden(mb, R, .4)
    return mb, []


# ---------- colonna della campana
def y_bell_post(R):
    """Colonna di calcare a conci con due gradoni, fascia e capitello; in cima la lanterna a sei vetri, di lato la campana sul braccio col tirante di corda."""
    mb = MB()
    mb.M = Matrix.Rotation(.006, 4, 'Z')                                                  # nessuno spigolo sui piani di simmetria: line_backs non vede falsi rovesci
    cu = f_lod(1, 1, 0)
    if cu:                                                                                  # gradone basso: quattro conci attorno al nucleo, giunti a girandola
        for i, (a, b, c, d) in enumerate(((-.55, .17, -.55, -.17), (.172, .55, -.55, .17), (-.17, .55, .172, .55), (-.55, -.172, -.168, .55))):
            kh_block(mb, R, a, b, c, d, 0, .30, .018, 1., wear=1.4, side=4, foot=True)
    else:
        kh_block(mb, R, -.55, .55, -.55, .55, 0, .30, k=1., foot=True)
    kh_block(mb, R, -.42, .42, -.42, .42, .298, .535, .018, 1.06, wear=1.3, side=5)
    if cu:
        kh_block(mb, R, -.355, .355, -.355, .355, .533, .60, .022, 1.08, side=4)
        kh_block(mb, R, -.295, .295, -.295, .295, .598, .680, .026, 1.06, side=3)
    z = [.533 if not cu else .678, 1.18, 1.70]
    for a, b in zip(z, z[1:]):
        kh_block(mb, R, -.24, .24, -.24, .24, a, b-.002, .022, 1.05, wear=.9, side=3)
    if cu:                                                                                  # fascia modanata a meta' fusto
        kh_block(mb, R, -.285, .285, -.285, .285, 1.698, 1.742, .010, .98, side=3)
        kh_block(mb, R, -.330, .330, -.330, .330, 1.740, 1.822, .014, 1.14, wear=1.2, side=4)
        kh_block(mb, R, -.280, .280, -.280, .280, 1.820, 1.860, .024, 1.10, side=3)
    else:
        kh_block(mb, R, -.33, .33, -.33, .33, 1.70, 1.86, k=1.14)
    z = f_lod([1.858, 2.32, 2.76, 3.02], [1.858, 2.44, 3.02], [1.86, 3.1])
    for a, b in zip(z, z[1:]):
        kh_block(mb, R, -.235, .235, -.235, .235, a, b-.002, .022, 1.05, wear=.8, side=3)
    if cu:                                                                                  # capitello: gola, listello, abaco
        for h_, a, b, k in ((.265, 3.018, 3.060, .96), (.305, 3.058, 3.110, 1.02), (.335, 3.108, 3.150, 1.08)):
            kh_block(mb, R, -h_, h_, -h_, h_, a, b, .014, k, side=3, top=False)
    kh_block(mb, R, -.36, .36, -.36, .36, 3.148 if cu else 3.1, 3.30, .016, 1.16, wear=1.2, side=5)
    # lanterna esagona: base, vetri accesi, montanti, traversi, tetto a sei falde e puntale
    pt = lambda r, i, z_: (r*math.cos(1.0472*i), r*math.sin(1.0472*i), z_)
    with tint(mb, '#FFC45C'):
        for i in range(6):
            q = [pt(.196, i, 3.345), pt(.196, i+1, 3.345), pt(.236, i+1, 3.745), pt(.236, i, 3.745)]
            mb.add(q, [(0, 1, 2, 3)], [uv(FIRE, .5, .25), uv(FIRE, .5, .25), uv(FIRE, .5, .7), uv(FIRE, .5, .7)], [1.]*4, smooth=False)
    with tint(mb, KH_IRON):
        kh_turn(mb, [(.262, 3.298, .6), (.262, 3.318, 1.15), (.232, 3.328, .9), (.226, 3.350, 1.1), (.18, 3.350, .7)], 6, smooth=False, lod=(6, 6))
        for i in range(6):
            with kh_axis(mb, pt(.205, i, 3.335), pt(.247, i, 3.755)) as L:
                kh_turn(mb, [(.014, 0, .9), (.014, L, 1.1)], f_lod(6, 4, 3), lod=(4, 3))
            if C.lod == 0:
                a, b = Vector(pt(.2215, i, 3.565)), Vector(pt(.2215, i+1, 3.565))
                n = Vector(pt(1, i+.5, 0))
                kh_bar(mb, [a+n*.001, b+n*.001], (0, 0, .013), .006, 1.05, ends=False)
                m0, m1 = Vector(pt(.198*.866, i+.5, 3.345)), Vector(pt(.238*.866, i+.5, 3.745))
                kh_bar(mb, [m0+n*.001, m1+n*.001], tuple(Vector((-n.y, n.x, 0))*-.013), .006, 1.05, ends=False)
        kh_turn(mb, [(.235, 3.735, .6), (.262, 3.742, .8), (.264, 3.772, 1.1), (.20, 3.775, .7)], 6, smooth=False, lod=(6, 6))
        kh_turn(mb, [(.20, 3.772, .4), (.365, 3.742, .5), (.380, 3.748, 1.2), (.372, 3.764, 1.15), (.235, 3.868, .95), (.150, 3.962, 1.), (.095, 4.060, 1.08), (.074, 4.066, 1.2), (.058, 4.090, .8)], 6, smooth=False, lod=(6, 6))
        if C.lod == 0:                                                                      # costolature sulle sei falde
            for i in range(6):
                f_tube(mb, [pt(.376, i, 3.763), pt(.239, i, 3.872), pt(.154, i, 3.966), pt(.090, i, 4.068)], .010, .007, col=None, n=5, k=2, reg=PLASTER)
        kh_turn(mb, [(.058, 4.085, .8), (.066, 4.100, 1.1), (.040, 4.118, .8), (.024, 4.135, .8), (.038, 4.160, 1.15), (.038, 4.175, 1.2), (.016, 4.198, .8), (.013, 4.230, 1.), (0, 4.340, 1.3)], 10, sharp=60, lod=(6, 4))
        # braccio murato: piastra con quattro chiodi, mensola quadra, saetta curva e ricciolo in punta
        zb = 2.55
        kh_box(mb, .232, .246, -.060, .060, 2.10, 2.66, 1., bottom=True)
        kh_nails(mb, [(.246, s*.036, z_) for s in (-1, 1) for z_ in (2.135, 2.33, 2.625)], (1, 0, 0), .012)
        kh_box(mb, .24, .860, -.017, .017, zb-.019, zb+.019, 1.05, bottom=True)
        kh_face(mb, [(.860, -.017, zb-.019), (.860, .017, zb-.019), (.860, .017, zb+.019), (.860, -.017, zb+.019)], 1.)
        f_tube(mb, [(.244, 0, 2.165), (.37, 0, 2.20), (.49, 0, 2.33), (.545, 0, zb-.012)], .015, col=None, n=6, k=4, reg=PLASTER)
        if C.lod < 2:
            f_tube(mb, [(.36, 0, 2.215), (.335, 0, 2.31), (.375, 0, 2.375), (.425, 0, 2.345), (.412, 0, 2.30), (.385, 0, 2.312)], .010, .007, col=None, n=5, k=3, reg=PLASTER)
            f_tube(mb, [(.845, 0, zb), (.880, 0, zb+.012), (.889, 0, zb+.050), (.862, 0, zb+.072), (.838, 0, zb+.052), (.850, 0, zb+.036)], .012, .008, col=None, n=5, k=3, reg=PLASTER)
        # campana: staffa sul braccio, ceppo, corona, vaso con filetti, battaglio
        bx = .70
        kh_bar(mb, [(bx, -.027, 2.455), (bx, -.027, zb+.020), (bx, .027, zb+.020), (bx, .027, 2.455)], (.034, 0, 0), -.006, 1., both=True)
        if C.lod == 0:
            with kh_axis(mb, (bx, -.040, 2.470), (bx, .040, 2.470)) as L:
                kh_turn(mb, [(0, 0, .8), (.011, 0, 1.), (.011, L, 1.1), (0, L, .9)], 8)
        kh_turn(mb, [(0, 2.128, .6), (.020, 2.134, .9), (.026, 2.152, 1.), (.018, 2.172, .9), (.008, 2.186, .8), (.007, 2.33, .8)], 8, c=(bx, 0, 0), sharp=70, lod=(5, 4))
    with tint(mb, KH_BRASS):
        kh_turn(mb, [(.030, 2.29, .3), (.075, 2.27, .3), (.110, 2.205, .35), (.146, 2.160, .5), (.158, 2.153, .9), (.168, 2.156, 1.1), (.168, 2.166, 1.2), (.146, 2.190, 1.), (.130, 2.202, .75), (.131, 2.210, 1.2), (.126, 2.215, .8),
                     (.108, 2.270, 1.), (.098, 2.335, 1.05), (.099, 2.345, 1.25), (.094, 2.352, .8), (.088, 2.385, 1.1), (.066, 2.420, 1.2), (.034, 2.436, 1.2), (.024, 2.440, .8), (.022, 2.462, 1.), (.014, 2.482, 1.1), (0, 2.486, 1.1)],
                24, c=(bx, 0, 0), sharp=55, lod=(12, 6))
    if C.lod < 2:                                                                           # tirante: dal battaglio fino all'altezza della mano, col nodo
        f_rope(mb, [(bx, 0, 2.140), (bx+.004, .003, 1.85), (bx-.003, 0, 1.52), (bx, .002, 1.36)], .0085, k=3)
        with tint(mb, '#C2A06A'):
            kh_turn(mb, [(0, 1.325, .7), (.016, 1.330, .8), (.023, 1.348, 1.), (.020, 1.368, 1.1), (.008, 1.380, .9)], 8, c=(bx, .002, 0), sharp=80)
        with tint(mb, KH_RIB):
            kh_turn(mb, [(0, 1.246, .5), (.020, 1.244, .6), (.017, 1.290, .95), (.012, 1.318, 1.1), (.013, 1.330, .8)], 8, c=(bx, .002, 0), sharp=60)
    kh_hidden(mb, R, .4)
    return mb, []


# ---------- bacile delle ceneri
def kh_lump(mb, R, p, s, col, k=1.):
    """Tizzone o grumo: sei spicchi irregolari, piu' piccolo e leggero di un masso."""
    with tint(mb, col), put(mb, *p, R.uniform(0, 360), R.uniform(-20, 20), R.uniform(-20, 20)):
        q = [R.uniform(.75, 1.2) for _ in range(6)]
        kh_turn(mb, [(0, -s*.5, .6), (s*.8, -s*.3, .7), (s, s*.05, 1.), (s*.55, s*.42, 1.25), (0, s*.5, 1.3)], 6, mod=lambda a, z: q[int(round(a/1.0472)) % 6], smooth=False, lod=(4, 3))


def y_ash_basin(R):
    """Bacile dove la Cancelleria brucia le carte: piede ottagono, fusto col nodo, coppa a baccelli scolpiti, labbro tondo sbeccato; dentro cenere, tizzoni,
    lembi bruciati, un rotolo mezzo arso e sigilli spezzati."""
    mb = MB()
    mb.M = Matrix.Rotation(.006, 4, 'Z')                                                  # nessuno spigolo sui piani di simmetria: line_backs non vede falsi rovesci
    sd = R.uniform(0, 90)
    lob = lambda a, z: 1+(.115*abs(math.cos(a*7))**.8-.075)*min(1., max(0., (z-.55)/.08))*min(1., max(0., (.835-z)/.05))
    chip = lambda a, z: 1-(z > .90)*.034*max(0., n3((math.cos(a)*1.5, math.sin(a)*1.5, z), 2.6, sd)*2.5-.55)
    with tint(mb, KH_STONE):
        kh_turn(mb, [(.352, 0, .62), (.358, .012, .72), (.358, .062, 1.), (.345, .078, 1.18), (.300, .082, 1.05), (0, .082, .9)], 8, a0=math.pi/8, smooth=False, lod=(8, 6))
        kh_turn(mb, [(.292, .080, .6), (.298, .096, .95), (.290, .116, 1.15), (.252, .126, .85), (.205, .150, .80), (.176, .186, .85), (.160, .235, .95), (.152, .300, 1.), (.150, .345, .95)], 28, sharp=55, lod=(12, 7))
        kh_turn(mb, [(.150, .345, .7), (.178, .358, .95), (.190, .380, 1.15), (.184, .402, 1.15), (.156, .418, .8), (.146, .432, .75), (.150, .470, .92), (.158, .505, .8)], 28, sharp=60, lod=(12, 7))
        kh_turn(mb, [(.140, .498, .6), (.186, .510, .95), (.188, .524, 1.08), (.182, .536, .72), (.222, .562, .80), (.290, .618, .88), (.362, .690, .96), (.425, .765, 1.02), (.468, .825, 1.02), (.486, .842, .72)],
                56, mod=lob, sharp=48, lod=(16, 8), dark=2.2)
        kh_turn(mb, [(.486, .842, .62), (.496, .856, .8), (.496, .880, .98), (.512, .892, .82), (.538, .910, .95), (.550, .934, 1.08), (.548, .958, 1.18), (.530, .977, 1.24), (.506, .980, 1.16), (.484, .968, .92), (.468, .935, .66), (.445, .880, .48), (.400, .820, .36)],
                56, mod=chip, sharp=48, lod=(16, 8))
    # letto di cenere: cumulo basso, piu' alto verso il fondo, bordo che risale sul bacile
    ash = lambda x, y: .866+.034*math.exp(-((x+.06)**2+(y-.08)**2)/.035)+.016*n3((x, y, 0), 7., sd)+.007*n3((x, y, 2), 22., sd)
    n, m = f_lod(24, 12, 8), f_lod(6, 3, 1)
    vs, cs = [(0, 0, ash(0, 0))], [1.]
    for j in range(1, m+1):
        for i in range(n):
            q, a = .452*j/m, 6.2832*i/n
            x, y = q*math.cos(a), q*math.sin(a)
            vs.append((x, y, ash(x, y)))
            cs.append((.92+.55*n3((x, y, 5), 5., sd))*(.62 if j == m else 1.))
    with tint(mb, '#8C867E'):
        mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], [kh_uv(PLASTER, p[0], p[1]) for p in vs], cs)
    for i in range(f_lod(26, 9, 0)):
        a, q = R.uniform(0, 6.28), .36*math.sqrt(R.random())
        x, y = q*math.cos(a), q*math.sin(a)
        s = R.uniform(.012, .030)
        kh_lump(mb, R, (x, y, ash(x, y)+s*.15), s, '#4A4440' if i % 4 else '#6A625A')
    if C.lod < 2:
        with put(mb, -.02, .05, 0, 28):                                                     # rotolo arso a meta', posato nel cumulo
            z = ash(-.02, .05)+.022
            kh_scroll(mb, R, (-.155, 0, z), (.13, 0, z+.006), .032, tie=False)
            with kh_axis(mb, (.095, 0, z+.005), (.150, 0, z+.0065)) as L, tint(mb, '#3E3530'):
                kh_turn(mb, [(.0330, 0, 1.3), (.0350, L*.12, 1.), (.0345, L*.7, .7), (.027, L, .9), (.016, L*.7, .4), (0, L*.6, .3)], 14, mod=lambda a, z_: 1+.05*math.sin(a*5+1)*(z_ > .01), lod=(8, 5))
        for i in range(f_lod(13, 5, 0)):                                                    # lembi di carta accartocciati, orlo nero
            a, q = R.uniform(0, 6.28), lerp(.14, .39, math.sqrt(R.random()))
            x, y, w, l = q*math.cos(a), q*math.sin(a), R.uniform(.022, .042), R.uniform(.03, .055)
            with put(mb, x, y, ash(x, y)+.004, R.uniform(0, 360), R.uniform(-14, 14), R.uniform(-14, 14)), tint(mb, KH_PAPER if i % 3 else '#B79A6A'):
                P = [(sx*w*R.uniform(.55, 1.05), (t-1)*l*R.uniform(.8, 1.1), .003+(0, .003, R.uniform(.008, .022))[t]+R.uniform(0, .006)) for t in range(3) for sx in (-1, 1)]
                K = [(.16, .13, .11), .75, 1., .95, .9, (.18, .14, .12)]
                F = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]
                U = [kh_uv(PLASTER, p[0], p[1]) for p in P]
                mb.add(P, F, U, K, smooth=False)
                mb.add([(p[0], p[1], p[2]-.0012) for p in P], [f[::-1] for f in F], U, [.5]*6, smooth=False)
        for x, y, rz in ((.215, -.175, 20), (-.235, -.150, 130)):                           # sigilli staccati prima del rogo, uno colato
            with put(mb, x, y, ash(x, y)+.004, rz, 9, -6):
                kh_seal(mb, R, .036)
    kh_hidden(mb, R, .3)
    return mb, []


FINE_KIT.update({"hold_bollard_iron": y_bollard_iron, "hold_bollard_seal": y_bollard_seal, "hold_chest_stack": y_chest_stack, "hold_papers": y_papers,
                 "hold_chain_stones": y_chain_stones, "hold_bell_post": y_bell_post, "hold_ash_basin": y_ash_basin})
