# Interni di Cedar Deep: la corderia tonda sull'albero (cd_ring_east), famiglia di chi sale sui cedri per legarli e curarli, e di nascosto ripianta.
# Regola di storia: nei cedri vivi mai chiodi ne' ramponi. Tutto si lega, si imbottisce o si tiene con cavicchi di legno.
C56_WOOD, C56_PALE, C56_DARK = '#96643A', '#C89A5E', '#5E3C26'
C56_TEAL = ('#4E7672', '#587F7A', '#466C6A')
C56_ROPE, C56_ROPE2 = '#DCC290', '#B98E54'
C56_COPPER, C56_BARK, C56_SOIL = '#C2713E', '#8E5C3E', '#4A3024'
C56_GREENS = ('#4E8258', '#5F9560', '#3F7050', '#86B268')
C56_RIBBONS = ('#B8402E', '#E0A83E', '#3E7E80', '#EFE0BC', '#7E4A78', '#D97A3A', '#4E6EA0', '#D98A94', '#8E2E3A', '#A8B44A', '#7EB0B8')


# ---------- aiuti ----------
def c56_path(pts, step, closed=False):
    """Curva morbida per i punti dati, ricampionata a passo regolare: lista di (punto, posizione 0..n nella lista di partenza)."""
    P = [Vector(p) for p in pts]
    n = len(P)
    at = (lambda i: P[i % n]) if closed else (lambda i: P[i] if 0 <= i < n else (P[0]*2-P[1] if i < 0 else P[-1]*2-P[-2]))
    out = []
    for i in range(n if closed else n-1):
        a, b, c, d = at(i-1), at(i), at(i+1), at(i+2)
        k = max(1, round((c-b).length/step))
        for j in range(k):
            t = j/k
            out.append((.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3), i+t))
    if not closed:
        out.append((P[-1], n-1))
    return out


def c56_rope(mb, pts, r, col=C56_ROPE, closed=False, step=2.9, twist=.80, lay=.19):
    """Corda ritorta: tre legnoli veri che girano attorno all'asse. lay=0 per un cordino liscio."""
    C = [p for p, _ in c56_path(pts, r*step, closed)]
    m = len(C)
    if closed:
        twist = max(1, round(twist*m/2.0944))*2.0944/m                                                          # i legnoli si richiudono su se stessi
    base = hx(col)
    vs, us, cs = [], [], []
    N = None
    for i, p in enumerate(C):
        a, b = (C[i-1], C[(i+1) % m]) if closed else (C[max(i-1, 0)], C[min(i+1, m-1)])
        T = (b-a).normalized()
        N = T.orthogonal() if N is None else N-T*N.dot(T)
        N.normalize()
        B = T.cross(N)
        for j in range(6):
            w = 6.2832*j/6+twist*i*(1 if lay else 0)
            q = r*(1+lay*.35 if j % 2 == 0 else 1-lay)
            vs.append(p+(N*math.cos(w)+B*math.sin(w))*q)
            us.append(uv(PLASTER, .3+.02*j, .3+.3*tri_wave(i*.08)))
            cs.append(tuple(c*(1.06 if j % 2 == 0 else (.66 if lay else .92)) for c in base))
    L = m if closed else m-1
    fs = [(i*6+j, i*6+(j+1) % 6, ((i+1) % m)*6+(j+1) % 6, ((i+1) % m)*6+j) for i in range(L) for j in range(6)]
    if not closed:
        fs += [(5, 4, 3, 2, 1, 0), tuple((m-1)*6+j for j in range(6))]
    mb.add(vs, fs, us, cs)


def c56_ring(mb, c, r, t, col=IRONC, ax='z', sq=1.):
    """Anello pieno (toro) attorno all'asse ax; sq schiaccia la seconda direzione."""
    F = {'z': lambda a, q, h: (q*math.cos(a), q*math.sin(a)*sq, h), 'y': lambda a, q, h: (q*math.cos(a), -h, q*math.sin(a)*sq), 'x': lambda a, q, h: (h, q*math.cos(a), q*math.sin(a)*sq)}[ax]
    n = max(9, min(22, round(9+r*170)))                                                                          # pochi lati agli anellini, di piu' ai grandi
    m = 5 if t > .0044 else 4
    c = Vector(c)
    vs, cs = [], []
    for i in range(n):
        for j in range(m):
            b = 6.2832*j/m
            vs.append(c+Vector(F(6.2832*i/n, r+t*math.cos(b), t*math.sin(b))))
            cs.append(.84+.18*math.sin(b))
    fs = [(i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n) for j in range(m)]
    with tint(mb, col):
        mb.add(vs, fs, [uv(PLASTER, .4, .4)]*len(vs), cs)


def c56_strap(mb, pts, Ws, w, t, col, stitch=None, stripe=None, closed=False, step=.040):
    """Cinghia piatta con spessore: Ws da' la direzione della larghezza punto per punto. stitch = cucitura ai bordi, stripe = riga tessuta al centro."""
    C = c56_path(pts, step, closed)
    n = len(pts)
    m = len(C)
    Ws = [Vector(q) for q in (Ws if isinstance(Ws, list) else [Ws]*n)]
    base = hx(col)
    F = []
    for i, (p, s) in enumerate(C):
        a, b = (C[i-1][0], C[(i+1) % m][0]) if closed else (C[max(i-1, 0)][0], C[min(i+1, m-1)][0])
        T = (b-a).normalized()
        k = int(s)
        W = Ws[k % n].lerp(Ws[(k+1) % n if closed else min(k+1, n-1)], s-k)
        W = (W-T*W.dot(T)).normalized()
        F.append((p, W, T.cross(W)))
    vs, cs, us = [], [], []
    for i, (p, W, N) in enumerate(F):
        g = .94+.16*n3(p, 14.)
        for a, b, k in ((1, 1, 1.05), (-1, 1, 1.05), (-1, -1, .74), (1, -1, .74)):
            vs.append(p+W*(a*w/2)+N*(b*t/2))
            cs.append(tuple(c*k*g for c in base))
            us.append(uv(PLASTER, .3+.1*a, .3+.3*tri_wave(i*.06)))
    L = m if closed else m-1
    fs = [(i*4+j, i*4+(j+1) % 4, ((i+1) % m)*4+(j+1) % 4, ((i+1) % m)*4+j) for i in range(L) for j in range(4)]
    if not closed:
        fs += [(3, 2, 1, 0), tuple((m-1)*4+j for j in range(4))]
    mb.add(vs, fs, us, cs, smooth=False)
    if stripe:
        V, q = [], w*.17
        for p, W, N in F:
            V += [p+W*q+N*(t/2+.0012), p-W*q+N*(t/2+.0012)]
        mb.add(V, [(i*2, i*2+1, ((i+1) % m)*2+1, ((i+1) % m)*2) for i in range(L)], [uv(PLASTER, .4, .4)]*len(V), [hx(stripe)]*len(V))
    if stitch:
        V = []
        for i in range(0, L):
            (p, W, N), (p2, W2, N2) = F[i], F[(i+1) % m]
            for s in (-1, 1):
                a, b = p.lerp(p2, .18)+N*(t/2+.0014), p.lerp(p2, .72)+N*(t/2+.0014)
                e, h = W*(s*(w/2-.0075)), W*.0016
                V += [a+e+h, a+e-h, b+e-h, b+e+h]
        mb.add(V, [(i, i+1, i+2, i+3) for i in range(0, len(V), 4)], [uv(PLASTER, .4, .4)]*len(V), [hx(stitch)]*len(V), smooth=False)


def c56_loft(mb, rings, col, n=20, e=2.3, hollow=None):
    """Volume per anelli ovali dal basso in alto: (cx, cy, z, semilarghezza x, semilarghezza y, ombra). hollow = quanto scende il cavo in cima."""
    R_ = list(rings)
    if hollow:
        x, y, z, a, b, k = R_[-1]
        R_ += [(x, y, z-.001, a-.007, b-.007, .7), (x, y, z-hollow, a*.75, b*.75, .32)]
    vs, cs, us = [], [], []
    for x, y, z, a, b, k in R_:
        for i in range(n):
            q = 6.2832*i/n
            c, s = math.cos(q), math.sin(q)
            g = (abs(c)**e+abs(s)**e)**(-1/e)
            vs.append((x+a*c*g, y+b*s*g, z))
            cs.append(k)
            us.append(uv(PLASTER, .4+.15*c, .4+.15*s+z*.3))
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(R_)-1) for i in range(n)]
    fs += [tuple(range(n))[::-1], tuple((len(R_)-1)*n+i for i in range(n))]
    with tint(mb, col):
        mb.add(vs, fs, us, cs)


def c56_plate(mb, out, y0, y1, col, bev=.003):
    """Tavoletta sagomata: contorno (x, z) in senso antiorario visto da davanti, da y0 (davanti) a y1, con lo spigolo smussato."""
    cx, cz = sum(p[0] for p in out)/len(out), sum(p[1] for p in out)/len(out)
    ins = [(p[0]+(cx-p[0])*bev/max(.001, math.hypot(cx-p[0], cz-p[1])), p[1]+(cz-p[1])*bev/max(.001, math.hypot(cx-p[0], cz-p[1]))) for p in out]
    n = len(out)
    vs = []
    for ring, y in ((ins, y0), (out, y0+bev), (out, y1-bev), (ins, y1)):
        vs += [(x, y, z) for x, z in ring]
    fs = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]
    fs += [tuple(range(n)), tuple(3*n+i for i in range(n))[::-1]]
    with tint(mb, col):
        mb.add(vs, fs, [uv(W_PAINT[1], .3+.5*(z-cz), .5+1.5*(x-cx)) for x, _, z in vs], [1.05]*n+[.80]*n+[.78]*n+[.7]*n, smooth=False)


def c56_blade(mb, p, d, L, w, col, side):
    """Ago largo o foglia: rombo visibile dai due lati."""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(side)).normalized()*w/2
    V = [p, p+d*L*.45+s, p+d*L, p+d*L*.45-s]
    c = hx(col)
    C = [tuple(q*.78 for q in c), c, tuple(q*1.12 for q in c), c]
    mb.add(V+V, [(0, 1, 2, 3), (7, 6, 5, 4)], [uv(PLASTER, .4, .4)]*8, C+C, smooth=False)


def c56_peg(mb, x, z, out, r=.013, y0=-.01, col=C56_PALE):
    """Cavicchio di legno a muro, un po' in salita, con la testa grossa perche' niente scivoli via."""
    rod(mb, (x, y0, z), (x, -out, z+.02), r, col, r*.85, 10, W_PAINT[1])
    soft(mb, (x, -out-.004, z+.02-r*1.45), (r*2.9, r*2., r*2.9), col, 2.2, 0, 8, 5)


def c56_cedar(mb, R, x, y, z, h, tiers=4, k=5):
    """Piantina di cedro: fusto sottile e palchi di rametti piatti, piu' chiari in punta."""
    lx, ly = R.uniform(-.05, .05)*h, R.uniform(-.04, .04)*h
    at = lambda t: Vector((x+lx*t*t, y+ly*t*t, z+h*t))
    tube(mb, [at(0), at(.5), at(1)], h*.022+.0012, .0012, '#7E5A3A', 5, PLASTER, 3)
    s = (h/.2)**.6
    for j in range(tiers):
        t = lerp(.24, .90, j/max(1, tiers-1))
        L = h*lerp(.40, .10, j/max(1, tiers-1))
        a0 = 2.4*j+R.uniform(-.3, .3)
        for i in range(k):
            a = a0+6.2832*(i+R.uniform(-.12, .12))/k
            d = Vector((math.cos(a), math.sin(a), .16))
            p = at(t)
            view = (R.uniform(-.3, .3), -1., R.uniform(.6, 1.2))
            c56_blade(mb, p, d+Vector((0, 0, -.14)), L*1.05, .0062*s, C56_GREENS[(i+j) % 3], view)
            for q in ((.22, .46, .70) if L > .035 else (.35, .68)):                                                  # aghi a pettine, piu' corti verso la punta
                for g in (-1, 1):
                    e = Vector((math.cos(a+g*1.02), math.sin(a+g*1.02), .22))
                    c56_blade(mb, p+d*L*q-Vector((0, 0, .12*L*q)), e, L*(.40-.22*q), .0044*s, C56_GREENS[3 if q > .6 else (i+j+1) % 3], view)
    for i in range(4):
        c56_blade(mb, at(.92), (math.cos(1.57*i+.4)*.35, math.sin(1.57*i+.4)*.35, 1), h*.13, .0045*s, C56_GREENS[3], (.3, -1, .2))


def c56_barkpot(mb, R, x, y, z, r, h, col=C56_BARK):
    """Vasetto di corteccia arrotolata e cucita davanti con lo spago; dentro, terra."""
    turn(mb, [(0, 0, .5), (r*.80, 0, .6), (r*.86, h*.3, .9), (r*.96, h*.8, 1), (r*1.02, h, 1.1), (r*.90, h, .8), (r*.86, h*.84, .45)], col, (x, y, z), W_PAINT[1], 13, wob=.03)
    turn(mb, [(r*.90, h*.82, .8), (r*.5, h*.90, 1), (0, h*.93, 1)], C56_SOIL, (x, y, z), PLASTER, 12)
    for i in range(3):
        q = h*(.22+.26*i)
        yy = y-r*(.86+.12*q/h)-.0025
        for s in (-1, 1):
            c56_blade(mb, (x-s*.010, yy, z+q-.008), (s*.02, 0, .017), .026, .0040, '#E6D2A2', (0, -1, 0))


def c56_bow(mb, R, x, y, z, col, s=1.):
    """Nastro annodato a fiocco: due anse, il nodo, due code."""
    for g in (-1, 1):
        c56_strap(mb, [(x, y, z), (x+g*.022*s, y-.006*s, z+.013*s), (x+g*.032*s, y-.004*s, z+.001), (x+g*.018*s, y-.002*s, z-.007*s), (x, y-.003, z)], (0, 1, 0), .009*s, .0016, col, step=.016)
        c56_strap(mb, [(x, y-.004*s, z), (x+g*.012*s, y-.008*s, z-.020*s), (x+g*R.uniform(.012, .022)*s, y-.005*s, z-.044*s)], (1, 0, 0), .010*s, .0016, col, step=.020)
    soft(mb, (x, y-.004*s, z-.006*s), (.013*s, .010*s, .012*s), col, 2.2, 0, 8, 5)


def c56_brace(mb, p, c, q, w, col=C56_DARK):
    """Saetta curva in un pezzo solo, a sezione quadrata; p e q estremi, c punto di controllo."""
    p, c, q = Vector(p), Vector(c), Vector(q)
    pts = [p.lerp(c, t).lerp(c.lerp(q, t), t) for t in (0, .25, .5, .75, 1)]
    c56_strap(mb, pts, (1, 0, 0), w, w*.9, col, step=.035)


# ---------- oggetti che si toccano ----------
def c56_cone(m, Q):
    """Pigna di cedro aperta, coricata: ha gia' dato i semi; due sono rimasti li' accanto."""
    with put(m, -.045, 0, .036, 0, 0, 82):
        rod(m, (0, 0, -.016), (0, 0, .012), .007, '#6E4630', .009, 8)
        turn(m, [(0, -.002, .6), (.016, .004, .7), (.024, .030, .8), (.021, .060, .8), (.010, .082, .9), (0, .088, .9)], '#6A4230', reg=PLASTER, n=14)
        for i in range(64):
            t = i/63
            a = 2.39996*i
            r = .012+.017*math.sin(math.pi*(.12+.80*t))
            o = Vector((r*.70*math.cos(a), r*.70*math.sin(a), .002+.078*t))
            d = Vector((math.cos(a), math.sin(a), lerp(-.10, 1.3, t))).normalized()
            for lift, col in ((0, '#7E4E34'), (.0022, '#C08A56')):
                c56_blade(m, o+Vector((0, 0, lift)), d, .023-.006*t, .025-.008*t, col, (d.y, -d.x, 0) if abs(d.z) > .9 else (0, 0, 1))
    for x, y, a in ((.045, -.048, .3), (.068, -.030, 1.2)):
        soft(m, (x, y, 0), (.009, .006, .005), '#8A5230', 2, 0, 8, 5)
        c56_blade(m, (x, y, .003), (math.cos(a), math.sin(a), .10), .028, .013, '#D9B070', (0, 0, 1))


def c56_glove(m, Q):
    """Guanto da corda: palmo doppio di cuoio rosso, lucidato dalla fune. Un dito e' stato rifatto con filo verde."""
    c = '#B98450'
    soft(m, (0, 0, 0), (.088, .098, .034), c, 3., .04, 14, 8)
    soft(m, (0, -.002, .018), (.066, .070, .021), '#A24A34', 3.4, .02, 14, 6)
    for i, (x, L) in enumerate(((-.032, .058), (-.011, .070), (.011, .066), (.031, .050))):
        tube(m, [(x, .034, .017), (x*1.12, .034+L*.6, .024), (x*1.16, .034+L, .014)], .0125, .0105, c, 8, PLASTER, 3)
        soft(m, (x*1.16, .034+L, .004), (.021, .020, .020), c, 2.1, 0, 8, 5)
        if i == 2:
            for q in (.35, .50, .65):
                c56_ring(m, (x*1.09, .034+L*q, .0215), .0126, .0016, '#4E7A44', 'y')
    tube(m, [(.034, -.028, .016), (.058, -.006, .020), (.066, .024, .014)], .0140, .0110, c, 9, PLASTER, 4)
    soft(m, (.066, .024, .003), (.022, .022, .022), c, 2.1, 0, 8, 5)
    with put(m, 0, -.040, .018, 0, 90):
        c56_loft(m, [(0, 0, 0, .036, .015, .8), (0, 0, .012, .034, .015, .9), (0, 0, .050, .044, .019, 1), (0, 0, .054, .046, .020, 1.05)], '#8A4A32', 18, 2.2, .03)
    c56_strap(m, [(-.040, -.054, .018), (-.030, -.054, .034), (0, -.054, .038), (.030, -.054, .034), (.040, -.054, .018)], (0, 1, 0), .012, .003, '#5E3826')


def c56_seedbag(m, Q):
    """Bustina di semi di tela, chiusa con lo spago: ha una fogliolina secca cucita sopra per dire che albero e'."""
    soft(m, (0, 0, 0), (.084, .112, .026), '#E2CFA2', 4.5, .05, 18, 10)
    c56_strap(m, [(-.036, .034, .020), (0, .034, .0275), (.036, .034, .020)], (0, 1, 0), .034, .003, '#D2B47C', step=.014)
    c56_rope(m, [(-.044, .012, .008), (-.030, .012, .0265), (0, .012, .0300), (.030, .012, .0265), (.044, .012, .008)], .0021, '#A8432F')
    for g in (-1, 1):
        c56_rope(m, [(0, .012, .030), (g*.012, .004, .033), (g*.018, -.012, .029)], .0018, '#A8432F')
    for i in range(4):
        for g in (-1, 1):
            c56_blade(m, (0, -.040+.011*i, .0275), (g*.8, .7, .02), .020-.002*i, .0065, C56_GREENS[i % 3], (0, 0, 1))
    c56_blade(m, (0, -.046, .0280), (0, 1, 0), .052, .003, '#7E5A3A', (0, 0, 1))


def c56_drop(m, Q):
    """Goccia di resina raccolta ai piedi di un cedro ferito, su una scheggia di corteccia; dentro c'e' un ago verde."""
    soft(m, (0, 0, 0), (.092, .066, .014), '#7A4A34', 3.4, .14, 16, 7, W_PAINT[1])
    soft(m, (-.004, 0, .009), (.052, .040, .034), '#D8821E', 2.1, .05, 20, 12)
    soft(m, (.026, .008, .009), (.022, .020, .014), '#E39A2E', 2.1, .04, 14, 8)
    soft(m, (-.013, -.007, .0335), (.012, .008, .007), '#FFE2A0', 2, 0, 8, 5)
    c56_blade(m, (-.002, -.013, .036), (.5, .8, .06), .025, .0042, '#6E9A3E', (0, 0, 1))


# ---------- 1) la parete delle imbracature ----------
def c56_harness(mb, R, col, wool, cord, n=3):
    """Imbracatura appesa per gli spallacci al cavicchio (origine sul cavicchio, asse Y): cintura imbottita di lana, cosciali, fune di trattenuta."""
    zb = -.44
    P = [(.165*math.cos(6.2832*i/14), .076*math.sin(6.2832*i/14), zb-.012*math.sin(6.2832*i/14)) for i in range(14)]
    c56_strap(mb, P, (0, 0, -1), .078, .012, col, '#E6D2A2', None, True)
    c56_strap(mb, [(x*.945, y*.89, z) for x, y, z in P], (0, 0, -1), .104, .014, wool, None, None, True, .055)          # l'imbottitura sporge sopra e sotto il cuoio
    for y, q in ((-.074, -1), (.066, 1)):                                                                        # spallacci: piatti sul petto, girano sul cavicchio
        W = [(q, 0, 0), (q, 0, 0), (q*.6, .5, 0), (0, 1, 0), (-q*.6, .5, 0), (-q, 0, 0), (-q, 0, 0)]
        P = [(-.100, y, zb-.02), (-.094, y*.98, zb+.10), (-.058, y*.70, -.12), (0, y*.34, .021), (.058, y*.70, -.12), (.094, y*.98, zb+.10), (.100, y, zb-.02)]
        c56_strap(mb, P, W, .040, .008, col, '#E6D2A2')
    c56_strap(mb, [(-.086, -.079, -.235), (0, -.088, -.250), (.086, -.079, -.235)], (0, 0, 1), .030, .007, tuple_hex(col, .82))
    with put(mb, 0, -.096, -.250, 0, 0, 90):
        turn(mb, [(0, -.034, .7), (.008, -.032, .8), (.011, -.012, 1), (.007, 0, .8), (.011, .012, 1), (.008, .032, .9), (0, .034, .9)], C56_PALE, reg=PLASTER, n=10)
    for s in (-1, 1):
        x = s*.082
        L = [(x+.070*math.cos(6.2832*i/12), -.002+.056*math.sin(6.2832*i/12), zb-.250+.022*math.cos(6.2832*i/12)*s) for i in range(12)]
        c56_strap(mb, L, (0, 0, -1), .052, .011, col, '#E6D2A2', None, True)
        c56_strap(mb, [(p[0]*.93+x*.07, p[1]*.86, p[2]) for p in L], (0, 0, -1), .072, .012, wool, None, None, True, .050)
        for y in (-.066, .054):
            g = 1 if y > 0 else -1
            c56_strap(mb, [(s*.090, y*1.12, zb-.02), (s*.092, y*1.10, zb-.12), (s*.084, y, zb-.262)], (g, 0, 0), .026, .007, tuple_hex(col, .86))
        c56_ring(mb, (s*.176, -.010, zb-.022), .021, .0050, '#B88A46', 'x')                                   # anelli di bronzo: qui si aggancia la fune
        soft(mb, (s*.098, -.086, zb-.016), (.018, .010, .018), '#B88A46', 2, 0, 8, 5)
    c56_rope(mb, [(-.176, -.022, zb-.040), (-.182, -.050, zb-.16), (-.100, -.092, zb-.335), (.020, -.096, zb-.385), (.130, -.088, zb-.300), (.184, -.050, zb-.14), (.176, -.022, zb-.040)], .0078, cord)
    for s in (-1, 1):
        for i in range(n):
            c56_ring(mb, (s*.1775, -.027-.004*i, zb-.055-.012*i), .0098, .0042, '#A8432F', 'z')


def c56_shoe(m, Q, col, trim, s=1.):
    """Scarpa da salita: tomaia morbida e suola di corda cucita a spirale. Punta verso -Y. Niente ferro: morde la corteccia senza ferirla."""
    with put(m, 0, 0, 0, s=s):
        for z, c in ((.0085, C56_ROPE), (.0235, C56_ROPE2)):
            c56_rope(m, [(.043*math.cos(6.2832*i/14)*(1-.13*math.sin(6.2832*i/14)), .130*math.sin(6.2832*i/14), z) for i in range(14)], .0088, c, True, 3.4, .8, .05)
        c56_loft(m, [(0, 0, .004, .036, .118, .6), (0, 0, .030, .042, .127, .75), (0, 0, .046, .043, .127, .95), (0, .012, .066, .040, .110, 1), (0, .040, .088, .037, .078, 1), (0, .058, .112, .036, .056, .95), (0, .061, .140, .039, .053, 1), (0, .061, .172, .043, .057, 1.05)], col, 16, 2.3, .09)
        c56_loft(m, [(0, .061, .150, .0445, .0585, .8), (0, .061, .154, .0475, .0615, 1), (0, .061, .176, .0480, .0620, 1.05), (0, .061, .180, .0440, .0580, .9)], trim, 15, 2.3, .06)
        for i in range(3):
            y, z = -.050+.026*i, .079+.017*i
            for g in (-1, 1):
                c56_rope(m, [(g*.022, y, z-.003), (0, y+.008, z+.008), (-g*.020, y+.018, z+.009)], .0026, '#E6D2A2', step=6, lay=0)
        c56_strap(m, [(0, -.128, .034), (0, -.120, .060), (0, -.088, .0745)], (1, 0, 0), .034, .004, trim)


def p_c56_harness_wall(R, w=2.0):
    """Le imbracature di chi sale sui cedri: due grandi e una da ragazzo appesa piu' in basso, dove ci arriva da solo. Fasce larghe per abbracciare il tronco, scarpe con la suola di corda: mai una punta di ferro."""
    mb = MB()
    n = 7
    for i in range(n):                                                                                           # assi verticali verde petrolio: staccano il cuoio dai tronchi dorati
        q = (w-.16)/n
        box(mb, R, (lerp(-w/2+.08+q/2, w/2-.08-q/2, i/(n-1)), -.026, 1.235), (q-.006, .026, 1.18), C56_TEAL[i % 3], 2, bev=.005)
    for s in (-1, 1):
        box(mb, R, (s*(w/2-.045), -.040, .965), (.085, .080, 1.93), C56_WOOD, 2, bev=.014)
        for z in (.14, .60, 1.78):
            rod(mb, (s*(w/2-.045), -.07, z), (s*(w/2-.045), -.090, z), .012, C56_PALE, .009, 10, W_PAINT[1])       # teste dei cavicchi
    box(mb, R, (0, -.050, 1.78), (w-.17, .052, .100), C56_WOOD, 0, bev=.014)
    box(mb, R, (0, -.050, .675), (w-.17, .040, .070), C56_DARK, 0, bev=.010)
    box(mb, R, (0, -.135, .725), (w-.01, .210, .032), C56_WOOD, 0, bev=.010)                                       # mensola dei guanti e della cera
    for s in (-1, 1):
        c56_brace(mb, (s*(w/2-.045), -.075, .50), (s*(w/2-.045), -.095, .64), (s*(w/2-.045), -.205, .700), .046)
    for y, z in ((-.130, .165), (-.250, .110)):                                                                   # due stecche inclinate: le scarpe asciugano a punta in giu'
        rod(mb, (-w/2+.03, y, z), (w/2-.03, y, z), .015, C56_PALE, None, 10, W_PAINT[1])
    for s in (-1, 1):
        seg(mb, R, (s*(w/2-.045), -.030, .205), (s*(w/2-.045), -.285, .090), (.050, .036), C56_WOOD, .010)
        box(mb, R, (s*(w/2-.045), -.270, .045), (.050, .040, .090), C56_WOOD, 2, bev=.008)
    for x, z, s, a in ((-.70, 1.76, 1., ('#A4603A', '#E9DABA', C56_ROPE)), (-.24, 1.76, 1., ('#7E4630', '#8FA36A', '#CFA764')), (.185, 1.40, .70, ('#C27E46', '#C9523A', C56_ROPE))):
        c56_peg(mb, x, z, .215, .016, -.03)
        with put(mb, x, -.138, z+.017, s=s):
            c56_harness(mb, R, *a)
    c56_bow(mb, R, .185, -.214, 1.232, '#3E7E80', 1.6)                                                            # il fiocco del ragazzo
    c56_peg(mb, .185, 1.76, .16, .014, -.03)                                                                     # sopra la piccola: una matassina
    for i in range(3):
        a = .062+.007*i
        c56_rope(mb, [(.185+a*math.cos(6.2832*j/12), -.092-.013*i, 1.692+1.25*a*math.sin(6.2832*j/12)) for j in range(12)], .0072, (C56_ROPE, C56_ROPE2)[i % 2], True)
    for i in range(3):
        c56_ring(mb, (.185, -.112, 1.606+.012*i), .030, .0055, '#3E7E80', 'z', sq=.95)
    for x in (.425, .885):                                                                                       # stanga delle fasce da tronco: larghe un palmo, cosi' la fune non segna la corteccia
        c56_peg(mb, x, 1.72, .165, .016, -.03)
    rod(mb, (.395, -.142, 1.752), (.915, -.142, 1.752), .0135, C56_PALE, None, 12, W_PAINT[1])
    for x, L, w1, c, st, t in ((.500, .74, .112, '#C9A25E', '#A8432F', '#7E4630'), (.655, .62, .112, '#8A9E5E', '#E6D2A2', '#5E3826'), (.805, .82, .100, '#A4603A', '#E0A83E', '#5E3826')):
        z = 1.770
        c56_strap(mb, [(x, -.166, z-L), (x, -.170, z-L*.5), (x, -.163, z-.035), (x, -.142, z), (x, -.121, z-.035), (x, -.112, z-L*.45), (x, -.108, z-L-.07)], (-1, 0, 0), w1, .009, c, None, st)
        c56_strap(mb, [(x, -.168, z-L+.055), (x, -.172, z-L), (x, -.166, z-L-.030)], (-1, 0, 0), w1*.62, .010, t, '#E6D2A2')
        c56_ring(mb, (x, -.166, z-L-.045), .021, .0045, '#B88A46', 'y')
        rod(mb, (x-w1*.62, -.108, z-L-.085), (x+w1*.62, -.108, z-L-.085), .013, C56_PALE, None, 9, W_PAINT[1])
    for x, s, c, t in ((-.76, 1., '#9A5A38', '#46603A'), (-.30, 1.04, '#6E4430', '#C9923E'), (.14, .74, '#B87440', '#A8432F'), (.62, .98, '#7E5A3E', '#3E6E72')):
        for g in (-1, 1):
            with put(mb, x+g*.062*s, -.180, .163, R.uniform(-4, 4), 24):
                with put(mb, 0, .02, 0):
                    c56_shoe(mb, R, c, t, s)
    turn(mb, [(0, 0, .5), (.032, 0, .6), (.048, .030, .9), (.050, .058, 1), (.043, .086, 1), (.034, .104, .85), (.037, .118, 1.05), (.036, .124, 1.1), (0, .124, .6)], '#6E7E4E', (.66, -.140, .741), PLASTER, 20)                    # grasso per il cuoio
    turn(mb, [(.030, .120, .7), (.032, .134, 1), (.026, .142, 1.05), (0, .143, 1)], '#C9A06A', (.66, -.140, .741), PLASTER, 14)
    soft(mb, (.40, -.135, .741), (.115, .080, .050), '#E6B04A', 5, .04, 16, 8)                                       # panetto di cera d'api per le funi
    tube(mb, [(.35, -.176, .7925), (.45, -.176, .7925)], .003, col='#B87E2E', n=5, reg=PLASTER)
    prop(mb, 'tool', 'c56_guanto', c56_glove, -.02, -.140, .741, 104)
    return mb


# ---------- 2) la trave dei bozzelli ----------
def c56_block(mb, R, x, y, top, r, n, col, sg=1):
    """Bozzello di legno: n pulegge su un perno, guance ovali, staffa di ferro dal perno all'anello. top = punto d'aggancio, sg=-1 se tira verso il basso. Rende il centro e le y delle pulegge."""
    q = .30*r+.009
    g = .017+.12*r+.014
    zr = top-sg*q
    za = zr-sg*(q-.004)
    zc = za-sg*(1.50*r+.016)
    c56_ring(mb, (x, y, zr), q, .0042+.012*r, IRONC, 'y')
    O = [((.80*r)*math.cos(6.2832*i/18)*(abs(math.cos(6.2832*i/18))**2.6+abs(math.sin(6.2832*i/18))**2.6)**(-1/2.6), (1.45*r)*math.sin(6.2832*i/18)*(abs(math.cos(6.2832*i/18))**2.6+abs(math.sin(6.2832*i/18))**2.6)**(-1/2.6)) for i in range(18)]
    for i in range(n+1):
        yy = y+(i-n/2)*g
        c56_plate(mb, [(x+a, zc+b) for a, b in O], yy-.0065, yy+.0065, col if i % 2 == 0 or n == 1 else tuple_hex(col, .85))
    ys = [y+(i-(n-1)/2)*g for i in range(n)]
    for yy in ys:
        with put(mb, x, yy, zc, 0, 90):
            turn(mb, [(0, -.0085, .8), (r*.98, -.0085, .85), (r*1.04, -.0072, 1), (r-.004, 0, .6), (r*1.04, .0072, 1), (r*.98, .0085, 1.05), (0, .0085, 1)], '#D8B06E', reg=PLASTER, n=20)
    e = n/2*g+.0065
    for b in (-1, 1):                                                                                            # testata piena fra le guance: le tiene alla distanza giusta
        box(mb, R, (x, y, zc+b*1.22*r), (.84*r, 2*e-.006, .30*r), tuple_hex(col, .78), 0, bev=.002)
    c56_strap(mb, [(x, y-e-.004, zc-sg*.30*r), (x, y-e-.004, zc+sg*1.0*r), (x, y-e*.86, zc+sg*1.44*r), (x, y, za), (x, y+e*.86, zc+sg*1.44*r), (x, y+e+.004, zc+sg*1.0*r), (x, y+e+.004, zc-sg*.30*r)], (1, 0, 0), .34*r+.004, .0045, IRONC, step=.014)
    rod(mb, (x, y-e-.013, zc), (x, y+e+.013, zc), .13*r+.003, '#8A8680', None, 12)
    for b in (-1, 1):
        soft(mb, (x, y+b*(e+.010), zc-.20*r-.003), (.40*r+.006, .010, .40*r+.006), '#6A6462', 2.4, 0, 8, 5)
    return zc, ys


def c56_over(x, y, z, r, up=True, a=1, n=8):
    """Punti della corda che gira su una puleggia: da sinistra a destra (a=1) sopra (up) o sotto."""
    return [(x-a*r*math.cos(math.pi*i/n), y, z+(1 if up else -1)*r*math.sin(math.pi*i/n)) for i in range(n+1)]


def c56_sling(mb, x, y, z, rb, low, r=.0085, col=C56_ROPE, k=2):
    """Braca di corda passata a doppio sulla trave; scende a prendere l'anello."""
    for i in range(k):
        dx = (i-(k-1)/2)*r*2.3
        rr = rb+r*.9
        P = [(x+dx, y+rr*math.cos(a), z+rr*math.sin(a)) for a in (math.radians(q) for q in range(-20, 201, 22))]
        c56_rope(mb, P+[(x+dx*.6, y-rr*.55, z-rb-(low-.010)*.55), (x+dx*.35, y, z-rb-low), (x+dx*.6, y+rr*.55, z-rb-(low-.010)*.55)], r, col, True, 3.4, .9)


def c56_wicker(mb, R, x, y, z, r, h, cols=('#C08C4E', '#A8743C')):
    """Cesto di vimini: l'intreccio e' in rilievo, bordo ritorto."""
    nu, nv = 34, 9
    pr = lambda v: r*(.74+.26*math.sin(1.45*v+.12))
    at = lambda i, v, o: (x+(pr(v)+o)*math.cos(6.2832*i/nu), y+(pr(v)+o)*math.sin(6.2832*i/nu), z+.008+h*v)
    vs, cs = [], []
    for j in range(nv):
        for i in range(nu):
            up = (i+j) % 2
            o = .0045 if up else -.0015
            a, b = i-.10*up, i+1+.10*up
            vs += [at(a, (j+.06)/nv, o-.003), at(b, (j+.06)/nv, o-.003), at(b, (j+.5)/nv, o), at(a, (j+.5)/nv, o), at(b, (j+.94)/nv, o-.003), at(a, (j+.94)/nv, o-.003)]
            c = hx(cols[(j//3) % 2])
            cs += [tuple(q*k*(1.08 if up else .62) for q in c) for k in (.74, .74, 1.08, 1.08, .9, .9)]
    mb.add(vs, [f for k in range(0, len(vs), 6) for f in ((k, k+1, k+2, k+3), (k+3, k+2, k+4, k+5))], [uv(PLASTER, .4, .4)]*len(vs), cs)
    sheet(mb, lambda u, v: Vector((x+(pr(v)-.009)*math.cos(6.2832*u), y+(pr(v)-.009)*math.sin(6.2832*u), z+.008+h*v)), 28, 3, PLASTER, lambda u, v: tuple(c*(.45+.4*v) for c in hx(cols[1])), flip=True)
    turn(mb, [(r*.70, .004, .4), (r*.945, h+.004, .55)], cols[1], (x, y, z), PLASTER, 28)                               # fondo scuro dietro le maglie
    turn(mb, [(0, 0, .5), (r*.80, 0, .6), (r*.82, .012, .8), (r*.7, .020, .5), (0, .020, .5)], cols[1], (x, y, z), PLASTER, 24)
    c56_rope(mb, [(x+pr(1)*math.cos(6.2832*i/20), y+pr(1)*math.sin(6.2832*i/20), z+h+.010) for i in range(20)], .0105, cols[0], True)
    return pr


def p_c56_block_rack(R, w=1.4):
    """La trave dei bozzelli: quattro taglie dalla piu' piccola alla piu' grande, ciascuna con la sua corda passata, e un paranco doppio al lavoro che regge un cesto. La cima tirata finisce sulla galloccia."""
    mb = MB()
    zb, yb, rb = 1.88, -.235, .055
    pole(mb, R, (-w/2, yb, zb), (w/2, yb, zb), rb, '#B8844C', .05)
    xs = w/2-.085
    for s in (-1, 1):
        z0 = .94 if s > 0 else 1.34
        box(mb, R, (s*xs, -.026, (z0+2.06)/2), (.105, .052, 2.06-z0), C56_WOOD, 2, bev=.014)
        box(mb, R, (s*xs, -.170, zb-rb-.036), (.074, .340, .072), C56_WOOD, 1, bev=.012)
        c56_brace(mb, (s*xs, -.046, 1.42), (s*xs, -.075, 1.66), (s*xs, yb+.01, zb-rb-.075), .046)
        for y in (yb-rb-.013, yb+rb+.013):
            rod(mb, (s*xs, y, zb-rb-.095), (s*xs, y, zb+.050), .012, C56_PALE, .010, 10, W_PAINT[1])                  # due cavicchi per testa: la trave non rotola
        for i in range(3):
            P = [(s*(xs-.030+.030*i), yb+(rb+.004)*math.cos(6.2832*j/14), zb+(rb+.004)*math.sin(6.2832*j/14)) for j in range(14)]
            c56_rope(mb, P, .0068, C56_ROPE2, True, 3.6, .9)
        for z in (z0+.07, 2.00):
            rod(mb, (s*xs, -.045, z), (s*xs, -.060, z), .012, C56_PALE, .009, 10, W_PAINT[1])
    ties = ('#3E7E80', '#A8432F', '#E0A83E', '#46603A')
    for i, (x, r, c) in enumerate(((-.475, .030, '#C9853E'), (-.345, .040, '#A84A32'), (-.180, .052, '#D0A05A'), (.035, .068, '#7E8E50'))):
        low = .040+.004*i
        c56_sling(mb, x, yb, zb, rb, low, .0062+.0008*i)
        zc, ys = c56_block(mb, R, x, yb, zb-rb-low+.012, r, 1, c)
        k = .0052+.022*r*1.6
        rr = r+.55*k
        L = .30+2.2*r
        P = [(x-.012, ys[0]-.012, zc-L-.05), (x-.010, ys[0]-.004, zc-L+.03), (x-rr*.9, ys[0], zc-L*.45), (x-rr, ys[0], zc-.02)]
        P += c56_over(x, ys[0], zc, rr)[1:-1]
        P += [(x+rr, ys[0], zc-.02), (x+rr*.9, ys[0], zc-L*.45), (x+.010, ys[0]+.004, zc-L+.03), (x+.016, ys[0]+.010, zc-L-.09)]
        c56_rope(mb, P, k, (C56_ROPE, C56_ROPE2)[i % 2], step=3.5, twist=.9)
        for j in range(3):
            c56_ring(mb, (x, ys[0], zc-L+.018+.012*j), .010+k*1.15, .0060, ties[i], 'z', sq=.78)                    # le due cime legate insieme
    x, r, k = .385, .050, .0076
    c56_sling(mb, x, yb, zb, rb, .046, .0095, C56_ROPE, 2)
    zu, yu = c56_block(mb, R, x, yb, zb-rb-.034, r, 2, '#B4502F')
    zl0 = 1.165
    zl, yl = c56_block(mb, R, x, yb, zl0, r, 2, '#B4502F', -1)
    rr = r+.5*k
    P = [(x-.010, yu[0], zu-1.47*r), (x-rr*.92, (yu[0]+yl[0])/2, (zu+zl)/2)]                                             # una fune sola: parte dal bozzello alto e fa quattro tratti
    P += c56_over(x, yl[0], zl, rr, False)
    P += c56_over(x, yu[0], zu, rr, True, -1)
    P += c56_over(x, yl[1], zl, rr, False)
    P += c56_over(x, yu[1], zu, rr, True, -1)
    c56_rope(mb, P, k, C56_ROPE)
    c56_ring(mb, (x-.010, yu[0], zu-1.47*r-.008), .0085, .005, '#A8432F', 'z')
    cx, cz = xs, 1.13
    c56_rope(mb, [(x-rr, yu[1], zu), (x-rr, yu[1], zu-.08), (x-rr*1.1, yb+.10, 1.42), (x+.02, -.105, 1.22), (cx-.10, -.082, 1.145), (cx-.030, -.078, cz)], k, C56_ROPE)
    for z in (cz-.045, cz+.045):                                                                                   # galloccia a due corna sul montante
        rod(mb, (cx, -.045, z*.4+cz*.6), (cx, -.098, z*.4+cz*.6), .016, C56_DARK, None, 10, W_PAINT[1])
    tube(mb, [(cx, -.128, cz+.105), (cx, -.112, cz+.055), (cx, -.106, cz), (cx, -.112, cz-.055), (cx, -.128, cz-.105)], .0165, .0150, '#C99A5A', 10, W_PAINT[1], 5)
    for i in range(3):
        s = 1 if i % 2 else -1
        q = .004*i
        c56_rope(mb, [(cx-.034, -.080-q, cz), (cx-.030*s, -.112-q, cz+.030), (cx+.004, -.133-q, cz+.052-.012*i), (cx+.036, -.100-q, cz+.018), (cx+.030, -.100-q, cz-.022), (cx, -.133-q, cz-.052+.012*i), (cx-.036, -.104-q, cz-.024)], k, C56_ROPE, True, 2.2, .6, .12)
    for i in range(3):                                                                                             # il resto della cima, raccolto sotto
        a = .052+.006*i
        c56_rope(mb, [(cx-.01+a*math.sin(6.2832*j/10)*.72, -.086-.015*i, cz-.075-1.45*a+1.45*a*math.cos(6.2832*j/10)) for j in range(10)], k, C56_ROPE, True, 2.2, .6, .12)
    h, rad = .165, .135
    zr = zl0-.016
    zk = zr-.50
    c56_wicker(mb, R, x, yb, zk, rad, h)
    for g in (-1, 1):
        tube(mb, [(x+g*rad*.96, yb, zk+h*.55), (x+g*rad*1.03, yb, zk+h+.03), (x+g*rad*.80, yb, zk+h+.16), (x+g*.034, yb, zl0-.040), (x, yb, zl0-.019)], .0088, .0080, '#A8743C', 8, W_PAINT[1], 5)
        c56_ring(mb, (x+g*rad*1.01, yb, zk+h+.006), .015, .005, C56_ROPE, 'z')
    c56_ring(mb, (x, yb, zl0-.011), .022, .0052, IRONC, 'x')
    for i in (-3, -2, 2, 3):
        c56_ring(mb, (x+i*.0075, yb, zl0-.017-.0016*i*i), .0115, .0040, '#A8432F', 'x')
    for i in range(11):                                                                                            # dentro: cavicchi pronti e una matassa
        a = R.uniform(-.5, .5)
        px, py = x-.050+R.uniform(-.030, .040), yb+R.uniform(-.055, .055)
        rod(mb, (px, py, zk+.05), (px+.05*a, py+R.uniform(-.02, .02), zk+h+R.uniform(.025, .060)), .0095, R.choice((C56_PALE, '#B8844C', '#D9B070')), .0085, 7, W_PAINT[1])
    for i in range(3):
        c56_rope(mb, [(x+.058+.044*math.cos(6.2832*j/12), yb+.062*math.sin(6.2832*j/12), zk+h-.030+.016*i) for j in range(12)], .0082, '#3E7E80', True)
    turn(mb, [(0, .02, .4), (rad*.88, .02, .4), (rad*.90, h*.66, .55), (0, h*.70, .6)], '#6E5236', (x, yb, zk), PLASTER, 20)
    return mb


# ---------- 3) il vivaio nascosto ----------
def c56_tray(mb, R, x, y, z, w, d, h=.060):
    """Cassetta di terra con le sponde a incastro."""
    for s in (-1, 1):
        box(mb, R, (x, y+s*(d/2-.007), z+h/2), (w, .014, h), C56_PALE, 0, bev=.004)
        box(mb, R, (x+s*(w/2-.007), y, z+h/2), (.014, d-.026, h), '#B8844C', 1, bev=.004)
    sheet(mb, lambda u, v: Vector((x+(u-.5)*(w-.024), y+(v-.5)*(d-.024), z+h-.014+.010*n3((u*9*w/d, v*9, x), 1.))), 14, 6, PLASTER, lambda u, v: tuple(c*(.85+.5*n3((u*20, v*12, 3), 1.)) for c in hx(C56_SOIL)))


def c56_can(mb, R, x, y, z, rz=0):
    """Annaffiatoio di rame, becco lungo e rosetta fine per non scalzare i semi."""
    with put(mb, x, y, z, rz):
        turn(mb, [(0, 0, .5), (.082, 0, .65), (.090, .008, .9), (.092, .060, 1), (.080, .115, 1.05), (.060, .142, .95), (.056, .150, 1.1), (.061, .156, 1.15), (.052, .154, .7), (.048, .11, .3), (0, .10, .3)], C56_COPPER, (0, 0, 0), PLASTER, 22, sm=1)
        for q, rr in ((.030, .0925), (.098, .0860)):
            c56_ring(mb, (0, 0, q), rr, .0030, '#9A5230', 'z')
        tube(mb, [(.080, 0, .040), (.135, 0, .062), (.180, 0, .125), (.225, 0, .172)], .0150, .0095, C56_COPPER, 8, PLASTER, 5)
        with put(mb, .222, 0, .170, 0, 0, 48):
            turn(mb, [(.008, 0, .7), (.024, .026, 1), (.026, .032, 1.1), (.021, .036, .9), (0, .038, 1)], '#D98E56', reg=PLASTER, n=16)
        tube(mb, [(-.078, 0, .045), (-.128, 0, .080), (-.120, 0, .165), (-.055, 0, .215), (.020, 0, .205), (.050, 0, .150)], .0068, .0068, '#9A5230', 8, PLASTER, 5)
        c56_strap(mb, [(-.110, 0, .182), (-.060, 0, .2235), (0, 0, .2215)], (0, 1, 0), .017, .003, '#46603A')


def p_c56_nursery(R, w=1.7, d=.48):
    """Il vivaio nascosto sotto la finestra: chi lega i cedri di giorno li ripianta di notte. Sul gradino piu' vicino alla luce undici piantine, ognuna col suo nastro: una per ogni uomo che non e' tornato. La tenda verde serve a coprire tutto se arriva qualcuno."""
    mb = MB()
    h = .53
    for sx in (-1, 1):
        for y in (-.045, -d+.045):
            box(mb, R, (sx*(w/2-.045), y, h/2), (.062, .062, h), C56_WOOD, 2, bev=.012)
        box(mb, R, (sx*(w/2-.045), -d/2, .165), (.040, d-.10, .050), C56_DARK, 1, bev=.008)
    for i in range(4):
        box(mb, R, (0, lerp(-.075, -d+.075, i/3), .200), (w-.05, .096, .022), ('#A8743E', '#96643A')[i % 2], 0, bev=.006)
    for i in range(3):
        q = (d+.02)/3
        box(mb, R, (0, -q*(i+.5), h+.014), (w+.02, q-.004, .028), ('#B07C46', '#A06E3C', '#B8844C')[i], 0, bev=.007)
    box(mb, R, (0, -d+.022, h-.035), (w-.12, .024, .060), C56_WOOD, 0, bev=.008)
    top = h+.028
    zs = top+.064
    box(mb, R, (0, -.110, zs+.011), (1.42, .150, .022), C56_PALE, 0, bev=.007)                                        # il gradino degli undici
    for x in (-.66, -.22, .22, .66):
        box(mb, R, (x, -.110, top+.031), (.030, .130, .064), C56_DARK, 1, bev=.006)
    zp = zs+.022
    for i in range(11):
        x = lerp(-.635, .635, i/10)
        y = -.110+R.uniform(-.006, .006)
        c56_barkpot(mb, R, x, y, zp, .046, .078, ('#9A6644', '#8A583A', '#A8704A')[i % 3])
        c56_cedar(mb, R, x, y, zp+.070, (.185, .165, .205, .175, .195, .215, .170, .200, .180, .190, .160)[i], 4, 5)
        c = C56_RIBBONS[i]
        turn(mb, [(.0462, .050, .9), (.0478, .053, 1), (.0484, .062, 1), (.0470, .065, .9)], c, (x, y, zp), PLASTER, 14)
        c56_bow(mb, R, x+R.uniform(-.006, .006), y-.049, zp+.058, c, 1.15)
    for x, hh in ((-w/2+.075, .30), (w/2-.075, .27)):                                                                  # terza eta': pronte per il bosco
        c56_barkpot(mb, R, x, -.150, top, .066, .115, '#7E5238')
        c56_cedar(mb, R, x, -.150, top+.105, hh, 6, 6)
        rod(mb, (x+.022, -.146, top+.09), (x+.026, -.146, top+.30), .0035, C56_PALE, None, 6)
        c56_ring(mb, (x+.012, -.148, top+.225), .015, .0018, C56_ROPE, 'z')
    y0 = -.345
    c56_tray(mb, R, -.545, y0, top, .54, .200)                                                                         # prima eta': appena nate
    for i in range(9):
        for j in range(3):
            px, py = -.545+(i-4)*.054+R.uniform(-.008, .008), y0+(j-1)*.055+R.uniform(-.006, .006)
            if R.random() < .12:
                continue
            q = R.uniform(.018, .036)
            rod(mb, (px, py, top+.040), (px+R.uniform(-.003, .003), py, top+.046+q), .0016, '#A85E4A', .0012, 5)
            for g in range(6):
                a = 1.0472*g+i
                c56_blade(mb, (px, py, top+.045+q), (math.cos(a), math.sin(a), 1.5), .020, .0028, C56_GREENS[(g+j) % 2*2+1], (0, -1, .8))
    c56_tray(mb, R, .455, y0, top, .50, .200, .066)                                                                      # seconda eta'
    for i in range(4):
        for j in range(2):
            c56_cedar(mb, R, .455+(i-1.5)*.112+R.uniform(-.008, .008)+.02*(j-.5), y0+(j-.5)*.082, top+.052, R.uniform(.080, .115), 3, 5)
    for x, y, r, c, f in ((-.170, -.300, .066, '#4E7672', '#A8743E'), (-.085, -.415, .050, '#B8843E', '#6E4630')):           # semi puliti e semi da pulire
        turn(mb, [(0, 0, .5), (r*.45, 0, .6), (r*.50, r*.08, .8), (r*.86, r*.32, .95), (r, r*.62, 1.05), (r*.96, r*.66, 1.1), (r*.90, r*.62, .9), (r*.82, r*.44, .6), (0, r*.44, .6)], c, (x, y, top), PLASTER, 20)
        turn(mb, [(r*.84, r*.50, .85), (r*.45, r*.57, 1), (0, r*.60, 1.02)], f, (x, y, top), PLASTER, 14)
        for i in range(14):
            a, q = R.uniform(0, 6.28), r*.72*math.sqrt(R.random())
            soft(mb, (x+q*math.cos(a), y+q*math.sin(a), top+r*.62-.10*q), (.0110, .0070, .0060), ('#C99A5A', '#8A5230')[i % 2], 2, 0, 5, 3)
    prop(mb, 'keepsake', 'c56_pigna', c56_cone, .055, -.300, top, 25)
    prop(mb, 'keepsake', 'c56_semi', c56_seedbag, .125, -.415, top, -14)
    with put(mb, .775, -.36, top, 62):                                                                                # paletta di legno per i trapianti
        c56_loft(mb, [(0, 0, 0, .020, .042, .7), (0, 0, .007, .022, .046, 1), (0, 0, .010, .016, .038, .8)], C56_PALE, 14)
        rod(mb, (0, .036, .008), (0, .125, .011), .0080, '#A8432F', .0095, 8, W_PAINT[1])
    zc = h-.075
    rod(mb, (-w/2+.05, -d-.002, zc), (w/2-.05, -d-.002, zc), .0085, C56_PALE, None, 8, W_PAINT[1])                      # la tenda, tirata a meta'
    for sx in (-1, 1):
        c56_ring(mb, (sx*(w/2-.060), -d+.004, zc), .015, .0050, C56_ROPE, 'x')
    cx0, cx1 = -w/2+.085, -.235
    drop = lambda u, v: Vector((lerp(cx0, cx1, u)+.012*v*math.sin(5*u), -d-.004-(.006+.018*v**.6)*(1+math.sin(6.2832*8*u+.5*math.sin(3*v)))*.8, lerp(zc+.012, .045+.010*math.sin(9*u), v)))
    fold = lambda u, v: .84+.20*math.sin(6.2832*8*u+.5*math.sin(3*v)+3.4)
    cloth = lambda u, v: tuple(c*fold(u, v) for c in hx('#D9A24A' if v > .90 else '#4E6C42'))
    for fl in (True, False):
        sheet(mb, drop, 42, 7, PLASTER, cloth, lambda u, v: (.2+.5*u, .2+.3*v), flip=fl)
    for i in range(8):
        c56_ring(mb, (lerp(cx0+.02, cx1-.02, i/7), -d-.002, zc), .0130, .0026, '#B88A46', 'x')
    c56_can(mb, R, .52, -.290, .211, 158)
    for x, y, k in ((.02, -.27, 4), (.145, -.33, 2)):                                                                  # vasi pronti, infilati uno nell'altro
        for i in range(k):
            turn(mb, [(0, 0, .5), (.040, 0, .6), (.046, .06, .95), (.052, .080, 1.1), (.047, .080, .7), (.040, .02, .4), (0, .018, .4)], ('#9A6644', '#8A583A')[i % 2], (x+.003*i, y, .211+.026*i), W_PAINT[1], 12, wob=.03)
    soft(mb, (.735, -.20, .208), (.150, .190, .200), '#B49A6A', 3, .10, 14, 9)                                           # sacchetto di terra buona
    turn(mb, [(.034, 0, .7), (.030, .012, .9), (.046, .040, 1.05), (.036, .042, .6), (0, .034, .5)], '#B49A6A', (.735, -.20, .392), PLASTER, 14, wob=.06)
    c56_ring(mb, (.735, -.20, .404), .032, .0050, '#A8432F', 'z')
    for i, (x, y) in enumerate(((-.10, -.34), (-.115, -.20), (-.16, -.27))):                                              # rotoli di corteccia da cucire
        with put(mb, x, y, .211, 0):
            turn(mb, [(.030, 0, .6), (.032, .09, 1), (.031, .185+.02*i, 1.1), (.025, .185+.02*i, .8), (.022, .05, .3), (0, .05, .3)], ('#A8704A', '#7E5238', '#8E5C3E')[i], reg=W_PAINT[1], n=14, wob=.05)
            c56_ring(mb, (0, 0, .11), .0325, .0028, C56_ROPE, 'z')
    return mb


# ---------- 4) il banco delle lanterne ----------
def c56_lamp_base(mb, R, x, y, z, burner=True):
    """Fondo della lanterna: serbatoio di rame e portastoppino."""
    turn(mb, [(0, 0, .5), (.056, 0, .65), (.062, .006, .9), (.060, .034, 1), (.050, .046, 1), (.049, .050, 1.1), (.044, .052, .9), (.018, .054, .8), (.018, .066, 1), (.013, .070, 1), (0, .070, .8)], C56_COPPER, (x, y, z), PLASTER, 18)
    c56_ring(mb, (x, y, z+.018), .0620, .0026, '#9A5230', 'z')
    if burner:
        box(mb, R, (x, y, z+.080), (.014, .004, .026), '#EFE4C8', 2, bev=.001)
        rod(mb, (x+.014, y, z+.060), (x+.046, y, z+.060), .0024, '#B88A46', None, 6)
        soft(mb, (x+.049, y, z+.052), (.006, .016, .016), '#B88A46', 2.2, 0, 8, 5)


def c56_lamp_cage(mb, R, x, y, z, h=.150):
    """Gabbia con la sella: lo schienale di legno curvo e imbottito che appoggia alla corteccia, con le tacche per la legatura."""
    for a in (-2.55, -1.57, -.59):
        rod(mb, (x+.054*math.cos(a), y+.054*math.sin(a), z), (x+.054*math.cos(a), y+.054*math.sin(a), z+h), .0034, IRONC, None, 7)
    for q in (0, h*.5, h):
        c56_ring(mb, (x, y, z+q), .054, .0036, IRONC, 'z')
    O = [(x-.040, z-.045), (x+.040, z-.045), (x+.052, z-.030), (x+.052, z+.020), (x+.041, z+.030), (x+.041, z+.050), (x+.052, z+.060), (x+.052, z+h-.030), (x+.041, z+h-.020), (x+.041, z+h), (x+.052, z+h+.010), (x+.050, z+h+.050), (x+.026, z+h+.072), (x-.026, z+h+.072), (x-.050, z+h+.050), (x-.052, z+h+.010), (x-.041, z+h), (x-.041, z+h-.020), (x-.052, z+h-.030), (x-.052, z+.060), (x-.041, z+.050), (x-.041, z+.030), (x-.052, z+.020), (x-.052, z-.030)]
    c56_plate(mb, O, y+.056, y+.072, '#C08C4E')
    soft(mb, (x, y+.080, z-.030), (.086, .022, h+.075), '#6E8450', 5, .05, 12, 7)


def c56_glass(mb, x, y, z, rz=0, ry=0):
    """Vetro soffiato, un po' verde, col riflesso dipinto."""
    with put(mb, x, y, z, rz, 0, ry):
        P = [(.034, 0), (.040, .012), (.047, .045), (.046, .080), (.037, .115), (.033, .138), (.035, .142)]
        f = lambda u, v: (lambda a, q: (lambda i, t: Vector((lerp(P[i][0], P[i+1][0], t)*math.cos(a), lerp(P[i][0], P[i+1][0], t)*math.sin(a), lerp(P[i][1], P[i+1][1], t))))(min(5, int(q)), q-min(5, int(q))))(6.2832*u, v*6)
        shine = lambda u, v: tuple(c*(1.45 if (.62 < u < .72 or .84 < u < .88) and .12 < v < .86 else .80+.20*abs(math.sin(3.1416*(u*2+.5)))+.10*v) for c in hx('#A4CCC4'))
        sheet(mb, f, 28, 9, PLASTER, shine)
        sheet(mb, lambda u, v: Vector((f(u, v).x*.93, f(u, v).y*.93, f(u, v).z)), 20, 4, PLASTER, lambda u, v: tuple(c*.62 for c in hx('#8AB0A4')), flip=True)
        for q, r in ((0, .0340), (.142, .0345)):
            c56_ring(mb, (0, 0, q), r, .0024, '#C8E0D2', 'z')


def c56_lamp_cap(mb, x, y, z, rx=0, ry=0):
    """Cappello di rame col camino e l'anello."""
    with put(mb, x, y, z, 20, rx, ry):
        turn(mb, [(.050, .004, .4), (.064, 0, .8), (.066, .005, 1.1), (.058, .014, 1), (.030, .040, 1), (.026, .044, .8), (.026, .058, 1), (.034, .062, 1.1), (.030, .070, 1), (0, .078, 1)], C56_COPPER, reg=PLASTER, n=18)
        turn(mb, [(.050, .004, .5), (.020, .034, .3), (0, .036, .3)][::-1], '#6E3E28', reg=PLASTER, n=14)
        c56_ring(mb, (0, 0, .094), .018, .0030, IRONC, 'y')


def c56_lash(mb, x, y, z, L, col, tie):
    """Legatura gia' pronta: un lungo cappio doppio, fasciato in testa, con il cavicchio che lo chiude attorno al tronco."""
    for i, k in enumerate((1., .86)):
        a = .036*k
        c56_rope(mb, [(x, y-.010*i, z+.020), (x+a*.8, y-.010*i, z-.020), (x+a, y-.010*i, z-L*.5*k), (x+a*.8, y-.010*i, z-L*k+.03), (x, y-.010*i, z-L*k), (x-a*.8, y-.010*i, z-L*k+.03), (x-a, y-.010*i, z-L*.5*k), (x-a*.8, y-.010*i, z-.020)], .0068, col, True, 3.8, .9)
    for i in range(4):
        c56_ring(mb, (x, y-.005, z-L*.44-.0105*i), .037, .0056, tie, 'z', sq=.46)
    rod(mb, (x-.052, y-.029, z-L*.44-.004), (x+.052, y-.029, z-L*.44-.034), .0085, C56_PALE, .0070, 8, W_PAINT[1])


def p_c56_lantern_station(R, w=1.1, d=.40):
    """Il banco dove si preparano le lanterne da legare ai tronchi: hanno una sella imbottita al posto del chiodo. Due sono smontate e spente; cavicchi in tasca, legature gia' chiuse, l'orcio dell'olio sotto."""
    mb = MB()
    h = .78
    for sx in (-1, 1):
        box(mb, R, (sx*(w/2-.050), -.040, .655), (.070, .070, 1.31), C56_WOOD, 2, bev=.013)
        with tint(mb, C56_WOOD):
            log(mb, R, (sx*(w/2-.050), -d+.045, 0), (sx*(w/2-.060), -d+.055, h-.03), .034, .029, wob=.05)
        seg(mb, R, (sx*(w/2-.050), -.06, .135), (sx*(w/2-.050), -d+.05, .135), (.036, .050), C56_DARK, .008)
        box(mb, R, (sx*(w/2-.055), -d/2, h-.030), (.050, d-.04, .060), C56_DARK, 1, bev=.008)
    for i in range(3):
        box(mb, R, (0, lerp(-.085, -d+.080, i/2), .172), (w-.03, .100, .024), ('#96643A', '#A8743E')[i % 2], 0, bev=.006)
    for i in range(2):
        box(mb, R, (0, -.105-.195*i-.002, h+.014), (w, .191, .030), ('#A8743E', '#B8844C')[i], 0, bev=.008)
    top = h+.029
    n = 6
    for i in range(n):
        q = (w-.17)/n
        box(mb, R, (lerp(-w/2+.085+q/2, w/2-.085-q/2, i/(n-1)), -.020, (top+1.24)/2), (q-.004, .022, 1.24-top), ('#A84E38', '#9A4432', '#B05A40')[i % 3], 2, bev=.004)
    box(mb, R, (0, -.045, 1.265), (w-.02, .078, .070), C56_WOOD, 0, bev=.014)
    c56_poc = lambda u, v: Vector((-.335+(u-.5)*.275, -.040-.052*math.sin(math.pi*u)**.6*(1-.30*(1-v))-.005*math.sin(6.2832*3*u)*v, lerp(.895, 1.060, v)))
    for fl in (False, True):                                                                                         # tasca di tela con cinque scomparti di cavicchi
        sheet(mb, c56_poc, 30, 5, PLASTER, lambda u, v, fl=fl: tuple(c*(.86+.14*math.cos(6.2832*3*u))*(.55 if fl else 1) for c in hx('#D9A24A' if v > .82 else '#5A7650')), lambda u, v: (.2+.3*u, .2+.2*v), flip=fl)
    c56_strap(mb, [c56_poc(u/6, 0)+Vector((0, .004, .004)) for u in range(7)], (0, 0, 1), .018, .006, '#46603A')
    for i in range(15):
        x = -.335+(i-7)*.0155
        y = -.042-.016*math.sin(math.pi*(i+.5)/15)*(1+(i % 2)*.5)
        rod(mb, (x, y, .915), (x+R.uniform(-.010, .010), y+.001, 1.085+R.uniform(0, .050)), .0074, (C56_PALE, '#E0BC80', '#B8844C')[i % 3], .0090, 8, W_PAINT[1])
    for i, (x, L, c, t) in enumerate(((-.085, .300, C56_ROPE, '#3E7E80'), (.045, .335, C56_ROPE2, '#E0A83E'), (.175, .285, C56_ROPE, '#46603A'))):
        c56_peg(mb, x, 1.255, .125, .011, -.06)
        c56_lash(mb, x, -.106, 1.262, L, c, t)
    c56_peg(mb, .345, 1.255, .110, .011, -.06)                                                                         # sulla destra: imbuto di rame e stoppini
    with put(mb, .345, -.103, 1.248, 0, 180):
        c56_ring(mb, (0, 0, .010), .015, .0028, '#9A5230', 'x')
        turn(mb, [(.052, .020, .5), (.054, .020, 1), (.049, .034, 1), (.013, .080, 1), (.009, .135, 1), (.006, .135, .4)], C56_COPPER, reg=PLASTER, n=22)
    # prima lanterna: gabbia in piedi, vetro e cappello accanto
    c56_lamp_base(mb, R, -.330, -.205, top)
    c56_lamp_cage(mb, R, -.330, -.205, top+.050)
    c56_glass(mb, -.190, -.265, top+.003)
    c56_lamp_cap(mb, -.440, -.330, top+.018, 0, 0)
    # seconda: gabbia coricata sul panno, serbatoio fuori
    c56_strap(mb, [(-.060, -.240, top+.0035), (.12, -.235, top+.0035), (.300, -.245, top+.0035)], (0, 1, 0), .230, .005, '#E2CFA2', None, '#A8432F', False, .030)
    with put(mb, .040, -.255, top+.066, 0, 0, 90):
        with put(mb, 0, 0, 0, 90):
            c56_lamp_cage(mb, R, 0, 0, .020)
    c56_lamp_base(mb, R, .405, -.150, top, False)
    c56_glass(mb, .360, -.300, top+.047, 205, 90)
    c56_lamp_cap(mb, .480, -.290, top+.012, 0, 0)
    for i in range(3):                                                                                                 # gomitolo di stoppino
        c56_rope(mb, [(-.075+(.026-.006*i)*math.cos(6.2832*j/10), -.335+(.026-.006*i)*math.sin(6.2832*j/10), top+.006+.009*i) for j in range(10)], .0050, '#EFE4C8', True)
    prop(mb, 'resin', 'c56_goccia', c56_drop, -.190, -.355, top, 18)
    # sotto: l'orcio dell'olio, con ramaiolo, e due lanterne di scorta senza vetro
    turn(mb, [(0, 0, .5), (.085, 0, .6), (.120, .060, .85), (.145, .160, 1), (.135, .250, 1), (.085, .320, .95), (.062, .345, .9), (.066, .370, 1.05), (.076, .380, 1.1), (.060, .378, .7), (.052, .33, .3), (0, .32, .3)], '#B06A3E', (-.270, -.205, .186), PLASTER, 26, sm=1)
    turn(mb, [(.1475, .175, .9), (.1490, .185, 1), (.1480, .200, 1), (.1440, .212, .9)], '#3E6E72', (-.270, -.205, .186), PLASTER, 26)
    for s in (-1, 1):
        tube(mb, [(-.270+s*.066, -.205, .535), (-.270+s*.125, -.205, .545), (-.270+s*.140, -.205, .480), (-.270+s*.112, -.205, .440)], .0105, .0120, '#B06A3E', 8, PLASTER, 4)
    soft(mb, (-.270, -.205, .556), (.108, .108, .040), '#C99A5A', 2.6, .03, 18, 8)
    rod(mb, (-.270, -.205, .590), (-.270, -.205, .612), .010, '#C99A5A', .014, 10)
    for i, (x, y) in enumerate(((.075, -.215), (.300, -.190))):
        c56_lamp_base(mb, R, x, y, .184)
        c56_lamp_cage(mb, R, x, y, .234)
        c56_lamp_cap(mb, x, y, .388)
    return mb


# ---------- 5) l'arpa del vento ----------
def p_c56_wind_harp(R):
    """L'arpa del vento appesa sotto il tetto: corde tese in un arco di cedro e nove canne col taglio del flauto. Se le canne mormorano si sale; se cantano anche le corde, si resta a terra."""
    mb = MB()
    w = .70
    c56_ring(mb, (0, 0, -.020), .020, .0050, '#B88A46', 'x')
    c56_ring(mb, (0, 0, -.050), .017, .0050, C56_ROPE2, 'y')
    a = w/2-.035
    arc = lambda t: Vector((a*t, 0, -.135-.150*t*t))
    tube(mb, [arc(-1.10), arc(-.75), arc(-.35), arc(0), arc(.35), arc(.75), arc(1.10)], .0165, .0135, '#B8743E', 9, W_PAINT[1], 5, wob=.10)
    for t in (-.62, .62):
        p = arc(t)
        c56_rope(mb, [(0, 0, -.062), (p.x*.5, 0, (p.z-.062)*.5+.006), (p.x, 0, p.z+.016)], .0052, C56_ROPE)
        for i in range(3):
            c56_ring(mb, (p.x+(i-1)*.011, 0, p.z-(i-1)*.011*.52*(1 if t > 0 else -1)), .0185, .0052, C56_ROPE, 'x')
    zb = -.405
    rod(mb, (-w/2, 0, zb), (w/2, 0, zb), .0135, '#8E5A34', None, 12, W_PAINT[1])
    for s in (-1, 1):
        soft(mb, (s*(w/2), 0, zb-.021), (.034, .042, .042), '#A8432F', 2.3, 0, 14, 8)
        c56_rope(mb, [tuple(arc(s*1.02)), (s*a*1.01, 0, zb+.010)], .0062, C56_ROPE2)                                        # i due tiranti che portano la barra
        for q in (0, .012, .024):
            c56_ring(mb, (s*a*1.015, 0, arc(1.02).z-.012-q), .0125, .0040, '#3E7E80', 'z')
        for i in range(3):
            c56_ring(mb, (s*a*1.01+(i-1)*.011, 0, zb), .0165, .0052, C56_ROPE, 'x')
    for i in range(9):                                                                                                 # le corde che cantano, ognuna col suo cavicchio
        t = lerp(-.80, .80, i/8)
        p = arc(t)
        rod(mb, (p.x, -.012, p.z-.010), (p.x, -.004, zb+.010), .0021, '#F2E2B6', None, 6)
        rod(mb, (p.x, -.030, p.z), (p.x, .022, p.z), .0055, C56_PALE, .0045, 8)
        soft(mb, (p.x, -.034, p.z-.009), (.018, .009, .018), C56_PALE, 2.6, 0, 8, 5)
    lens = (.150, .200, .255, .310, .330, .285, .230, .180, .135)
    for i, L in enumerate(lens):                                                                                        # le canne: corte ai lati, lunghe al centro
        x = lerp(-.285, .285, i/8)
        y = .0
        z = zb-.045
        r = .0125+.012*L
        c = ('#D9B85E', '#C9A04A', '#B8AC5A')[i % 3]
        for s in (-1, 1):
            rod(mb, (x+s*.006, y, zb-.010), (x+s*r*.75, y, z-.012), .0026, C56_ROPE, None, 5)
        c56_ring(mb, (x, 0, zb), .0155, .0032, C56_ROPE, 'x')
        with put(mb, x, y, z-L):
            turn(mb, [(r*.70, .015, .3), (r*.78, 0, .6), (r, 0, .8), (r, L*.42, 1), (r*1.12, L*.44, 1.05), (r, L*.46, .85), (r, L-.004, 1), (r*.94, L, 1.1), (r*.70, L, .7), (r*.62, L-.03, .25), (0, L-.03, .25)], c, reg=PLASTER, n=11)
            soft(mb, (0, -r*.86, L*.72), (r*1.15, r*.42, .020), '#4A3024', 3, 0, 8, 5)                                     # la bocca del flauto
            for q in (0, .0075):
                c56_ring(mb, (0, 0, L*.88-.012+q), r*1.02, .0036, ('#A8432F', '#3E7E80', '#46603A')[i % 3], 'z')
    return mb
