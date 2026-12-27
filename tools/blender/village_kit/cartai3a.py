# ---------- Scrivenhold, quartiere dei cartai (scrivenhold-estensione-3): tre case-bottega e l'essiccatoio della carta.
# Fronte verso -Y, 8 m di larghezza (si accostano lungo X), piano terra in calcare a y = -3,1, piani alti a graticcio sporgenti, retro a y = +3,1.
C3A_X, C3A_Y, C3A_F = 3.95, 3.1, 3.5
C3A_WOOD, C3A_PLA, C3A_PAPER, C3A_RED = '#6E4A32', ('#E6D9BC', '#D9CDB4', '#E2CFAE', '#CFC6B2'), ('#EFE4C8', '#E3D5B4', '#F4EBD4'), '#96302C'

def c3a_ashlar(mb, R, x0, x1, z0, z1, holes=(), th=.30):
    """Conci di calcare a corsi (fronte a y = 0, spessore th verso +Y). holes = [(x0, x1, davanzale, architrave)]."""
    zs = sorted({z0, z1, *[z for h in holes for z in h[2:] if z0 < z < z1]})
    for za, zb in zip(zs, zs[1:]):
        n = max(1, round((zb-za)/L3(.44, .44, 1.2)))
        for i in range(n):
            a, b = lerp(za, zb, i/n), lerp(za, zb, (i+1)/n); spans = [(x0, x1)]
            for hx0, hx1, s, t in holes:
                if s < (a+b)/2 < t: spans = [(p, q) for u, v in spans for p, q in ((u, min(v, hx0)), (max(u, hx1), v)) if q-p > .01]
            for u, v in spans:
                x = u
                while x < v-.01:
                    w = R.uniform(.55, 1.05)*L3(1, 1.6, 4.); w = v-x if v-x-w < .3 else w
                    lbox(mb, x+.006, x+w-.006, R.uniform(-.015, .012), th, a+.005, b-.005, R.choice((.93, .99, 1.04, 1.10))); x += w

def c3a_paper(mb, R, x, y, z, w=.34, d=.26, h=.16):
    """Risma di fogli."""
    n = L3(3, 2, 1)
    for i in range(n):
        with tint(mb, R.choice(C3A_PAPER)): cut_box(mb, x-w/2+R.uniform(-.012, .012), x+w/2+R.uniform(-.012, .012), y-d/2, y+d/2, z+h*(i+1)/n, h/n*.9, R.uniform(.92, 1.06), .006)

def c3a_room(mb, R, x0, x1, z0, z1, D=1.0):
    """Interno illuminato di una bottega: pareti che sfumano dalla lampada appesa agli angoli bui, scaffali con risme e vasetti."""
    cx, cz, m, TOWN_WARM[0] = (x0+x1)/2, z1-.62, L3(6, 4, 2), .55; lamp = Vector((cx, .55, cz))
    def wall(a, b, c, k):                                                                          # parete a riquadri: chiara vicino alla lampada, scura negli angoli
        P_ = lambda i, j: Vector(a)+(Vector(b)-Vector(a))*(i/m)+(Vector(c)-Vector(a))*(j/m); g = lambda p: k*(.10+.42*math.exp(-((p-lamp).length/1.25)**2))
        for i in range(m):
            for j in range(m): q = [P_(i, j), P_(i+1, j), P_(i+1, j+1), P_(i, j+1)]; town_glow(mb, [tuple(p) for p in q], [g(p) for p in q], True)
    wall((x0, D, z0), (x1, D, z0), (x0, D, z1), 1.); wall((x0, .2, z0), (x0, D, z0), (x0, .2, z1), .9); wall((x1, D, z0), (x1, .2, z0), (x1, D, z1), .9); wall((x0, D, z1), (x1, D, z1), (x0, .2, z1), .7)
    with tint(mb, '#B98A58'): quad(mb, [(x0, .05, z0), (x1, .05, z0), (x1, D, z0), (x0, D, z0)], W_NAT[1], .7)
    log_iron(mb, R, (cx, .55, z1), (cx, .55, z1-.32)); lantern(mb, R, cx, .55, z1-.32)              # la lampada che fa quella luce
    for z in ((z0+.55,) if z0 > .5 else ())+(z0+1.05, z0+1.55, z0+2.05):                            # dietro un banco anche un ripiano basso
        if z > z1-.35: continue
        with tint(mb, C3A_WOOD): plank(mb, R, ((x0+x1)/2, D-.14, z), (x1-x0-.1, .24, .05))
        x = x0+.2
        while x < x1-.25:
            if R.random() < .55: c3a_paper(mb, R, x+.12, D-.16, z+.02, .26, .2, R.uniform(.08, .24))
            elif C.lod < 2:
                with put(mb, x+.08, D-.16, z+.02), tint(mb, R.choice(('#3E5C86', '#6A4A2A', '#8C3A2E', '#4F6B4A'))): lathe(mb, [(.06, 0, .8), (.085, .08, 1.1), (.04, .16, .9), (.05, .19, 1)], PLASTER, n=L3(8, 6, 4))
            x += R.uniform(.34, .46)

def c3a_frame(mb, R, x0, x1, z0, z1, y=-.02):
    """Telaio di quercia di un vano."""
    with tint(mb, C3A_WOOD):
        for x in (x0+.06, x1-.06): plank(mb, R, (x, y, (z0+z1)/2), (.13, .18, z1-z0), long=2)
        plank(mb, R, ((x0+x1)/2, y-.04, z1+.07), (x1-x0+.36, .24, .18))

def c3a_shopfront(mb, R, x0, x1, sill=.95, top=2.6, books=False):
    """Vetrina aperta con banco sporgente carico di carta e libri."""
    c3a_room(mb, R, x0, x1, sill-.1, top, .95); c3a_frame(mb, R, x0, x1, sill, top)
    with tint(mb, C3A_WOOD): plank(mb, R, ((x0+x1)/2, -.22, sill), (x1-x0+.3, .66, .08))
    with tint(mb, '#8A5E3C'):
        for x in (x0+.05, x1-.05): plank(mb, R, (x, -.42, sill/2), (.10, .10, sill), long=2)
    x = x0+.28
    while x < x1-.2:
        if books and R.random() < .6:
            z = sill+.04
            for _ in range(R.randint(2, 4)):
                with tint(mb, R.choice(('#7A2E28', '#3A4E72', '#5E4A2A', '#3F5E45'))): cut_box(mb, x-.17, x+.17+R.uniform(-.03, .03), -.40, -.14, z+.08, .075, 1.)
                z += .08
        else: c3a_paper(mb, R, x, -.27, sill+.04, .34, .28, R.uniform(.08, .26))
        x += .46
    for i in range(L3(3, 2, 0)): c3a_paper(mb, R, lerp(x0+.3, x1-.3, i/2), -.2, 0, .46, .36, R.uniform(.18, .36))

def c3a_opendoor(mb, R, x0, x1, top=2.6):
    """Porta di bottega spalancata: interno acceso, anta aperta, tavolo con le risme, soglia."""
    c3a_room(mb, R, x0, x1, .15, top, 1.3); c3a_frame(mb, R, x0, x1, .15, top)
    lbox(mb, x0-.15, x1+.15, -.42, .06, -.1, .16, 1.08)
    w = (x1-x0)*.62
    with put(mb, x1-.08, -.02, .16, -112), put(mb, -w, 0, 0):
        plank_wall(mb, R, w, top-.22, 0, '#7F4E36', step=.22)
        with tint(mb, KIRON): [cut_box(mb, .02, w-.02, -.085, -.06, z+.09, .09, 1.) for z in (.35, top-.6)]
    with tint(mb, '#8A5E3C'):
        plank(mb, R, (x0+.55, .75, .92), (.8, .55, .07))
        for x in (x0+.22, x0+.88): plank(mb, R, (x, .75, .52), (.08, .45, .75), long=2)
    for x in (x0+.38, x0+.74): c3a_paper(mb, R, x, .72, .96, .3, .24, R.uniform(.12, .24))

def c3a_door(mb, R, x, w=1.05, h=2.35, col='#6E4330'):
    """Portoncino chiuso ad assi con bandelle, cornice e gradino (il vano va lasciato nei conci)."""
    with put(mb, x-w/2, .16, .1):
        plank_wall(mb, R, w, h-.1, 0, col, step=.21)
        with tint(mb, KIRON): [cut_box(mb, .03, w*.8, -.085, -.06, z+.08, .08, 1.) for z in (.4, h-.55)]
        with tint(mb, KGOLD): rod(mb, R, (w-.18, -.10, 1.0), (w-.18, -.10, 1.22), .022)
    c3a_frame(mb, R, x-w/2-.08, x+w/2+.08, .1, h, .0)
    lbox(mb, x-w/2-.18, x+w/2+.18, -.40, .2, -.1, .12, 1.08)

def c3a_awning(mb, R, x0, x1, z=3.12, d=.95):
    """Tendone rosso con il suo bordo a smerli, su due puntoni di legno."""
    w = x1-x0
    with put(mb, (x0+x1)/2, -.06, z): awning(mb, R, w, d, .52, C3A_RED, '#A23A32', max(4, round(w/.45)))
    with tint(mb, C3A_WOOD):
        for x in (x0+.05, x1-.05): rod(mb, R, (x, -.04, z-1.05), (x, -d-.02, z-.56), .035)
        rod(mb, R, (x0, -d-.06, z-.55), (x1, -d-.06, z-.55), .03)

def c3a_base(mb, R, x0, x1, holes, fn=None):
    """Piano terra: fronte in conci con i vani, fianchi e retro, zoccolo, marcapiano. fn(mb, R) arreda il fronte."""
    Y, F = C3A_Y, C3A_F
    with put(mb, 0, -Y, 0):
        c3a_ashlar(mb, R, x0, x1, -.3, F, holes)
        for hx0, hx1, s, t in holes: lbox(mb, hx0-.22, hx1+.22, -.05, .02, t+.14, min(F, t+.40), 1.14)
        xs = x0
        for hx0, hx1, s, t in sorted(holes)+[(x1, x1, 0, 0)]:                                        # zoccolo tra un vano e l'altro
            if hx0-xs > .1: lbox(mb, xs, hx0, -.09, .02, -.3, .42, 1.0)
            xs = hx1
        if fn: fn(mb, R)
    for x, y, rz, w in face_sides(x0, x1, -Y, Y)[1:]:
        with put(mb, x, y, 0, rz):
            with put(mb, 0, .005, 0): c3a_ashlar(mb, R, .30 if rz != 180 else 0, w-(.30 if rz != 180 else 0), -.3, F, (), .25)

def c3a_plaster(mb, R, w, h, z0, foot=.82):
    """Intonaco liscio appena mosso, piu' scuro al piede: niente rappezzi, pochi triangoli (i vani si tagliano lo stesso)."""
    sd = R.uniform(0, 50)
    sheet(mb, lambda u, v: Vector((w*u, -.025*n3((u*w+sd, 0, v*h), 1.3)*(1 if 0 < u < 1 else 0), z0+h*v)), max(1, round(w/L3(.4, 1., 2.5))), max(1, round(h/L3(.4, 1., 2.5))), PLASTER,
          lambda u, v: lerp(foot, 1, min(1, v*2.2))*(1-.08*(v > .95))*(1+.07*n3((u*w+sd, 2, v*h), 1.7)), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))

def c3a_timber(mb, R, w, h, z0, col, bays, brace):
    """Graticcio come timber_wall, con l'intonaco leggero."""
    with tint(mb, col): c3a_plaster(mb, R, w, h, z0, .88)
    xs = [w*i/bays for i in range(bays+1)]; H = z0+h
    with tint(mb, C3A_WOOD), thick(1.15):
        for z in (z0+.07, H-.09): beam(mb, R, (-.08, z), (w+.08, z), .19, .17)
        for i, x in enumerate(xs): beam(mb, R, (min(max(x, .06), w-.06), z0+.1), (min(max(x, .06), w-.06), H-.1), .17 if 0 < i < bays else .21)
        for i in brace: a, b = xs[i]+.1, xs[i+1]-.1; beam(mb, R, (a, z0+.16) if i % 2 == 0 else (b, z0+.16), (b, H-.16) if i % 2 == 0 else (a, H-.16), .14, .11)

def c3a_cheapwin(mb, R, w, h, lit):
    """Finestra di fianco o di retro: vetro e telaio, senza vano scavato."""
    if lit:
        with tint(mb, '#E9A546'), fired(True): mb.add([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.7, .3), (.5, .5), (.3, .5))], [.8, .95, 1.1, 1.], smooth=False)
    else: quad(mb, [(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], GLASS, 1.)
    with tint(mb, C3A_WOOD):
        for x in (-w/2, 0, w/2): plank(mb, R, (x, -.03, h/2), (.08 if x else .045, .08, h+.05), long=2)
        for z, t in ((0, .10), (h*.55, .045), (h, .10)): plank(mb, R, (0, -.035, z), (w+.14, .11, t))

def c3a_roof(mb, R, x0, x1, yh, zE, zR, col=HROOF, sag=0., flare=.10):
    """Come slate_gable ma senza i travetti di gronda (troppi triangoli in fila)."""
    for sg in (-1, 1):
        f = gable_f(x0, x1, sg*yh, zE, zR, sag, flare); roof_face(mb, R, f, 'slate', col, su=.50, sv=.40, T=.12)
        with tint(mb, C3A_WOOD):
            for u in (0, 1):
                P_ = [f(u, k/3)+Vector((-.04 if u == 0 else .04, 0, -.05)) for k in range(4)]; [rod(mb, R, a, b, .075) for a, b in zip(P_, P_[1:])]
    n = L3(6, 4, 2)
    with tint(mb, '#66789A'):
        for i in range(n): a, b = i/n, (i+1)/n; rod(mb, R, (lerp(x0, x1, a), 0, zR+.05+sag*(2*a-1)**2), (lerp(x0, x1, b), 0, zR+.05+sag*(2*b-1)**2), .11)

def c3a_chimney(mb, R, x, y, z0, z1, a=.32):
    """Camino in conci di calcare con cornice e due comignoli di terracotta."""
    n = max(2, round((z1-z0)/.34))
    for i in range(n): k = 1+.03*(i % 2); lbox(mb, x-a*k, x+a*k, y-a*.8*k, y+a*.8*k, lerp(z0, z1, i/n), lerp(z0, z1, (i+1)/n)-.01, .94+.1*(i % 2))
    lbox(mb, x-a-.1, x+a+.1, y-a*.8-.1, y+a*.8+.1, z1, z1+.13, 1.12)
    for dx in (-.15, .15):
        with put(mb, x+dx, y, z1+.12), tint(mb, '#C9744E'): lathe(mb, [(.11, 0, .8), (.09, .28, 1), (.12, .32, 1.1), (.08, .40, .4)], PLASTER, n=L3(8, 6, 5))

def c3a_floor(mb, R, x0, x1, z0, z1, o, col, front=(), bays=4, brace=(0, 3), sides=True, back=2, boxes=()):
    """Piano a graticcio con sporto o sul fronte: travi di solaio, quattro pareti, finestre. front = [(x, larghezza, altezza, accesa)]."""
    Y = C3A_Y; w = x1-x0; h = z1-z0
    with tint(mb, C3A_WOOD):
        n = max(2, round(w/1.0))
        for i in range(n+1):
            plank(mb, R, (lerp(x0+.15, x1-.15, i/n), -Y-o/2+.1, z0-.11), (.17, o+.34, .19), long=1)
        for x in (x0+.2, (x0+x1)/2, x1-.2): rod(mb, R, (x, -Y-.02, z0-.62), (x, -Y-o+.02, z0-.18), .06)
    quad(mb, [(x0, -Y-o, z0), (x0, 0, z0), (x1, 0, z0), (x1, -Y-o, z0)], W_NAT[1], .45)
    for q, (x, y, rz, wl) in enumerate(face_sides(x0, x1, -Y-o, Y)):
        if q % 2 and not sides: continue
        with put(mb, x, y, 0, rz):
            c3a_timber(mb, R, wl, h, z0, col, bays if q % 2 == 0 else 3, brace if q % 2 == 0 and max(brace, default=0) < bays else (0, 2))
            if q == 0:
                for i, (wx, ww, wh, lit) in enumerate(front):
                    with put(mb, wx-x0, -.07, z0+min(.9, h-wh-.3)): town_small(mb, R, ww, wh, frame=C3A_WOOD, trim=C3A_WOOD, lit=lit, box=i in boxes)
            else:
                for i in range(back if q == 2 else 1):
                    with put(mb, wl*(i+.5)/(back if q == 2 else 1), -.06, z0+.9): c3a_cheapwin(mb, R, .7, min(.95, h-1.2), R.random() < .5)

def c3a_eaves_roof(mb, R, x0, x1, yf, zE, zR, col, ends=(1, 1)):
    """Tetto con il colmo lungo X (gronda sul fronte a y = yf) e i due timpani."""
    Y = C3A_Y; yc = (yf+Y)/2; half = (Y-yf)/2
    with put(mb, 0, yc, 0): c3a_roof(mb, R, x0-.12, x1+.12, half+.42, zE-.12, zR, col, .08)
    for x, rz, e in ((x0, -90, ends[0]), (x1, 90, ends[1])):
        if e:
            with put(mb, x, yc, zE, rz):
                tri_front(mb, R, half, zR-zE-.2, C3A_PLA[0], C3A_WOOD)

def c3a_front_gable(mb, R, x0, x1, yf, zE, zR, col):
    """Tetto col timpano sul fronte: falde d'ardesia, triangolo a graticcio davanti e dietro, finestrella in cima."""
    Y = C3A_Y; hw = (x1-x0)/2; xc = (x0+x1)/2
    with put(mb, xc, 0, 0, 90): c3a_roof(mb, R, yf-.45, Y+.12, hw+.34, zE-.12, zR, col, .10)
    for y, rz in ((yf, 0), (Y, 180)):
        with put(mb, xc, y, zE, rz): tri_front(mb, R, hw, zR-zE-.2, C3A_PLA[0], C3A_WOOD)
    with put(mb, xc, yf-.08, zE+.45): town_small(mb, R, .62, .85, frame=C3A_WOOD, trim=C3A_WOOD, lit=True)
    with tint(mb, C3A_WOOD):
        log(mb, R, (xc, yf, zR-.22), (xc, yf-.62, zR-.08), .07, wob=.05, seg=1); rod(mb, R, (xc, yf-.42, zR-.3), (xc, yf-.42, zR+.55), .045)

def c3a_balcony(mb, R, x, z, w, d):
    """Balcone di quercia leggero: mensole, assito, colonnine e corrimano."""
    with tint(mb, C3A_WOOD):
        plank(mb, R, (x, -d/2, z-.05), (w, d, .10))
        for k in (-.42, 0, .42): plank(mb, R, (x+k*w, -d*.42, z-.19), (.14, d*.8, .18), long=1); rod(mb, R, (x+k*w, -.02, z-.65), (x+k*w, -d*.7, z-.22), .05)
        y = -d+.07; rod(mb, R, (x-w/2+.05, y, z+.92), (x+w/2-.05, y, z+.92), .045)
        n = 11
        for i in range(n+1): q = lerp(x-w/2+.07, x+w/2-.07, i/n); rod(mb, R, (q, y, z), (q, y, z+.92), .045 if i in (0, n) else .022)
        for sg in (-1, 1): rod(mb, R, (x+sg*(w/2-.07), y, z+.92), (x+sg*(w/2-.07), 0, z+.92), .04); rod(mb, R, (x+sg*(w/2-.07), -d/2, z), (x+sg*(w/2-.07), -d/2, z+.92), .022)

def c3a_house_a(R):
    """Bottega del cartaio: porta spalancata sul laboratorio, vetrina, tendone rosso, due piani a graticcio, gronda sul fronte con due abbaini. Circa 12 m."""
    mb = MB(); X, Y, F = C3A_X, C3A_Y, C3A_F; dz = F-3.5
    def front(mb, R):
        c3a_opendoor(mb, R, -2.9, -.9, 2.7); c3a_shopfront(mb, R, .5, 2.4, .95, 2.55); c3a_door(mb, R, 3.2, .85, 2.35)
        c3a_awning(mb, R, .3, 2.6, 3.2); wall_lamp(mb, R, -.25, 2.35); wall_lamp(mb, R, -3.5, 2.35)
    c3a_base(mb, R, -X, X, [(-2.9, -.9, -.3, 2.7), (.5, 2.4, .85, 2.55), (2.72, 3.68, -.3, 2.4)], front)
    c3a_floor(mb, R, -X, X, F, 6.4+dz, .22, C3A_PLA[0], [(-2.6, .8, 1.05, True), (-.3, 1.1, 1.05, True), (2.3, .8, 1.05, False)], 5, (0, 4), boxes=(1,))
    c3a_floor(mb, R, -X, X, 6.4+dz, 8.9+dz, .30, C3A_PLA[2], [(-1.9, .7, .9, False), (1.2, .95, .9, True)], 4, (1, 2), back=1)
    yf = -Y-.30; c3a_eaves_roof(mb, R, -X, X, yf, 8.9+dz, 11.6+dz, HROOF)
    for x, z in ((-1.9, 9.55+dz), (1.6, 9.35+dz)): hold_dormer(mb, R, x, yf+.55, z, 0, 1.15, 1.9)
    c3a_chimney(mb, R, 2.5, .9, 9.8+dz, 12.0+dz, .34)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, [((-X, -Y, -.3), (X, Y, F)), ((-X, -Y-.30, F), (X, Y, 9.2+dz))]

def c3a_bindery(R):
    """La bottega dei cartai e rilegatori in cui si entra (tavola degli interni): la casa a, 9 x 12 m e pianterreno alto 4,2."""
    global C3A_X, C3A_Y, C3A_F
    old = C3A_X, C3A_Y, C3A_F
    C3A_X, C3A_Y, C3A_F = 4.5, 6.0, 4.2
    try: return c3a_house_a(R)
    finally: C3A_X, C3A_Y, C3A_F = old

def c3a_house_b(R):
    """Casa alta del legatore: a sinistra tre piani col timpano aguzzo e il balcone, a destra un'ala bassa con la gronda. Stendardo rosso. Circa 14,5 m."""
    mb = MB(); X, Y, F = C3A_X, C3A_Y, C3A_F; xm = 1.15
    def front(mb, R):
        c3a_shopfront(mb, R, -3.25, -.75, .95, 2.6, books=True); c3a_door(mb, R, .25, 1.0, 2.45); c3a_shopfront(mb, R, 2.0, 3.35, 1.0, 2.45)
        c3a_awning(mb, R, -3.45, -.55, 3.22, 1.05); wall_lamp(mb, R, 1.3, 2.4)
    c3a_base(mb, R, -X, X, [(-3.25, -.75, .85, 2.6), (-.33, .83, -.3, 2.5), (2.0, 3.35, .9, 2.45)], front)
    c3a_floor(mb, R, -X, xm, F, 6.5, .22, C3A_PLA[1], [(-2.55, .95, 1.15, True), (-.15, .95, 1.15, True)], 4, (0, 3), back=1)
    c3a_floor(mb, R, -X, xm, 6.5, 9.4, .30, C3A_PLA[0], [(-2.6, .7, 1.0, False), (-1.4, .7, 1.75, True), (-.2, .7, 1.0, False)], 4, (0, 3), back=1)
    with put(mb, 0, -Y-.30, 0):
        c3a_balcony(mb, R, -1.4, 6.52, 2.9, .68)
    c3a_floor(mb, R, xm, X, F, 6.1, .08, C3A_PLA[3], [(2.55, .9, 1.0, True)], 2, (0, 1), back=1)
    c3a_front_gable(mb, R, -X, xm, -Y-.30, 9.4, 13.7, HROOF)
    c3a_eaves_roof(mb, R, xm-.05, X, -Y-.08, 6.1, 8.6, HROOF2, ends=(0, 1))
    hold_dormer(mb, R, 2.55, -Y+.5, 6.75, 0, 1.0, 1.9)
    with put(mb, 0, -Y-.10, 0): wall_banner(mb, R, 1.32, 6.0, 2.5, .7, -.55)
    c3a_chimney(mb, R, -2.7, 1.2, 10.6, 13.4)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, [((-X, -Y, -.3), (X, Y, F)), ((-X, -Y-.30, F), (xm, Y, 10.0)), ((xm, -Y-.08, F), (X, Y, 6.6))]

def c3a_house_c(R):
    """Bottega dell'inchiostraio: banco profondo con i vasi sotto il tendone, un solo piano alto e due timpani gemelli di altezze diverse. Circa 10 m."""
    mb = MB(); X, Y, F = C3A_X, C3A_Y, C3A_F
    def front(mb, R):
        c3a_door(mb, R, -3.0, 1.0, 2.4); c3a_shopfront(mb, R, -1.6, 1.7, 1.0, 2.65); c3a_door(mb, R, 3.05, .95, 2.35, '#56503E')
        for x in (-1.0, -.45, .1, .65, 1.2):                                                        # boccette d'inchiostro sul banco
            with put(mb, x, -.47, 1.04), tint(mb, R.choice(('#27324E', '#3A2C40', '#24404A'))): lathe(mb, [(.07, 0, .8), (.11, .08, 1.15), (.09, .16, 1.0), (.04, .20, .8), (.055, .24, 1.1)], PLASTER, n=L3(10, 7, 5))
        c3a_awning(mb, R, -1.85, 1.95, 3.24, 1.0); wall_lamp(mb, R, -2.15, 2.4); wall_lamp(mb, R, 2.25, 2.4)
    c3a_base(mb, R, -X, X, [(-3.55, -2.45, -.3, 2.45), (-1.6, 1.7, .9, 2.65), (2.52, 3.58, -.3, 2.4)], front)
    c3a_floor(mb, R, -X, X, F, 6.3, .25, C3A_PLA[2], [(-2.75, .75, 1.0, True), (-1.35, .75, 1.0, False), (1.0, .75, 1.0, True), (2.8, .75, 1.0, True)], 5, (0, 4), boxes=(0, 3))
    yf = -Y-.25
    c3a_front_gable(mb, R, -X+.05, .55, yf, 6.3, 9.7, HROOF2)
    c3a_front_gable(mb, R, .85, X-.05, yf, 6.3, 8.7, HROOF)
    with tint(mb, C3A_WOOD): plank(mb, R, (.70, yf+.1, 6.38), (.34, .3, .2))
    c3a_chimney(mb, R, .70, 1.4, 6.3, 9.4, .28)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, [((-X, -Y, -.3), (X, Y, F)), ((-X, -Y-.25, F), (X, Y, 7.2))]

def c3a_loft(R):
    """Essiccatoio: laboratorio in calcare con due archi accesi, sopra una loggia aperta su pilastri di quercia piena di fogli appesi, tetto a padiglione con lucernaio. Circa 11 m."""
    mb = MB(); X, Y, F = C3A_X, C3A_Y, C3A_F; H = 6.5
    with put(mb, 0, -Y, 0):
        lwall(mb, -X, X, -.3, F, [(-2.0, 1.05, [(-.3, 1.75)]), (1.0, 1.05, [(.9, 1.75)]), (3.05, .5, [(-.3, 2.0)])])
        for cx, hw, s, zs, door_ in ((-2.0, 1.05, -.3, 1.75, True), (1.0, 1.05, .9, 1.75, False), (3.05, .5, -.3, 2.0, True)):
            lopening(mb, R, cx, hw, s, zs, True, .45 if hw > .8 else .28, .24, not door_ or hw < .8, False, False, room='hall' if hw > .8 and door_ else True)
        with tint(mb, '#3A281C'):                                                                   # torchio da carta in controluce nell'androne
            for x in (-2.55, -1.45): cut_box(mb, x-.07, x+.07, .30, .42, 1.9, 2.2, 1.)
            for z, h in ((1.95, .16), (1.15, .12), (.55, .22)): cut_box(mb, -2.6, -1.4, .28, .42, z, h, 1.)
            rod(mb, R, (-2.0, .34, 1.1), (-2.0, .34, 1.9), .06)
        c3a_paper(mb, R, -2.0, .25, .55, .7, .2, .3)
        for cx in (-3.6, -.5, 2.2, 3.72): lbox(mb, cx-.22, cx+.22, -.14, .02, -.3, F-.3, 1.08)
        lcourse(mb, -X, X, F-.3, ((.14, .10), (.16, .22)))
        wall_lamp(mb, R, -.5, 2.3)
    for x, y, rz, wl in face_sides(-X, X, -Y, Y)[1:]:
        with put(mb, x, y, 0, rz):
            with put(mb, 0, .005, 0): c3a_ashlar(mb, R, 0, wl, -.3, F, (), .2)
    # loggia: solaio, pilastri, travi, parete arretrata
    deck(mb, R, -X, X, -Y-.2, .9, F+.05)
    quad(mb, [(-X, -Y, F-.02), (-X, Y, F-.02), (X, Y, F-.02), (X, -Y, F-.02)], W_NAT[1], .42)
    xs = [lerp(-X+.12, X-.12, i/4) for i in range(5)]
    with tint(mb, C3A_WOOD):
        for x in xs:
            for y in (-Y, .0): plank(mb, R, (x, y, (F+H)/2), (.20, .20, H-F), long=2, bev=.02)
            plank(mb, R, (x, -Y-.02, F-.08), (.18, .66, .2), long=1)
            for sg in (-1, 1):
                if -X < x+sg*.6 < X: rod(mb, R, (x, -Y, H-.75), (x+sg*.6, -Y, H-.14), .055)
        for y in (-Y, .0): plank(mb, R, (0, y, H-.08), (2*X, .24, .22))
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        rail(mb, R, (a+.1, -Y-.06, F+.1), (b-.1, -Y-.06, F+.1), .9, 3)
    for y, z in ((-2.55, H-.35), (-1.6, H-.55), (-.65, H-.3)):                                       # fili con i fogli stesi
        cord(mb, sag(Vector((-X+.15, y, z)), Vector((X-.15, y, z)), .10), .014)
        x = -3.55+R.uniform(0, .2)
        while x < 3.45:
            if y < -2. or R.random() < .65:
                with put(mb, x+.22, y, z-.40*(1-((x+.22)/X)**2)*.25-.02): cloth(mb, R, R.uniform(.42, .56), R.uniform(.68, .95), R.choice(C3A_PAPER), .04)
            x += R.uniform(.62, .74)
    with put(mb, -X, .9, 0):
        with tint(mb, C3A_PLA[1]): c3a_plaster(mb, R, 2*X, H-F, F, .75)
        with tint(mb, C3A_WOOD): [beam(mb, R, (x, F), (x, H), .16) for x in (.08, 2.0, 3.95, 5.9, 2*X-.08)]
        for x in (1.0, 4.9, 6.9):
            with put(mb, x, -.06, F+.9): c3a_cheapwin(mb, R, .8, 1.05, True)
    for sg in (-1, 1):                                                                              # fianchi: graticcio dietro, gelosie di legno davanti
        with put(mb, sg*X, .9 if sg > 0 else Y, 0, sg*90):
            with tint(mb, C3A_PLA[1]): c3a_plaster(mb, R, Y-.9, H-F, F, .8)
            with tint(mb, C3A_WOOD): beam(mb, R, (0, F+.1), (Y-.9, H-.1), .16); beam(mb, R, (0, H-.08), (Y-.9, H-.08), .2)
        with tint(mb, C3A_WOOD):
            for i in range(L3(9, 7, 4)): plank(mb, R, (sg*(X-.1), lerp(-Y+.3, -.25, i/(L3(9, 7, 4)-1)), (F+H)/2+.25), (.05, .09, H-F-.5), long=2)
    with put(mb, X, Y, 0, 180):
        with tint(mb, C3A_PLA[1]): c3a_plaster(mb, R, 2*X, H-F, F, .8)
        with tint(mb, C3A_WOOD): [beam(mb, R, (x, F), (x, H), .18) for x in (.1, 2.65, 5.25, 2*X-.1)]; beam(mb, R, (0, H-.08), (2*X, H-.08), .2)
    with tint(mb, C3A_WOOD): [plank(mb, R, (sg*(X-.02), 0, H-.02), (.2, 2*Y, .22), long=1) for sg in (-1, 1)]
    quad(mb, [(-X, -Y, H-.01), (X, -Y, H-.01), (X, Y, H-.01), (-X, Y, H-.01)], W_NAT[1], .4)
    swept_hip(mb, R, X-.3, Y, .38, H, 2.9, .48, .05, HROOF, .22, su=.46, sv=.38)
    with tint(mb, C3A_WOOD):                                                                        # lucernaio di ventilazione sul colmo
        for x in (-1.1, 0, 1.1):
            for y in (-.45, .45): plank(mb, R, (x, y, H+3.05), (.14, .14, .9), long=2)
        for y in (-.47, .47):
            for z in (H+2.85, H+3.10, H+3.35): plank(mb, R, (0, y, z), (2.3, .04, .11))
    c3a_roof(mb, R, -1.4, 1.4, .82, H+3.42, H+4.1, HROOF2)
    hidden_tuft(mb, R, 0, 1.0)
    return mb, [((-X, -Y, -.3), (X, Y, F)), ((-X, -Y, F), (X, -Y+.2, F+1.0)), ((-X, .9, F), (X, Y, H)), ((-X, -Y, H), (X, Y, H+1.6))]

CARTAI3A = {"hold_paper_house_a": c3a_house_a, "hold_paper_house_b": c3a_house_b, "hold_paper_house_c": c3a_house_c, "hold_paper_loft": c3a_loft, "hold_paper_bindery": c3a_bindery}
