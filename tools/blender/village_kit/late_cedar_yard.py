# Cedar Deep, cortile dei boscaioli: gli oggetti del primo piano della tavola 02-cedar-boscaioli (carretto, botte delle asce, matasse, assi, barili).
# Prefisso _cy_ per le funzioni di supporto. Ogni gruppo prende un seme proprio, cosi' i tre LOD hanno la stessa sagoma.
CY_WOOD = ('#B07A4A', '#B98452', '#A06E46', '#C08A56'); CY_DARK, CY_PALE, CY_HAFT = '#8A5E42', ('#F0BC78', '#E0AE6C', '#E8B470', '#DDA25E'), '#D9A864'
CY_ROPE = '#D2B480'
CY_RESIN = '#E89A1E'


def _cy_sub(R): return random.Random(R.randrange(1 << 30))


def _cy_grass(mb, R, pts, k=6, h=(.09, .22)):
    """Ciuffi d'erba bassi ai piedi del pezzo."""
    for x, y in pts:
        for _ in range(L3(k, 2, 1)): blade(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .05), -.01), R.uniform(*h), L3(.022, .035, .06), R.uniform(.3, 1.1), R.uniform(0, 6.28), 1, .85)


def _cy_knot(mb, p, r, col=CY_ROPE):
    """Capo di corda fasciato: chiude l'estremita' aperta del cavo."""
    with tint(mb, col): lathe(mb, [(0, -r*1.3, .6), (r*1.25, -r*.7, .9), (r*1.35, r*.5, 1.05), (0, r*1.3, 1.)], PLASTER, tuple(p), n=L3(7, 5, 3))


def _cy_frame(d, side):
    """Matrice con Z lungo d e X verso side."""
    d = d.normalized(); x = (side-d*side.dot(d)).normalized(); return Matrix((x, d.cross(x), d)).transposed().to_4x4()


def _cy_wheel(mb, R, r, w):
    """Ruota di carro nel piano XZ, mozzo verso +Y: quarti di legno grossi, cerchione di ferro, otto razze."""
    n = L3(20, 12, 8); q = r*.80; T = [R.uniform(.80, 1.08) for _ in range(8)]
    with tint(mb, '#A8704A'):
        for q0, q1, y0, y1 in ((q, q, w, -w), (q, r, -w, -w), (r, q, w, w)):
            P_ = lambda a, rr, y: Vector((math.cos(a)*rr, y, math.sin(a)*rr))
            for i in range(n):
                a, b = 6.28319*i/n, 6.28319*(i+1)/n; c = T[int(i*8/n)]*(.55 if q0 == q1 else 1); f = [P_(a, q0, y0), P_(b, q0, y0), P_(b, q1, y1), P_(a, q1, y1)]; o = Vector((0, y0, 0)) if q0 != q1 else -P_((a+b)/2, 1, 0)
                f = f if (f[1]-f[0]).cross(f[2]-f[0]).dot(o) > 0 else f[::-1]; mb.add(f, [(0, 1, 2, 3)], [uv(W_PAINT[i % 4], .1+.2*x, .2+.5*y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], [c]*4, smooth=False)
    with put(mb, 0, 0, 0, 0, 90): lathe(mb, [(r-.012, -w-.006, .7), (r+.016, -w-.004, 1.), (r+.016, w+.004, 1.), (r-.012, w+.006, .7)], IRON, n=n)
    with tint(mb, '#B47C50'):
        for i in range(8): a = 6.28319*(i+.5)/8; plank(mb, R, (math.cos(a)*r*.46, 0, math.sin(a)*r*.46), (r*.76, w*.9, .050), Matrix.Rotation(-a, 4, 'Y'), bev=.008)
        with put(mb, 0, 0, 0, 0, 90): m = w*1.9; lathe(mb, [(.052, m, .5), (.066, m*.7, .9), (.082, 0, 1.), (.066, -m, .95), (.045, -m-.015, .9), (0, -m-.02, .8)][::-1], CLEAN, n=L3(12, 8, 5))
    if C.lod < 2:
        with put(mb, 0, 0, 0, 0, 90):
            for z in (-.6, .6): lathe(mb, [(.068, z*m-.014, .7), (.079, z*m-.010, 1.), (.079, z*m+.010, 1.), (.068, z*m+.014, .7)], IRON, n=L3(12, 8, 5))
            lathe(mb, [(0, -m-.055, 1.), (.022, -m-.05, 1.), (.024, -m-.012, .7)], IRON, n=L3(7, 5, 4))


def _cy_axe(mb, R, p, d, side, L=.85, col=CY_HAFT, big=1.):
    """Ascia intera: piede del manico in p, manico lungo d, taglio verso side. Ferro a cuneo con la guancia larga."""
    M0 = mb.M; mb.M = M0 @ Matrix.Translation(Vector(p)) @ _cy_frame(Vector(d), Vector(side)); z = L-.075
    with tint(mb, col): root(mb, R, [Vector((-.022, 0, 0)), Vector((.012, 0, L*.45)), Vector((0, 0, L))], .021, .019, col, .15)
    S = [(-.062, .026, -.036, .036), (.030, .029, -.034, .036), (.085, .016, -.048, .044), (.150, .009, -.092, .066), (.178, .0015, -.108, .078)]; V, c_, F = [], [], []; k = len(S)
    for i, (x, t, a, b) in enumerate(S): V += [(x*big, sy*t, z+q*big) for sy, q in ((-1, a), (1, a), (1, b), (-1, b))]; c_ += [((.50, .56, .62), (.52, .58, .64), (.56, .62, .67), (.80, .86, .90), (1., 1., 1.))[i]]*4
    for i in range(k-1): F += [(4*i+j, 4*i+4+j, 4*i+4+(j+1) % 4, 4*i+(j+1) % 4)[::-1] for j in range(4)]
    F += [(0, 1, 2, 3)[::-1], (4*k-4, 4*k-3, 4*k-2, 4*k-1)]; F = [_cy_out(V, f, Vector((.05*big, 0, z))) for f in F]
    o = getattr(mb, 't', None); mb.t = hx('#B4BCC2'); mb.add(V, F, [uv(PLASTER, .45, .5)]*len(V), c_, smooth=False); mb.t = o; mb.M = M0


def _cy_out(V, f, c):
    """Orienta la faccia verso l'esterno rispetto al centro c."""
    p = [Vector(V[i]) for i in f]; n = (p[1]-p[0]).cross(p[2]-p[0]); return tuple(f) if n.dot(sum(p, Vector())/len(p)-c) > 0 else tuple(f[::-1])


def _cy_cask(mb, R, h, r0, r1, r2, hoops, lid=None, floor=.12, cols=('#BE7C4E', '#C98A58', '#B07048', '#C48452')):
    """Barile a doghe vere: raggi al piede, alla pancia e in bocca. lid = quota del coperchio incassato, None = aperto con l'interno in ombra."""
    n = L3(18, 12, 7); m = L3(4, 2, 1); q = lambda t: r1-(r1-(r0 if t < .5 else r2))*(abs(2*t-1)**1.8)
    for i in range(n):
        a0, a1 = 6.28319*i/n, 6.28319*(i+1)/n; am = (a0+a1)/2; rg = W_PAINT[R.randrange(len(W_PAINT))]; u0 = R.uniform(0, .5); k = R.uniform(.82, 1.08); e = L3(R.uniform(-.006, .006), 0, 0); vs, us, cs = [], [], []
        for j in range(m+1):
            t = j/m; z = t*(h+e)
            for a, g, s_ in ((a0, 1., .50), (am, 1.022, 1.), (a1, 1., .50)): rr = q(t)*g; vs.append((math.cos(a)*rr, math.sin(a)*rr, z)); us.append(uv(rg, u0+t*h/2.1, .15+.35*((a-a0)/(a1-a0)))); cs.append(k*s_*(.80 if j == 0 else 1))
        F = [(3*j+i_, 3*j+i_+1, 3*j+i_+4, 3*j+i_+3) for j in range(m) for i_ in (0, 1)]
        zt = h+e; ri = r2-.030; b = len(vs)                                                      # spessore della bocca e parete interna fino al fondo
        vs += [(math.cos(a)*r2, math.sin(a)*r2, zt) for a in (a0, am, a1)]+[(math.cos(a)*ri, math.sin(a)*ri, zt) for a in (a0, a1)]; us += [uv(rg, .4, .3+.1*i_) for i_ in range(5)]; cs += [1.12*k]*5; F.append((b, b+1, b+2, b+4, b+3))
        zz = lid if lid is not None else floor; b = len(vs); vs += [(math.cos(a)*rr, math.sin(a)*rr, z_) for z_, rr in ((zt, ri), (zz, ri)) for a in (a0, a1)]; us += [uv(rg, u, v) for u in (.1, .4) for v in (.2, .5)]; cs += [.72*k]*2+[.34]*2; F.append((b, b+1, b+3, b+2))
        with tint(mb, cols[R.randrange(len(cols))]): mb.add(vs, F, us, cs, smooth=False)
    for t in hoops: a, b = max(0, t-.028/h), t+.028/h; lathe(mb, [(q(a)*1.0, a*h, .6), (q(a)*1.022+.009, a*h+.004, .95), (q(b)*1.022+.009, b*h-.004, 1.05), (q(b)*1.0, b*h, .6)], IRON, n=n)
    z = lid if lid is not None else floor; _cy_disc(mb, R, 0, 0, z, r2-.028, 1. if lid is not None else .42)


def _cy_disc(mb, R, x, y, z, r, k=1., th=0., col='#CF9A62', w=4):
    """Fondo o coperchio tondo di assi accostate, piatto (th = 0) o con lo spessore."""
    n = w if C.lod < 2 else 1
    for i in range(n):
        a, b = -r+2*r*i/n+.003, -r+2*r*(i+1)/n-.003; f = lambda y_: math.sqrt(max(0, r*r-y_*y_)); m = L3(4, 3, 3) if n > 1 else 6; Y_ = [lerp(a, b, j/m) for j in range(m+1)]; P_ = [(f(v), v) for v in Y_]+[(-f(v), v) for v in Y_[::-1]]; P_ = [p for j, p in enumerate(P_) if math.dist(p, P_[j-1]) > 1e-3]
        c = k*R.uniform(.82, 1.08); rg = W_PAINT[R.randrange(len(W_PAINT))]; q = len(P_); U = [uv(rg, .3+px*.45, .5+.8*(py-(a+b)/2)) for px, py in P_]
        with tint(mb, col):
            mb.add([(x+px, y+py, z) for px, py in P_], [tuple(range(q))], U, [c]*q, smooth=False)
            if th: mb.add([(x+px, y+py, z) for px, py in P_]+[(x+px, y+py, z-th) for px, py in P_], [(q+j, q+(j+1) % q, (j+1) % q, j) for j in range(q)]+[tuple(range(2*q-1, q-1, -1))], U+U, [c*.7]*q+[c*.45]*q, smooth=False)


def _cy_coil(mb, R, c, M_, rings, r, m=26, col=CY_ROPE, free=None):
    """Matassa: giri (raggio, quota) nel piano XY della matrice M_ centrata in c, uno dentro l'altro con un poco di disordine. free = punti del capo libero."""
    m = L3(m, 12, 6); c = Vector(c); X = M_.to_3x3(); rings = rings if C.lod == 0 else rings[::2]; a0 = 0.; r = r*L3(1, 1.25, 1.5)
    for k, (q, z) in enumerate(rings):
        ph, e, a0 = R.uniform(0, 6.28), R.uniform(.010, .026), a0+.9; g = lambda a: c+X @ Vector((math.cos(a)*(q+e*math.sin(2*a+ph)), math.sin(a)*(q+e*math.sin(2*a+ph)), z+.35*e*math.sin(3*a+ph)))
        cord(mb, [g(a0+6.28319*i/m) for i in range(m+1)], r, col)
    if free: cord(mb, free, r, col); _cy_knot(mb, free[-1], r, col)


def _cy_curve(P_, m):
    """Curva morbida per i punti dati."""
    P_ = [Vector(p) for p in P_]; Q = []; k = len(P_)-1
    for i in range(m+1):
        t = i/m*k; a = min(int(t), k-1); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(k, a+2)]; Q.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    return Q


# ---------------------------------------------------------------- 1) carretto degli attrezzi
def _cy_saw_hoop(mb, c, r, turns=1.75):
    """Segone piegato a cerchio per il trasporto, nel piano XZ: nastro d'acciaio coi denti in fuori, due impugnature e le legature."""
    n = L3(34, 16, 8); f = lambda i: (lambda a: (a, r*(1-.10*i/n), -.016*i/n))(math.radians(100)+turns*6.28319*i/n); o = getattr(mb, 't', None); mb.t = hx('#B4BCC2'); V, cs = [], []
    for i in range(n+1): a, q, y = f(i); d = Vector((math.cos(a), 0, math.sin(a))); V += [Vector(c)+d*q+Vector((0, y-.004, 0)), Vector(c)+d*(q-.044)+Vector((0, y-.004, 0)), Vector(c)+d*q+Vector((0, y+.004, 0)), Vector(c)+d*(q-.044)+Vector((0, y+.004, 0))]; cs += [1., .68, .8, .55]
    F = []
    for i in range(n): a, b = 4*i, 4*i+4; F += [(a, b, b+1, a+1)[::-1], (a+2, a+3, b+3, b+2)[::-1], (a, a+2, b+2, b)[::-1], (a+1, b+1, b+3, a+3)[::-1]]
    mb.add(V, F, [uv(PLASTER, .45, .5)]*len(V), cs, smooth=False)
    if C.lod == 0:
        for i in range(n): p, q = V[4*i], V[4*i+4]; t = (p+q)/2+((p+q)/2-Vector(c)).normalized()*.015; h_ = (p+q)/2; mb.add([p, h_, p.lerp(h_, .5)+(t-h_), h_, q, h_.lerp(q, .5)+(t-h_)], [(0, 1, 2), (2, 1, 0), (3, 4, 5), (5, 4, 3)], [uv(PLASTER, .45, .5)]*6, [.8, .8, 1.]*2, smooth=False)
    mb.t = o
    for i in (0, n): a, q, y = f(i); d = Vector((math.cos(a), 0, math.sin(a))); p = Vector(c)+d*(q-.02)+Vector((0, y, 0)); _cy_haft(mb, p-d*.05, p+d*.10, .017)


def _cy_haft(mb, a, b, r, col=CY_HAFT): 
    with tint(mb, col): log(mb, random.Random(int(1e4*abs(a.x+b.z))), a, b, r, r*.92, wob=.06, seg=1)


def forest_tool_cart(R):
    """Carretto a mano fermo sul puntello, stanghe a terra: porta ai cantieri i manici, il segone a cerchio e le corde sotto il telo cerato."""
    mb = MB(); W, Y0, Y1, zb, zs = .43, -.25, 1.0, .53, .95; ya, rw, xw = .42, .415, .580; Q = _cy_sub(R)
    pick = lambda: tint(mb, Q.choice(CY_WOOD))
    with put(mb, 0, 0, 0):
        for sg in (-1, 1):                                                                        # telaio: longheroni, assale coi cuscini, ruote
            with tint(mb, CY_WOOD[2]): plank(mb, R, (sg*(W-.05), (Y0+Y1)/2, zb-.05), (.075, Y1-Y0+.10, .09), long=1); plank(mb, R, (sg*(W-.05), ya, rw+.045), (.085, .20, .075), long=1)
            with put(mb, sg*xw, ya, rw+.016, 90 if sg < 0 else -90): _cy_wheel(mb, Q, rw, .034)
        with tint(mb, CY_DARK): log(mb, R, (-xw+.02, ya, rw+.016), (xw-.02, ya, rw+.016), .040, .040, wob=.05, seg=1); [plank(mb, R, (0, y, zb-.05), (2*W-.12, .07, .08)) for y in (Y0+.02, Y1-.04)]
        n = L3(6, 4, 2)
        for i in range(n):                                                                        # fondo
            with pick(): plank(mb, R, (0, Y0+(Y1-Y0)*(i+.5)/n, zb+.012), (2*W, (Y1-Y0)/n-.008, .03))
        for sg in (-1, 1):                                                                        # sponde: due assi con la fessura, corrente in cima
            for z, h in ((.655, .165), (.838, .150)):
                with pick(): plank(mb, R, (sg*W, (Y0+Y1)/2, z), (.026, Y1-Y0-.02, h), Matrix.Rotation(Q.gauss(0, .006), 4, 'X'), long=1)
            with tint(mb, CY_WOOD[3]): plank(mb, R, (sg*W, (Y0+Y1)/2, zs-.012), (.055, Y1-Y0+.03, .042), long=1)
        for y in (Y0, Y1):
            for z, h in ((.655, .165), (.838, .150)):
                with pick(): plank(mb, R, (0, y, z), (2*W-.02, .026, h), Matrix.Rotation(Q.gauss(0, .006), 4, 'Y'))
            with tint(mb, CY_WOOD[3]): plank(mb, R, (0, y, zs-.012), (2*W+.02, .055, .042))
        for sg in (-1, 1):                                                                        # montanti fuori dalle sponde: quelli davanti sporgono, quelli dietro stanno sotto il telo
            for y, zt in ((Y0+.045, 1.10), (Y1-.045, zs+.005), (.40, zs-.03)):
                with tint(mb, CY_DARK if y == .40 else CY_WOOD[1]): plank(mb, R, (sg*(W+.030), y, (zb-.09+zt)/2), (.040, .062, zt-zb+.09), long=2)
                if C.lod == 0: [_cy_nail(mb, sg*(W+.050), y, z, sg) for z in (.655, .84)]
        # stanghe: imperniate sul davanti del telaio, vanno a terra e finiscono in un'impugnatura
        for sg in (-1, 1):
            x = sg*(W+.030); P_ = [(x, .06, zb-.035), (x, -.24, zb-.075), (x*.97, -.62, .285), (x*.92, -.96, .085), (x*.90, -1.17, .040)]; root(mb, Q, P_, .043, .030, CY_WOOD[3], .12)
            with put(mb, x, -.10, zb-.055, 0, 0, 90*sg): lathe(mb, [(.026, .020, .7), (.030, .052, 1.), (.018, .064, 1.1), (0, .066, 1.1)], IRON, n=L3(8, 6, 4))
            if C.lod == 0: _cy_ring(mb, (x*.97, -.60, .297), Vector((0, .80, .60)), .046, 3); _cy_ring(mb, (x*.905, -1.05, .062), Vector((0, .97, .24)), .040, 5, .010)
        with tint(mb, CY_WOOD[2]):                                                                # puntello a forcella sotto la traversa davanti
            log(mb, Q, (0, Y0+.02, zb-.09), (0, Y0-.05, -.05), .036, .032, wob=.12, seg=2)
            for sg in (-1, 1): log(mb, Q, (sg*.20, Y0+.02, zb-.085), (0, Y0-.02, .20), .022, .020, wob=.12, seg=1)
        plank(mb, Q, (0, Y0-.05, .012), (.20, .13, .035)); wrap(mb, 0, Y0-.022, .19, .040, 2, CY_ROPE) if C.lod == 0 else None
        # carico: manici grezzi in catasta che reggono il telo, i piu' alti sporgono sopra la sponda
        r = .054; Z = lambda k: zb+.03+r+k*r*1.76
        for k in range(6):
            m = 7-k if k < 5 else 2
            for i in range(m):
                a = .02+Q.uniform(-.03, .03)-(0 if k < 4 else Q.uniform(.30, .52)); b = (.96, .96, .92, .86, .78, .66)[k]
                with tint(mb, Q.choice(('#D9A864', '#E0AE6C', '#C79458', '#E8C08A'))): log(mb, Q, ((i-(m-1)/2)*2*r*1.0, a, Z(k)), ((i-(m-1)/2)*2*r*1.0, b, Z(k)), r*.98, r*.92, wob=.05, seg=1)
        # telo: segue il mucchio, passa sopra le sponde e pende fuori; dietro cade ad angolo
        E, B, sd = W+.050, Y1+.045, Q.uniform(0, 60); H = .235; yr = (.30, .74); S_, T0, T1 = E+H, .10, B+H
        nip = lambda y: max(math.exp(-((y-q)/.055)**2) for q in yr)
        def top(x, y): q = min(1, abs(x)/E); e = max(0, min(1, (y-.58)/(B-.58))); e = e*e*(3-2*e); g = 1-e; return zs+.028+g*(.262*(1-q**1.6)+(.013*math.sin(y*19+x*5+sd)+.012*math.sin(x*15-y*6+sd))*(1-q*.8)*(1-nip(y)))
        def drape(s_, t):
            ds, dt = max(0, abs(s_)-E), max(0, t-B); sg = math.copysign(1, s_); d = math.hypot(ds, dt); x, y = sg*min(abs(s_), E), min(t, B); z = top(x, y)
            if d < 1e-6: return Vector((x, y, z))
            fold = (.5+.5*math.sin((t*21 if ds > dt else s_*19)+sd))*(.35 if dt < 1e-6 and nip(t) > .5 else 1); o = .004+(.020+.032*fold*(1 if dt > ds else .42))*min(1, d/.12)+.16*min(ds, dt)*min(1, d/.2)
            return Vector((x+sg*o*ds/d, y+o*dt/d, z-min(d, H*1.10)*(1+.10*math.sin((t if ds > dt else s_)*7+sd))))
        nu, nv = L3(30, 14, 7), L3(20, 9, 5); g = lambda u, v: drape(lerp(-S_, S_, u), lerp(T0+.035*math.sin(u*15+sd), T1, v))
        def shade(u, v): p, a, b = g(u, v), g(max(0, u-.02), v), g(min(1, u+.02), v); c_, e = g(u, max(0, v-.02)), g(u, min(1, v+.02)); return .92+.11*math.sin(u*31+v*9+sd)+3.2*(p-(a+b+c_+e)/4).dot(Vector((p.x, p.y-.4, .6)).normalized())
        CLOTH_UV = lambda u, v: (.40+.14*tri_wave(u*2), .35+.20*v)                               # riquadro d'intonaco senza crepe
        with tint(mb, '#7AA0A8'):
            f0 = len(mb.f); sheet(mb, g, nu, nv, PLASTER, lambda u, v: max(.55, min(1.15, shade(u, v))), CLOTH_UV); low = lambda u, v: (lambda p: p+(Vector((0, .35, 0))-Vector((p.x, p.y*.8, 0))).normalized()*.004-Vector((0, 0, .010)))(g(u, v)); sheet(mb, low, nu, nv, PLASTER, .55, flip=True)
        if C.lod < 2:                                                                            # orlo arrotolato
            k = L3(24, 10, 4); hem = [g(i/nu, 0) for i in range(nu+1)]+[g(1, j/nv) for j in range(1, nv+1)]+[g(1-i/nu, 1) for i in range(1, nu+1)]+[g(0, 1-j/nv) for j in range(1, nv+1)]; cord(mb, hem, .0085, TEAL)
        for q in yr:                                                                             # due corde sopra il telo, fissate ai pioli del telaio
            m = L3(26, 12, 6); P_ = [drape(lerp(-S_*.99, S_*.99, i/m), q) for i in range(m+1)]; P_ = [p+Vector((math.copysign(.011, p.x) if abs(p.x) >= E else 0, 0, .011 if abs(p.x) < E+.01 else 0)) for p in P_]
            for sg in (-1, 1): a = P_[0 if sg < 0 else -1]; b = Vector((sg*(W+.062), q+.02, zb+.055)); P_ = [b]+P_ if sg < 0 else P_+[b]
            cord(mb, P_, .0145, CY_ROPE)
            for sg in (-1, 1): _cy_haft(mb, Vector((sg*(W-.005), q+.02, zb+.045)), Vector((sg*(W+.080), q+.02, zb+.062)), .015, '#8E5232'); _cy_knot(mb, (sg*(W+.062), q+.02, zb+.058), .020)
        # sul davanti: segone a cerchio e matassa appesi ai pioli della sponda
        for x in (-.215, .205): _cy_haft(mb, Vector((x, Y0+.01, .885)), Vector((x, Y0-.105, .905)), .015, '#8E5232')
        _cy_saw_hoop(mb, (.205, Y0-.050, .745), .195)
        if C.lod < 2: _cy_ring(mb, (.205+.180*math.cos(5.5), Y0-.058, .745+.180*math.sin(5.5)), Vector((math.sin(5.5), 0, -math.cos(5.5))), .036, 2, .009); _cy_ring(mb, (.205+.180*math.cos(3.9), Y0-.058, .745+.180*math.sin(3.9)), Vector((math.sin(3.9), 0, -math.cos(3.9))), .036, 2, .009)
        V_ = Matrix.Rotation(math.pi/2, 4, 'X'); _cy_coil(mb, Q, (-.215, Y0-.048, .765), V_, [(.135, .012), (.150, -.012), (.120, .030)], .0165, 22, free=_cy_curve([(-.09, Y0-.06, .72), (-.075, Y0-.055, .60), (-.09, Y0-.05, .49)], L3(8, 4, 2)))
        if C.lod < 2: _cy_ring(mb, (-.215, Y0-.045, .628), Vector((1, 0, 0)), .042, 3, .010)
    _cy_grass(mb, R, [(-.60, .10), (.60, .72), (-.52, .80), (.08, -.40), (.62, .15), (-.46, -1.08)], 5)
    return mb, [((-W-.05, Y0-.08, .42), (W+.05, Y1+.05, 1.22)), ((-xw-.07, ya-rw, 0), (-xw+.05, ya+rw, .84)), ((xw-.05, ya-rw, 0), (xw+.07, ya+rw, .84)), ((-W-.08, -1.18, 0), (W+.08, Y0-.08, .42), .10, .52)]


def _cy_nail(mb, x, y, z, sg):
    o = getattr(mb, 't', None); mb.t = None; d = .009; q = [(x+sg*.0015, y-d, z-d), (x+sg*.0015, y+d, z-d), (x+sg*.0015, y+d, z+d), (x+sg*.0015, y-d, z+d)]; mb.add(q, [(0, 1, 2, 3)[::sg]], [uv(IRON, .3+.2*i, .5) for i in range(4)], [.9]*4, smooth=False); mb.t = o


def _cy_ring(mb, c, d, r, k=3, t=.012, col=CY_ROPE):
    """Legatura: k giri di corda attorno all'asse d in c."""
    M_ = _cy_frame(d, Vector((0, .3, 1)) if abs(d.normalized().z) < .8 else Vector((1, .2, 0))).to_3x3(); m = L3(9, 6, 4)*k; cord(mb, [Vector(c)+M_ @ Vector((math.cos(a)*r, math.sin(a)*r, (a/6.28319-k/2)*t*1.9)) for a in (6.28319*k*i/m for i in range(m+1))], t, col)


# ---------------------------------------------------------------- 2) mezza botte delle asce
def forest_axe_barrel(R):
    """Mezza botte cerchiata: sei asce e due manici di ricambio appoggiati al bordo, ferri in alto."""
    mb = MB(); Q = _cy_sub(R); h, r2 = .54, .345; _cy_cask(mb, Q, h, .285, .350, r2, (.12, .46, .88), None, .06); ri = r2-.030
    for i in range(8):
        a = (8, 47, 100, 148, 196, 232, 281, 330)[i]+Q.uniform(-4, 4); ax = i not in (2, 6); L = (.90, 1.04, 0, .84, .97, .88, 0, 1.0)[i] if ax else Q.uniform(.90, 1.05); t = polar(ri-.030, a, h); b = polar(.105, a+62, .070); d = (t-b).normalized()
        if ax: out = a+(20, 70, 0, 0, 40, -15, 0, -70)[i]; _cy_axe(mb, Q, b, d, polar(1, out), L, Q.choice(('#D9A864', '#C79458', '#E0AE6C')), Q.uniform(.95, 1.12))
        else: root(mb, Q, [b, b+d*L*.5+Vector((0, 0, .006)), b+d*L], .023, .020, '#E8C08A', .2)
    moss_run(mb, Q, lambda t: polar(.31, 360*t, .01), 5, (.05, .09)); _cy_grass(mb, R, [tuple(polar(.38, a))[:2] for a in (20, 110, 165, 250, 300)], 6); chips(mb, Q, .1, -.48, .18, 5)
    return mb, [((-.31, -.31, 0), (.31, .31, h)), ((-.24, -.24, h), (.24, .24, .95))]


# ---------------------------------------------------------------- 3) matasse di corda da traino
def forest_hauling_ropes(R):
    """Tre matasse di corda da traino: due a terra, una in piedi contro il ceppo; dal capo libero parte il gancio di legno."""
    mb = MB(); Q = _cy_sub(R); r = .036; I = Matrix(); cx, cy = .42, .34
    bark_log(mb, Q, (cx, cy, -.12), (cx+.01, cy, .50), .27, .235, col='#B0684A', seg=L3(3, 2, 1))
    for i in range(L3(4, 4, 0)): a = 90*i+Q.uniform(-20, 20); c = Vector((cx, cy, 0)); root(mb, Q, [c+polar(.20, a, .20), c+polar(.31, a+4, .06), c+polar(.48, a+9, -.05)], .085, .025, '#B0684A')
    end = _cy_curve([(-.78, -.22, .035), (-.70, -.52, .034), (-.36, -.66, .034), (.02, -.56, .034), (.30, -.66, .036), (.52, -.60, .040)], L3(18, 9, 5))
    _cy_coil(mb, Q, (-.42, -.16, 0), I, [(.37, .037), (.295, .037), (.355, .104), (.29, .106)], r, free=end)
    _cy_coil(mb, Q, (-.30, .50, 0), I, [(.27, .037), (.195, .038), (.24, .104)], r, free=_cy_curve([(-.09, .37, .09), (.00, .22, .045), (.03, .06, .036)], L3(8, 4, 2)))
    lean_ = 20; rq = .29; d = Vector((-.35, -1, 0)).normalized(); n = (d*math.cos(math.radians(lean_))+Vector((0, 0, math.sin(math.radians(lean_))))).normalized(); M_ = _cy_frame(n, Vector((0, 0, 1)))    # in piedi: tocca terra sotto e il ceppo dietro
    up = Vector((0, 0, 1))-n*n.z; up.normalize(); c = Vector((cx, cy, 0))+d*.392+Vector((0, 0, rq*up.z+.036+.036*n.z)); _cy_coil(mb, Q, c, M_, [(rq, -.038), (rq, .038), (rq-.066, -.03), (rq-.066, .040)], r)
    if C.lod < 2:                                                                                 # tre legature sulla matassa in piedi
        for a in (50, 175, 300): w = M_.to_3x3() @ polar(rq-.025, a); _cy_ring(mb, c+w, n.cross(w), .090, 2, .013, '#B89055')
    p = end[-1]; H_ = [p+Vector((-.03, .004, .008)), p+Vector((.19, .00, .013)), p+Vector((.280, .045, .016)), p+Vector((.255, .140, .016)), p+Vector((.155, .150, .014))]; root(mb, Q, H_, .040, .020, '#D9A864', .15)    # gancio ricavato da una forcella
    _cy_ring(mb, p+Vector((.03, .010, .010)), Vector((1, .1, 0)), .046, 4, .013, '#B89055')
    moss_run(mb, Q, lambda t: Vector((cx, cy, 0))+polar(.27, 360*t, .05), 1, (.06, .10)); _cy_grass(mb, R, [(.72, .30), (.60, .62), (.25, .66), (-.62, .42), (-.86, -.05), (-.10, -.36)], 5)
    return mb, [((cx-.25, cy-.25, 0), (cx+.25, cy+.25, .50)), ((-.76, -.50, 0), (-.08, .18, .16)), ((cx-.44, cy-.62, 0), (cx+.10, cy-.25, .58)), ((-.54, .26, 0), (-.06, .74, .11))]


# ---------------------------------------------------------------- 4) catasta di assi segate
def forest_plank_offcuts(R):
    """Assi appena segate in catasta: traversine a terra, listelli fra uno strato e l'altro per farle asciugare; davanti sfridi e trucioli."""
    mb = MB(); Q = _cy_sub(R); D, cy, L = .80, .15, 2.25; z = 0.
    for x in (-.86, 0, .86):
        with tint(mb, CY_WOOD[2]): plank(mb, Q, (x, cy, .035), (.13, D+.10, .11), Matrix.Rotation(Q.gauss(0, .02), 4, 'Z'), long=1, bev=.014)
    z = .092; n = L3(5, 5, 3); rows = 7
    for k in range(rows):
        m = n if k < rows-1 else max(2, n-2)
        for i in range(m):
            w = D/n-.012; l = L*Q.uniform(.95, 1.04); y = cy-D/2+D*(i+.5)/n+(0 if k < rows-1 else .02)
            with tint(mb, Q.choice(CY_PALE)): plank(mb, Q, (Q.uniform(-.045, .045), y, z+.022), (l, w, .044), Matrix.Rotation(Q.gauss(0, .006) if k < rows-1 else Q.gauss(0, .025), 4, 'Z'), bev=.007)
        z += .044
        if k < rows-1:
            if C.lod < 2:
                for x in (-.86, 0, .86):
                    with tint(mb, '#B07A48'): plank(mb, Q, (x+Q.gauss(0, .012), cy, z+.012), (.045, D+.02, .025), long=1, bev=.004)
            z += .024
    for x, y, zz, l, w, a, t in ((-.62, -.44, .025, .62, .13, 9, 0), (-.50, -.40, .068, .48, .10, -16, 0), (.18, -.47, .025, .44, .15, -6, 0), (.74, -.43, .024, .70, .11, 5, 0), (.80, -.45, .066, .34, .12, 38, 0), (-.13, -.40, .022, .22, .09, 70, 0)):    # sfridi a terra
        with tint(mb, Q.choice(CY_PALE)): plank(mb, Q, (x, y, zz), (l, w, .042), Matrix.Rotation(math.radians(a), 4, 'Z'), bev=.007)
    with tint(mb, BARK): lay(mb, Q, Vector((.36, -.51, .02)), Vector((.40, -.272, .40)), .17, .034, Vector((1, 0, 0)))    # sciavero con la corteccia appoggiato alla catasta
    chips(mb, Q, -.15, -.46, .34, 14); chips(mb, Q, .62, -.44, .30, 12); mound(mb, Q, .02, -.40, .78, .20, .022, '#F0BC78')
    _cy_grass(mb, R, [(-1.08, .40), (1.08, .30), (-1.05, -.12), (.5, .57), (-.4, .57)], 6)
    return mb, [((-L/2, cy-D/2, 0), (L/2, cy+D/2, z)), ((-.95, -.55, 0), (1.10, cy-D/2, .09))]


# ---------------------------------------------------------------- 5) barili di resina
def forest_barrel_stack(R):
    """Tre barili di resina: uno in piedi chiuso, uno col coperchio scostato e il mestolo, uno coricato e fermato dai cunei."""
    mb = MB(); Q = _cy_sub(R); h, rb = .80, .315; HP = (.055, .24, .76, .945)
    with put(mb, -.52, .16, 0, 20): _cy_cask(mb, Q, h, .255, rb, .255, HP, h-.035)
    zf = h-.10
    with put(mb, .18, .26, 0, 70): _cy_cask(mb, Q, h, .255, rb, .255, HP, zf-.02)
    with tint(mb, CY_RESIN): lathe(mb, [(.226, zf, .75), (.17, zf+.003, 1.), (0, zf+.004, 1.12)], PLASTER, (.18, .26, 0), n=L3(18, 10, 6))
    with put(mb, .18-.135, .26+.075, h+.036, 24, 0, 0): _cy_disc(mb, Q, 0, 0, 0, .262, 1., .030, '#C98A58'); [plank(mb, Q, (x, 0, .012), (.05, .40, .026), long=1, bev=.005) for x in (-.09, .09)] if C.lod < 2 else None
    # mestolo: coppa di legno nella resina, manico appoggiato al bordo verso il davanti
    a = Vector((.245, .235, zf+.020)); b = Vector((.60, .02, h+.215))
    with tint(mb, '#E0AE6C'): lathe(mb, [(0, -.050, .6), (.045, -.040, .8), (.062, .0, 1.), (.064, .025, 1.1), (.052, .025, .8), (.044, -.010, .5), (0, -.018, .45)], CLEAN, (a.x, a.y, a.z), n=L3(12, 8, 5))
    root(mb, Q, [a+Vector((.05, -.028, .02)), a.lerp(b, .5)+Vector((0, 0, -.012)), b], .017, .015, '#E0AE6C', .1)
    # barile coricato, asse lungo X, sopra due traversine con i cunei
    zc = rb+.052; yc = -.36; x0 = .10
    with put(mb, x0, yc, zc, 0, 0, 90), put(mb, 0, 0, 0, 14): _cy_cask(mb, Q, h, .255, rb, .255, HP, h-.035)
    with put(mb, x0+.004, yc, zc, 0, 0, 90): _cy_disc_back(mb, Q, .250)
    for x in (x0+.17, x0+h-.17):
        with tint(mb, CY_WOOD[2]): plank(mb, Q, (x, yc, .026), (.10, .60, .07), long=1, bev=.012)
        for sg in (-1, 1): _cy_wedge(mb, Q, x, yc+sg*.115, .058, sg)
    with put(mb, x0+h*.5, yc, zc+rb*1.02, 0): _cy_bung(mb)
    # colature di resina
    if C.lod < 2:
        for g, zt, l, w in ((248, h, .30, .020), (262, h, .17, .015), (300, h, .22, .016)): _cy_drip(mb, .18, .26, g, zt, l, w, rb, h)
        for g, l, w in ((236, .20, .018), (280, .12, .014)): _cy_drip(mb, -.52, .16, g, h, l, w, rb, h)
    with tint(mb, CY_RESIN): lathe(mb, [(.105, .000, .7), (.080, .012, 1.), (0, .016, 1.1)], PLASTER, (-.20, -.16, 0), n=L3(12, 7, 5), wob=.25)
    moss_run(mb, Q, lambda t: Vector((-.52, .16, 0))+polar(.27, 100+200*t, .01), 4, (.05, .10)); _cy_grass(mb, R, [(-.86, .10), (-.70, .46), (.02, .58), (.50, .46), (.86, .06), (-.10, -.50), (.92, -.52)], 6); fern(mb, Q, -.18, .52, 0, .32, 6)
    return mb, [((-.80, -.12, 0), (-.24, .44, h)), ((-.10, .0, 0), (.46, .54, h)), ((x0, yc-.29, 0), (x0+h, yc+.29, zc+rb))]


def _cy_bung(mb):
    """Tappo di legno sulla pancia."""
    with tint(mb, '#D9A864'): lathe(mb, [(.034, -.012, .7), (.030, .030, 1.), (0, .036, 1.1)], CLEAN, n=L3(8, 6, 4))


def _cy_disc_back(mb, R, r):
    """Fondo del barile coricato: disco girato verso il piede, chiude il lato aperto."""
    with put(mb, 0, 0, .02, 0, 180): _cy_disc(mb, R, 0, 0, 0, r, .9)


def _cy_wedge(mb, R, x, y, z, sg):
    """Cuneo di legno: lato alto verso fuori, piano inclinato contro la pancia del barile."""
    w, a, b, h = .045, 0, .15, .095; V = [(x+s_*w, y+sg*q, zz) for s_ in (-1, 1) for q, zz in ((a, z), (b, z), (b, z+h), (a, z+.008))]; c = Vector((x, y+sg*.09, z+.03)); F = [_cy_out(V, f, c) for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; rg = W_PAINT[1]
    with tint(mb, '#D9A062'): [mb.add([V[i] for i in f], [(0, 1, 2, 3)], [uv(rg, .1, .3), uv(rg, .25, .3), uv(rg, .25, .6), uv(rg, .1, .6)], [k]*4, smooth=False) for f, k in zip(F, (.8, .85, .6, .95, 1.05, .8))]


def _cy_drip(mb, cx, cy, g, zt, l, w, rb, h):
    """Colatura che scende dal bordo seguendo la pancia, con la goccia gonfia in fondo."""
    n = L3(6, 3, 2); d = polar(1, g); s_ = Vector((-d.y, d.x, 0)); V, cs = [], []
    for i in range(n+1):
        t = i/n; z = zt+.004-l*t; q = min(1, max(0, z/h)); r = (rb-(rb-.255)*abs(2*q-1)**1.8)*1.022+.012; k = w*(1.25-.75*math.sin(math.pi*min(1, t*1.15)))*(1 if i < n else .45); c = Vector((cx, cy, z))+d*r; V += [c-s_*k-d*.010, c+d*.010*(1+t), c+s_*k-d*.010]; cs += [.75, 1.15, .75]
    F = [f for i in range(n) for f in ((3*i, 3*i+3, 3*i+4, 3*i+1), (3*i+1, 3*i+4, 3*i+5, 3*i+2))]
    with tint(mb, CY_RESIN): mb.add(V, F, [uv(PLASTER, .5, .5)]*len(V), cs)


for _f in (forest_tool_cart, forest_axe_barrel, forest_hauling_ropes, forest_plank_offcuts, forest_barrel_stack): LATE[_f.__name__] = _f; BARE.add(_f.__name__)   # l'erba ai piedi e' gia' nei pezzi
