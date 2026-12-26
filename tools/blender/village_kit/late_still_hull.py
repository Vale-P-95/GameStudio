# ---------- la barca-casa di Stillmere (tavola b.jpg): scafo di pece alzato in secco, prua alta, bottega ritagliata nel fianco
# Scafo in due parametri: t = -1 prua, +1 poppa; w = 0 chiglia, 1 bordo. Porta, piano, scaletta e scala a pioli stanno dove stavano.
_HU_L, _HU_B, _HU_K, _HU_TM = 5.42, 2.50, 1.34, .36
_HU_P = ((0, 0), (.30, .025), (.50, .075), (.68, .165), (.84, .30), (.95, .46), (1., .64), (.99, .82), (.945, 1.))
def _hu_table():
    """Sezione maestra lisciata, a passo d'arco costante: w -> (semilarghezza, altezza) da 0 a 1."""
    q, D = [], [(-a, b) if i < 0 else (a, b) for i, (a, b) in [(-1, (.30, .025))]+list(enumerate(_HU_P))+[(9, (.88, 1.18))]]
    for i in range(1, len(D)-2):
        p0, p1, p2, p3 = D[i-1:i+3]
        for j in range(12): x = j/12; q.append(tuple(.5*(2*b+(c-a)*x+(2*a-5*b+4*c-d)*x*x+(3*b-a-3*c+d)*x**3) for a, b, c, d in zip(p0, p1, p2, p3)))
    q.append(_HU_P[-1]); s = [0.]
    for a, b in zip(q, q[1:]): s.append(s[-1]+math.hypot((b[0]-a[0])*_HU_B, (b[1]-a[1])*4.2))
    return q, [x/s[-1] for x in s]
_HU_Q, _HU_S = _hu_table()
def _hu_sec(w):
    w = min(max(w, 0), 1); i = next((i for i in range(1, len(_HU_S)) if w <= _HU_S[i]), len(_HU_S)-1); x = (w-_HU_S[i-1])/(_HU_S[i]-_HU_S[i-1]); return tuple(lerp(a, b, x) for a, b in zip(_HU_Q[i-1], _HU_Q[i]))
def _hu_g(t): return 5.38+(3.50*((_HU_TM-t)/(1+_HU_TM))**1.75 if t < _HU_TM else 1.25*((t-_HU_TM)/(1-_HU_TM))**1.8)          # insellatura
def _hu_k(t): D = _hu_g(-1 if t < 0 else 1)-.35-_HU_K; return _HU_K+D*(1-max(0, 1-abs(t)**2.8)**.55)                        # chiglia tonda che diventa ruota di prora
def _hu_b(t): return _HU_B*max(0, 1-abs(t)**(2.5 if t < 0 else 2.8))**.62+.05
def _hu_pt(t, w, sg=-1, out=0.):
    """Punto dello scafo; sg = -1 fianco verso chi guarda; out = distanza dal fasciame verso fuori."""
    e = .02; fy = lambda h: max(h, 1e-4)**(.55*abs(t)**2.5); B, H, k = _hu_b(t), _hu_g(t)-_hu_k(t), _hu_k(t); c = lambda w: (lambda y, h: (y*fy(h)*B, k+h*H))(*_hu_sec(w))
    y, z = c(w)
    if out: a, b = c(max(0, w-e)), c(min(1, w+e)); n = Vector((b[1]-a[1], -(b[0]-a[0]))); n = n.normalized() if n.length > 1e-6 else Vector((1, 0)); y += n.x*out; z += n.y*out
    return Vector((_HU_L*t, sg*y, z))
def _hu_w(t, z):
    """w del fianco alla quota z."""
    h = min(max((z-_hu_k(t))/(_hu_g(t)-_hu_k(t)), 0), 1); i = next((i for i in range(1, len(_HU_Q)) if h <= _HU_Q[i][1]+1e-9), len(_HU_Q)-1); a, b = _HU_Q[i-1][1], _HU_Q[i][1]; return lerp(_HU_S[i-1], _HU_S[i], min(1, max(0, (h-a)/max(1e-6, b-a))))
_HU_X0, _HU_X1, _HU_ZB, _HU_ZT = -2.45, 1.98, 1.92, 4.08                                            # apertura lunga e bassa nel fianco
def _hu_low(x): return _HU_ZB+.02+(.62*((-1.72-x)/.73)**1.6 if x < -1.72 else .42*((x-1.45)/.53)**1.6 if x > 1.45 else 0)
def _hu_up(x): s = (x-(_HU_X0+_HU_X1)/2)/((_HU_X1-_HU_X0)/2); return _HU_ZT-.62*abs(s)**3.2-.05*s
def _hu_sweep(mb, P_, N_, w, d, col, cs=1.):
    """Trave squadrata lungo P_: larga w (lungo Y), spessa d lungo le normali N_."""
    with tint(mb, col):
        vs = [p+Vector((0, a*w/2, 0))+n*b*d for p, n in zip(P_, N_) for a, b in ((-1, 0), (-.86, 1), (.86, 1), (1, 0))]; m = len(P_); ln = [0.]; [ln.append(ln[-1]+(b-a).length/2.1) for a, b in zip(P_, P_[1:])]
        for a, b, c in ((0, 1, .8), (1, 2, 1.), (2, 3, .8), (3, 0, .7)):
            V = [vs[i*4+j] for i in range(m) for j in (a, b)]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)]; o = (V[1]-V[0]).cross(V[2]-V[0]); w_ = N_[0] if a == 1 else -N_[0] if a == 3 else Vector((0, -1 if a == 0 else 1, 0)); F = F if (V[1]-V[0]).cross(V[3]-V[0]).dot(w_) > 0 else [f[::-1] for f in F]
            mb.add(V, F, [uv(W_PAINT[2], tri_wave(ln[i]), .1+.8*j) for i in range(m) for j in (0, 1)], [c*cs*q for i in range(m) for q in ((.8, 1.25) if a == 0 else (1.25, 1.25) if a == 1 else (1.25, .8))], smooth=False)
        e = vs[-4:]; f = (0, 1, 2, 3); mb.add(e, [f, f[::-1]], [uv(ENDS[0], *q) for q in ((.2, .2), (.2, .8), (.8, .8), (.8, .2))], [1.6]*4, smooth=False)
def _hu_tube(mb, P_, r, col, ring=False):
    """Listone tondo e continuo lungo P_ (chiuso con ring): luce sopra, ombra sotto."""
    n = L3(7, 5, 3); m = len(P_); V, cs, us = [], [], []; at = (lambda i: P_[i % m]) if ring else (lambda i: P_[min(max(i, 0), m-1)])
    for i in range(m+ring):
        d = (at(i+1)-at(i-1)).normalized(); s_ = d.cross(Vector((0, 1, 0))).normalized(); u = s_.cross(d)
        for k in range(n): a = 2*math.pi*k/n; o = s_*math.cos(a)+u*math.sin(a); V.append(at(i)+o*r*(1+.08*math.sin(i*2.1+k))); cs.append(1.05+.45*o.z); us.append(uv(W_PAINT[0], tri_wave(i*.17), tri_wave(k/n*2)))
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m-1+ring) for k in range(n)]; a, b, c = (V[j] for j in F[0][:3]); F = F if (b-a).cross(c-a).dot((a+b)/2-P_[0]) > 0 else [f[::-1] for f in F]
    with tint(mb, col): mb.add(V, F, us, cs)
def _hu_planking(mb, R, T_):
    """Corsi larghi a sovrapposizione: il labbro basso prende luce calda, sotto resta il solco nero. Le tavole hanno teste sfalsate."""
    n = L3(9, 9, 5); rows = L3(((0, .118, .9), (.09, .124, 2.6), (.24, .114, 1.25), (.62, .078, .90), (1., .010, .45)), ((0, .118, 2.1), (.30, .11, 1.05), (1., .010, .55)), ((0, .115, 1.7), (1., .010, .6)))
    warm = lambda c: (c*(1+.22*max(0, c-1)), c, c*(1-.16*max(0, c-1)))
    for sg in (-1, 1):
        for q in range(n):
            wa, wb = q/n, (q+1)/n; w0 = R.random(); cut = sorted(R.sample(range(4, len(T_)-4), 3)) if C.lod < 2 else []; cut = [c for i, c in enumerate(cut) if not i or c-cut[i-1] > 4]
            for a, b in zip([0]+cut, cut+[len(T_)-1]):
                sh = R.uniform(.84, 1.16); red = R.uniform(-.04, .07)
                H_ = [i for i in range(len(T_)) if min(abs(T_[i]*_HU_L-_HU_X0), abs(T_[i]*_HU_L-_HU_X1)) < 1e-4 and a < i < b] if sg < 0 else []
                for a, b, part in [(u, v, k) for u, v in zip([a]+H_, H_+[b]) for hole in (sg < 0 and _HU_X0 < (T_[u]+T_[v])/2*_HU_L < _HU_X1,) for k in ((0, 1) if hole else (0,))]:      # sotto e sopra l'apertura
                    hole = sg < 0 and _HU_X0 < (T_[a]+T_[b])/2*_HU_L < _HU_X1; V, cs, us, F, V2, F2 = [], [], [], [], [], []
                    for i in range(a, b+1):
                        t = T_[i]; x = t*_HU_L; lo, hi = wa, wb
                        if hole: wl, wu = _hu_w(t, _hu_low(x)), _hu_w(t, _hu_up(x)); lo, hi = (min(lo, wl), min(hi, wl)) if part == 0 else (max(lo, wu), max(hi, wu))
                        j = .010*math.sin(t*23+q*2.3)
                        for e, o, c in rows: V.append(_hu_pt(t, lerp(lo, hi, e), sg, (o+j)*(1-.45*abs(t)**6))); cs.append(warm(c*sh*(1+.10*math.sin(t*41+q*5+e*3)))); us.append(uv(W_PAINT[1], tri_wave(w0+t*1.6), .08+.84*e))
                        V2 += [_hu_pt(t, lo, sg, -.02), _hu_pt(t, lo, sg, (.118+j)*(1-.45*abs(t)**6))]
                    m = len(rows)
                    for i in range(b-a):
                        for j in range(m-1):
                            f = (i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1)
                            if (V[f[0]]-V[f[3]]).length+(V[f[1]]-V[f[2]]).length > .004: F.append(f if sg < 0 else f[::-1])
                        if (V[i*m]-V[i*m+m-1]).length+(V[(i+1)*m]-V[(i+1)*m+m-1]).length > .02: f = (2*i, 2*i+2, 2*i+3, 2*i+1); F2.append(f if sg < 0 else f[::-1])
                    with tint(mb, '#362E30'):
                        if F: cs = [(c[0]*(1+red), c[1], c[2]*(1-red)) for c in cs]; mb.add(V, F, us, cs, smooth=True)
                        if F2 and C.lod < 2: mb.add(V2, F2, [uv(W_PAINT[1], .2, .2)]*len(V2), [.16, .30]*(b-a+1), smooth=False)
_HU_TA, _HU_TB = -.74, .80
def _hu_tarp_pt(t, v, e=0.):
    """Telo: v = 0 orlo verso chi guarda, 1 orlo dietro; cavalca il bordo come un cuscino e s'insella tra una corda e l'altra."""
    sg, q = (-1, v) if v < .5 else (1, 1-v); hem = .50+.07*math.sin(t*17+sg)+.04*math.sin(t*41); W = lambda d: _hu_w(t, _hu_g(t)-d)
    puff = .035*abs(math.sin((t+.05)*math.pi*4.6))**.7
    if q < .22:                                                                                     # la parte che scende fuori bordo
        r = q/.22; d = hem*(1-r); o = .145+(.10+puff)*math.sin(math.pi*min(1, r*1.05+.12))**.8; p = _hu_pt(t, W(d), sg, o+e); p.z += .10*r**3; return p
    a, b = _hu_pt(t, 1, -1, .18), _hu_pt(t, 1, 1, .18); s = (v-.22)/.56; h = (.50 if t > -.3 else lerp(.10, .50, (t-_HU_TA)/(-.3-_HU_TA)))*(1-.7*max(0, t-.4)/.4); c = math.sin(math.pi*min(1, max(0, s)))
    p = a.lerp(b, s); p.z = _hu_g(t)+.09+h*c**.75+(puff+e)*(.4+.6*c)+.022*math.sin(s*23+t*9)*c; return p
def _hu_tarp(mb, R):
    nu, V_ = L3(46, 24, 11), L3([.0, .035, .08, .13, .18, .22]+[.22+.56*i/12 for i in range(1, 12)]+[.78, .82, .87, .92, .965, 1.], [0, .06, .14, .22, .36, .5, .64, .78, .86, .94, 1], [0, .12, .22, .5, .78, .88, 1]); m = len(V_); U_ = [lerp(_HU_TA, _HU_TB, i/nu) for i in range(nu+1)]
    vs, cs, us = [], [], []
    for t in U_:
        f = abs(math.sin((t+.05)*math.pi*4.6))
        for v in V_: q = min(v, 1-v); c = lerp(.62, 1.05, f)+.55*max(0, 1-abs(q-.17)/.09)+.10*math.sin(v*40+t*9); vs.append(_hu_tarp_pt(t, v)); cs.append((c*1.10, c*.97, c*.86)); us.append(uv(W_PAINT[1], tri_wave(t*1.5+3), tri_wave(v*3)))
    with tint(mb, '#3F3533'):
        mb.add(vs, [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(m-1)], us, cs)
        for sg, v in ((-1, 0.), (1, 1.)):                                                           # rovescio dell'orlo, contro il fasciame
            P_ = [p for t in U_ for p in (_hu_tarp_pt(t, v), _hu_pt(t, _hu_w(t, _hu_g(t)-.36), sg, .05))]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(nu)]; mb.add(P_, F if sg < 0 else [f[::-1] for f in F], [uv(W_PAINT[1], .3, .3)]*len(P_), [.35, .15]*(nu+1), smooth=False)
        for t, d in ((_HU_TA, -1), (_HU_TB, 1)):                                                    # capi del telo: cadono a pieghe sul ponte
            J = [v for v in V_ if .2 < v < .8]; P_ = []
            for i, v in enumerate(J): p = _hu_tarp_pt(t, v); P_ += [p, Vector((p.x+d*(.10+.06*(i % 2)), p.y*.97, _hu_g(t+d*.02)-.34))]
            F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(J)-1)]; mb.add(P_, F if d < 0 else [f[::-1] for f in F], [uv(W_PAINT[1], .1+.8*(i//2)/len(J), .2+.5*(i % 2)) for i in range(len(P_))], [.95 if (i//2) % 2 else .5 for i in range(len(P_))], smooth=False)
    for t0, t1, v0, v1, c in ((-.50, -.36, .10, .30, '#8A7463'), (-.40, -.30, .23, .40, '#786555'), (.50, .60, .60, .74, '#7E6A5A'))[:L3(3, 3, 1)]:                       # toppe cucite
        k = L3(8, 4, 2); G = [_hu_tarp_pt(lerp(t0, t1, i/k)+.010*math.sin(j*5), lerp(v0, v1, j/k)+.006*math.sin(i*4), .05) for i in range(k+1) for j in range(k+1)]
        with tint(mb, c): mb.add(G, [(i*(k+1)+j, (i+1)*(k+1)+j, (i+1)*(k+1)+j+1, i*(k+1)+j+1) for i in range(k) for j in range(k)], [uv(PLASTER, .2+.3*(i//(k+1))/k, .2+.3*(i % (k+1))/k) for i in range(len(G))], [.95]*len(G))
def _hu_ropes(mb, R, posts):
    if C.lod == 2: return
    for t in (-.62, -.26, -.05, .16, .30, .66):                                                    # legature minori, annodate all'orlo
        cord(mb, [_hu_tarp_pt(t+.006*math.sin(i), i/18, .03) for i in range(19)], .026, '#A07F55')
        for v in (0., 1.): cord(mb, [_hu_tarp_pt(t, v, .03), _hu_pt(t+.004, _hu_w(t, _hu_g(t)-.85), -1 if v < .5 else 1, .15)], .022, '#A07F55')
    for (x, y, z) in posts:                                                                         # legature maestre: dal palo, sopra il telo, giu' fin sotto la chiglia
        for d in (-.012, .012):
            t = x/_HU_L+d; top = [_hu_tarp_pt(t, i/18, .05) for i in range(19)]; down = [_hu_pt(t, _hu_w(t, _hu_g(t)-.5)*(1-i/9), 1, .17) for i in range(1, 9)]
            cord(mb, [Vector((x+d*5, y-.10, z-.12)), Vector((x+d*3, y-.10, z+.22))]+top+down, .036, '#B08A58')
        if C.lod == 0: cord(mb, [_hu_tarp_pt(x/_HU_L+.02, .10, .09), _hu_tarp_pt(x/_HU_L+.045, .03, .10), _hu_tarp_pt(x/_HU_L+.05, 0, .06)-Vector((0, .02, .35))], .024, '#B08A58')
def _hu_ends(mb, R):
    """Ruota di prora e di poppa, chiglia, bordo e ponticelli alle punte."""
    tar = '#43383A'
    for d, tk in ((-1, .30), (1, .30)):
        T_ = [d*(tk+(1-tk)*math.sin(math.pi/2*i/L3(14, 8, 5))) for i in range(L3(15, 9, 6))]; P_ = [Vector((_HU_L*t, 0, _hu_k(t))) for t in T_]; ge = _hu_g(d); e = P_[-1]; P_ += [Vector((e.x+d*.02, 0, ge+.02)), Vector((e.x-d*(.02 if d < 0 else -.03), 0, ge+(.30 if d < 0 else .26)))]
        N_ = []
        for i in range(len(P_)): a = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); N_.append(Vector((d*a.z, 0, -abs(a.x))) if i else Vector((0, 0, -1)))
        _hu_sweep(mb, [p-n*.12 for p, n in zip(P_, N_)], N_, .30 if d < 0 else .26, .36 if d < 0 else .32, tar)
        if C.lod < 2:
            for q, k in (((.80 if d < 0 else .85), 4), (.985, 3)):
                t = d*q; o = Vector((_HU_L*t, 0, _hu_k(t))); a = (Vector((_HU_L*(t+d*.01), 0, _hu_k(t+d*.01)))-o).normalized(); n = Vector((d*a.z, 0, -abs(a.x)))
                for j in range(k): cord(mb, [o+a*(j*.075+.02*s)+n*b+Vector((0, c, 0)) for s, (b, c) in enumerate(((-.16, -.26), (.10, -.19), (.27, -.15), (.27, .15), (.10, .19), (-.16, .26)))], .034, '#A07F55')
    with tint(mb, tar): log(mb, R, (-1.75, 0, _HU_K-.04), (1.75, 0, _HU_K-.04), .13, .13, wob=.05, seg=3)
    for sg in (-1, 1):                                                                              # bordo di legno piu' chiaro, consumato, dove il telo non copre
        for t0, t1 in ((-.995, _HU_TA+.03), (_HU_TB-.03, .995)):
            k = L3(8, 5, 3); P_ = [_hu_pt(lerp(t0, t1, i/k), 1, sg, .03)+Vector((0, 0, .03)) for i in range(k+1)]
            _hu_tube(mb, P_, .095, '#5C4638')
    for t0, t1 in ((-.99, _HU_TA+.02), (_HU_TB-.02, .99)):
        k = L3(8, 5, 3); V = [p for i in range(k+1) for t in (lerp(t0, t1, i/k),) for p in (_hu_pt(t, 1, -1, -.03), _hu_pt(t, _hu_w(t, _hu_g(t)-.36), -1, -.05), _hu_pt(t, _hu_w(t, _hu_g(t)-.36), 1, -.05), _hu_pt(t, 1, 1, -.03))]
        with tint(mb, '#7A6150'): [mb.add([V[4*i+j] for i in range(k+1) for j in (c, c+1)], [(2*i, 2*i+2, 2*i+3, 2*i+1)[::1] for i in range(k)], [uv(W_PAINT[1], tri_wave(i*.4), .1+.8*j) for i in range(k+1) for j in (0, 1)], [s]*(2*k+2), smooth=False) for c, s in ((0, .6), (1, .85), (2, .6))]
def _hu_niche(mb, R, yb):
    """La bottega dentro lo scafo: parete di tavole, pavimento, soffitto e fianchi che combaciano col taglio del fasciame."""
    k = L3(22, 12, 6); X_ = [lerp(_HU_X0, _HU_X1, i/k) for i in range(k+1)]; ed = lambda x, z, o=.10: _hu_pt(x/_HU_L, _hu_w(x/_HU_L, z), -1, o)
    lo, hi = [ed(x, _hu_low(x)) for x in X_], [ed(x, _hu_up(x)) for x in X_]; LO, HI = [Vector((x, yb, _hu_low(x))) for x in X_], [Vector((x, yb, _hu_up(x))) for x in X_]
    def strip(A, B, col, ca, cb, fl): 
        with tint(mb, col): F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(A)-1)]; mb.add([p for q in zip(A, B) for p in q], [f[::-1] for f in F] if fl else F, [uv(W_PAINT[1], .1+.8*i/len(A), j) for i in range(len(A)) for j in (.1, .9)], [c for _ in A for c in (ca, cb)], smooth=False)
    strip(lo, LO, '#C08F5C', 1., 1.15, False); strip(hi, HI, '#A87648', .7, 1.05, True)
    for x, fl in ((_HU_X0, 0), (_HU_X1, 1)): Z_ = [lerp(_hu_low(x), _hu_up(x), i/5) for i in range(6)]; strip([ed(x, z) for z in Z_], [Vector((x, yb, z)) for z in Z_], '#8E6440', .7, 1.05, bool(fl))
    n = L3(20, 12, 6)
    for i in range(n):                                                                              # tavole della parete: miele a sinistra, verde acqua attorno a finestra e porta
        a, b = lerp(_HU_X0, _HU_X1, i/n), lerp(_HU_X0, _HU_X1, (i+1)/n); teal = (a+b)/2 > -.80; c = R.choice(('#7FB5A2', '#74AA98', '#8BBDA8', '#6BA08F') if teal else ('#D69C60', '#C68C54', '#E0AA6C', '#BC8450')); g = .006
        with tint(mb, c): mb.add([(a+g, yb, _hu_low(a)-.02), (b-g, yb, _hu_low(b)-.02), (b-g, yb-.004, _HU_ZB+1.2), (a+g, yb-.004, _HU_ZB+1.2), (b-g, yb, _hu_up(b)+.02), (a+g, yb, _hu_up(a)+.02)], [(0, 1, 2, 3), (3, 2, 4, 5)], [uv(W_PAINT[i % 2], *q) for q in ((.05, .1), (.05, .9), (.4, .9), (.4, .1), (.8, .9), (.8, .1))], [.92, .92, 1.25, 1.25, .95, .95], smooth=False)
    quad(mb, [(_HU_X0, yb+.02, _HU_ZB), (_HU_X1, yb+.02, _HU_ZB), (_HU_X1, yb+.02, _HU_ZT), (_HU_X0, yb+.02, _HU_ZT)], DARK, 1.)
    rim = [ed(x, _hu_low(x), .13) for x in X_[::L3(1, 1, 1)]]+[ed(_HU_X1, lerp(_hu_low(_HU_X1), _hu_up(_HU_X1), q), .13) for q in (.33, .66)]+[ed(x, _hu_up(x), .13) for x in X_[::-1]]+[ed(_HU_X0, lerp(_hu_up(_HU_X0), _hu_low(_HU_X0), q), .13) for q in (.33, .66)]
    _hu_tube(mb, rim, .07, '#5E4433', True)                                                         # cornice curvata: chiude il taglio
def marsh_boat_house(R):
    """La barca-casa della tavola: grande scafo di pece in secco su pali, prua alta, telo legato, bottega aperta nel fianco e tubo da stufa."""
    mb = MB(); F = 1.2; zb = _HU_ZB; yb = -.25; ys_ = -1.53                                        # ys_ = orlo del piano della bottega, com'era
    px0, px1, py0, py1 = -3.4, 3.6, -3.3, 2.2; xs, ys = (-3.1, -1.05, 1.05, 3.3), (-3.0, -.4, 1.9); legs(mb, R, xs, ys, F, .16); slab(mb, R, px0, px1, py0, py1, F)
    N = L3(44, 26, 13); T_ = [(lambda s: .5*s+.5*math.sin(math.pi/2*s))(2*i/N-1)*.996 for i in range(N+1)]
    for x in (_HU_X0, _HU_X1): i = min(range(N+1), key=lambda i: abs(T_[i]*_HU_L-x)); T_[i] = x/_HU_L
    _hu_planking(mb, R, T_); _hu_ends(mb, R); _hu_tarp(mb, R); posts = ((-2.72, -2.84, 4.62), (2.72, -2.80, 4.46)); _hu_ropes(mb, R, posts); _hu_niche(mb, R, yb)
    planks_y(mb, R, -1.74, 1.72, ys_-.14, yb, zb+.03)                                               # piano della bottega con lo sporto davanti
    with put(mb, 1.15, yb-.03, zb+.03): door(mb, R, .88, 1.80, arch=False, col='#3E7F74', stones=False, step=False)
    with put(mb, -.02, yb-.05, zb+.98): win(mb, R, .58, .62, lit=True, frame='#8A6844')
    lantern(mb, R, .50, yb-.24, zb+1.62); lantern(mb, R, -.72, yb-.24, zb+1.70)
    with put(mb, -1.36, yb-.03, zb):                                                                # banco e mensole cariche
        with tint(mb, '#A9804F'): plank(mb, R, (.0, -.34, .80), (1.10, .60, .07), long=0); [plank(mb, R, (x, y, .40), (.09, .09, .80), long=2) for x in (-.36, .48) for y in (-.56, -.10)]; [plank(mb, R, (-.12, -.13, z), (1.36, .24, .045), long=0) for z in (1.24, 1.62)]; [plank(mb, R, (x, -.10, 1.40), (.05, .16, .72), long=2) for x in (-.70, .50)]
        for x, z, c in ((-.55, 1.26, '#C4643C'), (-.28, 1.26, '#8FA7A0'), (.02, 1.26, '#C99A55'), (.33, 1.26, '#B5523A'), (-.40, 1.64, '#7F9C93'), (-.05, 1.64, '#C27A48'), (.30, 1.64, '#A9894F'), (.36, .83, '#B4583A')):
            with put(mb, x, -.13 if z > 1 else -.40, z, 0, 0, 0, .52), tint(mb, c): lathe(mb, [(.10, 0, .7), (.20, .10, 1), (.21, .24, 1.1), (.12, .36, .9), (.13, .42, 1.1), (0, .42, .4)], PLASTER, n=L3(10, 7, 4))
        with put(mb, -.12, -.36, .84, 25): plank(mb, R, (0, 0, .03), (.5, .10, .05), long=0); log(mb, R, (-.1, .15, .03), (.3, .12, .03), .025, wob=.1)
    goods(mb, R, zb+.03, (('basket', -1.30, -1.18), ('barrel', -.62, -.62)))
    stair(mb, R, (.6, py0+.25, F), (.6, ys_-.22, zb+.03), 1.1, rails=())
    with tint(mb, '#86684A'):
        for x, y, z in posts: log(mb, R, (x-.03, y+.02, F-.08), (x, y, z), .155, .125, wob=.16)     # i due pali maestri ai lati dell'apertura
    for x, y, z in posts: wrap(mb, x, y, z-.20, .165, 5, '#B08A58')
    with tint(mb, BOAT2):
        for x in (-3.05, -1.9, 2.15, 3.15):                                                         # puntelli dal piano al fianco, e taccate sotto la chiglia
            t = x/_HU_L; z = _hu_k(t)
            for sg in ((1,) if _HU_X0-.2 < x < _HU_X1+.3 else (-1, 1)): p = _hu_pt(t, .30, sg, .10); log(mb, R, (x, sg*(abs(p.y)+.38), F-.05), p-Vector((0, sg*.05, -.06)), .12, .10, wob=.14)
            log(mb, R, (x, -.62, F+.09), (x, .62, F+.09), .12, wob=.1); log(mb, R, (x, 0, F+.05), (x, 0, z-.02), .17, .15, wob=.1) if z > F+.36 else None
        for x, y in ((-4.15, -.62), (-4.15, .62), (4.15, .60)):                                      # pali dall'acqua fin sotto prua e poppa
            t = x/_HU_L; p = _hu_pt(t, _hu_w(t, _hu_k(t)+.75), 1 if y > 0 else -1, .05); log(mb, R, (x*1.02, y*1.45, -2.), (x, p.y*1.02, p.z+.05), .17, .14, wob=.18)
    for i in range(L3(9, 6, 3)): a = i*2.4; boulder(mb, R, (-2.45+.75*math.cos(a)*((i % 3)+1)/3, .1+1.0*math.sin(a)*((i % 3)+1)/3, F-.02), (.32, .28, .24), .08) if 'boulder' in globals() else None
    stovepipe(mb, R, 1.55, .35, _hu_g(.3)+.25, 7.15, .19)
    for z in (6.15, 6.6): 
        with put(mb, 1.55, .35, z), tint(mb, '#7E3F2C'): lathe(mb, [(.19, 0, .7), (.215, .03, 1), (.215, .08, 1), (.19, .11, .8)], PLASTER, n=L3(10, 7, 5))
    lantern(mb, R, 2.72, -3.10, F+2.35)
    rail(mb, R, (px0+.1, py0+.1, F), (-.1, py0+.1, F), .92, 2); rail(mb, R, (1.4, py0+.1, F), (px1-.1, py0+.1, F), .92, 2); hung_net(mb, R, px0+.2, -1.7, py0+.05, F+.9, 1.7, 2.)
    goods(mb, R, F+.01, (('barrel', 3.16, -2.5), ('crate', 2.2, -2.75), ('trap', -2.95, -2.35), ('basket', -1.2, -2.6), ('rope', -.55, -2.75), ('barrel', -1.75, -2.65), ('trap', 3.1, 1.6))); ladder(mb, R, (px1+.75, -1.6, -1.2), (px1+.02, -1.6, F+.8), .55)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(3.4, 4.4), R.uniform(-3., 2.4)) for _ in range(18)], 1.4)
    # collisioni: la pelle vera dello scafo (rada) col telo sopra, piu' piano, scaletta, parete di fondo e capi della bottega
    X_ = [-5.4, -5.1, -4.6, -3.9, -3.2, _HU_X0, -1.7, -.9, 0, .8, 1.45, _HU_X1, 2.8, 3.6, 4.4, 5.0, 5.38]; W_ = [0, .2, .4, .6, .8, 1.]; V, FF = [], []
    for sg in (-1, 1):
        for a, b in zip(X_, X_[1:]):
            ta, tb = a/_HU_L, b/_HU_L; hole = sg < 0 and a >= _HU_X0-1e-6 and b <= _HU_X1+1e-6
            for wa, wb in zip(W_, W_[1:]):
                q = [(ta, wa, wb), (tb, wa, wb)]
                for part in ((0, 1) if hole else (0,)):
                    r = [(t, *((min(u, l), min(v, l)) if part == 0 else (max(u, h), max(v, h)))) if hole else (t, u, v) for t, u, v in q for l, h in ((_hu_w(t, _hu_low(t*_HU_L)), _hu_w(t, _hu_up(t*_HU_L))),)]
                    if sum(x[2]-x[1] for x in r) < .01: continue
                    P = [_hu_pt(r[0][0], r[0][1], sg, .10), _hu_pt(r[1][0], r[1][1], sg, .10), _hu_pt(r[1][0], r[1][2], sg, .10), _hu_pt(r[0][0], r[0][2], sg, .10)]; n = len(V); V += [tuple(p) for p in P]; f = (n, n+1, n+2, n+3); FF.append(f if sg < 0 else f[::-1])
    for a, b in zip(X_, X_[1:]):
        for v0, v1 in ((0, .5), (.5, 1)):
            n = len(V); top = lambda x, v: _hu_pt(x/_HU_L, 1, -1 if v < .5 else 1, .10) if v != .5 else Vector((x, 0, _hu_g(x/_HU_L)+(.60 if _HU_TA < x/_HU_L < _HU_TB else -.25))); V += [tuple(top(a, v0)), tuple(top(b, v0)), tuple(top(b, v1)), tuple(top(a, v1))]; FF.append((n, n+1, n+2, n+3))
    zc = _HU_ZT
    return mb, [((px0, py0, F-.3), (px1, py1, F)), ((-1.75, ys_-.2, F), (1.95, yb, zb+.03)), ((_HU_X0, yb, F), (_HU_X1, .6, zc)), ((_HU_X0-.5, -1.4, F+.3), (-1.75, yb, 2.35)), ((_HU_X0-.4, -2.0, 2.35), (_HU_X0, yb, zc)), ((_HU_X1, -2.0, zb+.1), (_HU_X1+.4, yb, zc)), ((_HU_X0, -1.9, zc), (_HU_X1, yb, zc+.4)), ((-1.9, yb-.66, zb), (-.80, yb, zb+.85)),
                ((.05, py0+.25, F-.2), (1.15, ys_-.2, zb), F, zb+.03), *[((x-.16, y-.16, F), (x+.16, y+.16, z)) for x, y, z in posts], ('mesh', V, FF)]+leg_boxes(xs, ys, F)
LATE["marsh_boat_house"] = marsh_boat_house
