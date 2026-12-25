"""Eight Vales, lotto 3 (tavole 136, 139, 140, 141): pinnacoli, arco, terrazza, massi, acque, rovine, scala e detriti.
Fronte verso -Y, origine al centro a terra, metri. Tutti i pezzi stanno su terreno piano o in lieve pendenza.
Ogni pezzo ha due generatori propri (S = struttura, R = dettagli) seminati dal nome: i LOD coincidono e il risultato non dipende dall'ordine in ALL.
Nomi interni col prefisso el_ (i file del kit condividono i globali)."""
import zlib
EL_ROCK = ('#D2C6B4', '#C2B6A6', '#DDD2C0', '#CBBBA6', '#E3DACB')
EL_FLAG = ('#D6CEC0', '#C8C0B2', '#E0D8CA', '#CFC5B6')
EL_MORTAR = '#8A8278'
EL_TURF, EL_SOIL, EL_PLANK = '#7E9A45', '#7A5C3E', '#9A6C42'
EL_GREENS = ('#6FA044', '#8DBA58', '#4E7F38')
EL_MOSS = ('#748F3A', '#86A044', '#5F7C34')
EL_AUTUMN = ('#E0862A', '#C8481F', '#E8A836', '#A8341C', '#D2631F')


def el_rng(name): k = zlib.crc32(name.encode()); return random.Random(k), random.Random(k ^ 0x5A5A5A)


def el_block(mb, S, c, size, rz=0., col=None, jit=.11, bev=None, rx=0., ry=0., cheap=False):
    """Concio di ardesia; cheap = senza smussi (12 triangoli) per le facce poco viste."""
    es_block(mb, S, c, size, col or S.choice(EL_ROCK), rz, jit, 0 if cheap else bev, None, None, rx, ry)


def el_shade(mb, v0, z1=1.4):
    """Ombra viola ai piedi della roccia, come nelle tavole."""
    for i in range(v0, len(mb.v)):
        t = max(0, 1-mb.v[i].z/z1)
        mb.c[i] = tuple(min(1, q*lerp(1, e, t)) for q, e in zip(mb.c[i], (.90, .86, 1.04)))


def el_rock(mb, S, c, rad, rz=0., col=None, snow=0., moss=0., cuts=13, tilt=0.):
    """Masso sfaccettato: sfera tagliata da piani a caso. snow/moss: soglia di normale (0 = niente), es. .55."""
    big = max(rad) > .9
    n, m = L3(22 if big else 16, 11, 7), L3(15 if big else 11, 7, 4)
    P_ = []
    for _ in range(cuts):
        d = Vector((S.gauss(0, 1), S.gauss(0, 1), S.gauss(0, .9))).normalized(); P_.append((d, S.uniform(.70, .95)))
    P_ += [(Vector((0, 0, 1)), .90), (Vector((.45, -.3, .85)).normalized(), .84), (Vector((-.55, .2, .8)).normalized(), .84), (Vector((0, 0, -1)), .55)]
    col = col or S.choice(EL_ROCK); sd = S.uniform(0, 90); k0 = S.uniform(.9, 1.06)
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    V_, edge = [], []
    for j in range(m+1):
        ph = -math.pi/2+math.pi*j/m
        for i in range(n):
            a = 2*math.pi*(i+.5*(j % 2))/n; d = Vector((math.cos(ph)*math.cos(a), math.cos(ph)*math.sin(a), math.sin(ph)))
            near = sorted([1.08]+[h/d.dot(p) for p, h in P_ if d.dot(p) > .05])
            r = near[0]; edge.append(max(0., 1-(near[1]-near[0])/.07) if len(near) > 1 else 0.)
            V_.append(M @ Vector((d.x*r*rad[0], d.y*r*rad[1], d.z*r*rad[2])))
    ctr = M @ Vector()
    old = getattr(mb, 't', None); mb.t = None
    base, white, green = hx(col), hx('#E6EEFC'), hx(S.choice(EL_MOSS))
    rk = S.choice(S_PAINT)
    for j in range(m):
        for i in range(n):
            a, b, c_, d_ = j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i
            for tri in ((a, b, c_), (a, c_, d_)) if j % 2 == 0 else ((a, b, d_), (b, c_, d_)):
                p = [V_[q] for q in tri]; nn = (p[1]-p[0]).cross(p[2]-p[0])
                if nn.length < 1e-7: continue
                nn.normalize(); mid = (p[0]+p[1]+p[2])/3
                if nn.dot(mid-ctr) < 0: p = p[::-1]; nn = -nn
                wob = n3((mid.x*.9+sd, mid.y*.9, mid.z*.9), 1.)
                # spigoli chiari tra le facce, come le pennellate delle tavole
                k = k0*(.86+.24*max(0, nn.z)+.10*nn.x+.06*wob+.20*sum(edge[q] for q in tri)/3); cc = base
                up = (mid.z-ctr.z)/max(.01, rad[2])
                if snow and nn.z+.45*wob+.18*up > snow+.12: cc = white; k = .98+.12*nn.z
                elif moss and nn.z+.9*n3((mid.x*2.3, mid.y*2.3, sd), 1.) > moss+.35: cc = green; k = .9+.2*nn.z
                ax = max(range(3), key=lambda q: abs(nn[q])); ia, ib = [q for q in range(3) if q != ax]
                us = [uv(rk, .5+(v[ia]-ctr[ia])/max(.3, 2.6*max(rad)), .5+(v[ib]-ctr[ib])/max(.3, 2.6*max(rad))) for v in p]
                mb.add(p, [(0, 1, 2)], us, [tuple(min(1, q*k) for q in cc)]*3, smooth=False)
    mb.t = old


def el_pebbles(mb, S, spots, s=(.08, .2), col=None, sn=0.):
    for x, y in spots:
        q = S.uniform(*s)
        if C.lod == 2 and q < .13: S.random(); continue
        el_block(mb, S, (x, y, q*.3), (q*S.uniform(1.1, 1.7), q*S.uniform(.9, 1.3), q*.85), S.uniform(0, 180), col, .28, cheap=q < .16)


def el_grass(mb, R, spots, s=1., spread=.07):
    for x, y, z in spots:
        g = R.choice((0, 1, 3))
        for _ in range(L3(8, 3, 1)):
            with tint(mb, '#B4E878', False): blade(mb, R, (x+R.gauss(0, spread), y+R.gauss(0, spread), z-.02), R.uniform(.14, .34)*s, L3(.026, .048, .08), R.uniform(.25, .9), R.uniform(0, 6.28), g, .65)


def el_moss(mb, R, spots, s=(.09, .2)):
    for i, (x, y, z) in enumerate(spots):
        q = R.uniform(*s)
        if C.lod == 2 or i % 3 == 2: continue
        cushion(mb, R, Vector((x, y, z)), q, R.choice(EL_MOSS))


def el_bush(mb, R, p, s, k=110):
    x, y, z = p
    leaves(mb, R, (x, y, z+s*.38), (s*.66, s*.6, s*.46), max(8, int(k*L3(.46, .25, .11))), EL_GREENS, L3(.23, .31, .46))


def el_snow(mb, R, spots, s=(.12, .3)):
    for x, y, z in spots: es_snow(mb, R, (x, y, z), R.uniform(*s))


def el_leaflet(mb, R, p, s, col, az, up=.0):
    d = Vector((math.cos(az), math.sin(az), 0))*s; w = Vector((-d.y, d.x, 0))*.55; p = Vector(p)
    es_add(mb, [p-d, p-w+Vector((0, 0, up)), p+d, p+w+Vector((0, 0, up*.4))], [(0, 1, 2, 3)], col, R.uniform(.85, 1.1))


def el_leafpile(mb, R, c, rx, ry, k, h=.14):
    x, y, z = c
    for _ in range(L3(k, k//3, k//9)):
        a, q = R.uniform(0, 6.28), R.random()**.65; px, py = math.cos(a)*q*rx, math.sin(a)*q*ry
        el_leaflet(mb, R, (x+px, y+py, z+.012+h*(1-q*q)*R.uniform(.3, 1)), R.uniform(.055, .1)*L3(1, 1.5, 2.3), R.choice(EL_AUTUMN), R.uniform(0, 6.28), R.uniform(-.03, .05))


def el_surface(mb, R, x0, x1, y0, y1, z, col=EL_TURF, nx=6, ny=4, bump=.035):
    """Piano di terra o erba a griglia, mosso e macchiato."""
    nx, ny = max(1, L3(nx, nx//2, 1)), max(1, L3(ny, ny//2, 1))
    vs, ks = [], []
    for j in range(ny+1):
        for i in range(nx+1):
            x, y = lerp(x0, x1, i/nx), lerp(y0, y1, j/ny); inner = 0 < i < nx and 0 < j < ny
            vs.append((x, y, z+(bump*n3((x*1.6, y*1.6, z), 1.) if inner else 0))); ks.append(.86+.45*n3((x*1.1, y*1.1, 4), 1.))
    w = nx+1
    es_add(mb, vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(ny) for i in range(nx)], col, ks=ks)


def el_flags(mb, S, x0, x1, y0, y1, z, step=.7, keep=1., th=.07, cheap=False):
    """Lastroni irregolari; keep < 1 ne salta alcuni per lasciare erba e terra."""
    nx, ny = max(1, round((x1-x0)/step)), max(1, round((y1-y0)/step)); w, d = (x1-x0)/nx, (y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            if S.random() > keep: continue
            off = (i % 2)*d*.18 if 0 < j < ny-1 else 0
            el_block(mb, S, (x0+(i+.5)*w, y0+(j+.5)*d+off, z-th/2+S.uniform(-.008, .008)), (w*S.uniform(.90, .98), d*S.uniform(.88, .97), th), S.uniform(-5, 5), S.choice(EL_FLAG), .09, cheap=cheap or C.lod > 0)


def el_wall(mb, S, p0, p1, z0, z1, t=.36, course=.28, wd=(.45, .75), top=None, skip=None, cheap=False, col=None):
    """Muro di conci da p0 a p1 (x, y). top(u) = quota massima lungo il muro (sommita' rotta); skip(u, z) = True lascia il vuoto."""
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); d = p1-p0; L = d.length; d.normalize(); ang = math.degrees(math.atan2(d.y, d.x))
    nz = max(1, round((z1-z0)/(course*L3(1, 1, 2)))); h = (z1-z0)/nz; grow = L3(1, 1.25, 2.)
    for j in range(nz):
        u = 0.; z = z0+(j+.5)*h
        first = S.uniform(.55, 1.) if j % 2 else 1.
        while u < L-.01:
            w = S.uniform(*wd)*grow*first; first = 1.
            w = L-u if L-u-w < wd[0]*.6 else min(w, L-u)
            um = u+w/2; u += w
            if top and z > top(um): continue
            if skip and skip(um, z): continue
            c = p0+d*um
            el_block(mb, S, (c.x, c.y, z), (w-.016, t*S.uniform(.9, 1.1), h-.012), ang+S.uniform(-1.6, 1.6), col, .075, cheap=cheap or C.lod > 0)


def el_core(mb, c, size, col=EL_MORTAR):
    """Nucleo scuro dietro i giunti."""
    x, y, z = c; a, b, h = [s/2 for s in size]
    vs = [(x+sx*a, y+sy*b, z+sz*h) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    es_add(mb, vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col, .8)


def el_bracket(mb, R, x, y, z, w, out, rz=0.):
    """Mensola di legno su due saette, con testate rosse e piastre di bronzo (tavola 136)."""
    with put(mb, x, y, z, rz):
        es_wood(mb, R, (0, -out+.11, 0), (w, .2, .19), '#7A5536', long=0, bev=.02)
        for sg in (-1, 1):
            q = sg*(w/2-.2)
            es_wood(mb, R, (q, -out/2+.08, .0), (.17, out+.04, .17), '#6E4A30', long=1)
            es_beam2(mb, R, (q, .02, -.72), (q, -out+.16, -.09), .13, .13, '#5E4030')
            es_wood(mb, R, (q, .0, -.45), (.15, .14, .8), '#5A3C2C', long=2)
            es_red(mb, R, (q, -out-.07, 0), (.19, .18, .21), chips=2)
            es_plate(mb, R, (sg*(w/2+.02), -out+.11, 0), (.07, .25, .23), rivets=((sg*.04, 0, 0),), d=(sg, 0, 0))


def el_gate_post(mb, R, x, y, h, w=.17, cap=True, z=0.):
    es_red(mb, R, (x, y, z+h/2), (w, w, h), chips=5, long=2)
    if cap:
        with put(mb, x, y, z+h):
            es_rev(mb, [(w*.78, -.02, .8), (w*.80, .06, 1.1), (w*.45, .09, .9), (w*.62, .15, 1.2), (w*.30, .22, 1.1), (w*.12, .24, 1.), (w*.17, .29, 1.25), (0, .33, 1.3)], L3(8, 6, 4), ES_BRONZE)
    es_block(mb, R, (x, y, z+h-.07), (w*1.14, w*1.14, .07), ES_BRONZE, 0, .02, .012, PLASTER, 1.0)


# ================================================================ tavola 136
def mountain_crag_pinnacle(_):
    """Pinnacolo di ardesia a lastre sfalsate, mensole di legno, cenge con muschio e neve."""
    mb = MB(); S, R = el_rng('mountain_crag_pinnacle')
    # massi appoggiati alla base
    for x, y, rx, ry, rz_, a, tl in ((-1.55, -.75, .8, .65, 1.05, 25, -22), (-.55, -1.35, .62, .5, .72, -15, 10), (1.55, -.65, .72, .6, 1.15, -35, 24), (1.85, .65, .7, .7, .85, 40, 18), (-1.85, .55, .75, .7, 1.0, 10, -18), (-.45, 1.45, 1.0, .75, 1.2, 0, 0), (.95, 1.35, .8, .7, 1.0, 55, 8), (-2.35, -.25, .42, .42, .5, 70, -10)):
        el_rock(mb, S, (x, y, rz_*.42), (rx, ry, rz_), a, moss=.62, tilt=tl)
    el_rock(mb, S, (0, .1, 1.05), (1.5, 1.35, 1.7), 20, cuts=16)
    # colonna di lastre: ogni strato ha tre o quattro blocchi e si sposta, in alto sporge verso +X
    z = 1.9; k = 0
    layers = ((.50, 2.5, 2.1, -.05), (.45, 2.2, 1.95, -.15), (.62, 2.0, 1.75, -.10), (.40, 2.65, 2.1, .25), (.55, 2.45, 2.0, .35), (.48, 2.9, 2.2, .50), (.36, 2.6, 1.95, .38), (.55, 2.35, 1.85, .25), (.42, 2.55, 1.9, .40), (.50, 2.0, 1.65, .20), (.55, 1.75, 1.45, .30))
    for h, w, d, ox in layers:
        oy = S.uniform(-.12, .14); cut = S.uniform(.36, .62); cy = S.uniform(.4, .6); col = S.choice(EL_ROCK)
        el_core(mb, (ox, oy, z+h/2), (w*.62, d*.62, h*.96))
        for x0, x1, y0, y1 in ((0, cut, 0, cy), (cut, 1, 0, 1-cy), (0, cut, cy, 1), (cut, 1, 1-cy, 1)):
            sx, sy = (x1-x0)*w, (y1-y0)*d; pr = S.uniform(-.09, .11)
            el_block(mb, S, (ox+((x0+x1)/2-.5)*w+pr*(1 if x0 else -1), oy+((y0+y1)/2-.5)*d+pr*(1 if y0 else -1), z+h/2+S.uniform(-.025, .025)), (sx+.03, sy+.03, h*S.uniform(.9, 1.0)), S.uniform(-6, 6), col if S.random() < .6 else None, .12)
        if k in (1, 3, 6, 8):                                                        # cenge verdi
            y = oy-d/2+.06; el_moss(mb, R, [(ox+R.uniform(-w/2, w/2), y+R.uniform(-.02, .15), z+h) for _ in range(6)], (.12, .24)); el_grass(mb, R, [(ox+R.uniform(-w/2, w/2), y+.08, z+h) for _ in range(3)], .8)
        z += h; k += 1
    top = z
    # sommita' innevata a gradino
    el_block(mb, S, (.02, .1, top+.20), (1.25, 1.2, .46), 8)
    el_block(mb, S, (-.18, .15, top+.56), (.8, .85, .34), -12)
    el_snow(mb, R, [(.0, .05, top+.42), (-.2, .15, top+.71), (.45, -.25, top+.40), (.85, -.4, top+.0), (-.45, -.3, top+.38)], (.24, .46))
    el_bush(mb, R, (1.25, -.55, 4.75), .75, 120); el_bush(mb, R, (-.95, -.85, 2.55), .72, 110); el_bush(mb, R, (-.55, -.75, 4.35), .5, 70)
    el_snow(mb, R, [(-1.0, -.6, 2.4), (-.65, -.85, 2.42)], (.3, .42))
    el_bracket(mb, R, .55, -.72, 3.7, 1.85, .55)
    es_red(mb, R, (.05, -1.33, 2.02), (1.25, .2, .2), rz=-4, long=0)
    es_plate(mb, R, (.42, -1.45, 1.96), (.17, .05, .34), rivets=((0, -.03, .1), (0, -.03, -.1)))
    el_pebbles(mb, S, [(S.uniform(-2.6, 2.6), S.uniform(-2.1, -1.2)) for _ in range(12)])
    for i in range(4): el_block(mb, S, (1.05+.12*i, -1.35-.36*i, .02), (.7, .32, .09), S.uniform(-10, 10), S.choice(EL_FLAG), cheap=True)
    el_grass(mb, R, [(x, y, 0) for x, y in ((-1.9, -1.2), (-1.0, -1.85), (.25, -1.55), (2.15, -1.05), (2.4, .2), (-2.45, .35), (.5, -1.9), (-.3, -1.75))], 1.1)
    el_moss(mb, R, [(R.uniform(-2, 2), R.uniform(-1.6, -1.0), .05) for _ in range(9)])
    el_shade(mb, 0, 2.6)
    return mb, [((-2.3, -1.3, -.2), (2.3, 1.9, 1.7)), ((-1.0, -.95, 1.7), (1.4, 1.05, 4.0)), ((-.95, -1.0, 4.0), (1.85, 1.15, top+.7))]


def mountain_crag_arch(_):
    """Arco naturale a strati di ardesia (tavola 136): passaggio largo 2,6 m, conci squadrati, neve in chiave."""
    mb = MB(); S, R = el_rng('mountain_crag_arch')
    for sg in (-1, 1):
        z = -.05
        for i, (w, d, h) in enumerate(((2.25, 2.0, .62), (1.75, 1.7, .56), (1.95, 1.8, .50), (1.55, 1.55, .60), (1.80, 1.7, .52))):
            el_core(mb, (sg*(1.45+w*.34), 0, z+h/2), (w*.62, d*.62, h*1.2))
            cut = S.uniform(.45, .62) if i % 2 == 0 else 1.
            x0 = 1.36+S.uniform(0, .07)
            for part, off in ((cut, 0.), (1.-cut, cut)):
                if part <= 0: continue
                el_block(mb, S, (sg*(x0+w*(off+part/2)), S.uniform(-.12, .12), z+h/2), (w*part-.03, d*S.uniform(.88, 1.04), h*1.04), S.uniform(-6, 6), jit=.09, bev=.09)
            z += h*.97
    # conci dell'arco, con la faccia lunga lungo il raggio
    N = 7
    for i in range(N):
        a = math.pi*(i+.5)/N; deg = math.degrees(a)-90
        x, z = -math.cos(a)*1.90, 2.62+math.sin(a)*1.55
        top = 2 <= i <= 4
        el_block(mb, S, (x, S.uniform(-.09, .09), z), (.92, S.uniform(1.45, 1.7), S.uniform(.86, 1.02)), S.uniform(-4, 4), jit=.08, bev=.10, ry=deg)
        # lastra di strato appoggiata sull'estradosso
        ox, oz = -math.cos(a)*2.52, 2.62+math.sin(a)*2.12
        el_block(mb, S, (ox, S.uniform(-.1, .1), oz), (1.02, S.uniform(1.15, 1.45), .34), S.uniform(-7, 7), S.choice(EL_FLAG), jit=.13, bev=.08, ry=deg)
        if top:
            el_block(mb, S, (ox*1.02, S.uniform(-.08, .08), oz+.2), (.98, 1.05, .15), S.uniform(-10, 10), '#E6EEFC', jit=.22, bev=.06, ry=deg)
    el_snow(mb, R, [(-1.35, -.55, 4.55), (-.6, -.62, 4.82), (.15, -.6, 4.93), (.85, -.55, 4.74), (1.5, -.3, 4.45)], (.2, .34))
    for x, y, z, s_ in ((2.45, -.25, 3.75, .78), (1.75, .15, 4.3, .55), (-2.5, -.2, 3.62, .7), (-3.1, -.8, 1.2, .55), (2.95, -.7, 1.1, .6), (-1.9, .3, 4.2, .5)): el_bush(mb, R, (x, y, z), s_, 90)
    el_moss(mb, R, [(x, -.78+R.uniform(-.06, .1), z) for x, z in ((-2.3, 3.95), (-1.7, 4.45), (1.2, 4.72), (1.95, 4.28), (2.55, 3.6), (-2.75, 2.7), (-3.0, 1.68), (-1.5, 1.1), (2.0, 2.2), (2.9, 1.7), (-2.2, .62))], (.18, .3))
    el_grass(mb, R, [(x, y, z) for x, y, z in ((1.9, -.4, 4.42), (2.45, -.45, 3.95), (-2.0, -.4, 4.3), (-2.6, -.45, 3.75), (.9, .35, 4.85), (-3.1, -.6, 1.65), (3.0, -.55, 1.65))], 1.25)
    el_bracket(mb, R, -2.15, -.95, 1.95, 1.0, .42)
    # pietre cadute ai piedi
    for sg in (-1, 1):
        for x, y, q, a in ((3.55, -.75, .62, 20), (3.75, .45, .8, -30), (2.1, -1.2, .4, 50), (2.3, 1.15, .55, 5), (3.2, -1.25, .3, 70)):
            el_block(mb, S, (sg*x, y+S.uniform(-.1, .1), q*.3), (q*1.15, q, q*.8), sg*a, jit=.2, rx=S.uniform(-14, 14), ry=sg*S.uniform(6, 22))
    el_pebbles(mb, S, [(S.choice((-1, 1))*S.uniform(1.4, 4.1), S.uniform(-1.6, 1.3)) for _ in range(18)])
    el_grass(mb, R, [(x, y, 0) for x, y in ((-3.9, -.8), (-2.6, -1.35), (-1.35, -1.0), (1.35, -.95), (2.7, -1.4), (4.0, -.3), (-1.4, .95), (1.4, 1.0))], 1.1)
    el_shade(mb, 0, 2.2)
    return mb, [((-3.7, -1.05, -.2), (-1.3, 1.05, 2.7)), ((1.3, -1.05, -.2), (3.7, 1.05, 2.7)), ((-2.9, -.85, 2.7), (-.9, .85, 4.3)), ((.9, -.85, 2.7), (2.9, .85, 4.3)), ((-.9, -.85, 3.55), (.9, .85, 4.9))]


def mountain_terrace_ledge(_):
    """Terrazza a tre gradoni (0,7 / 1,4 / 2,1 m) con cordoli di legno, scale di pietra e prato."""
    mb = MB(); S, R = el_rng('mountain_terrace_ledge')
    X = 2.9; Y = (-2.5, -.9, .7, 2.5); H = .7; STAIR = ((.75, 1.95), (-.85, .25), (-2.2, -1.1))
    for i in range(3):
        y0, z0, z1 = Y[i], i*H, (i+1)*H; sx0, sx1 = STAIR[i]
        el_core(mb, (0, (y0+.3+Y[3])/2, z0+(H-.1)/2), (2*X-.45, Y[3]-y0-.6, H-.1))
        # fronte, lasciando il vano della scala
        el_wall(mb, S, (-X, y0+.17), (sx0, y0+.17), z0, z1-.1, .34, .3, (.72, 1.1))
        el_wall(mb, S, (sx1, y0+.17), (X, y0+.17), z0, z1-.1, .34, .3, (.72, 1.1))
        el_wall(mb, S, (-X+.17, Y[i+1]), (-X+.17, y0+.34), z0, z1-.1, .34, .3, (.55, .85), cheap=True)
        el_wall(mb, S, (X-.17, y0+.34), (X-.17, Y[i+1]), z0, z1-.1, .34, .3, (.55, .85), cheap=True)
        # cordolo di legno, paletti e cappucci rossi
        for a, b in ((-X, sx0), (sx1, X)):
            if b-a > .2: es_wood(mb, R, ((a+b)/2, y0+.1, z1-.05), (b-a, .24, .15), '#8A5E3A', long=0)
        for sg in (-1, 1):
            es_wood(mb, R, (sg*(X-.11), (y0+Y[i+1])/2+.1, z1-.05), (.24, Y[i+1]-y0, .15), '#8A5E3A', long=1)
            es_wood(mb, R, (sg*(X+.02), y0+.02, (z0+z1)/2+.03), (.19, .19, H+.06), '#6E4A30', long=2)
            es_red(mb, R, (sg*(X+.02), y0+.02, z1+.12), (.23, .23, .14), chips=2)
            es_plate(mb, R, (sg*(X+.02), y0-.085, z1-.12), (.15, .045, .3), rivets=((0, -.03, .08), (0, -.03, -.08)))
        for x in (sx0-.09, sx1+.09):
            es_wood(mb, R, (x, y0+.02, (z0+z1)/2+.02), (.15, .17, H+.04), '#6E4A30', long=2)
        # scala: quattro gradini che rientrano nel gradone sopra il fronte
        rise = H/4
        for s_ in range(4):
            y = y0-.36+s_*.2; zt = z0+rise*(s_+1)
            el_block(mb, S, ((sx0+sx1)/2, y+.19, zt-rise/2), (sx1-sx0-.04, .34, rise+.015), S.uniform(-.8, .8), S.choice(EL_FLAG), .05)
            el_core(mb, ((sx0+sx1)/2, y+.2, (z0+zt-rise)/2), (sx1-sx0-.1, .28, max(.02, zt-rise-z0)))
        for x in (sx0-.02, sx1+.02):
            es_beam2(mb, R, (x, y0-.45, z0+.08), (x, y0+.3, z1+.02), .12, .14, '#B9A06C' if i == 0 else '#8A5E3A')
        # piano: prato, lastre, ciuffi (la scala superiore resta libera)
        yb = Y[i+1]+(.16 if i < 2 else -.05)
        el_surface(mb, R, -X+.2, sx0, y0+.22, yb, z1-.07, EL_TURF, 8, 4)
        el_surface(mb, R, sx1, X-.2, y0+.22, yb, z1-.07, EL_TURF, 3, 4)
        el_surface(mb, R, sx0, sx1, y0+.45, yb, z1-.072, EL_TURF, 2, 3)
        el_flags(mb, S, sx0-.1, sx1+.1, y0+.42, Y[i+1]-.1, z1-.005, .62, .85, cheap=True)
        el_flags(mb, S, -X+.3, X-.3, y0+.3, Y[i+1]-.15, z1-.035, .8, .16, cheap=True)
        el_grass(mb, R, [(R.uniform(-X+.3, X-.3), R.uniform(y0+.25, Y[i+1]-.1), z1-.05) for _ in range(12)], .65, .09)
        el_moss(mb, R, [(R.uniform(-X, X), y0-.0, R.uniform(z0+.1, z1-.15)) for _ in range(7)], (.06, .13))
        for _ in range(12):                                                        # fiorellini bianchi
            p = Vector((R.uniform(-X+.4, X-.4), R.uniform(y0+.3, Y[i+1]-.2), z1+R.uniform(.03, .12)))
            if C.lod < 2: es_add(mb, [p+Vector((-.025, 0, 0)), p+Vector((0, -.025, .008)), p+Vector((.025, 0, 0)), p+Vector((0, .025, .008))], [(0, 1, 2, 3)], '#F2F0E4', 1.1)
    for x, y, z, s_ in ((-2.25, -.45, .7, .55), (-1.6, -1.75, .7, .42), (-2.3, 1.2, 1.4, .5), (.9, 1.05, 1.4, .42), (-1.9, 2.05, 2.1, .7), (-.55, 2.15, 2.1, .65), (2.2, 2.05, 2.1, .52), (2.35, .15, 1.4, .42)):
        el_bush(mb, R, (x, y, z-.08), s_, 46)
    # schiena: muro pieno fino in cima
    el_wall(mb, S, (X, Y[3]-.17), (-X, Y[3]-.17), 0, 2.0, .34, .4, (.7, 1.1), cheap=True)
    el_pebbles(mb, S, [(S.uniform(-X-.3, X+.3), Y[0]-S.uniform(.15, .55)) for _ in range(6)]+[(S.choice((-1, 1))*(X+S.uniform(.15, .4)), S.uniform(-2, 2.3)) for _ in range(8)])
    el_grass(mb, R, [(x, y, 0) for x, y in ((-2.4, -2.62), (-.4, -2.65), (2.5, -2.6), (-3.1, -.3), (3.12, .9))], .9)
    col = [((-X, Y[0], -.2), (.75, Y[1], .7)), ((1.95, Y[0], -.2), (X, Y[1], .7)), ((-X, Y[1], -.2), (-.85, Y[2], 1.4)), ((.25, Y[1], -.2), (X, Y[2], 1.4)), ((-X, Y[2], -.2), (-2.2, Y[3], 2.1)), ((-1.1, Y[2], -.2), (X, Y[3], 2.1))]
    for i in range(3):
        sx0, sx1 = STAIR[i]; y0 = Y[i]
        col.append(((sx0, y0-.4, -.2), (sx1, y0+.45, 0), i*H+.02, (i+1)*H))
        col.append(((sx0, y0+.45, -.2), (sx1, Y[i+1], (i+1)*H)))
    return mb, col


def mountain_snow_boulder(_):
    """Grande masso sfaccettato con cappuccio di neve e corona di sassi."""
    mb = MB(); S, R = el_rng('mountain_snow_boulder')
    el_rock(mb, S, (0, 0, 1.12), (1.55, 1.38, 1.5), 15, '#CDC6BA', snow=.34, cuts=24)
    el_rock(mb, S, (-.55, -.5, .55), (.8, .7, .75), 40, moss=.55)
    el_rock(mb, S, (1.4, -.35, .34), (.62, .55, .65), -20, snow=.7, tilt=15)
    el_rock(mb, S, (1.75, .35, .2), (.36, .34, .42), 60, tilt=20)
    el_rock(mb, S, (-1.5, .4, .22), (.5, .45, .45), 10, moss=.55)
    el_pebbles(mb, S, [(math.cos(a)*S.uniform(1.6, 2.1), math.sin(a)*S.uniform(1.4, 1.9)) for a in [i*.42 for i in range(15)]], (.07, .2))
    el_snow(mb, R, [(1.55, -.75, .0), (-.6, -1.35, .0), (.9, 1.3, 0), (1.45, -.3, .82)], (.2, .38))
    el_snow(mb, R, [(.0, -.05, 2.33), (-.35, .2, 2.3), (.4, .15, 2.3)], (.32, .46))
    el_moss(mb, R, [(-1.0, -.85, .95), (-.35, -1.0, 1.0), (.75, -1.05, .55), (.95, -.75, 1.75), (-1.2, .3, 1.5), (1.1, .5, 1.5)], (.13, .24))
    el_grass(mb, R, [(x, y, 0) for x, y in ((-1.7, -.5), (-1.45, -.9), (-.25, -1.55), (.35, -1.5), (1.2, -1.05), (-1.0, 1.3), (1.6, .9))], 1.35)
    el_bush(mb, R, (-1.65, -.15, .0), .65, 80)
    el_shade(mb, 0, 1.6)
    return mb, [((-1.45, -1.2, -.2), (1.45, 1.2, 1.5)), ((-1.0, -.85, 1.5), (1.0, .85, 2.3))]


# ================================================================ tavola 139
def el_water(mb, f, nu, nv, sd, foam=0., double=False, flip=False):
    if C.lod == 2: nu, nv = max(1, nu//3), max(1, nv//3)
    elif C.lod == 1: nu, nv = max(1, nu*2//3), max(1, nv//2)
    water_sheet(mb, f, nu, nv, sd, foam, flip, double)


def el_fall(mb, R, x0, x1, y, z0, z1, sd):
    """Lama d'acqua che scavalca il labbro in y e cade verso -Y, con schiuma al piede."""
    el_water(mb, lambda u, v: Vector((lerp(x0, x1, v)+.02*math.sin(u*9+v*13), y+.06-.30*u-.05*math.sin(v*11)*u, z1-(z1-z0)*u**1.7)), 6, 6, sd, .7, double=True)
    for _ in range(L3(7, 4, 2)):
        p = (R.uniform(x0-.05, x1+.05), y-.27+R.gauss(0, .06), z0+.01)
        es_snow(mb, R, p, R.uniform(.04, .085)) if C.lod < 2 else None


def mountain_sluice_cascade(_):
    """Canale a tre salti (0,4 m l'uno) con chiuse vermiglie, sponde di pietra e passerelle."""
    mb = MB(); S, R = el_rng('mountain_sluice_cascade')
    Y = (-3.3, -1.3, .7, 3.0); W = .62
    for i in range(3):
        y0, y1 = Y[i], Y[i+1]; z = .16+i*.42; zt = z+.22
        for sg in (-1, 1):
            xo = sg*(W+.52)
            el_core(mb, (sg*(W+.40), (y0+y1)/2, zt/2-.03), (.5, y1-y0-.06, zt-.08))
            el_wall(mb, S, (xo+sg*.02, y0), (xo+sg*.02, y1), 0, zt-.07, .28, .27, (.65, 1.0))
            el_wall(mb, S, (sg*(W+.13), y0), (sg*(W+.13), y1), max(0, z-.35), zt-.07, .24, .3, (.55, .85), cheap=True)
            el_flags(mb, S, min(sg*W, sg*(W+.68)), max(sg*W, sg*(W+.68)), y0, y1, zt, .6, 1., .11, cheap=True)
            el_wall(mb, S, (sg*(W+.04), y0+.1), (sg*(W+.64), y0+.1), 0, zt-.07, .22, .22, (.3, .5), cheap=i > 0)
        el_water(mb, lambda u, v, y0=y0, y1=y1, z=z: Vector((lerp(-W, W, v), lerp(y1+.05, y0+.04, u), z)), 8, 6, i*3, .25, flip=False)
        el_core(mb, (0, (y0+y1)/2+.06, max(.02, z-.12)/2), (2*W, y1-y0-.12, max(.02, z-.12)))
        el_block(mb, S, (0, y0+.13, z-.09), (2*W+.04, .24, .12), 0, '#4C5670', .04)
        if i: el_fall(mb, R, -.40, .40, y0+.02, z-.42+.012, z+.015, 20+i)
        else: el_fall(mb, R, -.40, .40, y0+.02, .02, z+.015, 20)
        # chiusa
        gy = y0+.22
        for sg in (-1, 1):
            el_gate_post(mb, R, sg*.54, gy, 1.02, .16, False, z-.08)
            es_beam2(mb, R, (sg*1.05, gy+.02, zt), (sg*.6, gy+.02, z+.55), .09, .11, '#8A5E3A')
        es_red(mb, R, (0, gy, z+.76), (1.55, .15, .16), long=0)
        es_red(mb, R, (0, gy, z+.95), (1.22, .11, .09), long=0)
        for sg in (-1, 1): es_plate(mb, R, (sg*.54, gy-.095, z+.76), (.2, .045, .2), rivets=((-.06, -.03, 0), (.06, -.03, 0)))
        es_ring(mb, (0, gy-.12, z+.68), .085, .017, ES_BRASS, n=L3(9, 7, 5))
        # passerella di assi sulla sponda
        sg = 1 if i != 1 else -1
        for k in range(4):
            es_wood(mb, R, (sg*(W+.52), y0+.55+k*.23, zt+.035), (.92, .21, .06), EL_PLANK, long=0)
        el_moss(mb, R, [(s_*R.uniform(W+.1, W+.7), R.uniform(y0, y1), zt-.02) for s_ in (-1, 1) for _ in range(5)], (.07, .15))
        el_grass(mb, R, [(s_*(W+R.uniform(.5, .72)), R.uniform(y0+.1, y1-.1), zt-.02) for s_ in (-1, 1) for _ in range(3)], .75)
    # pozza di uscita
    el_water(mb, lambda u, v: Vector((lerp(-W, W, v), lerp(Y[0]+.04, Y[0]-.75, u), .035)), 5, 6, 40, .1)
    for sg in (-1, 1):
        for k in range(3): el_block(mb, S, (sg*(W+.18), Y[0]-.15-.3*k, .06), (.34, .28, .15), S.uniform(-12, 12), S.choice(EL_FLAG))
    el_bush(mb, R, (-1.05, 2.6, 1.15), .7, 90); el_bush(mb, R, (1.1, -.5, .68), .42, 50)
    el_pebbles(mb, S, [(S.choice((-1, 1))*S.uniform(1.35, 1.65), S.uniform(-3.5, 3)) for _ in range(12)])
    col = []
    for i in range(3):
        zt = .38+i*.42
        col += [((-W-.68, Y[i], -.2), (-W, Y[i+1], zt)), ((W, Y[i], -.2), (W+.68, Y[i+1], zt)), ((-W, Y[i], -.2), (W, Y[i+1], .16+i*.42-.12 if i else .02))]
    return mb, col


def mountain_spring_basin(_):
    """Vasca di sorgente in pietra: polla color giada, getto dal masso, sfioro davanti."""
    mb = MB(); S, R = el_rng('mountain_spring_basin')
    A, B = 2.0, 1.55
    def rim(a, k=1.): q = 1+.08*math.sin(a*3+.7)+.05*math.sin(a*5); return (math.cos(a)*A*q*k, math.sin(a)*B*q*k)
    n = 24
    for c, z, h in ((0, .12, .25), (1, .355, .22)):
        for i in range(n):
            a = 2*math.pi*(i+.5*c)/n; x, y = rim(a); tx, ty = rim(a+.1); tg = math.degrees(math.atan2(ty-y, tx-x))
            notch = abs(a-1.5*math.pi) < .2
            if notch and c: continue
            l = 2*math.pi*math.hypot(math.sin(a)*A, math.cos(a)*B)/n
            el_block(mb, S, (x, y, z), (l*1.03, S.uniform(.40, .52), h*S.uniform(.9, 1.1)), tg+S.uniform(-5, 5), S.choice(EL_ROCK), .11)
    m = L3(32, 20, 10); old = getattr(mb, 't', None); mb.t = None
    rings = L3(7, 4, 2); vs, cs = [(0, 0, .30)], [hx('#1E6E66')]
    for j in range(1, rings+1):
        for i in range(m):
            a = 2*math.pi*i/m; t = j/rings; x, y = rim(a, .93*t); vs.append((x, y, .30))
            q = n3((x*3.1, y*3.1, 2), 1.); c_ = [lerp(a_, b_, t**2) for a_, b_ in zip(hx('#1F726A'), hx('#57AE98'))]
            if q > .22: c_ = [u*1.22 for u in c_]
            if n3((x*6, y*6, 8), 1.) > .42: c_ = [u*.74 for u in c_]
            cs.append(tuple(min(1, u) for u in c_))
    F = [(0, 1+i, 1+(i+1) % m) for i in range(m)]+[(1+(j-1)*m+i, 1+j*m+i, 1+j*m+(i+1) % m, 1+(j-1)*m+(i+1) % m) for j in range(1, rings) for i in range(m)]
    mb.add(vs, F, [uv(PLASTER, tri_wave(v[0]*.4), tri_wave(v[1]*.4)) for v in vs], cs); mb.t = old
    # spalla rocciosa con la bocca e il masso a tettoia
    for x, y, z, sx, sy, sz in ((-1.05, 1.5, .5, .62, .6, .55), (-.45, 1.68, .45, .7, .55, .9), (.3, 1.72, .5, .75, .6, 1.0), (-1.05, 1.5, .88, .5, .5, .22)):
        el_block(mb, S, (x, y, z), (sx, sy, sz), S.uniform(-10, 10), None, .15)
    el_rock(mb, S, (.75, 1.6, 1.22), (1.05, .75, .52), -12, snow=.86, moss=.5)
    el_block(mb, S, (-.55, 1.28, .84), (.46, .5, .09), 4, '#707C98', .05)
    el_water(mb, lambda u, v: Vector((-.55+(v-.5)*(.3+.12*u), 1.14-.3*u, .885-.58*u**1.8)), 6, 5, 5, .7, double=True)
    el_water(mb, lambda u, v: Vector((-.55+(v-.5)*.3, lerp(1.45, 1.13, u), .89)), 2, 3, 6, .2)
    # sfioro davanti
    y0 = rim(1.5*math.pi)[1]
    el_water(mb, lambda u, v: Vector(((v-.5)*(.55+.2*u), y0+.3-.62*u, .30-max(0, u-.45)**1.3*.62)), 7, 5, 9, .5, double=True)
    el_water(mb, lambda u, v: Vector(((v-.5)*(.8+.25*u), lerp(y0-.3, y0-.95, u), .03)), 4, 4, 11, .2)
    for i in range(L3(12, 6, 2)): es_snow(mb, R, (R.uniform(-.35, .35), y0-.33+R.gauss(0, .05), .04), R.uniform(.04, .08))
    el_moss(mb, R, [(*rim(R.uniform(0, 6.28), R.uniform(.96, 1.1)), .45) for _ in range(26)], (.08, .18))
    el_grass(mb, R, [(*rim(a, 1.03), .42) for a in (.15, .45, 2.5, 2.75, 3.3, 5.9)], 1.5)
    el_grass(mb, R, [(*rim(a, 1.18), 0) for a in (.3, 1.0, 2.2, 3.6, 4.2, 5.4, 6.0)], 1.)
    el_bush(mb, R, (-1.75, 1.1, .2), .65, 85); el_bush(mb, R, (1.65, -1.25, -.05), .4, 50)
    with put(mb, -1.5, 1.75, 0): es_tube(mb, [(0, 0, 0), (.03, 0, .7), (-.02, 0, 1.25)], [.09, .07, .03], '#6E4C38')
    for x, z, s_ in ((-1.5, 1.35, .34), (-1.65, 1.0, .42), (-1.32, .82, .36)): needle_pad(mb, R, (x, 1.75, z), s_, s_*.85, s_*.45, 90)
    el_pebbles(mb, S, [(*rim(S.uniform(0, 6.28), S.uniform(1.22, 1.38)),) for _ in range(16)])
    col = [((-2.2, -.95, -.2), (-1.6, .95, .46)), ((1.6, -.95, -.2), (2.2, .95, .46)), ((-1.75, -1.6, -.2), (-.45, -.9, .46)), ((.45, -1.6, -.2), (1.75, -.9, .46)), ((-1.75, .9, -.2), (-1.1, 1.65, .5)), ((-1.35, 1.25, -.2), (.7, 2.05, 1.0)), ((-.1, 1.0, .7), (1.75, 2.2, 1.65)), ((-1.6, -.9, -.2), (1.6, .9, .06))]
    return mb, col


def mountain_slab_bridge(_):
    """Ponticello a due lastroni su spalle di pietra, parapetto rosso, gradini ai capi e rio di sotto."""
    mb = MB(); S, R = el_rng('mountain_slab_bridge')
    D = 1.0; W = .95; AB = 1.45
    for sg in (-1, 1):
        el_core(mb, (sg*(AB+.36), 0, (D-.24)/2), (.6, 2*W-.35, D-.24))
        el_wall(mb, S, (sg*AB, -W), (sg*AB, W), 0, D-.2, .34, .26, (.4, .65))
        for y in (-W+.03, W-.03): el_wall(mb, S, (sg*(AB+.1), y), (sg*(AB+.72), y), 0, D-.2, .3, .26, (.32, .55))
        el_flags(mb, S, min(sg*(AB-.18), sg*(AB+.78)), max(sg*(AB-.18), sg*(AB+.78)), -W-.08, W+.08, D-.12, .5, 1., .12)
        for k in range(4):                                                         # gradini: 0,88 -> 0,22
            h = .88-.22*k; x = sg*(AB+.95+.34*k)
            el_block(mb, S, (x, S.uniform(-.02, .02), h-.09), (.40, 1.55+.08*k, .19), S.uniform(-2.5, 2.5), S.choice(EL_FLAG), .06)
            el_core(mb, (x, 0, max(.02, h-.17)/2), (.30, 1.35, max(.02, h-.17)))
            for y in (-.72, .72): el_block(mb, S, (x, y*(1+.04*k), (h-.17)/2), (.34, .26, max(.08, h-.17)), S.uniform(-6, 6), cheap=C.lod > 0)
    for y, w_ in ((-.36, .68), (.37, .72)):
        el_block(mb, S, (S.uniform(-.04, .04), y, D-.04), (3.42, w_, .20), 0, S.choice(('#828A9C', '#777F94')), .045, .04)
    for x in (-1.3, 1.3):
        es_block(mb, R, (x, 0, D+.075), (.09, .46, .03), ES_BRONZE, 0, .02, .008, PLASTER, 1.0)
        for y in (-.2, .2): es_dome(mb, (x, y, D+.09), .03, ES_BRASS, (0, 0, 1))
    for x in (-1.38, 1.38): el_gate_post(mb, R, x, W-.03, .92, .14, True, D-.1)
    es_wood(mb, R, (0, W-.03, D+.62), (3.15, .09, .09), '#8A5E3A', long=0)
    es_red(mb, R, (-1.2, W-.03, D+.62), (.3, .11, .11), chips=1); es_red(mb, R, (1.2, W-.03, D+.62), (.3, .11, .11), chips=1)
    es_plate(mb, R, (0, W-.085, D+.62), (.26, .03, .12), rivets=((-.07, -.02, 0), (.07, -.02, 0)))
    el_water(mb, lambda u, v: Vector((lerp(-AB+.3, AB-.3, v)+.08*math.sin(u*7), lerp(1.9, -1.9, u), .035)), 14, 7, 3, .15)
    for sg in (-1, 1):
        for k in range(9): el_block(mb, S, (sg*(AB-.24)+S.uniform(-.08, .08), -1.75+.43*k, .07), (S.uniform(.26, .42), S.uniform(.3, .45), S.uniform(.13, .24)), S.uniform(-20, 20), None, .2, cheap=C.lod > 0)
        es_wood(mb, R, (sg*(AB-.36), -1.45, .19), (.16, 1.1, .11), '#6E4A30', long=1, rz=sg*4)
    el_pebbles(mb, S, [(S.uniform(-.8, .8), S.uniform(-1.8, 1.8)) for _ in range(9)], (.08, .17), '#5A6A7E')
    el_bush(mb, R, (-2.0, -1.2, .0), .62, 90); el_bush(mb, R, (-2.45, 1.2, .0), .75, 100)
    el_moss(mb, R, [(s_*R.uniform(AB, AB+.7), y, D-.14) for s_ in (-1, 1) for y in (-1.0, 1.0) for _ in range(3)], (.09, .17))
    el_grass(mb, R, [(x, y, z) for x, y, z in ((1.85, .95, D-.1), (-1.9, .9, D-.1), (2.1, -1.05, 0), (1.55, -1.35, 0), (-1.5, -1.45, 0), (2.9, .95, 0), (-3.0, -.9, 0))], 1.3)
    el_snow(mb, R, [(2.0, -.9, D-.1), (-2.9, .85, .0), (1.55, 1.5, .1)], (.14, .24))
    col = [((-AB-.78, -W-.05, D-.3), (AB+.78, W+.05, D+.06)), ((-AB-.78, -W, -.2), (-AB+.15, W, D-.3)), ((AB-.15, -W, -.2), (AB+.78, W, D-.3)), ((AB+.76, -.82, -.2), (AB+2.18, .82, 0), D, .08, 'x'), ((-AB-2.18, -.82, -.2), (-AB-.76, .82, 0), .08, D, 'x'), ((-1.45, W-.1, D), (1.45, W+.04, D+.75))]
    return mb, col


# ================================================================ tavola 140
def el_splinter(mb, R, p, d, t=.16, col='#8A6240'):
    """Testata di trave spezzata: schegge aguzze."""
    p, d = Vector(p), Vector(d).normalized(); s_ = d.orthogonal().normalized(); u = d.cross(s_)
    for i in range(L3(6, 4, 2)):
        o = s_*R.uniform(-.4, .4)*t+u*R.uniform(-.4, .4)*t; L = R.uniform(.1, .34); q = t*.22
        vs = [p+o+s_*q, p+o+u*q, p+o-s_*q, p+o-u*q, p+o*1.25+d*L]
        es_add(mb, vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], R.choice((col, '#B98A58', '#6E4A30')), R.uniform(.85, 1.15), r=W_PAINT[1])


def el_tree(mb, R, base, s=1., pads=()):
    """Alberello contorto dalle foglie tonde a rosetta."""
    b = Vector(base)
    for pts, r0, r1 in pads:
        P_ = [b+Vector(p)*s for p in pts]
        es_tube(mb, P_, [lerp(r0, r1, i/(len(P_)-1))*s for i in range(len(P_))], '#9A8566', jit=.22, seed=len(P_))


def el_rosette(mb, R, p, s):
    p = Vector(p)
    leaves(mb, R, p, (s, s*.9, s*.5), L3(int(54*s), int(34*s), int(18*s)), ('#8DBA58', '#B0D472', '#5E8F42'), L3(.22, .30, .42))


def mountain_ruin_tower(_):
    """Torretta crollata su uno zoccolo di roccia: porta ad arco, montante e trave vermigli, scale."""
    mb = MB(); S, R = el_rng('mountain_ruin_tower')
    Z = .9
    # zoccolo di roccia
    el_core(mb, (0, 0, Z/2-.05), (4.0, 3.7, Z-.14), '#4A536C')
    for i in range(22):
        a = 2*math.pi*i/22; x, y = math.cos(a), math.sin(a); k = (abs(x)**4+abs(y)**4)**-.25
        if y < -.8 and -.75 < x*k*2.2+.45 < .75: continue
        el_rock(mb, S, (x*k*2.15+S.uniform(-.1, .1), y*k*2.0+S.uniform(-.1, .1), .42+S.uniform(-.08, .08)), (.58, .5, S.uniform(.62, .85)), math.degrees(a)+90+S.uniform(-20, 20), snow=.78 if i % 3 == 0 else 0, moss=.7, cuts=9)
    el_flags(mb, S, -1.9, 1.9, -1.8, 1.75, Z, .72, .9, .1, cheap=True)
    for i in range(5):
        h = Z-.18*(i+1)+.18; y = -1.98-.3*i
        el_block(mb, S, (-.5, y+.08, h-.1), (1.35+.08*i, .38, .2), S.uniform(-3, 3), S.choice(EL_FLAG), .07)
        el_core(mb, (-.5, y+.1, max(.02, h-.18)/2), (1.2, .28, max(.02, h-.18)))
    # muri: davanti con porta, sinistro alto, dietro e destro crollati
    X0, X1, Y0, Y1 = -1.55, .9, -1.05, 1.35
    door = lambda u, z: abs(u-1.05) < .55 and z < Z+1.6+max(0, .55-abs(u-1.05))*1.1
    win = lambda cu, cz: (lambda u, z: abs(u-cu) < .26 and abs(z-cz) < .34)
    def jag(pts, sd):
        def f(u):
            for (a, za), (b, zb) in zip(pts, pts[1:]):
                if a <= u <= b: return lerp(za, zb, (u-a)/(b-a))+.22*n3((u*3.3, sd, 0), 1.)
            return pts[-1][1]
        return f
    el_wall(mb, S, (X0, Y0), (X1, Y0), Z, Z+3.9, .38, .31, (.45, .7), jag(((0, 3.9+Z), (.5, 3.7+Z), (.8, 2.8+Z), (1.6, 3.0+Z), (2.45, 2.5+Z)), 1), lambda u, z: door(u, z) or win(1.2, Z+2.65)(u, z))
    el_wall(mb, S, (X0, Y1), (X0, Y0), Z, Z+4.2, .38, .33, (.5, .8), jag(((0, 3.4+Z), (1.0, 3.2+Z), (1.6, 4.2+Z), (2.4, 4.1+Z)), 2), win(1.2, Z+2.7), cheap=True)
    el_wall(mb, S, (X1, Y1), (X0, Y1), Z, Z+3.6, .38, .36, (.6, .9), jag(((0, 1.0+Z), (.9, 2.2+Z), (1.5, 2.0+Z), (2.45, 3.5+Z)), 3), cheap=True)
    el_wall(mb, S, (X1, Y0), (X1, Y1), Z, Z+2.4, .38, .3, (.4, .65), jag(((0, 2.3+Z), (.6, 1.3+Z), (1.5, .5+Z), (2.4, 1.1+Z)), 4))
    # arco della porta
    dx = X0+1.05
    for i in range(7):
        a = math.pi*(i+.5)/7; el_block(mb, S, (dx-math.cos(a)*.6, Y0-.03, Z+1.55+math.sin(a)*.66), (.30, .46, .24), 0, '#76809A', .06, ry=math.degrees(a)-90)
    for sg in (-1, 1):
        for k in range(4): el_block(mb, S, (dx+sg*.63, Y0-.04, Z+.2+k*.39), (.2, .46, .37), 0, '#76809A', .05)
    es_add(mb, [(dx-.56, Y0+.2, Z), (dx+.56, Y0+.2, Z), (dx+.56, Y0+.2, Z+1.6), (dx, Y0+.2, Z+2.15), (dx-.56, Y0+.2, Z+1.6)], [(0, 1, 2, 3, 4)], '#141A2C', .8)
    # ossatura vermiglia
    px, py = X1+.28, Y0-.28
    es_red(mb, R, (px, py, Z+1.95), (.3, .3, 3.9), chips=16, long=2); el_splinter(mb, R, (px, py, Z+3.9), (.1, 0, 1), .28, '#B4371F')
    es_red(mb, R, ((X0+X1)/2+.25, py+.02, Z+2.32), (X1-X0+1.0, .24, .27), chips=14, long=0)
    es_red(mb, R, (px, .35, Z+2.32), (.24, 2.1, .27), chips=10, long=1)
    el_splinter(mb, R, ((X0+X1)/2+.25+(X1-X0+1.0)/2, py+.02, Z+2.32), (1, 0, -.1), .24)
    for x, y, d in ((px, py-.17, (0, -1, 0)), (X0+.05, py-.11, (0, -1, 0))):
        es_plate(mb, R, (x, y, Z+2.32), (.42, .05, .33), rivets=((-.12, -.03, .08), (.12, -.03, .08), (-.12, -.03, -.08), (.12, -.03, -.08)), d=d)
    es_plate(mb, R, (px, py-.17, Z+.14), (.36, .05, .26), rivets=((-.1, -.03, 0), (.1, -.03, 0)))
    for sg in (-1, 1): es_beam2(mb, R, (px+sg*.56, py, Z+2.22), (px+sg*.08, py, Z+1.65), .12, .14, '#9A3A24')
    es_beam2(mb, R, (.0, .5, Z+2.5), (1.75, .0, Z+3.85), .2, .2, '#6E4A30'); el_splinter(mb, R, (1.75, .0, Z+3.85), (1.75, -.5, 1.35), .2)
    # macerie, muschio, alberelli
    for _ in range(34):
        x, y = S.uniform(-.2, 1.85), S.uniform(-.55, 1.6); q = S.uniform(.16, .38); hz = max(0, 1-math.hypot(x-.55, y-.6)/1.3)*.85
        el_block(mb, S, (x, y, Z+hz*S.uniform(.4, 1)+q*.3), (q*1.3, q, q*.7), S.uniform(0, 180), None, .25, rx=S.uniform(-20, 20), ry=S.uniform(-20, 20), cheap=q < .34)
    el_moss(mb, R, [(R.uniform(X0, X1), Y0-.15, R.choice((Z+.02, Z+2.45, Z+3.75 if R.random() < .2 else Z+.05))) for _ in range(12)]+[(R.uniform(-1.9, 1.9), R.uniform(-1.85, -1.3), Z) for _ in range(12)], (.09, .2))
    el_grass(mb, R, [(x, y, Z) for x, y in ((-1.85, -1.55), (-.0, -1.6), (1.4, -1.65), (1.85, -.6), (-1.95, .4), (1.7, 1.5), (.3, -1.35))], .9)
    for bx, by, pts, s_ in ((-2.0, -.6, ((0, 0, 0), (-.25, 0, .35), (-.2, -.05, .75), (-.5, -.05, .95)), .34), (2.05, .2, ((0, 0, 0), (.25, -.05, .45), (.2, 0, .8), (.5, -.1, 1.05)), .36)):
        el_tree(mb, R, (bx, by, Z-.05), 1., ((pts, .09, .03),))
        e = Vector((bx, by, Z-.05))+Vector(pts[-1]); el_rosette(mb, R, e, s_); el_rosette(mb, R, e+Vector((.28 if bx < 0 else -.1, -.1, -.3)), s_*.6)
    el_snow(mb, R, [(x, y, z) for x, y, z in ((-1.7, -1.55, Z), (1.65, -1.2, Z), (-1.55, .7, Z+3.45))], (.18, .3))
    el_pebbles(mb, S, [(math.cos(a)*S.uniform(2.6, 3.0), math.sin(a)*S.uniform(2.5, 2.9)) for a in [i*.5 for i in range(13)]], (.12, .26))
    el_shade(mb, 0, 1.3)
    col = [((-2.4, -1.8, -.2), (2.4, 2.25, Z)), ((-1.2, -3.3, -.2), (.2, -1.8, 0), .06, Z), ((X0-.2, Y0-.2, Z), (dx-.55, Y0+.2, Z+3.5)), ((dx+.55, Y0-.2, Z), (X1+.2, Y0+.2, Z+2.6)), ((dx-.55, Y0-.2, Z+2.0), (dx+.55, Y0+.3, Z+2.6)), ((dx-.55, Y0+.1, Z), (dx+.55, Y0+.3, Z+2.0)),
           ((X0-.2, Y0+.2, Z), (X0+.2, Y1+.2, Z+3.6)), ((X0+.2, Y1-.2, Z), (X1+.2, Y1+.2, Z+2.0)), ((X1-.2, Y0+.2, Z), (X1+.2, Y1-.2, Z+1.0))]
    return mb, col


def mountain_ruin_wall_tree(_):
    """Muro di conci spaccato da un albero: radici che scavalcano le pietre, lastra caduta."""
    mb = MB(); S, R = el_rng('mountain_ruin_wall_tree')
    H = 1.75
    for a, b, tops in ((-2.8, -.1, lambda u: H if u < 2.0 else H-(u-2.0)*1.5), (.85, 2.75, lambda u: H-.3 if u > .5 else H-.3-(.5-u)*1.5)):
        el_wall(mb, S, (a, -.18), (b, -.18), .04, H, .34, .3, (.42, .72), tops)
        el_wall(mb, S, (b, .2), (a, .2), .04, H, .34, .3, (.45, .75), lambda u, f=tops, L=b-a: f(L-u))
    for x, w, z in ((-2.2, 1.25, H+.09), (-1.05, 1.0, H+.07), (2.15, 1.15, H-.21)):
        el_block(mb, S, (x, 0, z), (w, .86, .2), S.uniform(-2, 2), '#7E879C', .06)
    el_block(mb, S, (-3.0, -.05, .28), (.5, .75, .52), 8)
    el_block(mb, S, (-2.95, 0, .72), (.42, .7, .34), -6)
    # terra nel varco e albero
    for x, y, z, rx, rz_ in ((.3, .05, .35, .85, .75), (.0, .0, .85, .65, .55), (.55, .1, .7, .55, .5)):
        el_rock(mb, S, (x, y, z), (rx, .42, rz_), S.uniform(0, 90), EL_SOIL, moss=.62, cuts=9)
    T = (.05, .05, 1.25)
    el_tree(mb, R, T, 1., ((((0, 0, -.2), (.22, -.03, .35), (.34, 0, .75), (.06, .03, 1.1), (-.18, 0, 1.45), (-.1, 0, 1.75)), .2, .085),
                             (((.30, 0, .72), (.75, -.03, .9), (1.1, 0, 1.15), (1.45, -.02, 1.2)), .09, .035),
                             (((.02, .03, 1.15), (-.45, 0, 1.35), (-.85, -.05, 1.3), (-1.15, -.05, 1.55)), .085, .03),
                             (((-.1, 0, 1.7), (.25, .03, 2.05), (.6, 0, 2.15)), .06, .025)))
    for p, s_ in (((-.15, 0, 3.15), .55), ((.65, 0, 3.45), .5), ((-1.15, -.05, 2.9), .48), ((1.55, 0, 2.58), .48), ((-.6, .1, 3.5), .42), ((1.15, .1, 2.3), .3), ((-.85, -.1, 2.45), .28)):
        el_rosette(mb, R, p, s_)
    for pts, r0 in (([(.12, -.05, 1.3), (.32, -.38, 1.22), (.55, -.46, .72), (.50, -.50, .32), (.80, -.68, .06), (1.15, -.82, .0)], .11),
                    ([(.0, -.05, 1.25), (-.28, -.34, 1.05), (-.22, -.44, .65), (-.45, -.52, .18), (-.75, -.66, .0)], .085),
                    ([(.2, -.05, 1.25), (.75, -.30, 1.1), (.90, -.42, .6), (.75, -.55, .15), (.45, -.85, .0)], .075),
                    ([(.05, -.1, 1.15), (.12, -.45, .80), (.18, -.55, .30), (.05, -.95, .02)], .06),
                    ([(.1, .1, 1.3), (.4, .42, .9), (.35, .55, .35), (.6, .75, .0)], .09)):
        es_tube(mb, pts, [r0*(1-.75*i/(len(pts)-1)) for i in range(len(pts))], '#A8936F', jit=.25, seed=int(r0*100))
    el_block(mb, S, (-.95, -.72, .30), (.36, .14, 1.15), 12, '#7A8298', .07, rx=-22, ry=48)
    for i in range(26):
        x, y = -3.0+i % 13*.5+S.uniform(-.15, .15), (-.72 if i < 13 else .72)+S.uniform(-.18, .18)
        el_block(mb, S, (x, y*(1 if abs(x) < 2.7 else .7), .025), (S.uniform(.45, .65), S.uniform(.35, .55), .08), S.uniform(-25, 25), S.choice(EL_FLAG), .2, cheap=True)
    el_moss(mb, R, [(R.uniform(-2.8, -.4), R.uniform(-.38, .1), H+.19) for _ in range(12)]+[(R.uniform(1.4, 2.7), R.uniform(-.38, .1), H-.11) for _ in range(9)]+[(R.uniform(-2.9, 2.8), -.38, R.uniform(.03, .1)) for _ in range(12)], (.09, .2))
    el_grass(mb, R, [(x, y, z) for x, y, z in ((-2.3, -.15, H+.18), (-1.7, .1, H+.18), (-.45, -.1, 1.3), (.65, -.15, 1.15), (1.85, 0, H-.1), (2.5, -.15, H-.1))], 1.2)
    el_grass(mb, R, [(x, y, 0) for x, y in ((-3.25, -.6), (-1.75, -.6), (-.6, -.85), (1.6, -.65), (2.9, -.45), (-2.4, .65), (1.9, .7))], 1.6)
    for x, y, s_ in ((.55, -.45, .36), (1.85, -.55, .38)): el_bush(mb, R, (x, y, 0), s_, 50)
    el_snow(mb, R, [(-2.45, -.15, H+.19), (-2.0, .1, H+.19), (-.6, -.75, .06), (2.55, -.7, .05)], (.18, .34))
    col = [((-3.25, -.45, -.2), (-.4, .45, H+.1)), ((-.4, -.5, -.2), (1.0, .5, 1.3)), ((1.0, -.45, -.2), (2.8, .45, H-.15)), ((-.2, -.25, 1.3), (.45, .25, 2.9))]
    return mb, col


def mountain_ruin_plinth(_):
    """Basamento vuoto di pietra: cornici, specchiature, angolari di bronzo, piano calpestabile."""
    mb = MB(); S, R = el_rng('mountain_ruin_plinth')
    el_flags(mb, S, -1.3, 1.3, -1.3, 1.3, .07, .62, .92, .1)
    for sg in (-1, 1):
        for t in (-1, 1):
            el_block(mb, S, (sg*.44, t*.44, .21), (.90, .90, .27), 0, '#79839A', .025, .035)
    el_block(mb, S, (0, 0, .39), (1.56, 1.56, .10), 0, '#6E7890', .012, .03)
    el_block(mb, S, (0, 0, .76), (1.30, 1.30, .66), 0, '#737D94', .012, .03)
    for rz_ in (0, 90, 180, 270):                                                  # cornice in rilievo su ogni faccia
        with put(mb, 0, 0, 0, rz_):
            for x in (-.53, .53): el_block(mb, S, (x, -.665, .76), (.19, .09, .66), 0, '#808AA0', .015, .02, cheap=C.lod > 0)
            for z in (.49, 1.03): el_block(mb, S, (0, -.662, z), (.87, .08, .12), 0, '#808AA0', .015, .018, cheap=C.lod > 0)
            es_line(mb, [(-.3, .86), (-.12, .73), (-.18, .62)], .012, -.657, '#4C5670')
            for x, z, sx, sz in ((-.66, .445, 1, 1), (.66, .445, -1, 1), (-.66, 1.085, 1, -1), (.66, 1.085, -1, -1)):
                with put(mb, x, -.722, z):
                    pts = [(0, 0), (sx*.25, 0), (0, sz*.22)]
                    es_poly(mb, pts if sx*sz > 0 else pts[::-1], .03, ES_BRONZE)
                    es_dome(mb, (sx*.06, 0, sz*.055), .026, ES_BRASS)
    el_block(mb, S, (0, 0, 1.14), (1.52, 1.52, .10), 0, '#6E7890', .012, .03)
    el_block(mb, S, (0, 0, 1.30), (1.78, 1.78, .24), 0, '#8A91A4', .025, .06)
    es_line(mb, [(-.5, 1.36), (-.2, 1.28), (-.14, 1.2)], .012, -.893, '#4C5670')
    el_moss(mb, R, [(R.uniform(-.8, .8), R.choice((-.82, .82))+R.uniform(-.05, .05), 1.405) for _ in range(8)]+[(R.choice((-.83, .83)), R.uniform(-.8, .8), 1.405) for _ in range(6)], (.07, .13))
    el_moss(mb, R, [(R.uniform(-1, 1), R.choice((-.95, .95)), .07) for _ in range(12)], (.08, .18))
    el_grass(mb, R, [(x, y, .03) for x, y in ((-1.15, -.7), (-.45, -1.1), (1.1, -.95), (1.2, .5), (-1.1, .85), (.3, 1.15))], 1.2)
    el_snow(mb, R, [(.85, -1.05, .07), (-1.05, .15, .07), (.5, .55, 1.41)], (.12, .22))
    el_pebbles(mb, S, [(math.cos(a)*1.65, math.sin(a)*1.6) for a in (.4, 1.9, 3.5, 4.3, 5.6)], (.08, .16))
    return mb, [((-.9, -.9, -.2), (.9, .9, .35)), ((-.72, -.72, .35), (.72, .72, 1.19)), ((-.89, -.89, 1.19), (.89, .89, 1.42))]


def el_lantern_body(mb, R, S, broken=False):
    """Lanterna di pietra: piedi, camera con grata, tetto a falde e pomello. Origine sotto i piedi."""
    c = '#7A8498'
    for sg in (-1, 1):
        for t in (-1, 1): el_block(mb, S, (sg*.22, t*.2, .16), (.14, .14, .36), 0, c, .05, ry=-sg*16)
    el_block(mb, S, (0, 0, .36), (.66, .62, .13), 0, '#858DA0', .03)
    for sg in (-1, 1):
        for t in (-1, 1): el_block(mb, S, (sg*.21, t*.19, .63), (.11, .11, .42), 0, c, .03)
    es_add(mb, [(-.17, -.15, .42), (.17, -.15, .42), (.17, -.15, .84), (-.17, -.15, .84)], [(0, 1, 2, 3)], '#222838')
    el_core(mb, (0, .03, .63), (.34, .32, .42), '#222838')
    es_bar(mb, (0, -.2, .43), (0, -.2, .83), .03, .03, '#8E94A2'); es_bar(mb, (-.16, -.2, .63), (.16, -.2, .63), .03, .03, '#8E94A2')
    el_block(mb, S, (0, 0, .88), (.6, .56, .09), 0, '#858DA0', .03)
    es_rev(mb, [(.62, .90, .75), (.63, .96, 1.1), (.36, 1.08, 1.0), (.2, 1.2, 1.1), (.17, 1.22, .9), (0, 1.22, .9)], 4, '#707A92', r=S_PAINT[2])
    es_rev(mb, [(.62, .90, .55), (0, .91, .5)], 4, '#4E566C')
    for i in range(4):                                                             # punte rialzate agli angoli
        a = math.pi/2*(i+.5)+math.pi/4; es_tube(mb, [(math.cos(a)*.25, math.sin(a)*.25, 1.14), (math.cos(a)*.48, math.sin(a)*.48, 1.02), (math.cos(a)*.66, math.sin(a)*.66, 1.07)], [.045, .05, .025], '#8890A4', L3(6, 4, 3))
    if not broken:
        es_rev(mb, [(.11, 1.21, .8), (.08, 1.27, 1.), (.13, 1.33, 1.15), (.06, 1.42, 1.1), (0, 1.44, 1.2)], L3(8, 6, 4), '#858DA0', r=S_PAINT[1])


def mountain_fallen_pieces(_):
    """Lanterne di pietra crollate, trave rossa spezzata, rami, macerie, neve e mucchi di foglie su un lastricato."""
    mb = MB(); S, R = el_rng('mountain_fallen_pieces')
    el_flags(mb, S, -2.1, 2.1, -1.35, 1.35, .07, .7, .8, .1)
    with put(mb, -1.15, -.35, .04, 14, 0, -17): el_lantern_body(mb, R, S)
    with put(mb, 1.05, .1, .02, -28, 8, 15): el_lantern_body(mb, R, S, True)
    with put(mb, -.05, .85, .1, 25, -32, 0):                                        # camera rovesciata
        for x in (-.3, .3): el_block(mb, S, (x, 0, .32), (.13, .5, .68), 0, '#7A8498', .06)
        el_block(mb, S, (0, 0, .71), (.82, .58, .16), 0, '#858DA0', .08)
        el_block(mb, S, (0, .2, .32), (.5, .1, .66), 0, '#515A72', .04)
    with put(mb, -1.15, -.35, .04, 14, 0, -17): es_line(mb, [(-.45, 1.02), (-.3, .99), (-.22, 1.08)], .035, -.45, ES_RED)
    with put(mb, .35, -.95, .17, 17):
        es_red(mb, R, (0, 0, 0), (1.15, .24, .22), chips=9, long=0)
        el_splinter(mb, R, (.575, 0, 0), (1, 0, .05), .22, '#B4371F'); el_splinter(mb, R, (-.575, 0, 0), (-1, 0, 0), .22)
    for base, pts in (((-.45, -.15, .1), ((0, 0, 0), (.3, .12, .02), (.62, .08, .05), (.85, .2, .01))), ((1.45, -.85, .1), ((0, 0, 0), (-.18, .3, .03), (-.22, .55, .0)))):
        b = Vector(base); P_ = [b+Vector(p) for p in pts]
        es_tube(mb, P_, [.05, .042, .032, .012][:len(P_)], '#6E4C38', jit=.2)
        es_tube(mb, [P_[1], P_[1]+Vector((.1, -.24, .08))], [.028, .008], '#6E4C38')
        es_tube(mb, [P_[2], P_[2]+Vector((.2, .14, .06))], [.022, .006], '#6E4C38')
    el_rock(mb, S, (-1.75, .8, .3), (.55, .45, .52), 25, moss=.45)
    el_rock(mb, S, (-1.2, 1.05, .14), (.25, .22, .28), 70, moss=.6, cuts=8)
    el_pebbles(mb, S, [(S.uniform(-2.3, 2.3), S.uniform(-1.6, 1.5)) for _ in range(20)], (.07, .2))
    el_leafpile(mb, R, (1.55, -.65, .07), .7, .45, 130, .16)
    el_leafpile(mb, R, (-.35, .2, .07), .55, .4, 60, .07)
    el_leafpile(mb, R, (-1.85, -.8, .07), .4, .35, 45, .08)
    el_snow(mb, R, [(x, y, .06) for x, y in ((1.8, .85), (1.35, 1.05), (-1.7, -1.15), (.2, 1.3), (-.9, -1.2))], (.2, .38))
    el_moss(mb, R, [(R.uniform(-2.0, 2.0), R.uniform(-1.3, 1.3), .07) for _ in range(24)], (.08, .2))
    el_grass(mb, R, [(x, y, .03) for x, y in ((-2.15, .2), (-.6, -1.4), (.95, -1.3), (2.15, .35), (1.45, .7), (.55, 1.25), (-1.45, .35))], 1.2)
    return mb, [((-1.55, -.75, -.2), (-.75, .05, 1.2)), ((.65, -.3, -.2), (1.45, .5, 1.1)), ((-.5, .55, -.2), (.4, 1.15, .7)), ((-2.3, .35, -.2), (-1.2, 1.25, .65)), ((-2.1, -1.35, -.2), (2.1, 1.35, .06))]


# ================================================================ tavola 141
def mountain_ledge_steps(_):
    """Scala di pietra con corrimano rosso e ripiano a 1,4 m, passerella di assi su mensole fino a un pilastro."""
    mb = MB(); S, R = el_rng('mountain_ledge_steps')
    N, rise, run, W = 7, .2, .34, 1.9; y0 = -2.6; H = N*rise; yt = y0+N*run
    for i in range(N):
        y = y0+i*run; zt = (i+1)*rise
        cut = S.uniform(.35, .65)
        for a, b in ((0, cut), (cut, 1)):
            el_block(mb, S, (-W/2+(a+b)/2*W, y+.20, zt-.075), ((b-a)*W-.015, .43, .155), S.uniform(-1, 1), S.choice(EL_FLAG), .05)
        el_core(mb, (0, y+.22, (zt-.14)/2), (W-.1, .34, zt-.13))
        for sg in (-1, 1):
            el_wall(mb, S, (sg*(W/2+.13), y), (sg*(W/2+.13), y+run), 0, zt+.02, .30, .24, (.34, .36))
    # ripiano
    el_core(mb, (0, yt+.75, H/2-.1), (W+.25, 1.35, H-.2))
    el_flags(mb, S, -W/2-.28, W/2+.28, yt+.06, yt+1.55, H, .55, 1., .13)
    for sg in (-1, 1): el_wall(mb, S, (sg*(W/2+.13), yt), (sg*(W/2+.13), yt+1.55), 0, H-.1, .32, .26, (.4, .7))
    el_wall(mb, S, (W/2, yt+1.45), (-W/2, yt+1.45), 0, H-.1, .3, .28, (.45, .75), cheap=True)
    # corrimano sul lato sinistro
    x = -W/2-.14
    pts = [(y0+.12, rise), (y0+3.5*run, 4*rise), (yt+.12, H)]
    for y, z in pts:
        el_gate_post(mb, R, x, y, 1.02 if y in (pts[0][0], pts[2][0]) else .86, .14, y != pts[1][0], z-.06)
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        es_beam2(mb, R, (x, a, za+.82), (x, b, zb+.82), .09, .11, '#6E4A30')
        es_plate(mb, R, (x-.075, a, za+.82), (.04, .16, .14), rivets=((-.03, 0, 0),), d=(-1, 0, 0))
    el_gate_post(mb, R, x, yt+1.4, 1.02, .14, True, H-.06)
    es_wood(mb, R, (x, yt+.76, H+.76), (.09, 1.28, .09), '#6E4A30', long=1); es_wood(mb, R, (x, yt+.76, H+.42), (.07, 1.28, .08), '#8A5E3A', long=1)
    for y in (yt+.1, y0+.1): es_block(mb, R, (W/2-.02, y, (H if y > y0+1 else rise)+.015), (.09, .26, .03), ES_BRONZE, 0, .02, .008, PLASTER, 1.)
    # passerella
    x0, x1 = W/2+.18, W/2+2.55; yc = yt+.82
    for k in range(10):
        xx = lerp(x0, x1, (k+.5)/10)
        es_wood(mb, R, (xx, yc+R.uniform(-.015, .015), H+.005), ((x1-x0)/10-.018, 1.12+R.uniform(-.04, .04), .08), R.choice((EL_PLANK, '#8A5E3A', '#A8784A')), long=1, rz=R.uniform(-1.2, 1.2))
    for sg in (-1, 1):
        y = yc+sg*.45
        es_wood(mb, R, ((x0+x1)/2, y, H-.12), (x1-x0+.18, .16, .17), '#6E4A30', long=0)
        es_plate(mb, R, (x1+.12, y, H-.12), (.06, .2, .2), rivets=((.04, 0, 0),), d=(1, 0, 0))
        es_beam2(mb, R, (x0-.04, y, H-.95), (x0+.75, y, H-.2), .13, .12, '#5E4030')
        es_beam2(mb, R, (x1-.12, y, H-.95), (x1-.8, y, H-.2), .13, .12, '#5E4030')
        es_wood(mb, R, (x0-.02, y, H-.62), (.1, .17, .85), '#5A3C2C', long=2)
    el_core(mb, (x1+.02, yc, (H-.22)/2), (.42, .9, H-.22))
    el_wall(mb, S, (x1+.04, yc-.56), (x1+.04, yc+.56), 0, H-.2, .46, .3, (.4, .6))
    el_block(mb, S, (x1+.06, yc+.02, H-.14), (.62, 1.18, .15), 0, '#7E879C', .08)
    el_gate_post(mb, R, x1+.06, yc-.66, H+.55, .19, True, 0)
    # muschio, neve, foglie, sassi
    el_moss(mb, R, [(R.choice((-1, 1))*R.uniform(W/2-.08, W/2+.25), y0+i*run+.1, (i+1)*rise+.01) for i in range(N) for _ in range(2)], (.05, .13))
    el_snow(mb, R, [(W/2+.14, y0+4*run+.15, 5*rise+.02), (-W/2+.25, y0+2*run+.2, 3*rise), (.55, yt+1.25, H), (-W/2-.15, y0+run, 2*rise+.02)], (.14, .28))
    el_leafpile(mb, R, (.6, y0+.02, rise), .3, .12, 30, .03); el_leafpile(mb, R, (-.5, yt+.9, H), .35, .28, 45, .05); el_leafpile(mb, R, (W/2+.55, y0+.2, 0), .35, .5, 55, .1)
    el_grass(mb, R, [(x_, y_, z_) for x_, y_, z_ in ((W/2+.3, y0-.05, 0), (-W/2-.35, y0+.5, 0), (-W/2-.35, yt+.3, 0), (W/2+.32, y0+1.6, 0), (x1+.45, yc+.3, 0), (x1+.05, yc+.4, H-.07), (.9, yt+1.4, H))], 1.1)
    el_pebbles(mb, S, [(S.choice((-1, 1))*S.uniform(W/2+.45, W/2+.75), S.uniform(y0, yt)) for _ in range(8)])
    col = [((-W/2, y0, -.2), (W/2, yt, 0), .02, H), ((-W/2-.28, yt, -.2), (W/2+.28, yt+1.6, H)), ((-W/2-.28, y0, -.2), (-W/2, yt, 0), rise+.9, H+.9), ((W/2, y0, -.2), (W/2+.28, yt, 0), rise, H),
           ((-W/2-.22, yt, H), (-W/2-.06, yt+1.5, H+.85)), ((x0-.1, yc-.56, H-.2), (x1+.35, yc+.56, H+.045)), ((x1-.22, yc-.6, -.2), (x1+.35, yc+.6, H-.2))]
    return mb, col


EIGHT_LAND = {f.__name__: f for f in (mountain_crag_pinnacle, mountain_crag_arch, mountain_terrace_ledge, mountain_snow_boulder, mountain_sluice_cascade, mountain_spring_basin,
                                      mountain_slab_bridge, mountain_ruin_tower, mountain_ruin_wall_tree, mountain_ruin_plinth, mountain_fallen_pieces, mountain_ledge_steps)}
