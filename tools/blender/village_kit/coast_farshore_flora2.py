# ---------- riva ovest dei Narrows, tavola flora (narrows-dettagli-4): aiuola di erbe, limone in vaso, muretto con bouganville, trave con edera, rosmarino.
# Quota 0 = suolo, fronte verso -Y, metri. Fogliame nella terza superficie (doppia faccia, colori dei vertici).
F2_HERB = ('#3F7F2A', '#57962F', '#6FAA38', '#35702C')
F2_LEMON_LEAF = ('#2E6A24', '#3F7E2A', '#569432', '#6DA636')
F2_IVY = ('#3F7A2A', '#569134', '#6FA83C', '#336624', '#82B444')
F2_BLEAF = ('#35682A', '#4A8030', '#619638')
F2_BRACT = ('#CC1C6C', '#E23084', '#B01460', '#EE4E9A')
F2_NEEDLE = ('#3E6650', '#527C60', '#6A9274', '#365A48', '#7FA588')
F2_SOIL, F2_WOOD, F2_OLD, F2_DARKW, F2_TAG, F2_POT, F2_CORAL = '#5E3C28', '#8A6A4A', '#77624C', '#5C4A3C', '#FFEBBE', '#B85C3A', '#F2A6BC'
F2_PEB = ('#8E8A84', '#A39A8C', '#7C7A76', '#B5A992')


def f2_tri(mb, pts, col, k):
    """Faccia a foglia: colore dei vertici con una sfumatura per punta, doppia faccia nel gioco."""
    o = getattr(mb, 't', None); mb.t = None; c = hx(col, sat=.95)
    mb.add(pts, [(0, i, i+1) for i in range(1, len(pts)-1)], [uv(PLASTER, .5, .5)]*len(pts), [tuple(q*k[i] for q in c) for i in range(len(pts))], mat=2, smooth=False); mb.t = o


def f2_stem(mb, a, b, r, col):
    """Rametto a tre facce nella superficie delle foglie: due facce, senza fodere aggiunte."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s = d.cross(Vector((0, 1, 0))); s = s.normalized() if s.length > .05 else Vector((1, 0, 0)); t = d.cross(s)
    V = [p+(s*math.cos(q*2.094)+t*math.sin(q*2.094))*r for p in (a, b) for q in range(3)]
    for q in range(3): f2_tri(mb, [V[q], V[(q+1) % 3], V[3+(q+1) % 3], V[3+q]], col, (.8, 1., 1.1, .9))


def f2_frame(R, d, up=(0, 0, 1)):
    d = Vector(d).normalized(); s = d.cross(Vector(up)); s = s.normalized() if s.length > .05 else Vector((1, 0, 0))
    return d, s, s.cross(d)


def f2_leaf(mb, R, p, d, L, w, col, up=(0, 0, 1)):
    """Foglia a punta piegata sulla costa: quattro triangoli."""
    d, s, n = f2_frame(R, d, up); e = R.uniform(.88, 1.15); p = Vector(p)
    mid, tip = p+d*L*.5-n*L*.07, p+d*L+n*L*R.uniform(-.12, .06)
    for sg in (-1, 1): f2_tri(mb, [p, p+d*L*.45+s*sg*w*.5+n*L*.03, tip, mid], col, (.7*e, (1.08 if sg > 0 else .9)*e, 1.15*e, .85*e))


def f2_ground(mb, R, x0, x1, y0, y1, k, tuft=5, keep=None):
    """Sassolini e ciuffi secchi al piede, come le zollette della tavola."""
    def spot():
        for _ in range(20):
            x, y = R.uniform(x0, x1), R.uniform(y0, y1)
            if not keep or not (abs(x) < keep[0] and abs(y) < keep[1]): return x, y
        return x1, y0
    for _ in range(L3(k, k//2, 3)):
        x, y = spot(); s = R.uniform(.04, .11)
        with tint(mb, R.choice(F2_PEB)): boulder(mb, R, (x, y, -s*.25), (s*1.4, s*1.1, s*.6), .14)
    tufts(mb, R, [spot() for _ in range(tuft)], .65)


# ----- aiuola di erbe
def f2_herbbed(R):
    """Cassone di assi 1,7 x 1,35, quattro paletti legati, terra smossa, quattro filari di erbe diverse e cinque cartellini."""
    mb = MB(); X, Y, H = .85, .675, .30; rg = random.Random(R.randrange(1 << 30))
    for z, h in ((.075, .15), (.225, .13)):
        with tint(mb, rg.choice((F2_DARKW, F2_OLD))):
            for y in (-Y, Y): plank(mb, R, (0, y, z), (2*X+.06, .07, h))
        with tint(mb, rg.choice((F2_DARKW, F2_OLD))):
            for x in (-X, X): plank(mb, R, (x, 0, z), (.07, 2*Y-.04, h), long=1)
    for x in (-X-.05, X+.05):
        for y in (-Y-.02, Y+.02):
            top = .72+rg.uniform(-.05, .09)
            with tint(mb, F2_WOOD): log(mb, R, (x, y, -.08), (x+rg.uniform(-.02, .02), y+rg.uniform(-.02, .02), top), .048, .042, wob=.12, seg=3)
            wrap(mb, x, y, top-.17, .055, 3)
    soil = lambda u, v: Vector((lerp(-X+.03, X-.03, u), lerp(-Y+.03, Y-.03, v), H-.075+.045*n3((u*9, v*9, 1), 1.)+.035*abs(math.sin(v*math.pi*4))))
    with tint(mb, F2_SOIL): sheet(mb, soil, L3(18, 10, 3), L3(16, 10, 3), PLASTER, lambda u, v: .8+.3*n3((u*14, v*14, 3), 1.))
    for _ in range(L3(36, 16, 0)):                                                                 # zolle
        x, y = rg.uniform(-X+.08, X-.08), rg.uniform(-Y+.08, Y-.08); s = rg.uniform(.022, .045)
        with tint(mb, rg.choice((F2_SOIL, '#724A30', '#4A2E20'))): lathe(mb, [(s, 0, .7), (s*.7, s*.6, 1.), (0, s*.8, 1.1)], PLASTER, (x, y, H-.07), n=5)
    rows = (-.45, -.15, .16, .45)
    for row, y in enumerate(rows):
        col = F2_HERB[row]; k = (6, 7, 5, 6)[row]
        for i in range(k):
            x = lerp(-X+.16, X-.16, (i+.5)/k)+rg.uniform(-.03, .03); c = Vector((x, y+rg.uniform(-.03, .03), H-.05))
            if row in (0, 2):                                                                      # rosette a foglia larga
                m = L3(11, 6, 3)
                for j in range(m):
                    a = j*2.4+rg.uniform(-.3, .3); up = .35+.9*j/m
                    leaf(mb, c, Vector((math.cos(a), math.sin(a), up)), rg.uniform(.14, .22)*(1 if row == 0 else .85), rg.uniform(.055, .08)*L3(1, 1.3, 2), hx(col, sat=.95), rg.uniform(.9, 1.15), .25, .4)
            else:                                                                                  # gambi con foglioline (basilico, prezzemolo, timo)
                for j in range(L3(5, 3, 2)):
                    tip = c+Vector((rg.uniform(-.09, .09), rg.uniform(-.08, .08), rg.uniform(.15, .30)*(1.15 if row == 3 else 1)))
                    if C.lod == 0: f2_tri(mb, [c+Vector((-.006, 0, 0)), c+Vector((.006, 0, 0)), tip], col, (.6, .6, .9))
                    for q in range(L3(6, 3, 2)):
                        p = c.lerp(tip, .35+.65*q/L3(5, 2, 1)); a = q*2.5+j
                        f2_leaf(mb, R, p, (math.cos(a), math.sin(a), .25), rg.uniform(.065, .095)*L3(1, 1.4, 2), (.052 if row == 1 else .036)*L3(1, 1.6, 2.5), col)
    for x, y, z in ((-.62, -.29, .0), (-.18, .02, .03), (.05, .58, .06), (.55, .30, .04), (.60, -.32, .0)):   # cartellini senza scritte
        t = H+.21+z; lean = rg.uniform(-.03, .03)
        with tint(mb, F2_OLD): log(mb, R, (x, y, H-.09), (x+lean, y, t), .012, .011, wob=.05, seg=1)
        with put(mb, x+lean, y-.012, t+.02, rg.uniform(-14, 14), 0, rg.uniform(-7, 7)), tint(mb, F2_TAG): plank(mb, R, (0, 0, 0), (.14, .022, .10), bev=.008)
    f2_ground(mb, R, -X-.28, X+.28, -Y-.28, Y+.22, 26, 9, keep=(X+.08, Y+.08))
    return mb, [((-X-.04, -Y-.04, 0), (X+.04, Y+.04, H))]


# ----- limone in vaso di coccio
def f2_lemonpot(R):
    """Vaso di coccio con orlo, tronco contorto, chioma fitta a ciuffi, limoni e qualche zagara. Alto circa 1,7."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); n = L3(22, 12, 8)
    with tint(mb, F2_POT):
        lathe(mb, [(.01, 0, .5), (.23, .0, .6), (.25, .04, .8), (.33, .46, 1.), (.345, .50, .85), (.39, .505, 1.1), (.405, .55, 1.15), (.395, .61, 1.05), (.345, .615, .9), (.32, .55, .5)], PLASTER, n=n, wob=.015)
    with tint(mb, '#9E4A30'): lathe(mb, [(.262, .09, .9), (.276, .105, 1.05), (.270, .125, .9)], PLASTER, n=n)
    with tint(mb, F2_SOIL): lathe(mb, [(.33, .555, .8), (.2, .575, 1.), (0, .59, 1.1)], PLASTER, n=n, wob=.05)
    for _ in range(L3(18, 6, 0)):
        a, d = rg.uniform(0, 6.28), rg.random()**.5*.28
        with tint(mb, '#6E4830'): lathe(mb, [(.03, 0, .7), (.018, .025, 1.), (0, .032, 1.1)], PLASTER, (math.cos(a)*d, math.sin(a)*d, .565), n=5)
    trunk = [Vector(p) for p in ((0, 0, .54), (-.07, 0, .72), (.04, .02, .86), (.01, 0, 1.0), (.03, 0, 1.12))]
    heads = [(-.40, -.02, 1.12, .27), (.41, .02, 1.14, .27), (-.25, -.08, 1.42, .30), (.24, -.06, 1.45, .30), (0, .12, 1.30, .34), (.02, -.03, 1.66, .26), (-.02, -.20, 1.20, .22), (.16, .22, 1.50, .24)]
    with tint(mb, '#7A5A3E'):
        for i, (a, b) in enumerate(zip(trunk, trunk[1:])): log(mb, R, a, b, .058-.008*i, .050-.008*i, wob=.2, seg=2)
        for x, y, z, r in heads:
            a = trunk[3] if z > 1.2 else trunk[2]; e = Vector((x, y, z)); m = a.lerp(e, .5)+Vector((0, 0, .05))
            log(mb, R, a, m, .024, .017, wob=.2, seg=2); log(mb, R, m, e, .017, .008, wob=.2, seg=2)
    for x, y, z, r in heads:
        c = Vector((x, y, z))
        for i in range(L3(int(r*330), int(r*130), int(r*45))):
            d = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, .9))).normalized(); p = c+d*r*rg.uniform(.45, .95)
            f2_leaf(mb, R, p, d*.55+Vector((rg.uniform(-.7, .7), rg.uniform(-.7, .7), rg.uniform(-.5, .5))), rg.uniform(.10, .15)*L3(1, 1.45, 2.3), rg.uniform(.055, .075)*L3(1, 1.5, 2.6), F2_LEMON_LEAF[min(3, max(0, int((d.z+1)*1.6+rg.uniform(0, .9))))])
    fruit = [(-.50, -.24, 1.02), (-.30, -.32, .98), (-.33, -.34, 1.38), (.22, -.36, 1.56), (.34, -.30, 1.34), (.48, -.22, 1.02), (-.05, -.30, 1.22), (.42, .24, 1.3), (-.46, .18, 1.22), (.05, .36, 1.45)]
    for x, y, z in fruit:
        with put(mb, x, y, z, rg.uniform(0, 360), rg.uniform(-18, 18), rg.uniform(-18, 18)), tint(mb, rg.choice(('#F2D21C', '#F7DE30', '#E8C010'))):
            lathe(mb, [(.008, -.092, .7), (.03, -.072, .85), (.056, -.035, .95), (.063, .008, 1.1), (.05, .05, 1.15), (.022, .075, 1.1), (.009, .094, .9)], PLASTER, n=L3(10, 7, 5))
    for _ in range(L3(22, 8, 0)):                                                                  # zagare
        x, y, z, r = heads[rg.randrange(len(heads))]; a = rg.uniform(3.5, 5.9); p = Vector((x+math.cos(a)*r*.95, y+math.sin(a)*r*.95, z+rg.uniform(-.1, .2)))
        for q in range(5):
            b = q*1.256; f2_tri(mb, [p, p+Vector((math.cos(b-.4)*.02, -.008, math.sin(b-.4)*.02)), p+Vector((math.cos(b)*.036, -.012, math.sin(b)*.036)), p+Vector((math.cos(b+.4)*.02, -.008, math.sin(b+.4)*.02))], '#F4F0DC', (.9, 1.1, 1.2, 1.1))
    f2_ground(mb, R, -.65, .65, -.62, .5, 18, 9, keep=(.34, .34))
    return mb, [((-.38, -.38, 0), (.38, .38, .62))]


# ----- muretto intonacato con bouganville
def f2_bract(mb, R, p, n, s, col):
    """Brattea di bouganville: tre petali a cuore attorno a un punto chiaro."""
    n = Vector(n).normalized(); a0 = R.uniform(0, 6.28); d, sx, u = f2_frame(R, n); p = Vector(p)
    for q in range(3):
        a = a0+q*2.094; v = sx*math.cos(a)+u*math.sin(a); t = sx*math.cos(a+1.57)+u*math.sin(a+1.57)
        f2_tri(mb, [p, p+v*s*.55+t*s*.42+n*s*.3, p+v*s+n*s*.18, p+v*s*.55-t*s*.42+n*s*.3], col, (.8, 1.05, 1.2, .95))


def f2_bougain(R):
    """Tratto di muro 1,5 x 2,2: zoccolo di pietra, intonaco corallo scrostato, travi di legno; il tralcio sale a destra e ricade dalla cima."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); W, D, B, H = 1.5, .32, .46, 2.15; x0, x1, y0, y1 = -W/2, W/2, -D/2, D/2
    for fx, fy, rz, w in face_sides(x0-.05, x1+.05, y0-.05, y1+.05):
        with put(mb, fx, fy, 0, rz): quad(mb, [(0, .04, 0), (w, .04, 0), (w, .04, B), (0, .04, B)], DARK, 1.3); stone_field(mb, R, 0, w, 0, B, .06, row=(.14, .24), wd=(.2, .48) if w > .6 else (.18, .42))
    for fx, fy, rz, w in face_sides(x0, x1, y0, y1):
        with put(mb, fx, fy, 0, rz), tint(mb, F2_CORAL): plaster_wall(mb, R, w, H-B, B, .9)
    with tint(mb, '#C9B7A0'): quad(mb, [(x0-.05, y0-.05, B), (x1+.05, y0-.05, B), (x1+.05, y1+.05, B), (x0-.05, y1+.05, B)], PLASTER, 1.)
    with tint(mb, F2_WOOD):
        for y in (y0-.04, y1+.04): plank(mb, R, (0, y, B+.07), (W+.10, .07, .12))
        plank(mb, R, (0, 0, H+.07), (W+.30, D+.16, .14), bev=.022)                                  # architrave in cima
        plank(mb, R, (x1-.02, y0-.03, (B+H)/2), (.14, .11, H-B), long=2, bev=.018); plank(mb, R, (x1-.02, y1+.03, (B+H)/2), (.14, .11, H-B), long=2, bev=.018)
        plank(mb, R, (x0+.07, y0-.02, H-.17), (.15, .10, .34), long=2, bev=.02)
    with tint(mb, F2_DARKW):
        log(mb, R, (x0+.10, y0-.06, H-.46), (x0+.46, y0-.06, H-.01), .042, wob=.06, seg=2)
        for x in (x0+.07, x1-.02): log_iron(mb, R, (x, y0-.105, H+.07), (x, y0-.13, H+.07))
    # tralci: due fusti attorcigliati dal piede destro, poi rami sulla cima e giu' sul fronte
    main = [Vector(p) for p in ((.56, y0-.20, -.05), (.44, y0-.14, .40), (.54, y0-.11, .80), (.34, y0-.10, 1.20), (.42, y0-.11, 1.60), (.24, y0-.13, 1.95), (.14, y0-.17, 2.24))]
    with tint(mb, '#6E4A34'):
        for k in (0, 1):
            P_ = [p+Vector((.05*math.sin(i*2.3+k*3.1), -.018*k, 0)) for i, p in enumerate(main)]
            for i, (a, b) in enumerate(zip(P_, P_[1:])): log(mb, R, a, b, .045-.005*i-.012*k, .040-.005*i-.012*k, wob=.18, seg=2)
    sprays = [[main[6], Vector((-.20, y0-.14, 2.32)), Vector((-.55, y0-.17, 2.24)), Vector((-.90, y0-.15, 1.90)), Vector((-.96, y0-.13, 1.62))],
              [main[6], Vector((.42, y0-.12, 2.36)), Vector((.76, y0-.14, 2.28)), Vector((.98, y0-.10, 2.12))],
              [main[6], Vector((.30, y1-.05, 2.36)), Vector((.05, y1+.14, 2.05))],
              [main[5], Vector((.55, y0-.16, 1.90)), Vector((.72, y0-.15, 1.52)), Vector((.66, y0-.14, 1.22))],
              [main[5], Vector((.02, y0-.14, 1.84)), Vector((.02, y0-.12, 1.45))],
              [main[3], Vector((.56, y0-.17, 1.02)), Vector((.50, y0-.18, .62))],
              [main[2], Vector((.74, y0-.15, .62)), Vector((.66, y0-.17, .30))]]
    dens = (1.1, 1.1, .8, 1.0, .9, .55, .45)
    for sp, k in zip(sprays, dens):
        for a, b in zip(sp, sp[1:]):
            f2_stem(mb, a, b, .011, '#5E4230')
            L = (b-a).length
            for _ in range(int(L*k*L3(142, 64, 24))):
                p = a.lerp(b, rg.random())+Vector((rg.gauss(0, .075), rg.gauss(0, .045), rg.gauss(0, .065)))
                out = Vector((rg.uniform(-.6, .6), -1 if p.y < 0 else 1, rg.uniform(-.3, .8)))
                if rg.random() < .66: f2_bract(mb, R, p, out, rg.uniform(.038, .056)*L3(1, 1.45, 2.3), rg.choice(F2_BRACT))
                else: f2_leaf(mb, R, p, (rg.uniform(-1, 1), rg.uniform(-.6, .2) if p.y < 0 else rg.uniform(-.2, .6), rg.uniform(-.9, .3)), rg.uniform(.08, .12)*L3(1, 1.4, 2.2), rg.uniform(.05, .065)*L3(1, 1.5, 2.6), rg.choice(F2_BLEAF), (0, -1, .3))
    f2_ground(mb, R, x0-.3, x1+.35, y0-.42, y1+.2, 24, 11, keep=(W/2+.08, D/2+.08))
    for x, y in ((-.62, -.3), (.30, -.32)):
        for j in range(L3(12, 6, 3)): f2_leaf(mb, R, (x, y, 0), (math.cos(j*2.4)*.6, math.sin(j*2.4)*.6, rg.uniform(.5, 1.4)), rg.uniform(.10, .22), .045, rg.choice(F2_BLEAF))
    return mb, [((x0-.08, y0-.08, 0), (x1+.08, y1+.08, H+.14))]


# ----- trave con edera che ricade
def f2_ivyleaf(mb, R, p, n, s, col):
    """Foglia d'edera a cinque punte che pende: n verso fuori."""
    n = Vector(n).normalized(); d = Vector((R.uniform(-.55, .55), 0, -1)); d = (d-n*d.dot(n)).normalized(); t = n.cross(d).normalized(); p = Vector(p)
    P_ = lambda x, z: p+t*x*s+d*z*s+n*s*(.18*z-.22*abs(x))
    ring = [P_(*q) for q in (((0, 0), (.52, .02), (.34, .40), (.44, .62), (0, 1.02), (-.44, .62), (-.34, .40), (-.52, .02)) if C.lod == 0 else ((0, 0), (.5, .35), (0, 1.), (-.5, .35)))]
    c = P_(0, .34)+n*s*.1; e = R.uniform(.85, 1.15)
    for i, a in enumerate(ring): f2_tri(mb, [c, a, ring[(i+1) % len(ring)]], col, (1.12*e, (1.0 if i % 2 else .8)*e, (.82 if i % 2 else 1.02)*e))


def f2_ivybeam(R):
    """Trave vecchia a 2,3 m su un montante a sinistra (con saetta); l'edera scavalca la trave e ricade a tralci fino a terra."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); Z = 2.32
    with tint(mb, F2_DARKW):
        plank(mb, R, (.02, 0, Z), (1.86, .20, .22), bev=.025)
        plank(mb, R, (-.78, 0, (Z-.10)/2), (.17, .17, Z-.10+.04), long=2, bev=.025)
        log(mb, R, (-.74, 0, Z-.55), (-.36, 0, Z-.08), .05, wob=.08, seg=2)
    for x in (-.82, -.72, .80):
        for z in (Z-.04, Z+.05): log_iron(mb, R, (x, -.10, z), (x, -.125, z))
    for i in range(L3(28, 22, 14)):                                                                # tralci: lunghi al centro, corti ai lati
        x = rg.uniform(-.55, .55); mid = max(0, 1-abs(x+.05)/.6); end = Z-rg.uniform(.35, 1.0)-rg.random()**1.3*1.55*mid
        if i < 9: end = rg.uniform(.02, .3); x = rg.uniform(-.28, .24)
        front = -1 if rg.random() < .82 else 1; yb = front*rg.uniform(.13, .24)
        P_ = [Vector((x*.7, 0, Z+.14)), Vector((x, yb, Z+.02))]; z = Z+.02; a = x
        while z > max(.03, end):
            z -= .19; a += rg.gauss(0, .05); P_.append(Vector((a, yb+rg.gauss(0, .035), max(.02, z))))
        for q, (a_, b_) in enumerate(zip(P_, P_[1:])):
            if C.lod < 2: f2_stem(mb, a_, b_, .006, '#5A6A2E')
            top = max(0, min(1, (a_.z-(Z-.7))/.7))
            for _ in range(int(L3(2.1, 1.5, .7)+top*L3(1.8, 1.2, .5)+rg.random())):
                p = a_.lerp(b_, rg.random())+Vector((rg.gauss(0, .055), front*abs(rg.gauss(0, .045)), rg.gauss(0, .03)))
                size = rg.uniform(.085, .135)*(1. if p.z > .5 else .8)*L3(1, 1.4, 2.1)
                f2_ivyleaf(mb, R, p, (rg.gauss(0, .5), front, rg.gauss(.35, .35)), size, rg.choice(F2_IVY))
    for _ in range(L3(115, 65, 25)):                                                               # cuscino sopra la trave
        x = rg.gauss(-.05, .27); p = (max(-.6, min(.62, x)), rg.uniform(-.17, .14), Z+.13+rg.random()*.10)
        f2_ivyleaf(mb, R, p, (rg.gauss(0, .5), rg.uniform(-.9, .2), 1), rg.uniform(.09, .135)*L3(1, 1.4, 2.1), rg.choice(F2_IVY))
    for _ in range(L3(70, 40, 16)):                                                               # strisciante a terra
        a, d = rg.uniform(0, 6.28), rg.random()**.6; p = (math.cos(a)*d*.55, math.sin(a)*d*.36-.12, rg.uniform(.02, .11)*(1.3-d))
        f2_ivyleaf(mb, R, p, (rg.gauss(0, .35), rg.gauss(-.3, .3), 1), rg.uniform(.06, .10)*L3(1, 1.4, 2.1), rg.choice(F2_IVY))
    f2_ground(mb, R, -1.0, .8, -.55, .35, 20, 10)
    return mb, [((-.87, -.09, 0), (-.69, .09, Z))]


# ----- cespo di rosmarino
def f2_rosemary(R):
    """Cespo largo circa 1,3 e alto 1: fusti legnosi dal centro, rametti dritti fitti di aghi grigio-verdi."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); N = L3(70, 48, 28)
    for i in range(N):
        a = i*2.39996+rg.uniform(-.2, .2); q = math.sqrt((i+.5)/N)                                  # q: 0 al centro, 1 sull'orlo
        base = Vector((math.cos(a)*q*.12, math.sin(a)*q*.12, rg.uniform(.02, .18)))
        tip = Vector((math.cos(a)*q*.74*rg.uniform(.8, 1.1), math.sin(a)*q*.62*rg.uniform(.8, 1.1), (1.08-.62*q*q)*rg.uniform(.82, 1.1)))
        mid = base.lerp(tip, .48)+Vector((math.cos(a)*.09*q, math.sin(a)*.09*q, -.06*q))
        f2_stem(mb, base, mid, .012, '#6E5138'); f2_stem(mb, mid, tip, .006, '#6E5138')
        col = rg.choice(F2_NEEDLE); m = L3(38, 18, 7)
        for j in range(m):
            t = .12+.88*(j+rg.random())/m; u = t*2; p = base.lerp(mid, u) if u < 1 else mid.lerp(tip, u-1)
            axis = (tip-mid).normalized() if u >= 1 else (mid-base).normalized(); _, s, n = f2_frame(R, axis); b = j*2.4+rg.uniform(-.4, .4)
            d = (s*math.cos(b)+n*math.sin(b))*.8+axis*.75; L = rg.uniform(.085, .13)*(1-.25*t*t)*L3(1, 1.3, 1.8); w = axis.cross(d).normalized()*.016*L3(1, 1.7, 3.)
            k = .62+.6*t
            f2_tri(mb, [p, p+d.normalized()*L*.6+w, p+d.normalized()*L, p+d.normalized()*L*.6-w], col, (k*.75, k, k*1.2, k*.9))
    with tint(mb, '#5E4430'):
        for i in range(7):
            a = i*.9; log(mb, R, (math.cos(a)*.05, math.sin(a)*.05, -.05), (math.cos(a)*.17, math.sin(a)*.15, .26+rg.uniform(-.05, .08)), .034, .016, wob=.2, seg=2)
    f2_ground(mb, R, -.72, .72, -.62, .55, 26, 12, keep=(.14, .14))
    return mb, []


FARSHORE_flora2 = {"coast_far_herbbed": f2_herbbed, "coast_far_lemonpot": f2_lemonpot, "coast_far_bougain": f2_bougain, "coast_far_ivybeam": f2_ivybeam, "coast_far_rosemary": f2_rosemary}
