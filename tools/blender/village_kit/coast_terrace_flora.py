# ---------- flora delle tre terrazze sopra il porto dei Narrows (tavola narrows-dettagli-4-flora): armeria, rosmarino, bouganville, salicornia, limone, edera
# Stesse convenzioni di coast_terraces.py: quota 0 = piano d'appoggio, fronte verso -Y. Foglie e petali nella terza superficie (doppia faccia, colori dei vertici).
F_SOIL, F_STONE, F_PINK, F_CRAG = '#B08A5E', ('#B3AC9E', '#9C968C', '#C4BBA6'), '#E8917F', ('#8F8B84', '#7D7A76', '#A39D92')


def f_face(mb, pts, col, shade):
    """Poligono piatto di fogliame: `col` gia' convertito con hx, `shade` per vertice."""
    o = getattr(mb, 't', None); mb.t = None
    mb.add(pts, [tuple(range(len(pts)))], [uv(PLASTER, .5, .5)]*len(pts), [tuple(min(1., q*s) for q in col) for s in shade], mat=2, smooth=False)
    mb.t = o


def f_leaf(mb, R, p, d, l, w, col):
    """Foglia a rombo: attacco `p`, direzione `d`, lunga `l` e larga `w`."""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector((R.gauss(0, .5), R.gauss(0, .5), 1))); s = s.normalized() if s.length > .05 else Vector((1, 0, 0))
    k = R.uniform(.82, 1.12); m = p+d*l*.45
    f_face(mb, [p, m+s*w/2, p+d*l, m-s*w/2], col, (.7*k, .95*k, 1.12*k, .82*k))


def f_ivy(mb, R, p, n, q, col):
    """Foglia d'edera a cinque punte (quattro triangoli): attacco `p`, faccia verso `n`, punta in giu'."""
    n = Vector(n).normalized(); t = n.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .05 else Vector((1, 0, 0)); u = t.cross(n)
    a = R.gauss(0, .5); X, Z = t*math.cos(a)+u*math.sin(a), u*math.cos(a)-t*math.sin(a); k = R.uniform(.8, 1.15); p = Vector(p)
    f_face(mb, [p+X*x*q+Z*z*q+n*q*.12*(abs(x)-z*.3) for x, z in ((0, .06), (.55, -.04), (.33, -.5), (0, -1.), (-.33, -.5), (-.55, -.04))], col, [s*k for s in (.65, .9, .82, 1.18, .85, 1.)])


def f_tube(mb, pts, radii, col, n=5, knob=0.):
    """Fusto carnoso lungo `pts`, con le strozzature fra un articolo e l'altro e la punta chiusa."""
    P_, r_ = [Vector(p) for p in pts], list(radii)
    if knob:
        q, rr = [P_[0]], [r_[0]]
        for i in range(len(P_)-1):
            q += [P_[i].lerp(P_[i+1], .5), P_[i+1]]; rr += [r_[i]*(1+knob), r_[i+1]*(1-knob)]
        P_, r_ = q, rr
    vs, cs = [], []
    for i, (p, r) in enumerate(zip(P_, r_)):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
        for k in range(n):
            a = 2*math.pi*k/n; vs.append(p+(s*math.cos(a)+t*math.sin(a))*r); sh = .6+.55*i/(len(P_)-1)+(.08 if k % 2 else -.08); cs.append(tuple(min(1., c*sh) for c in col))
    m = len(vs); vs.append(P_[-1]+(P_[-1]-P_[-2]).normalized()*r_[-1]*1.3); cs.append(tuple(min(1., c*1.25) for c in col))
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(P_)-1) for k in range(n)]+[((len(P_)-1)*n+k, (len(P_)-1)*n+(k+1) % n, m) for k in range(n)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o


def f_bed(mb, R, rx, ry, k=13, grass=7):
    """Il letto della tavola: dischetto di terra chiara, sassi intorno e ciuffi di erba secca."""
    n = L3(18, 11, 7)
    ring = [Vector((math.cos(a)*rx*(1+.12*math.sin(a*5)), math.sin(a)*ry*(1+.12*math.cos(a*4)), .012)) for a in (2*math.pi*i/n for i in range(n))]
    with tint(mb, F_SOIL):
        mb.add(ring+[Vector((0, 0, .06))], [(i, (i+1) % n, n) for i in range(n)], [uv(PLASTER, tri_wave(v.x+.3), tri_wave(v.y*1.3+.4)) for v in ring]+[uv(PLASTER, .4, .4)], [.85]*n+[1.])
    for i in range(L3(k, k*2//3, 4)):
        a = 2*math.pi*i/L3(k, k*2//3, 4)+R.uniform(-.2, .2); s = R.uniform(.08, .17)
        with tint(mb, R.choice(F_STONE)): boulder(mb, R, (math.cos(a)*rx*.86, math.sin(a)*ry*.86, -.02), (s*1.3, s, s*.65), .2)
    for i in range(grass):
        a = 2*math.pi*(i+R.random()*.6)/grass; x, y = math.cos(a)*rx*.95, math.sin(a)*ry*.95
        with tint(mb, '#D9B968'):
            for _ in range(L3(8, 4, 2)): blade(mb, R, (x+R.gauss(0, .03), y+R.gauss(0, .03), 0), R.uniform(.12, .27), L3(.022, .034, .07), R.uniform(.25, .7), R.uniform(0, 6.28), 1, .85)


def f_puff(mb, R, p, r, col):
    """Capolino tondo dell'armeria: un icosaedro schiacciato, chiaro in cima."""
    g = (1+5**.5)/2
    V = [Vector(v).normalized() for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    o = getattr(mb, 't', None); mb.t = None
    vs = [Vector(p)+Vector((v.x, v.y, v.z*.8))*r*R.uniform(.85, 1.18) for v in V]
    mb.add(vs, F, [uv(PLASTER, .5, .5)]*12, [tuple(min(1., c*(.95+.35*v.z)) for c in col) for v in V], mat=2, smooth=False)
    mb.t = o


def terrace_thrift(R):
    """Cuscino di armeria marittima: cupola fitta di foglie sottili, capolini rosa su steli, sassi intorno."""
    mb = MB(); f_bed(mb, R, .74, .66)
    greens = [hx(c) for c in ('#5F8A38', '#7DA044', '#4C7532', '#8FA84E')]
    with tint(mb, '#55762F'): lathe(mb, [(.36, .0, .6), (.34, .12, .75), (.22, .22, .85), (0, .27, .95)], PLASTER, n=L3(14, 9, 7), wob=.18)
    for i in range(L3(1100, 350, 90)):
        a = R.uniform(0, 6.28); q = R.random()**.4; p = Vector((math.cos(a)*q*.5, math.sin(a)*q*.45, .34*(1-q*q)**.5*R.uniform(.2, 1.)+.015))
        d = Vector((math.cos(a)*q*1.1+R.gauss(0, .25), math.sin(a)*q*1.1+R.gauss(0, .25), 1.15-q*.8))
        f_leaf(mb, R, p, d, R.uniform(.09, .18), L3(.022, .04, .09), R.choice(greens))
    stem = hx('#8E9A4A'); pinks = [hx(c) for c in ('#F29BC0', '#E884B0', '#F7B3CE')]
    k = L3(72, 40, 18)
    for i in range(k):
        a = i*2.399; q = ((i+.5)/k)**.5*.98
        base = Vector((math.cos(a)*q*.38, math.sin(a)*q*.34, .2))
        top = Vector((math.cos(a)*q*.62+R.gauss(0, .025), math.sin(a)*q*.56+R.gauss(0, .025), .27+.37*(1-q*q)**.5+R.uniform(-.03, .06)))
        s = (top-base).cross(Vector((0, 0, 1))); s = (s.normalized() if s.length > .01 else Vector((1, 0, 0)))*.006
        f_face(mb, [base-s, base+s, top+s, top-s], stem, (.7, .7, 1., 1.))
        f_puff(mb, R, top, L3(.038, .046, .062), R.choice(pinks))
    tufts_at(mb, R, -.6, .6, .35, .55, 0, L3(3, 2, 1))
    return mb, [((-.55, -.5, -.1), (.55, .5, .3))]


def terrace_rosemary(R):
    """Cespuglio di rosmarino: rami legnosi a ventaglio, aghi verde azzurro, sassi ai piedi."""
    mb = MB(); f_bed(mb, R, .66, .58)
    greens = [hx(c) for c in ('#4F7F66', '#689A7C', '#3F6B52', '#86AE8E')]
    k = L3(52, 30, 16)
    for i in range(k):
        a = i*2.399; q = ((i+.5)/k)**.5
        base = Vector((math.cos(a)*q*.12, math.sin(a)*q*.1, .04))
        tip = Vector((math.cos(a)*q*.66+R.gauss(0, .04), math.sin(a)*q*.55+R.gauss(0, .04), 1.02-q*q*.55+R.uniform(-.08, .1)))
        mid = base.lerp(tip, .5)+Vector((math.cos(a)*.1*q, math.sin(a)*.1*q, -.04))
        P_ = lambda t: base.lerp(mid, t).lerp(mid.lerp(tip, t), t)
        with tint(mb, '#7A5A3E'): twig(mb, base, P_(.55), .022, .009)
        col = R.choice(greens); n = L3(30, 14, 7)
        for j in range(n):
            t = .28+.72*(j+.5)/n; p = P_(t); axis = (P_(min(1, t+.05))-P_(t-.05)).normalized()
            s = axis.orthogonal().normalized(); s = Matrix.Rotation(j*2.4, 3, axis) @ s
            f_leaf(mb, R, p, axis*.85+s*.75, R.uniform(.08, .125)*L3(1, 1.25, 1.7), L3(.02, .038, .07), col)
        f_leaf(mb, R, tip, (tip-mid).normalized(), .1, L3(.022, .035, .06), greens[3])
    tufts_at(mb, R, -.55, .55, .3, .5, 0, L3(3, 2, 1))
    return mb, [((-.4, -.35, -.1), (.4, .35, .7))]


def terrace_bougainvillea(R):
    """Muretto rosa col telaio di legno su zoccolo di pietra, con la bouganville che sale a destra e ricade sul davanti."""
    mb = MB(); X, T, H = .8, .17, 2.05
    for y in (-.1, .1): t_course(mb, R, (-X-.06, y), (X+.06, y), -.2, .22, .22); t_course(mb, R, (-X-.06, y), (X+.06, y), .22, .46, .22, T_PALE)
    for x, y, rz in ((-X, -T, 0), (X, T, 180)):
        with put(mb, x, y, 0, rz), tint(mb, F_PINK): plaster_wall(mb, R, 2*X, H-.44, .44, foot=.85)
    for x, rz in ((X, 90), (-X, -90)):
        with put(mb, x, -T if rz > 0 else T, 0, rz), tint(mb, F_PINK): plaster_wall(mb, R, 2*T, H-.44, .44, foot=.85)
    with tint(mb, '#9A6E45'):
        for x in (-X, X): plank(mb, R, (x, 0, (H+.5)/2), (.15, 2*T+.08, H-.4), long=2, bev=.025)
        plank(mb, R, (0, 0, .5), (2*X+.2, 2*T+.1, .12), bev=.025)
        plank(mb, R, (0, 0, H+.07), (2*X+.34, 2*T+.14, .17), bev=.03)
        for y in (-T-.04, T+.04): log(mb, R, (-X+.04, y, H-.45), (-X+.46, y, H-.02), .045, .045, wob=.05, seg=1)
    # il tronco ritorto, due fusti che salgono a destra
    for k in range(2):
        pts = [Vector((.55+.12*k+.09*math.sin(z*4+k*2.5), -T-.09-.035*k, z)) for z in (0, .35, .75, 1.15, 1.55, 1.9)]+[Vector((.3-.2*k, -T-.06, H+.2))]
        with tint(mb, '#8A6244'):
            for i, (a, b) in enumerate(zip(pts, pts[1:])): log(mb, R, a, b, .065-.007*i, .058-.007*i, wob=.15, seg=2, ends=(0, 0))
    pinks = [hx(c) for c in ('#E0247E', '#C81868', '#F0479A', '#B0105A')]; greens = [hx(c) for c in ('#4F7F34', '#6C9A3E', '#3D6A2C')]
    # masse fiorite: centro, raggi (x, y, z) e quanti grappoli
    masses = (((-.1, -.08, H+.3), (.62, .24, .19), 34), ((.45, -.16, H+.22), (.48, .26, .24), 28), ((.45, -T-.14, 1.72), (.4, .13, .34), 26), ((.62, -T-.12, 1.3), (.27, .11, .35), 16),
              ((.5, -T-.1, .92), (.22, .09, .27), 9), ((.8, -T-.08, 1.7), (.2, .12, .45), 12), ((-.6, -T-.05, H+.02), (.3, .12, .2), 9), ((-.82, -T-.04, H-.3), (.12, .08, .28), 4), ((.1, .2, H+.12), (.5, .14, .2), 10))
    for c, r, k in masses:
        c = Vector(c)
        for i in range(L3(k, max(2, k//2), max(1, k//5))):
            while True:
                v = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
                if v.length <= 1: break
            p = c+Vector((v.x*r[0], v.y*r[1], v.z*r[2])); out = Vector((v.x*.5, -1 if c.y < 0 else 1, v.z*.5+.1))
            col = R.choice(pinks)
            for j in range(L3(6, 4, 3)):
                a = j*2.1+R.random(); d = Vector((math.cos(a), R.uniform(-.7, .1) if c.y < 0 else R.uniform(-.1, .7), math.sin(a)))
                f_leaf(mb, R, p+d*.02+out*.02*R.random(), d, R.uniform(.07, .11)*L3(1, 1.3, 2.1), L3(.065, .09, .17), col)
            for j in range(L3(2, 1, 1)):
                a = R.uniform(0, 6.28)
                f_leaf(mb, R, p+Vector((0, .03 if c.y < 0 else -.03, 0)), (math.cos(a), -.3, math.sin(a)), R.uniform(.1, .15)*L3(1, 1.3, 1.9), L3(.06, .09, .14), R.choice(greens))
    with tint(mb, '#A79C86'):
        for x, y in ((-.55, -.5), (.15, -.55), (.85, -.42)): boulder(mb, R, (x, y, -.03), (.34, .26, .09), .18)
    tufts_at(mb, R, -.9, 1.0, -.45, -.3, 0, L3(5, 3, 1))
    return mb, [((-X-.1, -T-.07, -.2), (X+.1, T+.07, H+.15))]


def terrace_glasswort(R):
    """Salicornia che spunta da uno scoglio: fusti carnosi articolati, con i rametti a candelabro."""
    mb = MB(); f_bed(mb, R, .72, .62, 11, 6)
    for x, y, sx, sy, sz in ((0, .03, .64, .56, .48), (-.31, -.1, .46, .44, .38), (.33, -.06, .42, .4, .33), (.1, .24, .46, .38, .4), (-.06, -.28, .3, .24, .22)):
        with tint(mb, R.choice(F_CRAG)): boulder(mb, R, (x, y, -.03), (sx, sy, sz), .42)
    greens = [hx(c) for c in ('#5E9A44', '#74AC48', '#4E8A48')]
    k = L3(17, 13, 8)
    for i in range(k):
        a = i*2.399; q = ((i+.5)/k)**.5
        base = Vector((math.cos(a)*q*.22, math.sin(a)*q*.18, .34)); out = Vector((math.cos(a), math.sin(a)*.85, 0))
        h = R.uniform(.38, .66)*(1.08-.3*q)
        pts = [base, base+out*.14*q+Vector((0, 0, h*.3)), base+out*.25*q+Vector((0, 0, h*.66)), base+out*.3*q+Vector((R.gauss(0, .02), R.gauss(0, .02), h))]
        col = R.choice(greens); f_tube(mb, pts, (.028, .03, .027, .02), col, L3(6, 5, 3), L3(.2, 0, 0))
        for j in (1, 2):
            if C.lod == 2 and j == 2: continue
            s = out.cross(Vector((0, 0, 1)))*(1 if (i+j) % 2 else -1)+out*R.uniform(-.3, .5)
            p = pts[j]; e = p+s.normalized()*R.uniform(.07, .12)+Vector((0, 0, .06))
            f_tube(mb, [p, e, e+s.normalized()*.015+Vector((0, 0, R.uniform(.1, .2)))], (.022, .022, .016), col, L3(5, 4, 3), L3(.18, 0, 0))
    moss = [hx(c) for c in ('#7F8E3C', '#98A044')]
    for i in range(L3(150, 50, 12)):
        a = R.uniform(0, 6.28); d = R.random()**.5*.3
        f_leaf(mb, R, (math.cos(a)*d, math.sin(a)*d, .38-d*.3), (R.gauss(0, 1), R.gauss(0, 1), .3), R.uniform(.05, .09), L3(.045, .07, .1), R.choice(moss))
    tufts_at(mb, R, -.6, .6, .3, .5, 0, L3(3, 2, 1))
    return mb, [((-.5, -.4, -.1), (.5, .4, .45))]


def terrace_lemon(R):
    """Alberello di limone in un vaso di cotto crepato: fusto torto, chioma tonda, limoni e zagare."""
    mb = MB(); f_bed(mb, R, .62, .56, 9, 7)
    with tint(mb, '#C4633C'):
        lathe(mb, [(.25, .03, .65), (.27, .08, .85), (.34, .52, 1.), (.355, .57, .9), (.42, .58, .8), (.425, .7, 1.1), (.385, .72, 1.15), (.35, .69, .7), (.33, .62, .5)], PLASTER, n=L3(24, 14, 8), rep=3)
    with tint(mb, '#5A3C28'): lathe(mb, [(.35, .63, .7), (.2, .67, .9), (0, .69, 1.)], PLASTER, n=L3(18, 10, 8), wob=.06)
    if C.lod < 2:   # la crepa, a filo del cotto sul davanti
        pts = [(-.02, .69), (.04, .57), (.0, .48), (.08, .37), (.05, .28), (.13, .17)]
        rad = lambda z: .427 if z > .575 else lerp(.27, .34, max(0, z-.08)/.44)+.006
        for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
            p, q = (Vector((math.sin(a)*rad(z), -math.cos(a)*rad(z), z)) for a, z in ((a0*1.6, z0), (a1*1.6, z1)))
            with tint(mb, '#4A2416'): twig(mb, p, q, .009, .009)
    trunk = [Vector((0, 0, .66)), Vector((.07, -.02, .86)), Vector((-.05, .01, 1.05)), Vector((.02, 0, 1.24))]
    with tint(mb, '#8A6A4A'):
        for i, (a, b) in enumerate(zip(trunk, trunk[1:])): log(mb, R, a, b, .058-.008*i, .05-.008*i, wob=.14, seg=2, ends=(0, 0))
    c = Vector((0, 0, 1.64)); rad3 = (.6, .54, .48)
    greens = [hx(g) for g in ('#3F7A2C', '#5A9434', '#2F6226', '#72A83E')]
    tips = [c+Vector((math.cos(a)*rad3[0]*q, math.sin(a)*rad3[1]*q, z*rad3[2])) for a, q, z in ((0, .75, .1), (1.3, .7, .4), (2.5, .75, -.1), (3.7, .7, .35), (4.9, .75, -.05), (.6, .2, .75), (3.0, .35, -.45), (5.6, .5, .5))]
    for t in tips:
        with tint(mb, '#7A5C40'): twig(mb, trunk[-1], trunk[-1].lerp(t, .85)+Vector((0, 0, .04)), .028, .008)
    for i in range(L3(1000, 380, 100)):
        t = R.choice(tips+[c])
        v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        p = t+v*R.uniform(.08, .25)
        f_leaf(mb, R, p, v+Vector((R.gauss(0, .5), R.gauss(0, .5), R.gauss(-.3, .5))), R.uniform(.1, .15)*L3(1, 1.25, 1.8), L3(.062, .095, .17), greens[2] if p.z < c.z-.2 else R.choice(greens))
    with tint(mb, '#F4CE24'):
        for x, y, z in ((-.46, -.4, 1.38), (-.2, -.48, 1.3), (.5, -.3, 1.42), (.22, -.5, 1.72), (-.3, -.42, 1.9), (.36, -.34, 2.0), (.6, .14, 1.72), (-.56, .14, 1.66), (.05, .54, 1.5)):
            with put(mb, x, y, z, R.uniform(0, 360), R.uniform(-18, 18), R.uniform(-18, 18)):
                lathe(mb, [(0, -.092, .8), (.022, -.078, .85), (.058, -.038, .95), (.066, .01, 1.1), (.048, .056, 1.15), (.016, .076, 1.1), (0, .09, 1.)], PLASTER, n=L3(10, 7, 5))
    white = hx('#F6F0E0')
    for i in range(L3(16, 7, 0)):
        t = R.choice(tips); v = Vector((t.x-c.x, -1, R.gauss(0, .5))).normalized(); p = t+v*.27
        for j in range(5):
            a = j*1.257; f_leaf(mb, R, p, (math.cos(a), -.35, math.sin(a)), .038, .024, white)
    tufts_at(mb, R, -.5, .5, -.5, .5, 0, L3(4, 2, 1))
    return mb, [((-.42, -.42, -.05), (.42, .42, .72)), ((-.1, -.1, .72), (.1, .1, 1.5))]


def terrace_ivy_curtain(R):
    """Tenda d'edera: trave di legno scuro su due pali, tralci che scavalcano la trave e ricadono fino a terra."""
    mb = MB(); X, H = .95, 2.3
    with tint(mb, '#8A6846'):
        for sx in (-1, 1):
            log(mb, R, (sx*X, 0, -.25), (sx*X, 0, H), .095, .085, wob=.1, seg=5)
            log(mb, R, (sx*X, 0, H-.5), (sx*(X-.42), 0, H-.04), .045, .045, wob=.08, seg=1)
    with tint(mb, '#6E5240'): plank(mb, R, (0, 0, H+.06), (2*X+.55, .2, .2), bev=.03)
    with tint(mb, '#3E3630'):
        for sx in (-1, 1): plank(mb, R, (sx*(X+.14), 0, H+.06), (.07, .225, .225), long=2)
    for sx in (-1, 1): wrap(mb, sx*X, 0, H-.14, .1, 3); stones_foot(mb, R, sx*X, 0, 4)
    greens = [hx(c) for c in ('#5E9438', '#77AA42', '#46762E', '#8CB84C')]
    # tralci: x alla trave, lunghezza della ricaduta
    strands = ((-.6, 1.1), (-.46, 1.75), (-.33, 2.25), (-.2, 2.35), (-.07, 2.1), (.06, 2.35), (.19, 2.3), (.32, 1.6), (.45, 1.2), (.58, .7), (.74, .95), (-.72, .45), (-.13, 1.3), (.12, 1.05), (-.4, .8), (.26, .75))
    for i, (x0, L) in enumerate(strands):
        ph = R.uniform(0, 6); y0 = -.14-.045*(i % 3)
        P_ = lambda t: Vector((x0+.06*math.sin(t*L*4.2+ph)+x0*.12*t, y0-.03*math.sin(t*L*3+ph), H+.14-t*L))
        with tint(mb, '#5A6A34'):
            for j in range(L3(7, 4, 0)): twig(mb, P_(j/L3(7, 4, 1)), P_((j+1)/L3(7, 4, 1)), .009, .007)
            if C.lod < 2: twig(mb, Vector((x0, .02, H+.17)), P_(0), .009, .009)
        n = int(L*L3(21, 9, 3.6))
        for j in range(n):
            t = (j+R.random()*.6)/n; p = P_(t); q = R.uniform(.09, .135)*(1-.3*t*t)*(1.2 if t < .3 else 1)
            f_ivy(mb, R, p+Vector((R.gauss(0, .055), R.gauss(0, .025), 0)), (R.gauss(0, .4), -1, R.gauss(.2, .3)), q*L3(1, 1.3, 2.), R.choice(greens))
    for i in range(L3(90, 36, 10)):   # il colmo folto sulla trave
        x = R.uniform(-.65, .6); y = R.uniform(-.14, .12)
        f_ivy(mb, R, (x, y, H+.17+R.uniform(0, .1)), (R.gauss(0, .5), -.6, 1), R.uniform(.09, .14)*L3(1, 1.3, 2.), R.choice(greens))
    for i in range(L3(70, 30, 8)):   # le foglie che hanno radicato ai piedi
        a = R.uniform(0, 6.28); d = R.random()**.5
        f_ivy(mb, R, (math.cos(a)*d*.55, math.sin(a)*d*.3-.12, .06), (R.gauss(0, .4), R.gauss(-.2, .4), 1), R.uniform(.07, .11)*L3(1, 1.3, 2.), R.choice(greens))
    tufts_at(mb, R, -.75, .75, -.3, .12, 0, L3(5, 3, 1))
    return mb, [((sx*X-.11, -.11, -.2), (sx*X+.11, .11, H)) for sx in (-1, 1)]+[((-X-.27, -.1, H-.04), (X+.27, .1, H+.16))]


TERRACE_FLORA = {'coast_terrace_thrift': terrace_thrift, 'coast_terrace_rosemary': terrace_rosemary, 'coast_terrace_bougainvillea': terrace_bougainvillea,
                 'coast_terrace_glasswort': terrace_glasswort, 'coast_terrace_lemon': terrace_lemon, 'coast_terrace_ivy_curtain': terrace_ivy_curtain}
