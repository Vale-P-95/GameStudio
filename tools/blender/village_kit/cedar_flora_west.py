# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
FLORA_WEST = {}
# flora bassa del sottobosco (tavola dettagli 4): digitale, cavolo di palude, lastre di corteccia, zenzero selvatico. Niente collisione. Prefisso fw_.
def fw_add(mb, vs, fs, cs, col):
    """Facce nella superficie delle foglie (doppia faccia, colori dei vertici, senza contorno); cs = chiaroscuro per vertice."""
    o = getattr(mb, 't', None); mb.t = None; c = hx(col) if isinstance(col, str) else col
    mb.add(vs, fs, [uv(PLASTER, .5, .5)]*len(vs), [tuple(min(1., z*q) for z in c) for q in cs], mat=2); mb.t = o
def fw_stem(mb, P_, r0, r1, col, n=4):
    """Stelo sottile lungo i punti P_."""
    P_ = [Vector(p) for p in P_]; m = len(P_)-1; vs, cs = [], []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); r = lerp(r0, r1, i/m)
        for k in range(n): a = 6.2832*k/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r); cs.append(.85+.3*math.cos(a-1))
    fw_add(mb, vs, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m) for k in range(n)], cs, col)
def fw_blade_leaf(mb, R, base, az, L, W, e0, e1, col, vein, shape, cup=.22, veins=5, wave=.04, res=(7, 2)):
    """Foglia larga: nervatura che parte con elevazione e0 e finisce con e1 (gradi), lamina a coppa, nervature in rilievo. Torna la punta."""
    d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0)); m, k = L3(res[0], 5, 3), L3(res[1], 2, 1); P_, N_ = [Vector(base)], []
    for i in range(m+1):
        e = math.radians(lerp(e0, e1, (i/m)**1.3)); N_.append(d*-math.sin(e)+Vector((0, 0, math.cos(e))))
        if i < m: P_.append(P_[-1]+(d*math.cos(e)+Vector((0, 0, math.sin(e))))*(L/m))
    ph = R.uniform(0, 6.28)
    def at(t, s, off=0.):
        x = min(t*m, m-1e-4); i = int(x); u = x-i; p = P_[i].lerp(P_[i+1], u); n = N_[i].lerp(N_[i+1], u); w = W/2*shape(t)
        return p+side*(s*w)+n*(cup*w*abs(s)**1.6+wave*W*math.sin(11*t+ph+2*s)*abs(s)+off)
    vs, cs = [], []
    for i in range(m+1):
        for j in range(-k, k+1): t = i/m; s = j/k; vs.append(at(t, s)); cs.append((.72+.34*min(1, t*1.6))*(1.14 if j == 0 else 1.-.10*(s < 0))*(1.+.07*R.uniform(-1, 1)))
    w_ = 2*k+1
    fw_add(mb, vs, [(i*w_+j, i*w_+j+1, (i+1)*w_+j+1, (i+1)*w_+j) for i in range(m) for j in range(w_-1)], cs, col)
    if C.lod == 2: return at(1, 0)
    def rib(path, wd):
        V = []
        for q, (t, s) in enumerate(path):
            p = at(t, s, .006); h = side*(wd*(1-.75*q/(len(path)-1))); V += [p-h, p+h]
        fw_add(mb, V, [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(len(path)-1)], [1.]*len(V), vein)
    rib([(t, 0) for t in (.02, .25, .5, .72, .9)], W*.028)
    for q in range(L3(veins, veins-2, 0)):
        t = .14+.60*q/max(1, veins-1)
        for sg in (-1, 1): rib([(t, 0), (t+.10, sg*.42), (t+.22, sg*.80)], W*.014)
    return at(1, 0)
def fw_ground(mb, R, rx, ry, moss=10, needles=90, stones=4, h=.035, front=True):
    """Zolla bassa: terra bruna, aghi rossi caduti, cuscini di muschio, sassolini e fili d'erba."""
    mound(mb, R, 0, 0, rx, ry, h, '#7A4A30')
    for _ in range(L3(needles, needles//2, needles//6)):
        a, q = R.uniform(0, 6.28), math.sqrt(R.random())*1.04; p = Vector((math.cos(a)*rx*q, math.sin(a)*ry*q, h*max(0, 1-q*q)+.008)); b = R.uniform(0, 6.28)
        lam(mb, p, Vector((math.cos(b), math.sin(b), .02)), R.uniform(.05, .10), .009*L3(1, 1.5, 2.4), hx(R.choice(('#A85A32', '#C0703C', '#8A4628', '#B08048'))), R.uniform(.8, 1.1))
    for _ in range(L3(moss, moss//2+1, moss//4)):
        a = R.uniform(0, 6.28); q = R.uniform(.45, .92); cushion(mb, R, Vector((math.cos(a)*rx*q, math.sin(a)*ry*q, h*(1-q*q)*.8)), R.uniform(.05, .095), R.choice(MOSS))
    for i in range(L3(stones, stones, 1)):
        a = R.uniform(0, 6.28); q = R.uniform(.7, 1.); s = R.uniform(.05, .10)
        with tint(mb, R.choice(('#8C8A86', '#77706A', '#9A948A'))), put(mb, math.cos(a)*rx*q, math.sin(a)*ry*q, -.01): hb_rock(mb, R, (0, 0, s*.18), (s, s*.8, s*.55), '#8C8A86', R.uniform(0, 180), p=2.6, n=L3(6, 5, 4), m=L3(3, 3, 2))
    for _ in range(L3(8, 4, 1)):
        a = R.uniform(0, 6.28); q = R.uniform(.6, .98)
        for _ in range(L3(6, 3, 2)): blade(mb, R, (math.cos(a)*rx*q+R.gauss(0, .02), math.sin(a)*ry*q+R.gauss(0, .02), -.01), R.uniform(.05, .12), L3(.014, .025, .05), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
# ---------- digitale
def fw_bell(mb, R, p, az, L, r, col):
    """Campanella appesa: tubo che si allarga verso la bocca, labbro chiaro e macchie scure."""
    d = Vector((math.cos(az), math.sin(az), 0)); ax = (d*.55+Vector((0, 0, -.83))).normalized(); s_ = ax.orthogonal().normalized(); t = ax.cross(s_); n = L3(7, 6, 4)
    prof = ((0., .22, .62), (.28, .72, .82), (.70, .88, 1.0), (1.0, 1.18, 1.0))[::1] if C.lod < 2 else ((0., .25, .7), (1., 1.1, 1.))
    vs, cs = [], []
    for u, q, c in prof:
        for k in range(n): a = 6.2832*k/n; vs.append(p+ax*(L*u)+(s_*math.cos(a)+t*math.sin(a))*r*q); cs.append(c*(1.+.16*math.cos(a)))
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(prof)-1) for k in range(n)]
    fw_add(mb, vs, F, cs, col)
    if C.lod == 2: return
    lip = vs[-n:]; c = p+ax*(L*1.10); V = list(lip)+[c+(q-c)*.78 for q in lip]
    fw_add(mb, V, [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)], [1.]*(2*n), '#EAC4DC')
    if C.lod == 0:
        out = (d*.8+Vector((0, 0, .6))).normalized()
        for _ in range(2):
            q = p+ax*(L*R.uniform(.55, .92))+out*r*1.08+Vector((R.gauss(0, r*.3), R.gauss(0, r*.3), 0)); e = r*.14
            fw_add(mb, [q+s_*e, q+t*e, q-s_*e, q-t*e], [(0, 1, 2, 3)], [1.]*4, '#5E1E50')
def fw_spike(mb, R, x, y, H, bend, az, bells):
    """Spiga di digitale: stelo, campanelle che rimpiccioliscono salendo e boccioli in punta."""
    d = Vector((math.cos(az), math.sin(az), 0)); at = lambda t: Vector((x, y, 0))+d*bend*t*t+Vector((0, 0, H*t))
    fw_stem(mb, [at(i/6) for i in range(7)], .016, .005, '#6E8A3A', L3(5, 4, 3))
    K = L3(bells, bells*2//3, bells//3); a = R.uniform(0, 6.28)
    for i in range(K):
        t = .44+.40*i/max(1, K-1); a += 2.4; aa = -math.pi/2+1.9*math.sin(a); g = 1-.52*i/max(1, K-1); out = Vector((math.cos(aa), math.sin(aa), 0))
        p = at(t)+out*.050*g+Vector((0, 0, .012)); 
        if C.lod < 2: fw_stem(mb, [at(t-.008), at(t)+out*.03*g+Vector((0, 0, .025)), p], .005, .004, '#6E8A3A', 3)
        fw_bell(mb, R, p, aa, .125*g*H**.3*L3(1, 1.15, 1.4), .037*g*L3(1, 1.15, 1.5), R.choice(('#B458A8', '#A84C9C', '#C46AB8', '#9C54AC')))
    for i in range(L3(11, 7, 3)):
        t = .86+.14*i/L3(10, 6, 2); a = i*2.4; out = Vector((math.cos(a), math.sin(a), 0)); g = 1-.6*(t-.86)/.14; p = at(min(1, t))+out*.022*g
        lam(mb, p, out*.4+Vector((0, 0, -.5 if t < .93 else .7)), .055*g, .017*g, hx('#B86AA8' if t < .91 else '#8AA04A'), 1.05)
def forest_foxglove(R):
    """Ciuffo di digitali: tre spighe a campanelle viola-rosa sopra una rosetta di foglie pelose. Alto 1,2 m."""
    mb = MB(); fw_ground(mb, R, .44, .38, moss=6, needles=45, stones=2)
    for x, y, H, bend, az, k in ((.0, .03, 1.20, .03, 0., 10), (-.17, .06, .88, .09, 2.9, 6), (.18, -.02, .70, .10, -.1, 5)): fw_spike(mb, R, x, y, H, bend, az, k)
    shape = lambda t: max(.04, math.sin(math.pi*min(1, t*.90+.07))**.8)
    for i in range(L3(12, 10, 7)):
        a = i*2.4+R.uniform(-.2, .2); inner = i % 3 == 2; q = .05
        fw_blade_leaf(mb, R, (math.cos(a)*q, math.sin(a)*q, .02), a, R.uniform(.24, .30) if inner else R.uniform(.34, .44), R.uniform(.12, .16), 66 if inner else 40, 6 if inner else -22,
                      R.choice(('#76964A', '#688A40', '#84A254')), '#AFC07A', shape, veins=3, wave=.06)
    cp_seed(mb); return mb, []
# ---------- cavolo di palude
def fw_spathe(mb, R, c, az, h, r):
    """Spata bordeaux: cappuccio avvolto, aperto verso az, con la punta che si piega in avanti e lo spadice dentro."""
    d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0)); n, m = L3(14, 11, 7), L3(9, 7, 4); c = Vector(c)
    def P_(u, v, k=1.):
        a = math.pi+(u-.5)*2*math.pi*(.88-.42*math.sin(math.pi*min(1, v*1.05))**1.5); rr = r*k*(.42+.72*math.sin(math.pi*min(1, v*.78+.08)))*(1-v**5*.90)
        fwd = r*1.5*max(0, v-.55)**1.6*2.6; back = math.cos(a)
        return c+d*(back*rr+fwd)+side*(math.sin(a)*rr)+Vector((0, 0, h*v*(1-.10*v*v)*(1-.20*abs(u-.5)*2*v)))
    for k, col, q0 in ((1., '#7E2A3C', .78), (.90, '#B0586A', .62)):
        vs = [P_(i/n, j/m, k) for j in range(m+1) for i in range(n+1)]
        cs = [(q0+.34*j/m)*(1.+.22*(i % 3 == 0))*(1.6 if i in (0, n) else 1.) for j in range(m+1) for i in range(n+1)]
        fw_add(mb, vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], cs, col)
    fw_stem(mb, [c+Vector((0, 0, .02)), c+d*.01+Vector((0, 0, h*.28)), c+d*.02+Vector((0, 0, h*.44))], r*.2, r*.24, '#C9A64A', L3(7, 5, 4))
    fw_stem(mb, [c+d*.02+Vector((0, 0, h*.44)), c+d*.022+Vector((0, 0, h*.51))], r*.24, .004, '#C9A64A', L3(7, 5, 4))
def forest_skunk_cabbage(R):
    """Cavolo di palude: cespo di grandi foglie lucide, spata bordeaux davanti e una pozza d'acqua al piede. Alto 0,8 m."""
    mb = MB(); fw_ground(mb, R, .66, .56, moss=10, needles=40, stones=4, h=.05)
    shape = lambda t: max(.10 if t < .5 else .04, math.sin(math.pi*min(1, t**1.45*.96+.02))**.62) if t < .999 else .05
    for a, L, W, e0, e1, col in ((92, .80, .48, 88, 60, '#6FA030'), (40, .70, .44, 76, 26, '#5E9230'), (142, .72, .45, 76, 30, '#679A2C'), (0, .64, .38, 58, 0, '#76A634'),
                                 (184, .66, .40, 62, 4, '#5C8E2E'), (226, .52, .32, 52, -10, '#83B03A'), (330, .48, .30, 48, -6, '#6C9E30'),
                                 (66, .60, .36, 84, 52, '#85B23C'), (120, .56, .34, 84, 50, '#7CAA36'), (10, .44, .28, 74, 34, '#94BC44')):
        z = math.radians(a+R.uniform(-6, 6)); fw_blade_leaf(mb, R, (math.cos(z)*.05, .06+math.sin(z)*.05, .02), z, L, W, e0, e1, col, '#B8D46A', shape, cup=.30, veins=5, wave=.035, res=(8, 3))
    fw_spathe(mb, R, (-.14, -.25, .03), math.radians(-70), .40, .125)
    n = L3(20, 14, 8)                                                                             # la pozza, davanti a destra
    ring = lambda k, z: [Vector((.34+math.cos(6.2832*i/n)*.23*k*(1+.12*math.sin(3*6.2832*i/n)), -.34+math.sin(6.2832*i/n)*.15*k, z)) for i in range(n)]
    fw_add(mb, ring(1., .052)+ring(.55, .055), [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n, 2*n))], [.8]*n+[1.15]*n, '#5E94A8')
    if C.lod < 2:
        for k, a0 in ((.72, .4), (.40, 3.4)): P_ = ring(k, .058); fw_stem(mb, [P_[(i+int(a0*3)) % n] for i in range(n//3)], .004, .003, '#C4E4E8', 3)
        for i in range(6):
            a = 6.2832*i/6+R.uniform(-.2, .2); s = R.uniform(.05, .09)
            with tint(mb, R.choice(('#8C8A86', '#8A6A50', '#9A948A'))): hb_rock(mb, R, (.34+math.cos(a)*.26, -.34+math.sin(a)*.17, .03), (s, s*.8, s*.6), '#8C8A86', R.uniform(0, 180), p=2.6, n=L3(6, 5, 4), m=L3(3, 3, 2))
    cp_seed(mb); return mb, []
# ---------- lastre di corteccia
def fw_slab(mb, R, a, b, w, th=.045, roll=0., arch=.05):
    """Lastra di corteccia di cedro da a a b: dorso a solchi lungo la fibra, pancia liscia piu' chiara, capi strappati."""
    a, b = Vector(a), Vector(b); ax = (b-a).normalized(); L = (b-a).length; s_ = ax.cross(Vector((0, 0, 1))).normalized(); up = s_.cross(ax)
    s2 = s_*math.cos(roll)+up*math.sin(roll); up = up*math.cos(roll)-s_*math.sin(roll); m, n = (L3(6, 4, 2), L3(8, 6, 3)) if w > .12 else (L3(2, 2, 1), L3(4, 3, 2)); sd = R.uniform(0, 90)
    jag = [[R.uniform(-.07, .07)*(1 if C.lod < 2 else .4) for _ in range(n+1)] for _ in (0, 1)]; wk = [R.uniform(.82, 1.12) for _ in range(m+1)]
    ridge = [(.022 if j % 2 else -.006)*R.uniform(.5, 1.4) for j in range(n+1)]
    def P_(i, j, top):
        t = i/m; s = j/n-.5; l = L*t+(jag[0][j]*(1-t*4) if t < .25 else 0)+(jag[1][j]*(t*4-3) if t > .75 else 0)
        z = arch*(1-4*s*s)+.012*n3((l*3, j*1.7, sd), 1.)+(th/2+(ridge[j]*(1+.7*n3((l*4, j*3.1, sd), 1.)) if C.lod < 2 else 0) if top else -th/2)
        return a+ax*l+s2*(s*w*wk[i]+.012*n3((l*3.5, j, sd+7), 1.))+up*z
    o = getattr(mb, 't', None); mb.t = None; red = hx(R.choice(('#B0603A', '#9C5030', '#B96C40', '#A45634'))); pale = hx('#D08A56'); W_ = n+1
    for top in (1, 0):
        vs = [P_(i, j, top) for i in range(m+1) for j in range(n+1)]; F = [(i*W_+j, i*W_+j+1, (i+1)*W_+j+1, (i+1)*W_+j) for i in range(m) for j in range(n)]
        if not top: F = [f[::-1] for f in F]
        cs = [tuple(min(1, q*((1.20 if j % 2 else .62) if top else .9)*(1+.14*n3((i*1.3, j*2.1, sd), 1.))) for q in (red if top else pale)) for i in range(m+1) for j in range(n+1)]
        mb.add(vs, F, [uv(CLEAN, tri_wave(i*L/m/1.6), .08+.84*j/n) for i in range(m+1) for j in range(n+1)], cs, smooth=False)
    edge = [(i, 0) for i in range(m+1)]+[(m, j) for j in range(1, n+1)]+[(i, n) for i in range(m-1, -1, -1)]+[(0, j) for j in range(n-1, 0, -1)]
    for k, (i, j) in enumerate(edge):
        i2, j2 = edge[(k+1) % len(edge)]; end = i == i2
        col = tuple(min(1, q) for q in (pale if end else tuple(z*.7 for z in red)))
        mb.add([P_(i, j, 1), P_(i2, j2, 1), P_(i2, j2, 0), P_(i, j, 0)], [(0, 1, 2, 3)], [uv(CLEAN, .1, .2), uv(CLEAN, .2, .2), uv(CLEAN, .2, .3), uv(CLEAN, .1, .3)], [col]*4, smooth=False)
    mb.t = o
def forest_bark_slabs(R):
    """Mucchio di lastre di corteccia rossa di cedro appoggiate l'una sull'altra, largo 1,6 m."""
    mb = MB(); fw_ground(mb, R, .78, .52, moss=7, needles=90, stones=2)
    for a, b, w, roll in (((-.70, .16, .06), (.18, .30, .07), .24, .0), ((-.10, .22, .07), (.76, .10, .06), .22, .08), ((-.66, -.10, .08), (.10, .06, .12), .22, -.1),
                          ((.02, -.02, .13), (.70, -.12, .07), .20, .1), ((-.52, .20, .15), (.30, .10, .22), .22, .12),
                          ((-.62, -.20, .07), (.02, .14, .39), .23, -.14), ((-.24, -.34, .06), (.22, .16, .43), .25, .05), ((.14, -.38, .06), (.50, .12, .34), .21, .16),
                          ((-.50, .12, .23), (.14, .24, .34), .18, -.06)):
        fw_slab(mb, R, a, b, w, roll=roll)
    for x, y, a, l in ((-.60, -.38, 25, .24), (.52, -.34, -40, .22), (.68, -.18, 12, .18), (-.30, -.46, 70, .15)):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))*l/2; p = Vector((x, y, .05))
        fw_slab(mb, R, p-d, p+d+Vector((0, 0, .015)), .09, th=.025, arch=.012)
    cp_seed(mb); return mb, []
# ---------- zenzero selvatico
def fw_heart(mb, R, p, az, s, tilt, col):
    """Foglia a cuore: lo stelo entra nell'incavo, punta verso az; macchia e nervature rosse."""
    d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0)); f = d*math.cos(tilt)+Vector((0, 0, math.sin(tilt))); up = Vector((0, 0, 1))*math.cos(tilt)-d*math.sin(tilt); p = Vector(p)
    pts = ((0., 0.), (-.20, .16), (-.25, .36), (-.13, .52), (.10, .57), (.36, .52), (.60, .38), (.82, .18), (1.0, 0.))
    if C.lod: pts = pts[::2]
    O = [(u, v) for u, v in pts]+[(u, -v) for u, v in pts[-2:0:-1]]; n = len(O); c = (.22, 0.)
    def at(u, v, off=0.): return p+f*(u*s)+side*(v*s*.95)+up*(s*(.24*v*v+.05*math.sin(9*v)*abs(v)-.16*max(0, u-.3)**2+.03*(u < .1 and abs(v) < .1))+off)
    mid = [(lerp(c[0], u, .55), v*.55) for u, v in O]
    vs = [at(*c)]+[at(*q) for q in mid]+[at(*q) for q in O]; g = hx(col); cs = [.95]+[1.02+.05*(i % 2) for i in range(n)]+[1.12 if i % 2 else .94 for i in range(n)]
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)]
    fw_add(mb, vs, F, cs, g)
    if C.lod == 2: return
    st = (.06, 0.)
    star = [at(*st, off=.004)]
    for i in range(12): a = 6.2832*i/12; k = .17 if i % 2 == 0 else .13; star.append(at(st[0]+.05+math.cos(a)*k*(1.2 if math.cos(a) > 0 else .7), math.sin(a)*k, off=.004))
    fw_add(mb, star, [(0, 1+i, 1+(i+1) % 12) for i in range(12)], [.8]+[1.15]*12, '#6E4430')
    for u, v in ((.86, 0), (.56, .34), (.56, -.34), (.14, .44), (.14, -.44), (-.12, .24), (-.12, -.24))[:L3(7, 5, 0)]:
        a, m, b = at(*st, off=.007), at(lerp(st[0], u, .55), v*.48, off=.009), at(u, v, off=.006); w = side*s*.010
        fw_add(mb, [a-w, a+w, m+w*.6, m-w*.6, b], [(0, 1, 2, 3), (3, 2, 4)], [1.]*5, '#9A5A44')
def forest_wild_ginger(R):
    """Zenzero selvatico: cuscino di foglie a cuore con venature rosse su steli sottili e due fiori bruni a terra. Alto 0,4 m."""
    mb = MB(); fw_ground(mb, R, .40, .36, moss=7, needles=50, stones=2, h=.03)
    K = L3(19, 15, 9)
    for i in range(K):
        a = i*2.4+R.uniform(-.25, .25); t = (i+.5)/K; q = .04+.25*math.sqrt(t); H = lerp(.35, .10, t**1.2)*R.uniform(.9, 1.08); d = Vector((math.cos(a), math.sin(a), 0)); b = d*.03*R.random()+Vector((0, 0, .01)); p = d*q+Vector((0, 0, H))
        fw_stem(mb, [b, b.lerp(p, .45)+Vector((0, 0, H*.24))-d*.02, p], .006, .004, R.choice(('#7E8A3C', '#8A6A3A')), 3)
        fw_heart(mb, R, p, a+R.uniform(-.35, .35), R.uniform(.11, .15)*(1.0 if i > 2 else .8)*L3(1, 1.08, 1.3), math.radians(lerp(34, -4, t)+R.uniform(-8, 10))*(1 if math.sin(a) < 0 else .5), R.choice(('#4C7C2C', '#5A8A30', '#436E2A', '#689634')))
    for x, y, az in ((-.04, -.29, -1.9), (.07, -.26, -.9)):
        d = Vector((math.cos(az), math.sin(az), 0)); p = Vector((x, y, .10))
        fw_stem(mb, [(x*.4, y*.4, .01), Vector((x, y, .12))-d*.05, p], .006, .005, '#8A4A3A', 3)
        fw_bell(mb, R, p, az, .085, .028, '#8E3A34')
    cp_seed(mb); return mb, []
FLORA_WEST.update({"forest_foxglove": forest_foxglove, "forest_skunk_cabbage": forest_skunk_cabbage, "forest_bark_slabs": forest_bark_slabs, "forest_wild_ginger": forest_wild_ginger})
BARE.update(FLORA_WEST)                                                                            # la zolla e l'erba sono gia' nel pezzo


# Secondo giro dei nuclei a ovest (superfici condivise, arredi, rio, piattaforma, attrezzi e muri): caricati
# da qui, in coda a FLORA_WEST, cosi' build.py non cambia e i semi dei pezzi di prima restano gli stessi.
for part_ in ("cedar_herb_extra.py", "cedar_cascade.py", "cedar_platform.py", "cedar_wall_tools.py", "cedar_bridge.py", "cedar_wall_planks.py", "cedar_wall_door.py", "cedar_wall_window.py", "cedar_wall_palisade.py", "cedar_wall_roof.py"):
    exec(compile(open(f"{HERE}/{part_}").read(), part_, "exec"), globals())
for extra_ in (HERB_EXTRA, CASCADE, PLATFORM, WALL_TOOLS, BRIDGE, WPLANKS, WDOOR, WWINDOW, WPALISADE, WROOF):
    FLORA_WEST.update(extra_)
