# ---------- angoli vissuti delle terrazze sopra il porto (tavola narrows-dettagli-3-angoli): angolo del te', argano della corda, teli stesi
# Quota 0 = piano su cui poggia il pezzo, fronte verso -Y. Usa gli aiuti di coast_props.py e coast_terraces.py.
TC_TEAL, TC_CORAL, TC_WOOD, TC_TIMBER, TC_STONE, TC_IRON = '#2F8583', '#C9563F', '#A97B4F', '#7A5436', '#8F877E', '#4A423C'


def tc_cushion(mb, c, size, col, rz=0, rx=0):
    """Cuscino gonfio: superellissoide schiacciato con il cordoncino sul bordo."""
    n, m = L3(14, 10, 8), L3(7, 5, 4); a, b, d = (s/2 for s in size)
    sp = lambda v, e: math.copysign(abs(v)**e, v)
    def p(i, j):
        u, w = 2*math.pi*(i % n)/n, -math.pi/2+math.pi*j/m
        return Vector((a*sp(math.cos(w), .5)*sp(math.cos(u), .5), b*sp(math.cos(w), .5)*sp(math.sin(u), .5), d*sp(math.sin(w), .9)))
    with put(mb, c[0], c[1], c[2], rz, rx):
        with tint(mb, col):
            mb.add([p(i, j) for j in range(m+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)],
                   [uv(PLASTER, tri_wave(i/n*3), .2+.6*j/m) for j in range(m+1) for i in range(n+1)], [.72+.36*j/m for j in range(m+1) for i in range(n+1)])
        if C.lod == 0: cord(mb, [p(i, m//2)*1.01 for i in range(n+1)], .009, '#E6D6B0')


def tc_crate(mb, R, x, y, z, s=.55, h=.42, rz=0):
    """Cassa chiusa con le asticelle agli spigoli e la traversa in diagonale."""
    with put(mb, x, y, z, rz):
        with tint(mb, TC_WOOD):
            for k in range(2):
                zz = h*(k+.5)/2
                for sg in (-1, 1): plank(mb, R, (0, sg*(s/2-.02), zz), (s-.04, .03, h/2-.012)); plank(mb, R, (sg*(s/2-.02), 0, zz), (.03, s-.07, h/2-.012), long=1)
            for k in range(3):
                plank(mb, R, (0, (k-1)*s/3, h-.015), (s, s/3-.012, .032))
        with tint(mb, TC_TIMBER):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*s/2, sy*s/2, h/2), (.055, .055, h+.012), long=2)
            for sg in (-1, 1): log(mb, R, (-s/2+.05, sg*(s/2+.002), .05), (s/2-.05, sg*(s/2+.002), h-.06), .025, wob=.02, seg=1)


def tc_plant(mb, R, x, y, z, r, h, leaf=('#5C9148', '#3F7A40', '#7DA24C'), flowers=('#F2E3E0', '#D9707E'), k=26, bloom=16):
    """Cespo di foglie con i fiori sopra."""
    for _ in range(L3(k, k//2, 6)):
        a, d = R.uniform(0, 6.28), R.random()**.5*r*.7
        with tint(mb, R.choice(leaf)): blade(mb, R, (x+math.cos(a)*d, y+math.sin(a)*d, z), h*R.uniform(.55, 1), L3(.075, .1, .17), R.uniform(.25, .75), a, 0, .75)
    if C.lod < 2:
        for _ in range(L3(bloom, bloom//2, 0)):
            a, d = R.uniform(0, 6.28), R.random()**.5*r
            with put(mb, x+math.cos(a)*d, y+math.sin(a)*d, z+h*R.uniform(.6, .95), 0, R.uniform(-25, 25)), tint(mb, R.choice(flowers)):
                lathe(mb, [(.012, -.012, .7), (.042, .006, 1.1), (0, .02, .9)], PLASTER, n=L3(7, 5, 4))


def tc_pot(mb, R, x, y, r, h, col='#C0684A'):
    with put(mb, x, y, 0):
        with tint(mb, col): lathe(mb, rounded([(r*.62, 0, .6), (r*.95, h*.3, .9), (r, h*.62, 1), (r*.78, h*.88, .9), (r*.92, h*.93, 1.15), (r*.9, h, 1.1), (r*.74, h, .7), (r*.7, h*.9, .4), (0, h*.9, .35)]), PLASTER, n=L3(20, 12, 8))


def terrace_nook(R):
    """L'angolo del te': panca coi cuscini e la coperta, tavolino con teiera e tazze, orcio fiorito, cassetta e lanterna sul palo."""
    mb = MB()
    # panca: seduta a 0,45 m, schienale e braccioli di legno grosso
    with tint(mb, TC_WOOD):
        for k in range(3): plank(mb, R, (-.1, .2+.19*k, .42), (1.94, .18, .075))
        for z in (.68, .9): plank(mb, R, (-.1, .72+(z-.68)*.25, z), (2.0, .065, .15))
    with tint(mb, TC_TIMBER):
        plank(mb, R, (-.1, .14, .345), (1.9, .06, .1))
        for x in (-1.08, .88):
            log(mb, R, (x, .14, 0), (x, .14, .66), .065, wob=.08, seg=2); log(mb, R, (x, .72, 0), (x, .82, 1.04), .065, wob=.08, seg=3)
            plank(mb, R, (x, .43, .68), (.16, .72, .07), long=1); plank(mb, R, (x, .43, .3), (.07, .55, .09), long=1)
        log(mb, R, (-.1, .14, 0), (-.1, .14, .36), .05, wob=.08, seg=1)
    # cuscini sullo schienale e due piatti sulla seduta
    for x, col, rz, w in ((-.82, TC_TEAL, 7, .46), (-.4, TC_CORAL, -5, .4), (.3, TC_TEAL, 4, .5), (.67, TC_CORAL, -9, .38)):
        tc_cushion(mb, (x, .62, .69), (w, .4, .17), col, rz, 74)
    tc_cushion(mb, (-.72, .39, .5), (.56, .46, .1), TC_CORAL, 3); tc_cushion(mb, (-.12, .39, .5), (.56, .46, .09), '#C9A97C', -2)
    # la coperta buttata sul fianco destro, con la frangia
    path = [(.76, .73), (.68, .535), (.42, .535), (.2, .52), (.1, .49), (.075, .4), (.06, .26), (.05, .15)]
    def throw(u, v):
        t = v*(len(path)-1); i = min(int(t), len(path)-2); y, z = Vector(path[i]).lerp(Vector(path[i+1]), t-i)
        q = max(0, v-.55)/.45
        return Vector((.3+.56*(u-.5)*(1-.14*q)+.07*v, y-.018*math.sin(u*17)*q, z+.014*math.sin(u*13+v*5)))
    patched_cloth(mb, R, throw, '#EBDDBC', [], 10, 20)
    with tint(mb, '#EBDDBC'):
        for i in range(L3(14, 7, 0)):
            p = throw((i+.5)/L3(14, 7, 1), 1.); log(mb, R, p, p+Vector((R.uniform(-.012, .012), -.01, -.07)), .009, .004, wob=0, seg=1)
    # tavolino tondo con teiera e tazze
    tx, ty, th = 1.34, .2, .55
    with tint(mb, TC_WOOD): lathe(mb, [(0, th-.06, .6), (.33, th-.06, .7), (.355, th-.035, 1), (.34, th, 1.15), (0, th, 1)], WOODS[0], (tx, ty, 0), n=L3(22, 14, 8))
    with tint(mb, TC_TIMBER):
        for i in range(3):
            a = 2*math.pi*i/3+.5; log(mb, R, (tx+.27*math.cos(a), ty+.27*math.sin(a), 0), (tx+.17*math.cos(a), ty+.17*math.sin(a), th-.05), .038, wob=.06, seg=2)
        t_ring(mb, (tx, ty, .2), .21, .022, TC_TIMBER, 20)
    with put(mb, tx-.06, ty+.07, th):
        with tint(mb, '#B8713F'):
            lathe(mb, rounded([(.06, 0, .7), (.11, .045, .95), (.11, .1, 1.1), (.06, .16, 1), (.05, .172, .8), (.02, .19, 1.1), (.028, .215, 1.2), (0, .222, .9)]), PLASTER, n=L3(16, 10, 7))
            log(mb, R, (.09, 0, .07), (.19, 0, .165), .022, .012, wob=0, seg=2)
            cord(mb, [Vector((-.09-.07*math.sin(a), 0, .09-.06*math.cos(a))) for a in (math.pi*i/8 for i in range(9))], .014, '#8A5030')
    for x, y in ((tx+.15, ty-.08), (tx-.09, ty-.17)):
        with put(mb, x, y, th), tint(mb, '#EBDDBC'):
            lathe(mb, [(0, 0, .8), (.07, .004, 1), (.072, .012, 1.1), (.03, .014, .8), (.042, .07, 1.1), (.033, .072, .6), (0, .04, .4)], PLASTER, n=L3(12, 8, 6))
    # orcio grande di coccio coi fiori, e un vaso piccolo di lavanda in fondo
    tc_pot(mb, R, -1.46, -.08, .31, .64); tc_plant(mb, R, -1.46, -.08, .56, .34, .48, k=56, bloom=30)
    tc_pot(mb, R, 1.55, .72, .17, .3); tc_plant(mb, R, 1.55, .72, .26, .2, .55, ('#6F8F5A', '#7DA24C'), ('#8E7CC0', '#A893D6'), 34, 22)
    # cassetta davanti con un panno piegato
    tc_crate(mb, R, .46, -.4, 0, .44, .27, 9)
    tc_cushion(mb, (.44, -.4, .3), (.34, .3, .075), '#D9C59C', 16); tc_cushion(mb, (.46, -.39, .35), (.27, .23, .05), '#EBDDBC', 2)
    # lanterna sul palo
    post(mb, R, -1.5, .68, 2.12, .075, fork=False); stones_foot(mb, R, -1.5, .68, 5)
    with tint(mb, TC_TIMBER):
        log(mb, R, (-1.55, .68, 1.98), (-.96, .52, 2.0), .042, .034, wob=.05, seg=2); log(mb, R, (-1.5, .68, 1.65), (-1.2, .6, 1.96), .028, wob=.05, seg=1)
    lantern(mb, R, -1.02, .535, 1.82); HANG.clear()
    tufts_at(mb, R, -1.8, 1.7, .78, .92, 0, L3(9, 5, 2)); tufts_at(mb, R, -1.8, -1.6, -.45, .4, 0, L3(3, 2, 1))
    return mb, [((-1.17, .1, 0), (.97, .86, .72)), ((-1.17, .66, .72), (.97, .86, 1.05)), ((-1.78, -.4, 0), (-1.15, .24, .66)), ((1.0, -.15, 0), (1.7, .55, .56)),
                ((1.38, .55, 0), (1.72, .9, .3)), ((.22, -.64, 0), (.7, -.16, .36)), ((-1.6, .58, 0), (-1.4, .78, 2.15))]


def tc_disc(mb, R, x, y, z, r, out, t=.11):
    """Fiancata tonda di assi del tamburo, col cerchio di ferro e il mozzo (asse lungo X)."""
    with put(mb, x, y, z, 0, 0, 90):
        with tint(mb, TC_WOOD): lathe(mb, [(0, -t/2, .7), (r-.02, -t/2, .75), (r, -t/2+.02, 1), (r, t/2-.02, 1), (r-.02, t/2, 1.1), (0, t/2, .95)], WOODS[0], n=L3(24, 16, 8))
    for s in (out,):                                                                           # ferro e razze solo sulla faccia che si vede
        t_ring(mb, (x+s*t/2, y, z), r-.07, .025, TC_IRON, 16, 'x')
        with tint(mb, TC_TIMBER):
            for i in range(L3(6, 6, 3)):
                a = math.pi*i/3+.4; log(mb, R, (x+s*(t/2+.012), y, z), (x+s*(t/2+.012), y+(r-.09)*math.cos(a), z+(r-.09)*math.sin(a)), .032, wob=.02, seg=1)


def terrace_ropewinch(R):
    """L'argano grande: tamburo di corda sul basamento di pietra, bracci di travi con la carrucola, contrappesi legati, casse e corda arrotolata."""
    mb = MB(); P = .55
    # basamento di conci, piu' basso davanti al tamburo
    x0, x1, y0, y1 = -1.5, 2.0, -.8, .95
    for z0, z1, o in ((-.12, .24, .05), (.24, .46, 0.)):
        for a, b in (((x0-o, y0-o+.14), (x1+o, y0-o+.14)), ((x1+o-.14, y0+.3), (x1+o-.14, y1-.3)), ((x1+o, y1+o-.14), (x0-o, y1+o-.14)), ((x0-o+.14, y1-.3), (x0-o+.14, y0+.3))):
            t_course(mb, R, a, b, z0, z1, .3, TC_STONE)
    for i in range(L3(6, 6, 2)):
        n = L3(6, 6, 2)
        for j in range(2):
            with tint(mb, R.choice(('#A79D90', '#978E82', '#B3A794'))):
                worn_slab(mb, R, lerp(x0, x1, i/n)+.01, lerp(x0, x1, (i+1)/n)-.01, lerp(y0, y1, j/2)+.01, lerp(y0, y1, (j+1)/2)-.01, P, .12, .012)
    cx, cy, cz, hw = -.35, .05, 1.34, .6                                                          # tamburo
    with tint(mb, TC_WOOD): log(mb, R, (cx-hw, cy, cz), (cx+hw, cy, cz), .27, .27, wob=.02, seg=2)
    k = L3(10, 7, 4)
    for i in range(k): t_ring(mb, (cx-hw+.11+(2*hw-.22)*i/(k-1), cy, cz), .325+.012*(i % 2), L3(.048, .065, .1), R.choice((ROPE, '#B08A56', '#9C7A4C')), 14, 'x')
    for s in (-1, 1): tc_disc(mb, R, cx+s*hw, cy, cz, .6, s)
    with tint(mb, TC_TIMBER):
        for s in (-1, 1):                                                                         # cavalletti del mozzo
            x = cx+s*(hw+.19)
            for sy in (-1, 1): log(mb, R, (x, cy+sy*.55, P), (x, cy+sy*.09, cz+.14), .085, .075, wob=.06, seg=3)
            plank(mb, R, (x, cy, cz-.01), (.19, .34, .24), long=1); plank(mb, R, (x, cy, P+.07), (.21, 1.4, .15), long=1)
        for sy in (-.58, .58): plank(mb, R, (cx, cy+sy, P+.11), (2.0, .15, .13))
    log_iron(mb, R, (cx-hw-.36, cy, cz), (cx+hw+.36, cy, cz))
    # manovella sul fianco destro
    e = Vector((cx+hw+.36, cy, cz))
    with tint(mb, TC_IRON): log(mb, R, e, e+Vector((0, -.2, -.34)), .04, wob=0, seg=1)
    with tint(mb, TC_WOOD): log(mb, R, e+Vector((-.02, -.2, -.34)), e+Vector((.3, -.2, -.34)), .045, wob=.03, seg=1)
    # bracci di travi che salgono alla carrucola, inclinati verso il fondo
    top = 3.35
    with tint(mb, TC_TIMBER):
        for s in (-1, 1):
            a = (cx+s*.3, .62, top)
            log(mb, R, (cx+s*1.12, -.45, P), a, .11, .085, wob=.05, seg=3); log(mb, R, (cx+s*1.05, .82, P), a, .11, .085, wob=.05, seg=3)
        log(mb, R, (cx-.55, .62, top-.04), (cx+.55, .62, top-.04), .1, wob=.05, seg=2)
        log(mb, R, (cx-.73, .72, 2.05), (cx+.73, .72, 2.05), .07, wob=.05, seg=2)
        log(mb, R, (cx, .7, top), (cx, -.62, top+.12), .095, .08, wob=.05, seg=4); log(mb, R, (cx, .66, top-.7), (cx, -.2, top+.02), .06, wob=.05, seg=2)
    for s in (-1, 1): wrap(mb, cx+s*.34, .62, top-.16, .11, 4)
    t_pulley(mb, R, cx, -.6, top-.22, .18)
    cord(mb, [Vector((cx+.1, cy+.33, cz)), Vector((cx+.06, -.3, 2.4)), Vector((cx, -.6, top-.08))], .032)
    cord(mb, [Vector((cx, -.75, top-.22)), Vector((cx, -.76, 2.25))], .016)
    wrap(mb, cx, -.76, 2.25, .045, 3)
    with tint(mb, TC_IRON):
        h = [Vector((cx, -.76, 2.22)), Vector((cx, -.76, 2.02))]+[Vector((cx+.11*(1-math.cos(a)), -.76, 2.02-.11*math.sin(a))) for a in (math.pi*i/8 for i in range(1, 10))]
        for a, b in zip(h, h[1:]): log(mb, R, a, b, .028, wob=0, seg=1)
    # contrappesi di pietra accatastati e legati
    wx, wy = 1.48, .12
    for lv, (nx, ny) in enumerate(((2, 3), (2, 2), (1, 2))):
        for i in range(nx):
            for j in range(ny):
                with tint(mb, R.choice(('#6F6A68', '#7D7772', '#67615F'))):
                    plank(mb, R, (wx+(i-(nx-1)/2)*.39+R.uniform(-.015, .015), wy+(j-(ny-1)/2)*.36, P+.11+lv*.21), (.37, .34, .2), Matrix.Rotation(R.uniform(-.05, .05), 4, 'Z'), bev=.05)
    for y in (wy-.2, wy+.2): cord(mb, [Vector((wx-.44, y, P+.02)), Vector((wx-.42, y, P+.44)), Vector((wx-.23, y, P+.66)), Vector((wx+.23, y, P+.66)), Vector((wx+.42, y, P+.44)), Vector((wx+.44, y, P+.02))], .016)
    cord(mb, [Vector((wx+a, wy+b, P+.31)) for a, b in ((-.41, -.56), (.41, -.56), (.41, .56), (-.41, .56), (-.41, -.56))], .016)
    lantern(mb, R, .72, -.6, P+.27); HANG.clear()
    # corda che scende dal tamburo fino a terra, casse, rotoli e barile davanti
    cord(mb, [Vector((cx+.3, cy-.34, cz-.05)), Vector((cx+.38, -.78, .75)), Vector((cx+.42, -.93, P)), Vector((cx+.46, -.98, .04)), Vector((cx+.2, -1.3, .035)), Vector((cx-.25, -1.22, .035))], .034)
    tc_crate(mb, R, -1.35, -1.25, 0, .6, .46, 14); tc_crate(mb, R, -.72, -1.55, 0, .46, .34, -18); tc_crate(mb, R, 1.05, -1.38, 0, .62, .5, -8)
    rope_coil(mb, R, -1.35, -1.25, .46, .19, 2); rope_coil(mb, R, -.05, -1.45, 0, .27, 3)
    with put(mb, 1.9, -1.18, 0): barrel(mb, R, .29, .74, col='#8A5E3C')
    for z in (.13, .6): t_ring(mb, (1.9, -1.18, z), .285, .016, TC_IRON, 14)
    tufts_at(mb, R, -1.8, 2.2, 1.0, 1.15, 0, L3(10, 5, 2)); tufts_at(mb, R, -1.9, -1.65, -.8, .8, 0, L3(4, 2, 1))
    return mb, [((x0-.05, y0-.05, -.12), (x1+.05, y1+.05, P)), ((cx-hw-.3, cy-.62, P), (cx+hw+.45, cy+.62, 1.95)), ((1.05, -.45, P), (1.92, .68, 1.2)),
                ((-1.7, -1.6, 0), (-1.0, -.92, .46)), ((-.98, -1.82, 0), (-.46, -1.28, .34)), ((.7, -1.72, 0), (1.4, -1.05, .5)), ((1.6, -1.48, 0), (2.2, -.88, .74)),
                ((cx-1.22, .68, P), (cx-.9, .94, 1.7)), ((cx+.9, .68, P), (cx+1.22, .94, 1.7))]


def tc_band(mb, f, v0, th, col, amp=0., waves=3., u0=.04, u1=.96):
    """Fascia o onda tinta sul telo f(u, v), su entrambe le facce."""
    n = L3(28, 16, 8)
    wave = lambda u: v0+amp*(math.sin(u*waves*6.283)+.45*math.sin(u*waves*12.566+1.3))
    for off in (-.012, .012):
        vs = [f(lerp(u0, u1, i/n), wave(lerp(u0, u1, i/n))+d)+Vector((0, off, 0)) for i in range(n+1) for d in (0, th)]
        F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]
        with tint(mb, col): mb.add(vs, F if off < 0 else [q[::-1] for q in F], [uv(PLASTER, tri_wave(i/n*2), .3+.2*d) for i in range(n+1) for d in (0, 1)], [1.]*(2*n+2), mat=3)


def terrace_washline(R):
    """Due pali forcuti e la corda con i teli stesi: crema con l'onda, verde acqua, crema, corallo."""
    mb = MB(); X, H = 1.95, 2.3
    for s in (-1, 1):
        post(mb, R, s*X, 0, H, .09, (s*.09, 0)); stones_foot(mb, R, s*X, 0, 4)
        with tint(mb, SEA_WOOD2): log(mb, R, (s*(X+.4), .12, -.03), (s*(X+.04), .01, .85), .055, .045, wob=.15, seg=2)
    A, B = Vector((-X-.06, 0, H-.13)), Vector((X+.06, 0, H-.13)); SAG = .13
    cord(mb, sag(A, B, SAG), .022)
    zl = lambda x: A.z-SAG*4*((x-A.x)/(B.x-A.x))*(1-(x-A.x)/(B.x-A.x))
    for xa, xb, front, back, col in ((-1.74, -.96, 1.02, .34, '#EBDDBC'), (-.82, -.08, 1.14, .42, TC_TEAL), (.1, .68, .74, .3, '#E3CFA8'), (.83, 1.7, 1.06, .38, TC_CORAL)):
        sd = R.uniform(0, 6); L = front+back+.08
        def f(u, v, xa=xa, xb=xb, front=front, back=back, sd=sd, L=L):
            s = v*L-back-.04; x = lerp(xa, xb, u)
            if s < -.04: y, z, q = .035, zl(x)+s+.04, (-s-.04)/back
            elif s > .04: y, z, q = -.035, zl(x)-s+.04, (s-.04)/front
            else: y, z, q = -s*.875, zl(x)+.025, 0.
            return Vector((x+.035*q*math.sin(sd)-(u-.5)*.05*math.sin(math.pi*q), y+.055*math.sin(u*10+sd)*q, z+.022*math.sin(u*7+sd)*q))
        patched_cloth(mb, R, f, col, [], 10, 22, mat=3)
        at = lambda t, back=back, L=L: (back+.08+t)/L                                              # quota t metri sotto la corda, sul davanti
        if col == '#EBDDBC':
            tc_band(mb, f, at(front-.34), .05/L, TC_TEAL, .055/L, 2.)
            tc_band(mb, f, at(front-.2), .03/L, TC_TEAL, .04/L, 2.)
        else:
            light = '#EBDDBC' if col in (TC_TEAL, TC_CORAL) else TC_CORAL
            tc_band(mb, f, at(front-.17), .045/L, light); tc_band(mb, f, at(front-.08), .022/L, light)
        for u in (.12, .88):                                                                      # mollette di legno
            p = f(u, at(0)-.04/L)
            with tint(mb, TC_TIMBER): plank(mb, R, (p.x, 0, zl(p.x)+.025), (.035, .095, .11), long=2)
    coast_basket(mb, R, 1.35, .25, 0, .27, .3)
    for i, col in enumerate(('#EBDDBC', TC_TEAL)): tc_cushion(mb, (1.35, .25, .27+.055*i), (.34, .27, .08), col, 20-35*i)
    tc_pot(mb, R, -1.6, .12, .18, .32); tc_plant(mb, R, -1.6, .12, .28, .2, .34, bloom=12)
    tufts_at(mb, R, -X-.3, -X+.3, -.25, .3, 0, L3(5, 3, 1)); tufts_at(mb, R, X-.3, X+.3, -.25, .3, 0, L3(5, 3, 1))
    return mb, [((-X-.18, -.14, 0), (-X+.12, .14, H)), ((X-.12, -.14, 0), (X+.18, .14, H)), ((1.07, -.02, 0), (1.63, .52, .4))]


BARE.update(('coast_terrace_nook', 'coast_terrace_ropewinch', 'coast_terrace_washline'))   # selciato: solo i ciuffi messi a mano, niente gonna d'erba
TERRACE_CORNERS = {'coast_terrace_nook': terrace_nook, 'coast_terrace_ropewinch': terrace_ropewinch, 'coast_terrace_washline': terrace_washline}
