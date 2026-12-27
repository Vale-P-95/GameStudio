# ---------- Stillmere, la torre storta della tavola 05: traliccio rastremato che pende, tavolato in alto, ballatoio su puntoni,
# gabbiotto a otto lati e cappello di canne alto. La salita (piazzole, rampe, solaio in cima, porta, collisioni) e' quella di marsh.py, metro per metro.
# Nel gioco chi arriva dal molo vede il fronte (-Y): la torre pende verso +X, quindi di profilo. A pelo d'acqua i pali si allargano a sinistra e
# rientrano a destra: la linea del fusto pende piu' della salita, e un puntone lungo piantato a destra la regge.
_SWT_WOOD, _SWT_THIN, _SWT_BOARD = '#8C6B4E', '#94735A', ('#8F8880', '#827A74', '#9C9388', '#77706C')


def _swt_lean(z, F=.9, k=.15, top=9.3):
    """Quanto la torre si e' spostata verso +X alla quota z: la stessa curva della salita di marsh.py.

    Sopra il ballatoio non cresce piu': il gabbiotto sta a piombo, perche' l'anta della porta e' dritta e
    in un muro storto finiva dietro al fondo scuro del vano (in gioco si vedeva un buco nero)."""
    z = min(z, top); return k*max(0, z-F)+.0016*max(0, z-F)**2


def _swt_leg(sx, sy, z, top=9.3):
    """Asse del montante alla quota z, nello spazio ancora diritto (l'inclinazione arriva alla fine)."""
    t = z/top; x = lerp(-2.72, .14, t) if sx < 0 else lerp(.62, 2.70, t)
    return Vector((x-_swt_lean(z), sy*lerp(1.72, 1.12, t), z))


def _swt_boards(mb, R, A, B, z0, z1, out):
    """Assi in piedi fra due montanti A(z) e B(z) che si stringono: piede sfrangiato, qualche fessura, spessore vero."""
    n = L3(11, 7, 4); d = Vector(out)
    for i in range(n):
        a, b = (i+.03)/n, (i+.97)/n; zb = z0+R.uniform(-.55, .30); q = R.uniform(.80, 1.05); r = R.choice(WOODS); off = d*(R.uniform(-.012, .012)-.10)
        lo, hi = (A(zb), B(zb)), (A(z1), B(z1)); P = [lo[0].lerp(lo[1], a), lo[0].lerp(lo[1], b), hi[0].lerp(hi[1], b), hi[0].lerp(hi[1], a)]; P = [p+off for p in P]; Q = [p-d*.05 for p in P]
        with tint(mb, R.choice(_SWT_BOARD)):
            fl = (P[1]-P[0]).cross(P[3]-P[0]).dot(d) < 0; F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)]
            u = [uv(r, *k) for k in ((.02, .06), (.02, .94), (.98, .94), (.98, .06))]; mb.add(P+Q, [f[::-1] for f in F] if fl else F, u+u, [q*.80, q*.80, q, q]+[q*.5]*4, smooth=False)


def _swt_roof(mb, R, r0, h):
    """Cappello di canne a punta, centro in gronda a z = 0: tre soli manti lisci e lunghi, bordo sfrangiato, cannucce sparse, sottotetto chiuso."""
    n = L3(40, 24, 12); sd = R.uniform(0, 9); W_ = lambda a: 1+.035*n3((math.cos(a)*2.2, math.sin(a)*2.2, sd), 1.)+.02*math.sin(5*a+sd)
    prof = lambda v: (1-v)*(1+.07*math.sin(math.pi*v))
    def f(a, v, o=0.): r = (r0*prof(v)+.05)*W_(a)+o; return Vector((math.cos(a)*r, math.sin(a)*r, h*v+o*.6))
    band = ((0, .46, .10), (.41, .76, .07), (.71, 1., .05))
    for k, (v0, v1, o) in enumerate(band):
        g = lambda u, v, v0=v0, v1=v1, o=o: f(6.28319*u, lerp(v0, v1, v), o*(1-v)+.01)
        sheet(mb, g, n, L3(5, 3, 2), THATCH, lambda u, v: (.93 if k else .88)+.10*v+.05*math.sin(u*44+k), lambda u, v: (tri_wave(u*(7, 5, 3)[k]), lerp(.60, 1, v)))
        sheet(mb, lambda u, v, v0=v0, o=o: f(6.28319*u, v0, o+.01)-Vector((0, 0, (1-v)*(.20 if not k else .09)))-Vector((math.cos(6.28319*u), math.sin(6.28319*u), 0))*(1-v)*(.10 if not k else .06), n, 1, THATCH, lambda u, v: lerp(.46, .84, v), lambda u, v: (tri_wave(u*9), .6+.3*v))
    sheet(mb, lambda u, v: (f(6.28319*u, 0, .11)-Vector((math.cos(6.28319*u)*.10, math.sin(6.28319*u)*.10, .20))).lerp(Vector((0, 0, -.13)), v), n, L3(2, 1, 1), THATCH, lambda u, v: lerp(.50, .30, v), lambda u, v: (tri_wave(u*9), .1+.8*v), flip=True)
    def straw(a, v, l, w, o, dn=0.):
        p, q = f(a, v, o), f(a, min(1, v+l/h), o); d = (q-p).normalized(); s_ = Vector((-math.sin(a), math.cos(a), 0))*w/2; r = (THATCH[0]+R.uniform(0, .95)*THATCH[2], THATCH[1]+.05*THATCH[3], THATCH[2]*.03, THATCH[3]*.4)
        t = p-d*l*.5+Vector((0, 0, -dn))+s_*R.uniform(-1.4, 1.4); c = R.uniform(.80, 1.05); mb.add([p+d*l*.5+s_, p+d*l*.5-s_, t], [(0, 1, 2)], [uv(r, 0, 1), uv(r, 1, 1), uv(r, .5, 0)], [c*.9, c*.9, c], mat=1)
    for _ in range(L3(620, 170, 46)): straw(R.uniform(0, 6.283), R.uniform(0, .02), R.uniform(.34, .72), L3(.05, .10, .24), R.uniform(.075, .115), R.uniform(.02, .12))        # frangia di gronda
    for k in (1, 2):
        for _ in range(L3(170, 50, 12)//k): straw(R.uniform(0, 6.283), band[k][0]+R.uniform(-.005, .02), R.uniform(.25, .55), L3(.05, .10, .2), (.08, .06)[k-1], .02)
    for _ in range(L3(150, 40, 0)): straw(R.uniform(0, 6.283), 1-(1-R.random()*.86)**.6*.96, R.uniform(.35, .8), L3(.035, .08, 0), .055)                      # cannucce uscite dal manto
    if C.lod < 2:
        for v in (.44, .955): cord(mb, [f(6.28319*i/L3(26, 12, 0), v, .105 if v < .9 else .06) for i in range(L3(27, 13, 0))], .017 if v < .9 else .032, '#9C7C50')
    log(mb, R, f(0, 1)*Vector((0, 0, 1))-Vector((0, 0, .5)), (.03, 0, h+.26), .085, .05, wob=.12)


def marsh_watchtower_late(R):
    """Torre di vedetta storta: traliccio che si stringe salendo, quattro rampe attorno, tavolato scuro in alto, ballatoio su puntoni, gabbiotto con la luce."""
    mb = MB(); w = 1.0; F, rise, n = .9, 2.1, 4; top = F+rise*n; e = 1.75+.18+w; L = 1.93; leg = _swt_leg; S4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); lean = _swt_lean
    # ---- fusto
    for sx, sy in S4:
        cut = ((-2., 3.3), (3.05, 6.4), (6.15, top-.08))
        with tint(mb, _SWT_WOOD): [log(mb, R, leg(sx, sy, a), leg(sx, sy, b), .175-.014*i, .160-.014*i, wob=.12) for i, (a, b) in enumerate(cut)]
        for z in (.75, 3.15, 6.25, top-1.75): p = leg(sx, sy, z); wrap(mb, p.x, p.y, z, .19, 4)
    lv = (.62, 2.80, 4.95, 7.15, top-.28); sides = [(S4[q], S4[(q+1) % 4], (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)))[q]) for q in range(4)]
    with tint(mb, _SWT_THIN):
        for q, (a, b, o) in enumerate(sides):
            for z in lv: p0, p1 = leg(*a, z)+o*.10, leg(*b, z)+o*.10; d = (p1-p0).normalized()*.26; log(mb, R, p0-d, p1+d, .082, wob=.12)
            for k in range(4):                                                                    # crociere sottili dove si vede attraverso; sul tavolato una diagonale sola, a zig-zag
                z0, z1 = lv[k]+.12, lv[k+1]-.12; o1, o2 = o*.09, o*.17
                if k < 2 or (k+q) % 2: log(mb, R, leg(*a, z0)+o1, leg(*b, z1)+o1, .058, wob=.14)
                if k < 2 or not (k+q) % 2: log(mb, R, leg(*b, z0)+o2, leg(*a, z1)+o2, .058, wob=.14)
    for q, (a, b, o) in enumerate(sides): _swt_boards(mb, R, lambda z, a=a: leg(*a, z), lambda z, b=b: leg(*b, z), (5.0, 5.5, 5.2, 5.0)[q], top-.12, o)
    # ---- salita: identica a marsh.py, cambiano solo le mensole che la portano al fusto
    slab(mb, R, -e, e, -e, -L, F); boxes = [((-e, -e, F-.3), (e, -L, F))]
    for x in (-2.55, 0, 2.55): pile(mb, R, x, -e+.22, -2., F-.12, .12, .05)
    for k in range(n):
        z = F+rise*k; q = k; zl = z+rise; M_ = Matrix.Rotation(math.radians(90*q), 3, 'Z'); I_ = M_.transposed()
        with put(mb, 0, 0, 0, 90*q):
            stair(mb, R, (-L, -L-w/2, z), (L, -L-w/2, zl), w-.14, rails=(-1, 1) if k == 1 else (-1,)); planks_y(mb, R, L, e, -e, -L, zl); c = S4[(q+1) % 4]; P = lambda z_: I_ @ leg(*c, z_)
            with tint(mb, _SWT_THIN):
                log(mb, R, (L-.2, -e+.15, zl-.16), (e+.1, -e+.15, zl-.16), .085, wob=.1); log(mb, R, (e-.12, -e-.05, zl-.10), (e-.12, -L+.1, zl-.10), .075, wob=.1)
                log(mb, R, P(zl-.30), (e-.16, -e+.16, zl-.24), .085, wob=.12); log(mb, R, P(zl-1.35), (e-.24, -e+.24, zl-.27), .072, wob=.13)       # mensola e saetta dal montante all'angolo della piazzola
                log(mb, R, P(zl-.34), (L-.05, -L-.10, zl-.20), .07, wob=.1)
            if k < n-1: rail(mb, R, (L, -e+.07, zl), (e-.07, -e+.07, zl), .92, 1); rail(mb, R, (e-.07, -e+.07, zl), (e-.07, -L, zl), .92, 1)
        def rb(p0, p1, *h): A_, B_ = M_ @ Vector(p0), M_ @ Vector(p1); return (tuple(round(min(s, t), 4) for s, t in zip(A_, B_)), tuple(round(max(s, t), 4) for s, t in zip(A_, B_)), *h)
        up = q in (0, 1); boxes += [rb((-L, -e, z-.4), (L, -L, z), *((z, zl) if up else (zl, z)), *(('x',) if q % 2 == 0 else ())), rb((L, -e, zl-.25), (e, -L, zl))]
    # ---- ballatoio e puntoni a raggiera
    a, D = 1.75, 2.75; slab(mb, R, -a-.35, D, -a-.35, a+.35, top); boxes.append(((-a-.35, -a-.35, top-.3), (D, a+.35, top)))
    with tint(mb, _SWT_WOOD):
        for (sx, sy), pts in zip(S4, (((-.75, -2.02, 1.15), (-1.95, -.95, 1.05)), ((1.75, -2.02, 1.55), (2.62, -1.15, 1.95)), ((1.75, 2.02, 1.2), (2.62, 1.15, 1.95)), ((-.75, 2.02, 1.1), (-1.95, .95, 1.0)))):
            for x, y, dz in pts: log(mb, R, leg(sx, sy, top-dz), (x, y, top-.24), .078, .068, wob=.13)
    # ---- puntone lungo: dal fango a destra fin sotto il ballatoio, fuori dalla rampa di destra, legato a mezza via
    foot, head = Vector((5.2, -1.36, -2.)), leg(1, -1, 7.55)+Vector((.10, -.12, 0)); mid = lambda t: (lambda z: Vector((lerp(foot.x, head.x+lean(head.z), t)-lean(z), lerp(foot.y, head.y, t), z)))(lerp(foot.z, head.z, t))
    with tint(mb, _SWT_WOOD): log(mb, R, mid(0), mid(.52), .14, .125, wob=.12); log(mb, R, mid(.49), mid(1.), .125, .11, wob=.12); log(mb, R, leg(1, -1, 1.55), mid(.375)+Vector((.15, 0, 0)), .075, wob=.13)
    for t in (.375, .505, .97): p = mid(t); wrap(mb, p.x, p.y, p.z, .155, 5)
    # ---- gabbiotto: quadrato con gli angoli smussati, porta dove stava
    X, H, ch = 1.25, 2.3, .52; tl = 8.; ez = top+2.12; T8 = math.tan(math.radians(tl)); zr = lambda x: ez-(x-.12)*T8
    with put(mb, .12, 0, 0):
        for q in range(4):
            with put(mb, 0, 0, 0, 90*q):
                g = 2*(X-ch)
                with put(mb, -X+ch, -X, 0):
                    wall_boards(mb, R, 0, g, 0, top, top+H, ('#9C7A54', '#8A6A4A', '#A8865E', '#7E6246'), gaps=[(g/2-.44, g/2+.44, *((top, top+1.75) if q == 1 else (top+.78, top+1.66)))])
                    with tint(mb, '#7A5A3E'): beam(mb, R, (-.04, top+.08), (g+.04, top+.08), .16, .16); beam(mb, R, (-.04, top+1.84), (g+.04, top+1.84), .15, .16); [beam(mb, R, (x_, top), (x_, top+H), .15, .16) for x_ in (0, g)]
                    if q == 1:
                        with put(mb, g/2, -.03, top): door(mb, R, .8, 1.7, arch=False, col=AQUA, stones=False, step=False)
                    else: glow(mb, R, g/2, -.02, top+.78, .86, .86)
                m = ch*2**.5
                with put(mb, X-ch, -X, 0, 45): wall_boards(mb, R, .04, m-.04, .02, top, top+H, ('#9C7A54', '#8A6A4A', '#A8865E', '#7E6246')); [beam(mb, R, (0, z_), (m, z_), .13, .13) for z_ in (top+.08, top+1.84)] if C.lod < 2 else None
        with put(mb, 0, 0, ez, 0, 0, tl), tint(mb, '#B4B4BE', False): _swt_roof(mb, R, 2.92, 4.10)
    ps = ((-.55, -2.03), (1.30, -2.03), (1.30, 2.03), (-.75, 2.03), (-2.03, .95), (-2.03, -.80))                                  # montanti del ballatoio: portano la gronda, lasciano libero l'arrivo della scala
    with tint(mb, _SWT_WOOD):
        for x, y in ps: log(mb, R, (x, y, top-.22), (x*.985, y*.985, zr(x)-.10), .075, .066, wob=.12)
        for (x0, y0), (x1, y1) in zip(ps[1:]+ps[:1], ps[2:]+ps[:2]):
            d = (Vector((x1, y1, 0))-Vector((x0, y0, 0))).normalized()*.14; log(mb, R, (x0-d.x, y0-d.y, zr(x0)-.20), (x1+d.x, y1+d.y, zr(x1)-.20), .062, wob=.1)
    log(mb, R, (.55, -X, top+1.92), (.55, -X-.62, top+1.90), .04, wob=.1); lantern(mb, R, .55, -X-.52, top+1.72)
    hut = ((-X+.12+lean(top), -X, top), (X+.12+lean(top), X, top+3.2))                            # la pendenza e' quella del pavimento: con quella del tetto la parete usciva davanti alla porta
    y_ = a+.28; path_rail(mb, R, [(-a-.28, -L+.05), (-a-.28, y_), (D-.08, y_), (D-.08, -y_), (-.6, -y_)], top)
    goods(mb, R, F+.01, (('barrel', -2.45, -2.5), ('trap', 2.5, -2.5))); reeds(mb, R, [(R.uniform(-3.4, 3.2), R.choice((-1, 1))*R.uniform(1.2, 3.2)) for _ in range(18)], 1.5)
    for v in mb.v: v.x += lean(v.z)
    DOORS[:] = [(d[0], (round(d[1][0]+lean(d[1][2]), 3), *d[1][1:]), *d[2:]) for d in DOORS]
    climb = [((p[0]+lean(h[0] if h[2:] else q[2]), p[1], p[2]), (q[0]+lean(h[1] if h[2:] else q[2]), q[1], q[2]), *h) for p, q, *h in boxes]
    foot_ = [(lambda p, p2: ((min(p.x, p2.x)-.14, min(p.y, p2.y)-.14, -2.), (max(p.x, p2.x)+.14, max(p.y, p2.y)+.14, 1.4)))(leg(sx, sy, -.6), leg(sx, sy, 1.)) for sx, sy in S4]
    return mb, climb+[hut]+foot_+[((4.15, -1.52, -2.), (5.0, -1.18, 1.4))]


LATE["marsh_watchtower"] = marsh_watchtower_late
