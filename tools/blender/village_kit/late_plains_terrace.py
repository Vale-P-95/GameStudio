# ---------- Pianure: muri di contenimento a secco delle terrazze (tavola hollow-plains-insieme-borgo-sotto-rovina, primo piano e recinto delle arnie).
# Pietre di campo grandi e tondeggianti color crema, corsi che si leggono, ciglio di lastre in vista, sopra un prato basso che si fonde col terreno.
# Prende il posto delle quattro varianti di ruins.py (wall_dry): stessi agganci, stessa inclinazione e stesse scatole di collisione.
# Ai due capi i corsi stanno a quote comuni e si addentano a pettine: qualunque variante continua nell'altra. Le pietre nascono da un seme proprio, uguali nei tre livelli.
_TER_H, _TER_BAT = 2.5, .055
_TER_Z = (-.55, -.10, .30, .68, 1.02, 1.40, 1.72, 2.07, 2.36)                                             # corsi ai capi del modulo, uguali per tutte le varianti
_TER_CREAM = ('#F3D9A9', '#EFCE98', '#F6E0B6', '#E9C48C', '#F1D4A0', '#DFC7A0')
_TER_DARK = (.47, .35, .23)
# variante: scarto dei corsi al centro del modulo, massi alti due corsi (corso, da, a), larghezza media delle pietre, posti dei ciuffi nelle fughe
_TER_KIND = {
    'straight': dict(sd=411, dz=(0, .05, -.05, .04, -.04, .05, -.03, 0, 0), big=((1, .30, 1.02), (5, -1.02, -.46)), wd=.62, tuft=((-.62, 3), (.95, 4), (.18, 6), (-1.2, 2)), hang=((.55, 1.), (-1.15, .7))),
    'b': dict(sd=1302, dz=(0, -.07, .07, .09, .03, -.08, .02, -.04, 0), big=((3, -.95, -.22),), wd=.74, tuft=((.40, 2), (-.30, 5), (1.12, 6)), hang=((-.55, 1.2), (1.05, .8), (.25, .6))),
    'c': dict(sd=2217, dz=(0, .10, .04, -.09, -.10, -.02, .09, .04, 0), big=((1, -1.05, -.36), (4, .42, 1.05)), wd=.52, tuft=((-.05, 3), (.80, 2), (-.90, 5), (.35, 6), (-.45, 7)), hang=((-.95, 1.1), (.85, 1.2))),
    'bulge': dict(sd=3108, dz=(0, .03, .09, .05, -.03, -.06, -.04, 0, 0), big=((2, -.82, -.14),), wd=.56, tuft=((-1.0, 4), (-.5, 6), (.6, 3)), hang=((-.70, 1.), (.46, 1.), (.86, .8))),
}


def _ter_line(D, k):
    """Quota della fuga k lungo il modulo: ai capi quella comune, in mezzo quella della variante, sempre un po' ondulata."""
    def f(x):
        q = max(0., min(1., (1.5-abs(x))/.55)); q = q*q*(3-2*q); return _TER_Z[k]+q*(D['dz'][k]+(.045*n3((x*1.1, k*3.7+D['sd'], 0), 1.5, 6) if 0 < k < 8 else 0))
    return f


def _ter_stone(mb, V, q4, lo=None, hi=None, d=.15, back=0., tone=None, y=0.):
    """Pietra di campo: contorno dal quadrilatero q4 (antiorario, x-z) ad angoli molto smussati, faccia larga e quasi piana, spalla tonda. back = quanto entra nel muro (testate e lastre)."""
    cx, cz = sum(p[0] for p in q4)/4, sum(p[1] for p in q4)/4; w = max(p[0] for p in q4)-min(p[0] for p in q4); h = max(p[1] for p in q4)-min(p[1] for p in q4); m = min(w, h)
    r_ = [V.uniform(.10, .36) for _ in range(4)]; jt = [V.uniform(-.5, .5) for _ in range(12)]; tx, tz = V.uniform(-.17, .17), V.uniform(-.20, .10); dd = d*V.uniform(.80, 1.16)
    cell = S_PAINT[V.choice((0, 2, 3, 6))]; ou, ov = V.uniform(.0, .5), V.uniform(.0, .5); wash = V.random() < .45; pu, pv = V.uniform(.06, .42), V.uniform(.36, .62); e = V.uniform(.86, 1.02); wr = .012+abs(V.gauss(0, .03)); cxo, czo = V.uniform(-.2, .2), V.uniform(-.1, .22)
    if m < .06: return
    g = .008; P_ = [(x+math.copysign(g, cx-x), z+math.copysign(g, cz-z)) for x, z in q4]; O = []
    for i in range(4):
        (x, z), (xp, zp), (xn, zn) = P_[i], P_[i-1], P_[(i+1) % 4]; lp, ln = math.hypot(xp-x, zp-z), math.hypot(xn-x, zn-z); kr = L3(1.15, .75, 0); a, b = min(.46, r_[i]*m*kr/max(.01, lp)), min(.46, r_[i-1]*m*kr/max(.01, ln))
        A, B = (x+(xp-x)*a, z+(zp-z)*a), (x+(xn-x)*b, z+(zn-z)*b); K = (lerp((A[0]+B[0])/2, x, .52+.16*jt[i]), lerp((A[1]+B[1])/2, z, .52+.16*jt[i]))
        O += L3([A, K, B], [A, B], [(x, z)])
    n = len(O); M_ = max(w, h, .3); bv = min(.062, m*.21)
    rings = L3([(0., -back, .30), (.0, .50, .62), (.42, .88, .94), (1.1, 1., 1.)], [(0., -back, .34), (.62, .92, .97)], [(.0, .55, .95)] if not back else [(0., -back, .6), (.3, .9, .95)])
    vs, cs, us = [], [], []
    def add_(x, z, dep, sh, t):
        yy = y+back if dep < 0 else y-dd*dep*(1+tx*(x-cx)/w*2+tz*(z-cz)/h*2) if dep else y
        v = Vector((x, yy, z)); vs.append(v); W = mb.M @ v; up_ = (z-cz)/h; wet = lerp(.80, 1., max(0., min(1., W.z/.40))); big_ = 1+.09*n3((W.x*.7, W.z*.9, 3), 1.); s_ = sh*(1+.10*up_)*e*wet*big_
        cs.append(tuple(lerp(dk, 1., max(0., min(1., (sh-.2)/.7)))*s_*c for dk, c in zip((.86, .72, .58), (1+wr, 1., 1-1.6*wr)))); q = (back+.1 if dep <= 0 and back else 0)*(1 if z > cz else -1)
        U_, W_ = (x-cx)/M_, (z+q-cz)/M_; us.append(uv(PLASTER, pu+.13*(U_+.5), pv+.24*(W_+.5)) if wash else uv(cell, ou+.5*(U_+.5), ov+.5*(W_+.5)))
    for ins, dep, sh in rings:
        for i, (x, z) in enumerate(O):
            L = max(.01, math.hypot(cx-x, cz-z)); k = min(.62, ins*bv*(1.25+.5*jt[i % 12])/L); add_(x+(cx-x)*k, z+(cz-z)*k, dep if dep <= 0 else dep*(1+.07*jt[(i*5) % 12]), sh, ins)
    N = len(rings); F = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(N-1) for i in range(n)]
    if C.lod: F.append(tuple((N-1)*n+i for i in range(n)))
    else: add_(cx+cxo*w*.8, cz+czo*h*.8, 1.05, 1.03, 1); F += [((N-1)*n+i, (N-1)*n+(i+1) % n, N*n) for i in range(n)]
    with tint(mb, tone or V.choice(_TER_CREAM)): mb.add(vs, F, us, cs, smooth=C.lod == 0)


def _ter_rows(mb, D, V, gone=None):
    """Tutti i corsi del paramento, giunti sfalsati. gone(x, z) = dove il muro e' caduto."""
    J = {}; last = len(_TER_Z)-1; tufts_ = []
    for k in range(last):
        lo, hi = _ter_line(D, k), _ter_line(D, k+1); odd = k % 2
        a, b = (-1.5-.12 if odd else -1.5+.07), (1.5-.06 if odd else 1.5+.12)                             # i due capi si addentano
        S = [(a, b)]
        for r, p, q in D['big']:
            if r in (k, k-1): S = [t for s_, e_ in S for t in ((s_, min(e_, p)), (max(s_, q), e_)) if t[1]-t[0] > .05]
            if r == k: _ter_stone(mb, V, ((p, lo(p)), (q, lo(q)), (q-.05, _ter_line(D, k+2)(q)), (p+.06, _ter_line(D, k+2)(p))), d=.19)
        cuts = []
        for s_, e_ in S:
            n = max(1, round((e_-s_)/(D['wd']*(1.10 if k < 3 else .96)))); best = None
            for _ in range(24):                                                                            # il taglio che sta piu' lontano dai giunti del corso sotto
                W_ = [V.uniform(.55, 1.5) for _ in range(n)]; t = sum(W_); X = [s_]
                for w in W_: X.append(X[-1]+w*(e_-s_)/t)
                sc_ = min([abs(x-j) for x in X[1:-1] for j in J.get(k-1, ())] or [1]); sc_ = min(sc_, .16)+.10*min(q-p for p, q in zip(X, X[1:]))
                if best is None or sc_ > best[0]: best = (sc_, X)
            X = best[1]; cuts += X[1:-1]; sl = 0.
            for i, (p, q) in enumerate(zip(X, X[1:])):
                end = p == a or q == b; sr = 0. if i == n-1 else V.uniform(-.06, .06); w = q-p; r1, r2, r3 = V.random(), V.uniform(.40, .62), V.gauss(0, .014); d = .15+(.022 if q == b and not odd or p == a and odd else 0)+r3
                A, B, E, F = (p+sl, lo(p+sl)), (q+sr, lo(q+sr)), (q-sr, hi(q-sr)), (p-sl, hi(p-sl)); sl = sr
                if gone and gone((p+q)/2, (lo(p)+hi(q))/2): continue
                if r1 < .16 and w < .62 and not end:                                                       # due pietre piu' piccole una sull'altra
                    m1, m2 = [(lerp(u[0], v[0], r2), lerp(u[1], v[1], r2)) for u, v in ((A, F), (B, E))]; _ter_stone(mb, V, (A, B, m2, m1), d=d*.92); _ter_stone(mb, V, (m1, m2, E, F), d=d)
                else: _ter_stone(mb, V, (A, B, E, F), d=d, back=.30 if end else 0.)
        J[k] = cuts
    return J


@contextmanager
def _ter_clean():
    """chunk senza le macchie verdi delle mura vecchie: qui la pietra e' pulita e chiara."""
    global weather, STONES
    o = weather, STONES; weather = lambda p: (1.06, 1., .93); STONES = [S_PAINT[k] for k in (0, 2, 3, 6)]
    try: yield
    finally: weather, STONES = o


def _ter_tuft(mb, R, x, y, z, k=8, h=(.08, .18), lean=(.2, .9), az=None, sp=.045, cols=(3, 1, 3, 0), w=.017):
    for _ in range(L3(k, max(2, k//3), 1)): blade(mb, R, (x+R.gauss(0, sp), y+R.gauss(0, sp*.5), z), R.uniform(*h)*L3(1, 1.1, 1.3), w*L3(1, 2., 4.2), R.uniform(*lean), R.uniform(0, 6.28) if az is None else R.gauss(az, .55), R.choice(cols), .80)


def _ter_turf(mb, R, D, dip, y_, hang):
    """Prato del ciglio: una pelle sottile dietro le lastre, che qua e la' le scavalca; fili bassi e radi sul bordo, qualche ciuffo lungo che ricade."""
    sd = D['sd']; H = _TER_H; nu, nv = L3(26, 10, 5), L3(7, 3, 2)
    lip = lambda x: y_+.10-.20*max(0., n3((x*1.5, sd, 0), 1.2)+.02)-.04*n3((x*7, sd, 2), 1.)              # filo davanti: di regola a meta' lastra, a tratti sul bordo
    def f(u, v):
        x = lerp(-1.5, 1.5, u); g = dip(x); e = lip(x)-.20*g/.7; y = lerp(e, .64, v); q = min(1., v*3); fade = min(1., (1.5-abs(x))/.3)
        return Vector((x, y, H+lerp(-.035, .045, q)+.030*math.sin(math.pi*min(1, v*1.2))+.030*fade*n3((x*3, y*4, sd), 1.)-g*(1-v**1.5)))
    vs, us, cs = [], [], []; o = getattr(mb, 't', None); mb.t = None
    for i in range(nu+1):
        for j in range(nv+1):
            p = f(i/nu, j/nv); vs.append(p); q = .5+.5*n3((p.x*1.6, p.y*2.2, sd+4), 1.1); e = 1.-.22*(j == 0); us.append(uv(TURF, .28+.13*(p.x+1.5), .45+.26*p.y-.26*(H-p.z))); cs.append(tuple(e*c for c in (.88-.06*q, 1.-.02*q, 1.-.10*q)))
    mb.add(vs, [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)], us, cs); mb.t = o
    for i in range(L3(640, 104, 26)):                                                                     # fili a cespi: piu' fitti dietro, radi sul bordo
        if i % L3(5, 3, 1) == 0: cu, cv = R.random(), R.random()**.72; hh = R.uniform(.08, .15)+.05*(cv > .5)
        u, v = min(1, max(0, cu+R.gauss(0, .014))), min(1, max(.02, cv+R.gauss(0, .05))); p = f(u, v); front = v < .22
        blade(mb, R, p-Vector((0, 0, .012)), hh*R.uniform(.7, 1.15)*L3(1, 1.1, 1.25), L3(.016, .036, .085), R.uniform(.7, 1.5) if front else R.uniform(.25, 1.), R.gauss(-1.57, .7) if front else R.uniform(0, 6.28), R.choice((3, 1, 0, 1, 0)), .82)
    for x, s in hang:                                                                                     # ciuffi lunghi che ricadono oltre la lastra
        y0 = min(lip(x), y_-.02); z0 = H-dip(x)+.03
        for _ in range(L3(30, 9, 3)):
            a = R.gauss(-1.57, .42); L = R.uniform(.16, .34)*s; d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x+R.gauss(0, .10), y0+R.uniform(-.01, .10), z0-.02)); w = Vector((L3(.009, .020, .045), 0, 0)); r = BLADES[R.choice((3, 1, 0, 1))]; m = p+d*L*.55+Vector((0, 0, L*.28)); t = p+d*L*.95-Vector((0, 0, L*R.uniform(.25, .75)))
            if C.lod: mb.add([p-w, p+w, t+Vector((0, 0, L*.3))], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [.8, .8, 1.], mat=1)
            else: mb.add([p-w, p+w, m+w*.8, m-w*.8, t], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .9, .55), uv(r, .1, .55), uv(r, .5, 1)], [.78, .78, 1., 1., .95], mat=1)


def _ter_caps(mb, V, D, cut, dip):
    """Ciglio di lastre piatte, larghe e in vista: sporgono di un palmo, ognuna a una quota appena diversa."""
    for a, b in zip(cut, cut[1:]):
        x = (a+b)/2; h = V.uniform(.17, .23); top = _TER_H+V.uniform(-.02, .025)-dip(x); t1, t2 = V.uniform(-.016, .016), V.uniform(-.03, .03); edge = a == cut[0] or b == cut[-1]; t1 = 0 if edge else t1
        _ter_stone(mb, V, ((a+t2, top-h-.02), (b-t2, top-h-.02), (b, top+t1), (a, top-t1)), d=.215+V.uniform(-.02, .025), back=.36, y=_TER_H*_TER_BAT, tone=V.choice(('#FAE6BE', '#F6DDAE', '#F0D3A0')))


def _ter_ivy(mb, R, V, roots):
    """Un paio di tralci sottili che scendono dal ciglio, foglie piccole alternate."""
    for x, L, s_ in roots:
        a = V.gauss(0, .15); p = Vector((x, _TER_H*_TER_BAT-.17, _TER_H+.02)); d, i = 0, 0; P_ = [p+Vector((.02, .20, .02)), p+Vector((0, -.07, -.03))]
        while d < L: a = a*.75+V.gauss(0, .26); q = P_[-1]; z = q.z-.13*math.cos(a); P_.append(Vector((q.x+.13*math.sin(a), min(z, 2.3)*_TER_BAT-.185-V.uniform(0, .02), z))); d += .13
        for i, (p, q) in enumerate(zip(P_, P_[1:])):
            if C.lod < 2: twig(mb, p, q, .008, .007)
            for e in range(2 if C.lod == 0 else 1 if C.lod == 1 or i % 2 else 0): c = p.lerp(q, .25+.5*e); sg = 1 if (i+e) % 2 else -1; t = i/len(P_); ivy_leaf(mb, R, (c.x+sg*R.uniform(.03, .075), c.y-.012, c.z+R.gauss(.02, .02)), (sg*.25+R.gauss(0, .15), -1, .30), s_*R.uniform(.75, 1.2)*(1-.40*t)*L3(1, 1.2, 1.7), R.choice(('#8FAE50', '#A3BC60', '#7C9C46', '#B5B85E')), roll=sg*.5+R.gauss(0, .3), back=False)


def _ter_wall(kind):
    D = _TER_KIND[kind]; bul = kind == 'bulge'; H = _TER_H
    def go(R):
        """Muro di contenimento a secco alto 2,5 m, modulo da 3 m."""
        mb = MB(); V = random.Random(D['sd']); y_ = H*_TER_BAT; x0, x1 = -1.5, 1.5
        dip = (lambda x: .74*math.exp(-abs((x-.60)/.50)**5)) if bul else (lambda x: 0.)                    # breccia: il ciglio scende dove la collisione scende
        with put(mb, 0, 0, 0, 0, -math.degrees(_TER_BAT)):
            X = [-1.5, 0, .12, .30, .60, .90, 1.08, 1.2, 1.5] if bul else [-1.5, -.5, .5, 1.5]
            for a, b in zip(X, X[1:]): quad(mb, [(a, 0, -.55), (b, 0, -.55), (b, 0, H-.08-dip(b)), (a, 0, H-.08-dip(a))], PLASTER, _TER_DARK, [(.2, .2), (.3, .2), (.3, .4), (.2, .4)])
            for e, s_ in ((x0, -1), (x1, 1)): q = [(e, .30, -.55), (e, 0, -.55), (e, 0, H-.08), (e, .30, H-.08)]; quad(mb, q if s_ < 0 else q[::-1], PLASTER, _TER_DARK, [(.2, .2), (.3, .2), (.3, .4), (.2, .4)])
            J = _ter_rows(mb, D, V, (lambda x, z: z > H-.20-dip(x)) if bul else None)
        if bul:
            _ter_caps(mb, V, D, [-1.5, -.88, -.42, .06], dip); _ter_caps(mb, V, D, [1.14, 1.5], dip)
            with tint(mb, '#F1D4A0'), _ter_clean():                                                       # pietre smosse sull'orlo della breccia
                for x, y, z, s_ in ((.16, .10, 2.16, .36), (.42, .06, 1.80, .42), (.80, .10, 1.78, .46), (1.07, .10, 2.12, .38), (.62, .22, 1.82, .30), (.34, .34, 2.10, .30), (.95, .36, 2.06, .26), (.08, .24, 2.00, .46), (1.17, .24, 2.04, .46)): chunk(mb, V, (x, y, z), (s_*1.35, s_*1.1, s_*.72), False, C.lod == 0)
            b_ = lambda x, z: .30*math.exp(-((x+.35)/.62)**2-((z-H*.42)/(H*.30))**2)
            for i, v in enumerate(mb.v): mb.v[i] = Vector((v.x, v.y-b_(v.x, v.z), v.z))
            with tint(mb, '#F3D9A9'), _ter_clean():                                                       # le pietre cadute dalla breccia, le grandi sotto
                for i, (x, y, s_) in enumerate(((.18, -.34, .40), (.58, -.42, .50), (1.00, -.36, .42), (.40, -.66, .34), (.82, -.72, .36), (1.24, -.55, .24), (.02, -.60, .22), (.62, -.98, .20), (1.32, -.86, .16), (.22, -.92, .16))): C.lod == 2 and s_ < .23 or chunk(mb, V, (x, y, s_*.24), (s_*1.3, s_*1.05, s_*.78), True, C.lod == 0 and s_ > .3)
                for x, y, z, s_ in ((.44, -.40, .36, .30), (.80, -.44, .37, .26)): chunk(mb, V, (x, y, z), (s_*1.3, s_, s_*.75), True, False)
        else:
            _ter_caps(mb, V, D, {'straight': [-1.5, -.94, -.22, .36, .92, 1.5], 'b': [-1.5, -.72, -.18, .58, 1.5], 'c': [-1.5, -1.02, -.50, .24, .72, 1.5]}[kind], dip)
        _ter_turf(mb, R, D, dip, y_, D['hang'])
        for x, k in D['tuft']:                                                                            # ciuffetti nelle fughe, radice dentro il giunto
            x = min(J.get(k, [x]) or [x], key=lambda j: abs(j-x)); z = _ter_line(D, k)(x); y = z*_TER_BAT-(.30*math.exp(-((x+.35)/.62)**2-((z-H*.42)/(H*.30))**2) if bul else 0)
            if z < H-.3-dip(x): _ter_tuft(mb, R, x, y-.09, z-.01, 12, (.11, .22), (.6, 1.4), -1.57, .045, (3, 1, 0, 1))
        for i in range(5):                                                                                # piede: due o tre gruppi d'erba dorata e qualche sasso, il resto resta libero
            x = lerp(-1.35, 1.35, (i+V.random())/5); y = -.20-V.uniform(0, .16)-(.34 if bul and x < .1 else 0); s_ = V.uniform(.12, .24)
            if bul and x > .0: continue
            _ter_tuft(mb, R, x, y, -.03, 15, (.12, .34), (.2, .7), None, .075, (3, 1, 3, 3, 0), .018)
            if i % 2 == 0:
                with tint(mb, '#F1D4A0'), _ter_clean(): chunk(mb, V, (x+.22, y+.02, s_*.18), (s_*1.5, s_*1.1, s_*.75), True, False)
        if kind == 'straight': _ter_ivy(mb, R, V, ((-.98, 1.35, .125), (-.72, .80, .11)))
        B = [((x0, -.06, -.55), (0, .55, H)), ((0, -.06, -.55), (1.2, .55, H*.70)), ((1.2, -.06, -.55), (x1, .55, H)), ((.1, -.75, -.3), (1.1, -.06, .35))] if bul else [((x0, -.06, -.55), (x1, .55, H))]
        return mb, B
    return go


LATE.update({f"wall_retain_250_{k}": _ter_wall(k) for k in _TER_KIND}); BARE.update(f"wall_retain_250_{k}" for k in _TER_KIND)
