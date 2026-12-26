# Corderia tonda di Cedar Deep (cd_ring_east): qui si ritorcono e si provano le corde dei ponti sospesi, delle imbracature e dello scivolo dei tronchi.
# Le corde sono vera geometria: sezione a tre lobi che si avvita lungo il percorso (c55_rope). Nessun chiodo: incastri, cavicchi e legature.
C55_HONEY, C55_WOOD, C55_DARK = '#B07A44', '#8E5E38', '#66432C'
C55_NEW = '#DDB478'                                                                                # cedro appena segato
C55_OLD = ('#7C6248', '#6E5640', '#877055', '#75604C')                                             # assi di ponte stagionate
C55_HEMP = ('#CDA76A', '#BF985C', '#D8B67C')
C55_AGED = ('#9A7C54', '#8A6E4A', '#A4875E')
C55_GREEN, C55_BRICK, C55_OCHRE, C55_TEAL = '#5A7648', '#A8432F', '#C9923E', '#3E6E72'


# ---------- aiuti: corde
def c55_path(pts, ds):
    """Curva morbida per i punti dati, ricampionata a passo costante ds."""
    P = [Vector(p) for p in pts]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    D = []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]
        k = max(2, min(12, int((c-b).length/ds*2)))
        for j in range(k):
            t = j/k
            D.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    D.append(P[-2])
    S = [0.]
    for a, b in zip(D, D[1:]):
        S.append(S[-1]+(b-a).length)
    m = max(2, round(S[-1]/ds))
    out, i = [], 0
    for q in range(m+1):
        s = S[-1]*q/m
        while i < len(D)-2 and S[i+1] < s:
            i += 1
        out.append(D[i].lerp(D[i+1], (s-S[i])/max(1e-9, S[i+1]-S[i])))
    return out


def c55_rope(mb, pts, r, cols=C55_HEMP, pitch=None, q=3):
    """Corda ritorta a tre capi: tubo a tre lobi; q = punti per lobo, cols = tinta dei tre capi. A ogni anello il solco avanza
    di una colonna e la diagonale della faccia lo segue: cosi' il capo gira liscio, senza scaglie."""
    n = 3*q
    pitch = pitch or r*9
    C_ = c55_path(pts, pitch/n)
    H = [hx(c) for c in cols]
    m = len(C_)
    T = (C_[1]-C_[0]).normalized()
    N = T.orthogonal().normalized()
    vs, us, cs = [], [], []
    for i, p in enumerate(C_):
        T = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized()
        N = (N-T*N.dot(T)).normalized()
        B = T.cross(N)
        w = .97+.05*math.sin(i*.37)+.03*math.sin(i*.13)
        for j in range(n+1):
            a = 2*math.pi*(j % n)/n
            e = (j-i) % n
            groove = e % q == 0
            k = r*(.76 if groove else 1.03)
            vs.append(p+(N*math.cos(a)+B*math.sin(a))*k)
            us.append(uv(PLASTER, .1+.8*tri_wave(i*.02), .1+.8*abs(2*j/n-1)))
            sh = w*(.50 if groove else 1.04)
            cs.append(tuple(z*sh for z in H[e//q]))
    fs = []
    for i in range(m-1):
        for j in range(n):
            a, b = i*(n+1)+j, (i+1)*(n+1)+j
            fs += [(a, a+1, b+1), (a, b+1, b)]
    fs += [tuple(range(n))[::-1], tuple((m-1)*(n+1)+j for j in range(n))]
    o, mb.t = getattr(mb, 't', None), None
    mb.add(vs, fs, us, cs)
    mb.t = o


def c55_wind(mb, a, b, rad, r, col, n=4, per=8):
    """Legatura: cordino avvolto stretto intorno all'asse a-b, a distanza rad."""
    a, b = Vector(a), Vector(b)
    v = b-a
    N = v.orthogonal().normalized()
    B = v.normalized().cross(N)
    turns = max(2, round(v.length/(r*2.05)))
    k = turns*per
    rad = rad/math.cos(math.pi/per)**.5                                                            # il poligono non deve tagliare dentro
    P = [a+v*(i/k)+(N*math.cos(6.2832*i/per)+B*math.sin(6.2832*i/per))*rad for i in range(k+1)]
    tube(mb, P, r, col=col, n=n, reg=PLASTER, k=1)


def c55_fray(mb, R, p, d, r, L, cols=C55_HEMP, wide=.5, cut=0):
    """Capo sfilacciato: i tre trefoli si aprono e ognuno finisce in fili sottili; i primi `cut` sono mozzati netti da una lama."""
    p, d = Vector(p), Vector(d).normalized()
    N = d.orthogonal().normalized()
    B = d.cross(N)
    for i in range(3):
        a = 6.2832*i/3+.5
        s = N*math.cos(a)+B*math.sin(a)
        if i < cut:
            e = p+d*L*.20+s*r*.75
            c55_rope(mb, [p-d*r*.8+s*r*.45, p+d*L*.10+s*r*.6, e], r*.52, (cols[i],)*3, q=2)
            rod(mb, e-d*.002, e+d*.0022, r*.50, '#EBD3A0', n=9, reg=PLASTER)                       # taglio chiaro e piatto
            continue
        m = p+d*L*.42+s*L*wide*.55
        c55_rope(mb, [p-d*r*.8+s*r*.45, p+d*L*.18+s*r*.9, m], r*.50, (cols[i],)*3, q=2)
        for j in range(4):
            b = a+R.uniform(-1.1, 1.1)
            e = N*math.cos(b)+B*math.sin(b)
            q = m+d*L*R.uniform(.35, .62)+e*L*wide*R.uniform(.15, .60)+Vector((0, 0, -L*.12))
            tube(mb, [m-(m-p)*.12, m.lerp(q, .5)+e*L*.06, q], r*.20, r*.09, tuple_hex(cols[i], 1.12), 4, PLASTER, 4)


def c55_pile(mb, x, y, z, r0, r, turns, layers=1, cols=C55_HEMP, tail=None, q=3):
    """Corda arrotolata in piano: spire dal fuori al dentro, strato su strato; tail = punti da cui arriva il capo."""
    P = [(x+a, y+b, z+c) for a, b, c in (tail or [])]
    for l in range(layers):
        for i in range(int(turns*12)+1):
            t = i/12
            k = t if l % 2 == 0 else turns-t
            R_ = r0-k*r*2.06
            a = 6.2832*(l*turns+t)
            P.append((x+R_*math.cos(a), y+R_*math.sin(a), z+r+l*r*1.9))
    c55_rope(mb, P, r, cols, q=q)


def c55_band(mb, x, y, z, a, b, col, h=.045, L=.17):
    """Nastro annodato intorno a una matassa: fascia chiusa, nodo davanti e due code."""
    def f(u, v):
        t, w = 6.2832*u, 6.2832*v
        k = (abs(math.cos(t))**3+abs(math.sin(t))**3)**(-1/3)
        o = .007*math.cos(w)
        return Vector((x+(a+o)*k*math.cos(t), y+(b+o)*k*math.sin(t), z+h/2*math.sin(w)))
    with tint(mb, col):
        sheet(mb, f, 20, 5, PLASTER, lambda u, v: .92+.12*math.sin(6.2832*v), lambda u, v: (.2+.5*tri_wave(2*u), .3+.2*v))
    yf = y-b-.012
    soft(mb, (x, yf, z-.021), (.046, .032, .042), col, 2.3, .06, 10, 6)
    for s in (-1, 1):
        for fl in (False, True):
            g = lambda u, v, s=s, fl=fl: Vector((x+s*(.004+.052*v)+.030*(u-.5), yf-.010-.010*math.sin(4*v+s)+(.003 if fl else 0), z-L*v*(1 if s < 0 else .76)))
            sheet(mb, g, 2, 7, PLASTER, lambda u, v: tuple(e*(1.06-.22*v) for e in hx(col)), lambda u, v: (.3+.1*u, .3+.3*v), flip=fl)


def c55_stone_box(mb, R, w, d, h, n=5):
    """Cassetta aperta piena di sassi: il peso che tiene tesa la corda."""
    box(mb, R, (0, 0, .015), (w, d, .03), C55_DARK, 0, bev=.005)
    for s in (-1, 1):
        for z in (.25, .75):
            box(mb, R, (0, s*(d/2-.012), h*z), (w, .024, h*.47), C55_WOOD, 0, bev=.006)
            box(mb, R, (s*(w/2-.012), 0, h*z), (.024, d-.05, h*.47), C55_HONEY, 1, bev=.006)
    box(mb, R, (0, 0, h*.42), (w-.05, d-.05, .02), '#4E4844', 0, bev=.002)                          # i sassi di sotto, in ombra
    for i in range(n):
        for s in (-1, 0, 1):
            x = lerp(-w/2+.075, w/2-.075, i/(n-1))+R.uniform(-.008, .008)
            soft(mb, (x, s*d*.29, h*.45), (w/n*.98, d*.31, h*R.uniform(.62, .86)), R.choice(C50_STONE), 2.7, .12, 12, 8)


# ---------- 1. la macchina per ritorcere
def c55_great_wheel(mb, R, r=.45, t=.13):
    """Ruota grande con l'asse lungo Z: corona dipinta con tre gole per le cinghie, dieci razze tornite, mozzo cerchiato."""
    g = []
    for i in range(3):
        z = (i-1)*.040
        g += [(r, z-.016, 1.), (r-.012, z-.006, .55), (r-.012, z+.006, .55), (r, z+.016, 1.)]
    turn(mb, [(r-.075, -t/2+.012, .75), (r-.065, -t/2, .9), (r-.008, -t/2, 1)]+g+[(r-.008, t/2, 1), (r-.065, t/2, .9), (r-.075, t/2-.012, .75), (r-.075, -t/2+.012, .75)], '#6B8258', reg=W_PAINT[1], n=40)
    turn(mb, [(0, -.105, .6), (.045, -.105, .9), (.052, -.07, 1), (.078, -.05, 1), (.082, 0, 1.05), (.078, .05, 1), (.052, .07, 1), (.045, .105, .9), (0, .105, .6)], C55_WOOD, n=22)
    for z in (-.062, .062):
        turn(mb, [(.052, z-.010, .7), (.066, z-.010, 1), (.066, z+.010, 1.1), (.052, z+.010, .8)], IRONC, reg=PLASTER, n=22)
    for i in range(10):
        with put(mb, 0, 0, 0, 36*i, 0, 90):
            turn(mb, [(.020, .06, .7), (.026, .10, 1), (.018, .125, .8), (.025, .15, 1), (.021, .25, 1), (.017, .33, 1), (.022, .345, .85), (.022, r-.066, .8)], C55_HONEY, n=9)


def c55_belt(mb, x, C0, r0, C1, r1, col):
    """Cinghia di canapa chiusa intorno a due pulegge, nel piano YZ alla quota x."""
    d = Vector((C1[0]-C0[0], C1[1]-C0[1]))
    phi = math.atan2(d.y, d.x)
    be = math.acos((r0-r1)/d.length)
    P = []
    for i in range(37):
        a = phi+be+(6.2832-2*be)*i/36
        P.append((x, C0[0]+r0*math.cos(a), C0[1]+r0*math.sin(a)))
    for i in range(9):
        a = phi-be+2*be*i/8
        P.append((x, C1[0]+r1*math.cos(a), C1[1]+r1*math.sin(a)))
    P.append(P[0])
    tube(mb, P, .0075, col=col, n=5, reg=PLASTER, k=1)


def p_c55_rope_walk(R):
    """La macchina che fa le corde dei ponti: uno gira la manovella, la ruota fa girare tre ganci, i tre trefoli si torcono e,
    passata la pigna scanalata, si chiudono da soli in una corda sola. La slitta coi sassi tiene il tiro e avanza mentre la corda si accorcia."""
    mb = MB()
    cz = .56
    hooks = [(0, 1.165), (-.150, 1.100), (.150, 1.100)]                                             # y, z; angoli 90, 210, 330 visti lungo l'asse
    xf = (-1.325, -1.065)
    # cavalletto: due telai a capra uniti da due pattini
    for s in (-1, 1):
        box(mb, R, (-1.13, s*.335, .035), (.66, .075, .07), C55_DARK, 0, bev=.014)
    for x in xf:
        for s in (-1, 1):
            seg(mb, R, (x, s*.335, .05), (x, s*.215, 1.10), (.065, .046), C55_WOOD, .010)
            c55_wind(mb, (x, s*.300, .34), (x, s*.292, .42), .044, .0075, C55_HEMP[0])
        box(mb, R, (x, 0, cz), (.044, .60, .115), C55_HONEY, 1, bev=.012)
        box(mb, R, (x, 0, 1.125), (.044, .50, .190), C55_HONEY, 1, bev=.016)
        for y in (-.215, .215):
            rod(mb, (x-.040, y, 1.13), (x+.040, y, 1.13), .012, C55_DARK, n=8)                     # cavicchi
    for s in (-1, 1):                                                                              # cunei che stringono la trave dell'asse
        box(mb, R, (xf[1]+.034, s*.10, cz+.066), (.05, .05, .020), C55_DARK, 1, bev=.004)
    with put(mb, -1.195, 0, cz, 0, 0, 90):
        c55_great_wheel(mb, R)
    rod(mb, (-1.40, 0, cz), (-1.025, 0, cz), .021, IRONC, n=14)
    # manovella
    with put(mb, -1.385, 0, cz, 0, 28):
        seg(mb, R, (0, 0, -.045), (0, 0, .235), (.046, .026), C55_DARK, .008)
        with put(mb, -.008, 0, .205, 0, 0, -90):
            turn(mb, [(.012, 0, .7), (.012, .010, .8), (.021, .016, .9), (.025, .050, 1.05), (.020, .090, 1), (.023, .112, 1), (.014, .122, .9), (0, .124, .8)], C55_HONEY, n=14, sm=1)
    # tre pulegge, cinghie e ganci
    for i, (y, z) in enumerate(hooks):
        x = -1.195+(i-1)*.040
        rod(mb, (-1.355, y, z), (-1.010, y, z), .0095, IRONC, n=9)
        with put(mb, x, y, z, 0, 0, 90):
            turn(mb, [(0, -.017, .6), (.038, -.017, .9), (.038, -.010, 1), (.027, -.003, .6), (.027, .003, .6), (.038, .010, 1), (.038, .017, .9), (0, .017, .6)], C55_BRICK, n=18)
        c55_belt(mb, x, (0, cz), .440, (y, z), .031, '#D9C290')
        turn_x = -1.036
        with put(mb, turn_x, y, z, 0, 0, 90):
            turn(mb, [(.010, 0, .6), (.024, 0, .9), (.024, .012, 1), (.012, .020, .9)], C55_DARK, n=12)
        tube(mb, [(-1.015, y, z), (-.990, y, z+.010), (-.965, y, z+.030), (-.938, y, z+.016), (-.938, y, z-.014), (-.965, y, z-.024)], .0075, .004, IRONC, 7, PLASTER)
    # asse della corda, pigna, trefoli
    A, B = Vector((-.935, 0, 1.123)), Vector((1.125, 0, .985))
    ax = (B-A).normalized()
    up = Vector((-ax.z, 0, ax.x))
    side = Vector((0, 1, 0))
    L = (B-A).length
    s0, s1 = 1.10, 1.27                                                                             # inizio e fine della pigna lungo l'asse
    rs, off = .0170, .0200
    cols = ((C55_BRICK,)*3, C55_HEMP, (C55_HEMP[2],)*3)
    at = lambda s, a, q: A+ax*s+(side*math.cos(a)+up*math.sin(a))*q
    for i, (y, z) in enumerate(hooks):
        a0 = math.radians((90, 210, 330)[i])
        P0 = Vector((-.945, y, z))
        E = at(s0, a0, .066)
        P = [P0.lerp(E, t/12) for t in range(12)]
        for t in range(5):
            P.append(at(lerp(s0, s1, t/4), a0, lerp(.066, off+.006, t/4)))
        s = s1+.012
        while s < L:
            P.append(at(s, a0-6.2832*(s-s1)/.165, off))
            s += .0165
        c55_rope(mb, P, rs, cols[i], pitch=.140, q=3)
        c55_wind(mb, P0+Vector((.030, -.0012*y, 0)), P0+Vector((.080, -.05*y, -.002)), .019, .0055, C55_TEAL)
        ring_rod(mb, P0+Vector((.004, 0, .002)), .021, .0085, cols[i][0], 12, 'y', PLASTER)
    def cone(u, v):
        a = 6.2832*u
        c = min(abs(math.remainder(a-math.radians(g), 2*math.pi)) for g in (90, 210, 330))
        k = lerp(.080, .034, v**1.1)
        k -= .026*math.exp(-(c*k/.016)**2)
        k *= (.80 if v in (0, 1) else 1.)
        return at(lerp(s0-.018, s1+.004, v), a, k)
    with tint(mb, '#C98C50'):
        sheet(mb, cone, 48, 8, W_PAINT[1], lambda u, v: .70 if min(abs(math.remainder(6.2832*u-math.radians(g), 6.2832)) for g in (90, 210, 330)) < .20 else 1.05, lambda u, v: (.1+.6*v, tri_wave(6*u)))
        for v in (0, 1):
            ring = [cone(j/24, v) for j in range(24)]
            mb.add([sum(ring, Vector())/24]+ring, [(0, 1+j, 1+(j+1) % 24)[::1 if v else -1] for j in range(24)], [uv(W_PAINT[1], .5, .5)]*25, [.85]*25, smooth=False)
    # il carrellino che porta la pigna: scorre da se' quando la corda si chiude
    m = at((s0+s1)/2, 0, 0)
    for s in (-1, 1):
        seg(mb, R, (m.x-.20, s*.12, .028), (m.x+.20, s*.12, .028), (.045, .055), C55_DARK, .010)
    box(mb, R, (m.x, 0, .075), (.17, .32, .038), C55_HONEY, 1, bev=.010)
    with put(mb, m.x, 0, .09):
        turn(mb, [(.050, 0, .7), (.050, .020, 1), (.032, .045, .9), (.026, .12, 1), (.024, .60, 1), (.031, .74, .9), (.031, .80, 1), (.018, .815, .9), (.016, m.z-.09-.050, .8)], C55_WOOD, n=14)
    for s in (-1, 1):
        rod(mb, (m.x, s*.115, .085), (m.x, s*.016, .42), .014, C55_WOOD, n=8)
    c55_wind(mb, (m.x, 0, .395), (m.x, 0, .455), .036, .007, C55_HEMP[1])
    # slitta di testa: pattini, cassa di sassi, montante col gancio girevole
    for s in (-1, 1):
        curve_seg(mb, R, (.985, s*.21, .125), (1.00, s*.21, .035), (1.10, s*.21, .035), (.05, .055), C55_DARK)
        box(mb, R, (1.29, s*.21, .035), (.40, .05, .06), C55_DARK, 0, bev=.010)
    for x in (1.10, 1.42):
        box(mb, R, (x, 0, .083), (.075, .50, .040), C55_WOOD, 1, bev=.010)
    with put(mb, 1.335, 0, .10):
        c55_stone_box(mb, R, .30, .44, .20, 3)
    box(mb, R, (1.155, 0, .575), (.058, .115, .97), C55_HONEY, 2, bev=.014)
    for s in (-1, 1):
        seg(mb, R, (1.155, s*.195, .10), (1.155, s*.045, .56), (.045, .042), C55_WOOD, .008)
    seg(mb, R, (1.445, 0, .10), (1.18, 0, .70), (.052, .042), C55_WOOD, .008)
    rod(mb, (1.120, 0, .985), (1.255, 0, .980), .012, IRONC, n=10)
    with put(mb, 1.186, 0, .982, 0, 0, 90):
        turn(mb, [(.012, 0, .6), (.030, 0, .9), (.030, .012, 1), (.013, .020, .9)], C55_DARK, n=12)
        turn(mb, [(.012, .050, .8), (.022, .056, 1), (.022, .072, 1), (0, .076, .9)], IRONC, reg=PLASTER, n=10)
    ring_rod(mb, (1.108, 0, .986), .023, .0085, IRONC, 14, 'y')
    c55_wind(mb, (1.018, 0, .9925), (1.086, 0, .9875), .040, .0065, C55_TEAL)
    # un ferro di riserva: trefolo gia' filato, arrotolato sul pattino
    c55_pile(mb, -.78, .20, 0, .15, .015, 2.5, 2, (C55_BRICK,)*3, q=2)
    return mb


# ---------- 2. la rastrelliera dei rocchetti
def c55_bobbin(mb, x, y, z, col, fill=1., L=.27):
    """Rocchetto grande su un bastone lungo X: due flange tornite e il filato a spire."""
    r = lerp(.050, .100, fill)
    with put(mb, x, y, z, 0, 0, 90):
        for s in (-1, 1):
            a, b = sorted((s*L/2, s*(L/2-.022)))
            turn(mb, [(.016, a, .7), (.108, a, .9), (.115, a+.006, 1.05), (.115, b-.006, 1.05), (.108, b, .9), (.016, b, .7)], C55_HONEY if s < 0 else '#A06C3C', n=15)
        turn(mb, [(.030, -L/2+.015, .7), (.030, L/2-.015, .7)], C55_WOOD, n=10)
        k = 10
        P = [(.028, -L/2+.022, .5)]
        for i in range(k):
            t = (i+.5)/k
            q = r*(1-.10*abs(2*t-1)**3)
            zz = lerp(-L/2+.024, L/2-.024, t)
            P += [(q-.006, zz-.0110, .62), (q, zz, 1.06)]
        P.append((.028, L/2-.022, .5))
        turn(mb, P, col, reg=PLASTER, n=15)
    return r


def p_c55_bobbin_rack(R):
    """Rastrelliera dei filati: dodici rocchetti nei colori dei ponti; i fili scendono tesi, il pettine li tiene in fila
    e l'occhiello li raccoglie nel primo trefolo, gia' arrotolato ai piedi."""
    mb = MB()
    y0 = -.145
    posts = (-.70, 0, .70)
    for x in posts:
        box(mb, R, (x, y0, .92), (.052, .070, 1.76), C55_WOOD, 2, bev=.012)
        box(mb, R, (x, -.205, .035), (.070, .39, .070), C55_DARK, 1, bev=.014)
        seg(mb, R, (x, -.355, .07), (x, -.165, .42), (.045, .040), C55_WOOD, .008)
        seg(mb, R, (x, y0-.02, .555), (x, -.385, .600), (.045, .045), C55_WOOD, .008)               # braccio del pettine
        box(mb, R, (x, -.060, 1.62), (.045, .12, .055), C55_DARK, 1, bev=.008)
        c55_wind(mb, (x, y0, 1.60), (x, y0, 1.665), .050, .0075, C55_HEMP[1])
    box(mb, R, (0, -.020, 1.62), (1.50, .038, .085), C55_WOOD, 0, bev=.010)
    box(mb, R, (0, y0, 1.785), (1.54, .115, .048), C55_HONEY, 0, bev=.014)
    c = dict(h=C55_HEMP[0], g=C55_GREEN, b=C55_BRICK, o=C55_OCHRE, t=C55_TEAL)
    rows = ((1.485, 'hgho', (1, .8, .95, .7)), (1.170, 'tbhg', (.9, 1, .55, .85)), (.855, 'ohtb', (.75, 1, 1, .12)))
    xs = (-.505, -.195, .195, .505)
    eye = Vector((-.13, -.352, .285))
    for j, (z, names, fills) in enumerate(rows):
        for q in (-1, 1):                                                                          # bastoni: si sfilano di lato per cambiare rocchetto
            a, b = sorted((q*.018, q*.765))
            rod(mb, (a, y0, z), (b, y0, z), .013, C55_HONEY, n=10)
            soft(mb, (q*.760, y0, z-.020), (.030, .042, .042), C55_DARK, 2.2, 0, 10, 6)
        for i, x in enumerate(xs):
            col = c[names[i]]
            r = c55_bobbin(mb, x, y0, z, col, fills[i])
            for s in (-1, 1):
                cx = x+(j-1)*.088+s*.022
                p = (x+s*.055, y0-r-.001, z)
                t = (cx, -.378, .640)
                tc = tuple_hex(col, 1.18)
                rod(mb, p, t, .0034, tc, n=4, reg=PLASTER)
                rod(mb, t, eye+Vector(((cx+.13)*.018, 0, .004)), .0034, tc, n=4, reg=PLASTER)
    # pettine
    box(mb, R, (0, -.378, .607), (1.50, .042, .036), C55_HONEY, 0, bev=.008)
    for i in range(33):
        x = lerp(-.704, .704, i/32)
        rod(mb, (x, -.378, .620), (x, -.378, .690), .0062, '#D9B27C', .0035, 5)
    # occhiello del primo trefolo
    box(mb, R, (0, -.352, .225), (1.44, .032, .070), C55_WOOD, 0, bev=.008)
    ring_rod(mb, eye, .021, .0085, IRONC, 14, 'z')
    rod(mb, (-.13, -.340, .255), (-.13, -.331, .285), .007, IRONC, n=8)
    mix = (C55_HEMP[0], C55_GREEN, C55_BRICK)
    c55_pile(mb, -.43, -.200, 0, .165, .0165, 2.6, 2, mix, [(.30, -.152, .285), (.30, -.176, .20), (.295, -.190, .06), (.24, -.10, .018), (.19, -.02, .0165)], 2)
    return mb


# ---------- 3. la parete delle matasse
def c55_hank(mb, x, ztop, r, a, H, loops, layers, cols, waist, tight, ribbon, q=3, pitch=None):
    """Matassa appesa a un piolo: spire continue, strozzate alla quota waist (0 in alto, 1 in basso) dal nastro."""
    yc = -.165
    def base(t):
        s = math.sin(t)
        d = (1-math.cos(t))/2
        k = 1-(1-tight)*math.exp(-((d-waist)/.13)**2)
        return Vector((math.copysign(abs(s)**.75, s)*a*k, 0, -H*d))
    P = []
    n = 22
    tot = loops*layers
    for i in range(tot*n+1):
        t = 6.2832*i/n
        p = base(t)
        d = base(t+.06)-base(t-.06)
        N = Vector((-d.z, 0, d.x)).normalized()
        if N.dot(p-Vector((0, 0, -H/2))) < 0:
            N = -N
        f = min(i/n, tot-1e-6)
        j = int(f)
        w = min(1, max(0, (f-j-.25)/.5))                                                           # si passa alla spira accanto nella parte bassa
        w = w*w*(3-2*w)
        g = lambda e: (lambda l, m: (m if l % 2 == 0 else loops-1-m, l))(*divmod(min(e, tot-1), loops))
        (m0, l0), (m1, l1) = g(j), g(j+1)
        ym, lay = lerp(m0, m1, w), lerp(l0, l1, w)
        o = lay*r*1.85+.006*math.sin(j*2.1+t)*(1-math.cos(t))
        P.append((x+p.x+N.x*o, yc+(ym-(loops-1)/2)*-r*2.04, ztop+r+p.z+N.z*o))
    P = P[3:-5]
    c55_rope(mb, P, r, cols, pitch, q)
    s = math.sin(math.acos(1-2*waist))**.75
    c55_band(mb, x, yc, ztop+r-H*waist, a*s*tight+(layers-1)*r*1.85+r+.014, loops*r*1.03+.018, ribbon)


def p_c55_coil_wall(R, w=1.90):
    """Le corde pronte: ogni matassa porta il nastro del ponte cui serve. Sull'ultimo piolo le due meta' della corda che ha ceduto:
    due trefoli sono strappati, il terzo e' tagliato netto da una lama. Nessuno l'ha buttata: e' una prova."""
    mb = MB()
    n = 11
    for i in range(n):                                                                             # tavolato dietro: petrolio scolorito, cime disuguali
        x = lerp(-w/2+w/n/2, w/2-w/n/2, i/(n-1))
        zl = .62+.018*((i*5) % 3)
        box(mb, R, (x, -.014, (zl+1.92)/2), (w/n-.006, .026, 1.92-zl), R.choice(('#6E8A88', '#648280', '#7A9490', '#5C7876')), 2, bev=.006)
    box(mb, R, (0, -.040, 1.775), (w, .040, .125), C55_WOOD, 0, bev=.014)
    box(mb, R, (0, -.036, .755), (w, .030, .070), C55_WOOD, 0, bev=.010)
    xs = [lerp(-w/2+.195, w/2-.185, i/4) for i in range(5)]
    for i, x in enumerate(xs):                                                                     # pioli di ramo, col mozzicone del rametto
        e = .012*(-1)**i
        tube(mb, [(x, -.030, 1.768), (x+e, -.15, 1.774), (x, -.265, 1.782), (x-e, -.318, 1.835)], .025, .016, '#94643C', 11, W_PAINT[1], wob=.12)
        rod(mb, (x, -.275, 1.785), (x+3*e, -.330, 1.768), .012, '#94643C', .009, 8, W_PAINT[1])
        soft(mb, (x-e, -.321, 1.822), (.030, .030, .022), '#DDB37A', 2.2, 0, 9, 6)
        box(mb, R, (x, -.066, 1.735), (.060, .016, .030), C55_DARK, 0, bev=.004)
    z = 1.797
    c55_hank(mb, xs[0], z, .0245, .112, .92, 3, 2, C55_HEMP, .42, .52, C55_GREEN, 2, .24)
    c55_hank(mb, xs[1], z, .0170, .125, 1.02, 3, 2, ('#B98F54', '#C79E62', '#B98F54'), .17, .60, C55_BRICK, 2, .185)
    c55_hank(mb, xs[2], z, .0135, .110, .78, 4, 2, (C55_HEMP[2], '#E2C894', C55_HEMP[2]), .50, .42, C55_OCHRE, 2, .165)
    c55_hank(mb, xs[3], z, .0205, .122, .96, 3, 2, (C55_HEMP[0], C55_HEMP[2], C55_TEAL), .28, .55, C55_TEAL, 2, .20)
    # la corda rotta
    x = xs[4]
    for y, za, zb, k in ((-.120, 1.23, 1.10, 1), (-.205, .985, 1.37, -1)):
        P = [(x-k*.085, y, za), (x-k*.088, y, za+.18), (x-k*.074, y, 1.62), (x-k*.045, y, z+.004), (x, y, z+.026), (x+k*.045, y, z+.004), (x+k*.070, y, 1.62), (x+k*.078, y, zb+.15), (x+k*.074, y, zb)]
        c55_rope(mb, P, .025, C55_AGED, q=3)
        c55_fray(mb, R, P[0], (-k*.15, -.10, -1), .025, .19, C55_AGED, .42, 1)
        c55_wind(mb, (x+k*.074, y, zb+.012), (x+k*.0755, y, zb+.070), .028, .006, C55_BRICK)
    tube(mb, [(x-.018, -.255, 1.80), (x-.010, -.268, 1.72), (x+.004, -.262, 1.60)], .0035, col=C55_BRICK, n=5, reg=PLASTER)
    tube(mb, [(x+.022, -.255, 1.80), (x+.018, -.268, 1.72), (x+.004, -.262, 1.60)], .0035, col=C55_BRICK, n=5, reg=PLASTER)
    with put(mb, x+.004, -.262, 1.545, 6, 90):                                                     # rondella di cedro con undici tacche
        turn(mb, [(0, -.007, .7), (.046, -.007, .8), (.050, 0, .7), (.046, .007, 1), (0, .007, 1.05)], '#DDB37A', n=22)
        for i in range(11):
            a = 6.2832*i/11
            rod(mb, (.028*math.cos(a), .028*math.sin(a), .0068), (.042*math.cos(a), .042*math.sin(a), .0068), .0022, C55_BRICK, n=4)
    return mb


# ---------- 4. il banco delle giunte
def c55_wax_spool(mb, Q):
    """Rocchetto di filo cerato color miele, un giro lento che scappa."""
    turn(mb, [(0, 0, .6), (.034, 0, .85), (.036, .005, 1), (.034, .010, .9), (.016, .013, .7), (.016, .072, .7), (.034, .075, .9), (.036, .080, 1.05), (.034, .085, 1), (.006, .085, .9), (.006, .070, .3), (0, .070, .3)], C55_HONEY, n=20)
    P = [(.015, .0125, .5)]
    for i in range(11):
        t = (i+.5)/11
        P += [(.025, lerp(.0135, .0715, t)-.0025, .65), (.0285, lerp(.0135, .0715, t), 1.08)]
    P.append((.015, .0745, .5))
    turn(mb, P, '#E0B458', reg=PLASTER, n=18)
    tube(mb, [(.0285, .004, .040), (.034, -.012, .020), (.046, -.022, .003), (.070, -.012, .003), (.092, -.024, .003)], .0022, col='#E0B458', n=5, reg=PLASTER)


def c55_fid(mb, Q):
    """Punteruolo d'osso per aprire i trefoli: levigato dalle mani, tre anelli incisi e un laccio."""
    with put(mb, -.10, 0, .0165, 0, 0, 90):
        turn(mb, [(0, 0, .7), (.012, .001, .85), (.0165, .010, 1), (.0135, .024, .95), (.0155, .034, .6), (.0160, .038, 1), (.0155, .044, .6), (.0160, .048, 1), (.0155, .054, .6), (.0160, .060, 1), (.0145, .100, 1.03), (.0100, .160, 1.05), (.0045, .208, 1.05), (0, .216, 1)], '#EADDBE', reg=PLASTER, n=14)
    tube(mb, [(-.082, .010, .022), (-.105, .030, .006), (-.150, .022, .005), (-.158, -.012, .005), (-.116, -.024, .005), (-.082, -.008, .020)], .0032, col=C55_BRICK, n=5, reg=PLASTER)


def c55_sample_knot(mb, Q):
    """Nodo campione: un turbante intrecciato in due colori su una rondella di cedro. E' quello con cui si impara il mestiere."""
    turn(mb, [(0, 0, .6), (.088, 0, .8), (.093, .008, .75), (.088, .017, 1), (0, .017, 1.05)], '#D39A5E', n=28)
    turn(mb, [(.084, .0165, .9), (.088, .0185, 1.), (.079, .0185, 1.), (.079, .0165, .8)], '#8E5A36', n=28)
    for k, col in ((0, C55_TEAL), (1, '#E2C894')):
        P = []
        for i in range(97):
            t = 6.2832*3*i/96
            q = 4*t/3
            rr = .0485+.0225*math.cos(q)+(k-.5)*.0118
            P.append((rr*math.cos(t), rr*math.sin(t), .0275+.0050*math.sin(2*q)))
        c55_rope(mb, P, .0058, (col, tuple_hex(col, 1.12), col), .040, 2)
    ring_rod(mb, (0, .098, .009), .012, .003, IRONC, 12, 'z')


def c55_serving_mallet(mb, Q):
    """Mazzuola da fasciatura: testa scanalata che corre sulla corda e manico lungo."""
    with put(mb, 0, 0, .030, 0, 0, 90):
        turn(mb, [(0, -.055, .7), (.024, -.055, .9), (.030, -.046, 1), (.030, .046, 1), (.024, .055, .9), (0, .055, .7)], '#A8683A', n=16)
        for zz in (-.034, .034):
            turn(mb, [(.029, zz-.004, .7), (.032, zz-.004, 1), (.032, zz+.004, 1), (.029, zz+.004, .8)], C55_BRICK, n=16, reg=PLASTER)
    with put(mb, 0, -.02, .030, 0, 88):
        turn(mb, [(.011, 0, .8), (.010, .10, 1), (.012, .18, 1), (.0155, .22, 1.05), (.012, .25, 1), (0, .256, .9)], '#D0A068', n=12, sm=1)


def p_c55_splice_bench(R):
    """Il banco dove due corde diventano una: i trefoli di sinistra sono gia' passati sotto quelli di destra, gli altri tre aspettano aperti.
    Osso per aprire, sego per far scorrere, filo cerato per chiudere."""
    mb = MB()
    H = .72
    for y, dy, c in ((-.142, .268, C55_HONEY), (.140, .272, '#A9733F')):
        box(mb, R, (0, y, H-.030), (1.50, dy, .060), c, 0, bev=.014)
    for sx in (-1, 1):
        box(mb, R, (sx*.55, 0, H-.085), (.095, .46, .050), C55_WOOD, 1, bev=.010)
        for sy in (-1, 1):
            a, b = (sx*.645, sy*.235, 0), (sx*.555, sy*.165, H-.07)
            pole(mb, R, a, b, .034, C55_WOOD)
            with put(mb, sx*.55, sy*.160, H-.001):                                                 # testa del tenone a vista, col cuneo
                turn(mb, [(.030, 0, .6), (.030, .007, 1), (0, .007, 1)], '#C98F54', n=14)
                box(mb, R, (0, 0, .007), (.010, .052, .006), C55_DARK, 1, bev=.001)
        box(mb, R, (sx*.612, 0, .235), (.050, .47, .055), C55_DARK, 1, bev=.010)
    for y in (-.115, .115):
        box(mb, R, (0, y, .276), (1.33, .215, .030), C55_WOOD, 0, bev=.008)
    # la giunta
    zr, ya, r = H+.066, .010, .0265
    off = .0155
    c55_rope(mb, [(-.655, -.330, .33), (-.655, -.322, .55), (-.650, -.305, H-.01), (-.645, -.255, H+.030), (-.620, -.13, H+.031), (-.54, -.01, H+.050), (-.44, ya, zr), (-.30, ya, zr), (-.150, ya, zr)], r, C55_HEMP)
    c55_wind(mb, (-.655, -.3300, .338), (-.655, -.3290, .395), .0295, .006, C55_TEAL)
    cb = (C55_GREEN, tuple_hex(C55_GREEN, 1.12), C55_GREEN)
    c55_rope(mb, [(.020, ya, zr), (.18, ya, zr), (.36, ya, zr), (.50, ya, zr), (.58, .03, H+.045), (.655, .10, H+.0275), (.640, .185, H+.0275), (.54, .215, H+.0275), (.44, .205, H+.0275), (.36, .215, H+.0275)], r, cb)
    c55_wind(mb, (.366, .2145, H+.0275), (.425, .206, H+.0275), .0295, .006, C55_BRICK)
    tails = [((.215, .115, H+.060), (.225, .165, H+.016)), ((.235, -.055, H+.105), (.262, -.110, H+.090)), ((.255, -.100, H+.030), (.300, -.165, H+.016))]
    for i in range(3):
        a0 = 6.2832*i/3
        P = []
        for j in range(25):
            t = j/24
            x = lerp(-.160, .170, t)
            k = lerp(off, r+.0125, min(1, t*2.2))
            a = a0+6.2832*(x+.16)/.21
            P.append((x, ya+k*math.cos(a), zr+k*math.sin(a)))
        P += tails[i]
        c55_rope(mb, P, .0135, (C55_HEMP[i],)*3, q=2)
        e, f = Vector(P[-1]), Vector(P[-2])
        c55_wind(mb, e-(e-f)*.40, e-(e-f)*.08, .0145, .0032, C55_BRICK)
    lay = [[(-.055, .085, H+.060), (-.150, .150, H+.016), (-.270, .165, H+.0145), (-.350, .215, H+.0145)],
           [(-.045, -.055, H+.085), (-.120, -.105, H+.020), (-.215, -.125, H+.0145), (-.310, -.105, H+.0145)],
           [(-.010, -.075, H+.050), (-.030, -.145, H+.016), (-.090, -.205, H+.0145), (-.185, -.215, H+.0145)]]
    for i, a in enumerate((60, 200, 300)):
        a = math.radians(a)
        P = [(.050, ya+off*math.cos(a), zr+off*math.sin(a)), (.015, ya+.030*math.cos(a), zr+.030*math.sin(a))]+lay[i]
        c55_rope(mb, P, .0135, (cb[i],)*3, q=2)
        e, f = Vector(P[-1]), Vector(P[-2])
        c55_wind(mb, e-(e-f)*.28, e-(e-f)*.05, .0145, .0032, C55_BRICK)
    # morsetto di legno a due viti e, dall'altra parte, la forcella d'appoggio
    zj = zr-r-H
    box(mb, R, (.400, ya, H+zj/2), (.085, .215, zj), C55_WOOD, 1, bev=.006)
    box(mb, R, (.400, ya, zr+r+.024), (.075, .205, .048), C55_WOOD, 1, bev=.010)
    for s in (-1, 1):
        y = ya+s*.070
        P = []
        for i in range(12):
            P += [(.0100, zj+.012*i, .7), (.0128, zj+.012*i+.006, 1)]
        turn(mb, P+[(0, zj+.146, 1)], '#DDB37A', (.400, y, H), n=10)
        with put(mb, .400, y, H+zj+2*r+.048, 25*s):
            turn(mb, [(.011, 0, .7), (.021, 0, .9), (.021, .018, 1), (.012, .024, .9)], C55_HONEY, n=12)
            rod(mb, (-.046, 0, .011), (.046, 0, .011), .0062, C55_DARK, n=8)                        # traversino per stringere a mano
    box(mb, R, (-.360, ya, H+zj/2), (.070, .150, zj), C55_WOOD, 1, bev=.006)
    for s in (-1, 1):
        rod(mb, (-.360, ya+s*.037, H+zj-.005), (-.360, ya+s*.052, H+.120), .0095, C55_DARK, .008, 9)
    # attrezzi
    prop(mb, 'spool', 'c55_waxed', c55_wax_spool, .615, -.105, H, 200)
    prop(mb, 'tool', 'c55_bone_fid', c55_fid, .455, -.205, H, 12)
    prop(mb, 'keepsake', 'c55_sample_knot', c55_sample_knot, -.560, .155, H, 20)
    with put(mb, .285, -.228, H+.021, 178, 0, 90):                                                  # punteruolo grosso di bosso
        turn(mb, [(0, 0, .7), (.017, .001, .85), (.021, .012, 1), (.019, .05, 1), (.021, .075, 1.03), (.0125, .17, 1), (.004, .245, 1), (0, .252, .9)], '#8A4F2C', n=14)
    with put(mb, .085, .205, H):                                                                   # ciotola di sego, con la ditata
        turn(mb, [(0, 0, .6), (.040, 0, .8), (.062, .018, 1), (.069, .042, 1.05), (.063, .046, 1), (.055, .030, .7), (0, .028, .7)], '#7A4A2E', n=20)
        soft(mb, (0, 0, .020), (.104, .100, .044), '#EFE3C2', 2.3, .10, 16, 8)
        soft(mb, (.020, -.006, .050), (.036, .022, .018), '#F6EDD4', 2.0, .1, 9, 6)
    # ripiano: corda verde di riserva e trefoli scartati
    c55_pile(mb, -.33, .0, .291, .175, .021, 3, 2, cb, q=2)
    c55_pile(mb, .27, .02, .291, .130, .017, 2.6, 2, C55_HEMP, q=2)
    return mb


# ---------- 5. il tratto di ponte in riparazione
def c55_trestle(mb, R, x, zb):
    """Cavalletto con due corna a forcella: regge le funi del piano e le corde di mano."""
    box(mb, R, (x, 0, zb-.035), (.085, .84, .070), C55_WOOD, 1, bev=.014)
    for sy in (-1, 1):
        for sx in (-1, 1):
            pole(mb, R, (x+sx*.155, sy*.340, 0), (x+sx*.022, sy*.265, zb-.055), .027, C55_DARK)
        seg(mb, R, (x-.115, sy*.322, .145), (x+.115, sy*.322, .145), (.040, .028), C55_WOOD, .006)
        y = sy*.388
        tube(mb, [(x, y, zb-.120), (x, y, zb+.10), (x, y, .800)], .021, .017, C55_HONEY, 10, W_PAINT[1], wob=.10)
        for q in (-1, 1):
            tube(mb, [(x, y, .790), (x+q*.022, y, .825), (x+q*.034, y, .885)], .013, .010, C55_HONEY, 8, W_PAINT[1])
        c55_wind(mb, (x, y, zb-.068), (x, y, zb-.004), .031, .0065, C55_HEMP[1])
    box(mb, R, (x, 0, .150), (.036, .66, .050), C55_WOOD, 1, bev=.008)


def p_c55_bridge_piece(R):
    """Un tratto vero del ponte sospeso, portato dentro per cambiare due assi: quelle chiare hanno la legatura rossa del ponte alto,
    l'ultima e' ancora da stringere. Le altre portano il muschio e il consumo di chi e' passato."""
    mb = MB()
    xt, zb, rc, yc = .60, .470, .024, .250
    for s in (-1, 1):
        c55_trestle(mb, R, s*xt, zb)
    def zc(x):
        q = abs(x)
        if q < xt:
            return zb+rc-.048*(1-(q/xt)**2)**1.0
        return zb+rc-.30*(q-xt)
    def zh(x):
        return .842-.080*(1-(x/xt)**2)
    for s in (-1, 1):
        c55_rope(mb, [(x, s*yc, zc(x)) for x in [lerp(-.85, .85, i/20) for i in range(21)]], rc, C55_AGED, q=2)
        for e in (-1, 1):                                                                          # asola di testa: qui si riaggancia al ponte
            P = [(e*.835, s*yc, zc(.835)), (e*.875, s*(yc+.030), zc(.87)-.02), (e*.900, s*(yc+.028), zc(.87)-.065), (e*.895, s*yc, zc(.87)-.100), (e*.870, s*(yc-.028), zc(.87)-.070), (e*.850, s*(yc-.020), zc(.87)-.015), (e*.825, s*(yc-.006), zc(.835)-.004)]
            c55_rope(mb, P, .017, C55_AGED, q=2)
            c55_wind(mb, (e*.785, s*yc, zc(.785)), (e*.842, s*yc, zc(.842)), .028, .006, C55_TEAL)
        P = [(-.835, s*.262, zc(.835)+.030), (-.76, s*.335, .600), (-.67, s*.380, .770)]
        P += [(x, s*.388, zh(x)) for x in [lerp(-xt, xt, i/8) for i in range(9)]]
        P += [(.67, s*.380, .770), (.76, s*.335, .600), (.835, s*.262, zc(.835)+.030)]
        c55_rope(mb, P, .0165, C55_HEMP if s < 0 else C55_AGED, q=2)
        for x in (-.29, 0, .29):                                                                   # pendini tra corda di mano e fune
            tube(mb, [(x, s*.388, zh(x)), (x, s*.380, zc(x)+.12), (x, s*.345, zc(x)+.020), (x, s*(yc+.030), zc(x)-.010), (x, s*yc, zc(x)-rc-.004), (x, s*(yc-.030), zc(x))], .0068, col=C55_HEMP[0], n=6, reg=PLASTER)
            c55_wind(mb, (x-.022, s*.388, zh(x)), (x+.022, s*.388, zh(x)), .020, .0055, C55_HEMP[0])
    for i in range(12):
        x = (i-5.5)*.145
        new = i in (4, 8)
        z = zc(x)+rc+.018
        sl = math.degrees(math.atan((zc(x+.02)-zc(x-.02))/.04))
        L = .66+(0 if new else R.uniform(-.035, .015))
        with put(mb, x, 0 if new else R.uniform(-.008, .008), z, R.uniform(-1.4, 1.4), 0, -sl):
            box(mb, R, (0, 0, 0), (.124, L, .034), C55_NEW if new else C55_OLD[i % 4], 1, bev=.009)
            if not new:                                                                            # consumo al centro e muschio in testa
                if i in (1, 6, 10):
                    for k in range(6):
                        e = R.uniform(.030, .055)
                        soft(mb, (R.uniform(-.035, .035), (-1)**i*(L/2-R.uniform(.03, .13)), .0135), (e, e*1.25, .011), R.choice(('#76823C', '#66743A', '#8A9248')), 2., .10, 9, 5)
            else:
                for k in range(3):
                    rod(mb, (-.030+.030*k, L/2-.004, 0), (-.030+.030*k, L/2+.0015, 0), .006, '#B9743E', n=8)
            col = C55_BRICK if new else C55_AGED[i % 3]
            zt = .0205
            for s in (-1, 1):
                y = s*yc
                loose = i == 8 and s < 0
                for q in (-1, 1):                                                                  # croce sopra l'asse, che scende ai lati e passa sotto la fune
                    if loose and q > 0:
                        continue
                    tube(mb, [(-.052, y-q*.012, -.066), (-.067, y-q*.026, -.020), (-.063, y-q*.026, zt-.002), (0, y, zt+.003+.0025*q), (.063, y+q*.026, zt-.002), (.067, y+q*.026, -.020), (.052, y+q*.012, -.066), (0, y, -.071)], .0062, col=col, n=4, reg=PLASTER, k=2)
                if loose:                                                                          # il capo rosso ancora libero
                    tube(mb, [(.060, y+.030, -.030), (.066, y+.028, .010), (.040, y+.040, .025), (-.010, y+.085, .0235), (.020, y+.135, .0235), (-.030, y+.170, .0235)], .0062, col=col, n=6, reg=PLASTER)
                else:
                    soft(mb, (0, y, zt-.004), (.024, .024, .018), tuple_hex(col, 1.08), 2.2, 0, 7, 4)
    prop(mb, 'tool', 'c55_serving_mallet', c55_serving_mallet, -.02, .060, zc(0)+rc+.037, -62)
    return mb
