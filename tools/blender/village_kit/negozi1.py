# ---------- Scrivenhold, botteghe a piano terra (tavola scrivenhold-dettagli-1-negozi): cinque vetrine da addossare a una facciata esistente.
# Muro su y = 0, sporgenza massima 0,9 m, larghe 3,5 m, alte circa 3,4 m, origine a terra al centro. Porte chiuse e finte: dietro c'e' la facciata.
NG1_WOOD, NG1_DARK, NG1_PLASTER, NG1_BLUE, NG1_RED = '#86603F', '#5E412E', '#D9C39C', '#2E4470', '#8E2A2A'

def ng1_box(mb, col, x0, x1, y0, y1, z0, z1, k=1.):
    with tint(mb, col): cut_box(mb, x0, x1, y0, y1, z1, z1-z0, k, min(.012, (z1-z0)*.2))

def ng1_turn(mb, col, x, y, z, prof, n=8):
    with tint(mb, col): lathe(mb, prof, PLASTER, (x, y, z), n=L3(n, 6, 4))

def ng1_bottle(mb, x, y, z, col, s=1.):
    ng1_turn(mb, col, x, y, z, [(0, 0, .6), (.048*s, .005, .8), (.052*s, .10*s, 1.1), (.018*s, .15*s, .9), (.018*s, .19*s, 1.), (0, .195*s, .7)], 7)

def ng1_jar(mb, x, y, z, col, s=1., lid=KGOLD):
    ng1_turn(mb, col, x, y, z, [(0, 0, .6), (.06*s, .01, .9), (.064*s, .11*s, 1.1), (.04*s, .135*s, .8)], 8)
    ng1_turn(mb, lid, x, y, z+.135*s, [(.046*s, 0, .9), (.046*s, .025*s, 1.15), (0, .04*s, 1)], 8)

def ng1_lamp_oil(mb, x, y, z, s=1.):
    """Lume a olio d'ottone col vetro acceso."""
    ng1_turn(mb, KGOLD, x, y, z, [(0, 0, .6), (.075*s, .01, .9), (.04*s, .05*s, 1.1), (.065*s, .08*s, .9)], 8)
    with tint(mb, '#FFB24A'), fired(True): lathe(mb, [(.052*s, .08*s, 1), (.062*s, .15*s, 1.15), (.03*s, .21*s, 1)], FIRE, (x, y, z), n=L3(8, 6, 4))
    ng1_turn(mb, KGOLD, x, y, z+.21*s, [(.042*s, 0, .9), (.02*s, .04*s, 1.1), (0, .07*s, 1)], 8)

def ng1_lantern(mb, R, x, y0, z):
    """Braccio di ferro dal pilastro (faccia a y0) con lanterna accesa appesa sotto; z = attacco del braccio."""
    y = -.73
    with tint(mb, KIRON):
        rod(mb, R, (x, y0+.02, z), (x, y-.04, z), .018); rod(mb, R, (x, y0+.02, z-.24), (x, y+.05, z-.01), .012); rod(mb, R, (x, y, z), (x, y, z-.08), .008)
    with put(mb, x, y, z-.46, s=.95): lantern_box(mb, R, .085, .115, .22)

def ng1_banner(mb, R, x, z, emblem, h=1.15, w=.40, y=-.49):
    """Stendardo rosso a coda, di fronte, con bordo e simbolo d'oro."""
    with tint(mb, KIRON): rod(mb, R, (x-w/2-.06, y, z), (x+w/2+.06, y, z), .018); rod(mb, R, (x, y, z), (x, y+.09, z+.02), .014)
    n, m = L3(8, 4, 2), L3(8, 4, 2)
    f = lambda u, v: Vector((x+w*(u-.5), y-.01+.018*math.sin(u*7+x)*v, z-h*v-(.13*(1-abs(2*u-1)) if v > .999 else 0)))
    with tint(mb, NG1_RED):
        for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+Vector((0, .008 if fl else 0, 0)), n, m, PLASTER, lambda u, v: .84+.2*math.sin(u*8+v*3), flip=fl)
    for sg in (-1, 1): ng1_box(mb, KGOLD, x+sg*(w/2-.035)-.012, x+sg*(w/2-.035)+.012, y-.040, y-.022, z-h*.93, z-.06)
    c, q = z-h*.45, y-.045
    fr = q-.030
    def b(a0, a1, b0, b1, col=KGOLD, yy=q): ng1_box(mb, col, x+a0, x+a1, yy-.012, yy+.012, c+b0, c+b1, 1.1)
    if emblem == 'book':
        for sg in (-1, 1): b(*sorted((sg*.012, sg*.12)), -.08, .08)
        b(-.012, .012, -.10, .07)
    elif emblem == 'feather':
        with put(mb, x, q, c, 0, 0, 38): ng1_box(mb, KGOLD, -.012, .012, -.012, .012, -.19, .17); [ng1_box(mb, KGOLD, -.065+.01*i, .065-.01*i, -.008, .008, -.07+.065*i, -.02+.065*i) for i in range(4)]
    else:
        with put(mb, x, q+.012, c, 0, 90):
            with tint(mb, KGOLD): lathe(mb, [(.115, 0, .8), (.11, .025, 1.2), (.08, .03, .9), (0, .034, 1)], PLASTER, n=L3(14 if emblem == 'seal' else 10, 8, 6))
        if emblem == 'flame': b(-.035, .035, -.05, .03, NG1_RED, fr); b(-.018, .018, .02, .07, NG1_RED, fr)
        elif emblem == 'seal': b(-.04, .04, -.04, .04, NG1_RED, fr)
        else: b(-.008, .008, -.16, .16, KGOLD, fr); b(-.16, .16, -.008, .008, KGOLD, fr)                             # rosa dei venti

def ng1_pier(mb, x, w=.30, d=.44, top=2.52):
    """Pilastro di conci di calcare, con zoccolo e capitello."""
    lbox(mb, x-w/2-.03, x+w/2+.03, -d-.04, 0, -.1, .26, .98)
    n = L3(6, 6, 2); h = (top-.14-.26)/n
    for i in range(n):
        g = .012 if i % 2 else 0; lbox(mb, x-w/2+g, x+w/2-g, -d+g, 0, .26+i*h+.006, .26+(i+1)*h, (1.04, .95, 1.10, .99)[i % 4])
    lbox(mb, x-w/2-.04, x+w/2+.04, -d-.05, 0, top-.14, top, 1.15)

def ng1_base(mb, R):
    """Soglia di lastre e fondo di intonaco."""
    n = 6
    for i in range(n): lbox(mb, -1.75+i*3.5/n+.006, -1.75+(i+1)*3.5/n-.006, -.90+(.02 if i % 2 else 0), 0, -.12, .045+.008*(i % 2), .92+.1*(i % 3)/2)
    with tint(mb, NG1_PLASTER): quad(mb, [(-1.72, -.015, 0), (1.72, -.015, 0), (1.72, -.015, 2.55), (-1.72, -.015, 2.55)], PLASTER, .72)

def ng1_beam(mb, R, a, b, t=.13, y=-.07, col=NG1_WOOD):
    with tint(mb, col), put(mb, 0, y, 0): beam(mb, R, a, b, t, .14)

def ng1_arch(mb, cx, zs, rx, rz_, t, y, m):
    """Ghiera di conci di calcare: faccia, estradosso e intradosso."""
    for i in range(m):
        a, b = math.pi*i/m+.004, math.pi*(i+1)/m-.004; P_ = lambda q, k, yy: (cx-(rx+k)*math.cos(q), yy, zs+(rz_+k)*math.sin(q)); s_ = 1.02+.11*(i % 2)
        lface(mb, [P_(a, 0, y), P_(b, 0, y), P_(b, t, y), P_(a, t, y)], s_); lface(mb, [P_(a, t, y), P_(b, t, y), P_(b, t, 0), P_(a, t, 0)], s_*1.08, 'xy'); lface(mb, [P_(b, 0, y), P_(a, 0, y), P_(a, 0, 0), P_(b, 0, 0)], .7, 'xy')

def ng1_door(mb, R, x, arch=False, w=.74):
    """Porta di quercia chiusa: assi, bandelle, spioncino a losanga acceso, stipiti di legno."""
    h = 2.08; k = L3(5, 5, 3); r = w/2
    with tint(mb, NG1_DARK):
        for i in range(k):
            a = x-r+(i+.5)*w/k; hh = h-r+math.sqrt(max(0, r*r-(abs(a-x)+w/k*.3)**2)) if arch else h
            plank(mb, R, (a, -.075, .04+hh/2), (w/k-.012, .07, hh), long=2)
    for z in (.42, 1.55): ng1_box(mb, KIRON, x-r+.03, x+r-.10, -.135, -.11, z, z+.07)
    with put(mb, x, -.115, 1.50, 0, 0, 45):
        ng1_box(mb, KIRON, -.085, .085, -.012, .012, -.085, .085)
        with tint(mb, '#FFC45C'), fired(True): quad(mb, [(-.058, -.016, -.058), (.058, -.016, -.058), (.058, -.016, .058), (-.058, -.016, .058)], LITC, 1.05, [(.35, .35), (.65, .35), (.65, .65), (.35, .65)])
    ng1_turn(mb, KGOLD, x+r-.13, -.135, 1.02, [(0, -.035, .8), (.035, 0, 1.2), (0, .035, 1)])
    if arch:
        ng1_arch(mb, x, h-r+.04, r, r, .15, -.20, L3(9, 7, 5))
        for sg in (-1, 1): lbox(mb, x+sg*(r+.07)-.07, x+sg*(r+.07)+.07, -.20, 0, 0, h-r+.04, 1.04)
    else:
        for sg in (-1, 1): ng1_beam(mb, R, (x+sg*(r+.06), .02), (x+sg*(r+.06), h+.10), .12, -.10)
        ng1_beam(mb, R, (x-r-.14, h+.12), (x+r+.14, h+.12), .14, -.11)

def ng1_counter(mb, R, cx, w, apron=None):
    """Banco di legno a riquadri, piano sporgente a z = 0,98."""
    x0, x1 = cx-w/2, cx+w/2; n = max(4, round(w/L3(.22, .22, .5)))
    with tint(mb, NG1_DARK):
        for i in range(n): plank(mb, R, (x0+w*(i+.5)/n, -.74, .48), (w/n-.012, .06, .90), long=2)
        for sg in (-1, 1): plank(mb, R, (cx+sg*(w/2-.02), -.58, .48), (.05, .32, .90), long=2)
    with tint(mb, NG1_WOOD):
        for z in (.12, .82): plank(mb, R, (cx, -.785, z), (w+.04, .04, .09))
        for i in range(4): plank(mb, R, (lerp(x0+.05, x1-.05, i/3), -.787, .47), (.09, .04, .64), long=2)
        for i in range(2): plank(mb, R, (cx, -.76+.21*i, .945), (w+.10, .205, .07))
    for i in range(3): ng1_box(mb, KGOLD, lerp(x0, x1, (i+.5)/3)-.035, lerp(x0, x1, (i+.5)/3)+.035, -.80, -.775, .56, .61)
    if apron:
        for i, col in enumerate(apron):                                                          # drappi che pendono dal banco
            with put(mb, lerp(x0, x1, (i+.6)/(len(apron)+.2)), -.815, .975): cloth(mb, R, .30, .36+.07*(i % 2), col, .012)
            ng1_box(mb, col, lerp(x0, x1, (i+.6)/(len(apron)+.2))-.15, lerp(x0, x1, (i+.6)/(len(apron)+.2))+.15, -.82, -.60, .978, .992)
    return .982

def ng1_shelves(mb, R, x0, x1, zs):
    with tint(mb, NG1_DARK): quad(mb, [(x0, -.03, zs[0]-.25), (x1, -.03, zs[0]-.25), (x1, -.03, zs[-1]+.33), (x0, -.03, zs[-1]+.33)], PLASTER, .55)
    with tint(mb, NG1_WOOD):
        for z in zs: plank(mb, R, ((x0+x1)/2, -.13, z-.025), (x1-x0, .22, .045))
        for x in (x0, x1): plank(mb, R, (x, -.13, (zs[0]+zs[-1])/2+.04), (.06, .23, zs[-1]-zs[0]+.62), long=2)

def ng1_awning(mb, R, x0, x1, col, z=2.40, stripe=None, y1=-.87, drop=.30):
    """Tenda di tela che scende dal muro, con pancia, fianchi a smerlo e bordo d'oro."""
    w = x1-x0; k = max(5, round(w/.27))
    f = lambda u, v: Vector((lerp(x0, x1, u), lerp(-.06, y1, v), z-drop*v**1.25-.05*math.sin(math.pi*v)-.012*abs(math.sin(u*math.pi*k))*v))
    for i in range(k):
        c = stripe if stripe and i % 2 else col
        g = lambda u, v: f((i+u)/k, v)
        with tint(mb, c):
            for fl in (False, True): sheet(mb, lambda u, v: g(u, v)-Vector((0, 0, .012 if fl else 0)), L3(3, 2, 1), L3(5, 3, 2), PLASTER, (lambda u, v: .62) if fl else (lambda u, v: .86+.14*math.sin(math.pi*u)), flip=not fl)
        a, b, m = g(0, 1), g(1, 1), g(.5, 1); d = Vector((0, -.004, 0))
        pts = [a+d, a+d+Vector((0, 0, -.10)), m+d+Vector((0, 0, -.17)), b+d+Vector((0, 0, -.10)), b+d]
        with tint(mb, c):
            for q, flip in ((pts, False), (pts[::-1], True)): mb.add(q, [tuple(range(5))], [uv(PLASTER, .2+.1*j, .3) for j in range(5)], [.9]*5, smooth=False)
        if C.lod < 2: cord(mb, [p+Vector((0, -.008, 0)) for p in pts[1:4]], .012, '#C9A050')
    with tint(mb, KIRON):
        for x in (x0+.03, x1-.03): rod(mb, R, (x, -.05, z-drop-.35), (x, y1+.03, z-drop-.03), .016)

def ng1_slates(mb, R, x0, x1, ze=lambda u: 2.55, rise=.58, col=AROOF):
    """Tettoia d'ardesia blu addossata al muro; ze(u) = quota della gronda (puo' curvare)."""
    f = lambda u, v: Vector((lerp(x0, x1, u), lerp(-.85, -.02, v), ze(u)+rise*v))
    roof_face(mb, R, f, 'slate', col, su=.34, sv=.27, T=.07)
    n = L3(10, 6, 3)
    for i in range(n):
        a, b = f(i/n, 1), f((i+1)/n, 1)
        with tint(mb, NG1_WOOD): log(mb, R, a+Vector((0, -.04, .05)), b+Vector((0, -.04, .05)), .065, .065, wob=.05, seg=1, ends=(i == 0, i == n-1))
        for u in (0, 1) if i < n-1 else ():
            p, q = f(u, i/(n-1)*.98), f(u, (i+1)/(n-1)*.98)
            with tint(mb, NG1_WOOD): log(mb, R, p+Vector((0, 0, .02)), q+Vector((0, 0, .02)), .05, .05, wob=.04, seg=1, ends=(i == 0, i == n-2))

def ng1_gablet(mb, R, x, w=.55, z0=2.62, h=.55):
    """Abbaino a capanna sulla tettoia, con finestrella accesa."""
    with put(mb, x, 0, 0):
        for sg in (-1, 1): roof_face(mb, R, lambda u, v, sg=sg: Vector((sg*w*(1-v), lerp(-.78, -.04, u), z0+h*v)), 'slate', AROOF, su=.26, sv=.22, T=.05)
        with tint(mb, NG1_PLASTER): mb.add([(-w+.08, -.70, z0), (w-.08, -.70, z0), (0, -.70, z0+h-.08)], [(0, 1, 2)], [uv(PLASTER, *q) for q in ((0, 0), (1, 0), (.5, 1))], [.85]*3, smooth=False)
        for a, b in (((-w+.03, z0), (0, z0+h-.04)), ((w-.03, z0), (0, z0+h-.04)), ((-w+.03, z0+.02), (w-.03, z0+.02))): ng1_beam(mb, R, a, b, .08, -.72)
        with put(mb, 0, -.72, z0+.07): win(mb, R, .22, .22, frame=NG1_WOOD, lit=True)
        with tint(mb, NG1_WOOD): log(mb, R, (0, -.82, z0+h+.03), (0, -.06, z0+h+.03), .045, .045, wob=.04, seg=1)

def ng1_lattice(mb, R, x, z, w, h):
    """Finestra accesa a losanghe."""
    with put(mb, x, -.05, z): win(mb, R, w, h, frame=NG1_WOOD, lit=True)
    if C.lod < 2:
        with tint(mb, NG1_DARK):
            for s_ in (-1, 1):
                for o in (-.14, 0, .14): rod(mb, R, (x+o-s_*w*.22, -.10, z+h*.12), (x+o+s_*w*.22, -.10, z+h*.88), .008)

def ng1_ivy(mb, R, x, y, zmax, side):
    """Edera leggera sulla faccia di un pilastro."""
    z = .15; i = 0; q = Vector((x+side*.08, y-.012, 0))
    while z < zmax:
        p = Vector((x+side*.07+.05*math.sin(z*7), y-.014, z))
        if C.lod < 2: twig(mb, q, p, .012, .010)
        for j in range(L3(3, 2, 1)):
            a = i*2.4+j*2.1; ivy_leaf(mb, R, (p.x+.07*math.cos(a), y-.01, z+.06*math.sin(a)), (.3*math.cos(a), -1, .3), .085+.02*((i+j) % 3), IVY[(i+j) % 4], back=False)
        q = p; z += .15; i += 1
    bushes_pts = (x+side*.02, y-.16)
    ng1_turn(mb, '#A9613E', bushes_pts[0], bushes_pts[1], .04, [(0, 0, .6), (.09, .01, .8), (.13, .19, 1.1), (.11, .19, .7), (0, .17, .4)])
    for i in range(L3(14, 7, 3)):
        a = i*2.4; r = .03+.07*(i % 4)/3
        ivy_leaf(mb, R, (bushes_pts[0]+math.cos(a)*r, bushes_pts[1]+math.sin(a)*r, .26+.03*(i % 5)), (math.cos(a), math.sin(a), .9), .10, IVY[i % 4])

def ng1_frame(mb, R, door_x, gable=True, wood=NG1_WOOD):
    """Montanti e architrave comuni; con gable anche il telaio sopra l'architrave."""
    dv = door_x-math.copysign(.52, door_x)
    ng1_beam(mb, R, (dv, .02), (dv, 2.50), .14, -.16, wood); ng1_beam(mb, R, (-1.60, 2.43), (1.60, 2.43), .17, -.20, wood)
    if gable:
        for x in (-1.45, dv, 1.45): ng1_beam(mb, R, (x, 2.45), (x, 2.98), .10, -.10, wood)

def ng1_common_boxes(cx, w):
    return [((-1.75, -.48, -.1), (-1.42, 0, 2.5)), ((1.42, -.48, -.1), (1.75, 0, 2.5)), ((cx-w/2-.05, -.86, -.1), (cx+w/2+.05, 0, 1.0)), ((-1.42, -.16, -.1), (1.42, 0, 2.5)), ((-1.75, -.87, 2.5), (1.75, 0, 3.1))]

def ng1_crate(mb, R, x, y, z, s=.30, h=.24):
    with put(mb, x, y, z, 7), tint(mb, NG1_WOOD): crate(mb, R, s, h)

def ng1_scroll(mb, x, y, z, L=.26, r=.035, rz=0, col='#E6D5AC', band=NG1_RED):
    with put(mb, x, y, z, rz, 0, 90):
        ng1_turn(mb, col, 0, 0, -L/2, [(0, 0, .7), (r, 0, .9), (r, L, 1.1), (0, L, .8)])
        if C.lod < 2: ng1_turn(mb, band, 0, 0, -.022, [(r*1.08, 0, 1), (r*1.08, .044, 1)])

def ng1_tuft(mb, R):
    with put(mb, -1.60, 0, 0): hidden_tuft(mb, R, -.16, .12)

def ng1_inks(R):
    """Inchiostri e penne: mensole di boccette blu, penne d'oca, finestra a losanghe, tenda rossa, porta a destra."""
    mb = MB(); ng1_base(mb, R); [ng1_pier(mb, x) for x in (-1.57, 1.57)]
    dx, cx, w = .99, -.50, 1.78
    ng1_frame(mb, R, dx); ng1_door(mb, R, dx)
    for a, b in (((-1.45, 2.5), (-.95, 2.95)), ((.47, 2.5), (-.05, 2.95)), ((.47, 2.5), (.95, 2.95))): ng1_beam(mb, R, a, b, .09, -.09)
    ng1_shelves(mb, R, -1.38, -.56, (1.30, 1.68, 2.02))
    for j, z in enumerate((1.30, 1.68, 2.02)):
        for i in range(L3(6, 6, 3)): ng1_bottle(mb, -1.29+.135*i*L3(1, 1, 2), -.14, z, ('#2F55B4', '#2F55B4', '#3F7ACB', '#C9A050', '#27418A')[(i*2+j) % 5], 1.+.2*((i+j) % 3 == 0))
    ng1_lattice(mb, R, -.02, 1.22, .50, .68)
    with tint(mb, KIRON): rod(mb, R, (-.50, -.10, 2.08), (.38, -.10, 2.08), .012)
    for i in range(7): ng1_box(mb, KIRON, -.45+.13*i, -.44+.13*i, -.11, -.09, 1.99, 2.08); ng1_bottle(mb, -.445+.13*i, -.10, 1.82, ('#7A8A5A', '#8A6238', '#5A6A9A')[i % 3], .8)
    z = ng1_counter(mb, R, cx, w)
    for i, x in enumerate((-1.28, -.62, .24)):                                                    # calamai con la penna d'oca
        ng1_turn(mb, ('#27418A', '#2E3238', '#C9A050')[i], x, -.66, z, [(0, 0, .6), (.08, .01, 1), (.085, .07, 1.2), (.04, .10, .8), (.045, .12, 1.1), (0, .11, .3)], 10)
        with put(mb, x, -.66, z+.10, 0, 0, (-24, 16, 30)[i]):
            ng1_box(mb, '#D8C9A0', -.006, .006, -.006, .006, 0, .36)
            with tint(mb, '#EFE6CF'):
                pts = [(0, 0, .08), (-.06, 0, .17), (-.065, 0, .29), (-.02, 0, .41), (.01, 0, .46), (.05, 0, .33), (.055, 0, .21)]
                for d_, q in ((-.004, pts), (.004, pts[::-1])): mb.add([(a, b+d_, c) for a, b, c in q], [tuple(range(7))], [uv(PLASTER, .5, .5)]*7, [1.]*7, smooth=False)
    for i, (x, y) in enumerate(((-1.05, -.60), (-.95, -.72), (-.86, -.55), (.02, -.62), (.10, -.73))): ng1_bottle(mb, x, y, z, ('#2F55B4', '#8A2E2E', '#3F7ACB')[i % 3], .9)
    for x, y, rz in ((-.36, -.68, 14), (-.30, -.56, -8), (-.20, -.66, 40)): ng1_scroll(mb, x, y, z+.035, rz=rz)
    ng1_crate(mb, R, .28, -.66, .04, .34, .26); ng1_crate(mb, R, .30, -.65, .29, .24, .18)
    ng1_awning(mb, R, -.60, .52, NG1_RED)
    ng1_slates(mb, R, -1.75, 1.75); ng1_gablet(mb, R, .80, .48, 2.78, .50)
    ng1_banner(mb, R, -1.57, 2.20, 'feather'); ng1_lantern(mb, R, 1.57, -.44, 2.24)
    ng1_ivy(mb, R, -1.57, -.45, 1.0, -1); ng1_tuft(mb, R)
    return mb, ng1_common_boxes(cx, w)

def ng1_binder(R):
    """Legatore e conciatore: torchio, libri, pelli appese, tenda a righe, arco a graticcio, porta a sinistra."""
    mb = MB(); ng1_base(mb, R); [ng1_pier(mb, x) for x in (-1.57, 1.57)]
    dx, cx, w = -.99, .50, 1.78
    ng1_frame(mb, R, dx, False); ng1_door(mb, R, dx, True)
    with tint(mb, NG1_PLASTER): mb.add([(.02+.62*math.cos(math.pi*i/10), -.62, 2.66+.55*math.sin(math.pi*i/10)) for i in range(11)], [tuple(range(11))], [uv(PLASTER, .2+.06*i, .5) for i in range(11)], [.9]*11, smooth=False)
    for i in range(10):                                                                           # arco di legno del frontone
        a, b = math.pi*i/10, math.pi*(i+1)/10; ng1_beam(mb, R, (.02+.66*math.cos(a), 2.66+.58*math.sin(a)), (.02+.66*math.cos(b), 2.66+.58*math.sin(b)), .11, -.66)
    for q in (.25, .5, .75): ng1_beam(mb, R, (.02, 2.66), (.02+.60*math.cos(math.pi*q), 2.66+.53*math.sin(math.pi*q)), .06, -.645)
    ng1_beam(mb, R, (-.70, 2.66), (.74, 2.66), .11, -.66)
    for i in range(L3(10, 6, 3)):
        n = L3(10, 6, 3); a, b = math.pi*i/n, math.pi*(i+1)/n; P_ = lambda t, y: Vector((.02+.74*math.cos(t), y, 2.68+.66*math.sin(t)))
        with tint(mb, AROOF): sheet(mb, lambda u, v: P_(lerp(a, b, u), lerp(-.76, -.04, v))+Vector((0, 0, .015*v*(i % 2))), 1, 3, S_PAINT[i % 8], .8+.15*(i % 2), flip=False)
        with tint(mb, AROOF): sheet(mb, lambda u, v: P_(lerp(a, b, u), lerp(-.76, -.04, v))-Vector((0, 0, .04)), 1, 1, S_PAINT[i % 8], .45, flip=True)
    ng1_shelves(mb, R, .02, .62, (1.32, 1.70, 2.05))
    for j, z in enumerate((1.32, 1.70, 2.05)):                                                    # dorsi di libri
        x, i = .08, 0
        while x < .54:
            t = .045+.02*((i+j) % 3); h = .22+.04*((i*3+j) % 3); col = ('#7A2E26', '#3E4A34', '#8A5A30', '#2C3458', '#A0763E')[(i*2+j) % 5]
            ng1_box(mb, col, x, x+t, -.22, -.05, z, z+h)
            if C.lod == 0: ng1_box(mb, KGOLD, x+.004, x+t-.004, -.226, -.21, z+h*.7, z+h*.7+.018)
            x += t+.008; i += 1
    with tint(mb, KIRON): rod(mb, R, (.72, -.16, 2.20), (1.44, -.16, 2.20), .018)
    for i in range(5):                                                                            # pelli e rotoli di cuoio appesi
        with put(mb, .80+.14*i, -.17-.02*(i % 2), 2.19): cloth(mb, R, .14, .62+.16*((i*3) % 4)/3, ('#B98A54', '#8A4A2A', '#C9A06A', '#7A2E26', '#A06A3A')[i], .03)
    z = ng1_counter(mb, R, cx, w, ('#A8622E', '#8A3A24'))
    ng1_box(mb, NG1_DARK, -.30, .20, -.80, -.52, z, z+.09)                                        # torchio
    for x in (-.25, .15): ng1_box(mb, NG1_WOOD, x-.035, x+.035, -.66, -.59, z+.09, z+.60)
    ng1_box(mb, NG1_WOOD, -.31, .21, -.68, -.57, z+.55, z+.64); ng1_box(mb, NG1_DARK, -.22, .12, -.74, -.54, z+.17, z+.25)
    ng1_box(mb, '#A8622E', -.20, .10, -.73, -.55, z+.09, z+.17)
    ng1_turn(mb, KIRON, -.05, -.625, z+.25, [(.028, 0, .8), (.028, .50, 1)]); ng1_box(mb, KIRON, -.22, .12, -.637, -.613, z+.69, z+.72)
    for i, col in enumerate(('#2C3458', '#7A2E26', '#8A5A30', '#3E4A34')):
        with put(mb, .70, -.66, z+.065*i, (8, -6, 12, -3)[i]): ng1_box(mb, col, -.17, .17, -.12, .12, 0, .06); ng1_box(mb, '#E6D5AC', -.155, .178, -.11, .11, .012, .048)
    for i, col in enumerate(('#7A2E26', '#3E4A34')): ng1_box(mb, col, 1.04, 1.28, -.72, -.52, z+.06*i, z+.055+.06*i)
    ng1_box(mb, KIRON, .30, .46, -.78, -.755, z, z+.015); ng1_box(mb, NG1_WOOD, .46, .54, -.785, -.75, z, z+.03)
    ng1_lamp_oil(mb, .36, -.56, z)
    with put(mb, -.20, -.83, 0), tint(mb, NG1_WOOD):                                              # sgabello
        lathe(mb, [(0, .46, .8), (.14, .46, 1), (.14, .52, 1.1), (0, .53, 1)], WOODS[0], (0, .08, 0), n=L3(10, 8, 6))
        for a in (.8, 2.4, 3.9, 5.5): log(mb, R, (.12*math.cos(a), .08+.10*math.sin(a), .03), (.08*math.cos(a), .08+.08*math.sin(a), .47), .025, seg=1)
    for i in range(3):                                                                            # legna
        for q in range(3-i):
            with tint(mb, NG1_WOOD): log(mb, R, (.92+.13*q+.065*i, -.89, .11+.11*i), (.92+.13*q+.065*i, -.79, .11+.11*i), .062, .062, seg=1)
    ng1_awning(mb, R, -.40, 1.30, '#9A3A34', 2.38, '#E4D8BC')
    ng1_slates(mb, R, -1.75, 1.75, rise=.42)
    ng1_banner(mb, R, -1.57, 2.22, 'book'); ng1_lantern(mb, R, 1.57, -.44, 2.20)
    ng1_ivy(mb, R, 1.57, -.45, 2.2, 1); ng1_tuft(mb, R)
    return mb, ng1_common_boxes(cx, w)

def ng1_seals(R):
    """Ceralacca e sigilli: arco di calcare, vasetti d'ottone, bastoncini di cera, pentolino rosso acceso, tenda blu, porta ad arco a destra."""
    mb = MB(); ng1_base(mb, R); [ng1_pier(mb, x) for x in (-1.57, 1.57)]
    dx, cx, w = .99, -.50, 1.78
    ng1_door(mb, R, dx, True)
    lbox(mb, .36, .54, -.34, 0, -.1, 1.85, 1.02); lbox(mb, -1.42, -1.34, -.20, 0, 0, 1.85, .98)
    ng1_arch(mb, -.47, 1.83, .93, .88, .19, -.34, L3(15, 11, 7))                               # grande arco ribassato
    ng1_shelves(mb, R, -1.30, -.14, (1.32, 1.66, 1.98))
    for j, z in enumerate((1.32, 1.66, 1.98)):
        for i in range(L3(7, 7, 4)):
            x = -1.21+.165*i*L3(1, 1, 1.7)
            if j == 0 and i > 4: ng1_jar(mb, x, -.13, z, ('#7A3A8A', '#2F55B4', '#2F7A55')[i % 3], .9)
            else: ng1_jar(mb, x, -.13, z, KGOLD, .85+.2*((i+j) % 2))
    ng1_lattice(mb, R, -.47, 2.36, .36, .26)
    for i in range(4):                                                                            # matrici e pinze appese
        x = -.02+.11*i; ng1_box(mb, KIRON, x-.008, x+.008, -.08, -.05, 1.45+.04*(i % 2), 1.92); ng1_turn(mb, KGOLD, x, -.065, 1.38+.04*(i % 2), [(0, 0, .7), (.038, .01, 1.1), (.02, .08, .9), (0, .09, 1)])
    z = ng1_counter(mb, R, cx, w, (NG1_BLUE, NG1_BLUE))
    for i in range(9):
        col = ('#B32D28', '#B32D28', '#B32D28', '#2F4FA8', '#2F4FA8', '#2F4FA8', '#D9A43A', '#D9A43A', '#D9A43A')[i]
        ng1_box(mb, col, -.86+.075*i, -.805+.075*i, -.80, -.56, z+.012, z+.062)
    ng1_turn(mb, '#8A5A30', .14, -.66, z, [(0, 0, .6), (.10, .01, .8), (.15, .10, 1.1), (.12, .19, .9), (.135, .215, 1.2), (.11, .215, .5)], 12)
    with tint(mb, '#E8462A'), fired(True): lathe(mb, [(.112, 0, 1.1), (0, .012, 1.2)], FIRE, (.14, -.66, z+.20), n=L3(12, 8, 6))
    for x, y, h in ((-1.22, -.70, .012), (-1.10, -.58, .012), (-1.08, -.75, .012), (-1.21, -.69, .04), (.30, -.76, .012)):
        ng1_turn(mb, '#A8262A', x, y, z+h-.012, [(.06, 0, .7), (.055, .022, 1.1), (.035, .018, .8), (0, .028, 1)], 10)
    ng1_jar(mb, -1.30, -.55, z, KGOLD, 1.1)
    ng1_box(mb, NG1_DARK, .14, .42, -.89, -.79, .05, .24); ng1_box(mb, KGOLD, .14, .42, -.895, -.89, .16, .185); ng1_box(mb, KGOLD, .26, .30, -.90, -.89, .11, .17)   # forziere
    for x, y in ((-1.18, -.84), (-.88, -.86)):
        coast_basket(mb, R, x, y, .04, .13, .20)
        for i in range(L3(8, 4, 2)): ivy_leaf(mb, R, (x+.06*math.cos(i*2.4), y+.04*math.sin(i*2.4), .24), (math.cos(i*2.4), math.sin(i*2.4), 1), .09, IVY[i % 4])
    ng1_awning(mb, R, -1.27, .33, NG1_BLUE, 2.34, y1=-.86, drop=.28)
    ng1_slates(mb, R, -1.75, 1.75, lambda u: 2.50+.34*math.exp(-((u-.37)/.22)**2), rise=.40)
    ng1_turn(mb, KGOLD, -.47, -.10, 3.17, [(0, 0, .8), (.07, .02, 1), (.03, .07, .9), (.055, .12, 1.2), (.012, .16, 1), (0, .26, 1.1)])
    ng1_banner(mb, R, -1.57, 1.86, 'seal'); ng1_lantern(mb, R, 1.57, -.44, 2.20); ng1_lantern(mb, R, -1.57, -.44, 2.50)
    ng1_ivy(mb, R, 1.57, -.45, 1.2, 1); ng1_tuft(mb, R)
    return mb, ng1_common_boxes(cx, w)

def ng1_lamps(R):
    """Lumi e olio: botticelle, lumi d'ottone accesi, travi a vista con catene, scala a pioli, camino di ferro, porta a sinistra."""
    mb = MB(); ng1_base(mb, R); [ng1_pier(mb, x) for x in (-1.57, 1.57)]
    dx, cx, w = -.99, .42, 1.62
    ng1_frame(mb, R, dx, True, NG1_DARK); ng1_door(mb, R, dx)
    for a, b in (((-.47, 2.48), (.25, 2.95)), ((.95, 2.48), (.25, 2.95)), ((.95, 2.48), (1.45, 2.95))): ng1_beam(mb, R, a, b, .09, -.09, NG1_DARK)
    for x in (-.40, .45, 1.30):                                                                   # travi che sporgono, con catene e lumi
        with tint(mb, NG1_WOOD): log(mb, R, (x, -.04, 2.38), (x, -.86, 2.38), .065, .065, wob=.05, seg=2)
    with tint(mb, NG1_WOOD): log(mb, R, (-.55, -.76, 2.47), (1.45, -.76, 2.47), .055, .055, wob=.05, seg=3)
    for x, z in ((-.40, 1.92), (1.30, 2.02)):
        with tint(mb, KIRON): rod(mb, R, (x, -.76, 2.34), (x, -.76, z+.22), .008)
        ng1_lamp_oil(mb, x, -.76, z, .95)
    for x, z in ((-.10, 1.78), (.42, 1.78), (.16, 2.07)):
        with put(mb, x, -.04, z, 0, 90), tint(mb, NG1_WOOD): barrel(mb, R, .17, .24)
    ng1_shelves(mb, R, -.33, .72, (1.30,))
    for i in range(6): ng1_bottle(mb, -.24+.17*i, -.14, 1.30, ('#D9842A', '#B8621E', '#7A8A5A')[i % 3], 1.15)
    for i in range(6):                                                                            # mestoli e utensili appesi
        x = .84+.09*i; ng1_box(mb, NG1_WOOD, x-.014, x+.014, -.09, -.05, 1.62+.05*(i % 3), 2.22); ng1_turn(mb, '#8A5A30', x, -.07, 1.55+.05*(i % 3), [(0, 0, .7), (.038, .02, 1.1), (.018, .08, .9)])
    z = ng1_counter(mb, R, cx, w, ('#A8622E',))
    for x, y, s in ((-.26, -.70, 1.25), (-.10, -.55, .9), (.45, -.72, .9), (.95, -.62, 1.35), (1.14, -.74, .8)): ng1_lamp_oil(mb, x, y, z, s)
    for i, (x, y) in enumerate(((.60, -.56), (.72, -.72), (.30, -.55))): ng1_bottle(mb, x, y, z, ('#D9842A', '#B8621E')[i % 2], 1.2)
    for i, (x, y) in enumerate(((.04, -.74), (.14, -.66), (.20, -.76))): ng1_turn(mb, '#C9AD78', x, y, z, [(0, 0, .6), (.055, 0, .8), (.04, .045, 1.1), (.055, .09, .9), (0, .095, .7)])
    for i in range(2):                                                                            # scala a pioli
        x = 1.12+.30*i
        with tint(mb, NG1_WOOD): log(mb, R, (x, -.89, .02), (x, -.50, 2.62), .032, .032, wob=.03, seg=2)
    for i in range(8):
        t = (i+.7)/8.6
        with tint(mb, NG1_WOOD): log(mb, R, (1.10, lerp(-.89, -.50, t), 2.6*t), (1.44, lerp(-.89, -.50, t), 2.6*t), .022, .022, seg=1)
    with put(mb, -.25, -.83, .04), tint(mb, NG1_WOOD): barrel(mb, R, .065, .34)
    with put(mb, .20, -.82, .075):                                                                # rotolo di corda
        for r in (.07, .095): cord(mb, [Vector((r*math.cos(a), r*.7*math.sin(a), (r-.07)*.3)) for a in (6.2832*i/14 for i in range(15))], .015, '#C9AD78')
    ng1_crate(mb, R, .72, -.83, .05, .15, .18)
    for x in (.67, .72, .77): ng1_bottle(mb, x, -.83, .17, '#BFD6D0', .8)
    ng1_slates(mb, R, -1.75, 1.75, rise=.50)
    with tint(mb, KIRON):                                                                         # canna fumaria
        lathe(mb, [(.085, 0, .8), (.085, .42, 1), (.12, .43, 1.2), (.12, .48, 1), (.08, .49, .8), (.08, .60, 1), (.13, .61, 1.1), (0, .70, 1)], IRON, (-.55, -.28, 2.80), n=L3(10, 7, 5))
    ng1_banner(mb, R, -1.57, 1.88, 'flame', 1.15); ng1_lantern(mb, R, -1.57, -.44, 2.50)
    ng1_ivy(mb, R, -1.57, -.45, .9, -1); ng1_tuft(mb, R)
    return mb, ng1_common_boxes(cx, w)

def ng1_maps(R):
    """Cartografo: casellario di rotoli, grande mappa appesa, mappamondo, tenda verde, abbaino, porta a destra."""
    mb = MB(); ng1_base(mb, R); [ng1_pier(mb, x) for x in (-1.57, 1.57)]
    dx, cx, w = .99, -.50, 1.78
    ng1_frame(mb, R, dx); ng1_door(mb, R, dx)
    for a, b in (((-1.45, 2.95), (-.90, 2.48)), ((.47, 2.95), (-.08, 2.48)), ((.47, 2.5), (1.45, 2.5))): ng1_beam(mb, R, a, b, .09, -.09)
    with tint(mb, NG1_DARK): quad(mb, [(-1.40, -.03, 1.0), (-.74, -.03, 1.0), (-.74, -.03, 2.22), (-1.40, -.03, 2.22)], PLASTER, .5)
    for i in range(4): ng1_box(mb, NG1_WOOD, -1.42+.23*i, -1.385+.23*i, -.24, -.03, 1.02, 2.22)
    for j in range(5): ng1_box(mb, NG1_WOOD, -1.42, -.70, -.24, -.03, 1.02+.28*j, 1.055+.28*j)
    for j in range(4):
        for i in range(3):
            for q in range(L3(3, 2, 1)):
                x = -1.335+.23*i+(-.045, .045, 0)[q]; zz = 1.09+.28*j+(0, 0, .07)[q]
                with put(mb, x, -.245-.012*((i+j+q) % 3), zz, 0, 90): ng1_turn(mb, ('#E6D5AC', '#D8C08C', '#C9B48A')[(i+j+q) % 3], 0, 0, -.16, [(0, 0, .7), (.038, .0, .9), (.038, .19, 1.1), (.014, .185, .5), (0, .19, .9)], 7)
    ng1_box(mb, '#8A6238', -.69, .37, -.060, -.035, 1.23, 2.14); ng1_box(mb, '#E8C878', -.64, .32, -.075, -.045, 1.28, 2.09)   # mappa
    for z_ in (1.23, 2.12): 
        with put(mb, -.16, -.07, z_, 0, 0, 90): ng1_turn(mb, NG1_WOOD, 0, 0, -.56, [(0, 0, .8), (.03, .0, 1), (.03, 1.12, 1), (0, 1.12, .8)])
    for k, (a, b) in enumerate((((-.56, 1.45), (-.34, 1.66)), ((-.34, 1.66), (-.38, 1.90)), ((-.38, 1.90), (-.10, 1.98)), ((-.10, 1.98), (.12, 1.80)), ((.12, 1.80), (.02, 1.58)), ((.02, 1.58), (.22, 1.42)), ((-.34, 1.66), (.02, 1.58)))):
        with tint(mb, NG1_RED if k == 6 else '#4A5A48'): rod(mb, R, (a[0], -.082, a[1]), (b[0], -.082, b[1]), .007)
    with put(mb, .16, -.08, 1.96, 0, 90): ng1_turn(mb, NG1_BLUE, 0, 0, 0, [(.085, 0, .8), (.07, .012, 1.1), (0, .014, 1)], 10)
    z = ng1_counter(mb, R, cx, w, ('#3E5E48',))
    ng1_turn(mb, KGOLD, .10, -.64, z, [(0, 0, .7), (.10, .01, .9), (.02, .05, 1.1), (.02, .10, .9)], 10)
    ng1_turn(mb, '#3F6A9A', .10, -.64, z+.095, [(0, 0, .7), (.09, .025, .9), (.14, .09, 1), (.15, .15, 1.1), (.13, .23, 1.15), (.08, .28, 1.2), (0, .30, 1.2)], 12)
    cord(mb, [Vector((.10+.165*math.cos(a), -.64, z+.245+.165*math.sin(a))) for a in (-1.6+3.2*i/10 for i in range(11))], .012, '#C9A050')
    ng1_box(mb, '#E6D5AC', -.76, -.26, -.81, -.55, z, z+.008)
    for x, y, rz in ((-.78, -.68, 90), (-.24, -.68, 90), (-1.14, -.60, 20), (-1.10, -.72, -12), (-1.05, -.62, 5)): ng1_scroll(mb, x, y, z+.04, .28, .036, rz)
    ng1_bottle(mb, -.90, -.55, z, '#27418A'); ng1_lamp_oil(mb, -1.30, -.66, z, 1.1)
    with put(mb, .28, -.76, .04), tint(mb, NG1_WOOD): barrel(mb, R, .12, .42)
    for i in range(5):
        a = i*1.26
        with put(mb, .28+.05*math.cos(a), -.76+.05*math.sin(a), .66, 0, 8*math.sin(a), 9*math.cos(a)): ng1_turn(mb, '#E6D5AC', 0, 0, -.26, [(0, 0, .6), (.026, 0, .9), (.026, .50, 1.1), (0, .50, .8)], 6)
    ng1_awning(mb, R, -.76, .42, '#3E6450', 2.40, y1=-.80, drop=.22)
    ng1_slates(mb, R, -1.75, 1.75); ng1_gablet(mb, R, -.55, .56, 2.74, .56)
    ng1_banner(mb, R, 1.57, 2.15, 'compass'); ng1_lantern(mb, R, -1.57, -.44, 2.30)
    ng1_ivy(mb, R, 1.57, -.45, .8, 1); ng1_tuft(mb, R)
    return mb, ng1_common_boxes(cx, w)

def ng1_fit(fn):
    """Porta la bottega entro 3,5 m di fronte, 0,9 di sporgenza e 3,4 di altezza, collisioni comprese."""
    def go(R):
        k = (.935, .885, .94); mb, boxes = fn(R); mb.v = [Vector((v.x*k[0], v.y*k[1], v.z*k[2])) for v in mb.v]
        return mb, [tuple(tuple(q*w for q, w in zip(p, k)) for p in b) for b in boxes]
    return go

NEGOZI1 = {"hold_shop_"+n: ng1_fit(f) for n, f in (("inks", ng1_inks), ("binder", ng1_binder), ("seals", ng1_seals), ("lamps", ng1_lamps), ("maps", ng1_maps))}
