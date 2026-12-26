# ---------- Pianure: il mastio in rovina come nella tavola a inchiostro e acquerello del borgo.
# Facce calme d'intonaco vecchio con conci larghi appena incisi; le pietre si scoprono a gruppi lungo la rottura, attorno alle finestre, alla base e su qualche spigolo.
# Lo spigolo caduto apre una bocca dal contorno mosso: dentro tre solai spezzati, la scala che gira attorno a un pilastro, in cima un tetto di zolla con l'alberello.
# Pianta, portale, botola, scala di fondo e torretta restano quelli di keep.py.
_TK_A, _TK_T, _TK_HI, _TK_FL, _TK_ROOF = 6., 1.5, 4.65, (5.6, 10.8, 16.0), 20.55
_TK_PR = {1: ((-1, .3), (1., 1.1), (2., 3.0), (3.4, 4.1), (5., 4.7), (7., 5.2), (9., 6.0), (11., 5.9), (13., 6.5), (16., 6.4), (18., 7.2), (20., 7.0), (24., 7.6)),
          2: ((-1, .3), (1.4, 1.1), (2.4, 3.0), (4.2, 4.3), (7.2, 4.9), (9., 5.7), (12., 5.9), (15., 6.7), (18., 6.9), (20.4, 7.5), (22., 6.9), (24., 6.4))}
_TK_TOP = (((0, 21.7), (1.2, 21.9), (2.4, 22.3), (3.4, 22.9), (4.4, 23.3), (12, 23.4)), ((0, 23.2), (6.6, 23.4), (7.6, 23.2), (8.5, 22.5), (10., 22.1), (12, 21.7)),
           ((0, 21.7), (2, 21.2), (4, 21.4), (6, 20.9), (8, 21.1), (10, 21.3), (12, 21.5)), ((0, 21.5), (3, 21.1), (5, 21.8), (7, 21.2), (9, 21.5), (12, 21.7)))
# vani per faccia: centro, mezza luce, soglia, imposta, sesto
_TK_HO = (((4.4, 1.15, -1., 2.15, 1.35), (3.5, .40, 8.2, 10.1, 1.2), (2.7, .40, 16.6, 18.5, 1.2)), ((9.5, .40, 16.7, 18.6, 1.2), (9.9, .36, 7.4, 8.9, 1.2)),
          ((3.4, .40, 7.2, 8.8, 1.2), (8.2, .40, 7.2, 8.8, 1.2), (6., .42, 12.3, 14., 1.2), (3.1, .42, 17.2, 18.9, 1.2), (5.0, .42, 17.0, 18.7, 1.2)), ((3.9, .36, 7.2, 8.8, 1.2), (8., .40, 12.4, 14., 1.2), (4.6, .40, 17., 18.7, 1.2)))
_TK_WELL = (-1.15, 2.43, 2.24)                                                                     # vano della scala a chiocciola: centro e raggio


def _tk_table(P_, x): return next((lerp(a[1], b[1], (x-a[0])/(b[0]-a[0])) for a, b in zip(P_, P_[1:]) if a[0] <= x <= b[0]), P_[-1][1] if x > P_[0][0] else P_[0][1])
def _tk_cut(z, s_): return _tk_table(_TK_PR[s_], z)+(.42*n3((s_*5.1, z*.9, 0), 1., s_)+.30*n3((s_, z*2.6, s_*2), 1.))*(1 if z > 1.5 else .3)
def _tk_top(q, x): k = min(1, x/.8, (12-x)/.8); return _tk_table(_TK_TOP[q], x)+max(0, k)*(.30*n3((x*1.5, q*4., 0), 1.)+.16*n3((x*3.7, q*4., 5), 1.))
def _tk_weather(p):
    """Tempo sull'intonaco: grandi macchie calde e fredde, colature leggere, un velo di verde solo al piede."""
    s_ = p.x+p.y*1.37; f_ = 1+.10*n3((p.x, p.y, p.z), .20, 3)+.05*n3((s_*2.2, p.z*.35, 0), 1., 8); w = .045*n3((p.x, p.y, p.z*.7), .35, 21); r, g, b = f_*(1+w), f_, f_*(1-w)
    k = max(0, min(.26, (n3((s_*1.5, p.z*.07, 0), 1., 5)-.10)*.9)); r, g, b = r*(1-.8*k), g*(1-.9*k), b*(1-.86*k)
    m = max(0, min(.5, (1-p.z/2.6)*.45+.5*n3((s_*.8, p.z*1.1, 1), 1., 11)*(p.z < 4))); return r*(1-.22*m), g*(1-.08*m), b*(1-.40*m)


def _tk_slab(mb, R, c, size, rz=0., e=None, j=.10):
    """Concio squadrato a spigoli smussati: 44 triangoli, 12 da lontano."""
    h = [s/2 for s in size]; bv = min(size)*R.uniform(.12, .22); r = R.choice(STONES); e = e or R.uniform(.84, 1.06); wr = R.gauss(0, .03); c = Vector(c); M_ = Matrix.Rotation(rz+R.gauss(0, .05), 3, 'Z') @ Matrix.Rotation(R.gauss(0, .05), 3, 'X') @ Matrix.Rotation(R.gauss(0, .05), 3, 'Y')
    S = [(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; J = {s: Vector([R.uniform(-j, j)*min(size[i], .8) for i in range(3)]) for s in S}; vs, key, F = [], {}, []
    for s in S:
        for ax in ((0, 1, 2) if C.lod < 2 else (0,)): key[s, ax] = len(vs); vs.append(Vector([s[i]*(h[i]-(bv if i != ax and C.lod < 2 else 0)) for i in range(3)])+J[s])
    K = lambda s, ax: key[s, ax if C.lod < 2 else 0]
    for ax in range(3):
        a, b = [i for i in range(3) if i != ax]
        for sg in (-1, 1):
            def at(p, q, ax=ax, a=a, b=b, sg=sg): s = [0, 0, 0]; s[ax], s[a], s[b] = sg, p, q; return tuple(s)
            F.append([K(at(*p), ax) for p in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if C.lod < 2:
            for p in (-1, 1):
                for q in (-1, 1):
                    def at(t, ax=ax, a=a, b=b, p=p, q=q): s = [0, 0, 0]; s[ax], s[a], s[b] = t, p, q; return tuple(s)
                    F.append([key[at(-1), a], key[at(1), a], key[at(1), b], key[at(-1), b]])
    if C.lod < 2: F += [[key[s, 0], key[s, 1], key[s, 2]] for s in S]
    G = []
    for f in F: n = (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]); G.append(f if n.dot(sum((vs[i] for i in f), Vector())) > 0 else f[::-1])
    cs, us = [], []
    for v in vs: W_ = weather(mb.M @ (c+M_ @ v)); k = e*(.80+.22*(.5+v.z/size[2])); cs.append(tuple(k*q*w for q, w in zip((1+wr, 1, 1-wr), W_))); us.append(uv(r, .5+.42*(v.x+v.y*.35)/(h[0]+h[1]*.35), .5+.42*(v.z+v.y*.3)/(h[2]+h[1]*.3)))
    mb.add([c+M_ @ v for v in vs], G, us, cs, smooth=False)


def _tk_plank(mb, R, *a, **k):
    """Asse con le testate spezzate color legno: la cella delle testate dell'atlante, tinta, sembrerebbe un mattone."""
    n = len(mb.uv); plank(mb, R, *a, **k); e = ENDS[0]; w = R.choice(WOODS)
    for i in range(n, len(mb.uv)):
        if all(e[0]-1e-5 <= u <= e[0]+e[2]+1e-5 and e[1]-1e-5 <= v <= e[1]+e[3]+1e-5 for u, v in mb.uv[i]): mb.uv[i] = [uv(w, .4+.12*(u-e[0])/e[2], .3+.4*(v-e[1])/e[3]) for u, v in mb.uv[i]]


def _tk_field(q):
    """Quanto un punto (x, z) della faccia sta dentro il muro: negativo = vuoto. Il terzo argomento e' la quota a cui si leggono i vani."""
    def wide_(r, z0, zs, k):                                                                       # stessa curva dell'archetto di conci, un dito piu' stretta: dietro i giunti resta intonaco, non il vuoto
        off, Rk = r*(k-1), r*k; return lambda b: 0 if b < z0 else r if b < zs else math.sqrt(max(0, Rk*Rk-(b-zs)**2))-off
    W_ = [(c, wide_(r, z0, zs, k), z0) for c, r, z0, zs, k in _TK_HO[q]]
    def g(x, z, zi=None):
        d = _tk_top(q, x)-z
        if q == 0: d = min(d, 12-_tk_cut(max(z, 0), 1)-x)
        if q == 1: d = min(d, x-_tk_cut(max(z, 0), 2))
        for c, w, z0 in W_:
            h = w(z if zi is None else zi)
            if h > 0: d = min(d, abs(x-c)-h)
        return d
    return g
def _tk_edge(q, x, z):
    """Distanza dalla rottura e dal vano piu' vicino."""
    b = 12-_tk_cut(max(z, 0), 1)-x if q == 0 else x-_tk_cut(max(z, 0), 2) if q == 1 else 99.
    return b, min([math.hypot(max(0, abs(x-c)-r), max(0, z0-z, z-zs-r*1.1)) for c, r, z0, zs, k in _TK_HO[q]])
def _tk_skin(x, z, q, L=12.):
    """Rilievo dell'intonaco: gonfio largo, scarpa al piede, spigoli dritti cosi' le facce si incontrano."""
    k = min(1, max(0, min(x, L-x)/.8)); return -.06-.34*max(0, min(1, (1.7-z)/2.1))**1.7-k*(.035*n3((x*.8, z*.6, q*9.), 1.)+.02*n3((x*3., z*2.4, q*9.), 1.))


def _tk_face(mb, q, inner):
    """Intonaco di una faccia: griglia tagliata sul contorno vero (rottura, cima, vani)."""
    g = _tk_field(q); s_ = L3(.3, .6, 1.2) if not inner else L3(.4, .8, 1.2); a0, b0 = (_TK_T, 12-_TK_T) if inner else (0, 12); y_ = (lambda x, z: _TK_T+.03*n3((x, z, q+4.), .8)*min(1, max(0, min(x-a0, b0-x)))) if inner else (lambda x, z: _tk_skin(x, z, q))
    X = {round(a0+(b0-a0)*i/round((b0-a0)/s_), 3) for i in range(round((b0-a0)/s_)+1)}; Z = {round(-.6+s_*i, 3) for i in range(int(24.2/s_)+1)}
    if C.lod < 2 or not inner:
        for c, r, z0, zs, k in _TK_HO[q]:
            X |= {round(c+r*f, 3) for f in ((-1, -.5, 0, .5, 1) if C.lod < 2 else (-1, 0, 1))}; off = r*(k-1); top = zs+math.sqrt(max(0, (r*k)**2-off*off))
            Z |= {round(v, 3) for v in (z0, zs, lerp(zs, top, .55), lerp(zs, top, .85), top) if v > -.6}
    X, Z = sorted(X), sorted(Z); vs, us, cs, F, key = [], [], [], [], {}
    def vert(x, z):
        k = (round(x, 3), round(z, 3))
        if k not in key:
            y = y_(x, z); off = -y if not inner else 0; px = -off if x <= 1e-6 and not inner else 12+off if x >= 12-1e-6 and not inner else x
            v = Vector((px, y, z)); key[k] = len(vs); vs.append(v); us.append(uv(PLASTER, tri_wave(x/4.8), tri_wave((z+.6)/4.8))); W_ = weather(mb.M @ v)
            b, w = _tk_edge(q, x, z); sh = (1.-.12*max(0, 1-min(b, w)/.5)) if not inner else .92-.10*max(0, 1-min(x-a0, b0-x)/.7)
            bl = .035*n3((int(x/1.9+.37*(int(z/1.15) % 2))*3.3, int(z/1.15)*2.7, q*5.), 1.) if not inner else 0; cs.append(tuple(c*(sh+bl) for c in W_))
        return key[k]
    for x0, x1 in zip(X, X[1:]):
        for z0, z1 in zip(Z, Z[1:]):
            if x1-x0 < .004 or z1-z0 < .004: continue
            P_ = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; e = (z1-z0)*.02; V_ = [g(x+(e if x == x0 else -e), z, z+(e if z == z0 else -e)) for x, z in P_]
            if max(V_) <= 0: continue
            if min(V_) > 0: O = P_
            else:
                O = []
                for i in range(4):
                    p, r, a, b = P_[i], P_[(i+1) % 4], V_[i], V_[(i+1) % 4]
                    if a > 0: O.append(p)
                    if (a > 0) != (b > 0): t = a/(a-b); O.append((lerp(p[0], r[0], t), lerp(p[1], r[1], t)))
            f = []
            for x, z in O:
                i = vert(x, z)
                if i not in f: f.append(i)
            if len(f) > 2: F.append(tuple(f[::-1] if inner else f))
    mb.add(vs, F, us, cs)


def _tk_reveal(mb, q):
    """Spallette, soglia e archetto dei vani, da una faccia all'altra del muro."""
    for c, r, z0, zs, k in _TK_HO[q]:
        off = r*(k-1); Rk = r*k; am = math.acos(off/Rk); n = L3(5, 3, 1); z0 = max(z0, -.3); arc = [(c+Rk*math.cos(am*i/n)-off, zs+Rk*math.sin(am*i/n)) for i in range(n+1)]
        P_ = [(c-r, z0), (c+r, z0)]+arc+[(2*c-x, z) for x, z in arc[::-1][1:]]; mid = Vector((c, 0, (z0+zs)/2+.3))
        for a, b in zip(P_, P_[1:]+P_[:1]):
            if math.hypot(a[0]-b[0], a[1]-b[1]) < .01: continue
            f = [(a[0], -.10, a[1]), (b[0], -.10, b[1]), (b[0], _TK_T+.02, b[1]), (a[0], _TK_T+.02, a[1])]; v = [Vector(p) for p in f]; nn = (v[1]-v[0]).cross(v[2]-v[0]); quad(mb, f if nn.dot(mid-v[0]) > 0 else f[::-1], PLASTER, .74)


def _tk_blocks(mb, R, q):
    """Conci scoperti a gruppi: rottura, finestre, piede, spigoli e poche chiazze. Il resto della faccia resta calmo."""
    g = _tk_field(q); z = -.5; sd = q*13.
    while z < 23.4:
        h = R.uniform(.42, .68)*L3(1, 1.2, 1.7); x = R.uniform(-.25, .05)
        while x < 12:
            w = R.choice((.5, .65, .8, .95, 1.15, 1.35))*R.uniform(.9, 1.1)*L3(1, 1.2, 1.7); a, b = max(x+.012, 0), min(x+w, 12.); x += w
            if b-a < .28: continue
            cx, cz = (a+b)/2, z+h/2; br, wi = _tk_edge(q, cx, cz); n1 = n3((cx*.55, cz*.5, sd), 1.); n2 = n3((cx*.35, cz*.30, sd+40), 1.); co = min(cx, 12-cx)
            show = br < .75+1.1*max(-.3, n1) or wi < .42+.35*n1 and wi > .02 or cz < .55+2.0*max(0, n1+.05) or co < .75 and n3((cz*.42, sd, co < 6), 1.) > .10 or n2 > .43 or _tk_top(q, cx)-cz < .55+n1*.6
            if not show or R.random() < .07: continue
            if min(g(a+.03, z+.03), g(b-.03, z+.03), g(a+.03, z+h-.03), g(b-.03, z+h-.03)) < .0: continue
            _tk_slab(mb, R, (cx+(.03 if cx > 11.3 else -.03 if cx < .7 else 0), _tk_skin(cx, cz, q)+R.uniform(.05, .075), cz), (b-a-.012, .22, h-.015), 0, None, .045)
        z += h


def _tk_lines(mb, R, q):
    """Conci larghi appena segnati e due o tre crepe: nastri sottili sopra l'intonaco."""
    if C.lod == 2: return
    g = _tk_field(q)
    def line(P_, w, k):
        for (x0, z0), (x1, z1) in zip(P_, P_[1:]):
            if min(g(x0, z0), g(x1, z1)) < .15: continue
            d = Vector((x1-x0, 0, z1-z0)); n = Vector((-d.z, 0, d.x)).normalized()*w/2; pt = lambda x, z, s: Vector((x, _tk_skin(x, z, q)-.007, z))+n*s
            vs = [pt(x0, z0, -1), pt(x1, z1, -1), pt(x1, z1, 1), pt(x0, z0, 1)]; mb.add(vs, [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(k*c for c in weather(mb.M @ v)) for v in vs], smooth=False)
    st = L3(.6, 1.2, 2.4)
    for i in range(1, 20):
        z = 1.15*i; x = R.uniform(.2, 1.)
        while x < 11.8:
            L_ = R.uniform(.8, 3.4); m = max(1, round(L_/st))
            if n3((x*.4, z*.4, q*7.+3), 1.) > -.22: line([(min(11.9, x+L_*k/m), z+.05*n3((x+L_*k/m, z, q), 1.1)) for k in range(m+1)], R.uniform(.024, .042), .64)
            x += L_+R.uniform(.5, 2.4)
        for j in range(7):
            x = 1.9*(j+.5*(i % 2))+R.uniform(-.2, .2)
            if .3 < x < 11.7 and n3((x*.5, z*.5, q*7.+9), 1.) > -.1: line([(x, z), (x+R.uniform(-.04, .04), z+R.uniform(.5, 1.1))], .030, .66)
    for x, z, L_, a in (((2.2, 16.0, 4.6, .25), (5.0, 7.6, 2.6, -.4), (1.0, 11.8, 3.0, -.2)), ((9.2, 16.1, 5., -.2), (10.8, 5.6, 4.0, .3), (8.0, 11., 3.4, .3)), ((6.3, 11.6, 5, .2),), ((8.2, 11.7, 5, -.2),))[q]:
        P_ = [(x, z)]
        while L_ > 0: d = R.uniform(.25, .55); a = a*.6+R.gauss(0, .45); P_.append((P_[-1][0]+math.sin(a)*d, P_[-1][1]-math.cos(a)*d)); L_ -= d
        for i, (p, r) in enumerate(zip(P_, P_[1:])): line([p, r], lerp(.06, .015, i/len(P_)), .42)


def _tk_break(mb, R, q):
    """Bordo della rottura: anima scura e conci squadrati a denti, larghi quanto il muro."""
    s_ = q+1; e = (lambda z: 12-_tk_cut(max(z, 0), 1)) if q == 0 else (lambda z: _tk_cut(max(z, 0), 2)); sg = 1 if q == 0 else -1; T = _tk_top(q, 4.6 if q == 0 else 6.4)
    n = L3(60, 24, 9); Z = [lerp(-.4, T, i/n) for i in range(n+1)]
    for a, b in zip(Z, Z[1:]): f = [(e(a), -.04, a), (e(a), _TK_T, a), (e(b), _TK_T, b), (e(b), -.04, b)]; quad(mb, f if sg > 0 else f[::-1], PLASTER, (.55, .48, .42))
    z = -.2; i = 0
    while z < T-.1:
        h = R.choice((.28, .36, .44, .54, .68))*R.uniform(.9, 1.1)*L3(1, 1.15, 1.35); x = e(z+h/2); m = L3(3, 2, 1); W = R.uniform(.55, 1.15); o = (.12 if i % 2 else -.10)+R.uniform(-.10, .10)
        for j in range(m):
            w = W*R.uniform(.8, 1.15); d = (_TK_T+.16)/m
            if R.random() < .06 and C.lod < 2: continue
            _tk_slab(mb, R, (x+sg*(o+R.uniform(-.08, .08)-w*.22), -.10+d*(j+.5), z+h/2), (w, d*1.03, h*1.02))
        z += h; i += 1
    for zc, w, k in ((T-.05, 1.5, 1), (T-.45, 1.1, 1)) if q == 1 else ((T-.1, 1.2, .5),): _tk_slab(mb, R, (e(T)+sg*.30*k, _TK_T/2, zc), (w, _TK_T*1.02, .44))     # il dente che sporge in cima


def _tk_sod(mb, R, q, a, b):
    """Zolla bassa a cavallo del muro: segue la cima, si assottiglia ai capi e ricade con l'orlo sfrangiato."""
    nu, nv = max(2, round((b-a)/L3(.16, .45, 1.4))), L3(8, 5, 3); sd = R.uniform(0, 90); g1, g2, g3, ea = hx('#C2BC62'), hx('#9CA650'), hx('#E6C870'), hx('#7A5E3E')
    def f(u, v):
        x = lerp(a, b, u); e = min(1, min(u*(b-a) if a > .2 else 9, (1-u)*(b-a) if b < 11.8 else 9)/.6); z = _tk_top(q, x)+.05; n = max(-.4, n3((x*1.6, sd, 0), 1.3)); m = n3((x*6., sd+3, 0), 1.2); px = -.12 if x < .01 else 12.12 if x > 11.99 else x
        t = v/.22 if v < .22 else (1-v)/.14 if v > .86 else 1.
        if v < .22: return Vector((px, -.16-.06*n, z-(1-t)*(.22+.35*n+.16*m)*e+.10*t*e))
        if v > .86: return Vector((px, _TK_T+.06, z-(1-t)*.25*e+.10*e*t))
        w = (v-.22)/.64; return Vector((px, lerp(-.14, _TK_T+.04, w), z+(.10+math.sin(math.pi*w)*(.16+.12*n)+.09*n3((x*3.2, w*4, sd), 1.2))*e))
    vs, us, cs = [], [], []
    for i in range(nu+1):
        for j in range(nv+1):
            p = f(i/nu, j/nv); k = .74+.22*n3((p.x*2.4, p.y*2.4, sd), 1.); w = max(0, min(1, .4+1.6*n3((p.x*.6, sd+q, 9), 1.))); h = .5+.5*n3((p.x*1.2, p.y*2, sd+4), 1.); e = .8*(j == 0); vs.append(p); us.append(uv(PLASTER, tri_wave(p.x/1.6), tri_wave((p.y+p.z)/1.6))); cs.append(tuple(lerp(lerp(lerp(c, d, h), y, w*.6), s_, e)*k for c, d, y, s_ in zip(g2, g1, g3, ea)))
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)], us, cs)
    for _ in range(round((b-a)*L3(110, 34, 7))): v = R.random()**1.5*.9+.03; p = f(R.random(), v); blade(mb, R, p-Vector((0, 0, .03)), R.uniform(.14, .40), L3(.03, .06, .15), R.uniform(.5, 1.6) if v < .25 else R.uniform(.2, .8), R.gauss(-1.57, .7) if v < .25 else R.uniform(0, 6.28), R.choice((0, 1, 3, 3)), .74)
    mb.t = o


def _tk_crown(mb, R, q):
    """Cima a denti irregolari: anima, pietre smosse e zolla a tratti che ricade dal bordo. Niente merli."""
    a0, b0 = (0, 12-_tk_cut(22., 1)) if q == 0 else (_tk_cut(22., 2), 12) if q == 1 else (0, 12); n = max(2, round((b0-a0)/L3(.3, .6, 1.5))); X = [lerp(a0, b0, i/n) for i in range(n+1)]
    for a, b in zip(X, X[1:]): quad(mb, [(a, -.06, _tk_top(q, a)), (b, -.06, _tk_top(q, b)), (b, _TK_T, _tk_top(q, b)), (a, _TK_T, _tk_top(q, a))], PLASTER, (.6, .53, .45))
    x = a0+.1
    while x < b0-.1:
        w = R.uniform(.5, 1.25)*L3(1, 1.2, 1.7); xm = min(b0-.2, x+w/2); near = q < 2 and (b0-xm if q == 0 else xm-a0) < 2.2
        if R.random() < (.85 if near else .55): 
            for j in range(L3(2, 2, 1)): h = R.uniform(.22, .62 if near else .42); m = L3(2, 2, 1); _tk_slab(mb, R, (xm, -.05+(_TK_T+.1)*(j+.5)/m, _tk_top(q, xm)+h*.30), (w*.98, _TK_T/m, h))
        x += w
    for a, b in (((0, 2.7),), ((8.6, 12),), ((0, 3.2), (4.4, 7.6), (9., 12)), ((0, 4.2), (6., 12)))[q]:
        _tk_sod(mb, R, q, a, b)


def _tk_ivy(mb, R, x, z0, z1, w, q, up=True, k=34):
    """Colata sottile d'edera: un tralcio che serpeggia, foglie piccole e fitte a nodi, piu' larga dove nasce."""
    g = _tk_field(q); L_ = z1-z0; sd = R.uniform(0, 90); at = lambda t: x+.30*n3((t*L_*.35, sd, 0), 1.)+.12*n3((t*L_*1.3, sd, 3), 1.); wd = lambda t: w*(1-.70*t**1.5)*max(.12, .72+1.1*n3((t*L_*.85, sd, 7), 1.))
    P_ = []; m = max(2, round(L_/L3(.45, .9, 2.4)))
    for i in range(m+1): t = i/m; z = z0+L_*t if up else z1-L_*t; P_.append(Vector((at(t), _tk_skin(min(12, max(0, at(t))), z, q)-.05, z)))
    if C.lod < 2:
        for a, b in zip(P_, P_[1:]): _hold_twig(mb, a, b, .024, .020)
    for i in range(round(L_*k*L3(1, .36, .15))):
        t = R.random()**1.12; z = z0+L_*t if up else z1-L_*t; px = at(t)+max(-1.5, min(1.5, R.gauss(0, .62)))*wd(t)*.5
        if not .02 < px < 11.98 or g(px, z) < .03: continue
        ivy_leaf(mb, R, (px, _tk_skin(px, z, q)-R.uniform(.05, .16+.10*(R.random() < .3)), z), (R.gauss(0, .30), -1, R.gauss(.30, .25)), R.uniform(.15, .25)*L3(1, 1.25, 1.75), R.choice(('#7E9C48', '#93AC52', '#6A8A40', '#86A04A', '#A6AE58')), back=False)


def _tk_tree(mb, R, x, y, z):
    """Alberello frondoso piegato dal vento: tronco storto, rami aperti, chioma a nuvole. Ogni nuvola ha un corpo pieno, cosi' resta folta anche da lontano."""
    V = random.Random(41); B = Vector((x, y, z)); G_ = 1.17; P_ = [B+Vector(p) for p in ((.12, .03, .08), (.05, 0, .55), (-.30, .05, 1.25), (-.05, 0, 1.95), (.35, -.05, 2.5))]; T_ = []
    N_ = ((-2.55, -.5, 2.55, 1.), (-1.9, .9, 3.2, 1.05), (-1.1, -.9, 3.65, 1.1), (-.1, .5, 4.35, 1.2), (.9, -.6, 3.95, 1.15), (2.0, .4, 3.5, 1.1), (2.75, -.5, 2.75, .95), (1.5, 1.2, 2.9, .95), (1.4, -1.4, 2.7, .9), (-1.3, 1.5, 2.6, .85), (.3, -1.5, 3.2, .9), (3.3, .2, 2.35, .62), (-3.15, .1, 2.15, .6))
    with tint(mb, '#7A5F48'):
        for a, b, p, r in zip(P_, P_[1:], (.30, .23, .19, .15), (.23, .19, .15, .09)): log(mb, R, a, b, p, r, wob=.10, seg=2, ends=(0, 0))
        for dx, dy, dz in ((-1., -.6, -.10), (.9, -.8, -.12), (1.1, .5, -.10), (-.7, .8, -.10)): log(mb, R, P_[1]-Vector((0, 0, .25)), B+Vector((dx, dy, dz)), .13, .04, wob=.16, seg=3, ends=(0, 0))
        for i, (dx, dy, dz, s_) in enumerate(N_): k = 2 if dz < 2.7 else 3 if i % 2 else 4; q = B+Vector((dx, dy, dz-.15))*G_; log(mb, R, P_[k], q, .085, .03, wob=.18, seg=3, ends=(0, 0)); T_.append((B+Vector((dx, dy, dz))*G_, s_*1.1))
    cols = ('#A0A850', '#8C9A48', '#B4B45C', '#7C8C42', '#C4BE6A')
    for c, s_ in T_:
        sd = V.uniform(0, 90); n, m = L3((12, 6), (9, 5), (7, 4))[0:2]; vs, cs = [], []
        body = lambda d: c+Vector((d.x*s_*.92, d.y*s_*.86, d.z*s_*(.62 if d.z > 0 else .40)))*(1+.38*n3(d, 1.9, sd))
        for j in range(m+1):
            for i in range(n): ph = math.pi*(1-j/m); a = 6.2832*i/n+.3*j; d = Vector((math.sin(ph)*math.cos(a), math.sin(ph)*math.sin(a), math.cos(ph))); vs.append(body(d)); cs.append(.50+.42*(j/m)+.12*n3(d, 2.6, sd+3))
        with tint(mb, '#96A04C'): mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], [uv(PLASTER, .5+.1*v.x/9, .5) for v in vs], cs, smooth=True)
        for _ in range(int(L3(125, 42, 20)*s_)):
            u_ = V.uniform(-.55, 1); a = V.uniform(0, 6.2832); r = math.sqrt(1-u_*u_); d = Vector((r*math.cos(a), r*math.sin(a), u_)); ivy_leaf(mb, R, c+(body(d)-c)*V.uniform(.94, 1.16), d+Vector((R.gauss(0, .35), R.gauss(0, .35), .35)), V.uniform(.19, .31)*L3(1, 1.3, 1.45), V.choice(cols), back=False)


_TK_MID = (6.1, 6.3, 6.6, 8.0)
def _tk_rho(k, th):
    """Orlo dei solai (k = 0..2) e del tetto (3), in coordinate polari attorno allo spigolo caduto: th = 0 lungo la parete destra, 1 lungo il fronte."""
    z = (*_TK_FL, _TK_ROOF)[k]; a, b = _tk_cut(z+.1, 2)-_TK_T+.12, _tk_cut(z+.1, 1)-_TK_T+.12; return lerp(a, b, th)+(_TK_MID[k]-(a+b)/2)*math.sin(math.pi*th)**1.3+.55*n3((th*7., k*3., 0), 1.)*math.sin(math.pi*th)**.5
def _tk_on(k, x, y):
    """Vero se nel punto c'e' il tavolato del solaio k."""
    dx, dy = _TK_HI-x, y+_TK_HI
    if math.hypot(dx, dy) < _tk_rho(k, math.atan2(max(0, dx), max(1e-6, dy))/(math.pi/2)): return False
    wx, wy, wr = _TK_WELL; d = math.hypot(x-wx, y-wy); return k == 3 or d > wr or (d < .35 or (math.degrees(math.atan2(y-wy, x-wx))-_tk_arrive(k)) % 360 < 62)
_TK_FLIGHT = ((90., 3.15, 12, 18.5), (312., 5.855, 23, 16.), (320., 11.055, 11, 16.))                    # chiocciola: angolo e quota di partenza, gradini, gradi per gradino. L'ultima rampa e' spezzata
def _tk_arrive(k): a, z, n, s_ = _TK_FLIGHT[min(k, 1)]; return (a+n*s_) % 360 if k < 2 else 330.


def _tk_floors(mb, R, W):
    lo, hi = -_TK_HI, _TK_HI
    for k, z in enumerate(_TK_FL):
        n = L3(26, 15, 8)
        with tint(mb, '#EBB680'):
            for i in range(n):
                x0, x1 = lerp(lo, hi, i/n), lerp(lo, hi, (i+1)/n); xm = (x0+x1)/2; m = 120; run = None; j_ = R.uniform(-.28, .22)
                for j in range(m+1):
                    y = lerp(lo, hi, j/m); on = j < m and _tk_on(k, xm, y)
                    if on and run is None: run = y
                    if not on and run is not None:
                        a = run+(j_ if run > lo+.1 and math.hypot(xm-_TK_WELL[0], run-_TK_WELL[1]) > _TK_WELL[2]+.2 else 0)
                        if y-a > .25: _tk_plank(mb, R, (xm, (a+y)/2, z+.17), (x1-x0-.022, y-a, .17), Matrix.Rotation(R.uniform(-.006, .006), 4, 'X'), long=1)
                        run = None
        with tint(mb, '#C49668'):
            for i in range(7):                                                                     # travi portanti da parete a parete, interrotte dalla bocca e dal vano della scala
                x = lerp(lo+.35, hi-.35, i/6); run = None
                for j in range(61):
                    y = lerp(lo, hi, j/60); on = j < 60 and _tk_on(k, x, y+(-.35 if y < 0 else 0)) and math.hypot(x-_TK_WELL[0], y-_TK_WELL[1]) > _TK_WELL[2]+.05
                    if on and run is None: run = y
                    if not on and run is not None:
                        if y-run > .5: log(mb, R, (x, run, z+.0), (x, y, z+.0), .15, .14, wob=.10, seg=3)
                        run = None
            for y in (_TK_WELL[1]-_TK_WELL[2]-.28,): 
                X = [x for x in (lerp(lo, hi, i/80) for i in range(81)) if _tk_on(k, x, y)]; log(mb, R, (lo, y, z-.24), (max(X or [0]), y, z-.24), .20, .18, wob=.08, seg=4)
            log(mb, R, (lo, _TK_WELL[1]+1.9, z-.24), (lo+1.6, _TK_WELL[1]+1.9, z-.24), .17, wob=.08, seg=2)
        for i in range(10):                                                                        # collisioni a strisce: seguono il bordo rotto e il vano della scala
            x0, x1 = lerp(lo, hi, i/10), lerp(lo, hi, (i+1)/10); run = None
            for j in range(41):
                y = lerp(lo, hi, j/40); on = j < 40 and all(_tk_on(k, x, y+.11) for x in (x0+.08, (x0+x1)/2, x1-.08))
                if on and run is None: run = y
                if not on and run is not None: W.append(((x0, run, z-.02), (x1, y, z+.26))) if y-run > .3 else None; run = None


def _tk_roof(mb, R, W):
    """Ultimo solaio: travi, tavole e sopra la zolla con l'orlo che pende. Lascia aperto il quarto verso lo spigolo caduto."""
    z = _TK_ROOF; hi = _TK_HI; nu, nv = L3(44, 22, 9), L3(12, 7, 3); far = lambda a: min(9.3/max(1e-6, abs(math.sin(a))), 9.3/max(1e-6, abs(math.cos(a))))
    def f(u, v):
        a = u*math.pi/2; r0 = _tk_rho(3, u); c, s_ = -math.sin(a), math.cos(a); n = n3((u*14, 3, 0), 1.)
        if v < .2: t = v/.2; r, h = r0-.12*(1-t)-.10*n, lerp(-.34-.30*n, .06, t)
        else: t = (v-.2)/.8; r = lerp(r0, far(a), t); h = .06+.16*min(1, t*5)
        x, y = hi+c*r, -hi+s_*r; e = min(x+hi, hi-y); h += (.16*n3((x*1.3, y*1.3, 0), 1.)+.10*n3((x*3.1, y*3.1, 0), 1.))*min(1, v*3)+.30*max(0, 1-e/1.6)*(v >= .2); return Vector((x, y, z+.24+h))
    vs, us, cs = [], [], []; g1, g2, g3, ea = hx('#C2BC62'), hx('#98A350'), hx('#E2C870'), hx('#7A5E3E')
    for i in range(nu+1):
        for j in range(nv+1):
            p = f(i/nu, j/nv); q = .5+.5*n3((p.x*.9, p.y*.9, 4), 1.); w = max(0, min(1, .4+n3((p.x*.5, p.y*.5, 9), 1.)*1.6)); e = 1. if j == 0 else 0; k = .74+.22*n3((p.x*2.4, p.y*2.4, 1), 1.)
            vs.append(p); us.append(uv(PLASTER, tri_wave(p.x/1.6), tri_wave(p.y/1.6))); cs.append(tuple(lerp(lerp(lerp(b, a, q), c, w*.6), d, e*.8)*k for a, b, c, d in zip(g1, g2, g3, ea)))
    mb.add(vs, [((i+1)*(nv+1)+j, i*(nv+1)+j, i*(nv+1)+j+1, (i+1)*(nv+1)+j+1) for i in range(nu) for j in range(nv)], us, cs)
    for _ in range(L3(1500, 420, 90)):
        v = .02+.98*R.random()**1.5; p = f(R.random(), v); az = R.uniform(0, 6.28); blade(mb, R, p-Vector((0, 0, .03)), R.uniform(.14, .42), L3(.03, .06, .15), R.uniform(.2, 1.3 if v < .25 else .8), az, R.choice((0, 1, 3, 3)), .72)
    with tint(mb, '#D09458'):
        n = L3(22, 13, 7)
        for i in range(n):
            x0, x1 = lerp(-hi, hi, i/n), lerp(-hi, hi, (i+1)/n); xm = (x0+x1)/2; y = next((lerp(-hi, hi, j/90) for j in range(91) if _tk_on(3, xm, lerp(-hi, hi, j/90))), hi)-R.uniform(-.05, .30); y = max(-hi, y)
            if hi-y > .3: _tk_plank(mb, R, (xm, (y+hi)/2, z+.12), (x1-x0-.02, hi-y, .12), long=1)
        for i in range(8): x = lerp(-hi+.3, hi-.3, i/7); y = next((lerp(-hi, hi, j/90) for j in range(91) if _tk_on(3, x, lerp(-hi, hi, j/90))), hi); y = max(-hi, y-R.uniform(-.1, .45)); log(mb, R, (x, y, z-.08), (x, hi, z-.08), .16, .15, wob=.10, seg=3) if hi-y > .4 else None
        log(mb, R, (-hi, 1.6, z-.34), (.6, 1.6, z-.34), .20, wob=.08, seg=4); log(mb, R, (-hi, -2.6, z-.34), (-1.6, -2.6, z-.34), .18, wob=.08, seg=3)
    W += [((-hi, 1.6, z), (hi, hi, z+.4)), ((-hi, -hi, z), (-1.8, 1.6, z+.4))]


def _tk_spiral(mb, R, W):
    """Scala a chiocciola: riprende dove finisce la rampa di fondo e gira attorno al pilastro fino al secondo solaio; la terza rampa e' spezzata."""
    wx, wy, wr = _TK_WELL; rr = .2255
    with put(mb, wx, wy, 0), tint(mb, '#FBDDB0'):
        top = _TK_FLIGHT[2][1]+_TK_FLIGHT[2][2]*rr+.5; z = -.1
        while z < top: h = R.uniform(.42, .70)*L3(1, 1.6, 4.); lathe(mb, [(.33, z, .66), (.36, z+.05, .95), (.355, z+h-.05, 1.), (.33, z+h, .7)], PLASTER, n=L3(9, 7, 5), wob=.10, seed=int(z*9)); z += h
        lathe(mb, [(.34, top, .9), (.18, top+.16, 1.), (0, top+.2, 1.)], PLASTER, n=L3(9, 7, 5), wob=.3)
        for a0, z0, n, da in _TK_FLIGHT:
            for i in range(n):
                a1, a2 = math.radians(a0+da*i-2.5), math.radians(a0+da*(i+1)+2.5); zt = z0+rr*(i+1)+R.uniform(-.008, .008); ro = wr-.05+R.uniform(-.08, .05) if z0+rr*i < 14 else wr-R.uniform(.1, .7); e = R.uniform(.86, 1.05); th = .30
                V_ = [Vector((math.cos(a)*r, math.sin(a)*r, z)) for z in (zt-th, zt) for a, r in ((a1, .28), (a1, ro), ((a1+a2)/2, ro*1.02), (a2, ro), (a2, .28))]; b = R.choice(STONES)
                mb.add(V_, [(9, 8, 7, 6, 5)[::-1], (0, 1, 2, 3, 4)[::-1], (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8)], [uv(b, .5+v.x*.2, .5+v.y*.2+(v.z-zt)*.3) for v in V_], [e*.72]*5+[e]*5, smooth=False)
    rings = (.3, .75, 1.2, 1.7, wr); m = 2*len(rings)                                              # ad anelli: con due soli bordi i triangoli verso il perno superavano i 50 gradi e Wren si fermava
    for a0, z0, n, da in _TK_FLIGHT:                                                               # rampa continua sotto i piedi
        vs, fs = [], []
        for i in range(n+1): a = math.radians(a0+da*i); vs += [(wx+math.cos(a)*r, wy+math.sin(a)*r, z0+rr*i+dz) for r in rings for dz in (-.25, .02)]
        for i in range(n):
            k = m*i; e = k+m-2; fs += [(e, e+m, e+m+1, e+1), (k, k+1, k+m+1, k+m)]
            for q in range(k, e, 2): fs += [(q+1, q+3, q+m+3, q+m+1), (q, q+m, q+m+2, q+2)]
        lids = [f for k in range(0, m-2, 2) for f in ((k, k+2, k+3, k+1), (m*n+k, m*n+k+1, m*n+k+3, m*n+k+2))]
        W.append(('mesh', vs, fs+lids))
    W.append(((wx-.3, wy-.3, -.2), (wx+.3, wy+.3, top)))


_tk_lean = lean
def lean(mb):
    """Il mastio si visita da dentro: il controllo dei raggi verso il cielo gli bucherebbe le pareti interne. Le facce nascoste le toglie poi relod.py.
    Il LOD1 costruito qui serve solo a dire a relod.py quanti triangoli tenere."""
    return 0 if getattr(mb, 'tk_inside', False) and C.lod == 0 else _tk_lean(mb)


def _tk_keep(R):
    global stone, weather
    old = stone, weather; stone = lambda mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None: block(mb, R, ((x0, z0), (x0+w, z0), (x0+w, z0+h), (x0, z0+h)), d, y); weather = _tk_weather
    try: return _tk_keep_(R)
    finally: stone, weather = old


def _tk_keep_(R):
    """Mastio 12 x 12 m, 21-23,5 m al coronamento, spigolo anteriore destro crollato."""
    mb = MB(); mb.tk_inside = True; A, t, hi = _TK_A, _TK_T, _TK_HI; pl, st, inn = '#FADBB2', '#F2D3A6', '#EECDA0'; lo = -hi; S_ = face_sides(-A, A, -A, A); W = []
    for q, (x, y, rz, w) in enumerate(S_):
        with put(mb, x, y, 0, rz):
            with tint(mb, pl): _tk_face(mb, q, False); _tk_reveal(mb, q); _tk_lines(mb, R, q)
            with tint(mb, inn): _tk_face(mb, q, True)
            with tint(mb, st):
                _tk_blocks(mb, R, q)
                if q < 2: _tk_break(mb, R, q)
                for c, r, z0, zs, k in _TK_HO[q]:                                                  # contorno rozzo delle feritoie: conci diseguali, soglia, architrave a cuneo
                    if r > 1: continue
                    voussoirs(mb, R, r, zs, t, L3(2, 2, 1), k, h=.30, cx=c); stone(mb, R, c-r-.30, z0-.28, 2*r+.6, .28, .20)
                    for sg in (-1, 1):
                        z = z0
                        while z < zs-.1: h = min(R.uniform(.34, .62), zs-z); w_ = R.uniform(.24, .52); stone(mb, R, c+r if sg > 0 else c-r-w_, z, w_, h, R.uniform(.12, .18)); z += h
                _tk_crown(mb, R, q)
    with put(mb, -A+4.4, -A, 0), tint(mb, st):                                                     # portale: stessi conci di prima
        voussoirs(mb, R, 1.15, 2.15, t, L3(7, 6, 4), 1.35, h=.52)
        for sg in (-1, 1):
            for i in range(4):
                for y, rz in ((0, 0), (t, 180)):
                    with put(mb, sg*1.42, y, 0, rz): stone(mb, R, -.32, .02+.53*i, .64 if i % 2 else .56, .52, .27)
        for y in (-.35, .35, 1.05):
            with put(mb, 0, y, .06, 0, -90): stone(mb, R, -1.15, -.34, 2.3, .68, .05)
    tx, ty, r, HT = -A+.35, A-.35, 1.75, 20.7                                                      # torretta dietro: intonaco calmo, pietre a gruppi, testa erbosa
    with put(mb, tx, ty, 0):
        with tint(mb, pl): drum(mb, R, r+.05, -.6, HT, r*.98, n=L3(28, 16, 10), foot=.86)
        with tint(mb, st):
            for z, a, k in ((.2, 100, 4), (.7, 150, 3), (3.4, 120, 3), (3.9, 128, 2), (9.0, 170, 3), (9.5, 165, 2), (13.5, 95, 3), (17.4, 140, 3), (17.9, 148, 2)):
                for i in range(k):
                    with on_drum(mb, lerp(r+.05, r*.98, (z+.6)/(HT+.6))-.06, a+25*i, z+R.uniform(-.05, .05)): block(mb, R, ((-.36, 0), (.36, 0), (.36, .46), (-.36, .46)), .16)
            for a, z in ((135, 4.2), (160, 9.3), (110, 14.2), (150, 18.4)):
                with on_drum(mb, lerp(r+.05, r*.98, (z+.6)/(HT+.6))-.01, a, z): grate(mb, R, .22, .9)
            n = L3(16, 11, 7)
            for i in range(n): a = 2*math.pi*i/n; h = .3+.7*max(0, .5+.9*n3((math.cos(a)*1.4, math.sin(a)*1.4, 3), 1.)); _tk_slab(mb, R, (math.cos(a)*(r-.2), math.sin(a)*(r-.2), HT+h*.35), (.5, .70, h), a)
        with tint(mb, '#98A04E'): lathe(mb, [(r*.96, HT-.02, .7), (r*.5, HT+.24, 1), (0, HT+.32, 1)], PLASTER, n=L3(16, 10, 7), wob=.1)
        for _ in range(L3(110, 36, 10)): a, q = R.uniform(0, 6.28), r*R.random()**.5; blade(mb, R, (math.cos(a)*q, math.sin(a)*q, HT+.15), R.uniform(.25, .6), L3(.03, .06, .14), R.uniform(.1, .7), R.uniform(0, 6.28), R.choice((0, 1, 3)), .9)
    F_ = []; _tk_floors(mb, R, F_); _tk_roof(mb, R, F_)
    with tint(mb, '#C49668'):                                                                      # travi cadute, appoggiate dal cumulo al primo solaio
        for p, q_, r_ in (((3.6, -4.9, .3), (2.2, 1.6, 5.75), .16), ((5.3, -3.9, .5), (4.3, .4, 5.8), .14), ((-1.6, 0., .1), (1.9, -1.4, .35), .16)): log(mb, R, p, q_, r_, r_*.85, wob=.14, seg=4)
    n = 14; sx0, rise, run = 3.9, .225, .36                                                        # scala di pietra lungo il muro di fondo: identica, solo piu' chiara
    with tint(mb, '#EBD8B0'):
        for i in range(n):
            c_ = R.uniform(-.25, .25)
            with put(mb, sx0-run*(i+.5), hi-.72, rise*(i+1)-.05+R.uniform(-.012, .010), R.gauss(0, 1.2), -90+R.gauss(0, .7)):
                for p, q in ((-.75, c_), (c_, .72)): block(mb, R, ((-run/2-.02, p), (run/2+.05+R.uniform(0, .03), p), (run/2+.05+R.uniform(0, .03), q), (-run/2-.02, q)), .075, chip=.5)
        with put(mb, 0, hi-1.42, 0): old_wall(mb, R, lambda a, b: [(sx0-run*n, sx0-run*(b-.10)/rise)], -.2, rise*n-.12, .5, 0., row=(.34, .62), d=.09, inner=False)
        for i in range(n):
            with put(mb, sx0-run*i, hi-1.42, 0, 90): quad(mb, [(0, .02, rise*i), (1.42, .02, rise*i), (1.42, .02, rise*(i+1)), (0, .02, rise*(i+1))], PLASTER, (.42, .37, .32)); [stone(mb, R, .71*j, rise*i, .71, rise-.02, .05) for j in (0, 1)]
        with put(mb, sx0-run*n, hi, 0, -90): rows_wall(mb, R, lambda a, b: [(0, 1.42)], -.3, rise*n-.05, .09, row=(.30, .44), wd=(.5, .9))
        m = L3(8, 6, 3)
        for i in range(m):
            for j in range(m):
                x, y = lerp(lo, hi, (i+.5)/m), lerp(lo, hi, (j+.5)/m); e = (hi-lo)/m
                if x > 1.5 and y < -1.6 or R.random() < .06: continue
                with put(mb, x, y, -.03+R.uniform(-.02, .02), R.uniform(-2, 2), -90): stone(mb, R, -e/2, -e/2, e, e, .07)
    _tk_spiral(mb, R, F_)
    with put(mb, lo+.95, -1.2, 0, 90): hatch(mb, R, 1.15)
    with tint(mb, '#A9A052'): lathe(mb, [(4.7, -.3, .7), (3.7, .15, .8), (2.7, .70, .9), (1.4, 1.30, 1), (0, 1.5, 1)], PLASTER, (3.9, -3.9, 0), n=L3(26, 13, 8), wob=.26, rep=3)
    mz = lambda d: _tk_table(((0, 1.5), (1.4, 1.3), (2.7, .7), (3.7, .15), (4.7, -.2), (9, -.2)), d)
    with tint(mb, st):
        for i in range(L3(80, 42, 18)):                                                           # crollo: conci squadrati, fitti vicino alla bocca, radi verso il prato
            d = R.random()**.7*5.4; a = math.radians(R.uniform(-112, 22)); s_ = R.choice((.26, .34, .45, .55, .7, .9, 1.1))*(1.1-d*.07)*L3(1, 1.15, 1.6); x, y = 4.0+math.cos(a)*d, -4.0+math.sin(a)*d
            if x < .6 and y < -5.0 or x < .4 and y < -3.6: continue
            _tk_slab(mb, R, (x, y, max(0, mz(math.hypot(x-3.9, y+3.9)))+s_*.12), (s_*R.uniform(1.1, 1.6), s_, s_*R.uniform(.5, .8)), R.uniform(0, 3), j=.16)
        for i in range(L3(26, 14, 5)): s_ = R.uniform(.2, .5); _tk_slab(mb, R, (R.uniform(-1.2, 4.2), R.uniform(-3.6, 1.2), s_*.2), (s_*1.3, s_, s_*.7), R.uniform(0, 3), j=.16)
        for x, y, z, a, b, L_, H_ in ((6.6, -7.2, .25, 24, 13, 2.2, 1.1), (7.6, -4.6, .2, 70, -12, 1.9, 1.0)):   # due brani di muro caduti interi
            with put(mb, x, y, z, a, 6, b):
                for i in range(2):
                    for j in range(3): _tk_slab(mb, R, (L_*(j-.8+.3*(i % 2))/3, 0, H_*(i-.1)/2), (L_/3*1.02, .85, H_/2*1.02), 0, j=.06)
    for i in range(L3(46, 18, 5)): a = math.radians(R.uniform(-105, 15)); d = R.uniform(.6, 5.2); x, y = 3.9+math.cos(a)*d, -3.9+math.sin(a)*d; tufts_at(mb, R, x-.25, x+.25, y-.25, y+.25, max(0, mz(d)), 2)
    for z, k in zip(_TK_FL, (16, 14, 12)): tufts_at(mb, R, -4.4, -3.6, -3.8, 3.8, z+.24, L3(k, k//3, 2))
    _tk_tree(mb, R, -3.1, -1.0, _TK_ROOF+.45)
    for q, x, z0, z1, w, up, k in ((0, 1.15, 13.4, 21.9, 1.15, False, 52), (0, .75, 0., 7.6, 1.0, True, 48), (0, 2.35, 0., 9.6, 1.3, True, 58), (1, 10.5, 0., 11.6, 1.35, True, 58), (1, 11.2, 17.4, 21.8, .8, False, 40), (2, 1.6, 0., 8., .9, True, 24), (2, 8.6, 14., 21., .8, False, 22), (3, 9.6, 0., 10.5, 1., True, 24), (3, 6.4, 16., 21., .7, False, 20)):
        x_, y_, rz, w_ = S_[q]
        with put(mb, x_, y_, 0, rz): _tk_ivy(mb, R, x, z0, z1, w, q, up, k)
    tufts(mb, R, [(R.uniform(-6.5, 1), R.uniform(-7.2, -6.5)) for _ in range(16)]+[(R.uniform(2, 9), R.uniform(-9, -6)) for _ in range(20)])
    P0 = -A+4.4; B_ = (-.6, 1.6, 2.6, 4., 6.5, 10., 14., 18., 21.6)                                # collisioni: la bocca a fasce, sul bordo vero della rottura
    W += [((-A-.35, -A-.35, -.6), (P0-1.25, -A+t, 21.6)), ((P0-1.25, -A, 4.0), (P0+1.25, -A+t, 21.6))]
    for a, b in zip(B_, B_[1:]):
        c1, c2 = [max(_tk_cut(max(0, lerp(a, b, i/6)), s_) for i in range(7)) for s_ in (1, 2)]
        if A-c1 > P0+1.4: W.append(((P0+1.25, -A-(.35 if a < 0 else 0), a), (A-c1, -A+t, b)))
        W.append(((A-t, -A+c2, a), (A+(.35 if a < 0 else .1), A-t, b)))
    W += [((-A-.35, -A+t, -.6), (-A+t, A+.35, 21.2)), ((-A+t, A-t, -.6), (A+.35, A+.35, 21.)), ((tx-r, ty-r, -.6), (tx+r, ty+r, HT+.6))]
    W += F_+[((sx0-run*n, hi-1.44, -.2), (sx0, hi, 0), rise*n, 0., 'x'), ((lo, -2.5, -.3), (lo+1.85, .1, 1.)), ((1.9, -7.4, -.4), (6.6, -2.2, 1.3)), ((5.2, -8.2, -.4), (7.6, -6.4, 1.3)), ((6.6, -5.8, -.4), (8.4, -3.4, 1.2))]
    return mb, W


LATE["castle_keep"] = _tk_keep
