# ---------- oggetti di scena di Narrows (tavole 160-167 approvate): banchi del pesce, essiccatoi, forno, sale, vasi, tende, pali dei segnali, braciere, casse
# Quota 0 = piano su cui poggia il pezzo, fronte verso -Y. Legni di mare legati con corda, tele rattoppate verde acqua, crema e corallo.
SEA_WOOD, SEA_WOOD2, CREAM, AQUA, CORAL, SILVER, TERRA_P = '#A67A50', '#8A6542', '#E6D6B0', '#23808A', '#E0633F', '#AEBFC4', '#C9805A'

def post(mb, R, x, y, h, r=.085, lean=(0, 0), fork=True):
    """Palo di legno portato dal mare, un po' storto, con la forcella in cima e la legatura."""
    a, b = Vector((x, y, -.05)), Vector((x+lean[0], y+lean[1], h))
    m = a.lerp(b, .55)+Vector((R.uniform(-.05, .05), R.uniform(-.04, .04), 0))
    with tint(mb, SEA_WOOD):
        log(mb, R, a, m, r*1.12, r, wob=.16, seg=3, ends=(1, 0)); log(mb, R, m, b, r, r*.9, wob=.16, seg=3, ends=(0, 1))
        if fork and C.lod < 2: q = a.lerp(b, .86); log(mb, R, q, q+Vector((R.choice((-.16, .16)), R.uniform(-.05, .05), .24)), r*.55, r*.3, wob=.2, seg=1)
    wrap(mb, b.x, b.y, h-.16, r*1.12, 4)
    return b

def stones_foot(mb, R, x, y, k=5):
    """Sassi con le incrostazioni ai piedi dei pali."""
    for _ in range(L3(k, 3, 2)):
        px, py = x+R.gauss(0, .11), y+R.gauss(0, .11); s = R.uniform(.05, .11)
        with tint(mb, R.choice(('#BCB29E', '#A89F90', '#D2C7AE'))): boulder(mb, R, (px, py, s*.35), (s*1.25, s, s*.8), .12)
        if C.lod == 0:
            for _ in range(3):
                with put(mb, px+R.uniform(-s, s)*.6, py+R.uniform(-s, s)*.6, s*.9), tint(mb, '#EFE6D2'): lathe(mb, [(.022, 0, .8), (.014, .024, 1.1), (.007, .026, .6), (0, .016, .4)], PLASTER, n=6)

def patched_cloth(mb, R, f, col, patches, nu=18, nv=12, mat=0, lift=.006):
    """Telo teso su f(u, v) a due facce, con toppe quadrate di altro colore cucite sopra e il bordo sfrangiato."""
    def face(g, c, n_u, n_v, fl, sh):
        vs = [g(i/n_u, j/n_v) for i in range(n_u+1) for j in range(n_v+1)]; m = n_v+1
        F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n_u) for j in range(n_v)]
        us = [uv(PLASTER, tri_wave(i/n_u*2.1), tri_wave(j/n_v*1.7)) for i in range(n_u+1) for j in range(n_v+1)]
        cs = [sh*(.86+.14*math.sin(i*.9+j*1.7)) for i in range(n_u+1) for j in range(n_v+1)]
        with tint(mb, c): mb.add(vs, [q[::-1] for q in F] if fl else F, us, cs, mat=mat)
    down = Vector((0, 0, lift))
    nu_, nv_ = L3(nu, nu//2, max(3, nu//4)), L3(nv, nv//2, max(2, nv//4))
    face(f, col, nu_, nv_, False, 1.); face(lambda u, v: f(u, v)-down, col, nu_, nv_, True, .72)
    for u0, v0, du, dv, c in patches:
        for sg, fl, sh in ((1, False, 1.), (-2, True, .72)):
            g = lambda u, v, sg=sg: f(u0+du*u, v0+dv*v)+down*sg
            face(g, c, 4, 4, fl, sh)
        if C.lod == 0:   # punti di cucitura
            for i in range(14):
                t = i/14; p = [(t, 0), (1, t), (1-t, 1), (0, 1-t)]
                for a, b in p[i % 4:i % 4+1]:
                    q = f(u0+du*a, v0+dv*b)+down*2.2; cord(mb, [q+Vector((-.015, -.015, 0)), q+Vector((.015, .015, 0))], .004, '#5A432C')

def tassel(mb, R, p, col=CORAL, l=.34):
    """Fiocco di stracci e conchiglia appeso a un capo di corda."""
    p = Vector(p); cord(mb, [p, p+Vector((0, 0, -.14))], .012)
    with tint(mb, col):
        for i in range(L3(7, 4, 2)):
            a = i*.9; q = p+Vector((math.cos(a)*.02, math.sin(a)*.02, -.14)); e = q+Vector((math.cos(a)*.06, math.sin(a)*.06, -l*R.uniform(.6, 1)))
            mb.add([q+Vector((-.018, 0, 0)), q+Vector((.018, 0, 0)), e], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .3, .2), uv(PLASTER, .25, .5)], [1., 1., .8], mat=3)
    with put(mb, p.x, p.y, p.z-.16), tint(mb, '#F1DFC4'): lathe(mb, [(.008, 0, .7), (.045, -.03, 1.1), (.03, -.055, 1), (0, -.06, .9)], PLASTER, n=L3(9, 6, 4))

def fish(mb, R, l=.44, col=SILVER):
    """Pesce intero lungo -Z (testa in alto): corpo affusolato schiacciato, dorso blu, coda a forca, occhio."""
    n, m = L3(12, 7, 4), L3(10, 7, 5); vs, us, cs = [], [], []
    wd = lambda t: (math.sin(math.pi*min(1, t*.88+.04))**.75)*(1-.55*t*t)
    for i in range(n+1):
        t = i/n; w = l*.135*wd(t)
        for k in range(m):
            a = 2*math.pi*k/m; vs.append(Vector((math.cos(a)*w, math.sin(a)*w*.45, -t*l))); us.append(uv(PLASTER, tri_wave(t*2), k/m))
            cs.append(.62 if math.cos(a) > .55 else 1.18-.2*abs(math.cos(a)))
    F = [(i*m+k, (i+1)*m+k, (i+1)*m+(k+1) % m, i*m+(k+1) % m) for i in range(n) for k in range(m)]+[tuple(range(m)), tuple(range(n*m, n*m+m))[::-1]]
    with tint(mb, col): mb.add(vs, F, us, cs)
    with tint(mb, '#7E97A0'):
        for sg in (-1, 1):
            p = [Vector((0, 0, -l*.93)), Vector((sg*l*.15, 0, -l*1.16)), Vector((sg*l*.02, 0, -l*1.05))]
            mb.add(p, [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .1, .1), uv(PLASTER, .4, .1), uv(PLASTER, .2, .4)], [1., .8, .9], smooth=False)
    if C.lod == 0:
        for sg in (-1, 1):
            with put(mb, 0, sg*l*.052, -l*.13, 0, -sg*90), tint(mb, '#1E1A18'): lathe(mb, [(.014, 0, 1), (.010, .006, 1), (0, .008, 1)], PLASTER, n=8)

def fish_row(mb, R, a, b, k, l=.46):
    """Pesci appesi per la coda a una corda tesa."""
    a, b = Vector(a), Vector(b); P_ = sag(a, b, .05); cord(mb, P_, .016)
    for i in range(k):
        t = (i+.5)/k; p = a.lerp(b, t)-Vector((0, 0, .05*4*t*(1-t))); cord(mb, [p, p+Vector((0, 0, -.09))], .008)
        with put(mb, p.x, p.y, p.z-.09, R.uniform(-30, 30), 0, R.uniform(-6, 6)): fish(mb, R, l*R.uniform(.85, 1.1))

def coast_basket(mb, R, x, y, z, r=.3, h=.2, fill=None):
    """Cesto intrecciato a cerchi, con dentro pesci, cozze, conchiglie o sale."""
    with put(mb, x, y, z):
        with tint(mb, '#A87C46'):
            prof = [(r*.72, 0, .6)]
            for i in range(L3(7, 4, 2)):
                k = L3(7, 4, 2); z0 = h*i/k; z1 = h*(i+1)/k; rr = lerp(r*.78, r, (i+.5)/k)
                prof += [(rr*.97, z0, .62), (rr*1.04, (z0+z1)/2, 1.1 if i % 2 else .95), (rr*.97, z1, .62)]
            lathe(mb, prof+[(r*.93, h, .7), (r*.85, h*.8, .45), (0, h*.72, .35)], WOODS[1], n=L3(18, 10, 6), rep=6)
        wrap(mb, 0, 0, h, r*.99, 2, '#B89258')
        if fill == 'fish':
            for i in range(L3(9, 5, 3)):
                with put(mb, R.uniform(-r, r)*.35, R.uniform(-r, r)*.45+.0, h*.86+i*.008, R.uniform(-40, 40)+90, 90):
                    with put(mb, 0, 0, r*.7): fish(mb, R, r*1.35, '#9DB6C4')
        elif fill:
            cols = {'mussel': ('#2F3A5C', '#46527A', '#232A44'), 'shell': ('#E9B9A0', '#F2DCC8', '#D98E78'), 'salt': ('#F6F2EA', '#EDE8DC'), 'weed': ('#3F7A40', '#5C9148', '#B4433C')}[fill]
            for i in range(L3(36, 14, 5)):
                a = R.uniform(0, 6.28); d = R.random()**.5*r*.8; s = r*R.uniform(.11, .19)
                with put(mb, math.cos(a)*d, math.sin(a)*d, h*.74+.11*r*(1-(d/r)**2)*3*R.random(), R.uniform(0, 360), R.uniform(-25, 25)), tint(mb, R.choice(cols)):
                    if fill == 'weed': blade(mb, R, (0, 0, 0), r*.7, r*.2, .7, R.uniform(0, 6.28), 0, .8)
                    else: boulder(mb, R, (0, 0, s*.3), (s*1.5, s, s*.6), .1)

def jar(mb, R, x, y, z, r=.16, col=AQUA, stripe=CREAM, cork=True):
    """Vaso dipinto a fasce con il tappo legato."""
    with put(mb, x, y, z):
        with tint(mb, col): lathe(mb, rounded([(r*.6, 0, .6), (r*.95, r*.35, .9), (r, r*1.1, 1), (r*.55, r*1.85, .95), (r*.5, r*2.05, .9), (r*.64, r*2.15, 1.1), (r*.45, r*2.2, .5)]), PLASTER, n=L3(16, 9, 6))
        for zz in (r*.72, r*1.32):
            with tint(mb, stripe): lathe(mb, [(r*.985, zz, 1), (r*1.035, zz+r*.11, 1.05), (r*.965, zz+r*.22, 1)], PLASTER, n=L3(16, 9, 6))
        if cork:
            with tint(mb, '#9C7247'): lathe(mb, [(r*.42, r*2.14, .8), (r*.38, r*2.45, 1), (0, r*2.47, .9)], WOODS[0], n=L3(10, 7, 5))
            wrap(mb, 0, 0, r*1.98, r*.56, 2)

def table(mb, R, x, y, l, d, h, rz=0):
    """Banco di assi spesse su gambe di tronco."""
    with put(mb, x, y, 0, rz):
        with tint(mb, SEA_WOOD):
            for i in range(3): plank(mb, R, (0, lerp(-d/2, d/2, (i+.5)/3), h), (l+R.uniform(-.06, .06), d/3-.015, .08))
            for sx in (-1, 1):
                for sy in (-1, 1): log(mb, R, (sx*(l/2-.14), sy*(d/2-.08), 0), (sx*(l/2-.14), sy*(d/2-.08), h-.02), .07, wob=.15, seg=2)
                plank(mb, R, (sx*(l/2-.14), 0, h*.35), (.07, d-.1, .08), long=1)

def drape(mb, R, x, y, z, w, d, drop, col, rz=0):
    """Panno buttato sul bordo del banco: piano sopra, pende davanti a falde con l'orlo strappato."""
    ph = R.uniform(0, 6)
    with put(mb, x, y, z, rz):
        def f(u, v):
            px = w*(u-.5); s = v*(d+drop)
            if s <= d: return Vector((px, d/2-s, .048+.006*math.sin(u*23+ph)))
            q = s-d; rag = 1-.22*abs(math.sin(u*17+ph))*(q/drop)
            return Vector((px*(1-.12*q/drop), -d/2-.035-.05*math.sin(u*12+ph)*(q/drop), .048-q*rag))
        patched_cloth(mb, R, f, col, [], 16, 10, mat=0, lift=.004)

def coast_fish_stall(R):
    """Banco del pesce: quattro pali legati, tenda rattoppata, banco con panni, cesti, pesci appesi, reti di conchiglie, lanterna e vasi. 3,4 x 2,2 m."""
    mb = MB(); X, Y = 1.45, .85
    tops = {}
    for sx in (-1, 1):
        for sy, h in ((-1, 2.3), (1, 2.75)):
            tops[sx, sy] = post(mb, R, sx*X, sy*Y, h, .09, (sx*.05, sy*.04)); stones_foot(mb, R, sx*X, sy*Y)
    with tint(mb, SEA_WOOD2):
        for sy, h in ((-1, 2.14), (1, 2.6)): log(mb, R, (-X-.3, sy*Y, h), (X+.3, sy*Y, h), .065, wob=.14, seg=6)
        for sx in (-1, 1): log(mb, R, (sx*X, -Y-.25, 2.22), (sx*X, Y+.2, 2.72), .055, wob=.14, seg=4)
    sd = R.uniform(0, 6)
    def roof(u, v):
        x = lerp(-X-.34, X+.34, u); y = lerp(-Y-.42, Y+.16, v); z = lerp(2.17, 2.74, v)+.085
        sag_ = .13*math.sin(math.pi*u)*math.sin(math.pi*v)+.035*math.sin(u*14+sd)*math.sin(math.pi*v)
        fr = .10*abs(math.sin(u*21+sd)) if v < .04 else 0
        return Vector((x, y, z-sag_-fr))
    patched_cloth(mb, R, roof, AQUA, [(.04, .05, .2, .34, CREAM), (.63, .55, .24, .38, CREAM), (.44, .0, .13, .2, CORAL), (.8, .1, .17, .24, CREAM), (.2, .66, .14, .22, CREAM)], 24, 14)
    for sx in (-1, 1):
        for y, z in ((-Y-.4, 2.18), (Y+.12, 2.72)): tassel(mb, R, (sx*(X+.32), y, z), CORAL if sx*y < 0 else AQUA)
    table(mb, R, 0, -Y+.02, 2.9, .72, .86); table(mb, R, X-.25, .35, 1.3, .55, .9, 90)
    with tint(mb, SEA_WOOD2):
        for i in range(12): plank(mb, R, (lerp(-X+.12, X-.12, i/11), -Y+.33, .42), (.21, .05, .8), long=2)
    drape(mb, R, -.75, -Y+.02, .86, .9, .74, .5, AQUA); drape(mb, R, .45, -Y+.02, .863, .75, .74, .58, CORAL)
    coast_basket(mb, R, -.95, -Y+.02, .93, .34, .17, 'fish'); coast_basket(mb, R, -.12, -Y-.02, .9, .25, .12, 'weed')
    with tint(mb, '#A9804E'): plank(mb, R, (.62, -Y+.05, .93), (.7, .4, .05))
    for i in range(3):
        with put(mb, .45+i*.17, -Y+.05+i*.02, .975, 80+R.uniform(-15, 15), 90), put(mb, 0, 0, .14): fish(mb, R, .3)
    for i in range(5): jar(mb, R, .15+i*.19+R.uniform(-.02, .02), .14+R.uniform(-.06, .06), .0 if i % 2 else .02, R.uniform(.09, .13), R.choice((AQUA, TERRA_P, CREAM)), R.choice((CREAM, CORAL, AQUA)))
    fish_row(mb, R, (-1.0, -Y, 2.02), (-.25, -Y, 2.02), 5, .42)
    for x, k, r in ((.45, 14, .085), (.85, 9, .10), (1.2, 7, .11)):   # reti di molluschi appese
        cord(mb, [Vector((x, -Y, 2.1)), Vector((x, -Y, 1.78))], .012)
        for i in range(L3(k, k//2, 3)):
            a = R.uniform(0, 6.28); d = R.random()*r
            with tint(mb, R.choice(('#D9C59C', '#C8A97E', '#EDE0C2'))): boulder(mb, R, (x+math.cos(a)*d, -Y+math.sin(a)*d, 1.62+R.uniform(-.13, .13)), (.06, .055, .05), .1)
        web(mb, R, lambda u, v, x=x, r=r: Vector((x+math.cos(u*6.283)*r*1.25*math.sin(math.pi*(.12+v*.86)), -Y+math.sin(u*6.283)*r*1.25*math.sin(math.pi*(.12+v*.86)), 1.8-v*.36)), 9, 5, floats=0)
    lantern(mb, R, X+.1, -Y-.16, 1.6); HANG.clear()
    coast_basket(mb, R, -1.05, -.2, 0, .3, .34); coast_basket(mb, R, -1.05, -.2, .33, .27, .3, 'shell'); jar(mb, R, -.45, -Y+.1, 0, .2)
    rope_coil(mb, R, .35, -Y+.05, .03, .24, 3)
    with put(mb, .95, -.2, .02):
        crate(mb, R, .6, .34)
        for i in range(9):
            with tint(mb, R.choice(('#4F6E3C', '#7A5A2E', '#3E5F62'))), put(mb, (i % 3-1)*.15, (i//3-1)*.15, .12): lathe(mb, [(.05, 0, .7), (.055, .2, 1), (.02, .26, 1.1), (.018, .34, .9), (0, .345, .8)], PLASTER, n=L3(9, 6, 4))
    return mb, [((-X-.15, -Y-.4, 0), (X+.15, -Y+.4, .95)), ((X-.52, 0, 0), (X+.15, Y+.1, .95)), ((-1.4, -.45, 0), (-.7, .05, .7))]

def coast_shell_stall(R):
    """Banco dei molluschi: tenda a due teli, cesti di cozze e conchiglie, panno corallo. 2,4 x 1,6 m."""
    mb = MB(); X, Y = .95, .55
    for sx in (-1, 1): post(mb, R, sx*X, Y, 2.35, .08, (sx*.06, .03)); stones_foot(mb, R, sx*X, Y, 6)
    with tint(mb, SEA_WOOD2):
        log(mb, R, (-X-.25, Y, 2.22), (X+.25, Y, 2.22), .055, wob=.15, seg=4); log(mb, R, (-X-.2, -Y-.1, 1.72), (X+.2, -Y-.1, 1.72), .045, wob=.15, seg=4)
        for sx in (-1, 1): log(mb, R, (sx*X, Y, 1.5), (sx*X, -Y-.15, 1.74), .04, wob=.15, seg=2)
    def roof(u, v): return Vector((lerp(-X-.26, X+.26, u), lerp(-Y-.18, Y+.08, v), lerp(1.77, 2.28, v)-.09*math.sin(math.pi*u)*math.sin(math.pi*v)-(.07*abs(math.sin(u*19)) if v < .05 else 0)))
    patched_cloth(mb, R, roof, CREAM, [(.0, .0, .42, .998, AQUA), (.55, .5, .18, .3, CORAL), (.72, .1, .15, .24, AQUA)], 20, 12)
    for sx in (-1, 1): tassel(mb, R, (sx*(X+.2), -Y-.12, 1.72))
    table(mb, R, 0, -.08, 2.1, .7, .68); drape(mb, R, .15, -.08, .68, .5, .72, .48, CORAL)
    coast_basket(mb, R, -.68, .03, .76, .33, .15, 'mussel'); coast_basket(mb, R, .08, .14, .76, .3, .2, 'shell'); coast_basket(mb, R, .72, -.06, .74, .31, .13, 'shell')
    coast_basket(mb, R, -.85, -.62, 0, .26, .24, 'mussel'); coast_basket(mb, R, .82, -.6, 0, .3, .2, 'shell'); jar(mb, R, .45, -.22, .72, .07, AQUA, CREAM, False)
    rope_coil(mb, R, -.3, -.6, .03, .2, 3)
    return mb, [((-X-.15, -.5, 0), (X+.15, .65, .8))]

def coast_drying_rack(R):
    """Essiccatoio: due pali forcuti, due corde con i pesci appesi e il graticcio basso di canne. 2,8 m."""
    mb = MB(); X = 1.3
    for sx in (-1, 1):
        post(mb, R, sx*X, 0, 2.3, .09, (sx*.08, 0)); stones_foot(mb, R, sx*X, .1, 6)
        with tint(mb, SEA_WOOD2): log(mb, R, (sx*(X+.45), R.uniform(-.2, .2), 0), (sx*(X+.03), 0, .7), .07, .05, wob=.2, seg=2)
    cord(mb, sag((-X-.1, 0, 2.2), (X+.1, 0, 2.2), .07), .022); fish_row(mb, R, (-X, 0, 2.0), (X, 0, 2.0), 7, .52)
    with tint(mb, SEA_WOOD):
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*.82, sy*.3-.32, 0), (sx*.82, sy*.3-.32, .4), .05, wob=.15, seg=1)
            log(mb, R, (sx*.82, -.72, .4), (sx*.82, .08, .4), .045, wob=.12, seg=2)
    with tint(mb, '#B99052'):
        for i in range(L3(15, 9, 5)): log(mb, R, (-.95, lerp(-.66, .02, i/(L3(15, 9, 5)-1)), .45), (.95, lerp(-.66, .02, i/(L3(15, 9, 5)-1))+R.uniform(-.02, .02), .45), L3(.022, .035, .05), wob=.12, seg=3)
    for x, rz in ((-.45, 80), (.1, 100), (.55, 75)):
        with put(mb, x, -.33, .50, rz, 90), put(mb, 0, 0, .22): fish(mb, R, .46)
    rope_coil(mb, R, 1.55, -.45, .03, .22, 3); shells_at(mb, R, -1.6, 1.6, -.7, -.25, L3(9, 4, 0))
    return mb, [((-X-.15, -.15, 0), (-X+.15, .15, 2.3)), ((X-.15, -.15, 0), (X+.15, .15, 2.3)), ((-.95, -.72, 0), (.95, .08, .48))]

def coast_clay_oven(R):
    """Forno d'argilla rattoppato con la brace, la piastra col pesce, la legna portata dal mare e la brocca."""
    mb = MB()
    with tint(mb, '#C99A6C'): lathe(mb, rounded([(.62, 0, .6), (.6, .2, .85), (.5, .55, 1.), (.4, .78, 1.05), (.34, .82, .8), (.0, .82, .6)]), PLASTER, n=L3(24, 14, 8), wob=.05)
    with put(mb, 0, -.57, .06):
        mb.add([(math.cos(a)*.22, -.012+abs(math.cos(a))*.03, math.sin(a)*.3) for a in (math.pi*i/10 for i in range(11))], [tuple(range(11))[::-1]], [uv(FIRE, .15+i*.02, .5) for i in range(11)], [.9]*11, smooth=False)
        cord(mb, [Vector((math.cos(a)*.25, -.02+abs(math.cos(a))*.05, math.sin(a)*.33)) for a in (math.pi*i/10 for i in range(11))], .045, '#8A5B40')
        for i in range(L3(14, 7, 3)):
            with tint(mb, R.choice(('#2E2220', '#5A2E20'))): boulder(mb, R, (R.uniform(-.17, .17), R.uniform(-.09, .0), .02), (.05, .045, .04), .2)
    for x, z, c in ((-.42, .3, CORAL), (.38, .45, AQUA)):
        with put(mb, x, -math.sqrt(max(.02, (.53)**2-x*x))-.012, z, math.degrees(math.asin(x/.55))), tint(mb, c): plank(mb, R, (0, 0, 0), (.17, .02, .15))
    with put(mb, 0, 0, .84): lathe(mb, [(.40, 0, .5), (.48, .02, .8), (.50, .075, 1.2), (.45, .065, .6), (0, .045, .45)], IRON, n=L3(24, 14, 8))
    for y, rz in ((-.1, 95), (.13, 82)):
        with put(mb, 0, y, .93, rz, 90), put(mb, 0, 0, .2): fish(mb, R, .42, '#C98B42')
    with tint(mb, '#7A5A3C'):
        for i in range(7): x = -.95+R.uniform(-.12, .12); log(mb, R, (x-.1, R.uniform(-.35, .1), .06+(i//3)*.11), (x+R.uniform(.05, .2), R.uniform(.25, .55), .08+(i//3)*.11), R.uniform(.045, .07), wob=.2, seg=2)
    jar(mb, R, .8, -.1, 0, .17, AQUA, CREAM, False); rope_coil(mb, R, .86, -.55, .02, .12, 2, )
    with put(mb, -.45, -.78, .015, 15):
        with tint(mb, '#B99052'):
            for i in range(9): plank(mb, R, (0, (i-4)*.05, 0), (.65, .046, .016))
        with put(mb, .24, 0, .05, 90, 90), put(mb, 0, 0, .0): fish(mb, R, .44)
    coast_basket(mb, R, .68, .45, 0, .2, .13, 'weed')
    return mb, [((-.62, -.62, 0), (.62, .62, .9))]

def coast_salt_mats(R):
    """Stuoie di canne con i mucchi di sale, le ciotole e la paletta. 2 x 1,4 m."""
    mb = MB()
    for x, y, rz, w, d in ((-.3, .15, 6, 1.3, .9), (.45, -.3, -14, 1.0, .7)):
        with put(mb, x, y, .012+(0 if x < 0 else .012), rz):
            n = L3(22, 11, 4)
            for i in range(n):
                with tint(mb, AQUA if i % 7 in (2, 3) else '#C2A05E'): plank(mb, R, (lerp(-w/2, w/2, (i+.5)/n), 0, 0), (w/n-.006, d+R.uniform(-.05, .05), .018), long=1)
    def mound(x, y, r, h):
        with put(mb, x, y, .03), tint(mb, '#F7F3EA'): lathe(mb, [(r, 0, .82), (r*.72, h*.45, .95), (r*.3, h*.85, 1.1), (0, h, 1.15)], PLASTER, n=L3(18, 10, 6), wob=.16)
        for _ in range(L3(40, 14, 0)):
            a = R.uniform(0, 6.28); d = R.random()**.5*r; s = R.uniform(.012, .028)
            with tint(mb, '#FFFCF4'): boulder(mb, R, (x+math.cos(a)*d, y+math.sin(a)*d, .03+h*max(0, 1-d/r)**.8), (s, s, s), .25)
    mound(-.45, .2, .42, .34); mound(.55, -.3, .3, .21)
    coast_basket(mb, R, -.55, -.42, 0, .26, .13, 'salt'); jar(mb, R, .12, -.52, 0, .075, AQUA, CREAM, False)
    with tint(mb, SEA_WOOD): log(mb, R, (.05, .45, .09), (.42, .25, .07), .03, .025, seg=1); log(mb, R, (-.06, .51, .09), (.06, .445, .09), .085, .06, seg=1, flat=.4)
    shells_at(mb, R, -1.1, 1.1, -.8, .7, L3(10, 4, 0))
    return mb, [((-.95, -.3, 0), (.15, .65, .25))]

def coast_jar_cluster(R):
    """Vasi e bottiglie di salsa di pesce sulla stuoia, attorno a un ceppo."""
    mb = MB()
    with put(mb, 0, 0, .008):
        with tint(mb, '#B99052'):
            for i in range(14): plank(mb, R, (0, (i-6.5)*.075, 0), (1.3, .07, .014))
    with tint(mb, SEA_WOOD): log(mb, R, (-.34, .14, 0), (-.34, .14, .17), .19, wob=.1, seg=1)
    jar(mb, R, -.34, .14, .17, .19); jar(mb, R, .14, .25, .01, .21, CREAM, CORAL); jar(mb, R, .47, .06, .01, .15, AQUA, CREAM); jar(mb, R, -.04, -.18, .01, .2, CREAM, TERRA_P); jar(mb, R, .34, -.27, .01, .14, TERRA_P, AQUA)
    for x, y, s in ((-.12, .28, 1.), (-.48, -.2, .8)):
        with put(mb, x, y, .01, 0, 0, 0, s), tint(mb, '#A8622E'): lathe(mb, rounded([(.09, 0, .6), (.13, .08, .95), (.12, .25, 1.1), (.04, .36, 1), (.035, .5, .9), (.05, .52, 1.2), (0, .525, .8)]), PLASTER, n=L3(14, 9, 6))
    shells_at(mb, R, -.7, .7, -.5, -.35, L3(6, 3, 0)); rope_coil(mb, R, .55, -.33, .02, .11, 2)
    return mb, [((-.55, -.35, 0), (.65, .45, .5))]

def coast_awning(R):
    """Grande vela rattoppata tesa fra pali di legno di mare, con bandierine, conchiglie e stuoie sotto. 3,6 x 2,6 m."""
    mb = MB(); X, Y = 1.7, 1.15
    P_ = {}
    for sx, sy, h in ((-1, -1, 2.35), (1, -1, 2.15), (-1, 1, 2.8), (1, 1, 2.6)):
        P_[sx, sy] = post(mb, R, sx*X, sy*Y, h, .085, (sx*.14, sy*.1)); stones_foot(mb, R, sx*X, sy*Y, 4)
    a, b, c, d = (P_[k]-Vector((0, 0, .14)) for k in ((-1, -1), (1, -1), (-1, 1), (1, 1)))
    def f(u, v):
        p = a.lerp(b, u).lerp(c.lerp(d, u), v)
        inset = .09*math.sin(math.pi*v)*(1-2*u)+0.; iv = .10*math.sin(math.pi*u)*(1-2*v)
        return p+Vector((inset, iv, -.30*math.sin(math.pi*u)*math.sin(math.pi*v)))
    patched_cloth(mb, R, f, CREAM, [(.02, .02, .32, .5, AQUA), (.62, .46, .36, .5, AQUA), (.45, .1, .2, .26, CORAL), (.14, .66, .2, .24, CORAL), (.7, .04, .16, .2, '#C9B68A')], 24, 18)
    for k, e in ((0, (a, b)), (1, (c, d))):
        cord(mb, sag(e[0], e[1], .12), .014)
    for i in range(L3(9, 5, 3)):   # bandierine sul davanti
        t = (i+.5)/L3(9, 5, 3); p = a.lerp(b, t)-Vector((0, .02, .12*4*t*(1-t)))
        with tint(mb, (CORAL, CREAM, AQUA)[i % 3]):
            q = [p+Vector((-.13, 0, 0)), p+Vector((.13, 0, 0)), p+Vector((0, -.03, -.3))]
            mb.add(q, [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .4, .2), uv(PLASTER, .3, .45)], [1., 1., .85], mat=3)
    for k in P_: tassel(mb, R, (P_[k].x, P_[k].y-.1, P_[k].z-.1), AQUA if k[0]*k[1] > 0 else CORAL, .42)
    n = L3(20, 10, 4)
    with put(mb, -.2, .1, .012, 8):
        for i in range(n):
            with tint(mb, (AQUA, CREAM, '#C2A05E', CORAL)[(i*i//3+i) % 4]): plank(mb, R, (lerp(-.9, .9, (i+.5)/n), 0, 0), (1.8/n-.004, 1.2, .016), long=1)
    table(mb, R, .5, .55, 1.1, .45, .42); coast_basket(mb, R, -.7, .55, .03, .28, .3, 'shell'); jar(mb, R, .75, .55, .46, .11); jar(mb, R, .35, .55, .46, .085, TERRA_P, CREAM)
    with tint(mb, AQUA): log(mb, R, (-.55, -.25, .12), (.15, -.3, .12), .11, wob=.08, seg=3)
    wrap(mb, -.2, -.27, .12, .0, 1)
    return mb, [((sx*(X+.07)-.14, sy*(Y+.05)-.14, 0), (sx*(X+.07)+.14, sy*(Y+.05)+.14, 2.4)) for sx in (-1, 1) for sy in (-1, 1)]

def coast_signal_post(R):
    """Palo dei segnali: tronco con gli anelli, campana di bronzo, due bandiere e il mucchio di sassi alla base. 4,2 m."""
    mb = MB()
    post(mb, R, 0, 0, 4.0, .13, (.05, .03)); stones_foot(mb, R, 0, 0, 14)
    for i, z in enumerate((.85, 1.55, 2.3)):
        with tint(mb, '#3A3230'): cord(mb, [Vector((math.cos(a)*.23, math.sin(a)*.23, z+.06*math.cos(a+i*2))) for a in (2*math.pi*k/L3(16, 9, 6) for k in range(L3(17, 10, 7)))], .035, '#57483C')
        wrap(mb, 0, 0, z+.12, .15, 3)
    with tint(mb, SEA_WOOD2): log(mb, R, (-.05, 0, 3.1), (-.75, -.02, 3.42), .06, .04, wob=.15, seg=2)
    cord(mb, [Vector((-.66, -.02, 3.38)), Vector((-.66, -.02, 3.12))], .014)
    with put(mb, -.66, -.02, 2.72):
        with tint(mb, '#B08A45'): lathe(mb, rounded([(.19, 0, .8), (.16, .05, 1.1), (.12, .16, 1), (.10, .28, 1.15), (.045, .36, 1), (0, .38, .9)]), IRON, n=L3(18, 11, 7))
        with tint(mb, '#3A2E24'): boulder(mb, R, (0, 0, -.02), (.05, .05, .05), .05)
    tassel(mb, R, (-.66, -.02, 2.72), CORAL, .3)
    for z, col, l in ((3.95, AQUA, 1.15), (3.45, CORAL, .9)):
        sd = R.uniform(0, 6)
        def flag(u, v, z=z, l=l, sd=sd): return Vector((.1+l*u, .09*math.sin(u*7+sd)*u, z-v*.44*(1-.45*u)-.08*u*u+.03*math.sin(u*9+sd)*u-(.16*u*u*(1-abs(v-.5)*2) if u > .86 else 0)*0))
        patched_cloth(mb, R, flag, col, [(.14, .3, .5, .16, CREAM)], 14, 6, mat=3)
    return mb, [((-.3, -.3, 0), (.3, .3, 1.2))]

def coast_brazier(R):
    """Braciere alto a cesta di legno e ferro su tre gambe, con la brace accesa e i panni legati."""
    mb = MB()
    for i in range(4):
        a = math.pi/4+i*math.pi/2; c, s = math.cos(a), math.sin(a)
        with tint(mb, SEA_WOOD): log(mb, R, (c*.55, s*.55, 0), (c*.3, s*.3, .9), .075, .065, wob=.15, seg=2); log(mb, R, (c*.3, s*.3, .9), (c*.46, s*.46, 1.72), .06, .045, wob=.15, seg=2)
        stones_foot(mb, R, c*.55, s*.55, 3)
    for z, r in ((.42, .42), (.95, .34), (1.3, .39), (1.62, .45)):
        with tint(mb, '#B08A62'): lathe(mb, [(r*.97, z-.035, .8), (r*1.04, z, 1.15), (r*.97, z+.035, .8), (r*.9, z, .6), (r*.97, z-.035, .8)], WOODS[0], n=L3(20, 12, 8))
        wrap(mb, 0, 0, z+.07, r, 2)
    for i in range(L3(12, 8, 5)):
        a = i*2*math.pi/L3(12, 8, 5)
        with tint(mb, '#C49A6C'): log(mb, R, (math.cos(a)*.31, math.sin(a)*.31, .98), (math.cos(a)*.44, math.sin(a)*.44, 1.68), .028, wob=.1, seg=1)
    with put(mb, 0, 0, .98), tint(mb, '#B5784F'): lathe(mb, [(0, 0, .7), (.3, .02, 1.), (.36, .34, 1.2)], PLASTER, n=L3(14, 9, 6))
    for i in range(L3(22, 10, 5)):
        a = R.uniform(0, 6.28); d = R.random()**.5*.28
        with tint(mb, R.choice(('#FFC060', '#FF8A38', '#C8462A'))):
            with put(mb, math.cos(a)*d, math.sin(a)*d, 1.33+R.uniform(0, .1)): lathe(mb, [(.075, 0, 1), (.05, .06, 1), (0, .08, 1)], FIRE, n=5)
    for i in range(L3(7, 5, 3)):
        a = R.uniform(0, 6.28); d = R.random()*.17; h = R.uniform(.28, .55); p = Vector((math.cos(a)*d, math.sin(a)*d, 1.38))
        for sg in (0, math.pi/2):
            s = Vector((math.cos(a+sg), math.sin(a+sg), 0))*.085
            mb.add([p-s, p+s, p+Vector((R.uniform(-.08, .08), R.uniform(-.08, .08), h))], [(0, 1, 2), (2, 1, 0)], [uv(FIRE, .6, .2), uv(FIRE, .8, .2), uv(FIRE, .7, .9)], [1., 1., 1.])
    drape(mb, R, .02, -.44, 1.6, .34, .05, .65, CREAM); tassel(mb, R, (.42, -.2, 1.62)); tassel(mb, R, (-.42, -.2, 1.62), AQUA)
    return mb, [((-.5, -.5, 0), (.5, .5, 1.75))]

def coast_sea_chest(R):
    """Baule dipinto con la tela legata, due barili verde acqua, sacchi e galleggianti di vetro."""
    mb = MB()
    def chest(x, y, rz, w, d, h, col):
        with put(mb, x, y, 0, rz):
            with tint(mb, col):
                for i in range(3): plank(mb, R, (0, -d/2, h*(i+.5)/3), (w, .045, h/3-.012)); plank(mb, R, (0, d/2, h*(i+.5)/3), (w, .045, h/3-.012))
                for sx in (-1, 1): plank(mb, R, (sx*w/2, 0, h/2), (.05, d, h), long=1)
            with tint(mb, SEA_WOOD):
                for i in range(7):
                    a = math.pi*(i+.5)/7; plank(mb, R, (0, -math.cos(a)*d/2, h+math.sin(a)*d*.34), (w+.03, d*.235, .05), Matrix.Rotation(math.pi/2-a if a < math.pi/2 else math.pi/2-a, 4, 'X'))
            for sx in (-.36, .36):
                with tint(mb, '#4A423C'): plank(mb, R, (sx*w, -d/2-.03, h/2), (.075, .02, h+.04), long=2)
                cord(mb, [Vector((sx*w, -d/2-.045, 0))]+[Vector((sx*w, -math.cos(a)*(d/2+.045), h+math.sin(a)*(d*.34+.05))) for a in (math.pi*i/8 for i in range(9))]+[Vector((sx*w, d/2+.045, 0))], .02)
            with tint(mb, '#B08A45'): plank(mb, R, (0, -d/2-.035, h*.78), (.13, .02, .17))
    chest(-.35, .05, 8, .95, .56, .48, AQUA)
    with tint(mb, CREAM): log(mb, R, (-.72, .02, .76), (-.02, .11, .76), .11, wob=.07, seg=4)
    for x, c in ((-.55, '#6E4A32'), (-.2, '#6E4A32')): wrap(mb, x, .06, .76, .12, 2)
    for x, y, s in ((.5, .18, 1.), (.72, -.28, .82)):
        with put(mb, x, y, 0, R.uniform(0, 360), 0, 0, s):
            barrel(mb, R, .28, .66, col=AQUA)
            with tint(mb, CREAM): lathe(mb, [(.285, .29, 1), (.30, .34, 1.05), (.285, .39, 1)], PLASTER, n=L3(12, 8, 6))
    for x, y, r in ((-.95, -.35, .14), (-.68, -.48, .11), (.2, -.45, .09)):
        with put(mb, x, y, 0), tint(mb, R.choice(('#4FA9A2', '#7FBFC0', '#3E8C86'))): lathe(mb, rounded([(0, 0, .5), (r*.8, r*.35, .9), (r, r, 1.1), (r*.75, r*1.7, 1.25), (0, r*2, 1.35)]), PLASTER, n=L3(16, 9, 6))
        for k in range(2): cord(mb, [Vector((x+math.cos(a)*r*1.02*(1 if k == 0 else 0), y+math.cos(a)*r*1.02*(0 if k == 0 else 1), r+math.sin(a)*r*1.02)) for a in (2*math.pi*i/12 for i in range(13))], .009)
    with put(mb, .1, .5, 0), tint(mb, '#C3A878'): lathe(mb, rounded([(.2, 0, .6), (.26, .14, .95), (.2, .38, 1.1), (.07, .48, .9), (.1, .55, 1.1), (0, .54, .7)]), PLASTER, n=L3(16, 10, 6), wob=.08)
    wrap(mb, .1, .5, .47, .08, 2); rope_coil(mb, R, -.15, -.5, .02, .17, 3)
    return mb, [((-.85, -.25, 0), (.1, .4, .7)), ((.22, -.5, 0), (1.0, .46, .66))]

def grassy(fn):
    """Qualche ciuffo di giunco ai piedi: lega l'oggetto alla sabbia (e il kit vuole la superficie dell'erba)."""
    def go(R):
        mb, boxes = fn(R)
        xs = [v for b in boxes for v in (b[0][0], b[1][0])]; ys = [v for b in boxes for v in (b[0][1], b[1][1])]
        for _ in range(L3(5, 3, 2)):
            x = R.choice((min(xs)-.08, max(xs)+.08))+R.uniform(-.05, .05); y = R.uniform(min(ys), max(ys))
            for _ in range(L3(9, 5, 2)): blade(mb, R, (x+R.gauss(0, .05), y+R.gauss(0, .05), 0), R.uniform(.14, .32), L3(.022, .032, .06), R.uniform(.15, .5), R.uniform(0, 6.28), 0, .7)
        return mb, boxes
    return go
PROPS_N = {"coast_fish_stall": coast_fish_stall, "coast_shell_stall": coast_shell_stall, "coast_drying_rack": coast_drying_rack, "coast_clay_oven": coast_clay_oven,
           "coast_salt_mats": coast_salt_mats, "coast_jar_cluster": coast_jar_cluster, "coast_awning": coast_awning, "coast_signal_post": coast_signal_post,
           "coast_brazier": coast_brazier, "coast_sea_chest": coast_sea_chest}
PROPS_N = {n_: grassy(f_) for n_, f_ in PROPS_N.items()}
