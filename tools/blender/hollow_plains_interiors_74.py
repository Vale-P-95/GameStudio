# Interni delle Strette: la casa-cucina della banchina (modello esterno: quay_house). Assi rosse sbiancate dal sale, camino di mattoni, tavola del pescato.
O74_RED = ('#A25A44', '#8F4C3A', '#AE6A52', '#9A5442', '#B47660')
O74_SALT, O74_CREAM, O74_COB, O74_COBL = '#D8BFA8', '#D6C6A4', '#2C55A0', '#6E92C4'
O74_WOOD, O74_DARK, O74_SCRUB = '#8E6A48', '#66482F', ('#B89670', '#C4A47E', '#AC8A64', '#BE9C76')
O74_BRICK = ('#A05A42', '#B0684C', '#8E4C3A', '#BC7A5C', '#A86450')
O74_X, O74_Y, O74_H, O74_ZF, O74_ZB = 4.30, 3.20, 2.50, 2.52, 3.42                                    # mezza pianta, imposta, falda davanti e dietro


def o74_z(y):
    """Quota del soffitto a falda unica: bassa sulla porta, alta sul camino, dove sale il caldo."""
    return lerp(O74_ZF, O74_ZB, (y+O74_Y)/(2*O74_Y))


def o74_mix(a, b, t):
    a, b = (hx(q) if isinstance(q, str) else q for q in (a, b))
    return tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a, b))


@contextmanager
def o74_raw(mb):
    """Colori diretti per vertice, senza tinta di gruppo."""
    o, h = getattr(mb, 't', None), getattr(mb, 'hexa', None)
    mb.t, mb.hexa = None, None
    try:
        yield
    finally:
        mb.t, mb.hexa = o, h


def o74_cloth(mb, f, nu, nv, col, q=.004):
    """Stoffa a due facce col colore per vertice."""
    c = getattr(mb, 'cls', None)
    mb.cls = CLOTH_
    e = .01

    def N(u, v):
        u, v = min(u, 1-e), min(v, 1-e)
        n = (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v))
        return n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
    with o74_raw(mb):
        for fl in (False, True):
            sheet(mb, lambda u, v: f(u, v)+N(u, v)*(-q if fl else q), nu, nv, PLASTER, col, lambda u, v: (.3+.2*u, .3+.2*v), flip=fl)
    mb.cls = c


# ---------- guscio
def o74_boards(m, R, w, h, cols, z0=0., pw=.22, dark='#4A3A32', top=None):
    """Assi verticali rosso mattone: il sale le ha sbiancate in basso e a colature. top(x) = bordo alto inclinato."""
    T = top or (lambda x: z0+h)
    with tint(m, dark):
        quad(m, [(0, .02, z0), (w, .02, z0), (w, .02, T(w)), (0, .02, T(0))], PLASTER, .7)
    x = 0.
    while x < w-.02:
        ww = min(pw*R.uniform(.78, 1.2), w-x)
        ww = w-x if w-x-ww < .09 else ww
        base, k, sd, y0 = R.choice(O74_RED), R.uniform(-.10, .16), R.uniform(0, 90), R.uniform(-.004, .006)
        a, b = x+.003, x+ww-.003
        P = ((a, -.004), (a+.010, -.022), ((a+b)/2, -.023), (b-.010, -.022), (b, -.004))
        nz = max(1, math.ceil((T(x+ww/2)-z0)/.17))
        reg, u0, fl = R.choice(W_PAINT), R.uniform(0, .3), R.random() < .5

        def f(u, v):
            px, py = P[round(u*4)]
            return Vector((px, py+y0, lerp(z0, T(px), v)))

        def c(u, v):
            z = lerp(z0, T(x), v)
            s = .10+k+.46*math.exp(-(z/.55)**1.4)+.55*max(0, n3((sd+u*.5, z*.55, 2), 1.5))+.30*max(0, n3((sd+u*2.2, z*.8, 7), 2.4))
            d = .74 if u in (0, 1) else 1.
            return tuple(q*d for q in o74_mix(base, O74_SALT, min(.82, s)))
        with o74_raw(m):
            sheet(m, f, 4, nz, reg, c, lambda u, v: (u0+.62*(1-v if fl else v), .08+.84*u), smooth=False)
        x += ww


def o74_posts(m, R, w, h, n, col, r=.085, brace=True, keep=()):
    """Ossatura squadrata color crema, dipinta e scrostata: ritti che lasciano liberi porta e finestre, zoccolo, cordolo."""
    s = .15
    for i in range(n+1):
        x = min(max(w*i/n, s/2), w-s/2)
        for t, q in keep:
            if abs(x-t) < q+s/2:
                x = t+math.copysign(q+s/2+.02, x-t if abs(x-t) > .02 else .5-(t > w/2))
        if not s/2-.01 <= x <= w-s/2+.01:
            continue
        box(m, R, (x, -.055, h/2), (s, .12, h), col, 2, bev=.018)
        if brace:
            for g in (-1, 1):
                if .15 < x+g*.42 < w-.15 and all(abs(x+g*.30-t) > q+.12 for t, q in keep):
                    curve_seg(m, R, (x+g*.06, -.055, h-.56), (x+g*.09, -.055, h-.22), (x+g*.42, -.055, h-.09), (.07, .075), col, 5)
    box(m, R, (w/2, -.060, h-.03), (w, .16, .17), col, 0, bev=.024)
    G = sorted((t-q+.10, t+q-.10) for t, q in keep if abs(q-.76) < .001)
    a = 0.
    for p, q in (*G, (w, w)):
        if p-a > .1:
            box(m, R, ((a+p)/2, -.050, .075), (p-a, .07, .15), col, 0, bev=.014)
        a = q


def o74_ceiling(rm, R, x0, x1, y0, y1, h, n, col, plank_cols, main=True):
    """Falda unica a vista: tavolato chiaro, correnti lungo la pendenza, un trave maestro coi saettoni, pareti rialzate fino al tetto."""
    m = rm.g['Ceiling']
    L = math.hypot(y1-y0+.3, (O74_ZB-O74_ZF)*(y1-y0+.3)/(y1-y0))
    a = math.degrees(math.atan2(O74_ZB-O74_ZF, y1-y0))
    k = round(L/.24)
    with put(m, 0, 0, (O74_ZF+O74_ZB)/2, 0, a):
        with tint(m, '#4A3E34'):
            quad(m, [(x0-.1, -L/2, .085), (x0-.1, L/2, .085), (x1+.1, L/2, .085), (x1+.1, -L/2, .085)], PLASTER, .6)
        for i in range(k):
            yy, s = lerp(-L/2, L/2, (i+.5)/k), R.uniform(-1.6, 1.6)
            for p, q in ((x0-.12, s-.003), (s+.003, x1+.12)):
                box(m, R, ((p+q)/2, yy, .05+R.uniform(-.004, .004)), (q-p, L/k-.008, .045), R.choice(('#B49C7C', '#A48C6E', '#BEA88A', '#98826A')), 0, bev=.008)
        for i in range(9):
            x = lerp(x0+.09, x1-.09, i/8)
            box(m, R, (x, 0, -.05), (.12, L, .16), O74_WOOD, 1, bev=.022)
    z = o74_z(.10)-.31
    box(m, R, (0, .10, z), (x1-x0, .20, .24), O74_WOOD, 0, bev=.032)
    for s in (-1, 1):
        curve_seg(m, R, (s*(x1-.07), .10, z-.66), (s*(x1-.16), .10, z-.14), (s*(x1-.78), .10, z-.10), (.13, .13), O74_WOOD)
    F = wall_frames(x0, x1, y0, y1)
    e = .06
    for g, top in (('WallBack', lambda x: O74_ZB+e), ('WallLeft', lambda x: lerp(O74_ZF, O74_ZB, x/(y1-y0))+e), ('WallRight', lambda x: lerp(O74_ZB, O74_ZF, x/(y1-y0))+e), ('WallFront', lambda x: O74_ZF+e)):
        x, y, rz, w = F[g]
        with put(rm.g[g], x, y, 0, rz):
            o74_boards(rm.g[g], R, w, 0, None, h, top=top)
            if g == 'WallBack':
                box(rm.g[g], R, (w/2, -.055, O74_ZB-.12), (w, .14, .16), O74_CREAM, 0, bev=.022)
                for i in (0, 2, 3, 4):
                    box(rm.g[g], R, (min(max(w*i/4, .075), w-.075), -.05, (h+O74_ZB)/2), (.13, .10, O74_ZB-h), O74_CREAM, 2, bev=.016)


def o74_curtain(mb, x, z, w, h, col=None, side=1, y=-.10):
    """Tenda a righe blu e crema raccolta di lato."""
    f = lambda u, v: Vector((x+side*w*(.5-(1-u)*(1-.62*math.exp(-((v-.38)/.22)**2))), y-.035*math.sin(u*22), z-h*(1-v)))
    o74_cloth(mb, f, 40, 14, lambda u, v: tuple(q*(.84+.16*math.sin(u*22+1.2)) for q in hx(O74_COB if (u*9) % 1 < .34 or v < .05 else '#EADFC6')))
    tube(mb, [(x+side*w*.16, y-.06, z-h*.62), (x+side*w*.36, y-.09, z-h*.64), (x+side*w*.54, y-.03, z-h*.60)], .016, col='#D8694A', n=7, reg=PLASTER)


def o74_shell(rm, R):
    G = globals()
    K = ('wall_planks_in', 'posts', 'beams_ceiling', 'curtain')
    old = [G[k] for k in K]
    G['wall_planks_in'], G['posts'], G['beams_ceiling'], G['curtain'] = (lambda m, R, w, h, c, z0=0., pw=.22, dark='': o74_boards(m, R, w, h, c, z0)), o74_posts, o74_ceiling, o74_curtain
    try:
        return port_room(rm, R, O74_X, O74_Y, O74_H, [('WallFront', 6.45, TEAL, O74_CREAM, 'outside')],
                         [('WallFront', 3.22, .95, 1.05, .85, TEAL), ('WallLeft', 2.40, 1.05, .95, .90, TEAL), ('WallRight', 2.55, .95, .95, .90, TEAL)],
                         {'*': ('assi', O74_RED)}, ('WallBack', 6.20, 2.40, .98, 1.14), wood=O74_CREAM, n=4, dado=0, floor='x', fcol=('#A88A68', '#B49674', '#9A7C5C', '#BCA080', '#A28464'), ext='#8E8076')
    finally:
        for k, v in zip(K, old):
            G[k] = v


# ---------- il pescato
O74_SKIN = dict(sgombro=('#2F5E78', '#A9C0C4', '#EFE9DA', .20), orata=('#6E7E86', '#C2C6BC', '#F2E8D2', .36), triglia=('#B84E3A', '#DE8468', '#F4D8BE', .27), secco=('#8A5A2C', '#C08A44', '#DDB670', .22))


def o74_fish(mb, R, x, y, z, L=.32, rz=0, kind='sgombro', rx=0, ry=0, toy=None):
    """Pesce intero steso sul fianco, testa verso +X: dorso scuro, ventre chiaro, livrea, branchia, pinne e occhio."""
    A, B, D, k = O74_SKIN[kind]
    Pr = ((0, .16), (.10, .20), (.30, .62), (.55, 1.), (.76, .96), (.90, .66), (.97, .34), (1., .05))

    def wd(t):
        for (a, p), (b, q) in zip(Pr, Pr[1:]):
            if t <= b:
                s = (t-a)/(b-a)
                return lerp(p, q, s*s*(3-2*s)*.5+s*.5)
        return Pr[-1][1]
    T, bend = L*k*.30, R.uniform(-.05, .05)*L

    def P(t, c, s):
        r = wd(t)*L*k/2
        return Vector((L*(t-.5), r*c+bend*math.cos(t*3.2), T+min(T, r*.62+.002)*s))

    def col(u, v):
        c = math.cos(6.2832*u)
        if toy:
            q = hx(toy) if int(v*7) % 2 or v > .8 else hx('#EFE2C2')
            return tuple(e*(.86+.14*math.sin(6.2832*u)) for e in q)
        q = o74_mix(B, A, (c-.05)*2.4) if c > .05 else o74_mix(B, D, -c*1.7+.1)
        if kind == 'sgombro' and c > .12 and math.sin(v*62+3*c) > .25:
            q = hx('#16364A')
        if kind == 'triglia' and abs(c-.02) < .14:
            q = hx('#E8B45A')
        if abs(v-.79+.03*c*c) < .012:
            q = tuple(e*.55 for e in q)
        return tuple(e*(.80+.24*max(0, math.sin(6.2832*u))) for e in q)
    with put(mb, x, y, z, rz, rx, ry), o74_raw(mb):
        sheet(mb, lambda u, v: P(v, math.cos(6.2832*u), math.sin(6.2832*u)), 14, 18, PLASTER, col, lambda u, v: (.42, .42))
        fc = hx(toy) if toy else tuple(e*.88 for e in hx(A))
        U = [uv(PLASTER, .42, .42)]
        r = wd(0)*L*k/2
        by = bend
        for F in ([(-L*.49, by-r, T), (-L*.49, by+r, T), (-L*.66, by+L*.15, T+.004), (-L*.60, by, T), (-L*.66, by-L*.15, T+.004)],
                  [(-L*.02, L*k*.46+bend*.2, T), (L*.16, L*k*.47, T), (L*.04, L*k*.47+L*.075, T+.003), (-L*.12, L*k*.40+L*.03, T)],
                  [(-L*.20, -L*k*.33, T), (-L*.05, -L*k*.45, T), (-L*.16, -L*k*.44-L*.05, T+.002)]):
            both(mb, F, [tuple(range(len(F)))], U*len(F), [fc]*len(F))
        zt = P(.72, -.1, 1).z
        with put(mb, L*.21, -L*k*.12, zt-.004, 0, 0, 0):
            both(mb, [(0, .012, 0), (0, -.012, 0), (-L*.12, -L*.045, .006), (-L*.13, .0, .007)], [(0, 1, 2, 3)], U*4, [fc]*4)
    with put(mb, x, y, z, rz, rx, ry):
        p = P(.885, .18, .93)
        e = L*.045
        soft(mb, (p.x, p.y, p.z-e*.45), (e, e, e*.8), '#F2E6C4', 2, 0, 9, 6)
        soft(mb, (p.x, p.y, p.z-e*.45+e*.38), (e*.55, e*.55, e*.55), '#1C1A1C', 2, 0, 7, 5)


def o74_ice(mb, R, x0, x1, y0, y1, z, k, dome=.05):
    """Ghiaccio spaccato: fondo a cumulo e pezzi squadrati, azzurri dentro e bianchi sugli spigoli."""
    H = lambda u, v: z+dome*math.sin(math.pi*u)**.5*math.sin(math.pi*v)**.5+.012*n3((u*9, v*7, 1), 1.)
    with o74_raw(mb):
        sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(y0, y1, v), H(u, v))), 22, 12, PLASTER, lambda u, v: o74_mix('#8FB8CC', '#EAF4F4', .55+1.4*n3((u*8, v*6, 4), 1.2)), lambda u, v: (.42, .42), smooth=False)
    for _ in range(k):
        u, v, s = R.uniform(.03, .97), R.uniform(.05, .95), R.uniform(.030, .062)
        with put(mb, lerp(x0, x1, u), lerp(y0, y1, v), H(u, v)-s*.35, R.uniform(0, 90), R.uniform(-28, 28), R.uniform(-28, 28)):
            soft(mb, (0, 0, 0), (s*R.uniform(.9, 1.5), s, s*.85), R.choice(('#D6EAF0', '#E8F3F4', '#BBD8E6', '#CBE2EC')), 6, .06, 8, 5, dark=.80)


def p_o74_ice_chest(R, w=1.36, d=.70, h=.70):
    """Cassa del pescato: doghe blu, fodera di zinco, pesce sul ghiaccio, coperchio aperto contro il muro, rubinetto dell'acqua di fusione col secchio."""
    mb = MB()
    C = ('#5A7CA2', '#4E7096', '#6888AC')
    for y in (-d, 0):
        for i in range(3):
            box(mb, R, (0, y+(.02 if y else -.02), .10+.19*i+.10), (w, .04, .186), C[i], 0, bev=.010)
    for s in (-1, 1):
        for i in range(3):
            box(mb, R, (s*(w/2-.02), -d/2, .20+.19*i), (.04, d-.04, .186), C[(i+1) % 3], 1, bev=.010)
        for y in (-.02, -d+.02):
            box(mb, R, (s*(w/2-.03), y*1.02-.0, h/2), (.09, .09, h), O74_CREAM, 2, bev=.014)
            box(mb, R, (s*(w/2-.12), y, .03), (.10, .10, .10), O74_DARK, 2, bev=.012)
        tube(mb, [(s*(w/2+.005), -d/2-.13, .50), (s*(w/2+.055), -d/2-.10, .42), (s*(w/2+.065), -d/2, .39), (s*(w/2+.055), -d/2+.10, .42), (s*(w/2+.005), -d/2+.13, .50)], .017, col=ROPE, n=8, reg=PLASTER)
        for y in (-.13, .13):
            soft(mb, (s*(w/2+.012), -d/2+y, .475), (.05, .055, .055), ROPE, 2, .1, 9, 7)
    for y in (-.035, -d+.035):                                                                        # orlo di zinco
        box(mb, R, (0, y, h-.015), (w-.02, .075, .022), '#A8B4BA', 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.035), -d/2, h-.015), (.075, d-.10, .022), '#A8B4BA', 1, bev=.006)
        with tint(mb, '#A8B4BA'):
            quad(mb, [(s*(w/2-.045), -s*(d/2-.05)-d/2, .45), (s*(w/2-.045), s*(d/2-.05)-d/2, .45), (s*(w/2-.045), s*(d/2-.05)-d/2, h), (s*(w/2-.045), -s*(d/2-.05)-d/2, h)][::-1], PLASTER, .8)
    with tint(mb, '#A8B4BA'):
        quad(mb, [(-w/2+.04, -.045, .45), (w/2-.04, -.045, .45), (w/2-.04, -.045, h), (-w/2+.04, -.045, h)], PLASTER, .8)
        quad(mb, [(-w/2+.04, -d+.045, .45), (w/2-.04, -d+.045, .45), (w/2-.04, -d+.045, h), (-w/2+.04, -d+.045, h)][::-1], PLASTER, .8)
    o74_ice(mb, R, -w/2+.05, w/2-.05, -d+.05, -.05, .555, 95, .05)
    for i, (x, y, L, a, q) in enumerate(((-.42, -.24, .38, 64, 'sgombro'), (-.27, -.28, .36, 72, 'sgombro'), (-.13, -.25, .39, 66, 'sgombro'), (.10, -.44, .36, 14, 'orata'), (.14, -.22, .34, -6, 'orata'), (.45, -.28, .26, 100, 'triglia'), (.55, -.33, .25, 84, 'triglia'), (-.45, -.55, .24, 5, 'triglia'))):
        o74_fish(mb, R, x, y, .605+.012*(i % 2), L, a, q, R.uniform(-7, 7))
    with put(mb, 0, .005, h+.01, 0, -8):                                                              # coperchio
        for i in range(4):
            box(mb, R, (0, 0, .09+.165*i), (w, .032, .160), C[i % 3], 0, bev=.010)
        for s in (-1, 1):
            box(mb, R, (s*w*.32, -.026, .33), (.09, .026, .60), O74_CREAM, 2, bev=.008)
            box(mb, R, (s*w*.32, -.010, .01), (.07, .05, .06), IRONC, 2, bev=.006)
    rod(mb, (-w*.33, -d, .19), (-w*.33, -d-.085, .19), .016, BRASS)
    tube(mb, [(-w*.33, -d-.075, .19), (-w*.33, -d-.105, .185), (-w*.33, -d-.108, .145)], .013, col=BRASS, n=9, reg=PLASTER)
    rod(mb, (-w*.33, -d-.055, .20), (-w*.33, -d-.055, .235), .007, BRASS)
    rod(mb, (-w*.33-.035, -d-.055, .235), (-w*.33+.035, -d-.055, .235), .008, BRASS)
    return mb


# ---------- il camino
def o74_pot(mb, x, y, z, r=.13, h=.15, lid=True, ears=True):
    """Pentola di rame battuto con orlo, manici d'ottone e coperchio."""
    turn(mb, [(0, 0, .6), (r*.86, 0, .7), (r*.97, .018, .9), (r, .05, 1), (r*.98, h*.8, 1), (r*1.0, h-.008, 1), (r*1.05, h, 1.05), (r*.95, h, .9), (r*.93, h*.55, .45), (0, h*.5, .4)], COPPER, (x, y, z), PLASTER, 26)
    if lid:
        turn(mb, [(r*1.03, h, .8), (r*1.0, h+.012, 1), (r*.55, h+.034, 1), (0, h+.042, 1)], COPPER, (x, y, z), PLASTER, 26, sm=1)
        turn(mb, [(.008, h+.038, .8), (.008, h+.055, .9), (.020, h+.064, 1), (.016, h+.078, 1), (0, h+.082, 1)], BRASS, (x, y, z), PLASTER, 12)
    if ears:
        for s in (-1, 1):
            tube(mb, [(x+s*r*.98, y-.035, z+h*.72), (x+s*(r+.040), y-.028, z+h*.78), (x+s*(r+.040), y+.028, z+h*.78), (x+s*r*.98, y+.035, z+h*.72)], .008, col=BRASS, n=7, reg=PLASTER, k=4)


def o74_pan_hung(mb, x, y, z, r, deep=.05, L=.22):
    """Padella di rame appesa: il fondo battuto guarda la stanza."""
    with put(mb, x, y, z-L-r, 0, 90):
        turn(mb, [(0, -.004, 1), (r*.55, -.002, 1), (r*.84, .0, 1), (r*.95, .012, 1), (r, deep, 1), (r*1.05, deep+.004, .9), (r*.96, deep+.004, .7), (r*.90, .012, .45), (0, .010, .4)][::-1], COPPER, reg=PLASTER, n=30)
        for q in (.35, .62):
            ring_rod(mb, (0, 0, -.003), r*q, .0022, '#C47E54', 26)
    a = Vector((x, y-deep, z-L-r))
    seg(mb, R0_, a+Vector((0, 0, r*.98)), (x, y-.012, z-.012), (.020, .009), BRASS, .003)
    ring_rod(mb, (x, y-.012, z), .014, .004, BRASS, 12, 'y')


def p_o74_hearth(R, top=3.36, w=2.36, d=.88):
    """Il camino grande: a sinistra la bocca ad arco col paiolo sulla gru, a destra il piano di cottura con le pentole; cappa di mattoni e trave coi rami appesi."""
    mb = MB()
    xs, zb = .30, 1.50                                                                                # dove finisce la torre del fuoco, quota della trave
    W, Hh, z0, xc = 1.12, .98, .30, -.44
    B = lambda f, U, V, sk=None, bk='#8A6A56': brick_skin(mb, R, f, U, V, .235, .092, O74_BRICK, .024, .007, S_PAINT[0], sk, bk)
    hole = lambda u, v: v > z0-.02 and in_arch(u-xc, v-z0, W, Hh, 1., .07)
    with tint(mb, '#8A6A56'):                                                                         # malta dietro ai mattoni della fronte forata
        n = 24
        P = [(xc+W/2*math.cos(math.pi*i/n), z0+Hh-W/2+W/2*math.sin(math.pi*i/n)) for i in range(n+1)]
        P = [(xc+W/2, z0)]+P+[(xc-W/2, z0)]

        def out(p):
            x, z = p[0]-xc, p[1]-.75
            t = min(((xs-xc) if x > 0 else (w/2+xc))/max(1e-6, abs(x)), (zb-.75 if z > 0 else .75)/max(1e-6, abs(z)))
            return xc+x*t, .75+z*t
        for p, q in zip(P, P[1:]):
            a, b = out(p), out(q)
            quad(mb, [(p[0], -d+.010, p[1]), (a[0], -d+.010, a[1]), (b[0], -d+.010, b[1]), (q[0], -d+.010, q[1])], PLASTER, .62)
        quad(mb, [(-w/2, -d+.010, 0), (xs, -d+.010, 0), (xs, -d+.010, z0), (-w/2, -d+.010, z0)], PLASTER, .62)
        quad(mb, [(xs, -d+.010, z0), (xs, -d+.010, zb), (xs-.02, -d+.012, zb), (xs-.02, -d+.012, z0)], PLASTER, .62)
    B(lambda u, v: Vector((u, -d, v)), (-w/2, xs), (0, zb), hole)
    B(lambda u, v: Vector((-w/2, -u, v)), (0, d), (0, zb))
    B(lambda u, v: Vector((xs, u-d, v)), (0, d), (.86, zb))
    with put(mb, xc, -d, z0):
        recess(mb, R, W, Hh, .60, 1., 0., '#6E4636', .40, O74_BRICK, .15, .55, -.05)
    stone_box(mb, R, (xc, -d-.03, z0-.03), (W+.36, .26, .09), '#A89A8C', .02)
    with put(mb, xc-.02, -d+.31, z0+.01):                                                             # fuoco di legna di mare
        embers(mb, R, .74, .40, 24, .06, .8)
        for a, b, r in (((-.30, .06, .05), (.28, -.05, .10), .042), ((-.24, -.10, .05), (.25, .12, .11), .036), ((-.05, .14, .06), (.12, -.14, .17), .032)):
            log(mb, R, a, b, r, wob=.18)
        with put(mb, 0, 0, .07):
            flame(mb, R, .34, .17, 4)
    # gru di ferro col paiolo
    rod(mb, (xc-W/2+.05, -d+.12, z0), (xc-W/2+.05, -d+.12, z0+.78), .014, IRONC)
    rod(mb, (xc-W/2+.05, -d+.12, z0+.74), (xc+.10, -d+.24, z0+.74), .012, IRONC)
    rod(mb, (xc-W/2+.05, -d+.12, z0+.50), (xc-.12, -d+.19, z0+.74), .009, IRONC)
    chain(mb, [(xc+.06, -d+.235, z0+.74), (xc+.06, -d+.235, z0+.60)], .022)
    with put(mb, xc+.06, -d+.235, z0+.30):
        turn(mb, [(0, 0, .5), (.09, .004, .6), (.155, .05, .9), (.170, .11, 1), (.150, .175, 1), (.160, .19, 1.05), (.140, .19, .9), (.135, .14, .5), (0, .14, .5)], COPPER, reg=PLASTER, n=28, sm=1)
        turn(mb, [(.142, .150, 1), (0, .153, 1)], '#D8925A', reg=PLASTER, n=22)
        tube(mb, [(-.155, 0, .18), (-.12, 0, .27), (0, 0, .32), (.12, 0, .27), (.155, 0, .18)], .007, col=IRONC, n=7, reg=PLASTER)
    # piano di cottura
    x0, x1, hc = xs, w/2, .86
    xm = (x0+x1)/2
    dr = lambda u, v: abs(u-xm) < .17 and .22 < v < .56
    with tint(mb, '#8A6A56'):
        quad(mb, [(x0, -d+.010, 0), (x1, -d+.010, 0), (x1, -d+.010, hc-.06), (x0, -d+.010, hc-.06)], PLASTER, .62)
    B(lambda u, v: Vector((u, -d, v)), (x0, x1), (0, hc-.06), dr)
    B(lambda u, v: Vector((x1, u-d, v)), (0, d), (0, hc-.06))
    stone_box(mb, R, (xm+.015, -d/2-.02, hc-.03), (x1-x0+.05, d+.06, .075), '#B4A698', .018)
    box(mb, R, (xm, -d-.012, .39), (.36, .05, .37), IRONC, 0, bev=.012)                               # sportello della brace
    with put(mb, xm, -d-.040, .39):
        for i in range(4):
            with glow(mb, '#F2701E'):
                box(mb, R, (-.075+.05*i, 0, -.02), (.018, .012, .17), None, 2, bev=.003)
        rod(mb, (.10, -.005, .10), (.10, -.045, .10), .008, BRASS)
        soft(mb, (.10, -.05, .085), (.034, .034, .034), BRASS, 2, 0, 9, 7)
    box(mb, R, (xm, -d/2-.10, hc+.014), (.72, .52, .020), '#3E3B3A', 0, bev=.006)
    for x, y in ((xm-.17, -d/2-.10), (xm+.19, -d/2-.06)):
        ring_rod(mb, (x, y, hc+.026), .125, .007, '#5A5552', 28)
    o74_pot(mb, xm-.17, -d/2-.10, hc+.030, .145, .17)
    prop(mb, 'bowl', 'o74_casseruola', lambda m, Q: o74_pot(m, 0, 0, 0, .10, .10, False), xm+.19, -d/2-.06, hc+.034, 20)
    with put(mb, 0, -.012, 0):                                                                        # piastrelle blu e crema dietro i fuochi
        nx, nz = 6, 4
        s = (x1-x0-.06)/nx
        for i in range(nx):
            for j in range(nz):
                cx, cz = x0+.05+s*(i+.5), hc+.03+s*(j+.5)
                box(mb, R, (cx, -.010, cz), (s-.007, .022, s-.007), '#E9E0C8', 0, bev=.004)
                k = (i+j*2) % 3
                if k == 0:
                    with put(mb, cx, -.024, cz):
                        for q in range(4):
                            a = 1.5708*q+.785
                            with tint(mb, O74_COB):
                                quad(mb, [(0, 0, 0), (.024*math.cos(a-.5), 0, .024*math.sin(a-.5)), (.046*math.cos(a), 0, .046*math.sin(a)), (.024*math.cos(a+.5), 0, .024*math.sin(a+.5))], PLASTER, 1.)
                elif k == 1:
                    for q in (-.022, .012):
                        tube(mb, [(cx-s*.40+s*.8*t/6, -.022, cz+q+.010*math.sin(t*2.1)) for t in range(7)], .0045, col=O74_COBL, n=5, reg=PLASTER, k=2)
    rod(mb, (x1-.10, -d+.10, hc), (x1-.10, -d+.10, zb-.02), .024, IRONC)                                 # colonnina che regge la trave
    turn(mb, [(.05, 0, .8), (.05, .015, 1), (.028, .04, 1)], IRONC, (x1-.10, -d+.10, hc), PLASTER, 16)
    turn(mb, [(.028, 0, 1), (.05, .05, 1), (.05, .07, .9)], IRONC, (x1-.10, -d+.10, zb-.085), PLASTER, 16)
    # trave e cappa
    box(mb, R, (0, -d-.01, zb+.075), (w+.16, .20, .17), O74_WOOD, 0, bev=.030)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.01), -d/2, zb+.075), (.16, d-.06, .17), O74_WOOD, 1, bev=.024)
    box(mb, R, (0, -d+.02, zb+.175), (w+.24, .34, .045), O74_CREAM, 0, bev=.012)
    Zb = zb+.16
    K = lambda v: 1-.56*max(0, min(1, (v-Zb)/1.05))**.72
    Dp = lambda v: lerp(d, .50, max(0, min(1, (v-Zb)/1.05))**.75)
    XO = lambda v: -.30*max(0, min(1, (v-Zb)/1.05))**.9
    B(lambda u, v: Vector((u*K(v)+XO(v), -Dp(v)+.05, v)), (-w/2, w/2), (Zb, top))
    B(lambda u, v: Vector((w/2*K(v)+XO(v), (u-1)*(Dp(v)-.05), v)), (0, 1), (Zb, top))
    B(lambda u, v: Vector((-w/2*K(v)+XO(v), -u*(Dp(v)-.05), v)), (0, 1), (Zb, top))
    with tint(mb, '#3A2A24'):                                                                         # sotto la cappa: buio di fuliggine
        quad(mb, [(xs, 0, zb+.02), (w/2, 0, zb+.02), (w/2, -d, zb+.02), (xs, -d, zb+.02)][::-1], PLASTER, .6)
        quad(mb, [(xs, 0, zb+.02), (w/2, 0, zb+.02), (w/2, -d, zb+.02), (xs, -d, zb+.02)], PLASTER, .6)
    for x, r, dp in ((-1.06, .115, .05), (-.80, .085, .06), (.40, .090, .06), (.63, .125, .045), (.90, .100, .05)):
        rod(mb, (x, -d-.10, zb+.05), (x, -d-.145, zb+.055), .006, IRONC)
        o74_pan_hung(mb, x, -d-.14, zb+.045, r, dp, .15+.3*r)
    for i, (x, c) in enumerate(((-.98, O74_COB), (-.72, '#EADFC6'), (.72, O74_COBL), (1.0, O74_COB))):   # sulla mensola: vasi blu del sale e dell'olio
        jar(mb, x, -d+.0, zb+.198, c, .17+.03*(i % 2), .055, .55)
    ship_lantern(mb, R, -.40, -d+.0, zb+.198, .85, BRASS, O74_COB)
    prop(mb, 'spoon', 'o74_mestolo', lambda m, Q: (rod(m, (-.14, 0, .012), (.10, 0, .020), .007, BRASS), turn(m, [(0, 0, .5), (.028, .006, .8), (.040, .028, 1), (.036, .028, .8), (0, .008, .5)], COPPER, (.13, 0, 0), PLASTER, 16)), xm, -d+.06, hc+.010, 8)
    return mb


# ---------- stoviglie blu
def o74_dish(mb, r=.115, seed=0):
    """Piatto di terraglia crema dipinto a cobalto: onda sull'orlo, pesce o conchiglia nel mezzo."""
    turn(mb, [(0, 0, .6), (r*.55, 0, .7), (r*.62, .006, .8), (r*.98, .021, .9), (r, .025, 1), (r*.97, .026, 1)], '#EDE4CE', reg=PLASTER, n=34)
    z = lambda q: .0085 if q < .58 else lerp(.0085, .0255, (q-.58)/.40)

    def col(u, v):
        a, c = 6.2832*u, hx('#F0E8D4')
        X, Y_ = v*math.cos(a), v*math.sin(a)
        b = hx(O74_COB)
        if v > .92 or abs(v-.60) < .025:
            return b
        if v > .66 and seed % 3 != 1:
            return o74_mix(c, O74_COBL, 1. if v-.72 < .10+.09*math.sin(a*(9+seed % 2*3)) else 0)
        if v > .66:
            return b if math.sin(a*14) > .35 and .70 < v < .88 else c
        if seed % 2 == 0:                                                                              # pesciolino
            e = (X-.04)**2/.115+(Y_/.17)**2
            if e < 1 or (-.50 < X < -.26 and abs(Y_) < (-.24-X)*.8):
                return c if (X-.20)**2+(Y_-.04)**2 < .0022 else b
        elif v < .42 and math.sin(a) > -.55 and math.sin(a*11) > -.2:
            return b
        return c
    with o74_raw(mb):
        sheet(mb, lambda u, v: Vector((r*.975*v*math.cos(6.2832*u), r*.975*v*math.sin(6.2832*u), z(v)+.0012)), 46, 15, PLASTER, col, lambda u, v: (.42, .42), flip=True, smooth=False)


def o74_cup(mb, x, y, z, a=0, s=1., kind=0):
    """Tazza crema con la fascia blu e il manico."""
    A, B = (('#EDE4CE', O74_COB), (O74_COB, '#EDE4CE'), (O74_COBL, '#EDE4CE'))[kind % 3]
    with put(mb, x, y, z, a, s=s):
        turn(mb, [(0, 0, .6), (.030, 0, .8), (.036, .010, 1), (.041, .040, 1), (.040, .082, 1), (.043, .088, 1), (.037, .087, .8), (.034, .020, .4), (0, .016, .4)], A, reg=PLASTER, n=24)
        turn(mb, [(.0415, .034, .9), (.0428, .046, 1), (.0422, .058, .9)], B, reg=PLASTER, n=24)
        tube(mb, [(.039, 0, .074), (.066, 0, .070), (.068, 0, .036), (.040, 0, .024)], .0055, col=B, n=7, reg=PLASTER)


def p_o74_dresser(R, w=1.42, H=1.98, d=.44):
    """La piattaia: vetrina aperta coi piatti blu in piedi, tazze ai ganci, tiretti e due antine sotto."""
    mb = MB()
    c, hb = '#DCCDAA', .86
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.03), -d/2, hb/2), (.06, d, hb), c, 2, bev=.014)
        box(mb, R, (s*(w/2-.03), -.14, (hb+H)/2), (.05, .28, H-hb), c, 2, bev=.012)
    for i in range(6):
        box(mb, R, (lerp(-w/2+.10, w/2-.10, i/5), -.012, H/2), ((w-.08)/6-.006, .020, H-.06), O74_COBL, 2, bev=.004)
    box(mb, R, (0, -d/2, .07), (w-.06, d-.04, .10), O74_WOOD, 0, bev=.012)
    box(mb, R, (0, -d/2-.01, hb), (w+.05, d+.05, .055), O74_WOOD, 0, bev=.016)
    for s in (-1, 1):
        box(mb, R, (s*w*.235, -d+.02, .74), (w/2-.09, .035, .15), c, 0, bev=.012)
        soft(mb, (s*w*.235, -d-.015, .725), (.036, .036, .036), O74_COB, 2, 0, 11, 8)
        box(mb, R, (s*w*.235, -d+.025, .39), (w/2-.09, .030, .50), c, 2, bev=.012)
        box(mb, R, (s*w*.235, -d+.008, .39), (w/2-.22, .024, .36), '#C9B88E', 2, bev=.010)
        soft(mb, (s*.055, -d-.012, .41), (.034, .034, .034), O74_COB, 2, 0, 11, 8)
    Z = (1.22, 1.58)
    for z in Z:
        box(mb, R, (0, -.14, z), (w-.09, .27, .034), c, 0, bev=.010)
        rod(mb, (-w/2+.06, -.262, z+.055), (w/2-.06, -.262, z+.055), .007, O74_WOOD, reg=W_PAINT[1])
    k = 0
    for j, z in enumerate((hb+.028, Z[0]+.017, Z[1]+.017)):
        n, r = ((4, .135), (5, .115), (5, .115))[j]
        for i in range(n):
            x = lerp(-w/2+.17, w/2-.17, i/(n-1))
            if j == 0 and i > 1:
                continue
            with put(mb, x, -.075, z+r*.985, R.uniform(-3, 3), 80, 0):
                with put(mb, 0, 0, 0, R.uniform(-25, 25)):
                    o74_dish(mb, r, k)
            k += 1
    for i in range(6):
        x = lerp(-w/2+.16, w/2-.16, i/5)
        ring_rod(mb, (x, -.235, Z[0]-.030), .012, .003, BRASS, 9, 'x')
        with put(mb, x, -.235, Z[0]-.108, 90+R.uniform(-9, 9), 0, 0):
            with put(mb, -.052, 0, 0, 0, 0, -62):
                o74_cup(mb, 0, 0, 0, 0, .92, i)
    with put(mb, .14, -.17, hb+.028):                                                                 # pila di scodelle e la brocca grande
        for i in range(3):
            turn(mb, [(0, 0, .6), (.040, 0, .7), (.078, .030, .9), (.092, .052, 1), (.086, .052, .9), (.060, .018, .5), (0, .010, .5)], O74_COB if i % 2 else '#EDE4CE', (0, 0, .020*i), PLASTER, 26)
    prop(mb, 'jug', 'o74_brocca', lambda m, Q: (turn(m, [(0, 0, .6), (.055, 0, .7), (.085, .05, 1), (.088, .10, 1), (.058, .17, .95), (.050, .20, 1), (.062, .235, 1), (.052, .232, .7), (.042, .19, .4), (0, .18, .3)], '#EDE4CE', reg=PLASTER, n=30, sm=1), turn(m, [(.0885, .066, .9), (.0925, .085, 1), (.0890, .104, .9)], O74_COB, reg=PLASTER, n=30), tube(m, [(.055, 0, .21), (.115, 0, .20), (.118, 0, .11), (.080, 0, .06)], .009, col=O74_COB, n=8, reg=PLASTER)), .46, -.20, hb+.028, 30)
    P = []
    for i in range(41):                                                                               # cornice a onde
        P.append((lerp(-w/2, w/2, i/40), H-.055-.020*math.sin(i*math.pi/4)))
    for (a, za), (b, zb) in zip(P, P[1:]):
        b41_prism(mb, [(a, -.30, za), (b, -.30, zb), (b, -.27, zb), (a, -.27, za)], [(a, -.30, H+.03), (b, -.30, H+.03), (b, -.27, H+.03), (a, -.27, H+.03)], O74_COB)
    box(mb, R, (0, -.155, H+.045), (w+.07, .34, .045), c, 0, bev=.014)
    return mb


# ---------- acquaio
def p_o74_sink(R, w=1.30, d=.58, h=.86):
    """Acquaio di pietra: rubinetto dalla cisterna sul tetto, piatti in ammollo, scarico di piombo che esce dal muro."""
    mb = MB()
    st = '#A9A296'
    for s in (-1, 1):
        for i in range(4):
            stone_box(mb, R, (s*(w/2-.15), -d/2+.01, .08+.163*i), (.24+.02*(i % 2), d-.08, .158), R.choice(('#A08C7C', '#B09A88', '#94806E')), .022)
    z = h-.22
    stone_box(mb, R, (0, -d/2, z+.03), (w, d, .07), st, .02)
    for y in (-.045, -d+.045):
        stone_box(mb, R, (0, y, h-.08), (w, .09, .17), st, .022)
    for x, q in ((-w/2+.045, .09), (w/2-.17, .34)):
        stone_box(mb, R, (x, -d/2, h-.08), (q, d-.16, .17), st, .022)
    x0, x1 = -w/2+.085, w/2-.335
    with o74_raw(mb):
        sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(-d+.085, -.085, v), h-.075+.003*n3((u*7, v*5, 0), 1.))), 20, 12, PLASTER, lambda u, v: o74_mix('#4E8494', '#BFDCDC', .30+1.5*n3((u*6, v*4, 3), 1.3)), lambda u, v: (.42, .42))
    for x, y, a, t, k in ((-.30, -.26, 15, 28, 0), (-.12, -.30, 60, -24, 1)):
        with put(mb, x, y, h-.085, a, t):
            o74_dish(mb, .115, k+3)
    for i in range(16):                                                                               # schiuma di sapone
        q = R.uniform(.02, .05)
        soft(mb, (R.uniform(x0+.05, x0+.40), R.uniform(-d+.12, -.12), h-.085), (q, q, q*.6), '#F4F2EA', 2, 0, 8, 5, dark=.9)
    rod(mb, (-.12, .02, h+.20), (-.12, -.16, h+.20), .016, BRASS)
    tube(mb, [(-.12, -.14, h+.20), (-.12, -.205, h+.195), (-.12, -.215, h+.14)], .014, col=BRASS, n=10, reg=PLASTER)
    turn_y_at(mb, (-.12, -.005, h+.20), .042, .016, BRASS)
    rod(mb, (-.12, -.11, h+.20), (-.12, -.11, h+.245), .008, BRASS)
    rod(mb, (-.165, -.11, h+.25), (-.075, -.11, h+.25), .009, O74_COB)
    tube(mb, [(-.05, -d/2, z+.01), (-.05, -d/2, .42), (-.05, -d/2+.08, .34), (-.05, .02, .30)], .026, col='#7E868A', n=12, reg=PLASTER)
    ring_rod(mb, (-.05, -.03, .305), .036, .008, '#6A7276', 16, 'y')
    f = lambda u, v: Vector((lerp(.02, .30, u), -d-.012-.012*math.sin(u*17), lerp(h-.46, h+.004, v)-.012*math.sin(u*6)*(1-v)))
    o74_cloth(mb, f, 26, 8, lambda u, v: tuple(q*(.90+.10*math.sin(u*17+1)) for q in hx(O74_COB if .08 < v < .16 or .22 < v < .25 else '#EFE6D2')))
    o74_cloth(mb, lambda u, v: Vector((lerp(.02, .30, u), lerp(-d-.010, -d+.10, v), h+.010)), 8, 3, lambda u, v: hx('#EFE6D2'))
    prop(mb, 'mortar', 'o74_sapone', lambda m, Q: (scallop_flat_o74(m, Q), soft(m, (0, 0, .012), (.075, .050, .030), '#E9D9A4', 4, .02, 16, 8)), w/2-.17, -.20, h+.005, 20)
    prop(mb, 'scoop', 'o74_spazzola', lambda m, Q: (soft(m, (0, 0, .018), (.17, .055, .030), '#B07E4A', 4, .02, 18, 8, W_PAINT[1]), [rod(m, (-.06+.017*i, -.016+.016*j, .022), (-.062+.0172*i, -.018+.018*j, 0), .0045, '#E4D2A0', n=5) for i in range(8) for j in range(3)]), w/2-.18, -.40, h+.005, 70)
    return mb


def scallop_flat_o74(m, Q):
    """Conchiglia portasapone, a coppa."""
    f = lambda u, v: (lambda a, r: Vector((r*math.cos(a), r*math.sin(a), .004+.016*v*v+.002*math.cos(u*62.8)*v)))(lerp(-2.9, 2.9, u), .062*v)
    with o74_raw(m):
        for fl in (False, True):
            sheet(m, f, 40, 5, PLASTER, lambda u, v: tuple(q*(.80+.2*v) for q in hx('#E8C4B4')), lambda u, v: (.42, .42), flip=fl)


# ---------- panca-barchetta e tavola
def p_o74_boat_bench(R, L=2.75, B=.68):
    """La panca: la vecchia barchetta segata lungo la chiglia, fasciame blu e crema, sedile di assi, cuscini, il suo remo come schienale."""
    mb = MB()
    gun = lambda u: .47+.28*abs(2*u-1)**2.6
    kee = lambda u: .07+.34*abs(2*u-1)**4
    bm = lambda u: B*max(0., math.sin(math.pi*min(1, max(0, u))))**.52

    def S(u, v, o=0.):
        q = math.radians(8+82*v)
        s = math.sin(q)**.85
        return Vector((L*(u-.5)*(.90+.10*v), -bm(u)*s-o, lerp(kee(u), gun(u), (1-math.cos(q))/1.)))
    C = ('#3E5E8E', '#3E5E8E', '#4A6C9C', '#E2D6B8', '#A6503C', '#E2D6B8')
    for j in range(6):
        a, b = j/6, min(1, (j+1)/6+.012)
        for fl, o in ((False, .016), (True, -.008)):
            f = lambda u, v: S(u, lerp(a, b, v), o*(1-v)+(.004 if not fl else 0))
            with o74_raw(mb):
                sheet(mb, f, 40, 2, W_PAINT[(j*3) % len(W_PAINT)], lambda u, v: tuple(q*(.66 if fl else 1.)*(.80+.2*v) for q in o74_mix(C[j], O74_SALT, .16+1.1*max(0, n3((u*7, j*1.7, v), 1.4)))), lambda u, v: (tri_wave(u*1.3), .1+.8*v), flip=fl)
        for i in range(1, 11):
            p = S(i/11, a+.035, .020)
            soft(mb, (p.x, p.y, p.z-.006), (.013, .010, .013), '#9A6A3E', 2, 0, 6, 4)
    for q in range(7):                                                                                # ordinate che si vedono alle estremita'
        u = lerp(.10, .90, q/6)
        P = [S(u, lerp(.25, .98, t/6), -.022) for t in range(7)]
        tube(mb, P, .014, col=O74_WOOD, n=6, reg=W_PAINT[1], k=2)
    tube(mb, [S(i/24, 1, .006)+Vector((0, 0, .008)) for i in range(25)], .024, col=O74_WOOD, n=9, reg=W_PAINT[1], k=2)
    for s, u in ((-1, 0), (1, 1)):                                                                    # dritti di prua e di poppa
        a, b = S(u, 0), S(u, 1)
        curve_seg(mb, R, (a.x-s*.10, -.045, a.z-.10), (a.x+s*.03, -.045, a.z+.10), (b.x+s*.02, -.045, b.z+.17), (.075, .060), O74_WOOD)
        soft(mb, (b.x+s*.02, -.045, b.z+.15), (.085, .085, .06), O74_CREAM, 3, 0, 12, 7)
    n = 5
    for i in range(n):                                                                                # sedile
        ya, yb = B*.93*i/n, B*.93*(i+1)/n-.006
        e = math.asin(min(1, (yb/(B*.97))**(1/.52)))/math.pi
        x = L*(.5-e)*.985
        box(mb, R, (0, -(ya+yb)/2, .445), (2*x, yb-ya, .034), O74_SCRUB[i % 4], 0, bev=.007)
    for x in (-.78, .78):                                                                             # selle che la tengono dritta
        box(mb, R, (x, -.30, .045), (.12, .60, .09), O74_DARK, 1, bev=.016)
        b41_prism(mb, [(x-.04, -.58, .08), (x+.04, -.58, .08), (x+.04, -.40, .08), (x-.04, -.40, .08)], [(x-.04, -.60, .20), (x+.04, -.60, .20), (x+.04, -.52, .12), (x-.04, -.52, .12)], O74_DARK)
    soft(mb, (0, -.30, .462), (1.90, .46, .060), O74_COB, 5, .02, 44, 9, dark=.7)
    for i in range(9):
        x = -.80+.20*i
        tube(mb, [(x, -.51, .505), (x, -.40, .524), (x, -.20, .524), (x, -.09, .505)], .006, col='#EADFC6', n=5, reg=PLASTER, k=2)
    for x, w, c, t in ((-.66, .40, '#EADFC6', -14), (-.28, .34, '#C4604A', -20), (.62, .42, O74_COBL, -15)):
        cushion(mb, (x, -.115, .53), w, c, t, R.uniform(-8, 8), .12)
    for x in (-.70, .70):                                                                             # il remo sulle sue mensoline
        box(mb, R, (x, -.03, .86), (.05, .07, .09), O74_WOOD, 2, bev=.010)
    rod(mb, (-1.22, -.045, .905), (.80, -.045, .905), .019, '#A87C50', n=12, reg=W_PAINT[1])
    with put(mb, 1.02, -.045, .905):
        soft(mb, (0, 0, -.065), (.50, .028, .13), O74_CREAM, 3, 0, 18, 9, W_PAINT[1])
        soft(mb, (.13, 0, -.063), (.22, .034, .126), '#A6503C', 3, 0, 14, 9, W_PAINT[1])
    return mb


def o74_lemon(m, Q):
    soft(m, (0, 0, 0), (.082, .060, .058), '#EBC83C', 2, .04, 16, 11)
    for s in (-1, 1):
        soft(m, (s*.040, 0, .022), (.022, .016, .016), '#DDB62E', 2, 0, 8, 6)


def p_o74_table(R, L=2.45, d=.84, h=.77):
    """La tavola lunga: meta' banco, col pesce appena arrivato sulle alghe, meta' apparecchiata coi piatti blu. Su un piatto qualcuno ha servito un pesce di legno."""
    mb = MB()
    for i in range(4):
        box(mb, R, (0, lerp(-d/2, d/2, (i+.5)/4), h-.032), (L, d/4-.005, .064), O74_SCRUB[i], 0, bev=.012)
    for s in (-1, 1):
        x = s*(L/2-.36)
        for q in (-1, 1):
            seg(mb, R, (x, q*(d/2-.06), .0), (x, -q*(d/2-.20), h-.07), (.085, .070), O74_WOOD, .014)
        box(mb, R, (x, 0, h-.09), (.10, d-.10, .06), O74_WOOD, 1, bev=.012)
        box(mb, R, (s*(L/2-.05), 0, h-.092), (.05, d-.06, .05), O74_WOOD, 1, bev=.010)
    box(mb, R, (0, 0, h*.47), (L-.62, .075, .10), O74_WOOD, 0, bev=.014)
    # lato del pescato
    with put(mb, -.70, .02, h):
        box(mb, R, (0, 0, .014), (.86, .56, .028), '#CDB088', 0, bev=.008)
        for i in range(9):                                                                            # letto di alghe
            x0, a, l = R.uniform(-.36, .36), R.uniform(-.5, .5), R.uniform(.46, .66)
            c, ph = R.choice(('#5E7E3C', '#76863E', '#4A6E40', '#6E6A34')), R.uniform(0, 6)
            f = lambda u, v: Vector((x0+(u-.5)*.075*(1-.6*abs(2*v-1)**3)+a*(v-.5)*.5+.02*math.sin(v*7+ph), l*(v-.5), .036+.004*i*.6+.010*math.sin(v*17+ph+u*3)*abs(2*u-1)))
            with tint(mb, c):
                both_sheet(mb, f, 4, 16, .002)
        for x, y, l, a, k, z in ((-.24, .10, .40, 8, 'orata', .058), (-.20, -.13, .42, -5, 'orata', .058), (.20, .16, .36, 172, 'sgombro', .058), (.22, .05, .37, 185, 'sgombro', .058), (.18, -.06, .36, 176, 'sgombro', .060), (.21, -.18, .25, 10, 'triglia', .058), (0, .02, .38, 80, 'sgombro', .105)):
            o74_fish(mb, R, x, y, z, l, a, k, R.uniform(-5, 5))
        for x, y, a in ((-.36, .22, 20), (.36, -.24, 200)):
            with put(mb, x, y, .034, a, 90):
                scallop(mb, R, .075, '#E8BFAE')
    prop(mb, 'knife', 'o74_coltello', lambda m, Q: (box(m, Q, (-.095, 0, .010), (.12, .026, .018), O74_WOOD, 0, bev=.005), b41_prism(m, [(-.035, -.014, .009), (.15, .004, .009), (.15, .008, .009), (-.035, .016, .009)], [(-.035, -.014, .0115), (.15, .004, .0105), (.15, .008, .0105), (-.035, .016, .0115)], STEEL, PLASTER)), -.20, -.20, h+.002, 70)
    prop(mb, 'veg', 'o74_limone', o74_lemon, -.17, .22, h+.002, 40)
    prop(mb, 'veg', 'o74_limone', o74_lemon, -.10, .15, h+.002, 150)
    # lato apparecchiato: tovaglia a righe che scende in testa al tavolo
    x0, x1 = .02, L/2+.012
    CL = lambda y: hx(O74_COB) if min(abs(abs(y)-.40), abs(abs(y)-.33)) < .014 else hx(O74_COBL) if abs(abs(y)-.365) < .012 else hx('#EFE6D0')
    o74_cloth(mb, lambda u, v: Vector((lerp(x0, x1, u), (d+.03)*(v-.5), h+.006+.0015*math.sin(u*40))), 20, 60, lambda u, v: CL((d+.03)*(v-.5)) if u > .045 else hx(O74_COB), .003)
    o74_cloth(mb, lambda u, v: Vector((x1+.006+.016*(1-u)*(1+math.sin(v*26)), (d+.03)*(v-.5)*(1+.03*(1-u)), h+.005-.30*(1-u))), 8, 60, lambda u, v: tuple(q*(.86+.14*math.sin(v*26+1)) for q in (CL((d+.03)*(v-.5)) if u > .12 else hx(O74_COB))), .003)
    for s in (-1, 1):
        o74_cloth(mb, lambda u, v: Vector((lerp(x0, x1, v if s < 0 else 1-v), s*(d/2+.019+.012*(1-u)*(1+math.sin(v*30))), h+.005-.16*(1-u))), 5, 50, lambda u, v: tuple(q*(.86+.14*math.sin(v*30+1)) for q in (hx('#EFE6D0') if u > .2 else hx(O74_COB))), .003)
    zt = h+.010
    P = ((.36, -.25, 0), (.90, -.25, 2), (.36, .25, 4), (.90, .25, 1))
    for i, (x, y, k) in enumerate(P):
        key = ('o74_piatto_pesce', 'o74_piatto_onda')[i % 2]
        prop(mb, 'plate', key, lambda m, Q, k=(0, 1)[i % 2]: o74_dish(m, .118, k), x, y, zt, 20*i)
        a = 1 if y < 0 else -1
        soft(mb, (x-a*.165, y, zt), (.060, .150, .012), O74_COBL, 5, .02, 16, 6)
    o74_fish(mb, R, P[1][0], P[1][1], zt+.012, .15, 24, 'orata', toy='#D8694A')                          # il pesce di legno del piccolo, servito
    prop(mb, 'tankard', 'o74_tazza_blu', lambda m, Q: o74_cup(m, 0, 0, 0, 0, 1., 1), .52, -.09, zt, 40)
    prop(mb, 'tankard', 'o74_tazza_crema', lambda m, Q: o74_cup(m, 0, 0, 0, 0, 1., 0), .74, .08, zt, 200)
    prop(mb, 'tankard', 'o74_tazzina', lambda m, Q: o74_cup(m, 0, 0, 0, 0, .72, 2), 1.07, -.10, zt, 120)
    prop(mb, 'loaf', 'o74_pane', lambda m, Q: (soft(m, (0, 0, 0), (.27, .20, .115), '#B8742E', 2.3, .04, 26, 13, dark=.6), [tube(m, [(-.07+.06*i, -.075, .088), (-.05+.06*i, 0, .117), (-.03+.06*i, .075, .088)], .008, col='#EACB90', n=6, reg=PLASTER) for i in range(3)]), .63, .0, zt, 15)
    return mb


# ---------- l'essiccatoio che sale
def o74_block(mb, x, y, z, s=1., rz=0):
    """Bozzello di legno con la puleggia d'ottone e il gancio."""
    with put(mb, x, y, z, rz, s=s):
        for q in (-1, 1):
            soft(mb, (0, q*.026, -.075), (.105, .022, .150), O74_WOOD, 2.6, 0, 16, 10, W_PAINT[1])
        turn_y_at(mb, (0, .016, 0), .040, .032, BRASS)
        rod(mb, (0, -.042, 0), (0, .042, 0), .009, IRONC)
        ring_rod(mb, (0, 0, .092), .024, .007, IRONC, 14, 'y')


def o74_dryer(rm, R, cx, cy, zr, xw):
    """L'essiccatoio: graticcio appeso a quattro cime, bozzello alla trave, bozzello al muro e galloccia accanto al camino. Sale nel caldo, scende per caricarlo."""
    m = rm.g['Ceiling']
    L, D = 1.95, .86
    for s in (-1, 1):
        pole(m, R, (cx-L/2-.10, cy+s*D/2, zr), (cx+L/2+.10, cy+s*D/2, zr), .028, '#A5855F', .08)
    n = 7
    for i in range(n):
        x = cx+lerp(-L/2+.10, L/2-.10, i/(n-1))
        pole(m, R, (x, cy-D/2-.07, zr+.036), (x, cy+D/2+.07, zr+.036), .017, '#B99870', .06)
        for s in (-1, 1):
            lash(m, (x, cy+s*D/2, zr+.018), .034, (1, 0, 0), 2, .007)
        kelp = i in (2, 5)
        for j in range(5):
            y = cy+lerp(-D/2+.06, D/2-.06, j/4)
            if kelp:
                c, ph, l = R.choice(('#6E8E42', '#8A7E3A', '#4E7A4A')), R.uniform(0, 6), R.uniform(.34, .48)
                for g in (-1, 1):
                    f = lambda u, v: Vector((x+g*(.022+.018*math.sin(v*5+ph))+.012*math.sin(v*25+ph)*abs(2*u-1), y+(u-.5)*.085*(1-.75*v**3), zr+.054-l*v*(1 if g > 0 else .8)))
                    with tint(m, c):
                        both_sheet(m, f, 4, 16, .002)
            elif (i+j) % 6 != 4:
                l = R.uniform(.27, .34)
                tube(m, [(x, y, zr+.058), (x+.012, y, zr+.02), (x, y, zr-.045)], .004, col=ROPE, n=5, reg=PLASTER, k=2)
                o74_fish(m, R, x, y, zr-.035-l*.62, l, R.choice((0, 180))+R.uniform(-22, 22), 'secco' if i < 4 else R.choice(('sgombro', 'triglia', 'secco')), 0, 90)
    zt = zr+.50
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = (cx+sx*(L/2-.02), cy+sy*D/2, zr)
            tube(m, [a, (cx, cy, zt)], .009, col=ROPE, n=6, reg=PLASTER, k=1)
            lash(m, a, .036, (1, 0, 0), 4, .008)
    ring_rod(m, (cx, cy, zt+.02), .030, .008, IRONC, 14, 'y')
    zc = o74_z(cy)-.16
    yb = O74_Y-.30
    zb = o74_z(yb)-.24
    rod(m, (cx, cy, zc+.02), (cx, cy, zc-.02), .010, IRONC)
    o74_block(m, cx, cy, zc-.10, 1., 0)
    rod(m, (xw, yb, zb+.12), (xw, yb, zb+.06), .010, IRONC)
    o74_block(m, xw, yb, zb-.03, 1., 90)
    tube(m, [(cx, cy, zt+.04), (cx-.036, cy, zc-.14), (cx-.02, cy, zc-.065), (cx+.05, cy+.02, zc-.055), (xw-.05, yb-.03, zb+.012), (xw, yb-.036, zb-.0)], .010, col=ROPE, n=7, reg=PLASTER, k=5)
    b = rm.g['WallBack']
    y = O74_Y-.10
    tube(b, [(xw, yb-.036, zb), (xw, y-.12, zb-.45), (xw, y-.075, 1.36), (xw+.03, y-.065, 1.27), (xw-.03, y-.065, 1.21), (xw+.02, y-.065, 1.16)], .010, col=ROPE, n=7, reg=PLASTER, k=6)
    box(b, R, (xw, y+.02, 1.24), (.13, .05, .34), O74_WOOD, 2, bev=.012)
    rod(b, (xw, y, 1.24), (xw, y-.055, 1.24), .018, BRASS)
    tube(b, [(xw, y-.06, 1.36), (xw, y-.055, 1.30), (xw, y-.055, 1.18), (xw, y-.06, 1.12)], .013, .010, BRASS, 9, PLASTER)
    for i in range(6):                                                                                # la cima avanzata, colta a mazzo
        r = .075+.006*(i % 3)
        tube(b, [(xw+.01*i-.025+r*math.sin(t/10*6.2832), y-.03-.008*i, .98-.012*i-(r*1.75)*math.cos(t/10*6.2832)) for t in range(11)], .0085, col=ROPE, n=6, reg=PLASTER, k=2)


# ---------- letti nella nicchia
def p_o74_bunks(R, L=2.12, d=1.0, H=2.24):
    """Due cuccette in una nicchia di assi, come a bordo: tende a righe, trapunte, tiretto sotto, scaletta."""
    mb = MB()
    for s in (-1, 1):
        for i in range(4):
            box(mb, R, (s*(L/2-.02), -d*(i+.5)/4, H/2), (.04, d/4-.005, H), O74_RED[i], 2, bev=.007)
    for i in range(9):
        box(mb, R, (lerp(-L/2, L/2, (i+.5)/9), -.015, H/2), (L/9-.005, .03, H), ('#D9C9A8', '#CDBB98')[i % 2], 2, bev=.006)
    box(mb, R, (0, -d/2, H-.02), (L+.04, d+.04, .05), O74_WOOD, 0, bev=.012)
    for s in (-1, 1):
        box(mb, R, (s*(L/2-.03), -d, H/2), (.11, .10, H), O74_CREAM, 2, bev=.018)
    P = lambda x: H-.17-.05*math.cos(x*math.pi/(L/2)*4)                                                 # fascia a onde
    N = 48
    for i in range(N):
        a, b = lerp(-L/2+.03, L/2-.03, i/N), lerp(-L/2+.03, L/2-.03, (i+1)/N)
        b41_prism(mb, [(a, -d-.035, P(a)), (b, -d-.035, P(b)), (b, -d+.005, P(b)), (a, -d+.005, P(a))], [(a, -d-.035, H), (b, -d-.035, H), (b, -d+.005, H), (a, -d+.005, H)], O74_CREAM)
    box(mb, R, (0, -d-.02, H+.0), (L+.10, .12, .07), O74_COB, 0, bev=.016)
    Q = ((O74_COB, '#EADFC6', O74_COBL, '#C4604A', '#EADFC6'), ('#C4604A', '#EADFC6', '#D9A64A', O74_COBL, '#EADFC6'))
    for j, z in enumerate((.42, 1.32)):
        box(mb, R, (0, -d/2, z-.03), (L-.06, d-.06, .05), O74_WOOD, 0, bev=.010)
        box(mb, R, (0, -d, z+.05), (L-.10, .06, .20), O74_CREAM, 0, bev=.014)
        soft(mb, (0, -d/2+.01, z), (L-.12, d-.12, .15), '#EFE6D2', 5, .02, 34, 8)
        s = -1 if j else 1
        cushion(mb, (s*(L/2-.28), -d/2, z+.13), .56, '#F2EADA', 74, 90, .15, .34)
        nu, nv = 7, 5
        k0 = Q[j]

        def f(u, v):
            x = s*lerp(L/2-.52, -L/2+.09, u)
            y = lerp(-.06, -d+.075, v)
            e = max(0, v-.90)*10
            return Vector((x, y, z+.165+.026*n3((u*5, v*4, j*3), 1.3)+.020*math.sin(u*math.pi*nu)*math.sin(v*math.pi*nv)-.045*e*e+(.030 if u < .04 else 0)))
        o74_cloth(mb, f, 42, 25, lambda u, v: tuple(q*(1. if min((u*nu) % 1, (v*nv) % 1) > .10 else .78) for q in hx('#F2EADA' if u < .07 else k0[(int(u*nu)*2+int(v*nv)*3) % 5])))
    zz = .19
    for s in (-1, 1):                                                                                 # cassetti sotto la cuccetta bassa
        box(mb, R, (s*(L/4-.02), -d-.0, zz), (L/2-.12, .045, .27), O74_COBL, 0, bev=.012)
        tube(mb, [(s*(L/4-.02)-.09, -d-.022, zz+.02), (s*(L/4-.02)-.05, -d-.055, zz-.01), (s*(L/4-.02)+.05, -d-.055, zz-.01), (s*(L/4-.02)+.09, -d-.022, zz+.02)], .010, col=ROPE, n=7, reg=PLASTER)
    # tende
    for (x0, x1, zt, h, g) in ((-L/2+.08, -L/2+.46, 1.23, .74, 1), (L/2-.70, L/2-.08, H-.20, .66, 0)):
        rod(mb, (-L/2+.03, -d+.055, zt+.012), (L/2-.03, -d+.055, zt+.012), .010, BRASS)
        n = round((x1-x0)*24)
        w = lambda v: 1-(.30*math.exp(-((v-.42)/.25)**2) if g else 0)
        o74_cloth(mb, lambda u, v: Vector((x0+(x1-x0)*u*w(v), -d+.055-.022*math.sin(u*n), zt-h*(1-v))), 60, 14, lambda u, v: tuple(q*(.82+.18*math.sin(u*n+1.2)) for q in hx(O74_COB if (u*9) % 1 < .42 else '#EFE6D2')), .003)
        for i in range(8):
            ring_rod(mb, (lerp(x0, x1, (i+.5)/8), -d+.055, zt+.008), .017, .003, BRASS, 10, 'x')
    for s in (-1, 1):                                                                                 # scaletta
        seg(mb, R, (.24+s*.17, -d-.24, 0), (.24+s*.17, -d-.055, 1.50), (.055, .045), O74_WOOD, .012)
    for i in range(5):
        z = .24+.27*i
        box(mb, R, (.24, -d-.24+.185*z/1.5, z), (.32, .075, .030), O74_SCRUB[i % 4], 0, bev=.008)
    # mensolina del grande, con la lampadina
    box(mb, R, (-L/2+.30, -.09, 1.94), (.42, .16, .028), O74_WOOD, 0, bev=.008)
    book(mb, R, -L/2+.24, -.09, 1.955, '#8A3E34', (.17, .12, .035), 8)
    conch(mb, R, -L/2+.40, -.09, 1.955, .42, 30)
    return mb


# ---------- angolo del piccolo, porta, legna
def p_o74_play(R):
    """Il gioco del piccolo: un essiccatoio in miniatura coi pesci di legno dipinti, copiato da quello grande; manca un pesce."""
    mb = MB()
    n = 7
    with o74_raw(mb):                                                                                 # tappeto tondo di corda, a giri blu e crema
        cl = lambda u, v: hx((O74_COB, '#E6DABC', O74_COBL, '#E6DABC', '#C4604A', '#E6DABC')[int(v*11.99) % 6])
        sheet(mb, lambda u, v: Vector((.72*v*math.cos(6.2832*u), .72*v*math.sin(6.2832*u), .006+.012*abs(math.sin(v*math.pi*12)))), 60, 36, PLASTER, lambda u, v: tuple(q*(.80+.2*abs(math.sin(v*math.pi*12)))*(.93+.07*math.sin(u*400)) for q in cl(u, v)), lambda u, v: (.42, .42), flip=True)
        sheet(mb, lambda u, v: Vector((.72*math.cos(6.2832*u), .72*math.sin(6.2832*u), .010*v)), 72, 1, PLASTER, lambda u, v: hx('#D9CBA8'), lambda u, v: (.42, .42))
    for s in (-1, 1):
        for q in (-1, 1):
            rod(mb, (s*.30, .20+q*.10, .015), (s*.29, .20-q*.015, .44), .011, '#B08A5E', .009, 9, W_PAINT[1])
        lash(mb, (s*.291, .20, .40), .020, (0, 0, 1), 4, .005, '#C4604A')
    rod(mb, (-.36, .20, .425), (.36, .20, .425), .010, '#B08A5E', n=9, reg=W_PAINT[1])
    for i, c in enumerate(('#2C55A0', None, '#D9A23A', '#4E8A7A', '#C4604A')):
        x = -.22+.11*i
        tube(mb, [(x, .20, .435), (x+.004, .195, .39), (x, .20, .355 if c else .345)], .003, col=ROPE, n=5, reg=PLASTER, k=2)
        if c:
            o74_fish(mb, R, x, .20, .27, .13, R.uniform(-30, 30), 'orata', 0, 90, toy=c)
        else:
            ring_rod(mb, (x, .20, .333), .011, .0025, IRONC, 10, 'x')
    with put(mb, -.33, -.18, .014, 35):                                                               # balenottera a rotelle
        soft(mb, (0, 0, .030), (.25, .11, .115), '#4A6C9C', 2.3, .02, 26, 14, W_PAINT[1])
        soft(mb, (.025, 0, .026), (.19, .098, .060), '#E8DCC0', 2.4, 0, 22, 9, W_PAINT[1])
        for s in (-1, 1):
            b41_prism(mb, [(-.115, s*.004, .085), (-.150, s*.004, .110), (-.185, s*.075, .150), (-.150, s*.062, .140)], [(-.115, s*.004, .097), (-.150, s*.004, .122), (-.185, s*.075, .160), (-.150, s*.062, .150)], '#4A6C9C')
            soft(mb, (.085, s*.045, .080), (.016, .012, .016), '#1E1C20', 2, 0, 8, 6)
            for x in (-.06, .07):
                turn_y_at(mb, (x, s*.052+.009, .028), .028, .018, '#C4604A')
        tube(mb, [(.12, 0, .06), (.21, .02, .012), (.29, -.03, .010), (.36, .04, .010)], .0045, col=ROPE, n=5, reg=PLASTER)
    prop(mb, 'toy', 'o74_barchetta', lambda m, Q: o74_toy_boat(m, Q), .28, -.20, .020, 200)
    prop(mb, 'ball', 'o74_galleggiante', lambda m, Q: (soft(m, (0, 0, 0), (.13, .13, .13), '#D8694A', 2, 0, 24, 16), ring_rod(m, (0, 0, .065), .0655, .005, '#EFE6D2', 28)), .02, -.40, .018, 0)
    return mb


def o74_toy_boat(m, Q):
    """Barchetta scavata nel legno, col suo carico: un pesciolino vero."""
    f = lambda u, v: Vector((.17*(v-.5)*2*.75, .048*math.sin(math.pi*v)**.6*math.cos(math.pi*u), .050-.045*math.sin(math.pi*u)**.7*math.sin(math.pi*v)**.4+.018*abs(2*v-1)**2))
    with o74_raw(m):
        for fl, c in ((True, O74_COB), (False, '#C49A68')):
            k = 1. if fl else .88
            sheet(m, lambda u, v: (lambda p: Vector((p.x*(1 if fl else .95), p.y*k, p.z+(0 if fl else .005))))(f(u, v)), 14, 20, W_PAINT[1], lambda u, v: hx(c), lambda u, v: (.2+.5*v, .2+.5*u), flip=fl)
    tube(m, [f(0, i/12)+Vector((0, 0, .002)) for i in range(13)]+[f(1, 1-i/12)+Vector((0, 0, .002)) for i in range(1, 13)], .0045, col='#EFE6D2', n=6, reg=W_PAINT[1], k=2)
    o74_fish(m, Q, 0, 0, .020, .13, 8, 'triglia')


def p_o74_oilskins(R, w=1.24):
    """Tre pioli a tre altezze per tre taglie: cerate gialle, cappelli da pioggia, stivali in fila sotto, sul graticcio che sgocciola."""
    mb = MB()
    z = 1.72
    for x, zz, s, c in ((-.40, z, 1., '#D29A2C'), (.06, z-.20, .82, '#DDAA3E'), (.44, z-.62, .52, '#C98A28')):
        box(mb, R, (x, -.016, zz+.02), (.30, .034, .13), O74_CREAM, 0, bev=.010)
        rod(mb, (x, -.02, zz+.02), (x, -.12, zz+.045), .014, O74_WOOD, .011, 9, W_PAINT[1])
        cloak(mb, R, x, zz+.02, .80*s, 1.02*s, c)
        with put(mb, x+.02, -.125, zz+.045, 0, 22, 0, .92*s+.08):                                       # cappello a falda larga dietro
            turn(mb, [(.175, -.030, .7), (.170, -.022, 1), (.105, .004, 1), (.095, .040, 1), (.070, .085, 1), (.0, .100, 1)], c, reg=PLASTER, n=26, sm=1)
            turn(mb, [(.174, -.032, .5), (.100, -.004, .5), (0, .010, .5)][::-1], tuple_hex(c, .7), reg=PLASTER, n=26)
    for i in range(6):                                                                                # graticcio
        box(mb, R, (0, -.10-.062*i, .045), (w, .045, .022), O74_SCRUB[i % 4], 0, bev=.006)
    for x in (-w/2+.10, 0, w/2-.10):
        box(mb, R, (x, -.255, .018), (.05, .37, .034), O74_WOOD, 1, bev=.006)
    for x, s, c, a, t in ((-.50, 1.10, '#3E4A46', 6, 1.2), (-.34, 1.10, '#3E4A46', -5, 1.2), (-.06, .95, '#5A4634', 8, 1.1), (.08, .95, '#5A4634', -4, 1.1)):
        boot(mb, R, x, -.20, .062, s, c, a, t)
    prop(mb, 'boots', 'o74_stivaletti', lambda m, Q: (boot(m, Q, -.055, 0, .012, .62, '#B4452F', 6, .85), boot(m, Q, .055, .01, .012, .62, '#B4452F', -14, .85)), .40, -.20, .057, 8)
    return mb


def p_o74_driftwood(R, w=.72, h=.92):
    """La legna di mare accanto al camino: rami sbiancati in una rastrelliera di ferro."""
    mb = MB()
    for s in (-1, 1):
        for y in (-.10, -.46):
            rod(mb, (s*w/2, y, 0), (s*w/2, y, h), .012, IRONC)
        tube(mb, [(s*w/2, -.10, h), (s*w/2, -.28, h+.07), (s*w/2, -.46, h)], .012, col=IRONC, n=7, reg=PLASTER)
        rod(mb, (s*w/2, -.10, .07), (s*w/2, -.46, .07), .010, IRONC)
    for y in (-.10, -.46):
        rod(mb, (-w/2, y, .07), (w/2, y, .07), .012, IRONC)
    z = .12
    while z < h-.10:
        r = R.uniform(.036, .055)
        k = int((w-.06)/(2.05*r))
        for i in range(k):
            x = lerp(-w/2+.03+r, w/2-.03-r, i/max(1, k-1))
            with tint(mb, R.choice(('#C2B29C', '#A8967E', '#B7A68E', '#94826C'))):
                log(mb, R, (x, -.03-R.uniform(0, .05), z+r*.4+R.uniform(-.01, .01)), (x+R.uniform(-.015, .015), -.52-R.uniform(0, .07), z+r*.4), r, r*.85, wob=.16)
        z += r*1.86
    return mb


def nr_quay_house(R):
    """La casa bassa della banchina: qui si mangia quello che e' appena salito dal molo. Il piccolo di casa ha gia' servito il suo pesce."""
    rm = Room('nr_quay_house')
    X, Y = O74_X, O74_Y
    F = o74_shell(rm, R)
    b = rm.g['Base']
    # camino di fronte alla porta, lastra di pietra davanti, legna a sinistra
    xh = 2.22
    on_wall(rm, F, 'WallBack', p_o74_hearth(R), xh, out=.03)
    for i in range(5):
        stone_box(b, R, (-X+xh-1.05+.525*i, Y-1.18, .006), (.515, .46, .050), R.choice(('#A89A8C', '#9A8C80', '#B4A696')), .018)
    rm.light('omni', (-X+xh-.44, Y-1.32, .72), '#FF8A3A', 2.5, 5.6, True)
    on_wall(rm, F, 'WallBack', p_o74_driftwood(R), .50, out=.04)
    o74_dryer(rm, R, -1.75, 1.28, 2.36, -.45)
    # finestra sul mare, panca-barchetta, tavola
    on_wall(rm, F, 'WallBack', p_o74_boat_bench(R), 6.20, out=.14)
    rm.put(p_o74_table(R), 1.90, 1.68, 0)
    for x, y, a in ((1.55, .92, 10), (2.35, .88, 40)):
        rm.put(p_stool(R, .19, .45, O74_WOOD, O74_COB), x, y, a)
    m = MB()                                                                                          # sgabello alto del piccolo, col gradino
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(m, (sx*.17, sy*.16, 0), (sx*.11, sy*.11, .60), .020, O74_COBL, .017, 10, W_PAINT[1])
    box(m, R, (0, .15, .26), (.32, .13, .028), O74_SCRUB[0], 0, bev=.008)
    turn(m, [(0, .585, .6), (.155, .590, .8), (.162, .605, 1), (.155, .625, 1), (0, .628, 1)], O74_SCRUB[1], reg=W_PAINT[1], n=26)
    rm.put(m, 3.42, 1.42, 70)
    # parete di sinistra: piattaia vicino al camino, acquaio sotto la finestra
    on_wall(rm, F, 'WallLeft', p_o74_dresser(R), 4.42, out=.07)
    on_wall(rm, F, 'WallLeft', p_o74_sink(R), 2.40, out=.07)
    m = MB()
    prop(m, 'bucket', 'o74_secchio', lambda q, Q: merge(q, o74_bucket(Q)), 0, 0, 0)
    on_wall(rm, F, 'WallLeft', m, 3.36, out=.34, solid=False)
    # ingresso: cerate e stivali, cassa del pescato, stuoia
    on_wall(rm, F, 'WallFront', p_o74_oilskins(R), 7.86, out=.07)
    on_wall(rm, F, 'WallFront', p_o74_ice_chest(R), 4.62, out=.17)
    m = MB()
    prop(m, 'bucket', 'o74_secchio', lambda q, Q: merge(q, o74_bucket(Q)), 0, 0, 0)
    on_wall(rm, F, 'WallFront', m, 4.62-.45, out=1.00, solid=False)
    rm.put(p_rope_mat(R, 1.05, .66), -2.15, -2.42, 0, .003, solid=False)
    # cuccette e gioco
    on_wall(rm, F, 'WallRight', p_o74_bunks(R), 2*Y-1.12, out=.05)
    rm.put(p_o74_play(R), 1.72, -1.30, -25, .004, solid=False)
    on_wall(rm, F, 'WallRight', p_sea_chest(R, 1.0, .48, .46), 2.62, out=.08)
    on_wall(rm, F, 'WallFront', p_swag(R, 1.75, .16, .34, 5), 3.22, 2.20, .14, False)
    on_wall(rm, F, 'WallRight', p_net_sack(R, .70, .13, 'cork'), 3.55, 2.02, .08, False)
    c = dict(base=O74_COB)
    port_lights(rm, R, ((1.90, 1.30, o74_z(1.30)-.12, .42), (.55, -1.55, o74_z(-1.55)-.12, .06), (-3.15, -.95, o74_z(-.95)-.12, .14)), 1.0, **c)
    return rm


def o74_bucket(R):
    """Secchio di doghe coi cerchi di rame e il manico di corda."""
    m = MB()
    n = 14
    turn(m, [(0, .012, .5), (.108, .012, .6), (.105, 0, .7), (.112, .02, .9), (.135, .235, 1), (.122, .236, .9), (.112, .16, .5), (0, .155, .5)], O74_SCRUB[2], reg=W_PAINT[1], n=28)
    for z, r in ((.045, .1165), (.185, .1315)):
        turn(m, [(r-.001, z-.012, .8), (r+.004, z-.010, 1), (r+.005, z+.010, 1), (r+.001, z+.013, .8)], COPPER, reg=PLASTER, n=28)
    turn(m, [(.114, .170, 1), (0, .171, 1)], '#7FB0BC', reg=PLASTER, n=20)
    tube(m, [(-.132, 0, .215), (-.105, .06, .30), (0, .10, .33), (.105, .06, .30), (.132, 0, .215)], .007, col=ROPE, n=7, reg=PLASTER)
    return m


ROOMS.update(nr_quay_house=nr_quay_house)
THEME_OF.update(nr_quay_house='d42_inn')
FEW.update(nr_quay_house=12)
