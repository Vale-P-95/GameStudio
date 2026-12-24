# ---------- Scrivenhold, quartiere dei cartai (estensione, tavola 3): arredi e strutture del cortile. Tini, canale, ruota, stenditoi, stracci, risme.
C3B_WOOD, C3B_WOOD2, C3B_PAPER, C3B_PULP = '#7A5236', '#5E3F2A', '#E9DDC0', '#DCD6C2'
C3B_RAGS = ('#C9BCA0', '#B5A686', '#8E8A84', '#4E5E82', '#8A3E36', '#D8CDB4')
C3B_HUB, C3B_R, C3B_HW = 1.75, 2.0, .48                                                        # ruota: quota del mozzo sul pelo dell'acqua, raggio, mezza larghezza

def c3b_water(mb, x0, x1, y0, y1, z, sd=0., nu=16, nv=5):
    """Pelo dell'acqua (o della pasta) piatto, filetti chiari nei colori dei vertici."""
    o = getattr(mb, 't', None); mb.t = None
    def col(u, v):
        q = min(1., max(0., n3((u*(x1-x0)*1.3, v*(y1-y0)*3., sd), 1.)*1.7-.25))
        return tuple(lerp(a, b, q) for a, b in zip((.10, .22, .34), (.42, .60, .72)))
    sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(y0, y1, v), z+.012*n3((u*9, v*5, sd+3), 1.))), L3(nu, nu//2, 2), L3(nv, 3, 1), PLASTER, col, lambda u, v: (tri_wave(u*3), v))
    mb.t = o

def c3b_sheet(mb, R, w, h, col=C3B_PAPER):
    """Foglio bagnato appeso dal bordo alto (z = 0), due facce, appena imbarcato."""
    sd = R.uniform(0, 6.3); bow = R.uniform(.015, .04); skew = R.uniform(-.025, .025)
    f = lambda u, v: Vector((w*(u-.5)+skew*(1-v), bow*math.sin(2.6*(1-v)+sd)*(1-v)+.008*math.sin(u*7+sd), -h*(1-v)+.012*math.sin(u*5+sd)*(1-v)))
    with tint(mb, col):
        for fl in (False, True):
            sheet(mb, lambda u, v: f(u, v)+Vector((0, .006 if fl else 0, 0)), L3(4, 2, 1), L3(5, 3, 1), PLASTER, lambda u, v: .80+.20*v+.05*math.sin(u*5+sd), flip=fl)

def c3b_block(mb, R, x0, x1, y0, y1, z0, z1, n=1, k=1.):
    """Fila di conci di calcare lungo X, giunti di un dito."""
    for i in range(n):
        a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n)
        lbox(mb, a+.006, b-.006, y0, y1, z0, z1, k*R.uniform(.92, 1.08))

def c3b_plank(mb, R, a, b, c, col=C3B_WOOD, long=0, rot=None):
    with tint(mb, col): plank(mb, R, c, (a, b[0], b[1]) if isinstance(b, tuple) else (a, b, .06), rot, long=long)

def c3b_beam(mb, R, p, q, r=.055, col=C3B_WOOD):
    with tint(mb, col): log(mb, R, p, q, r, r*.92, wob=.05, seg=1)

def c3b_bucket(mb, R, x, y, z=0, liquid=C3B_PULP):
    with put(mb, x, y, z): barrel(mb, R, .17, .30, liquid=liquid)

def c3b_mould(mb, R, x, y, z, rz=0, rx=0):
    """Forma da carta: telaio di legno con la rete chiara."""
    with put(mb, x, y, z, rz, rx):
        with tint(mb, C3B_WOOD):
            for s in (-1, 1): plank(mb, R, (0, s*.24, 0), (.66, .05, .045)); plank(mb, R, (s*.31, 0, 0), (.05, .48, .045), long=1)
        with tint(mb, '#C8B88E'):
            quad(mb, [(-.29, -.22, .006), (.29, -.22, .006), (.29, .22, .006), (-.29, .22, .006)], PLASTER, 1.)
            quad(mb, [(-.29, .22, -.006), (.29, .22, -.006), (.29, -.22, -.006), (-.29, -.22, -.006)], PLASTER, .7)
        if C.lod == 0:
            for i in range(7): rod(mb, R, (-.26+i*.087, -.22, .012), (-.26+i*.087, .22, .012), .004)

def c3b_vat_stone(R):
    """Tino di calcare per la pasta, 2,4 x 1,3 m, orlo a 0,95: forma da carta, pala, asse di scolo, secchi."""
    mb = MB(); X, Y, T = 1.15, .60, .17
    c3b_block(mb, R, -X-.08, X+.08, -Y-.08, Y+.08, -.05, .14, 3, .95)
    for j, (z0, z1) in enumerate(((.14, .50), (.50, .84))):
        for y0, y1 in ((-Y, -Y+T), (Y-T, Y)): c3b_block(mb, R, -X, X, y0, y1, z0, z1, 3+j)
        for x0, x1 in ((-X, -X+T), (X-T, X)): c3b_block(mb, R, x0, x1, -Y+T, Y-T, z0, z1)
    for y0, y1 in ((-Y-.05, -Y+T+.02), (Y-T-.02, Y+.05)): c3b_block(mb, R, -X-.05, X+.05, y0, y1, .84, .95, 4, 1.14)
    for x0, x1 in ((-X-.05, -X+T+.02), (X-T-.02, X+.05)): c3b_block(mb, R, x0, x1, -Y+T+.02, Y-T-.02, .84, .95, 1, 1.14)
    with tint(mb, C3B_PULP): sheet(mb, lambda u, v: Vector((lerp(-X+T, X-T, u), lerp(-Y+T, Y-T, v), .80+.022*n3((u*7, v*4, 2), 1.))), L3(14, 7, 2), L3(7, 4, 1), PLASTER, lambda u, v: .82+.18*n3((u*11, v*8, 5), 1.), lambda u, v: (u, v))
    for y in (-.20, .20): c3b_beam(mb, R, (.15, y, .975), (X+.05, y, .975), .026)                        # staggi che reggono la forma
    c3b_mould(mb, R, .62, 0, 1.02, 4)
    c3b_beam(mb, R, (-.55, .05, .55), (-.92, .34, 1.55), .030); c3b_plank(mb, R, .24, (.05, .22), (-.55, .05, .66), C3B_WOOD2, rot=Matrix.Rotation(math.radians(-40), 4, 'Z'))
    c3b_mould(mb, R, -.45, -Y-.20, .36, 0, 72)
    c3b_bucket(mb, R, X+.34, -.22); c3b_bucket(mb, R, X+.30, .30, liquid='#4A6478')
    return mb, [((-X-.08, -Y-.08, 0), (X+.08, Y+.08, .95)), ((X+.12, -.42, 0), (X+.52, .50, .32))]

def c3b_vat_wood(R):
    """Tino tondo di doghe cerchiate di ferro, diametro 1,6 m: pasta, bastone da rimescolare, sgabello e secchio."""
    mb = MB(); r, H = .76, .92; n = L3(22, 14, 8)
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        with put(mb, r*math.cos(a), r*math.sin(a), 0, math.degrees(a)+90), tint(mb, C3B_WOOD if i % 3 else C3B_WOOD2):
            plank(mb, R, (0, 0, H/2+.04+R.uniform(-.012, .012)), (2*math.pi*r/n+.006, .065, H-.04), long=2)
    for z in (.20, .76):
        with tint(mb, KIRON): lathe(mb, [(r+.038, z-.035, .8), (r+.050, z, 1.1), (r+.038, z+.035, .8)], IRON, n=n)
    with tint(mb, C3B_PULP): lathe(mb, [(r-.02, H-.14, .72), (r*.55, H-.12, .95), (.14, H-.13, 1.), (0, H-.11, .9)], PLASTER, n=n, wob=.02)
    c3b_beam(mb, R, (.12, -.05, H-.3), (.95, .42, H+.72), .030)
    with put(mb, -1.12, -.20, 0):
        with tint(mb, C3B_WOOD): lathe(mb, [(0, .40, .8), (.19, .40, 1), (.20, .46, 1.1), (0, .47, 1)], WOODS[1], n=L3(10, 7, 5))
        for i in range(3): a = 2.1*i; c3b_beam(mb, R, (.20*math.cos(a), .20*math.sin(a), 0), (.09*math.cos(a), .09*math.sin(a), .42), .028, C3B_WOOD2)
    c3b_bucket(mb, R, .62, -.88)
    return mb, [((-.80, -.80, 0), (.80, .80, H)), ((-1.34, -.42, 0), (-.90, .02, .47))]

def c3b_channel(R):
    """Tratto di canale di calcare lungo 4 m in X (si affianca a passo 4), largo 1,2: sponde a 0,55, acqua a 0,40, paratoia di quercia e catena di deflusso."""
    mb = MB(); L, Y, T = 2.0, .60, .24
    c3b_block(mb, R, -L, L, -Y, Y, -.20, .10, 4, .62)
    for y0, y1 in ((-Y, -Y+T), (Y-T, Y)):
        c3b_block(mb, R, -L, L, y0, y1, .10, .42, 5)
        c3b_block(mb, R, -L, L, y0-.04, y1+.04, .42, .55, 4, 1.14)
    c3b_water(mb, -L, L, -Y+T-.01, Y-T+.01, .40, 7., 24)
    for y in (-Y+T+.035, Y-T-.035): c3b_plank(mb, R, .09, (.07, .98), (.55, y, .59), C3B_WOOD2, long=2)
    c3b_beam(mb, R, (.55, -Y+.10, 1.06), (.55, Y-.10, 1.06), .05, C3B_WOOD2)
    for i, z in enumerate((.56, .72)): c3b_plank(mb, R, .05, (.50, .155), (.55, 0, z), C3B_WOOD if i else C3B_WOOD2, long=1)
    with tint(mb, KIRON):
        rod(mb, R, (.55, 0, .78), (.55, 0, 1.22), .016)
        cord(mb, [Vector((.55+.13*math.cos(a), 0, 1.22+.13*math.sin(a))) for a in (2*math.pi*i/10 for i in range(11))], .016, KIRON)
    return mb, [((-L, -Y-.04, 0), (L, Y+.04, .55))]

def c3b_ring(mb, R, r, y, th, wd, col):
    n = L3(20, 14, 10)
    with tint(mb, col):
        for i in range(n):
            a = 2*math.pi*(i+.5)/n
            plank(mb, R, (math.cos(a)*r, y, math.sin(a)*r), (2*math.tan(math.pi/n)*r+.02, th, wd), Matrix.Rotation(-a+math.pi/2, 4, 'Y'), bev=.012)

def c3b_wheel(R):
    """Rotore della ruota ad acqua, diametro 4,3 m, largo 1: piano XZ, asse lungo Y, origine al mozzo (puo' girare). Ruota dentata davanti."""
    mb = MB(); r, w = C3B_R, C3B_HW
    for y in (-w, w):
        c3b_ring(mb, R, r*.94, y, .09, .22, C3B_WOOD); c3b_ring(mb, R, r*.56, y, .07, .12, C3B_WOOD2)
        for i in range(8):
            a = 2*math.pi*i/8; c3b_beam(mb, R, (.2*math.cos(a), y, .2*math.sin(a)), (r*.93*math.cos(a), y, r*.93*math.sin(a)), .06, C3B_WOOD2)
    k = L3(20, 20, 10)
    for i in range(k):
        a = 2*math.pi*i/k
        with tint(mb, C3B_WOOD if i % 2 else '#6C4830'):
            plank(mb, R, (math.cos(a)*r*1.01, 0, math.sin(a)*r*1.01), (.38, 2*w+.14, .06), Matrix.Rotation(-a, 4, 'Y'), long=1)
            plank(mb, R, (math.cos(a+.07)*r*.88, 0, math.sin(a+.07)*r*.88), (.05, 2*w-.04, .24), Matrix.Rotation(-a+math.pi/2+.9, 4, 'Y'), long=1)
    c3b_beam(mb, R, (0, -1.22, 0), (0, 1.12, 0), .14, C3B_WOOD2)
    with put(mb, 0, 0, 0, 0, 90), tint(mb, KIRON):
        for z in (-w-.06, w+.06): lathe(mb, [(.20, z-.07, .7), (.27, z, 1.1), (.20, z+.07, .7)], IRON, n=L3(14, 10, 8))
    with tint(mb, KIRON):                                                                          # ruota dentata sull'asse, fuori dalla spalla davanti
        cord(mb, [Vector((.40*math.cos(a), -1.17, .40*math.sin(a))) for a in (2*math.pi*i/18 for i in range(19))], .045, KIRON)
        for i in range(L3(18, 12, 8)):
            a = 2*math.pi*i/L3(18, 12, 8); plank(mb, R, (.47*math.cos(a), -1.17, .47*math.sin(a)), (.11, .09, .07), Matrix.Rotation(-a, 4, 'Y'))
        for i in range(4): a = math.pi*(i+.5)/2; rod(mb, R, (0, -1.17, 0), (.40*math.cos(a), -1.17, .40*math.sin(a)), .028)
    return mb, []

def c3b_wheel_frame(R):
    """Spalle di calcare della ruota: z = 0 il pelo dell'acqua, appoggi a 1,75; il rotore hold_cartai_wheel va in (0, 0, 1,75)."""
    mb = MB(); boxes = []
    for s in (-1, 1):
        y0, y1 = sorted((s*.66, s*1.08))
        for j, (z0, z1) in enumerate(((-1.0, -.56), (-.56, -.12), (-.12, .32), (.32, .76), (.76, 1.20))):
            hw = .66-.035*j; cut = R.uniform(-.14, .14)
            for a, b in ((-hw, cut), (cut, hw)): lbox(mb, a+.004, b-.004, y0, y1, z0+.004, z1-.004, R.uniform(.90, 1.02))
        c3b_block(mb, R, -.72, .72, y0-.07, y1+.07, -.14, .02, 2, 1.10)
        c3b_block(mb, R, -.58, .58, y0-.06, y1+.06, 1.20, 1.36, 2, 1.14)
        c3b_plank(mb, R, .54, (.38, .26), (0, (y0+y1)/2, 1.48), C3B_WOOD2)
        with tint(mb, KIRON):
            cord(mb, [Vector((-.19*math.cos(a), (y0+y1)/2, C3B_HUB+.19*math.sin(a))) for a in (math.pi*i/8 for i in range(9))], .030, KIRON)
            for x in (-.20, .20): rod(mb, R, (x, (y0+y1)/2, 1.36), (x, (y0+y1)/2, C3B_HUB), .025)
        boxes.append(((-.72, y0-.06, -1.0), (.72, y1+.06, 1.9)))
    return mb, boxes

def c3b_rack(R):
    """Stenditoio a cavalletto, 1,5 m di fronte e 2,55 di altezza: tre stanghe con due fogli ciascuna, su piedi a slitta."""
    mb = MB(); W = .72
    for s in (-1, 1):
        x = s*W
        c3b_beam(mb, R, (x, 0, .06), (x, 0, 2.52), .052)
        c3b_beam(mb, R, (x, -.46, .055), (x, .46, .055), .055, C3B_WOOD2)
        for y in (-.40, .40): c3b_beam(mb, R, (x, y, .08), (x, 0, .72), .034, C3B_WOOD2)
    c3b_beam(mb, R, (-W-.06, 0, .30), (W+.06, 0, .30), .034, C3B_WOOD2)
    for z in (2.38, 1.70, 1.02):
        c3b_beam(mb, R, (-W-.13, 0, z), (W+.13, 0, z), .030)
        for s in (-1, 1):
            w, h = R.uniform(.50, .56), R.uniform(.52, .58); x = s*.33+R.uniform(-.02, .02)
            with put(mb, x, -.045, z-.035): c3b_sheet(mb, R, w, h)
            for dx in (-w*.36, w*.36):
                with tint(mb, C3B_WOOD2): plank(mb, R, (x+dx, -.040, z-.01), (.035, .09, .085), long=2)
    return mb, [((-W-.13, -.46, 0), (W+.13, .46, 2.55))]

def c3b_line(R):
    """Filo dei fogli tra due case, 6 m lungo X, z = 0 il filo alle estremita': otto fogli appesi con mollette."""
    mb = MB(); zz = lambda x: -.26*(1-(x/3.)**2)
    cord(mb, [Vector((x, 0, zz(x))) for x in (-3+6*i/18 for i in range(19))], .013, ROPE)
    for i in range(8):
        x = -2.45+i*.70+R.uniform(-.04, .04); w, h = R.uniform(.44, .54), R.uniform(.56, .70)
        with put(mb, x, 0, zz(x)-.006, R.uniform(-6, 6), 0, -math.degrees(math.atan(.52*x/9))):
            c3b_sheet(mb, R, w, h, C3B_PAPER if i % 3 else '#DDD0AE')
            for dx in (-w*.36, w*.36):
                with tint(mb, C3B_WOOD): plank(mb, R, (dx, 0, 0), (.032, .045, .095), long=2)
    return mb, []

def c3b_scrap(mb, R, x, y, z, s, col):
    """Straccio buttato: telo spiegazzato a due facce."""
    sd = R.uniform(0, 9); w, d = s*R.uniform(.9, 1.4), s*R.uniform(.6, 1.0)
    f = lambda u, v: Vector((w*(u-.5)*(1+.25*math.sin(v*4+sd)), d*(v-.5)*(1+.2*math.sin(u*5+sd)), s*.16*math.sin(u*6+sd)*math.sin(v*5+sd*2)-s*.55*max(0, abs(u-.5)*2-.55)**2))
    with put(mb, x, y, z, R.uniform(0, 360)), tint(mb, col):
        for fl in (False, True): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .008 if fl else 0)), L3(5, 3, 2), L3(4, 2, 1), PLASTER, lambda u, v: .72+.28*math.sin(u*6+sd)**2, flip=fl)

def c3b_wicker(mb, R, x, y, r=.34, h=.42, k=16):
    """Cesto di vimini colmo di stracci."""
    with put(mb, x, y, 0):
        prof = [(r*.70, 0, .6)]
        for i in range(L3(6, 3, 2)):
            m = L3(6, 3, 2); a, b = h*i/m, h*(i+1)/m; rr = lerp(r*.76, r, (i+.5)/m)
            prof += [(rr*.96, a+.004, .6), (rr*1.05, (a+b)/2, 1.1 if i % 2 else .92), (rr*.96, b-.004, .6)]
        with tint(mb, '#A87C46'):
            lathe(mb, prof+[(r*1.07, h+.02, 1.1), (r*.90, h+.03, .8), (r*.82, h*.7, .4), (0, h*.65, .3)], WOODS[1], n=L3(16, 10, 7), rep=6)
        for i in range(L3(k, k//2, 4)):
            a = 2.4*i; d = r*.55*((i+.5)/k)**.5
            c3b_scrap(mb, R, d*math.cos(a), d*math.sin(a), h+.01+.12*(1-d/r)+R.uniform(-.02, .03), r*.80, R.choice(C3B_RAGS))
        c3b_scrap(mb, R, r*.92, -r*.2, h-.02, r*.85, R.choice(C3B_RAGS))

def c3b_rag_basket(R):
    mb = MB(); c3b_wicker(mb, R, 0, 0, .38, .48, 18)
    for x, y in ((.52, -.18), (-.38, -.42)): c3b_scrap(mb, R, x, y, .035, .30, R.choice(C3B_RAGS))
    return mb, [((-.40, -.40, 0), (.40, .40, .65))]

def c3b_rag_pile(R):
    """Balle di stracci legate, mucchio sciolto e una cesta: circa 2,4 x 1,4 m."""
    mb = MB()
    for x, y, s, col in ((-.80, .25, 1.35, '#C9B48A'), (-.30, .36, 1.20, '#B8A47E'), (-.66, -.20, .95, '#D6C6A0')): sack(mb, R, x, y, s, col)
    for i in range(L3(46, 22, 8)):
        a = 2.4*i; t = ((i+.5)/L3(46, 22, 8))**.5
        c3b_scrap(mb, R, .25+.55*t*math.cos(a), -.05+.40*t*math.sin(a), .05+.42*(1-t*t)+R.uniform(-.02, .02), .36, R.choice(C3B_RAGS))
    with tint(mb, '#A99C80'): boulder(mb, R, (.25, -.05, .10), (1.0, .72, .50), .14)
    c3b_wicker(mb, R, 1.12, .18, .30, .40, 12)
    return mb, [((-1.12, -.45, 0), (.85, .65, .65)), ((.80, -.14, 0), (1.44, .50, .55))]

def c3b_ream(mb, R, x, y, z, w=.46, d=.34, h=.09, rz=0, tie=True):
    """Risma: fogli chiari con le righe dei quinterni sul taglio, spago a croce."""
    with put(mb, x, y, z, rz):
        k = L3(4, 2, 1)
        for i in range(k):
            a, b = h*i/k, h*(i+1)/k; dx, dy = R.uniform(-.008, .008), R.uniform(-.008, .008)
            with tint(mb, C3B_PAPER if i % 2 else '#D6C9A6'): cut_box(mb, dx-w/2, dx+w/2, dy-d/2, dy+d/2, b, b-a-.002, 1., .006)
        if tie and C.lod < 2:
            with tint(mb, '#8A6A40'):
                cut_box(mb, -.012, .012, -d/2-.012, d/2+.012, h+.008, h+.008, 1., .003); cut_box(mb, -w/2-.012, w/2+.012, -.012, .012, h+.010, h+.010, 1., .003)

def c3b_reams(R):
    """Risme impilate su una pedana, 1,3 x 0,9 m, con un peso di calcare."""
    mb = MB()
    for y in (-.34, 0, .34): c3b_plank(mb, R, 1.28, (.10, .08), (0, y, .045), C3B_WOOD2)
    for i in range(5): c3b_plank(mb, R, .23, (.86, .045), (-.52+i*.26, 0, .108), long=1)
    for x, y, n in ((-.36, -.19, 7), (.14, -.20, 5), (.46, .16, 3), (-.34, .20, 6), (.13, .19, 8)):
        for j in range(n if C.lod < 2 else n//2+1):
            h = .09 if C.lod < 2 else .09*n/(n//2+1)
            c3b_ream(mb, R, x+R.uniform(-.012, .012), y+R.uniform(-.012, .012), .132+j*h, .45, .34, h-.006, R.uniform(-4, 4), j == n-1 or j % 3 == 1)
    lbox(mb, -.50, -.22, -.29, -.09, .76, .87, 1.1)
    return mb, [((-.65, -.45, 0), (.65, .45, .86))]

def c3b_table(R):
    """Banco di cernita, 1,8 x 0,8 m, piano a 0,86: risme, fogli sciolti e altre risme sotto."""
    mb = MB()
    for i in range(3): c3b_plank(mb, R, 1.80, (.262, .075), (0, -.265+i*.265, .822))
    for x in (-.78, .78):
        for y in (-.30, .30): c3b_beam(mb, R, (x, y, 0), (x, y, .80), .052, C3B_WOOD2)
        c3b_beam(mb, R, (x, -.30, .24), (x, .30, .24), .036, C3B_WOOD2)
    for y in (-.30, .30): c3b_beam(mb, R, (-.78, y, .24), (.78, y, .24), .036, C3B_WOOD2)
    c3b_plank(mb, R, 1.52, (.56, .05), (0, 0, .285), C3B_WOOD2)
    for x, y, n in ((-.60, .10, 4), (-.08, .14, 2), (.60, -.02, 5)):
        for j in range(n): c3b_ream(mb, R, x+R.uniform(-.015, .015), y, .862+j*.072, .42, .32, .066, R.uniform(-6, 6), j == n-1)
    for i in range(L3(6, 4, 2)): c3b_ream(mb, R, -.02+R.uniform(-.03, .03), -.18+R.uniform(-.02, .02), .862+i*.008, .40, .30, .006, R.uniform(-14, 14), False)
    for x, n in ((-.45, 3), (.30, 4)):
        for j in range(n): c3b_ream(mb, R, x, 0, .312+j*.085, .46, .34, .08, R.uniform(-5, 5))
    return mb, [((-.90, -.40, 0), (.90, .40, .86))]

CARTAI3B = {"hold_cartai_vat_stone": c3b_vat_stone, "hold_cartai_vat_wood": c3b_vat_wood, "hold_cartai_channel": c3b_channel,
            "hold_cartai_wheel": c3b_wheel, "hold_cartai_wheel_frame": c3b_wheel_frame, "hold_cartai_rack": c3b_rack, "hold_cartai_line": c3b_line,
            "hold_cartai_rag_basket": c3b_rag_basket, "hold_cartai_rag_pile": c3b_rag_pile, "hold_cartai_reams": c3b_reams, "hold_cartai_table": c3b_table}
