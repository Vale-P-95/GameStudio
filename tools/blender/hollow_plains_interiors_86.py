# Le altre scale interne a misura di Wren (26/12/2026, eseguito da hollow_plains_interiors.py; si controllano con tools/godot/stairs_check.gd).
# Casa del sale e casa col balcone: la scala gira nell'angolo come nella casa dei tamburi, ognuna col suo parapetto.
# Casa da te', mulino ad acqua, locanda e sala dei boscaioli: la rampa resta dov'era, ma sbuca in un vano aperto nel soffitto invece di finirci dentro con la testa.
DOPO = {}                                                                                             # stanza: lavori da fare dopo grow(), nelle misure finali


def dopo(*names):
    """Come enrich, ma sulla stanza gia' cresciuta."""
    def deco(f):
        for n in names:
            DOPO.setdefault(n, []).append(f)
        return f
    return deco


# ---------- vano aperto sopra una rampa dritta
def o86_cut_rect(rm, x0, x1, y0, y1, z0):
    """Apre un rettangolo nel soffitto: le facce sopra z0 si tagliano sul bordo, con uv e tinte interpolate."""
    m = rm.g['Ceiling']

    def cut(P, i, k, s):
        """La parte di P con s*(coordinata i) <= s*k."""
        out = []
        for a, b in zip(P, P[1:]+P[:1]):
            da, db = s*(a[0][i]-k), s*(b[0][i]-k)
            if da <= 0:
                out.append(a)
            if da*db < 0:
                t = da/(da-db)
                out.append(tuple(Vector(p).lerp(Vector(q), t) for p, q in zip(a, b)))
        return out if len(out) > 2 else []
    old = list(zip(m.f, m.uv, m.m, m.sm))
    m.f, m.uv, m.m, m.sm = [], [], [], []
    for f, u, mt, sm in old:
        V = [m.v[i] for i in f]
        lo, hi = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]
        if hi[0] <= x0 or lo[0] >= x1 or hi[1] <= y0 or lo[1] >= y1 or hi[2] < z0:
            m.f.append(f)
            m.uv.append(u)
            m.m.append(mt)
            m.sm.append(sm)
            continue
        P = [(m.v[i], Vector(q), Vector(m.c[i])) for i, q in zip(f, u)]
        for i, k, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
            Q = cut(P, i, k, s)
            P = cut(P, i, k, -s)
            if Q:
                n = len(m.v)
                m.v += [q[0] for q in Q]
                m.c += [tuple(q[2]) for q in Q]
                m.f.append(list(range(n, n+len(Q))))
                m.uv.append([tuple(q[1]) for q in Q])
                m.m.append(mt)
                m.sm.append(sm)
            if not P:
                break


def o86_open_well(rm, R, look):
    """Vano aperto sopra la rampa di rm.info['stair']: comincia dove la testa di Wren arriverebbe a due spanne dalle travi e prosegue sul pianerottolo di sopra.
    look: legno, assi, muro (funzione che riveste una parete lunga L da z0 a z1), up (altezza del vano), lume e deco (cosa sta sulla parete lunga)."""
    F, T, w = rm.info['stair']
    X, Y, h = (rm.info['size'][i]/(2, 2, 1)[i] for i in range(3))
    m = rm.g['Ceiling']
    wood, plk = look['wood'], look['planks']
    dx = 1 if T[0] > F[0] else -1
    sy = 1 if F[1] > 0 else -1                                                                        # la parete a cui la scala si appoggia
    xs = lerp(F[0], T[0], (h-2.42)/T[2])
    xe = dx*min(dx*(T[0]+dx*look.get('land', .92)), X)
    yi = F[1]-sy*(w/2+look.get('rail', .12))                                                          # il filo del vano, appena oltre il corrimano
    zt = h+look.get('up', 2.30)
    cut = (*sorted((xs, T[0]+dx*.03)), *sorted((yi, sy*(Y+.05))))
    x0, x1 = sorted((xs, xe))
    y0, y1 = sorted((yi, sy*Y))
    o86_cut_rect(rm, *cut, h-.45)
    # --- orlo: travi di bordo, muri, soffitto del piano di sopra
    for x in (xs-dx*.055, T[0]+dx*.085):
        box(m, R, (x, (y0+y1)/2, h-.09), (.15, y1-y0, .25), wood, 1, bev=.026)
    ym = yi-sy*.055
    box(m, R, ((x0+x1)/2, ym, h-.09), (x1-x0+.10, .15, .25), wood, 0, bev=.026)
    L, d = x1-x0, y1-y0
    for x, y, rz, l, q in ((x0, y1, 0, L, 'fondo' if sy > 0 else 'dentro'), (x1, y1, -90, d, 'lato'), (x1, y0, 180, L, 'dentro' if sy > 0 else 'fondo'), (x0, y0, 90, d, 'lato')):
        with put(m, x, y, 0, rz):
            box(m, R, (l/2, -.012, h+.045), (l, .045, .12), plk[1], 0, bev=.010)
            look['wall'](m, R, l, h+.08, zt)
            box(m, R, (l/2, -.03, h+.165), (l, .05, .12), wood, 0, bev=.012)
            box(m, R, (l/2, -.05, zt-.06), (l, .11, .13), wood, 0, bev=.018)
            box(m, R, (.05, -.04, (h+zt)/2+.04), (.10, .10, zt-h-.08), wood, 2, bev=.016)
            if q == 'fondo' and 'deco' in look:
                look['deco'](m, R, l, h+.08, zt)
    n = max(4, round(L/.24))
    for i in range(n):
        box(m, R, (x0+L*(i+.5)/n, (y0+y1)/2, zt+.02), (L/n-.008, d, .05), plk[i % len(plk)], 1, bev=.008)
    box(m, R, ((x0+x1)/2, (y0+y1)/2, zt+.07), (L+.10, d+.10, .05), plk[1], 1, bev=0)
    a, b = sorted((T[0], xe))                                                                         # l'assito del pianerottolo di sopra
    for i in range(4):
        box(m, R, (a+(b-a)*(i+.5)/4, (y0+y1)/2, h+.082), ((b-a)/4-.006, d, .035), plk[i % len(plk)], 1, bev=.008)
    for a0, a1, b0, b1 in ((-X, X, yi, -sy*Y), (-X, cut[0], yi, sy*Y), (cut[1], X, yi, sy*Y)):         # fondo sopra le assi: dalle fessure non passa il cielo
        c, s = ((a0+a1)/2, (b0+b1)/2, h+.115), (abs(a1-a0), abs(b1-b0), .02)
        if min(s) > .015:
            box(m, R, c, s, plk[1], 0, bev=0)
    # --- per la telecamera e per il corpo: solaio pieno intorno, muri del vano
    S = lambda a0, a1, b0, b1, z0, z1: rm.box((min(a0, a1), min(b0, b1), z0), (max(a0, a1), max(b0, b1), z1))
    S(-X, X, yi, -sy*Y, h-.04, h+.10)
    S(-X, x0, yi, sy*Y, h-.04, h+.10)
    S(x1, X, yi, sy*Y, h-.04, h+.10)
    S(T[0]+dx*.03, xe, yi, sy*Y, h-.04, h+.10)
    S(x0, x1, yi, yi-sy*.10, h+.05, zt)
    S(x0, x1, sy*Y, sy*(Y+.30), h-.05, zt)
    S(x0-.10, x0, yi, sy*Y, h+.05, zt)
    S(x1, x1+.10, yi, sy*Y, h+.05, zt)
    lx, ly = lerp(xs, T[0], .52), F[1]
    rm.put(look['lamp'](R), lx, ly, 15, zt-.04, 'Ceiling', False)
    rm.light('omni', (lx, ly, zt-.85), look.get('luce', '#FFB45E'), look.get('forza', 1.6), 4.4)
    rm.info['cam_top'] = round(zt-.10, 2)


def o86_plaster(col):
    def wall(m, R, L, z0, z1):
        with tint(m, col):
            plaster_wall(m, R, L, z1-z0, z0, foot=.84, st=.22)
    return wall


def o86_boards(cols):
    """Assi verticali di larghezza diversa."""
    def wall(m, R, L, z0, z1):
        box(m, R, (L/2, .02, (z0+z1)/2), (L, .03, z1-z0), cols[1], 2, bev=0)
        x = 0
        while x < L-.01:
            w = min(L-x, R.uniform(.15, .23))
            w = L-x if L-x-w < .09 else w
            box(m, R, (x+w/2, -.012, (z0+z1)/2), (w-.007, .034, z1-z0), R.choice(cols), 2, bev=.007)
            x += w
    return wall


# ---------- parapetti e finiture
def o86_board(mb, R, P, t, col):
    """Tavola sagomata: P e' il contorno (x, z), t lo spessore."""
    n = len(P)
    V = [(x, -t/2, z) for x, z in P]+[(x, t/2, z) for x, z in P]
    u = R.random()
    with tint(mb, col):
        mb.add(V, [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)],
               [uv(W_PAINT[1], u+.10*(x/.05), .2+.6*z) for x, y, z in V], [1.]*n+[.92]*n, smooth=False)


O86_FISH = ((.017, 0), (.017, .13), (.058, .155), (.050, .185), (.026, .235), (.011, .29), (.018, .335), (.038, .41), (.050, .49), (.048, .57), (.032, .645), (.010, .70), (.017, .725), (.017, .93))


def o86_rail_fish(mb, R, P, Q, wood, zc=9.):
    """Parapetto del salatore: tavolette segate a traforo in forma di pesce, una risale e una scende. zc: quota della trave del soffitto."""
    P, Q = Vector(P), Vector(Q)
    up = Vector((0, 0, 1))
    an = math.degrees(math.atan2(Q.y-P.y, Q.x-P.x))
    n = max(2, round(math.hypot(Q.x-P.x, Q.y-P.y)/.150))
    seg(mb, R, P+up*.95, P.lerp(Q, min(1., (zc-P.z-.95)/(Q.z-P.z)))+up*.95, (.074, .058), wood, .018)
    seg(mb, R, P+up*.11, Q+up*.11, (.055, .045), wood, .010)
    for i in range(n):
        p = P.lerp(Q, (i+.5)/n)
        k = min(1., (zc-p.z)/.93)
        S = O86_FISH if i % 2 else [(w, .93-z) for w, z in O86_FISH[::-1]]
        S = [(w, max(.10, z)*k) for w, z in S]
        c = ('#E9DEC6', '#D8694A', '#E9DEC6', '#5E9A94')[i % 4]
        with put(mb, p.x, p.y, p.z, an):
            o86_board(mb, R, [(-w, z) for w, z in S]+[(w, z) for w, z in S[::-1]], .020, c)
            z = (.625 if i % 2 else .305)*k
            for s in (-1, 1):
                soft(mb, (0, s*.0115, z-.006), (.012, .005, .012), '#3A3A40', 2, 0, 8, 5)


def o86_salt_cap(mb, R, x, y, z):
    """Pomo: una ciotolina di legno col cono di sale appena sformato, il segno della casa."""
    turn(mb, [(.030, 0, .8), (.040, .010, .9), (.062, .040, 1), (.070, .062, 1.05), (.062, .062, .85), (.052, .048, .7)], '#9A7650', (x, y, z), W_PAINT[1], 18)
    turn(mb, [(.058, .050, .93), (.050, .070, 1), (.030, .115, 1.03), (.012, .152, 1.05), (0, .160, 1.05)], '#F4F2EE', (x, y, z), PLASTER, 16)


def o86_fish_side(b, R, mx, xl, yl, zl, r, tu, tl, xe, sx):
    """Un banco di acciughe intagliate che risale il cosciale insieme a chi sale."""
    an = math.degrees(math.atan2(r, tu))
    P = [(-.105, -.034), (-.082, -.006), (-.045, -.026), (.010, -.034), (.060, -.026), (.092, -.004), (.096, .004), (.060, .024), (.010, .032), (-.045, .022), (-.082, .004), (-.105, .032), (-.094, 0)]
    for j in range(8):
        x = xl-tu*(j+.62)
        with put(b, mx(x), yl-.030, zl+r+r*(j+.62)-.170+.018*(-1)**j, 0, 0, an if sx > 0 else -an):
            o86_board(b, R, [(-sx*x_, z_) for x_, z_ in P][::sx], .016, ('#E9DEC6', '#7FAEA8', '#D9E2DE')[j % 3])
            soft(b, (-sx*.066, -.010, .004), (.011, .006, .011), '#3A3A40', 2, 0, 8, 5)


O86_INDIGO = ('#DDE3E2', '#D0DADC', '#C1D0D6', '#B0C4D0', '#9DB6C8', '#8AA7BE', '#7797B4', '#6687A8', '#56779C', '#49698F', '#3E5B81', '#344E73', '#2C4265', '#253757')


def o86_rail_kumiko(mb, R, P, Q, wood, zc=9.):
    """Parapetto della casa del tintore: montanti sottili, due correnti e un esagono verde giada ogni due campi, come nelle lanterne della casa."""
    P, Q = Vector(P), Vector(Q)
    up = Vector((0, 0, 1))
    an = math.degrees(math.atan2(Q.y-P.y, Q.x-P.x))
    pt = lambda t, z: P.lerp(Q, t)+up*min(z, zc-.01-lerp(P.z, Q.z, t))
    n = max(2, round(math.hypot(Q.x-P.x, Q.y-P.y)/.205))
    seg(mb, R, P+up*.95, P.lerp(Q, min(1., (zc-P.z-.95)/(Q.z-P.z)))+up*.95, (.070, .056), wood, .016)
    for z in (.12, .30, .76):
        e = min(1., max(.05, (zc-P.z-z)/(Q.z-P.z)))
        seg(mb, R, P+up*z, P.lerp(Q, e)+up*z, (.030, .034), wood, .007)
    for i in range(n+1):
        a, b = pt(i/n, .10), pt(i/n, .93)
        if b.z-a.z > .10:
            seg(mb, R, a, b, (.030, .030), wood, .006)
    for i in range(n):
        c = P.lerp(Q, (i+.5)/n)+up*.53
        if c.z+.10 > zc:
            continue
        rise = (Q.z-P.z)/n
        with put(mb, c.x, c.y, c.z, an if abs(an) < 91 else an-180):
            s = 1 if abs(an) < 91 else -1
            if i % 2:
                A = [(.082*math.cos(math.radians(60*k+30)), 0, .082*math.sin(math.radians(60*k+30))) for k in range(6)]
                for p, q in zip(A, A[1:]+A[:1]):
                    seg(mb, R, p, q, (.018, .026), JADEV, .004)
                for k, z in ((1, .23), (4, -.23)):
                    seg(mb, R, A[k], (0, 0, z), (.014, .016), wood, .004)
            else:
                for t in (-1, 1):
                    seg(mb, R, (-.095, 0, -s*rise*.46+t*.075), (.095, 0, s*rise*.46+t*.075), (.014, .018), wood, .004)


def o86_gourd_cap(mb, R, x, y, z):
    """Pomo a zucca smaltato di verde."""
    turn(mb, [(.034, 0, .7), (.040, .010, .9), (.062, .040, 1), (.064, .062, 1.05), (.050, .092, 1), (.026, .108, .9), (.034, .126, 1), (.036, .142, 1.05), (.020, .162, 1), (.006, .172, .9), (.005, .190, .8), (0, .192, .8)], JADEV, (x, y, z), PLASTER, 18, 1)


def o86_shibori_side(b, R, mx, xl, yl, zl, r, tu, tl, xe, sx):
    """Lungo il cosciale corre una fascia tinta a riserva: indaco, con i cerchi bianchi dei nodi."""
    an = math.degrees(math.atan2(r, tu))
    for j in range(9):
        x = xl-tu*(j+.5)
        with put(b, mx(x), yl-.031, zl+r+r*(j+.5)-.185, 0, 0, an if sx > 0 else -an):
            box(b, R, (0, 0, 0), (tu/math.cos(math.radians(an))+.002, .012, .125), O86_INDIGO[12-j], 0, bev=.002)
            for k, (q, s) in enumerate(((-.085, .024), (.0, .040), (.085, .024))):
                ring_rod(b, (q, -.008, 0), s, .0055, '#EFE8D6', 16, 'y')
                soft(b, (q, -.008, -.005), (.012, .006, .012), '#EFE8D6', 2, 0, 7, 4)


def p_o86_salt_bin(R):
    """Sottoscala del salatore: il sale finito aspetta la barca. Cassone basso col mucchio, pala, due stampi e un cono gia' sformato. Schiena su y = 0."""
    mb = MB()
    w, d, H = .92, .56, .40
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.02), -d/2, H/2+.02), (.035, d, H), '#8E7452', 1, bev=.008)
        for y in (-.05, -d+.05):
            box(mb, R, (s*(w/2-.02), y, H/2+.03), (.065, .065, H+.06), '#6E5840', 2, bev=.012)
    for i in range(3):
        for y in (-.015, -d+.015):
            box(mb, R, (0, y, .09+.125*i), (w-.05, .028, .118), ('#9A7E5A', '#8A7050', '#A68864')[i], 0, bev=.008)
    f = lambda u, v: Vector((lerp(-w/2+.03, w/2-.03, u), lerp(-d+.03, -.03, v), .24+.27*math.sin(math.pi*min(1, max(0, .06+u*.88)))**1.2*math.sin(math.pi*min(1, max(0, .05+v*.9)))**.9+.012*n3((u*7, v*5, 2), 1.4)))
    with tint(mb, '#F3F1EC'):
        sheet(mb, f, 18, 12, PLASTER, lambda u, v: .93+.10*n3((u*9, v*6, 1), 1.3), lambda u, v: (tri_wave(u*1.4), tri_wave(v*.9)))
    rod(mb, (.10, -.30, .42), (.33, -.44, .98), .014, '#8E6A44', n=9, reg=W_PAINT[1])                # la pala piantata nel mucchio
    with put(mb, .085, -.29, .37, -30, 24):
        box(mb, R, (0, 0, 0), (.17, .020, .22), '#A9845A', 2, bev=.010)
    return mb


def p_o86_salt_cones(R):
    """Mensola con i coni di sale ad asciugare: ognuno sul suo piattino, uno porta gia' il nastro della casa a cui e' promesso. Schiena su y = 0."""
    mb = MB()
    box(mb, R, (0, -.13, 0), (.86, .25, .036), '#8E7452', 0, bev=.010)
    for s in (-1, 1):
        box(mb, R, (s*.32, -.10, -.070), (.040, .18, .10), '#6E5840', 1, bev=.010)
    for i, x in enumerate((-.31, -.10, .12, .32)):
        k = (1, .86, 1.06, .92)[i]
        turn(mb, [(.040, .018, .8), (.074, .024, 1), (.080, .036, 1), (.060, .034, .8)], ('#5E9A94', '#C97A5A', '#D9CBAE', '#5E9A94')[i], (x, -.135, 0), PLASTER, 18, 1)
        turn(mb, [(.064*k, .032, .92), (.052*k, .032+.07*k, 1), (.026*k, .032+.16*k, 1.03), (.010, .032+.205*k, 1.05), (0, .032+.21*k, 1.05)], '#F4F2EE', (x, -.135, 0), PLASTER, 18, 1)
        if i == 2:
            ring_rod(mb, (x, -.135, .098), .051, .006, '#D8694A', 18)
    return mb


# ---------- casa del sale
@enrich('nr_salt_house')
def _(rm, R, F):
    """La scala gira nell'angolo destro; nel sottoscala il cassone del sale finito, sotto la mensola dei coni che asciugano."""
    X, Y, h = 3.2, 2.75, 2.75
    g = lambda n, i=0: h46_piece(rm, n, i)
    h46_drop(rm, g('stairs'))
    h46_to(rm, g('blue_dresser'), X-.06, -1.13)
    h46_to(rm, next(p for p in rm.pieces if p['g'] == 'Base' and math.dist(p['at'][:2], (2.82, -.37)) < .05), 1.62, -2.34)
    h46_to(rm, g('big_jar'), -.46, Y-.36)
    h46_to(rm, g('swag'), X-.12, -.10)
    h46_to(rm, g('salt_rakes'), X-.05, -2.24, -90)
    h46_to(rm, g('kelp_lines'), -1.85, -1.55)
    on_wall(rm, F, 'WallBack', p_o86_salt_bin(R), X+.42, 0, .04)
    on_wall(rm, F, 'WallBack', p_o86_salt_cones(R), X+.42, 1.16, .05, False)
    look = dict(wood='#7E6A50', planks=('#A08A6C', '#8E785C', '#AC9676', '#94805F'), risers=('#E9DEC6', '#E2D5BA'), ceil=('#A08A6C', '#8E785C', '#AC9676'), upper='#A9CBC2', alcove=1.12, tu=.25,
                riser=o85_no_riser, cap=o86_salt_cap, rail=o86_rail_fish, side=o86_fish_side)
    o85_turn_stair(rm, R, X, Y, h, 'nr_salt_up', 1, look)
    rm.light('omni', (.45, 1.45, 1.15), '#FFD2A0', .7, 2.2)


# ---------- casa col balcone
@enrich('ev_balcony_house')
def _(rm, R, F):
    """La scala gira nell'angolo destro: ogni alzata e' un bagno d'indaco in piu', dal panno appena toccato al blu notte. Il banco dei pigmenti sta nel sottoscala."""
    X, Y, h = 3.0, 2.75, 2.8
    g = lambda n, i=0: h46_piece(rm, n, i)
    h46_drop(rm, g('stairs'))
    h46_to(rm, g('pigment_bench'), .40, g('pigment_bench')['at'].y+.88)
    h46_to(rm, g('swatch_panel'), .40, Y-.07, z=1.86)
    h46_to(rm, g('jar_shelves'), X-.06, -.80)
    h46_to(rm, g('boot_bench'), X-.08, -2.17)
    h46_to(rm, g('dyer_pegs'), X-.05, -2.17)
    h46_to(rm, g('silk_drops'), 1.18, .30)
    look = dict(wood='#7E5434', planks=('#A8744A', '#96643C', '#B48256', '#8A5C38'), risers=O86_INDIGO, ceil=('#9E7048', '#8C603C', '#AC7E54'), upper='#E6D6B6', alcove=1.10, tu=.24,
                riser=o85_no_riser, cap=o86_gourd_cap, rail=o86_rail_kumiko, side=o86_shibori_side)
    o85_turn_stair(rm, R, X, Y, h, 'ev_balcony_up', 1, look)
    rm.light('omni', (.40, 1.45, 1.20), '#FFD2A0', .7, 2.2)


# ---------- rampe dritte
def o86_scroll(cx, kind):
    def deco(m, R, L, z0, z1):
        merge(m, p_scroll(R, .52, 1.10, kind), L*cx, -.03, z0+1.72)
    return deco


def o86_sieves(m, R, L, z0, z1):
    merge(m, p_flour_sieves(R), L*.5, -.03, z0+1.30)


def o86_tankards(m, R, L, z0, z1):
    """Asse coi boccali degli avventori fissi, ognuno al suo piolo."""
    box(m, R, (L*.5, -.03, z0+1.42), (1.55, .045, .15), '#6E4426', 0, bev=.012)
    for i in range(5):
        x = L*.5-.60+.30*i
        rod(m, (x, -.04, z0+1.42), (x, -.15, z0+1.455), .013, '#8E5C38', n=8, reg=W_PAINT[1])
        tankard(m, R, x, -.17, z0+1.235, 90)


def o86_saw(m, R, L, z0, z1):
    """La sega lunga a due mani, a riposo sopra la scala."""
    n, l, z = 26, 1.70, z0+1.35
    P = [(-l/2, .05), (-l/2, .15)]+[(lerp(-l/2, l/2, k/12), .15+.035*math.sin(math.pi*k/12)) for k in range(1, 12)]+[(l/2, .15), (l/2, .05)]
    for i in range(n):
        a = l/2-l*i/n
        P += [(a-l/n*.25, -.005), (a-l/n*.75, -.005), (a-l/n, .045)]
    with put(m, L*.5, -.065, z, 0, 0, -3):
        o86_board(m, R, P, .006, '#8E949C')
        for s in (-1, 1):
            rod(m, (s*(l/2+.02), 0, -.03), (s*(l/2+.02), 0, .30), .019, '#A8743E', n=10, reg=W_PAINT[1])
            rod(m, (s*(l/2-.35), .06, -.03), (s*(l/2-.35), -.03, -.02), .012, IRONC, n=8)


@dopo('ev_teahouse')
def _(rm, R):
    wd = '#8E3E2A'
    o86_open_well(rm, R, dict(wood=wd, planks=('#6E4A32', '#7A5438', '#62402A'), wall=o86_plaster('#EADCB8'), lamp=lambda q: p_pleat_lantern(q, .30, .17, .40, ('#C9442E', '#FFB45E', '#FFE2A0')), deco=o86_scroll(.60, 1)))


@dopo('ev_water_mill')
def _(rm, R):
    o86_open_well(rm, R, dict(wood='#6E4A30', planks=('#8A6A48', '#7C5E3E', '#967652'), wall=o86_plaster('#CDC6AC'), lamp=lambda q: p_hanging_lantern(q, .42), deco=o86_sieves))


@dopo('inn_common')
def _(rm, R):
    rm.sgombro = [(1.2, 2.6, 1.0, 3.84), (1.2, 4.9, 2.9, 3.84)]                                       # fra la scala e il banco si passa per andare dietro: niente secchi per terra
    o86_open_well(rm, R, dict(wood='#7E5232', planks=('#9A6C42', '#8A5E38', '#A8784C'), wall=o86_plaster('#E2CDA2'), lamp=lambda q: p_hanging_lantern(q, .42), deco=o86_tankards))


@enrich('cd_great_hall')
def _(rm, R, F):
    """Il finto buco nero sul soffitto se ne va: al suo posto il vano e' vero."""
    h46_drop(rm, next(p for p in rm.pieces if p['g'] == 'Ceiling' and math.dist(p['at'][:2], (-3.72, 3.19)) < .05))


@dopo('cd_great_hall')
def _(rm, R):
    o86_open_well(rm, R, dict(wood=C50_WOOD, planks=('#7E5636', '#8A6040', '#704A2E'), wall=o86_boards(C50_PAINT), lamp=lambda q: p_hanging_lantern(q, .42), deco=o86_saw))
