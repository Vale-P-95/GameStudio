# Quarta revisione delle stanze, gruppo I (eseguito da hollow_plains_interiors.py).
# Casa a gradoni, casa a punta, casa nella collina, sala della locanda.
def grown_xy(rm, X, Y):
    """Da una posizione nella stanza gia' allargata a quella della pianta originale (l'inverso di grow())."""
    k = SPACE.get(rm.name, (1, 1))[0]
    def inv(u, H): d = k*H-abs(u); return math.copysign(H-d if d < WALL_BAND else abs(u)*(H-WALL_BAND)/(k*H-WALL_BAND), u)
    return inv(X, rm.info['size'][0]/2), inv(Y, rm.info['size'][1]/2)
def place_at(rm, piece, X, Y, rz=0, z=0., g='Base', solid=True):
    """Posa un pezzo con le misure della stanza allargata; z dei pezzi alti compresa."""
    kv = SPACE.get(rm.name, (1, 1))[1]; x, y = grown_xy(rm, X, Y); rm.put(piece, x, y, rz, z/kv if g == 'Ceiling' or (g.startswith('Wall') and z/kv > 2.0) else z, g, solid)
def warm_at(rm, X, Y, z, col, e, r, fl=False): kv = SPACE.get(rm.name, (1, 1))[1]; x, y = grown_xy(rm, X, Y); rm.light('omni', (x, y, z/kv if z/kv > 1.3 else z), col, e, r, fl)
# ---------- casa a gradoni: la carovana parte domattina
def p_step_weaving(R, w=1.5, h=1.75, C_=('#A8342A', '#E8D2A0', '#24467A', '#D08A2C', '#7E2436'), n=27):
    """Arazzo a tessitura piatta: il sole, la casa a gradoni, l'acqua. Ogni punto e' un riquadro tessuto. Origine al bastone."""
    mb = MB(); m = round(n*h/w); c0 = n//2; bg, cr, nv, oc, wi = C_; top = round(m*.30); base = round(m*.76)
    def col(i, j):
        e = min(i, n-1-i, j, m-1-j)
        if e == 0: return nv
        if e == 1: return cr if (i+j) % 3 else oc
        if e == 2: return wi
        d = abs(i-c0)+abs(j-top+4)
        if d <= 6: return (oc, oc, cr, bg if False else wi, oc, cr, nv)[d]
        if top+2 <= j <= base:
            q = 1+((j-top-2)//3)*2
            if abs(i-c0) <= min(q, c0-4): return nv if (abs(i-c0) <= 1 and j > base-6) else (cr if (j-top-2) % 3 == 0 else (oc, '#C4602E')[((j-top-2)//3) % 2])
            return bg
        if j > base+1: k = abs((i+2) % 8-4)+j-base-2; return (nv, cr, '#3E8A8E', cr, nv, bg, bg, bg, bg, bg, bg, bg)[min(k, 11)]
        return bg
    f = lambda u, v: Vector((w*(u-.5), -.050-.012*math.sin(v*8.0)-.010*v, -.02-h*v))
    for j in range(m):
        i = 0
        while i < n:
            a = i; c = col(i, j)
            while i < n and col(i, j) == c: i += 1
            sheet_cell(mb, f, a/n, i/n, j/m, (j+1)/m, c, .004)
    rod(mb, (-w/2-.12, -.045, 0), (w/2+.12, -.045, 0), .026, '#8A5A34', reg=W_PAINT[1])
    for s_ in (-1, 1):
        x = s_*(w/2+.13); soft(mb, (x, -.045, -.035), (.07, .07, .07), '#D08A2C', 2, 0, 12, 8); rod(mb, (s_*w*.36, .05, .03), (s_*w*.36, -.055, .03), .014, '#6E4630'); tube(mb, [(x, -.05, -.03), (x+s_*.01, -.06, -.12), (x, -.06, -.20)], .007, col=cr, n=5, reg=PLASTER); soft(mb, (x, -.06, -.34), (.055, .05, .15), bg, 2.6, .08, 10, 8)
    for i in range(n): x = w*((i+.5)/n-.5); rod(mb, (x, -.058, -h-.015), (x+R.uniform(-.008, .008), -.060, -h-R.uniform(.10, .13)), .0075, (cr, oc)[i % 2], .004, n=5)
    return mb
def p_caravan_saddle(R, H=.86):
    """La sella pronta per domani: cavalletto, coperta a righe, sella di cuoio, bisacce tessute coi fiocchi, zucca dell'acqua e coperta arrotolata."""
    mb = MB(); wood = '#8A5F3A'; L = 1.10
    box(mb, R, (0, 0, H-.10), (L+.10, .15, .13), wood, 0, bev=.02); [seg(mb, R, (sx*.40, sy*.05, H-.12), (sx*.46, sy*.29, 0), (.065, .065), '#7A5230', .012) for sx in (-1, 1) for sy in (-1, 1)]; [seg(mb, R, (sx*.445, -.23, .20), (sx*.445, .23, .20), (.045, .045), wood, .008) for sx in (-1, 1)]
    def P(a, o=0.): s = abs(a); q = min(s/.35, 1)*math.pi/2; t = max(0, s-.35); return Vector((0, math.copysign((.15+o)*math.sin(q)+.14*t, a), H-.03+o-.15*(1-math.cos(q))-.58*t))
    S_ = ('#A8342A', '#E8D2A0', '#24467A', '#A8342A', '#D08A2C', '#A8342A', '#24467A', '#E8D2A0', '#A8342A')
    for i, c in enumerate(S_):
        with tint(mb, c): both_sheet(mb, lambda u, v, i=i: P(2*v-1, .012)+Vector((L*((i+u)/len(S_)-.5), .010*math.sin((i+u)*2.4)*(2*v-1), 0)), 3, 22, .005)
    for s_ in (-1, 1):
        for i in range(22): p = P(s_, .012)+Vector((L*((i+.5)/22-.5), 0, 0)); rod(mb, p, p+Vector((0, s_*.008, -.075)), .008, '#E8D2A0' if i % 2 else '#D08A2C', .004, n=5)
    X0 = -.14                                                                                      # sella di cuoio: seggio che sale davanti e dietro
    def S(u, v): x = u-.5; a = 1.36*(v-.5); k = max(0, 1-abs(a)/.40); return P(a, .035)+Vector((X0+.52*x*(1-.30*abs(a)), 0, .30*abs(x)**2.0*k*1.6))
    with tint(mb, '#8E4E2A'): both_sheet(mb, S, 16, 24, .010)
    for u in (0, 1): tube(mb, [S(u, v/16) for v in range(17)], .016, col='#5E3220', n=7, reg=PLASTER, k=1)
    for v in (0, 1): tube(mb, [S(u/10, v) for u in range(11)], .014, col='#5E3220', n=7, reg=PLASTER, k=1)
    p = S(0, .5); rod(mb, p, p+Vector((-.03, 0, .10)), .030, '#5E3220', .022, 12); soft(mb, tuple(p+Vector((-.035, 0, .085))), (.075, .075, .055), BRASS, 2.2, 0, 14, 8)
    for s_ in (-1, 1): y = s_*.285; seg(mb, R, tuple(P(s_*.55, .05)+Vector((X0, 0, 0))), (X0, y+s_*.01, .34), (.040, .012), '#5E3220', .003); ring_rod(mb, (X0, y+s_*.01, .275), .065, .010, BRASS, 18, 'y'); box(mb, R, (X0, y+s_*.01, .215), (.12, .09, .018), '#5E3220', bev=.006)
    for s_ in (-1, 1):                                                                             # bisacce
        c = Vector((.33, s_*.335, .28)); soft(mb, tuple(c), (.36, .17, .32), '#24467A', 5, .03, 22, 12); [soft(mb, (c.x, c.y+s_*.004, c.z+z), (.368, .175, .045), q, 6, .02, 22, 6) for z, q in ((.045, '#E8D2A0'), (.105, '#A8342A'), (.165, '#D08A2C'))]
        [mb_quad(mb, [(c.x+x-s_*.045*q, c.y+s_*.0895, c.z+z) for q, z in ((1, .127), (0, .092), (-1, .127), (0, .162))], '#E8D2A0') for x in (-.11, 0, .11)]
        soft(mb, (c.x, c.y-s_*.005, c.z+.235), (.37, .185, .11), '#A8342A', 4, .03, 22, 8); [(rod(mb, (c.x+x, c.y+s_*.09, c.z+.27), (c.x+x, c.y+s_*.10, c.z+.19), .008, '#5E3220'), soft(mb, (c.x+x, c.y+s_*.10, c.z+.165), (.034, .020, .034), BRASS, 2.4, 0, 9, 6)) for x in (-.09, .09)]; [soft(mb, (c.x+x, c.y, c.z-.10), (.045, .04, .12), '#D08A2C', 2.5, .08, 9, 7) for x in (-.15, 0, .15)]
        seg(mb, R, tuple(c+Vector((0, -s_*.02, .30))), (c.x, s_*.10, H+.02), (.075, .014), '#5E3220', .003)
    p = Vector((.35, 0, H+.05)); o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ Matrix.Rotation(math.pi/2, 4, 'X'); turn(mb, [(0, -.27, .5), (.075, -.27, .8), (.085, -.20, 1), (.085, .20, 1), (.075, .27, .8), (0, .27, .5)], '#C4602E', reg=PLASTER, n=20, wob=.03); [turn(mb, [(.087, z-.018, .9), (.092, z, 1), (.087, z+.018, .9)], '#5E3220', reg=PLASTER, n=20) for z in (-.15, .15)]; mb.M = o
    p = P(-.40, .02)+Vector((-.47, -.04, 0)); turn(mb, [(0, -.36, .5), (.075, -.33, .8), (.092, -.27, 1), (.060, -.18, .9), (.052, -.14, 1), (.030, -.07, 1), (.024, -.02, 1), (0, -.018, .8)], '#C98A3E', tuple(p), PLASTER, 20, 2); rod(mb, p+Vector((0, 0, -.03)), p+Vector((0, 0, .02)), .020, '#6E4630'); tube(mb, [p+Vector((0, 0, -.12)), p+Vector((.05, .02, -.02)), p+Vector((.03, .06, .06))], .008, col='#A8342A', n=5, reg=PLASTER)
    return mb
def p_star_lanterns(R, D=((0, 0, 2.05, 1.0, 0), (-.42, .22, 1.65, .8, 1), (.36, .30, 2.40, .75, 2))):
    """Tre lampade di vetro colorato e ottone comprate dalle carovane, appese ai pali del solaio. Origine al soffitto."""
    mb = MB(); C_ = (('#F0A238', '#D8452E', '#F0A238', '#3E9C96'), ('#3E9C96', '#F0B64A'), ('#D8452E', '#F0B64A', '#E87A34'))
    for x, y, dr, s, k in D:
        tube(mb, [(x, y, .02), (x, y, -dr*.5), (x, y, -dr+.20*s)], .006, col=IRONC, n=5, reg=PLASTER, k=1); ring_rod(mb, (x, y, -dr+.18*s), .024*s, .005, BRASS, 12, 'y')
        with put(mb, x, y, -dr, 15*k, s=s):
            Q = [(.045, -.235), (.115, -.17), (.150, -.08), (.135, .01), (.085, .065)]; n = 12; q = lambda a, r, z: (r*math.cos(6.2832*a/n), r*math.sin(6.2832*a/n), z)
            for i in range(n):
                for j, ((r0, z0), (r1, z1)) in enumerate(zip(Q, Q[1:])):
                    with glow(mb, C_[k][(i+(j == 1)) % len(C_[k])] if j in (1, 2) else C_[k][(j//3) % 2]): mb.add([q(i, r0, z0), q(i+1, r0, z0), q(i+1, r1, z1), q(i, r1, z1)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
                tube(mb, [q(i, r+.002, z) for r, z in Q], .0052, col=BRASS, n=5, reg=PLASTER, k=1)
            [tube(mb, [q(i, r+.003, z) for i in range(n+1)], .0062, col=BRASS, n=5, reg=PLASTER, k=1) for r, z in Q]
            turn(mb, [(.092, .062, .9), (.098, .075, 1), (.060, .115, 1), (.050, .125, .8), (.030, .150, 1), (.012, .165, 1), (0, .168, .9)], BRASS, reg=PLASTER, n=20); turn(mb, [(0, -.315, .9), (.012, -.305, 1), (.020, -.285, 1), (.010, -.265, .9), (.046, -.235, 1), (.040, -.228, .8)], BRASS, reg=PLASTER, n=14)
    return mb
def coil_plate(mb, x, z, r, cols, kind=0):
    """Piatto di paglia a spirale, con il disegno intrecciato; guarda verso -Y."""
    n, m = 32, 7; Z = lambda t: .018+.055*t**2.2
    with put(mb, x, 0, z, 0, 90):
        for i in range(n):
            for j in range(m):
                c = cols[0]; a = i % 8
                if kind == 0 and abs(a-3.5) < .5+max(0, 5-j)*.8 and j > 1: c = cols[1]                      # raggi di sole
                elif kind == 1 and j in (2, 4, 6): c = cols[1 if (i//2+j//2) % 2 else 2]
                elif kind == 2 and (i//2+j) % 4 < 2: c = cols[1]                                             # girandola
                if j == 0: c = cols[2]
                with tint(mb, c):
                    for h_ in (0, 1): t0, t1 = (j+.5*h_)/m, (j+.5*h_+.5)/m; e = lambda t, b, up: (r*t*math.cos(6.2832*b/n), r*t*math.sin(6.2832*b/n), Z(t)+up); u0, u1 = (.0, .008) if h_ == 0 else (.008, .0); mb.add([e(t0, i, u0), e(t1, i, u1), e(t1, i+1, u1), e(t0, i+1, u0)], [(0, 1, 2, 3)], [uv(PLASTER, .3+.01*i, .3+.04*j)]*4, [.80 if h_ else .95, 1., 1., .95 if h_ == 0 else .80], smooth=False)
        tube(mb, [(r*1.01*math.cos(6.2832*i/n), r*1.01*math.sin(6.2832*i/n), Z(1)) for i in range(n+1)], .012, col=cols[1], n=6, reg=PLASTER, k=1)
def p_coil_plates(R):
    """Sette piatti di paglia della casa, uno per ogni inverno passato a intrecciare."""
    mb = MB(); T_ = '#DDB96E'
    for x, z, r, c, k in ((0, .02, .30, (T_, '#A8342A', '#24467A'), 0), (-.50, .14, .20, (T_, '#24467A', '#A8342A'), 2), (.48, .20, .21, (T_, '#D8782C', '#7E2436'), 1), (-.44, -.29, .19, (T_, '#A8342A', '#24467A'), 1), (.45, -.24, .19, ('#C99A4E', '#7E2436', '#E8D2A0'), 0), (.02, .47, .15, (T_, '#24467A', '#D8782C'), 2), (.02, -.46, .15, ('#C99A4E', '#D8782C', '#24467A'), 0)): coil_plate(mb, x, z, r, c, k)
    return mb
@enrich('house_stepped')
def _(rm, R, F):
    X, Y = 4.34, 3.64
    place_at(rm, p_step_weaving(R), 2.0, -Y+.09, 180, 2.95, 'WallFront', False); place_at(rm, p_step_weaving(R, .92, 1.65, ('#24467A', '#E8D2A0', '#7E2436', '#D08A2C', '#A8342A'), 21), -.20, Y-.08, 0, 4.25, 'WallBack', False)
    place_at(rm, p_coil_plates(R), -X+.05, .30, 90, 3.42, 'WallLeft', False); place_at(rm, p_caravan_saddle(R), X-.80, -2.78, 82)
    m = p_star_lanterns(R); m.hung = True; place_at(rm, m, .55, -1.75, 0, 4.78, 'Ceiling', False); warm_at(rm, .55, -1.65, 2.55, '#FFB45E', 1.5, 4.6, True)
    [place_at(rm, carpet_roll(R, L_, .10, c), x, y, a) for x, y, L_, c, a in ((X-.30, -1.62, 1.15, '#24467A', 0), (X-.24, -1.86, .98, '#C4602E', 40))]
    place_at(rm, zig_jar(R, .80, .27, '#7E2436'), 3.75, 3.05); place_at(rm, zig_jar(R, .62, .23, '#C4602E', '#24467A'), 3.15, 3.20); place_at(rm, zig_jar(R, .72, .25, '#24467A'), 1.95, 3.10); warm_at(rm, 2.6, 2.1, 1.05, '#FFC27A', .7, 2.6)
    x, y = grown_xy(rm, .05, 1.75); rm.put(p_rug_round(R, .55, ('#A8342A', '#E8D2A0', '#24467A', '#D08A2C')), x, y, 0, 1.334, 'Base', False)
# ---------- casa a punta: la culla e' pronta, manca solo chi ci dorme
def p_carved_cradle(R, col='#C08A50'):
    """Culla a barchetta appena finita: fianchi intagliati a tralcio, testata col cuore, archi del velo, uccellino sul bordo."""
    mb = MB(); L = .98; dk = '#8A5630'; W = lambda z: .20+.10*(z-.17)/.36
    for sx, H in ((-1, .86), (1, .60)):
        x = sx*L/2; P = [(-W(.17), .17), (W(.17), .17), (W(.50), .50), (W(.50)*.92, H-.12), (.13, H-.03), (0, H), (-.13, H-.03), (-W(.50)*.92, H-.12), (-W(.50), .50)]
        with put(mb, x, 0, 0, 90): cut_shape(mb, P, -.018, .036, col); [tube(mb, [(p[0], y, p[1]) for p in P+P[:1]], .015, col=dk, n=7, reg=W_PAINT[1], k=1) for y in (-.018, .018)]
        s_ = sx; z = H-.24; y0 = x+s_*.024                                                            # cuore e foglie, sul lato esterno
        H_ = [(.062*math.sin(t)**3*1.35, .050*(1.1*math.cos(t)-.42*math.cos(2*t)-.17*math.cos(3*t)-.07*math.cos(4*t))*1.35) for t in (6.2832*i/20 for i in range(21))]; tube(mb, [(y0, a, z+b_) for a, b_ in H_], .011, col='#A8432F', n=6, reg=PLASTER, k=1)
        T = [(.33*math.sin(t), .36-.36*math.cos(t)+.022) for t in (lerp(-1.02, 1.02, i/14) for i in range(15))]; [seg(mb, R, (x-sx*.06, a[0], a[1]), (x-sx*.06, b_[0], b_[1]), (.042, .050), dk, .012) for a, b_ in zip(T, T[1:])]; box(mb, R, (x-sx*.06, 0, .11), (.042, .20, .14), dk, 2, bev=.010)
    for sy in (-1, 1):
        for i in range(3): z0 = .18+.112*i; box(mb, R, (0, sy*(W(z0+.056)+.004), z0+.056), (L-.02, .022, .108), (col, '#CC9860', col)[i], 0, Matrix.Rotation(-sy*.27, 4, 'X'), .006)
        seg(mb, R, (-L/2+.02, sy*W(.53), .525), (L/2-.02, sy*W(.53), .525), (.046, .040), dk, .014); y = lambda z: sy*(W(z)+.020)
        P = [(lerp(-.40, .40, i/20), .33+.040*math.sin(i*.95)) for i in range(21)]; tube(mb, [(a, y(b_), b_) for a, b_ in P], .009, col='#4E7A4A', n=6, reg=PLASTER, k=1)
        for i in range(1, 20, 2): a, b_ = P[i]; s_ = 1 if (i//2) % 2 else -1; soft(mb, (a+.018, y(b_+s_*.045), b_+s_*.045-.020), (.060, .014, .034), '#5E8E4E', 2, 0, 9, 6); (i % 4 == 1) and soft(mb, (a-.020, y(b_-s_*.040), b_-s_*.040-.016), (.032, .016, .032), ('#C9583E', '#D9A23A')[(i//4) % 2], 2, 0, 9, 6)
    soft(mb, (0, 0, .23), (L-.08, .44, .16), '#EFE4CC', 5, .03, 22, 8); cushion(mb, (-.31, 0, .39), .26, '#F2E8D2', -62, 90, .09)
    f = lambda u, v: Vector((lerp(-.12, .44, u), .245*math.sin((v-.5)*2.9), .405+.035*math.cos((v-.5)*3.0)+.010*math.sin(u*17)*math.sin(v*15)-.03*u)); C_ = ('#4674A0', '#E6D6B0', '#C9704A', '#E6D6B0', '#6E8E5A'); [sheet_cell(mb, f, i/9, (i+1)/9, j/8, (j+1)/8, C_[(i*2+j*3) % 5], .004) for i in range(9) for j in range(8)]; tube(mb, [f(0, i/12)+Vector((-.01, 0, .008)) for i in range(13)], .016, col='#F2E8D2', n=7, reg=PLASTER, k=1)
    for x, k in ((-.46, 0), (-.30, 1), (-.14, 2)): tube(mb, [(x+.03*k, .29*math.cos(t), .52+(.46-.03*k)*math.sin(t)) for t in (math.pi*i/10 for i in range(11))], .010, col='#CC9860', n=7, reg=W_PAINT[1], k=2)
    for a in (.9, 1.571, 2.24): tube(mb, [(x+.03*k, .29*math.cos(a), .52+(.46-.03*k)*math.sin(a)+.008) for x, k in ((-.46, 0), (-.30, 1), (-.14, 2))], .008, col=dk, n=6, reg=W_PAINT[1], k=2)
    wood_bird(mb, R, (L/2, 0, .655), .55, 200, '#D9A23A', .15); return mb
def p_pole_lathe(R):
    """Tornio a pertica: la corda gira attorno al pezzo, il pedale tira, la pertica lo rimanda su. Sul banco una gamba tornita a meta'."""
    mb = MB(); w = '#8A5A34'; w2 = '#A87444'; ax_ = .98
    for sx in (-1, 1): box(mb, R, (sx*.62, 0, .39), (.11, .15, .78), w, 2, bev=.016); box(mb, R, (sx*.62, 0, .04), (.13, .60, .08), w, 1, bev=.016); [seg(mb, R, (sx*.62, sy*.25, .07), (sx*.62, sy*.06, .42), (.05, .05), w, .010) for sy in (-1, 1)]
    [box(mb, R, (0, sy*.075, .76), (1.46, .065, .12), w2, 0, bev=.014) for sy in (-1, 1)]
    for x in (-.42, .44): box(mb, R, (x, 0, .92), (.12, .14, .42), w2, 2, bev=.018); box(mb, R, (x, 0, .60), (.05, .25, .05), '#D0A060', 1, bev=.006); s_ = 1 if x < 0 else -1; rod(mb, (x+s_*.06, 0, ax_), (x+s_*.11, 0, ax_), .014, IRONC, .003)
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((-.31, 0, ax_)) @ Matrix.Rotation(math.pi/2, 4, 'Y')          # la gamba in lavorazione, lungo x
    turn(mb, [(0, 0, .6), (.030, 0, .8), (.034, .03, 1), (.022, .06, .8), (.044, .10, 1), (.046, .13, 1), (.024, .17, .8), (.030, .20, 1), (.036, .28, 1), (.026, .35, .85), (.040, .37, 1), (.040, .40, .9)], '#E2BC84', reg=W_PAINT[1], n=20, sm=1); mb.M = o; box(mb, R, (.200, 0, ax_), (.24, .078, .078), '#CFA067', 0, Matrix.Rotation(.4, 4, 'X'), .010)
    [ring_rod(mb, (-.055+.014*i, 0, ax_), .037, .006, ROPE, 14, 'x') for i in range(3)]; tube(mb, [(-.055, -.036, ax_), (-.05, -.06, .55), (-.03, -.10, .10)], .006, col=ROPE, n=5, reg=PLASTER, k=3)
    box(mb, R, (.06, -.13, .88), (.62, .035, .10), w, 0, bev=.010); [box(mb, R, (x, -.10, .80), (.04, .10, .06), w, 1, bev=.006) for x in (-.18, .30)]; seg(mb, R, (.10, -.30, .955), (.00, -.05, .985), (.030, .010), STEEL, .002); rod(mb, (.10, -.30, .955), (.19, -.52, .930), .017, '#6E4630', .020, 12, W_PAINT[1])
    box(mb, R, (-.03, -.18, .08), (.11, .62, .030), w2, 1, Matrix.Rotation(-.10, 4, 'X'), .008); rod(mb, (-.16, .13, .055), (.10, .13, .055), .016, w, reg=W_PAINT[1])
    seg(mb, R, (-.74, .30, 0), (-.74, .30, 1.98), (.10, .10), w, .016); seg(mb, R, (-.74, .30, .50), (-.62, .03, .50), (.06, .06), w, .010); seg(mb, R, (-.74, .30, .02), (-.35, .30, .02), (.08, .05), w, .010); seg(mb, R, (-.70, .30, .48), (-.40, .30, .04), (.05, .05), w, .010); lash(mb, (-.74, .30, 1.88), .075, (0, 0, 1), 6, .012)
    tube(mb, [(-1.0, .40, 1.86), (-.74, .30, 1.94), (-.40, .16, 1.985), (-.055, .036, 1.90)], .026, .012, '#C99A62', 8, W_PAINT[1]); tube(mb, [(-.055, .036, 1.895), (-.055, .038, 1.45), (-.055, .036, ax_)], .006, col=ROPE, n=5, reg=PLASTER, k=1); lash(mb, (-.055, .036, 1.90), .016, (1, 0, 0), 3, .006)
    m = p_basket(R, .19, .24)                                                                     # le gambe gia' finite
    for i, (a, t) in enumerate(((.4, .10), (1.9, .12), (3.3, .09), (4.8, .13))): p = Vector((.07*math.cos(a), .07*math.sin(a), .05)); d = Vector((t*math.cos(a), t*math.sin(a), .55)).normalized(); [rod(m, p+d*z0, p+d*z1, r0, ('#E2BC84', '#D0A060')[i % 2], r1, 12, W_PAINT[1]) for z0, z1, r0, r1 in ((0, .30, .018, .024), (.30, .34, .036, .036), (.34, .48, .022, .030), (.48, .53, .034, .020))]
    merge(mb, m, .48, -.34, 0); shavings(mb, R, .02, -.42, 0, 1.1, .7, 60, '#E6C08A'); return mb
def p_lean_planks(R, w=1.0):
    """Tavole scelte per il prossimo lavoro, appoggiate alla parete: ognuna di un legno diverso, corteccia sul bordo, segno di gesso."""
    mb = MB(); x = -w/2; C_ = ('#D0A266', '#8E5230', '#B98A54', '#6E4430', '#DDB880', '#A06A3C'); i = 0
    while x < w/2-.08:
        q = R.uniform(.14, .22); H = R.uniform(1.45, 2.05); y = R.uniform(.26, .40); xm = x+q/2; c = C_[i % 6]; seg(mb, R, (xm, -y, 0), (xm+R.uniform(-.02, .02), -.035, H), (q-.012, .036), c, .008); n = Vector((0, -H, -(y-.035))).normalized()
        if i % 2 == 0: a, b_ = Vector((x+.004, -y, .01)), Vector((x+.004, -.035, H-.01)); tube(mb, [a.lerp(b_, k/7)+Vector((R.uniform(-.008, .004), 0, 0)) for k in range(8)], .017, col='#5A4030', n=6, reg=PLASTER, k=2)
        t = R.uniform(.62, .80); p = Vector((xm, lerp(-y, -.035, t), H*t))+n*.021; [seg(mb, R, tuple(p+Vector((-.035, 0, s_*.03))), tuple(p+Vector((.035, 0, -s_*.03))), (.004, .008), '#EFE8D6', .001) for s_ in ((-1, 1) if i % 3 else (1,))]; x += q; i += 1
    for k, (l_, c) in enumerate(((.62, '#C99A62'), (.50, '#8E5230'), (.56, '#DDB880'))): box(mb, R, (.62-.05*k, -.62+.05*(k % 2), .035+.062*k), (l_, .15, .056), c, 0, Matrix.Rotation((.10, -.16, .05)[k], 4, 'Z'), .010)
    return mb
def p_star_blanket(R, w=1.35, h=1.0):
    """Coperta della nonna messa a prendere il caldo su una stanga: grande stella a otto punte, blu, ocra e ruggine."""
    mb = MB(); n, m = 27, 20; f = lambda u, v: Vector(((u-.5)*w, -.070-.010*math.sin(v*7), .012-h*v)); C_ = ('#D9A23A', '#B8502E', '#E4D2A6', '#3E6A96', '#E4D2A6', '#B8502E')
    def col(i, j):
        x, y = abs(i-n//2), abs(j-m/2+.5); e = min(i, n-1-i, j, m-1-j)
        if e == 0: return '#B8502E'
        if e == 1: return '#E4D2A6'
        d = max(x, y)+.5*min(x, y); return C_[int(d/1.5)] if d < 7.5 and (min(x, y) < 2.2 or abs(x-y) < 1.6) else ('#2E4E76', '#34568E')[(i//3+j//3) % 2]
    [sheet_cell(mb, f, i/n, (i+1)/n, j/m, (j+1)/m, col(i, j), .004) for i in range(n) for j in range(m)]; rod(mb, (-w/2-.14, -.070, 0), (w/2+.14, -.070, 0), .024, '#A8764A', reg=W_PAINT[1]); [lash(mb, (s_*(w/2+.07), -.070, 0), .030, (1, 0, 0), 4, .009) for s_ in (-1, 1)]; [rod(mb, (s_*(w/2+.07), -.06, .02), (s_*(w/2+.07), .02, .10), .010, ROPE, n=6) for s_ in (-1, 1)]; return mb
@enrich('house_aframe')
def _(rm, R, F):
    relight(rm, 1.35); Y = 4.27
    place_at(rm, p_carved_cradle(R), -.62, 2.05, 14); place_at(rm, p_rocking_chair(R, '#4674A0'), -2.02, 1.58, 78); place_at(rm, p_pole_lathe(R), 2.42, 2.55, -90)
    place_at(rm, p_lean_planks(R), 1.95, -Y+.08, 180); place_at(rm, p_tool_wall(R, 1.15, 1, 3), -1.75, -Y+.08, 180, .45, 'WallFront', False); place_at(rm, p_star_blanket(R), -2.20, -1.05, 90, 3.42, 'WallLeft', False)
    warm_at(rm, 1.5, 2.6, 1.75, '#FFC27A', 2.2, 4.4); warm_at(rm, .6, -.6, 3.0, '#FFC27A', 1.5, 7.); warm_at(rm, 1.4, -3.0, 1.8, '#FFC27A', 1.3, 3.6)
# ---------- casa nella collina: la zucca della fiera
def p_fair_pumpkin(R, r=.44):
    """La zucca della fiera: enorme, seduta sulla sua trapunta sopra una slitta, col nastro da sarto ancora attorno alla vita."""
    mb = MB(); wood = '#8E5C38'
    for sy in (-1, 1): T = [(-.62, .20), (-.56, .07), (-.42, .03), (.30, .03), (.48, .05)]; [seg(mb, R, (a[0]*1.0, sy*.30, a[1]), (b_[0], sy*.30, b_[1]), (.045, .05), '#7A4A2E', .010) for a, b_ in zip(T, T[1:])]; [box(mb, R, (x, sy*.30, .08), (.05, .05, .09), wood, 2, bev=.008) for x in (-.32, .28)]
    [box(mb, R, (-.40+.135*i, 0, .135), (.12, .74, .032), (wood, '#A06A40')[i % 2], 1, bev=.008) for i in range(7)]; tube(mb, [(-.62, -.30, .19), (-.78, -.14, .05), (-.86, .10, .03), (-.76, .24, .06), (-.62, .30, .19)], .013, col=ROPE, n=7, reg=PLASTER)
    C_ = ('#4E8A86', '#EBDDB8', '#C9683E', '#D9A84A'); f = lambda u, v: (lambda x, y, q: Vector((x, y, .158+.05*(1-q)-(.12*(q-1)**.8 if q > 1 else 0)+.010*math.sin(u*23)*math.sin(v*21))))(1.04*(u-.5), .92*(v-.5), max(abs(u-.5), abs(v-.5))*2.45); [sheet_cell(mb, f, i/8, (i+1)/8, j/8, (j+1)/8, C_[(i+2*j) % 4], .005) for i in range(8) for j in range(8)]
    n, m, k = 72, 18, 9; V, cs = [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            a = 6.2832*(i % n)/n; c = abs(math.sin(a*k/2+.3)); q = r*math.sin(ph)**.80*(.86+.14*c**.55); V.append((q*math.cos(a)*1.04, q*math.sin(a), .175+r*.80*(1-math.cos(ph))*(1-.10*(1-c)*math.sin(ph)) - .075*math.exp(-((math.pi-ph)/.42)**2))); cs.append((.50+.50*c**.6)*(.72+.28*min(1, 1.6*j/m)))
    with tint(mb, '#DE7A26'): mb.add(V, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], [uv(PLASTER, .2+.6*(i/(n+1)), .2+.6*j/m) for j in range(m+1) for i in range(n+1)], cs)
    zt = .175+r*1.60-.075; tube(mb, [(0, 0, zt-.02), (.01, 0, zt+.06), (.05, .02, zt+.12), (.12, .03, zt+.14)], .048, .034, '#6E7A3A', 9, PLASTER); [soft(mb, (.055*math.cos(a), .055*math.sin(a), zt-.015), (.10, .05, .035), '#7E8A44', 2, .05, 9, 6) for a in (0, 1.26, 2.5, 3.77, 5.0)]
    tube(mb, [(.04+.05*t*math.cos(t*2.6), -.05-.05*t, zt+.03+.012*t*math.sin(t*2.6)) for t in (i*.35 for i in range(12))], .006, .003, '#7E8A44', 5, PLASTER)
    for a, L in ((2.6, .24), (4.4, .19)): e = Vector((math.cos(a), math.sin(a), 0)); c_ = e*.17+Vector((0, 0, zt+.045)); o = getattr(mb, 't', None); s_ = Vector((-e.y, e.x, 0)); P = [c_+e*L*(.62*math.cos(t)*(1+.14*math.cos(5*t)))+s_*L*(.62*math.sin(t)*(1+.14*math.cos(5*t)))-Vector((0, 0, .10*max(0, math.cos(t)))) for t in (6.2832*i/20 for i in range(20))]; _leaf = tint(mb, '#5E8A3C'); _leaf.__enter__(); mb.add([c_+Vector((0, 0, .02))]+P, [(0, 1+i, 1+(i+1) % 20) for i in range(20)], [uv(PLASTER, .4, .4)]*21, [1.05]+[.82]*20, mat=1, smooth=False); _leaf.__exit__(None, None, None)
    zc = .175+r*.80; rr = lambda a: r*1.012*(1.0)                                                 # nastro da sarto, coi segni
    B = lambda a, z: (rr(a)*math.cos(a)*1.045, rr(a)*math.sin(a)*1.005, z); w_ = 40
    with tint(mb, '#F0E4C0'): [mb.add([B(6.2832*i/w_, zc-.018), B(6.2832*(i+1)/w_, zc-.018), B(6.2832*(i+1)/w_, zc+.018), B(6.2832*i/w_, zc+.018)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1.]*4, mat=1) for i in range(w_)]
    [rod(mb, tuple(Vector(B(6.2832*i/w_, zc-.018))*1.0+Vector((.002*math.cos(6.2832*i/w_), .002*math.sin(6.2832*i/w_), 0))), tuple(Vector(B(6.2832*i/w_, zc+(.012 if i % 5 == 0 else -.004)))+Vector((.002*math.cos(6.2832*i/w_), .002*math.sin(6.2832*i/w_), 0))), .0028, '#8E3A2A', n=4) for i in range(w_)]
    P = [Vector(B(-1.35, zc))+Vector((.0, -.006, 0)), Vector((.13, -.50, zc-.14)), Vector((.17, -.52, .22)), Vector((.24, -.56, .19)), Vector((.36, -.60, .18))]; tube(mb, P[:3], .012, col='#F0E4C0', n=5, reg=PLASTER); return mb
def p_arch_dresser(R, w=1.06, H=1.74, d=.38, col='#5E7E5A'):
    """Credenza ad arco dipinta di verde salvia, curva in cima come la casa: piatti in piedi, miele, tazze ai ganci, foglie intagliate sulle ante."""
    mb = MB(); cr = '#EADCB4'; tr = '#A8764A'; zb = .72; zs = H-w/2*.62; A = lambda t, k=1.: (w/2*k*math.cos(t), zs+(H-zs)*k*math.sin(t))
    P = [(-w/2+.02, .06), (w/2-.02, .06)]+[A(math.pi*i/16, .97) for i in range(17)]; cut_shape(mb, P, -.030, .026, cr)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.025), -d/2, zb/2), (.05, d, zb), col, 2, bev=.012); box(mb, R, (sx*(w/2-.022), -.125, (zb+zs)/2), (.044, .25, zs-zb+.02), col, 2, bev=.010); soft(mb, (sx*(w/2-.07), -d+.07, 0), (.10, .10, .07), tr, 2.4, 0, 12, 7)
    [seg(mb, R, (a[0], -.125, a[1]), (b_[0], -.125, b_[1]), (.25, .044), col, .008) for a, b_ in ((A(math.pi*i/14, .98), A(math.pi*(i+1)/14, .98)) for i in range(14))]; tube(mb, [(A(math.pi*i/20, 1.0)[0], -.252, A(math.pi*i/20, 1.0)[1]) for i in range(21)], .020, col=tr, n=8, reg=W_PAINT[1], k=1)
    box(mb, R, (0, -d/2, zb), (w+.06, d+.05, .05), tr, 0, bev=.016); box(mb, R, (0, -d/2, .09), (w-.04, d-.03, .05), col, 0, bev=.010); box(mb, R, (0, -d+.03, .10), (w-.03, .03, .10), tr, 0, bev=.010)
    box(mb, R, (0, -d+.030, .415), (.070, .030, .56), col, 2, bev=.006)
    for sx in (-1, 1):
        x = sx*(w/4-.012); box(mb, R, (x, -d+.022, .415), (w/2-.075, .034, .53), col, 2, bev=.014); [box(mb, R, (x, -d+.002, .415+q), (w/2-.10, .014, .022), tuple_hex(col, 1.22), 0, bev=.005) for q in (-.235, .235)]; [box(mb, R, (x+q, -d+.002, .415), (.022, .014, .48), tuple_hex(col, 1.22), 2, bev=.005) for q in (-w/4+.063, w/4-.063)]
        tube(mb, [(x, -d+.002, .24), (x+sx*.015, -d+.001, .38), (x-sx*.01, -d+.001, .56)], .008, col='#D9A84A', n=6, reg=PLASTER); [soft(mb, (x+q*.045, -d+.002, .27+.055*i-.018), (.075, .014, .042), '#E6D49A', 2, 0, 10, 6) for i in range(5) for q in (-1, 1)]; soft(mb, (x, -d, .565), (.05, .018, .05), '#C9683E', 2, 0, 10, 7); soft(mb, (sx*.045, -d-.012, .43), (.038, .04, .038), BRASS, 2, 0, 11, 7)
    for z in (1.07, 1.40): b_ = w/2*(1 if z < zs else math.sqrt(max(.05, 1-((z-zs)/(H-zs))**2))); box(mb, R, (0, -.125, z), (2*b_-.07, .24, .028), tr, 0, bev=.008); z < 1.2 and box(mb, R, (0, -.225, z+.055), (2*b_-.08, .012, .014), tr, 0, bev=.003)
    for i, (c, a) in enumerate((('#4E8A86', '#EADCB4'), ('#EADCB4', '#C9683E'), ('#D9A84A', '#8E3A2A'), ('#EADCB4', '#4E8A86'))):
        x = -.36+.24*i
        with put(mb, x, -.060, 1.205, 0, 78): turn(mb, [(0, 0, .7), (.06, .002, .8), (.105, .016, 1), (.112, .020, 1.05), (.104, .023, .9), (.066, .010, .9), (.060, .009, .8), (0, .009, .95)], c, reg=PLASTER, n=26); turn(mb, [(.082, .0165, 1), (.092, .0205, 1)][::-1], a, reg=PLASTER, n=26); turn(mb, [(0, .0112, 1), (.028, .0112, 1)][::-1], a, reg=PLASTER, n=14)
    for i, x in enumerate((-.40, -.27, .29, .40)): c = ('#D98E22', '#E2A636', '#C4741C', '#D98E22')[i]; o = getattr(mb, 'cls', None); mb.cls = GLAZE; turn(mb, [(0, 0, .6), (.046, 0, .8), (.054, .02, 1), (.054, .11, 1.1), (.040, .13, 1), (.040, .142, 1)], c, (x, -.13, zb+.026), PLASTER, 18); mb.cls = o; soft(mb, (x, -.13, zb+.160), (.105, .105, .035), ('#A8432F', '#EADCB4', '#4E8A86', '#EADCB4')[i], 3, .06, 14, 6); ring_rod(mb, (x, -.13, zb+.158), .043, .004, ROPE, 14)
    loaf(mb, R, .02, -.18, zb+.026, .26, 12); [bowl(mb, x, -.13, 1.415, .085, c) for x, c in ((-.18, '#C9683E'), (.02, '#4E8A86'))]; jar(mb, .20, -.13, 1.415, '#8E5A3A', .15, .055)
    for i, c in enumerate(('#C9683E', '#EADCB4', '#4E8A86', '#D9A84A', '#8E3A2A')): x = -.36+.18*i; ring_rod(mb, (x, -.16, 1.035), .016, .004, IRONC, 10, 'x'); hooked_mug(mb, x, -.16, .985, c)
    return mb
def hooked_mug(mb, x, y, z, c, s=.85, rz=90):
    """Tazza appesa per il manico (il manico in alto, la bocca di lato)."""
    with put(mb, x, y, z, rz, 0, -90): turn(mb, [(0, .003, .5), (.036*s, 0, .7), (.045*s, .030*s, .95), (.046*s, .098*s, 1.05), (.041*s, .100*s, .95), (.037*s, .030*s, .4), (0, .024*s, .35)], c, reg=PLASTER, n=18, sm=1); turn(mb, [(.0462*s, .046*s, 1), (.0475*s, .052*s, 1), (.0465*s, .058*s, 1)], '#EFE3C6', reg=PLASTER, n=18); tube(mb, [(.043*s, 0, .084*s), (.068*s, 0, .086*s), (.079*s, 0, .062*s), (.068*s, 0, .038*s), (.043*s, 0, .032*s)], .0075*s, col=c, n=6, reg=PLASTER)
def p_root_ledge(R, w=1.15):
    """Mensola retta da una radice viva: vasetti di semi, una lanternina, l'edera che ha trovato la strada da sola."""
    mb = MB(); box(mb, R, (0, -.115, 0), (w, .22, .040), '#A8764A', 0, bev=.016); root(mb, R, [(-w*.62, -.02, -.10), (-w*.40, -.10, -.11), (-w*.12, -.14, -.065), (w*.18, -.12, -.09), (w*.42, -.09, -.06), (w*.60, -.02, -.20)], .042, .026, '#7A4E34', 0); [root(mb, R, [(x, -.12, -.07), (x+a*.5, -.08, -.18), (x+a, -.03, -.34)], .026, .010, '#6E4630', 0) for x, a in ((-w*.30, -.10), (w*.22, .12), (-w*.02, .05))]
    for i, (x, c, h, r_) in enumerate(((-.48, '#C9683E', .15, .055), (-.35, '#4E8A86', .12, .05), (-.08, '#D9A84A', .17, .06), (.07, '#8E5A3A', .13, .05))): jar(mb, x, -.12, .022, c, h, r_, .75); soft(mb, (x, -.12, .022+h-.01), (r_*1.8, r_*1.8, .03), '#EADCB4', 3, .05, 12, 6)
    plant(mb, R, .40, -.12, .020, .55); [book(mb, R, -.215, -.115, .022+.036*i, c, (.15, .19, .034), 80+9*i) for i, c in enumerate(('#A8432F', '#4E8A86'))]
    for x0, L in ((.44, .62), (.33, .44), (.50, .34)):
        P = [Vector((x0+.05*math.sin(t*5+x0*9), -.235-.012*math.sin(t*7), .06-L*t)) for t in (i/8 for i in range(9))]; tube(mb, [(x0, -.12, .15), (x0, -.21, .13)]+P, .006, .003, '#5E7A3A', 5, PLASTER, 2); [leaf(mb, R, p+Vector((0, -.004, 0)), R.uniform(.05, .08), ('#5E8A3C', '#7A9E4A', '#4A7434')) for p in P for _ in range(4)]
    return mb
@enrich('house_hill')
def _(rm, R, F):
    X, Y = 4.94, 3.315
    def hill(p, deg, inset, z=0., rz=0, solid=True, wall=False): t = math.radians(deg); n = Vector((math.cos(t)/X, math.sin(t)/Y, 0)).normalized(); q = Vector((X*math.cos(t), Y*math.sin(t), 0))-n*inset; place_at(rm, p, q.x, q.y, math.degrees(math.atan2(n.y, n.x))-90+rz, z, side(deg) if wall else 'Base', solid); return q
    hill(p_arch_dresser(R), 236, .20); q = hill(p_fair_pumpkin(R), 319, .66, rz=0); warm_at(rm, q.x-.2, q.y+.3, 1.5, '#FFC27A', 1.0, 2.8); hill(p_root_ledge(R), 284, .14, 1.52, 0, False, True)
    place_at(rm, p_swing(R, 3.0), -1.55, -1.30, 24, 3.12, 'Ceiling');
    place_at(rm, p_rug_round(R, .52, ('#4E8A86', '#EADCB4', '#C9683E', '#D9A84A')), -1.62, .30, 0, .005, 'Base', False)
# ---------- sala della locanda: i musici tornano dopo cena
def p_minstrel_stage(R, w=2.05, d=.98, h=.17):
    """Il palchetto dei musici, a mezza luna: liuto lasciato sulla sedia, tamburo, cappello con le monete, tre lumi alla ribalta."""
    mb = MB(); n = 16; E = lambda x: d*(max(0, 1-abs(2*x/w)**2.4))**(1/2.4)
    for i in range(n): x = -w/2+w*(i+.5)/n; L = max(.12, E(abs(x)+w/n*.42)); box(mb, R, (x, -L/2, h-.018), (w/n-.005, L, .036), R.choice(('#A87042', '#B57E4C', '#9A6438', '#AC7646')), 1, bev=.006)
    Q = [(w/2*math.copysign(abs(math.cos(t))**(1/1.2), math.cos(t)), -d*abs(math.sin(t))**(1/1.2)) for t in (math.pi*i/36 for i in range(37))]; L_ = [Vector((x, y-.004, 0)) for x, y in Q]
    for a, b_ in zip(L_, L_[1:]):
        if (b_-a).length > .004: seg(mb, R, tuple(a+Vector((0, 0, h-.028))), tuple(b_+Vector((0, 0, h-.028))), (.045, .050), '#6E4228', .010); seg(mb, R, tuple(a*.975+Vector((0, 0, .062))), tuple(b_*.975+Vector((0, 0, .062))), (.028, .125), '#7A3A4E', .004)
    for i in range(3, 34, 2): a = L_[i]*.985; k = (i//2) % 3; e = Vector((a.x/(w/2)**2, a.y/d**2, 0)).normalized(); soft(mb, tuple(a+e*.010+Vector((0, 0, .045))), (.050, .050, .050), ('#D9A84A', '#E8D8B0', '#4E7E86')[k], 1.4, 0, 9, 6)
    merge(mb, p_rug_round(R, .40, ('#7A3A4E', '#D9A84A', '#E8D8B0', '#4E7E86')), -.10, -.40, h+.002); merge(mb, p_chair(R, '#7A4A2E', '#4E7E86'), -.12, -.36, h, 6)
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((-.09, -.37, h+1.20)) @ Matrix.Rotation(math.radians(16), 4, 'X') @ Matrix.Rotation(.16, 4, 'Y'); merge(mb, p_lute(R, 1.10)); mb.M = o
    merge(mb, p_floor_drum(R, .22, .36, '#A8432F', '#9A6A46'), -.66, -.30, h, 20); merge(mb, p_stool(R, .17, .42, '#8E5C36', '#A8432F'), .46, -.32, h, 30); fx = MB()          # flauto e tamburello sullo sgabello
    rod(fx, (-.15, -.03, .015), (.17, .05, .015), .013, '#D9BC74', .012, 12, W_PAINT[1]); [soft(fx, (-.05+.035*i, -.005+.009*i, .026), (.009, .009, .004), '#2A1E16', 2, 0, 7, 4) for i in range(5)]; [rod(fx, tuple(Vector((-.15, -.03, .015)).lerp(Vector((.17, .05, .015)), t)), tuple(Vector((-.15, -.03, .015)).lerp(Vector((.17, .05, .015)), t+.03)), .0155, '#A8432F', n=12) for t in (.10, .90)]; merge(mb, fx, .46, -.32, h+.47)
    with put(mb, .74, -.23, h+.17, 0, 72): turn(mb, [(.135, -.03, .7), (.150, -.03, 1), (.150, .03, 1), (.140, .034, 1), (0, .030, .95)], '#C99A5A', reg=W_PAINT[1], n=30); turn(mb, [(.137, .0345, 1), (0, .0325, 1)][::-1], '#EFE0C0', reg=PLASTER, n=30); [rod(mb, (.150*math.cos(a), .150*math.sin(a), -.008), (.150*math.cos(a), .150*math.sin(a), .008), .024, BRASS, n=10) for a in (6.2832*i/8 for i in range(8))]
    with put(mb, .20, -.72, h, 25): turn(mb, [(0, .004, .5), (.085, .004, .7), (.100, .04, .9), (.108, .12, 1), (.200, .135, 1), (.205, .143, 1.05), (.105, .130, .7), (.090, .05, .4), (0, .035, .35)], '#4E5E3A', reg=PLASTER, n=28, wob=.03); ring_rod(mb, (0, 0, .105), .110, .009, '#C9973E', 26); [turn(mb, [(0, 0, .8), (.014, 0, .8), (.014, .004, 1), (0, .0042, .95)], R.choice((BRASS, COPPER, BRASS)), (R.gauss(0, .032), R.gauss(0, .032), .040+.003*i), PLASTER, 12) for i in range(12)]; tube(mb, [(.10, .02, .11), (.17, .06, .20), (.22, .10, .33)], .010, .003, '#C9583E', 6, PLASTER)
    coins(mb, R, .43, -.70, h, 2); sheets(mb, R, -.44, -.62, h, 3)
    for x, y in ((-.72, -.62), (.0, -.89), (.72, -.62)):                                            # lumi di ribalta: candela con lo schermo d'ottone verso la sala
        a = math.atan2(y*1.6, x)
        with put(mb, x, y, h, math.degrees(a)+90): turn(mb, [(0, 0, .7), (.055, 0, .9), (.060, .012, 1), (.050, .016, .9), (0, .014, .8)], BRASS, reg=PLASTER, n=18); stub(mb, R, 0, .008, .015, .065, .015); both = lambda u, v: Vector((.056*math.sin((u-.5)*2.6), -.056*math.cos((u-.5)*2.6), .012+.115*v*(1-.35*abs(2*u-1)**2.2))); tn = tint(mb, BRASS); tn.__enter__(); both_sheet(mb, both, 10, 4, .002); tn.__exit__(None, None, None)
    return mb
def p_regulars_mugs(R, w=1.22):
    """Le tazze di chi viene ogni sera, ognuna al suo gancio. Uno resta vuoto da un anno, col nastro scuro: la tazza sta sotto, accanto a un lume."""
    mb = MB(); H = .74; P = [(-w/2, -H/2), (w/2, -H/2), (w/2, H/2-.10), (w*.33, H/2-.06), (w*.16, H/2+.05), (0, H/2+.08), (-w*.16, H/2+.05), (-w*.33, H/2-.06), (-w/2, H/2-.10)]; cut_shape(mb, P, -.045, .040, '#3E5E52'); tube(mb, [(x, -.046, z) for x, z in P+P[:1]], .016, col='#A8764A', n=7, reg=W_PAINT[1], k=1)
    [tube(mb, [(s_*(.02+.16*t), -.050, H/2-.035+.03*math.sin(t*3.1)-.05*t) for t in (i/8 for i in range(9))], .007, col='#D9A84A', n=5, reg=PLASTER, k=1) for s_ in (-1, 1)]; [soft(mb, (s_*(.05+.045*i), -.050, H/2-.030+.012*(i % 2)), (.040, .014, .026), '#7E9E5A', 2, 0, 9, 6) for s_ in (-1, 1) for i in range(3)]; soft(mb, (0, -.050, H/2-.020), (.055, .018, .055), '#C9683E', 2, 0, 11, 7)
    C_ = ('#A8432F', '#D9A84A', '#5E7F96', '#8E5A3A', '#E0D0A8', '#6E8E5A', None, '#7A3A4E', '#C9683E', '#3F6E7C')
    for i, c in enumerate(C_):
        x, z = -w/2+.13+(w-.26)*(i % 5)/4, .175-.235*(i//5); soft(mb, (x, -.050, z-.022), (.060, .016, .044), '#A8764A', 2.4, 0, 12, 7, W_PAINT[1]); tube(mb, [(x, -.05, z), (x, -.105, z-.012), (x, -.125, z+.015)], .0075, col=BRASS, n=6, reg=PLASTER)
        if c: hooked_mug(mb, x+.055, -.105, z-.085, c, 1.12, 0)
        else:
            [tube(mb, [(x, -.110, z-.005), (x+s_*.055, -.118, z+.030), (x+s_*.062, -.118, z-.012), (x, -.114, z-.010)], .0085, col='#2E2A3A', n=6, reg=PLASTER) for s_ in (-1, 1)]; [tube(mb, [(x, -.112, z-.01), (x+s_*.018, -.112, z-.08), (x+s_*.034, -.108, z-.155)], .0085, .006, '#2E2A3A', 6, PLASTER) for s_ in (-1, 1)]
    box(mb, R, (0, -.095, -H/2-.02), (w+.06, .19, .036), '#A8764A', 0, bev=.010); [curve_seg(mb, R, (x, -.02, -H/2-.16), (x, -.05, -H/2-.05), (x, -.15, -H/2-.04), (.036, .036), '#7A4E30', 4) for x in (-w*.36, w*.36)]
    x = C_.index(None); x = -w/2+.13+(w-.26)*(x % 5)/4; mug(mb, x, -.095, -H/2-.001, '#4A6A8A', 1.15); stub(mb, R, x+.13, -.10, -H/2-.001, .055, .016); [(rod(mb, (x, -.095, -H/2+.05), (x+a, -.095+b_, -H/2+.21), .0028, '#8A8A4A', n=4), soft(mb, (x+a, -.095+b_, -H/2+.195), (.026, .026, .030), c, 2, .1, 7, 5)) for a, b_, c in ((-.035, -.01, '#C9A8C0'), (.01, -.03, '#E0D0E0'), (.04, .015, '#B08AB0'))]; return mb
def p_hop_garland(R, w=2.81, spans=2, sag=.26):
    """Festone di luppolo da trave a trave: tralcio, foglie e coni chiari. Origine sotto la trave, al centro."""
    mb = MB(); s = w/spans
    for k in range(spans):
        x0 = -w/2+s*k; f = lambda t: Vector((x0+s*t, .025*math.sin(t*9+k), -.05-sag*(1-(2*t-1)**2))); tube(mb, [f(i/14) for i in range(15)], .012, col='#7A7A42', n=6, reg=PLASTER, k=1)
        for i in range(int(s*95)): t = R.random(); p = f(t)+Vector((0, R.uniform(-.03, .03), R.uniform(-.03, .02))); leaf(mb, R, p, R.uniform(.075, .125), ('#6E8E42', '#87A44E', '#587A38', '#9AAE5A'))
        for i in range(int(s*13)): t = R.uniform(.04, .96); p = f(t)+Vector((R.uniform(-.02, .02), R.uniform(-.045, .045), -R.uniform(.06, .13))); q = R.uniform(.036, .050); soft(mb, tuple(p), (q, q, q*1.55), R.choice(('#C2C46E', '#B4BC62', '#CEC87E')), 1.8, .10, 8, 7)
    for k in range(spans+1): x = -w/2+s*k; rod(mb, (x, 0, .03), (x, 0, -.055), .008, IRONC, n=6); k in (0, spans) and [rod(mb, (x, 0, -.05), (x+R.uniform(-.03, .03), R.uniform(-.03, .03), -.05-R.uniform(.18, .30)), .006, '#7A7A42', n=5) for _ in range(3)] and [leaf(mb, R, Vector((x+R.uniform(-.04, .04), R.uniform(-.04, .04), -R.uniform(.05, .32))), R.uniform(.07, .11), ('#6E8E42', '#87A44E', '#587A38')) for _ in range(26)]
    return mb
def p_nine_pins(R):
    """Birilli da taverna: vassoio, nove birilli, palo con la palla alla catenella. Una partita lasciata a meta'."""
    mb = MB(); turn(mb, [(0, 0, .6), (.315, 0, .8), (.330, .012, 1), (.330, .048, 1), (.312, .050, .95), (.306, .024, .8), (0, .022, .95)], '#A8713F', reg=W_PAINT[1], n=36); ring_rod(mb, (0, 0, .026), .333, .007, BRASS, 36)
    X_ = [(a, b_) for a in (-1, 0, 1) for b_ in (-1, 0, 1)]; pin = [(0, 0, .6), (.013, 0, .8), (.019, .025, 1), (.017, .045, 1), (.008, .070, .9), (.012, .086, 1), (.009, .098, 1), (0, .101, .9)]
    for i, (a, b_) in enumerate(X_):
        x, y = .05+(a-b_)*.046, -.02+(a+b_)*.046; c = '#D8432F' if (a, b_) == (0, 0) else '#E6D2A4'
        with put(mb, x, y, .023) if i not in (1, 2) else put(mb, x+.05, y-.05*i, .040, 50*i, 90): turn(mb, pin, c, reg=PLASTER, n=12, sm=1); turn(mb, [(.0185, .030, 1), (.0195, .034, 1), (.0185, .038, 1)], '#4E7E86', reg=PLASTER, n=12)
    turn(mb, [(.030, .02, .8), (.026, .04, 1), (.012, .06, 1), (.010, .56, 1), (.022, .58, 1), (.018, .605, 1), (0, .61, 1)], '#7A4A2E', (-.22, .08, 0), W_PAINT[1], 14); chain(mb, [(-.22, .08, .57), (-.235, -.05, .32), (-.20, -.13, .085)], .016, BRASS); soft(mb, (-.19, -.15, .023), (.062, .062, .062), '#8E3A2A', 2, 0, 16, 11, W_PAINT[1]); return mb
def p_tavern_chest(R, w=1.55, d=.50, h=.42):
    """Cassapanca della sala, con le specchiature del bancone, il sedile imbottito e tre cuscini diritti contro il muro."""
    mb = MB(); c = '#7E5232'; box(mb, R, (0, -d/2, h/2-.02), (w-.06, d-.05, h-.06), '#6A422C', 0, bev=.010); box(mb, R, (0, -d/2, h-.025), (w, d, .05), '#8E5C38', 0, bev=.014); box(mb, R, (0, -d+.012, .045), (w-.02, .035, .09), c, 0, bev=.010)
    for i in range(4): box(mb, R, (lerp(-w/2+.06, w/2-.06, i/3), -d+.018, h/2), (.075, .035, h-.09), c, 2, bev=.010)
    for i in range(3): x = lerp(-w/2+.06, w/2-.06, (i+.5)/3); box(mb, R, (x, -d+.022, h/2+.01), ((w-.12)/3-.13, .028, h-.20), ('#9A6A42', '#8E5C38', '#9A6A42')[i], 2, bev=.016); soft(mb, (x, -d+.006, h/2-.015), (.055, .016, .055), BRASS, 2, 0, 11, 7)
    soft(mb, (0, -d/2-.005, h), (w-.07, d-.05, .095), '#7A3A4E', 6, .03, 30, 8); [soft(mb, (x, -d/2-.005, h+.088), (.028, .028, .012), '#D9A84A', 2, 0, 8, 5) for x in (-.48, -.16, .16, .48)]
    [cushion(mb, (x, -.135, h+.085), w_, q, -14, r_, .12) for x, w_, q, r_ in ((-.50, .38, '#C9593A', 6), (-.10, .34, '#4E7E86', -5), (.50, .37, '#D8B26A', -8))]; return mb
@enrich('inn_common')
def _(rm, R, F):
    X, Y = 4.92, 3.84
    place_at(rm, p_minstrel_stage(R), -3.08, -Y+.13, 180); warm_at(rm, -3.05, -2.95, .95, '#FFB968', 1.5, 3.4, True)
    place_at(rm, p_regulars_mugs(R), X-.05, 2.10, -90, 1.80, 'WallRight', False); warm_at(rm, X-.75, 1.75, 1.75, '#FFC27A', .9, 2.4)
    [place_at(rm, p_hop_garland(R), x, y, 0, 3.10, 'Ceiling', False) for x, y in ((2.81, .72), (-2.81, -3.05), (0, -3.05))]
    place_at(rm, p_tavern_chest(R), X-.17, -1.66, -90); rm.put(p_nine_pins(R), 3.65, -2.5, 200, .705, 'Base', False)
    place_at(rm, p_fiddle(R), -1.55, -Y+.05, 180, 2.05, 'WallFront', False); m = MB(); merge(m, p_straw(R, 'ring'), 0, 0, 0); [bunch(m, R, x, -.06, .06, c, .42, .11) for x, c in ((-.30, '#A8894A'), (.30, '#8E7AA0'))]; box(m, R, (0, -.03, .07), (.85, .045, .05), '#7A4E30', 0, bev=.010); place_at(rm, m, 1.72, -Y+.05, 180, 2.05, 'WallFront', False)
FURNITURE.update({'step_weaving': p_step_weaving, 'caravan_saddle': p_caravan_saddle, 'star_lanterns': p_star_lanterns, 'coil_plates': p_coil_plates, 'carved_cradle': p_carved_cradle, 'pole_lathe': p_pole_lathe, 'star_blanket': p_star_blanket, 'lean_planks': p_lean_planks, 'fair_pumpkin': p_fair_pumpkin, 'arch_dresser': p_arch_dresser, 'root_ledge': p_root_ledge, 'minstrel_stage': p_minstrel_stage, 'regulars_mugs': p_regulars_mugs, 'hop_garland': p_hop_garland, 'nine_pins': p_nine_pins, 'tavern_chest': p_tavern_chest})
