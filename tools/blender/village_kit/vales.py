# ---------- borgo di montagna di Eight Vales (concept 06-eight-vales-borgo): tetti d'ardesia ricurvi con neve, telai verdi, porte rosse
JADE, VERM, CREAM, SLATE_, NATW, SNOW, STONE_ = '#3F7F5C', '#C4482E', '#E6D3AC', '#4A5A70', '#8A6A48', '#F1F4F6', '#CFC4AC'
def up_n(f, u, v):
    a, b, c = f(u, v), f(min(1, u+.01), v)-f(max(0, u-.01), v), f(u, min(1, v+.01))-f(u, max(0, v-.01)); n = b.cross(c).normalized(); return a, (n if n.z > 0 else -n)
def snow(mb, R, f, spots):
    """Neve sottile che resta sotto il colmo e sulle gronde: due fasce col bordo a lingue che segue le tegole, piu' avanzi sparsi nei giunti. spots serve solo a dire quanta (0 = niente)."""
    if not spots: return
    sd = R.uniform(0, 90); N = L3(64, 26, 9); m = L3(4, 2, 1); Lu = wide(f, .5); base = .085+.030*len(spots)
    def band(dep, at, sg):                                                                       # dep(u) = larghezza in v, at = quota v di partenza, sg = verso
        for i in range(N):
            u0, u1 = i/N, (i+1)/N; d0, d1 = dep(u0), dep(u1)
            if max(d0, d1) <= .012: continue
            vs, us, cs = [], [], []
            for u, d in ((u0, max(d0, .004)), (u1, max(d1, .004))):
                for k in range(m+2):
                    t = min(1, k/m); v = min(.995, max(.0, at+sg*d*t)); p, q = up_n(f, min(.995, max(.005, u)), v); h = (.050+.028*(1-t)) if k <= m else -.02; h = min(h, .02+d*1.2) if k <= m else h
                    vs.append(p+q*(.052+h)); us.append(uv(PLASTER, tri_wave(p.x/2.3+p.y/3), tri_wave(p.z/1.7))); cs.append((1.10, 1.12, 1.16) if k < m else (.94, 1.0, 1.10) if k == m else (.62, .72, .86))
            w = m+2; F = [(k, w+k, w+k+1, k+1) for k in range(m+1)]; a, b, c = vs[0], vs[w], vs[1]; ok = (b-a).cross(c-a).dot(up_n(f, (u0+u1)/2, max(.01, min(.99, at+sg*.01)))[1]) > 0
            with tint(mb, SNOW): mb.add(vs, F if ok else [g[::-1] for g in F], us, cs, smooth=False)
    n_ = lambda u, k, q: n3((u*Lu*k, q, sd), 1.)
    band(lambda u: max(0, base*(.95+1.3*n_(u, .55, 0)+.55*n_(u, 2.6, 3))-.035), .99, -1)
    band(lambda u: max(0, base*(.30+1.25*n_(u, .5, 7)+.45*n_(u, 2.4, 9))-.03), .012, 1)
    for _ in range(L3(int(Lu*4), int(Lu*1.5), 0)):                                                # avanzi: strisce basse lungo i giunti
        u, v = R.random()*.94+.03, R.choice((1-base*R.uniform(.9, 2.1), base*R.uniform(.5, 1.7))); du = R.uniform(.05, .20)/Lu; P_ = []
        if n_(u, .55, 0) < -.15: continue
        for du_, dv in ((-1, 0), (-.4, -.012), (.5, -.010), (1, .002), (.45, .016), (-.5, .014)): p, q = up_n(f, min(.99, max(.01, u+du*du_)), min(.99, max(.01, v+dv))); P_.append(p+q*.066)
        fl = (P_[1]-P_[0]).cross(P_[3]-P_[0]).dot(up_n(f, u, v)[1]) < 0
        with tint(mb, SNOW): mb.add(P_, [tuple(range(6))[::-1] if fl else tuple(range(6))], [uv(PLASTER, .5, .5)]*6, [(1.0, 1.05, 1.12)]*6, smooth=False)
def weathered(fn, moss=1., walls=1.):
    """Dopo la costruzione: muschio sulle facce di pietra rivolte in alto e nelle rientranze basse, colature, polvere e verde al piede sugli intonaci."""
    def go(R):
        out = fn(R); mb = out[0]; P0 = (PLASTER[0], PLASTER[1], PLASTER[0]+PLASTER[2], PLASTER[1]+PLASTER[3]); stone_ = [(q[0], q[1], q[0]+q[2], q[1]+q[3]) for q in S_PAINT]; inn = lambda u, q: q[0] <= u[0] <= q[2] and q[1] <= u[1] <= q[3]; seen = set(); green = {}
        for f, us in zip(mb.f, mb.uv):
            u = (sum(a[0] for a in us)/len(us), sum(a[1] for a in us)/len(us)); a, b, c = (Vector(mb.v[i]) for i in (f[0], f[1], f[2])); n = (b-a).cross(c-a)
            if n.length < 1e-9: continue
            n.normalize()
            if moss and any(inn(u, q) for q in stone_):
                m = sum((Vector(mb.v[i]) for i in f), Vector())/len(f)
                if n.z < .15 or (m.z > 1.4 and moss < 1.1): continue
                g = min(1, max(0, (n.z-.10)*1.2))*min(1, max(0, .22+1.5*n3(m, .9, 41)+.5*n3(m, 3.1, 43)))*moss
                for i in f: green[i] = max(green.get(i, 0), min(.95, g))
            elif walls and inn(u, P0) and abs(n.z) < .35:
                for i in f:
                    if i in seen: continue
                    seen.add(i); p = Vector(mb.v[i]); s_ = p.x+p.y*1.31; c_ = mb.c[i]
                    if min(c_) > 1.02 and max(c_)-min(c_) < .25: continue                                 # neve e luci restano pulite
                    st = min(1, max(0, n3((s_*3.1, p.z*.22, 0), 1., 45)*1.9+.10)); bl = min(1, max(0, n3(p, .75, 47)*1.5+.15)); ft = max(0, 1-p.z/(.75+.5*n3((s_*1.3, 0, 0), 1., 49))) if p.z < 1.4 else 0
                    k = walls; mb.c[i] = (c_[0]*(1-k*(.20*st+.10*bl+.30*ft)), c_[1]*(1-k*(.25*st+.13*bl+.20*ft)), c_[2]*(1-k*(.32*st+.20*bl+.44*ft)))
        for i, g in green.items(): c_ = mb.c[i]; mb.c[i] = (lerp(c_[0], c_[0]*.60, g), lerp(c_[1], c_[1]*.80, g), lerp(c_[2], c_[2]*.26, g))
        return out
    return go
def ridge_beam(mb, R, P_, r=.12, tip=.30, col='#7D6A55'):
    """Trave di colmo ricurva con le punte che si alzano."""
    with tint(mb, col):
        n = len(P_)-1; [log(mb, R, a, b, r, r, wob=.05, seg=1, ends=(0, 0)) for a, b in zip(P_, P_[1:])]
        for a, b in ((P_[1], P_[0]), (P_[-2], P_[-1])): d = (b-a).normalized(); q = b+d*.30+Vector((0, 0, tip*.45)); log(mb, R, b, q, r, r*.95, wob=.05, seg=1, ends=(0, 0)); log(mb, R, q, q+d*.18+Vector((0, 0, tip*.8)), r*.95, r*.6, wob=.05, seg=1)
def swept_gable(mb, R, x0, x1, yh, zE, zR, col=SLATE_, spots=((.25, .75, .16, .16), (.72, .30, .14, .20)), sag=.26, board=NATW, su=.40, sv=.32, lift=.24):
    """Due falde d'ardesia concave con colmo insellato e punte rialzate (colmo lungo X). spots = neve; la meta' cade sull'altra falda."""
    zE += lift; zR += lift; fs = [gable_f(x0, x1, sg*yh, zE, zR, sag, .20) for sg in (-1, 1)]                     # lift: la falda concava passa sopra travi e puntoni
    for i, f in enumerate(fs):
        roof_face(mb, R, f, 'slate', col, su=su, sv=sv, T=.13, curved=2); snow(mb, R, f, [q if not i else (1-q[0], min(.85, q[1]+.1), q[2], q[3]) for q in spots])
        with tint(mb, board):                                                                      # tavole di bordo sui timpani e in gronda
            for u in (0, 1): n = L3(5, 3, 2); d = Vector((-.05 if u == 0 else .05, 0, -.03)); P_ = [f(u, k/n)+d for k in range(n+1)]; [log(mb, R, a, b, .085, wob=.04, seg=1, ends=(q == 0, 0), flat=.7) for q, (a, b) in enumerate(zip(P_, P_[1:]))]
            for x in range(L3(7, 4, 0)): u = (x+.5)/7; a, b = f(u, 0), f(u, .22); log(mb, R, a+Vector((0, 0, -.17)), b+Vector((0, 0, -.19)), .055, wob=.05, seg=1)
    ridge_beam(mb, R, [Vector((lerp(x0-.04, x1+.04, i/6), 0, zR+sag*(2*i/6-1)**2+.09)) for i in range(7)])
def swept_hip(mb, R, a, b, ov, z, h, ta, tb, col=SLATE_, up=.34, spots=(), sides=(0, 1, 2, 3), cover='slate', **k):
    """Quattro falde concave con gli angoli che si alzano: da (a+ov, b+ov) in gronda a quota z fino a (ta, tb) a quota z+h."""
    z += .20
    for q, (rz, hw, hd, tw, td) in enumerate(((0, a, b, ta, tb), (90, b, a, tb, ta), (180, a, b, ta, tb), (270, b, a, tb, ta))):
        if q not in sides: continue
        with put(mb, 0, 0, 0, rz):
            f = lambda u, v: Vector(((2*u-1)*lerp(hw+ov, tw, v), -lerp(hd+ov, td, v)-.10*abs(2*u-1)**4*(1-v), z+h*v**1.25+up*abs(2*u-1)**3.4*(1-v)**2)); roof_face(mb, R, f, cover, col, su=k.get('su', .40), sv=k.get('sv', .32), T=.13, curved=2); snow(mb, R, f, [s_[1:] for s_ in spots if s_[0] == q])
            n = L3(5, 4, 2); P_ = [f(0, i/n)+Vector((0, 0, .07)) for i in range(n+1)]; d = (P_[0]-P_[1]).normalized()
            with tint(mb, '#7D6A55'): [log(mb, R, p, s_, .09, .09, wob=.05, seg=1, ends=(0, 0)) for p, s_ in zip(P_, P_[1:])]; log(mb, R, P_[0], P_[0]+d*.24+Vector((0, 0, .16)), .09, .06, wob=.05, seg=1)
            with tint(mb, NATW): m = L3(max(3, round(hw*2.2)), 4, 0); [log(mb, R, f((i+.5)/m, 0)+Vector((0, .02, -.17)), Vector(((2*(i+.5)/m-1)*hw, -hd+.08, z+h*.06)), .055, wob=.05, seg=1) for i in range(m)]
def panel_house(mb, R, X, Y, z, H, wins=(), doors=(), col=CREAM, wood=JADE, bays=(3, 3), stone_h=.45, shoji=()):
    """Muri chiari a telaio su zoccolo di pietra. wins: (lato, x, w, h[, imposte]); doors: (lato, x, colore); shoji: (lato, x, w) pannelli rossi."""
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with thick(1.10): timber_wall(mb, R, w, H, z, col, bays[q % 2], brace=(), wood=wood)
            with tint(mb, wood): beam(mb, R, (0, z+.62), (w, z+.62), .12, .13) if not any(d[0] == q for d in doors) else None; beam(mb, R, (-.05, z+H-.05), (w+.05, z+H-.05), .19, .20)
            if stone_h:
                with tint(mb, STONE_): carve_ = [(0, w)]; [stone_field(mb, R, a, b, z-.5, z+stone_h*.55, .10, row=(.20, .30), wd=(.3, .6), top_jag=.08) for a, b in ((-.05, next((d[1]-.62 for d in doors if d[0] == q), w+.05)), (next((d[1]+.62 for d in doors if d[0] == q), 9e9), w+.05)) if b-a > .3]
            for d in doors:
                if d[0] == q:
                    with put(mb, d[1], -.05, z): door(mb, R, .98, 1.95, arch=False, col=d[2], stones=False, step=False)
            for s_ in shoji:
                if s_[0] == q:
                    with tint(mb, VERM): plank(mb, R, (s_[1], -.10, z+1.02), (s_[2], .06, 1.75), long=2, bev=.01); [plank(mb, R, (s_[1], -.14, z+zz), (s_[2]*.9, .04, .06), long=0) for zz in (.35, 1.0, 1.65)]
            for v in wins:
                if v[0] == q:
                    with put(mb, v[1], -.07, z+.92): win(mb, R, v[2], v[3], frame=wood, lit=True, shutters=v[4] if len(v) > 4 else None, box=q == 0 and R.random() < .5)
def tri_front(mb, R, hw, rise, col=CREAM, wood=JADE, over=.0):
    """Timpano: intonaco, puntoni, monaco e catena."""
    rise += .12; gable_tri(mb, hw, rise, col)
    with tint(mb, wood): beam(mb, R, (-hw-.05, 0), (0, rise), .16, .20); beam(mb, R, (hw+.05, 0), (0, rise), .16, .20); beam(mb, R, (0, 0), (0, rise-.1), .13, .16); [beam(mb, R, (sg*hw*.5, 0), (sg*hw*.22, rise*.62), .10, .14) for sg in (-1, 1)]
def red_lantern(mb, R, x, y, z, s=1.):
    """Lanterna di carta rossa accesa: pieghe a soffietto, ghiere di ferro, nappa. Il filo arriva da se' fino al tetto o alla trave (hang_up)."""
    log_iron(mb, R, (x, y, z), (x, y, z+.22)); HANG.append(mb.M @ Vector((x, y, z+.22))); k = L3(9, 4, 2)
    fold = [(lerp(.075, .172, math.sin(math.pi*t)**.62)*(1 if C.lod or j % 2 else .93), .02+.29*t, lerp(.82, 1.12, math.sin(math.pi*t))*(1 if j % 2 or C.lod else .80)) for j, t in ((j, j/(2*k)) for j in range(2*k+1))]
    with put(mb, x, y, z-.34*s, 0, 0, 0, s):
        with tint(mb, '#E2562F'): lathe(mb, fold, FIRE, n=L3(14, 8, 5))
        lathe(mb, [(0, -.02, .8), (.08, -.02, .8), (.085, .0, 1), (.08, .03, .9)], IRON, n=L3(10, 6, 4)); lathe(mb, [(.08, .30, .8), (.09, .32, 1), (.08, .35, 1), (.03, .37, 1), (0, .37, 1)], IRON, n=L3(10, 6, 4))
        if C.lod == 0:
            with tint(mb, '#B8322A'):
                lathe(mb, [(0, -.10, .8), (.018, -.09, 1), (.022, -.07, 1), (.008, -.04, .9), (.008, -.01, .9)], PLASTER, n=6)
                for q in range(9): a = 2*math.pi*q/9; b = Vector((math.cos(a)*.012, math.sin(a)*.012, -.09)); w = Vector((-math.sin(a), math.cos(a), 0))*.006; e = Vector((math.cos(a)*.026, math.sin(a)*.026, -.22-.02*(q % 3))); mb.add([b-w, b+w, e+w, e-w], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [1., 1., .7, .7], smooth=False)
def bushes(mb, R, spots, cols=('#5F8A3C', '#7DA24C', '#46702F'), bloom=None):
    for x, y, z, s_ in spots:
        leaves(mb, R, (x, y, z+s_*.45), (s_*.62, s_*.55, s_*.50), int(170*s_), cols, .15)
        if bloom:
            with tint(mb, bloom):
                for _ in range(L3(int(34*s_), int(14*s_), 3)): a, h = R.uniform(0, 6.28), R.uniform(.1, 1.); p = Vector((x+math.cos(a)*s_*.66*(1-h*h*.6), y+math.sin(a)*s_*.60*(1-h*h*.6), z+s_*(.40+.55*h))); k = R.uniform(.04, .07); mb.add([p+Vector((-k, 0, 0)), p+Vector((0, -k, .02)), p+Vector((k, 0, .01)), p+Vector((0, k, .02)), p+Vector((0, 0, k*1.1))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [.8, .9, 1, .9, 1.2], smooth=False)
def loaves(mb, R, x, y, z, w=.7, d=.42, k=9):
    """Cesto piatto colmo di pani."""
    with put(mb, x, y, z): merge(mb, basket(R, w*.46, .13)); heap(mb, R, 0, 0, .15, w*.6, d*.7, '#D9964E', k, .10)
def bench_counter(mb, R, x, y, z, w=1.7, rz=0, goods_=2):
    with put(mb, x, y, z, rz):
        with tint(mb, '#A5774C'): [plank(mb, R, (0, yy, .74), (w, .26, .07), long=0) for yy in (-.14, .14)]; [plank(mb, R, (xx, -.24, .36), (w/max(2, round(w/.26))-.02, .05, .70), long=2) for xx in [lerp(-w/2, w/2, (i+.5)/max(2, round(w/.26))) for i in range(max(2, round(w/.26)))]]; [plank(mb, R, (sg*(w/2-.06), .20, .36), (.10, .10, .72), long=2) for sg in (-1, 1)]
        for i in range(goods_): loaves(mb, R, lerp(-w/2, w/2, (i+.5)/goods_), 0, .78, min(.75, w/goods_*.85))
def noren(mb, R, x, y, z, w, h, col, k=3):
    """Tenda da porta a teli."""
    log(mb, R, (x-w/2-.1, y, z), (x+w/2+.1, y, z), .03, wob=.04)
    for i in range(k):
        with put(mb, x-w/2+w*(i+.5)/k, y-.02, z): cloth(mb, R, w/k*.94, h*R.uniform(.9, 1.05), col, .03)
def blue_barrel(mb, R, x, y, z, r=.27, h=.68):
    with put(mb, x, y, z), tint(mb, '#7FA2C4'): barrel(mb, R, r, h)
def mountain_house_green(R):
    """Casa a telaio verde: timpano sul fronte, porta verde, gradini, lanterna rossa e arbusto fiorito."""
    mb = MB(); X, Y, z, H = 2.15, 2.0, .54, 2.15; panel_house(mb, R, X, Y, z, H, doors=((0, 2.75, '#2F6E4E'),), wins=((0, 1.15, .80, .72), (1, 1.2, .7, .75), (1, 2.8, .7, .75), (3, 2.0, .9, .75)), bays=(3, 3)); top = z+H; rise = 1.55
    with put(mb, 0, 0, 0, 90): swept_gable(mb, R, -Y-.75, Y+.45, X+.72, top-.42, top+rise+.12, spots=((.30, .22, .20, .16), (.78, .62, .15, .22), (.12, .74, .07, .16)))
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, top, rz): tri_front(mb, R, X, rise-.06)
    with put(mb, .62, 0, 0): steps_stone(mb, R, -Y-.08, 1.7, 3, .18, .32)
    red_lantern(mb, R, 1.75, -Y-.42, top-.55); bushes(mb, R, ((2.05, -Y-.75, 0, .85), (2.6, -Y-.2, 0, .65)), bloom='#D9533F'); merge(mb, pot(R, 1.2, True), -.55, -Y-.45); blue_barrel(mb, R, -1.75, -Y-.5, 0); merge(mb, pot(R, .9, True), -1.2, -Y-.5)
    cushions_(mb, R, [(R.uniform(-2.2, 2.2), R.choice((-Y-.22, Y+.2)), 0, R.uniform(.18, .34)) for _ in range(7)])
    return mb, [((-X-.05, -Y-.05, -.4), (X+.05, Y+.05, top+.8)), ((-.23, -Y-1.05, -.4), (1.47, -Y, 0), 0., z)]
def cushions_(mb, R, L_):
    [cushion(mb, R, Vector((x, y, z)), s_, R.choice(('#7E9443', '#8FA24C', '#6B8238'))) for x, y, z, s_ in L_[:L3(99, len(L_)//2, 2)]]
def mountain_house_red(R):
    """Casa chiara dalla porta rossa, gronda sul fronte e tettoia di assi sul fianco."""
    mb = MB(); X, Y, z, H = 2.0, 1.7, .36, 2.05; panel_house(mb, R, X, Y, z, H, doors=((0, 1.25, VERM),), wins=((0, 3.05, .62, .70), (3, 1.7, .7, .7), (2, 2., .8, .7)), wood='#8C7458', bays=(2, 2)); top = z+H; rise = 1.35
    swept_gable(mb, R, -X-.65, X+.65, Y+.68, top-.40, top+rise+.10, spots=((.80, .70, .12, .16),), sag=.34)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top, rz): tri_front(mb, R, Y, rise-.06, wood='#8C7458'); glow(mb, R, 0, -.05, .30, .36, .40, False)
    x0 = X+.05                                                                                    # tettoia
    with tint(mb, '#A9855A'):
        for y in (-1.45, .9): log(mb, R, (x0+1.55, y, -.3), (x0+1.5, y, 1.62), .075, wob=.14)
        log(mb, R, (x0+1.5, -1.65, 1.60), (x0+1.5, 1.1, 1.62), .065, wob=.1); [plank(mb, R, (x0+.84, lerp(-1.6, 1.1, (i+.5)/9), 1.86), (1.95, .28, .05), Matrix.Rotation(math.radians(16), 4, 'Y') @ Matrix.Rotation(R.gauss(0, .03), 4, 'X')) for i in range(9)]
        [plank(mb, R, (x0+1.5, lerp(-.2, .85, (i+.5)/5), .72), (.05, .19, 1.5+R.uniform(-.15, .1)), long=2) for i in range(5)]
    blue_barrel(mb, R, x0+.42, -1.0, 0, .30, .76); blue_barrel(mb, R, x0+1.02, -.75, 0, .24, .6)
    with put(mb, x0+.6, .3, 0): crate(mb, R, .6, .5)
    steps_ = [steps_stone(mb, R, -Y-.06, 1.5, 2, .18, .32)] if False else None
    with put(mb, -.75, 0, 0): steps_stone(mb, R, -Y-.06, 1.5, 2, .18, .32)
    bushes(mb, R, ((.75, -Y-.45, 0, .55), (-1.9, -Y-.45, 0, .6)), bloom='#E3B84E'); merge(mb, pot(R, 1.2), 1.45, -Y-.4); lantern(mb, R, -.1, -Y-.30, top-.35); cushions_(mb, R, [(R.uniform(-2., 3.), R.choice((-Y-.2, Y+.2)), 0, R.uniform(.16, .30)) for _ in range(7)])
    return mb, [((-X-.05, -Y-.05, -.4), (X+.05, Y+.05, top+.7)), ((X, -1.6, -.3), (X+1.65, 1.1, 1.75)), ((-1.5, -Y-.72, -.4), (0, -Y, 0), 0., z)]
def oven_mouth(mb, R, x, z, r=.42, st=STONE_):
    """Bocca di forno accesa: arco di conci chiari, brace e pani in cottura. Piano y = 0 del muro."""
    n = L3(10, 7, 5); P_ = [(-r, 0), (r, 0)]+[(r*math.cos(math.pi*i/n), .22+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    with put(mb, x, 0, z):
        with tint(mb, '#F0A048'): mb.add([(a, -.045, b) for a, b in P_]+[(0, -.045, .12)], [(q, (q+1) % len(P_), len(P_)) for q in range(len(P_))], [uv(FIRE, .15+.6*b/(r+.22), .5) for a, b in P_]+[uv(FIRE, .3, .5)], [(.95, .55, .30)]*len(P_)+[(1.5, 1.3, .9)], smooth=False); coal_bed(mb, R, 0, -.07, .0, r*.9, .07, .13)
        with tint(mb, st):
            k = L3(9, 7, 5)
            for i in range(k): a = math.pi*(i+.5)/k; chunk(mb, R, (math.cos(a)*(r+.13), -.10, .22+math.sin(a)*(r+.13)), (.27, .24, .27), False, C.lod == 0)
            for sg in (-1, 1): chunk(mb, R, (sg*(r+.13), -.10, .08), (.26, .24, .24), False, C.lod == 0)
            chunk(mb, R, (0, -.16, -.10), (2*r+.65, .36, .16), False, C.lod == 0)
        heap(mb, R, 0, -.14, .0, r*1.2, .12, '#C98442', 4, .10)
def mountain_bakery(R):
    """Il forno: volume d'argilla rossa, bocche accese sul fianco e sul fronte, tenda a strisce, bancone di pani."""
    mb = MB(); X, Y, H = 2.35, 1.75, 2.35; clay = '#D0603A'; clay_box(mb, R, -X, X, -Y, Y, -.4, H, clay, cap=False, p=16); rise = 1.45; top = H
    swept_gable(mb, R, -X-.60, X+.55, Y+.62, top-.40, top+rise+.10, spots=((.22, .60, .15, .24), (.42, .22, .14, .16), (.80, .72, .10, .14)), sag=.24)
    for x, rz in ((-X+.03, -90), (X-.03, 90)):
        with put(mb, x, 0, top, rz):
            with tint(mb, clay): gable_tri(mb, Y, rise+.10, clay)
            with tint(mb, NATW): beam(mb, R, (-Y-.05, 0), (0, rise+.08), .15, .18); beam(mb, R, (Y+.05, 0), (0, rise+.08), .15, .18)
            with put(mb, 0, -.05, .12): arch_win(mb, R, .52, .72, lit=True, st=STONE_)
    with put(mb, 0, -Y, 0): oven_mouth(mb, R, .95, 1.05, .40)
    with put(mb, -X, 0, 0, -90): oven_mouth(mb, R, 0, .80, .44)
    with put(mb, -1.25, -Y+.02, 0): door(mb, R, .95, 1.90, arch=False, col='#8A5A38', stones=True, step=True)
    with put(mb, .98, -Y-.02, 2.02): awning(mb, R, 2.1, 1.05, .42, '#D8603E', '#EAD9B4', 9)
    for sg in (-1, 1): log(mb, R, (.98+sg*1.0, -Y-1.0, -.1), (.98+sg*1.0, -Y-1.0, 1.62), .05, wob=.12)
    bench_counter(mb, R, 1.0, -Y-1.05, 0, 2.0, 0, 3)
    with put(mb, -.85, .55, top+rise*.45):
        with tint(mb, '#B9A890'): round_chimney(mb, R, .26, 1.45, .22)
    blue_barrel(mb, R, -.30, -Y-.55, 0); blue_barrel(mb, R, X+.45, -.9, 0, .30, .74)
    with put(mb, X+.55, .2, 0, 8):                                                                  # catasta per il forno
        for r_ in range(3): [log(mb, R, (-.35, -.42+.21*i+.10*(r_ % 2), .10+.18*r_), (.35, -.42+.21*i+.10*(r_ % 2), .10+.18*r_), .10, wob=.06, seg=1) for i in range(5-r_)]
    bushes(mb, R, ((-2.2, -Y-.55, 0, .6),), bloom='#E9D9C0'); cushions_(mb, R, [(R.uniform(-2.4, 2.4), R.choice((-Y-.15, Y+.15)), 0, R.uniform(.16, .28)) for _ in range(6)]); lantern(mb, R, -.55, -Y-.30, 2.05)
    return mb, [((-X, -Y, -.4), (X, Y, top+.8)), ((0, -Y-1.35, -.2), (2.0, -Y-.75, .85)), ((X+.1, -1.2, -.2), (X+.95, .7, .75))]
def mountain_corner_shop(R):
    """Bottega d'angolo: tetto a padiglione con timpano, due porte con tende e banchi di pane."""
    mb = MB(); X, Y, z, H = 2.45, 2.0, .54, 2.1; panel_house(mb, R, X, Y, z, H, doors=((0, 1.15, VERM), (1, 2.0, '#2F6E4E')), wins=((0, 3.5, .8, .75), (2, 2.4, .9, .75), (3, 2.0, .8, .75)), wood='#8C7458', bays=(3, 3)); top = z+H
    swept_hip(mb, R, X, Y, .78, top-.34, 1.10, 1.65, .85, spots=((0, .22, .25, .10, .22), (0, .80, .55, .08, .20), (1, .5, .7, .14, .16), (2, .4, .4, .15, .25)))
    zg = top-.34+1.02; swept_gable(mb, R, -1.80, 1.80, 1.05, zg-.12, zg+.98, spots=((.7, .55, .14, .22),), sag=.22)
    for x, rz in ((-1.42, -90), (1.42, 90)):
        with put(mb, x, 0, zg-.05, rz): tri_front(mb, R, .92, .92, wood=JADE)
    with put(mb, -1.30, 0, 0): steps_stone(mb, R, -Y-.08, 1.5, 3, .18, .32)
    with put(mb, 0, 0, 0, 90), put(mb, 0, 0, 0): steps_stone(mb, R, -X-.08, 1.5, 3, .18, .32)
    noren(mb, R, -1.30, -Y-.28, z+2.02, 1.15, .55, '#8E8C84', 3)
    with put(mb, 0, 0, 0, 90): noren(mb, R, 0, -X-.28, z+2.02, 1.2, .55, '#D9713A', 4)
    bench_counter(mb, R, 1.35, -Y-.62, 0, 1.5, 0, 2); bench_counter(mb, R, X+.68, -1.55, 0, 1.1, 90, 1); blue_barrel(mb, R, .15, -Y-.50, 0)
    with put(mb, X+.55, 1.55, 0): crate(mb, R, .75, .7)
    with put(mb, X+.55, 1.55, .72, 15): crate(mb, R, .6, .5)
    with put(mb, -X-.12, -1.0, .75, -90, -8), tint(mb, '#9A9484'): plank(mb, R, (0, 0, 0), (.9, .06, 1.3), long=2)
    red_lantern(mb, R, -.45, -Y-.5, top-.55); red_lantern(mb, R, X+.5, .85, top-.55); [log_iron(mb, R, (-2.1+.22*i, -Y-.10, z+1.75), (-2.1+.22*i, -Y-.16, z+1.55)) for i in range(2)]
    cushions_(mb, R, [(R.uniform(-2.6, 2.6), R.choice((-Y-.2, Y+.2)), 0, R.uniform(.16, .30)) for _ in range(8)])
    return mb, [((-X-.05, -Y-.05, -.4), (X+.05, Y+.05, top+1.2)), ((-2.05, -Y-1.05, -.4), (-.55, -Y, 0), 0., z), ((X, -.75, -.4), (X+1.05, .75, 0), z, 0., 'x'), ((.6, -Y-.95, -.2), (2.1, -Y-.3, .85))]
def mountain_teahouse(R):
    """La casa da te' del concept: due piani verdi con pannelli rossi, gronda ampia tra i piani, balcone e tetto a padiglione con timpano."""
    mb = MB(); X, Y, z, H = 3.05, 2.35, .54, 2.35; grn = '#3A7A56'
    base_ring(mb, R, -X-.55, X+.55, -Y-.55, Y+.55, z-.04, STONE_, .14); planks = None
    with tint(mb, STONE_):
        nx, ny = L3(11, 7, 3), L3(9, 6, 3); A, B_ = X+.60, Y+.60
        for i in range(nx):
            for j in range(ny):
                cx, cy = -A+(i+.5)*2*A/nx, -B_+(j+.5)*2*B_/ny
                if abs(cx) > X-.4 or abs(cy) > Y-.4:
                    with put(mb, cx, cy, z-.07, 0, -90): stone(mb, R, -A/nx, -B_/ny, 2*A/nx, 2*B_/ny, .08)
    panel_house(mb, R, X, Y, z, H, doors=((0, 4.1, VERM),), wins=((0, 2.75, .85, 1.0), (0, 5.4, .75, 1.0), (1, 1.2, .9, 1.0), (1, 3.5, .9, 1.0), (3, 1.2, .9, 1.0), (3, 3.5, .9, 1.0), (2, 1.6, .9, .9), (2, 4.4, .9, .9)), wood=grn, col='#4C8A66', bays=(5, 4), stone_h=0, shoji=((0, 1.35, 1.35), (1, 2.35, .95), (3, 2.35, .95)))
    za = z+H; swept_hip(mb, R, X, Y, .95, za-.34, .95, 2.35, 1.75, spots=((0, .15, .30, .08, .24), (0, .62, .42, .12, .18), (1, .6, .35, .14, .2), (3, .4, .4, .15, .2)), up=.42)
    zb = za+.80; X2, Y2 = 2.25, 1.65; planks_y(mb, R, -X2-.62, X2+.62, -Y2-.62, Y2+.62, zb+.08)
    with tint(mb, grn):
        for x, y, rz, L in face_sides(-X2-.55, X2+.55, -Y2-.55, Y2+.55):
            with put(mb, x, y, 0, rz): beam(mb, R, (-.05, zb+.02), (L+.05, zb+.02), .16, .18); rail(mb, R, (0, 0, zb+.09), (L, 0, zb+.09), .70, max(4, round(L/.75))); [log(mb, R, (0, 0, zb+.09+h), (L, 0, zb+.09+h), .03, wob=.04) for h in (.22,)]
    panel_house(mb, R, X2, Y2, zb+.08, 1.95, wins=((0, .62, .70, .85), (0, 3.85, .70, .85), (1, .8, .7, .85), (3, .8, .7, .85), (2, 1.2, .8, .85), (2, 3.3, .8, .85)), wood=grn, col='#4C8A66', bays=(4, 3), stone_h=0, shoji=((0, 1.70, .95), (0, 2.78, .95), (1, 2.35, 1.0), (3, 2.35, 1.0)))
    zc = zb+2.03; swept_hip(mb, R, X2, Y2, .88, zc-.32, .92, 1.55, .80, spots=((0, .25, .35, .10, .25), (0, .72, .25, .10, .18), (1, .5, .5, .16, .2), (2, .5, .4, .2, .2)), up=.42)
    zg = zc+.54; swept_gable(mb, R, -1.72, 1.72, 1.0, zg-.10, zg+1.0, spots=((.28, .5, .14, .25), (.8, .7, .08, .15)), sag=.24)
    for x, rz in ((-1.34, -90), (1.34, 90)):
        with put(mb, x, 0, zg-.03, rz): tri_front(mb, R, .88, .92, wood=grn, col='#D8C79A')
    with put(mb, 1.05, 0, 0): steps_stone(mb, R, -Y-.62, 2.0, 3, .18, .34)
    noren(mb, R, 1.05, -Y-.30, z+2.05, 1.25, .5, '#D14B34', 4)
    for x in (-2.9, .05, 2.05): red_lantern(mb, R, x, -Y-.62, za-.62, 1.2)
    bushes(mb, R, ((-2.6, -Y-.95, 0, .85), (-1.5, -Y-1.0, 0, .7), (3.4, -Y-.8, 0, .8)), bloom='#D9533F'); [merge(mb, pot(R, R.uniform(1., 1.3), True), x, -Y-.32, z) for x in (-2.75, -.55, 2.6)]
    with put(mb, -1.65, -Y-.33, z): plank(mb, R, (0, 0, .42), (1.3, .34, .07)); [log(mb, R, (sg*.5, 0, 0), (sg*.5, 0, .4), .06, seg=1) for sg in (-1, 1)]
    return mb, [((-X-.68, -Y-.68, -.4), (X+.68, Y+.68, z)), ((-X-.05, -Y-.05, z), (X+.05, Y+.05, za)), ((-X2-.62, -Y2-.62, za), (X2+.62, Y2+.62, zb+.08)), ((-X2, -Y2, zb), (X2, Y2, zc+.9)), ((.05, -Y-.62-1.05, -.4), (2.05, -Y-.62, 0), 0., z)]
def mountain_pavilion(R):
    """Padiglione ottagonale: base di pietra, finestre accese tutto attorno, tetto di tegole verdi e lanternino."""
    mb = MB(); r, z, H = 2.05, .60, 2.15; W = 2*r*math.sin(math.pi/8); ap = r*math.cos(math.pi/8); grn = '#3A7A56'
    with tint(mb, STONE_): drum(mb, R, r+.42, -.4, z-.03, n=8); drum_stones(mb, R, r+.45, -.4, z, .15, row=(.26, .36), wd=(.45, .85)); lathe(mb, [(r+.50, z-.10, .8), (r+.50, z, 1), (0, z+.01, 1)], S_PAINT[3], n=16, rep=5)
    for i in range(8):
        with put(mb, 0, 0, 0, 45*i), put(mb, 0, -ap, 0):
            with tint(mb, '#4C8A66'): quad(mb, [(-W/2, 0, z), (W/2, 0, z), (W/2, 0, z+H), (-W/2, 0, z+H)], PLASTER, 1.)
            with tint(mb, grn): beam(mb, R, (-W/2, z), (-W/2, z+H), .20, .22); beam(mb, R, (-W/2, z+.10), (W/2, z+.10), .16, .16); beam(mb, R, (-W/2, z+.66), (W/2, z+.66), .12, .15); beam(mb, R, (-W/2, z+H-.10), (W/2, z+H-.10), .20, .20)
            if i == 0:
                with put(mb, 0, -.05, z): door(mb, R, .92, 1.88, arch=False, col=VERM, stones=False, step=False)
            else: 
                with put(mb, 0, -.05, z+.76): win(mb, R, W*.60, 1.0, frame=grn, lit=True)
    top = z+H; n8 = lambda u: 1+.055*abs(((u*8+.5) % 1)*2-1)**3
    def f(u, v): a = 2*math.pi*u; q = lerp(r+.85, .50, v); k = n8(u); return Vector((math.cos(a)*q*(1+(k-1)*(1-v)*2), math.sin(a)*q*(1+(k-1)*(1-v)*2), top-.22+1.55*v**1.45+(k-1)*7*(1-v)**2))
    roof_face(mb, R, f, 'slate', '#458A64', su=.34, sv=.28, curved=4, T=.12)
    with tint(mb, '#3F6E54'):
        for i in range(8): u = (i+.5)/8 if n8((i+.5)/8) < n8(i/8) else i/8; P_ = [f(min(.9999, u), k/5)+Vector((0, 0, .06)) for k in range(6)]; [log(mb, R, p, q, .075, wob=.04, seg=1, ends=(0, 0)) for p, q in zip(P_, P_[1:])]; d = (P_[0]-P_[1]).normalized(); log(mb, R, P_[0], P_[0]+d*.2+Vector((0, 0, .16)), .075, .05, wob=.04, seg=1)
    zc = top+1.30
    with tint(mb, grn): drum(mb, R, .46, zc-.1, zc+.42, n=8)
    for i in range(L3(8, 8, 4)):
        with on_drum(mb, .48, 45*i, zc+.04), tint(mb, '#F0B24E'): quad(mb, [(-.10, -.02, 0), (.10, -.02, 0), (.10, -.02, .26), (-.10, -.02, .26)], LITC, .9)
    roof_face(mb, R, cone_f(.78, .07, zc+.36, .85, lambda v: (1-v)**1.5), 'slate', '#458A64', su=.26, sv=.2, curved=2, T=.07)
    with tint(mb, '#C9A24E'): lathe(mb, [(.09, zc+1.12, .8), (.16, zc+1.24, 1), (.10, zc+1.36, 1), (.06, zc+1.42, .9), (.09, zc+1.50, 1), (0, zc+1.68, 1)], PLASTER, n=L3(10, 7, 5))
    steps_stone(mb, R, -r-.40, 1.6, 3, .20, .32); bushes(mb, R, ((1.6, -r-.75, 0, .6), (-1.7, -r-.7, 0, .7)), bloom='#E3B84E'); red_lantern(mb, R, .75, -ap-.45, top-.5); red_lantern(mb, R, -.75, -ap-.45, top-.5)
    return mb, [((-r-.45, -r*.45-.2, -.4), (r+.45, r*.45+.2, z)), ((-r*.45-.2, -r-.45, -.4), (r*.45+.2, r+.45, z)), ((-r*.78, -r*.78, -.4), (r*.78, r*.78, z)), ((-r*.95, -r*.42, z), (r*.95, r*.42, top)), ((-r*.42, -r*.95, z), (r*.42, r*.95, top)), ((-r*.72, -r*.72, z), (r*.72, r*.72, top)), ((-.8, -r-.40-.96, -.4), (.8, -r-.40, 0), 0., z)]
def mountain_gatehouse(R):
    """Torretta d'ingresso al ponte coperto: muri chiari, porta rossa in alto sui gradini, finestrella ad arco."""
    mb = MB(); X, Y, z, H = 1.5, 1.4, .90, 2.35; col = CREAM
    with tint(mb, STONE_): [([put for _ in ()], None) for _ in ()]
    base_ring(mb, R, -X-.05, X+.05, -Y-.05, Y+.05, z, STONE_, .15); clay_box(mb, R, -X, X, -Y, Y, z-.1, z+H, col, cap=False, p=18); top = z+H
    with tint(mb, '#8C7458'):
        for x, y, rz, w in face_sides(-X, X, -Y, Y):
            with put(mb, x, y, 0, rz): beam(mb, R, (-.04, top-.06), (w+.04, top-.06), .20, .22); beam(mb, R, (.02, z), (.02, top), .15, .16)
    swept_hip(mb, R, X, Y, .60, top-.26, .95, .32, .25, spots=((1, .5, .3, .2, .2), (0, .25, .3, .12, .2)), up=.30)
    with tint(mb, '#7D6A55'): lathe(mb, [(.42, top+.62, .8), (.40, top+.78, 1), (.20, top+.86, 1), (.24, top+1.02, 1), (0, top+1.24, 1)], PLASTER, n=8)
    with put(mb, .1, -Y+.02, z): door(mb, R, 1.0, 1.9, arch=False, col=VERM, stones=False, step=False)
    with put(mb, -X+.02, 0, z+.85, -90): arch_win(mb, R, .5, .75, st=STONE_)
    with put(mb, X-.02, 0, z+.85, 90): arch_win(mb, R, .5, .75, st=STONE_)
    with put(mb, .1, 0, 0): steps_stone(mb, R, -Y-.10, 1.5, 5, .18, .32)
    with put(mb, -X-.30, -Y+.35, .9, -78, -12), tint(mb, '#9A7A54'): [plank(mb, R, (lerp(-.4, .4, (i+.5)/4), 0, 0), (.21, .05, 1.8), long=2) for i in range(4)]; [plank(mb, R, (0, -.05, zz), (.9, .05, .12)) for zz in (-.6, .6)]
    bushes(mb, R, ((1.3, -Y-.6, 0, .7), (-1.25, -Y-.6, 0, .6)), bloom='#D9533F'); lantern(mb, R, .85, -Y-.3, z+1.95); merge(mb, pot(R, 1.3), 1.75, -Y-.3)
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, z)), ((-X, -Y, z), (X, Y, top+.6)), ((-.65, -Y-1.7, -.4), (.85, -Y-.1, 0), 0., z)]
def mountain_covered_bridge(R):
    """Ponte coperto, modulo di 6 m lungo X, largo 2 m, calpestio a quota 0: parapetti a pannelli e tetto d'ardesia. Si ripete ogni 6 m."""
    mb = MB(); L, W, H = 3., 1.05, 2.25
    with tint(mb, NATW):
        for y in (-W, 0, W): log(mb, R, (-L, y, -.24), (L, y, -.24), .15, .15, wob=.04)
        for i in range(L3(24, 16, 8)): k = L3(24, 16, 8); x = lerp(-L, L, (i+.5)/k); plank(mb, R, (x, 0, -.05+R.uniform(-.006, .006)), (2*L/k-.015, 2*W+.30, .09), long=1)
        for x in (-L+.02, -1., 1., L-.02):
            for sg in (-1, 1): log(mb, R, (x, sg*W, -.3), (x, sg*W, H), .095, .09, wob=.05, seg=2)
        for x in (-1., 1.): log(mb, R, (x, -W-.1, H-.08), (x, W+.1, H-.08), .085, wob=.06); [log(mb, R, (x, sg*W, H-.75), (x, sg*.45, H-.12), .05, wob=.08, seg=1) for sg in (-1, 1)]
    for sg in (-1, 1):
        with put(mb, 0, sg*W, 0, 0 if sg < 0 else 180):
            with tint(mb, '#A98658'):
                for z_ in (.10, .62, 1.02): beam(mb, R, (-L, z_), (L, z_), .10, .13)
                for i in range(6): x = -L+i; plank(mb, R, (x+.5, 0, .36), (.86, .05, .46), long=0); [plank(mb, R, (x+.5+dx, 0, .82), (.06, .05, .36), long=2) for dx in (-.3, 0, .3)]; plank(mb, R, (x, -.02, .55), (.10, .11, 1.05), long=2)
                beam(mb, R, (-L, H-.02), (L, H-.02), .16, .18)
    fs = [gable_f(-L, L, s_*(W+.55), H-.06, H+1.16, 0, .20) for s_ in (-1, 1)]
    for i, f in enumerate(fs): roof_face(mb, R, f, 'slate', SLATE_, su=.40, sv=.32, T=.12, curved=1); snow(mb, R, f, ((.3, .6, .10, .2), (.68, .3, .12, .18)) if not i else ((.5, .5, .15, .25),))
    with tint(mb, '#7D6A55'): log(mb, R, (-L, 0, H+1.22), (L, 0, H+1.22), .11, .11, wob=.04)
    red_lantern(mb, R, 0, 0, H-.35)
    return mb, [((-L, -W-.1, -.35), (L, W+.1, 0)), ((-L, -W-.08, 0), (L, -W+.08, 1.1)), ((-L, W-.08, 0), (L, W+.08, 1.1)), ((-L, -W-.5, H), (L, W+.5, H+.75))]
def mountain_pillar(R):
    """Pilone di pietra per il ponte coperto: testa a -0,4 m, scende di 5 m."""
    mb = MB(); a, b = .62, 1.15; zt, zb = -.40, -5.4; bat = lambda z: (zt-z)*.05
    with tint(mb, STONE_):
        for q, (x, y, rz, w) in enumerate(face_sides(-a-.12, a+.12, -b-.12, b+.12)):
            with put(mb, x, y, 0, rz): stone_field(mb, R, -.06, w+.06, zb, zt, .16, row=(.30, .46), wd=(.45, .9))
        with put(mb, 0, 0, zt): [chunk(mb, R, (0, y, -.02), (2*a+.65, .82, .26), False, C.lod == 0) for y in (-.85, 0, .85)]
    drum_ = [quad(mb, [(-a, -b, zb), (a, -b, zb), (a, -b, zt), (-a, -b, zt)], DARK, .6)]
    with tint(mb, NATW): [log(mb, R, (sg*.55, y, -1.5), (sg*1.75, y, -.42), .10, wob=.08, seg=2) for sg in (-1, 1) for y in (-.8, .8)]
    cushions_(mb, R, [(R.choice((-1, 1))*(a+.20), R.uniform(-1.1, 1.1), R.uniform(-4.8, -.5), R.uniform(.14, .26)) for _ in range(6)])
    tufts_at(mb, R, -.9, .9, -b-.5, -b-.2, zb+.3, L3(9, 4, 2)); tufts_at(mb, R, -.6, .6, -b-.1, b+.1, zt+.10, L3(12, 5, 2))
    with put(mb, 0, -b-.14, -.35): falls(mb, R, 0, 0, .9, 2.2, 5, y=-.05, s=.13, seed=5)
    return mb, [((-a-.2, -b-.2, zb), (a+.2, b+.2, zt+.1))]
def mountain_house_balcony(R):
    """Casa alta sul dirupo: pianterreno di pietra e legno con porta verde, camera a sbalzo con balcone sul fianco destro."""
    mb = MB(); X, Y, z, H, H2 = 1.9, 1.75, .18, 2.15, 1.95; wd = '#8C7458'
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, w, H, z, CREAM, 3, brace=(), wood=wd)
            with tint(mb, STONE_): [stone_field(mb, R, a, b, -.4, h, .12, row=(.24, .34), wd=(.35, .7), top_jag=.2) for a, b, h in (((-.05, .75, 1.35), (1.95, w+.05, .85)) if q == 0 else ((-.05, w+.05, 1.0),))]
            if q == 0:
                with put(mb, 1.35, -.05, z): door(mb, R, 1.0, 1.9, arch=False, col='#2F6E4E', stones=False, step=True)
                with put(mb, 2.95, -.08, z+1.0): win(mb, R, .7, .7, frame=wd, lit=True)
            if q == 3:
                with put(mb, 1.75, -.08, z+1.05): win(mb, R, .7, .7, frame=wd, lit=True)
    z2 = z+H+.12; X2, Y2 = X+.18, Y+.18; xb = X2+1.05; planks_y(mb, R, -X2-.05, xb, -Y2-.05, Y2+.05, z2)
    with tint(mb, NATW):
        for y in (-Y2+.1, -.6, .6, Y2-.1): log(mb, R, (-X2-.12, y, z2-.20), (xb+.12, y, z2-.20), .11, wob=.08); log(mb, R, (X+.05, y, z2-1.25), (xb-.12, y, z2-.28), .07, wob=.1, seg=2)
    panel_house(mb, R, X2, Y2, z2, H2, wins=((0, 1.0, .72, .75, VERM), (0, 3.0, .72, .75), (3, 1.9, .8, .75), (2, 2.1, .8, .75)), doors=((1, 1.9, VERM),), wood=wd, bays=(4, 3), stone_h=0); top = z2+H2
    rail(mb, R, (X2+.05, -Y2+.02, z2), (xb-.08, -Y2+.02, z2), .90, 1); rail(mb, R, (xb-.08, -Y2+.02, z2), (xb-.08, Y2-.02, z2), .90, 4); rail(mb, R, (X2+.05, Y2-.02, z2), (xb-.08, Y2-.02, z2), .90, 1)
    [log(mb, R, (xb-.08, y, z2), (xb-.08, y, top-.05), .075, wob=.08) for y in (-Y2+.02, Y2-.02)]
    with put(mb, .42, 0, 0): swept_gable(mb, R, -X2-1.05, X2+1.15, Y2+.72, top-.42, top+1.50, spots=((.22, .35, .12, .22), (.55, .72, .16, .16), (.85, .28, .08, .18)), sag=.36)
    for x, rz in ((-X2, -90), (X2, 90)):
        with put(mb, x, 0, top, rz): tri_front(mb, R, Y2, 1.38, wood=wd); glow(mb, R, 0, -.05, .28, .40, .45, False)
    draped(mb, R, xb-.08, -.6, z2+.95, .6, .6, '#D9713A', '#EAD9B4') if False else None; merge(mb, pot(R, 1.1, True), xb-.35, .9, z2); lantern(mb, R, .25, -Y-.34, z+1.95); blue_barrel(mb, R, .45, -Y-.5, 0)
    red_lantern(mb, R, xb+.12, -Y2-.05, top-.65); bushes(mb, R, ((-1.75, -Y-.5, 0, .65), (2.0, -Y-.45, 0, .55)), bloom='#E3B84E'); cushions_(mb, R, [(R.uniform(-2., 2.), R.choice((-Y-.2, Y+.2)), 0, R.uniform(.16, .30)) for _ in range(6)])
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, z2)), ((-X2, -Y2, z2-.1), (X2, Y2, top+.8)), ((X, -Y2, z2-.25), (xb, Y2, z2)), ((xb-.16, -Y2, z2), (xb, Y2, z2+.95))]
def mountain_bridge_arc(R):
    """Ponticello di legno ad arco sul torrente: 5 m lungo X, largo 1,7, freccia 0,55 m."""
    mb = MB(); L, W = 2.5, .85; z = lambda x: .55*(1-(x/L)**2); n = L3(20, 14, 7)
    for i in range(n):
        x = lerp(-L, L, (i+.5)/n)
        with tint(mb, R.choice((NATW, '#9A7A54', '#7E6244'))): plank(mb, R, (x, R.uniform(-.03, .03), z(x)-.03), (2*L/n-.012, 2*W+R.uniform(-.05, .12), .07), Matrix.Rotation(math.atan(1.1*x/L/L), 4, 'Y'), long=1)
    with tint(mb, '#7A5C40'):
        for sg in (-1, 1):
            P_ = [Vector((x, sg*W, z(x))) for x in [lerp(-L, L, i/8) for i in range(9)]]; [log(mb, R, p-Vector((0, sg*.12, .16)), q-Vector((0, sg*.12, .16)), .11, wob=.05, seg=1, ends=(0, 0)) for p, q in zip(P_, P_[1:])]
            [log(mb, R, p-Vector((0, 0, .15)), p+Vector((0, 0, .85)), .06, .055, wob=.1) for p in P_[::2]]; [log(mb, R, p+Vector((0, 0, h)), q+Vector((0, 0, h)), r_, wob=.07, seg=1) for h, r_ in ((.82, .055), (.42, .04)) for p, q in zip(P_[::2], P_[2::2])]
    with tint(mb, STONE_): [chunk(mb, R, (sg*(L+.05), y, -.16), (.6, .65, .42), False, C.lod == 0) for sg in (-1, 1) for y in (-.6, 0, .6)]
    [tufts_at(mb, R, sg*2.75-.2, sg*2.75+.2, -1.1, 1.1, -.05, L3(9, 4, 2)) for sg in (-1, 1)]
    return mb, [((x0, -W, -.25), (x0+1.25, W, 0), z(x0), z(x0+1.25), 'x') for x0 in (-2.5, -1.25, 0, 1.25)]+[((-L, sg*W-.06, .1), (L, sg*W+.06, 1.2)) for sg in (-1, 1)]
def mountain_banners(R):
    """Stendardi al vento tra due pali, 4,5 m, alti 3,6 m."""
    mb = MB(); x0 = 2.2
    for x in (-x0, x0): log(mb, R, (x, 0, -.5), (x+R.uniform(-.1, .1), 0, 3.9), .085, .065, wob=.12); wrap(mb, x, 0, 3.42, .10, 4)
    S = sag((-x0, 0, 3.5), (x0, 0, 3.5), .30); cord(mb, S, .028); z = lambda x: 3.5-.30*(1-(x/x0)**2)
    for x, w, h, c in ((-1.6, .55, 1.5, '#46705E'), (-.92, .60, 1.65, VERM), (-.22, .58, 1.55, '#D9A04C'), (.48, .60, 1.7, '#3F7F78'), (1.12, .46, .85, '#C98A4E'), (1.68, .50, 1.35, '#8C8C88')):
        with put(mb, x, 0, z(x)+.03, 0, R.uniform(-8, 6)): cloth(mb, R, w, h, c, .10)
    with tint(mb, STONE_): [chunk(mb, R, (sg*x0+R.uniform(-.25, .25), R.uniform(-.25, .25), .05), (.36, .32, .26), True, C.lod == 0) for sg in (-1, 1) for _ in range(3)]
    tufts(mb, R, [(sg*x0+R.gauss(0, .2), R.gauss(0, .2)) for sg in (-1, 1) for _ in range(3)])
    return mb, [((sg*x0-.10, -.10, -.4), (sg*x0+.10, .10, 3.8)) for sg in (-1, 1)]
def paving(seed_edge):
    def go(R):
        """Lastricato irregolare 4 x 4 m, sporge 6 cm dal terreno: lastre spaccate, erba e muschio nelle fughe, bordo sfrangiato."""
        mb = MB(); n = L3(6, 5, 3); S = 4./n; V = random.Random(seed_edge); P_ = {(i, j): Vector((-2+S*i+(V.uniform(-.30, .30)*S if 0 < i < n else V.uniform(-.12, .06)*S*(1 if i else -1)), -2+S*j+(V.uniform(-.30, .30)*S if 0 < j < n else V.uniform(-.12, .06)*S*(1 if j else -1)), 0)) for i in range(n+1) for j in range(n+1)}
        for i in range(n):
            for j in range(n):
                c4 = [P_[i, j], P_[i+1, j], P_[i+1, j+1], P_[i, j+1]]; parts_ = [c4] if V.random() < .62 or C.lod == 2 else ([[c4[0], c4[1], c4[2]], [c4[0], c4[2], c4[3]]] if V.random() < .4 else [[c4[0], c4[1].lerp(c4[0], .5), c4[2].lerp(c4[3], .45), c4[3]], [c4[1].lerp(c4[0], .5), c4[1], c4[2], c4[2].lerp(c4[3], .45)]])
                for Q in parts_:
                    if (i in (0, n-1) or j in (0, n-1)) and V.random() < .14: continue
                    m = sum(Q, Vector())/len(Q); z = .06+V.uniform(-.02, .02); rs = S_PAINT[V.choice((0, 3, 4, 7))]; q = V.uniform(.84, 1.10); w_ = V.uniform(-.04, .05); O = []
                    for a, b in zip(Q, Q[1:]+Q[:1]): O += [a.lerp(b, .16), a.lerp(b, .84)] if C.lod < 2 else [a]
                    k = len(O); rg = lambda s_, h: [m+(p-m)*s_+Vector((0, 0, h)) for p in O]; vs = rg(.955, -.12)+rg(.955, z-.025)+rg(.90, z)+[m+Vector((0, 0, z-.006))]; cs = [.35]*k+[.80*q]*k+[1.04*q]*k+[1.08*q]
                    with tint(mb, V.choice(('#D8CEB8', '#CBC2AE', '#DDD0B4', '#C2BCAC'))): mb.add(vs, [(e*k+t, e*k+(t+1) % k, (e+1)*k+(t+1) % k, (e+1)*k+t) for e in (0, 1) for t in range(k)]+[(2*k+t, 2*k+(t+1) % k, 3*k) for t in range(k)], [uv(rs, .5+.5*(p.x-m.x)/S*.8, .5+.5*(p.y-m.y)/S*.8) for p in vs], cs, smooth=False)
        ring_ = [(math.cos(2*math.pi*k/28), math.sin(2*math.pi*k/28)) for k in range(28)]; ring_ = [(c*(q_ := V.uniform(1.62, 1.90)/max(abs(c), abs(s_))), s_*q_, .012) for c, s_ in ring_]
        with tint(mb, '#8A8A50'): mb.add(ring_+[(0, 0, .012)], [(k, (k+1) % 28, 28) for k in range(28)], [uv(PLASTER, .5+p[0]*.2, .5+p[1]*.2) for p in ring_]+[uv(PLASTER, .5, .5)], [.5]*28+[.62], smooth=False)
        for _ in range(L3(420, 130, 24)):
            i, j = V.randrange(n+1), V.randrange(n+1); a = P_[i, j]; b = P_[min(n, i+V.choice((0, 1))), min(n, j+V.choice((0, 1)))]; p = a.lerp(b, V.random()); blade(mb, R, (p.x+R.gauss(0, .025), p.y+R.gauss(0, .025), .0), R.uniform(.08, .20)*(1.6 if max(abs(p.x), abs(p.y)) > 1.8 else 1), L3(.022, .045, .11), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .8)
        cushions_(mb, R, [(*(lambda p: (p.x, p.y))(P_[V.randrange(n+1), V.randrange(n+1)]), .02, R.uniform(.07, .14)) for _ in range(9)])
        return mb, []
    return go
def mountain_irises(R):
    """Ciuffo di iris viola con foglie a spada."""
    mb = MB()
    for _ in range(L3(70, 26, 8)): a, d = R.uniform(0, 6.28), .34*R.random()**.6; blade(mb, R, (math.cos(a)*d, math.sin(a)*d, -.03), R.uniform(.35, .70), .045*L3(1, 1.6, 2.6), R.uniform(.05, .35), R.uniform(0, 6.28), R.choice((0, 2)), .6)
    for _ in range(L3(9, 6, 4)):
        a, d = R.uniform(0, 6.28), .30*R.random()**.6; h = R.uniform(.55, .85); p = Vector((math.cos(a)*d, math.sin(a)*d, h))
        with tint(mb, '#6F8F48'): log(mb, R, (p.x*.8, p.y*.8, 0), p, .010, .008, wob=.02, seg=1, ends=(0, 0)) if C.lod < 2 else None
        for k in range(L3(6, 6, 3)):
            t = 2*math.pi*k/L3(6, 6, 3); u_ = Vector((math.cos(t), math.sin(t), 0)); w_ = Vector((-u_.y, u_.x, 0)); up_ = k % 2; L_ = .105; dz = .11 if up_ else -.07
            with tint(mb, '#8C6CC4' if up_ else '#6A48A8'): mb.add([p, p+u_*L_*.55+w_*.05+Vector((0, 0, dz*.5+.03)), p+u_*L_*(.6 if up_ else 1.15)+Vector((0, 0, dz)), p+u_*L_*.55-w_*.05+Vector((0, 0, dz*.5+.03)), p+u_*L_*.45+Vector((0, 0, dz*.4-.04))], [(0, 1, 2, 3), (1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], [uv(PLASTER, .5, .5)]*5, [.75, 1.05, 1.2, 1.05, .8], mat=2, smooth=False)
        with tint(mb, '#E8C04A'): boulder(mb, R, (p.x, p.y, p.z+.01), (.03, .03, .03), .02) if C.lod == 0 else None
    return mb, []
def green_leaves(mb, k=(.42, .64, .42)):
    """Edera, zolle e ciuffi dei muraglioni: nel kit sono color paglia, nelle tavole 04 e 06 verde muschio."""
    u0, v0, u1, v1 = PLASTER[0], PLASTER[1], PLASTER[0]+PLASTER[2], PLASTER[1]+PLASTER[3]; seen = set()
    for f, us in zip(mb.f, mb.uv):
        if not all(u0 <= u[0] <= u1 and v0 <= u[1] <= v1 for u in us): continue
        for i in f:
            c = mb.c[i]
            if i not in seen and c[1] > c[0]*.80 and c[1] > c[2]*1.45: seen.add(i); mb.c[i] = (c[0]*k[0], c[1]*k[1], c[2]*k[2])
def in_stone(fn, a=('#D6CCB6', '#C2BAA6', '#E2D9C2')):
    """Stesso modulo di muro o scala, con la pietra grigio chiara delle valli."""
    def go(R):
        global GOLD_, GOLD2, GOLD3, GOLDW, STEP_
        old = GOLD_, GOLD2, GOLD3, GOLDW, STEP_; GOLD_, GOLD2, GOLD3 = a; GOLDW = '#CEC4AE'; STEP_ = ('#D8CEB8', '#CBC2AE', '#E0D7C2', '#C4BCA8')
        try: out = fn(R); green_leaves(out[0]); return out
        finally: GOLD_, GOLD2, GOLD3, GOLDW, STEP_ = old
    return go
VALES = {"mountain_house_green": mountain_house_green, "mountain_house_red": mountain_house_red, "mountain_bakery": mountain_bakery, "mountain_corner_shop": mountain_corner_shop, "mountain_teahouse": mountain_teahouse, "mountain_pavilion": mountain_pavilion, "mountain_gatehouse": mountain_gatehouse, "mountain_house_balcony": mountain_house_balcony, "mountain_covered_bridge": mountain_covered_bridge, "mountain_bridge_pillar": mountain_pillar, "mountain_bridge_arc": mountain_bridge_arc, "mountain_banners": mountain_banners, "mountain_paving_a": paving(3), "mountain_paving_b": paving(8), "mountain_irises": mountain_irises,
         **{f"mountain_retain_300_{n_}": in_stone(wall_dry(3.0, k_, q_)) for n_, k_, q_ in (('straight', 'straight', 0), ('b', 'straight', 1), ('c', 'straight', 2), ('half', 'half', 0), ('corner', 'corner', 0), ('end', 'end', 0))}, "mountain_retain_120_straight": in_stone(wall_dry(1.2, 'straight', 0)), "mountain_retain_120_b": in_stone(wall_dry(1.2, 'straight', 1)), "mountain_stairs": in_stone(lambda R: _stairs_worn(R, 2.6)), "mountain_stairs_curve": in_stone(stairs_curve(1)), "mountain_stairs_curve_m": in_stone(stairs_curve(-1))}
VALES = {n_: weathered(f_, moss=1.6 if "retain" in n_ or "pillar" in n_ else 1.25 if "stairs" in n_ else 1.0, walls=0 if "paving" in n_ else 1.) if n_ not in ("mountain_irises", "mountain_banners") else f_ for n_, f_ in VALES.items()}
