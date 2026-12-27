# ---------- Scrivenhold, viale della Cancelleria (concept 07-scrivenhold-viale): palazzi a schiera, gallerie sospese, canale, scalea, lampioni, palazzo con la torretta
# Pietra grigia, ardesia blu inchiostro, imposte blu, stendardi color ceralacca. I palazzi si accostano a passo di 8 m, fronte a y = -2,6.
AST = ('#A9A49A', '#9A958D', '#BDB7AB'); AROOF, ABLUE, AWAX, AFL = '#2C4684', '#35548E', '#A02E2C', (3.7, 6.9, 10.0, 13.0); ACUT = ('#A7A29C', '#9D9995', '#B9B3AA', '#A29FA2')
def cut_box(mb, x0, x1, y0, y1, z, h, k=1., c=.022):
    """Lastra squadrata con spigolo smussato e consumato: pedata, naso chiaro, alzata, fianchi."""
    P_ = [(x0, y0, z-h), (x1, y0, z-h), (x0, y0, z-c), (x1, y0, z-c), (x0+c*.4, y0+c, z), (x1-c*.4, y0+c, z), (x0, y1, z), (x1, y1, z), (x0, y1, z-h), (x1, y1, z-h)]
    vs, us, cs, F = [], [], [], []
    for f, ks in (((0, 1, 3, 2), (.55, .55, .86, .86)), ((2, 3, 5, 4), (1.22,)*4), ((4, 5, 7, 6), (1.06, 1.06, .82, .82)), ((0, 2, 4, 6, 8), (.7,)*5), ((1, 9, 7, 5, 3), (.7,)*5), ((0, 8, 9, 1), (.5,)*4)):
        n = len(vs); F.append(tuple(range(n, n+len(f)))); vs += [P_[i] for i in f]; us += [uv(PLASTER, tri_wave((P_[i][0]*.6+P_[i][1]*.3+z*.37)), tri_wave(P_[i][1]*.7+P_[i][2]*.9+x0*.31)) for i in f]; cs += [k*q for q in ks]
    mb.add(vs, F, us, cs, smooth=False)
def cut_wall(mb, R, spans, z0, z1, d=.05, row=.40, wd=(.7, 1.2), c=.020, col=None):
    """Muro di conci squadrati a corsi regolari e giunti sfalsati, smusso in luce sopra e in ombra sotto. Dietro resta il piano scuro delle fughe."""
    n = max(1, round((z1-z0)/row)); g = .006; tones = col or ACUT
    for r_ in range(n):
        a, b = lerp(z0, z1, r_/n), lerp(z0, z1, (r_+1)/n)
        for s0, s1 in spans(a, b):
            if s1-s0 < .05: continue
            with tint(mb, tones[1]): quad(mb, [(s0, 0, a), (s1, 0, a), (s1, 0, b), (s0, 0, b)], PLASTER, .42 if C.lod < 2 else .82)
            if C.lod == 2: continue
            X_ = [s0]; x = s0+R.uniform(*wd)*(1 if r_ % 2 else .55)
            while x < s1-.32: X_.append(x); x += R.uniform(*wd)
            X_.append(s1)
            for p, q in zip(X_, X_[1:]):
                e = R.choice((.84, .92, .97, 1., 1.05)); u0, v0 = R.uniform(0, .4), R.uniform(0, .6); O = [(p+g, a+g), (q-g, a+g), (q-g, b-g), (p+g, b-g)]; w_, h_ = q-p-2*g, b-a-2*g; I = [(p+g+c, a+g+c), (q-g-c, a+g+c), (q-g-c, b-g-c), (p+g+c, b-g-c)]; dd = d+R.uniform(-.006, .008)
                chip = R.randrange(4) if C.lod == 0 and R.random() < .16 else -1
                if chip >= 0: sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[chip]; I[chip] = (I[chip][0]+sx*R.uniform(.03, .08), I[chip][1]+sz*R.uniform(.02, .06))
                uvp = lambda P: uv(PLASTER, u0+.5*(P[0]-p)/1.2, v0+.4*(P[1]-a)/max(.4, b-a)); vs, us, cs, F = [], [], [], []
                def f_(ps, ks): m = len(vs); F.append(tuple(range(m, m+len(ps)))); vs.extend((P[0], -y_, P[1]) for P, y_ in ps); us.extend(uvp(P) for P, _ in ps); cs.extend(e*k for k in ks)
                f_([(P, dd) for P in I], (.90, .90, 1.02, 1.02))
                if C.lod == 0:
                    for i, ks in enumerate(((.52, .52, .66, .66), (.74, .74, .86, .86), (1.25, 1.25, 1.18, 1.18), (.80, .80, .92, .92))): f_([(O[i], .002), (O[(i+1) % 4], .002), (I[(i+1) % 4], dd), (I[i], dd)], ks)
                with tint(mb, R.choice(tones)): mb.add(vs, F, us, cs, smooth=False)
def cut_arch(mb, cx, r, zs, n, h=.30, d=.16, y=0):
    """Ghiera di conci squadrati con chiave di volta sporgente."""
    for i in range(n):
        a = math.pi*(i+.5)/n; w = 2*(r+h*.5)*math.tan(math.pi/2/n); key = i == n//2
        with put(mb, cx-(r)*math.cos(a), y, zs+r*math.sin(a), 0, 0, math.degrees(a)-90): cut_box(mb, -w/2+.004, w/2-.004, -d-(.07 if key else 0), .02, h+(.10 if key else 0), h+(.10 if key else 0), .94+.10*(i % 2), .028)
def cut_win(mb, R, x, z, w=.78, h=1.35, lit=True, shut=None, hood=True):
    """Finestra con cornice di pietra squadrata, davanzale su mensole e cappello sporgente."""
    with put(mb, x, -.03, z): win(mb, R, w, h, frame=HWD, lit=lit, box=False, shutters=shut)
    with tint(mb, ACUT[2]):
        for x0, x1, z_, h_, d in ((x-w/2-.20, x+w/2+.20, z+h+.17, .15, .15),)+(((x-w/2-.30, x+w/2+.30, z+h+.26, .09, .25),) if hood else ())+((x-w/2-.24, x+w/2+.24, z-.02, .12, .21),)+(() if shut else ((x-w/2-.18, x-w/2-.04, z+h+.03, h+.04, .12), (x+w/2+.04, x+w/2+.18, z+h+.03, h+.04, .12))): cut_box(mb, x0, x1, -d, 0, z_, h_)
        if C.lod == 0: [cut_box(mb, x+sg*(w/2+.06)-.06, x+sg*(w/2+.06)+.06, -.13, 0, z-.13, .15, .85) for sg in (-1, 1)]
def cornice(mb, x0, x1, z, prof=((.20, .24),), m=2.2):
    """Marcapiano liscio: strisce (altezza, sporgenza) impilate dal basso."""
    n = max(1, round((x1-x0)/m))
    for h, d in prof:
        z += h
        with tint(mb, ACUT[2]): [cut_box(mb, lerp(x0, x1, i/n)+.003, lerp(x0, x1, (i+1)/n)-.003, -d, .02, z, h, .96+.06*(i % 2)) for i in range(n)]
def grey(fn):
    """Lo stesso repertorio di hold.py con la pietra grigia del viale."""
    def go(R):
        global HS, HS2, HS3, HPL, HROOF, HROOF2
        old = HS, HS2, HS3, HPL, HROOF, HROOF2; HS, HS2, HS3 = AST; HPL = '#B7B1A6'; HROOF = HROOF2 = AROOF
        try: return fn(R)
        finally: HS, HS2, HS3, HPL, HROOF, HROOF2 = old
    return go
def iron_rail(mb, R, a, b, h=.95, step=.16, posts=False):
    """Ringhiera di ferro tra due punti: corrente, traversa bassa, bacchette, riccioli ogni quattro."""
    a, b = Vector(a), Vector(b); L = (b-a).length; up = Vector((0, 0, h)); rod(mb, R, a+up, b+up, .026); rod(mb, R, a+Vector((0, 0, .10)), b+Vector((0, 0, .10)), .016); n = max(2, round(L/(step*L3(1, 1.7, 4))))
    for i in range(n+1): p = a.lerp(b, i/n); rod(mb, R, p+Vector((0, 0, .0 if i in (0, n) else .10)), p+up, .024 if i in (0, n) else .012)
    if C.lod == 0:
        d = (b-a)/n; q_ = d.length/2; r_ = .055 if q_ < .10 else q_-.014                         # dove le bacchette sono rade l'anello cresce fino a toccarle
        for i in range(0, n, 4): c = a+d*(i+.5)+Vector((0, 0, h*.72)); cord(mb, [c+d.normalized()*(r_*math.cos(t))+Vector((0, 0, r_*math.sin(t))) for t in (math.pi*q/4 for q in range(9))], .009, '#3A3A40')
def balcony(mb, R, x, z, w=1.7, d=.75):
    """Balconcino: mensole, lastra e ringhiera di ferro. Muro a y = 0."""
    with tint(mb, HS3):
        m = max(1, round(w/1.8)); [cut_box(mb, lerp(x-w/2, x+w/2, i/m)+.002, lerp(x-w/2, x+w/2, (i+1)/m)-.002, -d, .05, z, .10) for i in range(m)]; cut_box(mb, x-w/2+.06, x+w/2-.06, -d+.07, .05, z-.10, .08, .9)
        for i in range(m+1): c = lerp(x-w/2+.22, x+w/2-.22, i/m); [cut_box(mb, c-.09, c+.09, -q, .05, z_, h_, .95) for q, z_, h_ in ((.56, z-.18, .16), (.40, z-.34, .16), (.22, z-.50, .18))]
    y = -d+.06; iron_rail(mb, R, (x-w/2+.05, y, z), (x+w/2-.05, y, z)); [iron_rail(mb, R, (x+sg*(w/2-.05), y, z), (x+sg*(w/2-.05), -.08, z)) for sg in (-1, 1)]
def wall_banner(mb, R, x, z, h=2.6, w=.85, y=-.42):
    """Stendardo color ceralacca a coda, con un sigillo tondo in rilievo senza lettere, su un braccio di ferro."""
    rod(mb, R, (x, .02, z+.06), (x, y-w/2-.12, z+.06), .024); n, m = L3(12, 6, 3), L3(4, 2, 1); f = lambda u, v: Vector((x+.05*math.sin(v*5+x)*v, y-w/2+w*u, z-h*v-(.24*(1-abs(2*u-1)) if v > .999 else 0)))
    for s_ in (1, -1):
        with tint(mb, AWAX): sheet(mb, lambda u, v: f(u, v)+Vector((.008*s_, 0, 0)), m*2, n, PLASTER, lambda u, v: .78+.26*math.sin(u*9+v*4), flip=s_ > 0)
        if C.lod < 2:
            with put(mb, x+.05*math.sin(.42*5+x)*.42+.010*s_, y, z-h*.42, 90*s_, 90), tint(mb, '#B5483E'): lathe(mb, [(w*.27, 0, .7), (w*.27, .025, 1.1), (w*.20, .03, .8), (w*.17, .035, 1.1), (0, .035, 1)], PLASTER, n=L3(16, 10, 6))
            with tint(mb, '#C9A050'): [plank(mb, R, (x+.012*s_, y+q*(w/2-.04), z-h*.5), (.012, .035, h*.96), long=2, bev=.002) for q in (-1, 1)]
def wall_lamp(mb, R, x, z, y=0):
    rod(mb, R, (x, y-.05, z+.30), (x, y-.50, z+.34), .02); rod(mb, R, (x, y-.05, z), (x, y-.42, z+.32), .014); lantern(mb, R, x, y-.50, z+.28)
def mansard(mb, R, x0, x1, yh, z, h1=2.5, h2=.95, inset=1.15, dorm=()):
    """Tetto a due pendenze per falda; dorm = posizioni x degli abbaini sul fronte."""
    for sg in (-1, 1):
        lo = lambda u, v, sg=sg: Vector((lerp(x0, x1, u), sg*(yh-inset*v**.85), z+h1*v)); hi = lambda u, v, sg=sg: Vector((lerp(x0, x1, u), sg*(yh-inset+.10)*(1-v), z+h1-.02+h2*v))
        roof_face(mb, R, lo, 'slate', HROOF, su=.44, sv=.36, T=.12); roof_face(mb, R, hi, 'slate', HROOF, su=.48, sv=.42, T=.10)
        with put(mb, 0, sg*(yh-inset+.06), z+h1, 0 if sg < 0 else 180), tint(mb, '#7C8794'): string_course(mb, R, x0 if sg < 0 else -x1, x1 if sg < 0 else -x0, -.07, .13, .10, '#7C8794')
    for x in dorm: hold_dormer(mb, R, x, -yh+.18, z+.45, 0, 1.05, 1.5)
def passage_back(mb, R, w, top, r, zs, Y):
    """Retro del palazzo con l'androne: arco anche qui, volta e pareti di conci, lanterna al centro. In coordinate del muro sul retro."""
    c = w/2; cut_wall(mb, R, arch_gap(0, w, c, r+.03, zs), -.3, 3.5, .08, .50, (.9, 1.5), .040); arch_plate(mb, 0, w, 3.5, c, r+.02, zs, .02, HS2)
    with put(mb, c, 0, 0), tint(mb, HS3): cut_arch(mb, 0, r, zs, L3(11, 9, 7))
    with put(mb, 0, 0, 3.5), tint(mb, HPL): plaster_wall(mb, R, w, top-3.5, 0)
    arch_soffit(mb, c, r, zs, 0, 2*Y, '#B7B1A6', .86, .74)
    for sg in (-1, 1):
        with put(mb, c+sg*r, 2*Y if sg > 0 else 0, 0, -90*sg): cut_wall(mb, R, lambda p, q: [(0, 2*Y)], -.3, zs, .035, .45, (.8, 1.3))
    for y in (.9, 2*Y-.9):
        with put(mb, c, y, 0), tint(mb, HS3): cut_arch(mb, 0, r-.12, zs, L3(11, 9, 7), .14, .22)
    log_iron(mb, R, (c, Y, zs+r), (c, Y, zs+r-.34)); lantern(mb, R, c, Y, zs+r-.36)
def bay(mb, R, F, top, stone):
    """Bovindo di pietra sopra la bottega: tre piani di finestre a coppie, mensole a gradoni e timpano d'ardesia che buca la gronda. Muro a y = 0, asse x = 4."""
    x0, x1, d = 2.65, 5.35, .90; z0, z1 = F[0]-.10, top+.35
    with put(mb, x0, -d, 0):
        cut_wall(mb, R, lambda p, q: [(0, x1-x0)], z0, z1, .05, .40, (.6, 1.0), col=stone)
        for fl in range(3): [town_win(mb, R, x, F[fl]+.60, .80, 1.66-.14*fl, True, None, 'key', box=fl == 0) for x in (.72, 1.98)]; cornice(mb, -.06, x1-x0+.06, F[fl]-.02 if fl else z0-.02, ((.10, .10), (.08, .18)))
    for x, y, rz in ((x0, 0, -90), (x1, -d, 90)):
        with put(mb, x, y, 0, rz): cut_wall(mb, R, lambda p, q: [(0, d)], z0, z1, .05, .40, (.5, .8), col=stone); [town_win(mb, R, d/2, F[fl]+.66, .42, 1.5-.12*fl, True, None, 'flat', plain=True, box=False) for fl in range(3)]
    with tint(mb, HS3):
        for k in range(4): cut_box(mb, x0+.10+.16*k, x1-.10-.16*k, -d*(1-.24*k), .02, z0-.02-.17*k, .17, .96-.05*k)
    with put(mb, 4, -d-.02, z1), tint(mb, HPL): gable_tri(mb, 1.42, 1.62, HPL)
    with put(mb, 4, -d-.05, z1+.62, 0, 90), tint(mb, AWAX): lathe(mb, [(.30, 0, .7), (.30, .04, 1.1), (.21, .05, .8), (.19, .08, 1.1), (0, .08, 1)], PLASTER, n=L3(18, 10, 6))
    with put(mb, 4, 0, 0, 90): slate_gable(mb, R, -d-.32, 2.1, 1.62, z1-.05, z1+1.75, HROOF, board=(1, 0))
def palazzo(kind, salt=0):
    def go(R):
        """Palazzo a schiera, passo 8 m, profondo 5,2 m, quattro piani, gronda a 13 m e colmo a 16,5. a = imposte blu e balconi al terzo piano, b = balcone continuo al secondo e stendardo, c = bottega ad arco e finestre a coppie, d = androne passante al piano terra (luce 3 m), che porta al quartiere dietro la fila."""
        TOWN_SALT[0] = salt; TOWN_WOOD[0] = {'e': '#8C7A5E', 'f': '#4E4038', 'b': '#75563C'}.get(kind, '#6B4E38'); mb = MB(); X, Y = 4., 2.6; w = 8.; F = {'e': (3.5, 6.4, 9.2, 11.8), 'f': (4.4, 8.0, 11.5, 14.9)}.get(kind, AFL); top = F[-1]; dx = {'a': 5.9, 'b': 2.1, 'f': 4.0}.get(kind, 4.0); dx = w-dx if salt else dx; r, zs = (.85, 1.95) if kind in 'ab' else (1.45, 1.55) if kind in 'ce' else (1.15, 2.2) if kind == 'f' else (1.5, 1.78); stone = {'e': ('#B5A48C', '#A8977F', '#C4B49B', '#AFA089'), 'f': ('#8F939E', '#848995', '#A0A3AB', '#8B8E97')}.get(kind); shut = {'e': '#7C3F38', 'f': '#3C5A5E', 'c': None}.get(kind, ('#46659C' if kind == 'a' else '#2D4A7C') if salt else ABLUE)
        with put(mb, -X, -Y, 0):
            cut_wall(mb, R, arch_gap(0, w, dx, r+.03, zs), -.3, F[0]-.2, .10, .50, (.9, 1.5), .040, stone); arch_plate(mb, 0, w, F[0]-.2, dx, r+.02, zs, .02, HS2); arch_soffit(mb, dx, r, zs, -.01, .32); (hold_gate(mb, R, dx, r, zs, .24, '#5E4030') if kind != 'd' else None)
            with put(mb, dx, 0, 0), tint(mb, HS3): cut_arch(mb, 0, r, zs, L3(11, 9, 7))
            cut_wall(mb, R, lambda p, q: [(0, w)], F[0], top-.1, col=stone)
            for i, z in enumerate(F[:-1]): cornice(mb, 0, w, z-.24, ((.10, .13), (.07, .20), (.09, .30)) if i == 0 else ((.08, .12), (.09, .20)))
            cornice(mb, 0, w, top-.36, ((.12, .14), (.10, .24), (.14, .42)))
            with tint(mb, HS3): [cut_box(mb, i*.5+.17, i*.5+.33, -.30, 0, top-.35, .20) for i in range(L3(16, 16, 0))]
            gx = [x for x in ((1.25, 3.55) if kind == 'a' else (4.6, 6.7) if kind == 'b' else (1.2, 6.8))]; [town_win(mb, R, w-x if salt else x, 1.12, .92, 1.50, True, None, {'a': 'key', 'c': 'arch', 'f': 'tri'}.get(kind, 'hood'), arch=kind == 'c', wall=.10, grate=kind in 'bd', mood='bright' if i else None) for i, x in enumerate(gx)]
            xs = {'a': (1.0, 3.0, 5.0, 7.0), 'b': (1.0, 3.0, 5.0, 7.0), 'c': (1.05, 2.35, 5.65, 6.95), 'd': (1.0, 3.0, 5.0, 7.0), 'e': (1.2, 6.8), 'f': (1.2, 4.0, 6.8)}[kind]
            for fl in range(3):
                for i, x in enumerate(xs):
                    bal = (kind == 'a' and fl == 1 and i in (1, 2)) or (kind == 'b' and fl == 0) or (kind == 'c' and fl == 1 and i in (0, 3)) or (kind == 'f' and fl == 0)
                    h_, hat = town_front(kind, fl); town_win(mb, R, x, F[fl]+(.12 if bal else .80), .78 if kind == 'c' else .84, 2.15 if bal else h_, R.random() < .72, shut, 'tri' if hat == 'seg' and i % 2 else 'hood' if bal and hat == 'arch' else hat, sill=not bal, arch=hat == 'arch' and not bal)
            if kind == 'a': balcony(mb, R, 3.0, F[1]+.08); balcony(mb, R, 5.0, F[1]+.08); wall_lamp(mb, R, dx-1.35, 2.4); wall_banner(mb, R, 7.85, F[1]+.9)
            elif kind == 'b': balcony(mb, R, 4.0, F[0]+.08, 7.4, .85); wall_banner(mb, R, 4.0, F[2]+.2, 2.9); wall_lamp(mb, R, dx+1.3, 2.4)
            elif kind == 'd': balcony(mb, R, 4.0, F[1]+.08, 3.6); wall_lamp(mb, R, 1.95, 2.4); wall_lamp(mb, R, 6.05, 2.4); wall_banner(mb, R, .15, F[1]+.9); wall_banner(mb, R, 7.85, F[1]+.9)
            elif kind == 'e': bay(mb, R, F, top, stone); wall_lamp(mb, R, 2.2, 2.4); wall_lamp(mb, R, 5.8, 2.4); wall_banner(mb, R, .15, F[1]+.6)
            elif kind == 'f':
                balcony(mb, R, 4.0, F[0]+.08, 7.2, .95); wall_banner(mb, R, 2.6, F[2]+.3, 3.2, .95); wall_banner(mb, R, 5.4, F[2]+.3, 3.2, .95); wall_lamp(mb, R, 2.4, 2.6); wall_lamp(mb, R, 5.6, 2.6)
                with put(mb, 0, -.22, 0): balustrade(mb, R, .1, w-.1, top+.06)
            else: balcony(mb, R, 1.05, F[1]+.08); balcony(mb, R, 6.95, F[1]+.08); wall_lamp(mb, R, 2.2, 2.4); wall_lamp(mb, R, 5.8, 2.4); wall_banner(mb, R, 4.0, F[1]+1.5, 3.0, .95)
            with tint(mb, HS3): [cut_box(mb, q*(w-.44), q*(w-.44)+.44, -.17, 0, i*.5+.27, .47) for q in (0, 1) for i in range(-1, 7)]
        with put(mb, X, Y, 0, 180):
            if kind == 'd':
                passage_back(mb, R, w, top, r, zs, Y)
                with put(mb, 0, -.001, 0): town_rear(mb, R, 'd', w, F, top, False)
            else: town_rear(mb, R, kind, w, F, top)
        for sg in (-1, 1):
            P_ = [(sg*X, -Y, -.3), (sg*X, Y, -.3), (sg*X, Y, top), (sg*X, Y-1.0, top+2.4), (sg*X, 0, top+3.3), (sg*X, -Y+1.0, top+2.4), (sg*X, -Y, top)]
            with tint(mb, HPL): mb.add(P_, [tuple(range(7)) if sg > 0 else tuple(range(7))[::-1]], [uv(PLASTER, .5+p[1]/8, tri_wave(p[2]/9)) for p in P_], [.8]*7, smooth=False)
            with put(mb, sg*X, -Y*sg, 0, 90*sg): town_side(mb, 2*Y, top)
        mansard(mb, R, -X, X, Y+.34, top+.05, dorm=(-2.6, 0, 2.6) if kind in 'bf' else (-2.75, 2.75) if kind == 'e' else (-2., 2.)); [stack(mb, R, x, .5, top+2.5, top+4.4, .36, 3) for x in {'a': (-3.2,), 'b': (.35 if salt else -.35,), 'c': (3.1,), 'd': (-1.2,), 'e': (.35,), 'f': (-1.45, 1.45)}[kind]]   # i comignoli stanno sopra le canne del retro (town_rear)
        goods(mb, R, 0, (('barrel', -3.5, -Y-.5), ('crate', 3.4, -Y-.5)) if kind not in 'bd' else (('crate', 3.5, -Y-.5),)); tufts_at(mb, R, -X, X, -Y-.35, -Y-.18, 0, L3(16, 7, 2))
        TOWN_SALT[0] = 0; return mb, ([((-X, -Y, -.3), (-r, Y, 3.5)), ((r, -Y, -.3), (X, Y, 3.5)), ((-X, -Y, 3.3), (X, Y, top+1.5))] if kind == 'd' else [((-X, -Y, -.3), (X, Y, top+1.5))])+([((-3.7, -Y-.85, F[0]-.1), (3.7, -Y, F[0]+1.0))] if kind in 'bf' else [((-1.35, -Y-.9, F[0]-.1), (1.35, -Y, top+.4))] if kind == 'e' else [])
    return go
def sky_gallery(R):
    """Galleria sospesa: mezzo arco di conci che esce dal muro verso -Y per 8,6 m, corridoio illuminato e loggia aperta in punta. Origine a terra sulla linea del muro; piano a 6,9 m, sotto si passa."""
    mb = MB(); hw, L, F, H = 1.55, 8.6, 6.9, 9.45; Lc = 6.4; z0 = 1.6; und = lambda t: lerp(z0, F-.75, math.sin(t*math.pi/2)**.62) if t < 1 else F-.75   # intradosso: y = -L*t
    n = L3(20, 13, 7)
    with tint(mb, HS2):
        sheet(mb, lambda u, v: Vector((lerp(-hw, hw, u), -L*v, und(v))), 2, n, S_PAINT[3], lambda u, v: .45+.25*v, lambda u, v: (.1+.8*u, tri_wave(v*4)), smooth=False)
    for sg in (-1, 1):                                                                             # fianchi: corsi di conci sopra la curva e ghiera
        with put(mb, sg*hw, 0 if sg > 0 else 0, 0, 90*sg):
            sp = lambda p, q, sg=sg: (lambda ts: [] if not ts else [((-L*ts, 0) if sg > 0 else (0, L*ts))])(max([k/60 for k in range(61) if und(k/60) <= p+.06] or [0]))
            cut_wall(mb, R, sp, z0, F-.1, .07, .42)
            with tint(mb, HS2): vs = [(s_*(L*k/n)*(-1 if sg > 0 else 1), .02, z) for k in range(n+1) for s_, z in ((1, und(k/n)), (1, F-.1))]; mb.add(vs, [((2*k, 2*k+1, 2*k+3, 2*k+2) if sg > 0 else (2*k, 2*k+2, 2*k+3, 2*k+1)) for k in range(n)], [uv(PLASTER, tri_wave(v[0]*.2), .5) for v in vs], [.6]*len(vs), smooth=False)
            with tint(mb, HS3):
                for k in range(n):
                    a, b = Vector((L*k/n, 0, und(k/n))), Vector((L*(k+1)/n, 0, und((k+1)/n))); d = b-a; an = math.degrees(math.atan2(d.z, d.x)); q = -1 if sg > 0 else 1
                    with put(mb, (a.x if q > 0 else -a.x), 0, a.z, 0, 0, -an if q > 0 else an): cut_box(mb, .004 if q > 0 else .004-d.length, d.length-.004 if q > 0 else -.004, -.17, .05, .32, .36, 1.04-.08*(k % 2))
    slab(mb, R, -hw-.12, hw+.12, -L-.05, 0, F); string = [((-hw, 0, 0), -90, 0), ((hw, -L, 0), 90, 0)]
    for (x, y, _), rz, _k in string:
        with put(mb, x, y if rz > 0 else 0, 0, rz):
            w0, w1 = (0, Lc) if rz < 0 else (L-Lc, L)
            with tint(mb, HPL): 
                with put(mb, w0, 0, 0): plaster_wall(mb, R, w1-w0, H-F, F)
            with tint(mb, HWD): [beam(mb, R, (w0, z), (w1, z), .16, .18) for z in (F+.10, F+.72, H-.10)]; [beam(mb, R, (lerp(w0, w1, i/4), F+.1), (lerp(w0, w1, i/4), H-.1), .15, .17) for i in range(5)]
            for i in range(4): hold_win(mb, R, lerp(w0, w1, (i+.5)/4), F+.95, .72, .98, True)
    with put(mb, -hw, -Lc, 0):                                                                     # parete della loggia
        with tint(mb, HPL): plaster_wall(mb, R, 2*hw, H-F, F)
        with put(mb, 1.0, -.02, F): door(mb, R, .9, 1.95, col='#6E4A34', stones=False, step=False)
        with put(mb, 2.35, -.04, F+.85): win(mb, R, .6, .9, frame=HWD, lit=True)
    with tint(mb, HWD):
        for sg in (-1, 1): log(mb, R, (sg*(hw-.02), -L+.12, F), (sg*(hw-.02), -L+.12, H), .09, wob=.06); log(mb, R, (sg*(hw-.02), -Lc, H-.08), (sg*(hw-.02), -L-.25, H-.08), .08, wob=.06); log(mb, R, (sg*(hw-.02), -L+.12, H-.65), (sg*(hw-.02), -L+.75, H-.1), .05, wob=.05, seg=2); log(mb, R, (sg*hw, -L*.72, F-.95), (sg*hw, -L+.1, F-.2), .07, wob=.06)
        log(mb, R, (-hw-.15, -L+.12, H-.05), (hw+.15, -L+.12, H-.05), .09, wob=.05)
    iron_rail(mb, R, (-hw+.05, -L+.12, F), (hw-.05, -L+.12, F)); [iron_rail(mb, R, (sg*(hw-.02), -L+.12, F), (sg*(hw-.02), -Lc, F)) for sg in (-1, 1)]
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -L-.45, 0, hw+.48, H-.05, H+1.65, HROOF, board=(1, 0))
    with put(mb, 0, -L-.30, H): gable_tri(mb, hw+.1, 1.35, HPL); 
    lantern(mb, R, -.9, -L+.3, H-.25); lantern(mb, R, .9, -L+.3, H-.25)
    with put(mb, hw+.05, -3.2, 0, 90): wall_banner(mb, R, 0, F-.05, 2.5, .85, -.30)
    tufts_at(mb, R, -1.2, 1.2, -.25, -.1, 2.2, L3(5, 3, 1)); b = [((-hw, -L, F-.3), (hw, 0, F)), ((-hw, -Lc, F), (hw, 0, H+.9)), ((-hw, -L, F), (hw, -L+.2, F+1)), ((-hw, -L, F), (-hw+.15, -Lc, F+1)), ((hw-.15, -L, F), (hw, -Lc, F+1))]
    return mb, b+[((-hw, -L*(k+1)/6, und(k/6)-.02), (hw, -L*k/6, F-.3)) for k in range(6)]
def street_lamp(R):
    """Lampione a stelo di ghisa, 3,6 m."""
    mb = MB(); o = '#5A5C64'
    with tint(mb, o): lathe(mb, [(.24, 0, .7), (.24, .12, 1), (.17, .18, 1.1), (.15, .55, 1), (.19, .62, 1.1), (.10, .72, .9), (.065, 1.0, 1), (.055, 2.3, 1), (.10, 2.36, 1.1), (.05, 2.44, .9), (.05, 2.72, 1), (.13, 2.80, 1.1), (.05, 2.86, .8)], IRON, n=L3(12, 8, 5))
    for sg in (-1, 1): rod(mb, R, (0, 0, 2.45), (sg*.34, 0, 2.52), .018); rod(mb, R, (sg*.34, 0, 2.52), (sg*.38, 0, 2.60), .022)
    with put(mb, 0, 0, 2.86):
        a0, a1, h = .13, .22, .52
        for q in range(4):
            with put(mb, 0, 0, 0, 90*q):
                with tint(mb, '#FFC45C'), fired(True): mb.add([(-a0, -a0, 0), (a0, -a0, 0), (a1, -a1, h), (-a1, -a1, h)], [(0, 1, 2, 3)], [uv(LITC, *z) for z in ((.35, .35), (.65, .35), (.6, .6), (.4, .6))], [1., 1., 1.1, 1.1], smooth=False)
                rod(mb, R, (-a0, -a0, 0), (-a1, -a1, h), .020); rod(mb, R, (-a1, -a1, h), (a1, -a1, h), .022); rod(mb, R, (-a0, -a0, 0), (a0, -a0, 0), .018); rod(mb, R, (0, -a0-.005, 0), (0, -a1-.005, h), .008) if C.lod < 2 else None
                with tint(mb, o): mb.add([(-a1-.06, -a1-.06, h), (a1+.06, -a1-.06, h), (.06, -.06, h+.26), (-.06, -.06, h+.26)], [(0, 1, 2, 3)], [uv(IRON, *z) for z in ((0, 0), (1, 0), (.7, 1), (.3, 1))], [.9, .9, 1.2, 1.2], smooth=False)
        with put(mb, 0, 0, h+.24), tint(mb, o): lathe(mb, [(.09, 0, .8), (.06, .08, 1), (.075, .13, 1.1), (.02, .20, 1), (0, .34, 1.1)], IRON, n=L3(9, 6, 4))
    with tint(mb, AST[2]): worn_slab(mb, R, -.36, .36, -.36, .36, .06, .20)
    tufts_at(mb, R, -.4, .4, -.45, -.35, 0, L3(5, 3, 1)); return mb, [((-.24, -.24, -.1), (.24, .24, 2.9))]
def mansard_leaf(mb, R, sg):
    roof_face(mb, R, lambda u, v: Vector((lerp(-1.16, 1.16, u), sg*.44*(1-v), 2.34+.40*v)), 'slate', AROOF, su=.30, sv=.22, T=.06)
def notice_board(R):
    """Bacheca della Cancelleria: due pali, tettuccio d'ardesia, sei fogli bianchi senza scritte e ceralacca."""
    mb = MB()
    with tint(mb, HWD):
        for sg in (-1, 1): log(mb, R, (sg*.92, 0, -.3), (sg*.92, 0, 2.35), .075, wob=.05)
        plank(mb, R, (0, .03, 1.55), (1.76, .06, 1.42), long=0); [plank(mb, R, (0, -.03, z), (1.86, .11, .12), long=0) for z in (.84, 2.26)]; [plank(mb, R, (sg*.86, -.03, 1.55), (.11, .11, 1.42), long=2) for sg in (-1, 1)]
    for i in range(6):
        x, z = -.52+.52*(i % 3), 1.24+.62*(i//3)
        with put(mb, x+R.uniform(-.02, .02), -.02, z+R.uniform(-.02, .02), 0, 0, R.uniform(-4, 4)):
            with tint(mb, '#EFE6CF'): plank(mb, R, (0, 0, 0), (.38, .016, .50), long=2, bev=.002)
            if C.lod < 2:
                with tint(mb, '#B9AE98'): [plank(mb, R, (0, -.010, .15-.055*k), (.27 if k % 3 else .20, .006, .012), long=0, bev=.001) for k in range(6)]
            with put(mb, .10, -.008, -.18, 0, 90), tint(mb, AWAX): lathe(mb, [(.038, 0, .8), (.036, .012, 1.1), (0, .014, 1)], PLASTER, n=L3(9, 6, 4))
    [mansard_leaf(mb, R, sg) for sg in (-1, 1)]; plank(mb, R, (0, 0, 2.80), (2.40, .13, .10), long=0); tufts_at(mb, R, -1, 1, -.2, .2, 0, L3(16, 7, 2))
    return mb, [((-1.0, -.12, -.3), (1.0, .14, 2.5))]
CW, CD = 3.6, 2.2
def canal(kind):
    def go(R):
        """Canale incassato, modulo di 4 m lungo Y, luce 3,6 m, acqua a -1,3 m sotto la strada (quota 0). bridge = con ponticello ad arco e ringhiere."""
        mb = MB(); Lh = 2.; a = CW/2
        for sg in (-1, 1):
            with put(mb, sg*a, -Lh if sg < 0 else Lh, 0, 90 if sg < 0 else -90):
                cut_wall(mb, R, lambda p, q: [(0, 4)], -CD, -.16, .06, .40)
            with tint(mb, HS3):
                n = L3(5, 4, 2); [cut_box(mb, *(sorted((sg*(a-.10), sg*(a+.42)))), lerp(-Lh, Lh, i/n)+.004, lerp(-Lh, Lh, (i+1)/n)-.004, .05, .22, R.uniform(.9, 1.06)) for i in range(n)]
            if kind != 'bridge': iron_rail(mb, R, (sg*(a+.16), -Lh, .05), (sg*(a+.16), Lh, .05), .92)
        ripple(mb, R, lambda u, v: (lerp(-a, a, v), lerp(Lh, -Lh, u)), -1.3, '#1E2E5C', '#6F7FB8', cx=99, cy=0)
        quad(mb, [(-a, -Lh, -CD), (a, -Lh, -CD), (a, Lh, -CD), (-a, Lh, -CD)], PLASTER, .2)
        b = [((sg*a-(0 if sg > 0 else .5), -Lh, -CD), (sg*a+(.5 if sg > 0 else 0), Lh, .05)) for sg in (-1, 1)]+[((-a, -Lh, -CD-.2), (a, Lh, -CD))]
        if kind == 'bridge':
            bw = 1.5; up = lambda x: .06+.42*(1-(x/(a+.7))**2); un = lambda x: -1.05+1.0*math.sqrt(max(0, 1-(x/a)**2)); n = L3(14, 10, 6)
            for sg in (-1, 1):                                                                     # fronti ad arco
                with put(mb, 0, sg*bw, 0, 0 if sg < 0 else 180), tint(mb, HS2):
                    for i in range(n):
                        x0, x1 = lerp(-a, a, i/n), lerp(-a, a, (i+1)/n); quad(mb, [(x0, 0, un(x0)), (x1, 0, un(x1)), (x1, 0, up(x1)), (x0, 0, up(x0))], PLASTER, .75)
                        m = Vector(((x0+x1)/2, 0, (un(x0)+un(x1))/2)); an = math.degrees(math.atan2(un(x1)-un(x0), x1-x0)); l = math.hypot(x1-x0, un(x1)-un(x0))
                        with (put(mb, x0, 0, un(x0), 0, 0, -an) if 0 < i < n-1 else put(mb, x0+(.0 if i == 0 else x1-x0-.34), 0, max(un(x0), un(x1))-.34, 0, 0, 0)):
                            l = l if 0 < i < n-1 else .34; cut_box(mb, .003, l-.003, -.12, .02, .34, .34, .92+.12*(i % 2))
                        with put(mb, x0, 0, up(x0)-.14, 0, 0, -math.degrees(math.atan2(up(x1)-up(x0), x1-x0))): cut_box(mb, -.005, x1-x0+.01, -.16, .02, .16, .16)
            with tint(mb, HS2): sheet(mb, lambda u, v: (lambda x: Vector((x, lerp(-bw, bw, v), un(x))))(lerp(-a, a, u)), n, 2, S_PAINT[3], .5, lambda u, v: (tri_wave(u*3), .1+.8*v), flip=True, smooth=False)
            for i in range(n+2):
                x0, x1 = lerp(-a-.7, a+.7, i/(n+2)), lerp(-a-.7, a+.7, (i+1)/(n+2)); xm = (x0+x1)/2
                for y0, y1 in ((-bw, 0), (0, bw)):
                    with put(mb, xm, 0, up(xm), 0, 0, -math.degrees(math.atan2(up(x1)-up(x0), x1-x0))), tint(mb, R.choice(AST)): cut_box(mb, x0-xm+.004, x1-xm-.004, y0+.004, y1-.004, .03+R.uniform(-.004, .004), .16, R.uniform(.86, 1.04), .016)
            m = L3(6, 4, 2)
            for sg in (-1, 1): P_ = [Vector((lerp(-a-.5, a+.5, i/m), sg*(bw-.10), up(lerp(-a-.5, a+.5, i/m))+.02)) for i in range(m+1)]; [iron_rail(mb, R, p, q, .92) for p, q in zip(P_, P_[1:])]
            for sg in (-1, 1): iron_rail(mb, R, (sg*(a+.16), -Lh, .05), (sg*(a+.16), -bw+.1, .05), .92); iron_rail(mb, R, (sg*(a+.16), bw-.1, .05), (sg*(a+.16), Lh, .05), .92)
            X_ = [lerp(-a-.7, a+.7, i/12) for i in range(13)]; V_ = [(x, y, z) for x in X_ for y in (-bw, bw) for z in (up(x)-.3, up(x)+.03)]; F_ = [f for i in range(12) for k in (4*i,) for f in ((k+1, k+5, k+7, k+3), (k, k+2, k+6, k+4), (k, k+4, k+5, k+1), (k+2, k+3, k+7, k+6))]+[(0, 1, 3, 2), (48, 50, 51, 49)]; b.append(('mesh', V_, F_))
        tufts_at(mb, R, -a-.42, -a-.2, -Lh, Lh, .04, L3(5, 3, 1)); return mb, b
    return go
def grand_stairs(R):
    """Scalea del viale, modulo largo 8 m: dieci gradini, sale 1,6 m verso +Y in 3,6 m, spallette basse con pilastrini. Origine al piede."""
    mb = MB(); n, H, L, hw = 10, 1.6, 3.6, 4.; k = L3(5, 5, 3)
    for i in range(n):
        cut = [-hw]+[lerp(-hw, hw, (j+R.uniform(-.25, .25))/k) for j in range(1, k)]+[hw]
        for a, b in zip(cut, cut[1:]):
            with tint(mb, R.choice(AST)): cut_box(mb, a+.004, b-.004, L*i/n-.03, L*(i+1)/n+.02, H*(i+1)/n+R.uniform(-.004, .004), H/n+.02, R.uniform(.88, 1.05), .028)
    ang = math.degrees(math.atan2(H, L))
    for sg in (-1, 1):
        for x, rz in ((sg*(hw+.5), 90*sg), (sg*hw, -90*sg)):
            with put(mb, x, 0, 0, rz):
                at = lambda z: max(-.4, min(L, (z-.12)*L/H)); cut_wall(mb, R, (lambda p, q: [(at(q), L)]) if rz > 0 else (lambda p, q: [(-L, -at(q))]), -.3, H+.12, .03, .30); s_ = 1 if rz > 0 else -1; P_ = [(-.05*s_, .012, -.3), (L*s_, .012, -.3), (L*s_, .012, H+.30), (-.05*s_, .012, .28)]; quad(mb, P_ if s_ > 0 else P_[::-1], PLASTER, .72)
        with put(mb, sg*(hw+.25), 0, .26, 90, 0, -ang), tint(mb, HS3): coping(mb, R, -.05, math.hypot(L, H)+.05, .33, 0, .9, .14)
        for y, z in ((-.25, 0), (L+.05, H)):
            with put(mb, sg*(hw+.25), y, z), tint(mb, HS3): worn_slab(mb, R, -.34, .34, -.34, .34, .85, 1.1); worn_slab(mb, R, -.42, .42, -.42, .42, 1.0, .16)
    tufts_at(mb, R, -hw, hw, -.15, -.05, 0, L3(9, 5, 1)); return mb, [((-hw, 0, -.3), (hw, L, 0), 0., H)]+[(*sorted((sg*hw, sg*(hw+.5))),) and ((min(sg*hw, sg*(hw+.5)), -.6, -.3), (max(sg*hw, sg*(hw+.5)), L+.4, 0), .9, H+.9) for sg in (-1, 1)]
def column(mb, R, x, y, z, h, r=.34):
    with put(mb, x, y, z), tint(mb, HS3):
        worn_slab(mb, R, -r-.14, r+.14, -r-.14, r+.14, .16, .16); lathe(mb, [(r+.10, .16, .7), (r+.10, .24, 1), (r, .32, .85), (r, .4, 1), (r*.98, h*.5, 1.05), (r*.84, h-.42, 1), (r+.02, h-.36, 1.1), (r*.86, h-.28, .8), (r+.12, h-.14, 1.1)], PLASTER, n=L3(16, 10, 7)); worn_slab(mb, R, -r-.16, r+.16, -r-.16, r+.16, h, .15)
def chancellery(R):
    """Corpo centrale del palazzo della Cancelleria: 14 m, portico di sei colonne giganti, timpano, attico e torretta con quadranti e lanterna, alta 27 m circa. Fronte a y = -3,5; ai lati si accostano i palazzi."""
    mb = MB(); X, Y, top = 7., 3.5, 13.0; w = 14.; F = AFL
    for q, (x, y, rz, wl) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            if q == 0:
                cut_wall(mb, R, arch_gap(0, w, 7.0, 1.18, 2.05), -.3, F[0]-.2, .11, .50, (.9, 1.6), .042); arch_plate(mb, 0, w, F[0]-.2, 7.0, 1.17, 2.05, .02, HS2); arch_soffit(mb, 7.0, 1.15, 2.05, -.01, .34); cut_arch(mb, 7.0, 1.15, 2.05, L3(11, 9, 7), .36, .20); hold_gate(mb, R, 7.0, 1.15, 2.05, .3, '#5E4030'); cut_wall(mb, R, lambda p, z_: [(0, w)], F[0], top-.1, row=.44, wd=(.8, 1.4))
                for x_ in (1.3, 3.4, 10.6, 12.7): cut_win(mb, R, x_, 1.1, .9, 1.55)
                for fl in range(3):
                    for x_ in (1.3, 3.4, 5.4, 7.0, 8.6, 10.6, 12.7):
                        if fl == 0 and x_ == 7.0:
                            with put(mb, x_, -.10, F[0]+.35): arch_win(mb, R, 1.15, 2.1, True, HWD, st=HS3)
                        else: cut_win(mb, R, x_, F[fl]+.7, .85, 1.5-.15*fl, R.random() < .8)
            else: cut_wall(mb, R, lambda p, z_: [(0, wl)], -.3, 1.3, .09); flat_wall(mb, 0, wl, 1.3, top, 0, HPL); [hold_win(mb, R, wl*(i+.5)/4, F[fl]+.8, .8, 1.3, R.random() < .5) for fl in range(3) for i in range(4)] if q == 2 else None
            for i, z in enumerate(F[:-1]): cornice(mb, 0, wl, z-.24, ((.10, .12), (.11, .24)))
            cornice(mb, 0, wl, top-.40, ((.14, .15), (.12, .28), (.16, .48)))
    yc = -Y-1.35                                                                                  # portico
    for x in (-5.6, -3.6, -1.85, 1.85, 3.6, 5.6): column(mb, R, x, yc, .30, 9.3, .38)
    for i in range(L3(7, 5, 3)):
        n = L3(7, 5, 3); a, b = lerp(-6.4, 6.4, i/n), lerp(-6.4, 6.4, (i+1)/n)
        with tint(mb, R.choice(AST)): worn_slab(mb, R, a+.01, b-.01, yc-.75, -Y, .30, .5); worn_slab(mb, R, a+.01, b-.01, yc-1.15, yc-.6, .15, .4)
    with put(mb, -6.3, yc-.42, 0): cut_wall(mb, R, lambda p, q: [(0, 12.6)], 9.6, 10.35, .06, .38, (1., 1.6)); cornice(mb, -.2, 12.8, 10.35, ((.08, .14), (.08, .24), (.10, .36))); flat_wall(mb, 0, 12.6, 9.6, 10.6, .02, HS2, .6)
    for sg in (-1, 1):
        P_ = [(sg*6.3, yc-.42, 9.6), (sg*6.3, -Y, 9.6), (sg*6.3, -Y, 10.6), (sg*6.3, yc-.42, 10.6)]
        with tint(mb, HS2): quad(mb, P_ if sg > 0 else P_[::-1], PLASTER, .8)
    with tint(mb, HPL): quad(mb, [(-6.3, -Y, 9.6), (6.3, -Y, 9.6), (6.3, yc-.42, 9.6), (-6.3, yc-.42, 9.6)], PLASTER, .5)
    with put(mb, 0, yc-.42, 10.6): gable_tri(mb, 6.4, 1.95, HPL)
    with put(mb, 0, yc-.36, 11.35, 0, 90), tint(mb, AWAX): lathe(mb, [(.62, 0, .7), (.60, .08, 1.1), (.46, .09, .8), (.42, .12, 1.1), (0, .13, 1)], PLASTER, n=L3(20, 12, 8))
    for sg in (-1, 1):
        an = math.degrees(math.atan2(1.95, 6.4)); Lr = math.hypot(1.95, 6.4)
        with put(mb, sg*6.5, yc-.42, 10.6, 0, 0, -an if sg < 0 else an): cornice(mb, 0 if sg < 0 else -Lr, Lr if sg < 0 else 0, 0, ((.10, .22), (.14, .36)))
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, yc-.6, -Y+.3, 6.65, 10.72, 12.72, HROOF, board=(0, 0))
    mansard(mb, R, -X, X, Y+.36, top+.08, 2.9, 1.0, 1.5, (-5.2, 5.2)); [stack(mb, R, x, 1.2, top+2.6, top+4.9, .42, 3) for x in (-6.0, 6.0)]
    for sg in (-1, 1):
        P_ = [(sg*X, Y, top), (sg*X, Y-1.4, top+2.8), (sg*X, 0, top+3.8), (sg*X, -Y+1.4, top+2.8), (sg*X, -Y, top)]
        with tint(mb, HPL): mb.add(P_, [tuple(range(5)) if sg > 0 else tuple(range(5))[::-1]], [uv(PLASTER, .5+p[1]/8, (p[2]-top)/5) for p in P_], [.8]*5, smooth=False)
    a, z0, z1 = 1.75, top+1.0, top+6.4; yt = -1.2                                                    # torretta
    with put(mb, 0, yt, 0):
        for q, (x, y, rz, wl) in enumerate(face_sides(-a, a, -a, a)):
            with put(mb, x, y, 0, rz):
                cut_wall(mb, R, lambda p, z_: [(0, wl)], z0, z1, .05, .38, (.6, 1.1)); cornice(mb, -.1, wl+.1, z0+2.3, ((.08, .12), (.10, .20))); cornice(mb, -.2, wl+.2, z1-.12, ((.10, .16), (.14, .30)))
                with put(mb, wl/2, -.12, z1-1.45): clock_face(mb, R, .92)
        with put(mb, 0, 0, 0): swept_hip(mb, R, a, a, .34, z1+.02, 1.9, .95, .95, HROOF, .12, su=.36, sv=.30)
        zl = z1+2.05
        with tint(mb, HWD): [log(mb, R, (sx*.72, sy*.72, zl-.1), (sx*.72, sy*.72, zl+1.5), .09, wob=.04) for sx in (-1, 1) for sy in (-1, 1)]; worn_slab(mb, R, -1.0, 1.0, -1.0, 1.0, zl+.02, .16); [log(mb, R, (-.85, y, zl+1.45), (.85, y, zl+1.45), .08, wob=.03) for y in (-.72, .72)]
        with put(mb, 0, 0, zl+.45), tint(mb, '#C9A050'): lathe(mb, [(.40, 0, .7), (.36, .10, 1), (.26, .42, 1), (.18, .62, 1.1), (0, .70, 1.1)], PLASTER, n=L3(14, 9, 6))
        swept_hip(mb, R, .8, .8, .26, zl+1.45, 3.3, .04, .04, HROOF, .10, su=.32, sv=.28); rod(mb, R, (0, 0, zl+4.6), (0, 0, zl+5.7), .03)
    for x in (-4.6, 4.6): 
        with put(mb, x, -Y, 0): wall_banner(mb, R, 0, 8.6, 3.4, 1.0, -.55)
    [lantern(mb, R, x, yc+.2, 3.2) or cord(mb, [Vector((x, yc+.2, 9.6)), Vector((x, yc+.2, 3.4))], .012) for x in (-2.7, 2.7)]
    tufts_at(mb, R, -X, X, -Y-2.7, -Y-2.55, 0, L3(12, 6, 2)); return mb, [((-X, -Y, -.3), (X, Y, top+2)), ((-6.4, yc-.75, -.3), (6.4, -Y, .30)), ((-6.4, yc-1.15, -.3), (6.4, yc-.7, .15)), ((-6.3, yc-.42, 9.6), (6.3, -Y, 11.5))]+[((x-.4, yc-.4, .3), (x+.4, yc+.4, 9.6)) for x in (-5.6, -3.6, -1.85, 1.85, 3.6, 5.6)]
def bollards(R):
    """Tre paletti di ghisa con catena, 3 m lungo X."""
    mb = MB()
    for x in (-1.4, 0, 1.4):
        with put(mb, x, 0, 0), tint(mb, '#5A5C64'): lathe(mb, [(.15, -.1, .7), (.15, .08, 1), (.10, .14, 1.1), (.085, .70, 1), (.12, .76, 1.1), (.07, .82, .9), (.10, .92, 1.1), (.06, 1.0, 1), (0, 1.02, 1)], IRON, n=L3(10, 7, 5))
    for a in (-1.4, 0): cord(mb, sag(Vector((a+.1, 0, .70)), Vector((a+1.3, 0, .70)), .22), .022, '#5A5C64')
    tufts_at(mb, R, -1.5, 1.5, -.15, .15, 0, L3(9, 5, 1)); return mb, [((-1.52, -.13, -.1), (1.52, .13, 1.0))]
AVENUE = {"hold_palazzo_800_a": palazzo('a'), "hold_palazzo_800_b": palazzo('b'), "hold_palazzo_800_c": palazzo('c'), "hold_sky_gallery": sky_gallery, "hold_chancellery": chancellery, "hold_grand_stairs": grand_stairs, "hold_canal_400": canal('a'), "hold_canal_400_bridge": canal('bridge'),
          "hold_street_lamp": street_lamp, "hold_notice_board": notice_board, "hold_bollards": bollards, "hold_paving_grey": in_stone(paving(53), AST)}
AVENUE = {n_: grey(weathered(f_, .35, .7)) if n_ not in ("hold_street_lamp", "hold_notice_board", "hold_bollards") else f_ for n_, f_ in AVENUE.items()}
