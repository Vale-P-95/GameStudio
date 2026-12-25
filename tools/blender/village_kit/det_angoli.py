"""Tavole di dettaglio di Stillmere: angoli di scena (tavola 3).
Approdo sotto la casa su palafitte, edicola-lanterna sul cumulo di ciottoli, riparo di stuoie per il taglio delle canne.
Quota 0 = suolo o pelo dell'acqua, fronte verso -Y. Il campanile (quarto riquadro) e la barca stanno in altri moduli."""

AN_WOOD, AN_DARK, AN_GREY, AN_MOSSW = '#8A6A46', '#5F4630', '#7E6A54', '#6E6A44'
AN_REED = ('#A8904E', '#B9A05A', '#96803F', '#C4AC66', '#857038', '#A08A50')
AN_STONE = ('#8C8F82', '#7E8274', '#9A9A8A', '#72766C', '#A39C86')
AN_NET = '#B8A882'


def an_log(mb, R, a, b, r, r1=None, col=AN_WOOD, wob=.09, seg=None, ends=(1, 1)):
    with tint(mb, col): log(mb, R, a, b, r, r1 or r*.93, wob=wob, seg=seg, ends=ends)


def an_board(mb, R, c, size, col=AN_WOOD, rz=0., rx=0., ry=0., long=0):
    with tint(mb, col): plank(mb, R, c, size, tilt3(rx, ry, rz), long=long)


def an_obox(cx, cy, z0, z1, w, d, deg=0.):
    """Scatola di collisione girata sul posto."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    vs = [(cx+x*c-y*s, cy+x*s+y*c, z) for x in (-w/2, w/2) for y in (-d/2, d/2) for z in (z0, z1)]
    return ('mesh', vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


def an_ring(mb, c, axis, r, th=.018, col=ROPE):
    """Giro di corda attorno a un asse qualsiasi."""
    ax = Vector(axis).normalized(); s_ = ax.orthogonal().normalized(); t = ax.cross(s_); n = L3(14, 9, 6); c = Vector(c)
    cord(mb, [c+(s_*math.cos(6.2832*i/n)+t*math.sin(6.2832*i/n))*r for i in range(n+1)], th, col)


def an_stick(mb, R, a, b, r0, r1, col, cap=(0, 1)):
    """Stelo sottile a cinque facce (tre da lontano): canne, paglia, schegge. Costa un quinto di un tronco."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); n = L3(5, 3, 3); u0 = R.uniform(0, .5); L = (b-a).length; k = R.uniform(.86, 1.05)
    with tint(mb, col):
        r = R.choice(WOODS)
        vs = [p+(s_*math.cos(6.2832*i/n)+t*math.sin(6.2832*i/n))*q for p, q in ((a, r0), (b, r1)) for i in range(n)]
        F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        if cap[0]: F.append(tuple(range(n))[::-1])
        if cap[1]: F.append(tuple(range(n, 2*n)))
        mb.add(vs, F, [uv(r, u0+(j//n)*min(.5, L/2.2), .1+.8*(j % n)/n) for j in range(2*n)], [k*(.82 if j % n > n//2 else 1.) for j in range(2*n)])


def an_pebble(mb, R, x, y, z, sx, sy, sz, col):
    """Sassolino basso: pochi spicchi irregolari."""
    with put(mb, x, y, z, R.uniform(0, 180)), tint(mb, col):
        n = L3(8, 6, 4); j = [R.uniform(.78, 1.12) for _ in range(n)]
        vs = [Vector((math.cos(6.2832*i/n)*sx*q*j[i]/2, math.sin(6.2832*i/n)*sy*q*j[i]/2, sz*h)) for q, h in ((1., 0), (.92, .62), (.52, .98)) for i in range(n)]+[Vector((0, 0, sz*1.05))]
        F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(2) for i in range(n)]+[(2*n+i, 2*n+(i+1) % n, 3*n) for i in range(n)]
        r = R.choice(STONES); mb.add(vs, F, [uv(r, .5+v.x/sx*.8, .5+v.y/sy*.8) for v in vs], [.55]*n+[.95]*n+[1.05]*n+[1.1])


def an_bundle(mb, R, a, b, r, n=46, flare=1.0, ties=(.3, .7)):
    """Fascio di canne tagliate legato con due giri di corda; flare allarga i capi."""
    a, b = Vector(a), Vector(b); ax = b-a; u = ax.normalized(); s_ = u.orthogonal().normalized(); t = u.cross(s_); k = L3(n, n//2, n//5); w = (.017, .024, .045)[C.lod]
    for i in range(k):
        q = math.sqrt((i+.5)/k); h = i*2.39996; o = (s_*math.cos(h)+t*math.sin(h))*q*r
        e0, e1 = R.uniform(-.06, .05), R.uniform(-.05, .07); col = R.choice(AN_REED)
        mid = a+ax*.5+o*.80
        for p0, p1 in ((a+o*flare+u*e0, mid), (mid, b+o*flare+u*e1)):
            an_stick(mb, R, p0, p1, w, w*.9, col, (int(p0 != mid), int(p1 != mid)))
    for f in ties:
        sq = .80+(flare-.80)*abs(f-.5)*2
        for d in (-.022, .022): an_ring(mb, a+ax*f+u*d, u, r*sq+.010, .016, '#8A6A40')


def an_sheaf(mb, R, x, y, h=1.05, r=.17, lean=0., az=0.):
    """Covone di canne in piedi: piede largo, vita legata, cima aperta."""
    base = Vector((x, y, -.02)); d = Vector((math.cos(az), math.sin(az), 0))*lean; k = L3(80, 32, 10); w = (.014, .022, .040)[C.lod]
    for i in range(k):
        q = math.sqrt((i+.5)/k); a = i*2.39996; c, s = math.cos(a), math.sin(a); col = R.choice(AN_REED)
        foot = base+Vector((c*q*r*1.45, s*q*r*1.45, 0)); waist = base+d*.55+Vector((c*q*r*.55, s*q*r*.55, h*.55)); top = base+d+Vector((c*q*r*1.5, s*q*r*1.5, h*R.uniform(.88, 1.14)))
        an_stick(mb, R, foot, waist, w*1.1, w, col, (0, 0)); an_stick(mb, R, waist, top, w, w*.6, col)
    for dz in (-.025, .025): ring_cord(mb, x+d.x*.55, y+d.y*.55, h*.55+dz, r*.58+.008, .018, '#8A6A40')


def an_pads(mb, R, pts, flowers_=0):
    """Ninfee a pelo d'acqua con lo spacco."""
    n = L3(12, 8, 6); o = getattr(mb, 't', None); mb.t = None
    for i, (x, y) in enumerate(pts):
        r = R.uniform(.09, .19); a0 = R.uniform(0, 6.28); c = hx(R.choice(('#5E8048', '#6F8E4C', '#4E7244', '#8A9A52'))); z = .016+.004*(i % 3)
        vs = [Vector((x, y, z))]+[Vector((x+r*math.cos(a0+.25+5.75*k/n), y+r*math.sin(a0+.25+5.75*k/n), z+.012)) for k in range(n+1)]
        mb.add(vs, [(0, 1+k, 2+k) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [tuple(q*1.15 for q in c)]+[c]*(n+1), mat=2, smooth=False)
        if i < flowers_:
            for k in range(8):
                a = 6.2832*k/8; lam(mb, Vector((x, y, z+.02)), Vector((math.cos(a), math.sin(a), .9)), .085, .022, hx('#E8E0C4'))
    mb.t = o


def an_cattails(mb, R, pts, h=1.5):
    """Tife: stelo, pannocchia bruna e foglie lunghe."""
    for x, y in pts:
        for _ in range(L3(5, 3, 1)):
            px, py = x+R.gauss(0, .14), y+R.gauss(0, .14); hh = h*R.uniform(.7, 1.1); lx, ly = R.gauss(0, .08), R.gauss(0, .08)
            top = Vector((px+lx, py+ly, hh))
            an_stick(mb, R, (px, py, -.15), top, .011, .007, '#7C8A46', (0, 0))
            with tint(mb, '#6A4428'): log(mb, R, top, top+Vector((lx*.12, ly*.12, .20)), .028, .026, wob=.03, seg=1)
            if C.lod < 2: log(mb, R, top+Vector((lx*.12, ly*.12, .20)), top+Vector((lx*.18, ly*.18, .29)), .006, .003, wob=.02, seg=1, ends=(0, 0))


def an_litter(mb, R, x, y, rx, ry, k):
    """Foglie secche, schegge e steli sul terreno."""
    for _ in range(L3(k, k//2, k//6)):
        px, py = x+R.uniform(-rx, rx), y+R.uniform(-ry, ry); a = R.uniform(0, 6.28); L = R.uniform(.07, .26)
        an_stick(mb, R, (px, py, .012), (px+L*math.cos(a), py+L*math.sin(a), .018), .012, .008, R.choice(AN_REED+('#8A5A30', '#6E5A34')))


def an_hook(mb, R, x, y, z0, z1):
    """Gancio di ferro in fondo a una corda."""
    cord(mb, [Vector((x, y, z1)), Vector((x+.01, y, (z0+z1)/2)), Vector((x, y, z0+.16))], .018)
    wrap(mb, x, y, z0+.19, .026, 3)
    pts = [(x, y, z0+.18), (x, y, z0+.02), (x+.02, y, z0-.05), (x+.08, y, z0-.07), (x+.13, y, z0-.02), (x+.12, y, z0+.06)]
    with tint(mb, '#3E3A36'): limb(mb, R, pts, lambda t: lerp(.024, .008, t), '#3E3A36', 6, .08, .03, 0, 1)


def an_float(mb, x, y, z, s=1., col='#A8743C'):
    with tint(mb, col): lathe(mb, [(.004, 0, .6), (.06*s, .015*s, .9), (.075*s, .09*s, 1.0), (.06*s, .17*s, 1.05), (.004, .185*s, .8)], PLASTER, c=(x, y, z), n=L3(10, 7, 5))
    ring_cord(mb, x, y, z+.09*s, .078*s, .009, '#6A4A34')


def an_hank(mb, R, x, y, z, r=.19, k=5):
    """Matassa di corda appesa a un piolo, rivolta verso -Y."""
    n = L3(18, 11, 7)
    for i in range(L3(k, 3, 1)):
        rr = r*R.uniform(.82, 1.05); dy = -.012*i; dx = R.uniform(-.025, .025)
        cord(mb, [Vector((x+dx+math.cos(a)*rr*.72, y+dy, z-rr+math.sin(a)*rr)) for a in (6.2832*j/n for j in range(n+1))], .022, R.choice((ROPE, '#B8955C', '#A88A58')))
    an_ring(mb, (x, y-.03, z-.03), (0, 0, 1), .045, .020, '#8A6A40')
    an_log(mb, R, (x, y+.14, z+.01), (x, y-.08, z+.03), .022, col=AN_DARK, seg=1)


def an_net(mb, R, x0, x1, y, z, drop, nu, nv, seed=0., floats=True, pinch=.5):
    """Rete appesa a festoni: pende a sacco, raccolta verso il basso."""
    mid = (x0+x1)/2+(x1-x0)*.08*math.sin(seed)
    def f(u, v):
        top = z-.10*math.sin(math.pi*u)*(1-v)-.04*abs(math.sin(3*math.pi*u))*(1-v)
        x = lerp(lerp(x0, x1, u), mid, v**1.5*pinch)
        d = drop*v*(.55+.45*math.sin(math.pi*u)**.7)*(1+.06*math.sin(9*u+seed))
        return Vector((x+.025*math.sin(11*v+seed+u*5), y+.11*math.sin(u*15+seed)*v*(1.15-v)-.05*math.sin(math.pi*v), top-d))
    web(mb, R, f, nu, nv, AN_NET, .006, floats=0)
    cord(mb, [f(i/16, 0) for i in range(17)], .018)
    cord(mb, [f(i/16, 1) for i in range(17)], .014, '#96805A')
    for u in (0., .5, 1.):
        p = f(u, 0); wrap(mb, p.x, p.y, p.z, .06, 2)
    if floats and C.lod < 2:
        for i, u in enumerate((.12, .38, .66, .9)):
            p = f(u, 1); cord(mb, [p, p-Vector((0, 0, .06))], .008); an_float(mb, p.x, p.y, p.z-.19, .75, ('#A8743C', '#8A5A30')[i % 2])


def an_crate(mb, R, x, y, z, w, d, h, rz=0.):
    """Cassa di assi con montanti agli angoli e croce sul fronte."""
    with put(mb, x, y, z, rz):
        for i in range(3):
            zz = h*(i+.5)/3
            for sg in (-1, 1):
                an_board(mb, R, (0, sg*d/2, zz), (w, .035, h/3-.018), R.choice((AN_WOOD, '#7C5E3E')))
                an_board(mb, R, (sg*w/2, 0, zz), (.035, d-.04, h/3-.018), R.choice((AN_WOOD, '#7C5E3E')), long=1)
        for sx in (-1, 1):
            for sy in (-1, 1): an_board(mb, R, (sx*w/2, sy*d/2, h/2), (.07, .07, h+.03), AN_DARK, long=2)
        for i in range(4): an_board(mb, R, (0, -d/2+d*(i+.5)/4, h+.012), (w+.04, d/4-.014, .03), R.choice((AN_WOOD, '#96764F')))
        an_board(mb, R, (0, -d/2-.028, h/2), (math.hypot(w, h)*.86, .022, .055), AN_DARK, ry=math.atan2(h, w))


def an_post(mb, R, x, y, h, r=.17, plinth=True):
    """Montante muschiato della casa, sul suo dado di pietra, con legature e collare."""
    an_log(mb, R, (x, y, -.6), (x+R.uniform(-.02, .02), y, h), r, r*.90, AN_MOSSW, wob=.10, seg=6)
    wrap(mb, x, y, h-.18, r*1.0, 2, '#9A7C50')
    if plinth:
        with tint(mb, R.choice(AN_STONE)):
            lathe(mb, [(.004, -.25, .5), (r*1.75, -.22, .6), (r*1.70, .14, .95), (r*1.45, .24, 1.1), (r*1.05, .26, .7)], STONES[2], c=(x, y, 0), n=L3(16, 9, 6), wob=.07, seed=int(x*7) % 9)
        for i in range(L3(5, 2, 0)):
            a = R.uniform(0, 6.28); moss(mb, R, (x+math.cos(a)*r*1.4, y+math.sin(a)*r*1.4, .23), R.uniform(.05, .09), None, .35, .08, .5)
    for i in range(L3(4, 2, 0)):
        a = R.uniform(-2.6, -.5); moss(mb, R, (x+math.cos(a)*r*.96, y+math.sin(a)*r*.96, R.uniform(.3, 1.3)), R.uniform(.035, .07), None, .25, .10, .4)


def an_reedwall(mb, R, L, z0, h, step=.048, rails=(.12, .5, .86), r=.020, ragged=.07, back=True):
    """Stuoia di canne verticali sul piano XZ (da x = 0 a L), con le traverse legate davanti."""
    st = step*L3(1, 1.9, 4.5); n = max(2, int(L/st))
    for i in range(n+1):
        x = L*i/n; zz = z0+h+R.uniform(-ragged, ragged)
        an_stick(mb, R, (x, R.uniform(-.008, .008), z0+R.uniform(-.02, .05)), (x+R.uniform(-.012, .012), R.uniform(-.008, .008), zz), r*L3(1, 1.7, 3.6), r*.85*L3(1, 1.7, 3.6), R.choice(AN_REED))
    if back:
        with tint(mb, '#7E6A38'):
            quad(mb, [(0, .012, z0+.03), (L, .012, z0+.03), (L, .012, z0+h-ragged), (0, .012, z0+h-ragged)], THATCH, .85)
            quad(mb, [(L, .022, z0+.03), (0, .022, z0+.03), (0, .022, z0+h-ragged), (L, .022, z0+h-ragged)], THATCH, .75)
    for f in rails:
        z = z0+h*f
        for y in (-.038, .038): an_log(mb, R, (-.04, y, z+R.uniform(-.015, .015)), (L+.04, y, z+R.uniform(-.015, .015)), .022, col='#8A744A', wob=.12, seg=max(2, int(L/.5)))
        if C.lod == 0:
            for i in range(int(L/.30)+1):
                x = .06+i*.30; cord(mb, [Vector((x-.02, -.058, z-.04)), Vector((x+.02, -.062, z+.04))], .012, '#6A5230')


def an_stonepile(mb, R, rad, z, k, s):
    for i in range(k):
        a = 6.2832*i/k+R.uniform(-.15, .15); col = R.choice(AN_STONE)
        with tint(mb, col): boulder(mb, R, (rad*math.cos(a), rad*math.sin(a), z+R.uniform(-.02, .02)), (s*R.uniform(.9, 1.3), s*R.uniform(.9, 1.2), s*R.uniform(.68, .85)), .10)


def marsh_corner_understilt(R):
    """Approdo sotto la casa su palafitte: montanti muschiati, pedana con casse, scala, reti, lanterne e ganci (tav. 3, riquadro 1)."""
    mb = MB(); H = 3.05; F = .55; boxes = []
    front = (-3.55, -1.90, .15, 2.90); back = (-3.80, -2.55, -1.25, .35, 2.95)
    for x in front:
        y = -.55 if x != 2.90 else -.75
        an_post(mb, R, x, y, H+.02, .17 if x > -1 else .15); boxes.append(((x-.28, y-.28, -.3), (x+.28, y+.28, H)))
    for i, x in enumerate(back):
        an_post(mb, R, x, 2.20+.06*(i % 2), H+.02, .12, plinth=False); boxes.append(((x-.14, 2.08, -.3), (x+.14, 2.38, H)))
    for x in (-3.9, -2.9):                                                                        # pali piu' indietro, nel buio sotto il pavimento
        an_post(mb, R, x, 1.05, H, .11, plinth=False); boxes.append(((x-.13, .92, -.3), (x+.13, 1.18, H)))
    # solaio: travi maestre, travetti e assi
    for y in (-.55, .75, 2.20): an_log(mb, R, (-4.15, y, H+.08), (3.25, y, H+.08), .12, col=AN_DARK, seg=10)
    for i in range(13):
        x = -3.95+i*.585; an_log(mb, R, (x, -.95, H+.24), (x, 2.45, H+.24), .065, col=AN_GREY, seg=3)
    for i in range(26):
        x = -4.02+i*.285; an_board(mb, R, (x, .75, H+.33+R.uniform(-.008, .008)), (.265, 3.35+R.uniform(-.1, .1), .06), R.choice(('#6E5338', '#7C5E3E', '#5F4630')), long=1)
    # muro della casa sopra: stuoie e telaio
    with put(mb, -4.0, -.62, 0): an_reedwall(mb, R, 4.35, H+.38, 1.15, rails=(.10, .55, .93), step=.058, r=.025)
    with put(mb, -4.02, 2.35, 0, -90): an_reedwall(mb, R, 3.0, H+.38, 1.15, step=.07, rails=(.1, .9))
    for x in (-4.0, -2.75, -1.45, -.2, .35): an_log(mb, R, (x, -.69, H+.30), (x, -.69, H+1.62), .075, col=AN_DARK, seg=3); wrap(mb, x, -.69, H+1.0, .082, 3)
    an_log(mb, R, (-4.15, -.70, H+1.58), (.55, -.70, H+1.58), .085, col=AN_DARK, seg=8)
    for _ in range(L3(14, 6, 2)): moss(mb, R, (R.uniform(-4.0, .3), -.86, H+.34), R.uniform(.05, .11), None, .35, .14, .45)
    # tettoia di canne sul lato destro, con la frangia
    f = lambda u, v: Vector((lerp(.30, 4.15, u), lerp(-1.55, .25, v), lerp(H+.20, H+1.20, v)+.03*math.sin(u*17)*(1-v)))
    with tint(mb, '#8C7C4A', False): roof_face(mb, R, f, 'thatch', curved=2, T=.16)
    with tint(mb, '#80703F', False): roof_face(mb, R, lambda u, v: Vector((lerp(.30, 4.15, u), lerp(2.55, .25, v), lerp(H+.38, H+1.20, v))), 'thatch', curved=1, T=.14)
    an_log(mb, R, (.2, .25, H+1.22), (4.25, .25, H+1.22), .11, col='#8A7444', seg=8)
    an_log(mb, R, (.25, -1.28, H+.08), (4.05, -1.28, H+.08), .07, col=AN_DARK, seg=7)
    for x in (.45, 2.9): an_log(mb, R, (x, -1.35, H+.10), (x, .2, H+.35), .065, col=AN_GREY, seg=3)
    for x in (.6, 1.5, 2.4, 3.3, 4.0): wrap(mb, x, -1.28, H+.06, .085, 2)
    # parete di stuoie in fondo, dietro la pedana
    with put(mb, -.55, 2.08, 0): an_reedwall(mb, R, 3.5, F+.05, H-F-.12, rails=(.08, .40, .72, .95), step=.060, r=.026)
    for x in (-.55, .62, 1.80, 2.95): an_log(mb, R, (x, 2.0, -.4), (x, 2.0, H), .065, col=AN_DARK, seg=5)
    boxes.append(((-.6, 1.95, 0), (3.0, 2.25, H)))
    # pedana d'approdo con pali corti
    x0, x1, y0, y1 = -1.45, 3.30, -.45, 1.95
    with tint(mb, AN_DARK):
        for y in (y0+.12, (y0+y1)/2, y1-.12): log(mb, R, (x0-.12, y, F-.16), (x1+.12, y, F-.16), .085, .08, wob=.10, seg=8)
    for i in range(17):
        x = x0+.14+i*(x1-x0-.28)/16; an_board(mb, R, (x, (y0+y1)/2+R.uniform(-.05, .05), F-.04+R.uniform(-.006, .006)), (.265, y1-y0+R.uniform(-.06, .06), .07), R.choice(('#8A6A46', '#7C5E3E', '#96764F', '#6E5338')), long=1)
    an_log(mb, R, (x0-.05, y0-.06, F-.06), (x1+.05, y0-.06, F-.06), .065, col=AN_GREY, seg=8)
    for x in (-1.35, -.35, .85, 2.05, 3.22):
        for y in (y0-.02, y1-.15):
            an_log(mb, R, (x, y, -.9), (x, y, F-.02), .095, col=AN_MOSSW, seg=2); wrap(mb, x, y, F-.20, .10, 2)
    boxes.append(((x0, y0, -.3), (x1, y1, F)))
    # passerella inclinata per salire sulla pedana
    px = .62; ang = math.atan2(F, 1.45)
    for dx in (-.21, .03, .25): an_board(mb, R, (px+dx-.02, -1.16, F/2-.01), (.225, math.hypot(1.45, F)+R.uniform(-.06, .06), .055), R.choice((AN_WOOD, '#7C5E3E')), rx=ang, long=1)
    for t in (.2, .45, .7, .92): an_board(mb, R, (px, -1.89+1.45*t, F*t+.035), (.70, .055, .035), AN_DARK, rx=ang)
    boxes.append(((px-.36, -1.90, -.2), (px+.36, -.45, F), .02, F))
    # scala che sale in casa
    stair(mb, R, (-.62, .18, F), (-.62, 1.78, H+.15), .82, rails=())
    for s_ in (-1, 1):
        an_log(mb, R, (-.62+s_*.45, .20, F+.95), (-.62+s_*.45, 1.62, H+.75), .042, col=AN_GREY, seg=4)
        for t in (0., .5, 1.): an_log(mb, R, (-.62+s_*.45, .2+1.42*t, F-.1+2.3*t), (-.62+s_*.45, .2+1.42*t, F+.98+2.2*t), .045, col=AN_DARK, seg=2)
    an_board(mb, R, (-.62, 1.92, H+.10), (1.0, .26, .07), AN_DARK)
    boxes.append(((-1.1, .25, F), (-.14, 1.95, F+1.6)))
    # sulla pedana: casse, ceste, corde, sedia, ciotole
    an_crate(mb, R, .62, 1.30, F, .72, .52, .34, 5); an_crate(mb, R, .70, 1.33, F+.37, .50, .38, .24, -9)
    basket_at(mb, R, .72, 1.34, .46, F+.64)
    basket_at(mb, R, .50, .22, 1.0, F)
    an_crate(mb, R, 2.45, 1.35, F, .62, .55, .48, -8)
    with put(mb, 2.00, .95, F, 24):                                                               # sedia di rami
        for x in (-.22, .22):
            an_log(mb, R, (x, -.20, 0), (x, -.20, .46), .030, col=AN_WOOD); an_log(mb, R, (x, .20, 0), (x*1.05, .27, 1.02), .032, col=AN_WOOD)
            an_log(mb, R, (x, -.20, .16), (x, .22, .16), .018, col=AN_DARK, seg=1); an_log(mb, R, (x, -.20, .44), (x, .22, .44), .024, col=AN_WOOD, seg=1); wrap(mb, x, -.20, .43, .035, 2)
        for y in (-.20, 0, .18): an_board(mb, R, (0, y, .47), (.50, .175, .035), AN_WOOD)
        for z in (.74, .92): an_board(mb, R, (0, .25+(z-.74)*.08, z), (.46, .035, .10), AN_WOOD)
    rope_coil(mb, R, 1.45, .35, F, .25, 4); rope_coil(mb, R, 1.40, .42, F+.12, .17, 2)
    mk_jar(mb, R, 1.15, .95, F, .85, '#8A5A3A', '#B98A4A'); mk_jar(mb, R, 2.55, .20, F, 1.15, '#A97C52', '#C2A468')
    for x, y in ((1.02, -.05), (1.80, .10)):
        with tint(mb, '#A97C48'): lathe(mb, [(.004, 0, .6), (.09, .005, .8), (.14, .07, 1.0), (.11, .06, .6), (.004, .02, .4)], PLASTER, c=(x, y, F), n=L3(12, 8, 5))
    for i in range(L3(6, 3, 0)):
        with put(mb, 1.55+R.uniform(-.2, .3), -.12+R.uniform(-.1, .15), F+.03, R.uniform(0, 180)): an_log(mb, R, (-.14, 0, 0), (.14, 0, 0), .020, col=R.choice((AN_WOOD, AN_REED[0])), seg=1)
    an_hank(mb, R, 1.25, 1.97, 2.55, .30, 4); an_hank(mb, R, 1.70, 1.97, 2.35, .22, 3); an_hank(mb, R, .28, 1.97, 2.30, .18, 2)
    # reti che pendono
    an_log(mb, R, (-3.75, -.80, 2.62), (-1.70, -.80, 2.66), .040, col=AN_GREY, seg=5)
    an_net(mb, R, -3.40, -1.98, -.84, 2.60, 1.85, 12, 13, .7)
    an_net(mb, R, -2.55, -1.95, -.95, 2.55, 1.25, 6, 10, 2.9, False, .65)
    an_log(mb, R, (.02, -.90, 2.50), (3.05, -.98, 2.55), .036, col=AN_GREY, seg=7)
    for x in (.20, 1.55, 2.80): cord(mb, [Vector((x, -.92, 2.52)), Vector((x, -.9, H+.10))], .014)
    an_net(mb, R, 1.00, 2.15, -.95, 2.50, 1.05, 11, 9, 4.2)
    with put(mb, 0, 0, 0): an_net(mb, R, 1.55, 2.75, -.54, F+.02, .52, 11, 5, 1.3, False, .25)
    # pesi, nasse e matasse appese
    for x, y, z, s in ((-1.62, -.78, 1.75, 1.2), (-1.45, -.60, 2.20, .9), (.55, -.93, 1.95, 1.25), (-3.62, -.80, 1.35, 1.0)):
        cord(mb, [Vector((x, y, min(H+.05, z+.9))), Vector((x, y, z+.17*s))], .012); an_float(mb, x, y, z, s)
    trap(mb, R, -1.28, -.72, 1.78, .20, .42); cord(mb, [Vector((-1.28, -.72, 2.22)), Vector((-1.28, -.72, H+.05))], .012)
    an_hank(mb, R, -1.90, -.76, 2.20, .24, 4); an_hank(mb, R, 2.90, -.99, 2.15, .20, 4)
    # ganci, lanterne
    an_hook(mb, R, 4.00, -1.28, 1.72, H+.08); an_hook(mb, R, .78, -.93, 2.05, 2.50); an_hook(mb, R, -3.75, -.80, 2.05, 2.62)
    lantern(mb, R, 2.45, -1.00, 2.20)
    cord(mb, [Vector((2.45, -1.00, 2.36)), Vector((2.45, -.99, 2.53))], .012)
    lantern(mb, R, .20, 1.70, 2.35)
    flame(mb, R, 1.78, .02, F+.07, .09, .025)
    # ormeggio per la barca, sul lato destro
    for x, y, h in ((3.80, -1.30, .95), (4.05, .95, .80)):
        an_log(mb, R, (x, y, -1.), (x+.03, y, h), .11, col=AN_MOSSW, seg=3); wrap(mb, x, y, h-.14, .12, 4); boxes.append(((x-.13, y-.13, -.3), (x+.13, y+.13, h)))
    cord(mb, sag((3.80, -1.30, .80), (2.90, -.75, .95), .20), .022)
    # riva: fango, assi, sassi, un sandalo, ninfee ed erbe
    for x, y, rx, ry in ((-2.6, -.3, 1.7, 1.3), (-1.4, -1.5, 1.4, .8), (-3.3, 1.2, 1.0, 1.1)): mound(mb, R, x, y, rx, ry, .055, '#564632')
    an_board(mb, R, (-.62, -1.80, .06), (1.55, .26, .05), AN_GREY, rz=-.42); an_board(mb, R, (-1.02, -1.42, .05), (1.20, .20, .045), AN_DARK, rz=-.50)
    for _ in range(L3(18, 10, 4)):
        x, y = R.uniform(-3.8, -.2), R.uniform(-2.0, 1.4)
        an_pebble(mb, R, x, y, -.01, R.uniform(.10, .26), R.uniform(.10, .22), R.uniform(.04, .09), R.choice(AN_STONE))
    with put(mb, -1.02, -1.78, .075, 62):                                                         # sandalo dimenticato
        with tint(mb, '#7A5030'): lathe(mb, [(.004, 0, .6), (.075, 0, .8), (.082, .025, 1.0), (.004, .03, 1.1)], PLASTER, n=L3(12, 8, 6))
        with tint(mb, '#7A5030'): lathe(mb, [(.004, 0, .6), (.062, 0, .8), (.068, .024, 1.0), (.004, .029, 1.1)], PLASTER, c=(0, .11, 0), n=L3(12, 8, 6))
        for s_ in (-1, 1): cord(mb, [Vector((s_*.075, -.01, .02)), Vector((0, .05, .085)), Vector((0, .15, .04))], .015, '#5A3A22')
    an_litter(mb, R, -1.9, -.9, 2.0, 1.3, 70)
    an_pads(mb, R, [(R.uniform(3.4, 4.6), R.uniform(-1.9, 1.9)) for _ in range(16)]+[(R.uniform(1.3, 3.3), R.uniform(-1.9, -1.0)) for _ in range(9)], 1)
    tufts(mb, R, [(-3.9, -1.3), (-3.0, -1.75), (-2.3, -1.9), (-1.7, .2), (-2.9, .9), (-3.7, 1.7), (-.2, -.75), (3.4, 1.8), (-1.9, 1.7)], 1.0)
    reeds(mb, R, [(-4.35, -1.5), (-4.05, -1.85), (-4.5, -.6), (-4.4, .9), (-3.4, 2.75), (-1.9, 2.8), (-.4, 2.7), (3.9, 2.3), (4.55, 1.6)], 1.45)
    an_cattails(mb, R, [(-4.3, -1.0), (4.4, 2.1), (-2.6, 2.75)], 1.4)
    return mb, boxes


def marsh_corner_shrine(R):
    """Isolotto di ciottoli con l'edicola-lanterna sul palo, panno e amuleti appesi, passerella di tronchi legati (tav. 3, riquadro 2)."""
    mb = MB(); boxes = []; HX, HY = 2.55, 1.95; top = .34
    n, m = L3(40, 22, 12), L3(7, 4, 2); sd = R.uniform(0, 90)
    def rim(a): return 1+.13*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd), 1.2)
    def hgt(x, y, v): return lerp(top, -.12, max(0, (v-.45)/.55)**1.6)+.045*n3((x*1.6, y*1.6, sd), 1.)*(v < .95)
    def f(u, v):
        a = 6.2832*u; k = rim(a)*v; x, y = math.cos(a)*HX*k, math.sin(a)*HY*k; return Vector((x, y, hgt(x, y, v)))
    gr, br = hx('#6E7E30', .55), hx('#5A4A30', .55)
    def soilc(u, v):
        x, y = f(u, v).x, f(u, v).y; q = min(1, max(0, .62+1.5*n3((x*1.3, y*1.3, sd+3), 1.)-1.6*max(0, v-.72))); k = 1+.45*n3((x*5, y*5, sd), 1.)
        return tuple(lerp(b_, g_, q)*k for g_, b_ in zip(gr, br))
    sheet(mb, f, n, m, PLASTER, soilc, lambda u, v: (tri_wave(u*7+v), .1+.8*tri_wave(v*2+u*3)), flip=True)
    def surf(lo, hi):
        a, v = R.uniform(0, 6.28), math.sqrt(R.uniform(lo*lo, hi*hi)); k = rim(a)*v; x, y = math.cos(a)*HX*k, math.sin(a)*HY*k; return x, y, hgt(x, y, v)
    for _ in range(L3(90, 34, 10)):                                                               # zolle di muschio
        x, y, z = surf(.3, .9); moss(mb, R, (x, y, z-.04), R.uniform(.10, .165), R.choice(('#66782A', '#7C7C28', '#4F6A28', '#6E6428')), .45, 0., .55)
    for _ in range(L3(900, 260, 60)):
        x, y, z = surf(.35, 1.0); blade(mb, R, (x, y, z-.02), R.uniform(.06, .22), L3(.022, .04, .08), R.uniform(.2, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .6)
    for _ in range(L3(46, 22, 8)):                                                                # ciottoli sulla riva
        x, y, z = surf(.78, 1.04)
        with tint(mb, R.choice(AN_STONE+('#6A5A44',))): boulder(mb, R, (x, y, z-.08), (R.uniform(.12, .34), R.uniform(.12, .28), R.uniform(.09, .18)), .12)
    # collisione: isolotto calpestabile
    K = 14; vs = []
    for i in range(K):
        a = 6.2832*i/K
        vs += [(math.cos(a)*HX*rim(a), math.sin(a)*HY*rim(a), -.12), (math.cos(a)*HX*rim(a)*.62, math.sin(a)*HY*rim(a)*.62, top)]
    fs = [(2*i, 2*((i+1) % K), 2*((i+1) % K)+1, 2*i+1) for i in range(K)]+[tuple(2*i+1 for i in range(K)), tuple(2*i for i in range(K))[::-1]]
    boxes.append(('mesh', vs, fs))
    cx, cy = 0., .15
    with put(mb, cx, cy, 0):
        with tint(mb, '#868A7A'): lathe(mb, [(.004, top-.05, .5), (.92, top-.04, .7), (.88, top+.12, 1.0), (.80, top+.15, 1.05), (.004, top+.16, .8)], STONES[3], n=L3(20, 12, 8), wob=.09, seed=4)
        z = top+.13
        for rad, k, s, dz in ((.62, 13, .31, .17), (.45, 10, .29, .17), (.29, 7, .26, .16), (.15, 4, .23, .10)):
            an_stonepile(mb, R, rad, z, k, s); z += dz
        with tint(mb, '#6E7064'): lathe(mb, [(.56, top+.12, .4), (.30, z-.14, .5), (.004, z, .5)], STONES[1], n=L3(14, 9, 6))
        for _ in range(L3(14, 6, 2)):
            a = R.uniform(0, 6.28); q = R.uniform(.25, .8); moss(mb, R, (q*math.cos(a), q*math.sin(a), top+.20+(.8-q)*.75), R.uniform(.05, .11), None, .3, .08, .45)
        # palo
        an_log(mb, R, (0, 0, top+.3), (.015, 0, 2.10), .175, .140, '#8A6A44', wob=.13, seg=6)
        for zz in (1.14, 1.21, 1.94): wrap(mb, .008, 0, zz, .178-.015*(zz-1), 2)
        for _ in range(L3(5, 2, 0)): a = R.uniform(-2.8, -.3); moss(mb, R, (.16*math.cos(a), .16*math.sin(a), R.uniform(1.1, 1.35)), R.uniform(.05, .08), None, .3, .12, .5)
        # mensola e cella della lanterna
        for y in (-.22, 0, .22): an_board(mb, R, (0, y, 2.14), (.74, .215, .085), '#8A6A46')
        for y in (-.30, .30): an_log(mb, R, (-.42, y, 2.085), (.42, y, 2.085), .048, col=AN_DARK, seg=2)
        for s_ in (-1, 1): an_log(mb, R, (s_*.10, 0, 1.78), (s_*.33, 0, 2.10), .038, col=AN_DARK, seg=1)
        for sx in (-1, 1):
            for sy in (-1, 1):
                an_log(mb, R, (sx*.27, sy*.24, 2.15), (sx*.27, sy*.24, 2.78), .042, col=AN_WOOD, seg=2); wrap(mb, sx*.27, sy*.24, 2.72, .05, 2)
        for y in (-.24, .24):
            an_log(mb, R, (-.33, y, 2.70), (.33, y, 2.70), .035, col=AN_DARK, seg=2); an_log(mb, R, (-.27, y, 2.30), (.27, y, 2.30), .022, col=AN_DARK, seg=1)
        for x in (-.27, .27): an_log(mb, R, (x, -.28, 2.70), (x, .28, 2.70), .035, col=AN_DARK, seg=2); an_log(mb, R, (x, -.24, 2.30), (x, .24, 2.30), .022, col=AN_DARK, seg=1)
        an_board(mb, R, (0, .235, 2.48), (.50, .030, .54), '#5A4026')
        with tint(mb, '#F2A23E'): lathe(mb, [(.075, 2.24, 1.), (.105, 2.34, 1.), (.09, 2.50, 1.)], FIRE, n=L3(8, 6, 4))
        with tint(mb, '#3E3A36'):
            lathe(mb, [(.004, 2.185, .6), (.12, 2.19, .9), (.10, 2.245, 1.0)], IRON, n=L3(8, 6, 4)); lathe(mb, [(.11, 2.49, .9), (.045, 2.56, 1.0), (.004, 2.60, .8)], IRON, n=L3(8, 6, 4))
        for i in range(4):
            a = .785+1.5708*i; log_iron(mb, R, (.10*math.cos(a), .10*math.sin(a), 2.22), (.10*math.cos(a), .10*math.sin(a), 2.52))
        # tetto a due falde di assicelle, colmo lungo Y
        zE, zR = 2.70, 3.14
        for s_ in (-1, 1):
            ang = math.atan2(zR-zE, .56); L = math.hypot(.56, zR-zE)+.04
            for i in range(8):
                y = -.45+i*.128; an_board(mb, R, (s_*.28, y, (zE+zR)/2+.03+R.uniform(-.006, .006)), (L+R.uniform(-.04, .05), .122, .045), R.choice(('#8A7448', '#766A40', '#958452', '#6E5E3A')), ry=s_*ang)
            for y in (-.48, .50): an_log(mb, R, (s_*.60, y, zE-.02), (-s_*.04, y, zR+.06), .036, col=AN_WOOD, seg=2)
            an_log(mb, R, (s_*.52, -.50, zE+.02), (s_*.52, .52, zE+.02), .030, col=AN_DARK, seg=2)
            for _ in range(L3(70, 24, 8)):
                y = R.uniform(-.47, .49); t = R.uniform(.05, .8)
                with tint(mb, R.choice(AN_REED)): log(mb, R, (s_*.56*(1-t), y, lerp(zE, zR, t)+.085), (s_*(.56*(1-t)+.19), y+R.uniform(-.03, .03), lerp(zE, zR, t)-.065), .011, .005, wob=.02, seg=1, ends=(0, 0))
        an_log(mb, R, (0, -.56, zR+.085), (0, .58, zR+.085), .062, col='#8A744A', seg=4)
        for y in (-.40, 0, .40): an_ring(mb, (0, y, zR+.085), (0, 1, 0), .072, .018, '#6A5230')
        for y in (-.34, .36): moss(mb, R, (.18*(1 if y > 0 else -1), y, 3.06), .10, None, .2, .08, .5)
        for y, s_ in ((-.485, 1), (.50, -1)):
            quad(mb, [(-.40, y, zE+.04), (.40, y, zE+.04), (0, y, zR-.02), (-.01, y, zR-.02)][::s_], WOODS[1], .55)
        # panno appeso al palo e amuleti
        for x0_, w_, L_, col in ((.19, .30, 1.02, '#9A9C90'), (.06, .13, .66, '#7E8074')):                  # panno votivo, due lembi sfrangiati
            def cl(t, x0_=x0_, w_=w_, L_=L_): return Vector((x0_+.02*math.sin(t*6+w_*20), -.335-.03*math.sin(t*3.5)-.05*t*(w_ < .2), 2.09-L_*t)), Vector((1, .12*math.sin(t*9), 0))
            cloth_strip(mb, R, cl, col, L3(10, 6, 3), lambda t, w_=w_: w_*(1+.10*math.sin(t*11)-.12*t))
        def charm(x, y, z, L, k):
            cord(mb, [Vector((x, y, z)), Vector((x+.008, y, z-L))], .009, '#6A5230')
            for i in range(k):
                zz = z-L*(i+1)/(k+.35); col = ('#A8542E', '#8A5A30', '#C08A36', '#7C6A4A')[(i+int(abs(x)*10)) % 4]; s = R.uniform(.030, .055)
                with tint(mb, col): lathe(mb, [(.004, -s*1.2, .6), (s*.8, -s*.6, .9), (s, 0, 1.0), (s*.6, s*.8, 1.05), (.004, s, .8)], PLASTER, c=(x+.008*i/k, y, zz), n=L3(10, 7, 5))
            with tint(mb, R.choice(('#B98A4A', '#8E5A30', '#D8CFAE'))):
                for j in range(L3(5, 3, 1)):
                    cord(mb, [Vector((x+.008, y, z-L)), Vector((x+R.uniform(-.045, .045), y+R.uniform(-.03, .03), z-L-R.uniform(.10, .18)))], .010, '#B98A4A')
        charm(-.58, -.48, 2.70, .36, 2); charm(.58, -.48, 2.70, .28, 2); charm(-.58, .46, 2.70, .30, 1); charm(.60, .40, 2.70, .40, 2)
        charm(-.17, -.33, 2.09, .74, 4); charm(-.30, -.30, 2.09, .42, 2); charm(.40, -.20, 2.09, .50, 2)
    boxes.append(((cx-.78, cy-.78, 0), (cx+.78, cy+.78, 1.05))); boxes.append(((cx-.25, cy-.25, 1.0), (cx+.25, cy+.25, 3.1)))
    # ciotola, sassi, pianticelle
    for x, y, s in ((.98, -.62, 1.2), (-1.02, -.45, .7)):
        with tint(mb, '#8A5A3A'): lathe(mb, [(.004, 0, .5), (.08*s, .01, .7), (.13*s, .08*s, 1.0), (.11*s, .15*s, 1.05), (.13*s, .18*s, 1.1), (.09*s, .17*s, .5), (.004, .12*s, .35)], TERRA, c=(x, y, top-.01), n=L3(14, 9, 6))
    for x, y, h in ((-1.05, .35, .62), (1.05, .25, .80), (1.25, -.15, .45), (-.75, 1.05, .55), (.55, 1.15, .50)):
        for i in range(L3(9, 5, 2)):
            a = R.uniform(0, 6.28); tip = Vector((x+math.cos(a)*R.uniform(.05, .28), y+math.sin(a)*R.uniform(.05, .28), top+h*R.uniform(.5, 1.0)))
            an_log(mb, R, (x, y, top-.05), tip, .011, .004, '#5F6A34', wob=.05, seg=1, ends=(0, 0))
            for j in range(L3(9, 5, 2)):
                p = Vector((x, y, top)).lerp(tip, R.uniform(.35, 1.0)); ivy_leaf(mb, R, p, (R.gauss(0, .6), R.gauss(-.3, .6), .8), R.uniform(.07, .12), R.choice(IVY), back=True)
    # passerella di tronchi legati, dall'angolo davanti a destra
    path = [(3.35, -3.95), (2.55, -3.15), (1.85, -2.45), (1.20, -1.75)]
    for i, (px, py) in enumerate(path):
        deg = 45+R.uniform(-7, 7); rz = deg+90 if False else deg-90+90
        with put(mb, px, py, 0, R.uniform(38, 52)):
            for k, yy in enumerate((-.27, 0, .27)):
                L = R.uniform(1.30, 1.55); ox = R.uniform(-.09, .09); zz = .02+R.uniform(-.012, .012)
                an_log(mb, R, (ox-L/2, yy, zz), (ox+L/2, yy, zz+R.uniform(-.012, .012)), .128, .118, R.choice(('#6E5538', '#7C6040', '#5F4C32', '#6A5E3C')), wob=.10, seg=5)
            for x in (-.45, .45):
                pts = [Vector((x, -.41, -.02)), Vector((x, -.36, .11)), Vector((x, -.27, .165)), Vector((x, -.135, .09)), Vector((x, 0, .165)), Vector((x, .135, .09)), Vector((x, .27, .165)), Vector((x, .36, .11)), Vector((x, .41, -.02))]
                for d in (-.03, .03): cord(mb, [p+Vector((d, 0, 0)) for p in pts], .018, '#8A6A40')
            for _ in range(L3(3, 1, 0)): moss(mb, R, (R.uniform(-.6, .6), R.uniform(-.3, .3), .12), R.uniform(.06, .10), None, .2, .05, .45)
        boxes.append(an_obox(px, py, -.3, .14, 1.45, .95, 45))
    # canne alte, tife, ninfee
    an_pads(mb, R, [(x, y) for x, y in ((R.uniform(-3.6, 3.8), R.uniform(-3.8, 2.4)) for _ in range(150)) if (x/3.0)**2+(y/2.35)**2 > 1.0 and abs((x-2.2)+(y+2.8)) > .9][:52], 3)
    clumps = [(-2.85, -1.35), (-3.15, -.75), (-2.65, -2.05), (-3.35, -1.85), (-2.2, -2.45), (-3.0, .15), (2.9, .55), (3.25, -.05), (3.1, 1.2), (-1.9, 1.95), (1.9, 2.0)]
    reeds(mb, R, clumps, 1.25)
    reeds(mb, R, clumps[:6]+clumps[6:9], .8)
    an_cattails(mb, R, [(-2.75, -1.65), (-3.25, -1.15), (-2.95, -.3), (3.05, .25), (2.95, .9)], 1.55)
    tufts(mb, R, [(-1.6, -.9), (-.7, -1.35), (.35, -1.45), (1.55, -.7), (1.8, .6), (-1.7, .7), (-.2, 1.4), (.9, -1.0)], .85)
    return mb, boxes


def marsh_corner_reedshelter(R):
    """Riparo a L di stuoie di canne con i covoni, la slitta col giaciglio arrotolato, la cesta, la panca e il ceppo con la scure (tav. 3, riquadro 4)."""
    mb = MB(); boxes = []
    A, K, B = Vector((-2.55, 1.75, 0)), Vector((1.35, 1.75, 0)), Vector((3.05, -.55, 0))
    for a, b, hs in ((A, K, (1.72, 1.86, 1.95)), (K, B, (2.02, 1.90))):
        d = b-a; L = d.length; u = d/L; rz = math.degrees(math.atan2(d.y, d.x)); n = len(hs)
        for i, h in enumerate(hs):
            with put(mb, a.x, a.y, 0, rz):
                with put(mb, L*i/n+.05, 0, 0, 0, 0, R.uniform(-1.6, 1.6)): an_reedwall(mb, R, L/n-.07, .03, h, rails=(.16, .55, .92))
        for i in range(n+1):
            p = a+u*(L*i/n); h = max(hs[max(0, i-1):i+1])+R.uniform(.22, .48)
            an_log(mb, R, (p.x, p.y-.02, -.45), (p.x+R.uniform(-.04, .04), p.y, h), .065, .048, '#7A5E3C', wob=.16, seg=5)
            for z in (h*.14, h*.48, h-.38): wrap(mb, p.x, p.y, z, .075, 3)
            if i % 2 == 0: an_log(mb, R, (p.x, p.y, h-.14), (p.x+.11, p.y-.02, h+.10), .028, .016, '#7A5E3C', seg=1)
        an_log(mb, R, tuple(a-u*.28+Vector((0, -.08, hs[0]-.02))), tuple(b+u*.20+Vector((0, -.08, hs[-1]-.04))), .045, col='#7A5E3C', wob=.14, seg=8)
        boxes.append(an_obox((a.x+b.x)/2, (a.y+b.y)/2, -.3, 1.9, L+.1, .18, rz))
    for x, z in ((-2.55, 1.0), (-2.4, .45)): an_log(mb, R, (-3.35, 1.85, z*.6), (x, 1.75, z), .05, col='#6E5538', seg=3)
    # stuoia sfilacciata appoggiata sul lato destro
    d = B-K; rz = math.degrees(math.atan2(d.y, d.x))
    with put(mb, K.x, K.y, 0, rz):
        with put(mb, 1.55, -.10, 1.05, 0, -7, 9): an_reedwall(mb, R, 1.05, 0, .85, rails=(.2, .8), ragged=.14)
    # sul muro di fondo: mazzi d'erbe, corde
    for x, z in ((-1.55, 1.52), (-1.08, 1.50), (.68, 1.55), (1.02, 1.56)):
        an_log(mb, R, (x, 1.75, z+.03), (x, 1.62, z+.04), .016, col=AN_DARK, seg=1)
        for k in range(2): bunches(mb, R, (x-.10+k*.06, 1.64-k*.04, z-k*.10), (x+.10+k*.06, 1.64-k*.04, z-k*.10), 1, (R.choice(('#6F7A42', '#8A8A52', '#7C6E3A')),))
    an_hank(mb, R, -.30, 1.63, 1.62, .25, 5); an_hank(mb, R, .12, 1.63, 1.45, .17, 3); an_hank(mb, R, -2.15, 1.63, 1.45, .20, 4)
    # sul muro di destra: matassa grande, lanterna, panca
    ux, uy = d.x/d.length, d.y/d.length; nx, ny = uy, -ux                                          # n punta dentro il riparo
    def onw(t, o, z=0.): return Vector((K.x+ux*t+nx*o, K.y+uy*t+ny*o, z))
    with put(mb, *onw(.62, .12), rz): an_hank(mb, R, 0, 0, 1.68, .28, 6)
    p = onw(1.30, .30)
    an_log(mb, R, tuple(onw(1.30, .02, 1.66)), (p.x, p.y, 1.70), .022, col=AN_DARK, seg=1)
    lantern(mb, R, p.x, p.y, 1.52)
    cord(mb, [Vector((p.x, p.y, 1.68)), Vector((p.x, p.y, 1.70))], .010)
    with put(mb, *onw(1.55, .34), rz):                                                             # panca di assi
        for x in (-.62, .62):
            for y in (-.14, .14): an_log(mb, R, (x, y*1.25, -.05), (x*.96, y, .43), .040, col=AN_DARK, seg=1)
            an_log(mb, R, (x*.96, -.20, .34), (x*.96, .20, .34), .030, col=AN_DARK, seg=1); wrap(mb, x*.97, -.15, .34, .048, 2)
        for y in (-.11, .11): an_board(mb, R, (0, y, .46), (1.55, .215, .065), R.choice((AN_WOOD, '#7C5E3E')))
        an_board(mb, R, (-.30, -.02, .505), (.30, .075, .014), '#8E969C', rz=.25)                   # coltello
        an_log(mb, R, (-.16, .012, .51), (-.01, .052, .51), .022, col=AN_DARK, seg=1)
        with tint(mb, '#C9BC94'): mk_drape(mb, R, [(.28, .10, .505), (.30, -.21, .50), (.31, -.25, .25)], .17, '#C9BC94')
        for x in (.45, .58): an_log(mb, R, (x, -.05, .515), (x+.06, .09, .515), .018, col='#5C6264', seg=1)
        boxes.append(an_obox(*onw(1.55, .34)[:2], -.2, .50, 1.55, .46, rz))
    # covoni in piedi e fasci coricati a sinistra
    for x, y, h, lean, az in ((-2.20, 1.25, 1.02, .10, 1.9), (-1.62, 1.32, 1.10, .08, 1.5), (-1.02, 1.38, .92, .12, 1.3), (-2.05, .62, .90, .06, 2.8), (-1.45, .70, .98, .07, .3), (-.48, 1.35, .82, .10, 1.0)):
        an_sheaf(mb, R, x, y, h, .17, lean, az)
    boxes.append(((-2.45, .45, -.2), (-.30, 1.62, .95)))
    an_bundle(mb, R, (-2.85, .05, .17), (-1.85, -.30, .17), .165)
    an_bundle(mb, R, (-2.75, -1.10, .16), (-1.70, -.95, .16), .155)
    an_bundle(mb, R, (-2.80, -.72, .15), (-1.90, -.62, .15), .140, 36)
    boxes.append(an_obox(-2.33, -.60, -.2, .32, 1.15, 1.25, -5))
    # slitta di tronchi con un fascio e il giaciglio arrotolato sotto il telo
    with put(mb, -.12, .10, 0, -9):
        for y in (-.36, .36):
            an_log(mb, R, (-.92, y, .10), (.82, y, .10), .078, col='#6E5538', seg=6)
            limb(mb, R, [(-.90, y, .10), (-1.10, y, .13), (-1.20, y, .25)], lambda t: lerp(.075, .05, t), '#6E5538', 8, .1, .08, .3, 2)
            limb(mb, R, [(.80, y, .10), (1.00, y, .12), (1.10, y, .22)], lambda t: lerp(.075, .05, t), '#6E5538', 8, .1, .08, .3, 3)
        for x in (-.70, -.15, .40):
            an_log(mb, R, (x, -.48, .215), (x, .48, .215), .052, col='#7C6040', seg=3)
            for y in (-.36, .36): an_ring(mb, (x, y, .17), (0, 1, 0), .095, .016, '#8A6A40'); wrap(mb, x, y*1.19, .215, .060, 2)
        for x in (-.52, -.34, .02, .20, .58): an_log(mb, R, (x, -.42, .285), (x+.02, .42, .285), .028, col='#8A744A', seg=2)
        an_bundle(mb, R, (-1.02, .02, .475), (.02, .10, .475), .165)
        with tint(mb, '#8A7A50'): log(mb, R, (.30, -.33, .465), (.33, .35, .465), .150, .150, wob=.04, seg=4)        # giaciglio arrotolato
        if C.lod < 2:
            for y, s_ in ((-.335, -1), (.355, 1)):
                for r_ in (.11, .07, .03): an_ring(mb, (.30 if s_ < 0 else .33, y, .465), (0, 1, 0), r_, .014, '#6A5A34')
        for y in (-.20, .22): an_ring(mb, (.315, y, .465), (0, 1, 0), .162, .022, '#5A3A22')
        with tint(mb, '#9A8A64'):
            def bl(u, v):
                a = (v-.5)*2; yy = a*.50; q = max(0, 1-(yy/.34)**2)
                return Vector((lerp(.24, .86, u)+.03*math.sin(v*9), yy+.02*math.sin(u*11), .30+.335*q**.5-.10*u*u+.018*math.sin(u*13+v*11)-.10*max(0, abs(a)-.75)*3*u))
            for fl in (False, True): sheet(mb, lambda u, v: bl(u, v)+Vector((0, 0, -.012 if fl else 0)), L3(12, 7, 4), L3(16, 8, 4), PLASTER, lambda u, v: .86+.14*math.sin(u*9+v*13), flip=not fl)
        cord(mb, [Vector((-1.18, -.36, .24)), Vector((-1.35, -.55, .04)), Vector((-1.05, -.82, .025)), Vector((-.62, -.72, .025)), Vector((-.45, -.95, .025))], .026)
    boxes.append(an_obox(-.12, .10, -.2, .58, 2.15, .95, -9))
    # cesta con gli attrezzi
    basket_at(mb, R, 1.30, -.18, 1.35)
    for x, y, rx, ry, c_ in ((1.22, -.20, -.30, .10, AN_DARK), (1.34, -.12, -.05, .28, '#4A4A48'), (1.40, -.25, .25, .36, AN_DARK), (1.20, -.08, -.18, -.20, AN_WOOD)):
        an_log(mb, R, (x, y, .30), (x+ry*.9, y+rx*.6, .98), .022, .018, c_, seg=2)
    boxes.append(((.84, -.64, -.2), (1.76, .28, .68)))
    # ceppo con la scure, davanti a destra
    an_log(mb, R, (2.05, -1.70, -.15), (2.05, -1.70, .46), .245, .215, '#7A5A38', wob=.12, seg=3)
    with tint(mb, '#C9A870'): lathe(mb, [(.175, .0, .9), (.10, .012, 1.05), (.004, .015, .85)], ENDS[0], c=(2.05, -1.70, .46), n=L3(14, 9, 6))
    for i in range(L3(7, 4, 0)):
        a = 6.2832*i/7+.3; an_log(mb, R, (2.05+.20*math.cos(a), -1.70+.20*math.sin(a), .20), (2.05+.42*math.cos(a), -1.70+.42*math.sin(a), -.03), .055, .018, '#5F4630', seg=1)
    axe(mb, R, (2.07, -1.70, .45), 14, 9, .80)
    boxes.append(((1.80, -1.95, -.2), (2.30, -1.45, .48)))
    # graticcio di assi a terra e paletti
    for i in range(5):
        an_board(mb, R, (2.90+i*.035, -1.95+i*.19, .045+R.uniform(-.008, .008)), (1.20+R.uniform(-.2, .2), .16, .045), R.choice(('#6E5338', '#5F4630', '#7C5E3E')), rz=.30+R.uniform(-.05, .05))
    for x in (2.60, 3.15): an_log(mb, R, (x-.15, -1.55, .085), (x+.18, -2.05, .085), .035, col=AN_DARK, seg=2)
    # terreno battuto, pozze di fango, canne tagliate
    for x, y, rx, ry, h, col in ((-.2, .1, 2.6, 1.55, .030, '#5C4A30'), (-1.6, -.9, 1.5, .9, .045, '#53432C'), (.9, -1.15, 1.5, 1.0, .050, '#4A3C28'), (2.0, .25, 1.0, 1.1, .040, '#564630')):
        mound(mb, R, x, y, rx, ry, h, col)
    an_litter(mb, R, -.3, -.75, 2.7, 1.35, 260); an_litter(mb, R, -1.6, .2, 1.3, .8, 70)
    for _ in range(L3(20, 9, 3)):
        x, y = R.uniform(-2.6, 2.6), R.uniform(-1.9, 1.0)
        an_pebble(mb, R, x, y, .0, R.uniform(.08, .2), R.uniform(.08, .17), R.uniform(.03, .07), R.choice(('#6A5A40', '#5A4A34', '#7A7466')))
    for x, y, a in ((.55, -1.30, .4), (-.75, -1.05, 2.3), (1.55, -1.05, 1.1)):
        an_log(mb, R, (x, y, .065), (x+.55*math.cos(a), y+.55*math.sin(a), .068), .022, col=R.choice(AN_REED), seg=2)
    reeds(mb, R, [(-3.3, .9), (-3.15, 1.55), (-2.8, 2.25), (-1.9, 2.3), (-.9, 2.35), (.2, 2.3), (1.3, 2.3), (2.3, 1.65), (3.0, .65), (3.45, -.1), (-3.45, -.2)], 1.5)
    an_cattails(mb, R, [(-3.4, 1.25), (-.4, 2.45), (2.0, 2.05), (-3.35, -1.35)], 1.6)
    tufts(mb, R, [(-3.1, -1.55), (-2.2, -1.75), (-.55, 1.62), (.35, 1.55), (1.05, 1.45), (-2.95, .55), (3.4, -1.2), (.2, -2.0)], .8)
    return mb, boxes


DET_ANGOLI = {f.__name__: f for f in (marsh_corner_understilt, marsh_corner_shrine, marsh_corner_reedshelter)}
