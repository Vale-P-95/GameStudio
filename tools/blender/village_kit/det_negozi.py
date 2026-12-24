"""Tavole di dettaglio di Stillmere: quattro botteghe aperte (tavola 1: pesce e nasse, stuoie e cesti, cantiere delle barche, candele).
Fronte verso -Y, origine al centro a terra, metri. Banco a 1 m, travi oltre 2,4 m, spazio per camminare davanti al banco."""

NG_WOOD = ('#7A5A3C', '#8A6A46', '#6B4E36', '#94734C', '#735640')
NG_DARK = ('#54402C', '#5F4630', '#4A3828', '#66503A')
NG_STRAW = ('#B79A55', '#A68A48', '#C9AD62', '#8F7A3E', '#9C8E4C')
NG_REED = ('#9C9446', '#B7A458', '#7E8A3E', '#C2AC62', '#A88E48')
NG_WICK = ('#8A6436', '#A47C46', '#73522C', '#B08C52')
NG_STONE = ('#6F7268', '#7E8274', '#646860', '#8A8C7C', '#75776A')
NG_SLATE = ('#6E716C', '#62665F', '#777873', '#83857A')
NG_WAX = ('#EBD596', '#E2C57A', '#F0DEA8', '#D9B866')
NG_ROPE = '#B29462'


def ng_board(mb, R, c, size, col=None, rz=0, rx=0, ry=0):
    with tint(mb, col or R.choice(NG_WOOD)): plank(mb, R, c, size, tilt3(rx, ry, rz), long=max(range(3), key=lambda i: size[i]))


def ng_log(mb, R, a, b, r=.06, col=None, **k):
    with tint(mb, col or R.choice(NG_DARK + NG_WOOD[:2])): log(mb, R, a, b, r, r*.93, **{'wob': .09, **k})


def ng_stick(mb, R, a, b, r, col):
    with tint(mb, col): log(mb, R, a, b, r, r*.8, wob=.03, seg=1, ends=(0, 0))


def ng_strand(mb, pts, r, col, n=4, taper=1.):
    """Vimine o stelo leggero: sezione a n lati, senza teste (molto meno pesante di cord)."""
    P_ = [Vector(p) for p in pts]; m = len(P_); vs, cs = [], []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d); rr = r*lerp(1, taper, i/(m-1))
        for k in range(n): a = 2*math.pi*(k+.5)/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr); cs.append(.72 if k == 0 else 1.08 if k == 1 else .92)
    with tint(mb, col): mb.add(vs, [(i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n) for i in range(m-1) for k in range(n)], [uv(PLASTER, .4+.1*(i % 2), .5) for i in range(len(vs))], cs)


def ng_ring(mb, x, y, z, r, th=.02, col=NG_ROPE, m=12):
    m = L3(m, 9, 6); ng_strand(mb, [(x+r*math.cos(a), y+r*math.sin(a), z) for a in (2*math.pi*j/m for j in range(m+1))], th, col, L3(4, 3, 3))


def ng_chip(mb, R, p, L, w, ang, col):
    """Scheggia o filo di paglia a terra."""
    d = Vector((math.cos(ang), math.sin(ang), 0))*L/2; s_ = Vector((-d.y, d.x, 0)).normalized()*w/2; p = Vector(p)
    with tint(mb, col): mb.add([p-d, p+s_+Vector((0, 0, .008)), p+d, p-s_], [(0, 3, 2, 1)], [uv(PLASTER, .5, .5)]*4, [1., 1.1, 1., .85], smooth=False)


def ng_ground(mb, R, x0, x1, y0, y1, kind='stone', straw=120):
    """Basamento a filo terra: lastre sconnesse (o assi) con muschio, paglia e ciuffi sui bordi."""
    quad(mb, [(x0+.1, y0+.1, .0), (x1-.1, y0+.1, .0), (x1-.1, y1-.1, .0), (x0+.1, y1-.1, .0)], PLASTER, (.22, .19, .13))
    y = y0; row = 0
    while y < y1-.1:
        d = min(R.uniform(.48, .70), y1-y)
        if y1-y-d < .25: d = y1-y
        x = x0
        while x < x1-.1:
            w = min(R.uniform(.50, .95), x1-x)
            if x1-x-w < .25: w = x1-x
            edge = x == x0 or x+w >= x1-.01 or y == y0 or y+d >= y1-.01
            if kind == 'plank' and not edge:
                for k in range(2): ng_board(mb, R, (x+w/2, y+d*(.25+.5*k), .012+R.uniform(-.006, .008)), (w-.02, d/2-.02, .07), R.choice(NG_WOOD))
            else:
                worn(mb, R, (x+w/2, y+d/2, .045+R.uniform(-.012, .018)+(.015 if edge else 0)), (w-.03, d-.03, .14), rz=R.uniform(-.04, .04), col=R.choice(NG_SLATE if kind == 'slate' else NG_STONE), rough=.05)
            x += w
        y += d; row += 1
    for i in range(L3(34, 14, 5)):
        side = i % 4; t = R.random()
        px, py = ((lerp(x0, x1, t), y0+R.uniform(0, .2)), (lerp(x0, x1, t), y1-R.uniform(0, .2)), (x0+R.uniform(0, .2), lerp(y0, y1, t)), (x1-R.uniform(0, .2), lerp(y0, y1, t)))[side]
        moss(mb, R, (px, py, .055), R.uniform(.07, .17), R.choice(SMUSCHIO), .22)
    for _ in range(L3(straw, straw//3, 0)):
        ng_chip(mb, R, (R.uniform(x0+.1, x1-.1), R.uniform(y0+.1, y1-.1), .068+R.random()*.012), R.uniform(.10, .30), .018, R.uniform(0, 3.14), R.choice(NG_STRAW))
    tufts(mb, R, [(x0-.04, lerp(y0, y1, .15)), (x0-.02, lerp(y0, y1, .7)), (x1+.04, lerp(y0, y1, .25)), (x1+.02, lerp(y0, y1, .85)), (lerp(x0, x1, .12), y0-.04), (lerp(x0, x1, .93), y0-.02), (lerp(x0, x1, .3), y1+.04), (lerp(x0, x1, .75), y1+.02)], .7)


def ng_post(mb, R, x, y, h, r=.09, ropes=True):
    ng_log(mb, R, (x+R.uniform(-.02, .02), y, 0), (x, y, h), r, wob=.13)
    if ropes: wrap(mb, x, y, h-.22, r*1.08, 3, NG_ROPE); wrap(mb, x, y, .50, r*1.08, 2, NG_ROPE)
    moss(mb, R, (x, y-r*.4, .07), r*1.4, R.choice(SMUSCHIO), .4)


def ng_thatch(mb, R, x0, x1, yh, zE, zR, sag=.08, col='#9E9C76', poles=(.14, .5, .86)):
    """Tetto di canne a due falde: paglia arruffata, frange in gronda, colmo fasciato e legato (colmo lungo X)."""
    with tint(mb, col, False): gable_roof(mb, R, x0, x1, yh, zE, zR, 'thatch', sag=sag, flare=.08, ridge=False, T=.2)
    zz = lambda u: zR+sag*(2*u-1)**2+.08; n = L3(16, 9, 5); m = L3(8, 6, 4)
    P_ = [Vector((lerp(x0-.04, x1+.04, i/n), 0, zz(i/n))) for i in range(n+1)]; rr = [.17+.03*math.sin(i*2.7)+.02*(i % 2) for i in range(n+1)]
    vs = [p+Vector((0, math.cos(2*math.pi*q/m)*r_*1.25, math.sin(2*math.pi*q/m)*r_*.8)) for p, r_ in zip(P_, rr) for q in range(m)]
    with tint(mb, '#998858', False): mb.add(vs, [(i*m+q, i*m+(q+1) % m, (i+1)*m+(q+1) % m, (i+1)*m+q) for i in range(n) for q in range(m)]+[tuple(range(m))[::-1], tuple(range(n*m, n*m+m))], [uv(THATCH, tri_wave(q/m*2), .1+.8*tri_wave(i*.23)) for i in range(n+1) for q in range(m)], [(1.05 if math.sin(2*math.pi*q/m) > 0 else .6) for i in range(n+1) for q in range(m)])
    if C.lod < 2:
        for i in range(1, n, 2): p = P_[i]; ng_strand(mb, [p+Vector((0, math.cos(a)*rr[i]*1.36, math.sin(a)*rr[i]*.9)) for a in (2*math.pi*q/10 for q in range(11))], .02, NG_ROPE)
        for u in poles:
            for sg in (-1, 1): a = gable_f(x0, x1, sg*yh, zE, zR, sag, .08); q0, q1 = a(u, .94), a(u, .55); ng_log(mb, R, q0+Vector((0, sg*.04, .22)), q1+Vector((0, sg*.09, .2)), .028, seg=2)
    wm = L3(.05, .12, .26)
    for sg in (-1, 1):
        f = gable_f(x0, x1, sg*yh, zE, zR, sag, .08)
        for k in range(L3(820, 240, 50)):                                                            # steli sollevati sulla falda, piu' fitti in gronda
            u = R.random(); fringe = k % 4 == 0; v = 0. if fringe else R.random()**1.2*.9
            p = f(u, v)+Vector((0, sg*.05, .15 if not fringe else .02-R.random()*.16)); down = (f(u, 0)-f(u, .3)).normalized(); h = R.uniform(.14, .34); side = Vector((wm/2, 0, 0))
            tip = p+down*h*(.55 if fringe else 1.)+Vector((R.uniform(-.06, .06), 0, -h*.6 if fringe else .03+R.random()*.07)); r_ = (THATCH[0]+R.uniform(0, .95)*THATCH[2], THATCH[1]+.3*THATCH[3], THATCH[2]*.03, THATCH[3]*.4); sh = R.uniform(.62, 1.05)
            with tint(mb, R.choice(('#A99A6C', '#8E8256', '#B6A878', '#98844E')), False): mb.add([p-side, p+side, tip], [(0, 1, 2)], [uv(r_, 0, 1), uv(r_, 1, 1), uv(r_, .5, 0)], [sh*.8, sh*.8, sh*1.1], mat=1)


def ng_truss(mb, R, y, W, zb, zE, zR, col=None):
    """Capriata a vista sul timpano: catena, puntoni, monaco e saette (piano XZ alla quota y)."""
    ng_log(mb, R, (-W-.22, y, zb), (W+.22, y, zb), .085, col)
    for s_ in (-1, 1):
        ng_log(mb, R, (s_*(W+.34), y-.03, zE-.18), (0, y-.03, zR-.22), .068, col)
        ng_log(mb, R, (s_*W, y, zb-.55), (s_*(W-.55), y, zb-.02), .045, col)
        ng_log(mb, R, (0, y, zb+.02), (s_*W*.45, y, zb+(zR-zb)*.45), .042, col)
        wrap(mb, s_*W, y, zb-.02, .12, 3, NG_ROPE)
    ng_log(mb, R, (0, y, zb), (0, y, zR-.22), .06, col)


def ng_planks_wall(mb, R, x0, x1, y, z0, z1, cols=NG_DARK, w=.2, ragged=.06):
    n = max(1, round((x1-x0)/(w*L3(1, 1.4, 2.6))))
    for i in range(n):
        top = (z1(lerp(x0, x1, (i+.5)/n)) if callable(z1) else z1)+R.uniform(-ragged, ragged)
        ng_board(mb, R, (lerp(x0, x1, (i+.5)/n), y+R.uniform(-.012, .012), (z0+top)/2), ((x1-x0)/n-.012, .06, top-z0), R.choice(cols))
    low = (min(z1(x0), z1(x1)) if callable(z1) else z1)-ragged-.02
    for fl, yy in ((False, y+.012), (True, y+.016)):
        q = [(x0, yy, z0), (x1, yy, z0), (x1, yy, low), (x0, yy, low)]; quad(mb, q[::-1] if fl else q, PLASTER, (.14, .10, .07))
    for z in (z0+.35, z0+1.55): ng_board(mb, R, ((x0+x1)/2, y-.045, z), (x1-x0+.05, .035, .11), '#4A3828')


def ng_wattle(mb, R, x0, x1, y, z0, z1, posts=.42):
    """Graticcio: paletti e rami intrecciati davanti e dietro."""
    n = max(2, round((x1-x0)/posts)); xs = [lerp(x0, x1, i/n) for i in range(n+1)]
    quad(mb, [(x0, y+.012, z0), (x1, y+.012, z0), (x1, y+.012, z1), (x0, y+.012, z1)], PLASTER, (.20, .14, .09))
    quad(mb, [(x1, y+.014, z0), (x0, y+.014, z0), (x0, y+.014, z1), (x1, y+.014, z1)], PLASTER, (.20, .14, .09))
    for x in xs: ng_stick(mb, R, (x, y, z0-.05), (x, y, z1+R.uniform(.02, .12)), .032, R.choice(NG_DARK))
    rows = int((z1-z0)/L3(.085, .14, .30)); m = L3(n*2, n*2, n)
    for k in range(rows):
        z = z0+(k+.5)*(z1-z0)/rows
        pts = [Vector((lerp(x0, x1, i/m), y+(.045 if (i//L3(2, 2, 1)+k) % 2 else -.045)*(1 if i % 2 else .6), z+R.uniform(-.014, .014))) for i in range(m+1)]
        cord(mb, pts, L3(.034, .05, .10) if C.lod else .0165, R.choice(NG_WICK))
        if C.lod == 0: cord(mb, [p+Vector((0, 0, .036)) for p in pts], .0165, R.choice(NG_WICK))


def ng_shelf(mb, R, x0, x1, y, z, d=.3):
    ng_board(mb, R, ((x0+x1)/2, y, z), (x1-x0, d, .05))
    for x in (x0+.1, x1-.1): ng_stick(mb, R, (x, y-d*.4, z-.02), (x, y+d*.45, z-.25), .025, '#4A3828')


def ng_counter(mb, R, x0, x1, y, d=.62, h=1.0, skirt_=True, cols=NG_DARK):
    """Banco: piano di assi spesse, fronte di assi verticali e gambe."""
    for k in range(3): ng_board(mb, R, ((x0+x1)/2+R.uniform(-.015, .015), y-d/2+d*(k+.5)/3, h-.035), (x1-x0+.12, d/3-.012, .07), R.choice(NG_WOOD))
    for x in (x0+.06, (x0+x1)/2, x1-.06):
        for yy in (y-d/2+.06, y+d/2-.06): ng_log(mb, R, (x, yy, 0), (x, yy, h-.07), .055, seg=2)
    if skirt_:
        n = max(2, round((x1-x0)/L3(.17, .25, .5)))
        for i in range(n):
            z1 = h-.09; z0 = .08+R.uniform(-.02, .07)
            ng_board(mb, R, (lerp(x0, x1, (i+.5)/n), y-d/2+.08+R.uniform(-.008, .008), (z0+z1)/2), ((x1-x0)/n-.014, .045, z1-z0), R.choice(cols))
    ng_board(mb, R, ((x0+x1)/2, y-d/2+.04, h-.13), (x1-x0, .04, .09), '#4A3828')
    ng_board(mb, R, ((x0+x1)/2, y-d/2+.04, .26), (x1-x0, .035, .08), '#4A3828')


def ng_stool(mb, R, x, y, h=.46, r=.19, cloth_=None):
    ng_board(mb, R, (x, y, h), (r*2, r*1.6, .06), '#94734C', rz=R.uniform(-.2, .2))
    for sx in (-1, 1):
        for sy in (-1, 1): ng_stick(mb, R, (x+sx*r*1.0, y+sy*r*.85, 0), (x+sx*r*.65, y+sy*r*.55, h-.02), .030, '#6B4E36')
    if cloth_: ribbon(mb, R, [(x, y+r, h+.04), (x, y, h+.05), (x, y-r*.9, h+.045), (x, y-r, h-.22)], r*1.2, cloth_)


def ng_creel(mb, R, x, y, z, r=.3, h=.62, rz=0, tilt=0, col=None):
    """Nassa conica a graticcio: stecche a spirale nei due versi, cerchi e imboccatura."""
    col = col or R.choice(NG_WICK); m = L3(9, 6, 4); seg = L3(5, 3, 2); th = L3(.0125, .022, .045)
    pr = lambda t: lerp(r, r*.22, t)*(1+.22*math.sin(math.pi*t))
    with put(mb, x, y, z, rz, tilt):
        for sg in (-1, 1):
            for i in range(m):
                a0 = 2*math.pi*(i+(sg+1)*.25)/m
                ng_strand(mb, [(math.cos(a0+sg*1.9*t/seg)*pr(t/seg), math.sin(a0+sg*1.9*t/seg)*pr(t/seg), h*t/seg+.01) for t in range(seg+1)], th, col, L3(4, 3, 3))
        for t, k in ((0, 2.0), (.36, 1.2), (.68, 1.2), (1, 1.7)): ng_ring(mb, 0, 0, t*h+.012, pr(t)+.008, th*k, R.choice(NG_WICK), 13)
        ng_ring(mb, 0, 0, h+.07, r*.12, th*1.3, NG_WICK[2], 8)


def ng_jug(mb, R, x, y, z, s=1., col=None):
    col = col or R.choice(('#8A5A3C', '#9C7048', '#6E5040', '#A8845A', '#5E6248'))
    with tint(mb, col): lathe(mb, [(.004, 0, .5), (.08*s, .008, .8), (.13*s, .10*s, 1.), (.11*s, .20*s, 1.1), (.055*s, .26*s, .9), (.075*s, .30*s, 1.05), (.05*s, .30*s, .5), (.004, .25*s, .3)], PLASTER, c=(x, y, z), n=L3(11, 7, 5))


def ng_gourd(mb, R, x, y, z):
    """Zucca appesa al capo di una corda (z = attacco)."""
    cord(mb, [Vector((x, y, z)), Vector((x, y, z-.28))], .010, NG_ROPE)
    with tint(mb, '#B08A48'): lathe(mb, [(.004, -.62, .6), (.09, -.58, .85), (.12, -.50, 1.), (.09, -.42, 1.05), (.045, -.37, .9), (.065, -.33, 1.05), (.04, -.28, .9), (.004, -.27, .6)], PLASTER, c=(x, y, z), n=L3(12, 8, 5))


def ng_eel(mb, R, x, y, z, L=.85, i=0):
    cord(mb, [Vector((x, y, z+.10)), Vector((x, y, z))], .008, NG_ROPE)
    P_ = [(x+.035*math.sin(t*7+i), y+.025*math.cos(t*5+i), z-t*L) for t in (0, .25, .5, .75, 1)]
    limb(mb, R, P_, lambda t: .040*math.sin(math.pi*min(.93, t*.78+.14))+.007, R.choice(('#6E7672', '#878C80', '#5A6260', '#9A9684')), 7, .1, .06, .2, i)
    if C.lod < 2:
        with tint(mb, '#1E1C1A'): lathe(mb, [(.004, -.012, 1), (.012, 0, 1), (.004, .012, 1)], PLASTER, (x, y-.03, z-.07), n=5)


def ng_flat_eel(mb, R, x, y, z, rz):
    with put(mb, x, y, z, rz): limb(mb, R, [(-.3, 0, 0), (-.1, .03, .008), (.1, -.025, .008), (.3, .02, 0)], lambda t: .032*math.sin(math.pi*min(.95, t*.85+.08))+.005, R.choice(('#4E5852', '#68706A', '#3E463E')), 6, .1, .05, .1, rz)


def ng_hang(mb, x, y, z0, z1, r=.008):
    cord(mb, [Vector((x, y, z0)), Vector((x, y, z1))], r, NG_ROPE)


def ng_coil(mb, x, y, z, r=.2, k=4, rz=0, rx=0):
    with put(mb, x, y, z, rz, rx):
        for i in range(L3(k, 2, 1)): ng_ring(mb, 0, 0, i*.035, r-(i % 2)*.03, .022)


def ng_wall_coil(mb, R, x, y, z, r=.18):
    for i in range(L3(3, 2, 1)):
        rr = r-i*.022; ng_strand(mb, [(x+rr*math.cos(a)+i*.01, y-i*.015, z+rr*1.15*math.sin(a)) for a in (2*math.pi*j/L3(14, 9, 6) for j in range(L3(15, 10, 7)))], .021, NG_ROPE, 4)


def ng_blades(mb, R, p, k, h, lean, col=None):
    with tint(mb, col or '#B7A458', False):
        for _ in range(L3(k, k//2, k//4)): blade(mb, R, (p[0]+R.gauss(0, .05), p[1]+R.gauss(0, .05), p[2]), h*R.uniform(.7, 1.3), L3(.022, .045, .09), lean, R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)


def ng_sheaf(mb, R, p, q, r=.16, k=54, flare=1.6):
    """Fascio di canne legato: steli che si aprono alle due estremita', con due legature."""
    p, q = Vector(p), Vector(q); d = q-p; L = d.length; d.normalize(); s_ = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); t_ = d.cross(s_); col = R.choice(NG_REED)
    for i in range(L3(k, k//2, k//6)):
        a = R.uniform(0, 6.283); w = R.random()**.5; o = (s_*math.cos(a)+t_*math.sin(a))*r*w
        a0, mid, a1 = p+o*flare*.85, p+d*L*.45+o*.55, p+d*(L*R.uniform(.88, 1.14))+o*flare*R.uniform(.9, 1.35)
        c = R.choice((col, col, *NG_REED)); ng_strand(mb, [a0, mid, a1], L3(.015, .022, .038), c, 3, .75)
        if C.lod == 0 and i % 4 == 0:
            with tint(mb, '#D2BC6E', False): mb.add([a1-s_*.02, a1+s_*.02, a1+d*R.uniform(.1, .24)+o*.4], [(0, 1, 2)], [uv(BLADES[0], 0, 0), uv(BLADES[0], 1, 0), uv(BLADES[0], .5, 1)], [.8, .8, 1.], mat=1)
    for u in (.40, .50):
        c_ = p+d*L*u; ng_strand(mb, [c_+(s_*math.cos(a)+t_*math.sin(a))*r*.66 for a in (2*math.pi*j/L3(12, 8, 6) for j in range(L3(13, 9, 7)))], .022, '#7A5A34')


def ng_basket(mb, R, x, y, z, r=.3, h=.3, fill=None, col=None):
    """Cesta intrecciata aperta, con bordo grosso e, a scelta, il contenuto."""
    col = col or R.choice(('#8A6A38', '#A2804A', '#74582E', '#937040'))
    with tint(mb, col): lathe(mb, [(.004, 0, .5), (r*.72, .01, .65), (r*.95, h*.45, .9), (r, h, 1.05), (r*.9, h, .7), (r*.86, h*.7, .35), (.004, h*.55, .3)], CLEAN, c=(x, y, z), n=L3(13, 9, 7))
    rows = L3(max(3, int(h/.085)), 3, 1)
    for k in range(rows):
        t = (k+.5)/rows; rr = r*(.74+.28*min(1, t*1.6)); ng_ring(mb, x, y, z+h*t, rr+.004, L3(.019, .024, .04), NG_WICK[k % 2*2+(k % 3 == 0)])
    ng_ring(mb, x, y, z+h+.008, r*.96, L3(.03, .038, .05), NG_WICK[1], 16)
    if C.lod == 0:
        for i in range(9):
            a = 2*math.pi*i/9; ng_strand(mb, [(x+math.cos(a)*r*k, y+math.sin(a)*r*k, z+h*t) for k, t in ((.76, .03), (.99, .5), (1.05, 1.))], .013, NG_WICK[2], 3)
    if fill == 'reeds':
        for _ in range(L3(44, 18, 6)):
            a = R.uniform(0, 6.283); w = R.random()**.5*r*.7; b = Vector((x+math.cos(a)*w, y+math.sin(a)*w, z+h*.5)); ng_strand(mb, [b, b+Vector((math.cos(a)*w*1.3+R.uniform(-.08, .08), math.sin(a)*w*1.3+R.uniform(-.08, .08), h*.5+R.uniform(.22, .5)))], L3(.013, .018, .03), R.choice(NG_REED), 3, .6)
    elif fill == 'eels':
        for i in range(L3(14, 7, 3)):
            a = R.uniform(0, 6.283); b = Vector((x+math.cos(a)*r*.45, y+math.sin(a)*r*.45, z+h*.6)); ng_stick(mb, R, b, b+Vector((math.cos(a)*.1, math.sin(a)*.1, R.uniform(.2, .38))), .024, R.choice(('#4E5852', '#68706A', '#5A4A38')))
    elif fill == 'skeins':
        for _ in range(L3(7, 4, 2)): ng_coil(mb, x+R.uniform(-.1, .1)*r*3, y+R.uniform(-.1, .1)*r*3, z+h*.62+R.uniform(0, .08), r*.4, 2, R.uniform(0, 90), R.uniform(-20, 20))


def ng_mat_stack(mb, R, x, y, z, w=.62, d=.45, k=5):
    for i in range(k):
        c = R.choice(('#B49A50', '#9E8A46', '#C0A65C', '#8E8040')); rz = R.uniform(-.09, .09)
        ng_board(mb, R, (x, y, z+.022+i*.045), (w*R.uniform(.9, 1.), d*R.uniform(.9, 1.), .036), c, rz=rz)
        if C.lod == 0:
            for j in range(5): cord(mb, [Vector((x-w*.45+j*w*.22, y-d*.50, z+.022+i*.045)), Vector((x-w*.45+j*w*.22+.03, y-d*.50, z+.04+i*.045))], .009, '#6E5A30')


def ng_rolled_mat(mb, R, x, y, z, L, r, base, band):
    """Stuoia arrotolata appesa in piedi, con fasce e zigzag (z = capo alto)."""
    with tint(mb, base): log(mb, R, (x, y, z-L), (x, y, z), r, r, wob=.02, seg=2)
    for t in (.14, .24, .74, .86):
        ring_cord(mb, x, y, z-L*t, r+.004, .018, band)
    if C.lod < 2:
        for k in range(L3(9, 5, 0)):
            zz = z-L*.34-k*L*.04; cord(mb, [Vector((x+(r+.008)*math.cos(a), y+(r+.008)*math.sin(a), zz+(.018 if j % 2 else -.018))) for j, a in enumerate(math.pi+math.pi*j/6 for j in range(7))], .009, band)
    for dx in (-r*.6, r*.6): ng_hang(mb, x+dx, y, z-.02, z+.14)


def ng_herring(mb, R, x, y, z, w, h):
    """Stuoia a spina di pesce tesa (z = bordo alto)."""
    with tint(mb, '#8E7436'): plank(mb, R, (x, y+.02, z-h/2), (w, .012, h))
    nx, nz = L3(8, 5, 3), L3(12, 7, 4)
    for i in range(nx):
        for j in range(nz):
            c = ('#C4A65A', '#B2944C', '#D0B468')[(i+j) % 3]
            with tint(mb, c): plank(mb, R, (x-w/2+(i+.5)*w/nx, y, z-(j+.5)*h/nz), (w/nx*1.22, .012, h/nz*.62), tilt3(0, .55 if i % 2 else -.55, 0), bev=.003)
    ng_log(mb, R, (x-w/2-.07, y, z+.02), (x+w/2+.07, y, z+.02), .025)
    for i in range(L3(14, 7, 0)):
        xx = x-w/2+(i+.5)*w/14; cord(mb, [Vector((xx, y, z-h)), Vector((xx+R.uniform(-.015, .015), y, z-h-R.uniform(.06, .12)))], .008, '#C4A65A')


def ng_candle(mb, R, x, y, z, h, r=.035, lit=True):
    with tint(mb, R.choice(NG_WAX)): lathe(mb, [(.004, 0, .7), (r*1.05, .004, .8), (r, h*.6, 1.), (r*.93, h, 1.12), (r*.55, h+.008, 1.2), (.004, h-.004, .8)], PLASTER, c=(x, y, z), n=L3(8, 6, 4))
    if C.lod == 0:
        for _ in range(1):
            a = R.uniform(0, 6.28)
            with tint(mb, '#F4E2AE'): log(mb, R, (x+math.cos(a)*r*.95, y+math.sin(a)*r*.95, z+h-R.uniform(.03, .09)), (x+math.cos(a)*r*.85, y+math.sin(a)*r*.85, z+h), .010, .008, wob=0, seg=1, ends=(0, 0))
    if lit: flame(mb, R, x, y, z+h+.008, .085, .022)


def ng_candles(mb, R, x0, x1, y, z, k, d=.1, hs=(.10, .30), lit=True):
    for i in range(k):
        x = lerp(x0, x1, (i+R.uniform(.2, .8))/k); ng_candle(mb, R, x, y+(d if i % 2 else -d)*R.uniform(.2, 1), z, R.uniform(*hs), R.uniform(.028, .045), lit)


def ng_scissors(mb, R, x, y, z):
    ng_hang(mb, x, y, z+.16, z)
    for s_ in (-1, 1):
        log_iron(mb, R, (x, y, z-.05), (x+s_*.07, y, z-.30))
        cord(mb, [Vector((x+s_*.05+.038*math.cos(a), y, z+.004+.05*math.sin(a))) for a in (2*math.pi*j/8 for j in range(9))], .011, '#3A3638')
        log_iron(mb, R, (x, y, z-.05), (x+s_*.035, y, z-.02))


def ng_knife(mb, R, x, y, z, L=.3):
    ng_stick(mb, R, (x, y, z), (x, y, z-L*.4), .022, '#6B4E36')
    with tint(mb, '#8A908E'): plank(mb, R, (x, y, z-L*.72), (.04, .012, L*.62), bev=.003)


def ng_bunch(mb, R, x, y, z):
    """Mazzo di erbe o di stoppini appeso."""
    ng_hang(mb, x, y, z, z-.1)
    for i in range(L3(28, 12, 5)):
        a = R.uniform(0, 6.28); w = R.random()*.10; ng_strand(mb, [(x, y, z-.1), (x+math.cos(a)*w, y+math.sin(a)*w*.6, z-.1-R.uniform(.22, .36))], .011, R.choice(NG_STRAW), 3, .5)
    ring_cord(mb, x, y, z-.13, .025, .012, '#6E5030')


def ng_window(mb, R, x, y, z, rz=0, w=.5, h=.5):
    """Finestrella accesa applicata al muro, senza bucarlo (da dentro non si vede)."""
    with put(mb, x, y, z, rz):
        with tint(mb, '#F0B24E'): mb.add([(-w/2, -.02, 0), (w/2, -.02, 0), (w/2, -.02, h), (-w/2, -.02, h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.62, .8, 1., .9], smooth=False)
        for s_ in (-1, 1): ng_board(mb, R, (s_*w/2, -.05, h/2), (.09, .09, h+.08), '#8A5A3C')
        for zz, d in ((0, .2), (h, .12)): ng_board(mb, R, (0, -.06, zz), (w+.24, d, .08), '#8A5A3C')
        ng_board(mb, R, (0, -.045, h/2), (.04, .04, h), '#6B4E36'); ng_board(mb, R, (0, -.045, h*.55), (w, .04, .04), '#6B4E36')


def ng_cloth_sheet(mb, R, f, nu, nv, col):
    """Telo con pieghe, visibile dai due lati."""
    with tint(mb, col):
        for fl, dz in ((False, 0), (True, -.012)):
            sheet(mb, lambda u, v: f(u, v)+Vector((0, 0, dz)), L3(nu, nu//2, 3), L3(nv, nv//2, 3), W_PAINT[1], lambda u, v: .85+.25*math.sin(u*17+v*5)**2, lambda u, v: (tri_wave(v*2), tri_wave(u*3)), flip=fl)


def ng_box(a, b): return (tuple(a), tuple(b))


# ---------- 1. pesce e nasse
def marsh_shop_fish(R):
    mb = MB(); W, D = 1.85, 1.35                                                                     # pianta coperta 3,7 x 2,7
    ng_ground(mb, R, -3.05, 2.65, -2.45, 1.85, 'stone', 130)
    for x in (-W, W):
        for y in (-D, D): ng_post(mb, R, x, y, 2.55, .095)
    ng_post(mb, R, -.72, -D, 2.55, .07)
    for x in (-W, W): ng_log(mb, R, (x, -D-.3, 2.52), (x, D+.2, 2.52), .085)
    ng_log(mb, R, (-W-.25, D, 2.45), (W+.25, D, 2.45), .08)
    with put(mb, 0, 0, 0, 90): ng_thatch(mb, R, -D-.34, D+.40, W+.42, 2.40, 3.66, .07)
    for y in (-D-.02, D+.02): ng_truss(mb, R, y, W, 2.48, 2.45, 3.55)
    for j in range(L3(8, 4, 0)): ng_board(mb, R, (-W+.25+j*(2*W-.5)/7, D+.02, 2.92-abs(j-3.5)*.14), (.42, .04, .72-abs(j-3.5)*.20), R.choice(NG_DARK))
    # retro di assi, fianco sinistro di graticcio, fianco destro basso
    ng_planks_wall(mb, R, -W+.05, W-.05, D+.01, .05, 2.40)
    with put(mb, -W, 0, 0, 90):
        ng_board(mb, R, (0, 0, .42), (2*D, .09, .84), '#54402C'); ng_wattle(mb, R, -D+.06, D-.06, -.02, .84, 2.36)
        for z in (.88, 2.40): ng_log(mb, R, (-D, -.05, z), (D, -.05, z), .05)
    with put(mb, W, 0, 0, 90):
        ng_planks_wall(mb, R, -D+.05, D-.05, 0, .05, 1.05, ragged=.03); ng_log(mb, R, (-D, 0, 1.12), (D, 0, 1.12), .06)
        ng_wattle(mb, R, .25, D-.05, 0, 1.15, 2.36)
    # fianco corto davanti a sinistra (sportello col graticcio)
    ng_wattle(mb, R, -W+.08, -1.30, -D+.02, .10, .95, .28)
    ng_window(mb, R, -.8, D+.06, 1.45, 180, .55, .5)
    # banco a L sul fronte
    ng_counter(mb, R, -.68, W-.06, -D+.05, .66, 1.0)
    with put(mb, W-.33, .12, 0, 90): ng_counter(mb, R, -.80, .95, 0, .5, 1.0, False)
    # telo azzurro grigio drappeggiato sul fronte
    for i, (x, w, l) in enumerate(((.55, .30, .62), (1.02, .26, .76), (1.36, .16, .55))):
        ribbon(mb, R, [(x, -D+.10, 1.015), (x, -D-.26, 1.02), (x+.02, -D-.34, .88), (x-.02, -D-.32, .98-l)], w*1.6, ('#4E6070', '#56697A', '#445464')[i], (1, 0, 0))
    # vassoio di anguille, ceppo e coltello, lanterna
    ng_board(mb, R, (.45, -D-.02, 1.035), (.82, .46, .05), '#8A6A46')
    for s_ in (-1, 1): ng_board(mb, R, (.45, -D-.02+s_*.22, 1.09), (.86, .035, .09), '#94734C'); ng_board(mb, R, (.45+s_*.42, -D-.02, 1.09), (.035, .46, .09), '#94734C')
    for i in range(9): ng_flat_eel(mb, R, .45+R.uniform(-.06, .06), -D-.19+i*.042, 1.085+(i % 3)*.02, R.uniform(-14, 14))
    with tint(mb, '#8E6C46'): lathe(mb, [(.004, 0, .6), (.24, .0, .8), (.22, .20, 1.), (.004, .22, 1.2)], CLEAN, c=(-.42, -D, 1.0), n=L3(16, 10, 7), wob=.04)
    ring_cord(mb, -.42, -D, 1.08, .235, .014, '#5A4632')
    with put(mb, -.42, -D, 1.235, 25): ng_board(mb, R, (.02, 0, 0), (.24, .10, .014), '#A8AEAA'); ng_stick(mb, R, (-.20, 0, .005), (-.09, 0, .005), .022, '#5F4630')
    for i in range(4): ng_board(mb, R, (-.10+i*.04, -D-.22, 1.015), (.022, .22, .022), '#4A4446', rz=R.uniform(-.6, .6))
    iron_lantern(mb, R, 1.45, -D+.02, 1.0, .95)
    # anguille appese alla trave davanti, nasse e zucca
    ng_log(mb, R, (-W, -D-.14, 2.30), (W, -D-.14, 2.30), .045)
    for i, (x, L) in enumerate(((-.35, .82), (-.12, .98), (.12, .90), (.34, .74))): ng_eel(mb, R, x, -D-.14, 2.14, L, i)
    for x in (-.35, -.12, .12, .34): ng_hang(mb, x, -D-.14, 2.24, 2.30)
    for x, y, z, r, h in ((.78, -D+.55, 1.62, .19, .42), (1.18, -D+.3, 1.70, .17, .40), (1.50, -D+.62, 1.55, .21, .46), (.62, .9, 1.75, .16, .36)):
        ng_creel(mb, R, x, y, z, r, h, R.uniform(0, 90)); ng_hang(mb, x, y, z+h+.05, 2.55)
    web(mb, R, lambda u, v: Vector((-.98+(u-.5)*.52*(.35+.65*math.sin(math.pi*min(1, v*.8+.1))), -D-.15-.05*math.sin(u*9), 2.20-v*.98)), 7, 11, '#8E7A52', .006, floats=0)
    ng_gourd(mb, R, W+.02, -D-.30, 2.48); ng_bunch(mb, R, -1.55, -D-.12, 2.36)
    # rete stesa sul fronte del banco e boe
    web(mb, R, lambda u, v: Vector((lerp(-.62, .15, u), -D-.29-.08*math.sin(u*math.pi)*math.sin(v*2.6), .96-v*(.55+.22*math.sin(u*math.pi)))), 11, 8, '#9A845A', .007, floats=0)
    for x, z, r in ((-.55, .38, .12), (1.68, .62, .14)):
        with tint(mb, '#566A52'): lathe(mb, [(.004, -r, .6), (r*.75, -r*.65, .85), (r, 0, 1.), (r*.75, r*.65, 1.15), (.004, r, 1.)], PLASTER, c=(x, -D-.34, z), n=L3(12, 8, 6))
        for a in (0, math.pi/2): cord(mb, [Vector((x+math.cos(a)*(r+.01)*math.cos(t), -D-.34+math.sin(a)*(r+.01)*math.cos(t), z+(r+.01)*math.sin(t))) for t in (2*math.pi*j/12 for j in range(13))], .010, NG_ROPE)
        ng_hang(mb, x, -D-.34, z+r, .96)
    # interno: mensole, orci, ceste, rotoli di corda
    for z in (1.28, 1.80): ng_shelf(mb, R, -1.6, 1.6, D-.17, z, .28)
    for i in range(12):
        x = -1.45+i*.26+R.uniform(-.04, .04); z = 1.305 if i % 2 else 1.825
        if i % 5 == 3: ng_coil(mb, x, D-.2, z+.02, .11, 4)
        elif i % 4 == 1: ng_basket(mb, R, x, D-.2, z, .12, .16)
        else: ng_jug(mb, R, x, D-.19, z, R.uniform(.7, 1.05))
    ng_counter(mb, R, -1.55, -.1, D-.34, .42, .86, False)
    ng_basket(mb, R, -1.15, D-.36, .86, .22, .2, 'eels'); ng_jug(mb, R, -.55, D-.36, .86, 1.1); ng_basket(mb, R, -1.45, .55, .07, .28, .42, 'eels')
    with put(mb, .75, .75, .06): barrel(mb, R, .28, .68)
    ng_wall_coil(mb, R, -1.1, D-.06, 2.15, .2); ng_wall_coil(mb, R, W+.11, -.55, 1.55, .19)
    # nasse impilate fuori a sinistra, botte con pertiche, sassi
    for x, y, z, r, h, tl in ((-2.62, -.55, .06, .36, .78, 0), (-2.15, -1.48, .06, .33, .82, 0), (-2.55, .25, .06, .34, .66, 0), (-2.50, .22, .72, .29, .58, 6), (-2.60, -1.35, .06, .30, .60, 0), (-2.38, -.25, .06, .28, .72, -4), (-2.58, .95, .06, .3, .7, 0), (-1.62, -1.80, .06, .26, .56, 0)):
        ng_creel(mb, R, x, y, z, r, h, R.uniform(0, 90), tl)
    with put(mb, -.95, -D-.62, .06): barrel(mb, R, .24, .50)
    for i in range(10):
        a = R.uniform(0, 6.28); ng_stick(mb, R, (-.95+math.cos(a)*.1, -D-.62+math.sin(a)*.1, .5), (-.95+math.cos(a)*.24, -D-.62+math.sin(a)*.24, R.uniform(.74, .96)), .022, R.choice(('#6E7672', '#5A4A38', '#8A6A46')))
    ng_coil(mb, .35, -D-.62, .08, .2, 3)
    for x, y, s in ((2.28, -1.55, .42), (2.42, -1.05, .30), (2.02, -1.85, .26), (2.35, .4, .24)):
        with tint(mb, R.choice(NG_STONE)): boulder(mb, R, (x, y, .04), (s, s*.8, s*.45), rough=.10)
        moss(mb, R, (x, y, .04+s*.42), s*.22, R.choice(SMUSCHIO), .3)
    reeds(mb, R, [(2.45, -1.9), (2.5, -.7), (2.4, 1.4), (-2.9, 1.5), (-2.85, -1.9)], .9)
    boxes = [ng_box((-3.05, -2.45, -.3), (2.65, 1.85, .05)), ng_box((-W-.08, -D, 0), (-W+.08, D, 2.4)), ng_box((-W, D-.55, 0), (W, D+.08, 2.4)), ng_box((W-.6, -D, 0), (W+.08, D, 1.05)),
             ng_box((-.72, -D-.32, 0), (W, -D+.40, 1.04)), ng_box((-W, -D-.06, 0), (-1.28, -D+.08, .96)), ng_box((-2.95, -1.75, 0), (-2.0, 1.25, .8)), ng_box((-1.2, -D-.87, 0), (-.70, -D-.37, .58))]
    return mb, boxes


# ---------- 2. stuoie e cesti
def marsh_shop_weaver(R):
    mb = MB(); W, D = 2.25, 1.20
    ng_ground(mb, R, -3.15, 3.15, -2.55, 1.70, 'plank', 120)
    for x in (-W, -.75, W):
        ng_post(mb, R, x, -D, 2.66 if x != -.75 else 2.72, .09)
    for x in (-W, W): ng_post(mb, R, x, D, 2.45, .09)
    ng_post(mb, R, .75, D, 2.45, .07, False)
    ng_log(mb, R, (-W-.45, -D, 2.62), (W+.45, -D, 2.62), .09); ng_log(mb, R, (-W-.3, D, 2.45), (W+.3, D, 2.45), .085)
    for x in (-W, -.75, W): ng_log(mb, R, (x, -D-.28, 2.55), (x, D+.2, 2.50), .075)
    for x in (-W, W):
        ng_log(mb, R, (x, -D, 2.18), (x+(.42 if x < 0 else -.42), -D, 2.58), .045); ng_log(mb, R, (x, 0, 2.56), (x, 0, 3.22), .06)
        for s_ in (-1, 1): ng_log(mb, R, (x, s_*1.38, 2.64), (x, 0, 3.38), .065)
    ng_log(mb, R, (-.75, 0, 2.55), (-.75, 0, 3.25), .06)
    ng_thatch(mb, R, -W-.50, W+.50, 1.44, 2.74, 3.56, -.09, '#9E9C76', (.08, .30, .52, .74, .93))
    # retro: fondo di assi, pannello intonacato e graticcio
    ng_planks_wall(mb, R, -W+.05, -.75, D+.01, .05, 2.40)
    with put(mb, -.75, D+.0, 0):
        with tint(mb, '#A8885C'): plaster_wall(mb, R, W+.70, 2.35, .05, foot=.7)
        with tint(mb, '#8A6E4C'):
            with put(mb, W+.70, .05, 0, 180): plaster_wall(mb, R, W+.70, 2.35, .05, foot=.7)
    for x, x_ in ((-W, -1), (W, 1)):
        with put(mb, x, 0, 0, 90):
            ng_planks_wall(mb, R, -D+.06, D-.06, 0, .05, 1.15 if x > 0 else 2.0, ragged=.04)
            ng_wattle(mb, R, -D+.1, D-.1, 0, 1.2 if x > 0 else 2.02, 2.38)
            ng_log(mb, R, (-D, 0, 2.42), (D, 0, 2.42), .05)
    ng_window(mb, R, .9, D+.09, 1.35, 180, .55, .5)
    # mensole e merce in fondo
    for x0, x1, zz in ((-2.15, -.85, (1.35, 1.85)), (.80, 2.12, (1.32,))):
        for z in zz: ng_shelf(mb, R, x0, x1, D-.2, z, .34)
    ng_basket(mb, R, -1.90, D-.22, 1.875, .17, .22, 'skeins'); ng_mat_stack(mb, R, -1.40, D-.22, 1.875, .42, .3, 5); ng_basket(mb, R, -1.02, D-.22, 1.875, .14, .16)
    ng_jug(mb, R, -1.0, D-.22, 1.375, 1.1); ng_mat_stack(mb, R, -1.85, D-.22, 1.375, .40, .3, 3)
    for i in range(5): ng_coil(mb, 1.0+i*.24, D-.22, 1.36, .10, 3+(i % 2))
    ng_hang(mb, -2.1, D-.09, 1.70, 1.70)
    ng_log(mb, R, (-2.15, D-.08, 1.20), (-.85, D-.08, 1.20), .025)
    for i in range(7):
        x = -2.02+i*.19
        if i % 3 == 1: ng_scissors(mb, R, x, D-.12, 1.10)
        else: ng_hang(mb, x, D-.12, 1.20, 1.12); ng_knife(mb, R, x, D-.12, 1.12, .30+.05*(i % 2))
    ng_log(mb, R, (.80, D-.08, 1.90), (2.12, D-.08, 1.90), .025)
    for i in range(10): ng_knife(mb, R, .9+i*.12, D-.12, 1.88, .26+.08*(i % 3 == 0))
    # stuoie arrotolate e stuoia a spina di pesce appese
    for x, base, band, L in ((-.46, '#C2A65E', '#6E5A34', 1.30), (-.17, '#D0B872', '#8A6A3A', 1.12), (.14, '#AE9A58', '#4E5A50', 1.36)):
        ng_rolled_mat(mb, R, x, -D+.14, 2.40, L, .125, base, band)
    ng_herring(mb, R, .92, -D+.10, 2.45, 1.05, 1.02)
    for x, z, r in ((1.72, 1.90, .19), (2.04, 1.80, .17), (1.88, 1.42, .15)):
        ng_basket(mb, R, x, D-.34 if z < 1.5 else -D+.3, z if z > 1.5 else 1.36, r, r*1.25)
        if z > 1.5:
            cord(mb, [Vector((x+r*math.cos(a), -D+.3, z+r*1.25+r*1.2*math.sin(a))) for a in (math.pi*j/8 for j in range(9))], .018, NG_WICK[0]); ng_hang(mb, x, -D+.3, z+r*2.45, 2.60)
    # banco lungo con ripiano sotto
    ng_counter(mb, R, -.72, W-.05, -D-.02, .72, .98, False)
    ng_board(mb, R, ((-.72+W)/2, -D, .36), (W+.66, .6, .05), '#6B4E36')
    ng_counter(mb, R, -W+.1, -.82, .50, .55, .92, False)
    with tint(mb, '#A88A4E'): lathe(mb, [(.004, 0, .7), (.36, .0, .8), (.40, .07, 1.05), (.36, .08, .9), (.34, .03, .65), (.004, .035, .9)], CLEAN, c=(.95, -D+.02, .98), n=L3(24, 14, 8))
    ring_cord(mb, .95, -D+.02, 1.055, .385, .022, NG_WICK[0])
    with put(mb, -.25, -D-.05, 1.0, 20):
        for i in range(L3(16, 8, 3)): ng_stick(mb, R, (-.3, -.1+i*.012, .012), (.3+R.uniform(-.06, .06), -.14+i*.02, .015+R.random()*.03), .011, R.choice(NG_REED))
    with put(mb, -.58, -D-.14, 1.01, -30): ng_log(mb, R, (-.12, 0, .06), (.12, 0, .06), .065, '#5F4630'); ng_stick(mb, R, (0, 0, .05), (.02, -.30, .02), .022, '#94734C')
    for x, rz in ((.18, 50), (.34, -20)):
        with put(mb, x, -D-.20, 1.0, rz): ng_board(mb, R, (0, 0, .008), (.26, .04, .012), '#9AA09E'); ng_stick(mb, R, (-.2, 0, .012), (-.1, 0, .012), .018, '#5F4630')
    ng_coil(mb, .45, -D-.12, 1.02, .08, 2); iron_lantern(mb, R, 1.78, -D+.1, .98, 1.0)
    ng_mat_stack(mb, R, 1.55, -D+.22, .98, .34, .24, 3); ng_basket(mb, R, 2.05, -D-.1, .98, .14, .14)
    ng_mat_stack(mb, R, -1.55, .5, .92, .6, .4, 4); ng_basket(mb, R, -1.02, .5, .92, .18, .18, 'skeins')
    # ceste, fasci e stuoie a terra
    ng_basket(mb, R, .05, -D-.02, .385, .24, .24); ng_basket(mb, R, .70, -D+.02, .385, .26, .22, 'skeins'); ng_mat_stack(mb, R, 1.45, -D, .385, .55, .42, 4); ng_basket(mb, R, 1.98, -D, .385, .2, .2)
    ng_basket(mb, R, -.45, -1.98, .06, .40, .46); ng_basket(mb, R, -1.20, -1.78, .06, .30, .30, 'skeins'); ng_basket(mb, R, -1.60, -1.30, .06, .31, .28)
    ng_basket(mb, R, 2.55, -1.20, .06, .44, .55, 'reeds'); ng_basket(mb, R, 2.70, -1.98, .06, .38, .32, 'reeds')
    ng_basket(mb, R, 1.30, -1.82, .06, .25, .22); ng_basket(mb, R, 1.72, -1.60, .06, .20, .28)
    ng_mat_stack(mb, R, 1.90, -2.14, .06, .66, .46, 6); ng_stool(mb, R, .50, -1.95, .46, .20)
    for x, y in ((-2.78, -1.55), (-2.32, -1.72), (-2.62, -.70)): ng_sheaf(mb, R, (x, y, .08), (x+R.uniform(-.08, .14), y+R.uniform(.02, .2), 1.18), .17, 60)
    ng_sheaf(mb, R, (-1.95, -1.05, .08), (-2.05, -.95, 1.00), .15, 44)
    for x, y in ((-2.0, .1), (-1.55, .2)): ng_sheaf(mb, R, (x, y, .95), (x+.1, y+.2, 1.85), .13, 40)
    ng_sheaf(mb, R, (-.62, -2.40, .18), (-1.12, -1.70, .34), .12, 44, 1.5)
    for i in range(4): ng_sheaf(mb, R, (-1.75+i*.02, .0-.14*i+.3, 1.02+.03*i), (-.95, .05-.14*i+.3, 1.04+.03*i), .06, 16, 1.2)
    for x, y in ((-1.0, -D+.02), (.2, .55), (-1.7, -.55)): ng_blades(mb, R, (x, y, .07), 24, .28, .8, '#C2AC62')
    # tenda di tela e graticcio di canne sul fianco sinistro
    ng_log(mb, R, (-3.12, -1.05, 1.0), (-3.12, -1.05, 2.45), .045); ng_log(mb, R, (-3.12, .85, 0), (-3.12, .85, 2.35), .05)
    ng_log(mb, R, (-3.14, -1.12, 2.40), (-3.10, .95, 2.32), .035)
    ng_cloth_sheet(mb, R, lambda u, v: Vector((lerp(-W-.05, -3.18, v), lerp(-D, -1.05+(u)*1.95, v)*1 if v else lerp(-D, D*.6, u), lerp(2.56, 2.36, v)-.16*math.sin(math.pi*v)*(.5+.5*math.sin(u*3))-.04*math.sin(u*14)*v)), 10, 8, '#B7A47E')
    for i in range(L3(34, 18, 9)):
        y = -1.0+i*1.8/L3(33, 17, 8); ng_stick(mb, R, (-3.12+R.uniform(-.02, .02), y, 1.12+R.uniform(-.1, .06)), (-3.12, y, 2.28), L3(.016, .03, .05), R.choice(NG_REED))
    for z in (1.42, 2.02): cord(mb, [Vector((-3.14, -1.02+i*.2, z+(.012 if i % 2 else -.012))) for i in range(10)], .02, '#7A5A34')
    reeds(mb, R, [(-3.1, -2.2), (-3.0, 1.5), (3.05, .6), (3.0, 1.5)], .9)
    boxes = [ng_box((-3.15, -2.55, -.3), (3.15, 1.70, .05)), ng_box((-W, D-.4, 0), (W, D+.1, 2.4)), ng_box((-W-.08, -D, 0), (-W+.08, D, 2.4)), ng_box((W-.08, -D, 0), (W+.08, D, 1.2)),
             ng_box((-.82, -D-.40, 0), (W, -D+.36, 1.02)), ng_box((-W, .22, 0), (-.82, .80, .95)), ng_box((-2.95, -1.92, 0), (-1.75, -.55, 1.0)),
             ng_box((-.87, -2.40, 0), (-.03, -1.56, .52)), ng_box((2.10, -2.35, 0), (3.10, -.75, .65)), ng_box((1.55, -2.38, 0), (2.25, -1.90, .34)), ng_box((-.84, -D-.1, 0), (-.66, -D+.1, 2.6))]
    return mb, boxes


# ---------- 3. cantiere con la barca capovolta
def ng_hull(mb, R, L, B, H, n=5):
    """Scafo capovolto a fasciame sovrapposto: z = 0 ai bordi, chiglia in alto. Lungo X."""
    bw = lambda t: B*max(0, 1-abs(t)**2.3)**.75+.03; hh = lambda t: H*(1-.30*abs(t)**3)
    def f(t, a): return Vector((L*t, bw(t)*math.cos(a)*(1 if abs(math.cos(a)) < 1 else 1), hh(t)*abs(math.sin(a))**.85+.10*abs(t)**2.5))
    N = L3(26, 14, 7)
    for side in (0, 1):
        for q in range(n):
            a0, a1 = math.pi/2*q/n, math.pi/2*(q+1)/n
            if side: a0, a1 = math.pi-a0, math.pi-a1
            col = R.choice(('#9A7A50', '#AA8A5C', '#86684A', '#B49464')); sh = R.uniform(.85, 1.1)
            for i in range(N):
                t0, t1 = -.995+1.99*i/N, -.995+1.99*(i+1)/N
                out = lambda t, a, d: f(t, a)+Vector((0, math.cos(a), math.sin(a)))*d
                P4 = [out(t0, a0, .045), out(t1, a0, .045), out(t1, a1, .006), out(t0, a1, .006)]; lo = [out(t0, a0, -.01), out(t1, a0, -.01)]
                F_ = [(0, 1, 2, 3), (4, 5, 1, 0)]; F_ = F_ if not side else [z[::-1] for z in F_]
                U = [uv(W_PAINT[1], tri_wave(t*1.4+q), v) for t, v in ((t0, .1), (t1, .1), (t1, .9), (t0, .9))]
                with tint(mb, col): mb.add(P4+lo, F_, U+U[:2], [1.05*sh, 1.05*sh, .9*sh, .9*sh, .3, .3], smooth=False)
    if C.lod < 2:
        for i in range(10):
            t = -.85+i*.19
            for a in (.32, .95, 2.2, 2.8):
                p = f(t, a)+Vector((0, math.cos(a), math.sin(a)))*.045
                with tint(mb, '#3A3432'): lathe(mb, [(.016, -.008, 1), (.012, .012, 1), (.002, .016, 1)], PLASTER, p, n=5)
    for a, r in ((math.pi/2, .055), (.02, .06), (math.pi-.02, .06)):
        P_ = [f(-.995+1.99*i/L3(18, 10, 6), a)+Vector((0, 0, .045 if a > 1 and a < 2 else .0)) for i in range(L3(19, 11, 7))]
        for p, q in zip(P_, P_[1:]): ng_log(mb, R, p, q, r, '#54402C', seg=1, ends=(0, 0), wob=.03)
    for s_ in (-1, 1): ng_log(mb, R, (s_*(L-.03), 0, .02), (s_*(L+.07), 0, hh(s_*.99)+.22), .07, '#54402C')
    for i in range(8):                                                                               # scalmi e ordinate sotto lo scafo
        t = -.7+i*.2; ng_log(mb, R, (L*t, -bw(t)*.93, .06), (L*t, bw(t)*.93, .06), .025, '#4A3828', seg=1)


def ng_trestle(mb, R, x, y, h=.68, w=.55):
    ng_log(mb, R, (x, y-w, h), (x, y+w, h), .065, '#6B4E36')
    for s_ in (-1, 1):
        for q in (-1, 1): ng_log(mb, R, (x+q*.26, y+s_*w*.95, .03), (x+q*.04, y+s_*w*.72, h-.02), .038, '#5F4630', seg=2)
        ng_log(mb, R, (x-.18, y+s_*w*.86, .28), (x+.18, y+s_*w*.86, .28), .026, '#6B4E36', seg=1)
    ng_log(mb, R, (x, y-w*.84, .30), (x, y+w*.84, .30), .026, '#6B4E36', seg=1)


def marsh_shop_boatyard(R):
    mb = MB(); W, D = 2.45, 1.75
    ng_ground(mb, R, -3.45, 3.30, -2.75, 2.15, 'stone', 80)
    for _ in range(L3(420, 120, 0)):                                                                 # trucioli e paglia sotto il tetto
        ng_chip(mb, R, (R.triangular(-2.6, 2.6), R.triangular(-2.4, 1.2, -.9), .07+R.random()*.02), R.uniform(.06, .2), R.uniform(.02, .06), R.uniform(0, 3.14), R.choice(('#C9A866', '#B08C52', '#D8BC7C', '#8E6E42')))
    for x in (-W, W):
        for y in (-D, D): ng_post(mb, R, x, y, 2.62, .11)
    ng_post(mb, R, 0, D, 2.62, .09)
    for x in (-W, W):
        ng_log(mb, R, (x, -D-.3, 2.58), (x, D+.25, 2.58), .10)
        for y, s_ in ((-D, 1), (D, -1)): ng_log(mb, R, (x, y+s_*.55, 2.55), (x, y, 1.95), .055)
    ng_log(mb, R, (-W-.2, D, 2.50), (W+.2, D, 2.50), .09)
    with put(mb, 0, 0, 0, 90): ng_thatch(mb, R, -D-.28, D+.40, W+.40, 2.52, 3.86, .05, '#98946C', (.2, .8))
    for y in (-D-.02, D+.02): ng_truss(mb, R, y, W, 2.55, 2.55, 3.72)
    # telo azzurro gettato sul tetto (falda sinistra e colmo)
    zt = lambda u, v: Vector(gable_f(-D-.28, D+.40, W+.40, 2.52, 3.86, .05, .08)(u, v))
    def ng_tarp(u, v):
        uu = lerp(.14, .74, u)+.03*math.sin(v*7); side = 1 if v <= .72 else -1
        vv = lerp(.28, 1., v/.72) if side > 0 else lerp(1., .72, (v-.72)/.28)
        p = zt(uu, vv); lift = .25+.05*math.sin(u*13+v*4)+.04*math.sin(v*23)+(.14 if abs(v-.72) < .08 else 0)
        x_, y_ = side*p.y, p.x                                                                         # dal riferimento ruotato di 90 gradi al pezzo
        return Vector((-x_, y_, p.z+lift))
    with tint(mb, '#5E7484'):
        for fl, dz in ((False, 0), (True, -.015)):
            sheet(mb, lambda u, v: ng_tarp(u, v)+Vector((0, 0, dz)), L3(20, 10, 5), L3(18, 10, 5), W_PAINT[1], lambda u, v: .80+.30*math.sin(u*13+v*4)**2+.1*math.sin(v*23), lambda u, v: (tri_wave(u*3), tri_wave(v*3)), flip=fl)
    for u in (.02, .5, .98):
        cord(mb, [ng_tarp(u, i/10)+Vector((0, 0, .02)) for i in range(11)], .02, NG_ROPE)
        p = ng_tarp(u, 0); cord(mb, [p, p+Vector((-.1, 0, -.35)), p+Vector((-.14, .02, -.62))], .016, NG_ROPE)
    # pareti: fondo di assi e mezzo fianco sinistro
    ng_planks_wall(mb, R, -W+.05, W*.35, D+.02, .05, 2.45, w=.22)
    with put(mb, -W, 0, 0, 90): ng_planks_wall(mb, R, -.45, D-.05, 0, .05, 2.45, w=.22)
    ng_wattle(mb, R, W*.35+.1, W-.12, D, .08, 1.15)
    ng_window(mb, R, -1.35, D+.09, 1.35, 180, .55, .5)
    # mensole e attrezzi sul fondo
    for z, x1 in ((1.15, .7), (1.75, .2)): ng_shelf(mb, R, -W+.2, x1, D-.18, z, .34)
    for i in range(9):
        x = -W+.4+i*.27; z = 1.175 if i % 2 else 1.775
        if x > .15 and z > 1.7: z = 1.175
        if i % 3 == 0: ng_coil(mb, x, D-.2, z+.02, .11, 4)
        elif i % 3 == 1: ng_jug(mb, R, x, D-.2, z, R.uniform(.7, 1.))
        else: ng_basket(mb, R, x, D-.2, z, .13, .17, 'eels')
    ng_log(mb, R, (-2.2, D-.09, 2.28), (.7, D-.09, 2.28), .028)
    for i, x in enumerate((-2.0, -1.75, -1.5)):                                                      # seghe lunghe appese
        ng_hang(mb, x, D-.12, 2.28, 2.20)
        with tint(mb, '#A2A8A8'): plank(mb, R, (x, D-.12, 1.80), (.10, .012, .74), bev=.002)
        ng_stick(mb, R, (x-.08, D-.13, 2.19), (x+.08, D-.13, 2.19), .03, '#6B4E36')
        if C.lod < 2:
            with tint(mb, '#8A9090'): [mb.add([Vector((x+.05, D-.125, z)), Vector((x+.085, D-.125, z-.02)), Vector((x+.05, D-.125, z-.045))], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False) for z in (1.45+k*.055 for k in range(12))]
    for x in (-.95, -.55, -.2, .35): ng_wall_coil(mb, R, x, D-.07, 1.55 if x > .2 else 2.02, .15)
    # barca capovolta sui cavalletti
    for x in (-.95, 1.05): ng_trestle(mb, R, x, -.62, .72, .66)
    with put(mb, .05, -.62, .78, 4):
        with tint(mb, '#FFF0DA'): ng_hull(mb, R, 1.98, .72, .66, 5)
    # banco da lavoro davanti a destra, sui suoi cavalletti
    for x in (1.05, 2.45): ng_trestle(mb, R, x, -D-.38, .80, .34)
    for k in range(3): ng_board(mb, R, (1.75, -D-.62+k*.24, .90), (2.0, .225, .085), R.choice(NG_WOOD), rz=R.uniform(-.012, .012))
    # sega a mano che sporge dal piano
    with tint(mb, '#AEB4B4'): mb.add([(1.35, -D-.78, .955), (2.20, -D-.62, .95), (2.18, -D-.84, .66), (1.55, -D-.84, .80)], [(0, 1, 2, 3)], [uv(IRON, .5, .5)]*4, [1.4]*4, smooth=False); mb.add([(1.55, -D-.835, .80), (2.18, -D-.835, .66), (2.20, -D-.615, .95), (1.35, -D-.775, .955)], [(0, 1, 2, 3)], [uv(IRON, .5, .5)]*4, [1.3]*4, smooth=False)
    with tint(mb, '#9AA0A0'):
        for i in range(L3(14, 7, 0)):
            a = Vector((2.18, -D-.84, .66)).lerp(Vector((1.55, -D-.84, .80)), i/14); b = a+Vector((-.045, 0, .01)); mb.add([a, a+Vector((-.02, 0, -.04)), b], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False)
    cord(mb, [Vector((2.26+.09*math.cos(a), -D-.66, .93+.07*math.sin(a))) for a in (2*math.pi*j/10 for j in range(11))], .03, '#8A5A34')
    with put(mb, 1.05, -D-.45, .945, 30): ng_log(mb, R, (-.14, 0, .08), (.14, 0, .08), .085, '#6B4E36'); ng_stick(mb, R, (0, 0, .06), (.0, -.36, .03), .026, '#94734C')
    with put(mb, 2.42, -D-.22, .945, -12):                                                           # cassetta degli attrezzi col manico
        ng_board(mb, R, (0, 0, .03), (.52, .26, .05), '#8A5A34')
        for s_ in (-1, 1): ng_board(mb, R, (0, s_*.12, .13), (.52, .03, .17), '#94643A'); ng_board(mb, R, (s_*.25, 0, .22), (.04, .22, .36), '#8A5A34')
        ng_stick(mb, R, (-.25, 0, .38), (.25, 0, .38), .03, '#6B4E36')
        for i in range(4): ng_stick(mb, R, (-.16+i*.10, .02, .08), (-.2+i*.13, .0, .34), .016, R.choice(('#8A9090', '#6B4E36')))
    iron_lantern(mb, R, 1.55, -D-.25, .945, .85); ng_jug(mb, R, 1.86, -D-.2, .945, .7); ng_coil(mb, 2.05, -D-.38, .96, .09, 3)
    for i in range(5): ng_board(mb, R, (.95+i*.09, -D-.72+R.uniform(-.05, .05), .955), (.02, .2, .02), R.choice(('#55524F', '#8A9090', '#94734C')), rz=R.uniform(-.8, .8))
    ng_stool(mb, R, 2.15, -D-.92, .48, .19)
    # lanterna, zucca, reti e corde appese davanti
    ng_log(mb, R, (-W, -D-.14, 2.28), (W, -D-.14, 2.28), .05)
    lantern(mb, R, .95, -D-.14, 2.14); cord(mb, [Vector((.95, -D-.14, 2.30)), Vector((.95, -D-.14, 2.28))], .01)
    ng_gourd(mb, R, -2.22, -D-.16, 2.28); ng_wall_coil(mb, R, -1.95, -D-.19, 2.04, .18); ng_wall_coil(mb, R, W+.02, -D-.16, 1.82, .24); ng_wall_coil(mb, R, -W, -D-.14, 1.9, .2)
    web(mb, R, lambda u, v: Vector((lerp(1.62, 2.40, u)+.04*math.sin(v*5), -D-.16-.12*math.sin(u*math.pi)*v, 2.26-v*(.30+.62*math.sin(math.pi*u)))), 10, 9, '#B8A276', .007, floats=0)
    for i, x in enumerate((1.22, 1.38)): ng_hang(mb, x, -D-.14, 2.28, 2.10); ng_knife(mb, R, x, -D-.14, 2.10, .34)
    # remi
    for p, q in (((1.62, -D+.05, 2.30), (2.28, -.75, .08)), ((-1.05, -D-.72, .08), (-.72, -D-.10, 1.75))):
        ng_stick(mb, R, p, q, .032, '#8A6A46'); e = Vector(q if q[2] < p[2] else p); o = Vector(p if q[2] < p[2] else q); d = (o-e).normalized()
        with tint(mb, '#94734C'): plank(mb, R, e+d*.26, (.17, .035, .52), Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4())
    # assi accatastate, assi appoggiate, nasse, botti, corde
    for k in range(4):
        for i in range(3-k//2): ng_board(mb, R, (-2.45+i*.22+k*.03, -D-.42+R.uniform(-.07, .07), .11+k*.065), (.20, 1.45, .055), R.choice(NG_WOOD), rz=-.95+R.uniform(-.02, .02))
    for i in range(5):
        y = -.52-i*.17; ng_board(mb, R, (-W-.30+R.uniform(-.03, .03), y, 1.06), (.05, .16, 2.05-i*.08), R.choice(NG_WOOD), ry=.24)
    ng_creel(mb, R, -3.0, -1.2, .06, .34, .80); ng_stick(mb, R, (-3.0, -1.2, .7), (-2.98, -1.16, 1.55), .022, '#6B4E36')
    ng_creel(mb, R, -2.05, .15, .06, .30, .72); ng_creel(mb, R, -1.75, .95, .06, .28, .62); ng_creel(mb, R, -2.95, .65, .06, .26, .55)
    with put(mb, -.25, -D-.68, .06): barrel(mb, R, .30, .72, col='#8A6440')
    with put(mb, -.80, -D-.72, .06): barrel(mb, R, .18, .36)
    ng_coil(mb, -1.35, -D-.82, .08, .28, 3); ng_coil(mb, .40, -D-.80, .08, .30, 3)
    with put(mb, -1.55, 1.1, .06): barrel(mb, R, .24, .55)
    for i in range(7): ng_stick(mb, R, (-1.55+R.uniform(-.08, .08), 1.1+R.uniform(-.08, .08), .5), (-1.55+R.uniform(-.2, .2), 1.1+R.uniform(-.2, .2), R.uniform(.85, 1.2)), .024, R.choice(NG_WOOD))
    reeds(mb, R, [(-3.4, 1.7), (-3.35, -2.3), (3.2, 1.2), (3.15, -2.4), (.8, 2.2)], .8)
    boxes = [ng_box((-3.45, -2.75, -.3), (3.30, 2.15, .05)), ng_box((-W, D-.35, 0), (W*.35, D+.1, 2.45)), ng_box((W*.35, D-.08, 0), (W, D+.08, 1.15)), ng_box((-W-.45, -1.35, 0), (-W+.08, D, 2.2)),
             ng_box((-1.95, -1.35, 0), (2.05, .10, 1.50)), ng_box((.72, -D-.76, 0), (2.76, -D-.02, .95)), ng_box((-.58, -D-1.0, 0), (.08, -D-.36, .80)), ng_box((-3.35, -1.55, 0), (-2.65, -.85, .9)),
             ]+[ng_box((x-.12, -D-.12, 0), (x+.12, -D+.12, 2.6)) for x in (-W, W)]+[ng_box((W-.12, D-.12, 0), (W+.12, D+.12, 2.6))]
    return mb, boxes


# ---------- 4. candele
def marsh_shop_candles(R):
    mb = MB(); W, D = 1.75, 1.30
    ng_ground(mb, R, -2.45, 3.30, -2.55, 1.75, 'slate', 40)
    worn(mb, R, (-1.25, -2.62, .02), (1.1, .34, .14), col=R.choice(NG_SLATE))
    for x in (-W, W):
        for y in (-D, D): ng_post(mb, R, x, y, 2.55, .095, False)
    ng_post(mb, R, -.78, -D, 2.55, .08)
    for x in (-W, W): ng_log(mb, R, (x, -D-.3, 2.52), (x, D+.2, 2.52), .085)
    ng_log(mb, R, (-W-.2, D, 2.45), (W+.2, D, 2.45), .08)
    for x, s_ in ((-W, 1), (W, -1), (-.78, 1)): ng_log(mb, R, (x, -D, 2.0), (x+s_*.45, -D, 2.45), .05)
    # tetto di ardesia a timpano sul fronte, colmo lungo Y
    zE, zR, yh = 2.36, 3.72, W+.48
    with put(mb, 0, 0, 0, 90):
        with tint(mb, '#FFFFFF'): gable_roof(mb, R, -D-.48, D+.38, yh, zE, zR, 'slate', '#566074', ridge=False, T=.13)
        for sg in (-1, 1):                                                                           # tavole di bordo e travetti sporgenti
            for x in (-D-.52, D+.42): ng_log(mb, R, (x, sg*(yh+.04), zE-.08), (x, 0, zR-.05), .06, '#54402C')
            for x in (-D-.3, -D*.35, D*.35, D+.2): ng_log(mb, R, (x, sg*(yh+.14), zE-.17), (x, sg*yh*.6, zE+(zR-zE)*.4-.14), .045, '#4A3828', seg=1)
    ng_log(mb, R, (0, -D-.55, zR+.04), (0, D+.45, zR+.04), .09, '#54402C')
    for y in (-D-.44, -D+.55, -.05, D*.55):
        moss(mb, R, (R.uniform(-.1, .1), y, zR+.12), R.uniform(.12, .24), R.choice(SMUSCHIO), .35)
    for _ in range(L3(16, 8, 3)):
        sg = R.choice((-1, 1)); v = R.random()**2*.55; moss(mb, R, (sg*yh*(1-v), R.uniform(-D-.4, D+.3), lerp(zE, zR, v)+.05), R.uniform(.07, .16), R.choice(SMUSCHIO), .22)
    for sg in (-1, 1):                                                                               # toppa di paglia sul colmo
        with tint(mb, '#A99A6C', False): sheet(mb, lambda u, v, sg=sg: Vector((sg*lerp(.62, -.02, v), lerp(-D-.42, -D+.45, u), lerp(zE, zR, 1-.62*(1-v)/yh*1.6)+.13+.02*math.sin(u*17))), L3(10, 6, 3), 2, THATCH, lambda u, v: .9+.2*math.sin(u*23)**2, lambda u, v: (tri_wave(u*2), .5+.4*v), flip=sg < 0)
        for i in range(L3(40, 16, 6)):
            y = R.uniform(-D-.44, -D+.47); z = lerp(zE, zR, 1-.62/yh*1.6)+.13
            ng_stick(mb, R, (sg*.42, y, z+.12), (sg*R.uniform(.62, .76), y+R.uniform(-.04, .04), z-.04), .014, R.choice(NG_STRAW))
    for y in (-D+.02, D-.02): ng_truss(mb, R, y, W, 2.48, 2.45, 3.62, '#5F4630')
    # pareti di intonaco a telaio
    for x, y, rz, w, col in ((-W, D, 0, 2*W, '#A88A62'), (W, D+.07, 180, 2*W, '#A88A62'), (-W-.05, D, -90, 2*D, '#B49668'), (-W+.02, -D, 90, 2*D, '#8C7050'), (W+.05, -D, 90, 2*D, '#B49668'), (W-.02, D, -90, 2*D, '#8C7050')):
        with put(mb, x, y, 0, rz):
            with tint(mb, col): plaster_wall(mb, R, w, 2.42, .05, foot=.65)
    for x in (-W-.09, W+.09):
        for z in (.75, 2.38): ng_log(mb, R, (x, -D, z), (x, D, z), .055)
        for y in (-.45, .45): ng_log(mb, R, (x, y, .05), (x, y, 2.4), .05)
        ng_log(mb, R, (x, -.42, .8), (x, .42, 2.3), .04)
    for z in (.75, 2.38): ng_log(mb, R, (-W, D+.11, z), (W, D+.11, z), .055)
    ng_window(mb, R, .5, D+.12, 1.3, 180, .55, .55)
    # fondamenta di pietra
    for i in range(8): worn(mb, R, (lerp(-W, W, (i+.5)/8), D+.11, .34), (.42, .16, .3), col=R.choice(NG_SLATE))
    # scaffali con candele e panetti di cera
    for x0, x1 in ((-1.68, -.72), (-.52, .80)):
        for z in (.62, 1.22, 1.78):
            ng_shelf(mb, R, x0, x1, D-.2, z, .32)
    for x in (-1.70, -.62, .84): ng_log(mb, R, (x, D-.34, 0), (x, D-.34, 2.1), .045)
    ng_candles(mb, R, -1.62, -.80, D-.22, 1.805, 8, .07, (.14, .28)); ng_candles(mb, R, -.45, .72, D-.22, 1.805, 10, .07, (.10, .26))
    ng_candles(mb, R, -.40, .70, D-.22, 1.245, 9, .07, (.14, .30))
    ng_basket(mb, R, -1.40, D-.22, 1.25, .2, .16, 'skeins'); ng_mat_stack(mb, R, -.95, D-.22, 1.25, .34, .26, 4)
    ng_basket(mb, R, -1.32, D-.22, .645, .22, .24); ng_basket(mb, R, -.90, D-.22, .645, .16, .18, 'skeins')
    for i in range(12):
        x = -.38+(i % 6)*.21; ng_board(mb, R, (x, D-.22, .685+(i//6)*.085), (.17, .2, .08), R.choice(('#D9A83E', '#C9962E', '#E3BC56')), rz=R.uniform(-.12, .12))
    ng_basket(mb, R, -1.25, D-.45, .06, .28, .34); ng_jug(mb, R, -.55, D-.45, .06, 1.5)
    # banco e candele accese
    ng_counter(mb, R, -.95, W-.12, -D-.04, .70, .98)
    ng_candles(mb, R, -.72, .12, -D+.02, .98, 9, .15, (.12, .40)); ng_candles(mb, R, -.60, -.05, -D+.14, .98, 4, .04, (.36, .50))
    ng_candles(mb, R, .92, 1.50, -D+.12, .98, 8, .12, (.16, .44))
    iron_lantern(mb, R, -.86, -D-.22, .98, .95)
    for i in range(10):
        ng_board(mb, R, (.95+(i % 4)*.14+R.uniform(-.02, .02), -D-.22+(i//4)*.0+R.uniform(-.03, .03), 1.02+(i//4)*.08), (.12, .14, .075), R.choice(('#D9A83E', '#C9962E', '#E3BC56')), rz=R.uniform(-.3, .3))
    for x, y in ((.40, -D-.2), (.58, -D-.08)): ng_coil(mb, x, y, .995, .09, 2)
    for x, c_ in ((.30, '#4E6A4A'), (.46, '#566070'), (.66, '#6E5232'), (.80, '#4E6A4A')):
        with tint(mb, c_): lathe(mb, [(.004, 0, .5), (.055, .004, .8), (.062, .15, 1.1), (.022, .20, 1.), (.022, .27, 1.1), (.004, .27, .6)], PLASTER, c=(x, -D+.2, .98), n=L3(10, 7, 5))
    # forbici, mazzi di stoppini, lanterna sotto il colmo
    ng_log(mb, R, (-.7, -D+.14, 2.30), (W, -D+.14, 2.30), .04)
    for x in (.18, 1.45): ng_scissors(mb, R, x, -D+.12, 2.08)
    for x in (.55, .82, 1.08): ng_bunch(mb, R, x, -D+.12, 2.30)
    for i, x in enumerate((-.50, -.28)):
        ng_hang(mb, x, -D+.14, 2.30, 2.20)
        for k in range(L3(8, 5, 3)): cord(mb, [Vector((x, -D+.14, 2.20)), Vector((x-.07+k*.02, -D+.13, 1.86-.05*(k % 3)))], .007, '#D8CCA6')
    ng_hang(mb, .0, -D-.14, 2.72, 2.48); lantern(mb, R, 0, -D-.14, 2.62)
    # candele in fila davanti al palo e sull'angolo
    ng_shelf(mb, R, -1.68, -.92, -D+.45, 1.28, .26); ng_candles(mb, R, -1.64, -.96, -D+.45, 1.30, 7, .06, (.10, .24))
    ng_shelf(mb, R, -1.68, -.92, -D+.45, .70, .26); ng_basket(mb, R, -1.45, -D+.45, .725, .15, .18); ng_jug(mb, R, -1.10, -D+.45, .725, .9)
    for x in (-1.70, -.90): ng_log(mb, R, (x, -D+.55, 0), (x, -D+.55, 1.32), .035)
    # telo sul fianco sinistro
    for x in (-W-.17,):
        ng_cloth_sheet(mb, R, lambda u, v: Vector((x-.07*math.sin(u*14)*v-.03, lerp(-D+.05, -.45, u)+.10*(u-.5)*-v, 2.22-v*(1.05+.30*math.sin(u*4.4))-.10*math.sin(math.pi*u)*(1-v))), 10, 7, '#A8946C')
    for y in (-D+.05, -.45): ng_hang(mb, -W-.18, y, 2.22, 2.40, .012)
    # rastrelliera a cavalletto con le candele a bagno
    xa, xb = 1.98, 3.10
    for x in (xa, xb):
        ng_log(mb, R, (x, -D-.28, .05), (x, -D+.02, 2.10), .045, '#6B4E36'); ng_log(mb, R, (x, -D+.62, .05), (x, -D-.02, 2.02), .045, '#6B4E36')
        ng_log(mb, R, (x, -D-.20, .55), (x, -D+.45, .55), .03, '#5F4630', seg=1); wrap(mb, x, -D, 1.94, .065, 3, NG_ROPE)
    ng_log(mb, R, (xa-.12, -D+.0, 2.02), (xb+.12, -D+.0, 2.02), .038)
    for z in (1.52, 1.00):
        yy = -D-.02-(2.02-z)*.14; ng_log(mb, R, (xa-.1, yy, z), (xb+.1, yy, z), .032)
    for row, (z, y, hh) in enumerate(((2.02, -D, .30), (1.52, -D-.09, .32), (1.00, -D-.16, .28))):
        for i in range(8 if row < 2 else 4):
            x = xa+.11+i*.13+R.uniform(-.015, .015); h = hh*R.uniform(.8, 1.1)
            ng_hang(mb, x, y-.04, z, z-.09, .006)
            with tint(mb, R.choice(NG_WAX)): lathe(mb, [(.004, 0, .7), (.024, .02, .9), (.038, h*.25, 1.05), (.030, h*.75, 1.), (.014, h, 1.1), (.004, h+.01, 1.)], PLASTER, c=(x, y-.04, z-.08-h), n=L3(9, 6, 4))
    # calderone della cera sulle braci
    cx, cy = 2.55, -D-.52
    for i in range(9):
        a = 6.283*i/9
        with tint(mb, R.choice(NG_SLATE)): boulder(mb, R, (cx+.40*math.cos(a), cy+.40*math.sin(a), -.02), (.2, .18, .16), rough=.12)
    embers(mb, R, cx, cy, .08, .55, .55, 16, .22)
    with tint(mb, '#38322E'): lathe(mb, [(.004, 0, .5), (.18, .02, .7), (.33, .17, .95), (.34, .30, 1.15), (.27, .42, 1.), (.31, .47, 1.3), (.26, .48, .6), (.004, .42, .4)], IRON, c=(cx, cy, .22), n=L3(20, 12, 8))
    with tint(mb, '#EBC45A'): lathe(mb, [(.27, 0, .9), (.14, .01, 1.15), (.004, .016, 1.25)], PLASTER, c=(cx, cy, .665), n=L3(18, 11, 7))
    ring_cord(mb, cx, cy, .52, .345, .014, '#4A4446')
    for a in (-.4, 2.3, 4.2): log_iron(mb, R, (cx+.36*math.cos(a), cy+.36*math.sin(a), .05), (cx+.24*math.cos(a), cy+.24*math.sin(a), .40))
    ng_jug(mb, R, 3.02, -D-.86, .06, .6, '#3E3834')
    # davanti: cassa di candele, botticella di cera, sgabello col panno, orci
    with put(mb, .05, -D-.80, .06, 4):
        for z in (.09, .26):
            for s_ in (-1, 1): ng_board(mb, R, (0, s_*.22, z), (.78, .04, .15), '#7A5A3C'); ng_board(mb, R, (s_*.38, 0, z), (.04, .42, .15), '#6B4E36')
        ng_board(mb, R, (0, -.245, .175), (.82, .02, .05), '#4A3828', ry=.36); ng_board(mb, R, (0, 0, .25), (.74, .40, .03), '#54402C')
        ng_candles(mb, R, -.32, .32, 0, .265, 11, .13, (.14, .32))
    with put(mb, .88, -D-.72, .06): barrel(mb, R, .23, .50, '#E0B850')
    ng_stool(mb, R, 1.50, -D-.66, .50, .19, '#C4B08C')
    for x, y, s in ((-2.15, -D-.55, 1.35), (-1.78, -D-.68, 1.15), (-.98, -D-.98, 1.25)): ng_jug(mb, R, x, y, .06, s, R.choice(('#8A4E36', '#9C5C3E')))
    for x, y in ((-2.25, -.9), (-2.2, .9), (-2.0, -1.85)): ng_blades(mb, R, (x, y, .06), 34, .62, .35, '#A88E48')
    reeds(mb, R, [(-2.4, 1.5), (3.25, .9), (1.2, 1.9)], .8)
    boxes = [ng_box((-2.45, -2.55, -.3), (3.30, 1.75, .05)), ng_box((-W-.1, -D, 0), (-W+.1, D, 2.45)), ng_box((-W, D-.42, 0), (W, D+.12, 2.45)), ng_box((W-.08, -D, 0), (W+.1, D, 2.45)),
             ng_box((-1.02, -D-.42, 0), (W, -D+.32, 1.02)), ng_box((-1.75, -D+.3, 0), (-.95, -D+.6, 1.3)), ng_box((1.90, -D-.32, 0), (3.18, -D+.66, 2.05)),
             ng_box((2.14, -D-.95, 0), (2.96, -D-.10, .72)), ng_box((-.36, -D-1.06, 0), (.46, -D-.54, .40)), ng_box((.62, -D-.98, 0), (1.14, -D-.46, .56))]
    return mb, boxes


DET_NEGOZI = {f.__name__: f for f in (marsh_shop_fish, marsh_shop_weaver, marsh_shop_boatyard, marsh_shop_candles)}
