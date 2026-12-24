# ---------- Scrivenhold, dotazioni delle mura (tavola 205, muri): balista, mangano, caldaia della pece, braciere, lanterne, stendardo, bertesca, garitta.
# Tutti i pezzi hanno la STESSA origine del modulo hold_city_wall_800 (z = 0 a terra, fronte esterno y = -1,3, camminamento a 7,2, merli fino a 8,28):
# si mettono con la trasformazione del modulo, spostati solo lungo X. Le luci sono soltanto emissive.
MURI5_Y, MURI5_F, MURI5_WOOD, MURI5_DARK = 1.3, 7.21, '#7A5A40', '#5E4432'

def muri5_bar(mb, R, a, b, w=.12, h=.12, col=MURI5_WOOD):
    """Trave squadrata tra due punti qualunque."""
    a, b = Vector(a), Vector(b); d = b-a
    with tint(mb, col): plank(mb, R, (a+b)/2, (d.length, w, h), Vector((1, 0, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4(), 0)

def muri5_ball(mb, x, y, z, r, col='#9A958D'):
    with tint(mb, col): lathe(mb, [(0, 0, .6), (r*.75, r*.3, .8), (r, r, .95), (r*.75, r*1.7, 1.05), (0, r*2, 1.1)], PLASTER, c=(x, y, z), n=L3(8, 6, 5))

def muri5_ballista(R):
    """Balista su perno, punta verso -Y sopra i merli, con cesto di quadrelli."""
    mb = MB(); F = MURI5_F
    muri5_bar(mb, R, (-.62, -.1, F+.07), (.62, -.1, F+.07), .18, .14, MURI5_DARK); muri5_bar(mb, R, (0, -.72, F+.075), (0, .52, F+.075), .18, .14, MURI5_DARK)
    muri5_bar(mb, R, (0, -.1, F+.1), (0, -.1, F+1.14), .24, .24)
    for x, y in ((-.52, -.1), (.52, -.1), (0, -.62), (0, .42)): muri5_bar(mb, R, (x, y, F+.12), (x*.12, -.1+(y+.1)*.12, F+.72), .09, .09)
    a, b = Vector((0, .85, F+1.14)), Vector((0, -1.32, F+1.36)); muri5_bar(mb, R, a, b, .24, .17)
    for t in (.12, .45, .88): muri5_bar(mb, R, a.lerp(b, t-.015), a.lerp(b, t+.015), .28, .21, KIRON)
    z = F+1.40
    with tint(mb, MURI5_DARK): plank(mb, R, (0, -1.08, z-.04), (.46, .18, .30))
    tips = []
    for sg in (-1, 1):
        P_ = [Vector((sg*.16, -1.10, z)), Vector((sg*.68, -1.06, z)), Vector((sg*1.15, -.76, z))]
        muri5_bar(mb, R, P_[0], P_[1], .11, .13, MURI5_DARK); muri5_bar(mb, R, P_[1], P_[2], .085, .09, MURI5_DARK); tips.append(P_[2])
        with tint(mb, KIRON):
            for y in (-1.20, -.96): rod(mb, R, (sg*.17, y, z-.22), (sg*.17, y, z+.20), .028)
            lathe(mb, [(.06, -.06, .9), (.065, .06, 1.1), (0, .09, 1)], PLASTER, c=tuple(P_[2]), n=L3(8, 6, 4))
    cord(mb, [tips[0], Vector((0, .10, z+.06)), tips[1]], .016, ROPE)
    with tint(mb, KIRON):
        rod(mb, R, (0, .12, z+.05), (0, -1.66, z+.14), .022)
        p = [(-.07, -1.66, z+.14), (0, -1.66, z+.19), (.07, -1.66, z+.14), (0, -1.66, z+.09)]; q = (0, -1.90, z+.15)
        for i in range(4): mb.add([p[i], p[(i+1) % 4], q], [(2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [.9+.1*i]*3, smooth=False)
    with tint(mb, AWAX):
        for dx, dz in ((.07, 0), (-.07, 0), (0, .08)): mb.add([(0, .14, z+.05), (0, -.14, z+.07), (dx, .12, z+.05+dz)], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False)
    rod(mb, R, (-.34, .66, F+1.17), (.34, .66, F+1.17), .06)                                   # verricello
    with tint(mb, KIRON):
        for sg in (-1, 1):
            for k in range(4): a_ = math.pi*k/2+.4; rod(mb, R, (sg*.30, .66, F+1.17), (sg*.30, .66+.23*math.cos(a_), F+1.17+.23*math.sin(a_)), .018)
    with put(mb, 1.45, .55, F):
        with tint(mb, MURI5_WOOD): barrel(mb, R, .22, .55)
        for i in range(L3(7, 5, 3)):
            x, y = R.uniform(-.11, .11), R.uniform(-.11, .11); top = (x*1.7, y*1.7, R.uniform(.98, 1.12))
            with tint(mb, MURI5_WOOD): rod(mb, R, (x, y, .3), top, .017)
            with tint(mb, AWAX): cut_box(mb, top[0]-.035, top[0]+.035, top[1]-.006, top[1]+.006, top[2]+.02, .14)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-.65, -.8, F), (.65, .9, F+1.5)), ((1.2, .3, F), (1.7, .8, F+.6))]

def muri5_mangonel(R):
    """Piccolo mangano a torsione: telaio su pattini, braccio caricato all'indietro, mucchio di palle di pietra."""
    mb = MB(); F = MURI5_F
    for sg in (-1, 1):
        muri5_bar(mb, R, (sg*.55, -.95, F+.16), (sg*.55, 1.0, F+.16), .17, .22)
        muri5_bar(mb, R, (sg*.55, -.55, F+.2), (sg*.55, -.45, F+1.38), .15, .16)
        muri5_bar(mb, R, (sg*.55, .22, F+.24), (sg*.55, -.45, F+1.15), .12, .12)
        for y in (-.78, .78):
            with put(mb, sg*.69, y, F+.2, 90), tint(mb, MURI5_DARK): wheel(mb, R, .20, .08)
    for y, z in ((-.9, F+.16), (.9, F+.16), (-.15, F+.34)): muri5_bar(mb, R, (-.62, y, z), (.62, y, z), .15, .15, MURI5_DARK)
    muri5_bar(mb, R, (-.66, -.46, F+1.36), (.66, -.46, F+1.36), .14, .16, MURI5_DARK)
    with tint(mb, AWAX): cut_box(mb, -.24, .24, -.38, -.30, F+1.46, .22, 1., .03)              # cuscino di battuta
    for i in range(L3(7, 5, 3)):                                                               # matassa di torsione
        x = lerp(-.42, .42, i/L3(6, 4, 2)); cord(mb, [Vector((x, -.15+.13*math.cos(t), F+.34+.13*math.sin(t))) for t in (2*math.pi*k/8 for k in range(9))], .022, ROPE)
    a, b = Vector((0, -.15, F+.34)), Vector((0, 1.02, F+.92)); muri5_bar(mb, R, a, b, .13, .14)
    for t in (.3, .72): muri5_bar(mb, R, a.lerp(b, t-.025), a.lerp(b, t+.025), .16, .17, KIRON)
    with put(mb, 0, 1.08, F+.90), tint(mb, MURI5_DARK): lathe(mb, [(0, 0, .6), (.17, .04, .9), (.22, .15, 1.1), (.18, .15, .7), (0, .08, .5)], PLASTER, n=L3(10, 8, 6))
    muri5_ball(mb, 0, 1.08, F+.98, .14)
    cord(mb, [Vector((0, .82, F+.82)), Vector((0, .86, F+.5)), Vector((0, .90, F+.24))], .018, ROPE)
    for x, y, z in ((1.12, .25, 0), (1.43, .28, 0), (1.14, .57, 0), (1.45, .60, 0), (1.29, .42, .22)): muri5_ball(mb, x, y, F+z, .15)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-.75, -1.0, F), (.75, 1.3, F+1.45)), ((.95, .1, F), (1.62, .78, F+.5))]

def muri5_cauldron(R):
    """Caldaia della pece su treppiede di ferro, braci accese sotto, secchio e mestolo."""
    mb = MB(); F = MURI5_F
    with tint(mb, AST[0]):
        for i in range(8):
            a = 2*math.pi*i/8
            with put(mb, .55*math.cos(a), .55*math.sin(a), F, math.degrees(a)+90): cut_box(mb, -.22, .22, -.09, .09, .14, .16, .9+.1*(i % 2))
    embers(mb, R, 0, 0, F+.02, .85, .85, 26, .30)
    with tint(mb, '#3A3A42'): lathe(mb, [(0, .46, .5), (.30, .50, .8), (.45, .68, 1.0), (.46, .88, 1.1), (.39, 1.02, .9), (.45, 1.09, 1.25), (.37, 1.10, .7), (0, 1.00, .45)], PLASTER, c=(0, 0, F), n=L3(20, 12, 8))
    with tint(mb, '#1B1614'): lathe(mb, [(.37, 1.04, .8), (0, 1.05, 1)], PLASTER, c=(0, 0, F), n=L3(20, 12, 8))
    with tint(mb, KIRON):
        for i in range(3):
            a = 2*math.pi*i/3+.5; rod(mb, R, (.80*math.cos(a), .80*math.sin(a), F), (.06*math.cos(a), .06*math.sin(a), F+1.95), .028)
            rod(mb, R, (.43*math.cos(a), .43*math.sin(a), F+.99), (0, 0, F+1.55), .010)
        rod(mb, R, (0, 0, F+1.9), (0, 0, F+1.55), .014)
    with put(mb, 1.12, .35, F):
        with tint(mb, MURI5_DARK): barrel(mb, R, .23, .52)
        muri5_bar(mb, R, (0, 0, .40), (.18, -.10, 1.15), .045, .045)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-.7, -.7, F), (.7, .7, F+1.2)), ((.9, .12, F), (1.35, .58, F+.6))]

def muri5_brazier(R):
    """Braciere di ferro su tre gambe, fiamma sopra il filo dei merli."""
    mb = MB(); F = MURI5_F
    with tint(mb, AST[2]): cut_box(mb, -.36, .36, -.36, .36, F+.10, .11, 1.)
    with tint(mb, KIRON):
        for i in range(3):
            a = 2*math.pi*i/3+.5; c, s_ = math.cos(a), math.sin(a)
            rod(mb, R, (.33*c, .33*s_, F+.08), (.07*c, .07*s_, F+.60), .028); rod(mb, R, (.07*c, .07*s_, F+.60), (.20*c, .20*s_, F+1.05), .028)
        for r, z in ((.21, 1.05), (.34, 1.38), (.12, .62)):
            cord(mb, [Vector((r*math.cos(t), r*math.sin(t), F+z)) for t in (2*math.pi*k/12 for k in range(13))], .024, KIRON)
        for i in range(L3(10, 8, 6)):
            a = 2*math.pi*i/L3(10, 8, 6); c, s_ = math.cos(a), math.sin(a)
            rod(mb, R, (.21*c, .21*s_, F+1.05), (.34*c, .34*s_, F+1.38), .016); rod(mb, R, (.34*c, .34*s_, F+1.38), (.38*c, .38*s_, F+1.52), .012)
        lathe(mb, [(0, 1.02, .6), (.21, 1.06, .8)], PLASTER, c=(0, 0, F), n=L3(12, 8, 6))
    with tint(mb, '#FF7A1C'), fired(True): lathe(mb, [(.20, 1.08, .8), (.29, 1.30, 1.0), (.18, 1.36, 1.1), (0, 1.40, 1.15)], FIRE, c=(0, 0, F), n=L3(10, 8, 6))
    embers(mb, R, 0, 0, F+1.28, .5, .5, 18, .55)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-.36, -.36, F), (.36, .36, F+1.5))]

def muri5_beacon(R):
    """Faro sul merlo di mezzo: basetta di pietra, asta di ferro a riccioli e grande lanterna quadrata."""
    mb = MB(); y, z = -1.35, MURI5_F+1.07
    with tint(mb, AST[2]): cut_box(mb, -.30, .30, y-.28, y+.28, z+.16, .17); cut_box(mb, -.18, .18, y-.18, y+.18, z+.34, .18, .94)
    with tint(mb, KIRON):
        rod(mb, R, (0, y, z+.3), (0, y, z+1.12), .045)
        for q in range(4):
            with put(mb, 0, y, z, 90*q):
                cord(mb, [Vector((.05+.17*math.sin(t), 0, .62-.24*math.cos(t))) for t in (math.pi*k/8 for k in range(9))], .016, KIRON)
                rod(mb, R, (0, 0, .82), (.24, 0, 1.12), .016)
        cut_box(mb, -.32, .32, y-.32, y+.32, z+1.16, .06)
    with put(mb, 0, y, z+1.20): lantern_box(mb, R, .21, .29, .62)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, []

def muri5_wall_lamp(R):
    """Lanterna grande a mensola sul fronte delle mura (girata di 180 gradi va sul lato citta')."""
    mb = MB(); Y = -MURI5_Y-.04; z = 5.7
    with tint(mb, KIRON):
        cut_box(mb, -.07, .07, Y-.05, Y, z+.12, .85)
        rod(mb, R, (0, Y, z), (0, Y-.70, z), .028); rod(mb, R, (0, Y, z-.62), (0, Y-.55, z), .022)
        cord(mb, [Vector((0, Y-.22-.16*math.cos(t), z-.20+.16*math.sin(t))) for t in (1.7*math.pi*k/12 for k in range(13))], .016, KIRON)
        rod(mb, R, (0, Y-.66, z), (0, Y-.66, z-.12), .012)
    with put(mb, 0, Y-.66, z-.68): lantern_box(mb, R, .12, .18, .38)
    hidden_tuft(mb, R, -.6, 4.5)
    return mb, []

def muri5_banner(R):
    """Stendardo color ceralacca con la fiamma d'oro, su braccio di ferro a punta di lancia, perpendicolare al muro."""
    mb = MB(); Y = -MURI5_Y-.04; z = 6.45; w, h = .92, 2.7; yc = Y-.66
    with tint(mb, KIRON):
        cut_box(mb, -.07, .07, Y-.05, Y, z+.22, 1.0)
        rod(mb, R, (0, Y, z+.07), (0, yc-w/2-.20, z+.07), .030)
        cord(mb, [Vector((0, Y-.04-.46*math.sin(t), z-.66+.70*(1-math.cos(t)))) for t in (math.pi/2*k/10 for k in range(11))], .022, KIRON)
        cord(mb, [Vector((0, Y-.22+.11*math.cos(t), z-.16+.11*math.sin(t))) for t in (1.8*math.pi*k/12 for k in range(13))], .014, KIRON)
        e = yc-w/2-.20; p = [(0, e, z+.15), (.035, e, z+.07), (0, e, z-.01), (-.035, e, z+.07)]; q = (0, e-.22, z+.07)
        for i in range(4): mb.add([p[i], p[(i+1) % 4], q], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [.9+.08*i]*3, smooth=False)
    n, m = L3(14, 7, 3), L3(4, 2, 2)
    bend = lambda v: .05*math.sin(v*5)*v
    f = lambda u, v: Vector((bend(v), yc-w/2+w*u, z-h*v-(.30*(1-abs(2*u-1)) if v > .999 else 0)))
    for s_ in (1, -1):
        with tint(mb, AWAX): sheet(mb, lambda u, v: f(u, v)+Vector((.008*s_, 0, 0)), m*2, n, PLASTER, lambda u, v: .80+.22*math.sin(u*9+v*4), flip=s_ > 0)
        with tint(mb, KGOLD):
            for q in (-1, 1): sheet(mb, lambda u, v: f((.04 if q < 0 else .92)+.04*u, v*.985)+Vector((.014*s_, 0, 0)), 1, n, PLASTER, 1., flip=s_ > 0)
            flame = [(0, -.36), (.20, -.26), (.26, -.06), (.17, .14), (.15, .02), (.09, .08), (.11, .24), (.0, .46), (-.02, .24), (-.14, .10), (-.13, -.04), (-.21, .08), (-.26, -.10), (-.19, -.28)]
            cz = z-h*.42; P_ = [(bend(.42+-b/h)+.026*s_, yc+a*s_*1.05, cz+b*1.05) for a, b in flame]; c0 = (bend(.45)+.026*s_, yc, cz-.14)
            for a_, b_ in zip(P_, P_[1:]+P_[:1]): mb.add([c0, a_, b_], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [1.05]*3, smooth=False)
    hidden_tuft(mb, R, -.6, 4.5)
    return mb, []

def muri5_hoarding(R):
    """Bertesca di legno sporgente a livello del camminamento: mensole puntellate, tavolato con feritoie e sportelli illuminati, falda d'ardesia."""
    mb = MB(); F = MURI5_F; X = 1.55; yf, yb = -2.55, -1.62; top = F+1.75
    for x in (-X+.08, -.52, .52, X-.08):
        muri5_bar(mb, R, (x, yb+.55, F-.14), (x, yf-.08, F-.14), .16, .18, MURI5_DARK)
        if abs(x) > 1: muri5_bar(mb, R, (x, -1.36, F-1.55), (x, yf+.16, F-.22), .14, .15, MURI5_DARK); muri5_bar(mb, R, (x, -1.37, F-1.75), (x, -1.37, F-.2), .12, .10, MURI5_DARK)
        else:
            with tint(mb, AST[1]): cut_box(mb, x-.11, x+.11, -1.95, -1.3, F-.22, .24); cut_box(mb, x-.11, x+.11, -1.70, -1.3, F-.45, .26, .9)
    k = L3(10, 6, 3)
    for i in range(k):
        with tint(mb, MURI5_WOOD): plank(mb, R, (lerp(-X, X, (i+.5)/k), (yf+yb)/2, F-.02), (2*X/k-.015, yb-yf, .07), long=1)
    for x in (-X+.06, -.52, .52, X-.06): muri5_bar(mb, R, (x, yf, F), (x, yf, top), .12, .12, MURI5_DARK)
    for z in (F+.10, F+1.02, top-.05): muri5_bar(mb, R, (-X, yf-.03, z), (X, yf-.03, z), .09, .12, MURI5_DARK)
    for x0, x1 in ((-X+.12, -.58), (-.46, .46), (.58, X-.12)):
        n = L3(5, 3, 1); w = (x1-x0)/n
        for i in range(n):
            x = x0+w*(i+.5)
            with tint(mb, R.choice((MURI5_WOOD, '#86654A', '#6E5038'))):
                plank(mb, R, (x, yf+.02, F+.55), (w-.012, .05, .98), long=2)
                if not (n > 1 and 0 < i < n-1): plank(mb, R, (x, yf+.02, F+1.38), (w-.012, .05, .66), long=2)
        xa, xb = (x0+w, x1-w) if n > 1 else (x0, x1)
        with tint(mb, '#FFC45C'), fired(True): quad(mb, [(xa, yf+.10, F+1.07), (xb, yf+.10, F+1.07), (xb, yf+.10, top-.1), (xa, yf+.10, top-.1)], LITC, 1.)
        muri5_bar(mb, R, ((xa+xb)/2, yf+.04, F+1.05), ((xa+xb)/2, yf+.04, top-.08), .05, .05, KIRON)
        muri5_bar(mb, R, (xa, yf-.22, top-.18), (xb, yf-.22, top-.18), .05, .05, MURI5_DARK)                  # sportello ribaltato in fuori
        with tint(mb, MURI5_WOOD): plank(mb, R, ((xa+xb)/2, yf-.14, top-.12), (xb-xa, .30, .045), Matrix.Rotation(math.radians(22), 4, 'X'), 0)
        for x in (xa+.05, xb-.05):
            with tint(mb, '#24202A'): cut_box(mb, x-.03, x+.03, yf-.022, yf, F+.72, .34)
    for sg in (-1, 1):
        for i in range(L3(3, 2, 1)):
            m = L3(3, 2, 1); d = (yb-yf)/m
            with tint(mb, MURI5_WOOD): plank(mb, R, (sg*(X-.06), yf+d*(i+.5), F+.55), (.05, d-.012, .98), long=2)
        muri5_bar(mb, R, (sg*(X-.06), yf, F+1.04), (sg*(X-.06), yb, F+1.04), .10, .10, MURI5_DARK)
        muri5_bar(mb, R, (sg*(X-.06), -1.0, F+1.05), (sg*(X-.06), -1.0, F+2.45), .11, .11, MURI5_DARK)
        muri5_bar(mb, R, (sg*(X-.06), yf-.2, top-.02), (sg*(X-.06), -.9, F+2.50), .10, .12, MURI5_DARK)
    muri5_bar(mb, R, (-X, -1.0, F+2.40), (X, -1.0, F+2.40), .12, .12, MURI5_DARK)
    lo = lambda u, v: Vector((lerp(-X-.22, X+.22, u), lerp(yf-.42, -.86, v), lerp(top-.07, F+2.60, v)-.06*math.sin(math.pi*v)))
    roof_face(mb, R, lo, 'slate', AROOF, su=.44, sv=.36, T=.09)
    muri5_bar(mb, R, (-X-.24, -.86, F+2.64), (X+.24, -.86, F+2.64), .16, .12, '#2C3348')
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-X, yf, F-.3), (X, yb, F)), ((-X, yf-.05, F), (X, yf+.1, top))]

def muri5_watchpost(R):
    """Garitta pensile: torretta ottagonale di conci su mensole, a cavallo del parapetto, finestrelle accese, porta sul camminamento e cuspide blu."""
    mb = MB(); F = MURI5_F; cy = -1.72; r = 1.08; t = math.tan(math.pi/8); c8 = math.cos(math.pi/8)
    for r_, z0, z1 in ((.34, F-1.75, F-1.35), (.56, F-1.35, F-.95), (.82, F-.95, F-.55), (1.10, F-.55, F-.18), (1.20, F-.18, F+.02)):     # mensola a gradoni
        with tint(mb, AST[int(r_*7) % 3]): lathe(mb, [(r_*.82, z0, .65), (r_/c8*.94, z0+.08, .9), (r_/c8, z1-.06, 1.05), (r_/c8*.93, z1, 1.15), (0, z1, .9)], PLASTER, c=(0, cy, 0), n=8, wob=0)
    n = L3(7, 5, 1); H = 2.15
    for q in range(8):
        rz = 45*q; a = math.radians(rz)
        with put(mb, r*math.sin(a), cy-r*math.cos(a), F, rz):
            hw = r*t
            if q == 4:                                                                          # porta verso il camminamento
                with tint(mb, AST[0]):
                    for sg in (-1, 1): cut_box(mb, *sorted((sg*.33, sg*hw)), 0, .20, H, H)
                    cut_box(mb, -.33, .33, -.02, .20, H, .30)
                with tint(mb, '#FFC45C'), fired(True): quad(mb, [(-.33, .18, 0), (.33, .18, 0), (.33, .18, 1.85), (-.33, .18, 1.85)], LITC, .8)
                with tint(mb, MURI5_WOOD): plank(mb, R, (-.17, .06, .92), (.32, .06, 1.82), long=2)
                continue
            for i in range(n):
                z0, z1 = H*i/n, H*(i+1)/n
                with tint(mb, AST[(q+i) % 3]): cut_box(mb, -hw, hw, 0, .18, z1-.006, z1-z0-.006, R.uniform(.9, 1.05), .025)
            if q in (0, 2, 6): cut_win(mb, R, 0, 1.05, .34, .58, True, None, False)
            elif C.lod < 2:
                with tint(mb, '#24202A'): cut_box(mb, -.05, .05, -.012, 0, 1.6, .55)
    for z, r_ in ((F+H, 1.16), (F+H+.14, 1.26)):
        with tint(mb, AST[2]): lathe(mb, [(r_/c8*.95, z, .7), (r_/c8, z+.05, 1.05), (r_/c8*.95, z+.14, 1.15), (0, z+.14, 1)], PLASTER, c=(0, cy, 0), n=8, wob=0)
    ze, za = F+H+.24, F+H+2.45; e = 1.46/c8
    for q in range(8):
        a0, a1 = math.radians(45*q+22.5), math.radians(45*q+67.5)
        P0, P1 = Vector((e*math.sin(a0), cy-e*math.cos(a0), ze)), Vector((e*math.sin(a1), cy-e*math.cos(a1), ze))
        with tint(mb, ('#2C4684', '#35548E')[q % 2]):
            k = L3(6, 4, 1); A = Vector((0, cy, za))
            at = lambda v, P: P.lerp(A, v)-Vector((0, 0, .34*math.sin(math.pi*v)*(1-v*.4)))
            for i in range(k):
                v0, v1 = i/k, (i+1)/k*.985
                pts = [at(v0, P0)-Vector((0, 0, .05)), at(v0, P1)-Vector((0, 0, .05)), at(v1, P1), at(v1, P0)]
                mb.add(pts, [(0, 1, 2, 3)], [uv(PLASTER, .2+.5*(j in (1, 2)), .2+.5*(j > 1)) for j in range(4)], [.72, .72, 1.08, 1.08], smooth=False)
        with tint(mb, '#22345F'): rod(mb, R, P0, P0.lerp(Vector((0, cy, za)), .5)-Vector((0, 0, .15)), .035); rod(mb, R, P0.lerp(Vector((0, cy, za)), .5)-Vector((0, 0, .15)), (0, cy, za), .03)
    with tint(mb, KIRON): rod(mb, R, (0, cy, za-.1), (0, cy, za+.75), .03)
    with tint(mb, KGOLD): lathe(mb, [(0, -.10, .8), (.11, 0, 1.15), (0, .11, 1)], PLASTER, c=(0, cy, za+.25), n=8)
    with tint(mb, AWAX):
        for s_ in (1, -1): mb.add([(.006*s_, cy, za+.72), (.006*s_, cy-.62, za+.60), (.006*s_, cy, za+.46)], [(0, 1, 2) if s_ > 0 else (2, 1, 0)], [uv(PLASTER, .5, .5)]*3, [1., .9, .8], smooth=False)
    hidden_tuft(mb, R, -.6, 5.)
    return mb, [((-r, cy-r, F-.9), (r, cy+r*.2, F+H+.3)), ((-r, cy+r*.2, F), (-.36, cy+r, F+H)), ((.36, cy+r*.2, F), (r, cy+r, F+H))]

MURI5 = {"hold_muri_ballista": muri5_ballista, "hold_muri_mangonel": muri5_mangonel, "hold_muri_cauldron": muri5_cauldron, "hold_muri_brazier": muri5_brazier,
         "hold_muri_beacon": muri5_beacon, "hold_muri_wall_lamp": muri5_wall_lamp, "hold_muri_banner": muri5_banner, "hold_muri_hoarding": muri5_hoarding,
         "hold_muri_watchpost": muri5_watchpost}
