# ---------- Cedar Deep, villaggio dei boscaioli: le case e le cataste della tavola della segheria
# Riferimento approvato: assets/art/concept/environments/cedar-deep-case-segheria-sheet.jpg (le due file in basso).
# La casa a due piani con le gallerie e' gia' forest_gallery_house (cedar.py). Fronte verso -Y, origine al centro a terra.
CH_WOOD, CH_DARK, CH_RED, CH_STONE, CH_SAWN = '#8C5A38', '#5E3E2A', '#C4472E', '#8F909C', '#E2A664'
def ch_shakes(mb, R, f, inside, ex=.28, w=.27, th=.045, cols=('#B8743E', '#C8874A', '#A86534', '#D29456'), lining='#5A3C28', moss=0.):
    """Falda di scandole di legno spaccato: f(u, v) con v = 0 in gronda e 1 al colmo, inside = un punto sotto il tetto (decide il verso)."""
    L = sum((f(.5, (i+1)/10)-f(.5, i/10)).length for i in range(10)); W = max((f(1, v)-f(0, v)).length for v in (.1, .5)); rows = max(3, round(L/L3(ex, ex*1.7, ex*3.4))); n = max(2, round(W/L3(w, w*1.7, w*3.8))); inside = Vector(inside)
    def nrm(u, v):
        e = .02; a = f(min(1, u+e), v)-f(max(0, u-e), v); b = f(u, min(1, v+e))-f(u, max(0, v-e)); q = a.cross(b).normalized(); return q if q.dot(f(u, v)-inside) > 0 else -q
    e = .02; flip = (f(.5+e, .5)-f(.5-e, .5)).cross(f(.5, .5+e)-f(.5, .5-e)).dot(f(.5, .5)-inside) < 0
    with tint(mb, lining):
        for g, o in ((flip, -.012), (not flip, -.085)): sheet(mb, lambda u, v, o=o: f(u, v)+nrm(u, v)*o, L3(8, 5, 2), L3(10, 6, 3), W_PAINT[1], .8 if o > -.05 else .62, lambda u, v: (tri_wave(u*4), tri_wave(v*3)), flip=g, smooth=False)
    for k in range(rows):
        off = .5*(k % 2); tone = R.uniform(.94, 1.05)
        for i in range(-1 if off else 0, n):
            u0, u1 = max(0, (i+off+.03)/n), min(1, (i+off+.97)/n)
            if u1-u0 < .2/n: continue
            um = (u0+u1)/2; v0 = max(0, k/rows+R.uniform(-.22, .10)/rows) if k else R.uniform(-.012, .012); v1 = min(1., (k+1.5)/rows); a, b = f(um, max(0, v0)), f(um, v1); na, nb = nrm(um, max(0, v0)), nrm(um, v1); sd = f(u1, (v0+v1)/2 if v0 > 0 else v1/2)-f(u0, (v0+v1)/2 if v0 > 0 else v1/2)
            if v0 < 0: a = a-(b-a).normalized()*(-v0)*L
            s_ = sd/2; t = th*R.uniform(.75, 1.35); lift = R.uniform(0, .014)
            top = [a-s_+na*(t+.012+lift), a+s_+na*(t+.012+R.uniform(0, .014)), b+s_*.96+nb*.014, b-s_*.96+nb*.014]; low = [p-m*t for p, m in zip(top, (na, na, nb, nb))]; low[2] = b+s_*.96-nb*.01; low[3] = b-s_*.96-nb*.01
            V = top+low; F = [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)]
            if sd.cross(b-a).dot(na) < 0: F = [g[::-1] for g in F]
            r = R.choice(W_PAINT); u_ = R.uniform(0, .7); vv = R.uniform(.05, .45); q = R.uniform(.80, 1.08)*tone
            U = [uv(r, u_, vv), uv(r, u_, vv+.5), uv(r, u_+.28, vv+.5), uv(r, u_+.28, vv)]
            with tint(mb, R.choice(cols)): mb.add(V, F, U+[uv(r, u_+.02, vv), uv(r, u_+.02, vv+.5), U[2], U[3]], [q, q, q*.86, q*.86]+[q*.48]*4, smooth=False)
    if moss:
        for _ in range(L3(int(W*L*moss), int(W*L*moss*.4), 0)):
            u, v = R.random(), R.choice((R.random()**2.5*.5, R.uniform(.9, 1.), .0)); q = R.choice(('#5F7A34', '#73903C', '#8A9A48'))
            for i in range(L3(3, 1, 1)):
                p = f(min(1, max(0, u+R.gauss(0, .012))), min(1, max(0, v+R.gauss(0, .015)))); cushion(mb, R, p+nrm(u, v)*.04, R.uniform(.07, .15), q)
def ch_barge(mb, R, f, u, out, col=CH_WOOD, k=6, w=.19):
    """Tavola di bordo del timpano, in vista sul fianco della falda."""
    with tint(mb, col):
        for i in range(k):
            a, b = f(u, i/k), f(u, (i+1)/k); d = (b-a).normalized(); lay(mb, R, a-d*.03+Vector(out), b+d*.03+Vector(out), w, .09, d.cross(Vector(out)).normalized())
def ch_ridge(mb, R, x0, x1, y, z, r=.11, col=CH_WOOD, sag=.04):
    """Colmo di tronco con le teste sporgenti, le caviglie e le legature di corda."""
    with tint(mb, col):
        n = 4
        for i in range(n): a, b = i/n, (i+1)/n; h = lambda t: z-sag*math.sin(math.pi*t); log(mb, R, (lerp(x0, x1, a), y, h(a)), (lerp(x0, x1, b), y, h(b)), r, r, wob=.08, ends=(i == 0, i == n-1))
        for x in (x0+.18, x1-.18):
            for sg in (-1, 1): log(mb, R, (x, y-sg*.16, z-.14), (x+sg*.02, y+sg*.13, z+.17), .035, .03, wob=.1, seg=1)
    if C.lod == 0:
        for x in (x0+.34, x1-.34): wrap(mb, x, y, z-.08, r+.02, 3)
def ch_frame(mb, R, w, z0, h, col, wood, posts=(), braces=(), rails=(), dy=0.):
    """Muro intonacato a graticcio sul piano y = 0 (fronte -Y): pali in posts, saette ((xa, za), (xb, zb)), traversi (xa, xb, z)."""
    with tint(mb, col), put(mb, 0, .04+dy, 0): plaster_wall(mb, R, w, h, z0, foot=.80, st=L3(.35, .8, 2.))
    with put(mb, 0, dy, 0), tint(mb, wood):
        for z in (z0+.07, z0+h-.07): beam(mb, R, (-.09, z), (w+.09, z), .17, .19)
        for x in (0.02, w-.02): beam(mb, R, (x, z0), (x, z0+h), .21, .22)
        for x in posts: beam(mb, R, (x, z0+.1), (x, z0+h-.1), .14, .16)
        for xa, xb, z in rails: beam(mb, R, (xa, z), (xb, z), .11, .15)
        for a, b in braces: beam(mb, R, a, b, .11, .13)
    if C.lod == 0:
        with tint(mb, CH_DARK), put(mb, 0, dy, 0):                                                 # caviglie di legno agli incastri
            for x in (.02, w-.02, *posts):
                for z in (z0+.07, z0+h-.07): log(mb, R, (x, -.11, z), (x, -.175, z), .028, .024, seg=1, ends=(0, 1))
def ch_gable(mb, R, half, z0, zt, col, wood, struts=True):
    """Timpano intonacato con catena, puntoni, monaco e saette; centrato in x = 0, fronte -Y."""
    with put(mb, 0, .03, z0): gable_tri(mb, half, zt-z0, col)
    with tint(mb, wood):
        beam(mb, R, (-half-.1, z0+.02), (half+.1, z0+.02), .18, .20)
        for sg in (-1, 1): beam(mb, R, (sg*half, z0), (0, zt), .16, .18)
        beam(mb, R, (0, z0+.05), (0, zt-.1), .13, .15)
        if struts:
            for sg in (-1, 1): beam(mb, R, (0, z0+(zt-z0)*.15), (sg*half*.48, z0+(zt-z0)*.50), .09, .11)
def ch_plinth(mb, R, X, Y, h, col=CH_STONE, d=.14, skip=()):
    """Basamento di pietre grosse tutto attorno, col traverso di legno sopra."""
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, col): stone_wall(mb, R, L, h, z0=-.3, d=d, row=(.24, .34), wd=(.42, .85))
    with tint(mb, CH_DARK):
        for x, y, rz, L in face_sides(-X, X, -Y, Y):
            with put(mb, x, y, 0, rz): log(mb, R, (-.1, -.05, h+.04), (L+.1, -.05, h+.04), .09, .09, wob=.07)
def ch_steps(mb, R, x, y, w, n, rise, run=.30, col=CH_STONE):
    """Gradini di lastre di pietra che salgono verso +Y e finiscono in y."""
    with tint(mb, col), put(mb, x, 0, 0): steps_stone(mb, R, y, w, n, rise, run)
def ch_window(mb, R, x, y, z, w=.66, h=.72, col=CH_RED, shut=True, frame=CH_WOOD):
    """Finestra accesa con le ante rosse a tavole, traverse e bandelle di ferro."""
    with put(mb, x, y, z): win(mb, R, w, h, frame=frame, lit=True)
    if not shut: return
    s_ = w*.56
    for sg in (-1, 1):
        with put(mb, x+sg*(w/2+s_/2+.07), y-.07, z, 0 if C.lod else sg*R.uniform(-5, 1)):
            with tint(mb, col):
                for i in range(L3(3, 2, 1)): k = L3(3, 2, 1); plank(mb, R, (-s_/2+s_*(i+.5)/k, 0, h/2), (s_/k-.012, .05, h+.02), long=2, bev=.01)
                if C.lod < 2: [plank(mb, R, (0, -.04, h*q), (s_+.02, .035, .09)) for q in (.18, .82)]; plank(mb, R, (0, -.04, h*.5), (math.hypot(s_, h*.55)*.9, .028, .07), Matrix.Rotation(sg*math.atan2(h*.55, s_), 4, 'Y'))
            if C.lod == 0: [log_iron(mb, R, (sg*s_*.55, -.065, h*q), (-sg*s_*.2, -.065, h*q)) for q in (.18, .82)]
def ch_tarp(mb, R, p, sag_=.14, col='#F09428'):
    """Telo teso fra quattro punti (dietro sx, dietro dx, davanti dx, davanti sx), con la pancia e l'orlo che pende."""
    a, b, c, d = (Vector(q) for q in p)
    def f(u, v): q = a.lerp(b, u).lerp(d.lerp(c, u), v); q.z -= sag_*math.sin(math.pi*u)*(.5+.5*math.sin(math.pi*v))+.03*math.sin(u*17)*v*(1-v)+.07*math.sin(math.pi*u)*v**4; return q
    with tint(mb, col):
        nu, nv = L3(20, 10, 4), L3(12, 6, 3)
        sheet(mb, f, nu, nv, PLASTER, lambda u, v: .86+.14*math.sin(u*11+v*3), lambda u, v: (tri_wave(u*2), tri_wave(v)), flip=False)
        sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .012)), nu, nv, PLASTER, .62, lambda u, v: (tri_wave(u*2), tri_wave(v)), flip=True)
        fr = lambda u, v: f(u, 1)-Vector((0, -.01*v, v*(.10+.04*abs(math.sin(u*math.pi*7)))))
        for g in (False, True): sheet(mb, lambda u, v: fr(u, v)-Vector((0, .008 if g else 0, 0)), L3(28, 14, 6), 1, PLASTER, .9, lambda u, v: (tri_wave(u*2), v*.2), flip=g)
    cord(mb, [f(i/8, 1)+Vector((0, -.012, .01)) for i in range(9)], .016)
def ch_pipe(mb, R, x, y, z, h=.55):
    """Canna fumaria di ferro nero col cappello."""
    with put(mb, x, y, z), tint(mb, '#3E3C44'):
        lathe(mb, [(.10, 0, .8), (.095, h, 1), (.11, h+.02, .8), (.11, h+.08, .9), (.05, h+.09, .5)], PLASTER, n=L3(12, 8, 5))
        lathe(mb, [(.17, h+.17, .7), (.02, h+.30, 1), (0, h+.30, .9)], PLASTER, n=L3(12, 8, 5))
        for a in (0, 2.1, 4.2): log_iron(mb, R, (.08*math.cos(a), .08*math.sin(a), h+.05), (.12*math.cos(a), .12*math.sin(a), h+.19))
def ch_grass(mb, R, pts, fernk=()):
    tufts(mb, R, pts)
    for x, y, s in fernk: fern(mb, R, x, y, 0, s)
def ch_logs(mb, R, x, y0, y1, z, r, col=None):
    bark_log(mb, R, (x+R.uniform(-.015, .015), y0+R.uniform(-.09, .09), z), (x+R.uniform(-.015, .015), y1+R.uniform(-.09, .09), z), r*R.uniform(.96, 1.03), r*R.uniform(.90, .98), col=col or R.choice(('#70462E', '#634030', '#7E5236')), seg=L3(5, 2, 1))
# ---- le case
def forest_long_house(R):
    """Capanna lunga e bassa: graticcio color crema, ante rosse, tenda arancio sul portico con la panca, tettoia in punta."""
    mb = MB(); X, Y, F, H = 4.3, 1.75, .55, 2.12; zE, zR = F+H-.02, F+H+1.60; cream, wood = '#EBCB92', '#7A4C30'
    ch_plinth(mb, R, X+.10, Y+.10, F-.05)
    front = dict(posts=(1.75, 2.75, 4.45, 6.0, 7.2), braces=(((.1, F+.12), (.62, F+1.0)), ((8.5, F+.12), (7.95, F+1.0)), ((2.75, F+1.25), (3.25, F+H-.1)), ((4.45, F+1.25), (3.95, F+H-.1))), rails=((0, 1.75, F+.62), (4.45, 8.6, F+.62)))
    sides = dict(posts=(1.75,), braces=(((.1, F+.1), (1.65, F+H-.1)), ((3.4, F+.1), (1.85, F+H-.1))))
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz): ch_frame(mb, R, L, F, H, cream, wood, **(front if q == 0 else sides if q % 2 else dict(posts=(2.15, 4.3, 6.45), braces=(((.1, F+.1), (2.0, F+H-.1)), ((8.5, F+.1), (6.6, F+H-.1))))))
    ch_window(mb, R, -3.05, -Y-.05, F+.72, .70, .78); ch_window(mb, R, 1.00, -Y-.05, F+.78, .62, .68); ch_window(mb, R, 3.25, -Y-.05, F+.78, .62, .68)
    for x in (-2.15, 1.15):                                                                       # finestre sul retro
        with put(mb, x, Y+.05, F+.80, 180): win(mb, R, .58, .66, frame=wood, lit=True, shutters=CH_RED)
    for sg in (-1, 1):                                                                            # doppia anta rossa al centro
        with put(mb, -.70+sg*.37, -Y-.055, F+.02): door(mb, R, .72, 1.68, arch=False, col=CH_RED, stones=False, step=False)
    with tint(mb, wood): [plank(mb, R, (-.70+sg*.80, -Y-.10, F+.87), (.13, .14, 1.72), long=2) for sg in (-1, 1)]; plank(mb, R, (-.70, -Y-.13, F+1.77), (1.95, .18, .15))
    ch_steps(mb, R, -.70, -Y-.14, 1.55, 2, .22, .32)
    for sg in (-1, 1):
        with put(mb, sg*X, 0, 0, 90*sg):
            ch_gable(mb, R, Y, F+H, zR-.14, cream, wood); ch_window(mb, R, 0, -.06, F+H+.30, .40, .40, shut=False); ch_window(mb, R, -.75, -.05, F+.75, .55, .65, shut=sg > 0)
    fr = lambda u, v: Vector((lerp(-X-.55, X+.55, u), lerp(-Y-.62, 0, v), lerp(zE-.20, zR, v)-.06*math.sin(math.pi*u)*(.4+v)))
    bk = lambda u, v: Vector((lerp(-X-.55, X+.55, u), lerp(Y+.55, 0, v), lerp(zE-.12, zR, v)-.06*math.sin(math.pi*u)*(.4+v)))
    cols = ('#B9763C', '#CB8A48', '#A96834', '#D79A58', '#B06E3A')
    ch_shakes(mb, R, fr, (0, 0, 1), ex=.31, w=.32, cols=cols, moss=.1); ch_shakes(mb, R, bk, (0, 0, 1), ex=.36, w=.35, cols=cols, moss=.3)
    for f, sy in ((fr, -1), (bk, 1)):
        for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.04, 0, 0))
        with tint(mb, wood):
            for i in range(L3(12, 9, 5)): x = lerp(-X-.3, X+.3, i/(L3(12, 9, 5)-1)); u = (x+X+.55)/(2*X+1.1); log(mb, R, Vector((x, sy*(Y-.02), zE+.06)), f(u, .0)+Vector((0, -sy*.10, -.13)), .065, .058, wob=.08, seg=1)
    ch_ridge(mb, R, -X-.85, X+.85, 0, zR+.12, .12, wood, .07)
    ch_pipe(mb, R, -2.6, -.32, zR-.35); ch_pipe(mb, R, 3.55, .30, zR-.35, .65)
    # portico a destra: assito, pali, tenda arancio, panca
    yp = -Y-1.55; deck(mb, R, .35, X+.12, yp, -Y-.12, F-.02, 'y')
    with tint(mb, wood):
        for x in (.45, 2.3, X): log(mb, R, (x, yp+.08, -.3), (x, yp+.08, F-.08), .09, wob=.12, seg=2)
        log(mb, R, (.25, yp+.04, F-.13), (X+.2, yp+.04, F-.13), .085, wob=.07)
        for x in (.42, 3.95): log(mb, R, (x, yp+.12, F), (x+R.uniform(-.02, .02), yp+.10, 2.20), .065, .055, wob=.10)
        log(mb, R, (.25, yp+.11, 2.02), (4.15, yp+.11, 2.02), .048, wob=.08)
    ch_tarp(mb, R, ((.35, -Y-.16, 2.55), (4.0, -Y-.16, 2.55), (4.15, yp-.12, 2.16), (.22, yp-.12, 2.16)), .09, '#FF9416')
    if C.lod == 0: [wrap(mb, x, yp+.11, 1.9, .075, 3) for x in (.42, 3.95)]
    for x0, x1 in ((2.15, 3.85),):
        with tint(mb, '#B07A48'):
            for dy in (-.10, .10): plank(mb, R, ((x0+x1)/2, -Y-.55+dy, F+.44), (x1-x0, .19, .065))
            for x in (x0+.14, x1-.14): plank(mb, R, (x, -Y-.55, F+.2), (.10, .34, .42), long=2)
            plank(mb, R, ((x0+x1)/2, -Y-.55, F+.18), (x1-x0-.3, .07, .09))
    merge(mb, basket(R, .19, .15), 4.05, yp+.35, F+.02)
    ch_steps(mb, R, 3.0, yp-.02, 1.2, 2, .22, .30)
    # tettoia sulla testata destra, con la legna sotto
    rf = lambda u, v: Vector((lerp(X+1.75, X+.02, v), lerp(-Y-.75, Y-.2, u), lerp(2.20, 2.60, v)))
    ch_shakes(mb, R, rf, (X, 0, 0), .30, .30, cols=cols, moss=.3)
    with tint(mb, wood):
        for y in (-Y-.65, Y-.35): log(mb, R, (X+1.6, y, -.3), (X+1.6, y, 2.16), .075, .065, wob=.12); log(mb, R, (X+.1, y, 2.48), (X+1.75, y, 2.12), .06, wob=.08, seg=2)
    with put(mb, X+.62, -.15, 0, 90): merge(mb, woodpile(R, 1.6, 5), 0, 0, 0)
    merge(mb, woodpile(R, 1.15, 4), 1.05, yp+.02, 0); ch_logs(mb, R, -3.6, -Y-.95, -Y-.25, .13, .13); ch_logs(mb, R, -3.32, -Y-.9, -Y-.3, .12, .12); ch_logs(mb, R, -3.46, -Y-.92, -Y-.3, .34, .12)
    with put(mb, -1.95, -Y-.45, 0): barrel(mb, R, .28, .74)
    with put(mb, -4.0, -Y-.5, 0, 14): crate(mb, R, .52, .42)
    if C.lod < 2:
        lantern(mb, R, -1.85, -Y-.45, 2.02); lantern(mb, R, .62, -Y-.55, 2.05); axe(mb, R, (-2.45, -Y-.42, .06), 100, -74, .8)
        for x in (-2.25, -1.6, .15): herbs(mb, R, x, zE-.14, y=-Y-.30)
    ch_grass(mb, R, [(R.uniform(-5.2, 6.3), -Y-R.uniform(.25, .6)) for _ in range(12)], ((-4.75, -2.0, .55), (-4.8, 1.0, .5), (6.35, 1.4, .5), (.0, -2.6, .38)))
    return mb, [((-X-.14, -Y-.14, 0), (X+.14, Y+.14, F+H)), ((-X-.55, -Y-.3, F+H-.1), (X+.55, Y+.3, F+H+.7)), ((-X, -.8, F+H+.7), (X, .8, zR)), ((.35, yp, 0), (X+.12, -Y-.12, F)), ((2.15, -Y-.75, F), (3.85, -Y-.35, F+.48)), ((X+.2, -1.15, 0), (X+1.0, .9, 1.1))]+[((x-.09, yp+.03, F), (x+.09, yp+.2, 2.1)) for x in (.42, 3.95)]+[((X+1.5, y-.09, 0), (X+1.7, y+.09, 1.98)) for y in (-Y-.65, Y-.35)]
def forest_root_hut(R):
    """Capanna dal tetto ad arco fra le radici di un grande cedro tagliato: restano le radici e il ceppo."""
    mb = MB(); F = .46; Xr, z0, Hr = 2.30, 1.18, 1.82; yf, yb = -1.45, 1.15; wood, sand = '#6E4428', '#D9A860'
    prof = lambda x: z0+Hr*math.sin(math.acos(min(1, (abs(x)/Xr)**1.25))) ** .92
    def arch(sg): return lambda u, v: Vector((sg*(Xr*math.cos(v*math.pi/2)**.8+.30*(1-v)**3), lerp(yf-.30, yb+.35, u), z0-.05+Hr*math.sin(v*math.pi/2)**.95+.13*(1-u)*v+.08*(1-v)**3))
    W = 1.85
    def face(y, back_):
        n = L3(22, 12, 6); xs = [lerp(-W, W, i/n) for i in range(n+1)]; V = [(x, y, F) for x in xs]+[(x, y, prof(x)-.08) for x in xs]; Fc = [(i, i+1, n+2+i, n+1+i) for i in range(n)]
        with tint(mb, sand if not back_ else '#B8905A'): mb.add(V, [g[::-1] for g in Fc] if back_ else Fc, [uv(PLASTER, tri_wave(p[0]/2.5), tri_wave(p[2]/2.4)) for p in V], [.80]*(n+1)+[1.]*(n+1), smooth=False)
    face(yf, False); face(yb, True)
    for sg in (-1, 1):
        with put(mb, sg*W, 0, 0, 90*sg): ch_frame(mb, R, yb-yf, F, prof(W)-F-.05, sand, wood) if sg < 0 else None
        with put(mb, sg*W, yf if sg > 0 else yb, 0, 90*sg): ch_frame(mb, R, yb-yf, F, prof(W)-F-.05, sand, wood, posts=(1.3,)) if sg > 0 else None
    for q, (x, y, rz, L) in enumerate(face_sides(-W-.08, W+.08, yf-.04, yb+.04)):
        with put(mb, x, y, 0, rz), tint(mb, CH_STONE): stone_wall(mb, R, L, F, z0=-.3, d=.16, row=(.20, .30), wd=(.26, .55))
    with tint(mb, wood):                                                                          # intelaiatura della facciata che segue l'arco
        k = L3(14, 10, 6); P_ = [(x, prof(x)-.14) for x in (lerp(-W, W, i/k) for i in range(k+1))]
        with put(mb, 0, yf, 0):
            for a, b in zip(P_, P_[1:]): beam(mb, R, a, b, .19, .24)
            for x in (-W+.04, -.72, .72, W-.04): beam(mb, R, (x, F), (x, prof(x)-.16), .17, .20)
            for sg in (-1, 1): beam(mb, R, (sg*.72, F+1.05), (sg*W, F+1.05), .12, .16); beam(mb, R, (sg*.72, 2.28), (sg*.1, 2.82), .10, .14)
            beam(mb, R, (-1.32, 2.30), (1.32, 2.30), .15, .20); beam(mb, R, (0, 2.3), (0, prof(0)-.2), .11, .15)
    with put(mb, 0, yf-.06, F+.02): door(mb, R, 1.12, 1.80, arch=True, col=CH_RED, stones=False, step=False)
    with tint(mb, wood):
        k = L3(9, 7, 5); P_ = [Vector((.66*math.cos(math.pi*i/k), yf-.11, F+1.28+.66*math.sin(math.pi*i/k))) for i in range(k+1)]; [log(mb, R, a, b, .085, .085, wob=.08, seg=1, ends=(0, 0)) for a, b in zip(P_, P_[1:])]; [log(mb, R, (sg*.66, yf-.11, F), (sg*.66, yf-.11, F+1.30), .09, wob=.1) for sg in (-1, 1)]
    for x in (-1.25, 1.28): ch_window(mb, R, x, yf-.05, F+.48, .46, .50, shut=False, frame=wood)
    ch_steps(mb, R, .05, yf-.16, 1.45, 3, .155, .30)
    cols = ('#8E6A38', '#7A6234', '#A07840', '#6C5830', '#99703A')
    for sg in (-1, 1):
        f = arch(sg); ch_shakes(mb, R, f, (0, 0, 1.0), .25, .28, cols=cols, moss=.9)
        for u, dy in ((0, -.05), (1, .05)):                                                       # bordo grosso ad arco, con il ricciolo alla gronda
            k = L3(12, 8, 5); P_ = [f(u, i/k)+Vector((0, dy, -.02)) for i in range(k+1)]
            with tint(mb, '#96603A'): [log(mb, R, a, b, .12, .12, wob=.06, seg=1, ends=(0, 0)) for a, b in zip(P_, P_[1:])]
            if u == 0: p = P_[0]; root(mb, R, [p+Vector((0, 0, .03)), p+Vector((sg*.18, 0, -.07)), p+Vector((sg*.34, 0, .03)), p+Vector((sg*.30, 0, .20))], .12, .045, '#96603A', .12)
    with tint(mb, '#96603A'): log(mb, R, (0, yf-.62, z0+Hr+.19), (0, yb+.45, z0+Hr+.05), .13, .12, wob=.08)
    moss_run(mb, R, lambda t: Vector((R.uniform(-.12, .12), lerp(yf-.4, yb+.3, t), z0+Hr+.14)), 14, (.08, .17))
    ch_pipe(mb, R, -.95, .35, z0+Hr-.45, .55)
    # il ceppo del cedro: corteccia a solchi, taglio con gli anelli
    cy = 2.72; bark = '#9A5636'
    bark_log(mb, R, (0, cy, -.35), (.03, cy+.02, 1.7), 2.05, 1.58, col=bark, caps=(0, 0), seg=L3(6, 3, 2)); bark_log(mb, R, (.03, cy+.02, 1.66), (.06, cy+.05, 4.35), 1.60, 1.44, col=bark, caps=(0, 1), seg=L3(8, 4, 2))
    for i in range(L3(16, 9, 0)):                                                                 # creste di corteccia che salgono dal piede
        a = 6.283*i/16+R.uniform(-.12, .12); c_, s_ = math.cos(a), math.sin(a); h = R.uniform(2.2, 3.9)
        root(mb, R, [(c_*1.40, cy+s_*1.40, h), (c_*1.55, cy+s_*1.55, h*.55), (c_*1.75, cy+s_*1.75, .55), (c_*2.25, cy+s_*2.25, -.1)], .05, .17, bark, .5)
    for a in (.7, 1.05, 1.3, 2.2):                                                                # poche schegge dove il tronco si e' strappato
        p = (math.cos(a)*1.36, cy+math.sin(a)*1.36, 4.27)
        with tint(mb, '#C8844C'): log(mb, R, p, (p[0]*1.02, p[1], p[2]+R.uniform(.12, .28)), .11, .02, wob=.2, seg=1)
    def big(P_, r0, r1):
        root(mb, R, P_, r0, r1, bark, .30)
        if C.lod < 2:
            for q in range(L3(3, 1, 0)):
                a = q*1.7+R.uniform(0, 1); o = [Vector((math.cos(a)*lerp(r0, r1, i/(len(P_)-1))*.82+R.uniform(-.03, .03), math.sin(a*1.3)*lerp(r0, r1, i/(len(P_)-1))*.5, abs(math.sin(a))*lerp(r0, r1, i/(len(P_)-1))*.80+.02)) for i in range(len(P_))]
                root(mb, R, [Vector(p)+o_ for p, o_ in zip(P_, o)], r0*.36, r1*.45, R.choice(('#B06A42', '#7E4630', '#A8603A')), .35)
        P_ = [Vector(p) for p in P_]; moss_run(mb, R, lambda t, P_=P_: (lambda i, q: P_[i].lerp(P_[i+1], q)+Vector((0, 0, lerp(r0, r1, (i+q)/(len(P_)-1))*.93)))(min(len(P_)-2, int(t*(len(P_)-1))), t*(len(P_)-1) % 1), L3(7, 5, 0), (.11, .22))
    big([(.95, 2.35, 2.95), (1.95, 1.30, 2.50), (2.62, .05, 1.70), (2.74, -1.15, .80), (3.15, -2.05, .16), (3.75, -2.55, -.18)], .62, .09)
    big([(-1.05, 2.40, 2.75), (-2.10, 1.35, 2.30), (-2.75, .10, 1.45), (-2.76, -1.30, .60), (-3.20, -2.20, .08), (-3.65, -2.55, -.2)], .64, .09)
    big([(1.3, 2.6, 2.3), (2.4, 2.2, 1.15), (3.35, 1.2, .38), (4.15, .45, -.15)], .66, .10)
    big([(-1.3, 2.7, 2.1), (-2.5, 2.5, .95), (-3.45, 1.60, .30), (-4.2, 1.0, -.2)], .64, .09)
    big([(.3, 3.6, 1.8), (1.4, 4.2, .6), (2.7, 4.45, -.15)], .52, .08); big([(-.5, 3.7, 1.6), (-1.8, 4.1, .45), (-2.6, 4.8, -.2)], .50, .08)
    for sg, P_ in ((1, [(2.70, -.5, 1.5), (2.25, -1.55, .55), (1.75, -2.15, .05), (1.45, -2.7, -.14)]), (-1, [(-2.75, -.6, 1.2), (-2.35, -1.75, .38), (-2.0, -2.45, -.14)])): big(P_, .24, .055)
    merge(mb, woodpile(R, 1.0, 5), -1.38, yf-.16, 0); merge(mb, woodpile(R, .7, 3), 2.0, yf-.3, 0, -18)
    if C.lod < 2:
        lantern(mb, R, -.86, yf-.42, 2.05); lantern(mb, R, .95, yf-.42, 1.95)
    ch_grass(mb, R, [(R.uniform(-3.4, 3.4), R.uniform(-3.0, -2.0)) for _ in range(20)], ((-3.3, -1.5, .62), (3.25, -1.35, .55), (-1.9, -2.55, .42), (2.3, -2.6, .45), (-3.6, 2.3, .6), (3.4, 2.7, .6), (.9, -2.75, .3)))
    return mb, [((-W-.1, yf-.1, 0), (W+.1, yb+.1, 2.1)), ((-1.3, yf-.1, 2.1), (1.3, yb, 2.95)), ((-1.45, 1.45, 0), (1.45, 4.0, 4.05)), ((2.3, -1.0, 0), (3.2, 1.0, 1.7)), ((-3.2, -1.0, 0), (-2.3, 1.0, 1.5)), ((-.68, yf-1.1, -.2), (.78, yf-.1, 0), 0., F)]
def forest_a_frame_hut(R):
    """Capanna a punta: falde di scandole larghe fin quasi a terra, finestra tonda, porta rossa e gradini."""
    mb = MB(); X, z0, zt = 2.50, .28, 4.60; yr0, yr1, yw, yb = -1.85, 1.75, -1.35, 1.45; wood, lime = '#6E442A', '#C9B89A'; F = .46
    half = lambda z: X*(zt-z)/(zt-z0)
    for y, back_ in ((yw, 0), (yb, 1)):
        with put(mb, 0, y, 0, 180 if back_ else 0):
            V = [(-half(F), .04, F), (half(F), .04, F), (0, .04, zt-.05)]
            with tint(mb, lime): mb.add(V, [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [.82, .82, 1.], smooth=False)
            with tint(mb, wood):
                for sg in (-1, 1): beam(mb, R, (sg*(half(F)-.10), F), (0, zt-.22), .19, .20); beam(mb, R, (sg*.66, F), (sg*.66, 2.42), .16, .18); beam(mb, R, (sg*.72, F+.1), (sg*(half(F+.95)-.15), F+.95), .11, .13); beam(mb, R, (sg*.55, 2.45), (0, 3.05 if back_ else 2.55), .10, .12) if back_ else None
                beam(mb, R, (-half(F)+.05, F+.06), (half(F)-.05, F+.06), .16, .2); beam(mb, R, (-half(2.40)+.08, 2.40), (half(2.40)-.08, 2.40), .18, .22); beam(mb, R, (0, 3.45), (0, zt-.3), .12, .14)
                for sg in (-1, 1): beam(mb, R, (sg*.62, 2.48), (sg*.30, 2.95), .10, .12)
    with put(mb, 0, yw-.04, 3.02):
        n = L3(16, 10, 6); mb.add([(0, -.01, 0)]+[(.28*math.cos(6.283*i/n), -.01, .28*math.sin(6.283*i/n)) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(GLASS, .5, .5)]*(n+1), [1.]*(n+1), smooth=False)
        with tint(mb, CH_WOOD):
            for i in range(n):
                a, b = 6.283*i/n, 6.283*(i+1)/n; log(mb, R, (.32*math.cos(a), -.05, .32*math.sin(a)), (.32*math.cos(b), -.05, .32*math.sin(b)), .085, .085, wob=.05, seg=1, ends=(0, 0))
            plank(mb, R, (0, -.05, 0), (.58, .05, .05)); plank(mb, R, (0, -.055, 0), (.05, .05, .58), long=2)
    with put(mb, 0, yb+.02, 3.05, 180): round_win(mb, R, .22)
    with put(mb, 0, yw-.06, F+.02): door(mb, R, 1.02, 1.82, arch=False, col=CH_RED, stones=False, step=False)
    for q, (x, y, rz, L) in enumerate(face_sides(-2.15, 2.15, yw-.02, yb+.02)):
        with put(mb, x, y, 0, rz), tint(mb, CH_STONE): stone_wall(mb, R, L, F, z0=-.3, d=.14, row=(.19, .28), wd=(.3, .6))
    ch_steps(mb, R, 0, yw-.14, 1.40, 3, .155, .29)
    cols = ('#A8582C', '#BC6A34', '#94482A', '#C87A3C', '#A05030')
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((sg*lerp(X+.12, .02, v)+sg*.14*(1-v)**4, lerp(yr0, yr1, u), lerp(z0-.05, zt+.02, v)+.05*(1-v)**4))
        ch_shakes(mb, R, f, (0, 0, 1.2), .36, .30, .055, cols=cols, moss=.4)
        for u, dy in ((0, -.06), (1, .06)):
            ch_barge(mb, R, f, u, (sg*.03, dy, .03), wood, 7, .22)
            a, b = f(u, .80)+Vector((sg*.04, dy*1.5, .03)), Vector((-sg*.36, (yr0 if u == 0 else yr1)+dy*1.8, zt+.52))
            with tint(mb, wood): log(mb, R, a, b, .085, .06, wob=.08)
        with tint(mb, wood): log(mb, R, (sg*(X+.18), yr0-.05, z0-.05), (sg*(X+.18), yr1+.05, z0-.05), .10, .10, wob=.1)
    with tint(mb, wood): log(mb, R, (0, yr0-.22, zt+.10), (0, yr1+.22, zt+.10), .11, .11, wob=.08)
    if C.lod == 0: [wrap(mb, 0, y, zt+.08, .16, 4) for y in (yr0-.09, yr1+.09)]
    merge(mb, woodpile(R, .95, 5), 1.38, yw-.12, 0); ch_logs(mb, R, -1.45, yw-.75, yw-.15, .13, .13); ch_logs(mb, R, -1.17, yw-.7, yw-.2, .12, .12)
    if C.lod < 2: lantern(mb, R, -.86, yw-.30, 2.22); axe(mb, R, (-1.62, yw-.22, .05), 90, -76, .8)
    ch_grass(mb, R, [(R.uniform(-2.9, 2.9), R.uniform(-2.45, -1.8)) for _ in range(12)], ((-2.75, -1.7, .5), (2.8, -1.6, .45), (-2.85, 1.2, .5), (2.8, 1.5, .5), (1.95, -2.15, .3)))
    b = [((-2.3, yw-.05, 0), (2.3, yb+.05, .9)), ((-1.75, yw-.05, .9), (1.75, yb+.05, 1.9)), ((-1.1, yw-.05, 1.9), (1.1, yb+.05, 3.0)), ((-.45, yw, 3.0), (.45, yb, 4.2)), ((-.7, yw-1.0, -.2), (.7, yw-.1, 0), 0., F)]
    return mb, b
def forest_stilt_hut(R):
    """Capanna su palafitte: scala davanti, scala a pioli di lato, portico con ringhiera, legna e botte sotto."""
    mb = MB(); F, H = 1.45, 1.85; x0, x1, y0, y1 = -.90, 2.30, -.95, 1.45; wood, straw = '#76492E', '#E4BA72'; zE, zR, yr = F+H+.14, F+H+1.52, .25; px = (-2.55, -.90, .80, 2.35); py = (-1.60, -.05, 1.50)
    for x in px:
        for y in py:
            with tint(mb, CH_STONE): boulder(mb, R, (x, y, -.12), (.46, .46, .36), .10)
            with tint(mb, wood): log(mb, R, (x+R.uniform(-.03, .03), y, .12), (x, y, F-.14), .125, .115, wob=.14)
            if C.lod == 0: wrap(mb, x, y, F-.34, .14, 3)
    with tint(mb, wood):
        for y in py: log(mb, R, (-2.8, y, F-.14), (2.6, y, F-.14), .105, wob=.07)
        for x in px: log(mb, R, (x, py[0]-.12, F-.27), (x, py[2]+.12, F-.27), .09, wob=.08)
        for y in (py[0], py[2]):
            for a, b, s in ((px[0], px[1], 1), (px[2], px[3], -1)): log(mb, R, (a, y, .25 if s > 0 else F-.3), (b, y, F-.3 if s > 0 else .25), .055, wob=.1)
        for x in (px[0], px[3]): log(mb, R, (x, py[0], .25), (x, py[1], F-.32), .05, wob=.1); log(mb, R, (x, py[2], .25), (x, py[1], F-.32), .05, wob=.1)
    deck(mb, R, -2.75, 2.55, -1.75, 1.65, F-.02, 'y', .08)
    fw = x1-x0; dp = y1-y0
    for q, (x, y, rz, L) in enumerate(face_sides(x0, x1, y0, y1)):
        with put(mb, x, y, 0, rz): ch_frame(mb, R, L, F, H, straw, wood, **(dict(posts=(.12+.06, 1.30, 2.35), braces=(((2.4, F+.1), (3.1, F+.85)),), rails=((1.30, fw, F+.90),)) if q == 0 else dict(posts=(dp/2,), braces=(((.1, F+.1), (dp/2-.08, F+H-.1)), ((dp-.1, F+.1), (dp/2+.08, F+H-.1))))))
    with put(mb, .55, y1+.05, F+.76, 180): win(mb, R, .60, .62, frame=wood, lit=True, shutters=CH_RED)
    with put(mb, -.16, y0-.06, F+.02): door(mb, R, .90, 1.66, arch=False, col=CH_RED, stones=False, step=False)
    ch_window(mb, R, 1.42, y0-.05, F+.74, .56, .62, shut=False)
    with put(mb, x1, .72, 0, 90): ch_window(mb, R, 0, -.06, F+.78, .46, .56)
    with put(mb, x0, -.20, 0, -90): ch_window(mb, R, 0, -.06, F+.78, .46, .56)
    for x, sg in ((x0, -1), (x1, 1)):
        with put(mb, x, (y0+y1)/2, 0, 90*sg):
            ch_gable(mb, R, dp/2, F+H, zR-.14, straw, wood); ch_window(mb, R, 0, -.06, F+H+.28, .36, .36, shut=False)
    xr0, xr1 = -2.95, 2.80
    fr = lambda u, v: Vector((lerp(xr0, xr1, u), lerp(y0-.66, yr, v), lerp(zE-.22, zR, v)-.05*math.sin(math.pi*u)*(.4+v)))
    bk = lambda u, v: Vector((lerp(xr0, xr1, u), lerp(y1+.55, yr, v), lerp(zE-.10, zR, v)-.05*math.sin(math.pi*u)*(.4+v)))
    cols = ('#C99048', '#D9A254', '#B47C3C', '#E0AE62', '#BE8844')
    for f in (fr, bk):
        ch_shakes(mb, R, f, (0, yr, F+1), .27, .26, cols=cols, moss=.25)
        for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.04, 0, 0))
    ch_ridge(mb, R, xr0-.28, xr1+.28, yr, zR+.11, .11, wood, .05)
    ch_pipe(mb, R, 1.55, .72, zR-.55)
    with tint(mb, wood):                                                                          # pali del portico
        for y in (-1.62, 1.50): log(mb, R, (-2.60, y, F), (-2.60, y, zE-.10 if y < 0 else zE+.02), .09, .08, wob=.08)
        log(mb, R, (-2.60, -1.62, zE-.14), (-2.60, 1.50, zE-.02), .08, wob=.08)
        log(mb, R, (-2.85, -1.62, zE-.20), (2.55, -1.62, zE-.20), .07, wob=.07)
        for x in (-2.60,): log(mb, R, (x, -1.62, zE-.75), (x+.55, -1.62, zE-.22), .045, wob=.08, seg=2)
        log(mb, R, (2.40, -1.62, F), (2.40, -1.62, zE-.20), .08, wob=.08)
    Z = F+.04; [rail(mb, R, a, b, .80) for a, b in (((-2.62, -1.64, Z), (-.80, -1.64, Z)), ((-2.62, -1.64, Z), (-2.62, 1.52, Z)), ((-2.62, 1.52, Z), (-.95, 1.52, Z)), ((.50, -1.64, Z), (1.55, -1.64, Z)))]
    stair(mb, R, (-.16, -3.20, .02), (-.16, -1.74, F+.04), 1.05, (-1, 1))
    ladder(mb, R, (2.02, -2.35, -.05), (2.02, -1.74, F+.45), .46)
    with put(mb, 1.20, -1.95, 0): barrel(mb, R, .30, .80)
    merge(mb, woodpile(R, 1.3, 6), 1.6, -.55, 0); merge(mb, woodpile(R, 1.0, 4), -1.75, -.6, 0); ch_logs(mb, R, -2.0, .2, 1.2, .14, .14); ch_logs(mb, R, -1.7, .2, 1.2, .13, .13)
    with put(mb, -1.75, -.55, F+.02): merge(mb, woodpile(R, .9, 3), 0, .9, 0)
    with put(mb, -1.95, -1.05, F+.02): barrel(mb, R, .22, .56)
    merge(mb, basket(R, .22, .2), -1.25, -1.25, F+.02)
    if C.lod < 2:
        lantern(mb, R, .50, y0-.35, F+1.55); lantern(mb, R, -2.25, -1.62, zE-.55)
        for x in (-1.9, -1.6): herbs(mb, R, x, zE-.30, y=-1.58)
    ch_grass(mb, R, [(R.uniform(-3.0, 2.8), R.uniform(-2.2, -1.7)) for _ in range(9)], ((-3.0, -1.2, .5), (2.85, -.9, .5), (-2.9, 1.7, .45), (2.8, 1.8, .45), (.75, -2.3, .3)))
    b = [((-2.75, -1.75, F-.2), (2.55, 1.65, F+.02)), ((x0, y0, F), (x1, y1, F+H)), ((x0, -.6, F+H), (x1, 1.1, zR-.2)), ((-.69, -3.20, -.2), (.37, -1.74, .02), .02, F+.02), ((.9, -2.25, 0), (1.5, -1.65, .8))]
    b += [((x-.13, y-.13, 0), (x+.13, y+.13, F-.1)) for x in px for y in py]+[((a, -1.70, F), (c, -1.58, F+.8)) for a, c in ((-2.62, -.80), (.50, 1.55))]+[((-2.68, -1.64, F), (-2.56, 1.52, F+.8)), ((-2.62, 1.46, F), (-.95, 1.58, F+.8))]
    return mb, b
# ---- cataste e attrezzi
def forest_log_stack(R):
    """Piramide di tronchi scortecciati a meta', con gli anelli di taglio davanti e dietro."""
    mb = MB(); r, L = .215, 2.3
    for q, n in enumerate((5, 4, 3, 2)):
        for i in range(n): ch_logs(mb, R, (i-(n-1)/2)*2*r*1.01, -L/2, L/2, r+q*r*1.74, r)
    for sg in (-1, 1):
        for y in (-.7, .7):
            with tint(mb, '#A87450'): boulder(mb, R, (sg*(5*r+.07), y, 0), (.16, .30, .15), .05)
    chips(mb, R, 0, -L/2-.35, .8, 30); ch_grass(mb, R, [(sg*R.uniform(1.15, 1.4), R.uniform(-1.1, 1.1)) for sg in (-1, 1) for _ in range(3)])
    return mb, [((-5*r, -L/2, 0), (5*r, L/2, r*2)), ((-4*r, -L/2, r*2), (4*r, L/2, r*3.75)), ((-3*r, -L/2, r*3.75), (3*r, L/2, r*5.5)), ((-2*r, -L/2, r*5.5), (2*r, L/2, r*7.2))]
def forest_log_cradle(R):
    """Tronchi accatastati su un cavalletto di travi coi montanti, piu' due posati a terra."""
    mb = MB(); r, L = .185, 2.4; zb = .50
    with tint(mb, '#8A5832'):
        for y in (-.72, .72):
            log(mb, R, (-1.12, y, zb-.11), (1.12, y, zb-.11), .115, .115, wob=.05)
            for sg in (-1, 1):
                log(mb, R, (sg*.93, y, -.25), (sg*.93, y, 1.32), .085, .075, wob=.07); log(mb, R, (sg*1.28, y, 0), (sg*.95, y, .36), .06, wob=.06, seg=1); log(mb, R, (sg*.93, y-.16, 1.12), (sg*.93, y+.16, 1.12), .032, seg=1)
        for x in (-.93, .93): log(mb, R, (x, -.95, .12), (x, .95, .12), .09, wob=.06)
    for q, n in enumerate((4, 4, 3)):
        for i in range(n): ch_logs(mb, R, (i-(n-1)/2)*2*r*1.01+(.02 if q == 1 else 0), -L/2, L/2, zb+r+q*r*1.82, r)
    if C.lod == 0: [wrap(mb, sg*.93, y, .98, .10, 4) for sg in (-1, 1) for y in (-.72, .72)]
    ch_logs(mb, R, 1.55, -1.25, .75, .17, .17); ch_logs(mb, R, 1.90, -.95, .95, .16, .16)
    chips(mb, R, 1.5, -1.3, .5, 16); ch_grass(mb, R, [(R.uniform(-1.4, -1.15), R.uniform(-1.1, 1.1)) for _ in range(4)])
    return mb, [((-1.0, -L/2, 0), (1.0, L/2, zb+r*5.6)), ((1.38, -1.25, 0), (2.06, .95, .34))]
def forest_plank_stack(R):
    """Tavole segate: castelletto di travi a strati e assi lunghe appoggiate al cavalletto ad A."""
    mb = MB(); zt = 1.80; sawn = ('#DC9C5C', '#C9884C', '#E8AE6C', '#B87A44')
    with tint(mb, '#84522E'):
        for x in (-1.32, 1.32):
            for sg in (-1, 1): log(mb, R, (x, sg*.78, -.15), (x, -sg*.07, zt+.20), .075, .065, wob=.06)
            log(mb, R, (x, -.50, .62), (x, .50, .62), .055, wob=.06, seg=2)
        log(mb, R, (-1.60, 0, zt), (1.60, 0, zt), .095, .09, wob=.05)
    if C.lod < 2: [wrap(mb, x, 0, zt-.10, .11, 5) for x in (-1.32, 1.32)]
    th = .115
    for q in range(8):                                                                            # strati incrociati di travetti e assi
        z = th*(q+.5)
        if q % 2 == 0:
            for y in (-.42, .40):
                with tint(mb, '#A06838'): plank(mb, R, (-.30, y+R.uniform(-.03, .03), z), (2.15-q*.13, .13, th-.012))
        else:
            n = max(3, 9-q); w = (2.05-q*.15)/n
            for i in range(n):
                with tint(mb, R.choice(sawn)): plank(mb, R, (-.30-(n-1)*w/2+i*w, R.uniform(-.09, .09)-.02, z), (w-.022, 1.55-q*.05+R.uniform(-.08, .08), th-.012), Matrix.Rotation(R.uniform(-.02, .02), 4, 'Z'), long=1, bev=.012)
    for i, (x, y0_) in enumerate(((.12, -1.28), (.38, -1.42), (.66, -1.20), (.92, -1.36), (1.18, -1.18), (.50, -1.58), (.80, -1.55))):           # assi lunghe appoggiate
        a = Vector((x+R.uniform(-.04, .12), y0_, .03)); top = Vector((x-.42+R.uniform(-.06, .06), -.02 if i < 5 else -.16, zt+.20+R.uniform(-.1, .14) if i < 5 else 1.30+.2*(i-5))); d = (top-a).normalized()
        with tint(mb, R.choice(sawn)): lay(mb, R, a, top+(Vector((0, -.09, 0)) if i < 5 else Vector()), .24, .085, Vector((1, 0, 0)))
    for x in (-.75, -.35):
        with tint(mb, R.choice(sawn)): lay(mb, R, Vector((x, 1.30, .04)), Vector((x+.15, .10, zt+.14)), .21, .07, Vector((1, 0, 0)))
    chips(mb, R, .2, -1.3, .9, 40); mound(mb, R, -.9, -.9, .5, .35, .10); ch_grass(mb, R, [(sg*R.uniform(1.45, 1.7), R.uniform(-.9, .9)) for sg in (-1, 1) for _ in range(3)])
    return mb, [((-1.4, -.75, 0), (.75, .75, .92)), ((-1.42, -.55, 0), (-1.22, .55, 1.6)), ((1.22, -.55, 0), (1.42, .55, 1.6)), ((0, -1.1, 0), (1.15, -.4, .7))]
def forest_log_sled(R):
    """Slitta da tronchi: pattini curvi, pianale di assi, spalliera e legature di corda."""
    mb = MB(); wd, dk = '#B87C46', '#8A5830'
    for sg in (-1, 1):
        P_ = [(-1.30, .80), (-1.52, .74), (-1.66, .56), (-1.58, .33), (-1.36, .17), (-1.05, .085), (-.65, .07), (1.45, .07), (1.62, .12)]; y = sg*.55
        if C.lod == 2: P_ = P_[::2]
        with tint(mb, wd):
            for (xa, za), (xb, zb) in zip(P_, P_[1:]): a, b = Vector((xa, y, za)), Vector((xb, y, zb)); d = (b-a).normalized(); lay(mb, R, a-d*.025, b+d*.025, .12, .13, Vector((0, 1, 0)))
        with tint(mb, '#55524E'):                                                                 # lama di ferro sotto il pattino
            for (xa, za), (xb, zb) in zip(P_[2:], P_[3:]): a, b = Vector((xa, y, za)), Vector((xb, y, zb)); d = (b-a).normalized(); n = d.cross(Vector((0, 1, 0))); n = n if n.z < 0 else -n; lay(mb, R, a+n*.075-d*.02, b+n*.075+d*.02, .085, .022, Vector((0, 1, 0)), .004)
        with tint(mb, dk):
            for x in (-.85, .05, .95): plank(mb, R, (x, y, .22), (.11, .11, .22), long=2)
            log(mb, R, (-1.02, y, .38), (1.42, y, .38), .065, .065, wob=.05)
            log(mb, R, (1.22, y, .35), (1.34, sg*.56, 1.18), .065, .055, wob=.06); log(mb, R, (.92, y, .38), (1.26, y, .88), .045, wob=.06, seg=2)
    with tint(mb, dk):
        for x in (-.85, .05, .95): log(mb, R, (x, -.68, .345), (x, .68, .345), .058, wob=.06)
        log(mb, R, (-1.48, -.66, .62), (-1.48, .66, .62), .05, wob=.05)
        for z, x in ((.74, 1.285), (1.04, 1.325)): log(mb, R, (x, -.68, z), (x, .68, z), .055, wob=.06)
        for y in (-.20, .20): log(mb, R, (1.285, y, .74), (1.325, y, 1.04), .035, wob=.05, seg=1)
    for i in range(5):
        with tint(mb, R.choice(('#C68C52', '#B07A44', '#D29A5E'))): plank(mb, R, (.05+R.uniform(-.06, .06), -.40+i*.20, .46), (2.05, .175, .055), Matrix.Rotation(R.uniform(-.01, .01), 4, 'Z'))
    for x in (-.55, .60): cord(mb, [Vector(p) for p in ((x, -.57, .36), (x, -.51, .505), (x+.03, -.2, .50), (x, .2, .505), (x+.03, .51, .505), (x, .57, .36))], .026)
    for sg in (-1, 1):
        cord(mb, sag((-1.50, sg*.55, .66), (-2.15, sg*.12, .04), .08), .022)
        if C.lod == 0: [wrap(mb, x, sg*.55, z, .085, 3) for x, z in ((1.30, .80), (-.85, .30), (.95, .30))]
    cord(mb, [Vector((-2.15+.10*math.sin(a*2), .12*math.cos(a), .035)) for a in (math.pi*i/6 for i in range(7))], .022); rope_coil(mb, R, .25, .06, .49, .19, 3)
    return mb, [((-1.68, -.62, 0), (1.5, .62, .49)), ((1.18, -.68, .49), (1.4, .68, 1.15))]
def ch_saw(mb, R, x, y, z0, z1, wt, wb):
    """Segone appeso in verticale: lama a trapezio coi denti lunghi verso sinistra, dorso liscio e manici di legno."""
    k = L3(17, 9, 4); left = []
    for i in range(k):
        a, b = i/k, (i+1)/k; l = lambda t: -lerp(wb, wt, t)/2
        left += [(l(a), lerp(z0, z1, a)), (l(a)-.075, lerp(z0, z1, a+(b-a)*.25))]
    P_ = left+[(-wt/2, z1), (wt/2, z1), (wb/2+.02, (z0+z1)/2), (wb/2, z0)]
    with put(mb, x, y, 0):
        steel(mb, P_[::-1], .022, '#AEB8C2', .82); steel(mb, [(-.02, z0+.08), (.035, z0+.08), (wt*.3, z1-.08), (-.02, z1-.08)], .03, '#7E8894', .9)
        for z, w_ in ((z1, wt), (z0, wb)):
            with tint(mb, '#A86E3C'): log(mb, R, (-w_/2-.10, 0, z+.025), (w_/2+.08, 0, z+.025), .048, .048, wob=.06, seg=2)
            if z == z1:
                with tint(mb, '#A86E3C'): log(mb, R, (-w_/2-.06, 0, z+.02), (-w_/2-.12, 0, z+.30), .040, .046, wob=.08, seg=2)
        if C.lod < 2: [log_iron(mb, R, (dx, -.03, z1-.05), (dx, .03, z1-.05)) for dx in (-.06, .08)]
def forest_saw_rack(R):
    """Rastrelliera degli attrezzi: due scuri da abbattimento e due segoni appesi alla traversa."""
    mb = MB(); zb = 1.82; wd = '#92602E'
    with tint(mb, wd):
        for x in (-1.40, .02, 1.40):
            log(mb, R, (x, .10, -.2), (x, .08, zb+.18), .075, .065, wob=.06)
            for sg in (-1, 1): log(mb, R, (x, .08+sg*.48, 0), (x, .09, .48), .048, .040, wob=.06, seg=2)
            log(mb, R, (x, -.46, .045), (x, .62, .045), .058, wob=.05, seg=2)
        log(mb, R, (-1.66, .02, zb), (1.66, .02, zb), .082, .082, wob=.04)
        log(mb, R, (-1.40, .16, .72), (1.40, .16, .72), .052, wob=.04)
    if C.lod < 2: [wrap(mb, x, .06, zb-.11, .09, 4) for x in (-1.40, .02, 1.40)]
    for x, sg in ((-1.02, -1), (-.42, 1)):
        with tint(mb, '#B8804A'): root(mb, R, [Vector((x-sg*.04, -.13, .46)), Vector((x+sg*.03, -.12, .66)), Vector((x-sg*.015, -.10, 1.22)), Vector((x, -.10, 1.74)), Vector((x, -.10, 2.06))], .037, .032, '#B8804A', .15)
        with put(mb, x, -.12, 1.94):
            steel(mb, [(sg*q[0], q[1]) for q in ((-.085, -.075), (.06, -.070), (.17, -.11), (.30, -.21), (.335, -.02), (.29, .165), (.16, .085), (-.085, .075))][::sg], .085, '#6C747E', .8)
            steel(mb, [(sg*q[0], q[1]) for q in ((.265, -.185), (.33, -.215), (.375, -.02), (.32, .17), (.265, .15), (.30, -.02))][::sg], .040, '#D4DCE2', .9)
        with tint(mb, wd): log(mb, R, (x-.09, .0, 1.80), (x-.09, -.19, 1.83), .022, seg=1); log(mb, R, (x+.09, .0, 1.80), (x+.09, -.19, 1.83), .022, seg=1)
    for x in (.56, 1.08):
        with put(mb, 0, 0, 0): ch_saw(mb, R, x, -.12, .32, 1.90, .27, .17)
        with tint(mb, wd): log(mb, R, (x+.02, .02, 1.82), (x+.02, -.20, 1.86), .026, seg=1)
    chips(mb, R, -.7, -.3, .5, 14); ch_grass(mb, R, [(x+R.uniform(-.2, .2), R.uniform(.2, .6)) for x in (-1.4, 0, 1.4)])
    return mb, [((-1.66, -.2, 0), (1.66, .2, 2.0))]
def ch_seeded(fn, seed):
    """Seme fisso: il pezzo non cambia quando nel catalogo se ne aggiungono altri prima."""
    return lambda R: fn(random.Random(seed))
CEDAR_HOMES = {n_: ch_seeded(f_, 7100+k_*13) for k_, (n_, f_) in enumerate((("forest_long_house", forest_long_house), ("forest_root_hut", forest_root_hut), ("forest_a_frame_hut", forest_a_frame_hut), ("forest_stilt_hut", forest_stilt_hut), ("forest_log_stack", forest_log_stack), ("forest_log_cradle", forest_log_cradle), ("forest_plank_stack", forest_plank_stack), ("forest_log_sled", forest_log_sled), ("forest_saw_rack", forest_saw_rack)))}
