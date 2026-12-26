# Interni delle Strette, quartiere sottovento: la casa della costruttrice di aquiloni e segnavento (guscio esterno lee_tall, casa alta e stretta).
# Stanza alta a tetto aperto: aquiloni a mezz'aria, finestra del timpano su una pedana-cassettiera, ruota dei segnavento col mantice.
O76_X, O76_Y, O76_H, O76_ZR = 3.80, 3.10, 2.60, 4.90
O76_K = (O76_ZR-O76_H)/O76_X
O76_WIN = (.80, 1.70, 2.02)                                                                          # finestra del timpano: mezza larghezza, davanzale, altezza
O76_P = (-1.25, 1.15, 1.12, .80)                                                                      # pedana: x0, x1, profondita', altezza
O76_BUTTER, O76_WOOD, O76_DARK = '#E6C272', '#AE7E4A', '#855A38'
O76_PLANK = ('#BE9258', '#B2864E', '#C89E64', '#A87C48')
O76_ROOF = ('#CDA468', '#C0965A', '#D6B076', '#B68C52')
O76_TURQ, O76_DEEP, O76_CORAL, O76_CREAM, O76_GOLD, O76_CANE = '#2A9A96', '#1B5A64', '#D9522F', '#E8D6AC', '#DD9C30', '#CFA856'


def o76_zz(x):
    """Quota del sottotetto alla distanza x dal colmo."""
    return O76_ZR-O76_K*abs(x)


def o76_mix(a, b, t):
    """Mescola due tinte (esadecimali o terne)."""
    t = max(0., min(1., t))
    return tuple(lerp(p, q, t) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))


def o76_skin(mb, f, a, b, col, q=.003):
    """Carta o seta dipinta a due facce: col(u, v) da' il colore."""
    o = getattr(mb, 't', None)
    mb.t = None
    e = .01

    def N(u, v):
        u, v = min(u, 1-e), min(v, 1-e)
        n = (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v))
        return n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
    for fl in (False, True):
        sheet(mb, lambda u, v: f(u, v)+N(u, v)*(-q if fl else q), a, b, PLASTER, col, lambda u, v: (.3+.2*u, .3+.2*v), flip=fl)
    mb.t = o


def o76_cane(mb, a, b, r=.012, col=O76_CANE, r1=None):
    """Canna di bambu' coi nodi."""
    a, b = Vector(a), Vector(b)
    v = b-a
    L = v.length
    r1 = r1 or r*.8
    k = max(1, round(L/.33))
    P = [(0, 0, .7), (r, 0, .8)]
    for i in range(1, k):
        z, q = L*i/k, lerp(r, r1, i/k)
        P += [(q, z-.012, .98), (q*1.22, z-.004, .74), (q*1.22, z+.004, 1.08), (q, z+.012, 1.)]
    P += [(r1, L, 1), (0, L, .8)]
    o = mb.M.copy()
    mb.M = o @ Matrix.Translation(a) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    turn(mb, P, col, reg=PLASTER, n=8)
    mb.M = o


def o76_plate(mb, P, t, col, y=0.):
    """Sagoma piatta nel piano XZ, spessa t."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])) < 0:
        P = P[::-1]
    n = len(P)
    V = [(x, y-t/2, z) for x, z in P]+[(x, y+t/2, z) for x, z in P]
    with tint(mb, col):
        mb.add(V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))], [uv(PLASTER, .4+.3*p[0], .4+.3*p[2]) for p in V], [1.]*n+[.9]*n, smooth=False)
        for i in range(n):
            a, b = P[i], P[(i+1) % n]
            quad(mb, [(a[0], y-t/2, a[1]), (a[0], y+t/2, a[1]), (b[0], y+t/2, b[1]), (b[0], y-t/2, b[1])], PLASTER, .72)


O76_FISH = [(.50, .02), (.40, .12), (.22, .19), (.04, .20), (-.10, .27), (-.12, .16), (-.28, .07), (-.36, .06), (-.52, .20), (-.46, .02), (-.52, -.16), (-.36, -.03), (-.26, -.05), (-.06, -.14), (-.02, -.23), (.08, -.15), (.28, -.12), (.42, -.06)]
O76_GULL = [(.52, .10), (.42, .16), (.32, .13), (.20, .12), (.10, .30), (-.14, .46), (-.10, .28), (-.10, .12), (-.30, .06), (-.52, .10), (-.44, .02), (-.52, -.05), (-.26, -.04), (.04, -.08), (.28, -.02), (.40, .06)]
O76_BOAT = [(.50, .02), (.06, .02), (.06, .08), (.36, .10), (.05, .52), (.05, .58), (.01, .58), (.01, .08), (-.34, .10), (.0, .44), (-.02, .02), (-.46, .02), (-.34, -.14), (.36, -.14)]
O76_WHALE = [(.50, .02), (.46, .14), (.30, .21), (.06, .20), (-.16, .10), (-.32, .08), (-.40, .20), (-.56, .26), (-.50, .12), (-.58, -.02), (-.40, .0), (-.24, -.04), (-.02, -.10), (-.04, -.22), (.10, -.13), (.36, -.10)]


def o76_vane(mb, R, kind, x, y, z, rz=0, s=.42, col=O76_TURQ, stem=.20):
    """Segnavento di rame su un'asta: pesce, gabbiano, barca, balena."""
    P = {'fish': O76_FISH, 'gull': O76_GULL, 'boat': O76_BOAT, 'whale': O76_WHALE}[kind]
    with put(mb, x, y, z, rz):
        rod(mb, (0, 0, 0), (0, 0, stem), .010, BRASS)
        turn(mb, [(0, stem-.02, .7), (.018, stem-.012, 1), (.018, stem+.012, 1), (0, stem+.02, .9)], BRASS, reg=PLASTER, n=12)
        with put(mb, 0, 0, stem+.17*s):
            o76_plate(mb, [(a*s, b*s) for a, b in P], .012, col)
            if kind != 'boat':
                for q in (-1, 1):
                    turn_y_at(mb, (.34*s, q*.006, .065*s), .022*s, .006, O76_CREAM)
                    ring_rod(mb, (.02*s, q*.008, .03*s), .055*s, .004, tuple_hex(col, .7), 10, 'y')


def o76_bow(mb, p, w, col, a=0.):
    """Fiocco di carta annodato alla coda."""
    with put(mb, p[0], p[1], p[2], a):
        for s in (-1, 1):
            V = [(0, 0, 0), (s*w*.55, -w*.10, w*.28), (s*w*.62, w*.10, 0), (s*w*.50, -w*.06, -w*.26)]
            with tint(mb, col):
                both(mb, V, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], [uv(PLASTER, .4, .4)]*4, [.72, 1., .92, .86])
        soft(mb, (0, 0, -w*.08), (w*.18, w*.18, w*.17), tuple_hex(col, .85), 2, 0, 8, 5)


def o76_tail(mb, P, cols, w=.13, k=8):
    """Coda: filo coi fiocchi colorati e nastro finale."""
    P = [Vector(p) for p in P]
    tube(mb, P, .005, col='#E9DDBE', n=5, reg=PLASTER, k=4)
    L = [0.]
    for a, b in zip(P, P[1:]):
        L.append(L[-1]+(b-a).length)
    for i in range(k):
        d = L[-1]*(i+.8)/k
        j = next(q for q in range(1, len(L)) if L[q] >= d-1e-6)
        t = (d-L[j-1])/(L[j]-L[j-1])
        o76_bow(mb, P[j-1].lerp(P[j], t), w*(1-.35*i/k), cols[i % len(cols)], 47*i)


def o76_ribbon(mb, p, d, L, w, col, seed=0., drop=.25, stripe=None):
    """Nastro di seta che ondeggia: p attacco, d verso, L lunghezza."""
    p, d = Vector(p), Vector(d).normalized()
    s0 = d.cross(Vector((0, 0, 1)))
    s0 = s0.normalized() if s0.length > .05 else Vector((1, 0, 0))
    up = s0.cross(d).normalized()

    def f(u, v):
        a = .5*math.sin(seed+v*5.5)
        return p+d*L*v+up*(.050*math.sin(v*9+seed)*v)-Vector((0, 0, drop*v*v))+(s0*math.cos(a)+up*math.sin(a))*(u-.5)*w*(1-.35*v)
    o76_skin(mb, f, 3, max(12, round(L/.05)), lambda u, v: tuple(c*(.86+.18*math.sin(v*9+seed)) for c in hx(stripe if stripe and int(v*9) % 2 else col)), .002)


def o76_cord(mb, a, b, r=.0045, col='#EFE4C6'):
    """Filo di sospensione."""
    rod(mb, a, b, r, col, n=5)


# ---------- aquiloni grandi
def p_o76_ray(R, top):
    """La razza: due ali di seta turchese su stecche di canna, macchie chiare, orlo corallo, coda lunga. Muso verso +Y; top(x, y) = quota dei fili."""
    mb = MB()
    A = 1.16
    lead = lambda s: -.14+.74*math.cos(math.pi/2*min(1, abs(s)))**.9
    trail = lambda s: -.16-.56*(1-abs(s))**1.5
    Z = lambda s: .30*abs(s)**1.7-.02

    def f(u, v):
        s = 2*u-1
        return Vector((A*s, lerp(lead(s), trail(s), v), Z(s)+.022*abs(math.sin(math.pi*s*4))*math.sin(math.pi*v)))
    Q = random.Random(3)
    SP = [(e*Q.uniform(.10, .78), Q.uniform(.22, .84), Q.uniform(.026, .060)) for e in (-1, 1) for _ in range(15)]

    def col(u, v):
        s = 2*u-1
        p = f(u, v)
        c = o76_mix('#5CBFB2', O76_TURQ, abs(s)*1.5+.2*v)
        c = o76_mix(c, O76_DEEP, (abs(s)-.45)*1.3)
        c = o76_mix(O76_CREAM, c, (abs(s)*(1.4+1.6*v)-.10)*5)
        for a, b, r in SP:
            q = math.hypot(p.x-A*a, p.y-lerp(lead(a), trail(a), b))
            if q < r:
                c = o76_mix(O76_CREAM, c, (q/r)**4)
        if v < .055 or v > .95 or abs(s) > .965:
            c = hx(O76_CORAL)
        return tuple(k*(.90+.10*abs(math.cos(math.pi*s*4))) for k in c)
    o76_skin(mb, f, 104, 40, col)
    for v, e in ((0., -.010), (1., -.010)):
        tube(mb, [f(i/28, v)+Vector((0, 0, e)) for i in range(29)], .010, col=O76_CANE, n=6, reg=PLASTER, k=1)
    for s in (-.75, -.5, -.25, 0, .25, .5, .75):                                                      # stecche
        P = [f((s+1)/2, j/6)+Vector((0, 0, -.012)) for j in range(7)]
        tube(mb, P, .009 if s else .014, col=O76_CANE, n=6, reg=PLASTER, k=1)
    tube(mb, [f(.12+.76*i/16, .42)+Vector((0, 0, -.022)) for i in range(17)], .010, col=O76_CANE, n=6, reg=PLASTER, k=1)
    for s in (-1, 1):                                                                                 # corna del muso e occhi
        o76_skin(mb, lambda u, v: Vector((s*(.13+.05*math.sin(math.pi*v)+.07*(u-.5)*(1-v*.7)), .55+.24*v, -.03-.07*v)), 4, 10, lambda u, v: o76_mix(O76_TURQ, O76_CORAL, v*1.3-.3))
        soft(mb, (s*.235, .515, -.045), (.075, .075, .060), O76_CREAM, 2, 0, 14, 9)
        soft(mb, (s*.250, .530, -.054), (.045, .045, .040), '#22343A', 2, 0, 12, 8)
    P = [(0, -.70, -.02), (.05, -1.00, -.10), (-.06, -1.35, -.16), (.06, -1.75, -.30), (-.02, -2.05, -.56), (.03, -2.20, -.90)]
    o76_tail(mb, P, (O76_CORAL, O76_CREAM, O76_GOLD, O76_TURQ), .17, 9)
    for s in (-1, 1):
        o76_ribbon(mb, (s*.16, -.60, -.02), (s*.10, -1, -.12), 1.05, .075, O76_CORAL, 1.2+s, .30, O76_CREAM)
    for x, y in ((-.72, .10), (.72, .10), (0, .38), (0, -.46)):
        p = f((x/A+1)/2, .30 if x else (.12 if y > 0 else .72))
        o76_cord(mb, p, (p.x*.55, p.y*.55, top))
        soft(mb, (p.x, p.y, p.z-.004), (.030, .030, .020), BRASS, 2, 0, 8, 5)
    return mb


def p_o76_fish(R, top):
    """Il pesce a manica: corpo di seta gonfia su cerchi di canna, scaglie dipinte, bocca aperta al vento, coda a nastri. Muso verso +Y."""
    mb = MB()
    L = 1.75
    K = ((0, .165), (.08, .215), (.25, .262), (.42, .245), (.62, .170), (.82, .085), (1, .060))

    def rad(t):
        for (a, p), (b, q) in zip(K, K[1:]):
            if t <= b:
                w = (t-a)/(b-a)
                return lerp(p, q, w*w*(3-2*w))
        return K[-1][1]
    axis = lambda t: Vector((.09*math.sin(t*4.2), L*(.5-t), .05*math.sin(t*3.)))

    def f(u, v):
        a = 6.2832*u
        r = rad(v)*(1+.018*math.cos(math.pi*v*14))
        return axis(v)+Vector((-.66*r*math.sin(a), 0, -1.12*r*math.cos(a)))

    def col(u, v):
        h = .5-.5*math.cos(6.2832*u)                                                                  # 0 ventre, 1 dorso
        c = o76_mix(O76_CREAM, O76_CORAL, (h-.22)*3.2)
        c = o76_mix(c, '#B23E34', (h-.80)*4)
        if v < .20:
            c = o76_mix(c, O76_GOLD, .55)
            if v > .175:
                c = hx(O76_DEEP)
            if v < .035:
                c = hx(O76_TURQ)
        elif v < .84:
            g = (v-.20)/.0535
            r = int(g)
            w = (u*14+.5*(r % 2)) % 1-.5
            e = (g % 1)-math.sqrt(max(0, 1-4*w*w))*.95
            if e > -.22:
                c = o76_mix(c, O76_CREAM if h > .45 else O76_GOLD, .75)
            if e > .05:
                c = o76_mix(c, '#8E2F2C', .45)
        return c
    o76_skin(mb, f, 56, 84, col, .004)
    for t, r in ((0, .014), (.25, .008), (.62, .008)):                                                 # cerchi di canna
        tube(mb, [axis(t)+Vector((-.66*(rad(t)+.004)*math.sin(6.2832*i/24), 0, -1.12*(rad(t)+.004)*math.cos(6.2832*i/24))) for i in range(25)], r, col=O76_CANE, n=6, reg=PLASTER, k=1)
    for s in (-1, 1):                                                                                 # occhi e pinne
        x = s*.66*rad(.11)
        with put(mb, x+s*.006, L*.39, .055, 90):
            turn_y_at(mb, (0, 0, 0), .074, .014, O76_CREAM)
            turn_y_at(mb, (0, 0, 0), .058, .024, O76_TURQ)
            turn_y_at(mb, (0, 0, 0), .034, .034, '#20323A')
        o76_skin(mb, lambda u, v: axis(.34)+Vector((s*(.15+.34*v), -.16*v+(u-.5)*(.13+.20*v), -.08-.13*v-.02*math.sin(u*12))), 12, 9, lambda u, v: o76_mix(O76_CORAL, O76_GOLD, v if int(u*7) % 2 else v*.3))
        tube(mb, [axis(.34)+Vector((s*.15, .06, -.08)), axis(.34)+Vector((s*.49, 0, -.21))], .006, col=O76_CANE, n=5, reg=PLASTER, k=2)
    fin = lambda u, v: axis(lerp(.20, .66, u))+Vector((0, -.12*v, 1.12*rad(lerp(.20, .66, u))-.01+v*(.20*math.sin(math.pi*min(1, u*1.05+.08))**.7)))
    o76_skin(mb, fin, 26, 7, lambda u, v: o76_mix(O76_TURQ, O76_DEEP, .8 if int(u*13) % 2 else v*.4))
    for s in (-1, 1):                                                                                 # coda biforcuta
        o76_skin(mb, lambda u, v: axis(1)+Vector((.03*math.sin(v*6), -.46*v-.10*v*u, s*(.055*u+v*(.07+.31*u)))), 10, 12, lambda u, v: o76_mix(O76_CORAL, O76_GOLD if int(u*6) % 2 else O76_CORAL, v*1.4))
        for u, c in ((.35, O76_TURQ), (.95, O76_CREAM)):
            o76_ribbon(mb, axis(1)+Vector((0, -.44, s*(.06+.36*u))), (.05*s, -1, -.10), .95-.25*u, .060, c, s*1.4+u, .42)
    for t in (.02, .25, .62):
        p = axis(t)+Vector((0, 0, 1.12*rad(t)))
        o76_cord(mb, p, (axis(.3).x, lerp(L*.2, p.y, .35), top))
    return mb


def p_o76_gull(R, top):
    """Il gabbiano: ali di carta crema a penne separate, punte blu, corpo a lanterna di canna. Becco verso +Y."""
    mb = MB()
    A = 1.10
    lead = lambda a: .13+.24*math.sin(math.pi*min(1, a*1.12))-.46*a**2.2
    chord = lambda a: .40*(1-a)**.55*(1-.20*a)+.05
    Z = lambda a: .27*math.sin(math.pi*min(1, a*1.05)*.78)

    def f(u, v):
        s = 2*u-1
        a = abs(s)
        w = .055*abs(math.sin(math.pi*a*9))*(v > .72)*(v-.72)/.28
        return Vector((A*s, lead(a)-chord(a)*v+w, Z(a)-.035*v*v+.012*math.sin(math.pi*v)))

    def col(u, v):
        a = abs(2*u-1)
        c = o76_mix('#EFE3C6', '#8FB2BE', (v-.35)*.9+.4*(a-.5))
        if v > .46 and (a*9) % 1 < .12:
            c = o76_mix(c, '#5F8796', .8)
        c = o76_mix(c, '#2F5E78', (a-.80)*9)
        if v < .05:
            c = hx(O76_GOLD)
        return c
    o76_skin(mb, f, 112, 24, col)
    for v, r in ((0., .010), (.55, .007)):
        tube(mb, [f(i/30, v)+Vector((0, 0, -.011)) for i in range(31)], r, col=O76_CANE, n=6, reg=PLASTER, k=1)
    for a in (-.8, -.5, -.22, .22, .5, .8):
        tube(mb, [f((a+1)/2, j/4)+Vector((0, 0, -.013)) for j in range(5)], .007, col=O76_CANE, n=5, reg=PLASTER, k=1)
    with put(mb, 0, 0, 0, 0, -90):                                                                    # corpo: asse locale Z verso il becco
        P = [(.030, -.60, .8), (.060, -.50, 1), (.115, -.22, 1), (.130, 0, 1), (.105, .20, 1), (.082, .30, 1), (.092, .40, 1), (.070, .48, 1), (.030, .53, .9)]
        with stretch(mb, 1., .86):
            turn(mb, P, '#F8EFDC', reg=PLASTER, n=22, sm=2)
            for r, z in ((.118, -.22), (.133, 0), (.107, .20)):
                ring_rod(mb, (0, 0, z), r, .005, O76_CANE, 22)
        turn(mb, [(.034, .51, .9), (.026, .58, 1), (.012, .66, 1), (0, .68, .9)], O76_CORAL, reg=PLASTER, n=12)
    for s in (-1, 1):
        soft(mb, (s*.078, .405, .012), (.026, .034, .034), '#22343A', 2, 0, 10, 7)
    tl = lambda u, v: Vector(((u-.5)*(.07+.42*v), -.54-.30*v+.05*abs(math.sin(u*9.4))*v, .01+.03*math.cos((u-.5)*3)))
    o76_skin(mb, tl, 18, 8, lambda u, v: o76_mix('#FBF4E2', O76_TURQ, (v-.55)*3))
    for q in (-.12, 0, .12):
        o76_ribbon(mb, (q, -.80, 0), (q*.6, -1, -.10), .60+.25*(q == 0), .055, (O76_TURQ, O76_CORAL, O76_GOLD)[round((q+.12)/.12)], q*20, .45)
    for x, y in ((-.60, 0), (.60, 0), (0, .30), (0, -.35)):
        p = f((x/A+1)/2, .2) if x else Vector((0, y, .10))
        o76_cord(mb, p, (p.x*.35, p.y*.5, top))
    return mb


def p_o76_swallows(R):
    """Giostra di rondini di carta sopra il letto: due bacchette in equilibrio, cinque rondini, appesa in z = 0."""
    mb = MB()
    o76_cord(mb, (0, 0, 0), (0, 0, -.42))
    o76_cane(mb, (-.40, 0, -.44), (.40, 0, -.40), .008)
    o76_cane(mb, (-.40, -.24, -.66), (-.40, .26, -.62), .007)
    o76_cord(mb, (-.40, 0, -.44), (-.40, 0, -.64))
    for i, (x, y, z, d) in enumerate(((-.40, -.24, -.66, .22), (-.40, .25, -.62, .34), (0, 0, -.42, .46), (.24, 0, -.41, .26), (.40, 0, -.40, .40))):
        o76_cord(mb, (x, y, z), (x, y, z-d), .003)
        with put(mb, x, y, z-d, 70*i, 14, 8-5*i):
            c = (O76_TURQ, O76_CORAL, O76_DEEP, O76_GOLD, O76_TURQ)[i]
            for s in (-1, 1):
                V = [(0, .10, 0), (0, -.06, 0), (s*.17, -.05, .055), (s*.09, .035, .035)]
                with tint(mb, c):
                    both(mb, V, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [uv(PLASTER, .4, .4)]*4, [1, .8, .95, 1])
                V = [(0, -.05, 0), (s*.015, -.09, 0), (s*.055, -.17, .01), (s*.012, -.12, 0)]
                with tint(mb, c):
                    both(mb, V, [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [1, .8, .9, 1])
            soft(mb, (0, .02, -.018), (.036, .17, .034), O76_CREAM, 2, 0, 10, 6)
    return mb


# ---------- guscio
def o76_diorama(m, W, H):
    """Fuori dalla finestra del timpano: tetti del quartiere sottovento, falesie, lo stretto, cielo; un aquilone in volo."""
    WINDOWS.append((m.M.copy(), W, H))
    o = getattr(m, 'sky', False)
    m.sky = True
    z0 = .62
    Q = uv(PLASTER, .4, .4)
    rho = lambda z: 1. if z < z0 else math.sqrt(max(0, 1-((z-z0)/2.55)**2))

    def f(u, v, k=1.):
        a = math.pi*(1-u)
        z = lerp(-1.65, 3.12, v)
        return Vector((2.9*k*rho(z)*math.cos(a), .06+3.35*k*rho(z)*math.sin(a), z))

    def col(u, v):
        z = lerp(-1.65, 3.12, v)
        if z > z0:
            t = (z-z0)/2.5
            c = o76_mix(o76_mix('#FBE6C0', '#9CCFE0', t*3.2), '#4E9CD2', t*1.5-.35)
            k = n3((u*6, z*2.6, 2), 1.)+.5*n3((u*15, z*6, 5), 1.)
            return o76_mix(c, '#FFF8EA', (k-.10)*3.*(t > .03))
        d = (z0-z)/2.2
        c = o76_mix('#A6D8DA', '#237F98', d*2.2)
        c = tuple(q*(1+.26*n3((u*9/(d+.2), z*40/(d+.3), 1), 1.)) for q in c)
        return o76_mix(c, '#FFFFFF', .6) if n3((u*40, z*70, 9), 1.) > .38 else c
    try:
        with glow(m, '#FFFFFF'):
            m.t = None
            sheet(m, f, 96, 84, PLASTER, col, lambda u, v: (.4, .4), smooth=False)
            for k, u0, u1, ht, a, b, c in ((.95, -.02, .36, .62, '#A6C6C6', '#8FB2AC', '#9DBB92'), (.92, .70, 1.02, .46, '#B4CCC8', '#9CBAB0', '#A8C096')):
                top = lambda u: z0-.10+ht*max(.03, 1-(u if u0 < 0 else 1-u)**2)*(1+.30*n3((u*7, ht, 1), 1.))

                def g(u, v):
                    q = math.pi*(1-lerp(u0, u1, u))
                    return Vector((2.9*k*math.cos(q), .06+3.35*k*math.sin(q), lerp(z0-.14, top(u), v)))
                sheet(m, g, 50, 8, PLASTER, lambda u, v: o76_mix(a, b, v) if v < .85 else hx(c), lambda u, v: (.4, .4), smooth=False)
            for x, y, w, L, zb, c, r in ((-1.15, 1.75, .80, .8, .02, '#E9B7A4', '#58718C'), (.95, 1.95, .90, .9, .10, '#F0DCA6', '#4F9A94'), (-.20, 2.45, .74, .7, .08, '#EFE3CC', '#C46A4C'), (.30, 1.35, .86, .8, -.42, '#E6A890', '#5E7894'), (-1.75, 2.30, .62, .6, .22, '#EBD9A8', '#B95F48'), (1.70, 1.45, .8, .7, -.20, '#EFE3CC', '#56708C')):
                h = .26
                sh = lambda q, k_: tuple(t*k_ for t in hx(q))
                m.add([(x-w/2, y, zb-1.2), (x+w/2, y, zb-1.2), (x+w/2, y, zb), (x, y, zb+h), (x-w/2, y, zb)], [(0, 1, 2, 3, 4)], [Q]*5, [sh(c, .9)]*5, smooth=False)
                e = .05
                for s in (-1, 1):
                    V = [(x, y-e, zb+h+.03), (x+s*(w/2+.05), y-e, zb-.03), (x+s*(w/2+.05), y+L, zb-.03), (x, y+L, zb+h+.03)]
                    m.add(V if s > 0 else V[::-1], [(0, 1, 2, 3)], [Q]*4, [sh(r, 1.05 if s > 0 else .82)]*4, smooth=False)
                for q in (-.22, .22):
                    m.add([(x+q*w-.05, y-.01, zb-.24), (x+q*w+.05, y-.01, zb-.24), (x+q*w+.05, y-.01, zb-.08), (x+q*w-.05, y-.01, zb-.08)], [(0, 1, 2, 3)], [Q]*4, [hx('#FFD98A' if q > 0 else '#4E6A78')]*4, smooth=False)
            kx, ky, kz, s = .42, 2.25, 1.92, .30                                                      # l'aquilone in volo
            c, P = (kx, ky-.03, kz+.06), [(kx+.02, ky, kz+s), (kx+s*.66, ky, kz+.10), (kx-.03, ky, kz-s*1.05), (kx-s*.66, ky, kz+.02)]
            for i in range(4):
                m.add([c, P[(i+1) % 4], P[i]], [(0, 1, 2)], [Q]*3, [hx((O76_CORAL, O76_CREAM)[i % 2])]*3, smooth=False)
    finally:
        m.sky = o
    T = [(P[2][0], ky, P[2][2])]+[(P[2][0]+.09*math.sin(i*1.5)+.05*i, ky, P[2][2]-.11*i) for i in range(1, 7)]
    tube(m, T, .006, col='#F4E8CC', n=4, reg=PLASTER, k=2)
    for i, p in enumerate(T[1:]):
        o76_bow(m, p, .10, (O76_TURQ, O76_GOLD, O76_CORAL)[i % 3], 20)
    return c


def o76_gable(m, R, y, sg, col, hole=None):
    """Timpano d'intonaco sopra la trave, con l'apertura della finestra; sg = 1 dietro, -1 davanti."""
    X, h = O76_X, O76_H
    S = [(-X, X, h)] if not hole else [(-X, -hole[0], h), (-hole[0], hole[0], hole[1]), (hole[0], X, h)]
    for a, b, z in S:
        f = lambda u, v: (lambda x: Vector((x, y-sg*.02*n3((x, v*2, sg), 1.4), lerp(z-.02, max(z, o76_zz(x)+.04), v))))(lerp(a, b, u))
        with tint(m, col):
            sheet(m, f, max(4, round((b-a)/.22)), 8, PLASTER, lambda u, v: lerp(.98, .88, v), lambda u, v: (tri_wave((lerp(a, b, u)+4)/4), tri_wave(.3+v*.8)), flip=sg < 0)
    for s in (-1, 1):
        seg(m, R, (s*X*.99, y-sg*.05, h+.02), (0, y-sg*.05, O76_ZR-.07), (.14, .16), O76_WOOD)


def o76_roof(rm, R):
    """Tetto aperto a due falde: tavole chiare, puntoni, due capriate curve senza catene, cosi' il vuoto resta agli aquiloni."""
    X, Y, h, zr = O76_X, O76_Y, O76_H, O76_ZR
    an = math.atan(O76_K)
    S = (X+.20)/math.cos(an)
    for sg, g in ((-1, 'WallLeft'), (1, 'Ceiling')):
        m = rm.g[g]
        n = 19
        for i in range(n):
            x = sg*(i+.5)*(X+.20)/n
            cuts = [-Y-.1]+sorted(R.uniform(-1.9, 1.9)+q for q in (-.6, .6))+[Y+.1]
            for a, b in zip(cuts, cuts[1:]):
                if b-a > .25:
                    box(m, R, (x, (a+b)/2, o76_zz(x)+.045), (S/n+.022, b-a-.006, .030), R.choice(O76_ROOF), 1, Matrix.Rotation(sg*(an+.05), 4, 'Y'), .007)
        with tint(m, '#6E4E34'):
            V = [(0, -Y-.1, zr+.085), (sg*(X+.2), -Y-.1, o76_zz(X+.2)+.085), (sg*(X+.2), Y+.1, o76_zz(X+.2)+.085), (0, Y+.1, zr+.085)]
            quad(m, V if sg < 0 else V[::-1], PLASTER, .6)
        for i in range(7):
            y = lerp(-Y+.45, Y-.45, i/6)
            seg(m, R, (sg*(X-.02), y, o76_zz(X)-.045), (0, y, zr-.045), (.085, .10), O76_WOOD, .014)
        for x in (1.35, 2.65):
            pole(m, R, (sg*x, -Y, o76_zz(x)-.14), (sg*x, Y, o76_zz(x)-.14), .055, O76_DARK, .08)
        for y in (-1.10, 1.15):                                                                       # mezza capriata curva
            curve_seg(m, R, (sg*(X-.10), y, 1.55), (sg*(X-.22), y, 3.02), (sg*1.05, y, 4.02), (.15, .16), O76_WOOD, 9)
            seg(m, R, (sg*(X-.05), y, h+.0), (sg*.05, y, zr-.17), (.14, .13), O76_WOOD)
    m = rm.g['Ceiling']
    pole(m, R, (0, -Y, zr-.16), (0, Y, zr-.16), .085, O76_DARK, .08)
    for y in (-1.10, 1.15):
        box(m, R, (0, y, 4.05), (2.50, .13, .16), O76_WOOD, 0, bev=.025)
        lash(m, (0, y, 4.05), .115, (1, 0, 0), 4, .012)


def o76_band(m, R, w, gaps):
    """Fascia dipinta: filo corallo con piccoli aquiloni a rombo."""
    z = 1.02
    n = round(w/.30)
    for i in range(n):
        x = w*(i+.5)/n
        if any(a < x < b for a, b in gaps):
            continue
        for q in (-1, 1):
            c = hx((O76_TURQ, O76_CORAL)[i % 2])
            V = [(x, -.034, z+.075), (x+q*.045, -.034, z+.015), (x, -.034, z-.075)]
            m.add(V if q < 0 else V[::-1], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(k*(1 if q < 0 else .86) for k in c)]*3, smooth=False)


def o76_shell(rm, R, doors, wins):
    """Guscio: usa vale_room per pavimento, porta e finestre, con pareti, timpani e tetto propri."""
    X, Y, h = O76_X, O76_Y, O76_H
    a, sill, Hw = O76_WIN
    G = globals()
    old = G['vale_plaster'], G['view'], G['beams_ceiling']

    def skin(m, R, w, h_, col, wd, n, foot, dado, brace=True):
        g = next(q for q in rm.g if rm.g[q] is m)
        with tint(m, col):
            if g == 'WallBack':
                plaster_wall(m, R, X-a, h_, 0, foot=.84, st=.22)
                with put(m, X-a, 0, 0):
                    plaster_wall(m, R, 2*a, sill, 0, foot=.84, st=.22)
                with put(m, X+a, 0, 0):
                    plaster_wall(m, R, X-a, h_, 0, foot=.84, st=.22)
            else:
                plaster_wall(m, R, w, h_, 0, foot=.84, st=.22)
        gaps = [(d[1]-.80, d[1]+.80) for d in doors if d[0] == g]+[(1.03*0+q[1]-.65, q[1]+.65) for q in wins if q[0] == g and q[2] < 1.15]
        o76_band(m, R, w, gaps)
        if g != 'WallBack':
            frame_in(m, R, w, h_, 0, n, wd, .14, False)
            return
        for t in (.07, X-a-.10, X+a+.10, w-.07):
            box(m, R, (t, -.03, h_/2), (.14, .16, h_), wd, 2, bev=.02)
        for t0, t1 in ((0, X-a), (X+a, w)):
            box(m, R, ((t0+t1)/2, -.04, h_-.08), (t1-t0, .20, .17), wd, 0, bev=.025)
        box(m, R, (w/2, -.03, .06), (w, .13, .12), wd, 0, bev=.018)
        o76_kite_window(rm, m, R, X)
    try:
        G['vale_plaster'], G['view'], G['beams_ceiling'] = skin, sea_pane, lambda rm_, *q, **k: o76_roof(rm_, R)
        F = vale_room(rm, R, X, Y, h, doors, wins, O76_WOOD, {'*': O76_BUTTER}, n=3, dado=0, floor='y', fcol=O76_PLANK, zr=O76_ZR, ext='#B7A48E')
    finally:
        G['vale_plaster'], G['view'], G['beams_ceiling'] = old
    o76_gable(rm.g['WallBack'], R, Y, 1, O76_BUTTER, (a, sill+Hw))
    m = rm.g['WallFront']
    o76_gable(m, R, -Y, -1, O76_BUTTER)
    with put(m, 0, -Y, 0, 180):
        round_window_in(m, R, 3.62, .34, O76_TURQ)
    rm.info['sky'] = 1.7
    return F


def o76_kite_window(rm, m, R, t):
    """La finestra del timpano: telaio spesso, ante turchesi aperte, davanzale largo col rocchetto del filo."""
    a, z, H = O76_WIN
    with put(m, t, 0, z):
        with put(m, 0, .14, 0):
            c = o76_diorama(m, 2*a, H)
        for s in (-1, 1):
            box(m, R, (s*(a+.06), -.02, H/2), (.13, .34, H+.10), O76_WOOD, 2, bev=.025)
            curve_seg(m, R, (s*a, -.05, H-.36), (s*(a-.06), -.05, H-.08), (s*(a-.36), -.05, H-.02), (.08, .08), O76_WOOD, 5)
            with put(m, s*(a+.13), -.17, 0, s*7):                                                     # ante spalancate contro il muro
                for i in range(4):
                    box(m, R, (s*.70*(i+.5)/4, 0, H/2), (.70/4-.006, .035, H-.08), tuple_hex(O76_TURQ, R.uniform(.88, 1.06)), 2, bev=.008)
                for zz in (.28, H-.28):
                    box(m, R, (s*.35, -.032, zz), (.64, .030, .11), tuple_hex(O76_TURQ, .78), 0, bev=.008)
                    box(m, R, (s*.14, -.052, zz), (.30, .012, .035), IRONC, 0, bev=.004)
                seg(m, R, (s*.10, -.030, .36), (s*.62, -.030, H-.36), (.09, .026), tuple_hex(O76_TURQ, .78), .008)
        box(m, R, (0, -.02, H+.06), (2*a+.36, .36, .15), O76_WOOD, 0, bev=.03)
        box(m, R, (0, -.10, -.045), (2*a+.34, .54, .09), O76_PLANK[2], 0, bev=.022)
        for s in (-1, 1):
            curve_seg(m, R, (s*.62, -.05, -.42), (s*.62, -.12, -.20), (s*.62, -.30, -.09), (.07, .07), O76_WOOD, 4)
        with put(m, .16, -.17, 0):
            o76_reel(m, R)
        o76_cord(m, (.16, -.09, .285), (.16, .02, .46), .0035)                                        # filo: rocchetto, anello, aquilone
        rod(m, (.16, .02, 0), (.16, .02, .44), .012, BRASS)
        ring_rod(m, (.16, .02, .465), .026, .006, BRASS, 14, 'y')
        P = [Vector((.16, .02, .465)).lerp(Vector((c[0], c[1]+.14, c[2])), i/8)-Vector((0, 0, .20*math.sin(math.pi*i/8))) for i in range(9)]
        tube(m, P, .0035, col='#F8F0DA', n=4, reg=PLASTER, k=1)


def o76_reel(m, R):
    """Rocchetto grande del filo, fissato al davanzale con due morsetti: fianchi di legno, tamburo pieno, manovella, piolo di fermo."""
    box(m, R, (0, 0, .018), (.44, .22, .036), O76_DARK, 0, bev=.010)
    for s in (-1, 1):
        o76 = [(-.075, .03), (.075, .03), (.045, .24), (.0, .275), (-.045, .24)]
        with put(m, s*.185, 0, 0, 90):
            o76_plate(m, o76, .028, O76_WOOD)
        box(m, R, (s*.185, -.125, -.03), (.05, .05, .15), IRONC, 2, bev=.010)
        rod(m, (s*.185, -.125, -.13), (s*.185, -.125, -.10), .024, BRASS)
    with put(m, 0, 0, .205, 0, 0, 90):
        turn(m, [(0, -.165, .7), (.105, -.165, .9), (.112, -.155, 1), (.105, -.142, .9), (.040, -.140, .7)], O76_PLANK[0], reg=W_PAINT[1], n=26)
        turn(m, [(.040, .140, .7), (.105, .142, .9), (.112, .155, 1), (.105, .165, .9), (0, .165, .7)], O76_PLANK[0], reg=W_PAINT[1], n=26)
        turn(m, [(.060, -.14, .7)]+[((.082 if j % 2 else .078), lerp(-.138, .138, j/22), 1 if j % 2 else .80) for j in range(23)]+[(.060, .14, .7)], '#F3E6C4', reg=PLASTER, n=24)
    rod(m, (.20, 0, .205), (.255, 0, .205), .014, BRASS)
    seg(m, R, (.25, 0, .205), (.25, -.10, .26), (.026, .014), BRASS, .004)
    rod(m, (.25, -.10, .26), (.33, -.10, .26), .017, O76_CORAL)
    rod(m, (-.20, -.045, .27), (-.20, .02, .16), .009, O76_CORAL)


# ---------- la pedana delle carte
def p_o76_dais(R):
    """Pedana sotto la finestra: il fronte e' una cassettiera di carte colorate, tre gradini di lato, ringhiera di corda."""
    mb = MB()
    x0, x1, D, H = O76_P
    n = 11
    for i in range(n):
        box(mb, R, (lerp(x0, x1, (i+.5)/n), -D/2, H-.025), ((x1-x0)/n-.005, D+.05, .05), R.choice(O76_PLANK), 1, bev=.010)
    F = -D+.03
    W = x1-x0
    box(mb, R, ((x0+x1)/2, F+.05, H/2-.02), (W-.04, .03, H-.08), '#6E4E34', 0, bev=.004)
    for x in (x0+.03, x1-.03):
        box(mb, R, (x, -D/2, H/2-.025), (.06, D, H-.05), O76_WOOD, 1, bev=.014)
    C_, K = 5, 4
    cw, ch = (W-.12)/C_, (H-.14)/K
    pal = (O76_CORAL, O76_TURQ, O76_GOLD, O76_CREAM, '#5E8FB4', '#C9545E', '#8FBF9A', '#E89A6A', '#9A7FB0', '#F2D9A0')
    for i in range(C_+1):
        box(mb, R, (x0+.06+cw*i, F+.015, H/2-.02), (.030, .06, H-.08), O76_WOOD, 2, bev=.006)
    for j in range(K+1):
        box(mb, R, ((x0+x1)/2, F+.010, .05+ch*j), (W-.08, .05, .024), O76_WOOD, 0, bev=.006)
    out = {(1, 2): .24, (3, 3): .17, (3, 1): .09, (0, 0): .06}
    for i in range(C_):
        for j in range(K):
            x, z = x0+.06+cw*(i+.5), .05+ch*(j+.5)
            o = out.get((i, j), R.uniform(0, .012))
            c = pal[(i*3+j*7) % 10]
            box(mb, R, (x, F-.022-o, z), (cw-.044, .026, ch-.036), O76_PLANK[(i+j) % 4], 0, bev=.008)
            box(mb, R, (x-cw*.23, F-.037-o, z), (.105, .006, .060), c, 0, bev=.002)                   # campione di carta sul fronte
            for s in (-1, 1):
                rod(mb, (x+cw*.16+s*.035, F-.034-o, z), (x+cw*.16+s*.035, F-.060-o, z), .006, BRASS, n=6)
            rod(mb, (x+cw*.16-.045, F-.060-o, z), (x+cw*.16+.045, F-.060-o, z), .007, BRASS, n=7)
            if o > .05:
                for s in (-1, 1):
                    box(mb, R, (x+s*(cw/2-.032), F-o/2, z-.01), (.014, o+.04, ch-.055), O76_PLANK[1], 1, bev=.003)
                box(mb, R, (x, F-o/2, z-ch/2+.03), (cw-.06, o+.04, .012), O76_PLANK[1], 1, bev=.003)
                for q in range(6):                                                                    # fogli nel cassetto, uno che spunta
                    box(mb, R, (x+R.uniform(-.008, .008), F-o/2+.01, z-ch/2+.044+.013*q), (cw-.085, o-.005, .010), pal[(i*3+j*7+(q//3)*3) % 10], 0, Matrix.Rotation(R.uniform(-.02, .02), 4, 'Z'), .002)
                if o > .2:
                    with put(mb, x+.02, F-o+.02, z+ch/2-.04):
                        o76_skin(mb, lambda u, v: Vector(((u-.5)*.30, .16-.26*v-.03*math.sin(3*v), .015+.05*math.sin(math.pi*v)-.13*max(0, v-.55)*2.0)), 10, 14, lambda u, v: hx(c))
    for i in range(3):                                                                                # gradini
        a, h = x1+.30*i, H-.20*(i+1)
        box(mb, R, (a+.15, -D/2, h-.025), (.33, D-.06, .05), O76_PLANK[i], 1, bev=.014)
        for y in (-.05, -D+.05):
            box(mb, R, (a+.15, y, (h-.05)/2), (.29, .045, h-.05), O76_WOOD, 0, bev=.010)
        box(mb, R, (a+.285, -D/2, h/2-.02), (.024, D-.14, max(.05, h-.06)), O76_ROOF[1], 1, bev=.006)
    Z = []                                                                                            # ringhiera
    for x in (x0+.05, (x0+x1)/2, x1-.05):
        turn(mb, [(.030, H, .7), (.036, H+.03, 1), (.024, H+.10, .9), (.024, H+.66, 1), (.034, H+.70, 1), (.022, H+.73, .8), (.042, H+.78, 1), (0, H+.82, 1)], O76_WOOD, (x, -D+.05, 0), W_PAINT[1], 14)
        Z.append((x, -D+.05))
    for z in (.34, .64):
        P = []
        for (a, y), (b, _) in zip(Z, Z[1:]):
            P += [(lerp(a, b, t), y-.026, H+z-.10*math.sin(math.pi*t)) for t in (0, .25, .5, .75)]
        P.append((Z[-1][0], Z[-1][1]-.026, H+z))
        tube(mb, P, .011, col=ROPE, n=7, reg=PLASTER, k=2)
        for x, y in Z:
            lash(mb, (x, y, H+z), .034, (0, 0, 1), 3, .008)
    return mb


# ---------- i pezzi della bottega
def o76_frame(mb, R, s=1.):
    """Scheletro di canna di un pesce piatto, in costruzione: contorno, spina, stecche legate."""
    P = [(.52, 0), (.36, .15), (.10, .20), (-.18, .12), (-.34, .04), (-.52, .19), (-.46, 0), (-.52, -.19), (-.34, -.04), (-.18, -.12), (.10, -.20), (.36, -.15)]
    P = [(a*s, b*s, .012) for a, b in P]
    tube(mb, P[:5]+[P[4]], .007, col=O76_CANE, n=6, reg=PLASTER, k=4)
    tube(mb, P[8:]+P[:1], .007, col=O76_CANE, n=6, reg=PLASTER, k=4)
    tube(mb, P[4:9], .007, col=O76_CANE, n=6, reg=PLASTER, k=3)
    o76_cane(mb, (-.48*s, 0, .020), (.54*s, 0, .020), .008)
    for a, b in ((.34, .16), (.10, .20), (-.18, .12)):
        o76_cane(mb, (a*s, -b*s, .030), (a*s, b*s, .030), .006)
        lash(mb, (a*s, 0, .024), .013, (0, 1, 0), 3, .004, O76_CORAL)
    f = lambda u, v: Vector((s*lerp(.10, .47, u), s*(v-.5)*2*lerp(.195, .075, u**1.6), .008+.003*math.sin(u*9)))    # la prima pezza di seta gia' incollata
    o76_skin(mb, f, 14, 10, lambda u, v: o76_mix(O76_TURQ, '#7FD0C4', abs(v-.5)*1.6), .002)


def p_o76_table(R, L=1.95, d=1.00, h=.80):
    """Tavolo da taglio: piano chiaro coi tagli, cavalletti di canna grossa, ripiano dei rotoli, rullo della carta in testa."""
    mb = MB()
    for i in range(5):
        box(mb, R, (0, lerp(-d/2, d/2, (i+.5)/5), h-.03), (L+R.uniform(-.02, .02), d/5-.004, .06), O76_PLANK[i % 4], 0, bev=.012)
    for s in (-1, 1):
        for q in (-1, 1):
            o76_cane(mb, (s*(L/2-.30), q*(d/2-.06), 0), (s*(L/2-.20), q*(d/2-.20), h-.06), .034, '#C9A25E', .030)
        o76_cane(mb, (s*(L/2-.27), -d/2+.06, .24), (s*(L/2-.27), d/2-.06, .24), .026, '#C9A25E')
        lash(mb, (s*(L/2-.27), -d/2+.10, .24), .046, (0, 1, 0), 4, .009)
        lash(mb, (s*(L/2-.27), d/2-.10, .24), .046, (0, 1, 0), 4, .009)
        box(mb, R, (s*(L/2-.21), 0, h-.10), (.08, d-.16, .09), O76_WOOD, 1, bev=.014)
    for i in range(4):
        box(mb, R, (0, lerp(-.30, .30, i/3), .275), (L-.46, .17, .028), O76_ROOF[i], 0, bev=.008)
    for i in range(9):                                                                                # rotoli sul ripiano
        c = (O76_CORAL, O76_CREAM, O76_TURQ, O76_GOLD, O76_CREAM)[i % 5]
        y, z = -.28+.095*(i % 6)+.05*(i//6), .335+.085*(i//6)
        q = R.uniform(.52, .64)
        rod(mb, (-q, y, z), (q, y, z), .044, c, n=14)
        for s in (-1, 1):
            turn_e = .046
            with put(mb, s*q, y, z, 0, 0, 90*s):
                turn(mb, [(turn_e, -.02, .9), (turn_e, .004, 1), (.030, .005, .72), (.028, .003, .5), (.016, .004, .9), (0, .003, .4)], c, reg=PLASTER, n=14)
    x = L/2+.10                                                                                       # rullo in testa, con la carta tirata sul piano
    for s in (-1, 1):
        seg(mb, R, (L/2-.10, s*(d/2-.12), h-.06), (x+.02, s*(d/2-.12), h-.03), (.05, .05), O76_WOOD, .010)
        turn_y_at(mb, (x, s*(d/2-.12)+.03, h-.03), .040, .06, BRASS)
    rod(mb, (x, -d/2+.10, h-.03), (x, d/2-.10, h-.03), .072, '#DCC48E', n=20)
    o76_skin(mb, lambda u, v: Vector((x-.10*min(1, v*4)-max(0, v-.25)*.80, (u-.5)*.70, h+.0445-.036*min(1, v*4)+.018*max(0, v-.9)*10*(1+.3*math.sin(u*6)))), 8, 26, lambda u, v: o76_mix('#E2CD9C', '#D6BE8A', v), .002)
    z = h+.002
    with put(mb, -.30, .02, z, 8):
        o76_frame(mb, R, 1.02)
    for x, y, a, w, l, c in ((.30, .30, 18, .34, .22, O76_CORAL), (.40, .27, -9, .30, .24, O76_TURQ), (.10, -.38, 6, .40, .14, O76_CORAL)):
        with put(mb, x, y, z, a):
            box(mb, R, (0, 0, .004), (w, l, .006), c, 0, bev=.002)
    with put(mb, .52, -.05, z+.010, 90):                                                              # sagoma ritagliata a meta': il gabbiano
        o76_skin(mb, lambda u, v: Vector(((u-.5)*.36, (v-.5)*(.05+.20*math.sin(math.pi*u)), .004+.004*math.sin(u*8))), 16, 8, lambda u, v: o76_mix(O76_CREAM, O76_CORAL, 3*(abs(u-.5)-.33)), .0015)
    for i in range(7):                                                                                # ritagli
        with put(mb, R.uniform(-.1, .62), R.uniform(-.44, -.24), z+.001*i, R.uniform(0, 360)):
            with tint(mb, (O76_CORAL, O76_TURQ, O76_GOLD, O76_CREAM)[i % 4]):
                both(mb, [(0, 0, .003), (.07, .01, .006), (.02, .05, .003)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3)
    return mb


def o76_shears(m, Q):
    """Forbici lunghe da carta."""
    for s in (-1, 1):
        o = m.M.copy()
        m.M = o @ Matrix.Rotation(math.radians(s*9), 4, 'Z')
        with put(m, 0, 0, .006, 0, 90):
            o76_plate(m, [(-.005, -.010), (.15, 0), (.0, .010), (-.03, .006), (-.03, -.006)], .005, '#A9B2B4')
        ring_rod(m, (-.070, s*-.012, .008), .027, .007, O76_CORAL, 16)
        m.M = o
    turn(m, [(0, 0, .8), (.009, 0, 1), (.009, .014, 1), (0, .016, 1)], BRASS, reg=PLASTER, n=10)


def o76_glue(m, Q):
    """Pentolino della colla di riso nel suo bagno, col pennello."""
    turn(m, [(0, 0, .5), (.060, 0, .7), (.068, .015, 1), (.068, .080, 1), (.074, .090, 1.1), (.062, .092, .8), (.058, .070, .6)], COPPER, reg=PLASTER, n=22)
    turn(m, [(.050, .075, .8), (.054, .110, 1), (.058, .116, 1.1), (.047, .116, .9), (.045, .100, .8), (0, .100, 1)], '#F3E9D2', reg=PLASTER, n=20)
    rod(m, (.01, 0, .098), (.075, .02, .24), .007, O76_WOOD, .005, 7)
    rod(m, (.067, 0, .06), (.13, 0, .10), .008, O76_DARK)


def o76_brushes(m, Q):
    """Vaso turchese dei pennelli."""
    turn(m, [(0, 0, .5), (.040, 0, .7), (.050, .05, 1), (.044, .10, 1), (.049, .115, 1.05), (.040, .112, .6), (0, .09, .4)], O76_TURQ, reg=PLASTER, n=20, sm=1)
    for i in range(6):
        a = 1.05*i
        p, q = Vector((.018*math.cos(a), .018*math.sin(a), .09)), Vector((.060*math.cos(a), .060*math.sin(a), .21+.02*(i % 3)))
        rod(m, p, q, .005, ('#C9A25E', O76_CORAL, O76_DARK)[i % 3], n=6)
        rod(m, q, q+(q-p).normalized()*.035, .008, '#6E5A48', .002, 7)


def o76_small_kite(m, Q):
    """Il primo aquilone di qualcuno: un pesciolino di carta un po' storto, cuciture grosse e un occhio troppo grande."""
    f = lambda u, v: Vector((lerp(-.10, .17, u)+.012*math.sin(v*7), (v-.5)*2*(.018+.082*math.sin(math.pi*min(1, u*.96+.04))**.8)+.012*math.sin(u*9), .010+.004*math.sin(u*14)))
    o76_skin(m, f, 24, 10, lambda u, v: hx((O76_GOLD, O76_CORAL, '#8FBF9A')[int(u*3.2+.5*v) % 3]), .002)
    o76_skin(m, lambda u, v: Vector((-.10-.09*v, (u-.5)*(.05+.14*v), .010)), 6, 5, lambda u, v: hx(O76_TURQ), .002)
    o76_cane(m, (-.17, .004, .016), (.18, -.006, .016), .004)
    turn(m, [(0, .010, .8), (.026, .010, .9), (.026, .015, 1), (0, .016, 1)], O76_CREAM, (.105, .028, 0), PLASTER, 14)
    turn(m, [(0, .015, .8), (.012, .015, .9), (.012, .019, 1), (0, .020, 1)], '#22343A', (.110, .030, 0), PLASTER, 10)
    for i in range(6):
        a = -.05+.035*i
        rod(m, (a, -.012+.02*math.sin(i*2.2), .015), (a+.012, .016+.02*math.sin(i*2.2), .015), .0022, '#8E2F2C', n=5)
    tube(m, [(-.19, 0, .008), (-.24, .03, .006), (-.28, -.01, .006), (-.33, .02, .006)], .003, col='#E9DDBE', n=4, reg=PLASTER, k=3)
    for i, p in enumerate(((-.24, .03, .008), (-.33, .02, .008))):
        o76_bow(m, p, .05, (O76_CORAL, O76_TURQ)[i], 30)


def p_o76_bamboo(R, L=1.90):
    """Rastrelliera a pettine: canne lunghe e listelli divisi per grossezza su cinque piani, corte in piedi nel bigoncio."""
    mb = MB()
    for s in (-1, 1):
        x = s*L*.34
        box(mb, R, (x, -.04, 1.02), (.09, .08, 2.04), O76_WOOD, 2, bev=.016)
        for j in range(5):
            z = .46+.35*j
            seg(mb, R, (x, -.05, z), (x, -.40, z+.045), (.055, .060), O76_WOOD, .012)
            rod(mb, (x, -.385, z+.05), (x, -.385, z+.13), .013, O76_DARK, n=7)
    G_ = ('#D9B870', '#C9A25E', '#B9B06E', '#E2C684', '#A9A860')
    for j in range(5):
        z = .46+.35*j
        r = (.034, .028, .022, .017, .012)[j]
        k = int(.30/(2.1*r))
        for i in range(k*(2, 3, 3, 3, 4)[j]):
            y = -.10-2.1*r*(i % k)-r*(i//k)
            q = L/2*R.uniform(.86, 1.04)
            e = R.uniform(-.06, .06)
            zz = z+.048+r+1.75*r*(i//k)+.045*(-y/.40)-.004
            if j < 4:
                o76_cane(mb, (-q+e, y, zz), (q+e, y, zz+R.uniform(-.004, .004)), r, R.choice(G_))
            else:
                box(mb, R, (e, y, zz), (2*q, .013, .009), R.choice(O76_ROOF), 0, bev=.002)
    return mb


def p_o76_cane_tub(R):
    """Bigoncio con le canne corte in piedi e due aquiloni arrotolati."""
    mb = MB()
    turn(mb, [(0, 0, .5), (.150, 0, .7), (.165, .02, .95), (.185, .30, 1), (.190, .34, 1.05), (.170, .34, .7), (.150, .05, .4), (0, .05, .35)], O76_WOOD, reg=W_PAINT[1], n=26)
    for z in (.07, .27):
        ring_rod(mb, (0, 0, z), .172+.05*z, .008, BRASS, 28)
    for i in range(13):
        a, q = 2.4*i, .035+.095*(i/13)**.5
        p = Vector((q*math.cos(a), q*math.sin(a), .05))
        o76_cane(mb, p, p+Vector((.11*math.cos(a), .11*math.sin(a), R.uniform(.75, 1.15))), R.uniform(.009, .015), R.choice(('#D9B870', '#C9A25E', '#B9B06E')))
    for a, c in ((.6, O76_CORAL), (3.4, O76_TURQ)):
        p, q = Vector((.05*math.cos(a), .05*math.sin(a), .06)), Vector((.14*math.cos(a), .14*math.sin(a), .92))
        rod(mb, p, q, .040, c, .046, 14)
        lash(mb, p.lerp(q, .65), .047, (q-p), 3, .007, O76_CREAM)
    return mb


def p_o76_vane_rig(R):
    """La prova dei segnavento: si pompa il mantice col pedale, il soffio esce dal corno d'ottone e fa girare la ruota coi segnavento in piedi sul cerchio. Bocca verso +X."""
    mb = MB()
    for y in (-.24, .24):                                                                             # slitta che tiene insieme mantice e ruota
        box(mb, R, (0, y, .045), (1.78, .10, .09), O76_WOOD, 0, bev=.016)
    for x in (-.80, -.10, .80):
        box(mb, R, (x, 0, .105), (.10, .58, .06), O76_WOOD, 1, bev=.012)
    x0 = -.46                                                                                         # mantice: tavola bassa ferma, alta che bascula, pieghe di cuoio
    box(mb, R, (x0, 0, .50), (.74, .46, .045), O76_DARK, 0, bev=.014)
    for sx in (-.30, .30):
        for sy in (-.17, .17):
            box(mb, R, (x0+sx, sy, .31), (.06, .06, .36), O76_WOOD, 2, bev=.010)
    n, m_ = 6, 40
    V, F, C_ = [], [], []
    for i in range(2*n+1):
        t = i/(2*n)
        k = .92 if i % 2 else 1.
        for j in range(m_):
            a = 6.2832*j/m_
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca)**5+abs(sa)**5)**-.2
            x, y = .355*k*r*ca, .215*k*r*sa
            V.append((x0+x, y, .525+t*(.10+.62*(.36-x)*.62)))
            C_.append(.62 if i % 2 else 1.)
    for i in range(2*n):
        for j in range(m_):
            F.append((i*m_+j, i*m_+(j+1) % m_, (i+1)*m_+(j+1) % m_, (i+1)*m_+j))
    with tint(mb, '#B9603E'):
        mb.add(V, F, [uv(PLASTER, .3+.3*v[0], .3+.5*v[2]) for v in V], C_, smooth=False)
    a0, a1 = Vector((x0+.36, 0, .645)), Vector((x0-.38, 0, .930))
    seg(mb, R, a0, a1, (.48, .040), O76_PLANK[0], .014)
    soft(mb, (x0-.16, 0, .855), (.20, .16, .10), '#A79C90', 3, .06, 16, 10)                           # sasso che richiude il mantice
    lash(mb, (x0-.16, 0, .90), .088, (1, 0, 0), 2, .008)
    rod(mb, (x0-.36, 0, .93), (x0-.36, 0, 1.00), .014, IRONC)                                         # tirante, bilanciere e pedale
    box(mb, R, (x0-.44, .30, .80), (.07, .07, 1.42), O76_WOOD, 2, bev=.014)
    seg(mb, R, (x0-.44, .34, 1.46), (x0-.36, -.36, 1.40), (.055, .055), O76_WOOD, .012)
    o76_cord(mb, (x0-.36, 0, 1.00), (x0-.385, 0, 1.42), .008, ROPE)
    o76_cord(mb, (x0-.36, -.34, 1.39), (x0-.10, -.38, .17), .008, ROPE)
    box(mb, R, (x0-.08, -.39, .10), (.46, .15, .032), O76_CORAL, 0, Matrix.Rotation(.18, 4, 'Y'), .010)
    rod(mb, (x0+.15, -.47, .05), (x0+.15, -.31, .05), .018, IRONC)
    tube(mb, [(x0+.34, 0, .58), (x0+.50, 0, .60), (x0+.58, 0, .74), (x0+.60, 0, .92), (x0+.70, 0, 1.03)], .050, .040, BRASS, 16, PLASTER, 5)      # corno
    with put(mb, x0+.69, 0, 1.025, 0, 0, 78):
        turn(mb, [(.038, -.02, .8), (.044, .02, 1), (.060, .10, 1), (.105, .17, 1), (.112, .175, 1.1), (.100, .172, .7), (.052, .10, .45), (.030, .02, .3), (0, .01, .2)], BRASS, reg=PLASTER, n=24)
    xw = .50                                                                                          # ruota dei segnavento
    turn(mb, [(.075, .10, .7), (.085, .14, 1), (.046, .22, .9), (.040, .55, 1), (.055, .60, 1), (.036, .66, .9), (.034, .84, 1), (0, .85, 1)], O76_WOOD, (xw, 0, 0), W_PAINT[1], 20)
    zc, r = .88, .40
    turn(mb, [(.052, zc-.05, .7), (.070, zc-.03, 1), (.070, zc+.03, 1), (.040, zc+.05, 1), (0, zc+.07, 1)], BRASS, (xw, 0, 0), PLASTER, 20)
    turn(mb, [(r-.035, zc-.022, .6), (r+.020, zc-.022, .9), (r+.026, zc, 1), (r+.020, zc+.022, 1), (r-.035, zc+.022, .95), (r-.040, zc, .8), (r-.035, zc-.022, .6)], O76_PLANK[2], (xw, 0, 0), W_PAINT[1], 48)
    for i in range(8):
        a = .7854*i+.2
        ca, sa = math.cos(a), math.sin(a)
        rod(mb, (xw+.05*ca, .05*sa, zc), (xw+(r-.03)*ca, (r-.03)*sa, zc), .013, O76_WOOD, n=8, reg=W_PAINT[1])
        with put(mb, xw+(r+.020)*ca, (r+.020)*sa, zc, math.degrees(a)+90, 0, 28):                       # palette di seta sul bordo
            box(mb, R, (0, -.045, 0), (.13, .006, .085), (O76_CORAL, O76_CREAM)[i % 2], 0, bev=.002)
            rod(mb, (0, 0, 0), (0, -.04, 0), .006, BRASS, n=6)
    for i, (k, c) in enumerate((('gull', '#C98A4E'), ('fish', O76_TURQ), ('boat', O76_CORAL), ('whale', '#4F7E9A'))):
        a = 1.5708*i+.6
        o76_vane(mb, R, k, xw+(r-.008)*math.cos(a), (r-.008)*math.sin(a), zc+.02, 20+i*8, .40, c, .16+.05*(i % 2))
    rod(mb, (xw, 0, zc+.06), (xw, 0, zc+.42), .011, BRASS)                                              # manica di seta al centro: dice quanto soffia
    ring_rod(mb, (xw, 0, zc+.42), .040, .006, BRASS, 16, 'x')
    o76_skin(mb, lambda u, v: Vector((xw+.30*v, .040*(1-.6*v)*math.cos(6.2832*u), zc+.42-.05*v*v+.040*(1-.6*v)*math.sin(6.2832*u))), 14, 12, lambda u, v: hx(O76_CORAL if int(v*5) % 2 else O76_CREAM), .002)
    return mb


def p_o76_tails(R, w=.95):
    """Rastrello delle code: nastri e fiocchi pronti, appesi a pioli per colore."""
    mb = MB()
    box(mb, R, (0, -.025, 0), (w, .05, .10), O76_WOOD, 0, bev=.014)
    S = ((O76_CORAL, O76_CREAM), (O76_TURQ, O76_GOLD), (O76_CREAM, O76_TURQ), (O76_GOLD, O76_CORAL), ('#5E8FB4', O76_CREAM))
    for i, c in enumerate(S):
        x = lerp(-w*.40, w*.40, i/4)
        rod(mb, (x, -.04, .01), (x, -.15, .035), .012, O76_DARK, n=8)
        soft(mb, (x, -.155, .022), (.032, .032, .032), O76_DARK, 2, 0, 9, 6)
        for k in range(2):
            H = R.uniform(.62, 1.02)
            y = -.075-.045*k
            P = [(x+.016*math.sin(j*1.7+i+k), y, .03-H*j/8) for j in range(9)]
            if k:
                o76_tail(mb, P, c, .10, 7)
            else:
                o76_ribbon(mb, (x, y, .04), (.02, 0, -1), H*1.05, .060, c[0], i*1.3, 0, c[1])
    return mb


def p_o76_patterns(R, w=1.5):
    """Sagome di legno per tagliare la carta, appese al muro coi loro ganci."""
    mb = MB()
    box(mb, R, (0, -.020, .30), (w, .035, .07), O76_WOOD, 0, bev=.010)
    for i, (P, s, c, dz) in enumerate(((O76_GULL, .46, O76_ROOF[2], -.10), (O76_FISH, .44, O76_ROOF[0], -.02), (O76_WHALE, .46, O76_ROOF[1], -.12))):
        x = lerp(-w*.33, w*.33, i/2)
        with put(mb, x, -.052, dz):
            o76_plate(mb, [(a*s, b*s) for a, b in P], .014, c)
            ring_rod(mb, (.02, -.008, .055), .020, .004, O76_DARK, 12, 'y')
            tube(mb, [(.02, 0, .07), (.02, 0, .30-dz)], .004, col=ROPE, n=5, reg=PLASTER, k=1)
        rod(mb, (x+.02, -.02, .30), (x+.02, -.07, .315), .008, BRASS, n=7)
    return mb


def p_o76_bed_curtain(R, x1, d, h=2.08):
    """Tenda del letto cucita con ritagli di seta avanzata: bastone ad angolo su un ritto, anelli, un lato chiuso e uno raccolto. Angolo del muro in (0, 0)."""
    mb = MB()
    turn(mb, [(.034, 0, .7), (.040, .03, 1), (.030, .10, 1), (.028, h+.02, 1), (.040, h+.05, 1), (.024, h+.08, .9), (.044, h+.13, 1), (0, h+.175, 1)], O76_WOOD, (x1, -d, 0), W_PAINT[1], 16)
    rod(mb, (0, -d, h), (x1, -d, h), .016, O76_WOOD, reg=W_PAINT[1])
    rod(mb, (x1, 0, h), (x1, -d, h), .016, O76_WOOD, reg=W_PAINT[1])
    pal = [hx(c) for c in (O76_CORAL, '#F0C9A0', O76_CREAM, O76_TURQ, '#E89A6A', '#8FC7BC', O76_GOLD, '#D9826A')]

    def col(k0, nu, nv):
        def c(u, v):
            a, b = u*nu, v*nv
            i, j = int(a), int(b)
            e = min(a-i, 1-a+i, b-j, 1-b+j)
            q = pal[(i*3+j*5+(i*j) % 3+k0) % 8]
            return tuple(t*(.72 if e < .06 else 1.)*(.80+.22*math.sin(u*nu*6.2+1.2)) for t in q)
        return c
    f = lambda u, v: Vector((x1+.035*math.sin(u*40), -.04-(d-.08)*u, .10+(h-.14)*v+.012*math.sin(u*9)))
    o76_skin(mb, f, 70, 24, col(0, 5, 9), .004)
    w = .62                                                                                           # raccolta verso il muro, col laccio
    g = lambda u, v: Vector((.05+w*u*(1-.55*math.exp(-((v-.42)/.20)**2)), -d+.04*math.sin(u*34)*(1-.3*math.exp(-((v-.42)/.2)**2)), .10+(h-.14)*v))
    o76_skin(mb, g, 60, 28, col(3, 4, 9), .004)
    tube(mb, [(.03, -d+.06, .99), (.18, -d-.075, .95), (.35, -d, .96), (.18, -d+.07, .98), (.03, -d+.06, .99)], .012, col=O76_GOLD, n=6, reg=PLASTER, k=4)
    for i in range(9):
        ring_rod(mb, (x1, -.08-(d-.16)*i/8, h-.004), .025, .004, BRASS, 12, 'y')
    for i in range(6):
        ring_rod(mb, (.08+w*i/6, -d, h-.004), .025, .004, BRASS, 12, 'x')
    return mb


def p_o76_stove(R, pipe=3.0):
    """Stufetta di piastrelle: zoccolo di sasso, mattonelle turchesi e panna, greca corallo, bocca col fuoco, piastra con bollitore, canna che esce dalla falda."""
    mb = MB()
    s = .155
    W, D, z0, K = 5*s, 4*s, .14, 5
    H = z0+K*s
    box(mb, R, (0, -D/2, z0/2), (W+.12, D+.10, z0), '#A99C8C', 0, bev=.03)
    c = '#CFC3AE'
    a, b0, b1 = s*1.5, z0+s*.55, z0+s*3.0                                                              # bocca
    for x0, x1, zz0, zz1 in ((-W/2, -a, z0, H), (a, W/2, z0, H), (-a, a, b1, H), (-a, a, z0, b0)):
        box(mb, R, ((x0+x1)/2, -D/2, (zz0+zz1)/2), (x1-x0, D-.02, zz1-zz0), c, 0, bev=.004)
    with put(mb, 0, -D+.010, 0):
        for i in range(5):
            for j in range(K):
                if i in (1, 2, 3) and j < 3:
                    continue
                o76_tile(mb, R, (i-2)*s, z0+(j+.5)*s, s, i+j, j == K-1)
        for i in (-1, 0, 1):
            o76_tile(mb, R, i*s, z0+.27*s, s, i, False, .50)
        box(mb, R, (0, -.018, b1+.012), (2*a+.10, .045, .05), IRONC, 0, bev=.010)
        for q in (-1, 1):
            box(mb, R, (q*(a+.010), -.018, (b0+b1)/2), (.045, .045, b1-b0+.04), IRONC, 2, bev=.010)
        box(mb, R, (0, -.050, b0-.005), (2*a+.12, .13, .028), IRONC, 0, bev=.008)
    for q in (-1, 1):
        with put(mb, q*(W/2-.010), -D/2, 0, 90*q):
            for i in range(4):
                for j in range(K):
                    o76_tile(mb, R, (i-1.5)*s, z0+(j+.5)*s, s, i+j+1, j == K-1)
    box(mb, R, (0, -.05, (b0+b1)/2), (2*a, .03, b1-b0), '#5E4038', 0, bev=.002)
    with put(mb, 0, -D*.55, b0+.012):
        embers(mb, R, 2*a-.05, D*.66, 14, .07, .95)
        for p, q in (((-.12, .04, .05), (.12, .08, .07)), ((-.11, -.06, .05), (.13, -.02, .09)), ((-.05, -.10, .06), (.06, .12, .13))):
            pole(mb, R, p, q, .030, '#6A4A38')
        flame(mb, R, .27, .15, 4)
    box(mb, R, (0, -D/2, H+.022), (W+.07, D+.07, .044), '#6A6560', 0, bev=.014)
    for x in (-.17, .17):
        turn(mb, [(.0, H+.044, .8), (.098, H+.044, .9), (.104, H+.050, 1), (.096, H+.054, 1), (0, H+.054, .9)], '#4E4A48', (x, -D*.58, 0), PLASTER, 26)
    kettle(mb, R, -.17, -D*.58, H+.054)
    tube(mb, [(.10, -.15, H+.04), (.10, -.15, H+.9), (.10, -.15, pipe)], .068, col='#5A5654', n=18, reg=PLASTER, k=2)
    for z in (H+.09, H+.62, pipe-.42):
        turn(mb, [(.070, z-.014, .8), (.082, z-.006, 1), (.082, z+.010, 1), (.070, z+.018, .9)], '#78726C', (.10, -.15, 0), PLASTER, 20)
    turn(mb, [(.075, pipe-.33, .8), (.15, pipe-.30, 1), (.15, pipe-.285, 1), (.07, pipe-.24, .9)], BRASS, (.10, -.15, 0), PLASTER, 24)
    return mb


def o76_tile(mb, R, x, z, s, k, frieze, hh=1.):
    """Piastrella smaltata nel piano XZ, faccia verso -Y: turchese a rombo o panna con rondella."""
    c = O76_CREAM if k % 2 else '#4FB0A8'
    if frieze:
        c = O76_CORAL
    box(mb, R, (x, -.006, z), (s-.010, .020, s*hh-.010), tuple_hex(c, R.uniform(.93, 1.05)), 0, bev=.006)
    if hh < 1:
        return
    e = s*.27
    d = O76_CREAM if frieze or k % 2 == 0 else O76_TURQ
    with tint(mb, d):
        quad(mb, [(x, -.0175, z-e), (x+e, -.0175, z), (x, -.0175, z+e), (x-e, -.0175, z)], PLASTER, 1.)


def p_o76_sideboard(R, w=1.20, d=.50, h=.86):
    """Credenza della cucina: ante turchesi, piano di legno, catino di sasso, tagliere col pane, brocca."""
    mb = MB()
    box(mb, R, (0, -d/2, h/2), (w-.06, d-.05, h-.12), O76_WOOD, 0, bev=.014)
    box(mb, R, (0, -d/2+.02, .04), (w-.12, d-.10, .08), O76_DARK, 0, bev=.010)
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.025), (w+.04, d/3+.005, .05), O76_PLANK[i], 0, bev=.012)
    for i in range(3):
        x = lerp(-w*.32, w*.32, i/2)
        box(mb, R, (x, -d+.018, .37), (w*.30, .028, .54), tuple_hex(O76_TURQ, (.96, 1.04, .92)[i]), 2, bev=.010)
        box(mb, R, (x, -d+.002, .37), (w*.20, .012, .40), tuple_hex(O76_TURQ, .84), 2, bev=.006)
        box(mb, R, (x, -d+.018, .715), (w*.30, .028, .11), O76_ROOF[i], 0, bev=.008)
        soft(mb, (x, -d-.010, .70), (.032, .032, .032), BRASS, 2, 0, 10, 7)
        soft(mb, (x+w*.10, -d-.012, .44), (.026, .026, .030), BRASS, 2, 0, 9, 6)
    turn(mb, [(0, h, .6), (.150, h, .7), (.185, h+.03, .95), (.205, h+.10, 1), (.200, h+.112, 1.08), (.178, h+.108, .9), (.150, h+.035, .7), (0, h+.028, .75)], '#C8BCAC', (-w*.27, -d/2, 0), PLASTER, 32, sm=1)
    turn(mb, [(0, h+.072, .95), (.168, h+.072, 1)], '#8FC4C8', (-w*.27, -d/2, 0), PLASTER, 26)
    box(mb, R, (w*.22, -d*.52, h+.014), (.36, .25, .026), O76_DARK, 0, bev=.008)
    loaf(mb, R, w*.20, -d*.50, h+.028, .22, 20, True)
    jug(mb, R, w*.44, -.13, h, O76_TURQ, .24, 120)
    return mb


def p_o76_lantern(R, drop=.6, col='#FFD489'):
    """Lanterna a forma d'aquilone a cassetta: quattro canne, due fasce di carta accesa, nappa corallo."""
    mb = MB()
    o76_cord(mb, (0, 0, 0), (0, 0, -drop+.16), .006, ROPE)
    e = .125
    z1 = -drop
    for i in range(4):
        a = math.radians(45+90*i)
        x, y = e*math.cos(a)*1.414, e*math.sin(a)*1.414
        o76_cane(mb, (x, y, z1+.02), (x, y, z1-.50), .009, '#B98A52')
        o76_cord(mb, (x, y, z1+.01), (0, 0, z1+.17), .004)
        b = a+math.pi
        rod(mb, (x, y, z1-.24), (e*1.414*math.cos(b), e*1.414*math.sin(b), z1-.24), .005, '#B98A52', n=6) if i < 2 else None
    with glow(mb, '#FFFFFF'):
        mb.t = None
        for za, zb in ((z1-.19, z1-.01), (z1-.47, z1-.29)):
            for i in range(4):
                with put(mb, 0, 0, 0, 90*i):
                    f = lambda u, v: Vector((lerp(-e, e, u), -e-.006*math.sin(math.pi*u), lerp(za, zb, v)))
                    k = lambda u, v: o76_mix('#A8440E', '#FFC45C', 1.7*(1-1.35*math.hypot((u-.5)*1.1, (v-.42)*1.1)))
                    sheet(mb, f, 8, 8, PLASTER, k, lambda u, v: (.4, .4))
                    sheet(mb, lambda u, v: f(u, v)+Vector((0, .006, 0)), 4, 4, PLASTER, lambda u, v: hx('#D98A3C'), lambda u, v: (.4, .4), flip=True)
    for z in (z1-.01, z1-.19, z1-.29, z1-.47):
        for i in range(4):
            with put(mb, 0, 0, z, 90*i):
                rod(mb, (-e, -e-.003, 0), (e, -e-.003, 0), .005, O76_CORAL, n=6)
    turn(mb, [(0, z1-.60, .6), (.024, z1-.60, 1), (.016, z1-.51, .8), (.012, z1-.49, 1), (0, z1-.47, .8)], O76_CORAL, reg=PLASTER, n=12)
    rod(mb, (0, 0, z1-.24), (0, 0, z1-.47), .004, O76_DARK, n=5)
    mb.hung = True
    return mb


# ---------- la stanza
def nr_lee_house(R):
    """Casa della costruttrice di aquiloni, dove il vento non arriva: un aquilone e' ancora in volo fuori, il filo fermo al rocchetto, e sul tavolo c'e' il primo pesciolino di qualcuno."""
    rm = Room('nr_lee_house')
    X, Y, h = O76_X, O76_Y, O76_H
    F = o76_shell(rm, R, [('WallFront', 1.60, O76_TURQ, O76_DARK, 'outside')], [('WallFront', 3.80, 1.02, 1.05, 1.00, O76_TURQ), ('WallLeft', 3.10, 1.05, 1.00, .95, O76_TURQ), ('WallRight', 3.10, 1.18, .90, .85, O76_TURQ)])
    x0, x1, D, H = O76_P
    rm.put(p_o76_dais(R), 0, Y, 0, solid=False)
    rm.box((x0, Y-D, 0), (x1, Y, H))
    rm.box((x0, Y-D-.02, H), (x1, Y-D+.09, H+.78))
    rm.box((x0-.03, Y-D, H), (x0+.03, Y, H+.78))
    for i in range(3):
        rm.box((x1+.30*i, Y-D, 0), (x1+.30*(i+1), Y, max(.02, H-.20*(i+1)-.16)))
    rm.info['ramp'] = [[x1+1.02, Y-.56, 0], [x1, Y-.56, H], .92]
    # letto nell'angolo dietro la tenda
    on_wall(rm, F, 'WallBack', p_port_bed(R, .98, 1.95, (O76_CREAM, O76_TURQ, '#F0C9A0', O76_CORAL, '#8FC7BC', O76_GOLD), O76_WOOD, O76_TURQ), 1.04, out=.05)
    rm.put(p_o76_bed_curtain(R, 2.17, 1.12), -X+.02, Y-.02, 0, solid=False)
    rm.box((-X+2.12, Y-1.16, 0), (-X+2.24, Y, 1.9))
    rm.put(p_o76_swallows(R), -2.75, Y-.62, 20, o76_zz(2.75)-.20, 'WallBack', False)
    # aquiloni grandi a mezz'aria
    for m, x, y, z, rz, rx, ry in ((p_o76_ray(R, .95), 1.20, -.05, 2.98, -32, -16, 13), (p_o76_fish(R, .95), -1.45, .85, 2.90, 40, 8, 0), (p_o76_gull(R, .95), -.95, -1.45, 3.16, 125, 12, 20)):
        q = MB()
        with put(q, 0, 0, 0, 0, rx, ry):
            merge(q, m)
        rm.put(q, x, y, rz, z, 'Ceiling', False)
        c = rm.g['Ceiling']
        t = Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Vector((0, 0, .95))
        ring_rod(c, (x+t.x, y+t.y, z+t.z), .022, .005, BRASS, 12, 'y')
        o76_cord(c, (x+t.x, y+t.y, z+t.z), (x+t.x, y+t.y, o76_zz(x+t.x)-.02), .006, ROPE)
    # tavolo da taglio
    rm.put(p_o76_table(R), -1.35, -.35, 0)
    m = MB()
    z = .802
    prop(m, 'tool', 'o76_forbici', o76_shears, .12, .36, z, 25)
    prop(m, 'jar', 'o76_colla', o76_glue, -.62, .36, z, 40)
    prop(m, 'jar', 'o76_pennelli', o76_brushes, -.80, .28, z)
    prop(m, 'toy', 'o76_pesciolino', o76_small_kite, -.62, -.33, z, 14)
    prop(m, 'spool', 'o76_filo_corallo', lambda q, Q: spool(q, Q, 0, 0, 0, O76_CORAL, .62), .24, -.20, z)
    prop(m, 'spool', 'o76_filo_turchese', lambda q, Q: spool(q, Q, 0, 0, 0, O76_TURQ, .62), .36, -.27, z)
    prop(m, 'papers', 'o76_carte', lambda q, Q: [rod(q, (-.17, y, .024+e), (.17, y, .024+e), .024, c, n=12) for y, e, c in ((-.025, 0, O76_CORAL), (.025, 0, O76_CREAM), (0, .042, O76_GOLD))], .62, .34, z, 80)
    rm.put(m, -1.35, -.35, 0, solid=False)
    rm.put(p_stool(R, .20, .58, O76_WOOD), -1.15, .55, 20)                                            # lo sgabello di lei e quello piccolo, col cuscino
    rm.put(p_stool(R, .18, .36, O76_CORAL), -2.02, -1.18, 60)
    m = MB()
    prop(m, 'cushion', 'o76_cuscino', lambda q, Q: soft(q, (0, 0, 0), (.32, .32, .10), O76_TURQ, 4, .03, 22, 9), -2.02, -1.18, .36, 20)
    rm.put(m, 0, 0, solid=False)
    # canne, sagome, prova dei segnavento
    on_wall(rm, F, 'WallLeft', p_o76_bamboo(R), 1.12, out=.05)
    on_wall(rm, F, 'WallLeft', p_o76_cane_tub(R), 4.15, out=.30)
    on_wall(rm, F, 'WallLeft', p_bench(R, 1.05, .32, .44, O76_WOOD), 3.10, out=.08)
    m = MB()
    folded_stack(m, R, -.26, -.17, .455, 4, .36, .24, (O76_CORAL, O76_CREAM, O76_TURQ, '#F0C9A0'))
    prop(m, 'box', 'o76_scatola', lambda q, Q: (box(q, Q, (0, 0, .055), (.26, .19, .11), O76_CORAL, 0, bev=.010), box(q, Q, (0, 0, .118), (.275, .205, .022), O76_CREAM, 0, bev=.006), o76_bow(q, (0, 0, .14), .10, O76_TURQ, 20)), .28, -.17, .452, 6)
    on_wall(rm, F, 'WallLeft', m, 3.10, 0, .08, False)
    rm.put(p_o76_vane_rig(R), -1.85, -Y+.56, 0)
    on_wall(rm, F, 'WallFront', p_o76_patterns(R), 6.05, 1.92, .06, False)
    # sotto la finestra davanti: l'aquilone impacchettato, pronto da consegnare
    on_wall(rm, F, 'WallFront', p_bench(R, 1.10, .34, .42, O76_WOOD), 3.72, out=.08)
    m = MB()
    soft(m, (0, -.17, .43), (.92, .24, .13), '#E6D3A8', 5, .02, 26, 9)
    for x in (-.28, .28):
        tube(m, [(x, -.17+.125*math.cos(a), .495+.070*math.sin(a)) for a in [6.2832*i/14 for i in range(15)]], .007, col=O76_CORAL, n=5, reg=PLASTER, k=1)
        o76_bow(m, (x, -.17, .575), .13, O76_CORAL, 10)
    on_wall(rm, F, 'WallFront', m, 3.72, 0, .08, False)
    # cucina
    on_wall(rm, F, 'WallRight', p_o76_stove(R), 1.72, out=.05)
    on_wall(rm, F, 'WallRight', p_o76_sideboard(R), 3.10, out=.05)
    on_wall(rm, F, 'WallRight', p_mug_shelf(R, .72), 4.15, 1.45, .06, False)
    m = p_side_table(R, .32, .70, O76_WOOD)
    prop(m, 'plate', 'o76_piatto', lambda q, Q: (turn(q, [(0, 0, .6), (.06, 0, .7), (.11, .014, 1), (.108, .018, 1.05), (.06, .008, .9), (0, .007, .95)], O76_CREAM, reg=PLASTER, n=24), soft(q, (.02, .02, .008), (.075, .06, .045), '#D9A24E', 2.4, .08, 12, 8), soft(q, (-.045, -.02, .008), (.06, .05, .04), '#C98A3E', 2.4, .08, 12, 8)), -.08, .05, .702)
    prop(m, 'tankard', 'o76_tazza_corallo', lambda q, Q: mug(q, 0, 0, 0, O76_CORAL, .9), .14, -.08, .702, 80)
    rm.put(m, 3.18, -1.42, 0, solid=.8)
    rm.put(p_stool(R, .18, .44, O76_WOOD), 3.05, -2.05, 10)
    on_wall(rm, F, 'WallRight', p_cloaks(R, .90), 5.42, 1.72, .08, False)
    on_wall(rm, F, 'WallRight', p_o76_tails(R), .66, 1.86, .06, False)
    rm.put(p_basket(R, .22, .28), X-.34, Y-.36, 0)
    m = MB()
    for i in range(5):
        a = 1.3*i
        rod(m, (.05*math.cos(a), .05*math.sin(a), .06), (.17*math.cos(a), .17*math.sin(a), .62+.05*(i % 2)), .030, (O76_CORAL, O76_CREAM, O76_TURQ, O76_GOLD, '#5E8FB4')[i], .034, 12)
    rm.put(m, X-.34, Y-.36, 0, solid=False)
    # la tazza lasciata sul davanzale e il cannocchiale per guardare in su
    m = MB()
    prop(m, 'tankard', 'o76_tazza_davanzale', lambda q, Q: mug(q, 0, 0, 0, O76_TURQ, 1.), -.45, Y-.20, O76_WIN[1]+.002, 200)
    prop(m, 'instrument', 'o76_girandola', lambda q, Q: (soft(q, (0, 0, 0), (.09, .09, .05), O76_WOOD, 3, 0, 14, 8), rod(q, (0, 0, .04), (0, 0, .22), .005, BRASS, n=6), [both(q, [(0, -.012, .22), (.075*math.cos(a), -.004, .22+.075*math.sin(a)), (.075*math.cos(a+.9), -.022, .22+.075*math.sin(a+.9))], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [hx((O76_CORAL, O76_TURQ)[k % 2])]*3) for k, a in enumerate((0, 1.571, 3.142, 4.712))]), -.66, Y-.16, O76_WIN[1]+.002, 0)
    rm.put(m, 0, 0, solid=False)
    # tappeto e aquiloni piccoli alle pareti
    rm.put(p_striped(R, 2.20, 1.45, (O76_TURQ, O76_CREAM, O76_CORAL, O76_CREAM, O76_GOLD, O76_CREAM)), 1.35, -.10, 90, .004, solid=False)
    on_wall(rm, F, 'WallLeft', p_kite(R, .52, O76_CREAM, O76_CORAL, 1), 4.28, 2.05, .05, False)
    on_wall(rm, F, 'WallFront', p_kite(R, .42, O76_GOLD, O76_TURQ, 3), 2.72, 2.12, .05, False)
    # luci
    for x, y, d in ((-2.05, -.45, 1.02), (2.15, .95, .92), (1.60, -1.95, 1.12)):
        z = o76_zz(x)-.08
        rm.put(p_o76_lantern(R, d), x, y, 20, z, 'Ceiling', False)
        rm.light('omni', (x, y, z-d-.34), '#FFB968', .95, 5.0)
    m = MB()
    ship_lantern(m, R, 0, 0, 0, .8)
    rm.put(m, -X+.20, Y-1.32, 0, 1.30, 'WallLeft', False)
    box(rm.g['WallLeft'], R, (-X+.17, Y-1.32, 1.285), (.26, .26, .030), O76_WOOD, 0, bev=.008)
    rm.light('omni', (-X+.45, Y-1.35, 1.55), '#FFB45E', .8, 3.0)
    rm.light('omni', (X-1.05, Y-1.72, .55), '#FF8A3A', 1.4, 3.8, True)
    return rm


ROOMS.update(nr_lee_house=nr_lee_house)
THEME_OF.update(nr_lee_house='d42_inn')
FEW.update(nr_lee_house=12)
