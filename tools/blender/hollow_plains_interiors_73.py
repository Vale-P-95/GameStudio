# Interni delle Strette, seconda serie: la torre delle maree del porto alto (esterno: coast_tide_tower in village_kit/lands.py).
# Sala tonda: pietra grigio-malva sotto, assi verde acqua sopra. Un pozzo in contatto col mare muove una ruota di rame che dice quant'e' alta la marea.
O73_R, O73_H, O73_Z = 3.85, 4.40, 2.20                                                               # raggio, soffitto, fine della pietra
O73_STONE = ('#A096B8', '#9088AA', '#AEA4C0', '#867E9E', '#A89CB0', '#988CB0')
O73_TEAL = ('#74C2C6', '#66B4BA', '#82CCCC', '#5EA8B0', '#78C4C2')
O73_WOOD, O73_DARK, O73_PALE = '#86604A', '#5E4438', '#C9A27A'
O73_COP, O73_COPD, O73_YEL, O73_COR, O73_SEA, O73_CRE = '#C8764A', '#8E4E34', '#E6B53A', '#CF6248', '#3E8F8A', '#EFE3C8'
O73_WIN = ((30, .56, 1.12, 2.08), (163, .56, 1.12, 2.08), (200, .56, 1.12, 2.08), (5, .50, 1.12, 2.08))  # finestre strette: gradi, larghezza, davanzale, colmo
O73_ROWS = (.27, .22, .25, .23, .26, .22, .25, .24, .26)
O73_WELL = (0., 2.42)


def o73_xyz(r, d, z=0.):
    a = math.radians(d)
    return Vector((r*math.cos(a), r*math.sin(a), z))


def o73_sag(w):
    """Distanza dal muro tondo a cui un pezzo dritto largo w non lo buca con gli angoli."""
    return O73_R-math.sqrt(O73_R**2-(w/2)**2)


def o73_courses(mb, R, a0, a1, holes):
    """Conci di pietra a corsi sul muro tondo, interrotti dai vani veri (gradi, larghezza, z basso, z alto)."""
    z = 0.
    for h in O73_ROWS:
        G = [(a0, a1)]
        for d, w, p, q in holes:
            if q <= z+.03 or p >= z+h-.03:
                continue
            e = math.degrees(math.asin(w/2/O73_R))
            G = [s for a, b in G for s in ((a, min(b, d-e)), (max(a, d+e), b)) if s[1]-s[0] > .8]
        for a, b in G:
            L = math.radians(b-a)*O73_R
            W = [R.uniform(.26, .58) for _ in range(max(1, round(L/.42)))]
            k = L/sum(W)
            t = a
            for w in W:
                w *= k
                dd = math.degrees(w/O73_R)
                with on_in(mb, O73_R*math.cos(math.radians(dd/2)), t+dd/2, z), put(mb, 0, 0, 0, 0, 90):
                    c = min(w, h)*R.uniform(.10, .22)
                    j = lambda: R.uniform(-.008, .008)
                    x = w/2
                    tile(mb, R, [(-x+c, j()*.4), (x-c, j()*.4), (x, c+j()), (x, h-c+j()), (x-c, h+j()*.4), (-x+c, h+j()*.4), (-x, h-c+j()), (-x, c+j())], R.choice(O73_STONE), S_PAINT, .045+R.uniform(-.008, .014), bev=.026, h=.085, gap=.006)
                t += dd
        z += h


def o73_boards(mb, R, a0, a1):
    """Assi in piedi verde acqua con i coprigiunti, dalla cornice al soffitto."""
    z0, h = O73_Z+.10, O73_H-O73_Z-.10
    with tint(mb, '#3E5E5A'):
        sheet(mb, lambda u, v: o73_xyz(O73_R+.03, lerp(a0, a1, u), lerp(z0, z0+h, v)), 26, 1, PLASTER, .8, None, flip=True)
    m = round((a1-a0)/4.6)
    s = (a1-a0)/m
    for i in range(m):
        with on_in(mb, O73_R, a0+s*(i+.5), z0+h/2):
            box(mb, R, (0, .012, 0), (2*O73_R*math.sin(math.radians(s/2))-.006, .040, h), R.choice(O73_TEAL), 2, bev=.010)
        with on_in(mb, O73_R-.018, a0+s*i, z0+h/2):
            box(mb, R, (0, 0, 0), (.045, .026, h), tuple_hex(R.choice(O73_TEAL), .90), 2, bev=.008)


def o73_window(mb, R, d, w, z0, z1):
    """Finestra stretta ad arco: spalle di pietra, vetro sul mare, croce di ferro, davanzale che scola fuori."""
    r = w/2
    zs = z1-r
    with on_in(mb, O73_R, d):
        with put(mb, 0, .27, z0):
            sea_pane(mb, w+.10, z1-z0+.05, d*.013, 1.)
        for s in (-1, 1):
            P = [(s*r*math.cos(math.pi/2*i/8), zs+r*math.sin(math.pi/2*i/8)) for i in range(9)]
            with tint(mb, '#8E8290'):
                for a, b in zip(P, P[1:]):
                    q = [(a[0], -.03, a[1]), (s*r*1.05, -.03, a[1]), (s*r*1.05, -.03, b[1]), (b[0], -.03, b[1])]
                    quad(mb, q if s > 0 else q[::-1], PLASTER, .92)
            for j in range(4):
                box(mb, R, (s*(r+.065), .10, lerp(z0, zs, (j+.5)/4)), (.17+.05*(j % 2), .40, (zs-z0)/4-.010), R.choice(('#C2B6B6', '#B6A9AE', '#CBBFBA')), 0, bev=.024)
        for i in range(7):
            a = math.pi*(i+.5)/7
            with put(mb, (r+.075)*math.cos(a), .10, zs+(r+.075)*math.sin(a), 0, 0, 90-math.degrees(a)):
                box(mb, R, (0, 0, 0), (math.pi*(r+.075)/7-.006, .42, .19), R.choice(('#C2B6B6', '#B6A9AE', '#CBBFBA')), 0, bev=.024)
        with put(mb, 0, .02, z0-.045, 0, -4):
            box(mb, R, (0, 0, 0), (w+.40, .52, .09), '#C6BAB8', 0, bev=.026)
        rod(mb, (0, .20, z0), (0, .20, z1), .011, IRONC, n=8)
        for q in (.36, .72):
            rod(mb, (-r, .20, lerp(z0, z1, q)), (r, .20, lerp(z0, z1, q)), .009, IRONC, n=8)


def o73_shell(rm, R):
    """Guscio: pavimento bagnato di malva, muro mezzo di pietra e mezzo di assi, cornice, ritti, travi e tavolato."""
    r = O73_R
    b, wb, wf, mc = (rm.g[k] for k in ('Base', 'WallBack', 'WallFront', 'Ceiling'))
    B = ngon(r, 60)
    under(b, B, '#5A4E58', -.04)
    cx, cy = O73_WELL
    fl_slabs(b, R, B, .58, ('#A49AB2', '#968CA6', '#B2A6B8', '#8A829C', '#AA9EA8'), .40, .014, lambda x, y: math.hypot(x-cx, y-cy) > 1.50)
    n = 26                                                                                            # corona di lastre a raggiera attorno al pozzo, col filo di rame che raccoglie l'acqua
    for i in range(n):
        P = [(cx+q*math.cos(a), cy+q*math.sin(a)) for q, a in ((1.05, 6.2832*(i+1)/n), (1.05, 6.2832*i/n), (1.74, 6.2832*i/n), (1.92, 6.2832*(i+.5)/n), (1.74, 6.2832*(i+1)/n))]
        if min(math.hypot(*q) for q in P) < r-.05:
            tile(b, R, clip(P, B), R.choice(('#7E8AA8', '#8890AA', '#7484A0', '#8E94AE')), S_PAINT, .012, gap=.010, bev=.028)
    D = [d for d in range(176, 366, 5)]
    tube(b, [(cx+1.42*math.cos(math.radians(d)), cy+1.42*math.sin(math.radians(d)), .014) for d in D], .014, col=O73_COP, n=6, reg=PLASTER, k=2)
    rim(rm, R, B, '#8E8290', t=.24)
    poly_box(rm, B, 4.4)
    rm.within = r-.3
    H = list(O73_WIN)+[(270, 1.24, 0, 2.16)]
    for mb, a0, a1 in ((wb, 0, 180), (wf, 180, 360)):
        h = [q for q in H if a0 < q[0] < a1]
        b41_wall(mb, R, r+.035, 0, O73_Z+.12, '#6E626E', a0, a1, h)
        o73_courses(mb, R, a0, a1, h)
        o73_boards(mb, R, a0, a1)
        for i in range(15):
            q0, q1 = lerp(a0, a1, i/15), lerp(a0, a1, (i+1)/15)
            b41_sec(mb, r-.10, r+.06, q0+.06, q1-.06, O73_Z, O73_Z+.13, O73_WOOD, 2)
            b41_sec(mb, r-.115, r-.10, q0, q1, O73_Z+.040, O73_Z+.085, O73_COP, 2, PLASTER)
            b41_sec(mb, r-.10, r+.06, q0+.06, q1-.06, O73_H-.17, O73_H, O73_WOOD, 2)
    for y in (-2.45, -.85, .75, 2.15):                                                                # travi: ognuna posa su due ritti con la mensola di pietra
        x = math.sqrt(r*r-y*y)
        box(mc, R, (0, y, O73_H-.13), (2*x+.10, .20, .26), O73_WOOD, 0, bev=.028)
        for s in (-1, 1):
            d = math.degrees(math.atan2(y, s*x)) % 360
            m = wb if 0 < d < 180 else wf
            with on_in(m, r-.09, d):
                box(m, R, (0, 0, (O73_Z+O73_H)/2+.05), (.17, .15, O73_H-O73_Z-.12), O73_WOOD, 2, bev=.022)
                stone_box(m, R, (0, .0, O73_Z-.02), (.26, .22, .14), '#C2B6B6')
            seg(m, R, (s*(x-.14), y, O73_H-.85), (s*(x-.72), y, O73_H-.22), (.10, .11), O73_DARK, .018)
    n = 30
    for i in range(n):
        x0, x1 = lerp(-r, r, i/n), lerp(-r, r, (i+1)/n)
        L = math.sqrt(max(.2, r*r-min(abs(x0), abs(x1))**2))
        box(mc, R, ((x0+x1)/2, 0, O73_H+.025), (2*r/n-.008, 2*L+.08, .05), R.choice(('#A98466', '#9A765A', '#B49072', '#8E6C54')), 1, bev=.010)
    with on_in(wf, r+.10, 270), tint(wf, '#7A6E80'):                                                  # muratura dietro gli angoli dell'arco della porta
        quad(wf, [(-.70, 0, 0), (.70, 0, 0), (.70, 0, 2.30), (-.70, 0, 2.30)], PLASTER, .7)
    with on_in(wf, r-.03, 270):
        door_in(wf, R, 0, 1.15, 2.12, '#4FA8A2', True, O73_WOOD)
    for d, w, z0, z1 in O73_WIN:
        o73_window(wb if d < 180 else wf, R, d, w, z0, z1)
    rm.exits += [dict(to='outside', at=[0, 0, r-.30])]
    rm.info = dict(size=[2*r, 2*r, O73_H], spawn=[0, .05, 2.90], cam='front', sky=2.2)


def o73_disc(mb, c, r, t, col, n=22):
    """Disco liscio con asse verso la stanza (Y)."""
    with put(mb, *c, 0, 90):
        turn(mb, [(0, -t/2, .7), (r*.90, -t/2, .8), (r, -t*.25, .95), (r, t*.25, 1), (r*.90, t/2, 1), (0, t/2, 1)], col, reg=PLASTER, n=n)


def p_o73_tide_gauge(R):
    """Il mareografo: il galleggiante di rame sale col mare nel pozzo, la catena passa sul tamburo e gira la ruota dentata, la ruota alza l'asta ad anelli davanti alla scala dipinta. Origine al centro del pozzo."""
    mb = MB()
    zw, rt = .60, .80
    for z0, z1, n, o in ((0, .13, 13, 0), (.13, .38, 15, 9), (.38, .62, 14, 3)):                      # vera di pietra a tre corsi
        for i in range(n):
            q = R.uniform(-.010, .012)
            ro = 1.15 if z0 == 0 else 1.05
            a0, a1 = 360*i/n+o, 360*(i+1)/n+o
            b41_sec(mb, rt+.02, ro+q, a0+.35, a1-.35, z0+.004, z1-.004, R.choice(O73_STONE), 4, S_PAINT[i % 3], (.74, 1.))
    turn(mb, [(1.02, 0, .5), (1.02, .64, .6)], '#6E626E', reg=PLASTER, n=48)
    for i in range(12):                                                                               # cordolo di legno di mare, liscio dove ci si appoggia
        with put(mb, 0, 0, 0, 30*i):
            P = [o73_xyz(.935, a, .675) for a in (.6, 8, 15, 22, 29.4)]
            for s, e, zz in ((0, 1, .0),):
                tube(mb, [p+Vector((0, 0, zz)) for p in P], .074, col=(O73_WOOD, '#94705A')[i % 2], n=12, reg=W_PAINT[1], k=2)
        p = o73_xyz(.935, 30*i, .675)
        a = math.radians(30*i)
        with put(mb, p.x, p.y, p.z, 30*i+90):
            with put(mb, 0, 0, 0, 0, 0, 90):
                turn(mb, [(.074, -.035, .7), (.084, -.030, 1), (.084, .030, 1), (.074, .035, .7)], O73_COP, reg=PLASTER, n=16)
    for z in (.20, .52):
        with put(mb, 0, 0, z):
            turn(mb, [(1.055, -.022, .6), (1.074, -.018, 1), (1.074, .018, 1), (1.055, .022, .8)], O73_COP, reg=PLASTER, n=64)
        for i in range(16):
            p = o73_xyz(1.076, 22.5*i+5, z-.012)
            soft(mb, tuple(p), (.026, .026, .024), '#E09A68', 2, 0, 7, 5)
    turn(mb, [(rt, .66, 1.), (rt, .60, .8), (rt+.004, .50, .6), (rt, .30, .4)], '#7E9A86', reg=S_PAINT[0], n=48)
    fx = -.46

    def wz(u, v):                                                                                     # acqua: cerchi attorno al galleggiante e contro la pietra
        q = rt*v
        x, y = q*math.cos(6.2832*u), q*math.sin(6.2832*u)
        e = math.hypot(x-fx, y)
        return Vector((x, y, zw+.007*math.sin(e*38)*math.exp(-e*2.2)+.004*math.sin(x*13+y*9)))

    def wc(u, v):
        p = wz(u, v)
        e = math.hypot(p.x-fx, p.y)
        k = n3((p.x*3.1, p.y*3.1, 2), 1.)
        a, b = hx('#2F9486'), hx('#7FD8BE')
        t = max(0, min(1, .30+.55*k+.45*math.sin(e*38)*math.exp(-e*2.4)))
        c = tuple(lerp(i, j, t) for i, j in zip(a, b))
        f = max(0, min(1, (v-.955)/.03)) if n3((u*22 % 22, 1, 1), 1.) > -.25 else 0
        f = max(f, .8*(abs(e-.262) < .016))
        return tuple(lerp(i, j, f*.8) for i, j in zip(c, hx('#E6F6EA')))
    with icy(mb), tint(mb, '#FFFFFF'):
        o = mb.t
        mb.t = None
        sheet(mb, wz, 72, 30, PLASTER, 1., lambda u, v: (.42, .42), flip=True)
        k = len(mb.c)-73*31
        for i in range(73):
            for j in range(31):
                mb.c[k+i*31+j] = wc((i % 72)/72, j/30)
        mb.t = o
    # galleggiante di rame a due calotte, cintura gialla e golfare
    with put(mb, fx, 0, zw-.17):
        turn(mb, [(0, 0, .5), (.12, .015, .7), (.20, .07, .8), (.235, .15, .95), (.238, .165, .8), (.238, .215, 1), (.232, .225, .95), (.200, .30, 1), (.12, .355, 1), (.045, .375, 1), (.030, .40, 1), (.034, .43, 1), (0, .44, 1)], O73_COP, reg=PLASTER, n=36, sm=1)
        turn(mb, [(.238, .180, .8), (.250, .185, 1), (.250, .222, 1), (.238, .228, .8)], O73_YEL, reg=PLASTER, n=36)
        for i in range(12):
            p = o73_xyz(.222, 30*i, .248)
            soft(mb, tuple(p), (.022, .022, .020), '#E8A878', 2, 0, 7, 5)
        ring_rod(mb, (0, 0, .465), .036, .009, O73_COPD, 14, 'x')
    zc, rd, rg = 2.92, .46, .88
    # catena: dal galleggiante, sopra il tamburo, giu' al contrappeso
    arc = [(-rd*math.cos(math.pi*i/14), -.06, zc+rd*math.sin(math.pi*i/14)) for i in range(15)]
    chain(mb, [(fx, 0, zw+.33), (fx, -.06, zc)]+arc[1:]+[(rd, -.06, 1.86)], .034, '#A8653E')
    with put(mb, rd, -.06, 1.42):
        turn(mb, [(0, 0, .6), (.075, 0, .7), (.088, .02, 1), (.088, .30, 1), (.070, .335, 1), (.020, .35, .9), (.016, .40, .9), (0, .41, .9)], '#7A7480', reg=PLASTER, n=22)
        for z in (.08, .22):
            turn(mb, [(.088, z-.018, .8), (.094, z-.014, 1), (.094, z+.014, 1), (.088, z+.018, .8)], (O73_YEL, O73_COP)[z > .1], reg=PLASTER, n=22)
    # tamburo a gola davanti, ruota dentata dietro
    with put(mb, 0, 0, zc, 0, 90):                                                                    # asse Z locale verso la stanza
        turn(mb, [(rd-.07, -.05, .6), (rd+.035, -.05, .9), (rd+.035, -.025, 1), (rd-.03, .02, .7), (rd-.03, .10, .8), (rd+.035, .145, .9), (rd+.035, .17, 1), (rd-.07, .17, .9), (rd-.07, -.05, .5)], O73_WOOD, reg=W_PAINT[1], n=48)
        turn(mb, [(rg-.10, -.20, .6), (rg-.012, -.20, .85), (rg, -.19, 1), (rg, -.12, 1), (rg-.012, -.11, 1), (rg-.10, -.11, .95), (rg-.10, -.20, .5)], O73_COP, reg=PLASTER, n=72)
        turn(mb, [(rg-.075, -.112, .8), (rg-.070, -.100, 1), (rg-.045, -.100, 1), (rg-.040, -.112, .8)], '#E09A68', reg=PLASTER, n=72)
        turn(mb, [(0, -.24, .6), (.13, -.24, .8), (.13, -.08, 1), (.10, -.06, 1), (.10, .19, 1), (.075, .22, 1), (0, .23, 1)], O73_COPD, reg=PLASTER, n=26)
        for i in range(8):
            a = math.pi/4*i+.2
            tube(mb, [(.10*math.cos(a), .10*math.sin(a), -.155), (.42*math.cos(a+.22), .42*math.sin(a+.22), -.155), ((rg-.08)*math.cos(a+.10), (rg-.08)*math.sin(a+.10), -.155)], .030, .022, O73_COP, 9, PLASTER, 5)
            tube(mb, [(.08*math.cos(a), .08*math.sin(a), .06), ((rd-.05)*math.cos(a), (rd-.05)*math.sin(a), .06)], .022, .022, O73_PALE, 8, W_PAINT[1], 2)
    nt = 44
    for i in range(nt):                                                                               # denti: legno giallo di riporto, si cambiano uno per uno
        a = 6.2832*i/nt
        c, s = math.cos(a), math.sin(a)
        e = (s*.038, -c*.038)
        f = (s*.022, -c*.022)
        r0, r1 = rg-.02, rg+.062
        L = [(r0*c+k*e[0], y, zc+r0*s+k*e[1]) for y in (.115, .195) for k in (-1, 1)]
        T = [(r1*c+k*f[0], y, zc+r1*s+k*f[1]) for y in (.115, .195) for k in (-1, 1)]
        b41_hull(mb, L+T, ((4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)), '#D9A552' if i % 9 else O73_CRE)
    # telaio: due ritti, due traversi, forcella appesa alla trave
    for x in (-1.22, 1.44):
        box(mb, R, (x, .36, O73_H/2-.05), (.15, .16, O73_H-.1), O73_WOOD, 2, bev=.022)
        box(mb, R, (x, .33, .09), (.27, .30, .18), '#B6A9AE', 0, bev=.03)
    for z in (zc, 3.94):
        box(mb, R, (.11, .36, z), (2.60, .13, .19), O73_WOOD, 0, bev=.022)
    o73_disc(mb, (0, .285, zc), .15, .05, O73_COPD)
    rod(mb, (0, .30, zc), (0, -.36, zc), .034, '#77717C', n=14)
    for s in (-1, 1):
        seg(mb, R, (s*.30, -.29, 4.20), (s*.045, -.29, zc-.05), (.085, .075), O73_WOOD, .016)
        curve_seg(mb, R, (-1.22 if s < 0 else 1.44, .36, 3.35), (-.95 if s < 0 else 1.17, .36, 3.80), (-.62 if s < 0 else .84, .36, 3.90), (.075, .08), O73_DARK)
    box(mb, R, (0, -.29, zc-.02), (.24, .12, .20), O73_COPD, 0, bev=.03)
    o73_disc(mb, (0, -.365, zc), .055, .05, O73_YEL)
    # scala di legno a fasce: dal verde fondo al corallo, tacche e pioli delle maree passate
    x0, w, za, zb = 1.44, .36, 1.00, 3.72
    y = .255
    Z = ((za, '#2F7C80'), (1.55, '#5FB0A6'), (2.10, O73_CRE), (2.62, O73_YEL), (3.14, O73_COR), (zb, None))
    for (z0, c), (z1, _) in zip(Z, Z[1:]):
        for s in (-1, 1):
            box(mb, R, (x0+s*w/4, y, (z0+z1)/2), (w/2-.003, .035, z1-z0-.004), tuple_hex(c, 1 if s > 0 else .94), 2, bev=.005)
    for s in (-1, 1):
        box(mb, R, (x0+s*(w/2+.018), y-.01, (za+zb)/2), (.036, .07, zb-za+.06), O73_WOOD, 2, bev=.010)
    for z in (za-.03, zb+.03):
        box(mb, R, (x0, y-.015, z), (w+.13, .085, .06), O73_WOOD, 0, bev=.014)
    k = 0
    z = za+.09
    while z < zb-.04:
        L = .20 if k % 4 == 0 else .10
        box(mb, R, (x0+w/2-.01-L/2, y-.021, z), (L, .010, .014 if k % 4 else .022), O73_DARK, 0, bev=.003)
        z += .085
        k += 1
    for z, c in ((1.42, O73_CRE), (2.36, O73_CRE), (2.88, O73_COR)):
        rod(mb, (x0+.02, y-.01, z), (x0+.02, y-.085, z+.008), .010, O73_WOOD, n=8)
        soft(mb, (x0+.02, y-.088, z-.010), (.036, .036, .036), c, 2, 0, 9, 7)
    tube(mb, [(x0+.02, y-.055, 2.36), (x0+.05, y-.06, 2.24), (x0+.03, y-.06, 2.12)], .007, col=O73_COR, n=6, reg=PLASTER)
    # asta con gli anelli colorati, cremagliera contro la ruota, mano di rame che indica
    xr, yr = rg+.17, .155
    rod(mb, (xr, yr, .98), (xr, yr, 3.60), .021, O73_PALE, n=14, reg=W_PAINT[1])
    box(mb, R, (xr-.030, yr, 2.72), (.028, .060, 1.66), O73_COPD, 2, bev=.004)
    for i in range(27):
        box(mb, R, (xr-.056, yr, 1.93+.0605*i), (.030, .056, .026), '#E09A68', 2, bev=.007)
    for i in range(8):
        z = 1.04+.105*i
        c = (O73_YEL, O73_SEA, O73_CRE, O73_COR)[i % 4]
        turn(mb, [(.020, z, .6), (.043, z+.004, .85), (.052, z+.024, 1), (.052, z+.052, 1), (.043, z+.072, 1), (.020, z+.076, .8)], c, (xr, yr, 0), PLASTER, 20)
    for z in (1.93-.01, 3.50):
        for s in (-1, 1):
            rod(mb, (xr+.20, y, z), (xr+.030, yr+s*.040, z), .009, O73_COPD, n=8)
        ring_rod(mb, (xr, yr, z), .046, .010, O73_COP, 20)
    zp = 2.80
    with tint(mb, O73_COP):
        V = [(xr-.01, -.012, -.035), (xr+.24, -.012, -.030), (xr+.42, -.012, 0), (xr+.24, -.012, .030), (xr-.01, -.012, .035)]
        W = [(a, b+yr-.03, c+zp) for a, b, c in V]
        both(mb, W, [(0, 1, 2, 3, 4)], [uv(PLASTER, .4, .4)]*5, [(1.,)*3]*5)
    tube(mb, [(xr, yr-.044, zp-.032), (xr+.24, yr-.044, zp-.028), (xr+.42, yr-.044, zp), (xr+.24, yr-.044, zp+.028), (xr, yr-.044, zp+.032)], .008, col='#E8A878', n=6, reg=PLASTER, k=1)
    turn(mb, [(.021, zp-.05, .8), (.042, zp-.045, 1), (.042, zp+.045, 1), (.021, zp+.05, .9)], O73_COPD, (xr, yr, 0), PLASTER, 18)
    # campanello: se la marea arriva in cima l'asta lo batte da sola
    rod(mb, (xr, yr, 3.60), (xr, yr, 3.66), .012, IRONC, n=8)
    soft(mb, (xr, yr, 3.65), (.045, .045, .045), O73_YEL, 2, 0, 10, 7)
    with put(mb, xr, yr, 3.75):
        bell(mb, .085, .13, '#C9923E')
    rod(mb, (xr, .30, 3.93), (xr, yr, 3.93), .014, IRONC, n=8)
    return mb


def p_o73_bells(R, w=1.55):
    """Le tre campane d'avviso sul loro ceppo: la grande per la marea alta, la mezzana per la nebbia, la piccola per dire che si puo' rientrare. Ogni corda ha l'impugnatura del suo colore. Origine al muro, a terra."""
    mb = MB()
    zh, y = 3.60, -.36
    for s in (-1, 1):
        x = s*(w/2-.06)
        box(mb, R, (x, -.035, zh-.12), (.13, .07, .84), O73_WOOD, 2, bev=.016)
        seg(mb, R, (x, -.03, zh), (x, y-.12, zh), (.10, .11), O73_WOOD, .016)
        curve_seg(mb, R, (x, -.06, zh-.46), (x, -.12, zh-.12), (x, y-.02, zh-.05), (.070, .075), O73_DARK)
        with put(mb, x, y, zh+.085, 0, 0, 90):
            turn(mb, [(.05, -.04, .7), (.085, -.035, 1), (.085, .035, 1), (.05, .04, .7)], O73_COPD, reg=PLASTER, n=18)
    with put(mb, 0, y, zh+.085, 0, 0, 90):
        turn(mb, [(0, -w/2, .7), (.045, -w/2, .8), (.052, -w/2+.02, 1), (.066, -w*.2, 1), (.066, w*.2, 1), (.052, w/2-.02, 1), (.045, w/2, .8), (0, w/2, .7)], O73_PALE, reg=W_PAINT[1], n=18)
    for x, r, h, c, k, zb in ((-.42, .205, .33, '#B9693E', O73_COR, 1.18), (.09, .160, .265, '#C08A3E', O73_YEL, 1.30), (.49, .118, .20, '#5E9A8E', O73_SEA, 1.42)):
        zt = zh+.02
        for s in (-1, 1):
            box(mb, R, (x+s*.045, y, zt), (.026, .145, .14), IRONC, 2, bev=.005)
        with put(mb, x, y, zt-.075-h):
            bell(mb, r, h, c)
            rod(mb, (0, 0, h*.6), (.02, 0, -.045), .011, IRONC, n=8)
            soft(mb, (.02, 0, -.085), (.060, .060, .070), IRONC, 2, 0, 11, 8)
        # leva di legno col settore di rame: la corda tira qui
        xl = x+r+.045 if x < .4 else x-r-.05
        seg(mb, R, (xl, y+.02, zh+.09), (xl, y-.24, zh+.02), (.040, .045), O73_WOOD, .008)
        soft(mb, (xl, y-.24, zh-.015), (.055, .055, .055), O73_COP, 2, 0, 10, 7)
        P = [(xl, y-.24, zh), (xl+.006, y-.235, 2.9), (xl-.010, y-.20, 2.1), (xl, y-.17, zb+.30)]
        tube(mb, P, .013, col=ROPE, n=8, reg=THATCH, k=6)
        for j in range(5):
            z = zb+.055*j
            turn(mb, [(.018, z, .7), (.034, z+.012, .95), (.036, z+.028, 1), (.032, z+.045, 1), (.018, z+.056, .8)], k if j % 2 == 0 else O73_CRE, (xl, y-.17, 0), PLASTER, 14)
        turn(mb, [(0, zb-.13, .7), (.036, zb-.13, .8), (.030, zb-.06, .95), (.020, zb, .9)], k, (xl, y-.17, 0), THATCH, 14)
    return mb


def o73_roll(mb, R, x, y, z, L, r, col, two=None):
    """Bandiera arrotolata sulla sua astina, coricata lungo X: spirale in testa, due lacci."""
    with put(mb, x, y, z, 0, 0, 90):
        turn(mb, [(0, -L/2, .6), (r*.90, -L/2, .75), (r, -L/2+.012, .95), (r*1.03, 0, 1), (r, L/2-.012, 1), (r*.90, L/2, .95), (0, L/2, .8)], col, reg=PLASTER, n=16)
        if two:
            turn(mb, [(r*1.02, L*.16, .8), (r*1.05, L*.17, 1), (r*1.05, L*.30, 1), (r*1.02, L*.31, .8)], two, reg=PLASTER, n=16)
        for s in (-1, 1):
            turn(mb, [(r, s*L*.38-.012, .7), (r*1.09, s*L*.38, 1), (r, s*L*.38+.012, .8)], O73_CRE, reg=PLASTER, n=16)
        rod(mb, (0, 0, -L/2-.045), (0, 0, L/2+.045), .009, O73_PALE, n=8, reg=W_PAINT[1])


def p_o73_flags(R, w=.86, H=1.92, d=.32):
    """Rastrelliera delle bandiere di segnalazione: un ripiano a culla per ogni colore; la gialla di oggi e' mezza srotolata."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -.05, H/2), (.055, .06, H), O73_WOOD, 2, bev=.012)
        box(mb, R, (s*(w/2-.03), -d+.03, H/2-.10), (.055, .06, H-.20), O73_WOOD, 2, bev=.012)
        for z in (.10, H-.22):
            seg(mb, R, (s*(w/2-.03), -.05, z), (s*(w/2-.03), -d+.03, z), (.040, .050), O73_DARK, .008)
    C_ = ((O73_YEL, O73_CRE), (O73_SEA, None), (O73_COR, O73_CRE), ('#EDE3CE', O73_COR), ('#7E7096', O73_YEL))
    for i, (c, two) in enumerate(C_):
        z = 1.50-.33*i
        for y in (-.07, -d+.05):                                                                      # due regoli in salita verso il fronte: i rotoli non rotolano
            box(mb, R, (0, y, z-.045+(.030 if y < -.1 else 0)), (w-.08, .040, .045), O73_WOOD, 0, bev=.008)
        box(mb, R, (0, -d/2, z-.060), (w-.10, d-.14, .018), O73_TEAL[i], 0, bev=.004)
        o73_disc(mb, (-w/2+.03, -d-.005, z+.01), .026, .014, c, 14)
        n = (2, 3, 3, 3, 2)[i]
        for j in range(n):
            o73_roll(mb, R, R.uniform(-.015, .015), -d/2+(-.060, .062, .002)[j], z+(.010, .010, .118)[j], w-.20, .058, tuple_hex(c, R.uniform(.94, 1.03)), two if j != 1 else None)
    f = lambda u, v: Vector((lerp(-w*.32, w*.30, u), -d-.012-.024*math.sin(math.pi*v)-.014*math.sin(u*13+v*2)*v, 1.545-.52*v-.05*math.sin(math.pi*u)*v))
    with tint(mb, O73_YEL):
        both_sheet(mb, f, 26, 14, .004)
    with tint(mb, O73_CRE):
        both_sheet(mb, lambda u, v: f(lerp(.36, .64, u), lerp(.0, 1., v))+Vector((0, -.007, 0)), 10, 14, .003)
    o73_roll(mb, R, 0, -d-.01, 1.56, w-.20, .038, O73_YEL)
    for s in (-1, 1):                                                                                 # sopra: la sagola avvolta pronta per l'asta
        rod(mb, (s*.20, -.05, H-.06), (s*.20, -.20, H-.03), .012, O73_DARK, reg=W_PAINT[1])
    box(mb, R, (0, -.05, H-.07), (w+.02, .05, .10), O73_WOOD, 0, bev=.012)
    for j in range(7):
        q = .012*j
        tube(mb, [(-.21, -.10-q*.8, H-.02), (-.24, -.11-q*.8, H-.16-q), (0, -.12-q*.8, H-.23-q), (.24, -.11-q*.8, H-.16-q), (.21, -.10-q*.8, H-.02), (0, -.09-q*.8, H-.035)], .0085, col=('#E6D2A2', '#D9C08A')[j % 2], n=6, reg=THATCH, k=4)
    return mb


def o73_lens(m, r=.20):
    """Lente a gradini della lanterna, asse Y, centro nell'origine."""
    with put(m, 0, 0, 0, 0, 90):
        with icy(m):
            turn(m, [(r*.98, .010, .75), (r*.86, .038, 1.05), (r*.84, .016, .72), (r*.66, .050, 1.1), (r*.64, .024, .74), (r*.44, .064, 1.12), (r*.42, .036, .78), (r*.22, .076, 1.1), (0, .080, 1.2)], '#A8DCCB', reg=PLASTER, n=40)
            turn(m, [(0, -.030, 1.), (r*.6, -.022, .9), (r*.98, -.006, .8)], '#8FCBBB', reg=PLASTER, n=40)
        turn(m, [(r*.96, -.030, .6), (r*1.10, -.028, .9), (r*1.12, 0, 1), (r*1.10, .030, 1), (r*.96, .034, .9), (r*.96, -.030, .6)], '#C9923E', reg=PLASTER, n=40)
    for i in range(8):
        a = .7854*i+.39
        soft(m, (r*1.04*math.cos(a), -.036, r*1.04*math.sin(a)-.008), (.018, .016, .018), '#8E6430', 2, 0, 7, 5)


def p_o73_signal_bench(R, w=1.42, d=.58, h=.84):
    """Banco sotto la finestra: la lanterna di segnalazione aperta, la lente sulla culla, il cappello tolto, le alette raddrizzate a meta'."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.03), (w+R.uniform(-.015, .015), d/3-.006, .06), ('#A07A5E', '#94705A', '#AC8668')[i], 0, bev=.014)
    for sx in (-1, 1):
        for y in (-.07, -d+.07):
            box(mb, R, (sx*(w/2-.09), y, (h-.06)/2), (.085, .085, h-.06), O73_WOOD, 2, bev=.016)
        seg(mb, R, (sx*(w/2-.09), -.07, .20), (sx*(w/2-.09), -d+.07, .20), (.05, .07), O73_DARK, .010)
    box(mb, R, (0, -d/2, .245), (w-.12, d-.16, .030), '#94705A', 0, bev=.008)
    box(mb, R, (0, -d+.05, h-.12), (w-.20, .035, .10), O73_TEAL[1], 0, bev=.010)
    # corpo della lanterna: rame ammaccato, bocca vuota, sportello aperto
    x = -.30
    with put(mb, x, -.28, h, -18):
        turn(mb, [(0, 0, .5), (.165, 0, .6), (.175, .015, 1), (.175, .045, 1), (.150, .060, .9)], O73_COPD, reg=PLASTER, n=32)
        g = lambda u, v: Vector((.150*math.cos(a := math.radians(lerp(-32, 212, u))), .150*math.sin(a), lerp(.055, .47, v)))
        for fl in (False, True):
            with tint(mb, O73_COP if not fl else '#8E4E34'):
                sheet(mb, lambda u, v, fl=fl: g(u, v)*1. if not fl else Vector((g(u, v).x*.955, g(u, v).y*.955, g(u, v).z)), 34, 6, PLASTER, lambda u, v: .88+.12*math.sin(v*9+u*7), lambda u, v: (.3+.2*u, .3+.2*v), flip=fl)
        for s in (-1, 1):
            a = math.radians(-32 if s > 0 else 212)
            rod(mb, (.147*math.cos(a), .147*math.sin(a), .05), (.147*math.cos(a), .147*math.sin(a), .475), .011, '#C9923E', n=8)
        turn(mb, [(.143, .465, .7), (.160, .470, 1), (.160, .495, 1), (.143, .500, .9), (.120, .497, .8), (.120, .470, .5)], '#C9923E', reg=PLASTER, n=32)
        turn(mb, [(0, .060, .7), (.060, .060, .8), (.066, .070, 1), (.066, .125, 1), (.040, .140, 1), (.018, .150, .9), (.018, .185, 1), (0, .188, 1)], '#C9923E', reg=PLASTER, n=20)
        soft(mb, (0, 0, .180), (.016, .010, .055), O73_CRE, 2, 0, 8, 6)
        for s in (-1, 1):                                                                             # maniglie di corda ai lati
            tube(mb, [(s*.150, .02, .36), (s*.205, .02, .34), (s*.210, .02, .25), (s*.150, .02, .22)], .010, col='#D9C08A', n=7, reg=THATCH, k=4)
        with put(mb, .135, -.085, 0, -62):                                                            # sportello ad alette, aperto verso la stanza
            for z in (.075, .455):
                rod(mb, (0, 0, z), (.20, 0, z), .008, '#C9923E', n=8)
            for q in (0, .20):
                rod(mb, (q, 0, .065), (q, 0, .465), .009, '#C9923E', n=8)
            for j in range(7):
                with put(mb, .10, 0, .108+.052*j, 0, (28, 28, 34, 12, 60, 30, 28)[j], (0, 0, 2, -5, 6, 0, 0)[j]):
                    box(mb, R, (0, 0, 0), (.185, .044, .005), O73_COP, 0, bev=.002)
    # lente sulla culla di legno col panno
    with put(mb, .20, -.24, h):
        with tint(mb, '#E8DCC0'):
            both_sheet(mb, lambda u, v: Vector((lerp(-.25, .25, u)+.015*math.sin(v*7), lerp(-.17, .15, v)+.012*math.sin(u*9), .009+.004*math.sin(u*17)*math.sin(v*11))), 22, 14, .003)
        for s in (-1, 1):
            seg(mb, R, (s*.10, -.09, .028), (s*.10, .11, .028), (.045, .040), O73_WOOD, .008)
            curve_seg(mb, R, (s*.17, .0, .025), (s*.13, .0, .055), (s*.095, .0, .040), (.05, .10), O73_WOOD)
        with put(mb, 0, .03, .265, 0, -12):
            o73_lens(mb, .200)
    # cappello col camino, posato di fianco
    with put(mb, .555, -.20, h):
        turn(mb, [(.150, 0, .5), (.162, .004, .9), (.160, .020, 1), (.125, .060, 1), (.070, .105, 1), (.066, .150, .9), (.086, .156, 1), (.086, .172, 1), (.040, .190, 1), (0, .194, 1)], O73_COP, reg=PLASTER, n=32)
        ring_rod(mb, (0, 0, .225), .032, .007, '#C9923E', 16, 'y')
        for i in range(8):
            p = o73_xyz(.0675, 45*i, .118)
            soft(mb, tuple(p), (.018, .018, .022), '#3E3034', 2, 0, 7, 5)
    prop(mb, 'tool', 'o73_pinze', o73_pliers, .08, -.50, h+.004, 24)
    prop(mb, 'tool', 'o73_cacciavite', o73_driver, .40, -.47, h+.012, -12)
    prop(mb, 'jug', 'o73_oliatore', o73_oiler, -.60, -.42, h+.002, 200)
    for i in range(7):                                                                                # viti nel piattino, che non vadano perse
        soft(mb, (-.055+R.uniform(-.026, .026), -.46+R.uniform(-.026, .026), h+.012), (.016, .012, .010), '#D9A552', 2, 0, 6, 4)
    turn(mb, [(0, .004, .7), (.050, .004, .7), (.060, .022, 1), (.054, .022, .9), (.046, .010, .7), (0, .009, .7)], '#7FB8AE', (-.055, -.46, h), PLASTER, 22)
    # sotto: vetri di scorta nella paglia e orcio dell'olio
    with put(mb, -.28, -d/2, .262):
        for s in (-1, 1):
            box(mb, R, (0, s*.150, .10), (.50, .018, .20), '#A98466', 0, bev=.005)
            box(mb, R, (s*.241, 0, .10), (.018, .30, .20), '#9A765A', 1, bev=.005)
        soft(mb, (0, 0, .0), (.47, .28, .15), '#D9BE7A', 5, .10, 22, 8, THATCH)
        for i, c in enumerate(('#A8DCCB', '#E8C878', '#D98A78')):
            with put(mb, -.15+.15*i, 0, .19, 8*i-8), icy(mb):
                o73_disc(mb, (0, 0, 0), .095, .016, c, 26)
    with put(mb, .34, -d/2, .262):
        turn(mb, [(0, 0, .5), (.105, 0, .6), (.135, .06, .9), (.140, .16, 1), (.105, .25, 1), (.050, .285, .9), (.048, .315, 1), (.060, .325, 1), (.040, .328, .6), (0, .320, .5)], '#4E8C88', reg=PLASTER, n=28, sm=1)
        turn(mb, [(0, .318, .7), (.038, .318, .8), (.034, .350, 1), (0, .354, 1)], '#C9A27A', reg=W_PAINT[1], n=16)
    return mb


def o73_pliers(m, Q):
    """Pinze da lanternaio."""
    for s in (-1, 1):
        tube(m, [(-.10, s*.034, .009), (-.05, s*.030, .009), (0, s*.004, .009), (.055, -s*.012, .009)], .0075, .005, '#77717C', 8, PLASTER, 4)
        tube(m, [(-.105, s*.034, .009), (-.052, s*.0305, .009)], .0105, col=O73_COR, n=9, reg=PLASTER, k=3)
    soft(m, (.002, 0, 0), (.026, .026, .020), '#5E5A64', 2, 0, 10, 7)


def o73_driver(m, Q):
    """Cacciavite col manico di legno giallo."""
    with put(m, 0, 0, 0, 0, 0, 90):
        turn(m, [(0, -.10, .7), (.011, -.10, .8), (.014, -.08, 1), (.010, -.05, .95), (.014, -.02, 1), (.009, 0, .9), (.004, .002, .9), (.0035, .10, 1), (0, .102, 1)], O73_YEL, reg=PLASTER, n=12)


def o73_oiler(m, Q):
    """Oliatore di rame dal becco lungo."""
    turn(m, [(0, 0, .6), (.052, 0, .7), (.055, .010, 1), (.048, .045, 1), (.018, .085, 1), (.012, .100, 1), (0, .102, 1)], O73_COP, reg=PLASTER, n=22, sm=1)
    tube(m, [(0, 0, .095), (.025, 0, .125), (.085, 0, .150), (.150, 0, .158)], .008, .003, O73_COP, 8, PLASTER, 5)
    tube(m, [(-.044, 0, .030), (-.085, 0, .045), (-.078, 0, .082), (-.022, 0, .080)], .005, col='#C9923E', n=7, reg=PLASTER, k=5)


def o73_boat(m, Q, col='#E6B53A', sail='#F2E6CC'):
    """Barchetta di legno della lavagna del porto: scafo a guscio, albero e vela."""
    f = lambda u, v: (lambda t, q: Vector((lerp(-.085, .095, u), .034*q*t, .042-.040*(1-abs(t)**2.2)*q+.012*abs(2*u-1)**2)))(2*v-1, max(.02, 1-abs(2*u-1)**2.4)**.7)
    with tint(m, col):
        both_sheet(m, f, 16, 10, .0025)
        sheet(m, lambda u, v: (lambda p: Vector((p.x, p.y*.98, .036+.010*abs(2*u-1)**2)))(f(u, v)), 16, 2, PLASTER, .72, lambda u, v: (.4, .4))
    rod(m, (.008, 0, .02), (.008, 0, .165), .004, O73_WOOD, n=7, reg=W_PAINT[1])
    both(m, [(.002, 0, .160), (.002, 0, .058), (-.072, .010, .062)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx(sail))]*3)
    both(m, [(.014, 0, .148), (.014, 0, .060), (.078, -.007, .062)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx(col))]*3)


def p_o73_harbour_board(R, w=1.30, h=.98):
    """Tavola delle barche: ogni barca del porto e' un modellino. Sotto, al molo, quelle rientrate; sopra, fra le onde, quella ancora fuori. Origine al centro della tavola, sul muro."""
    mb = MB()
    for i in range(5):
        box(mb, R, (0, -.022, -h/2+h*(i+.5)/5), (w, .030, h/5-.005), ('#2F7C80', '#3E8F8A', '#55A39A', '#7FBDB0', '#D9CDB4')[i], 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(w/2+.020), -.032, 0), (.055, .062, h+.09), O73_WOOD, 2, bev=.012)
        box(mb, R, (0, -.032, s*(h/2+.020)), (w+.10, .062, .055), O73_WOOD, 0, bev=.012)
    for k, (z, c, y) in enumerate(((.17, '#8FCBBB', -.052), (.09, '#5FB0A6', -.070), (.01, '#3E8F8A', -.088))):   # tre file d'onde ritagliate nel legno
        n = 78
        top = lambda t, z=z, k=k: z+.030*abs(math.sin(t*w*5.2+k*.9))**.7
        V = [(lerp(-w/2+.01, w/2-.01, i/n), y, zz) for i in range(n+1) for zz in (z-.075, top(i/n))]
        with tint(mb, c):
            mb.add(V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], [uv(PLASTER, .3+.3*i/n, .4+.1*j) for i in range(n+1) for j in (0, 1)], [.82, 1.]*(n+1), smooth=False)
            mb.add([(a, y+g, b) for a, _, b in V[1::2] for g in (0, .014)], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+2), [1.1]*(2*n+2), smooth=False)
    box(mb, R, (0, -.105, -h/2+.17), (w-.04, .16, .030), '#A98466', 0, bev=.008)                      # il molo: mensola con le bitte
    for i in range(7):
        x = lerp(-w/2+.05, w/2-.05, i/6)
        turn(mb, [(.013, -.02, .8), (.013, .040, 1), (.020, .046, 1), (.018, .058, 1), (0, .062, 1)], O73_DARK, (x, -.172, -h/2+.19), W_PAINT[1], 12)
    B = ((O73_COR, '#F2E6CC'), ('#5E9A8E', '#F2E6CC'), None, ('#8E7EA2', '#EBD9B0'), ('#D9C7A4', '#D98A78'), (O73_SEA, '#F2E6CC'))
    for i, q in enumerate(B):
        x = lerp(-w/2+.145, w/2-.145, i/5)
        if q:
            with put(mb, x, -.095, -h/2+.186, R.uniform(-8, 8), s=1.08):
                o73_boat(mb, R, *q)
        else:
            o73_disc(mb, (x, -.110, -h/2+.188), .010, .010, O73_YEL, 10)
    prop(mb, 'toy', 'o73_barca_gialla', o73_boat, .23, -.074, .175, 0)
    for s, x in ((1, -.46), (1, -.40)):                                                               # due rondini di mare e un sole di rame
        tube(mb, [(x-.045, -.040, .345+.05*(x+.46)*10), (x-.018, -.042, .362+.05*(x+.46)*10), (x, -.042, .345+.05*(x+.46)*10), (x+.018, -.042, .362+.05*(x+.46)*10), (x+.045, -.040, .345+.05*(x+.46)*10)], .0045, col=O73_CRE, n=5, reg=PLASTER, k=3)
    o73_disc(mb, (.46, -.042, .355), .055, .016, O73_COP, 24)
    return mb


def o73_hat(m, Q):
    """Cappello di tela cerata a falda lunga dietro."""
    f = lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a)*1.10+.02*(v > .5), (.105*(1-(v/.55)**2.6) if v < .55 else -.030*((v-.55)/.45)**1.2*(1+.7*max(0, math.sin(a))))+.034)))(6.2832*u, .098*min(1, v/.55)**.6+(.085*(v-.55)/.45*(1+.35*max(0, math.sin(a_))) if v > .55 else 0) if (a_ := 6.2832*u) is not None else 0)
    with tint(m, O73_YEL):
        both_sheet(m, lambda u, v: f(1-u, v), 32, 16, .003)
    turn(m, [(.100, .030, .7), (.106, .036, 1), (.106, .050, 1), (.098, .056, .8)], '#8E6430', reg=PLASTER, n=26)


def p_o73_oil_rail(R, w=1.36):
    """Cerate ad asciugare: rastrelliera al muro con quattro pioli; uno e' vuoto, la sua cerata e' in mare."""
    mb = MB()
    z = 1.86
    box(mb, R, (0, -.030, z), (w, .050, .13), O73_WOOD, 0, bev=.014)
    X = (-.50, -.17, .17, .50)
    for x in X:
        tube(mb, [(x, -.05, z), (x, -.12, z+.005), (x, -.150, z+.045)], .014, .011, O73_COPD, 8, PLASTER)
    with put(mb, 0, 0, z-.02):
        oilskin(mb, R, X[0], 1.08, .44, O73_YEL)
        oilskin(mb, R, X[1], .98, .42, '#4E9A94')
        oilskin(mb, R, X[3], 1.12, .44, '#DDA432')
    return mb


def p_o73_drip_tray(R, w=1.36):
    """Vaschetta di rame sotto le cerate: bordo tondo, piedini, doghe per gli stivali. Manca il paio di chi e' fuori."""
    mb = MB()
    box(mb, R, (0, -.24, .055), (w-.04, .40, .018), O73_COPD, 0, bev=.004)
    P = [(-w/2+.05, -.05), (w/2-.05, -.05), (w/2-.05, -.43), (-w/2+.05, -.43)]
    for a, b in zip(P, P[1:]+P[:1]):
        rod(mb, (*a, .085), (*b, .085), .017, O73_COP, n=10)
        seg(mb, R, (*a, .070), (*b, .070), (.008, .035), O73_COP, .002)
    for a in P:
        soft(mb, (*a, .064), (.044, .044, .044), O73_COP, 2, 0, 10, 7)
        rod(mb, (*a, 0), (*a, .06), .014, O73_COPD, n=8)
    with icy(mb), tint(mb, '#7FB0A8'):
        sheet(mb, lambda u, v: Vector((lerp(-.44, .30, u)+.05*math.sin(v*6), -.24+(v-.5)*.30*math.sin(math.pi*min(1, max(0, u*.98+.01)))**.6, .0665)), 22, 6, PLASTER, 1., lambda u, v: (.4, .4))
    for i in range(6):                                                                                # doghe perche' gli stivali non stiano a mollo
        box(mb, R, (lerp(-.50, .50, i/5), -.24, .082), (.085, .34, .018), '#B49072', 1, bev=.005)
    for x, c, s, a in ((-.55, '#6E5A50', .82, 4), (-.42, '#6E5A50', .82, -7), (-.23, '#4E7E7A', .74, 6), (-.11, '#4E7E7A', .74, -3), (.44, '#7A5A44', .84, 5), (.57, '#7A5A44', .84, -5)):
        boot(mb, R, x, -.22, .104, s, c, a, 1.05)
    return mb


def p_o73_stove(R, out=.52):
    """Stufetta panciuta di ghisa col giro di rame: fuoco piccolo, pentolino coperto tenuto in caldo, canna a gomito che esce dal muro nel suo collare di pietra."""
    mb = MB()
    for i in range(7):                                                                                # lastra che tiene le scintille lontano dal legno
        b41_sec(mb, 0, .50, 360/7*i+.6, 360/7*(i+1)-.6, 0, .045, R.choice(O73_STONE), 3, S_PAINT[i % 3])
    c = '#5E5862'
    for i in range(3):
        a = math.radians(90+120*i+30)
        tube(mb, [(.20*math.cos(a), .20*math.sin(a), .22), (.27*math.cos(a), .27*math.sin(a), .14), (.27*math.cos(a), .27*math.sin(a), .045)], .026, .020, c, 9, PLASTER, 4)
    turn(mb, [(0, .17, .5), (.20, .17, .6), (.245, .20, .85), (.255, .24, 1), (.230, .27, .85), (.27, .36, .95), (.295, .48, 1), (.27, .61, 1), (.225, .69, .95), (.250, .71, 1), (.262, .73, 1), (.262, .755, 1), (.235, .770, 1), (0, .775, .95)], c, reg=PLASTER, n=40)
    for z, r in ((.255, .243), (.695, .232)):
        with put(mb, 0, 0, z):
            turn(mb, [(r, -.016, .7), (r+.016, -.012, 1), (r+.016, .012, 1), (r, .016, .9)], O73_COP, reg=PLASTER, n=40)
    with put(mb, 0, -.275, .36):                                                                      # sportello con le feritoie
        with put(mb, 0, -.005, .115, 0, 90):
            turn(mb, [(0, 0, .8), (.112, 0, .8), (.120, .010, 1), (.112, .028, 1), (.088, .030, .9)], '#4E4852', reg=PLASTER, n=28)
        with glow(mb, '#F08A2A'):
            for j in range(4):
                L = (.050, .068, .068, .050)[j]
                zz = .070+.030*j
                quad(mb, [(-L, -.036, zz-.009), (L, -.036, zz-.009), (L, -.036, zz+.009), (-L, -.036, zz+.009)], PLASTER, 1.)
        soft(mb, (.135, -.030, .10), (.024, .040, .030), O73_COP, 2, 0, 9, 7)
    # pentolino coperto tenuto in caldo
    with put(mb, -.095, -.075, .775):
        turn(mb, [(0, 0, .5), (.095, 0, .7), (.108, .015, 1), (.108, .095, 1), (.115, .102, 1), (.100, .118, 1), (.040, .134, 1), (.012, .137, .9), (.020, .152, 1), (0, .158, 1)], O73_COP, reg=PLASTER, n=28)
        for s in (-1, 1):
            tube(mb, [(s*.106, 0, .075), (s*.140, 0, .080), (s*.140, .0, .050), (s*.106, 0, .045)], .007, col='#C9923E', n=7, reg=PLASTER, k=4)
    return mb


def p_o73_flue(R, out=.52):
    """Canna della stufetta: sale, piega e va nel muro dentro il collare di pietra."""
    mb = MB()
    zt = 2.62
    tube(mb, [(.06, .05, .76), (.06, .05, 1.5), (.06, .05, 2.36), (.06, .10, 2.56), (.06, .24, zt), (.06, out+.02, zt)], .066, col='#6A6470', n=18, reg=PLASTER, k=6)
    for z in (.80, 1.45, 2.10):
        turn(mb, [(.066, -.020, .7), (.078, -.012, 1), (.078, .012, 1), (.066, .020, .8)], O73_COP if z != 1.45 else '#5A5460', (.06, .05, z), PLASTER, 22)
    with put(mb, .06, out-.05, zt, 0, 90):
        turn(mb, [(.070, -.05, .6), (.150, -.05, .8), (.160, .0, 1), (.150, .035, 1), (.070, .040, .9)], '#C2B6B6', reg=S_PAINT[0], n=26, wob=.02)
    return mb


def p_o73_cot(R, L=1.94, w=.78):
    """Branda di tela del turno di notte: due cavalletti a X, tela tesa, coperta scostata da chi si e' appena alzato. Lungo il muro, testa a destra."""
    mb = MB()
    h, y0 = .44, -.06
    for y in (y0-.02, y0-w+.02):
        rod(mb, (-L/2, y, h), (L/2, y, h), .024, O73_WOOD, n=12, reg=W_PAINT[1])
        for s in (-1, 1):
            soft(mb, (s*(L/2+.012), y, h-.030), (.050, .060, .060), O73_COP, 2.4, 0, 11, 8)
    for x in (-L/2+.22, 0, L/2-.22):
        for s in (-1, 1):
            a, b = (y0-.02, y0-w+.02) if s > 0 else (y0-w+.02, y0-.02)
            seg(mb, R, (x+s*.022, a, h), (x+s*.022, b, .0), (.040, .040), O73_DARK, .008)
        o73_x = y0-w/2
        rod(mb, (x-.055, o73_x, h/2), (x+.055, o73_x, h/2), .011, '#C9923E', n=8)
    f = lambda u, v: Vector((lerp(-L/2+.02, L/2-.02, u), lerp(y0+.004, y0-w-.004, v), h+.026-.060*math.sin(math.pi*v)**.8))
    with tint(mb, '#D9CDB4'):
        both_sheet(mb, f, 26, 12, .006)
    soft(mb, (-L*.06, y0-w/2, h-.020), (L*.80, w-.12, .10), '#E6DCC8', 6, .03, 28, 9)                  # pagliericcio
    soft(mb, (L/2-.25, y0-w/2+.02, h+.020), (.36, w-.22, .13), O73_CRE, 4, .06, 22, 10)

    def g(u, v):                                                                                      # coperta: distesa ai piedi, tirata indietro e raccolta verso la testa, un angolo a terra
        x = lerp(-L/2+.03, .22-.30*v, u)
        k = max(0, (u-.72)/.28)
        y = lerp(y0-.05, y0-w-.030, min(1, v/.72))
        top = h+.095+.075*math.sin(math.pi*min(1, k*1.05))*(1+.3*math.sin(v*9))+.008*math.sin(u*23+v*6)
        e = max(0, (v-.72)/.28)
        return Vector((x+.03*math.sin(v*5)*k, y-.045*math.sin(e*2.2)-.010*math.sin(u*19)*e, top-(.26+.12*k)*e))
    P = lambda u: O73_YEL if .10 < u < .15 or .19 < u < .21 else O73_CRE if .15 <= u <= .19 else None
    with tint(mb, '#4E9A94'):
        both_sheet(mb, g, 48, 26, .007)
    for a, b, c in ((.10, .135, O73_YEL), (.135, .165, O73_CRE), (.165, .20, O73_YEL)):
        with tint(mb, c):
            both_sheet(mb, lambda u, v: g(lerp(a, b, u), v)+Vector((0, -.004*(v > .7), .005)), 3, 26, .006)
    return mb


def p_o73_watch_table(R, w=.92, d=.52, h=.76):
    """Mensola di guardia a mezza luna sotto la finestra: due saette nel muro, niente gambe fra i piedi."""
    mb = MB()
    n = 5
    for i in range(n):
        x0, x1 = lerp(-w/2, w/2, i/n), lerp(-w/2, w/2, (i+1)/n)
        L = d*(1-(abs(x0+x1)/w)**2.6*.55)
        box(mb, R, ((x0+x1)/2, -L/2+.03, h-.022), (w/n-.005, L+.06, .044), ('#A07A5E', '#B08A6C', '#94705A')[i % 3], 1, bev=.012)
    box(mb, R, (0, -.03, h-.09), (w-.10, .06, .10), O73_WOOD, 0, bev=.014)
    for s in (-1, 1):
        box(mb, R, (s*.28, -.03, h-.30), (.075, .05, .52), O73_WOOD, 2, bev=.012)
        curve_seg(mb, R, (s*.28, -.04, h-.50), (s*.28, -.12, h-.16), (s*.28, -d*.72, h-.06), (.055, .06), O73_DARK)
    prop(mb, 'book', 'o73_registro', o73_log, .02, -.27, h+.002, 6)
    prop(mb, 'instrument', 'o73_clessidra', o73_glass, .34, -.15, h, 20)
    prop(mb, 'tankard', 'o73_tazza_guardia', lambda q, Q: mug(q, 0, 0, 0, '#4F8A86', 1.15), -.33, -.22, h, 140)
    return mb


def o73_log(m, Q):
    """Registro delle maree aperto: solo macchie di colore e onde, niente scritte."""
    for s in (-1, 1):
        f = lambda u, v, s=s: Vector((s*lerp(.002, .150, u), lerp(-.105, .105, v), .014+.020*math.sin(math.pi*min(1, u*1.15))**.8*(1-.4*u)))
        with tint(m, '#F2E8D0'):
            sheet(m, f, 12, 4, PLASTER, lambda u, v: .86+.14*min(1, u*5), lambda u, v: (.3+.2*u, .3+.2*v), flip=s < 0)
        box(m, Q, (s*.077, 0, .006), (.160, .222, .010), '#4E7E7A', 0, bev=.003)
        for j in range(6):
            c = (O73_SEA, '#5FB0A6', O73_YEL, O73_SEA, O73_COR, '#5FB0A6')[j]
            tube(m, [f(.18+.12*i, .14+.145*j+.022*math.sin(i*1.3+j))+Vector((0, 0, .0022)) for i in range(7)], .0026, col=c, n=4, reg=PLASTER, k=2)
    tube(m, [(0, .10, .022), (0, 0, .024), (0, -.115, .020), (.02, -.15, .004)], .004, col=O73_COR, n=5, reg=PLASTER)


def o73_glass(m, Q):
    """Clessidra di guardia: rame e vetro, sabbia gialla quasi tutta scesa."""
    for z in (0, .175):
        turn(m, [(0, z, .6), (.050, z, .8), (.055, z+.006, 1), (.050, z+.014, 1), (0, z+.015, 1)], O73_COP, reg=PLASTER, n=24)
    for i in range(3):
        a = 2.0944*i+.5
        rod(m, (.043*math.cos(a), .043*math.sin(a), .012), (.043*math.cos(a), .043*math.sin(a), .178), .0045, '#C9923E', n=8)
    turn(m, [(.018, .015, .8), (.034, .028, 1), (.030, .050, 1), (.006, .072, 1.05)], O73_YEL, reg=PLASTER, n=22, sm=1)
    with icy(m):
        turn(m, [(.006, .074, .9), (.007, .096, 1), (.030, .125, 1.1), (.034, .150, 1.1), (.020, .174, 1)], '#C6E6DC', reg=PLASTER, n=22, sm=1)
    turn(m, [(.0345, .147, .9), (.0355, .150, 1), (.0345, .153, .9)], O73_YEL, reg=PLASTER, n=22)


def p_o73_ring(R, r=.27):
    """Salvagente di sughero dipinto a quarti, con la corda da afferrare: sta accanto alla porta."""
    mb = MB()
    P = lambda d, q=r, y=-.075: (q*math.cos(math.radians(d)), y, q*math.sin(math.radians(d)))
    for i in range(4):
        tube(mb, [P(90*i+a) for a in (0, 15, 30, 45, 60, 75, 90)], .066, col=(O73_YEL, O73_CRE)[i % 2], n=16, reg=PLASTER, k=3)
        d = 90*i
        with put(mb, *P(d), 0, 0, -d):
            turn(mb, [(.066, -.028, .7), (.074, -.024, 1), (.074, .024, 1), (.066, .028, .8)], O73_SEA, reg=PLASTER, n=18)
        tube(mb, [P(d+4, r+.070), P(d+25, r+.095, -.085), P(d+45, r+.110, -.095), P(d+65, r+.095, -.085), P(d+86, r+.070)], .010, col='#D9C08A', n=7, reg=THATCH, k=4)
    rod(mb, (0, 0, r-.085), (0, -.16, r-.070), .014, O73_COPD, n=9)
    return mb


def p_o73_horn(R):
    """Tromba da richiamo di rame: si affaccia alla finestra e si grida alle barche. Appesa al suo gancio con la cinghia."""
    mb = MB()
    with put(mb, 0, -.15, -.30):
        turn(mb, [(.150, 0, .5), (.158, .004, .9), (.150, .016, 1), (.100, .10, 1), (.066, .22, 1), (.040, .38, 1), (.024, .50, 1), (.022, .52, 1), (.040, .545, 1), (.044, .560, 1), (.030, .562, .6)], O73_COP, reg=PLASTER, n=32, sm=1)
        turn(mb, [(.026, .52, .3), (.060, .22, .35), (.096, .10, .45), (.146, .004, .6)], O73_COPD, reg=PLASTER, n=32)
        for z, q in ((.22, .068), (.40, .040)):
            turn(mb, [(q-.004, z-.014, .7), (q+.006, z-.010, 1), (q+.006, z+.010, 1), (q-.006, z+.014, .8)], O73_YEL, reg=PLASTER, n=26)
        tube(mb, [(0, .070, .22), (0, .10, .34), (0, .085, .52), (0, .075, .60)], .010, col=O73_DARK, n=8, reg=PLASTER)
        tube(mb, [(0, .038, .42), (0, .06, .54), (0, .075, .60)], .010, col=O73_DARK, n=8, reg=PLASTER)
    rod(mb, (0, 0, .29), (0, -.12, .31), .013, O73_COPD, n=9)
    box(mb, R, (0, -.012, .28), (.12, .030, .16), O73_WOOD, 2, bev=.010)
    return mb


def p_o73_oars(R, L=1.92):
    """Due remi e il mezzo marinaio della lancia di soccorso, sui ganci alti: si prendono dalla branda in un passo."""
    mb = MB()
    for s in (-1, 1):
        box(mb, R, (s*.58, -.022, .02), (.09, .044, .56), O73_WOOD, 2, bev=.012)
        for z in (-.18, .02, .22):
            tube(mb, [(s*.58, -.04, z), (s*.58, -.12, z-.02), (s*.58, -.155, z+.02), (s*.58, -.15, z+.055)], .013, col=O73_COP, n=9, reg=PLASTER)
    for z, q, c in ((.035, 1, O73_YEL), (.235, -1, O73_SEA)):
        with put(mb, 0, -.098, z, 0, 0, 90*q):
            turn(mb, [(0, -L/2, .7), (.020, -L/2+.004, .9), (.020, -L/2+.12, 1), (.026, -L/2+.14, 1), (.026, L*.20, 1), (.022, L*.26, 1)], O73_PALE, reg=W_PAINT[1], n=14)
            f = lambda u, v: (lambda a, b: Vector((.082*b*math.cos(a), .014*math.sin(a)*(1.25-.5*v), lerp(L*.25, L/2, v))))(6.2832*u, .25+.75*math.sin(min(1, v*1.7)*math.pi/2) if v < .97 else .55)
            with tint(mb, c):
                sheet(mb, f, 26, 14, PLASTER, 1., lambda u, v: (.3+.2*v, .3+.2*u))
            turn(mb, [(.024, L*.14, .7), (.031, L*.145, 1), (.031, L*.19, 1), (.024, L*.195, .8)], O73_COP, reg=PLASTER, n=16)
    with put(mb, 0, -.098, -.165, 0, 0, 90):
        turn(mb, [(0, -L/2, .7), (.017, -L/2+.004, .9), (.017, L/2-.10, 1), (0, L/2-.10, 1)], O73_WOOD, reg=W_PAINT[1], n=12)
        turn(mb, [(.019, L/2-.20, .8), (.026, L/2-.19, 1), (.022, L/2-.06, 1), (.004, L/2+.03, 1), (0, L/2+.03, 1)], O73_COPD, reg=PLASTER, n=14)
        tube(mb, [(.016, 0, L/2-.09), (.075, 0, L/2-.06), (.085, 0, L/2-.12), (.060, 0, L/2-.16)], .011, .006, O73_COPD, 9, PLASTER, 4)
    return mb


def p_o73_skylight(R, w=.52, h=.92):
    """Finestra alta fra le assi: telaio di legno di mare, sportelli gialli aperti, vetro con la croce."""
    mb = MB()
    with put(mb, 0, -.030, 0):
        sea_pane(mb, w, h, w*3+h, 1.)
    for s in (-1, 1):
        box(mb, R, (s*(w/2+.045), -.055, h/2), (.10, .13, h+.02), O73_WOOD, 2, bev=.018)
        with put(mb, s*(w/2+.10), -.085, 0, -14*s):
            for i in range(2):
                box(mb, R, (s*(.075+.135*i), 0, h/2), (.130, .026, h-.02), (O73_YEL, '#D9A83A')[i], 2, bev=.006)
            for z in (.16, h-.16):
                box(mb, R, (s*.14, -.020, z), (.25, .020, .055), '#C9923E', 0, bev=.005)
    box(mb, R, (0, -.060, h+.055), (w+.34, .15, .12), O73_WOOD, 0, bev=.022)
    box(mb, R, (0, -.080, -.045), (w+.34, .20, .09), O73_WOOD, 0, bev=.020)
    box(mb, R, (0, -.050, h/2), (.035, .035, h), O73_WOOD, 2, bev=.006)
    box(mb, R, (0, -.052, h*.55), (w, .035, .035), O73_WOOD, 0, bev=.006)
    return mb


def o73_ladder(rm, R, d):
    """Scala a pioli al muro e botola chiusa: di sopra c'e' la galleria della lanterna."""
    m = rm.g['WallFront']
    with on_in(m, O73_R-.17, d):
        for s in (-1, 1):
            rod(m, (s*.21, 0, .02), (s*.21, 0, O73_H-.02), .026, O73_WOOD, n=10, reg=W_PAINT[1])
            for z in (.55, 2.02, 3.55):
                rod(m, (s*.21, 0, z), (s*.21, .17, z), .014, O73_COPD, n=8)
        for i in range(14):
            z = .28+.29*i
            rod(m, (-.21, 0, z), (.21, 0, z), .017, O73_PALE, n=10, reg=W_PAINT[1])
    c = rm.g['Ceiling']
    with on_in(c, O73_R-.46, d, O73_H):
        for i in range(4):
            box(c, R, (-.27+.18*i, 0, -.030), (.174, .66, .045), O73_TEAL[i], 1, bev=.010)
        for y in (-.22, .22):
            box(c, R, (0, y, -.062), (.72, .080, .030), O73_WOOD, 0, bev=.008)
        for s in (-1, 1):
            box(c, R, (s*.40, 0, -.025), (.075, .82, .060), O73_WOOD, 1, bev=.012)
            box(c, R, (0, s*.375, -.025), (.86, .075, .060), O73_WOOD, 0, bev=.012)
        ring_rod(c, (0, .10, -.115), .045, .009, O73_COP, 18, 'x')


def nr_tide_tower(R):
    """La torre delle maree: chi e' di turno misura il mare, avvisa le barche e aspetta l'ultima, quella gialla, con la cena in caldo."""
    rm = Room('nr_tide_tower')
    r = O73_R
    b, wb, wf = (rm.g[k] for k in ('Base', 'WallBack', 'WallFront'))
    o73_shell(rm, R)
    at = ringer(rm, r)
    s = o73_sag
    cx, cy = O73_WELL
    rm.put(p_o73_tide_gauge(R), cx, cy, 0, solid=False)
    for a in (0, 30, 60, 90, 120, 150):
        rm.col.append((Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-1.10, -.30, 0], [1.10, .30, 1.0]))
    rm.box((cx-1.36, cy+.22, 0), (cx-1.08, cy+.55, 2.2))
    rm.box((cx+1.20, cy+.10, 0), (cx+1.66, cy+.55, 2.2))
    at(p_o73_bells(R), 129, s(1.4)+.03, 0, 'WallBack', False)
    at(p_o73_cot(R), 160, s(1.98)+.07)
    at(p_o73_flags(R), 50, s(.86)+.06)
    at(p_o73_signal_bench(R), 27, s(1.42)+.09)
    at(p_stool(R, .18, .48, O73_WOOD, '#4E9A94'), 28, 1.02, rz=20)
    at(p_o73_stove(R), 344, .54)
    at(p_o73_flue(R), 344, .54, 0, 'WallFront', False)
    m = MB()                                                                                          # legna spaccata piccola nella cassetta accanto alla stufa
    for sg in (-1, 1):
        box(m, R, (0, -.17+sg*.15, .14), (.46, .022, .26), O73_TEAL[1], 0, bev=.006)
        box(m, R, (sg*.225, -.17, .14), (.022, .30, .26), O73_TEAL[3], 1, bev=.006)
    for i in range(9):
        rod(m, (-.19, -.26+.085*(i % 3), .06+.075*(i//3)), (.19, -.25+.085*(i % 3)+R.uniform(-.01, .01), .06+.075*(i//3)), .036, R.choice(('#A98466', '#8E6C54', '#B49072')), n=8, reg=W_PAINT[1])
    at(m, 355.5, s(.5)+.08)
    at(p_o73_oil_rail(R), 313, s(1.36)+.07, 0, 'WallFront', False)
    at(p_o73_drip_tray(R), 313, s(1.36)+.07)
    rm.col.append((Matrix.Translation(o73_xyz(r-.20, 313)) @ Matrix.Rotation(math.radians(223), 4, 'Z'), [-.72, -.30, 0], [.72, .15, 1.8]))
    at(p_o73_ring(R), 291, .12, 1.52, None, False)
    at(p_o73_horn(R), 214.5, .10, 1.72, None, False)
    at(p_o73_oars(R), 181, s(1.9)+.05, 2.86, 'WallBack', False)
    for d in (315, 16):
        at(p_o73_skylight(R), d, s(.70)+.05, 2.78, 'WallFront' if d > 180 else 'WallBack', False)
    at(p_o73_harbour_board(R), 230, s(1.36)+.05, 1.52, None, False)
    at(p_sea_chest(R, .96, .46, .44, False), 229, s(.96)+.08)
    at(p_o73_watch_table(R), 200, s(.92)+.05)
    at(p_stool(R, .18, .44, O73_WOOD, O73_YEL), 203, .84, rz=10)
    o73_ladder(rm, R, 250)
    q = o73_xyz(r-.17, 250)
    rm.col.append((Matrix.Translation(q) @ Matrix.Rotation(math.radians(160), 4, 'Z'), [-.25, -.05, 0], [.25, .15, 2.2]))
    rm.put(p_rope_mat(R, 1.0, .64), 0, -r+.78, 0, .012, solid=False)
    m = MB()                                                                                          # tappeto di stracci accanto alla branda
    for i in range(9):
        c = (O73_SEA, O73_CRE, O73_YEL, '#8E7EA2', O73_CRE, O73_SEA, O73_COR, O73_CRE, O73_SEA)[i]
        tube(m, [(-.52, -.30+.075*i, .014), (-.2, -.30+.075*i+.006, .017), (.2, -.30+.075*i-.005, .016), (.52, -.30+.075*i, .014)], .036, col=c, n=8, reg=THATCH, k=8, wob=.10)
    m.v = [Vector((v.x, v.y, max(.004, v.z*.55))) for v in m.v]
    at(m, 160, 1.42, 0, None, False)
    # oggetti sciolti
    m = MB()
    prop(m, 'boots', 'o73_stivali', lambda k, Q: [boot(k, Q, x, 0, .012, .80, '#5E5058', a, 1.05) for x, a in ((-.075, 5), (.080, -9))], 0, 0, 0, 0)
    at(m, 143, .98, 0, None, False, 200)
    m = MB()
    prop(m, 'hat', 'o73_cerata', o73_hat, 0, 0, 0, 30)
    at(m, 233, .30+s(.9), .47, 'Base', False)
    m = MB()
    prop(m, 'lantern', 'o73_lanterna_mano', lambda k, Q: ship_lantern(k, Q, 0, 0, 0, .95, O73_COP, '#3E8F8A'), 0, 0, 0)
    at(m, 224, .32+s(.9), .47, 'Base', False)
    m = MB()
    prop(m, 'tankard', 'o73_tazza_attesa', lambda k, Q: mug(k, 0, 0, 0, '#D9A83A', 1.15), 0, 0, 0)
    prop(m, 'bowl', 'o73_scodella', lambda k, Q: turn(k, [(0, .004, .6), (.040, .004, .6), (.044, .012, .9), (.078, .050, 1), (.082, .064, 1), (.074, .062, .9), (.040, .018, .7), (0, .014, .7)], '#C9907A', reg=PLASTER, n=26), .20, .04, 0)
    at(m, 197, .22+s(.92), .762, 'Base', False)
    # luci
    for x, y, dr in ((-1.45, -.85, .62), (1.55, .75, .62)):
        rm.put(p_ship_lantern(R, dr, metal=O73_COP), x, y, R.uniform(-20, 20), O73_H-.26, 'Ceiling', False)
        rm.light('omni', (x, y, O73_H-.26-dr-.42), '#FFB45E', 1.5, 5.2)
    m = MB()
    tube(m, [(0, .16, .30), (0, .02, .36), (0, -.10, .28)], .012, col=IRONC, n=7, reg=PLASTER)
    ship_lantern(m, R, 0, -.10, -.18, 1.1, O73_COP)
    p = o73_xyz(r-.22, 112, 2.05)
    rm.put(m, -1.22, cy+.20, 0, 1.75, 'WallBack', False)
    rm.light('omni', (-1.10, cy-.20, 1.80), '#FFC070', 1.1, 3.6)
    rm.light('omni', (0, cy-.10, .98), '#5FE0C0', .8, 2.2)
    q = o73_xyz(r-1.05, 344, .55)
    rm.light('omni', tuple(q), '#FF8A3A', 1.2, 3.2, True)
    q = o73_xyz(r-1.0, 27, 1.75)
    rm.light('omni', tuple(q), '#FFD9A0', .7, 2.8)
    return rm


ROOMS.update(nr_tide_tower=nr_tide_tower)
THEME_OF.update(nr_tide_tower='d42_inn')
FEW.update(nr_tide_tower=12)
