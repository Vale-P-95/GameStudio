"""Famiglia campi e lampioni (pezzi del kit): spaventapasseri, due lampioni e la ringhiera rossa di Eight Vales.
Le funzioni di appoggio hanno il prefisso kf_. Il vetro acceso delle lanterne e' lo stesso di prima, al millimetro: il gioco ci mette la luce."""
KF_THREAD, KF_CLOTH, KF_SACK = '#6A4630', '#AC6234', '#FFC98C'


def kf_at(prof, z):
    """Raggio di un profilo [(raggio, z), ...] a una quota (il profilo puo' essere percorso dal basso in alto)."""
    return f_radius(prof, max(z, prof[0][1]))


def kf_damp(mb, v0, z0, z1, k=.62):
    """Umido e sporco al piede: scurisce i vertici aggiunti da v0 in poi, da z0 (pieno) a z1 (niente)."""
    for i in range(v0, len(mb.v)):
        q = lerp(k, 1., min(1, max(0, (mb.v[i].z-z0)/(z1-z0))))
        mb.c[i] = (mb.c[i][0]*q, mb.c[i][1]*lerp(q, 1, .12), mb.c[i][2]*q)


def kf_board(mb, R, c, size, long=0, col=None, rot=None, wear=.004, bev=.008, split=0., seg=None, tone=None):
    """Come f_board, ma ogni faccia ha la sua striscia di venatura: serve ai legni grossi, che col perimetro superano la larghezza dell'atlante."""
    if C.lod == 2 or C.lod == 0 and sum(sorted(size)[:2]) < .125:
        f_board(mb, R, c, size, long, col, rot, wear, bev, split, seg, tone)
        return
    h = [s/2 for s in size]
    a, b = [q for q in range(3) if q != long]
    if (long, a, b) == (1, 0, 2):
        a, b = b, a
    L, sd = h[long], R.uniform(0, 90)
    M = Matrix.Translation(Vector(c)) @ (rot.to_4x4() if rot else Matrix())
    q, w = tone or R.uniform(.84, 1.03), R.uniform(-.03, .03)
    base = (q*(1+w), q, q*(1-w))
    bev = min(bev, h[a]*.5, h[b]*.5)
    seg = L3(seg or max(2, min(12, round(size[long]/.13))), 1, 1)
    def corner(x, sa, sb, on_a, cut=0.):
        """Punto sullo spigolo (sa, sb); on_a: sta sulla faccia con normale +-a, altrimenti su quella con normale +-b."""
        bite = wear*max(0, n3((x*2, sa*3., sb*3.), 5.5, sd)*2.2) if C.lod == 0 else 0
        g = (bev if C.lod == 0 else 0)+bite
        v = [0, 0, 0]
        v[long], v[a], v[b] = x, sa*(h[a]-cut-(0 if on_a else g)), sb*(h[b]-cut-(g if on_a else 0))
        return M @ Vector(v)
    xs = [(-L, bev*.5)]+[(lerp(-L+bev, L-bev, i/seg), 0.) for i in range(seg+1)]+[(L, bev*.5)] if C.lod == 0 else [(-L, 0.), (L, 0.)]
    def strip(e0, e1, w_, k0, k1):
        reg, u0 = f_wood_uv(R, col)[0], R.uniform(0, max(0, 1-size[long]/2.1))
        v0 = R.uniform(.04, max(.05, .96-w_/.26))
        P = [[corner(x, *e0, cut), corner(x, *e1, cut)] for x, cut in xs]
        f_grid(mb, P, reg, [[(u0+(x+L)/2.1, v0), (u0+(x+L)/2.1, v0+min(.92, w_/.26))] for x, _ in xs], [[tuple(t*k*(.8 if cut else 1) for t in base) for k in (k0, k1)] for _, cut in xs], smooth=False)
    ring = [((1, -1), (1, 1), 1), ((1, 1), (-1, 1), 0), ((-1, 1), (-1, -1), 1), ((-1, -1), (1, -1), 0)]
    with f_tint(mb, col):
        for p, r, on_a in ring:
            strip((*p, on_a), (*r, on_a), 2*(h[b] if on_a else h[a]), 1., 1.)
            if C.lod == 0:
                strip((*r, on_a), (*r, not on_a), bev*1.4, 1.10, 1.10)
    with f_ends(mb, col):
        for x, cut, s in ((-L, xs[0][1], -1), (L, xs[-1][1], 1)):
            pts = [k for p, r, on_a in ring for k in (((*p, on_a), (*r, on_a)) if C.lod == 0 else ((*p, on_a),))]
            f = tuple(range(len(pts)))
            mb.add([corner(x, *k, cut) for k in pts], [f if s > 0 else f[::-1]], [uv(ENDS[0], .5+.32*k[0], .5+.32*k[1]) for k in pts], [tuple(t*.88 for t in base)]*len(pts), smooth=False)
    if split and C.lod == 0:
        v = lambda x, y: M @ Vector([{long: x, a: y, b: h[b]+.0008}[i] for i in range(3)])
        t = [v(L-bev*.6, h[a]*.2), v(L-split, h[a]*.05), v(L-bev*.6, h[a]*.33)]
        n = (t[1]-t[0]).cross(t[2]-t[0]).dot(M.to_3x3() @ Vector([float(i == b) for i in range(3)]))
        mb.add(t if n > 0 else t[::-1], [(0, 1, 2)], [uv(DARK, .4, .4)]*3, [.35]*3, smooth=False)


def kf_chips(mb, R, c, size, rz=0., n=5, col='#C08E62'):
    """Lacca saltata: scaglie irregolari di legno vivo, quasi tutte vicino agli spigoli."""
    if C.lod:
        return
    h = [q/2 for q in size]
    long = max(range(3), key=lambda i: size[i])
    for _ in range(n):
        ax = R.choice([q for q in range(3) if q != long])
        o = 3-ax-long
        sg = R.choice((-1, 1)) if ax != 2 else 1
        l, w = R.uniform(.012, .050), R.uniform(.006, .014)
        at = R.uniform(-1, 1)*(h[long]-.06)
        side = R.choice((-1, 1))*(h[o]-w-.016) if R.random() < .75 else R.uniform(-.4, .4)*h[o]
        vs = []
        for i in range(8):
            t, k = 6.2832*i/8, R.uniform(.55, 1.1)
            v = [0, 0, 0]
            v[ax], v[long], v[o] = sg*(h[ax]+.0012), at+math.cos(t)*l*k, side+math.sin(t)*w*k
            vs.append(Vector(c)+Vector(v))
        nn = sum(((vs[i]-vs[0]).cross(vs[i+1]-vs[0]) for i in range(1, 7)), Vector())
        with f_tint(mb, col):
            mb.add(vs if nn[ax]*sg > 0 else vs[::-1], [tuple(range(8))], [uv(W_PAINT[1], .3+.02*math.cos(i), .5+.04*math.sin(i)) for i in range(8)], [R.uniform(.80, 1.)]*8, smooth=False)


def kf_beam(mb, R, a, b, t, d, col, up=(0, 0, 1), **k):
    """Trave squadrata fra due punti: t lungo up, d di traverso."""
    a, b = Vector(a), Vector(b)
    x = (b-a).normalized()
    y = Vector(up).cross(x).normalized()
    z = x.cross(y)
    rot = Matrix((x, y, z)).transposed().to_4x4()
    kf_board(mb, R, (a+b)/2, ((b-a).length, d, t), long=0, col=col, rot=rot, **k)


def kf_flat(mb, prof, reg, n=6, c=(0, 0, 0), col=None, rot=0.):
    """Solido di rivoluzione a spigoli vivi: prof = [(raggio, z, luce), ...] dal basso in alto, visto da fuori."""
    b0 = len(mb.f)
    with f_tint(mb, col):
        for (r0, z0, k0), (r1, z1, k1) in zip(prof, prof[1:]):
            P = [[(c[0]+r*math.cos(rot+6.2832*i/n), c[1]+r*math.sin(rot+6.2832*i/n), c[2]+z) for i in range(n)] for r, z in ((r0, z0), (r1, z1))]
            U = [[(.15+.7*abs(2*i/n-1), .1+.6*v) for i in range(n)] for v in (0, 1)]
            f_grid(mb, P, reg, U, [[k*(.92+.08*(i % 2)) for i in range(n)] for k in (k0, k1)], close=True, smooth=n > 8)


def kf_straw(mb, R, p, d, L, w=.014, k=None, q=1.):
    """Un filo di paglia: triangolo sottile a due facce (superficie dell'erba)."""
    p, d = Vector(p), Vector(d).normalized()
    s = f_frame(d)[0]
    s = (s*math.cos(a := R.uniform(0, 3.14))+d.cross(s)*math.sin(a))*w/2*L3(1, 1.8, 3)
    r = BLADES[R.choice((1, 1, 3)) if k is None else k]
    mb.add([p-s, p+s, p+d*L], [(0, 1, 2)], [uv(r, 0, .3), uv(r, 1, .3), uv(r, .5, 1)], [.72*q, .72*q, q], mat=1)


# ====================================================================== pagliaio
HAY = [(1.24, -.12), (1.36, .30), (1.40, .80), (1.26, 1.30), (.94, 1.78), (.52, 2.18), (.17, 2.46), (.10, 2.62)]


# ====================================================================== covone
SHEAF = [(.325, -.04), (.285, .20), (.200, .46), (.165, .58), (.195, .74), (.235, .90)]


# ====================================================================== spaventapasseri
def kf_stitch(mb, p, q, n, w=.006, col=KF_THREAD, h=.004):
    """Punto di filo grosso, in rilievo sulla stoffa."""
    p, q, n = Vector(p), Vector(q), Vector(n).normalized()
    s = (q-p).cross(n).normalized()*w/2
    e = (q-p)*.18
    vs = [p, p+e+s+n*h, p+e-s+n*h, q-e+s+n*h, q-e-s+n*h, q]
    with f_tint(mb, col):
        for f in ((0, 1, 2), (1, 3, 4, 2), (3, 5, 4)):
            nn = (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]])
            mb.add([vs[i] for i in (f if nn.dot(n) > 0 else f[::-1])], [tuple(range(len(f)))], [uv(PLASTER, .4, .4)]*len(f), [1.]*len(f), smooth=False)


def kf_patch(mb, S, a, z, w, h, col, tilt=0., back_=None):
    """Toppa cucita su una superficie S(u, v) -> (punto, normale): segue le pieghe, bordo a punti lunghi."""
    c, s = math.cos(tilt), math.sin(tilt)
    at = lambda x, y, o=.006: (lambda pn: pn[0]+pn[1]*o)(S(a+(x*c-y*s), z+(x*s+y*c)))
    m = L3(4, 2, 1)
    G = [[at(w*(i/m-.5), h*(j/m-.5), L3(.007, .010, .014)) for i in range(m+1)] for j in range(m+1)]
    nn = (G[0][-1]-G[0][0]).cross(G[-1][0]-G[0][0])
    flip = nn.dot(S(a, z)[1]) < 0
    with f_tint(mb, col):
        f_grid(mb, G, PLASTER, [[(.3+.12*i/m, .5+.2*j/m) for i in range(m+1)] for j in range(m+1)], [[.92 if 0 < i < m and 0 < j < m else 1.04 for i in range(m+1)] for j in range(m+1)], flip=flip)
    if C.lod:
        return
    for k in range(4):
        for t in (.12, .37, .63, .88):
            x, y = ((t-.5)*w, -h/2) if k == 0 else (w/2, (t-.5)*h) if k == 1 else ((t-.5)*w, h/2) if k == 2 else (-w/2, (t-.5)*h)
            o = (0, .016) if k % 2 == 0 else (.016, 0)
            kf_stitch(mb, at(x-o[0], y-o[1], .008), at(x+o[0], y+o[1], .008), S(a, z)[1], .007)


def y_scarecrow(R):
    """Croce di pali, saio di tela a teli cuciti stretto in vita da una corda, toppe, maniche legate ai polsi, testa di sacco e cappello di vimini."""
    mb = MB()
    sd = R.uniform(0, 90)
    f_pole(mb, R, (0, 0, -.4), (.03, .02, 1.86), .056, .044, None, n=9, knots=3)
    f_pole(mb, R, (-.82, -.02, 1.42), (.82, .02, 1.50), .038, .032, None, n=8, knots=2)
    # ---- saio: superficie in funzione di (arco in metri dal davanti, quota)
    prof = [(.405, .58), (.372, .74), (.318, .90), (.232, 1.01), (.262, 1.12), (.268, 1.26), (.236, 1.42), (.165, 1.52), (.085, 1.585)]
    def skin(a, z):
        low = max(0, (1.0-z)/.42)
        fold = (.010+.040*low)*math.sin(a*7+sd+1.6*math.sin(a*2+sd))+.016*low*math.sin(a*13+sd)+.030*n3((math.cos(a)*1.5, math.sin(a)*1.5, z*2.2), 1.2, sd)
        pinch = -.010*math.exp(-((z-1.01)/.05)**2)*math.sin(a*19)
        r = kf_at(prof, z)+fold*(1 if z < 1.4 else .4)+pinch
        return Vector((r*math.cos(a), r*.90*math.sin(a), z))
    def S(s, z):
        """Punto e normale del saio: s = metri d'arco a partire dal davanti (-Y)."""
        a = -1.5708+s/max(.15, kf_at(prof, z))
        x, j = (a/6.2832 % 1)*n, max(0, min(len(zs)-2, sum(q <= z for q in zs)-1))
        i, t = int(x) % n, (z-zs[j])/(zs[j+1]-zs[j])
        x -= int(x)
        p = G[j][i].lerp(G[j][(i+1) % n], x).lerp(G[j+1][i].lerp(G[j+1][(i+1) % n], x), t)          # sulla rete vera, non sulla formula
        return p, (skin(a+.05, z)-skin(a-.05, z)).cross(skin(a, z+.02)-skin(a, z-.02)).normalized()
    n = L3(34, 14, 7)
    zs = L3([.58, .68, .80, .92, .985, 1.03, 1.12, 1.24, 1.36, 1.45, 1.52, 1.585], [.58, .80, 1.01, 1.24, 1.45, 1.585], [.58, 1.01, 1.36, 1.585])
    rag = [R.uniform(-.045, .03)-(.05 if R.random() < .16 else 0) for _ in range(n)]
    G = [[skin(6.2832*i/n, z)+Vector((0, 0, rag[i] if j == 0 else 0)) for i in range(n)] for j, z in enumerate(zs)]
    U = [[(.05+.4*abs(2*i/n-1), .32+.42*(z-.5)/1.1) for i in range(n)] for z in zs]
    K = []
    for z in zs:
        K.append([])
        for i in range(n):
            a = 6.2832*i/n
            r = math.hypot(*skin(a, z).xy)/kf_at(prof, z)
            K[-1].append(min(1.12, max(.66, 1+(r-.96)*2.4))*(.80 if abs(z-1.01) < .04 else 1)*(.80 if z < .6 else .92 if z < .7 else 1))
    with f_tint(mb, KF_CLOTH):
        f_grid(mb, G, PLASTER, U, K, close=True)
        inn = zs[:L3(4, 2, 0)]
        if inn:                                                                                  # rovescio dell'orlo, scuro
            f_grid(mb, [[Vector((G[j][i].x*.95, G[j][i].y*.95, G[j][i].z)) for i in range(n)] for j in range(len(inn))], PLASTER, U[:len(inn)], [[.40]*n, [.32]*n, [.26]*n, [.2]*n][:len(inn)], close=True, flip=True)
    # corda in vita con il nodo e i capi
    belt = lambda z, o, m: [S(kf_at(prof, 1.01)*6.2832*i/m+.06, z+.006*math.sin(i*1.7))[0]*1 + S(kf_at(prof, 1.01)*6.2832*i/m+.06, z)[1]*o for i in range(m+1)]
    if C.lod:
        f_tube(mb, belt(1.01, .012, L3(0, 10, 6)), .02, col='#C6A468', n=4, k=1, reg=PLASTER, caps=False, closed=True)
    else:
        for z in (.997, 1.024):
            cord(mb, belt(z, .012, 26), .0172, '#C9A86C')
        p, o = S(.06, 1.01)
        f_rope(mb, [p+o*.012+Vector((-.03, 0, -.022)), p+o*.034, p+o*.012+Vector((.03, 0, .022))], .013, '#D2B276', turns=2, k=3)
        for e, l in ((-1, .20), (1, .26)):
            cord(mb, f_curve([p+o*.02, p+o*.045+Vector((e*.03, 0, -.05)), S(.06+e*.05, 1.01-l*.6)[0]+o*.030, S(.06+e*.06, 1.01-l)[0]+o*.030], 4), .0172, '#C9A86C')
            f_tube(mb, [S(.06+e*.06, 1.01-l+.012)[0]+o*.030, S(.06+e*.062, 1.01-l-.02)[0]+o*.032], .017, .011, col='#C9A86C', n=5, k=1, reg=PLASTER)
    # toppe e cucitura sul davanti
    kf_patch(mb, S, -.12, .775, .17, .15, '#6F8288', .10)
    kf_patch(mb, S, .13, 1.27, .115, .12, '#C79E58', -.16)
    kf_patch(mb, S, .27, .80, .13, .16, '#8A8458', -.08)
    kf_patch(mb, S, .66, .84, .16, .15, '#A98C5A', .12)
    if C.lod == 0:
        for i in range(9):                                                                       # spacco del collo ricucito a punti incrociati
            z = 1.17+.033*i
            a, b = S(-.016, z)[0], S(.016, z+.020)[0]
            kf_stitch(mb, a+S(0, z)[1]*.005, b+S(0, z)[1]*.005, S(0, z)[1], .006)
    # ---- maniche: larghe, molli, legate ai polsi
    for sg in (-1, 1):
        ax = lambda t: Vector((sg*lerp(.08, .735, t), sg*lerp(0, .018, t), 1.46+sg*lerp(0, .036, t)-.020*math.sin(math.pi*min(1, t*1.05))))
        m = L3(14, 7, 5)
        st = L3([(0, .125), (.2, .142), (.42, .138), (.62, .125), (.78, .100), (.87, .056), (.91, .066), (1., .100)], [(0, .125), (.4, .138), (.78, .10), (.88, .058), (1, .10)], [(0, .12), (.5, .13), (1, .09)])
        def ring(t, r, k=1.):
            c, q = ax(t), []
            for i in range(m):
                a = 6.2832*i/m
                w = 1+.09*math.sin(a*4+t*5+sd)*(1 if t < .8 else .6)+.10*n3((t*3, math.cos(a), math.sin(a)), 1.5, sd+sg)
                hang = 1.22 if math.sin(a) < 0 and t < .8 else 1.
                q.append(c+Vector((0, math.cos(a), math.sin(a)*hang))*r*w*k)
            return q
        Q = [ring(t, r) for t, r in st]
        US = [[(.5+.4*abs(2*i/m-1), .34+.34*t) for i in range(m)] for t, _ in st]
        KS = [[(.82 if math.sin(6.2832*i/m) < -.2 else 1.04)*(.76 if .82 < t < .93 else 1)+.10*math.sin(6.2832*i/m*4+t*5+sd) for i in range(m)] for t, _ in st]
        with f_tint(mb, KF_CLOTH):
            f_grid(mb, Q, PLASTER, US, KS, close=True, flip=sg < 0)
            if C.lod < 2:                                                                        # polsino: rovescio
                f_grid(mb, [ring(1., .100, .95), ring(.90, .060, .9)], PLASTER, US[:2], [[.5]*m, [.25]*m], close=True, flip=sg < 0)
        if C.lod == 0:
            for t in (.868, .886):
                f_tube(mb, [ax(t)+Vector((0, math.cos(a), math.sin(a)))*.064 for a in (6.2832*i/9 for i in range(10))], .009, col='#C9A86C', n=5, k=1, reg=PLASTER, caps=False, closed=True)
            q = ax(.877)+Vector((0, -.066, 0))
            for e in (-.03, .035):
                f_tube(mb, [q, q+Vector((e*.5, -.022, -.02)), q+Vector((e, -.012, -.085))], .006, col='#C9A86C', n=4, k=3, reg=PLASTER)
        for _ in range(L3(30, 9, 4)):                                                             # mani di paglia
            a = R.uniform(0, 6.2832)
            o = Vector((0, math.cos(a), math.sin(a)))
            kf_straw(mb, R, ax(.95)+o*R.uniform(.01, .055), Vector((sg, 0, 0))+o*R.uniform(.05, .55)+Vector((0, 0, -.12)), R.uniform(.14, .235), .016)
        for _ in range(L3(5, 0, 0)):                                                             # paglia che scappa dalla spalla scucita
            kf_straw(mb, R, ax(.13)+Vector((0, -.11, .06)), (sg*R.uniform(-.4, .6), -1, R.uniform(-.2, .8)), R.uniform(.07, .12), .013)
    # ---- testa di sacco
    hp = [(.055, 1.545), (.098, 1.560), (.078, 1.588), (.056, 1.610), (.104, 1.638), (.146, 1.695), (.158, 1.765), (.146, 1.84), (.105, 1.90), (.02, 1.935)]
    def face(a, z):
        r = kf_at(hp, z)*(1+.05*n3((math.cos(a)*1.4, math.sin(a)*1.4, z*7), 1.3, sd+7)+(.10*math.sin(a*9+sd)*max(0, 1-abs(z-1.60)/.07)))
        return Vector((.02+r*math.cos(a), .012+r*.96*math.sin(a), z))
    def F_(s, z):
        a = -1.5708+s/.15
        return face(a, z), Vector((math.cos(a), math.sin(a), .15*(z-1.76)/.1)).normalized()
    m = L3(20, 9, 6)
    hz = [z for _, z in hp] if C.lod == 0 else L3([], [1.56, 1.61, 1.70, 1.78, 1.88, 1.935], [1.58, 1.70, 1.80, 1.935])
    with f_tint(mb, KF_SACK):
        f_grid(mb, [[face(6.2832*i/m, z) for i in range(m)] for z in hz], PLASTER, [[(.1+.3*abs(2*i/m-1), .2+z-1.5) for i in range(m)] for z in hz], [[(.66 if z < 1.56 else .74 if 1.60 < z < 1.62 else .94 if z < 1.65 else 1.03)+.05*math.sin(i*2.1) for i in range(m)] for z in hz], close=True)
    if C.lod == 0:
        for z in (1.602, 1.617):
            f_tube(mb, [face(a, z)+Vector((math.cos(a), math.sin(a), 0))*.005 for a in (6.2832*i/12 for i in range(13))], .0075, col='#8E6A40', n=5, k=1, reg=PLASTER, caps=False, closed=True)
        for s in (-.052, .056):                                                                  # occhi: due bottoni spaiati
            p, o = F_(s, 1.768)
            es_dome(mb, p-o*.003, .021 if s < 0 else .017, '#5A3C2C', o, 9, .42)
            for e in (-1, 1):
                kf_stitch(mb, p+o*.007+Vector((-.007, 0, .007*e)), p+o*.007+Vector((.007, 0, -.007*e)), o, .004, '#C9A86C')
        for i in range(5):                                                                       # bocca: un rammendo appena storto
            s = -.050+.025*i
            z = 1.700+.10*abs(s)
            p, o = F_(s, z)
            kf_stitch(mb, p+Vector((-.003, 0, -.011)), p+Vector((.003, 0, .011)), o, .005)
            if i < 4:
                kf_stitch(mb, p, F_(s+.025, 1.700+.10*abs(s+.025))[0], o, .004)
        for i in range(6):                                                                       # cucitura laterale del sacco
            p, o = F_(.135+.003*i, 1.66+.03*i)
            kf_stitch(mb, p+Vector((-.004, -.011, .004)), p+Vector((.004, .011, .004)), o, .005)
    for _ in range(L3(26, 7, 2)):                                                                # paglia dal collo
        a = R.uniform(0, 6.2832)
        h = Vector((math.cos(a), math.sin(a), 0))
        kf_straw(mb, R, h*.080+Vector((.01, .01, 1.597)), h+Vector((0, 0, R.uniform(-.12, .35))), R.uniform(.09, .17), .014)
    # ---- cappello a tesa larga, sformato dalla pioggia
    ht = [(.150, 1.862, .60), (.250, 1.846, .82), (.335, 1.830, 1.), (.372, 1.822, 1.12), (.366, 1.838, 1.1), (.250, 1.866, .96), (.158, 1.886, .72), (.150, 1.93, .92), (.140, 2.02, 1.02), (.108, 2.075, 1.08), (.050, 2.075, .96), (.0, 2.055, .80)]
    ht = ht if C.lod == 0 else [ht[i] for i in L3((), (0, 3, 6, 8, 9, 11), (3, 6, 9, 11))]
    m = L3(26, 12, 7)
    tilt = Matrix.Translation((.02, .012, 1.88)) @ Matrix.Rotation(-.05, 4, 'X') @ Matrix.Rotation(-.07, 4, 'Y') @ Matrix.Translation((0, 0, -1.88))
    H, UH, KH = [], [], []
    for j, (r, z, k) in enumerate(ht):
        row = []
        for i in range(m):
            a = 6.2832*i/m
            f = max(0, (r-.15)/.22)
            rr = r*(1+.05*f*n3((math.cos(a)*2, math.sin(a)*2, 0), 1.3, sd+2)+(.02 if f == 0 else 0)*math.sin(a*2))
            row.append(tilt @ Vector((rr*math.cos(a), rr*math.sin(a), z+f*(.028*math.sin(a*2+sd)+.018*math.sin(a*3+1.3*sd)))))
        H.append(row)
        UH.append([(abs((i/m*4) % 2-1), .02+.96*j/len(ht)) for i in range(m)])
        KH.append([k*1.25*(1+.05*math.sin(i*2.7+j)) for i in range(m)])
    f_grid(mb, H, WICK, UH, KH, close=True, flip=False)
    band = [tilt @ Vector((r*math.cos(6.2832*i/m), r*math.sin(6.2832*i/m), z)) for r, z in ((.163, 1.886), (.158, 1.930)) for i in range(m)]
    if C.lod < 2:
        with f_tint(mb, '#7C4A3A'):
            f_grid(mb, [band[:m], band[m:]], PLASTER, [[(.3+.2*abs(2*i/m-1), .3+.1*v) for i in range(m)] for v in (0, 1)], [[.85]*m, [1.05]*m], close=True)
    for _ in range(L3(22, 5, 0)):                                                                # tesa sfilacciata e un ciuffo dal foro in cima
        a = R.uniform(0, 6.2832) if R.random() < .5 else R.gauss(-.7, .25)
        kf_straw(mb, R, tilt @ Vector((.350*math.cos(a), .350*math.sin(a), 1.830)), (math.cos(a), math.sin(a), R.uniform(-.5, .1)), R.uniform(.035, .075), .010, q=.8)
    # paglia sotto l'orlo e fra i lembi
    for _ in range(L3(70, 22, 9)):
        a = R.uniform(0, 6.2832)
        p = skin(a, .66)*R.uniform(.45, .93)
        kf_straw(mb, R, (p.x, p.y, .68), Vector((math.cos(a)*.3, math.sin(a)*.3, -1))+Vector((R.gauss(0, .12), R.gauss(0, .12), 0)), R.uniform(.16, .34), .020)
    tufts(mb, R, [(0, -.1)])
    return mb, []


# ====================================================================== lampioni
def kf_link(mb, c, h, w, rz=0., r=.0055):
    """Maglia di catena ovale, verticale, girata di rz gradi."""
    a, c = math.radians(rz), Vector(c)
    s = Vector((math.cos(a), math.sin(a), 0))
    m = 10
    f_tube(mb, [c+s*w/2*math.cos(6.2832*i/m)+Vector((0, 0, h/2*math.sin(6.2832*i/m))) for i in range(m+1)], r, col=None, reg=IRON, n=5, k=1, caps=False, closed=True)


def kf_cage(mb, r0, z0, r1, z1, top, s=1.):
    """Gabbia di ferro a sei lati attorno a un vetro gia' messo (r0 a z0, r1 a z1): bacinella, montanti, tetto a pagoda col camino. top = quota dell'occhiello."""
    e = .013*s
    bar = L3(.0085, .010, 0)*s
    kf_flat(mb, [(.0, z0-.062*s, .5), (.022*s, z0-.052*s, .7), (.030*s, z0-.034*s, .9), (r0*.72, z0-.030*s, .7), (r0+e*1.7, z0-.018*s, .85), (r0+e*2.3, z0-.010*s, 1.12), (r0+e*2.3, z0+.004*s, 1.05), (r0+e*.6, z0+.008*s, .9), (r0*.9, z0+.004*s, .5)] if C.lod == 0 else [(0, z0-.05*s, .6), (r0+e*2, z0-.014*s, .9), (r0+e*2, z0+.006*s, 1.1), (r0*.9, z0+.006*s, .8)], IRON, 6)
    if C.lod < 2:
        for k in range(6):
            h = Vector((math.cos(math.pi*k/3), math.sin(math.pi*k/3), 0))
            f_tube(mb, [h*(r0+e*.55)+Vector((0, 0, z0)), h*(r1+e*.55)+Vector((0, 0, z1+.008*s))], bar, col=None, reg=IRON, n=4, k=1, caps=False)
    if C.lod == 0:
        zm = lerp(z0, z1, .70)                                                                   # traversa sottile in alto: il vetro resta libero dove sta la fiamma
        q = lerp(r0, r1, .70)+e*.45
        f_tube(mb, [(q*math.cos(math.pi*k/3), q*math.sin(math.pi*k/3), zm) for k in range(7)], bar*.62, col=None, reg=IRON, n=4, k=1, caps=False, closed=True)
    hz = top-z1
    E = r1+e*2.9
    roof = [(r1*.9, z1-.002*s, .45), (E, z1-.010*s, .70), (E*1.03, z1+.004*s, 1.18), (E*.80, z1+hz*.24, .95), (E*.50, z1+hz*.46, 1.0), (E*.34, z1+hz*.60, 1.08), (E*.32, z1+hz*.74, .72), (E*.44, z1+hz*.76, 1.15), (E*.26, z1+hz*.88, 1.05), (0, z1+hz*.94, 1.1)]
    kf_flat(mb, roof if C.lod == 0 else [roof[i] for i in L3((), (0, 2, 4, 6, 9), (1, 2, 5, 9))], IRON, 6)
    if C.lod == 0:
        for k in range(6):                                                                       # nervature sugli spigoli del tetto, con il ricciolo in gronda
            h = Vector((math.cos(math.pi*k/3), math.sin(math.pi*k/3), 0))
            f_tube(mb, [h*E*.34+Vector((0, 0, z1+hz*.62)), h*E*.52+Vector((0, 0, z1+hz*.47)), h*E*.82+Vector((0, 0, z1+hz*.25)), h*E*1.04+Vector((0, 0, z1+.006*s)), h*E*1.13+Vector((0, 0, z1+.022*s))], .0052*s, .0015, col=None, reg=IRON, n=4, k=1, caps=False)
        kf_link(mb, (0, 0, top), .046*s, .040*s, 0, .0055)


def kf_coil(mb, x, y, z, r, turns, step=.040, th=.021, col='#C2A272', a0=0., sq=None):
    """Legatura continua attorno a un palo tondo (o squadrato, sq = mezzo lato), con i due capi infilati sotto."""
    if C.lod == 2:
        return
    m = L3(12, 6, 4)
    pts = []
    for i in range(int(m*turns)+1 if C.lod == 0 else m+1):
        a = a0+6.2832*i/m
        c, s = math.cos(a), math.sin(a)
        q = r if sq is None else min(sq/max(abs(c), abs(s), 1e-6), sq*1.26)+th*.55
        pts.append(Vector((x+c*q, y+s*q, z+((i/m)-turns/2)*step*(1 if C.lod == 0 else 0))))
    if C.lod:
        if sq is not None:
            pts = [Vector((x+sq*1.5*math.cos(.7854+1.5708*i), y+sq*1.5*math.sin(.7854+1.5708*i), z)) for i in range(5)]
        f_tube(mb, pts, th*.95, col=col, n=4, k=1, reg=PLASTER, flat=step*turns*.55/th, caps=False)
        return
    cord(mb, pts, th, col)


def y_marsh_lamp_post(R):
    """Palo da ormeggio col lampione: tronco annerito al piede, braccio passante con caviglia, saetta a incastro, staffa di ferro, catena e fune di scorta sul piolo."""
    mb = MB()
    es_anchor(mb, R)
    H = 2.55
    v0 = len(mb.v)
    a = Vector((R.gauss(0, .015), R.gauss(0, .015), -.5))
    f_pole(mb, R, a, (0, 0, H+.10), .098, .080, BOAT2, n=12, seg=L3(18, 4, 2), knots=5, wob=.07)
    kf_damp(mb, v0, .0, .75, .60)
    # braccio che attraversa il palo, saetta e caviglie di legno
    arm = lambda y: H-.03+(.10-y)*.0972
    kf_beam(mb, R, (0, .155, arm(.155)), (0, -.62, arm(-.62)), .088, .076, BOAT2, bev=.016, wear=.008, split=.10)
    kf_beam(mb, R, (0, -.045, H-.60), (0, -.40, arm(-.40)-.030), .062, .056, BOAT2, bev=.012, wear=.006)
    if C.lod == 0:
        for y, z in ((-.350, arm(-.35)-.01), (-.105, H-.525)):
            f_pole(mb, R, (-.052, y, z), (.054, y, z+.004), .011, .010, '#B08A5C', n=6, seg=2, knots=0)
        f_pole(mb, R, (-.075, .125, arm(.125)), (.080, .125, arm(.125)), .013, .010, '#B08A5C', n=6, seg=2, knots=0)   # zeppa dietro: il braccio non sfila
    kf_coil(mb, 0, 0, H-.030-.078, .098, 2, a0=1.2)
    kf_coil(mb, 0, 0, H+.052, .096, 2, a0=.4)
    kf_coil(mb, 0, 0, H-.600, .106, 3, a0=2.)
    kf_coil(mb, 0, 0, .95, .112, 4, a0=.8)
    if C.lod == 0:                                                                               # capi annodati della legatura bassa
        for e in (-1, 1):
            f_tube(mb, [(.05*e, -.105, .95), (.055*e, -.135, .92), (.035*e, -.128, .84), (.045*e, -.122, .77)], .013, .011, col='#C2A272', n=5, k=3, reg=PLASTER)
        es_dome(mb, (0, -.108, .95), .034, '#C2A272', (0, -1, 0), 8, .8)
        # piolo con la matassa di fune
        f_pole(mb, R, (-.05, .02, 1.50), (-.185, .05, 1.545), .016, .013, '#A8825A', n=7, seg=2, knots=0)
        for i in range(4):
            x, w, h = -.115-.017*i, .070+.010*(i % 2), .200+.022*((i*2) % 3)
            f_tube(mb, [(x+.010*math.sin(t*2), .035+w*math.sin(t), 1.535-h+h*math.cos(t)*1.0) for t in (6.2832*j/14 for j in range(15))], .0105, col='#BC9A66', n=5, k=1, reg=PLASTER, caps=False, closed=True)
    # staffa, catena e lampione: il vetro e' quello di sempre
    x, y, z0 = 0, -.55, H-.14-.44
    top, za = z0+.425, arm(-.55)
    if C.lod == 0:
        f_tube(mb, [(.050, y, za-.052), (.050, y, za+.052), (-.050, y, za+.052), (-.050, y, za-.052), (.050, y, za-.052)], .0085, col=None, reg=IRON, n=4, k=1, caps=False, flat=1.8)
        f_tube(mb, [(0, y, za-.050), (0, y, za-.070)], .009, col=None, reg=IRON, n=5, k=1, caps=False)
        n, zt = 3, za-.066
        for i in range(n):
            kf_link(mb, (0, y, lerp(top+.030, zt-.012, i/(n-1))), (zt-top)/(n-1)*1.02+.012, .030, 90*((i+1) % 2))
    else:
        log_iron(mb, R, (x, y, za-.03), (x, y, top-.03))
    with put(mb, x, y, z0):
        with tint(mb, '#FFB04A'):
            lathe(mb, [(.095, .03, 1), (.135, .28, 1)], FIRE, n=6)
        kf_cage(mb, .095, .030, .135, .280, .425)
    # muschio e erba al piede
    for i in range(L3(6, 3, 0)):
        a = 6.2832*i/6+R.uniform(-.4, .4)
        hb_moss(mb, R, (math.cos(a)*.092, math.sin(a)*.092, R.uniform(.0, .10)), R.uniform(.035, .06), '#6E7A3E')
    for _ in range(L3(26, 10, 4)):
        q = R.uniform(.10, .26)
        a = R.uniform(0, 6.2832)
        blade(mb, R, (q*math.cos(a), q*math.sin(a), -.01), R.uniform(.09, .26), L3(.020, .034, .06), R.uniform(.3, .7), a+R.uniform(-.6, .6), R.choice((0, 1, 1)), .6)
    return mb, []


HERB_WOOD = '#7A4628'


def y_forest_herb_lamp(R):
    """Palo squadrato d'erborista: cappuccio a quattro falde, braccio passante con zeppa, saetta, legature, lanterna di ferro e un mazzo d'erbe a seccare."""
    mb = MB()
    es_anchor(mb, R)
    v0 = len(mb.v)
    kf_board(mb, R, (0, 0, .925), (.14, .14, 2.13), 2, HERB_WOOD, bev=.022, wear=.007, seg=L3(14, 1, 1))
    kf_damp(mb, v0, .05, .60, .66)
    kf_board(mb, R, (0, 0, 1.992), (.205, .205, .030), 0, HERB_WOOD, bev=.007)
    with f_tint(mb, HERB_WOOD):                                                                   # cappuccio: quattro falde basse
        q, r, zt = .095, W_PAINT[2], 2.068
        for k in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
            A, B = Vector((c*q+s*q, s*q-c*q, 2.006)), Vector((c*q-s*q, s*q+c*q, 2.006))
            mb.add([A, B, Vector((0, 0, zt))], [(0, 1, 2)], [uv(r, .1+.2*k, .3), uv(r, .2+.2*k, .3), uv(r, .15+.2*k, .75)], [.78, .78, 1.12], smooth=False)
    kf_board(mb, R, (.20, 0, 1.86), (.72, .105, .11), 0, HERB_WOOD, bev=.014, wear=.006, split=.09, seg=L3(6, 1, 1))
    kf_beam(mb, R, (.045, 0, 1.45), (.345, 0, 1.815), .070, .062, HERB_WOOD, bev=.012)
    if C.lod == 0:
        f_pole(mb, R, (-.118, -.078, 1.86), (-.118, .082, 1.86), .013, .010, '#C08A54', n=6, seg=2, knots=0)
        for x, z in ((.105, 1.525), (.290, 1.752)):
            for sg in (-1, 1):
                f_pole(mb, R, (x, sg*.020, z), (x, sg*.040, z), .012, .011, '#C08A54', n=6, seg=1, knots=0)
        for sg in (-1, 1):                                                                       # caviglie nel palo
            f_pole(mb, R, (0, sg*.05, 1.925), (0, sg*.080, 1.925), .013, .012, '#C08A54', n=6, seg=1, knots=0)
    kf_coil(mb, 0, 0, 1.755, .09, 3, .034, .017, CP_ROPE, .9, sq=.070)
    kf_coil(mb, 0, 0, .46, .09, 4, .034, .017, CP_ROPE, .4, sq=.070)
    if C.lod == 0:
        for e in (-1, 1):
            f_tube(mb, [(.02*e, -.088, .46), (.045*e, -.110, .44), (.040*e, -.104, .35)], .010, .008, col=CP_ROPE, n=5, k=3, reg=PLASTER)
        es_dome(mb, (0, -.086, .46), .027, CP_ROPE, (0, -1, 0), 8, .8)
    # lanterna: vetro identico a quello di sempre
    x, z0 = .46, 1.36
    top = z0+.290
    if C.lod == 0:
        f_tube(mb, [(x, -.060, 1.80), (x, -.060, 1.922), (x, .060, 1.922), (x, .060, 1.80), (x, -.060, 1.80)], .008, col=None, reg=IRON, n=4, k=1, caps=False, flat=1.8)
        f_tube(mb, [(x, 0, 1.80), (x, 0, 1.785)], .009, col=None, reg=IRON, n=5, k=1, caps=False)
        zt = 1.788
        for i in range(3):
            kf_link(mb, (x, 0, lerp(top+.022, zt-.012, i/2)), (zt-top)/2*1.02+.010, .026, 90*((i+1) % 2), .005)
    else:
        log_iron(mb, R, (x, 0, 1.82), (x, 0, top-.02))
    with put(mb, x, 0, z0):
        with tint(mb, '#F2A23E'):
            lathe(mb, [(.065, .02, 1), (.075, .2, 1)], FIRE, n=6)
        kf_cage(mb, .065, .020, .075, .200, .290, .80)
    # mazzo d'erbe a testa in giu' su un piolo
    if C.lod < 2:
        f_pole(mb, R, (0, -.05, 1.335), (0, -.135, 1.365), .012, .010, '#C08A54', n=6, seg=2, knots=0)
        for i in range(L3(9, 3, 0)):
            a = 6.2832*i/9
            f_tube(mb, [(.012*math.cos(a), -.118+.010*math.sin(a), 1.355), (.009*math.cos(a), -.118+.009*math.sin(a), 1.305), (.05*math.cos(a), -.125+.028*math.sin(a), 1.16)], .0045, .003, col='#8E8A44', n=3, k=2, reg=PLASTER, caps=False)
        f_tube(mb, [(.017*math.cos(a), -.118+.017*math.sin(a), 1.312) for a in (6.2832*i/8 for i in range(9))], .008, col='#B4543A', n=5, k=1, reg=PLASTER, caps=False, closed=True)
        for _ in range(L3(52, 16, 0)):                                                            # foglie: rombi piegati, stessa superficie dell'erba
            a, q, z = R.uniform(0, 6.2832), math.sqrt(R.random()), R.uniform(1.10, 1.25)
            o = Vector((math.cos(a), math.sin(a)*.65, 0))
            b = Vector((0, -.124, z))+o*.050*q*(1.45-z)*3
            d = (o*R.uniform(.25, .9)+Vector((0, 0, -1))).normalized()
            w, l, rg, k = d.cross(o).normalized()*R.uniform(.013, .019)*L3(1, 1.7, 1), R.uniform(.065, .10)*L3(1, 1.3, 1), BLADES[R.choice((0, 2, 2))], R.uniform(.72, 1.05)
            mb.add([b, b+d*l*.45+w, b+d*l, b+d*l*.45-w], [(0, 1, 2), (0, 2, 3)], [uv(rg, .5, .2), uv(rg, .9, .5), uv(rg, .5, .95), uv(rg, .1, .5)], [.62*k, .95*k, k, .85*k], mat=1, smooth=False)
    # rincalzo di pietre, muschio, felce
    for i in range(7):
        p = polar(.185 if i % 2 else .205, 360*i/7+20)
        s = R.uniform(.85, 1.15)
        hb_rock(mb, R, (p.x, p.y, .028), (.19*s, .165*s, .135*s), R.choice(HB_STONE), 51*i, p=3, n=L3(9, 6, 5), m=L3(5, 3, 3))
    hb_moss_patch(mb, R, 0, -.15, .085, .17, .06, 7, .045)
    fern(mb, R, -.22, .12, 0, .30, 5)
    cp_grass(mb, R, [(.24, -.18), (-.26, -.12), (.10, .28), (.30, .16)], .45)
    return mb, []


# ====================================================================== ringhiera rossa
RAIL_RED, RAIL_DARK, RAIL_BRZ = '#A8402C', '#96382A', '#B89050'


def y_mountain_red_rail(R):
    """Modulo da 3 m: due montanti laccati su dado di pietra, puntali a cipolla di bronzo, corrimano consumato dalle mani, traverso e croci a mezzo legno.
    Estremi uguali a prima: montanti a x = +-1,45, corrimano fino a +-1,50, stesse quote."""
    mb = MB()
    es_anchor(mb, R)
    for x in (-1.45, 1.45):
        v0 = len(mb.v)
        kf_board(mb, R, (x, 0, .494), (.17, .17, 1.288), 2, RAIL_RED, bev=.018, wear=.005, seg=L3(9, 1, 1), tone=R.uniform(.95, 1.02))
        kf_damp(mb, v0, .12, .42, .70)
        es_block(mb, R, (x, 0, .035), (.34, .34, .17), '#8A8E9A', R.uniform(-8, 8), .06, bev=.026)
        es_block(mb, R, (x, 0, .135), (.255, .255, .050), '#9A9EA8', R.uniform(-3, 3), .03, bev=.012)
        es_block(mb, R, (x, 0, 1.118), (.188, .188, .064), RAIL_BRZ, 0, 0, bev=.010)
        with put(mb, x):
            es_rev(mb, [(.088, 1.150, .75), (.090, 1.166, 1.1), (.062, 1.176, .80), (.056, 1.190, .72), (.086, 1.206, .95), (.098, 1.232, 1.08), (.084, 1.262, 1.12), (.046, 1.286, 1.1), (.016, 1.300, 1.1), (0, 1.310, 1.15)] if C.lod == 0 else [(.088, 1.15, .8), (.058, 1.18, .8), (.098, 1.232, 1.08), (0, 1.31, 1.15)], L3(14, 8, 5), RAIL_BRZ, smooth=True)
        kf_chips(mb, R, (x, 0, .55), (.17, .17, .95), 0, 9)
        if C.lod == 0:
            for sg in (-1, 1):
                for dx in (-.055, .055):
                    es_dome(mb, (x+dx, sg*.094, 1.118), .0095, '#D8B878', (0, sg, 0), 6, .6)
    # corrimano: dorso piu' chiaro dove passano le mani; traverso e montantino
    kf_board(mb, R, (0, 0, 1.02), (3.0, .13, .10), 0, '#B8462E', bev=.022, wear=.007, seg=L3(18, 1, 1), tone=1.02)
    kf_board(mb, R, (0, 0, .46), (2.9, .09, .09), 0, RAIL_DARK, bev=.012, wear=.006, seg=L3(14, 1, 1), tone=.98)
    kf_board(mb, R, (0, 0, .74), (.10, .11, .56), 2, RAIL_RED, bev=.012, wear=.004, tone=1.)
    kf_chips(mb, R, (0, 0, 1.02), (2.5, .13, .10), 0, 26)
    kf_chips(mb, R, (0, 0, .46), (2.4, .09, .09), 0, 12)
    for c in (-1, 1):
        x0, x1 = (-1.365, -.05) if c < 0 else (.05, 1.365)
        for e, (za, zb) in ((-1, (.505, .970)), (1, (.970, .505))):                              # le due aste si scavalcano a mezzo legno
            kf_beam(mb, R, (x0-.01, e*.011, za+.012*(-e)*-1), (x1+.01, e*.011, zb), .058, .046, RAIL_RED, bev=.009, seg=L3(6, 1, 1), tone=.97+.04*e)
        xm = (x0+x1)/2
        if C.lod == 0:
            for sg in (-1, 1):
                es_dome(mb, (xm, sg*.031, .7375), .040, RAIL_BRZ, (0, sg, 0), 10, .28)
                es_dome(mb, (xm, sg*.040, .7375), .015, '#D8B878', (0, sg, 0), 7, .8)
        # fascette di bronzo dove corrimano e traverso entrano nei montanti
        for z, d, h in ((1.02, .142, .112), (.46, .102, .102)):
            if C.lod < 2:
                es_block(mb, R, (c*1.335, 0, z), (.042, d, h), RAIL_BRZ, 0, 0, bev=.004)
            if C.lod == 0:
                for sg in (-1, 1):
                    es_dome(mb, (c*1.335, sg*d/2, z), .009, '#D8B878', (0, sg, 0), 6, .6)
    if C.lod == 0:
        for sg in (-1, 1):                                                                       # caviglie del montantino
            for z in (.505, .975):
                es_dome(mb, (0, sg*.055, z), .012, '#6E2A20', (0, sg, 0), 6, .5)
        for x in (-1.45, 1.45):
            hb_moss_patch(mb, R, x-.06, -.15, .06, .10, .03, 3, .035)
    pts = [(-1.72, -.12), (-1.30, .20), (-1.62, .18), (-1.02, -.22), (-.52, .22), (-.30, -.26), (.18, -.20), (.45, .24), (.80, -.22), (1.24, .20), (1.66, -.18), (1.62, .16)]
    tufts(mb, R, pts, .62)
    return mb, []


FINE_KIT.update({"scarecrow": f_warm(y_scarecrow, rest=(1.04, .84, .66)), "marsh_lamp_post": y_marsh_lamp_post, "forest_herb_lamp": y_forest_herb_lamp, "mountain_red_rail": y_mountain_red_rail})
