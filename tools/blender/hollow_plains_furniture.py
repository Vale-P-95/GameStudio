"""Arredi riutilizzabili di Hollow Plains (D-055, zero crediti), dai concept assets/art/concept/environments/hollow-plains-interni-*.
Eseguito da hollow_plains_interiors.py dopo il kit del villaggio (primitive, tinte, atlante). Ogni funzione p_* ritorna un MB:
origine al centro a terra, fronte verso -Y; i pezzi da parete hanno la schiena su y = 0. Unita' in metri, Z in alto."""
OAK, HONEY, WALNUT, PINE, PLUMW = '#8A5F3C', '#7A5638', '#5E4030', '#B98A56', '#6E4634'
STEEL, IRONC, COPPER, BRASS = '#8FA5B2', '#4A4746', '#A8623E', '#C99A3E'
TEAL, CLAY, CREAM, STRAWC = '#4F8A8B', '#B9673F', '#E6D6B4', '#D8B35A'
_kit_add = MB.add
def _glow_add(s, vs, fs, uvs, cs, mat=0, smooth=True): _kit_add(s, vs, fs, uvs, cs, 2 if getattr(s, 'gl', False) else mat, smooth)
MB.add = _glow_add
@contextmanager
def glow(mb, col):
    """Pezzi che emettono luce propria (braci, fiamme, vetri accesi): materiale M_HP_InteriorGlow."""
    o = getattr(mb, 'gl', False); mb.gl = True
    try:
        with tint(mb, col): mb.t = hx(col, 1., 1.); yield                                         # tinta piena: i colori di scena sono smorzati, il fuoco no
    finally: mb.gl = o
# ---------- primitive morbide e tornite
def soft(mb, c, s, col, e=2.6, wob=.04, n=14, m=8, reg=None, dark=.62):
    """Volume morbido (cuscini, pani, sacchi, formaggi): superellissoide di dimensioni s appoggiata a c."""
    sd = (c[0]*7.1+c[1]*3.3+c[2]) % 50; vs, us, cs, w = [], [], [], n+1
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(w):
            th = 2*math.pi*(i % n)/n; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), -math.cos(ph))); k = sum(abs(q)**e for q in d)**(-1/e); p = d*k*(1+wob*2*n3(d, 1.6, sd))
            vs.append((c[0]+p.x*s[0]/2, c[1]+p.y*s[1]/2, c[2]+(p.z+1)*s[2]/2)); us.append(uv(reg or PLASTER, .2+.25*(p.x+1), .2+.25*(p.y*.6+p.z*.4+1))); cs.append(lerp(dark, 1, min(1, (p.z+1)*.9)))
    with tint(mb, col): mb.add(vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)], us, cs)
def turn(mb, prof, col=None, c=(0, 0, 0), reg=None, n=12, sm=0, **k):
    """Pezzo tornito; prof = (raggio, z, ombra) dal basso in alto. sm = punti aggiunti tra due punti del profilo per curve piene."""
    if sm:
        P = [prof[0]]+list(prof)+[prof[-1]]; prof = [tuple(.5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3) for a, b, c_, d in zip(P[i], P[i+1], P[i+2], P[i+3])) for i in range(len(P)-3) for t in (j/(sm+1) for j in range(sm+1))]+[prof[-1]]; prof = [(max(0, r), z, q) for r, z, q in prof]
    if col is None: lathe(mb, prof, reg or WOODS[0], c, n=n, **k); return
    with tint(mb, col): lathe(mb, prof, reg or WOODS[1], c, n=n, **k)
def rod(mb, a, b, r, col=IRONC, r1=None, n=10, reg=None):
    """Asta liscia tra due punti."""
    a, b = Vector(a), Vector(b); v = b-a; L = v.length; r1 = r if r1 is None else r1; o = mb.M.copy(); mb.M = o @ Matrix.Translation(a) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    turn(mb, [(0, 0, .7), (r, 0, .7), (r1, L, 1), (0, L, 1)], col, reg=reg or PLASTER, n=n); mb.M = o
def tube(mb, pts, r0, r1=None, col=OAK, n=8, reg=None, k=5, wob=0., caps=True):
    """Tubo che segue una curva morbida per i punti dati: radici, serpentine, funi, colli di rame."""
    r1 = r0 if r1 is None else r1; P = [Vector(p) for p in pts]; P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; C_ = []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]; C_ += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (j/k for j in range(k))]
    C_.append(P[-2]); m = len(C_); vs, us, cs = [], [], []; T = (C_[1]-C_[0]).normalized(); N = T.orthogonal().normalized(); L = 0.; sd = (P[1].x*3+P[1].y*7) % 40
    for i, p in enumerate(C_):
        T2 = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized(); N = (N-T2*N.dot(T2)).normalized(); B = T2.cross(N); L += (p-C_[i-1]).length if i else 0; r = lerp(r0, r1, i/(m-1))
        for j in range(n+1):
            a = 2*math.pi*(j % n)/n; q = r*(1+wob*2*n3((p.x+math.cos(a), p.y+math.sin(a), p.z), 1.7, sd)); vs.append(p+(N*math.cos(a)+B*math.sin(a))*q); us.append(uv(reg or W_PAINT[1], .1+.8*abs((L/1.8) % 2-1), abs(2*j/n-1))); cs.append(.80+.20*math.sin(a+.6))
    w = n+1; fs = [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m-1) for j in range(n)]
    if caps: fs += [tuple(range(n))[::-1], tuple((m-1)*w+j for j in range(n))]
    with tint(mb, col): mb.add(vs, fs, us, cs)
@contextmanager
def stretch(mb, sx=1., sy=1., sz=1.):
    o = mb.M.copy(); mb.M = o @ Matrix.Diagonal((sx, sy, sz, 1))
    try: yield
    finally: mb.M = o
def box(mb, R, c, s, col=None, long=0, rot=None, bev=.012):
    if col is None: plank(mb, R, c, s, rot, long, bev); return
    with tint(mb, col): plank(mb, R, c, s, rot, long, bev)
def drape(mb, w, h, col, over=.0, d=.0, folds=3, amp=.03, seed=0):
    """Panno appeso con pieghe: bordo alto a z = 0, cade verso il basso; over = parte che copre un ripiano verso +Y."""
    f = lambda u, v: Vector((w*(u-.5)*(1-.10*math.sin(math.pi*v)), -d-amp*(1-v)*(1+math.sin(u*folds*6.283+seed)), -h*(1-v)*(1+.05*math.sin(u*5+seed))))
    sh = lambda u, v: .80+.20*math.sin(u*folds*6.283+seed+1.2)
    with tint(mb, col):
        for fl in (False, True):                                                                   # rovescio un dito dietro: a facce coincidenti il contorno bucava la stoffa
            g_ = (lambda u, v: f(u, v)+Vector((0, .010, 0))) if fl else f
            sheet(mb, g_, 10*folds, 7, PLASTER, sh, lambda u, v: (.1+.5*u, .1+.5*v), flip=fl)
        if over: sheet(mb, lambda u, v: Vector((w*(u-.5), lerp(-d-amp*.6, over, v), .012+.004*math.sin(u*9))), 6, 2, PLASTER, 1., lambda u, v: (.1+.5*u, .1+.3*v))
def flame(mb, R, h=.3, w=.16, k=3):
    for i in range(k):
        x, y, q = R.uniform(-w, w)*.7, R.uniform(-w, w)*.4, R.uniform(.6, 1.)*h; sx = R.uniform(-.05, .05)
        for col, m in (('#EE5A12', 1.), ('#FF9420', .70), ('#FFD654', .42)):
            with glow(mb, col), put(mb, x, y-w*.50*(1-m), 0, 0, 0, sx*200): lathe(mb, [(.0, 0, 1), (w*.42*m, q*.14*m, 1), (w*.36*m, q*.4*m, 1), (w*.13*m, q*.75*m, 1), (0, q*m, 1)], PLASTER, n=7)
def ash(mb, w, d):
    """Mucchio di cenere basso, dal bordo irregolare."""
    n = 26; vs, cs = [(0, 0, .012)], [.9]
    for q, z in ((.35, .010), (.65, -.002), (.88, -.026), (1.02, -.085)):
        for i in range(n): a = 6.283*i/n; k = q*(1+.16*n3((math.cos(a)*2, math.sin(a)*2, 4), 1.)); vs.append((w*.56*k*math.cos(a), d*.60*k*math.sin(a), z+.010*n3((k*9*math.cos(a), k*9*math.sin(a), 1), 1.))); cs.append(.62+.35*n3((k*6*math.cos(a), k*6*math.sin(a), 7), 1.)+.12*q)
    mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(3) for i in range(n)], [uv(PLASTER, .5+.4*x/max(w, .1), .5+.4*y/max(w, .1)) for x, y, _ in vs], cs)
def embers(mb, R, w, d, k=20, s=.07, lit=.7):
    """Letto di braci: cenere grigia e tanti carboni piccoli; crosta e calore che pulsa li disegna interior_glow.gdshader."""
    o = getattr(mb, 'cls', None); mb.cls = None
    with tint(mb, '#6A605A'): ash(mb, w, d)
    mb.cls = o
    for _ in range(int(k*2.1)):
        a, q = R.uniform(0, 6.283), R.random()**.6; p = (w*.5*q*math.cos(a), d*.5*q*math.sin(a), R.uniform(-.015, .022)*(1.4-q)); e = s*R.uniform(.45, .95); hot = R.random() < lit*(1.25-q*.6)
        with glow(mb, R.choice(('#C8400E', '#E8641A', '#F48A2A')) if hot else '#3A2A26'): boulder(mb, R, p, (e*1.25, e*1.05, e*.9), .22)
def candle(mb, R, x, y, z, h=.12):
    turn(mb, [(0, 0, .7), (.055, 0, .7), (.06, .015, 1), (.02, .02, .8)], BRASS, (x, y, z), PLASTER, 10); turn(mb, [(.022, .015, .8), (.021, h, 1), (0, h+.004, 1)], '#F2E6C6', (x, y, z), PLASTER, 8)
    with glow(mb, '#FFB43A'): lathe(mb, [(0, 0, 1), (.014, .02, 1), (.008, .05, 1), (0, .075, 1)], PLASTER, (x, y, z+h+.005), n=6)
def lamp(mb, R, x, y, z, s=1.3):
    """Lanterna di ferro con vetro ambra; z e' il gancio."""
    with put(mb, x, y, z, s=s):
        log_iron(mb, R, (0, 0, -.02), (0, 0, -.12))
        turn(mb, [(.10, -.17, .8), (.075, -.13, 1), (.02, -.10, 1), (0, -.10, 1)], IRONC, reg=PLASTER, n=6); turn(mb, [(0, -.42, .7), (.10, -.42, .7), (.10, -.385, 1), (0, -.385, 1)], IRONC, reg=PLASTER, n=6)
        for i in range(6): a = math.pi*i/3; rod(mb, (.082*math.cos(a), .082*math.sin(a), -.39), (.072*math.cos(a), .072*math.sin(a), -.16), .007, IRONC, n=4)
        with glow(mb, '#FFFFFF'):                                                                   # vetro: cuore chiaro della fiamma, ambra scura verso il ferro
            mb.t = None; Z = ((-.385, .068, '#A8440E'), (-.335, .070, '#EE8420'), (-.285, .070, '#FFE9A6'), (-.235, .067, '#FFBE4A'), (-.165, .060, '#B9520F')); n = 12; V = []; K = []
            for zz, rr, c in Z:
                for i in range(n): a = math.pi*i/6; q = 1. if i % 2 else .62; V.append((rr*(.87 if i % 2 else 1)*math.cos(a), rr*(.87 if i % 2 else 1)*math.sin(a), zz)); K.append(tuple(v*q for v in hx(c)))
            mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(len(Z)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=True)
        ring_ = [(.078*math.cos(math.pi*i/3), .078*math.sin(math.pi*i/3), -.275) for i in range(6)]; [rod(mb, ring_[i], ring_[(i+1) % 6], .005, IRONC, n=4) for i in range(6)]
def p_wall_lantern(R):
    mb = MB(); box(mb, R, (0, -.02, 0), (.10, .04, .30), HONEY, long=2); rod(mb, (0, -.03, .08), (0, -.30, .12), .013); rod(mb, (0, -.03, -.08), (0, -.22, .10), .010); lamp(mb, R, 0, -.28, .12); return mb
def p_hanging_lantern(R, drop=.5): mb = MB(); rod(mb, (0, 0, 0), (0, 0, -drop), .008); lamp(mb, R, 0, 0, -drop, 1.5); return mb
def p_straw(R, kind='ring'):
    """Intreccio di paglia al muro, il segno comune delle case del villaggio: ring, disc, broom."""
    mb = MB()
    with put(mb, 0, -.03, 0, 0, 90), tint(mb, STRAWC):
        if kind == 'ring':
            for i in range(14): a = 2*math.pi*i/14; b = a+.62; log(mb, R, (.17*math.cos(a), .17*math.sin(a), 0), (.17*math.cos(b), .17*math.sin(b), .01), .048, .04, wob=.25, seg=1, ends=(0, 0))
        elif kind == 'disc':
            for i in range(6): q = .035+.036*i; lathe(mb, [(q+.02, .0, .5), (q+.010, .026, .95), (q-.006, .028, 1), (q-.018, .0, .55)], WICK, n=22, rep=2)
    if kind == 'broom':
        with tint(mb, STRAWC):
            for i in range(26): a = R.uniform(-.5, .5); log(mb, R, (0, -.05, 0), (a*.26, -.05+R.uniform(-.05, .04), -.36+abs(a)*.08), .012, seg=1, ends=(0, 0))
        box(mb, R, (0, -.05, -.05), (.10, .09, .035), '#9A4A3A'); rod(mb, (0, -.05, 0), (0, -.02, .10), .012, HONEY)
    return mb
# ---------- vasellame, cibo, libri
def cup(mb, x, y, z, col='#8C9296', s=1.):
    with put(mb, x, y, z, s=s): turn(mb, [(0, 0, .6), (.042, 0, .7), (.046, .10, 1), (.038, .10, .8), (.034, .02, .4), (0, .02, .4)], col, reg=PLASTER, n=10); rod(mb, (.045, 0, .03), (.075, 0, .05), .007, col, n=5); rod(mb, (.075, 0, .05), (.045, 0, .085), .007, col, n=5)
def jar(mb, x, y, z, col=CLAY, h=.24, r=.09, neck=.5, plug=None):
    """Vaso smaltato: ventre r, altezza h, collo in proporzione."""
    turn(mb, [(0, 0, .6), (r*.6, 0, .65), (r*.95, h*.25, .9), (r, h*.45, 1), (r*.85, h*.66, 1), (r*neck, h*.84, .85), (r*neck*1.2, h, 1.1), (r*neck*.9, h, .8), (r*neck*.8, h*.8, .3), (0, h*.75, .25)], col, (x, y, z), PLASTER, 14 if h < .4 else 26, sm=1 if h < .4 else 3, wob=.03)
    if plug: turn(mb, [(r*neck*.9, h*.95, .8), (r*neck*.8, h*1.12, 1), (0, h*1.13, 1)], plug, (x, y, z), PLASTER, 8)
def bottle(mb, x, y, z, col='#5E8A4A', h=.22, r=.045):
    turn(mb, [(0, 0, .6), (r, .005, .7), (r*1.02, h*.45, 1), (r*.4, h*.68, .9), (r*.36, h*.9, 1), (r*.5, h*.92, 1.1), (r*.45, h, 1)], col, (x, y, z), PLASTER, 10); turn(mb, [(r*.36, h*.97, .8), (r*.3, h*1.09, 1), (0, h*1.1, 1)], '#C9A06A', (x, y, z), PLASTER, 6)
def bowl(mb, x, y, z, r=.12, col=OAK, fill=None):
    turn(mb, [(0, 0, .6), (r*.45, 0, .65), (r*.85, r*.35, .9), (r, r*.62, 1.05), (r*.92, r*.62, .9), (r*.6, r*.3, .5), (0, r*.18, .5)], col, (x, y, z), PLASTER, 14)
    if fill: turn(mb, [(r*.84, r*.50, .9), (0, r*.62, 1)], fill, (x, y, z), PLASTER, 12)
def loaf(mb, R, x, y, z, s=.24, rz=0, rnd=False):
    with put(mb, x, y, z, rz):
        soft(mb, (0, 0, 0), (s, s*(.95 if rnd else .55), s*.44), R.choice(('#C07C36', '#B56C2C', '#CC8C46')), 2.3, dark=.55)
        for q in (-.22, 0, .22): box(mb, R, (q*s, 0, s*.41), (s*.05, s*.26, s*.05), '#EBC98C', long=1, rot=Matrix.Rotation(.5, 4, 'Z'), bev=.004)
def cheese(mb, x, y, z, s=.13): soft(mb, (x, y, z), (s, s, s*.6), '#E6BE55', 6, .02)
def book(mb, R, x, y, z, col, s=(.24, .18, .055), rz=0):
    with put(mb, x, y, z, rz):
        for q in (.006, s[2]-.006): box(mb, R, (0, 0, q), (s[0], s[1], .012), col, bev=.003)
        box(mb, R, (.006, 0, s[2]/2), (s[0]-.03, s[1]-.02, s[2]-.022), '#EBDDBB', bev=.002); box(mb, R, (-s[0]/2+.004, 0, s[2]/2), (.012, s[1], s[2]), col, bev=.004)
def towel(mb, w, h, col, y=-.02, over=.1, folds=2, seed=1): drape(mb, w, h, col, over, -y, folds, .015, seed)
def sack(mb, R, x, y, s=1., col='#CDB083'):
    with put(mb, x, y, 0, R.uniform(0, 360), s=s): turn(mb, [(0, 0, .5), (.19, 0, .55), (.235, .12, .9), (.225, .28, 1), (.15, .40, .9), (.06, .45, .6), (.10, .52, 1.05), (.07, .54, .9), (0, .50, .4)], col, reg=PLASTER, n=18, sm=2, wob=.10, seed=R.random()*20); turn(mb, [(.068, .435, .8), (.075, .455, 1), (.066, .475, .8)], '#8A5A34', reg=PLASTER, n=9)
def plant(mb, R, x, y, z=0, s=1., flowers_=None, tall=1.):
    """Vaso con ciuffo di foglie piene."""
    with put(mb, x, y, z, s=s):
        merge(mb, pot(R, 1.))
        for _ in range(46):
            a, e, L = R.uniform(0, 6.283), R.uniform(.25, 1.45), R.uniform(.09, .26)*tall; d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); o = Vector((0, 0, .27))+d*L; t = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .98 else Vector((1, 0, 0)); q = R.uniform(.05, .085)
            with tint(mb, R.choice(('#5F8A3C', '#7BA048', '#4C7434'))): mb.add([o-d*q*.6, o+t*q*.42, o+d*q, o-t*q*.42], [(0, 1, 2, 3)], [uv(PLASTER, *g) for g in ((.4, .3), (.5, .4), (.4, .5), (.3, .4))], [.55, .9, 1., .9], mat=1, smooth=False)
            if flowers_ and R.random() < .35: soft(mb, tuple(o+d*q), (.035, .035, .035), flowers_, 2, 0, 5, 3)
def bunch(mb, R, x, y, z, col, L=.5, w=.15):
    """Mazzo appeso a testa in giu'."""
    rod(mb, (x, y, z), (x, y, z-.10), .008, '#8A6A3C', n=5)
    for _ in range(9): a = R.uniform(0, 6.28); rod(mb, (x+.03*math.cos(a), y+.03*math.sin(a), z-.02), (x+w*.35*math.cos(a), y+w*.35*math.sin(a), z-L*.5), .006, '#7A7A3C', n=4)
    turn(mb, [(.026, -.13, .7), (.034, -.11, 1), (.026, -.09, .8)], '#A9793E', (x, y, z), PLASTER, 7)
    for _ in range(120):
        t = R.random(); r = w*(.25+.75*math.sin(math.pi*min(1, t*.95+.12)))*R.uniform(.5, 1); a = R.uniform(0, 6.28); p = Vector((x+r*math.cos(a), y+r*math.sin(a), z-.18-(L-.18)*t)); q = R.uniform(.035, .06); d = Vector((math.cos(a)*.6, math.sin(a)*.6, -1)).normalized(); s_ = Vector((-math.sin(a), math.cos(a), 0))
        with tint(mb, col if R.random() < .7 else '#6F8A44'): mb.add([p, p+d*q*.5+s_*q*.45, p+d*q*1.2, p+d*q*.5-s_*q*.45], [(0, 1, 2, 3)], [uv(PLASTER, *g) for g in ((.4, .3), (.5, .4), (.4, .5), (.3, .4))], [.6, .9, 1., .9], mat=1, smooth=False)
def drops(mb, x, y, z, w, d, col, k=6, R=random):
    """Chiazze piatte dal bordo morbido (farina, tinta): senza contorno a inchiostro."""
    n = 14
    for _ in range(k*3):
        r = R.uniform(.03, .11)*max(w, d)*R.uniform(.5, 1); a0, b0, c0 = (R.uniform(0, 6.28) for _ in range(3)); cx, cy = x+R.gauss(0, w*.28), y+R.gauss(0, d*.28); q = [r*(1+.22*math.sin(2*a+a0)+.13*math.sin(3*a+b0)+.07*math.sin(5*a+c0)) for a in (2*math.pi*i/n for i in range(n))]; zz = z+R.uniform(0, .003)
        with tint(mb, col): mb.add([(cx, cy, zz+.003)]+[(cx+q[i]*math.cos(2*math.pi*i/n), cy+q[i]*math.sin(2*math.pi*i/n), zz) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .4, .4)]+[uv(PLASTER, .4+.2*math.cos(2*math.pi*i/n), .4+.2*math.sin(2*math.pi*i/n)) for i in range(n)], [1.]+[.93]*n, mat=1, smooth=False)
def dust(mb, R, x, y, z, w, d, col='#F4E8D2', ground='#A8533A', k=700):
    """Polvere sparsa (farina, gesso, segatura): velo sfumato al centro e granelli sempre piu' radi verso il bordo."""
    a, b = hx(col), hx(ground); o, mb.t = getattr(mb, 't', None), None; ph = [R.uniform(0, 6.28) for _ in range(3)]
    for i in range(k):
        t = R.uniform(0, 6.28); q = abs(R.gauss(0, .42)); e = 1+.35*math.sin(2*t+ph[0])+.22*math.sin(3*t+ph[1])+.16*math.sin(5*t+ph[2]); px, py = x+w/2*q*e*math.cos(t), y+d/2*q*e*math.sin(t); veil = i < k*.22
        r = R.uniform(.035, .085)*max(.15, 1-q) if veil else .004+.022*R.random()**3*max(.2, 1.2-q); m = min(1, max(.10, (.34 if veil else .85)*(1-.55*q))*R.uniform(.8, 1.15)); c = tuple(lerp(u, v, m) for u, v in zip(b, a)); n = 7 if veil else 5; zz = z+(.0005 if veil else .002)+.0014*i/k
        if veil:                                                                                             # il velo svanisce nel colore del pavimento
            n = 10; rim_ = tuple(lerp(u, v, m*.12) for u, v in zip(b, a)); mb.add([(px, py, zz)]+[(px+r*R.uniform(.8, 1.7)*math.cos(6.283*j/n), py+r*R.uniform(.8, 1.7)*math.sin(6.283*j/n), zz) for j in range(n)], [(0, 1+j, 1+(j+1) % n) for j in range(n)], [uv(PLASTER, .4, .4)]*(n+1), [c]+[rim_]*n, mat=1, smooth=False); continue
        mb.add([(px+r*R.uniform(.55, 1.2)*math.cos(6.283*j/n), py+r*R.uniform(.55, 1.2)*math.sin(6.283*j/n), zz) for j in range(n)], [tuple(range(n))], [uv(PLASTER, .4, .4)]*n, [c]*n, mat=1, smooth=False)
    mb.t = o
def view(mb, w, h, seed=0, lit=1.):
    """Paesaggio oltre un'apertura (cielo, colline dorate, prato) sul piano XZ, bordo basso a z = 0."""
    H = lambda x, b, a, f: h*(b+a*math.sin(x/w*f+seed)); n = 12
    with glow(mb, '#FFFFFF'):
        c = lambda q: tuple(v*lit for v in hx(q)); mb.t = None; xs = [-w/2+w*i/n for i in range(n+1)]
        def band(lo, hi, c0, c1, y): mb.add([(x, y, lo(x)) for x in xs]+[(x, y, hi(x)) for x in xs], [(i, i+1, n+2+i, n+1+i) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+2), [c0]*(n+1)+[c1]*(n+1), smooth=False)
        g1, g2 = (lambda x: H(x, .42, .07, 4.)), (lambda x: H(x, .24, .05, 6.5)); band(g1, lambda x: h, c('#F2E6C8'), c('#8FC0DE'), 0); band(g2, g1, c('#B9BC7A'), c('#93AE86'), -.002); band(lambda x: 0, g2, c('#7E9A48'), c('#A9B858'), -.004)
def shavings(mb, R, x, y, z, w, d, k=30, col='#DDB077'):
    for _ in range(k):
        with put(mb, x+R.uniform(-w, w)/2, y+R.uniform(-d, d)/2, z+.008, R.uniform(0, 360)), tint(mb, col):
            r = R.uniform(.018, .04); f = lambda u, v: Vector((v*.05-.025, r*math.cos(5*u), r+r*math.sin(5*u))); a, b = len(mb.m), 0; sheet(mb, f, 6, 1, PLASTER, lambda u, v: lerp(.62, 1, u)); mb.m[a:] = [1]*(len(mb.m)-a)
# ---------- mobili base
def legs(mb, R, w, d, h, t=.08, col=OAK, kind='square', splay=0.):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*w/2, sy*d/2
            if kind == 'square': box(mb, R, (x, y, h/2), (t, t, h), col, 2, bev=.014)
            elif kind == 'log':
                with tint(mb, col): log(mb, R, (x+sx*splay, y+sy*splay, 0), (x, y, h), t*.6, wob=.12, seg=2)
            else: turn(mb, [(t*.32, 0, .7), (t*.55, .04, 1), (t*.35, .10, .8), (t*.62, h*.35, 1), (t*.62, h*.6, 1), (t*.35, h*.78, .8), (t*.6, h*.86, 1), (t*.6, h, 1)], col, (x, y, 0), n=9)
def p_table(R, w=1.8, d=.85, h=.8, col=OAK, kind='square', low=False, top=.08):
    """Tavolo da lavoro: assi larghe, fasce, piano basso opzionale."""
    mb = MB(); n = max(2, round(d/.24))
    for i in range(n): box(mb, R, (0, -d/2+d*(i+.5)/n, h-top/2), (w+R.uniform(-.02, .02), d/n-.008, top), col, bev=.018)
    legs(mb, R, w-.24, d-.2, h-top, .10, col, kind, .06)
    for sy in (-1, 1): box(mb, R, (0, sy*(d/2-.10), h-top-.07), (w-.28, .04, .13), col)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.12), 0, h-top-.07), (.04, d-.26, .13), col, 1)
    if low:
        for i in range(3): box(mb, R, (0, (i-1)*(d-.16)/3, .20), (w-.16, (d-.16)/3-.01, .04), col)
    return mb
def p_round_table(R, r=.6, h=.78, col=OAK):
    mb = MB(); n = 6
    for i in range(n):
        y = -r+2*r*(i+.5)/n; hw = math.sqrt(max(.01, r*r-(abs(y)-r/n*.35)**2)); box(mb, R, (0, y, h-.03), (2*hw, 2*r/n-.006, .06), col, bev=.014)
    turn(mb, [(r*.97, h-.085, .7), (r*1.0, h-.05, .9), (r*.98, h-.02, .9)], col, n=24)
    turn(mb, [(.10, .10, .8), (.13, .18, 1), (.07, .28, .8), (.12, .45, 1), (.08, .6, .85), (.16, h-.07, 1)], col, n=12)
    for i in range(4):
        with put(mb, 0, 0, 0, 90*i+45): box(mb, R, (.24, 0, .09), (.46, .10, .10), col, rot=Matrix.Rotation(.18, 4, 'Y')); soft(mb, (.46, 0, 0), (.12, .12, .08), col, 3)
    return mb
def p_stool(R, r=.19, h=.46, col=OAK, cushion=None):
    mb = MB(); turn(mb, [(0, h-.055, .5), (r*.92, h-.055, .6), (r, h-.035, 1), (r*.97, h, 1.05), (0, h+.004, 1)], col, reg=ENDS[0], n=16)
    for i in range(4): a = math.pi/4+math.pi*i/2; rod(mb, (r*1.02*math.cos(a), r*1.02*math.sin(a), 0), (r*.62*math.cos(a), r*.62*math.sin(a), h-.05), .024, col, .020, reg=W_PAINT[1])
    for i in range(2): a = math.pi/4+math.pi*i; rod(mb, (r*.88*math.cos(a), r*.88*math.sin(a), .17), (r*.88*math.cos(a+math.pi/2), r*.88*math.sin(a+math.pi/2), .17), .013, col, reg=W_PAINT[1])
    if cushion: soft(mb, (0, 0, h-.005), (r*2.1, r*2.1, .10), cushion, 3.4)
    return mb
def p_bench(R, w=1.6, d=.30, h=.45, col=OAK):
    mb = MB(); box(mb, R, (0, 0, h-.035), (w, d, .07), col, bev=.02)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.2), 0, (h-.07)/2), (.07, d*.8, h-.07), col, 2); box(mb, R, (sx*(w/2-.2), 0, .04), (.11, d*1.05, .08), col, 1)
    box(mb, R, (0, 0, .2), (w-.4, .05, .10), col); return mb
def p_shelf(R, w=1.4, n=2, d=.26, gap=.34, col=HONEY, fill=None):
    """Mensola a muro su staffe; fill(mb, R, w, ripiano) mette gli oggetti con z = 0 sul ripiano."""
    mb = MB()
    for k in range(n):
        z = k*gap; box(mb, R, (0, -d/2, z), (w, d, .045), col, bev=.012)
        for sx in (-1, 1): box(mb, R, (sx*(w/2-.14), -d*.42, z-.09), (.045, d*.95, .045), col, 1, Matrix.Rotation(-.62, 4, 'X')); box(mb, R, (sx*(w/2-.14), -.02, z-.10), (.05, .04, .22), col, 2)
        if fill:
            with put(mb, 0, -d/2, z+.024): fill(mb, R, w-.12, k)
    return mb
def p_chair(R, col=WALNUT, cushion=TEAL):
    mb = MB(); w, d, h = .44, .42, .46; box(mb, R, (0, 0, h-.02), (w, d, .045), col); soft(mb, (0, 0, h), (w*.94, d*.92, .07), cushion, 4)
    legs(mb, R, w-.07, d-.07, h-.04, .06, col, 'turned')
    for sx in (-1, 1): rod(mb, (sx*.18, d/2-.03, h), (sx*.19, d/2+.07, 1.0), .022, col, reg=W_PAINT[1])
    for z in (.66, .80): box(mb, R, (0, d/2+.025+(z-.6)*.12, z), (.36, .025, .07), col)
    with put(mb, 0, d/2+.075, 1.0, 0, 90): turn(mb, [(0, -.014, .9), (.20, -.014, .8), (.21, 0, 1), (.20, .014, .8), (0, .014, 1)], col, n=16)
    return mb
def p_chest(R, w=1.0, d=.55, h=.58, col=TEAL, trim=BRASS):
    """Cassapanca dipinta con fregi d'ottone."""
    mb = MB(); box(mb, R, (0, 0, .04), (w+.06, d+.06, .08), WALNUT)
    for i in range(3): box(mb, R, (0, 0, .08+(h-.2)*(i+.5)/3), (w, d, (h-.2)/3-.006), col, bev=.01)
    box(mb, R, (0, 0, h-.07), (w+.05, d+.05, .10), col, bev=.03); box(mb, R, (0, 0, h-.01), (w-.10, d-.10, .05), col, bev=.03)
    for sx in (-1, 0, 1): box(mb, R, (sx*(w/2-.10), 0, h/2), (.045, d+.035, h-.05), IRONC, 2, bev=.006); box(mb, R, (sx*(w/2-.10), 0, h-.055), (.05, d+.07, .11), IRONC, 1, bev=.01)
    box(mb, R, (0, -d/2-.035, h-.20), (.10, .03, .14), trim, 2)
    for sx in (-1, 1): vine(mb, R, sx*w*.21, -d/2-.012, .13, h-.30, trim)
    return mb
def vine(mb, R, x, y, z0, h, col, w=.10):
    """Fregio floreale dipinto, in rilievo di pochi millimetri, sul piano XZ."""
    rod(mb, (x, y, z0), (x, y, z0+h), .006, col, n=4)
    for i in range(4):
        z = z0+h*(i+.6)/4.4
        for sg in (-1, 1): rod(mb, (x, y, z-.02), (x+sg*w*(.9-.12*i), y, z+.03), .005, col, n=4); soft(mb, (x+sg*w*(.9-.12*i), y+.004, z+.01), (.045, .012, .035), col, 2, 0, 6, 4)
    soft(mb, (x, y+.004, z0+h), (.055, .012, .055), col, 2, 0, 7, 4)
def p_rug_round(R, r=.9, cols=(TEAL, CREAM, '#A8656B', '#8A8A5A')):
    mb = MB(); n = max(4, round(r/.075)); w = r/n
    for i in range(n): turn(mb, [(w*(i+1), .002, .55), (w*(i+.7), .021, .95), (w*(i+.35), .022, 1), (max(0, w*i-.004), .002, .6)], cols[(i*7//3) % len(cols)], reg=PLASTER, n=36, wob=.015, seed=i)
    return mb
def mb_quad(mb, p, c, q=1.):
    a = (p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0])
    with tint(mb, c): quad(mb, p if a > 0 else p[::-1], PLASTER, q)
def p_rug(R, w=3., d=2., cols=('#5E3A58', '#B98A3E', '#7A4260', '#C9A050', '#6A3E5E')):
    """Tappeto rettangolare a cornici con rombi e frange."""
    mb = MB(); z = .008; e = 0
    for i, c in enumerate(cols):
        a, b = w/2-e, d/2-e
        with tint(mb, c): quad(mb, [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)], PLASTER, 1., [(0, 0), (.9, 0), (.9, .8), (0, .8)])
        e += (.10, .05, .22, .04, 0)[i] if i < 5 else .1; z += .004
    a, b = w/2-e, d/2-e; k = max(2, round(a*2/.55))
    for i in range(k):
        x = -a+2*a*(i+.5)/k
        for s_, c in ((.23, cols[1]), (.17, cols[2]), (.08, cols[3])):
            z += .0008
            with tint(mb, c): quad(mb, [(x-s_, 0, z), (x, -s_*1.6, z), (x+s_, 0, z), (x, s_*1.6, z)], PLASTER, 1.)
    z += .0008; dm = lambda x, y, a_, b_, c, q=1.: [mb_quad(mb, [(x-a_, y, z), (x, y-b_, z), (x+a_, y, z), (x, y+b_, z)], c, q)]
    def edge(off, step, fn):                                                                         # motivo ripetuto lungo la cornice
        a, b = w/2-off, d/2-off
        for n_, L, put_ in ((max(4, round(2*a/step)), a, lambda t, s_: (t, s_*b, 0)), (max(3, round(2*b/step)), b, lambda t, s_: (s_*a, t, 1))):
            for i in range(n_):
                for s_ in (-1, 1): fn(i, *put_(-L+2*L*(i+.5)/n_, s_))
    edge(.26, .15, lambda i, x, y, v: (dm(x, y, .030 if v else .052, .052 if v else .030, cols[3] if i % 2 else '#4A6A78'), dm(x, y, .012, .012, cols[2])))
    edge(.26, .15, lambda i, x, y, v: [mb_quad(mb, [(x+(.075 if not v else k), y+(k if not v else .075), z), (x+(.090 if not v else k*.35), y+(k*.35 if not v else .090), z), (x+(.075 if not v else k*.2), y+(k*.2 if not v else .075), z), (x+(.060 if not v else k*.35), y+(k*.35 if not v else .060), z)][::1 if (k > 0) == bool(v) else -1], cols[1]) for k in (-.045, .045)])
    edge(.05, .075, lambda i, x, y, v: dm(x, y, .018, .018, cols[3] if i % 2 else '#C98A5E')); z += .0008
    for i in range(k):                                                                               # rametti e stelline nel campo
        x = -a+2*a*(i+.5)/k
        for s_ in (-1, 1):
            for q in range(4): dm(x+(.09+.045*q)*s_, .30+.012*q*q, .024-.003*q, .012, cols[1], .95); dm(x+(.09+.045*q)*s_, -.30-.012*q*q, .024-.003*q, .012, cols[1], .95)
            if i < k-1: dm(x+a/k, s_*(b-.10), .045, .030, '#4A6A78'); dm(x+a/k, s_*(b-.10), .018, .012, cols[3])
        dm(x, 0, .030, .046, '#4A6A78'); dm(x, 0, .012, .018, cols[3])
    for i in range(int(d/.032)):
        for sx in (-1, 1): y = -d/2+.032*(i+.5); L = R.uniform(.055, .095); t = R.uniform(-.018, .018); tube(mb, [(sx*w/2, y, .010), (sx*(w/2+L*.5), y+t*.4, .012), (sx*(w/2+L), y+t, .005)], .0055, .004, CREAM, 5, PLASTER, 2)
    for v in range(len(mb.v)): p = mb.v[v]; p.z += .004*math.sin(p.x*3)*math.sin(p.y*4)+.004
    return mb
def p_pegs(R, w=.8, hang=((-.2, .32, .95, '#7A4260'), (.2, .30, .90, TEAL))):
    mb = MB(); box(mb, R, (0, -.02, 0), (w, .04, .12), HONEY)
    for i in range(4): x = -w/2+w*(i+.5)/4; rod(mb, (x, -.03, 0), (x, -.13, .04), .014, OAK)
    for x, wd, L, c in hang:
        with put(mb, x, -.10, .03): drape(mb, wd, L, c, folds=3, amp=.045, seed=x*9)
    return mb
def curtain(mb, x, z, w, h, col, side=1, y=-.10):
    """Tenda raccolta da un laccio verso il lato side."""
    f = lambda u, v: Vector((x+side*w*(.5-(1-u)*(1-.62*math.exp(-((v-.38)/.22)**2))), y-.035*math.sin(u*22), z-h*(1-v)))
    with tint(mb, col):
        for fl in (False, True): sheet(mb, f, 22, 12, PLASTER, lambda u, v: .82+.18*math.sin(u*22+1.2), lambda u, v: (.1+.4*u, .1+.8*v), flip=fl)
    box(mb, R0_, (x+side*w*.36, y, z-h*.62), (w*.42, .10, .05), BRASS)
R0_ = random.Random(5)
# ---------- forno
def p_bread_oven(R):
    """Forno a cupola con bocca ad arco e brace; schiena su y = 0."""
    mb = MB()
    with put(mb, 0, -.15, 0):
        turn(mb, [(1.12, 0, .55), (1.14, .5, .85), (1.10, 1.0, 1), (.98, 1.5, 1), (.72, 1.95, 1), (.36, 2.2, 1), (0, 2.28, 1)], '#C2764E', reg=PLASTER, n=44, sm=3, wob=.03, rep=2)
        for z0, hw, hh, top in ((1.0, .42, .42, True), (.12, .24, .24, False)):
            with put(mb, 0, -1.10 if top else -1.12, z0):
                quad(mb, [(-hw, -.09, 0), (hw, -.09, 0), (hw, -.03, hh+.18), (-hw, -.03, hh+.18)], DARK, 1.)
                if top:
                    with put(mb, 0, -.12, .02): embers(mb, R, .66, .08, 34, .075, .85); flame(mb, R, .38, .52, 4)
                k = 9 if top else 7
                for i in range(k):
                    a = 180*(i+.5)/k
                    with put(mb, hw*1.12*math.cos(math.radians(a)), 0, .10+hw*1.12*math.sin(math.radians(a)), 0, 0, 90-a), tint(mb, '#C98F62'): stone(mb, R, -.10*(1.5 if top else 1), 0, .20*(1.5 if top else 1), .18 if top else .10, .24)
                if top:
                    with put(mb, 0, .05, -.06, 0, -90), tint(mb, '#D2A578'):
                        for i in range(4): stone(mb, R, -.66+.33*i, 0, .33, .42, .14)
    return mb
def p_peel(R, metal=False):
    """Pala da forno appoggiata: base a terra, si inclina verso +Y."""
    mb = MB()
    with put(mb, 0, 0, 0, 0, -9): rod(mb, (0, 0, .1), (0, 0, 1.55), .021, OAK, reg=W_PAINT[1]); box(mb, R, (0, 0, 1.78), (.34, .03, .50), '#7E8A92' if metal else PINE, 2, bev=.012); box(mb, R, (0, 0, 1.52), (.16, .035, .10), '#7E8A92' if metal else PINE, 2)
    return mb
def p_bread_rack(R, w=.95, h=1.75, n=4):
    mb = MB(); d = .42; legs(mb, R, w, d, h, .07, HONEY)
    for k in range(n+1):
        z = .22+(h-.32)*k/n
        for i in range(4): box(mb, R, (0, -d/2+d*(i+.5)/4, z), (w, .07, .03), HONEY)
        for i in range(4): loaf(mb, R, -w/2+w*(i+.5)/4, 0, z+.015, R.uniform(.24, .28), 90+R.uniform(-12, 12))
    return mb
def p_dough_trough(R):
    mb = MB(); L = 1.3
    for sx in (-1, 1):
        for sy in (-1, 1): rod(mb, (sx*.48, sy*.24, 0), (sx*.42, sy*.10, .56), .032, OAK, reg=W_PAINT[1])
        box(mb, R, (sx*.46, 0, .30), (.05, .36, .05), OAK, 1)
    for sy in (-1, 1): box(mb, R, (0, sy*.20, .68), (L, .035, .30), PINE, rot=Matrix.Rotation(-sy*.42, 4, 'X'))
    box(mb, R, (0, 0, .56), (L-.06, .26, .04), PINE)
    for sx in (-1, 1): box(mb, R, (sx*(L/2-.04), 0, .68), (.04, .42, .26), PINE, 1)
    soft(mb, (0, 0, .58), (L-.14, .36, .16), '#F0E2C2', 3.4, .10); return mb
def p_kneading_table(R):
    mb = p_table(R, 1.9, .95, .84, '#9A6A40', low=True, top=.10)
    for x, y in ((-.05, .16), (.22, .20), (.08, -.06), (.36, -.02)): soft(mb, (x, y, .84), (.24, .22, .13), '#F0DFB8', 2.4)
    bowl(mb, -.52, .08, .84, .20, OAK, '#F6EDD8'); drops(mb, .25, 0, .842, .9, .6, '#F6EDD8', 7, R)
    with put(mb, .62, -.10, .90, 35): rod(mb, (-.20, 0, 0), (.20, 0, 0), .042, PINE, reg=W_PAINT[1]); [rod(mb, (s_*.20, 0, 0), (s_*.30, 0, 0), .018, PINE) for s_ in (-1, 1)]
    with put(mb, -.62, -.46, .845): towel(mb, .34, .34, STRAWC, over=.22)
    for x in (-.5, -.1): merge(mb, pot(R, 1.0), x, 0, .22)
    box(mb, R, (.42, 0, .27), (.5, .5, .05), IRONC); soft(mb, (.45, 0, .30), (.36, .34, .10), CREAM, 3, .12); return mb
def p_hatch(R, w=1.35):
    """Finestra di vendita vista da dentro: banco, imposta aperta, pani."""
    mb = MB(); 
    with put(mb, 0, -.03, 1.0): view(mb, w, .95, 1.)
    for sx in (-1, 1): box(mb, R, (sx*(w/2+.05), -.07, 1.48), (.12, .14, 1.05), HONEY, 2)
    box(mb, R, (0, -.09, 2.02), (w+.4, .20, .14), HONEY); box(mb, R, (0, -.24, .95), (w+.35, .52, .08), OAK, bev=.02)
    for sx in (-1, 1): box(mb, R, (sx*w*.42, -.20, .72), (.07, .50, .07), HONEY, 1, Matrix.Rotation(-.75, 4, 'X'))
    with put(mb, w/2+.06, -.12, 1.02, -65): [box(mb, R, (.11+.2*i, 0, .42), (.19, .035, .84), PINE, 2) for i in range(3)]; [box(mb, R, (.3, -.03, z), (.56, .025, .08), PINE) for z in (.18, .66)]
    for i in range(6): loaf(mb, R, -.42+.24*(i % 3)+R.uniform(-.02, .02), -.16-.20*(i//3), .99, .26, R.uniform(-15, 15))
    with put(mb, .42, -.48, .995): towel(mb, .30, .32, STRAWC, over=.30)
    return mb
# ---------- fucina
def p_forge(R):
    """Fucina rialzata con cappa rastremata; schiena e fianco sinistro al muro."""
    mb = MB(); w, d, h = 1.7, 1.15, .85
    with put(mb, 0, -d/2, 0):
        for x, y, rz, L in face_sides(-w/2, w/2, -d/2, d/2):
            with put(mb, x, y, 0, rz), tint(mb, '#746C68'): stone_wall(mb, R, L, h, 0, d=.10, row=(.18, .26), wd=(.24, .42))
        box(mb, R, (0, 0, h-.01), (w, d, .06), '#4A4442')
        for i in range(7):
            with put(mb, -w/2+w*(i+.5)/7, -d/2+.02, h, 0, -90), tint(mb, '#7E7672'): stone(mb, R, -.12, -.10, .24, .24, .10)
        with put(mb, -.05, .05, h+.03): embers(mb, R, 1.35, .85, 95, .09, .62); 
        with put(mb, -.1, .12, h+.10): embers(mb, R, .75, .5, 50, .09, .95); flame(mb, R, .52, .66, 6)
        with put(mb, .25, -d/2-.10, 0): quad(mb, [(-.24, -.02, .06), (.24, -.02, .06), (.24, -.02, .42), (-.24, -.02, .42)], DARK, 1.); 
        with put(mb, .25, -d/2-.16, .08): embers(mb, R, .4, .08, 16, .06, .8)
        prof = [(.92, .62, 1.72), (.90, .60, 1.86), (.42, .34, 2.45), (.26, .24, 2.75), (.25, .23, 4.1)]                      # cappa di lamiera
        for (a0, b0, z0), (a1, b1, z1) in zip(prof, prof[1:]):
            q0 = [(-a0, -b0+.08, z0), (a0, -b0+.08, z0), (a0, b0-.06, z0), (-a0, b0-.06, z0)]; q1 = [(-a1, -b1+.08, z1), (a1, -b1+.08, z1), (a1, b1-.06, z1), (-a1, b1-.06, z1)]
            with tint(mb, '#5C5654'):
                for i in range(4): j = (i+1) % 4; quad(mb, [q0[i], q0[j], q1[j], q1[i]], PLASTER, (.9, .8, 1, .8)[i]); quad(mb, [q1[i], q1[j], q0[j], q0[i]], PLASTER, .35)
        for z, a, b in ((1.79, .94, .62), (2.75, .29, .25)): box(mb, R, (0, -b+.07, z), (2*a, .03, .08), IRONC); [box(mb, R, (sx*a, .01, z), (.03, 2*b-.12, .08), IRONC, 1) for sx in (-1, 1)]
        for sx in (-1, 1): box(mb, R, (sx*.80, .46, 1.3), (.10, .10, .9), IRONC, 2)
    return mb
def p_bellows(R):
    mb = MB(); legs(mb, R, .5, .85, .52, .08, HONEY); box(mb, R, (0, 0, .54), (.62, 1.0, .06), HONEY, 1)
    for k in range(4):
        z = .58+.075*k; soft(mb, (0, .02, z), (.58-.02*k, .98-.04*k, .10), '#8A4A30', 5, .02)
    with put(mb, 0, 0, .90, 0, 5): box(mb, R, (0, 0, 0), (.60, 1.0, .055), OAK, 1, bev=.02); [box(mb, R, (0, y, .035), (.50, .05, .02), IRONC) for y in (-.3, .3)]
    rod(mb, (0, -.45, .62), (0, -.85, .74), .06, IRONC, .035); rod(mb, (.05, .1, .92), (.05, .55, 1.75), .028, OAK, reg=W_PAINT[1]); return mb
def p_anvil(R):
    mb = MB(); turn(mb, [(.40, 0, .55), (.34, .10, .85), (.31, .44, 1)], '#6E4E36', reg=W_PAINT[2], n=20, wob=.16, rep=3); turn(mb, [(.31, .44, .8), (.30, .47, 1), (0, .475, 1)], '#B98A5E', reg=ENDS[0], n=20); turn(mb, [(.355, .28, .8), (.355, .33, 1)], IRONC, reg=PLASTER, n=16)
    st = '#66717A'
    box(mb, R, (0, 0, .51), (.44, .28, .08), st, bev=.03); box(mb, R, (0, 0, .60), (.24, .18, .12), st, bev=.05); box(mb, R, (0, 0, .745), (.60, .20, .17), st, bev=.03); box(mb, R, (.02, 0, .835), (.56, .19, .015), '#A9BAC4', bev=.004)
    with put(mb, -.29, 0, .76, 0, 0, -90): turn(mb, [(.09, 0, .8), (.075, .14, 1), (.035, .30, 1), (0, .38, 1)], st, reg=PLASTER, n=12)
    with put(mb, .05, .0, .87, 25): hammer(mb, R)
    return mb
def hammer(mb, R, L=.34, big=1.): rod(mb, (0, -L/2, 0), (0, L/2, 0), .014*big, OAK, reg=W_PAINT[1]); box(mb, R, (0, L/2-.02, 0), (.13*big, .05*big, .05*big), '#59636B', bev=.01)
def hang_tool(mb, R, kind, L=.4):
    """Attrezzo appeso a un chiodo a z = 0, sul piano XZ."""
    rod(mb, (0, 0, .0), (0, -.06, .015), .008)
    with put(mb, 0, -.045, -.01):
        if kind == 'tongs':
            for s_ in (-1, 1): rod(mb, (s_*.035, 0, 0), (-s_*.012, 0, -L*.68), .009, '#6A6F74'); rod(mb, (-s_*.012, 0, -L*.68), (-s_*.035, 0, -L*.85), .012, '#6A6F74'); rod(mb, (-s_*.035, 0, -L*.85), (s_*.0, 0, -L), .010, '#6A6F74')
        elif kind in ('hammer', 'mallet'): rod(mb, (0, 0, .02), (0, 0, -L), .015, OAK, reg=W_PAINT[1]); box(mb, R, (0, 0, -.02), (.15, .06, .07) if kind == 'hammer' else (.18, .10, .11), '#626B72' if kind == 'hammer' else PINE, bev=.012)
        elif kind == 'saw': 
            box(mb, R, (0, 0, -.05), (.12, .03, .12), OAK, 2, bev=.03)
            with tint(mb, STEEL): quad(mb, [(-.05, -.006, -.10), (-.03, -.006, -L*1.2), (.03, -.006, -L*1.2), (.06, -.006, -.10)], PLASTER, 1.)
        elif kind == 'shoe':
            for i in range(9): a, b = math.pi*(.15+1.7*i/9)-math.pi/2*0+1.57, math.pi*(.15+1.7*(i+1)/9)+1.57; rod(mb, (.07*math.cos(a), 0, -.08+.085*math.sin(a)), (.07*math.cos(b), 0, -.08+.085*math.sin(b)), .012, '#7E8890', n=5)
        elif kind == 'blade':
            rod(mb, (0, 0, .0), (0, 0, -.10), .014, OAK); vs = [(-.032, 0, -.10), (0, -.012, -.10), (.032, 0, -.10), (-.032, 0, -L), (0, -.012, -L), (.032, 0, -L), (0, 0, -L-.12)]
            with tint(mb, '#A9C0CE'): mb.add(vs, [(3, 4, 1, 0), (4, 5, 2, 1), (3, 6, 4), (4, 6, 5)], [uv(PLASTER, .3, .3)]*7, [.75, 1., .95, .75, 1., .95, 1.], smooth=False)
        else: rod(mb, (0, 0, .02), (0, 0, -L*.42), .017, OAK, reg=W_PAINT[1]); box(mb, R, (0, 0, -L*.68), (.035, .012, L*.52), STEEL, 2, bev=.004)
def p_tool_rail(R, kinds, w=1.6, L=.42, board=False):
    """Rastrelliera a parete: kinds elenca gli attrezzi da sinistra a destra."""
    mb = MB()
    if board:
        for i in range(3): box(mb, R, (0, -.02, -.28+.24*(i-1)*1.0+.05), (w+.16, .035, .235), '#6A4630')
    else: box(mb, R, (0, -.02, 0), (w, .04, .10), HONEY)
    for i, k in enumerate(kinds):
        with put(mb, -w/2+w*(i+.5)/len(kinds), -.035, .0): hang_tool(mb, R, k, L*R.uniform(.85, 1.1))
    return mb
def p_grindstone(R):
    mb = MB(); legs(mb, R, .5, .6, .5, .08, OAK, 'log', .06)
    for sx in (-1, 1): box(mb, R, (sx*.17, 0, .52), (.07, .85, .09), OAK, 1)
    with put(mb, 0, 0, .60, 0, 0, 90): turn(mb, [(0, -.06, .8), (.33, -.06, .85), (.345, 0, 1), (.33, .06, .85), (0, .06, .8)], '#A9A6A0', reg=S_PAINT[1], n=26); rod(mb, (0, 0, -.28), (0, 0, .32), .022)
    rod(mb, (.32, 0, .60), (.32, -.16, .55), .015); rod(mb, (.30, -.16, .55), (.42, -.16, .55), .02, OAK); box(mb, R, (0, -.36, .10), (.22, .34, .035), PINE, 1, Matrix.Rotation(.2, 4, 'X')); box(mb, R, (0, .40, .46), (.36, .22, .16), PINE); return mb
def p_smith_bench(R):
    mb = p_table(R, 1.8, .75, .86, '#6E4C34', low=True, top=.10)
    with put(mb, -.72, -.32, .86): box(mb, R, (0, 0, .05), (.22, .16, .10), '#59636B', bev=.02); [box(mb, R, (s_*.055, -.02, .15), (.05, .22, .13), '#6C7881', bev=.015) for s_ in (-1, 1)]; rod(mb, (-.22, -.02, .13), (.14, -.02, .13), .016); rod(mb, (-.22, -.10, .13), (-.22, .06, .13), .010)
    for x, y, a in ((-.1, .12, 70), (.45, -.12, 20), (.62, .16, 100)):
        with put(mb, x, y, .885, a): hammer(mb, R, .30)
    for x, a in ((.15, -20), (.30, 60)):
        with put(mb, x, .02, .87, a, -90): hang_tool(mb, R, 'tongs', .42)
    for i in range(5): box(mb, R, (-.45+.2*i, R.uniform(-.1, .1), .245), (.05, .5, .04), '#7F97A6', 1)
    return mb
def p_coal_bin(R):
    mb = MB()
    for z in (.10, .28, .46):
        for sg in (-1, 1): box(mb, R, (0, sg*.36, z), (.80, .04, .165), HONEY); box(mb, R, (sg*.40, 0, z), (.04, .72, .165), HONEY, 1)
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*.40, sy*.36, .29), (.08, .08, .58), HONEY, 2)
    with tint(mb, '#46424A'): [boulder(mb, R, (R.uniform(-.28, .28), R.uniform(-.24, .24), .40+R.uniform(0, .14)), (.18, .16, .14), .22) for _ in range(26)]
    return mb
def p_barrel(R, r=.36, h=.80, liquid=None, stick=False):
    mb = MB(); barrel(mb, R, r, h, liquid or '#4A3626', '#9A6E46'); stick and rod(mb, (.05, .05, h*.4), (r*.9, .10, h*1.7), .02, OAK, reg=W_PAINT[1]); return mb
def p_bucket(R, r=.17, h=.30, liquid=None, col='#9A6E46'):
    mb = MB(); turn(mb, [(0, 0, .5), (r*.82, 0, .7), (r, h, 1), (r*.92, h, .8), (r*.8, h*.3, .4), (0, h*.3, .4)], col, reg=W_PAINT[2], n=14, rep=3)
    for z in (.25, .78): turn(mb, [(r*(.82+.18*z)+.006, h*z-.018, .8), (r*(.82+.18*z)+.010, h*z+.018, 1)], IRONC, reg=PLASTER, n=14)
    if liquid: turn(mb, [(r*.93, h*.80, 1), (0, h*.81, 1)], liquid, reg=PLASTER, n=14)
    pr = [(-r, 0, h)]+[(-r*math.cos(math.pi*i/6), 0, h+r*.75*math.sin(math.pi*i/6)) for i in range(1, 6)]+[(r, 0, h)]; [rod(mb, a, b, .007, n=4) for a, b in zip(pr, pr[1:])]; return mb
def p_basket(R, r=.28, h=.32, fill=None):
    mb = MB(); merge(mb, basket(R, r, h))
    if fill == 'wool': [soft(mb, (R.uniform(-r, r)*.55, R.uniform(-r, r)*.55, h*.62+R.uniform(0, .10)), (.20, .19, .16), '#EDE0C4', 2.2, .2, 9, 6) for _ in range(13)]
    elif fill == 'logs': [log(mb, R, (-r*.7+R.uniform(-.05, .05), y, h*.8+R.uniform(0, .12)), (r*.8, y+.05, h*.9+R.uniform(0, .15)), .045, wob=.2, seg=1) for y in (-.12, -.02, .08, .14)]
    elif fill == 'straw':
        with tint(mb, STRAWC): [log(mb, R, (R.uniform(-r, r)*.7, R.uniform(-r, r)*.7, h*.75), (R.uniform(-r, r)*1.1, R.uniform(-r, r)*1.1, h+R.uniform(.02, .12)), .012, seg=1) for _ in range(34)]
    elif fill: [soft(mb, (R.uniform(-r, r)*.5, R.uniform(-r, r)*.5, h*.7+R.uniform(0, .07)), (.12, .12, .11), fill, 2.2) for _ in range(9)]
    return mb
def p_logs(R, w=.9, rows=4): mb = MB(); merge(mb, woodpile(R, w, rows), 0, 0, 0); return mb
# ---------- tintoria
def p_cauldron_stove(R, liquid='#3E4FA8'):
    mb = MB(); s = .95; h = .48
    for x, y, rz, L in face_sides(-s/2, s/2, -s/2, s/2):
        with put(mb, x, y, 0, rz), tint(mb, '#A9573C'):
            for r_ in range(4):
                n = 5; [box(mb, R, (min(L-.09, max(.09, L*(i+.5+.5*(r_ % 2))/n)), 0, .06+.12*r_), (L/n-.015, .09, .105), None, bev=.012) for i in range(n)]
    box(mb, R, (0, 0, h-.03), (s-.04, s-.04, .05), '#6A4A40')
    with put(mb, .1, -s/2-.06, .05): quad(mb, [(-.16, 0, 0), (.16, 0, 0), (.16, 0, .26), (-.16, 0, .26)], DARK, 1.)
    with put(mb, .1, -s/2-.10, .06): embers(mb, R, .26, .05, 10, .055, .9)
    with put(mb, 0, 0, h): embers(mb, R, .75, .75, 40, .07, .7)
    turn(mb, [(.10, h+.05, .5), (.32, h+.08, .7), (.42, h+.25, 1), (.40, h+.42, 1), (.34, h+.52, .9), (.39, h+.56, 1.1), (.35, h+.56, .8), (.32, h+.48, .5)], '#9A4E2A', reg=PLASTER, n=28, sm=2); turn(mb, [(.335, h+.50, 1), (0, h+.51, 1)], liquid, reg=PLASTER, n=18)
    rod(mb, (.05, 0, h+.4), (-.42, .10, h+.95), .022, OAK, reg=W_PAINT[1]); return mb
def p_dye_tub(R, liquid, r=.52, h=.55):
    mb = MB(); n = 18
    with tint(mb, '#9A6E48'):
        for i in range(n): a = 2*math.pi*i/n; plank(mb, R, (r*math.cos(a), r*math.sin(a), h/2), (.05, 2*math.pi*r/n-.006, h+R.uniform(-.02, .02)), Matrix.Rotation(a, 4, 'Z'), 2, .01)
    for z in (.12, .42): turn(mb, [(r+.030, z-.03, .8), (r+.034, z+.03, 1)], IRONC, reg=PLASTER, n=24)
    turn(mb, [(r-.02, h-.09, .9), (r*.6, h-.085, 1), (r*.4, h-.095, .8), (0, h-.085, 1)], liquid, reg=PLASTER, n=22); rod(mb, (-.1, 0, h-.12), (.5, .22, h+.5), .022, OAK, reg=W_PAINT[1]); return mb
def fill_pigments(mb, R, w, k):
    cs = ('#3E57A8', '#B03A4A', '#D9A02E', '#C9622E', '#5E8A3E', '#7A3E7A') if k == 0 else ('#C9622E', '#3E7AA8', '#D9A02E', '#6E9A4E', '#B03A58', '#2E4A8A')
    for i, c in enumerate(cs): x = -w/2+w*(i+.5)/6; turn(mb, [(0, 0, .6), (.062, 0, .7), (.066, .11, 1), (.045, .135, .9)], c, (x, 0, 0), PLASTER, 10); turn(mb, [(.052, .13, .7), (.054, .17, 1), (0, .172, 1)], '#C9A878', (x, 0, 0), PLASTER, 10)
def p_loom(R):
    """Telaio orizzontale con ordito, pettine e tela a strisce."""
    mb = MB(); W, D = 1.5, 1.7; c = '#8E6440'
    for sx in (-1, 1):
        for y, h in ((-.80, .86), (-.05, 1.75), (.80, 1.05)): box(mb, R, (sx*W/2, y, h/2), (.10, .12, h), c, 2, bev=.018)
        for z in (.30, .72): box(mb, R, (sx*W/2, 0, z), (.08, D, .10), c, 1)
    for y, z, r in ((-.80, .80, .065), (.80, .98, .075), (-.05, 1.70, .05), (-.72, .32, .06)): rod(mb, (-W/2-.12, y, z), (W/2+.12, y, z), r, c, reg=W_PAINT[1])
    for y in (-.12, .08): rod(mb, (-W/2+.1, y, 1.36), (W/2-.1, y, 1.36), .018, PINE); rod(mb, (-W/2+.1, y, .68), (W/2-.1, y, .68), .018, PINE); [rod(mb, (x, y, 1.36), (x, -.05, 1.68), .005, CREAM, n=4) for x in (-.4, .4)]
    k = 46
    for i in range(k):                                                                           # ordito
        x = -W/2+.14+(W-.28)*i/(k-1)
        for a, b in (((x, .80, 1.05), (x, .05, .92 if i % 2 else 1.02)), ((x, .05, .92 if i % 2 else 1.02), (x, -.35, .90))): rod(mb, a, b, .0035, '#EFE4C8', n=3)
        if i % 2: rod(mb, (x, -.12, .68), (x, -.12, 1.36), .003, '#EFE4C8', n=3)
    box(mb, R, (0, -.30, .96), (W-.12, .05, .22), PINE)
    f = lambda u, v: Vector((lerp(-W/2+.14, W/2-.14, u), lerp(-.86, -.33, v), .87+.03*v)) if v > 0 else Vector((lerp(-W/2+.14, W/2-.14, u), -.875, .60))
    cols = ('#3E57A6', '#6A4A8A', '#B4475A', '#C9584A', '#6E9A4E', '#D9A94A', '#EADBB8')
    for i, cl in enumerate(cols):
        a, b = i/7, (i+1)/7
        with tint(mb, cl): sheet(mb, lambda u, v: f(lerp(a, b, u), v), 1, 6, PLASTER, 1., lambda u, v: (.2+.05*u, .1+.5*v), smooth=False)
    with put(mb, 0, -1.12, 0): merge(mb, p_bench(R, 1.1, .26, .52, c))
    return mb
def p_spinning_wheel(R):
    mb = MB(); c = '#8E6440'; box(mb, R, (0, 0, .46), (.85, .16, .06), c, rot=Matrix.Rotation(-.10, 4, 'Y'))
    for x, y in ((-.36, 0), (.34, -.16), (.34, .16)): rod(mb, (x*1.15, y*1.4, 0), (x, y*.4, .45), .024, c, reg=W_PAINT[1])
    for y in (-.07, .07): rod(mb, (.22, y, .46), (.22, y, .92), .020, c, reg=W_PAINT[1])
    with put(mb, .22, 0, .90):
        n = 18; r = .36; [rod(mb, (r*math.cos(2*math.pi*i/n), 0, r*math.sin(2*math.pi*i/n)), (r*math.cos(2*math.pi*(i+1.1)/n), 0, r*math.sin(2*math.pi*(i+1.1)/n)), .024, c, n=6) for i in range(n)]; [rod(mb, (0, 0, 0), (r*math.cos(math.pi*i/5), 0, r*math.sin(math.pi*i/5)), .011, c, n=5) for i in range(10)]; rod(mb, (0, -.09, 0), (0, .09, 0), .035, c)
    for z, r in ((.50, .02), (.86, .014)): rod(mb, (-.32, 0, .46), (-.32, 0, .95), r, c)
    soft(mb, (-.32, 0, .90), (.16, .16, .30), '#EDE0C4', 2.2, .15); return mb
def p_fabric_rack(R):
    mb = MB(); c = HONEY; cs = ['#3E57A6', '#A9583E', '#4A62B0', '#C9824A', '#B4475A', '#6E9A4E', '#56689A', '#8A9A5A', '#A9583E', '#D3943C']
    for sx in (-1, 1): box(mb, R, (sx*.55, 0, .95), (.07, .10, 1.9), c, 2); box(mb, R, (sx*.55, -.05, .04), (.09, .55, .08), c, 1)
    for k in range(5):
        z = .24+.36*k; rod(mb, (-.62, 0, z), (.62, 0, z), .02, c)
        for i, x in enumerate((-.27, .27)):
            with put(mb, x, -.02, z, 0, 0, 90): turn(mb, [(.03, -.25, .5), (.13, -.25, .75), (.135, -.24, 1), (.135, .24, 1), (.13, .25, .75), (.03, .25, .5)], cs[k*2+i], reg=PLASTER, n=14, wob=.05)
            with put(mb, x, -.13, z): drape(mb, .48, .20, cs[k*2+i], folds=2, amp=.008, seed=k)
    return mb
def p_cloth_pole(R, w=1.6, cs=('#3E57A6', '#B4475A', '#7E9A4E', '#D3A03C', CREAM), L=.8):
    """Pertica con teli e matasse; origine al centro della pertica."""
    mb = MB(); rod(mb, (-w/2-.1, 0, 0), (w/2+.1, 0, 0), .025, HONEY, reg=W_PAINT[1])
    for i, c in enumerate(cs):
        x = -w/2+w*(i+.5)/len(cs); q = w/len(cs)*.82; l = L*R.uniform(.75, 1.1)
        with put(mb, x, -.02, .028): drape(mb, q, l, c, folds=2, amp=.03, seed=i*2)
        with put(mb, x, .025, .028, 180): drape(mb, q, l*.7, c, folds=2, amp=.03, seed=i*3)
    return mb
# ---------- vasaio
def p_kiln(R):
    mb = MB(); 
    with put(mb, 0, -.45, 0):
        turn(mb, [(.98, 0, .6), (.98, .62, .9), (.90, .74, 1), (.80, 1.3, 1), (.55, 1.72, 1), (.24, 1.95, 1), (.22, 2.12, .9), (.26, 2.16, 1), (.15, 2.16, .5), (0, 2.0, .2)], '#C9784E', reg=PLASTER, n=40, sm=3, wob=.025, rep=2)
        for z0, r, k, big in ((.80, .40, 11, 1), (.08, .24, 7, 0)):
            with put(mb, 0, -.90 if big else -1.0, z0):
                quad(mb, [(-r, -.06, 0), (r, -.06, 0), (r*.9, .02, r*1.5), (-r*.9, .02, r*1.5)], DARK, 1.)
                for i in range(k):
                    a = 180*(i+.5)/k
                    with put(mb, r*1.08*math.cos(math.radians(a)), .02, .12+r*1.08*math.sin(math.radians(a)), 0, 0, 90-a): box(mb, R, (0, -.06, .09), (2.0*r*1.7/k, .28, .18), '#B9603C', 2, bev=.015)
                if big: 
                    for sg in (-1, 1): box(mb, R, (sg*r*1.27, -.04, .06), (.18, .26, .13), '#B9603C')
                    box(mb, R, (0, -.14, -.05), (1.25, .40, .09), '#C98058', bev=.02)
                    with put(mb, 0, -.12, 0): embers(mb, R, .6, .14, 30, .07, .8); flame(mb, R, .42, .48, 4)
                else: merge(mb, woodpile(R, .40, 2), 0, .25, 0)
    return mb
def p_kick_wheel(R):
    mb = MB(); c = OAK; legs(mb, R, .62, .62, .52, .08, c, 'log', .05)
    turn(mb, [(.0, .52, .6), (.52, .52, .7), (.55, .56, 1), (.54, .64, 1), (.49, .64, .8), (.47, .57, .5), (0, .57, .5)], c, n=24); turn(mb, [(0, .60, .6), (.33, .60, .7), (.34, .66, 1), (0, .665, 1)], '#A9A096', reg=PLASTER, n=22); rod(mb, (0, 0, .1), (0, 0, .6), .035)
    turn(mb, [(0, .10, .6), (.40, .10, .7), (.41, .16, 1), (0, .165, 1)], '#8E8478', reg=PLASTER, n=22)
    turn(mb, [(.0, .665, .7), (.15, .665, .8), (.17, .74, 1), (.14, .84, .95), (.15, .90, 1.05), (.12, .90, .8), (.10, .76, .4), (0, .75, .4)], '#9A9088', reg=PLASTER, n=18, wob=.03); return mb
def fill_pots(cols):
    def f(mb, R, w, k):
        n = 7
        for i in range(n):
            x = -w/2+w*(i+.5)/n; c = R.choice(cols); q = R.random()
            if q < .4: bowl(mb, x, 0, 0, R.uniform(.075, .10), c)
            else: jar(mb, x, 0, 0, c, R.uniform(.16, .26), R.uniform(.065, .09), R.uniform(.4, .75))
    return f
def p_clay_table(R):
    mb = p_table(R, 1.35, .80, .78, '#7E5638', 'log'); soft(mb, (.0, .08, .78), (.46, .36, .22), '#A39A90', 5, .10); soft(mb, (.30, -.18, .78), (.16, .14, .11), '#A39A90', 2.4, .1); drops(mb, 0, 0, .782, .8, .5, '#B5ABA0', 4, R)
    for i in range(4): rod(mb, (-.52+.07*i, -.26, .79), (-.48+.07*i, .02, .79), .010, PINE)
    with put(mb, -.2, -.40, .785): towel(mb, .26, .26, '#D9C7A4', over=.12)
    return mb
def p_tile_rack(R):
    mb = MB(); cs = (TEAL, '#6FA3A0', CREAM, '#C98A5A', '#A34A34', '#E0CDA6')
    for sx in (-1, 1): box(mb, R, (sx*.42, .10, .40), (.05, .06, .86), HONEY, 2, Matrix.Rotation(-.35, 4, 'X')); box(mb, R, (sx*.42, .12, .30), (.05, .06, .62), HONEY, 2, Matrix.Rotation(.55, 4, 'X'))
    for r_ in range(3):
        y, z = -.04+.105*r_, .30+.24*r_; box(mb, R, (0, y-.02, z-.02), (.92, .09, .03), HONEY)
        for i in range(6): box(mb, R, (-.36+.145*i, y, z+.085), (.125, .02, .17), cs[(i+r_*2) % 6], 2, Matrix.Rotation(-.35, 4, 'X'), .006)
    return mb
def p_big_jar(R, h=.95, r=.36, col=TEAL):
    mb = MB(); jar(mb, 0, 0, 0, col, h, r, .55); turn(mb, [(r*.47, h*.835, .8), (r*.68, h*.98, 1), (r*.68, h*1.005, 1.05)], '#A9633E', reg=PLASTER, n=20); return mb
# ---------- erborista
def p_apothecary(R):
    mb = MB(); w, d = 1.7, .42; c = '#7A4A30'
    box(mb, R, (0, -d/2, .06), (w+.10, d+.06, .12), c); box(mb, R, (0, -d/2, .68), (w, d, 1.14), c, 2); box(mb, R, (0, -d/2-.03, 1.28), (w+.12, d+.12, .07), c, bev=.02)
    for r_ in range(4):
        for i in range(5): x, z = -w/2+.08+(w-.16)*(i+.5)/5, .23+.27*r_; box(mb, R, (x, -d-.01, z), ((w-.16)/5-.025, .035, .235), R.choice(('#94603C', '#8A5636', '#9E6A44')), bev=.012); soft(mb, (x, -d-.045, z-.015), (.035, .035, .035), BRASS, 2, 0, 7, 4)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.03), -.14, 1.78), (.07, .28, .98), c, 2)
    box(mb, R, (0, -.015, 1.78), (w, .03, .98), '#5E3826', 2); box(mb, R, (0, -.14, 1.74), (w-.08, .27, .04), c)
    for i in range(9): a = math.pi*(i+.5)/9; x = (w/2)*math.cos(a); box(mb, R, (x, -.16, 2.24+.20*math.sin(a)), (.34, .34, .07), c, rot=Matrix.Rotation(-(a-math.pi/2)*-.42*-1, 4, 'Y'), bev=.015)
    for k, z in enumerate((1.32, 1.765)):
        for i in range(9): x = -w/2+.14+(w-.28)*i/8; bottle(mb, x, -.15+R.uniform(-.03, .03), z, R.choice(('#4E7A3E', '#6E9A4A', '#A96A2A', '#8A9A4A')), R.uniform(.20, .32), R.uniform(.045, .065))
    return mb
def fill_bottles(mb, R, w, k):
    for i in range(6): bottle(mb, -w/2+w*(i+.5)/6, 0, 0, R.choice(('#4E7A3E', '#6E9A4A', '#B9742A', '#A34A2E', '#8AA06A')), R.uniform(.17, .27), R.uniform(.045, .06))
def p_herbal_counter(R):
    """Banco a mezzaluna con bilancia d'ottone, mortaio e libri; lato curvo verso -Y."""
    mb = MB(); r, d, h = 1.0, .62, .84; c = '#7E4E32'; n = 14; E = lambda q, a: (r*q*math.cos(a), .24-(d+.24)*q*math.sin(a))
    for i in range(n):
        a0, a1 = math.pi*i/n, math.pi*(i+1)/n; (x0, y0), (x1, y1) = E(.94, a0), E(.94, a1); m = Vector(((x0+x1)/2, (y0+y1)/2, 0)); L = math.hypot(x1-x0, y1-y0); an = math.atan2(y1-y0, x1-x0)
        box(mb, R, (m.x, m.y, h*.5), (L-.006, .05, h-.08), c, 2, Matrix.Rotation(an, 4, 'Z')); box(mb, R, (m.x*1.012, m.y-.02, h*.5), (L*.62, .05, h*.52), '#94603C', 2, Matrix.Rotation(an, 4, 'Z')); box(mb, R, (m.x*1.01, m.y-.02, .07), (L, .08, .14), c, 0, Matrix.Rotation(an, 4, 'Z'))
    box(mb, R, (0, .22, h/2), (1.86, .05, h-.08), c)
    T = [E(1.04, math.pi*i/24) for i in range(25)]
    for z0, z1, q in ((h-.05, h+.01, 1.),):
        k = len(T)
        with tint(mb, '#A56E44'): mb.add([(x, y, z1) for x, y in T], [tuple(range(k))[::-1]], [uv(W_PAINT[2], .3+.2*x, .5+.4*y) for x, y in T], [1.]*k, smooth=False); mb.add([(x, y, z) for z in (z0, z1) for x, y in T], [(i+1, i, k+i, k+i+1) for i in range(k-1)]+[(0, k-1, 2*k-1, k)], [uv(W_PAINT[2], .02*(i % 25), .3+.2*(i//25)) for i in range(2*k)], [.7]*k+[.95]*k, smooth=False)
    z = h+.01; turn(mb, [(.09, 0, .7), (.10, .02, 1), (.02, .04, .9), (.018, .20, 1), (.03, .22, 1), (.014, .24, 1), (.013, .44, 1), (0, .47, 1)], BRASS, (-.42, -.05, z), PLASTER, 12); rod(mb, (-.66, -.05, z+.42), (-.18, -.05, z+.42), .010, BRASS)
    for x in (-.66, -.18):
        for a in range(3): rod(mb, (x, -.05, z+.42), (x+.09*math.cos(a*2.09), -.05+.09*math.sin(a*2.09), z+.14), .003, BRASS, n=3)
        turn(mb, [(0, .10, .7), (.06, .11, .8), (.10, .145, 1), (.09, .145, .8), (0, .115, .8)], BRASS, (x, -.05, z), PLASTER, 14)
    turn(mb, [(0, 0, .6), (.07, 0, .7), (.10, .06, 1), (.12, .14, 1.05), (.095, .14, .8), (.06, .05, .4), (0, .04, .4)], '#8E9A9C', (.10, -.30, z), S_PAINT[1], 14); rod(mb, (.10, -.30, z+.06), (.20, -.25, z+.24), .018, '#A9B2B2', .026)
    for i, cl in enumerate(('#7A3A2E', '#4E6A5A', '#8A4A34')): book(mb, R, .50, -.12, z+.058*i, cl, (.30, .22, .055), 12*i-8)
    for x, y, cl in ((.18, .06, '#A9682A'), (.28, .10, '#B9742A')): bottle(mb, x, y, z, cl, .24, .055)
    for _ in range(12): x, y = R.uniform(-.25, .0), R.uniform(-.45, -.28); soft(mb, (x, y, z), (.05, .03, .012), '#6F8A44', 2, .2, 5, 3)
    return mb
def p_armchair(R, col='#6E8A45', cushion='#A8432F'):
    mb = MB(); c = HONEY; w, d = .72, .68
    for sx in (-1, 1):
        for y, h in ((-d/2, .64), (d/2, 1.12)): box(mb, R, (sx*w/2, y, h/2), (.09, .09, h), c, 2, bev=.018)
        box(mb, R, (sx*w/2, -.03, .66), (.13, d+.14, .06), c, 1, bev=.02); box(mb, R, (sx*w/2, 0, .28), (.06, d, .12), c, 1); soft(mb, (sx*(w/2-.02), 0, .34), (.08, d-.10, .28), col, 5)
    box(mb, R, (0, -d/2, .28), (w, .06, .14), c); box(mb, R, (0, d/2, 1.06), (w+.12, .09, .13), c, bev=.03); soft(mb, (0, -.02, .30), (w-.10, d-.04, .20), col, 5)
    for i in range(3):
        for j in range(2): soft(mb, (-.19+.19*i, d/2-.10, .48+.27*j), (.21, .15, .29), col, 3.6)
    with put(mb, .12, .13, .50, 12, -18): soft(mb, (0, 0, 0), (.32, .14, .30), cushion, 3.6)
    with put(mb, -.18, -d/2-.045, .505): drape(mb, .30, .26, CREAM, .30, 0, 2, .012)
    return mb
def p_small_fireplace(R, w=1.25, stonec='#B9A689'):
    mb = MB(); d = .5
    for sx in (-1, 1):
        with put(mb, sx*(w/2-.16)-.16, -d, 0), tint(mb, stonec): stone_field(mb, R, 0, .32, 0, .92, .10, row=(.16, .24), wd=(.32, .33))
        for a, fl in ((0, 0), (1, 1)): x = sx*(w/2-.32*a); p = [(x, -d, 0), (x, 0, 0), (x, 0, 1.0), (x, -d, 1.0)]; quad(mb, p if (sx > 0) != bool(fl) else p[::-1], S_NAT[1], .7 if not fl else .35)
    with put(mb, -w/2, -d, .78), tint(mb, stonec): stone_field(mb, R, 0, w, 0, .24, .12, row=(.24, .24), wd=(.18, .28))
    quad(mb, [(-w/2+.3, -.05, 0), (w/2-.3, -.05, 0), (w/2-.3, -.05, .85), (-w/2+.3, -.05, .85)], DARK, 1.6)
    with put(mb, -w/2, -d-.02, 0, 0, -90), tint(mb, stonec): stone_field(mb, R, 0, w, -.42, .40, .10, y=0, row=(.3, .42), wd=(.3, .45))
    box(mb, R, (0, -d/2-.05, 1.08), (w+.2, d+.18, .10), HONEY, bev=.025)
    with put(mb, 0, -.26, .10):
        for a in (-20, 15, 80):
            with put(mb, 0, 0, 0, a): log(mb, R, (-.24, 0, .05), (.24, 0, .08), .05, wob=.2)
        embers(mb, R, .5, .25, 26, .06, .85); flame(mb, R, .48, .46, 5)
    return mb
def p_pot_iron(R, s=1., soup=None):
    mb = MB(); turn(mb, [(0, .04, .5), (.12*s, .05*s, .6), (.19*s, .15*s, .9), (.18*s, .27*s, 1), (.14*s, .33*s, .9), (.17*s, .36*s, 1.1), (.14*s, .36*s, .7), (.13*s, .31*s, .4)], '#34302F', reg=PLASTER, n=36, sm=2); turn(mb, [(.135*s, .31*s, 1), (0, .312*s, 1)], soup or '#3A3230', reg=PLASTER, n=14)
    [rod(mb, (.14*s*math.cos(a), .14*s*math.sin(a), 0), (.12*s*math.cos(a), .12*s*math.sin(a), .10*s), .014*s) for a in (.5, 2.6, 4.7)]
    pr = [(-.17*s*math.cos(math.pi*i/14), 0, .34*s+.17*s*math.sin(math.pi*i/14)) for i in range(15)]; [rod(mb, a, b, .008, n=8) for a, b in zip(pr, pr[1:])]; return mb
def p_greenhouse(R, w=1.5, d=1.1, h=1.9):
    """Bow-window di vetro con piante; schiena aperta su y = 0 (sporge verso +Y, fuori dalla stanza)."""
    mb = MB(); g = '#6E8A45'; 
    for x, y in ((-w/2, .04), (w/2, .04), (-w/2, d), (w/2, d), (0, d)): box(mb, R, (x, y, h/2), (.08, .08, h), g, 2)
    for z in (.55, h): box(mb, R, (0, d, z), (w+.08, .07, .08), g); [box(mb, R, (sx*w/2, d/2, z), (.07, d, .08), g, 1) for sx in (-1, 1)]
    for sx in (-1, 0, 1): box(mb, R, (sx*w/2, d/2, h+.27), (.07, d*1.13, .07), g, 1, Matrix.Rotation(-.45, 4, 'X'))
    box(mb, R, (0, .03, h+.52), (w+.1, .09, .09), g); box(mb, R, (0, d/2, .01), (w, d, .04), '#9A8A70')
    for i in range(6): box(mb, R, (-w/2+w*(i+.5)/6, d-.01, .28), (w/6-.01, .04, .5), OAK, 2)
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.01), d*(i+.5)/4, .28), (.04, d/4-.01, .5), OAK, 2) for i in range(4)]
    with glow(mb, '#CFE3DE'):
        quad(mb, [(-w/2, d-.02, .55), (w/2, d-.02, .55), (w/2, d-.02, h), (-w/2, d-.02, h)], PLASTER, 1.)
        for sx in (-1, 1): p = [(sx*(w/2-.02), d, .55), (sx*(w/2-.02), 0, .55), (sx*(w/2-.02), 0, h), (sx*(w/2-.02), d, h)]; quad(mb, p if sx > 0 else p[::-1], PLASTER, .92)
    for z, y in ((.60, d-.22), (1.10, d-.18), (1.55, d-.15)):
        box(mb, R, (0, y, z), (w-.14, .28, .035), OAK)
        for i in range(4): plant(mb, R, -w/2+.25+(w-.5)*i/3, y, z+.02, R.uniform(.75, 1.0), R.choice((None, '#E08A4A', '#F0E2D0', '#B47AC0')))
    for x in (-.5, .45): plant(mb, R, x, .42, .03, 1.5, None, 1.3)
    return mb
# ---------- carradore
def p_joiner_bench(R):
    mb = p_table(R, 2.2, .75, .86, '#94683E', low=True, top=.11)
    for i in range(2): box(mb, R, (.72, -.33, .62-.20*i), (.55, .06, .17), '#7E5432'); soft(mb, (.72, -.375, .605-.20*i), (.04, .04, .04), BRASS, 2, 0, 7, 4)
    box(mb, R, (-.85, -.42, .72), (.34, .07, .26), '#7E5432', 2); rod(mb, (-.85, -.36, .66), (-.85, -.58, .66), .022); rod(mb, (-.97, -.56, .66), (-.73, -.56, .66), .012, OAK)
    for x, y, a in ((-.62, .05, 10), (-.15, -.12, 80), (.70, .10, -15)):
        with put(mb, x, y, .86, a): box(mb, R, (0, 0, .04), (.28, .08, .07), PINE, bev=.015); box(mb, R, (-.03, 0, .11), (.03, .055, .12), STEEL, 2, Matrix.Rotation(.5, 4, 'Y')); soft(mb, (.10, 0, .07), (.05, .05, .06), OAK)
    with put(mb, .28, -.05, .90, 60): rod(mb, (0, -.18, 0), (0, .12, 0), .016, OAK); box(mb, R, (0, .14, 0), (.17, .10, .10), PINE)
    shavings(mb, R, 0, 0, .86, 1.7, .55, 46); shavings(mb, R, 0, 0, .23, 1.6, .4, 30); return mb
def p_lumber_rack(R, w=1.5):
    mb = MB()
    for sx in (-1, 0, 1): box(mb, R, (sx*w/2, -.06, 1.15), (.10, .12, 2.3), HONEY, 2)
    for z in (.5, 1.2, 1.9): box(mb, R, (0, -.05, z), (w+.2, .08, .09), HONEY)
    for i in range(10): h = R.uniform(1.5, 2.55); x = -w/2+.10+(w-.2)*i/9; box(mb, R, (x, -.34+R.uniform(-.03, .03), h/2), (R.uniform(.12, .19), .05, h), R.choice((PINE, '#A87A4A', '#C99A62')), 2, Matrix.Rotation(-.10, 4, 'X') @ Matrix.Rotation(R.uniform(-.03, .03), 4, 'Y'))
    return mb
def wheel(mb, R, r=.6, t=.09):
    """Ruota nel piano XZ: gavelli curvi con i giunti, razze affusolate, mozzo tornito cerchiato di ferro."""
    if getattr(mb, 't', None) is None:
        with tint(mb, '#A0703F'): return wheel(mb, R, r, t)
    b = .052 if r > .3 else .036; k = 10 if r > .38 else 8; n = 40
    with put(mb, 0, 0, 0, 0, 90): turn(mb, [(r-b, -t*.42, .78), (r-b*.8, -t/2, .92), (r+b*.8, -t/2, 1), (r+b, -t*.42, .95), (r+b, t*.42, .95), (r+b*.8, t/2, 1), (r-b*.8, t/2, .92), (r-b, t*.42, .78), (r-b, -t*.42, .78)], None, n=n, wob=.006)
    for i in range(k//2+1):                                                                                # giunti dei gavelli
        a = 6.283*(i+.5)/(k//2+1)
        with put(mb, r*math.cos(a), 0, r*math.sin(a), 0, 0, 90-math.degrees(a)): box(mb, R, (0, 0, 0), (.007, t+.006, 2*b+.004), '#4A3222', 0, bev=0)
    for i in range(k):
        a = 6.283*i/k; c, s_ = math.cos(a), math.sin(a); m = r*.55
        with put(mb, 0, 0, 0): tube(mb, [(.05*c, 0, .05*s_), (m*c, 0, m*s_), ((r-b*.6)*c, 0, (r-b*.6)*s_)], t*.30, t*.20, getattr(mb, 'hexa', None) or '#A0703F', 8, WOODS[0], 2, caps=False)
    with put(mb, 0, t*.95, 0, 0, 90):
        turn(mb, [(0, -t*.1, .7), (r*.11, -t*.1, .8), (r*.17, t*.35, 1), (r*.20, t*.95, 1), (r*.17, t*1.55, 1), (r*.12, t*2.0, .95), (0, t*2.02, .8)], None, n=18, sm=1)
        for z in (t*.42, t*1.48): turn(mb, [(r*.178, z-.010, .8), (r*.192, z-.008, 1), (r*.192, z+.008, 1), (r*.178, z+.010, .8)], IRONC, reg=PLASTER, n=18)
        turn(mb, [(0, t*2.0, .7), (r*.05, t*2.0, .8), (r*.045, t*2.35, 1), (0, t*2.4, 1)], IRONC, reg=PLASTER, n=12)
def p_wheel(R, r=.42, col=None):
    """Ruota appesa: centro in z = 0, piano XZ."""
    mb = MB(); rod(mb, (0, 0, r*.92), (0, -.14, r*.94), .022, OAK)
    with put(mb, 0, -.09, 0):
        if col:
            with tint(mb, col): wheel(mb, R, r, .08)
        else: wheel(mb, R, r, .08)
        with put(mb, 0, 0, 0, 0, 90): turn(mb, [(r+.05, -.045, .8), (r+.062, 0, 1), (r+.05, .045, .8)], IRONC, reg=PLASTER, n=26)
    return mb
def p_trestle(R, h=.55, w=.7):
    mb = MB(); box(mb, R, (0, 0, h-.05), (w, .12, .10), PINE)
    for sx in (-1, 1): [rod(mb, (sx*(w/2-.03), sy*.22, 0), (sx*(w/2-.1), sy*.03, h-.06), .03, PINE, reg=W_PAINT[1]) for sy in (-1, 1)]
    return mb
def p_cart(R):
    """Carro a due ruote in costruzione, una ruota mancante, su cavalletti; stanghe verso +X."""
    mb = MB(); c = '#A5713F'; red = '#A8432F'; z = .72
    for i in range(5): box(mb, R, (0, -.44+.22*i, z), (1.7, .21, .05), c)
    for sy in (-1, 1):
        for k in range(3): box(mb, R, (0, sy*.56, z+.13+.17*k), (1.74, .045, .16), red if k == 1 and sy < 0 else c)
        for x in (-.82, 0, .82): box(mb, R, (x, sy*.60, z+.27), (.07, .05, .66), c, 2)
        box(mb, R, (.75, sy*.42, z-.09), (3.0, .09, .10), c)
    for sx in (-1, 1): [box(mb, R, (sx*.87, 0, z+.13+.17*k), (.045, 1.10, .16), c, 1) for k in range(3 if sx < 0 else 2)]
    rod(mb, (0, -.80, .50), (0, .80, .50), .045, IRONC); [box(mb, R, (0, sy*.42, .60), (.24, .10, .16), c) for sy in (-1, 1)]
    with put(mb, 0, -.72, .50), tint(mb, red): wheel(mb, R, .46, .09)
    with put(mb, 0, -.72, .50, 0, 90): turn(mb, [(.51, -.05, .8), (.522, 0, 1), (.51, .05, .8)], IRONC, reg=PLASTER, n=26)
    merge(mb, p_trestle(R, .60, .9), -.45, .35, 0, 90); merge(mb, p_trestle(R, .60, 1.1), 1.35, 0, 0, 90); shavings(mb, R, 0, 0, z+.03, 1.4, .8, 30)
    box(mb, R, (.95, -.62, .42), (.95, .16, .04), PINE, rot=Matrix.Rotation(.95, 4, 'Y')); return mb
def p_wheel_stand(R):
    mb = p_table(R, .75, .6, .62, '#7E5638', 'log')
    with put(mb, 0, .12, 1.06), tint(mb, '#A8432F'): wheel(mb, R, .44, .08)
    for sx in (-1, 1): box(mb, R, (sx*.10, .20, .84), (.06, .06, .5), HONEY, 2)
    with put(mb, .1, -.18, .64, 70): hammer(mb, R, .28)
    for i in range(3): rod(mb, (-.3, -.2+.05*i, .635), (.0, -.22+.05*i, .635), .014, PINE)
    return mb
def p_shaving_horse(R):
    mb = MB(); box(mb, R, (0, 0, .46), (1.3, .24, .07), PINE, bev=.02); legs(mb, R, 1.0, .12, .44, .055, PINE, 'log', .08); box(mb, R, (.30, 0, .62), (.55, .18, .05), OAK, rot=Matrix.Rotation(-.25, 4, 'Y')); [box(mb, R, (.32, sy*.14, .55), (.06, .035, .75), OAK, 2) for sy in (-1, 1)]; box(mb, R, (.32, 0, .90), (.10, .34, .10), OAK, 1); shavings(mb, R, .3, 0, 0, .9, .7, 24); return mb
def p_pit_saw(R):
    """Segone da due persone appoggiato al muro (y = 0)."""
    mb = MB()
    with put(mb, 0, -.10, 0, 0, -5, 8):
        n = 22; p0 = [(-.075, 0, .1+1.55*i/n) for i in range(n+1)]; p1 = [(.075+(.028 if i % 2 else 0), 0, .1+1.55*i/n) for i in range(n+1)]; vs = p0+p1; m = n+1
        with tint(mb, '#8E8A86'): mb.add(vs, [(i, m+i, m+i+1, i+1) for i in range(n)]+[(i+1, m+i+1, m+i, i) for i in range(n)], [uv(PLASTER, .3+.1*(i//m), .02*(i % m)) for i in range(2*m)], [.85]*m+[1.]*m, smooth=False)
        for z in (.08, 1.68): rod(mb, (-.24, 0, z), (.24, 0, z), .025, OAK, reg=W_PAINT[1])
    return mb
def p_spoke_barrel(R):
    mb = MB(); barrel(mb, R, .27, .60, None, '#9A6E46')
    for _ in range(12): a = R.uniform(0, 6.28); rod(mb, (.10*math.cos(a), .10*math.sin(a), .4), (.24*math.cos(a), .24*math.sin(a), R.uniform(.85, 1.05)), .018, R.choice((PINE, '#A87A4A')), reg=W_PAINT[1])
    return mb
def p_paint_bucket(R): mb = p_bucket(R, .18, .28, '#B8362A'); rod(mb, (.02, 0, .24), (.16, .05, .46), .012, OAK); drops(mb, 0, 0, .004, .7, .6, '#B8362A', 4, R); return mb
# ---------- locanda
def p_inn_fireplace(R, h=3.0, laid=True):
    """Grande camino di pietra con mensola, pentola su braccio girevole e boccali."""
    mb = MB(); w, d, s = 2.2, .75, '#B0A084'
    for sx in (-1, 1):
        with put(mb, sx*(w/2-.21)-.21, -d, 0), tint(mb, s): stone_field(mb, R, 0, .42, 0, 1.30, .14, row=(.22, .34), wd=(.42, .43))
        with put(mb, sx*w/2, -d if sx > 0 else 0, 0, 90*sx), tint(mb, s): stone_wall(mb, R, d, 1.30, 0, d=.08, row=(.24, .36), wd=(.3, .5))
        x = sx*(w/2-.42); p = [(x, -d, 0), (x, 0, 0), (x, 0, 1.35), (x, -d, 1.35)]; 
        with tint(mb, '#5A4A42'): quad(mb, p if sx < 0 else p[::-1], S_NAT[2], .55)
    
    k0_ = len(mb.v)
    with tint(mb, '#2E2624'): quad(mb, [(-w/2+.36, -.085, 0), (w/2-.36, -.085, 0), (w/2-.36, -.085, 1.42), (-w/2+.36, -.085, 1.42)], S_NAT[3], .5)
    with put(mb, 0, -.09, 0), tint(mb, '#7E5A46'): stone_field(mb, R, -w/2+.4, w/2-.4, 0, 1.42, .06, row=(.12, .19), wd=(.18, .34))   # fondo di pietre annerite
    for sx in (-1, 1):
        with put(mb, sx*(w/2-.41), -.08 if sx > 0 else -d+.04, 0, -90*sx), tint(mb, '#6E5042'): stone_field(mb, R, 0 if sx < 0 else -(d-.12)+d-.12, d-.12, 0, 1.40, .045, row=(.13, .20), wd=(.18, .32))
    for q in range(k0_, len(mb.v)): z_ = min(1, max(0, (mb.v[q].z-.15)/1.2)); mb.c[q] = tuple(c*lerp(.95, .28, z_**.7) for c in mb.c[q])         # fuliggine che sale
    box(mb, R, (0, -d/2-.12, 1.40), (w+.34, d+.22, .20), WALNUT, bev=.03)
    with tint(mb, '#D9C8A8'):                                                                       # gola del camino intonacata che si stringe
        a0, a1, b0, b1 = w/2-.12, .52, d-.05, .42; z0, z1 = 1.5, h
        for p in ([(-a0, -b0, z0), (a0, -b0, z0), (a1, -b1, z1), (-a1, -b1, z1)], [(a0, -b0, z0), (a0, 0, z0), (a1, 0, z1), (a1, -b1, z1)], [(-a0, 0, z0), (-a0, -b0, z0), (-a1, -b1, z1), (-a1, 0, z1)]):
            P = [Vector(q) for q in p]; sheet(mb, lambda u, v, P=P: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v)+Vector((0, -.02*n3((u*3, v*4, 1), 1.5), 0)), 6, 6, PLASTER, lambda u, v: lerp(.85, 1, v))
    for x, z in ((-.7, 1.6), (.62, 1.75), (-.42, 2.3), (.30, 2.55), (-.1, 1.62)):
        q = (z-1.5)/(h-1.5)
        with put(mb, x*(1-.5*q), -lerp(d-.05, .42, q), z, 0, -12), tint(mb, s): stone(mb, R, -.14, 0, .28, .17, .05); stone(mb, R, .10, .14, .22, .15, .05)
    with put(mb, -w/2-.05, -d-.02, 0, 0, -90), tint(mb, s): stone_field(mb, R, 0, w+.1, -.02, .40, .13, row=(.2, .22), wd=(.28, .5))
    with put(mb, -w/2+.4, -.02, 0, 0, -90), tint(mb, '#8A7A68'): stone_field(mb, R, 0, w-.8, 0, d, .05, row=(.3, .4), wd=(.4, .5))
    with put(mb, 0, -.34, .175):
        for a in (-25, 10, 60, 100):
            with put(mb, 0, 0, .02, a), tint(mb, '#3A2A24'): log(mb, R, (-.36, 0, .06), (.36, 0, .10), .065, wob=.2)
        embers(mb, R, .95, .4, 60, .075, .85); 
        with put(mb, 0, -.10, .02): flame(mb, R, .60, .78, 7)
    rod(mb, (.62, -d-.06, .1), (.62, -d-.06, 1.22), .024); rod(mb, (.62, -d-.06, 1.16), (-.02, -.40, 1.16), .020); rod(mb, (.62, -d-.06, .85), (.30, -.60, 1.15), .014); rod(mb, (0, -.40, 1.16), (0, -.40, 1.00), .010); merge(mb, p_pot_iron(R, 1.0), 0, -.40, .60)
    if laid:
     for i in range(5): cup(mb, -.55+.22*i, -d+.02, 1.50, '#9A9C9C', 1.35)
     candle(mb, R, .72, -d+.02, 1.50, .16); 
    return mb
def p_bar(R, w=2.1, d=1.9, r=.55):
    """Bancone a L con angolo tondo: lato lungo sul fronte (-Y), lato corto a sinistra (-X). Il vano dietro e' libero."""
    mb = MB(); h = 1.05; c = '#74452C'; pts = [(-w/2, d/2)]; k = 6
    pts += [(-w/2+r-r*math.cos(math.pi/2*i/k), -d/2+r-r*math.sin(math.pi/2*i/k)) for i in range(k+1)]+[(w/2, -d/2)]; P = []
    for a, b in zip(pts, pts[1:]): n = max(1, round(math.dist(a, b)/.36)); P += [(lerp(a[0], b[0], i/n), lerp(a[1], b[1], i/n)) for i in range(n)]
    P.append(pts[-1])
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); an = math.atan2(b[1]-a[1], b[0]-a[0]); m = ((a[0]+b[0])/2, (a[1]+b[1])/2); nx, ny = math.sin(an), -math.cos(an); rt = Matrix.Rotation(an, 4, 'Z')
        box(mb, R, (m[0], m[1], h/2), (L+.01, .06, h-.04), c, 2, rt); box(mb, R, (m[0]+nx*.035, m[1]+ny*.035, h*.50), (L*.66, .04, h*.52), '#8A5638', 2, rt); box(mb, R, (m[0]+nx*.03, m[1]+ny*.03, .07), (L+.03, .09, .14), c, 0, rt); box(mb, R, (m[0]+nx*.03, m[1]+ny*.03, h-.10), (L+.03, .08, .07), c, 0, rt)
        box(mb, R, (m[0]-nx*.12, m[1]-ny*.12, h), (L+(.05 if L < .3 else .012), .50, .07), '#9A5A34', 0, rt, .02)
    z = h+.035
    for x, y in ((-w/2+.12, .45), (-w/2+.05, .22), (-w/2+.16, .05), (.05, -d/2+.12), (.20, -d/2+.06), (.33, -d/2+.15)): cup(mb, x, y, z, '#9A9C9C', 1.25)
    jar(mb, -w/2+.12, .75, z, '#A9764A', .26, .10, .5); candle(mb, R, .78, -d/2+.12, z, .13); return mb
def p_cask(R, r=.36, L=.75):
    """Botte coricata con rubinetto su culla."""
    mb = MB()
    for y in (-.22, .22): box(mb, R, (0, y, .07), (.70, .10, .14), WALNUT); [box(mb, R, (sx*.27, y, .18), (.14, .10, .14), WALNUT, rot=Matrix.Rotation(-sx*.6, 4, 'Y')) for sx in (-1, 1)]
    with put(mb, 0, 0, .14+r, 0, 90):
        turn(mb, [(0, -L/2+.03, .7), (r*.80, -L/2+.03, .75), (r*.84, -L/2, 1), (r*.88, -L/2, .9), (r, 0, 1), (r*.88, L/2, .9), (r*.84, L/2, 1), (r*.80, L/2-.03, .7), (0, L/2-.03, .9)], '#9A663C', reg=W_PAINT[1], n=22, rep=4)
        for q in (-.42, -.22, .22, .42): rr = r*(1-.12*(2*q)**2)+.008; turn(mb, [(rr, L*q-.025, .8), (rr+.004, L*q+.025, 1)], IRONC, reg=PLASTER, n=22)
    rod(mb, (0, -L/2, .30), (0, -L/2-.16, .30), .022, BRASS); rod(mb, (0, -L/2-.13, .30), (0, -L/2-.13, .22), .015, BRASS); rod(mb, (-.05, -L/2-.10, .36), (.05, -L/2-.10, .36), .011, BRASS); rod(mb, (0, -L/2-.10, .30), (0, -L/2-.10, .36), .009, BRASS); return mb
def fill_tavern(mb, R, w, k):
    for i in range(8):
        x = -w/2+w*(i+.5)/8
        if i in (0, 5): jar(mb, x, 0, 0, '#A9764A' if i else '#8A5636', .26, .085, .45)
        elif i in (1, 2): [bowl(mb, x, 0, .045*j, .085, '#C98A56') for j in range(3)]
        elif i == 7: jar(mb, x, 0, 0, '#3E57A6', .22, .08, .4)
        else: bottle(mb, x, 0, 0, ('#4E7A4A', '#3E6A5A', '#6E8A4A')[i % 3], .28, .05)
def p_long_table(R, laid=True):
    mb = MB(); w, d, h = 2.4, .85, .78; c = '#9A6238'
    for i in range(3): box(mb, R, (0, (i-1)*d/3, h-.035), (w, d/3-.006, .07), c, bev=.018)
    for sx in (-1, 1): x = sx*.85; box(mb, R, (x, 0, h/2-.02), (.10, .26, h-.10), c, 2, bev=.03); box(mb, R, (x, 0, .05), (.13, .74, .10), c, 1, bev=.03); box(mb, R, (x, 0, h-.11), (.11, .70, .08), c, 1, bev=.02)
    box(mb, R, (0, 0, .34), (1.9, .06, .13), c)
    for sy in (-1, 1): merge(mb, p_bench(R, 2.0, .30, .45, c), 0, sy*.68)
    if not laid: return mb
    box(mb, R, (-.55, .05, h+.012), (.40, .26, .025), PINE); loaf(mb, R, -.55, .05, h+.025, .25, 20, True); [cheese(mb, x, y, h, s_) for x, y, s_ in ((-.10, -.15, .15), (-.05, .12, .13), (.10, -.02, .12))]; candle(mb, R, .22, .10, h, .14); bowl(mb, .55, .05, h, .13, '#4A6A9A', '#C98A4A'); cup(mb, .90, .15, h, '#9A9C9C', 1.3); cup(mb, -.95, -.2, h, '#9A9C9C', 1.3)
    with put(mb, -.62, -d/2-.012, h+.002): towel(mb, .34, .26, '#7A4668', over=.18)
    return mb
def dinner(mb, R, h, r, fruit=True):
    candle(mb, R, 0, .08, h, .17); box(mb, R, (-.12*1, -r*.45, h+.012), (.34, .22, .025), PINE); loaf(mb, R, -.12, -r*.45, h+.025, .22, 15)
    for a in (.4, 2.5, 4.9): cup(mb, r*.68*math.cos(a), r*.68*math.sin(a), h, '#9A9C9C', 1.25)
    if fruit: bowl(mb, .26, .20, h, .13, OAK); [soft(mb, (.26+R.uniform(-.05, .05), .20+R.uniform(-.05, .05), h+.05+.02*i), (.075, .075, .07), '#B8362A', 2.1) for i in range(5)]
def p_corner_bench(R, a=1.9, b=1.7, cushion='#8A4258'):
    """Panca ad angolo imbottita: angolo dei muri nell'origine, lati lungo +X (muro y = 0) e lungo -Y (muro x = 0)."""
    mb = MB(); d, h = .50, .40; c = WALNUT
    box(mb, R, (a/2, -d/2, h/2), (a, d, h), c); box(mb, R, (d/2, -b/2, h/2), (d, b, h), c, 1); box(mb, R, (a/2, -.03, .72), (a, .05, .62), c); box(mb, R, (.03, -b/2, .72), (.05, b, .62), c, 1)
    n = 3
    for i in range(n): soft(mb, (d+(a-d)*(i+.5)/n, -d/2, h-.01), ((a-d)/n-.01, d, .13), cushion, 6); soft(mb, (d+(a-d)*(i+.5)/n, -.10, h+.12), ((a-d)/n-.01, .13, .44), cushion, 5)
    for i in range(n-1): soft(mb, (d/2, -d-(b-d)*(i+.5)/(n-1), h-.01), (d, (b-d)/(n-1)-.01, .13), cushion, 6); soft(mb, (.10, -d-(b-d)*(i+.5)/(n-1), h+.12), (.13, (b-d)/(n-1)-.01, .44), cushion, 5)
    soft(mb, (d/2, -d/2, h-.01), (d, d, .13), cushion, 6)
    for x, y, rz, cl in ((.34, -.22, 40, '#B9587A'), (a-.25, -.20, 0, '#6A3E5E'), (.22, -b+.25, 90, '#C9A050')):
        with put(mb, x, y, h+.12, rz, -14): soft(mb, (0, 0, 0), (.36, .15, .34), cl, 3.4)
    return mb
def p_chandelier(R, r=.55, drop=.9):
    """Lampadario da ruota di carro con otto candele; origine al gancio sul soffitto."""
    mb = MB(); z = -drop
    with put(mb, 0, 0, z, 0, 90): wheel(mb, R, r, .07)
    turn(mb, [(r+.05, z-.045, .8), (r+.06, z, 1), (r+.05, z+.045, .8)], IRONC, reg=PLASTER, n=26); [rod(mb, (r*.8*math.cos(a), r*.8*math.sin(a), z), (0, 0, z+.62), .009) for a in (0, 2.09, 4.19)]; rod(mb, (0, 0, z+.62), (0, 0, 0), .014)
    for i in range(8): a = math.pi*i/4; candle(mb, R, r*math.cos(a), r*math.sin(a), z+.05, .15)
    return mb
def p_stairs(R, run=2.6, rise=2.9, w=.95, col='#7A4E30'):
    """Scala chiusa lungo il muro (schiena y = 0): parte da x = +run/2 e sale verso -X; ringhiera tornita sul lato -Y."""
    mb = MB(); n = 13
    for i in range(n):
        x0 = run/2-run*i/n; z = rise*(i+1)/n; box(mb, R, (x0-run/n/2-.01, -w/2, z-.025), (run/n+.05, w, .05), col, 1); box(mb, R, (x0-.01, -w/2, z-rise/n/2-.02), (.03, w-.02, rise/n-.03), '#9A6A42', 1)
        box(mb, R, (x0-run/n/2, -w+.02, (z-.05)/2), (run/n-.004, .05, z-.05), col, 2)
        if i % 1 == 0 and i < n-1: turn(mb, [(.022, 0, .7), (.030, .08, 1), (.016, .16, .8), (.030, .38, 1), (.016, .60, .8), (.024, .74, 1)], '#9A6238', (x0-run/n/2, -w+.04, z), n=8)
    f = lambda x: Vector((x, -w+.04, .77+rise*(.5/n+.5-x/run))); rod(mb, f(run/2), f(-run/2+.05), .042, '#9A6238', reg=W_PAINT[1])      # il corrimano poggia in testa ai balaustri
    for x, z in ((run/2+.02, 0), (-run/2+.05, rise)): turn(mb, [(.08, 0, .7), (.085, .25, 1), (.05, .30, .8), (.075, .55, 1), (.05, .85, .8), (.08, .92, 1), (.08, 1.08, 1), (.04, 1.10, .7), (.085, 1.18, 1), (.06, 1.26, 1), (0, 1.29, 1)], '#8A5636', (x, -w+.04, z), n=12)
    return mb
# ---------- camera della locanda
def quilt(mb, w, L, h, cols, k=(6, 7), y0=0., drop=.34):
    """Trapunta a riquadri che cade ai lati del letto; testata verso +Y, y0 = bordo alto della coperta."""
    W = w+2*drop; D = L+drop
    def f(u, v):
        x = (u-.5)*W; y = y0-v*D; z = h; e = abs(x)-w/2; q = v*D-L
        if e > 0: x = math.copysign(w/2+.05+.03*math.sin(y*9), x); z = h-e
        if q > 0: y = y0-L-.05-.03*math.sin(x*8); z = min(z, h-q)
        return Vector((x, y, z+.045*math.exp(-max(0, max(e, q))*6)*(1+.35*math.sin(u*k[0]*6.283)*math.sin(v*k[1]*6.283))))
    for i in range(k[0]):
        for j in range(k[1]):
            c = cols[(i*2+j*3+(i*j) % 3) % len(cols)]
            with tint(mb, c): sheet(mb, lambda u, v: f((i+u)/k[0], (j+1-v)/k[1]), 4, 4, PLASTER, lambda u, v: .72 if u in (0, 1) or v in (0, 1) else 1., lambda u, v: (.2+.2*u, .2+.3*v))
def p_canopy_bed(R):
    """Letto a baldacchino a muro: testata su y = 0, tende verde acqua e crema."""
    mb = MB(); w, L = 1.6, 2.1; c = '#7A4A2E'
    for sx in (-1, 1):
        turn(mb, [(.05, 0, .7), (.06, .3, 1), (.045, .4, .8), (.07, .75, 1), (.05, .88, .8), (.075, .96, 1), (0, 1.03, 1)], c, (sx*w/2, -L, 0), n=12); box(mb, R, (sx*w/2, -L/2, .36), (.07, L, .20), c, 1); box(mb, R, (sx*w/2, -.05, 1.15), (.09, .09, 2.3), c, 2)
    for i in range(7): x = -w/2+w*(i+.5)/7; hh = 1.02+.26*math.cos(x/w*math.pi); box(mb, R, (x, -.07, hh/2), (w/7-.004, .06, hh), c, 2); box(mb, R, (x, -.10, hh-.06), (w/7+.01, .08, .08), '#94603C', rot=Matrix.Rotation(.26*math.pi/w*math.sin(x/w*math.pi)*.95, 4, 'Y')); hf = .60+.14*math.cos(x/w*math.pi); box(mb, R, (x, -L, hf/2+.12), (w/7-.004, .06, hf-.12), c, 2); box(mb, R, (x, -L, hf-.02), (w/7+.01, .09, .07), '#94603C')
    vine(mb, R, 0, -L-.045, .25, .28, '#B07A4A', .22); vine(mb, R, 0, -.115, .85, .28, '#B07A4A', .25)
    soft(mb, (0, -L/2-.02, .34), (w-.06, L-.10, .30), CREAM, 9, .01)
    for x, cl in ((-.38, CREAM), (.38, '#EBDCC0')):
        with put(mb, x, -.30, .62, 0, -28): soft(mb, (0, 0, 0), (.62, .20, .42), cl, 3.4)
    for x, cl in ((-.34, TEAL), (.30, '#B9787A'), (.02, '#C9B48A')):
        with put(mb, x, -.52 if x != .02 else -.66, .62, 0, -30): soft(mb, (0, 0, 0), (.42, .16, .34), cl, 3.4)
    quilt(mb, w-.06, L-.82, .62, (TEAL, CREAM, '#A8656B', '#3F7A7C', '#D9C7A4', '#C98A8A', '#5E9A98'), (7, 6), -.76, .32)
    box(mb, R, (0, -.35, 2.32), (w+.14, .75, .07), c); [box(mb, R, (0, y, 2.38), (w+.22, .08, .10), '#94603C') for y in (-.72, -.02)]
    for sx in (-1, 1): curtain(mb, sx*(w/2-.13), 2.28, .34, 1.62, TEAL if sx > 0 else CREAM, sx, -.62); curtain(mb, sx*(w/2-.10), 2.28, .28, 1.62, CREAM if sx > 0 else TEAL, sx, -.40)
    return mb
def p_single_bed(R):
    mb = MB(); w, L = .95, 2.0; c = '#8A5A36'
    for y, h in ((-.03, 1.0), (-L, .68)):
        for sx in (-1, 1): turn(mb, [(.04, 0, .7), (.05, h*.8, 1), (.035, h*.85, .8), (.055, h*.93, 1), (0, h, 1)], c, (sx*w/2, y, 0), n=10)
        for i in range(5): x = -w/2+w*(i+.5)/5; hh = h*(.78+.14*math.cos(x/w*math.pi)); box(mb, R, (x, y, .18+hh/2-.08), (w/5-.004, .045, hh-.12), c, 2)
    for sx in (-1, 1): box(mb, R, (sx*w/2, -L/2, .32), (.05, L, .16), c, 1)
    soft(mb, (0, -L/2, .30), (w-.05, L-.08, .24), CREAM, 9, .01); soft(mb, (0, -.28, .50), (.62, .38, .16), '#F0E6D0', 3.4)
    cs = (TEAL, CREAM, '#A8656B', '#7FA8A0', CREAM, '#C98A5A'); W, D = w+.40, L-.62; n = 18
    for i in range(n):
        a, b = i/n, (i+1)/n
        def f(u, v):
            x = (u-.5)*W; e = abs(x)-w/2+.02; y = -.55-D*(lerp(a, b, 1-v)); z = .555
            if e > 0: x = math.copysign(w/2+.035+.015*math.sin(y*11), x); z -= e
            return Vector((x, y, z+.012*math.sin(u*9)))
        with tint(mb, cs[i % 6]): sheet(mb, f, 16, 1, PLASTER, 1., lambda u, v: (.1+.5*u, .3+.05*v))
    return mb
def p_desk(R):
    mb = MB(); c = '#94603A'; w, d, h = 1.25, .60, .77; box(mb, R, (0, 0, h-.025), (w, d, .05), c, bev=.018); legs(mb, R, w-.16, d-.14, h-.05, .07, c, 'turned'); box(mb, R, (0, 0, h-.12), (w-.16, d-.14, .13), c); box(mb, R, (-.25, -d/2+.05, h-.12), (.42, .03, .10), '#A8744A'); soft(mb, (-.25, -d/2+.02, h-.135), (.035, .035, .035), BRASS, 2, 0, 7, 4)
    book(mb, R, .10, -.02, h, '#5E3E34', (.34, .25, .06), -6); candle(mb, R, -.42, .08, h, .13); jar(mb, .45, .12, h, '#4A4A58', .09, .05, .5); rod(mb, (.45, .12, h+.06), (.54, .16, h+.30), .006, CREAM, .016); return mb
def p_iron_stove(R, pipe=2.4):
    mb = MB(); [rod(mb, (.24*math.cos(a), .24*math.sin(a), 0), (.20*math.cos(a), .20*math.sin(a), .20), .028) for a in (.8, 2.35, 3.93, 5.5)]
    turn(mb, [(0, .16, .5), (.30, .16, .7), (.32, .20, 1), (.28, .24, .8), (.28, .80, 1), (.33, .84, 1), (.33, .88, 1), (.12, .94, 1), (0, .95, 1)], '#5A5654', reg=PLASTER, n=20); turn(mb, [(.085, .90, .7), (.085, pipe, 1)], '#5A5654', reg=PLASTER, n=12); turn(mb, [(.095, 1.5, .8), (.10, 1.53, 1), (.095, 1.56, .8)], '#6A6664', reg=PLASTER, n=12)
    with put(mb, 0, -.285, .34):
        box(mb, R, (0, .0, .14), (.30, .04, .30), '#6A6664', 2)
        with glow(mb, '#F08A2A'): quad(mb, [(-.10, -.025, .05), (.10, -.025, .05), (.10, -.025, .23), (-.10, -.025, .23)], PLASTER, 1.)
        [rod(mb, (x, -.03, .04), (x, -.03, .24), .007) for x in (-.05, 0, .05)]; rod(mb, (.13, -.03, .10), (.13, -.09, .10), .010, BRASS)
    return mb
def p_screen(R, col='#3F7A7C'):
    """Paravento a quattro ante dipinte."""
    mb = MB(); x, y = -1.0, 0
    for i in range(4):
        a = (24, -24)[i % 2]
        with put(mb, x, y, 0, a):
            [box(mb, R, (q, 0, .82), (.05, .045, 1.62), HONEY, 2) for q in (.025, .505)]; [box(mb, R, (.265, 0, z), (.44, .04, .06), HONEY) for z in (.12, 1.58)]; box(mb, R, (.265, 0, .85), (.44, .018, 1.42), col, 2)
            vine(mb, R, .265, -.014, .30, 1.0, BRASS, .13)
            with put(mb, .53, 0, 0, 180): vine(mb, R, .265, -.014, .30, 1.0, BRASS, .13)
        x += .53*math.cos(math.radians(a)); y += .53*math.sin(math.radians(a))
    return mb
def p_washstand(R):
    mb = MB(); c = '#8A5A36'; w, d, h = .85, .5, .80; box(mb, R, (0, 0, h/2-.02), (w-.06, d-.05, h-.10), c, 2); box(mb, R, (0, 0, h-.03), (w, d, .06), c, bev=.02); [box(mb, R, (sx*.19, -d/2+.01, .38), (.34, .03, .50), '#A0703F', 2) for sx in (-1, 1)]; [soft(mb, (sx*.05, -d/2-.02, .38), (.03, .03, .03), BRASS, 2, 0, 6, 4) for sx in (-1, 1)]
    turn(mb, [(0, 0, .6), (.10, 0, .7), (.19, .07, .95), (.22, .11, 1.1), (.20, .11, .9), (.12, .04, .75), (0, .03, .75)], '#F0E6D4', (-.14, -.02, h), PLASTER, 20); turn(mb, [(.175, .075, 1), (0, .076, 1)], '#A9C9CE', (-.14, -.02, h), PLASTER, 16); jar(mb, .27, .06, h, TEAL, .30, .10, .45)
    with put(mb, .30, -d/2-.012, h+.002): towel(mb, .22, .34, '#EFE4CC', over=.12)
    return mb
def fill_linen(mb, R, w, k):
    for i in range(4):
        for j in range(4-(i % 2)): soft(mb, (-w/2+w*(i+.6)/4.3, 0, .055*j), (w/4-.04, .22, .062), (CREAM, TEAL, '#EFE4CC', '#C98A8A')[(i+j) % 4], 6, .02)
def p_nightstand(R):
    mb = MB(); c = '#8A5A36'; box(mb, R, (0, 0, .30), (.42, .40, .50), c, 2); box(mb, R, (0, 0, .57), (.48, .46, .05), c, bev=.015); box(mb, R, (0, -.205, .44), (.34, .025, .16), '#A0703F'); soft(mb, (0, -.23, .42), (.03, .03, .03), BRASS, 2, 0, 6, 4); lamp(mb, R, 0, 0, .595+.42*1.0, 1.0); return mb
