# ---------- Cedar Deep, terza serie: radura dei Sette Fuochi e crinale di guardia (concept cedar-deep-great-cedars e cedar-deep-watch-ridge)
# Radici, tronchi e corteccia sono superfici tirate lungo una curva: solchi scavati nella forma (un vertice su tre), poi muschio e licheni come manti in rilievo che seguono la stessa griglia.
RITE_BARK, RITE_LIGHT, RITE_DEEP, RITE_RAW = '#A25C3E', '#C68A62', '#643826', '#E0A468'
MOSS_ = tuple(hx(c) for c in ('#414A24', '#707F38', '#A8AA54')); LICHEN_ = tuple(hx(c) for c in ('#7E8462', '#AEB489', '#CFD2AC'))
def step01(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def mix3(a, b, t): return tuple(lerp(p, q, t) for p, q in zip(a, b))
def ramp3(c, t): return mix3(c[0], c[1], t*2) if t < .5 else mix3(c[1], c[2], min(1, t*2-1))
def spline(P_, m):
    """Curva morbida (Catmull-Rom) per i punti P_, m+1 campioni a passo circa costante."""
    P_ = [Vector(p) for p in P_]; q = 12; D = []
    for a in range(len(P_)-1):
        p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]
        D += [.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3) for u in (i/q for i in range(q))]
    D.append(P_[-1]); S = [0.]; [S.append(S[-1]+(b-a).length) for a, b in zip(D, D[1:])]; out, j = [], 0
    for i in range(m+1):
        s = S[-1]*i/m
        while j < len(D)-2 and s > S[j+1]: j += 1
        out.append(D[j].lerp(D[j+1], min(1, (s-S[j])/max(1e-6, S[j+1]-S[j]))))
    return out, S[-1]
def bark_tone(p, g, sd, c=(RITE_BARK, RITE_LIGHT, RITE_DEEP)):
    """Colore della corteccia: fondo del solco bruno caldo, costa chiara, chiazze piu' rosse o piu' ocra."""
    a, b, d = (hx(q) for q in c); w = .5+.5*n3((p.x*.35, p.y*.35, p.z*.35), 1., sd+3); f = .5+.5*n3((p.x*2.2, p.y*2.2, p.z*1.4), 1., sd)
    return tuple(q*(.86+.30*f) for q in mix3(d, mix3(a, b, .95*g*w), .04+.96*g))
def bark_grid(mb, G, C_, wrapu, lenv, caps=True, flip=False):
    """Griglia chiusa G[i][k] in un solo pezzo liscio. wrapu = quante strisce di trama attorno, lenv = metri di trama per anello."""
    m, n = len(G)-1, len(G[0]); vs = [p for g in G for p in g+g[:1]]; cs = [c for r in C_ for c in r+r[:1]]; w = n+1; us = [uv(CLEAN, tri_wave(i*lenv/2.4), tri_wave(2*wrapu*k/n)) for i in range(m+1) for k in range(w)]
    F = [(i*w+k, (i+1)*w+k, (i+1)*w+k+1, i*w+k+1) for i in range(m) for k in range(n)]
    if caps:
        for e in (0, m): vs.append(sum(G[e], Vector())/n); cs.append(C_[e][0]); us.append(us[e*w])
        F += [(k, k+1, len(vs)-2) for k in range(n)]+[(m*w+k+1, m*w+k, len(vs)-1) for k in range(n)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [f[::-1] for f in F] if flip else F, us, cs); mb.t = o
def normals(G):
    m, n = len(G)-1, len(G[0]); N = []
    for i in range(m+1):
        r = []
        for k in range(n): v = (G[min(m, i+1)][k]-G[max(0, i-1)][k]).cross(G[i][(k+1) % n]-G[i][k-1]); r.append(v.normalized() if v.length > 1e-8 else Vector((0, 0, 1)))
        N.append(r)
    return N
def on_grid(G, i, k):
    """Punto della griglia a coordinate frazionarie (anello i, spicchio k)."""
    m, n = len(G)-1, len(G[0]); i = min(m, max(0, i)); a = min(m-1, int(i)); b = math.floor(k); u, v = i-a, k-b; f = lambda r: G[r][b % n].lerp(G[r][(b+1) % n], v); return f(a).lerp(f(a+1), u)
def coat(mb, G, N, mask, su, sv, T=(.03, .06), cols=MOSS_, sd=0., fuzz=0, R=None, sag_=0.):
    """Manto in rilievo sulla griglia: dove mask(p, n, i/m) e' positiva sale di T, ai bordi affonda nella corteccia. fuzz = fili d'erba al metro quadro."""
    m, n = len(G)-1, len(G[0]); I, K = max(1, round(m*su)), max(3, round(n*sv)); V_, H_, A_ = [], [], []
    for a in range(I+1):
        for b in range(K):
            p = on_grid(G, a*m/I, b*n/K); q = on_grid(N, a*m/I, b*n/K); q = q.normalized() if q.length > 1e-5 else Vector((0, 0, 1)); h = step01(0, .34, mask(p, q, a/I)); l = .5+.5*n3((p.x*3.1, p.y*3.1, p.z*3.1), 1., sd); e = h*(1-h)*4
            V_.append(p+q*(lerp(-.05, T[0], h)+T[1]*h*l)-Vector((0, 0, sag_*e*l))); H_.append(h); g = min(1, max(0, .12+.50*h*l+.34*max(0, q.z)+.42*n3((p.x*.9, p.y*.9, p.z*.9), 1., sd+5))); A_.append(tuple(z*lerp(.60, 1, h) for z in ramp3(cols, g)))
    F = [f for a in range(I) for b in range(K) for f in ((a*K+b, (a+1)*K+b, (a+1)*K+(b+1) % K, a*K+(b+1) % K),) if sum(H_[z] for z in f) > .02]
    if not F: return
    use = sorted({z for f in F for z in f}); ix = {z: j for j, z in enumerate(use)}; o = getattr(mb, 't', None); mb.t = None; rs = S_PAINT[int(sd*10) % len(S_PAINT)]
    mb.add([V_[z] for z in use], [tuple(ix[z] for z in f) for f in F], [uv(rs, tri_wave((z//K)*.45), tri_wave((z % K)*.5)) for z in use], [A_[z] for z in use]); mb.t = o
    if not fuzz: return
    top = [f for f in F if sum(H_[z] for z in f) > 2.6 and N and (V_[f[1]]-V_[f[0]]).cross(V_[f[3]]-V_[f[0]]).normalized().z > .25]; ar = sum((V_[f[1]]-V_[f[0]]).length*(V_[f[3]]-V_[f[0]]).length for f in top)
    for _ in range(round(ar*fuzz*L3(1, .22, .03)) if top else 0): f = R.choice(top); p = V_[f[0]].lerp(V_[f[2]], R.random()).lerp(V_[f[1]], R.random()*.5); blade(mb, R, (p.x, p.y, p.z-.02), R.uniform(.03, .09), L3(.022, .05, .12), R.uniform(.3, 1.3), R.uniform(0, 6.28), R.choice((1, 2, 2)), R.uniform(.45, .75))
def low_mesh(G, ki, kk):
    """Superficie di collisione: un anello ogni ki, kk vertici attorno, teste chiuse."""
    m, n = len(G)-1, len(G[0]); I = sorted({*range(0, m, ki), m}); K = [round(n*q/kk) % n for q in range(kk)]; V_ = [tuple(G[i][k]) for i in I for k in K]; a = len(I)-1
    return ('mesh', V_, [(i*kk+k, (i+1)*kk+k, (i+1)*kk+(k+1) % kk, i*kk+(k+1) % kk) for i in range(a) for k in range(kk)]+[tuple(range(kk)), tuple(a*kk+k for k in range(kk))[::-1]])
def great_root(mb, P_, rad, n, m, sd, foot=0., tall=1.):
    """Radice monumentale lungo P_: raggio rad(t), piede allargato fino a terra per i primi foot (0-1), coste verticali che si torcono con la crescita."""
    Q, L = spline(P_, m); G, C_ = [], []; ph = n3((sd, 1, 2), 1.)*3; dig = .27 if C.lod < 2 else 0
    for i, p in enumerate(Q):
        t = i/m; d = (Q[min(m, i+1)]-Q[max(0, i-1)]).normalized(); sx = Vector((d.y, -d.x, 0)); sx = sx.normalized() if sx.length > .02 else Vector((1, 0, 0)); up = sx.cross(d); r = rad(t)*(1+.16*n3((t*L*.42, sd, 0), 1.)); gd = 1-step01(foot*.72, foot, t) if foot else 0; g_, c_ = [], []
        for k in range(n):
            a = 2*math.pi*k/n+ph+.55*n3((t*L*.16, sd, 4), 1.)*3; a += .30/n*6*n3((t*L*.6, math.cos(a), math.sin(a)+sd), 1.); ca, sa = math.cos(a), math.sin(a)
            g = (0 if k % 3 == 0 else 1); cut = .45+.55*step01(-.35, .25, n3((t*L*.55, k//3*2.7, sd), 1.)); g = 1-(1-g)*cut
            q = r*(1-dig*(1-g)+.15*n3((ca*1.3, sa*1.3, t*L*.30+sd), 1.)+.06*n3((ca*3, sa*3, t*L*.9+sd), 1.)); v = p+sx*(ca*q)+up*(sa*q*tall)
            if gd > 0 and sa < .15:                                                                # contrafforte: la pancia scende a terra e si allarga
                w = step01(.15, -.75, sa)*gd; z = lerp(v.z, min(v.z, -.35), w); v = Vector((v.x+sx.x*ca*r*.28*w*step01(0, 2.2, v.z), v.y+sx.y*ca*r*.28*w*step01(0, 2.2, v.z), z))
            if G:                                                                                  # nelle curve strette l'anello non torna mai indietro
                e = Vector((d.x, d.y, 0)).normalized() if gd > 0 and sa < .15 and Vector((d.x, d.y, 0)).length > .05 else d; b_ = (v-G[-1][k]).dot(e); v = v+e*max(0, .05-b_)
            g_.append(v); c = bark_tone(v, g if C.lod < 2 else .75+.2*n3((k*1.7, t*L*.5, sd), 1.), sd); dn = lerp(.62, 1, step01(-.1, .9, v.z)) if sa < .5 else 1.; mo = .60*step01(.1, .7, n3((v.x*.8, v.y*.8, v.z*1.3), 1., sd)+.55*step01(.75, .0, v.z)-.10); c_.append(tuple(dn*z for z in mix3(c, MOSS_[1], mo)))
        G.append(g_); C_.append(c_)
    bark_grid(mb, G, C_, max(1, round(rad(.3)*3)), L/m); return G
def rite_ferns(mb, R, pts):
    for x, y, z, s in pts: fern(mb, R, x, y, z, s, L3(7, 5, 0))
def moss_stone(mb, R, c, size, rz=0., tilt=(0., 0.), moss_=.35, col='#8A8A92'):
    """Pietra di fiume piatta e consumata: superficie liscia, luce sui bordi alti, muschio dove guarda in su."""
    n, m = L3(12, 8, 5), L3(6, 4, 3); sd = R.uniform(0, 90); r = S_PAINT[R.randrange(len(S_PAINT))]; e = R.uniform(.88, 1.10); sq = R.uniform(2.3, 3.4); M_ = Matrix.Rotation(math.radians(rz), 3, 'Z') @ Matrix.Rotation(math.radians(tilt[0]), 3, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 3, 'Y'); vs, us, cs = [], [], []; b = hx(col); o = getattr(mb, 't', None); mb.t = None
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 2*math.pi*(i % n)/n; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph))); k = sum(abs(q)**sq for q in d)**(-1/sq); p = d*k*(1+.26*n3(d, 1.3, sd)+.10*n3(d, 3., sd)); p = M_ @ Vector((p.x*size[0]/2, p.y*size[1]/2, p.z*size[2]/2)); u = (M_ @ d).z
            h = step01(.10, .55, u+1.1*n3((p.x*4+c[0], p.y*4+c[1], sd), 1.)+moss_-.35); p += Vector((0, 0, .035*h*(1+n3((p.x*9, p.y*9, sd), 1.)))) ; vs.append(Vector(c)+p); us.append(uv(r, .5+.42*d.x, .5+.42*d.y)); q = e*(.50+.55*step01(-.8, .7, u))*(.92+.30*n3(d, 2.4, sd+2)); cs.append(mix3(tuple(q*z for z in b), tuple(z*(.75+.5*max(0, u)) for z in ramp3(MOSS_, .45+.45*n3((p.x*5, p.y*5, sd), 1.))), h))
    w = n+1; mb.add(vs, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(m) for i in range(n)], us, cs); mb.t = o
GAP_A = -78.                                                                                       # direzione della pozza davanti al grande cedro (gradi, -90 = -Y)
def forest_great_roots(R):
    """Corona di radici del grande cedro dei Sette Fuochi: undici contrafforti che partono dal tronco (raggio 7 m, non incluso) e arrivano a 14-20 m, si biforcano, si tuffano e riemergono.
    Varco libero di 5 m verso -Y e un poco a destra (GAP_A), per la pozza nera a 9-13 m dal centro."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); bx, tops, NR = [], [], 11; allG = []
    for q in range(NR):
        f = q/(NR-1); a0 = GAP_A+26+f*308+(rg.uniform(-4, 4) if 0 < q < NR-1 else 0); away = 1 if q == 0 else -1 if q == NR-1 else 0; sd = rg.uniform(0, 80); big = rg.uniform(.92, 1.18); z0 = rg.uniform(4.2, 6.4); R1 = rg.uniform(14.5, 19.8); dr = away*rg.uniform(1, 4) if away else rg.uniform(-13, 13); wv = rg.uniform(4, 8); w0 = rg.uniform(0, 6.3); ph = rg.uniform(0, 6.3)
        A = lambda r: a0+dr*step01(6.5, R1, r)+wv*step01(8, 16, r)*math.sin(r*.62+w0)*(1 if not away else .25)
        rs = [6.1, 6.55, 7.3, 8.6, 10.3]+[lerp(10.3, R1, k/6) for k in range(1, 7)]; zs = [z0, z0*.72, z0*.42, 1.35*big, .72*big]
        for k in range(1, 7): t = k/6; zs.append(lerp(.42, .05, t)+.50*(1-.35*t)*math.sin(ph+t*8.2)-.10 if k < 6 else -.62)
        P_ = [polar(r, A(r), z) for r, z in zip(rs, zs)]; b = big; rad = lambda t, b=b: b*(lerp(.40, 1.26, step01(0, .24, t)) if t < .24 else lerp(1.26, .56, step01(.24, .58, t)) if t < .58 else lerp(.56, .15, (t-.58)/.42))
        G = great_root(mb, P_, rad, L3(24, 12, 6), L3(31, 15, 8), sd, .46, 1.08); allG.append((G, sd, 1)); bx.append(low_mesh(G, L3(4, 3, 2), 7)); tops.append((A, P_, sd))
        forks = [(8.7+rg.uniform(-.3, .7), rg.choice((-1, 1)), .60, rg.uniform(5.2, 8.0)), (rg.uniform(10.6, 12.2), rg.choice((-1, 1)), .44, rg.uniform(3.6, 5.6))]; forks[1] = (forks[1][0], -forks[0][1], *forks[1][2:]) if not away else forks[1]
        for r0, sg, k0, l in forks:                                                               # biforcazioni: nascono nell'asse della madre, escono di fianco e si interrano
            sg = away or sg; th = math.radians(A(r0)+sg*rg.uniform(26, 42)); s2 = rg.uniform(0, 80); c = polar(r0, A(r0)); i0 = min(range(len(rs)-1), key=lambda j: abs(rs[j]-r0)); z = max(.25, lerp(zs[i0], zs[i0+1], .4)*.85); d = Vector((math.cos(th), math.sin(th), 0)); s_ = Vector((-d.y, d.x, 0)); bend = rg.uniform(-1.1, 1.1); hop = rg.uniform(.05, .40); c.z = z
            F_ = [c, c+d*l*.20+s_*bend*.10+Vector((0, 0, -z*.35)), c+d*l*.42+s_*bend*.45+Vector((0, 0, .30*k0-z)), c+d*l*.62+s_*bend*.30+Vector((0, 0, hop-z-.18)), c+d*l*.82-s_*bend*.25+Vector((0, 0, .10+hop*.5-z)), c+d*l-s_*bend*.55+Vector((0, 0, -.42-z))]
            G2 = great_root(mb, F_, lambda t, k0=k0*b: k0*lerp(1.0, .24, t**.8), L3(12 if k0 > .55*b else 9, 6, 4), L3(12, 6, 4), s2, .40); allG.append((G2, s2, 0)); bx.append(low_mesh(G2, L3(4, 3, 2), 5))
    for q in range(NR-1):                                                                          # radici minori che riempiono lo zoccolo fra un contrafforte e l'altro
        a0 = GAP_A+26+(q+.5+rg.uniform(-.12, .12))/(NR-1)*308; sd = rg.uniform(0, 80); dr = rg.uniform(-9, 9); z0 = rg.uniform(2.4, 4.0); R1 = rg.uniform(10.5, 13.5); k0 = rg.uniform(.60, .82)
        P_ = [polar(6.0, a0, z0), polar(6.7, a0, z0*.62), polar(7.5, a0+dr*.2, z0*.30), polar(8.8, a0+dr*.6, .30), polar(lerp(8.8, R1, .5), a0+dr*1.1, .16), polar(R1, a0+dr*.7, -.40)]
        G = great_root(mb, P_, lambda t, k0=k0: k0*(lerp(.45, 1.1, step01(0, .3, t)) if t < .3 else lerp(1.1, .18, (t-.3)/.7)), L3(12, 9, 4), L3(18, 7, 4), sd, .50, 1.05); allG.append((G, sd, 2)); bx.append(low_mesh(G, L3(4, 3, 2), 5))
    for G, sd, main in allG:                                                                       # muschio sui dorsi e in basso, licheni chiari a chiazze sui contrafforti
        N = normals(G); coat(mb, G, N, lambda p, q, t, sd=sd: (.95*n3((p.x*.45, p.y*.45, p.z*.6), 1., sd)+.80*max(0, q.z)+.30*step01(1.4, .2, p.z)-.70)*step01(0, .10, t)*step01(-.35, .10, q.z)*2.2, L3(1, 1, 1), L3(1, 1, 1), (.03, .075), MOSS_, sd % 9, 3, R, .03) if main or C.lod < 2 else None
        if main and C.lod < 2: coat(mb, G, N, lambda p, q, t, sd=sd: (1.5*n3((p.x*.75, p.y*.75, p.z*.42), 1., sd+31)+.55*n3((p.x*2.6, p.y*2.6, p.z*1.9), 1., sd)-.34)*step01(.03, .12, t)*step01(.9, .5, t)*step01(-.2, .1, q.z)*2.0, L3(1, 1, 1), L3(1, 1, 1), (.012, .022), LICHEN_, sd % 7)
    for k in range(L3(17, 13, 6)):                                                                 # pietre muschiate e felci fra una radice e l'altra
        q = k % (NR-1); a = GAP_A+26+(q+.5)/(NR-1)*308+rg.uniform(-5, 5); r = rg.uniform(8.6, 11.5) if k < 13 else rg.uniform(11, 15); s_ = rg.uniform(.45, 1.15)*(1 if k < 13 else .8); p = polar(r, a); moss_stone(mb, random.Random(k), (p.x, p.y, s_*.16), (s_*1.3, s_, s_*.72), rg.uniform(0, 180), (rg.uniform(-9, 9), rg.uniform(-9, 9)), .45, rg.choice(('#7C7E8A', '#8C8A90', '#74767E')))
    rite_ferns(mb, R, [(*polar(rg.uniform(8.8, 13.5), GAP_A+26+(k % 10+rg.uniform(.3, .7))/10*308)[:2], .0, rg.uniform(.55, .95)) for k in range(9)][:L3(9, 6, 0)])
    return mb, bx
def shelf_fungus(mb, R, p, o, s, tone=None):
    """Fungo a mensola: ventaglio carnoso arancio, orlo chiaro, sotto crema. p = attacco sulla corteccia, o = verso l'esterno."""
    n = L3(7, 5, 3); o = Vector((o.x, o.y, 0)).normalized(); x = Vector((-o.y, o.x, 0)); sd = R.uniform(0, 90); a_, b_, c_ = hx(R.choice(('#C9501E', '#D8661F', '#B84A20'))), hx(R.choice(('#F0913C', '#F2A048'))), hx('#FFDFA0'); dr = R.uniform(-.10, .16); w = R.uniform(1.0, 1.3); S = ((0, .20, a_, .80), (.45, .24, a_, 1.05), (.80, .19, b_, 1.05), (1., .07, c_, 1.12), (.90, -.01, c_, .80), (0, -.16, hx('#E8B878'), .55)) if C.lod == 0 else ((0, .20, a_, .85), (.75, .19, b_, 1.05), (1., .06, c_, 1.1), (0, -.14, hx('#E8B878'), .6))
    vs, cs, us, F = [], [], [], []; w_ = len(S); o_ = getattr(mb, 't', None); mb.t = None
    for i in range(n+1):
        a = math.pi*i/n; k = 1+.18*n3((math.cos(a)*1.5, math.sin(a)*1.5, sd), 1.)+.05*math.sin(a*7+sd)
        for u, h, c, q in S: vs.append(p-o*s*.12+x*(math.cos(a)*u*s*w*k*.62 if u else math.cos(a)*s*.30)+o*(math.sin(a)*u*s*k*.92)+Vector((0, 0, s*(h+dr*u*math.sin(a)-.05*math.sin(a*5+sd)*u)))); cs.append(tuple(z*q for z in c)); us.append(uv(PLASTER, .2+.2*u, .2+.3*i/n))
    F = [(i*w_+j, i*w_+j+1, (i+1)*w_+j+1, (i+1)*w_+j) for i in range(n) for j in range(w_-1)]; mb.add(vs, [f[::-1] for f in F], us, cs); mb.t = o_
def fungus_cluster(mb, R, G, i, k, s, num):
    """Gruppo di mensole sovrapposte attorno al punto (i, k) della griglia del tronco."""
    n = len(G[0]); m = len(G)-1; N = normals_at = None
    for j in range(L3(num, max(2, num*2//3), max(1, num//3))):
        ii, kk = i+R.gauss(0, 1.0)*s*4, k+R.uniform(-1, 1)*n*.075; p = on_grid(G, ii, kk); q = (on_grid(G, min(m, ii+.5), kk)-on_grid(G, max(0, ii-.5), kk)).cross(on_grid(G, ii, kk+.5)-on_grid(G, ii, kk-.5)); 
        if q.length < 1e-7: continue
        q = q.normalized()
        if abs(q.z) > .93: continue
        shelf_fungus(mb, R, p, q, s*R.uniform(.6, 1.15)*L3(1, 1.1, 1.5))
def splinter(mb, R, p, d, L, w, dark=.55):
    """Scheggia di legno vivo: lama lunga a sezione schiacciata, bruna alla radice e chiara in punta."""
    d = Vector(d).normalized(); s_ = d.cross(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))).normalized(); t = d.cross(s_); b = R.gauss(0, .06)*L; q = R.uniform(.45, .7); c, e = hx(R.choice((RITE_RAW, '#D08C52', '#EAB478', '#B8683C'))), hx('#8A4A30'); X = ((1, .15), (.2, .8), (-1, -.1), (-.3, -.75)); vs, cs = [], []
    for u, k in ((0, 1), (q, .62)): vs += [p+d*L*u+s_*(a*w*k+b*u*u)+t*(z*w*k*.55) for a, z in X]; cs += [mix3(e, c, u*1.3 if u else 0) if j % 2 else tuple(z*dark for z in e) if not u else tuple(z*.86 for z in c) for j in range(4)]
    vs.append(p+d*L+s_*b); cs.append(tuple(min(1.2, z*1.12) for z in c)); o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [(j, (j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)]+[(4+j, 4+(j+1) % 4, 8) for j in range(4)], [uv(CLEAN, .1+.8*u, .2+.15*j) for u in (0, .6) for j in range(4)]+[uv(CLEAN, .95, .4)], cs, smooth=False); mb.t = o
def fallen(mb, R, rg, L, r, n, m, jag, hollow, nsp, spl, bend=.25, sink=.90, taper=.90, coarse=1.):
    """Tronco abbattuto lungo X: capo spezzato a schegge verso -X, capo cavo (o rotto) verso +X. Restituisce la griglia della corteccia."""
    sd = rg.uniform(0, 80); a_ = lambda k: 2*math.pi*k/n; J0 = lambda a: jag*(.9*n3((math.cos(a)*1.4, math.sin(a)*1.4, sd), 1.)+.75*n3((math.cos(a)*4.2, math.sin(a)*4.2, sd+7), 1.)); J1 = lambda a: jag*.55*(.8*n3((math.cos(a)*1.6, math.sin(a)*1.6, sd+11), 1.)+.5*n3((math.cos(a)*5, math.sin(a)*5, sd+17), 1.))
    ctr = lambda x: Vector((x, bend*math.sin((x/L+.5)*3.1)-bend*.5, r*sink+.05*r*math.sin(x*.5+sd))); G, C_ = [], []; dig = .19 if C.lod < 2 else 0
    for i in range(m+1):
        g_, c_ = [], []; t = i/m
        for k in range(n):
            a = a_(k)+.55*n3((t*L*.10, sd, 4), 1.)+.9/n*n3((t*L*.5, math.cos(a_(k))*2, math.sin(a_(k))*2+sd), 1.)*3; ca, sa = math.cos(a), math.sin(a); x = lerp(-L/2+J0(a), L/2+J1(a), t); g = 0 if k % 3 == 0 else 1; g = 1-(1-g)*(.40+.60*step01(-.35, .25, n3((x*.55, k//3*2.7, sd), 1.))); rr = r*lerp(taper, 1.0, t)*(1+.10*step01(.80, 1, t))
            q = rr*(1-dig*(1-g)+.09*n3((ca*1.4, sa*1.4, x*.30/r*1.6), 1., sd)+.05*n3((ca*3.4, sa*3.4, x*.9), 1., sd)); v = ctr(x)+Vector((0, -ca*q, sa*q)); v.z = max(v.z, -.12*r-.03); g_.append(v); c = bark_tone(v, g if C.lod < 2 else .75, sd, (RITE_BARK, RITE_LIGHT, RITE_DEEP)); mo = .55*step01(.05, .6, n3((x*.7, ca*2, sa*2), 1., sd+2)+.30*sa); c_.append(tuple(z*lerp(.58, 1, step01(-1, -.1, sa)) for z in mix3(c, MOSS_[1], mo)))
        G.append(g_); C_.append(c_)
    bark_grid(mb, G, C_, max(1, round(math.pi*r/1.0)), L/m, caps=False); raw, red, dk = hx(RITE_RAW), hx('#A65E38'), hx('#4A2A1E'); o = getattr(mb, 't', None); mb.t = None
    def disc(rows, cols, flip, tip):                                                               # superfici interne: anelli dal bordo verso il fondo, poi un punto
        vs = [p for g in rows for p in g]+[tip]; cs = [c for g in cols for c in g]+[cols[-1][0]]; q = len(rows); F = [(i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n) for i in range(q-1) for k in range(n)]+[((q-1)*n+k, q*n, (q-1)*n+(k+1) % n) for k in range(n)]
        mb.add(vs, [f[::-1] for f in F] if flip else F, [uv(CLEAN, tri_wave(i*.35), tri_wave(6*k/n)) for i in range(q) for k in range(n)]+[uv(CLEAN, .5, .5)], cs)
    E = G[0]; c0 = ctr(-L/2); inn = lambda P_, c, k, dx, j: [c+(p-c)*k*(1+.10*n3((p.y*2, p.z*2, j), 1.))+Vector((dx*(1+.8*n3((p.y*2.6/r, p.z*2.6/r, j+sd), 1.)), 0, 0)) for p in P_]
    disc([E, inn(E, c0, .90, .12*r, 1), inn(E, c0, .55, -.10*r, 2)], [[tuple(.8*z for z in red)]*n, [mix3(red, raw, .3+.6*(k % 2)) for k in range(n)], [mix3(red, raw, .5+.5*(k % 3 == 0)) for k in range(n)]], True, c0+Vector((-.2*r, 0, 0)))
    E = G[m]; c1 = ctr(L/2); dep = hollow
    if hollow: disc([E, inn(E, c1, .80, -.10, 3)]+[[p+Vector((-dep*t, 0, .10*r*t)) for p in inn(E, c1, lerp(.74, .60, t), 0, 4+t*5)] for t in ((.12, .3, .6, 1.) if C.lod == 0 else (.3, 1.))], [[mix3(red, raw, .3)]*n, [mix3(red, raw, .25+.5*(k % 3 != 0)) for k in range(n)]]+[[tuple(z*(1-.25*(k % 3 == 0)) for z in mix3(red, dk, t)) for k in range(n)] for t in ((.35, .6, .9, 1.) if C.lod == 0 else (.6, 1.))], False, ctr(L/2-dep)+Vector((-.1, 0, 0)))
    else: disc([E, inn(E, c1, .86, -.12*r, 1), inn(E, c1, .5, .14*r, 2)], [[tuple(.8*z for z in red)]*n, [mix3(red, raw, .3+.6*(k % 2)) for k in range(n)], [mix3(red, raw, .4+.5*(k % 3 == 0)) for k in range(n)]], False, c1+Vector((.2*r, 0, 0)))
    mb.t = o
    for e, cc, num, sp in ((-1, c0, nsp, spl), (1, c1, 0 if hollow else nsp//2, spl*.6)):
        for j in range(L3(num, num*2//5, num//6)):
            a, q = R.uniform(0, 6.28), math.sqrt(R.random())*.90; d = Vector((e, math.cos(a)*q*.26+R.gauss(0, .09), math.sin(a)*q*.26+R.gauss(0, .09))); p = cc+Vector((-e*.25*r, math.cos(a)*q*r*.88, math.sin(a)*q*r*.88)); splinter(mb, R, p, d, sp*(1.25-.65*q)*R.uniform(.30, 1.25)+.25*r, r*L3(1, 1.5, 2.6)*R.uniform(.04, .15))
    if hollow:
        for j in range(L3(16, 6, 0)): k = R.randrange(n); p = G[m][k]; splinter(mb, R, c1+(p-c1)*.90-Vector((.2, 0, 0)), Vector((1, *(R.gauss(0, .10) for _ in range(2)))), R.uniform(.3, .75), .06*r)
    return G
def broken_limb(mb, R, p, d, l, r, sd, curve=.2):
    """Moncone di ramo spezzato: storto, con le schegge in punta."""
    d = Vector(d).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .95 else Vector((1, 0, 0)); P_ = [p-d*r*1.2, p+d*l*.3, p+d*l*.65+s_*curve*l*.35, p+d*l+s_*curve*l]; G = great_root(mb, P_, lambda t: r*(lerp(1.45, .80, step01(0, .5, t)) if t < .7 else lerp(.80, .34, (t-.7)/.3)), L3(12, 6, 4), L3(6, 4, 2), sd); e = (P_[3]-P_[2]).normalized()
    for _ in range(L3(9, 4, 1)): splinter(mb, R, P_[3]-e*r*R.uniform(.6, 1.7)+Vector([R.gauss(0, r*.24) for _ in range(3)]), e+Vector([R.gauss(0, .13) for _ in range(3)]), R.uniform(1.2, 3.4)*r, r*.30)
def ground_seat(mb, R, L, y, k, s, ferns, fs):
    """Muschio e felci lungo i due fianchi, dove il tronco tocca terra."""
    for sg in (-1, 1): moss_run(mb, R, lambda t, sg=sg: Vector((lerp(-L*.46, L*.46, t), sg*y*(1+.18*math.sin(t*19+sg)), .0)), k, s)
    rite_ferns(mb, R, [(lerp(-L*.45, L*.45, (j+R.uniform(.2, .8))/ferns), R.choice((-1, 1))*y*R.uniform(1.05, 1.35), 0, R.uniform(*fs)) for j in range(ferns)])
def log_moss(mb, R, G, r, dens, edge=.10):
    N = normals(G); coat(mb, G, N, lambda p, q, t: (1.25*q.z-.62+.75*n3((p.x*.5/r*1.3, p.y*1.1/r, p.z*1.0/r), 1., 3)+.30*n3((p.x*1.7, p.y*2, p.z*2), 1., 8))*step01(.02, .10, t)*step01(1., .95, t)*2.0, L3(1.3, 1, 1), L3(1.34, 1, 1), (.03+.02*r, .05+.05*r), MOSS_, 2.3, dens, R, edge)
def forest_fallen_giant(R):
    """Cedro gigante schiantato: lungo 18 m, diametro 3,2; capo spezzato a schegge verso -X, cavo e percorribile con lo sguardo verso +X."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); L, r = 18., 1.6; G = fallen(mb, R, rg, L, r, L3(36, 18, 9), L3(34, 15, 7), 1.25, 4.6, 58, 2.1); m, n = len(G)-1, len(G[0]); log_moss(mb, R, G, r, 26)
    for x, a, l, q in ((-5.6, 62, 1.5, .22), (-2.0, 118, 2.3, .27), (1.8, 48, 1.1, .20), (4.4, 100, 1.7, .24), (-3.6, 172, 1.2, .20), (3.2, 8, .95, .19), (6.6, 140, .8, .17)):
        a = math.radians(a); d = Vector((rg.uniform(-.55, .1), math.cos(a), math.sin(a))); broken_limb(mb, R, Vector((x, 0, r*.92))+Vector((0, math.cos(a), math.sin(a)))*r*.93, d, l, q, rg.uniform(0, 80), rg.choice((-.16, .16)))
    for x, a, s_, k in ((-6.4, 205, .34, 9), (-4.9, 190, .26, 6), (-1.2, 200, .36, 10), (.7, 185, .27, 6), (3.7, 207, .33, 8), (6.4, 192, .30, 7), (-3.2, -12, .32, 8), (4.6, -15, .32, 8)): fungus_cluster(mb, R, G, (x/L+.5)*m, n*(180-a)/360, s_, k)
    ground_seat(mb, R, L, r*.86, 9, (.22, .50), 8, (.6, .95)); rite_ferns(mb, R, [(x, y, 2*r*.93, .5) for x, y in ((-6.7, .1), (.2, -.25), (5.6, .2))])
    for _ in range(L3(26, 9, 2)): a = R.uniform(-.7, .7); splinter(mb, R, Vector((-L/2-R.uniform(.1, 2.4), R.uniform(-1.9, 1.9), .04)), (math.cos(a), math.sin(a), .03), R.uniform(.3, 1.1), R.uniform(.03, .07))   # schegge a terra davanti allo schianto
    return mb, [low_mesh(G, L3(4, 3, 2), 10)]
def forest_fungus_log(R):
    """Tronco caduto e muschioso, lungo 7 m, diametro 1,1, con grappoli di funghi a mensola arancio e felci."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); L, r = 7., .55; G = fallen(mb, R, rg, L, r, L3(27, 15, 7), L3(26, 11, 5), .42, 0, 34, .95, .14, .88, .84); m, n = len(G)-1, len(G[0]); log_moss(mb, R, G, r, 34, .05)
    for x, a, l, q in ((-1.9, 75, .75, .10), (1.4, 125, .42, .085)): a = math.radians(a); d = Vector((-.5, math.cos(a), math.sin(a))); broken_limb(mb, R, Vector((x, 0, r*.9))+Vector((0, math.cos(a), math.sin(a)))*r*.88, d, l, q, rg.uniform(0, 80), .15)
    for x, a, s_, k in ((-2.3, 200, .20, 9), (-1.1, 185, .17, 7), (.35, 203, .21, 10), (1.7, 190, .17, 7), (2.5, 205, .15, 5), (-.6, -10, .18, 7), (1.9, -14, .17, 6)): fungus_cluster(mb, R, G, (x/L+.5)*m, n*(180-a)/360, s_, k)
    ground_seat(mb, R, L, r*.85, 6, (.10, .24), 6, (.40, .62)); rite_ferns(mb, R, [(-.2, .05, 2*r*.93, .32)])
    return mb, [low_mesh(G, L3(4, 3, 2), 8)]
def felling_axe(mb, R, L=1.35):
    """Scure da boscaiolo piantata per il manico: legno storto dall'origine in su, testa di ferro in cima col taglio verso -X."""
    P_ = [(0, 0, -.45), (.015, 0, .15*L), (-.02, 0, .45*L), (.01, .01, .75*L), (0, 0, L)]; Q, _ = spline(P_, L3(12, 6, 3)); n = L3(8, 6, 4); c = hx('#9A6238'); o = getattr(mb, 't', None); mb.t = None
    G = [[p+Vector((math.cos(a)*q, math.sin(a)*q*.72, 0)) for a in (2*math.pi*k/n for k in range(n))] for i, p in enumerate(Q) for q in (.040+.012*math.sin(i/len(Q)*5.5)+.004*n3((i*1.3, 2, 5), 1.),)]; C_ = [[tuple(z*(.72+.30*(k % 2)+.22*n3((i*.5, k, 3), 1.)) for z in c) for k in range(n)] for i in range(len(Q))]
    bark_grid(mb, G, C_, 1, .15, flip=True)
    prof = [(.095, .115, .050), (.075, -.015, .046), (-.055, -.005, .050), (-.17, -.055, .034), (-.31, -.175, .014), (-.375, -.235, .002), (-.415, -.09, .002), (-.425, .07, .002), (-.40, .205, .002), (-.32, .165, .014), (-.17, .115, .034), (-.055, .105, .050)]  # x, z, mezzo spessore: scure barbuta
    z0 = L-.13; F_ = [Vector((x, -t, z0+z)) for x, z, t in prof]; B_ = [Vector((x, t, z0+z)) for x, z, t in prof]; k = len(prof); ir, ed, ru = hx('#6E747C'), hx('#D4DADC'), hx('#8A5A40'); col = lambda x, z: mix3(mix3(ir, ru, .75*step01(.0, .45, n3((x*7, z*7, 4), 1.)+.10)), ed, step01(-.31, -.39, x)); cs = [col(x, z) for x, z, _ in prof]
    ce = Vector((-.12, 0, z0+.03)); vs = F_+B_+[ce+Vector((0, -.043, 0)), ce+Vector((0, .043, 0)), Vector((-.30, -.0175, z0)), Vector((-.30, .0175, z0))]; cs = cs*2+[ir]*2+[mix3(ir, ed, .15)]*2
    idx = lambda j, e: j % k+e*k; FF = []
    for e in (0, 1):
        A = [(3, 4, 2*k+2+e), (4, 5, 2*k+2+e), (5, 6, 2*k+2+e), (6, 7, 2*k+2+e), (7, 8, 2*k+2+e), (8, 9, 2*k+2+e), (9, 10, 2*k+2+e), (10, 2*k+e, 2*k+2+e), (2*k+e, 3, 2*k+2+e), (10, 11, 2*k+e), (11, 0, 2*k+e), (0, 1, 2*k+e), (1, 2, 2*k+e), (2, 3, 2*k+e)]; A = [tuple(q if q >= 2*k else idx(q, e) for q in f) for f in A]; FF += [f[::-1] for f in A] if e == 0 else A
    FF += [(idx(j, 0), idx(j+1, 0), idx(j+1, 1), idx(j, 1)) for j in range(k)]; M0 = mb.M; mb.add(vs, FF, [uv(PLASTER, .3+.3*v.x, .3+.3*(v.z-z0)) for v in vs], cs, smooth=False); mb.t = o
def cloth_strip(mb, R, f, col, m, w):
    """Striscia di stoffa consumata: f(t) = punto sull'asse, larghezza w(t); superficie 3, si muove al vento."""
    c = hx(col); vs, cs, us = [], [], []; o = getattr(mb, 't', None); mb.t = None
    for i in range(m+1):
        t = i/m; p, s_ = f(t)
        for j in range(4): u = j/3-.5; q = p+s_*(u*w(t))+Vector((0, 0, -.05*(t == 1)*(j % 2))); vs.append(q); cs.append(tuple(z*(.72+.36*((i+j) % 3 == 0)+.2*t)*(.8 if j in (0, 3) else 1) for z in c)); us.append((min(.98, max(.01, (u*w(t)/2.4+.5)/4)), t*.22))
    F = [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4) for i in range(m) for j in range(3)]; mb.add(vs, F, us, cs, mat=3); mb.add(vs, [f_[::-1] for f_ in F], us, cs, mat=3); mb.t = o
def forest_cairn_axe(R):
    """Tumulo di pietre muschiate con la scure del boscaiolo caduto piantata in cima e una striscia di stoffa rossa al manico."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); cols = ('#8A8C98', '#9A969A', '#7C808C', '#A39C94'); z = 0.
    for j, (num, rr, s_, h) in enumerate(((7, .60, .62, .34), (6, .47, .56, .30), (5, .35, .50, .28), (4, .23, .44, .26), (3, .13, .38, .22))):
        for i in range(num): a = 360*(i+.5*(j % 2)+rg.uniform(-.12, .12))/num; p = polar(rr*rg.uniform(.92, 1.1), a); q = s_*rg.uniform(.85, 1.15); moss_stone(mb, random.Random(j*20+i), (p.x, p.y, z+h*.46+rg.uniform(-.02, .02)), (q, q*rg.uniform(.68, .85), h*rg.uniform(1.05, 1.25)), a+90+rg.uniform(-16, 16), (rg.uniform(-7, 7)+9, rg.uniform(-6, 6)), .30+.08*(j > 2), cols[(i+j) % 4])
        z += h*.87
    for i in range(6): a = 60*i+rg.uniform(-20, 20); p = polar(rg.uniform(.88, 1.12), a); q = rg.uniform(.18, .34); moss_stone(mb, random.Random(200+i), (p.x, p.y, q*.18), (q*1.2, q, q*.66), rg.uniform(0, 180), (0, 0), .4, cols[i % 4])
    with put(mb, .02, 0, z-.10, 24, 5, 13): 
        felling_axe(mb, R, 1.12)
        with tint(mb, '#A8402E'): [cord(mb, [Vector((math.cos(a)*.062, math.sin(a)*.05, .60+.035*q+.02*a/6.28)) for a in (2*math.pi*j/L3(8, 5, 3) for j in range(L3(9, 6, 4)))], .022, '#B4442F') for q in range(L3(3, 2, 1))]
        for sg, l in ((-1, .58), (1, .40)): cloth_strip(mb, R, lambda t, sg=sg, l=l: (Vector((.05+.20*t*l+.02*sg, -.055-.10*math.sin(t*2.2)*l-.02*sg, .64-l*t+.05*math.sin(t*3))), Vector((.85, .2+.5*math.sin(t*4+sg), .12*sg)).normalized()), '#B4442F', L3(7, 4, 2), lambda t: .075+.05*t)
    moss_run(mb, R, lambda t: polar(.80, 360*t, .0), 8, (.10, .22)); rite_ferns(mb, R, [(*polar(.95, a)[:2], 0, .40) for a in (35, 160, 250)])
    return mb, [((-.72, -.72, 0), (.72, .72, .62)), ((-.42, -.42, .62), (.42, .42, 1.25))]
def iron_tone(p, sd, k=1.): return tuple(z*k*(.85+.35*n3((p.x*9, p.y*9, p.z*9), 1., sd)) for z in mix3(hx('#74767F'), hx('#A4623C'), step01(-.25, .40, n3((p.x*3.3, p.y*3.3, p.z*3.3), 1., sd))))
def iron_tube(mb, Q, rad, n, sd, closed=False, k=1.):
    """Tondino di ferro battuto lungo i punti Q, con ruggine a chiazze. closed = anello."""
    m = len(Q); vs, cs = [], []; s_ = None; o = getattr(mb, 't', None); mb.t = None; pl = (Q[1]-Q[0]).cross(Q[m//2]-Q[0]); pl = pl.normalized() if pl.length > 1e-6 else Vector((0, 1, 0))
    for i, p in enumerate(Q):
        d = ((Q[(i+1) % m]-Q[i-1]) if closed else (Q[min(m-1, i+1)]-Q[max(0, i-1)])).normalized(); s_ = d.cross(pl).normalized(); r = rad(i/(m if closed else m-1))
        for j in range(n): a = 2*math.pi*j/n; v = p+(s_*math.cos(a)+pl*math.sin(a))*r*(1+.10*n3((p.x*14, p.z*14, j*1.7+sd), 1.)); vs.append(v); cs.append(iron_tone(v, sd, k*(.80+.30*(j % 2))))
    M_ = m if closed else m-1; F = [(i*n+j, ((i+1) % m)*n+j, ((i+1) % m)*n+(j+1) % n, i*n+(j+1) % n) for i in range(M_) for j in range(n)]
    if not closed: vs += [Q[0]*1.0, Q[-1]*1.0]; cs += [cs[0], cs[-1]]; F += [((j+1) % n, len(vs)-2, j) for j in range(n)]+[((m-1)*n+j, len(vs)-1, (m-1)*n+(j+1) % n) for j in range(n)]
    e = vs[F[0][1]]-vs[F[0][0]]; f = vs[F[0][3]]-vs[F[0][0]]; out = vs[F[0][0]]-Q[0]; F = [g[::-1] for g in F] if e.cross(f).dot(out) < 0 else F
    mb.add(vs, F, [uv(PLASTER, .3+.02*(i % 9), .3+.03*(i % 7)) for i in range(len(vs))], cs); mb.t = o
def forest_hook_chain(R):
    """Catena di ferro arrugginito che pende 6 m sotto l'origine, con un grande gancio da boscaiolo in fondo. Senza collisione."""
    mb = MB(); sd = R.uniform(0, 80); H, w, r = .155, .078, .030; pitch = 2*(H-r)*.985; n = 20; z = -.16
    def link(z, rz, H, w, r, k, tw=0.):
        m = L3(12, 8, 5); q = []
        for i in range(m): a = 2*math.pi*i/m; x, y = math.cos(a), math.sin(a); q.append(Vector((math.copysign(abs(x)**.8, x)*w, 0, y*(H-w*.0)*(1 if abs(y) > .5 else 1.05))))
        with put(mb, 0, 0, z, rz, 0, tw): iron_tube(mb, q, lambda t: r*L3(1, 1, 1.15), L3(6, 4, 3), k, True)
    for j in range(n): link(z-j*pitch, 90*(j % 2)+R.uniform(-13, 13), H*R.uniform(.985, 1.015), w*R.uniform(.96, 1.05), r*R.uniform(.92, 1.08), sd+j, R.uniform(-3, 3))
    zb = z-n*pitch-.045; link(zb, 90*(n % 2), .20, .13, .036, sd+30); z1 = zb-.20                    # campanella grande fra catena e gancio
    with put(mb, 0, 0, z1, 25):                                                                    # gancio: occhio, gambo, curva ampia, punta che risale
        m = L3(14, 9, 6); iron_tube(mb, [Vector((math.cos(a)*.085, 0, math.sin(a)*.095-.035)) for a in (2*math.pi*i/m for i in range(m))], lambda t: .036, L3(7, 5, 3), sd+41, True); P_ = [(0, 0, -.12), (.01, 0, -.22), (.03, 0, -.36), (.135, 0, -.50), (.150, 0, -.68), (.03, 0, -.82), (-.14, 0, -.83), (-.265, 0, -.72), (-.29, 0, -.58), (-.255, 0, -.46)]; Q, _ = spline(P_, L3(26, 14, 8)); Q = [q for q in Q]
        iron_tube(mb, Q, lambda t: .046+.030*math.sin(math.pi*min(1, t*1.05))**1.2 if t < .78 else lerp(.060, .006, ((t-.78)/.22)**1.25), L3(10, 6, 4), sd+44, False, .92)
        if C.lod < 2: iron_tube(mb, [Vector((math.cos(a)*.052, math.sin(a)*.052, -.165)) for a in (2*math.pi*i/8 for i in range(8))], lambda t: .022, 5, sd+47, True)   # fascetta ribattuta
    for _ in range(L3(9, 4, 1)): blade(mb, R, (R.gauss(0, .02), R.gauss(0, .02), -.02), -R.uniform(.10, .26), .02, .15, R.uniform(0, 6.28), 2, .8)   # barba di muschio in cima
    return mb, []
def forest_rope_ladder(R):
    """Scala di corda alta 12 m, larga 0,55, pioli ogni 0,38 m: pende da z = 12 fino a terra, un poco attorcigliata. Senza collisione."""
    mb = MB(); H, W = 12., .55; sd = R.uniform(0, 80); tw = lambda z: math.radians(13*math.sin((H-z)*.42+sd)*step01(H, H-3, z)+9*n3((z*.35, sd, 0), 1.)*step01(H, H-1, z)); off = lambda z: Vector((.13*n3((z*.22, sd, 3), 1.)*step01(H, H-2, z), .16*n3((z*.20, sd, 9), 1.)*step01(H, H-2, z), 0))
    side = lambda z, sg: off(z)+Vector((math.cos(tw(z))*sg*W/2, math.sin(tw(z))*sg*W/2, z)); num = int((H-.25)/.38); zs = [.30+.38*i for i in range(num)]
    for sg in (-1, 1):
        m = L3(190, 32, 12); r = L3(.034, .030, .036); n = L3(4, 4, 3); vs, cs = [], []; c = hx('#C9A36C'); o = getattr(mb, 't', None); mb.t = None
        for i in range(m+1):
            z = H*(1-i/m); p = side(z, sg)+Vector((sg*.010*math.sin(z*2*math.pi/.38), 0, 0)); 
            for k in range(n): a = 2*math.pi*k/n+i*.62; vs.append(p+Vector((math.cos(a), math.sin(a), 0))*r); cs.append(tuple(q*((.62, 1.08)[k % 2] if C.lod == 0 else .90)*(.9+.3*n3((z*.8, sg, sd), 1.)) for q in c))
        mb.add(vs, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k)[::-1] for i in range(m) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, smooth=C.lod > 0); mb.t = o
        p = side(0, sg); cord(mb, [p+Vector((0, 0, .02)), p+Vector((sg*.10, -.05, .015)), p+Vector((sg*.22, -.16, .012)), p+Vector((sg*.20, -.30, .012))], r) if C.lod < 2 else None     # capi posati a terra
    for i, z in enumerate(zs):
        if C.lod == 2 and i % 2: pass
        a, b = side(z+R.gauss(0, .010), -1), side(z+R.gauss(0, .010), 1); d = (b-a).normalized(); n = L3(7, 5, 3); s_ = Vector((0, 0, 1)); t = d.cross(s_); c = hx(R.choice(('#A06A40', '#8E5A38', '#B4804E'))); rr = R.uniform(.030, .037)*L3(1, 1, 1.25); A = a-d*R.uniform(.05, .10); B = b+d*R.uniform(.05, .10); bow = R.gauss(0, .012); U = L3((0, .5, 1), (0, 1), (0, 1)); f = R.uniform(0, 6)
        G = [[A.lerp(B, u)+s_*(bow*(1-abs(2*u-1)))+(s_*math.cos(q)+t*math.sin(q))*rr*(1+.16*n3((math.cos(q), math.sin(q), u*2+f), 1.)) for q in (2*math.pi*k/n for k in range(n))] for u in U]; e = R.uniform(.80, 1.1); bark_grid(mb, G, [[tuple(e*q*(.70+.40*(k % 2)) for q in c) for k in range(n)] for u in U], 1, .3, caps=C.lod < 2, flip=(G[1][0]-G[0][0]).cross(G[0][1]-G[0][0]).dot(G[0][0]-A) < 0)
        if C.lod == 0:                                                                            # nodo a ogni piolo: due giri gonfi sulla corda
            for sg, p in ((-1, a), (1, b)):
                with put(mb, p.x, p.y, p.z), tint(mb, '#C49A60'): lathe(mb, [(.030, -.060, .5), (.058, -.020, 1.05), (.056, .022, .85), (.030, .060, .6)], PLASTER, n=5)
    for sg in (-1, 1): p = side(H, sg); wrap(mb, p.x, p.y, H-.05, .035, L3(3, 1, 1), '#C49A60')
    moss_run(mb, R, lambda t: Vector((lerp(-.4, .4, t), -.05, 0)), 5, (.05, .10)); blade(mb, R, (.1, 0, 0), .15, .03, .5, 1, 2, .8); return mb, []
def forest_claw_bark(R):
    """Cinque solchi di artiglio nella corteccia, da posare su un tronco di raggio 3,5 m con asse sull'origine: centro a y = -3,5, z = 6; 2,6 m x 3 m in diagonale.
    Solo i solchi col loro labbro: l'orlo affonda sotto il raggio 3,42 e sparisce nella corteccia del tronco."""
    mb = MB(); sd = R.uniform(0, 80); rg = random.Random(R.randrange(1 << 30)); o = getattr(mb, 't', None); mb.t = None; raw, pale, red, dk = hx('#E2A263'), hx('#F6CE94'), hx('#A4542F'), hx('#5E3020'); bk, lt = hx(RITE_BARK), hx(RITE_LIGHT)
    S = ((-1., 3.38, dk, 0), (-.80, 3.60, bk, .05), (-.60, 3.70, lt, .07), (-.50, 3.66, red, .03), (-.40, 3.575, dk, .0), (-.20, 3.585, raw, .02), (.0, 3.605, pale, .03), (.18, 3.580, raw, .02), (.38, 3.575, red, .0), (.50, 3.67, red, .03), (.60, 3.71, lt, .07), (.80, 3.60, bk, .05), (1., 3.38, dk, 0)); S = L3(S, S[:3]+S[4:5]+S[6:7]+S[8:9]+S[10:], (S[0], S[2], S[6], S[10], S[12])); w_ = len(S)
    on = lambda x, z, r: Vector((math.sin(x/3.5)*r, -math.cos(x/3.5)*r, z))
    for q in range(5):
        x0 = (q-2)*.40+rg.uniform(-.03, .03); l = (1.10, 1.42, 1.52, 1.40, 1.02)[q]*rg.uniform(.96, 1.04); wd = (.155, .19, .205, .18, .145)[q]*1.35; dz = (.10, .05, 0, -.06, -.20)[q]-(q-2)*.10; m = L3(34, 14, 6); vs, cs, us = [], [], []; f = lambda t, x0=x0, l=l, dz=dz: Vector((x0+.62*l*(1-2*t)*.62+.10*math.sin(t*3.1), 6+dz+l*(1-2*t), 0))
        for i in range(m+1):
            t = i/m; p = f(t); d = (f(min(1, t+.02))-f(max(0, t-.02))).normalized(); s_ = Vector((-d.y, d.x, 0)); s_ = s_ if s_.x > 0 else -s_; op = max(.012, math.sin(math.pi*min(1, t**.80))**.75*(1-.25*t)); e = step01(0, .12, t)*step01(1, .88, t)
            for j, (u, r, c, rag) in enumerate(S):
                k = wd*op*u*(1+(.30*n3((t*l*5, q*3+(u > 0), sd), 1.)+.16*n3((t*l*16, q*3+(u > 0), sd), 1.))*(.35 < abs(u) < .9)); x, z = p.x+s_.x*k, p.y+s_.y*k; h = lerp(3.42 if abs(u) < 1 else 3.38, r+rag*1.1*n3((t*l*7+j*.3, u*3, q+sd), 1.), e if abs(u) < 1 else 1); v = on(x, z, h); vs.append(v)
                g = .86+.36*n3((t*l*3, j*2.3, q+sd), 1.)+.20*n3((t*l*12, j*4.1, q), 1.); cs.append(tuple(z_*g for z_ in (mix3(red, c, .3+.7*step01(.02, .16, t)*step01(1., .82, t)) if abs(u) < .45 else c))); us.append(uv(CLEAN, tri_wave(t*l*1.1), .1+.8*(u+1)/2))
        mb.add(vs, [(i*w_+j, (i+1)*w_+j, (i+1)*w_+j+1, i*w_+j+1) for i in range(m) for j in range(w_-1)], us, cs)
        for _ in range(L3(15, 6, 1)):                                                              # filacce di legno vivo strappate, attaccate al fondo o al labbro
            t = R.uniform(.08, .88); p = f(t); d = (f(min(1, t+.03))-f(t)).normalized(); s_ = Vector((-d.y, d.x, 0)); op = math.sin(math.pi*t**.80)**.75*(1-.25*t); u = R.choice((-.45, -.3, .1, .3, .48)); a = on(p.x+s_.x*wd*op*u, p.y+s_.y*wd*op*u, 3.57 if abs(u) < .4 else 3.64); b = on(p.x+s_.x*wd*op*u+d.x, p.y+s_.y*wd*op*u+d.y, 3.72); L_ = R.uniform(.12, .42)*(.4+op); splinter(mb, R, a, (b-a)*(1 if R.random() < .7 else 1)+Vector((R.gauss(0, .06), -R.uniform(.02, .22), 0)), L_, R.uniform(.010, .022)*L3(1, 1.4, 2.2), .8)
    mb.t = o; p = on(-.3, 5.2, 3.45); blade(mb, R, p, .04, .01, 0, 0, 1, 1.)                         # un filo nel materiale dell'erba, dentro il tronco: il motore vuole quella superficie per prima
    return mb, []
def own_ground(f_):
    """Le scatole diventano 'girate di zero gradi': niente ciuffi automatici, il piede di questi pezzi e' gia' curato."""
    def go(R): mb, b = f_(R); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
RITES = {n_: own_ground(f_) for n_, f_ in (("forest_great_roots", forest_great_roots), ("forest_fallen_giant", forest_fallen_giant), ("forest_fungus_log", forest_fungus_log), ("forest_cairn_axe", forest_cairn_axe), ("forest_hook_chain", forest_hook_chain), ("forest_rope_ladder", forest_rope_ladder), ("forest_claw_bark", forest_claw_bark))}
