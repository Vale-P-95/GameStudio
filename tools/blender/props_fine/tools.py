"""Famiglia: macchine e attrezzi da bottega (filatoio, mola, incudine, carretto, ruote, vanghe, assi). Ogni macchina ha tutti i pezzi per
funzionare: le funzioni tl_* sono le parti comuni (torniture, archi, ferri), le x_* gli arredi. Fronte verso -Y."""
TL_WORN, TL_SOIL, TL_FLAX, TL_RED = '#B08A5C', '#6A5038', '#EDE0C4', '#A8432F'

TL_STEEL = (PLASTER[0]+PLASTER[2]*.12, PLASTER[1]+PLASTER[3]*.40, PLASTER[2]*.20, PLASTER[3]*.28)       # intonaco pulito: tinto STEEL fa l'acciaio usato
TL_FORGED = '#77757C'   # ferro battuto e brunito del corpo dell'incudine: solo il piano resta lucido


def tl_lathe(mb, a, d, prof, col=F_OAK, reg=None, n=12, tone=1.):
    """Pezzo tornito dal punto a lungo d; prof = [(raggio, quota lungo l'asse, ombra), ...]. Gli spigoli vivi restano netti."""
    a, T = Vector(a), Vector(d).normalized()
    X, Y = f_frame(T)
    reg = reg or W_PAINT[1]
    row = lambda r, s: [a+T*s+(X*math.cos(6.2832*i/n)+Y*math.sin(6.2832*i/n))*r for i in range(n)]
    s0 = prof[0][1]
    us = lambda s: [((.06+(s-s0)/2.1) % 1, .1+.5*abs(2*i/n-1)) for i in range(n)]
    runs, cur = [], [prof[0]]
    for p, q in zip(prof, prof[1:]):
        if len(cur) > 1:
            o = cur[-2]
            u, v = Vector((p[0]-o[0], p[1]-o[1])), Vector((q[0]-p[0], q[1]-p[1]))
            if u.length > 1e-6 and v.length > 1e-6 and u.angle(v) > .75:
                runs.append(cur)
                cur = [p]
        cur.append(q)
    runs.append(cur)
    with f_tint(mb, col):
        for run in runs:
            f_grid(mb, [row(r, s) for r, s, _ in run], reg, [us(s) for _, s, _ in run], [[k*tone]*n for *_, k in run], close=True)


def tl_loft(mb, loops, reg, shades, col=None, caps=True, smooth=True, scale=.9):
    """Superficie fra anelli chiusi con lo stesso numero di punti; il verso delle facce si corregge da solo. shades come loops."""
    n = len(loops[0])
    loops = [[Vector(p) for p in r] for r in loops]
    mid = [sum(r, Vector())/n for r in loops]
    j = max(range(len(loops)-1), key=lambda q: (mid[q+1]-mid[q]).length)
    vol = sum(((loops[j][(i+1) % n]-loops[j][i]).cross(loops[j+1][i]-loops[j][i])).dot(loops[j][i]-mid[j]) for i in range(n))
    if vol < 0:
        loops, shades = [r[::-1] for r in loops], [s[::-1] for s in shades]
    U = [[(.05+.9*abs((q*scale*.5) % 2-1), .05+.9*abs(2*i/n-1)) for i in range(n)] for q in ((m-mid[0]).length for m in mid)]
    with f_tint(mb, col):
        if smooth:
            f_grid(mb, loops, reg, U, shades, close=True)
        else:
            for i in range(n):
                k = (i+1) % n
                f_grid(mb, [[r[i], r[k]] for r in loops], reg, [[u[i], u[k]] for u in U], [[s[i], s[k]] for s in shades], smooth=False)
        if caps:
            for r, s, up in ((loops[0], shades[0], False), (loops[-1], shades[-1], True)):
                f = tuple(range(n))
                mb.add(r, [f if up else f[::-1]], [uv(reg, .5+.3*math.cos(6.2832*i/n), .5+.3*math.sin(6.2832*i/n)) for i in range(n)], [q*.92 for q in s], smooth=False)


def tl_block(mb, c, size, col=F_IRON, rot=None, bev=.006, reg=None, long=0, tone=1.):
    """Blocco di ferro o legno piccolo, smussato su tutti gli spigoli."""
    h = [s/2 for s in size]
    a, b = [q for q in range(3) if q != long]
    bev = min(bev, h[a]*.6, h[b]*.6, h[long]*.6)
    M = Matrix.Translation(Vector(c)) @ (rot.to_4x4() if rot else Matrix())
    loops, sh = [], []
    for s, k in ((-h[long], bev), (-h[long]+bev, 0), (h[long]-bev, 0), (h[long], bev)):
        A, B = h[a]-k, h[b]-k
        e = bev*.7
        row = []
        for x, y in ((A, -B+e), (A, B-e), (A-e, B), (-A+e, B), (-A, B-e), (-A, -B+e), (-A+e, -B), (A-e, -B)):
            v = Vector((0, 0, 0))
            v[long], v[a], v[b] = s, x, y
            row.append(M @ v)
        loops.append(row)
        top = max(p.z for p in row)
        sh.append([tone*(1.04 if p.z > top-.004-bev else .86) for p in row])
    tl_loft(mb, loops, reg or IRON, sh, col, smooth=False)


def tl_beam(mb, R, a, b, w, t, col=F_OAK, up=(0, 0, 1), **k):
    """Asse o trave da a a b: w = larghezza di traverso, t = spessore nella direzione up."""
    a, b = Vector(a), Vector(b)
    x = (b-a).normalized()
    y = Vector(up).cross(x).normalized()
    z = x.cross(y)
    f_board(mb, R, (a+b)/2, ((b-a).length, w, t), 0, col, Matrix((x, y, z)).transposed(), **k)


def tl_arc(mb, c, sec, a0, a1, seg, col, reg, tone=1., shade=None, u0=.1, caps=True):
    """Pezzo ad arco nel piano XZ intorno a c: sec = sezione chiusa [(raggio, y), ...]; a0, a1 in radianti."""
    n = len(sec)
    P = [[Vector((c[0]+r*math.cos(a), c[1]+y, c[2]+r*math.sin(a))) for r, y in sec] for a in (lerp(a0, a1, j/seg) for j in range(seg+1))]
    rm = sum(r for r, _ in sec)/n
    ym = sum(y for _, y in sec)/n
    area = sum((sec[i][0]-rm)*(sec[(i+1) % n][1]-ym)-(sec[(i+1) % n][0]-rm)*(sec[i][1]-ym) for i in range(n))
    shade = shade or [1.]*n
    run = [0.]
    for i in range(n):
        q, w = sec[i], sec[(i+1) % n]
        run.append(run[-1]+math.hypot(w[0]-q[0], w[1]-q[1]))
    with f_tint(mb, col):
        for i in range(n):
            k = (i+1) % n
            U = [[(u0+abs(a1-a0)*rm*j/seg/2.1, .1+run[i]/.3), (u0+abs(a1-a0)*rm*j/seg/2.1, .1+run[i+1]/.3)] for j in range(seg+1)]
            s = tone*shade[i]
            # il verso dipende da come gira la sezione: r, y, tangente e' una terna destra
            f_grid(mb, [[r[i], r[k]] for r in P], reg, U, [[s, s]]*(seg+1), smooth=True, flip=(area > 0) != (a1 > a0))
        if caps:
            for r, up in ((P[0], False), (P[-1], True)):
                f = tuple(range(n))
                mb.add(r, [f if up == ((area > 0) != (a1 > a0)) else f[::-1]], [uv(ENDS[0] if reg != IRON else IRON, .5+.3*math.cos(6.2832*i/n), .5+.3*math.sin(6.2832*i/n)) for i in range(n)], [tone*.62]*n, smooth=False)


def tl_wheel(mb, R, c, r, b, t, spokes=10, col=F_HONEY, hub=(.05, .13), tyre=True, spoke=.013, axle=True):
    """Ruota vera nel piano XZ: gavelli separati (uno ogni due razze), cerchione di ferro inchiodato, razze tornite, mozzo con ghiere.
    r = raggio esterno, b = altezza del gavello, t = spessore, hub = (raggio, lunghezza)."""
    c = Vector(c)
    ro = r-(.006 if tyre else 0)
    ri, e = ro-b, .007
    m = spokes//2
    sec = [(ri+e, -t/2), (ro-e*.4, -t/2), (ro, -t/2+e*.4), (ro, t/2-e*.4), (ro-e*.4, t/2), (ri+e, t/2), (ri, t/2-e), (ri, -t/2+e)]
    if tyre:                                                                                          # gli smussi esterni li copre il cerchione
        sec = [(ri+e, -t/2), (ro, -t/2), (ro, t/2), (ri+e, t/2), (ri, t/2-e), (ri, -t/2+e)]
    for i in range(m):
        a0, a1 = 6.2832*i/m+.0026/r, 6.2832*(i+1)/m-.0026/r
        tl_arc(mb, c, sec, a0, a1, 5 if r < .3 else 7, col, R.choice(W_PAINT), R.uniform(.82, 1.02), (1., .9, 1., .92, .84, .92) if tyre else (1., 1., 1., 1., 1., .92, .84, .92), R.uniform(0, .4))
        # spina di legno fra un gavello e l'altro, appena visibile nella fessura
        am = 6.2832*i/m
        q = c+Vector((math.cos(am)*(ri+b*.5), 0, math.sin(am)*(ri+b*.5)))
        d = Vector((-math.sin(am), 0, math.cos(am)))
        f_tube(mb, [q-d*.02, q+d*.02], b*.16, col=F_WALN, n=5, k=1, caps=False)
    if tyre:
        w = t/2+.002
        tl_arc(mb, c, [(ro-.001, -w), (r, -w), (r, w), (ro-.001, w)], 0, 6.2832, 30, F_IRON, IRON, .92, (.8, 1., .8, .6), caps=False)
        for i in range(m if r > .3 else 0):
            a = 6.2832*(i+.5)/m+.05
            d = Vector((math.cos(a), 0, math.sin(a)))
            f_nail(mb, c+d*(r-.001), d, .006, h=.35)
    hr, hl = hub
    for i in range(spokes):
        a = 6.2832*(i+.5)/spokes
        d = Vector((math.cos(a), 0, math.sin(a)))
        L = ri-hr*.8+.006
        q = R.uniform(.86, 1.02)
        tl_lathe(mb, c+d*hr*.8, d, [(spoke*1.05, 0, .6*q), (spoke*1.25, L*.18, q), (spoke*.88, L*.7, q), (spoke*.82, L, .75*q)], col, n=6)
    y0 = -hl/2
    tl_lathe(mb, c+Vector((0, y0, 0)), (0, 1, 0), [(hr*.30, 0, .5), (hr*.70, 0, .85), (hr*.78, hl*.05, 1.), (hr*.84, hl*.22, 1.), (hr, hl*.34, 1.), (hr*1.04, hl*.5, .92), (hr, hl*.66, 1.), (hr*.84, hl*.78, 1.), (hr*.78, hl*.95, .95), (hr*.70, hl, .8), (hr*.30, hl, .5)], col, n=12)
    if tyre:
        for s in (.12, .88):
            k = hr*.80
            tl_lathe(mb, c+Vector((0, y0+hl*s-.007, 0)), (0, 1, 0), [(k, 0, .7), (k+.005, 0, 1.), (k+.005, .014, 1.), (k, .014, .7)], F_IRON, IRON, 14)


def tl_hammer(mb, R, L=.34, big=1., col=STEEL):
    """Mazzuolo da fabbro sdraiato: manico lungo Y con la testa in +Y, appoggiato a z = 0 sulla testa e sull'estremita' del manico."""
    h = .046*big
    f_tube(mb, [(0, -L/2, .013*big), (0, -L*.36, .016*big), (0, -L*.1, .018*big), (0, L*.25, .021*big), (0, L/2+.004, h/2)], .0125*big, .010*big, F_HONEY, n=8, k=3, flat=.75, shade=lambda t: .86+.18*min(1, 3*t))
    y = L/2-.018*big
    tl_block(mb, (0, y, h/2), (.062*big, h*.94, h), col, bev=.004, reg=TL_STEEL, tone=.34)
    tl_lathe(mb, (.028*big, y, h/2), (1, 0, 0), [(h*.40, 0, .28), (h*.40, .014*big, .34), (h*.50, .022*big, .36), (h*.50, .036*big, .45), (h*.42, .041*big, .75), (0, .042*big, .85)], col, TL_STEEL, 10)
    w = h*.46
    tl_loft(mb, [[(x, y+s*w, h/2+q*k) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, k in ((-.028*big, w), (-.070*big, .005*big))], TL_STEEL, [[.34]*4, [.7]*4], col, smooth=False)


def tl_tongs(mb, p, L=.42, d=(0, -1, 0), col='#8E959A'):
    """Tenaglie appese a testa in giu' da un gancio: p = gancio, d = verso di chi guarda."""
    p, d = Vector(p), Vector(d).normalized()
    x = Vector((0, 0, 1)).cross(d)
    z = Vector((0, 0, -1))
    for s in (-1, 1):
        q = lambda a, h, o=0.: p+x*s*a+z*h+d*(o+s*.004)
        f_tube(mb, [q(.026, 0), q(.030, L*.3), q(.018, L*.6), q(-.004, L*.74)], .0062, .0085, col, n=6, k=3)
        f_tube(mb, [q(-.004, L*.74), q(-.030, L*.82), q(-.028, L*.92), q(-.006, L)], .0100, .0062, col, n=6, k=3, flat=.7)
    f_nail(mb, p+z*L*.74+d*.012, d, .012)


# ---------- filatoio
def x_spinning_wheel(R):
    """Filatoio a pedale: la ruota muove con la corda la puleggia del fuso, il piede la fa girare con pedale, tirante e manovella."""
    mb = MB()
    c, dk = '#8E6440', '#6E4A30'
    slope = -.10
    top = lambda x: .485+slope*x
    # panca inclinata e tre gambe tornite infilate nella panca
    tl_beam(mb, R, (-.415, 0, .457-slope*-.415*-1), (.455, 0, .457+slope*.455), .165, .055, c, bev=.010, wear=.007, seg=8)
    feet = [((-.335, 0), (-.415, 0)), ((.335, -.050), (.395, -.225)), ((.335, .050), (.395, .225))]
    for (x, y), (fx, fy) in feet:
        a, b = Vector((fx, fy, 0)), Vector((x, y, top(x)-.045))
        L = (b-a).length
        tl_lathe(mb, a, b-a, [(0, 0, .5), (.013, 0, .7), (.017, .008, .85), (.013, .05, .9), (.021, .075, 1.), (.015, .10, .85), (.017, L*.40, 1.), (.026, L*.66, 1.02), (.016, L*.80, .85), (.023, L*.86, 1.), (.018, L*.92, .85), (.017, L, .7)], c, n=8)
    # montanti della ruota con puntelli
    cx, cz, rw = .22, .895, .378
    for s in (-1, 1):
        y = s*.072
        z0, H = top(cx)-.01, cz+.035-top(cx)+.01
        tl_lathe(mb, (cx, y, z0), (0, 0, 1), [(.021, 0, .7), (.024, .02, 1.), (.016, .045, .85), (.022, .07, 1.), (.014, .10, .9), (.019, H*.5, 1.), (.014, H-.12, .9), (.021, H-.085, 1.), (.018, H-.06, 1.), (.020, H, 1.), (.012, H+.012, 1.), (.015, H+.022, 1.), (0, H+.034, 1.)], c, n=8)
        f_tube(mb, [(.405, s*.066, top(.405)-.006), (cx+.012, y, cz-.13)], .0085, col=c, n=6, k=1)
    # ruota: cerchio con la gola per la corda, razze tornite, mozzo
    C0 = (cx, 0, cz)
    ri, t = rw-.044, .046
    sec = [(ri+.006, -t/2), (rw-.004, -t/2), (rw, -t/2+.004), (rw, -.009), (rw-.009, -.004), (rw-.009, .004), (rw, .009), (rw, t/2-.004), (rw-.004, t/2), (ri+.006, t/2), (ri, t/2-.006), (ri, -t/2+.006)]
    for i in range(4):
        tl_arc(mb, C0, sec, 1.5708*i+.004, 1.5708*(i+1)-.004, 9, c, W_PAINT[i % len(W_PAINT)], R.uniform(.90, 1.04), (1., 1.05, 1., .6, .45, .6, 1., 1.05, 1., .92, .86, .92), R.uniform(0, .3))
    for i in range(12):
        a = 6.2832*(i+.5)/12
        d = Vector((math.cos(a), 0, math.sin(a)))
        L = ri-.028+.004
        tl_lathe(mb, Vector(C0)+d*.028, d, [(.007, 0, .6), (.0075, L*.16, .95), (.0125, L*.25, 1.), (.007, L*.34, .85), (.0100, L*.56, 1.02), (.0065, L*.78, .85), (.011, L*.86, 1.), (.0065, L, .7)], c, n=6)
    tl_lathe(mb, (cx, -.048, cz), (0, 1, 0), [(.010, 0, .5), (.022, 0, .9), (.026, .010, 1.), (.024, .022, .9), (.037, .034, 1.), (.037, .062, 1.), (.024, .074, .9), (.026, .086, 1.), (.022, .096, .9), (.010, .096, .5)], dk, n=14)
    # asse di ferro con manovella davanti, tirante di legno fino al pedale
    tl_lathe(mb, (cx, -.108, cz), (0, 1, 0), [(0, 0, .8), (.0075, 0, 1.), (.0075, .206, 1.), (0, .206, .8)], F_IRON, IRON, 8)
    pin = Vector((cx-.032, -.106, cz-.040))
    f_tube(mb, [(cx, -.106, cz), pin], .0075, col=F_IRON, n=6, k=1)
    tl_lathe(mb, pin+Vector((0, .006, 0)), (0, -1, 0), [(.006, 0, .8), (.006, .030, 1.), (.010, .030, 1.), (.010, .036, 1.), (0, .038, 1.)], F_IRON, IRON, 8)
    px, pz, py = .10, .098, -.122
    f_tube(mb, [pin+Vector((0, -.014, .018)), pin+Vector((-.010, -.015, -.10)), (px+.012, py, pz+.16), (px, py, pz+.055)], .0085, .0075, c, n=7, k=4, flat=.7)
    f_tube(mb, [(px, py-.010, pz+.075), (px+.010, py-.004, pz+.03), (px, py, pz-.012), (px-.010, py-.004, pz+.03), (px, py-.010, pz+.075)], .003, col=F_ROPE, n=4, k=3)
    # pedale: barra girevole fra le due gambe della ruota e tavoletta consumata dal piede
    tl_lathe(mb, (.385, -.200, .065), (0, 1, 0), [(0, 0, .7), (.010, 0, .9), (.013, .03, 1.), (.013, .37, 1.), (.010, .40, .9), (0, .40, .7)], c, n=8)
    tl_beam(mb, R, (.380, -.105, .070), (-.085, -.105, .110), .088, .018, TL_WORN, bev=.005, wear=.012, seg=6)
    tl_beam(mb, R, (.300, -.105, .061), (.300, .06, .061), .030, .018, c, bev=.004)
    # testa del fuso: traversa, due sostegni, fuso di ferro con puleggia, rocchetto e aletta a ganci
    fx, fz = -.225, .735
    zb = top(fx)
    tl_lathe(mb, (fx, -.040, zb-.012), (0, 0, 1), [(.024, 0, .7), (.026, .012, 1.), (.018, .028, .9), (.022, .045, 1.)], c, n=10)
    tl_lathe(mb, (fx, -.195, zb+.048), (0, 1, 0), [(0, 0, .8), (.012, .002, 1.), (.018, .012, 1.), (.014, .024, .85), (.020, .036, 1.), (.021, .12, 1.), (.020, .222, 1.), (.014, .234, .85), (.018, .246, 1.), (.012, .256, 1.), (0, .258, .8)], c, n=10)
    for y in (-.148, .030):
        h = fz-zb-.048
        tl_lathe(mb, (fx, y, zb+.048), (0, 0, 1), [(.011, 0, .8), (.013, .03, 1.), (.009, .05, .85), (.015, h*.55, 1.), (.010, h*.78, .85), (.014, h-.02, 1.), (.014, h+.018, 1.), (.008, h+.028, .9), (.012, h+.042, 1.), (0, h+.054, 1.)], c, n=9)
    tl_lathe(mb, (fx, -.186, fz), (0, 1, 0), [(.004, 0, .4), (.0085, 0, 1.), (.0085, .05, 1.), (.005, .055, 1.), (.005, .235, 1.), (0, .235, .8)], F_IRON, IRON, 8)
    tl_lathe(mb, (fx, -.018, fz), (0, 1, 0), [(.006, 0, .6), (.034, 0, .95), (.036, .006, 1.), (.026, .013, .6), (.026, .021, .6), (.036, .028, 1.), (.034, .034, .95), (.006, .034, .6)], dk, n=14)
    tl_lathe(mb, (fx, -.112, fz), (0, 1, 0), [(.006, 0, .6), (.024, 0, 1.), (.024, .007, 1.), (.012, .008, .7), (.012, .082, .7), (.024, .083, 1.), (.024, .090, 1.), (.006, .090, .6)], dk, n=12)
    pr = [(.013, .010, .8)]
    for i in range(6):
        g = .0215*(1-.35*((i-2.5)/3)**2)
        pr += [(g, .015+.011*i, 1.), (g-.002, .0205+.011*i, .78)]
    tl_lathe(mb, (fx, -.112, fz), (0, 1, 0), pr+[(.013, .080, .8)], TL_FLAX, PLASTER, 12)
    ax = Vector((.80, 0, .60))
    for s in (-1, 1):
        q = lambda o, y: Vector((fx, y, fz))+ax*s*o
        f_tube(mb, [q(0, -.134), q(.022, -.132), q(.040, -.116), q(.044, -.09), q(.045, -.034)], .0062, .0052, c, n=6, k=3)
        for i in range(4):
            y = -.10+.018*i
            f_tube(mb, [q(.045, y), q(.045, y)+Vector((0, 0, .011)), q(.051, y)+Vector((0, .003, .013))], .0013, col=F_IRON, n=3, k=1)
    # corda di trasmissione tesa fra la gola della ruota e la puleggia
    A, B, ra, rb = Vector((cx, 0, cz)), Vector((fx, 0, fz)), rw-.006, .029
    D = B-A
    th, g = math.atan2(D.z, D.x), math.acos((ra-rb)/D.length)
    pts = [A+Vector((math.cos(a), 0, math.sin(a)))*ra for a in (lerp(th+g, th+2*math.pi-g, i/28) for i in range(29))]
    pts += [B+Vector((math.cos(a), 0, math.sin(a)))*rb for a in (lerp(th-g, th+g, i/5) for i in range(6))]
    f_tube(mb, pts+pts[:1], .0032, col='#D8C49A', n=4, k=1, closed=True, caps=False)
    # vite che tende la corda, in testa alla panca
    tl_lathe(mb, (-.405, 0, .497), (-1, 0, .10), [(.010, 0, .7), (.010, .014, .8), (.017, .016, 1.), (.020, .026, 1.), (.014, .036, 1.), (0, .040, 1.)], dk, n=9)
    # conocchia: asta, fiocco di lino legato con un nastro e filo che scende al fuso
    ba, tp = Vector((-.350, .052, top(-.35)-.02)), Vector((-.345, .020, 1.262))
    d = tp-ba
    L = d.length
    tl_lathe(mb, ba, d, [(.012, 0, .7), (.016, .03, 1.), (.010, .05, .85), (.011, L*.3, 1.), (.015, L*.42, 1.), (.009, L*.46, .9), (.008, L-.05, 1.), (.013, L-.03, 1.), (.010, L-.014, 1.), (0, L, 1.)], c, n=8)
    ce, dn = ba.lerp(tp, .755), d.normalized()
    X, Y = f_frame(dn)
    for k, r, z, q, h in ((1, 0, -.170, .148, .235), (1, 0, -.045, .122, .205), (4, .026, -.125, .096, .125), (4, .024, -.005, .082, .120)):
        for i in range(k):
            a = 6.2832*(i+.5*(z == 0))/k+R.uniform(-.3, .3)
            p = ce+dn*z+(X*math.cos(a)+Y*math.sin(a))*r
            soft(mb, p, (q, q, h), R.choice((TL_FLAX, '#E8DDC2')), 2.1, .11, *((12, 8) if k == 1 else (8, 6)), dark=.80)
    for z, r in ((-.040, .076), (-.030, .075)):                                                       # nastro che tiene la lana alla conocchia
        f_tube(mb, [ce+dn*(z+.004*math.sin(i*1.3))+(X*math.cos(i*.4488)+Y*math.sin(i*.4488))*r for i in range(15)], .0058, col='#B4475A', n=4, k=1, reg=PLASTER, closed=True, caps=False)
    q = ce+dn*-.035+Vector((.016, -.077, 0))
    for s in (-1, 1):
        f_tube(mb, [q, q+Vector((s*.020, -.010, .014)), q+Vector((s*.030, -.006, -.004)), q+Vector((s*.004, -.004, -.002))], .0045, .0040, '#B4475A', n=4, k=2, reg=PLASTER)
        f_tube(mb, [q, q+Vector((s*.010, -.010, -.030)), q+Vector((s*.016, -.006, -.075))], .0045, .0035, '#B4475A', n=4, k=2, reg=PLASTER)
    low = ce-dn*.150+Vector((.020, -.035, 0))
    f_tube(mb, [low, low.lerp(Vector((fx, -.19, fz)), .55)+Vector((.004, 0, -.02)), (fx, -.186, fz)], .0034, .0016, TL_FLAX, n=4, k=3, reg=PLASTER)
    return mb


# ---------- mola
def x_grindstone(R):
    """Mola ad acqua: pietra su asse di ferro in due bronzine, manovella a destra, vaschetta appesa sotto che bagna il taglio."""
    mb = MB()
    zc, rs, w = .600, .342, .112
    rail = .168
    # cavalletto: due correnti incastrati su quattro gambe divaricate, con traversi
    for s in (-1, 1):
        tl_beam(mb, R, (s*rail, -.435, .520), (s*rail, .435, .520), .070, .085, F_OAK, bev=.009, wear=.008, split=.09)
        for q in (-1, 1):
            f_pole(mb, R, (s*.300, q*.480, 0), (s*(rail+.010), q*.315, .505), .036, .034, F_OAK, n=9, knots=1)
            tl_lathe(mb, (s*(rail+.030), q*.315, .520), (s, 0, 0), [(.011, 0, .8), (.011, .012, 1.), (0, .014, .9)], TL_WORN, n=7)
    for q in (-1, 1):
        f_board(mb, R, (0, q*.395, .515), (.275, .050, .055), 0, F_OAK)
        f_pole(mb, R, (-.262, q*.425, .160), (.262, q*.425, .160), .017, .017, F_OAK, n=7, knots=0)
    # pietra: bordo consumato nel mezzo, facce scalpellate con i segni a cerchio, foro quadro con cunei
    n, st, seed = 40, '#B4AEA4', R.uniform(0, 50)
    chip = lambda a, y: -.012*max(0, n3((math.cos(a)*3, math.sin(a)*3, y*9), 1.8, seed)-.10)
    pt = lambda r, a, x: (x, r*math.cos(a), zc+r*math.sin(a))
    A = [6.2832*i/n for i in range(n)]
    rim = [(-w/2, .9), (-w/2+.007, 1.), (-w*.25, 1.), (0, .96), (w*.25, 1.), (w/2-.007, 1.), (w/2, .9)]
    P = [[pt(rs-(.009 if abs(x) > w/2-.001 else 0)-.007*math.exp(-(x/.034)**2)+chip(a, x)*(2.2 if abs(x) > w*.4 else .4), a, x) for a in A] for x, _ in rim]
    K = [[k*(.62 if math.sin(a) < -.80 else .72+.28*min(1, (math.sin(a)+.80)/.5))*(1+.10*n3((a*3, x*20, 0), 1.5, seed)) for a in A] for x, k in rim]
    with tint(mb, st):
        f_grid(mb, P, S_PAINT[2], [[(.05+.9*abs((a/6.2832*4) % 2-1), .3+x*1.8) for a in A] for x, _ in rim], K, close=True, smooth=True)
        for s in (-1, 1):
            rr = [(None, .96), (rs*.90, .92), (rs*.74, .84), (rs*.60, .95), (rs*.42, .86), (rs*.26, .92), (.030, .70)]
            Q = [P[-1] if s > 0 else P[0]]+[[pt(r, a, s*(w/2+.0025*n3((a*2, r*22, s), 1.4, seed)+(.003 if j % 2 else 0))) for a in A] for j, (r, _) in enumerate(rr[1:])]
            U = [[(.5+.46*(p[1]/rs), .5+.46*((p[2]-zc)/rs)) for p in row] for row in Q]
            f_grid(mb, Q, S_PAINT[2], U, [[k*(.70 if p[2] < zc-rs*.76 else 1.)*(1+.08*n3((p[1]*9, p[2]*9, 0), 1.2, seed)) for p in row] for row, (_, k) in zip(Q, rr)], close=True, flip=s < 0)
    for s in (-1, 1):
        tl_block(mb, (s*(w/2+.004), 0, zc), (.018, .088, .088), F_OAK, Matrix.Rotation(.25, 4, 'X'), .004, W_PAINT[1])
        for a in (.25, 1.82, 3.39, 4.96):
            f_nail(mb, (s*(w/2+.013), .048*math.cos(a+.785), zc+.048*math.sin(a+.785)), (s, 0, 0), .006)
    # asse, bronzine di ferro inchiodate ai correnti, manovella con impugnatura girevole
    tl_lathe(mb, (-.232, 0, zc), (1, 0, 0), [(0, 0, .8), (.015, 0, .9), (.017, .003, 1.), (.017, .537, 1.), (0, .54, .9)], F_IRON, IRON, 10)
    for s in (-1, 1):
        x = s*rail
        tl_block(mb, (x, 0, .572), (.050, .105, .030), F_OAK, None, .004, W_PAINT[1])
        f_tube(mb, [(x, -.062, .566), (x, -.034, .572), (x, -.027, .600), (x, 0, .624), (x, .027, .600), (x, .034, .572), (x, .062, .566)], .0065, col=F_IRON, n=6, k=2)
        for q in (-1, 1):
            tl_block(mb, (x, q*.075, .5665), (.036, .040, .008), F_IRON, bev=.002)
            f_nail(mb, (x, q*.078, .5705), (0, 0, 1), .008)
    x = .298
    arm = Vector((0, -.150, -.055))
    tl_block(mb, (x, 0, zc), (.024, .046, .046), F_IRON, bev=.005)
    f_tube(mb, [(x, 0, zc), Vector((x+.004, 0, zc))+arm*.5, Vector((x, 0, zc))+arm], .0125, .0105, F_IRON, n=7, k=3, flat=.75)
    h = Vector((x-.012, 0, zc))+arm
    tl_lathe(mb, h, (1, 0, 0), [(0, 0, .8), (.0085, 0, 1.), (.0085, .034, 1.)], F_IRON, IRON, 8)
    tl_lathe(mb, h+Vector((.030, 0, 0)), (1, 0, 0), [(.009, 0, .7), (.015, .002, 1.), (.0185, .025, 1.05), (.0185, .055, 1.05), (.015, .078, 1.), (.017, .090, 1.), (.010, .097, .9), (0, .098, .8)], TL_WORN, n=10)
    # vaschetta a doghe piatte, appesa ai correnti con due staffe
    L, W, z0, H = .60, .222, .196, .130
    for s in (-1, 1):
        f_board(mb, R, (s*(W/2-.010), 0, z0+H/2), (.020, L, H), 1, F_HONEY, bev=.004)
        f_board(mb, R, (0, s*(L/2-.028), z0+H/2-.006), (W-.042, .022, H-.012), 0, F_HONEY, bev=.004)
    f_board(mb, R, (0, 0, z0+.010), (W-.042, L-.02, .020), 1, F_HONEY, bev=.003, seg=1)
    g = 8
    with tint(mb, '#7FA6A8'):
        P = [[(xx, lerp(-L/2+.04, L/2-.04, i/g), z0+H-.030+.0015*math.sin(i*2.1+xx*30)) for xx in (-.090, 0, .090)] for i in range(g+1)]
        f_grid(mb, P, PLASTER, [[(.2+.2*i, .2+.05*j) for i in range(3)] for j in range(g+1)], [[.85, 1.05, .85]]*(g+1), flip=True)
    for q in (-.205, .205):
        a, b = W/2+.004, z0-.004
        for s in (-1, 1):
            f_tube(mb, [(s*(rail-.036), q, .530), (s*(rail-.037), q, .500), (s*a, q, z0+H+.02), (s*a, q, b), (0, q, b-.001)], .0055, col=F_IRON, n=5, k=1)
            f_nail(mb, (s*(rail-.037), q, .528), (-s, 0, 0), .009)
    # appoggio per la mano davanti alla pietra e tavoletta dietro con cote e coltello da affilare
    tl_beam(mb, R, (-.215, -.375, .578), (.215, -.375, .578), .062, .026, TL_WORN, bev=.006, wear=.010)
    f_board(mb, R, (0, .404, .5745), (.420, .150, .022), 0, F_PALE, bev=.004)
    with put(mb, -.075, .400, .5865, 12):
        tl_block(mb, (0, 0, .010), (.135, .036, .020), '#8C8F92', bev=.003, reg=S_PAINT[2])
    with put(mb, .085, .400, .5870, 70):
        f_tube(mb, [(-.105, 0, .010), (-.06, 0, .011), (-.008, 0, .009)], .010, .009, F_WALN, n=7, k=2, flat=.8)
        tl_loft(mb, [[(x, y0, .006), (x, y1, .0085), (x, y0, .011)] for x, y0, y1 in ((-.012, .010, -.012), (.07, .010, -.014), (.115, .006, -.006), (.135, -.001, -.002))], TL_STEEL, [[.7, 1.1, .9]]*4, STEEL, smooth=False)
    return mb


# ---------- vanghe
def tl_spade(mb, R, foot, d, L, grip=.15):
    """Vanga da terra: lama forgiata bombata con la pedata ripiegata, bussola a due alette, manico consumato e impugnatura a T."""
    foot, d = Vector(foot), Vector(d).normalized()
    x = Vector((1, 0, 0))
    x = (x-d*x.dot(d)).normalized()
    nf = d.cross(x)*-1 if d.cross(x).y > 0 else d.cross(x)                                            # verso chi guarda
    H, m, k = .290, 8, 7
    prof = [(0, .078), (.10, .088), (.30, .094), (.60, .097), (.85, .099), (1., .100)]
    sd = R.uniform(0, 40)
    for back in (0, 1):
        P, U, K = [], [], []
        for j in range(k+1):
            v = j/k
            h = f_radius([(b, a) for a, b in prof], v)
            row, us, cs = [], [], []
            for i in range(m+1):
                u = 2*i/m-1
                z = H*v+(.022*u*u*(1-v)**2 if j < 2 else 0)
                bow = .016*(1-u*u)-.004
                e = .0035 if 0 < i < m and j else .0008
                row.append(foot+x*u*h+d*z+nf*(bow+(-e if back else e)))
                us.append((.1+.35*(u+1), .1+.7*v))
                soil = n3((u*2, v*3, back), 1.5, sd)*.35+.52-v
                cs.append((.40, .27, .17) if soil > .12 else (.43, .36, .29) if soil > 0 else (.44+.30*(abs(u) > .9),)*3)
            P.append(row)
            U.append(us)
            K.append(cs)
        nn = (P[0][1]-P[0][0]).cross(P[1][0]-P[0][0]).dot(nf)
        with tint(mb, STEEL):
            f_grid(mb, P, TL_STEEL, U, K, flip=(nn < 0) != bool(back))
    for s in (-1, 1):                                                                                  # pedata ripiegata, dove spinge il piede
        a, b = foot+d*H+x*s*.030+nf*.010, foot+d*H+x*s*.101+nf*(-.004)
        f_tube(mb, [a, a.lerp(b, .5)+nf*.004, b], .0068, .0062, STEEL, n=6, k=2, reg=TL_STEEL, shade=lambda t: .62)
    # bussola con costola e ribattini
    s0 = foot+d*(H*.52)+nf*.012
    tl_loft(mb, [[s0+d*h+x*math.cos(a)*r+nf*(math.sin(a)*r*fl+o) for a in (6.2832*i/8 for i in range(8))] for h, r, fl, o in ((0, .004, .5, 0), (.07, .013, .7, .002), (.14, .020, .9, .000), (.17, .0215, 1., -.004), (.30, .0215, 1., -.010))], TL_STEEL, [[.42]*8]*5, STEEL)
    ax0 = foot+d*(H*.52+.30)+nf*.002
    for h in (-.03, -.10):
        f_nail(mb, ax0+d*h+nf*.0215, nf, .006)
    top = foot+d*L
    q = L-(H*.52+.30)
    tl_lathe(mb, ax0-d*.02, top-ax0, [(.0165, 0, .7), (.0175, .06, .95), (.0170, q*.35, 1.), (.0175, q*.6, 1.08), (.0165, q*.8, 1.02), (.0175, q+.01, .9)], F_OAK, n=9)
    tl_lathe(mb, top-x*grip/2+d*.004, x, [(0, 0, .8), (.013, .001, .95), (.0175, .014, 1.05), (.0165, grip*.5, 1.1), (.0175, grip-.014, 1.05), (.013, grip-.001, .95), (0, grip, .8)], F_HONEY, n=9)


def x_spades(R):
    """Due vanghe e un piccone su una rastrelliera che sta in piedi da sola: piedi a slitta, traversa con i pioli, saette."""
    mb = MB()
    yr, zr = -.075, 1.040
    for s in (-1, 1):
        x = s*.392
        tl_beam(mb, R, (x, -.400, .036), (x, -.012, .036), .062, .072, F_WALN, bev=.010, wear=.008)
        f_board(mb, R, (x, yr+.012, .585), (.056, .050, 1.085), 2, F_OAK, bev=.007, wear=.006)
        tl_beam(mb, R, (x, -.325, .070), (x, yr-.004, .450), .034, .030, F_OAK, bev=.005)
        f_nail(mb, (x+s*.017, -.290, .118), (s, 0, 0), .006)
        f_nail(mb, (x+s*.017, yr-.030, .408), (s, 0, 0), .006)
    f_board(mb, R, (0, yr-.030, zr), (.850, .036, .084), 0, F_OAK, bev=.007, wear=.009, split=.08)
    f_board(mb, R, (0, yr-.026, .235), (.850, .028, .095), 0, F_OAK, bev=.006, wear=.008)
    for s in (-1, 1):
        for z in (zr, .235):
            for q in (-.016, .016):
                f_nail(mb, (s*.392+q, yr-.048 if z > 1 else yr-.040, z+q), (0, -1, 0), .0065)
    front = yr-.048
    slots = (-.262, .015, .270)
    for x in slots:                                                                                   # coppie di pioli che tengono fermi i manici
        for s in (-1, 1):
            tl_lathe(mb, (x+s*.036, front+.004, zr+.004), (0, -1, .14), [(.0095, 0, .7), (.0085, .055, 1.), (.0105, .062, 1.05), (.0085, .072, 1.), (0, .074, .9)], TL_WORN, n=7)
    # le vanghe poggiano di taglio a terra e di manico contro la traversa
    for x, L in ((slots[0], 1.440), (slots[2], 1.400)):
        fy = -.372
        a = Vector((x+R.uniform(-.012, .012), fy, .006))
        b = Vector((x, front-.0225, zr))
        tl_spade(mb, R, a, b-a, L)
    # piccone: piede del manico a terra, ferro sopra la traversa
    x = slots[1]
    a, b = Vector((x, -.300, .002)), Vector((x, front-.021, zr))
    d = (b-a).normalized()
    L = 1.405/d.z
    tl_lathe(mb, a, d, [(.017, 0, .75), (.0205, .02, .9), (.0185, .10, 1.), (.0165, L*.35, 1.08), (.0170, L*.65, 1.05), (.0190, L*.88, 1.), (.0235, L-.05, .95), (.0240, L-.004, .9), (.020, L, 1.), (0, L+.001, 1.)], F_OAK, n=9)
    c = a+d*(L-.045)
    ey = Vector((0, d.z, -d.y))
    loops, sh = [], []
    for u, w, h in ((-.292, .003, .004), (-.27, .007, .008), (-.16, .013, .014), (-.055, .017, .019), (-.040, .031, .027), (.040, .031, .027), (.055, .017, .019), (.16, .020, .013), (.25, .029, .007), (.282, .033, .002)):
        o = c+Vector((u, 0, 0))-d*(1.05*u*u)
        loops.append([o+ey*w*p+d*h*q for p, q in ((1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5), (-.5, -1), (.5, -1), (1, -.5))])
        g = .72 if abs(u) > .25 else .36
        sh.append([g*k for k in (1., 1.08, 1.08, 1., .85, .75, .75, .85)])
    tl_loft(mb, loops, TL_STEEL, sh, STEEL, smooth=False)
    return mb


# ---------- rastrelliera delle assi
def x_lumber_rack(R, w=1.5):
    """Assi segate messe in piedi a stagionare: telaio su piedi a slitta, tavolato rialzato dal bagnato, pioli che separano le essenze."""
    mb = MB()
    front = -.112
    for s in (-1, 0, 1):
        x = s*w/2
        tl_beam(mb, R, (x, -.500, .040), (x, 0, .040), .095, .080, F_WALN, bev=.012, wear=.010)
        f_board(mb, R, (x, -.052, 1.185), (.092, .078, 2.230), 2, F_HONEY, bev=.010, wear=.008, split=.12 if s else 0)
    for z in (.500, 1.200, 1.900):
        f_board(mb, R, (0, front+.012, z), (w+.200, .040, .092), 0, F_HONEY, bev=.007, wear=.008, split=.08)
        for s in (-1, 0, 1):
            for q in (-.020, .020):
                f_nail(mb, (s*w/2+q, front-.0085, z+q*.8), (0, -1, 0), .008)
    for i in range(2):                                                                                # due assi di appoggio sui piedi
        f_board(mb, R, (0, -.415+.150*i, .094), (w+.140, .138, .028), 0, F_OAK, bev=.005, wear=.007)
    zf, foot = .109, -.345
    cols = ('#B98A56', '#A87A4A', '#C99A62', '#9A6E46')
    x = -w/2+.055
    hs = [2.12, 2.36, 2.55, 2.24, 2.06, 2.44, 2.30, 2.16, 1.66, 1.48]
    ws = [.134, .150, .126, .152, .138, .122, .150, .118, .144, .126]
    for i, (h, b) in enumerate(zip(hs, ws)):
        t = R.uniform(.026, .038)
        fy = foot+R.uniform(-.012, .010)
        zt = 1.940 if h > 2. else 1.240                                                              # la corta si appoggia alla traversa di mezzo
        an = math.atan2(front-.010-t/2-(fy), zt-zf)
        up = Vector((R.uniform(-.012, .012), math.sin(an), math.cos(an)))
        a = Vector((x+b/2, fy, zf+t*.5*math.sin(an)))
        up = up.normalized()
        tl_beam(mb, R, a, a+up*(h-.09), b, t, cols[i % 4] if i % 3 else R.choice(cols), up=(0, 1, 0), bev=.0045, wear=.007, split=R.uniform(.12, .24), seg=9, tone=R.uniform(.88, 1.04))
        if i in (0, 7):                                                                              # orlo di corteccia lasciato dalla sega
            s = Vector((1, 0, 0)) if i == 7 else Vector((-1, 0, 0))
            e = a+s*(b/2-.002)
            f_tube(mb, [e+up*q*(h-.09)+Vector((s.x*R.uniform(-.002, .004), -.002, 0)) for q in (.004, .2, .4, .6, .8, .996)], .016, .013, '#6E4E36', n=6, k=2, wob=.18, reg=W_PAINT[2])
        x += b+.005
    # pioli lunghi che dividono i mucchi
    for px in (-w/2+.055+sum(ws[:3])+.0125, -w/2+.055+sum(ws[:7])+.0325):
        tl_lathe(mb, (px, front, 1.905), (0, -1, .10), [(.011, 0, .7), (.010, .11, 1.), (.012, .125, 1.05), (0, .130, 1.)], F_OAK, n=8)
    return mb


# ---------- incudine
def tl_oval(c, hx_, hz, e, n=20):
    """Sezione (offset y, offset z) di un superellissoide: e = 2 tondo, e alto quasi rettangolo."""
    out = []
    for i in range(n):
        a = 6.2832*(i+.5)/n
        k = (abs(math.cos(a))**e+abs(math.sin(a))**e)**(-1/e)
        out.append((c[0]+hx_*k*math.cos(a), c[1]+hz*k*math.sin(a)))
    return out


def x_anvil(R):
    """Incudine da fabbro con corno, tavola, codolo e fori, fermata con grappe su un ceppo cerchiato; martello sul piano e tenaglie appese."""
    mb = MB()
    zt, sd = .462, R.uniform(0, 60)
    n = 40
    # ceppo: corteccia a creste, piede che si allarga, taglio in cima
    prof = [(.386, 0), (.372, .025), (.345, .08), (.322, .16), (.312, .27), (.308, .37), (.306, .435), (.294, .458)]
    P, U, K = [], [], []
    wav = lambda a, z: 1+.022*n3((math.cos(a)*1.2, math.sin(a)*1.2, z*.5), 1.6, sd)*2*(1.5-min(1, z*3))
    rib = [R.uniform(-.5, 1.) for _ in range(n)]
    for r, z in prof:
        row, us, cs = [], [], []
        for i in range(n):
            a = 6.2832*i/n
            ro = wav(a, z)
            g = abs(n3((math.cos(a)*5, math.sin(a)*5, z*1.4), 2.2, sd))
            rr = r*ro+(.012*rib[i])*(.7+g)*(.5 if z > .44 else 1)
            row.append((rr*math.cos(a), rr*math.sin(a), z))
            us.append((.05+z*.9, abs((i/n*6) % 2-1)))
            cs.append(lerp(.62, 1.05, max(0, rib[i]))*lerp(.62, 1., min(1, z*4))*(1+.25*n3((a*2, z*6, 1), 1.2, sd)))
        P.append(row)
        U.append(us)
        K.append(cs)
    with tint(mb, '#7A583E'):
        f_grid(mb, P, W_PAINT[2], U, K, close=True, smooth=False)
    ring = P[-1]
    with tint(mb, '#C39A6C'):
        Q = [ring]+[[(p[0]*k, p[1]*k, zt+dz) for p in ring] for k, dz in ((.965, 0), (.6, .001), (.02, .001))]
        f_grid(mb, Q, ENDS[0], [[(.5+.47*p[0]/.32, .5+.47*p[1]/.32) for p in r] for r in Q], [[(.62*q, .57*q, .72*q)]*n for q in (.80, 1.25, 1.25, 1.25)], close=True)
    for a in (.7, 2.5, 4.4):                                                                          # spacchi di stagionatura
        d, x = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        mb.add([Vector((0, 0, zt+.0022))+d*.285+x*.006, Vector((0, 0, zt+.0022))+d*.285-x*.006, Vector((0, 0, zt+.0022))+d*R.uniform(.20, .24)], [(1, 0, 2)][::-1], [uv(DARK, .4, .4)]*3, [.4]*3, smooth=False)
    prof_z = lambda z: f_radius(prof, z)
    for z, w, a0 in ((.115, .036, -1.0), (.365, .036, -1.35)):                                         # cerchi battuti sul legno, con le teste ribattute
        ring = lambda o, z_, A: [((prof_z(z_)*wav(a, z_)+.0085+o)*math.cos(a), (prof_z(z_)*wav(a, z_)+.0085+o)*math.sin(a), z_) for a in A]
        A = [6.2832*i/40 for i in range(40)]
        sec = ((-.014, z-w/2, .6), (.0045, z-w/2+.003, 1.), (.0045, z+w/2-.003, 1.05), (-.014, z+w/2, 1.1))
        with tint(mb, F_IRON):
            f_grid(mb, [ring(o, z_, A) for o, z_, _ in sec], IRON, [[(abs(i/40*8 % 2-1), .2+.12*k) for i in range(40)] for k in range(4)], [[q]*40 for *_, q in sec], close=True)
            B = [a0+.036*i for i in range(-4, 5)]
            f_grid(mb, [ring(o, z_, B) for o, z_ in ((.004, z-w/2+.002), (.0095, z-w/2+.004), (.0095, z+w/2-.004), (.004, z+w/2-.002))], IRON, [[(.1+.05*i, .1+.05*k) for i in range(9)] for k in range(4)], [[q]*9 for q in (.7, 1., 1.06, 1.1)], smooth=False)
        for q in (-.09, .09):
            f_nail(mb, ring(.0095, z, [a0+q])[0], (math.cos(a0+q), math.sin(a0+q), 0), .008)
    # base e vita
    lo = [(.196, .138, zt+.001), (.200, .142, zt+.010), (.198, .140, zt+.034), (.176, .122, zt+.046), (.118, .092, zt+.078), (.096, .080, zt+.110), (.094, .078, zt+.135), (.112, .084, zt+.165), (.150, .090, zt+.200), (.190, .094, zt+.225)]
    pr = [1., 1.02, 1.05, .95, .80, .78, .80, .78, .70, .62]
    tl_loft(mb, [[(x, y, z) for x, y in tl_oval((-.01, 0), a, b, 7)] for a, b, z in lo], TL_STEEL, [[k*.40]*20 for k in pr], TL_FORGED)
    # corpo: dal codolo al corno, con il gradino della tavola
    zf = .836
    S = [(.312, .070, .776, zf-.004, 9), (.308, .078, .770, zf, 9), (.225, .096, .722, zf, 9), (.140, .098, .682, zf, 9), (-.150, .098, .680, zf, 9), (-.186, .098, .686, zf, 9), (-.190, .098, .686, zf-.003, 9), (-.192, .088, .688, zf-.024, 7), (-.250, .086, .694, zf-.024, 6), (-.285, .080, .700, zf-.022, 3), (-.350, .070, .712, zf-.019, 2.2), (-.450, .053, .738, zf-.016, 2), (-.540, .036, .768, zf-.015, 2), (-.625, .021, .794, zf-.014, 2), (-.660, .011, .807, zf-.014, 2), (-.671, .004, .816, zf-.017, 2)]
    loops, sh = [], []
    for x, hy, z0, z1, e in S:
        o = tl_oval((0, (z0+z1)/2), hy, (z1-z0)/2, e)
        loops.append([(x, y, z) for y, z in o])
        sh.append([lerp(.24, .40, (z-z0)/(z1-z0))+(.24 if z > z1-.012 else 0) for _, z in o])
    tl_loft(mb, loops, TL_STEEL, sh, TL_FORGED)
    # piano d'acciaio lucidato dai colpi, foro quadro e foro tondo
    with tint(mb, '#B4C4CE'):
        xs = [-.184+.488*i/8 for i in range(9)]
        hy = [.091, .091, .091, .091, .091, .091, .090, .088, .074]
        f_grid(mb, [[(x, s*h, zf+.0012-.0008*(s == 0)) for x, h in zip(xs, hy)] for s in (-1, 0, 1)], TL_STEEL, [[(.3+x, .2+.2*(s+1)) for x in xs] for s in (-1, 0, 1)], [[.66+.04*(i % 2) for i in range(9)], [.84]*9, [.66]*9], smooth=True)
    f = lambda pts: mb.add([(x, y, zf+.0030) for x, y in pts], [tuple(range(len(pts)))], [uv(DARK, .4, .4)]*len(pts), [.45]*len(pts), smooth=False)
    f([(.205, -.013), (.231, -.013), (.231, .013), (.205, .013)])
    f([(.268+.008*math.cos(a*.785), .030+.008*math.sin(a*.785)) for a in range(8)])
    # grappe di ferro che tengono la base sul ceppo
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*.130-.01, sy*.128
            f_tube(mb, [(x, y+sy*.045, zt-.004), (x, y+sy*.045, zt+.042), (x, y+sy*.036, zt+.050), (x, y-sy*.012, zt+.046)], .0072, col=F_IRON, n=6, k=2)
    with put(mb, .035, .0, zf+.0035, 24):
        tl_hammer(mb, R, .33)
    # tenaglie appese a un gancio infisso nel cerchio alto
    a = -2.05
    d = Vector((math.cos(a), math.sin(a), 0))
    hk = d*.330+Vector((0, 0, .372))
    f_tube(mb, [hk-d*.02, hk+d*.022, hk+d*.030+Vector((0, 0, .018))], .006, col=F_IRON, n=6, k=2)
    x = Vector((0, 0, 1)).cross(d)
    tl_tongs(mb, hk+d*.020-Vector((0, 0, .004)), .335, d)
    f_tube(mb, [hk+d*.020+x*.026-Vector((0, 0, .004)), hk+d*.021+x*.012+Vector((0, 0, .006)), hk+d*.021-x*.012+Vector((0, 0, .006)), hk+d*.020-x*.026-Vector((0, 0, .004))], .0055, col='#8E959A', n=6, k=2)
    return mb


# ---------- scivolo per botti
def x_barrel_ramp(R, L=1.5, w=.62, h=.62):
    """Scivolo per botti: due travi, tavolato con listelli di presa, cavalletto alto controventato, ganci per agganciarlo al carro."""
    mb = MB()
    TL_BEAM, TL_DECK = '#7E5638', '#A27448'
    a, b = Vector((-L/2-.010, 0, .055)), Vector((L/2, 0, h+.020))
    d = (b-a).normalized()
    up = Vector((-d.z, 0, d.x))
    LL = (b-a).length
    for s in (-1, 1):
        y = Vector((0, s*(w/2-.002), 0))
        tl_beam(mb, R, a+y, b+y, .068, .122, TL_BEAM, up=up, bev=.012, wear=.006, split=.14, seg=8)
        # zoccolo di ferro dove la trave tocca terra e ganci in cima
        q = a+y+d*.045
        tl_block(mb, q, (.036, .076, .130), F_IRON, Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'), .003)
        e = b+y
        tl_block(mb, e-d*.055, (.040, .076, .130), F_IRON, Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'), .003)
        f_tube(mb, [e-d*.10+up*.062, e-d*.02+up*.067, e+d*.022+up*.050, e+d*.024+up*.010], .009, .007, F_IRON, n=6, k=3)
        for k in (.03, .08):
            f_nail(mb, e-d*k+up*.064+Vector((0, .018, 0)), up, .007)
        # gamba e saetta
        x = L/2-.085
        zt = lerp(a.z, b.z, (x-a.x)/(b.x-a.x))
        f_board(mb, R, (x, s*(w/2-.084), (zt+.01)/2), (.082, .088, zt+.01), 2, TL_BEAM, bev=.010, wear=.009, split=.08)
        tl_beam(mb, R, (x-.02, s*(w/2-.084), .150), (x-.400, s*(w/2-.084), lerp(a.z, b.z, (x-.400-a.x)/(b.x-a.x))-.03), .040, .050, TL_BEAM, bev=.006)
        tl_lathe(mb, (x, s*(w/2+.030), zt-.012), (0, s, 0), [(.013, 0, .8), (.013, .009, 1.), (0, .012, .9)], TL_WORN, n=8)
    x = L/2-.085
    f_board(mb, R, (x, 0, .150), (.050, w-.22, .062), 1, TL_BEAM, bev=.007)
    tl_beam(mb, R, (x+.030, -w/2+.095, .200), (x+.030, w/2-.095, .500), .046, .022, TL_BEAM, up=(1, 0, 0), bev=.004)
    # traversi sotto il tavolato, tavole lunghe con il solco delle botti, listelli inchiodati
    for q in (.10, .50, .88):
        p = a.lerp(b, q)-up*.028
        tl_beam(mb, R, p-Vector((0, w/2-.03, 0)), p+Vector((0, w/2-.03, 0)), .060, .040, TL_BEAM, up=up)
    wi = (w-.080)/4
    for i in range(4):
        y = -w/2+.040+wi*(i+.5)
        o = Vector((0, y, 0))+up*.004
        tl_beam(mb, R, a+o+d*R.uniform(.0, .012), b+o-d*R.uniform(.0, .012), wi-.005, .024, TL_DECK, up=up, bev=.004, wear=.006, split=R.uniform(0, .16), seg=8, tone=(1.04 if i in (1, 2) else .88)*R.uniform(.96, 1.02))
    for i in range(7):
        p = a+d*LL*(i+.62)/7.2+up*.025
        if (p-b).length < .07:
            continue
        tl_beam(mb, R, p-Vector((0, w/2-.044, 0)), p+Vector((0, w/2-.044, 0)), .040, .020, F_HONEY, up=up, bev=.006, wear=.010, seg=6)
        for y in (-.21, -.07, .07, .21):
            f_nail(mb, p+Vector((0, y+R.uniform(-.008, .008), 0))+up*.0096, up, .006)
    return mb


# ---------- carretto a mano
def x_handcart(R):
    """Carretto a stanghe: cassone di assi con ritti ferrati, assale di legno e ferro, due ruote cerchiate, puntelli per stare in piano."""
    mb = MB()
    col = '#8E6040'
    w, L, za, r = .620, .950, .256, .256
    ys = w/2-.062
    # stanghe intere, dal fondo del cassone alle impugnature consumate
    for s in (-1, 1):
        tl_beam(mb, R, (-.900, s*ys, .316), (.478, s*ys, .316), .058, .060, F_HONEY, bev=.008, wear=.007, seg=4)
        tl_lathe(mb, (-.905, s*ys, .316), (-1, 0, .03), [(.030, 0, .8), (.026, .035, .95), (.0195, .075, 1.05), (.0195, .200, 1.12), (.023, .235, 1.05), (.024, .255, 1.), (.016, .268, .95), (0, .270, .9)], F_HONEY, n=10)
        # puntello con piede e saetta
        x = -.345
        f_board(mb, R, (x, s*ys, .145), (.046, .046, .290), 2, F_HONEY, bev=.007, wear=.006)
        f_board(mb, R, (x, s*ys, .012), (.085, .058, .024), 0, F_WALN, bev=.005)
        tl_beam(mb, R, (x+.012, s*ys, .110), (x+.185, s*ys, .292), .026, .030, F_HONEY, bev=.004)
        f_nail(mb, (x, s*(ys+.0235), .265), (0, s, 0), .008)
    f_pole(mb, R, (-.345, -ys, .135), (-.345, ys, .135), .014, .014, F_HONEY, n=7, knots=0)
    f_board(mb, R, (-.745, 0, .316), (.042, 2*ys-.05, .034), 1, F_HONEY, bev=.006, wear=.006)
    # assale: trave di legno sotto le stanghe, perno di ferro, staffe, coppiglie
    xa = .220
    f_board(mb, R, (xa, 0, za), (.072, .640, .060), 1, F_WALN, bev=.008)
    for s in (-1, 1):
        tl_lathe(mb, (xa, s*.315, za), (0, s, 0), [(.015, 0, .8), (.015, .117, 1.), (.012, .121, 1.), (0, .121, .9)], F_IRON, IRON, 10)
        tl_wheel(mb, R, (xa, s*.372, za), r, .036, .046, 10, F_HONEY, (.046, .094), True, .0125)
        tl_lathe(mb, (xa, s*.420, za), (0, s, 0), [(.015, 0, .7), (.025, 0, 1.), (.025, .004, 1.), (.015, .004, .8)], F_IRON, IRON, 10)
        f_tube(mb, [(xa-.004, s*.428, za-.028), (xa, s*.428, za+.022), (xa+.010, s*.428, za+.031)], .0038, col=F_IRON, n=5, k=2)
        # staffa che stringe assale e stanga
        for k in (-1, 1):
            tl_block(mb, (xa, s*ys+k*.0315, .284), (.028, .005, .118), F_IRON, None, .001, long=2)
    # fondo a tavole
    zb = .346
    for i in range(5):
        y = -w/2+w*(i+.5)/5
        f_board(mb, R, (0, y, zb+.012), (L, w/5-.005, .024), 0, col, bev=.004, wear=.006, seg=2, tone=R.uniform(.84, 1.04))
    # sponde: due corsi di assi fra ritti che scendono fino alle stanghe
    z0 = zb+.024
    hb = .0865
    for s in (-1, 1):
        for k in range(2):
            f_board(mb, R, (0, s*(w/2-.011), z0+hb*(k+.5)), (L, .022, hb-.0015), 0, col, bev=.005, seg=4, wear=.009 if k else .004, split=.10 if k else 0, tone=R.uniform(.86, 1.02))
            f_board(mb, R, (s*(L/2-.011), 0, z0+hb*(k+.5)), (.022, w-.046, hb-.0015), 1, col, bev=.005, seg=3, wear=.008 if k else .004, tone=R.uniform(.84, 1.))
        for x in (-.30, .02, .36):
            f_board(mb, R, (x, s*(w/2+.011), .432), (.044, .022, .216), 2, F_HONEY, bev=.005, wear=.005, seg=1)
            for k in range(2):
                f_nail(mb, (x, s*(w/2+.0215), z0+hb*(k+.5)), (0, s, 0), .007)
        for y in (-.16, .16):
            f_board(mb, R, (s*(L/2+.010), y, .436), (.020, .044, .208), 2, F_HONEY, bev=.005, wear=.005, seg=1)
            for k in range(2):
                f_nail(mb, (s*(L/2+.0195), y, z0+hb*(k+.5)), (s, 0, 0), .0065)
        for q in (-1, 1):                                                                             # cantonali di ferro negli angoli
            z, cx, cy = z0+hb*1.42, s*L/2, q*w/2
            strip = [[(cx-s*.070, cy+q*o, z_), (cx+s*o, cy+q*o, z_), (cx+s*o, cy-q*.065, z_)] for o, z_ in ((.0035, z-.014), (.0035, z+.014), (-.002, z+.0145))]
            with tint(mb, F_IRON):
                f_grid(mb, strip, IRON, [[(.1+.2*i, .2+.1*k) for i in range(3)] for k in range(3)], [[.9]*3, [1.]*3, [1.15]*3], smooth=False, flip=s*q > 0)
            f_nail(mb, (cx-s*.050, cy+q*.003, z), (0, q, 0), .0055)
            f_nail(mb, (cx+s*.003, cy-q*.045, z), (s, 0, 0), .0055)
    # quello che resta di una giornata: rotolo di corda e sacco piegato
    pts = []
    for i in range(53):
        a, k = 6.2832*4*i/52, abs(((i/52*2+.5) % 2)-1)                                                 # spire che entrano e escono, un giro sopra l'altro
        r_ = lerp(.058, .112, k)
        pts.append(Vector((-.265+r_*1.12*math.cos(a), .120+r_*math.sin(a), z0+.011+.013*(i > 26)*min(1, (i-26)/6)+.0025*math.sin(a*2.3))))
    f_tube(mb, pts, .0110, col=F_ROPE, n=4, k=1, reg=PLASTER, shade=lambda t: .80+.24*abs((t*52) % 2-1))
    with put(mb, .215, -.085, z0, 14):
        for j, (sx, sy, dx) in enumerate(((.30, .215, 0), (.275, .20, .006))):
            soft(mb, (dx, 0, .024*j-.001), (sx, sy, .032), ('#C9AE80', '#BFA272', '#CDB487')[j], 5., .05, 14, 4)
    return mb


# ---------- banco del carradore
def x_wheel_stand(R):
    """Banchetto del carradore: la ruota gira su un perno fra due ritti, il bordo passa in una fessura del piano; pennello e colore accanto."""
    mb = MB()
    c = '#7E5638'
    w, d, h, top = .75, .60, .62, .046
    yw, zc, r = .120, 1.062, .490
    # piano: due assi davanti, una dietro, fessura in mezzo per il bordo della ruota
    for y0, y1 in ((-.300, -.120), (-.115, .066), (.174, .300)):
        f_board(mb, R, (R.uniform(-.006, .006), (y0+y1)/2, h-top/2), (w, y1-y0, top), 0, c, bev=.009, wear=.010, split=.10)
    for s in (-1, 1):
        f_board(mb, R, (s*.300, 0, h-top-.040), (.046, .520, .078), 1, c, bev=.007)
        for q in (-1, 1):
            f_pole(mb, R, (s*.345, q*.268, 0), (s*.292, q*.205, h-top-.010), .042, .037, c, n=9, knots=1)
        f_pole(mb, R, (s*.325, -.245, .170), (s*.325, .245, .170), .017, .017, c, n=7, knots=0)
    for q in (-1, 1):
        f_board(mb, R, (0, q*.236, h-top-.036), (.560, .034, .070), 0, c, bev=.006)
    f_pole(mb, R, (-.325, 0, .170), (.325, 0, .170), .017, .017, c, n=7, knots=0)
    # ritti con la forcella dove riposa il perno
    for s in (-1, 1):
        y = yw+s*.090
        H = zc-h
        f_board(mb, R, (0, y, h+(H-.018)/2-.02), (.078, .044, H+.022), 2, F_HONEY, bev=.007, wear=.006)
        for k in (-1, 1):
            f_board(mb, R, (k*.0275, y, zc+.008), (.023, .044, .070), 2, F_HONEY, bev=.004, seg=1)
            tl_beam(mb, R, (k*.150, y, h-.004), (k*.030, y, h+.190), .034, .026, F_HONEY, bev=.005)
        f_nail(mb, (0, y+s*.022, h+.06), (0, s, 0), .008)
    tl_lathe(mb, (0, yw-.128, zc), (0, 1, 0), [(0, 0, .8), (.013, 0, 1.), (.013, .250, 1.), (0, .250, .8)], F_IRON, IRON, 10)
    tl_wheel(mb, R, (0, yw, zc), r, .074, .072, 10, TL_RED, (.060, .122), True, .0165)
    # sul piano: vasetto del colore con pennello, mazzuolo, due razze di ricambio e trucioli
    px, py = -.240, -.165
    tl_lathe(mb, (px, py, h), (0, 0, 1), [(.036, 0, .7), (.044, .010, .95), (.047, .045, 1.), (.040, .070, .95), (.045, .080, 1.05), (.040, .080, 1.), (.036, .066, .6)], CLAY, PLASTER, 14)
    f_l = 12
    with tint(mb, '#C0402C'):
        mb.add([(px+.0365*math.cos(6.2832*i/f_l), py+.0365*math.sin(6.2832*i/f_l), h+.066) for i in range(f_l)], [tuple(range(f_l))], [uv(PLASTER, .4, .4)]*f_l, [.9]*f_l, smooth=False)
        for a, q in ((-1.7, .040), (-1.2, .026)):
            f_tube(mb, [(px+.044*math.cos(a), py+.044*math.sin(a), h+.081), (px+.049*math.cos(a), py+.049*math.sin(a), h+.060), (px+.050*math.cos(a), py+.050*math.sin(a), h+.082-q)], .0045, .0055, None, n=5, k=2, reg=PLASTER)
    f_tube(mb, [(px+.012, py+.006, h+.060), (px+.040, py+.022, h+.105), (px+.095, py+.050, h+.200)], .0062, .0045, F_PALE, n=6, k=2)
    with put(mb, .235, -.170, h+.001, 62):
        tl_hammer(mb, R, .27, .92)
    for i in range(2):
        tl_lathe(mb, (-.150+.02*i, -.075+.050*i, h+.0165), (1, .06-.10*i, 0), [(0, 0, .8), (.012, 0, .9), (.0165, .04, 1.), (.0125, .19, 1.), (.0105, .28, .95), (0, .28, .8)], F_PALE, n=8)
    return mb


FINE.update({"spinning_wheel": x_spinning_wheel, "grindstone": x_grindstone, "spades": x_spades, "lumber_rack": x_lumber_rack,
             "anvil": x_anvil, "barrel_ramp": x_barrel_ramp, "handcart": x_handcart, "wheel_stand": x_wheel_stand})
