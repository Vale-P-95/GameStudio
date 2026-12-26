# ---------- Mura di cresta di Hollow Plains (tavola hollow-plains-insieme-borgo-sotto-rovina): cinta verticale e chiara, a gradoni.
# Ogni pezzo e' una fila di blocchi a cima piana (x0, x1, quota). Facce larghe e calme con conci a gruppi; il dettaglio sta su spigoli, cime, vani.
# Corsi, tagli e gruppi escono da un sorteggio che non dipende dal livello: i tre modelli hanno la stessa sagoma.
_CR_CALM, _CR_ST, _CR_EDGE = '#F8DFB0', ('#EBD2A2', '#F2DDB2', '#E3C897', '#EFD6AC'), '#F8E6BE'
_CR_T = _CR_T0 = .6                                                                                        # meta' dello spessore della cinta
def _crest_tone(p, k=.34):
    """Tempo sulla pietra a meta' forza, senza annerire."""
    return tuple(lerp(1, max(.62, q), k) for q in weather(p))
def _crest_uv(x, z): return uv(PLASTER, .12+.43*tri_wave((x+9)/2.3), .30+.44*tri_wave((z+3)/1.3))      # la parte pulita dell'intonaco: niente toppe che si ripetono
def _crest_st(mb, R, q4, d, col, near=True, e=1., back_y=0.):
    """Concio: near = sbozzato e in rilievo, altrimenti piatto e quasi del colore della faccia. q4 in senso antiorario (x, z), faccia verso -Y."""
    cx, cz = sum(p[0] for p in q4)/4, sum(p[1] for p in q4)/4; w, h = q4[1][0]-q4[0][0], q4[3][1]-q4[0][1]
    if w < .09 or h < .07 or C.lod == 2 and not near: return
    g = .015 if near else .008; P_ = [(x+math.copysign(g, cx-x), z+math.copysign(g, cz-z)) for x, z in q4]; O = P_; m = min(w, h); r = S_PAINT[R.choice((0, 2, 3, 4, 6, 7))]; wr = R.gauss(0, .022); fu = R.choice((-1, 1)); vs, us, cs = [], [], []
    if near and C.lod == 0:
        O = []; big = R.randrange(9)
        for i in range(4):
            (x, z), (xp, zp), (xn, zn) = P_[i], P_[i-1], P_[(i+1) % 4]; lp, ln = math.hypot(xp-x, zp-z), math.hypot(xn-x, zn-z); k1, k2 = [m*(R.uniform(.24, .38) if i == big else R.uniform(.05, .17)) for _ in (0, 1)]
            O += [(x+(xp-x)*k1/lp, z+(zp-z)*k1/lp), (x+(xn-x)*k2/ln, z+(zn-z)*k2/ln)]
    n = len(O); tx, tz = R.uniform(-.25, .25)*d*near, R.uniform(-.2, .1)*d*near
    def pt(x, z, y, sh): v = Vector((x, y, z)); vs.append(v); W_ = _crest_tone(mb.M @ v); cs.append(tuple(e*sh*c*q for c, q in zip((1+wr, 1, 1-wr), W_))); us.append(uv(r, .5+.42*fu*(x-cx)/max(w, h), .5+.42*(z-cz)/max(h, w)) if near else _crest_uv(x, z))
    face = lambda x, z: -(d+tx*(x-cx)/w+tz*(z-cz)/h)
    with tint(mb, col):
        if C.lod == 2 or C.lod == 1 and not near: [pt(x, z, face(x, z), 1.) for x, z in O]; mb.add(vs, [tuple(range(n))], us, cs, smooth=False); return
        [pt(x, z, back_y, .80 if back_y > .2 else .46 if near else .72) for x, z in O]; b = min(.035, m*.12) if near else .012
        for x, z in O: k = min(.4, b/max(.01, math.hypot(cx-x, cz-z))); pt(lerp(x, cx, k), lerp(z, cz, k), face(x, z), .98)
        F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        if near and C.lod == 0: pt(cx+R.uniform(-.15, .15)*w, cz+R.uniform(-.15, .15)*h, -d*R.uniform(1.05, 1.25), 1.03); F += [(n+i, n+(i+1) % n, 2*n) for i in range(n)]
        else: F.append(tuple(range(n, 2*n)))
        mb.add(vs, F, us, cs, smooth=False)
def _crest_plain(mb, a, b, z0, z1, sh=1.):
    """Fondo della faccia: intonaco di calce e pietra consumata, a grandi macchie chiare."""
    n = max(1, round((b-a)/L3(.7, 1.6, 3.))); X = [lerp(a, b, i/n) for i in range(n+1)]; vs = [Vector((x, 0, z)) for z in (z0, z1) for x in X]; cs = []
    for v in vs: p = mb.M @ v; q = sh*(.93+.10*n3((p.x+p.y, p.z, 3), .55)); cs.append(tuple(q*k for k in _crest_tone(p)))
    with tint(mb, _CR_CALM): mb.add(vs, [(i, i+1, n+2+i, n+1+i) for i in range(n)], [_crest_uv(v.x, v.z) for v in vs], cs, smooth=False)
def _crest_sod(mb, R, a, b, y0, y1, z, da, db, sd):
    """Zolla bassa posata su una cima: a cavallo dei due bordi, da/db = scavalca anche i capi. Orlo sfrangiato, poco spessore."""
    lip, w, l = .07, y1-y0, b-a; nx, ny = max(2, round(l/L3(.20, .42, 1.1))), L3(6, 4, 2); vs, us, cs = [], [], []; g0, g1, soil = hx('#CDBE62'), hx('#A3B054'), hx('#A5844F')
    def H(x, y):
        e = min([y-y0, y1-y]+([x-a] if da else [])+([b-x] if db else [])); k = min(1, max(0, e)/.30)
        return z+.02+.15*k**.6*(1+.5*n3((x*1.6, y*1.6, sd), 1.))+.05*n3((x*4, y*4, sd), 1.)*k
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = lerp(a, b, i/nx), lerp(y0, y1, j/ny); ei, ej = (i == 0 and da) or (i == nx and db), j in (0, ny); hz = H(x, y)
            if ei or ej: q = .5+.9*n3((x*2.7, y*2.7, sd+5), 1.); hz = z-max(.03, .15*(1+q)*.8); o = lip*(1+.6*q)*(.45 if ei and ej else 1)*(.4 if ei and abs(x) > 2.99 else 1); x += (-o if i == 0 else o) if ei else 0; y += (-o if j == 0 else o) if ej else 0
            m = .5+.5*n3((x*1.3, y*1.3, sd), 1.); vs.append(Vector((x, y, hz))); us.append(uv(PLASTER, tri_wave(x/1.3+3), tri_wave(y/.9+3))); c = [lerp(p, q, m) for p, q in zip(g0, g1)]; e = ei or ej; cs.append(tuple((lerp(p, q, .6) if e else p)*(.62 if e else .80) for p, q in zip(c, soil)))
    F = [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]; o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs); mb.t = o
    for _ in range(round(l*w*L3(150, 42, 9))):                                                    # manto corto
        x, y = R.uniform(a, b), R.uniform(y0-.04, y1+.04); h = R.uniform(.07, .16)*L3(1, 1.25, 1.8); az, an = R.uniform(0, 6.28), R.uniform(0, 3.14); s_ = Vector((math.cos(an), math.sin(an), 0))*L3(.022, .045, .11); p = Vector((x, y, H(x, y)-.02)); r = BLADES[R.choice((0, 1, 3, 3))]
        mb.add([p-s_, p+s_, p+Vector((math.cos(az)*h*.6, math.sin(az)*h*.6, h))], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [.86, .86, 1.], mat=1)
    for _ in range(round((l+w)*L3(5, 3, 1.4))):                                                   # ciuffi, piu' spesso sull'orlo dove ricadono
        s_ = R.choice((-1, 1)); x, y = R.uniform(a, b), (lerp(y0, y1, .5+.5*s_*R.random()**.3)); g = R.choice((0, 1, 3, 3)); edge = abs(y-(y0+y1)/2) > w*.38
        for _ in range(L3(8, 4, 2)): px, py = x+R.gauss(0, .06), y+R.gauss(0, .05); blade(mb, R, (px, py, H(px, py)-.03), R.uniform(.12, .32), L3(.024, .05, .11), R.uniform(.7, 1.5) if edge else R.uniform(.2, .7), s_*1.57+R.gauss(0, .5) if edge else R.uniform(0, 6.28), g, .9)
def _crest_run(mb, R, cols, y0, y1, seed, wins=(), hide=None, fixed=9., z0=-2.):
    """Un corpo di muro da y0 a y1 con la cima a gradoni cols = [(x0, x1, quota)]. wins = [(centro, mezza luce, soglia, imposta, fondo)], fondo None = vano passante, altrimenti nicchia sul fronte.
    hide = (x0, x1, quota) coperto da un altro corpo; fixed = |x| del capo che si accosta al modulo vicino. Torna le cime scoperte [(x0, x1, quota, capo libero sinistro, destro)]."""
    V = random.Random(seed*131+7); X0, X1 = cols[0][0], cols[-1][1]; Zt = max(c[2] for c in cols); tp = lambda x: next((c[2] for c in cols if c[0] <= x <= c[1]), -9); rows = []; z = z0; k = 0
    while z < Zt-.05: h = V.uniform(.46, .58) if z < -.4 else V.choice((.30, .36, .42, .50, .56)); h = Zt-z if Zt-z-h < .24 else h; rows.append([z, h]); z += h
    for r_ in rows:
        k += 1; m = r_[0]+r_[1]/2; S = []
        for a, b, t in cols:
            if t <= m: continue
            if S and abs(S[-1][1]-a) < .01: S[-1][1] = b; S[-1][3] = t
            else: S.append([a, b, t, t])
        bite = lambda t: V.uniform(.10, .46)*(t-m < .62)                                          # gli ultimi corsi mancano a scaletta: spigolo rotto, non tagliato
        r_.append([(a if a == X0 else a+V.uniform(.0, .24)*(k % 2 or .3)+(.16 if V.random() < .3 else 0)+bite(ta), b if b == X1 else b-V.uniform(.0, .24)*((k+1) % 2 or .3)-(.16 if V.random() < .3 else 0)-bite(tb)) for a, b, ta, tb in S])
    wave = lambda x, k: .035*n3((x*.9, k*3.7+seed*9, 0), 1.4)*min(1, max(0, (fixed-abs(x))/.4)) if k else 0
    for f in (0, 1):
        sg = -1 if f else 1; HO = [pointed(sg*c, r, s_, zs, 1.5) for c, r, s_, zs, dp in wins if dp is None or f == 0]; W_ = [w for w in wins if w[4] is None or f == 0]
        with put(mb, 0, y1 if f else y0, 0, 180 if f else 0):
            for k, (z, h, S) in enumerate(rows):
                m = z+h/2; L_ = [(sg*b, sg*a) if f else (a, b) for a, b in S]
                if hide and m < hide[2]: ha, hb = sorted((sg*hide[0], sg*hide[1])); L_ = [q for a, b in L_ for q in ((a, min(b, ha)), (max(a, hb), b)) if q[1]-q[0] > .05]
                for c, r, s_, zs, dp in W_:                                                       # timpano tra il taglio dei corsi e la ghiera
                    hw = pointed(0, r, s_, zs, 1.5)[1](m)
                    if hw < .05 or z+h < zs: continue
                    cv = lambda x: zs+math.sqrt(max(0, (r*1.5+.07)**2-(abs(x)+r*.5)**2)); n = 6; X = [lerp(-hw, hw, i/n) for i in range(n+1)]
                    with tint(mb, _CR_CALM):
                        for a, b in zip(X, X[1:]):
                            za, zb = max(z, cv(a)), max(z, cv(b))
                            if min(za, zb) < z+h-.01: mb.add([(sg*c+a, -.004, min(za, z+h)), (sg*c+b, -.004, min(zb, z+h)), (sg*c+b, -.004, z+h), (sg*c+a, -.004, z+h)], [(0, 1, 2, 3)], [uv(PLASTER, .3+.05*q, .3) for q in range(4)], [.86]*4, smooth=False)
                Q = random.Random(seed*977+k*20+f)
                for a, b in sorted(carve(L_, HO, m)):
                    _crest_plain(mb, a, b, z, z+h, 1.); x = a; sl = 0; lo, hi = (lambda x: z+wave(sg*x, k)), (lambda x: z+h+(wave(sg*x, k+1) if k < len(rows)-1 else 0))
                    out = lambda e: abs(sg*e) < fixed-.01 and any(abs(e-q) < .01 for p in L_ for q in p) and not (hide and m < hide[2] and min(abs(sg*e-hide[0]), abs(sg*e-hide[1])) < .02)     # spigolo libero: cantonale
                    while x < b-.02:
                        w = Q.choice((.46, .58, .72, .86, 1.05, 1.3)); w = b-x if b-x-w < .32 else w; x1 = x+w; end = x1 >= b-.02; sr = 0 if end else Q.uniform(-.04, .04); c = x+w/2; q_ = Q.random(); e = Q.uniform(-1, 1); col = Q.choice(_CR_ST); dq = Q.uniform(0, 1)
                        ca, cb = x == a and out(a), end and out(b); top = min(tp(sg*x+.02*sg), tp(sg*x1-.02*sg), tp(sg*c))-m; by = any(abs(c-sg*w_[0]) < w_[1]+.75 and w_[2]-.5 < m < w_[3]+w_[1]*2.0 for w_ in W_)
                        n_ = n3((sg*c*.50+f*17, m*.62, seed*5.), 1.); near = ca or cb or (top < .40 and q_ < .75) or (by and q_ < .42) or n_ > .20; faint = n_ > -.22 or q_ < .35
                        ex = .07*((k+f) % 2); xa, xb = x-(ex if ca else 0), x1+(ex if cb else 0); P4 = ((xa+(0 if ca else sl), lo(x)), (xb+sr, lo(x1)), (xb-sr, hi(x1)), (xa-(0 if ca else sl), hi(x)))
                        if near and not (n_ > .20 and q_ > .93 and not (ca or cb)):
                            cc = _CR_EDGE if ca or cb else col; d = .045+.05*dq+(.015 if ca or cb else 0)
                            if h > .40 and w > .5 and q_ < .30 and C.lod == 0 and not (ca or cb): t = Q.uniform(.38, .62); u = lambda i, j: (lerp(P4[i][0], P4[j][0], t), lerp(P4[i][1], P4[j][1], t)); _crest_st(mb, R, (P4[0], P4[1], u(1, 2), u(0, 3)), d, cc, True, .95+.05*e); _crest_st(mb, R, (u(0, 3), u(1, 2), P4[2], P4[3]), d*.8, col, True, .97-.05*e)
                            else: _crest_st(mb, R, P4, d, cc, True, .95+.06*e)
                        elif faint: _crest_st(mb, R, P4, .012+.012*dq, _CR_CALM, False, .955+.035*e)
                        x = x1; sl = sr
    for k, (z, h, S) in enumerate(rows):                                                          # testate: capi del modulo, salti a gradone, fianchi delle torrette
        up = rows[k+1][2] if k < len(rows)-1 else []
        for a, b in S:
            for e_, s_ in ((a, -1), (b, 1)):
                fx = abs(e_) >= fixed-.01; Q = random.Random(seed*577+k*20+s_)
                with put(mb, e_, 0, 0, 90*s_):
                    p, q = (y0, y1) if s_ > 0 else (-y1, -y0); _crest_plain(mb, p, q, z, z+h, .97); n = max(2, round((q-p)/.62)); cut = [p]+[lerp(p, q, i/n)+Q.uniform(-.12, .12) for i in range(1, n)]+[q]; ex = 0 if fx else .06*((k+1) % 2)
                    for i, (u, v) in enumerate(zip(cut, cut[1:])): _crest_st(mb, R, ((u-ex*(i == 0), z), (v+ex*(i == n-1), z), (v+ex*(i == n-1), z+h), (u-ex*(i == 0), z+h)), Q.uniform(.012, .02) if fx else Q.uniform(.03, .08), Q.choice(_CR_ST), not fx or k % 2 == 0, .95+.05*Q.uniform(-1, 1))
    T = []
    for k, (z, h, S) in enumerate(rows):
        up = rows[k+1][2] if k < len(rows)-1 else []
        for a, b in S:
            x = a; free = []
            for p, q in sorted(u for u in up if u[1] > a and u[0] < b): free += [(x, p)] if p > x+.01 else []; x = max(x, q)
            free += [(x, b)] if b > x+.01 else []
            for p, q in free:
                with tint(mb, '#D9BE8C'): mb.add([(p, y0, z+h), (q, y0, z+h), (q, y1, z+h), (p, y1, z+h)], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3), uv(PLASTER, .5, .3), uv(PLASTER, .5, .5), uv(PLASTER, .3, .5)], [.86]*4, smooth=False)
                if z > 1 and q-p > .30: T.append((p, q, z+h, abs(p-a) < .01, abs(q-b) < .01))
    Q = random.Random(seed*313)
    for p, q, z, da, db in T:                                                                     # pietre smosse che spuntano dalla zolla lungo i bordi rotti
        for i in range(max(1, round((q-p)*1.1))):
            for s_ in (-1, 1):
                w, h, x, sk = Q.uniform(.34, .70), Q.uniform(.14, .34), Q.uniform(p+.2, q-.2) if q-p > .5 else (p+q)/2, Q.random()
                if i == 0 and da: x = p+w*.45
                elif i == 1 and db: x = q-w*.45
                if sk < L3(.62, .62, .25):
                    with tint(mb, Q.choice(_CR_ST)): chunk(mb, R, (x, (y0+.17 if s_ < 0 else y1-.17), z+h*.30), (w, .42, h), False, False)
    for c, r, s_, zs, dp in wins:                                                                 # ghiera, stipiti e davanzale passanti
        for f in ((0, 1) if dp is None else (0,)):
            D = (y1-y0)/2 if dp is None else dp; sg = -1 if f else 1
            with put(mb, c, (y1 if f else y0), 0, 180 if f else 0):
                Q = random.Random(seed*31+f+int(s_*10)); off = r*.5; Rk = r+off; am = math.degrees(math.acos(off/Rk)); n = L3(4, 3, 2); rw = min(.32, r*.95)
                for q in (-1, 1):
                    for i in range(n):
                        an = math.radians(am*(i+.5)/n); W = math.radians(am/n)*(Rk+rw*.35)
                        with put(mb, q*(math.cos(an)*Rk-off), 0, zs+math.sin(an)*Rk, 0, 0, q*(90-math.degrees(an))): _crest_st(mb, R, ((-W/2*.94, 0), (W/2*.94, 0), (W/2*1.16, rw), (-W/2*1.16, rw)), .10, _CR_EDGE, True, Q.uniform(.92, 1.), D)
                    m = L3(3, 3, 1)
                    for i in range(m): wd = rw*(1.35 if (i+(q > 0)) % 2 else 1.); a_, b_ = sorted((q*r, q*(r+wd))); _crest_st(mb, R, ((a_, lerp(s_, zs, i/m)), (b_, lerp(s_, zs, i/m)), (b_, lerp(s_, zs, (i+1)/m)), (a_, lerp(s_, zs, (i+1)/m))), .085, _CR_EDGE, True, Q.uniform(.92, 1.), D)
                zt = zs+math.sqrt(Rk*Rk-off*off); _crest_st(mb, R, ((-.11, zt-.02), (.11, zt-.02), (.16, zt+rw*1.12), (-.16, zt+rw*1.12)), .125, _CR_EDGE, True, 1., D)
                with tint(mb, _CR_CALM):                                                          # spalle lisce del vano
                    for q in (-1, 1): mb.add([(q*(r+.03), -.05, s_), (q*(r+.03), D, s_), (q*(r+.03), D, zs+.1), (q*(r+.03), -.05, zs+.1)], [(0, 1, 2, 3) if q < 0 else (3, 2, 1, 0)], [uv(PLASTER, *k) for k in ((.1, .1), (.3, .1), (.3, .4), (.1, .4))], [.86, .74, .74, .86], smooth=False)
                with put(mb, 0, 0, 0): _crest_st(mb, R, ((-r-rw, s_-.22), (r+rw, s_-.22), (r+rw, s_+.01), (-r-rw, s_+.01)), .14, _CR_EDGE, True, .98, D)
                if dp: 
                    with tint(mb, '#7A6650'): mb.add([(-r-.1, dp-.02, s_-.1), (r+.1, dp-.02, s_-.1), (r+.1, dp-.02, zt+.1), (-r-.1, dp-.02, zt+.1)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.55]*4, smooth=False)
    return T
def _crest(wall, bodies, wins, ivy_, seed, _CR_T=_CR_T):
    """Modulo di cinta: wall = blocchi da -3 a 3, bodies = [(blocchi, y0, y1, vani)] corpi sporgenti, ivy_ = [(x, lato, y, quota, larghezza, lunghezza, tralci)]."""
    def go(R):
        mb = MB(); h_ = (bodies[0][0][0][0]+.04, bodies[0][0][-1][1]-.04, min(c[2] for c in bodies[0][0])) if bodies else None
        G = [(-_CR_T, _CR_T, _crest_run(mb, R, wall, -_CR_T, _CR_T, seed, wins, h_, 3.))]+[(y0, y1, _crest_run(mb, R, c, y0, y1, seed+20+i, w)) for i, (c, y0, y1, w) in enumerate(bodies)]
        zt = lambda i, x, z: next((c for a, b, c, *_ in G[i][2] if a-.01 <= x <= b+.01), z)          # quota vera della cima: i corsi la spostano di un palmo
        for i, (y0, y1, T) in enumerate(G):
            for a, b, z, da, db in T:
                if i == 0 and h_ and z < h_[2] and a < h_[1] and b > h_[0]:                         # la zolla si ferma contro il corpo sporgente
                    P_ = [(a, h_[0], da, False), (h_[1], b, False, db)]
                else: P_ = [(a, b, da, db)]
                for p, q, u, v in P_: _crest_sod(mb, R, p, q, y0, y1, z, u, v, seed+z) if q-p > .15 else None
        for x, sd, y, z, w, l, k in ivy_:
            with put(mb, 0, sd*(y if y != _CR_T0 else _CR_T), 0, 0 if sd < 0 else 180): falls(mb, R, -sd*x, zt(0 if y == _CR_T0 else 1, x, z)+.04, w, l, k, y=-.13, s=.155, seed=seed+int(x*10), dens=.62, cols=('#93B25A', '#A8C368', '#7F9E4C', '#B9CB74', '#C9BE66'))
        B = [((a, -_CR_T-.05, -2.), (b, _CR_T+.05, zt(0, (a+b)/2, t)+.06)) for a, b, t in wall]+[((a, y0-.05, -2.), (b, y1+.05, zt(i+1, (a+b)/2, t)+.06)) for i, (c, y0, y1, _) in enumerate(bodies) for a, b, t in c]
        return mb, B
    return go
_CR_A = [(-3., -1.0, 4.55), (-1.0, 1.75, 3.7), (1.75, 3., 3.15)]
_CR_B = [(-3., 1.0, 5.05), (1.0, 3., 4.45)]
_CR_C = [(-3., -1.35, 7.1), (-1.35, 1.25, 8.9), (1.25, 3., 7.75)]
LATE["castle_crest_a"] = _crest(_CR_A, [], ((.15, .44, 1.25, 2.2, None),), ((-2.2, -1, _CR_T, 4.55, .45, 3.1, 4), (1.2, 1, _CR_T, 3.7, .4, 1.7, 3)), 1, .585)
LATE["castle_crest_b"] = _crest(_CR_B, [([(-.75, .75, 6.65), (.75, 1.4, 6.0)], -1.2, .95, ((.3, .19, 3.9, 4.75, .5),))], ((-1.65, .44, 2.2, 3.25, None),), ((-.5, -1, 1.2, 6.65, .4, 2.6, 3), (2.2, 1, _CR_T, 4.45, .45, 2.3, 4)), 2)
LATE["castle_crest_c"] = _crest(_CR_C, [([(1.75, 2.75, 5.2)], -1.1, 1.1, ())], ((.1, .44, 5.5, 6.7, None), (-1.95, .36, 2.5, 3.5, None)), ((-.75, -1, _CR_T, 8.9, .45, 3.6, 4), (2.2, 1, _CR_T, 7.75, .4, 1.9, 3)), 3, .615)
BARE.update(("castle_crest_a", "castle_crest_b", "castle_crest_c"))                               # il terreno e' in pendenza: ciuffi a quota zero resterebbero in aria
