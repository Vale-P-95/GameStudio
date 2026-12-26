# Mulino di legno su palo delle Pianure (fuori: post_mill in village_kit/structures.py): una cabina di tavole che gira tutta intera attorno al palo.
# Forza: pale -> albero coricato -> ruota grande (40 denti) -> rocchetto (10 fuselli) -> macina corridora -> bocchetta -> sacco. La coda dell'albero tira su i sacchi.
O82_X, O82_Y, O82_H, O82_ZR = 3.70, 3.30, 2.75, 4.60                                                  # mezza pianta, imposta e colmo del tetto
O82_ZS, O82_YW = 3.32, 2.25                                                                           # asse delle pale, piano della ruota grande
O82_S, O82_SY, O82_SX = 1.25, .95, 1.10                                                               # soppalco di carico: quota, bordo davanti, fianco destro
O82_BLUE = ('#7EB0CC', '#70A4C2', '#90BCD2', '#6698B8', '#86B4C6', '#9CC4D4')
O82_ROOF = ('#CDB48C', '#BEA47C', '#D8C09A', '#B29872')
O82_FLOOR = ('#CDB48C', '#C2A780', '#D8C29C', '#B89C74', '#C9B08A')
O82_WOOD, O82_DARK, O82_PALE = '#A07C54', '#7A583A', '#D2B282'
O82_GRAIN, O82_FLOUR = '#E4B040', '#F6EEDC'
O82_W8 = ('#C4502E', '#E4B040', '#5E8A4E', '#F0E2BC', '#3E7E92', '#D88A3A', '#8A5A78', '#8FB8C4')      # gli otto venti, un colore ciascuno: palo, quadrante e nastri
O82_G6 = (('#E4B040', '#F2D078'), ('#B0602E', '#CE8448'), ('#E8D6A4', '#F6EACA'), ('#8E9A5E', '#B0B880'), ('#5E4234', '#80604A'), ('#D08E34', '#E8B45E'))


def o82_top(x):
    """Quota della falda curva: guscio a chiglia, ripido in gronda e dolce verso il colmo."""
    return O82_H+(O82_ZR-O82_H)*max(0., 1-abs(x)/O82_X)**.75


def o82_rib(t, s, k=0.):
    """Punto della falda s (-1, 1) a t = 0 gronda, 1 colmo; k = distanza verso dentro."""
    f = lambda t: Vector((s*O82_X*(1-t**1.6), 0, O82_H+(O82_ZR-O82_H)*t**1.2))
    p = f(t)
    d = (f(min(1, t+.02))-f(max(0, t-.02))).normalized()
    return p+Vector((-d.z*-s*-1, 0, -abs(d.x)))*k if k else p


def o82_wall(m, R, w, top, holes=(), slits=()):
    """Parete di tavole azzurre sbiadite; dalle fessure larghe entra la luce a lame."""
    S = sorted(slits)
    x = 0.
    E = sorted(e for h in holes for e in h[:2])
    while x < w-.012:
        b = x+.235*R.uniform(.75, 1.2)
        b = next((e for e in E if x+.02 < e < b+.06), b)
        if S and b > S[0][0]-.10:
            b = S[0][0]
        b = w if w-b < .08 else b
        zt = max(top(x), top(b))+.01
        P = [(0., zt)]
        for h0, h1, z0, z1 in holes:
            if h0-.001 < (x+b)/2 < h1:
                P = [(0., z0), (z1, zt)]
        c = R.choice(O82_BLUE)
        for z0, z1 in P:
            if z1-z0 < .03:
                continue
            with tint(m, '#46545A'):
                quad(m, [(x-.01, .035, z0), (b+.01, .035, z0), (b+.01, .035, z1), (x-.01, .035, z1)], PLASTER, .7)
            j = [z0]+([O82_H] if z1 > O82_H+.25 else [])+[z1]
            for q0, q1 in zip(j, j[1:]):
                box(m, R, ((x+b)/2, 0, (q0+q1)/2), (b-x-.009, .042, q1-q0), c, 2, bev=.008)
                if R.random() < .3:                                                                   # nodi e chiodi
                    soft(m, ((x+b)/2+R.uniform(-.05, .05), -.021, lerp(q0, q1, R.uniform(.2, .8))), (.030, .008, .042), '#5E727A', 2, 0, 9, 5)
        x = b
        if S and abs(x-S[0][0]) < .001:
            t, z0, z1 = S.pop(0)
            g = .024
            zm = lerp(z0, z1, .58)
            with tint(m, '#46545A'):
                quad(m, [(x, .034, 0), (x+g, .034, 0), (x+g, .034, top(x)), (x, .034, top(x))], PLASTER, .7)
            with glow(m, '#FFF0C0'):
                for a, e in ((z0, zm-.05), (zm+.05, z1)):
                    quad(m, [(x, .015, a), (x+g, .015, a), (x+g*.7, .015, e), (x+g*.2, .015, e)], PLASTER, 1.)
            WINDOWS.append((m.M @ Matrix.Translation((x+g/2, -.02, z0)), .13, z1-z0))
            x += g


def o82_roof(rm, R):
    """Tetto a chiglia: tavole lungo il colmo, centine curve, arcarecci, trave di colmo."""
    m = rm.g['Ceiling']
    n = 15
    for s in (-1, 1):
        for fl in (False, True):
            with tint(m, '#5A5046'):
                sheet(m, lambda u, v: Vector((s*(O82_X+.10)*(1-v**1.6), lerp(-O82_Y-.1, O82_Y+.1, u), O82_H+.02+(O82_ZR+.05-O82_H)*v**1.2)), 4, 24, PLASTER, .7, lambda u, v: (.3, .3), flip=fl)
        for i in range(n):
            p, q = o82_rib(i/n, s), o82_rib((i+1)/n, s)
            v = q-p
            J = [-O82_Y]+sorted(R.uniform(-1.9, 1.9) for _ in range(2))+[O82_Y]
            with put(m, (p.x+q.x)/2, 0, (p.z+q.z)/2, 0, 0, -math.degrees(math.atan2(v.z, v.x))):
                for a, b in zip(J, J[1:]):
                    box(m, R, (0, (a+b)/2, 0), (v.length-.007, b-a-.006, .040), R.choice(O82_ROOF), 1, bev=.007)
        for y in (-3.19, -2.15, -1.10, 0., 1.22, 3.10):
            P = [o82_rib(i/9, s, .07)+Vector((0, y, 0)) for i in range(10)]
            for a, b in zip(P, P[1:]):
                e = (b-a)*.05
                seg(m, R, a-e, b+e, (.125, .135), O82_WOOD, .018)
        for t in (.45, .74):
            p = o82_rib(t, s, .055)
            box(m, R, (p.x, 0, p.z), (.10, 2*O82_Y, .10), O82_DARK, 1, Matrix.Rotation(s*math.radians(30), 4, 'Y'), .014)
    box(m, R, (0, 0, O82_ZR-.075), (.13, 2*O82_Y, .13), O82_DARK, 1, bev=.02)


def o82_frame(m, R, w, xs, hz=()):
    """Ritti, trave di gronda, soglia, saette."""
    for x in xs:
        box(m, R, (x, -.07, O82_H/2), (.15, .15, O82_H), O82_WOOD, 2, bev=.022)
    box(m, R, (w/2, -.08, O82_H-.07), (w, .18, .18), O82_WOOD, 0, bev=.026)
    for a, b in hz:
        box(m, R, ((a+b)/2, -.055, .07), (b-a, .12, .14), O82_WOOD, 0, bev=.018)
    for x in xs:
        for s in (-1, 1):
            if .5 < x+s*.55 < w-.5 or (0 < x+s*.55 < w and x in (xs[0], xs[-1])):
                curve_seg(m, R, (x+s*.05, -.08, O82_H-.72), (x+s*.10, -.08, O82_H-.30), (x+s*.50, -.08, O82_H-.14), (.085, .085), O82_WOOD)


def o82_view(m, R, w, z0, z1):
    """La campagna dalla porta di dietro: grano, colline, il solco tondo che la coda ha scavato girando, e il timone col suo rotino."""
    WINDOWS.append((m.M @ Matrix.Translation((0, 0, z0)), w, z1-z0))
    o = getattr(m, 'sky', False)
    m.sky = True
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a, b))
    C = [hx(c) for c in ('#F7E6BC', '#79AFD6', '#93A98C', '#C49A78', '#DDAE48', '#B98834', '#EBD7A2', '#7E9A4C', '#FFFFFF')]
    W, D, Z0, Z1 = 4.4, 1.30, -.30, 3.10

    def col(u, v):
        x, z = W*(u-.5), lerp(Z0, Z1, v)
        hz = 1.42
        g1, g2 = hz+.13+.09*math.sin(x*1.9+1)+.05*math.sin(x*4.7), hz+.02+.03*math.sin(x*3+2)
        k = n3((x*.9, z*3.2, 4), 1.)+.5*n3((x*2.4, z*6, 9), 1.)
        sky = mix(mix(C[0], C[1], (z-hz-.1)*1.1), C[8], (k-.10)*2.2)
        hill = mix(C[2], C[3], .5+.5*math.sin(x*1.3+.4))
        if z > g2:
            return mix(hill, sky, (z-g1)/.045+.5)
        t = (hz-z)/1.7
        e = ((x+.15)/1.55)**2+((z-.40)/.62)**2                                                         # solco della coda
        c = mix(C[4], C[5], .5+.9*n3((x*(5-3*t), z*(26-18*t), 2), 1.))
        if e < 1.15:
            c = mix(C[7], C[4], .35+.9*n3((x*4, z*9, 6), 1.))
        if .86 < e < 1.18:
            c = mix(C[6], C[5], .25+.6*n3((x*7, z*13, 6), 1.))
        return c
    try:
        nx, nz = 150, 120
        with glow(m, '#FFFFFF'):
            m.t = None
            m.add([(W*(i/nx-.5), D, lerp(Z0, Z1, j/nz)) for j in range(nz+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],
                  [uv(PLASTER, .4, .4)]*((nx+1)*(nz+1)), [col(i/nx, j/nz) for j in range(nz+1) for i in range(nx+1)], smooth=False)
    finally:
        m.sky = o
    a, b = Vector((.05, .16, .62)), Vector((-.42, 1.16, 1.02))                                        # il timone: esce da sotto il pavimento e va a terra
    with glow(m, '#8E6C48'):
        turn_ = m.M.copy()
        tube(m, [a, a.lerp(b, .5)+Vector((0, 0, -.02)), b], .075, .030, '#8E6C48', 14, W_PAINT[1])
        for s in (-1, 1):                                                                             # tiranti dai fianchi della scala
            tube(m, [(s*.42, .16, .66), a.lerp(b, .62)], .016, .010, '#A8845A', 7, W_PAINT[1], 2)
        ring_rod(m, tuple(b+Vector((0, .02, -.065))), .070, .013, '#5E4630', 22, 'y')
        for i in range(3):
            q = 1.0472*i
            rod(m, tuple(b+Vector((.07*math.cos(q), .02, -.065+.07*math.sin(q)))), tuple(b+Vector((-.07*math.cos(q), .02, -.065-.07*math.sin(q)))), .007, '#6E5438', n=6)
        for i in range(4):                                                                            # pali d'ormeggio lungo il solco, uno con la catena
            p = (-1.15+.62*i, 1.18, .82+.03*(i % 2))
            rod(m, p, (p[0], p[1], p[2]+.13), .020, '#7A5C3E', .017, 9)
        tube(m, [tuple(b+Vector((.03, 0, -.02))), (-.18, 1.17, .92), (.09, 1.16, .90)], .007, None, '#5E5A5E', 5, PLASTER, 4)
    m.M = turn_


def o82_leaf(m, R, x, z, w, h):
    """Il battente alto della porta di dietro, aperto contro la parete e dipinto: un sole-girandola con gli otto venti e due spighe."""
    with put(m, x, -.075, z):
        n = 5
        for i in range(n):
            box(m, R, (-w/2+w*(i+.5)/n, 0, h/2), (w/n-.006, .040, h), '#E6CE96' if i % 2 else '#DDC287', 2, bev=.008)
        for zz in (.13, h-.13):
            box(m, R, (0, -.026, zz), (w-.04, .030, .10), '#C4502E', 0, bev=.010)
            for s in (-1, 1):
                b41_nail(m, (s*w*.38, -.044, zz), .024)
        c = (0, -.028, h*.54)
        for i in range(8):                                                                            # petali del vento
            with put(m, *c, 0, 0, 45*i):
                with tint(m, O82_W8[i]):
                    P = [(.075, 0, 0), (.15, 0, -.052), (.285, 0, .0), (.17, 0, .030)]
                    quad(m, P if True else P[::-1], PLASTER, 1.)
        turn_y_at(m, (0, -.034, h*.54), .070, .016, O82_GRAIN)
        for s in (-1, 1):
            a40_wheat(m, [(s*.31, -.024, .26), (s*.33, -.024, .48), (s*.29, -.024, .70)], [(0, -1, 0)]*3, '#C98A2E', .62, 6)
        for zz in (.20, h-.22):                                                                       # cardini
            box(m, R, (w/2-.10, -.045, zz), (.26, .012, .045), IRONC, 0, bev=.004)
            rod(m, (w/2+.022, -.01, zz-.05), (w/2+.022, -.01, zz+.05), .016, IRONC)


def p_o82_post(R):
    """Il palo: tronco d'albero intero, cerchi, collare di mensole che porta la trave trasversale; attorno il tavolato gira su un anello con la freccia di ferro."""
    mb = MB()
    turn(mb, [(.385, -.02, .4), (.375, .012, .5), (.30, .014, .4)], '#2E2620', reg=PLASTER, n=40)        # il vuoto fra pavimento e palo
    prof = [(0, -.05, .4), (.335, -.05, .5), (.335, .05, .72)]+[(.330-.030*i/9+.006*(-1)**i, 0.05+2.38*i/9, .88+.10*(i % 2)) for i in range(1, 10)]+[(0, 2.44, .8)]
    turn(mb, prof, '#B08C60', reg=W_PAINT[3 % len(W_PAINT)], n=48, wob=.045)
    for i in range(16):                                                                               # fenditure lunghe del legno stagionato
        a = 22.5*i+R.uniform(-7, 7)
        z = R.uniform(.12, .9)
        P = [(*b41_xy(.327-.014*(z+q)/1., a+3*math.sin(q*3+i)), z+q) for q in (0, .28, .56, .84)]
        tube(mb, P, .0075, .004, '#5E442E', 5, W_PAINT[1], 3)
    for z in (.30, 1.28, 1.86):
        turn(mb, [(.318, z-.040, .6), (.342, z-.034, 1), (.340, z+.034, 1), (.314, z+.040, .7)], '#5A585E', reg=PLASTER, n=40)
        for i in range(8):
            b41_nail(mb, (*b41_xy(.343, 45*i+20), z), .028, '#7C7A80')
    turn(mb, [(.300, .70, .7), (.334, .705, 1), (.332, .915, 1), (.296, .92, .8)], '#EADFC4', reg=PLASTER, n=40)          # fascia bianca coi colori dei venti
    for i in range(8):
        with put(mb, *b41_xy(.334, 45*i), .81, 45*i+90):
            with tint(mb, O82_W8[i]):
                quad(mb, [(-.085, -.006, 0), (0, -.012, -.085), (.085, -.006, 0), (0, -.012, .085)], PLASTER, 1.)
            soft(mb, (0, -.006, -.018), (.036, .020, .036), '#C99A3E', 2, 0, 9, 6)
    for i in range(16):                                                                               # anello di tavole che gira col mulino: olio e usura
        a = 22.5*i
        b41_sec(mb, .385, .62, a+.3, a+22.2, .000, .030, ('#A8865C', '#B8966A', '#9C7A52')[i % 3], 3)
        soft(mb, (*b41_xy(.505, a+11.25), .026), (.026, .026, .012), IRONC, 2, 0, 7, 5)
    turn(mb, [(.62, .0, .6), (.645, .0, .8), (.640, .034, 1), (.615, .036, 1)], O82_DARK, reg=W_PAINT[1], n=44)
    with put(mb, 0, 0, 0, -60):                                                                       # freccia di ferro: punta il colore di oggi
        b41_prism(mb, [(.60, -.028, .030), (.60, .028, .030), (.44, .045, .030), (.44, -.045, .030)], [(.60, -.022, .052), (.60, .022, .052), (.44, .040, .052), (.44, -.040, .052)], '#4A484E', PLASTER)
        tube(mb, [(.52, 0, .045), (.47, 0, .30), (.42, 0, .60), (.372, 0, .72)], .015, .010, '#4A484E', 9, PLASTER, 4)
        soft(mb, (.366, 0, .705), (.055, .050, .05), '#C4502E', 2, 0, 10, 7)
    for a in (0, 180):                                                                                # mensole sotto la trave
        with put(mb, 0, 0, 0, a):
            curve_seg(mb, R, (.27, 0, 1.92), (.46, 0, 2.30), (.98, 0, 2.43), (.15, .15), O82_DARK, 7)
    b41_octo(mb, .27, .39, 2.32, 2.48, ('#8A6A48', '#7C5C3E', '#96764E'))
    return mb


def p_o82_crown(R):
    """La trave trasversale: rovere spesso in mezzo e sottile ai capi, staffe di ferro; tutta la cabina e' appesa qui."""
    mb = MB()
    L = O82_X-.02
    n = 8
    for s in (-1, 1):
        for i in range(n):
            x0, x1 = L*i/n, L*(i+1)/n
            h0, h1 = (lerp(.20, .14, (x/L)**1.5) for x in (x0, x1))
            d0, d1 = (lerp(.21, .15, (x/L)**1.5) for x in (x0, x1))
            c = 2.68
            v = lambda x, d, h: [(s*x, -d, c-h), (s*x, d, c-h), (s*x, d, c+h), (s*x, -d, c+h)]
            b41_prism(mb, v(x0, d0, h0), v(x1, d1, h1), '#A07C54')
        for x in (.44, 1.30):
            h, d = lerp(.20, .14, (x/L)**1.5)+.008, lerp(.21, .15, (x/L)**1.5)+.008
            for a, b in (((s*x, -d, 2.68-h), (s*x, -d, 2.68+h)), ((s*x, d, 2.68-h), (s*x, d, 2.68+h)), ((s*x, -d, 2.68+h), (s*x, d, 2.68+h)), ((s*x, -d, 2.68-h), (s*x, d, 2.68-h))):
                seg(mb, R, a, b, (.075, .016) if a[2] == b[2] else (.016, .075), '#55535A', .003)
            for z in (-.12, .12):
                b41_nail(mb, (s*x, -d-.008, 2.68+z), .036, '#7C7A80')
        x = s*(O82_X-.14)                                                                             # la trave di fianco che pende dalla trasversale
        box(mb, R, (x, 0, 2.44), (.19, 2*O82_Y-.1, .22), O82_WOOD, 1, bev=.03)
        for q in (-1, 1):
            curve_seg(mb, R, (x, q*1.0, 2.34), (x, q*.35, 2.28), (x-s*.02, q*.12, 1.72), (.11, .11), O82_DARK, 6)
        box(mb, R, (x+s*.01, 0, 1.44), (.17, .20, 1.85), O82_WOOD, 2, bev=.024)
        for q in (-.045, .045):                                                                       # tiranti di ferro
            rod(mb, (x-s*.10, q, 2.05), (x-s*.10, q, 2.72), .012, IRONC)
    for z, q in ((2.68, 0),):
        for i in range(5):
            tube(mb, [(-1.1+.55*i, -.216, z-.07+.04*(i % 2)), (-.85+.55*i, -.218, z-.05+.03*(i % 3)), (-.62+.55*i, -.216, z-.08)], .006, .003, '#5E442E', 5, W_PAINT[1], 3)
    return mb


def p_o82_windshaft(R):
    """Albero delle pale, ruota grande coi denti verso la macina, ceppo di freno, leva col sasso, travi di petto e di coda."""
    mb = MB()
    zs, yw = O82_ZS, O82_YW
    b41_shaft(mb, (0, 3.46, zs), (0, -.10, zs), .175, '#6E4E32', (.05, .22, .47, .70, .97), 24)
    b41_shaft(mb, (0, -.08, zs), (0, -.36, zs), .075, '#54525A', (), 18)
    with put(mb, 0, yw, zs, 0, 90):                                                                   # locale: z verso -Y, y verso l'alto
        b41_wheel(mb, R, .78, 1.0, -.09, .09, '#9A683E', 16, 8, .29, .13, .09)
        b41_teeth(mb, R, 40, 270+4.5, .905, .125, .085, .200, .088, col='#D8AE70', face=True, tip=.66)
        for i in range(4):                                                                            # croce di razze doppie
            with put(mb, 0, 0, 0, 90*i+22.5):
                box(mb, R, (.52, 0, .068), (.60, .055, .045), '#B4844E', 0, bev=.010)
        for i in range(10):                                                                           # ceppi del freno, legati da un ferro
            a0, a1 = lerp(-18, 202, i/10), lerp(-18, 202, (i+1)/10)
            b41_sec(mb, 1.012, 1.078, a0+.7, a1-.7, -.062, .062, ('#C8A06A', '#BC925C', '#D2AC78')[i % 3], 4)
        b41_sec(mb, 1.078, 1.090, -20, 204, -.030, .030, '#55535A', 40, PLASTER)
        for i in range(11):
            b41_nail(mb, (*b41_xy(1.088, lerp(-14, 198, i/10)), .012), .026, '#7C7A80')
        for a in range(0, 360, 45):                                                                   # cunei del mozzo
            box(mb, R, (*b41_xy(.24, a), .15), (.09, .05, .16), '#C08A4E', 0, Matrix.Rotation(math.radians(a), 4, 'Z'), .010)
    lx = -1.28                                                                                        # leva del freno
    seg(mb, R, (lx, 3.22, 2.93), (lx, .78, 2.80), (.105, .125), '#9A7650', .024)
    rod(mb, (lx-.13, 3.02, 2.92), (lx+.13, 3.02, 2.92), .026, IRONC)
    e = b41_xy(1.085, 203)
    seg(mb, R, (e[0], yw, zs+e[1]+.03), (lx+.03, yw, 2.88), (.05, .016), '#55535A', .003)
    e = b41_xy(1.085, -20)
    seg(mb, R, (e[0], yw, zs+e[1]+.03), (1.20, yw+.0, 2.72), (.05, .016), '#55535A', .003)
    box(mb, R, (1.22, 2.72, 2.70), (.13, 1.12, .13), O82_WOOD, 1, bev=.02)
    tube(mb, [(lx, .86, 2.74), (lx+.01, .86, 2.45), (lx, .86, 2.20)], .015, col=ROPE, n=8, reg=PLASTER)
    lash(mb, (lx, .86, 2.80), .088, (0, 1, 0), 4, .013)
    soft(mb, (lx, .86, 1.90), (.23, .20, .27), '#A89C8C', 2.7, .10, 18, 11, S_PAINT[0])                # il sasso che tiene chiuso il freno
    for q in (0, 90):
        with put(mb, lx, .86, 0, q):
            tube(mb, [(.03, 0, 2.21), (.112, 0, 2.06), (.09, 0, 1.915), (0, 0, 1.888), (-.09, 0, 1.915), (-.112, 0, 2.06), (-.03, 0, 2.21)], .009, col=ROPE, n=6, reg=PLASTER, k=4)
    for y, L, z in ((3.10, 3.42, 3.00), (-.20, 3.42, 3.015)):                                         # trave di petto e trave di coda
        zz = z if y > 0 else zs-.075-.10
        box(mb, R, (0, y, zz-.02), (2*L, .23, .24), O82_WOOD, 0, bev=.032)
        r = .19 if y > 0 else .085
        for s in (-1, 1):
            box(mb, R, (s*(r+.06), y, zz+.17), (.12, .20, .22), O82_DARK, 2, bev=.016)
        turn_ = [(r, -.09, .7), (r+.035, -.085, 1), (r+.035, .085, 1), (r, .09, .7)]
        with put(mb, 0, y, zs, 0, 90):
            turn(mb, turn_, '#B8904A', reg=PLASTER, n=28)
    for s in (-1, 1):
        box(mb, R, (s*.75, -.10, 2.74), (.15, .17, .30), O82_WOOD, 2, bev=.018)
    for y in (.50, .57, .64):                                                                         # la fune dei sacchi, avvolta sulla coda dell'albero
        ring_rod(mb, (0, y, zs), .192, .017, ROPE, 26, 'y')
    return mb


def p_o82_stones(R):
    """La macina sul soppalco: telaio, tino basso, pietra di sotto, pietra corridora rigata, rocchetto, tramoggia sul cavalletto, scarpetta e canale."""
    mb = MB()
    f, y0 = O82_S, O82_YW-.39
    with put(mb, 0, y0, 0):
        b41_octo(mb, .16, .76, f, f+.20, ('#8E6A44', '#9A744C', '#84603C'))
        turn(mb, [(.60, f+.20, .6), (.70, f+.20, .8), (.705, f+.36, 1), (.60, f+.37, .9)], '#CFC4AC', reg=S_PAINT[0], n=48, wob=.02)       # pietra di sotto
        for i in range(26):                                                                           # tino a doghe
            a = 360*i/26
            if 285 < a < 312:
                continue
            b41_sec(mb, .735, .770, a+.3, a+13.5, f+.20, f+.60, ('#B8946A', '#C8A67C', '#AC885E', '#BE9C72')[i % 4], 2)
        for z in (f+.27, f+.53):
            b41_sec(mb, .770, .781, -46, 283, z-.017, z+.017, '#55535A', 44, PLASTER)
        turn(mb, [(.735, f+.40, .8), (.66, f+.425, 1), (.60, f+.40, .8)], O82_FLOUR, reg=PLASTER, n=40, wob=.03)
        z = f+.385
        turn(mb, [(.17, z+.02, .5), (.62, z, .6), (.64, z+.02, .85), (.64, z+.25, 1), (.62, z+.275, 1.05), (.20, z+.285, 1), (.165, z+.25, .7), (.16, z+.10, .4), (0, z+.10, .4)], '#C6BEB4', reg=S_PAINT[0], n=56)
        turn(mb, [(.638, z+.10, .7), (.650, z+.105, 1), (.650, z+.165, 1), (.638, z+.17, .7)], '#54525A', reg=PLASTER, n=48)
        for i in range(24):
            a = 15*i
            p = [b41_xy(.24, a-.8), b41_xy(.60, a+9), b41_xy(.60, a+10.3), b41_xy(.24, a+1.6)]
            with tint(mb, '#8E867E'):
                quad(mb, [(*p[0], z+.2885), (*p[1], z+.2795), (*p[2], z+.2795), (*p[3], z+.2885)], PLASTER, .85)
        for a in (20, 110):                                                                           # nottola di ferro nell'occhio
            seg(mb, R, (*b41_xy(.18, a), z+.27), (*b41_xy(.18, a+180), z+.27), (.045, .03), '#4A484E', .005)
        zt = O82_ZS-.905
        b41_shaft(mb, (0, 0, z+.10), (0, 0, zt+.32), .042, '#5E5A5E', (), 14)
        b41_lantern(mb, 10, 90, .205, zt-.105, zt+.105, .029, .042, '#8E6238')
        for s in (-1, 1):                                                                             # castelletto che tiene dritto il fuso
            box(mb, R, (s*.98, 0, (f+zt+.42)/2), (.12, .12, zt+.42-f), O82_WOOD, 2, bev=.018)
            curve_seg(mb, R, (s*.95, 0, zt-.02), (s*.93, 0, zt+.22), (s*.66, 0, zt+.32), (.075, .075), O82_WOOD)
        box(mb, R, (0, 0, zt+.36), (2.16, .15, .14), O82_WOOD, 0, bev=.022)
        box(mb, R, (0, 0, zt+.275), (.18, .18, .05), '#B8904A', 0, bev=.012)
    hx_, hy, h0, h1 = -.44, y0-.50, 2.10, 2.55                                                          # tramoggia
    a, b = .085, .30
    T = [(hx_+sx*b, hy+sy*b, h1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    B = [(hx_+sx*a, hy+sy*a, h0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        j = (i+1) % 4
        k = 4
        nrm = (Vector(T[j])-Vector(T[i])).cross(Vector(B[i])-Vector(T[i])).normalized()
        for q in range(k):
            P = [Vector(B[i]).lerp(Vector(T[i]), q/k+.006), Vector(B[j]).lerp(Vector(T[j]), q/k+.006), Vector(B[j]).lerp(Vector(T[j]), (q+1)/k-.006), Vector(B[i]).lerp(Vector(T[i]), (q+1)/k-.006)]
            c = sum(P, Vector())/4-Vector((hx_, hy, (h0+h1)/2))
            n_ = nrm if nrm.dot(c) > 0 else -nrm
            b41_prism(mb, [p-n_*.022 for p in P], P, ('#C49A66', '#B88C58', '#CEA672', '#BE9460')[(q+i) % 4])
        seg(mb, R, Vector(T[i])*1+Vector((0, 0, 0)), T[j], (.045, .045), O82_DARK, .010)
    b41_heap(mb, lambda u, v: Vector((hx_+(b-.03)*(2*u-1), hy+(b-.03)*(2*v-1), h1-.05+.11*(1-max(abs(2*u-1), abs(2*v-1))**1.5)+.012*n3((u*9, v*9, 2), 1.))), 18, 18, O82_GRAIN, '#F2D078')
    for sx in (-1, 1):
        for sy in (-1, 1):                                                                            # cavalletto sul bordo del tino
            seg(mb, R, (hx_+sx*.25, hy+sy*.25, 2.44), (hx_+sx*.27, hy+sy*.27, f+(.02 if sy < 0 else .02)), (.045, .045), O82_WOOD, .010)
        seg(mb, R, (hx_+sx*.262, hy-.26, 2.02), (hx_+sx*.262, hy+.26, 2.02), (.035, .045), O82_WOOD, .008)
    s0, s1 = Vector((hx_, hy, 2.06)), Vector((-.10, y0-.10, 1.965))                                    # scarpetta che balla e lascia cadere i chicchi nell'occhio
    d = (s1-s0).normalized()
    w = Vector((-d.y, d.x, 0)).normalized()
    up = Vector((0, 0, 1))
    b41_prism(mb, [s0-d*.08-w*.10-up*.02, s1-w*.055-up*.02, s1+w*.055-up*.02, s0-d*.08+w*.10-up*.02], [s0-d*.08-w*.10, s1-w*.055, s1+w*.055, s0-d*.08+w*.10], '#A8804E')
    for s in (-1, 1):
        b41_prism(mb, [s0-d*.08+w*s*.10-up*.03, s1+w*s*.055-up*.03, s1+w*s*.072-up*.03, s0-d*.08+w*s*.118-up*.03], [s0-d*.08+w*s*.10+up*.07, s1+w*s*.055+up*.045, s1+w*s*.072+up*.045, s0-d*.08+w*s*.118+up*.07], '#B88C58')
    b41_heap(mb, lambda u, v: s0.lerp(s1, u)+w*(2*v-1)*lerp(.095, .05, u)+up*(.030*(1-(2*v-1)**2)+.004), 10, 6, O82_GRAIN, '#F2D078')
    for i in range(7):
        p = s1+Vector((R.uniform(-.02, .03), R.uniform(-.02, .03), -.02-.035*i))
        soft(mb, tuple(p), (.013, .013, .018), O82_GRAIN, 2, 0, 6, 4)
    q0, q1 = Vector((.24, y0-.69, f+.30)), Vector((.44, .80, f-.01))                                   # canale della farina: dal tino, oltre il bordo del soppalco
    d = (q1-q0).normalized()
    w = Vector((0, 0, 1)).cross(d).normalized()
    n_ = d.cross(w).normalized()
    n_ = n_ if n_.z > 0 else -n_
    b41_prism(mb, [q0-w*.11, q1-w*.09, q1+w*.09, q0+w*.11], [q0-w*.11+n_*.02, q1-w*.09+n_*.02, q1+w*.09+n_*.02, q0+w*.11+n_*.02], '#C49A66')
    for s in (-1, 1):
        b41_prism(mb, [q0+w*s*.11, q1+w*s*.09, q1+w*s*.112, q0+w*s*.132], [q0+w*s*.11+n_*.13, q1+w*s*.09+n_*.12, q1+w*s*.112+n_*.12, q0+w*s*.132+n_*.13], '#B08452')
    b41_heap(mb, lambda u, v: q0.lerp(q1, u)+w*(2*v-1)*lerp(.105, .085, u)+n_*(.045+.018*(1-(2*v-1)**2)), 12, 6, O82_FLOUR, '#EADFC6')
    turn(mb, [(.095, .845, .85), (.075, .95, .95), (.062, 1.08, 1), (.070, f+.02, 1)], O82_FLOUR, (.445, .755, 0), PLASTER, 14, wob=.09)             # la farina che cade
    return mb


def p_o82_stage(R):
    """Il soppalco: travi, tavolato, scaletta, parapetto col varco dei sacchi chiuso da una catena; sotto, i cassettoni del grano."""
    mb = MB()
    f, x0, x1, y0 = O82_S, -O82_X, O82_SX, O82_SY
    n = 11
    for i in range(n):
        a, b = lerp(y0-.05, O82_Y, i/n), lerp(y0-.05, O82_Y, (i+1)/n)
        J = [x0, R.uniform(-2.2, -.6), x1+.03]
        for p, q in zip(J, J[1:]):
            box(mb, R, ((p+q)/2, (a+b)/2, f-.024), (q-p-.005, b-a-.005, .048), R.choice(O82_FLOOR), 0, bev=.008)
    box(mb, R, ((x0+x1)/2, y0+.02, f-.13), (x1-x0, .14, .16), O82_WOOD, 0, bev=.022)
    box(mb, R, (x1-.04, (y0+O82_Y)/2, f-.13), (.14, O82_Y-y0, .16), O82_WOOD, 1, bev=.022)
    for x in (x0+.93, -.72, .02, x1-.05):
        box(mb, R, (x, y0+.04, (f-.2)/2), (.13, .13, f-.2), O82_WOOD, 2, bev=.02)
    box(mb, R, (x1-.05, O82_Y-.18, (f-.2)/2), (.13, .13, f-.2), O82_WOOD, 2, bev=.02)
    for i in range(10):                                                                               # fianco e fronte chiusi di tavole
        y = lerp(y0+.10, O82_Y-.10, (i+.5)/10)
        box(mb, R, (x1-.05, y, .52), (.035, (O82_Y-y0-.2)/10-.007, 1.04), R.choice(O82_BLUE), 2, bev=.007)
    for i in range(3):
        box(mb, R, (-.35+.22*(i-1), y0+.06, .52), (.213, .035, 1.04), R.choice(O82_BLUE), 2, bev=.007)
    for i in range(5):
        box(mb, R, (.52+.20*(i-2), y0+.06, .52), (.193, .035, 1.04), R.choice(O82_BLUE), 2, bev=.007)
    w, h = .655, .475                                                                                 # cassettoni a ribalta: un colore, un grano
    for i in range(6):
        c, c2 = O82_G6[i]
        cx, cz = -2.70+.0+w*(i % 3)+w/2+.03, .055+(h+.025)*(i//3)
        out = {1: 20, 5: 14}.get(i, 0)
        box(mb, R, (cx, y0+.10, cz+h/2), (w, .03, h+.03), '#3E342A', 0, bev=.004)
        with put(mb, cx, y0+.035, cz, 0, out):                                                        # la cerniera sta in basso, la bocca si apre verso chi guarda
            k = 3
            for q in range(k):
                box(mb, R, (0, 0, h*(q+.5)/k), (w-.045, .036, h/k-.004), c, 0, bev=.010)
            for s in (-1, 1):
                box(mb, R, (s*(w/2-.050), -.022, h/2), (.055, .020, h-.02), tuple_hex(c, .80), 2, bev=.006)
            tube(mb, [(-.10, -.02, h-.10), (-.07, -.075, h-.12), (.07, -.075, h-.12), (.10, -.02, h-.10)], .015, col='#7A5232', n=9, reg=W_PAINT[1], k=4)
            turn_y_at(mb, (0, -.018, h*.40), .092, .018, '#6E4C30')                                   # campione del grano dentro una ciotola incastrata
            soft(mb, (0, -.036, h*.40-.068), (.136, .034, .136), c2, 2.3, .03, 16, 10)
            if out:
                for s in (-1, 1):
                    b41_hull(mb, [(s*(w/2-.03), .015, .01), (s*(w/2-.03), .015, h-.02), (s*(w/2-.03), .20, h-.02), (s*(w/2-.045), .015, .01), (s*(w/2-.045), .015, h-.02), (s*(w/2-.045), .20, h-.02)], ((0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)), '#A8804E')
                b41_heap(mb, lambda u, v: Vector(((w-.10)*(u-.5), .02+.16*v, h-.07+.045*math.sin(math.pi*u)+.012*n3((u*9, v*4, i), 1.)-.02*v)), 20, 6, c, c2)
    m_ = 5
    st, run = f/6, .29
    ys = y0-m_*run
    for i in range(m_):                                                                               # scaletta
        y = ys+run*i
        box(mb, R, (-3.24, y+run/2-.01, st*(i+1)-.022), (.82, run+.03, .044), O82_FLOOR[i], 0, bev=.010)
        box(mb, R, (-3.24, y+.015, st*(i+.5)-.02), (.78, .022, st-.03), O82_BLUE[i], 0, bev=.005)
    for x in (-3.665, -2.815):
        seg(mb, R, (x, ys-.10, .02), (x, y0+.02, f-.10), (.055, .24), O82_WOOD, .014)
    P0, P1 = Vector((-2.80, ys+.05, 0)), Vector((-2.80, y0, f))                                        # corrimano della scaletta
    for p, L in ((P0, 1.02), (P1, .92)):
        box(mb, R, (p.x, p.y, p.z+L/2-.02), (.085, .085, L), O82_WOOD, 2, bev=.016)
        soft(mb, (p.x, p.y, p.z+L-.03), (.10, .10, .09), O82_DARK, 2.4, 0, 14, 8, W_PAINT[1])
    tube(mb, [P0+Vector((0, 0, .90)), P0.lerp(P1, .5)+Vector((0, 0, .87)), P1+Vector((0, 0, .80))], .030, col='#A88458', n=10, reg=W_PAINT[1])
    for x in (-1.72, -.80):                                                                           # parapetto
        box(mb, R, (x, y0+.02, f+.45), (.085, .085, .92), O82_WOOD, 2, bev=.016)
        soft(mb, (x, y0+.02, f+.89), (.10, .10, .09), O82_DARK, 2.4, 0, 14, 8, W_PAINT[1])
    for z in (.45, .82):
        rod(mb, (-1.72, y0+.02, f+z), (-.80, y0+.02, f+z), .027, '#A88458', reg=W_PAINT[1], n=11)
    e43_catena(mb, [Vector((lerp(-2.76, -1.76, i/12), y0+.02, f+.80-.26*math.sin(math.pi*i/12))) for i in range(13)], .05, .008)
    return mb


def p_o82_sack_on(R):
    """Il sacco appeso alla bocchetta, colmo a tre quarti: gli occhielli stanno sui due ganci, il fondo su un ceppo."""
    mb = MB()
    turn(mb, [(0, 0, .5), (.21, 0, .6), (.225, .05, .9), (.215, .16, 1), (0, .165, .9)], '#A8804E', reg=W_PAINT[1], n=24, wob=.03)
    turn(mb, [(0, .165, .5), (.17, .17, .55), (.215, .24, .8), (.235, .38, .95), (.215, .56, 1), (.17, .74, .95), (.165, .83, 1), (.19, .885, 1.05), (.178, .892, 1), (.150, .82, .6), (.145, .72, .5)], '#E6DAC0', reg=PLASTER, n=30, wob=.07, seed=4, sm=1)
    turn(mb, [(.158, .74, .7), (.10, .79, .95), (.03, .845, 1.03), (0, .855, 1.05)], O82_FLOUR, reg=PLASTER, n=22, wob=.05)
    turn(mb, [(.232, .39, .95), (.243, .395, 1), (.241, .46, 1), (.228, .465, .95)], O82_G6[0][0], reg=PLASTER, n=30, wob=.07, seed=4)
    for s in (-1, 1):
        tube(mb, [(s*.17, .02, .86), (s*.215, .06, .96), (s*.21, .17, 1.03)], .010, col=ROPE, n=7, reg=PLASTER)
        tube(mb, [(s*.21, .27, 1.09), (s*.21, .15, 1.07), (s*.21, .14, 1.00), (s*.21, .18, .99)], .011, col=IRONC, n=7, reg=PLASTER)
    turn(mb, [(.40, .0, .8), (.25, .022, .95), (.12, .034, 1), (0, .04, 1)], O82_FLOUR, (.04, -.12, .004), PLASTER, 26, wob=.22)
    return mb


def p_o82_hoist(R):
    """Paranco mosso dalle pale: la fune passa dalla coda dell'albero alla carrucola; il sacco e' a mezz'aria fra il pavimento e il soppalco. Origine sotto la carrucola."""
    mb = MB()
    zp = 3.18
    box(mb, R, (0, .05, 3.46), (.13, 1.52, .15), O82_WOOD, 1, bev=.022)
    tube(mb, [(0, 0, 3.40), (0, 0, zp+.14)], .017, col=IRONC, n=8, reg=PLASTER)
    for s in (-1, 1):
        box(mb, R, (0, s*.040, zp), (.17, .022, .30), '#9A7650', 2, bev=.010)
    with put(mb, 0, 0, zp, 0, 90):
        turn(mb, [(0, -.026, .6), (.088, -.026, .9), (.070, 0, .8), (.088, .026, 1), (0, .026, .9)], '#C08A4E', reg=W_PAINT[1], n=24)
        rod(mb, (0, 0, -.06), (0, 0, .06), .014, IRONC)
    tube(mb, [(-.075, 0, 1.60), (-.078, 0, 2.4), (-.078, 0, zp), (-.055, 0, zp+.062), (0, 0, zp+.086), (.06, 0, zp+.078), (1.1, 0, 3.36), (2.22, 0, O82_ZS+.19)], .0145, col=ROPE, n=8, reg=PLASTER, k=5)
    with put(mb, -.075, 0, 0):
        tube(mb, [(0, 0, 1.64), (.045, 0, 1.57), (.025, 0, 1.51), (-.030, 0, 1.52)], .012, col=IRONC, n=8, reg=PLASTER)
        b41_sack(mb, R, 0, 0, .90, .225, .62, None, '#D9C49C', O82_G6[1][0], 40)
        lash(mb, (0, 0, 1.44), .078, (0, 0, 1), 3, .012)
        tube(mb, [(-.07, 0, 1.44), (0, 0, 1.53), (.07, 0, 1.44)], .012, col=ROPE, n=7, reg=PLASTER)
    tube(mb, [(.55, .02, 3.24), (.53, .0, 2.4), (.50, -.01, 1.75), (.50, .0, 1.35)], .008, col='#C4502E', n=6, reg=PLASTER)                              # cordino di comando
    soft(mb, (.50, 0, 1.28), (.05, .05, .09), '#8A5A34', 2.2, 0, 12, 8, W_PAINT[1])
    tube(mb, [(0, .02, 3.38), (.30, .02, 3.33), (.55, .02, 3.24)], .012, col=IRONC, n=7, reg=PLASTER)
    return mb


def p_o82_dial(R):
    """Il quadrante del vento: l'asta della banderuola sul tetto scende fin qui e gira una rondine di latta sopra un cerchio a otto colori. Origine al colmo."""
    mb = MB()
    z = -2.02
    rod(mb, (0, 0, -.12), (0, 0, z-.10), .017, '#55535A', n=12)
    turn(mb, [(.02, -.26, .7), (.06, -.25, 1), (.06, -.16, 1), (.02, -.15, .8)], '#B8904A', reg=PLASTER, n=18)
    r = .56
    for i in range(24):
        a = 15*i
        b41_sec(mb, r-.075, r+.030, a+.15, a+14.85, z-.020, z+.020, O82_W8[(i+1)//3 % 8] if i % 3 == 0 else ('#C9A878', '#BE9C6C')[i % 2], 3, PLASTER if i % 3 == 0 else None)
    ring_rod(mb, (0, 0, z), r+.034, .011, '#B8904A', 48)
    for i in range(4):                                                                                # catenelle che lo reggono dalle centine
        p = Vector((*b41_xy(r-.02, 45+90*i), z+.02))
        q = Vector((*b41_xy(.10, 45+90*i), -.55))
        tube(mb, [p, p.lerp(q, .5), q], .006, col='#B8904A', n=5, reg=PLASTER, k=2)
    turn(mb, [(.02, -.58, .7), (.115, -.57, 1), (.115, -.54, 1), (.02, -.53, .8)], '#B8904A', reg=PLASTER, n=18)
    for i in range(8):                                                                                # un nastro per vento; quello di oggi e' annodato
        a = 45*i
        with put(mb, *b41_xy(r+.0, a), z-.02, a+90):
            L = .30 if i != 6 else .14
            f = lambda u, v: Vector((.032*(2*u-1)*(1-.15*v), .018*math.sin(v*7+i)*v, -L*v-(.03*abs(2*u-1) if v > .95 else 0)))
            with tint(mb, O82_W8[i]):
                both_sheet(mb, f, 4, 12, .002)
            if i == 6:
                soft(mb, (0, 0, -.19), (.07, .05, .06), O82_W8[i], 2, .1, 10, 7)
    for i in range(6):                                                                                # razze
        a = 60*i+15
        rod(mb, (*b41_xy(.03, a), z), (*b41_xy(r-.07, a), z), .009, '#8A6A48', n=7, reg=W_PAINT[1])
    turn(mb, [(0, z-.13, .7), (.035, z-.12, 1), (.048, z-.06, 1), (.03, z+.03, 1), (.017, z+.05, .9)], '#B8904A', reg=PLASTER, n=16, sm=1)
    with put(mb, 0, 0, z+.075, 270):                                                                  # la rondine: corpo, ali, coda forcuta
        turn_ = mb.M.copy()
        with put(mb, 0, 0, 0, 0, 0, 90):
            turn(mb, [(0, -.24, .8), (.018, -.18, .9), (.045, -.02, 1), (.052, .10, 1), (.040, .20, 1), (.018, .26, 1), (0, .33, .9)], '#3E6E86', reg=PLASTER, n=16, sm=2)
        soft(mb, (.13, 0, -.052), (.22, .080, .055), '#F0E2BC', 2.2, 0, 14, 8)
        soft(mb, (.235, 0, -.030), (.05, .06, .04), '#C4502E', 2, 0, 10, 6)
        for s in (-1, 1):
            f = lambda u, v: Vector((lerp(.14, -.22, v**.8)-(1-u)*.13*(1-v)-.02*u, s*(.03+.37*v), .012+.07*math.sin(v*2.4)))
            with tint(mb, '#34607A'):
                both_sheet(mb, f, 6, 14, .003)
            f = lambda u, v: Vector((-.18-.25*v, s*(.012+.10*v)+.030*(2*u-1)*(1-v*.8), .0))
            with tint(mb, '#34607A'):
                both_sheet(mb, f, 4, 8, .003)
        mb.M = turn_
    return mb


def p_o82_chains(R, w=1.35):
    """Catene di vento: sette fili di vele di latta, chicchi di vetro e anelli davanti alle fessure; chi dorme le sente cambiare voce."""
    mb = MB()
    for s in (-1, 1):
        curve_seg(mb, R, (s*w*.42, .0, -.22), (s*w*.42, -.05, -.02), (s*w*.42, -.24, .0), (.05, .05), O82_DARK, 5)
    rod(mb, (-w/2-.05, -.22, .035), (w/2+.05, -.22, .035), .020, '#A88458', reg=W_PAINT[1], n=11)
    for i in range(7):
        x = lerp(-w/2+.05, w/2-.05, i/6)
        L = .52+.20*math.sin(i*1.9+.5)
        n = 5
        e43_catena(mb, [Vector((x, -.22, .02-L*q/9)) for q in range(10)], .032, .0055, '#8E8A86')
        for q in range(n):
            z = .0-L*(q+.8)/n
            c = O82_W8[(i*3+q) % 8]
            with put(mb, x, -.22, z, 40*i+65*q):
                if q % 2 == i % 2:                                                                    # veletta di latta, quattro angoli curvi
                    f = lambda u, v: Vector((.050*(2*u-1)*(1-.35*v), .016*math.sin(math.pi*u)*math.sin(math.pi*v)+.008, -.105*v))
                    with tint(mb, c):
                        both_sheet(mb, f, 6, 6, .0015)
                else:
                    soft(mb, (0, 0, -.045), (.036, .036, .044), c, 2, 0, 11, 8)
        turn(mb, [(0, -.07, .7), (.020, -.065, .9), (.024, -.02, 1), (.010, .01, 1), (0, .015, 1)], '#B8904A', (x, -.22, .0-L), PLASTER, 12)
    return mb


def p_o82_hammock(R, a, b, z=1.80):
    """L'amaca del mugnaio che dorme col vento: tela a righe, frange, cuscino e coperta; il campanello del vento le pende sopra. a, b: i due ganci."""
    mb = MB()
    a, b = Vector((*a, z)), Vector((*b, z))
    L = (b-a).length
    d = (b-a).normalized()
    s = Vector((-d.y, d.x, 0))
    e = .34/L*1.25
    sag = 1.08
    c = lambda t: a.lerp(b, t)-Vector((0, 0, sag*(1-(2*t-1)**2)*.98))
    hw = lambda t: .46*(1-abs(2*t-1)**3.2)+.05

    def f(u, v):
        t = lerp(e, 1-e, u)
        k = 2*v-1
        return c(t)+s*hw(t)*k*.92+Vector((0, 0, .30*k*k*(.6+.4*math.sin(math.pi*u))))
    C = [hx(q) for q in ('#E8D9B4', '#4E8296', '#E8D9B4', '#E0A83E', '#E8D9B4', '#B8543A', '#E8D9B4', '#4E8296')]
    nu, nv = 44, 24
    for fl in (False, True):
        sheet(mb, lambda u, v: f(u, v)+Vector((0, 0, -.006 if fl else 0)), nu, nv, PLASTER, lambda u, v: tuple(q*(.84+.16*math.sin(u*50)*math.sin(v*31)+.05) for q in C[int(min(.999, v)*16) % 8]), lambda u, v: (.2+.5*u, .2+.5*v), flip=fl)
    for i in range(9):                                                                                # sartiame ai due capi
        v = i/8
        for u, h in ((0, a), (1, b)):
            tube(mb, [f(u, v), f(u, v).lerp(h, .55)+Vector((0, 0, -.02)), h], .0065, col=ROPE, n=5, reg=PLASTER, k=2)
    for v in (0, 1):
        tube(mb, [f(i/14, v) for i in range(15)], .013, col='#D9C49C', n=7, reg=PLASTER, k=2)
        for i in range(30):                                                                           # frange
            p = f((i+.5)/30, v)
            rod(mb, tuple(p), tuple(p+Vector((0, 0, -.10))+s*(.02 if v else -.02)), .005, '#D9C49C', .007, 5)
    for h in (a, b):
        ring_rod(mb, tuple(h), .035, .010, IRONC, 14, 'x')
    p = f(.17, .5)
    with put(mb, p.x, p.y, p.z+.015, math.degrees(math.atan2(d.y, d.x)), 0, 24):
        soft(mb, (0, 0, 0), (.30, .46, .13), '#EAD9AE', 3.0, .05, 22, 12)
        for q in (-.12, .0, .12):
            soft(mb, (0, q, -.001), (.305, .028, .133), '#C4502E', 3.0, .05, 22, 10)
    F = lambda u, v: f(lerp(.50, .86, u), lerp(.05, 1.06, v))+Vector((0, 0, .030+.018*math.sin(u*13+v*6)+.012*math.sin(v*19)))
    with tint(mb, '#C9762E'):                                                                         # coperta buttata via in fretta
        both_sheet(mb, F, 26, 26, .008)
    return mb


def p_o82_bell(R, L=.55):
    """Campanello del vento con la cordicella che viene dal quadrante: suona quando la rondine gira. Origine al gancio."""
    mb = MB()
    tube(mb, [(0, 0, 0), (0, 0, -L*.6)], .007, col='#C4502E', n=6, reg=PLASTER)
    turn(mb, [(.075, -L-.02, .8), (.080, -L-.012, 1), (.066, -L+.02, 1), (.050, -L+.085, 1), (.030, -L+.125, 1), (0, -L+.135, 1)], '#C99A3E', reg=PLASTER, n=24, sm=1)
    turn(mb, [(0, -L+.10, .3), (.045, -L+.07, .4), (.070, -L-.018, .5)], '#6E5222', reg=PLASTER, n=20)
    soft(mb, (0, 0, -L-.05), (.032, .032, .045), '#6E5A3E', 2, 0, 9, 6)
    ring_rod(mb, (0, 0, -L*.6-.02), .02, .006, IRONC, 12, 'y')
    for i, c in enumerate((O82_W8[0], O82_W8[1], O82_W8[4])):
        f = lambda u, v: Vector((.018*(2*u-1)+.05*(i-1)*v, .02*math.sin(v*6+i), -L*.6-.22*v))
        with tint(mb, c):
            both_sheet(mb, f, 3, 9, .002)
    return mb


def p_o82_sieves(R, w=1.75, d=.62, h=.82):
    """Banco della vagliatura: un setaccio corre su due stecche sopra la madia di farina; tre misure di maglia appese, tre sacchetti per tre grane."""
    mb = MB()
    for s in (-1, 1):
        for y in (-.07, -d+.07):
            box(mb, R, (s*(w/2-.08), y, h/2-.03), (.085, .085, h-.06), O82_WOOD, 2, bev=.016)
        box(mb, R, (s*(w/2-.08), -d/2, .20), (.06, d-.1, .07), O82_WOOD, 1, bev=.012)
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, .235), (w-.10, d/3-.008, .030), O82_FLOOR[i], 0, bev=.008)
    x0, x1, zt = -w/2, .22, h+.10                                                                      # la madia
    for y in (-.015, -d+.015):
        box(mb, R, ((x0+x1)/2, y, h-.05), (x1-x0, .030, .30), '#C49A66', 0, bev=.010)
    for x in (x0+.015, x1-.015):
        box(mb, R, (x, -d/2, h-.05), (.030, d-.03, .30), '#B88C58', 1, bev=.010)
    box(mb, R, ((x0+x1)/2, -d/2, h-.18), (x1-x0-.03, d-.03, .03), '#B88C58', 0, bev=.006)
    b41_heap(mb, lambda u, v: Vector((lerp(x0+.03, x1-.03, u), -d+.03+(d-.06)*v, h-.10+.13*math.exp(-((u-.48)/.24)**2-((v-.5)/.34)**2)+.012*n3((u*6, v*4, 3), 1.))), 30, 16, O82_FLOUR, '#EADFC6')
    for y in (-.16, -d+.16):
        rod(mb, (x0-.03, y, zt+.015), (x1+.03, y, zt+.015), .015, '#8A6A48', reg=W_PAINT[1], n=10)

    def sieve(cx, cy, cz, r, c, up=False, mesh=10):
        with (put(mb, cx, cy, cz, 0, 90) if up else put(mb, cx, cy, cz)):
            turn(mb, [(r*.955, .0, .6), (r, .004, .9), (r*1.008, .085, 1), (r*.97, .090, 1), (r*.955, .080, .8), (r*.95, .022, .6)], c, reg=W_PAINT[1], n=36)
            for fl in (0, 1):
                with tint(mb, '#EFE4CC'):
                    P = [(r*.955*math.cos(.2618*i), r*.955*math.sin(.2618*i), .018-.002*fl) for i in range(24)]
                    mb.add(P, [tuple(range(24)) if not fl else tuple(range(24))[::-1]], [uv(PLASTER, .4, .4)]*24, [.95]*24, smooth=False)
            for j in range(mesh):
                t = r*.95*(-1+2*(j+.5)/mesh)
                u = math.sqrt(max(0, (r*.95)**2-t*t))
                rod(mb, (t, -u, .021), (t, u, .021), .0022, '#9A7C50', n=4)
                rod(mb, (-u, t, .023), (u, t, .023), .0022, '#9A7C50', n=4)
            for q in (.020, .072):
                ring_rod(mb, (0, 0, q), r*1.010, .0045, '#8E5E34', 30)
    sieve(-.42, -d/2, zt+.030, .235, '#C99A5E', False, 14)
    turn(mb, [(.20, .055, .85), (.12, .075, 1), (0, .088, 1.03)], '#E8D8B0', (-.42, -d/2, zt+.030), PLASTER, 22, wob=.08)
    for i in range(3):                                                                                # ripiano a destra: sacchetti per grana
        box(mb, R, ((x1+w/2)/2+.01, -d*(i+.5)/3, h-.02), (w/2-x1-.01, d/3-.007, .04), O82_FLOOR[i+1], 0, bev=.010)
    for i, (c, k) in enumerate((('#F6EEDC', .30), ('#E8D8B0', .25), ('#C9A264', .21))):
        b41_sack(mb, R, .36+.20*i, -.16, h, .085+.006*(2-i), k, c, '#D9C49C', O82_G6[(0, 5, 1)[i]][0], 20*i)
    return mb


def p_o82_hung_sieves(R):
    """Tre setacci di misure diverse e un pennello di saggina, appesi a una stecca."""
    mb = MB()
    box(mb, R, (0, -.015, .0), (1.25, .030, .075), O82_WOOD, 0, bev=.010)
    for x, r, c, n in ((-.42, .215, '#C99A5E', 7), (.04, .175, '#B98448', 11), (.41, .135, '#D9B078', 15)):
        rod(mb, (x, 0, .01), (x, -.12, .025), .010, '#C99A5E', reg=W_PAINT[1], n=8)
        with put(mb, x, -.012, -r-.03, 0, 90):
            turn(mb, [(r*.955, .0, .6), (r, .004, .9), (r*1.008, .075, 1), (r*.97, .080, 1), (r*.955, .070, .8), (r*.95, .022, .6)], c, reg=W_PAINT[1], n=34)
            with tint(mb, '#EFE4CC'):
                mb.add([(r*.955*math.cos(.2618*i), r*.955*math.sin(.2618*i), .012) for i in range(24)], [tuple(range(24))], [uv(PLASTER, .4, .4)]*24, [.95]*24, smooth=False)
            for j in range(n):
                t = r*.95*(-1+2*(j+.5)/n)
                u = math.sqrt(max(0, (r*.95)**2-t*t))
                rod(mb, (t, -u, .017), (t, u, .017), .0024, '#9A7C50', n=4)
                rod(mb, (-u, t, .019), (u, t, .019), .0024, '#9A7C50', n=4)
    return mb


def p_o82_cat(R, col='#D08A44', cream='#F2E0BC'):
    """Il gatto del mulino, rosso a righe, acquattato: guarda la tana e non si muove. Muso verso +X."""
    mb = MB()
    s = '#A85E28'
    soft(mb, (-.02, 0, .015), (.40, .185, .185), col, 2.2, .03, 26, 16)
    soft(mb, (-.13, 0, .010), (.22, .225, .215), col, 2.2, .03, 22, 14)                                 # groppa alta
    soft(mb, (.105, 0, .020), (.17, .170, .155), col, 2.2, .03, 20, 12)
    for q in (-1, 1):
        soft(mb, (-.115, q*.092, .0), (.165, .060, .125), col, 2.3, .02, 16, 10)                       # cosce
        soft(mb, (-.055, q*.112, .0), (.125, .045, .036), cream, 2.4, 0, 12, 7)
        soft(mb, (.205, q*.048, .0), (.145, .046, .038), cream, 2.4, 0, 12, 7)                         # zampe davanti, bianche di farina
        soft(mb, (.125, q*.066, .012), (.095, .055, .10), col, 2.2, 0, 12, 8)
    soft(mb, (.225, 0, .075), (.140, .135, .118), col, 2.2, .02, 22, 14)                                # testa
    soft(mb, (.275, 0, .080), (.070, .078, .052), cream, 2.2, 0, 14, 9)
    soft(mb, (.309, 0, .108), (.014, .020, .013), '#C4705E', 2, 0, 8, 6)
    for q in (-1, 1):
        b41_hull(mb, [(.205, q*.030, .172), (.238, q*.034, .170), (.222, q*.064, .160), (.214, q*.056, .236)], ((0, 1, 2), (0, 1, 3), (1, 2, 3), (2, 0, 3)), col, PLASTER)
        soft(mb, (.283, q*.032, .127), (.016, .022, .020), '#8FB04A', 2, 0, 10, 7)
        soft(mb, (.290, q*.032, .130), (.007, .007, .015), '#2E3420', 2, 0, 7, 5)
        for i in (-1, 0, 1):
            rod(mb, (.300, q*.024, .098), (.312, q*.105, .098+.016*i), .0011, '#FFF6E0', .0006, 4)
    for x, w, h in ((-.20, .095, .165), (-.15, .108, .205), (-.095, .108, .212), (-.035, .096, .198), (.03, .088, .192), (.09, .080, .174)):              # righe sulla schiena
        tube(mb, [(x-.012, -w, h*.52), (x, -w*.74, h*.86), (x+.006, 0, h+.012), (x, w*.74, h*.86), (x-.012, w, h*.52)], .0085, .0085, s, 7, PLASTER, 5)
    for y in (-.022, 0, .022):
        tube(mb, [(.262, y*.7, .184), (.225, y, .194), (.19, y*1.1, .184)], .0055, .004, s, 6, PLASTER, 3)
    T = [(-.21, .0, .06), (-.30, .03, .025), (-.36, .10, .022), (-.34, .18, .025), (-.27, .205, .045)]
    tube(mb, T, .028, .021, col, 12, PLASTER, 6)
    soft(mb, (-.262, .206, .025), (.05, .045, .045), cream, 2, 0, 12, 8)
    for p in ((-.33, .055, .022), (-.36, .125, .022)):
        ring_rod(mb, p, .0265, .005, s, 14, 'x')
    return mb


def o82_paws(m, P):
    """Orme bianche di farina lungo i punti P."""
    P = [Vector((*p, 0)) for p in P]
    D = []
    for a, b in zip(P, P[1:]):
        n = max(1, round((b-a).length/.13))
        D += [(a.lerp(b, i/n), (b-a).normalized()) for i in range(n)]
    for i, (p, d) in enumerate(D):
        w = Vector((-d.y, d.x, 0))
        c = p+w*(.036 if i % 2 else -.036)
        k = lerp(1., .62, i/len(D))
        col = tuple(lerp(q, r, k) for q, r in zip(hx('#D9C29C'), hx('#FFFAEC')))
        for o, r in ((Vector(), .020), (d*.030+w*.018, .009), (d*.036, .009), (d*.030-w*.018, .009)):
            V = [c+o+d*r*math.cos(.7854*j)+w*r*1.1*math.sin(.7854*j)+Vector((0, 0, .012)) for j in range(8)]
            m.add(V, [tuple(range(8))], [uv(PLASTER, .4, .4)]*8, [col]*8, smooth=False)


def o82_bill(m, Q):
    """Martellina a due tagli per ravvivare i solchi della macina."""
    b41_prism(m, [(-.10, -.012, .010), (.10, -.012, .010), (.10, .012, .010), (-.10, .012, .010)], [(-.115, -.020, .030), (.115, -.020, .030), (.115, .020, .030), (-.115, .020, .030)], '#77757C', PLASTER)
    rod(m, (0, -.05, .022), (0, .27, .022), .014, '#A87844', .017, 11, W_PAINT[1])


def o82_whirl(m, Q):
    """Girandola di carta e stecco: quattro ali, due colori."""
    rod(m, (0, 0, .012), (.30, 0, .012), .006, '#A87844', n=8, reg=W_PAINT[1])
    for i in range(4):
        a = 1.5708*i
        c, s = math.cos(a), math.sin(a)
        f = lambda u, v: Vector((-.004+c*(.085*v)-s*(.055*u*v), s*(.085*v)+c*(.055*u*v), .022+.030*u*v))
        with tint(m, (O82_W8[0], O82_W8[1], O82_W8[4], O82_W8[1])[i]):
            both_sheet(m, f, 4, 5, .0012)
    soft(m, (-.004, 0, .020), (.020, .020, .016), '#C99A3E', 2, 0, 10, 6)


def o82_hat(m, Q):
    """Berretto floscio del mugnaio, bianco di farina."""
    turn(m, [(.10, 0, .7), (.108, .006, .9), (.108, .045, 1), (.102, .050, .95)], '#7A98A3', reg=PLASTER, n=24)
    soft(m, (.015, 0, .035), (.27, .25, .095), '#EFE6D2', 2.3, .08, 22, 11)


def p_o82_pegs(R, w=1.05):
    """Pioli vicino alla porta: grembiule infarinato, corda, scopa di saggina."""
    mb = MB()
    box(mb, R, (0, -.018, 0), (w, .036, .10), O82_WOOD, 0, bev=.012)
    for i in range(4):
        x = lerp(-w*.40, w*.40, i/3)
        rod(mb, (x, 0, 0), (x, -.11, .03), .013, '#C99A5E', reg=W_PAINT[1], n=9)
    f = lambda u, v: Vector((-w*.40+lerp(.05, .40, min(1, v*2.2))*(u-.5)+.02*math.sin(u*9)*v, -.055-.030*math.sin(u*14+1)*v-.02*math.sin(math.pi*u), .02-.80*v))
    with tint(mb, '#EFE3C8'):
        both_sheet(mb, f, 26, 18, .004)
    f = lambda u, v: Vector((-w*.40+.18*(u-.5), -.100-.012*math.sin(u*14+1), -.42-.16*v))
    with tint(mb, '#7A98A3'):
        both_sheet(mb, f, 10, 5, .004)
    for i in range(5):
        ring_rod(mb, (-w*.12+.006*i, -.05-.012*i, -.20-.010*(i % 2)), .165+.006*(i % 3), .011, tuple_hex(ROPE, .92+.05*(i % 3)), 30, 'y')
    return mb


def o82_broom(R):
    """Scopa di saggina."""
    mb = MB()
    rod(mb, (0, 0, .34), (.03, .22, 1.42), .014, '#A87844', .012, 10, W_PAINT[1])
    for i in range(46):
        a, r = R.uniform(0, 6.283), R.uniform(.2, 1)
        rod(mb, (.022*r*math.cos(a), .022*r*math.sin(a), .42), (.13*r*math.cos(a), .055*r*math.sin(a)-.06, R.uniform(.0, .03)), .0055, R.choice(('#D2A84E', '#C4983E', '#DDB868')), .004, 5, THATCH)
    lash(mb, (0, 0, .38), .032, (0, .2, 1), 4, .007, '#C4502E')
    return mb


def hp_post_mill(R):
    """Il mulino su palo: tutta la stanza gira col vento. Il mugnaio s'e' appena alzato dall'amaca perche' il campanello ha suonato."""
    rm = Room('hp_post_mill')
    X, Y, H = O82_X, O82_Y, O82_H
    b, mc = rm.g['Base'], rm.g['Ceiling']
    B = rect_poly(-X, X, -Y, Y)
    fl_planks(b, R, B, .23, O82_FLOOR, 'y', L=(1.6, 3.0))
    rim(rm, R, B, O82_WOOD, t=.24)
    room_box(rm, -X, X, -Y, Y, 4.7)
    F = wall_frames(-X, X, -Y, Y)
    td, tv, vw, v0, v1 = X-1.75, X+1.25, 1.50, .98, 2.14                                               # porta, apertura di dietro
    flat = lambda t: H
    curve = lambda t: o82_top(-X+t)
    for g, (x, y, rz, w) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            holes = [(tv-vw/2, tv+vw/2, v0, v1)] if g == 'WallFront' else []
            slits = dict(WallLeft=((.95, .7, 2.35), (1.85, .5, 2.2), (2.42, .9, 2.4), (4.95, 1.6, 2.5), (5.7, 1.5, 2.3)), WallRight=((.62, .8, 2.3), (3.05, .5, 2.1), (6.05, .9, 2.4)),
                         WallFront=((3.02, .5, 2.5), (6.55, .8, 2.6), (3.45, 3.05, 4.1)), WallBack=((5.55, .8, 2.4), (1.5, 1.7, 3.0), (5.1, 2.95, 3.5), (2.2, 2.95, 3.6)))[g]
            o82_wall(m, R, w, flat if g in ('WallLeft', 'WallRight') else curve, holes, slits)
            if g == 'WallFront':
                o82_frame(m, R, w, [.08, td-.80, td+.80, tv+vw/2+.10, w-.08], [(0, td-.6), (td+.6, w)])
            elif g == 'WallBack':
                o82_frame(m, R, w, [.08, 2.45, 4.95, w-.08], [(0, w)])
            else:
                o82_frame(m, R, w, [.08, w/2-2.12, w/2+2.12, w-.08], [(0, w)])
    m = rm.g['WallFront']
    x, y, rz, w = F['WallFront']
    with put(m, x, y, 0, rz):
        door_in(m, R, td, 1.10, 2.08, '#7E9EA8', False, O82_DARK)
        with put(m, tv, 0, 0):
            o82_view(m, R, vw, v0, v1)
            for s in (-1, 1):
                box(m, R, (s*(vw/2+.02), -.05, (v0+v1)/2), (.10, .19, v1-v0+.2), O82_DARK, 2, bev=.02)
            box(m, R, (0, -.05, v1+.06), (vw+.24, .20, .12), O82_DARK, 0, bev=.022)
            box(m, R, (0, -.08, v0-.03), (vw+.24, .30, .07), O82_PALE, 0, bev=.020)
            for i in range(6):                                                                        # il battente basso, chiuso, con la croce
                box(m, R, (-vw/2+vw*(i+.5)/6, -.035, v0/2), (vw/6-.007, .036, v0-.10), ('#E6CE96', '#DDC287')[i % 2], 2, bev=.008)
            for a_, b_ in (((-vw/2+.08, .14), (vw/2-.08, v0-.16)), ((-vw/2+.08, v0-.16), (vw/2-.08, .14))):
                seg(m, R, (a_[0], -.065, a_[1]), (b_[0], -.065, b_[1]), (.026, .09), '#C4502E', .008)
            rod(m, (-.32, -.075, v0-.15), (.32, -.075, v0-.15), .020, IRONC)
        o82_leaf(m, R, tv+vw/2+.62, v0-.01, .84, v1-v0+.04)
    rm.exits += [dict(to='outside', at=[X-td, 0, Y-.14])]
    rm.info = dict(size=[2*X, 2*Y, O82_ZR], spawn=[X-td, .05, Y-.62], cam='corner', sky=2.1)
    rm.ampia = True
    o82_roof(rm, R)
    # il cuore: palo, trave, albero, ruota, macina
    rm.put(p_o82_post(R), 0, 0, 0, solid=False)
    rm.box((-.33, -.33, 0), (.33, .33, 2.4))
    rm.put(p_o82_crown(R), 0, 0, 0, g='Ceiling', solid=False)
    rm.put(p_o82_windshaft(R), 0, 0, 0, g='Ceiling', solid=False)
    m = rm.g['WallBack']                                                                              # bocca nel timpano, dove l'albero esce verso le pale
    with put(m, 0, Y-.04, O82_ZS, 0, 90):
        turn(m, [(.20, -.03, .4), (.34, -.02, .8), (.345, .04, 1), (.30, .055, 1), (.24, .05, .8), (.20, -.03, .5)], O82_DARK, reg=W_PAINT[1], n=36)
        with glow(m, '#FFE9B0'):
            turn(m, [(.235, .005, 1), (.176, .005, 1)], '#FFE9B0', reg=PLASTER, n=36)
    rm.put(p_o82_stage(R), 0, 0, 0, solid=False)
    f, y0 = O82_S, O82_SY
    rm.box((-X, y0-.03, 0), (O82_SX, Y, f))
    ys, run, st = y0-5*.29, .29, f/6
    for i in range(5):
        rm.box((-X, ys+run*i, 0), (-2.80, ys+run*(i+1), max(.02, st*i)))
    rm.info['stair'] = [[-3.24, ys-.14, 0], [-3.24, y0+.02, f], .80]
    rm.box((-2.84, ys, 0), (-2.78, y0, 1.6))
    rm.box((-2.72, y0-.02, f), (-.78, y0+.06, f+.9))
    rm.put(p_o82_stones(R), 0, 0, 0, solid=False)
    rm.box((-.78, y0+.06, f), (O82_SX, O82_YW+.4, 2.5))
    rm.put(p_o82_sack_on(R), .445, .70, 0, solid=False)
    rm.box((.20, .46, 0), (.70, y0, .9))
    rm.put(p_o82_hoist(R), -2.24, .57, 0, g='Ceiling', solid=False)
    rm.box((-2.56, .34, .85), (-2.06, .80, 1.55))
    # sul soppalco: grano in attesa, attrezzi della pietra
    m = MB()
    b41_sack(m, R, -3.36, 2.98, f, .22, .56, O82_G6[1][0], '#CDB68C', O82_G6[1][0])
    b41_sack(m, R, -2.86, 3.00, f, .22, .60, None, '#D6C094', O82_G6[0][0])
    b41_sack(m, R, -2.38, 2.98, f, .21, .54, O82_G6[0][0], '#C9B084', O82_G6[0][0])
    b41_lying(m, R, -1.42, 2.95, f, 4, .66, .40, .24, '#D6C094', O82_G6[5][0])
    b41_lying(m, R, -1.40, 2.92, f+.22, -7, .64, .38, .22, '#CDB68C', O82_G6[0][0])
    b41_grains(m, R, -2.5, 2.55, .9, .5, 60, f+.004)
    prop(m, 'tool', 'o82_martellina', o82_bill, -1.30, 2.90, f+.445, 60)
    prop(m, 'scoop', 'o82_sessola_su', lambda q, Q: b41_scoop(q, Q, O82_GRAIN), -1.86, 2.52, f+.004, 30)
    rm.put(m, 0, 0, solid=False)
    rm.box((-3.62, 2.72, f), (-1.05, Y, f+.6))
    # quadrante del vento, catene, amaca e campanello
    rm.put(p_o82_dial(R), .10, -1.62, 0, O82_ZR-.06, 'Ceiling', False)
    on_wall(rm, F, 'WallLeft', p_o82_chains(R), 1.42, 2.36, .10, False)
    ha, hb = (X-.17, .62), (1.62, Y-.17)
    rm.put(p_o82_hammock(R, ha, hb), 0, 0, solid=False)
    c = ((ha[0]+hb[0])/2, (ha[1]+hb[1])/2)
    an = math.atan2(hb[1]-ha[1], hb[0]-ha[0])
    rm.col.append((Matrix.Translation((*c, 0)) @ Matrix.Rotation(an, 4, 'Z'), [-1.25, -.42, .3], [1.25, .42, 1.2]))
    rm.box((2.75, 2.35, 0), (X, Y, 1.0))
    rm.put(p_o82_bell(R), 2.38, 1.50, 0, 2.92, 'Ceiling', False)
    dl = Vector((.10, -1.62, 2.62))
    pts = [dl+Vector((0, 0, .02)), Vector((1.25, -.12, 3.17)), Vector((2.30, 1.22, 3.10)), Vector((2.38, 1.50, 2.92))]
    for p, q in zip(pts, pts[1:]):
        tube(mc, [p, p.lerp(q, .5)-Vector((0, 0, .05)), q], .0065, col='#C4502E', n=6, reg=PLASTER, k=5)
    for p in pts[1:3]:
        ring_rod(mc, tuple(p), .024, .007, IRONC, 14, 'y')
    seg(mc, R, (2.30, 1.22, 3.24), (2.30, 1.22, 3.10), (.02, .02), IRONC, .003)
    seg(mc, R, (2.32, 1.22, 3.23), (2.42, 1.58, 2.94), (.05, .05), O82_WOOD, .01)
    m = p_crate(R, .50, .40, None)
    ship_lantern(m, R, .10, .06, .405, 1.05, '#8E7A5A', '#6E5A44')
    prop(m, 'tankard', 'o82_tazza', lambda q, Q: mug(q, 0, 0, 0, '#4E8296', 1.), -.12, -.08, .405, 40)
    rm.put(m, X-.42, Y-.42, 0, solid=False)
    rm.light('omni', (X-.60, Y-.60, .90), '#FFB45E', 1.1, 3.4)
    for px, d_, e in ((-1.95, .16, 1.15), (1.95, .16, 1.15)):                                             # lanterne chiuse appese alla trave di coda: qui la fiamma nuda e' vietata
        rm.put(p_ship_lantern(R, d_, metal='#A8844A', base='#6E8E9A'), px, -.20, 15, 2.90, 'Ceiling', False)
        rm.light('omni', (px, -.40, 2.34), '#FFB45E', e, 5.6)
    m = MB()
    tube(m, [(0, -.02, .10), (0, -.10, .20), (0, -.20, .16), (0, -.20, .06)], .012, col=IRONC, n=7, reg=PLASTER)
    ship_lantern(m, R, 0, -.20, -.30, 1.05, '#A8844A', '#6E8E9A')
    on_wall(rm, F, 'WallBack', m, 2.45, 2.42, .13, False)
    rm.light('omni', (-1.25, 2.80, 2.36), '#FFB45E', 1.5, 4.4)
    rm.light('omni', (.95, .85, 3.35), '#FFD9A0', .9, 3.6)
    # vaglio sotto la finestra di destra
    with put(rm.g['WallRight'], *F['WallRight'][:2], 0, -90):
        lattice_window(rm.g['WallRight'], R, Y+1.35, 1.28, .92, .74, O82_DARK, (2, 2))
    m = p_o82_sieves(R)
    prop(m, 'scoop', 'o82_sessola', lambda q, Q: b41_scoop(q, Q, O82_FLOUR), .06, -.33, .845, 70)
    prop(m, 'loaf', 'o82_pane', lambda q, Q: loaf_o82(q, Q), .55, -.44, .82, 20)
    prop(m, 'knife', 'o82_coltello', lambda q, Q: knife(q, Q, 0, 0, 0), .36, -.47, .822, 65)
    on_wall(rm, F, 'WallRight', m, Y+1.35, out=.10)
    on_wall(rm, F, 'WallRight', p_o82_hung_sieves(R), Y+2.66, 2.06, .15, False)
    # vicino alla porta
    m = p_o82_pegs(R)
    on_wall(rm, F, 'WallFront', m, .66, 1.72, .06, False)
    m = p_barrel(R, .25, .58)
    turn(m, [(.262, .58, .8), (.268, .60, 1), (.262, .625, 1), (0, .63, 1)], O82_PALE, reg=W_PAINT[1], n=26)
    prop(m, 'hat', 'o82_berretto', o82_hat, .0, .0, .632, 30)
    rm.put(m, X-.42, -Y+.44, 0)
    rm.put(o82_broom(R), .92, -Y+.16, 0, solid=False)
    # sotto l'apertura: la panca di chi guarda il tempo
    m = p_bench(R, 1.35, .32, .44, O82_WOOD)
    prop(m, 'cushion', 'o82_cuscino', lambda q, Q: soft(q, (0, 0, 0), (.36, .30, .085), '#C4502E', 3.2, .04, 20, 10), -.38, -.16, .44, 6)
    prop(m, 'toy', 'o82_girandola', o82_whirl, .16, -.17, .442, 25)
    on_wall(rm, F, 'WallFront', m, tv, out=.13)
    # sacchi portati stamattina, in fila lungo la parete delle lame di luce
    m = MB()
    for i, (yy, r, hh, fi, bd) in enumerate(((-2.94, .24, .64, None, 0), (-2.42, .23, .58, O82_G6[3][0], 3), (-1.90, .25, .66, None, 5))):
        b41_sack(m, R, -X+.44+.03*(i % 2), yy, 0, r, hh, fi, ('#D6C094', '#CDB68C', '#C9B084')[i % 3], O82_G6[bd][0])
    b41_sack(m, R, -X+.92, -2.90, 0, .22, .54, O82_GRAIN, '#D6C094', O82_G6[0][0])
    b41_grains(m, R, -X+1.05, -2.4, .7, .6, 70)
    rm.put(m, 0, 0, solid=False)
    rm.box((-X, -Y, 0), (-X+.72, -1.66, .62))
    rm.box((-X+.70, -Y, 0), (-X+1.15, -2.66, .5))
    m = MB()
    prop(m, 'boots', 'o82_stivali', lambda q, Q: boots(q, Q, 0, 0, 0, '#7A5232'), 1.62, 2.02, .004, 215)
    prop(m, 'scoop', 'o82_sessola_giu', lambda q, Q: b41_scoop(q, Q), -1.05, .62, .004, 200)
    prop(m, 'coil', 'o82_fune', lambda q, Q: merge(q, p_rope_coil(Q, .17, 6)), 1.32, 1.18, .004, 0)
    rm.put(m, 0, 0, solid=False)
    # la caccia: orme bianche dal sacco della farina al gatto, la tana nel battiscopa
    o82_paws(b, [(.30, .38), (-.42, .50), (-.80, .05), (-1.15, -.85), (-1.85, -1.88)])
    rm.put(p_o82_cat(R), -2.16, -2.02, 148, solid=False)
    rm.g['Base'].M = Matrix()
    rm.box((-2.45, -2.12, 0), (-1.90, -1.92, .22))
    return rm


def loaf_o82(m, Q):
    """Pagnotta tonda col taglio a croce, infarinata."""
    soft(m, (0, 0, 0), (.23, .22, .115), '#C98A44', 2.3, .04, 24, 13)
    for a in (0, 90):
        with put(m, 0, 0, 0, a+20):
            tube(m, [(-.075, 0, .096), (-.03, 0, .113), (.03, 0, .113), (.075, 0, .096)], .009, .007, '#F0DDB0', 7, PLASTER, 4)


ROOMS.update(hp_post_mill=hp_post_mill)
THEME_OF.update(hp_post_mill='d42_inn')
FEW.update(hp_post_mill=12)
