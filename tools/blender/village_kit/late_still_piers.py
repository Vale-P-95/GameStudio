# ---------- Stillmere, pontili e passerella (tavola in primo piano): tavole larghe color miele con le teste sfalsate, fughe larghe,
# travi e pali sottili sotto, pochi pali alti. Quota 0 come in marsh.py; il pelo dell'acqua sta a _SP_WL (pontili) o _SP_WLC (passerella).
_SP_HONEY = ('#D49854', '#C88B4C', '#D8A05C', '#C0824A', '#CE924E', '#D29A5C')
_SP_NEW, _SP_BEAM, _SP_POST, _SP_ROPE = '#E6B974', '#94663E', '#C08A54', '#D2AA6A'
_SP_WL, _SP_WLC = -.47, .13


def _sp_board(mb, x0, x1, lo, hi, z, th, col, sd, split=(0, 0), dz=(0., 0.), tone=1.):
    """Tavola lungo X. lo e hi: bordi lungo Y ai due capi; split: profondita' della spaccatura alle due teste; dz: quota dei due capi."""
    rr = random.Random(sd); r = W_PAINT[rr.randrange(len(W_PAINT))]; L = x1-x0; c = rr.uniform(.34, .66); b = .014; w = (hi[0]-lo[0]+hi[1]-lo[1])/2
    slant = (rr.uniform(-.018, .018), rr.uniform(-.018, .018)); wave = rr.uniform(0, 50); fl = rr.random() < .5
    T_ = L3((0, .13, .32, .5, .68, .87, 1), (0, .5, 1), (0, 1)); V_ = L3((0, b/w, c-.13, c-.030, c, c+.030, c+.13, 1-b/w, 1), (0, 1), (0, 1)); m = len(V_); vs, cs, us = [], [], []
    for i, t in enumerate(T_):
        for j, v in enumerate(V_):
            y = lerp(lerp(lo[0], lo[1], t), lerp(hi[0], hi[1], t), v); e = 1 if v in (0, 1) else 0; x = lerp(x0, x1, t)
            if C.lod == 0:
                y += .013*n3((x*1.7, wave+v*3, 0), 1.)*(1 if v < .5 else -1)
                if t in (0, 1):
                    q = int(t); s_ = 1-2*q; x += slant[q]*(2*v-1)+rr.uniform(-.007, .007)+s_*(split[q] if j == 4 else 0)+s_*.010*e
            g = 1.03-.07*abs(2*t-1)**4+(.05*n3((x*2.2, wave, v*2), 1.) if C.lod < 2 else 0)
            vs.append(Vector((x, y, z+lerp(dz[0], dz[1], t)-(b if e and C.lod == 0 else 0)+(.004*n3((x*2, wave, v*4), 1.) if C.lod == 0 else 0)))); cs.append(tone*g*((.60 if C.lod == 0 else .90) if e else 1.)); us.append(uv(r, 1-t if fl else t, .05+.9*v))
    n = len(T_); F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1)]; dn = Vector((0, 0, th))
    with tint(mb, col):
        mb.add(vs, F, us, cs, smooth=False)
        for j, k in ((0, 1), (m-1, 0)):                                                            # coste in ombra: fanno da linea d'inchiostro nelle fughe
            P_ = [vs[i*m+j] for i in range(n)]; G = [(i, i+n, i+n+1, i+1) for i in range(n-1)]; mb.add(P_+[p-dn for p in P_], G if k else [g[::-1] for g in G], [uv(r, i/(n-1), q) for q in (.1, .4) for i in range(n)], [.50]*n+[.34]*n, smooth=False)
        for q, a in ((0, 0), (1, (n-1)*m)):                                                        # teste segate
            P_ = vs[a:a+m]; G = [(j, j+1, j+1+m, j+m) for j in range(m-1)]; mb.add(P_+[p-dn for p in P_], G if q else [g[::-1] for g in G], [uv(ENDS[0], .2+.6*V_[j], y_) for y_ in (.7, .3) for j in range(m)], [(.80, .90, 1.)]*m+[(.52, .58, .62)]*m, smooth=False)
        if C.lod < 2: mb.add([vs[0]-dn, vs[m-1]-dn, vs[-1]-dn, vs[-m]-dn], [(0, 1, 2, 3)], [uv(r, *p) for p in ((0, .1), (0, .9), (1, .9), (1, .1))], [.42]*4, smooth=False)
        if C.lod == 0:                                                                             # venature aperte: tratti scuri e sottili
            for _ in range(rr.choice((1, 2, 2, 3))):
                t0 = rr.choice((rr.uniform(.02, .10), rr.uniform(.15, .6), rr.uniform(.62, .74))); t1 = t0+rr.uniform(.10, .24); v = rr.uniform(.15, .85); k = rr.uniform(-.05, .05); h = z+lerp(dz[0], dz[1], t0)+.0055
                p = lambda t, v, o=0: Vector((lerp(x0, x1, t), lerp(lerp(lo[0], lo[1], t), lerp(hi[0], hi[1], t), v)+o, h+(t-t0)*(dz[1]-dz[0])))
                mb.add([p(t0, v), p(lerp(t0, t1, .4), v+k, -.0045), p(t1, v+k*.6), p(lerp(t0, t1, .4), v+k, .0045)], [(0, 1, 2, 3)], [uv(r, .3, .5)]*4, [.30]*4, smooth=False)


def _sp_nails(mb, R, pts):
    if C.lod: return
    with tint(mb, '#4E3A2E'): [lathe(mb, [(.012, -.004, .7), (.010, .006, 1.1), (0, .008, 1.2)], PLASTER, p, n=5) for p in pts]


def _sp_deck(mb, seed, W, L, F, n, posts, new=(), split=(), th=.088):
    """Tavolato: larghezze da 25 a 40 cm, fughe larghe, teste sfalsate fra +9 e -17 cm. posts: (x, y) dei pali, dove le teste si fermano prima."""
    rr = random.Random(seed); w_ = [rr.choice((.78, .88, 1., 1., 1.1, 1.24))+rr.uniform(-.04, .04) for _ in range(n)]; s_ = 2*L/sum(w_); y = -L; gap = lambda: rr.uniform(.013, .031); sk = 0.
    nails = []; a_ = 0
    for i, w in enumerate(w_):
        w *= s_; sk1 = rr.uniform(-.045, .045) if i < n-1 else 0.; g0, g1 = gap(), gap(); g0, g1 = (g0 if i else .008), (g1 if i < n-1 else .008); ex = [rr.choice((rr.uniform(-.09, .02), rr.uniform(.02, .17))), rr.choice((rr.uniform(-.02, .09), rr.uniform(-.17, -.02)))]
        if i in (0, n-1): ex = [ex[0]*.5, ex[1]*.5]
        for px, py in posts:
            if y-.12 < py < y+w+.12: q = int(px > 0); ex[q] = max(ex[q], .055) if q == 0 else min(ex[q], -.055)
        z = (F+rr.uniform(-.011, .004) if i else F-.004); dz = (rr.uniform(-.010, .007), rr.uniform(-.010, .007)); lo, hi = (y+sk+g0, y-sk+g0), (y+w+sk1-g1, y+w-sk1-g1); sp = dict(split).get(i, (0, 0)); sd = rr.randrange(1 << 20)
        c = _SP_NEW if i in new else _SP_HONEY[rr.randrange(6)]; t = rr.uniform(.84, 1.02) if i not in new else .94; x0, x1 = -W+ex[0], W+ex[1]
        _sp_board(mb, x0, x1, lo, hi, z, th, c, sd, sp, dz, t); y += w; sk = sk1
        nails += [(sg*(W-.24)+rr.uniform(-.03, .03), y-w*q, z+.002) for sg in (-1, 1) for q in ((.28, .72) if w > .29 else (.5,))]
    _sp_nails(mb, None, nails)


def _sp_pile(mb, seed, x, y, z1, r, wl=_SP_WL, z0=-2., lean=.05, col=_SP_POST):
    """Palo sottile appena sbozzato: testa smussata e chiara, legno caldo in alto, muschio in ombra a pelo d'acqua."""
    rr = random.Random(seed); n = L3(9, 6, 4); lx, ly = rr.uniform(-lean, lean), rr.uniform(-lean, lean); rw = W_PAINT[rr.randrange(len(W_PAINT))]; sec = [rr.uniform(.90, 1.08) for _ in range(9)]; sd = rr.uniform(0, 50)
    zs = L3([z0, wl-.45, wl-.05, wl+.16, wl+.42, (wl+.42+z1)/2, z1-.030, z1], [z0, wl, wl+.40, z1-.02, z1], [z0, wl, z1]); vs, cs, us = [], [], []
    for z in zs:
        t = (z-z0)/(z1-z0); k = r*lerp(1.12, .95, t)*(.80 if z == z1 and C.lod < 2 else 1); ox, oy = x+lx*(1-t)+.10*r*n3((z*1.3, sd, 0), 1.), y+ly*(1-t)+.10*r*n3((z*1.3, sd, 5), 1.)
        m_ = max(0, 1-abs(z-wl-.12)/.30); d = .52 if z < wl-.1 else lerp(.60, 1., min(1, max(0, (z-wl)/.85)))
        for i in range(n+1):
            a = 2*math.pi*i/n; q = k*sec[i % n]*(1+.07*n3((z*2, i % n, sd), 1.3)); vs.append((ox+math.cos(a)*q, oy+math.sin(a)*q, z)); e = d*(1.05 if z == z1 else 1); cs.append((e*lerp(1, .62, m_), e*lerp(1, .84, m_), e*lerp(1, .50, m_))); us.append(uv(rw, t, .06+.88*tri_wave(i/n*2)))
    m = n+1; Q = len(zs)
    with tint(mb, col):
        mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(Q-1) for i in range(n)], us, cs)
        top = [Vector(v) for v in vs[-m:-1]]; mid = sum(top, Vector())/n+Vector((0, 0, .004))
        mb.add(top+[mid], [(i, (i+1) % n, n) for i in range(n)] if C.lod < 2 else [tuple(range(n))], [uv(ENDS[0], .5+.44*math.cos(2*math.pi*i/n), .5+.44*math.sin(2*math.pi*i/n)) for i in range(n)]+[uv(ENDS[0], .5, .5)], [(.86, 1., 1.05)]*n+[(1.15, 1.32, 1.4)], smooth=False)
    k = (wl+.17-z0)/(z1-z0); return x+lx*(1-k), y+ly*(1-k), r*1.0


def _sp_ring(mb, x, y, z, r, tilt=0., az=0., th=.018, col=_SP_ROPE):
    """Giro di corda sottile attorno a un palo, inclinato di tilt."""
    n = L3(14, 7, 5); a_ = [6.2832*i/n for i in range(n+1)]; cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+math.cos(a-az)*r*tilt)) for a in a_], th*L3(1, 1.25, 1), col)


def _sp_turns(mb, x, y, z, r, tail=0.):
    """Due giri di corda sottile e il capo che pende; da lontano una fascia sola."""
    if C.lod == 2: return
    k = r*1.10+.008
    for i in range(L3(2, 1, 0)): _sp_ring(mb, x, y, z+.040*i, k, .10, i*1.3)
    if C.lod == 0 and tail: cord(mb, [Vector((x+math.cos(tail)*(k+.01*q), y+math.sin(tail)*(k+.01*q), z-.055*q)) for q in (0, 1, 2, 3)], .017, _SP_ROPE)


def _sp_lash(mb, x, y, z, r, sg):
    """Legatura a croce fra palo e traversa."""
    if C.lod: return
    for t in (.75, -.75): _sp_ring(mb, x-sg*.01, y, z, r*1.12+.012, t, 1.5708, .017, '#B8925C')


def _sp_weed(mb, seed, pts, wl=_SP_WL):
    """Filamenti d'alga e muschio sotto il bordo, attaccati ai pali appena sopra il pelo dell'acqua."""
    rr = random.Random(seed)
    with tint(mb, '#7F7B45', False):
        for x, y, r in pts:
            for _ in range(L3(4, 2, 1)):
                a = rr.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0))*L3(.022, .032, .05); p = Vector((x, y, wl+rr.uniform(.10, .24)))+d*(r*1.02); h = rr.uniform(.14, .26); b = BLADES[0]
                mb.add([p-s_, p+s_, p+d*.012-Vector((0, 0, h))], [(0, 2, 1), (0, 1, 2)], [uv(b, 0, 0), uv(b, 1, 0), uv(b, .5, 1)], [.55, .55, .8], mat=1)


def _sp_coil(mb, x, y, z, r=.20, turns=3):
    """Cima adugliata sul piano: giri larghi, il capo che scappa di lato."""
    if C.lod == 2:
        with tint(mb, _SP_ROPE): lathe(mb, [(r, 0, .7), (r*.8, .07, 1.), (r*.3, .03, .5)], PLASTER, (x, y, z), n=6)
        return
    n = L3(16, 9, 0); k = turns*n; P_ = [Vector((x+math.cos(6.2832*i/n)*r*(1-.10*(i//n))*(1+.05*math.sin(i*1.9)), y+math.sin(6.2832*i/n)*r*(1-.10*(i//n)), z+.020+.030*(i/n))) for i in range(0, k+1)]
    cord(mb, [Vector((x+r+.17, y-.26, z+.018)), Vector((x+r+.13, y-.13, z+.018)), Vector((x+r+.03, y-.04, z+.019))]+P_, .021, _SP_ROPE)


def _sp_frame(mb, R, W, L, F, ys, posts):
    """Tre travi sottili per il lungo e una traversa ai pali."""
    with tint(mb, _SP_BEAM):
        for x in (-.92, .04, .90): log(mb, R, (x, -L, F-.145), (x+.02, L, F-.145), .068, .066, wob=.08, seg=L3(4, 2, 1), ends=(1, 1) if C.lod == 0 else (0, 0))
        for y in ys: log(mb, R, (-W-.26, y, F-.285), (W+.24, y+.02, F-.285), .082, .076, wob=.12, seg=L3(4, 2, 1), ends=(1, 1) if C.lod < 2 else (0, 0))


def _sp_pier(kind):
    def go(R):
        """Pontile largo 2,6 m, piano a 0,6 m, modulo da 4 m lungo Y. 'a' un palo alto; 'b' una bitta e una cima; 'end' due pali d'ormeggio in punta e la lanterna."""
        mb = MB(); F, W, L = .6, 1.3, 2.; X = W+.10; k = 'a b end'.split().index(kind); ys = (-1.1, 1.1); tall = {'a': (1, 1.1, .74)}.get(kind)
        low = {'a': (.055, -.13, .085, 0), 'b': (.075, -.13, .05, .095), 'end': (-.13, .06, .09, .05)}[kind]; P_ = []
        for i, (sg, y) in enumerate((s_, y) for s_ in (-1, 1) for y in ys):
            up = bool(tall) and tall[:2] == (sg, y); r = .098 if up else (.082, .088, .078, .086)[i]; h = tall[2] if up else low[i]; under = h < 0; P_.append((sg*((W-.16) if under else X+.02*up), y, h, r, up, under, sg))
        _sp_deck(mb, 71+k*13, W, L, F, L3(13, 13, 9), [p[:2] for p in P_ if not p[5]], new={'a': (8,), 'b': (3,), 'end': (6,)}[kind] if C.lod < 2 else (), split={'a': ((2, (.13, 0)), (6, (0, .17)), (11, (.09, 0))), 'b': ((1, (0, .15)), (5, (.24, 0)), (9, (0, .11))), 'end': ((3, (.16, 0)), (9, (0, .20)))}[kind])
        _sp_frame(mb, R, W, L, F, ys, P_); boxes = [((-W, -L, F-.35), (W, L, F))]; WD = []
        for i, (x, y, h, r, up, under, sg) in enumerate(P_):
            WD.append(_sp_pile(mb, 300+k*20+i, x, y, F+h if not under else F-.10, r)); boxes.append(((x-.12, y-.12, -2.), (x+.12, y+.12, F+h if up else F-.02)))
            if up: _sp_turns(mb, x, y, F+h-.21, r, 2.6)
            if i in (0, 3, k): _sp_lash(mb, x, y, F-.285, r, sg) if not under else None
        _sp_weed(mb, 40+k, WD[::L3(1, 1, 3)])
        if kind == 'b':                                                                            # bitta bassa con la cima d'ormeggio, che scende adugliata sul piano
            bx, by = W-.21, .10; _sp_pile(mb, 77, bx, by, F+.34, .082, z0=F-.20, wl=-3., lean=0.); boxes.append(((bx-.10, by-.10, F), (bx+.10, by+.10, F+.34))); _sp_turns(mb, bx, by, F+.15, .082)
            if C.lod < 2: cord(mb, sag((bx-.09, by-.02, F+.15), (bx-.27, by-.33, F+.022), .03), .018, _SP_ROPE)
            _sp_coil(mb, bx-.40, by-.52, F+.002)
        if kind == 'end':
            for i, (sx, h, r) in enumerate(((-1, .92, .105), (1, 2.12, .100))):
                x, y = sx*1.12, -L-.115; _sp_pile(mb, 380+i, x, y, F+h, r); boxes.append(((x-.12, y-.12, -2.), (x+.12, y+.12, F+h))); _sp_turns(mb, x, y, F+(.62 if i else .70), r, 4.2 if i else 5.2); _sp_lash(mb, x, y, F-.16, r, sx)
            with tint(mb, _SP_BEAM): log(mb, R, (.94, -L-.115, F+1.86), (1.62, -L-.17, F+1.96), .044, .036, wob=.10, seg=2); log(mb, R, (1.14, -L-.115, F+1.50), (1.40, -L-.15, F+1.90), .028, .026, wob=.08, seg=1)
            if C.lod < 2: _sp_ring(mb, 1.12, -L-.115, F+1.86, .125, .4, 0., .019)
            lantern(mb, R, 1.54, -L-.163, F+1.75)
            with tint(mb, _SP_BEAM): ladder(mb, R, (0, -L-.42, -1.2), (0, -L-.12, F+.45), .5)
            goods(mb, R, F+.004, (('trap', -.86, .9), ('barrel', .95, .35))); _sp_coil(mb, -.80, -1.25, F+.002)
        return mb, boxes
    return go


def _sp_catwalk(R):
    """Passerella leggera di 6 m: piano a 1,2 m che cede al centro di 25 cm, assi storte che serpeggiano appena, pali esili, corda molle da un lato."""
    mb = MB(); F, W, L = 1.2, .65, 3.; zf = lambda y: F-.25*(1-(y/L)**2); cx = lambda y: .055*math.sin(y/L*math.pi)*(1-abs(y/L)**6); rr = random.Random(517); n = L3(23, 23, 12); w_ = [rr.uniform(.76, 1.26) for _ in range(n)]; s_ = 2*L/sum(w_); y = -L
    RY = (-2.80, -.95, .90, 2.78); XR = lambda y: cx(y)+W+.045
    for i, w in enumerate(w_):
        w *= s_; m = y+w/2; e = [rr.uniform(-.05, .08), rr.uniform(-.09, .05)]; rz = rr.gauss(0, 1.9) if 0 < i < n-1 else 0; ry = rr.gauss(0, 1.0); sk = rr.uniform(-.016, .016); c = _SP_NEW if i == 14 and C.lod < 2 else _SP_HONEY[rr.randrange(6)]; sd = rr.randrange(1 << 20); t = rr.uniform(.86, 1.04); g = rr.uniform(.010, .021); sp = {4: (.12, 0), 10: (0, .14), 18: (.10, 0)}.get(i, (0, 0)); u_ = rr.uniform(-.010, .004)
        if any(abs(p-m) < w/2+.10 for p in RY): e[1] = min(e[1], -.035)
        with put(mb, cx(m), m, zf(m)+u_, rz, math.degrees(math.atan(.5*m/L**2)), ry): _sp_board(mb, -W+.045+e[0], W-.045+e[1], (-w/2+g+sk, -w/2+g-sk), (w/2-g+sk*.5, w/2-g-sk*.5), 0, .052, c, sd, sp, (0, 0), t); _sp_nails(mb, R, [(sg*(W-.20), 0, .002) for sg in (-1, 1)])
        y += w
    ks = [lerp(-L, L, i/L3(8, 4, 2)) for i in range(L3(9, 5, 3))]
    with tint(mb, _SP_BEAM):
        for o in (-.36, .36):                                                                      # due correnti che seguono la pancia
            for q, (a, b) in enumerate(zip(ks, ks[1:])): log(mb, R, (cx(a)+o, a, zf(a)-.105), (cx(b)+o, b, zf(b)-.105), .052, .052, wob=.05, seg=1, ends=(q == 0, q == len(ks)-2))
        for q, p in enumerate(RY): lx = -W+.03; log(mb, R, (cx(p)+lx-.12, p, zf(p)-.205), (XR(p)+.13, p, zf(p)-.205), .048, .045, wob=.10, seg=2, ends=(1, 1) if C.lod < 2 else (0, 0))
    wd = []
    for q, p in enumerate(RY):
        h = (.92, .84, .90, .86)[q]; x = XR(p); wd.append(_sp_pile(mb, 610+q, x, p, zf(p)+h, .050, _SP_WLC, lean=.06)); _sp_turns(mb, x, p, zf(p)+h-.13, .050, 1.2+q if q % 2 else 0)
        x = cx(p)-W+.02; wd.append(_sp_pile(mb, 630+q, x, p, zf(p)-.10, .054, _SP_WLC, lean=.10))
        if q % 2 == 0: _sp_lash(mb, XR(p), p, zf(p)-.205, .050, 1)
    _sp_weed(mb, 9, wd[::L3(1, 2, 4)], _SP_WLC); top = lambda q: Vector((XR(RY[q])-.045, RY[q], zf(RY[q])+(.92, .84, .90, .86)[q]-.115))
    for q, s_ in enumerate((.20, .13, .24)): cord(mb, sag(top(q), top(q+1), s_), .019*L3(1, 1.2, 1.5), _SP_ROPE)
    return mb, [((-W, y0, .6), (W, y1, F), zf(y0), zf(y1)) for y0, y1 in ((-L, -1.5), (-1.5, 0), (0, 1.5), (1.5, L))]


LATE.update(marsh_pier_4=_sp_pier('a'), marsh_pier_4_b=_sp_pier('b'), marsh_pier_end=_sp_pier('end'), marsh_catwalk_6=_sp_catwalk)
BARE.update(('marsh_pier_4', 'marsh_pier_4_b', 'marsh_pier_end', 'marsh_catwalk_6'))                 # stanno sull'acqua: niente erba automatica ai piedi
