# ---------- campi e orti di Hollow Plains: gli oggetti che nel livello erano ancora scatole
def leaf(mb, p, d, L, w, col, k=1., cup=.25, droop=.35, up=None):
    """Foglia larga: lamina a sei facce con la costa incavata e l'orlo chiaro, terza superficie (doppia faccia, niente contorno)."""
    d = d.normalized(); s_ = d.cross(up or Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); n = s_.cross(d); o = getattr(mb, 't', None); mb.t = None; vs, cs = [], []
    R_ = ((0, .16), (.24, .86), (.58, 1.04), (.86, .72), (1., .22)) if C.lod == 0 else ((0, .15), (.55, 1.), (1., .3))
    for t, q in R_:
        c = p+d*L*t+n*L*(.22*math.sin(t*2.6))-Vector((0, 0, L*droop*t*t))
        for sg in (-1, 0, 1): vs.append(c+s_*w*q*sg+n*w*cup*abs(sg)*q); cs.append(tuple(z*k*(.62+.42*t+(.14 if sg else -.10)) for z in col))
    m = len(R_)-1; mb.add(vs, [(j*3+i, j*3+i+1, j*3+i+4, j*3+i+3) for j in range(m) for i in range(2)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o
def bale_block(mb, R, w, d, h, col='#E3C783'):
    """Balla pressata: blocco gonfio a strati, paglia che spunta dalle teste e due giri di spago."""
    nx, ny, nz = L3(10, 5, 2), L3(6, 3, 1), L3(7, 3, 1); sd = R.uniform(0, 90); S = (w/2, d/2, h/2)
    def P(x, y, z):
        q = 1-.10*(abs(x)**6*abs(z)**6+abs(y)**6*abs(z)**6+abs(x)**6*abs(y)**6); b = .035*n3((x*3+sd, y*3, z*4), 1.)*(C.lod < 2); pin = .035*sum(math.exp(-((x-c)*7)**2) for c in (-.5, .5))
        return Vector((x*S[0]*q*(1+b), y*S[1]*(q-pin)*(1+b*1.5), h/2+z*S[2]*(q-pin)*(1+b)))
    for ax, sg in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)):
        a, b = ((ny, nz), (nx, nz), (nx, ny))[ax]; vs, us, cs = [], [], []
        for j in range(b+1):
            for i in range(a+1):
                u, v = 2*i/a-1, 2*j/b-1; p = ((sg, u, v), (u, sg, v), (u, v, sg))[ax]; vs.append(P(*p)); us.append(uv(THATCH, tri_wave(i/a*1.3+sd), tri_wave(j/b*.9))); cs.append((.80+.30*n3((p[0]*2+sd, p[1]*2, p[2]*9), 1.)+.10*p[2])*(1. if ax else .86))
        fl = (sg > 0) == (ax != 1)
        with tint(mb, col): mb.add(vs, [f if fl else f[::-1] for f in ((j*(a+1)+i, j*(a+1)+i+1, (j+1)*(a+1)+i+1, (j+1)*(a+1)+i) for j in range(b) for i in range(a))], us, cs)
    cs_ = [hx(c) for c in ('#E2BE66', '#C99C46', '#EBCF86', '#B98A3C')]
    for _ in range(L3(230, 50, 0)):                                                               # steli distesi sulle facce e ciuffi sulle teste
        f = R.random()
        if f < .40: sg = R.choice((-1, 1)); p = P(sg, R.uniform(-.9, .9), R.uniform(-.9, .9)); v = Vector((sg*R.uniform(.5, 1.4), R.gauss(0, .5), R.gauss(-.1, .5))); l = R.uniform(.05, .13)
        elif f < .72: sg = R.choice((-1, 1)); p = P(R.uniform(-.95, .95), sg, R.uniform(-.9, .9))+Vector((0, sg*.006, 0)); v = Vector((R.choice((-1, 1)), sg*R.uniform(.0, .16), R.gauss(0, .3))); l = R.uniform(.12, .28)
        else: p = P(R.uniform(-.95, .95), R.uniform(-.95, .95), 1)+Vector((0, 0, .006)); v = Vector((R.gauss(0, 1), R.gauss(0, .5), R.uniform(.02, .20))); l = R.uniform(.12, .26)
        lam(mb, p, v, l, L3(.006, .014, .02), R.choice(cs_), R.uniform(.85, 1.2), up=Vector((0, 1, .2)) if f < .72 else None)
    if C.lod < 2:
        for c in (-.5, .5): cord(mb, [P(c, *q)+Vector((0, q[0]*.012, q[1]*.012)) for q in ((-1, -.95), (-1, 0), (-1, .95), (-.5, 1), (0, 1), (.5, 1), (1, .95), (1, 0), (1, -.95))], .013, '#8A6A42')
def loose_straw(mb, R, x, y, rx, ry, k):
    for _ in range(L3(k, k//4, 0)): a = R.uniform(0, 6.28); q = math.sqrt(R.random()); lam(mb, Vector((x+math.cos(a)*q*rx, y+math.sin(a)*q*ry, .012)), Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(0, .25))), R.uniform(.10, .26), .007, hx(R.choice(('#E2BE66', '#C99C46', '#EBCF86'))), R.uniform(.8, 1.1))
def straw_mound(mb, R, x, y, r, h):
    """Mucchietto di paglia sciolta: cupola bassa a trama di paglia coperta di steli."""
    with put(mb, x, y, 0), tint(mb, '#E3C783'): lathe(mb, [(r, -.03, .7), (r*.8, h*.45, .9), (r*.4, h*.9, 1), (0, h, 1.05)], THATCH, n=L3(12, 8, 5), wob=.2)
    for _ in range(L3(150, 30, 0)): a, q = R.uniform(0, 6.28), math.sqrt(R.random()); v = a+R.gauss(0, 1.1); lam(mb, Vector((x+math.cos(a)*q*r*1.1, y+math.sin(a)*q*r*1.1, h*max(0, 1-q*q)+.01)), Vector((math.cos(v), math.sin(v), R.uniform(-.25, .25))), R.uniform(.10, .24), .007, hx(R.choice(('#E2BE66', '#D0A650', '#EBCF86'))), R.uniform(.8, 1.15))
def spoked(mb, R, r, w, k=8):
    """Ruota leggera nel piano XZ: cerchio, razze e mozzo."""
    n = L3(18, 12, 8)
    for q0, q1, y0, y1, fl in ((r, r, -w, w, 1), (r*.78, r*.78, -w, w, 0), (r*.78, r, -w, -w, 1), (r*.78, r, w, w, 0)):
        P_ = [(Vector((math.cos(a)*q0, y0, math.sin(a)*q0)), Vector((math.cos(a)*q1, y1, math.sin(a)*q1))) for a in (6.28319*i/n for i in range(n+1))]
        for (a, b), (c, d) in zip(P_, P_[1:]): f = [a, b, d, c]; mb.add(f if fl else f[::-1], [(0, 1, 2, 3)], [uv(W_NAT[1], *t) for t in ((.1, .1), (.1, .4), (.4, .4), (.4, .1))], [R.uniform(.85, 1.1)]*4, smooth=False)
    for i in range(k): a = 6.28319*i/k; log(mb, R, (0, 0, 0), (math.cos(a)*r*.82, 0, math.sin(a)*r*.82), .017, .014, wob=.05, seg=1)
    with put(mb, 0, w*1.9, 0, 0, 90): lathe(mb, [(0, 0, .8), (.042, .0, 1), (.052, w*1.9, 1.05), (.042, w*3.8, 1), (0, w*3.8, .9)], W_NAT[0], n=L3(10, 7, 5))
def hay_bale(kind):
    def go(R):
        """Balla di fieno legata, 1,2 x 0,7 x 0,8 m. a = intera; b = piu' chiara, seduta di sbieco, con un angolo sfatto."""
        mb = MB()
        if kind == 'a': bale_block(mb, R, 1.18, .78, .68); loose_straw(mb, R, 0, 0, .85, .62, 60)
        else:
            with put(mb, 0, 0, .0, 4, 0, -1.5): bale_block(mb, R, 1.14, .74, .64, '#EBD49A')
            straw_mound(mb, R, .46, -.42, .36, .15)
            loose_straw(mb, R, .2, -.2, .85, .62, 90)
        return mb, [((-.59, -.39, 0), (.59, .39, .68), 'rot', 0)]
    return go
def split_log(mb, R, p, L, r, a, col):
    """Ceppo spaccato a spicchio, lungo Y: due facce di legno vivo e la corteccia."""
    k = L3(3, 2, 1); A = [a+q*1.75/k for q in range(k+1)]; vs = []; ry = R.uniform(-.03, .03)
    for y in (-L/2, L/2): vs += [Vector((p[0], p[1]+y+ry, p[2]))]+[Vector((p[0]+math.cos(t)*r, p[1]+y+ry, p[2]+math.sin(t)*r)) for t in A]
    n = len(A)+1; q = R.uniform(.88, 1.12)
    def f(ids, col_, rg, kk):
        P_ = [vs[i] for i in ids]
        with tint(mb, col_): mb.add(P_, [tuple(range(len(P_)))], [uv(rg, tri_wave(v.y*1.1+a), tri_wave((v.x+v.z)*2.2+a)) for v in P_], [kk*q]*len(P_), smooth=False)
    f([0, n, n+1, 1], '#C99A62', CLEAN, 1.05); f([n, 0, n-1, 2*n-1], '#B9854E', CLEAN, .92)
    for i in range(1, n-1): f([i, n+i, n+i+1, i+1], '#6A4E38', CLEAN, .8)
    f(list(range(n)), '#DDB47C', CLEAN, 1.15); f(list(range(n, 2*n))[::-1], '#DDB47C', CLEAN, 1.)
def firewood_stack(kind):
    def go(R):
        """Catasta di legna, 2 x 0,9 x 1 m. a = tondelli fra due paletti con stuoia di corteccia; b = legna spaccata col ceppo e l'accetta."""
        mb = MB(); D = .80; bk = ('#7A5B42', '#6A4E38', '#8A6A4C')
        if kind == 'a':
            for y in (-.24, .26): log(mb, R, (-1.0, y, .05), (1.0, y, .05), .055, wob=.12)
            r = .098; z = .10+r
            for q in range(5):
                k = 9-(q % 2)-(q == 4)*2
                for i in range(k):
                    x = (i-(k-1)/2)*.202+R.uniform(-.01, .01); rr = r*R.uniform(.86, 1.10)
                    with tint(mb, R.choice(bk)): log(mb, R, (x, -D/2+R.uniform(-.05, .05), z), (x+R.uniform(-.01, .01), D/2+R.uniform(-.05, .05), z), rr, rr*.95, wob=.10, seg=L3(2, 1, 1))
                z += .172
            for sg in (-1, 1): [log(mb, R, (sg*1.0, y, -.15), (sg*1.05, y, 1.06), .05, .04, wob=.14) for y in (-.26, .28)]
            if C.lod < 2: cord(mb, [Vector((-1.05, -.26, .98)), Vector((-.5, -.33, .985)), Vector((0, -.34, .975)), Vector((.5, -.33, .985)), Vector((1.05, -.26, .98))], .016)
        else:
            for q in range(6):
                x = -1.0+R.uniform(0, .06); z = .02+q*.135
                while x < .30-q*.03:
                    r = R.uniform(.13, .17); split_log(mb, R, (x+r*.5, R.uniform(-.04, .04), z+(.12 if R.random() < .4 else 0)), D*R.uniform(.88, 1.), r, R.choice((.25, .7, 3.6)) if R.random() < .85 else 5., 0); x += r*.92
            [log(mb, R, (-1.02, y, -.12), (-1.06, y, .92), .045, .038, wob=.14) for y in (-.25, .27)]
            with put(mb, .74, -.02, 0): bark_log(mb, R, (0, 0, -.06), (0, 0, .42), .25, .235, caps=(0, 1), col='#6A4E38', seg=L3(3, 2, 1))
            with put(mb, .72, -.05, .43, 28, 0, -38):                                             # accetta piantata
                with tint(mb, '#A87B4E'): log(mb, R, (0, 0, .02), (0, 0, .58), .017, .020, wob=.08)
                with tint(mb, '#8E9298'): mb.add([(-.02, -.018, -.02), (-.02, .018, -.02), (-.02, .018, .06), (-.02, -.018, .06), (.13, 0, -.05), (.13, 0, .08)], [(0, 4, 5, 3), (1, 2, 5, 4), (3, 5, 2), (0, 1, 4), (0, 3, 2, 1)], [uv(IRON, .3, .3), uv(IRON, .6, .3), uv(IRON, .6, .6), uv(IRON, .3, .6), uv(IRON, .8, .3), uv(IRON, .8, .6)], [.8, .8, .9, .9, 1.4, 1.4], smooth=False)
            for _ in range(L3(26, 9, 0)): a, q = R.uniform(0, 6.28), R.uniform(.28, .55); lam(mb, Vector((.74+math.cos(a)*q, math.sin(a)*q*.9, .015)), Vector((R.gauss(0, 1), R.gauss(0, 1), .15)), R.uniform(.05, .11), .018, hx('#DDB47C'), R.uniform(.8, 1.1))
            for x, y, a in ((.60, -.45, .7), (1.02, -.36, .25)): split_log(mb, R, (x, y+.12, .02), .5, .13, a, 0)
        return mb, [((-1.05, -.44, 0), ((1.05 if kind == 'a' else .32), .44, .95 if kind == 'a' else .85), 'rot', 0)]+([((.50, -.27, 0), (.98, .23, .43), 'rot', 0)] if kind == 'b' else [])
    return go
def farm_plough(R):
    """Aratro con avantreno: bure curva, vomere e coltro di ferro, versoio di legno, due stegole. Avanza verso +X; 2,3 x 1 x 0,8 m."""
    mb = MB(); w = '#8A6244'
    limb(mb, R, [(-.72, 0, .30), (-.35, 0, .52), (.20, 0, .62), (.75, 0, .52), (1.05, 0, .46)], lambda t: lerp(.070, .048, t), w, 9, .14, .07, .3, 3, W_NAT[0])
    with tint(mb, '#7A5438'): plank(mb, R, (-.32, 0, .06), (1.0, .12, .11)); beam_ = log(mb, R, (-.10, 0, .08), (-.02, 0, .60), .05, wob=.08); log(mb, R, (-.58, 0, .08), (-.66, 0, .40), .055, wob=.08)
    for sg in (-1, 1): limb(mb, R, [(-.52, sg*.05, .14), (-.72, sg*.14, .42), (-.98, sg*.24, .74), (-1.20, sg*.29, .90)], lambda t: lerp(.040, .030, t), '#A87B4E', 8, .14, .08, .3, sg*4, W_NAT[1])
    with tint(mb, '#7A5438'): log(mb, R, (-.80, -.20, .52), (-.80, .20, .52), .022, wob=.05)
    n = L3(7, 4, 2); vs, cs, us = [], [], []                                                      # versoio ricurvo
    for i in range(n+1):
        t = i/n
        for v in (0, .5, 1): vs.append(Vector((lerp(.22, -.50, t), -.065-.26*t**1.7-(.10*v*t), lerp(.05, .05, t)+v*lerp(.20, .34, t)))); us.append(uv(W_NAT[2], .1+.8*t, .1+.8*v)); cs.append(1.05-.25*v+.1*math.sin(i*2))
    F = [(i*3+j, i*3+j+1, (i+1)*3+j+1, (i+1)*3+j) for i in range(n) for j in range(2)]
    with tint(mb, '#96704A'): mb.add(vs, F, us, cs); mb.add([p+Vector((0, .022, 0)) for p in vs], [f[::-1] for f in F], us, [c*.8 for c in cs])
    def iron(P_, F_, k=1.):
        with tint(mb, '#7E8288'):
            for f in F_: mb.add([P_[i] for i in f], [tuple(range(len(f)))], [uv(IRON, .2+.6*(i % 2), .2+.3*(i//2)) for i in range(len(f))], [k*R.uniform(.9, 1.2)]*len(f), smooth=False)
    iron([(.62, 0, .015), (.16, -.17, .02), (.16, .06, .02), (.20, -.02, .15)], [(0, 3, 1), (0, 2, 3), (1, 3, 2), (0, 1, 2)], 1.25)          # vomere
    iron([(.42, -.014, .10), (.36, -.014, .68), (.30, -.014, .68), (.30, -.014, .12), (.42, .014, .10), (.36, .014, .68), (.30, .014, .68), (.30, .014, .12)], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)])   # coltro
    for sg in (-1, 1):
        with put(mb, .86, sg*.30, .27), tint(mb, '#A07248'): spoked(mb, R, .27, .024)
    with tint(mb, '#6A4A34'): log(mb, R, (.86, -.36, .27), (.86, .36, .27), .030, wob=.05); log(mb, R, (.86, 0, .27), (.86, 0, .50), .035, wob=.05)
    if C.lod < 2: cord(mb, [Vector((1.04, 0, .47)), Vector((1.10, .02, .30)), Vector((1.16, .05, .05)), Vector((1.24, .14, .02)), Vector((1.20, .24, .02))], .013, '#5E5A56'); wrap(mb, .86, 0, .50, .062, 3)
    for _ in range(L3(26, 9, 2)): blade(mb, R, (R.uniform(-.7, .9), R.uniform(-.35, .35), -.04), R.uniform(.10, .26), L3(.02, .04, .09), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .8)
    return mb, [((-.75, -.30, 0), (1.05, .30, .6), 'rot', 0)]
def pen_post(mb, R, x, y, h, lean=(0, 0)):
    """Palo storto spaccato con l'accetta, testa a becco, cordone al nodo."""
    p, q = Vector((x, y, -.35)), Vector((x+lean[0], y+lean[1], h))
    with tint(mb, R.choice(('#8A5F3E', '#7A5236', '#966A46'))): log(mb, R, p, q, .078, .066, wob=.22, seg=L3(3, 2, 1)); log(mb, R, q-Vector((0, 0, .03)), q+Vector((R.uniform(-.04, .04), R.uniform(-.04, .04), R.uniform(.09, .16))), .066, .018, wob=.2, seg=1)
def sheep_pen(R):
    """Recinto per pecore, 10 x 10 m, alto 1,2: pali storti, due correnti legati con la corda, cancello aperto a meta' del lato frontale (varco 2 m), paglia calpestata."""
    mb = MB(); A = 4.9; B = []
    def side(p, q):
        p, q = Vector((*p, 0)), Vector((*q, 0)); L = (q-p).length; k = max(1, round(L/2.0)); d = (q-p)/L; nrm = Vector((d.y, -d.x, 0)); P_ = []
        for i in range(k+1): h = R.uniform(1.0, 1.28); l = (R.gauss(0, .04), R.gauss(0, .04)); c = p+d*L*i/k; P_.append((c, l, h)); pen_post(mb, R, c.x, c.y, h, l) if i or (round(c.x, 2), round(c.y, 2)) not in seen else None; seen.add((round(c.x, 2), round(c.y, 2)))
        for (a, la, ha), (b, lb, hb) in zip(P_, P_[1:]):
            for z in (.42, .86):
                za, zb = z+R.uniform(-.07, .07), z+R.uniform(-.07, .07); pa, pb = a+Vector((la[0]*za, la[1]*za, za))+nrm*.09-d*.14, b+Vector((lb[0]*zb, lb[1]*zb, zb))+nrm*.09+d*.14
                with tint(mb, R.choice(('#A07248', '#8E6340', '#B08254'))): log(mb, R, pa, pb, .046, .038, wob=.16, seg=L3(3, 1, 1))
                if C.lod < 2: cord(mb, [a+Vector((0, 0, za))+nrm*q*.13+d*w*.07+Vector((0, 0, v)) for q, w, v in ((-.6, -1, .04), (1, -1, .06), (1.1, 1, -.05), (-.6, 1, -.04), (-.6, -1, .04))], .013)
            if R.random() < .4 and C.lod < 2: m = (a+b)/2; cord(mb, [a+nrm*.10+Vector((0, 0, .9)), m+nrm*.12+Vector((0, 0, .60)), b+nrm*.10+Vector((0, 0, .88))], .016)
        for _ in range(L3(round(L*9), round(L*3), round(L*.6))): t = R.random(); c = p+d*L*t+nrm*R.gauss(0, .12); blade(mb, R, (c.x, c.y, -.05), R.uniform(.18, .50), L3(.022, .045, .10), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .85)
        c = (p+q)/2; B.append(((min(p.x, q.x)-.1, min(p.y, q.y)-.1, 0), (max(p.x, q.x)+.1, max(p.y, q.y)+.1, 1.2), 'rot', 0))
    seen = set(); side((-A, -A), (-1.0, -A)); side((1.0, -A), (A, -A)); side((A, -A), (A, A)); side((A, A), (-A, A)); side((-A, A), (-A, -A))
    with put(mb, -.92, -A+.02, 0, 62):                                                            # cancello aperto verso l'interno
        with tint(mb, '#A07248'): [plank(mb, R, (.95, 0, z), (1.78, .05, .11)) for z in (.22, .52, .82, 1.06)]; [plank(mb, R, (x, -.045, .63), (.10, .045, 1.02)) for x in (.12, .95, 1.78)]; plank(mb, R, (.95, .045, .64), (1.85, .04, .09), Matrix.Rotation(-.46, 4, 'Y'))
        if C.lod < 2: [cord(mb, [Vector((math.cos(a)*.10-.02, math.sin(a)*.10, z+.02*math.sin(a*2))) for a in (k*.7854 for k in range(9))], .015) for z in (.25, .98)]
    c, s = math.cos(math.radians(62)), math.sin(math.radians(62)); u, v = -.92*c+(-A+.02)*s, .92*s+(-A+.02)*c; B.append(((u, v-.07, 0), (u+1.88, v+.07, 1.15), 'rot', 62))
    loose_straw(mb, R, 0, 0, 3.6, 3.6, 260); loose_straw(mb, R, .2, -3.6, 1.4, 1.3, 140)
    return mb, B
def garden_bed(mb, R, rows=3, col='#6E4A30'):
    """Porche dell'orto, 4 x 2,4 m: solchi in rilievo, zolle, sassolini e un bordo basso di vimini intrecciati."""
    nx, ny = L3(26, 12, 5), L3(18, 10, 5); X, Y = 1.92, 1.12; sd = R.uniform(0, 90); vs, us, cs = [], [], []; f = lambda y: math.cos(y/(2*Y)*rows*2*math.pi+(math.pi if rows % 2 == 0 else 0))
    g = lambda x, y: (.105+.060*f(y)+.035*n3((x*3+sd, y*3, 0), 1.))*min(1, (1.02-abs(x)/X)*8, (1.02-abs(y)/Y)*6)-.02
    for j in range(ny+1):
        for i in range(nx+1): x, y = lerp(-X, X, i/nx), lerp(-Y, Y, j/ny); vs.append(Vector((x, y, g(x, y)))); us.append(uv(S_PAINT[2], tri_wave(x*.45+sd), tri_wave(y*.45))); cs.append(.80+.22*f(y)+.25*n3((x*6+sd, y*6, 3), 1.))
    with tint(mb, col): mb.add(vs, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], us, cs)
    for _ in range(L3(22, 6, 0)):
        x, y = R.uniform(-1.8, 1.8), R.uniform(-1., 1.); s_ = R.uniform(.03, .08)
        with tint(mb, R.choice(('#7A5438', '#5E4028', '#8F8C84'))): boulder(mb, R, (x, y, g(x, y)-.01), (s_*1.3, s_, s_*.8), rough=.2)
    for (ax, ay), (bx, by) in (((-2, -1.2), (2, -1.2)), ((2, -1.2), (2, 1.2)), ((2, 1.2), (-2, 1.2)), ((-2, 1.2), (-2, -1.2))):
        L = math.hypot(bx-ax, by-ay); k = round(L/L3(.4, .8, 1.3)); d = Vector((bx-ax, by-ay, 0))/L; nr = Vector((d.y, -d.x, 0)); a = Vector((ax, ay, 0))
        with tint(mb, '#8A6244'): [log(mb, R, a+d*L*i/k-Vector((0, 0, .08)), a+d*L*i/k+Vector((R.gauss(0, .01), R.gauss(0, .01), R.uniform(.20, .28))), .020, .015, wob=.1, seg=1) for i in range(k)]
        for q in range(L3(4, 2, 1)): limb(mb, R, [a+d*L*i/(2*k)+nr*(.022*(1 if (i//2+q) % 2 else -1) if i % 2 == 0 else 0)+Vector((0, 0, .035+q*L3(.045, .08, .1)+R.uniform(-.006, .006))) for i in range(2*k+1)], lambda t: L3(.017, .034, .07), R.choice(('#A87B4E', '#96704A', '#B88C5C')), L3(5, 5, 7), .22, .05, .2, q)
    return g
GREENS = ('#7FA05A', '#6B8F4E', '#8FB06A', '#5E8A62')
def garden_cabbage(R):
    """Orto dei cavoli: tre file di cespi verdi e viola, foglie larghe aperte attorno al cuore."""
    mb = MB(); g = garden_bed(mb, R)
    for y in (-.75, 0, .75):
        pur = y == 0
        for i in range(7):
            if R.random() < .08: continue
            x = -1.62+.54*i+R.uniform(-.05, .05); yy = y+R.uniform(-.04, .04); s_ = R.uniform(.80, 1.12); c = hx(R.choice(('#8A5A84', '#7A4E7C') if pur else ('#8DB476', '#7CA66A', '#A0BF7E'))); o = Vector((x, yy, g(x, yy)+.03)); a0 = R.uniform(0, 6)
            for q in range(L3(8, 5, 4)): a = a0+q*2.4; d = Vector((math.cos(a), math.sin(a), R.uniform(.25, .7))); leaf(mb, o+Vector((math.cos(a), math.sin(a), 0))*.03, d, R.uniform(.20, .27)*s_, .12*s_, c, R.uniform(.75, 1.05), .30, .45)
            for q in range(L3(6, 3, 0)): a = a0+1+q*2.4; d = Vector((math.cos(a)*.55, math.sin(a)*.55, 1)); leaf(mb, o+Vector((math.cos(a), math.sin(a), .4))*.05, d, .17*s_, .10*s_, c, R.uniform(1.05, 1.25), .5, -.10)
            with tint(mb, '#7A4E7C' if pur else '#B4CC8E'): lathe(mb, [(.0, 0, .7), (.075*s_, .03, .8), (.095*s_, .09, 1), (.06*s_, .155*s_, 1.1), (0, .175*s_, 1.15)], PLASTER, tuple(o), n=L3(9, 6, 4), wob=.06)
    return mb, []
def garden_beans(R):
    """Orto dei fagioli: capanne di pertiche legate in cima, tralci a spirale, foglie a cuore, baccelli e fiori rossi. Alto 1,7 m."""
    mb = MB(); g = garden_bed(mb, R, 2)
    for x in (-1.45, -.48, .48, 1.45):
        for y in (-.58, .58):
            top = Vector((x+R.gauss(0, .03), y+R.gauss(0, .03), R.uniform(1.42, 1.58))); a0 = R.uniform(0, 1.5)
            for q in range(4):
                a = a0+q*1.5708; b = Vector((x+math.cos(a)*.30, y+math.sin(a)*.30, -.05)); e = top+(top-b).normalized()*R.uniform(.10, .20)
                with tint(mb, R.choice(('#A87B4E', '#96704A', '#B88C5C'))): log(mb, R, b, e, .014, .010, wob=.1, seg=L3(2, 1, 1))
                h = R.uniform(.72, 1.0); P_ = [b.lerp(top, t*h)+Vector((math.cos(t*22+q), math.sin(t*22+q), 0))*.028 for t in (i/12 for i in range(13))]
                if C.lod == 0: limb(mb, R, P_, lambda t: .006, '#6B8F4E', 4, .11, .02, 0, q)
                for i in range(L3(19, 9, 4)):
                    t = R.random(); p = b.lerp(top, t*h); v = R.uniform(0, 6.28); d = Vector((math.cos(v), math.sin(v), R.uniform(-.3, .35))); leaf(mb, p, d, R.uniform(.08, .14)*L3(1, 1.4, 2.), .050*L3(1, 1.4, 2.), hx(R.choice(('#6B8F3E', '#7FA048', '#567C38'))), R.uniform(.75, 1.15), .15, .7)
                for i in range(L3(4, 1, 0)): p = b.lerp(top, R.uniform(.3, .95)*h); v = R.uniform(0, 6.28); d = Vector((math.cos(v), math.sin(v), 0))*.06; lam(mb, p+d, Vector((d.x, d.y, -.7)), R.uniform(.10, .16), .011, hx('#A6BE62'), 1.05)
                for i in range(L3(3, 1, 0)): p = b.lerp(top, R.uniform(.4, 1.)*h); v = R.uniform(0, 6.28); d = Vector((math.cos(v), math.sin(v), .3)); [lam(mb, p+d*.06, d+Vector((R.gauss(0, .6), R.gauss(0, .6), R.gauss(0, .5))), .035, .014, hx('#D8503A'), 1.1) for _ in range(3)]
            if C.lod < 2: wrap(mb, top.x, top.y, top.z, .030, 3)
    return mb, []
def gourd(mb, R, p, s, col):
    """Zucca a costole, schiacciata, col picciolo ricurvo."""
    n = L3(24, 12, 7); m = L3(7, 4, 3); a0 = R.uniform(0, 6); vs, cs, us = [], [], []; fl = R.uniform(.62, .82)
    for j in range(m+1):
        t = -math.pi/2+math.pi*j/m
        for i in range(n+1): a = 6.2832*(i % n)/n; rb = 1-.13*(1-abs(math.sin(a*4)))**1.5*(C.lod < 2); r = s*math.cos(t)*rb; vs.append(p+Vector((math.cos(a+a0)*r, math.sin(a+a0)*r, s*fl*(1+math.sin(t))-.12*s*(j == m)))); cs.append((.55+.5*rb*rb)*(.82+.2*j/m)*(1+.12*n3((math.cos(a)*2, math.sin(a)*2, t+a0), 1.))); us.append(uv(PLASTER, tri_wave(2*i/n), j/m))
    with tint(mb, col): mb.add(vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], us, cs)
    if C.lod < 2: c = p+Vector((0, 0, s*fl*2-.14*s)); a = R.uniform(0, 6.28); limb(mb, R, [c, c+Vector((0, 0, s*.28)), c+Vector((math.cos(a)*s*.25, math.sin(a)*s*.25, s*.42))], lambda t: lerp(.13, .08, t)*s, '#8A8A4A', 6, .05, .15, .5, 1)
def garden_squash(R):
    """Orto delle zucche: frutti arancio, verdi e crema fra grandi foglie su gambo, viticci e fiori gialli."""
    mb = MB(); g = garden_bed(mb, R, 2)
    G = [(-1.45, -.55, .21, '#D9782C'), (-.72, -.42, .15, '#C9641F'), (.12, -.62, .24, '#E08A34'), (.95, -.40, .17, '#8A9A58'), (1.52, -.68, .19, '#D9782C'), (-1.20, .50, .18, '#E4CF9C'), (-.30, .62, .20, '#D06C24'), (.62, .45, .16, '#D9782C'), (1.38, .58, .23, '#E08A34')]
    for x, y, s_, c in G: gourd(mb, R, Vector((x, y, g(x, y)-.02)), s_*R.uniform(.9, 1.1), c)
    for y in (-.56, .56):
        P_ = [Vector((x, y+.20*math.sin(x*2.3+y*5), 0)) for x in (-1.8, -1.1, -.4, .3, 1.0, 1.75)]; P_ = [p+Vector((0, 0, g(p.x, p.y)+.03)) for p in P_]
        if C.lod < 2: limb(mb, R, P_, lambda t: .013, '#6B8F4E', 5, .16, .05, .3, y)
        for i in range(L3(34, 18, 9)):
            x = R.uniform(-1.8, 1.8); yy = y+R.gauss(0, .24)
            if any((x-a)**2+(yy-b)**2 < (s_*.75)**2 for a, b, s_, _ in G): continue
            b = Vector((x, yy, g(x, max(-1.1, min(1.1, yy))))); h = R.uniform(.12, .34); v = R.uniform(0, 6.28); d = Vector((math.cos(v), math.sin(v), R.uniform(.0, .3))); p = b+Vector((d.x*.05, d.y*.05, h)); s_ = R.uniform(.85, 1.25)*L3(1, 1.25, 1.6)
            lam(mb, b, p-b, (p-b).length*1.1, .010, hx('#7FA05A'), .8, up=Vector((d.y, -d.x, .1))); leaf(mb, p-d*.10*s_, d, .24*s_, .15*s_, hx(R.choice(('#5E8240', '#6F9449', '#4F7238'))), R.uniform(.8, 1.15), .20, .40)
        for i in range(L3(5, 3, 0)):
            x = R.uniform(-1.7, 1.7); yy = y+R.gauss(0, .2); p = Vector((x, yy, g(x, max(-1.1, min(1.1, yy)))+R.uniform(.14, .26))); [lam(mb, p, Vector((math.cos(a), math.sin(a), .9)), .11, .032, hx('#F0B428'), 1.1) for a in (k*1.2566 for k in range(5))]
    return mb, []
def garden_herbs(R):
    """Orto delle erbe: lavanda, salvia, rosmarino, timo e calendule a ciuffi, con le targhette di legno."""
    mb = MB(); g = garden_bed(mb, R)
    K = ('lavanda', 'salvia', 'calendula', 'rosmarino', 'timo', 'lavanda')
    for r_, y in enumerate((-.75, 0, .75)):
        for i in range(8):
            kd = K[(i//2+r_*2) % 6]; x = -1.64+.468*i+R.uniform(-.06, .06); yy = y+R.uniform(-.05, .05); o = Vector((x, yy, g(x, yy))); s_ = R.uniform(.85, 1.15); k = L3(1, .45, .22); w = L3(1, 1.6, 2.6)
            if kd in ('lavanda', 'rosmarino'):
                for _ in range(round((46 if kd == 'lavanda' else 60)*k)):
                    a, q = R.uniform(0, 6.28), R.uniform(0, .45); d = Vector((math.cos(a)*q, math.sin(a)*q, 1)).normalized(); l = R.uniform(.20, .36)*s_; b = o+Vector((math.cos(a), math.sin(a), 0))*R.uniform(0, .10); lam(mb, b, d, l, .009*w, hx('#8FA08A' if kd == 'lavanda' else '#4F7050'), R.uniform(.8, 1.1), up=Vector((math.sin(a), 1, .1)))
                    if kd == 'lavanda': lam(mb, b+d*l*.80, d, .10*s_, .017*w, hx(R.choice(('#8A6CC0', '#7A5CB0', '#A084D0'))), R.uniform(.9, 1.15), up=Vector((math.cos(a*3), math.sin(a*3), .1)))
            elif kd in ('salvia', 'calendula'):
                for _ in range(round(30*k)): a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), R.uniform(.2, 1.6))); leaf(mb, o+Vector((math.cos(a)*.03, math.sin(a)*.03, R.uniform(0, .10))), d, R.uniform(.11, .19)*s_*w**.5, .034*w**.5, hx('#9DB08E' if kd == 'salvia' else '#6F9A48'), R.uniform(.75, 1.15), .15, .35)
                if kd == 'calendula':
                    for _ in range(L3(6, 3, 2)):
                        a = R.uniform(0, 6.28); p = o+Vector((math.cos(a)*.11, math.sin(a)*.11, R.uniform(.18, .27))); c = hx(R.choice(('#F08A24', '#F4A82E'))); [lam(mb, p, Vector((math.cos(b), math.sin(b), .25)), .055*w**.5, .016*w, c, 1.1) for b in (z*6.2832/L3(9, 5, 3) for z in range(L3(9, 5, 3)))]
            else:
                for _ in range(round(70*k)): a, q = R.uniform(0, 6.28), .20*math.sqrt(R.random())*s_; p = o+Vector((math.cos(a)*q, math.sin(a)*q, .09*(1-(q/.22)**2))); lam(mb, p, Vector((math.cos(a)*q*5, math.sin(a)*q*5, 1)), R.uniform(.04, .08), .016*w, hx(R.choice(('#7C9460', '#93A874', '#B08AB8') if R.random() < .5 else ('#7C9460', '#6B8450'))), R.uniform(.8, 1.15))
        if C.lod < 2:
            with put(mb, -1.86, y+.02, .02, R.uniform(-12, 12), 0, R.uniform(-6, 6)), tint(mb, '#B88C5C'): plank(mb, R, (0, 0, .13), (.035, .02, .30)); plank(mb, R, (0, -.02, .25), (.17, .018, .09), bev=.006)
    return mb, []
def wayside_shrine(R):
    """Edicola del viandante, 0,8 x 0,6 x 1,45 m: basamento di conci, due ritti intagliati, tettuccio d'assi col prato sopra, coppa di bronzo, nastri e spighe."""
    mb = MB()
    for q, (w, d) in enumerate(((.84, .64), (.76, .56), (.80, .60))):
        k = 2 if q < 2 else 1; [worn(mb, R, ((i-(k-1)/2)*w/k, 0, .16*(q+1)-(.02 if q < 2 else .05)), (w/k-.004, d, .165 if q < 2 else .12), R.uniform(-1.5, 1.5), rough=.03) for i in range(k)]
    z0 = .42
    for sg in (-1, 1):
        with tint(mb, '#7A5236'): log(mb, R, (sg*.29, .10, z0), (sg*.31, .10, 1.12), .046, .042, wob=.12, seg=L3(3, 2, 1)); log(mb, R, (sg*.31, .10, .86), (sg*.12, .10, 1.10), .028, wob=.08)
        wrap(mb, sg*.302, .10, .72, .052, 3)
    with tint(mb, '#96704A'): [plank(mb, R, (x, .20, .42+h/2), (.115, .035, h), long=2) for x, h in ((-.24, .72), (-.12, .79), (0, .87), (.12, .79), (.24, .72))]
    a = 35
    with tint(mb, '#7A5236'): log(mb, R, (0, -.36, 1.325), (0, .36, 1.325), .038, wob=.1); [log(mb, R, (sg*.40, .10, 1.09), (0, .10, 1.32), .036, wob=.1) for sg in (-1, 1)]; log(mb, R, (-.36, .10, 1.10), (.36, .10, 1.10), .036, wob=.08)
    for sg in (-1, 1):
        with put(mb, sg*.23, 0, 1.235, 0, 0, sg*a):
            with tint(mb, '#8A6244'): [plank(mb, R, (0, y, 0), (.56, .172, .035), bev=.008) for y in (-.27, -.09, .09, .27)]
        for i in range(L3(7, 4, 2)):
            for j in range(L3(4, 2, 1)): t = (j+.5)/L3(4, 2, 1); moss(mb, R, (sg*lerp(.43, .03, t), lerp(-.33, .33, (i+.5)/L3(7, 4, 2)), lerp(1.12, 1.385, t)), R.uniform(.07, .10)*L3(1, 1.6, 2.4), R.choice(('#8A9440', '#A89A48', '#6F7F3A')), flat=.36, fuzz=.9)
        for _ in range(L3(60, 18, 4)): t, y = R.random(), R.uniform(-.34, .34); blade(mb, R, (sg*lerp(.46, .0, t), y, lerp(1.11, 1.38, t)), R.uniform(.08, .20), L3(.014, .028, .06), R.uniform(.5, 1.2), (0 if sg > 0 else 3.14)+R.gauss(0, .7), R.choice((1, 1, 0)), .9)
    with tint(mb, '#B8863A'): lathe(mb, [(0, 0, .6), (.055, 0, .8), (.03, .03, .9), (.05, .055, .9), (.12, .10, 1.1), (.13, .15, 1.3), (.115, .145, .8), (.06, .09, .55), (0, .08, .5)], IRON, (0, -.06, z0), n=L3(14, 9, 5))
    for sg in (-1, 1):
        for _ in range(L3(9, 4, 0)): p = Vector((sg*.21+R.gauss(0, .02), -.02+R.gauss(0, .02), z0+.01)); d = Vector((sg*.22+R.gauss(0, .16), .25+R.gauss(0, .1), 1)); l = R.uniform(.22, .32); lam(mb, p, d, l, .005, hx('#D9B25A'), .9, up=Vector((0, 1, .1))); lam(mb, p+d.normalized()*l*.85, d, .085, .014, hx('#E8C870'), 1.1, up=Vector((0, 1, .1)))
    for q, (x, l) in enumerate(((-.33, .42), (-.27, .28), (.33, .36))): ribbon(mb, R, [(x, .045, 1.04), (x+.02, .02, 1.04-l*.5), (x-.02, .04, 1.04-l)], .055, NASTRI[(q*2) % 5])
    if C.lod == 0:
        for x, h in ((-.10, .10), (.12, .07)):
            with put(mb, x*1.7, -.16, z0): 
                with tint(mb, '#EBDDB8'): lathe(mb, [(.022, 0, .8), (.021, h*.9, 1), (.012, h, 1.05), (0, h-.01, .9)], PLASTER, n=7)
    for x, y, s_ in ((-.48, -.22, .20), (.50, .12, .24), (.40, -.36, .13)):
        with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.05), (s_*1.25, s_, s_*.7), rough=.15)
    for _ in range(L3(46, 15, 3)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.52, math.sin(a)*.42, -.04), R.uniform(.14, .38), L3(.02, .04, .10), R.uniform(.3, 1.), a, 1, .85)
    return mb, [((-.42, -.32, 0), (.42, .32, .45), 'rot', 0), ((-.35, .04, .45), (.35, .24, 1.4), 'rot', 0)]
def bones(kind):
    def go(R):
        """Ossa sbiancate della pianura. a = cassa toracica mezza sepolta, come nella tavola degli elementi; b = cranio di bue, vertebre e ossa sparse."""
        mb = MB(); col = '#E6D9BC'
        if kind == 'a':
            S = lambda t: Vector((lerp(-.78, .72, t), .05*math.sin(t*4), .10+.42*math.sin(.35+t*2.3)-.02*t)); n = 11
            for i in range(n):
                p = S(i/(n-1)); s_ = lerp(1.1, .65, abs(i/(n-1)-.35)); d = (S(min(1, i/(n-1)+.05))-S(max(0, i/(n-1)-.05))).normalized()
                bone(mb, R, [p-d*.058, p, p+d*.058], (.040*s_, .030*s_, .042*s_), col, seg=L3(2, 1, 1)); bone(mb, R, [p, p+Vector((-.02, 0, .06*s_)), p+Vector((-.055, 0, .125*s_))], (.024*s_, .016*s_, .006), col, seg=L3(2, 1, 1))
                if C.lod < 2: [bone(mb, R, [p, p+Vector((0, q*.05*s_, .015)), p+Vector((-.01, q*.10*s_, .0))], (.017*s_, .013*s_, .006), col, seg=1) for q in (-1, 1)]
            for i in range(7):
                t = .16+i*.105; p = S(t); w = (.30, .36, .39, .39, .36, .31, .24)[i]
                for q in (-1, 1):
                    if (i, q) == (5, 1): bone(mb, R, [p, p+Vector((.01, q*w*.6, -.02)), p+Vector((.03, q*w*.95, -.16))], (.024, .020, .010), col); continue   # una costola spezzata
                    e = -.12-p.z; bone(mb, R, [p, p+Vector((.0, q*w*.62, -.01)), p+Vector((.03, q*w*1.02, e*.38)), p+Vector((.05+R.uniform(-.02, .02), q*w*.98, e*.75)), p+Vector((.06, q*w*.80, e))], (.026, .025, .022, .019, .015), col, flat=.7)
            B = [(-.75, .50, .07), (.55, -.52, .05)]
        else:
            with put(mb, .30, -.02, .08, 24, 0, 8):                                               # cranio
                P_ = [(-.20, 0, .10), (-.10, 0, .13), (.05, 0, .10), (.22, 0, .05), (.33, 0, .02)]; bone(mb, R, P_, (.075, .115, .085, .055, .040), col, seg=L3(4, 2, 1), flat=.85)
                for q in (-1, 1):
                    bone(mb, R, [(-.13, q*.07, .15), (-.16, q*.20, .18), (-.13, q*.33, .27), (-.05, q*.39, .40)], (.036, .034, .024, .006), '#B49A72', seg=L3(4, 2, 1))
                    for r_, k_, c_ in ((.040, .094, (.30, .22, .16)), (.028, .097, (.10, .07, .05))):  # orbita scura
                        n = L3(10, 7, 5); o = getattr(mb, 't', None); v0 = Vector((-.01, q*k_, .135)); mb.add([v0+Vector((math.cos(a)*r_*1.15, -q*.010*(math.sin(a)+.6), math.sin(a)*r_)) for a in (6.2832*i/n for i in range(n))], [tuple(range(n))], [uv(PLASTER, .5, .5)]*n, [c_]*n, mat=2, smooth=False)
                    if C.lod < 2: bone(mb, R, [(-.12, q*.085, .03), (.05, q*.07, -.005), (.24, q*.035, -.02)], (.022, .020, .014), col); [boulder(mb, R, (.10+.035*k, q*.045, -.005), (.03, .022, .035), rough=.1) for k in range(4)] if C.lod == 0 else None
            for i in range(6): a = 2.6+i*.17; p = Vector((-.05+math.cos(a)*.42, .30+math.sin(a)*.30, .035)); d = Vector((-math.sin(a), math.cos(a), 0)); bone(mb, R, [p-d*.035, p, p+d*.035], (.036, .027, .036), col, seg=1); bone(mb, R, [p, p+Vector((0, 0, .08))], (.018, .005), col, seg=1)
            for a, b, r in (((-.75, -.28, .04), (-.25, -.12, .05), .026), ((-.62, .12, .035), (-.30, -.36, .07), .022)):
                a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.cross(Vector((0, 0, 1))); bone(mb, R, [a, a.lerp(b, .15), a.lerp(b, .5), a.lerp(b, .85), b], (r*1.35, r*.8, r*.72, r*.85, r*1.4), col); [bone(mb, R, [e+s_*q*r*.8-d*.01, e+s_*q*r*.8+d*.01], (r*1.05, r*1.05), col, seg=1) for e in (a, b) for q in (-1, 1)] if C.lod < 2 else None
            [bone(mb, R, [(x, y, .02), (x+.10, y+.11, .13), (x+.24, y+.13, .10), (x+.33, y+.04, .0)], (.018, .018, .015, .008), col) for x, y in ((-.52, .28), (.42, .24))]
            B = [(-.60, -.40, .06), (.62, .30, .05)]
        for x, y, s_ in B:
            with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.02), (s_*1.4, s_, s_*.8), rough=.2)
        for _ in range(L3(60, 20, 3)): blade(mb, R, (R.uniform(-.85, .85), R.gauss(0, .24), -.05), R.uniform(.12, .34), L3(.018, .036, .09), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .85)
        return mb, []
    return go
def plank_bridge_18(R):
    """Ponte di assi sul torrente secco: 18 m lungo X, largo 3,2, piano a 0,06. Assi storte e rattoppate, tre cavalletti a croce fino a -3,2, spallette di sassi, parapetto di corda fra pali legati."""
    mb = MB(); L, W = 9., 1.6; x = -L; i = 0
    while x < L-.05:
        w = R.uniform(.24, .40)*L3(1, 1.3, 2.6); w = L-x if L-x-w < .15 else w; c = R.choice(('#A5784E', '#8F6642', '#B38A5C', '#9A7A58', '#86694C')); e0, e1 = R.uniform(-.12, .06), R.uniform(-.06, .12)
        with put(mb, x+w/2, (e0+e1)/2, .015+R.uniform(-.010, .006), 90+R.gauss(0, .9), R.gauss(0, .4), R.gauss(0, .3)), tint(mb, c): plank(mb, R, (0, 0, 0), (2*W+e1-e0, w-.022, .075))
        if i % 9 == 4 and C.lod < 2:                                                              # rappezzo inchiodato
            with put(mb, x+w/2+.1, R.uniform(-.8, .8), .066, R.uniform(-14, 14)), tint(mb, '#C49C6A'): plank(mb, R, (0, 0, 0), (.75, .20, .028), bev=.006)
        x += w; i += 1
    for y in (-1.18, 0, 1.18):
        with tint(mb, '#7A5236'): [log(mb, R, (a, y+R.uniform(-.03, .03), -.16), (b, y+R.uniform(-.03, .03), -.16), .125, .115, wob=.09, seg=L3(6, 3, 1)) for a, b in ((-9.3, -2.9), (-3.1, 3.1), (2.9, 9.3))]
    for x in (-4.6, 0, 4.6):
        with tint(mb, '#6E4A32'):
            log(mb, R, (x, -1.75, -.36), (x, 1.75, -.36), .12, wob=.09); log(mb, R, (x, -1.6, -1.9), (x, 1.6, -1.9), .085, wob=.1)
            for sg in (-1, 1): log(mb, R, (x+R.uniform(-.05, .05), sg*1.85, -3.3), (x, sg*1.25, -.28), .125, .10, wob=.12, seg=L3(5, 3, 1)); log(mb, R, (x+.10*sg, sg*1.62, -2.6), (x+.10*sg, -sg*1.25, -.50), .062, wob=.12)
        if C.lod < 2: [wrap(mb, x, sg*1.27, -.38, .150, 4) for sg in (-1, 1)]
        for a in range(L3(5, 3, 1)):
            s_ = R.uniform(.30, .6)
            with tint(mb, R.choice(('#9C8A70', '#8A7A64', '#A89678'))): boulder(mb, R, (x+R.uniform(-.6, .6), R.choice((-1, 1))*1.8+R.uniform(-.4, .4), -3.4), (s_*1.3, s_, s_*.9), rough=.16)
    P_ = [-8.8, -6.6, -4.6, -2.3, 0, 2.3, 4.6, 6.6, 8.8]
    for sg in (-1, 1):
        T_ = []
        for x in P_:
            h = R.uniform(.98, 1.14); l = (R.gauss(0, .03), sg*R.uniform(.0, .06)); y = sg*(W+.06)
            with tint(mb, R.choice(('#8A5F3E', '#7A5236', '#966A46'))): log(mb, R, (x, y, -.42), (x+l[0], y+l[1], h), .075, .062, wob=.18, seg=L3(3, 2, 1)); log(mb, R, (x+l[0], y+l[1], h-.02), (x+l[0], y+l[1]+.02*sg, h+.10), .062, .02, wob=.2, seg=1)
            wrap(mb, x+l[0]*.85, y+l[1]*.85, .88, .085, 3); wrap(mb, x+l[0]*.4, y+l[1]*.4, .46, .088, 2); T_.append(Vector((x+l[0]*.8, y+l[1]*.8, 0)))
        for a, b in zip(T_, T_[1:]):
            for z, sag in ((.88, .13), (.46, .09)): cord(mb, [a.lerp(b, t)+Vector((0, 0, z-sag*4*t*(1-t))) for t in (k/L3(8, 4, 1) for k in range(L3(9, 5, 2)))], .024)
        if C.lod < 2: q = R.choice((1, 5)); m = T_[q].lerp(T_[q+1], .4)+Vector((0, 0, .77)); ribbon(mb, R, [m, m+Vector((.02, sg*.02, -.22)), m+Vector((-.01, 0, -.42))], .09, NASTRI[0 if sg > 0 else 2])
        for ex in (-1, 1):                                                                        # spallette e ciuffi ai capi
            for x, y, s_ in ((9.0, 1.95, .75), (9.5, 1.85, .5), (8.4, 2.1, .5), (9.2, 2.5, .38)):
                with tint(mb, R.choice(('#9C8A70', '#8A7A64', '#A89678'))): boulder(mb, R, (ex*x, sg*y, -.38), (s_*1.3, s_, s_*.95), rough=.15)
            for _ in range(L3(44, 15, 3)): blade(mb, R, (ex*R.uniform(8.3, 9.8), sg*R.uniform(1.7, 2.7), -.12), R.uniform(.25, .65), L3(.026, .05, .12), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .85)
    for ex in (-1, 1):
        for q in range(3):
            for k in range(L3(5, 5, 3)): n = L3(5, 5, 3); worn(mb, R, (ex*(9.05+.10*q), (k-(n-1)/2)*3.3/n+(.15 if q % 2 else -.1), -.22-.30*q), (.55, 3.3/n-.01, .31), R.uniform(-3, 3), col=R.choice(('#A8977C', '#9A8A72', '#B4A488')))
    return mb, [((-9.3, -W-.05, -.35), (9.3, W+.05, .06), 'rot', 0)]+[((-9.0, sg*(W+.06)-.08, .06), (9.0, sg*(W+.06)+.08, 1.0), 'rot', 0) for sg in (-1, 1)]+[((x-.15, sg*1.55-.3, -3.3), (x+.15, sg*1.55+.3, -.3), 'rot', 0) for x in (-4.6, 0, 4.6) for sg in (-1, 1)]
FARM = {"hay_bale_a": hay_bale('a'), "hay_bale_b": hay_bale('b'), "firewood_stack_a": firewood_stack('a'), "firewood_stack_b": firewood_stack('b'), "farm_plough": farm_plough, "sheep_pen": sheep_pen, "garden_cabbage": garden_cabbage, "garden_beans": garden_beans, "garden_squash": garden_squash, "garden_herbs": garden_herbs, "wayside_shrine": wayside_shrine, "bones_a": bones('a'), "bones_b": bones('b'), "plank_bridge_18": plank_bridge_18}
FARM = {n_: no_skirt(f_) for n_, f_ in FARM.items()}
