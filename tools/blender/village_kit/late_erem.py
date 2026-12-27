"""Eight Vales, eremo del ciglio (tavola eight-vales-estensione-4-eremo): terrazza lastricata con l'angolo crollato, casa del campanaro,
ponte di funi che pende e sperone con la scala lungo la parete. Fronte verso -Y (sud), quota 0 = lastricato, metri.
Riusa er_ (eight_retreat), el_ (eight_land), es_ (eight_signs), eg_ (eight_goods), ek_ (eight_nooks). Nomi interni col prefisso _erem_."""
_EREM_FLAGS = ('#A6A8B0', '#8F96A6', '#B6B0A6', '#9AA0AC', '#A8A298', '#8790A4')
_EREM_ROCK = ('#8791A6', '#7A849C', '#959CAB', '#8C909C')
# quota del terreno sotto i bordi (rispetto al lastricato, 114,25): (posizione lungo il lato, quota)
_EREM_EAST = ((-7.5, -8.2), (-5.5, -7.4), (-3.5, -6.8), (-1.5, -5.9), (.5, -4.7), (2.5, -3.1), (4.5, -1.3), (7.5, -.3))
_EREM_SOUTH = ((-10, -1.6), (7, -1.6), (8.2, -2.4), (9, -4.6), (10.5, -7.4))
_EREM_WEST = ((-7.5, -1.6), (-4, -.8), (0, -.45), (7.5, -.3))
_EREM_EDGE = ((5.0, -7.5), (6.4, -6.9), (7.1, -5.7), (8.7, -5.3), (10.5, -4.7))        # orlo del lastricato dove il balcone e' caduto


def _erem_at(table, x):
    if x <= table[0][0]: return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if x <= b: return lerp(p, q, (x-a)/(b-a))
    return table[-1][1]


def _erem_ground(x, y):
    """Prato e pendio sotto l'angolo di sud-est (rispetto al lastricato)."""
    return -.97+.225*(y+5) if x < 7 else -.97+.225*(y+5)-.62*(x-7) if x < 8 else -1.6+.26*(y+5)-2.28*(x-8)


def _erem_edge_y(x):
    """Limite sud del lastricato intero."""
    return -7.5 if x < _EREM_EDGE[0][0] else _erem_at(_EREM_EDGE, x)


def _erem_slab(mb, S, ring, z, th=.10, col=None, bev=.05, k=None):
    """Lastrone poligonale (anello antiorario visto dall'alto) con lo spigolo consumato."""
    ring = [Vector((x, y, 0)) for x, y in ring]; ctr = sum(ring, Vector())/len(ring); n = len(ring)
    r = S.choice(S_PAINT); k = k or S.uniform(.84, 1.08); col = col or S.choice(_EREM_FLAGS)
    tilt = (S.uniform(-.010, .010), S.uniform(-.010, .010))
    far = max((p-ctr).length for p in ring)
    rows = [(0., -th, .55), (0., -bev*.6, .86), (bev, 0., 1.05)] if C.lod == 0 else [(0., -th, .6), (0., 0., 1.0)]
    vs, us, ks = [], [], []
    for inset, dz, kk in rows:
        for p in ring:
            q = p+(ctr-p)*min(.4, inset/max(.1, (p-ctr).length)); d = q-ctr
            vs.append((q.x, q.y, z+dz+d.x*tilt[0]+d.y*tilt[1])); us.append(uv(r, .5+.46*d.x/far, .5+.46*d.y/far)); ks.append(k*kk)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]+[tuple((len(rows)-1)*n+i for i in range(n))]
    with tint(mb, col): mb.add(vs, F, us, ks, smooth=False)


def _erem_paving(mb, S, x0, x1, y0, y1, z, step, inside, gap=.022):
    """Lastricato a pietre irregolari: reticolo storto, qualche lastra doppia."""
    nx, ny = round((x1-x0)/step), round((y1-y0)/step); w, d = (x1-x0)/nx, (y1-y0)/ny
    P_ = {}
    for i in range(nx+1):
        for j in range(ny+1):
            jx = 0 if i in (0, nx) else S.uniform(-.24, .24)*w; jy = 0 if j in (0, ny) else S.uniform(-.24, .24)*d
            P_[i, j] = (x0+i*w+jx+(.32*w*(j % 2) if 0 < i < nx else 0), y0+j*d+jy)
    done = set()
    for i in range(nx):
        for j in range(ny):
            if (i, j) in done: continue
            ring = [P_[i, j], P_[i+1, j], P_[i+1, j+1], P_[i, j+1]]
            if i < nx-1 and S.random() < .20: ring = [P_[i, j], P_[i+1, j], P_[i+2, j], P_[i+2, j+1], P_[i+1, j+1], P_[i, j+1]]; done.add((i+1, j))
            cx, cy = sum(p[0] for p in ring)/len(ring), sum(p[1] for p in ring)/len(ring)
            if not inside(cx, cy): S.random(); continue
            far = max(math.hypot(p[0]-cx, p[1]-cy) for p in ring); q = 1-gap*1.6/far
            _erem_slab(mb, S, [(cx+(p[0]-cx)*q, cy+(p[1]-cy)*q) for p in ring], z+S.uniform(-.008, .006))


def _erem_crag(mb, S, prof, seed, n, m, top=True, moss=.62, z_moss=-12.):
    """Rupe scolpita: anelli attorno a un asse che si sposta. prof = [(z, x, y, rx, ry)] dal basso in alto.
    Facce verticali larghe come nelle tavole, strati con cengia, spigoli chiari, muschio sui piani."""
    n, m = L3(n, int(n*.6), int(n*.34)), L3(m, int(m*.6), int(m*.32)); z0, z1 = prof[0][0], prof[-1][0]
    nc = 13; cuts = [(2*math.pi*(i+S.uniform(-.32, .32))/nc, S.uniform(.82, .97)) for i in range(nc)]
    cols = []                                                                           # ogni colonna ha i suoi strati, che sporgono o rientrano
    for i in range(nc):
        zz = [z1]
        while zz[-1] > z0: zz.append(zz[-1]-S.uniform(1.5, 4.2))
        cols.append((zz, [0 if q == 0 else S.uniform(-.09, .08) for q in zz[:1]+zz[1:]], [S.randrange(4) for _ in zz], [S.uniform(.86, 1.10) for _ in zz]))

    def block(a, z):
        c = min(range(nc), key=lambda i: cuts[i][1]/max(.05, math.cos(a-cuts[i][0]))); zz = cols[c][0]
        return c, next((i for i in range(len(zz)-1) if z > zz[i+1]), len(zz)-2)

    def ring(z):
        for a, b in zip(prof, prof[1:]):
            if z <= b[0]: t = (z-a[0])/(b[0]-a[0]); return [lerp(p, q, t) for p, q in zip(a[1:], b[1:])]
        return prof[-1][1:]

    def pt(a, z, last=False):
        x, y, rx, ry = ring(z)
        c, i = block(a, z); zz = cols[c][0]; f = (zz[i]-z)/(zz[i]-zz[i+1])
        two = sorted(h/max(.05, math.cos(a-b)) for b, h in cuts); near = min(1., two[0]); edge = max(0., 1-(two[1]-two[0])/.05)
        tw = n3((math.cos(a)*1.4+seed, math.sin(a)*1.4, z*.07), 1.); fine = n3((math.cos(a)*5+seed, math.sin(a)*5, z*.6), 1.)
        r = near*(1+.13*tw+.028*fine+(cols[c][1][i] if z1-z > .8 else 0)+.035*(f-.5))-.07*edge*(z1-z > .5)
        return Vector((x+math.cos(a)*rx*r, y+math.sin(a)*ry*r, z)), 1-edge
    rows, cr = [], []
    zs = [lerp(z0, z1, j/m) for j in range(m+1)]
    for j, z in enumerate(zs):
        line = [pt(2*math.pi*(i+.5*(j % 2))/n, z) for i in range(n)]; rows.append([p for p, _ in line]); cr.append([c for _, c in line])
    x, y = prof[-1][1:3]
    o = getattr(mb, 't', None); mb.t = None
    clean = [S_PAINT[q] for q in (0, 2, 3, 6)]; moss_ = [hx(c) for c in EL_MOSS]; stone = [hx(c) for c in _EREM_ROCK]

    def face(p, c, up=False):
        nn = (p[1]-p[0]).cross(p[2]-p[0])
        if nn.length < 1e-8: return
        nn.normalize(); mid = (p[0]+p[1]+p[2])/3; cx, cy = ring(mid.z)[:2]
        if nn.dot(mid-Vector((cx, cy, mid.z-(1 if up else 0)))) < 0: p = [p[0], p[2], p[1]]; nn = -nn
        wob = n3((mid.x*.55+seed, mid.y*.55, mid.z*.55), 1.)
        q_, i_ = block(math.atan2((mid.y-cy)/ring(mid.z)[3], (mid.x-cx)/ring(mid.z)[2]), mid.z); band = stone[cols[q_][2][i_]]; rk = clean[(q_+i_) % 4]
        k = (.84+.24*max(0, nn.z)+.10*nn.x-.08*nn.y+.07*wob)*cols[q_][3][i_]-.20*max(0, .75-c)
        cc = band
        g = 0 if mid.z < z_moss else max(0, min(1, (nn.z+.55*n3((mid.x*.8, mid.y*.8, mid.z*.5+seed), 1.)-moss)/.45))       # muschio sfumato sui piani
        if g: cc = tuple(lerp(p_, q_c, g*.9) for p_, q_c in zip(band, moss_[int(abs(wob)*13) % 3]))
        ax = max(range(3), key=lambda q: abs(nn[q])); ia, ib = [q for q in range(3) if q != ax]
        us = [uv(rk, .04+.92*tri_wave(v[ia]*.15+q_*.37+i_*.61), .04+.92*tri_wave(v[ib]*.15+q_*.23+i_*.47)) for v in p]
        mb.add(p, [(0, 1, 2)], us, [tuple(min(1, max(0, q*k)) for q in cc)]*3, smooth=False)
    for j in range(m):
        for i in range(n):
            a, b, c, d = (j, i), (j, (i+1) % n), (j+1, (i+1) % n), (j+1, i)
            for t in ((a, b, d), (b, c, d)) if j % 2 == 0 else ((a, b, c), (a, c, d)): face([rows[q][w] for q, w in t], min(cr[q][w] for q, w in t))
    if top:
        c = Vector((x, y, z1+.02))
        mids = [rows[-1][i].lerp(c, .5)+Vector((0, 0, .04*n3((i*1.3, seed, 0), 1.))) for i in range(n)]
        for i in range(n):
            q = (i+1) % n
            for t in ((rows[-1][i], rows[-1][q], mids[q]), (rows[-1][i], mids[q], mids[i]), (mids[i], mids[q], c)): face(list(t), 1., True)
    mb.t = o


def _erem_parapet(mb, S, p, q, h=.82, broken=None, z=0.):
    """Muretto a due corsi con copertina; broken(u) = altezza rimasta."""
    el_wall(mb, S, p, q, z, z+h-.14, .40, .32, (.45, .85), top=broken)
    a, b = Vector((*p, 0)), Vector((*q, 0)); L = (b-a).length; n = max(1, round(L/.95)); ang = math.degrees(math.atan2(b.y-a.y, b.x-a.x))
    for i in range(n):
        u = (i+.5)/n
        if broken and broken(u*L) < h: S.random(); continue
        c = a.lerp(b, u); el_block(mb, S, (c.x, c.y, z+h-.06), (L/n-.02, .52, .15), ang+S.uniform(-1.5, 1.5), S.choice(_EREM_FLAGS), .07)


@er_slate
def mountain_erem_terrace(_):
    """Terrazza dell'eremo, 20,5 x 15 m: lastricato su muri di sostegno che scendono fino al pendio, scalinata a sud, varco del ponte a est, angolo di sud-est crollato."""
    mb = MB(); S, R = el_rng('mountain_erem_terrace'); es_anchor(mb, R, (0, 0, .01))
    X0, X1, Y0, Y1 = -10., 10.5, -7.5, 7.5; sx0, sx1 = -5.6, -2.4                           # vano della scala
    keep = lambda x, y: y > _erem_edge_y(x)+.35*(x > 4.6)
    # terra e riempimento
    for a, b, c, d, z in ((X0+.3, 5.0, Y0+.3, Y1-.2, -2.0), (5.0, 6.9, -5.7, Y1-.2, -2.4), (6.9, X1-.35, -4.9, Y1-.2, -7.8)): el_core(mb, ((a+b)/2, (c+d)/2, (z-.085)/2), (b-a, d-c, -.085-z), '#6E7050')
    _erem_paving(mb, S, X0+.35, X1-.38, Y0+.35, Y1-.1, 0., L3(1.02, 1.3, 2.3), keep)
    # cordolo di conci lunghi lungo il bordo sud
    x = X0
    while x < 4.8:
        w = S.uniform(1.0, 1.7)
        if x+w > sx0 and x < sx1: x = sx1 if x >= sx0-.3 else x; w = max(.5, sx0-x) if x < sx0 else w
        w = min(w, 5.0-x)
        if w > .2: el_block(mb, S, (x+w/2, Y0+.20, -.05), (w-.02, .46, .16), S.uniform(-1, 1), S.choice(_EREM_FLAGS), .06)
        x += w
    for i in range(4): el_block(mb, S, (lerp(sx0, sx1, (i+.5)/4), Y0+.22, -.055), ((sx1-sx0)/4-.02, .52, .12), 0, S.choice(_EREM_FLAGS), .04)
    # muri di sostegno
    big = dict(course=.46, wd=(.65, 1.25))
    el_wall(mb, S, (X0, Y0+.1), (sx0, Y0+.1), -2.1, -.10, .5, **big); el_wall(mb, S, (sx1, Y0+.1), (5.1, Y0+.1), -2.1, -.10, .5, **big)
    pts = list(_EREM_EDGE)
    for p, q in zip(pts, pts[1:]):                                                      # il muro strappato: la sommita' e' rotta
        lo = min(_erem_at(_EREM_SOUTH, p[0]), _erem_at(_EREM_SOUTH, q[0]))-.6
        el_wall(mb, S, p, q, lo, -.08, .55, top=lambda u: -.12-.5*abs(n3((u*1.7, p[0], 0), 1.)), **big)
    el_wall(mb, S, (X1-.1, -4.7), (X1-.1, Y1), -8.0, -.10, .55, skip=lambda u, z: z < _erem_at(_EREM_EAST, u-4.7)-.7, **big)
    el_wall(mb, S, (X0+.1, Y1), (X0+.1, Y0), -1.9, -.10, .45, skip=lambda u, z: z < _erem_at(_EREM_WEST, 7.5-u)-.5, **big)
    el_wall(mb, S, (X1, Y1-.1), (X0, Y1-.1), -.8, -.06, .35, course=.36, wd=(.6, 1.1), cheap=True)
    # contrafforti a scarpa sul vuoto e rocce affioranti ai piedi
    for y in (-1.3, 3.0):
        zg = _erem_at(_EREM_EAST, y)
        for i in range(max(2, int(-zg/.75))): z = -.55-i*.75; el_block(mb, S, (X1+.12+i*.13, y, z), (.75+i*.22, 1.25+i*.04, .72), S.uniform(-3, 3), None, .08)
    for x, y, z, r in ((11.0, -3.6, -7.2, 1.3), (11.1, 1.0, -5.4, 1.2), (10.9, -5.6, -7.4, 1.5), (9.0, -6.6, -4.9, 1.1), (11.0, 5.2, -1.8, .9)): el_rock(mb, S, (x, y, z), (r, r*.9, r*.8), S.uniform(0, 180), moss=.55, tilt=22)
    # muretto: nord-est chiuso, aperto al ponte, spezzato verso il crollo
    _erem_parapet(mb, S, (X1-.3, Y1), (X1-.3, -1.75))
    _erem_parapet(mb, S, (X1-.3, -4.25), (X1-.3, -4.75), broken=lambda u: .4)
    _erem_parapet(mb, S, (sx1+.25, Y0+.25), (4.3, Y0+.25), broken=lambda u: 1.2 if u < 4.6 else .85-.75*(u-4.6)/2.0)
    _erem_parapet(mb, S, (X0, Y0+.25), (sx0-.25, Y0+.25)); _erem_parapet(mb, S, (X0+.25, -2.6), (X0+.25, Y0)); _erem_parapet(mb, S, (X0+.25, Y1), (X0+.25, .6))
    # scalinata a sud: 15 gradini fino al sentiero
    n, rise, tread = 15, 2.7/15, .325
    ramp = er_stair(mb, S, (sx0+sx1)/2, Y0+.12, sx1-sx0-.5, n, rise, tread, z0=-2.7); ramp = ((ramp[0][0], ramp[0][1], -3.2), (ramp[1][0], Y0, 0), -2.7, 0.)
    for sg in (sx0+.02, sx1-.02):
        for i in range(0, n, 2):
            y = Y0+.12-(i+1)*tread; zt = -rise*(i+.5)+.16; el_block(mb, S, (sg, y, (zt-3.0)/2), (.42, 2*tread+.01, zt+3.0), 0, None, .05)
    for x in (sx0-.05, sx1+.05):                                                        # pilastrini in testa alla scala, con la lanterna di pietra
        el_block(mb, S, (x, Y0+.25, .50), (.56, .56, 1.0), 0, None, .05); el_block(mb, S, (x, Y0+.25, 1.05), (.72, .72, .14), 0, S.choice(_EREM_FLAGS), .05)
        es_rev_at(mb, x, Y0+.25, 1.12, ((.20, 0, .8), (.24, .10, 1.), (.12, .20, .9), (.14, .30, 1.), (0, .42, 1.1)), L3(10, 8, 5), '#7E879C')
    with put(mb, 0, 0, 0, -90): er_stair(mb, S, 1.0, X0+.12, 2.5, 3, .2, .36, z0=-.6)               # tre gradini a ovest, verso la sorgente e l'orto
    # balcone di legno: tre travi spezzate che sporgono, un pezzo di tavolato che pende
    for x, y, a, L in ((7.6, -5.4, -72, 2.4), (8.7, -5.0, -78, 1.7), (9.7, -4.7, -84, 2.9)):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); p = Vector((x, y+.6, -.30)); q = p+d*L+Vector((0, 0, -.10*L))
        es_beam2(mb, R, p, q, .20, .24, ER_DARK); el_splinter(mb, R, q, (d+Vector((0, 0, -.1))).normalized(), .17)
    for i in range(6): es_beam2(mb, R, (7.55+.05*i, -5.75-.24*i, -.17-.05*i), (9.1+S.uniform(-.5, .5)-.10*i, -5.55-.24*i, -.18-.07*i), .20, .05, S.choice(('#86603C', '#7A5636', '#9A6C42')))
    es_beam2(mb, R, (8.4, -5.0, -2.6), (8.9, -6.5, -.62), .15, .17, ER_WOOD)               # saetta che regge ancora
    # lastre scivolate e frana
    for x, y, z, rx, ry, rz_, s in ((6.2, -7.2, -.35, 14, 10, 12, 1.0), (7.3, -6.3, -.45, 20, 14, 30, .9), (6.9, -7.7, -1.15, 26, 8, -20, 1.1), (8.3, -7.1, -1.9, 32, 24, 40, .9), (9.4, -6.9, -3.6, 38, 30, 15, 1.0), (7.9, -8.5, -2.0, 24, 18, 70, .8), (10.2, -8.0, -5.4, 40, 36, 5, .9), (5.4, -8.0, -1.3, 10, 4, 25, .8)):
        el_block(mb, S, (x, y, z), (1.15*s, .85*s, .13), rz_, S.choice(_EREM_FLAGS), .16, rx=rx, ry=ry)
    for _i in range(L3(34, 20, 8)):
        x = S.uniform(5.6, 11.4); y = S.uniform(-9.0, -5.9); zg = _erem_ground(x, y)-.08; q = S.uniform(.22, .7)
        el_block(mb, S, (x, y, zg+q*.2), (q*1.3, q, q*.7), S.uniform(0, 180), None, .22, rx=S.uniform(-25, 25), ry=S.uniform(-25, 35))
    # corda e pali davanti al vuoto: chi vive qui l'ha chiuso
    posts = [(4.7, -6.85), (5.9, -6.05), (6.8, -5.0), (8.4, -4.55), (9.75, -4.25)]
    for x, y in posts:
        es_tube(mb, [(x, y, -.2), (x+S.uniform(-.04, .04), y, 1.02)], [.085, .070], ER_WOOD, L3(8, 6, 4), smooth=False); es_lash(mb, (x, y, .84), 'z', .078, .078, 3, .020)
    for (a, b), (c, d) in zip(posts, posts[1:]):
        for z, sag in ((.86, .16), (.45, .10)): es_rope(mb, [(lerp(a, c, t), lerp(b, d, t), z-sag*4*t*(1-t)) for t in (0, .25, .5, .75, 1)], .022)
        es_tassel(mb, R, (lerp(a, c, .5), lerp(b, d, .5), .70), .15, .035)
    # verde nei giunti, ai piedi dei muri e sul ciglio
    spots = [(X0+.7, S.uniform(-7, 7), 0) for _ in range(7)]+[(S.uniform(-9.5, 9.8), Y1-.4, 0) for _ in range(12)]+[(X1-.8, S.uniform(-1.5, 7), 0) for _ in range(7)]
    el_grass(mb, R, spots+[(S.uniform(-9, 9), S.uniform(-4, 6), 0) for _ in range(14)]+[(p[0]+S.uniform(-.5, .5), p[1]+S.uniform(0, .5), 0) for p in _EREM_EDGE for _ in range(3)], 1.0)
    el_grass(mb, R, [(S.uniform(X0, 5), Y0-S.uniform(.3, .6), -1.6) for _ in range(12)], 1.5)
    el_moss(mb, R, [(x+S.uniform(-.3, .3), y+S.uniform(-.2, .2), .01) for x, y, _z in spots]+[(p[0], p[1]+.25, 0) for p in _EREM_EDGE]+[(X1+.18, S.uniform(-4, 6), -S.uniform(.4, 1.2)) for _ in range(10)], (.10, .24))
    for x, y, s in ((-9.3, 6.7, .8), (9.5, 6.6, .75), (-9.2, -6.8, .6), (3.6, -7.9, .7), (-7.0, -8.0, .8)): el_bush(mb, R, (x, y, 0 if y > -7.5 else -1.6), s)
    t = .9
    col = [((X0, -4.7, -2.), (X1, Y1, 0)), ((X0, Y0, -2.), (5.0, -4.7, 0)), ((5.0, -6.2, -2.), (6.6, -4.7, 0)), ((6.6, -5.2, -2.), (8.7, -4.7, 0)), ((X1-.6, -4.7, -8), (X1+.15, Y1, -.1)), ramp, ((X0-1.1, -2.25, -.9), (X0, .25, 0), -.6, 0., 'x'),
           ((X1-.55, -1.75, 0), (X1, Y1, t)), ((X1-.55, -4.8, 0), (X1, -4.2, t)), ((sx1+.2, Y0, 0), (4.6, Y0+.5, t)), ((X0, Y0, 0), (sx0-.2, Y0+.5, t)), ((X0, Y0, 0), (X0+.5, -2.6, t)), ((X0, .6, 0), (X0+.5, Y1, t))]
    col += [((sg-.21, ramp[0][1], -3.), (sg+.21, Y0+.1, 0), -2.7+.2, .2) for sg in (sx0+.02, sx1-.02)]
    col += [((x-.3, Y0-.05, 0), (x+.3, Y0+.55, 1.2)) for x in (sx0-.05, sx1+.05)]
    for (a, b), (c, d) in zip(posts, posts[1:]): col.append(('mesh', *_erem_fence(a, b, c, d, 1.05)))
    return mb, col



# profilo del prato lungo l'arrivo: (y dal piede, quota, x) ogni due metri circa
_EREM_CLIMB = ((-1.4, -.48, -.72), (0, .44, -.55), (1.0, 1.08, -.45), (2.2, 1.74, -.35), (4.1, 2.68, -.05), (6.1, 3.68, .15), (8.1, 4.58, .3), (10.1, 5.30, .42), (12.1, 5.85, .48), (14.1, 6.32, .5), (16.2, 6.76, .5))


@er_slate
def mountain_erem_path(_):
    """Salita all'eremo sul prato: 16 m, gradini fitti dove e' ripido e larghi in cima; pietre di bordo, muschio, ciuffi. Origine al piede, sale verso +Y."""
    mb = MB(); S, R = el_rng('mountain_erem_path'); es_anchor(mb, R, (0, 0, .02)); P_ = _EREM_CLIMB; B, H = P_[0][1], P_[-1][1]
    yz = [(z, y) for y, z, _x in P_]; xs = [(y, x) for y, _z, x in P_]; n = 37; rise = (H-B)/n
    for i in range(n):
        y0, y1 = _erem_at(yz, B+i*rise), _erem_at(yz, B+(i+1)*rise); y, z, d = (y0+y1)/2, B+(i+.75)*rise+.02, y1-y0; th = .34 if i > 13 else .72; w = 2.15+S.uniform(-.12, .30); xc = _erem_at(xs, y)+S.uniform(-.06, .06); q = L3(3, 2, 1)
        cut = sorted(S.uniform(.25, .75) for _ in range(q-1)) if q < 3 else [S.uniform(.25, .42), S.uniform(.58, .75)]
        for a, b in zip([0]+cut, cut+[1]): el_block(mb, S, (xc-w/2+(a+b)/2*w, y+S.uniform(-.03, .03), z-th/2), ((b-a)*w-.03, d+.10, th), S.uniform(-2.5, 2.5), S.choice(_EREM_FLAGS), .08)
        for sg in (-1, 1):
            if S.random() < .42: el_rock(mb, S, (xc+sg*(w/2+S.uniform(.16, .34)), y, z-.10), [S.uniform(.17, .34)]*2+[S.uniform(.15, .28)], S.uniform(0, 180), moss=.5, cuts=8)
            if i % 2: el_grass(mb, R, [(xc+sg*(w/2+S.uniform(.1, .5)), y+S.uniform(-.3, .3), z-.2) for _ in range(3)], 1.2)
        if i % 2: el_moss(mb, R, [(xc+S.uniform(-1, 1), y0+.05, z-rise*.5)], (.07, .15))
    col = []
    for (a, p, x), (b, q, x2) in zip(P_, P_[1:]): col.append(((min(x, x2)-1.15, a-(.7 if a < 0 else 0), -1.9), (max(x, x2)+1.15, b, 0), p+.05-(.48 if a < 0 else 0), q+.05))
    return mb, col


def _erem_fence(a, b, c, d, h, z=0.):
    """Parete sottile di collisione fra due punti."""
    L = math.hypot(c-a, d-b); nx, ny = -(d-b)/L*.08, (c-a)/L*.08
    vs = [(x+s*nx, y+s*ny, z+zz) for x, y in ((a, b), (c, d)) for s in (-1, 1) for zz in (0, h)]
    return vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _erem_wall(mb, R, cx, cy, rz, w, z, H, wins=()):
    """Parete a telaio rosso su intonaco chiaro, tamponata dai due lati; wins: (x, larghezza) finestre a grata con la carta accesa."""
    with put(mb, cx, cy, z, rz):
        er_w(mb, R, (0, .03, H/2), (w, .10, H), ER_CREAM, 2)
        n = max(1, round(w/1.15))
        for i in range(n+1): es_wood(mb, R, (-w/2+i*w/n, -.01, H/2), (.15, .20, H), ES_RED, 2)
        for zz in (.09, .82, H-.09): es_wood(mb, R, (0, -.02, zz), (w+.10, .17, .14), ES_RED, 0)
        for x, ww in wins:
            es_glow(mb, [(x-ww/2, -.045, 1.06), (x+ww/2, -.045, 1.06), (x+ww/2, -.045, 1.84), (x-ww/2, -.045, 1.84)], [(0, 1, 2, 3)], [.55, .55, .8, .8], [(1., .72, .36)]*4)
            for i in range(6): er_w(mb, R, (x-ww/2+i*ww/5, -.07, 1.45), (.035, .04, .80), ER_DARK, 2)
            for zz in (1.04, 1.45, 1.86): er_w(mb, R, (x, -.08, zz), (ww+.10, .06, .05), ER_DARK, 0)


@er_slate
def mountain_erem_hall(R):
    """Casa del campanaro: sala rossa con le porte aperte, altare e stuoia al centro, giaciglio a sinistra, cassa e vasi a destra, tetto d'ardesia a due livelli."""
    mb = MB(); S, _ = el_rng('mountain_erem_hall')
    X, Y, Z, H = 2.75, 1.85, .45, 2.55; top = Z+H; yb = Y
    er_base(mb, S, -X-.35, X+.35, -Y-.95, Y+.30, Z-.02, flags=False)
    _erem_paving(mb, S, -X-.33, X+.33, -Y-.93, -Y+.02, Z, .8, lambda x, y: True)
    ramp = er_stair(mb, S, 0, -Y-.93, 2.5, 3, Z/3, .34)
    k = L3(18, 10, 5)                                                                   # assito
    for i in range(k): er_w(mb, R, (0, lerp(-Y+.05, Y-.05, (i+.5)/k), Z-.02), (2*X-.1, (2*Y-.1)/k-.012, .05), ('#9A6C42', '#8E6440', '#A67648')[i % 3], 0)
    _erem_wall(mb, R, 0, yb, 180, 2*X, Z, H)
    for sg in (-1, 1):
        _erem_wall(mb, R, sg*X, 0, 90*sg, 2*Y, Z, H, ((0, .95),))
        _erem_wall(mb, R, sg*(X+.98)/2, -Y, 0, X-.98, Z, H, ((0, .85),))
        for y in (-Y-.72,): er_post(mb, R, S, sg*X, y, Z, H, .20)
        er_post(mb, R, S, sg*1.02, -Y, Z, H, .20, foot=False); er_post(mb, R, S, sg*1.15, -Y-.72, Z, H, .18)
        # porte a due ante aperte in fuori, grata in alto e pannello in basso
        with put(mb, sg*.93, -Y-.10, Z, -sg*68):
            c = sg*-.45
            for x in (c-.41, c+.41): er_w(mb, R, (x, 0, 1.03), (.09, .07, 2.06), ES_RED, 2)
            for z in (.05, .85, 2.02): er_w(mb, R, (c, 0, z), (.90, .07, .10), ES_RED, 0)
            er_w(mb, R, (c, 0, .45), (.76, .035, .74), '#9A3222', 2)
            for i in range(5): er_w(mb, R, (c-.30+i*.15, 0, 1.43), (.028, .035, 1.1), ER_DARK, 2)
            for z in (1.15, 1.45, 1.75): er_w(mb, R, (c, 0, z), (.76, .035, .028), ER_DARK, 0)
            es_ring(mb, (c-sg*.33, -.06, 1.0), .055, .012, ES_BRONZE)
    es_wood(mb, R, (0, -Y, Z+2.26), (2.1, .20, .24), ES_RED, 0, chips=3); er_w(mb, R, (0, -Y, Z+2.45), (1.9, .10, .16), ER_CREAM, 0)
    es_wood(mb, R, (0, -Y-.72, top-.10), (2*X+.7, .18, .22), ES_RED, 0, chips=6)
    for sg in (-1, 1):
        es_wood(mb, R, (sg*X, -.30, top-.02), (.17, 2*Y+1.5, .18), ES_RED, 1)
        for x in (sg*X, sg*1.15): es_beam2(mb, R, (x, -Y-.68, top-.62), (x+(-sg if x == sg*X else sg)*.45, -Y-.72, top-.16), .10, .11, ES_RED)
    es_plate(mb, R, (0, -Y-.84, top-.10), (.62, .04, .30), ES_BRONZE, rivets=((-.25, -.03, 0), (.25, -.03, 0)))
    for i in range(L3(11, 7, 0)): x = lerp(-X-.5, X+.5, i/L3(10, 6, 1)); es_bar(mb, (x, -Y-1.55, top-.12+(.14 if abs(x) > X+.4 else 0)), (x, -Y+.1, top+.42), .07, .09, ER_WOOD)     # travicelli della gronda: i due in testa seguono la falda che si alza
    # tetto: falda bassa sul portico, sopra il colmo a due falde
    def pent(u, v): e = 2*u-1; return Vector((e*(X+.95-.22*v), -Y-1.62+1.45*v, top-.10+.66*v**1.25+.30*abs(e)**3*(1-v)))
    er_tiles(mb, R, pent, 17, 4)
    for u in (0, 1): es_tube(mb, [pent(u, i/4)+Vector((0, 0, .05)) for i in range(5)], .075, ER_BOARD, L3(6, 5, 3))
    es_wood(mb, R, (0, -Y-.10, top+.62), (2*X+1.1, .20, .22), ES_RED, 0)
    er_w(mb, R, (0, -Y+.02, top+.25), (2*X, .10, .7), ER_CREAM, 0); er_w(mb, R, (0, Y-.02, top+.25), (2*X, .10, .7), ER_CREAM, 0)
    for sg in (-1, 1): er_w(mb, R, (sg*X, 0, top+.25), (.10, 2*Y, .7), ER_CREAM, 1); es_wood(mb, R, (sg*X, 0, top+.52), (.16, 2*Y+.3, .18), ES_RED, 1)
    er_gable(mb, R, X+.70, Y+.72, top+.48, top+2.25, 17, 8)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top+.55, rz): tri_front(mb, R, Y, 1.42, col=ER_CREAM, wood=ES_RED)
    # dentro: altare in asse, rotolo dipinto, incenso, candele
    es_wood(mb, R, (0, yb-.42, Z+.40), (1.35, .50, .80), '#7A4A30', 0); es_wood(mb, R, (0, yb-.42, Z+.84), (1.55, .62, .09), ES_RED, 0, chips=2)
    er_w(mb, R, (0, yb-.12, Z+1.62), (.72, .02, 1.25), '#E9DCBC', 2)
    for (a, b), (c, d) in zip(((-.24, 1.30), (-.10, 1.70), (0, 1.50), (.13, 1.92)), ((-.10, 1.70), (0, 1.50), (.13, 1.92), (.26, 1.32))): es_bar(mb, (a, yb-.14, Z+b), (c, yb-.14, Z+d), .035, .012, '#4A4A56')
    for z in (Z+.99, Z+2.26): es_tube(mb, [(-.44, yb-.13, z), (.44, yb-.13, z)], .035, ER_DARK, L3(7, 5, 3))
    es_rev_at(mb, 0, yb-.45, Z+.89, ((.10, 0, .8), (.17, .06, 1.), (.18, .13, 1.1), (.13, .15, .8), (0, .13, .6)), L3(12, 8, 6), ES_BRONZE)
    for x, h in ((-.52, .20), (-.40, .13), (.50, .17)):
        es_tube(mb, [(x, yb-.42, Z+.89), (x, yb-.42, Z+.89+h)], .032, '#EFE2C2', L3(7, 5, 4)); es_flame(mb, R, (x, yb-.42, Z+.89+h), .11, .035, 1)
    es_block(mb, R, (0, .25, Z+.045), (1.25, .85, .05), '#5E4A52', bev=.02); es_block(mb, R, (0, .30, Z+.115), (.55, .55, .11), '#A8472E', bev=.045)       # stuoia e cuscino
    # giaciglio
    es_wood(mb, R, (-X+.62, .35, Z+.16), (.95, 2.1, .16), '#7A5232', 1); es_block(mb, R, (-X+.62, .30, Z+.30), (.86, 1.95, .14), '#D9CDB0', bev=.05)
    es_block(mb, R, (-X+.62, -.10, Z+.385), (.92, 1.20, .09), '#3F5478', bev=.04); es_tube(mb, [(-X+.28, 1.12, Z+.42), (-X+.96, 1.12, Z+.42)], .11, '#E9DFC8', L3(9, 7, 5))
    # cassa, vasi, secchio, mantello appeso
    es_wood(mb, R, (X-.45, .95, Z+.26), (.60, 1.0, .50), '#8A3A28', 1, chips=3); es_plate(mb, R, (X-.77, .95, Z+.34), (.03, .16, .18), ES_BRASS)
    er_small(eg_minijar, mb, (X-.40, .10, Z), .15, .36, '#4E9478', EG_RED); er_small(eg_kettle, mb, R, (X-.45, 1.05, Z+.51), .12, '#4A4C56', '#3A3A42')
    es_cloth(mb, R, [(X-.13, -.55, Z+1.75), (X-.17, -.55, Z+1.2), (X-.16, -.55, Z+.55)], .55, '#8C5A34', sway=.02, across=(0, 1, 0), tail=False)
    for sg in (-1, 1):
        er_lamp(mb, R, sg*(X-.72), -Y-1.05, top+.05, 1.05); es_cloth(mb, R, [(sg*(X+.02), -Y-.86, top-.22), (sg*(X+.02), -Y-.90, top-.7), (sg*(X+.03), -Y-.88, top-1.35)], .20, '#B4371F', sway=.02)
    er_lamp(mb, R, .75, .55, top-.15, .9)
    er_bush(mb, R, (-X-.75, -Y-.35, -.05), .85, 60); er_bush(mb, R, (X+.70, -Y-.55, -.05), .75, 54)
    merge(mb, pot(R, .8, True), -1.75, -Y-1.35)
    el_moss(mb, R, [(S.uniform(-X, X), -Y-.97, S.uniform(.05, .35)) for _ in range(9)], (.07, .15)); es_grass(mb, R, [(sg*(X+.42), y) for sg in (-1, 1) for y in (-2.4, -1.2, .2, 1.5)], .9)
    t = .10
    col = [((-X-.35, -Y-.95, -.3), (X+.35, Y+.30, Z)), ramp, ((-X-t, Y-t, Z), (X+t, Y+t, top)), ((-.80, yb-.72, Z), (.80, yb-.1, Z+.9)), ((-X, -.70, Z), (-X+1.1, 1.4, Z+.42)), ((X-.75, .40, Z), (X, 1.5, Z+.52))]
    for sg in (-1, 1):
        a, b = sorted((sg*(X-t), sg*(X+t))); col.append(((a, -Y, Z), (b, Y, top)))
        a, b = sorted((sg*.92, sg*(X+t))); col.append(((a, -Y-t, Z), (b, -Y+t, top)))
        for x in (sg*X, sg*1.15): col.append(((x-.11, -Y-.83, Z), (x+.11, -Y-.61, top)))
    return mb, col


@er_slate
def mountain_erem_rope_bridge(R):
    """Ponte di funi 10,4 m lungo X che pende di mezzo metro: assi irregolari legate a due gomene, corrimano, pali infissi nella pietra, tiranti."""
    mb = MB(); L, W, D = 5.2, .78, .50; S = random.Random(5); es_anchor(mb, R, (0, 0, -.3))
    zd = lambda x: -D*(1-(x/L)**2); zh = lambda x: 1.12-(D+.18)*(1-(x/L)**2)
    n = L3(38, 26, 12); step = 2*L/n
    for i in range(n):
        x = -L+(i+.5)*step; a = math.degrees(math.atan(2*D*x/L**2))
        if i in (11, 26) and C.lod == 0: continue                                         # un'asse persa qua e la', il passo resta corto
        es_block(mb, R, (x, S.uniform(-.04, .04), zd(x)-.035), (step-.035, 2*W+S.uniform(-.10, .14), .065), S.choice(('#9A6C42', '#86603C', '#A67648', '#7E6248')), S.uniform(-2.2, 2.2), .05, .012, r=W_PAINT[1], ry=-a)
    m = L3(18, 11, 6); xs = [lerp(-L, L, i/m) for i in range(m+1)]
    for sg in (-1, 1):
        es_tube(mb, [(x, sg*(W-.10), zd(x)-.10) for x in xs], .05, '#A8804A', L3(7, 5, 4))
        es_tube(mb, [(x, sg*(W+.10), zh(x)) for x in xs], .042, '#C49A5C', L3(8, 6, 4), jit=.10); es_tube(mb, [(x, sg*(W+.07), (zd(x)+zh(x))/2) for x in xs], .022, '#C49A5C', L3(5, 4, 3))
        k = 12
        for i in range(1, k):
            x = lerp(-L, L, i/k); es_tube(mb, [(x, sg*(W+.10), zh(x)), (x, sg*(W-.02), zd(x)-.09)], .018, '#C49A5C', L3(5, 4, 3), caps=False)
            if C.lod == 0: es_knot(mb, (x, sg*(W+.10), zh(x)), .055)
            if i in (3, 6, 9): es_tassel(mb, R, (x, sg*(W+.10), zd(x)-.12), .24, .05)
        for x in (-L, L):
            py = sg*(W+.12); es_tube(mb, [(x, py, -.9), (x, py, .7), (x+S.uniform(-.03, .03), py, 1.50)], [.16, .145, .12], '#8A6442', L3(10, 8, 6), smooth=False, r=W_PAINT[1])
            es_rev_at(mb, x, py, 1.50, ((.16, 0, .8), (.16, .09, 1.1), (.08, .14, 1.), (0, .20, 1.2)), L3(10, 8, 6), ER_DARK)
            es_lash(mb, (x, py, 1.12), 'z', .14, .14, 5, .030); es_lash(mb, (x, py, .02), 'z', .16, .16, 3, .030)
            for q in range(3): es_slate(mb, R, (x+S.uniform(-.2, .2), py+sg*S.uniform(.05, .25), .02), (.30, .26, .20), S.uniform(0, 90))
            es_rope(mb, [(x, py, 1.12), (x+math.copysign(.85, x), py+sg*.30, .05)], .028)
    for x in (-L, L): es_wood(mb, R, (x, 0, -.10), (.30, 2*W+.4, .18), ER_DARK, 1)
    col = []; q = 6
    for i in range(q):
        a, b = lerp(-L, L, i/q), lerp(-L, L, (i+1)/q); col.append(((a, -W, -D-.35), (b, W, 0), zd(a), zd(b), 'x'))
        for sg in (-1, 1): y = sg*(W+.10); col.append(((a, y-.06, -D-.2), (b, y+.06, 0), zh(a)+.05, zh(b)+.05, 'x'))
    col += [((x-.16, sg*(W+.12)-.16, -.2), (x+.16, sg*(W+.12)+.16, 1.6)) for x in (-L, L) for sg in (-1, 1)]
    return mb, col


@er_slate
def mountain_erem_spur(_):
    """Sperone di roccia davanti alla terrazza: approdo del ponte a quota 0 (lato -X), scala lungo la parete sud, cima a +3 m. Le radici scendono 42 m nel pendio."""
    mb = MB(); S, R = el_rng('mountain_erem_spur'); es_anchor(mb, R, (0, 0, .02))
    _erem_crag(mb, S, [(-42, 4.4, 0, 10.5, 9.5), (-30, 3.8, 0, 8.6, 8.0), (-18, 3.0, .2, 6.9, 6.2), (-9, 2.5, .1, 5.9, 5.0), (-4, 2.3, 0, 5.5, 4.7), (-1.2, 2.1, 0, 5.6, 4.7), (-.06, 2.0, 0, 5.4, 4.5)], 3.1, 62, 52, moss=.46)
    _erem_crag(mb, S, [(-26, 2.6, 0, 6.0, 5.4), (-13, .9, 0, 4.3, 4.4), (-4, -.4, -.1, 3.1, 3.9), (-.05, -.5, -.1, 2.95, 3.9)], 6.7, 38, 24)
    _erem_crag(mb, S, [(-2.0, 4.1, 1.25, 3.0, 3.3), (1.2, 4.1, 1.2, 2.75, 2.75), (2.94, 4.1, 1.15, 2.6, 2.5)], 8.4, 34, 9, moss=.50)
    _erem_crag(mb, S, [(-2.5, 6.0, -2.0, 1.3, 1.5), (1.4, 6.05, -2.0, 1.15, 1.35), (2.94, 6.05, -1.95, 1.1, 1.3)], 5.2, 18, 8, moss=.50)
    # lastre dell'approdo e della cima
    _erem_paving(mb, S, -2.7, .4, -2.9, 2.3, .035, 1.0, lambda x, y: math.hypot((x+.5)/2.75, (y+.1)/3.5) < .97)
    _erem_paving(mb, S, 2.4, 6.6, -.9, 2.9, 2.99, .95, lambda x, y: math.hypot((x-4.1)/2.3, (y-1.15)/2.2) < .95)
    _erem_paving(mb, S, 5.35, 6.75, -2.95, -.7, 2.99, .8, lambda x, y: True)
    with put(mb, 0, 0, .03, -90): er_stair(mb, S, 2.12, 5.4, 1.55, 17, 3.0/17, .306)            # sale verso +X
    el_wall(mb, S, (.25, -2.88), (5.4, -2.88), 0, 2.9, .22, .34, (.45, .9), top=lambda u: .577*u-.02)
    # parete viva sopra l'approdo: massi che chiudono fra scala e cima
    for x, y, z, r in ((1.6, .1, .3, 1.0), (1.7, 1.9, .2, 1.1), (2.6, 3.2, .1, 1.0), (.9, 3.2, -.2, .8), (6.9, .4, 1.6, .9), (5.9, 3.4, 1.4, 1.0), (-1.6, 3.1, -.5, .6)): el_rock(mb, S, (x, y, z), (r, r*.85, r*.95), S.uniform(0, 180), moss=.5)
    # corda lungo la scala e sul ciglio
    def rope(P_):
        for x, y, z in P_: es_tube(mb, [(x, y, z-.25), (x, y, z+1.0)], [.08, .066], ER_WOOD, L3(8, 6, 4), smooth=False); es_lash(mb, (x, y, z+.82), 'z', .075, .075, 3, .02)
        for a, b in zip(P_, P_[1:]): es_rope(mb, [(lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)+.84-.5*t*(1-t)) for t in (0, .25, .5, .75, 1)], .022)
    stair = [(.1, -3.05, 0), (1.9, -3.05, 1.0), (3.7, -3.05, 2.03), (5.4, -3.08, 3.0), (6.85, -3.0, 3.0), (7.0, -1.3, 3.0)]; rim = [(-2.55, -1.45, 0), (-1.75, -2.75, 0), (.1, -3.05, 0)]; west = [(-2.6, 1.25, 0), (-1.75, 2.55, 0), (.0, 3.2, 0)]
    rope(stair); rope(rim); rope(west)
    # cima: sedile di pietra rivolto alle nuvole, omino di sassi, nastri
    es_slate(mb, R, (3.0, 2.3, 3.22), (1.5, .42, .13), 28); [es_slate(mb, R, (3.0+dx, 2.3+dx*.53, 3.07), (.24, .36, .24), 28) for dx in (-.45, .45)]
    z = 3.0
    for q in (.62, .5, .4, .28, .18): el_block(mb, S, (5.9, 2.0, z+q*.21), (q, q*.85, q*.42), S.uniform(0, 90), None, .16); z += q*.40
    es_cloth(mb, R, [(5.9, 1.86, 3.75), (5.9, 1.72, 3.5), (5.92, 1.74, 3.2)], .13, '#B4371F', sway=.02)
    spots = [(math.cos(a)*5.0*q+2.0, math.sin(a)*4.1*q, .0) for a, q in ((S.uniform(1.8, 4.5), S.uniform(.80, .98)) for _ in range(26))]+[(4.1+math.cos(a)*2.35, 1.15+math.sin(a)*2.25, 2.98) for a in (S.uniform(0, 6.28) for _ in range(20))]
    el_grass(mb, R, spots, 1.5); el_moss(mb, R, spots[::2], (.14, .32))
    for x, y, z, s in ((-1.6, 3.4, -.3, .9), (.4, -3.7, -.5, .9), (4.4, 3.8, 2.4, .9), (6.9, 1.9, 2.3, .8), (3.2, -4.4, -1.6, 1.0), (6.6, -3.6, 1.4, .8), (-3.2, .1, -2.4, .9), (-2.9, -2.2, -4.6, 1.1)): el_bush(mb, R, (x, y, z), s, 130)
    col = [((-2.6, -2.6, -3.), (1.2, 2.6, .035)), ((-3.1, -1.3, -3.), (-2.5, 1.2, .03)), ((-1.8, -3.5, -6.), (6.2, 3.7, .02)), ((.18, -2.95, -.3), (5.42, -1.3, 0), .03, 3.0, 'x'), ((5.38, -3.05, -1), (7.0, -.6, 2.99)), ((2.2, -1.32, -1), (6.4, 3.0, 2.99)), ((.95, -1.25, 0), (2.4, 2.9, 1.7)), ((-2, -4, -42), (9, 4, -14))]
    for P_ in (stair, rim, west):
        for a, b in zip(P_, P_[1:]):
            vs, fs = _erem_fence(a[0], a[1], b[0], b[1], 1.); col.append(('mesh', [(x, y, zz+(a[2] if i < 4 else b[2])) for i, (x, y, zz) in enumerate(vs)], fs))
    return mb, col


LATE.update({f.__name__: f for f in (mountain_erem_terrace, mountain_erem_hall, mountain_erem_rope_bridge, mountain_erem_spur, mountain_erem_path)}); BARE.update(('mountain_erem_terrace', 'mountain_erem_hall', 'mountain_erem_rope_bridge', 'mountain_erem_spur', 'mountain_erem_path'))
