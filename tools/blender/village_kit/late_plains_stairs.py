# ---------- Pianure: la grande scala in primo piano del borgo (tavola hollow-plains-insieme-borgo-sotto-rovina).
# Gradoni bassi di lastre chiare e consumate, ognuno girato di poco e sfalsato ai capi; terra ed erba dorata nelle fughe, massi piatti a
# cordolo irregolare, in fondo lastre sparse nel sentiero. Origine al centro del bordo superiore (z = 0), scende verso -Y e piega verso -X.
_BS_L, _BS_H, _BS_TH = 14., 4.6, .361                    # sviluppo in pianta, dislivello, angolo di cui gira l'asse (scarto finale 2,5 m verso -X)
_BS_SLAB = ('#EFDDB6', '#E4CFA4', '#F2DDB2', '#DCC498', '#EACF9C')
_BS_ROCK = ('#E9D3A6', '#DCC69C', '#F0DEB8', '#CDB891')
_BS_UP = 60.                                             # si costruisce in alto e si riporta giu': weather() mette muschio e colature sotto i 21 m
_bs_hw = lambda s: lerp(2.2, 2.8, min(1., max(0., s/_BS_L)))
_bs_z = lambda s: -_BS_H*min(1., max(0., s/_BS_L))       # quota media della salita: passa per il piede di ogni alzata


def _bs_at(s, w=0.):
    """Punto in pianta: s metri lungo l'asse, w di lato (positivo verso +X guardando la scala dal basso)."""
    r = _BS_L/_BS_TH; a = s/r
    if s < 0: return Vector((w, -s, 0))
    x, y = -r*(1-math.cos(a)), -r*math.sin(a)
    if s > _BS_L: e = s-_BS_L; a = _BS_TH; x, y = -r*(1-math.cos(a))-e*math.sin(a), -r*math.sin(a)-e*math.cos(a)
    return Vector((x+w*math.cos(a), y-w*math.sin(a), 0))


def _bs_plan():
    """Ossatura uguale nei tre livelli: quota e filo davanti di ogni gradone, tagli tra le lastre. L'alzata e' in proporzione alla pedata."""
    V = random.Random(417); h = [V.uniform(.86, 1.12) for _ in range(19)]; k = _BS_H/sum(h); h = [q*k for q in h]; S, Z = [0.], [0.]; st = []
    for q in h: Z.append(Z[-1]-q); S.append(-Z[-1]/_BS_H*_BS_L)
    lines = [(lambda w: -.02)]; last = 0
    for i in range(19):
        a = V.uniform(.018, .075)*(-1 if i % 2 else 1)*V.choice((1, 1, -.4)); b = V.uniform(-.010, .012); sd = V.uniform(0, 90)
        lines.append(lambda w, a=a, b=b, sd=sd, s=S[i+1]: s+a*w+b*w*w+.045*n3((w*.7, sd, 0), 1.))
    for i in range(19):
        W = _bs_hw(S[i+1]); m = V.choice([q for q in (2, 3, 3, 4) if q != last]); last = m; x0, x1 = -W-V.choice((-.30, -.12, .05, .22, .40))-V.uniform(-.06, .06), W+V.choice((-.30, -.12, .05, .22, .40))+V.uniform(-.06, .06)
        q = [V.uniform(.6, 1.7) for _ in range(m)]; t = sum(q); cut = [x0]
        for e in q: cut.append(cut[-1]+e/t*(x1-x0))
        st.append(dict(z=Z[i], drop=h[i], back=lines[i], front=lines[i+1], cut=[(c, V.uniform(-.13, .13) if 0 < j < m else V.uniform(-.10, .10)) for j, c in enumerate(cut)],
                       tilt=V.gauss(0, .006), col=V.choice(_BS_SLAB), snap=V.randrange(m) if V.random() < .42 else -1, sk=V.uniform(-.25, .25)))
    return S, Z, st


def _bs_stone(mb, R, O, z, h, bev=.045, dish=.02, tl=(0, 0), chip=.10, face=1., free=False, bulge=0.):
    """Lastra a pianta libera. O = angoli (s, w) in senso antiorario visti dall'alto, i primi due sul filo davanti; z = piano, h = spessore.
    Il piano e' calmo e chiaro, il dettaglio sta sul bordo: angoli rotti, scheggiature, spigolo smussato."""
    n = len(O); P_ = []
    if C.lod == 2: P_ = [(p, 0) for p in O]
    else:
        for i in range(n):
            a, b, c = O[i-1], O[i], O[(i+1) % n]; la, lc = math.dist(a, b), math.dist(b, c); k = R.uniform(.35, 1.)*chip*(1.9 if R.random() < .18 else 1); p, q = min(.4, k*R.uniform(.6, 1.3)/max(.01, la)), min(.4, k*R.uniform(.6, 1.3)/max(.01, lc)); fr = free or i == 0
            P_ += [((lerp(b[0], a[0], p), lerp(b[1], a[1], p)), 0), ((lerp(b[0], c[0], q), lerp(b[1], c[1], q)), 0)]
            m = max(1, round(lc*(1-q)/L3(.30, 1., 9))) if fr else 1
            bite = R.randrange(1, m) if fr and m > 2 and R.random() < .6 else -1
            for j in range(1, m): t = lerp(q, .9, j/m); nx, ny = (c[1]-b[1])/lc, -(c[0]-b[0])/lc; e = R.gauss(0, .013)-(R.uniform(.035, .075) if j == bite else 0); P_.append(((lerp(b[0], c[0], t)-nx*-e, lerp(b[1], c[1], t)-ny*-e), j == bite))
    P2 = [p for p, _ in P_]; m = len(P2); cs_, cw = sum(p[0] for p in P2)/m, sum(p[1] for p in P2)/m; D_ = random.Random(round(O[0][0]*977)*7919+round(O[0][1]*977)); r = D_.choice(STONES[:4]+STONES[5:]); e = D_.uniform(.84, .93); wr = D_.gauss(.01, .02); u0, v0 = D_.uniform(.05, .28), D_.uniform(.05, .28)   # tono dal posto: uguale nei tre livelli
    ext = max(.9, max(math.dist(p, (cs_, cw)) for p in P2)*2); sd = R.uniform(0, 90)
    Nm = []
    for i in range(m): a, b = P2[i-1], P2[(i+1) % m]; l = max(1e-6, math.dist(a, b)); Nm.append(((b[1]-a[1])/l*-1, (b[0]-a[0])/l))
    def ring(k, zz, sh, side=False, jz=0.):
        vs, us, cs = [], [], []
        for i, (p, bit) in enumerate(P_):
            d = max(.05, math.dist(p, (cs_, cw))); q = 1-min(.5, k*(1.8 if bit and k else 1)/d); s, w = cs_+(p[0]-cs_)*q, cw+(p[1]-cw)*q; g = _bs_at(s, w); zv = z+zz+(s-cs_)*tl[0]+(w-cw)*tl[1]+(jz*n3((s*3, w*3, sd), 1.) if jz else 0)-(.022 if bit and k else 0)
            vs.append(Vector((g.x, g.y, zv+_BS_UP))); big = .055*n3((g.x, g.y, zv*2), .55, 3)
            t = .62*max(0, -zz)/ext if side else 0.; us.append(uv(r, *(min(.99, max(.01, q)) for q in (u0+.62*(.5+(w-cw)/ext)-t*Nm[i][1], v0+.62*(.5+(s-cs_)/ext)-t*Nm[i][0])))); cs.append(tuple(min(1.25, e*sh*c*(1+big*t)) for c, t in zip((1+wr, 1, 1-wr), (1.1, 1, .8))))   # sui fianchi la texture si ripiega verso l'interno: niente strisce
        return vs, us, cs
    add = lambda vs, F, us, cs, **k: mb.add(vs, [f[::-1] for f in F], us, cs, **k)   # la pianta (s, w) e' specchiata: le facce vanno girate, o nel gioco si vede il contorno al posto del piano
    def band(A, B, sm=False): vs, us, cs = [a+b for a, b in zip(A, B)]; add(vs, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m) if free or C.lod < 2 or i != 2], us, cs, smooth=sm)
    lo = ring(-.012-bulge*1.5, -h, .42*face, True); hi = ring(0, -bev, .80*face, True, .02 if C.lod == 0 else 0)
    if C.lod == 0: mid = ring(-.014-bulge, -h*.45, .74*face, True); band(lo, mid); band(mid, hi)
    else: band(lo, hi)
    if C.lod == 2: vs, us, cs = ring(0, -bev*.2, 1.04); band(hi, (vs, us, cs)); add(vs, [tuple(range(m))], us, cs, smooth=False); return
    ed = ring(bev*.95, 0, 1.06); band(hi, ed)
    if C.lod == 1: add(ed[0], [tuple(range(m))], ed[1], [tuple(q*.94 for q in c) for c in ed[2]], smooth=False); return
    A = ring(bev*.95, 0, 1.05); B = [q[:] for q in ring(.20, -dish*.7, 1.02)]; g = _bs_at(cs_, cw); vs = A[0]+B[0]+[Vector((g.x, g.y, z-dish+_BS_UP))]; us = A[1]+B[1]+[uv(r, u0+.31, v0+.31)]; cs = A[2]+B[2]+[(e*1.0, e, e)]      # conca del passaggio
    add(vs, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[(m+i, m+(i+1) % m, 2*m) for i in range(m)], us, cs)


def _bs_tuft(mb, R, s, w, z, k, h, spread=.07, gold=.7, lean=(.25, .95)):
    p = _bs_at(s, w)
    for _ in range(k): blade(mb, R, (p.x+R.gauss(0, spread), p.y+R.gauss(0, spread), z-.03+_BS_UP), h*R.uniform(.45, 1.15), L3(.030, .055, .11), R.uniform(*lean), R.uniform(0, 6.28), 3 if R.random() < gold else R.choice((0, 1, 1, 2)), .88)


def _bs_side(s, sg, q, sd=0.):
    """Sponda: q = 0 sotto il capo dei gradoni, 1 = bordo sepolto, 80 cm sotto il profilo."""
    w = _bs_hw(s)-.42+1.32*q+.10*n3((s*.9, sg*4, sd), 1.)*(q > .1); hump = .085*n3((s*.8, sg*9, q*2), 1.)
    return _bs_at(s, sg*w), _bs_z(s)-.30*max(0, (s-14)/.9)**2+(-.06 if q < .1 else lerp(.0, .10, (q-.1)/.2)+hump*.6 if q <= .3 else lerp(.10, .04, (q-.3)/.25)+hump if q <= .56 else lerp(.04, -.22, (q-.55)/.26)+hump if q <= .81 else -.82)


def _bs_earth(mb, R, st):
    """Corpo di terra: pedata e alzata sotto le lastre (si vede solo nelle fughe), sponde erbose, fondo e testa chiusi."""
    o = getattr(mb, 't', None); mb.t = None; soil, dirt, gr, go = hx('#7A5A3A'), hx('#A98B5C'), hx('#A7A04E'), hx('#D6B660'); nw = L3(6, 3, 1)
    def strip(f, g, ca, cb):
        vs = []; us = []; cs = []
        for j in range(nw+1):
            for q, c in ((f, ca), (g, cb)): s, w, z = q(2*j/nw-1); p = _bs_at(s, w); vs.append(Vector((p.x, p.y, z+_BS_UP))); us.append(uv(PLASTER, tri_wave(p.x/1.9), tri_wave((p.y+z)/1.9))); cs.append(c)
        mb.add(vs, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(nw)], us, cs, smooth=False)
    for i, q in enumerate(st):
        W = _bs_hw(q['front'](0)); W = W-.30; z, zl = q['z']-.085, q['z']-q['drop']-.085; b, f = q['back'], q['front']; d1, d2 = tuple(c*.62 for c in dirt), tuple(c*.45 for c in soil)
        strip(lambda t: (b(t*W)-(.30 if i else .05), t*W, z), lambda t: (f(t*W)-.29, t*W, z), d2, d1); strip(lambda t: (f(t*W)-.29, t*W, z), lambda t: (f(t*W)-.28, t*W, zl-(.75 if i == 18 else 0)), d1, d2)
    N = L3(56, 22, 8); Q = L3((0, .1, .3, .55, .81, 1), (0, .1, .45, .81, 1), (0, .1, .81, 1)); m = len(Q)
    for sg in (-1, 1):
        vs, cs = [], []
        for i in range(N+1):
            s = lerp(-.02, 14.9, i/N)
            for q in Q:
                p, z = _bs_side(s, sg, q); vs.append(Vector((p.x, p.y, z+_BS_UP))); k = min(1, max(0, .5+.9*n3((p.x*.8, p.y*.8, 3), 1.))); near = .75 if q < .2 else .2 if q < .4 else 0
                cs.append(tuple((.40 if q == 1 else .60+.10*n3((p.x*2, p.y*2, 1), 1.))*lerp(lerp(a, b, k), d, near) for a, b, d in zip(gr, go, dirt)))
        F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(N) for j in range(m-1)]; F += [tuple(range(m)), tuple(N*m+j for j in range(m))[::-1]]
        mb.add(vs, F if sg > 0 else [f[::-1] for f in F], [uv(PLASTER, tri_wave(p.x/2.3), tri_wave((p.y+p.z)/2.1)) for p in vs], cs)
    a, b = L3((14, 5), (7, 3), (4, 1)); vs, cs = [], []                                                # sentiero in fondo: si abbassa e sparisce sotto il terreno, 80 cm giu' all'orlo
    for i in range(a+1):
        for j in range(b+2):
            w = lerp(-3.0, 3.0, i/a); t = min(1, j/b); s = lerp(13.7, 16.1-.10*w*w+.3*n3((w, 2, 0), 1.), t); p = _bs_at(s, w); z = -_BS_H-.035-.17*t**3-.05*(abs(w)/3.1)**4+.025*n3((p.x*1.4, p.y*1.4, 0), 1.)-(.62 if j > b else 0)
            vs.append(Vector((p.x, p.y, z+_BS_UP))); k = min(1, max(0, .35+.9*n3((p.x, p.y, 5), 1.))); cs.append(tuple(.80*lerp(x, y, .35+k*.6) for x, y in zip(dirt, go)))
    mb.add(vs, [(i*(b+2)+j, i*(b+2)+j+1, (i+1)*(b+2)+j+1, (i+1)*(b+2)+j) for i in range(a) for j in range(b+1)], [uv(PLASTER, tri_wave(p.x/2.3), tri_wave(p.y/2.1)) for p in vs], cs); mb.t = o


def _bs_quarry(V, s, w, a, b, rot):
    """Pianta di un masso da cava: quattro lati di sbieco, a volte un angolo in meno."""
    O = [(a*V.uniform(.8, 1.1), b*V.uniform(.75, 1.1)), (a*V.uniform(.8, 1.1), -b*V.uniform(.75, 1.1)), (-a*V.uniform(.8, 1.1), -b*V.uniform(.75, 1.1)), (-a*V.uniform(.8, 1.1), b*V.uniform(.75, 1.1))]
    if V.random() < .55: i = V.randrange(4); p, q, u = O[i-1], O[i], O[(i+1) % 4]; e, f = V.uniform(.3, .6), V.uniform(.3, .6); O[i:i+1] = [tuple(lerp(x, y, e) for x, y in zip(q, p)), tuple(lerp(x, y, f) for x, y in zip(q, u))]
    return [(s+x*math.cos(rot)-y*math.sin(rot), w+x*math.sin(rot)+y*math.cos(rot)) for x, y in O]


def stairs_borgo(R):
    mb = MB(); S, Z, st = _bs_plan(); V = random.Random(88); _bs_earth(mb, R, st)
    for i, q in enumerate(st):
        n = len(q['cut'])-1
        for j in range(n):
            (a, ka), (b, kb) = q['cut'][j], q['cut'][j+1]; g = .009; B, F = q['back'], q['front']; sg = V.uniform(-.035, .035); z = q['z']+V.uniform(-.010, .008); tl = (V.gauss(0, .008), q['tilt']+V.gauss(0, .006)); d = q['drop']+(.62 if i in (0, 18) else .14); f = V.uniform(.94, 1.04)
            e0, e1 = V.uniform(.03, .20) if j == 0 else 0, V.uniform(.03, .20) if j == n-1 else 0         # i capi rientrano: il gradone non finisce a squadra
            O = [(F(b-kb)-e1+sg, b-kb-g), (F(a-ka)-e0+sg, a-ka+g), (B(a+ka)-.10, a+ka+g), (B(b+kb)-.10, b+kb-g)]
            with tint(mb, q['col'] if V.random() < .8 else V.choice(_BS_SLAB)):
                if j == q['snap'] and C.lod < 2 and b-a > .9:                                              # lastra spaccata in due, un pezzo e' sceso di un dito
                    t = .5+q['sk']*.6; u = t+q['sk']; mf = lambda t, e: (lerp(O[0][0], O[1][0], t)+e, lerp(O[0][1], O[1][1], t)); mk = lambda t: (lerp(O[3][0], O[2][0], t), lerp(O[3][1], O[2][1], t)); c = .010/(b-a)
                    _bs_stone(mb, R, [O[0], mf(t-c, -.02), mk(u-c), O[3]], z, d, tl=tl, chip=.05, face=f); _bs_stone(mb, R, [mf(t+c, 0), O[1], O[2], mk(u+c)], z-.016, d, tl=(tl[0], tl[1]-.008), chip=.05, face=f)
                else: _bs_stone(mb, R, O, z, d, tl=tl, chip=.17 if j in (0, n-1) else .07, face=f, free=i == 0 and C.lod == 2)
        W = _bs_hw(S[i+1])                                                                                # erba al piede dell'alzata, folta ai lati e rada dove si cammina
        for _ in range(L3(17, 6, 1)):
            w = R.choice((-1, 1))*W*(1-.62*R.random()**1.7); _bs_tuft(mb, R, q['back'](w)+R.uniform(.0, .06), w, q['z'], L3(5, 2, 1), .11+.19*(abs(w)/W)**3, .035, .6)
        for c, k in q['cut'][1:-1]:
            for _ in range(L3(4, 0, 0)): t = R.random(); s = lerp(q['back'](c), q['front'](c), t); _bs_tuft(mb, R, s, c+k*(1-2*t), q['z']-.02, L3(3, 2, 1), .10, .014, .6)
    for sg in (-1, 1):                                                                                     # cordolo: blocchi da cava a spacco, piani in cima, accostati a gruppi con varchi d'erba
        s = -.25+.3*(sg > 0)
        while s < 14.2:
            big = V.random() < .5; a = V.uniform(.28, .52) if big else V.uniform(.14, .23); b = V.uniform(.26, .48) if big else V.uniform(.15, .26); w = sg*(_bs_hw(s+a)+.06+b+V.uniform(-.10, .12)); z = _bs_z(s+a*1.3)+(V.uniform(.10, .30) if big else V.uniform(.03, .15)); rot = V.uniform(-.35, .35); tl = (V.gauss(-.07, .07), V.gauss(0, .06)); c = V.choice(_BS_ROCK)
            O = _bs_quarry(V, s+a, w, a, b, rot)
            if big or C.lod < 2:
                with tint(mb, c): _bs_stone(mb, R, O, z, .60 if big else .40, bev=.055 if big else .04, dish=.0, tl=tl, chip=.13 if big else .07, face=.96, free=True, bulge=.05)
            if big and V.random() < .6:                                                      # uno piu' basso appoggiato fuori o davanti
                k = V.uniform(.14, .22); O = _bs_quarry(V, s+a+V.uniform(-.25, .3), w+sg*(b+k*.45), k, k*V.uniform(.9, 1.4), V.uniform(0, 3))
                c, z = V.choice(_BS_ROCK), z-V.uniform(.10, .20)
                if C.lod < 2:
                    with tint(mb, c): _bs_stone(mb, R, O, z, .36, bev=.04, tl=tl, chip=.06, dish=0., free=True, bulge=.03)
            s += 2*a+(V.uniform(.3, .9) if V.random() < .30 else V.uniform(-.06, .03))
        for _ in range(L3(24, 6, 0)):                                                                     # ciottoli
            s, q = R.uniform(0, 15), R.uniform(.12, .75); p, z = _bs_side(s, sg, q); k = R.uniform(.07, .17)
            with tint(mb, R.choice(_BS_ROCK)): chunk(mb, R, (p.x, p.y, z+.015+_BS_UP), (k*1.3, k, k*.7), True, False)
        for _ in range(L3(120, 34, 10)):                                                                   # ciuffi dorati di sponda, a cespi, piu' alti fuori
            s = R.uniform(-.1, 14.9); q = R.uniform(.12, .92); p, z = _bs_side(s, sg, min(q, .8)); w = sg*(p-_bs_at(s)).length; _bs_tuft(mb, R, s, w, z, L3(9, 5, 2), R.uniform(.18, .34)*(1+.7*q)*L3(1, 1.1, 1.4), .06, .66)
    s0 = 13.99; f0 = lambda w: st[18]['front'](w)+.03                                                     # sentiero lastricato: due file quasi intere, poi lastre rade e affondate che si perdono
    for k, (d, n, W) in enumerate(((.62, 5, 2.75), (.55, 5, 2.5), (.50, 5, 2.1), (.46, 4, 1.7))):
        sd = V.uniform(0, 90); f1 = lambda w, s=s0+d, sd=sd, a=V.uniform(-.05, .05): s+a*w+.10*n3((w*.9, sd, 0), 1.); q = [V.uniform(.6, 1.6) for _ in range(n)]; x = -W+V.uniform(-.3, .3); s0 += d; cut = [(x, V.uniform(-.12, .12))]
        for e in q: x += e/sum(q)*2*W; cut.append((x, V.uniform(-.14, .14)))
        for (a, ka), (b, kb) in zip(cut, cut[1:]):
            gap = V.random(); g, h = V.uniform(.02, .05)+.05*(k > 1), V.uniform(.02, .06)+.06*(k > 1); c = V.choice(_BS_SLAB); tl = (V.gauss(0, .015), V.gauss(0, .015)); z = -_BS_H+V.uniform(.02, .05)-.025*k
            O = [(f1(b-kb)-h, b-kb-g), (f1(a-ka)-h, a-ka+g), (f0(a+ka)+h, a+ka+g), (f0(b+kb)+h, b+kb-g)]
            if gap > (0, .12, .42, .60)[k]:
                with tint(mb, c): _bs_stone(mb, R, O, z, .30, bev=.028, dish=.006, tl=tl, chip=.12, face=.9, free=True)
            for _ in range(L3(5, 2, 1)): t = R.random(); _bs_tuft(mb, R, lerp(f0(b), f1(b), t), b+kb*(1-2*t), -_BS_H-.03, L3(5, 3, 1), R.uniform(.08, .20), .04, .65)
        f0 = f1
    for v in mb.v: v.z -= _BS_UP
    return mb, [_bs_ramp()]


def _bs_ramp():
    """Una sola superficie liscia a mezza altezza dei gradoni (il piede non affonda ne' galleggia oltre 13 cm), chiusa 80 cm sotto."""
    P_ = [(-.35, 0.), (0., 0.)]+[(s, min(0., _bs_z(s)+.115)) for s in (.35, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)]+[(14.36, -_BS_H), (15.4, -_BS_H)]; V_ = []; n = len(P_)
    for s, z in P_:
        for w in (-_bs_hw(s)-.1, _bs_hw(s)+.1): p = _bs_at(s, w); V_ += [(p.x, p.y, z-.8), (p.x, p.y, z)]
    F = []
    for i in range(n-1): a, b = 4*i, 4*i+4; F += [(a+1, b+1, b+3, a+3), (a, a+2, b+2, b), (a, b, b+1, a+1), (a+2, a+3, b+3, b+2)]
    F += [(0, 1, 3, 2), (4*n-4, 4*n-2, 4*n-1, 4*n-3)]; return ('mesh', V_, F)


SEPOLTI = tuple(SEPOLTI)+("stairs_borgo",)                                                              # corpo chiuso nel terreno
LATE["stairs_borgo"] = stairs_borgo; BARE.add("stairs_borgo")                                             # l'erba al piede e' gia' nel pezzo
