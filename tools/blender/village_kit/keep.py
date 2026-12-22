# ---------- mastio in rovina: il segnale del borgo, visibile da lontano e visitabile alla base
def pointed(c, r, z0, zs, k):
    """Vano a sesto acuto centrato in c: mezza luce r, soglia z0, imposta zs. Restituisce la mezza larghezza libera alla quota b."""
    off = r*(k-1); Ro = r*k+.34
    def w(b): return 0 if b < z0+.05 else r+.10 if b < zs+.15 else (math.sqrt(max(0, Ro*Ro-(b-zs)**2))-off if b-zs < Ro else 0)
    return c, w
def carve(S, holes, b):
    for c, w in holes:
        h = w(b)
        if h > .12: S = [q for a, d in S for q in ((a, min(d, c-h)), (max(a, c+h), d)) if q[1]-q[0] > .15]
    return S
def ashlar(mb, R, x0, z0, w, h, d=.12, y=0, gap=.012, warp=None):
    """Concio squadrato e smussato: stessa firma di stone, meno della meta' dei triangoli. Da lontano e' una lastra piatta."""
    a, b = w/2-gap, h/2-gap; cx, cz = x0+w/2, z0+h/2; r = R.choice(STONES); e = R.uniform(.80, 1.02); wr = R.uniform(-.05, .05); col = lambda q: (e*(1+wr)*q, e*q, e*(1-wr)*q); dd = d*(R.uniform(.70, 1.15) if d < .4 else R.uniform(.96, 1.04)); q_ = min(1, .13/dd); tx, tz = R.uniform(-.14, .14)*q_, R.uniform(-.14, .08)*q_; fu = R.random() < .5
    j = [(R.uniform(.955, 1.), R.uniform(.94, 1.)) for _ in range(4)]; C4 = [(sx*a*p, sz*b*q) for (sx, sz), (p, q) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), j)]
    zw = (mb.M @ Vector((cx, 0, cz))).z; lv = min(2, C.lod+(zw > (7 if C.lod == 0 else 11)))       # in alto basta un dettaglio in meno
    if lv == 2: ring = [(C4, .8, .92)]
    else:
        k = min(a, b)*R.uniform(.16, .34); O = [q for i, (X, Z) in enumerate(C4) for q in ([(X, Z-math.copysign(k, Z)), (X-math.copysign(k, X), Z)] if i % 2 == 0 else [(X-math.copysign(k, X), Z), (X, Z-math.copysign(k, Z))])] if lv == 0 else C4
        m = min(.055, a*.3, b*.3); inn = [(X-math.copysign(min(m, abs(X)), X), Z-math.copysign(min(m, abs(Z)), Z)) for X, Z in O]; ring = [(O, .0, .22), (inn, 1., 1.)]
    vs, cs, us = [], [], []
    for P_, q, sh in ring:
        for X, Z in P_: vs.append((cx+X, y-dd*q*(1+tx*X/a+tz*Z/b), cz+Z)); cs.append(col(sh*(.90+.10*Z/b if q else 1))); us.append(uv(r, .5+(.46 if fu else -.46)*X/a, .5+.46*Z/b))
    n = len(ring[0][0]); F = [tuple(range(len(vs)-n, len(vs)))]+([(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)] if len(ring) == 2 else [])
    if (Vector(vs[-n+1])-Vector(vs[-n])).cross(Vector(vs[-n+2])-Vector(vs[-n+1])).y > 0: F = [f[::-1] for f in F]
    mb.add(vs, F, us, cs, smooth=False)
def castle_keep(R):
    """Tutta la muratura del mastio usa conci squadrati."""
    global stone
    old = stone; stone = ashlar
    try: return castle_keep_(R)
    finally: stone = old
def castle_keep_(R):
    """Mastio 12 x 12 m, alto 22 al coronamento e 25 alla torretta: spigolo anteriore destro crollato, tre solai sfondati, botola per il sotterraneo."""
    mb = MB(); A, H, t = 6., 22., 1.5; g, lt = '#B9AA94', '#D2C3A6'; FL = (5.6, 10.8, 16.0)
    jag = lambda b, s_: 1.05*n3((s_*3.1, b*.55, s_), 1.)+.35*n3((s_, b*2.1, s_*2), 1.)
    cut = lambda b, s_: max(0, b-3.2)*.46+(1.1+jag(b, s_) if b > 2.4 else .55*max(0, b-1.1))          # quanto manca dallo spigolo crollato
    merl = lambda S, b, w, s_: S if b < H-1.25 else [q for a, d in S for i in range(6) for q in [(max(a, .1+2.02*i+.25*n3((i, s_, 0), 1.)), min(d, 1.35+2.02*i))] if q[1]-q[0] > .5 and (i*3+int(s_)) % 7 != 2]
    LA = lambda c, z: pointed(c, .42, z, z+1.55, 1.5)
    HO = [[pointed(4.4, 1.15, -1, 2.15, 1.35), LA(3.0, 7.2), LA(2.6, 12.4)], [LA(9.2, 7.2), LA(9.8, 12.4)], [LA(3.5, 7.2), LA(8.2, 7.2), LA(6., 12.4), LA(3.8, 17.2)], [LA(6., 2.6), LA(3.9, 7.2), LA(8., 12.4), LA(4.6, 17.2)]]
    def spans(q):
        def go(a, b):
            m = (a+b)/2; S = [(0, 2*A-cut(m, 1))] if q == 0 else [(cut(m, 2), 2*A)] if q == 1 else [(0, 2*A)]
            return merl(carve([p for p in S if p[1]-p[0] > .4], HO[q], m), m, 2*A, q+1)
        return go
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        S = spans(q)
        with put(mb, x, y, 0, rz):
            with tint(mb, g):
                for z0, z1, row, wd, d in ((-.6, 6.2, (.36, .50), (.50, 1.0), .11), (6.2, H, (.46, .62), (.68, 1.3), .13)):
                    rows_wall(mb, R, S, z0, z1, d, row=row, wd=wd, back_=(.42, .37, .32), both=True, th=t, sides=True)
            with tint(mb, lt):
                for zc in FL:                                                                      # marcapiano in pietra chiara
                    for a, b in S(zc-.05, zc+.05):
                        n = max(1, round((b-a)/L3(1.1, 1.6, 3.))); [stone(mb, R, a+(b-a)*i/n, zc-.14, (b-a)/n, .26, .27) for i in range(n)]
                for c, w_ in HO[q]:
                    if c == 4.4 and q == 0: continue
                    zb = next(z*.05 for z in range(500) if w_(z*.05) > .2); r_ = .42; zs = zb+1.5
                    if w > 0 and any(a < c-.9 and b > c+.9 for a, b in S(zb-.4, zb-.2)):
                        with put(mb, 0, 0, 0): voussoirs(mb, R, r_, zs, t, L3(4, 3, 2), 1.5, h=.34, cx=c); stone(mb, R, c-.75, zb-.26, 1.5, .26, .24); [stone(mb, R, c+sg*.62-.2, zb+.5*i, .40, .48, .19) for sg in (-1, 1) for i in range(3)]
            for zc, dz in ((-.6, 1.9),):                                                          # scarpa alla base
                with tint(mb, g), put(mb, 0, -.32, 0):
                    for a, b in carve([(-.32, 2*A+.32)] if q > 1 else [(-.32, 2*A-1.2)] if q == 0 else [(1.2, 2*A+.32)], HO[q][:1] if q == 0 else [], .5):
                        rows_wall(mb, R, lambda p, s, a=a, b=b: [(a, b)], -.6, 1.05, .14, row=(.40, .52), wd=(.75, 1.3), back_=(.42, .37, .32)); n = max(1, round((b-a)/1.0))
                        for i in range(n):
                            with put(mb, a+(b-a)*(i+.5)/n, .16, 1.02, 0, -58): stone(mb, R, -(b-a)/n/2, -.26, (b-a)/n, .56, .10)
    for sx, sy in ((-1, -1), (1, 1)):                                                             # cantonali chiari
        with tint(mb, lt):
            z = 1.1; i = 0
            while z < H-1.3:
                h = R.uniform(.46, .58); L1, L2 = (1.15, .62) if i % 2 else (.62, 1.15)
                for (rz, L_) in ((0, L1), (-90 if sx < 0 else 90, L2)):
                    with put(mb, sx*A, sy*A, 0, rz if sy < 0 else 180 if rz == 0 else rz): 
                        left = (sx < 0) == (sy < 0) if rz == 0 else (sx < 0) != (sy < 0); stone(mb, R, -.08 if left else -L_+.08, z, L_, h, .24)
                z += h; i += 1
    with put(mb, -A+4.4, -A, 0), tint(mb, lt):                                                    # portale
        voussoirs(mb, R, 1.15, 2.15, t, L3(7, 6, 4), 1.35, h=.52)
        for sg in (-1, 1):
            for i in range(4):
                for y, rz in ((0, 0), (t, 180)):
                    with put(mb, sg*1.42, y, 0, rz): stone(mb, R, -.32, .02+.53*i, .64 if i % 2 else .56, .52, .24)
        for y in (-.35, .35, 1.05): 
            with put(mb, 0, y, .06, 0, -90): stone(mb, R, -1.15, -.34, 2.3, .68, .05)
    # torretta della scala sull'angolo dietro a sinistra
    tx, ty, r, HT = -A+.35, A-.35, 1.75, 24.3
    with put(mb, tx, ty, 0):
        with tint(mb, '#C3B296'): drum(mb, R, r, -.6, HT, r*.96)
        with tint(mb, g): drum_stones(mb, R, r*1.0, -.6, HT, .13, row=(.44, .62), wd=(.7, 1.25), r1=r*.965)
        with tint(mb, lt): 
            for z in (*FL, H-.4, HT-.05): drum_stones(mb, R, r*1.05, z-.14, z+.16, .20, row=(.29, .30), wd=(.7, 1.0))
        for a, z in ((135, 4.2), (160, 9.3), (110, 14.2), (150, 19.3), (270, 22.7), (330, 22.7)):
            with on_drum(mb, r+.09, a, z): grate(mb, R, .22, .9)
        roof_face(mb, R, lambda u, v: (lambda a: Vector((lerp(r+.42, .5, v)*math.cos(a), lerp(r+.42, .5, v)*math.sin(a), HT-.05+2.5*v+.10*math.sin(a*3))))(math.radians(lerp(75, 330, u))), 'slate', '#7E7A92', su=.46, sv=.40, curved=2, T=.12)
        with tint(mb, OAK):
            for a in range(75, 435, 40): a_ = math.radians(a); log(mb, R, (r*math.cos(a_), r*math.sin(a_), HT), (.12*math.cos(a_), .12*math.sin(a_), HT+(2.95 if a < 330 else 2.7)), .085, .06, wob=.12, seg=2)
    # tre solai sfondati verso il crollo
    lo, hi = -A+t-.15, A-t+.15
    with tint(mb, '#7E6146'):
        for k, z in enumerate(FL):
            back = (-1.0, .4, 1.9)[k]                                                             # fin dove arriva il tavolato, da dietro
            for i in range(6):
                x = lerp(lo+.4, hi-.4, i/5); y1 = back-R.uniform(.3, 1.6)-(0 if x < 0 else -.45*x); log(mb, R, (x, hi, z), (x, max(lo, y1), z-R.uniform(.02, .16)), .17, .15, wob=.12, seg=3)
            log(mb, R, (lo, back+.8, z-.24), (hi-(0, .6, 1.6)[k], back+.8, z-.28), .19, wob=.10, seg=3)
            n = L3(20, 12, 5)
            for i in range(n):
                x0, x1 = lerp(lo, hi, i/n), lerp(lo, hi, (i+1)/n); y0 = back+R.uniform(-.7, .7)+max(0, x0)*.42
                if R.random() < .10 and C.lod < 2: continue
                plank(mb, R, ((x0+x1)/2, (y0+hi)/2, z+.21), (x1-x0-.02, hi-y0, .09), Matrix.Rotation(R.uniform(-.02, .02), 4, 'X'), long=1)
            for y in (0, 1) if False else (): pass
        for p, q_, r_ in (((3.4, -5.2, -.1), (.9, -.6, 5.75), .17), ((5.6, -4.4, -.1), (3.3, 1.0, 5.7), .15), ((2.2, -7.2, .1), (4.6, -4.4, 1.5), .15), ((-1.6, 1.0, .1), (1.9, -1.2, .35), .16), ((-.6, 3.0, 5.9), (1.9, 1.3, 10.9), .13)): log(mb, R, p, q_, r_, r_*.85, wob=.14, seg=4)
    # scala di pietra lungo il muro di fondo, spezzata a meta'
    n = 14; sx0, rise, run = 3.9, .225, .36
    with tint(mb, lt):
        for i in range(n):
            with put(mb, sx0-run*(i+.5), hi-.72, rise*(i+1)-.03, 0, -90): stone(mb, R, -run/2-.03, -.72, run+.06, 1.44, .05)
        with put(mb, 0, hi-1.42, 0): rows_wall(mb, R, lambda a, b: [(sx0-run*n, sx0-run*round(a/rise))], 0, rise*n, .07, row=(rise, rise), wd=(.4, .8))
        for i in range(n):                                                                        # alzate
            with put(mb, sx0-run*i, hi-1.42, 0, 90): quad(mb, [(0, .02, rise*i), (1.42, .02, rise*i), (1.42, .02, rise*(i+1)), (0, .02, rise*(i+1))], PLASTER, (.42, .37, .32)); [stone(mb, R, .71*j, rise*i, .71, rise-.02, .05) for j in (0, 1)]
        with put(mb, sx0-run*n, hi, 0, -90): rows_wall(mb, R, lambda a, b: [(0, 1.42)], -.3, rise*n-.05, .09, row=(.24, .34), wd=(.4, .8))
        m = L3(8, 6, 3)                                                                           # lastricato
        for i in range(m):
            for j in range(m):
                x, y = lerp(lo, hi, (i+.5)/m), lerp(lo, hi, (j+.5)/m); e = (hi-lo)/m
                if x > 1.5 and y < -1.6 or R.random() < .06: continue
                with put(mb, x, y, -.03+R.uniform(-.02, .02), R.uniform(-2, 2), -90): stone(mb, R, -e/2, -e/2, e, e, .07)
    with put(mb, lo+.95, -1.2, 0, 90): hatch(mb, R, 1.15)
    # crollo: massi fuori e dentro, il piu' grosso vicino allo spigolo
    with tint(mb, g):
        for i in range(L3(130, 70, 28)):
            d = R.random()**.7; a = math.radians(R.uniform(-105, 15)); s_ = R.uniform(.35, 1.25)*(1.15-d*.75); x, y = 3.9+math.cos(a)*5.0*d, -3.9+math.sin(a)*5.0*d
            if x < .4 and y < -5.4 or -3.4 < x < .4 and y < -4.: continue
            boulder(mb, R, (x, y, max(0, 2.0*(1-d*1.5))*R.random()-.18), (s_*1.35, s_, s_*.8), .16)
        for x, y, z, a, b in ((6.3, -7.3, -.2, 24, 14), (7.6, -4.6, -.25, 70, -10)):               # brani di muro interi
            with put(mb, x, y, z, a, 0, b): rows_wall(mb, R, lambda p, q_: [(-1.1+.25*n3((q_*2, 1, 0), 1.), 1.0-.3*q_)], 0, 1.5, .12, row=(.36, .48), wd=(.6, 1.0), back_=(.42, .37, .32), both=True, th=.9)
    with tint(mb, '#B59E6E'): lathe(mb, [(4.4, -.3, .8), (3.5, .4, .9), (2.1, 1.1, .95), (.9, 1.6, 1), (0, 1.7, 1)], PLASTER, (3.9, -3.9, 0), n=L3(16, 10, 7), wob=.22, rep=3)
    # verde e stendardi scoloriti
    for (x0, x1, y0, y1) in ((-A+.1, -3.9, -A+.1, -A+t-.1), (-A+.1, -A+t-.1, -A+.2, A-2.3), (-A+2.4, A-.2, A-t+.1, A-.1)): tufts_at(mb, R, x0, x1, y0, y1, H-1.32, L3(46, 16, 5))
    for z, k in zip(FL, (26, 22, 18)): tufts_at(mb, R, -3.8, 3.6, 2.4, 4.2, z+.24, L3(k, k//3, 2))
    tree(mb, R, 2.6, 3.2, FL[1]+.2, 2.6, 1.0, 420); tree(mb, R, -4.9, -5.2, H-1.4, 2.0, .9, 360)
    ivy(mb, R, lambda u, v: ((-A+.2+u*2.6*(1-v*.5), -A-.18, 13*v**1.3*(.35+.65*abs(math.sin(u*6+1)))), (0, -1, .1)), 720, .24)
    ivy(mb, R, lambda u, v: ((-A-.18, lerp(-A+.3, A-2.4, u), 11*v**1.2*abs(math.sin(u*7+.4))), (-1, 0, .1)), 700, .24); ivy(mb, R, lambda u, v: ((lerp(-2, A, u), A+.18, 9*v**1.2*abs(math.sin(u*6+.9))), (0, 1, .1)), 560, .24)
    ivy(mb, R, lambda u, v: ((A+.18, lerp(1.5, A, u), 10*v**1.2*abs(math.sin(u*4+.6))), (1, 0, .1)), 420, .24)
    for x, y, rz, L_, W_, c in ((-A+1.25, -A-.36, 0, 6.6, 1.25, '#A8503E'), (-A-.36, -1.6, -90, 6.0, 1.25, '#3F7F7A')):
        with put(mb, x, y, 18.6, rz):
            with tint(mb, OAK): log(mb, R, (-W_*.62, 0, .05), (W_*.62, 0, .05), .06, wob=.05); [log(mb, R, (sg*W_*.5, .34, .05), (sg*W_*.5, 0, .05), .04, wob=.03, seg=1) for sg in (-1, 1)]
            f = lambda u, v, W_=W_, L_=L_: Vector(((u-.5)*W_*(1-.10*v), -.02-.10*math.sin(u*9+v*2.5)*v, -L_*v*(1-(.12*abs(math.sin(u*11+1)) if v > .95 else 0)-.10*(1-abs(2*u-1))*(v > .95))))
            for fl in (False, True):
                with tint(mb, c): sheet(mb, (lambda u, v, f=f, fl=fl: f(u, v)+Vector((0, .012 if fl else 0, 0))), L3(10, 6, 3), L3(12, 7, 3), PLASTER, lambda u, v: .95-.35*v+.10*math.sin(u*9), flip=not fl)
                with tint(mb, '#E2B65F'): sheet(mb, (lambda u, v, f=f, fl=fl: f(u, .06+.05*v)+Vector((0, .02 if fl else -.012, 0))), L3(10, 6, 3), 1, PLASTER, .9, flip=not fl)
    tufts(mb, R, [(R.uniform(-6.5, 1), R.uniform(-7.2, -6.5)) for _ in range(16)]+[(R.uniform(2, 9), R.uniform(-9, -6)) for _ in range(20)])
    W = [((-A-.35, -A-.35, -.6), (-A+4.4-1.25, -A+t, H-1.3)), ((-A+4.4+1.25, -A-.35, -.6), (2.6, -A+t, 6.5)), ((-A+4.4+1.25, -A, 6.5), (.2, -A+t, 13.)), ((-A+4.4-1.25, -A, 4.0), (-A+4.4+1.25, -A+t, H-3)), ((-A-.35, -A+t, -.6), (-A+t, A+.35, H-1.3)), ((-A+t, A-t, -.6), (A+.35, A+.35, H-1.3)), ((A-t, -1.6, -.6), (A+.35, A-t, 6.5)), ((A-t, 1.2, 6.5), (A+.35, A-t, 13.)), ((A-t, 3.4, 13.), (A+.35, A-t, H-1.3)), ((tx-r, ty-r, -.6), (tx+r, ty+r, HT+1.5))]
    W += [((lo, b_, z-.1), (hi, hi, z+.26)) for z, b_ in zip(FL, (-.6, .9, 2.3))]
    W += [((sx0-run*n, hi-1.44, -.2), (sx0, hi, 0), rise*n, 0., 'x'), ((lo, -1.2-1.3, -.3), (lo+1.85, .1, 1.)), ((1.9, -7.4, -.4), (6.6, -2.2, 1.3)), ((5.2, -8.2, -.4), (7.6, -6.4, 1.3)), ((6.6, -5.8, -.4), (8.4, -3.4, 1.2))]
    return mb, W
def tufts_at(mb, R, x0, x1, y0, y1, z, k):
    for _ in range(k):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        for _ in range(L3(5, 4, 3)): blade(mb, R, (x+R.gauss(0, .09), y+R.gauss(0, .09), z-.04), R.uniform(.22, .6), L3(.03, .06, .13), R.uniform(.05, .6), R.uniform(0, 6.28), 1, .95)
KEEP = {"castle_keep": castle_keep}
