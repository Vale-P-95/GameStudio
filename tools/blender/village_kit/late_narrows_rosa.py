# ---------- Narrows, le due case rosa del gradone (tavola 09-narrows-porto): travi di legno di mare spesse e curve con le punte che svettano,
# falde insellate a lastre lunghe d'ardesia azzurra, intonaco salmone chiaro, zoccolo di pietre tonde, tettoia e loggia illuminata.
# Ogni parte ha un seme suo: nei tre livelli lastre, pietre e travi stanno negli stessi punti, solo con meno facce.
_ROS_PINK = '#F5A590'
_ROS_BEAM, _ROS_POST, _ROS_OLD = '#C9A878', '#A98660', '#8A6C4E'
_ROS_TEAL, _ROS_TEAL2 = '#46A69E', '#35867F'
_ROS_SLATE = ('#6E7C90', '#5E6C82', '#7E8CA0', '#566276', '#6A7690', '#767C90')
_ROS_ST = ('#C6BBB2', '#B3A8A4', '#D2C6B6', '#A89C9C', '#BFAE9E')


def _ros_R(k): return random.Random("rosa "+k)


@contextmanager
def _ros_sat(mb, col, base=.80):
    """Tinta piena (non smorzata) per intonaco e ardesia."""
    o = getattr(mb, 't', None); mb.t = hx(col, base, .95)
    try: yield
    finally: mb.t = o


def _ros_curve(P_, W_, k):
    """Curva liscia per i punti P_ con i raggi W_: k tratti in tutto."""
    P_ = [Vector(p) for p in P_]; n = len(P_)-1; Q = [P_[0]*2-P_[1]]+P_+[P_[-1]*2-P_[-2]]; out = []
    for i in range(k+1):
        s_ = min(n-1e-6, n*i/k); j = int(s_); t = s_-j; a, b, c, d = Q[j:j+4]
        out.append(((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)*.5, lerp(W_[j], W_[j+1], t)))
    return out


def _ros_beam(mb, key, P_, W_, col=_ROS_BEAM, side=(1, 0, 0), flat=1., k=(14, 7, 4), n=(10, 6, 4), blunt=1.12):
    """Trave di legno portato dal mare: sezione quadra dagli spigoli consumati, vene profonde, nodi, teste tonde un po' piu' grosse. `side` = verso della larghezza, `flat` = larghezza / altezza."""
    W = _ros_R("trave "+key); W_ = [W_]*len(P_) if isinstance(W_, (int, float)) else W_; k, n = L3(*k), L3(*n); C_ = _ros_curve(P_, W_, k); r = W.choice(W_PAINT); er = W.choice(ENDS); sd, u0 = W.uniform(0, 90), W.uniform(0, 1); s0 = Vector(side).normalized(); b = (C_[-1][0]-C_[0][0]).cross(s0); s0 = -s0 if (b.z < 0 if abs(b.z) > .3*b.length else b.y > 0) else s0; vs, us, cs, D = [], [], [], 0.; q = W.uniform(.92, 1.06)
    for i, (p, w) in enumerate(C_):
        d = (C_[min(i+1, k)][0]-C_[max(i-1, 0)][0]).normalized(); D += (p-C_[i-1][0]).length if i else 0; b = d.cross(s0).normalized(); a = b.cross(d)
        w *= 1+.10*n3((D*1.4, sd, 0), 1.)+(blunt-1 if i in (0, k) else 0)
        for j in range(n+1):
            t = 6.28319*(j % n+.5)/n; c, s_ = math.cos(t), math.sin(t); g = (abs(c)**3.4+abs(s_)**3.4)**(-1/3.4); vein = n3((c*2.2+sd, s_*2.2, D*.55), 1.6)
            vs.append(p+(a*c*flat+b*s_)*w*g*(1+(.13 if C.lod == 0 else .07)*vein)); us.append(uv(r, tri_wave(u0+D/2.2), .06+.88*j/n)); h = (.96+.18*s_)*(1+.30*vein)*q; cs.append((h*1.02, h, h*.96))
    m = n+1; F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(k) for j in range(n)]
    o = (vs[1]-vs[0]).cross(vs[m]-vs[0]).dot(vs[0]-C_[0][0]) < 0; F = [f[::-1] for f in F] if o else F
    with tint(mb, col):
        mb.add(vs, F, us, cs)
        for i, sg in ((0, -1), (k, 1)):                                                           # teste bombate con gli anelli
            p = C_[i][0]; d = (C_[i][0]-C_[i-sg][0]).normalized(); w = C_[i][1]; R_ = [vs[i*m+j] for j in range(n)]; c = p+d*w*.42; f = [(j, (j+1) % n, n) for j in range(n)]; f = f if (R_[1]-R_[0]).cross(c-R_[0]).dot(d) > 0 else [x[::-1] for x in f]
            mb.add(R_+[c], f, [uv(er, .5+.46*math.cos(6.283*j/n), .5+.46*math.sin(6.283*j/n)) for j in range(n)]+[uv(er, .5, .5)], [.92]*n+[1.12], smooth=False)


def _ros_roof_f(x0, x1, y, zE, zR, l0, l1, fl=.36, sd=0.):
    """Falda col colmo insellato: l0 e l1 alzano le due punte del colmo, la gronda e' concava e appena ondulata."""
    lift = lambda u: (l0*(1-2*u)**2 if u < .5 else l1*(2*u-1)**2)
    return lambda u, v: Vector((lerp(x0, x1, u), y*(1-v), lerp(zE, zR, max(0, v)**(1+fl))+lift(u)*(.34+.66*v)+.045*math.sin(u*8.5+sd)*(1-v)))


def _ros_slates(mb, key, f, su=.28, sv=.68, T=.15):
    """Lastre d'ardesia lunghe e strette, una per una: spesse, col bordo rotto, sovrapposte. Sotto, il tavolato."""
    W = _ros_R("lastre "+key); up = lambda u, v: up_n(f, u, v)[1]; flip = (f(.51, .3)-f(.5, .3)).cross(f(.5, .31)-f(.5, .3)).z < 0; nu, nv = L3(16, 9, 5), L3(7, 4, 3)
    low = lambda u, v: f(u, v)-Vector((0, 0, T))
    with tint(mb, _ROS_OLD):
        sheet(mb, low, nu, nv, W_PAINT[1], .74, lambda u, v: (tri_wave(v*1.4), tri_wave(u*5)), flip=not flip); sheet(mb, lambda u, v: f(u, 0)-Vector((0, 0, T*(1-v))), nu, 1, W_PAINT[1], .75, lambda u, v: (tri_wave(u*3), .4+.2*v), flip=flip)
        for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-Vector((0, 0, T*(1-v))), nv, 1, W_PAINT[1], .75, lambda u, v: (u, .4+.2*v), flip=flip == (q == 1))
    with _ros_sat(mb, '#3C4658'): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .02)), nu, nv, S_PAINT[2], .7, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=flip)
    Lv = sum((f(.5, (i+1)/8)-f(.5, i/8)).length for i in range(8)); rows = max(3, round(Lv/sv)); Lu = wide(f, .3); kU = L3(1, 1, 1.5)
    for r_ in range(rows):
        x = -W.uniform(0, su*.6)
        while x < Lu-.04:
            w = su*W.uniform(.72, 1.35)*kU; a, b = max(0, x+.006), min(Lu, x+w-.006); x += w
            if b-a < .07: continue
            va = max(-.018, (r_+W.uniform(-.17, .10))/rows); vb = min(1., (r_+1.22)/rows); th = W.uniform(.050, .085); tl = W.uniform(-.055, .055)/rows; ch = W.random(); c = hx(W.choice(_ROS_SLATE), .80, .95); q = W.uniform(.80, 1.14); tr = W.choice(W_PAINT); u0 = W.uniform(0, .55); v0 = W.uniform(0, .45); ro = W.uniform(-.018, .018); lift = W.uniform(.0, .03)
            m = L3(3, 1, 1); G = []; ra = [0., ch*.030-.012, -.014 if ch < .5 else .018, 0.]                # bordo in basso spezzato
            for i in range(m+1):
                s_ = i/m; row_ = []
                for j in range(L3(3, 2, 2)):
                    t = j/L3(2, 1, 1); u = lerp(a, b, s_)/Lu; v = lerp(va+tl*(s_-.5)+(ra[i] if C.lod == 0 else 0), vb, t); e = f(u, max(-.02, v)); nn = up(min(.98, max(.02, u)), min(.97, max(.03, v)))
                    row_.append(e+nn*(lerp(th+lift, .016, t)+.035*(1-t)+ro*(s_-.5)*2*(1-t)+(.012*math.sin(math.pi*s_) if m > 1 else 0)))
                G.append(row_)
            J = len(G[0]); V_ = [p for g in G for p in g]; F = [(i*J+j, (i+1)*J+j, (i+1)*J+j+1, i*J+j+1) for i in range(m) for j in range(J-1)]; us = [uv(tr, u0+.4*j/(J-1), v0+.5*i/m) for i in range(m+1) for j in range(J)]; cs = [q*lerp(1.16, .80, j/(J-1))*(1.06 if i in (0, m) and J > 2 else 1) for i in range(m+1) for j in range(J)]
            nn = up(min(.98, max(.02, (a+b)/2/Lu)), max(.03, va)); o = mb.__dict__.get('t'); mb.t = c
            mb.add(V_, F if not flip else [g[::-1] for g in F], us, cs, smooth=False)
            if C.lod < 2:
                B_ = [G[i][0] for i in range(m+1)]; E_ = B_+[p-nn*(th+.02) for p in B_]; F = [(i+m+1, i+m+2, i+1, i) for i in range(m)]; mb.add(E_, F if not flip else [g[::-1] for g in F], [uv(tr, u0, v0+.5*(i % (m+1))/m) for i in range(2*m+2)], [.92*q]*(m+1)+[.44*q]*(m+1), smooth=False)
            if C.lod == 0:                                                                       # fianchi
                for i, fw in ((0, 0), (m, 1)): p0, p1 = G[i][0], G[i][-1]; V_ = [p0, p1, p1-nn*.015, p0-nn*(th+.02)]; g = (0, 1, 2, 3) if fw == 0 else (3, 2, 1, 0); mb.add(V_, [g if not flip else g[::-1]], [uv(tr, u0, v0)]*4, [.62*q]*4, smooth=False)
            mb.t = o
    for _ in range(L3(16, 3, 0)):                                                                # cuscinetti di muschio nei giunti bassi
        u, v = W.uniform(.03, .97), W.random()**2*.6; p, nn = up_n(f, u, max(.02, v)); s_ = W.uniform(.05, .11)
        with tint(mb, W.choice(('#7E9A4A', '#90A552', '#6B8A40'))): chunk(mb, W, p+nn*.07, (s_*1.5, s_, s_*.6), fine=False)


def _ros_roof(mb, key, x0, x1, yh, zE, zR, l0, l1, tips, gables, hw, zt, xw):
    """Tetto intero (colmo lungo X): falde, colmo e tavole di bordo che escono in punte ricurve, timpani chiusi fino alle lastre.
    tips = ((fuori, su) a x0, (fuori, su) a x1); gables = x dei due muri di timpano; hw = mezza larghezza dei muri; zt = testa dei muri; xw = muri lunghi."""
    T = .15; fs = [_ros_roof_f(x0, x1, sg*yh, zE, zR, l0, l1, sd=sg+1) for sg in (-1, 1)]; f = fs[1]; R = _ros_R(key)
    for sg, g in zip((-1, 1), fs): _ros_slates(mb, f"{key} {sg}", g)
    P_ = [f(u, 1)+Vector((0, R.uniform(-.03, .03), .07)) for u in (0, .16, .33, .5, .67, .84, 1)]; a, b = P_[0], P_[-1]; (o0, h0), (o1, h1) = tips       # colmo
    P_ = [a+Vector((-o0, .05, h0)), a+Vector((-o0*.55, .02, h0*.40))]+P_+[b+Vector((o1*.55, -.02, h1*.40)), b+Vector((o1, -.05, h1))]
    _ros_beam(mb, key+" colmo", P_, [.125, .165, .185, .16, .15, .155, .15, .16, .185, .165, .125], k=(34, 18, 9), n=(12, 7, 5), side=(0, 1, 0), flat=1.05, blunt=1.18)
    for sg, g in zip((-1, 1), fs):
        for q, dx in ((0, -.05), (1, .05)):                                                       # tavole di bordo: larghe, seguono la falda e in gronda si arricciano in su
            e = g(q, 0); P_ = [g(q, v)+Vector((dx, 0, -.02)) for v in (.97, .75, .5, .25, .06)]+[e+Vector((dx*1.6, sg*.14, -.03)), e+Vector((dx*2.4, sg*.28, .06)), e+Vector((dx*3, sg*.34, .22))]
            _ros_beam(mb, f"{key} bordo {sg} {q}", P_, [.12, .125, .13, .14, .155, .165, .155, .115], k=(20, 10, 6), n=(10, 6, 4), side=(1, 0, 0), flat=.72, blunt=1.12)
        m = L3(max(6, round((x1-x0)/.62)), max(5, round((x1-x0)/1.24)), 0)                         # teste dei travicelli sotto la gronda
        for i in range(m): u = (i+.5)/m; _ros_beam(mb, f"{key} trav {sg} {i}", [g(u, .30)+Vector((0, 0, -.20)), g(u, .015)+Vector((0, 0, -.21))], .055, _ROS_POST, k=(1, 1, 1), n=(6, 4, 4))
    for q, (xg, s_) in enumerate(zip(gables, (-1, 1))):                                           # timpani: l'intonaco sale fino al tavolato
        ug = (xg-x0)/(x1-x0); un = lambda y: f(ug, 1-abs(y)/yh).z-T+.03; n = L3(12, 8, 6); ys = [-hw+2*hw*i/n for i in range(n+1)]
        V_ = [Vector((xg, y, z)) for y in ys for z in (zt-.10, un(y))]; F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]; F = F if s_ > 0 else [g[::-1] for g in F]
        with _ros_sat(mb, _ROS_PINK, .70): mb.add(V_, F, [uv(PLASTER, tri_wave((p.y+4)/3), tri_wave(p.z/2.4)) for p in V_], [1.0]*len(V_), smooth=False)
        X_ = xg+s_*.06; key_ = f"{key} capr {q}"; K = dict(side=(1, 0, 0), flat=.8)
        _ros_beam(mb, key_+" catena", [(X_, -hw-.16, zt+.02), (X_, -hw*.3, zt+.07), (X_, hw*.4, zt+.04), (X_, hw+.16, zt+.0)], [.135, .125, .12, .135], _ROS_POST, k=(8, 4, 2), n=(8, 5, 4), **K)
        for sg in (-1, 1): _ros_beam(mb, f"{key_} puntone {sg}", [(X_, sg*(hw+.10), un(hw+.10)-.11), (X_, sg*hw*.66, un(hw*.66)-.10), (X_, sg*hw*.33, un(hw*.33)-.11), (X_, sg*.02, un(0)-.16)], .115, _ROS_POST, k=(7, 4, 3), n=(8, 5, 4), **K)
        zt2 = un(0)-.2; _ros_beam(mb, key_+" monaco", [(X_, .03, zt), (X_, -.04, (zt+zt2)/2), (X_, .0, zt2)], .10, _ROS_POST, k=(5, 3, 2), n=(8, 5, 4), **K)
        for sg in (-1, 1): _ros_beam(mb, f"{key_} saetta {sg}", [(X_, sg*.05, zt+.12), (X_, sg*hw*.28, zt+.42), (X_, sg*hw*.42, un(hw*.42)-.14)], [.08, .075, .085], _ROS_POST, k=(5, 3, 1), n=(7, 5, 4), **K)
        xo = x0+.10 if s_ < 0 else x1-.10                                                         # arcarecci che portano lo sporto
        for i, y in enumerate((-hw, 0, hw)): z = un(y)-.10-(.10 if not y else .04); _ros_beam(mb, f"{key_} arc {i}", [(xg-s_*.05, y, z), ((xg+xo)/2, y, z+.02), (xo, y, f((xo-x0)/(x1-x0), 1-abs(y)/yh).z-T-.09)], .10, _ROS_POST, side=(0, 1, 0), k=(3, 2, 1), n=(8, 5, 4))
    for sg in (-1, 1):                                                                            # chiusura tra la testa dei muri lunghi e il tavolato
        n = L3(12, 7, 4); g = fs[0 if sg < 0 else 1]; V_ = []
        for i in range(n+1): x = lerp(xw[0], xw[1], i/n); V_ += [Vector((x, sg*hw, zt-.10)), Vector((x, sg*hw, g((x-x0)/(x1-x0), 1-hw/yh).z-T+.03))]
        F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]; F = F if sg < 0 else [q[::-1] for q in F]
        with _ros_sat(mb, _ROS_PINK, .70): mb.add(V_, F, [uv(PLASTER, tri_wave((p.x+4)/3), tri_wave(p.z/2.4)) for p in V_], [.86]*len(V_), smooth=False)
    return fs


def _ros_cobbles(mb, key, X, Y, z, z0=-.5):
    """Zoccolo di pietre tonde, a corsi irregolari, su malta scura; sopra, il bordo di lastre chiare."""
    W = _ros_R("sassi "+key); n = L3(10, 7, 5)
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with _ros_sat(mb, '#8A7468'): quad(mb, [(-.02, 0, z0), (L+.02, 0, z0), (L+.02, 0, z), (-.02, 0, z)], PLASTER, .62)
            zz = z0
            while zz < z-.03:
                h = W.uniform(.20, .30) if zz > -.1 else W.uniform(.3, .42); h = z-zz if z-zz-h < .13 else h; xx = -.07
                while xx < L+.02:
                    w = min(h*W.uniform(1.0, 2.0), L+.09-xx); w = L+.09-xx if L+.09-xx-w < .16 else w; cx, cz, a, b, d = xx+w/2, zz+h/2, w/2+.012, h/2+.014, W.uniform(.10, .17)*(1 if zz > -.1 else .7); xx += w; ph = W.uniform(0, 6.28); jt = [W.uniform(.88, 1.04) for _ in range(10)]; c = W.choice(_ROS_ST); cq = W.uniform(.84, 1.10); r = W.choice(S_PAINT); tl = W.uniform(-.07, .07)
                    if C.lod and zz+h < -.05: continue
                    V_, us, cs = [], [], []
                    for rr, dd, cc in L3(((1., 0, .50), (.93, .55, .84), (.58, .95, 1.06)), ((1., 0, .52), (.74, .85, .98)), ((1.14, .5, .85),)):
                        for i in range(n):
                            t = 6.283*(i+.5)/n; ct, st = math.cos(t), math.sin(t); g = (abs(ct)**3+abs(st)**3)**(-1/3)*jt[i]; px, pz = a*rr*ct*g, b*rr*st*g; V_.append(Vector((cx+px, -d*dd, min(z+.03, cz+pz+px*tl)))); us.append(uv(r, .5+.45*rr*ct, .5+.45*rr*st)); cs.append(cq*(cc+.10*st))
                    k = len(V_)//n; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k-1) for i in range(n)]+[tuple((k-1)*n+i for i in range(n))]
                    with tint(mb, c): mb.add(V_, F, us, cs, smooth=C.lod < 2)
                zz += h
            m = max(3, round(L/.55)); xs = [-.10+(L+.20)*i/m+(W.uniform(-.09, .09) if 0 < i < m else 0) for i in range(m+1)]
            for a, b in zip(xs, xs[1:]):                                                          # lastre di coronamento
                with tint(mb, W.choice(_ROS_ST)): plank(mb, W, ((a+b)/2, .02, z+.005), (b-a-.012, .30+W.uniform(-.02, .03), .075), bev=.02)
    with tint(mb, _ROS_ST[1]): quad(mb, [(-X, -Y, z), (X, -Y, z), (X, Y, z), (-X, Y, z)], S_PAINT[2], .7)


def _ros_walls(mb, R, key, X, Y, z, H, doors, wins, posts=()):
    """Muri d'intonaco salmone con pochi legni storti: cantonali, soglia, banchina, qualche montante. posts: (lato, x)."""
    top = z+H
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with _ros_sat(mb, _ROS_PINK, .70): plaster_wall(mb, R, w, H, z, foot=.94)
            for a, b in ((0, next((d[1]-.60 for d in doors if d[0] == q), w)), (next((d[1]+.60 for d in doors if d[0] == q), 9e9), w)):
                if b-a > .25: _ros_beam(mb, f"{key} soglia {q} {a > 0}", [(a-.02, -.03, z+.09), ((a+b)/2, -.05, z+.105), (b+.02, -.03, z+.09)], .10, _ROS_POST, side=(0, 1, 0), flat=.9, k=(6, 2, 1), n=(8, 5, 4))
            if q % 2 == (0 if X > 2.5 else 1): _ros_beam(mb, f"{key} banchina {q}", [(-.18, -.05, top-.02), (w*.3, -.07, top+.02), (w*.7, -.05, top-.01), (w+.18, -.05, top+.01)], .125, _ROS_POST, side=(0, 1, 0), flat=.85, k=(10, 4, 2), n=(8, 5, 4))
            for i, (q_, px) in enumerate(posts):
                if q_ == q: s_ = R.uniform(-.05, .05); _ros_beam(mb, f"{key} montante {q} {i}", [(px, -.03, z+.1), (px+s_, -.05, z+H*.5), (px-s_*.6, -.03, top-.05)], [.10, .085, .10], _ROS_POST, side=(1, 0, 0), k=(7, 3, 1), n=(8, 5, 4))
            for d in doors:
                if d[0] == q:
                    with put(mb, d[1], -.05, z): door(mb, R, .98, 1.95, arch=False, col=_ROS_TEAL, stones=False, step=False)
            for v in wins:
                if v[0] == q: _ros_window(mb, R, f"{key} {q} {v[1]}", v[1], z+(v[4] if len(v) > 4 else .92), v[2], v[3], v[5] if len(v) > 5 else True)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):                           # cantonali grossi e storti
        W = _ros_R(f"{key} canto {i}"); j = lambda: W.uniform(-.035, .035); _ros_beam(mb, f"{key} canto {i}", [(sx*(X+.03), sy*(Y+.03), z-.02), (sx*(X+.05)+j(), sy*(Y+.05)+j(), z+H*.35), (sx*(X+.04)+j(), sy*(Y+.04)+j(), z+H*.7), (sx*(X+.05), sy*(Y+.05), top+.10)], [.17, .14, .135, .16], _ROS_POST, side=(1, 0, 0), k=(10, 4, 2), n=(10, 6, 4))


def _ros_window(mb, R, key, x, z, w, h, box=True):
    """Finestra accesa dal telaio verde mare, scuri aperti un po' sghembi, architrave di legno curvo e cassetta di fiori."""
    with put(mb, x, -.07, z):
        win(mb, R, w, h, frame=_ROS_TEAL2, lit=True, shutters=_ROS_TEAL)
        _ros_beam(mb, "architrave "+key, [(-w/2-.42, -.07, h+.08), (0, -.10, h+.15), (w/2+.42, -.07, h+.07)], .075, _ROS_BEAM, side=(0, 1, 0), k=(7, 3, 1), n=(8, 5, 4))
        if box: _ros_flowerbox(mb, key, 0, -.21, -.21, w+.34)


def _ros_flowerbox(mb, key, x, y, z, w):
    """Cassetta di assi su due mensole, colma di foglie e fiori che ricadono."""
    W = _ros_R("fiori "+key)
    with put(mb, x, y, z):
        with tint(mb, _ROS_POST): plank(mb, W, (0, -.12, .0), (w, .035, .18)); plank(mb, W, (0, .02, -.07), (w, .26, .035)); [plank(mb, W, (sg*w/2, .0, .0), (.035, .24, .18), long=1) for sg in (-1, 1)]
        if not C.lod: [_ros_beam(mb, f"mensola {key} {sg}", [(sg*w*.32, -.06, -.10), (sg*w*.32, .13, -.30)], .028, _ROS_POST, k=(1, 1, 1), n=(5, 4, 4)) for sg in (-1, 1)]
        [leaves(mb, W, (x_, -.02, .10), (r_, .15, .15), int(k_*w), ('#6F9440', '#8DAE50', '#4F7A36'), .115) for x_, r_, k_ in L3(((-w*.34, w*.19, 44), (0, w*.20, 48), (w*.33, w*.19, 44)), ((0, w*.50, 80),), ((0, w*.50, 80),))]
        for i in range(L3(int(30*w), int(13*w), 4)):
            a = W.uniform(-.52, .52)*w; dz = W.uniform(-.10, .24); p = Vector((a, -.05-W.uniform(.06, .13)-(.05 if dz < .05 else 0), dz)); k = W.uniform(.020, .036)*L3(1, 1.3, 2)
            with tint(mb, W.choice(('#E86A6A', '#F2E4DC', '#E99A3C', '#D9587A', '#F2C2CC'))): mb.add([p+Vector((-k, 0, 0)), p+Vector((0, .3*k, -k)), p+Vector((k, 0, 0)), p+Vector((0, .3*k, k)), p+Vector((0, -k, 0))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [1., .9, 1., 1.1, 1.2], smooth=False)


def _ros_vase(mb, key, x, y, z, s=1., col='#C8744E', plant=True):
    """Vaso di coccio panciuto, tenuto da un seme suo."""
    W = _ros_R("vaso "+key)
    with put(mb, x, y, z, W.uniform(0, 360), 0, 0, s):
        with tint(mb, col): lathe(mb, [(.0, 0, .6), (.10, 0, .7), (.17, .12, .95), (.18, .22, 1.05), (.12, .34, 1), (.15, .39, 1.1), (.11, .39, .7), (.09, .33, .45), (0, .33, .4)], PLASTER, n=L3(14, 8, 5))
        if plant: leaves(mb, W, (0, 0, .50), (.20, .20, .17), 46, ('#6F9440', '#8DAE50', '#4F7A36'), .13)


def _ros_reeds(mb, key, x, y, z=0, h=1.1, k=34):
    """Ciuffo di erba delle dune con le spighe chiare."""
    W = _ros_R("canne "+key); k = L3(k, k//2, k//5)
    for i in range(k):
        a, r = W.uniform(0, 6.28), W.uniform(0, .13); d = Vector((math.cos(a), math.sin(a), 0)); hh = h*W.uniform(.55, 1.); b = Vector((x, y, z))+d*r; m = b+d*hh*.14+Vector((0, 0, hh*.62)); e = b+d*hh*W.uniform(.30, .52)+Vector((0, 0, hh*W.uniform(.80, 1.))); s_ = Vector((-d.y, d.x, 0))*L3(.013, .02, .045)
        with tint(mb, W.choice(('#C9B26C', '#A9A858', '#D8C488', '#8E9A4C'))): mb.add([b-s_, b+s_, m+s_*.9, m-s_*.9, e], [(0, 1, 2, 3), (3, 2, 4), (3, 2, 1, 0), (4, 2, 3)], [uv(PLASTER, .5, .5)]*5, [.62, .62, .95, .95, 1.15], smooth=False)


def _ros_house_head(R):
    """Casa rosa di testa: timpano sul fronte, zoccolo alto di pietre tonde, finestra grande con anta bassa verde mare, porta sul fianco destro."""
    mb = MB(); X, Y, z, H = 2.05, 2.1, .95, 2.15; top = z+H; rise = 1.5; _ros_cobbles(mb, 'testa', X+.12, Y+.12, z)
    _ros_walls(mb, R, 'testa', X, Y, z, H, ((1, 1.15),), ((0, 1.42, 1.05, 1.02, .78, False), (1, 3.05, .66, .75), (3, 2.1, .85, .80)), posts=((0, 2.72), (2, 2.0)))
    with put(mb, 1.42-X, -Y-.02, z):                                                              # anta bassa: due sportelli di tavole sotto la finestra, coi fiori sulla mensola
        with tint(mb, _ROS_TEAL2):
            for i in range(6): plank(mb, R, (-.50+.20*i, -.07, .46), (.19, .05, .48), long=2, bev=.01)
        with tint(mb, _ROS_POST): [plank(mb, R, (sg*.64, -.07, .46), (.09, .09, .56), long=2) for sg in (-1, 1)]; plank(mb, R, (0, -.11, .30), (1.22, .04, .07)); plank(mb, R, (0, -.11, .62), (1.22, .04, .07))
    with put(mb, 3.28-X, -Y-.05, z+.86):                                                          # mensola coi vasi accanto alla finestra
        with tint(mb, _ROS_BEAM): plank(mb, R, (0, -.17, 0), (.86, .34, .06)); [plank(mb, R, (sg*.30, -.13, -.14), (.05, .22, .24), long=2) for sg in (-1, 1)]
        _ros_vase(mb, 'a', -.24, -.18, .03, .80); _ros_vase(mb, 'b', .08, -.16, .03, .60, '#5E9A94', False); _ros_vase(mb, 'c', .31, -.19, .03, .62, '#D9A26E')
    with put(mb, 0, 0, 0, 90): _ros_roof(mb, 'testa', -Y-.95, Y+.66, X+.93, top-.06, top+rise+.36, .62, .30, ((.42, .52), (.34, .34)), (-Y, Y), X, top, (-Y, Y))
    brick_stack(mb, R, .95, .75, top+.35, top+rise+.95)
    lantern(mb, R, -X-.72, -Y-.90, top-.42); _ros_beam(mb, 'testa mensola lume', [(.70, -Y-.02, top-.30), (.70, -Y-.26, top-.22), (.70, -Y-.46, top-.24)], .035, _ROS_POST, k=(3, 2, 1), n=(6, 4, 4)); lantern(mb, R, .70, -Y-.38, top-.42)
    slab(mb, R, X+.14, X+1.45, -Y+.25, Y-.35, z); rail(mb, R, (X+1.38, -Y+.30, z), (X+1.38, Y-.40, z), .9, 3); [log(mb, R, (X+1.30, y, -.4), (X+1.30, y, z-.1), .10, wob=.14) for y in (-Y+.45, Y-.55)]
    stair(mb, R, (X+.80, -Y-1.35, 0), (X+.80, -Y+.25, z), 1.0, rails=(1,))
    with put(mb, -1.62, -Y-.56, 0): barrel(mb, R, .30, .66)                                       # botti e ceste ai piedi dello zoccolo
    with put(mb, -1.02, -Y-.50, 0): barrel(mb, R, .25, .54)
    goods(mb, R, 0, (('crate', -.36, -Y-.52), ('basket', .22, -Y-.62), ('basket', -1.32, -Y-.98))); merge(mb, basket(R, .24, .20), -.34, -Y-.50, .39)
    _ros_vase(mb, 'd', .78, -Y-.50, 0, 1.25); _ros_reeds(mb, 'a', -X-.45, -Y-.35, 0, 1.25); _ros_reeds(mb, 'b', -X-.55, -Y+.35, 0, .95, 24)
    goods(mb, R, z+.01, (('pot', X+1.1, Y-.7), ('rope', X+.5, Y-.8))); hung_net(mb, R, -X+.1, X-.6, Y+.16, top-.3, 1.2, .5)
    cushions_(mb, R, [(R.uniform(-2.2, 2.2), R.choice((-Y-.30, Y+.3)), 0, R.uniform(.14, .26)) for _ in range(7)]); tufts_at(mb, R, -X, X, -Y-.75, -Y-.3, 0, L3(14, 6, 3))
    return mb, [((-X-.15, -Y-.15, -.5), (X+.15, Y+.15, top+.8)), ((X+.1, -Y+.25, z-.3), (X+1.45, Y-.35, z)), ((X+.30, -Y-1.35, -.3), (X+1.30, -Y+.25, z), 0., z)]


def _ros_house_long(R):
    """Casa rosa lunga: gronda profonda sul fronte retta da una tettoia di legno, banco coi fiori accanto alla porta, loggia illuminata a destra sotto la punta che svetta."""
    mb = MB(); X, Y, z, H = 3.1, 1.75, .45, 2.2; top = z+H; rise = 1.45; _ros_cobbles(mb, 'lunga', X+.12, Y+.12, z)
    _ros_walls(mb, R, 'lunga', X, Y, z, H, ((0, 1.35),), ((0, 2.95, .70, .78, .92, False), (0, 5.0, .85, .84), (1, 1.75, 1.0, .95, .85, False), (2, 1.6, .8, .75, .92, False), (2, 4.4, .8, .75, .92, False), (3, 1.75, .7, .75)), posts=((0, 3.95), (2, 3.0)))
    fs = _ros_roof(mb, 'lunga', -X-.82, X+1.92, Y+.97, top-.10, top+rise+.30, .42, .95, ((.34, .40), (.62, .72)), (-X, X), Y, top, (-X, X))
    brick_stack(mb, R, -1.7, .45, top+.6, top+rise+.75, .22)
    x0, x1 = -X-.82, X+1.92; un = lambda x, y: fs[0]((x-x0)/(x1-x0), 1-abs(y)/(Y+.97)).z-.15
    # tettoia: pali storti fuori dal passo della porta, corrente sotto la gronda, banco di assi coi vasi
    yp = -Y-.80; xs = (-2.92, -.52, 1.02)
    for i, x in enumerate(xs): _ros_beam(mb, f"tett palo {i}", [(x, yp, -.4), (x+.05, yp+.02, .8), (x-.04, yp, 1.7), (x, yp, un(x, yp)-.05)], [.12, .10, .095, .11], _ROS_POST, k=(8, 4, 2), n=(8, 5, 4))
    _ros_beam(mb, "tett corrente", [(x, yp, un(x, yp)-.13+d) for x, d in ((-3.35, .02), (-2.2, 0), (-.8, .03), (.3, 0), (1.45, .02))], .10, _ROS_BEAM, side=(0, 1, 0), k=(12, 6, 3), n=(8, 5, 4))
    for i, x in enumerate(xs): _ros_beam(mb, f"tett tirante {i}", [(x, yp, un(x, yp)-.24), (x, -Y-.02, top-.12)], .06, _ROS_POST, side=(1, 0, 0), k=(2, 1, 1), n=(6, 4, 4))
    with tint(mb, _ROS_BEAM): [plank(mb, R, (.25, -Y-.80+.17*j, 1.02), (1.74, .16, .055)) for j in range(3)]
    for sg, x in ((0, -.44), (1, .94)): _ros_beam(mb, f"banco {sg}", [(x, -Y-.10, .55), (x, -Y-.72, .97)], .045, _ROS_POST, k=(1, 1, 1), n=(6, 4, 4))
    _ros_beam(mb, "banco orlo", [(-.60, -Y-.90, 1.0), (.25, -Y-.92, 1.03), (1.12, -Y-.90, 1.0)], .06, _ROS_BEAM, side=(0, 1, 0), k=(7, 3, 1), n=(7, 5, 4))
    _ros_beam(mb, "banco parete", [(-.58, -Y-.10, .96), (1.06, -Y-.10, .96)], .05, _ROS_POST, side=(0, 1, 0), k=(2, 1, 1), n=(6, 4, 4))
    _ros_flowerbox(mb, 'banco', .02, -Y-.68, 1.16, .84); _ros_vase(mb, 'e', .62, -Y-.60, 1.05, .85, '#5E9A94', False); _ros_vase(mb, 'f', .86, -Y-.68, 1.05, .62)
    with put(mb, .02, -Y-.45, 0): barrel(mb, R, .27, .70)
    with put(mb, .60, -Y-.48, 0): barrel(mb, R, .23, .56)
    # loggia
    slab(mb, R, X+.12, X+1.55, -Y-.05, Y+.05, z); xl = X+1.43
    for i, y in enumerate((-Y+.02, Y-.02)):
        sg = -1 if i == 0 else 1; _ros_beam(mb, f"loggia palo {i}", [(xl, y, -.5), (xl+.05, y, .8), (xl-.03, y+sg*.03, 1.8), (xl+.02, y, un(xl, y)-.04)], [.17, .145, .14, .165], _ROS_POST, k=(11, 5, 2), n=(10, 6, 4))
        _ros_beam(mb, f"loggia saetta {i}", [(xl, y, top-.62), (xl-.22, y, top-.22), (xl-.62, y, top+.05)], .075, _ROS_POST, side=(0, 1, 0), k=(5, 3, 1), n=(7, 5, 4))
        _ros_beam(mb, f"loggia saetta b{i}", [(xl, y-sg*.02, top-.60), (xl, y-sg*.30, top-.18), (xl, y-sg*.66, top+.02)], .075, _ROS_POST, side=(1, 0, 0), k=(5, 3, 1), n=(7, 5, 4))
        _ros_beam(mb, f"loggia banchina {i}", [(X, y, top+.02), (xl-.6, y, top+.05), (xl+.30, y, top+.03)], .115, _ROS_POST, side=(0, 1, 0), k=(5, 3, 1), n=(8, 5, 4))
    _ros_beam(mb, "loggia catena", [(xl, -Y-.34, top+.10), (xl, -.4, top+.17), (xl, .6, top+.13), (xl, Y+.34, top+.09)], [.14, .125, .12, .14], _ROS_BEAM, k=(9, 5, 2), n=(9, 6, 4))
    for sg in (-1, 1): _ros_beam(mb, f"loggia puntone {sg}", [(xl, sg*(Y+.12), un(xl, Y+.12)-.10), (xl, sg*Y*.66, un(xl, Y*.66)-.09), (xl, sg*Y*.33, un(xl, Y*.33)-.10), (xl, sg*.02, un(xl, 0)-.15)], .11, _ROS_BEAM, k=(7, 4, 3), n=(8, 5, 4)); _ros_beam(mb, f"loggia saetta c{sg}", [(xl, sg*.06, top+.24), (xl, sg*Y*.24, top+.56), (xl, sg*Y*.40, un(xl, Y*.40)-.14)], .075, _ROS_POST, k=(4, 3, 1), n=(7, 5, 4))
    _ros_beam(mb, "loggia monaco", [(xl, 0, top+.10), (xl+.02, .03, top+.8), (xl, 0, un(xl, 0)-.18)], .105, _ROS_POST, k=(5, 3, 2), n=(8, 5, 4))
    rail(mb, R, (X+1.42, -Y+.05, z), (X+1.42, Y-.05, z), .92, 3)
    with put(mb, X+1.46, 0, 0, 90): hung_net(mb, R, -1.35, -.25, .06, z+.92, .75, 1.4)            # la rete ad asciugare sul parapetto
    lantern(mb, R, X+1.0, -Y+.30, top-.34); lantern(mb, R, xl-.12, .62, top-.28); lantern(mb, R, -.95, -Y-.62, top-.52)
    with put(mb, X+.55, Y-.42, z+.01): barrel(mb, R, .28, .70)
    goods(mb, R, z+.01, (('trap', X+1.0, .55), ('basket', X+.42, -.15), ('basket', X+.95, -.45))); merge(mb, basket(R, .22, .2), X+.44, -.14, z+.24)
    with put(mb, -1.75, 0, 0): steps_stone(mb, R, -Y-.14, 1.6, 3, .15, .30)
    goods(mb, R, 0, (('basket', 1.55, -Y-.50), ('crate', 2.30, -Y-.50))); _ros_vase(mb, 'g', 2.92, -Y-.48, 0, 1.25)
    bushes(mb, R, ((-3.25, -Y-.30, 0, .55),), bloom='#E8D9E0'); _ros_reeds(mb, 'c', 1.95, -Y-.62, 0, .85, 24)
    cushions_(mb, R, [(R.uniform(-3, 3), R.choice((-Y-.30, Y+.3)), 0, R.uniform(.14, .26)) for _ in range(8)])
    return mb, [((-X-.15, -Y-.15, -.5), (X+.15, Y+.15, top+.7)), ((X+.1, -Y-.05, z-.3), (X+1.55, Y+.05, z)), ((-2.55, -Y-1.05, -.4), (-.95, -Y-.12, 0), 0., z)]


LATE["coast_house_pink"] = weathered(_ros_house_head, walls=.4)
LATE["coast_house_pink_long"] = weathered(_ros_house_long, walls=.4)
