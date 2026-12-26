# ---------- Pianure: le case scavate nel colle (tavola Hollow Plains, borgo sotto la rovina).
# Il tetto e' un monticello di prato pettinato, piu' alto da un lato, che scende quasi a terra ai fianchi e dietro si perde nel pendio;
# davanti il bordo di tronchi si alza in un timpano morbido sopra la porta. Muro d'intonaco crema con pietre a gruppi.
# house_hill (porta a sesto acuto) prende il posto di quella di houses.py; house_burrow (porta tonda) e' nuova.
_BW_CREAM, _BW_STONE, _BW_BARK = '#EBCF9E', ('#DDC8A2', '#CDB48C', '#E6D4B2', '#C9B594'), '#86684A'


def _bw_curve(P):
    """Curva morbida per punti (x, valore), senza oscillazioni: pendenze di Hermite limitate."""
    n = len(P); d = [(P[i+1][1]-P[i][1])/(P[i+1][0]-P[i][0]) for i in range(n-1)]
    m = [d[0]]+[0. if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1, n-1)]+[d[-1]]
    def f(x):
        x = min(max(x, P[0][0]), P[-1][0]); i = next((k for k in range(n-1) if x <= P[k+1][0]), n-2); h = P[i+1][0]-P[i][0]; t = (x-P[i][0])/h
        return (1+2*t)*(1-t)**2*P[i][1]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*P[i+1][1]+t*t*(t-1)*h*m[i+1]
    return f


def _bw_mound(mb, R, x0, x1, ye, e, T, yt, yb, blades, bare=None):
    """Monticello: ye(x) = filo davanti, e(x) = quota del bordo, T(x) = quota della cima, yt/yb = cima e fine dietro. Rende la superficie f(u, v)."""
    sd = R.uniform(0, 60)
    def f(u, v):
        x = lerp(x0, x1, u); a, b, c = ye(x), yt(x), yb(x); y = lerp(a, c, v); lip = max(0., 1-v/.055)
        if y < b: t = (y-a)/(b-a); z = lerp(e(x), T(x), max(0., math.sin(math.pi/2*t))**.92)
        else: t = (y-b)/(c-b); z = lerp(-.32, T(x), max(0., math.cos(math.pi/2*t))**1.12)
        z += (.13*n3((x, y, sd), .55)+.05*n3((x, y, sd), 1.7))*min(1, v*5)*min(1, (1-v)*5)*min(1, max(0, z)/.8)
        q = min(1, min(x-x0, x1-x)/.55); z = lerp(-.36, z, math.sqrt(max(0, 1-(1-q)**2)))              # ai fianchi il prato arriva a terra e chiude
        return Vector((x, y-.10*math.sin(math.pi*min(1, v/.075))*(v < .075), z-.20*lip**1.6+.03*n3((x*3, sd, 0), 1.2)*lip))
    nu, nv = L3(40, 24, 13), L3(17, 10, 6); g1, g2, g3, soil = hx('#B0A048'), hx('#86883A'), hx('#D6B45E'), hx('#6E5238'); o = getattr(mb, 't', None); mb.t = None; vs, us, cs = [], [], []; E_ = L3((0, .006, .016, .034, .058), (0, .012, .055), (0, .02, .06)); cols = [*E_, *(lerp(E_[-1], 1-E_[-1], i/(nu-2*len(E_)+2)) for i in range(1, nu-2*len(E_)+2)), *(1-q for q in E_[::-1])]
    def hue(p):
        q = .5+.75*n3((p.x*.9, p.y*.9, sd+4), .9); w = .5+.8*n3((p.x*.45, p.y*.55, sd+9), 1.); return [lerp(lerp(a, b, min(1, max(0, q))), g, .65*min(1, max(0, w))) for a, b, g in zip(g1, g2, g3)]
    for i in range(nu+1):
        for j in range(nv+1):
            v = (j/nv)**1.35; p = f(cols[i], v); k = max(0, 1-v/.05); c = [lerp(a, b, .55*k)*lerp(.66, .46, k) for a, b in zip(hue(p), soil)]
            vs.append(p); us.append(uv(PLASTER, .44+.12*tri_wave(p.x/1.6), .44+.12*tri_wave(p.y/1.4))); cs.append(tuple(c))
    m = nv+1; mb.add(vs, [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)], us, cs)
    # erba corta, pettinata verso valle e dal vento, dello stesso colore del prato sotto: si legge come pelo, non come punti
    N = L3(blades, int(blades*.27), int(blades*.05)); e_ = .02
    for i in range(N):
        u, v = R.random(), R.random()**1.15; hem = i % 9 == 0
        if hem: v = R.uniform(.0, .045)
        p = f(u, v)
        if not hem and n3((p.x, p.y, sd+20), .8)+R.uniform(-.55, .55) < -.22 or bare and bare(p.x, p.y): continue
        dn = (f(u, max(0, v-e_))-p) if v < .5 else (p-f(u, max(0, v-e_)))
        if dn.length < 1e-5: continue
        n_ = (f(min(1, u+.01), v)-f(max(0, u-.01), v)).cross(dn).normalized(); n_ = n_ if n_.z > 0 else -n_; side = n_.cross(dn.normalized()); d = dn.normalized()+side*(R.gauss(.35, .40))+n_*(R.uniform(.14, .46) if not hem else .22)
        L = R.uniform(.13, .27)*L3(1, 1.15, 1.35); k = R.uniform(.68, .86); lam(mb, p-n_*.012, d, L, L3(.017, .030, .062), hue(p), k, up=n_)
        if C.lod == 0 and i % 14 == 0: mb.t = (1.05, 1., .72); blade(mb, R, (p.x, p.y, p.z-.02), R.uniform(.14, .26), .035, R.uniform(.3, .7), R.uniform(-.6, 1.2), R.choice((1, 3)), .85); mb.t = None
    mb.t = o; return f


def _bw_end(x, x0, x1): q = min(1, max(0, min(x-x0, x1-x)/.55)); return math.sqrt(1-(1-q)**2)     # chiusura del colle ai due fianchi


def _bw_edge(mb, R, xs, ye, e, r, wall, drop=.19):
    """Bordo del tetto: tronchi curvi scuri uno in fila all'altro, tavola sotto e sottotetto fino al muro."""
    P_ = [Vector((x, ye(x)+.02, e(x)-drop)) for x in xs]; n = len(P_)-1
    with tint(mb, _BW_BARK):
        for i, (a, b) in enumerate(zip(P_, P_[1:])):
            d = (b-a).normalized()*.035; q = r*(.86+.28*math.sin(math.pi*(i+.5)/n)); log(mb, R, a-d, b+d, q, q*R.uniform(.93, 1.05), wob=.13, seg=L3(2, 1, 1), ends=(i == 0, i == n-1))
        if C.lod < 2:                                                                             # seconda trave sotto, piu' sottile e rientrata
            for a, b in zip(P_[::2], P_[2::2]): o = Vector((0, .13, -.15)); log(mb, R, a+o, b+o, r*.60, wob=.10, seg=L3(2, 1, 1), ends=(0, 0))
    X0, X1 = xs[0], xs[-1]
    with tint(mb, '#7A5A40'): sheet(mb, lambda u, v: (lambda x: Vector((x, lerp(ye(x)+.06, wall(x)+.10, v), e(x)-drop-.05+.10*v)))(lerp(X0, X1, u)), L3(20, 12, 6), 1, W_NAT[1], .55, lambda u, v: (tri_wave(u*4), v), flip=True)


def _bw_rock(mb, R, x, y, z, w, h, rz, d=.12):
    with put(mb, x, y, 0, rz), tint(mb, R.choice(_BW_STONE)):
        if C.lod < 2: stone(mb, R, -w/2, z, w, h, d); return
        j = lambda: R.uniform(.02, .05); quad(mb, [(-w/2+j(), -d*.8, z+j()), (w/2-j(), -d*.8, z+j()), (w/2-j(), -d*.8, z+h-j()), (-w/2+j(), -d*.8, z+h-j())], R.choice(STONES), R.uniform(.74, .92))      # da lontano basta la faccia


def _bw_wall(mb, R, x0, x1, wall, top, keep, shut, row=(.22, .46), wd=(.32, .92), d=.13, back=True):
    """Muro sulla linea wall(x), alto fino a top(x): intonaco crema liscio e, dove keep(x, z) e' vero, conci a corsi che si incastrano ai bordi."""
    ang = lambda x: math.degrees(math.atan2(wall(x+.05)-wall(x-.05), .10)); L = x1-x0
    if back:
        with tint(mb, _BW_CREAM): sheet(mb, lambda u, v: (lambda x: Vector((x, wall(x)+.03+.018*n3((x, v*3, 7), 1.2), lerp(-.4, top(x)+.06, v))))(lerp(x0, x1, u)), L3(26, 15, 8), L3(6, 3, 1), PLASTER, lambda u, v: lerp(.74, 1, min(1, v*2.2))*lerp(1, .78, max(0, v*4-3)), lambda u, v: (tri_wave(u*L/3.4), v*.9))
    z = -.35
    while z < max(top(lerp(x0, x1, i/20)) for i in range(21))-.08:
        h = R.uniform(*row)*L3(1, 1.2, 1.7); x = x0-R.uniform(0, .2)
        while x < x1-.06:
            w = min(R.uniform(*wd)*L3(1, 1.25, 2.), x1-x); w = x1-x if x1-x-w < .2 else w; c = x+w/2; t = min(top(max(x0, x)), top(c), top(x+w))-.02; hh = min(h, t-z)
            if hh > .09 and keep(c, z+hh/2) and not any(shut(lerp(x, x+w, i/6), z+hh*k) for i in range(7) for k in (.1, .9)): _bw_rock(mb, R, c, wall(c)+.02, z, w*math.hypot(1, (wall(c+.05)-wall(c-.05))/.1), hh, ang(c), d)
            x += w
        z += h


def _bw_portal(mb, R, w, h, col, ring, top=None, hr=.27, n=17):
    """Porta con la cornice di conci: ring = contorno interno dell'anello (convesso, antiorario, dal piede destro al sinistro); tra anello e vano, tavole fisse dello
    stesso colore, cosi' la porta riempie tutta la cornice. top(x) = quota dell'arco del vano se non e' a tutto sesto."""
    global log
    r = w/2; f0 = len(mb.f); nh = len(HOLES); old = log; log = lambda *a, **k: None                # niente stipite di tronchi: qui c'e' l'anello
    try: door(mb, R, w, h, col=col, stones=False, step=False)
    finally: log = old
    for H in HOLES[nh:]:
        if top: k = 8; H['P'] = [(-r, .012), (r, .012)]+[(lerp(r, -r, i/(2*k)), max(.02, top(lerp(r, -r, i/(2*k))))) for i in range(2*k+1)]
    if top:
        I = mb.M.inverted()
        if C.lod == 0:
            lf = DOORS[-1][0]
            for i, v in enumerate(lf.v):                                                          # le assi si accorciano sotto l'arco, bandelle e traverse si stringono
                if v.z > 1.34: lf.v[i] = Vector((v.x, v.y, top(min(r, max(-r, v.x-r)))-.015))
                elif v.z > .5: q = next((x for x in (r*(1-j/40) for j in range(40)) if top(x) > v.z+.05), 0); lf.v[i] = Vector((r+min(q, max(-q, v.x-r)), v.y, v.z))
        for i in range(f0, len(mb.f)):
            for k in mb.f[i]:
                p = I @ mb.v[k]
                if p.y < 0 and p.z > .5 and abs(p.x) <= r+.01: mb.v[k] = mb.M @ Vector((p.x, p.y, min(p.z, top(p.x))))
    zs = [p[1] for p in ring]; X = max(p[0] for p in ring)
    def cover(x, s_):                                                                             # quota del contorno alla x data, sopra o sotto
        Z = [lerp(a[1], b[1], (x-a[0])/(b[0]-a[0])) for a, b in zip(ring, ring[1:]+ring[:1]) if min(a[0], b[0])-1e-6 <= x <= max(a[0], b[0])+1e-6 and abs(b[0]-a[0]) > 1e-6]; return (max if s_ else min)(Z) if Z else 0
    k = L3(12, 8, 4)
    with tint(mb, '#3A2C24'): mb.add([(x*1.03, -.004, z) for x, z in ring], [tuple(range(len(ring)))], [uv(PLASTER, .5, .5)]*len(ring), [.5]*len(ring), smooth=False)
    with tint(mb, col):
        for i in range(k):                                                                        # tavole fisse
            a, b = -X+2*X*i/k+.006, -X+2*X*(i+1)/k-.006; p = [(a, cover(a, 0)), (b, cover(b, 0)), (b, cover(b, 1)), ((a+b)/2, cover((a+b)/2, 1)), (a, cover(a, 1))]; rw = R.choice(W_PAINT); s_ = R.uniform(.66, .84); mb.add([(x, -.034, z) for x, z in p], [(0, 1, 2, 3, 4)], [uv(rw, .1+.35*z, .1+.8*(x-a)/(b-a)) for x, z in p], [s_]*5, smooth=False)
    L = [0]; [L.append(L[-1]+math.dist(a, b)) for a, b in zip(ring, ring[1:])]
    def at(s): i = next((k for k in range(len(L)-1) if s <= L[k+1]), len(L)-2); t = (s-L[i])/(L[i+1]-L[i]); a, b = ring[i], ring[i+1]; return lerp(a[0], b[0], t), lerp(a[1], b[1], t), math.degrees(math.atan2(-(b[0]-a[0]), b[1]-a[1]))
    n = L3(n, max(7, n*2//3), max(5, n//2)); cuts = [L[-1]*(i+(R.uniform(-.16, .16) if 0 < i < n else 0))/n for i in range(n+1)]
    for a, b in zip(cuts, cuts[1:]):                                                              # conci dell'anello, di taglio: larghi e chiari, uno diverso dall'altro
        x, z, g = at((a+b)/2); hh = hr*R.uniform(.88, 1.18); W = (b-a)*(1+hr*.42)
        with put(mb, x, .02, z, 0, 0, 90-g), tint(mb, R.choice(('#CDB288', '#DCC49C', '#BFA47C'))): stone(mb, R, -W/2, 0, W, hh, .21)
    with tint(mb, '#7A5C40'):                                                      # telaio di legno tra tavole e conci
        m = L3(22, 12, 7); Q = [at(L[-1]*i/m)[:2] for i in range(m+1)]
        for a, b in zip(Q, Q[1:]): log(mb, R, (a[0]*.985, -.055, a[1]), (b[0]*.985, -.055, b[1]), .048, wob=.05, seg=1, ends=(0, 0))


def _bw_steps(mb, R, y, S):
    """Lastre consumate davanti alla soglia: S = [(larghezza, fondo, quota, scarto x)], la prima contro la porta."""
    for w, d, z, dx in S:
        m = L3(3, 2, 1); c = [-w/2+w*i/m+(R.uniform(-.12, .12) if 0 < i < m else 0) for i in range(m+1)]
        for a, b in zip(c, c[1:]):
            with put(mb, dx, y-d/2, z-.12+R.uniform(-.012, .008), R.uniform(-1.5, 1.5), -90), tint(mb, R.choice(_BW_STONE)): stone(mb, R, a, -d/2, b-a, d*R.uniform(.96, 1.08), .12)
        with put(mb, dx, y-d+.05, 0): [stone(mb, R, a, -.14, b-a, z+.06, .05) for a, b in zip(c, c[1:])]
        y -= d


def _bw_window(mb, R, x, y, z, w, h, rz=0):
    with put(mb, x, y, z, rz):
        win(mb, R, w, h, lit=True, frame='#8A6240')
        with tint(mb, '#9A6E48'):
            for sg in (-1, 1):                                                                    # imposte aperte, di tre tavole
                for q in range(L3(3, 2, 1)): k = .30/L3(3, 2, 1); plank(mb, R, (sg*(w/2+.09+k*(q+.5)), -.075, h/2), (k-.008, .045, h*.98), long=2, bev=.008)
                if C.lod < 2: [plank(mb, R, (sg*(w/2+.24), -.11, h*t), (.28, .03, .06), bev=.006) for t in (.22, .78)]
            plank(mb, R, (0, -.13, -.05), (w+.42, .26, .085))
            for sg in (-1, 1): plank(mb, R, (sg*w*.38, -.09, -.15), (.08, .14, .13), long=2)


def _bw_basket(mb, R, x, y, ztop, z, s=1.):
    """Vaso di verde appeso alla trave del bordo: due corde, cesto di terracotta basso, fogliame tondo che ricade."""
    with tint(mb, '#7A5A40'): log(mb, R, (x, y+.42, ztop), (x, y-.05, ztop+.03), .035, wob=.08, seg=1)
    for dx in (-.10, .10): twig(mb, Vector((x+dx*s, y, z+.02)), Vector((x+dx*.1, y, ztop+.02)), .009, .009)
    with put(mb, x, y, z-.14*s, 0, 0, 0, s): lathe(mb, [(.05, 0, .7), (.14, .04, .9), (.17, .13, 1.), (.15, .17, .9), (0, .15, .4)], TERRA, n=L3(10, 7, 5))
    for i in range(L3(95, 40, 11)):
        a, q = R.uniform(0, 6.28), R.random()**.6; o = Vector((math.cos(a)*q, math.sin(a)*q, 0)); p = Vector((x, y, z+.10*s*(1-q)))+o*.23*s-Vector((0, 0, R.uniform(0, .30)*s*q)); ivy_leaf(mb, R, p, o+Vector((0, -.35, .55)), R.uniform(.08, .13)*s*L3(1, 1.2, 1.7), R.choice(('#7FA04A', '#93B255', '#6C8E40', '#A8B45A')), back=False)


def _bw_chimney(mb, R, x, y, z, h):
    with put(mb, x, y, z):
        round_chimney(mb, R, .27, h, .23)
        with tint(mb, '#8E7F6A'): lathe(mb, [(.24, h-.06, .8), (.25, h+.14, .7), (0, h+.15, .6)], PLASTER, n=L3(10, 7, 5))


def _bw_props(mb, R, boxes, items, s=.74):
    """Oggetti di casa appoggiati al muro in punti scelti, mai davanti alla porta: (nome, x, y, gradi). Quelli ingombranti danno la loro scatola."""
    for k, x, y, rz in items:
        if k not in PROPS: print('SENZA OGGETTO', k); continue
        with put(mb, x, y, 0, rz, s=s):
            w, d, h, f, solid = PROPS[k]; f(mb, random.Random(int(x*100)+977), 0)
            if solid: c = [mb.M @ Vector(p) for p in ((-w/2, -d, 0), (w/2, 0, 0), (-w/2, 0, 0), (w/2, -d, 0))]; boxes.append(((min(p.x for p in c), min(p.y for p in c), -.2), (max(p.x for p in c), max(p.y for p in c), h*.85*s)))


def _bw_ogive(w, h, zs):
    """Arco a sesto acuto: imposta zs, colmo h, mezza luce w/2."""
    r = w/2; k = h-zs; Q = (k*k+r*r)/(2*r); return lambda x: zs+math.sqrt(max(0, Q*Q-(abs(x)+Q-r)**2))


def _bw_hill(R):
    """Casa nel colle, porta a sesto acuto: timpano morbido a destra del centro del tetto, colmo dell'erba a sinistra."""
    mb = MB(); X = 4.85
    wall = _bw_curve([(-4.8, -.75), (-3.9, -1.25), (-3.0, -1.70), (-2.2, -1.72), (2.6, -1.72), (3.5, -1.55), (4.8, -.95)])
    ye = lambda x: wall(x)-.50-.10*math.exp(-(x/1.3)**2)
    e = _bw_curve([(-4.8, .30), (-4.2, 1.35), (-3.5, 1.72), (-2.75, 1.70), (-1.7, 2.18), (-.7, 2.92), (.15, 3.22), (1.0, 2.90), (2.0, 2.38), (3.2, 2.12), (4.0, 1.55), (4.8, .45)])
    T = _bw_curve([(-4.8, .35), (-4.1, 2.05), (-3.0, 3.35), (-1.3, 4.22), (.3, 4.12), (1.8, 3.45), (3.2, 2.50), (4.1, 1.62), (4.8, .30)])
    yt = lambda x: .55+.25*math.sin(x); yb = lambda x: 4.05-1.6*(abs(x)/X)**4
    f = _bw_mound(mb, R, -X, X, ye, e, T, yt, yb, 7200, lambda x, y: (x-2.6)**2+(y-.55)**2 < .12)
    n = L3(18, 12, 7); _bw_edge(mb, R, [lerp(-4.45, 4.42, i/n) for i in range(n+1)], ye, e, .145, wall)
    top = lambda x: lerp(-.36, e(x), _bw_end(x, -X, X))-.22; near = lambda x, z: math.hypot(x/1.28, (z-1.05)/1.52)
    keep = lambda x, z: (x < -2.62-.35*n3((z*2.2, 3, 0), 1.) or x > 2.72+.5*n3((z*2.2, 8, 0), 1.) or z < .10+.16*n3((x*1.3, 5, 0), 1.) or near(x, z) < 1+.42*n3((x*1.4, z*1.7, 2), 1.) and abs(x) > .7)
    shut = lambda x, z: abs(x) < .86 and z < 1.5 or abs(x) < .5 and z < 2.3 or abs(x+1.92) < .60 and .72 < z < 1.44
    _bw_wall(mb, R, -4.76, 4.76, wall, top, keep, shut)
    og = _bw_ogive(1.62, 2.18, .72); ring = [(.70, -.10), (.79, .35)]+[(lerp(.81, -.81, i/16), og(lerp(.81, -.81, i/16))) for i in range(17)]+[(-.79, .35), (-.70, -.10)]
    with put(mb, 0, -1.72, .12): _bw_portal(mb, R, 1.25, 2.0, '#3F8F86', ring, _bw_ogive(1.25, 2.0, .80))
    _bw_steps(mb, R, -1.92, [(1.75, .42, .14, .05), (2.25, .40, .05, .22)])
    _bw_window(mb, R, -1.92, -1.72, .84, .62, .56)
    for x in (-1.12, 1.30):                                                                       # saette che reggono lo sporto
        with tint(mb, _BW_BARK): log(mb, R, (x, -1.68, e(x)-.95), (x, ye(x)+.12, e(x)-.33), .06, wob=.08, seg=1)
    _bw_basket(mb, R, 1.86, -2.02, 1.98, 1.50, 1.1)
    _bw_chimney(mb, R, 2.6, .55, 2.2, 1.05)
    boxes = [((-3.4, -1.85, -.4), (3.4, 2.4, 1.7)), ((-2.3, -1.85, 1.7), (2.3, 1.8, 2.6)), ((-4.2, -1.6, -.4), (4.2, 1.8, .8))]
    _bw_props(mb, R, boxes, [('rick', -2.05, -1.92, 0)])
    with put(mb, -1.28, -2.18, 0): barrel(mb, R, .19, .46)
    merge(mb, pot(R, 1.15, True), 1.32, -2.25); merge(mb, pot(R, .9, True), 1.62, -2.12)
    flowers(mb, R, [(2.35, -2.15), (2.75, -2.2), (3.3, -2.0), (-3.3, -1.95)], '#B79AC4'); tufts(mb, R, [(R.uniform(1.9, 4.4), wall(3)-.35+R.uniform(-.2, .1)) for _ in range(7)]+[(R.uniform(-4.5, -3.1), wall(-3.6)-.30+R.uniform(-.2, .1)) for _ in range(6)], .8)
    return mb, boxes


def _bw_burrow(R):
    """Casa nel colle, porta tonda: spigolo basso a sinistra con la finestrella nella faccia che gira, a destra il muro di pietra prosegue e tiene il pendio."""
    mb = MB(); X0, X1 = -4.55, 4.72
    wall = _bw_curve([(-4.5, -.55), (-3.6, -1.18), (-2.6, -1.72), (-1.9, -1.98), (-1.4, -2.02), (3.0, -2.02), (3.8, -1.98), (4.6, -1.80)])
    lodge = _bw_curve([(-4.5, 1.), (2.35, 1.), (2.95, 0.), (4.6, 0.)])                              # 1 sotto il tetto, 0 lungo il muro di sostegno
    ye = lambda x: wall(x)-lerp(.02, .50, lodge(x))-.10*math.exp(-(x/1.3)**2)
    e = _bw_curve([(-4.5, .55), (-3.9, 1.72), (-3.0, 2.12), (-1.95, 2.02), (-1.1, 2.62), (-.35, 3.08), (.25, 3.20), (.95, 2.92), (1.75, 2.36), (2.45, 1.98), (3.0, 1.62), (3.8, 1.40), (4.6, 1.15)])
    T = _bw_curve([(-4.5, .60), (-3.9, 2.20), (-2.7, 3.55), (-1.1, 4.32), (.3, 4.18), (1.6, 3.35), (2.6, 2.35), (3.4, 1.72), (4.6, 1.20)])
    yt = lambda x: .25+.2*math.sin(x+1); yb = lambda x: 3.25-1.1*(abs(x)/4.5)**4
    _bw_mound(mb, R, X0, X1, ye, e, T, yt, yb, 7200, lambda x, y: (x+1.9)**2+(y-.9)**2 < .12)
    n = L3(16, 11, 7); _bw_edge(mb, R, [lerp(-4.15, 2.62, i/n) for i in range(n+1)], ye, e, .145, wall)
    top = lambda x: lerp(-.36, e(x), _bw_end(x, X0, X1))-lerp(.06, .22, lodge(x)); near = lambda x, z: math.hypot(x/1.62, (z-1.0)/1.72)
    keep = lambda x, z: (x > 1.95+.4*n3((z*2.2, 8, 0), 1.) or -2.15+.25*n3((z*2.1, 2, 0), 1.) < x < -1.42+.35*n3((z*2.4, 4, 0), 1.) or x < -3.55 or z < .22+.2*n3((x*1.3, 5, 0), 1.) or near(x, z) < 1+.35*n3((x*1.4, z*1.7, 2), 1.) and abs(x) > .9)
    shut = lambda x, z: math.hypot(x, z-1.0) < 1.16 or abs(x+2.78) < .55 and .88 < z < 1.56
    _bw_wall(mb, R, -4.46, 4.62, wall, top, keep, shut)
    q = 1.075; ring = [(q*math.cos(math.radians(a)), .907+q*math.sin(math.radians(a))) for a in [-52+284*i/28 for i in range(29)]]
    with put(mb, 0, -2.02, .10): _bw_portal(mb, R, 1.15, 1.95, '#3E8C8A', ring, None, .29, 18)
    _bw_steps(mb, R, -2.20, [(1.9, .44, .13, 0), (2.4, .42, .05, .04)])
    gx = -2.78; _bw_window(mb, R, gx, wall(gx)+.02, 1.02, .52, .52, math.degrees(math.atan2(wall(gx+.2)-wall(gx-.2), .4)))
    for x in (-1.42, 1.50):
        with tint(mb, _BW_BARK): log(mb, R, (x, -1.98, e(x)-.90), (x, ye(x)+.12, e(x)-.33), .06, wob=.08, seg=1)
    _bw_basket(mb, R, -1.40, -2.34, 1.93, 1.55, .85)
    _bw_chimney(mb, R, -1.9, .9, 2.7, 1.35)
    with put(mb, 0, -2.04, 0): falls(mb, R, 2.72, 1.60, .55, 1.5, 4, y=-.10, s=.13, seed=5, dens=.8); falls(mb, R, 3.85, 1.38, .35, .8, 2, y=-.09, s=.12, seed=8, dens=.7)
    boxes = [((-1.9, -2.1, -.4), (2.9, 2.0, 2.0)), ((2.9, -2.1, -.4), (4.4, 1.3, 1.35)), ((-3.1, -1.6, -.4), (-1.9, 1.9, 2.0)), ((-4.1, -1.05, -.4), (-3.1, 1.5, 1.5)), ((-2.6, -1.4, 2.0), (1.9, 1.5, 3.1))]
    _bw_props(mb, R, boxes, [('rick', -2.72, -1.86, math.degrees(math.atan2(wall(-2.5)-wall(-2.9), .4)))])
    with put(mb, 1.62, -2.42, 0): barrel(mb, R, .19, .46)
    merge(mb, pot(R, 1.1, True), 2.05, -2.36)
    flowers(mb, R, [(2.6, -2.4), (3.4, -2.35), (-3.9, -1.5)], '#B79AC4'); tufts(mb, R, [(R.uniform(2.3, 4.3), -2.35+R.uniform(-.15, .1)) for _ in range(8)]+[(-1.75, -2.35), (-1.5, -2.5), (-3.9, -1.35)], .8)
    return mb, boxes


LIVED.discard('house_hill')                                                                       # gli oggetti ai muri li mette il pezzo, lontano dalla porta
SEPOLTI = (*SEPOLTI, 'house_hill', 'house_burrow')                                                 # il colle e' chiuso fino a terra: la fodera cercherebbe i rovesci da dentro
LATE.update({"house_hill": _bw_hill, "house_burrow": _bw_burrow})
