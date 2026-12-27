# ---------- Stillmere: le tre case su palafitta come nella tavola 05: paglia spessa e morbida a ciocche, colmo insellato con le travi incrociate, intonaco caldo, pali esili
# Porte, finestre, solai, ballatoi, scale a pioli e canne fumarie stanno negli stessi punti di marsh.py: dietro ci sono stanze vere.
_SH_CREAM, _SH_WASH, _SH_WOOD, _SH_BOARD, _SH_POLE, _SH_AQUA, _SH_HORN = '#F0D2A0', '#D2D3B0', '#94785A', ('#B9AD9C', '#A89C8C', '#C4B8A6', '#9C9184'), '#94765A', '#5A8C7C', '#C89A66'
def _sthatch_kite(mb, p, d, s_, n, L, w, th, c, mat=0, curl=0.):
    """Ciocca di paglia: radice stretta, pancia rialzata, punta. d verso la punta, s_ di fianco, n verso fuori."""
    q = Vector(p); a, b, m, e = q+d*L*.42-s_*w/2, q+d*L*.42+s_*w/2, q+d*L*.50+n*th, q+d*L+n*th*.25-Vector((0, 0, curl)); g = lambda k: tuple(min(1., x*k) for x in c)
    r = (THATCH[0]+THATCH[2]*(.04+.86*((q.x*.37+q.y*.61+q.z*.23) % 1)), THATCH[1]+THATCH[3]*.71, THATCH[2]*.045, THATCH[3]*.27); ok = d.cross(s_).dot(n) < 0; F = [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)]
    if C.lod: F = [(0, 1, 3), (1, 4, 3)]
    mb.add([q, a, m, b, e], [f[::-1] for f in F] if ok else F, [uv(r, *k) for k in ((.5, 1), (0, .6), (.5, .5), (1, .6), (.5, 0))], [g(.96), g(.80), g(1.08), g(.86), g(.88)], mat=mat)
def _sthatch_gable(mb, R, x0, x1, yh, zE, zR, sag=.30, T=.32, courses=3, lean=.26, cap=.17, rods=0, horn=.50, warm=1.):
    """Tetto di paglia a due falde, colmo lungo X, riusabile. yh meta' larghezza in gronda, zE e zR quote dell'intradosso in gronda e al colmo, T spessore.
    Una pelle sola che scavalca il colmo, con solchi lungo la falda e mani sfalsate; ciocche posate sopra, bordi tondi e sfrangiati, travi di bordo che si incrociano."""
    sd = R.uniform(0, 60); W = x1-x0; e = .003; D = math.hypot(yh, zR-zE); o_t = getattr(mb, 't', None); mb.t = tuple(a*b for a, b in zip(o_t or (1, 1, 1), (1.02*warm, .95*warm, 1.20*warm)))
    ease = lambda t: (math.sqrt(t*t+e)-math.sqrt(e))/(math.sqrt(1+e)-math.sqrt(e))
    def low(u, t):
        v = 1-ease(t); k = abs(2*u-1)**2.4; return Vector((lerp(x0, x1, u)+lean*(2*u-1)*abs(2*u-1)*max(0, v)**1.5, yh*t, lerp(zE, zR, v*abs(v)**.13)+sag*k*(.12+.88*v)))
    def nrm(u, t): a, b = low(u, t-.03), low(u, t+.03); q = b-a; return Vector((0, -q.z, q.y)).normalized()
    def dn(u, t): q = low(u, abs(t)+.04)-low(u, abs(t)-.04) if abs(t) > .05 else Vector((0, yh*.08, -.05)); q.x *= .5; q.normalize(); return Vector((q.x, q.y*(1 if t >= 0 else -1), q.z))
    def band(x, t):
        """Mano e posizione nella mano: 0 appena sotto il bordo di quella sopra, 1 sul proprio bordo."""
        d = abs(t)*courses+.20*n3((x*.9, t, sd), 1.)+.10*n3((x*3.1, t*.5, sd), 1.); k = min(courses-1, max(0, int(d))); return k, min(1, max(0, d-k))
    def lobe(x, t, k): return abs(math.sin(math.pi*(x+.20*n3((x*.6, t*1.8, sd), 1.)+k*.13)/.42+1.6*n3((x*.8, k*3.1, sd), 1.)))**.55
    amp = L3(1., .7, 0.)
    def skin(u, t):
        x = lerp(x0, x1, u); k, s_ = band(x, t); cp = max(0, min(1, (cap+.05*n3((x*2.7, sd, 1), 1.)-abs(t))/.03))
        return low(u, t)+nrm(u, t)*(T*lerp(.94, 1.08, abs(t))+amp*(.045*lobe(x, t, k)+.105*s_**1.6-.045)+.05*cp+.035*n3((x*.7, t*2, sd+4), 1.))
    def shade(u, t):
        x = lerp(x0, x1, u); k, s_ = band(x, t); a = lobe(x, t, k) if C.lod < 2 else .8
        c = lerp(.80, 1., a)*lerp(.70, 1., min(1, s_/.18) if k or t else 1)*(1+.10*n3((x*1.3, k*2.3+t, sd), 1.)); return (c*(1+.04*n3((x*.9, t*2, sd+9), 1.)), c, c*(.95+.05*n3((x*.5, t, sd+2), 1.)))
    D2 = 2*D; nu, nt = max(4, round(W/L3(.115, .30, .95))), 2*max(2, round(D/L3(.21, .42, .95)))
    tv = lambda t: abs(t)**.92*(1 if t >= 0 else -1); ts = [tv(-1+2*j/nt) for j in range(nt+1)]; us = [i/nu for i in range(nu+1)]
    out = lambda u, t: (Vector(((2*u-1), 0, 0)) if u in (0, 1) else Vector())+(dn(u, t) if abs(t) == 1 else Vector())
    jag = lambda u, t: .03+L3(.10, .08, .05)*abs(n3((u*W*2.3, t*D*2.3, sd+7), 1.))
    def top(u, t):
        p = skin(u, t); return p+out(u, t)*jag(u, t)-(nrm(u, t)*.05 if u in (0, 1) or abs(t) == 1 else Vector())
    m = nt+1; TU = lambda u, t: uv(THATCH, tri_wave((u*W+sd)/2.5), lerp(.71, .985, tri_wave((abs(t)*D+.35)/1.45)))
    mb.add([top(u, t) for u in us for t in ts], [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nt)], [TU(u, t) for u in us for t in ts], [shade(u, t) for u in us for t in ts])
    ring = [(u, -1) for u in us]+[(1, t) for t in ts[1:]]+[(u, 1) for u in us[::-1][1:]]+[(0, t) for t in ts[::-1][1:]]                 # bordo: gronda, fianco, gronda, fianco
    n = len(ring); d_ = [0.]
    for (a, b), (c, d) in zip(ring, ring[1:]): d_.append(d_[-1]+(low(a, b)-low(c, d)).length)
    P0 = [top(u, t) for u, t in ring]; PL = [low(u, t) for u, t in ring]; ot = [out(u, t) for u, t in ring]
    rows = [(P0, .90, .985), ([a.lerp(b, .30)+o*.055 for a, b, o in zip(P0, PL, ot)], .80, .90), ([a.lerp(b, .72)+o*.02 for a, b, o in zip(P0, PL, ot)], .62, .79), ([b-o*.05 for b, o in zip(PL, ot)], .40, .71)][::L3(1, 1, 3)]; q = len(rows)
    rib = [1-.22*abs(math.sin(x*7.3+2*math.sin(x*1.9))) for x in d_]
    mb.add([r[0][i] for i in range(n) for r in rows], [(i*q+j, i*q+j+1, (i+1)*q+j+1, (i+1)*q+j) for i in range(n-1) for j in range(q-1)], [uv(THATCH, tri_wave(d_[i]/2.2), r[2]) for i in range(n) for r in rows], [r[1]*(rib[i] if C.lod < 2 else .9) for i in range(n) for r in rows])
    a_, b_ = max(2, nu//L3(6, 4, 2)), max(2, nt//2); b_ += b_ % 2; sheet(mb, lambda u, v: low(u, tv(2*v-1)), a_, b_, THATCH, .42, lambda u, v: (tri_wave(u*W/2.2), .72+.25*tri_wave(v*3)), flip=True)
    X_ = Vector((1, 0, 0))
    def tone(k=1.): a = k*R.uniform(.84, 1.10); w_ = R.uniform(-.03, .05); return (a*(1+w_), a, a*(1-w_*1.5))
    def lay(u, t, L, w, th, k=1., up=0.):
        p = skin(u, t)+nrm(u, t)*(up-.030); t1 = max(-1.04, min(1.04, t+(L/D if t > 0 else -L/D))); d = skin(u, t1)-p+X_*R.gauss(0, .06)*L; d.normalize(); s_ = (X_-d*d.x).normalized(); _sthatch_kite(mb, p, d, s_, nrm(u, t), L, w, th, tone(k))
    if C.lod < 2:
        ar = W*D2; K = L3(1., .30, 0)
        for i in range(int(ar*7*K)): lay(R.uniform(.01, .99), R.choice((-1, 1))*R.uniform(.05, .90), R.uniform(.45, .95), R.uniform(.09, .19)*L3(1, 1.5, 1), .030)                         # ciocche lunghe posate
        for sg in (-1, 1):
            for k in range(1, courses):                                                                       # bordo sfrangiato di ogni mano
                for i in range(int(W*8*K)):
                    x = R.uniform(x0, x1); t = (k-.20*n3((x*.9, k/courses*sg, sd), 1.)-.10*n3((x*3.1, k/courses*.5*sg, sd), 1.))/courses-R.uniform(.02, .10); lay((x-x0)/W, sg*max(.03, t), R.uniform(.24, .50), R.uniform(.07, .15)*L3(1, 1.7, 1), .040, 1.03)
        for i in range(int(ar*4*K)) if C.lod == 0 else ():                                                    # tratti scuri di pennello tra le ciocche
            u, t = R.uniform(.02, .98), R.choice((-1, 1))*R.uniform(.10, .92); p = skin(u, t)+nrm(u, t)*.012; d = dn(u, t); d = (d+X_*R.gauss(0, .06)).normalized(); s_ = (X_-d*d.x).normalized(); L = R.uniform(.16, .42); w = R.uniform(.012, .026)
            F = (0, 1, 2) if (d*L).cross(s_*w).dot(nrm(u, t)) < 0 else (2, 1, 0); mb.add([p-s_*w/2, p+d*L, p+s_*w/2], [F, ], [uv(THATCH, .3, .75), uv(THATCH, .31, .75), uv(THATCH, .3, .8)], [(.40, .33, .28)]*3)
        for i in range(int(W*13*K)): sg = R.choice((-1, 1)); lay(R.random(), sg*R.uniform(.005, .04), R.uniform(.40, .62), R.uniform(.10, .18)*L3(1, 1.6, 1), .030, 1.0, .012)              # cappa del colmo
    if C.lod < 2:                                                                                                                              # frange: gronde e fianchi
        K = L3(1., .32, .12); wm = L3(1., 1.7, 2.6)
        for sg in (-1, 1):
            for lay_, (dt, lo, dens, sh) in enumerate(((.10, .02, 13, 1.0), (.0, .42, 11, .80), (.0, .75, 7, .62))):
                for i in range(int(W*dens*K)):
                    u = R.random(); t = sg*(1-R.uniform(.3, 1)*dt/D*2.2); p = skin(u, t).lerp(low(u, t), lo)+dn(u, sg)*(0 if dt else .06); d = (dn(u, sg)*(1 if dt else .55)+Vector((R.gauss(0, .10), 0, -.10 if dt else -.65))).normalized(); s_ = (X_-d*d.x).normalized()
                    nn = d.cross(s_); nn = nn if nn.z > 0 else -nn; L = (.24*dt/.10 if dt else 0)+R.uniform(.16, .34)+.10*max(0, n3((u*W*1.7, sg*3, sd), 1.)); _sthatch_kite(mb, p, d, s_, nn, L, R.uniform(.055, .13)*wm, .03, tone(sh), mat=1)
        for u in (0, 1):
            ox = Vector((2*u-1, 0, 0))
            for i in range(int(D2*L3(26, 8, 0))):
                t = R.choice((-1, 1))*R.uniform(.07, 1); lo = R.choice((0, 0, .35, .6)); p = skin(u, t).lerp(low(u, t), lo)-ox*(.16 if not lo else .06); d = (ox*(1 if not lo else .5)+dn(u, t)*R.uniform(.5, 1.1)+Vector((0, 0, -.12))).normalized(); nn = nrm(u, t) if not lo else (ox+nrm(u, t)*.3).normalized(); s_ = d.cross(nn).normalized()
                _sthatch_kite(mb, p, d, s_, nn, R.uniform(.20, .38), R.uniform(.05, .11)*wm, .025, tone(1. if not lo else .78), mat=1)
    mb.t = o_t
    if rods and C.lod < 2:                                                                                                                      # pertica che ferma la cappa, legata con corde a cavallo del colmo
        k = L3(9, 4, 1); tr = cap+.035
        for sg in (-1, 1): cord(mb, [skin(i/k, sg*(tr+.018*math.sin(i*2.1+sg)))+nrm(.5, sg*tr)*.03 for i in range(k+1)], .034, '#B98A50')
        for i in range(rods): u = (i+.55)/rods; cord(mb, [skin(u+.012*math.sin(j*1.7+i), tr*1.12*(2*j/L3(8, 4, 1)-1))+nrm(u, tr*(2*j/L3(8, 4, 1)-1))*.03 for j in range(L3(9, 5, 2))], .028, '#A8763E')
    with tint(mb, _SH_HORN):                                                                                                                    # travi di bordo: salgono sotto la paglia e si incrociano oltre il colmo
        for u in (0, 1):
            for sg in (-1, 1):
                a, b = low(u, sg*.97), low(u, sg*.12); b.z += .02; d = (b-a).normalized(); ox = -(2*u-1)*(.10+.09*(sg > 0)); L = (b-a).length; a.x += ox; b.x += ox; d.z += .05; d.normalize(); q0, q1 = a, b+d*(.12*yh+horn+T); log(mb, R, q0, q1, .078, .108, wob=.05, seg=L3(6, 3, 2))
    return low, skin
def _sh_slab_legs(mb, R, xs, ys, F, r=.082):
    """Pali esili e alti, saette corte sotto il solaio e due sole diagonali."""
    with tint(mb, _SH_POLE):
        for i, x in enumerate(xs):
            for j, y in enumerate(ys): log(mb, R, (x+R.gauss(0, .035), y+R.gauss(0, .035), -2.), (x, y, F-.12), r*1.10, r*.92, wob=.14, seg=L3(6, 3, 1), ends=(0, 0)); wrap(mb, x, y, F-.40, r*1.12, 3) if (i+j) % 2 == 0 else None
        if F > 2:
            for y in (ys[0], ys[-1]):
                for x, sg in ((xs[0], 1), (xs[-1], -1)): log(mb, R, (x, y, F-.95), (x+sg*.62, y, F-.24), .045, wob=.12, seg=2)
            for x in (xs[0], xs[-1]): log(mb, R, (x, ys[0], F-.95), (x, ys[0]+.62, F-.24), .045, wob=.12, seg=2)
            log(mb, R, (xs[0], ys[-1]+.10, .5), (xs[1], ys[-1]+.10, F-.5), .042, wob=.12); log(mb, R, (xs[-1]+.10, ys[1], .5), (xs[-1]+.10, ys[-1], F-.5), .042, wob=.12)
def _sh_leg_boxes(xs, ys, F): return [((x-.12, y-.12, -2.), (x+.12, y+.12, F-.1)) for x in xs for y in ys]
def _sh_landing(mb, R, x, y1, w=1.7, d=1.5, z=.12):
    """Approdo ai piedi della scala: pedana di assi su pali corti, un palmo sopra l'acqua; a terra e' il tavolato davanti a casa. Rende la scatola."""
    x0, x1, y0 = x-w/2, x+w/2, y1-d; planks_y(mb, R, x0, x1, y0, y1, z)
    with tint(mb, BOAT2): [log(mb, R, (x0-.08, y, z-.15), (x1+.08, y, z-.15), .07, wob=.10) for y in (y0+.18, y1-.18)]
    with tint(mb, _SH_POLE):
        for sx in (x0+.12, x1-.12):
            for y in (y0+.18, y1-.18): log(mb, R, (sx, y, -1.6), (sx, y, z-.10), .075, .07, wob=.12, seg=1, ends=(0, 0))
        log(mb, R, (x1+.02, y0+.10, -1.6), (x1+.05, y0+.10, z+.86), .075, .065, wob=.12)                                                       # bitta: qui si lega la barca
    wrap(mb, x1+.045, y0+.10, z+.62, .085, 3); return ((x0, y0, -.9), (x1, y1, z))
def _srail(mb, R, a, b, h=.92, k=None):
    """Parapetto di pertiche sottili."""
    a, b = Vector(a), Vector(b); U = Vector((0, 0, h)); L = (b-a).length; k = k or max(1, round(L/1.0))
    with tint(mb, '#A98258'):
        e = (b-a).normalized()*.10; log(mb, R, a+U-e, b+U+e, .036, .032, wob=.12); log(mb, R, a+U*.52, b+U*.50, .022, wob=.12, seg=2)
        for i in range(k+1): p = a+(b-a)*i/k; log(mb, R, p-Vector((0, 0, .08)), p+U*R.uniform(1.03, 1.10), .036, wob=.12, seg=2)
def _spumpkin(mb, x, y, z, r=.17, col='#D9772E'):
    """Zucca a spicchi col picciolo."""
    n = L3(16, 10, 6); P_ = ((.30, .02), (.86, .20), (1., .48), (.80, .78), (.30, .90), (.0, .80)); vs, cs = [], []
    for k, h in P_:
        for i in range(n): a = 2*math.pi*i/n; q = k*r*(1 if i % 2 else L3(.88, .92, 1)); vs.append((x+math.cos(a)*q, y+math.sin(a)*q, z+h*r*1.5)); cs.append((1 if i % 2 else .74)*lerp(.7, 1, h/.9))
    with tint(mb, col): mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(P_)-1) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)
    if C.lod < 2: 
        with tint(mb, '#7E7A44'): log(mb, random.Random(3), (x, y, z+r*1.18), (x+.03, y, z+r*1.62), .022, .015, seg=1)
def _sh_lantern(mb, R, x, y, z, wall):
    """Lanterna su un braccio che esce dal muro (y = wall)."""
    with tint(mb, _SH_WOOD): log(mb, R, (x, wall+.04, z+.215), (x, y-.14, z+.225), .038, wob=.08, seg=1); log(mb, R, (x, wall+.02, z-.16), (x, y+.10, z+.20), .024, wob=.06, seg=1) if C.lod < 2 else None
    lantern(mb, R, x, y, z)
def _sh_pipe(mb, R, x, y, z0, z1, r=.115):
    with put(mb, x, y, z0, 0, 1.5), tint(mb, '#A0664A'): h = z1-z0; lathe(mb, [(r*1.15, 0, .6), (r, .16, .9), (r*.95, h-.24, 1), (r*1.45, h-.18, 1.05), (r*1.5, h-.06, 1), (r*1.1, h, 1), (r*.7, h-.02, .3)], PLASTER, n=L3(10, 7, 5))
def _sh_walls(mb, R, X, Y, z, H, wins=(), doors=(), col=_SH_CREAM, wood=_SH_WOOD, bays=(1, 1), posts=()):
    """Quattro muri d'intonaco calmo: pilastri agli angoli, pochi montanti, porte e finestre nei punti di sempre. posts: (lato, x)."""
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with thick(1.15): timber_wall(mb, R, w, H, z, col, bays[q % 2], brace=(), wood=wood)
            with tint(mb, wood): [beam(mb, R, (p[1], z+.1), (p[1], z+H-.1), .13) for p in posts if p[0] == q]
            for d in doors:
                if d[0] == q:
                    with put(mb, d[1], -.04, z), tint(mb, _SH_AQUA): door(mb, R, .92, 1.88, arch=False, col=d[2] if len(d) > 2 else '#3F9A88', stones=False, step=False)
            for v in wins:
                if v[0] == q:
                    with put(mb, v[1], -.07, z+(v[2] if len(v) > 2 else .88)): win(mb, R, .66, .74, frame=_SH_AQUA if q % 2 == 0 else wood, shutters='#46A08E' if len(v) < 4 or v[3] else None, lit=True)
def _sh_cabin(mb, R, X, Y, z, H, rise, front='gable', over=.70, end=.66, hatch=None, dz=.0, roof=None, **k):
    """Casa col tetto di paglia: come cabin() di marsh.py, con timpani di assi argentate. hatch: 'shut' sportello, 'lit' finestrella, None assi intere."""
    _sh_walls(mb, R, X, Y, z, H, **k); g = front == 'gable'; hw, hl = (X, Y) if g else (Y, X); top = z+H; zR = top+rise; zE = zR-rise*(hw+over)/hw+.12+dz
    with put(mb, 0, 0, 0, 90 if g else 0): low, skin = _sthatch_gable(mb, R, -hl-end, hl+end, hw+over, zE, zR+.02, **(roof or {}))
    zh = top+rise*.26; u_ = lambda sg: .5+sg*hl/(2*(hl+end)); rake = lambda sg: (lambda x: max(top, low(u_(sg), max(-1, min(1, x/(hw+over)))).z))      # intradosso della paglia sul piano del timpano
    for sg in (-1, 1):
        fr = sg < 0 or not g; hh = hatch if fr else None
        with put(mb, 0 if g else sg*hl, sg*hl if g else 0, 0, (0 if sg < 0 else 180) if g else 90*sg):
            wall_boards(mb, R, -hw, hw, -.05, top-.06, lambda x, f=rake(sg): f(x)+.10, _SH_BOARD, w=.21, gaps=[(-.24, .24, zh, zh+.60)] if hh else ())
            f = rake(sg); quad(mb, [(-hw, .02, top), (hw, .02, top)]+[(x*hw, .02, f(x*hw)+.05) for x in (1, .5, .25, .1, 0, -.1, -.25, -.5, -1)], PLASTER, (.20, .15, .11), [(.5, .5)]*11)
            if hh == 'lit': glow(mb, R, 0, -.06, zh, .46, .56, False)
            elif hh:
                with tint(mb, '#9A7450'): [plank(mb, R, (x, -.075, zh+.30), (.21, .05, .62), long=2) for x in (-.11, .11)]; [plank(mb, R, (0, -.11, zh+q), (.46, .03, .07)) for q in (.12, .48)]
                with tint(mb, _SH_WOOD): [plank(mb, R, (s_*.27, -.09, zh+.30), (.07, .08, .72), long=2) for s_ in (-1, 1)]; [plank(mb, R, (0, -.10, zh+q), (.70, .10, .08)) for q in (-.04, .64)]
            with tint(mb, _SH_WOOD):
                log(mb, R, (-hw-.14, -.10, top+.0), (hw+.14, -.10, top+.0), .088, wob=.10)
                for y_, z_ in ((0, rise-.10), (-hw*.52, rise*.48-.10), (hw*.52, rise*.48-.10)): log(mb, R, (y_, .05, top+z_), (y_, -end+.05, top+z_+.04), .055, wob=.08, seg=1) if C.lod < 2 else None   # teste degli arcarecci che reggono lo sporto
    return zR, low, skin
def _sh_wallnet(mb, R, x, y, z, w=.46, h=.85, seed=0.):
    """Rete raccolta a sacco, appesa a un chiodo."""
    web(mb, R, lambda u, v: Vector((x+(u-.5)*w*(.18+1.1*math.sin(math.pi*min(1, v*.86))**.8), y-.05-.13*math.sin(math.pi*v*.9)*math.sin(math.pi*u), z-h*v*(1-.10*math.sin(u*9+seed)))), 7, 8, floats=1)
def marsh_house_small(R):
    """Casetta del pescatore: piano a 3 m, timpano con lo sportello del fieno, facciata velata di verde, reti appese e scala a pioli."""
    mb = MB(); F = 3.; X, Y = 1.65, 1.6; x0, x1, y0, y1 = -2.15, 2.15, -3.0, 2.0; xs, ys = (-1.85, 0, 1.85), (-2.7, -.5, 1.7); _sh_slab_legs(mb, R, xs, ys, F); slab(mb, R, x0, x1, y0, y1, F)
    zR, low, skin = _sh_cabin(mb, R, X, Y, F, 2.05, 1.78, over=.72, end=.80, dz=.10, hatch='shut', doors=((0, 2.35),), wins=((0, .95), (1, 1.6), (3, 1.6)), col=_SH_WASH, roof=dict(sag=.30, T=.31, courses=2, lean=.24, horn=.38))
    _srail(mb, R, (x0+.1, y0+.1, F), (.35, y0+.1, F), .92, 2); _srail(mb, R, (1.25, y0+.1, F), (x1-.1, y0+.1, F), .92, 1); _srail(mb, R, (x0+.1, y0+.1, F), (x0+.1, -Y, F), .92, 1); _srail(mb, R, (x1-.1, y0+.1, F), (x1-.1, -Y, F), .92, 1)
    ladder(mb, R, (.8, y0-.95, .12), (.8, y0-.02, F+.85), .56); land = _sh_landing(mb, R, .8, y0-.35); _sh_pipe(mb, R, .75, .75, F+2.7, zR+.95); _sh_lantern(mb, R, -.02, -Y-.34, F+1.78, -Y)
    hung_net(mb, R, x0+.2, -.6, y0+.06, F+.88, 1.7, 1.); _sh_wallnet(mb, R, 1.42, -Y-.02, F+1.72, .34, .8)
    with put(mb, X, 0, 0, 90): _sh_wallnet(mb, R, -1.10, -.02, F+1.75, .5, .95, 2.)
    with tint(mb, _SH_POLE): log(mb, R, (-1.62, -Y-.40, F+1.80), (-.30, -Y-.40, F+1.80), .026, wob=.1); [log(mb, R, (x, -Y+.02, F+1.80), (x, -Y-.46, F+1.80), .024, wob=.06, seg=1) for x in (-1.52, -.40)]
    fishes(mb, R, (-1.45, -Y-.40, F+1.78), (-.45, -Y-.40, F+1.78), 4, .30)
    goods(mb, R, F+.01, (('barrel', -1.7, -2.45), ('basket', -1.05, -2.2), ('trap', 1.70, -2.40))); _spumpkin(mb, -.55, -2.35, F, .17); _spumpkin(mb, -.25, -2.55, F, .13, '#E0933C'); _spumpkin(mb, 1.62, -1.92, F, .15)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(1.6, 2.6), R.uniform(-2.4, 2.2)) for _ in range(14)], 1.4)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, zR-.4)), land]+_sh_leg_boxes(xs, ys, F)
def marsh_house_gable(R):
    """Casa col gran timpano: assi argentate intere fino al colmo, porta verde acqua sotto la lanterna, ballatoio su tre lati."""
    mb = MB(); F = 3.; X, Y = 2.35, 2.0; x0, x1, y0, y1 = -3.5, 3.5, -3.35, 2.4; xs, ys = (-3.15, -1.05, 1.05, 3.15), (-3.0, -.4, 2.05); _sh_slab_legs(mb, R, xs, ys, F, .088); slab(mb, R, x0, x1, y0, y1, F)
    zR, low, skin = _sh_cabin(mb, R, X, Y, F, 2.25, 2.35, over=.74, end=.78, dz=.10, doors=((0, 2.95),), wins=((0, 1.05), (1, 1.1), (1, 2.9), (3, 1.2), (3, 2.8)), bays=(1, 2), posts=((0, 2.08),), roof=dict(sag=.38, T=.33, courses=3, lean=.32, rods=0, horn=.46))
    _srail(mb, R, (x0+.1, y0+.1, F), (-.55, y0+.1, F), .95, 3); _srail(mb, R, (.65, y0+.1, F), (x1-.1, y0+.1, F), .95, 3); [_srail(mb, R, (sg*(x1-.1), y0+.1, F), (sg*(x1-.1), y1-.2, F), .95, 5) for sg in (-1, 1)]
    ladder(mb, R, (.05, y0-1.0, .12), (.05, y0-.02, F+.9), .60); land = _sh_landing(mb, R, .05, y0-.40); _sh_lantern(mb, R, 1.42, -Y-.42, F+1.86, -Y); _sh_pipe(mb, R, -1.0, .9, F+3.0, zR+.75, .12)
    hung_net(mb, R, x0+.3, -1.5, y0+.06, F+.92, 1.7, 2.); draped(mb, R, 2.4, y0+.1, F+.97, .7, .62, '#5E9384', '#D9D0A8')
    with tint(mb, _SH_POLE): log(mb, R, (X+.42, -1.8, F+2.0), (X+.42, 1.5, F+2.0), .030, wob=.1); [log(mb, R, (X-.02, y, F+2.0), (X+.48, y, F+2.0), .026, wob=.06, seg=1) for y in (-1.6, 1.3)]
    fishes(mb, R, (X+.42, -1.4, F+1.97), (X+.42, 1.1, F+1.97), 6, .36)
    goods(mb, R, F+.01, (('barrel', -2.0, -2.40), ('barrel', -2.95, -2.75), ('barrel', 1.98, -2.40), ('crate', 2.95, -2.3), ('basket', 2.9, -1.5), ('trap', -2.95, -.6), ('trap', -2.95, .35), ('rope', 1.4, -2.9)))
    for x, y, r in ((2.42, -2.55, .18), (2.36, -2.92, .13), (-1.45, -2.45, .16), (2.95, .2, .19), (2.92, .62, .14)): _spumpkin(mb, x, y, F, r, R.choice(('#D9772E', '#E0933C')))
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(2.6, 3.9), R.uniform(-2.8, 2.6)) for _ in range(18)], 1.5)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, zR-.6)), ((x0, y0, F), (-.55, y0+.18, F+1)), ((.65, y0, F), (x1, y0+.18, F+1)), ((x0, y0, F), (x0+.18, y1, F+1)), ((x1-.18, y0, F), (x1, y1, F+1)), land]+_sh_leg_boxes(xs, ys, F)
def marsh_house_two(R):
    """Casa a due livelli: bottega a 1,2 m e abitazione a 3,6 m, gronda bassa sul fronte, pilastri verde acqua, colmo fermato da pertiche e corde."""
    mb = MB(); F, F2 = 1.2, 3.62; X, Y = 2.35, 1.75; x0, x1, y0, y1 = -3.2, 3.2, -4.3, 2.1; xs, ys = (-2.9, -.95, .95, 2.9), (-4.0, -.9, 1.8); _sh_slab_legs(mb, R, xs, ys, F, .10); slab(mb, R, x0, x1, y0, y1, F); post = '#80937C'
    _sh_walls(mb, R, X, Y, F, F2-F-.10, doors=((0, 1.15), ), wins=((0, 3.35, .80, False), (1, 1.7, .8), (3, 1.75, .8)), bays=(2, 1), wood=post); yb = -Y-1.25
    with tint(mb, _SH_POLE):
        for x in (-2.2, -.75, .75, 2.2): log(mb, R, (x, yb-.12, F2-.22), (x, Y, F2-.22), .09, wob=.12); log(mb, R, (x, -Y-.06, F2-1.0), (x, yb+.22, F2-.30), .06, wob=.14, seg=2) if abs(x) > 1 else None
        for x in (-2.38, 2.38): log(mb, R, (x, yb+.20, F-.1), (x, yb+.20, F2-.24), .10, .085, wob=.16)                                             # ritti del ballatoio, come nella tavola
    for x in (-2.38, 2.38): wrap(mb, x, yb+.20, F2-.42, .105, 3)
    planks_y(mb, R, -X-.25, X+.25, yb, -Y+.05, F2-.06); quad(mb, [(-X, -Y, F2-.12), (X, -Y, F2-.12), (X, Y, F2-.12), (-X, Y, F2-.12)][::-1], W_NAT[1], .5)
    zR, low, skin = _sh_cabin(mb, R, X+.12, Y+.12, F2-.02, 2.42, 2.1, 'eave', over=.60, end=.62, dz=.16, hatch='lit', doors=((0, 2.5, '#A8794C'),), wins=((0, .95), (0, 3.9), (1, 1.9), (3, 1.9)), bays=(1, 1), wood=post, roof=dict(sag=.24, T=.35, courses=3, lean=.20, rods=5, horn=.36, cap=.20)); zb = F2-.05
    _srail(mb, R, (-X-.18, yb+.08, zb), (-.35, yb+.08, zb), .92, 2); _srail(mb, R, (.45, yb+.08, zb), (X+.18, yb+.08, zb), .92, 2); [_srail(mb, R, (sg*(X+.18), yb+.08, zb), (sg*(X+.18), -Y-.1, zb), .92, 1) for sg in (-1, 1)]
    ladder(mb, R, (.05, yb-.62, F), (.05, yb-.02, zb+.85), .56); stair(mb, R, (-2.45, y0-2.15, -.6), (-2.45, y0+.05, F), 1.1, ()); _sh_pipe(mb, R, 1.35, .75, F2+2.6, 9.62, .13); _sh_lantern(mb, R, 1.95, -Y-.36, F+1.72, -Y)
    with put(mb, 0, 0, 0): lantern(mb, R, X+.42, -Y-.42, F2+1.62)
    hung_net(mb, R, -X, -.6, yb+.04, zb+.88, 1.7, 3.); hung_net(mb, R, x1-1.0, x1-.1, y0+.4, F+1.5, 1.2, 5.)
    with tint(mb, _SH_POLE): [log(mb, R, (x, y0+.4, F-.1), (x, y0+.4, F+1.65), .042, wob=.16) for x in (x1-1.05, x1-.05)]; log(mb, R, (x1-1.15, y0+.4, F+1.58), (x1+.05, y0+.4, F+1.58), .034, wob=.12)
    with put(mb, -X, 0, 0, -90): _sh_wallnet(mb, R, 1.05, -.03, F+1.95, .55, 1.1, 1.)
    bunches(mb, R, (.6, yb+.5, F2-.12), (2.1, yb+.5, F2-.12), 5, ('#8C7A46', '#A98A4A', '#7E8F4E'))
    with tint(mb, _SH_POLE): log(mb, R, (.75, -Y-.36, F2+1.72), (2.35, -Y-.36, F2+1.72), .024, wob=.08); [log(mb, R, (x, -Y-.10, F2+1.72), (x, -Y-.42, F2+1.72), .022, wob=.05, seg=1) for x in (.85, 2.25)]
    bunches(mb, R, (.8, -Y-.36, F2+1.74), (1.45, -Y-.36, F2+1.74), 2, ('#A9743E', '#8C5A34')); fishes(mb, R, (1.7, -Y-.36, F2+1.70), (2.25, -Y-.36, F2+1.70), 2, .34)
    goods(mb, R, F+.01, (('barrel', 2.75, -2.1), ('barrel', 2.80, -2.85), ('crate', 1.75, -2.15), ('trap', -2.75, -1.35), ('rope', 1.7, -3.55))); goods(mb, R, zb+.01, (('basket', 1.9, -2.55), ('crate', 1.25, -2.62)))
    for x, y, z, r in ((1.15, -2.02, F, .17), (1.30, -2.34, F, .13), (2.35, -2.45, zb, .15), (-.72, -2.62, zb, .16)): _spumpkin(mb, x, y, z, r, R.choice(('#D9772E', '#E0933C')))
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(2.6, 3.7), R.uniform(-3.0, 2.4)) for _ in range(16)], 1.3)
    return mb, [((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, F2)), ((-X-.12, -Y-.12, F2), (X+.12, Y+.12, zR-.5)), ((-X-.25, yb, F2-.25), (X+.25, -Y, F2-.05)), ((-3.0, y0-2.15, -2.), (-1.9, y0, F), -.6, F)]+_sh_leg_boxes(xs, ys, F)+[((x-.12, yb+.08, F), (x+.12, yb+.32, F2-.25)) for x in (-2.38, 2.38)]
LATE.update({'marsh_house_small': marsh_house_small, 'marsh_house_gable': marsh_house_gable, 'marsh_house_two': marsh_house_two})
