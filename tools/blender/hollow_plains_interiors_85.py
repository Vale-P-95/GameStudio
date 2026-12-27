# Scale interne rifatte (26/12/2026, eseguito da hollow_plains_interiors.py).
# Casa dei tamburi e bottega delle conchiglie: la rampa dritta lasciava 43 cm fra il primo gradino e il muro, e il corpo di Wren e' largo 70.
# Ora la scala gira nell'angolo su un pianerottolo, si imbocca di fronte e sbuca in un vano aperto nel soffitto, con posto per la testa e per la telecamera.
# Cantina della locanda: gradini di pietra con l'invito tondo, ringhiera di ferro battuto e l'imbocco sgombro.
O85_W = 1.02                                                                                          # larghezza libera della rampa: Wren (0,70) piu' un palmo per lato
O85_UP = 2.35                                                                                         # altezza del vano sopra il piano di arrivo


def o85_open_ceiling(rm, R, X, Y, h, cols, xm, wood, planks):
    """Rifa' il soffitto a travi lasciando aperto il vano ad L; gli appesi restano al loro posto.
    cols: strisce (x0, x1, y) in cui il vano comincia a y; xm: la x dove le due strisce si toccano."""
    parts = sorted(cols+[(-X, cols[0][0], Y), (cols[1][1], X, Y)])
    m = rm.g['Ceiling']
    mine = [(p['a'][0], p['b'][0]) for p in rm.pieces if p['g'] == 'Ceiling']
    h46_cut(m, lambda f: not any(a <= f[0] < b for a, b in mine))
    k = round(2*X/.24)
    d = 2*X/k
    with tint(m, planks[0]):
        for i in range(k):
            a, b = -X+d*i, -X+d*(i+1)
            for p, q, y1 in parts:
                u, v = max(a, p), min(b, q)
                if v-u > .02:
                    plank(m, R, ((u+v)/2, (y1-Y)/2, h+.05), (v-u-.008, y1+Y, .05), long=1, bev=.008)
    n = max(5, round(2*X/1.25))
    for i in range(n):
        x = lerp(-X, X, (i+.5)/n)
        y1 = min([y for p, q, y in cols if p-.10 < x < q+.10], default=Y)
        box(m, R, (x, (y1-Y)/2, h-.08), (.17, y1+Y, .19), wood, 1, bev=.025)
    box(m, R, (0, 0, h-.27), (2*X, .24, .24), wood, 0, bev=.035)
    for p, q, y in cols:                                                                              # le travi che reggono il bordo del vano
        box(m, R, ((p+q)/2, y-.02, h-.09), (q-p+.20, .15, .24), wood, 0, bev=.026)
    ys = sorted(c[2] for c in cols)
    box(m, R, (xm, (ys[0]+ys[1])/2, h-.085), (.13, ys[1]-ys[0]+.10, .22), wood, 1, bev=.024)


def o85_well(rm, R, X, Y, h, x0, x1, y0, xm, yf, top, col, wood, planks, sx):
    """Il vano ad L visto da sotto (y0 sopra la rampa, yf da xm in poi sopra i primi gradini): orlo del solaio, muri e soffitto del piano di sopra, un corrimano e una lanterna."""
    m = rm.g['Ceiling']
    zt = top+O85_UP
    w, d = x1-x0, Y-y0
    if sx > 0:
        walls = ((x0, Y, 0, w), (x1, Y, -90, Y-yf), (x1, yf, 180, x1-xm), (xm, yf, 90, y0-yf), (xm, y0, 180, xm-x0), (x0, y0, 90, d))
    else:
        walls = ((x0, Y, 0, w), (x1, Y, -90, d), (x1, y0, 180, x1-xm), (xm, y0, -90, y0-yf), (xm, yf, 180, xm-x0), (x0, yf, 90, Y-yf))
    for x, y, rz, L in walls:
        with put(m, x, y, 0, rz):
            box(m, R, (L/2, -.012, (h+top)/2+.02), (L, .045, top-h+.12), planks[1], 0, bev=.010)      # orlo del solaio
            with tint(m, col):
                plaster_wall(m, R, L, zt-top, top, foot=.84, st=.22)
            box(m, R, (L/2, -.03, top+.07), (L, .05, .13), wood, 0, bev=.012)
            box(m, R, (L/2, -.05, zt-.06), (L, .11, .13), wood, 0, bev=.018)
            box(m, R, (.05, -.04, (top+zt)/2), (.10, .10, zt-top), wood, 2, bev=.016)
    n = max(3, round(w/.24))
    for i in range(n):
        box(m, R, (x0+w*(i+.5)/n, (yf+Y)/2, zt+.02), (w/n-.008, Y-yf, .05), planks[i % len(planks)], 1, bev=.008)
    box(m, R, ((x0+x1)/2, (yf+Y)/2, zt+.07), (w+.10, Y-yf+.10, .05), planks[1], 1, bev=0)              # fondo: fra un'asse e l'altra non passa il cielo
    e = x0 if sx > 0 else x1                                                                          # pavimento di arrivo, in fondo alla rampa
    return zt, e


def o85_slope(P, Q, s):
    """Punto a s metri (in pianta) da P lungo la retta P-Q."""
    P, Q = Vector(P), Vector(Q)
    return P+(Q-P)*(s/math.hypot(Q.x-P.x, Q.y-P.y))


def o85_newel(mb, R, x, y, z, wood, L=1.12, s=.105):
    """Piantone squadrato con gli smussi fermati e un collarino."""
    box(mb, R, (x, y, z+L/2), (s, s, L), wood, 2, bev=.020)
    for q in (z+.13, z+L-.10):
        box(mb, R, (x, y, q), (s+.022, s+.022, .030), wood, 0, bev=.008)
    box(mb, R, (x, y, z+L+.010), (s+.045, s+.045, .035), wood, 0, bev=.010)
    return z+L+.028


def o85_rail_cords(mb, R, P, Q, wood, zc=9.):
    """Parapetto della casa dei tamburi: una corda sola tesa a zig-zag fra corrimano e corrente, come sul fianco di un tamburo.
    zc: quota della trave del soffitto, dove il corrimano si ferma e i tiranti si agganciano."""
    P, Q = Vector(P), Vector(Q)
    up = Vector((0, 0, 1))
    n = max(4, round((Q-P).length/.135))
    seg(mb, R, P+up*.95, P.lerp(Q, min(1., (zc-P.z-.95)/(Q.z-P.z)))+up*.95, (.070, .055), wood, .016)
    seg(mb, R, P+up*.17, Q+up*.17, (.050, .045), wood, .010)
    T = []
    for i in range(n):
        p = P.lerp(Q, (i+.5)/n)
        T.append(Vector((p.x, p.y, min(p.z+.925, zc-.01) if i % 2 else p.z+.195)))
    for a, b in zip(T, T[1:]):
        rod(mb, a, b, .0115, ROPE, n=7)
    for i, t in enumerate(T):
        soft(mb, tuple(t-up*(.020 if i % 2 else .018)), (.036, .036, .040), '#C9973E' if i % 2 else '#A8563E', 2, 0, 9, 6)
    for a, b in zip(T[::2], T[1::2]):                                                                 # il cuoio che scorre sui tiranti e li accorda
        c = a.lerp(b, .62)
        soft(mb, tuple(c-up*.024), (.034, .034, .048), '#7E4A30', 2.4, 0, 8, 5)


def o85_rail_turned(mb, R, P, Q, wood, zc=9.):
    """Parapetto della bottega: balaustri torniti chiari con una valva a ventaglio ogni due. zc: quota della trave del soffitto."""
    P, Q = Vector(P), Vector(Q)
    up = Vector((0, 0, 1))
    L = math.hypot(Q.x-P.x, Q.y-P.y)
    n = max(2, round(L/.155))
    an = math.degrees(math.atan2(Q.y-P.y, Q.x-P.x))
    seg(mb, R, P+up*.95, P.lerp(Q, min(1., (zc-P.z-.95)/(Q.z-P.z)))+up*.95, (.072, .060), wood, .020)
    seg(mb, R, P+up*.13, Q+up*.13, (.055, .045), wood, .010)
    for i in range(n):
        p = P.lerp(Q, (i+.5)/n)
        k = min(1., (zc-p.z)/.93)                                                                     # sotto la trave i balaustri si accorciano
        turn(mb, [(r_, z*k, c) for r_, z, c in ((.016, .14, .8), (.024, .20, 1), (.014, .24, .85), (.029, .38, 1.02), (.022, .52, 1), (.013, .66, .85), (.022, .71, 1), (.014, .75, .9), (.017, .93, 1))], '#D8BFA4', tuple(p), W_PAINT[1], 10, 1)
        if i % 2 and i < n-1:
            q = P.lerp(Q, (i+1)/n)
            with put(mb, q.x, q.y, q.z+.40*k, an if an < 90 else an-180):
                scallop(mb, R, .062*k, ('#E3B0A2', '#F0DCC8', '#8FBFB8')[(i//2) % 3])


def o85_drum_cap(mb, R, x, y, z):
    with put(mb, x, y, z, 20):
        merge(mb, p_floor_drum(R, .085, .13, '#D8694A', '#8A5C3C'))


def o85_shell_cap(mb, R, x, y, z):
    turn(mb, [(.060, 0, .8), (.066, .012, 1), (.040, .030, .9), (0, .034, .8)], '#C9A878', (x, y, z), W_PAINT[1], 16)
    conch(mb, R, x-.02, y, z+.018, .62, 200)


def o85_turn_stair(rm, R, X, Y, h, to, sx, look):
    """Scala ad angolo: tre gradini lungo la parete di fianco, pianerottolo, rampa lungo la parete di fondo fino al piano di sopra.
    sx = 1 angolo destro, -1 angolo sinistro. look: legno, assi, tinte, parapetto e pomo della casa."""
    b = rm.g['Base']
    wood, plk, risers = look['wood'], look['planks'], look['risers']
    top, tu, tl = h+.10, look.get('tu', .25), .29
    r = top/14
    xl, yl, zl = X-O85_W-.06, Y-O85_W-.06, r*4
    xt = xl-9*tu
    ax = xt+look['alcove']
    mx = lambda x: sx*x
    B = lambda c, s, col, long=0, bev=.012: box(b, R, (mx(c[0]), c[1], c[2]), s, col, long, None, bev)
    solid = lambda x0, x1, y0, y1, z0, z1: rm.box((min(mx(x0), mx(x1)), y0, z0), (max(mx(x0), mx(x1)), y1, z1))
    cx, cy = (xl+X)/2, (yl+Y)/2
    # --- pedate, alzate e fianchi
    for i in range(3):
        y1, z = yl-tl*(2-i), r*(i+1)
        B((cx, y1-tl/2-.012, z-.024), (X-xl+.02, tl+.045, .048), plk[i % len(plk)], 0, .014)
        B((cx, y1-tl+.012, z-r/2-.024), (X-xl, .026, r-.046), risers[i % len(risers)], 0, .004)
        look['riser'](b, R, mx(cx), y1-tl-.002, z-r/2-.024, 0, i, X-xl)
        B((xl+.030, y1-tl/2, (z-.05)/2), (.040, tl-.004, z-.05), plk[(i+1) % len(plk)], 2, .008)
        solid(xl, X, y1-tl, y1, 0, max(.03, z-r))
        solid(xl-.05, xl+.02, y1-tl, y1, 0, z+.88)
    B((cx, yl+.012, zl-r/2-.024), (X-xl, .026, r-.046), risers[3 % len(risers)], 0, .004)
    look['riser'](b, R, mx(cx), yl-.002, zl-r/2-.024, 0, 3, X-xl)
    k = 5
    for i in range(k):                                                                                # assito del pianerottolo
        q = (Y-yl+.03)/k
        B((cx, yl-.03+q*(i+.5), zl-.024), (X-xl+.02, q-.006, .048), plk[(i+2) % len(plk)], 0, .010)
    solid(xl, X, yl, Y, 0, zl)
    for j in range(9):
        x1, z = xl-tu*j, r*(5+j)
        B((x1-tu/2+.012, cy, z-.024), (tu+.045, Y-yl+.02, .048), plk[j % len(plk)], 1, .014)
        B((x1-.012, cy, z-r/2-.024), (.026, Y-yl, r-.046), risers[(j+4) % len(risers)], 1, .004)
        look['riser'](b, R, mx(x1+.002), cy, z-r/2-.024, 90*sx, j+4, Y-yl)
        if x1-tu/2 > ax:
            B((x1-tu/2, yl+.030, (z-.05)/2), (tu-.004, .040, z-.05), plk[(j+1) % len(plk)], 2, .008)
        if x1-tu/2 > ax-.10:
            solid(x1-tu, x1, yl, Y, 0, z-.30)
        solid(x1-tu, x1, yl-.05, yl+.02, z-.28, min(z+.88, h+.02))
    # --- arrivo al piano di sopra e muri del vano
    x0 = xt-.92
    B((xt-.012, cy, top-r/2-.024), (.026, Y-yl, r-.046), risers[13 % len(risers)], 1, .004)
    for i in range(4):
        B((lerp(x0, xt+.03, (i+.5)/4), cy, top-.024), ((xt+.03-x0)/4-.006, Y-yl+.02, .048), plk[i % len(plk)], 1, .010)
    solid(x0, xt, yl, Y, h-.10, top)
    ya = yl-.06
    yf = yl-3*tl-.55                                                                                  # il vano copre anche i primi gradini: niente trave sopra la testa
    xm = xl-.06
    zt = top+O85_UP
    solid(x0, xm, ya-.10, ya, h-.04, zt)
    solid(xm-.10, xm, yf-.10, ya, h-.04, zt)
    solid(xm, X, yf-.10, yf, h-.04, zt)
    solid(x0-.10, x0, ya, Y, h-.04, zt)
    solid(X, X+.30, yf-.10, Y+.30, h-.05, zt)
    solid(x0, X, Y, Y+.30, h-.05, zt)
    solid(-X, X, -Y, yf-.10, h-.04, h+.10)                                                            # il solaio, aperto solo sul vano: la telecamera non ci passa
    solid(-X, xm-.10, yf-.10, ya-.10, h-.04, h+.10)
    solid(-X, x0-.10, ya-.10, Y, h-.04, h+.10)
    cols = sorted([(*sorted((mx(xt), mx(xm))), ya), (*sorted((mx(xm), mx(X))), yf)])
    o85_open_ceiling(rm, R, X, Y, h, cols, mx(xm), wood, look['ceil'])
    w0, w1 = sorted((mx(x0), mx(X)))
    o85_well(rm, R, X, Y, h, w0, w1, ya, mx(xm), yf, top, look['upper'], wood, look['ceil'], sx)
    # --- cosciali, sottoscala, piantoni e parapetti
    lo = lambda y, z=0.: (mx(xl), y, r*(y-(yl-3*tl))/tl+r+z)                                          # linea dei nasi, rampa bassa
    hi = lambda x, z=0.: (mx(x), yl, zl+r+r*(xl-x)/tu+z)
    seg(b, R, lo(yl-3*tl+.02, -.17), lo(yl, -.17), (.055, .24), wood, .014)
    seg(b, R, hi(xl, -.17), hi(xt+.04, -.17), (.055, .24), wood, .014)
    B((xt+.035, yl+.02, (h-.10)/2), (.11, .11, h-.10), wood, 2, .018)
    B((xt+.035, Y-.06, (h-.10)/2), (.11, .11, h-.10), wood, 2, .018)
    n = 5
    for i in range(n):                                                                                # testata chiusa verso la stanza
        q = (Y-yl-.10)/n
        B((xt+.02, yl+.06+q*(i+.5), (h-.12)/2), (.040, q-.006, h-.12), plk[i % len(plk)], 2, .008)
    solid(xt-.02, xt+.06, yl, Y, 0, h-.20)
    zc = zl+r+r*(xl-ax)/tu-.34
    B((ax, yl+.02, zc/2+.04), (.10, .10, zc+.08), wood, 2, .016)
    for i in range(n):                                                                                # fianco interno del sottoscala
        q = (Y-yl-.10)/n
        B((ax+.02, yl+.07+q*(i+.5), zc/2), (.030, q-.006, zc), plk[(i+1) % len(plk)], 2, .008)
    solid(xt+.06, ax+.04, yl+.10, Y, 0, 1.55)
    N0 = (mx(xl-.005), yl-3*tl-.02)
    c0 = o85_newel(b, R, *N0, 0, wood, 1.12)
    c1 = o85_newel(b, R, mx(xl-.005), yl-.005, zl-.10, wood, 1.30)
    look['cap'](b, R, *N0, c0)
    look['cap'](b, R, mx(xl-.005), yl-.005, c1)
    zc = h-.20                                                                                        # sotto la trave del vano
    xe = xl-tu*(zc-.42-zl-r)/r                                                                        # il corrente prosegue finche' resta un palmo e mezzo sotto la trave
    look['rail'](b, R, lo(yl-3*tl+.04, -.06), lo(yl-.06, -.06), wood)
    look['rail'](b, R, hi(xl-.06, -.06), hi(xe, -.06), wood, zc)
    look['side'](b, R, mx, xl, yl, zl, r, tu, tl, xe, sx)
    # --- luce del vano, percorso e uscita
    lx = mx(xl-.75)
    rm.put(p_ship_lantern(R, .42), lx, cy+.05, 15, zt-.04, 'Ceiling', False)
    rm.light('omni', (lx, cy, zt-.80), '#FFB45E', 1.7, 4.6)
    rm.info['ramp'] = [[mx(cx), yl-3.5*tl, 0], [mx(cx), yl+tl/2, zl], O85_W]
    rm.info['stair'] = [[mx(xl+tu/2), cy, zl], [mx(xl-9.5*tu), cy, top], O85_W]
    rm.info['cam_top'] = round(zt-.10, 2)
    rm.sgombro = [(min(mx(xt), mx(X)), max(mx(xt), mx(X)), yl, Y), (min(mx(xl), mx(X)), max(mx(xl), mx(X)), yl-3*tl-.9, Y)]
    for e in rm.exits:
        if e['to'] == to:
            e['at'] = [mx(xt+.33), top, -cy]
            e['arrivo'] = [round(mx(cx), 2), 0., round(-(yl-3*tl-.72), 2)]


def o85_wave_side(b, R, mx, xl, yl, zl, r, tu, tl, xe, sx):
    """L'onda dipinta che corre sul cosciale e sale con la scala."""
    an = math.degrees(math.atan2(r, tu))
    a, c = (xl-.10, zl+r-.17+r*.10/tu), (xl-9*tu+.12, zl+r-.17+r*(9*tu-.12)/tu)
    L = math.hypot(a[0]-c[0], a[1]-c[1])
    p = (mx(a[0]), a[1], -an) if sx < 0 else (mx(c[0]), c[1], an)
    with put(b, p[0], yl-.032, p[1], 0, 0, p[2]):
        wave_band(b, R, .0, L, .012, .27, '#F0E2CC', (), -.004)


def o85_shell_side(b, R, mx, xl, yl, zl, r, tu, tl, xe, sx):
    """Valve murate lungo il cosciale, una per gradino."""
    for j in range(9):
        x = xl-tu*(j+.5)
        with put(b, mx(x), yl-.034, zl+r+r*(j+.5)-.205):
            scallop(b, R, .075, ('#F0DCC8', '#E3B0A2', '#8FBFB8')[j % 3])


def o85_no_riser(b, R, x, y, z, rz, i, w):
    """Alzata liscia."""


def o85_shell_riser(b, R, x, y, z, rz, i, w):
    """Madreperla nell'alzata: un filetto di tessere fra due righe."""
    with put(b, x, y, z, rz):
        for k in range(9):
            soft(b, (lerp(-w/2+.10, w/2-.10, k/8), -.004, -.022), (.060, .012, .044), ('#F2E4D6', '#E3B0A2', '#CFE0DA')[(k+i) % 3], 2, 0, 9, 6)


def p_o85_drum_shells(R):
    """Sottoscala del tamburaio: due fusti grezzi ad asciugare su una mensola, i cerchi pronti appesi sotto. Schiena su y = 0."""
    mb = MB()
    box(mb, R, (0, -.17, 0), (.86, .32, .040), '#7E6A54', 0, bev=.010)
    for s in (-1, 1):
        box(mb, R, (s*.34, -.14, -.075), (.045, .24, .11), '#6E5844', 1, bev=.010)
    for x, q, H, c in ((-.22, .135, .27, '#B98C56'), (.13, .155, .33, '#A87448')):
        turn(mb, [(q*.80, .022, .5), (q*.98, .022, .8), (q*1.06, .02+H*.5, 1), (q, .02+H, 1), (q*.86, .02+H, .75), (q*.80, .06, .4)], c, (x, -.17, 0), W_PAINT[1], 28, 1)
        for z in (.06, H-.03):
            ring_rod(mb, (x, -.17, z), q*(1.02 if z < .1 else 1.015), .007, '#6E4A30', 24)
    for i, (x, q) in enumerate(((-.17, .14), (-.15, .10), (.20, .12))):
        ring_rod(mb, (x, -.24-.02*i, -.10-q), q, .010, ('#C9A06A', '#D2AE7A', '#B08650')[i], 24, 'y')
    return mb


@enrich('nr_drum_house')
def _(rm, R, F):
    """La scala gira nell'angolo sinistro e arriva dove al piano di sopra c'e' gia' lo sbocco: il banco passa a destra, i rotoli di pelle nel sottoscala."""
    X, Y, h = 3.1, 2.8, 2.8
    g = lambda n, i=0: h46_piece(rm, n, i)
    h46_drop(rm, g('stairs'))
    h46_to(rm, g('work_bench'), 1.78, Y-.06)
    [h46_to(rm, g('wave_drum', i), x, Y-.06) for i, x in enumerate((1.02, 1.86, 2.62))]
    h46_to(rm, g('hide_rolls'), -.30, 2.18)
    h46_to(rm, g('bench'), X-.08, .92, 180)
    h46_to(rm, g('harbor_drum'), -1.58, 1.42)
    h46_to(rm, g('wave_pots'), -.72, 1.30)
    for n, i, x, y in (('floor_drum', 0, -.30, .10), ('floor_drum', 1, .30, .22), ('floor_drum', 2, -.70, -.45), ('stool', 0, .92, -.25), ('wavy_rug', 0, .15, -.08)):
        h46_to(rm, g(n, i), x, y)
    on_wall(rm, F, 'WallBack', p_o85_drum_shells(R), X-.36, 1.12, .05, False)
    look = dict(wood='#74604A', planks=('#8E6E50', '#9A7A5A', '#80624A', '#A68662'), risers=('#6E5844', '#7A624A'), ceil=('#8E7458', '#9C8062', '#80684E'), upper='#E8C6B4', alcove=1.05, tu=.236,
                riser=o85_no_riser, cap=o85_drum_cap, rail=o85_rail_cords, side=o85_wave_side)
    o85_turn_stair(rm, R, X, Y, h, 'nr_drum_up', -1, look)
    rm.light('omni', (-.45, 1.55, 1.15), '#FFC98E', .7, 2.2)


@enrich('nr_shell_shop')
def _(rm, R, F):
    """La scala gira nell'angolo destro; nel sottoscala, sotto una luce sua, sta la conchiglia gigante che la padrona non vende."""
    X, Y, h = 3.2, 2.9, 2.8
    g = lambda n, i=0: h46_piece(rm, n, i)
    h46_drop(rm, g('stairs'))
    h46_to(rm, g('pearl_clam'), .42, 2.36, 64)
    h46_to(rm, g('big_jar'), -2.82, 2.16)
    h46_to(rm, g('shell_counter'), -1.95, 1.10)                                                       # la padrona deve ancora passare dietro il banco
    h46_to(rm, g('necklace_board'), -.52, Y-.075)
    l = min(rm.lights, key=lambda q: math.dist(q['pos'], (2.25, 1.05, -.82)))                         # la luce delle perle segue la conchiglia
    l.update(pos=[.42, 1.42, -1.98], energy=l['energy']*1.5)
    look = dict(wood='#86705A', planks=('#A88C6C', '#967A5C', '#B49878', '#8C7054'), risers=('#EBD9C8', '#E6CFC0'), ceil=('#B49A80', '#A08870', '#C2A88C'), upper='#E9D3CC', alcove=1.15, tu=.25,
                riser=o85_shell_riser, cap=o85_shell_cap, rail=o85_rail_turned, side=o85_shell_side)
    o85_turn_stair(rm, R, X, Y, h, 'nr_shell_up', 1, look)


# ---------- cantina della locanda
def o85_cellar_stair(rm, X, Y, xs, zt):
    """Sei alzate di pietra: i primi due gradini girano intorno al piantone e si prendono da due lati, pianerottolo libero davanti alla porta,
    ringhiera di ferro battuto. Misure prima di grow(): in pianta crescono di 1,2, in altezza di 1,1."""
    R = random.Random('inn_cellar scala')
    b = rm.g['Base']
    sst, lip = ('#8A92A0', '#949CA8', '#7E8696'), ('#A9B2BE', '#B3BBC6', '#A0A9B6')
    y0, r, tr = Y-1.12, zt/6, .32
    solid = lambda x0, x1, ya, yb, z: rm.box((x0, ya, 0), (x1, yb, z))
    def step(poly, z, big):
        """Un gradino: corpo a corsi e pedata chiara che sporge di due dita."""
        cx, cy = (sum(p[i] for p in poly)/len(poly) for i in (0, 1))
        wedge(b, R, poly, 0, z-.045, sst, course=.18)
        wedge(b, R, [(cx+(x-cx)*(1+.035/big), cy+(y-cy)*(1+.035/big)) for x, y in poly], z-.050, z, lip, course=.18)
    for i, e in ((0, .40), (1, .20)):                                                                 # invito tondo
        x0, x1, ya, q = xs+tr*i, xs+.98-.16*i, y0-e, .26
        arc = lambda cx, cy, a0, a1: [(cx+q*math.cos(math.radians(lerp(a0, a1, k/6))), cy+q*math.sin(math.radians(lerp(a0, a1, k/6)))) for k in range(7)]
        step(arc(x0+q, ya+q, 180, 270)+arc(x1-q, ya+q, 270, 360)+[(x1, Y-.02), (x0, Y-.02)], r*(i+1), .7)
        solid(x0+.04, x1-.04, ya+.04, Y, r*(i+1))
    for i in range(2, 5):
        x = xs+tr*i
        step(rect_poly(x, x+tr+.02, y0, Y-.02), r*(i+1), .6)
        solid(x, x+tr+.01, y0, Y, r*i)
    xl, xr = xs+1.6, xs+2.75
    for x0, x1 in ((xl, xl+.58), (xl+.58, xr)):
        step(rect_poly(x0, x1, y0, Y-.02), zt, .8)
    solid(xl, xr, y0, Y, zt)
    with put(b, xl+.64, y0-.012, 0):                                                                  # nicchia ad arco sotto il pianerottolo, con tre bottiglie coricate
        w, hz = .25, .40
        A = [(w*math.cos(math.pi*k/12), hz+w*.8*math.sin(math.pi*k/12)) for k in range(13)]
        with tint(b, '#2E3038'):
            b.add([(x, -.004, z) for x, z in [(w, .10)]+A+[(-w, .10)]], [tuple(range(15))[::-1]], [uv(PLASTER, .5+x, .4+z) for x, z in [(w, .10)]+A+[(-w, .10)]], [.55]*15, smooth=False)
        for k in range(9):
            a = math.pi*(k+.5)/9
            with put(b, (w+.055)*math.cos(a), 0, hz+(w*.8+.055)*math.sin(a), 0, 0, 90-math.degrees(a)), tint(b, R.choice(lip)):
                stone(b, R, -.052, -.055, .104, .11, .07)
        for s_ in (-1, 1):
            box(b, R, (s_*(w+.055), -.02, .25), (.11, .08, .31), R.choice(lip), 2, bev=.016)
        box(b, R, (0, -.035, .085), (2*w+.26, .11, .05), lip[1], 0, bev=.014)
        for x, z, c in ((-.11, .165, '#3E6A4A'), (.11, .165, '#5A3A2A'), (0, .315, '#3A5A6E')):
            turn_y_at(b, (x, -.005, z), .066, .05, c)
            turn_y_at(b, (x, -.050, z), .022, .028, '#B98A5A')
    # ringhiera
    yr = y0+.06
    F = lambda x: 0 if x < xs+tr*2 else min(zt, r*(math.floor((x-xs)/tr+1e-6)+1))
    top = lambda x: min(zt, r*(x-xs)/tr+r*.5)+.90
    xa = xs+tr*1.55
    rail = [(xa, yr, top(xa))]+[(x, yr, top(x)) for x in (xs+tr*3, xs+tr*4.4)]+[(xl+.10, yr, zt+.90), (xr-.16, yr, zt+.90), (xr-.07, yr+.07, zt+.90), (xr-.06, yr+.20, zt+.90), (xr-.06, Y-.06, zt+.90)]
    vol = [(xa-.02+(.115-.010*k)*math.cos(-math.pi/2-.55*k), yr-.115+(.115-.010*k)*math.sin(math.pi/2+.55*k), top(xa)-.03-.004*k) for k in range(9, 0, -1)]
    tube(b, vol+rail, .024, col=IRONC, n=10, reg=PLASTER)
    low = [(x, y, z-.78) for x, y, z in rail]
    tube(b, low, .012, col=IRONC, n=8, reg=PLASTER)
    q = (top(xa)-.02-r)/.90                                                                           # il piantone regge il centro del ricciolo
    turn(b, [(r_, z*q, c) for r_, z, c in ((.050, 0, .7), (.050, .03, .9), (.022, .06, 1), (.019, .40, 1), (.036, .44, 1), (.019, .48, 1), (.018, .84, 1), (.034, .87, 1), (.040, .90, 1), (0, .925, .9))], IRONC, (xa-.02, yr-.115, r), PLASTER, 14, 1)
    def iron(x, y, z0, z1, k):
        """Tondino con nodo; uno ogni tre porta un ricciolo doppio."""
        rod(b, (x, y, z0), (x, y, z1), .0095, IRONC, n=7)
        soft(b, (x, y, (z0+z1)/2-.02), (.034, .034, .044), IRONC, 2, 0, 9, 6)
        if k % 3 == 1:
            for s_ in (-1, 1):
                P = [((.052-.0045*q)*math.cos(.62*q), (.052-.0045*q)*math.sin(.62*q)) for q in range(9)]
                horiz = abs(x-(xr-.06)) > .02
                tube(b, [(x+p*.9 if horiz else x, y if horiz else y+p*.9, (z0+z1)/2+s_*(.085+q_)) for p, q_ in P], .0065, col=IRONC, n=6, reg=PLASTER, k=2)
    n = 17
    for k in range(n):
        x = lerp(xs+tr*2.05, xr-.18, k/(n-1))
        iron(x, yr, max(F(x), r*2)-.01, top(x), k)
    for k in range(6):
        iron(xr-.06, lerp(yr+.18, Y-.12, k/5), zt-.01, zt+.90, k)
    for x, y in ((xr-.07, yr+.04),):
        turn(b, [(.030, 0, .8), (.022, .03, 1), (.017, .10, 1), (.017, .86, 1), (.026, .90, 1)], IRONC, (x, y, zt), PLASTER, 14, 1)
        turn(b, [(.014, .92, .9), (.034, .95, 1), (.040, .985, 1.05), (.034, 1.02, 1), (0, 1.035, 1)], BRASS, (x, y, zt), PLASTER, 14, 1)
    for i in range(2, 5):
        rm.box((xs+tr*i, y0+.02, 0), (xs+tr*(i+1), y0+.09, r*(i+1)+.86))
    rm.box((xl, y0+.02, 0), (xr, y0+.09, zt+.90))
    rm.box((xr-.08, y0+.02, 0), (xr, Y, zt+.90))
    yc = (y0+.09+Y)/2
    rm.info_stair = dict(ramp=[[xs+tr*1.5, yc, r*1.5], [xl+.16, yc, zt], 1.0], stair=[[xl+.10, yc, zt], [xr, yc, zt], 1.0])
    rm.sgombro = [(1.2*(xs-.55), 1.2*xr, 1.2*(y0-.95), 1.2*Y)]


def o85_near(rm, nome, x, y):
    """Il pezzo con quel nome piu' vicino al punto dato (misure prima di grow())."""
    return min((p for p in rm.pieces if p['nome'] == nome), key=lambda p: math.hypot(p['at'].x-x, p['at'].y-y))


@enrich('inn_cellar')
def _(rm, R, F):
    """L'imbocco della scala torna libero: il torchio con tinozza e cassa va al centro della cantina, il banco del macellaio e i prosciutti un passo piu' avanti."""
    rm.info.update(rm.info_stair)
    for n, x, y, X_, Y_ in (('screw_press', .95, .55, .20, .05), ('crate', 1.55, 1.10, .95, -.62), ('wave_tub', .55, 1.15, -.62, .42),
                            ('butcher_table', 2.35, .35, 2.75, -.30), ('ham_pole', 2.25, .30, 2.65, -.34)):
        h46_to(rm, o85_near(rm, n, x, y), X_, Y_)
    for e in rm.exits:
        if e['to'] == 'inn_common':
            e['arrivo'] = [3.42, 1.06, -2.86]
