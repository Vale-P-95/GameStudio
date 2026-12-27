# ---------- The Floe: accampamento dei cacciatori sul ghiaccio (concept 10-floe-costa)
# Osso, pelli scure cucite, legno scarso, neve azzurrata e ghiaccio celeste. Quota 0 = neve calpestata; il mare sta a -1,2 m sotto il bordo della banchisa.
BONE, HIDES, FWOOD, ICE_T, ICE_M, ICE_D = '#D9CDB2', ('#7E5A40', '#6B4C38', '#8E6A4A', '#5C4436'), '#7A5238', '#D8EEFB', '#62BEE2', '#17628E'
FSNOW = '#DCE8F4'; FROCK = ('#3F465C', '#4B546C', '#333A50')
SEPOLTI += ('floe_rock_tor', 'floe_serac_')   # coltre gia' chiusa da seal_snow: la fodera, tagliata sull'altra diagonale, ne bucava il dritto con triangoli bruni
M_ROCK, M_ICE = 5, 6                                                                                # superfici "ardesia" e "ghiaccio": nel gioco hanno i materiali di Material Maker
def slate(mb, f):
    """Tutto quello che f() aggiunge diventa ardesia: nel colore dei vertici R = chiaro e scuro, G = neve."""
    nf, nv = len(mb.f), len(mb.v); f(); C_ = mb.c[nv:]; mean = sum(sum(c) for c in C_)/max(1, 3*len(C_))
    mb.c[nv:] = [(min(1.6, max(.35, sum(c)/3/max(.01, mean))), 0., 0.) for c in C_]; mb.m[nf:] = [M_ROCK]*(len(mb.m)-nf)
def snow_blanket(mb, R, P_, thick, flip=False, edge=.50, sealed=False):
    """Coltre di neve spessa posata sulle facce che guardano in su: bordo tondo che sporge di poco."""
    NI, NJ = len(P_)-1, len(P_[0])-1
    def tilt(i, j):                                                                                # media delle celle vicine: coltri larghe, non schegge sparse
        a, b, c, d = max(0, i-1), min(NI, i+2), max(0, j-1), min(NJ, j+2); p, q, r, t = P_[a][c], P_[b][c], P_[b][d], P_[a][d]; n = (r-p).cross(t-q)
        if n.length < 1e-7: return 0
        m = (p+r)*.5; return (-n if flip else n).normalized().z+.14*n3((m.x*.55, m.y*.55, m.z*.55), 1.)
    W_ = {(i, j): tilt(i, j) for i in range(NI) for j in range(NJ)}
    near = lambda U, i, j: sum((i+a, j+b) in U for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    U = {q for q, v in W_.items() if v > edge}
    U = {q for q in U if near(U, *q) >= 2}
    for _ in range(2): U |= {q for q, v in W_.items() if v > edge-.22 and near(U, *q) >= 2}
    if not U: return
    V_, ix, cs = [], {}, []
    def vert(i, j):
        if (i, j) not in ix:
            around = [(i-a, j-b) for a in (0, 1) for b in (0, 1) if 0 <= i-a < NI and 0 <= j-b < NJ]; w = sum(q in U for q in around)/max(1, len(around)); p = P_[i][j]
            lift = .012+thick*(w**1.6)*(.75+.5*n3((p.x*1.3, p.y*1.3, p.z*1.3), 1.)); ix[(i, j)] = len(V_); V_.append(p+Vector((0, 0, lift))); k = .80+.24*w; cs.append((k*.97, k*1.0, min(1.14, k*1.07)))
        return ix[(i, j)]
    F = [tuple(vert(*q) for q in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))) for i, j in sorted(U)]
    if sealed: F = seal_snow(P_, V_, F, ix, cs)
    if flip: F = [f[::-1] for f in F]
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V_, F, [uv(PLASTER, tri_wave(v.x*.31), tri_wave(v.y*.31)) for v in V_], cs, smooth=True); mb.t = o
def catmull(P_, n):
    P_ = [Vector(p) for p in P_]; Q = []
    for i in range(n+1):
        t = i/n*(len(P_)-1); a = min(int(t), len(P_)-2); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]; Q.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    return Q
def bone(mb, R, P_, rad, col=BONE, seg=None, flat=1.):
    """Osso liscio lungo i punti P_, raggi rad interpolati; vena scura sotto, screpolature leggere, capi chiusi."""
    m = (len(P_)-1)*(seg or L3(4, 2, 1)); n = L3(9, 6, 4); Q = catmull(P_, m); vs, us, cs = [], [], []; s_ = None; sd = R.uniform(0, 90)
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_); k = i/m*(len(rad)-1); a = min(int(k), len(rad)-2); rr = lerp(rad[a], rad[a+1], k-a)
        for j in range(n+1): g = 2*math.pi*(j % n)/n; q = p+(s_*math.cos(g)+t*math.sin(g)*flat)*rr; vs.append(q); us.append(uv(PLASTER, tri_wave(i*.13), .1+.8*j/n)); cs.append((.82+.26*n3((q.x*1.3, q.y*1.3+sd, q.z*1.6), 1.))*(1.08 if (s_*math.cos(g)+t*math.sin(g)).z > -.2 else .74))
    F = [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(m) for j in range(n)]; e = m*(n+1); vs += [Q[0], Q[-1]]; us += [us[0]]*2; cs += [.9]*2
    with tint(mb, col): mb.add(vs, F+[(j+1, j, len(vs)-2) for j in range(n)]+[(e+j, e+j+1, len(vs)-1) for j in range(n)], us, cs, smooth=True)
def antler(mb, R, p, sg=1, s=1., rz=0):
    """Palco di corna: asta curva e quattro punte."""
    with put(mb, *p, rz, s=s):
        A = [(0, 0, 0), (sg*.18, -.02, .20), (sg*.36, .02, .46), (sg*.34, .06, .78)]; bone(mb, R, A, (.034, .030, .024, .008), '#C9B48C')
        for t, d in (((.12, -.01, .12), (.06, -.16, .16)), ((.24, 0, .30), (.02, -.20, .18)), ((.36, .02, .46), (.20, -.04, .22)), ((.36, .04, .60), (.16, .06, .18)))[:L3(4, 3, 1)]: q = Vector((sg*t[0], t[1], t[2])); d = Vector((sg*d[0], d[1], d[2])); bone(mb, R, [q, q+d*.5-Vector((0, 0, .03)), q+d], (.022, .017, .005), '#D6C6A2', seg=L3(3, 1, 1))
def snow_heap(mb, R, x, y, rx, ry, h, rz=0, z=-.03):
    """Cumulo di neve col bordo irregolare: chiaro in cima, azzurro al piede."""
    n, m = L3(18, 10, 6), L3(4, 2, 1); sd = R.uniform(0, 90); vs, us, cs = [Vector((0, 0, h))], [uv(PLASTER, .5, .5)], [(1.0, 1.02, 1.05)]
    for j in range(1, m+1):
        for i in range(n): a = 2*math.pi*i/n; t = j/m; k = t*(1+.30*n3((math.cos(a)*1.2, math.sin(a)*1.2, sd), 1.)); vs.append(Vector((math.cos(a)*rx*k, math.sin(a)*ry*k, h*(1-t**1.7)*(1+.3*n3((math.cos(a)*2, math.sin(a)*2, sd+t), 1.))))); us.append(uv(PLASTER, .5+.45*t*math.cos(a), .5+.45*t*math.sin(a))); cs.append((lerp(1.0, .66, t), lerp(1.02, .78, t), lerp(1.05, .98, t)))
    with put(mb, x, y, z, rz), tint(mb, FSNOW): mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs, smooth=True)
def snow_strip(mb, R, f, k, w=(.12, .28), h=.09):
    """Neve posata a lingue lungo una linea f(t) -> punto."""
    n = L3(k, k//2, max(2, k//5))
    for i in range(n): p = f((i+.5)/n); s_ = R.uniform(*w)*L3(1, 1.6, 3.); snow_heap(mb, R, p.x, p.y, s_*1.4, s_, h*R.uniform(.6, 1.3), R.uniform(-15, 15), p.z)
def f_rocks(mb, R, P_, s=(.18, .34), cap=.6):
    """Pietre attorno a una base, una parte con il cappuccio di neve."""
    for x, y in P_:
        a = R.uniform(*s)
        with put(mb, x, y, 0, R.uniform(0, 180)): slate(mb, lambda: boulder(mb, R, (0, 0, -.03), (a*1.45, a*1.2, a), rough=.12))
        if R.random() < cap and C.lod < 2: snow_heap(mb, R, x, y, a*.60, a*.52, a*.42, 0, a*.62)
def dead_grass(mb, R, x, y, k=9, s=1.):
    for _ in range(L3(k, k//2, 2)): blade(mb, R, (x+R.gauss(0, .10*s), y+R.gauss(0, .08*s), -.02), R.uniform(.16, .46)*s, L3(.02, .035, .08), R.uniform(.2, .9), R.uniform(0, 6.28), 1, R.uniform(.9, 1.15))
def skin_patch(mb, R, f, u, v, du, dv, col, lift=.03, sew=True):
    """Toppa cucita sopra la superficie f(u, v), con i punti di corda sul bordo."""
    n = L3(9, 7, 4); o = [R.uniform(.72, 1.12) for _ in range(n)]; e = .004
    def at(p, q, l): a, b, c = f(p, q), f(p+e, q), f(p, q+e); w = (b-a).cross(c-a); w = w.normalized() if w.length > 1e-9 else Vector((0, 0, 1)); w = w if w.dot(a-Vector((0, 0, .6))) > 0 else -w; return a+w*l
    P_ = [(u+du*o[i]*math.cos(2*math.pi*i/n), v+dv*o[i]*math.sin(2*math.pi*i/n)) for i in range(n)]; T = [at(p, q, lift) for p, q in P_]; c = at(u, v, lift*1.4); a = (T[1]-c).cross(T[2 % n]-c) if n > 2 else None; fl = (T[0]-c).cross(T[1]-c).dot(c-f(u, v)) < 0
    M = [at(lerp(u, p, .5), lerp(v, q, .5), lift*1.25) for p, q in P_]; F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)]
    with tint(mb, col): mb.add([c]+M+T, [g[::-1] for g in F] if fl else F, [uv(PLASTER, .5, .5)]+[uv(PLASTER, .5+k*math.cos(2*math.pi*i/n), .5+k*math.sin(2*math.pi*i/n)) for k in (.22, .42) for i in range(n)], [1.06]+[1.0]*n+[.62 if sew else .84]*n, smooth=not sew)
    if C.lod == 0 and sew:
        for i in range(n):
            for t in (.25, .75): p, q = lerp(P_[i][0], P_[(i+1) % n][0], t), lerp(P_[i][1], P_[(i+1) % n][1], t); a_, b_ = at(lerp(u, p, .86), lerp(v, q, .86), lift*1.5), at(lerp(u, p, 1.12), lerp(v, q, 1.12), .012); cord(mb, [a_, a_.lerp(b_, .5)+(a_-f(p, q)).normalized()*.012, b_], .008, '#CDB48A')
def snow_on(mb, R, f, k, us=(0, 1), vs=(.1, .8), du=(.02, .05), dv=(.05, .12), lift=.055, col=FSNOW):
    """Chiazze di neve (o muschio) che seguono la pendenza della superficie f(u, v)."""
    for _ in range(L3(k, k//2, k//4)):
        u, v = R.uniform(*us), R.uniform(*vs); q = L3(1, 1.4, 1.9)
        for j in range(L3(3, 1, 1)): skin_patch(mb, R, f, u+R.uniform(-1, 1)*du[1]*.8*(j > 0), min(.97, max(.02, v+R.uniform(-1, 1)*dv[1]*.7*(j > 0))), R.uniform(*du)*q*(1 if j == 0 else .6), R.uniform(*dv)*q*(1 if j == 0 else .6), col, lift*(1-.2*j), False)
def hide_door(mb, R, w=.85, h=1.45, col='#7A5238', frame=FWOOD):
    """Portello basso di tavole in un telaio di pali, con maniglia di corda. Muro a y = 0."""
    with tint(mb, frame): [log(mb, R, (sg*(w/2+.07), -.06, -.1), (sg*(w/2+.03), -.04, h+.06), .075, .065, wob=.12) for sg in (-1, 1)]; log(mb, R, (-w/2-.20, -.07, h+.06), (w/2+.20, -.07, h+.09), .075, wob=.12)
    k = L3(5, 4, 2)
    for i in range(k):
        with tint(mb, col): plank(mb, R, (lerp(-w/2, w/2, (i+.5)/k), -.02, h/2), (w/k-.012, .05, h), long=2)
    with tint(mb, frame): [plank(mb, R, (0, -.06, z), (w*.94, .04, .10), long=0) for z in (.28, h-.28)]
    if C.lod == 0: cord(mb, [Vector((w*.32, -.09, h*.5+.08)), Vector((w*.34, -.14, h*.5)), Vector((w*.32, -.09, h*.5-.08))], .014)
def fringe(mb, R, f, k, w, h, cols=HIDES):
    """Lembi di pelle irregolari che pendono lungo una linea f(t) -> (punto, direzione verso l'esterno)."""
    for i in range(L3(k, k//2, 0)):
        t = (i+R.uniform(.2, .8))/L3(k, k//2, 1); (p, o), (p2, _) = f(t), f(min(1, t+.004)); d = (p2-p).normalized(); W_, H_ = w*R.uniform(.7, 1.3)*L3(1, 1.8, 1), h*R.uniform(.55, 1.3); m = 4; e = R.uniform(.02, .07)
        A = [p+d*(W_*(q/m-.5))+o*.015 for q in range(m+1)]; B = [a+o*(e+.03*(q % 2))-Vector((0, 0, H_*(1 if q not in (0, m) else .70)*R.uniform(.80, 1.1))) for q, a in enumerate(A)]
        with tint(mb, R.choice(cols)):
            for sg in (1, -1): V_ = [v+o*.006*sg for v in A+B]; F = [(q, q+1, m+2+q, m+1+q) for q in range(m)]; ok = (V_[1]-V_[0]).cross(V_[m+1]-V_[0]).dot(o)*sg > 0; mb.add(V_, F if ok else [g[::-1] for g in F], [uv(PLASTER, .1+.2*(q % (m+1)), .2+.6*(q > m)) for q in range(2*m+2)], [.98]*(m+1)+[.66]*(m+1), smooth=False)
def hide_tent(kind):
    def go(R):
        """Tenda tonda di pelli, diametro 4,4 m, alta 3 m: parete a dieci lati su pali, tetto a cono con foro del fumo e corna in cima."""
        mb = MB(); N = 10; r0, r1, zw, zt, rt = 2.18, 1.96, 1.28, 2.72, .20; ph = math.pi/N-math.pi/2; c1, c2 = ('#7E5A40', '#8E6A4A') if kind == 'a' else ('#6B4C38', '#7E5E46')
        def ring(u, r, dip):                                                                       # decagono con le pelli che cedono fra un palo e l'altro
            k = u*N; i = int(k); t = k-i; a, b = (2*math.pi*(i+j)/N+ph for j in (0, 1)); x, y = lerp(math.cos(a), math.cos(b), t), lerp(math.sin(a), math.sin(b), t); q = 1-dip*math.sin(math.pi*t); return x*r*q, y*r*q
        def wall(u, v): x, y = ring(u, lerp(r0, r1, v), .035*math.sin(math.pi*v)); return Vector((x+.02*n3((u*40, v*3, 1), 1.), y+.02*n3((u*40, v*3, 5), 1.), lerp(-.08, zw, v)))
        def roof(u, v): x, y = ring(u, lerp(r1+.12, rt, max(0, v)**.92), .05*math.sin(math.pi*min(1, v*1.1))); return Vector((x, y, lerp(zw-.06, zt, v)-.10*math.sin(math.pi*v)+.02*n3((u*30, v*4, 9), 1.)))
        nu = N*L3(4, 2, 1); seam = lambda u: abs((u*N+.5) % 1-.5)
        with tint(mb, c1): sheet(mb, wall, nu, L3(5, 2, 1), PLASTER, lambda u, v: (.72+.30*v)*(.78 if seam(u) < .06 else 1)*(1+.16*n3((u*18, v*2.4, 2), 1.)), lambda u, v: (tri_wave(u*7), .1+.8*v))
        with tint(mb, c2): sheet(mb, roof, nu, L3(8, 4, 2), PLASTER, lambda u, v: (.80+.24*v)*(.76 if seam(u) < .06 else 1)*(1+.18*n3((u*18, v*3, 7), 1.)), lambda u, v: (tri_wave(u*7+.3), .1+.8*v))
        with tint(mb, FWOOD):
            for i in range(N):
                if C.lod == 2 and i % 2: continue
                p, q = roof(i/N, .02), roof(i/N, .985); d = (q-p).normalized(); log(mb, R, p.lerp(q, .86)+Vector((0, 0, .02)), q+d*R.uniform(.25, .50), .036, .024, wob=.1, seg=1)
        for j, z in ((0, zw-.05), (1, zw*.45)): cord(mb, [Vector((*ring(i/(N*2), lerp(r0, r1, z/zw)+.045, 0), z)) for i in range(N*2+1)], .024 if j == 0 else .018)
        for u in (i/N for i in range(N)):                                                          # tiranti dal bordo del tetto ai pesi di pietra
            if .72 < u < .80 or (C.lod and int(u*N) % 2) or C.lod == 2: continue
            a = roof(u, .02); b = a*1.0; b = Vector((a.x*1.38, a.y*1.38, .10)); cord(mb, [a, a.lerp(b, .5)-Vector((0, 0, .05)), b], .013)
        def eave(t): a = roof((.79+t*.92) % 1, .01); return a+Vector((0, 0, .02)), Vector((a.x, a.y, 0)).normalized()
        fringe(mb, R, eave, 30, .34, .30); fringe(mb, R, lambda t: (lambda a: (a, Vector((a.x, a.y, 0)).normalized()))(roof(t, .50)+Vector((0, 0, .02))), 22, .30, .20, (c1, c2))
        W_ = [(2.36*math.cos(t), 2.36*math.sin(t)) for t in (2*math.pi*(i+R.uniform(-.2, .2))/L3(24, 16, 8) for i in range(L3(24, 16, 8))) if not (math.sin(t) < -.92)]; f_rocks(mb, R, W_, (.17, .30), .45)
        yd = -(r0+r1)/2*math.cos(math.pi/N)-.04
        with put(mb, 0, yd, 0): hide_door(mb, R, .86, 1.18, '#8A5E3E' if kind == 'a' else '#4A6478')
        skin_patch(mb, R, roof, .75, .10, .055, .10, HIDES[2], .05); [skin_patch(mb, R, roof if j % 3 else wall, (.75+R.uniform(.10, .90)) % 1, R.uniform(.25, .60), R.uniform(.022, .042), R.uniform(.10, .18), R.choice(HIDES+('#9A7A58',))) for j in range(L3(9, 6, 0))]
        if kind == 'a': [antler(mb, R, (sg*.05, -.05, zt+.10), sg, .85) for sg in (-1, 1)]
        else: [bone(mb, R, [(sg*.02, 0, zt), (sg*.22, -.02, zt+.24), (sg*.20, 0, zt+.62)], (.05, .042, .012)) for sg in (-1, 1)]; wrap(mb, 0, 0, zt+.06, .17, 2, '#4A6A98')
        snow_on(mb, R, roof, 11, (0, 1), (.10, .72), (.016, .034), (.05, .11)); snow_strip(mb, R, lambda t: Vector((2.55*math.cos(6.28*t*.84-1.07), 2.55*math.sin(6.28*t*.84-1.07), -.04)), 13, (.26, .50), .16)
        with put(mb, 1.02, yd-.30, 0): lantern_stick(mb, R)
        return mb, [((-1.66, -1.98, -.1), (1.66, 1.98, 2.0)), ((-2.0, -1.45, -.1), (2.0, 1.45, 1.6))]
    return go
def lantern_stick(mb, R, h=1.55):
    with tint(mb, FWOOD): log(mb, R, (0, 0, -.2), (.03, 0, h), .042, .034, wob=.14); log(mb, R, (.03, 0, h-.06), (.26, -.05, h+.02), .024, wob=.1, seg=1)
    lantern(mb, R, .24, -.05, h-.16)
def bone_hall(R):
    """Casa lunga su centine d'osso di balena: pianta 6,4 x 9,6 m, alta 4 m, otto coppie di costole, vertebre in colmo, porta blu sul fronte."""
    mb = MB(); hw, Y, H = 2.95, 4.5, 3.25; arc = lambda t, o=0.: (math.cos(math.pi*t)*(hw+o)*(1-.10*math.sin(math.pi*t)), (H+o)*math.sin(math.pi*t)**.78)  # t 0..1 da destra a sinistra
    nb = 8; ys = [lerp(-Y+.10, Y-.10, i/(nb-1)) for i in range(nb)]
    def skin(u, v):
        y = lerp(-Y, Y, u); k = (y-ys[0])/(ys[1]-ys[0]); b = math.sin(math.pi*(k % 1)) if 0 <= k <= nb-1 else 0; x, z = arc(v, -.10-.13*b*(.5+.5*math.sin(math.pi*v))); return Vector((x+.03*n3((y*1.3, v*6, 1), 1.), y, z-.05+.03*n3((y*1.4, v*6, 4), 1.)))
    nu, nv = (nb-1)*L3(5, 2, 1), L3(26, 14, 8)
    with tint(mb, HIDES[0]): sheet(mb, skin, nu, nv, PLASTER, lambda u, v: (.62+.42*math.sin(math.pi*v)**.6)*(1+.22*n3((u*16, v*7, 3), 1.))*(.80 if abs((v*6) % 1-.5) > .46 else 1), lambda u, v: (tri_wave(u*5), tri_wave(v*3)), flip=False)
    for y in ys:                                                                                   # costole
        for sg in (-1, 1):
            j = R.uniform(-.05, .05); T = [.0, .10, .22, .34, .44, .515]; P_ = []
            for t in T: x, z = arc(t, .06); P_.append((sg*x, y+j*t*2+.05*sg*(t > .4), z-(.25 if t == 0 else 0)))
            P_.append((-sg*.26, y+.09*sg, H+.40)); P_.append((-sg*.24, y+.10*sg, H+.66)); bone(mb, R, P_, (.150, .160, .150, .135, .12, .11, .10, .115))
            if C.lod < 2: x, z = arc(.05, .10); [cord(mb, [Vector((sg*x+math.cos(a)*.20, y+math.sin(a)*.19, .55+q*.05)) for a in (6.28*k/8 for k in range(9))], .020) for q in range(L3(3, 1, 0))]
        wrap(mb, 0, y, H+.16, .19, 3)
    for i in range(L3(15, 8, 4)):                                                                  # vertebre sul colmo
        y = lerp(-Y-.10, Y+.10, i/(L3(15, 8, 4)-1)); s_ = R.uniform(.9, 1.1)
        with put(mb, 0, y, H+.02, R.uniform(-8, 8), s=s_), tint(mb, BONE):
            with put(mb, 0, -.15, .06, 0, -90): lathe(mb, [(0, 0, .8), (.15, 0, .9), (.12, .13, .8), (.155, .28, 1.0), (0, .30, .95)], PLASTER, n=L3(9, 6, 5))
            if C.lod < 2: bone(mb, R, [(0, 0, .16), (0, .03, .34), (0, .10, .52)], (.075, .05, .035), flat=.6)
    for sg, y in ((-1, -Y), (1, Y)):                                                               # testate di pelle tesa su pali
        n = L3(14, 10, 6); g = lambda u, v, sg=sg, y=y: (lambda xz: Vector((xz[0]*1.0, y+sg*(.03+.05*math.sin(math.pi*v)*math.sin(5*math.pi*u)), xz[1]*v-.05)))(arc(1-u if sg < 0 else u, -.08))
        with tint(mb, HIDES[1]): sheet(mb, g, n, L3(5, 3, 2), PLASTER, lambda u, v: (.66+.34*v)*(1+.24*n3((u*8, v*3, sg), 1.)), lambda u, v: (u, .1+.8*v))
        with put(mb, 0, y, 0, 0 if sg < 0 else 180):
            with tint(mb, FWOOD):
                for x in (-1.75, -1.0, 1.0, 1.75): log(mb, R, (x*1.04, -.10, -.2), (x*.92, -.10, arc(math.acos(max(-1, min(1, x/hw)))/math.pi, -.10)[1]-.02), .062, .050, wob=.14)
                log(mb, R, (-2.1, -.16, 1.98), (2.1, -.16, 2.02), .065, wob=.12); log(mb, R, (-1.35, -.13, 2.68), (1.35, -.13, 2.70), .05, wob=.12)
            [skin_patch(mb, R, lambda u, v: Vector((lerp(-2.6, 2.6, u), -.12, lerp(0, 3.2, v))), u, v, .06, .10, R.choice(HIDES), .02) for u, v in ((.26, .30), (.72, .42), (.44, .78), (.80, .18))[:L3(4, 3, 0)]]
            if sg < 0:
                with put(mb, 0, -.10, 0): hide_door(mb, R, 1.05, 1.85, '#35568C')
                with put(mb, -.95, -.40, 0): lantern_stick(mb, R, 1.75)
                for k in range(L3(5, 3, 0)): hang_fish(mb, R, 1.15+.17*k, -.28, 1.92, .40, R.choice(('#9FB2B8', '#C0553A', '#B8C4C8')))
                [bone(mb, R, [(s_*.15, -.22, 2.12), (s_*.42, -.24, 2.36), (s_*.50, -.22, 2.72)], (.055, .045, .012)) for s_ in (-1, 1)]
    for sg in (-1, 1): 
        for v_, h_ in ((.13, .42), (.30, .34)): fringe(mb, R, lambda t: (lambda a: (a+Vector((0, 0, .03)), Vector((-sg, 0, .25)).normalized()))(skin(lerp(.015, .985, t), v_ if sg < 0 else 1-v_)), 26, .42, h_)
    H_ = L3(16, 10, 0)
    for i in range(H_): skin_patch(mb, R, skin, (R.randrange(nb-1)+.5+R.uniform(-.12, .12))/(nb-1)*.955+.022, R.choice((R.uniform(.10, .40), R.uniform(.60, .90))), R.uniform(.030, .052), R.uniform(.05, .09), R.choice(HIDES+('#9A7A58', '#A88A66')), .045)
    for sg in (-1, 1):
        f_rocks(mb, R, [(sg*(hw+.12+R.uniform(-.06, .12)), lerp(-Y, Y, (i+.5)/L3(17, 11, 6))) for i in range(L3(17, 11, 6))], (.22, .38), .5); snow_strip(mb, R, lambda t: Vector((sg*(hw+.40+R.uniform(-.1, .2)), lerp(-Y-.1, Y+.1, t), -.04)), 12, (.30, .55), .20); snow_on(mb, R, lambda u, v: skin(u, v), 9, (.04, .96), (.56, .74) if sg > 0 else (.26, .44), (.018, .045), (.03, .07), .07)
    f_rocks(mb, R, [(x, -Y-.18) for x in (-2.7, -2.3, -1.9, 1.95, 2.35, 2.75)]+[(x, Y+.18) for x in (-2.6, -1.8, -1, 0, .9, 1.7, 2.5)], (.18, .30), .4)
    goods(mb, R, 0, (('barrel', -1.75, -Y-.55), ('basket', -2.35, -Y-.70), ('crate', 2.3, -Y-.75)))
    return mb, [((-2.55, -Y-.05, -.1), (2.55, Y+.05, 2.4)), ((-3.05, -Y, -.1), (3.05, Y, 1.3)), ((-1.5, -Y, 2.4), (1.5, Y, 3.3))]
def sod_house(R):
    """Riparo semiinterrato: ovale 6,4 x 5 m, muretto di pietre, volta di zolle e muschio, ingresso con architrave di tronchi, due lanterne e neve."""
    mb = MB(); a, b, H, zw = 3.0, 2.35, 2.15, .72; P = lambda t, k: (math.copysign(abs(math.cos(t))**.86, math.cos(t))*a*k, math.copysign(abs(math.sin(t))**.86, math.sin(t))*b*k); n = L3(26, 16, 9)
    for r_ in range(L3(4, 3, 2)):                                                                  # muretto: corsi di massi che rientrano
        q = L3(34, 24, 13)
        for i in range(q):
            t = 2*math.pi*(i+.5*(r_ % 2)+R.uniform(-.15, .15))/q; x, y = P(t, 1.03-.03*r_)
            if y < -b*.72 and abs(x) < 1.0: continue
            s_ = R.uniform(.30, .40)
            with tint(mb, R.choice(FROCK+('#8A7E70',))), put(mb, x, y, r_*.23, math.degrees(t)+90): boulder(mb, R, (0, 0, .08), (s_*1.3, s_, s_*.86), rough=.11)
    def dome(u, v): t = 2*math.pi*u; x, y = P(t, 1.03-.02*v if v < .12 else 1.0278*max(0, math.cos((v-.12)/.88*math.pi/2))**.72); y = max(y, -1.98-.45*min(1, max(0, abs(x)-.80)/.35)); return Vector((x, y, (zw+.02+.9*v if v < .12 else zw+.13+(H-zw-.13)*math.sin((v-.12)/.88*math.pi/2))+.05*n3((x*1.5, y*1.5, 3), 1.)))
    with tint(mb, '#5A5048'): sheet(mb, lambda u, v: Vector((*P(6.2832*u, .97), lerp(-.1, 1.05, v))), L3(30, 18, 10), 1, PLASTER, .45, lambda u, v: (tri_wave(u*6), v))
    with tint(mb, '#6F7D48'): sheet(mb, dome, L3(36, 20, 12), L3(9, 5, 3), S_PAINT[3], lambda u, v: (.62+.44*v)*(1+.30*n3((u*14, v*5, 2), 1.)), lambda u, v: (tri_wave(u*6), .1+.8*v))
    snow_on(mb, R, dome, 26, (0, 1), (.10, .62), (.018, .040), (.05, .11), .07, '#6E7A3E'); snow_on(mb, R, dome, 18, (0, 1), (.10, .55), (.016, .034), (.05, .10), .08, '#8A7C46')
    for _ in range(L3(80, 30, 8)):                                                               # zolle e cuscini di muschio
        u, v = R.random(), R.uniform(.38, .95); p = dome(u, v)
        if p.y < -b*.55 and abs(p.x) < 1.25: continue
        cushion(mb, R, p-Vector((0, 0, .02)), R.uniform(.10, .26)*L3(1, 1.4, 2.4), R.choice(('#6E7A3E', '#7E8848', '#5C6A38', '#8E8A50', '#8A7444')))
        for _ in range(L3(3, 1, 1)): blade(mb, R, (p.x+R.gauss(0, .1), p.y+R.gauss(0, .1), p.z), R.uniform(.08, .26), L3(.022, .035, .07), R.uniform(.3, 1.2), R.uniform(0, 6.28), 1, .95)
    with put(mb, 0, -b*.97-.12, 0):                                                                # portale
        with tint(mb, FWOOD): [log(mb, R, (sg*.80, -.10, -.2), (sg*.74, -.10, 1.52), .13, .115, wob=.12) for sg in (-1, 1)]; log(mb, R, (-1.18, -.12, 1.60), (1.18, -.12, 1.64), .14, wob=.12); log(mb, R, (-1.0, .10, 1.80), (1.0, .10, 1.82), .11, wob=.12); [plank(mb, R, (sg*.80, .42, .85), (.10, .95, 1.7), long=2) for sg in (-1, 1)]; plank(mb, R, (0, .40, 1.70), (1.7, 1.0, .08), long=0)
        with put(mb, 0, .04, 0): hide_door(mb, R, 1.10, 1.42, '#8A5E3E')
        [lantern(mb, R, sg*.98, -.24, 1.30) for sg in (-1, 1)]; f_rocks(mb, R, [(sg*x, y) for sg in (-1, 1) for x, y in ((1.12, -.05), (1.35, .10), (1.05, .28))], (.24, .36), .3)
        for sg in (-1, 1):
            for q in range(L3(5, 4, 2)): 
                with tint(mb, R.choice(FROCK)), put(mb, sg*(1.10+R.uniform(-.05, .1)), .22, .28+q*.27): boulder(mb, R, (0, 0, 0), (.30, .26, .20), rough=.11)
        snow_strip(mb, R, lambda t: Vector((lerp(-1.1, 1.1, t), -.10, 1.75)), 5, (.12, .20), .07)
    skin_patch(mb, R, dome, .93, .42, .05, .22, HIDES[2], .07); skin_patch(mb, R, dome, .10, .35, .04, .16, HIDES[1], .07)
    snow_on(mb, R, dome, 13, (0, 1), (.30, .85), (.016, .040), (.05, .12), .09); snow_strip(mb, R, lambda t: Vector((*P(6.28*t*.80-1.05, 1.13), -.04)), 18, (.30, .55), .20)
    with tint(mb, FWOOD), put(mb, .55, .55, H-.12): log(mb, R, (0, 0, -.2), (0, 0, .5), .11, .10, wob=.1)
    goods(mb, R, 0, (('barrel', 1.75, -b-.30), ('crate', -1.9, -b-.25)))
    return mb, [((-2.6, -1.75, -.1), (2.6, 1.75, 1.9)), ((-3.0, -1.2, -.1), (3.0, 1.2, 1.2)), ((-1.3, -2.55, -.1), (1.3, -1.7, 1.85))]
def floe_rack(R):
    """Rastrelliera del pesce, 3 m: due cavalletti a tre gambe, traversa, dieci pezzi appesi e lanterna."""
    mb = MB()
    with tint(mb, FWOOD):
        for sg in (-1, 1): [log(mb, R, (sg*(1.5+dx), y, -.25), (sg*1.42, 0, 2.18), .058, .048, wob=.14) for dx, y in ((-.04, -.42), (-.02, .42), (.52, .02))]
        log(mb, R, (-1.85, 0, 2.10), (1.85, 0, 2.14), .058, wob=.14)
    [wrap(mb, sg*1.42, 0, 2.10, .10, 4) for sg in (-1, 1)]; n = L3(10, 10, 7)
    for i in range(n):
        x = lerp(-1.18, 1.18, i/(n-1))+R.uniform(-.03, .03); L = R.uniform(.62, .86); c = ('#A9BAC0', '#B9483A', '#C25A44', '#C8CDC6')[(i*3+i//4) % 4]; cord(mb, [Vector((x, 0, 2.18)), Vector((x, -.03, 2.10)), Vector((x, 0, 2.0))], .012)
        if c[1] in 'BC' and c != '#C8CDC6':                                                        # filetto aperto: due falde rosse a taglietti
            with put(mb, x, 0, 2.02-L, R.uniform(-35, 35)), tint(mb, c):
                for sg in (-1, 1): m = L3(7, 4, 2); vs = [(sg*(.012+q*.095*math.sin(math.pi*(.22+.70*j/m))), sg*.02+q*.035*(1 if j % 2 else -.2), L*j/m) for j in range(m+1) for q in (0, 1)]; F = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)]; F = F if sg > 0 else [g[::-1] for g in F]; [mb.add([Vector(p)+Vector((0, .010*e, 0)) for p in vs], F if e < 0 else [g[::-1] for g in F], [uv(PLASTER, .2+.6*(i_ % 2), tri_wave(i_*.13)) for i_ in range(len(vs))], [.72+.36*((j//2) % 2) for j in range(len(vs))], smooth=False) for e in (-1, 1)]
        else: hang_fish(mb, R, x, 0, 2.04, L*.92, c)
    lantern(mb, R, 1.72, -.06, 1.92); snow_strip(mb, R, lambda t: Vector((lerp(-1.7, 1.7, t), 0, 2.17)), 7, (.05, .09), .035); snow_strip(mb, R, lambda t: Vector((1.5 if t > .5 else -1.5, R.uniform(-.4, .4), -.04)), 6, (.14, .26), .09); [dead_grass(mb, R, sg*1.5, .1) for sg in (-1, 1)]
    return mb, [((-1.6, -.42, 0), (-1.3, .42, 2.1)), ((1.3, -.42, 0), (1.6, .42, 2.1)), ((-1.5, -.08, 1.2), (1.5, .08, 2.1))]
def floe_sled(R):
    """Slitta da carico, 2,8 m lungo X: pattini curvi d'osso e legno, traverse legate, sponde e fagotti di pelle."""
    mb = MB()
    for sg in (-1, 1):
        y = sg*.42; bone(mb, R, [(-1.45, y, .30), (-1.25, y, .06), (-.6, y, .035), (.6, y, .035), (1.20, y, .08), (1.48, y, .34), (1.36, y*.96, .62)], (.035, .045, .05, .05, .045, .040, .028), '#A9805A'); 
        with tint(mb, FWOOD): log(mb, R, (-1.35, y*.92, .40), (1.40, y*.92, .44), .042, wob=.12); [log(mb, R, (x, y, .04), (x, y*.92, .42), .032, wob=.12, seg=1) for x in (-1.0, -.35, .3, .95)]; log(mb, R, (-1.25, y*.95, .72), (.8, y*.95, .70), .032, wob=.14); [log(mb, R, (x, y*.92, .40), (x-.04, y*.96, .74), .026, wob=.12, seg=1) for x in (-1.15, -.5, .15, .75)]
        if C.lod < 2: [cord(mb, [Vector((x+math.cos(a)*.055, y*.92+math.sin(a)*.05, .41+.02*k)) for a in (6.28*q/6 for q in range(7))], .012) for x in (-1.0, -.35, .3, .95) for k in range(L3(2, 1, 0))]
    n = L3(11, 8, 4)
    for i in range(n):
        with tint(mb, R.choice(('#8A6244', '#9A7252', '#7A5238'))): plank(mb, R, (lerp(-1.2, 1.12, i/(n-1)), 0, .47), (.16, .92+R.uniform(-.05, .05), .035), long=1)
    for x, y, s_, c in ((-.72, .02, .36, HIDES[2]), (-.05, -.08, .40, HIDES[0]), (.55, .06, .32, '#9A7A58')): hide_roll(mb, R, (x, y, .49), s_*1.05, s_*.55, c, R.uniform(70, 110))
    cord(mb, [Vector((-1.05, -.42, .52)), Vector((-.4, 0, .97)), Vector((.4, .30, .84)), Vector((.9, .42, .50))], .016); cord(mb, [Vector((-1.05, .42, .52)), Vector((-.3, .1, .98)), Vector((.45, -.25, .86)), Vector((.9, -.42, .50))], .016)
    cord(mb, [Vector((1.42, -.42, .50)), Vector((1.75, -.1, .12)), Vector((2.1, .15, .03)), Vector((1.8, .35, .03)), Vector((1.42, .42, .50))], .018); snow_strip(mb, R, lambda t: Vector((lerp(-1.3, 1.2, t), R.choice((-.45, .45)), -.03)), 8, (.10, .22), .07)
    return mb, [((-1.45, -.5, 0), (1.45, .5, .85))]
def hide_roll(mb, R, p, L, r, col, rz=0):
    """Rotolo di pelle col pelo chiaro ai capi, legato in due punti."""
    with put(mb, p[0], p[1], p[2]+r*.86, rz):
        n = L3(12, 8, 5); m = L3(5, 3, 1); vs = [Vector((lerp(-L/2, L/2, i/m)+.02*math.sin(j*2.), math.cos(6.283*j/n)*r*(1+.10*n3((i, j, L), 1.))*(.86 if i in (1, m-1) and m > 2 else 1), math.sin(6.283*j/n)*r*.9*(1+.10*n3((i, j+9, L), 1.))*(.86 if i in (1, m-1) and m > 2 else 1))) for i in range(m+1) for j in range(n)]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m) for j in range(n)]
        with tint(mb, col): mb.add(vs, F, [uv(PLASTER, i/m, tri_wave(j/4)) for i in range(m+1) for j in range(n)], [(.62+.42*max(0, math.sin(6.283*j/n)))*(1+.12*((i+j) % 2)) for i in range(m+1) for j in range(n)], smooth=False)
        for e, q in ((-1, 0), (1, m)):
            with put(mb, e*L/2, 0, 0, 90*e, 90), tint(mb, '#D8C4A0'): lathe(mb, [(r*.98, 0, .7), (r*.62, .025, .95), (r*.60, .012, .5), (r*.25, .03, .95), (0, .028, .6)], PLASTER, n=n)
        for x in (-L*.30, L*.30): cord(mb, [Vector((x, math.cos(a)*r*.96, math.sin(a)*r*.90)) for a in (6.283*q/L3(10, 7, 4) for q in range(L3(10, 7, 4)+1))], .018)
def floe_windbreak(kind):
    def go(R):
        """Paravento, modulo da 3 m: pali storti, traversa e pelli stese; neve ammucchiata sul lato del vento (+Y). corner = angolo a 90 gradi, da X- a Y-."""
        mb = MB()
        def side(L):
            xs = [0, L/2, L] if L > 2 else [0, L]
            with tint(mb, FWOOD): [log(mb, R, (x, 0, -.3), (x+R.uniform(-.08, .08), R.uniform(-.06, .06), R.uniform(1.35, 1.7)), .075, .062, wob=.16) for x in xs]; log(mb, R, (-.12, -.03, 1.22), (L+.12, -.03, 1.27), .05, wob=.14); log(mb, R, (0, .02, .35), (L, .02, .38), .042, wob=.14)
            [wrap(mb, x, 0, 1.22, .09, 3) for x in xs]; x = .06
            while x < L-.25:
                w = min(L-x, R.uniform(.70, 1.05)); h = R.uniform(.95, 1.18); c = R.choice(HIDES+('#9A7A58',)); q = R.uniform(0, 6); g = lambda u, v, x=x, w=w, h=h, q=q: Vector((x+w*u, (-.10 if v > .5 else .07)+.035*math.sin(u*7+q)*(abs(v-.5)*2), 1.30-(abs(v-.5)*2)*(h*(1+.10*math.sin(u*11+q)) if v > .5 else h*.45)))
                for fl in (False, True):
                    with tint(mb, c): sheet(mb, (lambda u, v: g(u, v)+Vector((0, (-.008 if v > .5 else .008)*(-1 if not fl else 1), 0))), L3(8, 4, 2), L3(8, 4, 3), PLASTER, lambda u, v: (.70+.34*(1-abs(v-.5)*2))*(1+.18*n3((u*5, v*4, q), 1.)), None, flip=fl, smooth=False)
                x += w*.90
            f_rocks(mb, R, [(lerp(0, L, (i+.5)/L3(7, 5, 2)), R.uniform(-.12, .16)) for i in range(L3(7, 5, 2))], (.16, .28), .5); snow_strip(mb, R, lambda t: Vector((lerp(0, L, t), .36, -.04)), 5, (.30, .48), .28)
        if kind == 'a':
            with put(mb, -1.5, 0, 0): side(3.)
            return mb, [((-1.5, -.14, -.1), (1.5, .16, 1.35))]
        with put(mb, -1.5, 0, 0): side(1.5)
        with put(mb, 0, 0, 0, -90): side(1.5)
        goods(mb, R, 0, (('barrel', -.55, -.55),)); return mb, [((-1.5, -.14, -.1), (.12, .16, 1.35)), ((-.14, -1.5, -.1), (.14, .1, 1.35))]
    return go
def floe_cairn(R):
    """Segnale di pietre piatte, 2,1 m, con due palchi di corna in cima."""
    mb = MB(); z = 0; n = 12
    for i in range(n):
        t = i/(n-1); s_ = lerp(.62, .27, t)*R.uniform(.92, 1.08)*(1.14 if i in (4, 7, 10) else 1); h = R.uniform(.15, .22)
        with tint(mb, R.choice(FROCK+('#8A7E70', '#948A7C'))), put(mb, R.uniform(-.04, .04), R.uniform(-.04, .04), z+h/2, R.uniform(0, 180)): boulder(mb, R, (0, 0, 0), (s_*1.12, s_*.95, h*.64), rough=.10)
        z += h*.66
    [antler(mb, R, (sg*.06, 0, z-.04), sg, 1.05, R.uniform(-15, 15)) for sg in (-1, 1)]; wrap(mb, 0, 0, z-.02, .16, 3); f_rocks(mb, R, [(.75*math.cos(a), .7*math.sin(a)) for a in (.3, 1.2, 2.3, 3.3, 4.2, 5.4)], (.16, .30), .6)
    snow_strip(mb, R, lambda t: Vector((.42*math.cos(6.28*t), .38*math.sin(6.28*t), .62)), 5, (.09, .16), .05); snow_strip(mb, R, lambda t: Vector((.95*math.cos(6.28*t), .9*math.sin(6.28*t), -.04)), 8, (.22, .40), .12); [dead_grass(mb, R, .9*math.cos(a), .85*math.sin(a)) for a in (.8, 2.8, 4.9)]
    return mb, [((-.58, -.55, 0), (.58, .55, 1.0)), ((-.35, -.32, 1.0), (.35, .32, 1.75))]
def floe_brazier(R):
    """Braciere su tre pali incrociati, 1,5 m."""
    mb = MB()
    with tint(mb, FWOOD): [log(mb, R, polar(.52, a, -.15), polar(.24, a+178, 1.22), .048, .040, wob=.12) for a in (90, 210, 330)]
    wrap(mb, 0, 0, .74, .10, 4)
    with put(mb, 0, 0, 1.02): lathe(mb, [(.10, 0, .5), (.24, .06, .7), (.34, .22, .9), (.36, .34, 1.1), (.32, .34, .6), (.28, .24, .3), (0, .20, .3)], IRON, n=L3(14, 9, 6))
    if C.lod < 2: [rod(mb, R, polar(.345, a, 1.24), polar(.39, a, 1.52), .014) for a in range(0, 360, 60)]; k = 12; cord(mb, [polar(.39, 360*i/k, 1.52) for i in range(k+1)], .014, '#4A4A50')
    embers(mb, R, 0, 0, 1.24, .52, .52, 26, .46); f_rocks(mb, R, [(.45*math.cos(a), .45*math.sin(a)) for a in (.5, 2.4, 4.4)], (.14, .22), .4); snow_strip(mb, R, lambda t: Vector((.62*math.cos(6.28*t), .6*math.sin(6.28*t), -.04)), 6, (.16, .28), .08)
    return mb, [((-.38, -.38, 0), (.38, .38, 1.4))]
def floe_banner_post(R):
    """Palo di segnale con braccio e stendardo stretto blu e ruggine a triangoli, 3,6 m."""
    mb = MB()
    with tint(mb, FWOOD): log(mb, R, (0, 0, -.3), (.03, 0, 3.55), .080, .058, wob=.14); [log(mb, R, polar(.55, a, -.2), polar(.05, a, 1.05), .045, .038, wob=.12) for a in (30, 150, 270)]; log(mb, R, (-.38, 0, 3.24), (1.12, 0, 3.30), .045, .036, wob=.12)
    wrap(mb, .02, 0, 3.22, .09, 4); wrap(mb, .01, 0, .98, .11, 3); n = L3(14, 7, 4); w = .40; f = lambda u, v: Vector((.72-w/2+w*u, .06*math.sin(v*5.5)*v, 3.10-1.45*v-(.18*(1-abs(2*u-1)) if v > .999 else 0)))
    for sg in (1, -1):
        with tint(mb, '#2C4C78'): sheet(mb, lambda u, v: f(u, v)+Vector((0, -.006*sg, 0)), 4, n, PLASTER, lambda u, v: .86+.22*math.sin(v*5.5+1), None, flip=sg > 0, smooth=False)
        q = lambda u, v, l=.014, sg=sg: f(u, v)+Vector((0, -l*sg, 0)); T = [('#E0D4B8', [(.0, .0), (1, .0), (1, .05), (0, .05)]), ('#E0D4B8', [(0, .90), (1, .90), (1, .945), (0, .945)])]+[('#C0653F' if i % 2 == 0 else '#E0D4B8', [(.08, .10+.155*i), (.92, .10+.155*i), (.5, .10+.155*i+.125)]) for i in range(5)]
        for c, P_ in (T if C.lod < 2 else T[2:5]):
            with tint(mb, c): mb.add([q(*p) for p in P_], [tuple(range(len(P_)))[::-1] if sg > 0 else tuple(range(len(P_)))], [uv(PLASTER, *p) for p in P_], [1.]*len(P_), smooth=False)
    [cord(mb, [Vector((x, 0, 3.28)), Vector((x, 0, 3.08))], .010) for x in (.55, .72, .89)]
    if C.lod < 2: [cord(mb, [Vector((-.30+.09*i, 0, 3.24)), Vector((-.30+.09*i, .02, 3.0-.08*i))], .008) or bone(mb, R, [(-.30+.09*i, .02, 3.0-.08*i), (-.29+.09*i, 0, 2.90-.08*i), (-.30+.09*i, 0, 2.80-.08*i)], (.012, .018, .005)) for i in range(3)]
    f_rocks(mb, R, [(.30*math.cos(a), .30*math.sin(a)) for a in (.2, 1.4, 2.6, 3.7, 5.)], (.18, .28), .5); snow_strip(mb, R, lambda t: Vector((.55*math.cos(6.28*t), .5*math.sin(6.28*t), -.04)), 6, (.18, .32), .11); return mb, [((-.14, -.14, 0), (.14, .14, 3.5))]
# ---- ghiaccio
def seal_snow(P_, V_, F, ix, cs):
    """Chiude la coltre sopra le rocce a guglie: la distende (le punte escono come roccia nuda), fa scendere l'orlo dentro la pietra e dove
    un lembo resta rovesciato gli da' un dritto anche di la'. Aperta, il rovescio si vedrebbe bruno pieno per via del contorno.
    Rende triangoli: dritto e rovescio devono essere tagliati sulla stessa diagonale."""
    ties = {k: set() for k in range(len(V_))}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): ties[a].add(b); ties[b].add(a)
    for _ in range(3): V_[:] = [v.lerp(sum((V_[k] for k in ties[i]), Vector())/len(ties[i]), .55) for i, v in enumerate(V_)]
    sides = [(a, b) for f in F for a, b in zip(f, f[1:]+f[:1])]; known = set(sides); hem = {}; mid = sum(V_, Vector())/len(V_)
    at = {k: q for q, k in ix.items()}; T = [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; skirt_ = []
    for a, b in sides:
        if (b, a) in known or C.lod == 2: continue
        for k in (a, b):
            if k not in hem:
                q, p = V_[k], P_[at[k][0]][at[k][1]]; hem[k] = len(V_); cs.append(tuple(c*.86 for c in cs[k]))
                V_.append(Vector((lerp(q.x, mid.x, .04), lerp(q.y, mid.y, .04), min(q.z, p.z)-.16)))
        skirt_ += [(b, a, hem[a]), (b, hem[a], hem[b])]
    def rise(t): n = (V_[t[1]]-V_[t[0]]).cross(V_[t[2]]-V_[t[0]]); return n.normalized().z if n.length > 1e-9 else 1
    return T+skirt_+[t[::-1] for t in T if rise(t) < .06]
def ice_add(mb, vs, F, k=None, zr=None):
    """Facce piane di ghiaccio: neve e celeste chiaro in alto, turchese a mezza altezza, blu in basso, con variazione per faccia."""
    z0, z1 = zr or (min(v.z for v in vs), max(v.z for v in vs)); T, M, D = hx(ICE_T), hx(ICE_M), hx(ICE_D); o = getattr(mb, 't', None); mb.t = None
    for q, f in enumerate(F):
        P_ = [vs[i] for i in f]; n = (P_[1]-P_[0]).cross(P_[2]-P_[0]); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); e = (.90+.22*((q*37) % 11)/10)*(k[q] if k else 1); cs = []
        for p in P_:
            t = max(0, min(1, (p.z-z0)/max(.01, z1-z0))); c = [lerp(D[i], M[i], min(1, t*1.7)) if t < .59 else lerp(M[i], T[i], (t-.59)/.41) for i in range(3)]; c = [lerp(c[i], T[i], max(0, n.z)*.80) for i in range(3)]; cs.append(tuple(min(1.6, x*e) for x in c))
        mb.add(P_, [tuple(range(len(P_)))], [uv(PLASTER, tri_wave((p.x+p.y)*.31+q*.17), tri_wave(p.z*.4+q*.11)) for p in P_], cs, M_ICE, smooth=False)
    mb.t = o
def ice_spike(mb, R, p, h, r, lean=(0, 0), n=None, zr=None):
    """Cristallo sfaccettato: prisma irregolare che si stringe, punta scheggiata a sbieco."""
    n = n or R.choice((5, 6)); a0 = R.uniform(0, 6.28); A = [a0+2*math.pi*(i+R.uniform(-.22, .22))/n for i in range(n)]; p = Vector(p); ax = Vector((lean[0], lean[1], 1))*h; q = R.uniform(.55, .78); s_ = Vector((R.uniform(-.3, .3), R.uniform(-.3, .3), 0))*r
    B = [p+Vector((math.cos(a)*r, math.sin(a)*r, -.12*h)) for a in A]; M = [p+ax*(q+R.uniform(-.08, .08))+Vector((math.cos(a)*r*.80, math.sin(a)*r*.80, 0)) for a in A]; t = p+ax+s_
    ice_add(mb, B+M+[t], [g if h > 0 else g[::-1] for g in [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]], None, zr or (p.z-.1*h, p.z+h*1.05))
def ice_slab(mb, R, x, y, rx, ry, z, h, rz=0, tilt=0, snowy=True):
    """Lastra di banchisa: contorno spezzato, fianchi a scaglioni, piano innevato."""
    n = L3(11, 8, 6); A = [2*math.pi*(i+R.uniform(-.25, .25))/n for i in range(n)]; K = [R.uniform(.80, 1.12) for _ in A]
    with put(mb, x, y, z, rz, tilt):
        ring = lambda k, zz, j=0.: [Vector((math.cos(a)*rx*q*k+R.uniform(-j, j), math.sin(a)*ry*q*k+R.uniform(-j, j), zz+R.uniform(-j, j)*.5)) for a, q in zip(A, K)]
        L_ = [ring(.93, -h, .04*rx), ring(1.03, -h*.45, .03*rx), ring(.99, -.05, .0), ring(.93, 0, 0)] if C.lod < 2 else [ring(.95, -h), ring(.97, 0)]; vs = [v for l in L_ for v in l]+[Vector((0, 0, .015))]; m = len(L_)
        F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]; ice_add(mb, vs, F, None, (-h*1.05, .02))
    if snowy and C.lod < 2:
        with put(mb, x, y, z, rz, tilt): snow_heap(mb, R, 0, 0, rx*.72, ry*.70, .05, 0, -.01)
def shelf_edge(kind):
    def go(R):
        """Bordo della banchisa, modulo di 4 m lungo X: piano a quota 0 verso +Y, mare a -1,2 m verso -Y. Ai due capi il profilo e' sempre lo stesso."""
        mb = MB(); N = L3(20, 11, 5); amp = {'a': .55, 'b': .95}[kind]; S_ = [(-.0, 0.), (-.10, -.10), (-.05, -.34), (-.34, -.42), (-.30, -.72), (-.62, -.82), (-.55, -1.6)]; w = lambda x: min(1, (2-abs(x))/.55); vs = []; m = len(S_)+1
        for i in range(N+1):
            x = lerp(-2, 2, i/N); q = w(x); off = -amp*q*(.35+.9*n3((x*.8, 3 if kind == 'a' else 11, 1), 1.)); vs.append(Vector((x, 1.2, .0)))
            for j, (y, z) in enumerate(S_): st = round(n3((x*1.1+j*.7, j*3.1, 7 if kind == 'a' else 23), 1.)*3)/3; vs.append(Vector((x+q*R.uniform(-.05, .05), y+off*(1 if j < 3 else .75 if j < 5 else .9)+q*st*.34*(j > 1), z+q*(R.uniform(-.05, .05) if 0 < j < m-2 else 0))))
        F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(N) for j in range(m-1)]; ice_add(mb, vs, F, None, (-1.5, .05))
        top = lambda x: next((vs[i*m+1].y for i in range(N+1) if vs[i*m+1].x >= x), 0)
        snow_strip(mb, R, lambda t: Vector((lerp(-1.75, 1.75, t), top(lerp(-1.75, 1.75, t))+.22+R.uniform(0, .3), -.015)), 8, (.20, .38), .06)
        for _ in range({'a': 2, 'b': 4}[kind] if C.lod < 2 else 1): ice_slab(mb, R, R.uniform(-1.3, 1.3), -amp-.55-R.uniform(.0, .5), R.uniform(.30, .60), R.uniform(.25, .45), -1.08+R.uniform(-.04, .06), .35, R.uniform(0, 180), R.uniform(-10, 10))
        blade(mb, R, (0, .9, -.05), .03, .01, 0, 0, 1, 1.); return mb, [((-2, -.30, -1.6), (2, 1.2, 0), 'rot', 0)]
    return go
def ice_plates(kind):
    def go(R):
        """Lastre galleggianti: quota 0 = pelo dell'acqua. a = lastra grande dove si puo' salire (3,6 m), b = gruppo di sei piccole."""
        mb = MB()
        if kind == 'a': ice_slab(mb, R, 0, 0, 1.9, 1.5, .34, .75); [ice_slab(mb, R, x, y, r, r*.8, .16, .4, R.uniform(0, 180), R.uniform(-8, 8)) for x, y, r in ((2.35, .6, .42), (-2.2, -.9, .5), (.6, -2.0, .36))]; [ice_spike(mb, R, (x, y, .28), R.uniform(.25, .5), .15, (R.uniform(-.3, .3), .2)) for x, y in ((-1.1, .75), (-.8, .95))]; bx = [((-1.5, -1.15, -.4), (1.5, 1.15, .34), 'rot', 0)]
        else: [ice_slab(mb, R, x, y, r, r*R.uniform(.6, .9), R.uniform(.10, .20), .35, R.uniform(0, 180), R.uniform(-9, 9)) for x, y, r in ((-1.3, .5, .72), (.2, .9, .5), (1.4, .1, .82), (-.2, -.6, .60), (-1.6, -1.0, .40), (1.0, -1.2, .45))]; bx = [((-.6, -.4, -.3), (.6, .4, .12), 'rot', 0)]
        blade(mb, R, (0, 0, 0), .03, .01, 0, 0, 1, 1.); return mb, bx
    return go
def ice_cluster(kind):
    def go(R):
        """Cristalli e blocchi di ghiaccio a terra. a = gruppo alto 2,3 m, b = blocchi bassi e una lastra rialzata."""
        mb = MB()
        if kind == 'a':
            for x, y, h, r, l in ((0, .1, 2.3, .52, (.08, .05)), (-.62, .0, 1.35, .36, (-.25, 0)), (.60, -.05, 1.55, .38, (.24, -.05)), (.15, -.55, .95, .30, (.05, -.30)), (-.35, -.50, .70, .24, (-.2, -.3)), (.95, -.35, .65, .24, (.4, -.2)), (-1.05, -.2, .60, .24, (-.4, -.1)), (.1, .7, 1.1, .34, (0, .25)))[:L3(8, 7, 4)]: ice_spike(mb, R, (x, y, 0), h, r, l)
            q = [(R.uniform(-1.3, 1.3), R.uniform(-.95, .7)) for _ in range(L3(12, 6, 0))]; bx = [((-.75, -.55, -.1), (.85, .65, 1.4), 'rot', 0)]
        else: ice_slab(mb, R, -.2, .15, 1.15, .72, .62, .85, 12, 9); ice_slab(mb, R, .85, -.45, .62, .45, .30, .5, 40, -8); ice_slab(mb, R, -1.15, -.40, .46, .38, .22, .4, 70, 6); q = [(R.uniform(-1.5, 1.5), R.uniform(-.95, .8)) for _ in range(L3(14, 7, 0))]; bx = [((-1.15, -.45, -.1), (.8, .7, .62), 'rot', 0)]
        [ice_spike(mb, R, (x, y, -.02), R.uniform(.12, .30), R.uniform(.09, .17), (R.uniform(-.5, .5), R.uniform(-.5, .5)), 4) for x, y in q]; snow_strip(mb, R, lambda t: Vector((1.2*math.cos(6.28*t), .85*math.sin(6.28*t), -.04)), 9, (.26, .45), .14); dead_grass(mb, R, 1.1, .5, 8); return mb, bx
    return go
def crag(R, x0, x1, z0, z1, cell=(.95, 1.7), wrap_=0, edge=None, amp=.42):
    """Parete a blocchi: ogni cella e' un piano inclinato con la sua sporgenza, ai confini restano gradini veri. Rende (sporgenza, tono, distanza dal confine)."""
    S_ = []; nx, nz = max(1, round((x1-x0)/cell[0])), max(1, round((z1-z0)/cell[1]))
    for i in range(nx):
        for j in range(nz):
            q = edge if edge and i in (0, nx-1) else R; S_.append((lerp(x0, x1, (i+q.uniform(.15, .85))/nx), lerp(z0, z1, (j+q.uniform(.1, .9)+.5*(i % 2))/nz), q.uniform(-amp, amp), q.uniform(-.42, .42), q.uniform(-.16, .30), q.uniform(.74, 1.12)))
    def f(x, z):
        B = []
        for sx, sz, o, kx, kz, t in S_:
            dx = x-sx
            if wrap_: dx = (dx+wrap_/2) % wrap_-wrap_/2
            B.append((((dx/cell[0])**2+((z-sz)/cell[1])**2)**.5, o+kx*dx+kz*(z-sz), t))
        B.sort(key=lambda q: q[0]); return B[0][1], B[0][2], B[1][0]-B[0][0]
    return f
def rock_grid(mb, R, P_, tone, snow_=.52, col='#716D70', flip=False, moss_=.10, fs=1., top=FSNOW, gl=(1.02, 1.05, 1.10), mat=None):
    """Griglia di punti P_[i][j] resa a facce piane: roccia a strati, neve dove la faccia guarda in su, un poco di muschio secco."""
    c0, cs_, cm = hx(col), hx(top), hx('#6C6C46' if top == FSNOW else '#5C7034'); mat = mat if mat is not None else (M_ICE if c0[2] > c0[0]*1.35 else M_ROCK); o = getattr(mb, 't', None); mb.t = None; NI, NJ = len(P_)-1, len(P_[0])-1
    def wide(i, j):                                                                                # normale media dei dintorni: la neve sta a chiazze sulle cenge larghe, non a schegge
        a, b, c, d = max(0, i-1), min(NI, i+2), max(0, j-1), min(NJ, j+2); n = (P_[b][c]-P_[a][c]+P_[b][d]-P_[a][d]).cross(P_[a][d]-P_[a][c]+P_[b][d]-P_[b][c]); return (-n if flip else n).normalized().z if n.length > 1e-7 else 0
    ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a)))); W_ = []
    for i in range(NI+1):
        c_ = []
        for j in range(NJ+1): m, z = P_[i][j], wide(min(i, NI-1), min(j, NJ-1)); q = snow_-.12+.30*n3((m.x*.9*fs, m.y*.9*fs, m.z*.9*fs), 1.); c_.append((ss(q-.07, q+.09, z), .85*ss(.30-moss_, .50-moss_, n3((m.x*.7, m.z*.7, 9), 1.))*ss(0, .15, z)))
        W_.append(c_)
    for i in range(NI):
        for j in range(NJ):
            ix = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); q = [P_[a][b] for a, b in ix]; K = [tone[a][b] for a, b in ix]
            for t in ((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3)):
                p = [q[k] for k in t]; n = (p[1]-p[0]).cross(p[2]-p[0]); t = list(t)
                if n.length < 1e-7: continue
                n = n.normalized(); n, p, t = (-n, p[::-1], t[::-1]) if flip else (n, p, t); k0 = K[min(t)]; C_ = []
                for k, v in zip(t, p):                                                             # bordo della neve e del muschio sfumato sui vertici
                    ws, wm = W_[ix[k][0]][ix[k][1]]; ws *= min(1, max(0, (n.z+.10)*5)); rk = k0[0]*(.60+.40*min(1, K[k][1]*3.2))*(.86+.32*max(0, n.z)+.18*n.x)*(.90+.40*n3((v.x*1.9*fs, v.y*1.9*fs, v.z*.38*fs), 1.)+.20*n3((v.x*5.*fs, v.y*5.*fs, v.z*1.1*fs), 1.)); C_.append((min(1.6, rk), ws, wm) if mat == M_ROCK else tuple(min(1.6, lerp(lerp(a, m, wm)*rk, w*d, ws)) for a, m, w, d in zip(c0, cm, cs_, gl)))
                mb.add(p, [(0, 1, 2)], [uv(PLASTER, tri_wave(v.x*.27+v.y*.2), tri_wave(v.z*.31)) for v in p], C_, mat, smooth=False)
    mb.t = o
def icicles(mb, R, x0, x1, y, z, k):
    for _ in range(L3(k, k//2, 0)): ice_spike(mb, R, (R.uniform(x0, x1), y+R.uniform(-.06, .06), z), -R.uniform(.18, .75), R.uniform(.028, .062), n=4, zr=(z-.8, z+.05))
def end_wall(mb, R, E, back, out, col, d=3.2, **kw):
    """Fianco di roccia ai capi di una rupe: E = profilo del fronte dal basso in alto. Un capo di fila visto di lato resta pieno."""
    m, k = L3(14, 6, 2), max(1, len(E)//L3(20, 9, 3)); E = E[::k]+([E[-1]] if (len(E)-1) % k else []); H = E[-1].z; G = []
    cap = lambda s_: lerp(0, .20, s_/.4) if s_ < .4 else lerp(.20, .08, (s_-.4)/.9) if s_ < 1.3 else .08*max(0, 1-(s_-1.3)/2)   # segue la gobba del piano alto: il rovescio non si vede
    for i in range(m+1):
        t = i/m; c_ = []
        for j, p in enumerate(E):
            q = p+back*d*t; h_ = (q.x+q.y)*.8; e = min(1, t*4)*min(1, (H-p.z)*1.2); st = (q.z*.95+.35*n3((h_*.5, q.z*.2, 3), 1.)) % 1   # strati che sporgono e rientrano
            q = q+out*e*(.20+.55*n3((h_, q.z*.6, 31), 1.)+.20*n3((h_*2.6, q.z*2.2, 7), 1.)+.26*(st if st < .8 else (1-st)*4))
            c_.append(q+Vector((0, 0, cap(d*t) if j == len(E)-1 else 0)))
        G.append(c_)
    n = (G[1][0]-G[0][0]).cross(G[0][1]-G[0][0]); rock_grid(mb, R, G, [[(1., 1.)]*len(E) for _ in G], kw.pop('snow_', .52), col, n.dot(out) < 0, .1, **kw)
def cliff(kind):
    def go(R):
        """Rupe innevata, modulo di 6 m lungo X, alta 7,4 m: blocchi sfalsati, cenge con neve, ghiaccioli, cornice in alto. I capi combaciano fra a e b. Fronte a -Y, piano alto a quota 7,4 per 3 m."""
        mb = MB(); H = 7.4; f = crag(R, -3, 3, -.4, H, (1.0, 1.75), 6., random.Random(77), .66); nx, nz = L3(34, 17, 7), L3(38, 19, 7); w = lambda x: min(1, (3-abs(x))/.9); P_, T_ = [], []
        for i in range(nx+1):
            x = lerp(-3, 3, i/nx); a, b = [], []
            for j in range(nz+1): z = lerp(-.3, H, j/nz); d, t, e = f(x, z); y = -d-.10*n3((x*1.7*w(x), z*1.7, 3), 1.)*w(x)+1.15*max(0, z/H)**1.6-(.45*w(x)*n3((x*.4, z*.4, 5 if kind == 'a' else 15), 1.)); a.append(Vector((x+w(x)*(.10*n3((x*3, z*3, 1), 1.) if 0 < i < nx else 0), y, z))); b.append((t, e))
            P_.append(a); T_.append(b)
        rock_grid(mb, R, P_, T_); n = nx
        for q, (y0, h0, y1, h1) in enumerate(((-.24, -.16, -.30, .06), (-.30, .06, .10, .20), (.10, .20, 1.0, .08), (1.0, .08, 3.0, 0))):   # cornice di neve che sporge e si raccorda al piano
            for i in range(n):
                V_ = [Vector((lerp(-3, 3, k/n), P_[k][nz].y+y_*(1+.35*w(lerp(-3, 3, k/n))*n3((k*24/n*.5, 2, 1), 1.)) if y_ < 2 else 4.0, H+h_*(1+.5*w(lerp(-3, 3, k/n))*n3((k*24/n*.4, 7, 1), 1.)))) for k, y_, h_ in ((i, y0, h0), (i+1, y0, h0), (i+1, y1, h1), (i, y1, h1))]
                with tint(mb, FSNOW): mb.add(V_, [(0, 1, 2, 3)], [uv(PLASTER, .1+.8*(k in (1, 2)), .1+.8*(k > 1)) for k in range(4)], [(.74, .84, 1.02) if q == 0 else (.94, .99, 1.08) if q == 1 else (1., 1.02, 1.06)]*4, smooth=True)
        [end_wall(mb, R, P_[e], Vector((0, 1, 0)), Vector((sg, 0, 0)), '#716D70') for e, sg in ((0, -1), (-1, 1))]
        for i in range(n):
            a, b = P_[i][nz], P_[i+1][nz]; V_ = [a, b, b+Vector((0, -.24, -.16)), a+Vector((0, -.24, -.16))]
            with tint(mb, FSNOW): mb.add(V_, [(3, 2, 1, 0)] if False else [(0, 1, 2, 3)], [uv(PLASTER, .3, .3)]*4, [(.55, .66, .90)]*4, smooth=False)
        for x in [R.uniform(-2.6, 2.6) for _ in range(L3(6, 4, 0))]: k = round((x+3)/6*nx); icicles(mb, R, x-.30, x+.30, P_[k][nz].y-.18, H-.14, 5)
        for _ in range(L3(18, 7, 0)):                                                              # erba secca e radici corte nelle fessure alte
            i, j = R.randrange(1, nx), R.randrange(nz//3, nz-1); p = P_[i][j]; [blade(mb, R, (p.x+R.gauss(0, .09), p.y-.02, p.z), R.uniform(.16, .44), .026, R.uniform(.5, 1.4), R.uniform(3.6, 5.8), 1, 1.) for _ in range(L3(7, 4, 0))]
        for x, z, s_ in {'a': ((-1.7, 2.3, 1.), (1.5, 4.6, .85)), 'b': ((.4, 3.1, .9),)}[kind]:                  # rinforzi dei cacciatori: trave e osso in croce, legati
            yf = min(P_[round((x+dx+3)/6*nx)][round((z+dz+.3)/(H+.3)*nz)].y for dx in (-.6*s_, -.3*s_, 0, .3*s_, .6*s_) for dz in (-.5*s_, 0, .5*s_))-.11
            with tint(mb, '#9A8870'): log(mb, R, (x-.72*s_, yf, z-.50*s_), (x+.72*s_, yf+.03, z+.46*s_), .10*s_, .085*s_, wob=.16)
            bone(mb, R, [(x-.60*s_, yf-.10, z+.52*s_), (x, yf-.15, z), (x+.62*s_, yf-.10, z-.50*s_)], (.095*s_, .070*s_, .10*s_))
            for ex in (-1, 1): bone(mb, R, [(x+ex*.62*s_, yf-.10, z-ex*.50*s_), (x+ex*.74*s_, yf-.11, z-ex*.60*s_)], (.11*s_, .075*s_))
            if C.lod < 2:
                for k in range(L3(5, 2, 0)): q = (k-2)*.045*s_; cord(mb, [Vector((x-.17*s_+q, yf-.14, z+.14*s_+q)), Vector((x+q, yf-.27*s_, z+q)), Vector((x+.17*s_+q, yf-.14, z-.14*s_+q))], .017*s_, '#5A4434')
                fringe(mb, R, lambda t, x=x, z=z, yf=yf, s_=s_: (Vector((x+(t-.5)*.34*s_, yf-.20, z-.10*s_)), Vector((0, -1, 0))), 3, .13*s_, .34*s_, ('#B8AC98', '#8E8270', '#6E6256'))
        snow_strip(mb, R, lambda t: Vector((lerp(-2.7, 2.7, t), P_[round((lerp(-2.7, 2.7, t)+3)/6*nx)][0].y-.12, -.06)), 9, (.40, .85), .42); f_rocks(mb, R, [(x, -1.0-R.uniform(0, .7)) for x in [R.uniform(-2.5, 2.5) for _ in range(5)]], (.22, .50), .7)
        return mb, [((-3, -.15, -.3), (3, 1.4, 2.5)), ((-3, .25, 2.5), (3, 2.0, 5.2)), ((-3, .75, 5.2), (3, 4.0, H))]
    return go
def snow_ground(kind):
    def go(R):
        """Neve calpestata, 4 x 4 m, bordi a quota 0 che combaciano: a = creste di vento, b = pista di orme di zampa, c = solchi di slitta e impronte."""
        mb = MB(); n = L3(26, 13, 4); tr = lambda y: .55*math.sin(y*.8)*math.cos(y*math.pi/8); W_ = lambda x, y: min(1, (2-abs(x))/.5)*min(1, (2-abs(y))/.5)
        def h(x, y):
            q = W_(x, y); s_ = x*.9+y*.45+.5*n3((x*.6, y*.6, 3), 1.); ridge = (s_*1.5) % 1; k = .075*(ridge/.78 if ridge < .78 else (1-ridge)/.22)*(.5+.6*n3((x*.8, y*.8, 11), 1.)); z = max(-.02, k)*(1 if kind == 'a' else .45)+.05*n3((x*.8, y*.8, 5), 1.)
            if kind == 'c':
                for sg in (-1, 1): d = abs(x-tr(y)*0-sg*.42); z += -.055*max(0, 1-d/.09)+.030*max(0, 1-abs(d-.14)/.07)
            return z*q
        xs = [lerp(-2, 2, i/n) for i in range(n+1)]
        if kind == 'c' and C.lod < 2: xs = sorted(set(xs+[sg*.42+d for sg in (-1, 1) for d in (-.21, -.14, -.09, 0, .09, .14, .21)]))
        ys = [lerp(-2, 2, i/n) for i in range(n+1)]; m = len(ys); vs = [Vector((x, y, h(x, y))) for x in xs for y in ys]; g = lambda p: 1+2.6*(h(p.x-.06, p.y-.04)-h(p.x+.06, p.y+.04))*-1
        with tint(mb, FSNOW): mb.add(vs, [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(len(xs)-1) for j in range(m-1)], [uv(PLASTER, tri_wave(p.x*.31), tri_wave(p.y*.31)) for p in vs], [(lambda k: (min(1.15, .92*k), min(1.15, .96*k), min(1.2, 1.05*min(1.08, k))))(max(.70, min(1.18, g(p)+1.2*p.z))) for p in vs], smooth=True)
        def dent(x, y, a, b, rz, dark='#8FA9CF'):                                                  # impronta: fondo azzurro d'ombra e orlo chiaro
            k = L3(9, 6, 0)
            if not k: return
            with put(mb, x, y, h(x, y)+.006, rz):
                I = [Vector((math.cos(6.283*i/k)*a, math.sin(6.283*i/k)*b, 0)) for i in range(k)]; O = [p*1.32+Vector((0, 0, .016)) for p in I]; Q = [p*1.75-Vector((0, 0, .012)) for p in I]
                with tint(mb, dark): mb.add(I, [tuple(range(k))], [uv(PLASTER, .5+.3*p.x/a, .5+.3*p.y/b) for p in I], [.92]*k, smooth=False)
                with tint(mb, FSNOW): mb.add(I+O+Q, [(i, k+i, k+(i+1) % k, (i+1) % k) for i in range(k)]+[(k+i, 2*k+i, 2*k+(i+1) % k, k+(i+1) % k) for i in range(k)], [uv(PLASTER, .4, .4)]*(3*k), [(.70, .80, 1.)]*k+[1.10]*k+[.98]*k, smooth=True)
        if kind == 'b':
            for i in range(9):
                y = -1.84+i*.46; x = tr(y)+(.17 if i % 2 else -.17); a = math.degrees(math.atan2(tr(y+.1)-tr(y-.1), .2)); dent(x, y, .080, .066, -a); r_ = math.radians(-a)
                for dx, dy in ((-.085, .095), (-.032, .132), (.032, .132), (.085, .095)): dent(x+dx*math.cos(r_)-dy*math.sin(r_), y+dx*math.sin(r_)+dy*math.cos(r_), .024, .036, -a)
        if kind == 'c': [dent(R.uniform(-.06, .06)+(.13 if i % 2 else -.13), -1.75+.5*i, .058, .135, R.uniform(-8, 8)) for i in range(8)]
        if kind == 'a': [snow_heap(mb, R, R.uniform(-1.3, 1.3), R.uniform(-1.3, 1.3), R.uniform(.35, .7), R.uniform(.2, .35), R.uniform(.05, .11), 25) for _ in range(L3(4, 2, 0))]
        return mb, [((-2, -2, -.4), (2, 2, .02))]
    return go
def snow_drift(R):
    """Duna di neve portata dal vento, 4,6 x 2 m, alta 0,8: dorso lungo da un lato, cresta tagliente dall'altro."""
    mb = MB(); n, m = L3(28, 14, 7), L3(16, 8, 4); vs, cs = [], []
    for i in range(n+1):
        for j in range(m+1):
            u, v = i/n, j/m; q = math.sin(math.pi*u)**.8; c = .62+.10*math.sin(u*5); a = (v/c)**1.7 if v < c else max(0, 1-(v-c)/(1-c))**1.25; k = .80*q*a*(1+.22*n3((u*4, v*3, 2), 1.)); x, y = lerp(-2.3, 2.3, u), lerp(-1.1, .95, v)*(.55+.45*q)+.25*math.sin(u*4.2); vs.append(Vector((x, y, k-.05+.018*math.sin(v*26+u*9)*q*a))); cs.append((.98, 1.01, 1.06) if v < c else (.70, .81, 1.02))
    with tint(mb, FSNOW): mb.add(vs, [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)], [uv(PLASTER, tri_wave(p.x*.3), tri_wave(p.y*.4)) for p in vs], cs, smooth=True)
    [dead_grass(mb, R, x, y, 10, 1.1) for x, y in ((-1.5, -.5), (.4, -.9), (1.7, .5))]; return mb, [((-1.7, -.55, -.1), (1.7, .55, .42))]
def ice_cave(R):
    """Bocca della grotta di ghiaccio: roccia innevata 15 x 9 m con un arco di cristalli largo 7,6 m e alto 6, cavita' profonda 7 m chiusa in fondo. Fronte a y = 0, la cavita' va verso +Y; il retro si affoga nella rupe."""
    mb = MB(); aw, ah, D = 3.8, 6.0, 7.0; nA, nD = L3(30, 18, 10), L3(12, 7, 4); sd = 4.
    def arch(u, d):                                                                                # d 0 = bocca, 1 = fondo
        a = math.pi*u; k = 1-.30*d**1.5; j = .55*n3((math.cos(a)*2.6, math.sin(a)*2.6, d*4+sd), 1.)*(1-.4*(d < .02)); s_ = round(n3((u*9, d*5, 3), 1.)*4)/4*.35; return Vector((-math.cos(a)*(aw+j+s_)*k, d*D, max(-.1, math.sin(a)**.80*(ah+j+s_)*k*(1 if 0 < u < 1 else 0)-.10*(u in (0, 1)))))
    V_ = [arch(i/nA, j/nD) for j in range(nD+1) for i in range(nA+1)]; m = nA+1; o = getattr(mb, 't', None); mb.t = None; B_, G_, D_ = hx('#D8F6FF'), hx('#45C4E8'), hx('#0F5C86')
    def icol(p, q): d = p.y/D; t = max(0, min(1, p.z/ah)); c = [lerp(lerp(B_[i], G_[i], min(1, d*3)), D_[i], max(0, d-.30)/.70*(.35+.65*t)) for i in range(3)]; g = 1.+.9*max(0, 1-t*2.2)*d; return tuple(min(1.7, x*g*(.80+.42*((q*29) % 13)/12)) for x in c)
    F = [(j*m+i, (j+1)*m+i, (j+1)*m+i+1, j*m+i+1) for j in range(nD) for i in range(nA)]
    for q, f in enumerate(F):
        for tri in ((f[0], f[1], f[2]), (f[0], f[2], f[3])): P_ = [V_[i] for i in tri]; q_ = q*2+(tri[1] == f[2]); mb.add(P_, [(0, 1, 2)], [uv(PLASTER, tri_wave(p.x*.3+p.y*.2), tri_wave(p.z*.3)) for p in P_], [icol(p, q_) for p in P_], M_ICE, smooth=False)
    e = nD*m; c = Vector((0, D+.5, -.12)); [mb.add([V_[e+i+1], V_[e+i], c], [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [icol(V_[e+i+1], i), icol(V_[e+i], i), (.35, 1.1, 1.4)], M_ICE, smooth=False) for i in range(nA)]
    for i in range(L3(26, 13, 4)):                                                                 # fondo: due file di cristalli contro la parete
        x = lerp(-2.5, 2.5, (i+R.random())/L3(26, 13, 4)); ice_spike(mb, R, (x, D-.05-R.uniform(0, 1.0), 0), R.uniform(1.0, 3.4)*(1-.10*x*x), R.uniform(.24, .50), (R.uniform(-.12, .12), -.10), zr=(-1.2, 3.6))
    n2 = L3(9, 5, 3); vs = [Vector((lerp(-aw-.2, aw+.2, i/n2)*(1-.28*(j/n2)**1.5), lerp(-1.2, D+.3, j/n2), .03+.10*n3((i*.9, j*.9, 5), 1.)*(j > 0))) for j in range(n2+1) for i in range(n2+1)]   # pavimento gelato
    for j in range(n2):
        for i in range(n2): q = j*(n2+1)+i; P_ = [vs[k] for k in (q, q+1, q+n2+2, q+n2+1)]; mb.add(P_, [(0, 1, 2, 3)], [uv(PLASTER, .2+.6*(k in (1, 2)), .2+.6*(k > 1)) for k in range(4)], [tuple(x*(.86+.3*((q*7) % 5)/4) for x in (lerp(.62, .10, j/n2), lerp(.86, .62, j/n2), lerp(1.0, .86, j/n2)))]*4, M_ICE, smooth=False)
    mb.t = o
    for i in range(L3(38, 22, 9)):                                                                 # ghiera di cristalli attorno alla bocca, puntati verso l'interno e in avanti
        u = (i+R.uniform(.1, .9))/L3(38, 22, 9); p = arch(u, 0); d = Vector((p.x, 0, p.z-1.6)).normalized(); h = R.uniform(.55, 1.35); r = R.uniform(.16, .34); a = math.degrees(math.atan2(d.x, d.z))+R.uniform(-22, 22)
        with put(mb, p.x+d.x*.20, R.uniform(-.30, .25), p.z+d.z*.20, 0, R.uniform(8, 38), a): ice_spike(mb, R, (0, 0, -.3), h, r, zr=(-.5, h*.9))
    for i in range(L3(26, 12, 4)):                                                                 # stalattiti
        u = R.uniform(.20, .80); d = R.uniform(.04, .75); p = arch(u, d); h = R.uniform(.5, 1.6)*(1-.4*d)
        with put(mb, p.x*.97, p.y, p.z*.985+.15, 0, 180): ice_spike(mb, R, (0, 0, 0), h, R.uniform(.09, .20), n=5, zr=(-h*.6, h*1.0))
    for i in range(L3(22, 12, 5)): sg = R.choice((-1, 1)); d = R.uniform(0, .9); ice_spike(mb, R, (sg*aw*(1-.28*d**1.5)*R.uniform(.74, .96), d*D, 0), R.uniform(.35, 1.5), R.uniform(.14, .36), (-sg*R.uniform(0, .25), -.1), zr=(-.3, 1.7))
    nU, nV = L3(76, 36, 12), L3(18, 9, 3); cr = crag(R, -8, 8, -.4, 9.4, (1.15, 1.55), amp=.50)     # roccia: dalla ghiera al profilo esterno, poi il dorso
    def rocky(u, v):
        u = min(1, max(0, u)); i = arch(u, 0); a = math.pi*u; q = 1+.13*n3((math.cos(a)*1.9, math.sin(a)*1.9, 6), 1.); X = -math.copysign(abs(math.cos(a))**.74, math.cos(a))*7.2*q; Z = 8.3*math.sin(a)**.62*q-(.2 if u in (0, 1) else 0)
        x, z = lerp(i.x*1.04, X, v), lerp(i.z*1.03, Z, v); return Vector((x, -.60*math.sin(math.pi*v)-.35+2.1*v**2-cr(x, z)[0]*min(1, .25+v*3)+.10*n3((x*1.9, z*1.9, 3), 1.), z))
    W = [[rocky(i/nU, j/nV) for j in range(nV+1)] for i in range(nU+1)]; T_ = [[cr(p.x, p.z)[1:] for p in c_] for c_ in W]; rock_grid(mb, R, W, T_, flip=(lambda q: (q[1]-q[0]).cross(q[2]-q[0]).y > 0)([W[nU//2][nV//2], W[nU//2+1][nV//2], W[nU//2][nV//2+1]]))
    for u in [R.uniform(.12, .88) for _ in range(L3(11, 6, 0))]: p = rocky(u, .10); icicles(mb, R, p.x-.35, p.x+.35, p.y-.10, p.z+.05, 5)
    nB = L3(12, 6, 2); B_, TB = [], []                                    # dorso che va indietro nella rupe: gobbe di neve e roccia che affiora
    for i in range(nU+1):
        a = W[i][nV]; c_ = []
        for j in range(nB+1):
            t = j/nB; g = min(1, t*4); x = a.x*(1-.05*t); y = a.y+(D+2.8)*t; c_.append(Vector((x+g*.35*n3((a.z*.5, y*.5, 4), 1.), y, max(-.3, a.z+g*(.42*min(1, max(0, a.z)/3)-cr(x*1.0, y*.9)[0]*.75+.75*n3((x*.38, y*.38, 7), 1.))))))
        B_.append(c_); TB.append([cr(p.x, p.y)[1:] for p in c_])
    rock_grid(mb, R, B_, TB, .52, flip=(lambda q: (q[1]-q[0]).cross(q[2]-q[0]).z < 0)([B_[nU//2][1], B_[nU//2+1][1], B_[nU//2][2]]))
    snow_on(mb, R, rocky, 14, (.20, .80), (.80, .97), (.012, .028), (.05, .10), .18)
    for _ in range(L3(26, 10, 2)): p = rocky(R.uniform(.12, .88), R.uniform(.35, .95)); [blade(mb, R, (p.x+R.gauss(0, .25), p.y-.18, p.z), R.uniform(.2, .55), L3(.03, .05, .1), R.uniform(.4, 1.2), R.uniform(0, 6.28), 1, 1.) for _ in range(L3(8, 4, 2))]
    for sg in (-1, 1): 
        for x, y, s_ in ((4.6, -.9, .85), (5.6, -1.1, 1.05), (6.7, -.7, .9), (4.1, -1.6, .42), (6.1, -1.9, .5)):
            with put(mb, sg*x, y, 0, R.uniform(0, 180)): slate(mb, lambda: boulder(mb, R, (0, 0, -.1), (s_*2., s_*1.6, s_*1.5), rough=.15))
            snow_heap(mb, R, sg*x, y, s_*.86, s_*.70, s_*.50, 0, s_*.98)
    [ice_spike(mb, R, (sg*x, y, 0), h, r, (sg*.15, -.12)) for sg, x, y, h, r in ((1, 3.6, -1.3, 1.9, .50), (1, 4.4, -1.8, 1.1, .36), (-1, 3.7, -1.2, 1.5, .44), (-1, 3.2, -1.9, .7, .28), (1, 3.0, -2.0, .6, .25))]
    blade(mb, R, (4.2, -1.2, -.05), .3, .02, .4, 0, 1, 1.); k = 14; C_ = [arch(i/k, d) for d in (0, .5, 1) for i in range(k+1)]; Fc = [(j*(k+1)+i, j*(k+1)+i+1, (j+1)*(k+1)+i+1, (j+1)*(k+1)+i) for j in range(2) for i in range(k)]; Fc += [(2*(k+1)+i, 2*(k+1)+i+1, len(C_)) for i in range(k)]
    ro = [((sg*4.0-(3.5 if sg < 0 else 0), -.6, -.1), (sg*4.0+(3.5 if sg > 0 else 0), 1.4, 6.0), 'rot', 0) for sg in (-1, 1)]
    return mb, [('mesh', C_+[c], Fc), ((-aw, -1.2, -.3), (aw, D+.5, .05), 'rot', 0)]+ro
def snow_stairs(R, mb=None):
    """Scala nella neve: gradoni di pietra larghi 1,9 m, sale 2,4 m in 4 m verso +Y, neve ai lati, pali e corda. Le rampe si mettono in fila. Origine al piede."""
    mb = mb or MB(); n, H, L, hw = 12, 2.4, 4., .95
    for i in range(n):
        k = 2 if i % 3 else 1; cut = [-hw, R.uniform(-.25, .25), hw] if k == 2 else [-hw, hw]
        for a, b in zip(cut, cut[1:]):
            with tint(mb, R.choice(FROCK+('#8A8078', '#9A9088'))): cut_box(mb, a+.01+R.uniform(0, .07), b-.01-R.uniform(0, .07), L*i/n-R.uniform(0, .05), L*(i+1)/n+.08, H*(i+1)/n+R.uniform(-.008, .008), H/n+.16, R.uniform(.92, 1.22), .035)
        if C.lod < 2: snow_heap(mb, R, R.choice((-1, 1))*R.uniform(.45, .8), L*(i+.55)/n, .30, .13, .035, 0, H*(i+1)/n-.005)
    f = lambda sg: (lambda t: Vector((sg*(hw+.20+R.uniform(-.05, .12)), L*t, H*t-.02))); [snow_strip(mb, R, f(sg), 13, (.24, .42), .22) for sg in (-1, 1)]
    for sg in (-1, 1):                                                                             # letto di neve ai fianchi
        q = [Vector((sg*(hw-.05), 0, -.25)), Vector((sg*(hw+.75), -.1, -.25)), Vector((sg*(hw+.75), L, H-.35)), Vector((sg*(hw-.05), L, H+.02))]
        with tint(mb, FSNOW): mb.add(q, [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .8, .2), uv(PLASTER, .8, .8), uv(PLASTER, .2, .8)], [(.8, .88, 1.)]*4, smooth=False)
        rope_line(mb, R, [Vector((sg*(hw+.24), y, H*y/L)) for y in (.45, 1.78, 3.11)], .10, .022, (.92,), True, .062, .35)
        [f_rocks(mb, R, [(sg*(hw+.55), .1)], (.22, .3), .6)]
    dead_grass(mb, R, 1.35, .1); dead_grass(mb, R, -1.4, .2); return mb, [((-hw-.15, 0, -.4), (hw+.15, L, 0), 0., H)]
def rock_tufts(mb, R, P_, k):
    for _ in range(L3(k, k//3, 0)):
        p = P_[R.randrange(1, len(P_)-1)][R.randrange(1, len(P_[0])-1)]; [blade(mb, R, (p.x+R.gauss(0, .10), p.y+R.gauss(0, .06), p.z-.03), R.uniform(.18, .48), .026, R.uniform(.5, 1.3), R.uniform(0, 6.28), 1, 1.) for _ in range(L3(8, 4, 0))]
def cliff_corner(R):
    """Angolo sporgente della rupe: unisce un modulo da 6 m che guarda -Y (finisce in x 0) a uno che guarda +X (comincia in y 4). Stesso profilo ai capi, piano alto a 7,4."""
    mb = MB(); H = 7.4; f = crag(R, -3, 3, -.4, H, (1.0, 1.75), 6., random.Random(77), .66); nu, nz = L3(34, 17, 7), L3(38, 19, 7); P_, T_ = [], []
    for i in range(nu+1):
        u = i/nu; w = min(1, min(u, 1-u)/.15); a, b = [], []
        for j in range(nz+1):
            z = lerp(-.3, H, j/nz); d, t, e = f(6*u-3, z); r = 4+d+.10*n3((u*10*w, z*1.7, 3), 1.)*w-1.15*max(0, z/H)**1.6+w*.5*n3((u*2.4, z*.4, 25), 1.); g = (u+w*.016*n3((u*18, z*3, 1), 1.))*math.pi/2; a.append(Vector((r*math.sin(g), 4-r*math.cos(g), z))); b.append((t, e))
        P_.append(a); T_.append(b)
    rock_grid(mb, R, P_, T_); C0 = Vector((0, 4, H))
    for q0, q1, h0, h1 in ((1.10, 1.11, -.16, .06), (1.11, .97, .06, .20), (.97, .55, .20, .08), (.55, 0, .08, 0)):        # cornice e manto di neve a ventaglio
        for i in range(nu):
            V_ = [C0+(P_[k][nz]-C0)*(q if q < 1 else 1+(q-1)*(.75+.5*n3((k*24/nu*.5, 2, 1), 1.)))+Vector((0, 0, h)) for k, q, h in ((i, q0, h0), (i+1, q0, h0), (i+1, q1, h1), (i, q1, h1))]; V_ = V_[:3] if q1 == 0 else V_
            with tint(mb, FSNOW): mb.add(V_, [tuple(range(len(V_)))], [uv(PLASTER, .1+.8*(k in (1, 2)), .1+.8*(k > 1)) for k in range(len(V_))], [(.96, 1.0, 1.05)]*len(V_), smooth=False)
    for i in range(nu):
        a, b = P_[i][nz], P_[i+1][nz]; q = lambda p: C0+(p-C0)*1.10+Vector((0, 0, -.16))
        with tint(mb, FSNOW): mb.add([a, b, q(b), q(a)], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3)]*4, [(.55, .66, .90)]*4, smooth=False)
    end_wall(mb, R, P_[0], Vector((0, 1, 0)), Vector((-1, 0, 0)), '#716D70'); end_wall(mb, R, P_[-1], Vector((-1, 0, 0)), Vector((0, 1, 0)), '#716D70')
    rock_tufts(mb, R, P_, 18); snow_strip(mb, R, lambda t: Vector((4.25*math.sin(lerp(.1, 1.47, t)), 4-4.25*math.cos(lerp(.1, 1.47, t)), -.06)), 9, (.40, .85), .42)
    f_rocks(mb, R, [(r*math.sin(g), 4-r*math.cos(g)) for r, g in [(R.uniform(5.0, 5.8), R.uniform(.15, 1.4)) for _ in range(6)]], (.22, .55), .7)
    k = 8; A_ = [(4-e, z) for e, z in ((-.1, -.3), (.25, 2.5), (.75, 5.2), (1.1, H))]; V = [(r*math.sin(i/k*math.pi/2), 4-r*math.cos(i/k*math.pi/2), z) for r, z in A_ for i in range(k+1)]; n = k+1
    F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(3) for i in range(k)]+[(3*n+i, 3*n+i+1, len(V)) for i in range(k)]; return mb, [('mesh', V+[(0, 4, H)], F)]
def cliff_stairs(R):
    """Costone di roccia con la scala innevata: 12 m verso +Y, da quota 0 al piano alto (7,2 + un gradino). Sotto e ai lati e' roccia piena, cosi' la scala nasce dalla rupe. Origine al piede della scala."""
    mb = MB(); L, H = 12., 7.2; f = crag(R, -7, 7, -1, 13, (1.05, 1.6), amp=.45); nu, ny = L3(46, 24, 10), L3(44, 22, 8); P_, T_ = [], []
    def pt(u, y):
        h = max(.10, .6*y); sg = -1 if u < 0 else 1; a = abs(u); B = .5+.5*min(1, h/3)
        if a < .28: t = a/.28; x, z, o = 1.75*t, h-.34+.42*t**3, 0
        else: t = (a-.28)/.72; x, z, o = 1.75+(.45+.40*h)*t**1.25, lerp(h+.08, -.3, t**.85), min(1, t*5)
        d, tn, e = f(sg*x+(20 if 0 else 0), z+y*.55); return Vector((sg*(x+o*B*(d+.35+.14*n3((sg*3, y*1.6, z*1.6), 1.))), y-.5+o*.22*n3((y*2, z*2, sg*4), 1.), z+(.10*n3((y*1.3, u*5, 2), 1.) if a > .2 else 0))), (tn, e)
    for i in range(nu+1):
        q = [pt(-1+2*i/nu, (L+1.0)*j/ny) for j in range(ny+1)]; P_.append([a for a, _ in q]); T_.append([b for _, b in q])
    rock_grid(mb, R, P_, T_, snow_=.60); foot = [P_[i][0] for i in range(nu+1)]; c = Vector((0, -.5, -.3))
    for i in range(nu): mb.add([foot[i+1], foot[i], c], [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [tuple(x*.8 for x in hx('#716D70'))]*3, smooth=False)
    for k in range(3):
        with put(mb, 0, 4*k, 2.4*k): m2, _ = snow_stairs(R, mb)
    rock_tufts(mb, R, P_, 40)
    for sg in (-1, 1): snow_strip(mb, R, lambda t: Vector((sg*(2.35+4.4*t*.72), .3+10.6*t, -.06)), 11, (.4, .8), .36); f_rocks(mb, R, [(sg*(2.9+4.6*t*.72), .2+10*t) for t in (.05, .22, .45, .7)], (.25, .55), .7)
    V = [(sg*x, y, z) for y, x1, x2, h in ((-.5, 1.75, 2.2, 0.), (5.5, 1.75, 3.7, 3.3), (12.5, 1.75, 5.3, 7.4)) for sg, x, z in ((-1, x2, -.3), (-1, x1, h), (1, x1, h), (1, x2, -.3))]
    F = [(j*4+i+1, j*4+i, (j+1)*4+i, (j+1)*4+i+1)[::-1] for j in range(2) for i in range(3)]; F = [F[k] for k in (0, 2, 3, 5)]+[(0, 1, 2, 3)[::-1]]
    return mb, [('mesh', V, F), ((-1.75, 0, -.4), (1.75, L+.34, 0), 0., 7.4), ((-1.75, L+.34, 6.6), (1.75, L+.9, 7.4))]
def height_mass(mb, R, W, D, H, sd, n, ridge, col, snow_, moss_, amp, base=-.4, pw=1.25, peaks=((0, 0, 1.),), sealed=False, **kw):
    """Massa di roccia, neve o ghiaccio su pianta ovale W x D, alta H: creste, spalle e canaloni; il bordo scende a base."""
    q = L3(n, n//2, n//4); cr = crag(R, -W/2, W/2, -D/2, D/2, (W/11, D/9), amp=amp); P_, T_ = [], []
    def pt(i, j):
        u, v = 2*i/q-1, 2*j/q-1; a, b = u*math.sqrt(1-v*v/2), v*math.sqrt(1-u*u/2); x, y = a*W/2, b*D/2; e = max(0, 1-a*a-b*b)
        k = max(p*max(0, 1-((a-px)**2+(b-py)**2)**.5)**pw for px, py, p in peaks); rd = 1-abs(n3((a*2.3+sd, b*2.3, sd), 1.))*2.0; f2 = 1-abs(n3((a*5.5, b*5.5+sd, 3), 1.))*2
        d, t, g = cr(x, y); z = base+(H-base)*min(1, e*4)*k*(1-ridge+ridge*(.65*rd+.35*f2))+d*min(1, e*5)*(1 if amp else 0); s_ = .02*W*min(1, e*3)
        return Vector((x+s_*n3((a*6, b*6, sd+5), 1.), y+s_*n3((a*6, b*6, sd+8), 1.), max(base, z))), (t, g)
    for i in range(q+1):
        c_ = [pt(i, j) for j in range(q+1)]; P_.append([a for a, _ in c_]); T_.append([b for _, b in c_])
    rock_grid(mb, R, P_, T_, snow_, col, False, moss_, min(1, 14/W), **kw); snow_blanket(mb, R, P_, min(.9, .075*H+.08), edge=.46 if W < 40 else .42, sealed=sealed); return P_
def mass_mesh(P_, k):
    I = list(range(0, len(P_)-1, k))+[len(P_)-1]; n = len(I); V = [tuple(P_[i][j]) for i in I for j in I]; return ('mesh', V, [(a*n+b, (a+1)*n+b, (a+1)*n+b+1, a*n+b+1) for a in range(n-1) for b in range(n-1)])
def snow_hill(R):
    """Dosso innevato di 14 x 11 m, alto 3,6 m, con rocce che affiorano: sul piano alto delle rupi o dietro al campo. I fianchi sono troppo ripidi per salirci."""
    mb = MB(); P_ = height_mass(mb, R, 14, 11, 3.8, 3.7, 56, .42, '#716D70', .84, .10, .46, pw=.85, peaks=((-.15, .1, 1.), (.45, -.2, .62))); rock_tufts(mb, R, P_, 34); return mb, [mass_mesh(P_, L3(4, 2, 1))]
def mountain(kind):
    def go(R):
        """Montagna innevata da sfondo, oltre il mare o dietro la costa. a = 90 m larga e 38 alta, b = 70 x 26 con due cime. Solo sfondo: collisione a blocco."""
        mb = MB(); W, D, H, sd, pk = (90, 60, 46, 1.3, ((-.08, .05, 1.), (.42, -.05, .66), (-.50, .10, .52))) if kind == 'a' else (70, 48, 34, 8.1, ((-.25, 0, 1.), (.30, .08, .86), (.62, -.1, .45)))
        height_mass(mb, R, W, D, H, sd, 92, .55, '#6A6C82', .84, -2, 2.4, -2, 1.15, pk); return mb, [((-W*.3, -D*.3, -2), (W*.3, D*.3, H*.3), 'rot', 0)]
    return go
def iceberg(kind):
    def go(R):
        """Iceberg che galleggia: quota 0 = pelo dell'acqua. a = 15 m con una guglia, alto 7; b = 10 m a tavola inclinata."""
        mb = MB(); W, D, H, sd, pk, pw = (15, 11, 8.6, 2.2, ((-.18, .05, 1.), (.40, -.10, .50)), .95) if kind == 'a' else (10.5, 8, 3.4, 6.4, ((.2, 0, 1.), (-.4, .1, .8)), .45)
        P_ = height_mass(mb, R, W, D, H, sd, 48, .30, '#79B7D6', .66, -2, .62 if kind == 'a' else .40, -.9, pw, pk)
        for _ in range(L3(9, 5, 0)): a = R.uniform(0, 6.28); ice_slab(mb, R, math.cos(a)*(W/2+R.uniform(.2, 1.8)), math.sin(a)*(D/2+R.uniform(.2, 1.5)), R.uniform(.4, 1.1), R.uniform(.3, .8), .10, .5, R.uniform(0, 180), R.uniform(-4, 4))
        return mb, [mass_mesh(P_, L3(6, 3, 2))]
    return go
def snow_rock(kind):
    def go(R):
        """Scoglio spaccato e innevato con erba secca. a = 3,4 x 2,8 m, alto 1,9; b = basso e largo, alto 0,8."""
        mb = MB(); W, D, H, sd, pk = (3.5, 2.9, 2.3, 4.2, ((-.12, .1, 1.), (.45, -.15, .62), (-.55, -.3, .45))) if kind == 'a' else (2.6, 1.9, 1.0, 9.3, ((-.3, .05, 1.), (.42, -.1, .72)))
        P_ = height_mass(mb, R, W, D, H, sd, 38, .34, '#77706C', .80, .14, .30 if kind == 'a' else .17, -.25, .62, pk, sealed=True); rock_tufts(mb, R, P_, 12)
        for a, h_ in ((-1.25, .95), (-.95, .55), (2.2, .75), (.9, .5)): ice_spike(mb, R, (W*.50*math.cos(a), D*.50*math.sin(a), -.08), h_*(1 if kind == 'a' else .65), h_*.34, (math.cos(a)*.45, math.sin(a)*.45), zr=(-.3, h_*1.2))
        f_rocks(mb, R, [(W*.56*math.cos(a), D*.56*math.sin(a)) for a in (-.6, -1.9, .5, 2.8)], (.20, .46), .5); snow_strip(mb, R, lambda t: Vector((W*.50*math.cos(6.28*t), D*.50*math.sin(6.28*t), -.06)), 11, (.30, .60), .16)
        [dead_grass(mb, R, x*W*.55, y*D*.55, 14, 1.2) for x, y in ((.8, -.6), (-.85, -.5), (.2, -1.))]; return mb, [mass_mesh(P_, L3(5, 3, 2))]
    return go
def floe_supplies(R):
    """Provviste sulla neve: rotoli di pelle, legna legata, barile e cesta."""
    mb = MB(); [hide_roll(mb, R, *q) for q in (((-.55, .10, 0), .95, .20, HIDES[2], 8), ((-.50, -.30, 0), .80, .17, HIDES[0], -6), ((-.52, -.08, .30), .85, .17, '#9A7A58', 3))]
    with tint(mb, FWOOD): [log(mb, R, (.55+R.uniform(-.03, .03), -.55+R.uniform(-.05, .05), z+.08), (.55+x+R.uniform(-.03, .03), .45, z+.08), .070, .062, wob=.14) for x, z in ((0, 0), (.16, 0), (.32, 0), (.08, .13), (.24, .13), (.16, .26))]
    goods(mb, R, 0, (('barrel', .05, .55), ('basket', 1.15, .05))); snow_strip(mb, R, lambda t: Vector((1.1*math.cos(6.28*t), .75*math.sin(6.28*t), -.04)), 8, (.18, .32), .09); return mb, [((-1.0, -.5, 0), (1.05, .75, .55))]
def whale_bones(R):
    """Scheletro di balena mezzo sepolto, 20 x 6,6 m, alto 5,4: nove coppie di costole, spina che affiora, cranio e mandibole verso -Y. Si cammina fra le costole, ai due lati della spina."""
    mb, bx, n = MB(), [], 9; Y0, step = -4.6, 1.42; wide = lambda i: 3.05*math.sin(math.pi*(.20+.62*i/(n-1)))**.7
    for i in range(n):
        y = Y0+step*i; w = wide(i); H = 5.3*(w/3.05)**1.25
        for sg in (-1, 1):
            broken = (i, sg) in ((2, 1), (6, -1), (8, 1)); j, lean = R.uniform(-.14, .14), R.uniform(.25, .60); T = (0, .10, .24, .40, .56, .70, .80)[:4 if broken else 7]
            P_ = [(sg*(w*math.cos(math.pi*.5*t)**.62+.30*math.sin(math.pi*t)*(1-t)), y+j+lean*t*t*2, H*math.sin(math.pi*.5*t)**1.05-(.35 if t == 0 else 0)) for t in T]
            r = (.17, .20, .19, .17, .14, .11, .05); bone(mb, R, P_, r[:len(P_)-1]+(.10 if broken else .045,), flat=.72); x, _, _ = P_[0]
            snow_heap(mb, R, x*1.02, y+j, R.uniform(.55, .95), R.uniform(.45, .75), R.uniform(.22, .42), R.uniform(0, 90)); bx.append(((x-.22, y+j-.22, -.3), (x+.22, y+j+.22, 2.2), 'rot', 0))
            if not broken:
                for t in (.52, .62, .72)[:L3(3, 1, 0)]:                                              # ghiaccioli sotto la curva della costola
                    q = Vector(P_[-3]).lerp(Vector(P_[-2]), (t-.52)*4)
                    with put(mb, q.x, q.y, q.z-.10, 0, 180): ice_spike(mb, R, (0, 0, 0), R.uniform(.22, .55), .045, n=4, zr=(-.2, .6))
        if broken := i in (2, 8): bone(mb, R, [(w*.35, y+.7, .10), (w*.75, y+1.0, .22), (w*1.1, y+.8, .08)], (.12, .13, .05), flat=.72)
    for i in range(L3(16, 12, 7)):                                                                 # la spina esce dalla neve e ci rientra verso la coda
        k = i/(L3(16, 12, 7)-1); y = lerp(-5.6, 9.2, k); z = .34*math.sin(math.pi*min(1, k*1.15))-.06; q = lerp(1.25, .62, k)*R.uniform(.92, 1.06)
        with put(mb, R.uniform(-.08, .08), y, z, R.uniform(-9, 9), s=q), tint(mb, BONE):
            with put(mb, 0, -.26, .06, 0, -90): lathe(mb, [(0, 0, .8), (.26, 0, .9), (.20, .20, .8), (.27, .48, 1.0), (0, .52, .95)], PLASTER, n=L3(11, 7, 5))
            if C.lod < 2: bone(mb, R, [(0, 0, .22), (0, .05, .55), (0, .20, .86)], (.12, .09, .05), flat=.45); [bone(mb, R, [(0, 0, .05), (sg*.40, .04, .10), (sg*.68, .14, .02)], (.10, .08, .04), flat=.5) for sg in (-1, 1)]
    bx.append(((-.45, -5.8, -.3), (.45, 6.8, .55), 'rot', 0))
    with put(mb, .10, -7.5, -.12, 6), tint(mb, BONE):                                              # cranio: volta larga, muso lungo, orbite
        boulder(mb, R, (0, .35, .15), (2.7, 2.1, 1.75), rough=.10); boulder(mb, R, (0, -1.25, .10), (1.55, 2.7, 1.15), rough=.09); [boulder(mb, R, (sg*1.15, -.15, .10), (.85, 1.1, 1.0), rough=.12) for sg in (-1, 1)]
    with put(mb, .10, -7.5, -.12, 6): [bone(mb, R, [(sg*1.05, .2, .2), (sg*1.75, -1.4, .28), (sg*1.70, -3.2, .42), (sg*.95, -4.7, .55), (sg*.12, -5.35, .62)], (.20, .26, .23, .18, .10), flat=.8) for sg in (-1, 1)]
    bx += [((-1.35, -8.6, -.3), (1.5, -6.4, 1.35), 'rot', 0), ((-1.9, -12.9, -.3), (2.2, -8.6, .72), 'rot', 0)]
    for sg, y in ((-1, -7.4), (1, -8.2), (.4, -9.8), (-.6, -6.0)): snow_heap(mb, R, sg*1.5, y, R.uniform(1.0, 1.6), R.uniform(.7, 1.1), R.uniform(.30, .55), R.uniform(0, 90))
    snow_strip(mb, R, lambda t: Vector((R.uniform(-.5, .5), lerp(-5, 9.6, t), -.02)), 16, (.35, .75), .24); [dead_grass(mb, R, x, y, 12, 1.2) for x, y in ((2.9, -4.2), (-3.2, 1.0), (2.2, 6.4), (-1.9, -8.8))]
    return mb, bx
def serac(kind):
    def go(R):
        """Torri di ghiaccio azzurro coperte di neve. a = gruppo di 6,4 x 5,2 m, alto 5,6; b = gradino lungo 9,4 x 3,8 m, alto 2,5."""
        mb = MB(); a_ = kind == 'a'; W, D, H, sd, pk = (6.6, 5.4, 6.4, 5.1, ((-.25, .05, 1.), (.36, -.12, .72), (.05, .45, .56))) if a_ else (9.6, 4.0, 3.0, 2.7, ((-.5, 0, 1.), (0, .1, .86), (.5, -.05, .96)))
        P_ = height_mass(mb, R, W, D, H, sd, 52, .30, '#69B2DA', .70, -2, .44 if a_ else .34, -.4, .34 if a_ else .26, pk, sealed=True)
        for i in range(L3(15, 8, 2)): a = 6.28*(i+R.random()*.7)/L3(15, 8, 2); ice_spike(mb, R, (math.cos(a)*W*.50, math.sin(a)*D*.50, -.05), R.uniform(.35, 1.5 if a_ else .9), R.uniform(.18, .42), (math.cos(a)*.22, math.sin(a)*.22))
        for i in range(L3(6, 4, 0)): a = R.uniform(0, 6.28); ice_slab(mb, R, math.cos(a)*(W/2+.5), math.sin(a)*(D/2+.5), R.uniform(.5, 1.0), R.uniform(.35, .7), R.uniform(.15, .45), .5, R.uniform(0, 180), R.uniform(-16, 16))
        snow_strip(mb, R, lambda t: Vector((W*.50*math.cos(6.28*t), D*.52*math.sin(6.28*t), -.06)), 15, (.40, .85), .26); return mb, [mass_mesh(P_, L3(5, 3, 2))]
    return go
def ice_arch(R):
    """Arco di ghiaccio scavato dal vento: luce di 6,6 x 4,6 m, larghezza totale 11 m, alto 6,6. Si passa sotto lungo Y."""
    mb = MB(); nU, nV = L3(64, 32, 13), L3(30, 15, 7)
    def pt(u, v):
        a, g = math.pi*u, 2*math.pi*v; r = lerp(1.85, .80, math.sin(a)**.8); c = Vector((-math.cos(a)*4.6, .5*math.sin(a*2), math.sin(a)**.85*5.5-.4)); out = Vector((-math.cos(a), 0, math.sin(a)*.9+.02)).normalized()
        q = 1+.34*n3((c.x*.55+math.cos(g)*1.1, c.z*.55, math.sin(g)*1.1+3), 1.)+.34*round(4*n3((c.x*1.0+math.cos(g)*1.7, c.z*.8, math.sin(g)*1.9+7), 1.))/4+.20*abs(n3((c.x*2.3+math.cos(g)*2.6, c.z*1.1, math.sin(g)*2.8), 1.)); return c+(out*math.cos(g)+Vector((0, 1.25, 0))*math.sin(g))*r*q
    P_ = [[pt(i/nU, (j % nV)/nV) for j in range(nV+1)] for i in range(nU+1)]; T_ = [[(1.0+.50*n3((p.x*.8, p.y*.8, p.z*.5), 1.)+.22*max(0, 1-p.z/3), .4) for p in c_] for c_ in P_]; m = P_[nU//2]; e = (P_[nU//2+1][0]-m[0]).cross(m[1]-m[0]).z
    rock_grid(mb, R, P_, T_, .62, '#7CC6E6', e < 0, -2, mat=M_ICE); snow_blanket(mb, R, P_, .24, e < 0, .62)
    for i in range(L3(46, 24, 0)):                                                                 # cristalli che escono dalla volta, coricati lungo l'arco
        u, v = (i+R.random())/L3(46, 24, 1), R.choice((R.uniform(.55, .95), R.uniform(.05, .45)))*1.; u = min(.97, max(.03, u)); p = pt(u, v); c = pt(u, v+.5).lerp(p, .5); d = (p-c).normalized(); h = R.uniform(.45, 1.25)
        tang = (pt(min(1, u+.03), v)-pt(max(0, u-.03), v)).normalized()*(1 if u < .5 else -1); ax = (d*.55+tang*.8).normalized()
        ice_spike(mb, R, p-d*.30, h*max(.35, ax.z) if ax.z > .25 else h*.45, R.uniform(.20, .40), (ax.x/max(.45, ax.z), ax.y/max(.45, ax.z)), zr=(p.z-1.1, p.z+.9))
    for sg in (-1, 1):                                                                             # blocchi di ardesia ai piedi, con il loro cappello di neve
        for x, y, s_ in ((5.9, -1.1, 1.15), (4.2, -1.55, .70), (6.3, .9, .95), (3.9, 1.4, .55)):
            with put(mb, sg*x, y, 0, R.uniform(0, 180)): slate(mb, lambda: boulder(mb, R, (0, 0, -.1), (s_*1.5, s_*1.15, s_*1.2), rough=.17))
            snow_heap(mb, R, sg*x, y, s_*.66, s_*.52, s_*.34, 0, s_*.82)
    for i in range(L3(22, 10, 3)):                                                                 # ghiaccioli sotto la volta
        p = pt(R.uniform(.24, .76), .5+R.uniform(-.10, .10))
        with put(mb, p.x, p.y, p.z+.12, 0, 180): ice_spike(mb, R, (0, 0, 0), R.uniform(.35, 1.15), R.uniform(.06, .14), n=5, zr=(-.5, 1.1))
    for sg in (-1, 1):
        [ice_spike(mb, R, (sg*R.uniform(3.9, 6.2), R.uniform(-1.9, 1.9), -.05), R.uniform(.4, 1.5), R.uniform(.18, .38), (sg*.2, R.uniform(-.2, .2))) for _ in range(L3(8, 5, 2))]
        snow_strip(mb, R, lambda t: Vector((sg*(4.7+1.9*math.cos(6.28*t)), 2.1*math.sin(6.28*t), -.05)), 10, (.40, .80), .28)
    I, J = range(0, nU+1, L3(4, 2, 1)), range(0, nV+1, L3(4, 2, 1)); I = sorted({*I, nU}); J = sorted({*J, nV}); k = len(J)
    return mb, [('mesh', [tuple(P_[i][j]) for i in I for j in J], [(a*k+b, (a+1)*k+b, (a+1)*k+b+1, a*k+b+1) for a in range(len(I)-1) for b in range(k-1)])]
def rock_tor(R):
    """Torrione di roccia spaccata con cenge di neve, 7,4 x 5,8 m, alto 5,6: spezza i pendii del piano alto."""
    mb = MB(); W, D = 7.6, 6.0; P_ = height_mass(mb, R, W, D, 6.6, 6.9, 54, .40, '#77706C', .74, .12, .62, -.6, .40, ((-.22, .10, 1.), (.40, -.18, .66), (.02, -.52, .46)), sealed=True); rock_tufts(mb, R, P_, 26)
    for a, h_ in ((-.9, 2.6), (-.7, 1.5), (-1.15, 1.2), (2.3, 1.9), (2.55, 1.0), (.25, 1.3)): ice_spike(mb, R, (W*.47*math.cos(a), D*.47*math.sin(a), -.1), h_*R.uniform(.85, 1.15), h_*.20, (math.cos(a)*.38, math.sin(a)*.38), zr=(-.4, h_*1.1))
    f_rocks(mb, R, [(W*.54*math.cos(a), D*.54*math.sin(a)) for a in (-.4, -1.2, -2.2, .7, 1.7, 2.8)], (.35, .85), .7); snow_strip(mb, R, lambda t: Vector((W*.50*math.cos(6.28*t), D*.50*math.sin(6.28*t), -.06)), 15, (.45, .95), .28)
    return mb, [mass_mesh(P_, L3(5, 3, 2))]
FLOE = {"floe_whale_bones": whale_bones, "floe_serac_a": serac('a'), "floe_serac_b": serac('b'), "floe_ice_arch": ice_arch, "floe_rock_tor": rock_tor,
        "floe_bone_hall": bone_hall, "floe_tent_a": hide_tent('a'), "floe_tent_b": hide_tent('b'), "floe_sod_house": sod_house, "floe_fish_rack": floe_rack, "floe_sled": floe_sled, "floe_windbreak_300": floe_windbreak('a'), "floe_windbreak_corner": floe_windbreak('corner'),
        "floe_cairn": floe_cairn, "floe_brazier": floe_brazier, "floe_banner_post": floe_banner_post, "floe_ice_cave": ice_cave, "floe_snow_stairs": snow_stairs, "floe_shelf_edge_400_a": shelf_edge('a'), "floe_shelf_edge_400_b": shelf_edge('b'),
        "floe_ice_plate_a": ice_plates('a'), "floe_ice_plate_b": ice_plates('b'), "floe_ice_crystals_a": ice_cluster('a'), "floe_ice_crystals_b": ice_cluster('b'), "floe_snow_rock_a": snow_rock('a'), "floe_snow_rock_b": snow_rock('b'), "floe_supplies": floe_supplies,
        "floe_cliff_600_a": cliff('a'), "floe_cliff_600_b": cliff('b'), "floe_snow_ground_400_a": snow_ground('a'), "floe_snow_ground_400_b": snow_ground('b'), "floe_snow_ground_400_c": snow_ground('c'), "floe_snow_drift": snow_drift, "floe_cliff_corner": cliff_corner, "floe_cliff_stairs": cliff_stairs, "floe_snow_hill": snow_hill, "floe_mountain_a": mountain('a'), "floe_mountain_b": mountain('b'), "floe_iceberg_a": iceberg('a'), "floe_iceberg_b": iceberg('b')}
def no_skirt(f_):
    """Niente ciuffi d'erba automatici alla base: qui sotto c'e' neve o ghiaccio."""
    def go(R): mb, b = f_(R); blade(mb, R, (0, .3, -.12), .03, .01, 0, 0, 1, 1.); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
FLOE = {n_: no_skirt(f_) for n_, f_ in FLOE.items()}
