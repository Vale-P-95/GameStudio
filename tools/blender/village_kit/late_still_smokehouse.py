# ---------- Stillmere: l'affumicatoio come nella tavola 05 (edificio a due piani a destra).
# La testata verso chi arriva (-X e fronte) e' un'abside a cinque lati su tutti e due i piani; il ballatoio le gira attorno su mensole curve;
# paglia pettinata lungo la falda che si chiude a cono, gronda sfrangiata, torretta del fumo a lamelle. Porte, solai e scala restano dov'erano.
_SMK_LIME, _SMK_WOOD, _SMK_DARK, _SMK_AQUA = '#E8D6AE', '#A07A50', '#7E5C40', '#3F9C8C'
_SMK_GOLD = ('#D6AE62', '#CDA354', '#E0BE78', '#C2964A')
_SMK_BROWN = ('#A87C40', '#B08446', '#94703C')
_SMK_LEAF = ('#7FA03F', '#9DB64C', '#5F8C3C', '#B0BC58')


def _smk_ring(cl, cr, a, ar, b, n, m=None):
    """Pianta a stadio, giro antiorario visto dall'alto: dritto davanti, capo destro (n lati), dritto dietro, capo sinistro. a, ar = sporto dei due capi, b = mezza profondita'."""
    m = m or n
    return [(cl, -b), (cr, -b)]+[(cr+math.sin(math.pi*i/n)*ar, -math.cos(math.pi*i/n)*b) for i in range(1, n)]+[(cr, b), (cl, b)]+[(cl-math.sin(math.pi*i/m)*a, math.cos(math.pi*i/m)*b) for i in range(1, m)]


def _smk_edges(P):
    """Lati della pianta: attacco, larghezza e gradi, per lavorare sul piano del muro (-Y locale = fuori)."""
    return [(a, b, math.hypot(b[0]-a[0], b[1]-a[1]), math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))) for a, b in zip(P, P[1:]+P[:1])]


def _smk_prism(P, z0, z1):
    """Collisione: la pianta P alzata da z0 a z1, facce verso fuori."""
    n = len(P); return ('mesh', [(*p, z0) for p in P]+[(*p, z1) for p in P], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])


def _smk_plaster(mb, R, w, h, z0, foot):
    """Intonaco del pannello; da lontano una faccia sola."""
    if C.lod < 2: plaster_wall(mb, R, w, h, z0, foot=foot)
    else: sheet(mb, lambda u, v: Vector((w*u, 0, z0+h*v)), 1, 2, PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.2)), lambda u, v: (.1+.3*u, .1+.6*v))


def _smk_win(mb, R, w, h, frame, lit=True):
    """Finestra a quadretti accesa: vetro caldo, piombi sottili, telaio e davanzale."""
    with tint(mb, '#F6BC56'): mb.add([(-w/2, -.02, 0), (w/2, -.02, 0), (w/2, -.02, h), (-w/2, -.02, h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.72, .9, 1.05, 1.], smooth=False)
    with tint(mb, frame):
        for sg in (-1, 1): plank(mb, R, (sg*(w/2+.02), -.06, h/2), (.11, .14, h+.10), long=2)
        plank(mb, R, (0, -.07, h+.03), (w+.24, .17, .12)); plank(mb, R, (0, -.10, -.03), (w+.28, .24, .09))
        if C.lod < 2: plank(mb, R, (0, -.05, h/2), (.055, .06, h), long=2, bev=.006)
    if C.lod < 2:
        with tint(mb, '#7A5836'):
            for q in range(1, 4): quad(mb, [(-w/2, -.035, h*q/4-.014), (w/2, -.035, h*q/4-.014), (w/2, -.035, h*q/4+.014), (-w/2, -.035, h*q/4+.014)], WOODS[0], .8)
            for q in (-1, 1): quad(mb, [(q*w/4-.013, -.034, 0), (q*w/4+.013, -.034, 0), (q*w/4+.013, -.034, h), (q*w/4-.013, -.034, h)], WOODS[0], .8)


def _smk_strand(mb, R, f, u, v, L, w, col, k, lift=.05, ev=.03):
    """Ciocca distesa lungo la falda, dalla parte alta verso la gronda, appena sollevata in punta."""
    p = f(u, v); dn = f(u, v-ev)-p; sd = f(u+.002, v)-f(u-.002, v)
    if dn.length < 1e-5 or sd.length < 1e-6: return
    dn.normalize(); sd.normalize(); n = sd.cross(-dn).normalized(); n = n if n.z > 0 else -n
    lam(mb, p+n*.02, dn+sd*R.gauss(0, .07)+n*(lift+.13*max(0, 1-abs(dn.z))), L, w, hx(col), k, up=n)


def _smk_thatch(mb, R, f, per, T, rows, dens, hem, sd, fall):
    """Paglia spessa e morbida su una falda chiusa f(u, v) (u gira, v = 0 in gronda): pelle mossa a ciocche, mazzetti lungo la pendenza, orlo sfrangiato."""
    nu, nv = max(8, round(per*L3(7.5, 3.0, 1.35))), L3(rows, rows//2+1, 3); o = getattr(mb, 't', None); mb.t = hx('#BDB9B4', .55)
    def comb(u, v): a = 2*math.pi*u; c, s_ = math.cos(a)*per/6.28, math.sin(a)*per/6.28; return .5+.85*n3((c*2.6+sd, s_*2.6, v*1.3), 1.)+.35*n3((c*6+sd, s_*6, v*1.1), 1.)
    def g(u, v): p = f(u, v); return p+Vector((0, 0, (.10*(comb(u % 1, v)-.5)+.04*n3((p.x, p.y, sd), .8))*min(1, v*6+.35)*min(1, (1-v)*5+.2)))
    shade = lambda u, v: lerp(.74, 1.02, min(1, max(0, comb(u % 1, v))))*lerp(.86, 1., min(1, v*5))
    rep = max(2, round(per/2.2)); U = lambda u: tri_wave(u*rep)
    sheet(mb, g, nu, nv, THATCH, shade, lambda u, v: (U(u), .06+.88*tri_wave(v*rows/7.)))
    e = lambda u: .035*math.sin(u*per*1.9+sd)+.03*n3((u*per*2, sd, 0), 1.)
    sheet(mb, lambda u, v: (lambda p, q: Vector((lerp(q.x, p.x, .90+.13*math.sin(math.pi*min(1, v+.15))), lerp(q.y, p.y, .90+.13*math.sin(math.pi*min(1, v+.15))), p.z-T*(1-v)+e(u)*(1-v))) if v < 1 else p)(g(u, 0), f(u, .16)), nu, L3(3, 2, 1), THATCH, lambda u, v: lerp(.42, .86, v), lambda u, v: (U(u), .55+.4*v))
    mb.t = o
    N = L3(dens, dens//7, 0)                                                                 # mazzetti: larghi, chiari, con qualche solco bruno; tono comune per mazzetto
    for i in range(N):
        u, v = R.random(), 1-R.random()**.62*.97; v = max(.05, v); lit = R.random(); col = R.choice(_SMK_GOLD) if lit > .15 else R.choice(_SMK_BROWN); k0 = R.uniform(.74, .84) if lit > .15 else .70; L = min(R.uniform(.42, .95)*L3(1, 1.2, 1.5), v*fall+.10)
        for q in range(L3(6, 4, 2)): _smk_strand(mb, R, f, u+(q-2.5)*.038/per*L3(1, 2, 4)+R.gauss(0, .012)/per, min(.985, v+R.uniform(-.05, .05)), L*R.uniform(.7, 1.15), L3(.017, .034, .075), col, k0*R.uniform(.92, 1.08), .03)
    for i in range(L3(hem, hem//4, hem//9)):                                                      # gronda: ciocche che pendono, lunghe diverse
        u = R.random(); p = f(u, 0); q = f(u, .1); o_ = Vector((p.x-q.x, p.y-q.y, 0)); o_ = o_.normalized() if o_.length > 1e-5 else Vector((1, 0, 0)); z = R.uniform(0, 1)**.7
        a = Vector((p.x, p.y, p.z-T*z*.92+.02))-o_*(.03+.05*z); sag_ = .5+.7*max(0, n3((u*per*1.3, sd, 3), 1.))
        lam(mb, a, o_*R.uniform(.5, 1.1)-Vector((0, 0, 1))+Vector((-o_.y, o_.x, 0))*R.gauss(0, .16), R.uniform(.09, .20)*(sag_+.45)*L3(1, 1.1, 1.3), L3(.024, .050, .070), hx(R.choice(_SMK_GOLD+_SMK_BROWN[:1])), R.uniform(.62, .86)*lerp(1, .66, z)*L3(1, .95, .72), up=o_)


def _smk_roof(mb, R, cl, cr, r, ze, zr, T=.36):
    """Falda unica a stadio: i due capi si chiudono a cono, il colmo e' tondo e fasciato."""
    E_ = _smk_ring(cl, cr, r, r, r, 18); E_ = E_+E_[:1]; ln = [0]
    for a, b in zip(E_, E_[1:]): ln.append(ln[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    per = ln[-1]; k0, k1 = cl+.30, cr+.95
    def f(u, v):
        s_ = (u % 1)*per if u != 1 else per; i = next((i for i in range(1, len(ln)) if s_ <= ln[i]+1e-6), len(ln)-1); t = (s_-ln[i-1])/max(1e-6, ln[i]-ln[i-1]); x, y = lerp(E_[i-1][0], E_[i][0], t), lerp(E_[i-1][1], E_[i][1], t)
        X = min(max(x, k0), k1); q = v+.115*math.sin(math.pi*v); return Vector((lerp(x, X, v), y*(1-v), lerp(ze, zr, q)+.13*((X-(k0+k1)/2)/(k1-k0)*2)**2*v+.04*math.sin(u*per*.9)*(1-v)))
    _smk_thatch(mb, R, f, per, T, 14, 1450, 1000, 3., 3.7)
    # fascia di colmo: secondo strato corto, orlo a punte, due giri di pertiche legate
    v0 = lambda u: .745+.035*tri_wave(u*26)+.012*math.sin(u*41); cap = lambda u, v: (lambda p: p+Vector((0, 0, .085+.035*math.sin(math.pi*v))))(f(u, lerp(v0(u), 1, v)))
    mb.t, o = hx('#C6C0B6', .55), getattr(mb, 't', None); n = L3(104, 52, 26)
    sheet(mb, cap, n, L3(4, 3, 1), THATCH, lambda u, v: lerp(.92, 1.06, v)+.10*n3((u*60, v*2, 1), 1.), lambda u, v: (tri_wave(u*9), .1+.8*v)); sheet(mb, lambda u, v: lerp(1, 0, 1-v)*cap(u, 0)+(1-v)*(f(u, v0(u)-.01)-Vector((0, 0, .03))), n, 1, THATCH, .48, lambda u, v: (tri_wave(u*9), .5+.2*v)); mb.t = o
    for i in range(L3(620, 110, 0)):
        u = R.random(); _smk_strand(mb, R, cap, u, R.uniform(.02, .75) if i % 3 else R.uniform(.05, .16), R.uniform(.22, .46), L3(.017, .036, .08), R.choice(_SMK_GOLD), R.uniform(.62, .86), .05, .04)
    if C.lod < 2:
        for h in (.22, .52): cord(mb, [cap(i/L3(70, 36, 1), h)+Vector((0, 0, .035)) for i in range(L3(71, 37, 2))], .022, '#8A6238')
        for i in range(L3(52, 26, 0)):
            u = i/L3(52, 26, 1); cord(mb, [cap(u, .22)+Vector((0, 0, .04)), cap(u+(.5/52 if i % 2 else -.5/52)*2, .52)+Vector((0, 0, .04))], .015, '#94703E')
    with tint(mb, MA_STRAW, False):                                                              # ciuffo legato al capo lontano
        for a, h in ((-16, .75), (14, .62)):
            with put(mb, k1-.05, 0, zr+.12, 0, a, 28): lathe(mb, [(.17, -.2, .7), (.15, .1, .95), (.09, .30, .8), (.13, h*.75, 1.05), (.03, h, 1.)], THATCH, n=L3(9, 6, 4), wob=.2)
    return f


def _smk_tower(mb, R, x, y, z0, z1, zt):
    """Torretta del fumo: gabbia di lamelle inclinate che sporgono agli angoli, cappello di paglia a punta con la gronda sfrangiata."""
    with put(mb, x, y, 0, 6):
        with tint(mb, '#5C4430'):
            for sx in (-1, 1):
                for sy in (-1, 1): log(mb, R, (sx*.50, sy*.50, z0), (sx*.40, sy*.40, z1+.12), .07, wob=.08, seg=2)
        for sg in range(4):
            with put(mb, 0, 0, 0, 90*sg): quad(mb, [(-.42, -.42, z0), (.42, -.42, z0), (.34, -.34, z1), (-.34, -.34, z1)], DARK, .7)
        n = L3(11, 11, 6)
        for k in range(n):
            t = k/(n-1); z = lerp(z0+.10, z1-.06, t); h = lerp(.60, .47, t)
            with tint(mb, ('#A67C4C', '#8E6A42', '#B58C58', '#7E5C3A')[(k*3) % 4]):
                for q in range(4):
                    with put(mb, 0, 0, z+(.03 if q % 2 else 0)+R.uniform(-.012, .012), 90*q+R.gauss(0, 1.2)): plank(mb, R, (R.uniform(-.03, .03), -h-.03, 0), (2*h+.30+R.uniform(-.05, .08), L3(.23, .23, .30), .055), Matrix.Rotation(math.radians(36), 4, 'X') @ Matrix.Rotation(R.gauss(0, .014), 4, 'Y'))
        g = lambda u, v: Vector((math.cos(6.2832*u), math.sin(6.2832*u), 0))*(.02+.92*(1-v)**1.12)*(1+.03*math.sin(6.2832*u*4))+Vector((0, 0, z1+.02+(zt-z1-.02)*v))
        _smk_thatch(mb, R, g, 5.8, .15, 6, 170, 190, 8., 1.4)
        if C.lod < 2:
            for h in (.40, .66): cord(mb, [g(i/16, h)+Vector((0, 0, .06)) for i in range(17)], .018, '#8A6238')
        with tint(mb, MA_STRAW, False): lathe(mb, [(.14, zt-.24, .8), (.10, zt-.08, 1.), (.05, zt, .9), (.075, zt+.09, 1.1), (0, zt+.17, 1.)], THATCH, n=L3(8, 6, 4))


def _smk_fish(mb, R, x, y, z, l, rz):
    """Pesce appeso per la bocca: corpo affusolato argento-azzurro, pancia chiara, dorso scuro, coda forcuta in basso."""
    n = L3(8, 6, 4); prof = ((0, .006), (.06, .030), (.16, .062), (.32, .088), (.50, .084), (.68, .058), (.84, .028), (.90, .020))
    c0, c1, c2 = hx('#5C7E9C'), hx(R.choice(('#9DBBD0', '#A9C4D4', '#8FB0CA'))), hx('#E4E8E2'); o = getattr(mb, 't', None); mb.t = None; vs, cs = [], []; s_ = l/.80
    if C.lod < 2: mb.t = None; cord(mb, [Vector((x, y, z+.02)), Vector((x, y, z+.13))], .010, '#6E5038')
    with put(mb, x, y, z, rz, R.gauss(0, 3), R.gauss(0, 3)):
        mb.t = None
        for t, w in prof:
            for q in range(n): h = 2*math.pi*q/n; a = math.cos(h); vs.append((a*w*s_, math.sin(h)*w*.5*s_, -t*l)); m = [lerp(p_, q_, min(1, abs(a)*1.1)) for p_, q_ in zip(c1, c0 if a > 0 else c2)]; cs.append(tuple(k*(.8 if t < .1 else 1.) for k in m))
        mb.add(vs, [(j*n+q, j*n+(q+1) % n, (j+1)*n+(q+1) % n, (j+1)*n+q)[::-1] for j in range(len(prof)-1) for q in range(n)], [uv(PLASTER, .3+.02*q, .3+.02*j) for j in range(len(prof)) for q in range(n)], cs)
        for T_ in (((0, 0, -.86*l), (.10*s_, 0, -1.04*l), (0, 0, -.96*l), (-.10*s_, 0, -1.04*l)), ((.075*s_, 0, -.30*l), (.15*s_, 0, -.44*l), (.07*s_, 0, -.50*l))): mb.add([Vector(q) for q in T_], [tuple(range(len(T_))), tuple(range(len(T_)))[::-1]], [uv(PLASTER, .5, .5)]*len(T_), [tuple(k*.95 for k in c0)]*len(T_), smooth=False)
    mb.t = o


def _smk_fishrow(mb, R, a, b, k, l, up):
    """Pertica con i pesci in fila, legata con due corde alle travi del ballatoio (quota up)."""
    a, b = Vector(a), Vector(b); rz = math.degrees(math.atan2(b.y-a.y, b.x-a.x)); d = (b-a).normalized()
    with tint(mb, _SMK_DARK): log(mb, R, a-d*.16, b+d*.16, .042, wob=.12)
    for t in (.06, .94): p = a.lerp(b, t); cord(mb, [p-Vector((0, 0, .04)), Vector((p.x, p.y, up))], .020)
    k = L3(k, k, max(3, k-3))
    for i in range(k): p = a.lerp(b, (i+.5)/k); _smk_fish(mb, R, p.x, p.y, p.z-.13, l*R.uniform(.86, 1.08)*L3(1, 1, 1.1), rz+R.gauss(0, 13))


def _smk_leaves(mb, R, x, y, z, rx, ry, h, k, bloom=None):
    """Verde da vaso: foglie lunghe a ventaglio che ricadono sul bordo, qualche fiore."""
    for i in range(L3(k, k//3, k//8)):
        p = Vector((x+R.uniform(-rx, rx), y+R.uniform(-ry, ry), z)); a = R.uniform(0, 6.283); e = R.uniform(.25, 1.5) if i % 3 else R.uniform(1.4, 2.6)
        lam(mb, p, Vector((math.cos(a), math.sin(a), e)), h*R.uniform(.55, 1.1), L3(.042, .075, .14), hx(R.choice(_SMK_LEAF)), R.uniform(.62, .95))
    if bloom and C.lod < 2:
        for i in range(L3(7, 3, 0)): p = Vector((x+R.uniform(-rx, rx), y+R.uniform(-ry, ry)*1.2, z+h*R.uniform(.55, .95))); a = R.uniform(0, 3); lam_disc(mb, p, Vector((math.cos(a), math.sin(a), .3))*.045, Vector((-math.sin(a), math.cos(a), .5))*.045, bloom, 5)


def _smk_planter(mb, R, w, bloom):
    """Fioriera di assi lungo il parapetto, terra e verde fitto."""
    with tint(mb, '#96693F'):
        for sg in (-1, 1): plank(mb, R, (0, sg*.15, .17), (w, .035, .30)); plank(mb, R, (sg*w/2, 0, .17), (.04, .32, .33), long=1)
    with tint(mb, '#4A3626'): quad(mb, [(-w/2, -.14, .28), (w/2, -.14, .28), (w/2, .14, .28), (-w/2, .14, .28)], PLASTER, .7)
    _smk_leaves(mb, R, 0, 0, .27, w*.44, .11, .56, 84, bloom)


def _smk_slab(mb, R, x0, x1, y0, y1, F):
    """Piano di sotto: assi calde di traverso, teste sfalsate, trave di bordo e correnti."""
    n = L3(27, 21, 11); w = [R.uniform(.75, 1.25) for _ in range(n)]; s_ = (y1-y0)/sum(w); y = y0
    for q in w:
        q *= s_; e0, e1 = R.uniform(-.10, .06), R.uniform(-.06, .10)
        with tint(mb, R.choice((BOAT, BOAT, '#A98A62', '#C09C70', '#96764F'))): plank(mb, R, ((x0+x1+e0+e1)/2, y+q/2, F-.037+R.uniform(-.012, .006)), (x1-x0+e1-e0, q-R.uniform(.012, .026), .075), Matrix.Rotation(R.gauss(0, .009), 4, 'Z'))
        y += q
    with tint(mb, BOAT2):
        for y in (y0+.24, (y0+y1)/2, y1-.28): log(mb, R, (x0-.22, y, F-.24), (x1+.22, y, F-.24), .135, .12, wob=.12)
        for x in (x0+.28, 0, x1-.28): log(mb, R, (x, y0-.12, F-.17), (x, y1+.10, F-.17), .09, .085, wob=.10)


def _smk_bracket(mb, R, a, b, z0, z1, r=.095):
    """Mensola curva: parte dal muro in a, si apre ad arco e regge il bordo in b."""
    k = L3(5, 3, 1); P_ = [Vector((lerp(a[0], b[0], 1-math.cos(math.pi/2*t)), lerp(a[1], b[1], 1-math.cos(math.pi/2*t)), lerp(z0, z1, math.sin(math.pi/2*t)))) for t in (i/k for i in range(k+1))]
    for i, (p, q) in enumerate(zip(P_, P_[1:])): d = (q-p).normalized()*.03; log(mb, R, p-d, q+d, r, r*.96, wob=.06, seg=1, ends=(i == 0, i == k-1))


def marsh_smokehouse(R):
    """L'affumicatoio della tavola: abside a cinque lati su due piani, ballatoio che le gira attorno, paglia a cono, torretta del fumo, pesci in fila e porte rosse."""
    global BOAT, BOAT2
    keep = BOAT, BOAT2; BOAT, BOAT2 = '#B39064', '#8C6A48'
    try: return _smk_house(R)
    finally: BOAT, BOAT2 = keep


def _smk_house(R):
    mb = MB(); F, F2, H = 1.2, 4.1, 2.50; r, rb, ra, cl, cr = 2.35, 3.75, 3.42, -1.15, 1.5; x0, x1, y0, y1 = -4.6, 5.0, -4.4, 3.0; xs, ys = (-4.2, -2.1, 0, 2.1, 4.6), (-4.0, -1.4, .8, 2.6)
    legs(mb, R, xs, ys, F, .17); _smk_slab(mb, R, x0, x1, y0, y1, F); top = F2+H
    # ---- piano di sotto: magazzino, abside a sinistra e testata dritta a destra
    q_ = 1.95; G = [(-1.5, -q_), (1.9, -q_), (1.9, q_), (-1.5, q_)]+[(-1.5-math.sin(math.pi*i/5)*q_, math.cos(math.pi*i/5)*q_) for i in range(1, 5)]; h1 = F2-F-.10
    for i, (a, b, w, rz) in enumerate(_smk_edges(G)):
        with put(mb, a[0], a[1], 0, rz):
            with tint(mb, _SMK_LIME): _smk_plaster(mb, R, w, h1, F, .72)
            with tint(mb, _SMK_WOOD): beam(mb, R, (-.05, F+.08), (w+.05, F+.08), .20, .17); beam(mb, R, (-.05, F+h1-.10), (w+.05, F+h1-.10), .20, .17); beam(mb, R, (0, F), (0, F+h1), .26, .22)
            if i == 0:
                with put(mb, 1.15, -.04, F): door(mb, R, .92, 1.88, arch=False, col='#E2582A', stones=False, step=False)
                with tint(mb, '#A8763C'): beam(mb, R, (.52, F+2.02), (1.78, F+2.02), .15, .22)
                with tint(mb, '#DCC08C'): plank(mb, R, (1.15, -.10, F+2.40), (1.18, .06, .56))       # insegna del pesce sopra la porta
                with tint(mb, '#A8763C'): [plank(mb, R, (1.15, -.13, F+2.40+s_*.29), (1.30, .10, .07)) for s_ in (-1, 1)]; [plank(mb, R, (1.15+s_*.61, -.13, F+2.40), (.07, .10, .60), long=2) for s_ in (-1, 1)]
                with put(mb, 1.10, -.15, F+2.40, 0, 0, 0, 1.0): fish_sign(mb, R, '#8E5630')
                with put(mb, 2.72, -.05, F+.92): _smk_win(mb, R, .62, .78, _SMK_WOOD)
                with put(mb, 1.95, 0, 0), tint(mb, '#D8C6A0'): stone_field(mb, R, 0, 1.35, F+.16, F+.52, .07, row=(.16, .20), wd=(.22, .42), top_jag=.12)
            elif i in (2,) or i == 1: 
                with put(mb, w/2, -.05, F+.92): _smk_win(mb, R, .66, .78, _SMK_WOOD)
            elif i == 6:
                with put(mb, w/2, -.05, F+.95): _smk_win(mb, R, .52, .74, _SMK_WOOD)
            elif i in (5, 7) and C.lod < 2:                                                         # intonaco caduto in basso: conci chiari a gruppo
                with tint(mb, '#D8C6A0'): stone_field(mb, R, w*.18, w*.80, F+.18, F+.62, .06, row=(.16, .22), wd=(.22, .40), top_jag=.14)
    # ---- piano di sopra: abitazione, tutta a pannelli con le finestre accese in fila
    O = _smk_ring(cl, cr, r, r, r, 5); lamps = []
    for i, (a, b, w, rz) in enumerate(_smk_edges(O)):
        with put(mb, a[0], a[1], 0, rz):
            with tint(mb, _SMK_LIME): _smk_plaster(mb, R, w, H, F2, .80)
            with tint(mb, _SMK_WOOD): beam(mb, R, (-.05, F2+.10), (w+.05, F2+.10), .20, .16)
            with tint(mb, _SMK_AQUA):
                beam(mb, R, (0, F2+.05), (0, top-.2), .21, .24); beam(mb, R, (-.07, top-.36), (w+.07, top-.36), .25, .26)
                if C.lod < 2: beam(mb, R, (-.09, top-.20), (w+.09, top-.20), .07, .36)               # cornice
            if i == 0:
                with put(mb, 1.8, -.05, F2): door(mb, R, .92, 1.80, arch=False, col='#E2582A', stones=False, step=False)
                with tint(mb, _SMK_AQUA): beam(mb, R, (1.18, F2+.05), (1.18, top-.5), .17, .17)
                with put(mb, .62, -.05, F2+.82): _smk_win(mb, R, .70, .94, '#B08A54')
            elif w > 2:
                for x_ in (.62, 1.95):
                    with put(mb, x_, -.05, F2+.82): _smk_win(mb, R, .70, .94, '#B08A54')
            else:
                with put(mb, w/2, -.05, F2+.82): _smk_win(mb, R, .70, .94, '#B08A54')
    # ---- solaio e ballatoio di assi a raggio, bordo doppio, travetti
    k = L3(15, 9, 4)
    for q in range(k):
        y_ = lerp(-r, r, (q+.5)/k); e_ = math.sqrt(max(0, r*r-min(abs(y_)+r/k, r)**2))+.08
        with tint(mb, R.choice((BOAT, '#A98A62', '#96764F'))): plank(mb, R, ((cl+cr)/2, y_, F2-.05), (cr-cl+2*e_, 2*r/k-.015, .07), long=0)
    nb = L3(12, 9, 7); B_ = _smk_ring(cl, cr, ra, rb, rb, nb); I_ = _smk_ring(cl, cr, r*.95, r*.95, r*.95, nb)
    with tint(mb, BOAT2): [log(mb, R, (x_, -r, F2-.15), (x_, r, F2-.15), .09, wob=.1) for x_ in (-2.2, -.2, 2.2)]
    N = len(B_); lad = lambda x, y: abs(x-3.9) < .42 and y < -2.2                                     # vano della scala a pioli
    for j in range(N):
        c, d, a, b = B_[j], B_[(j+1) % N], I_[j], I_[(j+1) % N]; w = math.hypot(d[0]-c[0], d[1]-c[1]); k = max(1, round(w/L3(.27, .42, .9)))
        for q in range(k):
            t0, t1 = (q+.03)/k, (q+.97)/k; e = R.uniform(-.012, .006); o_ = R.uniform(0, .05); P4 = [(lerp(c[0], d[0], t), lerp(c[1], d[1], t)) for t in (t0, t1)]+[(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for t in (t1, t0)]; m0 = (P4[0][0]+P4[1][0])/2, (P4[0][1]+P4[1][1])/2
            if lad(*m0): P4 = [(lerp(p[0], s_[0], .30), lerp(p[1], s_[1], .30)) for p, s_ in ((P4[0], P4[3]), (P4[1], P4[2]))]+P4[2:]
            else: P4 = [(p[0]*(1+o_/4), p[1]*(1+o_/4)) for p in P4[:2]]+P4[2:]
            V = [Vector((*p, F2+e)) for p in P4]; dn = Vector((0, 0, .08)); r_ = R.choice(W_PAINT[:2]); us = [uv(r_, *z_) for z_ in ((.05, .1), (.05, .9), (.6, .9), (.6, .1))]
            with tint(mb, R.choice((BOAT, BOAT, '#A98A62', '#96764F', '#B99A70'))): mb.add(V+[p-dn for p in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], us+us, [1.]*4+[.6]*4, smooth=False)
        with tint(mb, BOAT2):
            log(mb, R, (c[0]*.985, c[1]*.985, F2-.19), (d[0]*.985, d[1]*.985, F2-.19), .125, wob=.07, seg=1 if w < 1.5 else None)
            if C.lod < 2: log(mb, R, (a[0], a[1], F2-.20), (c[0]*.97, c[1]*.97, F2-.20), .075, wob=.10, seg=1)
    # parapetto sottile: corrente tondo, filo a mezza altezza, colonnine; aperto davanti alla scala
    with tint(mb, '#A57E52'):
        for j in range(N):
            c, d = [Vector((p[0]*.985, p[1]*.985, F2)) for p in (B_[j], B_[(j+1) % N])]; w = (d-c).length; n = max(1, round(w/1.15)); U = Vector((0, 0, 1))
            if lad(*((c+d)/2)[:2]): log(mb, R, c-U*.05, c+U*1.02, .05, wob=.08, seg=1); continue
            log(mb, R, c+U*.98, d+U*.98, .050, wob=.08, seg=max(1, round(w/1.2))); log(mb, R, c+U*.50, d+U*.50, .026, wob=.08, seg=max(1, round(w/1.2)))
            for i in range(n): p = c.lerp(d, i/n); log(mb, R, p-U*.05, p+U*1.05, .052, wob=.08, seg=1)
            if C.lod == 0: [log(mb, R, c.lerp(d, (i+.5)/(2*n)), c.lerp(d, (i+.5)/(2*n))+U*.95, .022, wob=.08, seg=1, ends=(0, 0)) for i in range(2*n)]
    # mensole curve sotto il ballatoio, e pali solo sul retro e al capo della scala
    with tint(mb, _SMK_DARK):
        cut = lambda a, m: (lambda t: (cl+math.cos(t)*ra*m, math.sin(t)*rb*m))(math.radians(a))
        for p, a in zip(G[4:], (126+18, 162, 198, 216)): _smk_bracket(mb, R, p, cut(a, .93), F+1.55, F2-.27)
        for x_ in (-1.5, .35, 1.9): _smk_bracket(mb, R, (x_, -q_), (x_+(-.1 if x_ < 0 else .0), -rb*.93), F+1.60, F2-.27)
        for x_ in (-1.5, 1.9): _smk_bracket(mb, R, (x_, q_), (x_, rb*.78), F+1.60, F2-.27)
        for x, y in ((cr+2.55, -2.45), (cr+3.45, .1), (cr+2.3, 2.6), (-1.4, rb-.9), (xs[0]+1.1, 2.3)): log(mb, R, (x+R.uniform(-.06, .06), y, F-.1), (x, y, F2-.2), .13, .12, wob=.16); wrap(mb, x, y, F2-.45, .15, 3)
    # ---- tetto e torretta
    zr = top+2.30; ov = .58; _smk_roof(mb, R, cl, cr, r+ov, top+.20, zr, .32)
    W_ = _smk_ring(cl, cr, r-.05, r-.05, r-.05, 9); S_ = _smk_ring(cl, cr, r+ov-.20, r+ov-.20, r+ov-.20, 9); n = len(W_)      # sottotetto
    with tint(mb, '#7A5636'): mb.add([(*p, top+.10) for p in W_]+[(*p, top-.06) for p in S_], [(n+i, i, (i+1) % n, n+(i+1) % n) for i in range(n)], [uv(W_PAINT[1], tri_wave(i*.31), .1+.8*(i >= n)) for i in ((j % n)+(n if j >= n else 0) for j in range(2*n))], [.6]*n+[.8]*n)
    _smk_tower(mb, R, -1.0, 0, zr-.62, zr+1.36, zr+2.38)
    # ---- pesci, insegna sul braccio, lanterne, verde e roba di lavoro
    up = F2-.24; _smk_fishrow(mb, R, (-2.95, -2.22, F+2.42), (-1.05, -2.62, F+2.42), 9, .86, up); _smk_fishrow(mb, R, (-2.80, -1.95, F+2.16), (-1.35, -2.24, F+2.16), 6, .74, up); _smk_fishrow(mb, R, (-3.92, -.10, F+2.42), (-3.52, -1.42, F+2.42), 6, .80, up)
    c = Vector((*[p*.985 for p in cut(207, 1.)], F2))
    with put(mb, *c):
        with tint(mb, _SMK_DARK): log(mb, R, (0, 0, -.25), (0, 0, 2.05), .075, wob=.10); log(mb, R, (.28, 0, 1.86), (-1.52, 0, 1.94), .058, wob=.08); log(mb, R, (0, 0, 1.38), (-.52, 0, 1.88), .040, wob=.08, seg=1)
        for x_ in (-.50, -1.12): log_iron(mb, R, (x_, 0, 1.90), (x_, 0, 1.50))
        with put(mb, -.84, 0, 1.34, 180, 0, 0, 1.45): fish_sign(mb, R, '#DDB070')
        if C.lod < 2:
            with tint(mb, '#5E3E26'):
                for sy in (-1, 1): plank(mb, R, (-1.18, sy*.05, 1.40), (.06, .014, .06)); plank(mb, R, (-1.04, sy*.05, 1.34), (.035, .014, .30), long=2)
    for x, y, z in ((-.05, -r-.40, F2+1.62), (cl-1.62, -2.1, F2+1.55), (.42, -2.36, F+2.12), (-3.55, -1.3, F+1.72)): lantern(mb, R, x, y, z)
    ladder(mb, R, (3.9, -3.2, F), (3.9, -2.55, F2+.85), .55); ladder(mb, R, (2.9, y0-.42, -.9), (2.9, y0-.10, F+.35), .5)
    goods(mb, R, F+.01, (('barrel', -4.1, -3.0), ('barrel', -3.5, -3.6), ('barrel', -4.2, -3.7), ('crate', 1.7, -2.6), ('barrel', 2.4, -2.5), ('trap', 3.2, -3.7), ('trap', 4.4, -3.8), ('basket', 1.1, -3.0), ('basket', -2.6, -3.6), ('rope', .2, -3.6), ('trap', 2.8, -1.2), ('crate', 3.6, .6), ('barrel', 2.8, 1.6), ('barrel', -3.0, -1.75), ('crate', -3.9, -1.9), ('basket', -2.35, -2.05)))
    hang = ((195, .95, '#E2B04C'), (222, 1.0, '#D9728A'), (246, 1.05, None), (168, .95, '#E2B04C'), (140, .9, None))
    for a, w, bl in hang:
        p = cut(a, .90); t = math.radians(a)
        with put(mb, p[0], p[1], F2, math.degrees(math.atan2(math.cos(t)*rb, -math.sin(t)*ra))): _smk_planter(mb, R, w, bl)
    for x_, bl in ((-.45, '#E2B04C'), (2.15, '#D9728A')):
        with put(mb, x_, -rb*.90, F2): _smk_planter(mb, R, 1.1, bl)
    for x, y, h in ((-2.32, -2.42, .56), (-3.62, -.05, .60), (1.75, -2.68, .62), (3.2, -2.05, .5)):    # mezze botti col verde contro il muro
        with put(mb, x, y, F2): barrel(mb, R, .26, h, '#4A3626')
        _smk_leaves(mb, R, x, y, F2+h*.86, .17, .17, .62, 60)
    draped(mb, R, 2.55, -rb*.905, F2+.98, .6, .6, '#5E9384', '#D9D0A8'); hung_net(mb, R, 1.2, 2.5, y0+.05, F-.05, 1.0, 1.)
    reeds(mb, R, [(R.choice((R.uniform(-5.2, -4.5), R.uniform(4.9, 5.6))), R.uniform(-4., 3.)) for _ in range(20)]+[(R.uniform(-4, 4.5), 3.2+R.uniform(0, .5)) for _ in range(10)], 1.5)
    # ---- collisioni: stessi solai e muri, con i capi curvi al posto degli spigoli. Il capo della scala resta com'era.
    half = lambda P, x: [p for p in P if p[0] <= x+1e-6]
    Bc = _smk_ring(cl, cr, ra, rb, rb, 8); L_ = [(cl, -rb), (cr, -rb), (cr, rb), (cl, rb)]+[(cl-math.sin(math.pi*i/8)*ra, math.cos(math.pi*i/8)*rb) for i in range(1, 8)]; Oc = [(cl, -r), (cr, -r), (cr, r), (cl, r)]+[(cl-math.sin(math.pi*i/5)*r, math.cos(math.pi*i/5)*r) for i in range(1, 5)]
    arc = L_[3:]+L_[:2]; rails = [_smk_prism([a, b, (b[0]*.965, b[1]*.965), (a[0]*.965, a[1]*.965)], F2, F2+1.) for a, b in zip(arc, arc[1:])]
    return mb, [((x0, y0, F-.3), (x1, y1, F)), _smk_prism(G, F, F2-.02), _smk_prism(Oc, F2, top+.6), ((cr, -r*.82, F2), (cr+r*.75, r*.82, top+.4)), _smk_prism(L_, F2-.25, F2), ((cr, -rb*.86, F2-.25), (cr+rb*.6, rb*.86, F2)), ((cr+rb*.6, -rb*.62, F2-.25), (cr+rb*.92, rb*.62, F2))]+rails+leg_boxes(xs, ys, F)


LATE["marsh_smokehouse"] = marsh_smokehouse
