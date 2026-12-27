# Cedar Deep, la portineria della tavola 117: casa del custode addossata a un cedro gigante, due tetti a falde rosse, porta a sesto acuto accesa.
# Prefisso _cl_ per gli attrezzi, usati anche dalla torre (late_cedar_tower.py) e dalla conca (late_cedar_hollow.py).
# Ogni gruppo prende un seme proprio, cosi' i tre LOD hanno la stessa sagoma.
CL_ROOF = ('#A8452E', '#B8523A', '#96392A', '#C05F40', '#8A3426', '#AE4E34', '#7E4A34')               # scandole rosse della tavola
CL_WALL = ('#CC8450', '#BC7444', '#DA9258', '#B0693E', '#D08C56')                                    # assi rosso miele
CL_BEAM, CL_TRIM, CL_GOLD, CL_FLOOR = '#A85636', '#C8783E', '#E2A24E', ('#A87850', '#B8875A', '#97693F', '#AE7C4C')


def _cl_sub(R): return random.Random(R.randrange(1 << 30))


_cl_plain_lean = lean
def lean(mb):
    """Chi ha una stanza in cui si entra (mb.room) tiene anche cio' che da fuori non si vede: le facce sepolte le toglie relod.py."""
    return 0 if getattr(mb, 'room', False) else _cl_plain_lean(mb)


@contextmanager
def _cl_red():
    """Dentro il blocco curved_roof usa le scandole rosse."""
    global ROOF_CD
    old, ROOF_CD = ROOF_CD, CL_ROOF
    try: yield
    finally: ROOF_CD = old


def _cl_face(a, b, a1, b1, z0, z1, tip=.55, p=1.7, sg=0.):
    """Falda f(u, v) di un tetto a padiglione: spigolo di gronda a -> b, spigolo alto a1 -> b1 (piante). Concava, angoli di gronda girati all'insu'."""
    a, b, a1, b1 = (Vector((*q, 0)) for q in (a, b, a1, b1))
    def f(u, v):
        k = abs(2*u-1); e = max(0, 1-v/.30); lo, hi = a.lerp(b, u), a1.lerp(b1, u); o = (lo-hi).normalized()
        return lo.lerp(hi, v)+o*(tip*.35*k**4*(1-v)**2)+Vector((0, 0, lerp(z0, z1, .35*v+.65*v**p)+tip*k**3.2*(1-v)**2.2+.10*e*e+sg))
    return f


def _cl_ring(n, r, a0=0., cx=0., cy=0.):
    """Vertici di un poligono di n lati con apotema r; il primo lato guarda -Y."""
    q = r/math.cos(math.pi/n); return [(cx+q*math.cos(math.radians(-90+a0)+2*math.pi*(i-.5)/n), cy+q*math.sin(math.radians(-90+a0)+2*math.pi*(i-.5)/n)) for i in range(n+1)]


def _cl_rect(hx_, y0, y1): return [(-hx_, y0), (hx_, y0), (hx_, y1), (-hx_, y1), (-hx_, y0)]


def _cl_tier(mb, R, lo, hi, z0, z1, rows=4, wide=.34, tip=.55, moss=.8, rafters=5, skip=(), beam=.13, drop=.20):
    """Un tetto intero: una falda per lato, costoloni sugli spigoli con la punta che si arriccia, trave di gronda sotto."""
    n = len(lo)-1; up = Vector((0, 0, 1)); F = [_cl_face(lo[i], lo[i+1], hi[i], hi[i+1], z0, z1, tip, sg=.013*i) for i in range(n)]
    for i, f in enumerate(F):
        if i in skip: continue
        with _cl_red(): curved_roof(mb, _cl_sub(R), f, rows, wide, .075, .62, moss, rafters)
        with tint(mb, CL_BEAM):
            m = L3(6, 4, 2); P = [f(.02+.96*j/m, .045)-up*drop for j in range(m+1)]
            for a, b in zip(P, P[1:]): log(mb, R, a, b, beam, wob=.08, seg=1, ends=(0, 0))
    for i in range(n):
        if i in skip or (i-1) % n in skip: continue
        f = F[i]; J = L3(9, 6, 4); E = [f(0, .985*(1-j/J))+up*.12 for j in range(J+1)]; e = E[-1]; o = Vector((e.x-E[0].x, e.y-E[0].y, 0)).normalized(); k = .30*tip/.55
        _plain_root(mb, _cl_sub(R), E+[e+o*k*1.0+up*k*.55, e+o*k*1.25+up*k*1.35, e+o*k*.65+up*k*1.75], .135, .075, CL_BEAM, .10)
        W_ = _cl_sub(R)
        for t in (.25, .55, .8):
            if W_.random() < moss*.75: p = f(0, 1-t); cushion(mb, W_, p+up*.20, W_.uniform(.12, .22), W_.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
    return F


def _cl_wall(mb, seed, a, b, z0, z1, gaps=(), w=.30, t=.12, cols=CL_WALL, top=None):
    """Parete d'assi piene, vista da fuori e da dentro. a -> b in pianta, il fuori e' alla destra di chi va da a a b.
    gaps = (s0, s1, z0, z1 | funzione(s)) lungo la parete: porta o finestra. top(s) = quota della testa, se non e' dritta."""
    R = random.Random(seed); a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b-a).length; n = max(1, round(L/L3(w, w, w*1.6))); rz = math.degrees(math.atan2(b.y-a.y, b.x-a.x))
    E = sorted({round(q, 4) for q in [L*(i+(R.uniform(-.14, .14) if 0 < i < n else 0))/n for i in range(n+1)]+[q for g in gaps for q in g[:2]]+[lerp(g[0], g[1], j/L3(8, 6, 4)) for g in gaps if callable(g[3]) for j in range(L3(8, 6, 4)+1)]}); E = [q for i, q in enumerate(E) if i == 0 or q-E[i-1] > .015]
    with put(mb, a.x, a.y, 0, rz):
        for i, (s0, s1) in enumerate(zip(E, E[1:])):
            m = (s0+s1)/2; zt = top(m) if top else z1; Z = [z0]
            for g in sorted((g for g in gaps if g[0] < m < g[1]), key=lambda g: g[2]): Z += [g[2], g[3](m) if callable(g[3]) else g[3]]
            Z.append(zt); y = .016 if i % 2 else -.012; c = R.choice(cols)
            for q0, q1 in zip(Z[::2], Z[1::2]):
                if q1-q0 > .03:
                    with tint(mb, c): plank(mb, R, (m, y+R.uniform(-.006, .006), (q0+q1)/2), (s1-s0+.012, t, q1-q0), long=2, bev=.012)


def _cl_arch(w, s, h):
    """Sesto acuto: mezza luce w, imposta s, vertice h -> quota dell'intradosso in x."""
    c = w*.95; k = math.sqrt((w+c)**2-c*c); return lambda x: s+(h-s)*math.sqrt(max(0, (w+c)**2-(min(w, abs(x))+c)**2))/k


def _cl_ogive(w, s, h, o, k):
    """Contorno del sesto acuto allargato di o: dal piede sinistro alla punta e giu' a destra."""
    Z = _cl_arch(w, s, h); X_ = [-w*math.cos(math.pi/2*(i/k)**.9) for i in range(k+1)]; A = [(-w-o, 0), (-w-o, s*.55)]
    for i, x in enumerate(X_):
        d = Vector((1, 0, (Z(x+.012*w)-Z(x-.0*w))/(.012*w) if i else 9)).normalized(); A.append((x-d.z*o, Z(x)+d.x*o) if i < k else (0, h+o*1.55))
    return A+[(-x, z) for x, z in A[-2::-1]]


def _cl_portal(mb, R, w, s, h, T=.26, col=CL_GOLD, y=0., keystone=True):
    """Cornice scolpita a sesto acuto, due ordini: fuori la trave grossa, dentro un listello chiaro che prende la luce."""
    for o, W, th, c, dy in ((.12, .13, T, col, 0.), (.31, .085, T*.74, CL_BEAM, .02)):
        A = _cl_ogive(w, s, h, o, L3(9, 6, 4)); n = len(A)//2                                        # due pezzi che si incontrano in punta
        for Q in (A[:n+1], A[n:]): _gh_sweep(mb, R, [(x, y+dy, z) for x, z in Q], [W]*len(Q), [th]*len(Q), (0, 1, 0), c)
    if keystone:
        z = h+.52
        with tint(mb, CL_GOLD): lathe(mb, [(0, z-.20, .8), (.14, z-.08, 1.), (.10, z+.08, 1.1), (0, z+.30, 1.)], W_PAINT[0], c=(0, y-T*.6, 0), n=L3(8, 6, 4))


def _cl_window(mb, R, w=.6, h=1.0, col=CL_BEAM):
    """Finestra accesa a sesto acuto sul piano y = 0, davanzale a z = 0, telaio grosso."""
    s = h*.52; Z = _cl_arch(w/2, s, h); n = L3(10, 6, 4); P = [(-w/2, 0), (w/2, 0)]+[(w/2*math.cos(math.pi*i/n), Z(w/2*math.cos(math.pi*i/n))) for i in range(n+1)]; o = getattr(mb, 't', None); mb.t = None
    c = Vector((0, -.015, h*.42)); vs = [c]+[Vector((x, -.015, z)) for x, z in P]; mb.add(vs, [(0, 1+i, 1+(i+1) % len(P)) for i in range(len(P))], [uv(LITC, .9, .5)]+[uv(LITC, .35, .5)]*len(P), [(1.20, .78, .28)]+[(.95, .46, .11)]*len(P), smooth=False); mb.t = o
    with tint(mb, '#7A4630'):
        plank(mb, R, (0, -.04, h*.48), (.045, .05, h*.96), long=2, bev=.006); [plank(mb, R, (0, -.04, h*q), (w*.98, .045, .04), bev=.006) for q in (.30, .58)]
    A = _cl_ogive(w/2, s, h, .05, L3(5, 3, 2)); m = len(A)//2
    for Q in (A[:m+1], A[m:]): _gh_sweep(mb, R, [(x, -.05, z) for x, z in Q], [.065]*len(Q), [.09]*len(Q), (0, 1, 0), col)
    with tint(mb, col): plank(mb, R, (0, -.09, -.05), (w+.34, .24, .09), bev=.012)


def _cl_floor(mb, seed, x0, x1, y0, y1, z, w=.30, along=1):
    """Tavolato di un pezzo per asse; along = 1 lungo Y."""
    R = random.Random(seed); a, b = (x0, x1) if along else (y0, y1); n = round((b-a)/L3(w, w*1.3, w*2.4))
    for i in range(n):
        m = lerp(a, b, (i+.5)/n); e = R.uniform(0, .05)
        with tint(mb, R.choice(CL_FLOOR)): plank(mb, R, (m, (y0+y1)/2-e/2, z-.035+R.uniform(-.004, .004)) if along else ((x0+x1)/2, m, z-.035+R.uniform(-.004, .004)), ((b-a)/n-.008, y1-y0+e, .07) if along else (x1-x0+e, (b-a)/n-.008, .07), long=along, bev=.010)


def _cl_lamp(mb, R, p, d, L=.55, drop=.10, s=1.):
    """Braccio di legno dalla parete (p) verso d, con la lanterna appesa in fondo."""
    p, d = Vector(p), Vector(d).normalized(); up = Vector((0, 0, 1))
    with tint(mb, CL_BEAM): log(mb, R, p, p+d*L+up*.04, .055, .045, wob=.08, seg=1); log(mb, R, p-up*.42, p+d*L*.62-up*.02, .04, .035, wob=.08, seg=1)
    q = p+d*(L-.07); porch_lantern(mb, R, q.x, q.y, q.z-.02, drop, s)


GK_F, GK_X, GK_Y0, GK_Y1 = .55, 2.55, -2.45, 2.55                                                      # portineria: quota del pavimento, stanza
GK_PX, GK_PY0, GK_PY1 = 4.6, -3.7, 2.9                                                                 # terrazza di pietra


def forest_gatehouse(R):
    """Casa del custode ai piedi del cedro (tavola 117): terrazza di pietra, portico con ringhiera, due tetti rossi e un cappello, porta a sesto acuto sempre aperta e accesa.
    Fronte -Y; il tronco (raggio 3,4 m) sta in y = 6,1. Dentro: banco del registro, panca, chiodi delle targhe, letto del guardiano."""
    mb = MB(); mb.room = True; up = Vector((0, 0, 1)); F, X, Y0, Y1, PX, PY0, PY1 = GK_F, GK_X, GK_Y0, GK_Y1, GK_PX, GK_PY0, GK_PY1
    # terrazza: muri a secco che scendono col pendio, tavolato sopra
    for i, (x, y, rz, w, z0) in enumerate(((-PX, PY0, 0, 2*PX, -1.5), (PX, PY0, 90, PY1-PY0, -2.9), (-PX, PY1, -90, PY1-PY0, -.7), (PX, PY1, 180, 2*PX, -2.2))):
        with put(mb, x, y, 0, rz): _gh_stones(mb, 210+i, w, z0, F-.10)
    for i, (x0, x1, y0, y1) in enumerate(((-PX-.12, PX+.12, PY0-.12, Y0-.05), (-PX-.12, -X-.02, Y0-.05, PY1), (X+.02, PX+.12, Y0-.05, PY1))): _cl_floor(mb, 230+i, x0, x1, y0, y1, F, along=0)
    _cl_floor(mb, 240, -X-.05, X+.05, Y0-.05, Y1, F+.012)
    steps_stone(mb, R, PY0-.10, 2.9, 3, F/3-.012, .40)
    for sg in (-1, 1):                                                                               # spallette dei gradini
        for i in range(2):
            with tint(mb, ('#A09488', '#8E857C')[i]): chunk(mb, random.Random(5+i+sg), (sg*1.72, PY0-.42-.52*i, .16-.14*i), (.46, .58, .52-.10*i), False)
        cushion(mb, random.Random(9+sg), Vector((sg*1.70, PY0-.45, .42)), .22, '#6E8A3C')
    # stanza: quattro pareti d'assi, porta aperta davanti, retro contro il tronco
    dw, ds, dh = .82, 1.55, 3.05; arch = _cl_arch(dw, ds, dh); H = 4.15
    _cl_wall(mb, 41, (-X, Y0), (X, Y0), F, H+.4, [(X-dw, X+dw, F, lambda s: F+arch(s-X))])
    _cl_wall(mb, 42, (X, Y0), (X, Y1), F, H+.4, [(1.7, 2.5, F+1.05, F+2.0)]); _cl_wall(mb, 43, (X, Y1), (-X, Y1), F, H+.4); _cl_wall(mb, 44, (-X, Y1), (-X, Y0), F, H+.4, [(2.5, 3.3, F+1.05, F+2.0)])
    with put(mb, 0, Y0-.06, F): _cl_portal(mb, R, dw, ds, dh, .20)
    with tint(mb, CL_BEAM):                                                                          # ossatura
        for sx in (-1, 1):
            for y in (Y0, Y1): log(mb, R, (sx*X, y, F-.1), (sx*X, y, 6.0), .17, .155, wob=.12)
            log(mb, R, (sx*1.45, Y0-.05, F), (sx*1.45, Y0-.05, H+.1), .11, wob=.12); log(mb, R, (sx*(X-.05), Y0-.08, F+.25), (sx*1.50, Y0-.08, F+1.9), .06, wob=.12, seg=1)
            log(mb, R, (sx*(X+.03), Y0, F+2.55), (sx*(X+.03), Y1, F+2.55), .10, wob=.10)
        for y in (Y0-.05, Y1): log(mb, R, (-X-.35, y, H-.05), (X+.35, y, H-.05), .14, wob=.10)
    for sg, y in ((1, Y0+2.1), (-1, Y1-2.9)):                                                        # finestre: accese viste da fuori, telaio anche dentro
        with put(mb, sg*(X+.075), y, F+1.02, 90*sg): _cl_window(mb, R, .78, 1.0)
        with put(mb, sg*(X-.075), y, F+1.02, -90*sg): _cl_window(mb, R, .78, 1.0)
    # portico: pali, saette, ringhiera
    P = [(-PX+.15, PY0+.15), (-1.75, PY0+.15), (1.75, PY0+.15), (PX-.15, PY0+.15), (PX-.15, -.55), (PX-.15, PY1-.15), (-PX+.15, -.55), (-PX+.15, PY1-.15)]
    for i, (x, y) in enumerate(P):
        with tint(mb, CL_TRIM): log(mb, R, (x, y, F-.12), (x*1.0, y, 3.42), .135, .12, wob=.13); wrap(mb, x, y, F+2.05, .14, 3)
        for dx, dy in (((1, 0), (-1, 0)) if i in (1, 2) else ((-math.copysign(1, x), 0), (0, 1)) if i in (0, 3) else ((0, 1), (0, -1)) if i in (4, 6) else ((0, -1),)):
            with tint(mb, CL_BEAM): _gh_curve_brace(mb, R, (x, y, 2.55), (x+dx*.62, y+dy*.62, 3.28), .07)
    with tint(mb, CL_BEAM):
        for a, b in ((0, 3), (3, 5), (0, 7)): p, q = P[a], P[b]; d = (Vector((*q, 0))-Vector((*p, 0))).normalized()*.5; log(mb, R, Vector((*p, 3.42))-d, Vector((*q, 3.42))+d, .14, wob=.10)
    for a, b in ((0, 1), (2, 3), (3, 4), (4, 5), (0, 6), (6, 7)): _gh_rail(mb, R, (*P[a], F), (*P[b], F), .92, 2, 1)
    # tetti: il grande sul portico, il secondo sul tamburo, il cappello contro il tronco
    _cl_tier(mb, _cl_sub(R), _cl_rect(PX+.95, PY0-1.0, PY1+.7), _cl_rect(X-.05, Y0+.05, Y1-.05), 3.30, 5.25, 5, .33, .62)
    _cl_drum(mb, R, _cl_rect(X-.18, Y0+.18, Y1-.18), 4.7, 6.35, (1, 1, 1, 0), 61)
    _cl_tier(mb, _cl_sub(R), _cl_rect(X+1.15, Y0-1.15, Y1+1.0), _cl_rect(1.25, -1.05, 1.35), 6.05, 8.05, 4, .34, .55)
    _cl_drum(mb, R, _cl_rect(1.12, -.92, 1.22), 7.7, 8.85, (1, 0, 0, 0), 67, w=.62)
    _cl_tier(mb, _cl_sub(R), _cl_rect(1.95, -1.75, 2.0), _cl_rect(.16, -.04, .28), 8.60, 10.35, 3, .32, .42, rafters=3)
    with tint(mb, CL_GOLD): lathe(mb, [(.20, 10.25, .8), (.15, 10.5, 1.), (.21, 10.62, 1.1), (.09, 10.8, 1.), (.03, 11.35, 1.), (0, 11.40, 1.)], W_PAINT[0], c=(0, .12, 0), n=L3(9, 6, 4))
    lamplight(mb, 0, [(0, Y0-.5, F+1.9), (1.7, Y0-.7, F+2.2), (-3.2, PY0+.2, 3.0), (0, .3, F+2.6), (X+.5, Y0+2.1, F+1.5), (-X-.5, Y1-2.9, F+1.5)], 1.9, .42)   # legno scaldato da porta, finestre e lanterne
    # luci
    _cl_lamp(mb, R, (1.52, Y0-.10, F+2.32), (.25, -1, 0), .62, .08, 1.25); porch_lantern(mb, R, -3.2, PY0+.15, 3.30, .22, 1.1); porch_lantern(mb, R, 0, .3, 4.0, .75, 1.35)
    _cl_gate_room(mb, R)
    W_ = _cl_sub(R); moss_run(mb, W_, lambda t: Vector((lerp(-PX, PX, t), PY0-.02, F+.02)), 16, (.10, .24)); moss_run(mb, W_, lambda t: Vector((PX+.04, lerp(PY0, PY1, t), F+.02)), 14, (.10, .24)); moss_run(mb, W_, lambda t: Vector((-PX-.04, lerp(PY0, PY1, t), F+.02)), 14, (.10, .24))
    for x, y in ((-PX-.35, PY0-.2), (PX+.4, PY0-.3), (-2.4, PY0-.45), (2.5, PY0-.5), (PX+.4, -.4)): fern(mb, W_, x, y, -.05, W_.uniform(.45, .7))
    w = .13; bx = [((-PX-.1, PY0-.1, -2.9), (PX+.1, PY1, F))]+[((-1.45, PY0-1.32, -.4), (1.45, PY0-.10, F), 0., F)]
    bx += [((-X-w, Y0-w, F), (-dw-.05, Y0+w, H)), ((dw+.05, Y0-w, F), (X+w, Y0+w, H)), ((-dw-.05, Y0-w, F+2.75), (dw+.05, Y0+w, H)), ((-X-w, Y0, F), (-X+w, Y1, H)), ((X-w, Y0, F), (X+w, Y1, H)), ((-X-w, Y1-w, F), (X+w, Y1+w, H)), ((-X, Y0, H-.1), (X, Y1, H))]
    for a, b in ((0, 1), (2, 3), (3, 5), (0, 7)): p, q = P[a], P[b]; bx.append(((min(p[0], q[0])-.08, min(p[1], q[1])-.08, F), (max(p[0], q[0])+.08, max(p[1], q[1])+.08, F+1.0)))
    bx += [((x-.14, y-.14, F), (x+.14, y+.14, 3.3)) for x, y in P]
    bx += [((-PX-.9, PY0-.9, 3.35), (PX+.9, PY1+.6, 3.6))]                                            # soffitto del portico
    bx += [((1.02, -.75, F), (1.62, 1.35, F+.98)), ((-X+.1, -1.7, F), (-X+.62, .2, F+.46)), ((-X+.1, 1.35, F), (-.35, Y1-.1, F+.62))]
    return mb, bx


def _gh_curve_brace(mb, R, a, b, r):
    """Saetta curva fra palo e trave."""
    a, b = Vector(a), Vector(b); m = Vector((a.x*.72+b.x*.28, a.y*.72+b.y*.28, lerp(a.z, b.z, .62))); _plain_root(mb, _cl_sub(R), [a, m, b], r, r*.92, CL_BEAM, .08)


def _cl_drum(mb, R, Q, z0, z1, wins, seed, w=.55, h=.92, sill=None):
    """Tamburo fra due tetti: assi, ritti d'angolo e una fila di finestrelle accese. wins = quante finestre per lato."""
    sill = z0+(z1-z0)*.52 if sill is None else sill
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); rz = math.degrees(math.atan2(d[1], d[0])); n = wins[i % len(wins)]
        _cl_wall(mb, seed+i, a, b, z0, z1, w=.34)
        for k in range(n):
            s = L*(k+.5)/n
            with put(mb, a[0]+d[0]*s+d[1]*.07, a[1]+d[1]*s-d[0]*.07, sill, rz): _cl_window(mb, R, w, h)
        with tint(mb, CL_BEAM): log(mb, R, (*a, z0), (*a, z1), .11, wob=.10, seg=2); log(mb, R, (*a, z1-.06), (*b, z1-.06), .10, wob=.10, seg=2)


def _cl_gate_room(mb, R):
    """Dentro la portineria: il banco col registro di chi passa, i chiodi con le targhe, la panca di chi aspetta, il letto del guardiano, la corda della campana."""
    F, X, Y0, Y1 = GK_F, GK_X, GK_Y0, GK_Y1; W_ = _cl_sub(R)
    with tint(mb, '#8E5434'): _cl_box(mb, W_, 1.05, 1.60, -.72, 1.32, F, F+.90)
    with tint(mb, '#C08A54'): plank(mb, W_, (1.32, .30, F+.95), (.72, 2.20, .08), long=1)
    with put(mb, 1.30, .05, F+.99, 80):                                                              # registro aperto, penna e calamaio
        with tint(mb, '#6A3A2A'): plank(mb, W_, (0, 0, .02), (.52, .36, .035))
        for sg in (-1, 1): quad(mb, [(sg*.01, -.16, .065), (sg*.24, -.16, .055), (sg*.24, .16, .055), (sg*.01, .16, .065)][::sg], PLASTER, (.98, .90, .72))
    with put(mb, 1.40, .95, F+.99): lathe(mb, [(0, 0, .6), (.06, 0, .8), (.065, .07, 1.), (.03, .10, 1.), (0, .10, .5)], IRON, n=L3(9, 6, 4))
    lantern(mb, W_, 1.38, -.50, F+.99)
    with tint(mb, '#7E4A30'): plank(mb, W_, (X-.12, .35, F+2.28), (.07, 2.3, .16), long=1); plank(mb, W_, (X-.30, .35, F+1.90), (.34, 2.3, .05), long=1)
    for i in range(L3(9, 9, 5)):                                                                     # targhe di legno appese ai chiodi: una per chi e' salito e non e' ancora tornato
        y = -.70+.262*i
        if i in (2, 5, 6): continue
        with tint(mb, ('#D0A060', '#B07A46', '#C48C50')[i % 3]): plank(mb, W_, (X-.17, y, F+2.14), (.025, .12, .20), long=2, bev=.004)
    for i, (y, r, h, c) in enumerate(((-.55, .08, .22, '#7A8C6A'), (-.25, .10, .16, '#B06A44'), (.1, .07, .26, '#8A6A9A'), (.85, .10, .20, '#C49A5C'), (1.2, .08, .24, '#6E8A86'))):
        with tint(mb, c), put(mb, X-.30, y, F+1.925): lathe(mb, [(0, 0, .6), (r*.8, 0, .8), (r, h*.4, 1.), (r*.55, h*.85, 1.), (r*.62, h, 1.05), (0, h, .4)], PLASTER, n=L3(9, 6, 4))
    with tint(mb, '#A06A40'):                                                                       # panca lungo la parete ovest
        plank(mb, W_, (-X+.36, -.75, F+.43), (.44, 1.9, .06), long=1); [plank(mb, W_, (-X+.36, y, F+.20), (.38, .08, .40)) for y in (-1.5, 0)]
    with tint(mb, '#7E4A30'): _cl_box(mb, W_, -X+.12, -.40, 1.42, Y1-.12, F, F+.38)                  # letto
    with tint(mb, '#D8C8A4'): _cl_soft(mb, W_, -X+.16, -.44, 1.46, Y1-.16, F+.36, .18)
    with tint(mb, '#8C3A30'): _cl_soft(mb, W_, -1.75, -.42, 1.42, Y1-.13, F+.44, .15)
    with tint(mb, '#7E4A30'): plank(mb, W_, (-.25, Y1-.14, F+1.75), (1.6, .06, .14)); [log(mb, W_, (x, Y1-.18, F+1.78), (x, Y1-.34, F+1.84), .02, wob=.02, seg=1) for x in (-.7, -.2, .3)]
    cord(mb, [Vector((1.9, 2.1, H_)) for H_ in (4.0, 3.0, 2.0, F+1.0)], .022)                         # corda della campana
    with put(mb, -.9, .2, F+.02): _cl_rug(mb, W_, 1.5, 1.05)


def _cl_box(mb, R, x0, x1, y0, y1, z0, z1):
    """Mobile di assi verticali: quattro fianchi e il piano."""
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L = math.dist(a, b); n = max(1, round(L/L3(.26, .4, .8))); rz = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        with put(mb, *a, 0, rz): [plank(mb, R, (L*(i+.5)/n, .02, (z0+z1)/2), (L/n-.006, .045, z1-z0), long=2, bev=.008) for i in range(n)]
    plank(mb, R, ((x0+x1)/2, (y0+y1)/2, z1-.02), (x1-x0-.05, y1-y0-.05, .04))


def _cl_soft(mb, R, x0, x1, y0, y1, z, h):
    """Materasso o coperta: superficie bombata coi bordi tondi."""
    sd = R.uniform(0, 9); k = L3(12, 7, 4)
    def f(u, v): e = min(1, 4.5*min(u, 1-u, v, 1-v)); return Vector((lerp(x0, x1, u), lerp(y0, y1, v), z+h*(1-(1-e)**2.4)+.018*math.sin(u*11+sd)*e*math.cos(v*7+sd)))
    sheet(mb, f, k, k, PLASTER, lambda u, v: .82+.18*min(1, 5*min(u, 1-u, v, 1-v)))


def _cl_rug(mb, R, w, d, cols=('#8C3A30', '#C49A5C', '#54706A')):
    """Tappeto a fasce, posato sul pavimento."""
    n = L3(9, 7, 5)
    for i in range(n):
        with tint(mb, cols[(0, 1, 0, 2, 0, 2, 0, 1, 0)[i % 9] if n == 9 else i % 3]): a, b = -w/2+w*i/n, -w/2+w*(i+1)/n; quad(mb, [(a, -d/2, .012), (b, -d/2, .012), (b, d/2, .012), (a, d/2, .012)], PLASTER, .9)


def forest_gate_banners(R):
    """Fune fra due pali col gallone, con due stendardi rossi e tre campanelli (tavola 117): alzati vogliono dire che la cresta e' chiusa. Luce 7,2 m, passaggio libero sotto 2,9 m."""
    mb = MB(); S = 3.6; H = 5.6; up = Vector((0, 0, 1))
    for sg in (-1, 1):
        with tint(mb, CL_TRIM): log(mb, R, (sg*S, 0, -.6), (sg*(S+.10), 0, H), .15, .115, wob=.14)
        with tint(mb, CL_GOLD): lathe(mb, [(.13, H-.05, .8), (.17, H+.05, 1.), (.10, H+.16, 1.), (.12, H+.26, 1.1), (0, H+.42, 1.)], W_PAINT[0], c=(sg*(S+.10), 0, 0), n=L3(9, 6, 4))
        wrap(mb, sg*(S+.02), 0, 1.15, .155, 4); wrap(mb, sg*(S+.09), 0, H-.50, .135, 4)
        with tint(mb, CL_BEAM): _gh_curve_brace(mb, R, (sg*(S+.02), 0, H-1.35), (sg*(S-.75), 0, H-.42), .06); log(mb, R, (sg*(S+.3), 0, H-.36), (sg*(S-.95), 0, H-.36), .07, .06, wob=.10, seg=2)
        for i in range(3):
            a = i*2.1+sg; W_ = random.Random(31+i+sg)
            with tint(mb, W_.choice(('#8E857C', '#7F7A78', '#9C8E80'))): boulder(mb, W_, (sg*S+.34*math.cos(a), .34*math.sin(a), -.06), (.30, .26, .24))
        cushion(mb, random.Random(7+sg), Vector((sg*S+.2, -.3, .10)), .20, '#6E8A3C')
    a, b = S-.9, H-.42; q = lambda x: b-.34*(1-(x/a)**2); m = L3(14, 8, 4); cord(mb, [Vector((lerp(-a, a, i/m), 0, q(lerp(-a, a, i/m)))) for i in range(m+1)], .032)
    for x, L, w in ((-1.25, 2.05, .78), (1.10, 2.25, .84)):
        with tint(mb, CL_BEAM): log(mb, R, (x-w/2-.10, 0, q(x)-.10), (x+w/2+.10, 0, q(x)-.10), .030, wob=.06, seg=1)
        z = q(x)-.12; _cl_banner(mb, random.Random(int(x*100)), x, z, w, L)
        for sx in (-1, 1): cord(mb, [Vector((x+sx*w*.45, 0, z+.02)), Vector((x+sx*w*.30, 0, q(x)+.0))], .012)
    for x in (-2.15, -.05, 2.05):                                                                    # campanelli: suonano col vento, il custode li sente da dentro
        with put(mb, x, 0, q(x)-.30): lathe(mb, [(.085, 0, .8), (.070, .05, 1.), (.050, .13, 1.1), (.018, .17, 1.), (0, .17, 1.)], IRON, n=L3(9, 6, 4))
        cord(mb, [Vector((x, 0, q(x))), Vector((x, 0, q(x)-.14))], .008)
    tufts(mb, R, [(sg*S+.42*math.cos(a), .42*math.sin(a)) for sg in (-1, 1) for a in (.4, 1.5, 2.7, 3.9, 5.2)], .8)
    return mb, [((sg*S-.17, -.17, -.5), (sg*S+.17, .17, H)) for sg in (-1, 1)]


def _cl_banner(mb, R, x, z, w, L, col='#A8262A', trim='#D9A14A'):
    """Stendardo a coda di rondine con bordo d'oro e la sagoma cucita di un cedro: superficie 3, si muove al vento."""
    sd = R.uniform(0, 9); o = getattr(mb, 't', None); mb.t = None; n, m = L3(8, 6, 4), L3(14, 9, 5); c, g = hx(col), hx(trim); vs, us, cs = [], [], []
    for i in range(m+1):
        t = i/m
        for j in range(n+1):
            u = j/n; k = abs(2*u-1); ww = w*(1-.14*t); zz = z-L*t*(1-.20*(1-k)*t**3)
            vs.append(Vector((x+(u-.5)*ww, .10*t*math.sin(u*5+sd+t*3)+.05*t, zz))); edge = k > .74 or t > .90
            e = .78+.22*math.sin(u*9+t*4+sd); cs.append(tuple(e*q for q in (g if edge else c))); us.append((min(.98, max(.01, (u*w/2.4+.4)/4)), t*.22))
    F = [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(m) for j in range(n)]; mb.add(vs, F, us, cs, mat=3); mb.add(vs, [f[::-1] for f in F], us, cs, mat=3)
    y = lambda u, t: .10*t*math.sin(u*5+sd+t*3)+.05*t
    for sg in (-1, 1):                                                                                # cedro cucito: tre palchi e il tronco
        T = [((0, .20), (-.24, .38), (.24, .38)), ((0, .30), (-.30, .52), (.30, .52)), ((-.05, .52), (.05, .52), (.05, .66), (-.05, .66))]
        for q in T: V = [Vector((x+a*w, y(a+.5, t)+sg*.014, z-L*t)) for a, t in q]; V = V if (V[1]-V[0]).cross(V[2]-V[0]).y*sg > 0 else V[::-1]; mb.add(V, [tuple(range(len(V)))], [(.12, .3)]*len(V), [g]*len(V), mat=3, smooth=False)
    mb.t = o


LATE.update(forest_gatehouse=forest_gatehouse, forest_gate_banners=forest_gate_banners)
BARE.update(("forest_gatehouse", "forest_gate_banners"))
