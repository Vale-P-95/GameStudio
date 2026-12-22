# La conca del Tarantasio e gli oggetti d'arena di Stillmere: isolotti, relitti, pali d'ormeggio, canne gialle, leva della trappola, barra di ghiaia, orlo delle polle. Quota 0 = pelo dell'acqua dove c'e' acqua.
FANGO = ('#4A3D2C', '#5A4A34', '#3C3226')
CANNE = ('#5F7A3A', '#7C8A3E', '#4E6A34', '#93904A'); FEBBRE = ('#DDB72A', '#C8A81E', '#E9CF3E', '#A9A02C', '#B98A1E')
def cane(mb, R, p, h, w, lean, az, c, plume=None):
    """Canna o foglia lunga che si piega: nastro a tre tratti nella superficie delle foglie, piede scuro e punta chiara."""
    d = Vector((math.cos(az), math.sin(az), 0)); a = az+math.pi/2+R.uniform(-.7, .7); s_ = Vector((math.cos(a), math.sin(a), 0))*w/2*L3(1, 1.7, 3); p = Vector(p); c = hx(c) if isinstance(c, str) else c; n = L3(4, 2, 1); vs, cs = [], []; q = R.uniform(.82, 1.14)
    for i in range(n+1):
        t = i/n; o = p+d*h*lean*t**2.2+Vector((0, 0, h*(t-.30*lean*t**3))); k = 1-.92*t**2.4; b = (.42+.72*min(1, t*1.7))*q
        if i == n: vs.append(o); cs.append(tuple(z*b*1.08 for z in c))
        else: vs += [o-s_*k, o+s_*k]; cs += [tuple(z*b for z in c), tuple(z*b*.86 for z in c)]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)]+[(2*n-2, 2*n-1, 2*n)]; o_ = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    if plume and C.lod < 2:                                                                       # pennacchio
        e = vs[-1]; pc = hx(plume)
        for i in range(L3(13, 4, 0)): t = i/13 if C.lod == 0 else i/4; g = e-Vector((0, 0, .30*t))-d*.05*t; lam(mb, g, Vector((math.cos(i*2.4)*.7+d.x*.6, math.sin(i*2.4)*.7+d.y*.6, .75)), R.uniform(.09, .15)*L3(1, 1.6, 2), .020*L3(1, 2, 3), pc, R.uniform(.75, 1.15))
    mb.t = o_
def clump(mb, R, x, y, z, h, k, cols, spread=.16, plume=None, pq=.22):
    for _ in range(L3(k, max(2, k*2//5), max(1, k//7))): cane(mb, R, (x+R.gauss(0, spread), y+R.gauss(0, spread), z), h*R.uniform(.55, 1.1), R.uniform(.030, .055), R.uniform(.06, .55), R.uniform(0, 6.28), R.choice(cols), plume if R.random() < pq else None)
def islet(r, seed):
    def go(R):
        """Isolotto di canne: dosso di torba con la riva che scende nell'acqua, muschio, sassi, radici e canne alte sul bordo. Si sale camminando."""
        mb = MB(); lobe = lambda a: 1+.13*math.sin(2*a+seed)+.07*math.sin(3*a+seed*2.1)+.04*math.sin(7*a+seed); gate = (seed*1.7) % 6.283
        def top(x, y):
            q = math.hypot(x, y)/(r*lobe(math.atan2(y, x))); g = n3((x*.35, y*.35, seed), 1.)*.22+n3((x*1.1, y*1.1, seed+5), 1.)*.09; e = lambda a, b: (lambda t: t*t*(3-2*t))(min(1, max(0, (q-a)/(b-a))))
            return .80+g*(1-e(.6, 1.))-1.05*e(.50, 1.)-5.6*max(0, q-1) if q < 1.5 else -3.1
        nr, na = L3(20, 11, 6), L3(56, 32, 16); RR = [1.42*(i/nr)**.95 for i in range(nr+1)]; vs, cs, us = [], [], []; to, mu, pa = hx('#6A5638'), hx('#3A3024'), hx('#66743A')
        for i, q in enumerate(RR):
            for j in range(na):
                a = 6.2832*j/na; x, y = math.cos(a)*q*r*lobe(a), math.sin(a)*q*r*lobe(a); z = top(x, y); g = .5+1.6*n3((x*.8, y*.8, seed+9), 1.); w = min(1, max(0, (z-.12)/.35)); b = tuple(lerp(m, lerp(t, p, min(1, max(0, g))), w) for m, t, p in zip(mu, to, pa)); k = .9+.7*n3((x*2.3, y*2.3, seed), 1.); vs.append(Vector((x, y, z))); cs.append(tuple(e_*k for e_ in b)); us.append(uv(S_PAINT[2], tri_wave(x*.42), tri_wave(y*.42)))
        F = [(i*na+j, (i+1)*na+j, (i+1)*na+(j+1) % na, i*na+(j+1) % na) for i in range(1, nr) for j in range(na)]+[(0, na+j, na+(j+1) % na) for j in range(na)]; used = [0]+list(range(na, len(vs))); mp = {o: i for i, o in enumerate(used)}; mb.t = None; mb.add([vs[i] for i in used], [tuple(mp[k] for k in f) for f in F], [us[i] for i in used], [cs[i] for i in used])
        ga = lambda a: abs((a-gate+math.pi) % 6.2832-math.pi)
        for _ in range(L3(118, 118, 60)):                                                         # canne sul bordo, con un varco per salire
            a = R.uniform(0, 6.2832); q = R.uniform(.72, 1.08); 
            if ga(a) < .42: continue
            x, y = math.cos(a)*q*r*lobe(a), math.sin(a)*q*r*lobe(a); clump(mb, R, x, y, top(x, y)-.05, R.uniform(1.5, 2.5), 12, CANNE, .20, '#A98A5C', .16)
        for _ in range(L3(84, 40, 12)):                                                          # carici bassi e felci all'interno
            a, q = R.uniform(0, 6.2832), .70*math.sqrt(R.random()); x, y = math.cos(a)*q*r, math.sin(a)*q*r; clump(mb, R, x, y, top(x, y)-.03, R.uniform(.22, .60), 8, CANNE, .12)
        for _ in range(L3(2600, 620, 90)):                                                        # erba fitta a chiazze, da un filo a tre triangoli
            a, q = R.uniform(0, 6.2832), .90*math.sqrt(R.random()); x, y = math.cos(a)*q*r*lobe(a), math.sin(a)*q*r*lobe(a); g = n3((x*.55, y*.55, seed+3), 1.)
            if g < -.16: continue
            blade(mb, R, (x, y, top(x, y)-.03), R.uniform(.16, .42)*(1+1.4*max(0, g)), L3(.038, .085, .26), R.uniform(.25, .9), R.uniform(0, 6.2832), R.choice((0, 0, 1, 2)), .55)
        for _ in range(L3(8, 5, 0)): a, q = R.uniform(0, 6.2832), .62*math.sqrt(R.random()); x, y = math.cos(a)*q*r, math.sin(a)*q*r; fern(mb, R, x, y, top(x, y), R.uniform(.5, .85))
        for i in range(L3(20, 11, 5)):
            a, q = R.uniform(0, 6.2832), math.sqrt(R.random())*.95; x, y = math.cos(a)*q*r, math.sin(a)*q*r; moss(mb, R, (x, y, top(x, y)-.03), R.uniform(.18, .50), R.choice(SMUSCHIO), .32)
        for i in range(9):                                                                        # sassi a gruppi sulla riva
            a = gate+(R.uniform(-.55, .55) if i < 4 else R.uniform(.6, 5.6)); 
            with tint(mb, R.choice(SPIETRA)):
                for j in range(L3(4, 3, 1)): b, q = a+R.gauss(0, .06), R.uniform(.80, 1.02); x, y = math.cos(b)*q*r*lobe(b), math.sin(b)*q*r*lobe(b); s_ = R.uniform(.55, 1.05) if j == 0 else R.uniform(.2, .45); boulder(mb, R, (x, y, top(x, y)-.30*s_), (s_*1.25, s_, s_*.8), rough=.14)
        a = gate+2.3; x, y = math.cos(a)*r*.62, math.sin(a)*r*.62; u = Vector((math.cos(a+.5), math.sin(a+.5), 0)); b_ = Vector((x, y, top(x, y)))    # legno portato dall'acqua
        limb(mb, R, [b_-u*1.6+Vector((0, 0, .16)), b_-u*.4+Vector((0, 0, .24)), b_+u*1.1+Vector((0, 0, .10)), b_+u*2.4-Vector((0, 0, .50))], lambda t: lerp(.20, .13, t), '#A99C88', 12, .20, .16, .5, seed)
        for t_, l, s2 in ((-.9, 1.0, 1), (-.2, .8, -1), (.6, .7, 1)): o = b_+u*t_+Vector((0, 0, .25)); v = Vector((-u.y*s2, u.x*s2, .9)); limb(mb, R, [o, o+v*l*.5+u*.1, o+v*l*.85+u*.35], lambda t: lerp(.075, .016, t), '#A99C88', 7, .16, .12, .4, seed+t_)
        for k in range(L3(9, 5, 0)):                                                              # radici che scendono in acqua
            a = R.uniform(0, 6.2832); 
            if ga(a) < .4: continue
            P_ = [Vector((math.cos(a+w_)*r*lobe(a)*q, math.sin(a+w_)*r*lobe(a)*q, 0)) for q, w_ in ((.74, 0), (.88, R.uniform(-.05, .05)), (.99, R.uniform(-.08, .08)), (1.08, R.uniform(-.1, .1)))]; [setattr(p, 'z', top(p.x, p.y)+e) for p, e in zip(P_, (-.04, .07, .06, -.1))]; limb(mb, R, P_, lambda t: lerp(.09, .03, t), '#5A4632', 8, .16, .14, .5, k)
        m = 40; ring = lambda q: [Vector((math.cos(6.2832*j/m)*q*r*lobe(6.2832*j/m), math.sin(6.2832*j/m)*q*r*lobe(6.2832*j/m), 0)) for j in range(m)]; V = [Vector((0, 0, top(0, 0)))]; G = []; Q = (.25, .5, .62, .72, .82, .91, 1., 1.1, 1.25, 1.42)
        for q in Q: V += [Vector((p.x, p.y, top(p.x, p.y))) for p in ring(q)]
        G = [(0, 1+j, 1+(j+1) % m) for j in range(m)]+[(1+i*m+j, 1+(i+1)*m+j, 1+(i+1)*m+(j+1) % m, 1+i*m+(j+1) % m) for i in range(len(Q)-1) for j in range(m)]
        blade(mb, R, (r*.5, 0, top(r*.5, 0)-.02), .3, .03, .3, 0, 0, .7)
        return mb, [('mesh', V, G)]
    return go
def wreck_hull(mb, R, L, hole, heel, z, col='#4A3F38'):
    """Mezzo scafo in fasciame con le ordinate a vista dove manca. L = mezza lunghezza, lungo X; heel = sbandamento in gradi attorno a X."""
    B = lambda t: 1.42*max(0, 1-abs(t)**2.7)**.62+.05; k = lambda t: .05+(1.55 if t < 0 else .9)*abs(t)**3.6; g = lambda t: 1.72+(1.10 if t < 0 else .55)*abs(t)**2.2
    with put(mb, 0, 0, z, 0, heel):
        cols = ('#7C6C5E', '#665A4E', '#8A7866', '#584E46', '#766756'); f = tar_hull(mb, R, L, B, k, g, 8, hole, col, True, cols, .8); inn = lambda u, v, d=.10: (lambda p, q: p+(q-p).normalized()*d)(f(u, v), Vector((L*(2*u-1), 0, g(2*u-1)+.3)))
        n = L3(26, 14, 8); [mb.add([inn(u, v, .055) for u, v in ((i/n*.96+.02, (j)/6), ((i+1)/n*.96+.02, j/6), ((i+1)/n*.96+.02, (j+1)/6), (i/n*.96+.02, (j+1)/6))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(W_PAINT[2], a, b) for a, b in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))], [tuple(e*q for e in hx('#6A5A4A')) for q in (.75, .75, .6, .6)], smooth=False) for i in range(n) for j in range(6) if not hole(*(f((i+.5)/n*.96+.02, (j+.5)/6)))]
        for i in range(L3(13, 9, 5)):                                                             # ordinate
            u = .07+.86*i/L3(12, 8, 4); P_ = [inn(u, v, .12) for v in (.0, .14, .30, .5, .70, .86, 1.)]; up = [P_[0]+(P_[0]-P_[1])*R.uniform(.05, .35)]+P_+[P_[-1]+(P_[-1]-P_[-2])*R.uniform(.05, .35)]; limb(mb, R, up, lambda t: .075*(1-.35*abs(2*t-1)**4), '#7A6A58', 7, .22, .08, .2, i, W_PAINT[1])
        with tint(mb, '#6A5A48'): plank(mb, R, (0, 0, .34), (L*1.62, .26, .16), long=0); [plank(mb, R, (x, 0, g(x/L)-.35), (.24, B(x/L)*1.92, .07), long=1) for x in (-L*.5, L*.12, L*.62)]
    return f
def marsh_wreck(kind):
    def go(R):
        """Relitto di barca da carico, 9 x 3 m: copertura piena alta 2,5 m sull'acqua, fasciame sfondato, ordinate a vista, alghe e canne. Lungo Y."""
        mb = MB(); L = 4.25
        with put(mb, 0, 0, 0, 90):
            if kind == 'a':
                hole = lambda x, y, z: (y > .15 and -.9 < x < 1.9 and z > .45+.35*math.sin(x*3.1)) or (y < 0 and 2.3 < x < 3.5 and z > 1.0)
                wreck_hull(mb, R, L, hole, 15, -.62)
                with tint(mb, '#6B5C4A'):                                                         # albero spezzato appoggiato al bordo
                    log(mb, R, (-.7, .1, -.3), (-.35, -.35, 2.35), .15, .13, wob=.12); log(mb, R, (-.35, -.42, 2.30), (3.6, -1.75, .10), .13, .08, wob=.14)
                [lam(mb, Vector((-.35+R.gauss(0, .05), -.35+R.gauss(0, .05), 2.28)), Vector((R.gauss(0, .3), R.gauss(0, .3), 1)), R.uniform(.12, .34), .045, hx('#C2A67C'), R.uniform(.7, 1.1)) for _ in range(L3(12, 5, 0))]
                cord(mb, sag((-.36, -.40, 2.2), (-3.7, -.2, 2.35), .55), .022); ribbon(mb, R, [(1.2, -.98, 1.42), (1.25, -1.05, .95), (1.15, -1.0, .35)], .62, '#A8977C')
            else:
                hole = lambda x, y, z: x > .35+.5*math.sin(z*4.7+y*2) or (y < -.1 and -2.2 < x < -.9 and z > .9)
                wreck_hull(mb, R, L, hole, -11, -.55); chi = lambda x: Vector((x, .0, -.42))
                with tint(mb, '#5E5042'): log(mb, R, chi(.2), Vector((4.2, .1, -.30)), .15, .11, wob=.12)
                with put(mb, 2.75, -.35, -.30, 24, 0, 0):                                         # murata di poppa caduta in acqua, inclinata: chiude la vista
                    for i in range(L3(8, 6, 4)):
                        z_ = .10+i*L3(.27, .36, .54)
                        with put(mb, R.uniform(-.12, .12), .30*z_, z_, R.uniform(-1.5, 1.5), -17, R.uniform(-2, 2)), tint(mb, R.choice(('#6A5A4C', '#5A4C42', '#77664F'))): plank(mb, R, (0, 0, .12), (R.uniform(2.7, 3.3), .07, L3(.29, .38, .56)), long=0, bev=.012)
                    for x in (-1.1, -.2, .8, 1.35): limb(mb, R, [(x, .14, -.2), (x+.03, .52, 1.0), (x, .92, 2.3)], lambda t: .075, '#7A6A58', 7, .22, .08, .2, x, W_PAINT[1])
        for _ in range(L3(30, 14, 3)): y = R.uniform(-4.1, 4.1); sg = R.choice((-1, 1)); clump(mb, R, sg*R.uniform(1.25, 1.75)*(1-.05*y*y/2), y, -.6, R.uniform(1.1, 2.0), 11, CANNE, .13, '#A98A5C', .12)
        for _ in range(L3(20, 9, 2)): y = R.uniform(-3.4, 3.4); x = R.choice((-1, 1))*R.uniform(.95, 1.35); moss(mb, R, (x, y, R.uniform(-.05, .10)), R.uniform(.12, .30), R.choice(SMUSCHIO), .5, .3)
        for _ in range(L3(7, 4, 2)):                                                              # tavole sparse
            y, x = R.uniform(-4.4, 4.4), R.choice((-1, 1))*R.uniform(1.5, 2.1)
            with put(mb, x, y, R.uniform(-.06, .02), R.uniform(0, 180), R.uniform(-9, 9), R.uniform(-5, 5)), tint(mb, R.choice(('#8A7A66', '#77664F', '#6A5A4C'))): plank(mb, R, (0, 0, 0), (R.uniform(.8, 1.7), .20, .045), long=0)
        blade(mb, R, (1.3, 0, -.4), .5, .03, .3, 0, 0, .6)
        return mb, [((-1.25, -3.3, -1.5), (1.25, 3.3, 1.75), 'rot', 0), ((-.55, -4.3, -.5), (.55, -3.3, 2.3), 'rot', 0), ((-.55, 3.3, -.5), (.55, 4.3, 2.0), 'rot', 0)]
    return go
def marsh_mooring_post(R):
    """Palo d'ormeggio della conca, 2 m sull'acqua: tronco consumato, cima avvolta, anello di ferro, alghe al pelo dell'acqua."""
    mb = MB(); limb(mb, R, [(.10, .05, -2.8), (.05, .02, -.8), (0, 0, .6), (.02, -.01, 2.02)], lambda t: lerp(.22, .175, t), '#7A6650', 14, .18, .10, .25, 3, None, False)
    with tint(mb, '#B59A74'): lathe(mb, [(.185, 0, .8), (.17, .045, 1.), (.09, .075, 1.05), (0, .08, 1.)], PLASTER, (.02, -.01, 2.0), n=L3(14, 8, 5))
    wrap(mb, .01, 0, 1.46, .215, 5); 
    if C.lod < 2:
        cord(mb, [Vector((.20, -.12, 1.40)), Vector((.30, -.20, 1.05)), Vector((.27, -.24, .55)), Vector((.36, -.30, .02)), Vector((.62, -.42, -.10))], .024)
        with put(mb, 0, -.20, 1.02): m = L3(14, 8, 0); cord(mb, [Vector((math.cos(6.2832*i/m)*.10, -.03, math.sin(6.2832*i/m)*.10-.09)) for i in range(m+1)], .014); lathe(mb, [(.035, -.02, .8), (.03, .02, 1), (0, .03, 1)], IRON, n=8)
    for i in range(L3(60, 22, 5)): a = R.uniform(0, 6.28); cane(mb, R, (math.cos(a)*.205, math.sin(a)*.205, R.uniform(.02, .20)), -R.uniform(.12, .5), .030, -.12, a, R.choice(('#46562C', '#3C4A2A', '#5E6A34')))
    blade(mb, R, (.24, .1, -.3), .5, .03, .3, 0, 0, .6); return mb, [((-.21, -.21, -2.), (.21, .21, 2.05), 'rot', 0)]
def marsh_trap_lever(R):
    """Leva della trappola dei tronchi: due montanti a forcella, stanga su un perno, contrappeso di pietra e cima tesa verso la rampa. Alta 1,9 m."""
    mb = MB()
    for sx in (-1, 1):
        limb(mb, R, [(sx*.30, .02, -.4), (sx*.27, 0, .5), (sx*.25, -.01, 1.12)], lambda t: lerp(.095, .075, t), '#7A6048', 10, .16, .12, .3, sx); [limb(mb, R, [(sx*.25, 0, 1.06), (sx*.25, q*.10, 1.20), (sx*.25, q*.13, 1.38)], lambda t: lerp(.055, .038, t), '#7A6048', 7, .12, .1, .3, q) for q in (-1, 1)]
        limb(mb, R, [(sx*.29, .75, -.2), (sx*.27, .30, .55), (sx*.26, .05, .95)], lambda t: .05, '#86694C', 8, .16, .1, .3, sx+4); wrap(mb, sx*.26, 0, 1.0, .10, 3)
    with put(mb, 0, 0, 1.18, 0, 0, 90), tint(mb, '#6E5640'): lathe(mb, [(0, -.42, .7), (.045, -.42, .9), (.045, .42, .9), (0, .42, .7)], W_PAINT[2], n=L3(10, 6, 4))
    a, b = Vector((0, -1.05, 1.92)), Vector((0, .85, .72)); limb(mb, R, [a, a.lerp(b, .35), a.lerp(b, .7), b], lambda t: lerp(.050, .085, t), '#9A7A56', 11, .14, .07, .3, 7)
    if C.lod < 2: P_ = [a.lerp(b, .02+.17*i/22)+Vector((math.cos(i*1.6)*.074, 0, math.sin(i*1.6)*.074)) for i in range(L3(23, 9, 0))]; cord(mb, P_, .013)
    with tint(mb, '#A49C90'): boulder(mb, R, (0, .88, .04), (.44, .40, .46), rough=.10)
    if C.lod < 2:
        for q in range(4): t = q*math.pi/2+.4; u = Vector((math.cos(t), math.sin(t), 0)); cord(mb, [Vector((0, .84, .78)), Vector((0, .87, .50))+u*.15, Vector((0, .88, .26))+u*.25, Vector((0, .88, .06))+u*.12], .013)
    wrap(mb, 0, .80, .76, .10, 3); cord(mb, sag((0, -.98, 1.86), (0, -2.05, .10), .10), .020)
    with put(mb, 0, -2.12, 0, 0, 14): limb(mb, R, [(0, 0, -.4), (0, 0, .32)], lambda t: lerp(.06, .045, t), '#7A6048', 9, .12, .1, .2, 9)
    wrap(mb, 0, -2.08, .12, .075, 3)
    with tint(mb, '#C0553A'): ribbon(mb, R, [(0, -1.0, 1.84), (.03, -1.04, 1.62), (-.01, -1.0, 1.38)], .10, '#B5533A')
    for x, y, s_ in ((-.44, .1, .34), (.47, -.06, .30), (.38, .30, .22), (-.40, -.22, .20), (.12, .16, .18)):
        with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.07), (s_*1.2, s_, s_*.75), rough=.14)
    [moss(mb, R, (x, y, z), .10, R.choice(SMUSCHIO)) for x, y, z in ((-.44, .1, .15), (.47, -.06, .13), (-.31, .0, .02))]
    [blade(mb, R, (R.gauss(0, .42), R.gauss(0, .5), -.03), R.uniform(.12, .40), L3(.025, .05, .1), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .65) for _ in range(L3(70, 22, 5))]
    return mb, [((-.34, -.14, -.3), (.34, .14, 1.4), 'rot', 0), ((-.24, .66, 0), (.24, 1.1, .8), 'rot', 0)]
def marsh_gravel_bar(R):
    """Barra di ghiaia al guado, 6 x 14 m: dosso basso di sabbia e ciottoli, fine a valle e grosso a monte. Piana al centro: qui si lotta. Lunga lungo Y, quota 0 = letto."""
    mb = MB(); X, Y = 3.35, 7.5; q_ = lambda x, y: ((abs(x)/X/(1+.10*math.sin(y*.7+1)))**2.4+(abs(y)/Y)**2.6)**(1/2.5)
    def top(x, y): q = q_(x, y); t = min(1, max(0, (q-.62)/.42)); return .40-.62*t*t*(3-2*t)+.05*n3((x*.8, y*.8, 3), 1.)*(1-t)
    nx, ny = L3(26, 14, 7), L3(52, 26, 12); vs = [(lambda x, y: Vector((x, y, top(x, y))))(X*1.12*(2*i/nx-1), Y*1.08*(2*j/ny-1)) for i in range(nx+1) for j in range(ny+1)]; sa, wt, gr = hx('#A8977A'), hx('#5E564A'), hx('#8C8474'); cs = []
    for v in vs: w = min(1, max(0, (v.z-.02)/.22)); g = min(1, max(0, .5+1.8*n3((v.x*1.3, v.y*1.3, 7), 1.))); k = .92+.9*n3((v.x*4, v.y*4, 1), 1.); cs.append(tuple(lerp(a, lerp(b, c, g), w)*k for a, b, c in zip(wt, sa, gr)))
    mb.t = None; mb.add(vs, [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)], [uv(S_PAINT[4], tri_wave(v.x*.7), tri_wave(v.y*.7)) for v in vs], cs)
    pal = ('#B8AE9C', '#9A9488', '#7E7A74', '#A8927A', '#8C9490', '#C4B8A2', '#6E6A66')
    for i in range(L3(980, 330, 60)):
        a = R.uniform(0, 6.2832); rr = R.random()**.42; x, y = X*1.02*rr*math.cos(a), Y*1.0*rr*math.sin(a); big = .5+.5*(y/Y); s_ = R.uniform(.05, .12)+(R.random()**5)*.24*(.4+big); s_ *= L3(1, 1.5, 3); z = top(x, y); n = 6 if s_ < .13 else 9; rz = R.uniform(0, 3.14); e = R.uniform(.65, 1.); c = hx(R.choice(pal)); k = R.uniform(.8, 1.1)*(1 if z > .08 else .62); ca, sa_ = math.cos(rz), math.sin(rz)
        P_ = lambda r_, h_: [Vector((x+(math.cos(t)*r_*ca-math.sin(t)*r_*e*sa_)*s_, y+(math.cos(t)*r_*sa_+math.sin(t)*r_*e*ca)*s_, z+h_*s_)) for t in (6.2832*q/n+.2*math.sin(q*3+i) for q in range(n))]
        V = P_(1., -.05)+P_(.80, .30)+[Vector((x, y, z+.42*s_))]; mb.add(V, [(q, (q+1) % n, n+(q+1) % n, n+q) for q in range(n)]+[(n+q, n+(q+1) % n, 2*n) for q in range(n)], [uv(S_PAINT[i % 5], .5+.3*math.cos(q), .5+.3*math.sin(q)) for q in range(2*n+1)], [tuple(e_*k*.55 for e_ in c)]*n+[tuple(e_*k for e_ in c)]*(n+1), mat=2)
    for i in range(L3(14, 9, 4)):
        a = R.uniform(.35, 2.8) if i < 9 else R.uniform(3.4, 6.); x, y = X*math.cos(a)*R.uniform(.86, 1.0), Y*math.sin(a)*R.uniform(.86, 1.0); s_ = R.uniform(.30, .75)
        with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, top(x, y)-.3*s_), (s_*1.3, s_, s_*.72), rough=.12)
        if i % 3 == 0: moss(mb, R, (x, y, top(x, y)+.26*s_), s_*.28, R.choice(SMUSCHIO))
    limb(mb, R, [(2.4, -4.6, .30), (2.75, -3.2, .42), (2.6, -1.7, .36), (3.1, -.6, .10)], lambda t: lerp(.13, .05, t), '#B0A48F', 11, .18, .14, .4, 5); limb(mb, R, [(2.72, -3.1, .45), (2.2, -2.7, .85), (2.05, -2.1, 1.0)], lambda t: lerp(.06, .015, t), '#B0A48F', 7, .14, .1, .3, 6)
    for _ in range(L3(24, 10, 2)): a = R.uniform(0, 6.28); x, y = X*math.cos(a)*1.0, Y*math.sin(a)*1.0; clump(mb, R, x, y, top(x, y)-.04, R.uniform(.35, .8), 9, CANNE, .10)
    blade(mb, R, (2.9, 3, 0), .4, .03, .3, 0, 0, .6); nx, ny = 8, 14; V = [(lambda x, y: Vector((x, y, top(x, y)+.02)))(X*1.12*(2*i/nx-1), Y*1.08*(2*j/ny-1)) for i in range(nx+1) for j in range(ny+1)]
    return mb, [('mesh', V, [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)])]
def marsh_ink_rim(R):
    """Orlo di una sorgente d'inchiostro vivo, raggio 3,5 m: fango nero e liscio, radici che bevono, sassi macchiati. Il liquido e' a parte (living_ink.gdshader), a quota 0,05."""
    mb = MB(); r = 3.5; lobe = lambda a: 1+.10*math.sin(3*a+1)+.06*math.sin(5*a+2.4); na, Q = L3(64, 36, 16), ((.90, -.30), (.96, .02), (1.02, .13), (1.12, .16), (1.28, .10), (1.5, .03), (1.75, -.22)); vs, cs, us = [], [], []; ink, mud, ea = hx('#15131A'), hx('#2E2723'), hx('#5A4A36')
    for i, (q, z) in enumerate(Q):
        for j in range(na): a = 6.2832*j/na; g = n3((math.cos(a)*3, math.sin(a)*3, i*.4), 1.); d = q*r*lobe(a)*(1+.06*g*(i > 3)); vs.append(Vector((math.cos(a)*d, math.sin(a)*d, z+.10*g*(1 < i < 6)))); t = min(1, max(0, (i-1.5+1.6*g)/4)); cs.append(tuple(lerp(lerp(p, m, min(1, t*2)), e, max(0, t*2-1)) for p, m, e in zip(ink, mud, ea))); us.append(uv(S_PAINT[2], tri_wave(vs[-1].x*.5), tri_wave(vs[-1].y*.5)))
    mb.t = None; mb.add(vs, [(i*na+j, (i+1)*na+j, (i+1)*na+(j+1) % na, i*na+(j+1) % na) for i in range(len(Q)-1) for j in range(na)], us, cs)
    for k in range(L3(11, 9, 5)):                                                                 # radici nere che scendono nella polla
        a = 6.2832*k/11+R.uniform(-.2, .2); w = R.uniform(-.25, .25); b = R.uniform(1.35, 1.75); P_ = [Vector((math.cos(a+w*t)*r*q, math.sin(a+w*t)*r*q, z)) for q, z, t in ((b, -.12, 1), (b-.22, .22, .7), (1.05, .26, .4), (.90, .02, .1), (.80, -.35, 0))]; limb(mb, R, P_, lambda t: lerp(.13, .045, t)*(1+.2*math.sin(t*9+k)), '#3A2E28', 9, .16, .16, .6, k)
    for i in range(L3(16, 10, 5)):
        a, q = R.uniform(0, 6.2832), R.uniform(1.05, 1.5); s_ = R.uniform(.18, .62); x, y = math.cos(a)*r*q, math.sin(a)*r*q
        with tint(mb, R.choice(('#4A464A', '#5E5A58', '#3A373C'))): boulder(mb, R, (x, y, -.12*s_), (s_*1.3, s_, s_*.7), rough=.13)
    for _ in range(L3(40, 16, 4)): a, q = R.uniform(0, 6.2832), R.uniform(1.28, 1.7); clump(mb, R, math.cos(a)*r*q, math.sin(a)*r*q, .0, R.uniform(.3, .9), 8, ('#2E2A2A', '#4A4630', '#3C3A2C'), .10)
    blade(mb, R, (r*1.6, 0, 0), .2, .02, .3, 0, 0, .6); return mb, []
def marsh_fever_reeds(kind):
    def go(R):
        """Canne gialle della febbre, ciuffo di 3 m: steli malati color zolfo, pennacchi polverosi, foglie marce al piede. Base a -0,8 m, quota 0 = acqua."""
        mb = MB(); n = {'a': 30, 'b': 18}[kind]
        for i in range(n): a = 2.4*i; q = 1.45*math.sqrt((i+.5)/n); clump(mb, R, math.cos(a)*q+R.gauss(0, .1), math.sin(a)*q+R.gauss(0, .1), -.8, R.uniform(2.4, 3.6)*(1-.18*q), 13, FEBBRE, .19, '#D8B94E', .22)
        for _ in range(L3(26, 10, 0)): a, q = R.uniform(0, 6.28), 1.7*math.sqrt(R.random()); lam(mb, Vector((math.cos(a)*q, math.sin(a)*q, .02)), Vector((R.gauss(0, 1), R.gauss(0, 1), .05)), R.uniform(.3, .7), .045, hx('#8A6E2A'), R.uniform(.6, 1.))
        blade(mb, R, (.2, .2, -.7), .5, .03, .3, 0, 0, .6); mb.add([(0, 0, -.9), (.02, 0, -.9), (0, .02, -.88)], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [.5]*3); return mb, []
    return go
def forest_offering_stump(R):
    """Ceppo delle offerte del leshy: cedro vecchio largo 1,6 m e alto 1 m, piano spaccato dal tempo, radici, muschio e felci; sopra ciotola di latte, pane, mele, spighe, candele e nastri."""
    mb = MB(); bark_log(mb, R, (0, 0, -.25), (.01, .01, .97), .86, .74, seg=4)
    for i in range(9): a = 40*i+R.uniform(-11, 11); k = R.uniform(.85, 1.2); root(mb, R, [polar(.50, a, .66*k), polar(.80, a+2, .36*k), polar(1.18, a+R.uniform(-9, 9), .06), polar(1.55*k, a+R.uniform(-15, 15), -.14)], .17*k, .035, BARK)
    for i in range(L3(11, 7, 3)):                                                                 # schegge del vecchio taglio, rimaste in piedi sul bordo
        a = R.uniform(150, 265); p = polar(.70, a, .86); h = R.uniform(.10, .34); limb(mb, R, [p, p+Vector((0, 0, .5*h+.08)), p+Vector((R.gauss(0, .02), R.gauss(0, .02), h+.12))], lambda t: lerp(.055, .008, t), '#6E4F38', 6, .16, .1, .3, i)
    moss_run(mb, R, lambda t: polar(.80, 360*t, .10+.72*((t*5.3) % 1)), 26, (.09, .24)); moss_run(mb, R, lambda t: polar(.60+.12*((t*7) % 1), 130+170*t, .97), 9, (.07, .15))
    for a, q, h in ((20, 1.15, .5), (95, 1.05, .42), (160, 1.2, .55), (215, 1.1, .46), (300, 1.22, .5)): p = polar(q, a); fern(mb, R, p.x, p.y, 0, h)
    for i in range(L3(15, 9, 3)):                                                                 # funghi a mensola su un fianco
        a = 118+R.uniform(-22, 22); z = R.uniform(.22, .74); s_ = R.uniform(.05, .11); p = polar(.84-.09*z, a, z)
        with put(mb, p.x, p.y, p.z), tint(mb, R.choice(('#C98F4E', '#D9A866', '#B87A44'))): lathe(mb, [(0, -.018, .5), (s_, -.004, .8), (s_*.96, .012, 1.05), (0, .03, .9)], PLASTER, n=L3(10, 7, 5))
    T = 1.0
    with put(mb, .06, -.10, T-.015): lathe(mb, [(0, 0, .6), (.09, 0, .7), (.15, .045, .9), (.175, .10, 1.), (.162, .105, 1.1), (.135, .055, .55), (0, .03, .4)], W_NAT[0], n=L3(22, 12, 7))
    with put(mb, .06, -.10, T+.055), tint(mb, '#EFE6D2'): lathe(mb, [(0, .001, 1.), (.148, 0, 1.)], PLASTER, n=L3(22, 12, 7))
    for x, y, r, w, cz in ((-.30, -.24, .135, .62, 25), (-.24, .06, .105, .8, -40)):              # due pani con la croce sulla crosta
        with put(mb, x, y, T-.01, cz):
            with tint(mb, '#C98A48'): lathe(mb, [(0, 0, .6), (r*.9, .0, .7), (r, .035, .95), (r*.82, .085, 1.12), (r*.4, .112, 1.2), (0, .116, 1.2)], PLASTER, n=L3(18, 10, 6))
            if C.lod < 2:
                for q in (0, 1): u = Vector((1-q, q, 0))*r*.62; cord(mb, [-u+Vector((0, 0, .098)), Vector((0, 0, .117)), u+Vector((0, 0, .098))], .008)
    for x, y, r, c in ((.34, .13, .047, '#A83A2C'), (.42, .05, .043, '#C2542F'), (.33, .035, .045, '#B8892E'), (.375, .085, .042, '#A83A2C')):
        with put(mb, x, y, T-.005+(.066 if (x, y) == (.375, .085) else 0)), tint(mb, c): lathe(mb, [(0, .004, .7), (r*.7, .006, .8), (r, r*.9, 1.), (r*.8, r*1.7, 1.1), (r*.25, r*1.86, .9), (0, r*1.7, .6)], PLASTER, n=L3(12, 8, 5))
    for i in range(L3(38, 18, 5)):                                                                # mazzo di spighe legato
        a = Vector((-.06+R.gauss(0, .03), .28+R.gauss(0, .016), T+.006+R.uniform(0, .03))); b = a+Vector((.46+R.gauss(0, .05), .10+R.gauss(0, .05), R.uniform(.005, .05))); lam(mb, a.lerp(b, .5), b-a, .25, .011, hx('#B98C3C'), R.uniform(.8, 1.)); lam(mb, b, (b-a)+Vector((0, 0, R.gauss(0, .1))), .085, .026, hx('#C9963A'), 1.)
    if C.lod < 2: m = 9; cord(mb, [Vector((.20, .335+math.cos(6.2832*i/m)*.034, T+.022+math.sin(6.2832*i/m)*.024)) for i in range(m+1)], .007)
    for x, y, h in ((.30, -.38, .17), (.38, -.29, .10), (-.05, -.46, .13), (-.44, -.02, .08)):     # candele colate, spente
        with put(mb, x, y, T-.01):
            with tint(mb, '#E8D9B0'): lathe(mb, [(.050, 0, .8), (.043, .012, .9), (.027, .022, .95), (.025, h-.01, 1.05), (.020, h, 1.1), (0, h-.008, .8)], PLASTER, n=L3(11, 7, 5))
            if C.lod < 2: cord(mb, [Vector((0, 0, h-.01)), Vector((.004, 0, h+.018))], .003)
    for a, L, c in ((252, .46, '#B5533A'), (276, .36, '#D9B25C'), (296, .52, '#5E7A8C'), (330, .40, '#B5533A'), (20, .34, '#E4D8BE')):    # nastri che scendono dal bordo
        P_ = [polar(.52, a, T+.012), polar(.73, a, T+.018), polar(.80, a+1, T-.06), polar(.835, a+2, T-.06-L*.5), polar(.86, a+R.uniform(-3, 3), T-.06-L)]
        with tint(mb, c): ribbon(mb, R, P_, .055, c)
    cord(mb, [polar(.80-.04*math.sin(12*t), 360*t, .80+.02*math.sin(5*t*6.28)) for t in (i/L3(48, 24, 10) for i in range(L3(48, 24, 10)+1))], .018)    # cima votiva con piccoli dischi incisi
    for i in range(L3(12, 9, 0)):
        a = 195+15*i; p = polar(.835, a, .745); limb(mb, R, [p+Vector((0, 0, -.045)), p+Vector((0, 0, .0)), p+Vector((0, 0, .045))], lambda t: .036*math.sin(.5+2.2*t), '#C9B48C' if i % 2 else '#E0D3B6', 7, .1, .1, .2, i)
    for i in range(L3(24, 10, 2)): a, q = R.uniform(0, 6.28), .68*math.sqrt(R.random()); lam(mb, Vector((math.cos(a)*q, math.sin(a)*q, T+.008)), Vector((R.gauss(0, 1), R.gauss(0, 1), .05)), .06, .022, hx(R.choice(('#8A5A2C', '#6E7A34', '#B07A3A'))), 1.)
    [blade(mb, R, (lambda p: (p.x, p.y, -.03))(polar(R.uniform(.92, 1.5), R.uniform(0, 360))), R.uniform(.10, .30), L3(.022, .045, .1), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7) for _ in range(L3(110, 36, 8))]
    m = 12; V = [polar(.80, 360*i/m, z) for z in (0, 1.) for i in range(m)]+[Vector((0, 0, 1.))]
    return mb, [('mesh', V, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[(m+i, m+(i+1) % m, 2*m) for i in range(m)])]
SINK = {"marsh_islet_a": islet(9., 1.3), "marsh_islet_b": islet(9., 4.1), "marsh_wreck_a": marsh_wreck('a'), "marsh_wreck_b": marsh_wreck('b'), "marsh_mooring_post": marsh_mooring_post, "marsh_trap_lever": marsh_trap_lever, "marsh_gravel_bar": marsh_gravel_bar, "marsh_ink_rim": marsh_ink_rim, "marsh_fever_reeds_a": marsh_fever_reeds('a'), "marsh_fever_reeds_b": marsh_fever_reeds('b'), "forest_offering_stump": forest_offering_stump}
