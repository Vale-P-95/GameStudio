# Bottega dei cartai di Scrivenhold, pezzi del gruppo D (eseguito da hollow_plains_interiors.py).
# Carta stesa ad asciugare, stendardi, lampade, cesti, edera. Riferimenti: tavole cartai (sala, soppalco, destra, centro).
SH_D_PAPER = ('#EADFC4', '#E2D4B4', '#EFE4CA', '#E6D3AC', '#DCCBA6', '#E9D8B8')
SH_D_RED, SH_D_GOLD, SH_D_CORD, SH_D_PEG = '#A8362A', '#D9A45C', '#8A6B46', '#B98A56'
SH_D_GLASS = ('#A8440E', '#EE8420', '#FFE9A6', '#FFBE4A', '#B9520F')                                # i cinque colori che l'atlante riconosce come vetro acceso
def sh_d_tris(F):
    """Quadrilateri in triangoli: le due facce di un foglio devono piegarsi sulla stessa diagonale, altrimenti il rovescio buca il davanti."""
    return [t for f in F for t in ([(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [tuple(f)])]
def sh_d_grid(mb, P, N, col, cs, off=.004, back=.82, edge=.0012, both=True, smooth=True):
    """Pelle a due facce su una griglia di punti P[i][j]: N = verso del davanti; le due facce si chiudono quasi a contatto sul bordo."""
    n, m = len(P), len(P[0]); B = lambda i, j: edge if i in (0, n-1) or j in (0, m-1) else off
    q = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1)]; a = q[0]; v = [p for r in P for p in r]; N = Vector(N)
    if sum((v[f[1]]-v[f[0]]).cross(v[f[3]]-v[f[0]]).dot(N) for f in q) < 0: q = [f[::-1] for f in q]
    q = sh_d_tris(q); us = [uv(PLASTER, .15+.6*i/(n-1), .15+.6*j/(m-1)) for i in range(n) for j in range(m)]; c = [cs(i/(n-1), j/(m-1)) for i in range(n) for j in range(m)]
    with tint(mb, col):
        mb.add(v, q, us, c, smooth=smooth)
        if both: mb.add([P[i][j]-N*B(i, j) for i in range(n) for j in range(m)], [f[::-1] for f in q], us, [t*back for t in c], smooth=smooth)
        if both:                                                                                  # costa del foglio: chiude lo spiraglio fra le due facce
            e = [(i, 0) for i in range(n)]+[(n-1, j) for j in range(1, m)]+[(i, m-1) for i in range(n-2, -1, -1)]+[(0, j) for j in range(m-2, 0, -1)]; k = len(e); W = [P[i][j] for i, j in e]+[P[i][j]-N*edge for i, j in e]; up = sum((W[i].cross(W[(i+1) % k]) for i in range(k)), Vector()).dot(N) > 0
            fs = [(k+i, k+(i+1) % k, (i+1) % k, i) for i in range(k)]; mb.add(W, fs if up else [f[::-1] for f in fs], [uv(PLASTER, .3+.3*abs(2*(i % k)/k-1), .3) for i in range(2*k)], [c[i*m+j]*.9 for i, j in e]*2, smooth=False)
def sh_d_fan(mb, V, N, F, col, C_, off=.0035, back=.80):
    """Foglio a facce libere: V punti, F facce viste dal davanti, primi N punti = bordo."""
    d = Vector((0, off, 0)); F = sh_d_tris(F); us = [uv(PLASTER, .5+.5*v.x, .5+.4*v.z) for v in V]
    with tint(mb, col): mb.add(V, F, us, C_); mb.add([v+d*(.35 if i in N else 1) for i, v in enumerate(V)], [f[::-1] for f in F], us, [c*back for c in C_])
def sh_d_peg(mb, R, x, y, z, a=0.):
    """Molletta di legno: cuneo che stringe la corda, due rebbi verso il basso."""
    w, t, h = .0085, .017, .066; ca, sa = math.cos(a), math.sin(a); p = lambda u, q, v: (x+u*ca+v*sa, y+q, z+v*ca-u*sa)
    V = [p(-w, -t, -h*.62), p(w, -t, -h*.62), p(w, t, -h*.62), p(-w, t, -h*.62), p(-w*.8, 0, h*.38), p(w*.8, 0, h*.38)]
    with tint(mb, R.choice((SH_D_PEG, '#A87A4A', '#C79A64'))): mb.add(V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], [uv(W_PAINT[1], .3+.1*(i % 2), .3+.1*(i//2)) for i in range(6)], [.80, .86, .7, .7, 1.05, 1.05], smooth=False)
def sh_d_page(mb, R, xa, xb, z0, zb, h, y0=0., flare=.0, col=None):
    """Un foglio appeso tra xa e xb (z0, zb = quota dei due capi): orlo sfrangiato, angoli arricciati, pieghe verso le mollette. 72 triangoli."""
    w = xb-xa; nu, nv = 4, 4; col = col or R.choice(SH_D_PAPER); ph, a1, tw = R.uniform(0, 6.28), R.uniform(.006, .015), R.uniform(-.030, .030); sk = R.uniform(-.025, .025); cl, cr = (R.uniform(.010, .055)*R.choice((-1, -1, 1)) for _ in (0, 1)); cup = R.uniform(-.010, .022); hh = [h*R.uniform(.965, 1.02) for _ in range(9)]; g = R.uniform(.92, 1.02); V, C_ = [], []
    def pt(u, v, H):
        dip = .020*math.sin(math.pi*u)*(1-v)**2*(w/.36); lx = R.uniform(-.004, .004) if u in (0, 1) else 0
        cur = v**4*(cl*max(0, 1-3*u)+cr*max(0, 3*u-2)); y = y0-.012+flare*v-a1*math.sin(u*6.6+ph+v*1.4)*(.35+v)+tw*(u-.5)*v-cup*math.sin(math.pi*u)*v*1.2+cur
        return Vector((lerp(xa, xb, u)+sk*v+lx, y, lerp(z0, zb, u)-dip-H*v+abs(cur)*.45))
    sh = lambda u, v: g*(.87+.13*math.sin(u*6.6+ph+v*1.4+1.1))*(1.-.10*(v < .02)-.09*(u in (0, 1))-.13*(v > .98))
    for j in range(nv):
        for i in range(nu+1): u, v = i/nu, (j/nv)**.92; V.append(pt(u, v, h)); C_.append(sh(u, v))
    b = len(V)
    for i in range(9): u = i/8; V.append(pt(u, 1., hh[i]-(.012*h if i % 2 else 0))); C_.append(sh(u, 1.))
    m = nu+1; F = [(j*m+i, (j+1)*m+i, (j+1)*m+i+1, j*m+i+1) for j in range(nv-1) for i in range(nu)]
    for i in range(nu): t = (nv-1)*m+i; F += [(t, b+2*i, b+2*i+1), (t, b+2*i+1, t+1), (t+1, b+2*i+1, b+2*i+2)]
    sh_d_fan(mb, V, {k for k in range(len(V)) if k >= b or k < m or k % m in (0, m-1)}, F, col, C_)
def sh_d_line(mb, R, L, n, drop, sag, skip=0.):
    """Corda in catenaria lungo X con i fogli; ritorna la funzione della quota."""
    zc = lambda x: -4*sag*(x/L)*(1-x/L); X = [L*(i+.5)/n for i in range(n)]; k = max(8, 2*n)
    tube(mb, [(L*i/k, 0, zc(L*i/k)) for i in range(k+1)], .0065, col=SH_D_CORD, n=5, reg=PLASTER, k=1, caps=False)
    for i, x in enumerate(X):
        if R.random() < skip: continue
        h = drop*R.uniform(.80, 1.14); w = min(drop*R.uniform(.62, .76), L/n*R.uniform(.84, .97)); xa = x-w/2+R.uniform(-.5, .5)*(L/n*.97-w); xb = xa+w; za, zb = zc(xa+.02)-.002, zc(xb-.02)-.002; r_ = R.uniform(-.007, .007)
        if R.random() < .32: q = R.uniform(-.05, .05); sh_d_page(mb, R, xa+.02+q, xb-.01+q, za, zb, h*R.uniform(1.04, 1.30), .026, .045, tuple_hex(R.choice(SH_D_PAPER), .90))      # doppio: secondo foglio dietro, piu' lungo
        sh_d_page(mb, R, xa, xb, za+r_, zb-r_, h); [sh_d_peg(mb, R, q, -.002, zc(q), R.uniform(-.16, .16)) for q in (xa+w*R.uniform(.05, .10), xb-w*R.uniform(.05, .10))]
    return zc
def p_sh_sheet_line(R, L=3., n=7, drop=.55, sag=.08):
    """Corda tesa da (0, 0, 0) a (L, 0, 0) con n fogli appesi con le mollette, tutti diversi; ai capi due giri di nodo."""
    mb = MB(); sh_d_line(mb, R, L, n, drop, sag)
    for x, s in ((0, 1), (L, -1)): [tube(mb, [(x+s*(.012+.013*k)+.002*math.sin(a), .013*math.cos(a), .013*math.sin(a)) for a in (6.2832*i/6 for i in range(7))], .0055, col=SH_D_CORD, n=4, reg=PLASTER, k=1, caps=False) for k in (0, 1)]; tube(mb, [(x+s*.02, -.010, -.005), (x+s*.032, -.020, -.06), (x+s*.026, -.012, -.12)], .005, .002, SH_D_CORD, 4, PLASTER, 2)
    return mb
def p_sh_sheet_canopy(R, w=3., d=2.4, rows=6, drop=.55, slope=0., n=None):
    """Baldacchino di file per il soffitto alto: corde lungo X fra due pertiche lungo Y, a quote sfalsate. slope = quanto scende il lato
    y negativo (segue la falda). z = 0 e' il punto in alto, dove le quattro funi si legano alle travi."""
    mb = MB(); n = n or max(2, round(w/(drop*.78))); zt = -.10; zy = lambda y: zt-slope*(.5-y/d)
    for sx in (-1, 1):
        x = sx*w/2; P = [Vector((x+R.uniform(-.008, .008), y, zy(y)+R.uniform(-.006, .006))) for y in (-d/2-.10, -d*.2, d*.2, d/2+.10)]; tube(mb, P, .021, .017, '#7E5638', 7, W_PAINT[1], 2, .10)
        for y in (-d*.36, d*.36): tube(mb, [(x, y, 0), (x+.004, y, zy(y)*.5), (x, y, zy(y))], .008, col=SH_D_CORD, n=5, reg=PLASTER, k=1, caps=False); [tube(mb, [(x+.027*math.cos(a), y+(k-.5)*.016+.004*math.sin(a), zy(y)+.027*math.sin(a)) for a in (6.2832*i/7 for i in range(8))], .007, col=SH_D_CORD, n=4, reg=PLASTER, k=1, caps=False) for k in (0, 1)]
    for j in range(rows):
        y = -d/2+d*(j+.5)/rows; lo = .02+(0, .26, .13)[j % 3]+R.uniform(0, .05); z = zy(y)-lo
        for sx in (-1, 1): tube(mb, [(sx*w/2, y, zy(y)), (sx*(w/2-.012), y, zy(y)-lo*.55), (sx*(w/2-.05), y, z)], .0065, col=SH_D_CORD, n=5, reg=PLASTER, k=1, caps=False); tube(mb, [(sx*w/2+.026*math.cos(a), y+.003*a-.01, zy(y)+.026*math.sin(a)) for a in (6.2832*i/6 for i in range(8))], .0065, col=SH_D_CORD, n=4, reg=PLASTER, k=1, caps=False)
        with put(mb, -w/2+.05, y, z): sh_d_line(mb, R, w-.10, n+R.choice((0, 0, -1)), drop, .05+.02*w*R.uniform(.6, 1.2)*.5, .06)
    mb.hung = True; return mb
# ---------- stendardi
def sh_d_ribbon(mb, S, pts, wd, col, off=.004, sh=1., k=4, close=False):
    """Nastro ricamato sulla stoffa: pts nel piano (x, z), wd = larghezze; S(x, z) da' la y della stoffa. k = suddivisioni morbide (1 = spigoli)."""
    P = [Vector((x, z)) for x, z in pts]
    if k > 1: Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; W = [wd[0]]+list(wd)+[wd[-1]]; cr = lambda a, b, c, d, t: (b*2+(c-a)*t+(a*2-b*5+c*4-d)*(t*t)+(b*3-a-c*3+d)*(t**3))*.5; T = [(i, j/k) for i in range(len(P)-1) for j in range(k)]; wd = [max(.0004, cr(*W[i:i+4], t)) for i, t in T]+[wd[-1]]; P = [cr(*Q[i:i+4], t) for i, t in T]+[P[-1]]
    n = len(P); V, C_ = [], []
    for i in range(n):
        a = (P[i]-P[i-1 if i or close else 0]); b = (P[(i+1) % n if close else min(i+1, n-1)]-P[i]); a = a.normalized() if a.length > 1e-6 else b.normalized(); b = b.normalized() if b.length > 1e-6 else a; na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); N = na+nb; N = N/max(.3, N.dot(na)) if N.length > .1 else na
        for s_ in (1, -1): p = P[i]+N*wd[i]*.5*s_; V.append((p.x, S(p.x, p.y)-off, p.y)); C_.append(sh*(1. if s_ > 0 else .86))
    F = [(2*i, 2*i+1, 2*((i+1) % n)+1, 2*((i+1) % n)) for i in range(n if close else n-1)]
    q = [Vector(V[i]) for i in F[len(F)//2]]; F = [f[::-1] for f in F] if (q[1]-q[0]).cross(q[3]-q[0]).y > 0 else F
    with tint(mb, col): mb.add(V, F, [uv(PLASTER, .5+.4*x, .5+.3*z) for x, _, z in V], C_)
def p_sh_feather_banner(R, w=.5, h=1.3, sign='feather', tail='swallow'):
    """Stendardo rosso di Scrivenhold: asta di legno coi pomi, corda al chiodo, stoffa che pende da due capi, orlo dorato, ricamo crema.
    sign: feather (penna d'oca) o flame (fiamma). tail: swallow (coda di rondine) o point (punta unica, come nella tavola)."""
    mb = MB(); zr, yr = -.17, -.062; wc = w-.12; zt = zr-.022; H = h+zt; tip = wc*(.42 if tail == 'swallow' else .60); ph = R.uniform(0, 6)
    nail = '#4A4746'; rod(mb, (0, 0, -.012), (0, -.075, .0), .007, nail, n=7); soft(mb, (0, -.078, -.014), (.026, .012, .026), nail, 2, 0, 9, 6)
    rod(mb, (-w/2+.03, yr, zr), (w/2-.03, yr, zr), .0125, '#7E5638', n=10, reg=W_PAINT[1])
    for s_ in (-1, 1):
        with put(mb, s_*(w/2-.035), yr, zr, 0, 0, 90*s_): turn(mb, [(0, -.02, .7), (.020, -.02, .8), (.021, -.006, 1), (.013, .0, .7), (.014, .006, .8), (.024, .018, 1), (.024, .030, 1), (.012, .043, .9), (0, .046, .9)], BRASS, reg=PLASTER, n=12)
        x = s_*(w/2-.085); tube(mb, [(x, yr-.004, zr+.012), (x*.5, yr-.004, zr*.52), (0, -.066, -.002)], .0048, col='#C9A25E', n=5, reg=PLASTER, k=2); [ring_rod(mb, (x+s_*q, yr, zr), .0155, .0045, '#C9A25E', 10, 'x') for q in (-.006, .004)]
        for sx in (wc/2-.018, ): box(mb, R, (s_*(w/2-.028), -.027, zr), (.014, .056, .012), nail, 1, bev=.002)
    low = lambda x: H+(-tip*(1-abs(2*x/wc)) if tail == 'swallow' else -tip*abs(2*x/wc))                  # lunghezza della stoffa in x
    top = lambda x: zt-.036*(1-(2*x/wc)**2)
    def S(x, z):
        t = min(1, max(0, (zt-z)/H)); a = 2*x/wc; e = math.exp(-t*4.2)
        return yr+.004-.027*(1-a*a)*e*math.sin(1.2+t*22+a*a*5)*.75-.013*math.sin(a*5.2+ph+t*2.2)*(.35+t)-.016*t-.010*t*t*a
    N, M = 20, 24
    def f(i, j, o=0.): x = wc*(i/N-.5); v = j/M; z = lerp(top(x), zt-low(x), v); return Vector((x, S(x, z)+o, z))
    def cs(i, j): x = 2*i/N-1; t = j/M; e = math.exp(-t*4.2); return 0.84+.15*math.sin(x*5.2+ph+t*2.2+1.3)-.30*max(0, math.sin(2.3+t*22+x*x*5))*e
    q = [(i*(M+1)+j, i*(M+1)+j+1, (i+1)*(M+1)+j+1, (i+1)*(M+1)+j) for i in range(N) for j in range(M)]; us = [uv(PLASTER, .15+.5*i/N, .1+.8*j/M) for i in range(N+1) for j in range(M+1)]
    o_ = getattr(mb, 'cls', None); mb.cls = CLOTH_
    q = sh_d_tris(q)
    with tint(mb, SH_D_RED): mb.add([f(i, j) for i in range(N+1) for j in range(M+1)], q, us, [cs(i, j) for i in range(N+1) for j in range(M+1)]); mb.add([f(i, j, .006) for i in range(N+1) for j in range(M+1)], [g[::-1] for g in q], us, [.72*cs(i, j) for i in range(N+1) for j in range(M+1)])
    e = wc/2; bt = lambda x, k=0: zt-low(x)+k; K = 16; hw = .021
    side = lambda s_: [(s_*(e-hw/2), lerp(top(e), bt(e)+(hw*.4 if tail == 'swallow' else hw*.6), i/K)) for i in range(K+1)]
    foot = [(x, bt(x)+hw*.62) for x in (-e+hw/2+(e-hw/2)*i/6 for i in range(13))]; out = side(-1)+[p for p in foot[1:-1]]+side(1)[::-1]; sh_d_ribbon(mb, S, out, [hw]*len(out), SH_D_GOLD, .0035, 1., 1)
    rim_ = [f(0, j, .003) for j in range(M+1)]+[f(i, M, .003) for i in range(1, N+1)]+[f(N, j, .003) for j in range(M-1, -1, -1)]; tube(mb, rim_, .0052, col=tuple_hex(SH_D_GOLD, .86), n=5, reg=PLASTER, k=1); tube(mb, [f(i, 0, .003) for i in range(N+1)], .006, col=tuple_hex(SH_D_RED, .8), n=5, reg=PLASTER, k=1)
    ins = .046; fl = [(x, bt(x)+ins*1.35) for x in (-e+ins+(e-ins)*i/6 for i in range(13))]; up_ = bt(e)+.10; line = [(-e+ins, max(up_, fl[0][1]+.05)), *fl, (e-ins, max(up_, fl[0][1]+.05))]; sh_d_ribbon(mb, S, line, [.0065]*len(line), '#EBC890', .0035, 1., 1)
    for s_ in (-1, 1):                                                                            # laccetti: due anse di stoffa che stringono i capi sull'asta
        for dx in (.010, .040): x = s_*(e-dx); tube(mb, [(x, S(x, top(x)-.012)-.003, top(x)-.012), (x, yr-.018, zr-.004), (x, yr-.004, zr+.0165), (x, yr+.016, zr), (x, S(x, top(x))+.006, top(x)-.010)], .0055, col=SH_D_GOLD, n=5, reg=PLASTER, k=2)
    cz = zt-H*(.44 if tail == 'swallow' else .47); L = H*.50
    if sign == 'feather':
        q = lambda t: Vector((wc*(-.115+.27*t-.03*math.sin(t*3.6)-.10*(1-t)**3*(-1)), cz+L*(t-.5))); cream = '#E9D3A4'; NB = 16
        for i in range(NB):
            t = .20+.76*i/NB; d = (q(t+.02)-q(t-.02)).normalized(); n_ = Vector((-d.y, d.x)); W = wc*.172*(math.sin(math.pi*((i+.9)/(NB+1.1))**.72)**.75)
            for s_ in (-1, 1):
                if (i, s_) in ((6, 1), (11, -1)): continue                                        # due tagli nella barba, come in una penna usata
                a = q(t); g = W*(1 if s_ > 0 else .88)*R.uniform(.93, 1.05); sh_d_ribbon(mb, S, [tuple(a), tuple(a+n_*s_*g*.55+d*g*.36), tuple(a+n_*s_*g+d*g*1.05)], [L*.018, L*.0345, L*.004], cream, .0040, (1., .86)[s_ > 0], 2)
        sh_d_ribbon(mb, S, [tuple(q(t)) for t in (-.02, .1, .3, .5, .7, .88, 1.)], [.009, .010, .008, .007, .006, .005, .002], '#C08A48', .0062, 1., 3); sh_d_ribbon(mb, S, [tuple(q(.90)), tuple(q(1.)), tuple(q(1.06))], [wc*.05, wc*.055, .001], cream, .0040, .97, 3)
    else:
        L *= .86; g = lambda x, z: (x*wc*.62, cz+L*(z-.5)); O, Y_ = '#F2C983', '#EBB468'
        for p, wd, c, o in (([(.05, 0), (.03, .10), (-.06, .22), (-.13, .34)], [.006, .009, .013, .016], O, .0040),
                            ([(-.05, .20), (-.24, .33), (-.27, .47), (-.17, .60), (-.20, .72)], [.010, .036, .046, .026, .001], Y_, .0046),
                            ([(-.08, .24), (-.07, .40), (.06, .54), (.13, .70), (.03, .86), (.03, 1.02)], [.012, .042, .050, .040, .020, .001], O, .0052),
                            ([(.05, .27), (.20, .33), (.29, .45), (.27, .57), (.35, .70)], [.004, .026, .038, .024, .001], Y_, .0046),
                            ([(.04, .32), (.08, .42), (.17, .53), (.16, .61)], [.002, .018, .016, .001], '#FBE3B0', .0058),
                            ([(-.17, .36), (-.15, .46), (-.07, .56), (-.06, .66)], [.002, .016, .014, .001], '#FBE3B0', .0058)): sh_d_ribbon(mb, S, [g(*a) for a in p], [q*wc/.38 for q in wd], c, o, 1., 5)
    mb.cls = o_; return mb
# ---------- lampade
def sh_d_glass(mb, zs, rs, n=16, a0=0., k=1.):
    """Vetro acceso: cinque anelli coi colori di lamp(), dal basso in alto."""
    with glow(mb, '#FFFFFF'):
        mb.t = None; V = [(r*math.cos(a0+6.2832*i/n), r*math.sin(a0+6.2832*i/n), z) for z, r in zip(zs, rs) for i in range(n)]
        mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(4) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), [hx(c) for c in SH_D_GLASS for _ in range(n)], smooth=True)
def p_sh_pendant_lamp(R, drop=.6, s=1.):
    """Lampada a sospensione della sala: rosone, catena, cappello largo d'ottone, vetro fra sei colonnine, vaschetta a pigna.
    Catena lunga drop; la luce sta a z = -(drop + .29 s)."""
    mb = MB(); B, D_ = BRASS, '#A9793C'
    turn(mb, [(0, -.040, .7), (.016, -.040, .8), (.022, -.030, .9), (.058, -.024, 1), (.074, -.014, 1), (.076, 0, .8), (0, 0, .7)], B, reg=PLASTER, n=24); [soft(mb, (.052*math.cos(a), .052*math.sin(a), -.030), (.012, .012, .010), D_, 2, 0, 6, 4) for a in (.5, 2.6, 4.7)]
    ring_rod(mb, (0, 0, -.052), .015, .0045, D_, 12, 'x'); chain(mb, [(0, 0, -.062), (0, 0, -drop)], .030, D_)
    with put(mb, 0, 0, -drop, s=s):
        ring_rod(mb, (0, 0, -.014), .022, .0055, B, 16, 'x'); T = lambda P, c, n=28: turn(mb, P, c, reg=PLASTER, n=n)
        T([(.060, -.118, .8), (.066, -.112, .9), (.050, -.104, .7), (.047, -.080, .9), (.056, -.074, 1), (.058, -.064, 1), (.050, -.056, .9), (.030, -.046, 1), (.012, -.038, .9), (.010, -.032, .9), (0, -.032, .9)], B)
        T([(.070, -.136, .55), (.110, -.158, .62), (.165, -.186, .72), (.208, -.200, .82), (.216, -.206, .9), (.222, -.200, 1.1), (.216, -.191, 1.1), (.196, -.186, .85), (.160, -.168, .95), (.115, -.142, 1), (.078, -.120, .95), (.060, -.108, .8)], B, 36)      # cappello: dentro, bordo tondo, fuori
        [rod(mb, (.100*math.cos(a), .100*math.sin(a), -.408), (.092*math.cos(a), .092*math.sin(a), -.148), .0058, B, n=6, reg=PLASTER) for a in (1.0472*i+.5236 for i in range(6))]
        sh_d_glass(mb, (-.405, -.355, -.295, -.225, -.150), (.083, .087, .087, .084, .076), 18)
        T([(.076, -.166, .7), (.098, -.166, .8), (.100, -.154, 1), (.076, -.150, .8)], D_)
        T([(0, -.512, .7), (.010, -.510, .8), (.015, -.500, 1), (.009, -.489, .7), (.022, -.482, .8), (.050, -.468, .95), (.078, -.448, 1), (.086, -.438, .8), (.106, -.432, .9), (.128, -.424, 1), (.132, -.414, 1.1), (.126, -.405, 1), (.104, -.400, .9), (.094, -.392, 1), (.080, -.392, .8)], B, 32)
        ring_rod(mb, (0, 0, -.300), .0965, .0038, D_, 24)
    mb.hung = True; return mb
def sh_d_scroll(mb, c, r0, r1, a0, turns, t, col, n=14):
    """Ricciolo di ferro piatto nel piano YZ: da raggio r0 a r1 attorno a c."""
    tube(mb, [(c[0], c[1]+lerp(r0, r1, i/n)*math.cos(a0+turns*6.2832*i/n), c[2]+lerp(r0, r1, i/n)*math.sin(a0+turns*6.2832*i/n)) for i in range(n+1)], t, t*.7, col, 6, PLASTER, 1)
def p_sh_iron_lantern(R, arm=.32):
    """Lanterna di ferro da parete: staffa col ricciolo, braccio e saetta curva, lanterna a sei vetri col traforo, tetto a falde e pigna.
    z = 0 e' il braccio; la luce sta in (0, -arm, -.235)."""
    mb = MB(); I, I2 = '#54525A', '#4A4746'
    box(mb, R, (0, -.009, -.10), (.040, .018, .38), I, 2, bev=.004); [(soft(mb, (0, -.020, z-.010), (.020, .012, .020), '#77757C', 2, 0, 8, 5)) for z in (.060, -.225)]
    seg(mb, R, (0, -.010, 0), (0, -arm-.012, 0), (.022, .015), I, .003); sh_d_scroll(mb, (0, -arm-.012, .030), .030, .008, -1.5708, -1.35, .0075, I)
    sh_d_scroll(mb, (0, -.042, -.292), .030, .008, 0., -1.3, .0075, I); tube(mb, [(0, -.012, -.27), (0, -.012, -.292)], .0085, col=I, n=6, reg=PLASTER, k=1)
    tube(mb, [(0, -.016, -.215), (0, -.050, -.165), (0, -.080, -.085), (0, -.135, -.028), (0, -.215, -.006)], .0085, .007, I, 7, PLASTER, 4); sh_d_scroll(mb, (0, -.060, -.045), .032, .008, -2.4, 1.2, .0050, I2, 12); ring_rod(mb, (0, -.105, -.047), .011, .004, I2, 9, 'x')
    with put(mb, 0, -arm, 0):
        ring_rod(mb, (0, 0, -.020), .019, .0050, I, 14, 'x'); ring_rod(mb, (0, 0, -.050), .016, .0050, I2, 14, 'y'); H6 = lambda P, c: turn(mb, P, c, reg=PLASTER, n=6)
        turn(mb, [(.034, -.098, .8), (.036, -.090, 1), (.022, -.084, .8), (.020, -.074, .9), (.027, -.070, 1), (.014, -.062, .9), (0, -.060, .9)], I, reg=PLASTER, n=12)
        H6([(.078, -.164, .5), (.118, -.170, .7), (.121, -.160, 1), (.112, -.154, 1.05), (.078, -.122, .92), (.040, -.096, 1), (0, -.094, .9)], I)
        H6([(.076, -.340, .6), (.076, -.332, .6)], I2); H6([(0, -.398, .7), (.012, -.396, .8), (.034, -.380, .8), (.072, -.356, .92), (.100, -.348, .9), (.106, -.342, 1), (.104, -.330, 1.1), (.082, -.324, .9), (.066, -.324, .7)], I); turn(mb, [(0, -.432, .7), (.006, -.428, .8), (.012, -.416, 1), (.007, -.404, .8), (.012, -.396, .9), (0, -.392, .9)], I, reg=PLASTER, n=9)
        sh_d_glass(mb, (-.328, -.290, -.245, -.200, -.160), (.076, .077, .078, .078, .077), 6)
        for i in range(6):
            a, b = 1.0472*i, 1.0472*(i+1); P = lambda t, z, r=.087: (lerp(math.cos(a), math.cos(b), t)*r, lerp(math.sin(a), math.sin(b), t)*r, z); rod(mb, P(0, -.332, .084), P(0, -.158, .086), .0068, I, n=5)
            rod(mb, P(.5, -.330), P(.5, -.160), .0034, I2, n=4)
            for t0, t1 in ((.04, .5), (.5, .96)): tube(mb, [P(t0, -.190), P((t0+t1)/2, -.168), P(t1, -.190)], .0032, col=I2, n=4, reg=PLASTER, k=2, caps=False); tube(mb, [P(t0, -.268), P((t0+t1)/2, -.246), P(t1, -.268)], .0032, col=I2, n=4, reg=PLASTER, k=2, caps=False)
            rod(mb, P(0, -.268), P(1, -.268), .0034, I2, n=4)
    return mb
# ---------- carta a terra
def sh_d_scrap(mb, R, x, y, z, rz, w, h, col, curl=0., kind=0):
    """Foglio o ritaglio posato: orlo mosso, un angolo strappato, angoli che si alzano solo se curl > 0."""
    n = 5 if w > .10 else 3; K = [R.random()*curl for _ in range(4)]; to = R.randrange(4) if R.random() < .45 else -1; ph = R.uniform(0, 6); P = []
    for i in range(n):
        r_ = []
        for j in range(n):
            u, v = i/(n-1), j/(n-1); a, b = u-.5, v-.5; e = (i in (0, n-1)) or (j in (0, n-1)); q = .030 if kind == 0 else .16; ju, jv = (R.uniform(-q, q)*e for _ in (0, 1)); zc = sum(k*max(0, 1-1.9*math.hypot(u-cu, v-cv))**1.4 for k, (cu, cv) in zip(K, ((0, 0), (1, 0), (1, 1), (0, 1))))
            if to >= 0: cu, cv = ((0, 0), (1, 0), (1, 1), (0, 1))[to]; t = max(0, 1-2.2*math.hypot(u-cu, v-cv)); a += (.5-cu)*t*.5; b += (.5-cv)*t*.42
            k_ = 1-zc*1.3/max(w, .05) if zc else 1; r_.append(Vector(((a+ju)*w*k_, (b+jv)*h*k_, zc+(curl > 0)*.0025*(1+math.sin(u*7+ph)*math.cos(v*5+ph)))))
        P.append(r_)
    g = R.uniform(.88, 1.0)
    with put(mb, x, y, z, rz): sh_d_grid(mb, P, (0, 0, 1), col, lambda u, v: g*(1-.12*(u in (0, 1) or v in (0, 1))-.06*math.sin(u*6+v*4+ph)), .0016, .8, .0008, curl > 0)
def sh_d_shaving(mb, R, x, y, z, rz, L, r, wd, col):
    """Truciolo: nastro sottile arrotolato a molla."""
    n = 14; t = R.uniform(1.3, 2.4)*6.283; P = [[Vector((L*(i/n-.5)+q*wd*.5, (r*(1-.35*i/n))*math.cos(t*i/n), r+(r*(1-.35*i/n))*math.sin(t*i/n))) for q in (-1, 1)] for i in range(n+1)]; lo = min(p.z for a in P for p in a)
    P = [[p-Vector((0, 0, lo)) for p in a] for a in P]; V = [p for a in P for p in a]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; us = [uv(PLASTER, .3+.02*(i//2), .3+.2*(i % 2)) for i in range(len(V))]
    N = [Vector((0, math.cos(t*(i//2)/n), math.sin(t*(i//2)/n)))*.0012 for i in range(len(V))]
    f0 = (V[1]-V[0]).cross(V[2]-V[0]).dot(N[0]) > 0; F = sh_d_tris(F if f0 else [f[::-1] for f in F])
    with put(mb, x, y, z, rz), tint(mb, col): mb.add([v+k for v, k in zip(V, N)], F, us, [1., .92]*(n+1)); mb.add(V, [f[::-1] for f in F], us, [.7, .64]*(n+1))
def p_sh_scrap_floor(R, w=1.6, d=1.2, n=16):
    """Fogli caduti, ritagli di carta e di cuoio, trucioli. A terra: ogni foglio sta su un gradino di 4 mm sopra quelli che tocca,
    cosi' nessuna faccia coincide. Fogli fitti a sinistra in basso, radi ai bordi."""
    mb = MB(); IT = []
    for i in range(n): s = R.uniform(.85, 1.15); IT.append([max(-w/2+.16, min(w/2-.16, R.gauss(0, w*.30))), max(-d/2+.16, min(d/2-.16, R.gauss(0, d*.30))), R.uniform(0, 360), .20*s, .27*s, R.choice(SH_D_PAPER), 0])
    for i in range(round(n*2.2)): s = R.uniform(.030, .085); IT.append([R.uniform(-w/2+.05, w/2-.05), R.uniform(-d/2+.05, d/2-.05), R.uniform(0, 360), s, s*R.uniform(.7, 1.8), R.choice(SH_D_PAPER+('#A86A3E', '#8E5232', '#B87A4A')), 1])
    done = []
    for i, q in enumerate(IT): r = math.hypot(q[3], q[4])/2*1.06; lv = 1+max([l for x, y, rr, l in done if math.hypot(x-q[0], y-q[1]) < rr+r], default=-1); done.append((q[0], q[1], r, lv))
    for i, (q, (x, y, r, lv)) in enumerate(zip(IT, done)):
        free = not any(l > lv and math.hypot(a-x, b-y) < rr+r for a, b, rr, l in done); sh_d_scrap(mb, R, x, y, .004+.004*lv, q[2], q[3], q[4], q[5], (R.uniform(.02, .055) if q[6] == 0 else R.uniform(.004, .014)) if free else 0., q[6])
    top = lambda x, y, r: .003+max([.004*(l+1)+.004 for a, b, rr, l in done if math.hypot(a-x, b-y) < rr+r], default=0)
    for i in range(round(n*1.3)): x, y, r = R.uniform(-w/2+.05, w/2-.05), R.uniform(-d/2+.05, d/2-.05), R.uniform(.007, .014); sh_d_shaving(mb, R, x, y, top(x, y, .04), R.uniform(0, 360), R.uniform(.035, .075), r, R.uniform(.010, .018), R.choice(('#EADFC4', '#D8B98A', '#C99A62', '#E2D4B4')))
    return mb
# ---------- cesti
def sh_d_basket(mb, R, r, h, cols=('#96683A', '#A87642', '#855A32'), rows=8, K=17, dark='#4E3420'):
    """Cesto a cordoni intrecciati: ogni giro e' una treccia di paglia a nodi obliqui, bordo grosso ritorto, fodera scura dentro."""
    pr = lambda t: r*(.70+.30*math.sin(min(1, t*1.25+.10)*1.5708)-.05*max(0, t-.75)*4*.5); hr = h/rows; n = K*5
    for q in range(rows):
        t = (q+.5)/rows; rc = pr(t); ph = R.uniform(0, 6.28); e = R.uniform(-.006, .006); V, C_, U = [], [], []
        for i in range(n):
            a = 6.2832*i/n; wob = 1+.012*math.sin(a*3+q)
            for j, b in enumerate((-2.0, -.95, 0, .95, 2.0)): s_ = K*a+ph+b*1.7; k = abs(math.sin(s_/2)); amp = .45+.55*k**.7; rr = rc*wob+e+hr*.46*math.cos(b)*amp; V.append((rr*math.cos(a), rr*math.sin(a), hr*(q+.5)+hr*.70*math.sin(b)*(.88+.12*k)+.004*math.sin(a*2+1.7))); C_.append((.24+.84*k**.75)*(1-.14*abs(b))*(.9+.2*n3((math.floor(s_/6.2832)*1.3, q, 1), 1.1))); U.append(uv(PLASTER, .1+.8*abs((i/20) % 2-1), .2+.1*j))
        with tint(mb, cols[q % len(cols)]): mb.add(V, [(i*5+j, ((i+1) % n)*5+j, ((i+1) % n)*5+j+1, i*5+j+1) for i in range(n) for j in range(4)], U, C_)
    rt = pr(1.); V, C_, U = [], [], []; m = 8; Kr = K+3; n = Kr*5; tr = hr*.62
    for i in range(n):
        a = 6.2832*i/n
        for j in range(m): b = 6.2832*j/m; s_ = Kr*a+b; k = abs(math.sin(s_/2)); q = tr*(.72+.34*k**.7); V.append(((rt+q*math.cos(b))*math.cos(a), (rt+q*math.cos(b))*math.sin(a), h+q*math.sin(b)+.005*math.sin(a*2+1))); C_.append((.26+.82*k**.75)*(.85+.15*math.sin(b))); U.append(uv(PLASTER, .1+.8*abs((i/20) % 2-1), .2+.4*abs(2*j/m-1)))
    with tint(mb, cols[1]): mb.add(V, [(i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n) for j in range(m)], U, C_)
    turn(mb, [(pr(t)+hr*.02, h*t, .55) for t in (.04, .25, .5, .75, 1.)], dark, reg=PLASTER, n=28); ri = lambda t: pr(t)-hr*.10; turn(mb, [(ri(1), h, .9), (ri(.7), h*.7, .75), (ri(.35), h*.35, .55), (ri(.1), .03, .4), (0, .026, .35)], dark, reg=PLASTER, n=28); turn(mb, [(0, .004, .5), (pr(.05)*.99, .004, .6), (pr(.05), .02, .7)], dark, reg=PLASTER, n=28)
    return pr
def sh_d_crumple(mb, R, c, s, col):
    """Foglio appallottolato: palla a sfaccettature vive."""
    n, m = 9, 6; sd = R.uniform(0, 40); V = []; C_ = []
    for j in range(m+1):
        for i in range(n): ph, th = math.pi*j/m, 6.2832*(i+.5*(j % 2))/n; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), -math.cos(ph))); k = 1+.55*n3(d, 2.3, sd)+(R.uniform(-.10, .10) if 0 < j < m else 0); V.append(Vector(c)+d*k*s*.5); C_.append(max(.55, min(1.05, .62+.75*(k-.55))))
    F = []
    for j in range(m):
        for i in range(n):
            a, b, e, g = j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i; F += [(a, b, g), (b, e, g)] if j % 2 else [(a, b, e), (a, e, g)]
    F = [f for f in F if (V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]]).length > 1e-7]
    with tint(mb, col): mb.add(V, F, [uv(PLASTER, .3+.03*(i % n), .3+.05*(i//n)) for i in range(len(V))], C_, smooth=False)
def sh_d_leafpage(mb, R, c, rz, tl, w, h, col, amp=.03, hang=None):
    """Foglio stropicciato nel cesto: pieghe nette e punte; hang = (raggio, z bordo, r cesto) lo fa cadere oltre il bordo."""
    n = 7; sd = R.uniform(0, 60); hot = R.randrange(4); o = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(tl), 4, 'X') @ Matrix.Rotation(R.uniform(-.2, .2), 4, 'Y'); P = []
    for i in range(n):
        r_ = []
        for j in range(n):
            u, v = i/(n-1)-.5, j/(n-1)-.5; e = i in (0, n-1) or j in (0, n-1); p = o @ Vector((u*w*(1+.14*R.uniform(-1, 1)*e), v*h*(1+.14*R.uniform(-1, 1)*e), amp*1.7*n3((u*w*7, v*h*7, 0), 1., sd)+amp*.5*abs(math.sin((u*1.3+v)*7+sd))+amp*2.2*max(0, ((u+v, u-v, -u-v, v-u)[hot])-.55)))
            if hang:
                rc, zr = hang; q = math.hypot(p.x, p.y)
                if q > rc: ex = q-rc; k = (rc+min(ex, .035)*.9)/q; p = Vector((p.x*k, p.y*k, max(p.z, zr) if ex < .02 else zr-(ex-.03)*1.15))
                elif q > rc*.80: p.z = max(p.z, zr+.006)
            r_.append(p)
        P.append(r_)
    N = (o.to_3x3() @ Vector((0, 0, 1))).normalized(); g = R.uniform(.90, 1.02); sh_d_grid(mb, P, N, col, lambda u, v: g*(1-.12*(u in (0, 1) or v in (0, 1)))*(.94+.10*n3((u*4, v*4, 2), 1.4, sd)*2), .0040, .82, .0012, True, True)
def p_sh_scrap_basket(R, r=.32):
    """Cesta della carta straccia: cordoni di paglia, colma di fogli accartocciati e strappati; due pendono oltre il bordo."""
    mb = MB(); h = r*.92; pr = sh_d_basket(mb, R, r*.93, h); ri = r*.84
    turn(mb, [(ri*.99, h*.66, .45), (ri*.80, h*.80, .6), (ri*.45, h*.95, .7), (0, h*1.02, .75)], '#CDBB94', reg=PLASTER, n=18)
    for i in range(9): a = 2.4*i+.4; q = ri*(.72 if i < 6 else .25); sh_d_crumple(mb, R, (q*math.cos(a), q*math.sin(a), h*(.90 if i < 6 else 1.10)), r*R.uniform(.38, .50), R.choice(SH_D_PAPER))
    for i in range(10): a = 2.4*i; q = ri*.52*((i+.6)/10)**.5; sh_d_leafpage(mb, R, (q*math.cos(a), q*math.sin(a), h*(1.30-.012*i)-.20*q+.012*(i % 3)), math.degrees(a)+90+R.uniform(-40, 40), R.uniform(-26, 26), r*R.uniform(.62, .82), r*R.uniform(.80, 1.0), R.choice(SH_D_PAPER), r*.10)
    rim_ = pr(1.)+h/8*.62; [sh_d_leafpage(mb, R, (rim_*.80*math.cos(a), rim_*.80*math.sin(a), h*1.12), math.degrees(a)+90+t, 4, r*.62, r*1.0, c, r*.035, (rim_, h+h/8*.72)) for a, t, c in ((-1.15, 14, '#EADFC4'), (-2.55, -25, '#E2D4B4'), (.75, 20, '#E6D3AC'))]
    return mb
def p_sh_cat_basket(R, r=.27):
    """Cesta del gatto, vuota: cordoni di paglia, due anse, coperta di lana arruffata col nido al centro e un lembo fuori, gomitolo rosso col filo."""
    mb = MB(); h = r*.74; pr = sh_d_basket(mb, R, r*.93, h, ('#9C6A3A', '#AE7842', '#885A32'), 7, 16); tr = h/7*.62; ro = pr(1.)+tr; rc = pr(1.)
    for s_ in (-1, 1):
        a = .35 if s_ > 0 else 3.5; c, s = math.cos(a), math.sin(a); tg = Vector((-s, c, 0)); o_ = Vector((c, s, 0)); tube(mb, [o_*rc*1.0+tg*-.055+Vector((0, 0, h-.01)), o_*(rc+.030)+tg*-.042+Vector((0, 0, h+.040)), o_*(rc+.040)+Vector((0, 0, h+.058)), o_*(rc+.030)+tg*.042+Vector((0, 0, h+.040)), o_*rc+tg*.055+Vector((0, 0, h-.01))], .0125, col='#8A5A34', n=7, reg=PLASTER, k=4, wob=.2)
    NT, NR = 56, 17; reach = lambda a: 1.04+.05*math.sin(a*3+1)+.34*math.exp(-((a-4.35)/.42)**2)+.20*math.exp(-((a-2.0)/.34)**2)+.12*math.exp(-((a-5.6)/.25)**2)                     # quanto esce la coperta, angolo per angolo
    G = ((0., 0., h*.46), (.30, rc*.32, h*.47), (.55, rc*.60, h*.66), (.80, rc*.84, h*.98), (.94, rc*.97, h+tr*1.18), (1.04, ro+.004, h+tr*.9), (1.12, ro+.018, h-.020), (1.26, ro+.026, h-.075), (1.5, ro+.030, h-.155))
    def prof(s):
        for (a, ra, za), (b, rb, zb) in zip(G, G[1:]):
            if s <= b: t = (s-a)/(b-a); return lerp(ra, rb, t), lerp(za, zb, t)
        return G[-1][1:]
    def B(i, j, o=0.):
        a = 6.2832*(i % NT)/NT; s = (j/NR)*reach(a); q, z = prof(s); k = max(0, 1-abs(s-.55)/.42); f1 = .5+.5*math.sin(a*7+s*7+1.5*math.sin(a*2)); f2 = n3((math.cos(a)*s*3.2, math.sin(a)*s*3.2, 3), 1.6); ed = max(0, s-1.)*4
        z += k*.050*f1+.030*f2*min(1, s*3)*(s < .92)-(o if s < 1.04 else 0); q += .012*k*math.cos(a*7+s*7)+ed*.010*(1+math.sin(a*13))-(o if s >= .98 else 0); return Vector((q*math.cos(a), q*math.sin(a), z))
    def bc(i, j): a = 6.2832*(i % NT)/NT; s = j/NR; f1 = .5+.5*math.sin(a*7+s*reach(a)*7+1.5*math.sin(a*2)); g = .72+.28*f1; g *= .82+.18*min(1, s*2.2); return tuple(q*g for q in hx('#A8483A' if j in (NR-2, NR-4) else '#E0CDA6'))
    V = [B(i, j) for i in range(NT) for j in range(NR+1)]; V2 = [B(i, j, .006 if 0 < j < NR else .002) for i in range(NT) for j in range(NR+1)]; m = NR+1; F = [(i*m+j, i*m+j+1, ((i+1) % NT)*m+j+1, ((i+1) % NT)*m+j) for i in range(NT) for j in range(NR)]; F = sh_d_tris(F); us = [uv(PLASTER, .1+.8*abs((i/14) % 2-1), .1+.8*j/NR) for i in range(NT) for j in range(m)]; C_ = [bc(i, j) for i in range(NT) for j in range(m)]
    c_ = getattr(mb, 'cls', None); mb.cls = CLOTH_; mb.add(V, F, us, C_); mb.add(V2, [f[::-1] for f in F], us, [tuple(q*.75 for q in c) for c in C_])
    [tube(mb, [B(i, NR, .003), B(i, NR, .003)+Vector((0, 0, -.012)), B(i, NR, .003)+Vector((.004*math.sin(i*5), .004*math.cos(i*3), -.026))], .0030, .0018, '#D2BD94', 4, PLASTER, 1) for i in range(NT) if reach(6.2832*i/NT) > 1.16]      # frangia dove il lembo pende
    g = (.045, -.02, h*.60+.055); q = .056; soft(mb, (g[0], g[1], g[2]-q), (2*q, 2*q, 2*q), '#B0382C', 2, .02, 16, 11)
    for k in range(11):
        A = Matrix.Rotation(R.uniform(0, 3.14), 3, 'Z') @ Matrix.Rotation(R.uniform(.3, 1.5), 3, 'X'); o = R.uniform(-.35, .35)*q; e = math.sqrt(q*q-o*o)*1.015; tube(mb, [Vector(g)+A @ Vector((e*math.cos(t), e*math.sin(t), o)) for t in (6.2832*i/16 for i in range(17))], .0034, col=R.choice(('#C4463A', '#9A2E24', '#B83E30')), n=4, reg=PLASTER, k=1, caps=False)
    a = 5.05; e = lambda q_, z: (q_*math.cos(a), q_*math.sin(a), z); tube(mb, [(g[0]+.01, g[1]-q*.9, g[2]-.01), e(rc*.62, h*.98+.02), e(rc*.90, h+tr*1.9), e(ro+.020, h+tr*1.2), e(ro+.014, h*.55), e(ro+.012, .05), e(ro+.030, .006), (ro*math.cos(a)+.05, ro*math.sin(a)-.075, .005), (ro*math.cos(a)+.11, ro*math.sin(a)-.065, .005), (ro*math.cos(a)+.13, ro*math.sin(a)-.02, .005), (ro*math.cos(a)+.09, ro*math.sin(a)-.005, .005)], .0032, col='#B83E30', n=5, reg=PLASTER, k=4)
    mb.cls = c_; return mb
# ---------- edera
def sh_d_ivyleaf(mb, R, p, s, col, roll, pitch, yaw):
    """Foglia d'edera a tre lobi piegata sulla costa, picciolo in p, punta verso il basso."""
    S_ = ((0, 0), (.30, .06), (.52, -.22), (.30, -.42), (.24, -.62), (0, -1.05), (-.24, -.62), (-.30, -.42), (-.52, -.22), (-.30, .06)); o = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y'); V = [o @ Vector((x*s, .16*s*abs(x)*2-.10*s*(1 if abs(x) < .01 and y < -.9 else 0), y*s)) for x, y in S_]+[o @ Vector((0, -.05*s, -.34*s))]; g = R.uniform(.86, 1.06)
    with tint(mb, col): mb.add(V, [(10, (i+1) % 10, i) for i in range(10)], [uv(PLASTER, .4+.2*x, .5+.2*y) for x, y in S_]+[uv(PLASTER, .4, .4)], [g*q for q in (.72, .9, 1.02, .82, .94, 1.08, .94, .82, 1.02, .9, .70)], mat=1, smooth=False)
def p_sh_ivy(R, h=2.6, w=.42):
    """Edera rampicante: fusti legnosi intrecciati dal pavimento fino ad h, viticci, foglie a tre lobi di molte misure e verdi. Muro su y = 0."""
    mb = MB(); G_ = ('#5E7A34', '#6E8A3E', '#4E6A30', '#7E9444', '#446030', '#8A9A4E'); st = []; k = max(6, round(h*5))
    for q, (x0, top, r_, am) in enumerate(((-.03, 1., .011, .055), (.035, .93, .009, .075), (0, .62, .007, .13), (.01, .80, .0065, .10))): ph = R.uniform(0, 6); st.append(([Vector((x0*(1-i/k)+am*math.sin(ph+i*.62+q)*min(1, .3+i/k*1.5)*w/.42, -.012-r_-.012*(q % 3)-.006*math.sin(i*1.3+q), h*top*i/k)) for i in range(k+1)], r_))
    for i in range(round(h*3.2)):                                                                  # rametti laterali, alcuni ricadono
        P, _ = st[i % 2]; j = R.randrange(1, k); a = P[j]; s_ = R.choice((-1, 1)); L = w*R.uniform(.30, .62); u = R.uniform(-.7, .7); st.append(([a, a+Vector((s_*L*.5, -.020, L*(.30+.2*u))), a+Vector((s_*L*.9, -.030, L*(.25+.4*u))), a+Vector((s_*L*1.02, -.040, L*(.05+.4*u)-.05))], .0040))
    for P, r_ in st: tube(mb, [p for p in P if p.z <= h], r_, r_*.35, '#6A5236' if r_ > .005 else '#6E6A38', 6 if r_ > .005 else 4, PLASTER, 2, .12)
    for q, (P, r_) in enumerate(st):
        L = sum((b-a).length for a, b in zip(P, P[1:])); N = round(L*(46 if q < 4 else 40))
        for i in range(N):
            t = (i+R.random())/N*(len(P)-1); j = min(int(t), len(P)-2); p = P[j].lerp(P[j+1], t-j); f = p.z/h
            if q < 4 and f < .25 and R.random() > .35+f*2: continue                               # in basso si vede il legno
            s = R.uniform(.045, .088)*(1.05-.30*max(0, f-.7)/.3 if q < 4 else .82); e = Vector((R.gauss(0, .042), -R.uniform(.012, .055), R.uniform(-.01, .03))); c = p+e
            if c.z > h+.02 or c.z < s*1.1: continue
            sh_d_ivyleaf(mb, R, c, s, R.choice(G_), R.gauss(0, .55), R.uniform(-.75, .05), R.gauss(0, .55))
            if i % 4 == 0: tube(mb, [p, c], .0016, col='#7A8A44', n=3, reg=PLASTER, k=1, caps=False)
    [setattr(v, 'y', min(v.y, -.002)) for v in mb.v]; return mb
