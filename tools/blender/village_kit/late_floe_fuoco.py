# ---------- The Floe, il cuore del campo (tavola 10-floe-costa): anello del fuoco grande, sedute attorno, e neve viva ai piedi di rastrelliere, slitta e legna.
# Ogni elemento ha il suo sorteggio (_ff_S), cosi' i tre livelli di dettaglio mostrano le stesse cose nello stesso posto.
_ff_WOOD, _ff_DARK, _ff_CUT = ('#8A6242', '#765034', '#9A7048'), '#5E4030', '#D2A878'
def _ff_S(*k): return random.Random("ff %r" % (k,))
def _ff_ss(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def _ff_mix(a, b, t): return tuple(lerp(p, q, t) for p, q in zip(a, b))


def _ff_dome(mb, k, x, y, rx, ry, h, rz=0, z=0., sink=0.):
    """Neve a cupola larga: cima piena, fianco che si distende; con sink l'orlo affonda sotto z."""
    S = _ff_S('neve', k); sd = S.uniform(0, 90); big = max(rx, ry) > .30; n, m = L3(18 if big else 11, 9 if big else 6, 6 if big else 4), L3(5 if big else 3, 2, 1); lit, sh = hx('#EDF3FA'), hx('#B4CAE8'); o = getattr(mb, 't', None); mb.t = None; top = Vector((rx*S.uniform(-.12, .12), ry*S.uniform(-.12, .12), 0))
    vs, cs = [top+Vector((0, 0, h))], [lit]
    for j in range(1, m+1):
        t = j/m
        for i in range(n):
            a = 6.2832*i/n; c, s_ = math.cos(a), math.sin(a); q = t*(1+.30*n3((c*1.1, s_*1.1, sd), 1.)+.07*n3((c*3, s_*3, sd), 1.)); g = (.5+.5*math.cos(math.pi*t))*.72+.28*(1-t*t); vs.append(top*(1-t)+Vector((c*rx*q, s_*ry*q, h*g*(1+.22*n3((c*t*1.6, s_*t*1.6, sd+5), 1.))-sink*t**2.2))); w = _ff_ss(.0, .5, g); cs.append(tuple(lerp(p, q_, w)*(1+.10*n3((c*t*2.5, s_*t*2.5, sd), 1.)) for p, q_ in zip(sh, lit)))
    with put(mb, x, y, z, rz): mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], [uv(PLASTER, .5+.05*v.x/rx, .5+.05*v.y/ry) for v in vs], cs, M_SNOW, smooth=True)
    mb.t = o


def _ff_bank(mb, k, x, y, rx, ry, h, rz=0):
    """Cumulo morbido ai piedi: l'orlo affonda di 14 cm, cosi' muore nel manto senza bordo netto anche in pendenza."""
    _ff_dome(mb, k, x, y, rx*1.18, ry*1.18, h, rz, 0., .14)


def _ff_cap(mb, k, P_, r, full=.8, w=.62):
    """Neve posata sopra un legno coricato: strisce a schiena tonda che abbracciano il legno, coi capi tondi e qualche vuoto."""
    if C.lod == 2 and r < .06: return
    P_ = [Vector(p) for p in P_]; S = _ff_S('cappa', k); L = sum((b-a).length for a, b in zip(P_, P_[1:])); Q = catmull(P_, 40) if len(P_) > 2 else [P_[0].lerp(P_[1], i/40) for i in range(41)]; at = lambda t: Q[min(40, max(0, round(t*40)))]
    d = P_[-1]-P_[0]; e = Vector((-d.y, d.x, 0)).normalized(); t0 = 0.; lit, sh = hx('#EDF3FA'), hx('#BCD0EA'); o = getattr(mb, 't', None); mb.t = None
    while t0 < .97:
        t1 = min(1., t0+S.uniform(.32, .85)/L*(1.6 if r > .1 else 1)); go, sd, g, off = S.random() < full, S.uniform(0, 90), S.uniform(.85, 1.2), S.uniform(-.12, .12)
        if go and t1-t0 > .06:
            m = max(2, round((t1-t0)*L/L3(.075, .24, .7))); K = L3((-1, -.55, 0, .55, 1), (-1, 0, 1), (-1, 0, 1)); vs, cs = [], []
            for i in range(m+1):
                v = i/m; f = math.sqrt(max(.02, 1-abs(2*v-1)**(3 if C.lod < 2 else 9))); q = at(lerp(t0, t1, v)); wd = min(1., w*1.25*f*g*(1+.35*n3((v*L*3, sd, 1), 1.)))
                for c in K: a = c*wd+off; h = r*(1.+.42*f*(1-c*c)*(1+.4*n3((v*L*4, sd, 7), 1.))-.10*abs(c)); vs.append(q+e*math.sin(a)*h+Vector((0, 0, math.cos(a)*h))); cs.append(tuple(lerp(x, y, 1-abs(c)**1.5*.8) for x, y in zip(sh, lit)))
            z = len(K); F = [(i*z+j, i*z+j+1, (i+1)*z+j+1, (i+1)*z+j) for i in range(m) for j in range(z-1)]; up = (vs[F[0][1]]-vs[F[0][0]]).cross(vs[F[0][3]]-vs[F[0][0]]).z > 0; mb.add(vs, F if up else [q[::-1] for q in F], [uv(PLASTER, .5, .5)]*len(vs), cs, M_SNOW, smooth=True)
        t0 = t1+(S.uniform(.05, .16)/L if go else 0)
    mb.t = o


def _ff_log(mb, k, a, b, r0, r1=None, col=None, seg=None, wob=.20):
    """Ceppo tagliato, con le teste chiare."""
    S = _ff_S('ceppo', k)
    e = LOG_END[0]; LOG_END[0] = (1.16, 1.02, .84)
    with tint(mb, col or S.choice(_ff_WOOD)): log(mb, S, a, b, r0, r1 or r0*.88, wob=wob, ends=(1, 1), **({'seg': seg} if seg else {}))
    LOG_END[0] = e


def _ff_stone(mb, S, size, col):
    """Pietra tonda delle celle grigie pulite: accanto al fuoco niente muschio."""
    global STONES
    with tint(mb, col): STONES = [S_PAINT[i] for i in (0, 3)]; boulder(mb, S, (0, 0, 0), size, rough=.09)   # dopo tint, che rimette le celle dipinte e all'uscita le ripristina


def _ff_paint(mb, nv, f):
    """Ripassa il colore dei vertici aggiunti da nv in poi: f(punto, colore)."""
    for i in range(nv, len(mb.v)): mb.c[i] = f(mb.v[i], mb.c[i])


# ---- pelli buttate sopra: seguono un profilo (y, z) per lunghezza d'arco
def _ff_hide(mb, k, prof, cx, cs_, wx, ws, col, tufts=120, lift=.03, turn=0.):
    """Pelle intera (collo e quattro zampe) stesa sul profilo; pelo a ciuffi da vicino."""
    P_ = catmull([Vector((0, *p)) for p in prof], 48); D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]; S = _ff_S('pelle', k); sd = S.uniform(0, 90); n, m = L3(30, 16, 8), L3(7, 3, 2)
    def at(x, s_):
        s_ = min(D[-1]-1e-3, max(0, s_)); i = next(q for q in range(len(D)-1) if D[q+1] >= s_); d = P_[i+1]-P_[i]; t = (s_-D[i])/max(1e-6, d.length); N_ = Vector((0, -d.z, d.y)).normalized(); p = P_[i].lerp(P_[i+1], t); p.x = x
        return p+N_*(lift+.022*n3((x*4, s_*4, sd), 1.)), N_, d.normalized()
    def flat(a, v):
        q = v*(1+.17*math.cos(4*a-math.pi+.25*math.sin(a))-.05*math.cos(2*a)+.10*n3((math.cos(a)*2.4, math.sin(a)*2.4, sd), 1.)); x, y = wx*q*math.cos(a), ws*q*math.sin(a); return cx+x*math.cos(turn)-y*math.sin(turn), cs_+x*math.sin(turn)+y*math.cos(turn)
    A = [6.2832*i/n for i in range(n)]; V_ = [(cx, cs_)]+[flat(a, (j+1)/m) for j in range(m) for a in A]; F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(m-1) for i in range(n)]
    T = [at(*p) for p in V_]; us = [uv(PLASTER, tri_wave(x*.8), tri_wave(s_*.8)) for x, s_ in V_]; edge = [0]+[(j+1)/m for j in range(m) for _ in A]
    with tint(mb, col): mb.add([p for p, _, _ in T], F, us, [(1.04-.20*e**3)*(1+.32*n3((x*6, s_*6, sd), 1.)) for (x, s_), e in zip(V_, edge)], smooth=True)
    with tint(mb, '#C8A67C'): mb.add([p-N_*.016 for p, N_, _ in T], [f[::-1] for f in F], us, [.72]*len(T), smooth=True)
    b0 = 1+(m-1)*n
    with tint(mb, '#C8A67C'): mb.add([T[b0+i][0] for i in range(n)]+[T[b0+i][0]-T[b0+i][1]*.016 for i in range(n)], [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]*(2*n), [.9]*(2*n), smooth=True)
    base = hx(col)
    for _ in range(L3(tufts, tufts//4, 0)):
        a = S.uniform(0, 6.283); v = math.sqrt(S.uniform(.05, 1.)); p, N_, d = at(*flat(a, v)); out = Vector((math.cos(a), 0, 0))*.5+d*math.sin(a)*.8; out.z -= .25; g = S.uniform(.66, 1.12); lam(mb, p-N_*.002, out+N_*.34, S.uniform(.08, .15), .011, tuple(z*g for z in base), .78, N_)


# ---- anello del fuoco
def _ff_thaw(mb, r0, r1, col0, colm, col1):
    """Neve sciolta: cenere e terra bruna nel mezzo, poi l'orlo di neve irregolare, piu' basso dove si passa."""
    n, m = L3(40, 24, 13), L3(7, 5, 3); W = lambda a: 1+.24*n3((math.cos(a)*1.5, math.sin(a)*1.5, 4.), 1.)+.13*n3((math.cos(a)*4, math.sin(a)*4, 9.), 1.); A = [6.2832*i/n for i in range(n)]; c0, cm, c1 = hx(col0), hx(colm), hx(col1); o = getattr(mb, 't', None); mb.t = None
    vs, cs, us = [Vector((0, 0, .06))], [c0], [uv(PLASTER, .5, .5)]
    for j in range(1, m+1):
        for a in A:
            t = j/m; r = r0*W(a)*t*1.06; p = Vector((math.cos(a)*r, math.sin(a)*r, .06-.025*t+.012*n3((math.cos(a)*r*5, math.sin(a)*r*5, 2), 1.))); q = t+.30*n3((p.x*3, p.y*3, 7), 1.); c = _ff_mix(c0, cm, _ff_ss(.35, .62, q)); c = _ff_mix(c, c1, _ff_ss(.66, .98, q)); g = (1+.45*n3((p.x*7, p.y*7, 1), 1.))*(1+.45*n3((p.x*2.3, p.y*2.3, 5), 1.))
            vs.append(p); cs.append(tuple(z*g for z in c)); us.append(uv(PLASTER, .5+.02*p.x, .5+.02*p.y))
    mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs, smooth=True)
    K = L3(((0, -.01), (.06, .05), (.18, .095), (.36, .11), (.60, .065), (.82, .0), (1, -.12)), ((0, -.01), (.10, .07), (.34, .11), (.68, .04), (1, -.12)), ((0, -.01), (.28, .11), (1, -.12))); vs, cs, us = [], [], []; lit, sh = hx('#EDF3FA'), hx('#A9C2E4')
    for t, z in K:
        for a in A:
            h = .35+1.9*abs(n3((math.cos(a)*2.3, math.sin(a)*2.3, 13.), 1.))+.70*max(0, math.sin(a-.6)); w = W(a)*r0; e = r1*(1+.16*n3((math.cos(a)*1.3, math.sin(a)*1.3, 21.), 1.)); r = lerp(w*(1+.03*n3((math.cos(a)*4, math.sin(a)*4, 3), 1.)), e, t); zz = z*h if z > 0 else z
            vs.append(Vector((math.cos(a)*r, math.sin(a)*r, zz))); c = _ff_mix(sh, lit, _ff_ss(0, .22, t)); cs.append(tuple(q*(1+.08*n3((r*3, a*3, 5), 1.)) for q in c)); us.append(uv(PLASTER, tri_wave(math.cos(a)*r*.3), tri_wave(math.sin(a)*r*.3)))
    mb.add(vs, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(len(K)-1) for i in range(n)], us, cs, M_SNOW, smooth=True); mb.t = o


def late_floe_fire_ring(R):
    """Fuoco del campo, anello di 2,3 m: pietre grosse annerite dentro, ceppi a raggiera sulle braci, neve sciolta attorno. La fiamma la mette il gioco."""
    mb = MB(); _ff_thaw(mb, 1.36, 2.20, '#2A211F', '#5C473B', '#86684F'); nv = len(mb.v); n = 16
    for i in range(n):                                                                                # giro di pietre: mai due uguali, ognuna con la sua posa
        S = _ff_S('pietra', i); a = 360*(i+S.uniform(-.16, .16))/n; p = polar(.97+S.uniform(-.035, .045), a); h = S.uniform(.29, .43)
        col = S.choice(('#A09080', '#8E857C', '#B4A28E', '#7E7674', '#9C8A7C'))
        with put(mb, p.x, p.y, -.02, a+90+S.uniform(-16, 16), S.uniform(-9, 9), S.uniform(-7, 7)): _ff_stone(mb, S, (S.uniform(.38, .54), S.uniform(.32, .42), h), col)
    if C.lod < 2:
        for i in range(8):                                                                            # sassi piccoli incastrati fra i grandi
            S = _ff_S('zeppa', i); a = 45*i+S.uniform(-15, 15); p = polar(S.choice((.78, 1.19, 1.21)), a); col = S.choice(('#948A80', '#A89C8C'))
            with put(mb, p.x, p.y, .0, S.uniform(0, 180)): _ff_stone(mb, S, (S.uniform(.17, .27), S.uniform(.14, .21), S.uniform(.12, .19)), col)
    def soot(p, c): r = math.hypot(p.x, p.y); q = lerp(.20, 1, _ff_ss(.84, 1.10, r-.10*p.z+.16*n3((p.x*4, p.y*4, p.z*4), 1.))); w = 1-q; return (c[0]*q+.05*w, c[1]*q+.02*w, c[2]*q)
    _ff_paint(mb, nv, soot)
    embers(mb, _ff_S('braci'), 0, 0, .05, 1.35, 1.35, 60, 0)
    nv = len(mb.v)
    for i in range(12):                                                                               # ceppi a raggiera: i lunghi poggiano sulle pietre, i corti sulle braci
        S = _ff_S('raggio', i); a = 30*i+S.uniform(-7, 7); far = i % 4 == 0; r = S.uniform(.074, .100); x = polar(S.uniform(1.04, 1.16) if far else S.uniform(.70, .84), a, .37 if far else S.uniform(.12, .20)); y = polar(S.uniform(.02, .10), a+S.uniform(-70, 70), S.uniform(.30, .40) if not far else .44)
        _ff_log(mb, ('r', i), x, y, r, r*.72, ('#94683F', '#7E5436', '#A47648')[i % 3], seg=L3(4, 2, 1), wob=.24)
    for i in range(3): S = _ff_S('tizzone', i); a = 120*i+70; _ff_log(mb, ('t', i), polar(.52, a, .13), polar(.40, a+70, .15), .062, .055, '#3A2A24', seg=2)
    def char(p, c): r = math.hypot(p.x, p.y)+.12*n3((p.x*7, p.y*7, p.z*7), 1.); q = _ff_ss(.20, .66, r); k = lerp(.20, 1, q); g = max(0, n3((p.x*11, p.y*11, p.z*11), 1., 3))*(1-_ff_ss(.10, .42, r)); return (c[0]*k+1.5*g, c[1]*k+.42*g, c[2]*k+.05*g)
    _ff_paint(mb, nv, char)
    for i, (x, y, w) in enumerate(((1.30, .62, .22), (-1.42, -.35, .16), (-.7, 1.32, .2))): _ff_log(mb, ('fuori', i), (x-w, y, .085), (x+w, y+.16*(-1)**i, .09), .055, .05, seg=1)   # legna pronta
    m = 14; ring = [(math.cos(6.2832*i/m)*1.17, math.sin(6.2832*i/m)*1.17) for i in range(m)]
    return mb, [('mesh', [(x, y, z) for z in (-.1, .4) for x, y in ring], [tuple(range(m))[::-1], tuple(range(m, 2*m))]+[(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)])]


# ---- rastrelliera del pesce
def _ff_fish(mb, k, x, y, z, L, red, yaw):
    """Pesce intero appeso per la coda, testa in giu': dorso scuro, pancia chiara, pinne; i rossi sono aperti e intagliati."""
    S = _ff_S('pesce', k); n = L3(7, 4, 3); T = ((.10, .022), (.24, .050), (.42, .096), (.60, .118), (.76, .110), (.82, .114), (.92, .078), (1., .018)); T = (T, (T[0], T[2], T[4], T[7]), (T[0], T[3], T[7]))[C.lod]
    back, bel, dark = (hx(S.choice(('#A83420', '#B8442A', '#98301F'))), hx(S.choice(('#EE8A4C', '#E8743C'))), hx('#7A2418')) if red else (hx(S.choice(('#5E7890', '#6C8698', '#56707E'))), hx('#E4E8E2'), hx('#3E5468')); o = getattr(mb, 't', None); mb.t = None; vs, cs = [], []; q = L/.72; bend = S.uniform(-.05, .05)
    ax = lambda t: bend*math.sin(math.pi*t)*q
    for t, w in T:
        for i in range(n): a = 6.2832*i/n; c, s_ = math.cos(a), math.sin(a); vs.append(Vector((ax(t)+c*w*q, s_*w*q*(.50 if not red else .40), -t*L))); g = _ff_ss(-.75, .55, c+.35*n3((t*9, a, S.random()*0+3), 1.)); u = _ff_mix(bel, back, g); u = _ff_mix(u, dark, .55 if t == .82 else .30*(red and int(t*50) % 2)); cs.append(u)
    with put(mb, x, y, z, yaw):
        k_ = len(T); mb.add(vs, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(k_-1) for i in range(n)]+[tuple((k_-1)*n+i for i in range(n))[::-1], tuple(range(n))], [uv(PLASTER, .3+.4*(i % 2), .3+.05*(i//n)) for i in range(len(vs))], cs, smooth=True)
        fins = [((ax(.1), 0, -.13*L), (-.085*q, 0, .0), (-.01*q, 0, -.055*L)), ((ax(.1), 0, -.13*L), (.095*q, 0, .015*L), (.01*q, 0, -.055*L))]+([((ax(.4)+.085*q, 0, -.38*L), (ax(.5)+.165*q, 0, -.44*L), (ax(.6)+.105*q, 0, -.60*L)), ((ax(.5)-.09*q, 0, -.44*L), (ax(.5)-.150*q, 0, -.50*L), (ax(.6)-.105*q, 0, -.58*L))] if not C.lod else [])
        for f in fins: mb.add(list(f), [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [_ff_mix(back, dark, .5)]*2+[dark], smooth=False)
        if not C.lod: [ball(mb, S, (ax(.89)+.030*q, sg*.030*q, -.89*L), .013*q, '#14161E', n=4) for sg in (-1, 1)]
    mb.t = o


def late_floe_fish_rack(R):
    """Rastrelliera del pesce, 3 m: due pali grossi e storti con la forcella, puntelli legati, pesci rossi e argento fitti, neve sulla traversa e ai piedi."""
    mb = MB(); bar = [(-1.92, .01, 2.09), (-.7, -.02, 2.15), (.6, .02, 2.10), (1.94, 0, 2.17)]
    for sg in (-1, 1):
        S = _ff_S('palo', sg); woody(mb, S, [(sg*1.54, .05, -.30), (sg*1.47, .10, .55), (sg*1.56, .10, 1.35), (sg*1.49, .13, 2.32)], .125, .085, '#6E4C34', n=10, tip=False)
        if C.lod < 2: woody(mb, S, [(sg*1.535, .10, 1.72), (sg*1.50, -.07, 1.96), (sg*1.47, -.15, 2.27)], .06, .042, '#6E4C34', n=7, tip=True)      # forcella che tiene la traversa
        for i, (dx, y) in enumerate(((.02, -.44), (-.10, .46))): woody(mb, S, [(sg*(1.5+dx), y, -.25), (sg*(1.52+dx*.5), y*.62, .62), (sg*1.53, .06 if y < 0 else .14, 1.46)], .058, .044, '#7E5A3E', n=7, tip=True)
        fl_lash(mb, (sg*1.50, .02, 2.10), (.25, 0, 1), .125, 3, .026, '#C2A272'); None if C.lod else fl_lash(mb, (sg*1.53, .08, 1.40), (0, 0, 1), .125, 2, .024, '#A98A5E')
        for i, (x, y, a, b, h, rz) in enumerate(((1.54, .02, .52, .40, .20, 15), (1.50, -.46, .36, .30, .12, 0), (1.44, .50, .46, .34, .17, 25))): _ff_bank(mb, ('rk', sg, i), sg*x, y, a, b, h, rz*sg)
        _ff_dome(mb, ('ptesta', sg), sg*1.49, .13, .128, .124, .085, 0, 2.325, .03)
    woody(mb, _ff_S('traversa'), bar, .070, .058, '#805A3C', n=9, tip=True); _ff_cap(mb, 'traversa', bar, .066, .75)
    Q = catmull([Vector(p) for p in bar], 24); zb = lambda x: min(Q, key=lambda p: abs(p.x-x)).z; m = 12; RED = (0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1)
    for i in range(m):
        S = _ff_S('filza', i); x = lerp(-1.24, 1.24, i/(m-1))+S.uniform(-.02, .02); z = zb(x); d = S.uniform(.10, .17); L = S.uniform(.62, .88); y = .03*(-1)**i
        if not C.lod: cord(mb, [Vector((x, y-.075, z)), Vector((x, y-.02, z+.075)), Vector((x, y+.055, z)), Vector((x, y, z-d-.05))], .011, '#D8C096')
        else: cord(mb, [Vector((x, y, z)), Vector((x, y, z-d-.09))], .012, '#D8C096')
        _ff_fish(mb, i, x, y, z-d, L, RED[i], S.uniform(-28, 28)+(180 if S.random() < .5 else 0))
    if C.lod < 2: cord(mb, [Vector((1.76, -.02, 2.20)), Vector((1.76, -.07, 2.12))], .014)
    lantern(mb, R, 1.76, -.06, 1.90); [dead_grass(mb, _ff_S('erba', sg), sg*1.78, .02, 7) for sg in (-1, 1)]
    return mb, [((-1.6, -.42, 0), (-1.3, .42, 2.1), 'rot', 0), ((1.3, -.42, 0), (1.6, .42, 2.1), 'rot', 0), ((-1.5, -.08, 1.2), (1.5, .08, 2.1), 'rot', 0)]


# ---- slitta da viaggio
def _ff_bale(mb, k, x, y, z, r, col, flat=.78):
    """Fagotto di pelle gonfio, stretto da due corde incrociate."""
    S = _ff_S('fagotto', k); sd = S.uniform(0, 90); n, m = L3(14, 8, 5), L3(8, 4, 3); vs, cs = [], []; q = lambda a, t: r*(1+.16*n3((math.cos(a)*math.sin(t)*1.7, math.sin(a)*math.sin(t)*1.7, math.cos(t)*1.7+sd), 1.)-.09*(max(abs(math.cos(a)), abs(math.sin(a))) > .97)); at = lambda a, t, e=0.: Vector((x+math.cos(a)*math.sin(t)*(q(a, t)+e)*1.12, y+math.sin(a)*math.sin(t)*(q(a, t)+e), z-math.cos(t)*(q(a, t)+e)*flat))
    for j in range(m+1):
        for i in range(n): a, t = 6.2832*i/n, math.pi*j/m; vs.append(at(a, t)); cs.append((.62+.46*j/m)*(1+.25*n3((a*2, t*3, sd), 1.)))
    with tint(mb, col): mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], [uv(PLASTER, tri_wave(i % n/n*2), i//n/m) for i in range(len(vs))], cs, smooth=True)
    if not C.lod: [cord(mb, [at(a if j <= m else a+math.pi, math.pi*(j if j <= m else 2*m-j)/m, .006) for j in range(2, 2*m-1)], .013, '#C9AE7C') for a in (0, math.pi/2)]


def _ff_curl(mb, k, P_, r0, r1):
    """Punta di pattino piegata a vapore: tanti tratti corti, cosi' il ricciolo resta tondo anche da lontano."""
    painted(mb, M_WOOD, lambda: limb(mb, _ff_S('curva', k), P_, lambda t: lerp(r0, r1, t**.85), '#96683E', n=9, seg=.085, groove=.1, twist=1.4, sd=3.))


_ff_old_sled = FLOE_CAMP_SPRING["floe_travel_sled"]
def late_floe_travel_sled(R):
    """Slitta da viaggio carica: fagotti di pelle sotto le corde, una pelle che scende dalla sponda, punte dei pattini arricciate, neve contro i pattini."""
    global cord
    real = cord; cord = lambda mb_, pts, r=.028, col=ROPE: None if col == '#8A3A30' and len(pts) == 4 else real(mb_, pts, r, col)      # le due corde vecchie passerebbero nei fagotti: qui sotto quelle nuove
    try: mb, bx = _ff_old_sled(R)
    finally: cord = real
    for sg in (-1, 1):
        y = sg*.48; _ff_curl(mb, ('coda', sg), [(-1.62, y, .06), (-1.93, y*1.02, .11), (-2.12, y*1.05, .34), (-2.05, y*1.06, .60), (-1.86, y*1.05, .66), (-1.80, y*1.04, .54)], .055, .030)
        woody(mb, _ff_S('muso', sg), [(1.10, y*.70, .70), (1.02, y*.70, .60), (1.09, y*.70, .52)], .040, .026, '#96683E', n=8, groove=.1, tip=True)   # il ricciolo si chiude
        None if C.lod else fl_lash(mb, (-1.56, y*1.0, .10), (1, 0, 0), .075, 4, .016, '#C2A272')
        _ff_cap(mb, ('sponda', sg), [(-1.44, y*.93, .86), (-.55, y*.93, .66), (.35, y*.90, .40)], .042, .55)
        for i, (x, dy, a, b, h) in enumerate(((-1.45, .10, .62, .24, .13), (-.35, .13, .85, .22, .09), (.72, .09, .66, .21, .11)) if sg > 0 else ((-1.30, .05, .50, .16, .08), (.15, .06, .75, .15, .06), (1.05, .05, .42, .15, .09))): _ff_bank(mb, ('pattino', sg, i), x, y+sg*dy, a, b, h, 4*(-1)**i)
    B_ = ((.02, -.20, .60, .205, '#8E6A4A'), (.10, .20, .60, .200, '#A5835E'), (.44, .00, .66, .215, '#7A563C'), (.66, -.24, .57, .165, '#B0906A'), (.68, .25, .57, .170, '#6B4C38'), (.24, .02, .86, .165, '#9A7452'))
    for i, (x, y, z, r, c) in enumerate(B_): _ff_bale(mb, i, x, y, z, r, c)
    def over(x0, x1, z0=.44):                                                                         # corda tesa sul carico: guscio convesso di quel che c'e' sotto
        P_ = []
        for i in range(25):
            y = lerp(-.45, .45, i/24); x = lerp(x0, x1, i/24); z = z0
            for bx_, by, bz, r, _ in B_:
                q = 1-((x-bx_)/(r*1.12))**2-((y-by)/r)**2
                if q > 0: z = max(z, bz+r*.78*math.sqrt(q)+.022)
            if abs(x+.85) < .19 or abs(x+.35) < .14: z = max(z, .42+(.36 if x < -.6 else .27) if abs(y) < (.40 if x < -.6 else .31) else z0)
            while len(P_) > 1 and (P_[-1].z-P_[-2].z)*(y-P_[-2].y) <= (z-P_[-2].z)*(P_[-1].y-P_[-2].y): P_.pop()
            P_.append(Vector((x, y, z)))
        return P_
    for x0, x1 in ((-.02, .30), (.36, .10), (.52, .66), (-.35, -.35), (-.88, -.82))[:L3(5, 3, 0)]: cord(mb, over(x0, x1), .017, '#C9AE7C')
    prof = [(-.60, .13), (-.555, .30), (-.50, .43), (-.36, .52), (-.14, .56), (.10, .55)]; 
    _ff_hide(mb, 'sponda', [(y, z) for y, z in prof], -.38, .30, .34, .36, '#8A6448', 170)
    for i, (x, y, z, a, b, h) in enumerate(((.24, .02, .965, .13, .12, .045), (.98, .10, .655, .13, .16, .04), (.44, .20, .80, .10, .07, .03))[:L3(9, 9, 1)]): _ff_dome(mb, ('sopra', i), x, y, a, b, h, 0, z)
    _ff_cap(mb, 'rotolo', [(-.85, -.27, .60), (-.85, .27, .60)], .165, 1., .5); _ff_cap(mb, 'maniglia', [(-1.40, -.30, 1.29), (-1.40, 0, 1.385), (-1.40, .30, 1.29)], .046, 1.)
    _ff_bank(mb, 'palo', 2.74, .05, .52, .42, .20, 20); _ff_bank(mb, 'palo2', 2.95, .30, .55, .30, .12, 50); _ff_dome(mb, ('palo3'), 2.72, 0, .10, .10, .06, 0, .93)
    return mb, bx


# ---- fascio di legna
def late_floe_log_bundle(R):
    """Legna del campo: ceppi storti legati con due giri di cuoio, uno messo di traverso sopra, neve posata e accumulata contro il lato del vento."""
    mb = MB(); T = ((-.25, .115, .125), (.0, .110, .115), (.24, .12, .13), (-.13, .305, .115), (.115, .315, .12), (0, .49, .105))
    for i, (y, z, r) in enumerate(T):
        S = _ff_S('fascio', i); a, b, c, d = S.uniform(-.14, .10), S.uniform(-.10, .14), S.uniform(-.045, .045), S.uniform(-.045, .045); _ff_log(mb, ('f', i), (-.84+a, y+c, z), (.84+b, y+d, z+S.uniform(-.01, .02)), r, r*S.uniform(.78, .95), ('#7E5638', '#94683F', '#6A4730', '#8A6242', '#A0744A', '#765034')[i], seg=L3(6, 3, 1), wob=.26)
    for x in (-.42, .45): [cord(mb, [Vector((x+e+.015*math.sin(q), y, z)) for q, (y, z) in enumerate(((-.40, .10), (-.38, .19), (-.275, .37), (-.10, .585), (.0, .612), (.10, .585), (.265, .39), (.39, .20), (.40, .10), (.25, -.02), (-.25, -.02), (-.40, .10)))], .026, '#A98A5E') for e in ((-.045, .035) if C.lod < 2 else (0,))]
    _ff_log(mb, 'traverso', (-.62, -.52, .10), (.40, -.30, .58), .085, .065, '#8A6242', seg=L3(5, 3, 1), wob=.24); _ff_log(mb, 'terra', (-.55, -.92, .07), (.30, -.62, .075), .08, .07, '#765034', seg=L3(4, 2, 1), wob=.24); _ff_log(mb, 'terra2', (.45, -.74, .06), (.98, -.50, .065), .07, .06, '#A0744A', seg=L3(3, 2, 1))
    _ff_cap(mb, 'ftop', [(-.84, 0, .49), (.84, 0, .49)], .11, .85, .72); _ff_cap(mb, 'fd', [(-.82, .13, .315), (.80, .13, .315)], .115, .7, .6); _ff_cap(mb, 'fs', [(-.80, -.15, .305), (-.25, -.15, .305)], .115, .8, .6); _ff_cap(mb, 'fter', [(-.50, -.90, .07), (.26, -.64, .075)], .076, .8, .7)
    for i, (x, y, a, b, h, rz) in enumerate(((-.35, .46, .72, .32, .24, 4), (.55, .44, .58, .28, .17, -8), (-.98, .06, .26, .38, .15, 0), (.99, .10, .26, .36, .12, 0), (-.05, -.42, .60, .20, .09, 8), (-.42, -.98, .40, .16, .06, 18), (.72, -.72, .34, .16, .06, 20))): _ff_bank(mb, ('fascio', i), x, y, a, b, h, rz)
    return mb, [((-.9, -.32, 0), (.9, .32, .55), 'rot', 0)]


# ---- telaio delle pelli
_ff_old_hide = FLOE_COAST["floe_hide_rack"] if "FLOE_COAST" in globals() and "floe_hide_rack" in FLOE_COAST else ALL["floe_hide_rack"]
def late_floe_hide_rack(R):
    """Telaio delle pelli: quello di prima con i pali calzati di neve, i puntelli affondati, neve sulle traverse e una pelliccia gettata in cima."""
    mb, bx = _ff_old_hide(R); nv = len(mb.v)
    for i, x in enumerate((-1.42, 0, 1.42)):
        _ff_bank(mb, ('hr', i), x+.03, .10, .50, .36, .24, 10*(-1)**i); T = [v for v in mb.v[:nv] if abs(v.x-x) < .14 and abs(v.y) < .12]; z = max(v.z for v in T); T = [v for v in T if v.z > z-.05]; _ff_dome(mb, ('hrt', i), sum(v.x for v in T)/len(T), sum(v.y for v in T)/len(T), .100, .096, .062, 0, z+.004, .025)
    for i, (x, y, a, b, h, rz) in enumerate(((-.72, .24, .74, .34, .20, 0), (.74, .26, .72, .34, .17, 0), (-1.40, .95, .36, .32, .17, 0), (1.40, .95, .36, .32, .17, 0), (-1.42, .56, .34, .50, .11, 0), (1.44, .56, .32, .48, .10, 0), (-.10, -.44, .40, .30, .09, 0), (-1.72, -.12, .34, .26, .12, 30), (1.70, -.10, .36, .26, .12, -30))): _ff_bank(mb, ('hrb', i), x, y, a, b, h, rz)
    _ff_cap(mb, 'hralto', [(-1.60, -.05, 2.17), (0, -.05, 2.18), (1.60, -.05, 2.20)], .062, .9); _ff_cap(mb, 'hrbasso', [(-1.60, -.05, .35), (0, -.05, .36), (1.60, -.05, .38)], .055, .8)
    return mb, bx


# ---- sedute attorno al fuoco; il fuoco sta dal lato -Y
def late_floe_fire_seats_a(R):
    """Seduta di due tronchi affiancati con una pelle stesa di traverso, due ciocchi in piedi e legna spaccata; 1,8 m."""
    mb = MB(); _ff_log(mb, 'sa1', (-.92, -.06, .16), (.70, .0, .17), .205, .185, '#8A6242', seg=L3(7, 3, 1), wob=.18); _ff_log(mb, 'sa2', (-.70, .33, .14), (.78, .27, .15), .170, .150, '#765034', seg=L3(6, 3, 1), wob=.22); _ff_log(mb, 'sa3', (-.98, .16, .36), (-.12, .13, .37), .075, .06, '#A0744A', seg=L3(4, 2, 1), wob=.26)
    prof = [(-.50, .035), (-.34, .055), (-.265, .16), (-.21, .29), (-.05, .385), (.10, .345), (.22, .315), (.34, .315), (.47, .22), (.53, .07), (.68, .04)]
    _ff_hide(mb, 'sa', prof, .16, .58, .42, .60, '#A98660', 420, turn=.16)
    for i, (x, y, r, h) in enumerate(((.90, -.22, .150, .37), (.66, -.50, .125, .25))):
        _ff_log(mb, ('sac', i), (x, y, -.08), (x+.015, y, h), r*1.06, r, '#94683F', seg=L3(3, 2, 1), wob=.16)
    for i, (a, b) in enumerate((((-.86, -.52, .055), (-.40, -.40, .06)), ((-.74, -.36, .06), (-.30, -.54, .10)))): _ff_log(mb, ('sas', i), a, b, .06, .052, ('#A0744A', '#7E5638')[i], seg=L3(3, 2, 1))
    for i, (x, y, a, b, h, rz) in enumerate(((-.25, .58, .80, .28, .17, 3), (.55, .52, .48, .28, .12, -12), (-1.0, .10, .24, .38, .13, 0), (1.02, -.05, .28, .34, .12, 0), (-.62, -.30, .42, .18, .07, 8), (.62, -.52, .36, .26, .07, 0))): _ff_bank(mb, ('sa', i), x, y, a, b, h, rz)
    _ff_cap(mb, 'sa3n', [(-.96, .16, .36), (-.30, .135, .365)], .07, 1., .75); _ff_cap(mb, 'sa1n', [(-.90, -.05, .165), (-.45, -.04, .165)], .20, .8, .42); _ff_cap(mb, 'sa2n', [(-.68, .33, .14), (-.30, .32, .14)], .165, 1., .5)
    return mb, [((-.92, -.25, -.1), (.92, .48, .38), 'rot', 0)]


def late_floe_fire_seats_b(R):
    """Catasta bassa di ceppi, due file incrociate a ventaglio, con una pelliccia chiara gettata da un capo; 1,8 m."""
    mb = MB(); T = ((-.88, -.30, .11, .72, -.24, .11, .125), (-.74, -.02, .115, .86, .0, .12, .130), (-.90, .28, .11, .66, .25, .11, .120), (-.80, -.17, .315, .60, -.11, .32, .110), (-.62, .13, .32, .80, .13, .32, .112), (-.45, -.42, .28, .62, .46, .44, .075))
    for i, (x, y, z, x1, y1, z1, r) in enumerate(T[:5]): _ff_log(mb, ('sb', i), (x, y, z), (x1, y1, z1), r, r*.88, ('#8A6242', '#6A4730', '#A0744A', '#94683F', '#7E5638')[i], seg=L3(6, 3, 1), wob=.24)
    _ff_log(mb, 'sbd', (-.72, -.62, .075), (-.18, -.26, .33), .075, .06, '#A0744A', seg=L3(4, 2, 1), wob=.26); _ff_log(mb, 'sbe', (.10, -.60, .07), (.72, -.50, .075), .075, .066, '#765034', seg=L3(4, 2, 1), wob=.24)
    prof = [(-.62, .035), (-.50, .05), (-.44, .16), (-.36, .26), (-.27, .38), (-.13, .435), (.0, .42), (.13, .435), (.27, .38), (.37, .25), (.45, .13), (.52, .04), (.64, .03)]
    _ff_hide(mb, 'sb', prof, .30, .74, .40, .66, '#C6B79C', 420, turn=-.14)
    for i, (x, y, a, b, h, rz) in enumerate(((-.20, .52, .82, .28, .19, -3), (.62, .50, .46, .26, .13, 10), (-1.0, .02, .24, .44, .15, 0), (.98, .06, .26, .38, .11, 0), (-.50, -.56, .50, .20, .08, 12), (.50, -.60, .50, .20, .07, -6))): _ff_bank(mb, ('sb', i), x, y, a, b, h, rz)
    _ff_cap(mb, 'sb4', [(-.60, .13, .32), (.0, .13, .32)], .112, .9, .7); _ff_cap(mb, 'sb3', [(-.78, -.17, .315), (-.10, -.14, .317)], .11, .9, .7); _ff_cap(mb, 'sb2', [(-.88, .28, .11), (-.40, .27, .11)], .12, .8, .6); _ff_cap(mb, 'sbd', [(-.66, -.58, .10), (-.24, -.30, .30)], .07, .7, .6)
    return mb, [((-.90, -.42, -.1), (.90, .42, .42), 'rot', 0)]


for _ff_n, _ff_f in (("floe_fire_ring", late_floe_fire_ring), ("floe_fish_rack", late_floe_fish_rack), ("floe_travel_sled", late_floe_travel_sled), ("floe_log_bundle", late_floe_log_bundle), ("floe_hide_rack", late_floe_hide_rack), ("floe_fire_seats_a", late_floe_fire_seats_a), ("floe_fire_seats_b", late_floe_fire_seats_b)): LATE[_ff_n] = no_skirt(_ff_f)
