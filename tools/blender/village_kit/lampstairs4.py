# ---------- Scrivenhold, la scalinata dei lampionai (tavola estensione 4): rampa con spallette, casa e bottega dei lampionai, file di lanterne,
# rastrelliera, banco delle riparazioni, scale a pioli e barili d'olio. Calcare chiaro, ardesia blu, legno scuro, stendardi rossi con la fiamma.
# Le lanterne hanno solo il vetro acceso (nessuna luce aggiunta).
LST_W, LST_RISE, LST_RUN, LST_N, LST_LAND = 4.0, 3.0, 5.44, 16, 1.2
LST_GLOW, LST_RED, LST_CREAM, LST_WOOD, LST_PL = '#FFC45C', '#A3322C', '#E8D5A8', '#6E4A32', '#D8CBB0'

def lst_lamp(mb, R, x, y, z, s=1., lit=True):
    """Lanternina leggera (scaffali e banco): base, vetro a quattro facce, cappello e anello. Base a z."""
    with put(mb, x, y, z, 45, s=s):
        with tint(mb, KIRON):
            lathe(mb, [(0, 0, .8), (.10, 0, .9), (.10, .035, 1.1), (.07, .045, .8)], IRON, n=4)
            lathe(mb, [(.11, .24, .8), (.12, .265, 1.1), (.03, .34, 1.), (.0, .37, 1.)], IRON, n=4)
        if lit:
            with tint(mb, LST_GLOW): lathe(mb, [(.062, .045, 1.), (.092, .24, 1.1)], FIRE, n=4)
        else:
            with tint(mb, '#7C8AA0'): lathe(mb, [(.062, .045, .8), (.092, .24, 1.1)], PLASTER, n=4)
        if C.lod == 0:
            with tint(mb, KIRON):
                for i in range(4): a = math.pi*i/2; lst_bar(mb, (.066*math.cos(a), .066*math.sin(a), .04), (.096*math.cos(a), .096*math.sin(a), .245), .007)
                lst_bar(mb, (0, 0, .36), (0, 0, .42), .007)

def lst_bar(mb, a, b, r=.01):
    """Ferro sottile a quattro facce, 8 triangoli."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()*r; v = d.cross(u).normalized()*r
    mb.add([p+q for p in (a, b) for q in (u, v, -u, -v)], [(k, (k+1) % 4, 4+(k+1) % 4, 4+k) for k in range(4)], [uv(IRON, .2+.6*(k//4), .5) for k in range(8)], [1.]*8, smooth=False)

def lst_hung(mb, R, x, y, z, drop=.3, s=1.):
    """Lanterna quadrata leggera appesa a una catenella: z = attacco."""
    a0, a1, h = .095*s, .14*s, .28*s; H = .17*s
    with tint(mb, KIRON): lst_bar(mb, (x, y, z-drop), (x, y, z+.02))
    with put(mb, x, y, z-drop-H-h):
        for q in range(4):
            with put(mb, 0, 0, 0, 90*q):
                with tint(mb, LST_GLOW), fired(True): mb.add([(-a0, -a0, 0), (a0, -a0, 0), (a1, -a1, h), (-a1, -a1, h)], [(0, 1, 2, 3)], [uv(LITC, *t) for t in ((.35, .35), (.65, .35), (.6, .6), (.4, .6))], [1., 1., 1.12, 1.12], smooth=False)
                with tint(mb, KIRON):
                    lst_bar(mb, (-a0, -a0, 0), (-a1, -a1, h), .014*s); lst_bar(mb, (-a0, -a0, 0), (a0, -a0, 0), .014*s); lst_bar(mb, (-a1, -a1, h), (a1, -a1, h), .016*s)
                with tint(mb, AROOF): e = a1+.07*s; mb.add([(-e, -e, h), (e, -e, h), (0, 0, h+H)], [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [.9, .9, 1.15], smooth=False)
        with tint(mb, KIRON):
            mb.add([(-a0, -a0, 0), (-a0, a0, 0), (a0, a0, 0), (a0, -a0, 0)], [(0, 1, 2, 3)], [uv(IRON, .3, .5)]*4, [.7]*4, smooth=False)
            e = a1+.07*s; mb.add([(-e, -e, h), (-e, e, h), (e, e, h), (e, -e, h)], [(0, 1, 2, 3)], [uv(IRON, .3, .5)]*4, [.6]*4, smooth=False)

def lst_banner(mb, R, x, z, h=2.3, w=.8, y=-.3):
    """Stendardo rosso a coda con la fiamma chiara, su un'asta di ferro. Muro a y = 0."""
    with tint(mb, KIRON):
        rod(mb, R, (x-w/2-.08, y, z+.03), (x+w/2+.08, y, z+.03), .02)
        for sg in (-1, 1): rod(mb, R, (x+sg*w*.4, 0, z+.03), (x+sg*w*.4, y, z+.03), .014)
    out = [(-w/2, 0), (w/2, 0), (w/2, -h), (0, -h+.26), (-w/2, -h)]
    fl = [(0, .26), (.07, .12), (.10, .19), (.17, .02), (.16, -.12), (.07, -.19), (-.07, -.19), (-.16, -.10), (-.15, .06), (-.07, .0), (-.06, .13)]
    for s_, k in ((-1, 1.), (1, .75)):
        P_ = [(x+a, y+.012*s_, z+b) for a, b in out]
        with tint(mb, LST_RED): quad(mb, P_[::-1] if s_ < 0 else P_, PLASTER, k, [(.1, .1), (.8, .1), (.8, .8), (.5, .5), (.1, .8)][::-1 if s_ < 0 else 1])
        F_ = [(x+a*w*1.7, y+.024*s_, z-h*.45+b*w*1.7) for a, b in fl]
        with tint(mb, LST_CREAM): quad(mb, F_ if s_ < 0 else F_[::-1], PLASTER, k, [(.5+a, .5+b) for a, b in fl][::1 if s_ < 0 else -1])
    with tint(mb, '#C9A050'):
        for a, b in zip(out, out[1:]+out[:1]): rod(mb, R, (x+a[0], y, z+a[1]), (x+b[0], y, z+b[1]), .016)

# ---------- rampa
def lst_clip(y0, y1, a, b, top):
    """Rettangolo [y0, y1] x [a, b] tagliato dalla retta inclinata top(y), crescente."""
    P_ = [(y0, a), (y1, a), (y1, b), (y0, b)]; out = []
    for i, p in enumerate(P_):
        q = P_[(i+1) % 4]; dp, dq = top(p[0])-p[1], top(q[0])-q[1]
        if dp >= 0: out.append(p)
        if (dp >= 0) != (dq >= 0): t = dp/(dp-dq); out.append((lerp(p[0], q[0], t), lerp(p[1], q[1], t)))
    return out

def lst_cheek(mb, R, x, sg, top, L):
    """Una faccia di spalletta (piano x, verso sg): conci di calcare tagliati sulla pendenza, fughe scure dietro."""
    def face(P_, xx, k):
        P_ = [p for i, p in enumerate(P_) if math.dist(p, P_[i-1]) > 1e-3]
        if len(P_) > 2: lface(mb, [(xx, y, z) for y, z in (P_ if sg > 0 else P_[::-1])], k, 'yz')
    face(lst_clip(0, LST_RUN, -.3, top(L), top), x-sg*.018, .6); face([(LST_RUN, -.3), (L, -.3), (L, top(L)), (LST_RUN, top(L))], x-sg*.018, .6)
    z, r = -.3, 0
    while z < top(L)-.01:
        z1 = min(top(L), z+.40); y = 0.; w = .55 if r % 2 else 1.05
        while y < L-.01:
            y1 = L if L-y-w < .3 else y+w
            face(lst_clip(y+.012, y1-.012, z+.012, z1-.012, top), x, R.uniform(.9, 1.06)); y = y1; w = R.uniform(.85, 1.25)
        z = z1; r += 1

def lamp_stair(R):
    """Rampa dei lampionai: 16 gradini di 4 m, sale di 3 m verso +Y, pianerottolo in cima, spallette con copertina, ringhiera e pilastrini con lanterna."""
    mb = MB(); hw, H, L0, N = LST_W/2, LST_RISE, LST_RUN, LST_N; L = L0+LST_LAND; rise, run = H/N, L0/N; T = .45
    top = lambda y: .42+H*min(y, L0)/L0
    for i in range(N):
        k = L3(3, 2, 1); cut = [-hw]+[lerp(-hw, hw, j/k)+R.uniform(-.25, .25) for j in range(1, k)]+[hw]
        lbox(mb, -hw, hw, run*i, run*(i+1)+.02, max(-.3, rise*i-.25), rise*(i+1)-.06, .72)
        for a, b in zip(cut, cut[1:]): lbox(mb, a+.006, b-.006, run*i-.045, run*(i+1)+.02, rise*(i+1)-.06, rise*(i+1), R.uniform(.82, .98))
    for i in range(L3(4, 4, 2)):
        for j in range(2):
            n = L3(4, 4, 2); lbox(mb, lerp(-hw, hw, i/n)+.006, lerp(-hw, hw, (i+1)/n)-.006, L0+LST_LAND*j/2+.006, L0+LST_LAND*(j+1)/2-.006, H-.14, H-R.uniform(0, .008), R.uniform(.8, .96))
    lface(mb, [(hw, L-.01, -.3), (-hw, L-.01, -.3), (-hw, L-.01, H-.12), (hw, L-.01, H-.12)], .7)
    ang = math.degrees(math.atan2(H, L0)); sl = math.hypot(L0, H)
    for sg in (-1, 1):
        xi, xo = sg*hw, sg*(hw+T); xc = sg*(hw+T/2)
        lst_cheek(mb, R, xo, sg, top, L); lst_cheek(mb, R, xi, -sg, top, L)
        lface(mb, [(min(xi, xo), 0, -.3), (max(xi, xo), 0, -.3), (max(xi, xo), 0, top(0)), (min(xi, xo), 0, top(0))], .95)
        lface(mb, [(max(xi, xo), L, -.3), (min(xi, xo), L, -.3), (min(xi, xo), L, top(L)), (max(xi, xo), L, top(L))], .8)
        m = L3(6, 5, 2)
        for i in range(m):
            with put(mb, xc, L0*i/m, top(L0*i/m), 0, ang): lbox(mb, -T/2-.08, T/2+.08, .006, sl/m-.006, -.02, .15, 1.08+.06*(i % 2))
        lbox(mb, xc-T/2-.08, xc+T/2+.08, L0, L, top(L)-.02, top(L)+.15, 1.1)
        posts = ((.0, 0., 1.35), (L0*.5, top(L0*.5)-.3, top(L0*.5)+.75), (L-.28, H-.1, H+1.55))
        for j, (y, z0, z1) in enumerate(posts):
            y = max(y, .06); w = .31 if j != 1 else .24
            lbox(mb, xc-w-.05, xc+w+.05, y-w-.05, y+w+.05, z0-(.3 if j == 0 else 0), z0+.22, .98)
            lbox(mb, xc-w+.04, xc+w-.04, y-w+.04, y+w-.04, z0+.22, z1-.16, 1.04)
            lbox(mb, xc-w-.04, xc+w+.04, y-w-.04, y+w+.04, z1-.16, z1, 1.16)
            with put(mb, xc, y, z1): lantern_box(mb, R, .11, .17, .36) if j != 1 else lantern_box(mb, R, .085, .13, .28)
        with tint(mb, KIRON):
            for (ya, _, _), (yb, _, _) in zip(posts, posts[1:]):
                a, b = max(ya, .06)+.3, yb-.26
                iron_rail(mb, R, (xc, a, top(a)+.14), (xc, b, top(b)+.14), .52, .24)
    hidden_tuft(mb, R, L0*.8, .3)
    B = [((-hw, 0, -.3), (hw, L0, 0), 0., H), ((-hw, L0, -.3), (hw, L, H))]
    for sg in (-1, 1):
        a, b = sorted((sg*hw, sg*(hw+T)))
        B += [((a, 0, -.3), (b, L0, 0), 1.1, H+1.1), ((a, L0, -.3), (b, L, H+1.1))]
    return mb, B

# ---------- edifici
def lst_reveal(mb, cx, hw, sill, zs, depth, k=.62, ring=.24, n=None):
    """Spallette, intradosso e ghiera di conci di un vano ad arco sul piano y = 0."""
    n = n or L3(14, 9, 5); out = [(cx-hw, sill)]+arc(cx, hw, zs, n)+[(cx+hw, sill)]
    for (xa, za), (xb, zb) in zip(out, out[1:]): lface(mb, [(xa, depth, za), (xb, depth, zb), (xb, 0, zb), (xa, 0, za)], k, 'yz' if abs(xa-xb) < abs(za-zb) else 'xy')
    m = L3(17, 11, 7) if hw > 1 else L3(9, 7, 5)
    for i in range(m):
        a = math.pi*(i+.5)/m; w = 2*(hw+ring*.5)*math.tan(math.pi/2/m)
        with put(mb, cx-hw*math.cos(a), 0, zs+hw*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -w/2+.006, w/2-.006, -.09-(.05 if i == m//2 else 0), .02, 0, ring+(.08 if i == m//2 else 0), 1.08+.08*(i % 2))
    for sg in (-1, 1): lbox(mb, cx+sg*(hw+ring/2)-ring/2-.03, cx+sg*(hw+ring/2)+ring/2+.03, -.12, .02, zs-.18, zs, 1.14)

def lst_shell(mb, R, X, Y, G, E, jet):
    """Fianchi e retro: piano terra di calcare, piano alto a graticcio. jet = sporto del piano alto sul fronte."""
    for x, y, rz, w in face_sides(-X, X, -Y, Y)[1:]:
        with put(mb, x, y, 0, rz):
            lwall(mb, 0, w, -.3, G, (), .9); lcourse(mb, 0, w, G-.22, ((.22, .10),))
    for i, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y-jet, Y)[1:]):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, w, E-G, G, LST_PL, 3, (0, -2), wood=LST_WOOD)
            with put(mb, w/2, -.03, G+.75): town_small(mb, R, .6, .95, frame=HWD, trim=HWD, lit=i != 1)
    with tint(mb, LST_WOOD):
        for i in range(L3(7, 5, 3)):
            x = lerp(-X+.18, X-.18, i/(L3(7, 5, 3)-1))
            plank(mb, R, (x, -Y-jet/2+.02, G-.08), (.16, jet+.14, .17), long=1)
            if C.lod < 2: rod(mb, R, (x, -Y-.02, G-.62), (x, -Y-jet+.04, G-.14), .05)
        plank(mb, R, (0, -Y-jet-.02, G+.03), (2*X+.16, .16, .22))

def lst_boxflowers(mb, R, x, y, z, w):
    with tint(mb, LST_WOOD): plank(mb, R, (x, y, z), (w, .22, .18))
    leaves(mb, R, Vector((x, y, z+.16)), Vector((w*.52, .16, .14)), L3(36, 16, 6), s=L3(.085, .13, .24))

def lamp_house(R):
    """Casa del lampionaio, 6 x 4 m: piano terra in calcare con porta ad arco e finestra, piano alto a graticcio a sbalzo, tetto d'ardesia col timpano in strada."""
    mb = MB(); X, Y, G, E, ZR, jet = 3., 2., 3.1, 5.7, 8.2, .4
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, G, [(-1.55, .62, [(-.3, 1.85)]), (1.25, .85, [(.95, 1.65)])])
        lst_reveal(mb, -1.55, .62, -.3, 1.85, .34)
        lopening(mb, R, 1.25, .85, .95, 1.65, True, .34, .24, room=True)
        with put(mb, -2.17, .30, 0): plank_wall(mb, R, 1.24, 0, 0, LST_WOOD, top=lambda x: 1.85+math.sqrt(max(0, .3844-(x-.62)**2)), step=.2)
        with tint(mb, KIRON):
            for z in (.45, 1.55): plank(mb, R, (-1.75, .23, z), (.75, .03, .07))
            rod(mb, R, (-1.18, .22, 1.0), (-1.18, .22, 1.2), .022)
        lbox(mb, -2.35, -.75, -.42, .30, -.3, .09, .95)
        lcourse(mb, -X, -2.35, .25, ((.16, .08),)); lcourse(mb, -.75, X, .25, ((.16, .08),))
        for sg in (-1, 1): lbox(mb, sg*X-.22, sg*X+.22, -.16, .06, -.3, G-.2, 1.08)
        with put(mb, -.45, 0, 2.35): lst_wall_lantern(mb, R)
        lst_boxflowers(mb, R, 1.25, -.24, .66, 1.8)
    with put(mb, -X, -Y-jet, 0): timber_wall(mb, R, 2*X, E-G, G, LST_PL, 4, (0, -3), wood=LST_WOOD)
    with put(mb, 0, -Y-jet, 0):
        for x in (-.95, .95):
            with put(mb, x, -.04, 3.95): town_small(mb, R, .85, 1.15, frame=HWD, trim=HWD, lit=True)
            lst_boxflowers(mb, R, x, -.20, 3.78, 1.05)
        lst_banner(mb, R, 2.55, 5.35, 2.2, .7, -.22)
        with tint(mb, LST_PL): lst_gable_tri(mb, X, E, ZR-.1)
        with tint(mb, LST_WOOD):
            for a, b in (((-X, E), (X, E)), ((0, E), (0, ZR-.25)), ((-1.5, E), (-.1, ZR-1.0)), ((1.5, E), (.1, ZR-1.0))): beam(mb, R, a, b, .15, .14)
        with put(mb, 0, -.04, E+.45): town_small(mb, R, .55, .70, frame=HWD, trim=HWD, lit=True)
    with put(mb, 0, Y, 0, 180):
        with tint(mb, LST_PL): lst_gable_tri(mb, X, E, ZR-.1)
    lst_shell(mb, R, X, Y, G, E, jet)
    with put(mb, 0, -jet/2, 0, 90): slate_gable(mb, R, -Y-jet/2-.35, Y+jet/2+.3, X+.42, E-.12, ZR, AROOF, board=(1, 1))
    stack(mb, R, 1.75, .8, 6.0, 8.4, .30, 2)
    hidden_tuft(mb, R, 0, .6)
    return mb, [((-X, -Y, -.3), (X, Y, E+1.0)), ((-X, -Y-jet, G-.1), (X, -Y, E))]

def lst_gable_tri(mb, half, z0, z1):
    """Timpano di intonaco (col colore corrente) sul piano y = 0 verso -Y."""
    mb.add([(-half, 0, z0), (half, 0, z0), (0, 0, z1)], [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [1.]*3, smooth=False)

def lst_wall_lantern(mb, R):
    """Braccio corto con lanterna quadrata; origine sul muro."""
    with tint(mb, KIRON):
        cut_box(mb, -.06, .06, -.03, .02, .12, .40)
        rod(mb, R, (0, 0, .05), (0, -.42, .10), .022); rod(mb, R, (0, 0, -.24), (0, -.30, .06), .015)
    lst_hung(mb, R, 0, -.40, .10, .08, .85)

def lamp_workshop(R):
    """Bottega dei lampionai, 7 x 4,4 m: grande arco aperto sulla stanza accesa piena di lanterne e giare, porta, piano alto a graticcio, tetto d'ardesia con abbaino."""
    mb = MB(); X, Y, G, E, ZR, jet = 3.5, 2.2, 3.8, 6.2, 8.4, .35; cx, hw, zs, D = .85, 2.15, 1.3, 1.7
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, G, [(-2.35, .55, [(-.3, 1.85)]), (cx, hw, [(-.3, zs)])])
        lst_reveal(mb, -2.35, .55, -.3, 1.85, .34, ring=.2); lst_reveal(mb, cx, hw, -.3, zs, .42, ring=.26)
        with put(mb, -2.9, .30, 0): plank_wall(mb, R, 1.1, 0, 0, LST_WOOD, top=lambda x: 1.85+math.sqrt(max(0, .3025-(x-.55)**2)), step=.19)
        with tint(mb, KIRON): rod(mb, R, (-2.02, .22, 1.0), (-2.02, .22, 1.2), .022)
        for sg in (-1, 1): lbox(mb, sg*X-.22, sg*X+.22, -.16, .06, -.3, G-.2, 1.08)
        # stanza: pavimento, pareti, soffitto e fondo caldo
        x0, x1, ch = cx-hw-.1, cx+hw+.1, zs+hw+.08
        lface(mb, [(x0, 0, .02), (x1, 0, .02), (x1, D, .02), (x0, D, .02)], .65, 'xy')
        for P_, col, k in (([(x0, D, 0), (x1, D, 0), (x1, D, ch), (x0, D, ch)], '#B9793E', .85), ([(x0, .42, 0), (x0, D, 0), (x0, D, ch), (x0, .42, ch)], '#A86C3A', .65), ([(x1, D, 0), (x1, .42, 0), (x1, .42, ch), (x1, D, ch)], '#A86C3A', .65), ([(x0, D, ch), (x1, D, ch), (x1, .42, ch), (x0, .42, ch)], '#7A4E2C', .5)):
            with tint(mb, col): quad(mb, P_, PLASTER, k)
        cols = (-.85, .0, .85, 1.7, 2.55)
        with tint(mb, LST_WOOD):
            for z in (.95, 1.55, 2.15):
                half = hw-.1 if z <= zs else math.sqrt(max(0, hw*hw-(z+.35-zs)**2))
                plank(mb, R, (cx, D-.18, z), (2*half, .34, .06))
            for z in (.95, 1.55, 2.15): [plank(mb, R, (x-.42, D-.14, z-.28), (.07, .24, .56), long=2) for x in cols if x < 2.4]
        for r_, z in enumerate((.98, 1.58, 2.18)):
            half = math.sqrt(max(0, hw*hw-(max(z+.35, zs)-zs)**2))-.15
            n = L3(10, 8, 4)
            for i in range(n):
                x = lerp(cx-half+.1, cx+half-.1, (i+.5)/n)
                if (i+r_) % 3 == 2:
                    with tint(mb, R.choice(('#8A5A36', '#4C5A6E', '#9C7A42'))): lathe(mb, [(.07, 0, .7), (.13, .10, 1.), (.11, .24, 1.05), (.05, .29, .9), (.07, .34, 1.1), (0, .34, .6)], PLASTER, c=(x, D-.19, z), n=L3(8, 6, 4))
                else: lst_lamp(mb, R, x, D-.20, z, R.uniform(.85, 1.15), R.random() < .75)
        for x, d_, s in ((-.45, .5, .9), (.55, .8, 1.), (1.55, .55, .85), (2.3, .85, .9)):
            z = zs+math.sqrt(max(0, hw*hw-(x-cx)**2)); lst_hung(mb, R, x, d_, min(z, ch), .18+.12*(x > .5), s)
        # banco sul fronte dell'arco
        with tint(mb, LST_WOOD):
            plank(mb, R, (cx+.65, .34, .88), (2.3, .66, .09))
            for sg in (-1, 1): [plank(mb, R, (cx+.65+sg*1.02, .34+q*.24, .43), (.11, .11, .84), long=2) for q in (-1, 1)]
            plank(mb, R, (cx+.65, .34, .28), (2.1, .50, .05))
        for i, x in enumerate((.6, 1.15, 1.75, 2.3)): lst_lamp(mb, R, x, .34, .93, (1.25, .9, 1.05, .8)[i], i != 2)
        for x in (.75, 1.45, 2.15):
            with tint(mb, '#9C7A42'): lathe(mb, [(.11, 0, .7), (.15, .12, 1.), (.10, .27, 1.05), (.04, .31, .9), (.05, .37, 1.), (0, .37, .6)], PLASTER, c=(x, .36, .31), n=L3(9, 7, 4))
        with tint(mb, LST_WOOD):                                                                  # centina di legno sotto l'arco
            cord(mb, [Vector((x, .14, z)) for x, z in [(cx-hw+.07, 0)]+arc(cx, hw-.07, zs, L3(14, 9, 5))+[(cx+hw-.07, 0)]], .075, LST_WOOD)
        lcourse(mb, -X, X, G-.02, ((.14, .14),))
        with put(mb, -1.62, 0, 2.55): lst_wall_lantern(mb, R)
    with put(mb, -X, -Y-jet, 0): timber_wall(mb, R, 2*X, E-G, G, LST_PL, 5, (0, -4), wood=LST_WOOD)
    with put(mb, 0, -Y-jet, 0):
        for x in (-1.4, .0, 1.4):
            with put(mb, x, -.04, G+.75): town_small(mb, R, .72, 1.05, frame=HWD, trim=HWD, lit=True)
        lst_banner(mb, R, -2.8, E-.15, 2.1, .7, -.24)
        lst_boxflowers(mb, R, .0, -.20, G+.58, 3.6)
    lst_shell(mb, R, X, Y, G, E, jet)
    for sg in (-1, 1):
        with put(mb, sg*X, -jet/2, 0, 90*sg):
            with tint(mb, LST_PL): lst_gable_tri(mb, Y+jet/2, E, ZR-.08)
    with put(mb, 0, -jet/2, 0): slate_gable(mb, R, -X-.3, X+.3, Y+jet/2+.45, E-.12, ZR, AROOF, board=(1, 1))
    hold_dormer(mb, R, -1.1, -Y-.15, E+.45, 0, 1.05, 1.45)
    stack(mb, R, 2.3, .7, 6.8, 9.1, .34, 2)
    hidden_tuft(mb, R, .8, .6)
    B = [((-X, -Y+D, -.3), (X, Y, E+1.0)), ((-X, -Y, -.3), (cx-hw, -Y+D, G)), ((cx+hw, -Y, -.3), (X, -Y+D, G)), ((-X, -Y-jet, G-.2), (X, -Y+D, E+.6)), ((cx-.5, -Y, -.3), (cx+1.8, -Y+.7, .93))]
    return mb, B

# ---------- arredi
def lamp_row(R):
    """Fila di lanterne su un filo tra due muri, 6 m lungo X; z = 0 gli attacchi."""
    mb = MB(); f = lambda t: Vector((lerp(-3, 3, t), 0, -.30*math.sin(math.pi*t)))
    cord(mb, [f(i/18) for i in range(19)], .016, KIRON)
    for i in range(7):
        p = f((i+.6)/7.2); lst_hung(mb, R, p.x, 0, p.z, .12+.16*(i % 2), 1.0 if i % 3 else 1.18)
    with tint(mb, KIRON):
        for sg in (-1, 1): cut_box(mb, sg*3.0-.05, sg*3.0+.05, -.05, .05, .08, .16)
    return mb, []

def lamp_rack(R):
    """Rastrelliera di lanterne pronte per il giro: due montanti, due traverse, lanterne appese e a terra."""
    mb = MB()
    with tint(mb, LST_WOOD):
        for sg in (-1, 1):
            plank(mb, R, (sg*1.4, 0, 1.2), (.14, .14, 2.4), long=2); plank(mb, R, (sg*1.4, 0, .05), (.18, .9, .10), long=1)
            for q in (-1, 1): rod(mb, R, (sg*1.4, q*.38, .10), (sg*1.4, 0, .60), .045)
        plank(mb, R, (0, 0, 2.36), (3.1, .12, .14)); plank(mb, R, (0, 0, 1.36), (2.8, .10, .10))
    for i in range(4): lst_hung(mb, R, -1.02+.68*i, 0, 2.29, .08+.06*(i % 2), .95)
    for i in range(5): lst_hung(mb, R, -1.04+.52*i, 0, 1.31, .05, .62)
    for x, s, on in ((-.85, 1.2, True), (-.35, .9, False), (.6, 1.1, False), (1.05, .85, True)): lst_lamp(mb, R, x, -.22, 0, s, on)
    hidden_tuft(mb, R, 0, -.3)
    return mb, [((-1.5, -.45, 0), (1.5, .45, 2.45))]

def lamp_bench(R):
    """Banco delle riparazioni: piano massiccio, tavola degli attrezzi, lanterne smontate, vetri, oliatore, sgabello. Retro a y = 0."""
    mb = MB()
    with tint(mb, LST_WOOD):
        for i in range(3): plank(mb, R, (0, -.20-.25*i, .90), (2.2, .24, .09))
        for x in (-1.0, 1.0): [plank(mb, R, (x, y, .43), (.12, .12, .86), long=2) for y in (-.14, -.74)]; plank(mb, R, (x, -.44, .30), (.08, .6, .10), long=1)
        plank(mb, R, (0, -.44, .30), (1.95, .12, .08)); plank(mb, R, (0, -.12, .76), (2.0, .05, .20))
        for i in range(8): plank(mb, R, (-.98+.28*i, -.05, 1.42), (.27, .05, .96), long=2)
        plank(mb, R, (0, -.14, 1.94), (2.35, .28, .07))
        for x in (-1.12, 1.12): plank(mb, R, (x, -.07, 1.0), (.10, .10, 1.9), long=2)
    with tint(mb, KIRON):                                                                          # attrezzi appesi: martello, pinze, cesoie, cerchi
        rod(mb, R, (-.85, -.10, 1.75), (-.85, -.10, 1.35), .022); cut_box(mb, -.94, -.76, -.14, -.07, 1.80, .08)
        for x in (-.55, -.30):
            for sg in (-1, 1): rod(mb, R, (x+sg*.05, -.10, 1.38), (x-sg*.02, -.10, 1.72), .012)
        for x, r in ((.15, .17), (.55, .12)): cord(mb, [Vector((x+r*math.cos(a), -.10, 1.55+r*math.sin(a))) for a in (6.2832*i/12 for i in range(13))], .012, KIRON)
    lst_lamp(mb, R, -.55, -.14, 1.975, .9, False); lst_lamp(mb, R, .05, -.14, 1.975, .8, False); lst_lamp(mb, R, .7, -.14, 1.975, .95, False)
    with put(mb, -.62, -.45, .945): lantern_box(mb, R, .11, .16, .34)
    with tint(mb, KIRON):                                                                          # gabbia di lanterna aperta
        for sx in (-1, 1):
            for sy in (-1, 1): rod(mb, R, (.12+sx*.10, -.45+sy*.10, .945), (.12+sx*.14, -.45+sy*.14, 1.28), .012)
        for a, z in ((.10, .955), (.14, 1.28)):
            P_ = [(.12+sx*a, -.45+sy*a, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for p, q in zip(P_, P_[1:]+P_[:1]): rod(mb, R, p, q, .014)
    for i in range(3):
        with put(mb, .60+.03*i, -.52+.02*i, .955+.014*i, 14*i), tint(mb, '#9DB4C4'): cut_box(mb, -.13, .13, -.09, .09, .006, .012, 1.1, .002)
    with tint(mb, '#B4894A'):
        lathe(mb, [(.11, 0, .7), (.12, .04, 1.1), (.11, .20, 1.), (.04, .26, .9), (0, .27, 1.)], PLASTER, c=(.92, -.42, .945), n=L3(12, 8, 5))
        rod(mb, R, (.86, -.46, 1.14), (.70, -.66, 1.28), .012)
    with tint(mb, LST_WOOD):                                                                       # sgabello
        lathe(mb, [(0, .46, .9), (.21, .46, .8), (.21, .53, 1.1), (0, .54, 1.)], PLASTER, c=(.3, -1.12, 0), n=L3(12, 8, 5))
        for i in range(3): a = 2.09*i; rod(mb, R, (.3+.20*math.cos(a), -1.12+.20*math.sin(a), 0), (.3+.10*math.cos(a), -1.12+.10*math.sin(a), .48), .03)
    lst_lamp(mb, R, -1.32, -.55, 0, 1.3, False)
    hidden_tuft(mb, R, -.44, -.3)
    return mb, [((-1.18, -.82, 0), (1.18, 0, .95)), ((-1.18, -.2, .95), (1.18, 0, 1.98))]

def lst_ladder(mb, R, x, h, w, foot, lean_top=-.06):
    """Scala a pioli appoggiata al muro y = 0, ganci di ferro in cima."""
    a = lambda sg, t: Vector((x+sg*lerp(w/2, w*.36, t), lerp(-foot, lean_top, t), h*t))
    with tint(mb, '#8A6444'):
        for sg in (-1, 1): rod(mb, R, a(sg, 0), a(sg, 1), .034)
        n = int(h/.3)
        for i in range(1, n): rod(mb, R, a(-1, i/n), a(1, i/n), .022)
    with tint(mb, KIRON):
        for sg in (-1, 1): p = a(sg, 1); rod(mb, R, p-Vector((0, 0, .15)), p+Vector((0, .02, .06)), .042); rod(mb, R, p+Vector((0, .02, .06)), p+Vector((0, .06, -.05)), .016)

def lamp_ladder(R):
    """Scale dei lampionai contro il muro (y = 0), pertica accenditoio e rotolo di corda."""
    mb = MB()
    lst_ladder(mb, R, -.35, 3.6, .55, .95); lst_ladder(mb, R, .40, 2.7, .50, .80)
    with tint(mb, '#8A6444'): rod(mb, R, (.95, -.50, 0), (.90, -.05, 3.0), .024)
    with tint(mb, '#B4894A'):
        lathe(mb, [(.03, 0, .8), (.07, .10, 1.1), (.05, .14, .9), (0, .14, .5)], PLASTER, c=(.90, -.05, 2.98), n=L3(9, 6, 4))
        cord(mb, [Vector((.90, -.05, 2.92)), Vector((.99, -.07, 3.0)), Vector((1.0, -.08, 3.12))], .012, '#B4894A')
    for k in range(3): cord(mb, [Vector((-1.0+(.22-.02*k)*math.cos(a), -.55+(.22-.02*k)*math.sin(a), .03+.04*k)) for a in (6.2832*i/14 for i in range(15))], .024, ROPE)
    lst_lamp(mb, R, 1.1, -.62, 0, 1.2)
    hidden_tuft(mb, R, -.4, -.3)
    return mb, [((-.7, -1.0, 0), (.75, 0, 2.6))]

def lst_cask(mb, R, x, y, z, r=.34, L=.85):
    """Botte d'olio coricata, asse lungo Y, centro in (x, y, z), spina sul fondo davanti."""
    k = L3(14, 10, 6)
    with put(mb, x, y+L/2, z, 0, 90):
        with tint(mb, '#8C5F3C'):
            lathe(mb, [(0, .03, .6), (r*.80, .03, .75), (r*.84, 0, .9), (r*1.0, L*.3, 1.), (r*1.04, L*.5, 1.05), (r*1.0, L*.7, 1.), (r*.84, L, .9), (r*.80, L-.03, .75), (0, L-.03, .8)], PLASTER, n=k)
        with tint(mb, KIRON):
            for t, rr in ((.10, .90), (.30, 1.01), (.70, 1.01), (.90, .90)): lathe(mb, [(r*rr+.008, L*t-.028, .8), (r*rr+.014, L*t+.028, 1.1)], IRON, n=k)
    with tint(mb, '#B4894A'): rod(mb, R, (x, y-L/2+.02, z-r*.5), (x, y-L/2-.12, z-r*.5), .028); rod(mb, R, (x, y-L/2-.08, z-r*.5), (x, y-L/2-.08, z-r*.5+.09), .012)

def lamp_casks(R):
    """Scorta d'olio: tre botti coricate a piramide sui cavalletti, due barili in piedi, giare e imbuto."""
    mb = MB()
    with tint(mb, LST_WOOD):
        for y in (-.28, .28):
            plank(mb, R, (-.35, y, .09), (1.6, .13, .18))
            for x in (-1.08, .38): plank(mb, R, (x, y, .24), (.12, .14, .22), long=2)
    lst_cask(mb, R, -.70, 0, .52); lst_cask(mb, R, .00, 0, .52); lst_cask(mb, R, -.35, .02, 1.11)
    with put(mb, .80, .05, 0): barrel(mb, R, .31, .86, '#C08A30')
    with put(mb, 1.30, -.38, 0): barrel(mb, R, .24, .62, col='#9C744E')
    for x, y, s in ((.70, -.55, 1.), (-1.35, -.30, 1.25), (-1.15, -.60, .8)):
        with tint(mb, '#A96A42'): lathe(mb, [(.10, 0, .7), (.19, .14, 1.), (.17, .34, 1.05), (.07, .43, .9), (.09, .50, 1.1), (0, .50, .5)], PLASTER, c=(x, y, 0), n=L3(12, 8, 5)) if s == 1. else lathe(mb, [(.10*s, 0, .7), (.19*s, .14*s, 1.), (.17*s, .34*s, 1.05), (.07*s, .43*s, .9), (.09*s, .50*s, 1.1), (0, .50*s, .5)], PLASTER, c=(x, y, 0), n=L3(12, 8, 5))
    with tint(mb, '#B4894A'): lathe(mb, [(.025, 0, .8), (.03, .08, 1.), (.14, .20, 1.1), (.12, .20, .5), (.02, .10, .4)], PLASTER, c=(.80, .05, .86), n=L3(12, 8, 5))
    hidden_tuft(mb, R, .2, -.3)
    return mb, [((-1.12, -.45, 0), (.45, .45, 1.45)), ((.46, -.28, 0), (1.56, .38, .88))]

LAMPSTAIRS4 = {"hold_lamp_stair": lamp_stair, "hold_lamp_house": lamp_house, "hold_lamp_workshop": lamp_workshop, "hold_lamp_row": lamp_row,
               "hold_lamp_rack": lamp_rack, "hold_lamp_bench": lamp_bench, "hold_lamp_ladder": lamp_ladder, "hold_lamp_casks": lamp_casks}
