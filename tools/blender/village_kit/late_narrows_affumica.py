# La casa affumicata della banchina (coast_quay_house) piu' vicina alla tavola: tetto di assi lunghe a corsi, legni curvi con le punte rialzate,
# gronda su mensole, fronte di tavole rosse sovrapposte, tettoia da lavoro. Pianta, porta e collisioni sono quelle vecchie.
AFF_LEGNO, AFF_SCURO, AFF_PALO, AFF_MUSCHIO = '#937A5D', '#6B5442', '#7E614A', ('#6E7F3E', '#5E7038', '#869048')
AFF_TETTO = ('#97775A', '#83634A', '#A58564', '#6E523E', '#8C7058', '#B0906C', '#7A6250')
AFF_ROSSO = ('#BC6A52', '#A95A44', '#C67A60', '#9A4E3C', '#B4644C')
AFF_BRUNO = ('#94604A', '#825240', '#A06C54', '#744836', '#8C6450')
@contextmanager
def aff_magro(si=True):
    """Nel LOD1 gli oggetti piccoli o in ombra usano il disegno del LOD2: a 26 m non si distingue."""
    o = C.lod; q = (C.log_n, C.seg, C.stone_n)
    if si and o == 1: z = LodCfg(2); C.lod, C.log_n, C.seg, C.stone_n = 2, z.log_n, z.seg, z.stone_n
    try: yield
    finally: C.lod = o; C.log_n, C.seg, C.stone_n = q
def aff_tav(mb, S, c, size, rot=None, long=2, bev=.012):
    """Asse di parete: intera da vicino, da lontano solo la faccia e i due fianchi lunghi."""
    W = random.Random(S.random())
    if not C.lod: return plank(mb, W, c, size, rot, long=long, bev=bev)
    k = 0 if long == 2 else 2; M = Matrix.Translation(Vector(c)) @ (rot or Matrix.Identity(4)); a, d, h = size[k]/2, size[1]/2, size[long]/2; reg = W.choice(WOODS); t = W.uniform(.80, 1.); u0 = W.uniform(0, max(0, 1-2*h/2.1)); u1 = u0+2*h/max(2.1, 2*h)
    def P(i, y, l): v = [0, y, 0]; v[k] = i; v[long] = l; return M @ Vector(v)
    V_ = [P(-a, d, -h), P(-a, -d, -h), P(a, -d, -h), P(a, d, -h), P(-a, d, h), P(-a, -d, h), P(a, -d, h), P(a, d, h)]; F = [(1, 2, 6, 5), (0, 1, 5, 4), (2, 3, 7, 6)][:L3(3, 3, 1)]; F = F if k == 0 else [f[::-1] for f in F]
    mb.add(V_, F, [uv(reg, u, v) for u in (u0, u1) for v in (.02, .08, .92, .98)], [t*.55, t, t, t*.55]*2, smooth=False)
def aff_pesci(mb, S, a, b, k, L=.56):
    """Pesci affumicati in fila, legati per la coda: corpo affusolato d'argento scuro, coda a forca, pinne, spago alla pertica."""
    a, b = Vector(a), Vector(b); n = L3(8, 6, 4); prof = ((0, .014, .010), (.08, .017, .011), (.20, .036, .018), (.38, .058, .029), (.58, .066, .036), (.76, .058, .034), (.90, .036, .024), (1., .008, .008)); prof = L3(prof, prof[::2]+prof[-1:], prof[::3]+prof[-1:]); k = L3(k, k, max(3, k*2//3))
    for i in range(k):
        W = random.Random(S.random()); p = a.lerp(b, (i+.5+W.uniform(-.12, .12))/k); l = L*W.uniform(.78, 1.12); z = W.uniform(.05, .10)
        with put(mb, p.x, p.y, p.z-z-.05, W.gauss(82, 16), W.gauss(0, 3)):
            cord(mb, [Vector((0, 0, -.02)), Vector((0, .0, z+.07))], .008*L3(1, 1.4, 2)) if C.lod < 2 else None
            vs, cs = [], []
            for t, w, d in prof:
                for q in range(n): h = 2*math.pi*q/n; vs.append((math.cos(h)*w*l/.5, math.sin(h)*d*l/.5, -t*l)); cs.append((.78, .84, .92) if math.cos(h) < -.4 else (1.3, 1.22, 1.12) if math.cos(h) > .4 else (.95, .97, 1.)); 
            with tint(mb, W.choice(('#B4C0CC', '#A2AEBE', '#C2C4C8', '#ACB0C0'))):
                mb.add(vs, [(j*n+(q+1) % n, j*n+q, (j+1)*n+q, (j+1)*n+(q+1) % n)[::-1] for j in range(len(prof)-1) for q in range(n)][::1], [uv(PLASTER, .3+.05*(q % 4), .3+.05*j) for j in range(len(prof)) for q in range(n)], cs)
            with tint(mb, '#5E6878'):
                for T_ in (((-.01, 0, -.05), (-.075, .004, .075), (0, 0, .025), (.075, -.004, .075), (.01, 0, -.05)), ((-.045*l/.5, 0, -.36*l), (-.115, 0, -.44*l), (-.062*l/.5, 0, -.60*l)), ((.055*l/.5, 0, -.60*l), (.10, 0, -.62*l), (.05*l/.5, 0, -.72*l)))[:L3(3, 2, 1)]: mb.add([Vector(q) for q in T_], [tuple(range(len(T_))), tuple(range(len(T_)))[::-1]], [uv(PLASTER, .5, .5)]*len(T_), [.9]*len(T_), smooth=False)
def aff_curvo(mb, S, P_, rs, col=AFF_LEGNO, sub=3, flat=1., caps=(1, 1), n=None):
    """Tronco curvo d'un pezzo solo: passa per i punti dati, sezione irregolare e raggio che cambia."""
    P_ = [Vector(p) for p in P_]; k = L3(sub, 1, 1); n = n or L3(9, 6 if max(rs) > .10 else 5, 4 if max(rs) > .10 else 3); sec = [S.uniform(.86, 1.10) for _ in range(9)]; sd = S.randint(0, 999); reg = W_PAINT[S.randrange(4)]; ce = S.uniform(.84, 1.)
    if C.lod == 2 and len(P_) > 4: P_, rs = P_[:-1:2]+[P_[-1]], list(rs)[:-1:2]+[rs[-1]]
    Q, r_ = [], []
    for i in range(len(P_)-1):                                                                    # curva di Catmull-Rom tra i punti
        a, b = P_[i], P_[i+1]; pa = P_[i-1] if i else a*2-b; pb = P_[i+2] if i+2 < len(P_) else b*2-a
        for j in range(k): t = j/k; Q.append(((a*2)+(b-pa)*t+(pa*2-a*5+b*4-pb)*t*t+(a*3-pa-b*3+pb)*t**3)*.5); r_.append(lerp(rs[i], rs[i+1], t))
    Q.append(P_[-1]); r_.append(rs[-1]); m = len(Q); vs, us, cs, d_ = [], [], [], 0.
    t0 = (Q[1]-Q[0]).normalized(); up = Vector((0, 0, 1)) if abs(t0.z) < .8 else Vector((0, 1, 0)); sx = t0.cross(up).normalized()
    for i, p in enumerate(Q):
        t = (Q[min(m-1, i+1)]-Q[max(0, i-1)]).normalized(); sx = (sx-t*sx.dot(t)).normalized(); sy = sx.cross(t); d_ += (p-Q[i-1]).length if i else 0
        for q in range(n+1):
            a = 2*math.pi*q/n; r = r_[i]*sec[q % n % 9]*(1+.16*n3((d_*1.6, (q % n)*1.7, 0), 1., sd)); vs.append(p+sx*math.cos(a)*r+sy*math.sin(a)*r*flat); v = 2*q/n; v = v if v <= 1 else 2-v
            us.append(uv(reg, tri_wave(d_/2.2), .06+.88*v)); cs.append(ce*(.92+.07*n3((d_*2, q % n, 3), .8, sd)))
    w = n+1; F = [(i*w+q, (i+1)*w+q, (i+1)*w+q+1, i*w+q+1) for i in range(m-1) for q in range(n)]; a, b, c_ = (vs[F[0][j]] for j in (0, 1, 2)); F = F if (b-a).cross(c_-a).dot((a+c_)/2-(Q[0]+Q[1])/2) > 0 else [f[::-1] for f in F]
    with tint(mb, col):
        mb.add(vs, F, us, cs)
        for e in (0, 1):
            if not caps[e] or C.lod == 2 and max(rs) < .10: continue
            o = (m-1)*w*e; ring = vs[o:o+n]; t = (Q[-1]-Q[-2] if e else Q[0]-Q[1]).normalized(); ring = ring+[sum(ring, Vector())/n+t*r_[-e]*.25]; G = [(q, (q+1) % n, n) for q in range(n)]; G = G if (ring[1]-ring[0]).cross(ring[n]-ring[0]).dot(t) > 0 else [g[::-1] for g in G]
            er = ENDS[0]; mb.add(ring, G, [uv(er, .5+.46*math.cos(6.2832*q/n), .5+.46*math.sin(6.2832*q/n)) for q in range(n)]+[uv(er, .5, .5)], [.74]*n+[1.], smooth=False)
def aff_f(x0, x1, yh, zE, zR, sag, flare=.45, corner=.16):
    """Falda insellata: colmo che sale alle punte e piu' lungo della gronda, angoli rialzati, una lieve onda da legno vecchio."""
    def f(u, v):
        s = 2*u-1; x = lerp(x0, x1, u)+s*.10*v; y = yh*(1-v)
        return Vector((x, y, lerp(zE, zR, max(0, v)**(1+flare))+sag*s*s*(.4+.6*v)+corner*abs(s)**5*(1-v)**2+.035*n3((x*.9, y*.9, 3), 1., 11)*(1-abs(s)**8)))
    return f
def aff_assi_tetto(mb, S, f, corsi, larg, th=.045, cols=AFF_TETTO, salto=.05):
    """Assi lunghe nel verso della falda, a corsi sovrapposti: ognuna con la sua larghezza, storta, imbarcata, con la testata in vista."""
    W = wide(f, 0); m = L3(4, 2, 1); K = L3(1, 1, 2.3)
    for c_, (va, vb) in enumerate(corsi):
        u, T_ = 0., []
        while u < 1: d = S.uniform(*larg)*K/W; d = 1-u if 1-u-d < larg[0]*.7*K/W else d; T_.append((u, u+d)); u += d
        for i, (ua, ub) in enumerate(T_):
            q = S.random(); dv = S.uniform(-1., .75)*salto; a = va+(dv if va or i not in (0, len(T_)-1) else 0); a = a-.035 if q < .10 else a+.05 if q > .93 else a; b = min(1, vb+S.uniform(-.01, .02)); g = S.uniform(.004, .013)/W*2; ka, kb = S.uniform(-.012, .012)/W*3, S.uniform(-.012, .012)/W*3; hL, hR = S.uniform(0, .022), S.uniform(0, .022); t_ = th*S.uniform(.8, 1.35); cu = S.uniform(0, .025) if q < .8 else .05; col = S.choice(cols); br = S.uniform(.80, 1.08); reg = S.choice(W_PAINT); uo = S.uniform(0, .5); cut = S.uniform(-.25, .25)*salto
            V_, U_, C_ = [], [], []
            for j in range(m+1):
                t = j/m; v = lerp(a, b, t); sh = lerp(ka, kb, t); uL, uR = max(0, ua+g+sh), min(1, ub-g+sh); h = lerp(.05 if c_ else .03, .004, t)+cu*(1-t)**3; o = max(-.06, v)
                for uu, hh, dd in ((uL, hL, cut if j == 0 else 0), (uR, hR, -cut if j == 0 else 0)):
                    vv = o+dd; p, n = up_n(f, uu, max(0, min(.99, vv))); e = (f(uu, 0)-f(uu, .04))/.04; p = p+e*(-vv) if vv < 0 else p if vv <= .99 else f(uu, min(1, vv))
                    V_ += [p+n*(h+hh+t_), p+n*(h-.012)]; s_ = 1 if uu == uR else 0; U_ += [uv(reg, uo+.5*t, .12+.76*s_), uv(reg, uo+.5*t, .01+.98*s_)]; l = br*(1.10-.34*t**2)*(.93+.14*n3(p, 1.3, 5)); C_ += [l, l*.45]
            F = [((j*4, j*4+2, j*4+6, j*4+4), 0) for j in range(m)]                                # indici per anello: alto sx, basso sx, alto dx, basso dx
            if C.lod < 2: F += [((j*4+1, j*4, j*4+4, j*4+5), 1) for j in range(m)]+[((j*4+2, j*4+3, j*4+7, j*4+6), 2) for j in range(m)]
            F.append(((1, 3, 2, 0), 3)); F += [((1, 5, 7, 3), 4)] if not c_ and C.lod < 2 else []
            sx = V_[2]-V_[0]; dn = V_[0]-V_[4]; nn = sx.cross(-dn); nn = nn if nn.z > 0 else -nn; W_ = (nn, -sx, sx, dn, -nn); G = []
            for f_, k in F: p, q_, r = (V_[f_[z]] for z in (0, 1, 2)); G.append(f_ if (q_-p).cross(r-p).dot(W_[k]) > 0 else f_[::-1])
            with tint(mb, col): mb.add(V_, G, U_, C_, smooth=False)
def aff_sotto(mb, f, T=.11, nu=(14, 8, 4), nv=(5, 3, 2)):
    """Tavolato sotto le assi: fondo scuro, soffitto della sporgenza e bordi chiusi."""
    nu, nv = nu[C.lod], nv[C.lod]; a, b, c_ = f(.5, .3), f(.52, .3), f(.5, .32); fl = (b-a).cross(c_-a).z < 0; WD = W_NAT[1]; D = Vector((0, 0, T)); g = lambda u, v: (tri_wave(u*3), tri_wave(v*2))
    sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .012)), nu, nv, WD, .34, g, flip=fl); sheet(mb, lambda u, v: f(u, v)-D, nu, nv, WD, .55, g, flip=not fl)
    sheet(mb, lambda u, v: f(u, 0)-D*(1-v)-Vector((0, 0, .012*v)), nu, 1, WD, .5, lambda u, v: (tri_wave(u*3), .3+.2*v), flip=fl)
    for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-D*(1-v)-Vector((0, 0, .012*v)), nv, 1, WD, .5, lambda u, v: (u, .3+.2*v), flip=fl == (q == 1))
def aff_verticali(mb, S, x0, x1, zb, zt, cols, larg=(.13, .34), gaps=(), y=-.02, retro=False):
    """Assi in piedi di larghezze diverse, un po' fuori filo; coprigiunti qua e la'."""
    K = L3(1, 1, 2.2); x = x0; zt = zt if callable(zt) else (lambda x, q=zt: q)
    while x < x1-.01:
        W = S.uniform(*larg)*K; W = x1-x if x1-x-W < larg[0]*.8*K else W; m = x+W/2; Z = [zb]+[q for a, b, c_, d in gaps if a-W*.35 < m < b+W*.35 for q in (c_, d)]+[zt(m)]; col = S.choice(cols); o = S.uniform(-.004, .026); tl = S.gauss(0, .007); th = S.uniform(.045, .065); bt = S.random()
        with tint(mb, col): [(plank if retro and C.lod < 2 else aff_tav)(mb, S, (m, y-o, (a+b)/2), (W*.965, th, b-a), Matrix.Rotation(tl, 4, 'Y'), long=2, bev=.012) for a, b in zip(Z[::2], Z[1::2]) if b-a > .05]
        if bt < .22 and C.lod == 0 and len(Z) == 2 and x > x0+.1: z0_, z1_ = Z[0]+S.uniform(.1, .4), Z[1]-S.uniform(.05, .3); (plank(mb, S, (x, y-.055, (z0_+z1_)/2), (.055, .03, z1_-z0_), long=2, bev=.008) if z1_-z0_ > .4 else None)
        x += W
def aff_corsi(mb, S, w, Z, cols, gaps, posts):
    """Fronte di tavole sdraiate e sovrapposte come il fasciame di una barca, interrotte da porta, finestra e pali."""
    for a, b in zip(Z, Z[1:]):
        cut = sorted([(c_[0], c_[1]) for c_ in gaps if min(b, c_[3])-max(a, c_[2]) > .3*(b-a)]); x = 0.; L_ = []
        for p, q in cut+[(w, w)]: L_.append((x, p)); x = q
        for p, q in L_:
            st = [p]+[s_ for s_ in posts if p+.3 < s_ < q-.3 and S.random() < .75]+[q]
            for l, r in zip(st, st[1:]):
                if r-l < .05: continue
                with tint(mb, S.choice(cols)): aff_tav(mb, S, ((l+r)/2, -.035-S.uniform(0, .014), (a+b)/2+.005), (r-l-.006, .05, b-a+.045), Matrix.Rotation(math.radians(-7+S.uniform(-2, 2)), 4, 'X') @ Matrix.Rotation(S.gauss(0, .008), 4, 'Y'), long=0, bev=.014)
def aff_remo(mb, S, a, b, col='#B08E62', pala=TEAL):
    """Remo appoggiato: asta, pala dipinta in alto."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); aff_curvo(mb, S, [a, a.lerp(b, .5)+Vector((.012, .01, 0)), b], (.026, .024, .020), col, 2, n=L3(6, 5, 3))
    with tint(mb, pala): plank(mb, S, b+d*.22, (.15, .030, .52), Matrix((Vector((1, 0, 0))-d*d.x, d.cross(Vector((1, 0, 0))), d)).transposed().to_4x4(), long=2, bev=.012)
def aff_panca(mb, S, x0, x1, y, z=.44):
    """Panca di un'asse spessa su due ceppi, con traversa."""
    with tint(mb, '#9A7C5C'): plank(mb, S, ((x0+x1)/2, y, z), (x1-x0, .30, .065), Matrix.Rotation(S.gauss(0, .012), 4, 'Y'), bev=.02)
    with tint(mb, AFF_SCURO): [plank(mb, S, (x, y, (z-.03)/2-.01), (.09, .25, z-.01), Matrix.Rotation(s_*.09, 4, 'Y'), long=2, bev=.014) for x, s_ in ((x0+.17, -1), (x1-.17, 1))]; plank(mb, S, ((x0+x1)/2, y, .17), (x1-x0-.30, .045, .07))
def aff_cassa(mb, S, x, y, z, sx, sy, h, rz=0, col='#9C7650'):
    """Cassa da pesce chiusa: tavole, listelli agli spigoli e coperchio che sporge."""
    with put(mb, x, y, z, rz):
        n = L3(3, 1, 1)
        with tint(mb, col):
            for i in range(n):
                zc = h*(i+.5)/n; hh = h/n-.008
                for sg in (-1, 1): plank(mb, S, (0, sg*(sy/2-.015), zc), (sx-.02, .03, hh)); plank(mb, S, (sg*(sx/2-.015), 0, zc), (.03, sy-.02, hh), long=1)
            for i in range(n): plank(mb, S, (0, -sy/2-.01+(i+.5)*(sy+.02)/n, h+.018), (sx+.07, (sy+.04)/n-.006, .038))
        if C.lod < 1:
            with tint(mb, AFF_SCURO): [plank(mb, S, (a*(sx/2+.005), b*(sy/2+.005), h/2), (.06, .06, h), long=2, bev=.01) for a in (-1, 1) for b in (-1, 1)]
def aff_boccia(mb, x, y, z, r, col):
    with put(mb, x, y, z), tint(mb, col): lathe(mb, [(0, -r, .6), (r*.7, -r*.7, .8), (r, 0, 1.), (r*.7, r*.7, 1.25), (0, r, 1.3)], PLASTER, n=L3(10, 7, 4))
def aff_casa(R):
    """Casa affumicata della banchina."""
    mb = MB(); X, Y, H, H2 = 2.9, 1.65, 2.15, 2.30
    with aff_magro(), tint(mb, '#B9AEA2'):                                                        # zoccolo di pietra; da lontano conci piu' lunghi
        for x, y, rz, w in face_sides(-X, X, -Y, Y):
            with put(mb, x, y, 0, rz): stone_field(mb, R, -.05, w+.05, L3(-.4, -.4, -.15), .30, .12, row=L3((.24, .34), (.24, .34), (.40, .45)), wd=L3((.35, .75), (.35, .75), (.8, 1.3)), top_jag=L3(.10, .10, .02), hole=(1.0, 2.0, -.6, .6) if y < 0 and rz == 0 and C.lod else None); rnd = lambda k: random.Random(8100+k)
    fs = [aff_f(-X-.80, X+.80, sg*(Y+.90), 2.26, 3.66, .30) for sg in (-1, 1)]; T = .11
    hz = lambda x, y: fs[0]((x+X+.80)/(2*X+1.60), 1-abs(y)/(Y+.90)).z                              # quota della falda sopra un punto
    pali = [0, 5.8*.42, 3.90, 5.8]
    gp = {0: [(1.05, 1.95, .05, 1.90), (4.4, 5.15, .95, 1.60)], 1: [(1.2, 2.1, .95, 1.6)], 2: [(1.2, 2.0, .95, 1.6), (3.8, 4.6, .95, 1.6)], 3: [(1.2, 2.1, .95, 1.6)]}
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        S = rnd(q)
        with put(mb, x, y, 0, rz):
            if q == 0: aff_corsi(mb, S, w, [-.12, .13, .33, .60, .77, .95, 1.17, 1.33, 1.60, 1.80, 1.97, 2.18, 2.34] if C.lod < 2 else [-.12, .35, .95, 1.6, 2.34], AFF_ROSSO, gp[q], pali)
            else: aff_verticali(mb, S, 0, w, -.2, H2+.04, AFF_BRUNO, gaps=gp[q])
            quad(mb, [(0, .04, -.2), (w, .04, -.2), (w, .04, H2+.06), (0, .04, H2+.06)], PLASTER, (.22, .16, .12))
            for g_ in gp[q]:
                if g_[2] > .5:
                    with put(mb, (g_[0]+g_[1])/2, -.05, g_[2]): win(mb, S, g_[1]-g_[0]-.05, .62, frame=TEAL, lit=True, shutters=TEAL if q in (0, 2) else None)
                else:
                    with put(mb, (g_[0]+g_[1])/2, -.03, .05): door(mb, S, .90, 1.85, arch=False, col=TEAL, stones=False, step=False)
            for x_ in ((0, w) if q % 2 else pali if q == 0 else (w*.5,)):                           # pali: grossi agli angoli, svasati al piede
                k = 1. if x_ in (0, w) else .72; aff_curvo(mb, S, [(x_, -.05, -.3), (x_+S.uniform(-.02, .02), -.06, .5), (x_+S.uniform(-.03, .03), -.05, 1.4), (x_, -.05, H2+.06)], (.185*k, .155*k, .14*k, .15*k), AFF_PALO, 2, caps=(0, 0))
            if q % 2 == 0: aff_curvo(mb, S, [(-.55, -.07, H2+.03), (w*.3, -.08, H2-.01), (w*.7, -.08, H2), (w+.55, -.07, H2+.03)], (.10, .115, .11, .10), AFF_PALO, 2)
            else: aff_curvo(mb, S, [(-.2, -.07, H2), (w*.5, -.09, H2+.03), (w+.2, -.07, H2)], (.11, .12, .11), AFF_PALO, 2)
    # ---------- timpani: assi in piedi fino alla falda, monaco e saette, terzere che reggono la sporgenza
    for x, rz, k in ((-X, -90, 5), (X, 90, 6)):
        S = rnd(k); zt = lambda t, x=x: hz(x, t)-H2-T+.03
        with put(mb, x, 0, H2, rz):
            aff_verticali(mb, S, -Y, Y, .02, zt, AFF_BRUNO); N = L3(8, 6, 2); top = [(lerp(Y, -Y, i/N), .03, zt(lerp(Y, -Y, i/N))-.02) for i in range(N+1)]
            mb.add([(-Y, .03, 0), (Y, .03, 0)]+top, [tuple(range(N+3))], [uv(PLASTER, .5, .5)]*(N+3), [(.2, .15, .1)]*(N+3), smooth=False)
            aff_curvo(mb, S, [(0, -.07, .05), (.02, -.08, .5), (0, -.07, zt(0)-.05)], (.085, .075, .08), AFF_PALO, 1, caps=(0, 0))
            if C.lod < 2: [aff_curvo(mb, S, [(sg*.95, -.075, .07), (sg*.55, -.075, .32), (sg*.05, -.075, .82)], (.06, .055, .055), AFF_PALO, 2, caps=(0, 0)) for sg in (-1, 1)]
        sx = 1 if x > 0 else -1
        for v in (.40, .74):
            for f in fs: p = f(.5+sx*.5*X/(X+.8), v); e = f(.5+sx*.49, v); log(mb, S, p+Vector((-sx*.1, 0, -T-.055)), e+Vector((sx*.02, 0, -T-.055)), .065, wob=.12, seg=1, ends=(0, 1)) if C.lod < 2 else None
    # ---------- tetto
    CR = [(-.01, .57), (.44, 1.)]
    for i, f in enumerate(fs):
        aff_sotto(mb, f, T); aff_assi_tetto(mb, rnd(10+i), f, CR, (.16, .36), salto=.085); S = rnd(20+i); sg = -1 if i == 0 else 1
        aff_curvo(mb, S, [f(u, .10)-Vector((0, 0, T+.075)) for u in (.015, .2, .4, .6, .8, .985)], (.075, .08, .075, .08, .075, .075), AFF_PALO, 1)
        for x in (-2.55, -1.15, .35, 2.05) if C.lod < 2 else ():                                    # code dei puntoni
            u = (x+X+.8)/(2*X+1.6); log(mb, S, f(u, -.02)-Vector((0, 0, T+.02)), f(u, .40)-Vector((0, 0, T+.03)), .05, wob=.1, seg=1, ends=(1, 0))
        for x in (-X, -.46, 1.00, X):                                                             # mensole curve dai pali alla trave di gronda
            u = (x+X+.8)/(2*X+1.6); e = f(u, .10)-Vector((0, 0, T+.12)); aff_curvo(mb, S, [(x, sg*(Y+.06), 1.52), (x, sg*(Y+.22), 1.82), (x, sg*(abs(e.y)-.10), e.z-.07), (x, abs(e.y)*sg+sg*.03, e.z+.05)], (.075, .068, .062, .06), AFF_PALO, 3, caps=(0, 0))
        for u in (0, 1):                                                                          # bordi del timpano: tronchi curvi che finiscono a ricciolo
            o = .07 if u else -.07; P_ = [f(u, v)+Vector((o, 0, .02)) for v in (1., .8, .6, .4, .2, .04)]; b = P_[-1]; k = S.uniform(.9, 1.15)
            aff_curvo(mb, S, P_+[b+Vector((o*.5, sg*.16, .03)), b+Vector((o*1.1, sg*.29, .15*k)), b+Vector((o*1.3, sg*.31, .33*k))], (.115, .12, .115, .12, .13, .15, .155, .13, .075), AFF_LEGNO, 3, flat=.92, caps=(0, 1))
    S = rnd(30); f = fs[0]; c_ = [f(u, 1)+Vector((0, 0, .07)) for u in (0, .14, .3, .5, .7, .86, 1)]; a, b = c_[0], c_[-1]
    aff_curvo(mb, S, [a+Vector((-.46, 0, .74)), a+Vector((-.43, 0, .46)), a+Vector((-.27, 0, .17))]+c_+[b+Vector((.26, 0, .12)), b+Vector((.46, 0, .30)), b+Vector((.52, 0, .50))], (.05, .10, .145, .155, .15, .16, .15, .16, .15, .16, .155, .13, .08), AFF_LEGNO, 3)
    for x in (-2.95, 2.95, .9): p = f((x+X+.8)/(2*X+1.6), 1); [cord(mb, [p+Vector((d, math.sin(t)*.19, .07+math.cos(t)*.18)) for t in (6.2832*j/L3(12, 6, 4) for j in range(L3(13, 7, 5)))], .022) for d in (-.03, .03)[:L3(2, 1, 0)]] if C.lod < 2 else None
    # ---------- comignolo sul fronte, muschio, rete ad asciugare, galleggianti
    brick_stack(mb, rnd(31), -2.05, -.55, hz(-2.05, -.55)-.30, 4.72, .27); S = rnd(32)
    for i in range(L3(46, 46, 10)):                                                                # frangia di muschio in gronda, qualche ciuffo sotto il colmo
        k = i*5 % 46 if C.lod == 2 else i; S = random.Random(8300+k); u = (k//3+.5)/15.4+S.uniform(-.035, .035); v = S.uniform(.0, .09) if k % 3 else S.uniform(.78, .95); u = u if k % 3 else S.random(); g = fs[0 if k % 5 else 1]; p, n = up_n(g, min(.97, max(.03, u)), v)
        with aff_magro(): cushion(mb, S, p+n*.062, S.uniform(.07, .15)*L3(1, 1, 1.3), S.choice(AFF_MUSCHIO))
    for a in (0, 1.3, 2.5, 3.8, 5.1)[:L3(5, 2, 0)]: x, y = -2.05+.36*math.cos(a), -.55+.36*math.sin(a); cushion(mb, S, Vector((x, y, hz(x, y)+.07)), .13, AFF_MUSCHIO[0])
    g = lambda u, v: (lambda p, n: p+n*(.10+.03*math.sin(u*9+v*5)))(*up_n(fs[0], .735+.13*u+.02*math.sin(v*4), .50-.42*v))
    web(mb, S, g, 9, 9, '#B39A6E', .011, 0)
    with aff_magro():
      for u, v, r, c_ in ((.875, .20, .105, '#8A4C78'), (.725, .13, .09, '#5FA69A'), (.845, .10, .08, '#C98E52')): p, n = up_n(fs[0], u, v); aff_boccia(mb, p.x, p.y, p.z+r+.055, r, c_)
    # ---------- tettoia da lavoro sul fianco destro
    S = rnd(40); x0 = X+.10; ft = lambda u, v: Vector((lerp(X+2.22, X+.04, v)+.05*math.sin(u*5), lerp(-1.95, 1.60, u), lerp(1.90, 2.44, v)-.07*math.sin(math.pi*v)-.05*math.sin(math.pi*u)*(1-v)+.02*n3((u*3, v*2, 0), 1., 4))); hx_ = lambda x, y: ft((y+1.95)/3.55, (X+2.22-x)/2.18).z
    aff_sotto(mb, ft, .06, (8, 5, 2), (3, 2, 1)); aff_assi_tetto(mb, S, ft, [(-.01, .60), (.50, 1.)], (.17, .36), cols=('#7C6A5C', '#8C7866', '#6E5C50', '#96816C'), salto=.045)
    for y in (-1.55, 1.18): z = hx_(X+1.82, y)-.17; aff_curvo(mb, S, [(X+1.86, y, -.3), (X+1.82, y+.02, .7), (X+1.84, y-.01, z)], (.115, .10, .095), AFF_PALO, 2, caps=(0, 0)); aff_curvo(mb, S, [(X+1.82, y-.02 if y > 0 else y+.02, z-.48), (X+1.82, y+(-.16 if y > 0 else .16), z-.2), (X+1.82, y+(-.42 if y > 0 else .42), z+.02)], (.05, .05, .045), AFF_PALO, 2, caps=(0, 0)) if C.lod < 2 else None
    aff_curvo(mb, S, [(X+1.82, -1.88, hx_(X+1.82, -1.88)-.12), (X+1.82, -.2, hx_(X+1.82, -.2)-.125), (X+1.82, 1.52, hx_(X+1.82, 1.52)-.12)], (.075, .08, .07), AFF_PALO, 2); log(mb, S, (X+.13, -1.75, 2.33), (X+.13, 1.45, 2.33), .06, wob=.1)
    if C.lod < 2: [log(mb, S, (X+.12, y, hx_(X+.12, y)-.10), (X+2.12, y, hx_(X+2.12, y)-.10), .042, wob=.1, seg=2) for y in (-1.55, -.2, 1.18)]
    with put(mb, X+.10, 1.24, 0): aff_verticali(mb, rnd(41), 0, 1.74, -.1, lambda t: hx_(X+.10+t, 1.24)-.09, ('#7E6452', '#8E725C', '#6E5648'), (.15, .30), retro=True)    # paravento verso il vento di mare
    with put(mb, X+1.86, .30, 0, 90): aff_verticali(mb, rnd(42), 0, .86, -.1, lambda t: .98+.05*math.sin(t*9), ('#7E6452', '#8E725C', '#6E5648'), (.15, .30), retro=True)
    S = rnd(43); aff_cassa(mb, S, X+1.28, .60, 0, .95, 1.02, .74, 0, '#8A6A4C'); aff_cassa(mb, S, X+.50, .86, 0, .52, .50, .40, 6); aff_cassa(mb, S, X+.49, .85, .44, .44, .42, .32, -9, '#A88660')
    for x, y, r, h, c_ in ((X+.48, -1.08, .29, .74, None), (X+1.08, -1.20, .26, .62, None), (X+.95, -.55, .27, .70, '#8C6C50')):
        with put(mb, x, y, 0, S.uniform(0, 90)): barrel(mb, S, r, h, col=c_)
    with aff_magro():
        with put(mb, X+.48, -1.08, .66): merge(mb, basket(S, .20, .20)); aff_boccia(mb, 0, .02, .16, .10, '#5FA69A')
        fish_heap(mb, S, X+1.30, .52, .80, .18, 4); [merge(mb, basket(S, .24, .20), x, y, z) for x, y, z in ((X+1.25, .85, .78),)]
    with tint(mb, '#A38660'): [log(mb, S, (X+.62+.10*i, -.42+.17*i, -.02), (X+.13, -.40+.16*i, 1.78+.14*(i % 2)), .035, wob=.06, seg=1) for i in range(L3(3, 3, 1))]
    with aff_magro(): trap(mb, S, X+1.52, -.35, 0, .28, .50)
    lantern(mb, S, X+1.70, -1.30, 1.50)
    # ---------- fronte: pesci in fila, casse, panca, remi, barili
    S = rnd(50); aff_curvo(mb, S, [(-.62, -Y-.45, 1.93), (.25, -Y-.46, 1.90), (1.18, -Y-.45, 1.94)], (.036, .034, .032), AFF_LEGNO, 2, n=L3(7, 5, 3)); aff_pesci(mb, S, (-.40, -Y-.455, 1.90), (.98, -Y-.455, 1.90), 9, .56)
    aff_cassa(mb, S, .22, -Y-.62, 0, .66, .46, .42, 7)
    with aff_magro(), put(mb, .80, -Y-.52, 0): barrel(mb, S, .17, .36)
    with aff_magro(): goods(mb, S, 0, (('basket', -.40, -Y-.62),)); fish_heap(mb, S, -.40, -Y-.62, .16, .16, 5)
    aff_panca(mb, S, 1.22, 2.42, -Y-.40)
    with aff_magro(): merge(mb, basket(S, .16, .18), 2.18, -Y-.40, .47)
    for a, b, c_ in (((2.44, -Y-.66, 0), (2.71, -Y-.25, 1.56), TEAL), ((2.86, -Y-.70, 0), (2.60, -Y-.29, 1.42), '#C4705A')): aff_remo(mb, S, a, b, pala=c_)
    for x, y, z, r, h in ((-3.02, -Y-.42, 0, .26, .60), (-2.62, -Y-.60, 0, .22, .46), (-3.02, -Y-.42, .60, .20, .44)):
        with put(mb, x, y, z, S.uniform(0, 90)): barrel(mb, S, r, h)
    with aff_magro(): goods(mb, S, 0, (('rope', -2.62, -Y-1.02),))
    lantern(mb, S, -2.74, -Y-.40, 1.76); lantern(mb, S, -2.40, -Y-.34, 1.62)
    with put(mb, -1.40, -Y-.45, 0): slab(mb, S, -.65, .65, -.45, .35, .10)
    cushions_(mb, S, [(S.uniform(-3, 3), Y+.2, 0, S.uniform(.12, .22)) for _ in range(6)]+[(S.uniform(-.1, 2.9), -Y-.24, 0, S.uniform(.10, .18)) for _ in range(5)]); tufts_at(mb, S, -X, X, Y+.1, Y+.4, 0, L3(10, 5, 2))
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, H+.6)), ((X, -1.6, -.3), (X+1.95, 1.3, 1.75))]
LATE["coast_quay_house"] = weathered(aff_casa, 1., 1.)
