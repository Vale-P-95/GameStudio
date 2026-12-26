"""Famiglia: staccionate, cartello, abbeveratoio e passerella (pezzi del kit), rifatti per essere visti da vicino.
Le staccionate vanno in fila a passo di 3 m: il palo di sinistra porta la legatura, le traverse di destra arrivano appoggiate sopra quelle
del modulo dopo, dentro la stessa tacca. Ogni pezzo ha semi suoi (random.Random(chiave)): non cambia se cambia l'ordine del kit."""
KSTEC_ROPE, KSTEC_NAIL = '#B0935F', '#ABA397'


def kstec_rnd(key):
    return random.Random("kit_fences:"+key)


def kstec_grey(q, w):
    """Tono del legno: w = quanto il tempo l'ha ingrigito, da 0 a 1."""
    return (q*lerp(1, .84, w), q*lerp(1, .96, w), q*lerp(1, 1.14, w))


def kstec_solid(mb, rings, xs, cols, X, Y, uvs, col=None, sink=(0., 0.), capc=(.95, .95, .95), T=None):
    """Solido chiuso da anelli di vertici, a facce piane. Le normali escono sempre: se il volume e' negativo gira le facce.
    sink = quanto il centro della testa rientra (scheggiata) o sporge (negativo)."""
    reg, u0, v0 = uvs
    n, f0 = len(rings[0]), len(mb.f)
    run = [0.]
    big = max(rings, key=lambda r: sum((r[k]-r[k-1]).length for k in range(n)))
    for k in range(n):
        run.append(run[-1]+(big[(k+1) % n]-big[k]).length)
    v = lambda k: abs((v0+run[k]/.26+1) % 2-1)
    u = lambda x: 1-abs(1-u0-x/2.1) if C.lod == 0 else u0+x/max(2.1, xs[-1]/(1-u0))                    # oltre la fine della striscia la venatura torna indietro
    with f_tint(mb, col):
        for k in range(n):
            j = (k+1) % n
            f_grid(mb, [[r[k], r[j]] for r in rings], reg, [[(u(x), v(k)), (u(x), v(k+1))] for x in xs], [[c[k], c[j]] for c in cols], smooth=False)
    with f_ends(mb, col):
        for e, r, s in ((-1, rings[0], sink[0]), (1, rings[-1], sink[1])):
            c = sum(r, Vector())/n
            q = max((p-c).length for p in r)
            f = [(k, (k+1) % n, n) for k in range(n)]
            uu = [uv(ENDS[0], .5+.42*(p-c).dot(X)/q, .5+.42*(p-c).dot(Y)/q) for p in r]+[uv(ENDS[0], .5, .5)]
            edge = [tuple(w*.80 for w in capc)]*n
            mb.add(list(r)+[c-T*e*s], f if e > 0 else [t[::-1] for t in f], uu, edge+[capc], smooth=False)
    vol = 0.
    o = mb.M @ rings[0][0]
    for f in mb.f[f0:]:
        for i in range(1, len(f)-1):
            vol += (mb.v[f[0]]-o).dot((mb.v[f[i]]-o).cross(mb.v[f[i+1]]-o))
    if vol < 0:
        for i in range(f0, len(mb.f)):
            mb.f[i], mb.uv[i] = mb.f[i][::-1], mb.uv[i][::-1]


def kstec_split(mb, key, a, b, r, r1=None, n=6, seg=8, cracks=(), col=None, flat=1., bow=0., slant=0., jag=(0., 0.), grey=(.5, .5), notch=(), soil=False, point=0., tone=None):
    """Palo o traversa spaccata a mano: sezione a spicchio con facce piane, asse appena storto, crepe vere.
    cracks = (t0, t1, angolo, profondita'): si aprono verso la testa quando t0 <= 0 o t1 >= 1. slant = taglio obliquo della cima,
    jag = teste scheggiate, notch = (z0, z1, y) sedi intagliate sul fronte, point = cima appuntita. Restituisce s(t, ang) = punto sulla superficie."""
    rn = kstec_rnd(key)
    a, b = Vector(a), Vector(b)
    L = (b-a).length
    T = (b-a)/L
    r1 = r if r1 is None else r1
    X, Y = f_frame(T)
    sd = rn.uniform(0, 90)
    corner = [(6.2832*(k+rn.uniform(-.22, .22))/n, rn.uniform(.86, 1.10)) for k in range(n)]
    uvs = (rn.choice(W_PAINT if col else W_NAT), rn.uniform(0, max(0, 1-L/2.1)), rn.uniform(.05, .5))
    q = tone or rn.uniform(.86, 1.02)
    jj = [[rn.uniform(-1, 1) for _ in range(n)] for _ in (0, 1)]
    if C.lod:
        corner = corner[::2] if n >= 8 else corner[:: (1 if C.lod == 1 or n < 6 else 2)]
        corner = corner if len(corner) > 3 else [(6.2832*k/4+.6, .95) for k in range(4)]
        cracks, notch, jag = (), (), (0., 0.)
    pc = [Vector((math.cos(t)*w, math.sin(t)*w*flat)) for t, w in corner]
    m = len(pc)

    def edge(an):
        """Raggio del poligono in una direzione."""
        d = Vector((math.cos(an), math.sin(an)))
        for k in range(m):
            p, e = pc[k], pc[(k+1) % m]-pc[k]
            den = d.x*e.y-d.y*e.x
            if abs(den) > 1e-9:
                s, u = (p.x*e.y-p.y*e.x)/den, (p.x*d.y-p.y*d.x)/den
                if s > 0 and -1e-6 <= u <= 1+1e-6:
                    return d*s
        return d*.9

    def axis(t):
        w = math.sin(math.pi*t)
        return a+T*L*t+Vector((0, 0, -bow*w))+(X*n3((t*L, 0, 0), 1.3, sd)+Y*n3((t*L, 7, 0), 1.3, sd))*r*.55*min(1, w*2)

    def size(t):
        s = lerp(r, r1, t)
        return s*(1-.82*max(0, 1-(1-t)*L/point)**.9) if point else s

    # colonne della sezione: spigoli e, per ogni crepa, labbro - fondo - labbro
    pts = [(math.atan2(p.y, p.x) % 6.2832, p, None, 0) for p in pc]
    for ck in cracks:
        an = ck[2] % 6.2832
        for side in (-1, 0, 1):
            pts.append((an+side*.13, edge(an+side*.13), ck, side))
    pts.sort(key=lambda p: p[0])

    def opening(ck, t):
        t0, t1 = ck[0], ck[1]
        if t <= t0-1e-6 or t >= t1+1e-6:
            return 0.
        w = (t-t0)/(t1-t0)
        return (1-w)**.7 if t0 <= 0 else w**.7 if t1 >= 1 else math.sin(math.pi*w)**.6

    if C.lod:
        ts = [i/f_lod(1, 2, 1) for i in range(f_lod(2, 3, 2))]
        if point:
            ts = sorted({*ts, 1-point/L})
    else:
        c0, c1 = max(.012, jag[0]*1.3)/L, max(.012, jag[1]*1.3)/L
        ts = {0., c0, 1-c1, 1.}
        ts |= {lerp(c0, 1-c1, i/seg) for i in range(1, seg)}
        ts |= {1-point/L, 1-point*.45/L} if point else set()
        ts |= {(1-uvs[1])*2.1/L} if c0 < (1-uvs[1])*2.1/L < 1-c1 else set()
        for z0, z1, _ in notch:
            near = lambda t: any((z-.02-a.z)/(b.z-a.z) < t < (z+.02-a.z)/(b.z-a.z) for z in (z0, z1))
            ts = {t for t in ts if not near(t) or t in (0., 1.)}
        for z0, z1, _ in notch:
            ts |= {(z-a.z)/(b.z-a.z) for z in (z0-.010, z0, z1, z1+.010)}
        ts = sorted(ts)
    rings, cols = [], []
    for t in ts:
        cap = C.lod == 0 and t in (0., 1.) and not point
        row, cc = [], []
        g = max(grey[0]*max(0, 1-t*L/.45), grey[1]*max(0, 1-(1-t)*L/.45), .22+.3*n3((t*L*2, 3, 0), 1., sd))
        for an, p, ck, side in pts:
            d = p*size(t)*(1+.10*n3((t*L*2.2, math.cos(an)*1.4, math.sin(an)*1.4), 1.2, sd))
            dark = 1.
            if cap and not any(jag):
                d = d*.88
            if ck:
                w = opening(ck, t)
                if side:
                    dark = 1-.12*w
                else:
                    d = d*(1-ck[3]*w)
                    dark = lerp(1, .30, min(1, w*1.6))
            v = axis(t)+X*d.x+Y*d.y
            if t == 1.:
                v += T*slant*(d.x/max(r1, .01))*.5
            if t in (0., 1.) and any(jag):
                e = int(t)
                v += T*jag[e]*jj[e][int(an/6.2832*n) % n]
            for z0, z1, y0 in notch:
                if z0-.001 <= v.z <= z1+.001 and v.y < y0:
                    v.y = y0
                    dark *= .66
            if soil:
                dark *= lerp(.55, 1, min(1, max(0, (v.z+.02)/.24)))
            row.append(v)
            cc.append(kstec_grey(q*dark*(1+.05*math.cos(an*2+sd)), min(1, max(0, g))))
        rings.append(row)
        cols.append(cc)
    kstec_solid(mb, rings, [t*L for t in ts], cols, X, Y, uvs, col, (max(jag[0]*.9, -.006), max(jag[1]*.9, -.006)), tuple(k*w for k, w in zip(kstec_grey(.74, .8), (.88, .98, 1.25))), T)

    def surf(t, ang, out=0.):
        d = edge(ang % 6.2832)*size(t)
        d = d*((d.length+out)/d.length)
        return axis(t)+X*d.x+Y*d.y
    return surf


def kstec_board(mb, key, M, L, T_, lo, hi, xs=None, seg=6, top=None, shade=None, cracks=(), col=None, bev=.007, across=(), tone=None, grey=.4, chew=.004):
    """Asse vera lungo la X locale, faccia buona verso +Z: lo(x), hi(x) = bordi, top(x, v) = quota in piu' della faccia (consumo),
    shade(x, v) = tono, cracks = (v, x0, x1): spaccature che si aprono verso la testa piu' vicina. v va da 0 a 1 di traverso."""
    rn = kstec_rnd(key)
    lo, hi = (f if callable(f) else (lambda x, f=f: f) for f in (lo, hi))
    sd = rn.uniform(0, 90)
    uvs = (rn.choice(W_PAINT if col else W_NAT), rn.uniform(0, max(0, 1-L/2.1)), rn.uniform(.02, .3))
    q = tone or rn.uniform(.84, 1.04)
    h = T_/2
    M3 = M.to_3x3()
    if C.lod:
        cracks, across, bev = (), (), 0.
        xs = [0, L] if not xs else [xs[0], *(x for x in xs[1:-1] if C.lod == 1 or x in getattr(lo, 'keep', ())), xs[-1]]
        if C.lod == 1 and len(xs) > 4:
            xs = [xs[0], xs[len(xs)//2], xs[-1]] if not hasattr(lo, 'keep') else [x for x in xs if x in (xs[0], xs[-1]) or x in lo.keep]
    else:
        xs = sorted({*(xs or [L*i/seg for i in range(seg+1)]), .006, L-.006, *(c[1] for c in cracks if 0 < c[1] < L), *(c[2] for c in cracks if 0 < c[2] < L)})
    cols_v = sorted([(v, None, 0) for v in across]+[(c[0]+s*.022, c, s) for c in cracks for s in (-1, 0, 1)], key=lambda e: e[0])
    rings, cols = [], []
    for x in xs:
        l_, h_ = lo(x), hi(x)
        cut = .004 if C.lod == 0 and x in (0, L) else 0
        bite = [chew*max(0, n3((x*3, s*4., 0), 3.2, sd)*2.4) if C.lod == 0 else 0 for s in (0, 1)]
        l_, h_ = l_+bite[0]+cut, h_-bite[1]-cut
        w = h_-l_
        b = min(bev, w*.3)
        z = lambda v: h-cut+(top(x, v) if top and C.lod == 0 else 0)
        c_ = lambda v: q*(shade(x, v) if shade else 1.)
        if C.lod:
            row, cc = [(l_, -h), (l_, h), (h_, h), (h_, -h)], [c_(0)*.72, c_(0), c_(1), c_(1)*.72]
        else:
            row, cc = [(l_+b*.5, -h), (l_, z(0)-b), (l_+b, z(0))], [c_(0)*.62, c_(0)*.90, c_(0)*1.08]
            for v, ck, s in cols_v:
                zz, k = z(v), 1.
                y = l_+w*v
                if ck:
                    o = min(1, max(0, (x-ck[1])/(ck[2]-ck[1])))
                    o = (o if ck[2] >= L else 1-o)**.6 if ck[1] <= 0 or ck[2] >= L else math.sin(math.pi*o)
                    y = l_+w*ck[0]+s*lerp(.001, .0075, o)
                    if s == 0:
                        zz, k = zz-T_*.72*o, lerp(1, .28, min(1, o*2))
                row.append((y, zz))
                cc.append(c_(v)*k)
            row += [(h_-b, z(1)), (h_, z(1)-b), (h_-b*.5, -h)]
            cc += [c_(1)*1.08, c_(1)*.90, c_(1)*.62]
        rings.append([M @ Vector((x, y, zz)) for y, zz in row])
        g = min(1, max(0, grey*(.7+.8*n3((x*2, 1, 0), 1.4, sd))+.35*max(0, 1-min(x, L-x)/.12)))
        cols.append([kstec_grey(k, g) for k in cc])
    kstec_solid(mb, rings, xs, cols, M3 @ Vector((0, 1, 0)), M3 @ Vector((0, 0, 1)), uvs, col, (-.001, -.001), tuple(k*w for k, w in zip(kstec_grey(.62, .8), (.88, .98, 1.25))), M3 @ Vector((1, 0, 0)))


def kstec_loop(mb, c, ang, back, r_post, front, r_rail, r, off=0., n=12, col=KSTEC_ROPE, ph=0.):
    """Un giro di fune in diagonale attorno a palo e traversa: c = incrocio (x, z), ang = inclinazione, back e front = y estreme."""
    d = Vector((math.cos(ang), 0, math.sin(ang)))
    e = Vector((-d.z, 0, d.x))*off
    k = 1/max(.35, abs(math.cos(ang)))
    half = [(0, front-r), (r_rail*1.05, front+.012), (r_post*k*.92+r*.4, lerp(front, back, .42)), (r_post*k*.96+r*.4, lerp(front, back, .74)), (r_post*k*.60, back-.002), (0, back+r)]
    pts = half+[(-s, y) for s, y in half[-2:0:-1]]
    P = [Vector((c[0], y, c[1]))+d*s+e for s, y in pts]
    P.append(P[0])
    f_tube(mb, P, r, col=col, n=3, k=1, caps=False, closed=True, reg=W_PAINT[1], shade=lambda t: (.80, 1.06)[int(t*len(P)+.5+ph) % 2] if C.lod == 0 else .92)


def kstec_lash(mb, key, post, x, z, front=-.128):
    """Legatura a croce: tre giri in un verso, uno nell'altro, nodo e capi sfilacciati sul davanti."""
    rn = kstec_rnd(key)
    if C.lod == 2:
        return
    # misura il palo dove passa la fune, cosi' il giro lo abbraccia anche se e' storto
    t = (z+.45)/1.665
    side = [post(t+d, a).x for d in (-.06, 0, .06) for a in (0., .5, 5.8, 3.14159, 2.64, 3.64)]
    back = max(post(t+d, a).y for d in (-.06, 0, .06) for a in (4.2, 4.712, 5.2))+.003
    x, post_r = (min(side)+max(side))/2, (max(side)-min(side))/2+.003
    if C.lod == 1:
        kstec_loop(mb, (x, z), .80, back, post_r, front, .046, .017)
        return
    for off in (-.010, .010):
        kstec_loop(mb, (x, z), .78+rn.uniform(-.05, .05), back, post_r, front, .048, .0092, off, ph=off*50)
    kstec_loop(mb, (x, z), -.76+rn.uniform(-.06, .06), back+.004, post_r, front-.013, .048, .0092)
    y = front-.022
    for s in (-1, 1):
        f_tube(mb, [(x, y-.004, z), (x+s*.024, y-.012, z-.012), (x+s*.030+rn.uniform(-.01, .01), y-.004, z-.070-rn.uniform(0, .04))], .0072, .0045, col=KSTEC_ROPE, n=3, k=1, reg=W_PAINT[1])
    f_tube(mb, [(x-.018, y-.004, z+.004), (x, y-.014, z), (x+.018, y-.004, z-.004)], .011, col=KSTEC_ROPE, n=4, k=1, reg=W_PAINT[1])


def kstec_spike(mb, s, t, ang, axis_y=-1, r=.0105):
    """Chiodo forgiato piantato nella superficie s(t, ang), con la testa verso chi guarda."""
    f_nail(mb, s(t, ang, -.001), (0, axis_y, 0), r, col=KSTEC_NAIL, h=.5)


KSTEC_L = 1.5
KSTEC_Z = (.42, .88)


def kstec_post_left(mb, key, lean, seg=6):
    """Palo di testa del modulo: due sedi alte abbastanza per la sua traversa e per quella del modulo prima."""
    rn = kstec_rnd(key+"q")
    return kstec_split(mb, key+"pl", (-KSTEC_L, 0, -.45), (-KSTEC_L+rn.uniform(-lean, lean), rn.uniform(0, lean), 1.215), .090, .074, n=7, seg=seg, soil=True, slant=.035,
                    cracks=((.66, 1., 1.75, .62), (.30, .52, 5.0, .22)), grey=(0, 1.), notch=[(z-.075, z+.125, -.046) for z in KSTEC_Z])


def kstec_rail(mb, key, z, dz=.066, z0=-.024, **kw):
    """Traversa lunga: parte bassa a sinistra e arriva a destra appoggiata su quella del modulo dopo."""
    kw = {'cracks': ((0., .16, .10, .55), (.86, 1., .30, .55)), 'n': 6, 'seg': 7, 'bow': .012, 'slant': .02, **kw}
    return kstec_split(mb, key, (-KSTEC_L-.14, -.082, z+z0), (KSTEC_L+.14, -.082, z+dz), .053, .044, **kw)


def kstec_at(x):
    """Posizione lungo la traversa di una ascissa."""
    return (x+KSTEC_L+.14)/(2*KSTEC_L+.28)


def y_fence_a(R):
    mb = MB()
    post = kstec_post_left(mb, "a", .02)
    kstec_split(mb, "a_pm", (0, .035, -.45), (.012, .045, 1.10), .076, .062, n=6, seg=6, soil=True, slant=-.03, grey=(0, 1.), cracks=((.70, 1., 1.35, .6),))
    lo = kstec_rail(mb, "a_r0", KSTEC_Z[0], tone=.93)
    hi = kstec_rail(mb, "a_r1", KSTEC_Z[1], tone=1.0, cracks=((0., .12, -.2, .5), (.56, .74, .25, .30)))
    for s, z in ((lo, 0), (hi, 1)):
        kstec_spike(mb, s, kstec_at(-.016), .25)
        kstec_spike(mb, s, kstec_at(.022), -.35)
        kstec_lash(mb, "a%d" % z, post, -KSTEC_L, KSTEC_Z[z]-.020)
    tufts(mb, R, [(-KSTEC_L, -.08), (.05, .1)])
    return mb, []


def y_fence_b(R):
    """La staccionata rattoppata: una traversa nuova e chiara, un puntone inchiodato e pali piu' storti."""
    mb = MB()
    post = kstec_post_left(mb, "b", .06)
    kstec_split(mb, "b_pm", (0, .03, -.45), (.05, .085, 1.10), .074, .060, n=6, seg=4, soil=True, slant=.04, grey=(0, 1.), cracks=((.62, 1., 1.75, .65),))
    lo = kstec_rail(mb, "b_r0", KSTEC_Z[0], tone=.84, bow=.03, cracks=((0., .20, .10, .55),))
    hi = kstec_rail(mb, "b_r1", KSTEC_Z[1], tone=1.0, col='#B08A5E', cracks=((0., .10, .1, .45), (.88, 1., .2, .5)), grey=(.2, .2))
    for s, z in ((lo, 0), (hi, 1)):
        kstec_spike(mb, s, kstec_at(.02), .1)
        kstec_lash(mb, "b%d" % z, post, -KSTEC_L, KSTEC_Z[z]-.020)
    br = kstec_split(mb, "b_br", (-KSTEC_L+.10, -.158, .30), (-.05, -.152, 1.02), .040, .034, n=5, seg=4, slant=.03, tone=.95)
    for t in (.165, .83):
        kstec_spike(mb, br, t, .1)
    tufts(mb, R, [(-KSTEC_L, -.08), (.05, .1)])
    return mb, []


def y_fence_broken(R):
    """La traversa alta si e' spezzata: un moncone pende ancora dalla legatura, l'altro pezzo e' caduto e poggia sulla traversa bassa."""
    mb = MB()
    z = KSTEC_Z[1]
    post = kstec_split(mb, "k_pl", (-KSTEC_L, 0, -.45), (-KSTEC_L-.10, .06, 1.215), .090, .072, n=7, seg=6, soil=True, slant=.05, grey=(0, 1.), cracks=((.55, 1., 1.6, .72),), notch=[(q-.075, q+.125, -.040) for q in KSTEC_Z])
    pm = kstec_split(mb, "k_pm", (0, .03, -.45), (.12, .16, 1.09), .074, .058, n=6, seg=6, soil=True, grey=(0, 1.), cracks=((.60, 1., 1.6, .7),), jag=(0, .035))
    lo = kstec_rail(mb, "k_r0", KSTEC_Z[0], tone=.88, bow=.035, cracks=((.0, .18, .10, .55),))
    kstec_split(mb, "k_st", (-KSTEC_L-.12, -.082, z-.01), (-.15, -.105, z-.12), .052, .046, n=6, seg=6, jag=(0, .085), slant=.0, cracks=((.62, 1., .1, .75),), tone=.98)
    kstec_split(mb, "k_fa", (.25, -.40, .045), (KSTEC_L+.05, -.06, .605), .047, .043, n=6, seg=6, jag=(.085, 0), cracks=((0., .34, .3, .75),), tone=.95)
    kstec_spike(mb, lo, kstec_at(.02), .1)
    f_nail(mb, pm(.79, 1.45, -.001), (0, -1, 0), .0105, col=KSTEC_NAIL, h=.5)                             # chiodo rimasto senza la sua traversa
    kstec_lash(mb, "k0", post, -KSTEC_L-.015, KSTEC_Z[0]-.020)
    kstec_lash(mb, "k1", post, -KSTEC_L-.05, z-.020)
    if C.lod == 0:
        rn = kstec_rnd("k_ch")                                                                         # schegge a terra dove si e' spezzata
        for k in range(3):
            x, y, an = rn.uniform(-.10, .35), rn.uniform(-.36, -.14), rn.uniform(0, 3.1)
            d = Vector((math.cos(an), math.sin(an), 0))*rn.uniform(.05, .09)
            kstec_split(mb, "k_c%d" % k, Vector((x, y, .008))-d, Vector((x, y, .014))+d, .010, .003, n=4, seg=1, grey=(0, 0), tone=1.05)
    tufts(mb, R, [(-KSTEC_L, -.08), (.05, .1), (.9, -.3)])
    return mb, []


def y_fence_post(R):
    """Palo di chiusura: le stesse sedi degli altri, con un cavicchio sotto ognuna che regge la traversa in arrivo (o la corda dei panni)."""
    mb = MB()
    kstec_split(mb, "p_pl", (0, 0, -.45), (.02, .01, 1.215), .090, .074, n=8, seg=9, soil=True, slant=.04, grey=(0, 1.),
             cracks=((.60, 1., 1.75, .62), (.80, 1., 4.6, .5), (.30, .50, 3.1, .25), (.28, .46, .9, .22)), notch=[(z-.030, z+.120, -.046) for z in KSTEC_Z])
    for k, z in enumerate(KSTEC_Z):
        kstec_split(mb, "p_c%d" % k, (.006, -.02, z-.006), (.006, -.152, z+.010), .017, .014, n=6, seg=2, grey=(0, .3), tone=1.04, col='#B08A5E')
    tufts(mb, R, [(0, -.08)])
    return mb, []


def kstec_arrow(mb, key, z, a, s, L=1.0, W=.25, col=None, tone=1., mark=0):
    """Asse a freccia: punta verso il lato s, coda a coda di rondine, segno inciso e bordi mangiati."""
    rn = kstec_rnd(key)
    M = Matrix.Translation((.035, -.104, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(rn.uniform(-.05, .05), 4, 'Y')
    # locale dell'asse: x lungo la freccia (coda in 0), y in alto o in basso, z verso chi guarda (-Y)
    F = M @ Matrix(((s, 0, 0, -s*.14), (0, 0, -1, 0), (0, s, 0, 0), (0, 0, 0, 1)))
    neck, H = L-.20, W/2
    half = lambda x: H*(.94+.06*x/neck) if x <= neck else lerp(H*1.0, .010, (x-neck)/(L-neck))
    lo, hi = (lambda x: -half(x)), (lambda x: half(x)*.97)
    lo.keep = (neck,)
    xs = [0, .035, .14, .28, .42, .56, .70, neck, neck+.07, neck+.14, L]
    kstec_board(mb, key, F, L, .042, lo, hi, xs=xs, col=col, tone=tone, across=(.5,), cracks=((.30, 0., .30), (.66, L-.42, L-.22)), grey=.55, chew=.012, bev=.008)
    top = .0216

    def carve(P, w=.019, closed=False):
        """Solco a V: labbro scuro in alto, fondo bruno e labbro chiaro in basso."""
        if C.lod:
            return
        P = [Vector(p) for p in P]
        rows, cc = [], []
        for i, p in enumerate(P):
            q0, q1 = (P[i-1] if i or closed else p), (P[(i+1) % len(P)] if i+1 < len(P) or closed else p)
            t = (q1-q0).normalized()
            m = Vector((-t.y, t.x))*w/2
            e = 1. if closed or 0 < i < len(P)-1 else .25
            rows.append([F @ Vector((*(p+m*k*e), top+dz)) for k, dz in ((-1, .0004), (0, .0008), (1, .0004))])
            up = (F.to_3x3() @ Vector((*m, 0))).z > 0
            cc.append([(1.12, .50, .40), (.40, .50, 1.12)][up])
        if closed:
            rows.append(rows[0])
            cc.append(cc[0])
        nn = (rows[0][2]-rows[0][0]).cross(rows[1][0]-rows[0][0]).dot(F.to_3x3() @ Vector((0, 0, 1)))
        f_grid(mb, rows, W_NAT[0], [[(.3+.02*i, .2), (.3+.02*i, .24), (.3+.02*i, .28)] for i in range(len(rows))], cc, smooth=False, flip=nn > 0)

    cx = L*.56
    if mark == 0:                                                                                    # un sole basso: arco, punto e tre raggi
        carve([(cx+.046*math.cos(t), s*(-.032+.046*math.sin(t))) for t in (math.pi*k/9 for k in range(10))])
        carve([(cx-.115, s*-.050), (cx, s*-.053), (cx+.115, s*-.050)])
        for t in (.42, 1.0, 1.571, 2.14, 2.72):
            carve([(cx+.070*math.cos(t), s*(-.032+.070*math.sin(t))), (cx+.086*math.cos(t), s*(-.032+.086*math.sin(t))), (cx+.106*math.cos(t), s*(-.032+.106*math.sin(t)))], .011)
    else:                                                                                            # tre onde: la strada che scende all'acqua
        for k in (-1, 0, 1):
            carve([(cx-.10+.20*i/14, s*(k*.045+.013*math.sin(i/14*9.42))) for i in range(15)], .017)
    for x, y in ((.115, .062), (.168, -.058), (.120, -.070)):
        f_nail(mb, F @ Vector((x, y, top)), F.to_3x3() @ Vector((0, 0, 1)), .0125, col=KSTEC_NAIL, h=.5)


def y_signpost(R):
    """Cartello di bivio, senza scritte: due frecce inchiodate in sedi piane del palo, cima a punta che scola la pioggia, piede fra le pietre."""
    mb = MB()
    kstec_split(mb, "s_p", (0, 0, -.45), (.05, .02, 2.25), .092, .072, n=8, seg=14, soil=True, point=.13, grey=(0, .9), notch=[(1.92-.135, 1.92+.135, -.070), (1.56-.135, 1.56+.135, -.070)],
             cracks=((.44, .62, 1.7, .32), (.20, .40, 1.2, .25), (.55, .80, 3.4, .25)))
    kstec_arrow(mb, "s_a", 1.92, 8, 1, tone=1.03)
    kstec_arrow(mb, "s_b", 1.56, -24, -1, tone=.95, mark=1)
    if C.lod == 0:                                                                                   # corda di un viandante rimasta annodata sotto le frecce
        for k in range(3):
            c = Vector((.024, .008, 1.255+k*.017))
            P = [c+Vector((math.cos(6.2832*i/11)*.096, math.sin(6.2832*i/11)*.096, .008*math.sin(6.2832*i/11+k))) for i in range(11)]
            f_tube(mb, P+[P[0]], .0095, col=KSTEC_ROPE, n=4, k=1, caps=False, closed=True, reg=W_PAINT[1], shade=lambda t: (.8, 1.06)[int(t*11+.5) % 2])
        for s in (-1, 1):
            f_tube(mb, [(.024, -.094, 1.268), (.024+s*.022, -.106, 1.250), (.024+s*.030, -.100, 1.15+.03*s)], .0085, .006, col=KSTEC_ROPE, n=4, k=3, reg=W_PAINT[1])
    boulder(mb, R, (.17, -.10, -.08), (.34, .30, .28))
    boulder(mb, R, (-.17, .06, -.07), (.28, .27, .24))
    if C.lod < 2:
        o, C.lod = C.lod, C.lod+1                                                                    # pietre piccole di rincalzo, con meno facce
        for x, y, w, h in ((-.10, -.17, .20, .17), (.06, .18, .24, .18), (.02, -.25, .13, .11), (.24, .12, .15, .13)):
            boulder(mb, R, (x, y, -.045), (w, w*.86, h))
        C.lod = o
    tufts(mb, R, [(.05, -.28)])
    return mb, []


def y_trough(R):
    """Abbeveratoio: assi incastrate nelle testate, staffe di ferro che stringono il fondo, due selle di trave sui piedi. Il bordo e' mangiato dalle bestie."""
    mb = MB()
    W, H0, TT = 1.9, .235, 5.5
    wet = lambda z: lambda x, v: .74+.30*min(1, (z+v*.165-.16)/.30)
    for s in (-1, 1):
        with put(mb, 0, s*.268, H0-.02, 0, -s*TT):
            for k in range(2):
                F = Matrix(((1, 0, 0, -W/2), (0, 0, s, 0), (0, 1, 0, .085+k*.170), (0, 0, 0, 1)))
                gnaw = (lambda x: .083-(.012+.020*max(0, n3((x*4, s*3, 0), 1.1, 5)))*max(0, math.sin(math.pi*x/W))) if k else .083
                kstec_board(mb, "t_%d%d" % (s, k), F, W, .046, -.083, gnaw, seg=12, across=(.5,), shade=wet(k*.17), tone=(.90, 1.0)[k], bev=.008, chew=.007,
                         cracks=((.62, 0., .24),) if k else ((.35, W-.36, W),))
            for x in (-.62, .62):                                                                    # staffe battute sul fianco
                if C.lod < 2:
                    f_board(mb, kstec_rnd("t_st%d%d" % (s, x > 0)), (x, s*.0255, .148), (.036, .006, .305), long=2, col=F_IRON, seg=2, wear=.001, bev=.002)
                for z in (.045, .125, .215, .275):
                    f_nail(mb, (x, s*.0285, z), (0, s, 0), .0085, col=KSTEC_NAIL)
            for x in (-1, 1):
                for z in (.045, .125, .215, .295):                                                    # chiodi che tengono le testate
                    f_nail(mb, (x*(W/2-.085), s*.0235, z), (0, s, 0), .0065, col=KSTEC_NAIL)
    for e in (-1, 1):                                                                                # testate fra i fianchi, assi in verticale
        for k in range(3):
            b0, b1 = (-.245+k*.1633+.0015), (-.245+(k+1)*.1633-.0015)
            F = Matrix(((0, 0, e, e*(W/2-.085)), (0, e, 0, 0), (1, 0, 0, .222), (0, 0, 0, 1)))
            fan = lambda q: (lambda x: q*(1+.115*x/.33))
            l_, h_ = (b0, b1) if e > 0 else (-b1, -b0)
            kstec_board(mb, "t_e%d%d" % (e, k), F, .335, .046, fan(l_), fan(h_), seg=3, shade=lambda x, v: .76+.7*x, tone=(.96, .88, 1.02)[k], bev=.006)
        kstec_board(mb, "t_b%d" % e, Matrix(((0, 0, e, e*(W/2-.050)), (e, 0, 0, -e*.262), (0, 1, 0, .44), (0, 0, 0, 1))), .524, .026, -.032, .032, seg=3, tone=.95)      # traversino che lega le tre assi
        for k in range(3):
            f_nail(mb, (e*(W/2-.037), -.165+k*.165, .44), (e, 0, 0), .0075, col=KSTEC_NAIL)
    for k in range(3 if C.lod < 2 else 1):                                                           # fondo
        w = .165 if C.lod < 2 else .50
        f_board(mb, kstec_rnd("t_f%d" % k), (0, (k-1)*.170 if C.lod < 2 else 0, .232), (W-.14, w, .045), col=None, seg=3, tone=.72)
    # acqua: sta sotto il bordo mangiato; un velo piu' scuro segna il livello sulle assi
    x_, y_ = W/2-.108, .262
    with put(mb):
        mb.add([(-x_, -y_, .468), (x_, -y_, .468), (x_, y_, .468), (-x_, y_, .468)], [(0, 1, 2, 3)], [uv(GLASS, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], [(.62, .66, .60)]*4, smooth=False)
        for s in (-1, 1):
            quad(mb, [(s*x_, s*(y_-.004), .468), (-s*x_, s*(y_-.004), .468), (-s*x_, s*(y_+.002), .500), (s*x_, s*(y_+.002), .500)], W_NAT[1], (.42, .44, .42), us=[(0, .2), (.8, .2), (.8, .32), (0, .32)])
    for x in (-.68, .68):                                                                            # sella di trave su due piedi a cuneo
        kstec_split(mb, "t_s%.1f" % x, (x, -.335, .170), (x, .335, .170), .062, .060, n=6, seg=4, cracks=((0., .2, .8, .5),), grey=(.6, .6), tone=.86)
        for s in (-1, 1):
            kstec_split(mb, "t_l%.1f%d" % (x, s), (x+.02*s, s*.275, -.05), (x, s*.235, .150), .066, .056, n=6, seg=2, soil=True, grey=(0, 0), tone=.88)
    tufts(mb, R, [(-.8, -.35), (.5, .35)])
    return mb, []


def y_boardwalk(R):
    """Passerella: assi larghe diverse inchiodate su due tronchi, lustre in mezzo dove si cammina e scure ai bordi. Modulo da 2 m lungo X."""
    mb = MB()
    for y in (-.42, .42):
        kstec_split(mb, "w_l%.1f" % y, (-1., y, .064), (1., y, .064), .078, .078, n=7, seg=6, cracks=((0., .12, 1.2, .5), (.9, 1., .4, .5)), grey=(.4, .4), tone=.74)
    rn = kstec_rnd("w")
    ws = [rn.uniform(.80, 1.20) for _ in range(9)]
    ws = [2*w/sum(ws) for w in ws]
    x = -1.
    for i, w in enumerate(ws):
        d, L, an = rn.uniform(-.03, .03), 1.3+rn.uniform(-.08, .08), rn.uniform(-.015, .015)
        F = Matrix.Translation((x+w/2, d, .165+rn.uniform(-.003, .003))) @ Matrix.Rotation(math.pi/2+an, 4, 'Z') @ Matrix.Rotation(rn.uniform(-.012, .012), 4, 'X') @ Matrix.Translation((-L/2, 0, 0))
        path = lambda s, L=L: math.exp(-((s-L/2)/(L*.24))**2)
        cr = [((.3, 0., .26),), (), ((.62, L-.34, L),), ((.5, .40, .82),), (), ((.72, 0., .18), (.4, L-.22, L)), (), ((.35, L-.28, L),), ((.6, 0., .3),)][i]
        kstec_board(mb, "w_%d" % i, F, L, .050, -w/2+.008, w/2-.008, xs=[L*k/8 for k in range(9)], across=(.33, .67) if not cr else (.12, .88), cracks=cr, bev=.008, chew=.010,
                 top=lambda s, v: -.0055*path(s)*(1-.5*abs(2*v-1)), shade=lambda s, v: .84+.26*path(s), grey=.45, tone=rn.uniform(.84, 1.02))
        for y in (-.42, .42):
            for k in (-1, 1):
                o = Vector((x+w/2+k*w*.26-(y-d)*math.sin(an), y+rn.uniform(-.012, .012), .1905))
                f_nail(mb, o, (0, 0, 1), .0085, col=KSTEC_NAIL, h=.4)
        x += w
    tufts(mb, R, [(-.6, -.72), (.45, .72)])
    return mb, []


FINE_KIT.update({k: f_warm(f) for k, f in {"fence_a": y_fence_a, "fence_b": y_fence_b, "fence_broken": y_fence_broken, "fence_post": y_fence_post, "signpost": y_signpost, "trough": y_trough, "boardwalk": y_boardwalk}.items()})
