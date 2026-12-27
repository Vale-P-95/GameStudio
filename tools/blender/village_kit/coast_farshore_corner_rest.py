# ---------- riva ovest dei Narrows, angolo di sosta (tavola "angoli", secondo riquadro): terrazzino di lastre, muretto e corda su due lati
# Quota 0 = suolo; calpestio delle lastre a 0,10 m. Fronte verso -Y: aperto davanti e a sinistra, muro di casa dietro a sinistra.
CR_X, CR_Y, CR_Z = 2.3, 1.7, .10                                     # mezzo terrazzo e quota delle lastre
CR_WALL, CR_TEAL, CR_CORAL, CR_CREAM, CR_POT = '#E08A78', '#3F8F90', '#C4533A', '#EBDDBA', '#C4653C'
CR_YW, CR_XW = 1.38, .55                                             # faccia del muro di casa e suo bordo destro


def cr_paving(mb, R):
    """Lastre spaccate a corsi sfalsati, fughe con terra ed erba, bordo di pietra sui lati aperti."""
    with tint(mb, '#8C8054'): quad(mb, [(-CR_X, -CR_Y, .045), (CR_X, -CR_Y, .045), (CR_X, CR_Y, .045), (-CR_X, CR_Y, .045)], PLASTER, .6)
    ny = 5; V = random.Random(41); ys = [-CR_Y]+[-CR_Y+2*CR_Y*j/ny+V.uniform(-.09, .09) for j in range(1, ny)]+[CR_Y]
    lows = [(-CR_X, CR_X, y) for y in ys]
    for j in range(ny):
        x = -CR_X; xs = [x]
        while x < CR_X-.5: x += V.uniform(.55, 1.05); xs.append(min(x, CR_X))
        if CR_X-xs[-1] < .4: xs[-1] = CR_X
        else: xs.append(CR_X)
        tops = [V.uniform(-.05, .05) for _ in xs]; bots = [V.uniform(-.05, .05) for _ in xs]
        for i in range(len(xs)-1):
            Q = [Vector((xs[i]+bots[i], ys[j], 0)), Vector((xs[i+1]+bots[i+1], ys[j], 0)), Vector((xs[i+1]+tops[i+1], ys[j+1], 0)), Vector((xs[i]+tops[i], ys[j+1], 0))]
            for p in Q: p.x = max(-CR_X, min(CR_X, p.x))
            m = sum(Q, Vector())/4; O = []
            for a, b in zip(Q, Q[1:]+Q[:1]): O += [a.lerp(b, .13), a.lerp(b, .86)+Vector((V.uniform(-.03, .03), V.uniform(-.03, .03), 0))] if C.lod < 2 else [a]
            k = len(O); z = CR_Z+V.uniform(-.008, .006); q = V.uniform(.86, 1.10); rs = S_PAINT[V.choice((0, 3, 4, 7))]
            rg = lambda s_, h: [Vector((m.x+(p.x-m.x)*s_, m.y+(p.y-m.y)*s_, h)) for p in O]
            vs = rg(.975, .0)+rg(.975, z-.022)+rg(.93, z)+[Vector((m.x, m.y, z-.003))]
            with tint(mb, V.choice(('#D5C2A2', '#C6B59E', '#DCC9A4', '#BBAE9E', '#CDB597'))):
                mb.add(vs, [(e*k+t, e*k+(t+1) % k, (e+1)*k+(t+1) % k, (e+1)*k+t) for e in (0, 1) for t in range(k)]+[(2*k+t, 2*k+(t+1) % k, 3*k) for t in range(k)],
                       [uv(rs, .5+.4*(p.x-m.x), .5+.4*(p.y-m.y)) for p in vs], [.42]*k+[.78*q]*k+[1.03*q]*k+[1.08*q], smooth=False)
    for _ in range(L3(110, 60, 16)):                                                           # erba nelle fughe
        y = R.choice(ys[1:-1])+R.gauss(0, .014); x = R.uniform(-CR_X+.05, CR_X-.05)
        blade(mb, R, (x, y, .05), R.uniform(.06, .12), L3(.018, .03, .07), R.uniform(.4, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .8)
    with tint(mb, '#B9AA9C'):                                                                  # fianco del terrazzo: davanti e a sinistra
        for x, y, rz, w in ((-CR_X, -CR_Y, 0, 2*CR_X-.3), (-CR_X, CR_Y, -90, 2*CR_Y)):
            with put(mb, x, y, 0, rz):
                quad(mb, [(0, .02, -.45), (w, .02, -.45), (w, .02, .06), (0, .02, .06)], PLASTER, (.4, .33, .28))
                stone_field(mb, R, 0, w, -.42, CR_Z-.015, .09, row=(.22, .30), wd=(.34, .70))


def cr_parapet(mb, R, L, T=.34, h=.66):
    """Muretto lungo +X da 0 a L, faccia interna a y = 0, spessore verso +Y; copertina di lastre."""
    with tint(mb, '#BFAE9F'):
        stone_field(mb, R, 0, L, -.42, h, .065, .0, row=(.24, .34), wd=(.36, .70))
        with put(mb, L, T, 0, 180): stone_field(mb, R, 0, L, -.42, h, .065, .0, row=(.34, .46), wd=(.60, 1.05))
        for x, rz, y in ((0, -90, T), (L, 90, 0)):
            with put(mb, x, y, 0, rz): stone_field(mb, R, 0, T, -.42, h, .055, row=(.22, .32), wd=(.34, .36))
    quad(mb, [(0, 0, h-.01), (L, 0, h-.01), (L, T, h-.01), (0, T, h-.01)], PLASTER, (.36, .29, .24))
    x = 0
    while x < L-.05:
        w = R.uniform(.34, .60); w = L-x if L-x-w < .25 else w
        with put(mb, x, T/2, h-.015, 0, -90), tint(mb, R.choice(('#D3C0AC', '#C3B2A6', '#DAC7AE'))): stone(mb, R, 0, -T/2-.075, w, T+.15, .11)
        x += w


def cr_rope_rail(mb, R, pts, z0=.74):
    """Pali corti sul muretto, legature e corda spessa che pende da un palo all'altro."""
    tops = []
    for x, y in pts:
        with tint(mb, '#9A7048'): log(mb, R, (x, y, z0-.08), (x+R.uniform(-.012, .012), y, z0+.44), .068, .060, wob=.08, seg=2)
        wrap(mb, x, y, z0+.30, .074, 2); wrap(mb, x, y, z0+.03, .08, 1); tops.append(Vector((x, y, z0+.31)))
    for a, b in zip(tops, tops[1:]): cord(mb, sag(a, b, .10), .032)


def cr_plaster(mb, R, w, H, z0, st):
    """Intonaco liscio e mosso, piu' scuro al piede (colature e muschio li aggiunge weathered)."""
    sd = R.uniform(0, 50); nx, nz = max(1, round(w/st)), max(1, round((H-z0)/st))
    sheet(mb, lambda u, v: Vector((w*u, -.025*n3((u*w+sd, 0, v*H), 1.6)*(1 if 0 < u < 1 else 0), lerp(z0, H, v))), nx, nz, PLASTER, lambda u, v: lerp(.8, 1, min(1, v*2.2)), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave(v*(H-z0)/2.4)))


def cr_structure(R):
    """Muro, muretto e suolo: la parte che prende muschio e colature."""
    mb = MB(); cr_paving(mb, R); sn = C.stone_n; C.stone_n = L3(8, 6, 4)                       # pietre un poco piu' leggere di quelle delle case
    w = CR_XW+CR_X; H = 2.85
    with put(mb, -CR_X, CR_YW, 0):
        with tint(mb, CR_WALL):
            cr_plaster(mb, R, w, H, -.1, L3(.3, .7, 1.5))
            with put(mb, w, CR_Y-CR_YW, 0, 180): cr_plaster(mb, R, w, H, -.4, L3(.6, 1., 2.))
            for x, rz, y in ((0, -90, CR_Y-CR_YW), (w, 90, 0)):
                with put(mb, x, y, 0, rz): quad(mb, [(0, 0, -.4), (CR_Y-CR_YW, 0, -.4), (CR_Y-CR_YW, 0, H), (0, 0, H)], PLASTER, .9)
        with tint(mb, '#C9AE98'):
            for x, z in ((.16, 1.72), (2.46, .78)):
                for i, (dx, dz, sw) in enumerate(((0, 0, .24), (.25, .01, .17), (.08, .13, .22))): stone(mb, R, x+dx, z+dz, sw, .12, .04, .0)
        with tint(mb, '#B5A598'):
            stone_field(mb, R, .02, w-.02, -.02, .46, .07, row=(.20, .26), wd=(.30, .60), top_jag=.12)
            with put(mb, w, CR_Y-CR_YW, 0, 180): stone_field(mb, R, 0, w, -.42, .46, .07, row=(.36, .48), wd=(.60, 1.1), top_jag=.10)
    with tint(mb, '#85603F'):
        for x in (-CR_X+.08, CR_XW-.07):
            for y in (CR_YW-.04, CR_Y+.02): log(mb, R, (x, y, -.05 if y < 1.5 else -.42), (x+R.uniform(-.015, .015), y, H+.02), .095, .085, wob=.07, seg=5, flat=.9)
        for y in (CR_YW-.06, CR_Y+.03): log(mb, R, (-CR_X-.1, y, H-.06), (CR_XW+.1, y, H-.04), .09, wob=.07, seg=5)
        log(mb, R, (-CR_X+.1, CR_YW-.02, 2.36), (CR_XW-.1, CR_YW-.02, 2.40), .055, wob=.07, seg=4)
        log(mb, R, (CR_XW-.12, CR_YW-.05, 2.30), (CR_XW-.62, CR_YW-.05, H-.12), .05, wob=.06, seg=2)
    with put(mb, CR_XW, CR_YW-.03, 0):                                                          # muretto di fondo
        with put(mb, .02, 0, 0): cr_parapet(mb, R, CR_X-CR_XW-.02, CR_Y-CR_YW+.03)
    with put(mb, CR_X-.34, CR_YW-.03, 0, -90): cr_parapet(mb, R, CR_YW-.03+CR_Y)                # muretto di destra
    C.stone_n = sn
    return mb, []


def cr_pillow(mb, R, w, h, t, col, band=None, piping=True):
    """Cuscino gonfio nel piano XZ, centro nell'origine, punte pizzicate e cucitura sul bordo."""
    n = L3(6, 5, 3)
    def f(u, v, sg):
        a, b = 2*u-1, 2*v-1; k = max(0, (1-a**4)*(1-b**4))**.5
        return Vector((a*w/2*(1-.09*(1-b*b)), sg*t/2*k*(1+.08*math.sin(a*5+b*3)), b*h/2*(1-.11*(1-a*a))))
    for sg in (-1, 1):
        with tint(mb, col): sheet(mb, lambda u, v: f(u, v, sg), n, n, PLASTER, lambda u, v: .84+.22*v, flip=sg > 0)
        if band and C.lod < 2:
            with tint(mb, band): [sheet(mb, lambda u, v, q=q: f(.02+.96*u, q+.07*v, sg)+Vector((0, sg*.006, 0)), n, 1, PLASTER, .95, flip=sg > 0) for q in (.30, .63)]
    if C.lod == 0 and piping:
        edge = [(i/4, 0) for i in range(4)]+[(1, i/4) for i in range(4)]+[(1-i/4, 1) for i in range(4)]+[(0, 1-i/4) for i in range(5)]
        cord(mb, [f(u, v, 1) for u, v in edge], .012, CR_CREAM)


def cr_bench(mb, R, w=1.9):
    """Panca di travi: origine al centro a terra, schienale verso +Y."""
    d = .62; x = w/2
    with tint(mb, '#A87448'):
        for sg in (-1, 1):
            log(mb, R, (sg*x, -d/2+.05, 0), (sg*x, -d/2+.05, .68), .062, .058, wob=.05, seg=2)
            log(mb, R, (sg*x, d/2-.04, 0), (sg*x, d/2+.04, 1.04), .062, .055, wob=.05, seg=2)
            plank(mb, R, (sg*x, -.02, .69), (.13, d+.08, .055), long=1, bev=.018)
            plank(mb, R, (sg*x, 0, .22), (.055, d-.12, .08), long=1)
        for i in range(3): plank(mb, R, (0, -d/2+.10+i*.19, .42), (w+.02, .178, .055), bev=.012)
        plank(mb, R, (0, -d/2+.06, .355), (w-.06, .05, .11))
        plank(mb, R, (0, 0, .18), (w-.06, .06, .07))
        for z, dy, hh in ((.66, d/2-.01, .13), (.84, d/2+.01, .12)): plank(mb, R, (0, dy, z), (w-.02, .045, hh), bev=.012)
        log(mb, R, (-x-.08, d/2+.03, .99), (x+.08, d/2+.03, .99), .052, wob=.06, seg=4)


def cr_blanket(mb, R, x0, w, yb, yf, z):
    """Coperta chiara: distesa sulla seduta, scende davanti a pieghe con le frange."""
    def f(u, v):
        x = x0+w*u+.05*(v-.5); s = v*1.02; flat = yb-yf
        if s <= flat: return Vector((x, yb-s, z+.018*abs(math.sin(u*11+s*7))+.004))
        q = s-flat; r = q/max(.01, 1.02-flat)
        return Vector((x+(u-.5)*.10*r, yf-.025-.045*math.sin(u*13)*r-.02, z-q+.012*math.sin(u*9)))
    patched_cloth(mb, R, f, CR_CREAM, [(.0, .78, .999, .05, '#B98F5E'), (.0, .86, .999, .025, '#B98F5E')], 16, 18, lift=.006)
    with tint(mb, CR_CREAM):
        for i in range(L3(22, 11, 0)):
            p = f((i+.5)/L3(22, 11, 1), 1)
            mb.add([p+Vector((-.012, 0, 0)), p+Vector((.012, 0, 0)), p+Vector((R.uniform(-.012, .012), -.006, -R.uniform(.06, .09)))], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [.95]*3, smooth=False)


def cr_flower(mb, R, p, col, s=.035):
    p = Vector(p)
    with tint(mb, col):
        vs = [p+Vector((math.cos(a)*s, math.sin(a)*s*.85, .006+.012*(i % 2))) for i, a in enumerate(math.pi*k/4 for k in range(8))]+[p+Vector((0, 0, .002))]
        mb.add(vs, [(8, i, (i+1) % 8) for i in range(8)], [uv(PLASTER, .5, .5)]*9, [1.]*8+[.8], smooth=False)
    if C.lod == 0:
        k = s*.34
        with tint(mb, '#E8B73E'): mb.add([p+Vector((-k, -k, .012)), p+Vector((k, -k, .012)), p+Vector((k, k, .012)), p+Vector((-k, k, .012)), p+Vector((0, 0, .012+k))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [1.]*5, smooth=False)


def cr_pot(mb, R, x, y, r, h, bloom, bush=.30, k=110):
    """Orcio di terracotta col labbro, terra, cespuglio di foglie e fiorellini."""
    with put(mb, x, y, CR_Z):
        with tint(mb, CR_POT): lathe(mb, rounded([(r*.66, 0, .65), (r*.92, h*.22, .9), (r, h*.55, 1.05), (r*.82, h*.84, .95), (r*.78, h*.90, .75), (r*.96, h*.93, 1.15), (r*.95, h, 1.1), (r*.78, h, .7), (r*.72, h*.9, .4)], 1 if r < .18 else 2), PLASTER, n=L3(12, 9, 7))
        with tint(mb, '#4A3426'): lathe(mb, [(r*.76, h*.94, 1), (0, h*.96, 1)], PLASTER, n=L3(12, 8, 6))
        c = (0, 0, h+bush*.55); leaves(mb, R, c, (bush, bush, bush*.75), k, ('#5F8A3C', '#7DA24C', '#46702F'), max(.12, bush*.55))
        for _ in range(L3(24, 14, 5)):
            a, q = R.uniform(0, 6.28), R.uniform(.05, 1.25); cr_flower(mb, R, (math.cos(a)*math.sin(q)*bush*1.08, math.sin(a)*math.sin(q)*bush*1.08, c[2]+math.cos(q)*bush*.86), R.choice(bloom), R.uniform(.028, .045))


def cr_lavender(mb, R, x, y, z, k=22, h=.55):
    for _ in range(L3(k*2, k, 8)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .08), z), R.uniform(.16, .34), L3(.028, .04, .09), R.uniform(.2, .7), R.uniform(0, 6.28), R.choice((0, 2)), .7)
    for _ in range(L3(k, k//2, 6)):
        a = R.uniform(0, 6.28); d = R.random()*.19; p = Vector((x+math.cos(a)*d*.4, y+math.sin(a)*d*.4, z)); q = Vector((x+math.cos(a)*d, y+math.sin(a)*d, z+h*R.uniform(.65, 1.)))
        with tint(mb, '#6E8A52'): twig(mb, p, q, .006, .005)
        with put(mb, q.x, q.y, q.z-.03), tint(mb, R.choice(('#8E74C0', '#A58BD0', '#735CA8'))): lathe(mb, [(0, 0, .8), (.022, .03, 1), (.016, .08, 1.1), (0, .12, 1.1)], PLASTER, n=L3(6, 5, 4))


def cr_jug(mb, R):
    """Brocca di terracotta panciuta con becco e manico, coperchio a pomello."""
    with tint(mb, '#C9784A'):
        lathe(mb, rounded([(.055, 0, .7), (.10, .05, .95), (.105, .10, 1.1), (.06, .17, .95), (.05, .20, .9), (.065, .225, 1.15), (.045, .23, .6), (.012, .25, 1), (.02, .27, 1.1), (0, .28, 1)], 2), PLASTER, n=L3(13, 9, 7))
    cord(mb, [Vector((x, 0, z)) for x, z in ((.075, .17), (.145, .175), (.165, .12), (.14, .07), (.095, .06))], .014, '#B0653C')
    with tint(mb, '#C9784A'): log(mb, R, (-.08, 0, .11), (-.17, 0, .20), .025, .012, wob=.03, seg=2, ends=(0, 1))


def cr_cup(mb, R, col):
    with tint(mb, col): lathe(mb, [(.028, 0, .7), (.046, .02, .95), (.05, .075, 1.1), (.042, .075, .7), (.035, .03, .45), (0, .028, .45)], PLASTER, n=L3(9, 7, 6))
    if C.lod < 2: cord(mb, [Vector((.045, 0, .065)), Vector((.078, 0, .055)), Vector((.072, 0, .025)), Vector((.042, 0, .02))], .008, col)


def cr_table(mb, R, r=.34, h=.56):
    """Tavolino tondo di assi su quattro gambe aperte, con brocca, tazze e vasetto."""
    with tint(mb, '#9C6A42'):
        for i in range(4):
            a = math.pi/4+i*math.pi/2; log(mb, R, (math.cos(a)*r*.9, math.sin(a)*r*.9, 0), (math.cos(a)*r*.6, math.sin(a)*r*.6, h-.03), .038, .034, wob=.05, seg=2)
        for a in (math.pi/4, 3*math.pi/4): plank(mb, R, (0, 0, .2), (r*1.45, .045, .04), Matrix.Rotation(a, 4, 'Z'))
        n = 5
        for i in range(n):
            y = lerp(-r, r, (i+.5)/n); plank(mb, R, (0, y, h), (2*math.sqrt(r*r-y*y)+.03, 2*r/n-.008, .05), bev=.008)
    with tint(mb, '#7A5032'): lathe(mb, [(r*.99, h-.03, .8), (r*1.035, h, 1), (r*.99, h+.028, .9)], WOODS[1], n=L3(20, 12, 8), rep=4)
    with put(mb, -.07, .06, h+.025, 15): cr_jug(mb, R)
    with put(mb, -.15, -.15, h+.028, -130): cr_cup(mb, R, CR_CREAM)
    with put(mb, .08, -.17, h+.028, -20): cr_cup(mb, R, CR_TEAL)
    with put(mb, .18, .08, h+.025):
        with tint(mb, CR_POT): lathe(mb, [(.05, 0, .7), (.075, .09, 1), (.082, .11, 1.15), (.06, .11, .7), (0, .09, .4)], PLASTER, n=L3(12, 8, 6))
        leaves(mb, R, (0, 0, .16), (.085, .085, .07), 20, ('#6F9A3E', '#8DB04C', '#4F7034'), .07)


def cr_lamp(mb, R, x, z, y):
    """Lanterna grande di ferro su braccio a muro con ricciolo."""
    iron = '#453832'; e = y-.50
    cord(mb, [Vector((x, y, z+.02)), Vector((x, e+.12, z+.04)), Vector((x, e-.02, z+.02)), Vector((x, e-.09, z+.08)), Vector((x, e-.05, z+.13))], .024, iron)
    cord(mb, [Vector((x, y, z-.42)), Vector((x, y-.14, z-.34)), Vector((x, y-.30, z-.14)), Vector((x, y-.40, z))], .018, iron)
    with tint(mb, '#6B4A32'): plank(mb, R, (x, y-.02, z-.18), (.12, .05, .66), long=2)
    cord(mb, [Vector((x, e, z+.02)), Vector((x, e, z-.10))], .012, iron)
    with put(mb, x, e, z-.52):
        with tint(mb, '#FFB347'): lathe(mb, [(.085, .03, .9), (.115, .16, 1), (.10, .27, .95)], FIRE, n=6)
        with tint(mb, iron):
            lathe(mb, [(0, -.05, .8), (.045, -.02, 1), (.12, 0, .9), (.125, .035, 1.1), (.09, .04, .8)], PLASTER, n=6)
            lathe(mb, [(.11, .27, .8), (.17, .29, 1.15), (.085, .36, .9), (.04, .41, 1), (0, .43, 1)], PLASTER, n=6)
        for i in range(6):
            a = math.pi*i/3; cord(mb, [Vector((math.cos(a)*r_, math.sin(a)*r_, z_)) for r_, z_ in ((.10, .03), (.128, .16), (.112, .28))], .011, iron)


def cr_banner(mb, R, x, ztop, y, w=.58, h=1.02):
    """Stendardo crema a punta con l'onda verde acqua che si arriccia, appeso a un'asta."""
    with tint(mb, '#6B4A32'): log(mb, R, (x-w/2-.10, y, ztop+.02), (x+w/2+.10, y, ztop+.02), .028, wob=.04, seg=2)
    for sg in (-1, 1): cord(mb, [Vector((x+sg*(w/2+.04), y, ztop+.02)), Vector((x+sg*(w/2+.04), CR_YW, ztop+.10))], .012)
    bot = lambda u: ztop-h+.24*abs(2*u-1)
    fold = lambda px, pz: y-.012-.030*math.sin((px-x)*13+1.2)*min(1, (ztop-pz)/.3)
    def flat(rows, col, lift, sh=1.):
        """Striscia tra due file di punti (x, z), appoggiata sulle pieghe del telo."""
        n = len(rows[0]); vs = [Vector((p[0], fold(*p)-lift, p[1])) for r_ in rows for p in r_]; m = len(rows)
        F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)]
        with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .2+.6*((i % n)/n), .2+.6*(i//n)/m) for i in range(len(vs))], [sh]*len(vs), mat=3, smooth=False)
    nu = L3(16, 10, 6); U = [i/nu for i in range(nu+1)]; X_ = lambda u: x-w/2+w*u
    flat([[(X_(u), lerp(bot(u), ztop, t)) for u in U] for t in (0, .25, .5, .75, 1)], CR_CREAM, 0)
    crest = lambda u: ztop-h*.60+.07*math.sin(u*math.pi*1.9+.5)
    flat([[(X_(u), bot(u)+.015) for u in U], [(X_(u), crest(u)) for u in U]], '#2F7F8C', .006)
    cx, cz = X_(.55), ztop-h*.47; n = L3(26, 16, 8)                                            # ricciolo dell'onda
    def spiral(r0, r1, wd, col, lift):
        a_ = [(lerp(3.55, -1.7, i/n), lerp(r0, r1, i/n), wd*math.sin(math.pi*min(1, .12+.88*i/n))**.6) for i in range(n+1)]
        flat([[(cx+math.cos(a)*(r-q/2), cz+math.sin(a)*(r-q/2)) for a, r, q in a_], [(cx+math.cos(a)*(r+q/2), cz+math.sin(a)*(r+q/2)) for a, r, q in a_]], col, lift)
    spiral(.19, .045, .085, '#2F7F8C', .009); spiral(.135, .03, .028, CR_CREAM, .013)
    flat([[(X_(u), crest(u)-.085) for u in U], [(X_(u), crest(u)-.060) for u in U]], CR_CREAM, .012)
    for sg in (0, 1):
        pts = [Vector((X_(sg), fold(X_(sg), lerp(bot(sg), ztop, t))-.004, lerp(bot(sg), ztop, t))) for t in (0, .33, .66, 1)]; cord(mb, pts, .012, '#B98F5E')
    cord(mb, [Vector((X_(u), fold(X_(u), bot(u))-.004, bot(u))) for u in U], .012, '#B98F5E')
    cord(mb, [Vector((X_(.5), y-.03, bot(.5))), Vector((X_(.5), y-.03, bot(.5)-.07))], .010)
    with put(mb, X_(.5), y-.03, bot(.5)-.20), tint(mb, CR_CORAL): lathe(mb, [(0, 0, .7), (.045, .01, .85), (.026, .10, 1.05), (.012, .13, .8), (0, .15, 1)], PLASTER, n=L3(7, 5, 4))


def cr_eave(mb, R):
    """Gronda di ardesia sopra il muro: falda davanti con la punta rialzata, falda corta dietro, travetti a vista."""
    x0, x1 = -CR_X-.20, CR_XW+.38
    lift = lambda u: .14*abs(2*u-1)**3
    front = lambda u, v: Vector((lerp(x0, x1, u), lerp(CR_YW-.52, CR_YW+.22, v), lerp(2.84, 3.36, v**1.25)+lift(u)*(1-v*.6)))
    rear = lambda u, v: Vector((lerp(x0, x1, u), lerp(CR_Y+.24, CR_YW+.22, v), lerp(2.92, 3.36, v)+lift(u)*(1-v*.6)))
    for f in (front, rear): roof_face(mb, R, f, 'slate', COAL_, su=.44, sv=.32, T=.10)
    with tint(mb, '#7D5A3C'):
        for i in range(8):
            x = lerp(x0+.18, x1-.18, i/7); log(mb, R, (x, CR_YW+.02, 2.93), (x, CR_YW-.46, 2.70), .048, wob=.05, seg=1)
        P_ = [front(i/8, 0)+Vector((0, -.01, -.05)) for i in range(9)]
        for a, b in zip(P_, P_[1:]): log(mb, R, a, b, .052, wob=.04, seg=1, ends=(0, 0))
        for u in (0, 1):
            d = Vector((-.02 if u == 0 else .02, 0, -.02))
            for f in (front, rear):
                P_ = [f(u, k/4)+d for k in range(5)]
                for a, b in zip(P_, P_[1:]): log(mb, R, a, b, .065, wob=.04, seg=1, ends=(1, 0))
        P_ = [front(i/8, 1)+Vector((0, 0, .04)) for i in range(9)]
        for a, b in zip(P_, P_[1:]): log(mb, R, a, b, .085, wob=.04, seg=1, ends=(1, 1))
    gy = CR_YW+.05                                                                             # sottotetto chiuso sopra il muro
    with tint(mb, CR_WALL): quad(mb, [(-CR_X, gy, 2.83), (CR_XW, gy, 2.83), (CR_XW, gy, 3.08), (-CR_X, gy, 3.08)], PLASTER, .7)


def cr_restnook(R):
    """L'angolo di sosta completo."""
    mb = weathered(cr_structure, .8, .55)(R)[0]; z = CR_Z; yw = CR_YW
    cr_eave(mb, R)
    with put(mb, -.40, yw-.04, 1.32): win(mb, R, .58, .80, shutters=CR_TEAL, lit=True, frame='#7A5334')
    cr_banner(mb, R, -1.40, 2.28, yw-.14)
    cr_lamp(mb, R, -2.02, 2.34, yw)
    bx, by = -.62, yw-.39
    with put(mb, bx, by, z): cr_bench(mb, R, 1.86)
    with put(mb, bx-.40, by-.04, z+.485, 0, -90): cr_pillow(mb, R, .96, .50, .11, CR_CORAL)     # materassino
    for dx, rz, col, band, s in ((-.66, 14, CR_TEAL, CR_CREAM, 1.), (-.27, -6, CR_CORAL, None, .90), (.34, 4, CR_TEAL, '#D9A35A', 1.02), (.68, -14, CR_CORAL, CR_CREAM, .86)):
        with put(mb, bx+dx, by+.19, z+.70, rz, -13, R.uniform(-9, 9), s): cr_pillow(mb, R, .44, .42, .17, col, band)
    cr_blanket(mb, R, bx+.04, .52, by+.22, by-.33, z+.455)
    with put(mb, .93, .80, z): cr_table(mb, R)
    with put(mb, .10, .20, z, -13):                                                             # cassetta con coperchio e panno piegato
        crate(mb, R, .50, .30)
        for i in range(4): plank(mb, R, (0, -.19+i*.127, .315), (.54, .12, .035))
        for sg in (-1, 1):
            plank(mb, R, (sg*.19, -.265, .16), (.05, .02, .30), long=2)
            for sy in (-1, 1): plank(mb, R, (sg*.255, sy*.255, .16), (.055, .055, .33), long=2)
        for i, (c, dz) in enumerate(((CR_CREAM, .355), ('#D8C295', .40))):
            with put(mb, -.02+.02*i, .01, dz, 8+10*i, -90): cr_pillow(mb, R, .36-.05*i, .28-.04*i, .07, c, CR_TEAL if i else None, False)
    cr_pot(mb, R, -1.88, .36, .29, .66, ('#E99AB0', '#F4E6E0', '#D9738F'), .31, 46)
    cr_pot(mb, R, 1.62, -.22, .20, .34, ('#F0C24E', '#F4E6E0', '#E2764E'), .24, 32)
    cr_pot(mb, R, 1.70, -1.38, .14, .24, ('#C9607A', '#F4E6E0'), .16, 18)
    coast_basket(mb, R, -1.60, -.02, z, .23, .26, None)
    leaves(mb, R, (-1.60, -.02, z+.30), (.19, .19, .11), 28, ('#5F8A3C', '#8DB04C', '#46702F'), .11)
    for i, (cx, cy, rz) in enumerate(((-1.20, -.20, 25), (-1.02, -.05, -30))):                  # panni buttati a terra
        with put(mb, cx, cy, z+.03+.025*i, rz, -90): cr_pillow(mb, R, .34, .22, .07, ('#D8C295', '#B7A27E')[i], None, False)
    cr_lavender(mb, R, 1.75, .95, z, 24, .66); cr_lavender(mb, R, 1.80, .48, z, 14, .46)
    for x, y in ((-2.12, .95), (-2.05, -.15), (-2.18, -1.45), (1.82, -.75), (1.80, 1.20), (-1.75, 1.22)):
        for _ in range(L3(14, 6, 3)): blade(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .06), z-.04), R.uniform(.12, .30), L3(.028, .05, .1), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .6)
    for x, y in ((-2.12, -1.0), (1.84, -.98)):
        for _ in range(L3(5, 3, 1)):
            p = (x+R.gauss(0, .12), y+R.gauss(0, .1), z+R.uniform(.05, .18)); cr_flower(mb, R, p, '#F4E6E0', .035)
            blade(mb, R, (p[0], p[1], z-.03), p[2]-z+.05, L3(.025, .045, .09), R.uniform(.05, .3), R.uniform(0, 6.28), 0, .6)
    for x, y in ((-2.15, -.55), (-1.98, -.65), (1.80, -.55)):
        with tint(mb, '#C3B2A6'): boulder(mb, R, (x, y, z-.01), (R.uniform(.14, .24), R.uniform(.12, .2), .11), .12)
    cr_rope_rail(mb, R, [(CR_XW+.22, yw+.14), (1.36, yw+.14), (CR_X-.17, yw+.14)])
    cr_rope_rail(mb, R, [(CR_X-.17, yw+.14), (CR_X-.17, .40), (CR_X-.17, -.62), (CR_X-.17, -CR_Y+.14)])
    # edera: sul montante del muro, lungo la gronda, a cascata sul muretto
    for x, top, k in ((CR_XW-.08, 2.78, 52), (-CR_X+.08, 1.55, 26)):                           # tralci sui montanti
        ph = R.uniform(0, 6); f = lambda t, x=x, top=top, ph=ph: Vector((x+.05*math.sin(t*9+ph), yw-.14, t*top))
        for i in range(L3(10, 6, 0)): twig(mb, f(i/L3(10, 6, 1)), f((i+1)/L3(10, 6, 1)), .016, .014)
        ivy(mb, R, lambda u, v, f=f: (f(u**.85)+Vector(((v-.5)*.24, -.02, 0)), (0, -1, .15)), k, .085)
    ivy(mb, R, lambda u, v: ((lerp(-.6, CR_XW+.2, u), yw-.50+.06*v, 2.80-v*v*.34*u), (0, -1, .3)), 28, .125)
    ivy(mb, R, lambda u, v: ((CR_X+.06, lerp(-CR_Y+.1, CR_Y-.1, u), .72-v*v*(.30+.42*abs(math.sin(u*9)))), (1, 0, .3)), 30, .16)
    ivy(mb, R, lambda u, v: ((lerp(CR_XW+.1, CR_X, u), CR_Y+.09, .72-v*v*(.30+.4*abs(math.sin(u*7)))), (0, 1, .3)), 22, .13)
    for u in (.12, .50, .93):                                                                   # ciuffi che scavalcano la copertina
        ivy(mb, R, lambda a, b, u=u: ((CR_X-.36+.04*b, lerp(-CR_Y, yw, u)+(a-.5)*.42, .75-b*b*(.34-abs(a-.5)*.4)), (-1, 0, .7)), 14, .12)
    ivy(mb, R, lambda u, v: ((1.55+u*.45, yw-.09, .76-v*v*.30), (0, -1, .6)), 12, .11)
    HANG.clear()
    boxes = [((-CR_X, -CR_Y, -.45), (CR_X, CR_Y, CR_Z)),
             ((-CR_X, yw-.08, 0), (CR_XW, CR_Y, 3.0)),
             ((CR_XW, yw-.05, 0), (CR_X, CR_Y, 1.05)), ((CR_X-.36, -CR_Y, 0), (CR_X, yw-.05, 1.05)),
             ((bx-1.0, by-.33, 0), (bx+1.0, by+.34, .56)),
             ((.62, .50, 0), (1.24, 1.10, .68)), ((-.18, -.08, 0), (.38, .48, .45)),
             ((-2.17, .07, 0), (-1.59, .65, .76)), ((1.42, -.42, 0), (1.82, -.02, .45))]
    return mb, boxes


BARE.add("coast_far_restnook")                                        # sul lastricato l'erba ai piedi di build.py resterebbe sotto le lastre: l'angolo ha gia' la sua
FARSHORE_corner_rest = {"coast_far_restnook": cr_restnook}
