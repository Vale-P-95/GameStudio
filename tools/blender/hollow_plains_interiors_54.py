# Interni di Cedar Deep, dormitorio tondo sull'albero (cd_ring_west): stufa che asciuga i panni, carte lasciate a meta', lavabo, attrezzi da neve, giostra delle scuse.
# Nessun chiodo vicino al cedro vivo: spinotti, corde e mobili che stanno in piedi da soli.
C54_GREEN = ('#4E6E44', '#456640', '#587A4C', '#4A6C4A')
C54_OCHRE = ('#CF9A44', '#C48E3A', '#D8A650')
C54_WOOD, C54_LIGHT, C54_DARK = '#8E5E38', '#B4804C', '#5E3C26'
C54_IRON = '#54504E'
C54_WOOL = dict(brick='#A8432F', cream='#E2D2B0', ochre='#C9923E', green='#4E6E44', teal='#3E6E72', grey='#8C8680')


# ---------- aiuti
def c54_limb(mb, pts, rad, col, n=14, k=4):
    """Forma schiacciata che segue una linea nel piano XZ: calze, maniche, guanti. rad = (mezza larghezza, mezzo spessore); col(v) = tinta lungo la linea."""
    P = [Vector(p) for p in pts]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    C_, W = [], []
    for i in range(len(P)-3):
        a, b, c, d = P[i:i+4]
        for j in range(k):
            t = j/k
            C_.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            W.append(tuple(lerp(p, q, t) for p, q in zip(rad[i], rad[i+1])))
    C_.append(P[-2])
    W.append(rad[-1])
    m = len(C_)
    vs, us, cs = [], [], []
    for i, p in enumerate(C_):
        T_ = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized()
        N = Vector((0, 1, 0)).cross(T_).normalized()
        B = T_.cross(N)
        v = i/(m-1)
        c = hx(col(v))
        for j in range(n):
            a = 6.28318*j/n
            fold = 1+.10*math.sin(3*a+9*v)*min(1, W[i][1]*30)
            vs.append(p+N*math.cos(a)*W[i][0]+B*math.sin(a)*W[i][1]*fold)
            us.append(uv(PLASTER, .2+.4*v, .2+.4*abs(2*j/n-1)))
            cs.append(tuple(q*(.84+.16*abs(math.sin(a))) for q in c))
    fs = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]
    fs += [tuple(range(n))[::-1], tuple((m-1)*n+j for j in range(n))]
    with d42_cls(mb, CLOTH_):
        mb.add(vs, fs, us, cs)


def c54_peg(mb, z=0.):
    """Molletta di legno spaccato a cavallo del cerchio."""
    for s in (-1, 1):
        rod(mb, (0, s*.017, z-.040), (0, s*.012, z+.050), .0085, C54_LIGHT, .0065, 6, W_PAINT[1])
    soft(mb, (0, 0, z+.036), (.022, .036, .022), C54_LIGHT, 2.4, 0, 8, 5, W_PAINT[1])


def c54_sock(mb, c, band, L=.34, tall=1):
    """Calza di lana appesa per l'orlo: risvolto, righe, tallone e punta di un altro colore. Origine sul cerchio."""
    f = lambda v: band if v < .13 or .58 < v < .70 or v > .90 or (tall and .24 < v < .32) else c
    c54_limb(mb, [(0, 0, -.012), (.002, 0, -.06), (0, 0, -L*.45), (.004, 0, -L*.78), (.030, 0, -L*.97), (.085, 0, -L*1.0), (.132, 0, -L*.96), (.150, 0, -L*.94)],
             [(.046, .017), (.047, .019), (.040, .019), (.040, .021), (.046, .023), (.036, .022), (.028, .017), (.010, .006)], f, 10, 3)


def c54_mitten(mb, c, band):
    """Muffola appesa per il polso, col pollice."""
    c54_limb(mb, [(0, 0, -.012), (0, 0, -.07), (0, 0, -.12), (0, 0, -.18), (0, 0, -.225), (0, 0, -.240)],
             [(.036, .015), (.034, .015), (.047, .019), (.047, .019), (.030, .014), (.008, .004)], lambda v: band if v < .28 or .55 < v < .66 else c, 9, 3)
    c54_limb(mb, [(.028, 0, -.095), (.058, 0, -.120), (.066, 0, -.158), (.064, 0, -.170)], [(.018, .013), (.018, .013), (.013, .010), (.004, .003)], lambda v: c, 8, 3)


def c54_shirt(mb, c, band, L=.56):
    """Camicia di lana appesa per le spalle: maniche che pendono, polsi e orlo riquadrati, bottoni di legno."""
    c54_limb(mb, [(0, 0, -.005), (0, 0, -.035), (0, 0, -.075), (0, 0, -.18), (0, 0, -L*.65), (0, 0, -L+.02), (0, 0, -L)],
             [(.115, .018), (.165, .026), (.182, .034), (.165, .036), (.168, .034), (.186, .036), (.183, .030)], lambda v: band if v > .93 else c, 18)
    for s in (-1, 1):
        c54_limb(mb, [(s*.140, 0, -.040), (s*.196, .002, -.10), (s*.222, .004, -.24), (s*.226, .004, -.38), (s*.226, .004, -.43)],
                 [(.045, .024), (.048, .027), (.040, .024), (.033, .021), (.036, .022)], lambda v: band if v > .86 else c, 9)
        c54_limb(mb, [(s*.070, -.030, .004), (s*.036, -.036, -.028), (s*.006, -.040, -.070)], [(.016, .007), (.020, .008), (.010, .005)], lambda v: band, 8, 3)
    for i in range(4):
        soft(mb, (0, -.041, -.13-.095*i), (.017, .010, .017), C54_LIGHT, 2, 0, 8, 5)


def c54_scarf(mb, a, b, w=.12, L=.52):
    """Sciarpa a righe a cavallo del cerchio: due code di lunghezza diversa con la frangia."""
    for s, q in ((-1, 1.), (1, .72)):
        c54_limb(mb, [(0, s*.014, .030), (0, s*.030, .004), (0, s*.030, -L*q*.5), (0, s*.030, -L*q)], [(w/2, .009), (w/2, .009), (w/2*.94, .008), (w/2, .008)],
                 lambda v: b if (v*7*q) % 1 > .62 else a, 10, 7)
        for i in range(7):
            x = lerp(-w/2+.008, w/2-.008, i/6)
            rod(mb, (x, s*.030, -L*q+.004), (x*1.05, s*.030, -L*q-.045), .0042, b, .0025, 5)


def c54_tree(q):
    """Sagoma di cedro a tre palchi: mezza larghezza (0-1) all'altezza q (0-1)."""
    if q < .16:
        return .12
    t = (q-.16)/.84*3
    i = min(2, int(t))
    return lerp((.92, .74, .52)[i], (.34, .24, .02)[i], t-i)


def c54_tile(mb, r, a, da, z, h, c, motif=False):
    """Mattonella smaltata bombata; sulle ocra un cedro in rilievo, sulle altre una coppella tonda."""
    m = 12 if motif else 6

    def lift(u, v):
        p, q = 2*u-1, 2*v-1
        e = (1-abs(p)**7)*(1-abs(q)**7)
        if motif:
            g = 1. if .08 < v < .92 and abs(p)*1.25 < c54_tree((v-.08)/.84) else 0.
            return e, g
        d = math.hypot(p, q)
        return e, math.exp(-((d-.52)/.13)**2)-.5*math.exp(-(d/.30)**2)

    def pos(u, v):
        e, g = lift(u, v)
        k = r-.010+.013*e+(.007*g if motif else .006*g)
        t = a+(u-.5)*da
        return Vector((k*math.cos(t), k*math.sin(t), z+h*v))

    def shade(u, v):
        e, g = lift(u, v)
        s = .62+.38*e+(.0 if motif else .12*g)
        b = hx('#5C6E3A') if motif and g > .5 else hx(c)
        return tuple(q*s for q in b)
    with d42_cls(mb, GLAZE):
        sheet(mb, pos, m, m, PLASTER, shade, lambda u, v: (.3+.1*u, .3+.1*v))


def c54_iron(mb, c, s, col=C54_IRON, b=.008):
    """Pezzo di ghisa: blocco smussato, liscio, senza vena."""
    x, y, z = (q/2 for q in s)
    b = min(b, x*.6, y*.6, z*.6)
    vs = []
    for h, e in ((-z, b), (-z+b, 0), (z-b, 0), (z, b)):
        X, Y = x-e, y-e
        vs += [(c[0]+p, c[1]+q, c[2]+h) for p, q in ((X, -Y+b), (X, Y-b), (X-b, Y), (-X+b, Y), (-X, Y-b), (-X, -Y+b), (-X+b, -Y), (X-b, -Y))]
    fs = [(j*8+i, j*8+(i+1) % 8, (j+1)*8+(i+1) % 8, (j+1)*8+i) for j in range(3) for i in range(8)]
    fs += [tuple(range(8))[::-1], tuple(range(24, 32))]
    with tint(mb, col):
        mb.add(vs, fs, [uv(PLASTER, .3+.5*(p[0]-c[0]), .3+.5*(p[2]-c[2])) for p in vs], [.72]*8+[.95]*16+[1.12]*8, smooth=False)


def c54_pot(mb, R, x, y, z):
    """Pentolino di rame con l'infuso d'aghi, manico ad arco."""
    turn(mb, [(0, 0, .5), (.075, 0, .6), (.088, .012, .9), (.092, .060, 1), (.086, .088, 1), (.094, .096, 1.1), (.084, .096, .8), (.080, .070, .5), (0, .070, .5)], COPPER, (x, y, z), PLASTER, 24)
    turn(mb, [(.079, .076, .8), (0, .078, 1)], '#7E8A44', (x, y, z), PLASTER, 18)
    tube(mb, [(x-.088, y, z+.080), (x-.070, y, z+.150), (x, y, z+.180), (x+.070, y, z+.150), (x+.088, y, z+.080)], .005, col=IRONC, n=6, reg=PLASTER, k=4)


# ---------- la stufa
def p_c54_drying_stove(R, pipe=2.9, ring=1.92):
    """La stufa di mattonelle in mezzo al dormitorio. Sotto c'e' un albero vivo: vassoio di ferro su cunei, letto di sabbia, lastre, piedi di ferro.
    Attorno un cerchio di salice appeso al soffitto, con la lana bagnata di una giornata al taglio. pipe = quota del tetto, ring = quota del cerchio."""
    mb = MB()
    for i in range(8):                                                                             # cunei: l'aria passa sotto il ferro
        a = 6.28318*(i+.5)/8
        with put(mb, .535*math.cos(a), .535*math.sin(a), 0, math.degrees(a)):
            box(mb, R, (0, 0, .027), (.17, .11, .056), '#7C7A88', 0, bev=.012)
    turn(mb, [(0, .050, .5), (.585, .050, .6), (.612, .058, .9), (.620, .125, 1), (.612, .134, 1.1), (.600, .125, .8), (.594, .090, .6), (0, .090, .6)], C54_IRON, reg=PLASTER, n=40)
    turn(mb, [(.597, .100, .9), (.52, .112, 1), (0, .112, 1)], '#CDB88E', reg=PLASTER, n=40, wob=.02)
    k = 11
    for i in range(k):                                                                             # giro di lastre a cuneo sulla sabbia
        a0, a1 = (6.28318*(i+q)/k for q in (.012, .988))
        rr = R.uniform(.505, .525)
        P = [(rr*math.cos(lerp(a0, a1, t/3)), rr*math.sin(lerp(a0, a1, t/3))) for t in range(4)]
        P += [(.19*math.cos(a), .19*math.sin(a)) for a in (a1, a0)]
        wedge(mb, R, P, .085, .215, C50_STONE[i % 4], course=.14)
    turn(mb, [(.200, .10, .5), (.200, .205, .8), (0, .206, .9)], '#8E8C98', reg=PLASTER, n=20)
    for i in range(6):                                                                             # piedi di ferro: altro vuoto fra lastre e stufa
        a = 6.28318*(i+.5)/6
        x, y = .285*math.cos(a), .285*math.sin(a)
        turn(mb, [(0, .212, .6), (.038, .212, .7), (.040, .224, .9), (.020, .242, .8), (.024, .275, .9), (.042, .305, 1)], IRONC, (x, y, 0), PLASTER, 12)
    r, n, h, z0 = .365, 16, .155, .350
    turn(mb, [(0, .298, .4), (.36, .298, .5), (.392, .306, .8), (.396, .326, 1), (.376, .338, .9), (.368, .352, .8)], C54_OCHRE[1], reg=PLASTER, n=40)
    da = 6.28318/n
    gap = 1.5*da
    for v0, v1, full in ((0, 1, 1), (1, 3, 0), (3, 5, 1)):                                          # malta dietro le mattonelle, aperta alla bocca
        b0, b1 = (0, 6.28318) if full else (-math.pi/2+gap, 1.5*math.pi-gap)
        sheet(mb, lambda u, v: Vector(((r-.011)*math.cos(lerp(b0, b1, u)), (r-.011)*math.sin(lerp(b0, b1, u)), z0+h*lerp(v0, v1, v))), 48, 1, PLASTER, tuple(.75*q for q in hx('#7A6A58')))
    for j in range(5):
        for i in range(n):
            if j in (1, 2) and i in (0, 1, n-1):
                continue
            c = C54_OCHRE[i % 3] if j == 3 else C54_GREEN[(i*3+j*5+(i*j) % 3) % 4]
            c54_tile(mb, r, -math.pi/2+i*da, da*.955, z0+h*j+.004, h-.008, tuple_hex(c, R.uniform(.92, 1.08)), j == 3)
    zt = z0+5*h
    with d42_cls(mb, GLAZE):
        turn(mb, [(.362, zt-.004, .7), (.380, zt+.010, .9), (.384, zt+.026, 1), (.372, zt+.036, .8), (.392, zt+.054, .95), (.412, zt+.078, 1.05), (.408, zt+.094, 1.1), (.370, zt+.098, 1)], C54_GREEN[1], reg=PLASTER, n=40)
    turn(mb, [(.386, zt+.094, .7), (.388, zt+.108, 1), (.370, zt+.114, 1.05), (.120, zt+.114, .9), (0, zt+.114, .8)], C54_IRON, reg=PLASTER, n=40)
    top = zt+.114
    # la bocca: camera di mattoni, telaio e sportello di ghisa aperto
    zb = z0+h
    dark = '#5A3A2C'
    box(mb, R, (0, -.095, zb+.012), (.34, .40, .030), dark, 0, bev=.004)
    box(mb, R, (0, -.095, zb+2*h-.012), (.34, .40, .030), '#33221C', 0, bev=.004)
    for s in (-1, 1):
        box(mb, R, (s*.152, -.095, zb+h), (.030, .40, 2*h-.03), dark, 0, bev=.004)
    box(mb, R, (0, .115, zb+h), (.34, .030, 2*h), '#3E2820', 0, bev=.004)
    for s in (-1, 1):
        c54_iron(mb, (s*.172, -.342, zb+h), (.070, .115, 2*h+.004), C54_IRON)
    c54_iron(mb, (0, -.350, zb+2*h-.022), (.416, .130, .058), C54_IRON)
    c54_iron(mb, (0, -.372, zb+.010), (.430, .190, .034), C54_IRON)
    with put(mb, 0, -.150, zb+.030):
        embers(mb, R, .25, .26, 6, .070, .85)
        for x0, y0, x1, y1, z in ((-.10, -.06, .09, .00, .035), (-.09, .07, .10, .03, .035), (-.06, .06, .05, -.06, .075)):
            pole(mb, R, (x0, y0, z), (x1, y1, z+.006), .024, '#6A4632')
    with put(mb, 0, -.150, zb+.060):
        flame(mb, R, .21, .19, 3)
    for z in (zb+.075, zb+.235):
        rod(mb, (-.188, -.412, z-.022), (-.188, -.412, z+.022), .012, IRONC)
    with put(mb, -.188, -.412, zb+h, -118):
        c54_iron(mb, (.150, 0, 0), (.285, .018, .262), C54_IRON)
        for s in (-1, 1):
            c54_iron(mb, (.150, s*.011, .112), (.262, .008, .020), IRONC)
            c54_iron(mb, (.150, s*.011, -.112), (.262, .008, .020), IRONC)
            V = [(.150+q*.085*c54_tree(t), s*.0125, -.085+.17*t) for q in (-1, 1) for t in ((0, .15, .17, .43, .45, .71, .73, 1) if q < 0 else (1, .73, .71, .45, .43, .17, .15, 0))]
            cen = [(.150, s*.0135, -.085+.17*t) for t in (0, .15, .17, .43, .45, .71, .73, 1)]
            with tint(mb, '#8A8078'):
                F = [(i, i+1, 16+i+1, 16+i) for i in range(7)]+[(8+i, 9+i, 16+6-i, 16+7-i) for i in range(7)]
                mb.add(V+cen, F if s > 0 else [f[::-1] for f in F], [uv(PLASTER, .4, .4)]*24, [1.05]*24, smooth=False)
        tube(mb, [(.262, -.012, -.020), (.262, -.046, -.014), (.262, -.052, .020), (.262, -.044, .052)], .0065, .005, BRASS, 7, PLASTER, 4)
    # canna di rame, farfalla del tiraggio, collare di coccio al passaggio del tetto
    turn(mb, [(.150, top-.002, .7), (.152, top+.012, 1), (.104, top+.022, .9), (.084, top+.070, 1), (.070, top+.100, .9)], '#8E5236', reg=PLASTER, n=28)
    rod(mb, (0, 0, top), (0, 0, pipe), .066, COPPER, n=22)
    z = top+.42
    while z < pipe-.20:
        turn(mb, [(.066, -.028, .7), (.074, -.022, 1), (.071, 0, .85), (.074, .022, 1.1), (.066, .028, .9)], '#B87048', (0, 0, z), PLASTER, 22)
        z += .46
    rod(mb, (-.092, 0, top+.24), (.092, 0, top+.24), .006, IRONC, n=7)
    tube(mb, [(.090, 0, top+.24), (.112, 0, top+.225), (.112, 0, top+.175)], .007, .010, C54_LIGHT, 7, W_PAINT[1], 3)
    turn(mb, [(.070, -.075, .7), (.120, -.070, .8), (.205, -.030, 1), (.215, -.004, 1), (.205, 0, .8)], '#B9673F', (0, 0, pipe), PLASTER, 30)
    c54_pot(mb, R, .230, -.130, top)
    # il cerchio dei panni: salice piegato, giunto legato, quattro corde a pioli di legno nel soffitto
    rr = .85
    sq = lambda q: math.copysign(abs(q)**.6, q)
    sheet(mb, lambda u, v: (lambda a, b: Vector(((rr+.012*sq(math.cos(b)))*math.cos(a), (rr+.012*sq(math.cos(b)))*math.sin(a), ring+.024*sq(math.sin(b)))))(6.28318*u, 6.28318*v),
          60, 8, W_PAINT[1], lambda u, v: tuple(q*(.86+.14*math.sin(6.283*v)) for q in hx(C54_LIGHT)), lambda u, v: (tri_wave(u*5), abs(2*v-1)))
    for a in (1.50, 1.64):
        lash(mb, (rr*math.cos(a), rr*math.sin(a), ring), .028, (-math.sin(a), math.cos(a), 0), 4, .005)
    for i in range(4):
        a = math.radians(45+90*i)
        x, y = math.cos(a), math.sin(a)
        lash(mb, (rr*x, rr*y, ring), .027, (-y, x, 0), 3, .006)
        tube(mb, [(rr*x, rr*y, ring+.026), (lerp(rr, .44, .5)*x, lerp(rr, .44, .5)*y, lerp(ring, pipe, .52)), (.44*x, .44*y, pipe-.045)], .0075, col=ROPE, n=6, reg=PLASTER, k=3)
        rod(mb, (.44*x, .44*y, pipe-.075), (.44*x, .44*y, pipe+.01), .017, C54_LIGHT, .021, 10, W_PAINT[1])
        lash(mb, (.44*x, .44*y, pipe-.045), .020, (0, 0, 1), 3, .006)
    w = C54_WOOL
    P = [(-128, 'sock', w['grey'], w['brick']), (-112, 'sock', w['grey'], w['brick']), (-72, 'mitten', w['teal'], w['cream']), (-58, 'mitten', w['teal'], w['cream']),
         (-20, 'shirt', w['brick'], w['cream']), (14, 'sock', w['cream'], w['green']), (28, 'sock', w['cream'], w['green']), (62, 'scarf', w['ochre'], w['green']),
         (104, 'shirt', w['teal'], w['ochre']), (152, 'sock', w['ochre'], w['teal']), (165, 'mitten', w['brick'], w['ochre']), (178, 'mitten', w['brick'], w['ochre']), (206, 'sock', w['green'], w['cream'])]
    for d, kind, c, b in P:
        a = math.radians(d)
        out = .876 if kind != 'scarf' else rr
        with put(mb, out*math.cos(a), out*math.sin(a), ring, d+90+R.uniform(-3, 3)):
            if kind == 'sock':
                c54_sock(mb, c, b, R.uniform(.31, .37))
            elif kind == 'mitten':
                c54_mitten(mb, c, b)
            elif kind == 'scarf':
                c54_scarf(mb, c, b)
            else:
                c54_shirt(mb, c, b)
        for s in ((-1, 1) if kind == 'shirt' else (0,)):
            if kind != 'scarf':
                q = a+s*.095/rr
                with put(mb, .862*math.cos(q), .862*math.sin(q), ring, d+90):
                    c54_peg(mb)
    return mb


# ---------- il tavolino delle carte
def c54_flat(mb, P, z, c, k=1.):
    """Figura piana dipinta, P in senso antiorario visto da sopra."""
    with tint(mb, c):
        mb.add([(x, y, z) for x, y in P], [tuple(range(len(P)))], [uv(PLASTER, .3+x, .3+y) for x, y in P], [k]*len(P), smooth=False)


def c54_suit(mb, kind, x, y, s, z, up=1):
    """I semi del mazzo dei boscaioli: cedro, ascia, pigna, goccia di resina."""
    q = lambda P: [(x+up*s*a, y+up*s*b) for a, b in P]
    if kind == 0:
        c54_flat(mb, q([(-.12, -1), (.12, -1), (.12, -.55), (-.12, -.55)]), z, '#7E4A30')
        for i in range(3):
            b, w = -.62+.46*i, .80-.20*i
            c54_flat(mb, q([(-w, b), (w, b), (0, b+.72)]), z+.0002*(i+1), ('#3E6238', '#46703E', '#527E46')[i])
    elif kind == 1:
        c54_flat(mb, q([(-.10, -1), (.10, -1), (.10, .95), (-.10, .95)]), z, '#8E5E38')
        c54_flat(mb, q([(-.25, .25), (.45, .30), (.85, .10), (.80, .95), (.45, .75), (-.25, .78)]), z+.0002, '#4E6A78')
    elif kind == 2:
        c54_flat(mb, q([(.62*math.cos(a), .92*math.sin(a)) for a in (6.283*i/12 for i in range(12))]), z, '#B87A30')
        for b in (-.4, 0, .4):
            c54_flat(mb, q([(-.5, b-.05), (0, b-.25), (.5, b-.05), (0, b-.12)]), z+.0002, '#7E4A24')
    else:
        c54_flat(mb, q([(.60*math.cos(a), -.25+.60*math.sin(a)) for a in (-3.5+4.0*i/10 for i in range(11))]+[(0, 1.)]), z, '#A8432F')


def c54_card(mb, x, y, z, a, face=None, num=3, s=1.):
    """Una carta spessa dipinta a mano, angoli tondi; face = seme oppure None se e' coperta."""
    w, h, t = .034*s, .052*s, .0018
    P = []
    for cx, cy, b in ((w-.008, h-.008, 0), (-w+.008, h-.008, 90), (-w+.008, -h+.008, 180), (w-.008, -h+.008, 270)):
        P += [(cx+.008*math.cos(math.radians(b+q)), cy+.008*math.sin(math.radians(b+q))) for q in (0, 45, 90)]
    m = len(P)
    with put(mb, x, y, z, a):
        c = '#EADDBE' if face is not None else '#D9C79E'
        c54_flat(mb, P, t, c)
        with tint(mb, '#A88E66'):
            mb.add([(p, q, 0) for p, q in P]+[(p, q, t) for p, q in P], [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], [uv(PLASTER, .3, .3)]*2*m, [.8]*2*m)
        if face is None:
            c54_flat(mb, [(p*.86, q*.90) for p, q in P], t+.0004, '#7E3426')
            for i in range(3):
                b = (-.028+.028*i)*s
                c54_flat(mb, [(-.017*s, b), (0, b-.012*s), (.017*s, b), (0, b+.012*s)], t+.0008, '#D9A650')
                c54_flat(mb, [(-.008*s, b), (0, b-.006*s), (.008*s, b), (0, b+.006*s)], t+.0012, '#46603A')
        elif num == 1:
            c54_suit(mb, face, 0, 0, .026*s, t+.0004)
        else:
            for i in range(num):
                px = 0 if num < 4 else (-.014 if i % 2 else .014)
                py = lerp(-.031, .031, i/(num-1)) if num < 4 else lerp(-.028, .028, (i//2)/max(1, (num-1)//2))
                if num == 5 and i == 4:
                    px, py = 0, 0
                elif num == 5:
                    py = (-.028, .028)[i//2]
                c54_suit(mb, face, px*s, py*s, .0125*s, t+.0004, 1 if py >= -.001 else -1)


def c54_carta_cedro(m, Q):
    """La carta che vince su tutte: il cedro d'oro con le radici rosse. Una riga di spago la rammenda; nessuno la vuole in mano."""

    w, h, t = .046, .070, .0022
    box(m, Q, (0, 0, t/2), (2*w, 2*h, t), '#E6D3A4', 0, bev=.0006)
    c54_flat(m, [(-w*.88, -h*.92), (w*.88, -h*.92), (w*.88, h*.92), (-w*.88, h*.92)], t+.0005, '#2E4E50')
    c54_flat(m, [(.030*math.cos(a), .018+.030*math.sin(a)) for a in (6.283*i/20 for i in range(20))], t+.0009, '#E6B450')
    c54_flat(m, [(-.005, -.030), (.005, -.030), (.003, .020), (-.003, .020)], t+.0013, '#7E4A30')
    for i in range(4):
        b, q = -.022+.018*i, .034-.007*i
        c54_flat(m, [(-q, b-.004), (0, b+.002), (q, b-.004), (0, b+.026)], t+.0017+.0002*i, ('#C9923E', '#D9A650', '#E6BC62', '#F0CE7A')[i])
    for x in (-.030, -.017, 0, .017, .030):
        c54_flat(m, [(x-.0014, -.060+abs(x)*.4), (x+.0014, -.060+abs(x)*.4), (.004, -.028), (-.004, -.028)] if x else [(-.002, -.060), (.002, -.060), (.004, -.028), (-.004, -.028)], t+.0013, '#B8432C')
    for i in range(4):
        rod(m, (.020+.006*i, .066-.012*i, t+.0022), (.027+.006*i, .060-.012*i, t+.0022), .0009, '#EADDC0', n=5)


def p_c54_card_table(R, r=.375, h=.62):
    """Una fetta di cedro caduto su tre gambe di ramo, incuneate da sopra. La partita e' ferma da primavera: una mano coperta aspetta chi doveva giocarla, con un sasso sopra perche' nessuno la giri."""
    mb = MB()
    with put(mb, 0, 0, h, rx=-90):
        d42_disc(mb, r*.985, lambda q, a: tuple(c*.58 for c in d42_cedar(q, a, 12, 1.)), 40, 20, .022, 1.)
    prof = [(0, h-.088, .4), (r*.88, h-.088, .5), (r*.97, h-.076, .7), (r*1.01, h-.045, .95), (r*1.00, h-.012, 1), (r*.975, h-.001, 1.05)]
    R_ = lambda a: 1+.022*(math.sin(3*a+1)+.6*math.sin(5*a+2)+.4*math.sin(8*a+3))
    sheet(mb, lambda u, v: (lambda a, i, t: (lambda q, z: Vector((q*R_(-a)*math.cos(a), q*R_(-a)*math.sin(a), z)))(lerp(prof[i][0], prof[i+1][0], t), lerp(prof[i][1], prof[i+1][1], t)))(6.28318*u, min(4, int(v*5)), v*5-min(4, int(v*5))),
          60, 5, W_PAINT[1], lambda u, v: tuple(q*(.45+.5*v)*(1+.28*math.sin(6.283*u*23)*(v > .3)) for q in hx('#8A5638')), lambda u, v: (tri_wave(u*3), v))
    foot = []
    for i in range(3):                                                                             # rami storti che si aprono, col cuneo che spunta dal piano
        a = math.radians(90+120*i)
        x, y = math.cos(a), math.sin(a)
        d42_root(mb, [(.205*x, .205*y, h-.07), (.235*x-.012*y, .235*y+.012*x, h*.62), (.265*x+.010*y, .265*y-.010*x, h*.28), (.325*x, .325*y, 0)], (.044, .036, .032, .040), C54_WOOD, 3, 12, 5, 1.2, .08, i)
        turn(mb, [(.030, -.002, .7), (.030, .0006, 1), (0, .0010, 1.05)], '#A8703C', (.200*x, .200*y, h), W_PAINT[1], 14)
        with put(mb, .200*x, .200*y, 0, 90+120*i):
            c54_flat(mb, [(-.026, -.004), (.026, -.004), (.026, .004), (-.026, .004)], h+.0016, C54_DARK)
        foot.append((.272*x, .272*y, .19))
    for i in range(3):
        rod(mb, foot[i], (0, 0, .215), .013, C54_LIGHT, .011, 8, W_PAINT[1])
    soft(mb, (0, 0, .185), (.085, .085, .058), C54_WOOD, 2.6, 0, 14, 8, W_PAINT[1])
    z = h+.0026
    for i in range(9):                                                                             # il mazzo e la presa in mezzo
        c54_card(mb, -.055+R.uniform(-.002, .002), .045+R.uniform(-.002, .002), z+.0022*i, 8+R.uniform(-4, 4))
    for i, (f, q, x, y, a) in enumerate(((0, 3, .045, .035, -14), (2, 5, .075, .012, 38), (1, 2, .040, -.012, 82))):
        c54_card(mb, x, y, z+.0045*i, a, f, q)
    for i in range(4):                                                                             # la mano scoperta
        c54_card(mb, .150+.026*i, -.205+.016*i, z+.0040*i, 24-13*i, (3, 0, 2, 1)[i], (4, 2, 3, 1)[i])
    for i in range(4):                                                                             # la mano di chi se n'e' andato di fretta: due cadute scoperte
        x, y, a = ((-.20, -.165, 10), (-.178, -.185, -8), (-.135, -.215, 34), (-.245, -.115, -52))[i]
        c54_card(mb, x, y, z+.0036*i, a, (None, None, 3, 1)[i], 3)
    for i in range(4):                                                                             # la mano che aspetta, e il sasso
        c54_card(mb, -.030+.020*i, .225-.004*abs(i-1.5), z+.0030*i, 190-9*i)
    boulder(mb, R, (.002, .225, z+.026), (.060, .044, .034), .12)
    for x, y, k in ((.215, .02, 5), (-.235, .02, 3), (.10, .235, 4)):                               # si gioca a pinoli e bottoni
        for i in range(k):
            soft(mb, (x+R.gauss(0, .016), y+R.gauss(0, .016), z), (.018, .012, .010), ('#8E5E38', '#B8894E', '#6E4430')[i % 3], 2, .05, 8, 5)
    for x, y in ((-.01, -.115), (.012, -.105), (.004, -.090)):
        turn(mb, [(0, 0, .7), (.010, 0, .8), (.011, .003, 1), (.007, .004, .8), (0, .004, .8)], '#C9923E', (x, y, z), PLASTER, 12)
    clay_mug(mb, R, .275, -.080, h, '#6E7E4E', -30)
    clay_mug(mb, R, -.265, .130, h, '#7E4A34', 160)
    candle(mb, R, .200, .165, h)
    prop(mb, 'chart', 'c54_carta_cedro', c54_carta_cedro, -.095, -.050, z+.001, 18)
    return mb


# ---------- tre sgabelli, tre mani diverse
def c54_leg(mb, p, q, r, c):
    """Gamba tornita con un anello a due terzi."""
    p, q = Vector(p), Vector(q)
    rod(mb, p, q, r*.82, c, r, 12, W_PAINT[1])
    m = p.lerp(q, .62)
    d = (q-p).normalized()
    rod(mb, m-d*.012, m+d*.012, r*1.28, tuple_hex(c, .86), r*1.28, 12, W_PAINT[1])


def p_c54_stools(R, k=0):
    """Tre sgabelli fatti da tre uomini: 0 a sella, gambe verdi; 1 ceppo con manico di corda e cuscino di feltro; 2 impagliato."""
    mb = MB()
    if k == 0:
        h, a, b, t = .435, .215, .150, .042
        S = lambda u, v: (lambda p, q: (p*a*math.sqrt(1-.42*q*q), q*b*math.sqrt(1-.30*p*p)))(2*u-1, 2*v-1)
        zf = lambda x, y: h+.052*(x/a)**2-.012*(y/b)**2
        for fl in (False, True):
            dz = -t if fl else 0
            sheet(mb, lambda u, v: Vector((*S(u, v), zf(*S(u, v))+dz)), 22, 14, W_PAINT[1], lambda u, v: tuple(q*(.92+.10*math.sin(34*v+3*math.sin(5*u)))*(.6 if fl else 1) for q in hx('#A8683E')), lambda u, v: (.1+.6*u, .1+.8*v), flip=fl)
        E = [(i/22, 0) for i in range(22)]+[(1, i/14) for i in range(14)]+[(1-i/22, 1) for i in range(22)]+[(0, 1-i/14) for i in range(14)]
        m = len(E)
        vs = []
        for e, d in ((1., 0), (1.035, .30), (1.035, .72), (1., 1)):
            for u, v in E:
                x, y = S(u, v)
                vs.append((x*e, y*e, zf(x, y)-t*(1-d)))
        with tint(mb, '#96582E'):
            mb.add(vs, [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(3) for i in range(m)], [uv(W_PAINT[1], tri_wave(i/m*4), j/3) for j in range(4) for i in range(m)], [(.7, .9, 1., 1.05)[j] for j in range(4) for i in range(m)])
        L = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                p, q = Vector((sx*.205, sy*.150, 0)), Vector((sx*.130, sy*.085, h-.024))
                c54_leg(mb, p, q, .021, '#6E8456')
                L[sx, sy] = (p, q)
        for sx in (-1, 1):
            rod(mb, L[sx, -1][0].lerp(L[sx, -1][1], .36), L[sx, 1][0].lerp(L[sx, 1][1], .36), .012, C54_LIGHT, n=8, reg=W_PAINT[1])
        rod(mb, (L[-1, -1][0].lerp(L[-1, -1][1], .36)+L[-1, 1][0].lerp(L[-1, 1][1], .36))/2, (L[1, -1][0].lerp(L[1, -1][1], .36)+L[1, 1][0].lerp(L[1, 1][1], .36))/2, .012, C54_LIGHT, n=8, reg=W_PAINT[1])
        return mb
    if k == 1:
        h, r = .40, .165
        with put(mb, 0, 0, 0, 0, 0, -90):
            d42_log(mb, R, 0, h, 0, 0, r, '#8A5638')
        for z in (.075, .300):                                                                     # due cerchi di corda perche' non si spacchi
            lash(mb, (0, 0, z), r*1.03, (0, 0, 1), 3, .009)
        for s in (-1, 1):
            tube(mb, [(s*r*1.04, -.055, .300), (s*(r+.045), -.040, .275), (s*(r+.060), 0, .255), (s*(r+.045), .040, .275), (s*r*1.04, .055, .300)], .010, col=ROPE, n=7, reg=PLASTER, k=4)
        with d42_cls(mb, CLOTH_):
            turn(mb, [(.130, h-.004, .6), (.158, h+.006, .8), (.168, h+.024, 1), (.158, h+.042, 1), (.120, h+.052, 1), (.050, h+.054, 1), (0, h+.050, .95)], '#A8432F', reg=PLASTER, n=32, sm=1, wob=.02)
            ring_rod(mb, (0, 0, h+.024), .169, .0068, '#E2D2B0', 24)
            for i in range(3):
                a = 2.1*i+.5
                soft(mb, (.05*math.cos(a), .05*math.sin(a), h+.050), (.022, .022, .010), '#C9923E', 2, 0, 9, 5)
        return mb
    h, a = .455, .170
    for sx in (-1, 1):
        for sy in (-1, 1):
            turn(mb, [(0, 0, .6), (.017, 0, .7), (.021, .02, .9), (.018, .07, .9), (.023, .12, 1), (.023, .30, 1), (.019, .35, .9), (.024, .39, 1), (.024, h+.012, 1), (.016, h+.028, 1.1), (0, h+.031, 1.1)], '#8A4030', (sx*a, sy*a, 0), W_PAINT[1], 14)
    for z in (.135, .255):
        for s in (-1, 1):
            rod(mb, (-a, s*a, z), (a, s*a, z), .011, C54_LIGHT, n=8, reg=W_PAINT[1])
            rod(mb, (s*a, -a, z+.035), (s*a, a, z+.035), .011, C54_LIGHT, n=8, reg=W_PAINT[1])
    k_ = 34

    def straw(u, v, s):
        p, q = 2*u-1, 2*v-1
        m = max(abs(p), abs(q))
        o = q if abs(p) > abs(q) else p
        rib = math.cos(6.28318*o*5.5)
        return p, q, m, rib

    for fl in (False, True):                                                                       # quattro spicchi di paglia che girano sui regoli
        s = -1 if fl else 1
        f = lambda u, v, s=s: (lambda p, q, m, rib: Vector((p*(a+.020), q*(a+.020), h-.018+s*(.024*(1-max(0, (m-.80)/.20)**2)**.5-.008*(1-m)+.0022*rib*(m < .99)))))(*straw(u, v, s))
        g = lambda u, v, s=s: (lambda p, q, m, rib: tuple(c*(.86+.16*rib)*(1.04 if abs(p) > abs(q) else .92)*(.6 if s < 0 else 1) for c in hx('#D8B064')))(*straw(u, v, s))
        sheet(mb, f, 10 if fl else k_, 10 if fl else k_, PLASTER, g, lambda u, v: (.2+.4*u, .2+.4*v), flip=fl)
    return mb


def c54_darning(m, Q):
    """Il calzino da rammendare: uovo di legno dentro, ago infilato, meta' del buco gia' chiusa. L'ago e' ancora li'."""
    soft(m, (0, 0, .004), (.082, .070, .054), '#B4804C', 2.1, 0, 18, 10, W_PAINT[1])
    with put(m, 0, 0, .030, 0, 90):
        c54_limb(m, [(-.040, 0, .030), (.010, 0, .034), (.050, 0, -.004), (.058, 0, -.070), (.050, 0, -.130), (.045, 0, -.150)], [(.030, .026), (.044, .034), (.038, .026), (.040, .016), (.041, .015), (.043, .017)],
                 lambda v: '#C9923E' if v > .84 or v < .16 else '#4E6E44', 14)
    for i in range(5):
        rod(m, (-.012+.006*i, -.062, .046), (-.012+.006*i, -.020, .064), .0014, '#E2D2B0', n=4)
    rod(m, (-.018, -.030, .064), (.050, -.050, .072), .0013, '#A8B0B4', .0005, 5)
    tube(m, [(-.018, -.030, .064), (-.060, -.020, .050), (-.085, .010, .006), (-.110, .030, .010)], .0016, col='#E2D2B0', n=4, reg=PLASTER, k=4)
    soft(m, (-.120, .040, 0), (.056, .056, .052), '#E2D2B0', 2, 0, 14, 9)
    for i in range(4):
        with put(m, -.120, .040, .026, 50*i, 30+30*i):
            ring_rod(m, (0, 0, 0), .0275, .0022, '#D2BE96', 10)


# ---------- il lavabo
def c54_towel(mb, w, L, c, b, seed=0):
    """Asciugamano a cavallo del suo piolo: raccolto in alto, righe in fondo."""
    f = lambda u, v: Vector(((u-.5)*w*lerp(1., .42, v**5), -.030-.013*(1+math.sin(14*u+seed)*(1-.3*v))-.010*(1-v), -L*(1-v)))
    g = lambda u, v: tuple(q*(.88+.12*math.sin(14*u+seed+2.6)) for q in hx(b if .05 < v < .10 or .13 < v < .20 or .23 < v < .26 else c))
    with d42_cls(mb, CLOTH_):
        for fl in (False, True):
            sheet(mb, (lambda u, v: f(u, v)+Vector((0, .008, 0))) if fl else f, 18, 25, PLASTER, g, lambda u, v: (.2+.3*u, .2+.4*v), flip=fl)
    soft(mb, (0, -.046, -.020), (w*.46, .040, .040), c, 2.6, .05, 12, 7)


def c54_pail(mb, R, x, y, z, r=.135, h=.25):
    """Secchio di doghe, cerchi di ferro, manico di legno."""
    n = 14
    for i in range(n):
        a = 6.28318*i/n
        with put(mb, x, y, z, math.degrees(a)):
            seg(mb, R, (r*.86, 0, 0), (r*1.02, 0, h), (.0605, .015), (C54_WOOD, '#A06C40', '#7E5232')[i % 3], .003)
    turn(mb, [(0, .03, .5), (r*.86, .03, .5)], C54_DARK, (x, y, z), PLASTER, 20)
    turn(mb, [(0, h*.70, .9), (r*.95, h*.70, .9)][::-1], '#5E8A90', (x, y, z), PLASTER, 20)
    for q in (.18, .78):
        k = lerp(r*.86, r*1.02, q)+.009
        turn(mb, [(k, h*q-.012, .8), (k+.004, h*q-.009, 1), (k+.005, h*q+.009, 1.05), (k+.001, h*q+.012, .9)], IRONC, (x, y, z), PLASTER, 28)
    for s in (-1, 1):
        box(mb, R, (x+s*r*1.02, y, z+h+.006), (.016, .048, .056), C54_WOOD, 2, bev=.004)
    tube(mb, [(x-r*1.03, y, z+h+.014), (x-r*1.10, y-.05, z+h-.02), (x-r*.7, y-r*.98, z+h-.05), (x, y-r*1.22, z+h-.06), (x+r*.7, y-r*.98, z+h-.05), (x+r*1.10, y-.05, z+h-.02), (x+r*1.03, y, z+h+.014)], .0055, col=IRONC, n=6, reg=PLASTER)


def c54_comb(m, Q):
    """Pettine di cedro: gli restano undici denti interi. Il piu' giovane non lo cambia finche' non tornano tutti."""
    box(m, Q, (0, .018, .005), (.112, .022, .009), '#C07A4A', 0, bev=.003)
    for i in range(14):
        x = -.050+.0077*i
        L = .036 if i not in (4, 9, 10) else .008
        box(m, Q, (x, .008-L/2, .005), (.0042, L, .006), '#B06C40', 1, bev=.001)
    for x in (-.03, 0, .03):
        soft(m, (x, .018, .0085), (.010, .010, .004), '#E6C48A', 2, 0, 8, 4)


def p_c54_washstand(R, w=.95, d=.42, h=.80):
    """Il lavabo della squadra: sta in piedi sui suoi quattro piedi, lo specchio e' appeso al telaio e non all'albero. L'acqua si porta su a secchi, e giu' a secchi."""
    mb = MB()
    H = 1.80
    for s in (-1, 1):
        x = s*(w/2-.035)
        box(mb, R, (x, -.032, H/2), (.055, .050, H), C54_WOOD, 2, bev=.010)
        soft(mb, (x, -.032, H-.008), (.066, .066, .060), C54_OCHRE[1], 2, 0, 14, 8, W_PAINT[1])
        turn(mb, [(0, 0, .6), (.024, 0, .7), (.030, .025, .95), (.022, .055, .85), (.030, .11, 1), (.033, .36, 1), (.024, .52, .85), (.034, .56, 1.05), (.026, .60, .9), (.032, .64, 1), (.032, h-.02, 1)], C54_GREEN[2], (x, -d+.045, 0), W_PAINT[1], 16)
        box(mb, R, (x, -d/2, .165), (.032, d-.09, .045), C54_WOOD, 1, bev=.006)
        box(mb, R, (x, -d/2, h-.075), (.026, d-.10, .085), C54_GREEN[0], 1, bev=.005)
    box(mb, R, (0, -d/2, h-.018), (w, d, .038), C54_LIGHT, 0, bev=.012)
    box(mb, R, (0, -d+.040, h-.080), (w-.12, .024, .090), C54_GREEN[0], 0, bev=.006)
    for i in range(5):                                                                             # ripiano basso a listelli
        box(mb, R, (0, lerp(-d+.055, -.075, i/4), .196), (w-.055, .066, .018), ('#96643A', '#A06C40')[i % 2], 0, bev=.005)
    box(mb, R, (0, -.022, h+.085), (w-.10, .020, .170), C54_GREEN[1], 0, bev=.006)                 # paraschizzi
    box(mb, R, (0, -.030, h+.176), (w-.10, .040, .018), C54_LIGHT, 0, bev=.005)
    curve_seg(mb, R, (-w/2+.045, -.032, H-.115), (0, -.032, H-.02), (w/2-.045, -.032, H-.115), (.062, .040), C54_WOOD, 9)
    # catino di smalto con l'acqua di stamattina
    bx, by = -.13, -.215
    with d42_cls(mb, GLAZE):
        turn(mb, [(0, .004, .5), (.085, 0, .6), (.092, .010, .8), (.125, .030, .9), (.168, .080, 1), (.182, .108, 1), (.205, .116, 1.02), (.206, .121, 1.05), (.180, .117, 1), (.160, .080, .86), (.115, .034, .78), (0, .024, .75)], '#E8DDC4', (bx, by, h), PLASTER, 34, sm=1)
        turn(mb, [(.2065, .1140, 1), (.2100, .1175, 1), (.2065, .1235, 1.1), (.196, .1225, 1)], C54_GREEN[1], (bx, by, h), PLASTER, 34)
    with d42_cls(mb, (0., .08)):
        turn(mb, [(.158, .078, .85), (.10, .0785, .95), (0, .079, 1)], '#8FB4B0', (bx, by, h), PLASTER, 36)
    for a, z, q in ((-1.9, .070, .017), (-1.3, .047, .012), (-.9, .090, .010)):                    # smalto saltato
        k = lerp(.128, .176, (z-.03)/.075)
        soft(mb, (bx+k*math.cos(a), by+k*math.sin(a), h+z-q/2), (q, q, q), '#4E403A', 2, .1, 8, 5)
    # brocca alta, stesso servizio, fascia ocra
    with put(mb, .215, -.165, h, -24):
        with d42_cls(mb, GLAZE):
            turn(mb, [(0, .004, .5), (.066, 0, .6), (.072, .012, .85), (.066, .022, .85), (.088, .070, .95), (.094, .125, 1), (.078, .185, 1), (.054, .230, .95), (.052, .262, .95), (.064, .292, 1.05), (.066, .297, 1.1), (.056, .294, .8), (.044, .255, .5), (0, .235, .4)], '#E8DDC4', reg=PLASTER, n=24, sm=1)
            turn(mb, [(.0945, .112, 1), (.0975, .118, 1), (.0975, .136, 1), (.0925, .142, 1)], C54_OCHRE[1], reg=PLASTER, n=24)
            turn(mb, [(.064, .290, 1), (.069, .294, 1), (.068, .300, 1.1), (.060, .300, 1)], C54_GREEN[1], reg=PLASTER, n=24)
            tube(mb, [(.050, 0, .272), (.105, 0, .285), (.134, 0, .230), (.122, 0, .160), (.084, 0, .118)], .0105, .0085, C54_GREEN[1], 10, PLASTER, 6)
            c54_limb(mb, [(-.050, 0, .285), (-.078, 0, .297), (-.092, 0, .306)], [(.014, .026), (.010, .019), (.005, .009)], lambda v: '#E8DDC4', 10, 3)
    # barattolo con le spazzole
    jx, jy = -.400, -.100
    jar(mb, jx, jy, h, C54_WOOL['teal'], .125, .046, .84)
    for i, (dx, dy, L, c) in enumerate(((-.030, .010, .215, '#C99A5E'), (.026, -.012, .235, '#A8683E'), (.002, .030, .200, '#E0C08A'))):
        p, q = Vector((jx+dx*.3, jy+dy*.3, h+.05)), Vector((jx+dx, jy+dy, h+L))
        rod(mb, p, q, .0062, c, .0050, 8, W_PAINT[1])
        e = (q-p).normalized()
        rod(mb, q-e*.004, q+e*.040, .0105, c, .0120, 10, W_PAINT[1])
        for j in range(16):                                                                        # setole
            t, a = R.uniform(.006, .036), R.uniform(-1.2, 1.2)
            b = q+e*t
            rod(mb, b, b+Vector((.030*math.sin(a), -.030*math.cos(a), .004)), .0016, ('#3E3028', '#E2D2B0', '#5E4030')[i], .0010, 4)
    with put(mb, .125, -.345, h, 12):                                                              # sapone d'assi e resina sul suo piattino
        soft(mb, (0, 0, 0), (.120, .080, .020), C54_WOOD, 4, .02, 16, 6, W_PAINT[1])
        soft(mb, (0, 0, .016), (.078, .050, .030), '#C9A24E', 4, .05, 14, 7)
    prop(mb, 'keepsake', 'c54_pettine', c54_comb, .355, -.330, h+.002, -18)
    # specchio di rame battuto, legato alla traversa
    mz, mr = 1.415, .168
    for s in (-1, 1):
        tube(mb, [(0, -.054, H-.045), (s*.040, -.066, H-.105), (s*.092, -.056, mz+mr*.90)], .0055, col=ROPE, n=6, reg=PLASTER, k=4)
    lash(mb, (0, -.034, H-.064), .036, (1, 0, 0), 4, .006)
    with put(mb, 0, -.050, mz, 0, 90):
        turn(mb, [(0, -.012, .6), (mr+.012, -.012, .7), (mr+.036, -.004, .9), (mr+.040, .010, 1), (mr+.020, .020, 1.05), (mr-.002, .014, .8)], C54_WOOD, reg=W_PAINT[1], n=44, wob=.03)
        with d42_cls(mb, (1., .25)):
            sheet(mb, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), .0120+.0005*math.sin(q*150+3*a)*math.sin(5*a+q*60))))(6.28318*u, mr*(1.001-.999*v)), 48, 12, PLASTER, lambda u, v: tuple(q*(1.02+.10*math.sin(6.283*u*2+1)) for q in hx('#D08A5C')), lambda u, v: (.3+.2*u, .3+.2*v))
        for i in range(12):
            a = 6.28318*i/12
            soft(mb, ((mr+.020)*math.cos(a), (mr+.020)*math.sin(a), .016), (.014, .014, .010), C54_OCHRE[2], 2, 0, 8, 5)
    for s, (c, b, L, sd) in zip((-1, 1), ((C54_WOOL['cream'], C54_WOOL['brick'], .50, 0), (C54_WOOL['ochre'], C54_WOOL['green'], .42, 2))):
        x = s*.318
        zr = H-.115+.060*(1-(x/.43)**2)
        rod(mb, (x, -.030, zr-.004), (x, -.092, zr+.010), .010, C54_LIGHT, .012, 9, W_PAINT[1])
        with put(mb, x, -.024, zr-.004):
            c54_towel(mb, .170, L, c, b, sd)
    c54_pail(mb, R, -.18, -.215, .206)
    folded(mb, R, .21, -.215, .206, .28, .24, 3, (C54_WOOL['cream'], C54_WOOL['green'], C54_WOOL['brick'], C54_WOOL['ochre']))
    return mb


# ---------- rastrelliera della neve
def c54_snowshoe(mb, R, L=.74, w=.118, c='#A8743E'):
    """Racchetta di frassino piegato a fuoco: coda legata, rete di budello, laccio di cuoio. Origine alla punta in alto, pende verso il basso."""
    n = 26
    wd = lambda s: w*max(0., math.sin(math.pi*min(1, s)**1.45))**.58 if 0 < s < 1 else 0
    side = lambda q, s, y=0.: Vector((q*max(.010, wd(s)), y, -L*(1-s)))
    tail = Vector((0, 0, -L-.085))
    path = [tail+Vector((-.009, 0, 0)), Vector((-.010, 0, -L))]+[side(-1, i/n) for i in range(2, n)]+[Vector((0, 0, 0))]+[side(1, 1-i/n) for i in range(1, n-1)]+[Vector((.010, 0, -L)), tail+Vector((.009, 0, 0))]
    tube(mb, path, .0095, col=c, n=5, reg=W_PAINT[1], k=2)
    lash(mb, (0, 0, -L-.030), .020, (0, 0, 1), 5, .005, C54_WOOL['brick'])
    for s in (.44, .74):
        rod(mb, side(-1, s), side(1, s), .0085, tuple_hex(c, .85), n=7, reg=W_PAINT[1])
    for i in range(13):
        s = .10+.066*i
        for q, y in ((-1, .003), (1, -.003)):
            if s+.10 < .98:
                rod(mb, side(q, s, y), side(-q, s+.10, y), .0022, '#E6D6B0', n=4)
    for i in range(8):
        s = .16+.10*i
        rod(mb, side(-1, s, 0), side(1, s, 0), .0020, '#D9C69A', n=4)
    box(mb, R, (0, -.012, -L*.40), (.105, .012, .050), '#6E4430', 0, bev=.004)
    for s in (-1, 1):
        tube(mb, [(s*.040, -.016, -L*.40), (s*.046, -.036, -L*.47), (s*.022, -.030, -L*.55), (s*.030, -.016, -L*.62)], .0048, col='#6E4430', n=6, reg=PLASTER, k=4)


def c54_crampon(mb, R, x, z, a=0):
    """Rampone di corda: anello doppio che abbraccia lo scarpone, due staffe di ferro con sei denti."""
    with put(mb, x, 0, z, 0, 0, a):
        for k in (0, 1):
            tube(mb, [(.052*math.cos(t)*(1+.05*k), -.012-.016*k, -.105+.098*math.sin(t)) for t in (6.28318*i/14+1.57 for i in range(15))], .0075, col=(ROPE, '#B89A62')[k], n=6, reg=PLASTER, k=1)
        for q in (-.070, -.140):
            box(mb, R, (0, -.030, q), (.122, .012, .022), IRONC, 0, bev=.003)
            for s in (-1, 0, 1):
                rod(mb, (s*.046, -.030, q), (s*.050, -.076, q-.004), .0085, '#7C8084', .0010, 6)
            for s in (-1, 1):
                lash(mb, (s*.052, -.026, q), .016, (1, 0, 0), 2, .0035)


def c54_tin(mb, x, y, z, c, s=1.):
    """Gavetta ovale col coperchio e l'archetto di filo."""
    with put(mb, x, y, z, 0, s=s), stretch(mb, 1., .66, 1.):
        turn(mb, [(0, 0, .6), (.066, 0, .7), (.074, .010, .95), (.076, .082, 1), (.080, .086, 1.05), (.081, .112, 1), (.074, .120, 1.1), (.030, .123, 1), (.010, .123, 1), (.010, .134, 1), (0, .136, 1.1)], c, reg=PLASTER, n=26)
        tube(mb, [(-.080, 0, .070), (-.098, -.050, .090), (-.070, -.122, .070), (0, -.140, .055), (.070, -.122, .070), (.098, -.050, .090), (.080, 0, .070)], .0036, col=IRONC, n=5, reg=PLASTER)


def c54_pack(mb, R):
    """Zaino a gerla: vimini a corsi, orlo legato, patta di tela cerata, cinghie e coperta arrotolata. Origine all'anello che lo regge."""
    z0, h = -.60, .47
    cx = -.105
    prof = lambda v: lerp(.105, .152, v**.8)
    with put(mb, 0, cx, z0), stretch(mb, 1., .62, 1.):
        m = 40

        def f(u, v):
            a = 6.28318*u
            q = prof(v)*(1+.030*math.sin(a*12+math.pi*int(v*11.999)))
            return Vector((q*math.cos(a), q*math.sin(a), h*v))
        for j in range(12):                                                                        # corsi intrecciati: ogni giro passa dove l'altro si nasconde
            c = hx(('#B4824A', '#A67440', '#C09058')[j % 3])
            g = lambda u, v, j=j: (lambda a, z: (lambda q: Vector((q*math.cos(a), q*math.sin(a), z)))(prof(z/h)*(1+.035*math.sin(a*11+math.pi*(j % 2)))+.0105*math.sin(math.pi*v)))(6.28318*u, h*(j+v)/12)
            sheet(mb, g, 46, 2, W_PAINT[1], lambda u, v, c=c: tuple(q*(.62+.40*math.sin(math.pi*v)) for q in c), lambda u, v: (tri_wave(u*3), .2+.6*v))
        turn(mb, [(0, .004, .4), (.104, .004, .5)][::-1], C54_DARK, reg=PLASTER, n=20)
        ring_rod(mb, (0, 0, h+.004), .154, .012, C54_DARK, 24, reg=W_PAINT[1])
        ring_rod(mb, (0, 0, .006), .106, .011, C54_DARK, 18, reg=W_PAINT[1])
        with d42_cls(mb, CLOTH_):                                                                  # patta gonfia, orlo che scende davanti
            rad = lambda v: .168*v/.7 if v < .7 else lerp(.168, .188, ((v-.7)/.3)**.5)
            sheet(mb, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), h+.012+.055*(1-(min(q, .168)/.176)**2)-(.090*max(0, -math.sin(a))**1.5+.014)*max(0, v-.7)/.3)))(6.28318*u, rad(max(.002, v))), 32, 12, PLASTER,
                  lambda u, v: tuple(q*(.92+.10*math.cos(6.283*u*5)*v) for q in hx('#C9923E' if v > .94 else '#46603A')), lambda u, v: (.2+.4*u, .2+.4*v), flip=True)
            sheet(mb, lambda u, v: Vector((.170*v*math.cos(6.28318*u), .170*v*math.sin(6.28318*u), h+.002)), 30, 1, PLASTER, .4)
    for s in (-1, 1):
        box(mb, R, (s*.060, cx-.112, z0+h-.055), (.022, .010, .115), '#7A4A30', 2, bev=.003)
        ring_rod(mb, (s*.060, cx-.120, z0+h-.105), .015, .0035, BRASS, 12, 'y')
        tube(mb, [(s*.050, cx+.085, z0+h-.02), (s*.095, cx+.060, z0+h-.12), (s*.150, cx+.010, z0+h*.55), (s*.120, cx+.040, z0+.05)], .012, col='#7A4A30', n=7, reg=PLASTER)
        tube(mb, [(s*.075, cx+.078, z0+h-.01), (s*.045, cx+.070, -.050), (0, -.040, .006)], .008, col='#7A4A30', n=6, reg=PLASTER, k=4)


def c54_harmonica(m, Q):
    """Armonica di legno: ance di corno, piastra d'ottone, consumata al centro. La suonava chi portava la gerla, per farsi sentire nella nebbia."""
    box(m, Q, (0, 0, .017), (.150, .036, .026), '#A8582E', 0, bev=.004)
    for z in (.0030, .0320):
        c54_iron(m, (0, 0, z), (.144, .038, .006), BRASS, .002)
    for i in range(9):
        box(m, Q, (-.056+.014*i, -.0170, .017), (.0085, .0040, .0135), '#3E2A20', 0, bev=.0008)
    for s in (-1, 1):
        soft(m, (s*.062, 0, .0340), (.008, .008, .004), '#8E6A2E', 2, 0, 8, 4)
    c54_flat(m, [(-.016, -.004), (.016, -.004), (0, .012)], .0355, '#46603A')


def p_c54_snow_rack(R, w=1.4, d=.25):
    """Rastrelliera della neve: sta in piedi da sola, coi bastoni nel truogolo e tutto il resto ai pioli. Da primavera la gerla e' pronta e nessuno la porta giu'."""
    mb = MB()
    H = 1.62
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.035), -.034, H/2), (.060, .056, H), C54_WOOD, 2, bev=.010)
        box(mb, R, (s*(w/2-.035), -d/2, .030), (.075, d, .060), C54_DARK, 1, bev=.012)
        curve_seg(mb, R, (s*(w/2-.035), -.058, H-.21), (s*(w/2-.035), -.080, H-.06), (s*(w/2-.035), -d+.035, H-.012), (.040, .040), C54_DARK)
    for z, t in ((H-.17, .095), (.98, .070)):
        box(mb, R, (0, -.030, z), (w-.08, .036, t), C54_WOOD, 0, bev=.010)
    for i in range(2):
        box(mb, R, (0, -.065-.122*i, H+.014), (w+.03, .118, .028), ('#A06C40', C54_LIGHT)[i], 0, bev=.008)
    # truogolo per la neve che si scioglie dalle punte; a destra una pedana a listelli per gli scarponi
    box(mb, R, (-.490, -d/2-.005, .068), (.370, d-.040, .022), '#96643A', 0, bev=.005)
    for y in (-d+.014, -.018):
        box(mb, R, (-.490, y, .095), (.390, .024, .110), C54_GREEN[2], 0, bev=.007)
    box(mb, R, (-.300, -d/2, .095), (.024, d-.052, .110), C54_GREEN[2], 1, bev=.007)
    for i in range(4):
        box(mb, R, (.198, lerp(-d-.010, -.042, i/3), .071), (.960, .058, .020), ('#96643A', '#A06C40')[i % 2], 0, bev=.005)
    box(mb, R, (.10, -d/2, .030), (.050, d, .060), C54_DARK, 1, bev=.010)
    # bastoni con la punta: posano nel truogolo, li ferma il listello a tacche
    box(mb, R, (-.545, -.145, .985), (.250, .024, .045), C54_LIGHT, 0, bev=.007)
    for x in (-.655, -.435):
        box(mb, R, (x, -.092, .985), (.026, .105, .040), C54_LIGHT, 1, bev=.006)
    for i, (x, c, b) in enumerate(((-.605, '#B4804C', 'brick'), (-.545, '#7E5232', 'ochre'), (-.485, '#C09258', 'teal'))):
        p, q = Vector((x+.010*(i-1), -.128+.030*(i % 2), .080)), Vector((x, -.098, 1.36+.045*i))
        e = (q-p).normalized()
        rod(mb, p, p+e*.075, .0025, '#8A9096', .0105, 8)
        rod(mb, p+e*.070, p+e*.115, .0150, IRONC, .0140, 10)
        rod(mb, p+e*.110, q, .0125, c, .0145, 10, W_PAINT[1])
        soft(mb, q-Vector((0, 0, .012)), (.040, .040, .036), c, 2.2, 0, 12, 7, W_PAINT[1])
        lash(mb, p.lerp(q, .88), .0165, e, 6, .0068, C54_WOOL[b])
        m = p+e*.200
        ring_rod(mb, m, .044, .0045, '#A8743E', 12, reg=W_PAINT[1])
        for a in (0, 1.571):
            rod(mb, m-Vector((.044*math.cos(a), .044*math.sin(a), 0)), m+Vector((.044*math.cos(a), .044*math.sin(a), 0)), .0026, '#E6D6B0', n=4)
    pg = lambda x, z, L=.075: (rod(mb, (x, -.036, z), (x, -.048-L, z+.018), .0105, C54_LIGHT, .0115, 9, W_PAINT[1]), soft(mb, (x, -.050-L, z+.004), (.030, .022, .030), C54_LIGHT, 2, 0, 9, 6, W_PAINT[1]))
    for x, c, a in ((-.270, '#A8743E', 1.5), (-.005, '#8E5A34', -2)):                              # racchette: la punta tonda posa sul piolo
        pg(x, H-.170)
        with put(mb, x, -.090, H-.146, 0, 0, a):
            c54_snowshoe(mb, R, .74, .118, c)
    for x, z, a in ((.190, H-.170, 5), (.190, .985, -4)):
        pg(x, z, .060)
        with put(mb, 0, -.066, 0):
            c54_crampon(mb, R, x, z-.004, a)
    pg(.455, H-.170, .055)
    with put(mb, .455, -.055, H-.160):
        c54_pack(mb, R)
    # sulla mensola: gavette, coperta arrotolata con le cinghie, armonica
    z = H+.028
    c54_tin(mb, -.560, -.125, z, '#8C9296')
    c54_tin(mb, -.380, -.125, z, COPPER, .92)
    c54_tin(mb, -.215, -.130, z, '#7E9088', .84)
    with d42_cls(mb, CLOTH_):
        for i, (r, c) in enumerate(((.082, 'brick'),)):
            rod(mb, (.165, -.120, z+r), (.600, -.120, z+r), r, C54_WOOL[c], n=26)
            for x in (.215, .550):
                rod(mb, (x-.022, -.120, z+r), (x+.022, -.120, z+r), r+.0025, C54_WOOL['cream'], n=26)
            for x, s in ((.165, -1), (.600, 1)):                                                   # la spirale della coperta si legge in testa
                P = [(x+s*.004, -.120+lerp(.010, r-.010, t)*math.cos(15*t), z+r+lerp(.010, r-.010, t)*math.sin(15*t)) for t in (j/34 for j in range(35))]
                tube(mb, P, .0045, col=C54_WOOL['cream'], n=5, reg=PLASTER, k=1)
    for x in (.290, .475):
        ring_rod(mb, (x, -.120, z+.082), .088, .0065, '#6E4430', 16, 'x')
    prop(mb, 'instrument', 'c54_armonica', c54_harmonica, .010, -.150, z+.001, 14)
    prop(mb, 'boots', 'c54_scarponi', lambda o, Q: boots(o, Q, 0, 0, 0, '#6E4430'), .490, -.112, .082, 4)
    return mb


# ---------- la giostra delle scuse
def c54_cone(mb, R, x, y, z, s=1., c='#A8703E'):
    """Pigna di cedro: a botte, squame larghe e piatte embricate. Appesa per il picciolo, origine in alto."""
    H, r = .115*s, .040*s
    pr = lambda v: r*max(.02, math.sin(math.pi*min(.985, .10+.86*v)))**.55
    turn(mb, [(pr(j/8)*.86, -H*(1-j/8), .6) for j in range(9)], tuple_hex(c, .6), (x, y, z), PLASTER, 12)
    k, n = 8, 9
    base = hx(c)
    vs, fs, cs = [], [], []
    for j in range(k):
        v = (j+.3)/k
        for i in range(n):
            a = 6.28318*(i+.5*(j % 2))/n
            hw = 3.7/n
            z0, z1 = -H*(1-v)+H*.13, -H*(1-v)-H*.045
            q0, q1 = pr(min(1, v+.12))*.84, pr(v)*1.13
            t = R.uniform(.86, 1.12)
            b = len(vs)
            vs += [(x+q0*math.cos(a-hw), y+q0*math.sin(a-hw), z+z0), (x+q0*math.cos(a+hw), y+q0*math.sin(a+hw), z+z0),
                   (x+q1*math.cos(a+hw), y+q1*math.sin(a+hw), z+z1+H*.03), (x+q1*1.05*math.cos(a), y+q1*1.05*math.sin(a), z+z1-H*.012), (x+q1*math.cos(a-hw), y+q1*math.sin(a-hw), z+z1+H*.03),
                   (x+q0*.9*math.cos(a), y+q0*.9*math.sin(a), z+z1+H*.04)]
            fs += [(b, b+4, b+3, b+2, b+1), (b+5, b+3, b+4), (b+5, b+2, b+3)]
            cs += [tuple(p*.62*t for p in base)]*2+[tuple(p*1.12*t for p in base)]*3+[tuple(p*.4 for p in base)]
    mb.add(vs, fs, [uv(PLASTER, .4, .4)]*len(vs), cs, smooth=False)
    rod(mb, (x, y, z-.008), (x, y, z+.016*s), .005*s, C54_DARK, .004*s, 6)


def c54_plume(mb, x, y, z, L, c, a=0.):
    """Penna con la rachide chiara, pende verso il basso."""
    with put(mb, x, y, z, a), tint(mb, c):
        w = lambda v: .019*max(0., math.sin(math.pi*min(1, .04+.93*v)))**.6
        both_sheet(mb, lambda u, v: Vector(((u-.5)*2*w(v), .016*math.sin(2.2*v)+.10*abs(u-.5)*w(v), -.02-L*v)), 6, 12, .0012)
        rod(mb, (0, -.002, .004), (0, .013, -.02-L*.86), .0020, '#EFE4CC', .0008, 5)


def c54_wood_bell(mb, x, y, z, s, c):
    """Campanella di legno tornito col batacchio che spunta."""
    with put(mb, x, y, z, 0, s=s):
        turn(mb, [(.021, -.044, .5), (.025, -.046, .8), (.027, -.043, 1), (.022, -.030, 1), (.018, -.014, 1), (.010, -.004, 1.05), (.005, 0, 1), (.005, .008, 1), (0, .009, 1)], c, reg=W_PAINT[1], n=12)
        turn(mb, [(0, -.012, .3), (.021, -.044, .4)], C54_DARK, reg=PLASTER, n=12)
        rod(mb, (0, 0, -.015), (0, 0, -.048), .002, ROPE, n=5)
        soft(mb, (0, 0, -.060), (.014, .014, .016), '#5E3C26', 2, 0, 8, 6)


def p_c54_cone_mobile(R, drop=.90):
    """La giostra delle scuse: una pigna per ogni cedro tagliato, una penna per il nido che c'era, undici campanelline per gli uomini. I vecchi la rifanno ogni autunno. Origine al gancio."""
    mb = MB()
    s = drop/.90
    with put(mb, s=s):
        ring_rod(mb, (0, 0, -.012), .016, .0035, ROPE, 12, 'y')
        cord = lambda p, q, c=ROPE, t=.0028: rod(mb, p, q, t, c, n=5)
        cord((0, 0, -.028), (0, 0, -.155), ROPE, .0045)
        soft(mb, (0, 0, -.170), (.040, .040, .036), C54_WOOL['brick'], 2.2, .03, 12, 8)
        r1, z1 = .245, -.330
        for k, (r, z, c) in enumerate(((r1, z1, '#A8743E'), (.128, -.560, '#8E5A34'))):              # due cerchi di vimini attorcigliato
            for q in (0, 1):
                P = []
                for i in range(41):
                    a = 6.28318*i/40
                    b = a*9+math.pi*q
                    P.append(((r+.006*math.cos(b))*math.cos(a), (r+.006*math.cos(b))*math.sin(a), z+.006*math.sin(b)))
                tube(mb, P, .0062, col=(c, tuple_hex(c, .82))[q], n=6, reg=W_PAINT[1], k=1)
        for i in range(3):
            a = 2.0944*i+.4
            cord((0, 0, -.160), (r1*math.cos(a), r1*math.sin(a), z1), ROPE, .0036)
            lash(mb, (r1*math.cos(a), r1*math.sin(a), z1), .013, (-math.sin(a), math.cos(a), 0), 4, .0030, C54_WOOL['green'])
            cord((r1*math.cos(a), r1*math.sin(a), z1), (.128*math.cos(a), .128*math.sin(a), -.560))
        cord((0, 0, -.185), (0, 0, -.715), ROPE, .0036)
        c54_cone(mb, R, 0, 0, -.725, 1.42, '#B0743C')
        for z, c in ((-.300, '#E0A040'), (-.440, C54_WOOL['teal']), (-.640, '#E0A040')):
            soft(mb, (0, 0, z-.012), (.026, .026, .024), c, 2, 0, 10, 7)
        bells = ('#C9923E', '#A8432F', '#5C7048', '#D9B27A', '#3E6E72')
        for i in range(8):                                                                         # cerchio grande: pigna, penna e campanella a turno
            a = 6.28318*i/8+.15
            x, y = r1*math.cos(a), r1*math.sin(a)
            L = (.10, .17, .07, .20, .13, .22, .08, .16)[i]
            cord((x, y, z1), (x, y, z1-L))
            if i % 2 == 0:
                c54_cone(mb, R, x, y, z1-L-.010, (1., .86, 1.06, .92)[i//2], ('#A8703E', '#8E5A34', '#B87C48', '#9A6638')[i//2])
            else:
                c54_wood_bell(mb, x, y, z1-L-.008, 1.05, bells[i//2])
                soft(mb, (x, y, z1-L*.5), (.015, .015, .014), '#E0A040', 2, 0, 8, 6)
                c54_plume(mb, x*1.02, y*1.02, z1-.004, .150, ('#E6DAC2', '#8C6A4A', '#4E6A72', '#C9A06A')[i//2], math.degrees(a)+90)
        for i in range(7):                                                                         # cerchio piccolo: le altre sette campanelle, tutte ad altezze diverse
            a = 6.28318*i/7+.3
            x, y = .128*math.cos(a), .128*math.sin(a)
            L = .045+.022*((i*3) % 7)
            cord((x, y, -.560), (x, y, -.560-L))
            c54_wood_bell(mb, x, y, -.560-L-.008, .92, bells[(i*2+1) % 5])
    return mb
