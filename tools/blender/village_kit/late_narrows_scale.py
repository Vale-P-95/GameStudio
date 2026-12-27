# ---------- scale di pietra dei Narrows (tavola "borgo sulla rupe"): incassate nella roccia, gradoni consumati, spalle di massi e zolle, paletti di legno di mare con la corda.
# Un solo costruttore per coast_stairs (origine al centro) e coast_harbour_climb (origine al piede). Salgono verso +Y. La posa usa un sorteggio proprio, uguale in tutti i LOD.
_NSC_STEP = ('#D3C2A6', '#C6B296', '#DACAAE', '#BCAA92', '#CDB99C'); _NSC_ROCK = ('#BDA88C', '#AD9A82', '#CBB698', '#A39078'); _NSC_WOOD = ('#8E7355', '#7F674E', '#9A8063')
_NSC_SOD, _NSC_SOD2, _NSC_EARTH = '#8E9A4A', '#A9A552', '#5C4836'

def _nsc_mix(a, b, t): t = max(0., min(1., t)); return tuple(p+(q-p)*t for p, q in zip(a, b))

def _nsc_slab(mb, V, x0, x1, y0, y1, z, h, col, e=.035, tilt=.008):
    """Gradone consumato: filo davanti mangiato, spigolo tondo, conca chiara dove si passa, muschio verso le spalle."""
    n = L3(4, 2, 1); w = x1-x0; cx, cy = (x0+x1)/2, (y0+y1)/2; sd = V.uniform(0, 90); r = S_PAINT[V.choice((0, 2, 3, 6))]; u0, v0 = V.uniform(.05, .3), V.uniform(.05, .3); tl, sk = V.gauss(0, tilt), V.uniform(-1, 1)*e; k_ = V.uniform(.88, 1.06)
    J = [V.uniform(-1, 1) for _ in range(12)]; P_ = []
    for i in range(n+1): t = i/n; P_.append((lerp(x0, x1, t), y0+(.045 if i in (0, n) else 0)+e*n3((lerp(x0, x1, t)*2.3, sd, 0), 1.)*1.3+sk*(t-.5)))
    P_ += [(x1+.02*J[0], lerp(y0, y1, .55)), (x1-.05, y1), (x0+.05, y1), (x0+.02*J[1], lerp(y0, y1, .5))] if C.lod < 2 else [(x1, y1), (x0, y1)]
    m = len(P_); vs, us, cs = [], [], []; base = hx(col); moss = hx('#7E8C40'); o = getattr(mb, 't', None); mb.t = None
    def pt(x, y, zz, sh):
        vs.append(Vector((x, y, zz+(x-cx)*tl))); us.append(uv(r, u0+.6*(x-x0)/max(w, .9), v0+.6*(y-y0+z-zz)/.9)); g = max(0, abs(x)-.62)*1.5*(.5+.9*n3((x*2, y*2, sd), 1.4))+(.16 if zz < z-.05 else 0)*max(0, .4+n3((x*3, y, sd), 1.))
        cs.append(tuple(k_*sh*q for q in _nsc_mix(base, moss, min(.75, g))))
    dish = lambda x: -.020*math.exp(-(x/.55)**2)
    ins = lambda x, y, d: (x+(cx-x)*min(.45, d/max(.05, abs(cx-x))) if abs(cx-x) > .02 else x, y+(cy-y)*min(.45, d/max(.05, abs(cy-y))))
    for x, y in P_: pt(x, y, z-h, .42)
    if C.lod == 0:
        for x, y in P_: pt(x, y, z-.050, .84)
        for x, y in P_: pt(*ins(x, y, .022), z-.010+dish(x), 1.10)
        for x, y in P_: pt(*ins(x, y, .075), z+dish(x), 1.03)
    else:
        for x, y in P_: pt(x, y, z+dish(x), .98)
    q = 3 if C.lod == 0 else 1; F = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(q) for i in range(m)]
    if C.lod < 2: pt(cx, cy, z+dish(cx), 1.06); F += [(q*m+i, q*m+(i+1) % m, (q+1)*m) for i in range(m)]
    else: F += [tuple(range(q*m, q*m+m))]
    mb.add(vs, F, us, cs, smooth=False); mb.t = o

def _nsc_boulder(mb, V, c, size, col, moss=.4):
    """Masso di spalla: squadrato e consumato, cappello chiaro, piede scuro, muschio in testa."""
    n, m = L3(8, 6, 4), L3(4, 3, 2); sd = V.uniform(0, 90); a0 = V.uniform(0, 6.28); sq = V.uniform(2.8, 5.5); r = S_PAINT[V.choice((0, 2, 3, 6))]; Q = Matrix.Rotation(V.uniform(-.5, .5), 3, 'Z') @ Matrix.Rotation(V.gauss(0, .16), 3, 'X') @ Matrix.Rotation(V.gauss(0, .16), 3, 'Y'); c = Vector(c); vs, us, cs = [], [], []; b, g_ = hx(col), hx('#87923F'); k_ = V.uniform(.86, 1.08); o = getattr(mb, 't', None); mb.t = None
    def pt(a, ph):
        d = Vector((math.cos(a)*math.cos(ph), math.sin(a)*math.cos(ph), math.sin(ph))); k = sum(abs(q)**sq for q in d)**(-1/sq); p = d*k*(1+.30*n3(d, 1.3, sd)); p = Q @ Vector((p.x*size[0]/2, p.y*size[1]/2, p.z*size[2]/2)); vs.append(c+p); up = max(0, math.sin(ph))
        sh = lerp(.46, 1.10, max(0, min(1, .5+p.z/size[2])))*k_*(1+.10*n3(d, 3.1, sd)); cs.append(tuple(q*sh for q in _nsc_mix(b, g_, moss*(up**2*1.5)*(.55+.9*n3(d, 1.3, sd+3))))); us.append(uv(r, .5+.42*math.cos(a)*(1-.4*up), .5+.45*(d.z*.8+d.y*.3)))
    for j in range(m):
        ph = (-.80, -.05, .48, .86)[j] if m == 4 else (-.75, .25, .80)[j] if m == 3 else (-.7, .62)[j]
        for i in range(n): pt(a0+2*math.pi*i/n+(.25*(j % 2)), ph)
    pt(0, math.pi/2); mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)], us, cs, smooth=False); mb.t = o

def _nsc_rope(mb, P_, r=.026, n=0):
    """Corda a poche facce: due trefoli chiari e scuri che girano."""
    n = n or L3(5, 4, 3); vs, cs = [], []; hi, lo = hx('#CFAE74'), hx('#8E7044')
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d)
        for k in range(n): a = 2*math.pi*k/n+i*.7; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r); cs.append(hi if (k+i) % 3 else lo)
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [(i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n) for i in range(len(P_)-1) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs); mb.t = o

def _nsc_post(mb, V, p, h, r, lean):
    """Paletto di legno di mare: fusto storto a gomito, testa tagliata di sbieco, giro di corda."""
    n = L3(7, 5, 3); K_ = L3(5, 3, 2); a0 = V.uniform(0, 6.28); bx, by = V.uniform(-.055, .055), V.uniform(-.055, .055); w_ = W_PAINT[V.randrange(4)]; b = hx(_NSC_WOOD[V.randrange(3)]); vs, us, cs = [], [], []; p = Vector(p); o = getattr(mb, 't', None); mb.t = None; sec = [V.uniform(.82, 1.12) for _ in range(n)]; sl = V.uniform(-.5, .5)
    ax = lambda t: p+Vector((lean[0]*t+bx*math.sin(t*math.pi*1.3), lean[1]*t+by*math.sin(t*math.pi*1.7), -.45+(h+.45)*t))
    for j in range(K_):
        t = j/(K_-1); q = ax(t); rr = r*lerp(1.18, .84, t)*(1+.08*math.sin(j*2.3+a0))
        for i in range(n): a = a0+2*math.pi*i/n; vs.append(q+Vector((math.cos(a)*rr*sec[i], math.sin(a)*rr*sec[i], (sl*math.cos(a)*r if j == K_-1 else 0)))); us.append(uv(w_, .1+.8*t, tri_wave(2*i/n))); cs.append(tuple(z*lerp(.55, 1.08, t)*(1.06 if i % 2 else .86) for z in b))
    m = (K_-1)*n; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(K_-1) for i in range(n)]; mb.add(vs, F, us, cs)
    mb.add(vs[m:], [tuple(range(n))], us[m:], [tuple(z*1.25 for z in b)]*n, smooth=False); mb.t = o; t = (h-.16+.45)/(h+.45); q = ax(t)
    if C.lod == 0: _nsc_rope(mb, [q+Vector((math.cos(a)*r*1.12, math.sin(a)*r*1.12, .03*math.sin(a)+.006*j)) for j, a in enumerate(2*math.pi*i/6 for i in range(7))], .024, 4)
    return q

def _nsc_stair(flights, sd, void=1, rise=.195, dens=1., side_posts=(), bloom=(), walls=False, wave=.05):
    """flights = [(y0, z0, y1, z1), ...] come la rampa di collisione; void = lato con la corda intera; side_posts = tratti (ya, yb) di corda sull'altro lato."""
    ya, yb = flights[0][0], flights[-1][2]; za, zb = flights[0][1], flights[-1][3]
    def S(y):
        for y0, z0, y1, z1 in flights:
            if y <= y1+1e-6: return lerp(z0, z1, min(1, max(0, (y-y0)/(y1-y0))))
        return zb
    drift = lambda y: .62*n3((y*.38, sd, 0), 1.)+.16*n3((y*1.3, sd+5, 0), 1.)                      # la scala serpeggia
    edge = lambda y, sg: max(.88, 1.02+sg*max(-.25, min(.25, drift(y)))+.09*n3((y*2.1, sd+sg*3, 1), 1.))
    def go(R):
        mb = MB(); V = random.Random(sd); T_ = []; y_ = ya-.50; z = za                             # T_ = pedate: (y0, y1, quota, in piano)
        for y0, z0, y1, z1 in flights:
            if z1-z0 < .05: continue
            k = round((z1-z0)/rise); d = [V.uniform(.94, 1.06) for _ in range(k)]; s_ = sum(d); q = z0
            for i, w in enumerate(d): a = w*(z1-z0)/s_; yy = y0+(q+a/2-z0)*(y1-y0)/(z1-z0); T_.append((y_, yy, q, i == 0)); y_ = yy; q += a
        T_.append((y_, yb+.50, zb, True)); dk = hx(_NSC_EARTH)
        for i, (y0, y1, z, flat) in enumerate(T_):
            zl = T_[i-1][2] if i else za-.15; ym = (y0+y1)/2; big = .16 if V.random() < .22 else 0; e0, e1 = -max(.87, edge(ym, -1)+V.uniform(-.09, .10))-big*V.random()-(.22 if flat else 0), max(.87, edge(ym, 1)+V.uniform(-.09, .10))+big*V.random()+(.22 if flat else 0); rows = max(1, round((y1-y0)/.62)) if flat else 1; h = z-zl+.05
            for q in range(rows):
                a, b = lerp(y0, y1, q/rows), lerp(y0, y1, (q+1)/rows); m = V.choice((1, 2, 2, 3)) if not flat else 2; cut = [e0]+[lerp(e0, e1, (j+1)/m)+V.uniform(-.24, .24) for j in range(m-1)]+[e1]; col = V.choice(_NSC_STEP)
                for p, s_ in zip(cut, cut[1:]): _nsc_slab(mb, V, p+.010, s_-.010, a-V.uniform(0, .035)*(q == 0)+.008*(q > 0), b+(.10 if q == rows-1 and i < len(T_)-1 else -.008), z+(V.uniform(-.010, .012) if not flat else .015), h if q == 0 else .16, col if V.random() < .7 else V.choice(_NSC_STEP), wave)
            o = getattr(mb, 't', None); mb.t = None
            quad(mb, [(e0-.02, y0+.05, z-.045), (e1+.02, y0+.05, z-.045), (e1+.02, y1+.08, z-.045), (e0-.02, y1+.08, z-.045)], PLASTER, dk)   # terra nelle fughe
            for _ in range(L3(round(7*dens), round(4*dens), 1)):                                  # erba in fondo alla pedata, rada dove si cammina
                x = R.uniform(e0, e1)
                if abs(x) < .55 and R.random() < .8: x = R.choice((e0+.08, e1-.08))
                blade(mb, R, (x, min(y1, yb+.3)-R.uniform(-.01, .03), z-.02), R.uniform(.06, .19), L3(.024, .05, .11), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 1)), .72)
            mb.t = o
        run = yb-ya+.8; N = round(run/L3(.40, .54, 1.5)); Y0 = ya-.40; tp = lambda y: min(1., max(0., (y-Y0)/.55), max(0., (Y0+run-y)/.55))**.6
        A_, B_, E_ = hx(_NSC_SOD), hx(_NSC_SOD2), hx('#6A5A34')
        ends_ = []
        for sg in (-1, 1):
            def bank(u, v, sg=sg):                                                               # zolla: dal bordo dei gradini, gobba, ciglio che ricade
                y = Y0+run*u; e = edge(y, sg)+(.12 if tp(y) < .9 else 0); g = tp(y); n_ = n3((y*1.7, v*2, sg*4+sd), 1.); rag = n3((y*3.7, sg*2, sd), 1.)
                lob = max(0, n3((y*1.9, sg*11, sd), 1.)+.12)*g; x = max(.86, e-.10-.42*lob*math.exp(-(v/.45)**2))+v*(.74+.22*n3((y*.9, sg*7, sd), 1.))*(.45+.55*g); zz = S(y)-.10+.62*lob*math.exp(-((v-.22)/.16)**2)+g*(.24*math.sin(math.pi*min(1, v*1.25))*(.75+.8*n_))-.08*v-(.24+.22*rag)*max(0, v-.7)/.3; return Vector((sg*x, y, zz))
            def rock(u, v, sg=sg):                                                               # fianco di roccia a pilastri, scende sotto il terreno
                y = Y0+run*u; g = tp(y); p = bank(u, .93); c = n3((y*1.25, v*.55, sg*9+sd), 1.); c = .5*c+.5*round(c*4)/4; return Vector((p.x+sg*(-.10+.22*v+.34*c*(.35+.65*v))*g, y+.10*n3((y*2, v*3, sd), 1.)*(0 < u < 1), lerp(p.z+.04, S(y)-1.42, v)))
            ends_.append([(rock(u, 0), rock(u, 1)) for u in (0, 1)]); m = L3(5, 3, 2); vs = [bank(i/N, j/m) for i in range(N+1) for j in range(m+1)]; F = [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(N) for j in range(m)]; o = getattr(mb, 't', None); mb.t = None
            cs = []
            for i in range(N+1):
                for j in range(m+1): p = vs[i*(m+1)+j]; k = _nsc_mix(A_, B_, .5+.8*n3((p.x*1.5, p.y*1.1, sd), 1.)); k = _nsc_mix(k, E_, .50 if j == m else .45 if j == 0 else 0); cs.append(tuple(q*(.52 if j in (0, m) else .74+.20*n3((p.x*4, p.y*4, 1), 1.)) for q in k))
            mb.add(vs, [f[::-1] for f in F] if sg > 0 else F, [uv(PLASTER, tri_wave(p.y/2.3), tri_wave((p.x+p.z)/1.4)) for p in vs], cs); m = L3(4, 2, 1)
            vs = [rock(i/N, j/m) for i in range(N+1) for j in range(m+1)]; F = [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(N) for j in range(m)]; rc = [hx(c) for c in _NSC_ROCK]
            mb.add(vs, [f[::-1] for f in F] if sg > 0 else F, [uv(S_PAINT[2], .06+.88*tri_wave(p.y/1.5), .06+.88*tri_wave(p.z/1.3)) for p in vs], [tuple(q*lerp(.62, .95, min(1, j/m*1.6))*(1+.18*n3((vs[i*(m+1)+j].y*2, j, sg), 1.)) for q in _nsc_mix(rc[0], rc[1+(sg > 0)], .5+n3((vs[i*(m+1)+j].y*.8, j*.6, sd), 1.))) for i in range(N+1) for j in range(m+1)], smooth=False); mb.t = o
            y = ya-.15                                                                            # massi di spalla contro i gradini: 0,15-0,5 m sopra la pedata
            while y < yb+.25:
                s_ = V.choice((.24, .32, .40, .50, .62, .80)); w = min(.56, s_*V.uniform(.75, 1.)); up = V.uniform(.10, .22)+min(.6, s_)*.32; H_ = up+.32; x = max(edge(y, sg), .92)+w*.45; skip = V.random() < .12
                if not skip: _nsc_boulder(mb, V, (sg*x, y+s_*.3, S(y+s_*.3)+up-H_/2), (w, s_*1.12, H_), V.choice(_NSC_ROCK), .5)
                y += s_*V.uniform(.95, 1.25)+(.14 if V.random() < .3 else 0)
            y = ya+.3
            while y < yb:                                                                         # sassoni che escono dal fianco, sotto il ciglio
                s_ = V.uniform(.5, .85); u = (y-Y0)/run; p = rock(u, .30); _nsc_boulder(mb, V, (p.x-sg*.10, y, p.z), (s_*.75, s_, s_*.8), V.choice(_NSC_ROCK), .35); y += V.uniform(1.15, 1.9)
            for _ in range(round(run*L3(56, 16, 3))):                                             # tappeto: un filo largo a triangolo, la zolla non resta mai liscia
                v = R.random()**.8; p = bank(R.random(), v)-Vector((0, 0, .02)); an, az, h, wd = R.uniform(0, math.pi), (0 if sg > 0 else math.pi)+R.gauss(0, .8) if v > .6 else R.uniform(0, 6.28), R.uniform(.09, .20)*L3(1, 1.25, 1.8), L3(.05, .10, .24); sx = Vector((math.cos(an), math.sin(an), 0))*wd/2
                mb.add([p-sx, p+sx, p+Vector((math.cos(az), math.sin(az), 0))*h*R.uniform(.4, 1.1)+Vector((0, 0, h*(.45 if v > .7 else .9)))], [(0, 1, 2)], [uv(BLADES[R.choice((0, 0, 1))], *q) for q in ((0, 0), (1, 0), (.5, 1))], [.80, .80, 1.25], mat=1)
            K = round(run*dens*L3(2.9, 1.7, .5)); per = L3(8, 5, 2)                               # erba a cespi, piu' fitta sul ciglio che ricade e contro i massi
            for i in range(K):
                u = (i+V.random())/K; v = V.choice((.12, .3, .55, .8, .92, .96)); c = bank(u, v); hang = v > .75; hh = V.uniform(.16, .34); g = V.choice((0, 0, 1, 3)); az0 = 0 if sg > 0 else math.pi
                for _ in range(per):
                    q = bank(min(1, max(0, u+R.gauss(0, .075)/run)), min(1, max(0, v+R.gauss(0, .07)))); blade(mb, R, q-Vector((0, 0, .03)), hh*R.uniform(.6, 1.15), L3(.044, .075, .16), R.uniform(.9, 1.7) if hang else R.uniform(.2, .8), az0+R.gauss(0, .7) if hang else R.uniform(0, 6.28), g if R.random() < .75 else R.choice((0, 1)), .72)
            for a, b in ([(ya, yb)] if sg == void else side_posts):                               # paletti e corda che fa pancia
                k = max(1, round((b-a)/1.62)); Q = []
                for i in range(k+1):
                    y = min(yb-.05, max(ya+.10, lerp(a, b, i/k)+V.uniform(-.14, .14))); x = max(1.10, edge(y, sg)+.13)+V.uniform(0, .07); Q.append(_nsc_post(mb, V, (sg*x, y, S(y)), V.uniform(.92, 1.12), V.uniform(.052, .068), (sg*V.uniform(-.02, .15), V.uniform(-.10, .10))))
                for p, q in zip(Q, Q[1:]): s_ = V.uniform(.14, .26); m = L3(9, 5, 2); _nsc_rope(mb, [p.lerp(q, t)-Vector((0, 0, s_*4*t*(1-t))) for t in (i/m for i in range(m+1))], L3(.026, .028, .034))
                e = Q[0]; m = L3(4, 2, 1)                                                          # capo libero che pende dal primo paletto
                if C.lod < 2: _nsc_rope(mb, [e+Vector((sg*.07, -.03-.02*i, -.02-.42*i/m)) for i in range(m+1)], .022)
        o = getattr(mb, 't', None); mb.t = None                                                   # testate chiuse, al piede e in cima
        for e in (0, 1): (a, b), (c, d) = ends_[0][e], ends_[1][e]; z = (za, zb)[e]-.03; q = [b, d, c, Vector((1.0, c.y, z)), Vector((-1.0, a.y, z)), a]; q = q if e == 0 else q[::-1]; quad(mb, q, S_PAINT[2], tuple(k*.7 for k in hx(_NSC_ROCK[1])), [(.5+p.x*.22, .9+(p.z-z)*.5) for p in q])
        mb.t = o
        for y, sg, col in bloom:                                                                  # armeria e margherite di scoglio
            for _ in range(L3(13, 6, 2)):                                                         # ogni testa sta in cima al suo stelo
                x, q, h = sg*(edge(y, sg)+.38+R.gauss(0, .11)), y+R.gauss(0, .15), R.uniform(.20, .34); b = Vector((x, q, S(q)-.02)); t = b+Vector((R.gauss(0, .03), R.gauss(0, .03), h)); w = L3(.034, .045, .08); k = Vector((.008, .004, 0)); g = hx('#6F8440')
                mb.add([b-k, b+k, t], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [g]*3, smooth=False); hd = hx(col)
                mb.add([t+Vector((math.cos(a)*w, math.sin(a)*w, .012)) for a in (i*1.257 for i in range(5))]+[t+Vector((0, 0, .035)), t-Vector((0, 0, .02))], [(i, (i+1) % 5, 5) for i in range(5)]+([((i+1) % 5, i, 6) for i in range(5)] if C.lod == 0 else []), [uv(PLASTER, .5, .5)]*7, [hd]*5+[tuple(z*1.2 for z in hd), tuple(z*.6 for z in hd)], smooth=False)
        boxes = []
        for y0, z0, y1, z1 in flights: boxes.append(((-.95, y0, z0-(1.2 if walls else .3)), (.95, y1, z1 if walls else 0), z0, z1) if z1-z0 > .05 else ((-.95, y0, z0-1.2), (.95, y1, z1)))
        if walls: boxes += [((sg*1.08-.13, y0, z0-.5), (sg*1.08+.13, y1, z1+.75), z0+.75, z1+.75) for y0, z0, y1, z1 in flights for sg in (-1, 1)]
        return mb, boxes
    return go

# Scala sul pendio: rampa di sempre, 3,25 m su 7,8. Scala del porto: la rampa di coast_lee_climb per 0,756, costruita a scala 1; il vuoto sul mare e' a sinistra di chi sale.
_NSC_Q = .756
LATE['coast_stairs'] = weathered(_nsc_stair([(-3.9, 0., 3.9, 3.25)], 21, 1, .203, 1., ((-1.2, 2.0),), ((-2.6, -1, '#D77F96'), (.6, 1, '#EFE4C4'), (2.9, -1, '#D77F96'))), 0., 0.)
LATE['coast_harbour_climb'] = weathered(_nsc_stair([tuple(q*_NSC_Q for q in f) for f in ((0, 0, 5.2, 4.0), (5.2, 4.0, 6.4, 4.0), (6.4, 4.0, 12.4, 8.6))], 47, -1, .196, 1., ((.2, 1.9), (3.7, 5.4), (7.6, 9.2)), ((1.6, 1, '#D77F96'), (4.4, 1, '#EFE4C4'), (7.2, -1, '#D77F96')), True, .034), 0., 0.)
BARE.update(('coast_stairs', 'coast_harbour_climb')); SEPOLTI = (*SEPOLTI, 'coast_harbour_climb')
