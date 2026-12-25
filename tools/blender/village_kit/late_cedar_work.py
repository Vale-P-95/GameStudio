# Cedar Deep, primo piano della tavola 02-cedar-boscaioli: poche cose grandi che si leggono in un colpo d'occhio.
# Il cavalletto col segone, la catasta grande e i tronchi corti appena scesi dallo scivolo. Prefisso _cw_ per le funzioni di supporto.
CW_BARK = ('#B4603E', '#A85638', '#BC6A44', '#9A5036')                                             # corteccia rosso-bruna
CW_HEAD, CW_RING, CW_HEART = '#FFDCB8', '#D98A4C', '#F2B87C'                                       # taglio fresco: chiaro, anelli arancio, cuore piu' caldo
CW_BEAM = ('#BE7E50', '#C88A58', '#B07248'); CW_DUST = '#F4A860'


def _cw_sub(R): return random.Random(R.randrange(1 << 30))


def _cw_head(mb, Q, rim, c, ax, lines, crack=4):
    """Testa segata: rim = giro di punti sull'orlo, c = centro, ax = direzione verso fuori. Labbro di corteccia scuro, anelli chiari e scuri netti, crepe a raggiera."""
    N = len(rim); r0 = sum((p-c).length for p in rim)/N; er = ENDS[0]; sd = Q.uniform(0, 90); cl, rg, ht = hx(CW_HEAD), hx(CW_RING), hx(CW_HEART); K = [.935]; T_ = [cl]
    ecc = (rim[0]-c)*Q.uniform(-.10, .10)+(rim[N//4]-c)*Q.uniform(-.10, .10); full = rim; rim = rim[::2]; n = N//2    # midollo mai proprio al centro; il disco ha meta' dei punti dell'orlo
    if C.lod == 2: rim, n = full, N
    if C.lod == 1: K += [.40]; T_ += [ht]                                                         # da lontano bastano gli anelli della texture, con lo stesso tono medio
    sharp = C.lod == 0 and lines > 2
    for i in range(lines):                                                                        # ogni anello scuro sta stretto fra due bordi chiari
        k = .80-.66*(i/max(1, lines-.4))**.92 if lines > 1 else .55; w = .030 if i else .022; m = tuple(lerp(a, b, .45*i/lines) for a, b in zip(cl, ht)); K += [k+w, k, k-w] if sharp else [k+w*2, k]; T_ += [m, tuple(z*(.92 if i else .8) for z in rg), m] if sharp else [m, rg]
    vs, cs, us = [], [], []; at = lambda i, k: c+(rim[i]-c)*k+ecc*(1-k); out = ax*r0*.012
    for j, k in enumerate(K):
        for i in range(n):
            t = 6.28319*i/n; w = 1+.035*n3((math.cos(t)*2, math.sin(t)*2, sd+k*3), 1.)*(0 < j); vs.append(at(i, k*w)+out); cs.append(tuple(z*(1+.10*n3((i*.7, k*4, sd), 1.)) for z in T_[j])); us.append(uv(er, .5+.36*k*math.cos(t), .5+.36*k*math.sin(t)))
    vs.append(c+ecc+out); cs.append(rg if lines > 2 else ht); us.append(uv(er, .5, .5)); m = len(K)
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]; up = (rim[1]-rim[0]).cross(c-rim[0]).dot(ax) > 0; O_ = lambda F: F if up else [f[::-1] for f in F]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, O_(fs), us, cs, smooth=False)
    b = [(i, (i+1) % n, N+(i+1) % n, N+i) for i in range(n)] if n == N else [f for i in range(n) for f in ((2*i, 2*i+1, N+i), (2*i+1, (2*i+2) % N, N+(i+1) % n, N+i))]; bk = hx(CW_BARK[1])    # orlo di corteccia, piu' fitto del disco
    mb.add(list(full)+[at(i, .935)+out for i in range(n)], O_(b), [uv(CLEAN, .3+.02*(i % 7), .4) for i in range(N+n)], [tuple(.66*z for z in bk)]*N+[tuple(.44*z for z in bk)]*n, smooth=False)
    if C.lod == 0:
        a0 = Q.uniform(0, 6.28); X = (rim[0]-c).normalized(); Y = ax.cross(X)
        for i in range(crack):                                                                    # crepe d'essiccazione: cunei sottili dall'orlo verso il cuore
            a = a0+6.28319*i/crack+Q.uniform(-.4, .4); d = X*math.cos(a)+Y*math.sin(a); s_ = ax.cross(d)*r0*Q.uniform(.013, .022); l0, l1 = Q.uniform(.10, .45), .90; q = c+ecc*.5+out*1.9; F = [q+d*r0*l1-s_, q+d*r0*l1+s_, q+d*r0*(l0+l1)*.5+s_*.9, q+d*r0*l0]
            mb.add(F, [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [(.34, .15, .07)]*4, smooth=False)
    mb.t = o


def _cw_log(mb, Q, p0, p1, r0, r1=None, col=None, seg=5, rings=(5, 5), crack=4):
    """Tronco segato: corteccia a solchi di bark_log e due teste chiare con gli anelli in geometria."""
    p0, p1 = Vector(p0), Vector(p1); m = L3(seg, 2, 1); b = len(mb.v); col = col or Q.choice(CW_BARK); bark_log(mb, Q, p0, p1, r0, r1, caps=(0, 0), col=col, seg=m); w = (len(mb.v)-b)//(m+1); ax = (p1-p0).normalized(); I = mb.M.inverted()
    q = _cw_sub(Q)
    for e in (0, 1): rim = [I @ Vector(mb.v[b+e*m*w+i]) for i in range(w-1)]; _cw_head(mb, q, rim, p1 if e else p0, ax if e else -ax, L3(rings[e], 0, 0), crack if e == 0 else 3)
    return b


def _cw_beam(mb, Q, a, b, w, t, side, col=None):
    """Trave squadrata da a a b, larga w lungo side."""
    with tint(mb, col or Q.choice(CW_BEAM)): lay(mb, Q, Vector(a), Vector(b), w, t, Vector(side), .018)


def _cw_dust(mb, Q, x, y, rx, ry, h, k, col=CW_DUST):
    """Segatura: mucchio arancio e, attorno, trucioli lunghi e corti sparsi. h = 0: solo i trucioli."""
    q = _cw_sub(Q); (mound(mb, _cw_sub(Q), x, y, rx, ry, h, col) if h else None)
    for i in range(L3(k, k//4, 0)):
        a, d = q.uniform(0, 6.28), (.55 if h else .05)+(.62 if h else 1.1)*math.sqrt(q.random()); px, py = x+math.cos(a)*rx*d, y+math.sin(a)*ry*d; l = q.uniform(.07, .19); az = q.uniform(0, 6.28); u = Vector((math.cos(az), math.sin(az), 0)); s_ = Vector((-u.y, u.x, 0))*l*q.uniform(.12, .22); z = .012+h*.55*max(0, 1-d) ; c = Vector((px, py, z)); lift = Vector((0, 0, q.uniform(.012, .035)))
        with tint(mb, q.choice(('#F6A95A', '#E07A34', '#FFC683', '#D9652E'))): mb.add([c-u*l/2-s_, c-u*l/2+s_, c+lift+s_, c+lift-s_, c+u*l/2+s_*.7, c+u*l/2-s_*.7], [(3, 2, 1, 0), (5, 4, 2, 3)], [uv(CLEAN, .3+.1*(j % 3), .3+.1*(j//2)) for j in range(6)], [1., 1., 1.1, 1.1, .85, .85], smooth=False)


def _cw_grass(mb, Q, pts, k=6, h=(.08, .20)):
    """Ciuffi d'erba bassi ai piedi del pezzo."""
    for x, y in pts:
        for _ in range(L3(k, 2, 1)): blade(mb, Q, (x+Q.gauss(0, .10), y+Q.gauss(0, .08), -.01), Q.uniform(*h), L3(.026, .04, .07), Q.uniform(.3, 1.1), Q.uniform(0, 6.28), 1, .85)


def _cw_wedge(mb, Q, c, along, l, h, w, col='#D9A062'):
    """Zeppa: c = mezzeria del filo sottile, sale lungo along fino all'altezza h."""
    a = Vector(along).normalized(); s_ = Vector((-a.y, a.x, 0))*w/2; c = Vector(c); V = [c-s_, c+s_, c+a*l+s_, c+a*l-s_]; V += [V[0]+Vector((0, 0, .008)), V[1]+Vector((0, 0, .008)), V[2]+Vector((0, 0, h)), V[3]+Vector((0, 0, h))]; rg = W_PAINT[1]; o = sum(V, Vector())/8
    with tint(mb, col):
        for f, k in (((0, 1, 2, 3), .5), ((4, 5, 6, 7), 1.05), ((0, 1, 5, 4), .8), ((1, 2, 6, 5), .82), ((2, 3, 7, 6), .95), ((3, 0, 4, 7), .82)):
            f = _cy_out(V, f, o); mb.add([V[i] for i in f], [(0, 1, 2, 3)], [uv(rg, .1, .3), uv(rg, .25, .3), uv(rg, .25, .6), uv(rg, .1, .6)], [k]*4, smooth=False)


# ---------------------------------------------------------------- 1) il cavalletto grande col segone
def _cw_saw(mb, Q, M_, L=2.6, h=.34, teeth=26):
    """Segone a due mani nel piano XZ di M_: filo dei denti panciuto verso il basso, dorso quasi dritto, due manici alle punte. Quota 0 = punta dei denti a meta' lama."""
    M0 = mb.M; mb.M = M0 @ M_; k = L3(teeth, teeth, 10); th, dt = .008, L3(.070, .070, .085); edge = lambda x: .105*(2*x/L)**2+dt; back = lambda x: h-.020*(2*x/L)**2
    o = getattr(mb, 't', None); mb.t = hx('#DCE6EE'); V, cs, F = [], [], []; n = L3(26, 13, 5); U = lambda q: [uv(PLASTER, .45, .5)]*q
    for sy in (-1, 1):                                                                            # faccia della lama: filo lucido, fascia chiara, dorso piu' scuro
        b = len(V)
        for i in range(n+1): x = L*(i/n-.5); a, z = edge(x), back(x); V += [(x, sy*th, a), (x, sy*th, a+.045), (x, sy*th, lerp(a, z, .78)), (x, sy*th*.7, z)]; cs += [(1., 1., 1.), (.86, .90, .94), (.76, .80, .86), (.50, .55, .62)]
        G = [(b+4*i+j, b+4*i+4+j, b+4*i+5+j, b+4*i+1+j) for i in range(n) for j in range(3)]; F += G if sy < 0 else [g[::-1] for g in G]
    w = 4*(n+1); F += [(4*i+3, 4*i+7, w+4*i+7, w+4*i+3) for i in range(n)]+[(4*i, w+4*i, w+4*i+4, 4*i+4) for i in range(n)]; F += [(j, j+1, w+j+1, w+j) for j in range(3)]+[(w+4*n+j, w+4*n+j+1, 4*n+j+1, 4*n+j) for j in range(3)]
    mb.add(V, F, U(len(V)), cs, smooth=False)
    for i in range(k):                                                                            # denti grandi, uno per uno, con la gola fra l'uno e l'altro
        x0, x1 = L*(i/k-.5)+.006, L*((i+1)/k-.5)-.006; xm = (x0+x1)/2; T = [(x0, 0, edge(x0)+.004), (xm-.012, 0, edge(xm)-dt), (xm+.012, 0, edge(xm)-dt), (x1, 0, edge(x1)+.004)]; s_ = .006
        mb.add([(x, -s_, z) for x, _, z in T]+[(x, s_, z) for x, _, z in T], [(0, 1, 2, 3), (7, 6, 5, 4)], U(8), [(.80, .85, .90), (1., 1., 1.), (1., 1., 1.), (.80, .85, .90)]*2, smooth=False)
    mb.t = o
    for sg in (-1, 1):                                                                            # manici: bastone tornito infilato in una fascetta di ferro
        x = sg*(L/2-.035); q = _cw_sub(Q); a, b = edge(x)-.05, back(x)
        # il capo basso si impugna sopra la lama, quello alto sotto: le mani stanno a 1,3-1,6 m da tutte e due le parti
        P_ = [(0, -.02, .7), (.026, 0, .9), (.024, b-a, .9), (.030, b-a+.03, 1.), (.026, b-a+.14, 1.05), (.034, b-a+.25, 1.05), (.022, b-a+.285, 1.1), (0, b-a+.29, 1.1)]
        with tint(mb, '#C98442'): lathe(mb, P_ if sg < 0 else [(r_, b-a-z, c_) for r_, z, c_ in P_[::-1]], CLEAN, (x, 0, a), n=L3(9, 6, 4))
        if C.lod < 2: [lathe(mb, [(.025, z-.018, .6), (.035, z-.014, 1.), (.035, z+.014, 1.), (.025, z+.018, .6)], IRON, (x, 0, 0), n=L3(9, 6, 4)) for z in (a+.075, b-.03)]
    mb.M = M0


def forest_great_trestle(R):
    """Il cavalletto grande: tronco lungo 5,6 m posato basso su due cavalletti e legato; il segone a due mani morde in alto, di sbieco, e sporge sopra il tronco."""
    mb = MB(); Q = _cw_sub(R); L, zc, xs = 5.6, 1.0, .35; r0, r1 = .455, .465; X_ = (-1.80, 1.80); zb = .545
    v0, f0 = len(mb.v), len(mb.f); _cw_log(mb, Q, (-L/2, 0, zc), (L/2, 0, zc), r0, r1, CW_BARK[0], 11, (6, 6), 6); v1, f1 = len(mb.v), len(mb.f)
    from mathutils.bvhtree import BVHTree
    F_ = [f for f in mb.f[f0:f1]]; tree = BVHTree.FromPolygons(mb.v, F_)
    # taglio: piano verticale di sbieco (44 gradi dall'asse), lama inclinata col capo di fondo in alto
    ps, tl = math.radians(44), math.radians(13); hd = Vector((math.cos(ps), math.sin(ps), 0)); d = (hd*math.cos(tl)+Vector((0, 0, math.sin(tl)))).normalized(); u = (Vector((0, 0, 1))*math.cos(tl)-hd*math.sin(tl)).normalized(); nn = d.cross(u).normalized(); E = Vector((xs, 0, zc+.46-.145))
    M_ = Matrix((d, -nn, u)).transposed().to_4x4(); M_.translation = E
    m = L3(26, 14, 8); W_ = (-.050, -.018, .018, .050); rows = []; edge = lambda t: .105*(2*t/2.6)**2-.035
    for i in range(m+1):                                                                          # solco: labbri di legno fresco e fessura scura, posati sulla corteccia vera
        a = lerp(-.02, math.pi+.02, i/m); dr = hd*math.cos(a)+Vector((0, 0, math.sin(a))); row = []
        for w in W_:
            c0 = Vector((xs, 0, zc))+nn*w; hit = tree.ray_cast(c0, dr)[0]; row.append((hit or c0+dr*.46)+dr*(.012 if abs(w) < .03 else .004))
        p = (row[1]+row[2])/2-E
        if p.dot(u) > edge(p.dot(d)): rows.append(row)
    o = getattr(mb, 't', None); mb.t = None
    for j, cc in ((0, hx('#F6B06A')), (1, (.16, .07, .04)), (2, hx('#F6B06A'))):
        V = [r_[j+k] for r_ in rows for k in (0, 1)]; G = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(rows)-1)]; q = rows[len(rows)//2]
        if (V[1]-V[0]).cross(V[3]-V[0]).dot(V[0]-Vector((xs, 0, zc))) < 0: G = [g[::-1] for g in G]
        mb.add(V, G, [uv(CLEAN, .3+.05*(i % 4), .4+.1*(i % 2)) for i in range(len(V))], [cc]*len(V), smooth=False)
    mb.t = o; _cw_saw(mb, Q, M_)
    # due cavalletti: trave di traverso, quattro gambe divaricate, zeppe che fermano il tronco
    for x in X_:
        _cw_beam(mb, Q, (x, -.82, zb-.13), (x, .82, zb-.13), .25, .25, (1, 0, 0), CW_BEAM[1])
        for sg in (-1, 1):
            for sx in (-1, 1): a, b = Vector((x+sx*.40, sg*1.0, -.10)), Vector((x+sx*.185, sg*.60, zb+.24)); _cw_beam(mb, Q, a, b, .17, .16, (1, 0, 0), Q.choice(CW_BEAM[::2]))
            _cw_wedge(mb, Q, (x, sg*.13, zb-.004), (0, sg, 0), .30, .135, .22)
            if C.lod == 0:                                                                        # caviglie che stringono gambe e trave
                with tint(mb, '#D9A062'): log(mb, Q, (x-.31, sg*.72, zb-.13), (x+.31, sg*.72, zb-.13), .028, .026, wob=.05, seg=1)
        ra = .50; tz = zb+.02                                                                     # corda: passa sopra il tronco e si avvolge alla trave dai due lati
        for dx in L3((-.062, 0, .062), (-.04, .04), (0,)):
            A = [Vector((x+dx, math.cos(a)*ra, zc+math.sin(a)*(ra-.005))) for a in (math.pi*(1-i/L3(16, 9, 7)) for i in range(L3(17, 10, 8)))]; cord(mb, [Vector((x+dx, -.50, tz))]+A+[Vector((x+dx, .50, tz))], L3(.027, .040, .08), CY_ROPE)
        if C.lod < 2:
            for sg in (-1, 1):
                for i in range(L3(3, 1, 0)): y = sg*(.455+.062*i); P_ = [Vector((x+a, y, zb-.13+b)) for a, b in ((-.12, .145), (.12, .145), (.145, .12), (.145, -.12), (.12, -.145), (-.12, -.145), (-.145, -.12), (-.145, .12), (-.12, .145))]; cord(mb, P_, .027, CY_ROPE)
    _cw_beam(mb, Q, (X_[0]-.35, 0, zb-.32), (X_[1]+.35, 0, zb-.32), .15, .13, (0, 1, 0), CW_BEAM[2])    # catena che lega i due cavalletti
    # segatura sotto il taglio: colmo dalla parte dove esce la lama, poi un velo largo
    _cw_dust(mb, Q, xs, -.15, 1.05, .95, .26, 40); _cw_dust(mb, Q, xs+.1, -.25, 1.95, 1.40, .05, 90, '#E8965A')
    # assi fresche appoggiate al capo del tronco: tangenti alla corteccia
    for x, y0, w, t, dx in ((2.36, -1.22, .26, .055, .05), (2.62, -1.05, .22, .05, -.02)):
        rr = .485+t/2; D = math.hypot(y0, zc-t/2); a = math.atan2(zc-t/2, -y0)+math.asin(rr/D); s_ = Vector((dx, math.cos(a), math.sin(a))).normalized(); a0 = Vector((x, y0, t*.4))
        with tint(mb, Q.choice(('#EFA860', '#F4B570'))): lay(mb, Q, a0, a0+s_*1.72, w, t, Vector((1, 0, 0)), .008)
    for x, y, a, l, z in ((1.55, 1.42, 6, 1.7, .03), (1.62, 1.44, -7, 1.5, .078)):
        with tint(mb, '#E8A058'): plank(mb, Q, (x, y, z), (l, .24, .05), Matrix.Rotation(math.radians(a), 4, 'Z'), bev=.008)
    # mazza e cuneo di ferro posati a terra, pronti per aprire il taglio
    hx_, hy = 1.28, -1.46; q = Vector((-.90, .42, 0)).normalized(); s_ = Vector((-q.y, q.x, 0)); c = Vector((hx_, hy, .105))
    with tint(mb, '#A06A48'): log(mb, Q, c-s_*.17, c+s_*.17, .105, .105, wob=.04, seg=1)
    if C.lod < 2:
        for sg in (-1, 1): cord(mb, [c+s_*sg*.115+(q*math.cos(a)+Vector((0, 0, math.sin(a))))*.108 for a in (6.28319*i/L3(12, 7, 5) for i in range(L3(13, 8, 6)))], .013, '#5A5450')
    root(mb, Q, [c-q*.14, c+q*.40-Vector((0, 0, .025)), c+q*.86-Vector((0, 0, .078))], .026, .022, '#D9A864', .15)
    _cw_wedge(mb, Q, (1.72, -1.30, .0), (.8, -.5, 0), .24, .085, .10, '#8E969C')
    _cw_grass(mb, Q, [(-2.5, -.9), (-2.35, .95), (2.3, 1.0), (-1.4, 1.2), (2.95, -.5), (-1.55, -1.25), (.3, 1.75)], 7)
    return mb, [((-L/2, -.46, zc-.46), (L/2, .46, zc+.46)), ((-2.15, -.78, 0), (2.15, .78, zc)), ((2.2, -1.2, 0), (2.76, -.46, 1.0))]


# ---------------------------------------------------------------- 2) la catasta grande
def _cw_stack(Q, n0, rows, ra, rb, gap=.02):
    """Sezione della catasta: (fila, x, z, raggio). Ogni tronco posa davvero sui due sotto."""
    r = [Q.uniform(ra, rb) for _ in range(n0)]; x = [0.]
    for a, b in zip(r, r[1:]): x.append(x[-1]+math.sqrt((a+b+gap)**2-(a-b)**2))
    mx = (x[0]-r[0]+x[-1]+r[-1])/2; row = [(a-mx, b, b) for a, b in zip(x, r)]; out = [(0, *p) for p in row]
    for k in range(1, rows):
        new = []
        for (x0, z0, r0), (x1, z1, r1) in zip(row, row[1:]):
            q = Q.uniform(ra, rb)
            for _ in range(60):
                A, B = r0+q, r1+q; D = math.hypot(x1-x0, z1-z0); t = (A*A-B*B+D*D)/(2*D); h = math.sqrt(max(1e-6, A*A-t*t)); ex, ez = (x1-x0)/D, (z1-z0)/D; px, pz = x0+ex*t-ez*h, z0+ez*t+ex*h
                if new and math.hypot(px-new[-1][0], pz-new[-1][1]) < q+new[-1][2]-.004 and q > ra*.8: q *= .985
                else: break
            new.append((px, pz, q))
        row = new; out += [(k, *p) for p in row]
    return out


def forest_great_pile(R):
    """Catasta grande: cinque file di tronchi segati con le teste chiare verso il davanti, tenute da pali e zeppe; uno e' sfilato a meta', uno e' rotolato a lato."""
    mb = MB(); Q = _cw_sub(R); L = 4.4; S = _cw_stack(Q, 6, 5, .345, .455); xl, xr = min(x-r for _, x, z, r in S), max(x+r for _, x, z, r in S)
    for i, (k, x, z, r) in enumerate(S):
        q = _cw_sub(Q); dy = q.uniform(-.17, .17)-(.80 if (k, i) == (0, 3) else .34 if i in (7, 13) else 0); sk = q.uniform(-.012, .012); _cw_log(mb, q, (x-sk, -L/2+dy, z), (x+sk, L/2+dy, z), r, r*.97, CW_BARK[(i*3+k) % 4], 3, (3, 1), 4)
    q = _cw_sub(Q); a, b = Vector((xr+.62, -3.55, .425)), Vector((xr+1.30, .78, .405)); _cw_log(mb, q, a, b, .43, .41, CW_BARK[2], 5, (5, 2), 5); ax = (b-a).normalized(); s_ = Vector((ax.y, -ax.x, 0))
    for t in (.9, 3.4):
        for sg in (-1, 1): _cw_wedge(mb, q, a+ax*t+s_*sg*.16+Vector((0, 0, -.43)), s_*sg, .40, .20, .15)
    for sg, xe in ((-1, xl), (1, xr)):                                                            # pali piantati contro i tronchi di sponda, col puntello dietro
        for y in (-1.45, 1.45):
            with tint(mb, CW_BEAM[1]): log(mb, Q, (xe+sg*.13, y, -.45), (xe+sg*.16, y, 1.72+Q.uniform(-.1, .1)), .125, .110, wob=.12)
            _cw_beam(mb, Q, (xe+sg*.78, y, -.10), (xe+sg*.24, y, .98), .13, .12, (0, 1, 0), CW_BEAM[2])
            if C.lod == 0: wrap(mb, xe+sg*.150, y, .92, .140, 3, CY_ROPE)
        for y in (-1.95, .10): _cw_wedge(mb, Q, (xe-sg*.26, y, 0), (sg, 0, 0), .38, .19, .18)
    _cw_dust(mb, Q, -.3, -2.95, 2.2, .50, 0, 64); q = _cw_sub(Q)
    for x, y, a_, l in ((-1.75, -3.05, 24, .8), (-1.35, -2.92, -14, .6), (.75, -3.3, 12, .55)):    # sciaveri di corteccia e legno a terra
        with tint(mb, q.choice(('#F2B26C', '#C46A3A'))): plank(mb, q, (x, y, .03), (l, .17, .04), Matrix.Rotation(math.radians(a_), 4, 'Z'), bev=.01)
    _cw_grass(mb, Q, [(xl-.5, -1.9), (xl-.35, .2), (xl-.6, 1.8), (xr+.35, 1.9), (xr+.28, -.4), (-1.9, -2.45), (1.7, -2.5), (.2, 2.55), (xr+1.75, -.6), (xr+.2, -3.0)], 7)
    bx = []                                                                                       # collisione: un gradone per fila, piu' il tronco a lato
    for k in range(5): P_ = [p for p in S if p[0] == k]; bx.append(((min(p[1]-p[3]*.8 for p in P_), -L/2-.05, 0 if k == 0 else min(p[2]-p[3] for p in P_)), (max(p[1]+p[3]*.8 for p in P_), L/2+.05, max(p[2]+p[3] for p in P_)-.03)))
    x3 = S[3][1]; r3 = S[3][3]; bx.append(((x3-r3, -L/2-.95, 0), (x3+r3, -L/2, 2*r3))); n = 3
    for i in range(n): p, w = a.lerp(b, i/n), a.lerp(b, (i+1)/n); bx.append(((min(p.x, w.x)-.38, p.y, 0), (max(p.x, w.x)+.38, w.y, .80)))
    return mb, bx


# ---------------------------------------------------------------- 3) il legno appena sceso
def forest_small_pile(R):
    """Cinque tronchi corti ai piedi dello scivolo: tre a terra, due sopra, teste chiare verso il davanti."""
    mb = MB(); Q = _cw_sub(R); L = 1.6; S = _cw_stack(Q, 3, 2, .205, .258, .015)
    for i, (k, x, z, r) in enumerate(S): q = _cw_sub(Q); dy = (-.10, .12, -.16, .05, -.22)[i]; sk = (.03, -.01, -.035, .012, -.012)[i]*(k == 0); _cw_log(mb, q, (x-sk, -L/2+dy, z), (x+sk, L/2+dy, z), r, r*.96, CW_BARK[(i*2+1) % 4], 3, (3, 1), 3)
    xl, xr = S[0][1]-S[0][3], S[2][1]+S[2][3]
    for sg, xe in ((-1, xl), (1, xr)):
        for y in (-.42, .45): _cw_wedge(mb, Q, (xe-sg*.17, y, 0), (sg, 0, 0), .27, .13, .13)
    _cw_dust(mb, Q, 0, -1.05, .80, .30, 0, 26); _cw_grass(mb, Q, [(xl-.2, -.1), (xr+.2, .5), (xr+.15, -.75), (-.3, .95)], 5)
    return mb, [((xl+.03, -L/2-.05, 0), (xr-.03, L/2+.05, .45)), ((S[3][1]-S[3][3]*.8, -L/2-.05, .45), (S[4][1]+S[4][3]*.8, L/2+.05, S[3][2]+S[3][3]-.03))]


for _f in (forest_great_trestle, forest_great_pile, forest_small_pile): LATE[_f.__name__] = _f; BARE.add(_f.__name__)   # erba e segatura sono gia' nei pezzi
