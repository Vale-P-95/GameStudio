# ---------- porto di Narrows (concept 09-narrows-porto): case rosa sul gradone, capanne sotto scafi rovesciati, tetto di conchiglie, faro a fasce, banchina e barche
# Quota 0 = piano su cui poggia il pezzo. La banchina ha quota 0 sulla sabbia e il calpestio a 2 m.
PINK, PINK2, TEAL, DRIFT, OLDW, COAL_ = '#E0917C', '#D77F68', '#3F9C96', '#BBA78A', '#8B7259', '#5F5A5E'
def branch(mb, R, P_, r0, r1, col=DRIFT, forks=()):
    """Ramo di legno portato dal mare: curva liscia che si assottiglia, con forcelle (indice, vettore)."""
    n = len(P_)-1; P_ = [Vector(p) for p in P_]
    with tint(mb, col):
        for i, (a, b) in enumerate(zip(P_, P_[1:])): log(mb, R, a, b+(b-a).normalized()*.03, lerp(r0, r1, i/n), lerp(r0, r1, (i+1)/n), wob=.13, seg=1, ends=(i == 0, i == n-1))
        for i, v in forks: v = Vector(v); r_ = lerp(r0, r1, i/n); q = P_[i]+v*.55+Vector((0, 0, .04)); log(mb, R, P_[i], q, r_*.75, r_*.55, wob=.13, seg=1, ends=(0, 0)); log(mb, R, q, P_[i]+v, r_*.55, r_*.28, wob=.13, seg=1)
def shell_roof(mb, R, f, cols=('#E8B4A8', '#DFA097', '#EFC8B8', '#D99AA0', '#E9BFA4', '#CF8F92'), su=.44, sv=.34, T=.12):
    """Falda di conchiglie a ventaglio: ogni valva ha il bordo tondo, coste che si aprono e un labbro chiaro."""
    K = L3(1, 1.4, 2.4); Lv = sum((f(.5, (i+1)/8)-f(.5, i/8)).length for i in range(8)); rows = max(3, round(Lv/(sv*K))); m = L3(7, 5, 3); low = lambda u, v: f(u, v)-Vector((0, 0, T)); nu = L3(16, 8, 4)
    up = lambda u, v: up_n(f, u, v)[1]; flip = (f(.51, .3)-f(.5, .3)).cross(f(.5, .31)-f(.5, .3)).z < 0
    sheet(mb, low, nu, L3(8, 5, 3), W_NAT[1], .5, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=not flip); sheet(mb, lambda u, v: f(u, 0)-Vector((0, 0, T*(1-v))), nu, 1, W_NAT[1], .6, lambda u, v: (tri_wave(u*3), .4+.2*v), flip=flip)
    with tint(mb, '#A8706A'): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .02)), nu, L3(8, 5, 3), PLASTER, .55, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=flip)
    for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-Vector((0, 0, T*(1-v))), L3(8, 5, 3), 1, W_NAT[1], .6, lambda u, v: (u, .4+.2*v), flip=flip == (q == 1))
    for r_ in range(rows):
        v0 = r_/rows; w = wide(f, v0); k = max(2, round(w/(su*K))); off = .5*(r_ % 2); dv = 1/rows
        for i in range(-1 if off else 0, k):
            uc = (i+off+.5)/k; hw = .56/k; q = R.uniform(.84, 1.10); vt = min(.995, v0+dv*1.25); tl = R.uniform(-.15, .15)/k; h = R.uniform(.05, .085)
            if uc-hw*.3 < 0 or uc+hw*.3 > 1: continue
            P_, cs = [], []; clampu = lambda u: min(.998, max(.002, u)); a_ = clampu(uc); n0 = up(a_, min(.98, v0+.02))
            P_.append(f(a_, vt)+n0*.015); cs.append(.55*q)
            for j in range(2*m+1):                                                               # due cerchi: mezza valva e labbro
                t = -1+2*j/(2*m); x = math.sin(t*math.pi/2); y = math.cos(t*math.pi/2); rib = 1 if j % 2 == 0 else -1
                P_.append(f(clampu(uc+hw*.62*x), min(.995, max(0, v0+dv*(.62-.45*y))))+n0*(h*.95+.014*rib)); cs.append((.94+.09*rib)*q)
            for j in range(2*m+1):
                t = -1+2*j/(2*m); x = math.sin(t*math.pi/2); y = math.cos(t*math.pi/2); rib = 1 if j % 2 == 0 else -1
                P_.append(f(clampu(uc+hw*x+tl*y), max(0, v0+dv*(.42-.52*y-.04*rib)))+n0*(h*.62+.010*rib)); cs.append((1.04+.08*rib)*q)
            N = 2*m+1; e = [p-n0*(h*.6+.01) for p in P_[1+N:]]; P_ += e; cs += [.42]*N
            F = [(0, 1+j, 2+j) for j in range(N-1)]+[(1+j, 1+N+j, 2+N+j, 2+j) for j in range(N-1)]+[(1+N+j, 1+2*N+j, 2+2*N+j, 2+N+j) for j in range(N-1)]
            o = (P_[2]-P_[0]).cross(P_[1]-P_[0]).dot(n0) > 0; F = [g[::-1] for g in F] if o else F
            with tint(mb, R.choice(cols)): mb.add(P_, F, [uv(PLASTER, .3+.05*(j % 5), .4) for j in range(len(P_))], cs, smooth=False)
def carved_fish(mb, R):
    """Insegna intagliata: pesce panciuto con squame, branchia, occhio di smalto, pinne e coda, dipinto a due colori. Piano XZ, muso verso -X."""
    n = L3(22, 14, 8); w = lambda t: .19*math.sin(math.pi*t**.72)**.8*(1-.45*t)+.018; X_ = lambda t: lerp(-.44, .34, t); m = L3(8, 6, 4)
    for sg, c in ((1, '#3F9C96'), (-1, '#E9C79A')):                                              # dorso verde mare, ventre chiaro
        P_ = [(X_(i/n), math.cos(math.pi*q/m)*.075*min(1, w(i/n)/.09), sg*math.sin(math.pi*q/m)*w(i/n)) for i in range(n+1) for q in range(m+1)]
        F = [(i*(m+1)+q, i*(m+1)+q+1, (i+1)*(m+1)+q+1, (i+1)*(m+1)+q) for i in range(n) for q in range(m)]; F = F if sg > 0 else [f_[::-1] for f_ in F]
        with tint(mb, c): mb.add(P_, F, [uv(W_PAINT[1], tri_wave(p[0]*1.5), .5+p[2]) for p in P_], [.82+.8*abs(p[2]) for p in P_], smooth=True)
    def fin(P_, c, t=.018):
        k = len(P_); V_ = [(x, y, z) for y in (-t, t) for x, z in P_]; a_ = sum(P_[i][0]*P_[(i+1) % k][1]-P_[(i+1) % k][0]*P_[i][1] for i in range(k)) > 0
        F = [tuple(range(k)), tuple(range(k, 2*k))[::-1]]+[(i+k, (i+1) % k+k, (i+1) % k, i) for i in range(k)]; F = F if a_ else [f_[::-1] for f_ in F]
        with tint(mb, c): mb.add(V_, F, [uv(W_PAINT[1], .5+v[0], .5+v[2]) for v in V_], [1.]*k+[.8]*k, smooth=False)
    fin([(.30, .0), (.42, .15), (.58, .23), (.52, .10), (.48, 0), (.52, -.10), (.58, -.23), (.42, -.15)], '#D77F54'); fin([(-.20, .13), (-.06, .29), (.02, .24), (.08, .28), (.13, .21), (.22, .20), (.20, .09)], '#D77F54'); fin([(-.08, -.12), (.02, -.25), (.10, -.21), (.12, -.10)], '#D77F54')
    for s_ in (-1, 1):
        with put(mb, 0, 0, 0, 0 if s_ < 0 else 180):
            d = -s_*s_; fx = lambda x: x if s_ < 0 else -x
            with put(mb, fx(-.33), -.055, .045, 0, 90): 
                with tint(mb, '#F4EAD0'): lathe(mb, [(.045, 0, .8), (.040, .022, 1.1), (0, .028, 1.1)], PLASTER, n=L3(12, 8, 6))
                with tint(mb, '#2E2622'): lathe(mb, [(.022, .024, 1), (.018, .036, 1), (0, .038, 1)], PLASTER, n=L3(10, 7, 5))
            with tint(mb, '#2F7470'):
                if C.lod < 2:
                    cord(mb, [Vector((fx(-.20+.045*math.cos(a)), -.078, .13*math.sin(a))) for a in (math.pi*q/6-math.pi/2 for q in range(7))], .011, '#2F7470'); cord(mb, [Vector((fx(x), -.062+abs(x+.36)*.05, z)) for x, z in ((-.43, -.01), (-.38, -.03), (-.33, -.035))], .008, '#5E3A30')
                    for i in range(5):
                        for j in range(-1, 2): x, z = -.10+.085*i, .07*j+(.035 if i % 2 else 0); (cord(mb, [Vector((fx(x+.028*math.cos(a)), -.074*min(1, w((x+.44)/.78)/.09)*math.sqrt(max(.05, 1-(z/w((x+.44)/.78))**2))-.004, z+.030*math.sin(a))) for a in (math.pi*q/4-math.pi/2 for q in range(5))], .006, '#2F7470') if abs(z) < w((x+.44)/.78)*.72 else None)
def fishmonger_shell(R):
    """La pescheria: falde di conchiglie rosa, rami di mare su colmo e bordi, insegna a pesce, rastrelliera e banco del pescato."""
    mb = MB(); X, Y, H = 2.7, 1.75, 2.2; te = TEAL; top = H
    for q, (x, y, rz, L) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, PINK2): plaster_wall(mb, R, L, H+.45, -.4, foot=.72)
            with tint(mb, '#CDBFB6'): stone_field(mb, R, -.03, L+.03, -.4, .40, .11, row=(.22, .32), wd=(.3, .65), top_jag=.14, hole=(.35, 1.75, -1, 2) if q == 0 else None)
    zE, zR = H-.08, H+1.85; sg_ = lambda u: .75*(2*u-1)**2*(1 if u < .5 else .6)
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((lerp(-X-.55, X+.55, u), sg*(Y+.68)*(1-v), lerp(zE-.26, zR, v**1.18)+sg_(u)*(.25+.75*v)+.07*math.sin(u*9+sg)*(1-v)))
        shell_roof(mb, R, f)
        for u in (0, 1):
            P_ = [f(u, v)+Vector((R.uniform(-.05, .05), 0, .09+.03*math.sin(v*9))) for v in (1, .8, .6, .4, .2, 0)]; e = P_[-1]; P_ += [e+Vector((R.uniform(-.1, .1), sg*.30, -.10)), e+Vector((R.uniform(-.1, .1), sg*.52, .06))]
            branch(mb, R, P_, .15, .07, forks=((2, (R.uniform(.15, .3)*(-1 if u else 1), sg*.30, .10)), (5, (.12*(1 if u else -1), sg*.32, .22))))
        branch(mb, R, [f(u, 0)+Vector((0, 0, -.02+.03*math.sin(u*17))) for u in [i/8 for i in range(9)]], .10, .09)
    P_ = [Vector((lerp(-X-.55, X+.55, u), 0, zR+.12+sg_(u)+.03*math.sin(u*14))) for u in [i/8 for i in range(9)]]; a, b = P_[0], P_[-1]; P_ = [a+Vector((-.62, .10, .42)), a+Vector((-.28, .0, .12))]+P_+[b+Vector((.30, 0, .10)), b+Vector((.62, -.08, .30))]
    branch(mb, R, P_[::-1], .15, .17, forks=((1, (.20, .28, .34)), (4, (.25, -.22, .30)), (9, (-.35, .20, .38)), (11, (-.10, -.30, .40))))
    with tint(mb, DRIFT):
        for sg in (-1, 1):
            for y in (-Y, Y): log(mb, R, (sg*X, y, -.4), (sg*(X+.05), y, H+.1), .16, .14, wob=.2)
    for sg in (-1, 1):
        with put(mb, sg*X, 0, H, 90*sg): gable_tri(mb, Y, 1.75+(.42 if sg < 0 else .22), PINK2); [branch(mb, R, [(x_, -.12, -.05), (x_*.8+.04, -.13, .5), (x_*.35, -.12, 1.4)], .08, .05) for x_ in (-1.15, 0, 1.15)]
    with put(mb, -1.65, -Y-.02, .06): door(mb, R, 1.0, 1.95, arch=False, col=te)
    branch(mb, R, [(-2.45, -Y-.12, 2.12), (-1.9, -Y-.18, 2.28), (-1.3, -Y-.18, 2.25), (-.85, -Y-.12, 2.08)], .085, .07)
    with put(mb, .95, -Y-.04, 1.0): win(mb, R, .8, .7, frame=te, shutters=te, lit=True)
    with put(mb, X+.03, 0, 1.0, 90): win(mb, R, .7, .7, frame=te, shutters=te, lit=True)
    with put(mb, -X-.03, .2, 1.0, -90): win(mb, R, .7, .7, frame=te, shutters=te, lit=True)
    with put(mb, -.45, -Y-.98, 1.66, 0, 0, 0, 1.35): carved_fish(mb, R)
    log(mb, R, (-.45, -Y, 2.06), (-.45, -Y-1.18, 2.12), .05, wob=.14); [cord(mb, [Vector((-.45+dx, -Y-.98, 2.10)), Vector((-.45+dx, -Y-.98, 1.84))], .012) for dx in (-.2, .2)]
    slab(mb, R, -X-.3, -.55, -Y-1.45, -Y-.1, .14)
    for x in (.35, 2.6): log(mb, R, (x, -Y-.95, -.3), (x+.04, -Y-.95, 1.75), .06, wob=.2)
    log(mb, R, (.15, -Y-.95, 1.66), (2.8, -Y-.95, 1.70), .045, wob=.12); fishes(mb, R, (.5, -Y-.95, 1.64), (2.5, -Y-.95, 1.66), 10, .46)
    for i, x in enumerate((.02, .22, .40)):
        with tint(mb, '#B8A080' if i % 2 else te): log(mb, R, (x, -Y-.32, 0), (x+.05, -Y-.16, 1.50), .025, seg=1); plank(mb, R, (x+.055, -Y-.15, 1.62), (.16, .035, .46), long=2)
    for x, y, c, s_ in ((-.15, -Y-1.25, te, .3), (3.15, -Y-.45, '#8A6A4C', .28)):
        with put(mb, x, y, 0): barrel(mb, R, s_, .7, '#7FA0A8', c)
    for x, y in ((.8, -Y-1.7), (1.5, -Y-1.6), (2.2, -Y-1.75)): merge(mb, basket(R, .27, .22), x, y); fish_heap(mb, R, x, y, .15, .22, 6)
    goods(mb, R, .15, (('pot', -2.75, -Y-1.1), ('crate', -2.5, -Y-.5), ('rope', -.95, -Y-1.2))); lantern(mb, R, -2.55, -Y-.40, 2.0); hung_net(mb, R, -X+.2, .6, Y+.12, 2.0, 1.2, 1.)
    for i in range(L3(18, 9, 0)):
        x, y = R.uniform(-3, 3.4), -Y-R.uniform(1.6, 2.5)
        with put(mb, x, y, .0, R.uniform(0, 360), 20), tint(mb, R.choice(('#F0D8C8', '#E8BFAE', '#F4EAD8'))): lathe(mb, [(.09, 0, .8), (.07, .03, 1), (0, .05, .95)], PLASTER, n=7)
    tufts_at(mb, R, -X, X, Y+.1, Y+.5, 0, L3(14, 6, 3))
    return mb, [((-X-.08, -Y-.08, -.4), (X+.08, Y+.08, H+.5)), ((-X, -.8, H+.5), (X, .8, H+1.6)), ((-X-.3, -Y-1.45, -.2), (-.55, -Y, .14))]
def fish_heap(mb, R, x, y, z, r, k):
    """Pesci buttati in un cesto."""
    n = L3(7, 5, 4)
    for i in range(L3(k, k, 3)):
        a, d = R.uniform(0, 6.28), r*R.uniform(.0, .8); l = R.uniform(.24, .36)
        with put(mb, x+math.cos(a)*d, y+math.sin(a)*d, z+.05+.035*i/2, R.uniform(0, 360), 90+R.uniform(-14, 14)), tint(mb, R.choice(('#8FA9B4', '#A7B9BC', '#7C93A0', '#C0A79A'))): lathe(mb, [(0, -l/2, .8), (.045, -l*.3, 1.1), (.055, 0, 1.15), (.03, l*.35, 1), (.008, l*.45, .9), (.05, l*.6, .8), (0, l*.6, .8)], PLASTER, n=n)
def stone_plinth(mb, R, X, Y, z, col='#B9AEA2', skip=()):
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz), tint(mb, col): stone_wall(mb, R, w, z, z0=-.5, row=(.22, .34), wd=(.30, .62))
    with tint(mb, col): quad(mb, [(-X-.08, -Y-.08, z), (X+.08, -Y-.08, z), (X+.08, Y+.08, z), (-X-.08, Y+.08, z)], S_PAINT[2], .7)
def brick_stack(mb, R, x, y, z0, z1, r=.20):
    """Camino di mattoni con cappello."""
    with put(mb, x, y, z0):
        with tint(mb, '#B08674'): round_chimney(mb, R, r, z1-z0, r*.85)
def house_pink(R):
    """Casa rosa di testa: timpano sul fronte, zoccolo alto di pietra, grande imposta verde mare, porta sul fianco destro."""
    mb = MB(); X, Y, z, H = 2.05, 2.1, .95, 2.15; stone_plinth(mb, R, X+.12, Y+.12, z); top = z+H; rise = 1.5
    panel_house(mb, R, X, Y, z, H, doors=((1, 1.15, TEAL),), wins=((0, 1.35, 1.0, 1.05, TEAL), (0, 3.2, .62, .70), (1, 3.05, .70, .75, TEAL), (3, 2.1, .85, .80, TEAL)), col=PINK, wood=OLDW, bays=(3, 3), stone_h=0)
    with put(mb, 0, 0, 0, 90): swept_gable(mb, R, -Y-.72, Y+.50, X+.70, top-.42, top+rise+.12, col=COAL_, spots=(), sag=.32, board=DRIFT, su=.46, sv=.40)
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, top, rz): tri_front(mb, R, X, rise-.06, col=PINK, wood=OLDW)
    brick_stack(mb, R, .95, .75, top+.35, top+rise+.95); lantern(mb, R, -X-.05, -Y-.35, top-.30); slab(mb, R, X+.14, X+1.45, -Y+.25, Y-.35, z); rail(mb, R, (X+1.38, -Y+.30, z), (X+1.38, Y-.40, z), .9, 3); [log(mb, R, (X+1.30, y, -.4), (X+1.30, y, z-.1), .10, wob=.14) for y in (-Y+.45, Y-.55)]
    stair(mb, R, (X+.80, -Y-1.35, 0), (X+.80, -Y+.25, z), 1.0, rails=(1,)); goods(mb, R, 0, (('barrel', -1.5, -Y-.55), ('crate', -.6, -Y-.60), ('pot', .15, -Y-.50), ('basket', 1.0, -Y-.60))); goods(mb, R, z+.01, (('pot', X+1.1, Y-.7), ('rope', X+.5, Y-.8)))
    hung_net(mb, R, -X+.1, X-.6, Y+.16, top-.3, 1.2, .5); cushions_(mb, R, [(R.uniform(-2.2, 2.2), R.choice((-Y-.30, Y+.3)), 0, R.uniform(.14, .26)) for _ in range(7)]); tufts_at(mb, R, -X, X, -Y-.75, -Y-.3, 0, L3(14, 6, 3))
    return mb, [((-X-.15, -Y-.15, -.5), (X+.15, Y+.15, top+.8)), ((X+.1, -Y+.25, z-.3), (X+1.45, Y-.35, z)), ((X+.30, -Y-1.35, -.3), (X+1.30, -Y+.25, z), 0., z)]
def house_pink_long(R):
    """Casa rosa lunga: gronda sul fronte, porta e finestre verde mare, loggia di legno all'estremita' destra."""
    mb = MB(); X, Y, z, H = 3.1, 1.75, .45, 2.2; stone_plinth(mb, R, X+.12, Y+.12, z); top = z+H; rise = 1.45
    panel_house(mb, R, X, Y, z, H, doors=((0, 1.35, TEAL),), wins=((0, 2.75, .70, .75, TEAL), (0, 4.45, .85, .80, TEAL), (1, 1.75, 1.0, .85), (2, 1.6, .8, .75, TEAL), (2, 4.4, .8, .75, TEAL), (3, 1.75, .7, .75)), col=PINK, wood=OLDW, bays=(4, 2), stone_h=0)
    swept_gable(mb, R, -X-.60, X+1.70, Y+.72, top-.40, top+rise+.10, col=COAL_, spots=(), sag=.40, board=DRIFT, su=.46, sv=.40)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top, rz): tri_front(mb, R, Y, rise-.06, col=PINK, wood=OLDW); glow(mb, R, 0, -.05, .30, .40, .46, False)
    slab(mb, R, X+.12, X+1.55, -Y-.05, Y+.05, z)                                                 # loggia
    for y in (-Y+.05, Y-.05): log(mb, R, (X+1.42, y, -.5), (X+1.45, y, top+.05), .11, .10, wob=.15); log(mb, R, (X+1.43, y, top-.55), (X+.75, y, top+.02), .06, wob=.1, seg=2)
    log(mb, R, (X+1.45, -Y-.35, top+.05), (X+1.45, Y+.35, top+.05), .10, wob=.1); rail(mb, R, (X+1.42, -Y+.05, z), (X+1.42, Y-.05, z), .92, 3); lantern(mb, R, X+1.0, -Y+.05, top-.30); lantern(mb, R, -.95, -Y-.38, top-.32)
    with put(mb, -1.75, 0, 0): steps_stone(mb, R, -Y-.14, 1.6, 3, .15, .30)
    brick_stack(mb, R, -1.7, .45, top+.6, top+rise+.75, .22); goods(mb, R, 0, (('barrel', .15, -Y-.55), ('basket', .75, -Y-.50), ('pot', 2.6, -Y-.50), ('crate', 2.0, -Y-.55))); goods(mb, R, z+.01, (('barrel', X+.55, Y-.55), ('trap', X+1.0, .2)))
    bushes(mb, R, ((-2.9, -Y-.5, 0, .6), (1.35, -Y-.45, 0, .5)), bloom='#E8D9E0'); cushions_(mb, R, [(R.uniform(-3, 3), R.choice((-Y-.30, Y+.3)), 0, R.uniform(.14, .26)) for _ in range(8)])
    return mb, [((-X-.15, -Y-.15, -.5), (X+.15, Y+.15, top+.7)), ((X+.1, -Y-.05, z-.3), (X+1.55, Y+.05, z)), ((-2.55, -Y-1.05, -.4), (-.95, -Y-.12, 0), 0., z)]
def boat_cabin(kind):
    def go(R):
        """Capanna rosa sotto uno scafo rovesciato: chiglia in alto, punte che si arricciano, funi che lo legano ai pali."""
        mb = MB(); X, Y, H = (1.95, 1.55, 2.15) if kind == 'a' else (1.70, 1.45, 2.05); L = X+1.35; z = .30; top = z+H
        with tint(mb, '#A99E93'): base_ring(mb, R, -X-.05, X+.05, -Y-.05, Y+.05, z, '#B9AEA2')
        clay_box(mb, R, -X, X, -Y, Y, -.3, top+.45, PINK if kind == 'a' else PINK2, cap=False, p=9)
        for sx in (-1, 1):
            for sy in (-1, 1): branch(mb, R, [(sx*(X+.12), sy*(Y+.12), -.4), (sx*(X+.18), sy*(Y+.14), 1.2), (sx*(X+.10), sy*(Y+.20), top+.05)], .12, .09, OLDW)
        with put(mb, -.75 if kind == 'a' else .55, -Y+.0, z): door(mb, R, .92, 1.85, arch=False, col=TEAL, stones=False, step=False)
        with put(mb, .85 if kind == 'a' else -.75, -Y-.03, z+.95): win(mb, R, .62, .66, frame=TEAL, lit=True, shutters=TEAL if kind == 'a' else None)
        with put(mb, X+.02, 0, z+.95, 90): win(mb, R, .62, .66, frame=TEAL, lit=True)
        with put(mb, -X-.02, 0, z+.95, -90): win(mb, R, .62, .66, frame=TEAL, lit=True, shutters=TEAL)
        B = lambda t: (Y+.62)*max(0, 1-abs(t)**2.6)**.62+.05; e = 1.0 if kind == 'a' else .8
        g = lambda t: -(top-.02+.95*e*abs(t)**2.6+(.35*e if t < 0 else 0)*abs(t)**3); k = lambda t: g(t)-(1.45-.45*abs(t)**2)
        with put(mb, 0, 0, 0, 0, 180):
            f = tar_hull(mb, R, L, B, k, g, 7, col='#5E5048', posts=False, cols=('#6B5A4E', '#57493F', '#74624F', '#5E5048'))
            with tint(mb, '#6A523E'): sheet(mb, lambda u, v: (lambda p: Vector((p.x*.985, p.y*.965, p.z+.05)))(f(lerp(.01, .99, u), lerp(.01, .99, v))), L3(22, 12, 7), L3(14, 9, 6), W_NAT[1], .55, lambda u, v: (tri_wave(v*4), tri_wave(u*3)), flip=False)
        for sg in (-1, 1):                                                                        # dritti che si arricciano verso l'alto
            a = Vector((sg*L*.93, 0, -k(sg*.93))); b = Vector((sg*L, 0, -k(sg*1.))); t_ = Vector((sg*L, 0, -g(sg*1.)-.12)); branch(mb, R, [t_, (t_+b)*.5+Vector((sg*.05, 0, 0)), b+Vector((sg*.06, 0, .10)), b+Vector((sg*.02, 0, .42*e)), b+Vector((-sg*.16, 0, .62*e))], .17, .08, '#6B5A4E')
        kz = lambda u: -k(2*u-1)
        [log(mb, R, (L*(2*a-1), 0, kz(a)+.06), (L*(2*b-1), 0, kz(b)+.06), .10, .10, wob=.05, seg=1, ends=(0, 0)) for a, b in zip([.03+.94*i/10 for i in range(10)], [.03+.94*(i+1)/10 for i in range(10)])] if C.lod < 2 else None
        for u in (.24, .27, .52, .74, .77)[::L3(1, 1, 3)]:                                         # funi
            P_ = [(lambda p: Vector((p.x, -p.y, -p.z))+(Vector((p.x, -p.y, -p.z))-Vector((p.x, 0, -g(2*u-1)-.2))).normalized()*.16)(f(u, .02+.96*q/14)) for q in range(15)]; cord(mb, P_, .030)
            for p in (P_[0], P_[-1]): cord(mb, [p, p+Vector((0, 0, -.38))], .024); chunk(mb, R, p+Vector((0, 0, -.48)), (.15, .13, .15), True, False)
        if kind == 'a': stovepipe(mb, R, .75, .30, kz(.61)-.35, kz(.61)+.95, .15)
        lantern(mb, R, (.12 if kind == 'a' else -.12), -Y-.30, top-.42); xd = -.75 if kind == 'a' else .55
        with put(mb, xd, 0, 0): steps_stone(mb, R, -Y-.05, 1.3, 2, .15, .30)
        goods(mb, R, 0, (('barrel', X-.15, -Y-.62), ('crate', X-.85, -Y-.75), ('basket', -X+.15, -Y-.65), ('trap', -X-.65, .3), ('rope', xd+1.0, -Y-1.1))); fish_heap(mb, R, -X+.15, -Y-.65, .16, .16, 4)
        with tint(mb, '#A88A64'): [(log(mb, R, (X+.42+.12*i, -.5+.2*i, 0), (X+.10, -.45+.2*i, 1.9), .028, wob=.05, seg=1), plank(mb, R, (X+.09, -.45+.2*i, 2.05), (.05, .16, .5), long=2)) for i in range(2)]
        cushions_(mb, R, [(R.uniform(-2, 2), R.choice((-Y-.25, Y+.25)), 0, R.uniform(.16, .30)) for _ in range(7)]); tufts_at(mb, R, -X, X, Y+.1, Y+.5, 0, L3(12, 5, 3)); tufts_at(mb, R, -X-.6, X+.6, -Y-1.0, -Y-.3, 0, L3(10, 5, 2))
        return mb, [((-X-.05, -Y-.05, -.4), (X+.05, Y+.05, top+1.1)), ((xd-.65, -Y-.65, -.3), (xd+.65, -Y, 0), 0., z)]
    return go
def net_house(R):
    """Casa delle reti: torre quadra di pietra alta 3 m, ballatoio e casotto di legno illuminato, reti stese che scendono. Il retro si appoggia al gradone di 3 m, da cui si entra."""
    mb = MB(); a, F, X, Y, H = 1.35, 3.0, 1.45, 1.25, 1.95
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz), tint(mb, '#A79C94'): stone_wall(mb, R, w, F-.3, z0=-.5, row=(.24, .38), wd=(.32, .70))
    x0, x1, y0, y1 = -2.35, 2.2, -2.15, 1.75; slab(mb, R, x0, x1, y0, y1, F)
    with tint(mb, OLDW):
        for x in (x0+.2, x1-.2): log(mb, R, (x, y0+.2, -.5), (x+.05, y0+.2, F-.2), .13, .11, wob=.17); wrap(mb, x+.03, y0+.2, F-.55, .15, 3)
        for x in (-1.0, 1.0): log(mb, R, (x, -a, F-1.15), (x, y0+.25, F-.25), .085, wob=.12)
        for sg in (-1, 1): log(mb, R, (sg*a, -.6, F-1.15), (sg*1.95, -.6, F-.25), .085, wob=.12)
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):                                   # casotto
        gp = {0: [(.30, 1.05, F, F+1.80), (1.45, 2.45, F+.85, F+1.60)], 1: [(.65, 1.65, F+.80, F+1.55)], 2: [(1.0, 1.9, F, F+1.80)], 3: [(.75, 1.75, F+.80, F+1.55)]}[q]
        with put(mb, x, y, 0, rz):
            wall_boards(mb, R, 0, w, 0, F, F+H, ('#A88F62', '#97805A', '#B79C6C', '#877253'), .22, gp); quad(mb, [(0, .04, F), (w, .04, F), (w, .04, F+H), (0, .04, F+H)], PLASTER, (.22, .16, .12))
            for g_ in gp:
                if g_[2] > F: glow(mb, R, (g_[0]+g_[1])/2, -.05, g_[2], g_[1]-g_[0]-.1, g_[3]-g_[2]-.05)
                else:
                    with put(mb, (g_[0]+g_[1])/2, -.03, F): door(mb, R, g_[1]-g_[0], 1.80, arch=False, col=TEAL, stones=False, step=False)
            with tint(mb, OLDW): [log(mb, R, (x_, -.05, F-.05), (x_, -.05, F+H+.05), .085, wob=.12) for x_ in (0, w)]; log(mb, R, (-.1, -.06, F+H), (w+.1, -.06, F+H), .085, wob=.1)
    swept_gable(mb, R, -X-.70, X+.70, Y+.72, F+H-.35, F+H+.85, col='#B09468', spots=(), sag=.18, board=DRIFT, su=.34, sv=.55, lift=.20)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, F+H, rz), tint(mb, '#97805A'): gable_tri(mb, Y, .95, '#97805A')
    for p, q in (((x0+.1, y0+.1), (x1-.1, y0+.1)), ((x0+.1, y0+.1), (x0+.1, y1-.3)), ((x1-.1, y0+.1), (x1-.1, y1-.3))): rail(mb, R, (*p, F), (*q, F), .85, 3)
    hung_net(mb, R, x0+.15, -.2, y0+.02, F+.85, 2.6, 1.); hung_net(mb, R, .35, x1-.2, y0+.02, F+.35, 1.7, 3.)
    with put(mb, x1+.02, .3, 0, 90): hung_net(mb, R, -1.6, .9, 0, F+.8, 1.9, 5.)
    for x, y, z in ((-1.85, y0+.05, F-.35), (1.75, -Y-.30, F+1.55), (-X-.35, -Y-.2, F+1.5)): lantern(mb, R, x, y, z)
    goods(mb, R, F+.01, (('trap', -1.95, -1.6), ('rope', -1.95, .3), ('barrel', 1.8, -1.65), ('basket', .9, -1.75))); goods(mb, R, 0, (('barrel', 1.75, -1.2), ('trap', -1.9, -1.0), ('trap', -1.75, -.2), ('crate', .3, -1.85), ('rope', 1.0, -1.9)))
    for i, x in enumerate((-.9, -.55, .1, .45)):                                                  # galleggianti di vetro
        cord(mb, [Vector((x, y0-.02, F-.2)), Vector((x, y0-.02, F-.55-.12*(i % 2)))], .012)
        with put(mb, x, y0-.02, F-.80-.12*(i % 2)), tint(mb, ('#6FB6A8', '#C98E52')[i % 2]): lathe(mb, [(0, 0, .7), (.09, .04, 1), (.12, .13, 1.2), (.09, .22, 1.1), (0, .26, 1)], PLASTER, n=L3(10, 7, 5))
    cushions_(mb, R, [(R.uniform(-1.4, 1.4), -a-.2, 0, R.uniform(.14, .26)) for _ in range(5)]); tufts_at(mb, R, -2, 2, -a-.7, -a-.2, 0, L3(12, 6, 3))
    return mb, [((-a-.1, -a-.1, -.5), (a+.1, a+.1, F-.3)), ((x0, y0, F-.3), (x1, y1, F)), ((-X, -Y, F), (X, Y, F+H+.7)), ((x0+.05, y0+.05, -.5), (x0+.35, y0+.35, F-.3)), ((x1-.35, y0+.05, -.5), (x1-.05, y0+.35, F-.3))]
def quay_house(R):
    """Casa bassa della banchina: assi rosse scolorite, tetto di assi lunghe, tettoia a destra, pesci appesi, camino di mattoni."""
    mb = MB(); X, Y, H = 2.9, 1.65, 2.15; cols = ('#A8664E', '#96583F', '#B5745A', '#8C5440')
    base_ring(mb, R, -X, X, -Y, Y, .30, '#B9AEA2')
    gp = {0: [(1.05, 1.95, .05, 1.90), (3.0, 3.75, .95, 1.60), (4.4, 5.15, .95, 1.60)], 1: [(1.2, 2.1, .95, 1.6)], 2: [(1.2, 2.0, .95, 1.6), (3.8, 4.6, .95, 1.6)], 3: [(1.2, 2.1, .95, 1.6)]}
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            wall_boards(mb, R, 0, w, -.02, -.2, H, cols, .25, gp[q]); quad(mb, [(0, .04, -.2), (w, .04, -.2), (w, .04, H), (0, .04, H)], PLASTER, (.22, .16, .12))
            for g_ in gp[q]:
                if g_[2] > .5:
                    with put(mb, (g_[0]+g_[1])/2, -.05, g_[2]): win(mb, R, g_[1]-g_[0]-.05, .62, frame=TEAL, lit=True, shutters=TEAL if q in (0, 2) else None)
                else:
                    with put(mb, (g_[0]+g_[1])/2, -.03, .05): door(mb, R, .90, 1.85, arch=False, col=TEAL, stones=False, step=False)
            with tint(mb, OLDW): [log(mb, R, (x_, -.05, -.3), (x_, -.05, H+.05), .11, wob=.13) for x_ in ((0, w) if q % 2 else (0, w*.42, w))]; log(mb, R, (-.1, -.07, H), (w+.1, -.07, H), .11, wob=.1)
    swept_gable(mb, R, -X-.60, X+.55, Y+.80, H-.36, H+1.25, col='#74594A', spots=(), sag=.30, board=DRIFT, su=.36, sv=.62, lift=.22)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, H, rz): wall_boards(mb, R, -Y, Y, -.02, -.05, lambda x_: 1.22*(1-abs(x_)/Y)+.05, cols, .25); quad(mb, [(-Y, .05, 0), (Y, .05, 0), (0, .05, 1.22), (0, .05, 1.21)], PLASTER, (.2, .15, .1))
    x0 = X+.10                                                                                    # tettoia laterale
    for y in (-1.45, 1.1): log(mb, R, (x0+1.75, y, -.3), (x0+1.72, y, 1.60), .085, wob=.15)
    log(mb, R, (x0+1.72, -1.7, 1.58), (x0+1.72, 1.35, 1.60), .07, wob=.1)
    with tint(mb, '#8A6F58'): [plank(mb, R, (x0+.92, lerp(-1.65, 1.3, (i+.5)/11), 1.86), (2.15, .25, .05), Matrix.Rotation(math.radians(17), 4, 'Y') @ Matrix.Rotation(R.gauss(0, .035), 4, 'X')) for i in range(11)]
    goods(mb, R, 0, (('barrel', x0+.45, -.9), ('barrel', x0+1.05, -1.0), ('crate', x0+.6, .1), ('trap', x0+1.25, .3), ('barrel', -2.45, -Y-.55), ('basket', -.65, -Y-.60), ('crate', .1, -Y-.75), ('rope', 1.1, -Y-.8)))
    for xa, xb in ((-.70, .05),): log(mb, R, (xa-.1, -Y-.45, 1.95), (xb+.9, -Y-.45, 1.98), .035, wob=.1); fishes(mb, R, (xa, -Y-.45, 1.92), (xb+.8, -Y-.45, 1.94), 7, .42)
    fish_heap(mb, R, -.65, -Y-.60, .16, .16, 5); lantern(mb, R, -2.35, -Y-.38, 1.75); lantern(mb, R, 2.35, -Y-.38, 1.75); brick_stack(mb, R, -1.35, .35, H+.7, H+2.05, .24)
    with put(mb, -1.40, -Y-.45, 0): slab(mb, R, -.65, .65, -.45, .35, .10)
    cushions_(mb, R, [(R.uniform(-3, 3), Y+.2, 0, R.uniform(.12, .22)) for _ in range(5)]); tufts_at(mb, R, -X, X, Y+.1, Y+.4, 0, L3(10, 5, 2))
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, H+.6)), ((X, -1.6, -.3), (X+1.95, 1.3, 1.75))]
QH = 2.0
def quay(kind):
    def go(R):
        """Banchina: modulo di 3 m lungo X, fronte a y = 0 verso -Y, calpestio a 2 m largo 2 m. b = scaletta e anello, corner = spigolo a destra, deck = pontile che sporge 2,6 m, steps = rampa di legno fino alla sabbia."""
        mb = MB(); x0, x1 = -1.5, 1.5; W = 2.0; gr = ('#A79C94', '#8F867F', '#BBB0A5')
        def face(a, b):
            with tint(mb, gr[0]): rows_wall(mb, R, lambda p, q: [(a, b)], -.5, QH-.14, .16, row=(.28, .44), wd=(.42, .95))
        def cap(a, b):                                                                            # cordolo di lastre
            n = max(1, round((b-a)/L3(.75, .75, 1.5))); cut = [a]+[lerp(a, b, k/n)+R.uniform(-.08, .08) for k in range(1, n)]+[b]
            for p, q in zip(cut, cut[1:]): 
                with tint(mb, R.choice(('#CFC4B2', '#C2B7A8', '#D8CCB6'))): worn_slab(mb, R, p+.012, q-.012, -.16, .52, QH, .20)
        face(x0, x1); cap(x0, x1)
        if kind == 'corner':
            with put(mb, x1, 0, 0, 90): face(0, W+.0); cap(0.36, W)
        with tint(mb, '#BFB39E'):                                                                 # lastricato dietro il cordolo
            for i in range(L3(4, 3, 2)):
                for j in range(L3(2, 2, 1)):
                    n, m = L3(4, 3, 2), L3(2, 2, 1); a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); c, d = lerp(.52, W, j/m), lerp(.52, W, (j+1)/m); worn_slab(mb, R, a+.012, b-.012, c+.012, d, QH-R.uniform(.0, .03), .16)
        with tint(mb, '#5E5148'): quad(mb, [(x0, .1, QH-.14), (x1, .1, QH-.14), (x1, W, QH-.14), (x0, W, QH-.14)], PLASTER, .5)
        for x in ((-.95, .95) if kind != 'steps' else (-1.35, 1.35)): h = R.choice((.35, .6, .85)); pile(mb, R, x, -.36, -.6, QH+h, .15, .05, QH+h-.18, R.random() < .35); wrap(mb, x, -.36, 1.1, .175, 3)
        boxes = [((x0, -.12, -.5), (x1, W, QH))]
        if kind == 'b':
            ladder(mb, R, (0, -.55, -.2), (0, -.24, QH+.45), .5); goods(mb, R, QH, (('rope', .95, .9), ('trap', -.8, 1.1), ('barrel', -1.05, 1.55)))
        elif kind == 'deck':
            slab(mb, R, x0, x1, -2.75, -.10, QH)
            for x in (-1.2, 1.2):
                for y in (-2.55, -1.3): h = R.choice((.3, .6, .9)); pile(mb, R, x*1.08, y, -.6, QH+h, .16, .06, QH+h-.18, R.random() < .4); wrap(mb, x*1.08, y, .9, .185, 3)
            with tint(mb, OLDW): log(mb, R, (-1.25, -2.5, .35), (1.25, -2.5, 1.55), .075, wob=.12); log(mb, R, (1.25, -2.62, .35), (-1.25, -2.62, 1.55), .075, wob=.12)
            goods(mb, R, QH+.01, (('crate', -.9, -2.0), ('rope', .8, -2.2), ('basket', .95, -1.5))); fish_heap(mb, R, .95, -1.5, QH+.15, .15, 5); boxes.append(((x0, -2.75, QH-.3), (x1, 0, QH))); boxes += [((x*1.08-.16, y-.16, -.5), (x*1.08+.16, y+.16, QH)) for x in (-1.2, 1.2) for y in (-2.55, -1.3)]
        elif kind == 'steps':
            L_ = 3.4; stair(mb, R, (0, -L_-.1, 0), (0, -.10, QH), 1.9, rails=()); boxes.append(((-.95, -L_-.1, -.3), (.95, -.1, QH), 0., QH))
            for y, h in ((-L_*.95, 1.0), (-L_*.5, 1.75)):
                for sg in (-1, 1): pile(mb, R, sg*1.12, y, -.5, h+.35, .12, .05, h+.15)
        for x in (-1.1, 0, 1.2): seaweed(mb, R, x+R.uniform(-.2, .2), -.20, R.uniform(.35, .7))
        cushions_(mb, R, [(R.uniform(x0, x1), R.uniform(.2, W), QH-.02, R.uniform(.05, .10)) for _ in range(6)]); tufts_at(mb, R, x0+.1, x1-.1, 1.5, W, QH, L3(6, 3, 1)); shells_at(mb, R, x0, x1, -1.1, -.45, L3(6, 3, 0))
        return mb, boxes
    return go
def seaweed(mb, R, x, y, z):
    for _ in range(L3(9, 5, 2)): blade(mb, R, (x+R.gauss(0, .16), y+R.gauss(0, .03), z), -R.uniform(.2, .5), L3(.05, .08, .16), R.uniform(.1, .3), R.uniform(0, 6.28), 0, .55)
def shells_at(mb, R, x0, x1, y0, y1, k):
    for _ in range(k):
        with put(mb, R.uniform(x0, x1), R.uniform(y0, y1), 0, R.uniform(0, 360), 15), tint(mb, R.choice(('#F0D8C8', '#E8BFAE', '#F4EAD8'))): lathe(mb, [(.08, 0, .8), (.06, .03, 1), (0, .045, .95)], PLASTER, n=7)
def coast_boat(L, W, H_, cols, mast=False):
    def go(R):
        """Barca di legno a fasciame con panche, ordinate, remi; con l'albero anche sartie, boma e vela raccolta. Appoggia sulla sabbia a quota 0, prua verso -X."""
        mb = MB(); l = L/2; B = lambda t: W/2*max(0, 1-abs(t)**(2.4 if t < 0 else 3.2))**.7+.05; k = lambda t: .02+H_*.75*abs(t)**4; g = lambda t: H_+H_*(.62 if t < 0 else .34)*abs(t)**2.3
        f = tar_hull(mb, R, l, B, k, g, 7, col=cols[0], cols=cols, posts=False, rim=.42 if L < 5 else .62)
        ins = lambda u, v: (lambda p: Vector((p.x*.98, p.y*.93, max(p.z+.05, k(2*u-1)+.05))))(f(lerp(.012, .988, u), v))
        with tint(mb, '#A9835C'): sheet(mb, ins, L3(24, 14, 7), L3(14, 9, 6), W_PAINT[2], .72, lambda u, v: (tri_wave(v*5), tri_wave(u*4)), flip=False)
        with tint(mb, cols[-1]):
            for sg, h in ((-1, .55), (1, .30)): a = Vector((sg*l, 0, g(sg)-.1)); b = f(0.004 if sg < 0 else .996, .5); branch(mb, R, [b+Vector((-sg*.12, 0, -.05)), (a+b)*.5+Vector((sg*.05, 0, 0)), a+Vector((sg*.08, 0, .05)), a+Vector((sg*(.16 if sg < 0 else .08), 0, h*H_))], .10*L/5, .075*L/5, cols[-1])
        fl = H_*.34
        with tint(mb, '#96734F'):
            n = L3(9, 6, 0)
            for i in range(n):                                                                    # ordinate
                u = lerp(.12, .88, i/(n-1)); cord(mb, [ins(u, q/10)+Vector((0, 0, .02)) for q in range(11)], .032*L/5, '#8A6A48')
        with tint(mb, '#B08A5E'):
            for t in ((-.45, .05, .5) if not mast else (-.55, .30, .62)): plank(mb, R, (l*t, 0, H_*.78), (.26, 2*B(t)*.93, .05), long=1)
            for y in ((-.2, .2) if W < 1.7 else (-.42, -.14, .14, .42)): plank(mb, R, (0, y*W/1.9, fl), (L*.62, .24*W/1.7, .04), long=0)
        for i, (x, sg) in enumerate(((-.2, 1), (.25, -1)) if not mast else ((.55, -1), (.75, -1), (.35, -1))):   # remi
            with tint(mb, '#A88A64'):
                if mast: a, b = Vector((x*l, sg*W*.30, H_*1.05)), Vector((x*l+.9, sg*(W*.5+1.7), .06)); log(mb, R, a, b, .035, .028, wob=.05, seg=2); d = (b-a).normalized(); log(mb, R, b-d*.55, b, .03, .10, wob=.05, seg=1, flat=.3)
                else: log(mb, R, (-l*.62, sg*.18, H_*.9), (l*.60, sg*.30, H_*.92), .030, wob=.05, seg=2); plank(mb, R, (l*.66, sg*.31, H_*.93), (.55, .15, .03), long=0)
        goods(mb, R, fl+.03, (('basket', -l*.28, 0), ('rope', l*.30, .05)) if not mast else (('barrel', -l*.30, .30), ('barrel', -l*.12, -.38), ('basket', l*.16, .25), ('trap', l*.46, 0), ('rope', -l*.62, 0)))
        fish_heap(mb, R, (-l*.28 if not mast else l*.16), (0 if not mast else .25), fl+.17, .15, 5)
        boxes = [((-l*.80, -W*.42, -.2), (l*.80, W*.42, H_*.95))]
        if mast:
            mt = H_+4.4; mx = -l*.10; log(mb, R, (mx, 0, fl), (mx+.06, 0, mt), .11, .065, wob=.05, seg=6); wrap(mb, mx, 0, H_+.9, .125, 4); wrap(mb, mx+.05, 0, mt-.55, .09, 4)
            for t in (-.96, -.34, .12, .22, .95):
                for sg in ((0,) if abs(t) > .9 else (-1, 1)): e = Vector((l*t, sg*B(t)*.97, g(t)+.02)) if t > -.9 else Vector((-l-.10, 0, g(-1)+.30)); cord(mb, [Vector((mx+.05, 0, mt-.5)), (Vector((mx+.05, 0, mt-.5))+e)*.5+Vector((0, 0, -.06)), e], .020)
            for sg in (-1, 1):                                                                    # griselle
                a0, a1 = Vector((l*-.34, sg*B(-.34)*.97, g(-.34))), Vector((l*.12, sg*B(.12)*.97, g(.12))); tp = Vector((mx+.05, 0, mt-.5)); [cord(mb, [a0.lerp(tp, q), a1.lerp(tp, q)], .013) for q in (.12, .24, .36, .48, .60)] if C.lod < 2 else None
            a, b = Vector((mx+.1, 0, H_+1.05)), Vector((l*.98, .25, H_+1.45)); log(mb, R, a, b, .06, .045, wob=.05, seg=3)
            with tint(mb, '#D9C6A0'):                                                              # vela raccolta sul boma
                N, m = L3(16, 9, 5), L3(9, 6, 4); vs, cs = [], []
                for i in range(N+1):
                    t = i/N; c = a.lerp(b, .06+.88*t)+Vector((0, 0, -.10)); r_ = (.17*math.sin(math.pi*min(1, max(.04, t)))**.5)*(1+.16*math.sin(i*2.1))
                    for q in range(m): an = 2*math.pi*q/m; vs.append(c+Vector((0, math.cos(an)*r_*1.05, math.sin(an)*r_*.95))); cs.append(.72+.38*max(0, math.sin(an))+.10*math.sin(i*1.7+q*2))
                mb.add(vs, [(i*m+q, i*m+(q+1) % m, (i+1)*m+(q+1) % m, (i+1)*m+q) for i in range(N) for q in range(m)]+[tuple(range(m))[::-1], tuple(range(N*m, N*m+m))], [uv(PLASTER, tri_wave(i*.13), q/m) for i in range(N+1) for q in range(m)], cs, smooth=False)
            for t in (.15, .32, .5, .68, .85): p = a.lerp(b, t); cord(mb, [p+Vector((0, math.cos(q)*.20, -.10+math.sin(q)*.20)) for q in (2*math.pi*j/8 for j in range(9))], .016) if C.lod < 2 else None
            hung_net(mb, R, l*.35, l*.80, -B(.5)*1.02-.02, g(.55)+.04, .62, 2.)
            for i, (x, y) in enumerate(((-l*.55, -W*.62), (-l*.30, -W*.70))): goods(mb, R, 0, (('barrel', x, y),))
            boxes += [((mx-.15, -.15, 0), (mx+.2, .15, mt))]
        for sg in (-1, 1): log(mb, R, (sg*l*.38, -W*.62, -.02), (sg*l*.36, -W*.36, H_*.60), .06, wob=.12, seg=1); log(mb, R, (sg*l*.38, W*.62, -.02), (sg*l*.36, W*.36, H_*.60), .06, wob=.12, seg=1)
        shells_at(mb, R, -l, l, -W, -W*.6, L3(5, 2, 0)); [blade(mb, R, (R.uniform(-l, l), R.choice((-1, 1))*W*.55, 0), R.uniform(.08, .2), L3(.03, .05, .1), .5, R.uniform(0, 6.28), 0, .7) for _ in range(L3(8, 4, 2))]
        return mb, boxes
    return go
def coast_catch(R):
    """Il pescato sulla banchina: casse di pesce, nasse impilate, galleggianti e una rete ammucchiata. 2,4 m; quota 0 = piano."""
    mb = MB()
    for x, y, rz, h in ((-.75, 0, 8, 0), (-.12, .1, -6, 0), (-.72, .05, 14, .38)):
        with put(mb, x, y, h, rz): crate(mb, R, .58, .36)
        fish_heap(mb, R, x, y, h+.30, .20, 7)
    trap(mb, R, .62, .15, 0, .34, .60); trap(mb, R, 1.12, -.05, 0, .32, .56); trap(mb, R, .86, .08, .56, .32, .56, 6)
    web(mb, R, lambda u, v: Vector((.10+.95*u, -.62+.42*v+.05*math.sin(u*13), .26*math.sin(math.pi*u)**.7*math.sin(math.pi*min(1, v*1.0))+.05*math.sin(u*17+v*9)**2+.02)), 16, 9, floats=0)
    for i in range(5):
        with put(mb, .25+.17*i, -.72+.06*(i % 2), 0), tint(mb, ('#C4543A', '#6FB6A8', '#D8C48E')[i % 3]): lathe(mb, [(0, 0, .7), (.07, .03, 1), (.09, .09, 1.1), (.07, .16, 1), (0, .19, .9)], PLASTER, n=L3(10, 7, 5))
    goods(mb, R, 0, (('rope', -.35, -.62), ('barrel', -1.25, .35))); [blade(mb, R, (R.uniform(-1, 1), .45, 0), R.uniform(.06, .16), .03, .5, R.uniform(0, 6.28), 0, .7) for _ in range(5)]
    return mb, [((-1.1, -.35, 0), (.25, .45, .65)), ((.3, -.35, 0), (1.45, .5, .95))]
def coast_stairs(R):
    """Scala di pietra stretta sul pendio: passaggio 1,7 m, sale 3,25 m su 7,8 m, paletti e corda sul lato destro."""
    mb, _ = _stairs_worn(R, 1.7); L, H = 7.8, 3.25; Z = lambda y: (y+L/2)*H/L; P_ = []
    for i in range(6):
        y = lerp(-L/2+.3, L/2-.2, i/5); x = 1.20+R.uniform(-.06, .06); z = Z(y); log(mb, R, (x, y, z-.4), (x+R.uniform(-.06, .08), y, z+1.05), .06, .05, wob=.16); P_.append(Vector((x+.02, y, z+.92)))
    for a, b in zip(P_, P_[1:]): cord(mb, sag(a, b, .16) if callable(sag) else [a, b], .026)
    return mb, [((-.95, -L/2, -.3), (.95, L/2, 0), 0., H)]
def windward(f, wall='#93C4BE', wall2='#6C9FA8', shut='#D8744C'):
    """La riva sopravvento: gli stessi mestieri, muri d'acqua e imposte corallo."""
    def go(R):
        global PINK, PINK2, TEAL
        old = PINK, PINK2, TEAL; PINK, PINK2, TEAL = wall, wall2, shut
        try: return f(R)
        finally: PINK, PINK2, TEAL = old
    return go
# ---------- seconda ondata (concept 09): case fitte sulla rupe, con sagome diverse fra loro
def loft_house(R):
    """Casa del loft delle reti: zoccolo di pietra di due piani, stanza di legno col timpano sul fronte, ballatoio su pali, grandi reti appese e scala esterna a destra."""
    mb = MB(); a, b, F, X, Y, H = 1.6, 1.3, 2.6, 1.5, 1.2, 2.0; top = F+H
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -b, b)):
        with put(mb, x, y, 0, rz), tint(mb, '#AFA397'): stone_wall(mb, R, w, F-.25, z0=-.5, hole=(.55, 1.65, -1, 2.05) if q == 0 else None, row=(.24, .38), wd=(.32, .70))
    with put(mb, -.50, -b-.02, .05): door(mb, R, .95, 1.90, arch=False, col=TEAL, stones=False)
    with put(mb, .90, -b-.08, .95): win(mb, R, .55, .60, frame=TEAL, shutters=TEAL, lit=True)
    x0, x1, y0, y1 = -2.25, 2.1, -2.3, b+.15; slab(mb, R, x0, x1, y0, y1, F)
    with tint(mb, OLDW):
        for x in (x0+.18, x1-.18): log(mb, R, (x, y0+.2, -.5), (x+.04, y0+.2, F+.95), .12, .09, wob=.16); wrap(mb, x+.03, y0+.2, F-.5, .14, 3)
        for x in (-1.0, 1.0): log(mb, R, (x, -b, F-1.0), (x, y0+.35, F-.22), .08, wob=.12)
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):                                   # stanza di legno, con intonaco rosa sotto il davanzale
        gp = {0: [(.30, 1.20, F, F+1.75), (1.55, 2.70, F+.80, F+1.65)], 1: [(.60, 1.75, F+.80, F+1.60)], 2: [(.95, 2.05, F+.80, F+1.55)], 3: [(.55, 1.80, F+.80, F+1.60)]}[q]
        with put(mb, x, y, 0, rz):
            wall_boards(mb, R, 0, w, 0, F, top, ('#B4935F', '#9E8157', '#C4A470', '#8E7550'), .20, gp); quad(mb, [(0, .04, F), (w, .04, F), (w, .04, top), (0, .04, top)], PLASTER, (.22, .16, .12))
            for g_ in gp:
                if g_[2] > F:
                    with put(mb, (g_[0]+g_[1])/2, -.05, g_[2]): win(mb, R, g_[1]-g_[0]-.08, g_[3]-g_[2]-.04, frame='#8A5A3C', lit=True, shutters=TEAL if q == 0 else None)
                else:
                    with put(mb, (g_[0]+g_[1])/2, -.03, F): door(mb, R, g_[1]-g_[0], 1.75, arch=False, col=TEAL, stones=False, step=False)
            with tint(mb, OLDW): [log(mb, R, (x_, -.05, F-.05), (x_, -.05, top+.05), .085, wob=.12) for x_ in (0, w)]; log(mb, R, (-.1, -.07, top), (w+.1, -.07, top), .09, wob=.1); log(mb, R, (-.05, -.07, F+.72), (w+.05, -.07, F+.72), .05, wob=.1) if q else None
    with put(mb, 0, 0, 0, 90): swept_gable(mb, R, -Y-.80, Y+.55, X+.70, top-.40, top+1.05, col='#8A7152', spots=(), sag=.24, board=DRIFT, su=.34, sv=.50, lift=.22)
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, top, rz): tri_front(mb, R, X, 1.12, col='#B4935F', wood=OLDW); glow(mb, R, 0, -.06, .22, .42, .40, False)
    for p, q in (((x0+.12, y0+.1), (x1-.12, y0+.1)), ((x0+.12, y0+.1), (x0+.12, y1-.2)), ((x1-.12, y0+.1), (x1-.12, -1.0))): rail(mb, R, (*p, F), (*q, F), .88, 3)
    for x in (x0+.18, x1-.18): branch(mb, R, [(x, y0+.2, F+.9), (x*1.02, y0+.05, F+1.25), (x*1.06, y0-.12, F+1.30)], .07, .05, OLDW)
    hung_net(mb, R, x0+.1, -.95, y0+.02, F+.86, 2.75, 2.); hung_net(mb, R, .55, x1-.05, y0+.02, F+.86, 2.15, 4.)
    with put(mb, x0-.02, -.3, 0, -90): hung_net(mb, R, -1.5, 1.2, 0, F+.86, 2.2, 6.)
    stair(mb, R, (a+.95, -2.9, 0), (a+.95, .45, F), .95, rails=(1, -1)); slab(mb, R, x1-.05, a+1.45, .40, y1, F)
    for y in (.6, y1-.1): log(mb, R, (a+1.35, y, -.4), (a+1.33, y, F-.15), .09, wob=.14)
    for x, y, z in ((x0+.18, y0-.12, F+1.20), (x1-.18, y0-.12, F+1.20), (-1.15, -b-.25, 2.05), (.35, -Y-.55, top-.35)): lantern(mb, R, x, y, z)
    for i, x in enumerate((-.55, -.15, .25)):
        cord(mb, [Vector((x, y0, F-.18)), Vector((x, y0, F-.50-.14*(i % 2)))], .012)
        with put(mb, x, y0, F-.74-.14*(i % 2)), tint(mb, ('#6FB6A8', '#C98E52')[i % 2]): lathe(mb, [(0, 0, .7), (.09, .04, 1), (.12, .13, 1.2), (.09, .22, 1.1), (0, .26, 1)], PLASTER, n=L3(10, 7, 5))
    log(mb, R, (.45, -b-.45, 2.05), (1.75, -b-.45, 2.05), .04, wob=.1); fishes(mb, R, (.55, -b-.45, 2.03), (1.65, -b-.45, 2.03), 6, .42)
    goods(mb, R, F+.01, (('trap', -1.9, -1.9), ('rope', -1.85, .2), ('barrel', 1.7, -1.85), ('pot', .9, -2.0))); goods(mb, R, 0, (('barrel', -1.95, -1.3), ('crate', -2.0, -.45), ('barrel', 1.25, -b-.55), ('basket', .55, -b-.6), ('trap', -1.6, -2.0), ('rope', .2, -2.0)))
    cushions_(mb, R, [(R.uniform(-1.8, 1.8), R.choice((-b-.2, b+.25)), 0, R.uniform(.16, .30)) for _ in range(7)]); tufts_at(mb, R, -a, a, b+.1, b+.5, 0, L3(12, 6, 3))
    return mb, [((-a-.1, -b-.1, -.5), (a+.1, b+.1, F-.25)), ((x0, y0, F-.25), (x1, y1, F)), ((-X, -Y, F), (X, Y, top+.9)), ((a+.45, -2.9, -.3), (a+1.45, .45, F), 0., F), ((x1, .40, F-.25), (a+1.45, y1, F)),
                ((x0+.05, y0+.08, -.5), (x0+.32, y0+.34, F-.25)), ((x1-.32, y0+.08, -.5), (x1-.05, y0+.34, F-.25))]
def gallery_houses(R):
    """Due case rosa alte unite da una galleria coperta di legno: timpano sul fronte a sinistra, gronda sul fronte a destra, passaggio sotto."""
    mb = MB(); X, Y, z = 1.40, 1.55, .50; cx = 2.85; G, gy0, gy1 = 2.55, -1.35, .55; heads = []
    for sg, H in ((-1, 3.15), (1, 3.55)):
        top = z+H; heads.append(top)
        with put(mb, sg*cx, 0, 0):
            stone_plinth(mb, R, X+.12, Y+.12, z)
            for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
                inner = q == (1 if sg < 0 else 3)
                with put(mb, x, y, 0, rz):
                    with thick(1.10): timber_wall(mb, R, w, H, z, PINK if sg < 0 else PINK2, 2, brace=(), wood=OLDW)
                    with tint(mb, OLDW): beam(mb, R, (-.05, G-.08), (w+.05, G-.08), .15, .18); beam(mb, R, (-.05, top-.05), (w+.05, top-.05), .19, .20)
                    if q == 0:
                        with put(mb, w/2+sg*.35, -.05, z): door(mb, R, .98, 1.90, arch=False, col=TEAL, stones=False, step=False)
                        with put(mb, w/2-sg*.75, -.07, z+.90): win(mb, R, .58, .66, frame=TEAL, lit=True, shutters=None)
                        for dx in (-.62, .62):
                            with put(mb, w/2+dx, -.07, G+.30): win(mb, R, .56, .66, frame=TEAL, lit=True, shutters=TEAL if dx*sg > 0 else None, box=sg < 0 and dx < 0)
                    elif not inner:
                        with put(mb, w/2, -.07, z+.90): win(mb, R, .68, .72, frame=TEAL, lit=True, shutters=TEAL)
                        with put(mb, w/2, -.07, G+.30): win(mb, R, .60, .66, frame=TEAL, lit=True)
                    else:
                        lx = (gy0+gy1)/2; lx = (lx+Y) if sg < 0 else (Y-lx)
                        with put(mb, lx, -.04, G): door(mb, R, .90, 1.60, arch=False, col=TEAL, stones=False, step=False)
            if sg < 0:
                with put(mb, 0, 0, 0, 90): swept_gable(mb, R, -Y-.62, Y+.45, X+.55, top-.40, top+1.20, col=COAL_, spots=(), sag=.28, board=DRIFT, su=.44, sv=.38)
                for y, rz in ((-Y, 0), (Y, 180)):
                    with put(mb, 0, y, top, rz): tri_front(mb, R, X, 1.26, col=PINK, wood=OLDW)
            else:
                swept_gable(mb, R, -X-.45, X+.60, Y+.65, top-.40, top+1.15, col='#6E5A55', spots=(), sag=.34, board=DRIFT, su=.44, sv=.38)
                for x, rz in ((-X, -90), (X, 90)):
                    with put(mb, x, 0, top, rz): tri_front(mb, R, Y, 1.20, col=PINK2, wood=OLDW)
            with put(mb, sg*.35, 0, 0): steps_stone(mb, R, -Y-.14, 1.35, 3, .165, .28)
            lantern(mb, R, sg*.35-.72, -Y-.32, G-.45); brick_stack(mb, R, sg*.55, .55, top+.35, top+1.75, .19)
    gx = cx-X                                                                                      # la galleria
    slab(mb, R, -gx-.05, gx+.05, gy0, gy1, G)
    with tint(mb, OLDW):
        for sg in (-1, 1):
            for y in (gy0+.15, gy1-.15): log(mb, R, (sg*gx, y, G-.85), (sg*(gx-.55), y, G-.20), .07, wob=.1, seg=2)
        for x in (-.55, .55): log(mb, R, (x, gy0+.08, G-.1), (x, gy0+.08, G+1.62), .065, wob=.1); log(mb, R, (x, gy1-.08, G-.1), (x, gy1-.08, G+1.62), .065, wob=.1)
        log(mb, R, (-gx, gy0+.08, G+1.60), (gx, gy0+.08, G+1.63), .075, wob=.08); log(mb, R, (-gx, gy1-.08, G+1.60), (gx, gy1-.08, G+1.63), .075, wob=.08)
        wall_boards(mb, R, -gx, gx, gy1-.04, G, G+1.58, ('#A8875A', '#93764F', '#B8986A'), .22, [(-1.0, -.2, G+.6, G+1.25), (.2, 1.0, G+.6, G+1.25)])
    for x in (-.6, .6): glow(mb, R, x, gy1-.08, G+.62, .70, .60, False)
    rail(mb, R, (-gx, gy0+.08, G), (gx, gy0+.08, G), .88, 3)
    with put(mb, 0, (gy0+gy1)/2, 0): swept_gable(mb, R, -gx+.02, gx-.02, (gy1-gy0)/2+.38, G+1.20, G+2.05, col='#9A7A54', spots=(), sag=.06, board=DRIFT, su=.30, sv=.42, lift=.20)
    lantern(mb, R, .0, gy0-.10, G+1.30); hung_net(mb, R, -gx+.15, -.35, gy0+.02, G+.82, 1.25, 3.); draped(mb, R, .55, gy0+.08, G+.90, .55, .62, '#5E9384', '#D9D0A8'); draped(mb, R, 1.10, gy0+.08, G+.90, .36, .45, '#B9563E', '#E8C978')
    log(mb, R, (-gx+.1, gy1-.1, G-.35), (gx-.1, gy1-.1, G-.35), .04, wob=.1); fishes(mb, R, (-.95, gy1-.1, G-.38), (.95, gy1-.1, G-.38), 9, .44)
    goods(mb, R, 0, (('barrel', -.95, .65), ('barrel', -.45, .95), ('crate', .85, .75), ('basket', .35, -.2), ('trap', -cx-.9, -Y-.6), ('barrel', cx+1.05, -Y-.55), ('pot', -cx+1.15, -Y-.55), ('rope', cx-1.1, -Y-.75)))
    fish_heap(mb, R, .35, -.2, .16, .15, 5)
    bushes(mb, R, ((-cx-1.35, -Y-.35, 0, .55), (cx+1.35, -Y-.1, 0, .6)), bloom='#E8D9E0'); cushions_(mb, R, [(R.uniform(-4.2, 4.2), Y+.3, 0, R.uniform(.16, .30)) for _ in range(9)]); tufts_at(mb, R, -cx-X, cx+X, Y+.15, Y+.5, 0, L3(14, 6, 3))
    return mb, [((-cx-X-.15, -Y-.15, -.5), (-cx+X+.15, Y+.15, heads[0]+.7)), ((cx-X-.15, -Y-.15, -.5), (cx+X+.15, Y+.15, heads[1]+.7)), ((-gx, gy0, G-.22), (gx, gy1, G+1.9)),
                ((-cx-.33, -Y-.98, -.4), (-cx-.35+.70, -Y-.12, 0), 0., z), ((cx+.35-.68, -Y-.98, -.4), (cx+.35+.68, -Y-.12, 0), 0., z)]
def shell_house(R):
    """Casa stretta a due piani: piano di sopra a sbalzo, tetto ripido di conchiglie rosa col timpano sul fronte, rastrelliera di pesci e banco a sinistra."""
    mb = MB(); X, Y, z, H1, H2, o = 1.45, 1.45, .45, 2.05, 1.65, .26; mid = z+H1; top = mid+H2; te = TEAL; stone_plinth(mb, R, X+.12, Y+.12, z)
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, PINK2): plaster_wall(mb, R, w, mid, z-.1, foot=.72)
            with tint(mb, OLDW): [log(mb, R, (x_, -.05, z-.1), (x_, -.05, mid), .095, wob=.14) for x_ in (0, w)]
            if q == 0:
                with put(mb, w/2+.40, -.07, z): door(mb, R, .98, 1.88, arch=False, col=te, stones=False, step=False)
                with put(mb, w/2-.70, -.09, z+.90): win(mb, R, .66, .70, frame=te, shutters=te, lit=True)
            else:
                with put(mb, w/2, -.09, z+.90): win(mb, R, .64, .70, frame=te, shutters=te if q == 1 else None, lit=True)
    for q, (x, y, rz, w) in enumerate(face_sides(-X-o, X+o, -Y-o, Y+o)):
        with put(mb, x, y, 0, rz):
            with thick(1.10): timber_wall(mb, R, w, H2, mid, PINK, 3, brace=(0,) if q % 2 else (), wood=OLDW)
            with tint(mb, OLDW): beam(mb, R, (-.08, mid), (w+.08, mid), .22, .22); beam(mb, R, (-.05, top-.05), (w+.05, top-.05), .19, .20); [log(mb, R, (x_, .45, mid-.55), (x_, -.02, mid-.06), .065, wob=.1, seg=2) for x_ in (.3, w/2, w-.3)]
            if q != 2:
                for x_ in ((w/2-.62, w/2+.62) if q == 0 else (w/2,)):
                    with put(mb, x_, -.07, mid+.50): win(mb, R, .60, .70, frame=te, lit=True, shutters=te, box=q == 0)
    with put(mb, 0, 0, 0, 90):
        L_ = Y+o; hw = X+o; zE, zR = top-.18, top+1.75
        for sg in (-1, 1):
            f = lambda u, v, sg=sg: Vector((lerp(-L_-.62, L_+.45, u), sg*(hw+.55)*(1-v), lerp(zE-.14, zR, v**1.16)+.46*(2*u-1)**2*(1 if u < .5 else .6)*(.3+.7*v)))
            shell_roof(mb, R, f)
            for u in (0, 1): branch(mb, R, [f(u, v)+Vector((0, 0, .09)) for v in (1, .75, .5, .25, 0)]+[f(u, 0)+Vector((0, sg*.24, -.04)), f(u, 0)+Vector((0, sg*.40, .14))], .12, .06)
        P_ = [Vector((lerp(-L_-.62, L_+.45, u), 0, zR+.10+.46*(2*u-1)**2*(1 if u < .5 else .6))) for u in [i/7 for i in range(8)]]
        branch(mb, R, [P_[0]+Vector((-.34, 0, .24))]+P_+[P_[-1]+Vector((.24, 0, .12))], .12, .13, forks=((1, (.15, .25, .36)), (7, (-.2, -.22, .40))))
    for y, rz in ((-Y-o, 0), (Y+o, 180)):
        with put(mb, 0, y, top, rz): tri_front(mb, R, X+o, 1.62, col=PINK, wood=OLDW); glow(mb, R, 0, -.06, .34, .48, .48, False)
    with put(mb, .40, 0, 0): steps_stone(mb, R, -Y-.14, 1.4, 3, .15, .28)
    with tint(mb, '#8A6F58'): [plank(mb, R, (-X-.55, lerp(-Y, Y, (i+.5)/11), mid-.32), (1.25, .25, .05), Matrix.Rotation(math.radians(-18), 4, 'Y')) for i in range(11)]                      # tettoia di sinistra
    for y in (-Y+.1, Y-.1): log(mb, R, (-X-1.08, y, -.3), (-X-1.06, y, mid-.45), .075, wob=.15)
    log(mb, R, (-X-.95, -Y+.1, mid-.70), (-X-.95, Y-.1, mid-.70), .04, wob=.1); fishes(mb, R, (-X-.95, -Y+.25, mid-.73), (-X-.95, Y-.25, mid-.73), 11, .46)
    slab(mb, R, -X-1.15, -X-.15, -.7, .7, .72)
    for y in (-.5, .5): log(mb, R, (-X-.95, y, -.3), (-X-.95, y, .55), .07, wob=.15)
    fish_heap(mb, R, -X-.65, .0, .76, .25, 8)
    lantern(mb, R, -.20, -Y-.30, z+1.85); lantern(mb, R, X+.12, -Y-o-.10, mid-.05); lantern(mb, R, -X-1.0, -Y-.05, mid-.55)
    brick_stack(mb, R, X-.35, .55, top+.4, top+1.95, .20)
    goods(mb, R, 0, (('barrel', -.95, -Y-.55), ('barrel', -1.55, -Y-.35), ('basket', -.40, -Y-.60), ('crate', X+.35, -Y-.3), ('pot', X+.45, .5), ('trap', X+.55, Y-.3), ('rope', -X-.6, -Y-.65)))
    hung_net(mb, R, -X+.2, X-.3, Y+.16, mid-.3, 1.3, 7.); cushions_(mb, R, [(R.uniform(-2, 2), R.choice((-Y-.25, Y+.3)), 0, R.uniform(.15, .28)) for _ in range(7)]); tufts_at(mb, R, -X, X, Y+.1, Y+.5, 0, L3(12, 6, 3))
    return mb, [((-X-.15, -Y-.15, -.5), (X+.15, Y+.15, mid-.2)), ((-X-o, -Y-o, mid-.2), (X+o, Y+o, top+1.2)), ((-X-1.15, -Y, -.4), (-X-.15, Y, .75)), ((-.30, -Y-.98, -.4), (1.10, -Y-.12, 0), 0., z)]
CRAG = {"coast_loft_house": weathered(loft_house), "coast_gallery_houses": weathered(gallery_houses), "coast_shell_house": weathered(shell_house)}   # in coda a tutto: i semi dei pezzi vecchi restano
COAST = {"coast_house_pink": house_pink, "coast_house_pink_long": house_pink_long, "coast_boat_cabin_a": boat_cabin('a'), "coast_boat_cabin_b": boat_cabin('b'), "coast_net_house": net_house, "coast_quay_house": quay_house,
         "coast_quay_300_a": quay('a'), "coast_quay_300_b": quay('b'), "coast_quay_300_corner": quay('corner'), "coast_quay_300_deck": quay('deck'), "coast_quay_300_steps": quay('steps'), "coast_smack": coast_boat(6.4, 2.3, .95, ('#5C4638', '#6E5342', '#7C604B', '#64503F', '#6E5342', '#4F9690', '#6A5040'), True),
         "coast_rowboat": coast_boat(3.7, 1.35, .58, ('#6E5342', '#86644A', '#745540', '#94735A', '#7A5A44', '#86644A', '#5E4838')), "coast_rowboat_teal": coast_boat(3.4, 1.3, .56, ('#6A5040', '#7A5C48', '#8A6A52', '#7A5C48', '#86644A', '#4F9690', '#5C4638')), "coast_catch": coast_catch, "coast_house_teal": windward(house_pink), "coast_house_teal_long": windward(house_pink_long, wall='#6C9FA8'), "coast_boat_cabin_teal": windward(boat_cabin('a')), "coast_quay_house_teal": windward(quay_house), "coast_stairs": in_stone(coast_stairs, ('#B9AEA2', '#A79C94', '#C9BDAE'))}
COAST = {n_: weathered(f_, 1.2 if "stairs" in n_ else .9 if "quay_300" in n_ else 1., 1.) if "boat" not in n_ or "cabin" in n_ else f_ for n_, f_ in COAST.items()}
LANDS["coast_fishmonger"] = weathered(fishmonger_shell); LANDS["coast_tide_tower"] = weathered(tide_tower)
