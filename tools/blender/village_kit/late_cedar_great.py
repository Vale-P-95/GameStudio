# Cedar Deep, la casa alta che domina la tavola 02-cedar-boscaioli, fra i due cedri: base di pietra, piano d'assi sporgente, timpano, tetto a campana.
# Prefisso _gh_ per le funzioni di supporto. Ogni gruppo prende un seme proprio, cosi' i tre LOD hanno la stessa sagoma.
GH_X, GH_Y, GH_S = 3.3, 3.2, 3.2                                                                  # base di pietra: mezza larghezza, mezza profondita', altezza
GH_X2, GH_Y2, GH_Z2 = 3.55, 3.40, 3.42; GH_ZT = GH_Z2+2.9                                         # primo piano: pareti, pavimento, soffitto
GH_XE, GH_ZE, GH_ZR = 5.2, 5.72, 15.52; GH_YF, GH_YB, GH_RAKE = -GH_Y2-1.0, GH_Y2+.7, .55         # tetto: gronda, colmo, sporti; RAKE = quanto il colmo si protende oltre la gronda
GH_BEAM, GH_DARK, GH_TRIM, GH_RAIL = '#B87650', '#97604A', '#B4704A', '#C98E5E'


def _gh_sub(R): return random.Random(R.randrange(1 << 30))


def _gh_z(x, y):
    """Quota del tetto: falda concava, colmo insellato che risale verso il fronte, gronde appena rialzate agli angoli."""
    w = 1-min(1, abs(x)/GH_XE); t = (y-GH_YF)/(GH_YB-GH_YF); d = -1.25*(1-(1-t/.65)**2) if t < .65 else -1.25+.42*((t-.65)/.35)**2
    return GH_ZE+(GH_ZR-GH_ZE)*(.15*w+.85*w**2.5)+d*w**1.6+.34*(2*min(1, max(0, t))-1)**2*(1-w)**2


def _gh_arc():
    """Tabella: tratto di falda percorso dalla gronda (0-1) -> frazione della larghezza."""
    P = [(i/200, GH_XE*i/200, GH_ZE+(GH_ZR-GH_ZE)*(.15*i/200+.85*(i/200)**2.5)) for i in range(201)]; D = [0.]
    for a, b in zip(P, P[1:]): D.append(D[-1]+math.hypot(b[1]-a[1], b[2]-a[2]))
    return [d/D[-1] for d in D], D[-1]


GH_ARC, GH_LEN = _gh_arc()


def _gh_w(v):
    v = min(1., max(0., v)); k = next(i for i in range(1, 201) if GH_ARC[i] >= v-1e-9); a, b = GH_ARC[k-1], GH_ARC[k]; return (k-1+(v-a)/(b-a))/200


def _gh_falda(sg):
    """Superficie della falda: u da davanti a dietro, v dalla gronda al colmo (lunghezza d'arco)."""
    def f(u, v): w = _gh_w(v); x = sg*GH_XE*(1-w); y = lerp(GH_YF-GH_RAKE*w*w, GH_YB+.15*w*w, u); return Vector((x, y, _gh_z(x, y)))
    return f


def _gh_off(f, u, v, o):
    """Punto della falda spostato di o lungo la perpendicolare (negativo = verso l'interno): sul ripido la verticale non basta."""
    vv = min(.99, max(.01, v)); d = f(u, vv+.01)-f(u, vv-.01); s_ = 1 if d.x < 0 else -1; return f(u, v)+Vector((s_*d.z, 0, -s_*d.x)).normalized()*o


def _gh_half(z, y):
    """Mezza larghezza del timpano alla quota z."""
    a, b = 0., GH_XE
    for _ in range(30): m = (a+b)/2; a, b = (m, b) if _gh_z(m, y) > z else (a, m)
    return a


def _gh_sweep(mb, R, P, W, T, side, col=GH_TRIM):
    """Trave scolpita a sezione rettangolare smussata lungo i punti P: W mezza altezza, T mezzo spessore verso side."""
    P = [Vector(p) for p in P]; S = Vector(side).normalized(); m = len(P)-1; k = L3(8, 4, 4); c_ = .74; r = R.choice(W_PAINT); u0 = R.uniform(0, .4); vs, us, cs, F = [], [], [], []; D = 0.
    sec = [(-1, -c_), (-c_, -1), (c_, -1), (1, -c_), (1, c_), (c_, 1), (-c_, 1), (-1, c_)] if k == 8 else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, p in enumerate(P):
        d = (P[min(m, i+1)]-P[max(0, i-1)]).normalized(); n = S.cross(d).normalized(); D += (p-P[i-1]).length if i else 0; g = 1+.13*n3((D*1.3, 3, u0*9), 1.)
        for j, (a, b) in enumerate(sec): vs.append(p+S*a*T[i]+n*b*W[i]); us.append(uv(r, tri_wave(u0+D/2.1), .08+.84*(j/k if j < k/2 else 1-(j-k/2)/k))); cs.append(g*(1.10 if b > .9 else .74 if b < -.9 else .95))
    F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(m) for j in range(k)]+[tuple(range(k)), tuple(m*k+j for j in range(k))]; out = []
    for q, f in enumerate(F):                                                                     # ogni faccia guarda in fuori
        i = min(m-1, q//k); c = P[0].lerp(P[1], .5) if q == m*k else P[-1].lerp(P[-2], .5) if q > m*k else (P[i]+P[i+1])/2; Q = [vs[a] for a in f]; n = (Q[1]-Q[0]).cross(Q[2]-Q[0]); out.append(f if n.dot(sum(Q, Vector())/len(Q)-c) > 0 else f[::-1])
    with tint(mb, col): mb.add(vs, out, us, cs, smooth=False)


def _gh_curve(K, n):
    """Curva morbida (Catmull-Rom) per i punti K: n tratti per ogni intervallo."""
    K = [Vector(p) for p in K]; Q = []
    for i in range(len(K)-1):
        p0, p1, p2, p3 = K[max(0, i-1)], K[i], K[i+1], K[min(len(K)-1, i+2)]
        for j in range(n): t = j/n; Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return Q+[K[-1]]


def _gh_boards(mb, R, a, b, zb, gaps=(), w=.34):
    """Parete di assi verticali da a a b (piante) che sale fino al tetto, col taglio in testa che segue la falda. gaps = (s0, s1, z0, z1) lungo la parete."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b-a).length; n = round(L/L3(w, w*1.8, w*3.4)); rz = math.degrees(math.atan2(b.y-a.y, b.x-a.x)); W = L/n; G = sorted(gaps, key=lambda g: g[2])
    with put(mb, a.x, a.y, 0, rz):
        for i in range(n):
            s = (i+.5)*W; p = a.lerp(b, s/L); zt = _gh_z(p.x, p.y)-.09; Z = [zb]+[q for g in G if g[0]-W*.35 < s < g[1]+W*.35 for q in g[2:]]+[zt]
            with tint(mb, R.choice(('#C08A58', '#AC7649', '#CC9862', '#B67E50'))):
                for z0, z1 in zip(Z[::2], Z[1::2]):
                    if z1-z0 < .06: continue
                    k = len(mb.v); plank(mb, R, (s, -R.uniform(0, .02), (z0+z1)/2), (W*.955, .06, z1-z0), long=2, bev=.012)
                    if z1 == zt:
                        for v in mb.v[k:]:
                            if v.z > z1-.03: v.z = _gh_z(v.x, v.y)-.09
    c = mb.t if hasattr(mb, 't') else None; d = (b-a).normalized(); q = Vector((-d.y, d.x, 0))*.36; m = 14   # fondo scuro dietro le assi: chiude le fessure
    lo, hi = [a.lerp(b, .004+.992*i/m)+q for i in range(m+1)], []
    for p in lo: hi.append(Vector((p.x, p.y, _gh_z(p.x, p.y)-.13)))
    mb.add([p+Vector((0, 0, zb)) for p in lo]+hi, [(i, i+1, m+2+i, m+1+i) for i in range(m)], [uv(PLASTER, .3, .4)]*(2*m+2), [(.16, .10, .07)]*(2*m+2), smooth=False)


def _gh_moss(mb, R, f, L):
    """Muschio a chiazze sulla falda: isole irregolari allungate lungo le assi, piu' fitte in gronda e al colmo; fra l'una e l'altra il legno resta nudo."""
    q = L3(.22, .38, 1.0); nu, nv, nh = round(L/q), round(GH_LEN/q), L3(3, 1, 1); sd = R.uniform(0, 60); s01 = lambda x: (lambda t: t*t*(3-2*t))(min(1, max(0, x))); vs, cs, hs = [], [], []; up = L3(0, .02, .10)
    dk, md, lt = hx('#36431E'), hx('#61752F'), hx('#A3AE4C')
    for i in range(nu+1):
        u = i/nu; x = u*L; drop = .34*max(.1, .5+.9*n3((x*1.9, sd, 0), 1.)+.3*n3((x*5.5, sd, 3), 1.))
        for j in range(-nh, nv+1):
            v = max(0, j/nv); y = v*GH_LEN; uu, vv = min(.99, max(.01, u)), min(.99, max(.01, v)); o = f(u, v); du, dv = f(uu+.01, vv)-f(uu-.01, vv), f(uu, vv+.01)-f(uu, vv-.01); nn = du.cross(dv).normalized(); nn = nn if nn.z > 0 else -nn
            m = 1.05*n3((x/.85, y/2.3, sd), 1.)+.45*n3((x*1.9, y*.9, sd+9), 1.)+.55*s01((v-.93)/.07)+.62*s01((.13-v)/.13)-.06; h = s01(m/.24); g = .5+.5*n3((x*3.6, y*3.6, sd+2), 1.)
            t = lerp(-.02, .10+up, h)+h*(.03+.06*g); p = o+nn*t
            if j <= 0: e = -j/nh; out = -dv.normalized(); p = o+nn*t*(1-.4*e)+out*(.17+.04*e)+Vector((0, 0, -drop*e))
            vs.append(p); hs.append(h); s_ = min(1, max(0, .22+.62*g*h+.28*n3((x, y, sd+6), 1.3)-(.25*e if j < 0 else 0))); c = [lerp(a, b, s_*2) for a, b in zip(dk, md)] if s_ < .5 else [lerp(a, b, s_*2-1) for a, b in zip(md, lt)]; cs.append(tuple(z*lerp(.62, 1, h) for z in c))
    w = nv+nh+1; F = [(a, a+w, a+w+1, a+1) for i in range(nu) for j in range(w-1) for a in (i*w+j,) if hs[a]+hs[a+w]+hs[a+w+1]+hs[a+1] > .7]
    if not F: return
    a, b, c = (vs[k] for k in F[len(F)//2][:3]); F = [g[::-1] for g in F] if (b-a).cross(c-a).z < 0 else F; use = sorted({k for g in F for k in g}); ix = {k: i for i, k in enumerate(use)}; o_ = getattr(mb, 't', None); mb.t = None; rs = S_PAINT[R.choice((0, 3, 4))]
    mb.add([vs[k] for k in use], [tuple(ix[k] for k in g) for g in F], [uv(rs, tri_wave(k//w/nu*L/.8), tri_wave(k % w/nv*GH_LEN/.8)) for k in use], [cs[k] for k in use]); mb.t = o_; top = [k for k in use if hs[k] > .85]
    for _ in range(L3(200, 40, 0) if top else 0):                                                 # fili d'erba radi che rompono il bordo
        p = vs[R.choice(top)]; blade(mb, R, (p.x+R.gauss(0, .06), p.y+R.gauss(0, .06), p.z-.02), R.uniform(.06, .17), L3(.022, .05, .09), R.uniform(.3, 1.3), R.uniform(0, 6.28), 2, R.uniform(.4, .75))


def _gh_roof(mb, R, sg):
    """Una falda: assi scure a corsi, tavolato sotto, arcarecci e puntoni a vista, tavola di bordo sagomata che finisce arricciata in gronda."""
    f = _gh_falda(sg); L = GH_YB-GH_YF+.4; n, K = L3(18, 11, 5), L3(8, 8, 6); up = Vector((0, 0, 1)); m = L3(16, 8, 6)
    fl = (f(.6, .4)-f(.4, .4)).cross(f(.5, .5)-f(.5, .3)).z < 0
    for g, o in ((fl, -.03), (not fl, -.11)): sheet(mb, lambda u, v, o=o: _gh_off(f, u, v, o), L3(8, 5, 4), m, W_NAT[1], .55, lambda u, v: (tri_wave(u*4), tri_wave(v*5)), flip=g)
    for k in range(K):
        for i in range(n):
            u = (i+.5)/n; v0 = max(0, (k-.16)/K+R.uniform(-.018, .018)) if k else 0; v1 = (k+1)/K; a, b = f(u, v0), f(u, v1); sd = f(u+.02, (v0+v1)/2)-f(u-.02, (v0+v1)/2); w = (f((i+1)/n, v0)-f(i/n, v0)).length; nn = sd.cross(b-a).normalized(); nn = nn if nn.z > 0 else -nn
            if k == 0: a -= (b-a).normalized()*R.uniform(.03, .16)
            a += nn*(.085+R.uniform(0, .035)); b += nn*.03
            with tint(mb, R.choice(('#6E6A46', '#5C5F3E', '#7C724C', '#565A3C', '#86764E', '#646B48'))): lay(mb, R, a, b, w*R.uniform(.92, .985), .06, sd)
    _gh_moss(mb, _gh_sub(R), f, L)
    k = L3(20, 9, 0)                                                                              # assito trasversale sotto lo sporto davanti, come nella tavola
    for i in range(k):
        v = .02+.95*(i+.5)/k; a = _gh_off(f, 0, v, -.125); p = f(0, v); b = a+Vector((0, -GH_Y2+.05-a.y, _gh_z(p.x, -GH_Y2)-p.z)); d = f(0, v+.02)-f(0, v-.02)
        with tint(mb, R.choice(('#8A6A46', '#7A5C3E', '#96744C'))): lay(mb, R, a, b, .95*GH_LEN/k*.95, .035, d)
    with tint(mb, GH_BEAM):
        for i in range(L3(10, 6, 0)): u = (i+.7)/(L3(10, 6, 0)+.4); log(mb, R, f(u, .015)-up*.20, f(u, .165)-up*.25, .065, wob=.12, seg=1)   # puntoni sotto la gronda
        for v in L3((.07, .36, .62, .84), (.07, .36, .62, .84), (.36, .84)):                                                            # arcarecci: escono dal timpano e reggono le tavole di bordo
            g, h = f(0, v), f(1, v); p, q = _gh_off(f, 0, v, -.21), _gh_off(f, 1, v, -.21); y = Vector((0, 1, 0)); w = .10 if v > .1 else .12
            log(mb, R, p+y*.02, Vector((p.x, -GH_Y2+.2, p.z+_gh_z(g.x, -GH_Y2)-g.z)), w, w*.95, wob=.12, seg=2); log(mb, R, Vector((q.x, GH_Y2-.2, q.z+_gh_z(h.x, GH_Y2)-h.z)), q-y*.02, w, w*.95, wob=.12, seg=2)
        log(mb, R, f(.01, 0)-up*.16, f(.5, 0)-up*.16, .10, wob=.10, ends=(0, 0)); log(mb, R, f(.5, 0)-up*.16, f(.99, 0)-up*.16, .10, wob=.10, ends=(0, 0))   # trave di gronda
    for u, dy in ((0, -.08), (1, .08)):
        J = L3(15, 9, 6); E = [f(u, .995*i/J)+Vector((0, dy, -.06)) for i in range(J+1)]; e = E[0]; h = [e+Vector((sg*a, 0, b)) for a, b in ((.72, .78), (.93, .46), (.80, .13), (.42, -.06))]; Q = _gh_curve(h+[e], L3(3, 2, 1))[:-1]; k = len(Q)
        _gh_sweep(mb, R, Q+E, [lerp(.15, .25, min(1, 1.3*i/k))+.05*(i == 0) for i in range(k)]+[lerp(.25, .20, i/J) for i in range(J+1)], [.13]*(k+J+1), (0, 1, 0))
        if C.lod < 2: Q2 = [p+Vector((0, math.copysign(.10, dy), 0)) for p in E]; _gh_sweep(mb, R, [p+(E[min(J, i+1)]-E[max(0, i-1)]).normalized().cross(Vector((0, sg, 0)))*-.13 for i, p in enumerate(Q2)], [.055]*(J+1), [.07]*(J+1), (0, 1, 0), GH_DARK)   # listello di rinforzo sul bordo alto


def _gh_ridge(mb, R):
    """Trave di colmo insellata: davanti prosegue in un grande corno che si alza e si piega in avanti, dietro in uno piccolo."""
    n = L3(12, 8, 6); y0, y1 = GH_YF-GH_RAKE, GH_YB+.15; A = [Vector((0, lerp(y0, y1, i/n), _gh_z(0, lerp(y0, y1, i/n))+.10)) for i in range(n+1)]; k = L3(4, 2, 2)
    F = _gh_curve([A[0]+Vector((0, a, b)) for a, b in ((-1.42, 1.62), (-1.22, 1.16), (-.88, .70), (-.45, .28))]+[A[0]], k)[:-1]; B = _gh_curve([A[-1]]+[A[-1]+Vector((0, a, b)) for a, b in ((.36, .16), (.58, .50), (.50, .84))], k)[1:]
    q, r = len(F), len(B); W = [lerp(.25, .37, i/q)+.06*(i == 0) for i in range(q)]+[.33-.10*min(1, i/3) for i in range(n+1)]+[lerp(.22, .13, (i+1)/r) for i in range(r)]
    _gh_sweep(mb, R, F+A+B, W, [lerp(.22, .25, i/q) for i in range(q)]+[.23]+[.20]*n+[lerp(.18, .12, (i+1)/r) for i in range(r)], (1, 0, 0))
    if C.lod < 2:                                                                                 # fasciature di corda dove il corno esce dal colmo, e cunei di legno che lo stringono
        for t in (.02, .30): p = A[0].lerp(A[1], t); _gh_sweep(mb, R, [p+Vector((0, -.06, .01)), p+Vector((0, .06, -.01))], [.355]*2, [.265]*2, (1, 0, 0), '#6E4A34')


def _gh_rail(mb, R, *a):
    with tint(mb, GH_RAIL): rail(mb, R, *a)


def _gh_bracket(mb, R, a, b, r=.12):
    """Mensolone: saettone grosso con la testa a cuscino sotto la trave che regge."""
    log(mb, R, a, b, r, r*.92, wob=.13, seg=2)


def _gh_base(mb, R):
    """Base di pietra a conci sbozzati, cantonali, porta turchese ad arco, finestrelle accese."""
    X, Y, S = GH_X, GH_Y, GH_S+.12
    with rough():
        for i, (x, y, rz, w, z0) in enumerate(((-X, -Y, 0, 2*X, -.35), (X, -Y, 90, 2*Y, -.35), (X, Y, 180, 2*X, -.35), (-X, Y, -90, 2*Y, -1.45))):
            r = _gh_sub(R)
            with put(mb, x, y, 0, rz), tint(mb, ('#A9A6AE', '#A09EA8', '#A6A2A8', '#9C9AA6')[i]): 
                k = dict(row=L3((.34, .52), (.42, .60), (.7, .9)), wd=L3((.50, 1.05), (.7, 1.2), (1.5, 2.1)), d=.15); g = .74
                if i: stone_wall(mb, r, w, S, z0=z0, **k); continue
                stone_wall(mb, r, w/2-g, S, z0=z0, **k)                                           # fronte: due spalle e la fascia sopra l'arco, cosi' i conci arrivano fino alla porta
                with put(mb, w/2+g, 0, 0): stone_wall(mb, r, w/2-g, S, z0=z0, **k)
                with put(mb, w/2-g, 0, 0): stone_wall(mb, r, 2*g, S, z0=2.34, **k); quad(mb, [(0, 0, 1.2), (2*g, 0, 1.2), (2*g, 0, 2.36), (0, 0, 2.36)], PLASTER, (.36, .29, .24)); [chunk(mb, r, (g+q*.63, -.03, 2.20), (.24, .20, .26), False, False) for q in (-1, 1)]
        for sx in (-1, 1):                                                                        # cantonali alternati
            for sy in (-1, 1):
                n = L3(7, 7, 3)
                for i in range(n):
                    with tint(mb, R.choice(('#B4AFB2', '#A29FA8', '#ABA6A8'))): chunk(mb, R, (sx*(X-.04), sy*(Y-.04), (i+.45)*S/n), (.62 if i % 2 else .44, .44 if i % 2 else .62, S/n*.97), False, False)
    for sy in (-1, 1):                                                                            # testate del muro sotto il ballatoio, dove la roccia puo' mancare
        for i in range(3):
            with tint(mb, R.choice(('#8E8A92', '#98949C'))): chunk(mb, R, (-X+.22, sy*(Y-.20), -.22-.44*i), (.72, .70, .46), False, False)
    with put(mb, 0, -Y-.12, .02): door(mb, R, 1.05, 2.05, arch=True, col=TEAL)
    for sg in (-1, 1):
        with put(mb, sg*(X+.12), -.55, 1.25, 90*sg): win(mb, R, .72, .86, frame='#8A5A3C', lit=True)
        with put(mb, sg*(X+.12), -.55, 0, 90*sg), tint(mb, GH_DARK): plank(mb, R, (0, -.05, 2.20), (1.14, .20, .17)); plank(mb, R, (0, -.08, 1.19), (1.06, .24, .10))


def _gh_first(mb, R):
    """Primo piano di assi sporgente sulla base, con travi a vista, finestre accese e il balcone grande."""
    X, Y, S, X2, Y2, Z2, ZT = GH_X, GH_Y, GH_S, GH_X2, GH_Y2, GH_Z2, GH_ZT; yf, yb = -Y2, -Y2-1.3; q = _gh_sub(R)
    with tint(mb, '#6E4A34'): plank(mb, R, (0, 0, S+.16), (2*X2+.04, 2*Y2+.04, .11))
    with tint(mb, GH_BEAM):
        for i in range(L3(7, 7, 0)): y = lerp(-Y+.1, Y-.1, i/6); [log(mb, R, (sg*(X-.3), y, S+.01), (sg*(X2+.30), y, S+.01), .12, wob=.12, seg=1) for sg in (-1, 1)]   # teste delle travi del solaio
        for sg in (-1, 1): log(mb, R, (sg*(X2+.03), -Y2-.22, S+.20), (sg*(X2+.03), Y2+.22, S+.20), .14, wob=.10); [_gh_bracket(mb, R, (sg*(X+.10), y, S-.85), (sg*(X2+.16), y, S-.06), .085) for y in (-Y+.45, 1.0, Y-.45) if C.lod < 2]
        log(mb, R, (-X2-.2, Y2+.03, S+.20), (X2+.2, Y2+.03, S+.20), .14, wob=.10); log(mb, R, (-X2-.2, yf-.03, S+.18), (X2+.2, yf-.03, S+.18), .14, wob=.10)
        for x in (-3.2, -1.25, 1.25, 3.2): log(mb, R, (x, -Y+.1, S+.05), (x, yb-.12, S+.05), .125, wob=.12, seg=2); _gh_bracket(mb, R, (x, -Y-.08, S-1.45), (x, yb+.32, S-.02), .125)   # travi e mensoloni del balcone
        log(mb, R, (-X2-.15, yb+.10, S+.10), (X2+.15, yb+.10, S+.10), .11, wob=.10)
    deck(mb, R, -X2-.12, X2+.12, yb, yf-.02, Z2-.035, 'x')
    G = [(-.58, .58, Z2, Z2+2.12), (-2.66, -1.38, Z2+.62, Z2+2.02), (1.38, 2.66, Z2+.62, Z2+2.02), (-.62, .62, ZT+.22, ZT+2.28), (-.42, .42, 9.72, 10.72)]
    _gh_boards(mb, q, (-X2, yf), (X2, yf), S+.12, [(a+X2, b+X2, c, d) for a, b, c, d in G]); _gh_boards(mb, q, (X2, Y2), (-X2, Y2), S+.12, [(X2-.6, X2+.6, Z2+.75, Z2+1.95), (X2-.42, X2+.42, ZT+1.0, ZT+2.0)])
    for sg in (-1, 1): _gh_boards(mb, q, (sg*X2, -sg*Y2), (sg*X2, sg*Y2), S+.12, [(Y2+s-.62, Y2+s+.62, Z2+.75, Z2+1.95) for s in (-1.65, 1.65)])
    with put(mb, 0, yf-.05, Z2): door(mb, R, 1.0, 2.0, arch=False, col='#A56A44', stones=False, step=False)
    for x in (-2.02, 2.02): glow(mb, R, x, yf-.05, Z2+.70, 1.14, 1.22)
    for sg in (-1, 1):
        for s in (-1.65, 1.65):
            with put(mb, sg*(X2+.05), 0, 0, 90*sg): glow(mb, R, s, 0, Z2+.82, 1.06, 1.04)
    with put(mb, 0, Y2+.05, 0, 180): glow(mb, R, 0, 0, Z2+.82, 1.02, 1.04); glow(mb, R, 0, 0, ZT+1.06, .68, .82)
    with tint(mb, GH_DARK):                                                                       # ossatura a vista
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*(X2+.02), sy*(Y2+.02), S+.1), (sx*(X2+.02), sy*(Y2+.02), _gh_z(X2, sy*Y2)-.10), .15, .14, wob=.12)
            log(mb, R, (sx*(X2+.05), 0, Z2-.1), (sx*(X2+.05), 0, _gh_z(X2, 0)-.10), .10, wob=.12); log(mb, R, (sx*(X2+.05), -Y2, Z2+2.24), (sx*(X2+.05), Y2, Z2+2.24), .09, wob=.10)
            log(mb, R, (sx*.78, yf-.05, Z2-.1), (sx*.78, yf-.05, ZT), .10, wob=.12); log(mb, R, (sx*3.35, yf-.05, Z2+.10), (sx*2.80, yf-.05, Z2+.62), .06, wob=.12, seg=1)
        log(mb, R, (-X2+.1, yf-.05, Z2+2.26), (X2-.1, yf-.05, Z2+2.26), .085, wob=.10)
        for s in (-1, 1): log(mb, R, (-X2-.35, s*(Y2+.05), ZT+.04), (X2+.35, s*(Y2+.05), ZT+.04), .15, wob=.10)   # catena del timpano: la testa esce ai lati
    zr = Z2; _gh_rail(mb, R, (-X2+.02, yb+.10, zr), (X2-.02, yb+.10, zr), .95, 7); [_gh_rail(mb, R, (sg*(X2-.02), yb+.10, zr), (sg*(X2-.02), yf-.12, zr), .95, 1) for sg in (-1, 1)]
    with tint(mb, GH_BEAM):
        for sg in (-1, 1):                                                                        # saettoni che portano lo sporto di gronda
            for y in (-Y2-.02, -1.0*0, Y2+.02): x = 4.72; _gh_bracket(mb, R, (sg*(X2+.10), y, Z2+1.35), (sg*x, y, _gh_z(x, y)-.24), .11)


def _gh_gable(mb, R):
    """Secondo piano dentro il timpano: porta-finestra accesa, balconcino, finestrella in alto, ossatura che segue la curva del tetto."""
    yf, ZT = -GH_Y2, GH_ZT; zb, yb = ZT+.20, yf-.98
    glow(mb, R, 0, yf-.05, zb+.06, 1.10, 1.94, False); glow(mb, R, 0, yf-.05, 9.80, .68, .82)
    with tint(mb, GH_DARK):
        plank(mb, R, (0, yf-.13, zb+1.0), (.09, .09, 1.95), long=2)                               # battuta fra le due ante
        for sx in (-1, 1): log(mb, R, (sx*.80, yf-.06, ZT), (sx*.80, yf-.06, 9.15), .095, wob=.12); log(mb, R, (sx*.62, yf-.06, 9.2), (sx*.56, yf-.06, 10.95), .075, wob=.12)
        w = _gh_half(9.2, yf)-.12; log(mb, R, (-w, yf-.08, 9.2), (w, yf-.08, 9.2), .12, wob=.10); w = _gh_half(10.95, yf)-.12; log(mb, R, (-w, yf-.08, 10.95), (w, yf-.08, 10.95), .095, wob=.10); log(mb, R, (0, yf-.06, 10.9), (0, yf-.06, _gh_z(0, yf)-.2), .10, wob=.10)
    for s, y in ((-1, yf-.09), (1, GH_Y2+.09)):                                                   # costole curve sul timpano, sotto la falda
        for sg in (-1, 1):
            n = L3(11, 7, 5); P = []
            for i in range(n+1): v = lerp(.17, .965, i/n); w = _gh_w(v); x = GH_XE*(1-w); e = .01; sl = (_gh_z(x-e, y)-_gh_z(x+e, y))/(2*e); k = 1/math.hypot(1, sl); P.append((sg*(x-.42*sl*k), y, _gh_z(x, y)-.42*k)) if x-.42*sl*k > .06 and _gh_z(x, y)-.42*k > ZT+.05 else None
            _gh_sweep(mb, R, P, [.12]*len(P), [.075]*len(P), (0, 1, 0), GH_DARK)
    deck(mb, R, -1.62, 1.62, yb, yf-.02, zb-.035, 'x'); _gh_rail(mb, R, (-1.54, yb+.07, zb), (1.54, yb+.07, zb), .92, 5); [_gh_rail(mb, R, (sg*1.54, yb+.07, zb), (sg*1.54, yf-.10, zb), .92, 1) for sg in (-1, 1)]
    with tint(mb, GH_BEAM):
        for sg in (-1, 1): log(mb, R, (sg*1.25, yf+.1, zb-.17), (sg*1.25, yb-.06, zb-.17), .10, wob=.12, seg=1); _gh_bracket(mb, R, (sg*1.25, yf-.06, zb-1.0), (sg*1.25, yb+.22, zb-.20), .085)
        log(mb, R, (-1.7, yb+.10, zb-.12), (1.7, yb+.10, zb-.12), .075, wob=.10)


def _gh_walk(mb, R):
    """Ballatoio sul fianco sinistro alla quota del terreno: travi, saettoni contro la base, parapetto sul lato esterno; le due teste restano aperte."""
    x0, x1, y0, y1 = -GH_X-.14-1.2, -GH_X-.14, -GH_Y, GH_Y; deck(mb, R, x0, x1, y0, y1, -.005, 'y')
    with tint(mb, GH_BEAM):
        for y in (y0+.18, -1.05, 1.05, y1-.18): log(mb, R, (x0-.10, y, -.15), (x1+.15, y, -.15), .105, wob=.12, seg=1); _gh_bracket(mb, R, (x1-.02, y, -1.30), (x0+.16, y, -.22), .10)
        log(mb, R, (x0+.06, y0-.1, -.13), (x0+.06, y1+.1, -.13), .09, wob=.10)
    _gh_rail(mb, R, (x0+.07, y0+.03, .03), (x0+.07, y1-.03, .03), .95, 6)


def _gh_life(mb, R):
    """Segni di chi ci abita: ogni cosa sta appoggiata o appesa a una trave."""
    yf, yb = -GH_Y2, -GH_Y2-1.3
    for x in (-1.25, 1.25): lantern(mb, R, x, yb+.35, GH_S-.30)                                   # sotto le travi del balcone, ai lati della porta
    for sg in (-1, 1): lantern(mb, R, sg*4.66, -GH_Y2-.02, _gh_z(4.66, -GH_Y2)-.75); lantern(mb, R, sg*4.1, 0, _gh_z(4.1, 0)-.98)
    lantern(mb, R, 1.25, yb+.95, GH_ZT-.42); lantern(mb, R, -1.25, yb+.95, GH_ZT-.42)
    if C.lod < 2: [herbs(mb, R, x, GH_Z2+2.16, y=yf-.17) for x in (-1.10, 1.10, 2.95, -2.95)]
    with put(mb, 2.05, -GH_Y-.17, 0): merge(mb, woodpile(R, 1.5, 6), 0, 0, 0)
    for x, r, h in ((-1.95, .33, .86), (-2.68, .28, .70)):
        with put(mb, x, -GH_Y-.55, 0): barrel(mb, R, r, h)
    with put(mb, -2.35, yf-.42, GH_Z2), tint(mb, '#A2673F'): plank(mb, R, (0, 0, .42), (1.3, .34, .07)); [plank(mb, R, (sg*.5, 0, .20), (.08, .30, .40), long=2) for sg in (-1, 1)]   # panca sul balcone
    with put(mb, 2.95, yf-.50, GH_Z2): barrel(mb, R, .25, .58)
    X, Y = GH_X, GH_Y
    moss_run(mb, R, lambda t: Vector((X+.17, lerp(-Y, Y, (t*7) % 1), .06)), 14, (.08, .18)); moss_run(mb, R, lambda t: Vector((lerp(-X, X, (t*5) % 1), Y+.17, .06)), 12, (.08, .18)); moss_run(mb, R, lambda t: Vector((math.copysign(lerp(.95, X, abs(2*t-1)), t-.5), -Y-.18, .05)), 10, (.07, .15))
    for x, y in ((X+.45, -Y+.1), (X+.42, 1.7), (X+.35, Y+.3), (-1.4, Y+.45), (1.2, Y+.42), (-X+.1, -Y-.55)): fern(mb, R, x, y, 0, .6, 6)
    P = [(X+R.uniform(.18, .5), lerp(-Y, Y, (i+.5)/9)) for i in range(9)]+[(lerp(-X, X, (i+.5)/9), Y+R.uniform(.18, .5)) for i in range(9)]+[(x, -Y-R.uniform(.2, .4)) for x in (-3.1, -1.3, -.95, 1.0, 3.15)]; tufts(mb, R, P)


def forest_great_house(R):
    """La casa alta della tavola: base 6,6 x 6,4 m, colmo a 15,8 m, fronte verso -Y; il ballatoio a sinistra sta alla quota 0."""
    mb = MB()
    for g in (_gh_base, _gh_first, _gh_gable, _gh_walk, lambda m, r: _gh_roof(m, r, -1), lambda m, r: _gh_roof(m, r, 1), _gh_ridge, _gh_life): g(mb, _gh_sub(R))
    X, Y, S, X2, Y2, Z2 = GH_X, GH_Y, GH_S, GH_X2, GH_Y2, GH_Z2; yb, zb, y3 = -Y2-1.3, GH_ZT+.20, -Y2-.98; W = -X-.14
    B = [((-X-.15, -Y-.15, -1.4), (X+.15, Y+.15, S)), ((-X2-.06, -Y2-.06, S), (X2+.06, Y2+.06, 6.5)), ((-X2-.12, yb, S-.05), (X2+.12, -Y2, Z2)), ((-X2, yb+.04, Z2), (X2, yb+.16, Z2+.98)), ((-1.62, y3, zb-.22), (1.62, -Y2, zb)), ((-1.62, y3+.01, zb), (1.62, y3+.13, zb+.95)), ((W-1.2, -Y, -.25), (W, Y, .03)), ((W-1.2, -Y, .03), (W-1.06, Y, 1.0))]
    B += [((sg*(X2-.02)-.06, yb, Z2), (sg*(X2-.02)+.06, -Y2, Z2+.98)) for sg in (-1, 1)]+[((sg*1.54-.06, y3, zb), (sg*1.54+.06, -Y2, zb+.95)) for sg in (-1, 1)]
    B += [((-_gh_half(z+1.4, -Y2)+.1, -Y2-.06, z), (_gh_half(z+1.4, -Y2)-.1, Y2+.06, z+1.4)) for z in (6.5, 7.9, 9.3, 10.7, 12.1)]                                       # timpano a gradoni dentro le falde
    for sg in (-1, 1):                                                                            # falde: superficie chiusa che segue la curva
        f = _gh_falda(sg); nu, nv = 4, 7; V = [tuple(f(i/nu, j/nv)+Vector((0, 0, o))) for o in (.10, -.22) for i in range(nu+1) for j in range(nv+1)]; w = nv+1; q = (nu+1)*w; F = [t for i in range(nu) for j in range(nv) for a in (i*w+j,) for t in ((a, a+w, a+w+1, a+1), (q+a, q+a+1, q+a+w+1, q+a+w))]
        rim = [i*w for i in range(nu+1)]+[nu*w+j for j in range(1, nv+1)]+[i*w+nv for i in range(nu-1, -1, -1)]+[j for j in range(nv-1, 0, -1)]; F += [(a, q+a, q+b, b) for a, b in zip(rim, rim[1:]+rim[:1])]; B.append(('mesh', V, [t[::-1] for t in F] if sg < 0 else F))
    return mb, B


LATE["forest_great_house"] = forest_great_house; BARE.add("forest_great_house")                  # l'erba al piede la mette gia' _gh_life: niente ciuffi sotto il ballatoio
