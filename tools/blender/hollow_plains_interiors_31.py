# Bottega dei cartai di Scrivenhold, pezzi del gruppo A (eseguito da hollow_plains_interiors.py).
# Tini di pietra, cavalletto dei fogli bagnati, torchio, pile, canaletta e mensola degli attrezzi.
SH_A_OAK = ('#6E4A30', '#7E5638', '#5E3E28', '#74492C'); SH_A_STONE = ('#A89C94', '#948A88', '#9E938C', '#8C8284'); SH_A_PAPER = ('#EADFC4', '#E2D4B4', '#E6D8BA', '#DCCBA6')
SH_A_FELT = ('#8E8478', '#A39A8A', '#7C7469'); SH_A_PULP = '#D6CCB0'
@contextmanager
def sh_a_cls(mb, c):
    """Classe di superficie (metallo, ruvidita') per tutto cio' che si aggiunge dentro."""
    o = getattr(mb, 'cls', None); mb.cls = c
    try: yield
    finally: mb.cls = o
def sh_a_pal(R, P): return R.choice(P)
def sh_a_leaf(mb, f, a, b, t, col, cs=1., up=None, reg=None, back=.86, rim=.70):
    """Foglio, feltro o panno con spessore vero t: due facce e il taglio tutt'intorno. La normale di f(u, v) e' du x dv."""
    def N(u, v):
        if up: return Vector(up)
        e = .01; u, v = min(u, 1-e), min(v, 1-e); return (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v)).normalized()
    q = cs if callable(cs) else (lambda u, v: cs); F = {}
    for i in range(a+1):
        for j in range(b+1): F[i, j] = (f(i/a, j/b), N(i/a, j/b)*t/2)
    L = [(i, 0) for i in range(a)]+[(a, j) for j in range(b)]+[(i, b) for i in range(a, 0, -1)]+[(0, j) for j in range(b, 0, -1)]; n = len(L); w = b+1; G = [(i*w+j, (i+1)*w+j, (i+1)*w+j+1, i*w+j+1) for i in range(a) for j in range(b)]; K = [(i, j) for i in range(a+1) for j in range(b+1)]; us = [uv(reg or PLASTER, .15+.35*i/a, .15+.35*j/b) for i, j in K]
    with tint(mb, col):
        mb.add([F[k][0]+F[k][1] for k in K], G, us, [q(i/a, j/b) for i, j in K]); mb.add([F[k][0]-F[k][1] for k in K], [g[::-1] for g in G], us, [q(i/a, j/b)*back for i, j in K])
        mb.add([F[k][0]-F[k][1] for k in L]+[F[k][0]+F[k][1] for k in L], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(PLASTER, .3, .3)]*(2*n), [q(i/a, j/b)*rim for i, j in L]*2)
def sh_a_torus(mb, c, r, t, col, n=12, m=5, ax='z', reg=None):
    """Anello tondo leggero: cappi, occhielli, cerchi."""
    A = {'z': (Vector((1, 0, 0)), Vector((0, 1, 0))), 'y': (Vector((0, 0, 1)), Vector((1, 0, 0))), 'x': (Vector((0, 1, 0)), Vector((0, 0, 1)))}[ax]; Z = A[0].cross(A[1]); c = Vector(c); vs = []
    for i in range(n):
        d = A[0]*math.cos(6.2832*i/n)+A[1]*math.sin(6.2832*i/n); vs += [c+d*(r+t*math.cos(6.2832*j/m))+Z*t*math.sin(6.2832*j/m) for j in range(m)]
    with tint(mb, col): mb.add(vs, [(i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n) for j in range(m)], [uv(reg or PLASTER, .4, .4)]*len(vs), [.95]*len(vs))
def sh_a_bolt(mb, p, d, r=.022, col='#77757C'):
    """Testa di bullone ribattuta su rondella, orientata lungo d."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); turn(mb, [(r*1.55, -.002, .5), (r*1.55, .004, .8), (r*1.05, .006, .55), (r, .012, 1), (r*.62, .021, 1.15), (0, .024, 1.2)], col, reg=IRON, n=10); mb.M = o
def sh_a_beam(mb, R, c, s, long=0, col=None, bev=.014, nicks=3):
    """Trave di rovere con spigoli consumati: qualche fessura scura e scheggia chiara lungo la fibra, sul davanti."""
    box(mb, R, c, s, col or sh_a_pal(R, SH_A_OAK), long, bev=bev); L = s[long]; o = [k for k in (0, 2) if k != long][0]; y = c[1]-s[1]/2-.0012
    for i in range(nicks):
        l = R.uniform(.10, .30)*L; p = R.uniform(-.40, .40)*(L-l); q = R.uniform(-.34, .34)*s[o]; k = R.uniform(-.012, .012); w = R.uniform(.0016, .0036); P = [(-l/2, q-k), (0, q-w), (l/2, q+k), (0, q+w)]
        V = [(c[0]+p+u, y, c[2]+v) if long == 0 else (c[0]+v, y, c[2]+p+u) for u, v in P]; V = V if long == 0 else V[::-1]
        with tint(mb, '#3A2418' if i % 3 else '#9E6C44'): quad(mb, V, W_PAINT[1], 1.)
# ---------- carta
def sh_a_ream(mb, R, c, w, d, H, rz=0, felt=0, th=.017, cols=SH_A_PAPER, curl=1., ragged=1., a=6, b=4):
    """Risma di fogli fatti a mano: plichi sfalsati e ondulati, orli che si alzano; ogni felt plichi, un feltro grigio piu' largo."""
    z, i = 0., 0
    with put(mb, *c, rz):
        while z < H:
            fl = felt and i % felt == felt-1; t = R.uniform(.7, 1.25)*th*(.62 if fl else 1); ww, dd = (w*R.uniform(.955, 1.03)+(.03 if fl else 0), d*R.uniform(.955, 1.03)+(.03 if fl else 0)); ox, oy = R.uniform(-.013, .013)*ragged, R.uniform(-.013, .013)*ragged; rr = math.radians(R.uniform(-3.2, 3.2)*ragged); p1, p2, k = R.uniform(0, 6), R.uniform(0, 6), R.uniform(.5, 1.)*curl; top = z+t >= H
            def f(u, v, z=z, t=t, ww=ww, dd=dd, ox=ox, oy=oy, rr=rr, p1=p1, p2=p2, k=k, fl=fl, top=top):
                x, y = ww*(u-.5), dd*(v-.5); e = max(abs(2*u-1), abs(2*v-1))**5; x += .006*math.sin(v*9+p1); y += .006*math.sin(u*11+p2); q = (abs(2*u-1)*abs(2*v-1))**3
                return Vector((ox+x*math.cos(rr)-y*math.sin(rr), oy+x*math.sin(rr)+y*math.cos(rr), z+t/2+k*e*(.0045*math.sin(u*8+p1)+.0045*math.sin(v*7+p2))+q*k*(.022 if top else .004)*(1+math.sin(p1+u*4+v*3))/2))
            sh_a_leaf(mb, f, a, b, t*.86, sh_a_pal(R, SH_A_FELT if fl else cols), lambda u, v, p=p1: .90+.10*math.sin(u*6+v*5+p), (0, 0, 1), back=.5, rim=.66 if i % 2 else .82); z += t; i += 1
    return c[2]+z
def sh_a_floor_leaf(mb, R, x, y, w=.21, h=.29, rz=0, wet=0., z=.004, col=None, curl=1.):
    """Foglio caduto: disteso a terra con due angoli sollevati; bagnato = piu' scuro, lucido e quasi piatto."""
    p = R.uniform(0, 6); k = curl*(1-.75*wet); cc = R.sample((0, 1, 2, 3), 2)
    def f(u, v):
        q = sum((abs(u-(c % 2))-1)**4*(abs(v-(c//2))-1)**4*s for c, s in zip(cc, (.055, .030))); return Vector((w*(u-.5)+.008*math.sin(v*8+p), h*(v-.5)+.006*math.sin(u*9+p), z+.002+k*(q+.004*(1+math.sin(u*5+v*7+p)))))
    with put(mb, x, y, 0, rz), sh_a_cls(mb, (0., lerp(.85, .28, wet))): sh_a_leaf(mb, f, 6, 7, .0024, col or sh_a_pal(R, SH_A_PAPER if wet < .5 else ('#BFB294', '#C9BC9C', '#B4A688')), lambda u, v: .90+.10*math.sin(u*7+v*4+p), (0, 0, 1))
def sh_a_hung(mb, R, x, y, z, w, h, hi=True, stain=True, ph=None, col=None):
    """Foglio bagnato appeso per il bordo alto: ondulazione molle, orlo intonso, angoli bassi che si arricciano in avanti."""
    p = R.uniform(0, 6) if ph is None else ph; s = R.uniform(-.012, .012); a, b = (9, 10) if hi else (5, 4); m = 1.; cn = int(p*10) % 2
    def f(u, v):
        d = 1-v; return Vector((x+w*(u-.5)+s*d+.004*math.sin(v*17+p)*(1 if u in (0, 1) else 0), y-.004-m*d*(.016*math.sin(u*5.2+p)+.007*math.sin(u*11+v*4+p))-.042*(d**4)*abs(u-cn)**2, z-h*d-.005*math.sin(u*13+p)*(d > .99)+.006*math.cos((u-.5)*12.6)*(v > .99)-.004))
    def cs(u, v): return (.93+.07*math.sin(u*5.2+p+1.4))*(1 if not stain else .93+.07*math.tanh(6*n3((u*2+p, v*3, 0), 1.6)+.6))*lerp(.90, 1, min(1, v*2.5))
    sh_a_leaf(mb, f, a, b, .0032, col or sh_a_pal(R, SH_A_PAPER), cs, (0, -1, 0))
def sh_a_mould(mb, R, w=.42, h=.32, t=.022, col=None, ribs=9):
    """Telaio da cartaio: cornice a giunti, costole, fili di vergella d'ottone. Centro nell'origine, faccia verso -Y."""
    c = col or sh_a_pal(R, ('#8A5E3C', '#7E5638')); [box(mb, R, (0, 0, s*(h/2-.012)), (w, t, .026), c, 0, bev=.004) for s in (-1, 1)]; [box(mb, R, (s*(w/2-.012), 0, 0), (.026, t, h-.046), c, 2, bev=.004) for s in (-1, 1)]
    with tint(mb, '#C7B07A'): sheet(mb, lambda u, v: Vector((lerp(-w/2+.02, w/2-.02, u), -.001, lerp(-h/2+.02, h/2-.02, v))), 1, 1, PLASTER, .75); sheet(mb, lambda u, v: Vector((lerp(-w/2+.02, w/2-.02, u), .002, lerp(-h/2+.02, h/2-.02, v))), 1, 1, PLASTER, .6, flip=True)
    for i in range(ribs): z = lerp(-h/2+.03, h/2-.03, i/(ribs-1)); rod(mb, (-w/2+.02, -.004, z), (w/2-.02, -.004, z), .0016, BRASS, n=4)
    for i in range(1, 4): x = lerp(-w/2, w/2, i/4); rod(mb, (x, -.006, -h/2+.02), (x, -.006, h/2-.02), .003, BRASS, n=4)
    [soft(mb, (sx*(w/2-.012), -t/2-.001, sz*(h/2-.012)-.004), (.008, .006, .008), BRASS, 2, 0, 6, 4) for sx in (-1, 1) for sz in (-1, 1)]
# ---------- tino di pietra
SH_A_VAT = [(.470, .305), (.500, .330), (.535, .400), (.565, .500), (.575, .590), (.562, .680), (.535, .760), (.520, .800), (.522, .806)]
SH_A_LIP = [(.522, .806), (.560, .806), (.592, .820), (.604, .848), (.606, .890), (.594, .922), (.566, .942), (.530, .948), (.498, .940), (.480, .918), (.474, .880), (.472, .800)]
def sh_a_ring_stone(mb, R, r0, r1, z0, z1, a0, a1, col, b=.016, k=4):
    """Concio curvo smussato di uno zoccolo tondo."""
    P = [(r0, z1, .8), (r1-b, z1, 1), (r1, z1-b, 1.12), (r1+R.uniform(-.004, .006), (z0+z1)/2, .95), (r1, z0+b*.6, .8), (r1-b*.6, z0, .45)]; n = len(P); vs, cs = [], []; w = b*.5/r1
    for i in range(k+1):
        for q, (r, z, sh) in enumerate(P): e = 1 if i in (0, k) else 0; a = lerp(a0, a1, i/k)+(w if i == 0 else -w if i == k else 0)*(0 if q == 0 else 1); rr = r-(b*.45 if e and q else 0); vs.append((rr*math.cos(a), rr*math.sin(a), z)); cs.append(sh*(.72 if e else 1)*(1+.10*n3((a*3, z*5, r), 2.)))
    reg = R.choice(S_PAINT); us = [uv(reg, i/k, q/(n-1)) for i in range(k+1) for q in range(n)]
    with tint(mb, col): mb.add(vs, [(i*n+q, i*n+q+1, (i+1)*n+q+1, (i+1)*n+q) for i in range(k) for q in range(n-1)]+[tuple(range(n))[::-1], tuple(k*n+q for q in range(n))], us, cs)
def sh_a_vat_r(z):
    """Raggio esterno del tino alla quota z, con l'orlo che fa da grondaia."""
    P = [(.592, 0), (.592, .118), (.592, .122), (.545, .124), (.535, .215), (.50, .222), (.505, .245), (.500, .29)]+SH_A_VAT[:-1]+[(.560, .806), (.592, .820), (.604, .848), (.606, .890), (.594, .922)]
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        if z <= z1: return lerp(r0, r1, (z-z0)/max(1e-6, z1-z0))
    return .594
def sh_a_drip(mb, R, a, z1, w, t=.017, col=SH_A_PULP):
    """Colatura di polpa: nasce dentro l'orlo, lo scavalca e scende aderente alla pietra fino a z1, con la goccia in fondo."""
    P = [(.476, .872), (.482, .922), (.500, .944), (.530, .952), (.566, .946), (.596, .925), (.607, .890), (.606, .850)]; z = .82; r = .600
    while z > z1:
        q = sh_a_vat_r(z)+.007; r = max(q, r-.012) if z > .50 else max(q, r-.006); P.append((r, z)); z -= .030
    P.append((max(sh_a_vat_r(z1)+.004, r-.010), z1)); n = len(P); m = 10; vs, cs = [], []; p = R.uniform(0, 6)
    for i, (r, z) in enumerate(P):
        s = i/(n-1); g = w*(lerp(1.5, .55, min(1, s*1.25))*(1+.16*math.sin(i*.55+p))+(.65*math.exp(-((s-.95)/.045)**2)))*(.12 if i == n-1 else 1)*(1 if i else .6); h = t*(lerp(.55, .9, s)+.8*math.exp(-((s-.95)/.05)**2))*(.2 if i == n-1 else 1); u = (P[min(i+1, n-1)][0]-P[max(i-1, 0)][0], P[min(i+1, n-1)][1]-P[max(i-1, 0)][1]); L = math.hypot(*u) or 1; no = (-u[1]/L, u[0]/L); aa = a+.030*math.sin(i*.27+p)*min(1, s*3)
        for j in range(m): c = 6.2832*j/m; d = h*math.sin(c)*(1 if j <= m//2 else .35)-.006; rr = r+no[0]*d; vs.append((rr*math.cos(aa)+g*math.cos(c)*math.sin(aa), rr*math.sin(aa)-g*math.cos(c)*math.cos(aa), z+no[1]*d)); cs.append(lerp(.74, 1.06, max(0, math.sin(c))))
    with tint(mb, col), sh_a_cls(mb, (0., .20)): mb.add(vs, [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n-1) for j in range(m)], [uv(PLASTER, .4, .4)]*len(vs), cs)
def sh_a_paddle(mb, R, az, tilt=1.0, L=1.10, r=.0, off=0., col=None):
    """Pala di rovere appoggiata all'orlo: piede largo nella polpa, manico che si assottiglia, capo tondo. az in gradi."""
    a = math.radians(az); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); V = (d+Vector((0, 0, tilt))).normalized(); n = s.cross(V)
    if n.z < 0: n = -n                                                                              # lato alto della pala
    T = [(0, .080, .014), (.30, .078, .017), (.46, .064, .022), (.58, .046, .028), (.78, .036, .031), (.93, .038, .033), (.98, .035, .030), (1., .017, .014)]; e = d*.468+s*off+Vector((0, 0, .952)); B = e+n*.032-V*(L*.66); k = 10; vs, cs = [], []; tw = R.uniform(-.2, .2)
    for t, w, h in T:
        for j in range(k): c = 6.2832*j/k; vs.append(B+V*(L*t)+(s*math.cos(tw)+n*math.sin(tw))*(w*math.copysign(abs(math.cos(c))**.75, math.cos(c)))+(n*math.cos(tw)-s*math.sin(tw))*(h*math.copysign(abs(math.sin(c))**.75, math.sin(c)))); cs.append(lerp(.70, 1.06, (math.sin(c)+1)/2)*(.8 if t < .5 else 1))
    m = len(T); F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(m-1) for j in range(k)]+[tuple((m-1)*k+j for j in range(k))]; ok = (s.cross(n)).dot(V) > 0
    with tint(mb, col or sh_a_pal(R, ('#8A5A36', '#7E5230'))): mb.add(vs, F if ok else [q[::-1] for q in F], [uv(W_PAINT[1], .1+.8*T[i][0], abs(2*j/k-1)) for i in range(m) for j in range(k)], cs)
    return B+V*((.868-B.z)/V.z)
def p_sh_pulp_vat(R, s=1., paddles=(205, 318), drips=((-1.32, .012, .034), (-1.02, .47, .020), (-1.62, .60, .017), (-.42, .30, .018), (-2.45, .55, .022), (.35, .52, .019), (2.2, .42, .020))):
    """Tino tondo di pietra scolpita su due giri di conci: fascia scura, ventre a doghe di pietra, orlo spesso; polpa lattiginosa con grumi,
    pale di legno appoggiate all'orlo, colature. drips = (angolo, quota d'arrivo, larghezza); paddles = angoli in gradi (tre = come i tini della tavola)."""
    mb = MB(); o = mb.M.copy(); mb.M = o @ Matrix.Scale(s, 4)
    for (n, r1, z0, z1, a) in ((9, .592, 0, .120, .15), (11, .535, .118, .218, .42)):
        A = [a+6.2832*(i+R.uniform(-.12, .12))/n for i in range(n)]; A.append(A[0]+6.2832); [sh_a_ring_stone(mb, R, .40, r1+R.uniform(-.008, .010), z0, z1-R.uniform(0, .006), p, q, sh_a_pal(R, SH_A_STONE)) for p, q in zip(A, A[1:])]
    turn(mb, [(.555, .002, .3), (.555, .110, .3), (.505, .112, .3), (.505, .214, .3)], '#4A4446', reg=S_PAINT[2], n=24); turn(mb, [(.46, .214, .4), (.500, .218, .55), (.512, .228, .9), (.514, .246, 1), (.500, .258, .6), (.494, .264, .45), (.508, .272, .85), (.508, .290, .95), (.488, .300, .5), (.470, .305, .4)], '#7C7476', reg=S_PAINT[2], n=40)
    J = 16; N = J*5; AN = [6.2832*(j+q)/J for j in range(J) for q in (0, .055, .35, .65, .945)]; jz = [R.uniform(-.25, .25) for _ in range(J)]; hue = [R.uniform(.88, 1.06) for _ in range(J)]; sd = R.uniform(0, 40)
    def body(prof, sh, col, joint, reg):
        vs, us, cs = [], [], []; m = N+1
        for q, (r, z) in enumerate(prof):
            for i in range(m):
                a = AN[i % N]; g = i % 5 == 0; k = r-(joint if g else -.002)*(1 if .31 < z else 0)+.007*n3((math.cos(a)*2, math.sin(a)*2, z*5), 2.2, sd)*(1 if q < len(prof)-1 else 0); w = n3((math.cos(a)*3, math.sin(a)*3, z*6), 1.6, sd+3); c = sh(q)*hue[(i % N)//5]*(.40 if g and joint else 1)*(1+.20*w); vs.append((k*math.cos(a), k*math.sin(a), z)); us.append(uv(reg, tri_wave((i//5+(0, .055, .35, .65, .945)[i % 5])/J*8), q/(len(prof)-1))); cs.append((c*(1+.05*w), c, c*(1.04-.05*w)))
        with tint(mb, col): mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(len(prof)-1) for i in range(N)], us, cs)
    body(SH_A_VAT, lambda q: (.55, .72, .84, .95, 1.02, 1.02, .92, .62, .50)[q], '#A0948E', .006, S_PAINT[1]); body(SH_A_LIP, lambda q: (.45, .55, .82, 1, 1.05, 1.12, 1.16, 1.16, 1.05, .75, .60, .50)[q], '#A89C98', .004, S_PAINT[4])
    for _ in range(7):                                                                              # scheggiature e crepe della pietra
        a = R.uniform(0, 6.28); z = R.uniform(.44, .72); P = []
        for i in range(4): P.append((a+.030*i*R.uniform(.4, 1.4), z-.036*i)); 
        tube(mb, [((sh_a_vat_r(z)+.001)*math.cos(a), (sh_a_vat_r(z)+.001)*math.sin(a), z) for a, z in P], .0034, .001, '#5A5254', 4, S_PAINT[1], 2)
    n, zp = 34, .868; sp = lambda x, y: .010*n3((x*7, y*7, 0), 1.6, sd)+.005*min(1, (math.hypot(x, y)/.22)**2)*math.sin(26*math.hypot(x-.05, y+.04)-2*math.atan2(y, x))  # polpa: vortici bassi, chiazze d'acqua fra le fibre
    vs, cs = [(0, 0, zp+sp(0, 0))], [1.]
    for r in (.08, .16, .24, .32, .40, .482):
        for i in range(n): a = 6.2832*i/n; x, y = r*math.cos(a), r*math.sin(a); t = 5.5*r; X_, Y_ = x*math.cos(t)-y*math.sin(t), x*math.sin(t)+y*math.cos(t); w = n3((X_*4+3, Y_*9, 0), 1.5, sd); vs.append((x, y, zp+sp(x, y))); k = min(1, max(0, .62+1.5*w)); cs.append(tuple(lerp(p, q, k)*(.82 if r > .46 else 1) for p, q in zip((.52, .53, .50), (1.16, 1.12, 1.00))))
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+q*n+i, 1+(q+1)*n+i, 1+(q+1)*n+(i+1) % n, 1+q*n+(i+1) % n) for q in range(5) for i in range(n)]; C_ = []
    with tint(mb, SH_A_PULP), sh_a_cls(mb, (0., .24)): mb.add(vs, F, [uv(PLASTER, .5+x, .5+y) for x, y, _ in vs], cs)
    for i, az in enumerate(paddles): C_.append(sh_a_paddle(mb, R, az, R.uniform(.88, 1.12), R.uniform(1.02, 1.14)))
    with sh_a_cls(mb, (0., .30)):
        for p in C_:
            for i in range(5): a = 6.2832*i/5+R.uniform(-.4, .4); soft(mb, (p.x+.070*math.cos(a), p.y+.045*math.sin(a), zp-.012), (R.uniform(.05, .08), R.uniform(.04, .06), R.uniform(.024, .036)), '#EADFC2', 2.1, .10, 8, 4, dark=.80)
        for i in range(26): r, a = .43*math.sqrt(R.random()), R.uniform(0, 6.28); w = R.uniform(.022, .060); soft(mb, (r*math.cos(a), r*math.sin(a), zp-.010), (w*1.3, w, R.uniform(.018, .034)), R.choice(('#EFE6CC', '#E2D6B6', '#F2EAD4', '#CDC09E')), 2.1, .14, 8, 4, dark=.80)
    for a, z, w in drips:
        sh_a_drip(mb, R, a, z, w)
        if z < .05:                                                                                 # la colata grossa arriva a terra e si allarga
            x, y = .64*math.cos(a), .64*math.sin(a); m = 24; vs, cs = [(x, y, .020)], [1.06]
            for q, h, c in ((.45, .017, 1.), (.85, .010, .92), (1., .001, .72)): vs += [(x+q*(.150+.022*math.sin(3*t+a)+.012*math.sin(5*t))*math.cos(t)*(1.25), y+q*(.150+.022*math.sin(3*t+a)+.012*math.sin(5*t))*.72*math.sin(t), h) for t in (6.2832*i/m for i in range(m))]; cs += [c]*m
            with tint(mb, SH_A_PULP), sh_a_cls(mb, (0., .18)): mb.add(vs, [(0, 1+i, 1+(i+1) % m) for i in range(m)]+[(1+q*m+i, 1+(q+1)*m+i, 1+(q+1)*m+(i+1) % m, 1+q*m+(i+1) % m) for q in range(2) for i in range(m)], [uv(PLASTER, .4, .4)]*len(vs), cs); [soft(mb, (x+R.uniform(-.13, .13), y+R.uniform(-.07, .05), .006), (R.uniform(.03, .06), R.uniform(.02, .045), .022), '#E6DCC0', 2.1, .12, 8, 4, dark=.8) for _ in range(6)]
    mb.M = o; return mb
# ---------- cavalletto dei fogli bagnati
def p_sh_mould_rack(R, w=.94, H=1.62):
    """Cavalletto inclinato: due fianchi a compasso su piedi a slitta, tre pertiche con i fogli bagnati legati a coppie, telai in basso."""
    mb = MB(); X = w/2; yf, yt, yb = -.36, .13, .25; Y = lambda z: lerp(yf, yt, (z-.10)/(H-.10)); wd = SH_A_OAK
    for s_ in (-1, 1):
        x = s_*X; box(mb, R, (x, -.055, .050), (.105, .90, .100), wd[0], 1, bev=.016); [box(mb, R, (x, y, .108), (.092, l, .030), wd[1], 1, bev=.010) for y, l in ((-.365, .20), (.24, .13))]; seg(mb, R, (x, yf, .10), (x, yt, H), (.052, .078), wd[1], .012); seg(mb, R, (x+s_*.004, yb, .10), (x+s_*.004, yb-.045, H-.03), (.050, .072), wd[2], .012)
        soft(mb, (x, yt+.002, H-.045), (.064, .098, .080), wd[1], 3, .02, 12, 8, W_PAINT[1]); [sh_a_bolt(mb, (x+s_*.027, y, z), (s_, 0, 0), .011) for y, z in ((yt+.005, H-.06), (Y(.17), .17), (yb-.01, .17))]
        seg(mb, R, (x, Y(.62)+.02, .62), (x, yb-.02, .62), (.034, .050), wd[0], .008); [rod(mb, (x+s_*.020, y, .62), (x+s_*.034, y, .62), .010, '#9A6A42', n=7) for y in (Y(.62), yb-.015)]
    rod(mb, (-X-.045, yt+.004, H-.095), (X+.045, yt+.004, H-.095), .021, '#8A5A36', n=10, reg=W_PAINT[1])
    seg(mb, R, (-X, yf-.070, .122), (X, yf-.070, .122), (.050, .050), wd[1], .010); seg(mb, R, (-X, .19, .118), (X, .19, .118), (.050, .050), wd[2], .010); seg(mb, R, (-X, yb-.02, .90), (X, yb-.02, .90), (.032, .066), wd[0], .010)
    for k, z in enumerate((H-.18, H-.63, H-1.08)):                                                  # pertiche davanti ai montanti, su mensoline a tacca
        y = Y(z)-.072; rod(mb, (-X-.035, y, z), (X+.035, y, z), .015, sh_a_pal(R, ('#8A5A36', '#94623A')), n=9, reg=W_PAINT[1])
        for s_ in (-1, 1): box(mb, R, (s_*X, y+.012, z-.030), (.040, .100, .032), wd[2], 1, bev=.006); box(mb, R, (s_*X, y-.030, z-.004), (.040, .016, .034), wd[2], 2, bev=.004); [sh_a_torus(mb, (s_*(X-.030+.010*q), y, z), .019, .0045, '#C9AD78', 10, 4, 'x') for q in (0, 1)]
        for q, x in enumerate((-.205, .205)):
            m = 4 if k == 2 else 3; ph = R.uniform(0, 6)
            for i in range(m-1, -1, -1):
                hh = R.uniform(.375, .405); xx = x+(R.uniform(-.022, .022) if i else 0)+(.012*i if q else -.012*i); yy = y+.006+.026*i-(.012 if i == 0 else 0); sh_a_hung(mb, R, xx, yy-.012, z-.030-.004*i, .375 if i else .385, hh+.012*i, i == 0, i < 2, ph, col=(SH_A_PAPER[(k+q) % 3] if i == 0 else SH_A_PAPER[3] if i % 2 else SH_A_PAPER[1]))
            for dx in (-.115, .115):                                                                # cappi di spago dai fori alla pertica
                tube(mb, [(x+dx, y-.013, z-.052), (x+dx+.004, y-.028, z-.030), (x+dx, y-.021, z), (x+dx-.004, y, z+.0205), (x+dx-.002, y+.019, z), (x+dx, y+.012, z-.030)], .0034, col='#A88A56', n=5, reg=PLASTER, k=2); soft(mb, (x+dx, y-.0165, z-.058), (.012, .006, .012), '#4E3A26', 2, 0, 8, 4)
    for i, (x, y, t, a, b) in enumerate(((-.05, .165, 7, .56, .40), (.06, .125, 11, .50, .36))):    # telai posati sulla base, appoggiati al traverso
        with put(mb, x, y, .143+b/2*math.cos(math.radians(t)), 0, -t): sh_a_mould(mb, R, a, b, .024)
    return mb
# ---------- torchio
def sh_a_screw(mb, x, y, z0, z1, r=.046, R1=.064, pitch=.046, col='#54525A', n=18):
    """Vite di ferro a filetto trapezio: un'elica vera, non anelli impilati."""
    P = [(0., r, .42), (.16, r, .50), (.36, R1, .95), (.70, R1, 1.20), (.90, r, .55)]; T = math.ceil((z1-z0)/pitch)+1; K = T*n; m = len(P)+1; vs, cs = [], []
    for i in range(K+1):
        a = 6.2832*i/n
        for v, rr, sh in P+[(1., r, .42)]: z = z0+pitch*(i/n-1+v); q = min(z1, max(z0, z)); vs.append((x+rr*math.cos(a), y+rr*math.sin(a), q)); cs.append(sh*(1+.10*math.sin(a+2.2)))
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(K) for j in range(m-1)]; F = [f for f in F if len({round(vs[q][2], 5) for q in f}) > 1]
    with tint(mb, col): mb.add(vs, F, [uv(IRON, tri_wave(i/n*2), .1+.8*j/(m-1)) for i in range(K+1) for j in range(m)], cs)
def sh_a_banner(mb, R, x, y, z, w=.20, h=.50):
    """Stendardo rosso corto a punta: asta d'ottone, orlo dorato e fiammella applicati sulla stoffa. z = asta."""
    f = lambda u, v, o=0.: Vector((x+w*(u-.5)*(1-.05*(1-v)), y-o-.010*math.sin(u*7+.6)*(1.1-v)-.006*math.sin((1-v)*6), z-.012-h*(1-v)*(1-.30*abs(2*u-1))))
    with sh_a_cls(mb, CLOTH_):
        sh_a_leaf(mb, f, 10, 9, .005, '#A8362A', lambda u, v: .92+.12*math.sin(u*7+1.8)-.10*(v > .95), rim=.6)
        def strip(E, col, o=.0055):
            with tint(mb, col): m = len(E); mb.add([f(*p, o) for e in E for p in e], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)], [uv(PLASTER, .4, .4)]*(2*m), [1.]*(2*m))
        n = 9; b = .055
        strip([((b, i/n), (b+.055, i/n)) for i in range(1, n+1)], '#D8A24A'); strip([((1-b-.055, i/n), (1-b, i/n)) for i in range(1, n+1)], '#D8A24A')
        lo = [(.055, .11), (.28, .075), (.5, .055), (.72, .075), (.945, .11)]; strip([((u, v+.052), (u, v)) for u, v in lo], '#D8A24A')
        def S(v0, H, c, hw, k, n=12): return [((c+k*math.sin(t*3.9)*t-q, v0+H*t), (c+k*math.sin(t*3.9)*t+q, v0+H*t)) for t, q in ((i/n, hw*math.sin(math.pi*(i/n)**.62)**1.15*(1-.35*i/n)+.002) for i in range(n+1))]
        strip(S(.34, .44, .50, .175, .13)[::-1], '#E8B650'); strip(S(.37, .24, .50, .070, .06)[::-1], '#B23A2A', .0085); strip(S(.375, .13, .50, .036, .03)[::-1], '#F0CC74', .0115)
    rod(mb, (x-w/2-.030, y, z), (x+w/2+.030, y, z), .0085, BRASS, n=8); [soft(mb, (x+s_*(w/2+.034), y, z-.014), (.026, .026, .028), BRASS, 2, 0, 9, 6) for s_ in (-1, 1)]; [sh_a_torus(mb, (x+q*w*.36, y, z), .0135, .0035, '#7E2A20', 8, 4, 'x') for q in (-1, 0, 1)]
def sh_a_spool(mb, x, y, z, col, s=1.):
    """Rocchetto di filo con i giri in rilievo."""
    turn(mb, [(0, 0, .6), (.026*s, 0, .7), (.027*s, .008*s, 1), (.015*s, .011*s, .6)], '#B98A56', (x, y, z), W_PAINT[1], 12); turn(mb, [(.016*s, .010*s, .6)]+[(.021*s+(.0022*s if i % 2 else 0), (.012+.0042*i)*s, 1.08 if i % 2 else .74) for i in range(9)]+[(.015*s, .049*s, .6)], col, (x, y, z), PLASTER, 12); turn(mb, [(.015*s, .049*s, .6), (.027*s, .051*s, .8), (.026*s, .060*s, 1.05), (.006*s, .060*s, 1), (0, .052*s, .3)], '#B98A56', (x, y, z), W_PAINT[1], 12)
def p_sh_screw_press(R):
    """Torchio dei cartai: tavolo di travi su piedi, due montanti passanti con traverse imbullonate, vite di ferro filettata con testa e
    barra di manovra, risme fra i feltri sotto il piatto, ripiano basso con altra carta, vassoi di lato, stendardo rosso."""
    mb = MB(); T = .84; D = .40; X = .50; IR = '#54525A'; wd = SH_A_OAK
    for sx in (-1, 1):                                                                              # base: piedi a slitta, gambe, fianchi
        box(mb, R, (sx*.50, 0, .045), (.150, .92, .090), wd[2], 1, bev=.018); [box(mb, R, (sx*.50, sy*.40, .100), (.135, .15, .030), wd[0], 1, bev=.010) for sy in (-1, 1)]
        for sy in (-1, 1): sh_a_beam(mb, R, (sx*.50, sy*.30, .39), (.125, .125, .62), 2, wd[(sx+sy) % 3], nicks=3 if sy < 0 else 0); [sh_a_bolt(mb, (sx*.565, sy*.30, z), (sx, 0, 0), .016) for z in (.18, .62)]
        box(mb, R, (sx*.50, 0, .23), (.070, .50, .110), wd[1], 1, bev=.012); box(mb, R, (sx*.50, 0, .61), (.080, .50, .130), wd[0], 1, bev=.012); seg(mb, R, (sx*.50, -.22, .30), (sx*.50, .22, .55), (.045, .060), wd[2], .010)
    sh_a_beam(mb, R, (0, -.31, .605), (.88, .070, .150), 0, wd[2], nicks=4); sh_a_beam(mb, R, (0, -.31, .175), (.88, .060, .110), 0, wd[1], nicks=4); [box(mb, R, (0, .31, z), (.88, .06, .12), wd[0], 0, bev=.012) for z in (.175, .61)]
    for i in range(4): box(mb, R, (0, -.225+.15*i, .240), (.96, .143, .030), wd[i % 3], 0, bev=.006)
    sh_a_ream(mb, R, (-.03, -.05, .256), .50, .34, .17, 4, 0, .017); sh_a_ream(mb, R, (.02, -.06, .428), .44, .31, .035, -11, 0, .014)
    for i, y in enumerate((-.262, -.090, .090, .262)): box(mb, R, (0, y, T-.030), (1.22, .168, .055), wd[(i+1) % 4], 0, bev=.008)                # piano
    sh_a_beam(mb, R, (0, -D, T-.065), (1.30, .110, .150), 0, wd[1], .018, 7); box(mb, R, (0, D, T-.065), (1.30, .110, .150), wd[0], 0, bev=.018); [box(mb, R, (sx*.60, 0, T-.070), (.090, .69, .130), wd[2], 1, bev=.012) for sx in (-1, 1)]
    for sx in (-1, 1): [sh_a_bolt(mb, (sx*.565, sy*(D+.055), T-.065), (0, sy, 0), .026) for sy in (-1, 1)]
    for sx in (-1, 1):                                                                              # vassoi laterali, su mensole
        c = sx*.80; box(mb, R, (c, .05, T-.105), (.30, .60, .028), wd[0], 1, bev=.006); [box(mb, R, (c, .05+sy*.30, T-.070), (.32, .030, .115), wd[1], 0, bev=.008) for sy in (-1, 1)]; box(mb, R, (sx*.955, .05, T-.070), (.030, .62, .115), wd[3], 1, bev=.008); [seg(mb, R, (sx*.57, .05+sy*.20, T-.36), (sx*.88, .05+sy*.20, T-.125), (.042, .055), wd[2], .010) for sy in (-1, 1)]; sh_a_bolt(mb, (sx*.90, -.265, T-.07), (0, -1, 0), .011)
    for sx in (-1, 1):                                                                              # montanti passanti col piede tenuto da staffe
        sh_a_beam(mb, R, (sx*X, 0, (T+1.80)/2), (.125, .200, 1.80-T), 2, wd[1 if sx < 0 else 0], .016, 5); box(mb, R, (sx*X, 0, T+.022), (.160, .240, .044), wd[2], 1, bev=.010); box(mb, R, (sx*X, -.103, T+.10), (.050, .010, .13), IR, 2, bev=.003); [sh_a_bolt(mb, (sx*X, -.108, T+z), (0, -1, 0), .010) for z in (.065, .135)]
        z = 1.40; rod(mb, (sx*.56, 0, z), (sx*.635, 0, z), .017, IR, n=9, reg=IRON); turn_o = mb.M.copy(); mb.M = turn_o @ Matrix.Translation((sx*.628, 0, z)) @ Matrix.Rotation(sx*math.pi/2, 4, 'Y'); turn(mb, [(.017, 0, .6), (.034, .004, .8), (.042, .018, 1), (.036, .034, 1.1), (.012, .042, 1.1), (0, .042, 1.1)], IR, reg=IRON, n=14); mb.M = turn_o
    for sy in (-1, 1): sh_a_beam(mb, R, (0, sy*.135, 1.80), (1.30, .090, .185), 0, wd[1 if sy < 0 else 2], .018, 6 if sy < 0 else 0); [sh_a_bolt(mb, (sx*X, sy*.18, 1.80), (0, sy, 0), .026) for sx in (-1, 1)]                  # cappello doppio che stringe i montanti
    box(mb, R, (0, 0, 1.80), (.872, .180, .170), wd[2], 0, bev=.010); [box(mb, R, (sx*.606, 0, 1.80), (.080, .180, .168), wd[2], 1, bev=.006) for sx in (-1, 1)]; box(mb, R, (0, 0, 1.903), (1.24, .33, .026), wd[0], 0, bev=.008)
    for sx in (-1, 1): box(mb, R, (sx*.655, 0, 1.80), (.012, .31, .10), IR, 1, bev=.004); [sh_a_bolt(mb, (sx*.661, y, 1.80), (sx, 0, 0), .017) for y in (-.10, .10)]; [sh_a_bolt(mb, (sx*x, -.10, 1.915), (0, 0, 1), .014) for x in (.38, .50)]
    sh_a_beam(mb, R, (0, 0, 1.40), (.872, .170, .150), 0, wd[1], .014, 7)                         # traversa di guida, incastrata fra i montanti
    for sx in (-1, 1): box(mb, R, (sx*.375, 0, 1.482), (.10, .11, .012), IR, 0, bev=.003); sh_a_bolt(mb, (sx*.36, -.01, 1.487), (0, 0, 1), .014)
    top = sh_a_ream(mb, R, (-.195, -.045, T-.002), .37, .40, .27, 3, 5, .0185, a=6, b=5); sh_a_ream(mb, R, (.190, -.070, T-.002), .37, .39, .262, -3, 4, .0185, a=6, b=5); top = max(top, T+.275)
    box(mb, R, (0, -.02, top+.018), (.46, .30, .030), '#8A5E3C', 0, bev=.008)
    zt = 2.12; zf = top+.033
    for z, k in ((1.916, 1.), (1.476, 1.)): turn(mb, [(.064, 0, .5), (.108*k, 0, .7), (.112*k, .012, 1), (.108*k, .022, 1.05), (.084*k, .028, .8), (.082*k, .046, 1.05), (.070*k, .052, .9)], IR, (0, 0, z), IRON, 18)            # boccole
    turn(mb, [(0, 0, .4), (.092, 0, .55), (.098, .010, .9), (.096, .024, 1.05), (.074, .032, .85), (.072, .052, 1), (.058, .058, .9)], IR, (0, 0, zf), IRON, 20); sh_a_screw(mb, 0, 0, zf+.050, 1.335); sh_a_screw(mb, 0, 0, 1.470, 1.715); sh_a_screw(mb, 0, 0, 1.915, zt-.01)
    box(mb, R, (0, 0, zt+.058), (.128, .128, .140), IR, 2, bev=.022); turn(mb, [(.058, 0, .8), (.060, .012, 1), (.040, .022, 1.1), (0, .024, 1.1)], IR, (0, 0, zt+.124), IRON, 14); rod(mb, (-.52, 0, zt+.062), (.52, 0, zt+.062), .0215, '#6A4A38', n=12, reg=W_PAINT[1])
    for sx in (-1, 1):
        o = mb.M.copy(); mb.M = o @ Matrix.Translation((sx*.50, 0, zt+.062)) @ Matrix.Rotation(sx*math.pi/2, 4, 'Y'); turn(mb, [(.022, -.030, .6), (.030, -.028, 1), (.030, -.016, .8), (.024, -.012, .6), (.040, .004, .9), (.045, .022, 1.1), (.036, .042, 1.1), (.014, .054, 1.1), (0, .055, 1)], IR, reg=IRON, n=14); turn(mb, [(.0225, -.418, .6), (.030, -.414, 1), (.030, -.400, .9), (.0225, -.396, .6)], IR, reg=IRON, n=14); mb.M = o
    tube(mb, [(.655, -.10, 1.775), (.735, -.10, 1.775), (.765, -.10, 1.745), (.750, -.10, 1.712)], .0085, col=IRONC, n=7, reg=IRON, k=3); tube(mb, [(.662, -.10, 1.660), (.70, -.10, 1.695), (.752, -.10, 1.716), (.80, -.10, 1.695), (.842, -.10, 1.660)], .0042, col='#A88A56', n=5, reg=PLASTER, k=3); sh_a_banner(mb, R, .752, -.10, 1.655, .20, .52)
    z = T-.090                                                                                      # arnesi nei vassoi e sul bordo del tavolo
    sh_a_ream(mb, R, (.80, .13, z), .23, .30, .10, 5, 0, .015); sh_a_spool(mb, .74, -.16, z, '#A8362A', 1.25); sh_a_spool(mb, .82, -.12, z, '#2E3E6E', 1.1); sh_a_spool(mb, .88, -.19, z, '#C49A4A', 1.)
    for i, (x, y, a, c) in enumerate(((-.84, -.04, 72, '#5E3E28'), (-.77, -.02, 96, '#A8623E'), (-.71, .03, 84, '#7E5638'))):
        with put(mb, x, y, z+.014, a): turn_o = mb.M.copy(); mb.M = turn_o @ Matrix.Rotation(math.pi/2, 4, 'Y'); turn(mb, [(0, -.12, .7), (.010, -.119, .8), (.013, -.08, 1), (.010, -.03, .9), (.0125, 0, 1), (.008, .004, .7)], c, reg=W_PAINT[1], n=8); mb.M = turn_o; seg(mb, R, (0, 0, 0), (.13, 0, 0), (.018 if i != 1 else .007, .004), STEEL, .0015)
    for i in range(4): sh_a_torus(mb, (-.80, .25, z+.008+.011*i), .070-.004*(i % 2), .0075, '#B89A62', 16, 5)
    tube(mb, [(-.73, .25, z+.012), (-.71, .16, z+.008), (-.76, .11, z+.008), (-.82, .13, z+.008)], .0065, col='#B89A62', n=5, reg=PLASTER, k=3); soft(mb, (-.86, .10, z), (.10, .13, .045), '#8E8478', 2.3, .16, 12, 6)
    with put(mb, -.18, -.375, T+.013, 8): seg(mb, R, (-.09, 0, 0), (.09, 0, 0), (.022, .006), '#EADFC4', .003)                                       # stecca d'osso e un filo rosso
    tube(mb, [(.20, -.36, T+.013), (.26, -.39, T+.013), (.32, -.36, T+.013), (.37, -.38, T+.013)], .0022, col='#A8362A', n=4, reg=PLASTER, k=3); sh_a_spool(mb, .41, -.375, T+.010, '#A8362A', 1.)
    return mb
# ---------- pile a terra
def p_sh_sheet_piles(R, n=4):
    """Pile di fogli e feltri a terra su tavole: alte e basse, una legata con lo spago, feltri che sporgono, fogli scivolati intorno. n = 1..6."""
    mb = MB(); K = ((0, 0, .46, .34, .34, 7, 4), (.55, -.10, .42, .32, .20, -14, 0), (-.50, -.16, .38, .30, .12, 22, 3), (.18, -.46, .34, .25, .07, -28, 0), (-.95, .06, .42, .32, .26, -5, 5), (1.05, .04, .38, .30, .30, 10, 0))[:max(1, min(6, n))]
    for i, (x, y, w, d, h, rz, fe) in enumerate(K):
        with put(mb, x, y, 0, rz):
            if i != 3: [box(mb, R, (sx*w*.34, 0, .017), (.055, d+.06, .034), sh_a_pal(R, SH_A_OAK), 1, bev=.006) for sx in (-1, 1)]; [box(mb, R, (0, -d/2+d*(q+.5)/3, .043), (w+.07, d/3-.006+.012, .018), sh_a_pal(R, SH_A_OAK), 0, bev=.004) for q in range(3)]; z = .052
            else: z = .003
            t = sh_a_ream(mb, R, (0, 0, z), w, d, h, 0, fe, .0165)
            if i in (1, 4):                                                                         # spago in croce col fiocco
                a, b = w/2+.020, d/2+.020; c = '#A88A56'; m = t+.004
                for P in ([(-a, 0), (a, 0)], [(0, -b), (0, b)]): (x0, y0), (x1, y1) = P; tube(mb, [(x0, y0, z), (x0, y0, m-.03), (x0*.93, y0*.93, m), (0, 0, m+.002), (x1*.93, y1*.93, m), (x1, y1, m-.03), (x1, y1, z)], .0036, col=c, n=5, reg=PLASTER, k=3)
                soft(mb, (0, 0, m-.002), (.022, .022, .016), c, 2, .05, 8, 5); [tube(mb, [(0, 0, m+.006), (s_*.035, .022, m+.020), (s_*.060, .004, m+.012), (s_*.034, -.014, m+.004), (0, 0, m+.006)], .0030, col=c, n=5, reg=PLASTER, k=3) for s_ in (-1, 1)]; [tube(mb, [(0, 0, m+.006), (s_*.02, -.04, m+.004), (s_*.035, -.075, m+.003)], .0030, col=c, n=5, reg=PLASTER, k=2) for s_ in (-1, 1)]
            if i == 0:                                                                              # feltro ripiegato in cima, che pende da un lato
                yf = -d/2-.040; f = lambda u, v: Vector((.05+.30*(u-.5), yf+.30*(v-.36)/.64, t+.014+.004*math.sin(u*9)) if v > .36 else (.05+.30*(u-.5), yf-.010*math.sin(math.pi*v/.36)-.006*math.sin(u*9), t+.010-.17*(1-v/.36)+.004*math.sin(u*9))); sh_a_leaf(mb, f, 8, 11, .008, '#A39A8A', lambda u, v: .9+.1*math.sin(u*9+1))
    X0, X1 = min(q[0] for q in K)-.30, max(q[0] for q in K)+.32; E_ = [(9, 9)]
    for i in range(3+2*len(K)): x, y = max(((R.uniform(X0, X1), R.uniform(-.66, -.26)) for _ in range(14)), key=lambda p: min(math.hypot(p[0]-q[0], p[1]-q[1])-q[2]*.5 for q in K)-.40*max([0]+[1/(1+40*((p[0]-e[0])**2+(p[1]-e[1])**2)) for e in E_])); E_.append((x, y)); sh_a_floor_leaf(mb, R, x, y, R.uniform(.15, .21), R.uniform(.20, .28), R.uniform(0, 360), z=.002+.0045*i)
    return mb
# ---------- canaletta
def p_sh_vat_drain(R, L=2.4, puddle=True):
    """Canaletta di pietra davanti ai tini (tini verso +Y, cordolo a y = 0): conci bassi, acqua torbida con filamenti di polpa, griglia di ferro
    sullo scarico a destra; davanti pozzanghera lucida e fogli bagnati. Alta 4 cm: si scavalca."""
    mb = MB(); w = .17; h = .042
    for y, k in ((w/2+.055, 9), (-w/2-.055, 8)):
        X = [-L/2]+sorted(-L/2+L*(i+R.uniform(-.18, .18))/k for i in range(1, k))+[L/2]
        for a, b in zip(X, X[1:]): c = sh_a_pal(R, SH_A_STONE); box(mb, R, ((a+b)/2, y+R.uniform(-.004, .004), h/2-.004), (b-a-.007, .112, h+R.uniform(-.006, .006)), c, 0, bev=.013)
    [box(mb, R, (s_*(L/2-.045), 0, h/2-.006), (.085, w-.006, h-.004), SH_A_STONE[1], 1, bev=.012) for s_ in (-1, 1)]
    def pool(f, nx, ny, a, b, thr, c0, c1, sd):
        with tint(mb, c0), sh_a_cls(mb, (0., .10)):
            q0, q1 = hx(c0), hx(c1); sheet(mb, f, nx, ny, PLASTER, lambda u, v: (lambda k: tuple(lerp(1, p/q, k) for p, q in zip(q1, q0)))(min(1, max(0, thr+1.6*n3((u*a, v*b+.8*math.sin(u*a*1.3), 0), 1.5, sd)))), lambda u, v: (.3+.2*u, .3+.2*v))
    pool(lambda u, v: Vector((lerp(-L/2+.08, L/2-.08, u), lerp(-w/2-.004, w/2+.004, v), .016+.0015*math.sin(u*40+v*3))), 44, 6, 9, 1.4, .20, '#6E6C68', '#E6DEC6', 2)
    gx = L/2-.27                                                                                    # griglia dello scarico
    with tint(mb, '#1E1A1C'): quad(mb, [(gx-.13, -w/2, .0185), (gx+.13, -w/2, .0185), (gx+.13, w/2, .0185), (gx-.13, w/2, .0185)], PLASTER, 1.)
    [box(mb, R, (gx+s_*.13, 0, .030), (.020, w-.004, .018), '#54525A', 1, bev=.004) for s_ in (-1, 1)]; [box(mb, R, (gx-.13+.26*(i+.5)/7, 0, .030), (.014, w-.004, .013), '#54525A', 1, bev=.003) for i in range(7)]; box(mb, R, (gx, 0, .0225), (.26, .016, .010), '#54525A', 0, bev=.002)
    if puddle:
        n = 48; cx, cy, a, b = -.28, -.50, .74, .31; rr = lambda t: 1-.10*math.cos(2*t)+.07*math.sin(3*t+2)+.045*math.sin(5*t)+.02*math.sin(8*t+1)
        vs, cs = [(cx, cy, .0052)], [1.]; G = []; c0, c1 = hx('#5E5C60'), hx('#D8CFB6')
        for q, z in ((.12, .0052), (.25, .0052), (.38, .0051), (.50, .0050), (.62, .0049), (.74, .0048), (.85, .0045), (.94, .0040), (1., .0006)):
            for i in range(n): t = 6.2832*i/n; x, y = cx+a*q*rr(t)*math.cos(t), max(-9, min(-w/2-.106, cy+b*q*rr(t)*math.sin(t))); k = min(1, max(0, -.02+1.3*n3((x*4+1.5*math.sin(y*9), y*7, 0), 1.3, 5))); d = .70 if q == 1 else 1; vs.append((x, y, z)); cs.append(tuple(lerp(1, p/r, k)*d for p, r in zip(c1, c0)))
        with tint(mb, '#5E5C60'), sh_a_cls(mb, (0., .06)): mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+q*n+i, 1+(q+1)*n+i, 1+(q+1)*n+(i+1) % n, 1+q*n+(i+1) % n) for q in range(8) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)
        with sh_a_cls(mb, (0., .26)): [soft(mb, (cx+R.uniform(-.55, .55), cy+R.uniform(-.17, .20), .003), (R.uniform(.03, .08), R.uniform(.02, .05), R.uniform(.010, .020)), R.choice(('#F2EAD4', '#E2D8BC')), 2.1, .16, 9, 4, dark=.8) for _ in range(13)]
        for x, y, r in ((.62, -.30, .10), (.74, -.60, .06), (-1.12, -.42, .08), (.36, -.86, .05)): soft(mb, (x, y, -.004), (r*2, r*1.3, .009), '#5E5C60', 2, .14, 16, 6, dark=.9)
    P = ((-.62, -.44, 24, 1), (-.20, -.60, -38, 1), (.12, -.38, 70, 1), (.46, -.62, 12, .8), (.86, -.42, -22, .5), (-1.02, -.68, 48, .4), (-.52, -.88, -8, .5), (.18, -.94, 33, .2), (.78, -.86, 80, .1), (-.02, -.72, 105, .8))
    for i, (x, y, rz, wt) in enumerate(P): sh_a_floor_leaf(mb, R, x, y, R.uniform(.17, .22), R.uniform(.23, .29), rz, wt, (.0062 if wt > .7 else .0025)+.0004*i)
    for x, rz in ((-.30, 12), (-.78, -20)):                                                        # un foglio floscio a cavallo del cordolo
        with put(mb, x, -w/2-.055, 0, rz), sh_a_cls(mb, (0., .30)): sh_a_leaf(mb, lambda u, v: Vector((.17*(u-.5)+.01*math.sin(v*6), .23*(v-.5), max(.021, h+.009-max(0, abs(.23*(v-.5))-.055)*1.05)+.0025*math.sin(u*8+v*5))), 6, 10, .003, '#C9BC9C', lambda u, v: .92+.08*math.sin(u*7+v*6), (0, 0, 1))
    for _ in range(16): x, y = R.uniform(-L/2, L/2), R.uniform(-1.0, -.24); c = R.choice(('#DCCBA6', '#C9A878', '#B98A5A')); r = R.uniform(.018, .042); a = R.uniform(0, 6); m = 6; V = [(x+r*R.uniform(.6, 1.2)*math.cos(a+6.2832*i/m), y+r*R.uniform(.6, 1.2)*math.sin(a+6.2832*i/m), .0105+R.uniform(0, .006)) for i in range(m)]; tint_o = tint(mb, c); tint_o.__enter__(); mb.add(V+[(p, q, z-.0025) for p, q, z in V], [tuple(range(m)), tuple(range(m, 2*m))[::-1]]+[(m+i, m+(i+1) % m, (i+1) % m, i) for i in range(m)], [uv(PLASTER, .4, .4)]*(2*m), [1.]*m+[.6]*m, smooth=False); tint_o.__exit__(None, None, None)
    return mb
# ---------- mensola degli attrezzi
def sh_a_apron(mb, R, x, y, z, w, h, col, tie='#C9AD78'):
    """Grembiule appeso al piolo per il laccio del collo: pettorina raccolta, vita, gonna a pieghe, macchie d'acqua, lacci che pendono. z = piolo."""
    p = R.uniform(0, 6); zt = z-.13
    W = lambda d: w*(lerp(.34, .42, d/.30) if d < .30 else lerp(.42, .80, min(1, (d-.30)/.10)) if d < .40 else lerp(.80, 1., (d-.40)/.60))
    def f(u, v): d = 1-v; k = W(d); a = .010+.026*d; g = math.sin(u*15.5+p+.6*math.sin(d*4)); return Vector((x+k*(u-.5)+.010*math.sin(d*5+p)*d, y-.030-a*(1+g)-.010*math.sin(math.pi*u), zt-h*d-.012*math.sin(u*15.5+p)*(d > .99)-.018*math.sin(math.pi*u)*(d < .01)))
    cs = lambda u, v: (.86-.16*math.sin(u*15.5+p+.6*math.sin((1-v)*4)+math.pi))*(1-.16*max(0, math.tanh(5*n3((u*1.6+p, (1-v)*2.4, 1), 1.5))))
    with sh_a_cls(mb, CLOTH_): sh_a_leaf(mb, f, 26, 11, .005, col, cs, (0, -1, 0))
    a, b = f(.06, 1), f(.94, 1); tube(mb, [a+Vector((0, 0, -.01)), (x-.030, y-.030, z-.05), (x-.014, y-.020, z+.004), (x, y-.020, z+.018), (x+.014, y-.020, z+.004), (x+.030, y-.030, z-.05), b+Vector((0, 0, -.01))], .0050, col=tie, n=5, reg=PLASTER, k=3)
    for u, s_ in ((0, -1), (1, 1)): q = f(u, .62); tube(mb, [q, q+Vector((s_*.018, -.006, -.05)), q+Vector((s_*.010, -.010, -.15)), q+Vector((s_*.022, -.006, -.23))], .0042, col=tie, n=5, reg=PLASTER, k=3)
def sh_a_ladle(mb, x, y, z, L=.36, r=.050, col=COPPER, holes=False):
    """Mestolo appeso per il ricciolo: coppa verso la stanza, manico battuto. z = piolo; holes = schiumarola."""
    tube(mb, [(x, y-.004, z-.016), (x, y-.020, z+.004), (x, y-.010, z+.013), (x, y+.004, z+.002), (x, y+.002, z-.040), (x, y, z-L*.6), (x, y-.004, z-L)], .0052, .0062, col, 7, IRON, 3)
    with put(mb, x, y-.004, z-L-r*.86, 0, 78): turn(mb, [(0, -r*(.62 if not holes else .22), .7), (r*.55, -r*(.50 if not holes else .18), .85), (r*.90, -r*.20, 1), (r, 0, 1.1), (r*1.04, .003, 1.2), (r*.94, .003, 1), (r*.84, -r*.18, .62), (r*.50, -r*(.44 if not holes else .13), .50), (0, -r*(.55 if not holes else .16), .46)], col, reg=IRON, n=18)
    if holes: [soft(mb, (x+r*q*math.cos(a), y-.0065-r*0, z-L-r*.86+r*q*math.sin(a)-.003), (.008, .006, .008), '#2A2220', 2, 0, 6, 4) for q, n in ((.30, 5), (.62, 9)) for a in (6.2832*i/n for i in range(n))]
def sh_a_sieve(mb, R, x, y, z, r=.13, d=.060, col='#A87444'):
    """Setaccio tondo appeso: cerchio di legno curvato con la giunta cucita, orlo doppio, rete di crine. Centro (x, z), faccia verso -Y."""
    with put(mb, x, y, z, 0, 90):
        turn(mb, [(r, 0, .7), (r+.007, 0, .85), (r+.007, d*.62, 1), (r+.012, d*.64, .8), (r+.012, d, 1.05), (r, d, 1.1), (r, d*.5, .62), (r, 0, .5)], col, reg=W_PAINT[1], n=28); turn(mb, [(r, .010, .85), (0, .010, .95)], '#C9B68A', reg=PLASTER, n=28); turn(mb, [(0, .006, .6), (r, .006, .6)], '#A8966C', reg=PLASTER, n=28)
        for i in range(-4, 5): q = i*r/4.7; L = math.sqrt(r*r-q*q); rod(mb, (q, -L, .0125), (q, L, .0125), .0014, '#7E6A48', n=4); rod(mb, (-L, q, .0145), (L, q, .0145), .0014, '#7E6A48', n=4)
    box(mb, R, (x+.02, y-d*.32, z-r-.0085), (.06, d*.5, .005), '#7E5638', 0, bev=.002)
def sh_a_jar(mb, x, y, z, col, h, r, neck, plug=None):
    """Vaso smaltato con meno giri del tornio (da scaffale)."""
    with put(mb, x, y, z, s=1.5): jar(mb, 0, 0, 0, col, h/1.5, r/1.5, neck, plug)
def p_sh_wall_tools(R, w=1.70):
    """Mensola doppia con gli attrezzi del cartaio, da parete (muro y = 0, z = 0 in alto): vasi e registri, mestoli e setacci, sotto la pioliera
    con grembiuli, strofinaccio azzurro, telaietti, setaccio, schiumarola."""
    mb = MB(); D = .25; Z1, Z2, ZP = -.34, -.76, -.93; X = w/2; wd = SH_A_OAK
    for z in (Z1, Z2):
        box(mb, R, (0, -D/2-.002, z-.018), (w, D, .036), wd[1] if z == Z1 else wd[0], 0, bev=.009); box(mb, R, (0, -.014, z-.075), (w-.10, .026, .080), wd[2], 0, bev=.006); box(mb, R, (0, -.010, z+.030), (w-.02, .018, .060), wd[2], 0, bev=.005)
        for x in (-X+.16, 0, X-.16): curve_seg(mb, R, (x, -.030, z-.205), (x, -.060, z-.075), (x, -D+.035, z-.045), (.036, .034), wd[3], 5); box(mb, R, (x, -.018, z-.130), (.046, .034, .190), wd[2], 2, bev=.007); sh_a_bolt(mb, (x, -.035, z-.185), (0, -1, 0), .008)
    z = Z1                                                                                          # sopra: vasi di colla, registri, torretta di ciotole
    for x, h, r, c, pl in ((-.74, .15, .058, '#8A5A3E', '#C9A06A'), (-.60, .21, .066, '#6E5A50', '#B98A5A'), (-.46, .13, .055, '#A8684A', None), (.70, .19, .066, '#7A5E4C', '#C9A06A')): sh_a_jar(mb, x, -.135, z, c, h, r, .62, pl)
    for i, (c, h, t) in enumerate((('#7E3A2C', .22, .040), ('#5E4634', .24, .050), ('#2E3E6E', .21, .034), ('#8A6A44', .23, .044), ('#6E3428', .20, .036))): x = -.28+.050*i; box(mb, R, (x, -.125, z+h/2+.002), (t, .165, h), c, 2, bev=.006); [box(mb, R, (x, -.2085, z+h*q), (t+.003, .006, .008), '#C99A3E' if i % 2 else wd[2], 0, bev=.002) for q in (.18, .82)]; box(mb, R, (x, -.120, z+h+.0005), (t-.012, .150, .006), '#E2D4B4', 1, bev=.001)
    with put(mb, .055, -.125, z+.098, 0, 0, 0): seg(mb, R, (-.055, 0, -.090), (.018, 0, .115), (.160, .038), '#8A5636', .006)
    for i in range(4): turn(mb, [(0, 0, .5), (.040, 0, .7), (.074, .036, .95), (.080, .046, 1.1), (.074, .046, .8), (.040, .012, .5), (0, .010, .5)], ('#B08A5C', '#9A6E44', '#A87E50', '#C09A68')[i], (.26, -.13, z+.020*i), W_PAINT[1], 18)
    bottle(mb, .43, -.12, z, '#2E3E6E', .20, .038); bottle(mb, .53, -.15, z, '#5E6E5A', .16, .034)
    z = Z2                                                                                          # sotto: setaccio in piedi, telaietti, colla, mestoli in un vaso, pennelli
    sh_a_sieve(mb, R, -.66, -.055, z+.150, .135, .060); sh_a_sieve(mb, R, -.47, -.105, z+.104, .090, .050, '#8E5E38')
    for i, (x, y, t, a, b) in enumerate(((-.17, -.075, 12, .34, .25), (-.11, -.125, 14, .28, .20))):
        with put(mb, x, y, z+.012+b/2*math.cos(math.radians(t)), 0, -t): sh_a_mould(mb, R, a, b, .020, None, 8)
    sh_a_jar(mb, .19, -.12, z, '#8E7A66', .16, .070, .80)
    for i, (dx, dy, h, c) in enumerate(((-.030, 0, .33, '#A8794A'), (.020, .012, .36, '#8A5A36'), (.034, -.014, .30, '#B98A56'), (0, -.026, .27, '#7E5638'))):
        p, q = Vector((.19+dx*.4, -.12+dy*.4, z+.055)), Vector((.19+dx*2.3, -.12+dy*1.6, z+h)); rod(mb, p, q, .0065, c, n=7, reg=W_PAINT[1])
        if i % 2: soft(mb, (q.x, q.y, q.z-.010), (.042, .016, .066), c, 2.4, 0, 10, 7, W_PAINT[1])
        else: turn(mb, [(.0085, -.020, .8), (.0095, .008, 1), (.0085, .010, .7)], BRASS, tuple(q), PLASTER, 8); soft(mb, (q.x, q.y, q.z+.004), (.022, .022, .062), '#E2D4B4', 2.6, .06, 9, 6, dark=.7)
    sh_a_ream(mb, R, (.46, -.125, z), .25, .17, .075, 3, 3, .014, a=5, b=3); soft(mb, (.46, -.12, z+.076), (.10, .075, .052), '#8E857C', 3, .06, 12, 7); jar(mb, .72, -.13, z, '#A8623E', .13, .060, .85, None); sh_a_spool(mb, .635, -.17, z, '#A8362A', 1.05)
    box(mb, R, (0, -.016, ZP), (w-.06, .030, .085), wd[1], 0, bev=.009); P = [-.75+.25*i for i in range(7)]                                              # pioliera
    for x in P: turn_o = mb.M.copy(); mb.M = turn_o @ Matrix.Translation((x, -.028, ZP)) @ Matrix.Rotation(math.radians(74), 4, 'X'); turn(mb, [(.017, 0, .6), (.017, .006, .8), (.010, .010, .8), (.0095, .058, .95), (.015, .068, 1.05), (.013, .080, 1.1), (0, .083, 1.1)], '#9A6A42', reg=W_PAINT[1], n=10); mb.M = turn_o
    z = ZP+.016; y = -.046
    sh_a_ladle(mb, P[0]+.0, y-.008, z+.006, .33, .052); sh_a_apron(mb, R, P[1]+.01, y, z, .32, .62, '#D8C29C'); sh_a_apron(mb, R, P[2]+.055, y-.012, z, .30, .56, '#C9AE86')
    with sh_a_cls(mb, CLOTH_): x = P[3]+.055; f = lambda u, v: (lambda d: Vector((x-.055+.030*0+lerp(.05, .19, min(1, d*1.8)**.7)*(u-.5)+.02*d, y-.036-(.010+.016*d)*(1+math.sin(u*13+1)), z+.012-.44*d*(1-.18*u)-.03*abs(u-.5)*(d < .01))))(1-v); sh_a_leaf(mb, f, 16, 9, .005, '#8A949C', lambda u, v: .88+.14*math.sin(u*13+1), (0, -1, 0), rim=.6)
    x = P[4]+.015; tube(mb, [(x-.10, y-.012, z-.115), (x-.016, y-.024, z+.002), (x-.015, y-.024, z+.012), (x-.014, y-.024, z+.002), (x+.10, y-.012, z-.115)], .0034, col='#A88A56', n=5, reg=PLASTER, k=1)
    with put(mb, x, y-.004, z-.225): sh_a_mould(mb, R, .25, .20, .018, None, 8)
    with put(mb, x+.020, y+.016, z-.300, 0, 0, 0): sh_a_mould(mb, R, .20, .17, .014, '#6E4A30', 6)
    x = P[5]+.018; tube(mb, [(x-.018, y-.014, z-.075), (x-.018, y-.022, z), (x-.018, y-.022, z+.012), (x-.017, y-.022, z)], .0036, col='#A88A56', n=5, reg=PLASTER, k=1); sh_a_sieve(mb, R, x, y+.018, z-.195, .112, .055); sh_a_ladle(mb, P[6]+.03, y-.008, z+.006, .30, .056, BRASS, True)
    return mb
FURNITURE.update({f.__name__[2:]: f for f in (p_sh_pulp_vat, p_sh_mould_rack, p_sh_screw_press, p_sh_sheet_piles, p_sh_vat_drain, p_sh_wall_tools)})
