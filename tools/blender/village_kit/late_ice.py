# ---------- The Floe: la banchisa (tavole 10-floe-costa, floe-estensione 2 e 4). Lastre grandi dal contorno spezzato, incastrate a mosaico vicino a riva,
# ---------- col fianco turchese spesso, lo zoccolo chiaro sott'acqua, neve ventata e ghiaccio nudo sul piano. Quota 0 = pelo dell'acqua.
# Il nome comincia con floe_ice_plate: e' il segno con cui il gioco riconosce le lastre sciolte (FloeWorld.LOOSE_ICE).
from mathutils.geometry import delaunay_2d_cdt as _ice_cdt, tessellate_polygon as _ice_tess
_ICE_RING = dict(B='#0E4C78', U='#25A9C8', W='#2A93C0', M='#55C2E0', L='#A2E4F2', T='#CDF2FA')
_ICE_SNOW, _ICE_BARE, _ICE_DEEP, _ICE_TROD = '#DCEAF7', '#86CDE8', '#4FAFD6', '#B9CBE4'
_ice_step = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a))))


def _ice_cut(poly, p, deg):
    """Divide un poligono con una retta per p in direzione deg: (parte a sinistra, parte a destra)."""
    d = (math.cos(math.radians(deg)), math.sin(math.radians(deg))); side = lambda q: d[0]*(q[1]-p[1])-d[1]*(q[0]-p[0]); A, B = [], []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        sa, sb = side(a), side(b); (A if sa >= 0 else B).append(a)
        if sa*sb < 0: t = sa/(sa-sb); q = (lerp(a[0], b[0], t), lerp(a[1], b[1], t)); A.append(q); B.append(q)
    return A, B


def _ice_inset(poly, g):
    """Poligono antiorario ristretto di g metri: ogni lato arretra parallelo a se stesso."""
    n = len(poly); E = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        l = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx, ny = -(b[1]-a[1])/l, (b[0]-a[0])/l; E.append((nx, ny, nx*a[0]+ny*a[1]+g))
    out = []
    for i in range(n):
        (a, b, c), (d, e, f) = E[i-1], E[i]; k = a*e-b*d
        out.append(((c*e-b*f)/k, (a*f-c*d)/k) if abs(k) > .12 else (poly[i][0]+d*g, poly[i][1]+e*g))
    return out


def _ice_warp(x, y, sd, amp):
    """Spostamento comune a tutta la lastra: le due labbra di una crepa restano gemelle. Tre scale: ansa, dente, scheggia."""
    f = lambda k, a, s_: Vector((n3((x*k, y*k, sd+s_), 1.), n3((x*k, y*k, sd+s_+31), 1.)))*a
    v = f(.28, 1.05, 0)+f(.95, .50, 7)+(f(2.4, .34, 13) if C.lod == 0 else Vector((0, 0))); return x+v.x*amp, y+v.y*amp


def _ice_floe(mb, R, poly, top=.42, sd=0., amp=.55, gap=0., low=-.75, ram=.32, bare=.5, wave=.14, bevel=(.12, .42), step=.68, cell=.85, flat=(), trod=()):
    """Una lastra: fianco sfaccettato a ripiani, smusso turchese, crosta di neve col bordo a lingue. Rende la funzione dell'altezza del piano."""
    P0 = _ice_inset(poly, gap) if gap else list(poly); st = step*L3(1, 1.7, 3.2); loop = []
    for a, b in zip(P0, P0[1:]+P0[:1]):
        k = max(1, round(math.hypot(b[0]-a[0], b[1]-a[1])/st)); loop += [_ice_warp(lerp(a[0], b[0], i/k), lerp(a[1], b[1], i/k), sd, amp) for i in range(k)]
    n = len(loop); N_ = []
    for i in range(n):
        (ax, ay), (bx, by) = loop[i-1], loop[(i+1) % n]; l = math.hypot(bx-ax, by-ay) or 1; N_.append(((by-ay)/l, -(bx-ax)/l))
    jag = lambda i, k, s_: n3((loop[i][0]*k, loop[i][1]*k, sd+s_), 1.)
    def ring(off, z):
        r = [Vector((loop[i][0]+N_[i][0]*off(i), loop[i][1]+N_[i][1]*off(i), z(i))) for i in range(n)]; return r
    wide = lambda i: lerp(bevel[0], bevel[1], _ice_step(-.35, .45, jag(i, .8, 51)))
    RG = [('B', ring(lambda i: -.30, lambda i: low)), ('U', ring(lambda i: ram*(1+1.2*jag(i, .7, 3)), lambda i: -.26+.10*jag(i, 1., 9))), ('W', ring(lambda i: -.05+.10*jag(i, 1.3, 15), lambda i: .03)),
          ('M', ring(lambda i: .05+.26*jag(i, 1.5, 21), lambda i: top*(.52+.35*jag(i, 1.1, 27)))), ('L', ring(lambda i: .02+.10*jag(i, 2.2, 33), lambda i: top-.07+.05*jag(i, 1.4, 39))), ('T', ring(lambda i: -wide(i), lambda i: top))]
    if C.lod == 1: RG = [RG[0], RG[1], RG[3], RG[5]]
    if C.lod == 2: RG = [RG[0], RG[3], RG[5]] if ram < .2 else [RG[1], RG[3], RG[5]]
    V_, K_ = [], []
    for k, r in RG: V_ += r; K_ += [hx(_ICE_RING[k])]*n
    o = getattr(mb, 't', None); mb.t = None
    for j in range(len(RG)-1):                                                                      # facce piane: ghiaccio spaccato, non colato
        for i in range(n):
            a, b, c, d = j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i; e = .90+.20*((i*37+j*17) % 11)/10
            for f in (((a, b, c), (a, c, d)) if (i+j) % 2 else ((a, b, d), (b, c, d))): mb.add([V_[q] for q in f], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [tuple(min(1., q*e) for q in K_[t]) for t in f], M_ICE, smooth=False)
    T = RG[-1][1]; xy = [(p.x, p.y) for p in T]
    def away(x, y):                                                                                  # distanza dal bordo del piano
        m = 9e9
        for (ax, ay), (bx, by) in zip(xy, xy[1:]+xy[:1]):
            dx, dy = bx-ax, by-ay; t = max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-9))); m = min(m, (x-ax-dx*t)**2+(y-ay-dy*t)**2)
        return m**.5
    def naked(x, y, e):                                                                              # ghiaccio nudo dove il vento ha spazzato e lungo gli orli
        q = n3((x*.26, y*.42, sd+61), 1.)+.45*n3((x*.9, y*1.2, sd+67), 1.); return _ice_step(.62-bare*1.15, .92-bare*1.15, q+.30*(1-min(1, e/1.1)))
    calm = lambda x, y: min([1.]+[_ice_step(r, r+1.3, math.hypot(x-a, y-b)) for a, b, r in flat])
    def path(x, y):
        m = 9.
        for l_ in trod:
            for (ax, ay), (bx, by) in zip(l_, l_[1:]): dx, dy = bx-ax, by-ay; t = max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy))); m = min(m, math.hypot(x-ax-dx*t, y-ay-dy*t))
        return 1-_ice_step(.25, 1.15, m+.35*n3((x*1.3, y*1.3, sd+5), 1.))
    def lift(x, y, e, b):                                                                            # creste di vento: dorso lungo sopravvento, salto corto sottovento
        t = ((x*.90+y*.42)/2.3+.75*n3((x*.33, y*.33, sd+71), 1.)) % 1.; w = t/.72 if t < .72 else (1-t)/.28
        return (.035+wave*w*(.55+.9*n3((x*.45, y*.45, sd+77), 1.)))*(1-b)*_ice_step(0, .55, e)*calm(x, y)*(1-path(x, y))
    pts, m = [Vector(p) for p in xy], n; sp = cell*L3(1, 1.7, 3.4); x0, x1, y0, y1 = min(p[0] for p in xy), max(p[0] for p in xy), min(p[1] for p in xy), max(p[1] for p in xy); W = random.Random(int(sd*10)+n)
    def inside(x, y):
        c = False
        for (ax, ay), (bx, by) in zip(xy, xy[1:]+xy[:1]):
            if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax: c = not c
        return c
    for i in range(int((x1-x0)/sp)+2):
        for j in range(int((y1-y0)/(sp*.87))+2):
            x, y = x0+(i+.5*(j % 2)+W.uniform(-.2, .2))*sp, y0+(j+W.uniform(-.2, .2))*sp*.87
            if inside(x, y) and away(x, y) > sp*.45: pts.append(Vector((x, y)))
    co, _, tri, *_ = _ice_cdt(pts, [], [list(range(m))], 1, 1e-4); S_, D_, G_, Q_ = hx(_ICE_SNOW), hx(_ICE_BARE), hx(_ICE_DEEP), hx(_ICE_TROD); vs, cs = [], []
    for p in co:
        e = away(p.x, p.y); b = naked(p.x, p.y, e); w = path(p.x, p.y); b *= 1-w; g = _ice_step(.05, .55, n3((p.x*.5, p.y*.5, sd+81), 1.)); ice = [lerp(q, r, g*.7) for q, r in zip(D_, G_)]
        lee = ((p.x*.90+p.y*.42)/2.3+.75*n3((p.x*.33, p.y*.33, sd+71), 1.)) % 1.; sh = .97+.10*n3((p.x*.7, p.y*.7, sd+87), 1.)-(.13*_ice_step(.66, .86, lee)*(1-b)*_ice_step(.2, .8, e)*calm(p.x, p.y))   # il versante sottovento resta in ombra
        c = [lerp(q, r, b) for q, r in zip(S_, ice)]; c = [min(1., lerp(q, r, w*.75)*sh) for q, r in zip(c, Q_)]
        vs.append(Vector((p.x, p.y, top+lift(p.x, p.y, e, b)))); cs.append(tuple(c))
    us = [uv(PLASTER, tri_wave(v.x*.23), tri_wave(v.y*.23)) for v in vs]; tri = [t if (co[t[1]]-co[t[0]]).cross(co[t[2]]-co[t[0]]) > 0 else t[::-1] for t in map(tuple, tri)]
    mb.add(vs, tri, us, cs, 2, smooth=True); mb.t = o
    return lambda x, y: top+lift(x, y, away(x, y), naked(x, y, away(x, y)))


def _ice_line(mb, R, at, p, deg, L, w, col='#2F9CCB', bend=26, forks=1):
    """Crepa sottile a spezzata sul piano di una lastra: at(x, y) e' l'altezza del piano. Si assottiglia e si biforca."""
    if C.lod == 2: return
    k = max(2, round(L/(.55 if C.lod == 0 else 1.1))); Q = [Vector((*p, 0))]; a = deg
    for _ in range(k): a += R.uniform(-bend, bend)*.6; a += (deg-a)*.35; Q.append(Q[-1]+polar(L/k, a, 0))
    c = hx(col); o = getattr(mb, 't', None); mb.t = None
    for i, (s_, e) in enumerate(zip(Q, Q[1:])):
        d = (e-s_).normalized(); t = Vector((-d.y, d.x, 0)); w0, w1 = w*(1-i/k), w*(1-(i+1)/k)+.004
        P_ = [Vector((q.x, q.y, at(q.x, q.y)+.012)) for q in (s_-t*w0, e-t*w1, e+t*w1, s_+t*w0)]; mb.add(P_, [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(min(1., q) for q in c)]*4, 2, smooth=False)
    mb.t = o
    if forks and C.lod == 0:
        for _ in range(forks): q = R.choice(Q[1:-1]) if k > 2 else Q[1]; _ice_line(mb, R, at, (q.x, q.y), deg+R.choice((-1, 1))*R.uniform(35, 70), L*.38, w*.6, col, bend, 0)


def _ice_chip(mb, R, x, y, r, z=.16, h=.5, tilt=12):
    """Scheggia di ghiaccio: prisma storto a pochi lati, spigoli vivi."""
    n = R.choice((4, 5, 5, 6)) if C.lod < 2 else 4; a0 = R.uniform(0, 6.28); A = [a0+6.283*(i+R.uniform(-.28, .28))/n for i in range(n)]; K = [R.uniform(.7, 1.2)*(1.25 if i % 2 else .85) for i in range(n)]
    pt = lambda k, zz: [Vector((math.cos(a)*r*q*k*1.2, math.sin(a)*r*q*k*.85, zz)) for a, q in zip(A, K)]; RG = [('B', pt(.8, -h)), ('M', pt(1.06, -h*.30)), ('L', pt(.98, -.02)), ('T', pt(.82, .0))]; RG = RG if C.lod == 0 else RG[1:3]
    V_ = [v for _, l in RG for v in l]; K_ = [hx(_ICE_RING[k]) for k, l in RG for _ in l]; m = len(RG)-1; o = getattr(mb, 't', None); mb.t = None
    with put(mb, x, y, z, R.uniform(0, 360), R.uniform(-tilt, tilt), R.uniform(-tilt, tilt)):
        for j in range(m):
            for i in range(n): f = (j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i); e = R.uniform(.88, 1.1); mb.add([V_[q] for q in f], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(min(1., t*e) for t in K_[q]) for q in f], M_ICE, smooth=False)
        c = hx(R.choice((_ICE_SNOW, _ICE_SNOW, _ICE_BARE))); mb.add(V_[m*n:], [tuple(range(n))], [uv(PLASTER, .5+.3*math.cos(a), .5+.3*math.sin(a)) for a in A], [tuple(min(1., q) for q in c)]*n, 2, smooth=False)
    mb.t = o


def _ice_solid(polys, top, low=-.7):
    """Collisione: prismi dal contorno a spigoli delle lastre, in una sola superficie."""
    V_, F = [], []
    for P_ in polys:
        n, k = len(P_), len(V_); V_ += [(x, y, low) for x, y in P_]+[(x, y, top) for x, y in P_]
        F += [(k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)]; T = _ice_tess([[Vector((*p, 0)) for p in P_]])
        for t in T:
            a, b, c = (P_[q] for q in t); t = t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) > 0 else t[::-1]; F += [tuple(k+n+q for q in t), tuple(k+q for q in t[::-1])]
    return ('mesh', V_, F)


def _ice_big(R):
    """Lastra grande, 14 x 9 m: neve a creste, una crepa sottile dall'orlo e un angolo staccato."""
    mb = MB(); P_ = [(-7.0, -1.2), (-5.6, -3.9), (-1.8, -3.5), (.6, -4.7), (4.9, -3.3), (6.9, .3), (5.2, 3.4), (1.6, 3.1), (-1.0, 4.5), (-5.0, 3.6)]
    A, B = _ice_cut(P_, (4.6, 0), 74); at = _ice_floe(mb, R, A, .44, 3., gap=.0, bare=.42)
    _ice_floe(mb, R, _ice_inset(B, .16), .36, 3., bare=.60, ram=.12)
    _ice_line(mb, R, at, (-2.2, -3.0), 78, 5.2, .055, forks=2)
    for x, y, r in ((6.6, -2.6, .55), (-6.9, 2.4, .7), (2.6, -4.9, .45), (3.4, 4.2, .5))[:L3(4, 3, 1)]: _ice_chip(mb, R, x, y, r)
    return mb, [_ice_solid([P_], .42)]


def _ice_cracked(R):
    """Lastra di 9 x 7,5 m attraversata da una crepa turchese che si biforca: tre pezzi ancora vicini, l'acqua scura in mezzo."""
    mb = MB(); P_ = [(-4.6, -1.0), (-3.0, -3.7), (.8, -3.2), (3.4, -3.8), (4.7, -.6), (3.6, 2.6), (.6, 3.8), (-3.2, 2.9)]
    A, B = _ice_cut(P_, (.4, .2), 118); B1, B2 = _ice_cut(B, (.4, .2), 22)
    for q, z, g in ((A, .42, .08), (B1, .40, .10), (B2, .45, .10)):
        at = _ice_floe(mb, R, q, z, 11., gap=g, bare=.62, ram=.10, bevel=(.10, .30))
        if q is A: _ice_line(mb, R, at, (-1.0, 1.0), 200, 2.6, .05)
    for x, y, r in ((4.9, -2.6, .5), (-4.7, 1.6, .55), (1.9, 3.9, .4))[:L3(3, 2, 0)]: _ice_chip(mb, R, x, y, r)
    return mb, [_ice_solid([P_], .42)]


def _ice_broken(R):
    """Lastra di 11 m spezzata in due: una meta' e' montata sull'altra e mostra il fianco, con le schegge lungo la linea della spinta."""
    mb = MB(); A = [(-5.6, -.6), (-4.0, -3.1), (-.4, -3.4), (1.7, -1.9), (1.5, 1.4), (-.6, 3.2), (-4.2, 2.4)]; B = [(-2.6, -2.2), (.6, -3.3), (3.2, -2.0), (3.5, 1.2), (1.2, 3.0), (-2.2, 2.0)]
    _ice_floe(mb, R, A, .40, 23., bare=.55)
    with put(mb, 3.0, .3, .50, 14, 3, 9): _ice_floe(mb, R, B, .34, 29., low=-.62, ram=.05, bare=.66, bevel=(.14, .40))   # il lato -X sta in alto, sopra la prima; il lato +X e' in acqua
    for i in range(L3(9, 5, 2)): t = R.uniform(-2.8, 2.8); _ice_chip(mb, R, .25-.12*t+R.uniform(-.5, .2), t, R.uniform(.22, .55), R.uniform(.42, .62), .34, 28)
    return mb, [_ice_solid([A], .40), _ice_solid([[(1.6, -2.2), (6.2, -1.3), (6.0, 2.0), (3.0, 3.2), (1.4, 2.0)]], .55)]


def _ice_shard(R):
    """Lastra sola di 4,4 x 3,2 m, spigolosa: riempie i vuoti, sta in piedi nelle creste di pressione e sull'orlo della riva."""
    mb = MB(); P_ = [(-2.5, -.1), (-1.5, -1.5), (.3, -.95), (2.4, -1.35), (1.75, .35), (.5, 1.75), (-1.3, .95)]; at = _ice_floe(mb, R, P_, .36, 37., amp=.30, low=-.45, ram=.10, bare=.58, bevel=(.10, .34), step=.6, cell=.7, wave=.07)
    _ice_line(mb, R, at, (-1.4, -.3), 25, 1.9, .035, forks=1); return mb, [_ice_solid([P_], .36, -.4)]


def _ice_brash(R):
    """Ghiaccio minuto: nove schegge fra 0,3 e 1,1 m sparse su 4,5 m, tutte diverse."""
    mb = MB()
    for x, y, r in ((-1.5, .5, 1.05), (.35, 1.05, .62), (1.55, .15, .90), (-.15, -.65, .72), (-1.8, -1.1, .46), (1.05, -1.35, .55), (.5, .1, .30), (-.7, 1.6, .34), (2.3, 1.2, .38))[:L3(9, 8, 6)]: _ice_chip(mb, R, x, y, r, R.uniform(.10, .24), .38, 9)
    return mb, [((-.5, -.35, -.3), (.5, .35, .12))]


def _ice_mosaic(R):
    """Tratto di banchisa rotta, 14 x 11 m: sei lastre ancora incastrate come un mosaico, l'acqua nelle fessure, ognuna alla sua altezza."""
    mb = MB(); P_ = [(-6.9, -.9), (-5.9, -4.1), (-2.2, -5.2), (2.0, -4.3), (5.6, -5.0), (7.0, -1.0), (5.9, 3.0), (2.4, 5.3), (-1.7, 4.3), (-5.6, 4.9)]
    L_, Q = _ice_cut(P_, (-1.6, 0), 97); L1, L2 = _ice_cut(L_, (-4, .8), 12); Q1, Q2 = _ice_cut(Q, (2, .4), -14); Q1a, Q1b = _ice_cut(Q1, (2.4, 2), 62); Q2a, Q2b = _ice_cut(Q2, (2.8, -2), 100)
    for i, q in enumerate((L1, L2, Q1a, Q1b, Q2a, Q2b)):
        with put(mb, 0, 0, 0, 0, R.uniform(-.7, .7), R.uniform(-.7, .7)): _ice_floe(mb, R, q, (.44, .32, .40, .50, .34, .42)[i], 41., gap=(.17, .24, .15, .22, .20, .13)[i], ram=.10, bare=(.45, .85, .60, .40, .78, .55)[i], bevel=(.10, .34), step=1.0, cell=1.25)
    for x, y, r in ((-1.4, 2.0, .35), (2.6, -.3, .4), (-6.6, 1.9, .5), (6.9, 1.4, .55), (.3, -4.9, .45))[:L3(5, 3, 0)]: _ice_chip(mb, R, x, y, r, .12, .35)
    return mb, [_ice_solid([P_], .41)]


# ---- la lastra del campo dei cacciatori. Le coordinate locali sono quelle del posto (-56.5, -62) nel livello: x = X+56,5, y = -(Z+62)
_ICE_CAMP = [(-14.4, -.8), (-13.0, -5.8), (-10.6, -7.2), (-8.6, -11.2), (-3.4, -11.6), (-2.4, -9.0), (2.4, -9.0), (4.0, -10.9), (9.4, -10.4), (12.9, -6.6), (12.3, -2.7), (12.9, -2.0), (13.0, 2.2), (12.2, 3.0), (12.6, 6.4), (8.4, 10.6), (3.6, 10.8), (-.6, 12.8), (-6.6, 11.6), (-10.6, 8.8), (-12.4, 4.4)]
_ICE_FLAT = ((-5.5, 1, 2.6), (-7.7, -3.6, 2.4), (0, 2.6, 1.0), (1.5, 6, 1.6), (5.9, 4.4, 1.6), (-5, -8.2, 1.6), (4.5, -7, 2.6), (-3.5, -5, .9), (-1.5, 6.2, 1.8), (-4, 5, .8), (7.5, -2.6, .4), (10.5, 0, 2.0), (8.5, 0, 2.0))   # dove poggia un oggetto il piano sta a quota giusta
_ICE_WALKS = (((12.6, 0), (6.4, .5), (2.0, 1.5), (-2.9, 1.0)), ((.9, 3.4), (1.4, 4.7)), ((2.0, 1.5), (4.9, 3.4)), ((1.0, 1.0), (.8, -2.6), (3.4, -5.4)), ((.8, -2.6), (-1.8, -5.9), (-4.3, -7.0)), ((-2.9, 1.0), (-5.0, -2.6)))


def _ice_prints(mb, R, line, z=.35):
    """Orme di stivale lungo una linea: tacco e pianta, azzurre, a passi alterni."""
    if C.lod == 2: return
    c = hx('#8FA9CE'); o = getattr(mb, 't', None); mb.t = None; run = 0.; k = 0
    for a, b in zip(line, line[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b-a).length; d = (b-a)/L; t = Vector((-d.y, d.x, 0))
        while run < L:
            p = a+d*run+t*(.13*(1 if k % 2 else -1)+R.uniform(-.04, .04)); u = (d+t*R.uniform(-.16, .16)).normalized(); v = Vector((-u.y, u.x, 0)); k += 1; run += .62
            for off, rx, ry in (((.055, .115, .058), (-.125, .055, .045)) if C.lod == 0 else ((0, .17, .055),)):
                m = 7 if C.lod == 0 else 4; mb.add([p+u*(off+rx*math.cos(6.283*i/m))+v*ry*math.sin(6.283*i/m)+Vector((0, 0, z+.007)) for i in range(m)], [tuple(range(m))], [uv(PLASTER, .5, .5)]*m, [c]*m, 2, smooth=False)
        run -= L
    mb.t = o


def _ice_camp(R):
    """La lastra del campo dei cacciatori, circa 27 x 24 m, piano calpestabile a +0,35 m: contorno spezzato, quattro crepe turchesi verso gli orli, neve battuta fra i posti e orme."""
    mb = MB(); rest = _ICE_CAMP; cells = []
    for p, a in (((8.9, -8.6), 77), ((8.2, 10.4), -48), ((-6.4, 9.9), 27), ((-11.0, 0), 91)): keep, cut = _ice_cut(rest, p, a); (keep, cut) = (keep, cut) if len(keep) >= len(cut) else (cut, keep); cells.append(cut); rest = keep
    at = _ice_floe(mb, R, rest, .35, 53., amp=.5, gap=.0, bare=.36, wave=.07, flat=_ICE_FLAT, trod=_ICE_WALKS, bevel=(.10, .55), step=.8, cell=.85, ram=.14)
    for i, q in enumerate(cells): _ice_floe(mb, R, _ice_inset(q, (.46, .24, .40, .26)[i]), (.35, .31, .33, .30)[i], 53., amp=.5, bare=(.45, .80, .55, .75)[i], wave=.06, flat=_ICE_FLAT, trod=_ICE_WALKS, bevel=(.10, .40), ram=.14)
    f, g = [tuple(min(1., q) for q in hx(c)) for c in ('#1F9FD6', '#8FE6F6')]; o = getattr(mb, 't', None); mb.t = None                                      # fondo luminoso delle crepe: ghiaccio vivo sotto il pelo del piano
    for p, a, L in (((8.9, -8.6), 77, 13), ((8.2, 10.4), -48, 6), ((-6.4, 9.9), 27, 9), ((-11.0, 0), 91, 16)):
        d = polar(1, a, 0); k = L3(10, 6, 3)
        for i in range(k):
            q0, q1 = (Vector((*p, 0))+d*lerp(-L, L, i/k)), (Vector((*p, 0))+d*lerp(-L, L, (i+1)/k))
            if not all(_ice_in(_ICE_CAMP, q.x, q.y) for q in (q0, q1)): continue
            t = Vector((-d.y, d.x, 0))*.42; up = Vector((0, 0, .21)); q0, q1 = Vector((*_ice_warp(q0.x, q0.y, 53., .5), .06))-t*.4, Vector((*_ice_warp(q1.x, q1.y, 53., .5), .06))-t*.4   # a V: il ghiaccio inclinato resta senza neve e lascia passare la luce
            mb.add([q0-t+up, q1-t+up, q1, q0, q0+t+up, q1+t+up], [(3, 2, 1, 0), (4, 5, 2, 3)], [uv(PLASTER, .5, .5)]*6, [g, g, f, f, g, g], M_ICE, smooth=False)
    mb.t = o
    for p, a, L, w in (((6.8, -4.4), 150, 4.6, .06), ((-1.0, 10.6), 262, 2.6, .05), ((-9.6, 5.4), -20, 3.0, .05), ((8.8, 5.4), 205, 1.6, .04), ((-8.4, -8.8), 60, 2.4, .05)): _ice_line(mb, R, at, p, a, L, w*1.6, '#35BEE6', forks=2)
    for l_ in _ICE_WALKS: _ice_prints(mb, R, l_)
    for x, y, r in ((9.6, -11.2, .7), (13.4, 7.4, .6), (-12.0, -7.6, .75), (-11.8, 7.2, .8), (4.2, 11.8, .6), (-8.0, 12.2, .55), (13.6, -4.6, .5), (3.0, -10.6, .45))[:L3(8, 6, 3)]: _ice_chip(mb, R, x, y, r)
    return mb, [_ice_solid([_ICE_CAMP], .35, SEA_LOW)]


def _ice_in(poly, x, y):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:]+poly[:1]):
        if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax: c = not c
    return c


# floe_ice_plate_a e _b prendono il posto dei gettoni tondi di floe.py: stesso nome e stesso ingombro, cosi' chi li ha gia' posati non cambia niente.
LATE.update({n_: no_skirt(f_) for n_, f_ in {"floe_ice_plate_big": _ice_big, "floe_ice_plate_cracked": _ice_cracked, "floe_ice_plate_broken": _ice_broken, "floe_ice_plate_a": _ice_shard, "floe_ice_plate_b": _ice_brash, "floe_ice_plate_mosaic": _ice_mosaic, "floe_sea_ice_camp": _ice_camp}.items()})
