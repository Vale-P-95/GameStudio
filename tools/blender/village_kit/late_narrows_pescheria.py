# ---------- pescheria di Narrows, rifatta sulla tavola 09: rami di mare grossi e contorti in un pezzo solo, falde svasate, conchiglie tonde sovrapposte,
# puntoni curvi sotto il timpano, zoccolo continuo, rastrelliera ricca. Pianta, porta, finestre e collisioni restano quelle di fishmonger_shell.
PESC_WALL, PESC_WOOD, PESC_STONE = '#E58A72', '#B2946F', '#C4B4BC'
PESC_SHELL = ('#D98C84', '#B984A0', '#E6B79C')                                                      # rosa, lilla, crema

def pesc_limb(mb, P_, rad, col=PESC_WOOD, sides=(12, 7, 4), step=(.10, .30, 1.15), sd=None, knot=.13, forks=(), flat=1.):
    """Ramo di mare: un tubo unico lungo la curva P_, con nervature che si avvitano, nodi e capi consumati e tondi. forks = (posizione 0..1, vettore, raggio): ogni forcella esce liscia dal legno."""
    P_ = [Vector(p) for p in P_]; long = sum((b-a).length for a, b in zip(P_, P_[1:])); m = max(L3(6, 4, 2), round(long/L3(*step))); m = max(m, len(P_)-1) if C.lod < 2 else m; n = L3(*sides); Q = en_path(P_, m); rad = list(rad) if isinstance(rad, (list, tuple)) else [rad, rad]
    def r_at(t): q = min(.9999, max(0, t))*(len(rad)-1); i = int(q); s_ = q-i; s_ = s_*s_*(3-2*s_); return lerp(rad[i], rad[min(len(rad)-1, i+1)], s_)
    sd = P_[0].x*3.1+P_[-1].y*5.3+P_[-1].z if sd is None else sd; base = hx(col); G = []                # G = (centro, raggio, tangente, ascissa)
    at = 0.
    for i, p in enumerate(Q):
        d = (Q[min(m, i+1)]-Q[max(0, i-1)]).normalized(); at += (p-Q[i-1]).length if i else 0; r = r_at(i/m)*(1+(knot*1.5*n3((at*2.1, sd, 0), 1.) if C.lod < 2 else 0)); G.append((p, r, d, at))
    caps = ((.28, .90), (.62, .55), (.74, .02)) if C.lod == 0 else ((.6, .55), (.72, .02)) if C.lod == 1 else ((.5, .02),)
    a, b = G[0], G[-1]; G = [(a[0]-a[2]*a[1]*k, a[1]*q, a[2], a[3]-a[1]*k) for k, q in caps[::-1]]+G+[(b[0]+b[2]*b[1]*k, b[1]*q, b[2], b[3]+b[1]*k) for k, q in caps]
    s_ = None; vs, us, cs = [], [], []; r_ = W_PAINT[int(abs(sd)*7) % len(W_PAINT)]; tw = .9+.5*math.sin(sd)
    for p, r, d, t in G:
        s_ = (s_-d*s_.dot(d)).normalized() if s_ else (Vector((0, 0, 1))-d*d.z).normalized() if abs(d.z) < .95 else d.orthogonal().normalized(); e = d.cross(s_)
        for k in range(n+1):
            g = math.tau*(k % n)/n; w = g*1.+t*tw*1.6
            rib = (.55*math.cos(3*w+sd)+.45*math.cos(5*w-t*1.1+sd*2)) if C.lod == 0 else .6*math.cos(3*w+sd) if C.lod == 1 else 0; bump = n3((math.cos(g)*1.4, math.sin(g)*1.4, t*2.3+sd), 1.)
            o = s_*math.cos(g)*flat+e*math.sin(g); vs.append(p+o*r*(1+knot*.75*rib+knot*1.6*bump)); us.append(uv(r_, tri_wave(t/2.1+sd), .06+.88*tri_wave(2*k/n)))
            lum = (.86+.36*rib+.45*bump)*(.90+.16*(o.z > -.2)); warm = .05*math.sin(t*1.3+sd); cs.append((base[0]*lum*(1+warm), base[1]*lum, base[2]*lum*(1-warm)))
    N = n+1; mb.add(vs, [(i*N+k, i*N+k+1, (i+1)*N+k+1, (i+1)*N+k) for i in range(len(G)-1) for k in range(n)], us, cs)
    for t, v, r1 in forks:
        if C.lod == 2 and r1 < .06: continue
        i = min(m-1, max(0, round(t*m))); p = Q[i]; d = (Q[i+1]-Q[max(0, i-1)]).normalized(); v = Vector(v); d = d if d.dot(v) >= 0 else -d; L = v.length; r0 = min(r1*1.5, r_at(t)*.92)
        pesc_limb(mb, [p-d*r0*.4, p+d*L*.22+v*.14, p+v*.55+d*L*.12, p+v], [r0, r1*1.15, r1*.9, r1*.55], col, tuple(max(3, q-(3, 2, 0)[j]) for j, q in enumerate(sides)), step, sd+t*9+1, knot)

def pesc_valve(mb, f, u, v, hu, dv, q, col, tilt):
    """Una valva grande e tonda: cupola bassa con anelli di crescita, labbro chiaro e spessore sul bordo. (u, v) = punta in basso, hu = mezza larghezza in u, dv = lunghezza in v."""
    n, Q = L3(13, 9, 4), L3(4, 2, 1); a, nr = up_n(f, min(.99, max(.01, u)), min(.97, max(.02, v+dv*.4))); base = [hx(c) for c in col]; vs, us, cs = [], [], []; cl = lambda x: min(1.004, max(-.004, x))
    top = lambda x, y, h: f(cl(u+hu*x+tilt*hu*(1-y)), min(1., max(-.03, v+dv*y)))+nr*h
    vs.append(top(0, 1., .012)); us.append(uv(PLASTER, .4, .4)); cs.append(tuple(.62*q*c for c in base[0]))
    for k in range(1, Q+2):
        s_ = min(1, k/Q)
        for i in range(n+1):
            t = -1+2*i/n; g = t*math.pi*.86; x = math.sin(g)*(1.02-.10*math.cos(g)); y = .47-.47*math.cos(g)*(1 if abs(t) < .5 else 1.05); x, y = x*s_, 1+(y-1)*s_
            h = .018+.085*(1-y)*(.55+.45*s_)+.050*math.sin(math.pi*min(1, s_*.80+.04))*math.cos(t*1.45)+(.005*(-1)**k if C.lod == 0 else 0)
            if k == Q+1: h -= .060
            vs.append(top(x, y, h)); us.append(uv(PLASTER, .3+.3*tri_wave(i/n*2), .3+.3*s_)); m = min(1, max(0, .5+.5*math.sin(s_*8+t*.9+q*20))); c = tuple(lerp(lerp(p, r, m*.55), 1.02*w, .42*(k == Q)) for p, r, w in zip(base[0], base[1], hx('#F0C8B8')))
            sh = L3(1, .92, .92)*(.54+.38*s_+.09*(-1)**k)*q*(1-.10*abs(t)) if k <= Q else .34; cs.append(tuple(sh*z for z in c))
    N = n+1; F = [(0, 1+i, 2+i) for i in range(n)]+[(1+(k-1)*N+i, 1+k*N+i, 2+k*N+i, 2+(k-1)*N+i) for k in range(1, Q+1) for i in range(n)]
    o = (vs[2+n//2]-vs[0]).cross(vs[1+n//2]-vs[0]).dot(nr) > 0; mb.add(vs, [g[::-1] for g in F] if o else F, us, cs, smooth=C.lod < 2)

def pesc_roof(mb, R, f, sg, T=.13):
    """Falda svasata di conchiglie tonde: file sfalsate, ogni valva copre meta' della fila sotto; rosa, lilla e crema sfumano a macchie larghe."""
    nu, nv = L3(22, 12, 6), L3(10, 7, 4); flip = (f(.51, .3)-f(.5, .3)).cross(f(.5, .31)-f(.5, .3)).z < 0; Lv = sum((f(.5, (i+1)/12)-f(.5, i/12)).length for i in range(12)); K = L3(1, 1.27, 2.2)
    sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, T)), nu, nv, W_NAT[1], .55, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=not flip)
    sheet(mb, lambda u, v: f(u, 0)-Vector((0, 0, T*(1-v))), nu, 1, W_NAT[1], .6, lambda u, v: (tri_wave(u*3), .4+.2*v), flip=flip)
    for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-Vector((0, 0, T*(1-v))), nv, 1, W_NAT[1], .6, lambda u, v: (u, .4+.2*v), flip=flip == (q == 1))
    with tint(mb, '#C98A8C'): sheet(mb, f, nu, nv, PLASTER, .72, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=flip)
    rows = max(4, round(Lv/(.35*K))); dv = 1/rows
    for r_ in range(rows):
        v0 = r_*dv; k = max(4, round(wide(f, v0)/(.52*K))); off = .5*(r_ % 2)
        for i in range(k+(1 if off else 0)):
            u = (i+.5-off)/k+R.uniform(-.05, .05)/k; big = R.uniform(.92, 1.17); g = .5+.85*n3((u*3.1, v0*1.9, sg*4+2), 1.)+R.uniform(-.20, .20); a, b, c = PESC_SHELL; pal = (b, a) if g < .42 else (a, b) if g < .66 else (a, c) if g < .92 else (c, a)
            u = min(1-.30/k, max(.30/k, u)); pesc_valve(mb, f, u, max(-.012, v0-.012+R.uniform(-.10, .06)*dv), .60/k*big, dv*2.05*R.uniform(.96, 1.06), R.uniform(.90, 1.06), pal, R.uniform(-.16, .16))

def pesc_fish(mb, R, p, l, w, c, rz=90):
    """Pesce appeso per la coda: dorso scuro, fianco d'argento, coda e pinna."""
    n = L3(8, 5, 4); prof = ((.02, .016), (.10, .022), (.26, .62), (.48, 1.), (.70, .98), (.88, .62), (1., .06)) if C.lod < 2 else ((.05, .1), (.55, 1.), (1., .06)); vs, us, cs = [], [], []
    with put(mb, *p, rz, R.gauss(0, 5)), tint(mb, c):
        for t, k in prof:
            for q in range(n+1): h = math.tau*(q % n)/n; k_ = max(.016, k*w) if k < .1 else k*w; vs.append((math.cos(h)*k_, math.sin(h)*k_*.45, -t*l)); us.append(uv(PLASTER, .2+.4*tri_wave(2*q/n), .2+.5*t)); cs.append(lerp(1.0, .55, max(0, -math.cos(h)))+.35*max(0, math.cos(h)))
        N = n+1; mb.add(vs, [((j+1)*N+q, (j+1)*N+q+1, j*N+q+1, j*N+q) for j in range(len(prof)-1) for q in range(n)], us, cs)
        for T_ in (((0, 0, -.06), (w*1.05, 0, .07), (0, 0, .03), (-w*1.05, 0, .07)), ((-w*.85, 0, -.42*l), (-w*1.6, 0, -.50*l), (-w*.9, 0, -.66*l))): mb.add([Vector(q) for q in T_], [tuple(range(len(T_))), tuple(range(len(T_)))[::-1]], [uv(PLASTER, .5, .5)]*len(T_), [.7]*len(T_), smooth=False)

def pesc_rack(mb, R, a, b, k):
    """Pertica del pescato: pesci lunghi e larghi, mazzetti di pescetti, una reticella piena; ognuno legato con un giro di spago."""
    a, b = Vector(a), Vector(b); rz = math.degrees(math.atan2((b-a).y, (b-a).x)); k = round(k*L3(1, .8, .5)); big = L3(1, 1.15, 1.6); X_ = (b-a).normalized()
    for i in range(k):
        p = a.lerp(b, (i+.5)/k)+Vector((0, 0, -.045)); kind = 'net' if i == k-2 else ('long', 'wide', 'long', 'bunch', 'wide')[i % 5]; c = R.choice(('#7C92A8', '#9688A6', '#6B8896', '#A09C9C', '#7F9896'))
        if C.lod < 2: cord(mb, [p+Vector((0, 0, .09)), p-Vector((0, 0, .06))], .009)
        if kind == 'bunch' and C.lod < 2:
            for j in range(L3(5, 3, 0)): pesc_fish(mb, R, p+X_*R.uniform(-.05, .05)+Vector((0, R.uniform(-.03, .03), -.04-.10*j)), .22, .034, c, rz+R.uniform(-50, 50))
        elif kind == 'net' and C.lod < 2:                                                           # reticella a sacco con cozze
            with put(mb, p.x, p.y, p.z-.62), tint(mb, '#5A5870'): lathe(mb, [(0, 0, .8), (.10, .04, .9), (.135, .16, 1.), (.09, .34, .9), (.02, .54, .8)], PLASTER, n=L3(9, 6, 4), wob=.12)
            for q in range(L3(7, 4, 0)): g = math.tau*q/L3(7, 4, 1); cord(mb, [p+Vector((math.cos(g+s_*w)*r*1.08, math.sin(g+s_*w)*r*1.08, z-.62)) for s_ in (1,) for r, z, w in ((.02, .0, 0), (.11, .04, .3), (.145, .16, .8), (.10, .34, 1.4), (.025, .56, 2.))], .007, '#B99C6C')
        else: l = R.uniform(.52, .68) if kind == 'long' else R.uniform(.38, .50); pesc_fish(mb, R, p-Vector((0, 0, .08)), l, (.070 if kind == 'long' else .088)*big, c, rz+R.gauss(0, 12))

def pesc_oar(mb, foot, top, col, blade=.52):
    """Remo appoggiato con la pala in alto: asta tonda e pala bombata."""
    a, b = Vector(foot), Vector(top); d = (b-a).normalized(); s_ = Vector((0, 1, 0)).cross(d).normalized(); e = d.cross(s_); n = L3(6, 4, 3); P_ = [a, b-d*blade]
    with tint(mb, '#B08A5E'): log(mb, random.Random(3), P_[0], P_[1]+d*.05, .026, .022, wob=.05, seg=1)
    rows = ((0, .026, .024), (.18, .075, .020), (.55, .088, .015), (.90, .078, .012), (1., .045, .008)) if C.lod < 2 else ((0, .03, .02), (.5, .09, .015), (1., .05, .01)); vs = [P_[1]+d*blade*t+s_*math.cos(math.tau*k/n)*w+e*math.sin(math.tau*k/n)*h for t, w, h in rows for k in range(n)]; m = len(rows)
    F = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(m-1) for k in range(n)]+[tuple(range((m-1)*n, m*n))]; ok = (vs[1]-vs[0]).cross(vs[n]-vs[0]).dot(vs[0]-P_[1]) > 0
    with tint(mb, col): mb.add(vs, F if ok else [g[::-1] for g in F], [uv(W_PAINT[1], t, .2+.1*k) for t, w, h in rows for k in range(n)], [1.0-.15*(k % 2) for t, w, h in rows for k in range(n)], smooth=C.lod == 0)

def pesc_spear(mb, R, foot, top, col='#A5835A'):
    """Fiocina: asta storta, legatura e tre punte di ferro."""
    a, b = Vector(foot), Vector(top); d = (b-a).normalized(); s_ = Vector((0, 1, 0)).cross(d).normalized()
    with tint(mb, col): log(mb, R, a, b, .024, .019, wob=.12, seg=2)
    cord(mb, [b-d*.10, b-d*.02], .030)
    with tint(mb, '#8C8A90'):
        for q in (-1, 0, 1): cord(mb, [b-d*.03, b+s_*.06*q+d*.05, b+s_*.075*q+d*(.24 if q else .28)], .011, '#8C8A90')

def pesc_house(R):
    """La pescheria dei Narrows: bottega bassa di intonaco rosa sotto un tettone di conchiglie, legata da rami portati dal mare. Il pescato pende in fronte, remi e fiocine stanno pronti accanto alla porta."""
    mb = MB(); X, Y, H = 2.7, 1.75, 2.2; te = TEAL; O = .95; zE, zR = H+.12, H+1.92
    sg_ = lambda u: (1.05*max(0, 1-2*u)**2.1+.62*max(0, 2*u-1)**2.1)
    def fall(sg):                                                                                     # falda: ripida in alto, si distende in gronda; gli angoli bassi si alzano e scappano in fuori
        def f(u, v):
            c = abs(2*u-1)**3; x = lerp(-X-.62-.24*v*v-.12*(1-v)**3, X+.62+.16*v*v+.14*(1-v)**3, u)
            return Vector((x, sg*((Y+O)*(1-v)+.10*c*(1-v)**2), lerp(zE, zR, max(0, v)**1.68)+sg_(u)*max(0, v)**1.3+.20*c*(1-v)**2+.05*math.sin(u*9+sg)*(1-v)))
        return f
    F_ = {sg: fall(sg) for sg in (-1, 1)}
    def under(sg, x, y):                                                                              # quota del sotto della falda sopra (x, y)
        f = F_[sg]; v = 1-abs(y)/(Y+O); lo, hi = 0., 1.
        for _ in range(18): u = (lo+hi)/2; lo, hi = (u, hi) if f(u, v).x < x else (lo, u)
        return f(u, v).z-.13
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, PESC_WALL): plaster_wall(mb, R, L, H+.40, -.4, foot=.80)
            with tint(mb, PESC_STONE): [stone_field(mb, R, s0, s1, -.4, .56, .13, row=(.26, .38), wd=(.42, .85), top_jag=.07) for s0, s1 in (((-.05, .40), (1.70, L+.05)) if q == 0 else ((-.05, L+.05),))]
            if q % 2 == 0:                                                                            # l'intonaco continua fin dentro la falda
                n = L3(14, 7, 4); sg = -1 if q == 0 else 1; T_ = [(L*i/n, 0) for i in range(n+1)]; zt = [under(sg, x+(a if q == 0 else -a), Y)+.06 for a, _ in T_]
                with tint(mb, PESC_WALL): sheet(mb, lambda u, v: Vector((L*u, -.008, lerp(H-.06, zt[round(u*n)], v))), n, 1, PLASTER, lambda u, v: lerp(.95, .74, v), lambda u, v: (tri_wave(u*3), .7+.2*v))
    for sg in (-1, 1): pesc_roof(mb, R, F_[sg], sg)
    # ---- legni di mare: colmo, bordi doppi, gronde, un ramo che scende a meta' falda
    f0, f1 = F_[-1], F_[1]; up_ = Vector((0, 0, 1)); L_, R_ = f0(0, 1), f0(1, 1)
    P_ = [L_+Vector((-.62, .10, .40)), L_+Vector((-.26, .04, .20))]+[f0(u, 1)+Vector((0, .07*math.sin(u*8), .10+.035*math.sin(u*13))) for u in (.05, .2, .35, .5, .65, .8, .94)]+[R_+Vector((.26, -.04, .17)), R_+Vector((.58, -.10, .36))]
    pesc_limb(mb, P_, [.13, .24, .23, .19, .21, .18, .20, .22, .13], sides=(18, 8, 5), forks=((.13, (-.78, -.34, .50), .11), (.24, (-.74, .18, .46), .095), (.37, (-.56, -.12, .40), .08), (.62, (.55, -.16, .36), .08), (.83, (.68, .30, .40), .09)))
    for sg in (-1, 1):
        f = F_[sg]
        for u in (0, 1):
            o = -1 if u == 0 else 1; k = 1 if o < 0 else .9; V_ = (1.03, .86, .68, .50, .32, .15, .02); e = f(u, 0); w = [.055*math.sin(i*2.1+sg+u*2) for i in range(7)]
            Q_ = [f(u, min(1, v))+Vector((o*(.02+w[i]), sg*(-.10 if v > 1 else 0), .075+(.10 if v > 1 else 0)+w[i]*.6)) for i, v in enumerate(V_)]+[e+Vector((o*.10, sg*.26, .10)), e+Vector((o*.20, sg*.50, .27))]
            pesc_limb(mb, Q_, [.16*k, .215*k, .19*k, .21*k, .185*k, .21*k, .20*k, .15*k, .08*k], sides=(17, 8, 5), forks=((.80, (o*.34, sg*.26, .16), .065), (.40, (o*.10, -sg*.06, .36), .055)))
            Q2 = [f(u, v)+Vector((o*(.17-.05*math.sin(v*7)), 0, dz)) for v, dz in ((.97, .02), (.74, -.13), (.50, -.10), (.28, -.14), (.08, -.05))]+[e+Vector((o*.24, sg*.18, -.02)), e+Vector((o*.38, sg*.36, .10))]
            pesc_limb(mb, Q2, [.10*k, .135*k, .115*k, .135*k, .125*k, .10*k, .05*k], sides=(9, 6, 3), forks=())
        E_ = [f(u, 0)+Vector((0, sg*(.03+.03*math.sin(u*11)), -.045+.035*math.sin(u*16+sg))) for u in (.0, .12, .26, .40, .54, .68, .84, 1.)]
        pesc_limb(mb, E_, [.12, .135, .115, .13, .11, .13, .12, .115], sides=(14, 7, 4), forks=((.30, (.36, sg*.16, .10), .05), (.62, (-.34, sg*.17, .12), .05)))
        c = .50 if sg < 0 else .56; pesc_limb(mb, [f(c+dc, v)+up_*(.13 if v > .05 else .06) for v, dc in ((.99, .02), (.80, -.015), (.60, .012), (.40, .0), (.20, .03), (.02, .05))]+[f(c+.055, 0)+Vector((.05, sg*.24, .10))], [.12, .16, .13, .155, .13, .14, .07], sides=(14, 7, 4), forks=((.45, (.40, sg*.22, .02), .055),))
    # ---- pali d'angolo a radice e timpani chiusi con puntoni curvi
    for a in (-1, 1):
        for sg in (-1, 1): x, y = a*(X+.01), sg*(Y+.01); pesc_limb(mb, [(x+a*.07, y+sg*.07, -.40), (x+a*.05, y+sg*.05, .10), (x-a*.02, y+sg*.01, .75), (x+a*.05, y, 1.5), (x+a*.02, y+sg*.06, under(sg, a*X, Y)+.05)], [.27, .22, .165, .16, .20], sides=(16, 8, 5))
    for a in (-1, 1):
        n = L3(9, 7, 5); T_ = [Y*(1-i/n) for i in range(n+1)]+[-Y*i/n for i in range(1, n+1)]; zt = [under(1 if y > 0 else -1, a*X, y)+.05 for y in T_]; top = max(zt)
        G_ = [(y, z) for y, z in zip(T_, zt)]; m = len(G_)
        with tint(mb, PESC_WALL): mb.add([Vector((a*(X+.006), y, z)) for y, z in G_]+[Vector((a*(X+.006), y, H-.08)) for y, z in G_], [(i, i+1, m+i+1, m+i) if a < 0 else (m+i, m+i+1, i+1, i) for i in range(m-1)], [uv(PLASTER, tri_wave(y/2.+1), tri_wave(z/2.4)) for y, z in G_]+[uv(PLASTER, tri_wave(y/2.+1), tri_wave(H/2.4)) for y, z in G_], [.80]*m+[1.]*m)
        with put(mb, a*X, 0, 0, 90*a):                                                                # x locale lungo il muro, -y in fuori
            zc = top-.10; pesc_limb(mb, [(-1.62, -.10, H-.02), (-.85, -.17, H+.17), (0, -.18, H+.22), (.85, -.17, H+.15), (1.62, -.10, H-.04)], [.12, .13, .11, .13, .12], sides=(10, 6, 4))
            pesc_limb(mb, [(.05, -.13, H+.20), (-.06, -.17, H+.75), (.03, -.17, zc-.35), (0, -.12, zc)], [.10, .085, .09, .11], sides=(9, 6, 4), forks=((.45, (.26, 0, .34), .05),))
            for s_ in (-1, 1):
                yy = 1.02; zz = under(s_*a, a*X, yy)-.02; pesc_limb(mb, [(s_*.30, -.12, H+.24), (s_*.40, -.18, H+.52), (s_*.72, -.18, lerp(H, zz, .80)+.10), (s_*yy, -.13, zz)], [.09, .08, .075, .085], sides=(8, 5, 3))
                pesc_limb(mb, [(s_*(Y-.02), -.13, 1.30), (s_*(Y-.14), -.22, 1.68), (s_*(Y-.42), -.22, 1.98), (s_*(Y-.80), -.15, H+.10)], [.10, .085, .08, .075], sides=(8, 5, 3))
    # ---- porta nello stesso punto, incorniciata da due tronchi e un architrave storto
    with put(mb, -1.65, -Y-.02, .06): door(mb, R, 1.0, 1.95, arch=False, col=te)
    for x, s_ in ((-2.31, -1), (-.98, 1)): pesc_limb(mb, [(x+s_*.03, -Y-.13, -.05), (x+s_*.03, -Y-.13, .5), (x+s_*.01, -Y-.15, 1.2), (x+s_*.04, -Y-.13, 2.10)], [.125, .10, .085, .10], sides=(9, 6, 4))
    pesc_limb(mb, [(-2.60, -Y-.17, 2.12), (-2.15, -Y-.22, 2.23), (-1.62, -Y-.22, 2.27), (-1.05, -Y-.22, 2.20), (-.70, -Y-.17, 2.05)], [.10, .13, .12, .13, .08], sides=(14, 7, 4))
    with put(mb, .95, -Y-.04, 1.0): win(mb, R, .8, .7, frame=te, shutters=te, lit=True)
    with put(mb, X+.03, 0, 1.0, 90): win(mb, R, .7, .7, frame=te, shutters=te, lit=True)
    with put(mb, -X-.03, .2, 1.0, -90): win(mb, R, .7, .7, frame=te, shutters=te, lit=True)
    # ---- insegna: pesce intagliato appeso a una mensola di ramo
    zs = 2.12
    for x in (-.72, .02): pesc_limb(mb, [(x, -Y+.05, zs-.10), (x, -Y-.30, zs-.02), (x, -Y-.62, zs+.02)], [.055, .05, .045], sides=(7, 5, 3))
    pesc_limb(mb, [(-.86, -Y-.56, zs+.05), (-.35, -Y-.56, zs+.09), (.18, -Y-.56, zs+.04)], [.04, .045, .035], sides=(7, 5, 3))
    with put(mb, -.36, -Y-.56, 1.66, 0, 0, 0, 1.15): carved_fish(mb, R)
    for dx in (-.17, .17): cord(mb, [Vector((-.36+dx, -Y-.56, zs+.10)), Vector((-.36+dx, -Y-.56, 1.80))], .012)
    slab(mb, R, -X-.3, -.55, -Y-1.45, -Y-.1, .14)
    # ---- rastrelliera sotto la gronda, retta da due forcelle
    yr = -Y-.72
    for x, q in ((.62, -1), (3.0, 1)): pesc_limb(mb, [(x+.05*q, yr-.03, -.35), (x, yr+.02, .5), (x+.04*q, yr, 1.2), (x, yr, 1.86)], [.085, .065, .06, .055], sides=(8, 5, 4), forks=((.90, (-.10*q, 0, .26), .032),))
    pesc_limb(mb, [(.36, yr, 1.86), (1.1, yr-.01, 1.90), (1.9, yr+.02, 1.86), (2.6, yr, 1.91), (3.30, yr, 1.88)], [.035, .045, .042, .045, .03], sides=(7, 5, 3)); pesc_rack(mb, R, (.76, yr, 1.875), (2.88, yr, 1.875), 13)
    # ---- remi e fiocine pronti da prendere
    for x, dx, h, c in ((.10, -.05, 2.00, te), (.27, .02, 2.08, '#8FA7A4'), (.45, .06, 1.94, te)): pesc_oar(mb, (x, -Y-.48, .0), (x+dx, -Y-.19, h), c)
    for x, dx, h in ((-.86, -.03, 1.52), (-.76, .04, 1.62)): pesc_spear(mb, R, (x, -Y-.46, .0 if x > -.55 else .14), (x+dx, -Y-.17, h))
    for y, dy, h, c in ((-1.28, .05, 1.95, '#8FA7A4'), (-1.08, -.02, 2.02, te)):
        with put(mb, X, 0, 0, 90): pesc_oar(mb, (y, -.50, 0), (y+dy, -.21, h), c)
    with put(mb, X, 0, 0, 90): pesc_spear(mb, R, (-.88, -.48, 0), (-.80, -.18, 1.70))
    # ---- botti, ceste e casse a portata del banco
    def tub(x, y, r, h, c, liq='#7FA0A8'):
        with put(mb, x, y, 0, R.uniform(0, 90)):
            barrel(mb, R, r, h, liq, '#A8794E')
            with tint(mb, c): [lathe(mb, [(r*lerp(.82, 1.02, 2*min(z, 1-z))+.014, h*z-.055, .8), (r*lerp(.82, 1.02, 2*min(z, 1-z))+.024, h*z, 1.05), (r*lerp(.82, 1.02, 2*min(z, 1-z))+.014, h*z+.055, .9)], PLASTER, n=L3(12, 8, 6)) for z in (.10, .49, .92)]
    tub(-.14, -Y-.92, .34, .80, te); tub(X+.64, -Y-.02, .30, .62, te)
    with put(mb, X+.46, .95, 0): barrel(mb, R, .28, .70, None, te)
    for x, y, r, h in ((1.10, -Y-1.02, .27, .24), (1.72, -Y-.92, .30, .26), (2.42, -Y-1.00, .27, .22)): merge(mb, basket(R, r, h), x, y); fish_heap(mb, R, x, y, h*.66, r*.52, 7)
    for x, y, rz, z in ((1.35, -Y-.42, 6, 0), (1.95, -Y-.44, -8, 0), (1.62, -Y-.42, 14, .40)):
        with put(mb, x, y, z, rz): crate(mb, R, .54, .39)
    fish_heap(mb, R, 1.62, -Y-.42, .66, .17, 5); merge(mb, basket(R, .25, .30), X+.42, -.62); fish_heap(mb, R, X+.42, -.62, .22, .12, 5)
    goods(mb, R, .15, (('pot', -2.78, -Y-1.1), ('crate', -2.55, -Y-.5), ('rope', -.86, -Y-1.18))); goods(mb, R, 0, (('pot', .32, -Y-.95), ('rope', X+.45, .30))); lantern(mb, R, -2.55, -Y-.52, 2.0)
    hung_net(mb, R, -X+.2, .6, Y+.14, 2.0, 1.2, 1.); [pesc_limb(mb, [(x, Y+.02, 2.02), (x, Y+.10, 2.05), (x, Y+.17, 2.10)], [.03, .028, .022], sides=(6, 4, 3)) for x in (-X+.4, -1.0, .4)]
    for i in range(L3(26, 12, 0)):                                                                    # gusci scartati: mucchietto accanto alle ceste e qualcuno sparso
        near = i % 3; x, y = (R.gauss(2.85, .16), -Y-1.0+R.gauss(0, .13)) if near else (R.uniform(-.3, 3.3), -Y-R.uniform(1.25, 1.9)); z = .0 if not near else max(0, .10-.35*abs(x-2.85))
        with put(mb, x, y, z, R.uniform(0, 360), 14), tint(mb, R.choice(('#F0D8C8', '#E8BFAE', '#D9AEBE', '#F4EAD8'))): lathe(mb, [(.09, 0, .8), (.07, .03, 1), (0, .05, .95)], PLASTER, n=7)
    tufts_at(mb, R, -X, X, Y+.15, Y+.5, 0, L3(14, 6, 3)); tufts_at(mb, R, -X-.5, -X-.2, -Y+.2, Y, 0, L3(8, 4, 2))
    return mb, [((-X-.08, -Y-.08, -.4), (X+.08, Y+.08, H+.5)), ((-X, -.8, H+.5), (X, .8, H+1.6)), ((-X-.3, -Y-1.45, -.2), (-.55, -Y, .14))]
LATE["coast_fishmonger"] = weathered(pesc_house, moss=.55)
