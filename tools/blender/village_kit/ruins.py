# ---------- Borgo sotto la rovina (concept hollow-plains-insieme-borgo-sotto-rovina): muri a secco, gradoni consumati, mura di cresta, grande arco.
# Gli stessi conci sbozzati del mastio (block, chunk, old_wall), l'erba che copre i cigli e l'edera che cade a tralci.
GOLD_, GOLD2, GOLD3 = '#F0CB8C', '#DDBB84', '#FBDDA0'; GOLDW = '#EAC588'; STEP_ = ('#DCC69C', '#D2BC94', '#E2CEA6', '#CDB48A')
def sod(mb, R, x0, x1, top, y0, y1, lip=.16, hang=.14, dens=26, hgt=(.10, .30), gold=.5):
    """Zolla erbosa che copre un ciglio e ne scavalca il bordo: top(x) = quota, y0 = filo del muro davanti, y1 = dietro."""
    nu, nv = max(2, round((x1-x0)/L3(.085, .30, .9))), L3(9, 5, 2); sd = R.uniform(0, 90)
    clod = lambda x, y: max(0., n3((x*5.2, y*5.2, sd+7), 1.3)+.25)                                  # zolle: gobbe di un palmo, con solchi in ombra tra l'una e l'altra
    def f(u, v):
        x = lerp(x0, x1, u); n = n3((x*1.7, sd, 0), 1.4); m = n3((x*4.1, v*3, sd), 1.4); z = top(x); rag = n3((x*9.5, sd+2, 0), 1.2)   # rag = orlo sfrangiato
        if v < .34: t = v/.34; e = lip*(.55+.9*max(-.4, n))+.05*clod(x, t*.4); return Vector((x, y0-e*(1-.55*(1-t)**2)-.02, z-(hang*(.6+1.2*max(-.35, m)+.75*rag))*(1-t)+.05*t))
        t = (v-.34)/.66; y = lerp(y0-lip*(.55+.9*max(-.4, n)), y1, t); return Vector((x, y, z+.05+.13*math.sin(math.pi*min(1, t*1.5))*(.8+.5*n)+.05*m+.085*clod(x, y)*math.sin(math.pi*min(1, .12+t))))
    vs, us, cs = [], [], []; a, b = hx('#8F9A45'), hx('#6B8038'); c_ = hx('#BFA653'); d_ = hx('#6E5538'); o = getattr(mb, 't', None); mb.t = None
    for i in range(nu+1):
        for j in range(nv+1):
            p = f(i/nu, j/nv); vs.append(p); us.append(uv(PLASTER, tri_wave(p.x/1.3), tri_wave((p.y+p.z)/.9))); q = .5+.5*n3((p.x*2.6, p.y*4, sd+4), 1.2); k = clod(p.x, p.y)
            w = [lerp(lerp(g, h, q), y, gold*max(0, n3((p.x*.6, sd+9, 0), 1.)+.35)) for g, h, y in zip(a, b, c_)]; e = max(0, 1-j/(nv*.22))                      # l'orlo mostra la terra e le radici
            cs.append(tuple(lerp(g, h, .75*e)*(.30+.24*min(1, k*1.5))*(.8 if j == 0 else 1.) for g, h in zip(w, d_)))
    mb.add(vs, [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)], us, cs); mb.t = o
    L = x1-x0; gu, gv, gw = max(2, round(L/L3(.062, .15, .5))), L3(15, 6, 2), L3(.040, .085, .2)      # tappeto: un filo corto a triangolo in ogni casella, cosi' la zolla non resta mai liscia
    for i in range(gu):
        for j in range(gv):
            u, v = (i+R.random())/gu, .10+.90*(j+R.random())/gv; p = f(u, v)-Vector((0, 0, .02)); az = R.gauss(-1.57, .9) if v < .42 else R.uniform(0, 6.28); an = R.uniform(0, math.pi); h = R.uniform(.09, .19)*L3(1, 1.2, 1.5)
            sx = Vector((math.cos(an), math.sin(an), 0))*gw/2; tip = p+Vector((math.cos(az), math.sin(az), 0))*h*R.uniform(.3, 1.1)+Vector((0, 0, h*(.45 if v < .3 else .85))); r = BLADES[R.choice((0, 0, 1, 2)) if R.random() > gold*.5 else 3]
            mb.add([p-sx, p+sx, tip], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [.62, .62, 1.], mat=1)
    per = L3(9, 5, 3)                                                                  # i fili nascono a cespi: un ciuffo ogni palmo, piu' fitti sul bordo che ricade
    N = round(L*dens*L3(3.4, .9, .22)/per)
    for h_ in range(N):
        cu, cv = (h_+R.random())/N, R.random()**1.25; front = cv < .42; g = R.choice((0, 1, 3, 3) if R.random() < gold else (0, 0, 2, 1)); H_ = R.uniform(*hgt)*R.uniform(.7, 1.15)*L3(1, 1.15, 1.5)
        for i in range(per):
            u, v = min(1, max(0, cu+R.gauss(0, .06)/L)), min(1, max(.03, cv+R.gauss(0, .06))); p = f(u, v); az = R.gauss(-1.57, .8) if front else R.uniform(0, 6.28)
            blade(mb, R, p-Vector((0, 0, .025)), H_*R.uniform(.6, 1.1), L3(.027, .055, .12), R.uniform(.8, 1.9) if front else R.uniform(.2, .95), az, g if R.random() < .75 else R.choice((0, 1, 2)), .72)
def falls(mb, R, x, z, w, L, k=6, y=-.17, s=.15, seed=1, dens=1., cols=('#86AC50', '#9DC25E', '#729C44', '#AECB6C', '#C6BC62')):
    """Edera che cade da un ciglio: k tralci di lunghezza diversa con rametti, foglie ai due lati, ciuffo fitto in alto. Gli stessi tralci in tutti i LOD, cosi' la sagoma resta irregolare anche da lontano."""
    V = random.Random(seed*97+int(x*50)); S = []
    for i in range(k):
        t = (i+.5)/k; l = L*(.28+.72*V.random()**1.3)*(1-.55*abs(2*t-1)**2); px, pz, a = x+(t-.5)*w+V.gauss(0, .06), z+.03, V.gauss(0, .22); P_ = [Vector((px, y+.10, pz+.05))]; d = 0
        while d < l: a = a*.72+V.gauss(0, .24); q = .17; px += math.sin(a)*q; pz -= math.cos(a)*q; d += q; P_.append(Vector((px, y-V.uniform(0, .06)+.02*math.sin(d*5), pz)))
        S.append((P_, 1.))
        for _ in range(int(l/.55)):                                                               # rametti laterali
            j = V.randrange(1, len(P_)); b = P_[j]; e = V.choice((-1, 1)); m = V.randrange(2, 5); Q = [b]
            for h in range(m): Q.append(Q[-1]+Vector((e*V.uniform(.05, .13), V.uniform(-.02, .02), -V.uniform(.04, .15))))
            S.append((Q, .75))
    for P_, kk in S:
        if C.lod == 0: [twig(mb, a, b, .010*kk+.004, .009*kk+.003) for a, b in zip(P_, P_[1:])]
        N = len(P_)-1
        for i, (a, b) in enumerate(zip(P_, P_[1:])):
            t = i/max(1, N); m = dens*(3.4 if i < 2 else 2.3)*(1-.35*t)*L3(1, .85, .5)
            for _ in range(int(m)+(R.random() < m-int(m))): c = a.lerp(b, R.random()); ivy_leaf(mb, R, (c.x+R.gauss(0, .055+.03*(i < 2)), c.y-R.uniform(.02, .10), c.z+R.gauss(0, .05)), (R.gauss(0, .35), -1, R.gauss(.25, .22)), s*R.uniform(.62, 1.18)*L3(1, 1.15, 1.45)*(1-.28*t), R.choice(cols))
def crop_foot(mb, R, x0, x1, y, k=10, stones=True):
    """Piede del muro: sassi caduti, muschio e ciuffi d'erba dorata."""
    for _ in range(L3(k, k//2, k//4)):
        x = R.uniform(x0, x1); s_ = R.uniform(.10, .30)
        if stones and R.random() < .45: 
            with tint(mb, GOLD2): chunk(mb, R, (x, y-R.uniform(.05, .45), .02), (s_*1.4, s_*1.1, s_*.8), True, False)
        else:
            for _ in range(L3(16, 6, 2)): blade(mb, R, (x+R.gauss(0, .12), y-R.uniform(.0, .28), -.04), R.uniform(.16, .46), L3(.026, .05, .12), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 3, 3)), .7)
def dry_wall(mb, R, H, x0, x1, crest, bulge=None, th=.5, row=(.21, .47), z0=-.55, seed=0):
    """Paramento a secco inclinato: conci dorati a corsi ondulati di altezza diversa; crest(x) = scarto del ciglio; bulge(x, z) = pancia verso il davanti."""
    f0 = len(mb.v); bat = .055
    with put(mb, 0, 0, 0, 0, -math.degrees(bat)), tint(mb, GOLD_ if H < 2 else GOLDW): old_wall(mb, R, lambda a, b: [(x0, x1)], z0, H-.13, .30, x1, row=row, d=.15, inner=False)
    n = max(2, round((x1-x0)/L3(.46, .62, 1.1))); cut = [lerp(x0, x1, i/n)+(R.uniform(-.09, .09) if 0 < i < n else 0) for i in range(n+1)]
    with tint(mb, GOLD3):                                                                      # corso di ciglio: pietre piatte e sporgenti, a quote diverse
        for a, b in zip(cut, cut[1:]): h = R.uniform(.15, .27); chunk(mb, R, ((a+b)/2, H*bat+.10+R.uniform(-.05, .03), H-.08+crest((a+b)/2)), ((b-a)*1.12, .52, h), False, C.lod == 0)
    if x1 > .5:                                                                                   # pietre a cavallo del giunto: rompono la riga verticale tra un modulo e l'altro
        with tint(mb, GOLD_ if H < 2 else GOLDW):
            for i in range(L3(3, 2, 1) if H > 2 else 1): z = H*(i+.55+R.uniform(-.2, .2))/(3 if H > 2 else 1.3); chunk(mb, R, (x1+R.uniform(-.04, .06), -.03+z*bat, z), (R.uniform(.42, .62), .34, R.uniform(.22, .34)), False, C.lod == 0)
    if bulge:
        for i in range(f0, len(mb.v)): v = mb.v[i]; mb.v[i] = Vector((v.x, v.y-bulge(v.x, v.z), v.z))
def wall_dry(H, kind, seed=0):
    hi = H > 2
    def go(R):
        mb = MB(); x0, x1 = (-.75, .75) if kind == 'half' else (-1.5, 1.5); sd = seed*13+(7 if hi else 0); y_ = H*.055
        fade = lambda x: max(0, min(1, (x-x0)/.35, (x1-x)/.35)); crest = lambda x: .10*n3((x*1.3, sd+3, 0), 1.3)*fade(x)     # agli estremi combacia con il modulo vicino
        bul = None
        if kind == 'bulge': bul = lambda x, z: (.34 if hi else .2)*math.exp(-((x+.35)/.62)**2-((z-H*.42)/(H*.30))**2)
        if kind in ('straight', 'half', 'bulge'):
            if kind != 'bulge': dry_wall(mb, R, H, x0, x1, crest)
            else:                                                                                 # spanciatura e breccia in cima, con le pietre a terra
                f0 = len(mb.v)
                with put(mb, 0, 0, 0, 0, -math.degrees(.055)), tint(mb, GOLD_ if not hi else GOLDW): old_wall(mb, R, lambda a, b: [(x0, x1)] if b < H*.70 else [(x0, .55-.40+.12*n3((b*3, 1, 0), 1.)), (1.02+.1*n3((b*3, 5, 0), 1.), x1)], -.55, H-.13, .30, x1, broken=lambda x, z: .0 < x < 1.3, row=(.21, .47), d=.15, inner=False)
                with tint(mb, GOLD3): [chunk(mb, R, (x, y_+.10, H-.08), (.55, .5, .2), False, C.lod == 0) for x in (-1.22, -.72, -.25, 1.30)]
                for i in range(f0, len(mb.v)): v = mb.v[i]; mb.v[i] = Vector((v.x, v.y-bul(v.x, v.z), v.z))
                with tint(mb, '#7A5C3E'): sheet(mb, lambda u, v: Vector((lerp(.0, 1.2, u), lerp(y_+.12, .55, v)+.06*n3((u*4, v*4, 1), 1.), lerp(H*.62, H-.02, v**.8))), L3(6, 4, 2), L3(4, 3, 1), PLASTER, .8)     # terra che scivola dalla breccia
                with tint(mb, GOLD_):
                    for i in range(L3(20, 12, 6)): s_ = R.uniform(.16, .44)*(1 if hi else .75); a = R.gauss(0, .5); chunk(mb, R, (.6+a, -.25-abs(R.gauss(0, .40)), s_*.22+(.16 if abs(a) < .3 and i % 3 == 0 else 0)), (s_*1.35, s_*1.05, s_*.8), True, C.lod == 0 and s_ > .3)
            top = (lambda x: H+.02+crest(x)) if kind != 'bulge' else (lambda x: H+.02-(H*.30)*math.exp(-((x-.58)/.40)**4))
            sod(mb, R, x0, x1, top, y_-.02, .62, .17, .17, 95); crop_foot(mb, R, x0+.1, x1-.1, -.10, 9 if kind != 'half' else 4)
        elif kind == 'end':
            e = lambda b: 1.45-max(0, b+.05)*(2.0/H)+.26*n3((b*2.6, 7, 0), 1.6)
            with put(mb, 0, 0, 0, 0, -math.degrees(.055)), tint(mb, GOLD_): old_wall(mb, R, lambda a, b: [(-1.5, e((a+b)/2))], -.55, H-.10, .5, 1.5, broken=lambda x, z: x > -1.2, row=(.21, .47), d=.15)
            with tint(mb, GOLD_): [chunk(mb, R, (R.uniform(.1, 1.9), R.uniform(-1.0, .3), .02), (s_*1.35, s_*1.1, s_*.8), True, C.lod == 0 and s_ > .3) for s_ in (R.uniform(.15, .48) for _ in range(L3(20, 11, 6)))]
            sod(mb, R, -1.5, -.62, lambda x: H+.02, y_-.02, .55, .17, .17, 95); crop_foot(mb, R, -1.4, .2, -.1, 6)
        else:                                                                                     # angolo sporgente
            dry_wall(mb, R, H, -1.5, -.10, crest)
            with put(mb, 0, 0, 0, 90): dry_wall(mb, R, H, .10, 1.5, lambda x: 0)
            z, k = -.5, 0
            with tint(mb, GOLD3):
                while z < H-.12: h = min(R.uniform(.26, .42), H-.08-z); a, b = (.66, .40) if k % 2 else (.40, .66); o_ = (z+h/2)*.055; chunk(mb, R, (.10-a/2-o_, -.10+b/2+o_, z+h/2), (a*1.05, b*1.05, h*1.10), False, C.lod == 0); z += h; k += 1
            sod(mb, R, -1.5, .06, lambda x: H+.02, y_-.02, .62, .17, .17, 95)
            with put(mb, 0, 0, 0, 90): sod(mb, R, .0, 1.5, lambda x: H+.02, y_-.02, .55, .17, .17, 95); crop_foot(mb, R, .2, 1.4, -.1, 5)
            crop_foot(mb, R, -1.4, -.1, -.1, 5)
        G = {('straight', 0): ((-.75, .95, .74, 7),), ('straight', 1): (), ('straight', 2): ((.35, 1.5, .55, 9), (-1.15, .4, .9, 3)), ('half', 0): ((.1, .6, .6, 4),), ('bulge', 0): ((-1.05, .6, .6, 5),), ('corner', 0): ((-.85, .8, .7, 6),), ('end', 0): ((-1.1, .5, .55, 4),)}[(kind, seed if kind == 'straight' else 0)]
        for gx, gw, gl, gk in G: falls(mb, R, gx, H-.02, gw, H*gl, gk, y=-.15+H*.02-(.10 if kind == 'bulge' else 0), seed=sd+1)
        B = {'straight': [((x0, -.06, -.55), (x1, .55, H))], 'half': [((x0, -.06, -.55), (x1, .55, H))], 'bulge': [((x0, -.06, -.55), (0, .55, H)), ((0, -.06, -.55), (1.2, .55, H*.70)), ((1.2, -.06, -.55), (x1, .55, H)), ((.1, -.75, -.3), (1.1, -.06, .35))], 'end': [((-1.5, -.06, -.55), (-.5, .55, H)), ((-.5, -.06, -.55), (.6, .55, H*.5))], 'corner': [((-1.5, -.06, -.55), (.06, .55, H)), ((-.55, .55, -.55), (.06, 1.5, H))]}[kind]
        return mb, B
    return go
def worn_slab(mb, R, x0, x1, y0, y1, z, h, wear=.03):
    """Lastra di gradino consumata: bordo irregolare e smussato, conca al centro del passaggio, spigolo davanti arrotondato."""
    n = L3(5, 3, 1); P_ = []; j = lambda q=.025: R.uniform(-q, q); w = x1-x0
    for i in range(n+1): t = i/n; P_.append((lerp(x0, x1, t), y0+j(.035)+(.05 if i in (0, n) else 0)+.03*n3((lerp(x0, x1, t)*1.4, z, 0), 1.)))
    P_ += [(x1+j(.012), (y0+y1)/2), (x1-.03, y1+j()), ((x0+x1)/2, y1+.03), (x0+.03, y1+j()), (x0+j(.012), (y0+y1)/2)]
    m = len(P_); cx, cy = (x0+x1)/2, (y0+y1)/2; r = R.choice(STONES); e = R.uniform(.84, 1.04); wr = R.gauss(0, .04); u0, v0 = R.uniform(.02, .3), R.uniform(.02, .3); tl = R.gauss(0, .010); vs, us, cs = [], [], []
    def pt(x, y, zz, sh): v = Vector((x, y, zz+(x-cx)*tl)); vs.append(v); us.append(uv(r, u0+.6*(x-x0)/max(w, .9), v0+.6*(y-y0+z-zz)/.9)); W_ = weather(mb.M @ Vector((v.x, v.y, v.z+3.2))); cs.append(tuple(e*sh*q*k for q, k in zip((1+wr, 1, 1-wr), W_)))
    dish = lambda x, y: -wear*math.exp(-(x/1.0)**2)*(1.25 if y < cy else .6)
    for x, y in P_: pt(x, y+.02*(y < cy), z-h, .34)
    for x, y in P_: pt(x, y, z-.055, .86)
    for x, y in P_: k = min(.45, .055/max(.05, math.hypot(cx-x, cy-y))); pt(lerp(x, cx, k), lerp(y, cy, k*1.2), z-.006+dish(x, y), 1.12)
    pt(cx, cy, z+dish(cx, cy)*.8, 1.18); F = [(q*m+i, q*m+(i+1) % m, (q+1)*m+(i+1) % m, (q+1)*m+i) for q in range(2) for i in range(m)]+[(2*m+i, 2*m+(i+1) % m, 3*m) for i in range(m)]; mb.add(vs, F, us, cs, smooth=False)
def _stairs_worn(R, W=3.4):
    """Gradoni larghi e consumati: passaggio W, dislivello 3,25 m su 7,8 m, profondita' diverse, erba nelle fughe e sassi ai lati."""
    mb = MB(); H, L, n = 3.25, 7.8, 13; V = random.Random(21); d = [V.uniform(.62, 1.45) for _ in range(n)]; s_ = sum(d); Y = [-L/2]
    for q in d: Y.append(Y[-1]+q*L/s_)
    Z = lambda y: (y+L/2)*H/L
    for i in range(n):
        y0, y1 = Y[i], Y[i+1]; z, zl = Z(y1), Z(y0); m = V.choice((2, 3, 3)) if C.lod < 2 else 2; ov = V.uniform(-.14, .16); cut = [-W/2-ov+V.uniform(-.1, .1)]+[lerp(-W/2, W/2, (k+1)/m)+V.uniform(-.28, .28) for k in range(m-1)]+[W/2+V.uniform(-.12, .2)]
        with tint(mb, V.choice(STEP_)):
            for a, b in zip(cut, cut[1:]): worn_slab(mb, R, a+.015, b-.015, y0-R.uniform(.0, .07), y1+.06, z+R.uniform(-.012, .010), z-zl+.16)
        quad(mb, [(-W/2-.2, y0+.05, z-.05), (W/2+.2, y0+.05, z-.05), (W/2+.2, y1+.05, z-.05), (-W/2-.2, y1+.05, z-.05)], PLASTER, (.40, .32, .22)); quad(mb, [(-W/2-.2, y0+.06, zl-.3), (W/2+.2, y0+.06, zl-.3), (W/2+.2, y0+.06, z-.05), (-W/2-.2, y0+.06, z-.05)], PLASTER, (.34, .27, .19))
        for _ in range(L3(64, 20, 5)):                                                            # erba nella fuga in fondo alla pedata e tra le lastre; rada dove si cammina
            x = R.uniform(-W/2-.1, W/2+.1)
            if abs(x) < .8 and R.random() < .80: continue
            blade(mb, R, (x, y1-R.uniform(-.02, .05), z-.02), R.uniform(.07, .24), L3(.022, .045, .1), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 3)), .75)
        for c in cut[1:-1]: [blade(mb, R, (c+R.gauss(0, .015), R.uniform(y0, y1), z-.03), R.uniform(.05, .15), L3(.02, .04, .08), .8, R.uniform(0, 6.28), R.choice((0, 1)), .75) for _ in range(L3(6, 2, 0))]
    for sg in (-1, 1):                                                                            # terra erbosa e sassi di sponda, senza spalletta
        with put(mb, 0, 0, 0, 90): _bank(mb, R, lambda x, sg=sg: Z(x)+.03+.06*n3((x*.8, sg*4, 0), 1.2), sg, (W-3.4)/2)
        k = L3(19, 13, 7)
        for i in range(k):
            y = lerp(-L/2+.1, L/2-.1, (i+R.random())/k); s_ = R.choice((.16, .20, .26, .34, .52, .66))*R.uniform(.85, 1.15)
            with tint(mb, R.choice((GOLD_, GOLD2, GOLD3))): chunk(mb, R, (sg*(W/2+.10+R.uniform(.0, .30)+s_*.3), y, Z(y)+s_*.10), (s_*1.2, s_*1.35, s_*.95), True, C.lod == 0 and s_ > .3)
    return mb, [((-1.9, -L/2, -.3), (1.9, L/2, 0), 0., H)]
def stairs_worn(R): return _stairs_worn(R)
def stairs_curve(sg):
    """Gli stessi gradoni piegati ad arco di 35 gradi, passaggio 4,5 m: corda 7,8 m lungo Y, origine al centro della corda; sg = 1 l'arco esce verso +X, -1 specchiato."""
    def go(R):
        W, L, H, th = 4.5, 7.8, 3.25, math.radians(35); mb, _ = _stairs_worn(R, W); r = L/(2*math.sin(th/2)); c = r*math.cos(th/2)
        w = lambda x, y: (lambda a, q: (sg*(q*math.cos(a)-c), q*math.sin(a)))(y/L*th, r+sg*x)
        for v in mb.v: v.x, v.y = w(v.x, v.y)
        n = 24; hw = W/2+.2; V_ = []; F = []                                                       # una sola striscia continua: niente spigoli tra una scatola e l'altra
        for i in range(n+1):
            a = i/n*th-th/2; V_ += [(sg*(q*math.cos(a)-c), q*math.sin(a), z) for q in (r-hw, r+hw) for z in (-.3, max(.0, H*i/n))]
        for i in range(n): a, b = 4*i, 4*i+4; F += [(a+1, a+3, b+3, b+1), (a, b, b+2, a+2), (a, a+1, b+1, b), (a+2, b+2, b+3, a+3)]
        F += [(0, 2, 3, 1), (4*n, 4*n+1, 4*n+3, 4*n+2)]; B = [('mesh', V_, F if sg > 0 else [f[::-1] for f in F])]
        return mb, B
    return go
def _bank(mb, R, top, sg, dw=0):
    """Sponda di terra lungo la scala (asse X locale = salita)."""
    L = 7.8; n = L3(26, 14, 7); f = lambda u, v: (lambda x: Vector((x, -sg*(1.62+dw+.95*v+.10*n3((x*1.1, v*2, sg), 1.)), top(x)-.10-.34*v**1.6+.06*n3((x*1.6, v*3, sg*3), 1.))))(lerp(-L/2, L/2, u)); a, b = hx('#9FA44E'), hx('#CDB560'); o = getattr(mb, 't', None); mb.t = None; m = 3; vs = [f(i/n, j/m) for i in range(n+1) for j in range(m+1)]; F = [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)]
    mb.add(vs, F if sg < 0 else [q[::-1] for q in F], [uv(PLASTER, tri_wave(p.x/3.1), tri_wave(p.y/1.7)) for p in vs], [tuple(lerp(p, q, .5+.5*n3((v.x*.7, v.y, 2), 1.)) for p, q in zip(a, b)) for v in vs]); mb.t = o
    for _ in range(L3(1000, 300, 70)): p = f(R.random(), R.random()); blade(mb, R, p-Vector((0, 0, .02)), R.uniform(.12, .42), L3(.026, .055, .13), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 3, 3)), .7)
class Top:
    """Registra i corsi davvero posati da old_wall, per posare erba e pietre esattamente sulla cima rotta."""
    def __init__(s, f): s.f, s.r = f, []
    def __call__(s, a, b): S = s.f(a, b); s.r.append((b, S)); return S
    def z(s, x): return max([b for b, S in s.r for p, q in S if p <= x <= q] or [-9])
def crest_grass(mb, R, T, x0, x1, th, dens=80, zmin=1.):
    """Zolle ed erba su ogni gradone della cima, dal filo davanti a quello dietro."""
    n = round((x1-x0)*8); runs = []
    for i in range(n+1):
        x = lerp(x0, x1, i/n); z = T.z(x)
        if runs and abs(runs[-1][2]-z) < .02: runs[-1][1] = x
        else: runs.append([x, x, z])
    for a, b, z in runs:
        if z < zmin or b-a < .2: continue
        g = R.uniform(-.05, .10); sod(mb, R, a-.06, b+.06, lambda x, z=z, g=g: z+.10+g+.06*n3((x*1.5, z, 0), 1.2), -.10, th+.12, .10, .24, dens, (.14, .44), .6)
def castle_crest(prof, wins, seed, ivy_):
    """Mura di cresta: 6 m di fronte, cima rotta prof = [(x, quota)], finestre a sesto acuto wins = [(centro, mezza luce, soglia, imposta)]."""
    def go(R):
        mb = MB(); th = 1.3; tp = lambda x: next((lerp(a[1], b[1], (x-a[0])/(b[0]-a[0])) for a, b in zip(prof, prof[1:]) if a[0] <= x <= b[0]), 0)+.42*n3((x*2.1, seed, 0), 1.2); H = max(p[1] for p in prof)+.35; HO = [pointed(c, r, z, zs, 1.5) for c, r, z, zs in wins]
        def spans(a, b):
            m = (a+b)/2; X = [-3+6*i/60 for i in range(61)]; S = []; st = None
            for x in X:
                ok = tp(x) > m
                if ok and st is None: st = x
                if (not ok or x == X[-1]) and st is not None: S.append((st, x)) if x-st > .45 else None; st = None
            return carve(S, HO, m)
        T = Top(spans); inwin = lambda x, z: any(abs(x-c) < r+.35 and s0-.2 < z < s1+1.4 for c, r, s0, s1 in wins)
        with put(mb, 0, -th/2, 0):
            with put(mb, -3, 0, 0), tint(mb, '#E2C592'):
                T3 = lambda a, b: [(p+3, q+3) for p, q in T(a, b)]; old_wall(mb, R, T3, -.6, H, th, 6., broken=lambda x, z: 0.1 < x < 5.9 and not inwin(x-3, z) and z > prof[0][1]*.45, row=(.24, .56), d=.14)
            with rough(), tint(mb, '#F4DDAE'):
                for c, r, z, zs in wins:
                    voussoirs(mb, R, r, zs, th, L3(6, 4, 2), 1.5, h=.34, cx=c)
                    for y, rz in ((0, 0), (th, 180)):
                        with put(mb, c, y, 0, rz): stone(mb, R, -r-.38, z-.24, 2*r+.76, .24, .24); [stone(mb, R, sg*(r+.20)-.19, z+(zs-z)*i/3, .38, (zs-z)/3-.02, .19) for sg in (-1, 1) for i in range(3)]
            crest_grass(mb, R, T, -2.95, 2.95, th)
            for x, w, l, k in ivy_: z = T.z(x); falls(mb, R, x, z, w, l, k, y=-.20, s=.21, seed=seed+int(x*10), dens=.8)
            vines(mb, R, [-2.7+.2*seed, -2.2+.1*seed], H*.5, d=.18, lim=(-2.95, 2.95))
        with put(mb, 0, th/2, 0, 180):
            for x, w, l, k in ivy_[:1]: falls(mb, R, x*.6, T.z(-x*.6), w, l*.8, k, y=-.20, s=.21, seed=seed+77, dens=.8)
        with tint(mb, '#E2C592'):
            for i in range(L3(22, 12, 6)): s_ = R.uniform(.22, .72); chunk(mb, R, (R.uniform(-2.9, 2.9), R.choice((-1, 1))*(th/2+.15+abs(R.gauss(0, .5))), s_*.18), (s_*1.3, s_, s_*.8), True, C.lod == 0 and s_ > .4)
        for y in (-th/2-.1, th/2+.4): crop_foot(mb, R, -2.8, 2.8, y, 12, False)
        q = 6; return mb, [((-3+i, -th/2, -.6), (-2+i, th/2, max(1., min(tp(-3+i+.2), tp(-3+i+.8))))) for i in range(q)]
    return go
def castle_arch_great(R):
    """Grande arco a sesto acuto: luce 6 m, 8,5 m al colmo, spalle rotte e erba in cima."""
    mb = MB(); X, H, th, r, zs, k = 5.0, 8.35, 1.5, 3., 3.05, 1.42; base = arch_spans(-X, X, r, zs, k, .42)
    lo = lambda b: -X+max(0, b-5.2)*.62+.42*n3((3, b*1.15, 1), 1.4); hi = lambda b: X-max(0, b-3.6)*.52-max(0, b-7)*.7+.42*n3((8, b*1.15, 2), 1.4)
    def spans(a, b): m = (a+b)/2; g = [(max(p, lo(m)), min(q, hi(m))) for p, q in base(a, b)]; g = [(p, q) for p, q in g if q-p > .3]; return g if m < 7.75 else [(max(p, -2.3+.5*n3((m*2, 4, 0), 1.)), min(q, 1.5)) for p, q in g if min(q, 1.5)-max(p, -2.3) > .5]
    T = Top(spans)
    with put(mb, 0, -th/2, 0):
        with put(mb, -X, 0, 0), tint(mb, '#E2C592'): old_wall(mb, R, lambda a, b: [(p+X, q+X) for p, q in T(a, b)], -.6, H, th, 2*X, broken=lambda x, z: (x < 2. or x > 8.) and z > 3.2 and abs(x-X) > r+.8, row=(.28, .58), d=.14)
        with rough(), tint(mb, '#F6E0B2'):
            voussoirs(mb, R, r, zs, th, L3(14, 9, 5), k, h=.66)
            for sg in (-1, 1):
                for y, rz in ((0, 0), (th, 180)):
                    with put(mb, sg*(r+.36), y, 0, rz): stone(mb, R, -.36 if (sg > 0) == (rz == 0) else -.72, zs-.26, 1.08, .26, .26); z = -.1; i = 0
                    while z < zs-.36:
                        h = min(R.uniform(.42, .62), zs-.26-z); w = (.86, .58)[i % 2]
                        with put(mb, sg*r, y, 0, rz): stone(mb, R, (0 if (sg > 0) == (rz == 0) else -w), z, w, h, .22)
                        z += h; i += 1
        crest_grass(mb, R, T, -X+.05, X-.05, th, 80, 2.)
        for x, w, l, q in ((-3.7, 1.7, 4.2, 9), (-1.3, 1.6, 1.3, 6), (2.0, 1.0, 1.2, 4), (4.2, 1.0, 3.0, 6)): falls(mb, R, x, T.z(x), w, l, q, y=-.22, s=.23, seed=int(x*10)+90, dens=.8)
        vines(mb, R, [-4.7, -4.2, 4.6], 4.2, d=.2, lim=(-4.95, 4.95))
    with put(mb, 0, th/2, 0, 180): [falls(mb, R, x, T.z(-x), w, l, q, y=-.22, s=.23, seed=int(x*10)+190, dens=.8) for x, w, l, q in ((-3.9, 1.2, 3.0, 6), (3.6, 1.6, 3.6, 7), (.6, 1.3, 1.1, 5))]
    with tint(mb, '#E2C592'):
        for i in range(L3(30, 17, 8)): s_ = R.uniform(.25, .9); sg = R.choice((-1, 1)); chunk(mb, R, (sg*(X+R.gauss(-.3, .55)), R.uniform(-1.6, 1.6), s_*.18), (s_*1.3, s_, s_*.8), True, C.lod == 0 and s_ > .4)
    for y in (-th/2-.1, th/2+.4): [crop_foot(mb, R, a, b, y, 7, False) for a, b in ((-X, -r-.1), (r+.1, X))]
    zt = zs+math.sqrt((r*k)**2-(r*(k-1))**2); return mb, [((-X, -th/2, -.6), (-r, th/2, 5.4)), ((r, -th/2, -.6), (X, th/2, 4.4)), ((-r-.6, -th/2, 5.2), (-1.9, th/2, 7.2)), ((1.9, -th/2, 5.2), (r+.4, th/2, 6.6)), ((-1.9, -th/2, zt-.65), (1.9, th/2, 7.9))]
for n_, h_ in (('120', 1.2), ('250', 2.5)): LINKS.update({f"wall_retain_{n_}_{k_}": wall_dry(h_, k_) for k_ in ('straight', 'corner', 'end')})
RUINS = {**{f"wall_retain_{n_}_{s_}": wall_dry(h_, k_, q_) for n_, h_ in (('250', 2.5), ('120', 1.2)) for s_, k_, q_ in (('b', 'straight', 1), ('c', 'straight', 2), ('bulge', 'bulge', 0), ('half', 'half', 0))}, "stairs_worn": stairs_worn,
         "castle_crest_a": castle_crest([(-3, 3.0), (-2.3, 3.6), (-1.1, 3.7), (-.6, 3.0), (.3, 2.8), (.9, 3.8), (2.2, 4.0), (3, 3.6)], ((-1.7, .46, 1.2, 2.0),), 1, ((-2.4, .9, 2.2, 5), (1.6, 1.2, 2.6, 6))),
         "castle_crest_b": castle_crest([(-3, 3.8), (-2.2, 4.3), (-1.3, 4.1), (-.9, 5.0), (.2, 5.3), (.8, 6.0), (2.1, 5.9), (3, 5.2)], ((.1, .62, 1.9, 3.1),), 2, ((-2.3, 1.1, 3.0, 6), (1.9, 1.2, 3.6, 7))),
         "castle_crest_c": castle_crest([(-3, 5.6), (-2.1, 6.0), (-1.5, 5.2), (-.6, 5.6), (0., 7.4), (1.2, 8.0), (2.2, 7.6), (3, 7.0)], ((-1.6, .52, 2.0, 3.1), (1.2, .62, 3.9, 5.1)), 3, ((-2.4, 1.0, 3.6, 6), (.3, 1.0, 2.6, 5), (2.4, 1.0, 4.6, 7))), "castle_arch_great": castle_arch_great}
