# ---------- casa delle reti dei Narrows, rifatta sulla tavola del porto: torre di pietra rastremata, ballatoio su puntoni curvi, casotto a vetrate calde,
# falde morbide di assi consumate, reti a pieghe vere, bozzello per issarle. Porte, pianta e collisioni sono quelle di prima.
_RETI_LEGNO, _RETI_CHIARO, _RETI_ASSI = '#8E7450', '#A8925E', ('#A89664', '#988858', '#B5A06C', '#8C7E52')
_RETI_TETTO = ('#B08E56', '#9C7C4A', '#BF9F64', '#8A6E46', '#A68A58', '#B89A66')

def _reti_curva(P_, m):
    """Catmull-Rom: m passi per tratto."""
    P_ = [Vector(p) for p in P_]; Q = [P_[0]*2-P_[1]]+P_+[P_[-1]*2-P_[-2]]; out = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for k in range(m): t = k/m; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P_[-1]]

def _reti_tubo(mb, R, P_, r0, r1=None, col=_RETI_LEGNO, m=None, n=None, nodi=.10):
    """Trave storta tutta d'un pezzo: sezione irregolare, venature lungo il legno, teste chiare."""
    r1 = r1 or r0; sd = R.uniform(0, 90); rw = R.choice(W_PAINT); n = n or L3(9, 6, 4); P_ = _reti_curva(P_, m or L3(4, 2, 1)); N = len(P_)-1; sec = [R.uniform(.88, 1.08) for _ in range(9)]; vs, us, cs = [], [], []; D = 0; s_ = None
    for i, p in enumerate(P_):
        d = (P_[min(i+1, N)]-P_[max(i-1, 0)]).normalized(); D += (p-P_[i-1]).length if i else 0
        s_ = (s_-d*s_.dot(d)).normalized() if s_ else (d.cross(Vector((0, 0, 1))) if abs(d.z) < .9 else d.cross(Vector((0, 1, 0)))).normalized(); t_ = s_.cross(d); r = lerp(r0, r1, i/max(1, N))*(1+nodi*1.6*n3((D*2.1, sd, 0), 1.))
        for k in range(n+1): a = 6.2832*k/n; q = r*sec[k % n]; vs.append(p+s_*math.cos(a)*q+t_*math.sin(a)*q); us.append(uv(rw, tri_wave(D/2.2+sd), .06+.88*tri_wave(2*k/n))); cs.append(.92+.22*n3((D*3, k % n, sd), 1.))
    w = n+1; F = [(i*w+k, (i+1)*w+k, (i+1)*w+k+1, i*w+k+1) for i in range(N) for k in range(n)]
    a, b, c = vs[0], vs[w], vs[1]; F = F if (b-a).cross(c-a).dot(a-P_[0]) > 0 else [f[::-1] for f in F]
    with tint(mb, col):
        mb.add(vs, F, us, cs)
        for e in (0, 1):
            g = vs[N*w*e:N*w*e+n]; c = P_[-e]; d = (P_[-1]-P_[-2]) if e else (P_[0]-P_[1]); G = [(k, (k+1) % n, n) for k in range(n)]; G = G if (g[1]-g[0]).cross(c-g[0]).dot(d) > 0 else [f[::-1] for f in G]
            mb.add(g+[c+d.normalized()*r0*.12], G, [uv(ENDS[0], .5+.46*math.cos(6.2832*k/n), .5+.46*math.sin(6.2832*k/n)) for k in range(n)]+[uv(ENDS[0], .5, .5)], [.8]*n+[1.15], smooth=False)

def _reti_torre(mb, R, a, z0, z1):
    """Quattro facce di conci irregolari a corsi ondulati; il piede si allarga."""
    b = len(mb.v)
    for x, y, rz, w in face_sides(-a, a, -a, a):
        with put(mb, x, y, 0, rz):
            quad(mb, [(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)], PLASTER, (.38, .33, .31)); Z = [z0]; sd = R.uniform(0, 90)
            while Z[-1] < z1-.2: Z.append(Z[-1]+R.uniform(.27, .50)*L3(1, 1.15, 1.7))
            k = (z1-z0)/(Z[-1]-z0); Z = [z0+(q-z0)*k for q in Z]; zf = lambda i, x: Z[i]+(.085*n3((x*1.1, i*3.1, sd), 1.)*2 if 0 < i < len(Z)-1 else 0)
            for i in range(len(Z)-1):
                X_ = [-.07]
                while X_[-1] < w-.25: X_.append(X_[-1]+R.uniform(.30, .82)*L3(1, 1.15, 1.6))
                k = (w+.14)/(X_[-1]+.07); X_ = [-.07+(q+.07)*k for q in X_]; J = [(q, q) if j in (0, len(X_)-1) else (q+R.uniform(-.06, .06), q+R.uniform(-.06, .06)) for j, q in enumerate(X_)]
                for (p0, p1), (q0, q1) in zip(J, J[1:]):
                    with tint(mb, R.choice(('#A89C98', '#9A9098', '#B4A69C', '#8E8790', '#A59888'))): block(mb, R, ((p0, zf(i, p0)), (q0, zf(i, q0)), (q1, zf(i+1, q1)), (p1, zf(i+1, p1))), R.uniform(.095, .125), chip=.55)
    for i in range(b, len(mb.v)): v = mb.v[i]; k = 1+.085*max(0, 1-v.z/z1)**1.4; mb.v[i] = Vector((v.x*k, v.y*k, v.z))

def _reti_falda(mb, R, f, T=.13):
    """Assi lunghe consumate in tre corsi sovrapposti, svergolate, con le teste mangiate; sotto, tavolato e bordi chiusi."""
    nu, nv = L3(14, 8, 4), L3(6, 4, 2); fl = (f(.6, .3)-f(.5, .3)).cross(f(.5, .4)-f(.5, .3)).z < 0
    with tint(mb, '#7E6440'):
        sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, T)), nu, nv, W_PAINT[1], .62, lambda u, v: (tri_wave(v*1.4), tri_wave(u*3)), flip=not fl); sheet(mb, f, nu, nv, W_PAINT[1], .5, lambda u, v: (tri_wave(v*1.4), tri_wave(u*3)), flip=fl)
        sheet(mb, lambda u, v: f(u, 0)-Vector((0, 0, T*(1-v))), nu, 1, W_PAINT[1], .7, lambda u, v: (tri_wave(u*3), .4+.2*v), flip=fl)
        for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-Vector((0, 0, T*(1-v))), nv, 1, W_PAINT[1], .7, lambda u, v: (u, .4+.2*v), flip=fl == (q == 1))
    sd = R.uniform(0, 90); W = wide(f, .3); S = L3(5, 3, 2)
    for c, (v0, v1) in enumerate(((-.02, .47), (.37, .80), (.70, .995))):
        u = 0.
        while u < .995:
            w = R.uniform(.17, .33)*L3(1, 1.5, 2.6)/W; ub = min(1, u+w); ub = 1. if 1-ub < .035 else ub; e0 = v0+(R.uniform(-.045, .06) if c or C.lod == 0 else 0); tw = [R.uniform(0, .022) for _ in (0, 1)]; cur = R.uniform(-.01, .028)*(C.lod < 2); cold = R.uniform(.80, 1.12); rw = R.choice(W_PAINT); u0 = R.random(); g = .004*(C.lod < 2)
            V = []; us = []; cs = []
            for k in range(S+1):
                t = k/S; v = lerp(e0, v1, t); q = f(.5*(u+ub), max(0, v)); n_ = up_n(f, .5*(u+ub), min(.98, max(.02, v)))[1]; lift = L3(.035, .04, .085)+.055*(1-t)+cur*(1-t)**3
                for s_, uu in enumerate((u+g, .5*(u+ub), ub-g)):
                    p = f(uu, max(0, v))+(f(uu, 0)-f(uu, .05))*(max(0, -v)/.05); ck = -.012 if s_ == 1 else tw[s_ // 2]*(1-t)
                    if k == 0: p += (f(uu, .05)-f(uu, 0))*(.35*R.uniform(-.5, .5)) if C.lod == 0 else Vector()
                    V.append(p+n_*(lift+ck)); us.append(uv(rw, tri_wave(u0+t*.8), .1+.4*s_)); mo = max(0, n3((p.x*1.1, p.y*1.1, sd), 1.)*2.4-.22+.42*(1-v)**2); mo = min(.7, mo); sh = cold*(.72+.36*min(1, t*2.5)); cs.append((sh*(1-.34*mo), sh*(1-.12*mo), sh*(1-.45*mo)))
            m = len(V); V += [p-Vector((0, 0, .055)) for p in V]; us += us; cs += [tuple(.55*q for q in c_) for c_ in cs]; F = [(k*3+s, (k*3+s+1), (k+1)*3+s+1, (k+1)*3+s) for k in range(S) for s in (0, 1)]
            F += [(0+m, 1+m, 1, 0), (1+m, 2+m, 2, 1)]+[(k*3, (k+1)*3, (k+1)*3+m, k*3+m) for k in range(S)]+[(k*3+2+m, (k+1)*3+2+m, (k+1)*3+2, k*3+2) for k in range(S)]
            with tint(mb, R.choice(_RETI_TETTO)): mb.add(V, [q[::-1] for q in F] if fl else F, us, cs, smooth=False)
            u = ub
    for _ in range(L3(11, 0, 0)):                                                                  # muschio nelle conche e verso la gronda
        u, v = R.uniform(.04, .96), R.random()**1.8*.85; p, n_ = up_n(f, u, max(.02, v)); q = p+n_*.055
        with put(mb, q.x, q.y, q.z, 0, math.degrees(math.atan2(-n_.y, n_.z))): moss(mb, R, (0, 0, 0), R.uniform(.07, .14), R.choice(('#7E9040', '#8E9C4A', '#6C8238')), .32, 0, .5)

def _reti_rete(mb, f, nu, nv, col='#C2A878', r=.0105, bordo=.019):
    """Rete a rombi: due famiglie di fili a zig zag che si annodano; f(u, v) con v = 0 in alto. Fili a tre lati."""
    nu, nv = L3(nu, round(nu*.5), max(3, nu//5)), L3(nv, round(nv*.5), max(4, nv//6)); nv += nv % 2; k = L3(1, 1.6, 3.2); vs, cs, F = [], [], []
    def filo(P_, r):
        b = len(vs); P_ = [Vector(p) for p in P_]
        for i, p in enumerate(P_):
            d = (P_[min(i+1, len(P_)-1)]-P_[max(0, i-1)]).normalized(); s = d.cross(Vector((.21, .95, .23))).normalized(); t = s.cross(d); sh = .85+.3*n3(p, 1.7, 3)
            for q in range(3): a = 2.0944*q+.5; vs.append(p+(s*math.cos(a)+t*math.sin(a))*r); cs.append(sh*(1.1, .95, .6)[q])
        F.extend((b+i*3+q, b+(i+1)*3+q, b+(i+1)*3+(q+1) % 3, b+i*3+(q+1) % 3) for i in range(len(P_)-1) for q in range(3))
    for i in range(nu+1):
        for s in (1, -1): filo([f(min(1, max(0, (i+(.5*s if j % 2 else 0))/nu)), j/nv) for j in range(nv+1)], r*k)
    m = L3(nu, nu, nu); [filo([f(i/m, v) for i in range(m+1)], bordo*L3(1, 1.3, 2)) for v in (0, 1)]; [filo([f(u, j/nv) for j in range(nv+1)], bordo*L3(1, 1.3, 2)) for u in (0, 1)]
    a, b, c = vs[0], vs[3], vs[1]; o = (vs[0]+vs[1]+vs[2])/3; F = F if (b-a).cross(c-a).dot(a-o) > 0 else [q[::-1] for q in F]
    with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs)

def _reti_boa(mb, x, y, z, col, s=1.):
    with put(mb, x, y, z, 0, 0, 0, s), tint(mb, col): lathe(mb, [(0, 0, .7), (.075, .025, .95), (.12, .11, 1.15), (.09, .20, 1.1), (.03, .235, .8), (.03, .26, .7), (0, .265, .7)], PLASTER, n=L3(10, 7, 5))

def _reti_fascio(mb, R, x, y, z0, z1, r, col='#B49A6C', k=7):
    """Rete raccolta in un fascio appeso: pieghe profonde attorno a un cuore scuro, maglie sopra, due legature e i capi che pendono."""
    H_ = z1-z0; sd = R.uniform(0, 9); pr = ((0, .30), (.10, .80), (.27, 1.0), (.42, .92), (.52, .58), (.66, .98), (.82, .86), (.93, .30), (1, .22))
    def rag(t):
        for (a, p), (b, q) in zip(pr, pr[1:]):
            if t <= b: w = (t-a)/(b-a); w = w*w*(3-2*w); return lerp(p, q, w)
        return pr[-1][1]
    def f(u, v, g=0.): a = 6.2832*u+.5*v; q = r*rag(v)*(1+.24*math.cos(k*6.2832*u+sd+1.3*math.sin(v*5)))+g; return Vector((x+math.cos(a)*q, y+math.sin(a)*q*.8, z1-v*H_))
    with tint(mb, col): sheet(mb, lambda u, v: f(u, v, -.012), L3(35, 14, 6), L3(14, 7, 5), PLASTER, lambda u, v: .30+.36*(.5+.5*math.cos(k*6.2832*u+sd+1.3*math.sin(v*5))), flip=(f(.1, .3)-f(0, .3)).cross(f(0, .4)-f(0, .3)).dot(f(0, .3)-Vector((x, y, f(0, .3).z))) < 0)
    if C.lod == 0: _reti_rete(mb, f, 20, 20, col, .008, .010)
    for z, q in ((z1-.52*H_, .56), (z1-.05*H_, .28)): wrap(mb, x, y, z, r*q+.035, 3, '#D2B682')
    for i in range(L3(5, 2, 0)): a = 1.26*i+sd; cord(mb, [f(a/6.28 % 1, .97), Vector((x+math.cos(a)*r*.45, y+math.sin(a)*r*.4, z0-.05)), Vector((x+math.cos(a)*r*.5, y+math.sin(a)*r*.45, z0-R.uniform(.12, .20)))], .010, '#D2B682')

def _reti_casa(R):
    """Casa delle reti: torre di pietra alta 3 m, ballatoio sporgente, casotto a vetrate, reti stese. Il retro si apre sul gradone."""
    mb = MB(); a, F, X, Y, H = 1.35, 3.0, 1.45, 1.25, 1.95; x0, x1, y0, y1 = -2.35, 2.2, -2.15, 1.75; tb = lambda P_, r0, r1=None, col=_RETI_LEGNO, **k: _reti_tubo(mb, R, P_, r0, r1, col, **k)
    _reti_torre(mb, R, a, -.5, F-.3)
    slab(mb, R, x0, x1, y0, y1, F)                                                                 # ballatoio
    for i in range(L3(7, 7, 4)): x = lerp(x0+.45, x1-.45, i/L3(6, 6, 3)); tb([(x, -a+.2, F-.16), (x+R.uniform(-.03, .03), y0-R.uniform(.20, .34), F-.16)], .062, .058, col='#9A7E54', m=1)
    tb([(x0-.32, y0-.03, F-.05), (-.8, y0-.05, F-.10), (.7, y0-.03, F-.06), (x1+.30, y0-.05, F-.09)], .095, .085, col='#A88C5C')
    for x, k in ((x0+.2, -1), (x1-.2, 1)):                                                         # pali del fronte, stanno nelle loro collisioni
        tb([(x-.02*k, y0+.2, -.5), (x+.05*k, y0+.19, .7), (x-.02, y0+.21, 1.8), (x+.03, y0+.2, F-.18)], .150, .115); wrap(mb, x+.01, y0+.2, F-.55, .15, 3); wrap(mb, x+.02, y0+.2, .62, .165, 2)
        tb([(x, y0+.2, F-1.15), (x-.12*k, y0+.17, F-.70), (x-.62*k, y0+.16, F-.32)], .075, .065)
        tb([(x, y0+.2, F-1.05), (x, y0+.42, F-.58), (x, -a+.3, F-.36)], .07, .06)
    for x, k in ((-.98, -1), (.92, 1)):                                                            # pali a ridosso della torre con puntoni curvi
        tb([(x, -a-.33, -.4), (x+.05, -a-.27, .9), (x-.03, -a-.25, 2.0), (x, -a-.23, F-.06)], .125, .10, '#9A7E54'); wrap(mb, x, -a-.24, F-.72, .125, 3)
        tb([(x, -a-.24, F-1.0), (x+.03*k, -a-.42, F-.62), (x+.06*k, y0+.16, F-.32)], .078, .066); tb([(x, -a-.24, F-.95), (x+.12*k, -a-.26, F-.60), (x+.55*k, -a-.26, F-.34)], .068, .058)
    for sg in (-1, 1):
        for y in (-.75, .65)[:L3(2, 2, 1)]: tb([(sg*(a+.02), y, F-1.15), (sg*(a+.30), y+.02, F-.72), (sg*1.98, y, F-.30)], .085, .07)
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):                                   # casotto: davanzale alto, vetrate fra montanti
        zb, zt = F+.74, F+1.66
        gp = {0: [(.30, 1.05, F, F+1.80), (1.26, 1.96, zb, zt), (2.10, 2.72, zb, zt)], 1: [(.20, 1.14, zb, zt), (1.36, 2.30, zb, zt)], 2: [(.24, .82, zb, zt), (1.0, 1.9, F, F+1.80), (2.08, 2.68, zb, zt)], 3: [(.20, 1.14, zb, zt), (1.36, 2.30, zb, zt)]}[q]
        with put(mb, x, y, 0, rz):
            wall_boards(mb, R, 0, w, 0, F, F+H+.10, _RETI_ASSI, .19, gp); quad(mb, [(0, .04, F), (w, .04, F), (w, .04, F+H+.10), (0, .04, F+H+.10)], PLASTER, (.22, .16, .12)); C_ = [0, w]
            for g_ in gp:
                m_ = (g_[0]+g_[1])/2; W_ = g_[1]-g_[0]
                if g_[2] > F:
                    with put(mb, m_, -.05, g_[2]): win(mb, R, W_-.06, g_[3]-g_[2], frame='#9C8250', lit=True)
                    with tint(mb, '#B29A66'):
                        plank(mb, R, (m_, -.13, g_[2]-.03), (W_+.14, .20, .065)); plank(mb, R, (m_, -.085, g_[3]+.045), (W_+.12, .10, .10))
                        if C.lod < 2: [plank(mb, R, (m_+s_*(W_/2+.015), -.085, (g_[2]+g_[3])/2), (.075, .09, g_[3]-g_[2]+.04), long=2) for s_ in (-1, 1)]
                else:
                    with put(mb, m_, -.03, F): door(mb, R, W_, 1.80, arch=False, col=TEAL, stones=False, step=False)
                    C_ += [g_[0]-.09, g_[1]+.09]
            for i, x_ in enumerate(C_): r_ = .105 if i < 2 else .066; tb([(x_, -.05, F-.05), (x_+R.uniform(-.02, .02), -.06, F+1.), (x_, -.05, F+H+.10)], r_, r_*.92, _RETI_CHIARO, m=L3(3, 1, 1))
            tb([(-.24, -.07, F+H), (w*.5, -.07, F+H+.04), (w+.24, -.07, F+H)], .10, .095, '#B29A66')
            s0 = gp[0][1]+.10 if q in (0,) else 0
            if q in (0, 1, 3) and C.lod < 2: tb([(s0, -.075, F+.63), (w, -.075, F+.62)], .052, .05, _RETI_CHIARO, m=1); tb([(s0+.05, -.07, F+.10), ((s0+w)/2, -.075, F+.36), (w-.06, -.07, F+.56)], .045, .042, _RETI_CHIARO)
            if C.lod == 0 and q != 2:                                                              # vasetti e galleggianti sui davanzali
                for g_ in gp:
                    if g_[2] > F: x_ = lerp(g_[0], g_[1], R.choice((.22, .75))); _reti_boa(mb, x_, -.17, g_[2], R.choice(('#6FB6A8', '#C98E52', '#7FA0A8')), .55)
    rx0, rx1, yh, zE, zR = -X-.92, X+.92, Y+.95, F+H-.14, F+H+1.0                                  # tetto
    fs = [lambda u, v, sg=sg: Vector((lerp(rx0, rx1, u)*(1+.045*(1-v)**2)-.05*math.sin(v*3)*(2*u-1), sg*yh*(1-v), lerp(zE, zR, v**1.22)+(2*u-1)**2*(.15+.10*v)+.045*math.sin(u*8.5+sg*1.3)*(1-.6*v)-.05*math.sin(math.pi*v)*math.sin(u*5+1+sg))) for sg in (-1, 1)]
    for sg, f in zip((-1, 1), fs):
        _reti_falda(mb, R, f)
        for u in (0, 1):                                                                           # bordi grossi dei timpani, la punta si arriccia
            d = Vector((.05*(2*u-1), 0, -.05)); P_ = [f(u, v)+d for v in (1, .8, .6, .4, .2, 0)]; P_ += [P_[-1]+Vector((.03*(2*u-1), sg*.17, -.01)), P_[-1]+Vector((.05*(2*u-1), sg*.30, .09))]; tb(P_, .105, .070, '#B0935E', m=L3(2, 1, 1))
        tb([f(i/6, 0)+Vector((0, sg*.02, -.08)) for i in range(7)], .078, .078, '#A88C5C', m=L3(2, 1, 1))
        for i in range(L3(7, 7, 0)): u = (i+.5)/7; tb([f(u, 0)+Vector((0, sg*.13, -.21)), f(u, .22)-Vector((0, 0, .20)), f(u, .5)-Vector((0, 0, .19))], .050, .048, '#8E7048', m=1, n=L3(7, 4, 3))
        for sx in (-1, 1): tb([(sx*(X+.05), sg*(Y+.04), F+1.12), (sx*(X+.17), sg*(Y+.26), F+1.52), (sx*(X+.42), sg*(Y+.52), F+H-.05)], .062, .055, _RETI_CHIARO)   # saette d'angolo sotto la gronda
    ridge = [Vector((fs[0](i/6, 1).x, 0, fs[0](i/6, 1).z+.08)) for i in range(7)]; tb([ridge[0]+Vector((-.42, .02, .20)), ridge[0]+Vector((-.18, 0, .07))]+ridge+[ridge[-1]+Vector((.18, 0, .06)), ridge[-1]+Vector((.40, -.03, .17))], .125, .10, '#A2845A', m=L3(3, 2, 1))
    for i in (1, 3, 5): p = ridge[i]; (cord(mb, [p+Vector((dx, math.cos(t)*.155, math.sin(t)*.155-.01)) for t in (math.pi*(j/6*1.5-.25) for j in range(7))], .024) for dx in (0,)) and [cord(mb, [p+Vector((dx, math.cos(t)*.150, math.sin(t)*.150-.01)) for t in (math.pi*(j/6*1.5-.25) for j in range(7))], .022*L3(1, 1.4, 2)) for dx in ((-.03, .03) if C.lod < 2 else (0,))]
    for sx, rz in ((-1, -90), (1, 90)):                                                            # timpani di assi con ometto e saette
        uu = (sx*X-rx0)/(rx1-rx0); top = lambda y: fs[0](uu, 1-min(1, abs(y)/yh)).z-.14
        with put(mb, sx*X, 0, 0, rz):
            wall_boards(mb, R, -Y, Y, 0, F+H+.06, lambda y: top(y)+.03, _RETI_ASSI, .20)
            P_ = [(-Y, .02, F+H), (Y, .02, F+H), (Y, .02, top(Y)), (0, .02, top(0)), (-Y, .02, top(Y))]; quad(mb, P_, PLASTER, (.24, .18, .13), [(.1*i, .4) for i in range(5)])
            tb([(0, -.07, F+H), (.02, -.08, top(0)-.02)], .07, .065, _RETI_CHIARO, m=1); [tb([(s_*Y*.78, -.07, F+H+.03), (s_*Y*.5, -.09, F+H+.36), (s_*.06, -.08, F+H+.60)], .052, .045, _RETI_CHIARO) for s_ in (-1, 1)]
    def riva(p, q, k):                                                                             # parapetto: ritti storti, corrimano di ramo, cima in mezzo
        p, q = Vector(p), Vector(q); U = Vector((0, 0, .88)); L_ = [p.lerp(q, i/k) for i in range(k+1)]
        for c in L_: tb([c-Vector((0, 0, .06)), c+U*.5+Vector((R.uniform(-.02, .02), R.uniform(-.02, .02), 0)), c+U*1.09], .058, .046, '#9A7E54', m=1)
        tb([c+U+Vector((0, 0, R.uniform(-.035, .02))) for c in L_], .052, .047, '#A88C5C', m=L3(3, 2, 1))
        if C.lod == 0: [cord(mb, sag(c+U*.52, d+U*.52, .05), .018) for c, d in zip(L_, L_[1:])]
    riva((x0+.1, y0+.1, F), (x1-.1, y0+.1, F), 4); riva((x0+.1, y0+.1, F), (x0+.1, y1-.3, F), 3); riva((x1-.1, y0+.1, F), (x1-.1, y1-.3, F), 3)
    # reti: pieghe che nascono dai punti d'appiglio e si aprono scendendo
    def grande(u, v):
        t = u*5; j = abs(math.sin(math.pi*t)); x = lerp(-2.22, -.42, u)+.07*math.sin(6.2832*t)*v**.7; return Vector((x+(-1.35-x)*.16*v*v, y0-.27-.12*v**.6*math.cos(6.2832*t)-.05*math.sin(v*5+u*3), F-.13-.13*j*(1-v)-v*(.88+1.02*math.sin(math.pi*min(1, u*1.12+.10))**.8)-.05*math.sin(u*13)*v))
    _reti_rete(mb, grande, 24, 24, '#C8AE7C')
    def coda(u, v): t = u*3; return Vector((lerp(-.95, -.12, u)*(1-.12*v)-.06*v, y0-.24-.09*v**.6*math.cos(6.2832*t+1), F-.12-.09*abs(math.sin(math.pi*t))*(1-v)-v*(1.0+.35*math.sin(2.6*u+.3))))
    _reti_rete(mb, coda, 12, 18, '#8FA79A')
    def ring(u, v): t = u*4; s_ = v*1.6; x = lerp(1.42, 2.08, u); return Vector((x+.04*math.sin(6.2832*t)*v, y0+.17-min(1, s_*3)*.27-.06*math.cos(6.2832*t)*v**.6, F+.955-s_*(.92+.18*math.sin(3*u))))
    _reti_rete(mb, ring, 10, 20, '#B9A070')
    def fianco(u, v): t = u*5; return Vector((x1-.12+min(1, v*5)*.20+.10*(.5+.5*math.cos(6.2832*t))*v**.6, lerp(-1.75, .55, u)+.06*math.sin(6.2832*t)*v, F+.955-.02*math.sin(u*9)-v*(1.55+.75*math.sin(math.pi*u)**.7)))
    _reti_rete(mb, fianco, 26, 24, '#A9A07C')
    B = ('#6FB6A8', '#C98E52', '#C4543A', '#8FB0B8', '#D8C48E')
    for i, u in enumerate((.10, .32, .55, .80)): p = grande(u, 1); _reti_boa(mb, p.x, p.y, p.z-.20, B[i % 5], .85)
    for i, u in enumerate((.12, .45, .8)): p = fianco(u, 1); _reti_boa(mb, p.x, p.y, p.z-.20, B[(i+2) % 5], .85)
    for i, (x, l) in enumerate(((.18, .62), (.36, .40), (.50, .78))): cord(mb, [Vector((x, y0-.15, F-.10)), Vector((x+.01, y0-.15, F-l+.2))], .012*L3(1, 1.5, 2.2)); _reti_boa(mb, x+.01, y0-.15, F-l-.05, B[(i*3+1) % 5], .95)
    # bozzello: braccio curvo legato al parapetto, carrucola, fascio di rete a mezz'aria sopra le teste
    bx = 1.02; tb([(bx, y0+.02, F-.32), (bx, y0+.0, F+.7), (bx, y0-.16, F+1.22), (bx, y0-.72, F+1.42)], .078, .055, '#9A7E54'); wrap(mb, bx, y0+.02, F+.80, .10, 3); cy = y0-.64
    with put(mb, bx-.035, cy, F+1.16, 0, 0, 90), tint(mb, '#6E5038'): lathe(mb, [(0, -.0, .7), (.10, .0, .9), (.10, .02, 1.), (.075, .035, .6), (.10, .05, 1.), (.10, .07, .9), (0, .07, .7)], PLASTER, n=L3(12, 8, 6))
    cord(mb, [Vector((bx, cy+.0, F+1.38)), Vector((bx, cy, F+1.22))], .022); cord(mb, [Vector((bx, cy-.09, F+1.16)), Vector((bx, cy-.09, F-.06))], .017*L3(1, 1.4, 2)); cord(mb, [Vector((bx, cy+.09, F+1.18))]+[Vector((bx, lerp(cy+.09, y0+.10, t), lerp(F+1.18, F+.86, t)-.05*math.sin(math.pi*t))) for t in (.5, 1)], .017*L3(1, 1.4, 2))
    _reti_fascio(mb, R, bx, cy-.09, 2.36, F+.02, .21)
    _reti_fascio(mb, R, .0, -a-.36, 1.0, 2.44, .21, '#A8A284', 6); tb([(-.45, -a-.12, 2.44), (.0, -a-.34, 2.46), (.45, -a-.12, 2.44)], .042, .04, m=L3(2, 1, 1))
    for x, y, z in ((x0-.18, y0+.28, F-.88), (x0-.14, y0-.035, F-1.02), (1.72, -Y-.52, F+1.36), (-X-.5, -Y-.45, F+1.36)): lantern(mb, R, x, y, z)
    goods(mb, R, F+.01, ((('trap', -1.98, -1.45),) if not C.lod else ())+(('rope', -1.95, .3), ('barrel', 1.75, .9), ('pot', -1.72, -1.78), ('pot', .22, -1.52)))
    # ai piedi: nasse e ceste di chi pesca, barile, pala, remi, cime
    goods(mb, R, 0, (('barrel', .52, -1.85), ('barrel', 1.82, -1.0), ('rope', 1.15, -2.02), ('basket', 1.45, -1.72), ('crate', -1.95, .35)))
    trap(mb, R, -1.52, -1.72, 0, .36, .58); trap(mb, R, -.52, -1.98, 0, .33, .54); trap(mb, R, -1.86, -.62, 0, .34, .60) if C.lod < 2 else None; trap(mb, R, -1.02, -2.02, .26, .25, .5, 84, 25) if not C.lod else None; fish_heap(mb, R, 1.45, -1.72, .15, .16, 5)
    tb([(.18, -2.0, .02), (.12, -a-.17, 1.25)], .022, .02, m=1); 
    with put(mb, .18, -2.0, .0, 0, -12): 
        with tint(mb, '#8C8A86'): plank(mb, R, (0, 0, .14), (.20, .025, .28), long=2)
    for i, y in enumerate((-.35, .02)):
        tb([(a+.62, y, 0), (a+.20, y+.06, 2.15)], .028, .024, m=1)
        with put(mb, a+.23, y+.055, 1.98, 0, 0, -11): 
            with tint(mb, (TEAL, '#D8C48E')[i]): plank(mb, R, (0, 0, 0), (.035, .15, .55), long=2)
    tufts_at(mb, R, -2, 2, -a-.85, -a-.25, 0, L3(14, 7, 3)); cushions_(mb, R, [(R.uniform(-1.3, 1.3), -a-.25, 0, R.uniform(.12, .22)) for _ in range(4)])
    return mb, [((-a-.1, -a-.1, -.5), (a+.1, a+.1, F-.3)), ((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, F+H+.7)), ((x0+.05, y0+.05, -.5), (x0+.35, y0+.35, F-.3)), ((x1-.35, y0+.05, -.5), (x1-.05, y0+.35, F-.3))]

LATE["coast_net_house"] = weathered(_reti_casa)
